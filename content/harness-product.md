# Trussium Agent Harness

![Trussium logo](assets/trussium-logo.svg){ width="96" }

Trussium Agent Harness is a local-first workspace for conversations and agent
runs. It connects the user interface to the Trussium runtime and optional
services such as a local model provider or MCP sandbox.

## What it does

- Organizes work into projects, sessions, and persistent conversation history.
- Discovers available models and lets users select provider, model, vision, and
  reasoning options supported by that model.
- Shows run progress, steps, usage reported by the runtime, approvals, and
  errors alongside each conversation.
- Supports text and image attachments, Markdown responses, and highlighted
  code output.
- Connects to local, cloud, or Kubernetes Trussium runtime targets, and supports
  opt-in Cloud Runtime registration and cross-device session sync.
- Connects to a separate MCP sandbox (defaulting to the Rust
  `trussium-mcp-sandbox-rs` service) for approved filesystem, command, browser,
  and desktop tools, or provisions ephemeral Kubernetes [Cloud Sandboxes](cloud-sandboxes.md).
- Includes run-scoped file checkpoints with reversible undo, first-run setup
  verification (`/api/setup/verify`), and reusable workflows with `sha256`
  skill pinning and explicit trust/revoke controls.
- Offers a browser UI and a Tauri desktop shell. Native desktop installers
  bundle the Python Harness backend and the local Rust MCP Sandbox worker;
  model services such as Ollama remain separate.

## Architecture

The harness owns the user workspace, session persistence, and agent interaction
loop. The Trussium runtime handles model requests and runtime policy. Tool
execution is delegated to the configured MCP sandbox, and local inference can
be provided by Ollama. These components can run on one machine or across a
managed deployment, depending on the configured target.

The harness web service listens on port `8787` by default. The local runtime
defaults to port `9000`, the MCP sandbox to `8080`, and Ollama to `11434`.
Provider credentials and target URLs are configured in the harness Settings.

## Run it

Follow the [harness README](https://github.com/trussiumhq/trussium-agent-harness#readme)
for development setup, and the [self-hosted deployment guide](https://github.com/trussiumhq/trussium-agent-harness/blob/main/docs/SELF_HOSTED_DEPLOYMENT.md)
for deployment guidance.

The MCP Sandbox is a separate Rust service installed on each computer that
should run tools. For current release assets, local-network discovery, explicit
pairing, trusted-TLS requirements, service management, and its intended macOS
11.0-and-later support range for Intel and Apple Silicon, see the [Sandbox
fleet setup guide](https://github.com/trussiumhq/trussium-mcp-sandbox/blob/main/docs/FLEET_SETUP.md).

Download source and hosted UI bundles from the
[latest stable release](https://github.com/trussiumhq/trussium-agent-harness/releases/latest).
Native installer availability and trust status vary by platform and release.
Checksums and GitHub provenance help verify integrity and build origin, but do
not mean an installer has platform code signing. macOS signing/notarization is
not configured yet; the Windows MSI is published with an `-unsigned.msi`
filename until SignPath is configured. Unsigned desktop previews are available
separately for testing.

## Related Trussium components

- [Trussium runtime](https://github.com/trussiumhq/trussium)
- [MCP sandbox](https://github.com/trussiumhq/trussium-mcp-sandbox)
- [Trussium Cloud](https://trussiumhq.com)
