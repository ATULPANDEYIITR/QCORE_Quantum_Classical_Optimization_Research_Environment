"""Compatibility entry point for running QCORE from a source checkout."""

import qcore.cli


if __name__ == "__main__":
    raise SystemExit(qcore.cli.main())
