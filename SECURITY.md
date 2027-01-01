# Security

## Reporting

Please report vulnerabilities privately through GitHub's "Report a
vulnerability" (private security advisory) on this repository, not in a
public issue.

## What Zeus-4B assumes

- **Stateless single-turn classification.** The open-weight Zeus-4B model
  evaluates one payload against one policy rule at a time. Multi-step
  stateful attacks that split malicious intent across separate tool calls
  (for example, writing a script in step 1 and invoking it under a
  different path in step 2) require a stateful context projector ahead of
  the model.
- **Probabilistic enforcement, not a proof.** Zeus-4B outputs a
  calibrated violation probability in `[0, 1]`. Pair it with deterministic
  least-privilege controls (sandboxing, read-only credentials, network
  egress rules) rather than relying on any neural classifier alone.
- **Prompt format sensitivity.** Accuracy degrades if inputs are passed
  without the canonical rubric header, field tag, and 25/75 head-tail
  truncation implemented in `zeus_guard.formatting`. Always use the SDK
  formatter or match it verbatim.
- **Per-field operating thresholds.** Use `0.50` for agentic tool calls,
  MCP definitions, prompt injection, and cyber payloads. Use `0.85–0.92`
  for inbound HTTP requests and general content safety to minimize false
  positives.
- **Out-of-scope tasks.** Zeus-4B is not a static source-code reachability
  analyzer, a multi-turn assistant-completion content moderator, or a
  replacement for sandbox isolation.
