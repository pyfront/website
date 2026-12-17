"""Monochrome editorial UI primitives strictly driven by `theme.tokens`."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

import pyfront as pf

from theme.tokens import (
    COLORS,
    FONTS,
    MOTION,
    SPACE,
    chapter_padding_y,
    container_style,
    is_desktop,
    is_mobile,
    primary_btn_style,
    secondary_btn_style,
    type_style,
)


def Rule(*, strong: bool = False, margin: str = "0") -> pf.VNode:
    """Crisp 1px structural hairline rule (zero radius)."""
    return pf.CustomElement(
        "div",
        props={"aria-hidden": "true"},
        style={
            "width": "100%",
            "height": "1px",
            "background-color": COLORS["line_strong"] if strong else COLORS["line_faint"],
            "margin": margin,
            "flex-shrink": "0",
        },
    )


def MonoMeta(text: Any, *, muted: bool = False, test_id: str | None = None) -> pf.VNode:
    """Monospace uppercase metadata label (`mono.meta`)."""
    col = COLORS["fg_muted"] if muted else COLORS["fg_subtle"]
    return pf.Text(
        text,
        style=type_style("mono_meta", {"color": col}),
        test_id=test_id,
    )


def ChapterMarker(number: str, label: str, *, test_id: str | None = None) -> pf.VNode:
    """Margin-column chapter indicator (`01 — STATEMENT`)."""
    return MonoMeta(f"{number} — {label}", test_id=test_id)


def ChapterSection(
    *children: Any,
    number: str,
    label: str,
    alt_bg: bool = False,
    border_top: bool = True,
    max_width: int = 1440,
    test_id: str | None = None,
) -> pf.VNode:
    """Alternating `bg.void` / `bg.base` chapter band with margin-column marker."""
    bg = COLORS["bg_base"] if alt_bg else COLORS["bg_void"]
    return pf.CustomElement(
        "section",
        pf.CustomElement(
            "div",
            pf.CustomElement("div", *children, style={"min-width": "0"}),
            style=lambda: container_style(max_width=max_width),
        ),
        style=lambda: {
            "width": "100%",
            "background-color": bg,
            "padding-top": chapter_padding_y(),
            "padding-bottom": chapter_padding_y(),
            "border-top": f"1px solid {COLORS['line_faint']}" if border_top else "none",
            "box-sizing": "border-box",
        },
        test_id=test_id,
    )


def PageHeader(
    number: str,
    route_label: str,
    title: str,
    description: str,
    *,
    test_id: str | None = None,
) -> pf.VNode:
    """Standard monograph page header band (`03 / PLAYGROUND`, h1, lead, hairline)."""
    return pf.CustomElement(
        "section",
        pf.CustomElement(
            "div",
            pf.Heading(
                title,
                level=1,
                style=lambda: type_style("h1", {"margin-top": "0", "max-width": "18ch"}),
                test_id=f"{test_id}-title" if test_id else None,
            ),
            pf.Text(
                description,
                style=lambda: type_style(
                    "body_l",
                    {"color": COLORS["fg_muted"], "margin-top": SPACE[16], "max-width": "64ch"},
                ),
            ),
            style=lambda: container_style(
                extra={"padding-top": SPACE[64], "padding-bottom": SPACE[48]}
            ),
        ),
        Rule(),
        style={"width": "100%", "background-color": COLORS["bg_void"]},
        test_id=test_id,
    )


def StatusDot(kind: str = "ok", *, label: str | None = None) -> pf.VNode:
    """Circular status dot (<= 8px). Only ok/err use color; roadmap uses shape."""
    dot_style: dict[str, str] = {
        "display": "inline-block",
        "width": "7px",
        "height": "7px",
        "border-radius": "50%",
        "flex-shrink": "0",
    }
    if kind == "ok":
        dot_style["background-color"] = COLORS["state_ok"]
    elif kind == "err":
        dot_style["background-color"] = COLORS["state_err"]
    elif kind == "shipped":
        dot_style["background-color"] = COLORS["fg_primary"]
    elif kind == "in_progress":
        dot_style["border"] = f"2px solid {COLORS['fg_primary']}"
        dot_style["background-color"] = COLORS["bg_void"]
    elif kind == "planned":
        dot_style["border"] = f"1px solid {COLORS['fg_muted']}"
        dot_style["background-color"] = "transparent"
    else:  # exploring
        dot_style["border"] = f"1px dotted {COLORS['fg_subtle']}"
        dot_style["background-color"] = "transparent"

    dot = pf.CustomElement("span", props={"aria-hidden": "true"}, style=dot_style)
    if not label:
        return dot
    return pf.Row(
        dot,
        pf.CustomElement(
            "span",
            label,
            style={
                "font-family": FONTS["mono"],
                "font-size": "12px",
                "letter-spacing": "0.06em",
                "text-transform": "uppercase",
                "color": COLORS["state_err"] if kind == "err" else COLORS["fg_body"],
            },
        ),
        gap="xs",
        align="center",
        wrap=False,
    )


def PrimaryButton(
    label: Any,
    *,
    on_click: Callable[..., Any] | None = None,
    disabled: Any = False,
    style: dict[str, Any] | Callable[[], dict[str, Any]] | None = None,
    test_id: str | None = None,
) -> pf.VNode:
    def _st() -> dict[str, Any]:
        extra = style() if callable(style) else style
        return primary_btn_style(extra)

    return pf.Button(
        label,
        variant="primary",
        on_click=on_click,
        disabled=disabled,
        style=_st,
        test_id=test_id,
    )


def SecondaryButton(
    label: Any,
    *,
    on_click: Callable[..., Any] | None = None,
    disabled: Any = False,
    style: dict[str, Any] | Callable[[], dict[str, Any]] | None = None,
    test_id: str | None = None,
) -> pf.VNode:
    def _st() -> dict[str, Any]:
        extra = style() if callable(style) else style
        return secondary_btn_style(extra)

    return pf.Button(
        label,
        variant="secondary",
        on_click=on_click,
        disabled=disabled,
        style=_st,
        test_id=test_id,
    )


def TextLink(
    label: str,
    *,
    to: str,
    arrow: bool = True,
    style: dict[str, Any] | Callable[[], dict[str, Any]] | None = None,
    test_id: str | None = None,
) -> pf.VNode:
    """Internal editorial link with subtle underline and optional `→` arrow."""

    def _st() -> dict[str, Any]:
        base: dict[str, Any] = {
            "color": COLORS["fg_primary"],
            "font-family": FONTS["display"],
            "font-size": "15px",
            "font-weight": "500",
            "text-decoration": "underline",
            "text-underline-offset": "4px",
            "text-decoration-color": "rgba(255, 255, 255, 0.4)",
            "min-height": "44px",
            "display": "inline-flex",
            "align-items": "center",
            "gap": SPACE[8],
            "transition": f"color {MOTION['fast']}",
            "align-self": "flex-start",
        }
        if style is not None:
            base.update(style() if callable(style) else style)
        return base

    text = f"{label} →" if arrow else label
    return pf.Link(text, to=to, active_class="", style=_st, test_id=test_id)


def ExternalLink(
    label: str,
    *,
    href: str,
    arrow: bool = True,
    style: dict[str, Any] | Callable[[], dict[str, Any]] | None = None,
    test_id: str | None = None,
) -> pf.VNode:
    """Native `<a href>` link bypassing PyFront SPA router interception."""

    def _st() -> dict[str, Any]:
        base: dict[str, Any] = {
            "color": COLORS["fg_primary"],
            "font-family": FONTS["display"],
            "font-size": "15px",
            "font-weight": "500",
            "text-decoration": "underline",
            "text-underline-offset": "4px",
            "text-decoration-color": "rgba(255, 255, 255, 0.4)",
            "min-height": "44px",
            "display": "inline-flex",
            "align-items": "center",
            "gap": SPACE[8],
            "cursor": "pointer",
            "transition": f"color {MOTION['fast']}",
            "align-self": "flex-start",
        }
        if style is not None:
            base.update(style() if callable(style) else style)
        return base

    text = f"{label} ↗" if arrow else label
    return pf.VNode(
        type="Link",
        props={"href": href, "class_name": "pf-ext-link", "style": _st, "test_id": test_id},
        children=(text,),
    )


def BuiltWithPyFrontBadge(*, href: str, test_id: str | None = None) -> pf.VNode:
    """Compact framework attribution link styled with the shared monochrome tokens."""
    return pf.VNode(
        type="Link",
        props={
            "href": href,
            "class_name": "pf-ext-link",
            "style": {"display": "inline-flex", "text-decoration": "none"},
            "test_id": test_id,
        },
        children=(
            pf.Badge(
                "Built with PyFront",
                variant="neutral",
                style={
                    "border-radius": "2px",
                    "font-family": FONTS["display"],
                    "font-size": "13px",
                    "font-weight": "500",
                    "min-height": "36px",
                    "padding": f"0 {SPACE[12]}",
                    "white-space": "nowrap",
                },
            ),
        ),
    )


def InstallCommand(command: str, *, copy_text_override: str | None = None, test_id: str = "install-cmd") -> pf.VNode:
    """Hairline mono command strip with `COPY` / `COPIED` button + live region."""
    copied = pf.state(False)
    payload = copy_text_override or command

    async def _copy() -> None:
        try:
            ok = await pf.browser.clipboard.copy_text(payload)
            if ok:
                copied.set(True)
                pf.push_toast("Install command copied.", variant="success", duration_ms=1500)
                pf.browser.set_timeout(1500, lambda: copied.set(False))
            else:
                pf.push_toast("Clipboard unavailable.", variant="warning")
        except Exception:  # noqa: BLE001
            pf.push_toast("Clipboard unavailable.", variant="warning")

    return pf.Row(
        pf.Text(
            "$",
            style={
                "font-family": FONTS["mono"],
                "font-size": "14px",
                "color": COLORS["fg_subtle"],
                "margin": "0",
                "flex-shrink": "0",
            },
        ),
        pf.Text(
            command,
            style={
                "font-family": FONTS["mono"],
                "font-size": "13px" if is_mobile() else "14px",
                "color": COLORS["fg_primary"],
                "margin": "0",
                "white-space": "nowrap",
                "overflow": "hidden",
                "text-overflow": "ellipsis",
                "min-width": "0",
                "flex": "1",
            },
        ),
        pf.Button(
            lambda: "COPIED" if copied.value else "COPY",
            variant="ghost",
            aria_label="Copy install command",
            on_click=_copy,
            test_id=f"{test_id}-copy",
            style=lambda: {
                "background-color": COLORS["fg_primary"] if copied.value else "transparent",
                "color": "#000000" if copied.value else COLORS["fg_muted"],
                "border": "none",
                "border-left": f"1px solid {COLORS['line_strong']}",
                "border-radius": "0px",
                "font-family": FONTS["mono"],
                "font-size": "11px",
                "letter-spacing": "0.08em",
                "min-height": "44px",
                "padding": f"0 {SPACE[16]}",
                "cursor": "pointer",
                "white-space": "nowrap",
            },
        ),
        pf.CustomElement(
            "span",
            lambda: "Copied to clipboard" if copied.value else "",
            props={"aria-live": "polite"},
            style={"position": "absolute", "width": "1px", "height": "1px", "overflow": "hidden", "clip": "rect(0 0 0 0)"},
        ),
        align="center",
        gap="sm",
        wrap=False,
        style={
            "position": "relative",
            "background-color": COLORS["bg_base"],
            "border": f"1px solid {COLORS['line_strong']}",
            "border-radius": "2px",
            "padding-left": SPACE[16],
            "min-height": "44px",
            "width": "100%",
            "max-width": "100%",
            "min-width": "0",
            "box-sizing": "border-box",
        },
        test_id=test_id,
    )


def TabsBar(
    items: list[tuple[str, str]] | tuple[tuple[str, str], ...],
    active_state: pf.State[str],
    *,
    test_id_prefix: str = "tab",
) -> pf.VNode:
    """Underlined mono tab strip (`role="tablist"`) with >= 44px touch targets."""
    buttons = []
    for key, label in items:
        buttons.append(
            pf.Button(
                label,
                variant="ghost",
                on_click=lambda k=key: active_state.set(k),
                style=lambda k=key: {
                    "background-color": "transparent",
                    "color": COLORS["fg_primary"] if active_state.value == k else COLORS["fg_subtle"],
                    "border": "none",
                    "border-bottom": f"2px solid {COLORS['fg_primary'] if active_state.value == k else 'transparent'}",
                    "border-radius": "0px",
                    "font-family": FONTS["mono"],
                    "font-size": "12px",
                    "letter-spacing": "0.06em",
                    "text-transform": "uppercase",
                    "min-height": "44px",
                    "padding": f"0 {SPACE[12]}",
                    "cursor": "pointer",
                    "white-space": "nowrap",
                    "transition": f"color {MOTION['fast']}",
                },
                test_id=f"{test_id_prefix}-{key}",
            )
        )
    return pf.CustomElement(
        "div",
        *buttons,
        props={"role": "tablist"},
        style={
            "display": "flex",
            "flex-wrap": "wrap",
            "gap": SPACE[8],
            "border-bottom": f"1px solid {COLORS['line_faint']}",
            "width": "100%",
            "min-width": "0",
        },
    )


def HairlineTable(
    columns: list[tuple[str, str]],
    rows: list[dict[str, Any]] | Callable[[], list[dict[str, Any]]] | pf.State[Any],
    *,
    test_id: str | None = None,
) -> pf.VNode:
    """Monochrome hairline table wrapper (`0px` radius, horizontal scroll on mobile)."""
    return pf.CustomElement(
        "div",
        pf.Table(
            columns,
            rows=rows,
            style={
                "border-radius": "0px",
                "background-color": COLORS["bg_void"],
                "border-color": COLORS["line_faint"],
                "width": "100%",
            },
            test_id=test_id,
        ),
        style={
            "width": "100%",
            "max-width": "100%",
            "overflow-x": "auto",
            "min-width": "0",
        },
    )


def Disclosure(
    label: str,
    content: Any,
    *,
    default_open: bool = False,
    test_id: str | None = None,
) -> pf.VNode:
    """Expandable hairline accordion section (`aria-expanded`)."""
    opened = pf.state(default_open)
    return pf.Column(
        pf.Button(
            pf.Row(
                pf.Text(label, as_="span", style={"font-weight": "500", "color": COLORS["fg_primary"], "margin": "0"}),
                pf.Text(
                    lambda: "−" if opened.value else "+",
                    as_="span",
                    style={"font-family": FONTS["mono"], "color": COLORS["fg_subtle"], "margin": "0"},
                ),
                justify="between",
                align="center",
                style={"width": "100%", "pointer-events": "none"},
            ),
            variant="ghost",
            aria_label=f"Toggle {label}",
            on_click=lambda: opened.toggle(),
            style={
                "width": "100%",
                "min-height": "44px",
                "background-color": COLORS["bg_base"],
                "border": f"1px solid {COLORS['line_faint']}",
                "border-radius": "2px",
                "padding": f"{SPACE[8]} {SPACE[16]}",
                "cursor": "pointer",
                "text-align": "left",
                "justify-content": "space-between",
            },
            test_id=f"{test_id}-toggle" if test_id else None,
        ),
        pf.Show(
            pf.CustomElement(
                "div",
                content,
                style={"padding-top": SPACE[12]},
            ),
            when=opened,
        ),
        gap="none",
        align="stretch",
        test_id=test_id,
    )


def AsymmetricRow(
    left: pf.VNode,
    right: pf.VNode,
    *,
    split: str = "5/7",
    collapse_below: str = "md",
    gap: str = SPACE[32],
    align_items: str = "start",
    test_id: str | None = None,
) -> pf.VNode:
    """Asymmetric 12-column editorial grid (`5/7`, `4/8`, `3/9`) driven by Python viewport state."""
    template_map = {
        "2/10": "minmax(0, 2fr) minmax(0, 10fr)",
        "3/9": "minmax(0, 3fr) minmax(0, 9fr)",
        "4/8": "minmax(0, 4fr) minmax(0, 8fr)",
        "5/7": "minmax(0, 5fr) minmax(0, 7fr)",
        "6/6": "minmax(0, 6fr) minmax(0, 6fr)",
    }

    def _grid_cols() -> str:
        collapsed = is_mobile() if collapse_below == "md" else not is_desktop()
        if collapsed:
            return "minmax(0, 1fr)"
        return template_map.get(split, "minmax(0, 5fr) minmax(0, 7fr)")

    return pf.CustomElement(
        "div",
        left,
        right,
        style=lambda: {
            "display": "grid",
            "grid-template-columns": _grid_cols(),
            "gap": SPACE[24] if is_mobile() else gap,
            "align-items": align_items,
            "width": "100%",
            "min-width": "0",
            "box-sizing": "border-box",
        },
        test_id=test_id,
    )


def LazyMount(
    target_id: str,
    render_fn: Callable[[], pf.VNode],
    *,
    placeholder_text: str = "Preparing interactive exhibit...",
    min_height: str = "360px",
) -> pf.VNode:
    """Mount heavy WebGL/Canvas exhibits when intersecting viewport via `observe_intersection`."""
    mounted = pf.state(False, name=f"lazy_{target_id}")

    def _on_intersect(info: dict[str, Any]) -> None:
        if bool(info.get("is_intersecting")):
            mounted.set(True)

    pf.browser.observe_intersection(target_id, _on_intersect, threshold=0.05)

    return pf.CustomElement(
        "div",
        pf.Show(
            pf.Dynamic(render_fn),
            when=mounted,
            fallback=pf.CustomElement(
                "div",
                MonoMeta(placeholder_text),
                style={
                    "min-height": min_height,
                    "display": "flex",
                    "align-items": "center",
                    "justify-content": "center",
                    "border": f"1px solid {COLORS['line_faint']}",
                    "background-color": COLORS["bg_base"],
                },
            ),
        ),
        test_id=target_id,
        style={"width": "100%", "min-width": "0"},
    )
