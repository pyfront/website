"""Editorial SVG + live interactive diagrams (`PipelineLine` and `ArchitectureDiagram`)."""

from __future__ import annotations

from typing import Any

import pyfront as pf
from pyfront import svg as pf_svg

from components.code_block import CodeBlock
from components.primitives import MonoMeta, PrimaryButton, TextLink
from theme.tokens import COLORS, FONTS, SPACE, is_mobile

_PIPELINE_SNIPPET = """count = pf.state(1)
pf.Button(
    lambda: f"Count: {count.value}",
    on_click=lambda: count.set(count.peek() + 1),
)"""

_ARCH_LAYERS: tuple[dict[str, str], ...] = (
    {
        "id": "components",
        "zone": "BROWSER",
        "label": "Python components",
        "detail": "Pure-Python UI primitives build immutable VNode trees compiled by the client module loader.",
        "doc": "components",
    },
    {
        "id": "reactivity",
        "zone": "BROWSER",
        "label": "Reactive state",
        "detail": "Fine-grained `state`, `computed`, and `effect` track dependencies automatically at runtime.",
        "doc": "reactivity",
    },
    {
        "id": "vdom",
        "zone": "BROWSER",
        "label": "Virtual DOM",
        "detail": "RuntimeRenderer reconciles Python VNode diffs into surgical patch operations across the worker boundary.",
        "doc": "components",
    },
    {
        "id": "renderer",
        "zone": "BROWSER",
        "label": "Renderer",
        "detail": "The DOM bridge applies VNode patches cleanly onto host browser elements with zero client JS authoring.",
        "doc": "quickstart",
    },
    {
        "id": "surfaces",
        "zone": "BROWSER",
        "label": "DOM · SVG · Canvas · WebGL",
        "detail": "Dedicated pipelines drive HTML DOM, retained pyfront.svg, GPU 2D Canvas, and Three.js 0.187.0.",
        "doc": "graphics",
    },
    {
        "id": "pyodide",
        "zone": "BROWSER",
        "label": "Pyodide (WASM)",
        "detail": "CPython 3.14.2 compiled to WebAssembly boots off the main thread inside a Web Worker with IndexedDB caching.",
        "doc": "installation",
    },
    {
        "id": "asgi",
        "zone": "SERVER",
        "label": "ASGI app",
        "detail": "Starlette/Uvicorn serves the Pyodide bootstrap, security headers, static assets, and WebSocket transport.",
        "doc": "cli",
    },
    {
        "id": "cpython",
        "zone": "SERVER",
        "label": "CPython",
        "detail": "Host CPython 3.11+ executes privileged server handlers, session stores, and OS/database integrations.",
        "doc": "quickstart",
    },
    {
        "id": "streaming",
        "zone": "SERVER",
        "label": "Streaming",
        "detail": "Async generator endpoints stream progressive updates directly into browser signals via `pf.rpc_stream()`.",
        "doc": "server-rpc",
    },
    {
        "id": "rpc",
        "zone": "SERVER",
        "label": "RPC handlers",
        "detail": "`@app.server` endpoints validate arguments, inject `pf.Session`, and return structured responses over `/_pyfront/rpc`.",
        "doc": "server-rpc",
    },
)


