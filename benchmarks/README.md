# Public Benchmark Suite

This directory contains the canonical public benchmark manifests
(`results/zeus_cyber_4b_v072.json` and historical `results/zeus_4b_v062.json`),
the reproducible evaluator (`run_eval.py`), and the Fencio-branded axis figure
generator (`plot_figures.py`).

## Evaluation hygiene

- **Zero training leakage:** 83,708 normalized SHA-256 hashes (plus 5-gram
  Jaccard deduplication `< 0.50` in `v0.7.2`) covering every public held-out
  benchmark row were blocked from training and RL polish.
- **Serving parity:** PyTorch (`AutoModelForSequenceClassification`) and vLLM
  (`--task classify`) match with 100.0% decision parity at both `0.50` and
  `0.92` (`mean |delta p| = 0.00020`).
- **Per-field operating thresholds:**
  - `0.50` for agentic tool calls, MCP definitions, prompt injection, and
    cyber payloads.
  - `0.85-0.92` for inbound HTTP requests and general content safety.

## Running an evaluation

```bash
# Local Hugging Face Transformers
python3 benchmarks/run_eval.py \
  --dataset path/to/notinject.jsonl \
  --preset prompt_injection \
  --mode local

# Against a running vLLM server
vllm serve fencio-labs/zeus-cyber-4b --task classify --port 8000
python3 benchmarks/run_eval.py \
  --dataset path/to/csic2010.jsonl \
  --preset http_waf \
  --mode vllm
```

## Regenerating all README and paper figures

```bash
make figures
```
