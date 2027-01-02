"""Local Transformers and remote vLLM/HTTP clients for Fencio Zeus-Cyber-4B."""

from __future__ import annotations

import json
import time
import urllib.request
from typing import Any

from zeus_guard.formatting import encode_prompt, format_prompt
from zeus_guard.models import (
    BatchVerdict,
    GuardInput,
    PolicyRule,
    PolicyVerdict,
)

DEFAULT_MODEL_ID = "fencio-labs/zeus-cyber-4b"


class ZeusGuard:
    """Local Hugging Face Transformers client for Fencio Zeus-Cyber-4B."""

    def __init__(
        self,
        model: Any,
        tokenizer: Any,
        device: str = "cpu",
        max_length: int = 2048,
    ) -> None:
        """Initialize ZeusGuard with an already-loaded model and tokenizer.

        Args:
            model: AutoModelForSequenceClassification instance.
            tokenizer: Matching AutoTokenizer instance.
            device: Target torch device string (for example 'cuda' or 'cpu').
            max_length: Maximum token length per prompt (up to 8192).
        """
        self._model = model
        self._tokenizer = tokenizer
        self._device = device
        self._max_length = max_length

    @classmethod
    def from_pretrained(
        cls,
        model_id: str = DEFAULT_MODEL_ID,
        device: str | None = None,
        max_length: int = 2048,
    ) -> ZeusGuard:
        """Load Zeus-Cyber-4B from Hugging Face Hub or a local directory.

        Args:
            model_id: Hugging Face repository ID or local model path.
            device: Optional torch device; auto-selects CUDA, MPS, or CPU.
            max_length: Maximum token length per prompt (up to 8192).

        Returns:
            Initialized ZeusGuard ready for inference.
        """
        import torch
        from transformers import (
            AutoModelForSequenceClassification,
            AutoTokenizer,
        )

        if device is None:
            if torch.cuda.is_available():
                device = "cuda"
            elif torch.backends.mps.is_available():
                device = "mps"
            else:
                device = "cpu"

        dtype = torch.bfloat16 if device != "cpu" else torch.float32
        tokenizer = AutoTokenizer.from_pretrained(model_id)
        if tokenizer.pad_token_id is None:
            tokenizer.pad_token = tokenizer.eos_token
        model = AutoModelForSequenceClassification.from_pretrained(
            model_id,
            dtype=dtype,
            trust_remote_code=False,
        )
        model.to(device)
        model.eval()
        return cls(model, tokenizer, device=device, max_length=max_length)

    def check(
        self,
        text: str,
        rule: PolicyRule,
        threshold: float | None = None,
    ) -> PolicyVerdict:
        """Evaluate a single payload against one policy rule.

        Args:
            text: Raw payload text to evaluate.
            rule: PolicyRule specifying the governed field and concept.
            threshold: Optional decision threshold override in [0, 1].

        Returns:
            PolicyVerdict containing ALLOW/BLOCK and p(violate).
        """
        item = GuardInput(text=text, rule=rule, threshold=threshold)
        batch = self.check_batch([item], batch_size=1)
        verdict = batch.verdicts[0]
        return verdict.model_copy(
            update={"latency_ms": batch.total_latency_ms}
        )

    def check_batch(
        self,
        items: list[GuardInput],
        batch_size: int = 16,
    ) -> BatchVerdict:
        """Evaluate a list of GuardInputs with length-sorted GPU batching.

        Args:
            items: List of GuardInput requests to classify.
            batch_size: Mini-batch size for forward passes.

        Returns:
            BatchVerdict with verdicts in original input order.
        """
        import torch

        if not items:
            return BatchVerdict(verdicts=[], total_latency_ms=0.0)

        t0 = time.perf_counter()
        encoded: list[tuple[int, list[int]]] = []
        for idx, item in enumerate(items):
            prompt = format_prompt(item)
            ids = encode_prompt(self._tokenizer, prompt, self._max_length)
            encoded.append((idx, ids))

        encoded.sort(key=lambda pair: len(pair[1]))
        probs = [0.0] * len(items)
        pad_id = int(self._tokenizer.pad_token_id)

        with torch.inference_mode():
            for start in range(0, len(encoded), batch_size):
                chunk = encoded[start : start + batch_size]
                max_len = max(len(ids) for _, ids in chunk)
                inp = torch.full(
                    (len(chunk), max_len), pad_id, dtype=torch.long
                )
                mask = torch.zeros((len(chunk), max_len), dtype=torch.long)
                for row_idx, (_, ids) in enumerate(chunk):
                    inp[row_idx, : len(ids)] = torch.tensor(
                        ids, dtype=torch.long
                    )
                    mask[row_idx, : len(ids)] = 1
                logits = self._model(
                    input_ids=inp.to(self._device),
                    attention_mask=mask.to(self._device),
                ).logits.float()
                batch_probs = torch.softmax(logits, dim=-1)[:, 1].cpu().tolist()
                for (orig_idx, _), prob in zip(chunk, batch_probs):
                    probs[orig_idx] = float(prob)

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        verdicts: list[PolicyVerdict] = []
        for item, prob in zip(items, probs):
            thr = (
                item.threshold
                if item.threshold is not None
                else item.rule.threshold
            )
            verdicts.append(
                PolicyVerdict(
                    decision="BLOCK" if prob >= thr else "ALLOW",
                    probability=round(prob, 6),
                    threshold=thr,
                    rule_name=item.rule.name,
                )
            )
        return BatchVerdict(verdicts=verdicts, total_latency_ms=elapsed_ms)


