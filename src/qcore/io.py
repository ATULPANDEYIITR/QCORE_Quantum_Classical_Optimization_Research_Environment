"""Bounded, strict input helpers for QCORE problem documents."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .model import QUBO

_MAX_PROBLEM_BYTES = 5 * 1024 * 1024


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Build a JSON object while rejecting ambiguous duplicate keys."""

    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"problem document contains duplicate JSON object key: {key!r}")
        result[key] = value
    return result


def _reject_nonstandard_constant(value: str) -> None:
    """Reject NaN and Infinity tokens, which are not valid JSON numbers."""

    raise ValueError(f"problem document contains non-standard JSON numeric constant: {value}")


def load_qubo(path: str | Path) -> QUBO:
    """Load a UTF-8 JSON QUBO file with a strict 5 MiB input boundary."""

    problem_path = Path(path)
    with problem_path.open("rb") as source:
        raw = source.read(_MAX_PROBLEM_BYTES + 1)
    if len(raw) > _MAX_PROBLEM_BYTES:
        raise ValueError("problem document exceeds the 5 MiB input limit")

    try:
        document = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("problem document must be valid UTF-8") from exc

    payload = json.loads(
        document,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_nonstandard_constant,
    )
    return QUBO.from_dict(payload)
