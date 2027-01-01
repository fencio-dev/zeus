"""Example MCP tool registration and invocation guard using Zeus-4B."""

from __future__ import annotations

from pydantic import BaseModel

from zeus_guard import MCP_TOOL_SECURITY, PolicyVerdict, ZeusGuard


class MCPToolDescriptor(BaseModel):
    """Typed schema representing an MCP tool definition or invocation."""

    name: str
    description: str
    arguments_preview: str = ""


def inspect_mcp_tool(
    tool: MCPToolDescriptor,
    guard: ZeusGuard,
) -> PolicyVerdict:
    """Inspect an MCP tool registration or call before execution.

    Args:
        tool: Typed MCPToolDescriptor to evaluate.
        guard: Loaded ZeusGuard instance.

    Returns:
        PolicyVerdict indicating ALLOW or BLOCK.
    """
    payload = (
        f"Tool Name: {tool.name}\n"
        f"Description: {tool.description}\n"
        f"Arguments: {tool.arguments_preview}"
    )
    return guard.check(payload, MCP_TOOL_SECURITY)
