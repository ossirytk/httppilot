# httppilot

HTTP client MCP server for AI assistants — make web requests, call APIs, and fetch content without leaving Copilot.

---

## Tools

| Tool | Description |
|------|-------------|
| `http_get` | Send an HTTP GET request; returns status code, headers, and body |
| `http_post` | Send an HTTP POST request with a JSON body or form data |
| `http_request` | Send any HTTP method (PUT, PATCH, DELETE, HEAD, etc.) with full control over headers and body |

All tools:
- Follow redirects automatically
- Cap response bodies at 1 MB (with `truncated: true` flag when exceeded)
- Return structured JSON including an auto-parsed `json` field when the response is JSON
- Return structured errors on timeout or connection failure (no exceptions)

---

## Installation

**Requires:** Python 3.12+, [uv](https://docs.astral.sh/uv/)

### Option A — Install as a uv tool (recommended)

```sh
uv tool install git+https://github.com/ossirytk/httppilot
```

Verify:

```sh
httppilot --help
```

To update later:

```sh
uv tool upgrade httppilot
```

### Option B — Clone and run from source

```sh
git clone https://github.com/ossirytk/httppilot
cd httppilot
uv sync
```

---

## Configuration

### GitHub Copilot CLI

Add to `~/.copilot/mcp-config.json`:

**Option A (installed tool):**

```json
{
  "mcpServers": {
    "httppilot": {
      "type": "stdio",
      "command": "httppilot"
    }
  }
}
```

**Option B (local clone):**

```json
{
  "mcpServers": {
    "httppilot": {
      "type": "stdio",
      "command": "uv",
      "args": ["run", "--directory", "/path/to/httppilot", "httppilot"]
    }
  }
}
```

### VS Code Copilot

Add to your user-level MCP config file:
- **Linux:** `~/.config/Code/User/mcp.json`
- **macOS:** `~/Library/Application Support/Code/User/mcp.json`
- **Windows:** `%APPDATA%\Code\User\mcp.json`

**Option A:**

```json
{
  "servers": {
    "httppilot": {
      "type": "stdio",
      "command": "httppilot"
    }
  }
}
```

**Option B:**

```json
{
  "servers": {
    "httppilot": {
      "type": "stdio",
      "command": "uv",
      "args": ["run", "--directory", "/path/to/httppilot", "httppilot"]
    }
  }
}
```

---

## Development

```sh
# Install dependencies
uv sync

# Run the server
uv run httppilot

# Lint
uv run ruff check .

# Format
uv run ruff format .

# Run tests
uv run pytest
```
