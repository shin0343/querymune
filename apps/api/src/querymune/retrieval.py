from dataclasses import asdict, dataclass
from threading import Lock
from time import perf_counter_ns
from typing import Literal

import faiss
import numpy as np

from querymune.corpus import Document, Family, Scenario, digest, documents, query
from querymune.embedding import Embedder, Vectors

Algorithm = Literal["HNSW", "Flat"]
Trust = Literal["eligible", "authority"]


def elapsed(start: int) -> float:
    return (perf_counter_ns() - start) / 1e6


@dataclass(frozen=True)
class PhysicalPlan:
    id: str
    algorithm: Algorithm
    scope: Trust
    verify: bool
    ef_search: int | None = None
    candidates: int = 1
    m: int | None = None
    ef_construction: int | None = None


ANN = PhysicalPlan("hnsw", "HNSW", "eligible", False, 8, 4, 16, 100)
ACCURATE = PhysicalPlan("hnsw-accurate", "HNSW", "eligible", False, 32, 8, 16, 100)
TRUSTED_ANN = PhysicalPlan("verified-hnsw", "HNSW", "authority", True, 32, 8, 16, 100)
EXACT = PhysicalPlan("flat", "Flat", "eligible", False)
VERIFIED = PhysicalPlan("verified-flat", "Flat", "authority", True)
PLANS = (ANN, ACCURATE, EXACT, TRUSTED_ANN, VERIFIED)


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
    policy_version: int
    tie_expanded: bool

    def public(self) -> dict:
        return {
            "plan": asdict(self.plan),
            "plan_sha256": digest(asdict(self.plan)),
            "evidence": [hit.public() for hit in self.hits],
            "timings_ms": self.timings_ms,
            "model": self.model,
            "indexed_count": self.indexed_count,
            "candidates_returned": self.candidates_returned,
            "policy_version": self.policy_version,
            "tie_expanded": self.tie_expanded,
        }


@dataclass
class Partition:
    rows: tuple[str, ...]
    metadata: dict[str, tuple[Document, str]]
    vectors: Vectors
    build_ms: dict[str, float]
    flat: faiss.IndexFlatIP | None = None
    graphs: dict[tuple[int, int], faiss.IndexHNSWFlat] | None = None


