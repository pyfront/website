"""Global application shell: SkipLink, sticky Header, MobileMenu, SearchPalette, Footer."""

from __future__ import annotations

import pyfront as pf

from components.primitives import ExternalLink, MonoMeta, Rule, StatusDot
from components.wordmark import Wordmark
from pages.docs_data import DOCS_SECTIONS, section_matches
from theme.tokens import (
    COLORS,
    FONTS,
    MOTION,
    SPACE,
    container_style,
    input_field_style,
    is_desktop,
    is_mobile,
    mobile_nav_open,
    primary_btn_style,
    scroll_y,
    search_open,
    type_style,
    viewport_width,
)

GITHUB_URL = "https://github.com/pyfront/pyfront"
PYPI_URL = "https://pypi.org/project/pyfront-web/"

INSTALL_CMD = "pip install pyfront-web"

NAV_ITEMS: tuple[tuple[str, str], ...] = (
    ("/features", "Features"),
    ("/playground", "Playground"),
    ("/docs", "Docs"),
    ("/examples", "Examples"),
    ("/showcase", "Showcase"),
    ("/roadmap", "Roadmap"),
    ("/community", "Community"),
)

ROUTE_TITLES: dict[str, str] = {
    "/": "PyFront",
    "/features": "PyFront",
    "/playground": "PyFront",
    "/docs": "PyFront",
    "/examples": "PyFront",
    "/showcase": "PyFront",
    "/roadmap": "PyFront",
    "/community": "PyFront",
}


def SkipLink() -> pf.VNode:
    """First focusable control jumping cleanly to main content landmark."""
    return pf.VNode(
        type="Link",
        props={
            "href": "#main-content",
            "class_name": "pf-ext-link",
            "style": {
                "position": "absolute",
                "width": "1px",
                "height": "1px",
                "overflow": "hidden",
                "clip": "rect(0, 0, 0, 0)",
                "white-space": "nowrap",
            },
            "test_id": "skip-to-content",
        },
        children=("Skip to content",),
    )


def _header_nav_link(path: str, label: str) -> pf.VNode:
    def _is_active() -> bool:
        raw = pf.browser.location.path.strip("/")
        cur = f"/{raw}" if raw else "/"
        return cur == path or cur.startswith(f"{path}/")

    return pf.Link(
        label,
        to=path,
        active_class="",
        test_id=f"nav-{label.lower()}",
        style=lambda: {
            "color": COLORS["fg_primary"] if _is_active() else COLORS["fg_muted"],
            "border-bottom": f"1px solid {COLORS['fg_primary'] if _is_active() else 'transparent'}",
            "padding": "0 4px",
            "min-height": "44px",
            "display": "inline-flex",
            "align-items": "center",
            "font-family": FONTS["display"],
            "font-size": "14px",
            "font-weight": "500" if _is_active() else "400",
            "text-decoration": "none",
            "white-space": "nowrap",
            "transition": f"color {MOTION['fast']}",
        },
    )


