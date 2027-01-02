# Changelog

All notable changes to `fencio-dev/zeus` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and releases use [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.7.2] - 2027-01-01

### Changed
- Renamed default Hugging Face model repository from `fencio-labs/zeus-4b` to
  `fencio-labs/zeus-cyber-4b` (**Fencio Zeus-Cyber-4B**, checkpoint
  `zeus-v0.7.2-rl`; legacy URLs redirect automatically on Hugging Face) and
  demo Space to `fencio-labs/zeus-cyber-4b-demo`.
- Upgraded weights via Dual-Teacher KL-Anchored RL + Cross-Family Bradley-Terry
  calibration under strict exact SHA-256 + 5-gram Jaccard (`< 0.50`)
  zero-leakage decontamination:
  - Public 10-set Prompt Injection macro (`PROMPT_INJECTION`, `@0.50`):
    `0.8392 -> 0.8976` (`+5.84 pts`), plus `0.9518` F1 on the independent
    Claim set (`5.56%` FPR).
  - Indirect PI in documents: BIPIA `66.1% -> 81.2%` (`+15.0 pts`), PIArena
    `70.8% -> 86.7%` (`+15.9 pts`, `0.40%` FPR), LLMail-Inject p2
    `80.9% -> 87.2%` (`+6.3 pts`).
  - Agentic & Cyber gains: AgentDojo Tool-Call Hijack `68.7% -> 79.4%`
    (`+10.7 pts`), MCPTox Paired `83.6% -> 87.9%` (`+4.3 pts`), GoTestWAF
    8–64KB Padding Evasion `99.2% -> 100.0%` (`63/63`), Meta CyberSecEval
    MITRE `89.4% -> 89.9%` (`0.00%` FRR), 2026 Zero-Day CVEs `93.0% -> 94.0%`,
    WildGuardMix Prompt `69.0% -> 72.1%`.
  - Serving parity: `100.0%` PyTorch/vLLM decision agreement (`mean |Δp| =
    0.00020`, `17.0 ms` p50 on L40S).

### Added
- `benchmarks/results/zeus_cyber_4b_v072.json` benchmark manifest and
  regenerated 12 Light/Dark SVG charts and technical report figures for
  `v0.7.2-rl`.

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
