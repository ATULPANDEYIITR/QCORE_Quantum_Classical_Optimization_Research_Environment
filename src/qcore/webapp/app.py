"""FastAPI application exposing QCORE solvers and a browser research workspace."""

from __future__ import annotations

import json
import os
import secrets
import sys
import threading
from contextlib import contextmanager
import time
from hashlib import sha256
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from qcore import (
    __version__,
    benchmark_solvers,
    optimize_qaoa,
    qubo_to_ising,
    sample_qaoa_measurements,
    solve_exact,
    solve_simulated_annealing,
)
from qcore.errors import QCOREError
from qcore.model import QUBO

from .database import ExperimentStore
from .schemas import BenchmarkRequest, ProblemRequest, SampleRequest, SolveRequest

MAX_PROBLEM_BYTES = 5 * 1024 * 1024
STATIC_DIR = Path(__file__).with_name("static")


@contextmanager
def _solver_slot(semaphore: threading.BoundedSemaphore):
    """Reject excess CPU-heavy jobs instead of queuing unbounded work."""

    if not semaphore.acquire(blocking=False):
        raise HTTPException(
            status_code=429,
            detail="The solver is busy. Retry after the active experiment finishes.",
            headers={"Retry-After": "2"},
        )
    try:
        yield
    finally:
        semaphore.release()


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject ambiguous duplicate keys at the HTTP JSON boundary."""

    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"non-standard JSON numeric constant: {value}")


class StrictJSONRoute(APIRoute):
    """Validate raw JSON before FastAPI/Pydantic parses a request body."""

    def get_route_handler(self):
        original_handler = super().get_route_handler()

        async def strict_handler(request: Request):
            is_json_write = request.method in {"POST", "PUT", "PATCH"} and request.headers.get(
                "content-type", ""
            ).lower().startswith("application/json")
            if is_json_write:
                body = bytearray()
                async for chunk in request.stream():
                    body.extend(chunk)
                    if len(body) > MAX_PROBLEM_BYTES + 64 * 1024:
                        raise HTTPException(
                            status_code=413,
                            detail="Request body exceeds the supported size limit",
                        )
                raw = bytes(body)
                request._body = raw
                try:
                    document = raw.decode("utf-8")
                    json.loads(
                        document,
                        object_pairs_hook=_unique_json_object,
                        parse_constant=_reject_json_constant,
                    )
                except (ValueError, UnicodeError) as exc:
                    raise HTTPException(status_code=400, detail=str(exc)) from exc
            return await original_handler(request)

        return strict_handler


def _model_from_payload(payload: dict[str, Any]) -> QUBO:
    try:
        serialized = json.dumps(payload, allow_nan=False, separators=(",", ":"))
    except (TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=422,
            detail="Problem must contain standard JSON values",
        ) from exc
    if len(serialized.encode("utf-8")) > MAX_PROBLEM_BYTES:
        raise HTTPException(status_code=413, detail="Problem document exceeds the 5 MiB limit")
    try:
        return QUBO.from_dict(payload)
    except (QCOREError, TypeError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


def _save_experiment(
    store: ExperimentStore,
    *,
    name: str | None,
    algorithm: str,
    model: QUBO,
    configuration: dict[str, Any],
    result: dict[str, Any],
    runtime_seconds: float,
) -> dict[str, Any]:
    return store.create(
        name=name,
        algorithm=algorithm,
        problem=model.to_dict(),
        configuration=configuration,
        result=result,
        runtime_seconds=runtime_seconds,
        qcore_version=__version__,
        python_version=sys.version.split()[0],
    )


def create_app(
    database_path: str | Path | None = None,
    api_token: str | None = None,
    allowed_hosts: list[str] | None = None,
    max_concurrent_jobs: int | None = None,
) -> FastAPI:
    """Create an application instance; injectable storage and token support tests."""

    token = api_token if api_token is not None else os.environ.get("QCORE_API_TOKEN")
    if token and len(token) < 32:
        raise ValueError("QCORE_API_TOKEN must contain at least 32 characters")
    store = ExperimentStore(database_path)
    configured_jobs = (
        max_concurrent_jobs
        if max_concurrent_jobs is not None
        else int(os.environ.get("QCORE_MAX_CONCURRENT_JOBS", "1"))
    )
    if not 1 <= configured_jobs <= 4:
        raise ValueError("QCORE_MAX_CONCURRENT_JOBS must be between 1 and 4")
    solver_slots = threading.BoundedSemaphore(configured_jobs)

    application = FastAPI(
        title="QCORE Research Workbench",
        summary="A local-first browser workspace for reproducible QUBO experiments.",
        version=__version__,
        docs_url="/api/docs",
        redoc_url=None,
        openapi_url="/api/openapi.json",
    )
    application.router.route_class = StrictJSONRoute
    configured_hosts = allowed_hosts or [
        item.strip()
        for item in os.environ.get(
            "QCORE_ALLOWED_HOSTS", "127.0.0.1,localhost,[::1]"
        ).split(",")
        if item.strip()
    ]
    application.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=configured_hosts,
    )
    application.state.allowed_hosts = configured_hosts
    application.state.solver_slots = solver_slots
    application.state.max_concurrent_jobs = configured_jobs
    application.state.experiment_store = store
    application.state.api_token_required = bool(token)

    @application.middleware("http")
    async def security_middleware(request: Request, call_next):
        path = request.url.path
        protected_path = path.startswith("/api/") and path not in {
            "/api/v1/health", "/api/docs", "/api/openapi.json"
        }
        if token and protected_path:
            authorization = request.headers.get("authorization", "")
            scheme, separator, supplied = authorization.partition(" ")
            if (
                not separator
                or scheme.lower() != "bearer"
                or not secrets.compare_digest(supplied, token)
            ):
                return JSONResponse(
                    status_code=401,
                    content={"detail": "A valid bearer token is required"},
                    headers={"WWW-Authenticate": "Bearer"},
                )

        content_length = request.headers.get("content-length")
        if content_length and request.method in {"POST", "PUT", "PATCH"}:
            try:
                oversized = int(content_length) > MAX_PROBLEM_BYTES + 64 * 1024
            except ValueError:
                oversized = True
            if oversized:
                return JSONResponse(
                    status_code=413,
                    content={"detail": "Request body exceeds the supported size limit"},
                )

        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        content_policy = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; object-src 'none'; "
            "base-uri 'self'; frame-ancestors 'none'"
        )
        if path == "/api/docs":
            content_policy = (
                "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
                "img-src 'self' data: https://fastapi.tiangolo.com; connect-src 'self'; "
                "object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
            )
        response.headers.setdefault("Content-Security-Policy", content_policy)
        if path.startswith("/api/") or path == "/":
            response.headers.setdefault("Cache-Control", "no-store")
        return response

    application.mount("/assets", StaticFiles(directory=STATIC_DIR), name="assets")

    @application.get("/", include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(STATIC_DIR / "index.html")

    @application.get("/api/v1/health", tags=["system"])
    def health() -> dict[str, Any]:
        try:
            store.check()
        except Exception as exc:
            raise HTTPException(
                status_code=503, detail="Experiment storage is unavailable"
            ) from exc
        return {
            "status": "ok",
            "application": "QCORE Research Workbench",
            "version": __version__,
            "storage": "sqlite",
            "authentication_required": bool(token),
            "max_concurrent_jobs": configured_jobs,
        }

    @application.post("/api/v1/validate", tags=["problems"])
    def validate_problem(request: ProblemRequest) -> dict[str, Any]:
        model = _model_from_payload(request.problem)
        variable_count = model.num_variables
        possible_pairs = variable_count * (variable_count + 1) / 2
        return {
            "valid": True,
            "num_variables": variable_count,
            "num_terms": len(model.terms),
            "density": len(model.terms) / possible_pairs if possible_pairs else 0.0,
            "variables": list(model.variables),
            "problem_sha256": sha256(
                json.dumps(
                    model.to_dict(),
                    allow_nan=False,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode("utf-8")
            ).hexdigest(),
        }

    @application.post("/api/v1/solve", tags=["experiments"])
    def solve_problem(request: SolveRequest) -> dict[str, Any]:
        model = _model_from_payload(request.problem)
        configuration = request.dict(exclude={"problem", "name"})
        started = time.perf_counter()
        try:
            with _solver_slot(solver_slots):
                if request.algorithm == "exact":
                    result_object = solve_exact(model, max_variables=request.max_variables)
                elif request.algorithm == "anneal":
                    result_object = solve_simulated_annealing(
                        model,
                        iterations=request.iterations,
                        start_temperature=request.start_temperature,
                        end_temperature=request.end_temperature,
                        seed=request.seed,
                    )
                else:
                    result_object = optimize_qaoa(
                        model,
                        depth=request.depth,
                        search_steps=request.search_steps,
                        seed=request.seed,
                        max_qubits=request.max_qubits,
                        top_k=request.top_k,
                    )
                result = result_object.to_dict()
        except (QCOREError, ValueError, OverflowError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        elapsed = time.perf_counter() - started
        experiment = _save_experiment(
            store,
            name=request.name,
            algorithm=request.algorithm,
            model=model,
            configuration=configuration,
            result=result,
            runtime_seconds=elapsed,
        )
        return {"result": result, "experiment": experiment}

    @application.post("/api/v1/convert/ising", tags=["problems"])
    def convert_problem(request: ProblemRequest) -> dict[str, Any]:
        model = _model_from_payload(request.problem)
        try:
            converted = qubo_to_ising(model)
        except (QCOREError, ValueError, OverflowError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        return {
            "source_format": "qubo",
            "target_format": "ising",
            "mapping": "spin = 1 - 2 * bit",
            "model": converted.to_dict(),
        }

    @application.post("/api/v1/sample", tags=["experiments"])
    def sample_problem(request: SampleRequest) -> dict[str, Any]:
        model = _model_from_payload(request.problem)
        configuration = request.dict(exclude={"problem", "name"})
        started = time.perf_counter()
        try:
            with _solver_slot(solver_slots):
                sampled = sample_qaoa_measurements(
                    model,
                    request.gammas,
                    request.betas,
                    shots=request.shots,
                    seed=request.seed,
                    max_qubits=request.max_qubits,
                )
                result = sampled.to_dict()
        except (QCOREError, ValueError, OverflowError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        elapsed = time.perf_counter() - started
        experiment = _save_experiment(
            store,
            name=request.name,
            algorithm="sample",
            model=model,
            configuration=configuration,
            result=result,
            runtime_seconds=elapsed,
        )
        return {"result": result, "experiment": experiment}

    @application.post("/api/v1/benchmark", tags=["experiments"])
    def benchmark_problem(request: BenchmarkRequest) -> dict[str, Any]:
        model = _model_from_payload(request.problem)
        configuration = request.dict(exclude={"problem", "name"})
        started = time.perf_counter()
        try:
            with _solver_slot(solver_slots):
                result = benchmark_solvers(
                    model,
                    repeats=request.repeats,
                    seed=request.seed,
                    annealing_iterations=request.iterations,
                    include_qaoa=request.include_qaoa,
                    qaoa_depth=request.depth,
                    qaoa_search_steps=request.search_steps,
                    max_exact_variables=request.max_exact_variables,
                    max_qubits=request.max_qubits,
                )
        except (QCOREError, ValueError, OverflowError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        elapsed = time.perf_counter() - started
        experiment = _save_experiment(
            store,
            name=request.name,
            algorithm="benchmark",
            model=model,
            configuration=configuration,
            result=result,
            runtime_seconds=elapsed,
        )
        return {"result": result, "experiment": experiment}

    @application.get("/api/v1/experiments", tags=["experiments"])
    def list_experiments(
        limit: int = Query(default=25, ge=1, le=100),
        offset: int = Query(default=0, ge=0),
        algorithm: str | None = Query(default=None, max_length=32),
    ) -> dict[str, Any]:
        return store.list(limit=limit, offset=offset, algorithm=algorithm)

    @application.get("/api/v1/experiments/{experiment_id}", tags=["experiments"])
    def get_experiment(experiment_id: str) -> dict[str, Any]:
        experiment = store.get(experiment_id)
        if experiment is None:
            raise HTTPException(status_code=404, detail="Experiment not found")
        return experiment

    @application.get(
        "/api/v1/experiments/{experiment_id}/export",
        tags=["experiments"],
    )
    def export_experiment(experiment_id: str) -> JSONResponse:
        experiment = store.get(experiment_id)
        if experiment is None:
            raise HTTPException(status_code=404, detail="Experiment not found")
        return JSONResponse(
            content=experiment,
            headers={
                "Content-Disposition": f'attachment; filename="qcore-{experiment_id}.json"'
            },
        )

    @application.delete("/api/v1/experiments/{experiment_id}", tags=["experiments"])
    def delete_experiment(experiment_id: str) -> dict[str, bool]:
        if not store.delete(experiment_id):
            raise HTTPException(status_code=404, detail="Experiment not found")
        return {"deleted": True}

    return application
