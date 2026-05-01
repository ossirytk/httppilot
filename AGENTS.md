# httppilot — Agent Notes

## Purpose

httppilot is an HTTP client MCP server. It lets AI assistants make web requests and call APIs without shell access.

## Tools

- `http_get` — GET requests; params, custom headers, configurable timeout
- `http_post` — POST with JSON body or form data
- `http_request` — any HTTP method with full control

## Key constraints

- Response bodies capped at 1 MB; `truncated: true` when exceeded
- Follows redirects automatically
- JSON responses are auto-parsed into a `json` field alongside the raw `body`
- Errors (timeout, connection failure) are returned as structured `{"error": {...}}` — never raised as exceptions

## Implementation

- Single-file FastMCP server: `src/httppilot/server.py`
- HTTP client: `httpx` (sync client, no async needed for stdio MCP)
- Tests use `respx` for mock HTTP responses

## Boundaries

- For local file reading: use toolpilot
- For git operations: use gitpilot
- httppilot does not support streaming responses or websockets
