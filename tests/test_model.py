import math

import pytest

from qcore import QUBO, QUBOValidationError


def test_evaluate_and_round_trip() -> None:
    model = QUBO(("x", "y"), {("x", "x"): -1, ("y", "x"): 2})
    assert model.evaluate("10") == -1
    assert model.evaluate({"x": 1, "y": 1}) == 1
    restored = QUBO.from_dict(model.to_dict())
    assert restored.to_dict() == model.to_dict()


def test_reversed_duplicate_terms_are_combined() -> None:
    model = QUBO(("x", "y"), {("x", "y"): 2, ("y", "x"): 3})
    assert model.evaluate("11") == 5
    assert len(model.terms) == 1


def test_flip_delta_matches_full_recomputation(triangle_maxcut: QUBO) -> None:
    for bitstring in ("000", "001", "010", "011", "100", "101", "110", "111"):
        current = triangle_maxcut.evaluate(bitstring)
        for index in range(triangle_maxcut.num_variables):
            flipped = list(map(int, bitstring))
            flipped[index] = 1 - flipped[index]
            assert triangle_maxcut.flip_delta(tuple(map(int, bitstring)), index) == pytest.approx(
                triangle_maxcut.evaluate(flipped) - current
            )


def test_invalid_models_and_assignments() -> None:
    with pytest.raises(QUBOValidationError):
        QUBO((), {})
    with pytest.raises(QUBOValidationError):
        QUBO(("x", "x"), {})
    with pytest.raises(QUBOValidationError):
        QUBO(("x",), {("x", "missing"): 1})
    with pytest.raises(QUBOValidationError):
        QUBO(("x",), {("x", "x"): math.inf})
    model = QUBO(("x", "y"), {})
    with pytest.raises(QUBOValidationError):
        model.evaluate("0")
    with pytest.raises(QUBOValidationError):
        model.evaluate({"x": 1})
    with pytest.raises(QUBOValidationError):
        model.evaluate((0, 2))


def test_json_schema_rejects_unknown_keys() -> None:
    with pytest.raises(QUBOValidationError):
        QUBO.from_dict({"variables": ["x"], "terms": [], "extra": True})


def test_objective_overflow_is_rejected() -> None:
    model = QUBO(("x", "y"), {("x", "x"): 1e308, ("y", "y"): 1e308})
    with pytest.raises(QUBOValidationError):
        model.evaluate("11")


def test_non_string_term_variables_are_rejected() -> None:
    with pytest.raises(QUBOValidationError):
        QUBO(("x",), {(1, "x"): 1})



def test_flip_delta_matches_recomputation_for_sparse_models() -> None:
    model = QUBO(
        ("isolated", "left", "middle", "right"),
        {
            ("left", "left"): -2.0,
            ("left", "middle"): 3.5,
            ("middle", "right"): -1.25,
        },
    )
    for state in range(1 << model.num_variables):
        bits = format(state, f"0{model.num_variables}b")
        current = model.evaluate(bits)
        for index in range(model.num_variables):
            flipped = list(map(int, bits))
            flipped[index] = 1 - flipped[index]
            assert model.flip_delta(tuple(map(int, bits)), index) == pytest.approx(
                model.evaluate(flipped) - current
            )


def test_oversized_integer_coefficients_raise_model_errors() -> None:
    oversized = 10**400
    with pytest.raises(QUBOValidationError, match="finite numeric range"):
        QUBO(("x",), {("x", "x"): oversized})
    with pytest.raises(QUBOValidationError, match="finite numeric range"):
        QUBO.from_dict(
            {
                "variables": ["x"],
                "terms": [{"variables": ["x"], "coefficient": oversized}],
            }
        )
