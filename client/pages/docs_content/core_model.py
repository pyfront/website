"""Detailed Core Model guides (Components, Reactivity, Routing, Forms)."""

from __future__ import annotations

CORE_MODEL_SECTIONS: list[dict[str, object]] = [
    {
        "slug": "components",
        "group": "Core Model",
        "title": "UI Components & VNodes",
        "read_time": "~7 MIN READ · CORE PRIMITIVES",
        "summary": "Build accessible interfaces using Python VNode primitives, Theme CSS tokens, @pf.component decorators, and safe CustomElement structural tags.",
        "mental_model": (
            "In PyFront, UI functions never concatenate fragile HTML strings or leak raw `innerHTML`. "
            "Every layout or button call (`pf.Column`, `pf.Button`, `pf.Modal`) constructs an immutable Python **`VNode`** object describing `type`, `props`, `events`, and `children`. "
            "`RuntimeRenderer` walks those VNodes in browser Python and ships safe, targeted DOM patches to `bridge/main.js`."
        ),
        "who_its_for": {
            "beginner": "Learn every layout, typography, table, dialog, and button primitive built right into `import pyfront as pf`—zero CSS frameworks needed.",
            "experienced": "Inspect `Theme` token overrides, `CustomElement` allowlists, exact `0.1.0a1` kwarg limits (`Button`, `Grid`, `ToastContainer`), and delegated click gotchas.",
            "prereqs": "Basic Python functions and dictionaries.",
        },
        "body": (
            "Everything sits under `import pyfront as pf`. Style individual nodes via Python CSS property dictionaries (`style={'padding': '16px'}` or reactive `style=lambda: ...` lambdas on DOM primitives) "
            "and configure site-wide design tokens once via `Theme(mode='dark'|'light', tokens={...})` passed to `pf.App(...)`."
        ),
        "subsections": [
            {
                "id": "vnode-pipeline",
                "heading": "How `VNode` Trees Become Live Browser DOM",
                "paragraphs": [
                    "Think of a `VNode` as a pure Python blueprint rather than a DOM element. Because VNodes stay inside Worker memory until patched, creating and inspecting trees is effortless and safe from script injection:",
                ],
                "diagram": {
                    "id": "vnode-pipeline",
                    "title": "PYTHON VNODE TO BROWSER DOM PIPELINE",
                    "content": (
                        "  @pf.component def Card(...) -> pf.VNode\n"
                        "         |\n"
                        "         v  (builds pure Python VNode dataclass tree)\n"
                        "  RuntimeRenderer.mount / Reactive Effects\n"
                        "         |\n"
                        "         v  (emits safe JSON patches over postMessage)\n"
                        "  bridge/main.js -> creates DOM elements & binds textContent\n"
                        "                    + delegates clicks via #pf-root listener"
                    ),
                },
            },
            {
                "id": "component-catalog",
                "heading": "Built-In Component Catalog (`0.1.0a1`)",
                "paragraphs": [
                    "Use PyFront's built-in primitives before reaching for custom tags—standard controls include `:focus-visible`, ARIA attributes, and keyboard behavior out of the box:",
                ],
                "table": {
                    "columns": [
                        ("group", "Category"),
                        ("components", "Available Symbols"),
                        ("notes", "Important Behavior & Rules"),
                    ],
                    "rows": [
                        {
                            "group": "Layout & Containers",
                            "components": "Page, Container, Card, Column, Row, Stack, Grid, Divider",
                            "notes": "`Page` renders `<main class='pf-page'>`; `Grid` expects static int/str `columns`",
                        },
                        {
                            "group": "Typography & Data",
                            "components": "Heading(1..6), Text(as_='p'|'span'|'code'), Badge, Alert, Spinner, Progress, Table",
                            "notes": "`Text` supports reactive children lambdas for live updates",
                        },
                        {
                            "group": "Navigation & Overlays",
                            "components": "Navigation, Sidebar, Tabs, Modal, ToastContainer, Transition",
                            "notes": "`Modal` closes on `Escape`; pair `ToastContainer()` with `pf.push_toast()`",
                        },
                        {
                            "group": "Structural HTML Escape Hatch",
                            "components": "CustomElement(tag, *children, props=..., style=...)",
                            "notes": "Vetted semantic tags (`div`, `span`, `section`, `article`, `header`, `footer`, `aside`, `pre`, `code`, `ul`, `li`)",
                        },
                    ],
                },
                "bullets": [
                    ("Blocked unsafe tags on `CustomElement`", "`script`, `style`, `iframe`, `a`, and `button` are rejected by `_SAFE_CUSTOM_TAGS`. Use `pf.Link` / `pf.VNode(type='Link', ...)` for links and `pf.Button` for buttons."),
                    ("Global `Theme` overrides", "Pass `Theme(mode='dark'|'light', tokens={'--pf-bg': '#080808', '--pf-surface': '#111111', '--pf-accent': '#FFFFFF', ...})` into `pf.App(...)` to re-skin built-in components globally."),
                ],
            },
            {
                "id": "theme-and-external-links",
                "heading": "Reusable `@pf.component`, External Links & `0.1.0a1` Quirks",
                "paragraphs": [
                    "Decorate reusable UI builder functions with `@pf.component` to organize large interfaces cleanly while preserving clean component boundaries:",
                ],
                "code": {
                    "lang": "python",
                    "filename": "external_link_and_component.py",
                    "highlight": (1, 12),
                    "code": (
                        "@pf.component\n"
                        "def StatusChip(label: str, ready: bool) -> pf.VNode:\n"
                        "    # Composite wrappers inside pf.Button must set pointer-events: none!\n"
                        "    return pf.Row(\n"
                        "        pf.Badge('READY' if ready else 'PENDING'),\n"
                        "        pf.Text(label, as_='span'),\n"
                        "        gap='sm',\n"
                        "        style={'pointer-events': 'none'},\n"
                        "    )\n\n"
                        "# External outbound anchor (omits SPA 'pf-link' interception):\n"
                        "repo_link = pf.VNode(\n"
                        "    type='Link',\n"
                        "    props={'href': 'https://github.com/pyfront/pyfront', 'class_name': 'pf-ext-link'},\n"
                        "    children=('GitHub ↗',),\n"
                        ")"
                    ),
                },
                "callout": {
                    "label": "COMPOSITE BUTTON & CUSTOM LINK RULES",
                    "text": "1) When putting nested `pf.Row`/`pf.Text` inside a clickable `pf.Button`, set `'pointer-events': 'none'` on the inner wrapper so `bridge/main.js` resolves the button's `data-pf-id`. 2) Always pass `active_class=''` on styled `pf.Link` elements so `.pf-link-active` doesn't inject default indigo accent styles.",
                },
            },
        ],
        "rows": [
            {"api": "Page / Container / Card / Divider", "role": "Viewport root `<main class='pf-page'>`, bounded containers, & hairlines"},
            {"api": "Column / Row / Stack / Grid", "role": "Flexbox & CSS Grid layout containers (`Grid` requires static `columns`)"},
            {"api": "Table / Tabs / Modal / ToastContainer", "role": "Data tables, tabs, Escape-dismissible dialogs, & toast alerts"},
            {"api": "Theme / StyleToken / @pf.component", "role": "Global CSS variable tokens & composable Python component functions"},
            {"api": "CustomElement(tag, ...)", "role": "Semantic structural tags (`div`, `pre`, `ul`, `li`, `article`, etc.)"},
            {"api": "pf.Link(..., active_class='')", "role": "Client-side internal router anchor without default active color class"},
        ],
        "lang": "python",
        "filename": "table_and_modal.py",
        "highlight": (1, 13),
        "code": (
            "opened = pf.state(False)\n\n"
            "pf.Column(\n"
            "    pf.Row(\n"
            "        pf.Heading('Cluster Nodes', level=2),\n"
            "        pf.Button('Inspect Worker', on_click=lambda: opened.set(True)),\n"
            "        justify='between',\n"
            "    ),\n"
            "    pf.Table(\n"
            "        [('id', 'Node'), ('status', 'State')],\n"
            "        rows=[{'id': 'worker-1', 'status': 'ready'}],\n"
            "    ),\n"
            "    pf.Modal(\n"
            "        pf.Text('Worker running Pyodide 314.0.8 inside MEMFS.'),\n"
            "        open=opened,\n"
            "        title='Runtime Details',\n"
            "    ),\n"
            ")"
        ),
        "walkthrough": [
            ("Line 1 · Local overlay signal", "`opened = pf.state(False)` controls modal visibility strictly in browser memory."),
            ("Lines 5–6 · Button event handler", "Clicking `Inspect Worker` triggers `opened.set(True)` via central `#pf-root` delegation with zero server calls."),
            ("Lines 9–12 · Typed tabular rows", "`pf.Table` binds column keys `('id', 'status')` cleanly against dictionaries in `rows`."),
            ("Lines 13–17 · Accessible dialog", "`pf.Modal` binds to `open=opened`, focuses cleanly when shown, and dismisses on Escape."),
        ],
        "checklist": [
            "Keep `<main>` unique on every screen: use `pf.Page(...)` as the page wrapper instead of nesting a second `CustomElement('main')`.",
            "Control button sizes or responsive layouts via explicit CSS `style={...}` dictionaries rather than unsupported kwargs.",
            "Pass `active_class=''` whenever you style navigation links yourself.",
            "Put `'pointer-events': 'none'` on inner layout children inside any `pf.Button`.",
        ],
        "pitfalls": [
            {
                "mistake": "Passing `position='bottom-right'` to `pf.ToastContainer(...)`, `size='sm'` to `pf.Button(...)`, or `columns=lambda: ...` to `pf.Grid(...)`.",
                "fix": "In `0.1.0a1`, `ToastContainer` accepts only `test_id`/`key`, `Button` has no `size=` kwarg, and `Grid` passes `str(columns)` into CSS grid tracks. Use explicit `style` dicts/lambdas instead.",
            },
            {
                "mistake": "Placing clickable labels or icons inside a `pf.Button` without `'pointer-events': 'none'`.",
                "fix": "`bridge/main.js` finds `ev.target.closest('[data-pf-id]')`, which stops at inner child nodes if they don't opt out with `'pointer-events': 'none'`.",
            },
            {
                "mistake": "Trying `pf.CustomElement('a', ...)` or `pf.CustomElement('script', ...)`.",
                "fix": "`_SAFE_CUSTOM_TAGS` deliberately excludes `'a'`, `'button'`, `'script'`, `'style'`, and `'iframe'`. Use native `pf.Link`, `pf.Button`, or `pf.VNode(type='Link', ...)`.",
            },
        ],
        "note": "Reactive `style=lambda: {...}` callables work cleanly on standard DOM primitives (`Column`, `Row`, `Button`, `Text`, `CustomElement`), while media widgets (`Canvas`, `SVG`, `View3D`) require static style dictionaries.",
        "related": [("reactivity", "Reactivity, Context & Lifecycle"), ("routing", "Routing & Navigation"), ("graphics", "2D Canvas, Native SVG & 3D WebGL")],
    },
    {
        "slug": "reactivity",
        "group": "Core Model",
        "title": "Reactivity, Context & Lifecycle",
        "read_time": "~8 MIN READ · CORE SIGNALS",
        "summary": "Build instant zero-round-trip interfaces with fine-grained State, Computed, Effect, batch(), Scoped lifecycle cleanup, keyed For lists, Context, and ErrorBoundary.",
        "mental_model": (
            "Unlike virtual-DOM frameworks that re-run an entire component function top-to-bottom on every state change, **PyFront uses fine-grained signals** (similar to SolidJS, written in pure Python). "
            "Whenever a UI lambda or `pf.computed` reads `count.value`, PyFront subscribes *only that exact text node or property* to `count`. "
            "Calling `count.set(...)` skips re-building the rest of the page and sends a single surgical DOM patch."
        ),
        "who_its_for": {
            "beginner": "Understand why `lambda: f'{count.value}'` updates live UI automatically while plain `f'{count.value}'` freezes at mount time.",
            "experienced": "Master `.value` vs `.peek()`, `with pf.batch():`, keyed `For(..., key_fn=...)` reconciliation, child `Scope` auto-disposal, `Context`, and `ErrorBoundary`.",
            "prereqs": "Basic familiarity with Python functions, closures (`lambda`), and `UI Components & VNodes`.",
        },
        "body": (
            "All reactivity runs inside the browser Web Worker with zero HTTP latency. Furthermore, PyFront automatically creates a hierarchical **`Scope`** around every `Show`, `Dynamic`, `For` item, `Provider`, `ErrorBoundary`, and `Router` outlet—so timers, effects, and `pf.browser.observe_*` hooks registered inside a child branch clean up the moment that branch leaves the screen."
        ),
        "subsections": [
            {
                "id": "signals-vs-vdom",
                "heading": "Fine-Grained Signals & `.value` vs `.peek()`",
                "paragraphs": [
                    "One simple rule prevents 95% of reactivity surprises for beginners and experienced devs alike:",
                ],
                "diagram": {
                    "id": "signal-graph",
                    "title": "SURGICAL SIGNAL SUBSCRIPTION GRAPH",
                    "content": (
                        "  count = pf.state(0)\n"
                        "     |\n"
                        "     +--(reads count.value)--> doubled = pf.computed(lambda: count.value * 2)\n"
                        "     |                              |\n"
                        "     v                              v\n"
                        "  pf.Text(lambda: count.value)   pf.Text(lambda: doubled.value)\n"
                        "\n"
                        "  * Clicking button calls `count.set(count.peek() + 1)` -> NO effect loop!\n"
                        "  * Only the two Text nodes patch via `set_text` on next rAF tick."
                    ),
                },
                "bullets": [
                    ("Use `.value` to SUBSCRIBE", "Inside UI text/prop lambdas (`lambda: f'{count.value}'`), `pf.computed(...)`, and `pf.effect(...)`, always read `sig.value` so PyFront tracks the dependency."),
                    ("Use `.peek()` inside event/async handlers", "Inside `on_click`, timers, or coroutines that mutate state (`count.set(count.peek() + 1)`), use `.peek()` so reading current state never accidentally subscribes an enclosing scope."),
                    ("Batch multiple mutations cleanly", "Wrap multi-signal updates inside `with pf.batch():` so downstream computed values and DOM patches flush once at block exit instead of recalculating twice."),
                ],
                "code": {
                    "lang": "python",
                    "filename": "signals_batch.py",
                    "highlight": (1, 10),
                    "code": (
                        "first = pf.state('Ada')\n"
                        "last = pf.state('Lovelace')\n"
                        "full_name = pf.computed(lambda: f'{first.value} {last.value}')\n\n"
                        "def reset_user():\n"
                        "    # Both updates notify `full_name` ONCE when `with pf.batch()` exits:\n"
                        "    with pf.batch():\n"
                        "        first.set('Grace')\n"
                        "        last.set('Hopper')"
                    ),
                },
            },
            {
                "id": "control-flow-and-context",
                "heading": "Control Flow (`Show`, Keyed `For`, `Dynamic`) & Context",
                "paragraphs": [
                    "Choosing the right structural helper keeps lists fast and preserves input focus across updates:",
                ],
                "table": {
                    "columns": [
                        ("helper", "Control Flow Helper"),
                        ("behavior", "How DOM & Scopes Behave"),
                        ("use_when", "When to Use It"),
                    ],
                    "rows": [
                        {
                            "helper": "pf.Show(child, when=fn, fallback=...)",
                            "behavior": "Mounts `child` with fresh Scope only when `when` returns truthy; disposes cleanly on False",
                            "use_when": "Tabs, drawers, login gates, loading placeholders",
                        },
                        {
                            "helper": "pf.For(items, key_fn=..., render=...)",
                            "behavior": "Reconciles keyed rows via surgical `insert_child` / `remove_child` preserving existing rows",
                            "use_when": "Dynamic lists, chat logs, search results, tables",
                        },
                        {
                            "helper": "pf.Dynamic(render_fn)",
                            "behavior": "Re-evaluates child tree cleanly inside an isolated Scope when signals inside `render_fn` change",
                            "use_when": "Multi-step wizards or layout breakpoints (`is_desktop()`)",
                        },
                        {
                            "helper": "pf.ErrorBoundary(..., fallback=fn)",
                            "behavior": "Catches Python errors inside descendants and renders `(exc, reset)` fallback UI cleanly",
                            "use_when": "Playgrounds, optional charts, complex widgets",
                        },
                    ],
                },
                "steps": [
                    ("Lifecycle hooks (`on_mount` & `on_cleanup`)", "Register setup code cleanly inside a component using `pf.on_mount(fn)` (sync or async) and release handles/timers via `pf.on_cleanup(fn)`."),
                    ("Shared state via `Context`", "Avoid prop-drilling across 5 nested components: declare `theme_ctx = pf.create_context('dark')`, wrap pages in `pf.Provider(theme_ctx, value=..., *children)`, and read via `pf.use_context(theme_ctx)` cleanly even through `Outlet` and `Dynamic`."),
                ],
            },
        ],
        "rows": [
            {"api": "pf.state(initial, name=...)", "role": "Reactive signal with `.value`, `.peek()`, `.set()`, `.update()`, `.toggle()`"},
            {"api": "pf.computed(fn)", "role": "Lazy cached derived signal invalidated automatically when inputs change"},
            {"api": "pf.effect(fn) / with pf.batch():", "role": "Auto-cleaned side-effect & atomic multi-signal update transaction"},
            {"api": "pf.Show(node, when=..., fallback=...)", "role": "Conditional mount/unmount with child Scope disposal"},
            {"api": "pf.For(seq, key_fn=..., render=...)", "role": "Keyed list reconciliation emitting minimal DOM move/remove patches"},
            {"api": "pf.Dynamic(fn) / pf.ErrorBoundary", "role": "Reactive subtree swap & recoverable fault boundary"},
            {"api": "create_context / Provider / use_context", "role": "Scoped dependency injection across component trees and routes"},
            {"api": "pf.on_mount(fn) / pf.on_cleanup(fn)", "role": "Scope-bound mount (sync/async) and deterministic teardown hooks"},
        ],
        "lang": "python",
        "filename": "counter_card.py",
        "highlight": (2, 13),
        "code": (
            "@pf.component\n"
            "def CounterCard() -> pf.VNode:\n"
            "    count = pf.state(0)\n"
            "    items = pf.computed(lambda: [{'id': i, 'label': f'Step {i}'} for i in range(1, count.value + 1)])\n\n"
            "    pf.effect(lambda: pf.browser.document.set_title(f'Count: {count.value}'))\n\n"
            "    return pf.Column(\n"
            "        pf.Heading('Reactive Counter & List', level=2),\n"
            "        pf.Show(\n"
            "            pf.Text('Count is currently even'),\n"
            "            when=lambda: count.value % 2 == 0,\n"
            "            fallback=pf.Text('Count is odd'),\n"
            "        ),\n"
            "        pf.Button('Add Step', on_click=lambda: count.update(lambda n: n + 1)),\n"
            "        pf.For(items, key_fn=lambda r: r['id'], render=lambda r: pf.Text(r['label'])),\n"
            "    )"
        ),
        "walkthrough": [
            ("Line 3 · Local component signal", "`count` starts at `0` inside Worker memory."),
            ("Line 4 · Derived list signal", "`items` caches `list[dict]` cleanly and only recalculates when `count.value` changes."),
            ("Line 6 · Scope-bound side effect", "`pf.effect(...)` syncs the browser tab title automatically and cleans up if `CounterCard` unmounts."),
            ("Lines 10–14 · Conditional node branch", "`pf.Show` swaps between `'Count is currently even'` and `'Count is odd'` cleanly."),
            ("Line 16 · Keyed list reconciliation", "`pf.For` tracks items by `r['id']` so incrementing `count` appends one new row without re-creating rows `1..N`."),
        ],
        "secondary_code": {
            "lang": "python",
            "filename": "context_and_boundary.py",
            "code": (
                "role_ctx = pf.create_context('viewer')\n\n"
                "@pf.component\n"
                "def SafePanel() -> pf.VNode:\n"
                "    return pf.ErrorBoundary(\n"
                "        pf.Provider(\n"
                "            role_ctx,\n"
                "            pf.Text(lambda: f'Role: {pf.use_context(role_ctx)}'),\n"
                "            value='maintainer',\n"
                "        ),\n"
                "        fallback=lambda exc, reset: pf.Button(f'Recover: {exc}', on_click=lambda: reset()),\n"
                "    )"
            ),
        },
        "checklist": [
            "Pass callables (`lambda: f'{sig.value}'`) or raw signals (`pf.Text(sig)`) when you want text or properties to update dynamically.",
            "Always supply a stable `key_fn` to `pf.For` (never list index when rows reorder or delete).",
            "Use `sig.peek()` inside click handlers or async tasks when reading state only to compute the next mutation.",
            "Wrap non-trivial subtrees or playgrounds in `pf.ErrorBoundary` with a `reset()` recovery button.",
        ],
        "pitfalls": [
            {
                "mistake": "Writing `pf.Text(f'Count: {count.value}')` instead of `pf.Text(lambda: f'Count: {count.value}')`.",
                "fix": "An f-string evaluates eagerly *once* at component creation time. Wrap dynamic strings inside `lambda:` (or pass the signal directly for plain text) so `RuntimeRenderer` binds a reactive watcher.",
            },
            {
                "mistake": "Calling `pf.Show(lambda: cond.value, when_true=..., when_false=...)`.",
                "fix": "`pf.Show` expects positional VNode children (`pf.Show(true_node, when=cond_fn, fallback=false_node)`), NOT `when_true`/`when_false` kwargs.",
            },
            {
                "mistake": "Inside `pf.Provider(ctx, *children, value=...)`, passing `value` positionally before children.",
                "fix": "`value=` is a **keyword argument** on `pf.Provider(ctx, *children, value=...)`.",
            },
            {
                "mistake": "Creating top-level global signals inside a component function vs passing unique `name=` or closure scope.",
                "fix": "Local `pf.state(...)` inside a `@pf.component` creates fresh per-instance state automatically; keep module-level signals only for app-wide state (like viewport width or search modal open).",
            },
        ],
        "note": "Each `For` item runs inside its own isolated `Scope`; timers or `pf.browser.observe_*` hooks attached to rows clean up automatically when an item is removed.",
        "related": [("components", "UI Components & VNodes"), ("routing", "Routing & Navigation"), ("forms", "Forms & Validation")],
    },
    {
        "slug": "routing",
        "group": "Core Model",
        "title": "Routing & Navigation",
        "read_time": "~6 MIN READ · MULTI-PAGE SPAS",
        "summary": "Build fast single-page applications with History API routing, persistent Outlet shells, RouteGroup modules, typed URL parameters, and deep-link support.",
        "mental_model": (
            "In traditional websites, clicking a navigation link throws away the whole JavaScript/Python runtime and restarts from scratch (`~5 s` cold boot). "
            "**With `pf.Router`, Pyodide stays booted inside its Web Worker**: clicking `pf.Link` intercepts navigation, updates the browser URL bar cleanly via `history.pushState`, "
            "and swaps only the `<Outlet />` content area in milliseconds while your header and footer stay mounted."
        ),
        "who_its_for": {
            "beginner": "Wire multiple pages together with persistent navigation headers, custom 404 views, and working browser Back/Forward buttons.",
            "experienced": "Organize large route tables cleanly with `pf.RouteGroup`, typed URL captures (`str`, `int`, `float`, `path`), query params, and deep-link hydration.",
            "prereqs": "`Application Structure` and `UI Components & VNodes`.",
        },
        "body": (
            "Crucially, PyFront supports **true deep linking** cleanly out of the box: whether a user clicks `/docs/routing` inside your SPA or refreshes `http://host/docs/routing` in a brand-new tab, "
            "the ASGI backend serves the hydration shell and `pf.Router` mounts directly into `/docs/routing`."
        ),
        "subsections": [
            {
                "id": "spa-vs-deeplink",
                "heading": "How Deep Links vs SPA Navigation Work",
                "paragraphs": [
                    "Understanding both entry flows prevents broken links when deploying multi-page apps:",
                ],
                "diagram": {
                    "id": "routing-flows",
                    "title": "INITIAL DEEP LINK VS IN-APP SPA TRANSITION",
                    "content": (
                        "  A) Direct URL / Browser Refresh (/docs/routing)\n"
                        "     Browser GET /docs/routing -> ASGI serves HTML shell\n"
                        "     -> Worker boots -> pf.Router reads location -> mounts Outlet\n"
                        "\n"
                        "  B) In-App Click (pf.Link('Docs', to='/docs/routing'))\n"
                        "     bridge intercepts click -> history.pushState('/docs/routing')\n"
                        "     -> Router updates active signal -> swaps ONLY pf.Outlet()\n"
                        "     (Header, Sidebar, SearchPalette & WebAssembly Worker stay alive!)"
                    ),
                },
            },
            {
                "id": "route-patterns",
                "heading": "Layouts, `RouteGroup`, Typed Params & Queries",
                "paragraphs": [
                    "Keep shared chrome (`AppShell`, navbars, footers) mounted permanently inside a layout function returning `pf.Outlet()`, then map paths dynamically:",
                ],
                "bullets": [
                    ("Persistent layout + Outlet", "Pass `layout=shell_layout` to `pf.Router(...)` or per-group via `pf.RouteGroup('/docs', layout=docs_layout, routes=[...])` so pages swap seamlessly."),
                    ("Typed path parameters", "Parse URL segments directly into Python types using `{name:type}` or `<name:type>`: supported converters are `str`, `int`, `float`, and `path` (e.g. `/docs/{section:str}`, `/files/{subpath:path}`)."),
                    ("Hooks & imperative navigation", "Call `pf.navigate('/docs/forms')` from Python callbacks, and read live route data via `pf.use_route()`, `pf.use_params()`, and `pf.use_search_params()`."),
                    ("Custom 404 view", "Pass `not_found=not_found_page` to `pf.Router(...)` so typos display helpful navigation links cleanly instead of blank errors."),
                ],
                "callout": {
                    "label": "INTERNAL LINKS VS EXTERNAL URLS",
                    "text": "Always use `pf.Link('...', to='/path', active_class='')` for **internal** routes so clicks stay instant SPA transitions. For **external** URLs (`https://github.com/...`), use `pf.VNode(type='Link', props={'href': url, 'class_name': 'pf-ext-link'}, children=('GitHub ↗',))` so SPA router interception is bypassed cleanly.",
                },
            },
        ],
        "rows": [
            {"api": "pf.Router(layout=..., not_found=...)", "role": "Create History-API router managing `<Outlet />` & Back/Forward events"},
            {"api": "router.add_route(pattern, handler)", "role": "Register single route with optional `{param:int|str|float|path}` captures"},
            {"api": "pf.RouteGroup / pf.Route", "role": "Group routes under a shared URL prefix and nested layout"},
            {"api": "pf.Outlet()", "role": "Render slot inside layout where active child route mounts"},
            {"api": "pf.Link(label, to='/...', active_class='')", "role": "Zero-reload SPA anchor link (pass `active_class=''` for custom themes)"},
            {"api": "pf.navigate(path) / use_params / use_search_params", "role": "Programmatic navigation, route param lookup, and `?key=val` state"},
        ],
        "lang": "python",
        "filename": "multipage_router.py",
        "highlight": (1, 16),
        "code": (
            "import pyfront as pf\n\n"
            "def shell_layout() -> pf.VNode:\n"
            "    return pf.Column(\n"
            "        pf.Row(\n"
            "            pf.Link('Home', to='/', active_class=''),\n"
            "            pf.Link('Docs: Runtime', to='/docs/runtime?tab=api', active_class=''),\n"
            "            gap='md',\n"
            "        ),\n"
            "        pf.Outlet(),\n"
            "    )\n\n"
            "def doc_view(section: str) -> pf.VNode:\n"
            "    query = pf.use_search_params()\n"
            "    return pf.Column(\n"
            "        pf.Heading(f'Section: {section}', level=1),\n"
            "        pf.Text(lambda: f\"Query tab: {query.get('tab', 'overview')}\"),\n"
            "        pf.Button('Jump to Offline', on_click=lambda: pf.navigate('/docs/offline')),\n"
            "    )\n\n"
            "def home() -> pf.Router:\n"
            "    router = pf.Router(layout=shell_layout, not_found=lambda: pf.Heading('404 — Page Not Found'))\n"
            "    router.add_route('/', lambda: pf.Heading('Home'))\n"
            "    router.add_route('/docs/{section:str}', doc_view)\n"
            "    return router"
        ),
        "walkthrough": [
            ("Lines 3–11 · Persistent chrome layout", "`shell_layout` stays mounted across every transition; only `pf.Outlet()` updates."),
            ("Lines 13–19 · Typed parameter + query hook", "`{section:str}` passes `section` into `doc_view`, while `pf.use_search_params()` reads `?tab=api`."),
            ("Line 18 · Programmatic transition", "Clicking `Jump to Offline` calls `pf.navigate('/docs/offline')`, pushing History state without reloading Pyodide."),
            ("Line 22 · Explicit 404 fallback", "`not_found=` guarantees clean recovery UI when visitors hit unknown paths."),
        ],
        "checklist": [
            "Pass `active_class=''` on `pf.Link` when building custom visual themes so `.pf-link-active` defaults don't conflict with your palette.",
            "Render `pf.VNode(type='Link', props={'href': 'https://...', 'class_name': 'pf-ext-link'})` for outbound HTTP URLs instead of `pf.Link`.",
            "Always provide a friendly `not_found=` page on `pf.Router` with a link back to `/`.",
            "Remember `pf.browser.document.set_title(...)` on route entry so browser history & tabs display clear titles.",
        ],
        "pitfalls": [
            {
                "mistake": "Passing an external `https://...` URL into `pf.Link(..., to='https://github.com/...')`.",
                "fix": "`pf.Link` normalizes paths for History API routing (prepending `/`). Build external links via `pf.VNode(type='Link', props={'href': url, 'class_name': 'pf-ext-link'}, ...)`.",
            },
            {
                "mistake": "Returning a raw `pf.Page` directly instead of mounting `pf.Outlet()` inside a layout.",
                "fix": "If `Router(layout=...)` omits `pf.Outlet()`, matched child routes won't appear! Always include `pf.Outlet()` inside custom layouts.",
            },
            {
                "mistake": "Adding manual hash links (`href='#overview'`) using `pf.Link`.",
                "fix": "For in-page fragment anchors (`#overview`, `#pitfalls`), use `pf.VNode(type='Link', props={'href': '#overview', 'class_name': 'pf-ext-link'}, children=...)` so they scroll directly without triggering SPA route matching.",
            },
        ],
        "note": "Deep-link refreshing works cleanly out of the box when running under PyFront's built-in ASGI server: unknown static paths fall through to the hydration shell so `pf.Router` handles routing cleanly.",
        "related": [("components", "UI Components & VNodes"), ("quickstart", "Application Structure"), ("deployment", "Deployment, SEO & Browser Matrix")],
    },
    {
        "slug": "forms",
        "group": "Core Model",
        "title": "Forms & Validation",
        "read_time": "~6 MIN READ · INPUTS & VALIDATION",
        "summary": "Build accessible multi-field forms cleanly using FormState, FieldState, composable sync validators, controlled widgets, and CPython submission.",
        "mental_model": (
            "Good web forms validate twice for two different reasons: **client-side validation (`FormState`) gives instant typo feedback** in browser Python before waiting on a server, "
            "while **`@app.server` enforces real security & business invariants on CPython** because browser inputs can always be bypassed by curl or custom WebSocket clients."
        ),
        "who_its_for": {
            "beginner": "Connect `Input`, `Textarea`, `Select`, `Checkbox`, and `Switch` to reactive state with inline error messages and disabled submit states.",
            "experienced": "Compose custom Python validators, handle `ev.value` checkbox payload normalization, and gate `@app.server` RPC writes cleanly.",
            "prereqs": "`Reactivity, Context & Lifecycle` and `ASGI Backend, RPC & Streaming`.",
        },
        "body": (
            "`pf.FormState` manages field signals, validation error text, dirty/touched tracking, and async submission inside accessible controls "
            "(`aria-invalid` and `aria-describedby` wire up cleanly in `pf.Input` and `pf.Textarea`)."
        ),
        "subsections": [
            {
                "id": "two-layer-validation",
                "heading": "Two-Layer Validation Flow (UX vs Security)",
                "paragraphs": [
                    "Keep instant field feedback in browser Python while always re-checking rules inside your `@app.server` handler:",
                ],
                "diagram": {
                    "id": "two-layer-validation",
                    "title": "CLIENT UX CHECK -> SERVER AUTHORITATIVE VALIDATION",
                    "content": (
                        "  [User types in Input / Checkbox]\n"
                        "        |\n"
                        "        v\n"
                        "  FormState validators (required, min_length, email_validator)\n"
                        "        +-- Invalid? -> Show error under field; skip RPC!\n"
                        "        +-- Valid?   -> await pf.rpc('submit_form', **vals)\n"
                        "                              |\n"
                        "                              v\n"
                        "                       @app.server on CPython\n"
                        "                       (re-check auth, length, DB constraints)"
                    ),
                },
            },
            {
                "id": "form-controls",
                "heading": "Built-In Controls, Validators & Event Payloads",
                "paragraphs": [
                    "Bind controlled fields directly to `form.field(name).value` and `form.field(name).error`, updating via `on_input` or `on_change`:",
                ],
                "table": {
                    "columns": [
                        ("control", "PyFront Form Control"),
                        ("event", "Callback & Payload Field"),
                        ("options", "Key Props / Types"),
                    ],
                    "rows": [
                        {
                            "control": "pf.Input(...)",
                            "event": "`on_input=lambda ev: ...` (`ev.value` string)",
                            "options": "`type='text'|'email'|'password'|'number'|'search'|'url'|'range'|'color'`, `min_value`, `max_value`, `step`",
                        },
                        {
                            "control": "pf.Textarea(...)",
                            "event": "`on_input=lambda ev: ...` (`ev.value` string)",
                            "options": "`rows=...`, `label=`, `error=`, `placeholder=`",
                        },
                        {
                            "control": "pf.Select(options=...)",
                            "event": "`on_change=lambda ev: ...` (`ev.value` selected key)",
                            "options": "`options=[('key', 'Label'), ...]`",
                        },
                        {
                            "control": "pf.Checkbox / pf.Switch",
                            "event": "`on_change=lambda ev: ...` (`bool(ev.value)`!)",
                            "options": "Normalized boolean inside `ev.value` (NOT `ev.checked`)",
                        },
                    ],
                },
                "bullets": [
                    ("Built-in synchronous validators", "Combine `[pf.required('Message'), pf.min_length(5), pf.email_validator()]` cleanly per field, or write any Python callable `(val) -> str | None` returning `None` when valid."),
                    ("Atomic async submit gate", "`await form.submit(async_fn)` validates **all** registered fields first, populates any error states cleanly, and only runs `async_fn(values_dict)` when every field passes."),
                ],
                "callout": {
                    "label": "CHECKBOX GOTCHA (`ev.value` vs `ev.checked`)",
                    "text": "`bridge/main.js` normalizes HTML checkbox checked state directly into `payload.value`. Always read `bool(ev.value)` inside `pf.Checkbox(..., on_change=...)`—accessing `ev.checked` raises `AttributeError`.",
                },
            },
        ],
        "rows": [
            {"api": "pf.FormState(schema) / form.field(name)", "role": "Tracks field `.value`, `.error`, dirty state, and validates schema rules"},
            {"api": "await form.submit(fn)", "role": "Runs all validators; invokes `fn(values)` only if valid"},
            {"api": "pf.required / pf.min_length / pf.email_validator", "role": "Built-in composable field validation predicates"},
            {"api": "pf.Input / Textarea / Select", "role": "Controlled accessible fields wiring `label`, `error`, & `aria-invalid`"},
            {"api": "pf.Checkbox / pf.Switch", "role": "Boolean toggles reporting checked status cleanly via `ev.value`"},
        ],
        "lang": "python",
        "filename": "validated_form.py",
        "highlight": (1, 14),
        "code": (
            "# Client component (`client/`):\n"
            "def _slug_validator(value: str) -> str | None:\n"
            "    return None if value.replace('-', '').isalnum() else 'Use letters, numbers, or dashes only.'\n\n"
            "form = pf.FormState({\n"
            "    'email': ('', [pf.required('Email is required.'), pf.email_validator()]),\n"
            "    'slug': ('demo-app', [pf.required(), pf.min_length(3), _slug_validator]),\n"
            "})\n"
            "agree = pf.state(False)\n"
            "status = pf.state('')\n\n"
            "async def handle_submit(_ev):\n"
            "    if not agree.peek():\n"
            "        status.set('Please confirm terms first.')\n"
            "        return\n"
            "    ok = await form.submit(lambda vals: pf.rpc('create_project_record', **vals))\n"
            "    if ok:\n"
            "        status.set('Submitted cleanly to CPython!')"
        ),
        "walkthrough": [
            ("Lines 2–3 · Custom Python validator", "Any plain Python function returning an error string (or `None` when valid) works seamlessly alongside built-in validators."),
            ("Lines 5–8 · Declarative schema", "`pf.FormState` wires initial defaults and validator lists into reactive `FieldState` signals per key."),
            ("Lines 12–18 · Gated RPC submit", "Clicking submit verifies custom checks (`agree.peek()`) and delegates full schema verification to `await form.submit(...)` cleanly."),
        ],
        "secondary_code": {
            "lang": "python",
            "filename": "form_controls_view.py",
            "code": (
                "pf.Column(\n"
                "    pf.Input(\n"
                "        label='Work Email',\n"
                "        type='email',\n"
                "        value=form.field('email').value,\n"
                "        error=form.field('email').error,\n"
                "        on_input=lambda ev: form.set_value('email', ev.value or ''),\n"
                "    ),\n"
                "    pf.Checkbox(\n"
                "        'Confirm policy',\n"
                "        checked=agree,\n"
                "        on_change=lambda ev: agree.set(bool(ev.value)),\n"
                "    ),\n"
                "    pf.Button('Submit', on_click=handle_submit),\n"
                "    pf.Text(lambda: status.value),\n"
                ")"
            ),
        },
        "checklist": [
            "Read `bool(ev.value)` (never `ev.checked`) in `Checkbox` and `Switch` `on_change` handlers.",
            "Bind both `value=` and `error=` from `form.field(key)` so inline accessibility error states update automatically.",
            "Always re-validate lengths, formats, and permissions inside `@app.server` handlers.",
        ],
        "pitfalls": [
            {
                "mistake": "Reading `ev.checked` inside `pf.Checkbox(..., on_change=...)`.",
                "fix": "`bridge/main.js` sends boolean checkbox state in `payload.value`. Use `bool(ev.value)` cleanly.",
            },
            {
                "mistake": "Trusting client `FormState` validation alone before inserting into SQLite/Postgres on the backend.",
                "fix": "Any visitor can craft WebSocket payloads over `/_pyfront/rpc`. Re-validate types, ranges, and `session` authorization inside your `@app.server` handler.",
            },
            {
                "mistake": "Forgetting `or ''` when passing `ev.value` into `form.set_value(...)` during clear/reset events.",
                "fix": "Use `ev.value or ''` so `set_value` always receives a clean `str`.",
            },
        ],
        "note": "`pf.FormState` validates instantaneously inside the browser Worker with zero server round-trips, giving responsive inline hints even on slow connections.",
        "related": [("server-rpc", "ASGI Backend, RPC & Streaming"), ("browser-apis", "Browser APIs, Files & Observers"), ("reactivity", "Reactivity, Context & Lifecycle")],
    },
]
