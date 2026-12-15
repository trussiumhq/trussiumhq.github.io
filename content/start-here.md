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

## 2. Run the runtime locally

PyPI installation is not available yet. Install from the source repository with
Python 3.12+ and `uv`:

```bash
git clone https://github.com/trussiumhq/trussium.git
cd trussium
uv sync
uv run trussium serve
```

The API listens on `http://127.0.0.1:9000`. Check readiness:

```bash
curl http://127.0.0.1:9000/health/ready
```

See [runtime installation and CLI details](runtime/CLI.md) for supported
Python versions, configuration, and container alternatives.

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
can connect to the local runtime at port `9000`. Filesystem, shell, and browser
tools are optional: configure the separate [MCP Sandbox](https://github.com/trussiumhq/trussium-mcp-sandbox)
and review its security boundaries before enabling tools.

## What is available

See the [project status and component map](project-status.md) for current,
experimental, and planned components. The [download page](https://trussiumhq.com/download)
and [GitHub releases](https://github.com/trussiumhq/trussium-agent-harness/releases)
show installer assets by release; check each release for platform signing and
verification status.
