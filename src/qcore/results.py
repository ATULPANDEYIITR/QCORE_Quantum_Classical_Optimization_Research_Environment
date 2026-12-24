"""Serializable result types shared by the QCORE solvers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class SolveResult:
    """Result from a classical optimizer."""

    algorithm: str
    bitstring: str
    assignment: dict[str, int]
    energy: float
    evaluations: int
    metadata: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "algorithm": self.algorithm,
            "bitstring": self.bitstring,
            "assignment": dict(self.assignment),
            "energy": self.energy,
            "evaluations": self.evaluations,
            "metadata": dict(self.metadata),
        }


@dataclass(frozen=True, slots=True)
class QAOAResult:
    """Expected objective and leading basis outcomes from a QAOA statevector."""

    expected_energy: float
    gammas: tuple[float, ...]
    betas: tuple[float, ...]
    top_outcomes: tuple[dict[str, Any], ...]
    evaluations: int
    metadata: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "algorithm": "qaoa-statevector",
            "expected_energy": self.expected_energy,
            "gammas": list(self.gammas),
            "betas": list(self.betas),
            "top_outcomes": [dict(item) for item in self.top_outcomes],
            "evaluations": self.evaluations,
            "metadata": dict(self.metadata),
        }
