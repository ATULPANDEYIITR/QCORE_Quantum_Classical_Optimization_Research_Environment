from __future__ import annotations

import json
import sqlite3

from fastapi.testclient import TestClient

from qcore.model import QUBO
from qcore.webapp.app import create_app
from qcore.webapp.database import ExperimentStore
from qcore.webapp.server import _is_loopback, run

PROBLEM = {
    "variables": ["x", "y"],
    "terms": [
        {"variables": ["x"], "coefficient": -1.0},
        {"variables": ["y"], "coefficient": -1.0},
        {"variables": ["x", "y"], "coefficient": 2.0},
    ],
}


def make_client(tmp_path, token: str | None = None) -> TestClient:
    return TestClient(
        create_app(database_path=tmp_path / "qcore-test.sqlite3", api_token=token),
        base_url="http://127.0.0.1",
    )


def test_browser_shell_health_and_security_headers(tmp_path) -> None:
    with make_client(tmp_path) as client:
        page = client.get("/")
        assert page.status_code == 200
        assert "QCORE Research Workbench" in page.text
        assert page.headers["X-Content-Type-Options"] == "nosniff"
        assert page.headers["X-Frame-Options"] == "DENY"
        rejected_host = client.get("/", headers={"Host": "untrusted.example"})
        assert rejected_host.status_code == 400

        health = client.get("/api/v1/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"
        assert health.json()["storage"] == "sqlite"
        assert health.json()["authentication_required"] is False


def test_validate_and_convert_endpoints(tmp_path) -> None:
    with make_client(tmp_path) as client:
        validated = client.post("/api/v1/validate", json={"problem": PROBLEM})
        assert validated.status_code == 200
        assert validated.json()["valid"] is True
        assert validated.json()["num_variables"] == 2
        assert len(validated.json()["problem_sha256"]) == 64

        converted = client.post("/api/v1/convert/ising", json={"problem": PROBLEM})
        assert converted.status_code == 200
        assert converted.json()["target_format"] == "ising"
        assert len(converted.json()["model"]["fields"]) == 2


def test_solver_job_limit_returns_retryable_response(tmp_path) -> None:
    application = create_app(
        database_path=tmp_path / "limited.sqlite3",
        max_concurrent_jobs=1,
    )
    with TestClient(application, base_url="http://127.0.0.1") as client:
        assert client.get("/api/v1/health").json()["max_concurrent_jobs"] == 1
        assert application.state.solver_slots.acquire(blocking=False)
        try:
            response = client.post(
                "/api/v1/solve",
                json={"problem": PROBLEM, "algorithm": "exact"},
            )
        finally:
            application.state.solver_slots.release()

        assert response.status_code == 429
        assert response.headers["Retry-After"] == "2"


def test_solve_persists_complete_experiment_and_delete(tmp_path) -> None:
    with make_client(tmp_path) as client:
        response = client.post(
            "/api/v1/solve",
            json={
                "problem": PROBLEM,
                "name": "API regression",
                "algorithm": "exact",
                "max_variables": 10,
            },
        )
        assert response.status_code == 200
        payload = response.json()
        assert payload["result"]["energy"] == -1.0
        experiment_id = payload["experiment"]["id"]
        assert len(payload["experiment"]["problem_sha256"]) == 64

        listed = client.get("/api/v1/experiments")
        assert listed.status_code == 200
        assert listed.json()["total"] == 1
        assert listed.json()["items"][0]["id"] == experiment_id
        assert listed.json()["items"][0]["summary"]["energy"] == -1.0

        detail = client.get(f"/api/v1/experiments/{experiment_id}")
        assert detail.status_code == 200
        assert detail.json()["problem"] == QUBO.from_dict(PROBLEM).to_dict()
        exported = client.get(f"/api/v1/experiments/{experiment_id}/export")
        assert exported.status_code == 200
        assert exported.headers["content-disposition"].endswith(
            f'filename="qcore-{experiment_id}.json"'
        )
        assert exported.json()["result"]["energy"] == -1.0
        assert detail.json()["configuration"]["algorithm"] == "exact"
        assert detail.json()["result"]["bitstring"] in {"01", "10"}

        deleted = client.delete(f"/api/v1/experiments/{experiment_id}")
        assert deleted.json() == {"deleted": True}
        assert client.get(f"/api/v1/experiments/{experiment_id}").status_code == 404


def test_experiment_persists_across_application_instances(tmp_path) -> None:
    database = tmp_path / "persistent.sqlite3"
    with TestClient(create_app(database_path=database), base_url="http://127.0.0.1") as first:
        response = first.post(
            "/api/v1/solve",
            json={"problem": PROBLEM, "algorithm": "exact"},
        )
        assert response.status_code == 200

    with TestClient(
        create_app(database_path=database), base_url="http://127.0.0.1"
    ) as second:
        listing = second.get("/api/v1/experiments")
        assert listing.status_code == 200
        assert listing.json()["total"] == 1


def test_sample_and_benchmark_are_archived(tmp_path) -> None:
    with make_client(tmp_path) as client:
        sample = client.post(
            "/api/v1/sample",
            json={
                "problem": PROBLEM,
                "gammas": [0.4],
                "betas": [0.2],
                "shots": 50,
                "seed": 12,
            },
        )
        assert sample.status_code == 200
        assert sum(sample.json()["result"]["counts"].values()) == 50
        assert sample.json()["experiment"]["algorithm"] == "sample"

        benchmark = client.post(
            "/api/v1/benchmark",
            json={
                "problem": PROBLEM,
                "repeats": 1,
                "iterations": 25,
                "include_qaoa": False,
                "seed": 12,
            },
        )
        assert benchmark.status_code == 200
        assert benchmark.json()["result"]["metadata"]["repeats"] == 1
        assert benchmark.json()["experiment"]["algorithm"] == "benchmark"


def test_invalid_problem_and_limits_return_client_errors(tmp_path) -> None:
    with make_client(tmp_path) as client:
        invalid = client.post("/api/v1/validate", json={"problem": {"variables": [], "terms": []}})
        assert invalid.status_code == 422

        too_many_variables = {
            "variables": [f"x{index}" for index in range(23)],
            "terms": [],
        }
        exact = client.post(
            "/api/v1/solve",
            json={
                "problem": too_many_variables,
                "algorithm": "exact",
                "max_variables": 22,
            },
        )
        assert exact.status_code == 422

        oversized = {"variables": ["x" * (5 * 1024 * 1024 + 100)], "terms": []}
        response = client.post("/api/v1/validate", json={"problem": oversized})
        assert response.status_code == 413


def test_api_rejects_duplicate_keys_and_nonstandard_numeric_tokens(tmp_path) -> None:
    with make_client(tmp_path) as client:
        duplicate = (
            b'{"problem":{"variables":["x"],"terms":[]},'
            b'"name":"first","name":"second"}'
        )
        response = client.post(
            "/api/v1/validate",
            content=duplicate,
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 400
        assert "duplicate JSON object key" in response.json()["detail"]

        nonstandard = (
            b'{"problem":{"variables":["x"],"terms":['
            b'{"variables":["x"],"coefficient":NaN}]}}'
        )
        response = client.post(
            "/api/v1/validate",
            content=nonstandard,
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 400
        assert "non-standard JSON numeric constant" in response.json()["detail"]

        invalid_utf8 = client.post(
            "/api/v1/validate",
            content=bytes([255]),
            headers={"Content-Type": "application/json"},
        )
        assert invalid_utf8.status_code == 400


def test_bearer_token_protects_api_and_docs_are_discoverable(tmp_path) -> None:
    token = "qcore-test-token-" + ("z" * 40)
    with TestClient(
        create_app(database_path=tmp_path / "protected.sqlite3", api_token=token),
        base_url="http://127.0.0.1",
    ) as client:
        assert client.get("/api/v1/health").json()["authentication_required"] is True
        assert client.get("/api/v1/experiments").status_code == 401
        rejected = client.get(
            "/api/v1/experiments", headers={"Authorization": "Bearer wrong"}
        )
        assert rejected.status_code == 401
        assert client.get(
            "/api/v1/experiments",
            headers={"Authorization": f"Bearer {token}"},
        ).status_code == 200
        assert client.get("/api/docs").status_code == 200
        assert client.get("/api/openapi.json").status_code == 200


def test_remote_bind_requires_token_and_loopback_detection(monkeypatch) -> None:
    monkeypatch.delenv("QCORE_API_TOKEN", raising=False)
    assert _is_loopback("127.0.0.1")
    assert _is_loopback("::1")
    assert _is_loopback("localhost")
    assert not _is_loopback("0.0.0.0")
    assert not _is_loopback("192.0.2.10")

    try:
        run("0.0.0.0", 8000)
    except SystemExit as exc:
        assert "Refusing a non-loopback bind" in str(exc)
    else:
        raise AssertionError("remote bind without a token must be rejected")


def test_experiment_listing_filters_and_paginates(tmp_path) -> None:
    with make_client(tmp_path) as client:
        for algorithm in ("exact", "anneal"):
            payload = {"problem": PROBLEM, "algorithm": algorithm, "iterations": 5}
            response = client.post("/api/v1/solve", json=payload)
            assert response.status_code == 200

        filtered = client.get("/api/v1/experiments", params={"algorithm": "anneal"})
        assert filtered.status_code == 200
        assert filtered.json()["total"] == 1
        assert filtered.json()["items"][0]["algorithm"] == "anneal"

        page = client.get("/api/v1/experiments", params={"limit": 1, "offset": 1})
        assert page.status_code == 200
        assert len(page.json()["items"]) == 1


def test_legacy_database_migrates_and_keeps_result_summary(tmp_path) -> None:
    database = tmp_path / "legacy.sqlite3"
    connection = sqlite3.connect(database)
    connection.execute(
        """
        CREATE TABLE experiments (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL,
            algorithm TEXT NOT NULL,
            problem_sha256 TEXT NOT NULL,
            problem_json TEXT NOT NULL,
            configuration_json TEXT NOT NULL,
            result_json TEXT NOT NULL,
            runtime_seconds REAL NOT NULL,
            qcore_version TEXT NOT NULL,
            python_version TEXT NOT NULL
        )
        """
    )
    legacy_problem = json.dumps(PROBLEM, sort_keys=True, separators=(",", ":"))
    connection.execute(
        """
        INSERT INTO experiments (
            id, name, created_at, algorithm, problem_sha256, problem_json,
            configuration_json, result_json, runtime_seconds, qcore_version, python_version
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "legacy-record",
            "Legacy experiment",
            "2026-01-01T00:00:00+00:00",
            "exact",
            "a" * 64,
            legacy_problem,
            "{}",
            json.dumps({"energy": -1.5, "evaluations": 4}),
            0.002,
            "0.2.0",
            "3.12.0",
        ),
    )
    connection.execute("PRAGMA user_version = 1")
    connection.commit()
    connection.close()

    store = ExperimentStore(database)
    listing = store.list()
    assert listing["total"] == 1
    assert listing["items"][0]["summary"] == {"energy": -1.5, "evaluations": 4}

    connection = sqlite3.connect(database)
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    columns = {
        row[1] for row in connection.execute("PRAGMA table_info(experiments)").fetchall()
    }
    connection.close()
    assert version == ExperimentStore.SCHEMA_VERSION
    assert "result_summary_json" in columns


def test_database_refuses_newer_schema_version(tmp_path) -> None:
    database = tmp_path / "future.sqlite3"
    connection = sqlite3.connect(database)
    connection.execute(f"PRAGMA user_version = {ExperimentStore.SCHEMA_VERSION + 1}")
    connection.commit()
    connection.close()

    try:
        ExperimentStore(database)
    except RuntimeError as exc:
        assert "newer than supported" in str(exc)
    else:
        raise AssertionError("newer database schema must be rejected")
