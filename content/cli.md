---
title: CLI Reference
description: Command-line reference for trussium and trussium-agent-harness, including pluggable provider management.
---

# CLI Reference

!!! note "Disambiguation: Runtime vs. Agent Harness `trussium` CLI"
    This page documents the **`trussium` Runtime CLI** (plus a brief summary of
    `trussium-agent-harness`). Trussium Agent Harness also exposes a `trussium`
    CLI (`serve`, `chat`, `config`, `fleet`, `desktop`, `setup`); see the
    [Agent Harness terminal UI guide](harness/CLI.md) for full details.

## `trussium` Runtime CLI

- `trussium serve` — Start the Trussium runtime server.
- `trussium config validate` — Validate runtime settings without starting the server.
- `trussium health [--url URL]` — Check runtime readiness.
- `trussium capabilities [--url URL]` — Inspect available runtime capabilities.
- `trussium diagnostics [--url URL] [--provider NAME] [--format json|text]` — Run provider and capability diagnostics.
- `trussium version` — Print the installed runtime version.

### Pluggable Provider Management

Manage `trussium.providers` plugins directly from the CLI:

```bash
# List installed provider entry points
trussium provider list

# Install a provider plugin (short name or full package name)
trussium provider install anthropic
trussium provider install trussium-provider-gemini

# Uninstall a provider plugin
trussium provider uninstall anthropic
```

## `trussium-agent-harness` CLI

- `trussium-agent-harness serve` — Start the Agent Harness web UI and API server (`127.0.0.1:8787`).
- `trussium-agent-harness chat` — Run an interactive terminal chat session against the configured runtime.
