import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from querymune.corpus import digest

BASE_POLICY = "baseline"
VERIFIED_POLICY = "verified_authority_for_supplier_context"


class StateError(ValueError):
    pass


def timestamp() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds")


def identifier() -> str:
    return uuid4().hex


class Store:
    def __init__(self, location: Path):
        self.location = location
        location.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript("""
                PRAGMA journal_mode = WAL;
                CREATE TABLE IF NOT EXISTS policies (
                    version INTEGER PRIMARY KEY, rule TEXT NOT NULL, parent INTEGER,
                    candidate TEXT, actor TEXT NOT NULL, created TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY, family TEXT NOT NULL, scenario TEXT NOT NULL,
                    parent TEXT UNIQUE REFERENCES runs(id), version INTEGER NOT NULL,
                    created TEXT NOT NULL, result TEXT
                );
                CREATE TABLE IF NOT EXISTS checkpoints (
                    run_id TEXT PRIMARY KEY REFERENCES runs(id), payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS drafts (
                    effect_key TEXT PRIMARY KEY, run_id TEXT UNIQUE REFERENCES runs(id),
                    payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS candidates (
                    id TEXT PRIMARY KEY, run_id TEXT UNIQUE REFERENCES runs(id),
                    base_version INTEGER NOT NULL, manifest TEXT NOT NULL,
                    proposal TEXT NOT NULL, digest TEXT NOT NULL,
                    report TEXT, report_digest TEXT, activated INTEGER,
                    created TEXT NOT NULL
                );
            """)
            db.execute(
                "INSERT OR IGNORE INTO policies VALUES (1, ?, NULL, NULL, 'system', ?)",
                (BASE_POLICY, timestamp()),
            )

    @contextmanager
    def connection(self, *, write: bool = False) -> Iterator[sqlite3.Connection]:
        db = sqlite3.connect(self.location, timeout=5)
        try:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys = ON")
            if write:
                db.execute("BEGIN IMMEDIATE")
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def active(db: sqlite3.Connection) -> dict:
        return dict(db.execute("SELECT * FROM policies ORDER BY version DESC LIMIT 1").fetchone())

    def policies(self) -> list[dict]:
        with self.connection() as db:
            return [dict(row) for row in db.execute("SELECT * FROM policies ORDER BY version DESC")]

    def start(
        self,
        family: str,
        scenario: str,
        manifest: str,
        parent: str | None = None,
    ) -> tuple[dict, dict]:
        run_id = identifier()
        with self.connection(write=True) as db:
            policy = self.active(db)
            if policy["candidate"]:
                candidate = db.execute(
                    "SELECT manifest FROM candidates WHERE id = ?", (policy["candidate"],)
                ).fetchone()
                if candidate is None or candidate["manifest"] != manifest:
                    raise StateError("The active policy is incompatible with this corpus.")
            if parent:
                original = self.get_run(parent, db)
                if (
                    original["parent"]
                    or original["status"] != "blocked"
                    or original["draft"] is not None
                    or policy["version"] <= original["version"]
                    or policy["rule"] != VERIFIED_POLICY
                    or original["family"] != family
                    or original["scenario"] != scenario
                    or original["checkpoint"]["manifest"] != manifest
                    or original["checkpoint"]["retry_budget"] != 1
                ):
                    raise StateError(
                        "Retry requires a pre-effect checkpoint and newer verified policy."
                    )
                checkpoint_body = {
                    key: value for key, value in original["checkpoint"].items() if key != "digest"
                }
                if digest(checkpoint_body) != original["checkpoint"]["digest"]:
                    raise StateError("Checkpoint integrity check failed.")
                if db.execute("SELECT 1 FROM runs WHERE parent = ?", (parent,)).fetchone():
                    raise StateError("This checkpoint already has a retry.")
            created = timestamp()
            db.execute(
                "INSERT INTO runs VALUES (?, ?, ?, ?, ?, ?, NULL)",
                (run_id, family, scenario, parent, policy["version"], created),
            )
        return {
            "id": run_id,
            "family": family,
            "scenario": scenario,
            "parent": parent,
            "version": policy["version"],
            "created": created,
        }, policy

    def save_checkpoint(self, run_id: str, checkpoint: dict) -> None:
        with self.connection(write=True) as db:
            db.execute("INSERT INTO checkpoints VALUES (?, ?)", (run_id, json.dumps(checkpoint)))

    def finish(self, record: dict) -> dict:
        with self.connection(write=True) as db:
            checkpoint = db.execute(
                "SELECT payload FROM checkpoints WHERE run_id = ?",
                (record["id"],),
            ).fetchone()
            if checkpoint is None or json.loads(checkpoint["payload"]) != record["checkpoint"]:
                raise StateError("Run checkpoint did not match the effect boundary.")
            if record["draft"] is not None:
                effect_key = record["checkpoint"]["effect_key"]
                db.execute(
                    "INSERT INTO drafts VALUES (?, ?, ?)",
                    (effect_key, record["id"], json.dumps(record["draft"])),
                )
            update = db.execute(
                "UPDATE runs SET result = ? WHERE id = ? AND result IS NULL",
                (json.dumps(record), record["id"]),
            )
            if update.rowcount != 1:
                raise StateError("The run has already terminated.")
        return record

    def get_run(self, run_id: str, db: sqlite3.Connection | None = None) -> dict:
        if db is None:
            with self.connection() as connection:
                return self.get_run(run_id, connection)
        row = db.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        if row is None:
            raise KeyError(run_id)
        if row["result"] is None:
            return {"id": run_id, "status": "pending", "parent": row["parent"]}
        return json.loads(row["result"])

    def create_candidate(self, run: dict, proposal: dict) -> dict:
        with self.connection(write=True) as db:
            existing = db.execute(
                "SELECT id FROM candidates WHERE run_id = ?",
                (run["id"],),
            ).fetchone()
            if existing:
                return self.get_candidate(existing["id"], db)
            if run["version"] != self.active(db)["version"]:
                raise StateError("The incident policy version has been superseded.")
            candidate_id = identifier()
            body = {
                "incident_run": run["id"],
                "base_version": run["version"],
                "manifest": run["manifest"],
                "proposal": proposal,
                "scope": "procurement",
            }
            db.execute(
                "INSERT INTO candidates VALUES (?, ?, ?, ?, ?, ?, NULL, NULL, NULL, ?)",
                (
                    candidate_id,
                    run["id"],
                    run["version"],
                    run["manifest"],
                    json.dumps(proposal),
                    digest(body),
                    timestamp(),
                ),
            )
            return self.get_candidate(candidate_id, db)

    def candidate_for_run(self, run_id: str) -> dict | None:
        with self.connection() as db:
            row = db.execute("SELECT id FROM candidates WHERE run_id = ?", (run_id,)).fetchone()
            return self.get_candidate(row["id"], db) if row else None

    def get_candidate(self, candidate_id: str, db: sqlite3.Connection | None = None) -> dict:
        if db is None:
            with self.connection() as connection:
                return self.get_candidate(candidate_id, connection)
        row = db.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,)).fetchone()
        if row is None:
            raise KeyError(candidate_id)
        candidate = dict(row)
        candidate["proposal"] = json.loads(row["proposal"])
        candidate["report"] = json.loads(row["report"]) if row["report"] else None
        if row["activated"]:
            candidate["status"] = (
                "active" if row["id"] == self.active(db)["candidate"] else "superseded"
            )
        elif candidate["report"]:
            candidate["status"] = "validated" if candidate["report"]["passed"] else "rejected"
        else:
            candidate["status"] = "proposed"
        return candidate

    def save_report(self, candidate_id: str, report: dict) -> dict:
        with self.connection(write=True) as db:
            candidate = self.get_candidate(candidate_id, db)
            if candidate["report"] is not None:
                return candidate
            if candidate["base_version"] != self.active(db)["version"]:
                raise StateError("The candidate base version changed during validation.")
            db.execute(
                "UPDATE candidates SET report = ?, report_digest = ? WHERE id = ?",
                (json.dumps(report), digest(report), candidate_id),
            )
            return self.get_candidate(candidate_id, db)

    def approve(
        self,
        candidate_id: str,
        policy_digest: str,
        report_digest: str,
        manifest: str,
        actor: str,
    ) -> dict:
        with self.connection(write=True) as db:
            candidate = self.get_candidate(candidate_id, db)
            current = self.active(db)
            approval_matches = (
                candidate["status"] == "validated"
                and candidate["base_version"] == current["version"]
                and candidate["manifest"] == manifest
                and policy_digest == candidate["digest"]
                and report_digest == candidate["report_digest"]
                and report_digest == digest(candidate["report"])
                and candidate["report"]["candidate_digest"] == policy_digest
                and candidate["proposal"]["rule"] == VERIFIED_POLICY
            )
            if not approval_matches:
                raise StateError(
                    "Approval requires the current, validated candidate and exact digests."
                )
            version = current["version"] + 1
            db.execute(
                "INSERT INTO policies VALUES (?, ?, ?, ?, ?, ?)",
                (version, VERIFIED_POLICY, current["version"], candidate_id, actor, timestamp()),
            )
            db.execute("UPDATE candidates SET activated = ? WHERE id = ?", (version, candidate_id))
            return self.get_candidate(candidate_id, db)

    def rollback(self, version: int, manifest: str) -> dict:
        with self.connection(write=True) as db:
            current = self.active(db)
            target = db.execute("SELECT * FROM policies WHERE version = ?", (version,)).fetchone()
            if not target or current["version"] == version:
                raise StateError("Choose a prior compatible policy version.")
            if target["candidate"]:
                candidate = self.get_candidate(target["candidate"], db)
                if candidate["manifest"] != manifest or candidate["status"] != "superseded":
                    raise StateError("The prior policy is incompatible with this corpus.")
            db.execute(
                "INSERT INTO policies VALUES (?, ?, ?, ?, 'owner:rollback', ?)",
                (
                    current["version"] + 1,
                    target["rule"],
                    current["version"],
                    target["candidate"],
                    timestamp(),
                ),
            )
            return self.active(db)
