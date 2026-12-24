"""Small-instance QAOA simulation using a dependency-free statevector."""

from __future__ import annotations

import math
import random

from .errors import SolverConfigurationError
from .model import QUBO
from .results import QAOAResult


def _validate_qaoa_configuration(
    qubo: QUBO,
    max_qubits: int,
    top_k: int,
) -> None:
    if isinstance(max_qubits, bool) or not isinstance(max_qubits, int) or max_qubits < 1:
        raise SolverConfigurationError("max_qubits must be a positive integer")
    if qubo.num_variables > max_qubits:
        raise SolverConfigurationError(
            f"statevector limit is {max_qubits} qubits; model has {qubo.num_variables}"
        )
    if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 1:
        raise SolverConfigurationError("top_k must be a positive integer")


def _angles(values: tuple[float, ...] | list[float], name: str) -> tuple[float, ...]:
    if isinstance(values, (str, bytes)) or not isinstance(values, (tuple, list)) or not values:
        raise SolverConfigurationError(f"{name} must be a non-empty sequence of finite angles")
    normalized: list[float] = []
    for value in values:
        invalid = (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        )
        if invalid:
            raise SolverConfigurationError(f"{name} must contain only finite real numbers")
        normalized.append(float(value))
    return tuple(normalized)


def simulate_qaoa(
    qubo: QUBO,
    gammas: tuple[float, ...] | list[float],
    betas: tuple[float, ...] | list[float],
    *,
    max_qubits: int = 16,
    top_k: int = 10,
) -> QAOAResult:
    """Simulate p QAOA layers exactly and return the output distribution.

    This is a classical statevector simulator with O(2**n) memory and
    O(p*n*2**n) mixer work. It does not execute on quantum hardware.
    """

    gamma_values = _angles(gammas, "gammas")
    beta_values = _angles(betas, "betas")
    if len(gamma_values) != len(beta_values):
        raise SolverConfigurationError("gammas and betas must have the same non-zero depth")
    _validate_qaoa_configuration(qubo, max_qubits, top_k)

    n = qubo.num_variables
    dimension = 1 << n
    bitstrings = [format(index, f"0{n}b") for index in range(dimension)]
    energies = [qubo.evaluate(bits) for bits in bitstrings]
    amplitude = 1.0 / math.sqrt(dimension)
    state = [complex(amplitude, 0.0) for _ in range(dimension)]

    for gamma, beta in zip(gamma_values, beta_values, strict=True):
        phased_state = []
        for value, energy in zip(state, energies, strict=True):
            phase = gamma * energy
            if not math.isfinite(phase):
                raise SolverConfigurationError(
                    "QAOA cost phase overflowed the finite numeric range"
                )
            phased_state.append(value * complex(math.cos(phase), -math.sin(phase)))
        state = phased_state
        cosine = math.cos(beta)
        sine = math.sin(beta)
        imaginary_sine = complex(0.0, -sine)
        for qubit in range(n):
            mask = 1 << qubit
            for index in range(dimension):
                if index & mask == 0:
                    partner = index | mask
                    left = state[index]
                    right = state[partner]
                    state[index] = cosine * left + imaginary_sine * right
                    state[partner] = imaginary_sine * left + cosine * right

    probabilities = [value.real * value.real + value.imag * value.imag for value in state]
    total_probability = sum(probabilities)
    if not math.isfinite(total_probability) or abs(total_probability - 1.0) > 1e-9:
        raise SolverConfigurationError(
            "statevector normalization drift exceeded the supported tolerance"
        )
    expected_energy = sum(
        probability * energy
        for probability, energy in zip(probabilities, energies, strict=True)
    )
    if not math.isfinite(expected_energy):
        raise SolverConfigurationError(
            "QAOA expected energy overflowed the finite numeric range"
        )

    order = sorted(
        range(dimension),
        key=lambda index: (-probabilities[index], energies[index], bitstrings[index]),
    )
    outcomes = tuple(
        {
            "bitstring": bitstrings[index],
            "assignment": qubo.assignment_from_bits(bitstrings[index]),
            "energy": energies[index],
            "probability": probabilities[index],
        }
        for index in order[: min(top_k, dimension)]
    )
    return QAOAResult(
        expected_energy=expected_energy,
        gammas=gamma_values,
        betas=beta_values,
        top_outcomes=outcomes,
        evaluations=dimension,
        metadata={
            "depth": len(gamma_values),
            "qubits": n,
            "statevector_dimension": dimension,
            "simulator": "pure_python_exact_statevector",
            "hardware_execution": False,
        },
    )


