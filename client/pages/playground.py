"""Playground (`/playground`) — Full-viewport developer IDE running real Pyodide execution."""

from __future__ import annotations

import sys

import pyfront as pf

from components.primitives import (
    MonoMeta,
    PrimaryButton,
    SecondaryButton,
    StatusDot,
    TabsBar,
)
from components.runner import run_python_snippet
from components.shell import AppShell
from theme.tokens import (
    COLORS,
    FONTS,
    SPACE,
    input_field_style,
    is_desktop,
)

PRESETS: dict[str, dict[str, str]] = {
    "reactive": {
        "label": "Reactive UI",
        "code": """# Return a PyFront VNode from `render()` to render live DOM UI
def render():
    count = pf.state(4)
    step = pf.state(2)

    return pf.Column(
        pf.Heading("Pyodide Reactive Counter", level=3, style={"color": "#FFFFFF", "margin": "0"}),
        pf.Text(
            lambda: f"count = {count.value}  |  step = {step.value}  |  square = {count.value ** 2}",
            style={"font-family": "monospace", "color": "#BDBDBD"},
        ),
        pf.Row(
            pf.Button("+ Step", on_click=lambda: count.set(count.peek() + step.peek())),
            pf.Button("- Step", variant="secondary", on_click=lambda: count.set(count.peek() - step.peek())),
            pf.Button("Reset", variant="secondary", on_click=lambda: count.set(0)),
            gap="sm",
            wrap=True,
        ),
        gap="md",
    )
""",
    },
    "svg": {
        "label": "SVG Geometry",
        "code": """# Return a native pyfront.svg.SVG element from `render()`
def render():
    rings = []
    for idx in range(16):
        angle = (math.tau / 16) * idx
        cx = 180 + math.cos(angle) * 62
        cy = 110 + math.sin(angle) * 62
        rings.append(
            svg.Circle(cx, cy, 24, fill="none", stroke="#E8E8E8", stroke_width=1.1)
        )

    return svg.SVG(
        svg.Rect(0, 0, 360, 220, fill="#080808", stroke="rgba(255,255,255,0.18)"),
        *rings,
        svg.Circle(180, 110, 18, fill="#FFFFFF"),
        width=360,
        height=220,
        view_box="0 0 360 220",
        style={"width": "100%", "max-width": "360px", "height": "auto", "display": "block"},
    )
""",
    },
    "canvas": {
        "label": "2D Canvas",
        "code": """# Build a 2D Canvas scene with pyfront.graphics and display(canvas)
def render():
    c = graphics.Canvas(width=420, height=200, background="#080808", responsive=True)
    points = []
    for x in range(16, 405, 10):
        y = 100 + math.sin(x * 0.042) * 58 * math.cos(x * 0.011)
        points.append((x, y))
        c.add(graphics.Circle(x, y, 2.4, fill="#FFFFFF"))
    c.add(graphics.Polyline(points, stroke="#BDBDBD", stroke_width=1.6))
    c.add(graphics.Text("Pyodide -> 2D Canvas", 16, 26, font_size=12, color="#BDBDBD"))
    return pf.display(c)
""",
    },
    "compute": {
        "label": "Pyodide Stdlib",
        "code": """# Runs standard-library math & statistics directly in Pyodide WebAssembly
samples = [round(math.sin(i * 0.4) * 50 + 50, 2) for i in range(12)]
print("module:", pf.__name__, "| count:", len(samples))
print("samples:", samples)
print("mean:", round(statistics.mean(samples), 3))
print("stdev:", round(statistics.stdev(samples), 3))
print("json:", json.dumps({"min": min(samples), "max": max(samples)}))
""",
    },
    "rpc": {
        "label": "CPython RPC",
        "code": """# Async entry `async def main()` crosses WebSocket RPC to native CPython
async def main():
    info = await pf.rpc("runtime_info")
    bench = await pf.rpc("benchmark_compute", limit=15000)
    print("Server runtime:", info["implementation"], info["python_version"])
    print("Server OS:", info["platform"])
    print("Primes <= 15,000:", bench["prime_count"], "in", bench["elapsed_ms"], "ms")
""",
    },
}


