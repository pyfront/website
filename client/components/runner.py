"""Shared Pyodide Worker execution engine used by Experience embed & /playground."""

from __future__ import annotations

import contextlib
import datetime
import inspect
import io
import json
import math
import statistics
import time
import traceback
from dataclasses import dataclass
from typing import Any

import pyfront as pf
from pyfront import graphics as pf_gfx
from pyfront import svg as pf_svg


@dataclass(frozen=True, slots=True)
class RunResult:
    stdout: str
    error: str
    elapsed_ms: float
    preview: pf.VNode | None


async def run_python_snippet(code: str) -> RunResult:
    """Compile and execute Python inside the active Pyodide Worker runtime."""
    buf_out = io.StringIO()
    buf_err = io.StringIO()
    ns: dict[str, Any] = {
        "pf": pf,
        "pyfront": pf,
        "svg": pf_svg,
        "graphics": pf_gfx,
        "math": math,
        "json": json,
        "statistics": statistics,
        "datetime": datetime,
    }
    t0 = time.perf_counter()
    preview_node: pf.VNode | None = None
    try:
        compiled = compile(code, "<playground>", "exec")
        with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
            exec(compiled, ns, ns)
            result_obj: Any = None
            if callable(ns.get("main")):
                res = ns["main"]()
                if inspect.isawaitable(res):
                    res = await res
                if res is not None:
                    result_obj = res
            if callable(ns.get("render")):
                result_obj = ns["render"]()
            if isinstance(result_obj, pf.VNode):
                preview_node = result_obj
            elif result_obj is not None and hasattr(result_obj, "to_vnode"):
                preview_node = result_obj.to_vnode()
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        captured = buf_out.getvalue()
        err_cap = buf_err.getvalue()
        combined = captured + (f"\n[stderr]\n{err_cap}" if err_cap else "")
        return RunResult(
            stdout=combined.strip() or "Executed cleanly (no stdout).",
            error="",
            elapsed_ms=elapsed_ms,
            preview=preview_node,
        )
    except Exception:  # noqa: BLE001
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return RunResult(
            stdout=buf_out.getvalue().strip() or "Execution halted.",
            error=traceback.format_exc(),
            elapsed_ms=elapsed_ms,
            preview=None,
        )
