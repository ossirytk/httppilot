---
name: httppilot
description: HTTP client MCP server for making web requests and calling APIs. Use this skill when the user wants to fetch a URL, call a REST API, send POST/PUT/DELETE requests, or retrieve web content. Invoke for prompts like "fetch this URL", "call the GitHub API", "POST this data to the endpoint", or "what does this API return?".
---

## Overview

httppilot makes HTTP requests on behalf of AI assistants. All tools return structured JSON — status code, headers, body, and an auto-parsed `json` field when the response is JSON. Response bodies are capped at 1 MB.

## Available Tools

| Tool | When to use |
|------|-------------|
| `httppilot-http_get` | Fetch a URL. Required: `url`. Optional: `headers`, `params`, `timeout`. |
| `httppilot-http_post` | POST to an endpoint. Required: `url`. Optional: `json_body` or `form_data` (not both), `headers`, `timeout`. |
| `httppilot-http_request` | Any HTTP method (PUT, PATCH, DELETE, HEAD, etc.). Required: `method`, `url`. Optional: `headers`, `params`, `json_body`, `body`, `timeout`. |

## Guidance

- **GET first**: use `http_get` for read operations; only reach for `http_request` when you need a non-GET/POST method.
- **JSON APIs**: the `json` field in the response is pre-parsed — use it directly rather than parsing `body`.
- **Large responses**: check `truncated: true` before relying on `body` completeness.
- **Errors**: structured errors (`{"error": {"code": ..., "message": ...}}`) are returned on timeout or connection failure — no exceptions raised.
- **Local files**: use toolpilot, not httppilot.
- **Git operations**: use gitpilot, not httppilot.
