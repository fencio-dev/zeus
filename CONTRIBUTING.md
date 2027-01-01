# Contributing

## Setup

You need Python 3.10+.

```bash
make deps      # creates .venv and installs zeus-guard with dev tools
make test      # runs unit tests and house-rule checks
make lint      # runs ruff and mypy --strict
```

## Layout

- `zeus_guard/` — lightweight Python SDK (prompt formatting, policy presets,
  Transformers and vLLM/HTTP clients).
- `benchmarks/` — reproducible public benchmark runner, figure generator,
  and canonical JSON results.
- `examples/` — drop-in middleware for MCP tools, FastAPI/HTTP, and
  `fencio-dev/network_detonator`.
- `adapters/` — third-party leaderboard adapters (`AgentDojo` and Horizon
  Labs Prompt Injection Leaderboard).
- `pytest/` — unit tests and automated house-rule checks.

## House rules

Enforced by `pytest/test_conventions.py` so `make test` fails if any rule
is violated:

- Python lines are at most 80 characters.
- Every function and class has a docstring. Functions document their
  arguments (`Args:`) and return values (`Returns:` or `Yields:`).
- Data crossing a function boundary uses typed Pydantic models, not loose
  dicts.
- No internal customer data, private datasets, or non-public endpoints may
  be added to this repository.

## Pull requests

Describe what changed and why, add or update tests, and state what you did
not verify. A pull request is merged only after a code owner approves it.
