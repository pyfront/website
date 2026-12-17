"""Official PyFront homepage (`/`) — Nine alternating monochrome editorial chapters."""

from __future__ import annotations

import pyfront as pf
from pyfront import svg as pf_svg

from components.code_block import CodeBlock, Terminal
from components.diagrams import ArchitectureDiagram, PipelineLine
from components.primitives import (
    AsymmetricRow,
    BuiltWithPyFrontBadge,
    ChapterSection,
    ExternalLink,
    HairlineTable,
    InstallCommand,
    MonoMeta,
    PrimaryButton,
    Rule,
    StatusDot,
    TabsBar,
    TextLink,
)
from components.runner import run_python_snippet
from components.shell import GITHUB_URL, INSTALL_CMD, PYPI_URL, AppShell
from theme.tokens import (
    COLORS,
    FONTS,
    SPACE,
    container_style,
    is_desktop,
    is_mobile,
    type_style,
)

_PROP_SNIPPET = """count = pf.state(1)
doubled = pf.computed(lambda: count.value * 2)

def counter() -> pf.VNode:
    return pf.Row(
        pf.Button("Increment", on_click=lambda: count.set(count.peek() + 1)),
        pf.Text(lambda: f"count={count.value} · doubled={doubled.value}"),
        gap="md",
    )"""

_EXP_PRESETS: dict[str, str] = {
    "counter": """def render():
    n = pf.state(2)
    return pf.Row(
        pf.Button("Double", on_click=lambda: n.set(n.peek() * 2)),
        pf.Text(lambda: f"n = {n.value}", style={"font-family": "monospace", "color": "#FFFFFF"}),
        gap="md",
        align="center",
    )""",
    "rings": """def render():
    c = [svg.Circle(140, 80, 14 + i * 11, fill="none", stroke="#E8E8E8", stroke_width=1.1) for i in range(5)]
    return svg.SVG(
        svg.Rect(0, 0, 280, 160, fill="#080808", stroke="rgba(255,255,255,0.18)"),
        *c,
        width=280,
        height=160,
        view_box="0 0 280 160",
        style={"width": "100%", "max-width": "280px", "height": "auto", "display": "block"},
    )""",
    "rpc": """async def main():
    res = await pf.rpc("benchmark_compute", limit=10000)
    print(res["runtime"], "->", res["prime_count"], "primes in", res["elapsed_ms"], "ms")""",
}

_CAPABILITIES: tuple[dict[str, str], ...] = (
    {
        "num": "01",
        "name": "Reactivity",
        "desc": "Fine-grained signals track reads inside lambdas, computed values, and effects automatically.",
        "tag": "state · computed · effect",
        "code": "n = pf.state(1)\ndouble = pf.computed(lambda: n.value * 2)\npf.Text(lambda: f'{n.value} -> {double.value}')",
        "doc": "reactivity",
    },
    {
        "num": "02",
        "name": "Components",
        "desc": "Composable VNode primitives render layouts, tables, forms, modals, and allowlisted elements.",
        "tag": "VNode · Page · Table · Modal",
        "code": "pf.Column(\n    pf.Heading('Nodes', level=2),\n    pf.Table([('id', 'Node')], rows=items),\n)",
        "doc": "components",
    },
    {
        "num": "03",
        "name": "Routing",
        "desc": "Client-side History routing supports persistent Outlet shells and typed URL segments.",
        "tag": "Router · Outlet · Link",
        "code": "router = pf.Router(layout=AppLayout)\nrouter.add_route('/docs/{section:str}', docs_page)",
        "doc": "routing",
    },
    {
        "num": "04",
        "name": "Browser APIs",
        "desc": "Async clipboard, storage, file downloads, resize observers, and intersection hooks from Worker Python.",
        "tag": "pf.browser.*",
        "code": "await pf.browser.clipboard.copy_text('pip install pyfront-web')\npf.browser.observe_intersection('exhibit', on_view)",
        "doc": "browser-apis",
    },
    {
        "num": "05",
        "name": "SVG & Canvas",
        "desc": "Retained SVG scene trees and high-DPI 2D Canvas graphics with hit testing and 60 FPS tweening.",
        "tag": "pyfront.svg · Canvas",
        "code": "svg.SVG(svg.Circle(60, 60, 24, fill='#FFFFFF'), width=120, height=120)",
        "doc": "graphics",
    },
    {
        "num": "06",
        "name": "3D / WebGL",
        "desc": "Self-hosted Three.js 0.187.0 renderer with PBR materials, OrbitControls, and keyframe clips.",
        "tag": "View3D · Three.js 0.187.0",
        "code": "mesh = g3d.Mesh(g3d.TorusGeometry(1.1, 0.3), g3d.StandardMaterial(color='#E8E8E8'))\ng3d.View3D(scene=g3d.Scene(mesh))",
        "doc": "graphics",
    },
    {
        "num": "07",
        "name": "Backend & RPC",
        "desc": "Starlette/Uvicorn ASGI server handlers, session state, and async generator streaming over WebSocket.",
        "tag": "@app.server · rpc_stream",
        "code": "@app.server('stream_build_log')\nasync def stream_build_log(project_name: str):\n    yield {'stage': 'ready'}",
        "doc": "server-rpc",
    },
)