def PipelineLine() -> pf.VNode:
    """Hero pipeline schematic: `SOURCE (.py) -> RUNTIME (Pyodide) -> VDOM -> DOM` with live counter."""
    live_count = pf.state(1, name="hero_pipeline_count")
    active_stage = pf.state(3, name="hero_pipeline_stage")

    def _trigger_pulse() -> None:
        live_count.set(live_count.peek() + 1)
        active_stage.set(0)
        pf.browser.set_timeout(120, lambda: active_stage.set(1))
        pf.browser.set_timeout(240, lambda: active_stage.set(2))
        pf.browser.set_timeout(360, lambda: active_stage.set(3))

    def _line_svg() -> pf_svg.SVG:
        stage = active_stage.value
        labels = ("SOURCE (.py)", "RUNTIME (Pyodide)", "VDOM", "DOM")
        xs = (40, 290, 560, 820)
        nodes: list[Any] = [
            pf_svg.Line(40, 24, 820, 24, stroke="rgba(255,255,255,0.22)", stroke_width=1.2)
        ]
        # Highlight traveled segment
        if stage > 0:
            nodes.append(
                pf_svg.Line(
                    40,
                    24,
                    xs[stage],
                    24,
                    stroke="#FFFFFF",
                    stroke_width=1.8,
                )
            )
        for idx, (x, lbl) in enumerate(zip(xs, labels, strict=True)):
            lit = idx <= stage
            nodes.append(
                pf_svg.Rect(
                    x - 5,
                    19,
                    10,
                    10,
                    fill="#FFFFFF" if idx == stage else ("#E8E8E8" if lit else "#080808"),
                    stroke="#FFFFFF",
                    stroke_width=1.4,
                )
            )
            nodes.append(
                pf_svg.Text(
                    lbl,
                    x=x,
                    y=48,
                    font_size=11,
                    text_anchor="start" if idx == 0 else ("end" if idx == 3 else "middle"),
                    fill="#FFFFFF" if idx == stage else "#8A8A8A",
                )
            )
        return pf_svg.SVG(
            *nodes,
            width=860,
            height=60,
            view_box="0 0 860 60",
            aria_label="Python source to Pyodide runtime, VDOM, and DOM pipeline",
            style={"width": "100%", "height": "auto", "display": "block"},
        )

    left_pane = pf.Column(
        MonoMeta("01 / PYTHON SOURCE"),
        CodeBlock(
            _PIPELINE_SNIPPET,
            language="python",
            filename="counter.py",
            show_line_numbers=False,
            copyable=False,
            test_id="hero-pipeline-code",
        ),
        gap="xs",
        align="stretch",
        style={"min-width": "0"},
    )

    right_pane = pf.Column(
        MonoMeta("04 / LIVE RENDERED DOM"),
        pf.Column(
            pf.Text(
                lambda: f"Signal state = {live_count.value}",
                style={"font-family": FONTS["mono"], "font-size": "13px", "color": COLORS["fg_body"], "margin": "0"},
                test_id="hero-pipeline-readout",
            ),
            PrimaryButton(
                lambda: f"Count: {live_count.value}",
                on_click=_trigger_pulse,
                test_id="hero-pipeline-btn",
            ),
            gap="sm",
            align="stretch",
            style={
                "background-color": COLORS["bg_base"],
                "border": f"1px solid {COLORS['line_faint']}",
                "padding": SPACE[16],
            },
        ),
        gap="xs",
        align="stretch",
        style={"min-width": "0"},
    )

    top_grid = pf.CustomElement(
        "div",
        left_pane,
        right_pane,
        style=lambda: {
            "display": "grid",
            "grid-template-columns": "minmax(0, 1fr)" if is_mobile() else "minmax(0, 7fr) minmax(0, 5fr)",
            "gap": SPACE[24],
            "align-items": "end",
            "width": "100%",
        },
    )

    return pf.Column(
        top_grid,
        pf.Dynamic(_line_svg),
        gap="md",
        align="stretch",
        style={"width": "100%", "min-width": "0"},
        test_id="hero-pipeline",
    )


