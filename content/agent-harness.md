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
Native desktop installers bundle the Harness service and Rust MCP Sandbox
worker for local use. The Trussium Runtime, Ollama, and hosted model services
remain separate.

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
  so unverified or modified skill definitions cannot execute silently. See the
  [workflows and skills guide](https://github.com/trussiumhq/trussium-agent-harness/blob/main/docs/WORKFLOWS_AND_SKILLS.md).

## Tool-enabled setup (MCP Sandbox)

For a no-command local setup, install the native package from the
[downloads page](https://trussiumhq.com/download) (or run `trussium desktop` to
open that page, or `trussium desktop install` to download, verify, and launch
the latest stable installer). On first launch, it creates
the default workspace, installs and starts the bundled Rust worker, starts the
Harness service, verifies the worker, and saves its generated credential in
Harness settings. No Python install, environment exports, or token copying are
needed. The integrated worker listens on loopback only; it is not advertised
to the LAN. Python CLI users can instead run `trussium setup`.

```bash
python -m pip install --upgrade trussium-agent-harness
trussium setup
```

For another computer, install the worker from the
[Sandbox releases](https://github.com/trussiumhq/trussium-mcp-sandbox/releases)
and follow its included `FLEET_SETUP.md`. The release archive setup scripts
install a per-user service on Linux/macOS and a per-user scheduled task on
Windows. The macOS `.pkg`, when present in a release, installs a LaunchAgent
for the logged-in user. The current macOS package workflow does not sign or
notarize the package, so macOS may warn or block installation; a checksum
confirms download integrity but does not establish publisher trust.
Availability of each installer is release-specific.

For a development-only Docker setup, see the Sandbox repository. Do not use a
placeholder token such as `dev-sandbox-token` for a reachable or shared
service.

### LAN discovery and explicit pairing

On a local network, the Rust Sandbox can advertise an mDNS/DNS-SD record when
it has a stable node ID and bearer token. Discovery is only an unauthenticated
hint: it does not connect a node, grant tools, or select a run target. In
**Settings → Fleet**, choose the discovered node and pair it explicitly. The
Harness verifies the authenticated node identity before saving it. Manual
endpoint entry remains available when discovery is unavailable.

Before pairing, configure a certificate trusted by the Harness using
`manage-worker.sh set-tls CERT KEY` (or `manage-worker.ps1 set-tls CERT KEY` on
Windows), which enables HTTPS and restarts the worker. Then on the Sandbox
computer, run `manage-worker.sh pair-code` from a release archive,
`manage-worker.ps1 pair-code` on Windows, or
`trussium-mcp-sandbox-manage pair-code` after a macOS package install. The
short-lived code expires after five minutes and can be claimed once. Pairing
requires HTTPS with a certificate trusted by the Harness and a subject
alternative name matching the unique DNS-SD endpoint hostname. Installers can
accept paths to an existing certificate and private key; they do not issue or
install trusted certificates. Pairing fails closed over HTTP. There is no
first-contact trust bypass.

Installers generate per-node credentials and store them in a protected
per-user configuration file. Do not copy that file or its credentials into
the Harness. If a trusted certificate is not available, the service can still
be used with the manual credential flow on a trusted private network, but
traffic over HTTP is unencrypted and can expose credentials and tool data to
other devices on that network. Do not expose the Sandbox listener directly to
the public internet.

mDNS works only on the same multicast-enabled local link. It does not require
an internet gateway, but it normally does not cross routers or VLANs. Wi-Fi
client isolation, firewall rules, or multicast filtering can block discovery;
manual endpoint entry is the fallback. A discovered or offline node is never
silently substituted for the selected run target.

For Kubernetes workers, use the stable ClusterIP Service DNS endpoint and
verified HTTPS instead of mDNS. Service DNS is routing, not node identity: the
Harness still validates the worker certificate and authenticates with the
per-node token and approval secret. The worker remains a separate deployment;
the Harness can run in-cluster or outside it only when network routing, DNS,
and the certificate SAN support that path. See the [MCP Sandbox fleet and
Kubernetes setup](sandbox/FLEET_SETUP.md#configure-a-node) for the current
deployment contract and limits.

### Worker update status

The Harness includes an explicit, selected-worker update flow. Use
`trussium fleet update-status NODE_ID` to inspect the worker version, platform
target, update state, and supervised updater availability, then use the Fleet UI
or `trussium fleet update NODE_ID --confirm` to relay the platform-matched
signed manifest and executable from the latest Sandbox GitHub release. The
worker requires verified HTTPS, a saved approval secret, and its supervised
updater; it independently verifies the Ed25519 signature and artifact metadata
before staging. It restarts and checks its node identity and expected version,
with rollback if that health check fails. A worker restart briefly interrupts
that node; no zero-downtime behavior is claimed. A LAN relay lets a worker
receive the bytes through the Harness even when the worker itself has no
internet access. The update flow is implemented, while release-workflow results
and end-to-end installed-package activation/rollback still need validation
before being described as release-verified.

Worker update policies are configurable per node (default **Manual**, or opt in
to **Automatic** or a **Maintenance window** with an IANA timezone and local
start/end times) via `GET /api/nodes/{node_id}/updates/policy` and
`PUT /api/nodes/{node_id}/updates/policy` (merged in Harness #347). Automatic
modes require verified HTTPS (a system-trusted certificate or a configured
`TRUSSIUM_WORKER_CA_BUNDLE`) and reuse the same explicit worker identity, signed
manifest, and worker-side verification checks as manual updates.

The Sandbox defaults to a limited file-tool allowlist. Browser and desktop
control require an appropriate binary build and explicit tool allowlist and
host permissions. See the [Sandbox fleet setup, capabilities, and network
requirements](https://github.com/trussiumhq/trussium-mcp-sandbox/blob/main/docs/FLEET_SETUP.md).
Chat and model-only workflows can run without the Sandbox. For Kubernetes
isolated ephemeral sandboxes and GitHub PR handoff, see
[Cloud Sandboxes & Runtime Sync](cloud-sandboxes.md).

### macOS support status

The compatibility target is the full macOS range beginning at 11.0 and
continuing through every later supported macOS release, including macOS 11,
12, 13, 14, 15, and newer releases. It covers Intel (`x86_64`) and Apple
Silicon (`arm64`) where each OS release supports that architecture. The Sandbox
release workflow builds separate Intel (`x86_64`) and Apple Silicon (`arm64`)
artifacts on macOS 15 runners with a macOS 11.0 minimum deployment target.
Apple Silicon `arm64` `.pkg` installs have a native CI smoke check (Sandbox PR
#96 / `v0.21.1`), and the mDNS advertiser async lifecycle issue is fixed
(`v0.21.2`). CI checks the binary metadata and runs the build/test suite on
macOS 15; it does not execute the installer and service on macOS 11.7.4. Treat
the full 11+ range as the compatibility target, with old-version
package/runtime validation still pending until the packaged service is tested
on an actual macOS 11.7.4 machine. Check each release for the artifacts
actually published.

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
    tag: v1.43.1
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
- **Fleet auto-registration (`spec.harness.fleet`):** when `enabled: true` and `autoRegisterMCPSandbox: true` (with `spec.mcpSandbox.enabled: true`), the operator writes `fleet_nodes.json` with an auto-registered `mcp_url` pointing to the stable Service DNS name. It uses `https://<name>-mcp-sandbox.<ns>.svc.cluster.local:<port>/v1/mcp` when `spec.mcpSandbox.tls` is configured; otherwise it uses HTTP only when `spec.mcpSandbox.allowInsecureHTTP: true` explicitly acknowledges plaintext traffic. The operator injects `SANDBOX_FLEET_APPROVAL_SECRET` from `approvalSecretRef`.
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
- **Registers via `/api/nodes` on reconcile:** registers the worker endpoint (`https://<name>.<namespace>.svc.cluster.local:8080/v1/mcp` when `spec.tls` is configured, or HTTP only with `spec.allowInsecureHTTP: true`) with the target Harness `/api/nodes` endpoint during reconciliation. Configure the Harness to trust the issuing CA for HTTPS by setting `TRUSSIUM_WORKER_CA_BUNDLE` to the PEM CA bundle path.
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
