"""Finite-shot measurement sampling from QAOA statevector probabilities."""

from __future__ import annotations

import random
from typing import Any

from .errors import SolverConfigurationError
from .model import QUBO
from .qaoa import simulate_qaoa
from .results import MeasurementResult


def sample_qaoa_measurements(
    qubo: QUBO,
    gammas: tuple[float, ...] | list[float],
    betas: tuple[float, ...] | list[float],
    *,
    shots: int = 1_000,
    seed: int | None = 7,
    max_qubits: int = 14,
) -> MeasurementResult:
    """Draw seeded bitstring samples from an exact classical QAOA distribution.

    This method samples a statevector distribution. It does not model device
    noise, readout error, or quantum hardware execution.
    """

    if isinstance(shots, bool) or not isinstance(shots, int) or not 1 <= shots <= 5_000_000:
        raise SolverConfigurationError("shots must be an integer between 1 and 5,000,000")
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise SolverConfigurationError("seed must be an integer or None")
    if isinstance(max_qubits, bool) or not isinstance(max_qubits, int) or max_qubits < 1:
        raise SolverConfigurationError("max_qubits must be a positive integer")
    if qubo.num_variables > max_qubits:
        raise SolverConfigurationError(
            f"measurement statevector limit is {max_qubits} qubits; model has {qubo.num_variables}"
        )

    outcomes = simulate_qaoa(
        qubo,
        gammas,
        betas,
        max_qubits=max_qubits,
        top_k=1 << qubo.num_variables,
    ).top_outcomes
    rng = random.Random(seed)
    samples = rng.choices(
        outcomes,
        weights=[outcome["probability"] for outcome in outcomes],
        k=shots,
    )

    counts: dict[str, int] = {}
    energies: dict[str, float] = {}
    for outcome in outcomes:
        bitstring = str(outcome["bitstring"])
        energies[bitstring] = float(outcome["energy"])
    for sample in samples:
        bitstring = str(sample["bitstring"])
        counts[bitstring] = counts.get(bitstring, 0) + 1

    empirical = {
        bitstring: count / shots
        for bitstring, count in sorted(counts.items())
    }
    mean_energy = sum(energies[bitstring] * count for bitstring, count in counts.items()) / shots
    best_bitstring = min(counts, key=lambda bits: (energies[bits], bits))
    expected = sum(
        float(outcome["probability"]) * float(outcome["energy"])
        for outcome in outcomes
    )
    metadata: dict[str, Any] = {
        "sampler": "python_random_weighted_sampling",
        "source_distribution": "exact_classical_statevector",
        "hardware_execution": False,
        "noise_model": None,
        "unique_bitstrings_observed": len(counts),
    }
    return MeasurementResult(
        shots=shots,
        seed=seed,
        counts=dict(sorted(counts.items())),
        empirical_probabilities=empirical,
        mean_energy=mean_energy,
        expected_energy=expected,
        best_bitstring=best_bitstring,
        best_energy=energies[best_bitstring],
        metadata=metadata,
    )
