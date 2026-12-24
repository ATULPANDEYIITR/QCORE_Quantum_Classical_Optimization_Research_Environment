import pytest

from qcore import (
    SolverConfigurationError,
    optimize_qaoa,
    simulate_qaoa,
    solve_exact,
    solve_simulated_annealing,
)


def test_exact_solver_finds_known_global_optimum(triangle_maxcut) -> None:
    result = solve_exact(triangle_maxcut)
    assert result.energy == pytest.approx(-2.0)
    assert triangle_maxcut.evaluate(result.bitstring) == pytest.approx(result.energy)
    assert result.evaluations == 8
    assert result.algorithm == "exact"


def test_exact_solver_enforces_exponential_size_guard(triangle_maxcut) -> None:
    with pytest.raises(SolverConfigurationError):
        solve_exact(triangle_maxcut, max_variables=2)


def test_annealing_is_reproducible(triangle_maxcut) -> None:
    first = solve_simulated_annealing(triangle_maxcut, iterations=500, seed=123)
    second = solve_simulated_annealing(triangle_maxcut, iterations=500, seed=123)
    assert first.to_dict() == second.to_dict()
    assert first.energy <= 0
    assert first.evaluations == 501


def test_annealing_rejects_invalid_schedule(triangle_maxcut) -> None:
    with pytest.raises(SolverConfigurationError):
        solve_simulated_annealing(triangle_maxcut, iterations=0)
    with pytest.raises(SolverConfigurationError):
        solve_simulated_annealing(triangle_maxcut, start_temperature=0)
    with pytest.raises(SolverConfigurationError):
        solve_simulated_annealing(triangle_maxcut, start_temperature=1, end_temperature=2)


def test_qaoa_distribution_is_normalized_and_energy_is_consistent(triangle_maxcut) -> None:
    result = simulate_qaoa(triangle_maxcut, [0.4], [0.2], top_k=8)
    assert sum(item["probability"] for item in result.top_outcomes) == pytest.approx(1.0)
    expected = sum(item["probability"] * item["energy"] for item in result.top_outcomes)
    assert result.expected_energy == pytest.approx(expected)
    assert result.metadata["hardware_execution"] is False


def test_qaoa_parameter_search_is_reproducible(triangle_maxcut) -> None:
    first = optimize_qaoa(triangle_maxcut, search_steps=4, seed=42, top_k=8)
    second = optimize_qaoa(triangle_maxcut, search_steps=4, seed=42, top_k=8)
    assert first.to_dict() == second.to_dict()
    assert first.evaluations >= 5


def test_qaoa_rejects_invalid_angles_and_size(triangle_maxcut) -> None:
    with pytest.raises(SolverConfigurationError):
        simulate_qaoa(triangle_maxcut, [], [])
    with pytest.raises(SolverConfigurationError):
        simulate_qaoa(triangle_maxcut, [0.2], [0.1, 0.2])
    with pytest.raises(SolverConfigurationError):
        simulate_qaoa(triangle_maxcut, [0.2], [0.1], max_qubits=2)


def test_qaoa_rejects_overflowing_cost_phases() -> None:
    from qcore import QUBO

    model = QUBO(("x",), {("x", "x"): 1e308})
    with pytest.raises(SolverConfigurationError):
        simulate_qaoa(model, [1e308], [0.1])
