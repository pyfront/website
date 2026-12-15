"""Roadmap (/roadmap) — Structured milestone hairline tables and known 0.1.0a1 limits."""

from __future__ import annotations

import pyfront as pf

from components.primitives import (
    HairlineTable,
    MonoMeta,
    PageHeader,
    Rule,
    StatusDot,
    TabsBar,
    TextLink,
)
from components.shell import AppShell
from theme.tokens import COLORS, FONTS, SPACE, container_style, type_style

ROADMAP_ITEMS: tuple[dict[str, str], ...] = (
    {
        "milestone": "01 · 0.1.0a1 Alpha",
        "area": "Runtime",
        "status": "shipped",
        "target": "0.1.0a1",
        "notes": "Self-hosted Pyodide 314.0.8 Web Worker execution with IndexedDB snapshot cache.",
    },
    {
        "milestone": "01 · 0.1.0a1 Alpha",
        "area": "Core UI",
        "status": "shipped",
        "target": "0.1.0a1",
        "notes": "Fine-grained signals (State, Computed, Effect, batch), For, Show, Dynamic, and ErrorBoundary.",
    },
    {
        "milestone": "01 · 0.1.0a1 Alpha",
        "area": "Routing",
        "status": "shipped",
        "target": "0.1.0a1",
        "notes": "Client-side History Router, persistent Outlet layouts, typed parameters, and navigation guards.",
    },
    {
        "milestone": "01 · 0.1.0a1 Alpha",
        "area": "Full-Stack",
        "status": "shipped",
        "target": "0.1.0a1",
        "notes": "Starlette ASGI backend with @app.server, Session injection, pf.rpc_stream(), and @app.upload.",
    },
    {
        "milestone": "01 · 0.1.0a1 Alpha",
        "area": "Graphics",
        "status": "shipped",
        "target": "0.1.0a1",
        "notes": "Retained pyfront.svg, 2D pyfront.graphics.Canvas, 60 FPS pf.animate(), and Three.js 0.187.0 View3D.",
    },
    {
        "milestone": "02 · Next Milestones",
        "area": "Styling & Head",
        "status": "in_progress",
        "target": "TBD",
        "notes": "Custom stylesheet loading, SEO <meta> / font links on pf.App, and Link target/rel forwarding.",
    },
    {
        "milestone": "02 · Next Milestones",
        "area": "CLI & Deploy",
        "status": "in_progress",
        "target": "TBD",
        "notes": "Static asset manifest & bundle pipeline (0.1.0a1 deploys directly via ASGI).",
    },
    {
        "milestone": "02 · Next Milestones",
        "area": "Components",
        "status": "planned",
        "target": "TBD",
        "notes": "First-class pseudo-class state styles and keyboard event delegation on custom nodes.",
    },
    {
        "milestone": "02 · Next Milestones",
        "area": "DX",
        "status": "exploring",
        "target": "TBD",
        "notes": "Incremental client module reload inside the active Pyodide Worker.",
    },
)

_STATUS_TEXT = {
    "shipped": "SHIPPED",
    "in_progress": "IN PROGRESS",
    "planned": "PLANNED",
    "exploring": "EXPLORING",
}


def roadmap_page() -> pf.VNode:
    """Render structured hairline roadmap tables and documented 0.1.0a1 limits."""
    active_filter = pf.state("all", name="rm_filter")

    def _filtered_rows(milestone: str) -> list[dict[str, str]]:
        out: list[dict[str, str]] = []
        for item in ROADMAP_ITEMS:
            if item["milestone"] != milestone:
                continue
            if active_filter.value != "all" and item["status"] != active_filter.value:
                continue
            out.append(
                {
                    "area": item["area"],
                    "status": _STATUS_TEXT[item["status"]],
                    "target": item["target"],
                    "notes": item["notes"],
                }
            )
        return out

    legend = pf.Row(
        StatusDot("shipped", label="SHIPPED"),
        StatusDot("in_progress", label="IN PROGRESS"),
        StatusDot("planned", label="PLANNED"),
        StatusDot("exploring", label="EXPLORING"),
        gap="lg",
        wrap=True,
    )

    tabs = TabsBar(
        [("all", "All"), ("shipped", "Shipped"), ("in_progress", "In Progress"), ("planned", "Planned"), ("exploring", "Exploring")],
        active_filter,
        test_id_prefix="rm-filter",
    )

    def _tables() -> pf.VNode:
        blocks: list[pf.VNode] = []
        for milestone in ("01 · 0.1.0a1 Alpha", "02 · Next Milestones"):
            rows = _filtered_rows(milestone)
            if not rows:
                continue
            blocks.append(
                pf.Column(
                    pf.Heading(milestone, level=2, style=lambda: type_style("h2")),
                    HairlineTable(
                        [("area", "AREA"), ("status", "STATUS"), ("target", "TARGET"), ("notes", "NOTES")],
                        rows=rows,
                    ),
                    gap="md",
                    align="stretch",
                )
            )
        if not blocks:
            return MonoMeta("No roadmap items match this status filter.")
        return pf.Column(*blocks, gap="xl", align="stretch")

    limits = HairlineTable(
        [("limit", "KNOWN LIMIT IN 0.1.0a1"), ("note", "CURRENT SUBSTITUTE")],
        rows=[
            {"limit": "No `pyfront build` command", "note": "Serve production apps directly via ASGI (`uvicorn app:app`)."},
            {"limit": "No custom `<style>` or webfont links", "note": "Use `pf.Theme` tokens, inline style dicts, and system stacks."},
            {"limit": "Internal-only `pf.Link` interception", "note": "External URLs use `VNode(type='Link', class_name='pf-ext-link')`."},
            {"limit": "Hardcoded accent in `.pf-link-active`", "note": "Pass `active_class=''` on custom navigation links."},
        ],
    )

    return AppShell(
        PageHeader(
            "07",
            "ROADMAP",
            "Current capabilities and engineering limits.",
            "Every shipped capability and limitation below was verified against pyfront-web 0.1.0a1.",
            test_id="roadmap-header",
        ),
        pf.CustomElement(
            "div",
            pf.Column(
                legend,
                tabs,
                pf.Dynamic(_tables),
                Rule(),
                pf.Column(
                    pf.Heading("Known limitations", level=2, style=lambda: type_style("h2")),
                    pf.Text(
                        "Honest summary of `0.1.0a1` constraints documented in LIMITATIONS.md and PYFRONT_COMPATIBILITY_REPORT.md.",
                        style=lambda: type_style("body", {"color": COLORS["fg_muted"]}),
                    ),
                    limits,
                    TextLink("Prepare an issue report", to="/community", test_id="rm-community-link"),
                    gap="md",
                    align="stretch",
                ),
                gap="xl",
                align="stretch",
            ),
            style=lambda: container_style(extra={"padding-top": SPACE[48], "padding-bottom": SPACE[96]}),
            test_id="roadmap-root",
        ),
        route_path="/roadmap",
    )
