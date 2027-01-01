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
is available as a Python package for Python 3.11 or newer:

```bash
python -m pip install --upgrade trussium-agent-harness
trussium setup
```

The guided setup installs and starts the local MCP Sandbox worker, configures
its local connection automatically, and opens the Harness at
`http://127.0.0.1:8787`. The local worker is restricted to this computer.

### Enable tool execution

Chat and model-only workflows do not require the MCP Sandbox. To run tools on
another computer, install the [Trussium MCP Sandbox](https://github.com/trussiumhq/trussium-mcp-sandbox)
there using its platform package or release archive. Check the
[Sandbox releases](https://github.com/trussiumhq/trussium-mcp-sandbox/releases)
for platform artifacts and use the included `FLEET_SETUP.md`; artifact
availability is specific to each release.

The Sandbox can advertise itself on the local network. Discovery does not
authenticate a computer or grant it access. In Harness **Settings → Fleet**,
select a discovered computer and explicitly pair it using the short-lived code
shown by the Sandbox's local `pair-code` command. Configure a certificate
trusted by the Harness first using `manage-worker.sh set-tls CERT KEY` (or
`manage-worker.ps1 set-tls CERT KEY` on Windows), which enables HTTPS and
restarts the worker. Pairing requires HTTPS with a system-trusted certificate
whose SAN matches the discovered endpoint hostname. The installers can use a
certificate and key you already have, but do not provision a trusted
certificate. Pairing fails closed over HTTP. If you cannot provide trusted TLS,
manual credential entry is available for a trusted private network; HTTP traffic
is unencrypted. Keep the service off the public internet.

mDNS discovery works only on the same multicast-enabled local link and may be
blocked by Wi-Fi isolation, firewalls, or multicast filtering. Manual endpoint
entry remains available when discovery cannot reach a worker. For install,
service-management, firewall, and macOS compatibility details, see the
[Sandbox fleet setup guide](https://github.com/trussiumhq/trussium-mcp-sandbox/blob/main/docs/FLEET_SETUP.md).

## What is available

See the [project status and component map](project-status.md) for current,
experimental, and planned components. The [download page](https://trussiumhq.com/download)
and [GitHub releases](https://github.com/trussiumhq/trussium-agent-harness/releases)
show installer assets by release; check each release for platform signing and
verification status.
