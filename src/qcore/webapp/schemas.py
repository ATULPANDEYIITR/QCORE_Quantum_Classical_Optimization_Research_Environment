"""Validated request schemas for the QCORE application API."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class _Request(BaseModel):
    class Config:
        extra = "forbid"


class ProblemRequest(_Request):
    problem: dict[str, Any]
    name: str | None = Field(default=None, max_length=120)


class SolveRequest(ProblemRequest):
    algorithm: Literal["exact", "anneal", "qaoa"] = "exact"
    seed: int | None = 7
    iterations: int = Field(default=10_000, ge=1, le=1_000_000)
    start_temperature: float = Field(default=5.0, gt=0, le=1_000_000)
    end_temperature: float = Field(default=0.01, gt=0, le=1_000_000)
    max_variables: int = Field(default=20, ge=1, le=22)
    depth: int = Field(default=1, ge=1, le=5)
    search_steps: int = Field(default=32, ge=1, le=128)
    max_qubits: int = Field(default=14, ge=1, le=14)
    top_k: int = Field(default=10, ge=1, le=100)


class SampleRequest(ProblemRequest):
    gammas: list[float] = Field(min_items=1, max_items=5)
    betas: list[float] = Field(min_items=1, max_items=5)
    shots: int = Field(default=1_000, ge=1, le=100_000)
    seed: int | None = 7
    max_qubits: int = Field(default=14, ge=1, le=14)


class BenchmarkRequest(ProblemRequest):
    repeats: int = Field(default=3, ge=1, le=20)
    seed: int = 7
    iterations: int = Field(default=10_000, ge=1, le=1_000_000)
    include_qaoa: bool = False
    depth: int = Field(default=1, ge=1, le=5)
    search_steps: int = Field(default=16, ge=1, le=128)
    max_exact_variables: int = Field(default=18, ge=1, le=20)
    max_qubits: int = Field(default=12, ge=1, le=14)
