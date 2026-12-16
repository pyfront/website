"""Host-side CPython SSR renderer for instant non-blocking initial HTML shell."""

from __future__ import annotations

import html
import re
import sys
import threading
from collections import OrderedDict
from pathlib import Path
from typing import Any

from pyfront.browser_runtime.client import reactive as _pf_reactive
from pyfront.browser_runtime.client import vdom as _pf_vdom
from pyfront.browser_runtime.client.browser import _TRANSPORT
from pyfront.browser_runtime.client.vdom import RuntimeRenderer

_ROOT_DIR = Path(__file__).resolve().parent
_CLIENT_DIR = _ROOT_DIR / "client"
if str(_CLIENT_DIR) not in sys.path:
    sys.path.insert(0, str(_CLIENT_DIR))

_UNSAFE_CSS_RE = re.compile(
    r"(javascript:|expression\s*\(|behavior\s*:|@import|</style)",
    re.IGNORECASE,
)

_CONTROL_WRAPPER_TYPES = frozenset({"Input", "Textarea", "Select", "Checkbox"})

_SAFE_CUSTOM_TAGS = frozenset(
    {
        "div",
        "span",
        "section",
        "article",
        "aside",
        "header",
        "footer",
        "main",
        "nav",
        "pre",
        "code",
        "p",
        "label",
        "ul",
        "ol",
        "li",
        "strong",
        "em",
        "time",
    }
)

_SAFE_SVG_TAGS = frozenset(
    {
        "svg",
        "g",
        "path",
        "rect",
        "circle",
        "ellipse",
        "line",
        "polyline",
        "polygon",
        "text",
        "tspan",
        "defs",
        "lineargradient",
        "radialgradient",
        "stop",
        "clippath",
        "mask",
        "pattern",
        "title",
        "desc",
    }
)

_VOID_HTML_TAGS = frozenset({"input", "br", "hr", "img", "meta", "link"})

_RENDER_LOCK = threading.Lock()
_SSR_CACHE: OrderedDict[str, str] = OrderedDict()
_MAX_CACHE_ENTRIES = 64


def _esc(val: Any) -> str:
    return html.escape("" if val is None else str(val), quote=True)


def _style_str(style_obj: Any, extra: dict[str, Any] | None = None) -> str:
    merged: dict[str, Any] = {}
    if isinstance(style_obj, dict):
        merged.update(style_obj)
    if extra:
        merged.update(extra)
    parts: list[str] = []
    for k, v in merged.items():
        if v is None:
            continue
        key = str(k).strip()
        val = str(v).strip()
        if not key or not val or _UNSAFE_CSS_RE.search(val):
            continue
        parts.append(f"{key}:{val}")
    return ";".join(parts)


def _attrs_str(attrs: dict[str, str | None]) -> str:
    parts: list[str] = []
    for k, v in attrs.items():
        if v is None:
            continue
        if v == "":
            parts.append(_esc(k))
        else:
            parts.append(f'{_esc(k)}="{_esc(v)}"')
    return (" " + " ".join(parts)) if parts else ""


def _serialize_svg_node(node: Any, is_root: bool = False) -> str:
    if not isinstance(node, dict):
        return ""
    raw_tag = str(node.get("tag") or "g")
    if raw_tag.lower() not in _SAFE_SVG_TAGS:
        return ""
    tag = _esc(raw_tag)

    raw_attrs = node.get("attrs") or {}
    attrs: dict[str, str | None] = {}
    for k, v in raw_attrs.items():
        if v is None:
            continue
        attrs[str(k)] = str(v)

    if is_root:
        existing_cls = attrs.get("class", "")
        attrs["class"] = f"{existing_cls} pf-svg".strip() if existing_cls else "pf-svg"
        if "style" in node and isinstance(node["style"], dict):
            s = _style_str(node["style"])
            if s:
                attrs["style"] = s

    body_parts: list[str] = []
    if node.get("text") is not None:
        body_parts.append(_esc(node["text"]))
    for ch in node.get("children") or []:
        body_parts.append(_serialize_svg_node(ch, is_root=False))

    return f"<{tag}{_attrs_str(attrs)}>{''.join(body_parts)}</{tag}>"


