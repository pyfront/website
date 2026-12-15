"""Grayscale CodeBlock with line numbers, white left-rule highlights, and Terminal."""

from __future__ import annotations

import re

import pyfront as pf

from theme.tokens import COLORS, FONTS, SPACE, is_mobile, type_style

_PY_KEYWORDS = frozenset(
    {
        "False", "None", "True", "and", "as", "assert", "async", "await",
        "break", "class", "continue", "def", "del", "elif", "else", "except",
        "finally", "for", "from", "global", "if", "import", "in", "is",
        "lambda", "nonlocal", "not", "or", "pass", "raise", "return", "try",
        "while", "with", "yield",
    }
)

_PY_BUILTINS = frozenset(
    {"bool", "dict", "float", "int", "len", "list", "max", "min", "print", "range", "round", "set", "str", "sum", "tuple", "type"}
)

_PY_RE = re.compile(
    r"(?P<comment>#[^\n]*)"
    r"|(?P<string>f?(?:\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?'''|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'))"
    r"|(?P<decorator>@[A-Za-z_][A-Za-z0-9_.]*)"
    r"|(?P<number>\b\d+(?:\.\d+)?\b)"
    r"|(?P<ident>\b[A-Za-z_][A-Za-z0-9_]*\b)"
)

_BASH_RE = re.compile(
    r"(?P<comment>#[^\n]*)"
    r"|(?P<string>\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*')"
    r"|(?P<flag>(?:^|\s)--?[A-Za-z0-9_-]+)"
    r"|(?P<cmd>\b(?:pyfront|uvicorn|python|pip|uv|cd|git)\b)"
)

_TOML_RE = re.compile(
    r"(?P<comment>#[^\n]*)"
    r"|(?P<section>^\[[^\]]+\])"
    r"|(?P<string>\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*')"
    r"|(?P<bool>\b(?:true|false)\b)"
    r"|(?P<number>\b\d+(?:\.\d+)?\b)",
    re.MULTILINE,
)


def _tokenize(line: str, language: str) -> list[tuple[str, str]]:
    lang = language.lower().strip()
    pattern = _BASH_RE if lang in ("bash", "sh", "shell", "powershell") else (_TOML_RE if lang == "toml" else _PY_RE)
    out: list[tuple[str, str]] = []
    pos = 0
    for m in pattern.finditer(line):
        start, end = m.span()
        if start > pos:
            out.append(("plain", line[pos:start]))
        kind = m.lastgroup or "plain"
        text = m.group(0)
        if kind == "ident":
            if text in _PY_KEYWORDS:
                kind = "keyword"
            elif text in _PY_BUILTINS or (start > 0 and line[start - 1] == ".") or (end < len(line) and line[end] == "(") or text[:1].isupper():
                kind = "body"
            else:
                kind = "plain"
        out.append((kind, text))
        pos = end
    if pos < len(line):
        out.append(("plain", line[pos:]))
    return out


def _token_style(kind: str) -> dict[str, str]:
    if kind in ("keyword", "section"):
        return {"color": COLORS["fg_primary"], "font-weight": "600"}
    if kind in ("string", "flag"):
        return {"color": COLORS["fg_muted"]}
    if kind == "comment":
        return {"color": COLORS["fg_decor"], "font-style": "italic"}
    return {"color": COLORS["fg_body"]}