def _release_announcement() -> pf.VNode:
    message = "PyFront 0.1.0a1 is now on PyPI. Experimental APIs and behavior may change."
    ticker = pf.CustomElement(
        "span",
        message,
        style=lambda: {
            "display": "block",
            "width": "100%" if is_mobile() else "max-content",
            "font-family": FONTS["display"],
            "font-size": "14px",
            "font-weight": "500",
            "line-height": "1.5",
            "color": COLORS["fg_body"],
            "white-space": "normal" if is_mobile() else "nowrap",
            "will-change": "transform, opacity",
        },
        test_id="home-release-announcement-message",
    )
    ticker_window = pf.CustomElement(
        "div",
        ticker,
        style=lambda: {
            "min-width": "0",
            "height": "auto" if is_mobile() else "24px",
            "min-height": "24px",
            "overflow": "hidden",
            "display": "flex",
            "align-items": "center",
            "grid-column": "1 / -1" if is_mobile() else "2",
            "grid-row": "2" if is_mobile() else "1",
        },
        test_id="home-release-announcement-ticker",
    )

    return pf.CustomElement(
        "section",
        pf.CustomElement(
            "div",
            StatusDot("ok", label="PUBLIC ALPHA"),
            ticker_window,
            ExternalLink(
                "View on PyPI",
                href=PYPI_URL,
                test_id="hero-pypi-link",
                style=lambda: {
                    "background-color": "rgba(255, 255, 255, 0.03)",
                    "border": f"1px solid {COLORS['line_strong']}",
                    "border-radius": "2px",
                    "font-size": "13px",
                    "min-height": "36px",
                    "padding": f"0 {SPACE[12]}",
                    "text-decoration": "none",
                    "white-space": "nowrap",
                    "align-self": "center",
                    "grid-column": "2" if is_mobile() else "3",
                    "grid-row": "1",
                },
            ),
            style=lambda: {
                **container_style(),
                "display": "grid",
                "grid-template-columns": "minmax(0, 1fr) auto" if is_mobile() else "auto minmax(0, 1fr) auto",
                "grid-template-rows": "auto auto" if is_mobile() else "auto",
                "column-gap": SPACE[24],
                "row-gap": SPACE[8],
                "align-items": "center",
                "padding-top": SPACE[8],
                "padding-bottom": SPACE[8],
            },
        ),
        props={"aria-label": "PyFront public alpha announcement"},
        style={
            "width": "100%",
            "background-color": COLORS["bg_base"],
            "border-bottom": f"1px solid {COLORS['line_faint']}",
        },
        test_id="home-release-announcement",
    )


