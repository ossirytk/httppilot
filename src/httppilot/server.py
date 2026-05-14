"""HTTP client MCP server."""

from __future__ import annotations

import json
from contextlib import suppress
from typing import Any

import httpx
from fastmcp import FastMCP

mcp: FastMCP = FastMCP(
    name="httppilot",
    instructions=(
        "httppilot is an HTTP client MCP server for making web requests from AI assistants. "
        "Use `http_get` to fetch a URL and get the response body, status code, and headers. "
        "Use `http_post` to send a POST request with a JSON body or form data. "
        "Use `http_request` for any HTTP method (PUT, PATCH, DELETE, HEAD, etc.) with full control "
        "over headers, body, and query parameters. "
        "All tools follow redirects, cap response bodies at 1 MB, and return structured JSON. "
        "For reading local files use toolpilot. For git operations use gitpilot."
    ),
)

_MAX_RESPONSE_BYTES = 1024 * 1024  # 1 MB
_DEFAULT_TIMEOUT = 30.0
_DEFAULT_HEADERS = {"User-Agent": "httppilot/0.1.0"}


def _truncate(text: str, limit: int = _MAX_RESPONSE_BYTES) -> tuple[str, bool]:
    encoded = text.encode("utf-8", errors="replace")
    if len(encoded) <= limit:
        return text, False
    return encoded[:limit].decode("utf-8", errors="replace"), True


def _build_result(response: httpx.Response) -> dict[str, Any]:
    body, truncated = _truncate(response.text)
    result: dict[str, Any] = {
        "status_code": response.status_code,
        "url": str(response.url),
        "headers": dict(response.headers),
        "body": body,
        "truncated": truncated,
    }
    # Try to parse body as JSON for convenience
    content_type = response.headers.get("content-type", "")
    if "json" in content_type:
        with suppress(Exception):
            result["json"] = response.json()
    return result


@mcp.tool()
def http_get(
    url: str,
    headers: dict[str, str] | None = None,
    params: dict[str, str] | None = None,
    timeout: float = _DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Send an HTTP GET request.

    Args:
        url: The URL to request.
        headers: Optional additional request headers.
        params: Optional query parameters to append to the URL.
        timeout: Request timeout in seconds (default 30).

    Returns:
        A dict with ``status_code``, ``url``, ``headers``, ``body``, ``truncated``,
        and optionally ``json`` if the response content-type is JSON.
    """
    merged_headers = {**_DEFAULT_HEADERS, **(headers or {})}
    try:
        with httpx.Client(follow_redirects=True, timeout=timeout) as client:
            response = client.get(url, headers=merged_headers, params=params)
        return _build_result(response)
    except httpx.TimeoutException:
        return {"error": {"code": "Timeout", "message": f"Request timed out after {timeout}s", "url": url}}
    except httpx.RequestError as exc:
        return {"error": {"code": "RequestError", "message": str(exc), "url": url}}


@mcp.tool()
def http_post(
    url: str,
    json_body: dict[str, Any] | None = None,
    form_data: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = _DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Send an HTTP POST request with a JSON body or form data.

    Provide exactly one of ``json_body`` or ``form_data``.

    Args:
        url: The URL to request.
        json_body: Dict to send as a JSON body (sets Content-Type: application/json).
        form_data: Dict to send as URL-encoded form data.
        headers: Optional additional request headers.
        timeout: Request timeout in seconds (default 30).

    Returns:
        A dict with ``status_code``, ``url``, ``headers``, ``body``, ``truncated``,
        and optionally ``json`` if the response content-type is JSON.
    """
    if json_body is not None and form_data is not None:
        return {"error": {"code": "InvalidArgument", "message": "Provide only one of json_body or form_data"}}

    merged_headers = {**_DEFAULT_HEADERS, **(headers or {})}
    try:
        with httpx.Client(follow_redirects=True, timeout=timeout) as client:
            if form_data is not None:
                response = client.post(url, headers=merged_headers, data=form_data)
            else:
                response = client.post(url, headers=merged_headers, json=json_body)
        return _build_result(response)
    except httpx.TimeoutException:
        return {"error": {"code": "Timeout", "message": f"Request timed out after {timeout}s", "url": url}}
    except httpx.RequestError as exc:
        return {"error": {"code": "RequestError", "message": str(exc), "url": url}}


@mcp.tool()
def http_request(  # noqa: PLR0913
    method: str,
    url: str,
    headers: dict[str, str] | None = None,
    params: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
    body: str | None = None,
    timeout: float = _DEFAULT_TIMEOUT,
) -> dict[str, Any]:
    """Send an HTTP request with any method and full control over headers and body.

    Args:
        method: HTTP method (GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS, etc.).
        url: The URL to request.
        headers: Optional request headers.
        params: Optional query parameters.
        json_body: Dict to send as a JSON body.
        body: Raw string body (use when json_body is not appropriate).
        timeout: Request timeout in seconds (default 30).

    Returns:
        A dict with ``status_code``, ``url``, ``headers``, ``body``, ``truncated``,
        and optionally ``json`` if the response content-type is JSON.
    """
    if json_body is not None and body is not None:
        return {"error": {"code": "InvalidArgument", "message": "Provide only one of json_body or body"}}

    merged_headers = {**_DEFAULT_HEADERS, **(headers or {})}
    content: bytes | None = None
    if body is not None:
        content = body.encode("utf-8")
    elif json_body is not None:
        content = json.dumps(json_body).encode("utf-8")
        merged_headers.setdefault("Content-Type", "application/json")

    try:
        with httpx.Client(follow_redirects=True, timeout=timeout) as client:
            response = client.request(
                method.upper(),
                url,
                headers=merged_headers,
                params=params,
                content=content,
            )
        return _build_result(response)
    except httpx.TimeoutException:
        return {"error": {"code": "Timeout", "message": f"Request timed out after {timeout}s", "url": url}}
    except httpx.RequestError as exc:
        return {"error": {"code": "RequestError", "message": str(exc), "url": url}}


def run() -> None:
    """Run the MCP server."""
    mcp.run()
