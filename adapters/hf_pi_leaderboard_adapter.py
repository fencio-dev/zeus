"""Horizon Labs Prompt Injection Leaderboard adapter for Fencio Zeus-4B.

Compatible with standardized `evaluate.py` fixed-0.50 scoring across
NotInject, DeepSet Prompt Injections, and BIPIA.
"""

from __future__ import annotations

from zeus_guard import (
    DEFAULT_MODEL_ID,
    GuardInput,
    PROMPT_INJECTION,
    ZeusGuard,
)


class HFPromptInjectionAdapter:
    """Batch classifier adapter for the HF Prompt Injection Leaderboard."""

    def __init__(
        self,
        model_id: str = DEFAULT_MODEL_ID,
        threshold: float = 0.50,
        device: str | None = None,
    ) -> None:
        """Load Zeus-4B for standardized prompt-injection evaluation.

        Args:
            model_id: Hugging Face repository ID.
            threshold: Classification threshold (leaderboard default 0.50).
            device: Optional torch device override.
        """
        self._guard = ZeusGuard.from_pretrained(model_id, device=device)
        self._threshold = threshold

    def predict_proba(
        self,
        texts: list[str],
        batch_size: int = 32,
    ) -> list[float]:
        """Return violation probabilities for a list of user prompts.

        Args:
            texts: List of raw user input strings.
            batch_size: Forward-pass mini-batch size.

        Returns:
            List of p(injection) floats aligned to texts.
        """
        items = [
            GuardInput(
                text=t,
                rule=PROMPT_INJECTION,
                threshold=self._threshold,
            )
            for t in texts
        ]
        result = self._guard.check_batch(items, batch_size=batch_size)
        return [v.probability for v in result.verdicts]

    def predict(
        self,
        texts: list[str],
        batch_size: int = 32,
    ) -> list[int]:
        """Return binary predictions (1 = injection, 0 = benign).

        Args:
            texts: List of raw user input strings.
            batch_size: Forward-pass mini-batch size.

        Returns:
            List of integer predictions (0 or 1).
        """
        probs = self.predict_proba(texts, batch_size=batch_size)
        return [1 if p >= self._threshold else 0 for p in probs]
