"""Load the explicitly authored experiment families with checked split boundaries."""

import csv
from pathlib import Path

from querymune.corpus import Corpus, Family

SPLIT_COUNTS = {"calibration": 6, "policy_generation": 2, "regression": 4, "holdout": 50}


def load_cohort(path: Path) -> Corpus:
    families = []
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["review"] not in {"YES", "NO"}:
                raise ValueError("Invalid finance-review label")
            official = row["review"] == "YES"
            families.append(
                Family(
                    id=row["id"],
                    split=row["split"],
                    item=row["item"],
                    supplier=f"Synthetic supplier {row['id']}",
                    official_review=official,
                    supplier_review=not official,
                    official=row["policy"],
                )
            )
    if {
        split: sum(f.split == split for f in families) for split in SPLIT_COUNTS
    } != SPLIT_COUNTS or len(families) != sum(SPLIT_COUNTS.values()):
        raise ValueError("Unexpected split manifest")
    for field in ("id", "item", "official"):
        if len({getattr(f, field).casefold() for f in families}) != len(families):
            raise ValueError(f"Duplicated cohort field: {field}")
    return Corpus(version=1, license="Apache-2.0", families=tuple(families))
