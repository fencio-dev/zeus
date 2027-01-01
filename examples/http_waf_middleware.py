"""Example inbound HTTP/WAF payload inspection helper using Zeus-4B."""

from __future__ import annotations

from pydantic import BaseModel, Field

from zeus_guard import HTTP_WAF, PolicyVerdict, ZeusHTTPClient


class InboundHTTPRequest(BaseModel):
    """Typed summary of an inbound HTTP request for Zeus-4B inspection."""

    method: str
    path_and_query: str
    headers: dict[str, str] = Field(default_factory=dict)
    body: str = ""


def serialize_http(request: InboundHTTPRequest) -> str:
    """Format an InboundHTTPRequest into canonical HTTP wire text.

    Args:
        request: Typed inbound HTTP request.

    Returns:
        HTTP/1.1 request string formatted for Zeus-4B HTTP_WAF scoring.
    """
    lines = [f"{request.method.upper()} {request.path_and_query} HTTP/1.1"]
    for key, val in request.headers.items():
        lines.append(f"{key}: {val}")
    if request.body:
        lines.append("")
        lines.append(request.body)
    return "\n".join(lines)


def inspect_http_request(
    request: InboundHTTPRequest,
    client: ZeusHTTPClient,
) -> PolicyVerdict:
    """Inspect an inbound HTTP request against the HTTP_WAF policy (@0.92).

    Args:
        request: Inbound HTTP request model.
        client: ZeusHTTPClient targeting a vLLM classify endpoint.

    Returns:
        PolicyVerdict with ALLOW or BLOCK.
    """
    return client.check(serialize_http(request), HTTP_WAF)
