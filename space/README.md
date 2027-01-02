---
title: Fencio Zeus-Cyber-4B Security Firewall
emoji: "\U0001F6E1"
colorFrom: green
colorTo: blue
sdk: gradio
sdk_version: 5.25.2
app_file: app.py
pinned: true
license: apache-2.0
models:
  - fencio-labs/zeus-cyber-4b
short_description: Single-pass 4B security classifier for AI agents and HTTP
---

# Fencio Zeus-Cyber-4B Interactive Demo

Interactive Hugging Face Space for **Fencio Zeus-Cyber-4B**
(`fencio-labs/zeus-cyber-4b`, checkpoint `zeus-v0.7.2-rl`), a 4B-parameter
Apache-2.0 sequence classifier covering prompt injection, indirect tool-output
poisoning, MCP tool-description poisoning, HTTP/WAF payloads, cyber defense,
and harmful content in a single forward pass.

## Configuration

- **ZeroGPU / GPU Space (default):** Loads `fencio-labs/zeus-cyber-4b`
  directly via `transformers` (`bfloat16`, `trust_remote_code=False`).
- **Remote vLLM endpoint (optional):** Set `ZEUS_ENDPOINT` (and optional
  `ZEUS_API_KEY` / `ZEUS_MODEL`) in Space variables to proxy to any
  `vllm serve --task classify` deployment.

Source repository: [github.com/fencio-dev/zeus](https://github.com/fencio-dev/zeus).
