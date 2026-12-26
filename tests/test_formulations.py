import itertools

import pytest

from qcore import (
    QUBO,
    IsingModel,
    add_cardinality_penalty,
    ising_to_qubo,
    knapsack_qubo,
    max_cut_qubo,
    number_partitioning_qubo,
    qubo_to_ising,
    solve_exact,
)
from qcore.errors import QUBOValidationError


def test_qubo_ising_conversion_preserves_all_energies() -> None:
    model = QUBO(
        ("a", "b", "c"),
        {
            ("a", "a"): -1.5,
            ("b", "b"): 0.75,
            ("a", "b"): 2.25,
            ("b", "c"): -3.0,
        },
    )
    ising = qubo_to_ising(model)
    for bits in itertools.product((0, 1), repeat=3):
        spins = ising.spins_from_bits(bits)
        assert ising.evaluate(spins) == pytest.approx(model.evaluate(bits))
    restored, offset = ising_to_qubo(ising)
    for bits in itertools.product((0, 1), repeat=3):
        assert ising.evaluate(ising.spins_from_bits(bits)) == pytest.approx(
            restored.evaluate(bits) + offset
        )


def test_ising_model_rejects_invalid_spins() -> None:
    model = IsingModel(("x",), (0.5,), (), 1.0)
    with pytest.raises(QUBOValidationError):
        model.evaluate((0,))
    with pytest.raises(QUBOValidationError):
        model.evaluate((1, -1))


def test_ising_model_rejects_oversized_integer_coefficients() -> None:
    oversized = 10**400
    with pytest.raises(QUBOValidationError, match="finite real numbers"):
        IsingModel(("x",), (oversized,), (), 0.0)
    with pytest.raises(QUBOValidationError, match="finite real numbers"):
        IsingModel(("x", "y"), (0.0, 0.0), (("x", "y", oversized),), 0.0)


def test_weighted_max_cut_builder_matches_triangle_optimum() -> None:
    model = max_cut_qubo(
        [("a", "b", 1.0), ("b", "c", 1.0), ("a", "c", 1.0)],
        nodes=("a", "b", "c", "isolated"),
    )
    result = solve_exact(model)
    assert result.energy == pytest.approx(-2.0)
    assert result.assignment["isolated"] in (0, 1)


def test_number_partitioning_builder_balances_groups() -> None:
    numbers = [1, 2, 3]
    model = number_partitioning_qubo(numbers)
    result = solve_exact(model)
    selected_sum = sum(
        number * result.assignment[f"item_{index}"]
        for index, number in enumerate(numbers)
    )
    assert selected_sum == pytest.approx(3.0)
    assert result.energy == pytest.approx(-9.0)


def test_cardinality_penalty_enforces_exact_selection_count() -> None:
    base = QUBO(("a", "b", "c"), {("a", "a"): -10, ("b", "b"): -8, ("c", "c"): -2})
    constrained = add_cardinality_penalty(base, target=1, penalty=30)
    result = solve_exact(constrained)
    assert sum(result.assignment.values()) == 1
    assert result.assignment["a"] == 1


def test_knapsack_builder_finds_best_feasible_subset() -> None:
    model = knapsack_qubo(
        {"item_a": 2, "item_b": 3, "item_c": 4},
        {"item_a": 3, "item_b": 4, "item_c": 5},
        capacity=5,
    )
    result = solve_exact(model, max_variables=8)
    chosen_weight = sum(
        weight * result.assignment[name]
        for name, weight in {"item_a": 2, "item_b": 3, "item_c": 4}.items()
    )
    assert chosen_weight <= 5
    assert result.assignment["item_a"] == 1
    assert result.assignment["item_b"] == 1
    assert result.assignment["item_c"] == 0


@pytest.mark.parametrize(
    ("builder", "args", "kwargs"),
    [
        (max_cut_qubo, ([("x", "x")],), {}),
        (number_partitioning_qubo, ([1, -1],), {}),
        (number_partitioning_qubo, ([1, 2],), {"variable_prefix": ""}),
    ],
)
def test_problem_builders_reject_invalid_inputs(builder, args, kwargs) -> None:
    with pytest.raises(QUBOValidationError):
        builder(*args, **kwargs)


def test_knapsack_rejects_unsafe_penalty() -> None:
    with pytest.raises(QUBOValidationError):
        knapsack_qubo({"a": 2}, {"a": 10}, 1, penalty=10)
