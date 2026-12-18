---
title: Cloud-Hosted Sandboxes & Per-Project Environments
description: Bind projects and sessions to isolated Fleet nodes or Cloud-hosted Kubernetes sandboxes.
---

# Cloud-Hosted Sandboxes & Per-Project Environments

Trussium lets you bind each project or session to an isolated execution environment — either a remote workstation in your **Fleet** or an ephemeral **Cloud Sandbox** provisioned on Kubernetes.

## 1. Environment Binding in the Agent Harness

In **Settings → Fleet**, you can:
- Register remote workstations (`trussium-mcp-sandbox` nodes) on your LAN or Tailscale.
- Provision **Cloud Sandboxes** attached to a Git repository and branch via `POST /api/sandboxes`, inspect their status via `GET /api/sandboxes`, and terminate them via `DELETE /api/sandboxes/{sandbox_id}`.

## 2. Cloud Control Plane & Kubernetes Isolation

When running multi-tenant **Trussium Cloud**:
- **`trussium-cloud-api`** provisions and tracks per-tenant sandboxes (`POST /v1/sandboxes`), enforces plan quotas, and mints short-lived scoped tokens.
- **`trussium-operator`** schedules isolated `trussium-mcp-sandbox` pods with `NetworkPolicy` isolation, repo/branch init-container cloning into `WORKSPACE_ROOT`, and automatic `idleTimeoutSeconds` cleanup.