def _chapter_01_statement() -> pf.VNode:
    headline = pf.Heading(
        pf.CustomElement("span", "PYTHON.", style={"display": "block"}),
        pf.CustomElement("span", "MEETS", style={"display": "block"}),
        pf.CustomElement("span", "BROWSER.", style={"display": "block"}),
        level=1,
        style=lambda: type_style("display_xl"),
        test_id="hero-title",
    )

    aside_copy = pf.Column(
        MonoMeta("PYTHON-NATIVE FRONTEND FRAMEWORK"),
        pf.Text(
            "Build modern interactive web applications using Python, including frontend logic that actually runs in the browser.",
            style=lambda: type_style("body_l", {"color": COLORS["fg_body"], "max-width": "38ch"}),
        ),
        pf.Text(
            "No template DSLs. No JavaScript bundler as your application language.",
            style=lambda: type_style("body", {"color": COLORS["fg_muted"]}),
        ),
        gap="md",
        align="stretch",
        style={"padding-top": SPACE[12]},
    )

    hero_grid = AsymmetricRow(headline, aside_copy, split="8/4" if False else "6/6", collapse_below="lg", gap=SPACE[48], align_items="end")
    # Strict 8/4 asymmetric composition on desktop
    top_row = pf.CustomElement(
        "div",
        headline,
        aside_copy,
        style=lambda: {
            "display": "grid",
            "grid-template-columns": "minmax(0, 1fr)" if not is_desktop() else "minmax(0, 8fr) minmax(0, 4fr)",
            "gap": SPACE[48],
            "align-items": "end",
            "width": "100%",
        },
    )

    actions_row = pf.CustomElement(
        "div",
        InstallCommand(
            INSTALL_CMD,
            copy_text_override=INSTALL_CMD,
            test_id="hero-install-cmd",
        ),
        pf.Row(
            pf.Link(
                "Install",
                to="/docs/installation",
                active_class="",
                style=lambda: type_style("body", {}) | {
                    "background-color": COLORS["fg_primary"],
                    "color": "#000000",
                    "font-size": "14px",
                    "font-weight": "600",
                    "min-height": "44px",
                    "padding": f"0 {SPACE[24]}",
                    "border-radius": "2px",
                    "display": "inline-flex",
                    "align-items": "center",
                    "text-decoration": "none",
                    "white-space": "nowrap",
                },
                test_id="hero-docs-cta",
            ),
            ExternalLink("GitHub", href=GITHUB_URL, test_id="hero-github-cta"),
            BuiltWithPyFrontBadge(href=GITHUB_URL, test_id="hero-built-with-pyfront"),
            TextLink("Open Playground", to="/playground", test_id="hero-playground-cta"),
            gap="md",
            align="center",
            wrap=True,
        ),
        style=lambda: {
            "display": "grid",
            "grid-template-columns": "minmax(0, 1fr)" if not is_desktop() else "minmax(0, 7fr) minmax(0, 5fr)",
            "gap": SPACE[24],
            "align-items": "center",
            "width": "100%",
            "margin-top": SPACE[48],
        },
    )

    bottom_meta = pf.Row(
        MonoMeta("v0.1.0a1 · Pyodide 314.0.8 · AST boundary verified"),
        MonoMeta("scroll ↓", muted=True),
        justify="between",
        align="center",
        wrap=True,
        gap="sm",
        style={"padding-top": SPACE[24], "border-top": f"1px solid {COLORS['line_faint']}"},
    )

    return pf.CustomElement(
        "section",
        pf.CustomElement(
            "div",
            top_row,
            actions_row,
            pf.CustomElement("div", PipelineLine(), style={"margin-top": SPACE[48]}),
            pf.CustomElement("div", bottom_meta, style={"margin-top": SPACE[32]}),
            style=lambda: container_style(
                extra={
                    "padding-top": SPACE[48] if is_mobile() else SPACE[64],
                    "padding-bottom": SPACE[48],
                }
            ),
        ),
        style={
            "width": "100%",
            "min-height": "calc(100vh - 56px)",
            "background-color": COLORS["bg_void"],
            "background-image": "radial-gradient(ellipse 70% 50% at 22% 18%, rgba(255, 255, 255, 0.055), transparent 72%)",
            "display": "flex",
            "align-items": "center",
            "box-sizing": "border-box",
        },
        test_id="home-chapter-01",
    )


def _chapter_02_problem() -> pf.VNode:
    statement = pf.Heading(
        pf.CustomElement("span", "Frontend means ", style={"color": COLORS["fg_primary"]}),
        pf.CustomElement("span", "a second language. ", style={"color": "rgba(255,255,255,0.35)"}),
        pf.CustomElement("span", "A second toolchain. ", style={"color": COLORS["fg_primary"]}),
        pf.CustomElement("span", "A second mental model.", style={"color": "rgba(255,255,255,0.35)"}),
        level=2,
        style=lambda: type_style("display_l", {"max-width": "18ch", "margin": "0 auto"}),
    )

    rows = [
        {"aspect": "LANGUAGE", "server": "Python (ASGI, domain models)", "client": "JavaScript / TypeScript (rewritten schemas)"},
        {"aspect": "TOOLCHAIN", "server": "pip, venv, pytest", "client": "npm, bundlers, transpilers"},
        {"aspect": "STATE", "server": "CPython server objects", "client": "Separate client store & JSON glue"},
    ]

    return ChapterSection(
        pf.Column(
            statement,
            pf.CustomElement(
                "div",
                HairlineTable(
                    [("aspect", "DIMENSION"), ("server", "BACKEND STACK"), ("client", "SEPARATE FRONTEND")],
                    rows=rows,
                    test_id="problem-table",
                ),
                style={"max-width": "960px", "width": "100%", "margin": f"{SPACE[64]} auto 0 auto"},
            ),
            gap="none",
            align="stretch",
        ),
        number="02",
        label="PROBLEM",
        alt_bg=True,
        test_id="home-chapter-02",
    )


