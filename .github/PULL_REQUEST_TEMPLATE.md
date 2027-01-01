## Summary

Brief description of what this change does and why.

## Checklist

- [ ] `make test` passes (`pytest -q`, including 80-character line limit and docstring conventions)
- [ ] `make lint` passes (`ruff check` and `mypy --strict zeus_guard`)
- [ ] `make clean-check` passes (no private infrastructure identifiers or internal suites)
- [ ] If benchmark numbers changed, `benchmarks/results/zeus_4b_v062.json` and `make figures` were updated together
- [ ] Documentation updated (`README.md`, `CHANGELOG.md`, or `MODEL_CARD.md`) where applicable
