"""Domain-specific exceptions raised by QCORE."""


class QCOREError(Exception):
    """Base exception for expected QCORE errors."""


class QUBOValidationError(QCOREError, ValueError):
    """Raised when a QUBO model or assignment is invalid."""


class SolverConfigurationError(QCOREError, ValueError):
    """Raised when a solver configuration is invalid."""