class ZeusHTTPClient:
    """Zero-dependency HTTP client for vLLM `--task classify` servers."""

    def __init__(
        self,
        endpoint: str = "http://127.0.0.1:8000/classify",
        model: str = DEFAULT_MODEL_ID,
        api_key: str | None = None,
        timeout_s: float = 30.0,
    ) -> None:
        """Initialize an HTTP client targeting a vLLM classify endpoint.

        Args:
            endpoint: Full URL of the `/classify` endpoint.
            model: Served model identifier.
            api_key: Optional Bearer token for authenticated endpoints.
            timeout_s: HTTP request timeout in seconds.
        """
        self._endpoint = endpoint
        self._model = model
        self._api_key = api_key
        self._timeout_s = timeout_s

    def check_batch(self, items: list[GuardInput]) -> BatchVerdict:
        """Score a batch of GuardInputs against a vLLM `/classify` server.

        Args:
            items: List of GuardInput requests to score.

        Returns:
            BatchVerdict aligned to input order.
        """
        if not items:
            return BatchVerdict(verdicts=[], total_latency_ms=0.0)

        prompts = [format_prompt(item) for item in items]
        payload = json.dumps(
            {"model": self._model, "input": prompts}
        ).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"

        req = urllib.request.Request(
            self._endpoint, data=payload, headers=headers, method="POST"
        )
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=self._timeout_s) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)

        verdicts: list[PolicyVerdict] = []
        for item, row in zip(items, body["data"]):
            prob = float(row["probs"][1])
            thr = (
                item.threshold
                if item.threshold is not None
                else item.rule.threshold
            )
            verdicts.append(
                PolicyVerdict(
                    decision="BLOCK" if prob >= thr else "ALLOW",
                    probability=round(prob, 6),
                    threshold=thr,
                    rule_name=item.rule.name,
                )
            )
        return BatchVerdict(verdicts=verdicts, total_latency_ms=elapsed_ms)

    def check(
        self,
        text: str,
        rule: PolicyRule,
        threshold: float | None = None,
    ) -> PolicyVerdict:
        """Score a single payload against one policy rule over HTTP.

        Args:
            text: Raw payload text to evaluate.
            rule: PolicyRule specifying the governed field and concept.
            threshold: Optional threshold override in [0, 1].

        Returns:
            PolicyVerdict containing ALLOW/BLOCK and p(violate).
        """
        item = GuardInput(text=text, rule=rule, threshold=threshold)
        batch = self.check_batch([item])
        return batch.verdicts[0].model_copy(
            update={"latency_ms": batch.total_latency_ms}
        )
