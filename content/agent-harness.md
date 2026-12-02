# Coding and Computer-Use Agent Harness Architecture

Trussium's [Agent Runtime contract](runtime/AGENT_RUNTIME.md) intentionally provides a **bounded, policy-gated execution plane** (`POST /v1/tools/executions`, `POST /v1/workflows/executions`, `RemoteMCPTool`, and `ToolPolicyAdapter`). It does not embed an autonomous replanning loop, agent memory, or unrestricted shell/host access.

To run a **coding and computer-control agent** powered by both cloud and local models, compose two decoupled layers on top of the Trussium runtime:

1. **Trussium Runtime (Model & Policy Plane)**: Handles cloud + local model routing, retries/failover, rate limits, `ToolPolicyAdapter` authorization/approvals, and structured audit logging on port `9000`.
2. **Agent Harness + Sandboxed MCP Server**:
   * The **harness** ([`trussium-agent-harness`](https://github.com/trussiumhq/trussium-agent-harness), built with [`trussium-python`](https://github.com/trussiumhq/trussium-python)) owns the outer plan → act → observe loop, session history, per-step cloud/local model routing, and approval prompts (`--target local|kubernetes`).
   * The **containerized MCP server** ([`trussium-mcp-sandbox`](https://github.com/trussiumhq/trussium-mcp-sandbox)) exposes typed coding (`read_file`, `write_file`, `edit_file`, `search_files`, `run_command`) and Playwright browser (`browser_navigate`, `browser_click`, `browser_type`, `browser_scroll`, `browser_screenshot`) tools over `POST /v1/mcp`, wired into Trussium via `RemoteMCPTool`.

## Local Machine vs. Kubernetes Topology

| Layer | Local Machine (Linux / macOS / Windows) | Cloud (Kubernetes) |
| --- | --- | --- |
| **Trussium Runtime** | `trussium serve` or `docker run -p 9000:9000` | `trussium-helm` / `trussium-operator` (`ClusterIP` on port `9000`), managed with `trussiumctl` |
| **Models** | Local Ollama / vLLM + cloud API keys via env vars | In-cluster vLLM/Ollama pods + cloud API keys in Kubernetes Secrets (`trussium-provider`) |
| **Agent Harness** | Local process pointed at `TRUSSIUM_URL=http://127.0.0.1:9000` | Kubernetes Deployment pointed at `http://trussium.trussium-system.svc.cluster.local:9000` |
| **Coding & Computer-Use Sandbox** | Local Docker container (`Playwright`) or host-native `trussium-mcp-sandbox` (`DESKTOP_BACKEND=macos\|linux-x11\|linux-wayland\|windows`) | Isolated Kubernetes Pod (`Playwright` or `DESKTOP_BACKEND=linux-xvfb`) with `NetworkPolicy` and resource limits |

## Native OS Desktop UI Drivers

`trussium-mcp-sandbox` also exposes a unified `DesktopSession` protocol (`desktop_screenshot`, `desktop_click`, `desktop_type`, `desktop_hotkey`, `desktop_scroll`, `app_list_windows`, `app_focus`) so `trussium-agent-harness` stays OS-agnostic while controlling native apps:

* **macOS (Host)**: `screencapture` + `cliclick` + `osascript` / Accessibility (requires Screen Recording and Accessibility permissions).
* **Linux (Host or Cloud Pod)**: `scrot`/`xdotool`/`wmctrl` (X11), `grim`/`ydotool`/`wtype` (Wayland), or headless `linux-xvfb` inside Kubernetes Pods.
* **Windows (Host)**: PowerShell + Win32 `SendInput` / .NET UI Automation.

## Safety Boundaries

* **Explicit allow-lists & schemas**: Register every tool with strict Pydantic input validation; never expose raw host shell or filesystem access from the runtime process.
* **Human-in-the-loop approvals**: Use `ToolPolicyAdapter` (`approval_required`) to gate side-effecting actions such as file writes, shell commands, or form submissions.
* **Cross-platform consistency**: Running the coding and browser tools inside a Linux container (Docker locally, Pods in Kubernetes) keeps tool behavior identical across Linux, macOS, Windows, and cloud clusters.