def Header() -> pf.VNode:
    """Compact 56px sticky header becoming 88% opaque with bottom hairline on scroll."""
    brand = pf.Link(
        Wordmark(mark_size=20, font_size="17px", show_version=True),
        to="/",
        exact=True,
        active_class="",
        style={"text-decoration": "none", "min-height": "44px", "display": "inline-flex", "align-items": "center"},
        test_id="nav-brand",
    )

    nav_el = pf.Navigation(
        pf.Row(
            *[_header_nav_link(p, lbl) for p, lbl in NAV_ITEMS],
            gap="md",
            align="center",
            wrap=False,
        ),
        label="Primary Navigation",
    )

    actions = pf.Row(
        pf.Button(
            "Search /",
            variant="ghost",
            aria_label="Search documentation",
            on_click=lambda: search_open.set(True),
            test_id="header-search-btn",
            style={
                "background-color": "transparent",
                "color": COLORS["fg_muted"],
                "border": f"1px solid {COLORS['line_faint']}",
                "border-radius": "2px",
                "font-family": FONTS["mono"],
                "font-size": "11px",
                "letter-spacing": "0.06em",
                "min-height": "36px",
                "padding": f"0 {SPACE[12]}",
                "cursor": "pointer",
                "white-space": "nowrap",
            },
        ),
        ExternalLink(
            "PyPI",
            href=PYPI_URL,
            test_id="header-pypi-link",
            style={
                "color": COLORS["fg_muted"],
                "font-size": "14px",
                "text-decoration": "none",
                "padding": "0 4px",
            },
        ),
        ExternalLink(
            "GitHub",
            href=GITHUB_URL,
            test_id="header-github-link",
            style={
                "color": COLORS["fg_muted"],
                "font-size": "14px",
                "text-decoration": "none",
                "padding": "0 4px",
            },
        ),
        pf.Link(
            "Install",
            to="/docs/installation",
            active_class="",
            test_id="header-get-started",
            style=primary_btn_style(
                {
                    "min-height": "36px",
                    "padding": f"0 {SPACE[16]}",
                    "font-size": "13px",
                    "align-self": "center",
                }
            ),
        ),
        gap="sm",
        align="center",
        wrap=False,
    )

    menu_btn = pf.Button(
        lambda: "Close" if mobile_nav_open.value else "Menu",
        variant="ghost",
        aria_label="Toggle navigation menu",
        on_click=lambda: mobile_nav_open.set(not mobile_nav_open.peek()),
        test_id="mobile-menu-toggle",
        style={
            "background-color": "transparent",
            "color": COLORS["fg_primary"],
            "border": f"1px solid {COLORS['line_strong']}",
            "border-radius": "2px",
            "font-family": FONTS["mono"],
            "font-size": "12px",
            "text-transform": "uppercase",
            "min-height": "44px",
            "padding": f"0 {SPACE[16]}",
            "cursor": "pointer",
        },
    )

    return pf.CustomElement(
        "header",
        pf.CustomElement(
            "div",
            pf.Row(
                brand,
                pf.Show(nav_el, when=is_desktop),
                pf.Show(actions, when=is_desktop, fallback=menu_btn),
                justify="between",
                align="center",
                gap="md",
                wrap=False,
                style={"height": "56px"},
            ),
            style=lambda: container_style(),
        ),
        style=lambda: {
            "position": "sticky",
            "top": "0",
            "z-index": "45",
            "width": "100%",
            "background-color": "rgba(8, 8, 8, 0.96)" if scroll_y.value > 24 else COLORS["bg_void"],
            "backdrop-filter": "blur(12px)" if scroll_y.value > 24 else "none",
            "border-bottom": f"1px solid {COLORS['line_faint'] if scroll_y.value > 24 else 'rgba(255,255,255,0.04)'}",
            "transition": f"background-color {MOTION['fast']}, border-color {MOTION['fast']}",
        },
        test_id="app-header",
    )


