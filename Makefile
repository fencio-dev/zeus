.PHONY: deps test lint figures clean-check

VENV := .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

deps:
	python3 -m venv $(VENV)
	$(PIP) install -e ".[dev]"

test:
	$(PY) -m pytest -q

lint:
	$(VENV)/bin/ruff check zeus_guard benchmarks examples adapters space pytest
	$(VENV)/bin/mypy --strict zeus_guard

figures:
	python3 benchmarks/plot_figures.py --out assets/charts

clean-check:
	@! grep -rnE "s3://|arn:aws:|AKIA[0-9A-Z]{16}|i-[0-9a-f]{17}|BEGIN (RSA|OPENSSH|EC) PRIVATE KEY|hf_[A-Za-z0-9]{20,}|gh[po]_[A-Za-z0-9]{20,}" \
		zeus_guard benchmarks examples adapters space README.md MODEL_CARD.md paper 2>/dev/null \
		&& echo "Hygiene check passed: zero credentials or cloud URIs detected."
