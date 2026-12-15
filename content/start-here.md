# Start with Trussium

Trussium has a runtime, a local-first agent harness, and optional Kubernetes
and cloud components. This path gets a local model request working first; add
the other services only when your workflow needs them.

## 1. Choose your starting point

- **Use the chat and agent workspace:** install the [Trussium Agent Harness](https://trussiumhq.com/download)
  or follow its [local setup](https://github.com/trussiumhq/trussium-agent-harness#install-the-python-cli).
- **Integrate from an application:** start with the [Runtime CLI guide](runtime/CLI.md)
  or the [HTTP API guide](runtime/API_USAGE.md).
- **Deploy to Kubernetes:** use the [Helm chart guide](helm/chart.md). Add the
  [Operator](operator/index.md) if you want Kubernetes custom resources and
  reconciliation.

## 2. Install and run the runtime

Install the runtime from PyPI with Python 3.12 or newer:

```bash
python -m pip install --upgrade trussium
python -m trussium
```

The API listens on `http://127.0.0.1:9000`. Check readiness:

```bash
curl http://127.0.0.1:9000/health/ready
```

See [runtime installation and CLI details](runtime/CLI.md) for supported
Python versions, configuration, source installation, and container
alternatives.

## 3. Connect one model provider

For a local Ollama model, start Ollama separately and configure the runtime to
use its OpenAI-compatible endpoint. For a hosted provider, provide that
provider's credential through your local environment or secret manager. Never
commit API keys to source control. Follow the [provider setup guide](hybrid-providers.md)
for exact configuration and supported adapters.

## 4. Send a request

Use the [API guide](runtime/API_USAGE.md) or an official SDK to send a chat
completion to the running runtime. The application connects to Trussium's API;
the runtime connects to the configured provider.

## 5. Add the Harness or tools when needed

The Harness provides projects, sessions, provider settings, and run review. It
is available as a Python package for Python 3.12 or newer:

```bash
python -m pip install --upgrade trussium-agent-harness
trussium serve
```

The harness serves its UI at `http://127.0.0.1:8787` and can connect to the
runtime at port `9000`.

### Enable tool execution

Chat and model-only workflows do not require the MCP Sandbox. Agent runs that
use filesystem, shell, browser, or other MCP tools require the separately
installed [Trussium MCP Sandbox](https://github.com/trussiumhq/trussium-mcp-sandbox):

```bash
git clone https://github.com/trussiumhq/trussium-mcp-sandbox.git
cd trussium-mcp-sandbox
mkdir -p workspace
MCP_SANDBOX_TOKEN=dev-sandbox-token docker compose up --build
```

In Harness Settings, set the MCP endpoint to
`http://127.0.0.1:8080/v1/mcp` and configure the same token. The Harness does
not install or start the Sandbox. Review the Sandbox security boundaries and
keep approvals enabled before allowing tool calls.

## What is available

See the [project status and component map](project-status.md) for current,
experimental, and planned components. The [download page](https://trussiumhq.com/download)
and [GitHub releases](https://github.com/trussiumhq/trussium-agent-harness/releases)
show installer assets by release; check each release for platform signing and
verification status.
