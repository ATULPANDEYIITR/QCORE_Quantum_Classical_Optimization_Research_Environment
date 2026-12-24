"""Compatibility entry point for running QCORE from a source checkout."""

from qcore import cli


if __name__ == "__main__":
    raise SystemExit(cli.main())
