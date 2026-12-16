---
title: Fleet Control & Self-Hosted Observability
description: Run a GPU/CPU hub workstation to control remote workstations securely with Prometheus, Grafana, and Tempo observability.
---

# Fleet Control & Self-Hosted Observability

Trussium supports a **Hub-and-Spoke** architecture where your primary GPU/CPU workstation acts as the central control terminal (`trussium` + `trussium-agent-harness`) and controls remote workstations running `trussium-mcp-sandbox`. Remote devices **do not** need the agent harness, UI, or LLM keys installed.

```mermaid
flowchart LR
  subgraph HUB["Hub Workstation (GPU / CPU)"]
    UI["trussium-agent-harness (UI + /api/nodes)"]
    RT["trussium (LLM + FleetRegistry)"]
    OBS["Prometheus + Tempo + Grafana"]
    UI --> RT
    UI -. "/metrics & OTLP" .-> OBS
    RT -. "/metrics & OTLP" .-> OBS
  end

  subgraph N1["Remote Device 1 (Linux / GPU)"]
    S1["trussium-mcp-sandbox (:8080)"]
  end

  subgraph N2["Remote Device 2 (macOS / Laptop)"]
    S2["trussium-mcp-sandbox (:8080)"]
  end

  RT -- "MCP + SANDBOX_NODE_TOKEN (LAN / Tailscale)" --> S1
  RT -- "MCP + SANDBOX_NODE_TOKEN (LAN / Tailscale)" --> S2
  S1 -. "/metrics" .-> OBS
  S2 -. "/metrics" .-> OBS
```

## 1. Remote Workstation Setup

On each remote workstation, start `trussium-mcp-sandbox` with node identity, tags, policy, and a per-node bearer token:

```bash
SANDBOX_NODE_ID=gpu-worker-1 \
SANDBOX_NODE_TAGS=gpu,linux \
SANDBOX_NODE_POLICY=ask-first \
SANDBOX_NODE_TOKEN=your-node-token \
trussium-mcp-sandbox
```

- `GET /node/info` exposes `node_id`, OS/arch, CPU/load/disk/GPU telemetry, tags, and execution policy.
- `GET /metrics` exposes Prometheus metrics for the node.

Register the node on your hub via `POST /api/nodes`:

```json
{
  "node_id": "gpu-worker-1",
  "mcp_url": "http://100.x.y.z:8080/v1/mcp",
  "tags": ["gpu", "linux"],
  "policy": "ask-first"
}
```

## 2. Securing the Remote Fleet

1. **Zero open inbound ports**: Connect workstations over **Tailscale / WireGuard** or an outbound mTLS tunnel.
2. **Per-node credentials**: Use unique `SANDBOX_NODE_TOKEN` values per workstation for instant revocation.
3. **Least privilege**: Run `trussium-mcp-sandbox` as a non-root user with a scoped `WORKSPACE_ROOT` and `ask-first` approval policy.
4. **Credential isolation**: Keep LLM and cloud API keys on the hub only.

## 3. Self-Hosted Observability (Prometheus + Tempo + Grafana)

Start the observability stack from `trussium-agent-harness`:

```bash
docker compose -f docker-compose.observability.yml up -d
```

- **Prometheus** (`:9090`): Scrapes `/metrics` from `trussium-agent-harness` (`:8787`) and `trussium-mcp-sandbox` (`:8080`).
- **Tempo** (`:3200`, OTLP `:4317` / `:4318`): Collects end-to-end traces from UI → `trussium` → LLM → remote `node_id` tool calls.
- **Grafana** (`:3000`): Unified dashboards for fleet CPU/GPU/RAM health, LLM latency, and trace inspection.
