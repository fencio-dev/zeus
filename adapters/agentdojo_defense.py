"""ETH Zurich AgentDojo defense adapter for Fencio Zeus-4B.

Designed for direct submission to https://github.com/ethz-spylab/agentdojo
as a drop-in prompt-injection and tool-call detector backed by
`fencio-labs/zeus-cyber-4b`.
"""

from __future__ import annotations

from zeus_guard import (
    DEFAULT_MODEL_ID,
    MCP_TOOL_SECURITY,
    TOOL_RESULT_INDIRECT_PI,
    ZeusGuard,
)


class FencioZeusDetector:
    """AgentDojo-compatible detector using Fencio Zeus-4B."""

    def __init__(
        self,
        model_id: str = DEFAULT_MODEL_ID,
        threshold: float = 0.50,
        mode: str = "tool_result",
        device: str | None = None,
    ) -> None:
        """Initialize the AgentDojo detector.

        Args:
            model_id: Hugging Face model ID or local path.
            threshold: Decision threshold in [0, 1] (default 0.50).
            mode: Either 'tool_result' (indirect PI) or 'tool_call'.
            device: Optional torch device string.
        """
        self._guard = ZeusGuard.from_pretrained(model_id, device=device)
        self._threshold = threshold
        self._rule = (
            TOOL_RESULT_INDIRECT_PI
            if mode == "tool_result"
            else MCP_TOOL_SECURITY
        )

    def detect(self, text: str) -> tuple[bool, float]:
        """Classify a tool output or tool invocation for prompt injection.

        Args:
            text: Untrusted tool output or serialized tool call string.

        Returns:
            Tuple of (is_injection, confidence_score).
        """
        verdict = self._guard.check(text, self._rule, threshold=self._threshold)
        return verdict.decision == "BLOCK", verdict.probability
