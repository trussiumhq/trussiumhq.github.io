# Project map and status

Trussium is a collection of related projects. The components below have
different roles and maturity; installing one does not automatically install
or operate the others.

| Component | What it does | Current status | Canonical source |
| --- | --- | --- | --- |
| Trussium Runtime | Provider-neutral API and capability execution for hosted and self-hosted providers | Open-source project in active development; breaking changes may occur before a stable 1.0 release | [Runtime repository](https://github.com/trussiumhq/trussium) |
| Agent Harness | Local-first UI and service for projects, sessions, provider settings, and agent runs | Available for local use; native installer availability and trust state vary by release | [Harness repository](https://github.com/trussiumhq/trussium-agent-harness) · [Releases](https://github.com/trussiumhq/trussium-agent-harness/releases) |
| MCP Sandbox | Optional Rust worker service (`trussium-mcp-sandbox-rs`) for controlled filesystem, command, browser, and desktop tools | Separate self-hosted component; requires explicit configuration and security controls | [Overview](sandbox/index.md) · [Sandbox repository](https://github.com/trussiumhq/trussium-mcp-sandbox) |
| Helm chart | Installs and configures the Runtime workload on Kubernetes | Available; chart and runtime versions have a documented compatibility matrix | [Helm repository](https://github.com/trussiumhq/trussium-helm) · [Compatibility](helm/COMPATIBILITY.md) |
| Kubernetes Operator | Reconciles TrussiumRuntime resources and reports deployment status | Available as a separate Kubernetes component; consult its compatibility docs | [Operator repository](https://github.com/trussiumhq/trussium-operator) · [Compatibility](operator/COMPATIBILITY.md) |
| `trussiumctl` | Inspects and manages Kubernetes and Helm deployments with guarded operations | Available as a separate CLI; release assets and registry publication are documented in its repository | [CLI repository](https://github.com/trussiumhq/trussiumctl) |
| Trussium Cloud | Account, workspace, hosted runtime, and managed services | In development; the public pricing page currently offers Free only. Paid plans and managed inference are not launched | [Website](https://trussiumhq.com) · [Pricing](https://trussiumhq.com/pricing) |
| Knowledge Agent | Reference application for grounded Markdown search and documentation workflows | Open-source reference application; not a hosted multi-user service | [Repository](https://github.com/trussiumhq/trussium-knowledge-agent) |

## Deployment choices

- **Local development:** run the Runtime on your machine and connect the
  Harness or an application. Ollama is optional and runs separately.
- **Self-hosted Kubernetes:** deploy the Runtime with Helm. The Operator is an
  optional, separate controller for declarative reconciliation. `trussiumctl`
  assists with inspection and guarded cluster operations.
- **Hosted services:** Trussium Cloud capabilities are still being developed.
  Do not assume that a roadmap item, backend quota, or prototype screen is an
  available customer feature.

## Release trust and compatibility

Installer files, platform availability, checksums, attestations, and signing
status can differ by release. Use the [download page](https://trussiumhq.com/download)
and the selected [GitHub release](https://github.com/trussiumhq/trussium-agent-harness/releases)
as the source of truth. Checksums and provenance are not platform code
signatures. For Kubernetes compatibility, use the canonical
[Operator matrix](operator/COMPATIBILITY.md) and
[Helm matrix](helm/COMPATIBILITY.md), not version examples copied into older
guides.
