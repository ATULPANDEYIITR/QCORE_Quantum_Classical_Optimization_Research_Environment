import json

from qcore.cli import build_parser, main


def _problem_file(tmp_path):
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
    return problem


def test_validate_and_exact_cli(tmp_path, capsys) -> None:
    problem = _problem_file(tmp_path)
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


def test_cli_ising_conversion(tmp_path, capsys) -> None:
    problem = _problem_file(tmp_path)
    assert main(["convert", str(problem), "--format", "ising"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["target_format"] == "ising"
    assert len(result["model"]["fields"]) == 2


def test_cli_sample_command(tmp_path, capsys) -> None:
    problem = _problem_file(tmp_path)
    assert main([
        "sample", str(problem), "--gammas", "0.3", "--betas", "0.2",
        "--shots", "100", "--seed", "4",
    ]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["shots"] == 100
    assert sum(result["counts"].values()) == 100


def test_cli_benchmark_command(tmp_path, capsys) -> None:
    problem = _problem_file(tmp_path)
    assert main([
        "benchmark", str(problem), "--repeats", "2", "--iterations", "100",
    ]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["reference"]["energy"] == -1
    assert result["summary"]["simulated_annealing"]["runs"] == 2



def test_serve_command_defaults_to_loopback_and_reads_environment(monkeypatch) -> None:
    monkeypatch.setenv("QCORE_HOST", "127.0.0.1")
    monkeypatch.setenv("QCORE_PORT", "9123")
    args = build_parser().parse_args(["serve"])
    assert args.host == "127.0.0.1"
    assert args.port == 9123
