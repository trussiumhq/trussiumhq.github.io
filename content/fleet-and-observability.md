---
title: Fleet Control & Self-Hosted Observability
description: Discover and explicitly connect Trussium MCP Sandbox computers on a private LAN, with documented transport and observability limits.
---

# Fleet control and self-hosted observability

The Trussium Agent Harness is the fleet hub: it owns node registration,
selection, approval, and dispatch. Trussium Runtime continues to route model
requests. Each remote computer runs Trussium MCP Sandbox. Remote nodes do not
need the Harness UI or model-provider keys.

```mermaid
flowchart LR
  subgraph HUB["Hub computer"]
    H["Agent Harness\nFleet registry and dispatch"]
    R["Trussium Runtime\nModel routing"]
    H --> R
  end
  subgraph LAN["Private local network"]
    S1["MCP Sandbox\nComputer A"]
    S2["MCP Sandbox\nComputer B"]
    D["mDNS / DNS-SD\nservice discovery"]
  end
  H -->|"authenticated MCP after explicit connect"| S1
  H -->|"authenticated MCP after explicit connect"| S2
  D -. "untrusted discovery hints" .-> H
```

## Local network discovery

LAN discovery is opt-in and uses mDNS/DNS-SD service type
`_trussium-mcp._tcp.local.`. It does not scan IP ranges and needs no Trussium
Cloud account, DNS server, or internet gateway when the devices share a Wi-Fi
link. The Sandbox advertises its node ID, friendly hostname, service endpoint,
transport scheme, protocol version, and supported computer-use capabilities.
It does not advertise bearer tokens, approval secrets, workspace paths, or
other credentials.

Discovery only supplies untrusted hints. The Harness does not auto-connect a
node, grant permissions, select it for a run, or switch to it when the selected
node goes offline. Choose a discovered node, enter its per-node bearer token and
matching fleet approval secret, and connect explicitly. The Harness checks the
authenticated Sandbox identity before saving the node. The selected node stays
bound to the run; offline or unauthenticated nodes fail closed.

mDNS is link-local and normally does not cross routers or VLANs. Access-point
client isolation, multicast filtering, host firewalls, or OS local-network
permissions can prevent discovery. On the same private Wi-Fi, permit UDP 5353
for mDNS and inbound TCP on the Sandbox listener port (default 8080), scoped to
the trusted/private network. On macOS allow the process responsible for running
the Sandbox in the Local Network privacy prompt/settings; on Windows allow the
listener and UDP 5353 on the Private profile; on Linux allow the same ports in
the host firewall. Exact firewall controls vary by OS and distribution.

If discovery is blocked, use **Settings → Fleet → Add a computer** to enter a
reachable endpoint manually. For nodes on different subnets, use a private VPN
or tailnet and a manually configured address or hostname; do not expose the
Sandbox listener to the public internet. Discovery and remote control across
routers/VLANs are not provided by mDNS.

### Transport and trust

The Harness authenticates node health checks and MCP requests with per-node
credentials. Use a distinct long random bearer token and approval secret for
each Sandbox node, scope `WORKSPACE_ROOT`, and allow only the tools that node
needs. Discovery records are not authentication or authorization.

Plain HTTP on a Wi-Fi LAN does not encrypt credentials or tool traffic. Use it
only on a trusted private network. The Python Sandbox can serve HTTPS when
configured with `SANDBOX_TLS_CERTFILE` and `SANDBOX_TLS_KEYFILE`; the Harness
must trust the certificate authority and the certificate must cover the unique
DNS-SD endpoint hostname. The Rust Sandbox preview currently serves HTTP only;
use a trusted TLS reverse proxy or the Python service when encrypted node
traffic is required. Do not treat a private IP, `.local` hostname, or mDNS
record as proof of identity.

For complete setup commands, OS firewall steps, discovery troubleshooting, and
the two-device acceptance checklist, see the canonical [Harness Fleet and
observability guide](https://docs.trussiumhq.com/harness/FLEET_AND_OBSERVABILITY/)
and [MCP Sandbox README](https://github.com/trussiumhq/trussium-mcp-sandbox#optional-lan-discovery).

## Self-hosted observability

The Harness repository includes an optional local Prometheus, Tempo, and Grafana
Compose stack. Start it from a Harness checkout:

```bash
cp .env.example .env
# Replace the placeholder in .env with a long random Grafana password.
chmod 600 .env
docker compose -f docker-compose.observability.yml up -d
```

The compose ports bind to loopback. Prometheus is available at
`http://localhost:9090`, Grafana at `http://localhost:3000`, and Tempo's query
endpoint at `http://localhost:3200` (OTLP listeners: 4317 and 4318). Check
`observability/prometheus.yml` to confirm scrape targets are reachable from the
Prometheus container. The current Harness does not export traces to Tempo, so
Tempo remains empty until an instrumented service sends OTLP data. Do not
interpret the presence of the stack as end-to-end tracing support. Keep the
observability interfaces private unless separately secured.