def MobileMenu() -> pf.VNode:
    """Escape-dismissible fullscreen navigation overlay listing 01-07 numbered links."""
    entries: list[pf.VNode] = []
    for idx, (path, label) in enumerate(NAV_ITEMS, start=1):
        entries.append(
            pf.Link(
                pf.Row(
                    pf.Text(f"{idx:02d}", as_="span", style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_subtle"], "margin": "0"}),
                    pf.Text(label, as_="span", style=type_style("h2", {"margin": "0"})),
                    gap="md",
                    align="baseline",
                ),
                to=path,
                active_class="",
                style={
                    "display": "block",
                    "padding": f"{SPACE[12]} 0",
                    "border-bottom": f"1px solid {COLORS['line_faint']}",
                    "text-decoration": "none",
                },
                test_id=f"mobile-nav-{label.lower()}",
            )
        )

    return pf.Modal(
        pf.Column(
            *entries,
            pf.Row(
                ExternalLink("GitHub", href=GITHUB_URL, test_id="mobile-nav-github"),
                ExternalLink("PyPI", href=PYPI_URL, test_id="mobile-nav-pypi"),
                pf.Link(
                    "Install",
                    to="/docs/installation",
                    active_class="",
                    style=primary_btn_style(),
                    test_id="mobile-nav-install",
                ),
                justify="between",
                align="center",
                style={"padding-top": SPACE[16]},
            ),
            gap="none",
            align="stretch",
        ),
        open=mobile_nav_open,
        title="Navigation",
        on_close=lambda: mobile_nav_open.set(False),
        test_id="mobile-nav-drawer",
        style={
            "background-color": COLORS["bg_void"],
            "border": f"1px solid {COLORS['line_strong']}",
            "border-radius": "0px",
            "max-width": "640px",
        },
    )


def SearchPalette() -> pf.VNode:
    """Client-side docs command palette modal (`Search /`) over structured docs sections."""
    query = pf.state("", name="palette_query")

    def _hits() -> list[dict[str, object]]:
        q = query.value.strip().lower()
        if not q:
            return DOCS_SECTIONS
        return [sec for sec in DOCS_SECTIONS if section_matches(sec, q)]

    def _open_slug(slug: str) -> None:
        search_open.set(False)
        query.set("")
        pf.navigate(f"/docs/{slug}")

    results_list = pf.For(
        _hits,
        lambda sec, _i: pf.Button(
            pf.Row(
                pf.Column(
                    pf.Text(str(sec["title"]), style={"font-weight": "500", "color": COLORS["fg_primary"], "margin": "0"}),
                    pf.Text(str(sec["summary"]), style={"font-size": "13px", "color": COLORS["fg_muted"], "margin": "0"}),
                    gap="xs",
                    align="stretch",
                ),
                MonoMeta(str(sec["group"])),
                justify="between",
                align="center",
                gap="md",
                style={"width": "100%", "pointer-events": "none"},
            ),
            variant="ghost",
            on_click=lambda s=str(sec["slug"]): _open_slug(s),
            test_id=f"palette-hit-{sec['slug']}",
            style={
                "width": "100%",
                "text-align": "left",
                "justify-content": "space-between",
                "background-color": COLORS["bg_base"],
                "border": f"1px solid {COLORS['line_faint']}",
                "border-radius": "2px",
                "padding": f"{SPACE[12]} {SPACE[16]}",
                "cursor": "pointer",
            },
        ),
        key_fn=lambda sec, _i: str(sec["slug"]),
        fallback=pf.Text("No matching documentation entries.", style={"color": COLORS["fg_muted"], "font-size": "14px"}),
        style={"display": "flex", "flex-direction": "column", "gap": SPACE[8], "max-height": "340px", "overflow-y": "auto"},
    )

    return pf.Modal(
        pf.Column(
            pf.Input(
                placeholder="Search documentation (routing, rpc, canvas, install)...",
                value=query,
                on_input=lambda ev: query.set(ev.value or ""),
                test_id="palette-search-input",
                style=lambda: input_field_style(),
            ),
            results_list,
            gap="md",
            align="stretch",
        ),
        open=search_open,
        title="Search Documentation",
        on_close=lambda: search_open.set(False),
        test_id="search-palette-modal",
        style={
            "background-color": COLORS["bg_void"],
            "border": f"1px solid {COLORS['line_strong']}",
            "border-radius": "0px",
            "max-width": "620px",
        },
    )


def _footer_col(label: str, links: list[pf.VNode]) -> pf.VNode:
    return pf.Column(
        MonoMeta(label),
        *links,
        gap="xs",
        align="stretch",
        style={"min-width": "0"},
    )


def _footer_route(to: str, label: str) -> pf.VNode:
    return pf.Link(
        label,
        to=to,
        active_class="",
        style={
            "color": COLORS["fg_muted"],
            "font-family": FONTS["display"],
            "font-size": "14px",
            "min-height": "36px",
            "display": "inline-flex",
            "align-items": "center",
            "text-decoration": "none",
        },
    )


def Footer() -> pf.VNode:
    """Editorial footer: 4 mono-labelled columns above a baseline-cropped PyFront wordmark."""
    cols = pf.CustomElement(
        "div",
        _footer_col(
            "PRODUCT",
            [
                _footer_route("/features", "Capabilities"),
                _footer_route("/playground", "Playground"),
                _footer_route("/examples", "Examples"),
                _footer_route("/showcase", "Showcase"),
            ],
        ),
        _footer_col(
            "RESOURCES",
            [
                _footer_route("/docs/installation", "Installation"),
                _footer_route("/docs/release-notes", "Release notes"),
                _footer_route("/docs/runtime", "Runtime Architecture"),
                _footer_route("/docs/offline", "Offline & Self-Hosted"),
                _footer_route("/docs/deployment", "Deployment & Support"),
            ],
        ),
        _footer_col(
            "PROJECT",
            [
                _footer_route("/roadmap", "Roadmap"),
                _footer_route("/community", "Community"),
                ExternalLink(
                    "GitHub",
                    href=GITHUB_URL,
                    style={"color": COLORS["fg_muted"], "font-size": "14px", "min-height": "36px", "text-decoration": "none"},
                    test_id="footer-github",
                ),
                ExternalLink(
                    "PyPI",
                    href=PYPI_URL,
                    style={"color": COLORS["fg_muted"], "font-size": "14px", "min-height": "36px", "text-decoration": "none"},
                    test_id="footer-pypi",
                ),
            ],
        ),
        _footer_col(
            "COLOPHON",
            [
                pf.Row(
                    pf.Text("Built with ", style={"color": COLORS["fg_muted"], "font-size": "14px", "margin": "0"}),
                    ExternalLink(
                        "PyFront",
                        href=GITHUB_URL,
                        arrow=False,
                        style={
                            "color": COLORS["fg_body"],
                            "font-size": "14px",
                            "font-weight": "500",
                            "min-height": "24px",
                            "text-decoration": "underline",
                        },
                        test_id="footer-built-with-pyfront",
                    ),
                    pf.Text(" · Python-native web development", style={"color": COLORS["fg_muted"], "font-size": "14px", "margin": "0"}),
                    gap="none",
                    align="center",
                    wrap=True,
                ),
                pf.Text("Pyodide 314.0.8 · Three.js 0.187.0", style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_subtle"], "margin": "4px 0 0 0"}),
                pf.Text("Alpha software — APIs may change.", style={"font-family": FONTS["mono"], "font-size": "12px", "color": COLORS["fg_subtle"], "margin": "0"}),
                StatusDot("ok", label="Single Worker Active"),
            ],
        ),
        style=lambda: {
            "display": "grid",
            "grid-template-columns": "minmax(0, 1fr)"
            if is_mobile()
            else ("repeat(2, minmax(0, 1fr))" if not is_desktop() else "repeat(4, minmax(0, 1fr))"),
            "gap": SPACE[32],
            "width": "100%",
        },
    )

    giant_mark = pf.CustomElement(
        "div",
        pf.CustomElement(
            "div",
            "PyFront",
            props={"aria-hidden": "true"},
            style={
                "font-family": FONTS["display"],
                "font-size": "clamp(56px, 14vw, 200px)",
                "font-weight": "600",
                "letter-spacing": "-0.055em",
                "line-height": "0.95",
                "color": "rgba(255, 255, 255, 0.08)",
                "user-select": "none",
                "text-align": "left",
                "width": "100%",
            },
        ),
        style=lambda: container_style(
            extra={
                "padding-top": SPACE[32],
                "padding-bottom": SPACE[48],
                "border-top": f"1px solid {COLORS['line_faint']}",
            }
        ),
    )

    return pf.CustomElement(
        "footer",
        pf.CustomElement(
            "div",
            cols,
            style=lambda: container_style(extra={"padding-top": SPACE[64], "padding-bottom": SPACE[32]}),
        ),
        giant_mark,
        style={
            "width": "100%",
            "background-color": COLORS["bg_void"],
            "border-top": f"1px solid {COLORS['line_faint']}",
        },
        test_id="app-footer",
    )


def AppLayout() -> pf.VNode:
    """Persistent router shell managing viewport listeners, SkipLink, Header, Outlet, Footer."""

    async def _sync_viewport() -> None:
        try:
            sz = await pf.browser.window_size()
            if sz.get("width", 0) > 0:
                viewport_width.set(int(sz["width"]))
        except Exception:  # noqa: BLE001
            pass

    pf.on_mount(_sync_viewport)
    pf.browser.observe_window_resize(
        lambda sz: viewport_width.set(int(sz.get("width", 1280)))
    )
    pf.browser.observe_scroll(
        lambda pos: scroll_y.set(float(pos.get("y") or pos.get("scrollY") or 0.0))
    )

    return pf.Page(
        SkipLink(),
        Header(),
        pf.CustomElement(
            "div",
            pf.Outlet(),
            props={"id": "main-content"},
            style={
                "flex": "1",
                "width": "100%",
                "min-width": "0",
                "background-color": COLORS["bg_void"],
            },
        ),
        Footer(),
        MobileMenu(),
        SearchPalette(),
        pf.ToastContainer(),
        max_width="100%",
        padding="none",
        style={
            "background-color": COLORS["bg_void"],
            "color": COLORS["fg_body"],
            "font-family": FONTS["display"],
            "min-height": "100vh",
            "display": "flex",
            "flex-direction": "column",
            "overflow-x": "clip",
        },
    )


_last_route_path: list[str | None] = [None]


def AppShell(
    *children: pf.VNode,
    route_path: str = "/",
    page_title: str | None = None,
) -> pf.VNode:
    """Synchronize page title and close mobile overlay when transitioning routes."""
    pf.browser.document.set_title("PyFront")
    if mobile_nav_open.peek():
        mobile_nav_open.set(False)
    if search_open.peek():
        search_open.set(False)

    current_path = pf.browser.location.path
    prev_path = _last_route_path[0]
    _last_route_path[0] = current_path
    if prev_path is not None and prev_path != current_path:
        pf.browser.scroll_to(0, 0, behavior="auto")
        scroll_y.set(0.0)
        pf.on_mount(lambda: pf.browser.scroll_to(0, 0, behavior="auto"))

    return pf.CustomElement(
        "div",
        *children,
        style={"width": "100%", "min-width": "0", "background-color": COLORS["bg_void"]},
    )