def _field_meta_parts(
    node: dict[str, Any],
    control_id: str,
    base_class: str,
) -> tuple[str, dict[str, str | None], str]:
    p = node.get("props") or {}
    nid = str(node.get("id") or "")
    label_text = str(p.get("label") or "")
    err_text = str(p.get("error") or "")

    label_html = (
        f'<label class="pf-label" for="{_esc(control_id)}">{_esc(label_text)}</label>'
        if label_text
        else ""
    )

    ctrl_cls = f"{base_class} pf-input-error" if err_text else base_class
    ctrl_attrs: dict[str, str | None] = {
        "id": control_id,
        "class": ctrl_cls,
        "data-pf-id": nid,
    }
    if p.get("disabled"):
        ctrl_attrs["disabled"] = ""
    if p.get("test_id"):
        ctrl_attrs["data-testid"] = str(p["test_id"])
    if node.get("events"):
        ctrl_attrs["data-pf-has-events"] = "1"
    if err_text:
        ctrl_attrs["aria-invalid"] = "true"
        ctrl_attrs["aria-describedby"] = f"{nid}-error"

    err_html = (
        f'<p id="{_esc(nid)}-error" class="pf-field-error" role="alert">{_esc(err_text)}</p>'
        if err_text
        else ""
    )
    return label_html, ctrl_attrs, err_html


