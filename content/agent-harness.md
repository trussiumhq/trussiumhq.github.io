# Agent Harness architecture

Trussium Agent Harness is the local-first workspace for configuring models and
providers, organizing projects and sessions, and reviewing agent runs. It is a
separate application from the Trussium Runtime. The harness coordinates the
user experience and session state; the runtime handles model requests and
runtime policy.

## Components

| Component | Responsibility | Status |
| --- | --- | --- |
| Agent Harness | Web UI, local service, projects, sessions, run status, and approval prompts | Available for local use |
| Trussium Runtime | Provider-neutral model and capability APIs | Open source; see the [runtime docs](runtime/index.md) |
| MCP Sandbox | Optional filesystem, command, and browser tools | Separate service; tools require explicit configuration and approval policy |
| Ollama | Optional local model service | User-operated; not bundled with the harness |
| Trussium Cloud | Account and hosted control-plane features | Under development; availability is limited and features may be experimental |

The harness service listens on port `8787` by default, the runtime on `9000`,
the MCP Sandbox on `8080`, and Ollama on `11434`. These services may run on
different machines if their network and authentication settings permit it.
The desktop shell connects to a harness service; it does not bundle the Python
backend, runtime, sandbox, or model services.

## Data and provider configuration

The harness stores local projects, sessions, and settings in SQLite. Provider
credentials and service addresses are configured in the harness or its runtime
configuration. Local Ollama requires a separately running Ollama service.
Cloud providers require credentials supplied by the user or an appropriately
configured runtime. Do not commit provider keys to a repository.

## Safety boundaries

Tool execution is optional and separate from model inference. The runtime and
MCP Sandbox must be configured explicitly; filesystem, shell, browser, and
desktop actions should use the intended workspace boundary and approval
settings. Do not expose a local service to the public internet without adding
appropriate authentication, TLS, and network controls.

## Tool-enabled setup

Start the separate MCP Sandbox before using filesystem, shell, browser, or
other MCP tools:

```bash
mkdir -p workspace
MCP_SANDBOX_TOKEN=dev-sandbox-token docker compose up --build
```

Configure the Harness MCP endpoint as
`http://127.0.0.1:8080/v1/mcp` and use the same token. Chat and model-only
workflows can run without the Sandbox; tool calls require it to be running and
approved.

## Install and develop

- [Harness README and local setup](https://github.com/trussiumhq/trussium-agent-harness#readme)
- [Self-hosted deployment guide](https://github.com/trussiumhq/trussium-agent-harness/blob/main/docs/SELF_HOSTED_DEPLOYMENT.md)
- [Downloads](https://trussiumhq.com/download)
- [Releases and platform availability](https://github.com/trussiumhq/trussium-agent-harness/releases)

Native installers and their verification state vary by release and platform.
Checksums and GitHub build provenance establish artifact integrity and build
origin; they are not equivalent to operating-system code signing. Check the
specific release notes and the [release signing guide](https://github.com/trussiumhq/trussium-agent-harness/blob/main/docs/RELEASE_SIGNING.md)
for current signing and notarization status. Unsigned previews are published
separately for testing.
