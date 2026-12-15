"""Examples (/examples) — Expandable hairline table-of-contents with live source & output."""

from __future__ import annotations

import math
import time
from typing import Any

import pyfront as pf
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
    TextLink,
)
from components.shell import AppShell
from theme.tokens import COLORS, FONTS, SPACE, container_style, input_field_style, type_style


def _sieve_primes_local(limit: int) -> tuple[int, int]:
    if limit < 2:
        return 0, 0
    flags = bytearray([1]) * (limit + 1)
    flags[0] = 0
    flags[1] = 0
    for factor in range(2, math.isqrt(limit) + 1):
        if flags[factor]:
            start = factor * factor
            flags[start : limit + 1 : factor] = bytearray(len(range(start, limit + 1, factor)))
    count = sum(flags)
    largest = 0
    for idx in range(limit, 1, -1):
        if flags[idx]:
            largest = idx
            break
    return count, largest


def examples_page() -> pf.VNode:
    """Render expandable table-of-contents rows preserving all 4 working full-stack examples."""
    expanded = pf.state("01", name="ex_expanded")

    # Example 1 state
    bench_n = pf.state(15000, name="ex_bench_n")
    bench_running = pf.state(False, name="ex_bench_running")
    pyodide_res = pf.state(None, name="ex_pyodide_res")
    cpython_res = pf.state(None, name="ex_cpython_res")

    async def run_both_benchmarks() -> None:
        bench_running.set(True)
        n = max(100, min(50000, int(bench_n.peek())))
        t0 = time.perf_counter()
        p_cnt, p_max = _sieve_primes_local(n)
        local_ms = round((time.perf_counter() - t0) * 1000.0, 3)
        pyodide_res.set({"limit": n, "prime_count": p_cnt, "largest_prime": p_max, "elapsed_ms": local_ms})
        try:
            cpython_res.set(await pf.rpc("benchmark_compute", limit=n))
        except Exception as exc:  # noqa: BLE001
            pf.push_toast(f"CPython benchmark failed: {exc}", variant="danger")
        finally:
            bench_running.set(False)

    # Example 2 state
    selected_shape = pf.state("circle_a", name="ex_svg_sel")
    node_count = pf.state(3, name="ex_svg_nodes")
    shape_tones = {"circle_a": pf.state("#FFFFFF"), "rect_b": pf.state("#BDBDBD"), "poly_c": pf.state("#525252")}
    svg_board = pf_svg.SVG(
        pf_svg.Rect(0, 0, 380, 210, fill="#080808", stroke="rgba(255,255,255,0.18)", stroke_width=1),
        pf_svg.Line(82, 105, 190, 105, stroke="#525252", stroke_width=1.5, stroke_dasharray="4 4"),
        pf_svg.Line(190, 105, 300, 105, stroke="#525252", stroke_width=1.5, stroke_dasharray="4 4"),
        pf_svg.Circle(82, 105, 32, id="ex_circle_a", fill=shape_tones["circle_a"], stroke="#FFFFFF", stroke_width=1.5, cursor="pointer", on_click=lambda: selected_shape.set("circle_a")),
        pf_svg.Rect(158, 73, 64, 64, id="ex_rect_b", fill=shape_tones["rect_b"], stroke="#FFFFFF", stroke_width=1.5, cursor="pointer", on_click=lambda: selected_shape.set("rect_b")),
        pf_svg.Polygon(((300, 68), (336, 136), (264, 136)), id="ex_poly_c", fill=shape_tones["poly_c"], stroke="#FFFFFF", stroke_width=1.5, cursor="pointer", on_click=lambda: selected_shape.set("poly_c")),
        pf_svg.Text("Worker", x=82, y=162, fill="#BDBDBD", font_size=11, text_anchor="middle"),
        pf_svg.Text("VDOM", x=190, y=162, fill="#BDBDBD", font_size=11, text_anchor="middle"),
        pf_svg.Text("ASGI", x=300, y=162, fill="#BDBDBD", font_size=11, text_anchor="middle"),
        width=380,
        height=210,
        view_box="0 0 380 210",
        test_id="examples-svg-board",
        style={"width": "100%", "max-width": "380px", "height": "auto", "display": "block"},
    )

    def retone_selected(tone: str) -> None:
        tgt = selected_shape.peek()
        if tgt in shape_tones:
            shape_tones[tgt].set(tone)

    def add_svg_satellite() -> None:
        idx = node_count.peek()
        x = 50 + ((idx - 3) * 44) % 280
        y = 32 if idx % 2 == 0 else 184
        svg_board.add(pf_svg.Circle(x, y, 7, fill="#FFFFFF", stroke="#777777", stroke_width=1.2))
        node_count.set(idx + 1)

    # Example 3 state
    form = pf.FormState(
        {
            "name": ("", [pf.required("Name is required."), pf.min_length(2)]),
            "role": ("Full-Stack Python Dev", []),
            "message": ("", [pf.required("Feedback is required."), pf.min_length(5)]),
        }
    )
    feedback_rows: pf.State[list[dict[str, Any]]] = pf.state([], name="ex_feedback_rows")

    async def load_existing_feedback() -> None:
        try:
            res = await pf.rpc("get_feedback")
            feedback_rows.set(res.get("entries", []))
        except Exception:  # noqa: BLE001
            pass

    pf.on_mount(load_existing_feedback)

    async def handle_feedback_submit(_ev: pf.DOMEvent) -> None:
        async def _send(vals: dict[str, Any]) -> None:
            res = await pf.rpc("submit_feedback", name=str(vals["name"]), role=str(vals["role"]), message=str(vals["message"]))
            feedback_rows.set(res.get("entries", []))
            form.reset()
            pf.push_toast("Saved to CPython session store.", variant="success")

        await form.submit(_send)

    # Example 4 state
    proj_name = pf.state("analytics-portal", name="ex_stream_proj")
    pipe_running = pf.state(False, name="ex_pipe_running")
    pipe_pct = pf.state(0, name="ex_pipe_pct")
    pipe_lines = pf.state([], name="ex_pipe_lines")

    async def run_pipeline() -> None:
        if pipe_running.peek():
            return
        pipe_running.set(True)
        pipe_lines.set([])
        pipe_pct.set(0)
        try:
            async for item in pf.rpc_stream("stream_build_log", project_name=proj_name.peek()):
                pipe_pct.set(int(item["progress"]))
                pipe_lines.update(lambda prev, it=item: [*prev, f"Step {it['step']}/{it['total']} · {it['detail']}"])
        except Exception as exc:  # noqa: BLE001
            pf.push_toast(f"Stream failed: {exc}", variant="danger")
        finally:
            pipe_running.set(False)

    examples_spec = [
        (
            "01",
            "Pyodide vs CPython Prime Sieve",
            "PYODIDE · RPC · TIMING",
            "Measures the exact same deterministic prime sieve executing inside the browser Web Worker versus native CPython.",
            "Compares compute latency in pure Python on both sides of the WebSocket boundary using identical sieve code.",
            "server-rpc",
            "res = await pf.rpc('benchmark_compute', limit=15000)",
            pf.Column(
                pf.Row(
                    pf.Select([("5000", "5,000"), ("15000", "15,000"), ("30000", "30,000")], value=lambda: str(bench_n.value), on_change=lambda ev: bench_n.set(int(ev.value or 15000)), style=lambda: input_field_style()),
                    PrimaryButton(lambda: "Running..." if bench_running.value else "Run Parity Benchmark", disabled=bench_running, on_click=run_both_benchmarks, test_id="examples-bench-btn"),
                    gap="sm",
                    wrap=True,
                ),
                pf.Text(
                    lambda: f"Pyodide: {pyodide_res.value['prime_count']} primes in {pyodide_res.value['elapsed_ms']} ms" if pyodide_res.value else "Pyodide: idle",
                    style={"font-family": FONTS["mono"], "font-size": "13px", "color": COLORS["fg_body"], "margin": "0"},
                    test_id="examples-bench-pyodide",
                ),
                pf.Text(
                    lambda: f"CPython: {cpython_res.value['prime_count']} primes in {cpython_res.value['elapsed_ms']} ms" if cpython_res.value else "CPython: idle",
                    style={"font-family": FONTS["mono"], "font-size": "13px", "color": COLORS["fg_muted"], "margin": "0"},
                    test_id="examples-bench-cpython",
                ),
                gap="md",
                align="stretch",
            ),
        ),
        (
            "02",
            "Interactive SVG Node Graph",
            "SVG · EVENTS · SIGNALS",
            "Mutates retained SVG nodes in place from Python pointer click events and live signal bindings.",
            "Click Worker, VDOM, or ASGI shapes directly on the SVG canvas to recolor or append new orbital nodes.",
            "graphics",
            "svg_board.add(pf_svg.Circle(x, y, 7, fill='#FFFFFF'))",
            pf.Column(
                svg_board,
                pf.Text(lambda: f"Selected: {selected_shape.value} · Nodes: {node_count.value}", style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_muted"], "margin": "0"}),
                pf.Row(
                    SecondaryButton("White", on_click=lambda: retone_selected("#FFFFFF")),
                    SecondaryButton("Mid Gray", on_click=lambda: retone_selected("#BDBDBD")),
                    SecondaryButton("Dark", on_click=lambda: retone_selected("#525252")),
                    PrimaryButton("Add Node", on_click=add_svg_satellite, test_id="examples-svg-add"),
                    gap="xs",
                    wrap=True,
                ),
                gap="sm",
                align="stretch",
            ),
        ),
        (
            "03",
            "Session-Persisted Feedback Form",
            "FORMSTATE · SESSION · RPC",
            "Synchronous field validation paired with server-side CPython pf.Session storage.",
            "Demonstrates declarative FormState validation rules before committing validated records into server Session state.",
            "forms",
            "form = pf.FormState({'name': ('', [pf.required(), pf.min_length(2)])})",
            pf.Column(
                pf.Input(label="Name", placeholder="Your name", value=form.field("name").value, error=form.field("name").error, on_input=lambda ev: form.set_value("name", ev.value or ""), test_id="examples-form-name", style=lambda: input_field_style()),
                pf.Textarea(label="Message", placeholder="Note for CPython Session store...", value=form.field("message").value, error=form.field("message").error, on_input=lambda ev: form.set_value("message", ev.value or ""), rows=3, test_id="examples-form-msg", style=lambda: input_field_style()),
                PrimaryButton("Submit to CPython", on_click=handle_feedback_submit, test_id="examples-form-submit"),
                pf.Show(HairlineTable([("name", "AUTHOR"), ("message", "NOTE"), ("submitted_utc", "UTC")], rows=feedback_rows), when=lambda: len(feedback_rows.value) > 0, fallback=MonoMeta("No session entries submitted yet.")),
                gap="md",
                align="stretch",
            ),
        ),
        (
            "04",
            "Build Pipeline Async Stream",
            "ASYNC GENERATOR · RPC STREAM",
            "Progressive server events streamed asynchronously over WebSocket /_pyfront/rpc.",
            "Streams multi-stage server progress events into reactive UI lists without polling loops.",
            "server-rpc",
            "async for item in pf.rpc_stream('stream_build_log', project_name=proj):",
            pf.Column(
                pf.Row(
                    pf.Input(value=proj_name, on_input=lambda ev: proj_name.set(ev.value or ""), test_id="examples-stream-input", style=lambda: input_field_style()),
                    PrimaryButton(lambda: "Streaming..." if pipe_running.value else "Run Stream", disabled=pipe_running, on_click=run_pipeline, test_id="examples-stream-btn"),
                    gap="sm",
                ),
                pf.Progress(pipe_pct, max=100, label=lambda: f"{pipe_pct.value}%"),
                pf.CustomElement(
                    "div",
                    pf.Show(
                        pf.For(pipe_lines, lambda ln, _i: pf.Text(ln, style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_body"], "margin": "2px 0"}), key_fn=lambda ln, i: f"{i}:{ln}"),
                        when=lambda: len(pipe_lines.value) > 0,
                        fallback=MonoMeta("Click Run Stream to watch server stages arrive live."),
                    ),
                    style={"border": f"1px solid {COLORS['line_faint']}", "padding": SPACE[16], "background-color": COLORS["bg_base"]},
                ),
                gap="md",
                align="stretch",
            ),
        ),
    ]

    toc_rows = []
    for num, title, tags, summary, demonstrates, doc_slug, code_snippet, result_node in examples_spec:
        is_open = lambda n=num: expanded.value == n
        header_btn = pf.Button(
            pf.Row(
                pf.Row(
                    pf.Text(num, as_="span", style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_subtle"], "min-width": "28px"}),
                    pf.Column(
                        pf.Text(title, style=lambda n=num: {"font-size": "20px", "font-weight": "600", "color": COLORS["fg_primary"] if expanded.value == n else COLORS["fg_body"], "margin": "0"}),
                        pf.Text(summary, style={"font-size": "14px", "color": COLORS["fg_muted"], "margin": "0"}),
                        gap="xs",
                    ),
                    gap="md",
                    align="baseline",
                ),
                pf.Row(
                    MonoMeta(tags),
                    pf.Text(lambda n=num: "−" if expanded.value == n else "+", as_="span", style={"font-family": FONTS["mono"], "color": COLORS["fg_primary"], "margin": "0"}),
                    gap="md",
                    align="center",
                ),
                justify="between",
                align="center",
                wrap=True,
                gap="sm",
                style={"width": "100%", "pointer-events": "none"},
            ),
            variant="ghost",
            aria_label=f"Toggle example {title}",
            on_click=lambda n=num: expanded.set("" if expanded.peek() == n else n),
            test_id=f"example-row-{num}",
            style={
                "width": "100%",
                "text-align": "left",
                "justify-content": "space-between",
                "background": "transparent",
                "border": "none",
                "border-top": f"1px solid {COLORS['line_faint']}",
                "padding": f"{SPACE[24]} 0",
                "cursor": "pointer",
            },
        )

        detail_panel = pf.Show(
            pf.Column(
                pf.Row(
                    pf.Column(MonoMeta("DEMONSTRATES"), pf.Text(demonstrates, style=lambda: type_style("body", {"color": COLORS["fg_muted"], "max-width": "64ch"})), gap="xs"),
                    pf.Column(MonoMeta("USES"), TextLink(f"Docs: {doc_slug}", to=f"/docs/{doc_slug}"), gap="xs"),
                    justify="between",
                    align="start",
                    wrap=True,
                    gap="md",
                ),
                AsymmetricRow(
                    pf.Column(MonoMeta("SOURCE"), CodeBlock(code_snippet, filename=f"example_{num}.py", show_line_numbers=False), gap="xs", align="stretch"),
                    pf.Column(MonoMeta("RESULT"), pf.CustomElement("div", result_node, style={"border": f"1px solid {COLORS['line_faint']}", "padding": SPACE[24], "background-color": COLORS["bg_base"]}), gap="xs", align="stretch"),
                    split="5/7",
                    collapse_below="md",
                    gap=SPACE[24],
                ),
                gap="lg",
                align="stretch",
                style={"padding-bottom": SPACE[32]},
            ),
            when=is_open,
        )

        toc_rows.append(pf.Column(header_btn, detail_panel, gap="none", align="stretch"))

    return AppShell(
        PageHeader(
            "05",
            "EXAMPLES",
            "Runnable architecture patterns.",
            "Expand any row to inspect the Python implementation alongside its live browser or CPython execution.",
            test_id="examples-header",
        ),
        pf.CustomElement(
            "div",
            pf.Column(*toc_rows, Rule(), gap="none", align="stretch"),
            style=lambda: container_style(extra={"padding-top": SPACE[32], "padding-bottom": SPACE[96]}),
            test_id="examples-root",
        ),
        route_path="/examples",
    )
