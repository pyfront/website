"""Aggregated official PyFront documentation sections and search matcher."""

from __future__ import annotations

from pages.docs_content.core_model import CORE_MODEL_SECTIONS
from pages.docs_content.fullstack_graphics import FULLSTACK_GRAPHICS_SECTIONS
from pages.docs_content.getting_started import GETTING_STARTED_SECTIONS
from pages.docs_content.operations import OPERATIONS_SECTIONS

DOCS_SECTIONS: list[dict[str, object]] = [
    *GETTING_STARTED_SECTIONS,
    *CORE_MODEL_SECTIONS,
    *FULLSTACK_GRAPHICS_SECTIONS,
    *OPERATIONS_SECTIONS,
]

DOCS_SECTION_MAP = {str(s["slug"]): s for s in DOCS_SECTIONS}

DOCS_GROUPS: tuple[str, ...] = (
    "Getting Started",
    "Core Model",
    "Full-Stack & Graphics",
    "Operations & Production",
)


def section_matches(sec: dict[str, object], q: str) -> bool:
    """Return True when `q` matches metadata, mental model, subsections, API rows, or pitfalls."""
    clean = q.strip().lower()
    if not clean:
        return True
    parts: list[str] = [
        str(sec.get("title", "")),
        str(sec.get("summary", "")),
        str(sec.get("mental_model", "")),
        str(sec.get("body", "")),
        str(sec.get("group", "")),
        str(sec.get("note", "")),
    ]
    who = sec.get("who_its_for")
    if isinstance(who, dict):
        parts.extend(str(v) for v in who.values())
    for sub in sec.get("subsections", []) or []:  # type: ignore[union-attr]
        parts.append(str(sub.get("heading", "")))
        parts.extend(str(p) for p in sub.get("paragraphs", []))
        diag = sub.get("diagram")
        if isinstance(diag, dict):
            parts.extend((str(diag.get("title", "")), str(diag.get("content", ""))))
        for st_title, st_desc in sub.get("steps", []):
            parts.extend((str(st_title), str(st_desc)))
        for b in sub.get("bullets", []):
            if isinstance(b, (tuple, list)) and len(b) >= 2:
                parts.extend((str(b[0]), str(b[1])))
            else:
                parts.append(str(b))
        sub_table = sub.get("table")
        if isinstance(sub_table, dict):
            for trow in sub_table.get("rows", []) or []:
                if isinstance(trow, dict):
                    parts.extend(str(v) for v in trow.values())
        sub_callout = sub.get("callout")
        if isinstance(sub_callout, dict):
            parts.extend((str(sub_callout.get("label", "")), str(sub_callout.get("text", ""))))
        sub_code = sub.get("code")
        if isinstance(sub_code, dict):
            parts.append(str(sub_code.get("code", "")))
    for w_title, w_desc in sec.get("walkthrough", []) or []:  # type: ignore[union-attr]
        parts.extend((str(w_title), str(w_desc)))
    for chk in sec.get("checklist", []) or []:  # type: ignore[union-attr]
        parts.append(str(chk))
    for row in sec.get("rows", []) or []:  # type: ignore[union-attr]
        parts.append(str(row.get("api", "")))
        parts.append(str(row.get("role", "")))
    for pit in sec.get("pitfalls", []) or []:  # type: ignore[union-attr]
        parts.append(str(pit.get("mistake", "")))
        parts.append(str(pit.get("fix", "")))
    return clean in " ".join(parts).lower()
