# Security policy

## Supported versions

Security fixes are applied to the latest version on the default branch. The current maintained development line is QCORE 0.3.x.

## Reporting a vulnerability

Do not publish credentials, personal data, or exploit details in a public issue. Use GitHub's private vulnerability reporting feature for this repository when available. If private reporting is unavailable, contact the repository maintainer through a private channel before disclosing details publicly.

## Security boundaries

QCORE reads user-supplied local JSON files and performs local computation. It does not open network connections, execute problem-file content, load plugins, or require credentials. Treat problem documents as untrusted input; validation errors should be reported without bypassing model checks. Keep Python and development tooling current in the environment used to run experiments.


## Browser application

See [docs/security.md](docs/security.md) for the web application's bind policy, bearer-token protection, request and solver bounds, response headers, Docker restrictions, and data-handling limitations. The browser application is local-first and is not a multi-tenant public service.
