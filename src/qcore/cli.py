"""Command-line interface for reproducible QCORE experiments."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence

from .annealing import solve_simulated_annealing
from .benchmark import benchmark_solvers
from .errors import QCOREError
from .exact import solve_exact
from .io import load_qubo
from .ising import qubo_to_ising
from .qaoa import optimize_qaoa
from .sampling import sample_qaoa_measurements


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qcore",
        description="Reproducible classical and QAOA-style QUBO research toolkit.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    validate = commands.add_parser("validate", help="validate a QUBO JSON problem")
    validate.add_argument("problem", help="path to a QUBO JSON document")

    solve = commands.add_parser("solve", help="solve or simulate a QUBO problem")
    solve.add_argument("problem", help="path to a QUBO JSON document")
    solve.add_argument("--algorithm", choices=("exact", "anneal", "qaoa"), default="exact")
    solve.add_argument("--seed", type=int, default=7, help="random seed for stochastic methods")
    solve.add_argument("--max-variables", type=int, default=22, help="exact solver size guard")
    solve.add_argument(
        "--iterations", type=int, default=10_000, help="simulated annealing iterations"
    )
    solve.add_argument("--start-temperature", type=float, default=5.0)
    solve.add_argument("--end-temperature", type=float, default=0.01)
    solve.add_argument("--depth", type=int, default=1, help="QAOA circuit depth")
    solve.add_argument("--search-steps", type=int, default=64, help="QAOA parameter-search trials")
    solve.add_argument("--max-qubits", type=int, default=14, help="QAOA statevector size guard")
    solve.add_argument("--top-k", type=int, default=10, help="number of leading QAOA outcomes")

    sample = commands.add_parser("sample", help="draw finite-shot samples from QAOA statevector")
    sample.add_argument("problem", help="path to a QUBO JSON document")
    sample.add_argument("--gammas", nargs="+", type=float, required=True)
    sample.add_argument("--betas", nargs="+", type=float, required=True)
    sample.add_argument("--shots", type=int, default=1_000)
    sample.add_argument("--seed", type=int, default=7)
    sample.add_argument("--max-qubits", type=int, default=14)

    benchmark = commands.add_parser("benchmark", help="run repeated seeded solver experiments")
    benchmark.add_argument("problem", help="path to a QUBO JSON document")
    benchmark.add_argument("--repeats", type=int, default=5)
    benchmark.add_argument("--seed", type=int, default=7)
    benchmark.add_argument("--iterations", type=int, default=10_000)
    benchmark.add_argument("--include-qaoa", action="store_true")
    benchmark.add_argument("--depth", type=int, default=1)
    benchmark.add_argument("--search-steps", type=int, default=32)
    benchmark.add_argument("--max-exact-variables", type=int, default=18)
    benchmark.add_argument("--max-qubits", type=int, default=12)

    convert = commands.add_parser("convert", help="convert a QUBO JSON problem to Ising form")
    convert.add_argument("problem", help="path to a QUBO JSON document")
    convert.add_argument("--format", choices=("ising",), default="ising")

    serve = commands.add_parser("serve", help="launch the local browser research workbench")
    serve.add_argument("--host", default=os.environ.get("QCORE_HOST", "127.0.0.1"))
    serve.add_argument("--port", type=int, default=os.environ.get("QCORE_PORT", "8000"))

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "serve":
        if not 1 <= args.port <= 65_535:
            parser.error("--port must be between 1 and 65535")
        try:
            from .webapp.server import run
        except ImportError:
            print(
                'qcore: web application dependencies are missing; install with '
                '"python -m pip install -e .[app]"',
                file=sys.stderr,
            )
            return 2
        try:
            run(args.host, args.port)
        except SystemExit as exc:
            if exc.code not in (None, 0):
                print(f"qcore: error: {exc}", file=sys.stderr)
                return 2
            return 0
        return 0

    try:
        qubo = load_qubo(args.problem)
        if args.command == "validate":
            result = {
                "valid": True,
                "num_variables": qubo.num_variables,
                "num_terms": len(qubo.terms),
                "variables": list(qubo.variables),
            }
        elif args.command == "convert":
            result = {
                "source_format": "qubo",
                "target_format": "ising",
                "model": qubo_to_ising(qubo).to_dict(),
                "mapping": "spin = 1 - 2 * bit",
            }
        elif args.command == "sample":
            result = sample_qaoa_measurements(
                qubo,
                args.gammas,
                args.betas,
                shots=args.shots,
                seed=args.seed,
                max_qubits=args.max_qubits,
            ).to_dict()
        elif args.command == "benchmark":
            result = benchmark_solvers(
                qubo,
                repeats=args.repeats,
                seed=args.seed,
                annealing_iterations=args.iterations,
                include_qaoa=args.include_qaoa,
                qaoa_depth=args.depth,
                qaoa_search_steps=args.search_steps,
                max_exact_variables=args.max_exact_variables,
                max_qubits=args.max_qubits,
            )
        elif args.algorithm == "exact":
            result = solve_exact(qubo, max_variables=args.max_variables).to_dict()
        elif args.algorithm == "anneal":
            result = solve_simulated_annealing(
                qubo,
                iterations=args.iterations,
                start_temperature=args.start_temperature,
                end_temperature=args.end_temperature,
                seed=args.seed,
            ).to_dict()
        else:
            result = optimize_qaoa(
                qubo,
                depth=args.depth,
                search_steps=args.search_steps,
                seed=args.seed,
                max_qubits=args.max_qubits,
                top_k=args.top_k,
            ).to_dict()
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except (OSError, json.JSONDecodeError, QCOREError, ValueError) as exc:
        print(f"qcore: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
