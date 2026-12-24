"""QCORE: a reproducible quantum-classical QUBO research environment."""

from .annealing import solve_simulated_annealing
from .benchmark import benchmark_solvers
from .errors import QCOREError, QUBOValidationError, SolverConfigurationError
from .exact import solve_exact
from .ising import IsingModel, ising_to_qubo, qubo_to_ising
from .model import QUBO, QUBOTerm
from .problems import (
    add_cardinality_penalty,
    knapsack_qubo,
    max_cut_qubo,
    number_partitioning_qubo,
)
from .qaoa import optimize_qaoa, simulate_qaoa
from .results import MeasurementResult, QAOAResult, SolveResult
from .sampling import sample_qaoa_measurements

__all__ = [
    "IsingModel",
    "MeasurementResult",
    "QAOAResult",
    "QCOREError",
    "QUBO",
    "QUBOTerm",
    "QUBOValidationError",
    "SolveResult",
    "SolverConfigurationError",
    "add_cardinality_penalty",
    "benchmark_solvers",
    "ising_to_qubo",
    "knapsack_qubo",
    "max_cut_qubo",
    "number_partitioning_qubo",
    "optimize_qaoa",
    "qubo_to_ising",
    "sample_qaoa_measurements",
    "simulate_qaoa",
    "solve_exact",
    "solve_simulated_annealing",
]

__version__ = "0.2.0"
