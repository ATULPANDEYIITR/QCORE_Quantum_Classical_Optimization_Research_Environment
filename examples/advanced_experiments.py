"""Run a compact end-to-end QCORE 0.2 research workflow."""

from __future__ import annotations

import json

from qcore import (
    benchmark_solvers,
    ising_to_qubo,
    knapsack_qubo,
    max_cut_qubo,
    number_partitioning_qubo,
    qubo_to_ising,
    sample_qaoa_measurements,
    solve_exact,
)


def main() -> None:
    maxcut = max_cut_qubo(
        [("a", "b", 1.0), ("b", "c", 1.0), ("a", "c", 1.0)],
        nodes=("a", "b", "c"),
    )
    exact_cut = solve_exact(maxcut)
    ising = qubo_to_ising(maxcut)
    restored, conversion_offset = ising_to_qubo(ising)

    partition = number_partitioning_qubo([1, 2, 3, 7])
    partition_result = solve_exact(partition)

    knapsack = knapsack_qubo(
        {"book": 2, "lamp": 3, "chair": 4},
        {"book": 3, "lamp": 4, "chair": 5},
        capacity=5,
    )
    knapsack_result = solve_exact(knapsack)

    measurements = sample_qaoa_measurements(
        maxcut, [0.4], [0.2], shots=256, seed=23
    )
    experiment = benchmark_solvers(
        maxcut,
        repeats=2,
        seed=23,
        annealing_iterations=500,
        include_qaoa=True,
        qaoa_search_steps=4,
    )

    print(json.dumps({
        "maxcut_exact": exact_cut.to_dict(),
        "ising": ising.to_dict(),
        "round_trip_offset": conversion_offset,
        "round_trip_energy": restored.evaluate(exact_cut.bitstring),
        "partition_exact": partition_result.to_dict(),
        "knapsack_exact": knapsack_result.to_dict(),
        "qaoa_measurements": measurements.to_dict(),
        "benchmark_summary": experiment["summary"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
