# Trussium

![Trussium logo](assets/trussium-logo.svg){ width="156" }

## Provider-neutral AI runtime for hosted APIs and self-hosted models

Trussium gives applications one API across hosted model providers and
self-hosted infrastructure, reducing dependence on provider-specific SDKs.
Run locally or deploy the runtime on Kubernetes, and keep provider and
deployment choices flexible as your application evolves.

The runtime is designed for teams that need normalized capability responses,
request correlation, streaming support, health and readiness checks, metrics,
tracing, structured logs, and bounded shutdown behavior.

![Trussium architecture overview](assets/trussium-architecture-overview.png)

*Conceptual architecture: provider logos represent adapter examples; the
runtime does not install or require every provider shown.*

## Deployment and request flows

Choose the deployment model that matches your operating needs:

![Trussium deployment paths](assets/trussium-deployment-paths.svg)

Every integration follows the same provider-neutral request lifecycle:

![Trussium request lifecycle](assets/trussium-request-lifecycle.svg)

## Project components

See the [project map and status](project-status.md) for current availability,
planned features, and how the components fit together. To try the project,
follow the [getting-started path](start-here.md).

### Runtime

The [Trussium runtime](https://github.com/trussiumhq/trussium) provides the
core execution platform, including capability contracts, provider integration,
health endpoints, metrics, tracing, and structured operational logging.

### Kubernetes Operator

The [Trussium Operator](https://github.com/trussiumhq/trussium-operator)
manages `TrussiumRuntime` resources through a Kubernetes-native reconciliation
loop, including runtime configuration, deployment lifecycle, status, events,
and upgrades.

### Helm chart

The [official Helm chart](https://github.com/trussiumhq/trussium-helm)
packages the runtime for configurable Kubernetes installation, upgrade, and
operational deployment.

The chart installs the runtime workload. It does not install the Kubernetes
Operator; the Operator is a separate project for teams that want
`TrussiumRuntime` custom resources and reconciliation.

### Agent Harness

The [Trussium Agent Harness](https://github.com/trussiumhq/trussium-agent-harness)
is a local-first workspace for configuring providers, managing projects and
sessions, and reviewing agent runs. It connects to a separately running
Trussium Runtime and optional tools; it does not bundle model services.
Download availability and installer verification status are release-specific.

### MCP Sandbox

The [Trussium MCP Sandbox](https://github.com/trussiumhq/trussium-mcp-sandbox)
is the Rust worker service (`trussium-mcp-sandbox-rs`) for approved workspace,
command, browser, and desktop MCP tools. It runs separately on each machine or
in Kubernetes and supports explicit LAN pairing, per-node credentials, and
signed updates. See the [MCP Sandbox overview](sandbox/index.md) and
[fleet setup guide](sandbox/FLEET_SETUP.md).

### Trussium Cloud

The [Trussium Cloud website](https://trussiumhq.com) hosts the product portal
and download page. Cloud capabilities are under development; the public pricing
page currently offers Free only. Paid plans and managed inference are not
launched. See the [project status](project-status.md) before relying on roadmap
items.

### trussiumctl CLI

The [trussiumctl CLI](https://github.com/trussiumhq/trussiumctl) is a
standalone Go binary for read-only inspection and guarded Kubernetes and Helm
operations. It discovers deployed component versions for diagnostics and
upgrade preflights, requires explicit confirmation for mutations, validates
manifests server-side, and verifies completed operations.

### Knowledge Agent reference application

The [Trussium Knowledge Agent](https://github.com/trussiumhq/trussium-knowledge-agent)
is a Python reference application for Markdown knowledge search and
documentation maintenance. It can index explicitly selected local Markdown
repositories and manually refresh bounded snapshots of selected public GitHub
repositories pinned to full commit SHAs. It sends chunks to a configured
Trussium runtime for embeddings and runs bounded semantic search over pgvector.
Public GitHub indexing remains tokenless and explicit. An opt-in private GitHub
App connector is also available for self-hosted deployments: the installer
selects repositories, each access token is scoped to one repository, and
security events plus expiring authorization leases restrict retrieval after
access changes. Private sources require operator-managed credentials and
HTTPS webhook configuration; the feature is not enabled by default. Webhooks
never trigger content indexing, and automatic content synchronization is
unsupported. See the canonical
[private-source operations guide](https://github.com/trussiumhq/trussium-knowledge-agent/blob/main/docs/OPERATIONS.md#opt-in-private-github-snapshots),
[private-access ADR](https://github.com/trussiumhq/trussium-knowledge-agent/blob/main/docs/adr/0007-private-github-app-access-boundary.md),
and [public GitHub refresh guide](https://github.com/trussiumhq/trussium-knowledge-agent/blob/main/docs/OPERATIONS.md#explicit-public-github-refresh).
Its `ask` command sends retrieved
passages to a configured Trussium chat model and returns an answer only when
its citation IDs map to retrieved source paths and headings; missing or invalid
evidence produces an insufficient-evidence response. A browser interface is
available as a local reference UI. The bounded documentation-audit workflow
implementation is now merged across the runtime, Python SDK, and Knowledge
Agent; availability in published component releases may differ. See the public
[agent workflow guide](agent-workflows.md) for composition and release guidance, and the
[repository roadmap](https://github.com/trussiumhq/trussium-knowledge-agent/blob/main/docs/ROADMAP.md)
for current status and the canonical setup instructions. The repository also
includes a small retrieval-evaluation corpus and an `evaluate` CLI command that
reports Hit@k, Recall@k, MRR@k, and expected versus retrieved source citations.
These metrics assess retrieval and citation coverage only; they do not prove
that a generated answer is factually correct. See the
[evaluation guide](https://github.com/trussiumhq/trussium-knowledge-agent/blob/main/docs/EVALUATION.md)
for setup and interpretation. The app also provides a local browser interface
that displays citation-validated answers, source paths and headings, and a
clear insufficient-evidence state. It is a reference UI, not an authenticated
multi-user service; see the
[browser-interface guide](https://github.com/trussiumhq/trussium-knowledge-agent/blob/main/docs/WEB_INTERFACE.md)
for its API, setup, and deployment boundary. Its source lifecycle safeguards
keep deletions and confirmed GitHub access loss from being undone by a restored
PostgreSQL backup: operators must reconcile the separately stored lifecycle
journal before exposing a restored database. The repository records a
successful rehearsal in a disposable local PostgreSQL cluster; it does not
validate a deployment's backup storage, credentials, or access controls. For
details, see the canonical [restore procedure](https://github.com/trussiumhq/trussium-knowledge-agent/blob/main/docs/OPERATIONS.md#database-restore-ordering)
and [lifecycle decision](https://github.com/trussiumhq/trussium-knowledge-agent/blob/main/docs/adr/0006-restore-safe-source-lifecycle.md).
For the app-plus-PostgreSQL Docker Compose path, see the
[Knowledge Agent deployment guide](knowledge-agent.md); it is self-hosted and
does not require private GitHub credentials for local or public-source use.

## Choose a starting point

Use the **Task guides** section in the navigation for a direct path through a
common workflow. The links below provide the same entry points with context:

- **Run locally:** start with the runtime [CLI](runtime/CLI.md) and
  [API usage](runtime/API_USAGE.md) guides.
- **Run privately:** follow [self-hosting](runtime/SELF_HOSTING.md), then
  review [provider configuration](runtime/PROVIDER_DEVELOPMENT.md).
- **Deploy to Kubernetes:** use the [Helm chart](helm/chart.md) for a direct
  runtime deployment, or the [Operator overview](operator/index.md) for
  reconciled custom resources.
- **Operate in production:** review [health and readiness](runtime/HEALTH.md),
  [metrics](runtime/METRICS.md), [tracing](runtime/TRACING.md), and
  [shutdown behavior](runtime/SHUTDOWN.md).

## Current release baseline

The public components are independently versioned. The current baseline is:

- [Trussium runtime v1.43.1](https://github.com/trussiumhq/trussium/releases/tag/v1.43.1)
- [Trussium Helm chart v1.7.0](https://github.com/trussiumhq/trussium-helm/releases/tag/v1.7.0)
- [Trussium Operator v1.14.0](https://github.com/trussiumhq/trussium-operator/releases/tag/v1.14.0)
- [trussiumctl CLI v1.16.0](https://github.com/trussiumhq/trussiumctl/releases/tag/v1.16.0)

The runtime, chart, operator, and CLI remain independently versioned components;
SDKs and provider adapters are optional integrations. The runtime’s bounded MCP
tool-execution surface, including the bounded `ping` handshake, declared tool
input schemas, cursor pagination, lifecycle notifications, and explicit tool
success status, is included in the v1.27 release line and is documented
in the Runtime capabilities section.

See the [Operator compatibility matrix](operator/COMPATIBILITY.md) and
[Helm compatibility matrix](helm/COMPATIBILITY.md) for the exact tested
Operator (`v1.14.0`), Helm chart (`v1.7.0`), and runtime (`v1.43.1`)
combinations, upgrade checks, and current chart defaults. Compatibility
evidence applies only to the exact tested versions recorded in each matrix.

## Project status

The public roadmap and architecture decisions describe the supported contracts
and their maturity. Start with the [runtime roadmap](runtime/ROADMAP.md), then
consult the relevant component's release and compatibility guidance before
upgrading.

## Documentation

Use the navigation to access runtime, operator, Helm, and CLI documentation.
Each section covers public contracts, deployment guidance, operational behavior,
and architecture decisions. Contributions and documentation corrections are
welcome through the [contributing guide](contributing.md).