def _chapter_03_proposition() -> pf.VNode:
    hi_group = pf.state((1, 2), name="prop_hi")
    live_n = pf.state(1, name="prop_live_n")
    doubled = pf.computed(lambda: live_n.value * 2)

    left_copy = pf.Column(
        pf.Heading(
            "One language, all the way to the DOM.",
            level=2,
            style=lambda: type_style("h1", {"max-width": "14ch"}),
        ),
        pf.Text(
            "Signals, derived computations, and event handlers live directly inside Python modules. "
            "Highlight segments below to trace how signal declarations map to live rendered elements.",
            style=lambda: type_style("body", {"color": COLORS["fg_muted"], "max-width": "48ch"}),
        ),
        pf.Row(
            pf.Button(
                "Highlight State",
                variant="ghost",
                on_click=lambda: hi_group.set((1, 2)),
                style=lambda: {
                    "background-color": COLORS["fg_primary"] if hi_group.value == (1, 2) else "transparent",
                    "color": "#000000" if hi_group.value == (1, 2) else COLORS["fg_muted"],
                    "border": f"1px solid {COLORS['line_strong']}",
                    "font-family": FONTS["mono"],
                    "font-size": "12px",
                    "min-height": "38px",
                    "padding": f"0 {SPACE[12]}",
                    "cursor": "pointer",
                },
            ),
            pf.Button(
                "Highlight Render",
                variant="ghost",
                on_click=lambda: hi_group.set((5, 7)),
                style=lambda: {
                    "background-color": COLORS["fg_primary"] if hi_group.value == (5, 7) else "transparent",
                    "color": "#000000" if hi_group.value == (5, 7) else COLORS["fg_muted"],
                    "border": f"1px solid {COLORS['line_strong']}",
                    "font-family": FONTS["mono"],
                    "font-size": "12px",
                    "min-height": "38px",
                    "padding": f"0 {SPACE[12]}",
                    "cursor": "pointer",
                },
            ),
            gap="xs",
            wrap=True,
        ),
        gap="md",
        align="stretch",
    )

    code_panel = pf.Dynamic(
        lambda: CodeBlock(
            _PROP_SNIPPET,
            language="python",
            filename="component.py",
            highlight_lines=hi_group.value,
            test_id="prop-code-block",
        )
    )

    live_panel = pf.Column(
        MonoMeta("RENDERS → LIVE OUTPUT"),
        pf.Text(
            lambda: f"count={live_n.value} · doubled={doubled.value}",
            style={"font-family": FONTS["mono"], "font-size": "15px", "color": COLORS["fg_primary"], "margin": "0"},
            test_id="prop-live-readout",
        ),
        pf.Row(
            PrimaryButton(
                "Increment",
                on_click=lambda: live_n.set(live_n.peek() + 1),
                test_id="prop-inc-btn",
            ),
            pf.Button(
                "Reset",
                variant="ghost",
                on_click=lambda: live_n.set(1),
                style={
                    "background": "transparent",
                    "color": COLORS["fg_muted"],
                    "border": f"1px solid {COLORS['line_strong']}",
                    "border-radius": "2px",
                    "min-height": "44px",
                    "padding": f"0 {SPACE[16]}",
                    "cursor": "pointer",
                },
            ),
            gap="sm",
        ),
        gap="md",
        align="stretch",
        style={
            "background-color": COLORS["bg_base"],
            "border": f"1px solid {COLORS['line_strong'] if hi_group.value == (5, 7) else COLORS['line_faint']}",
            "padding": SPACE[24],
            "height": "100%",
        },
    )

    split_demo = pf.CustomElement(
        "div",
        code_panel,
        live_panel,
        style=lambda: {
            "display": "grid",
            "grid-template-columns": "minmax(0, 1fr)" if is_mobile() else "minmax(0, 7fr) minmax(0, 5fr)",
            "gap": SPACE[16],
            "align-items": "stretch",
            "width": "100%",
        },
    )

    return ChapterSection(
        AsymmetricRow(left_copy, split_demo, split="5/7", collapse_below="lg", gap=SPACE[48]),
        number="03",
        label="PROPOSITION",
        alt_bg=False,
        test_id="home-chapter-03",
    )


