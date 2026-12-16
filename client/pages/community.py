"""Community (/community) — Utility links, contributing guide, and diagnostics composer."""

from __future__ import annotations

import json

import pyfront as pf

from components.code_block import Terminal
from components.primitives import (
    AsymmetricRow,
    ExternalLink,
    MonoMeta,
    PageHeader,
    PrimaryButton,
    Rule,
    SecondaryButton,
    TextLink,
)
from components.shell import GITHUB_URL, PYPI_URL, AppShell
from theme.tokens import COLORS, FONTS, SPACE, container_style, input_field_style, type_style


def community_page() -> pf.VNode:
    """Render community links, setup steps, and the diagnostics Markdown issue composer."""
    issue_kind = pf.state("bug", name="comm_kind")
    issue_title = pf.state("", name="comm_title")
    issue_steps = pf.state("", name="comm_steps")
    include_diag = pf.state(True, name="comm_diag")

    markdown_preview = pf.computed(
        lambda: (
            f"### [{issue_kind.value.upper()}] {issue_title.value.strip() or 'Untitled Report'}\n\n"
            f"**Steps / Context:**\n{issue_steps.value.strip() or 'Describe reproduction steps here.'}\n"
            + (
                f"\n**PyFront Runtime Diagnostics:**\n```json\n{json.dumps(pf.runtime_diagnostics(), indent=2)}\n```\n"
                if include_diag.value
                else ""
            )
        )
    )

    async def copy_issue_md() -> None:
        try:
            await pf.browser.clipboard.copy_text(markdown_preview.value)
            pf.push_toast("Markdown issue report copied.", variant="success")
        except Exception:  # noqa: BLE001
            pf.push_toast("Clipboard unavailable.", variant="warning")

    def download_issue_md() -> None:
        pf.browser.files.download_text("pyfront-issue-report.md", markdown_preview.value)
        pf.push_toast("Downloaded pyfront-issue-report.md", variant="success")

    def _util_row(num: str, title: str, detail: str, link_node: pf.VNode) -> pf.VNode:
        return pf.Row(
            pf.Row(
                pf.Text(num, as_="span", style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_subtle"], "min-width": "28px"}),
                pf.Column(
                    pf.Heading(title, level=2, style=lambda: type_style("h2")),
                    pf.Text(detail, style={"font-size": "14px", "color": COLORS["fg_muted"], "margin": "0"}),
                    gap="none",
                ),
                gap="md",
                align="baseline",
            ),
            link_node,
            justify="between",
            align="center",
            wrap=True,
            gap="md",
            style={"padding": f"{SPACE[24]} 0", "border-top": f"1px solid {COLORS['line_faint']}"},
        )

    top_links = pf.Column(
        _util_row("01", "Repository", "Source code, AST boundary implementation, and bridge scripts.", ExternalLink("github.com/pyfront/pyfront", href=GITHUB_URL, test_id="comm-github-link")),
        _util_row("02", "Report an issue", "Share feedback, report bugs, or request features for the experimental alpha.", ExternalLink("Issue Tracker", href=f"{GITHUB_URL}/issues", test_id="comm-issues-link")),
        _util_row("03", "Package Registry", "Install the public alpha release (`pyfront-web==0.1.0a1`) from PyPI.", ExternalLink("pypi.org", href=PYPI_URL, test_id="comm-pypi-link")),
        Rule(),
        gap="none",
        align="stretch",
    )

    composer = AsymmetricRow(
        pf.Column(
            MonoMeta("ISSUE REPORTING COMPOSER"),
            pf.Heading("Prepare a reproducible report", level=2, style=lambda: type_style("h3")),
            pf.Row(
                pf.Button(
                    "Bug Report",
                    variant="ghost",
                    on_click=lambda: issue_kind.set("bug"),
                    test_id="comm-kind-bug",
                    style=lambda: {
                        "background-color": COLORS["fg_primary"] if issue_kind.value == "bug" else "transparent",
                        "color": "#000000" if issue_kind.value == "bug" else COLORS["fg_muted"],
                        "border": f"1px solid {COLORS['line_strong']}",
                        "font-family": FONTS["mono"],
                        "font-size": "12px",
                        "min-height": "38px",
                        "padding": f"0 {SPACE[12]}",
                        "cursor": "pointer",
                    },
                ),
                pf.Button(
                    "Feature Request",
                    variant="ghost",
                    on_click=lambda: issue_kind.set("feature"),
                    test_id="comm-kind-feature",
                    style=lambda: {
                        "background-color": COLORS["fg_primary"] if issue_kind.value == "feature" else "transparent",
                        "color": "#000000" if issue_kind.value == "feature" else COLORS["fg_muted"],
                        "border": f"1px solid {COLORS['line_strong']}",
                        "font-family": FONTS["mono"],
                        "font-size": "12px",
                        "min-height": "38px",
                        "padding": f"0 {SPACE[12]}",
                        "cursor": "pointer",
                    },
                ),
                gap="xs",
            ),
            pf.Input(label="TITLE", placeholder="Short summary title...", value=issue_title, on_input=lambda ev: issue_title.set(ev.value or ""), test_id="comm-issue-title", style=lambda: input_field_style()),
            pf.Textarea(label="REPRODUCTION STEPS", placeholder="Minimal reproduction steps...", value=issue_steps, on_input=lambda ev: issue_steps.set(ev.value or ""), rows=5, test_id="comm-issue-steps", style=lambda: input_field_style()),
            pf.Checkbox(checked=include_diag, label="Include pf.runtime_diagnostics() JSON", on_change=lambda ev: include_diag.set(bool(ev.value)), test_id="comm-diag-checkbox"),
            pf.Row(
                PrimaryButton("Copy Markdown", on_click=copy_issue_md, test_id="comm-copy-md"),
                SecondaryButton("Download .md", on_click=download_issue_md),
                gap="sm",
                wrap=True,
            ),
            gap="md",
            align="stretch",
        ),
        pf.Column(
            MonoMeta("GENERATED MARKDOWN PREVIEW"),
            pf.CustomElement(
                "pre",
                lambda: markdown_preview.value,
                style={
                    "margin": "0",
                    "font-family": FONTS["mono"],
                    "font-size": "13px",
                    "line-height": "1.6",
                    "color": COLORS["fg_body"],
                    "background-color": COLORS["bg_base"],
                    "border": f"1px solid {COLORS['line_faint']}",
                    "padding": SPACE[16],
                    "white-space": "pre-wrap",
                    "overflow-x": "auto",
                },
                test_id="comm-md-preview",
            ),
            gap="sm",
            align="stretch",
        ),
        split="6/6",
        collapse_below="md",
        gap=SPACE[32],
    )

    contributing = AsymmetricRow(
        pf.Column(
            MonoMeta("CONTRIBUTING"),
            pf.Heading("Local development setup", level=2, style=lambda: type_style("h2")),
            pf.Text(
                "Clone the repository, create an isolated virtual environment, fetch self-hosted WASM runtimes, and validate client/server boundaries before opening a PR.",
                style=lambda: type_style("body", {"color": COLORS["fg_muted"]}),
            ),
            gap="sm",
        ),
        Terminal(
            (
                "git clone https://github.com/pyfront/pyfront.git",
                "python -m venv .venv",
                "pyfront runtime fetch; pyfront runtime fetch --three --project",
                "pyfront check app:app; pyfront doctor --target app:app",
            ),
            title="CONTRIBUTING",
        ),
        split="5/7",
        collapse_below="md",
        gap=SPACE[32],
    )

    resources = pf.Row(
        TextLink("Documentation", to="/docs"),
        TextLink("Release notes", to="/docs/release-notes"),
        TextLink("Examples", to="/examples"),
        TextLink("Roadmap", to="/roadmap"),
        gap="lg",
        wrap=True,
    )

    return AppShell(
        PageHeader(
            "08",
            "COMMUNITY",
            "Source, issues, and contributor setup.",
            "Direct repository coordinates and diagnostic issue generation without placeholder metrics.",
            test_id="community-header",
        ),
        pf.CustomElement(
            "div",
            pf.Column(
                top_links,
                contributing,
                Rule(),
                composer,
                Rule(),
                pf.Column(MonoMeta("RESOURCES"), resources, gap="sm"),
                gap="xl",
                align="stretch",
            ),
            style=lambda: container_style(extra={"padding-top": SPACE[24], "padding-bottom": SPACE[96]}),
            test_id="community-root",
        ),
        route_path="/community",
    )
