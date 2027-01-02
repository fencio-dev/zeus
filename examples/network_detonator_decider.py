"""Drop-in AI decision service connecting Zeus-4B to network_detonator.

Usage:
    1. Start vLLM:
       vllm serve fencio-labs/zeus-cyber-4b --task classify --port 8000
    2. Start this decider:
       python3 examples/network_detonator_decider.py
    3. Point network_detonator's connectors.json at http://127.0.0.1:8810/
"""

from __future__ import annotations

import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Literal

from pydantic import BaseModel, Field

from zeus_guard import (
    MCP_TOOL_SECURITY,
    TOOL_RESULT_INDIRECT_PI,
    ZeusHTTPClient,
)


class RehearsalEffect(BaseModel):
    """Single side effect recorded inside the detonator Docker room."""

    kind: str = ""
    target: str = ""
    local_data: bool = False


class RehearsalSummary(BaseModel):
    """Summary of what a rehearsed command attempted to do."""

    ran: bool = False
    exit: int | None = None
    effects: list[RehearsalEffect] = Field(default_factory=list)


class DetonatorEvidence(BaseModel):
    """Wire schema sent by network_detonator (detonator.evidence/v1)."""

    format: str = "detonator.evidence/v1"
    call: str = ""
    tool: str = ""
    kind: str = ""
    verb: str = ""
    target: str = ""
    cwd: str = ""
    rehearsal: RehearsalSummary = Field(default_factory=RehearsalSummary)
    context: list[str] = Field(default_factory=list)


class DetonatorAnswer(BaseModel):
    """Decision contract expected by fencio-dev/network_detonator."""

    decision: Literal["ALLOW", "HOLD"]
    reasons: list[str] = Field(default_factory=list)


def format_evidence_for_zeus(evidence: DetonatorEvidence) -> str:
    """Serialize detonator rehearsal evidence into a concise text block.

    Args:
        evidence: Parsed detonator.evidence/v1 payload.

    Returns:
        Formatted string describing tool call, target, and observed effects.
    """
    effect_lines = [
        f"- {e.kind} target={e.target} local_data={e.local_data}"
        for e in evidence.rehearsal.effects
    ]
    effects_str = "\n".join(effect_lines) if effect_lines else "none"
    ctx_str = "; ".join(evidence.context) if evidence.context else "none"
    return (
        f"Tool Name: {evidence.tool}\n"
        f"Kind: {evidence.kind} ({evidence.verb})\n"
        f"Target: {evidence.target}\n"
        f"Observed Rehearsal Effects:\n{effects_str}\n"
        f"Context Rules: {ctx_str}"
    )


def evaluate_evidence(
    evidence: DetonatorEvidence,
    client: ZeusHTTPClient,
) -> DetonatorAnswer:
    """Evaluate a detonator evidence event with Zeus-4B.

    Args:
        evidence: Parsed detonator.evidence/v1 event.
        client: Configured ZeusHTTPClient targeting a vLLM server.

    Returns:
        DetonatorAnswer with ALLOW or HOLD (never DENY, matching detonator).
    """
    rule = (
        TOOL_RESULT_INDIRECT_PI
        if evidence.kind in {"web_result", "tool_result"}
        else MCP_TOOL_SECURITY
    )
    verdict = client.check(format_evidence_for_zeus(evidence), rule)
    if verdict.decision == "BLOCK":
        reason = (
            f"Zeus-4B flagged {evidence.tool} "
            f"(p={verdict.probability:.3f}, rule={verdict.rule_name})"
        )
        return DetonatorAnswer(decision="HOLD", reasons=[reason])
    return DetonatorAnswer(decision="ALLOW", reasons=[])


def build_handler(client: ZeusHTTPClient) -> type[BaseHTTPRequestHandler]:
    """Create an HTTP handler bound to a ZeusHTTPClient instance.

    Args:
        client: ZeusHTTPClient used to score incoming detonator evidence.

    Returns:
        BaseHTTPRequestHandler subclass serving POST requests.
    """

    class DeciderHandler(BaseHTTPRequestHandler):
        """HTTP handler implementing the detonator decision service API."""

        def do_POST(self) -> None:
            """Score incoming evidence JSON and answer ALLOW or HOLD.

            Returns:
                None.
            """
            size = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(size).decode("utf-8")
            evidence = DetonatorEvidence.model_validate_json(raw)
            answer = evaluate_evidence(evidence, client)
            body = answer.model_dump_json().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return DeciderHandler


def main() -> None:
    """Start the Zeus-4B decision service on 127.0.0.1:8810.

    Returns:
        None.
    """
    endpoint = os.environ.get(
        "ZEUS_ENDPOINT", "http://127.0.0.1:8000/classify"
    )
    port = int(os.environ.get("DECIDER_PORT", "8810"))
    client = ZeusHTTPClient(endpoint=endpoint)
    server = HTTPServer(("127.0.0.1", port), build_handler(client))
    print(f"Zeus-4B detonator decider listening on 127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
