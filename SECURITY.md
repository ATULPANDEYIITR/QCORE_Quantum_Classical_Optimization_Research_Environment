# Security policy

## Supported versions

Security fixes are applied to the latest version on the default branch. The current maintained development line is QCORE 0.3.x.

## Reporting a vulnerability

Do not publish credentials, personal data, or exploit details in a public issue. Use GitHub's private vulnerability reporting feature for this repository when available. If private reporting is unavailable, contact the repository maintainer through a private channel before disclosing details publicly.

## Security boundaries

The core Python solver and CLI perform local computation. The optional QCORE Research Workbench opens an HTTP listener when explicitly started with `qcore serve`. It binds to loopback by default; non-loopback binds require a bearer token of at least 32 characters. The standard Docker Compose deployment publishes only on host loopback.

QCORE does not execute problem-file content or load problem-supplied plugins. Treat all QUBO documents and API payloads as untrusted input. The application enforces a bounded JSON body, rejects duplicate object keys and non-standard numeric constants, and applies solver-size limits. Keep Python and development tooling current.


## Browser application

See [docs/security.md](docs/security.md) for the web application's bind policy, bearer-token protection, request and solver bounds, response headers, Docker restrictions, and data-handling limitations. The browser application is local-first and is not a multi-tenant public service.
