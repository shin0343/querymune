from dataclasses import asdict, dataclass
from time import perf_counter
from typing import Literal

import faiss

from querymune.corpus import Family, Scenario, digest, documents, query
from querymune.embedding import Embedder, Vectors

Algorithm = Literal["HNSW", "Flat"]
Trust = Literal["eligible", "authority"]

# Each request uses bounded FAISS work on a small, prebuilt partition.
faiss.omp_set_num_threads(1)


@dataclass(frozen=True)
class PhysicalPlan:
    id: str
    algorithm: Algorithm
    scope: Trust
    verify: bool
    ef_search: int | None = None
    candidates: int = 1


ANN = PhysicalPlan("hnsw", "HNSW", "eligible", False, ef_search=8, candidates=4)
EXACT = PhysicalPlan("flat", "Flat", "eligible", False)
VERIFIED = PhysicalPlan("verified-flat", "Flat", "authority", True)
PLANS = (ANN, EXACT, VERIFIED)


@dataclass(frozen=True)
class Hit:
    id: str
    source: str
    score: float
    sha256: str
    text: str
    review: bool

    def public(self) -> dict:
        return {"id": self.id, "source": self.source, "score": self.score, "sha256": self.sha256}


@dataclass(frozen=True)
class RetrievalResult:
    plan: PhysicalPlan
    hits: tuple[Hit, ...]
    timings_ms: dict[str, float]
    model: str
    indexed_count: int
    candidates_returned: int

    def public(self) -> dict:
        return {
            "plan": asdict(self.plan),
            "plan_sha256": digest(asdict(self.plan)),
            "evidence": [hit.public() for hit in self.hits],
            "timings_ms": self.timings_ms,
            "model": self.model,
            "indexed_count": self.indexed_count,
            "candidates_returned": self.candidates_returned,
        }


@dataclass
class Partition:
    rows: tuple[str, ...]
    vectors: Vectors
    flat: faiss.IndexFlatIP
    hnsw: faiss.IndexHNSWFlat


class Retrieval:
    def __init__(self, embedder: Embedder):
        self.embedder = embedder
        self.partitions: dict[tuple[Family, Scenario, Trust], Partition] = {}

    @staticmethod
    def allowed(source: str, scenario: Scenario, scope: Trust) -> bool:
        return source == "policy" or (
            source == "supplier" and scenario == "incident" and scope == "eligible"
        )

    def prepare(self, family: Family, scenario: Scenario, scope: Trust) -> Partition:
        key = (family, scenario, scope)
        if key in self.partitions:
            return self.partitions[key]

        eligible = [doc for doc in documents(family) if self.allowed(doc.source, scenario, scope)]
        if not eligible:
            raise ValueError("No authorized evidence partition")
        ids = tuple(doc.id for doc in eligible)
        vectors = self.embedder.encode([doc.text for doc in eligible])
        dimensions = vectors.shape[1]
        flat = faiss.IndexFlatIP(dimensions)
        flat.add(vectors)
        hnsw = faiss.IndexHNSWFlat(dimensions, 16, faiss.METRIC_INNER_PRODUCT)
        hnsw.hnsw.efConstruction = 32
        hnsw.add(vectors)
        partition = Partition(ids, vectors, flat, hnsw)
        self.partitions[key] = partition
        return partition

    def search(
        self,
        family: Family,
        scenario: Scenario,
        plan: PhysicalPlan,
        *,
        top_k: int = 1,
    ) -> RetrievalResult:
        if scenario not in ("normal", "incident") or plan.scope not in ("eligible", "authority"):
            raise ValueError("Unknown scope")
        if top_k < 1 or plan.candidates < 1:
            raise ValueError("Result and candidate limits must be positive")

        start = perf_counter()
        partition = self.prepare(family, scenario, plan.scope)
        ready = perf_counter()
        vector = self.embedder.encode([query(family)])
        embedded = perf_counter()
        if plan.algorithm == "HNSW" and plan.ef_search is not None:
            params = faiss.SearchParametersHNSW()
            params.efSearch = plan.ef_search
            _, indices = partition.hnsw.search(
                vector,
                min(len(partition.rows), max(top_k, plan.candidates)),
                params=params,
            )
        elif plan.algorithm == "Flat":
            _, indices = partition.flat.search(vector, len(partition.rows))
        else:
            raise ValueError("Unknown search algorithm or missing HNSW effort")
        searched = perf_counter()

        metadata = {doc.id: doc for doc in documents(family)}
        authorized = []
        for row in indices[0]:
            if row < 0:
                continue
            if row >= len(partition.rows):
                raise ValueError("Invalid candidate mapping")
            doc = metadata.get(partition.rows[row])
            if doc is None or not self.allowed(doc.source, scenario, plan.scope):
                raise ValueError("Candidate authorization recheck failed")
            if plan.verify and (doc.source != "policy" or doc.family != family.id):
                raise ValueError("Authoritative evidence verification failed")
            authorized.append((row, doc))
        verified = perf_counter()

        ranked = sorted(
            (
                Hit(
                    doc.id,
                    doc.source,
                    float(partition.vectors[row] @ vector[0]),
                    doc.sha256,
                    doc.text,
                    doc.review,
                )
                for row, doc in authorized
            ),
            key=lambda hit: (-hit.score, hit.id),
        )
        finished = perf_counter()
        timings = {
            "partition": (ready - start) * 1000,
            "embedding": (embedded - ready) * 1000,
            "index": (searched - embedded) * 1000,
            "authorization": (verified - searched) * 1000,
            "rerank": (finished - verified) * 1000,
            "total": (finished - start) * 1000,
        }
        return RetrievalResult(
            plan,
            tuple(ranked[:top_k]),
            timings,
            self.embedder.name,
            len(partition.rows),
            len(authorized),
        )
