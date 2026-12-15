"""PyFront website client entrypoint registering all 8 SPA routes and monochrome 404."""

from __future__ import annotations

import pyfront as pf

from components.primitives import MonoMeta, PrimaryButton, TextLink
from components.shell import AppLayout, AppShell
from pages.community import community_page
from pages.docs import docs_page
from pages.examples import examples_page
from pages.features import features_page
from pages.home import home_page
from pages.playground import playground_page
from pages.roadmap import roadmap_page
from pages.showcase import showcase_page
from theme.tokens import COLORS, SPACE, container_style, type_style


def not_found_page(path: str) -> pf.VNode:
    """Monochrome 404 fallback sharing the persistent application chrome."""
    return AppShell(
        pf.CustomElement(
            "div",
            pf.Column(
                MonoMeta("404 / NOT FOUND"),
                pf.Heading("404", level=1, style=lambda: type_style("display_l")),
                pf.Text(
                    f"No PyFront route matches '{path}'.",
                    style=lambda: type_style("body_l", {"color": COLORS["fg_muted"]}),
                ),
                pf.Row(
                    PrimaryButton("Return Home", on_click=lambda: pf.navigate("/")),
                    TextLink("Browse Docs", to="/docs"),
                    gap="md",
                    align="center",
                    wrap=True,
                ),
                gap="md",
                align="stretch",
            ),
            style=lambda: container_style(extra={"padding-top": SPACE[96], "padding-bottom": SPACE[96]}),
            test_id="not-found-root",
        ),
        route_path="/404",
        page_title="404 — PyFront",
    )


router = pf.Router(layout=AppLayout, not_found=not_found_page)
router.add_route("/", home_page, name="home")
router.add_route("/features", features_page, name="features")
router.add_route("/playground", playground_page, name="playground")
router.add_route("/docs", docs_page, name="docs")
router.add_route("/docs/{section:str}", docs_page, name="docs_section")
router.add_route("/examples", examples_page, name="examples")
router.add_route("/showcase", showcase_page, name="showcase")
router.add_route("/roadmap", roadmap_page, name="roadmap")
router.add_route("/community", community_page, name="community")


def home() -> pf.VNode:
    return router()