def CodeBlock(
    code: str,
    *,
    language: str = "python",
    filename: str = "",
    highlight_lines: tuple[int, ...] = (),
    show_line_numbers: bool = True,
    copyable: bool = True,
    test_id: str | None = None,
) -> pf.VNode:
    """Monochrome editorial code block per Section 4.7 (`0px` radius, line numbers, 2px highlight)."""
    clean = code.strip("\n")
    lines = clean.split("\n")
    copied = pf.state(False)
    hi_set = frozenset(highlight_lines)

    async def _copy() -> None:
        try:
            ok = await pf.browser.clipboard.copy_text(clean)
            if ok:
                copied.set(True)
                pf.push_toast("Code copied.", variant="success", duration_ms=1500)
                pf.browser.set_timeout(1500, lambda: copied.set(False))
            else:
                pf.push_toast("Clipboard unavailable.", variant="warning")
        except Exception:  # noqa: BLE001
            pf.push_toast("Clipboard unavailable.", variant="warning")

    rendered_lines: list[pf.VNode] = []
    for idx, line in enumerate(lines, start=1):
        is_hi = idx in hi_set
        segs = _tokenize(line, language)
        spans = [pf.CustomElement("span", txt, style=_token_style(k)) for k, txt in segs if txt] or [
            pf.CustomElement("span", " ")
        ]
        row_children: list[pf.VNode] = []
        if show_line_numbers:
            row_children.append(
                pf.CustomElement(
                    "span",
                    f"{idx:>2}",
                    props={"aria-hidden": "true"},
                    style={
                        "color": COLORS["fg_primary"] if is_hi else COLORS["fg_decor"],
                        "min-width": "26px",
                        "user-select": "none",
                        "flex-shrink": "0",
                    },
                )
            )
        row_children.append(pf.CustomElement("span", *spans, style={"white-space": "pre"}))
        rendered_lines.append(
            pf.CustomElement(
                "div",
                *row_children,
                style={
                    "display": "flex",
                    "gap": SPACE[16],
                    "padding-left": "10px" if is_hi else "12px",
                    "padding-right": SPACE[16],
                    "border-left": f"2px solid {COLORS['fg_primary']}" if is_hi else "2px solid transparent",
                },
            )
        )

    header_left = pf.Text(
        filename or language,
        style=type_style("mono_meta", {"color": COLORS["fg_subtle"]}),
    )
    copy_btn = pf.Button(
        lambda: "COPIED" if copied.value else "COPY",
        variant="ghost",
        aria_label="Copy code",
        on_click=_copy,
        test_id=f"{test_id}-copy" if test_id else None,
        style=lambda: {
            "background-color": COLORS["fg_primary"] if copied.value else "transparent",
            "color": "#000000" if copied.value else COLORS["fg_muted"],
            "border": f"1px solid {COLORS['line_strong']}",
            "border-radius": "2px",
            "font-family": FONTS["mono"],
            "font-size": "11px",
            "letter-spacing": "0.08em",
            "min-height": "32px",
            "padding": f"0 {SPACE[12]}",
            "cursor": "pointer",
        },
    )

    header_row = pf.Row(
        header_left,
        copy_btn if copyable else pf.CustomElement("span"),
        justify="between",
        align="center",
        style={
            "padding": f"{SPACE[8]} {SPACE[16]}",
            "border-bottom": f"1px solid {COLORS['line_faint']}",
            "background-color": COLORS["bg_base"],
        },
    )

    return pf.CustomElement(
        "div",
        header_row,
        pf.CustomElement(
            "pre",
            pf.CustomElement("code", *rendered_lines, style={"display": "block"}),
            style=lambda: type_style(
                "mono_code",
                {
                    "margin": "0",
                    "padding": f"{SPACE[16]} 0",
                    "overflow-x": "auto",
                    "white-space": "pre",
                    "width": "100%",
                    "max-width": "100%",
                    "min-width": "0",
                    "box-sizing": "border-box",
                },
            ),
        ),
        pf.CustomElement(
            "span",
            lambda: "Code copied" if copied.value else "",
            props={"aria-live": "polite"},
            style={"position": "absolute", "width": "1px", "height": "1px", "overflow": "hidden", "clip": "rect(0 0 0 0)"},
        ),
        style={
            "position": "relative",
            "background-color": COLORS["bg_base"],
            "border": f"1px solid {COLORS['line_faint']}",
            "border-radius": "0px",
            "width": "100%",
            "max-width": "100%",
            "min-width": "0",
            "box-sizing": "border-box",
        },
        test_id=test_id,
    )


def Terminal(
    lines: list[str] | tuple[str, ...],
    *,
    title: str = "TERMINAL",
    copy_text: str | None = None,
    test_id: str | None = None,
) -> pf.VNode:
    """Minimal hairline terminal block with `$` mono prompts."""
    formatted = "\n".join(f"$ {ln}" if not ln.startswith("#") else ln for ln in lines)
    return CodeBlock(
        formatted,
        language="bash",
        filename=title,
        show_line_numbers=False,
        copyable=bool(copy_text or lines),
        test_id=test_id,
    )
