"""Official top-left geometric P logo mark paired with two-tone PyFront wordmark."""

from __future__ import annotations

import pyfront as pf

from theme.tokens import COLORS, FONTS


def front_mark_logo(size: int = 24, *, test_id: str | None = None) -> pf.VNode:
    """Authentic transparent white P monogram served from `/assets/brand/pyfront-p.png`."""
    width_px = max(16, round(size * (310 / 275)))
    return pf.CustomElement(
        "span",
        props={"role": "img", "aria-label": "PyFront logo"},
        style={
            "display": "inline-block",
            "width": f"{width_px}px",
            "height": f"{size}px",
            "background-image": "url('/assets/brand/pyfront-p.png')",
            "background-size": "contain",
            "background-repeat": "no-repeat",
            "background-position": "center",
            "flex-shrink": "0",
            "pointer-events": "none",
        },
        test_id=test_id,
    )


def Wordmark(
    *,
    mark_size: int = 24,
    font_size: str = "18px",
    show_version: bool = False,
    test_id: str | None = None,
) -> pf.VNode:
    """PyFront header brand mark: authentic P logo + two-tone 'PyFront' wordmark."""
    word = pf.CustomElement(
        "span",
        pf.CustomElement("span", "Py", style={"color": COLORS["fg_primary"]}),
        pf.CustomElement("span", "Front", style={"color": "rgba(255, 255, 255, 0.55)"}),
        style={
            "font-family": FONTS["display"],
            "font-weight": "600",
            "font-size": font_size,
            "letter-spacing": "-0.03em",
            "line-height": "1",
        },
    )
    items: list[pf.VNode] = [front_mark_logo(mark_size), word]
    if show_version:
        items.append(
            pf.CustomElement(
                "span",
                "v0.1.0a1",
                style={
                    "font-family": FONTS["mono"],
                    "font-size": "11px",
                    "letter-spacing": "0.06em",
                    "color": COLORS["fg_subtle"],
                    "margin-left": "4px",
                },
            )
        )
    return pf.Row(*items, gap="sm", align="center", wrap=False, test_id=test_id)
