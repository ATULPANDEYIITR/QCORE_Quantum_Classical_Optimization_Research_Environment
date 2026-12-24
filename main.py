"""Compatibility entry point for running QCORE from a source checkout."""

from qcore.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
