# QCORE Application API

The optional browser application exposes a versioned JSON API at `/api/v1`. Interactive OpenAPI documentation is available at `/api/docs`.

## Authentication

Loopback deployments can run without a token. Non-loopback binds are refused unless `QCORE_API_TOKEN` is set to a random value of at least 32 characters. Protected API requests use:

```http
Authorization: Bearer YOUR_QCORE_API_TOKEN
```

The health endpoint, static browser shell, and API documentation are accessible without a bearer token. The token is not placed in URLs or stored with experiment records.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/health` | Application and storage health |
| POST | `/api/v1/validate` | Validate a QUBO document and fingerprint it |
| POST | `/api/v1/solve` | Run exact, annealing, or QAOA solver |
| POST | `/api/v1/convert/ising` | Convert QUBO to Ising |
| POST | `/api/v1/sample` | Draw finite-shot samples from QAOA simulation |
| POST | `/api/v1/benchmark` | Run repeated solver experiments |
| GET | `/api/v1/experiments` | List saved experiment summaries |
| GET | `/api/v1/experiments/{id}` | Read an archived experiment |
| GET | `/api/v1/experiments/{id}/export` | Download the full experiment JSON record |
| GET | `/api/v1/experiments/{id}/export` | Download the full experiment JSON record |
| DELETE | `/api/v1/experiments/{id}` | Delete an archived experiment |

## Solve request

```json
{
  "name": "Triangle MaxCut baseline",
  "algorithm": "exact",
  "seed": 7,
  "max_variables": 20,
  "problem": {
    "variables": ["a", "b"],
    "terms": [
      {"variables": ["a"], "coefficient": -1.0},
      {"variables": ["b"], "coefficient": -1.0},
      {"variables": ["a", "b"], "coefficient": 2.0}
    ]
  }
}
```

Algorithms are `exact`, `anneal`, and `qaoa`. The response contains a result plus an experiment record summary. The complete problem, configuration, result, problem SHA-256, QCORE version, Python version, and execution time are persisted in SQLite.

## Limits and errors

- QUBO JSON payload: maximum 5 MiB.
- Exact solver: API maximum 22 variables; browser default 20.
- QAOA statevector: API maximum 14 qubits.
- Sampling: maximum 100,000 shots per API request.
- Benchmark: maximum 10 repeats, 32 QAOA search steps, depth 3, and 1,000,000 annealing iterations per repeat.
- Experiment listing: maximum page size 100.
- Simultaneous CPU-heavy jobs: one by default, configurable from one to four with `QCORE_MAX_CONCURRENT_JOBS`. Excess jobs return HTTP 429 with a `Retry-After` header.

JSON API bodies reject duplicate object keys and non-standard NaN/Infinity constants. Request bodies are streamed with a size cap before FastAPI model validation. Invalid JSON returns HTTP 400. Duplicate JSON object keys and non-standard NaN/Infinity tokens are rejected before model parsing. JSON bodies are streamed with a hard size cap. Invalid JSON returns HTTP 400. Invalid requests return structured HTTP 422 responses. Oversized requests return HTTP 413. Missing records return HTTP 404. Requests without a required bearer token return HTTP 401.

Experiment listing uses stored result summaries so paging does not load full result payloads. The detail and export routes return the complete archived record.

Experiment listings use precomputed summaries rather than loading all full result documents. Detail and export routes return the complete archived record.
