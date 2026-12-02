# Coding and Computer-Use Agent Harness Architecture

Trussium's [Agent Runtime contract](runtime/AGENT_RUNTIME.md) intentionally provides a **bounded, policy-gated execution plane** (`POST /v1/tools/executions`, `POST /v1/workflows/executions`, `RemoteMCPTool`, and `ToolPolicyAdapter`). It does not embed an autonomous replanning loop, agent memory, or unrestricted shell/host access.

To run a **coding and computer-control agent** powered by both cloud and local models, compose two decoupled layers on top of the Trussium runtime:

1. **Trussium Runtime (Model & Policy Plane)**: Handles cloud + local model routing, retries/failover, rate limits, `ToolPolicyAdapter` authorization/approvals, and structured audit logging on port `9000`.
2. **Agent Harness + Sandboxed MCP Server**:
   * The **harness** (e.g., built with [`trussium-python`](https://github.com/trussiumhq/trussium-python)) owns the outer plan → act → observe loop, session history, and approval prompts.
   * A **containerized MCP server** exposes typed coding (`read_file`, `edit_file`, `search`, `run_command`) and browser/computer-use (`navigate`, `click`, `type`, `screenshot`) tools over `POST /v1/mcp`, wired into Trussium via `RemoteMCPTool`.

## Local Machine vs. Kubernetes Topology

| Layer | Local Machine (Linux / macOS / Windows) | Cloud (Kubernetes) |
| --- | --- | --- |
| **Trussium Runtime** | `trussium serve` or `docker run -p 9000:9000` | `trussium-helm` / `trussium-operator` (`ClusterIP` on port `9000`), managed with `trussiumctl` |
| **Models** | Local Ollama / vLLM + cloud API keys via env vars | In-cluster vLLM/Ollama pods + cloud API keys in Kubernetes Secrets (`trussium-provider`) |
| **Agent Harness** | Local process pointed at `TRUSSIUM_URL=http://127.0.0.1:9000` | Kubernetes Deployment pointed at `http://trussium.trussium-system.svc.cluster.local:9000` |
| **Coding & Computer-Use Sandbox** | Local Docker container with mounted workspace | Isolated Kubernetes Pod with `NetworkPolicy` and resource limits |

## Safety Boundaries

* **Explicit allow-lists & schemas**: Register every tool with strict Pydantic input validation; never expose raw host shell or filesystem access from the runtime process.
* **Human-in-the-loop approvals**: Use `ToolPolicyAdapter` (`approval_required`) to gate side-effecting actions such as file writes, shell commands, or form submissions.
* **Cross-platform consistency**: Running the coding and browser tools inside a Linux container (Docker locally, Pods in Kubernetes) keeps tool behavior identical across Linux, macOS, Windows, and cloud clusters.
