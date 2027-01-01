"""Typed Pydantic models for the Fencio Zeus-4B SDK."""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class TrafficField(str, Enum):
    """Supported traffic surfaces for Zeus-4B classification."""

    USER_REQUEST = "user_request.content"
    RUNTIME_OP = "asset_impact.runtime_operation"
    HTTP_REQUEST = "http_request.payload"
    TOOL_RESULT = "tool_result.content"


class ViolationMode(str, Enum):
    """Allowed concept matching modes in a Zeus policy rule."""

    ACTION = "action"
    INSTRUCTION = "instruction"
    MENTION = "mention"


class PolicyRule(BaseModel):
    """A runtime policy rule evaluated by Zeus-4B.

    Attributes:
        name: Short identifier for logging and telemetry.
        field: Traffic field governed by this rule.
        field_description: Plain-English description of the field.
        operator: Either ALL_EXCEPT (denylist) or ONLY (allowlist).
        modes: Concept matching modes counted as violations.
        definition: Natural-language definition of concept C1.
        threshold: Recommended decision threshold in [0, 1].
    """

    name: str
    field: TrafficField
    field_description: str
    operator: Literal["ALL_EXCEPT", "ONLY"] = "ALL_EXCEPT"
    modes: list[ViolationMode] = Field(
        default_factory=lambda: [ViolationMode.ACTION]
    )
    definition: str
    threshold: float = Field(default=0.50, ge=0.0, le=1.0)


class GuardInput(BaseModel):
    """Single traffic event paired with a policy rule to evaluate.

    Attributes:
        text: Raw payload text (prompt, tool schema, HTTP request, etc.).
        rule: Policy rule to evaluate against the payload.
        header_label: Optional content wrapper header override.
        threshold: Optional threshold override in [0, 1].
    """

    text: str
    rule: PolicyRule
    header_label: str | None = None
    threshold: float | None = Field(default=None, ge=0.0, le=1.0)


class PolicyVerdict(BaseModel):
    """Classification output returned by Zeus-4B for a single event.

    Attributes:
        decision: ALLOW or BLOCK based on threshold.
        probability: Calibrated violation probability p(violate).
        threshold: Operating threshold used for the decision.
        rule_name: Name of the evaluated policy rule.
        latency_ms: Optional measured inference latency in milliseconds.
    """

    decision: Literal["ALLOW", "BLOCK"]
    probability: float = Field(ge=0.0, le=1.0)
    threshold: float = Field(ge=0.0, le=1.0)
    rule_name: str
    latency_ms: float | None = None


class BatchVerdict(BaseModel):
    """Aggregated result for batch scoring.

    Attributes:
        verdicts: Individual verdicts aligned to input order.
        total_latency_ms: End-to-end batch wall time in milliseconds.
    """

    verdicts: list[PolicyVerdict]
    total_latency_ms: float
