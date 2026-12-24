import pytest

from qcore import QUBO


@pytest.fixture
def triangle_maxcut() -> QUBO:
    # Minimize -cut on a three-node complete graph. The optimum is -2.
    return QUBO(
        variables=("a", "b", "c"),
        terms={
            ("a", "a"): -2,
            ("b", "b"): -2,
            ("c", "c"): -2,
            ("a", "b"): 2,
            ("a", "c"): 2,
            ("b", "c"): 2,
        },
    )
