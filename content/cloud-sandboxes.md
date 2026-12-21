---
title: Cloud-Hosted Sandboxes & Runtime Sync
description: Provision isolated Kubernetes sandboxes with GitHub integration, connect local runtimes to Trussium Cloud, and enable opt-in session sync.
---

# Cloud-Hosted Sandboxes & Runtime Sync

Trussium lets you bind projects and sessions to isolated execution environments — either a remote workstation in your **Fleet** or an ephemeral **Cloud Sandbox** provisioned on Kubernetes — and optionally connect a local Harness/Runtime to Trussium Cloud for remote approvals and cross-device session continuity.

## 1. Cloud Sandboxes & GitHub Connector

In **Settings → Fleet** (or via the Harness API), you can provision **Cloud Sandboxes** attached to a Git repository and branch:

- **Sandbox lifecycle API:** create sandboxes via `POST /api/sandboxes`, inspect status via `GET /api/sandboxes`, and terminate them via `DELETE /api/sandboxes/{sandbox_id}`.
- **Diff drawer & Open PR handoff:** inspect uncommitted sandbox changes in the Harness Diff drawer (`GET /api/sandboxes/{sandbox_id}/diff`) and hand off to a pull request (`POST /api/sandboxes/{sandbox_id}/pr`).
- **GitHub OAuth & App token exchange:** `trussium-cloud-api` supports GitHub OAuth and GitHub App installation token exchange so private repositories can be cloned into ephemeral sandboxes without embedding long-lived personal access tokens in pod specs.

## 2. Cloud Control Plane & Kubernetes Isolation

When running multi-tenant **Trussium Cloud**:

- **`trussium-cloud-api`** provisions and tracks per-tenant sandboxes (`POST /v1/sandboxes`, `GET /v1/sandboxes`, `GET /v1/sandboxes/{id}`, `DELETE /v1/sandboxes/{id}`), enforces plan quotas, mints short-lived scoped tokens, and writes git credentials to a Kubernetes `Secret` referenced by `gitTokenSecretRef`.
- **`trussium-operator`** reconciles `TrussiumSandbox` custom resources into isolated `trussium-mcp-sandbox` Pods and Services with:
  - A `git-clone` init container that clones the target repository and branch into `WORKSPACE_ROOT` using `gitTokenSecretRef`.
  - Per-sandbox `NetworkPolicy` isolation (`enforceNetworkPolicy`) to restrict cross-tenant lateral traffic.
  - Automatic `idleTimeoutSeconds` cleanup.

## 3. Cloud Runtime Connection

Local or self-hosted Harness/Runtime instances can connect to `trussium-cloud-api` via the `/v1/runtimes` registry:

- **Registration & credentials:** `POST /v1/runtimes/register` registers a runtime and issues short-lived HMAC credentials (`GET /v1/runtimes` lists registered runtimes without exposing tokens).
- **Heartbeat & revocation:** connected runtimes send periodic liveness updates to `POST /v1/runtimes/{id}/heartbeat` and can be revoked immediately via `DELETE /v1/runtimes/{id}`.
- **Approval routing:** tool approval requests and runtime events are routed through `POST /v1/runtimes/{id}/approvals` and `/v1/runtimes/{id}/events` with an audit trail at `GET /v1/runtimes/{id}/audit`.

## 4. Opt-In Cross-Device Session Sync

Cross-device session continuity is opt-in via `POST /v1/sessions/sync`:

- Clients synchronize session state with optimistic version checking.
- Concurrent or stale updates fail with HTTP `409` version conflict detection so local or remote edits are never silently overwritten.