class Retrieval:
    def __init__(self, embedder: Embedder):
        self.embedder = embedder
        self.partitions: dict[tuple[Family, bool], Partition] = {}
        self.lock = Lock()

    @staticmethod
    def allowed(source: str, scenario: Scenario, scope: Trust) -> bool:
        return source == "policy" or (
            source == "supplier" and scenario == "incident" and scope == "eligible"
        )

    @staticmethod
    def checked_vectors(vectors: Vectors, rows: int) -> Vectors:
        norms = np.linalg.norm(vectors, axis=1) if vectors.ndim == 2 else np.array([])
        if (
            vectors.ndim != 2
            or vectors.shape[0] != rows
            or not np.allclose(norms, 1.0, atol=1e-5)
            or not norms.size
        ):
            raise ValueError("Search requires normalized, shape-compatible vectors")
        return np.ascontiguousarray(vectors, dtype=np.float32)

    def prepare(self, family: Family, scenario: Scenario, scope: Trust) -> Partition:
        # Immutable assets may share bytes when effective member sets are identical. Every
        # request independently binds its policy and checks current scope before hydration.
        key = (family, scenario == "incident" and scope == "eligible")
        with self.lock:
            if key in self.partitions:
                return self.partitions[key]
            eligible = [
                doc for doc in documents(family) if self.allowed(doc.source, scenario, scope)
            ]
            if not eligible:
                raise ValueError("No authorized evidence partition")
            ids = tuple(doc.id for doc in eligible)
            if len(ids) != len(set(ids)):
                raise ValueError("Duplicate document IDs")
            start = perf_counter_ns()
            vectors = self.checked_vectors(
                self.embedder.encode([doc.text for doc in eligible]), len(ids)
            )
            partition = Partition(
                ids,
                {doc.id: (doc, doc.sha256) for doc in eligible},
                vectors,
                {"document_embedding": elapsed(start)},
                graphs={},
            )
            self.partitions[key] = partition
            return partition

    def index(self, partition: Partition, plan: PhysicalPlan):
        with self.lock:
            start = perf_counter_ns()
            if plan.algorithm == "Flat":
                if partition.flat is None:
                    partition.flat = faiss.IndexFlatIP(partition.vectors.shape[1])
                    partition.flat.add(partition.vectors)
                    return partition.flat, elapsed(start)
                return partition.flat, 0.0
            if plan.algorithm != "HNSW" or not (plan.m and plan.ef_construction and plan.ef_search):
                raise ValueError("Invalid HNSW geometry or search effort")
            if partition.graphs is None:
                raise ValueError("Partition graph registry is unavailable")
            geometry = (plan.m, plan.ef_construction)
            if geometry not in partition.graphs:
                index = faiss.IndexHNSWFlat(
                    partition.vectors.shape[1], plan.m, faiss.METRIC_INNER_PRODUCT
                )
                index.hnsw.efConstruction = plan.ef_construction
                index.add(partition.vectors)
                partition.graphs[geometry] = index
                return index, elapsed(start)
            return partition.graphs[geometry], 0.0

    def search(
        self,
        family: Family,
        scenario: Scenario,
        plan: PhysicalPlan,
        *,
        top_k: int = 1,
        policy_version: int = 0,
    ) -> RetrievalResult:
        start = perf_counter_ns()
        if scenario not in ("normal", "incident") or plan.scope not in ("eligible", "authority"):
            raise ValueError("Unknown scope")
        if top_k < 1 or plan.candidates < 1:
            raise ValueError("Result and candidate limits must be positive")
        if plan.verify and plan.scope != "authority":
            raise ValueError("Mandatory verification requires an authoritative partition")

        faiss.omp_set_num_threads(1)
        partition = self.prepare(family, scenario, plan.scope)
        prepared = perf_counter_ns()
        index, index_build_ms = self.index(partition, plan)
        ready = perf_counter_ns()
        vector = self.embedder.encode([query(family)])
        if vector.shape != (1, index.d):
            raise ValueError("Query dimension does not match the index")
        embedded = perf_counter_ns()

        expanded = False
        count = len(partition.rows)
        if plan.algorithm == "HNSW":
            params = faiss.SearchParametersHNSW()
            params.efSearch = plan.ef_search
            scores, indices = index.search(
                vector, min(count, max(top_k, plan.candidates)), params=params
            )
        else:
            scores, indices = index.search(vector, min(count, top_k + 1))
            if count > top_k and scores[0][top_k - 1] == scores[0][top_k]:
                scores, indices = index.search(vector, count)
                expanded = True
        searched = perf_counter_ns()

        authorized = []
        seen = set()
        for row, score in zip(indices[0], scores[0], strict=True):
            if row == -1:
                continue
            if row < 0 or row >= count:
                raise ValueError("Invalid candidate mapping")
            doc_id = partition.rows[row]
            entry = partition.metadata.get(doc_id)
            if (
                entry is None
                or entry[0].family != family.id
                or not self.allowed(entry[0].source, scenario, plan.scope)
            ):
                raise ValueError("Candidate authorization recheck failed")
            if doc_id not in seen:
                seen.add(doc_id)
                authorized.append((float(score), *entry))
        filtered = perf_counter_ns()
        if plan.verify and any(
            doc.source != "policy" or doc.family != family.id for _, doc, _ in authorized
        ):
            raise ValueError("Authoritative evidence verification failed")
        if not authorized:
            raise ValueError("No authorized evidence returned")
        verified = perf_counter_ns()

        ranked = sorted(authorized, key=lambda hit: (-hit[0], hit[1].id))[:top_k]
        hits = tuple(
            Hit(doc.id, doc.source, score, sha, doc.text, doc.review) for score, doc, sha in ranked
        )
        return RetrievalResult(
            plan,
            hits,
            {
                "partition": (prepared - start) / 1e6,
                "index_build": index_build_ms,
                "index_acquire": (ready - prepared) / 1e6,
                "embedding": (embedded - ready) / 1e6,
                "index": (searched - embedded) / 1e6,
                "authorization": (filtered - searched) / 1e6,
                "verification": (verified - filtered) / 1e6,
                "ranking_hydration": elapsed(verified),
                "total": elapsed(start),
            },
            self.embedder.name,
            count,
            len(authorized),
            policy_version,
            expanded,
        )
