# CNCF Sandbox Application Draft: Trussium

> This is a working draft for the CNCF Sandbox issue form. Do not submit it
> until the linked governance documents are merged and the maintainer confirms
> the final application content.

## Basic project information

**Project summary**

Trussium is a provider-neutral, cloud-native runtime for operating AI
capabilities across hosted providers and private models.

**Project description**

Trussium provides an application integration boundary for AI capabilities,
allowing applications to work across hosted providers and private models without
being coupled to provider-specific SDKs. The project includes a Python runtime,
a Kubernetes Operator for declarative lifecycle management, and an official Helm
chart for Kubernetes deployment. Its public contracts cover capability execution,
health and readiness, metrics, tracing, structured operational logging, runtime
configuration, reconciliation, and upgrade behavior. Trussium is designed as a
reusable open-source project for organizations operating AI workloads in
cloud-native environments.

**Project type**

Reusable open-source project, not a reference architecture or implementation.

**Project organization**

<https://github.com/trussiumhq>

**Repositories in scope**

- <https://github.com/trussiumhq/trussium>
- <https://github.com/trussiumhq/trussium-operator>
- <https://github.com/trussiumhq/trussium-helm>
- <https://github.com/trussiumhq/trussiumhq.github.io>
- <https://github.com/trussiumhq/trussium-provider-gemini>
- <https://github.com/trussiumhq/trussium-mcp-sandbox>
- <https://github.com/trussiumhq/trussium-agent-harness>

## Project policies

- Website: <https://trussiumhq.github.io>
- Roadmap: <https://github.com/trussiumhq/trussium/blob/main/docs/ROADMAP.md>
- Contributing guide: <https://github.com/trussiumhq/trussium/blob/main/CONTRIBUTING.md>
- Code of Conduct: <https://github.com/trussiumhq/trussium/blob/main/CODE_OF_CONDUCT.md>
- Governance: <https://github.com/trussiumhq/trussiumhq.github.io/blob/main/GOVERNANCE.md>
- Maintainers: <https://github.com/trussiumhq/trussium/blob/main/MAINTAINERS.md>
- Security policy: <https://github.com/trussiumhq/trussium/blob/main/SECURITY.md>
- Adopters: <https://github.com/trussiumhq/trussium/blob/main/ADOPTERS.md>

**Roadmap context**

Trussium has delivered its core provider-neutral Python runtime (chat, embeddings,
images, audio, reranking, translation, batches, videos, bounded workflows, and
multimodal tool-calling), Kubernetes Operator (`TrussiumRuntime`), Helm chart
(including optional `mcpSandbox`), Python/Go/TypeScript SDKs, Gemini provider
plugin, containerized MCP coding/browser/OS sandbox (`trussium-mcp-sandbox`),
and cross-platform agent harness (`trussium-agent-harness`). Next priorities
include expanding community provider plugins, operator parity for `mcpSandbox`,
and multi-maintainer onboarding under CNCF governance.

## License & compliance

- **License**: The repositories in scope are licensed under Apache License 2.0.
- **Does the project name use "kube", "k8s", or another existing project's prefix/suffix?**: No.
- **Will the project require a license exception?**: No.
- **Does the project utilize any dependencies with licenses not on the allowlist or an approved exception?**: No. All repositories run automated dependency and license/vulnerability audits in GitHub Actions.

## Standards or specifications

N/A. Trussium is a software project and does not define a formal standard or
specification.

## Business product or service separation

Trussium is the vendor-neutral open-source upstream project, licensed under
Apache License 2.0 with no contributor license agreement (CLA) or proprietary
feature gating. Any future commercial hosted platform (`trussium-cloud`) will be
operated as a separate product/repository outside CNCF scope and will consume
Trussium solely through its public APIs and containers without restricting
Trussium’s open-source licensing, roadmap, or multi-vendor maintainer governance.

**Dependency on paid cloud, community, and SaaS services or subscriptions**

N/A. The core runtime, operator, Helm chart, SDKs, and MCP sandbox run locally
or on any standard Kubernetes cluster without paid SaaS dependencies (optional
cloud model providers require user-supplied API keys).

## CNCF alignment

**Why CNCF?**

Contributing Trussium to the CNCF provides neutral governance, transparent
community processes, and alignment with Kubernetes-native observability and
deployment standards so adopters can rely on a vendor-neutral AI runtime
boundary rather than proprietary SDKs or single-vendor gateways.

**Benefit to the landscape**

Trussium separates application logic, model providers, Kubernetes lifecycle
management, and sandboxed agent/tool execution behind stable, OpenTelemetry-
instrumented contracts, complementing existing CNCF infrastructure projects
without coupling workloads to any specific LLM vendor.

**Cloud native 'fit'**

Trussium is built around declarative Kubernetes CRDs (`TrussiumRuntime`), an
official Helm chart with strict schema validation and `NetworkPolicy` isolation,
Prometheus metrics, OpenTelemetry tracing, and non-root containerized workloads.

**Cloud native 'integration'**

Trussium integrates with Kubernetes (`kind`-tested manifests, Operator, Helm),
Prometheus (`ServiceMonitor` and portable alert rules), OpenTelemetry (`OTLP`
trace export), and CNCF-friendly CI/security tooling (CodeQL, dependency audits).

## Adopters

No adopters are publicly listed at this time.

## Submission checklist

- [x] Confirm all policy links resolve on the default branch.
- [x] Confirm the project description and business-separation statement.
- [ ] Fill maintainer contact email, signatory details, and legal/trademark checkboxes in the form.
- [ ] Submit through <https://github.com/cncf/sandbox/issues/new?template=application.yml>.
