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

## Deploying Harness with Trussium Operator (`spec.harness`)

When running on Kubernetes, the Trussium Operator can deploy and wire `trussium-agent-harness` alongside the runtime from a single `TrussiumRuntime` manifest:

```yaml
apiVersion: runtime.trussium.io/v1alpha1
kind: TrussiumRuntime
metadata:
  name: trussium-dev
  namespace: trussium-system
spec:
  image:
    repository: ghcr.io/trussiumhq/trussium
    tag: v1.41.0
  provider:
    name: ollama
    endpoint: http://ollama.trussium-system.svc.cluster.local:11434
    model: qwen2.5-coder:7b
  mcpSandbox:
    enabled: true
  harness:
    enabled: true
    codingModel: qwen2.5-coder:7b
    visionModel: qwen2.5-vl:7b
    persistence:
      enabled: true
      existingClaim: ""
      storageClassName: ""
      size: 5Gi
    fleet:
      enabled: true
      autoRegisterMCPSandbox: true
      approvalSecretRef:
        name: harness-fleet-approval
        key: secret
```

When `spec.harness.enabled` is `true`, the operator reconciles a hardened Deployment (`<name>-harness`), a `ClusterIP` Service, and a `NetworkPolicy` (enabled by default; disable with `spec.harness.networkPolicy.enabled: false`):

- **Auto-wired environment variables:**
  - `TRUSSIUM_URL`: internal cluster URL for the managed `TrussiumRuntime` Service.
  - `TRUSSIUM_HARNESS_DB`: `/var/lib/trussium-harness/harness.db` for local SQLite state.
  - `TRUSSIUM_HARNESS_FLEET_FILE`: `/var/lib/trussium-harness/fleet_nodes.json` when `spec.harness.fleet.enabled: true`.
  - `MCP_SANDBOX_URL` and `MCP_SANDBOX_TOKEN`: injected automatically when `spec.mcpSandbox.enabled: true` (referencing the sandbox Secret).
  - `SANDBOX_FLEET_APPROVAL_SECRET`: injected from `spec.harness.fleet.approvalSecretRef` when configured.
  - `TRUSSIUM_CODING_MODEL` and `TRUSSIUM_VISION_MODEL`: set when `spec.harness.codingModel` or `spec.harness.visionModel` are specified.
- **Persistent storage (`spec.harness.persistence`):** when `enabled: true`, the operator mounts a `PersistentVolumeClaim` at `/var/lib/trussium-harness` (reusing `existingClaim` if set, or creating one with `storageClassName` and `size`) and switches the Deployment strategy to `Recreate` so SQLite state is not accessed by overlapping pods during rollouts.
- **Fleet auto-registration (`spec.harness.fleet`):** when `enabled: true` and `autoRegisterMCPSandbox: true` (with `spec.mcpSandbox.enabled: true`), the operator writes `fleet_nodes.json` with an auto-registered `mcp_url` pointing to `http://<name>-mcp-sandbox.<ns>.svc.cluster.local:<port>/v1/mcp` and injects `SANDBOX_FLEET_APPROVAL_SECRET` from `approvalSecretRef`.
- **Service and probes:** exposes a `ClusterIP` Service on port `8787` (configurable via `spec.harness.port`) with HTTP liveness and readiness probes on `/health/live`.
- **NetworkPolicy isolation:** restricts ingress to port `8787` and limits egress to the managed runtime Service, the managed MCP Sandbox Service (when enabled), and cluster DNS (TCP/UDP port `53`).
- **Pod security hardening:** runs as non-root with `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, all Linux capabilities dropped, and `/var/lib/trussium-harness` (backed by a PVC when `persistence.enabled: true`, otherwise `emptyDir`) plus an `emptyDir` mounted at `/tmp`.
- **Status reporting:** the operator populates `status.harnessUrl` with the internal Service URL and `status.harnessReady` once at least one harness replica is ready.

### Multi-Worker Fleet (`TrussiumSandbox` with `spec.harnessRef`)

To attach additional isolated worker sandboxes to a master `TrussiumRuntime` Harness, create `TrussiumSandbox` resources pointing to it with `spec.harnessRef.name`:

```yaml
apiVersion: runtime.trussium.io/v1alpha1
kind: TrussiumSandbox
metadata:
  name: worker-alpha
  namespace: trussium-system
spec:
  projectId: proj-alpha
  enforceNetworkPolicy: true
  harnessRef:
    name: trussium-dev
  tokenSecretRef:
    name: worker-alpha-token
    key: token
  approvalSecretRef:
    name: harness-fleet-approval
    key: secret
```

When reconciled with `spec.harnessRef`, the operator:

- **Enforces `NetworkPolicy` isolation:** restricts ingress on port `8080` to the referenced Harness pods (`app.kubernetes.io/instance: <harnessRef.name>`) when `enforceNetworkPolicy: true`.
- **Injects worker secrets:** mounts `MCP_SANDBOX_TOKEN` from `tokenSecretRef` and `SANDBOX_FLEET_APPROVAL_SECRET` from `approvalSecretRef` into the sandbox container.
- **Registers via `/api/nodes` on reconcile:** registers the worker endpoint (`http://<name>.<namespace>.svc.cluster.local:8080/v1/mcp`) with the target Harness `/api/nodes` endpoint during reconciliation.
- **Deregisters via finalizer on deletion:** attaches a finalizer so deleting the `TrussiumSandbox` CR automatically deregisters the worker node from the Harness before finalizing removal.

## Install and develop

- [Harness README and local setup](https://github.com/trussiumhq/trussium-agent-harness#readme)
- [Self-hosted deployment guide](https://github.com/trussiumhq/trussium-agent-harness/blob/main/docs/SELF_HOSTED_DEPLOYMENT.md)
- [Downloads](https://trussiumhq.com/download)
- [Releases and platform availability](https://github.com/trussiumhq/trussium-agent-harness/releases)

## Fleet computers on a local network

The Harness can discover MCP Sandbox computers advertised with mDNS/DNS-SD on
the same local network. Discovery only lists untrusted hints; connect to each
computer explicitly and authenticate it before selecting it for a run. mDNS
does not cross routers or VLANs, and Wi-Fi client isolation or multicast
filtering can prevent discovery. Manual endpoint entry remains available.

- [Harness Fleet setup and troubleshooting](https://github.com/trussiumhq/trussium-agent-harness/blob/main/docs/FLEET_AND_OBSERVABILITY.md)
- [MCP Sandbox Fleet setup, listener and firewall requirements](https://github.com/trussiumhq/trussium-mcp-sandbox/blob/main/docs/FLEET_SETUP.md)

Native installers and their verification state vary by release and platform.
Checksums and GitHub build provenance establish artifact integrity and build
origin; they are not equivalent to operating-system code signing. Check the
specific release notes and the [release signing guide](https://github.com/trussiumhq/trussium-agent-harness/blob/main/docs/RELEASE_SIGNING.md)
for current signing and notarization status. Unsigned previews are published
separately for testing.
