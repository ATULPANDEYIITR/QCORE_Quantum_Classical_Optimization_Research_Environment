"""Conversions between QUBO and Ising energy conventions."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from .errors import QUBOValidationError
from .model import QUBO


@dataclass(frozen=True, slots=True)
class IsingModel:
    """Ising energy: offset + sum(h_i*s_i) + sum(J_ij*s_i*s_j), s_i in {-1,+1}."""

    variables: tuple[str, ...]
    fields: tuple[float, ...]
    couplings: tuple[tuple[str, str, float], ...]
    offset: float = 0.0

    def __post_init__(self) -> None:
        if not self.variables or len(set(self.variables)) != len(self.variables):
            raise QUBOValidationError("Ising variables must be non-empty and unique")
        if any(
            not isinstance(name, str) or not name or name != name.strip()
            for name in self.variables
        ):
            raise QUBOValidationError("Ising variable names must be non-empty trimmed strings")
        if len(self.fields) != len(self.variables):
            raise QUBOValidationError("Ising fields must match the variable count")
        for value in (*self.fields, self.offset):
            invalid = isinstance(value, bool) or not isinstance(value, (int, float))
            if not invalid:
                try:
                    invalid = not math.isfinite(float(value))
                except OverflowError:
                    invalid = True
            if invalid:
                raise QUBOValidationError(
                    "Ising coefficients and offset must be finite real numbers"
                )
        known = set(self.variables)
        seen: set[tuple[str, str]] = set()
        for term in self.couplings:
            if not isinstance(term, tuple) or len(term) != 3:
                raise QUBOValidationError("each Ising coupling must be a (name, name, value) tuple")
            left, right, coefficient = term
            if left not in known or right not in known or left == right:
                raise QUBOValidationError(
                    "Ising couplings must reference two distinct known variables"
                )
            invalid = isinstance(coefficient, bool) or not isinstance(
                coefficient, (int, float)
            )
            if not invalid:
                try:
                    invalid = not math.isfinite(float(coefficient))
                except OverflowError:
                    invalid = True
            if invalid:
                raise QUBOValidationError(
                    "Ising coupling coefficients must be finite real numbers"
                )
            pair = tuple(sorted((left, right)))
            if pair in seen:
                raise QUBOValidationError("Ising couplings must not contain duplicate pairs")
            seen.add(pair)

    def spins_from_bits(self, bits: str | Sequence[int]) -> tuple[int, ...]:
        """Map QUBO bits to Ising spins using s = 1 - 2x."""

        if isinstance(bits, str):
            if len(bits) != len(self.variables) or any(bit not in "01" for bit in bits):
                raise QUBOValidationError("bitstring must contain one 0/1 bit per variable")
            normalized = tuple(int(bit) for bit in bits)
        else:
            if isinstance(bits, (bytes,)) or not isinstance(bits, Sequence):
                raise QUBOValidationError("bits must be a bitstring or a binary sequence")
            normalized = tuple(bits)
            if len(normalized) != len(self.variables) or any(
                bit not in (0, 1, False, True) for bit in normalized
            ):
                raise QUBOValidationError("bits must contain one binary value per variable")
            normalized = tuple(int(bit) for bit in normalized)
        return tuple(1 - 2 * bit for bit in normalized)

    def evaluate(self, spins: Sequence[int] | Mapping[str, int]) -> float:
        """Evaluate the Ising energy for a complete spin assignment."""

        if isinstance(spins, Mapping):
            if set(spins) != set(self.variables):
                raise QUBOValidationError("spin mapping must contain every Ising variable")
            values = tuple(spins[name] for name in self.variables)
        else:
            if isinstance(spins, (str, bytes)) or not isinstance(spins, Sequence):
                raise QUBOValidationError("spins must be a sequence or variable mapping")
            values = tuple(spins)
        if len(values) != len(self.variables) or any(
            isinstance(value, bool) or value not in (-1, 1) for value in values
        ):
            raise QUBOValidationError("spins must contain exactly one -1 or +1 per variable")
        energy = self.offset + sum(
            field * spin for field, spin in zip(self.fields, values, strict=True)
        )
        index = {name: position for position, name in enumerate(self.variables)}
        for left, right, coefficient in self.couplings:
            energy += coefficient * values[index[left]] * values[index[right]]
        if not math.isfinite(energy):
            raise QUBOValidationError("Ising energy evaluation overflowed the finite numeric range")
        return energy

    def to_dict(self) -> dict[str, object]:
        """Serialize the Ising model."""

        return {
            "variables": list(self.variables),
            "fields": list(self.fields),
            "couplings": [
                {"variables": [left, right], "coefficient": coefficient}
                for left, right, coefficient in self.couplings
            ],
            "offset": self.offset,
        }


def qubo_to_ising(qubo: QUBO) -> IsingModel:
    """Convert QUBO to an exactly equivalent Ising model, preserving absolute energy."""

    linear = [0.0] * qubo.num_variables
    quadratic: list[tuple[int, int, float]] = []
    positions = {name: index for index, name in enumerate(qubo.variables)}
    for term in qubo.terms:
        left = positions[term.variable_a]
        right = positions[term.variable_b]
        if left == right:
            linear[left] += term.coefficient
        else:
            quadratic.append((left, right, term.coefficient))

    fields = [-0.5 * coefficient for coefficient in linear]
    offset = 0.5 * sum(linear)
    couplings: list[tuple[str, str, float]] = []
    for left, right, coefficient in quadratic:
        coupling = 0.25 * coefficient
        fields[left] -= coupling
        fields[right] -= coupling
        offset += coupling
        couplings.append((qubo.variables[left], qubo.variables[right], coupling))
    if not math.isfinite(offset) or any(not math.isfinite(value) for value in fields):
        raise QUBOValidationError("QUBO-to-Ising conversion overflowed the finite numeric range")
    return IsingModel(qubo.variables, tuple(fields), tuple(couplings), offset)


def ising_to_qubo(ising: IsingModel) -> tuple[QUBO, float]:
    """Return (QUBO, constant offset), so Ising energy = QUBO energy + offset."""

    index = {name: position for position, name in enumerate(ising.variables)}
    linear = [-2.0 * field for field in ising.fields]
    terms: dict[tuple[str, str], float] = {}
    constant_offset = ising.offset + sum(ising.fields)
    for left, right, coupling in ising.couplings:
        i, j = index[left], index[right]
        linear[i] -= 2.0 * coupling
        linear[j] -= 2.0 * coupling
        terms[(left, right)] = 4.0 * coupling
        constant_offset += coupling
    for name, coefficient in zip(ising.variables, linear, strict=True):
        terms[(name, name)] = terms.get((name, name), 0.0) + coefficient
    if not math.isfinite(constant_offset):
        raise QUBOValidationError("Ising-to-QUBO offset overflowed the finite numeric range")
    return QUBO(ising.variables, terms), constant_offset
