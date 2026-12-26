"""Local-first ASGI server launcher for QCORE."""

from __future__ import annotations

import ipaddress
import os

from .app import create_app


def _is_loopback(host: str) -> bool:
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    """Run QCORE, requiring a strong bearer token for non-loopback binds."""

    token = os.environ.get("QCORE_API_TOKEN")
    if token and len(token) < 32:
        raise SystemExit("QCORE_API_TOKEN must contain at least 32 characters")
    if not _is_loopback(host) and not token:
        raise SystemExit(
            "Refusing a non-loopback bind without QCORE_API_TOKEN. "
            "Set a random token of at least 32 characters or use --host 127.0.0.1."
        )
    try:
        import uvicorn
    except ImportError as exc:
        raise SystemExit(
            'The web app requires optional dependencies. Install with: '
            'python -m pip install "qcore-research[app]"'
        ) from exc

    uvicorn.run(
        create_app(api_token=token),
        host=host,
        port=port,
        log_level="info",
        access_log=False,
        server_header=False,
        date_header=False,
    )
