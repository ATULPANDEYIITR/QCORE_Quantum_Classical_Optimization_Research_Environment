"""Seeded simulated annealing for QUBO models."""

from __future__ import annotations

import math
import random

from .errors import SolverConfigurationError
from .model import QUBO
from .results import SolveResult


def solve_simulated_annealing(
    qubo: QUBO,
    *,
    iterations: int = 10_000,
    start_temperature: float = 5.0,
    end_temperature: float = 0.01,
    seed: int | None = 7,
) -> SolveResult:
    """Minimize a QUBO with a geometric cooling schedule and single-bit moves."""

    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
        raise SolverConfigurationError("iterations must be a positive integer")
    temperatures = (("start_temperature", start_temperature), ("end_temperature", end_temperature))
    for name, value in temperatures:
        invalid = (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value <= 0
        )
        if invalid:
            raise SolverConfigurationError(f"{name} must be a positive finite number")
    if start_temperature < end_temperature:
        raise SolverConfigurationError(
            "start_temperature must be greater than or equal to end_temperature"
        )
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise SolverConfigurationError("seed must be an integer or None")

    rng = random.Random(seed)
    current = [rng.randrange(2) for _ in range(qubo.num_variables)]
    current_energy = qubo.evaluate(current)
    best = current.copy()
    best_energy = current_energy
    evaluations = 1

    for step in range(iterations):
        index = rng.randrange(qubo.num_variables)
        delta = qubo.flip_delta(current, index)
        fraction = step / max(1, iterations - 1)
        temperature = start_temperature * (end_temperature / start_temperature) ** fraction
        accept = delta <= 0 or rng.random() < math.exp(-delta / temperature)
        if accept:
            current[index] = 1 - current[index]
            current_energy += delta
            if not math.isfinite(current_energy):
                current_energy = qubo.evaluate(current)
        evaluations += 1
        candidate = "".join(str(bit) for bit in current)
        best_string = "".join(str(bit) for bit in best)
        improved = current_energy < best_energy or (
            current_energy == best_energy and candidate < best_string
        )
        if improved:
            best = current.copy()
            best_energy = current_energy

    best_bits = "".join(str(bit) for bit in best)
    return SolveResult(
        algorithm="simulated_annealing",
        bitstring=best_bits,
        assignment=qubo.assignment_from_bits(best_bits),
        energy=best_energy,
        evaluations=evaluations,
        metadata={
            "iterations": iterations,
            "start_temperature": float(start_temperature),
            "end_temperature": float(end_temperature),
            "seed": seed,
            "cooling_schedule": "geometric",
            "move": "single_bit_flip",
        },
    )
