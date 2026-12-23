# Self-Hosted Deployment Guide

This guide covers deploying **Trussium Agent Harness** and its companion services on your own server or VM.

## Architecture & Ports

| Service | Default Port | Purpose |
| --- | --- | --- |
| `trussium-agent-harness` | `8787` | FastAPI backend, SQLite store, and React Web UI |
| `trussium-mcp-sandbox` | `8080` | Rust worker for approved workspace, browser, and desktop MCP tools |
| `ollama` | `11434` | Local LLM & vision model runtime (optional if using cloud providers only) |

## Prerequisites

- **Python**: 3.11+ (with `uv` or `venv`)
- **Node.js**: 20+ (only needed if rebuilding `ui/` from source)
- **Ollama** (optional, for local models such as `qwen2.5-coder:7b` and `qwen3-vl:2b`)

## 1. Install & Build

```bash
git clone https://github.com/trussiumhq/trussium-agent-harness.git
cd trussium-agent-harness
uv venv .venv
source .venv/bin/activate
uv pip install -e .

# Optional: rebuild the static UI bundle
cd ui && npm ci && npm run build && cd ..
```

## 2. Install the MCP Sandbox worker

The supported worker is the Rust release from the
[Sandbox releases page](https://github.com/trussiumhq/trussium-mcp-sandbox/releases).
Choose the asset for the worker's operating system and architecture and verify
its published SHA-256 checksum. The worker is a separate service on each
computer; installing the Harness does not install it.

- **Linux:** install the `.deb` package, then run
  `sudo trussium-mcp-sandbox-install`. It creates a per-user service, generates
  unique credentials, and starts the worker.
- **Windows:** install the MSI, then run
  `& "$env:ProgramFiles\Trussium\McpSandbox\install-worker.ps1"` in
  PowerShell. The guided setup creates a per-user scheduled task.
- **macOS:** install the matching Intel or Apple Silicon `.pkg`. It creates
  and starts a LaunchAgent for the logged-in user. The current package is not
  signed or notarized by Apple, so macOS may warn or block installation.

The installer creates a unique node ID and credentials in a protected local
configuration file. Do not paste those credentials into a command line or
commit the file. Before using one-time pairing, configure a certificate that
the Harness trusts and whose subject alternative name matches the worker's
endpoint hostname. Pairing fails closed over HTTP. If trusted HTTPS is not
configured, HTTP traffic is unencrypted; use it only on a trusted private LAN
and use the documented manual registration flow. For listener, firewall,
discovery, pairing, and update details, follow the
[Sandbox fleet setup guide](https://github.com/trussiumhq/trussium-mcp-sandbox/blob/main/docs/FLEET_SETUP.md).

## 3. Start Local Models (Optional)

```bash
ollama serve
ollama pull qwen2.5-coder:7b
ollama pull qwen3-vl:2b
```

## 4. Start Trussium Agent Harness

```bash
cd /path/to/trussium-agent-harness
TRUSSIUM_HARNESS_DB=/var/lib/trussium/harness.db \
  .venv/bin/python -m trussium_agent_harness.cli ui --host 127.0.0.1 --port 8787
```

- Chat history, projects, and settings are stored in SQLite at `$TRUSSIUM_HARNESS_DB` (defaults to `~/.trussium/harness.db`).
- Back up this file or mount `/var/lib/trussium` on a persistent volume.

## 5. Configure Providers & Keys

You can configure provider credentials either via environment variables or in the UI under **Settings → Providers**:

- **Cloudflare Workers AI** (image generation & STT): `CF_ACCOUNT_ID`, `CF_API_TOKEN`
- **Google Gemini**: `GEMINI_API_KEY`
- **OpenAI / Anthropic**: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`

## 6. Reverse Proxy & TLS

Bind `trussium-agent-harness` to `127.0.0.1:8787` and terminate TLS in front of it with Caddy, Nginx, or a Cloudflare Tunnel. Example Caddyfile:

```caddyfile
agents.example.com {
    reverse_proxy 127.0.0.1:8787
}
```
