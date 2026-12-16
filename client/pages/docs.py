"""Documentation (/docs and /docs/{section}) — Rich monograph layout for beginners & pros."""

from __future__ import annotations

import re
from typing import Any, Literal

import pyfront as pf

from components.code_block import CodeBlock
from components.docs_diagrams import render_docs_diagram
from components.primitives import (
    Disclosure,
    HairlineTable,
    MonoMeta,
    Rule,
    SecondaryButton,
    TextLink,
)
from components.shell import AppShell
from pages.docs_data import DOCS_GROUPS, DOCS_SECTION_MAP, DOCS_SECTIONS, section_matches
from theme.tokens import (
    COLORS,
    FONTS,
    SPACE,
    container_style,
    input_field_style,
    is_desktop,
    search_open,
    type_style,
)


_INLINE_CODE_STYLE: dict[str, str] = {
    "font-family": FONTS["mono"],
    "font-size": "0.85em",
    "background-color": COLORS["bg_raised"],
    "border": f"1px solid {COLORS['line_faint']}",
    "padding": "1px 5px",
    "border-radius": "2px",
    "color": COLORS["fg_primary"],
}


def _clean_plain(text: str) -> str:
    """Strip inline markdown backtick and bold markers for plain-text labels and table cells."""
    return text.replace("`", "").replace("**", "")