def _chapter_04_architecture() -> pf.VNode:
    intro = pf.Column(
        pf.Heading(
            "Explicit network boundary between Worker Python and CPython.",
            level=2,
            style=lambda: type_style("h2", {"max-width": "26ch"}),
        ),
        pf.Text(
            "Your Python runs on both sides of the wire. Browser UI and signals execute inside Pyodide; "
            "server state, databases, and native wheels execute behind `@app.server`.",
            style=lambda: type_style("body", {"color": COLORS["fg_muted"], "max-width": "64ch"}),
        ),
        gap="sm",
        align="stretch",
    )

    return ChapterSection(
        pf.Column(intro, ArchitectureDiagram(), gap="lg", align="stretch"),
        number="04",
        label="ARCHITECTURE",
        alt_bg=True,
        test_id="home-chapter-04",
    )


def _chapter_05_experience() -> pf.VNode:
    active_preset = pf.state("counter", name="home_exp_preset")
    code_src = pf.state(_EXP_PRESETS["counter"], name="home_exp_code")
    out_stdout = pf.state("", name="home_exp_stdout")
    out_err = pf.state("", name="home_exp_err")
    out_ms = pf.state(None, name="home_exp_ms")
    out_preview: pf.State[pf.VNode | None] = pf.state(None, name="home_exp_preview")
    busy = pf.state(False, name="home_exp_busy")

    async def _run() -> None:
        busy.set(True)
        res = await run_python_snippet(code_src.peek())
        out_stdout.set(res.stdout)
        out_err.set(res.error)
        out_ms.set(res.elapsed_ms)
        out_preview.set(res.preview)
        busy.set(False)

    def _choose(key: str) -> None:
        active_preset.set(key)
        code_src.set(_EXP_PRESETS[key])
        pf.browser.set_timeout(10, _run)

    pf.on_mount(_run)

    tabs = TabsBar(
        [("counter", "Counter UI"), ("rings", "SVG Rings"), ("rpc", "CPython RPC")],
        active_preset,
        test_id_prefix="home-exp-tab",
    )

    # Intercept preset changes via small tab row that triggers execution
    preset_btns = pf.Row(
        *[
            pf.Button(
                lbl,
                variant="ghost",
                on_click=lambda k=key: _choose(k),
                test_id=f"home-exp-preset-{key}",
                style=lambda k=key: {
                    "background-color": "transparent",
                    "color": COLORS["fg_primary"] if active_preset.value == k else COLORS["fg_subtle"],
                    "border": "none",
                    "border-bottom": f"2px solid {COLORS['fg_primary'] if active_preset.value == k else 'transparent'}",
                    "font-family": FONTS["mono"],
                    "font-size": "12px",
                    "letter-spacing": "0.06em",
                    "text-transform": "uppercase",
                    "min-height": "44px",
                    "padding": f"0 {SPACE[12]}",
                    "cursor": "pointer",
                },
            )
            for key, lbl in (("counter", "Counter UI"), ("rings", "SVG Rings"), ("rpc", "CPython RPC"))
        ],
        gap="sm",
        wrap=True,
        style={"border-bottom": f"1px solid {COLORS['line_faint']}"},
    )
    _ = tabs  # keep clean inline runner synced to `_choose`

    output_box = pf.Column(
        pf.Row(
            StatusDot(
                "err" if out_err.value else "ok",
                label=lambda: (
                    f"Pyodide 314.0.8 · {out_ms.value} ms"
                    if out_ms.value is not None
                    else "Initializing runtime..."
                ),
            ),
            PrimaryButton(
                lambda: "Running..." if busy.value else "▶ Run",
                on_click=_run,
                disabled=busy,
                style={"min-height": "36px", "padding": f"0 {SPACE[16]}"},
                test_id="home-exp-run",
            ),
            justify="between",
            align="center",
            wrap=True,
            gap="sm",
        ),
        pf.Show(
            pf.CustomElement(
                "div",
                pf.Dynamic(lambda: out_preview.value or pf.Text("")),
                style={"border": f"1px solid {COLORS['line_faint']}", "padding": SPACE[16], "background-color": COLORS["bg_void"]},
            ),
            when=lambda: out_preview.value is not None,
        ),
        pf.CustomElement(
            "pre",
            lambda: out_err.value or out_stdout.value,
            style={
                "margin": "0",
                "font-family": FONTS["mono"],
                "font-size": "13px",
                "color": COLORS["state_err"] if out_err.value else COLORS["fg_muted"],
                "white-space": "pre-wrap",
                "overflow-x": "auto",
            },
            test_id="home-exp-stdout",
        ),
        gap="md",
        align="stretch",
        style={"background-color": COLORS["bg_base"], "border": f"1px solid {COLORS['line_faint']}", "padding": SPACE[24]},
    )

    return ChapterSection(
        pf.Column(
            pf.Row(
                pf.Column(
                    pf.Heading("Run it. Right here.", level=2, style=lambda: type_style("h1")),
                    pf.Text(
                        "Executes inside the same shared Pyodide Web Worker powering the full Playground.",
                        style=lambda: type_style("body", {"color": COLORS["fg_muted"]}),
                    ),
                    gap="xs",
                ),
                TextLink("Open full playground", to="/playground", test_id="home-exp-link"),
                justify="between",
                align="end",
                wrap=True,
                gap="md",
            ),
            preset_btns,
            AsymmetricRow(
                pf.Dynamic(
                    lambda: CodeBlock(
                        code_src.value,
                        language="python",
                        filename="snippet.py",
                        show_line_numbers=True,
                        test_id="home-exp-code",
                    )
                ),
                output_box,
                split="6/6",
                collapse_below="md",
                gap=SPACE[24],
            ),
            gap="lg",
            align="stretch",
        ),
        number="05",
        label="EXPERIENCE",
        alt_bg=False,
        test_id="home-chapter-05",
    )


