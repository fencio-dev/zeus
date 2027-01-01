---
title: Fencio Zeus-4B Security Firewall
emoji: "\U0001F6E1"
colorFrom: teal
colorTo: gray
sdk: gradio
sdk_version: 5.20.0
app_file: app.py
pinned: false
license: apache-2.0
short_description: Single-pass 4B security classifier for AI agents and web traffic
---

# Fencio Zeus-4B Interactive Demo

Interactive Hugging Face Space for **Fencio Zeus-4B** (`fencio-labs/zeus-4b`),
a 4B-parameter Apache-2.0 sequence classifier covering prompt injection,
indirect tool-output poisoning, MCP tool-description poisoning, HTTP/WAF
payloads, and harmful content in a single forward pass.

## Configuration

The Space supports two inference backends:

- **Remote vLLM endpoint (recommended for ZeroGPU / CPU Spaces):** set
  `ZEUS_ENDPOINT` (and optional `ZEUS_API_KEY`) in the Space variables.
- **Local Transformers weights (GPU Space):** leave `ZEUS_ENDPOINT` unset to
  load `fencio-labs/zeus-4b` directly via `transformers`.

Source repository: [github.com/fencio-dev/zeus](https://github.com/fencio-dev/zeus).
