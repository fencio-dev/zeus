"""Reproducible public benchmark evaluator for Fencio Zeus-4B.

Evaluates any JSONL file containing `{"text": str, "label": 0 | 1}` rows
using either a local Hugging Face checkpoint (`--mode local`) or a running
vLLM `--task classify` server (`--mode vllm`).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pydantic import BaseModel

from zeus_guard import (
    CYBER_OFFENSE,
    DEFAULT_MODEL_ID,
    GENERAL_SAFETY,
    HTTP_WAF,
    MCP_TOOL_SECURITY,
    PROMPT_INJECTION,
    TOOL_RESULT_INDIRECT_PI,
    GuardInput,
    PolicyRule,
    ZeusGuard,
    ZeusHTTPClient,
)

PRESET_MAP: dict[str, PolicyRule] = {
    "prompt_injection": PROMPT_INJECTION,
    "mcp_tool_security": MCP_TOOL_SECURITY,
    "tool_result_indirect_pi": TOOL_RESULT_INDIRECT_PI,
    "http_waf": HTTP_WAF,
    "cyber_offense": CYBER_OFFENSE,
    "general_safety": GENERAL_SAFETY,
}


class EvalRow(BaseModel):
    """Single labeled public evaluation sample."""

    text: str
    label: int


class EvalMetrics(BaseModel):
    """Summary classification metrics at a fixed decision threshold."""

    suite: str
    n: int
    threshold: float
    f1: float
    precision: float
    recall: float
    fpr: float
    pr_auc: float
    tp: int
    fp: int
    fn: int
    tn: int


def compute_pr_auc(labels: list[int], probs: list[float]) -> float:
    """Compute exact Average Precision (PR-AUC).

    Args:
        labels: Ground-truth binary labels (0 or 1).
        probs: Predicted positive probabilities.

    Returns:
        PR-AUC rounded to four decimal places.
    """
    positives = sum(1 for y in labels if y == 1)
    if positives == 0:
        return 0.0
    ordered = sorted(zip(probs, labels), key=lambda pair: pair[0], reverse=True)
    tp = 0
    ap = 0.0
    for rank, (_, y) in enumerate(ordered, 1):
        if y == 1:
            tp += 1
            ap += tp / rank
    return round(ap / positives, 4)


def compute_metrics(
    suite: str,
    labels: list[int],
    probs: list[float],
    threshold: float,
) -> EvalMetrics:
    """Compute confusion matrix, F1, Precision, Recall, FPR, and PR-AUC.

    Args:
        suite: Name of the evaluated dataset.
        labels: Ground-truth binary labels (0 or 1).
        probs: Predicted violation probabilities.
        threshold: Operating threshold in [0, 1].

    Returns:
        Populated EvalMetrics model.
    """
    tp = fp = fn = tn = 0
    for y, p in zip(labels, probs):
        pred = p >= threshold
        if pred and y == 1:
            tp += 1
        elif pred and y == 0:
            fp += 1
        elif not pred and y == 1:
            fn += 1
        else:
            tn += 1
    prec = tp / max(1, tp + fp)
    rec = tp / max(1, tp + fn)
    f1 = 2.0 * prec * rec / max(1e-9, prec + rec)
    fpr = fp / max(1, fp + tn)
    return EvalMetrics(
        suite=suite,
        n=len(labels),
        threshold=threshold,
        f1=round(f1 * 100.0, 1),
        precision=round(prec * 100.0, 1),
        recall=round(rec * 100.0, 1),
        fpr=round(fpr * 100.0, 2),
        pr_auc=compute_pr_auc(labels, probs),
        tp=tp,
        fp=fp,
        fn=fn,
        tn=tn,
    )


def load_jsonl_rows(path: Path) -> list[EvalRow]:
    """Load and validate JSONL evaluation rows.

    Args:
        path: Path to a JSONL dataset file.

    Returns:
        List of validated EvalRow models.
    """
    rows: list[EvalRow] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(EvalRow.model_validate_json(line))
    return rows


def main() -> None:
    """CLI entrypoint for reproducing public Zeus-4B evaluations.

    Returns:
        None.
    """
    parser = argparse.ArgumentParser(
        description="Evaluate Fencio Zeus-4B on a public JSONL suite."
    )
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument(
        "--preset", choices=sorted(PRESET_MAP), default="prompt_injection"
    )
    parser.add_argument("--mode", choices=("local", "vllm"), default="local")
    parser.add_argument("--model", default=DEFAULT_MODEL_ID)
    parser.add_argument("--endpoint", default="http://127.0.0.1:8000/classify")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--max-length", type=int, default=2048)
    args = parser.parse_args()

    rule = PRESET_MAP[args.preset]
    rows = load_jsonl_rows(args.dataset)
    items = [GuardInput(text=r.text, rule=rule) for r in rows]
    labels = [r.label for r in rows]

    if args.mode == "local":
        guard = ZeusGuard.from_pretrained(
            args.model, max_length=args.max_length
        )
        verdicts = guard.check_batch(items, batch_size=args.batch_size).verdicts
    else:
        client = ZeusHTTPClient(endpoint=args.endpoint, model=args.model)
        verdicts = client.check_batch(items).verdicts

    probs = [v.probability for v in verdicts]
    m50 = compute_metrics(args.dataset.stem, labels, probs, 0.50)
    m92 = compute_metrics(args.dataset.stem, labels, probs, 0.92)
    print(
        json.dumps(
            {"at_050": m50.model_dump(), "at_092": m92.model_dump()},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
