#!/usr/bin/env python3
"""Assemble the public site from documentation owned by each component."""

from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SITE = ROOT / "site-docs"


def copy_markdown(
    source: Path,
    destination: Path,
    replacements: dict[str, str] | None = None,
    source_url: str | None = None,
) -> None:
    text = source.read_text(encoding="utf-8")
    text = text.replace("](docs/", "](")
    if source_url:
        for prefix in (
            "../../docs/",
            "../src/",
            "../examples/",
            "examples/",
            "../templates/",
            "../../config/",
            "../config/",
            "config/",
        ):
            text = re.sub(
                rf"\]\({re.escape(prefix)}([^)#]+)(#[^)]+)?\)",
                lambda match: f"]({source_url}/blob/main/{prefix.lstrip('./')}{match.group(1)}{match.group(2) or ''})",
                text,
            )
    for original, replacement in (replacements or {}).items():
        text = text.replace(original, replacement)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(text, encoding="utf-8")


def copy_component(
    source_root: Path,
    destination_name: str,
    root_replacements: dict[str, str],
    source_url: str,
) -> None:
    destination = SITE / destination_name
    docs = source_root / "docs"
    if not docs.is_dir():
        raise ValueError(f"Documentation directory missing: {docs}")
    shutil.copytree(docs, destination)
    # The runtime repository historically uses an uppercase `.MD` extension
    # for its architecture document.  Keep that source filename intact, but
    # publish a lowercase, stable URL in the Pages site.  MkDocs treats the
    # filename as part of the page path, so leaving it uppercase produces a
    # case-sensitive URL that is easy to break when linked from navigation.
    architecture_source = next(
        (path for path in docs.iterdir() if path.name.upper() == "ARCHITECTURE.MD"),
        None,
    )
    architecture_copy = next(
        (path for path in destination.iterdir() if path.name.upper() == "ARCHITECTURE.MD"),
        None,
    )
    if architecture_source is not None and architecture_copy is not None:
        architecture_copy.unlink()
        copy_markdown(architecture_source, destination / "architecture.md")
    for document in destination.rglob("*.md"):
        copy_markdown(document, document, source_url=source_url)
    copy_markdown(source_root / "README.md", destination / "index.md", root_replacements, source_url)


def add_runtime_architecture_overview() -> None:
    """Place the approved conceptual diagram below the runtime page title."""
    document = SITE / "runtime" / "architecture.md"
    text = document.read_text(encoding="utf-8")
    marker = "# Trussium Architecture\n"
    overview = (
        "# Trussium Architecture\n\n"
        "![Trussium architecture overview](../assets/trussium-architecture-overview.png)\n"
    )
    if marker in text and "trussium-architecture-overview.png" not in text:
        document.write_text(text.replace(marker, overview, 1), encoding="utf-8")


def copy_harness(source_root: Path) -> None:
    """Publish the Harness README and user-facing guides in the unified portal."""
    destination = SITE / "harness"
    destination.mkdir(parents=True, exist_ok=True)
    source_url = "https://github.com/trussiumhq/trussium-agent-harness"
    copy_markdown(
        source_root / "README.md",
        destination / "index.md",
        {
            "![Trussium logo](assets/trussium-logo.svg)": "![Trussium logo](../assets/trussium-logo.svg)",
            "](AGENT_ENGINEERING.md)": f"]({source_url}/blob/main/docs/AGENT_ENGINEERING.md)",
            "](INSTALLATION.md)": f"]({source_url}/blob/main/docs/INSTALLATION.md)",
        },
        source_url,
    )

    # Publish product guides that help users install, operate, and understand
    # release trust. Design references and implementation-status snapshots stay
    # in the source repository rather than the product navigation.
    for filename in (
        "SELF_HOSTED_DEPLOYMENT.md",
        "FLEET_AND_OBSERVABILITY.md",
        "CLI.md",
        "RELEASE_SIGNING.md",
        "PYPI_PUBLISHING.md",
    ):
        replacements = {
            "../README.md": "index.md",
            "adr/": f"{source_url}/blob/main/docs/adr/",
        }
        copy_markdown(
            source_root / "docs" / filename,
            destination / filename,
            replacements=replacements,
            source_url=source_url,
        )


def copy_sandbox(source_root: Path) -> None:
    """Publish the supported MCP Sandbox worker and Kubernetes guidance."""
    destination = SITE / "sandbox"
    docs = source_root / "docs"
    shutil.copytree(docs, destination, dirs_exist_ok=True)
    source_url = "https://github.com/trussiumhq/trussium-mcp-sandbox"
    for document in destination.rglob("*.md"):
        copy_markdown(
            document,
            document,
            replacements={"../README.md": "index.md"},
            source_url=source_url,
        )
    copy_markdown(
        source_root / "README.md",
        destination / "index.md",
        {
            "](rust/)": f"]({source_url}/tree/main/rust)",
            "](deploy/kubernetes.yaml)": f"]({source_url}/blob/main/deploy/kubernetes.yaml)",
        },
        source_url,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--operator", type=Path, required=True)
    parser.add_argument("--helm", type=Path, required=True)
    parser.add_argument("--cli", type=Path, required=True)
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--sandbox", type=Path, required=True)
    arguments = parser.parse_args()

    if SITE.exists():
        shutil.rmtree(SITE)
    shutil.copytree(CONTENT, SITE)

    copy_component(
        arguments.runtime,
        "runtime",
        {"ARCHITECTURE.MD": "architecture.md"},
        "https://github.com/trussiumhq/trussium",
    )
    add_runtime_architecture_overview()
    copy_component(
        arguments.operator,
        "operator",
        {
            "charts/trussium-operator/README.md": "chart.md",
            "DEVELOPMENT.md": "https://github.com/trussiumhq/trussium-operator/blob/main/DEVELOPMENT.md",
            "ROADMAP.md": "https://github.com/trussiumhq/trussium-operator/blob/main/ROADMAP.md",
            "CONTRIBUTING.md": "https://github.com/trussiumhq/trussium-operator/blob/main/CONTRIBUTING.md",
            "SECURITY.md": "https://github.com/trussiumhq/trussium-operator/blob/main/SECURITY.md",
        },
        "https://github.com/trussiumhq/trussium-operator",
    )
    copy_markdown(
        arguments.operator / "charts" / "trussium-operator" / "README.md",
        SITE / "operator" / "chart.md",
        source_url="https://github.com/trussiumhq/trussium-operator",
    )
    copy_component(
        arguments.helm,
        "helm",
        {
            "charts/trussium/README.md": "chart.md",
            "CONTRIBUTING.md": "https://github.com/trussiumhq/trussium-helm/blob/main/CONTRIBUTING.md",
        },
        "https://github.com/trussiumhq/trussium-helm",
    )
    copy_markdown(
        arguments.helm / "charts" / "trussium" / "README.md",
        SITE / "helm" / "chart.md",
        source_url="https://github.com/trussiumhq/trussium-helm",
    )
    copy_component(
        arguments.cli,
        "cli",
        {"(LICENSE)": "(https://github.com/trussiumhq/trussiumctl/blob/main/LICENSE)"},
        "https://github.com/trussiumhq/trussiumctl",
    )
    copy_harness(arguments.harness)
    copy_sandbox(arguments.sandbox)


if __name__ == "__main__":
    main()
