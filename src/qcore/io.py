"""Input helpers for QCORE problem documents."""

from __future__ import annotations

import json
from pathlib import Path

from .model import QUBO


def load_qubo(path: str | Path) -> QUBO:
    """Load a UTF-8 JSON QUBO file."""

    problem_path = Path(path)
    if problem_path.stat().st_size > 5 * 1024 * 1024:
        raise ValueError("problem document exceeds the 5 MiB input limit")
    payload = json.loads(problem_path.read_text(encoding="utf-8"))
    return QUBO.from_dict(payload)
