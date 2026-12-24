import pytest

from qcore import QUBO, benchmark_solvers, sample_qaoa_measurements


def test_qaoa_sampling_is_seeded_and_has_exact_shot_total(triangle_maxcut) -> None:
    first = sample_qaoa_measurements(triangle_maxcut, [0.4], [0.2], shots=500, seed=19)
    second = sample_qaoa_measurements(triangle_maxcut, [0.4], [0.2], shots=500, seed=19)
    assert first.to_dict() == second.to_dict()
    assert sum(first.counts.values()) == 500
    assert sum(first.empirical_probabilities.values()) == pytest.approx(1.0)
    assert first.metadata["hardware_execution"] is False


def test_qaoa_sampling_rejects_invalid_shot_count(triangle_maxcut) -> None:
    with pytest.raises(ValueError):
        sample_qaoa_measurements(triangle_maxcut, [0.2], [0.1], shots=0)


def test_benchmark_runs_repeatable_seeds_and_exact_reference(triangle_maxcut) -> None:
    result = benchmark_solvers(
        triangle_maxcut,
        repeats=2,
        seed=30,
        annealing_iterations=200,
        include_qaoa=True,
        qaoa_search_steps=2,
    )
    assert result["reference"]["energy"] == pytest.approx(-2.0)
    annealing_runs = [
        run for run in result["runs"] if run["algorithm"] == "simulated_annealing"
    ]
    qaoa_runs = [
        run for run in result["runs"] if run["algorithm"] == "qaoa_statevector"
    ]
    assert [run["seed"] for run in annealing_runs] == [30, 31]
    assert [run["seed"] for run in qaoa_runs] == [30, 31]
    assert result["summary"]["simulated_annealing"]["runs"] == 2
    assert result["metadata"]["timings_are_machine_specific"] is True


def test_benchmark_can_skip_infeasible_exact_reference() -> None:
    model = QUBO(tuple(f"x{i}" for i in range(4)), {})
    result = benchmark_solvers(model, repeats=1, max_exact_variables=2)
    assert result["reference"] is None
    assert result["summary"]["simulated_annealing"]["exact_success_rate"] is None


def test_benchmark_validates_repeat_count(triangle_maxcut) -> None:
    with pytest.raises(ValueError):
        benchmark_solvers(triangle_maxcut, repeats=0)
