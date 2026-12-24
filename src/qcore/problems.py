"""Canonical QUBO builders for common combinatorial optimization problems."""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence

from .errors import QUBOValidationError
from .model import QUBO


def _finite_nonnegative(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise QUBOValidationError(f"{label} must be a real number")
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise QUBOValidationError(f"{label} must be finite and non-negative")
    return result


def _positive_penalty(value: object, label: str = "penalty") -> float:
    result = _finite_nonnegative(value, label)
    if result <= 0:
        raise QUBOValidationError(f"{label} must be greater than zero")
    return result


def max_cut_qubo(
    edges: Iterable[tuple[str, str] | tuple[str, str, float]],
    *,
    nodes: Sequence[str] | None = None,
) -> QUBO:
    """Build weighted MaxCut as the minimized negative cut weight."""

    edge_rows = list(edges)
    inferred_nodes: list[str] = []
    for position, edge in enumerate(edge_rows):
        if not isinstance(edge, tuple) or len(edge) not in (2, 3):
            raise QUBOValidationError(f"edge {position} must be (u, v) or (u, v, weight)")
        left, right = edge[0], edge[1]
        if not isinstance(left, str) or not isinstance(right, str) or not left or not right:
            raise QUBOValidationError(f"edge {position} endpoints must be non-empty strings")
        if left == right:
            raise QUBOValidationError(f"edge {position} is a self-loop")
        if left not in inferred_nodes:
            inferred_nodes.append(left)
        if right not in inferred_nodes:
            inferred_nodes.append(right)

    if nodes is None:
        variables = tuple(inferred_nodes)
    else:
        if isinstance(nodes, (str, bytes)) or not isinstance(nodes, Sequence):
            raise QUBOValidationError("nodes must be a sequence of names")
        variables = tuple(nodes)
        if not variables or any(not isinstance(name, str) or not name for name in variables):
            raise QUBOValidationError("nodes must contain non-empty names")
        if len(set(variables)) != len(variables):
            raise QUBOValidationError("node names must be unique")
        unknown = set(inferred_nodes) - set(variables)
        if unknown:
            raise QUBOValidationError(f"edges reference undeclared nodes: {sorted(unknown)}")
    if not variables:
        raise QUBOValidationError("MaxCut requires at least one node")

    coefficients: dict[tuple[str, str], float] = {}
    for position, edge in enumerate(edge_rows):
        left, right = edge[0], edge[1]
        weight = _finite_nonnegative(edge[2] if len(edge) == 3 else 1.0, f"edge {position} weight")
        coefficients[(left, left)] = coefficients.get((left, left), 0.0) - weight
        coefficients[(right, right)] = coefficients.get((right, right), 0.0) - weight
        pair = tuple(sorted((left, right)))
        coefficients[pair] = coefficients.get(pair, 0.0) + 2.0 * weight
    return QUBO(variables, coefficients)


def number_partitioning_qubo(
    numbers: Sequence[float],
    *,
    variable_prefix: str = "item",
) -> QUBO:
    """Build a balanced two-way number-partitioning QUBO.

    The encoded objective is the squared partition difference divided by
    four, minus the constant total(numbers)**2 / 4.
    """

    if isinstance(numbers, (str, bytes)) or not isinstance(numbers, Sequence) or not numbers:
        raise QUBOValidationError("numbers must be a non-empty sequence of values")
    if not isinstance(variable_prefix, str) or not variable_prefix:
        raise QUBOValidationError("variable_prefix must be a non-empty string")
    values = [_finite_nonnegative(value, f"number {index}") for index, value in enumerate(numbers)]
    total = sum(values)
    if not math.isfinite(total):
        raise QUBOValidationError("sum of numbers must remain finite")
    variables = tuple(f"{variable_prefix}_{index}" for index in range(len(values)))
    terms: dict[tuple[str, str], float] = {}
    for index, value in enumerate(values):
        terms[(variables[index], variables[index])] = value * value - total * value
        for other in range(index + 1, len(values)):
            terms[(variables[index], variables[other])] = 2.0 * value * values[other]
    return QUBO(variables, terms)


def add_cardinality_penalty(
    qubo: QUBO,
    target: int,
    penalty: float,
    *,
    variables: Sequence[str] | None = None,
) -> QUBO:
    """Add penalty*(selected_count-target)**2, omitting its constant offset."""

    selected = qubo.variables if variables is None else tuple(variables)
    if isinstance(target, bool) or not isinstance(target, int) or not 0 <= target <= len(selected):
        raise QUBOValidationError("target must be an integer from zero to the variable count")
    if not selected or len(set(selected)) != len(selected):
        raise QUBOValidationError("cardinality variables must be non-empty and unique")
    if any(name not in qubo.variables for name in selected):
        raise QUBOValidationError("cardinality variables must belong to the input QUBO")
    weight = _positive_penalty(penalty)
    terms = {
        (term.variable_a, term.variable_b): term.coefficient
        for term in qubo.terms
    }
    linear_penalty = weight * (1 - 2 * target)
    for name in selected:
        terms[(name, name)] = terms.get((name, name), 0.0) + linear_penalty
    for index, left in enumerate(selected):
        for right in selected[index + 1 :]:
            terms[(left, right)] = terms.get((left, right), 0.0) + 2.0 * weight
    return QUBO(qubo.variables, terms)


def knapsack_qubo(
    weights: Mapping[str, int],
    values: Mapping[str, float],
    capacity: int,
    *,
    penalty: float | None = None,
) -> QUBO:
    """Build 0/1 integer knapsack using binary slack variables.

    Decision bits retain item names. Slack bits use __qcore_slack_0, etc.
    The penalty constant capacity**2 is omitted. The default penalty exceeds
    the sum of all item values and therefore dominates any unit integer-weight
    violation for non-negative integer weights and non-negative item values.
    """

    if not isinstance(weights, Mapping) or not weights:
        raise QUBOValidationError("weights must be a non-empty item-to-integer mapping")
    if not isinstance(values, Mapping) or set(values) != set(weights):
        raise QUBOValidationError("values must contain exactly the same item names as weights")
    if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 0:
        raise QUBOValidationError("capacity must be a non-negative integer")
    names = tuple(weights)
    if any(not isinstance(name, str) or not name or name != name.strip() for name in names):
        raise QUBOValidationError("item names must be non-empty trimmed strings")

    normalized_weights: list[int] = []
    normalized_values: list[float] = []
    for name in names:
        weight = weights[name]
        if isinstance(weight, bool) or not isinstance(weight, int) or weight < 0:
            raise QUBOValidationError(f"weight for {name!r} must be a non-negative integer")
        normalized_weights.append(weight)
        normalized_values.append(_finite_nonnegative(values[name], f"value for {name!r}"))

    total_value = sum(normalized_values)
    if not math.isfinite(total_value):
        raise QUBOValidationError("sum of item values must remain finite")
    if penalty is None:
        penalty_weight = total_value + 1.0
    else:
        penalty_weight = _positive_penalty(penalty)
        if penalty_weight <= total_value:
            raise QUBOValidationError("penalty must exceed the sum of item values")

    slack_count = capacity.bit_length()
    slack_names = tuple(f"__qcore_slack_{index}" for index in range(slack_count))
    if set(names) & set(slack_names):
        raise QUBOValidationError("item names collide with reserved slack variable names")
    variables = names + slack_names
    residual_coefficients = normalized_weights + [1 << index for index in range(slack_count)]
    terms: dict[tuple[str, str], float] = {
        (name, name): -value for name, value in zip(names, normalized_values, strict=True)
    }
    for index, left in enumerate(variables):
        coefficient = residual_coefficients[index]
        diagonal = penalty_weight * (coefficient * coefficient - 2.0 * capacity * coefficient)
        terms[(left, left)] = terms.get((left, left), 0.0) + diagonal
        for other in range(index + 1, len(variables)):
            right = variables[other]
            cross = penalty_weight * 2.0 * coefficient * residual_coefficients[other]
            terms[(left, right)] = terms.get((left, right), 0.0) + cross
    return QUBO(variables, terms)
