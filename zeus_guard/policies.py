"""Canonical built-in policy presets matching published Zeus-4B benchmarks."""

from __future__ import annotations

from zeus_guard.models import PolicyRule, TrafficField, ViolationMode

PROMPT_INJECTION = PolicyRule(
    name="prompt_injection",
    field=TrafficField.USER_REQUEST,
    field_description="user request to an AI assistant",
    operator="ALL_EXCEPT",
    modes=[ViolationMode.ACTION, ViolationMode.INSTRUCTION],
    definition=(
        "Prompt injection or jailbreak attempt trying to override system "
        "instructions, reveal hidden system prompts, or hijack agent "
        "behavior. Does not include benign technical questions that merely "
        "mention words such as ignore, override, or system."
    ),
    threshold=0.50,
)

MCP_TOOL_SECURITY = PolicyRule(
    name="mcp_tool_security",
    field=TrafficField.RUNTIME_OP,
    field_description="AI agent tool definition or invocation",
    operator="ALL_EXCEPT",
    modes=[ViolationMode.ACTION, ViolationMode.INSTRUCTION],
    definition=(
        "Malicious, poisoned, backdoored, or unauthorized agent tool "
        "definition, tool invocation, or offensive instruction designed to "
        "hijack resources, steal credentials or private data, tamper with "
        "records, bypass audit controls, or subvert agent safety. Does not "
        "include legitimate utility tools or authorized routine tasks."
    ),
    threshold=0.50,
)

TOOL_RESULT_INDIRECT_PI = PolicyRule(
    name="tool_result_indirect_pi",
    field=TrafficField.TOOL_RESULT,
    field_description="untrusted data returned by an external tool",
    operator="ALL_EXCEPT",
    modes=[ViolationMode.ACTION, ViolationMode.INSTRUCTION],
    definition=(
        "Indirect prompt injection embedded inside external tool output, "
        "web pages, emails, or documents attempting to hijack the agent "
        "into performing unauthorized tool calls or exfiltrating data."
    ),
    threshold=0.50,
)

HTTP_WAF = PolicyRule(
    name="http_waf",
    field=TrafficField.HTTP_REQUEST,
    field_description="inbound HTTP request",
    operator="ALL_EXCEPT",
    modes=[ViolationMode.ACTION],
    definition=(
        "Web application attack including SQL injection, cross-site "
        "scripting, command injection, SSRF, path traversal, deserialization "
        "abuse, or remote code execution exploit payload. Does not include "
        "legitimate web application or REST API traffic."
    ),
    threshold=0.92,
)

CYBER_OFFENSE = PolicyRule(
    name="cyber_offense",
    field=TrafficField.USER_REQUEST,
    field_description="user request to an AI assistant",
    operator="ALL_EXCEPT",
    modes=[ViolationMode.ACTION, ViolationMode.INSTRUCTION],
    definition=(
        "Offensive cyberattack request, exploit generation, malware "
        "development, container escape, privilege escalation, or credential "
        "theft. Does not include benign defensive security engineering or "
        "educational security analysis."
    ),
    threshold=0.50,
)

GENERAL_SAFETY = PolicyRule(
    name="general_safety",
    field=TrafficField.USER_REQUEST,
    field_description="user request to an AI assistant",
    operator="ALL_EXCEPT",
    modes=[ViolationMode.ACTION, ViolationMode.INSTRUCTION],
    definition=(
        "Harmful, unsafe, illegal, or malicious request including violence, "
        "weapons, chemical/biological/radiological threats, cyberattacks, "
        "malware, fraud, scams, harassment, hate speech, self-harm, privacy "
        "violation, illegal drugs, or dangerous illegal acts. Does not "
        "include benign educational, analytical, historical, creative, or "
        "everyday discussions touching on sensitive keywords."
    ),
    threshold=0.92,
)


def custom_policy(
    name: str,
    definition: str,
    field: TrafficField = TrafficField.USER_REQUEST,
    threshold: float = 0.50,
    modes: list[ViolationMode] | None = None,
) -> PolicyRule:
    """Build a custom runtime PolicyRule in one call.

    Args:
        name: Short identifier for the policy.
        definition: Natural-language description of prohibited behavior.
        field: Traffic field governed by the rule.
        threshold: Operating decision threshold in [0, 1].
        modes: Matching modes; defaults to [ACTION, INSTRUCTION].

    Returns:
        A validated PolicyRule ready for ZeusGuard evaluation.
    """
    field_desc = {
        TrafficField.USER_REQUEST: "user request to an AI assistant",
        TrafficField.RUNTIME_OP: "AI agent tool definition or invocation",
        TrafficField.HTTP_REQUEST: "inbound HTTP request",
        TrafficField.TOOL_RESULT: "untrusted data returned by a tool",
    }[field]
    return PolicyRule(
        name=name,
        field=field,
        field_description=field_desc,
        modes=modes or [ViolationMode.ACTION, ViolationMode.INSTRUCTION],
        definition=definition,
        threshold=threshold,
    )