def _chapter_06_capabilities() -> pf.VNode:
    selected_idx = pf.state(0, name="home_cap_idx")

    rows: list[pf.VNode] = []
    for idx, cap in enumerate(_CAPABILITIES):
        rows.append(
            pf.Button(
                pf.Row(
                    pf.Row(
                        pf.Text(cap["num"], as_="span", style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_subtle"], "min-width": "28px"}),
                        pf.Column(
                            pf.Text(cap["name"], style={"font-size": "18px", "font-weight": "600", "color": COLORS["fg_primary"], "margin": "0"}),
                            pf.Text(cap["desc"], style={"font-size": "14px", "color": COLORS["fg_muted"], "margin": "0"}),
                            gap="xs",
                            align="stretch",
                        ),
                        gap="md",
                        align="baseline",
                    ),
                    pf.Text(
                        cap["tag"],
                        as_="span",
                        style={"font-family": FONTS["mono"], "font-size": "11px", "color": COLORS["fg_subtle"], "white-space": "nowrap"},
                    ),
                    justify="between",
                    align="center",
                    wrap=True,
                    gap="sm",
                    style={"width": "100%", "pointer-events": "none"},
                ),
                variant="ghost",
                on_click=lambda i=idx: selected_idx.set(i),
                test_id=f"home-cap-row-{idx}",
                style=lambda i=idx: {
                    "width": "100%",
                    "text-align": "left",
                    "justify-content": "space-between",
                    "background-color": COLORS["bg_void"] if selected_idx.value == i else "transparent",
                    "border": "none",
                    "border-top": f"1px solid {COLORS['line_faint']}",
                    "border-left": f"2px solid {COLORS['fg_primary'] if selected_idx.value == i else 'transparent'}",
                    "border-radius": "0px",
                    "padding": f"{SPACE[16]} {SPACE[16]}",
                    "cursor": "pointer",
                },
            )
        )

    index_list = pf.Column(
        *rows,
        Rule(),
        gap="none",
        align="stretch",
        style={"width": "100%", "min-width": "0"},
    )

    def _preview_panel() -> pf.VNode:
        cap = _CAPABILITIES[selected_idx.value]
        return pf.Column(
            MonoMeta(f"{cap['num']} / {cap['name']}"),
            pf.Text(cap["desc"], style=lambda: type_style("body", {"color": COLORS["fg_body"]})),
            CodeBlock(cap["code"], language="python", filename=f"{cap['doc']}.py", show_line_numbers=False),
            TextLink(f"Read {cap['name']} docs", to=f"/docs/{cap['doc']}"),
            gap="md",
            align="stretch",
            style={
                "background-color": COLORS["bg_void"],
                "border": f"1px solid {COLORS['line_faint']}",
                "padding": SPACE[24],
                "position": "sticky" if is_desktop() else "static",
                "top": "84px",
            },
        )

    return ChapterSection(
        pf.Column(
            pf.Heading("Seven core subsystems, one framework.", level=2, style=lambda: type_style("h2")),
            AsymmetricRow(index_list, pf.Dynamic(_preview_panel), split="7/5" if False else "6/6", collapse_below="lg", gap=SPACE[32]),
            gap="lg",
            align="stretch",
        ),
        number="06",
        label="CAPABILITIES",
        alt_bg=True,
        test_id="home-chapter-06",
    )


def _chapter_07_dx() -> pf.VNode:
    steps = (
        (
            "1",
            "Install",
            "Install the public alpha from PyPI inside an isolated virtual environment.",
            ("python -m venv .venv", "pip install pyfront-web"),
        ),
        (
            "2",
            "Create & Provision",
            "Scaffold a project and verify self-hosted Pyodide 314.0.8 and Three.js 0.187.0 checksums.",
            ("pyfront create my-app", "pyfront runtime fetch; pyfront runtime fetch --three --project"),
        ),
        (
            "3",
            "Check & Serve ASGI",
            "Validate AST boundaries and serve directly via Uvicorn ASGI (no `pyfront build` step in 0.1.0a1).",
            ("pyfront check app:app", "uvicorn app:app --host 127.0.0.1 --port 8021"),
        ),
    )

    timeline = pf.Column(
        *[
            AsymmetricRow(
                pf.Row(
                    pf.Text(num, as_="span", style=lambda: type_style("display_l", {"color": COLORS["fg_decor"], "min-width": "52px"})),
                    pf.Column(
                        pf.Heading(title, level=3, style=lambda: type_style("h3")),
                        pf.Text(desc, style=lambda: type_style("body", {"color": COLORS["fg_muted"]})),
                        gap="xs",
                    ),
                    gap="md",
                    align="start",
                ),
                Terminal(cmds, title=f"STEP {num}"),
                split="5/7",
                collapse_below="md",
                gap=SPACE[24],
            )
            for num, title, desc, cmds in steps
        ],
        gap="xl",
        align="stretch",
    )

    tree_rows = [
        {"path": "app.py", "purpose": "Starlette/ASGI entry (`pf.App`) + `@app.server` CPython handlers"},
        {"path": "pyfront.toml", "purpose": "Declares `client_entry`, `pyodide 314.0.8`, and `three = true`"},
        {"path": "client/main.py", "purpose": "SPA Router entry exporting `home()` returning root `VNode`"},
        {"path": "client/pages/", "purpose": "Pure-Python routes executing inside the Pyodide Web Worker"},
        {"path": "client/components/", "purpose": "Reusable VNode components, syntax highlighter, SVG diagrams"},
    ]

    return ChapterSection(
        pf.Column(
            pf.Heading("From virtualenv to running browser app.", level=2, style=lambda: type_style("h2")),
            timeline,
            pf.Column(
                MonoMeta("WHAT YOU GET · PROJECT LAYOUT"),
                HairlineTable([("path", "FILE / MODULE"), ("purpose", "RESPONSIBILITY")], rows=tree_rows),
                gap="sm",
                align="stretch",
                style={"margin-top": SPACE[24]},
            ),
            gap="xl",
            align="stretch",
        ),
        number="07",
        label="DEVELOPER EXPERIENCE",
        alt_bg=False,
        test_id="home-chapter-07",
    )


def _chapter_08_self_hosting() -> pf.VNode:
    architecture_rows = [
        {
            "layer": "Browser application",
            "implementation": "Python routes, components, reactive UI, and client-side navigation in a self-hosted Pyodide Web Worker.",
        },
        {
            "layer": "Host application",
            "implementation": "CPython `pf.App` with Starlette/Uvicorn serves initial HTML, runtime assets, and WebSocket RPC handlers.",
        },
        {
            "layer": "Interactive examples",
            "implementation": "Reactive demos, SVG, 2D Canvas, lazy Three.js WebGL, server RPC, and streamed updates.",
        },
    ]

    return ChapterSection(
        AsymmetricRow(
            pf.Column(
                pf.Heading(
                    "PyFront Powers PyFront",
                    level=2,
                    style=lambda: type_style("h2", {"max-width": "18ch"}),
                ),
                pf.Text(
                    "PyFront isn't just a framework we describe. It's the framework behind this website. "
                    "The site's routes and UI are Python modules that run in the browser's self-hosted "
                    "Pyodide Web Worker.",
                    style=lambda: type_style("body", {"color": COLORS["fg_muted"], "max-width": "52ch"}),
                ),
                pf.Text(
                    "On the host, a CPython PyFront app serves the initial server-rendered HTML, local "
                    "runtime assets, and RPC handlers. Browser and host code run in separate environments. "
                    "This is a real-world example of the public alpha, not a claim that the framework is "
                    "production-ready.",
                    style=lambda: type_style("body", {"color": COLORS["fg_muted"], "max-width": "52ch"}),
                ),
                pf.Row(
                    ExternalLink(
                        "Website source",
                        href="https://github.com/pyfront/website",
                        test_id="home-built-source",
                    ),
                    ExternalLink(
                        "Framework documentation",
                        href="https://github.com/pyfront/pyfront/tree/main/docs",
                        test_id="home-built-docs",
                    ),
                    gap="md",
                    align="center",
                    wrap=True,
                ),
                gap="md",
                align="stretch",
            ),
            HairlineTable(
                [("layer", "LAYER"), ("implementation", "USED ON THIS SITE")],
                rows=architecture_rows,
                test_id="home-built-architecture",
            ),
            split="5/7",
            collapse_below="md",
            gap=SPACE[48],
        ),
        number="08",
        label="SELF-HOSTING",
        alt_bg=True,
        test_id="home-chapter-08",
    )


def _chapter_08_invitation() -> pf.VNode:
    def _link_row(num: str, label: str, sub: str, node: pf.VNode) -> pf.VNode:
        return pf.Row(
            pf.Row(
                pf.Text(num, as_="span", style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_subtle"], "min-width": "28px"}),
                pf.Column(
                    pf.Text(label, style=lambda: type_style("h2")),
                    pf.Text(sub, style={"font-size": "14px", "color": COLORS["fg_muted"], "margin": "0"}),
                    gap="none",
                ),
                gap="md",
                align="baseline",
            ),
            node,
            justify="between",
            align="center",
            wrap=True,
            gap="md",
            style={
                "padding": f"{SPACE[24]} 0",
                "border-top": f"1px solid {COLORS['line_faint']}",
            },
        )

    return ChapterSection(
        pf.Column(
            pf.Heading(
                "Read the source. Break it. Build with it.",
                level=2,
                style=lambda: type_style("display_l", {"max-width": "14ch"}),
            ),
            pf.Column(
                _link_row("01", "Documentation", "Installation, reactivity, routing, RPC, and verified API tables.", TextLink("Open Documentation", to="/docs", test_id="inv-docs")),
                _link_row("02", "Examples", "Live parity sieve, SVG graph editor, validated forms, and streams.", TextLink("Inspect Examples", to="/examples", test_id="inv-examples")),
                _link_row("03", "GitHub", "Source repository, open milestones, and compatibility issue tracker.", ExternalLink("github.com/pyfront/pyfront", href=GITHUB_URL, test_id="inv-github")),
                Rule(),
                gap="none",
                align="stretch",
                style={"margin-top": SPACE[32]},
            ),
            pf.Row(
                MonoMeta("v0.1.0a1 · Apache-2.0 · PyPI · Public alpha — APIs may change."),
                StatusDot("ok", label="ASGI + Pyodide Ready"),
                justify="between",
                align="center",
                wrap=True,
                gap="sm",
                style={"margin-top": SPACE[24]},
            ),
            gap="lg",
            align="stretch",
        ),
        number="09",
        label="INVITATION",
        alt_bg=True,
        test_id="home-chapter-09",
    )


def home_page() -> pf.VNode:
    """Render all 9 alternating Monochrome Cinematic Engineering chapters on `/`."""
    return AppShell(
        _release_announcement(),
        _chapter_01_statement(),
        _chapter_02_problem(),
        _chapter_03_proposition(),
        _chapter_04_architecture(),
        _chapter_05_experience(),
        _chapter_06_capabilities(),
        _chapter_07_dx(),
        _chapter_08_self_hosting(),
        _chapter_08_invitation(),
        route_path="/",
        page_title="PyFront",
    )
