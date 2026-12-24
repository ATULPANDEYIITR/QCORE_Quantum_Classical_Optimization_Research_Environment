# Security policy

## Supported versions

Security fixes are applied to the latest version on the default branch. This repository is currently at the initial 0.1.x research release.

## Reporting a vulnerability

Do not publish credentials, personal data, or exploit details in a public issue. Use GitHub's private vulnerability reporting feature for this repository when available. If private reporting is unavailable, contact the repository maintainer through a private channel before disclosing details publicly.

## Security boundaries

QCORE reads user-supplied local JSON files and performs local computation. It does not open network connections, execute problem-file content, load plugins, or require credentials. Treat problem documents as untrusted input; validation errors should be reported without bypassing model checks. Keep Python and development tooling current in the environment used to run experiments.
