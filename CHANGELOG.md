# Changelog

All notable changes to `fencio-dev/zeus` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and releases use [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.6.2] - 2027-01-01

### Added
- Initial public release of `zeus-guard` (`zeus_guard/`):
  - `ZeusGuard` (Hugging Face `AutoModelForSequenceClassification`,
    `trust_remote_code=False`) and zero-dependency `ZeusHTTPClient` for
    `vllm serve --task classify`.
  - Canonical rubric formatter with 25/75 head-tail token truncation
    (`zeus_guard.formatting`).
  - Six calibrated policy presets (`PROMPT_INJECTION`, `MCP_TOOL_SECURITY`,
    `TOOL_RESULT_INDIRECT_PI`, `HTTP_WAF`, `CYBER_OFFENSE`, `GENERAL_SAFETY`)
    plus `custom_policy()` builder.
- Examples including `examples/network_detonator_decider.py` (drop-in
  `detonator.evidence/v1` decision service for `fencio-dev/network_detonator`),
  MCP tool firewall, HTTP/WAF middleware, and Transformers/vLLM quickstarts.
- Community leaderboard adapters for ETH Zurich `AgentDojo` and the Horizon
  Labs Hugging Face Prompt Injection Leaderboard.
- Reproducible benchmark manifest (`benchmarks/results/zeus_4b_v062.json`),
  evaluator (`benchmarks/run_eval.py`), clean-room verifier
  (`benchmarks/verify_cleanroom.py`), and dual-theme Fencio SVG figure
  generator (`benchmarks/plot_figures.py`, 6 Light/Dark charts).
- Hugging Face `MODEL_CARD.md`, interactive Gradio Space (`space/`), and
  LaTeX technical report (`paper/zeus_4b_technical_report.tex`).
