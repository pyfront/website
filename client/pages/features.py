"""Features (/features) — Nine monochrome engineering chapters with sticky section index."""

from __future__ import annotations

import asyncio
import math

import pyfront as pf
from pyfront import graphics as pf_gfx
from pyfront import graphics3d as pf_3d
from pyfront import svg as pf_svg

from components.code_block import CodeBlock
from components.primitives import (
    AsymmetricRow,
    HairlineTable,
    MonoMeta,
    PageHeader,
    PrimaryButton,
    Rule,
    SecondaryButton,
    StatusDot,
    TextLink,
)
from components.shell import AppShell
from theme.tokens import COLORS, FONTS, SPACE, container_style, input_field_style, is_desktop, type_style, viewport_width


def features_page() -> pf.VNode:
    """Render all verified PyFront 0.1.0a1 subsystems cleanly without card walls."""
    diag = pf.runtime_diagnostics()
    diag_rows = [
        {"metric": "Implementation", "value": f"{diag['implementation']} {diag['python_version']}"},
        {"metric": "Platform", "value": str(diag["platform"])},
        {"metric": "Pyodide Version", "value": str(diag["pyodide_version"])},
        {"metric": "Snapshot Cache Hit", "value": str(diag["snapshot_hit"])},
        {"metric": "Execution Mode", "value": "Web Worker (MEMFS)"},
    ]

    # Chapter 2: Reactive list + counter
    items_source = [
        {"name": "Reactive Signals", "layer": "client", "detail": "State, Computed, Effect, batch"},
        {"name": "SPA Router", "layer": "client", "detail": "Nested layouts, typed params, guards"},
        {"name": "WebSocket RPC", "layer": "fullstack", "detail": "@app.server + async rpc_stream"},
        {"name": "2D Graphics", "layer": "graphics", "detail": "Retained SVG + Canvas + animate()"},
        {"name": "3D View3D", "layer": "graphics", "detail": "Self-hosted Three.js 0.187.0 PBR"},
        {"name": "Browser APIs", "layer": "client", "detail": "Storage, clipboard, files, observers"},
    ]
    filter_term = pf.state("", name="feat_filter")
    layer_filter = pf.state("all", name="feat_layer")
    filtered_items = pf.computed(
        lambda: [
            item
            for item in items_source
            if (layer_filter.value == "all" or item["layer"] == layer_filter.value)
            and (
                not filter_term.value.strip()
                or filter_term.value.strip().lower() in item["name"].lower()
                or filter_term.value.strip().lower() in item["detail"].lower()
            )
        ]
    )

    # Chapter 6: SVG + Canvas
    svg_radius = pf.state(36, name="feat_svg_radius")
    svg_orb = pf_svg.Circle(0, 0, svg_radius, fill="#FFFFFF", stroke="#8A8A8A", stroke_width=1.5)
    svg_demo = pf_svg.SVG(
        pf_svg.Rect(0, 0, 300, 200, fill="#080808", stroke="rgba(255,255,255,0.18)", stroke_width=1),
        pf_svg.Circle(150, 100, 70, fill="none", stroke="rgba(255,255,255,0.18)", stroke_width=1.2, stroke_dasharray="4 4"),
        pf_svg.Group(svg_orb, transform="translate(150, 100)"),
        pf_svg.Text(
            lambda: f"r = {svg_radius.value}px",
            x=150,
            y=182,
            fill="#BDBDBD",
            font_size=11,
            text_anchor="middle",
        ),
        width=300,
        height=200,
        view_box="0 0 300 200",
        test_id="features-svg-demo",
        style={"width": "100%", "max-width": "320px", "height": "auto", "display": "block"},
    )

    canvas_hit_msg = pf.state("Click any bar or node to test 2D Canvas hit geometry.", name="feat_canvas_hit")
    canvas_demo = pf_gfx.Canvas(
        width=480,
        height=210,
        background="#080808",
        responsive=True,
        test_id="features-canvas-demo",
        style={"border": "1px solid rgba(255,255,255,0.12)", "width": "100%"},
    )
    bar_grad = pf_gfx.LinearGradient(0, 0, 0, 140, stops=((0.0, "#FFFFFF"), (1.0, "#525252")))
    bar_specs = [("DOM", 92), ("SVG", 128), ("Canvas", 150), ("3D", 118), ("RPC", 140)]
    canvas_nodes: list[pf_gfx.Circle] = []
    for idx, (label, height_val) in enumerate(bar_specs):
        bx = 42 + idx * 86
        by = 175 - height_val
        bar = pf_gfx.Rect(
            bx,
            by,
            46,
            height_val,
            radius=0,
            fill=bar_grad,
            on_click=lambda ev, name=label, h=height_val: canvas_hit_msg.set(
                f"Hit Rect '{name}' (h={h}) at ({ev.x:.0f}, {ev.y:.0f})"
            ),
        )
        dot = pf_gfx.Circle(
            bx + 23,
            by - 12,
            5,
            fill="#FFFFFF",
            on_click=lambda ev, name=label: canvas_hit_msg.set(
                f"Hit Node '{name}' at ({ev.x:.0f}, {ev.y:.0f})"
            ),
        )
        lbl = pf_gfx.Text(label, bx + 23, 195, color="#BDBDBD", font_size=11, font_weight="600", align="center")
        canvas_nodes.append(dot)
        canvas_demo.add(bar, dot, lbl)

    # Chapter 7: 3D Monochrome Wireframe with Pause/Resume
    wireframe_3d = pf.state(True, name="feat_3d_wireframe")
    motion_3d = pf.state(True, name="feat_3d_autorotate")
    core_mat = pf_3d.StandardMaterial(color="#E8E8E8", metalness=0.65, roughness=0.28, wireframe=wireframe_3d)
    torus_mesh = pf_3d.Mesh(
        pf_3d.TorusGeometry(1.15, 0.36, radial_segments=22, tubular_segments=56),
        core_mat,
        name="pyfront-torus",
    )
    scene_3d = pf_3d.Scene(
        torus_mesh,
        pf_3d.AmbientLight("#FFFFFF", intensity=0.55),
        pf_3d.DirectionalLight("#FFFFFF", intensity=1.6, position=(4.0, 6.0, 5.0)),
        background="#080808",
    )
    orbit_ctrl = pf_3d.OrbitControls(auto_rotate=True, auto_rotate_speed=2.0, enable_damping=True)
    anim_3d = pf_3d.Animation3D(
        pf_3d.AnimationClip3D(
            "torus_spin",
            [pf_3d.KeyframeTrack3D(torus_mesh, "rotation", [(0.0, (0.2, 0.0, 0.0)), (4.0, (0.2, math.tau, 0.35)), (8.0, (0.2, math.tau * 2, 0.0))])],
        ),
        loop="repeat",
        auto_play=True,
    )
    view_3d = pf_3d.View3D(
        scene=scene_3d,
        camera=pf_3d.PerspectiveCamera(fov=45.0, position=(0.0, 1.4, 4.6)),
        controls=orbit_ctrl,
        animations=[anim_3d],
        width=540,
        height=320,
        responsive=True,
        test_id="features-view3d",
        style={"width": "100%", "height": "320px", "border": "1px solid rgba(255,255,255,0.12)"},
    )

    def _toggle_3d_motion() -> None:
        nxt = not motion_3d.peek()
        motion_3d.set(nxt)
        orbit_ctrl.auto_rotate = nxt
        if nxt:
            anim_3d.play()
        else:
            anim_3d.pause()

    # Chapter 8 & 9: Runtime RPC trace + streaming log
    rpc_trace = pf.state(None, name="feat_rpc_trace")
    stream_logs = pf.state([], name="feat_stream_logs")
    stream_progress = pf.state(0, name="feat_stream_progress")
    streaming = pf.state(False, name="feat_streaming")
    active_stream_handle: dict[str, object] = {"stream": None}

    async def _fetch_runtime_trace() -> None:
        try:
            rpc_trace.set(await pf.rpc("runtime_info"))
        except Exception as exc:  # noqa: BLE001
            pf.push_toast(f"RPC failed: {exc}", variant="danger")

    pf.on_mount(_fetch_runtime_trace)

    async def start_stream() -> None:
        if streaming.peek():
            return
        streaming.set(True)
        stream_logs.set([])
        stream_progress.set(0)
        stream = pf.rpc_stream("stream_build_log", project_name="pyfront-site")
        active_stream_handle["stream"] = stream
        try:
            async for chunk in stream:
                line = f"[{chunk['timestamp_utc']}] ({chunk['stage']}) {chunk['detail']}"
                stream_logs.update(lambda prev, ln=line: [*prev, ln])
                stream_progress.set(int(chunk.get("progress", 0)))
        except asyncio.CancelledError:
            pass
        except Exception as exc:  # noqa: BLE001
            pf.push_toast(f"Stream error: {exc}", variant="danger")
        finally:
            active_stream_handle["stream"] = None
            streaming.set(False)

    async def cancel_stream() -> None:
        st = active_stream_handle.get("stream")
        if st is not None:
            await st.cancel()  # type: ignore[attr-defined]
            pf.push_toast("Stream cancelled.", variant="info")

    chapters_index = (
        ("01", "Python in the browser", "f-runtime"),
        ("02", "Reactive rendering", "f-reactive"),
        ("03", "Component architecture", "f-tree"),
        ("04", "Routing", "f-routing"),
        ("05", "Browser APIs", "f-browser"),
        ("06", "SVG & Canvas", "f-graphics"),
        ("07", "3D & WebGL", "f-3d"),
        ("08", "CPython backend", "f-rpc"),
        ("09", "Streaming & RPC", "f-stream"),
    )

    def _chapter(num: str, cid: str, title: str, lead: str, body: pf.VNode) -> pf.VNode:
        return pf.CustomElement(
            "section",
            MonoMeta(f"{num} — {title.upper()}"),
            pf.Heading(title, level=2, style=lambda: type_style("h2", {"margin-top": SPACE[12]})),
            pf.Text(lead, style=lambda: type_style("body", {"color": COLORS["fg_muted"], "margin-top": SPACE[8], "max-width": "64ch"})),
            pf.CustomElement("div", body, style={"margin-top": SPACE[24]}),
            props={"id": cid},
            style={"padding": f"{SPACE[48]} 0", "border-bottom": f"1px solid {COLORS['line_faint']}"},
        )

    chapters_body = pf.Column(
        _chapter(
            "01",
            "f-runtime",
            "Python in the browser",
            "CPython compiled to WebAssembly boots off the main thread inside a Web Worker with IndexedDB snapshot caching.",
            HairlineTable([("metric", "RUNTIME METRIC"), ("value", "LIVE SESSION")], rows=diag_rows, test_id="features-diag-table"),
        ),
        _chapter(
            "02",
            "f-reactive",
            "Reactive rendering",
            "State changes compute diffs across subscribed lambdas and patch only affected DOM nodes via keyed For reconciliation.",
            pf.Column(
                pf.Row(
                    pf.Input(
                        placeholder="Filter capabilities...",
                        value=filter_term,
                        on_input=lambda ev: filter_term.set(ev.value or ""),
                        test_id="features-filter-input",
                        style=lambda: input_field_style(),
                    ),
                    pf.Select(
                        [("all", "All layers"), ("client", "Client"), ("fullstack", "Full-stack"), ("graphics", "Graphics")],
                        value=layer_filter,
                        on_change=lambda ev: layer_filter.set(str(ev.value or "all")),
                        test_id="features-layer-select",
                        style=lambda: input_field_style(),
                    ),
                    gap="sm",
                ),
                HairlineTable([("name", "CAPABILITY"), ("layer", "LAYER"), ("detail", "PRIMITIVES")], rows=filtered_items),
                gap="md",
                align="stretch",
            ),
        ),
        _chapter(
            "03",
            "f-tree",
            "Component architecture",
            "Python functions return pure VNode trees without separate JSX or template compilers.",
            AsymmetricRow(
                CodeBlock(
                    "pf.Page(\n    Header(),\n    pf.Column(\n        pf.Heading('Title', level=1),\n        pf.Text('Body text'),\n    ),\n)",
                    filename="tree.py",
                ),
                CodeBlock(
                    "Page\n├── Header\n└── Column\n    ├── Heading(level=1)\n    └── Text('Body text')",
                    language="bash",
                    filename="vnode_outline",
                    show_line_numbers=False,
                    copyable=False,
                ),
                split="6/6",
            ),
        ),
        _chapter(
            "04",
            "f-routing",
            "Routing",
            "Client History routing supports persistent Outlet shells, typed segments (`/docs/{section:str}`), and instant back/forward transitions.",
            pf.Column(
                pf.Row(
                    MonoMeta("ACTIVE URL"),
                    pf.Text(lambda: pf.browser.location.full_path, style={"font-family": FONTS["mono"], "color": COLORS["fg_primary"], "margin": "0"}),
                    gap="md",
                    align="center",
                    style={"border": f"1px solid {COLORS['line_strong']}", "padding": f"{SPACE[12]} {SPACE[16]}", "background-color": COLORS["bg_base"]},
                ),
                pf.Row(
                    SecondaryButton("Navigate /docs/routing", on_click=lambda: pf.navigate("/docs/routing")),
                    SecondaryButton("Navigate /examples", on_click=lambda: pf.navigate("/examples")),
                    gap="sm",
                    wrap=True,
                ),
                gap="md",
                align="stretch",
            ),
        ),
        _chapter(
            "05",
            "f-browser",
            "Browser APIs",
            "`pf.browser` bridges Worker-isolated DOM, storage, clipboard, resize, scroll, and intersection observers.",
            HairlineTable(
                [("api", "PYFRONT API"), ("live", "OBSERVED READOUT")],
                rows=lambda: [
                    {"api": "pf.browser.window_size()", "live": f"{viewport_width.value} px wide"},
                    {"api": "pf.browser.location.path", "live": pf.browser.location.path},
                    {"api": "pf.browser.document.theme", "live": pf.browser.document.theme},
                    {"api": "pf.browser.clipboard", "live": "async copy_text() / read_text()"},
                ],
            ),
        ),
        _chapter(
            "06",
            "f-graphics",
            "SVG & Canvas",
            "Compare declarative SVG vector nodes beside high-DPI GPU Canvas scene hit testing.",
            AsymmetricRow(
                pf.Column(
                    MonoMeta("RETAINED DOM · pyfront.svg"),
                    svg_demo,
                    pf.Row(
                        SecondaryButton("Radius 24", on_click=lambda: svg_radius.set(24), test_id="features-svg-small"),
                        SecondaryButton("Radius 46", on_click=lambda: svg_radius.set(46), test_id="features-svg-large"),
                        PrimaryButton("Pulse", on_click=lambda: pf.animate(svg_orb, duration=0.55, opacity=0.35, alternate=True, repeat=2).play()),
                        gap="xs",
                        wrap=True,
                    ),
                    gap="md",
                    align="stretch",
                ),
                pf.Column(
                    MonoMeta("IMMEDIATE SCENE · pyfront.graphics.Canvas"),
                    canvas_demo,
                    pf.Row(
                        pf.Text(lambda: canvas_hit_msg.value, style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_muted"], "margin": "0"}),
                        SecondaryButton(
                            "Animate Nodes",
                            on_click=lambda: [pf.animate(d, duration=0.45, delay=i * 0.06, ty=-14, alternate=True, repeat=2).play() for i, d in enumerate(canvas_nodes)],
                        ),
                        justify="between",
                        align="center",
                        wrap=True,
                        gap="sm",
                    ),
                    gap="md",
                    align="stretch",
                ),
                split="6/6",
            ),
        ),
        _chapter(
            "07",
            "f-3d",
            "3D & WebGL",
            "Self-hosted Three.js 0.187.0 loads lazily only when View3D mounts and provides full playback control.",
            pf.Column(
                view_3d,
                pf.Row(
                    SecondaryButton(
                        lambda: "Wireframe: ON" if wireframe_3d.value else "Wireframe: OFF",
                        on_click=wireframe_3d.toggle,
                        test_id="features-3d-wireframe",
                    ),
                    PrimaryButton(
                        lambda: "Pause Motion" if motion_3d.value else "Resume Motion",
                        on_click=_toggle_3d_motion,
                        test_id="features-3d-rotate",
                    ),
                    gap="sm",
                    wrap=True,
                ),
                gap="md",
                align="stretch",
            ),
        ),
        _chapter(
            "08",
            "f-rpc",
            "CPython backend",
            "Typed WebSocket RPC crosses into host CPython via `@app.server` with injected `Session` context.",
            pf.Column(
                pf.Show(
                    HairlineTable(
                        [("field", "RESPONSE FIELD"), ("val", "VALUE")],
                        rows=lambda: [{"field": k, "val": str(v)} for k, v in (rpc_trace.value or {}).items()],
                    ),
                    when=lambda: rpc_trace.value is not None,
                    fallback=MonoMeta("Querying @app.server('runtime_info')..."),
                ),
                SecondaryButton("Refresh RPC Trace", on_click=_fetch_runtime_trace, test_id="features-rpc-refresh"),
                gap="md",
                align="stretch",
            ),
        ),
        _chapter(
            "09",
            "f-stream",
            "Streaming & RPC",
            "Async generators decorated with `@app.server` stream timestamped chunks directly over `/_pyfront/rpc`.",
            pf.Column(
                pf.Row(
                    PrimaryButton(
                        lambda: "Streaming..." if streaming.value else "Start Stream",
                        disabled=streaming,
                        on_click=start_stream,
                        test_id="features-stream-btn",
                    ),
                    SecondaryButton(
                        "Cancel",
                        disabled=lambda: not streaming.value,
                        on_click=cancel_stream,
                    ),
                    gap="sm",
                ),
                pf.Progress(stream_progress, max=100, label=lambda: f"Progress: {stream_progress.value}%"),
                pf.CustomElement(
                    "div",
                    pf.Show(
                        pf.For(
                            stream_logs,
                            lambda ln, _i: pf.Text(ln, style={"font-family": FONTS["mono"], "font-size": "13px", "color": COLORS["fg_body"], "margin": "2px 0"}),
                            key_fn=lambda ln, i: f"{i}:{ln}",
                        ),
                        when=lambda: bool(stream_logs.value),
                        fallback=MonoMeta("Click Start Stream to observe live CPython generator chunks."),
                    ),
                    style={"background-color": COLORS["bg_base"], "border": f"1px solid {COLORS['line_faint']}", "padding": SPACE[16]},
                    test_id="features-stream-output",
                ),
                gap="md",
                align="stretch",
            ),
        ),
        gap="none",
        align="stretch",
        style={"min-width": "0"},
    )

    sidebar_index = pf.Column(
        MonoMeta("CHAPTERS"),
        Rule(),
        *[
            pf.VNode(
                type="Link",
                props={
                    "href": f"#{cid}",
                    "class_name": "pf-ext-link",
                    "style": {
                        "font-family": FONTS["display"],
                        "font-size": "14px",
                        "color": COLORS["fg_muted"],
                        "text-decoration": "none",
                        "min-height": "36px",
                        "display": "flex",
                        "align-items": "center",
                        "gap": SPACE[8],
                    },
                },
                children=(f"{num}  {title}",),
            )
            for num, title, cid in chapters_index
        ],
        gap="xs",
        align="stretch",
        style={"position": "sticky", "top": "80px"},
    )

    return AppShell(
        PageHeader(
            "02",
            "FEATURES",
            "Subsystems engineered in pure Python.",
            "Every chapter below inspects or executes live primitives in pyfront-web 0.1.0a1.",
            test_id="features-header",
        ),
        pf.CustomElement(
            "div",
            pf.Dynamic(
                lambda: AsymmetricRow(sidebar_index, chapters_body, split="3/9", collapse_below="lg", gap=SPACE[48])
                if is_desktop()
                else chapters_body
            ),
            style=lambda: container_style(extra={"padding-bottom": SPACE[96]}),
            test_id="features-root",
        ),
        route_path="/features",
    )
