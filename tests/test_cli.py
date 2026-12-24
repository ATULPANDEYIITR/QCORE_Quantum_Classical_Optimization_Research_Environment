import json

from qcore.cli import main


def test_validate_and_exact_cli(tmp_path, capsys) -> None:
    problem = tmp_path / "problem.json"
    problem.write_text(
        json.dumps(
            {
                "variables": ["x", "y"],
                "terms": [
                    {"variables": ["x"], "coefficient": -1},
                    {"variables": ["y"], "coefficient": -1},
                    {"variables": ["x", "y"], "coefficient": 2},
                ],
            }
        ),
        encoding="utf-8",
    )
    assert main(["validate", str(problem)]) == 0
    assert json.loads(capsys.readouterr().out)["valid"] is True
    assert main(["solve", str(problem), "--algorithm", "exact"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["energy"] == -1


def test_cli_reports_invalid_json(tmp_path, capsys) -> None:
    problem = tmp_path / "invalid.json"
    problem.write_text("{not json", encoding="utf-8")
    assert main(["validate", str(problem)]) == 2
    assert "error:" in capsys.readouterr().err