def _clean_rows(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [{str(k): _clean_plain(str(v)) for k, v in row.items()} for row in rows]


_RICH_TOKEN_RE = re.compile(r"`([^`]+)`|\*\*((?:`[^`]+`|[^*]|\*(?!\*))+?)\*\*")
_INLINE_CODE_RE = re.compile(r"`([^`]+)`")


def _bold_children(text: str) -> list[Any]:
    nodes: list[Any] = []
    pos = 0
    for m in _INLINE_CODE_RE.finditer(text):
        if m.start() > pos:
            nodes.append(text[pos : m.start()])
        nodes.append(
            pf.Text(
                m.group(1),
                as_="code",
                style={**_INLINE_CODE_STYLE, "font-weight": "600"},
            )
        )
        pos = m.end()
    if pos < len(text):
        nodes.append(text[pos:])
    return nodes


def _inline_rich_nodes(text: str) -> tuple[Any, ...]:
    """Parse backtick inline code chips and `**bold**` spans (including nested code) cleanly."""
    if "`" not in text and "**" not in text:
        return (text,)
    nodes: list[Any] = []
    pos = 0
    for m in _RICH_TOKEN_RE.finditer(text):
        if m.start() > pos:
            nodes.append(text[pos : m.start()])
        code_text, bold_text = m.group(1), m.group(2)
        if code_text is not None:
            nodes.append(pf.Text(code_text, as_="code", style=_INLINE_CODE_STYLE))
        elif bold_text is not None:
            nodes.append(
                pf.Text(
                    *_bold_children(bold_text),
                    as_="span",
                    style={"font-weight": "600", "color": COLORS["fg_primary"]},
                )
            )
        pos = m.end()
    if pos < len(text):
        nodes.append(text[pos:])
    return tuple(nodes) if nodes else (text,)


def _rich_text(
    text: str,
    style: Any,
    *,
    as_: Literal["p", "span"] = "p",
    test_id: str | None = None,
) -> pf.VNode:
    return pf.Text(*_inline_rich_nodes(text), as_=as_, style=style, test_id=test_id)


def _numbered_steps_block(items: list[tuple[str, str]], *, test_id: str | None = None) -> pf.VNode:
    step_rows = [
        pf.Row(
            pf.Text(
                f"{s_idx:02d}",
                as_="span",
                style={
                    "font-family": FONTS["mono"],
                    "font-size": "12px",
                    "color": COLORS["fg_primary"],
                    "min-width": "28px",
                    "margin-top": "3px",
                },
            ),
            pf.Column(
                _rich_text(str(st_title), style={"font-weight": "600", "font-size": "16px", "color": COLORS["fg_primary"], "margin": "0"}),
                _rich_text(str(st_desc), style=lambda: type_style("body", {"color": COLORS["fg_muted"], "font-size": "15px"})),
                gap="xs",
                align="stretch",
            ),
            gap="md",
            align="start",
            wrap=False,
            style={
                "padding": f"{SPACE[12]} 0",
                "border-bottom": f"1px solid {COLORS['line_faint']}",
            },
        )
        for s_idx, (st_title, st_desc) in enumerate(items, start=1)
    ]
    return pf.Column(
        *step_rows,
        gap="none",
        align="stretch",
        style={"border-top": f"1px solid {COLORS['line_faint']}", "margin": f"{SPACE[8]} 0 {SPACE[16]} 0"},
        test_id=test_id,
    )


def docs_page(section: str = "installation") -> pf.VNode:
    """Render 3-column desktop docs (`Sidebar | Content <= 760px | On this page`) and mobile drawers."""
    active_slug = section if section in DOCS_SECTION_MAP else "installation"
    search_q = pf.state("", name="docs_search")
    collapsed_groups = pf.state((), name="docs_collapsed_groups")
    sec = DOCS_SECTION_MAP[active_slug]
    rows: list[dict[str, str]] = _clean_rows(list(sec["rows"]))  # type: ignore[arg-type]
    subsections: list[dict[str, Any]] = list(sec.get("subsections", []) or [])  # type: ignore[arg-type]
    pitfalls: list[dict[str, str]] = list(sec.get("pitfalls", []) or [])  # type: ignore[arg-type]
    checklist: list[str] = [str(x) for x in (sec.get("checklist", []) or [])]  # type: ignore[union-attr]
    walkthrough: list[tuple[str, str]] = [
        (str(a), str(b)) for a, b in (sec.get("walkthrough", []) or [])  # type: ignore[union-attr]
    ]
    who_its_for: dict[str, str] | None = sec.get("who_its_for")  # type: ignore[assignment]
    related: list[tuple[str, str]] = list(sec.get("related", []) or [])  # type: ignore[arg-type]
    secondary_code: dict[str, Any] | None = sec.get("secondary_code")  # type: ignore[assignment]

    def _toggle_group(grp: str) -> None:
        cur = set(collapsed_groups.peek())
        if grp in cur:
            cur.remove(grp)
        else:
            cur.add(grp)
        collapsed_groups.set(tuple(sorted(cur)))

    def _sidebar_tree() -> pf.VNode:
        q = search_q.value.strip().lower()
        nodes: list[pf.VNode] = []
        for grp in DOCS_GROUPS:
            items = [
                item
                for item in DOCS_SECTIONS
                if item["group"] == grp and section_matches(item, q)
            ]
            if not items:
                continue
            is_collapsed = grp in collapsed_groups.value and not q
            grp_header = pf.Button(
                pf.Row(
                    MonoMeta(grp),
                    pf.Text(
                        "+" if is_collapsed else "−",
                        as_="span",
                        style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_subtle"]},
                    ),
                    justify="between",
                    align="center",
                    style={"width": "100%", "pointer-events": "none"},
                ),
                variant="ghost",
                aria_label=f"Toggle {grp} section",
                on_click=lambda g=grp: _toggle_group(g),
                style={
                    "width": "100%",
                    "min-height": "36px",
                    "background": "transparent",
                    "border": "none",
                    "padding": f"{SPACE[8]} 0",
                    "cursor": "pointer",
                    "text-align": "left",
                    "justify-content": "space-between",
                },
            )
            group_children: list[pf.VNode] = [grp_header]
            if not is_collapsed:
                for item in items:
                    slug = str(item["slug"])
                    is_active = slug == active_slug
                    group_children.append(
                        pf.Link(
                            str(item["title"]),
                            to=f"/docs/{slug}",
                            active_class="",
                            test_id=f"docs-link-{slug}",
                            style={
                                "display": "flex",
                                "align-items": "center",
                                "min-height": "38px",
                                "padding": f"4px {SPACE[12]}",
                                "border-left": f"2px solid {COLORS['fg_primary'] if is_active else COLORS['line_faint']}",
                                "font-family": FONTS["display"],
                                "font-size": "14px",
                                "font-weight": "500" if is_active else "400",
                                "color": COLORS["fg_primary"] if is_active else COLORS["fg_muted"],
                                "text-decoration": "none",
                            },
                        )
                    )
            nodes.append(pf.Column(*group_children, gap="none", align="stretch"))

        if not nodes:
            return pf.Text("No matching sections.", style={"font-size": "14px", "color": COLORS["fg_muted"]})
        return pf.Column(*nodes, gap="md", align="stretch")

    sidebar_inner = pf.Column(
        pf.Row(
            MonoMeta("DOCS"),
            MonoMeta("v0.1.0a1", muted=True),
            justify="between",
            align="center",
        ),
        pf.Input(
            placeholder="Filter reference...",
            value=search_q,
            on_input=lambda ev: search_q.set(ev.value or ""),
            test_id="docs-search-input",
            style=lambda: input_field_style({"min-height": "40px", "font-size": "13px"}),
        ),
        SecondaryButton(
            "Open Search Palette /",
            on_click=lambda: search_open.set(True),
            style={"width": "100%", "min-height": "38px", "font-size": "12px", "font-family": FONTS["mono"]},
            test_id="docs-open-palette",
        ),
        Rule(),
        pf.Dynamic(_sidebar_tree),
        gap="md",
        align="stretch",
        style={"width": "100%"},
    )

    idx = next(i for i, s in enumerate(DOCS_SECTIONS) if s["slug"] == active_slug)
    prev_sec = DOCS_SECTIONS[idx - 1] if idx > 0 else None
    next_sec = DOCS_SECTIONS[idx + 1] if idx + 1 < len(DOCS_SECTIONS) else None

    def _anchor_heading(title_text: str, anchor_id: str) -> pf.VNode:
        return pf.CustomElement(
            "div",
            pf.Heading(
                *_inline_rich_nodes(title_text),
                " ",
                pf.VNode(
                    type="Link",
                    props={
                        "href": f"#{anchor_id}",
                        "class_name": "pf-ext-link",
                        "style": {
                            "font-family": FONTS["mono"],
                            "font-size": "14px",
                            "font-weight": "400",
                            "color": COLORS["fg_subtle"],
                            "text-decoration": "none",
                            "vertical-align": "middle",
                        },
                    },
                    children=("#",),
                ),
                level=2,
                style=lambda: type_style("h2", {"margin": "0"}),
            ),
            style={"margin-bottom": SPACE[16]},
        )

    def _doc_section(anchor_id: str, *children: pf.VNode) -> pf.VNode:
        return pf.CustomElement(
            "section",
            *children,
            props={"id": anchor_id},
            style={"padding-top": SPACE[48], "scroll-margin-top": "36px"},
            test_id=f"docs-sec-{active_slug}-{anchor_id}",
        )

    toc_entries: list[tuple[str, str]] = [("overview", "Overview")]
    for sub in subsections:
        toc_entries.append((str(sub["id"]), _clean_plain(str(sub["heading"]))))
    toc_entries.append(("api-reference", "API Reference"))
    if "code" in sec:
        toc_entries.append(("example", "Complete Example"))
    if checklist:
        toc_entries.append(("checklist", "Best-Practice Checklist"))
    if pitfalls:
        toc_entries.append(("pitfalls", "Common Pitfalls"))
    toc_entries.append(("notes", "Runtime Note"))

    active_anchor = pf.state("overview", name=f"docs_active_toc_{active_slug}")
    if active_anchor.peek() != "overview":
        active_anchor.set("overview")
    ordered_anchors = [aid for aid, _ in toc_entries]

    def _attach_desktop_scrollspy() -> None:
        visible_sections: dict[str, float] = {}
        for aid in ordered_anchors:
            def _on_section_intersect(info: dict[str, Any], target_aid: str = aid) -> None:
                if bool(info.get("is_intersecting")):
                    visible_sections[target_aid] = float(info.get("intersection_ratio") or 0.0)
                else:
                    visible_sections.pop(target_aid, None)
                if not visible_sections:
                    return
                next_active = next((a for a in ordered_anchors if a in visible_sections), None)
                if next_active is None:
                    next_active = max(visible_sections, key=visible_sections.__getitem__)
                if next_active != active_anchor.peek():
                    active_anchor.set(next_active)

            pf.browser.observe_intersection(
                f"docs-sec-{active_slug}-{aid}",
                _on_section_intersect,
                threshold=0.22,
            )

    on_this_page_links = pf.Column(
        MonoMeta("ON THIS PAGE"),
        *[
            pf.VNode(
                type="Link",
                props={
                    "href": f"#{aid}",
                    "class_name": "pf-ext-link",
                    "test_id": f"docs-toc-link-{aid}",
                    "style": lambda a=aid: {
                        "font-size": "13px",
                        "font-weight": "500" if active_anchor.value == a else "400",
                        "color": COLORS["fg_primary"] if active_anchor.value == a else COLORS["fg_muted"],
                        "border-left": f"2px solid {COLORS['fg_primary'] if active_anchor.value == a else 'transparent'}",
                        "padding-left": SPACE[12],
                        "text-decoration": "none",
                        "min-height": "30px",
                        "display": "inline-flex",
                        "align-items": "center",
                        "transition": "color 120ms ease, border-color 120ms ease",
                    },
                },
                children=(lbl,),
            )
            for aid, lbl in toc_entries
        ],
        gap="xs",
        align="stretch",
    )

    mental_model_box = pf.Column(
        MonoMeta("MENTAL MODEL · HOW IT WORKS", muted=True),
        _rich_text(
            str(sec.get("mental_model", "")),
            style=lambda: type_style("body", {"color": COLORS["fg_body"], "max-width": "70ch"}),
        ),
        gap="xs",
        align="stretch",
        style={
            "border-left": "2px solid rgba(255, 255, 255, 0.45)",
            "background-color": COLORS["bg_base"],
            "padding": f"{SPACE[16]} {SPACE[24]}",
            "margin-top": SPACE[24],
        },
        test_id="docs-mental-model",
    )

    audience_nodes: list[pf.VNode] = []
    if isinstance(who_its_for, dict) and who_its_for:
        audience_rows: list[pf.VNode] = []
        for a_key, a_label in (
            ("beginner", "NEW TO PYFRONT"),
            ("experienced", "EXPERIENCED DEVS"),
            ("prereqs", "PREREQUISITES"),
        ):
            val = who_its_for.get(a_key)
            if val:
                audience_rows.append(
                    pf.Row(
                        MonoMeta(a_label, muted=True),
                        _rich_text(
                            str(val),
                            style=lambda: type_style("body", {"color": COLORS["fg_muted"], "font-size": "14px", "margin": "0"}),
                        ),
                        gap="md",
                        align="baseline",
                        wrap=True,
                        style={"padding": f"{SPACE[8]} 0", "border-bottom": f"1px solid {COLORS['line_faint']}"},
                    )
                )
        if audience_rows:
            audience_nodes.append(
                pf.Column(
                    MonoMeta("AT A GLANCE · WHO THIS GUIDE IS FOR"),
                    *audience_rows,
                    gap="xs",
                    align="stretch",
                    style={
                        "background-color": COLORS["bg_base"],
                        "border": f"1px solid {COLORS['line_faint']}",
                        "padding": f"{SPACE[16]} {SPACE[24]}",
                        "margin-top": SPACE[16],
                    },
                    test_id="docs-who-its-for",
                )
            )

    subsection_blocks: list[pf.VNode] = []
    for sub in subsections:
        sub_children: list[pf.VNode] = [_anchor_heading(str(sub["heading"]), str(sub["id"]))]
        for para in sub.get("paragraphs", []):
            sub_children.append(
                _rich_text(
                    str(para),
                    style=lambda: type_style("body", {"max-width": "70ch", "margin-bottom": SPACE[12]}),
                )
            )
        sub_diagram = sub.get("diagram")
        if isinstance(sub_diagram, dict) and (sub_diagram.get("id") or sub_diagram.get("content")):
            svg_diagram = render_docs_diagram(str(sub_diagram.get("id", "")))
            diagram_body: pf.VNode = (
                svg_diagram
                if svg_diagram is not None
                else pf.CustomElement(
                    "pre",
                    str(sub_diagram.get("content", "")),
                    style={
                        "margin": "0",
                        "padding": SPACE[16],
                        "background-color": COLORS["bg_base"],
                        "border": f"1px solid {COLORS['line_faint']}",
                        "font-family": FONTS["mono"],
                        "font-size": "13px",
                        "line-height": "1.55",
                        "color": COLORS["fg_body"],
                        "overflow-x": "auto",
                        "max-width": "100%",
                        "box-sizing": "border-box",
                    },
                )
            )
            sub_children.append(
                pf.CustomElement(
                    "div",
                    pf.Column(
                        MonoMeta(str(sub_diagram.get("title", "ARCHITECTURE FLOW")), muted=True),
                        diagram_body,
                        gap="xs",
                        align="stretch",
                    ),
                    style={"width": "100%", "max-width": "100%", "min-width": "0", "margin": f"{SPACE[16]} 0"},
                    test_id=f"docs-diagram-{active_slug}-{sub['id']}",
                )
            )
        steps = sub.get("steps", [])
        if steps:
            sub_children.append(_numbered_steps_block(steps))

        bullets = sub.get("bullets", [])
        if bullets:
            bullet_nodes: list[pf.VNode] = []
            for item in bullets:
                if isinstance(item, (tuple, list)) and len(item) >= 2:
                    term, desc = str(item[0]), str(item[1])
                    inner = pf.Column(
                        pf.Text(_clean_plain(term), style={"font-family": FONTS["mono"], "font-size": "13px", "color": COLORS["fg_primary"], "margin": "0"}),
                        _rich_text(desc, style=lambda: type_style("body", {"color": COLORS["fg_muted"], "font-size": "15px"})),
                        gap="xs",
                        align="stretch",
                    )
                else:
                    inner = _rich_text(str(item), style=lambda: type_style("body", {"color": COLORS["fg_muted"], "font-size": "15px"}))
                bullet_nodes.append(
                    pf.CustomElement(
                        "li",
                        inner,
                        style={
                            "padding": f"{SPACE[12]} 0",
                            "border-bottom": f"1px solid {COLORS['line_faint']}",
                        },
                    )
                )
            sub_children.append(
                pf.CustomElement(
                    "ul",
                    *bullet_nodes,
                    style={
                        "list-style": "none",
                        "margin": f"{SPACE[8]} 0 {SPACE[16]} 0",
                        "padding": "0",
                        "border-top": f"1px solid {COLORS['line_faint']}",
                    },
                )
            )

        sub_table = sub.get("table")
        if isinstance(sub_table, dict) and sub_table.get("rows"):
            sub_children.append(
                pf.CustomElement(
                    "div",
                    HairlineTable(
                        list(sub_table["columns"]),
                        rows=_clean_rows(list(sub_table["rows"])),
                        test_id=f"docs-subtable-{active_slug}-{sub['id']}",
                    ),
                    style={"width": "100%", "min-width": "0", "margin": f"{SPACE[16]} 0"},
                )
            )

        sub_callout = sub.get("callout")
        if isinstance(sub_callout, dict) and sub_callout.get("text"):
            sub_children.append(
                pf.Column(
                    MonoMeta(str(sub_callout.get("label", "TIP")), muted=True),
                    _rich_text(
                        str(sub_callout["text"]),
                        style=lambda: type_style("body", {"color": COLORS["fg_body"], "font-size": "15px"}),
                    ),
                    gap="xs",
                    align="stretch",
                    style={
                        "border-left": f"2px solid {COLORS['line_strong']}",
                        "background-color": COLORS["bg_base"],
                        "padding": f"{SPACE[12]} {SPACE[16]}",
                        "margin": f"{SPACE[12]} 0",
                    },
                )
            )

        sub_code = sub.get("code")
        if isinstance(sub_code, dict):
            sub_children.append(
                pf.CustomElement(
                    "div",
                    CodeBlock(
                        str(sub_code["code"]),
                        language=str(sub_code.get("lang", "python")),
                        filename=str(sub_code.get("filename", "")),
                        highlight_lines=tuple(sub_code.get("highlight", ())),
                        test_id=f"docs-subcode-{active_slug}-{sub['id']}",
                    ),
                    style={"margin-top": SPACE[12]},
                )
            )
        subsection_blocks.append(
            _doc_section(str(sub["id"]), pf.Column(*sub_children, gap="none", align="stretch"))
        )

    checklist_nodes: list[pf.VNode] = []
    if checklist:
        chk_rows = [
            pf.Row(
                pf.Text(
                    "✓",
                    as_="span",
                    style={
                        "font-family": FONTS["mono"],
                        "font-size": "13px",
                        "color": COLORS["state_ok"],
                        "min-width": "20px",
                    },
                ),
                _rich_text(item, style=lambda: type_style("body", {"color": COLORS["fg_body"], "font-size": "15px"})),
                gap="sm",
                align="baseline",
                wrap=False,
                style={"padding": f"{SPACE[12]} 0", "border-bottom": f"1px solid {COLORS['line_faint']}"},
            )
            for item in checklist
        ]
        checklist_nodes.append(
            _doc_section(
                "checklist",
                _anchor_heading("Best-Practice Checklist", "checklist"),
                pf.Column(
                    *chk_rows,
                    gap="none",
                    align="stretch",
                    style={"border-top": f"1px solid {COLORS['line_faint']}"},
                    test_id="docs-checklist",
                ),
            )
        )

    pitfall_nodes: list[pf.VNode] = []
    if pitfalls:
        pitfall_rows = [
            pf.Column(
                pf.Row(
                    MonoMeta("MISTAKE"),
                    _rich_text(p["mistake"], style=lambda: type_style("body", {"color": COLORS["fg_primary"], "font-size": "15px"})),
                    gap="md",
                    align="baseline",
                    wrap=True,
                ),
                pf.Row(
                    MonoMeta("FIX", muted=True),
                    _rich_text(p["fix"], style=lambda: type_style("body", {"color": COLORS["fg_muted"], "font-size": "15px"})),
                    gap="md",
                    align="baseline",
                    wrap=True,
                ),
                gap="xs",
                align="stretch",
                style={
                    "padding": f"{SPACE[16]} 0",
                    "border-bottom": f"1px solid {COLORS['line_faint']}",
                },
            )
            for p in pitfalls
        ]
        pitfall_nodes.append(
            _doc_section(
                "pitfalls",
                _anchor_heading("Common Pitfalls & Fixes", "pitfalls"),
                pf.Column(
                    *pitfall_rows,
                    gap="none",
                    align="stretch",
                    style={"border-top": f"1px solid {COLORS['line_faint']}"},
                    test_id="docs-pitfalls",
                ),
            )
        )

    callout = pf.Column(
        MonoMeta("NOTE", muted=True),
        _rich_text(
            str(sec.get("note", "")),
            style=lambda: type_style("body", {"color": COLORS["fg_body"]}),
        ),
        gap="xs",
        align="stretch",
        style={
            "border-left": f"2px solid {COLORS['fg_primary']}",
            "background-color": COLORS["bg_base"],
            "padding": f"{SPACE[16]} {SPACE[24]}",
            "margin-top": SPACE[16],
        },
        test_id="docs-callout-note",
    )

    related_row = (
        pf.Column(
            MonoMeta("RELATED GUIDES"),
            pf.Row(
                *[TextLink(lbl, to=f"/docs/{rslug}", test_id=f"docs-rel-{rslug}") for rslug, lbl in related],
                gap="lg",
                wrap=True,
            ),
            gap="xs",
            align="stretch",
            style={"margin-top": SPACE[32]},
        )
        if related
        else pf.CustomElement("span")
    )

    prev_next_row = pf.Row(
        TextLink(
            f"Previous: {prev_sec['title']}" if prev_sec else "",
            to=f"/docs/{prev_sec['slug']}" if prev_sec else "/docs",
            arrow=False,
            test_id="docs-prev-link",
            style={"display": "inline-flex" if prev_sec else "none"},
        ),
        TextLink(
            f"Next: {next_sec['title']}" if next_sec else "",
            to=f"/docs/{next_sec['slug']}" if next_sec else "/docs",
            test_id="docs-next-link",
            style={"display": "inline-flex" if next_sec else "none"},
        ),
        justify="between",
        align="center",
        wrap=True,
        gap="md",
        style={"padding-top": SPACE[32], "margin-top": SPACE[32], "border-top": f"1px solid {COLORS['line_faint']}"},
    )

    example_section = (
        _doc_section(
            "example",
            _anchor_heading("Complete Example", "example"),
            CodeBlock(
                str(sec["code"]),
                language=str(sec["lang"]),
                filename=str(sec["filename"]),
                highlight_lines=tuple(sec.get("highlight", ())),  # type: ignore[arg-type]
                test_id=f"docs-code-{active_slug}",
            ),
            *(
                [
                    pf.Column(
                        MonoMeta("HOW THIS EXAMPLE WORKS · LINE BY LINE"),
                        _numbered_steps_block(walkthrough, test_id="docs-walkthrough"),
                        gap="xs",
                        align="stretch",
                        style={"margin-top": SPACE[16]},
                    )
                ]
                if walkthrough
                else []
            ),
            *(
                [
                    pf.CustomElement(
                        "div",
                        CodeBlock(
                            str(secondary_code["code"]),
                            language=str(secondary_code["lang"]),
                            filename=str(secondary_code["filename"]),
                            test_id=f"docs-code-secondary-{active_slug}",
                        ),
                        style={"margin-top": SPACE[16]},
                    )
                ]
                if secondary_code
                else []
            ),
        )
        if "code" in sec
        else None
    )

    article_children: list[pf.VNode] = [
        pf.Row(
            MonoMeta(f"Docs / {sec['group']} / {sec['title']}", test_id="docs-breadcrumbs"),
            MonoMeta(str(sec.get("read_time", "V0.1.0A1"))),
            justify="between",
            align="center",
            wrap=True,
            gap="sm",
        ),
        pf.Heading(
            str(sec["title"]),
            level=1,
            test_id="docs-active-heading",
            style=lambda: type_style("h1", {"margin-top": SPACE[16], "margin-bottom": SPACE[16]}),
        ),
        _rich_text(
            str(sec["summary"]),
            style=lambda: type_style("body_l", {"color": COLORS["fg_muted"], "max-width": "68ch"}),
        ),
        mental_model_box,
        *audience_nodes,
        _doc_section(
            "overview",
            _anchor_heading("Overview", "overview"),
            _rich_text(
                str(sec["body"]),
                style=lambda: type_style("body", {"max-width": "70ch"}),
            ),
        ),
        *subsection_blocks,
        _doc_section(
            "api-reference",
            _anchor_heading("API Reference", "api-reference"),
            HairlineTable([("api", "Symbol / Command"), ("role", "Purpose")], rows=rows),
        ),
        *([example_section] if example_section is not None else []),
        *checklist_nodes,
        *pitfall_nodes,
        _doc_section("notes", _anchor_heading("Runtime Note", "notes"), callout),
        related_row,
        prev_next_row,
    ]

    article = pf.CustomElement(
        "article",
        *article_children,
        style={
            "width": "100%",
            "max-width": "760px",
            "min-width": "0",
            "box-sizing": "border-box",
        },
        test_id="docs-article",
    )

    def _responsive_docs_shell() -> pf.VNode:
        if is_desktop():
            _attach_desktop_scrollspy()
            return pf.CustomElement(
                "div",
                pf.Sidebar(
                    sidebar_inner,
                    style={
                        "width": "260px",
                        "min-width": "260px",
                        "background-color": COLORS["bg_void"],
                        "border": "none",
                        "border-right": f"1px solid {COLORS['line_faint']}",
                        "border-radius": "0px",
                        "padding": f"0 {SPACE[24]} {SPACE[24]} 0",
                        "position": "sticky",
                        "top": "80px",
                        "max-height": "calc(100vh - 96px)",
                        "overflow-y": "auto",
                        "overscroll-behavior": "contain",
                        "scrollbar-width": "none",
                        "align-self": "flex-start",
                    },
                    test_id="docs-sidebar",
                ),
                pf.CustomElement("div", article, style={"min-width": "0"}),
                pf.CustomElement(
                    "aside",
                    on_this_page_links,
                    props={"aria-label": "On this page"},
                    style={
                        "width": "200px",
                        "min-width": "200px",
                        "position": "sticky",
                        "top": "80px",
                        "max-height": "calc(100vh - 96px)",
                        "overflow-y": "auto",
                        "overscroll-behavior": "contain",
                        "scrollbar-width": "none",
                        "align-self": "flex-start",
                        "border-left": f"1px solid {COLORS['line_faint']}",
                        "padding-left": SPACE[24],
                        "padding-bottom": SPACE[24],
                    },
                    test_id="docs-toc-aside",
                ),
                style={
                    "display": "grid",
                    "grid-template-columns": "260px minmax(0, 1fr) 200px",
                    "gap": SPACE[48],
                    "width": "100%",
                    "align-items": "start",
                },
            )
        return pf.Column(
            Disclosure("Contents", sidebar_inner, default_open=False, test_id="docs-mobile-contents"),
            Disclosure("On this page", on_this_page_links, default_open=False, test_id="docs-mobile-toc"),
            article,
            gap="md",
            align="stretch",
            style={"width": "100%", "min-width": "0"},
        )

    return AppShell(
        pf.CustomElement(
            "div",
            pf.Dynamic(_responsive_docs_shell, key_fn=lambda: is_desktop()),
            style=lambda: container_style(
                extra={"padding-top": SPACE[48], "padding-bottom": SPACE[96]}
            ),
            test_id="docs-workspace",
        ),
        route_path="/docs",
        page_title="PyFront",
    )
