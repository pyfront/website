"""Showcase (/showcase) — Full-width monochrome exhibits without card walls."""

from __future__ import annotations

import math
from typing import Any

import pyfront as pf
from pyfront import graphics as pf_gfx
from pyfront import graphics3d as pf_3d

from components.code_block import CodeBlock
from components.primitives import (
    AsymmetricRow,
    HairlineTable,
    LazyMount,
    MonoMeta,
    PageHeader,
    PrimaryButton,
    SecondaryButton,
    TextLink,
)
from components.shell import AppShell
from theme.tokens import COLORS, FONTS, SPACE, container_style, type_style


def showcase_page() -> pf.VNode:
    """Render two full-width dark monochrome engineering exhibits."""
    region = pf.state("all", name="sc_region")
    show_source_01 = pf.state(False, name="sc_src_01")
    show_source_02 = pf.state(False, name="sc_src_02")

    metrics_query = pf.use_query(
        "showcase:metrics:all",
        lambda: pf.rpc("showcase_metrics", region=region.peek()),
    )

    telemetry_canvas = pf_gfx.Canvas(
        width=680,
        height=240,
        background="#080808",
        responsive=True,
        test_id="showcase-canvas-chart",
        style={"width": "100%", "border": "1px solid rgba(255,255,255,0.12)"},
    )

    def _redraw_chart() -> None:
        data = metrics_query.data.value
        telemetry_canvas.clear()
        if not data:
            telemetry_canvas.add(pf_gfx.Text("Loading CPython runtime series...", 340, 120, color="#BDBDBD", align="center"))
            return
        series: list[dict[str, Any]] = list(data.get("series", []))
        if not series:
            return
        max_cold = max(1, max(int(s.get("cold", 1)) for s in series))
        slot_w = 620 / max(1, len(series))
        cold_grad = pf_gfx.LinearGradient(0, 0, 0, 140, stops=((0.0, "#FFFFFF"), (1.0, "#525252")))
        warm_grad = pf_gfx.LinearGradient(0, 0, 0, 140, stops=((0.0, "#BDBDBD"), (1.0, "#333333")))
        for idx, pt in enumerate(series):
            x0 = 40 + idx * slot_w
            h_cold = max(10.0, (float(pt["cold"]) / max_cold) * 140.0)
            h_warm = max(8.0, (float(pt["warm"]) / max_cold) * 140.0)
            telemetry_canvas.add(
                pf_gfx.Rect(x0, 195 - h_cold, 22, h_cold, radius=0, fill=cold_grad),
                pf_gfx.Rect(x0 + 26, 195 - h_warm, 22, h_warm, radius=0, fill=warm_grad),
                pf_gfx.Text(str(pt["label"]), x0 + 24, 218, color="#BDBDBD", font_size=11, font_weight="600", align="center"),
            )

    pf.effect(_redraw_chart)

    async def change_region(new_reg: str) -> None:
        region.set(new_reg)
        await metrics_query.refetch(bypass_cache=True)

    # Exhibit 02: 3D PBR Material Stage with Pause / Resume
    geom_kind = pf.state("torus", name="sc_3d_geom")
    rough_val = pf.state(0.24, name="sc_3d_rough")
    metal_val = pf.state(0.82, name="sc_3d_metal")
    mat_tone = pf.state("#E8E8E8", name="sc_3d_tone")
    wireframe_sc = pf.state(True, name="sc_3d_wireframe")
    motion_sc = pf.state(True, name="sc_3d_motion")

    studio_mat = pf_3d.StandardMaterial(color=mat_tone, roughness=rough_val, metalness=metal_val, wireframe=wireframe_sc)
    geometries = {
        "torus": pf_3d.TorusGeometry(1.1, 0.38, radial_segments=26, tubular_segments=60),
        "sphere": pf_3d.SphereGeometry(1.15, width_segments=30, height_segments=22),
        "box": pf_3d.BoxGeometry(1.65, 1.65, 1.65),
        "capsule": pf_3d.CapsuleGeometry(0.68, 1.15),
    }
    studio_mesh = pf_3d.Mesh(geometries["torus"], studio_mat, name="studio-specimen")
    studio_scene = pf_3d.Scene(
        studio_mesh,
        pf_3d.AmbientLight("#FFFFFF", intensity=0.6),
        pf_3d.DirectionalLight("#FFFFFF", intensity=1.7, position=(5.0, 7.0, 5.0)),
        background="#080808",
    )
    orbit_sc = pf_3d.OrbitControls(auto_rotate=True, auto_rotate_speed=1.8, enable_damping=True)
    studio_anim = pf_3d.Animation3D(
        pf_3d.AnimationClip3D("studio_spin", [pf_3d.KeyframeTrack3D(studio_mesh, "rotation", [(0.0, (0.25, 0.0, 0.0)), (7.0, (0.25, math.tau, 0.0))])]),
        loop="repeat",
        auto_play=True,
    )

    def _toggle_motion_02() -> None:
        nxt = not motion_sc.peek()
        motion_sc.set(nxt)
        orbit_sc.auto_rotate = nxt
        if nxt:
            studio_anim.play()
        else:
            studio_anim.pause()

    def _swap_geom(kind: str) -> None:
        geom_kind.set(kind)
        studio_mesh.geometry = geometries[kind]

    exhibit_01 = pf.CustomElement(
        "section",
        pf.Column(
            pf.Row(
                MonoMeta("EXHIBIT 01 · FULL-STACK QUERY & 2D CANVAS"),
                pf.Row(
                    *[
                        pf.Button(
                            lbl,
                            variant="ghost",
                            on_click=lambda r=reg: change_region(r),
                            test_id=f"sc-region-{reg}",
                            style=lambda r=reg: {
                                "background-color": COLORS["fg_primary"] if region.value == r else "transparent",
                                "color": "#000000" if region.value == r else COLORS["fg_muted"],
                                "border": f"1px solid {COLORS['fg_primary'] if region.value == r else COLORS['line_strong']}",
                                "font-family": FONTS["mono"],
                                "font-size": "11px",
                                "min-height": "36px",
                                "padding": f"0 {SPACE[12]}",
                                "cursor": "pointer",
                            },
                        )
                        for reg, lbl in (("all", "All"), ("us-east", "US-East"), ("eu-west", "EU-West"), ("ap-south", "AP-South"))
                    ],
                    gap="xs",
                    wrap=True,
                ),
                justify="between",
                align="center",
                wrap=True,
                gap="md",
            ),
            pf.CustomElement(
                "div",
                AsymmetricRow(
                    telemetry_canvas,
                    HairlineTable(
                        [("service", "SERVICE"), ("region", "REGION"), ("latency_ms", "LATENCY"), ("status", "STATUS")],
                        rows=lambda: list((metrics_query.data.value or {}).get("services", [])),
                    ),
                    split="6/6",
                    collapse_below="lg",
                    gap=SPACE[24],
                ),
                style={"min-height": "420px", "background-color": COLORS["bg_base"], "border": f"1px solid {COLORS['line_faint']}", "padding": SPACE[24]},
            ),
            pf.Row(
                pf.Column(
                    pf.Heading("CPython Service Topology & Canvas Plotter", level=2, style=lambda: type_style("h3")),
                    MonoMeta("PYFRONT.USE_QUERY · CPYTHON RPC · PYFRONT.GRAPHICS.CANVAS"),
                    gap="xs",
                ),
                pf.Row(
                    SecondaryButton(lambda: "Hide Source" if show_source_01.value else "View Source", on_click=show_source_01.toggle, test_id="sc-src-btn-01"),
                    TextLink("Docs: server-rpc", to="/docs/server-rpc"),
                    gap="md",
                    align="center",
                ),
                justify="between",
                align="center",
                wrap=True,
                gap="md",
                style={"padding-top": SPACE[12]},
            ),
            pf.Show(
                CodeBlock(
                    "metrics = pf.use_query('showcase:metrics', lambda: pf.rpc('showcase_metrics', region=region.peek()))\n"
                    "canvas.add(pf_gfx.Rect(x0, 195 - h_cold, 22, h_cold, fill=cold_grad))",
                    filename="exhibit_01.py",
                ),
                when=show_source_01,
            ),
            gap="md",
            align="stretch",
        ),
        style={"padding": f"{SPACE[48]} 0", "border-bottom": f"1px solid {COLORS['line_faint']}"},
    )

    exhibit_02 = pf.CustomElement(
        "section",
        pf.Column(
            pf.Row(
                MonoMeta("EXHIBIT 02 · LAZY THREE.JS 0.187.0 STAGE"),
                pf.Row(
                    *[
                        pf.Button(
                            lbl,
                            variant="ghost",
                            on_click=lambda k=kind: _swap_geom(k),
                            test_id=f"sc-3d-geom-{kind}",
                            style=lambda k=kind: {
                                "background-color": COLORS["fg_primary"] if geom_kind.value == k else "transparent",
                                "color": "#000000" if geom_kind.value == k else COLORS["fg_muted"],
                                "border": f"1px solid {COLORS['fg_primary'] if geom_kind.value == k else COLORS['line_strong']}",
                                "font-family": FONTS["mono"],
                                "font-size": "11px",
                                "min-height": "36px",
                                "padding": f"0 {SPACE[12]}",
                                "cursor": "pointer",
                            },
                        )
                        for kind, lbl in (("torus", "Torus"), ("sphere", "Sphere"), ("box", "Cube"), ("capsule", "Capsule"))
                    ],
                    gap="xs",
                    wrap=True,
                ),
                justify="between",
                align="center",
                wrap=True,
                gap="md",
            ),
            LazyMount(
                "showcase-3d-lazy",
                lambda: pf_3d.View3D(
                    scene=studio_scene,
                    camera=pf_3d.PerspectiveCamera(fov=44.0, position=(0.0, 1.2, 4.3)),
                    controls=orbit_sc,
                    animations=[studio_anim],
                    width=960,
                    height=420,
                    responsive=True,
                    test_id="showcase-view3d",
                    style={"width": "100%", "height": "420px", "border": f"1px solid {COLORS['line_faint']}"},
                ),
                placeholder_text="Lazy-loading Three.js 0.187.0 stage on viewport entry...",
                min_height="420px",
            ),
            pf.Row(
                pf.Column(
                    pf.Heading("Monochrome Wireframe & PBR Specimen", level=2, style=lambda: type_style("h3")),
                    MonoMeta("PYFRONT.GRAPHICS3D · STANDARDMATERIAL · ORBITCONTROLS"),
                    gap="xs",
                ),
                pf.Row(
                    SecondaryButton(lambda: "Wireframe: ON" if wireframe_sc.value else "Wireframe: OFF", on_click=wireframe_sc.toggle),
                    PrimaryButton(lambda: "Pause Motion" if motion_sc.value else "Resume Motion", on_click=_toggle_motion_02, test_id="sc-3d-pause"),
                    SecondaryButton(lambda: "Hide Source" if show_source_02.value else "View Source", on_click=show_source_02.toggle),
                    gap="xs",
                    wrap=True,
                ),
                justify="between",
                align="center",
                wrap=True,
                gap="md",
                style={"padding-top": SPACE[12]},
            ),
            pf.Show(
                CodeBlock(
                    "view = g3d.View3D(scene=studio_scene, controls=orbit_sc, animations=[studio_anim])\n"
                    "studio_anim.pause()  # accessible pause control",
                    filename="exhibit_02.py",
                ),
                when=show_source_02,
            ),
            gap="md",
            align="stretch",
        ),
        style={"padding": f"{SPACE[48]} 0"},
    )

    return AppShell(
        PageHeader(
            "06",
            "SHOWCASE",
            "Monochrome interactive exhibits.",
            "Full-width visual systems powered by CPython RPC, 2D Canvas geometry, and lazy Three.js 0.187.0.",
            test_id="showcase-header",
        ),
        pf.CustomElement(
            "div",
            exhibit_01,
            exhibit_02,
            style=lambda: container_style(extra={"padding-bottom": SPACE[96]}),
            test_id="showcase-root",
        ),
        route_path="/showcase",
    )