def playground_page() -> pf.VNode:
    """Developer workbench preserving real Pyodide execution, timing, and error tracebacks."""
    preset_id = pf.state("reactive", name="pg_preset")
    code_text = pf.state(PRESETS["reactive"]["code"], name="pg_code")
    stdout_text = pf.state("Ready. Execute Python inside the Pyodide Web Worker.", name="pg_stdout")
    error_text = pf.state("", name="pg_error")
    exec_ms = pf.state(None, name="pg_exec_ms")
    status_state = pf.state("ready", name="pg_status")  # ready | running | idle | error
    preview_vnode: pf.State[pf.VNode | None] = pf.state(None, name="pg_preview")
    right_tab = pf.state("preview", name="pg_right_tab")  # preview | console | errors
    mobile_pane = pf.state("editor", name="pg_mobile_pane")  # editor | output
    split_ratio = pf.state("50/50", name="pg_split")  # 40/60 | 50/50 | 60/40

    def select_preset(pid: str) -> None:
        if pid in PRESETS:
            preset_id.set(pid)
            code_text.set(PRESETS[pid]["code"])
            error_text.set("")
            status_state.set("ready")
            stdout_text.set(f"Loaded '{PRESETS[pid]['label']}'. Press Run Python.")
            preview_vnode.set(None)

    async def run_code() -> None:
        status_state.set("running")
        error_text.set("")
        res = await run_python_snippet(code_text.peek())
        exec_ms.set(res.elapsed_ms)
        stdout_text.set(res.stdout)
        preview_vnode.set(res.preview)
        if res.error:
            error_text.set(res.error)
            status_state.set("error")
            right_tab.set("errors")
        else:
            status_state.set("idle")
            if res.preview is None and right_tab.peek() == "errors":
                right_tab.set("console")
            elif res.preview is not None:
                right_tab.set("preview")
        if not is_desktop():
            mobile_pane.set("output")

    pf.on_mount(run_code)

    async def copy_editor() -> None:
        try:
            await pf.browser.clipboard.copy_text(code_text.peek())
            pf.push_toast("Code copied.", variant="success")
        except Exception:  # noqa: BLE001
            pf.push_toast("Clipboard unavailable.", variant="warning")

    def _line_numbers() -> pf.VNode:
        lines = max(16, code_text.value.count("\n") + 1)
        nums = "\n".join(str(i) for i in range(1, lines + 1))
        return pf.CustomElement(
            "pre",
            nums,
            props={"aria-hidden": "true"},
            style={
                "margin": "0",
                "padding": "12px 10px",
                "font-family": FONTS["mono"],
                "font-size": "13px",
                "line-height": "1.65",
                "color": COLORS["fg_decor"],
                "background-color": COLORS["bg_raised"],
                "border-right": f"1px solid {COLORS['line_faint']}",
                "text-align": "right",
                "user-select": "none",
                "flex-shrink": "0",
            },
        )

    preset_selector = pf.Row(
        *[
            pf.Button(
                meta["label"],
                variant="ghost",
                on_click=lambda k=key: select_preset(k),
                test_id=f"pg-preset-{key}",
                style=lambda k=key: {
                    "background-color": COLORS["fg_primary"] if preset_id.value == k else "transparent",
                    "color": "#000000" if preset_id.value == k else COLORS["fg_muted"],
                    "border": f"1px solid {COLORS['fg_primary'] if preset_id.value == k else COLORS['line_strong']}",
                    "border-radius": "2px",
                    "font-family": FONTS["mono"],
                    "font-size": "11px",
                    "letter-spacing": "0.04em",
                    "min-height": "36px",
                    "padding": f"0 {SPACE[12]}",
                    "cursor": "pointer",
                },
            )
            for key, meta in PRESETS.items()
        ],
        gap="xs",
        wrap=True,
    )

    toolbar = pf.Row(
        pf.Row(
            PrimaryButton(
                lambda: "Running..." if status_state.value == "running" else "▶ Run",
                on_click=run_code,
                disabled=lambda: status_state.value == "running",
                test_id="pg-run-btn",
                style={"min-height": "38px", "padding": f"0 {SPACE[16]}"},
            ),
            SecondaryButton(
                "Reset",
                on_click=lambda: select_preset(preset_id.peek()),
                test_id="pg-reset-btn",
                style={"min-height": "38px", "padding": f"0 {SPACE[16]}"},
            ),
            SecondaryButton(
                "Copy",
                on_click=copy_editor,
                test_id="pg-copy-btn",
                style={"min-height": "38px", "padding": f"0 {SPACE[16]}"},
            ),
            gap="xs",
            wrap=True,
        ),
        preset_selector,
        pf.Dynamic(
            lambda: StatusDot(
                "err" if status_state.value == "error" else "ok",
                label=f"{status_state.value} · Pyodide 314.0.8",
            )
        ),
        justify="between",
        align="center",
        wrap=True,
        gap="md",
        style={
            "padding": f"{SPACE[12]} {SPACE[24]}",
            "background-color": COLORS["bg_base"],
            "border-bottom": f"1px solid {COLORS['line_faint']}",
        },
        test_id="pg-toolbar",
    )

    editor_pane = pf.Column(
        pf.Row(
            MonoMeta("app.py", muted=True),
            MonoMeta("PYODIDE WORKER SANDBOX"),
            justify="between",
            align="center",
            style={
                "padding": f"{SPACE[8]} {SPACE[16]}",
                "background-color": COLORS["bg_base"],
                "border-bottom": f"1px solid {COLORS['line_faint']}",
            },
        ),
        pf.Row(
            pf.Dynamic(_line_numbers),
            pf.Textarea(
                label=None,
                value=code_text,
                rows=18,
                on_input=lambda ev: code_text.set(ev.value or ""),
                test_id="pg-editor-textarea",
                style=lambda: input_field_style(
                    {
                        "font-family": FONTS["mono"],
                        "font-size": "13px",
                        "line-height": "1.65",
                        "min-height": "420px",
                        "border": "none",
                        "border-radius": "0px",
                        "background-color": COLORS["bg_void"],
                        "padding": "12px",
                        "flex": "1",
                    }
                ),
            ),
            align="stretch",
            gap="none",
            wrap=False,
            style={"flex": "1", "min-height": "420px", "background-color": COLORS["bg_void"]},
        ),
        gap="none",
        align="stretch",
        style={"min-width": "0", "border-right": f"1px solid {COLORS['line_faint']}"},
    )

    def _error_view() -> pf.VNode:
        if not error_text.value:
            return pf.Text(
                "No errors recorded on latest run.",
                style={"font-family": FONTS["mono"], "font-size": "13px", "color": COLORS["fg_subtle"], "margin": "0"},
            )
        return pf.Column(
            pf.Row(
                StatusDot("err", label="ERR"),
                MonoMeta("TRACEBACK"),
                gap="sm",
                align="center",
            ),
            pf.CustomElement(
                "pre",
                error_text.value,
                style={
                    "margin": "0",
                    "font-family": FONTS["mono"],
                    "font-size": "13px",
                    "line-height": "1.6",
                    "color": COLORS["fg_body"],
                    "background-color": COLORS["bg_base"],
                    "border-left": f"2px solid {COLORS['fg_primary']}",
                    "padding": SPACE[16],
                    "white-space": "pre-wrap",
                    "overflow-x": "auto",
                },
                test_id="pg-error-box",
            ),
            gap="sm",
            align="stretch",
        )

    def _right_tab_body() -> pf.VNode:
        tab = right_tab.value
        if tab == "preview":
            return pf.Show(
                pf.CustomElement(
                    "div",
                    pf.Dynamic(lambda: preview_vnode.value or pf.Text("")),
                    style={
                        "background-color": COLORS["bg_void"],
                        "border": f"1px solid {COLORS['line_faint']}",
                        "padding": SPACE[16],
                        "overflow-x": "auto",
                    },
                    test_id="pg-preview-box",
                ),
                when=lambda: preview_vnode.value is not None,
                fallback=pf.Text(
                    "No VNode returned from `render()`. Check Console output.",
                    style={"font-family": FONTS["mono"], "font-size": "13px", "color": COLORS["fg_subtle"], "margin": "0"},
                ),
            )
        if tab == "errors":
            return _error_view()
        return pf.CustomElement(
            "pre",
            lambda: stdout_text.value,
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
            test_id="pg-stdout-box",
        )

    output_pane = pf.Column(
        pf.Row(
            TabsBar(
                [("preview", "Preview"), ("console", "Console"), ("errors", "Errors")],
                right_tab,
                test_id_prefix="pg-tab",
            ),
            pf.Row(
                *[
                    pf.Button(
                        r,
                        variant="ghost",
                        on_click=lambda ratio=r: split_ratio.set(ratio),
                        style=lambda ratio=r: {
                            "background-color": COLORS["fg_primary"] if split_ratio.value == ratio else "transparent",
                            "color": "#000000" if split_ratio.value == ratio else COLORS["fg_subtle"],
                            "border": f"1px solid {COLORS['line_faint']}",
                            "font-family": FONTS["mono"],
                            "font-size": "11px",
                            "padding": "4px 8px",
                            "cursor": "pointer",
                        },
                    )
                    for r in ("40/60", "50/50", "60/40")
                ],
                gap="xs",
                style={"display": "flex" if is_desktop() else "none"},
            ),
            justify="between",
            align="center",
            style={"padding": f"0 {SPACE[16]}", "border-bottom": f"1px solid {COLORS['line_faint']}"},
        ),
        pf.CustomElement(
            "div",
            pf.Dynamic(_right_tab_body),
            # Always keep error traceback box mounted when non-empty on non-errors tab as subtle alert
            pf.Show(
                pf.CustomElement(
                    "div",
                    pf.Dynamic(_error_view),
                    style={"margin-top": SPACE[16]},
                ),
                when=lambda: bool(error_text.value) and right_tab.value != "errors",
            ),
            style={"padding": SPACE[24], "flex": "1", "min-width": "0", "overflow-x": "auto"},
        ),
        gap="none",
        align="stretch",
        style={"min-width": "0", "background-color": COLORS["bg_void"]},
    )

    def _split_grid() -> pf.VNode:
        if is_desktop():
            ratio_map = {
                "40/60": "minmax(0, 4fr) 6px minmax(0, 6fr)",
                "50/50": "minmax(0, 1fr) 6px minmax(0, 1fr)",
                "60/40": "minmax(0, 6fr) 6px minmax(0, 4fr)",
            }
            divider = pf.CustomElement(
                "div",
                props={
                    "role": "separator",
                    "aria-orientation": "vertical",
                    "aria-label": "Editor and output split divider",
                },
                style={
                    "width": "6px",
                    "background-color": COLORS["bg_base"],
                    "border-left": f"1px solid {COLORS['line_faint']}",
                    "border-right": f"1px solid {COLORS['line_faint']}",
                },
            )
            return pf.CustomElement(
                "div",
                editor_pane,
                divider,
                output_pane,
                style={
                    "display": "grid",
                    "grid-template-columns": ratio_map.get(split_ratio.value, ratio_map["50/50"]),
                    "width": "100%",
                    "min-height": "520px",
                },
            )
        return pf.Column(
            TabsBar([("editor", "EDITOR"), ("output", "OUTPUT")], mobile_pane, test_id_prefix="pg-mobile-tab"),
            pf.Show(editor_pane, when=lambda: mobile_pane.value == "editor", fallback=output_pane),
            gap="none",
            align="stretch",
            style={"width": "100%"},
        )

    status_bar = pf.Row(
        pf.Text(
            lambda: (
                f"Status: ran in {exec_ms.value} ms · "
                f"{'1 error' if error_text.value else '0 errors'} · "
                f"Python {sys.version.split()[0]} ({sys.platform})"
            ),
            style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_muted"], "margin": "0"},
            test_id="pg-timing",
        ),
        MonoMeta("CLIENT WORKER VS @app.server RPC EXPLICITLY SEPARATED"),
        justify="between",
        align="center",
        wrap=True,
        gap="md",
        style={
            "padding": f"{SPACE[8]} {SPACE[24]}",
            "background-color": COLORS["bg_base"],
            "border-top": f"1px solid {COLORS['line_faint']}",
        },
    )

    return AppShell(
        pf.CustomElement(
            "section",
            toolbar,
            pf.Dynamic(_split_grid),
            pf.CustomElement("div", status_bar, props={"aria-live": "polite"}),
            style={
                "width": "100%",
                "background-color": COLORS["bg_void"],
                "min-height": "calc(100vh - 56px)",
                "display": "flex",
                "flex-direction": "column",
            },
            test_id="playground-root",
        ),
        route_path="/playground",
    )
