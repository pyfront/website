"""Detailed Full-Stack & Graphics guides distilled from D:\\PYFRONT\\docs."""

from __future__ import annotations

FULLSTACK_GRAPHICS_SECTIONS: list[dict[str, object]] = [
    {
        "slug": "server-rpc",
        "group": "Full-Stack & Graphics",
        "title": "ASGI Backend, RPC & Streaming",
        "read_time": "~8 MIN READ · FULL-STACK",
        "summary": "Execute native CPython functions via @app.server, inject per-visitor Session state, stream live tokens with rpc_stream, and cache requests via use_query.",
        "mental_model": (
            "You do not need to hand-write REST URLs, OpenAPI JSON serializers, or `fetch()` boilerplate just for your UI to call your backend. "
            "**Decorate a Python function in `app.py` with `@app.server` and call `await pf.rpc(...)` from browser Python.** "
            "PyFront handles the authenticated WebSocket connection (`/_pyfront/rpc`), offloads synchronous functions onto worker threads automatically, "
            "injects isolated per-connection `pf.Session` state, and even streams Python generators (`rpc_stream`) directly into reactive signals."
        ),
        "who_its_for": {
            "beginner": "Call server-side Python cleanly from a button click, save per-user state without global bugs, and stream live AI/build logs.",
            "experienced": "Inspect `v: 2` WebSocket protocol limits (`1 MiB` frame default, `Origin` check, `hmac.compare_digest` tokens), `anyio.to_thread.run_sync`, `use_query` TTL invalidation, and multi-worker scaling rules.",
            "prereqs": "`Application Structure` (`app.py` vs `client/`) and Python `async` / `await`.",
        },
        "body": (
            "Every call routes over `/_pyfront/rpc` (`v: 2` protocol) into your Starlette/Uvicorn ASGI server. "
            "Because sync handlers execute via `anyio.to_thread.run_sync(...)`, even blocking database queries or heavy NumPy calls never freeze other connected visitors' event loops."
        ),
        "subsections": [
            {
                "id": "rpc-architecture",
                "heading": "How Authenticated `/_pyfront/rpc` (`v: 2`) Works",
                "paragraphs": [
                    "When a tab opens, PyFront negotiates a cryptographically random `session_id` and `session_token` (`secrets.token_urlsafe(32)`, compared using constant-time `hmac.compare_digest`). Every WebSocket handshake enforces strict `Origin` header validation and caps incoming frames at `1 MiB` by default:",
                ],
                "diagram": {
                    "id": "rpc-architecture",
                    "title": "AUTHENTICATED WEBSOCKET RPC & SESSION PIPELINE",
                    "content": (
                        "  [Pyodide Worker UI]                  [CPython Uvicorn ASGI]\n"
                        "   await pf.rpc('run_job', id=9) -----> Origin + Token check\n"
                        "                                              |\n"
                        "                                              v\n"
                        "                                     Look up @app.server('run_job')\n"
                        "                                     Inject `session: pf.Session`\n"
                        "                                     Sync def? -> anyio.to_thread\n"
                        "   <--- JSON response / stream chunks --------+ (debug=False redacts trace)"
                    ),
                },
            },
            {
                "id": "rpc-and-session",
                "heading": "`@app.server` Modes & Per-Connection `Session`",
                "paragraphs": [
                    "Declare `session: pf.Session` as a parameter on any server function whenever you need isolated per-user state (wizard progress, user profile, rate-limit counters)—PyFront injects it cleanly on CPython while visitors cannot spoof another tab's `session.data`:",
                ],
                "table": {
                    "columns": [
                        ("mode", "Server Handler Style"),
                        ("execution", "How CPython Runs It"),
                        ("client_call", "Client Invocation Pattern"),
                    ],
                    "rows": [
                        {
                            "mode": "`def sync_fn(...) -> dict`",
                            "execution": "Offloaded off event loop via `anyio.to_thread.run_sync`",
                            "client_call": "`await pf.rpc('sync_fn', ...)`",
                        },
                        {
                            "mode": "`async def async_fn(...) -> dict`",
                            "execution": "Awaited directly on Starlette asyncio event loop",
                            "client_call": "`await pf.rpc('async_fn', ...)`",
                        },
                        {
                            "mode": "`async def stream_fn(...): yield ...`",
                            "execution": "Streams chunks incrementally with client `.cancel()` support",
                            "client_call": "`async for chunk in pf.rpc_stream('stream_fn'):`",
                        },
                    ],
                },
                "code": {
                    "lang": "python",
                    "filename": "server_and_client_rpc.py",
                    "highlight": (1, 10),
                    "code": (
                        "@app.server('fetch_greeting')\n"
                        "async def fetch_greeting(name: str, session: pf.Session) -> dict[str, str]:\n"
                        "    clean = name.strip()[:40] or 'Developer'\n"
                        "    visits = int(session.data.get('visits', 0)) + 1\n"
                        "    session.data['visits'] = visits\n"
                        "    return {'greeting': f'Hello {clean} (visit #{visits})'}\n\n"
                        "# Called from browser Python (`client/`):\n"
                        "res = await pf.rpc('fetch_greeting', name='Ada')"
                    ),
                },
                "callout": {
                    "label": "SECURITY & MULTI-WORKER SCALING",
                    "text": "1) Never put per-user state in module-level Python globals inside `app.py`—every visitor would overwrite everyone else! Always use `session.data` or your database. 2) With `workers > 1`, configure sticky routing or plug a shared `SessionStore`.",
                },
            },
            {
                "id": "queries-and-streaming",
                "heading": "Reactive `use_query` Caching, `rpc_stream` & Push Events",
                "paragraphs": [
                    "Fetching data manually with `try/except/loading` flags gets repetitive fast. `pf.use_query(key, fetcher, ttl=...)` wraps any async RPC into three reactive signals—`data`, `loading`, and `error`—with TTL memoization and explicit cache busting (`pf.invalidate_query(key)` or `pf.clear_query_cache()`).",
                    "For progressive outputs (LLM tokens, log tails, multi-stage pipelines), yield JSON-serializable chunks from an async generator `@app.server` handler and consume them via `async for chunk in pf.rpc_stream(...)` cleanly with `await stream.cancel()`.",
                ],
                "bullets": [
                    ("Reactive `use_query` signals", "Read `q.data.value`, `q.loading.value`, `q.error.value`, and force fresh reload via `await q.refetch(bypass_cache=True)`."),
                    ("Streaming generators (`rpc_stream`)", "Assign `stream = pf.rpc_stream('build_log', target='app')`, iterate `async for item in stream:`, and call `await stream.cancel()` cleanly if the user clicks Stop."),
                    ("Server-initiated push (`on_server_event`)", "Subscribe browser handlers via `pf.on_server_event('job_done', callback)` to react when background server work emits an event on the session."),
                ],
            },
        ],
        "rows": [
            {"api": "@app.server / @app.server('name')", "role": "Register sync, async, or streaming generator handler on host CPython"},
            {"api": "session: pf.Session", "role": "Server-injected per-connection state (`session.data` dict)"},
            {"api": "await pf.rpc(name, *args, **kwargs)", "role": "Invoke backend CPython endpoint over `/_pyfront/rpc`"},
            {"api": "pf.rpc_stream(name, ...) + .cancel()", "role": "Async iterator receiving progressive chunks from generator RPCs"},
            {"api": "pf.use_query(key, fn, ttl=...)", "role": "TTL-cached reactive resource exposing `.data`, `.loading`, `.error`, `.refetch()`"},
            {"api": "invalidate_query / clear_query_cache", "role": "Invalidate stale query cache entries after mutations"},
            {"api": "pf.on_server_event(event_name, cb)", "role": "Listen to server-pushed session events inside browser Scope"},
        ],
        "lang": "python",
        "filename": "stream_and_query_pipeline.py",
        "highlight": (1, 14),
        "code": (
            "# In app.py (CPython):\n"
            "@app.server('stream_build_log')\n"
            "async def stream_build_log(project_name: str):\n"
            "    for idx, stage in enumerate(('boundary', 'bundle', 'ready'), start=1):\n"
            "        await asyncio.sleep(0.2)\n"
            "        yield {'step': idx, 'total': 3, 'stage': stage, 'detail': f'{project_name}: {stage}'}\n\n"
            "# In client/ (Pyodide WebAssembly):\n"
            "logs = pf.state([])\n"
            "async def run_stream():\n"
            "    logs.set([])\n"
            "    stream = pf.rpc_stream('stream_build_log', project_name='demo')\n"
            "    async for chunk in stream:\n"
            "        logs.update(lambda prev, c=chunk: [*prev, c['detail']])"
        ),
        "walkthrough": [
            ("Lines 2–6 · Async generator RPC", "`yield` sends incremental JSON frames over `/_pyfront/rpc` immediately without waiting for the whole loop to finish."),
            ("Lines 12–14 · Live progressive UI updates", "Each yielded chunk triggers `logs.update(...)` cleanly inside the Worker, appending rows smoothly to `pf.For`."),
            ("Error safety (`debug=False`)", "If an unhandled CPython exception occurs, server logs keep the full stack trace while the browser receives a safe `PyFrontServerError`."),
        ],
        "checklist": [
            "Store per-user state in `session.data` or a database—never module globals in `app.py`.",
            "Keep JSON arguments and return payloads comfortably under the `1 MiB` default WebSocket frame limit (use `@app.upload` for large binaries).",
            "Forward `Upgrade`, `Connection`, `Host`, and `Origin` headers on `/_pyfront/rpc` behind reverse proxies.",
            "Leave `debug=False` in production so server tracebacks stay on the host.",
        ],
        "pitfalls": [
            {
                "mistake": "Storing user carts or temporary state in top-level Python globals inside `app.py`.",
                "fix": "All browser tabs share one `app.py` process. Inject `session: pf.Session` into `@app.server` handlers and store user state inside `session.data`.",
            },
            {
                "mistake": "Returning non-JSON Python objects (like open database rows, `Path`, or `datetime`) straight from `@app.server`.",
                "fix": "Convert return values cleanly into JSON primitives (`str`, `int`, `float`, `bool`, `list`, `dict`).",
            },
            {
                "mistake": "Deploying behind Nginx/Caddy without WebSocket upgrade headers on `/_pyfront/rpc`.",
                "fix": "Without `Upgrade`/`Connection` and forwarded `Origin`/`Host`, `/_pyfront/rpc` fails handshake or closes with `1008`.",
            },
            {
                "mistake": "Sending multi-megabyte binary files via `pf.rpc('save', data=raw_bytes)`.",
                "fix": "RPC messages are JSON-framed with a `1 MiB` frame ceiling. Stream files cleanly using `BrowserFile.upload()` + `@app.upload`.",
            },
        ],
        "note": "Always handle `pf.PyFrontServerError` cleanly around `await pf.rpc(...)` calls so network hiccups or server validation errors render clear user feedback instead of unhandled exceptions.",
        "related": [("browser-apis", "Browser APIs, Files & Observers"), ("forms", "Forms & Validation"), ("deployment", "Deployment, SEO & Browser Matrix")],
    },
    {
        "slug": "browser-apis",
        "group": "Full-Stack & Graphics",
        "title": "Browser APIs, Files & Observers",
        "read_time": "~7 MIN READ · BROWSER INTEROP",
        "summary": "Use clipboard, storage, zero-copy file picking & @app.upload progress, browser downloads, drag-and-drop, and auto-cleaning observers from Python.",
        "mental_model": (
            "Because your UI Python lives inside a background Web Worker, standard browser globals like `window`, `document`, and `localStorage` do not exist directly in your Python module scope. "
            "**`pf.browser` solves this cleanly**: it gives you idiomatic async Python APIs backed by safe `postMessage` calls (and zero-copy `ArrayBuffer` transfers for files), "
            "while automatically removing resize/intersection/scroll observers whenever the owning UI branch unmounts."
        ),
        "who_its_for": {
            "beginner": "Copy text to the clipboard, save preferences in `localStorage`, pick or download files, and lazily animate elements as they scroll into view.",
            "experienced": "Transfer large binaries via Transferable `ArrayBuffer`, stream multipart uploads to `@app.upload` with SHA-256 verification, and manage `preview_url()` revocation + Scope cleanup.",
            "prereqs": "`Runtime Architecture` (Web Worker isolation) and `ASGI Backend, RPC & Streaming`.",
        },
        "body": (
            "Instead of mixing ad-hoc JS scripts with Python state, reach for `pf.browser` for every browser primitive: `document.set_title`, `location`, "
            "`storage` / `session_storage`, `clipboard`, `files` (`pick`, `read_bytes`, `upload`, `download_*`, `on_drop`), timers, and DOM observers."
        ),
        "subsections": [
            {
                "id": "worker-browser-bridge",
                "heading": "Zero-Copy Worker <-> Main-Thread Bridge",
                "paragraphs": [
                    "Large files never bloat JSON RPC frames: `pf.browser.files` transfers raw bytes over Transferable `ArrayBuffer` channels and uploads multipart payloads to `@app.upload`:",
                ],
                "diagram": {
                    "id": "file-upload-flow",
                    "title": "BROWSER FILE PICKING, PREVIEW & @app.upload FLOW",
                    "content": (
                        "  [OS Picker / Drag & Drop] -> Main-thread BrowserFile handle\n"
                        "        |\n"
                        "        +--(preview_url)--> blob:... URL for instant <img> preview\n"
                        "        |\n"
                        "        +--(read_bytes)---> Transferable ArrayBuffer (zero-copy -> Worker)\n"
                        "        |\n"
                        "        +--(file.upload)--> POST /_pyfront/upload (progress %) -> @app.upload\n"
                        "                                                    (filename, bytes, sha256)"
                    ),
                },
            },
            {
                "id": "files-uploads",
                "heading": "File Picking, Local Previews & `@app.upload`",
                "paragraphs": [
                    "`await pf.browser.files.pick(...)` opens the OS file dialog cleanly with extension and size limits (`accept=['image/*', '.csv']`, `max_size_bytes=...`) and returns rich `BrowserFile` handles:",
                ],
                "steps": [
                    ("Pick or accept dropped files", "Call `files = await pf.browser.files.pick(multiple=False, accept=['.txt', 'image/*'], max_size_bytes=5*1024*1024)` or attach `pf.browser.files.on_drop(...)` onto a container."),
                    ("Inspect or preview inside Pyodide", "Read raw bytes locally (`await file.read_bytes()`), or request a lightweight object URL (`url = await file.preview_url()`). Always call `await file.revoke_preview(url)` when clearing previews to free browser memory."),
                    ("Stream binary uploads to CPython", "Call `await file.upload(on_progress=...)`—CPython `@app.upload` handlers receive `(filename: str, content: bytes, sha256: str, session: pf.Session)` cleanly."),
                ],
                "code": {
                    "lang": "python",
                    "filename": "file_upload_pair.py",
                    "highlight": (1, 10),
                    "code": (
                        "# Browser client (`client/`):\n"
                        "files = await pf.browser.files.pick(multiple=False, accept=['.txt', 'image/*'])\n"
                        "if files:\n"
                        "    res = await files[0].upload(on_progress=lambda loaded, total, pct: status.set(f'{pct:.0f}%'))\n"
                        "    status.set(f\"Uploaded {res['filename']} ({res['sha256'][:12]}...)\")\n\n"
                        "# Host backend (`app.py`):\n"
                        "@app.upload\n"
                        "async def accept_file(filename: str, content: bytes, sha256: str, session: pf.Session) -> dict:\n"
                        "    return {'filename': filename, 'bytes': len(content), 'sha256': sha256}"
                    ),
                },
            },
            {
                "id": "observers-clipboard",
                "heading": "Storage, Clipboard, Timers & Auto-Cleaning Observers",
                "paragraphs": [
                    "Check exact method names and parameter orders in `0.1.0a1` cleanly using this quick table:",
                ],
                "table": {
                    "columns": [
                        ("area", "Browser Capability"),
                        ("api", "Verified 0.1.0a1 API"),
                        ("note", "Important Rule / Signature"),
                    ],
                    "rows": [
                        {
                            "area": "Clipboard",
                            "api": "pf.browser.clipboard.copy_text(s) / read_text()",
                            "note": "Method is `copy_text(...)` (NOT `write_text`)",
                        },
                        {
                            "area": "Web Storage",
                            "api": "pf.browser.storage / pf.browser.session_storage",
                            "note": "Use `.get()`, `.get_async()`, `.set()`, `.remove()`",
                        },
                        {
                            "area": "File Downloads",
                            "api": "pf.browser.files.download_text(name, s) / download_bytes",
                            "note": "Triggers clean browser save dialog from generated Python data",
                        },
                        {
                            "area": "Observers",
                            "api": "observe_resize / observe_intersection / observe_scroll / observe_window_resize",
                            "note": "Detach automatically via Scope cleanup on unmount",
                        },
                        {
                            "area": "Timers",
                            "api": "pf.browser.set_timeout(delay_ms, callback)",
                            "note": "`delay_ms` is the FIRST positional argument before callback!",
                        },
                    ],
                },
                "callout": {
                    "label": "TIMER & DOCUMENT SIGNATURES IN `0.1.0a1`",
                    "text": "1) `pf.browser.set_timeout(delay_ms, cb)` puts milliseconds **first** (opposite of JavaScript's `setTimeout(cb, ms)`!). 2) `pf.browser.document` exposes `set_title(title)`—there is no readable `.title` property.",
                },
            },
        ],
        "rows": [
            {"api": "pf.browser.files.pick(...) -> list[BrowserFile]", "role": "Native file dialog with MIME/extension & max byte size filtering"},
            {"api": "BrowserFile.read_bytes / preview_url / upload", "role": "Zero-copy Worker read, object URL preview, & progress upload to `@app.upload`"},
            {"api": "download_text / download_bytes / on_drop", "role": "Trigger client file exports or accept drag-and-drop uploads"},
            {"api": "pf.browser.clipboard.copy_text / read_text", "role": "Async clipboard integration with graceful permission handling"},
            {"api": "pf.browser.storage / session_storage", "role": "Persistent `localStorage` and per-tab `sessionStorage` helpers"},
            {"api": "observe_resize / observe_intersection / observe_scroll", "role": "Viewport & element observers auto-disposed on Scope teardown"},
            {"api": "pf.browser.set_timeout(delay_ms, cb)", "role": "Scope-bound timer taking `delay_ms` first"},
        ],
        "lang": "python",
        "filename": "observers_and_clipboard.py",
        "highlight": (1, 10),
        "code": (
            "import json\n"
            "import pyfront as pf\n\n"
            "# Executed inside a mounted component Scope:\n"
            "width = pf.state(0)\n"
            "in_view = pf.state(False)\n\n"
            "pf.browser.observe_resize('chart-box', lambda dims: width.set(dims['width']))\n"
            "pf.browser.observe_intersection('exhibit-3d', lambda info: in_view.set(bool(info.get('is_intersecting'))))\n\n"
            "async def copy_diag():\n"
            "    await pf.browser.clipboard.copy_text('pip install pyfront-web==0.1.0a1')\n"
            "    pf.browser.set_timeout(1800, lambda: status.set(''))\n\n"
            "def export_diag():\n"
            "    pf.browser.files.download_text('diagnostics.json', json.dumps(pf.runtime_diagnostics(), indent=2))"
        ),
        "walkthrough": [
            ("Lines 8–9 · Zero-boilerplate observers", "`observe_resize` and `observe_intersection` watch elements by `test_id` / reference and stop automatically when unmounted."),
            ("Line 12 · Native clipboard write", "`copy_text(...)` invokes `navigator.clipboard.writeText` cleanly over the bridge."),
            ("Line 13 · Scoped feedback timer", "`set_timeout(1800, ...)` clears the toast/status after `1.8 s` without manual `clearTimeout` cleanup on navigation."),
            ("Line 16 · Browser file generation", "`download_text` exports live Pyodide data straight to disk without sending a byte to the backend."),
        ],
        "checklist": [
            "Always put `delay_ms` first in `pf.browser.set_timeout(delay_ms, callback)`.",
            "Call `file.revoke_preview(url)` when replacing or clearing `BrowserFile.preview_url()` previews.",
            "Use `@app.upload` (never plain `@app.server` JSON) for binary files larger than RPC frames.",
            "Use `pf.browser.observe_intersection` to lazy-mount heavy WebGL/Canvas panels only when scrolled into view.",
        ],
        "pitfalls": [
            {
                "mistake": "Calling `pf.browser.set_timeout(callback, 1500)` using JavaScript parameter order.",
                "fix": "In `0.1.0a1`, `delay_ms` is the **first** argument (`set_timeout(1500, callback)`).",
            },
            {
                "mistake": "Calling `pf.browser.clipboard.write_text(...)` or reading `pf.browser.document.title`.",
                "fix": "The verified PyFront methods are `pf.browser.clipboard.copy_text(...)` and `pf.browser.document.set_title(...)`.",
            },
            {
                "mistake": "Uploading files without `accept` / `max_size_bytes` guards or server-side validation.",
                "fix": "Always check byte sizes, extension/MIME sanity, and `sha256` inside your `@app.upload` CPython handler.",
            },
        ],
        "note": "Every observer or timer attached inside a `Show`, `Dynamic`, `For` item, or route component disconnects automatically via `Scope.on_cleanup` when that subtree leaves the DOM.",
        "related": [("graphics", "2D Canvas, Native SVG & 3D WebGL"), ("runtime", "Runtime Architecture"), ("server-rpc", "ASGI Backend, RPC & Streaming")],
    },
    {
        "slug": "graphics",
        "group": "Full-Stack & Graphics",
        "title": "2D Canvas, Native SVG & 3D WebGL",
        "read_time": "~8 MIN READ · GRAPHICS ENGINES",
        "summary": "Choose cleanly between Native SVG DOM, high-DPI 2D Canvas editors, 60 FPS keyframe tweens, and lazy Three.js 0.187.0 3D WebGL scenes.",
        "mental_model": (
            "Apps that only display dashboards or forms should never pay the download cost of a 3D engine. "
            "**PyFront exposes all graphics systems via PEP-562 lazy submodules (`pyfront.svg`, `pyfront.graphics`, `pyfront.graphics3d`)** "
            "and only provisions `Three.js 0.187.0` when AST detection sees 3D imports. When you *do* render visuals, Python owns clean scene-graph nodes "
            "while animation tweens run at 60 FPS on the browser's main `requestAnimationFrame` loop with zero per-frame Worker round-trips."
        ),
        "who_its_for": {
            "beginner": "Pick the right renderer cleanly (`SVG` vs `Canvas` vs `Three.js`), draw shapes with click handlers, and export SVG XML cleanly.",
            "experienced": "Explore HiDPI `Canvas` dirty-layer caching + `Float32Array` batches, `EditorController`/`HistoryManager`, `InstancedMesh` + `.glb` loading, and Chromium ANGLE/SVG flex sizing pitfalls.",
            "prereqs": "`UI Components & VNodes` (especially static styles on media widgets).",
        },
        "body": (
            "Having three distinct engines side by side lets you pick the exact abstraction for every visual task—from crisp responsive vector diagrams (`SVG`), "
            "to dense interactive editors (`Canvas`), up to physically based WebGL scenes (`View3D`)."
        ),
        "subsections": [
            {
                "id": "picking-an-engine",
                "heading": "Choosing the Right Engine: SVG vs 2D Canvas vs 3D WebGL",
                "paragraphs": [
                    "Don't reach for WebGL when crisp scalable vectors fit better, and don't force DOM SVG for 5,000 rapidly moving particles:",
                ],
                "table": {
                    "columns": [
                        ("engine", "PyFront Submodule"),
                        ("tech", "Browser Primitive"),
                        ("best_for", "Best Used For & Strengths"),
                    ],
                    "rows": [
                        {
                            "engine": "pyfront.svg (H2)",
                            "tech": "Real SVG DOM (`http://www.w3.org/2000/svg`)",
                            "best_for": "Logos, technical diagrams, crisp infinite zoom, DOM/ARIA focus, `parse_svg`/`serialize_svg`",
                        },
                        {
                            "engine": "pyfront.graphics (H1/H3)",
                            "tech": "HiDPI HTML5 Canvas + `Float32Array`",
                            "best_for": "Thousands of shapes, pixel/vector editors (`SelectionManager`, `HistoryManager`), dirty-layer caching",
                        },
                        {
                            "engine": "pyfront.graphics3d (3D)",
                            "tech": "Three.js 0.187.0 WebGL2 ESM",
                            "best_for": "PBR materials, `.glb`/`.gltf` models, `OrbitControls`, `raycast_scene`, GPU `InstancedMesh`",
                        },
                    ],
                },
            },
            {
                "id": "canvas-and-svg",
                "heading": "Retained 2D Canvas, Native SVG & 60 FPS Motion",
                "paragraphs": [
                    "**Retained 2D Canvas (`pyfront.graphics.Canvas`)** handles high-DPI `devicePixelRatio` scaling, offscreen layer caching (`Layer`), hit testing (`on_click`), and full editor workflows (`EditorController`, `SelectionManager`, `HistoryManager`).",
                    "**Native SVG (`pyfront.svg.SVG`)** mounts genuine SVG elements into the DOM, reports normalized SVG-coordinate pointers (`ev.svg_x`, `ev.svg_y`), and supports round-trip XML import/export (`parse_svg()`, `serialize_svg()`).",
                ],
                "bullets": [
                    ("Important Text color kwarg difference!", "`pyfront.graphics.Text` accepts **`color=`**, `font_size=`, and `font_weight=` (`fill=` raises `TypeError`!), whereas `pyfront.svg.Text` and shapes use **`fill=`**."),
                    ("Responsive SVG inside flex parents", "When placing `SVG(..., responsive=True)` inside a flex `Column` or `Row`, pass `style={'width': '100%', 'height': 'auto', 'display': 'block'}` so `.pf-svg-wrap` (`inline-block`) never collapses cleanly to `0x0`."),
                    ("Zero-round-trip 60 FPS tweens", "Animate properties cleanly on the main thread via `pf.animate(node, duration=0.5, ty=-12, alternate=True, repeat=2).play()`. Automatic `prefers-reduced-motion` support is built in."),
                ],
            },
            {
                "id": "three-engine",
                "heading": "Lazy 3D Scene Graph, GLTF Models & GPU Instancing",
                "paragraphs": [
                    "Pre-provision optional Three.js `0.187.0` once cleanly (`pyfront setup --with-three` or `[runtime].three = true`), or rely on `[runtime].three = 'auto'` AST detection.",
                    "Build PBR scenes (`StandardMaterial`), `OrbitControls`, `TransformControls`, raycasting (`raycast_scene`), `.glb` loaders (`Model3D`), procedural `make_minimal_glb()`, and single-draw-call `InstancedMesh` arrays completely in Python:",
                ],
                "code": {
                    "lang": "python",
                    "filename": "three_gltf_instancing.py",
                    "highlight": (4, 13),
                    "code": (
                        "from pyfront import graphics3d as g3d\n\n"
                        "cube = g3d.Mesh(g3d.BoxGeometry(1.1, 1.1, 1.1), g3d.StandardMaterial(color='#E8E8E8'))\n"
                        "glb_bytes = g3d.make_minimal_glb(base_color_rgba=(0.9, 0.9, 0.9, 1.0))\n"
                        "model = g3d.Model3D.from_bytes(glb_bytes, position=(1.2, 0.7, 0.0))\n\n"
                        "# Render 100 cubes in a SINGLE GPU draw call:\n"
                        "grid = g3d.InstancedMesh(g3d.BoxGeometry(0.2, 0.1, 0.2), g3d.StandardMaterial(color='#FFFFFF'), count=100)\n"
                        "clip = g3d.AnimationClip3D('Spin', [g3d.KeyframeTrack3D(cube, 'rotation', [(0, (0, 0, 0)), (2, (0, 6.28, 0))])])\n"
                        "anim = g3d.Animation3D(clip, loop='repeat', auto_play=True)\n\n"
                        "scene = g3d.Scene(g3d.AmbientLight(), g3d.DirectionalLight(position=(4, 7, 5)), cube, model, grid)\n"
                        "view = g3d.View3D(scene, orbit=True, style={'width': '100%', 'height': '360px'})"
                    ),
                },
                "callout": {
                    "label": "HARDWARE ANGLE & MEDIA STYLE RULES",
                    "text": "1) Under Windows Chromium/Chrome ANGLE drivers, WebGL clamps `LineBasicMaterial.linewidth` to `1.0 px` per WebGL2 specification. 2) Never pass a reactive lambda `style=lambda: {...}` to `SVG`, `Canvas`, or `View3D`—use static `style={...}` dictionaries.",
                },
            },
        ],
        "rows": [
            {"api": "pyfront.graphics.Canvas / Layer / EditorController", "role": "HiDPI 2D Canvas scene graph, spatial index, selection & undo/redo"},
            {"api": "pyfront.graphics.Text(..., color=...)", "role": "Canvas text node (uses `color=`, NOT `fill=`)"},
            {"api": "pyfront.svg.SVG / Circle / Path / serialize_svg", "role": "Retained SVG DOM elements (`ev.svg_x`/`ev.svg_y`) & XML serialization"},
            {"api": "pf.animate(target, duration=..., **props)", "role": "Main-thread rAF tween respecting `prefers-reduced-motion`"},
            {"api": "pyfront.graphics3d.View3D / Scene / OrbitControls", "role": "Self-hosted Three.js 0.187.0 interactive 3D viewport"},
            {"api": "Model3D / InstancedMesh / Animation3D", "role": "GLTF/GLB assets, GPU instancing, and keyframe clips"},
        ],
        "lang": "python",
        "filename": "canvas_and_svg_demo.py",
        "highlight": (4, 14),
        "code": (
            "import pyfront as pf\n"
            "from pyfront import graphics as gfx, svg as pf_svg\n\n"
            "clicks = pf.state(0)\n"
            "canvas = gfx.Canvas(width=420, height=200, background='#080808', style={'max-width': '100%'})\n"
            "canvas.add(\n"
            "    gfx.Rect(24, 32, 140, 90, fill='#FFFFFF'),\n"
            "    gfx.Circle(250, 100, 42, fill='#BDBDBD', on_click=lambda _e: clicks.set(clicks.peek() + 1)),\n"
            "    gfx.Text(lambda: f'Clicks: {clicks.value}', 24, 168, color='#E8E8E8', font_size=13),\n"
            ")\n"
            "vec = pf_svg.SVG(\n"
            "    pf_svg.Circle(60, 60, 24, fill='#FFFFFF'),\n"
            "    view_box='0 0 120 120',\n"
            "    responsive=True,\n"
            "    style={'width': '120px', 'height': 'auto', 'display': 'block'},\n"
            ")"
        ),
        "walkthrough": [
            ("Line 5 · Responsive static style", "`Canvas` uses a static `style={'max-width': '100%'}` dictionary so mobile screens never overflow horizontally."),
            ("Line 8 · Retained Canvas hit testing", "Clicking the circle routes back to Python (`on_click`) via Canvas spatial indexing without DOM event overhead."),
            ("Line 9 · Reactive Canvas text", "`gfx.Text` uses **`color='#E8E8E8'`** and binds a live lambda so clicking the circle repaints the Canvas text cleanly."),
            ("Lines 11–16 · Crisp Native SVG", "`pf_svg.SVG` uses explicit `display: block` and `view_box` so vector nodes scale cleanly inside flex containers."),
        ],
        "checklist": [
            "Pass static `style={...}` dictionaries (never callables) to `Canvas`, `SVG`, and `View3D`.",
            "Include `'width': '100%', 'height': 'auto', 'display': 'block'` on responsive `SVG` elements inside flex layouts.",
            "Provide an accessible **Pause / Play** button (`anim.pause()` / `anim.play()`) alongside continuous 3D motion, and guard scenes with `observe_intersection` when offscreen.",
            "Include `--all` or `--with-three` when caching `0.187.0` for offline 3D apps.",
        ],
        "pitfalls": [
            {
                "mistake": "Passing `style=lambda: {...}` to `SVG`, `Canvas`, or `View3D`, or passing `fill=` to `pyfront.graphics.Text`.",
                "fix": "Media primitives require static style dicts in `0.1.0a1`, and `pyfront.graphics.Text` expects `color=` (only `pyfront.svg.Text` accepts `fill=`).",
            },
            {
                "mistake": "Rendering `pf_svg.SVG(..., responsive=True)` inside a `pf.Column` and seeing a `0x0` invisible box.",
                "fix": "`.pf-svg-wrap` uses `inline-block` by default. Add `style={'width': '100%', 'height': 'auto', 'display': 'block'}` so flex parents size it cleanly.",
            },
            {
                "mistake": "Expecting WebGL lines thicker than `1 px` on Windows Chrome/Edge.",
                "fix": "Chromium's ANGLE WebGL backend clamps `LineBasicMaterial.linewidth` to `1.0 px` per the WebGL2 spec.",
            },
            {
                "mistake": "Forgetting to fetch Three.js on an offline host (`[runtime].three = 'auto'`).",
                "fix": "Run `pyfront setup --all --project --yes` before disconnecting from the network.",
            },
        ],
        "note": "Remember: importing `pyfront.graphics3d` only activates Three.js `0.187.0` on routes that mount `View3D`—lightweight routes pay zero WebGL memory overhead.",
        "related": [("runtime", "Runtime Architecture"), ("browser-apis", "Browser APIs, Files & Observers"), ("deployment", "Deployment, SEO & Browser Matrix")],
    },
]
