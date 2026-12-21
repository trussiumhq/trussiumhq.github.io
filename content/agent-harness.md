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

## Safety boundaries & workflow trust

Tool execution is optional and separate from model inference. The runtime and
MCP Sandbox must be configured explicitly; filesystem, shell, browser, and
desktop actions should use the intended workspace boundary and approval
settings. Do not expose a local service to the public internet without adding
appropriate authentication, TLS, and network controls.

- **Run file checkpoints & undo:** mutating file runs record run-scoped
  checkpoints so changes can be reverted cleanly. If a file was modified
  externally after the run, undo returns `409 checkpoint_conflict` rather than
  clobbering edits; an explicit **Force undo** override is available when you
  intend to overwrite external changes.
- **First-run setup verification:** `POST /api/setup/verify` validates local
  runtime, provider, and MCP Sandbox connectivity during initial setup.
- **Reusable workflows & skill pinning:** reusable workflows pin referenced
  skills by `sha256` digest and enforce explicit **Trust** / **Revoke** state
  so unverified or modified skill definitions cannot execute silently.

## Tool-enabled setup (MCP Sandbox Rust cutover)

Start the separate MCP Sandbox before using filesystem, shell, browser, or
other MCP tools:

```bash
mkdir -p workspace
MCP_SANDBOX_TOKEN=dev-sandbox-token docker compose up --build
```

`Dockerfile`, `compose.yaml`, and `deploy/kubernetes.yaml` now default to the
Rust service (`trussium-mcp-sandbox-rs`), while `Dockerfile.python` is preserved
for the Python + Playwright Chromium image. Measured CI parity benchmarks show
`15.19 ms` startup and `7.93 MiB` RSS for the Rust binary compared to
`1561.67 ms` startup and `65.28 MiB` RSS for the Python service.

Key Rust Sandbox capabilities and flags:

- **Direct HTTPS/TLS:** set both `SANDBOX_TLS_CERTFILE` and
  `SANDBOX_TLS_KEYFILE` (PEM files) to serve HTTPS directly and advertise
  `https` over mDNS.
- **Browser automation (`--features browser`):** uses `chromiumoxide` over CDP
  and exposes authenticated `WS /v1/browser/stream` when Chrome/Chromium is
  available.
- **Desktop automation (`--features desktop`):** exposes `desktop_*` tools
  only when `SANDBOX_ENABLE_DESKTOP=true` is set and permitted by
  `SANDBOX_ALLOWED_TOOLS`.

Configure the Harness MCP endpoint as
`http://127.0.0.1:8080/v1/mcp` and use the same token. Chat and model-only
workflows can run without the Sandbox; tool calls require it to be running and
approved. For Kubernetes-isolated ephemeral sandboxes and GitHub PR handoff,
see [Cloud Sandboxes & Runtime Sync](cloud-sandboxes.md).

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
