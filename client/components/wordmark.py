"""Single-color geometric front-edge mark (`▍`) and two-tone PyFront wordmark."""

from __future__ import annotations

import pyfront as pf
from pyfront import svg as pf_svg

from theme.tokens import COLORS, FONTS


def front_mark_svg(size: int = 24, *, test_id: str | None = None) -> pf_svg.SVG:
    """Single-color SVG mark built from simple front-edge bracket & bar geometry."""
    return pf_svg.SVG(
        pf_svg.Rect(3, 3, 5, 18, fill=COLORS["fg_primary"]),
        pf_svg.Polygon(
            points=((12, 3), (20, 3), (20, 12), (16, 12), (16, 7), (12, 7)),
            fill="rgba(255, 255, 255, 0.55)",
        ),
        pf_svg.Rect(12, 16, 4, 5, fill=COLORS["fg_primary"]),
        width=size,
        height=size,
        view_box="0 0 24 24",
        aria_label="PyFront front-edge emblem",
        test_id=test_id,
    )


def Wordmark(
    *,
    mark_size: int = 24,
    font_size: str = "18px",
    show_version: bool = False,
    test_id: str | None = None,
) -> pf.VNode:
    """PyFront two-tone wordmark: full-white 'Py' + 55% 'Front'."""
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
    items: list[pf.VNode] = [front_mark_svg(mark_size), word]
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
