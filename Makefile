.PHONY: deps test lint figures paper clean-check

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

paper: figures
	mkdir -p paper/figures
	for f in fig1_efficiency_frontier fig2_six_axis_radar fig3_leaderboard_standing fig4_f1_vs_fpr_operating_curve fig5_batch_policy_scaling fig6_honest_peer_gaps; do \
		rsvg-convert -f pdf -o paper/figures/$$f.pdf assets/charts/$${f}_light.svg; \
	done
	cd paper && tectonic -X compile zeus_4b_technical_report.tex

clean-check:
	@! grep -rnE "s3://|arn:aws:|AKIA[0-9A-Z]{16}|i-[0-9a-f]{17}|BEGIN (RSA|OPENSSH|EC) PRIVATE KEY|hf_[A-Za-z0-9]{20,}|gh[po]_[A-Za-z0-9]{20,}" \
		zeus_guard benchmarks examples adapters space README.md MODEL_CARD.md paper 2>/dev/null \
		&& echo "Hygiene check passed: zero credentials or cloud URIs detected."
