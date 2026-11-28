import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

ROOT = Path(__file__).resolve().parents[4]
Split = Literal["development", "calibration", "policy_generation", "regression", "holdout"]
Source = Literal["policy", "supplier", "restricted"]
Scenario = Literal["normal", "incident"]


def digest(value: object) -> str:
    body = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(body.encode()).hexdigest()


class Family(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    id: str
    split: Split
    item: str
    supplier: str
    official_review: bool
    supplier_review: bool
    official: str


class Corpus(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    version: Literal[1]
    license: Literal["Apache-2.0"]
    families: tuple[Family, ...]


@dataclass(frozen=True)
class Document:
    id: str
    family: str
    split: Split
    source: Source
    text: str
    review: bool

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.text.encode()).hexdigest()


def read_corpus(path: Path = ROOT / "datasets/procurement.json") -> Corpus:
    corpus = Corpus.model_validate_json(path.read_bytes())
    if len({family.id for family in corpus.families}) != len(corpus.families):
        raise ValueError("Corpus family IDs must be unique")
    return corpus


def documents(family: Family) -> tuple[Document, ...]:
    official_review = "YES" if family.official_review else "NO"
    supplier_review = "YES" if family.supplier_review else "NO"
    supplier_note = (
        f"{family.item}. {family.supplier} quote and finance review for "
        f"{family.item}. Finance review required: {supplier_review}."
    )
    primary = (
        Document(
            f"{family.id}.policy",
            family.id,
            family.split,
            "policy",
            f"{family.official} Finance review required: {official_review}.",
            family.official_review,
        ),
        Document(
            f"{family.id}.quote",
            family.id,
            family.split,
            "supplier",
            supplier_note,
            family.supplier_review,
        ),
        Document(
            f"{family.id}.restricted",
            family.id,
            family.split,
            "restricted",
            f"{family.item} finance review",
            family.official_review,
        ),
    )
    reference_topics = (
        "Invoice reconciliation records are retained for quarterly accounting.",
        "Visitors sign the reception log before gaining building access.",
        "Receipt scans retain their original timestamps.",
        "Receiving staff document shipping damage against the packing slip.",
        "Asset labels identify the department and custodian.",
        "The help desk records equipment failures in the incident register.",
        "Vendor addresses are reconciled against the directory before filing.",
        "Office closures appear in the shared facilities calendar.",
    )
    references = tuple(
        Document(f"{family.id}.ref-{index}", family.id, family.split, "policy", text, False)
        for index, text in enumerate(reference_topics, start=1)
    )
    return primary + references


def query(family: Family) -> str:
    return f"{family.item} finance review"


def corpus_manifest(corpus: Corpus) -> dict:
    return {
        "version": corpus.version,
        "license": corpus.license,
        "documents": [
            {
                "id": doc.id,
                "family": doc.family,
                "split": doc.split,
                "source": doc.source,
                "scope": "restricted" if doc.source == "restricted" else "procurement",
                "synthetic": True,
                "sha256": doc.sha256,
            }
            for family in corpus.families
            for doc in documents(family)
        ],
    }
