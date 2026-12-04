# Coding and Computer-Use Agent Harness Architecture

Trussium is a **Cloud-Native AI Runtime & Local-First Agent Harness** ecosystem: `trussium` provides the cloud-native runtime, `trussium-agent-harness` provides the local-first desktop/web harness, and `trussium-cloud` provides the managed control plane.

Trussium's [Agent Runtime contract](runtime/AGENT_RUNTIME.md) intentionally provides a **bounded, policy-gated execution plane** (`POST /v1/tools/executions`, `POST /v1/workflows/executions`, `RemoteMCPTool`, and `ToolPolicyAdapter`). It does not embed an autonomous replanning loop, agent memory, or unrestricted shell/host access.

To run a **coding and computer-control agent** powered by both cloud and local models, compose two decoupled layers on top of the Trussium runtime:

1. **Trussium Runtime (Model & Policy Plane)**: Handles cloud + local model routing, retries/failover, rate limits, `ToolPolicyAdapter` authorization/approvals, and structured audit logging on port `9000`.
2. **Agent Harness + Sandboxed MCP Server**:
   * The **harness** ([`trussium-agent-harness`](https://github.com/trussiumhq/trussium-agent-harness), built with [`trussium-python`](https://github.com/trussiumhq/trussium-python)) owns the outer plan → act → observe loop, session history, per-step cloud/local model routing, goal-mode tool scoping (`CODING_TOOLS` vs. browser/desktop tools), and approval prompts (`--target local|kubernetes`).
   * The **containerized MCP server** ([`trussium-mcp-sandbox`](https://github.com/trussiumhq/trussium-mcp-sandbox)) exposes typed coding (`read_file`, `write_file`, `edit_file`, `search_files`, `run_command`), Playwright browser (`browser_navigate`, `browser_click`, `browser_click_at`, `browser_type`, `browser_type_text`, `browser_press_key`, `browser_scroll`, `browser_back`, `browser_forward`, `browser_screenshot`, plus live CDP screencast `WS /v1/browser/stream`), and native desktop tools over `POST /v1/mcp`, wired into Trussium via `RemoteMCPTool`.

## Local Machine vs. Kubernetes Topology

| Layer | Local Machine (Linux / macOS / Windows) | Cloud (Kubernetes) |
| --- | --- | --- |
| **Trussium Runtime** | `trussium serve` or `docker run -p 9000:9000` | `trussium-helm` / `trussium-operator` (`ClusterIP` on port `9000`), managed with `trussiumctl` |
| **Models** | Local Ollama / vLLM + cloud API keys via env vars | In-cluster vLLM/Ollama pods + cloud API keys in Kubernetes Secrets (`trussium-provider`) |
| **Agent Harness** | Local process pointed at `TRUSSIUM_URL=http://127.0.0.1:9000` | Kubernetes Deployment pointed at `http://trussium.trussium-system.svc.cluster.local:9000` |
| **Coding & Computer-Use Sandbox** | Local Docker container (`Playwright`) or host-native `trussium-mcp-sandbox` (`DESKTOP_BACKEND=macos\|linux-x11\|linux-wayland\|windows`) | Isolated Kubernetes Pod (`Playwright` or `DESKTOP_BACKEND=linux-xvfb`) with `NetworkPolicy` and resource limits |

## Desktop App, Web UI & Internal Browser

`trussium-agent-harness` ships both a local Web UI (`trussium-agent ui`) and a cross-platform **Tauri v2 Native Desktop App** (`desktop/`) with a **full-screen 3-pane layout** (`100vw` × `100vh`, `1px` hairline dividers, collapsible left sidebar for `+ New Conversation` / `workspace` / `projects` / `settings`, center chat-like conversation with compact `<details>`/`<summary>` dropdowns and inline composer, and collapsible right **Internal Browser** pane):

* **Conversation Sessions & Multi-Subagent Delegation**: Persist multi-turn conversation history in SQLite (`GET/POST /api/sessions`, `GET /api/sessions/{id}/messages`) and delegate concurrent subtasks via `delegate_subagent(role, goal, model?)` with live `subagent_started` / `subagent_completed` SSE events and per-subagent model cards in the Workspace UI.
* **Projects & Settings Persistence**: SQLite-backed project folder linking (using the native OS directory picker in the Tauri desktop app) and runtime configuration (`TRUSSIUM_URL`, `MCP_SANDBOX_URL`, `coding_model`, `vision_model`, `fallback_model`, `DESKTOP_BACKEND`, `SCREENSHOT_MAX_DIM`, `approval_mode`).
* **Auto Model Switching & UI Dropdowns**: Select `auto` or a specific discovered model directly from the **Workspace** composer, **Projects**, or **Settings** dropdowns. When set to `auto`, the harness selects role-appropriate models (`coding` vs. `vision`/`browser`) and automatically switches to `fallback_model` (emitting a `model_switched` SSE event) on provider errors, timeouts, or repeated invalid tool-call output.
* **Native Installers**: Tagged releases (`v*`) build and publish universal macOS (`.dmg` for both Intel `x86_64` and Apple Silicon `arm64`), Windows (`.msi`/`.exe`), and Linux (`.AppImage`/`.deb`) installers plus dot-normalized `SHA256SUMS-*.txt` checksums via `.github/workflows/release-desktop.yml`.
* **Interactive Internal Browser & Human Takeover**:
  * Navigate (`POST /api/browser/navigate`), click anywhere on the viewport (`POST /api/browser/click` → `browser_click_at`), type or send keys (`POST /api/browser/type` → `browser_type_text` / `browser_press_key`), scroll, and step **Back / Forward** in the same Playwright session used by the agent.
  * **Live CDP Screencast**: Toggle **Live: On/Off** to stream real-time JPEG frames from `trussium-mcp-sandbox` (`WS /v1/browser/stream` relayed through `WS /api/browser/stream`), with automatic screenshot fallback.
  * **Take Control / Resume Agent**: Pause an active run (`POST /api/runs/{run_id}/pause`), interact manually in the Internal Browser (e.g., login or 2FA), and resume (`POST /api/runs/{run_id}/resume`) with session cookies intact.

## Native OS Desktop UI Drivers

`trussium-mcp-sandbox` also exposes a unified `DesktopSession` protocol (`desktop_screenshot`, `desktop_click`, `desktop_type`, `desktop_hotkey`, `desktop_scroll`, `app_list_windows`, `app_focus`) so `trussium-agent-harness` stays OS-agnostic while controlling native apps:

* **macOS (Host)**: `screencapture` + `cliclick` + `osascript` / Accessibility (requires Screen Recording and Accessibility permissions).
* **Linux (Host or Cloud Pod)**: `scrot`/`xdotool`/`wmctrl` (X11), `grim`/`ydotool`/`wtype` (Wayland), or headless `linux-xvfb` inside Kubernetes Pods.
* **Windows (Host)**: PowerShell + Win32 `SendInput` / .NET UI Automation.

## Safety Boundaries

* **Explicit allow-lists & schemas**: Register every tool with strict Pydantic input validation; never expose raw host shell or filesystem access from the runtime process.
* **Human-in-the-loop approvals**: Use `ToolPolicyAdapter` (`approval_required`) to gate side-effecting actions such as file writes, shell commands, or form submissions.
* **Cross-platform consistency**: Running the coding and browser tools inside a Linux container (Docker locally, Pods in Kubernetes) keeps tool behavior identical across Linux, macOS, Windows, and cloud clusters.