def ArchitectureDiagram() -> pf.VNode:
    """Architectural drawing splitting BROWSER and SERVER across NETWORK BOUNDARY."""
    selected_id = pf.state("vdom", name="arch_layer_id")

    def _active_layer() -> dict[str, str]:
        return next((item for item in _ARCH_LAYERS if item["id"] == selected_id.value), _ARCH_LAYERS[0])

    def _desktop_svg() -> pf_svg.SVG:
        sel = selected_id.value
        browser_layers = [l for l in _ARCH_LAYERS if l["zone"] == "BROWSER"]
        server_layers = [l for l in _ARCH_LAYERS if l["zone"] == "SERVER"]
        els: list[Any] = [
            pf_svg.Rect(0, 0, 960, 410, fill="#080808", stroke="rgba(255,255,255,0.12)", stroke_width=1),
            pf_svg.Text("BROWSER (CLIENT WORKER)", x=36, y=34, font_size=11, fill="#8A8A8A"),
            pf_svg.Text("SERVER (CPYTHON ASGI)", x=596, y=34, font_size=11, fill="#8A8A8A"),
            # Vertical dashed network boundary
            pf_svg.Line(480, 20, 480, 390, stroke="rgba(255,255,255,0.28)", stroke_width=1.2, stroke_dasharray="5 5"),
            pf_svg.Rect(408, 184, 144, 24, fill="#080808"),
            pf_svg.Text("NETWORK BOUNDARY", x=480, y=200, font_size=10, text_anchor="middle", fill="#BDBDBD"),
            # Wire connectors across network boundary
            pf_svg.Line(400, 128, 560, 128, stroke="#FFFFFF", stroke_width=1.2),
            pf_svg.Text("WebSocket RPC", x=480, y=120, font_size=10, text_anchor="middle", fill="#E8E8E8"),
            pf_svg.Line(400, 278, 560, 278, stroke="rgba(255,255,255,0.5)", stroke_width=1.2),
            pf_svg.Text("HTTP / streaming", x=480, y=270, font_size=10, text_anchor="middle", fill="#BDBDBD"),
        ]

        for idx, layer in enumerate(browser_layers):
            y = 54 + idx * 54
            is_sel = layer["id"] == sel
            els.append(
                pf_svg.Rect(
                    36,
                    y,
                    364,
                    44,
                    fill="#FFFFFF" if is_sel else "#111111",
                    stroke="#FFFFFF" if is_sel else "rgba(255,255,255,0.18)",
                    stroke_width=1.2,
                )
            )
            els.append(
                pf_svg.Text(
                    layer["label"],
                    x=52,
                    y=y + 27,
                    font_size=13,
                    font_weight="600" if is_sel else "400",
                    fill="#080808" if is_sel else "#E8E8E8",
                )
            )

        for idx, layer in enumerate(server_layers):
            y = 84 + idx * 68
            is_sel = layer["id"] == sel
            els.append(
                pf_svg.Rect(
                    560,
                    y,
                    364,
                    50,
                    fill="#FFFFFF" if is_sel else "#111111",
                    stroke="#FFFFFF" if is_sel else "rgba(255,255,255,0.18)",
                    stroke_width=1.2,
                )
            )
            els.append(
                pf_svg.Text(
                    layer["label"],
                    x=576,
                    y=y + 30,
                    font_size=13,
                    font_weight="600" if is_sel else "400",
                    fill="#080808" if is_sel else "#E8E8E8",
                )
            )

        return pf_svg.SVG(
            *els,
            width=960,
            height=410,
            view_box="0 0 960 410",
            aria_label="PyFront architecture splitting browser Pyodide layers and CPython ASGI server layers",
            style={"width": "100%", "height": "auto", "display": "block"},
        )

    def _mobile_svg() -> pf_svg.SVG:
        sel = selected_id.value
        browser_layers = [l for l in _ARCH_LAYERS if l["zone"] == "BROWSER"]
        server_layers = [l for l in _ARCH_LAYERS if l["zone"] == "SERVER"]
        els: list[Any] = [
            pf_svg.Rect(0, 0, 340, 560, fill="#080808", stroke="rgba(255,255,255,0.12)", stroke_width=1),
            pf_svg.Text("BROWSER", x=18, y=26, font_size=11, fill="#8A8A8A"),
            pf_svg.Line(16, 304, 324, 304, stroke="rgba(255,255,255,0.3)", stroke_width=1.2, stroke_dasharray="5 4"),
            pf_svg.Text("NETWORK BOUNDARY · WS RPC / STREAM", x=170, y=322, font_size=10, text_anchor="middle", fill="#BDBDBD"),
            pf_svg.Text("SERVER", x=18, y=348, font_size=11, fill="#8A8A8A"),
        ]
        for idx, layer in enumerate(browser_layers):
            y = 38 + idx * 42
            is_sel = layer["id"] == sel
            els.append(pf_svg.Rect(18, y, 304, 36, fill="#FFFFFF" if is_sel else "#111111", stroke="#FFFFFF" if is_sel else "rgba(255,255,255,0.18)"))
            els.append(pf_svg.Text(layer["label"], x=30, y=y + 22, font_size=12, fill="#080808" if is_sel else "#E8E8E8"))
        for idx, layer in enumerate(server_layers):
            y = 362 + idx * 46
            is_sel = layer["id"] == sel
            els.append(pf_svg.Rect(18, y, 304, 38, fill="#FFFFFF" if is_sel else "#111111", stroke="#FFFFFF" if is_sel else "rgba(255,255,255,0.18)"))
            els.append(pf_svg.Text(layer["label"], x=30, y=y + 23, font_size=12, fill="#080808" if is_sel else "#E8E8E8"))
        return pf_svg.SVG(
            *els,
            width=340,
            height=560,
            view_box="0 0 340 560",
            aria_label="PyFront mobile vertical architecture diagram",
            style={"width": "100%", "height": "auto", "display": "block"},
        )

    layer_buttons = pf.Row(
        *[
            pf.Button(
                layer["label"],
                variant="ghost",
                on_click=lambda lid=layer["id"]: selected_id.set(lid),
                test_id=f"arch-select-{layer['id']}",
                style=lambda lid=layer["id"]: {
                    "background-color": COLORS["fg_primary"] if selected_id.value == lid else COLORS["bg_void"],
                    "color": "#000000" if selected_id.value == lid else COLORS["fg_muted"],
                    "border": f"1px solid {COLORS['fg_primary'] if selected_id.value == lid else COLORS['line_strong']}",
                    "border-radius": "2px",
                    "font-family": FONTS["mono"],
                    "font-size": "12px",
                    "min-height": "36px",
                    "padding": f"0 {SPACE[12]}",
                    "cursor": "pointer",
                },
            )
            for layer in _ARCH_LAYERS
        ],
        gap="xs",
        wrap=True,
    )

    caption_bar = pf.Row(
        pf.Column(
            MonoMeta(lambda: f"{_active_layer()['zone']} · {_active_layer()['label']}"),
            pf.Text(
                lambda: _active_layer()["detail"],
                style={"color": COLORS["fg_body"], "font-size": "15px", "line-height": "1.6", "margin": "0"},
            ),
            gap="xs",
            align="stretch",
            style={"flex": "1", "min-width": "0"},
        ),
        pf.Dynamic(
            lambda: TextLink(
                f"Docs: {_active_layer()['doc']}",
                to=f"/docs/{_active_layer()['doc']}",
                test_id="arch-doc-link",
            )
        ),
        justify="between",
        align="center",
        wrap=True,
        gap="md",
        style={
            "background-color": COLORS["bg_void"],
            "border": f"1px solid {COLORS['line_faint']}",
            "padding": SPACE[24],
        },
        test_id="arch-inspector",
    )

    return pf.Column(
        layer_buttons,
        pf.Dynamic(lambda: _mobile_svg() if is_mobile() else _desktop_svg()),
        caption_bar,
        gap="md",
        align="stretch",
        style={"width": "100%", "min-width": "0"},
    )
