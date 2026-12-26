"""SQLite-backed, auditable storage for QCORE experiments."""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any


class ExperimentStore:
    """Store immutable experiment inputs and outputs in a local SQLite database."""

    SCHEMA_VERSION = 2

    def __init__(self, database_path: str | Path | None = None) -> None:
        configured = database_path or os.environ.get("QCORE_DATABASE")
        self.path = (
            Path(configured).expanduser()
            if configured
            else Path.home() / ".qcore" / "experiments.sqlite3"
        )
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA busy_timeout = 10000")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connection() as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            version = int(connection.execute("PRAGMA user_version").fetchone()[0])
            if version > self.SCHEMA_VERSION:
                raise RuntimeError(
                    f"database schema {version} is newer than supported "
                    f"schema {self.SCHEMA_VERSION}"
                )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS experiments (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    algorithm TEXT NOT NULL,
                    problem_sha256 TEXT NOT NULL,
                    problem_json TEXT NOT NULL,
                    configuration_json TEXT NOT NULL,
                    result_json TEXT NOT NULL,
                    result_summary_json TEXT NOT NULL DEFAULT '{}',
                    runtime_seconds REAL NOT NULL,
                    qcore_version TEXT NOT NULL,
                    python_version TEXT NOT NULL
                )
                """
            )
            columns = {
                row["name"]
                for row in connection.execute("PRAGMA table_info(experiments)").fetchall()
            }
            if "result_summary_json" not in columns:
                connection.execute(
                    "ALTER TABLE experiments ADD COLUMN result_summary_json "
                    "TEXT NOT NULL DEFAULT '{}'"
                )
                rows = connection.execute(
                    "SELECT id, result_json FROM experiments"
                ).fetchall()
                for row in rows:
                    summary = self._summary(json.loads(row["result_json"]))
                    connection.execute(
                        "UPDATE experiments SET result_summary_json = ? WHERE id = ?",
                        (self._canonical_json(summary), row["id"]),
                    )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_experiments_created "
                "ON experiments(created_at DESC, id DESC)"
            )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_experiments_algorithm "
                "ON experiments(algorithm, created_at DESC)"
            )
            connection.execute(f"PRAGMA user_version = {self.SCHEMA_VERSION}")
        try:
            os.chmod(self.path, 0o600)
        except OSError:
            # File-mode enforcement is platform dependent; deployments should
            # keep the containing data directory private as documented.
            pass

    @staticmethod
    def _canonical_json(payload: Any) -> str:
        return json.dumps(
            payload,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        )

    def create(
        self,
        *,
        name: str | None,
        algorithm: str,
        problem: dict[str, Any],
        configuration: dict[str, Any],
        result: dict[str, Any],
        runtime_seconds: float,
        qcore_version: str,
        python_version: str,
    ) -> dict[str, Any]:
        problem_json = self._canonical_json(problem)
        configuration_json = self._canonical_json(configuration)
        result_json = self._canonical_json(result)
        result_summary_json = self._canonical_json(self._summary(result))
        problem_hash = sha256(problem_json.encode("utf-8")).hexdigest()
        experiment_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        display_name = (name or "").strip()[:120] or f"{algorithm} experiment"

        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO experiments (
                    id, name, created_at, algorithm, problem_sha256, problem_json,
                    configuration_json, result_json, result_summary_json, runtime_seconds,
                    qcore_version, python_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    experiment_id,
                    display_name,
                    created_at,
                    algorithm,
                    problem_hash,
                    problem_json,
                    configuration_json,
                    result_json,
                    result_summary_json,
                    float(runtime_seconds),
                    qcore_version,
                    python_version,
                ),
            )

        return {
            "id": experiment_id,
            "name": display_name,
            "created_at": created_at,
            "algorithm": algorithm,
            "problem_sha256": problem_hash,
            "runtime_seconds": float(runtime_seconds),
            "qcore_version": qcore_version,
            "python_version": python_version,
        }

    @staticmethod
    def _summary(result: dict[str, Any]) -> dict[str, Any]:
        keys = ("energy", "expected_energy", "mean_energy", "best_energy")
        summary = {key: result[key] for key in keys if key in result}
        if "evaluations" in result:
            summary["evaluations"] = result["evaluations"]
        if "shots" in result:
            summary["shots"] = result["shots"]
        reference = result.get("reference")
        if isinstance(reference, dict) and "energy" in reference:
            summary["reference_energy"] = reference["energy"]
        return summary

    def list(
        self,
        *,
        limit: int = 25,
        offset: int = 0,
        algorithm: str | None = None,
    ) -> dict[str, Any]:
        where = ""
        params: list[Any] = []
        if algorithm:
            where = "WHERE algorithm = ?"
            params.append(algorithm)
        with self._connection() as connection:
            total = int(
                connection.execute(
                    f"SELECT COUNT(*) FROM experiments {where}", params
                ).fetchone()[0]
            )
            rows = connection.execute(
                f"""
                SELECT id, name, created_at, algorithm, problem_sha256,
                       runtime_seconds, qcore_version, python_version, result_summary_json
                FROM experiments {where}
                ORDER BY created_at DESC, id DESC
                LIMIT ? OFFSET ?
                """,
                [*params, limit, offset],
            ).fetchall()

        items = []
        for row in rows:
            summary = json.loads(row["result_summary_json"])
            items.append(
                {
                    "id": row["id"],
                    "name": row["name"],
                    "created_at": row["created_at"],
                    "algorithm": row["algorithm"],
                    "problem_sha256": row["problem_sha256"],
                    "runtime_seconds": row["runtime_seconds"],
                    "qcore_version": row["qcore_version"],
                    "python_version": row["python_version"],
                    "summary": summary,
                }
            )
        return {"items": items, "total": total, "limit": limit, "offset": offset}

    def get(self, experiment_id: str) -> dict[str, Any] | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM experiments WHERE id = ?", (experiment_id,)
            ).fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "name": row["name"],
            "created_at": row["created_at"],
            "algorithm": row["algorithm"],
            "problem_sha256": row["problem_sha256"],
            "problem": json.loads(row["problem_json"]),
            "configuration": json.loads(row["configuration_json"]),
            "result": json.loads(row["result_json"]),
            "runtime_seconds": row["runtime_seconds"],
            "qcore_version": row["qcore_version"],
            "python_version": row["python_version"],
        }

    def delete(self, experiment_id: str) -> bool:
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM experiments WHERE id = ?", (experiment_id,)
            )
            return cursor.rowcount == 1

    def check(self) -> bool:
        with self._connection() as connection:
            return connection.execute("SELECT 1").fetchone()[0] == 1
