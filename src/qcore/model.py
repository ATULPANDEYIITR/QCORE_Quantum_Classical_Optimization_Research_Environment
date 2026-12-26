"""Validated quadratic unconstrained binary optimization models."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .errors import QUBOValidationError


@dataclass(frozen=True, slots=True)
class QUBOTerm:
    """A coefficient multiplying one binary variable or a variable pair."""

    variable_a: str
    variable_b: str
    coefficient: float


class QUBO:
    """A named-variable QUBO whose objective is minimized.

    The objective convention is

        E(x) = sum(c_ii * x_i) + sum(c_ij * x_i * x_j), i < j,

    where every x_i is binary. A one-variable term is represented by the
    pair (name, name). Reversed pairs are canonicalized and duplicate terms
    are summed.
    """

    __slots__ = ("_variables", "_index", "_terms", "_incident_terms")

    def __init__(
        self,
        variables: Sequence[str],
        terms: Mapping[tuple[str, str], float],
    ) -> None:
        if isinstance(variables, (str, bytes)) or not isinstance(variables, Sequence):
            raise QUBOValidationError("variables must be a non-empty sequence of names")
        names = tuple(variables)
        if not names:
            raise QUBOValidationError("a QUBO must contain at least one variable")
        if any(not isinstance(name, str) or not name or name != name.strip() for name in names):
            raise QUBOValidationError(
                "variable names must be non-empty strings without surrounding whitespace"
            )
        if len(set(names)) != len(names):
            raise QUBOValidationError("variable names must be unique")
        if not isinstance(terms, Mapping):
            raise QUBOValidationError(
                "terms must map (variable, variable) pairs to coefficients"
            )

        index = {name: position for position, name in enumerate(names)}
        normalized: dict[tuple[int, int], float] = {}
        for pair, raw_coefficient in terms.items():
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise QUBOValidationError("each term key must be a pair of variable names")
            left, right = pair
            if not isinstance(left, str) or not isinstance(right, str):
                raise QUBOValidationError("term variable names must be strings")
            if left not in index or right not in index:
                raise QUBOValidationError(f"term references an unknown variable: {pair!r}")
            if isinstance(raw_coefficient, bool) or not isinstance(raw_coefficient, (int, float)):
                raise QUBOValidationError(f"coefficient for {pair!r} must be a real number")
            try:
                coefficient = float(raw_coefficient)
            except (OverflowError, ValueError) as exc:
                raise QUBOValidationError(
                    f"coefficient for {pair!r} is outside the supported finite numeric range"
                ) from exc
            if not math.isfinite(coefficient):
                raise QUBOValidationError(f"coefficient for {pair!r} must be finite")
            i, j = index[left], index[right]
            if i > j:
                i, j = j, i
            normalized[(i, j)] = normalized.get((i, j), 0.0) + coefficient

        if any(not math.isfinite(value) for value in normalized.values()):
            raise QUBOValidationError("combined coefficients must remain finite")

        self._variables = names
        self._index = index
        self._terms = tuple(
            (i, j, coefficient)
            for (i, j), coefficient in sorted(normalized.items())
            if coefficient != 0.0
        )
        incident_terms: list[list[tuple[int, int, float]]] = [[] for _ in names]
        for i, j, coefficient in self._terms:
            incident_terms[i].append((i, j, coefficient))
            if i != j:
                incident_terms[j].append((i, j, coefficient))
        self._incident_terms = tuple(tuple(items) for items in incident_terms)

    @property
    def variables(self) -> tuple[str, ...]:
        """Variable names in the stable model order."""

        return self._variables

    @property
    def num_variables(self) -> int:
        """Number of binary variables."""

        return len(self._variables)

    @property
    def terms(self) -> tuple[QUBOTerm, ...]:
        """Canonical, immutable model terms."""

        return tuple(
            QUBOTerm(self._variables[i], self._variables[j], coefficient)
            for i, j, coefficient in self._terms
        )

    def bits_from_assignment(
        self, assignment: str | Sequence[int] | Mapping[str, int]
    ) -> tuple[int, ...]:
        """Normalize a bitstring, ordered sequence, or complete name mapping."""

        if isinstance(assignment, str):
            if len(assignment) != self.num_variables or any(bit not in "01" for bit in assignment):
                raise QUBOValidationError(
                    f"bitstring must contain exactly {self.num_variables} characters, each 0 or 1"
                )
            return tuple(int(bit) for bit in assignment)
        if isinstance(assignment, Mapping):
            if set(assignment) != set(self._variables):
                raise QUBOValidationError(
                    "assignment mapping must contain every model variable exactly once"
                )
            values = tuple(assignment[name] for name in self._variables)
        else:
            if isinstance(assignment, (bytes,)) or not isinstance(assignment, Sequence):
                raise QUBOValidationError(
                    "assignment must be a bitstring, sequence, or variable mapping"
                )
            values = tuple(assignment)
        if len(values) != self.num_variables:
            raise QUBOValidationError(
                f"assignment must contain exactly {self.num_variables} binary values"
            )
        if any(value not in (0, 1, False, True) for value in values):
            raise QUBOValidationError("assignment values must be binary (0 or 1)")
        return tuple(int(value) for value in values)

    def assignment_from_bits(self, bits: str | Sequence[int]) -> dict[str, int]:
        """Return a variable-name mapping for a bitstring or ordered sequence."""

        normalized = self.bits_from_assignment(bits)
        return dict(zip(self._variables, normalized, strict=True))

    def evaluate(self, assignment: str | Sequence[int] | Mapping[str, int]) -> float:
        """Evaluate the minimized QUBO objective for a complete assignment."""

        bits = self.bits_from_assignment(assignment)
        energy = 0.0
        for i, j, coefficient in self._terms:
            energy += coefficient * bits[i] * bits[j]
        if not math.isfinite(energy):
            raise QUBOValidationError("objective evaluation overflowed the finite numeric range")
        return energy

    def flip_delta(self, bits: Sequence[int], variable_index: int) -> float:
        """Return the exact objective change from flipping one indexed bit."""

        if isinstance(variable_index, bool) or not isinstance(variable_index, int):
            raise QUBOValidationError("variable_index must be an integer")
        if not 0 <= variable_index < self.num_variables:
            raise QUBOValidationError("variable_index is outside the model")
        normalized = self.bits_from_assignment(bits)
        old_value = normalized[variable_index]
        multiplier = 1 - 2 * old_value
        delta = 0.0
        for i, j, coefficient in self._incident_terms[variable_index]:
            if i == j:
                delta += coefficient * multiplier
            elif i == variable_index:
                delta += coefficient * multiplier * normalized[j]
            else:
                delta += coefficient * multiplier * normalized[i]
        if not math.isfinite(delta):
            raise QUBOValidationError(
                "single-bit objective delta overflowed the finite numeric range"
            )
        return delta

    def to_dict(self) -> dict[str, Any]:
        """Serialize the model to the stable JSON problem format."""

        return {
            "variables": list(self._variables),
            "terms": [
                {
                    "variables": [self._variables[i]]
                    if i == j
                    else [self._variables[i], self._variables[j]],
                    "coefficient": coefficient,
                }
                for i, j, coefficient in self._terms
            ],
        }

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> QUBO:
        """Build a model from a JSON-compatible dictionary."""

        if not isinstance(payload, Mapping):
            raise QUBOValidationError("problem document must be a JSON object")
        if set(payload) != {"variables", "terms"}:
            raise QUBOValidationError(
                "problem document must contain only 'variables' and 'terms'"
            )
        variables = payload["variables"]
        raw_terms = payload["terms"]
        if not isinstance(variables, list):
            raise QUBOValidationError("variables must be a JSON array")
        if not isinstance(raw_terms, list):
            raise QUBOValidationError("terms must be a JSON array")
        terms: dict[tuple[str, str], float] = {}
        for position, raw_term in enumerate(raw_terms):
            invalid_term = (
                not isinstance(raw_term, Mapping)
                or set(raw_term) != {"variables", "coefficient"}
            )
            if invalid_term:
                raise QUBOValidationError(f"term {position} must contain variables and coefficient")
            pair = raw_term["variables"]
            if not isinstance(pair, list) or len(pair) not in (1, 2):
                raise QUBOValidationError(
                    f"term {position} variables must contain one or two names"
                )
            if any(not isinstance(name, str) for name in pair):
                raise QUBOValidationError(f"term {position} variable names must be strings")
            if len(pair) == 1:
                key = (pair[0], pair[0])
            else:
                key = (pair[0], pair[1])
            coefficient = raw_term["coefficient"]
            if isinstance(coefficient, bool) or not isinstance(coefficient, (int, float)):
                raise QUBOValidationError(f"term {position} coefficient must be a real number")
            try:
                numeric_coefficient = float(coefficient)
            except (OverflowError, ValueError) as exc:
                raise QUBOValidationError(
                    f"term {position} coefficient is outside the supported finite numeric range"
                ) from exc
            terms[key] = terms.get(key, 0.0) + numeric_coefficient
        return cls(variables, terms)