def _serialize_vnode(item: Any) -> str:
    if isinstance(item, str):
        return _esc(item)
    if not isinstance(item, dict):
        return ""

    ntype = str(item.get("type") or "")
    nid = str(item.get("id") or "")
    p = item.get("props") or {}
    events = item.get("events") or {}
    children = item.get("children") or []

    if ntype == "TextNode":
        return _esc(p.get("text") if p.get("text") is not None else "")

    custom_cls = f" {p['class_name']}" if p.get("class_name") else ""
    base_attrs: dict[str, str | None] = {"data-pf-id": nid}
    if p.get("test_id") and ntype not in _CONTROL_WRAPPER_TYPES:
        base_attrs["data-testid"] = str(p["test_id"])
    if events and ntype not in _CONTROL_WRAPPER_TYPES:
        base_attrs["data-pf-has-events"] = "1"

    style_val = _style_str(p.get("style"))
    if style_val:
        base_attrs["style"] = style_val

    children_html = "".join(_serialize_vnode(c) for c in children)

    if ntype == "Page":
        pad = str(p.get("padding") or "lg")
        base_attrs["class"] = f"pf-page pf-pad-{pad}{custom_cls}"
        page_style = _style_str(p.get("style"), {"--pf-page-max-width": str(p.get("max_width") or "1120px")})
        if page_style:
            base_attrs["style"] = page_style
        return f'<main{_attrs_str(base_attrs)}><div class="pf-page-inner">{children_html}</div></main>'

    if ntype == "Container":
        pad = str(p.get("padding") or "md")
        base_attrs["class"] = f"pf-container pf-pad-{pad}{custom_cls}"
        c_style = _style_str(p.get("style"), {"max-width": str(p.get("max_width") or "1120px")})
        if c_style:
            base_attrs["style"] = c_style
        return f"<div{_attrs_str(base_attrs)}>{children_html}</div>"

    if ntype == "Card":
        pad = str(p.get("padding") or "lg")
        gap = str(p.get("gap") or "md")
        variant = str(p.get("variant") or "default")
        base_attrs["class"] = f"pf-card pf-card-{variant} pf-pad-{pad} pf-gap-{gap}{custom_cls}"
        return f"<section{_attrs_str(base_attrs)}>{children_html}</section>"

    if ntype == "Column":
        base_attrs["class"] = (
            f"pf-col pf-gap-{p.get('gap') or 'md'} "
            f"pf-align-{p.get('align') or 'stretch'} "
            f"pf-justify-{p.get('justify') or 'start'}{custom_cls}"
        )
        return f"<div{_attrs_str(base_attrs)}>{children_html}</div>"

    if ntype == "Row":
        wrap = "pf-nowrap" if p.get("wrap") is False else "pf-wrap"
        base_attrs["class"] = (
            f"pf-row pf-gap-{p.get('gap') or 'md'} "
            f"pf-align-{p.get('align') or 'center'} "
            f"pf-justify-{p.get('justify') or 'start'} {wrap}{custom_cls}"
        )
        return f"<div{_attrs_str(base_attrs)}>{children_html}</div>"

    if ntype == "Stack":
        d = "row" if p.get("direction") == "horizontal" else "col"
        base_attrs["class"] = (
            f"pf-{d} pf-gap-{p.get('gap') or 'md'} "
            f"pf-align-{p.get('align') or 'stretch'} "
            f"pf-justify-{p.get('justify') or 'start'}{custom_cls}"
        )
        return f"<div{_attrs_str(base_attrs)}>{children_html}</div>"

    if ntype == "Heading":
        lvl = min(6, max(1, int(p.get("level") or 1)))
        base_attrs["class"] = f"pf-heading pf-h{lvl}{custom_cls}"
        return f"<h{lvl}{_attrs_str(base_attrs)}>{children_html}</h{lvl}>"

    if ntype == "Text":
        raw_as = p.get("as")
        tag = raw_as if raw_as in ("span", "code", "p") else "p"
        muted = " pf-text-muted" if p.get("muted") else ""
        base_attrs["class"] = f"pf-text pf-text-{p.get('size') or 'md'}{muted}{custom_cls}"
        return f"<{tag}{_attrs_str(base_attrs)}>{children_html}</{tag}>"

    if ntype == "Button":
        base_attrs["type"] = str(p.get("button_type") or "button")
        base_attrs["class"] = f"pf-btn pf-btn-{p.get('variant') or 'primary'}{custom_cls}"
        if p.get("disabled"):
            base_attrs["disabled"] = ""
        if p.get("aria_label"):
            base_attrs["aria-label"] = str(p["aria_label"])
        return f"<button{_attrs_str(base_attrs)}>{children_html}</button>"

    if ntype == "Input":
        wrapper_cls = f"pf-field{custom_cls}"
        base_attrs["class"] = wrapper_cls
        label_html, ctrl_attrs, err_html = _field_meta_parts(item, f"{nid}-input", "pf-input")
        ctrl_attrs["type"] = str(p.get("input_type") or "text")
        ctrl_attrs["placeholder"] = str(p.get("placeholder") or "")
        if p.get("min_value") is not None:
            ctrl_attrs["min"] = str(p["min_value"])
        if p.get("max_value") is not None:
            ctrl_attrs["max"] = str(p["max_value"])
        if p.get("step") is not None:
            ctrl_attrs["step"] = str(p["step"])
        if p.get("value") is not None:
            ctrl_attrs["value"] = str(p["value"])
        return f"<div{_attrs_str(base_attrs)}>{label_html}<input{_attrs_str(ctrl_attrs)}>{err_html}</div>"

    if ntype == "Textarea":
        base_attrs["class"] = f"pf-field{custom_cls}"
        label_html, ctrl_attrs, err_html = _field_meta_parts(
            item, f"{nid}-textarea", "pf-input pf-textarea"
        )
        ctrl_attrs["rows"] = str(int(p.get("rows") or 4))
        ctrl_attrs["placeholder"] = str(p.get("placeholder") or "")
        val_txt = _esc(p.get("value") if p.get("value") is not None else "")
        return f"<div{_attrs_str(base_attrs)}>{label_html}<textarea{_attrs_str(ctrl_attrs)}>{val_txt}</textarea>{err_html}</div>"

    if ntype == "Select":
        base_attrs["class"] = f"pf-field{custom_cls}"
        label_html, ctrl_attrs, err_html = _field_meta_parts(
            item, f"{nid}-select", "pf-input pf-select"
        )
        cur_val = "" if p.get("value") is None else str(p.get("value"))
        opts_html: list[str] = []
        for opt in p.get("options") or []:
            if not isinstance(opt, dict):
                continue
            ov = str(opt.get("value") if opt.get("value") is not None else "")
            ol = str(opt.get("label") if opt.get("label") is not None else ov)
            sel = " selected" if ov == cur_val else ""
            opts_html.append(f'<option value="{_esc(ov)}"{sel}>{_esc(ol)}</option>')
        return f"<div{_attrs_str(base_attrs)}>{label_html}<select{_attrs_str(ctrl_attrs)}>{''.join(opts_html)}</select>{err_html}</div>"

    if ntype == "Checkbox":
        base_attrs["class"] = f"pf-checkbox-wrap{custom_cls}"
        cb_attrs: dict[str, str | None] = {
            "type": "checkbox",
            "class": "pf-checkbox",
            "data-pf-id": nid,
        }
        if p.get("checked"):
            cb_attrs["checked"] = ""
        if p.get("disabled"):
            cb_attrs["disabled"] = ""
        if p.get("test_id"):
            cb_attrs["data-testid"] = str(p["test_id"])
        if events:
            cb_attrs["data-pf-has-events"] = "1"
        lbl_txt = str(p.get("label") or "")
        hidden = "" if lbl_txt else " hidden"
        return (
            f"<label{_attrs_str(base_attrs)}>"
            f"<input{_attrs_str(cb_attrs)}>"
            f'<span class="pf-checkbox-label"{hidden}>{_esc(lbl_txt)}</span>'
            f"</label>"
        )

    if ntype == "Switch":
        base_attrs["type"] = "button"
        base_attrs["role"] = "switch"
        checked = bool(p.get("checked"))
        base_attrs["aria-checked"] = "true" if checked else "false"
        base_attrs["class"] = f"pf-switch{' pf-switch-on' if checked else ''}{custom_cls}"
        if p.get("disabled"):
            base_attrs["disabled"] = ""
        lbl_txt = str(p.get("label") or "")
        hidden = "" if lbl_txt else " hidden"
        return (
            f"<button{_attrs_str(base_attrs)}>"
            '<span class="pf-switch-track"><span class="pf-switch-thumb"></span></span>'
            f'<span class="pf-switch-label"{hidden}>{_esc(lbl_txt)}</span>'
            "</button>"
        )

    if ntype in ("Show", "Provider", "ErrorBoundary", "Dynamic"):
        base_attrs["class"] = "pf-show"
        return f"<div{_attrs_str(base_attrs)}>{children_html}</div>"

    if ntype == "For":
        base_attrs["class"] = f"pf-for{custom_cls}"
        return f"<div{_attrs_str(base_attrs)}>{children_html}</div>"

    if ntype == "Form":
        base_attrs["class"] = f"pf-form pf-col pf-gap-{p.get('gap') or 'md'}{custom_cls}"
        base_attrs["novalidate"] = ""
        return f"<form{_attrs_str(base_attrs)}>{children_html}</form>"

    if ntype == "Grid":
        base_attrs["class"] = f"pf-grid pf-gap-{p.get('gap') or 'md'}{custom_cls}"
        g_style = _style_str(
            p.get("style"),
            {"grid-template-columns": str(p.get("columns") or "repeat(2, minmax(0, 1fr))")},
        )
        if g_style:
            base_attrs["style"] = g_style
        return f"<div{_attrs_str(base_attrs)}>{children_html}</div>"

    if ntype == "Divider":
        orient = "vertical" if p.get("orientation") == "vertical" else "horizontal"
        base_attrs["class"] = f"pf-divider pf-divider-{orient}{custom_cls}"
        base_attrs["role"] = "separator"
        base_attrs["aria-orientation"] = orient
        return f"<div{_attrs_str(base_attrs)}>{_esc(p.get('label') or '')}</div>"

    if ntype == "Badge":
        base_attrs["class"] = f"pf-badge pf-badge-{p.get('variant') or 'neutral'}{custom_cls}"
        return f"<span{_attrs_str(base_attrs)}>{children_html}</span>"

    if ntype == "Progress":
        base_attrs["class"] = f"pf-progress-wrap{custom_cls}"
        max_v = float(p.get("max_value") if p.get("max_value") is not None else 100.0)
        val = p.get("value")
        val_attr = f' value="{_esc(val)}"' if val is not None else ""
        return (
            f"<div{_attrs_str(base_attrs)}>"
            f'<progress class="pf-progress" max="{_esc(max_v)}"{val_attr}></progress>'
            f"</div>"
        )

    if ntype == "Table":
        base_attrs["class"] = f"pf-table-wrap{custom_cls}"
        ths = []
        for col in p.get("columns") or []:
            if isinstance(col, dict):
                lbl = col.get("label") if col.get("label") is not None else col.get("key", "")
                ths.append(f'<th scope="col">{_esc(lbl)}</th>')
        thead_html = f"<thead><tr>{''.join(ths)}</tr></thead>"
        return f'<div{_attrs_str(base_attrs)}><table class="pf-table">{thead_html}{children_html}</table></div>'

    if ntype == "TableBody":
        base_attrs["class"] = "pf-tbody"
        return f"<tbody{_attrs_str(base_attrs)}>{children_html}</tbody>"

    if ntype == "TableRow":
        base_attrs["class"] = f"pf-tr{' pf-tr-clickable' if p.get('clickable') else ''}"
        return f"<tr{_attrs_str(base_attrs)}>{children_html}</tr>"

    if ntype == "TableCell":
        base_attrs["class"] = "pf-td"
        return f"<td{_attrs_str(base_attrs)}>{_esc(p.get('text') or '')}</td>"

    if ntype == "TableEmpty":
        base_attrs["class"] = "pf-tbody"
        span = int(p.get("colspan") or 1)
        txt = _esc(p.get("text") or "No records found.")
        return f'<tbody{_attrs_str(base_attrs)}><tr><td class="pf-table-empty" colspan="{span}">{txt}</td></tr></tbody>'

    if ntype == "Navigation":
        base_attrs["class"] = f"pf-nav{custom_cls}"
        base_attrs["aria-label"] = str(p.get("label") or "Primary Navigation")
        return f"<nav{_attrs_str(base_attrs)}>{children_html}</nav>"

    if ntype == "Sidebar":
        base_attrs["class"] = f"pf-sidebar pf-col pf-gap-sm{custom_cls}"
        title_txt = str(p.get("title") or "")
        title_html = f'<div class="pf-sidebar-title">{_esc(title_txt)}</div>' if title_txt else ""
        return (
            f"<aside{_attrs_str(base_attrs)}>"
            f"{title_html}"
            f'<div class="pf-sidebar-body pf-col pf-gap-xs">{children_html}</div>'
            "</aside>"
        )

    if ntype == "Link":
        base_attrs["class"] = str(p["class_name"]) if p.get("class_name") else "pf-link"
        base_attrs["href"] = str(p.get("href") or "/")
        if p.get("active"):
            base_attrs["aria-current"] = "page"
        return f"<a{_attrs_str(base_attrs)}>{children_html}</a>"

    if ntype == "ToastContainer":
        base_attrs["class"] = f"pf-toast-container{custom_cls}"
        base_attrs["aria-live"] = "polite"
        return f"<div{_attrs_str(base_attrs)}>{children_html}</div>"

    if ntype == "Canvas":
        base_attrs["class"] = f"pf-canvas{custom_cls}"
        base_attrs["data-pf-interactive-stage"] = "canvas"
        return f"<canvas{_attrs_str(base_attrs)}></canvas>"

    if ntype == "SVG":
        base_attrs["class"] = f"pf-svg-wrap{custom_cls}"
        tree = p.get("tree") or {}
        svg_root = tree.get("root") if isinstance(tree, dict) else None
        svg_html = _serialize_svg_node(svg_root, is_root=True)
        return f"<div{_attrs_str(base_attrs)}>{svg_html}</div>"

    if ntype == "View3D":
        base_attrs["class"] = f"pf-view3d-host{custom_cls}"
        base_attrs["data-pf-interactive-stage"] = "view3d"
        return f"<div{_attrs_str(base_attrs)}></div>"

    if ntype == "CustomElement":
        raw_tag = str(p.get("tag") or "div").lower()
        tag = raw_tag if raw_tag in _SAFE_CUSTOM_TAGS else "div"
        if custom_cls:
            base_attrs["class"] = custom_cls.strip()
        for pk, pv in p.items():
            if pk in ("tag", "style", "class_name", "test_id") or pk.lower().startswith("on"):
                continue
            if pv is None or pv is False:
                continue
            base_attrs[pk] = "" if pv is True else str(pv)
        if tag in _VOID_HTML_TAGS:
            return f"<{tag}{_attrs_str(base_attrs)}>"
        return f"<{tag}{_attrs_str(base_attrs)}>{children_html}</{tag}>"

    if custom_cls:
        base_attrs["class"] = custom_cls.strip()
    return f"<div{_attrs_str(base_attrs)}>{children_html}</div>"


