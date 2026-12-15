"""Single source of truth for Monochrome Cinematic Engineering design tokens."""

from __future__ import annotations

from typing import Any

import pyfront as pf

viewport_width: pf.State[int] = pf.state(1280, name="viewport_width")
scroll_y: pf.State[float] = pf.state(0.0, name="scroll_y")
mobile_nav_open: pf.State[bool] = pf.state(False, name="mobile_nav_open")
search_open: pf.State[bool] = pf.state(False, name="search_open")
motion_enabled: pf.State[bool] = pf.state(True, name="motion_enabled")

COLORS: dict[str, str] = {
    "bg_void": "#080808",
    "bg_base": "#111111",
    "bg_raised": "#181818",
    "fg_primary": "#FFFFFF",
    "fg_body": "#E8E8E8",
    "fg_muted": "#BDBDBD",
    "fg_subtle": "#8A8A8A",  # >= 4.5:1 AA on #080808 and #111111
    "fg_decor": "#777777",  # decorative numerals & line numbers only
    "line_faint": "rgba(255, 255, 255, 0.08)",
    "line_strong": "rgba(255, 255, 255, 0.18)",
    "state_ok": "#7FD99A",
    "state_err": "#FF7A7A",
}

FONTS: dict[str, str] = {
    "display": '"Inter Tight", "Helvetica Neue", Arial, system-ui, sans-serif',
    "mono": '"JetBrains Mono", ui-monospace, "SF Mono", Menlo, Consolas, monospace',
    "editorial": 'Georgia, "Times New Roman", serif',
}

SPACE: dict[int, str] = {
    4: "4px",
    8: "8px",
    12: "12px",
    16: "16px",
    24: "24px",
    32: "32px",
    48: "48px",
    64: "64px",
    96: "96px",
    144: "144px",
    224: "224px",
}

BREAKPOINTS: dict[str, int] = {
    "sm": 480,
    "md": 768,
    "lg": 1100,
    "xl": 1440,
}

MOTION: dict[str, str] = {
    "fast": "120ms ease-out",
    "base": "240ms ease-in-out",
    "slow": "600ms cubic-bezier(0.2, 0.7, 0.2, 1)",
    "cinematic": "1200ms cubic-bezier(0.2, 0.7, 0.2, 1)",
}


def is_mobile() -> bool:
    return viewport_width.value < BREAKPOINTS["md"]


def is_tablet() -> bool:
    return BREAKPOINTS["md"] <= viewport_width.value < BREAKPOINTS["lg"]


def is_desktop() -> bool:
    return viewport_width.value >= BREAKPOINTS["lg"]


def chapter_padding_y() -> str:
    if is_mobile():
        return SPACE[64]
    if is_tablet():
        return SPACE[96]
    return SPACE[144]


def outer_padding_x() -> str:
    return SPACE[24] if is_mobile() else SPACE[48]