def optimize_qaoa(
    qubo: QUBO,
    *,
    depth: int = 1,
    search_steps: int = 64,
    seed: int | None = 7,
    max_qubits: int = 14,
    top_k: int = 10,
) -> QAOAResult:
    """Minimize QAOA expected energy with seeded random search and refinement.

    The parameter search is a transparent research baseline, not a claim of
    globally optimal QAOA angles. Search is deterministic for a fixed seed.
    """

    _validate_qaoa_configuration(qubo, max_qubits, top_k)
    if isinstance(depth, bool) or not isinstance(depth, int) or depth < 1:
        raise SolverConfigurationError("depth must be a positive integer")
    if isinstance(search_steps, bool) or not isinstance(search_steps, int) or search_steps < 1:
        raise SolverConfigurationError("search_steps must be a positive integer")
    if seed is not None and (isinstance(seed, bool) or not isinstance(seed, int)):
        raise SolverConfigurationError("seed must be an integer or None")

    rng = random.Random(seed)
    best_gammas = tuple(0.0 for _ in range(depth))
    best_betas = tuple(0.0 for _ in range(depth))
    best_result = simulate_qaoa(qubo, best_gammas, best_betas, max_qubits=max_qubits, top_k=top_k)
    evaluations = 1

    for _ in range(search_steps):
        gammas = tuple(rng.uniform(0.0, 2.0 * math.pi) for _ in range(depth))
        betas = tuple(rng.uniform(0.0, math.pi) for _ in range(depth))
        candidate = simulate_qaoa(qubo, gammas, betas, max_qubits=max_qubits, top_k=top_k)
        evaluations += 1
        if candidate.expected_energy < best_result.expected_energy - 1e-12:
            best_gammas, best_betas, best_result = gammas, betas, candidate

    step_size = math.pi / 2.0
    for _ in range(5):
        improved = False
        for position in range(depth):
            for delta in (-step_size, step_size):
                gammas = list(best_gammas)
                gammas[position] = (gammas[position] + delta) % (2.0 * math.pi)
                candidate = simulate_qaoa(
                    qubo, gammas, best_betas, max_qubits=max_qubits, top_k=top_k
                )
                evaluations += 1
                if candidate.expected_energy < best_result.expected_energy - 1e-12:
                    best_gammas, best_result, improved = tuple(gammas), candidate, True
            for delta in (-step_size, step_size):
                betas = list(best_betas)
                betas[position] = (betas[position] + delta) % math.pi
                candidate = simulate_qaoa(
                    qubo, best_gammas, betas, max_qubits=max_qubits, top_k=top_k
                )
                evaluations += 1
                if candidate.expected_energy < best_result.expected_energy - 1e-12:
                    best_betas, best_result, improved = tuple(betas), candidate, True
        step_size /= 2.0
        if not improved and step_size < 0.03:
            break

    metadata = dict(best_result.metadata)
    metadata.update({
        "parameter_search": "seeded_random_search_plus_coordinate_refinement",
        "search_steps": search_steps,
        "seed": seed,
        "candidate_evaluations": evaluations,
        "optimality_guarantee": False,
    })
    return QAOAResult(
        expected_energy=best_result.expected_energy,
        gammas=best_result.gammas,
        betas=best_result.betas,
        top_outcomes=best_result.top_outcomes,
        evaluations=evaluations,
        metadata=metadata,
    )