def normalize_ssr_path(raw_path: str) -> str:
    """Normalize an incoming URL path for deterministic SSR rendering."""
    path = (raw_path or "/").split("?", 1)[0].split("#", 1)[0].strip()
    if not path:
        return "/"
    if not path.startswith("/"):
        path = f"/{path}"
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    return path


def render_route_html(raw_path: str) -> str:
    """Render PyFront's Python client tree to static HTML + SVG via RuntimeRenderer."""
    clean_path = normalize_ssr_path(raw_path)
    with _RENDER_LOCK:
        cached = _SSR_CACHE.get(clean_path)
        if cached is not None:
            _SSR_CACHE.move_to_end(clean_path)
            return cached

        import main as client_main
        from components import shell as shell_mod
        from theme.tokens import mobile_nav_open, scroll_y, search_open, viewport_width

        viewport_width.set(1280)
        scroll_y.set(0.0)
        mobile_nav_open.set(False)
        search_open.set(False)
        shell_mod._last_route_path[0] = None

        _TRANSPORT.configure(
            send_async=lambda *_: None,
            send_binary=lambda *_: None,
            initial_path=clean_path,
            initial_theme="dark",
            initial_storage={},
        )

        ops: list[dict[str, Any]] = []
        orig_flush = _pf_vdom.flush_mount_callbacks

        def _noop_flush(_fallback_scope: Any = None) -> None:
            _pf_reactive._MOUNT_QUEUE.clear()

        _pf_vdom.flush_mount_callbacks = _noop_flush
        renderer = RuntimeRenderer(emit_batch=lambda batch: ops.extend(batch))
        try:
            root_vnode = client_main.home()
            renderer.mount(root_vnode)
        finally:
            _pf_reactive._MOUNT_QUEUE.clear()
            _pf_vdom.flush_mount_callbacks = orig_flush
            if renderer._root_scope is not None:
                renderer._root_scope.dispose()

        mount_op = next((o for o in ops if o.get("op") == "mount"), None)
        rendered = _serialize_vnode(mount_op["root"]) if mount_op else ""

        _SSR_CACHE[clean_path] = rendered
        if len(_SSR_CACHE) > _MAX_CACHE_ENTRIES:
            _SSR_CACHE.popitem(last=False)
        return rendered
