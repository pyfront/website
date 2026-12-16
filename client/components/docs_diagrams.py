"""Native monochrome `pyfront.svg` architectural diagrams for all `/docs` guides."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pyfront import svg as s

_FONT_SANS = '"Inter Tight", "Helvetica Neue", Arial, system-ui, sans-serif'
_FONT_MONO = '"JetBrains Mono", ui-monospace, "SF Mono", Menlo, Consolas, monospace'

_VOID = "#080808"
_SURFACE = "#111111"
_RAISED = "#181818"
_LINE_FAINT = "rgba(255,255,255,0.12)"
_LINE_MID = "rgba(255,255,255,0.24)"
_LINE_STRONG = "rgba(255,255,255,0.45)"
_FG_PRIMARY = "#FFFFFF"
_FG_BODY = "#E8E8E8"
_FG_MUTED = "#BDBDBD"
_FG_SUBTLE = "#8A8A8A"


def _frame(w: int, h: int, els: list[Any], aria_label: str) -> s.SVG:
    bg = s.Rect(0, 0, w, h, fill=_VOID, stroke=_LINE_FAINT, stroke_width=1)
    return s.SVG(
        bg,
        *els,
        width=w,
        height=h,
        view_box=f"0 0 {w} {h}",
        aria_label=aria_label,
        style={"width": "100%", "height": "auto", "display": "block"},
    )


def _box(
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: str = _SURFACE,
    stroke: str = _LINE_MID,
    stroke_width: float = 1.0,
    rx: float = 2,
) -> s.Rect:
    return s.Rect(x, y, w, h, rx=rx, fill=fill, stroke=stroke, stroke_width=stroke_width)


def _label(
    text: str,
    x: float,
    y: float,
    *,
    size: int = 12,
    fill: str = _FG_BODY,
    weight: str = "400",
    anchor: str = "start",
    mono: bool = False,
) -> s.Text:
    return s.Text(
        text,
        x=x,
        y=y,
        font_size=size,
        font_family=_FONT_MONO if mono else _FONT_SANS,
        font_weight=weight,
        text_anchor=anchor,
        fill=fill,
    )


def _pill(
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    *,
    inverted: bool = False,
    mono: bool = True,
) -> list[Any]:
    return [
        _box(
            x,
            y,
            w,
            h,
            fill=_FG_PRIMARY if inverted else _RAISED,
            stroke=_FG_PRIMARY if inverted else _LINE_MID,
            rx=2,
        ),
        _label(
            text,
            x + w / 2,
            y + h / 2 + 4,
            size=11,
            weight="600" if inverted else "500",
            fill=_VOID if inverted else _FG_BODY,
            anchor="middle",
            mono=mono,
        ),
    ]


def _arrow_r(x1: float, y: float, x2: float, *, stroke: str = _FG_PRIMARY, dashed: bool = False) -> list[Any]:
    kw: dict[str, Any] = {"stroke": stroke, "stroke_width": 1.3}
    if dashed:
        kw["stroke_dasharray"] = "4 4"
    return [
        s.Line(x1, y, x2 - 6, y, **kw),
        s.Polygon(points=((x2, y), (x2 - 8, y - 4), (x2 - 8, y + 4)), fill=stroke),
    ]


def _arrow_l(x1: float, y: float, x2: float, *, stroke: str = _FG_MUTED, dashed: bool = False) -> list[Any]:
    kw: dict[str, Any] = {"stroke": stroke, "stroke_width": 1.3}
    if dashed:
        kw["stroke_dasharray"] = "4 4"
    return [
        s.Line(x1, y, x2 + 6, y, **kw),
        s.Polygon(points=((x2, y), (x2 + 8, y - 4), (x2 + 8, y + 4)), fill=stroke),
    ]


def _arrow_d(x: float, y1: float, y2: float, *, stroke: str = _FG_PRIMARY, dashed: bool = False) -> list[Any]:
    kw: dict[str, Any] = {"stroke": stroke, "stroke_width": 1.3}
    if dashed:
        kw["stroke_dasharray"] = "4 4"
    return [
        s.Line(x, y1, x, y2 - 6, **kw),
        s.Polygon(points=((x, y2), (x - 4, y2 - 8), (x + 4, y2 - 8)), fill=stroke),
    ]


# 01 · /docs/installation
def _diagram_two_runtimes() -> s.SVG:
    els: list[Any] = [
        # Trust boundary dashed divider
        s.Line(380, 18, 380, 212, stroke=_LINE_MID, stroke_width=1.2, stroke_dasharray="5 5"),
        _box(322, 100, 116, 22, fill=_VOID, stroke=_LINE_FAINT, rx=2),
        _label("AST BOUNDARY", 380, 115, size=10, fill=_FG_SUBTLE, anchor="middle", mono=True),
        # Browser Worker Card
        _box(24, 24, 316, 152, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("BROWSER TAB · WASM WORKER", 40, 46, size=10, fill=_FG_SUBTLE, weight="600", mono=True),
        _label("Pyodide 314.0.8 (CPython 3.14.2)", 40, 68, size=13, fill=_FG_PRIMARY, weight="600"),
        s.Line(40, 80, 324, 80, stroke=_LINE_FAINT, stroke_width=1),
        _label("@app.page('/') & client/ modules", 40, 102, size=11, fill=_FG_BODY, mono=True),
        _label("UI VNodes, pf.state, SPA Router", 40, 124, size=11, fill=_FG_MUTED, mono=True),
        _label("2D Canvas, Native SVG, Three.js 3D", 40, 146, size=11, fill=_FG_MUTED, mono=True),
        # Host Server Card
        _box(420, 24, 316, 152, fill=_SURFACE, stroke=_LINE_MID),
        _label("SERVER · HOST CPYTHON ASGI", 436, 46, size=10, fill=_FG_SUBTLE, weight="600", mono=True),
        _label("Starlette + Uvicorn Backend", 436, 68, size=13, fill=_FG_PRIMARY, weight="600"),
        s.Line(436, 80, 720, 80, stroke=_LINE_FAINT, stroke_width=1),
        _label("app.py (@app.server / @app.upload)", 436, 102, size=11, fill=_FG_BODY, mono=True),
        _label("PostgreSQL, PyTorch, Disk Files", 436, 124, size=11, fill=_FG_MUTED, mono=True),
        _label("Host API Secrets (Never Bundled)", 436, 146, size=11, fill=_FG_MUTED, mono=True),
        # Bottom RPC channel
        s.Line(182, 176, 182, 224, stroke=_FG_PRIMARY, stroke_width=1.2),
        s.Line(578, 176, 578, 224, stroke=_FG_PRIMARY, stroke_width=1.2),
        s.Line(182, 224, 578, 224, stroke=_FG_PRIMARY, stroke_width=1.2),
        s.Polygon(points=((578, 224), (568, 220), (568, 228)), fill=_FG_PRIMARY),
        s.Polygon(points=((182, 224), (192, 220), (192, 228)), fill=_FG_PRIMARY),
        _box(245, 210, 270, 28, fill=_RAISED, stroke=_FG_PRIMARY),
        _label("await pf.rpc(...) · WebSocket /_pyfront/rpc", 380, 228, size=11, fill=_FG_PRIMARY, anchor="middle", mono=True),
    ]
    return _frame(760, 258, els, "Two PyFront Python runtimes connected over WebSocket RPC")


# 02 · /docs/quickstart
def _diagram_project_tree() -> s.SVG:
    rows = [
        (40, 58, "app.py", "HOST CPYTHON", "ASGI entrypoint, @app.server, @app.upload", False),
        (40, 94, "pyfront.toml", "CONFIG", "client_entry, pyodide 314.0.8, three = true", False),
        (40, 130, "pyfront.lock.json", "LOCKFILE", "Pinned pure-Python browser dependencies", False),
        (40, 166, "assets/", "STATIC /assets", "Served read-only (.png, .svg, .glb, .json)", False),
        (40, 204, "client/", "USER_CLIENT", "No __init__.py — PyFront sibling root", True),
        (78, 240, "main.py", "ENTRY", "home() returning pf.Router or pf.Page", False),
        (78, 272, "theme/tokens.py", "DESIGN TOKENS", "Shared monochrome palette, spacing, type scale", False),
        (78, 304, "components/", "REUSABLE UI", "Header, footer, CodeBlock, tables, diagrams", False),
        (78, 336, "pages/", "ROUTES", "Pure-Python routes mounted in Worker MEMFS", False),
    ]
    els: list[Any] = [
        _box(24, 18, 130, 26, fill=_FG_PRIMARY, stroke=_FG_PRIMARY),
        _label("my-site/", 89, 35, size=12, fill=_VOID, weight="600", anchor="middle", mono=True),
        # Main trunk vertical line
        s.Line(42, 44, 42, 204, stroke=_LINE_MID, stroke_width=1.2),
        # Client sub-trunk vertical line
        s.Line(80, 220, 80, 336, stroke=_LINE_MID, stroke_width=1.2),
    ]
    for x, y, name, tag, desc, invert in rows:
        trunk_x = 42 if x == 40 else 80
        els.append(s.Line(trunk_x, y + 8, x + 16, y + 8, stroke=_LINE_MID, stroke_width=1.2))
        name_w = 152 if x == 40 else 138
        els.append(_box(x + 16, y - 5, name_w, 24, fill=_FG_PRIMARY if invert else _SURFACE, stroke=_FG_PRIMARY if invert else _LINE_STRONG))
        els.append(_label(name, x + 26, y + 11, size=11, fill=_VOID if invert else _FG_PRIMARY, weight="600", mono=True))
        badge_x = x + 16 + name_w + 10
        els.extend(_pill(badge_x, y - 4, 108, 22, tag, inverted=False))
        els.append(_label(desc, badge_x + 120, y + 11, size=11, fill=_FG_MUTED))
    return _frame(760, 374, els, "PyFront modular client/ and host server project layout")


# 03 · /docs/runtime
def _diagram_boot_sequence() -> s.SVG:
    els: list[Any] = [
        # Stage 1: Initial HTML shell
        _box(24, 20, 712, 54, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("GET /  ->  45.07 ms First Paint", 40, 41, size=12, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("HTML5 Shell (#pf-root + #pf-shell-loader)", 40, 59, size=11, fill=_FG_MUTED),
        *_pill(362, 34, 88, 24, "downloading"),
        *_arrow_r(450, 46, 466, stroke=_FG_SUBTLE),
        *_pill(466, 34, 88, 24, "initializing"),
        *_arrow_r(554, 46, 570, stroke=_FG_SUBTLE),
        *_pill(570, 34, 72, 24, "ready", inverted=True),
        # Branch arrows down
        *_arrow_d(200, 74, 104, stroke=_FG_MUTED),
        *_arrow_d(560, 74, 104, stroke=_FG_PRIMARY),
        # Cold Boot vs Warm Snapshot
        _box(24, 104, 344, 78, fill=_SURFACE, stroke=_LINE_MID),
        _label("COLD FIRST VISIT (~4.9–5.8s)", 40, 126, size=10, fill=_FG_SUBTLE, weight="600", mono=True),
        _label("Boot Pyodide 314.0.8 WASM & CPython 3.14.2", 40, 146, size=12, fill=_FG_BODY),
        _label("Serialize PF_SNAP_V1 snapshot into IndexedDB", 40, 166, size=11, fill=_FG_MUTED, mono=True),
        _box(392, 104, 344, 78, fill=_RAISED, stroke=_FG_PRIMARY),
        _label("WARM REPEAT VISIT (PF_SNAP_V1)", 408, 126, size=10, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("Restore heap snapshot directly from IndexedDB", 408, 146, size=12, fill=_FG_PRIMARY),
        _label("QuotaExceededError caught cleanly -> cold fallback", 408, 166, size=11, fill=_FG_MUTED, mono=True),
        # Converge to steady state
        s.Line(200, 182, 200, 198, stroke=_LINE_MID, stroke_width=1.2),
        s.Line(560, 182, 560, 198, stroke=_FG_PRIMARY, stroke_width=1.2),
        s.Line(200, 198, 560, 198, stroke=_LINE_MID, stroke_width=1.2),
        *_arrow_d(380, 198, 220, stroke=_FG_PRIMARY),
        # Steady state bar
        _box(24, 220, 712, 62, fill=_SURFACE, stroke=_FG_PRIMARY),
        _label("STEADY-STATE CLICKS · 16.6 ms rAF PATCH", 40, 244, size=11, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("#pf-root single delegated listener  ->  Worker  ->  batched textContent patches", 40, 265, size=12, fill=_FG_BODY),
        *_pill(598, 238, 122, 26, "0 PyProxy Leaks", inverted=True),
    ]
    return _frame(760, 304, els, "Cold boot, IndexedDB warm snapshot, and rAF steady-state loop")


# 04 · /docs/components
def _diagram_vnode_pipeline() -> s.SVG:
    els: list[Any] = [
        _box(40, 20, 680, 56, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("01 · AUTHOR PYTHON UI", 58, 42, size=10, fill=_FG_SUBTLE, mono=True),
        _label("@pf.component def Card(...) -> pf.VNode", 58, 62, size=13, fill=_FG_PRIMARY, weight="600", mono=True),
        *_pill(500, 36, 202, 24, "Pure VNode tree (no HTML)", inverted=False),
        *_arrow_d(380, 76, 108, stroke=_FG_PRIMARY),
        _box(40, 108, 680, 56, fill=_RAISED, stroke=_LINE_MID),
        _label("02 · DIFF & SUBSCRIBE (WORKER)", 58, 130, size=10, fill=_FG_SUBTLE, mono=True),
        _label("RuntimeRenderer.mount + Effect Prop Watchers", 58, 150, size=13, fill=_FG_BODY, weight="600"),
        *_pill(500, 124, 202, 24, "Surgical patch list (JSON)", inverted=False),
        # Dashed boundary label
        s.Line(40, 184, 720, 184, stroke=_LINE_MID, stroke_dasharray="4 4"),
        _box(282, 173, 196, 22, fill=_VOID, stroke=_LINE_FAINT),
        _label("postMessage Worker Boundary", 380, 188, size=10, fill=_FG_SUBTLE, anchor="middle", mono=True),
        *_arrow_d(380, 195, 218, stroke=_FG_PRIMARY),
        _box(40, 218, 680, 56, fill=_FG_PRIMARY, stroke=_FG_PRIMARY),
        _label("03 · MAIN-THREAD DOM BRIDGE (bridge/main.js)", 58, 240, size=10, fill="#333333", weight="600", mono=True),
        _label("Applies rAF DOM mutations (textContent only) + #pf-root Delegation", 58, 260, size=12, fill=_VOID, weight="600"),
    ]
    return _frame(760, 294, els, "Python VNode tree to browser DOM pipeline")


# 05 · /docs/reactivity
def _diagram_signal_graph() -> s.SVG:
    els: list[Any] = [
        _box(240, 22, 280, 44, fill=_FG_PRIMARY, stroke=_FG_PRIMARY),
        _label("count = pf.state(0)", 380, 48, size=13, fill=_VOID, weight="600", anchor="middle", mono=True),
        # Split lines
        s.Line(310, 66, 175, 114, stroke=_FG_PRIMARY, stroke_width=1.3),
        s.Line(450, 66, 565, 114, stroke=_FG_PRIMARY, stroke_width=1.3),
        s.Polygon(points=((175, 114), (180, 104), (187, 110)), fill=_FG_PRIMARY),
        s.Polygon(points=((565, 114), (553, 110), (560, 104)), fill=_FG_PRIMARY),
        _label(".value", 224, 88, size=11, fill=_FG_SUBTLE, mono=True),
        _label(".value", 514, 88, size=11, fill=_FG_SUBTLE, mono=True),
        # Left leaf Text node
        _box(44, 114, 262, 54, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("TEXT NODE WATCHER", 60, 134, size=10, fill=_FG_SUBTLE, mono=True),
        _label("pf.Text(lambda: count.value)", 60, 154, size=12, fill=_FG_PRIMARY, mono=True),
        # Right Computed node
        _box(410, 114, 314, 54, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("MEMOIZED COMPUTED SIGNAL", 426, 134, size=10, fill=_FG_SUBTLE, mono=True),
        _label("doubled = pf.computed(lambda: count.value*2)", 426, 154, size=11, fill=_FG_PRIMARY, mono=True),
        *_arrow_d(567, 168, 200, stroke=_FG_PRIMARY),
        _box(410, 200, 314, 44, fill=_RAISED, stroke=_LINE_MID),
        _label("pf.Text(lambda: doubled.value)", 567, 226, size=12, fill=_FG_BODY, anchor="middle", mono=True),
        # Bottom footer summary
        _box(44, 200, 336, 44, fill=_VOID, stroke=_LINE_FAINT),
        _label("on_click reads count.peek() -> NO loop!", 60, 220, size=11, fill=_FG_BODY, mono=True),
        _label("Patches ONLY those two Text nodes per rAF.", 60, 236, size=11, fill=_FG_SUBTLE),
    ]
    return _frame(760, 268, els, "Fine-grained signal subscription DAG")


# 06 · /docs/routing
def _diagram_routing_flows() -> s.SVG:
    els: list[Any] = [
        # Flow A: Deep Link
        _label("A · DIRECT URL / BROWSER REFRESH (/docs/routing)", 24, 28, size=10, fill=_FG_SUBTLE, weight="600", mono=True),
        _box(24, 38, 160, 44, fill=_SURFACE, stroke=_LINE_MID),
        _label("GET /docs/routing", 104, 64, size=11, fill=_FG_BODY, anchor="middle", mono=True),
        *_arrow_r(184, 60, 212, stroke=_FG_MUTED),
        _box(212, 38, 150, 44, fill=_SURFACE, stroke=_LINE_MID),
        _label("ASGI HTML Shell", 287, 64, size=11, fill=_FG_BODY, anchor="middle", mono=True),
        *_arrow_r(362, 60, 390, stroke=_FG_MUTED),
        _box(390, 38, 150, 44, fill=_SURFACE, stroke=_LINE_MID),
        _label("Pyodide Boots", 465, 64, size=11, fill=_FG_BODY, anchor="middle", mono=True),
        *_arrow_r(540, 60, 568, stroke=_FG_MUTED),
        _box(568, 38, 168, 44, fill=_RAISED, stroke=_LINE_STRONG),
        _label("Mounts <Outlet />", 652, 64, size=11, fill=_FG_PRIMARY, anchor="middle", mono=True),
        s.Line(24, 108, 736, 108, stroke=_LINE_FAINT, stroke_dasharray="4 4"),
        # Flow B: SPA Click
        _label("B · IN-APP pf.Link CLICK (ZERO RUNTIME RELOAD)", 24, 134, size=10, fill=_FG_PRIMARY, weight="600", mono=True),
        _box(24, 144, 160, 48, fill=_SURFACE, stroke=_FG_PRIMARY),
        _label("pf.Link Click", 104, 166, size=12, fill=_FG_PRIMARY, weight="600", anchor="middle"),
        _label("to='/docs/routing'", 104, 182, size=10, fill=_FG_MUTED, anchor="middle", mono=True),
        *_arrow_r(184, 168, 212, stroke=_FG_PRIMARY),
        _box(212, 144, 150, 48, fill=_SURFACE, stroke=_FG_PRIMARY),
        _label("history.pushState", 287, 172, size=11, fill=_FG_PRIMARY, anchor="middle", mono=True),
        *_arrow_r(362, 168, 390, stroke=_FG_PRIMARY),
        _box(390, 144, 150, 48, fill=_SURFACE, stroke=_FG_PRIMARY),
        _label("Route Signal", 465, 172, size=11, fill=_FG_PRIMARY, anchor="middle", mono=True),
        *_arrow_r(540, 168, 568, stroke=_FG_PRIMARY),
        _box(568, 144, 168, 48, fill=_FG_PRIMARY, stroke=_FG_PRIMARY),
        _label("Swaps pf.Outlet() Only", 652, 166, size=11, fill=_VOID, weight="600", anchor="middle", mono=True),
        _label("Header & Worker stay live", 652, 182, size=10, fill="#333333", anchor="middle"),
    ]
    return _frame(760, 214, els, "Deep link boot vs in-app SPA navigation")


# 07 · /docs/forms
def _diagram_two_layer_validation() -> s.SVG:
    els: list[Any] = [
        _box(24, 24, 194, 52, fill=_SURFACE, stroke=_LINE_MID),
        _label("01 · USER INPUT", 40, 44, size=10, fill=_FG_SUBTLE, mono=True),
        _label("Input / Checkbox (ev.value)", 40, 62, size=11, fill=_FG_BODY, mono=True),
        *_arrow_r(218, 50, 248, stroke=_FG_PRIMARY),
        _box(248, 20, 250, 60, fill=_RAISED, stroke=_LINE_STRONG),
        _label("02 · FORMSTATE (BROWSER)", 264, 42, size=10, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("required, min_length, email_validator", 264, 62, size=11, fill=_FG_MUTED, mono=True),
        # Invalid branch down-right or left
        s.Line(373, 80, 373, 134, stroke=_LINE_MID, stroke_dasharray="4 4"),
        _box(24, 134, 316, 48, fill=_VOID, stroke=_LINE_MID),
        _label("INVALID -> Show field.error (Skip RPC)", 182, 162, size=11, fill=_FG_MUTED, anchor="middle", mono=True),
        s.Line(373, 134, 340, 158, stroke=_LINE_MID, stroke_dasharray="4 4"),
        # Valid branch -> Server
        *_arrow_r(498, 50, 536, stroke=_FG_PRIMARY),
        _label("Valid", 516, 42, size=10, fill=_FG_PRIMARY, anchor="middle", mono=True),
        s.Line(518, 12, 518, 196, stroke=_LINE_FAINT, stroke_dasharray="5 5"),
        _box(536, 20, 200, 162, fill=_FG_PRIMARY, stroke=_FG_PRIMARY),
        _label("03 · @app.server (CPYTHON)", 552, 44, size=10, fill="#333333", weight="600", mono=True),
        _label("await pf.rpc('submit_...')", 552, 70, size=11, fill=_VOID, weight="600", mono=True),
        s.Line(552, 84, 720, 84, stroke="rgba(0,0,0,0.18)", stroke_width=1),
        _label("Authoritative checks:", 552, 108, size=11, fill=_VOID, weight="600"),
        _label("• Session auth & rate limits", 552, 128, size=11, fill="#222222"),
        _label("• Length & type invariants", 552, 146, size=11, fill="#222222"),
        _label("• Database write safety", 552, 164, size=11, fill="#222222"),
    ]
    return _frame(760, 206, els, "Two-layer client UX validation and server authoritative validation")


# 08 · /docs/server-rpc
def _diagram_rpc_architecture() -> s.SVG:
    els: list[Any] = [
        # Trust boundary
        s.Line(370, 16, 370, 224, stroke=_LINE_MID, stroke_dasharray="5 5"),
        _box(286, 84, 168, 24, fill=_VOID, stroke=_LINE_FAINT),
        _label("WSS /_pyfront/rpc (v: 2)", 370, 100, size=10, fill=_FG_PRIMARY, anchor="middle", mono=True),
        # Client box
        _box(24, 34, 246, 158, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("PYODIDE WORKER UI", 40, 56, size=10, fill=_FG_SUBTLE, mono=True),
        _label("await pf.rpc('run_job', id=9)", 40, 86, size=11, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("async for c in pf.rpc_stream:", 40, 114, size=11, fill=_FG_MUTED, mono=True),
        _label("pf.use_query (TTL cache)", 40, 142, size=11, fill=_FG_MUTED, mono=True),
        _label("Handles PyFrontServerError", 40, 170, size=11, fill=_FG_SUBTLE),
        # Arrows across WS
        *_arrow_r(270, 62, 466, stroke=_FG_PRIMARY),
        *_arrow_l(466, 152, 270, stroke=_FG_MUTED, dashed=True),
        _label("JSON / Stream Chunks", 368, 170, size=10, fill=_FG_BODY, anchor="middle"),
        _label("debug=False hides trace", 368, 185, size=10, fill=_FG_SUBTLE, anchor="middle", mono=True),
        # Server pipeline card
        _box(466, 22, 270, 186, fill=_SURFACE, stroke=_FG_PRIMARY),
        _label("CPYTHON UVICORN ASGI", 482, 44, size=10, fill=_FG_PRIMARY, weight="600", mono=True),
        _box(482, 58, 238, 36, fill=_RAISED, stroke=_LINE_MID),
        _label("1. Origin Check + Session Token", 494, 80, size=11, fill=_FG_BODY, mono=True),
        _box(482, 104, 238, 36, fill=_RAISED, stroke=_LINE_MID),
        _label("2. Lookup @app.server + Session", 494, 126, size=11, fill=_FG_BODY, mono=True),
        _box(482, 150, 238, 36, fill=_RAISED, stroke=_LINE_MID),
        _label("3. sync -> anyio.to_thread.run_sync", 494, 172, size=11, fill=_FG_BODY, mono=True),
    ]
    return _frame(760, 234, els, "Authenticated WebSocket RPC and CPython session execution")


# 09 · /docs/browser-apis
def _diagram_file_upload_flow() -> s.SVG:
    els: list[Any] = [
        _box(24, 72, 210, 68, fill=_FG_PRIMARY, stroke=_FG_PRIMARY),
        _label("BROWSER PICKER / DROP", 40, 96, size=10, fill="#333333", weight="600", mono=True),
        _label("pf.browser.files.pick(...)", 40, 116, size=11, fill=_VOID, weight="600", mono=True),
        _label("Returns BrowserFile handles", 40, 132, size=10, fill="#333333"),
        # Fan out connectors
        s.Line(234, 106, 274, 106, stroke=_FG_PRIMARY, stroke_width=1.3),
        s.Line(274, 42, 274, 172, stroke=_FG_PRIMARY, stroke_width=1.3),
        *_arrow_r(274, 42, 314, stroke=_FG_MUTED),
        *_arrow_r(274, 106, 314, stroke=_FG_PRIMARY),
        *_arrow_r(274, 172, 314, stroke=_FG_PRIMARY),
        # Track 1
        _box(314, 20, 422, 44, fill=_SURFACE, stroke=_LINE_MID),
        _label("preview_url()", 330, 46, size=11, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("blob:... URL for UI (revoke_preview when done)", 444, 46, size=11, fill=_FG_MUTED),
        # Track 2
        _box(314, 84, 422, 44, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("read_bytes()", 330, 110, size=11, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("Transferable ArrayBuffer -> Pyodide Worker bytes", 444, 110, size=11, fill=_FG_BODY),
        # Track 3
        _box(314, 148, 422, 48, fill=_RAISED, stroke=_FG_PRIMARY),
        _label("file.upload()", 330, 170, size=11, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("POST /_pyfront/upload (%) -> @app.upload", 444, 170, size=11, fill=_FG_PRIMARY, mono=True),
        _label("Receives (filename, content, sha256, session)", 444, 187, size=10, fill=_FG_MUTED),
    ]
    return _frame(760, 218, els, "Zero-copy BrowserFile reads, previews, and @app.upload streaming")


# 10 · /docs/offline
def _diagram_self_hosted_pipeline() -> s.SVG:
    els: list[Any] = [
        # Stage 1
        _box(24, 28, 152, 104, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("01 · PREP HOST", 38, 50, size=10, fill=_FG_SUBTLE, mono=True),
        _label("pyfront setup", 38, 72, size=11, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("--all --project", 38, 90, size=11, fill=_FG_BODY, mono=True),
        _label("SHA-512 / SHA-256", 38, 116, size=10, fill=_FG_MUTED),
        *_arrow_r(176, 80, 206, stroke=_FG_PRIMARY),
        # Stage 2
        _box(206, 28, 176, 104, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("02 · LOCAL CACHE", 220, 50, size=10, fill=_FG_SUBTLE, mono=True),
        _label("./.pyfront/ & lock", 220, 72, size=11, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("Pyodide 314.0.8", 220, 92, size=10, fill=_FG_MUTED, mono=True),
        _label("Three.js + wheels", 220, 110, size=10, fill=_FG_MUTED, mono=True),
        *_arrow_r(382, 80, 412, stroke=_FG_PRIMARY),
        # Stage 3
        _box(412, 28, 162, 104, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("03 · YOUR ASGI", 426, 50, size=10, fill=_FG_SUBTLE, mono=True),
        _label("uvicorn app:app", 426, 72, size=11, fill=_FG_PRIMARY, weight="600", mono=True),
        _label("/_pyfront/pyodide", 426, 92, size=10, fill=_FG_MUTED, mono=True),
        _label("/_pyfront/three", 426, 110, size=10, fill=_FG_MUTED, mono=True),
        *_arrow_r(574, 80, 604, stroke=_FG_PRIMARY),
        # Stage 4
        _box(604, 28, 132, 104, fill=_FG_PRIMARY, stroke=_FG_PRIMARY),
        _label("04 · BROWSER", 618, 50, size=10, fill="#333333", weight="600", mono=True),
        _label("IndexedDB", 618, 74, size=13, fill=_VOID, weight="600"),
        _label("PF_SNAP_V1", 618, 94, size=11, fill=_VOID, weight="600", mono=True),
        _label("Zero CDNs", 618, 114, size=10, fill="#222222"),
        # Bottom verification bar
        _box(24, 152, 712, 34, fill=_RAISED, stroke=_LINE_FAINT),
        _label("Air-gap guard:  pyfront dev app:app --locked --offline   exits pre-bind if any digest or wheel is missing.", 380, 173, size=11, fill=_FG_BODY, anchor="middle", mono=True),
    ]
    return _frame(760, 206, els, "Four-stage self-hosted offline provisioning and IndexedDB snapshot flow")


# 11 · /docs/debugging
def _diagram_two_phase_debugging() -> s.SVG:
    els: list[Any] = [
        _box(24, 18, 712, 92, fill=_SURFACE, stroke=_LINE_STRONG),
        _label("STAGE 1 · TERMINAL PRE-FLIGHT (STRICTLY READ-ONLY BEFORE SERVER LAUNCH)", 40, 40, size=10, fill=_FG_PRIMARY, weight="600", mono=True),
        _box(40, 52, 210, 44, fill=_RAISED, stroke=_LINE_MID),
        _label("pyfront check app:app", 145, 72, size=11, fill=_FG_PRIMARY, weight="600", anchor="middle", mono=True),
        _label("AST boundary gate", 145, 88, size=10, fill=_FG_MUTED, anchor="middle"),
        _box(274, 52, 216, 44, fill=_RAISED, stroke=_LINE_MID),
        _label("pyfront doctor --target", 382, 72, size=11, fill=_FG_PRIMARY, weight="600", anchor="middle", mono=True),
        _label("7-layer environment audit", 382, 88, size=10, fill=_FG_MUTED, anchor="middle"),
        _box(514, 52, 206, 44, fill=_RAISED, stroke=_LINE_MID),
        _label("pyfront profile app:app", 617, 72, size=11, fill=_FG_PRIMARY, weight="600", anchor="middle", mono=True),
        _label("TTI, patches & heap MB", 617, 88, size=10, fill=_FG_MUTED, anchor="middle"),
        *_arrow_d(380, 110, 140, stroke=_FG_PRIMARY),
        _box(24, 140, 712, 96, fill=_SURFACE, stroke=_LINE_MID),
        _label("STAGE 2 · LIVE BROWSER WORKER EXECUTION", 40, 162, size=10, fill=_FG_SUBTLE, weight="600", mono=True),
        _box(40, 174, 210, 46, fill=_VOID, stroke=_LINE_MID),
        _label("debug=True (Local Dev)", 145, 194, size=11, fill=_FG_PRIMARY, anchor="middle", mono=True),
        _label("Tracebacks on #pf-runtime-banner", 145, 210, size=10, fill=_FG_MUTED, anchor="middle"),
        _box(274, 174, 216, 46, fill=_FG_PRIMARY, stroke=_FG_PRIMARY),
        _label("debug=False (Production)", 382, 194, size=11, fill=_VOID, weight="600", anchor="middle", mono=True),
        _label("Tracebacks hidden in server logs", 382, 210, size=10, fill="#333333", anchor="middle"),
        _box(514, 174, 206, 46, fill=_VOID, stroke=_LINE_MID),
        _label("pf.runtime_diagnostics()", 617, 194, size=11, fill=_FG_PRIMARY, anchor="middle", mono=True),
        _label("CPython 3.14.2 & snapshot hit", 617, 210, size=10, fill=_FG_MUTED, anchor="middle"),
    ]
    return _frame(760, 256, els, "Two-phase static pre-flight and live browser debugging architecture")


# 12 · /docs/deployment
def _diagram_deployment_topology() -> s.SVG:
    els: list[Any] = [
        _box(24, 72, 134, 68, fill=_SURFACE, stroke=_LINE_MID),
        _label("VISITOR TAB", 91, 96, size=10, fill=_FG_SUBTLE, anchor="middle", mono=True),
        _label("HTTPS / WSS", 91, 118, size=12, fill=_FG_PRIMARY, weight="600", anchor="middle"),
        *_arrow_r(158, 106, 196, stroke=_FG_PRIMARY),
        _box(196, 56, 152, 100, fill=_RAISED, stroke=_LINE_STRONG),
        _label("TLS PROXY", 272, 82, size=10, fill=_FG_PRIMARY, weight="600", anchor="middle", mono=True),
        _label("Caddy / Nginx", 272, 104, size=13, fill=_FG_PRIMARY, weight="600", anchor="middle"),
        _label("Forwards Upgrade,", 272, 126, size=10, fill=_FG_MUTED, anchor="middle"),
        _label("Host & Origin", 272, 142, size=10, fill=_FG_MUTED, anchor="middle"),
        # Split into 2 channels
        s.Line(348, 84, 384, 54, stroke=_FG_PRIMARY, stroke_width=1.3),
        *_arrow_r(384, 54, 488, stroke=_FG_PRIMARY),
        _label("/_pyfront/rpc (WSS)", 436, 44, size=10, fill=_FG_PRIMARY, anchor="middle", mono=True),
        s.Line(348, 128, 384, 158, stroke=_FG_MUTED, stroke_width=1.3),
        *_arrow_r(384, 158, 488, stroke=_FG_MUTED),
        _label("GET /, /_pyfront/*", 426, 178, size=10, fill=_FG_MUTED, anchor="middle", mono=True),
        _label("& /assets/*", 426, 192, size=10, fill=_FG_SUBTLE, anchor="middle", mono=True),
        # Uvicorn server card
        _box(488, 24, 248, 166, fill=_SURFACE, stroke=_FG_PRIMARY),
        _label("ASGI PROCESS", 612, 46, size=10, fill=_FG_SUBTLE, anchor="middle", mono=True),
        _label("uvicorn app:app.asgi_app", 612, 66, size=12, fill=_FG_PRIMARY, weight="600", anchor="middle", mono=True),
        _box(506, 82, 212, 40, fill=_RAISED, stroke=_LINE_MID),
        _label("@app.server + @app.upload", 612, 106, size=11, fill=_FG_BODY, anchor="middle", mono=True),
        _box(506, 134, 212, 40, fill=_RAISED, stroke=_LINE_MID),
        _label("./.pyfront/ + assets/ (CSP 'self')", 612, 158, size=11, fill=_FG_MUTED, anchor="middle", mono=True),
    ]
    return _frame(760, 214, els, "Production TLS reverse proxy and Uvicorn ASGI topology")


DOCS_DIAGRAMS: dict[str, Callable[[], s.SVG]] = {
    "two-runtimes": _diagram_two_runtimes,
    "project-tree": _diagram_project_tree,
    "boot-sequence": _diagram_boot_sequence,
    "vnode-pipeline": _diagram_vnode_pipeline,
    "signal-graph": _diagram_signal_graph,
    "routing-flows": _diagram_routing_flows,
    "two-layer-validation": _diagram_two_layer_validation,
    "rpc-architecture": _diagram_rpc_architecture,
    "file-upload-flow": _diagram_file_upload_flow,
    "self-hosted-pipeline": _diagram_self_hosted_pipeline,
    "two-phase-debugging": _diagram_two_phase_debugging,
    "deployment-topology": _diagram_deployment_topology,
}


def render_docs_diagram(diagram_id: str) -> s.SVG | None:
    """Return a monochrome native `pyfront.svg.SVG` diagram for `diagram_id`."""
    builder = DOCS_DIAGRAMS.get(diagram_id)
    return builder() if builder is not None else None
