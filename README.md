# Trussium

<p align="center">
  <img src="content/assets/trussium-logo.svg" alt="Trussium logo" width="144">
</p>

The Trussium public documentation portal and project materials:

- <https://docs.trussiumhq.com> (canonical)
- <https://trussiumhq.github.io> (GitHub Pages address)

This repository contains the public Trussium site, product documentation,
deployment guides, architecture references, and CNCF project material.

## Included documentation

- Trussium Agent Harness
- Trussium MCP Sandbox
- Trussium Runtime
- Kubernetes Operator
- Helm charts
- Trussium CLI
- Knowledge Agent
- Provider and workflow documentation
- Self-hosted deployment
- CNCF Sandbox application material
- Contributing, governance, security, and code of conduct

Runtime, Kubernetes Operator, Helm, CLI, Agent Harness, and MCP Sandbox
documentation are assembled from their canonical repositories during the
documentation build. Agent Harness documentation includes setup, fleet,
terminal UI, desktop release trust, and package publishing guides; MCP Sandbox
documentation includes fleet and Kubernetes setup, runtime integration, and
Rust migration notes.

## Build locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/prepare_docs.py \
  --runtime ../trussium \
  --operator ../trussium-operator \
  --helm ../trussium-helm \
  --cli ../trussiumctl \
  --harness ../trussium-agent-harness \
  --sandbox ../trussium-mcp-sandbox
mkdocs serve
```

The local site is available at <http://127.0.0.1:8000>.

## Deployment

The `main` branch is deployed automatically through GitHub Pages using
`.github/workflows/deploy-docs.yml`.

The deployment assembles upstream documentation, builds the MkDocs site,
preserves the custom-domain `CNAME` file, and publishes the result.

Production documentation (canonical):

- <https://docs.trussiumhq.com>
- <https://trussiumhq.github.io> (mirror)

## Repository structure

- `content/` — website and documentation content
- `docs/` — deployment and operational documentation
- `scripts/` — documentation assembly scripts
- `cncf/` — CNCF Sandbox application material
- `.github/workflows/` — build and deployment workflows
- `mkdocs.yml` — site configuration

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for documentation and website changes.

Project policies:

- [Security](SECURITY.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Governance](GOVERNANCE.md)
- [Maintainers](MAINTAINERS.md)