def type_style(role: str, extra: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return CSS style dict matching the Section 4.2 typographic scale."""
    styles: dict[str, dict[str, Any]] = {
        "display_xl": {
            "font-family": FONTS["display"],
            "font-size": "clamp(64px, 11vw, 176px)",
            "font-weight": "600",
            "line-height": "0.88",
            "letter-spacing": "-0.05em",
            "color": COLORS["fg_primary"],
            "margin": "0",
        },
        "display_l": {
            "font-family": FONTS["display"],
            "font-size": "clamp(44px, 6.2vw, 96px)",
            "font-weight": "600",
            "line-height": "0.95",
            "letter-spacing": "-0.04em",
            "color": COLORS["fg_primary"],
            "margin": "0",
        },
        "h1": {
            "font-family": FONTS["display"],
            "font-size": "clamp(36px, 4vw, 56px)",
            "font-weight": "600",
            "line-height": "1.02",
            "letter-spacing": "-0.03em",
            "color": COLORS["fg_primary"],
            "margin": "0",
        },
        "h2": {
            "font-family": FONTS["display"],
            "font-size": "clamp(28px, 2.6vw, 36px)",
            "font-weight": "600",
            "line-height": "1.1",
            "letter-spacing": "-0.02em",
            "color": COLORS["fg_primary"],
            "margin": "0",
        },
        "h3": {
            "font-family": FONTS["display"],
            "font-size": "clamp(20px, 1.6vw, 22px)",
            "font-weight": "600",
            "line-height": "1.25",
            "letter-spacing": "-0.01em",
            "color": COLORS["fg_primary"],
            "margin": "0",
        },
        "body_l": {
            "font-family": FONTS["display"],
            "font-size": "clamp(18px, 1.4vw, 20px)",
            "font-weight": "400",
            "line-height": "1.55",
            "letter-spacing": "0",
            "color": COLORS["fg_body"],
            "margin": "0",
        },
        "body": {
            "font-family": FONTS["display"],
            "font-size": "16px",
            "font-weight": "400",
            "line-height": "1.65",
            "letter-spacing": "0",
            "color": COLORS["fg_body"],
            "margin": "0",
        },
        "caption": {
            "font-family": FONTS["display"],
            "font-size": "13px",
            "font-weight": "400",
            "line-height": "1.5",
            "letter-spacing": "0.01em",
            "color": COLORS["fg_muted"],
            "margin": "0",
        },
        "mono_meta": {
            "font-family": FONTS["mono"],
            "font-size": "12px",
            "font-weight": "500",
            "line-height": "1.4",
            "letter-spacing": "0.08em",
            "text-transform": "uppercase",
            "color": COLORS["fg_subtle"],
            "margin": "0",
        },
        "mono_code": {
            "font-family": FONTS["mono"],
            "font-size": "13px" if is_mobile() else "14px",
            "font-weight": "400",
            "line-height": "1.7",
            "letter-spacing": "0",
            "color": COLORS["fg_body"],
            "margin": "0",
        },
    }
    out = dict(styles[role])
    if extra:
        out.update(extra)
    return out


def container_style(
    max_width: int = 1440,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Bounded architectural grid container honoring outer editorial margins."""
    out: dict[str, Any] = {
        "max-width": f"{max_width}px",
        "width": "100%",
        "margin": "0 auto",
        "padding-left": outer_padding_x(),
        "padding-right": outer_padding_x(),
        "box-sizing": "border-box",
        "min-width": "0",
    }
    if extra:
        out.update(extra)
    return out


def primary_btn_style(extra: dict[str, Any] | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {
        "background-color": COLORS["fg_primary"],
        "color": "#000000",
        "border": f"1px solid {COLORS['fg_primary']}",
        "border-radius": "2px",
        "font-family": FONTS["display"],
        "font-size": "14px",
        "font-weight": "600",
        "min-height": "44px",
        "padding": f"0 {SPACE[24]}",
        "cursor": "pointer",
        "white-space": "nowrap",
        "text-decoration": "none",
        "display": "inline-flex",
        "align-items": "center",
        "justify-content": "center",
        "box-sizing": "border-box",
        "transition": f"background-color {MOTION['fast']}, border-color {MOTION['fast']}",
        "align-self": "flex-start",
    }
    if extra:
        out.update(extra)
    return out


def secondary_btn_style(extra: dict[str, Any] | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {
        "background-color": "transparent",
        "color": COLORS["fg_primary"],
        "border": f"1px solid {COLORS['line_strong']}",
        "border-radius": "2px",
        "font-family": FONTS["display"],
        "font-size": "14px",
        "font-weight": "500",
        "min-height": "44px",
        "padding": f"0 {SPACE[24]}",
        "cursor": "pointer",
        "white-space": "nowrap",
        "text-decoration": "none",
        "display": "inline-flex",
        "align-items": "center",
        "justify-content": "center",
        "box-sizing": "border-box",
        "transition": f"border-color {MOTION['fast']}, background-color {MOTION['fast']}",
        "align-self": "flex-start",
    }
    if extra:
        out.update(extra)
    return out


def input_field_style(extra: dict[str, Any] | None = None) -> dict[str, Any]:
    out: dict[str, Any] = {
        "background-color": COLORS["bg_raised"],
        "color": COLORS["fg_primary"],
        "border": f"1px solid {COLORS['line_strong']}",
        "border-radius": "2px",
        "min-height": "44px",
        "padding": f"10px {SPACE[16]}",
        "font-family": FONTS["display"],
        "font-size": "15px",
        "width": "100%",
        "box-sizing": "border-box",
        "transition": f"border-color {MOTION['fast']}",
    }
    if extra:
        out.update(extra)
    return out
