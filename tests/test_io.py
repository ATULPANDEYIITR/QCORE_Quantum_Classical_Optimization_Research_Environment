import pytest

from qcore.io import load_qubo


def test_load_qubo_rejects_duplicate_nested_json_keys(tmp_path) -> None:
    problem = tmp_path / "duplicate.json"
    problem.write_text(
        '{"variables":["x"],"terms":[{"variables":["x"],"coefficient":1,'
        '"coefficient":2}]}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate JSON object key"):
        load_qubo(problem)


def test_load_qubo_rejects_nonstandard_numeric_constants(tmp_path) -> None:
    problem = tmp_path / "nonstandard.json"
    problem.write_text(
        '{"variables":["x"],"terms":[{"variables":["x"],"coefficient":NaN}]}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="non-standard JSON numeric constant"):
        load_qubo(problem)


def test_load_qubo_rejects_invalid_utf8(tmp_path) -> None:
    problem = tmp_path / "invalid-encoding.json"
    problem.write_bytes(b"\xff")
    with pytest.raises(ValueError, match="valid UTF-8"):
        load_qubo(problem)


def test_load_qubo_enforces_size_limit_during_read(tmp_path) -> None:
    problem = tmp_path / "oversized.json"
    problem.write_bytes(b" " * (5 * 1024 * 1024 + 1))
    with pytest.raises(ValueError, match="5 MiB"):
        load_qubo(problem)
