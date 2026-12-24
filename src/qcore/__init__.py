"""QCORE: a reproducible quantum-classical QUBO research environment."""

from .annealing import solve_simulated_annealing
from .errors import QCOREError, QUBOValidationError, SolverConfigurationError
from .exact import solve_exact
from .model import QUBO, QUBOTerm
from .qaoa import optimize_qaoa, simulate_qaoa
from .results import QAOAResult, SolveResult

__all__ = [
    "QAOAResult",
    "QCOREError",
    "QUBO",
    "QUBOTerm",
    "QUBOValidationError",
    "SolveResult",
    "SolverConfigurationError",
    "optimize_qaoa",
    "simulate_qaoa",
    "solve_exact",
    "solve_simulated_annealing",
]

__version__ = "0.1.0"
