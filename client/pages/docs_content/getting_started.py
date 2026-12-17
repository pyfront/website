"""Detailed Getting Started guides distilled from D:\\PYFRONT\\docs."""

from __future__ import annotations

GETTING_STARTED_SECTIONS: list[dict[str, object]] = [
    {
        "slug": "installation",
        "group": "Getting Started",
        "title": "Installation",
        "read_time": "INSTALL · BEGINNER",
        "summary": "Install the experimental PyPI alpha, create a virtual environment, and run a minimal interactive Python application.",
        "mental_model": (
            "The package published on PyPI is named **`pyfront-web`**. Python code imports it as **`pyfront`**, and its command-line tool is **`pyfront`**. "
            "Build modern interactive web applications using Python, including frontend logic that runs in the browser."
        ),
        "who_its_for": {
            "beginner": "Install PyFront with pip and run a small interactive page from a Python file.",
            "experienced": "Use the published `pyfront-web` distribution, the `pyfront` import, and the `pyfront dev` command.",
            "prereqs": "Python `>=3.11` (the published package requirement) and a browser that supports WebAssembly and Web Workers.",
        },
        "body": "Install the public alpha from PyPI with `pip install pyfront-web`. The code below uses the API exposed by the published alpha.",
        "subsections": [
            {
                "id": "install-and-run",
                "heading": "Create an environment, install, and run",
                "paragraphs": [
                    "Create a virtual environment in your project directory. In Windows PowerShell, activate it with `.venv\\Scripts\\Activate.ps1`; on macOS or Linux, use `source .venv/bin/activate`. With the environment active, install and run PyFront with the commands below.",
                ],
                "steps": [
                    ("Create a virtual environment", "Run `python -m venv .venv` from your project directory."),
                    ("Activate it", "Windows PowerShell: `.venv\\Scripts\\Activate.ps1`. macOS or Linux: `source .venv/bin/activate`."),
                    ("Install PyFront", "Run `python -m pip install pyfront-web` while the virtual environment is active."),
                    ("Create `app.py`", "Use the minimal interactive example below. It creates a page with a counter."),
                    ("Run the application", "Run `pyfront dev app:app`, then open `http://127.0.0.1:8000` in your browser."),
                ],
                "code": {
                    "lang": "bash",
                    "filename": "after-activating-venv",
                    "code": (
                        "python -m pip install pyfront-web\n"
                        "pyfront dev app:app"
                    ),
                },
            },
            {
                "id": "alpha-status",
                "heading": "Experimental alpha",
                "paragraphs": [
                    "This is PyFront's first public alpha. It is experimental and is not presented as production-ready software.",
                    "Public APIs and behavior may change. Feedback and bug reports are welcome through the Community page and the GitHub issue tracker.",
                ],
            },
        ],
        "rows": [
            {"api": "pip install pyfront-web", "role": "Install the public alpha distribution from PyPI"},
            {"api": "import pyfront as pf", "role": "Import the installed framework in Python code"},
            {"api": "pyfront dev app:app", "role": "Run the application defined by `app.py`"},
        ],
        "lang": "python",
        "filename": "app.py",
        "code": (
            "import pyfront as pf\n\n"
            "app = pf.App(title='Hello PyFront')\n\n"
            "@app.page('/')\n"
            "def home():\n"
            "    count = pf.state(0)\n"
            "    return pf.Page(\n"
            "        pf.Column(\n"
            "            pf.Heading('Hello, browser!'),\n"
            "            pf.Text(lambda: f'Clicks: {count.value}'),\n"
            "            pf.Button('Increment', on_click=lambda: count.set(count.value + 1)),\n"
            "        )\n"
            "    )"
        ),
        "checklist": [
            "Create and activate a virtual environment before installing the package.",
            "Install `pyfront-web`, then import it as `pyfront` in your application.",
            "Run the app with `pyfront dev app:app` and open the local address it serves.",
        ],
        "pitfalls": [
            {
                "mistake": "Running `pip install pyfront` or writing `import pyfront_web` in code.",
                "fix": "Install the PyPI distribution as `pyfront-web`; import the framework with `import pyfront as pf`.",
            },
        ],
        "note": "PyFront `0.1.0a1` is an experimental alpha. APIs and behavior may change; do not treat this release as production-ready.",
        "related": [("quickstart", "Application Structure"), ("cli", "CLI Reference"), ("runtime", "Runtime Architecture")],
    },
    {
        "slug": "release-notes",
        "group": "Getting Started",
        "title": "First Public Alpha",
        "read_time": "RELEASE NOTES",
        "summary": "PyFront's first public alpha is available to install from PyPI.",
        "mental_model": (
            "PyFront is an experimental framework for building modern interactive web applications using Python, "
            "including frontend logic that runs in the browser."
        ),
        "who_its_for": {
            "beginner": "Try PyFront by installing its public alpha and following the installation guide.",
            "experienced": "Review the package metadata and report issues or unexpected behavior.",
            "prereqs": "Python `>=3.11`; the PyPI distribution is `pyfront-web`.",
        },
        "body": "PyFront `0.1.0a1` is the project's first public alpha release on PyPI. Install the package with `pip install pyfront-web`.",
        "subsections": [
            {
                "id": "install-from-pypi",
                "heading": "Install from PyPI",
                "paragraphs": [
                    "The published distribution is named `pyfront-web`. It requires Python `>=3.11` and is marked as Alpha in its PyPI classifiers.",
                ],
                "code": {
                    "lang": "bash",
                    "filename": "terminal",
                    "code": "pip install pyfront-web",
                },
            },
            {
                "id": "experimental-status",
                "heading": "Experimental status",
                "paragraphs": [
                    "This alpha is experimental and is not described as production-ready. APIs and behavior may change as PyFront develops.",
                ],
            },
            {
                "id": "feedback",
                "heading": "Feedback is welcome",
                "paragraphs": [
                    "Community feedback and bug reports help shape the project. Visit the Community page for the repository and issue tracker.",
                ],
            },
        ],
        "rows": [
            {"api": "pyfront-web", "role": "Package published on PyPI"},
            {"api": "0.1.0a1", "role": "Published alpha version"},
            {"api": "Python >=3.11", "role": "Requires-Python metadata"},
        ],
        "checklist": [],
        "pitfalls": [],
        "note": "This is an experimental alpha release. APIs and behavior may change.",
        "related": [("installation", "Installation guide"), ("quickstart", "Application Structure")],
    },
    {
        "slug": "quickstart",
        "group": "Getting Started",
        "title": "Application Structure",
        "read_time": "~6 MIN READ · PROJECT LAYOUT",
        "summary": "Choose cleanly between single-file @app.page apps and multi-file client/ modular bundles, configure pyfront.toml, and understand the AST boundary.",
        "mental_model": (
            "Why doesn't PyFront let browser files freely import server modules? Because everything shipped to the browser can be inspected by any visitor! "
            "**PyFront protects you automatically with a compile-time AST boundary validator (`boundary.py`)**. It lets you write both frontend and backend in Python while guaranteeing that server credentials, DB engines, and `@app.server` function bodies never ship to the browser."
        ),
        "who_its_for": {
            "beginner": "See exact folder layouts for small single-file scripts vs multi-page websites, and learn what every key in `pyfront.toml` controls.",
            "experienced": "Understand recursive `client_file` bundling, why `client/__init__.py` breaks sibling package resolution, and how `/assets/...` serves binary files.",
            "prereqs": "Basic familiarity with Python modules/imports and an initialized PyFront app.",
        },
        "body": (
            "Start quickly with **Option A (single-file `app.py`)** for prototypes or internal calculators, and grow seamlessly into **Option B (modular `client/` tree)** "
            "once your site adds multiple pages, shared UI components, and theme tokens—like this official website itself. "
            "The website's Python route and component modules run in a self-hosted Pyodide Web Worker; its host-side CPython `pf.App` and Starlette/Uvicorn app serve initial server-rendered HTML, runtime assets, and RPC handlers. "
            "It demonstrates the framework's public alpha and is not a production-readiness claim."
        ),
        "subsections": [
            {
                "id": "two-layouts",
                "heading": "Single-File (`app.py`) vs Modular (`client/` Tree)",
                "paragraphs": [
                    "Both structures compile cleanly into the same secure runtime model—pick the level of organization your project size calls for:",
                ],
                "table": {
                    "columns": [
                        ("aspect", "Choice"),
                        ("single", "Option A · Single-File (`app.py`)"),
                        ("modular", "Option B · Modular (`client_file`)"),
                    ],
                    "rows": [
                        {
                            "aspect": "Best for",
                            "single": "1–2 route tools, quick utilities, tutorials",
                            "modular": "Multi-page websites, dashboards, reusable component libraries",
                        },
                        {
                            "aspect": "How pages declare",
                            "single": "@app.page('/') + @pf.client helpers in app.py",
                            "modular": "client/main.py registers Router routes importing client/pages/*",
                        },
                        {
                            "aspect": "Backend code",
                            "single": "@app.server functions inside app.py",
                            "modular": "@app.server / @app.upload in app.py (strictly unbundled)",
                        },
                        {
                            "aspect": "Bundling check",
                            "single": "AST extracts @app.page / @pf.client & strips server imports",
                            "modular": "PyFront traces local client imports recursively (`pyfront check`)",
                        },
                    ],
                },
                "diagram": {
                    "id": "project-tree",
                    "title": "MODULAR PROJECT TREE (RECOMMENDED FOR MULTI-PAGE APPS)",
                    "content": (
                        "  my-site/\n"
                        "  +-- app.py                 # Host CPython ASGI app, @app.server, @app.upload\n"
                        "  +-- pyfront.toml           # client_entry, runtime version, three = true\n"
                        "  +-- pyfront.lock.json      # Deterministic resolved client dependencies\n"
                        "  +-- assets/                # Served read-only at /assets/{path} (.png, .glb)\n"
                        "  +-- client/                # NO client/__init__.py (user_client root!)\n"
                        "       +-- main.py           # Entrypoint function (`home()` -> Router)\n"
                        "       +-- theme/tokens.py   # Shared palette, spacing, typography helpers\n"
                        "       +-- components/       # Reusable UI shells, headers, tables\n"
                        "       +-- pages/            # One module per page route"
                    ),
                },
            },
            {
                "id": "boundary-rules",
                "heading": "What the AST Boundary Blocks Automatically",
                "paragraphs": [
                    "Before bundling or serving anything, `pyfront check app:app` inspects every Python AST inside your client entrypoint. Whenever disallowed patterns appear, PyFront raises a clear `ExecutionBoundaryError` with file and line number:",
                ],
                "bullets": [
                    ("Forbidden OS / server modules", "Importing server libraries (`sqlite3`, `psycopg2`, `subprocess`, `multiprocessing`, `ctypes`) or reading host secrets (`os.getenv`, `os.environ`) in client code is blocked statically."),
                    ("Forbidden top-level leaks", "Module-level references to `@app.server` function bodies stay strictly in `app.py`; client code interacts only via `await pf.rpc('fn_name', ...)` strings."),
                    ("Clean relative sibling imports", "Inside `client/main.py`, import sibling folders directly (`from pages.home import home_page`, `from components.shell import AppShell`) and **omit `client/__init__.py`** so PyFront treats `client/` as the `user_client` import root."),
                ],
                "callout": {
                    "label": "COMMON GOTCHA · DO NOT CREATE client/__init__.py",
                    "text": "When PyFront bundles `client_file='client/main.py'`, it mounts `client/` as `user_client` (`sys.path` root). Adding `client/__init__.py` can confuse sibling import resolution (`from pages...`) inside Worker MEMFS.",
                },
            },
            {
                "id": "project-manifest",
                "heading": "Configuring `pyfront.toml` & Static `/assets/`",
                "paragraphs": [
                    "Your project root `pyfront.toml` pins the exact Pyodide version, enables warm IndexedDB snapshots, declares `[client].dependencies`, and optionally activates Three.js `0.187.0`.",
                    "Static files placed in `assets/` (images, icons, `.glb`/`.gltf` 3D scenes, `.hdr` environments) automatically serve under `/assets/{path}` (`App(..., assets_dir=...)`) with `default-src 'self'` CSP compliance.",
                ],
                "code": {
                    "lang": "toml",
                    "filename": "pyfront.toml",
                    "highlight": (1, 10),
                    "code": (
                        '[app]\n'
                        'name = "my-pyfront-site"\n'
                        'title = "My PyFront Site"\n'
                        'client_entry = "client/main.py"\n\n'
                        '[runtime]\n'
                        'python = "3.14"\n'
                        'engine = "pyodide"\n'
                        'version = "314.0.8"\n'
                        'snapshot_cache = true\n'
                        'three = "auto"  # or true / false'
                    ),
                },
            },
        ],
        "rows": [
            {"api": "@app.page('/') / @pf.client", "role": "Marks browser-executed routes & shared helpers in single-file apps"},
            {"api": "App(..., client_file='client/main.py')", "role": "Loads and recursively traces a modular multi-file client bundle"},
            {"api": "App(..., client_entry_fn='home')", "role": "Selects which exported function inside `client_file` mounts `#pf-root`"},
            {"api": "App(..., assets_dir=Path('assets'))", "role": "Exposes static media (`.png`, `.svg`, `.glb`, `.json`) under `/assets/...`"},
            {"api": "@app.server / @app.upload", "role": "Host CPython endpoints never bundled into browser Worker MEMFS"},
            {"api": "pyfront check app:app", "role": "Verifies all reachable client modules statically and prints bundled count"},
        ],
        "lang": "python",
        "filename": "app.py",
        "highlight": (4, 14),
        "code": (
            "# app.py — Host CPython entrypoint\n"
            "from pathlib import Path\n"
            "import pyfront as pf\n\n"
            "ROOT = Path(__file__).parent\n"
            "app = pf.App(\n"
            "    title='Modular App',\n"
            "    client_file=ROOT / 'client' / 'main.py',\n"
            "    client_entry_fn='home',\n"
            "    assets_dir=ROOT / 'assets',\n"
            ")\n\n"
            "@app.server('health')\n"
            "async def health() -> dict[str, str]:\n"
            "    return {'status': 'ok'}"
        ),
        "walkthrough": [
            ("Lines 6–11 · Separate server & client cleanly", "`app.py` configures the server and points `client_file` at `client/main.py`. Only `client/` files are packaged into browser MEMFS."),
            ("Line 9 · Explicit mount function", "`client_entry_fn='home'` tells Pyodide which Python function inside `client/main.py` returns the root `pf.Router` or `pf.Page`."),
            ("Lines 13–15 · Private host API", "`health()` stays exclusively on CPython; visitors invoke it by name via `await pf.rpc('health')`."),
        ],
        "secondary_code": {
            "lang": "python",
            "filename": "client/main.py",
            "code": (
                "import pyfront as pf\n"
                "from pages.home import home_page\n"
                "from pages.about import about_page\n\n"
                "def home() -> pf.Router:\n"
                "    router = pf.Router()\n"
                "    router.add_route('/', home_page)\n"
                "    router.add_route('/about', about_page)\n"
                "    return router"
            ),
        },
        "checklist": [
            "Keep `client/__init__.py` omitted so sibling imports (`from pages.home import ...`) resolve identically in local checks and Worker MEMFS.",
            "Keep `app.py` minimal: Starlette ASGI app, `@app.server` RPCs, `@app.upload` handlers, and environment config.",
            "Run `pyfront check app:app` in CI after splitting files to confirm every new module is traced into the client bundle.",
        ],
        "pitfalls": [
            {
                "mistake": "Creating an empty `client/__init__.py` inside a `client_file` workspace.",
                "fix": "Omit `client/__init__.py` so `pyfront check` treats `client/` as `user_client` root and bundles relative `from pages...` and `from components...` imports cleanly.",
            },
            {
                "mistake": "Calling `os.getenv(...)` or `pathlib.Path('/etc/...')` inside a `client/` component.",
                "fix": "AST boundary checks fail fast with `ExecutionBoundaryError`. Fetch server config via `@app.server` and pass safe JSON dictionaries to the UI.",
            },
            {
                "mistake": "Importing a shared helper from outside `client/` expecting PyFront to auto-bundle arbitrary parent directories.",
                "fix": "Keep shared pure-Python UI/data helpers under `client/` so the client tracer packages them cleanly into Worker MEMFS.",
            },
        ],
        "note": "`pyfront check app:app` reports exact reachable file count (`App OK: app:app (entry=user_client, 22 client file(s))`) so you know at a glance that every new module is included.",
        "related": [("installation", "Installation & Quickstart"), ("routing", "Routing & Navigation"), ("server-rpc", "ASGI Backend, RPC & Streaming")],
    },
    {
        "slug": "runtime",
        "group": "Getting Started",
        "title": "Runtime Architecture",
        "read_time": "~8 MIN READ · DEEP DIVE",
        "summary": "Inspect how Pyodide 314.0.8 runs off the main thread, batches VNode patches via requestAnimationFrame, caches PF_SNAP_V1 snapshots, and guarantees zero PyProxy leaks.",
        "mental_model": (
            "Why doesn't heavy Python computation freeze scrolling, animations, or typing in PyFront? "
            "**Because your UI Python never executes on the browser's main thread.** It boots inside a dedicated **Web Worker (`worker.js`)**. "
            "Whenever state changes, Python sends compact JSON VNode diff patches across `postMessage` to a tiny `5.32 kB` main-thread bridge (`main.js`), "
            "which applies DOM mutations safely via `textContent` in one synchronized `requestAnimationFrame` pass."
        ),
        "who_its_for": {
            "beginner": "See why a Python runtime in the browser still keeps scrolling silky smooth, and understand what happens during the initial loading spinner.",
            "experienced": "Examine exact bridge payload footprints (`main.js` 5.32 kB gz, `worker.js` 1.38 kB gz), `Zero PyProxy Leak` event delegation, XSS protections, and `PF_SNAP_V1` lifecycle.",
            "prereqs": "Basic familiarity with DOM threads, Web Workers, or browser DevTools.",
        },
        "body": (
            "Every layer of PyFront obeys a clean separation of powers: **Worker Python** owns application state, reactivity graphs, and VNode trees; "
            "**Main-thread JS (`bridge/main.js`)** owns live DOM nodes, rAF scheduling, 2D Canvas/Three.js rendering hooks, and a single central delegated event listener."
        ),
        "subsections": [
            {
                "id": "boot-sequence",
                "heading": "Boot-to-Interactive Lifecycle & Measured Timings",
                "paragraphs": [
                    "Instead of staring at a blank white screen while WebAssembly downloads, PyFront streams an immediate minimal HTML5 shell (`45.07 ms` measured first paint) displaying `#pf-shell-loader` while transitioning deterministically through four states:",
                ],
                "diagram": {
                    "id": "boot-sequence",
                    "title": "COLD BOOT VS WARM SNAPSHOT & STEADY-STATE INTERACTION",
                    "content": (
                        "  GET /  --(45 ms)-->  HTML Shell (#pf-root + #pf-shell-loader)\n"
                        "                           |\n"
                        "    state: not_initialized -> downloading -> initializing -> ready\n"
                        "                           |\n"
                        "    +----------------------+----------------------+\n"
                        "    | Cold visit (~4.9-5.8s)                      | Warm visit (PF_SNAP_V1)\n"
                        "    | Init Pyodide 314.0.8 & save snapshot        | Restore heap from IndexedDB\n"
                        "    +----------------------+----------------------+ \n"
                        "                           |\n"
                        "                           v   Worker emits initial `mount` JSON patches\n"
                        "  [Steady State Clicks]   #pf-root captures event -> Worker (~16.6 ms rAF)\n"
                        "                          0 HTTP requests; 0 PyProxy JS closures!"
                    ),
                },
                "steps": [
                    ("GET / HTML shell (`_render_pyodide_shell`)", "Serves `#pf-root` + `#pf-shell-loader` immediately so visitors receive visual feedback before WASM boots."),
                    ("Snapshot check (`PF_SNAP_V1`)", "Worker inspects IndexedDB keyed by runtime version + client bundle hash. On hit, skips full cold stdlib init; on miss or `QuotaExceededError`, falls back cleanly."),
                    ("Mount & reactive patching", "Worker calls `client_entry_fn` (`home()`), builds initial VNodes, and emits JSON patches over `postMessage` applied on the next `requestAnimationFrame`."),
                ],
            },
            {
                "id": "execution-layers",
                "heading": "Bridge Footprint & Security Guarantees",
                "paragraphs": [
                    "Measured compressed sizes confirm the JS bridge stays minimal so your application stays small and auditable:",
                ],
                "table": {
                    "columns": [
                        ("component", "Runtime Layer"),
                        ("size", "Measured Size / Cost"),
                        ("responsibility", "Exact Ownership & Safety Rule"),
                    ],
                    "rows": [
                        {
                            "component": "bridge/main.js",
                            "size": "5.32 kB gzip",
                            "responsibility": "Applies batched DOM patches (`mount`, `set_text`, `set_prop`, `replace_node`, `insert_child`, `remove_child`)",
                        },
                        {
                            "component": "bridge/worker.js",
                            "size": "1.38 kB gzip",
                            "responsibility": "Boots Pyodide 314.0.8, mounts client Python files into MEMFS, & manages `PF_SNAP_V1`",
                        },
                        {
                            "component": "bridge/styles.css",
                            "size": "1.88 kB gzip",
                            "responsibility": "Provides `:focus-visible`, `@media (prefers-reduced-motion: reduce)`, & base grid helpers",
                        },
                        {
                            "component": "Pyodide 314.0.8",
                            "size": "CPython 3.14.2 WASM",
                            "responsibility": "Self-hosted via `/_pyfront/pyodide/...` (`Cache-Control: immutable`, 1-year TTL)",
                        },
                    ],
                },
                "bullets": [
                    ("Zero PyProxy Leaks", "Many Python-in-WASM experiments attach Python closures directly to `element.addEventListener`, creating JS/WASM reference cycles (`PyProxy` leaks) whenever elements unmount. PyFront binds **zero per-element Python closures**: a single delegated listener on `#pf-root` translates clicks/inputs into pure JSON `{handler_id, name, target_id, value}` messages."),
                    ("Strict XSS & Injection Hygiene", "`set_text` patches exclusively assign `node.textContent` (never `innerHTML`), `CustomElement` blocks dangerous tags like `<script>`, `<style>`, `<iframe>`, `<a>`, `<button>`, and external HTML URLs are disallowed from `pf.Link` attributes."),
                ],
                "callout": {
                    "label": "COMPOSITE BUTTON RULE",
                    "text": "Because central delegation uses `ev.target.closest('[data-pf-id]')`, placing child layout nodes (`pf.Row`/`pf.Text`) inside a `pf.Button` makes inner nodes match first—unless the inner wrapper carries `'pointer-events': 'none'`.",
                },
            },
        ],
        "rows": [
            {"api": "bridge/main.js (5.32 kB gz)", "role": "rAF DOM patcher + central `#pf-root` event delegator"},
            {"api": "bridge/worker.js (1.38 kB gz)", "role": "Pyodide 314.0.8 Web Worker lifecycle, MEMFS mount, IndexedDB snapshot loader"},
            {"api": "Pyodide 314.0.8 (CPython 3.14.2)", "role": "Self-hosted WebAssembly Python runtime with SHA-256 verification"},
            {"api": "boundary.validate_client_source()", "role": "Compile-time AST gate rejecting server imports and host secrets"},
            {"api": "pf.runtime_diagnostics()", "role": "Returns Worker implementation, Python/Pyodide version, and snapshot hit boolean"},
        ],
        "lang": "python",
        "filename": "runtime_diagnostics.py",
        "highlight": (1, 9),
        "code": (
            "import pyfront as pf\n\n"
            "@app.page('/diagnostics')\n"
            "def diagnostics_page() -> pf.VNode:\n"
            "    diag = pf.runtime_diagnostics()\n"
            "    return pf.Page(\n"
            "        pf.Column(\n"
            "            pf.Heading('Worker Runtime Info', level=2),\n"
            "            pf.Text(f\"Python: {diag['implementation']} {diag['python_version']}\"),\n"
            "            pf.Text(f\"Pyodide: {diag['pyodide_version']}\"),\n"
            "            pf.Text(f\"Warm Snapshot Restored: {diag['snapshot_hit']}\"),\n"
            "        )\n"
            "    )"
        ),
        "walkthrough": [
            ("Line 5 · Live Worker introspection", "`pf.runtime_diagnostics()` runs directly inside Pyodide `314.0.8` without hitting the ASGI backend."),
            ("Line 9 · CPython 3.14.2 reporting", "`diag['implementation']` and `diag['python_version']` confirm the exact WebAssembly Python version (`CPython 3.14.2`)."),
            ("Line 11 · IndexedDB cache telemetry", "`diag['snapshot_hit']` lets you verify whether the tab cold-booted or restored cleanly from `PF_SNAP_V1`."),
        ],
        "checklist": [
            "Never call `js.window` or `js.document` directly in UI modules—Worker threads lack DOM globals; use `pf.browser.*` instead.",
            "Set `'pointer-events': 'none'` on inner `pf.Row`/`pf.Column` wrappers placed inside custom `pf.Button(...)` elements.",
            "Serve WebAssembly files exclusively via PyFront's built-in `/_pyfront/pyodide/...` routes so `.wasm` MIME types (`application/wasm`) stay valid.",
        ],
        "pitfalls": [
            {
                "mistake": "Importing `js.window` or `js.document` in component code and hitting `ReferenceError`.",
                "fix": "Components execute inside `worker.js` where `window` does not exist. Always use `pf.browser.document`, `pf.browser.location`, `pf.browser.clipboard`, and `pf.browser.storage`.",
            },
            {
                "mistake": "Confusing `16.6 ms` local reactivity latency with full-stack network RPC latency.",
                "fix": "Pure client clicks run `0` HTTP requests and patch in one rAF tick (~`16.6 ms`); only `await pf.rpc(...)` calls cross `/_pyfront/rpc` to CPython.",
            },
            {
                "mistake": "Using `pf.CustomElement('script', ...)` or raw HTML `innerHTML` tricks.",
                "fix": "PyFront intentionally rejects `<script>`, `<style>`, `<a>`, `<button>`, and `innerHTML` across the renderer to maintain strict XSS safety.",
            },
        ],
        "note": "Measure your own app's exact shell paint, cold vs warm TTI, DOM patch count, and WebAssembly heap MB cleanly anytime with `pyfront profile app:app --json`.",
        "related": [("offline", "Offline & Self-Hosted Apps"), ("debugging", "Debugging & Profiling"), ("components", "UI Components & VNodes")],
    },
    {
        "slug": "cli",
        "group": "Getting Started",
        "title": "CLI Reference",
        "read_time": "~6 MIN READ · COMMAND REFERENCE",
        "summary": "Complete reference for every verified pyfront CLI command—scaffolding, runtime provisioning, lockfiles, AST checks, read-only doctor audits, profiling, and dev/prod serving.",
        "mental_model": (
            "Treat the `pyfront` CLI like Rust's `cargo` or Python's `uv`: one clean entry point handles scaffolding (`create`), dependency locking (`deps`), "
            "runtime caching (`setup` / `runtime`), static safety (`check`), read-only diagnostics (`doctor`), and startup telemetry (`profile`). "
            "Every verification command supports `--json` for CI dashboards."
        ),
        "who_its_for": {
            "beginner": "See exactly when to run `pyfront create`, `pyfront dev`, and `uvicorn`, without memorizing obscure flags.",
            "experienced": "Automate CI/air-gapped Docker builds cleanly with `--json`, `--locked`/`--frozen`, `--project`, `--wheelhouse`, and `pyfront profile`.",
            "prereqs": "Active virtualenv with `pyfront-web==0.1.0a1` installed.",
        },
        "body": (
            "Two important notes before scripting CI pipelines: first, `pyfront-web==0.1.0a1` does **not** ship a static `pyfront build` command—production apps deploy via Uvicorn ASGI (`uvicorn app:app`). "
            "Second, on Windows PowerShell 5.1, chain shell commands with `;` and check `$LASTEXITCODE` rather than `&&`."
        ),
        "subsections": [
            {
                "id": "command-families",
                "heading": "Command Families & Side-Effect Guarantees",
                "paragraphs": [
                    "Notice which commands modify project/cache files vs which commands operate strictly **read-only** so you never surprise CI environments:",
                ],
                "table": {
                    "columns": [
                        ("cmd", "Command"),
                        ("mutates", "Modifies Disk?"),
                        ("purpose", "What It Does & Key Flags"),
                    ],
                    "rows": [
                        {
                            "cmd": "pyfront create <dir> --template <t>",
                            "mutates": "Creates project dir",
                            "purpose": "Templates: `minimal`, `multipage`, `dashboard`, `ai`, `advanced`",
                        },
                        {
                            "cmd": "pyfront setup [--all --with-three --project --force --yes]",
                            "mutates": "Downloads / verifies caches",
                            "purpose": "Provisions Pyodide 314.0.8, optional Three.js 0.187.0, & client wheels",
                        },
                        {
                            "cmd": "pyfront runtime fetch / verify [--three] [--project]",
                            "mutates": "fetch=Yes / verify=Read-only",
                            "purpose": "Lower-level management & SHA-256 verification of core runtime archives",
                        },
                        {
                            "cmd": "pyfront deps lock / fetch [--wheelhouse DIR]",
                            "mutates": "Updates lockfile / wheel cache",
                            "purpose": "Generates `pyfront.lock.json` explicitly or resolves local wheelhouses",
                        },
                        {
                            "cmd": "pyfront check app:app",
                            "mutates": "Read-only",
                            "purpose": "AST-verifies client/server isolation across every reachable client import",
                        },
                        {
                            "cmd": "pyfront doctor --target app:app [--json]",
                            "mutates": "Read-only",
                            "purpose": "7-layer health audit (Python, bridge assets, digests, lockfile, AST, app)",
                        },
                        {
                            "cmd": "pyfront profile app:app [--json]",
                            "mutates": "Read-only",
                            "purpose": "Profiles shell paint, cold vs warm TTI, WASM heap, & DOM patches",
                        },
                        {
                            "cmd": "pyfront dev app:app [--offline] [--locked|--frozen]",
                            "mutates": "Unless --offline / --no-auto-setup",
                            "purpose": "Validates boundaries, prepares runtimes, & launches local dev server",
                        },
                    ],
                },
            },
            {
                "id": "daily-vs-ci-workflow",
                "heading": "Daily Local Loop vs Locked CI Pipeline",
                "paragraphs": [
                    "Keep day-to-day coding effortless while locking down pull requests and container builds strictly:",
                ],
                "steps": [
                    ("Daily local coding", "Run `pyfront dev app:app`. If you add a pure-Python browser package to `pyfront.toml`, lock it intentionally with `pyfront deps lock`."),
                    ("Pre-commit sanity check", "Run `pyfront check app:app` to catch accidental server imports inside `client/` files before pushing."),
                    ("CI verification gate", "Run `pyfront setup --all --project --yes --locked` followed by `pyfront check app:app` and `pyfront doctor --target app:app --json`."),
                    ("Production container startup", "Skip `pyfront dev` completely and boot `uvicorn app:app.asgi_app --host 0.0.0.0 --port 8000` cleanly."),
                ],
                "callout": {
                    "label": "POWERSHELL 5.1 SCRIPTING TIP",
                    "text": "PowerShell 5.1 rejects `&&`. Chain commands safely with `;` + exit checks: `pyfront check app:app; if ($LASTEXITCODE -eq 0) { pyfront doctor --target app:app }`.",
                },
            },
        ],
        "rows": [
            {"api": "pyfront create <dir> --template <t>", "role": "Scaffold starter project (`minimal`, `multipage`, `dashboard`, `ai`, `advanced`)"},
            {"api": "pyfront setup --all --project --yes", "role": "Download + SHA-256 verify Pyodide, Three.js, & wheels into `./.pyfront/`"},
            {"api": "pyfront runtime fetch / verify [--three]", "role": "Fetch or checksum-audit pinned WebAssembly & Three.js bundles"},
            {"api": "pyfront deps lock / fetch", "role": "Lock `[client].dependencies` to `pyfront.lock.json` explicitly"},
            {"api": "pyfront check app:app", "role": "Run AST boundary validation across all imported client files"},
            {"api": "pyfront doctor --target app:app [--json]", "role": "Read-only environment, checksum, lockfile, and app readiness report"},
            {"api": "pyfront profile app:app [--json]", "role": "Startup & runtime memory benchmark tool"},
            {"api": "uvicorn app:app.asgi_app --host 0.0.0.0", "role": "Production ASGI server command"},
        ],
        "lang": "bash",
        "filename": "ci_pipeline.ps1",
        "highlight": (1, 6),
        "code": (
            "# Reproducible CI / Release Verification Script (PowerShell 5.1)\n"
            "pyfront check app:app\n"
            "if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }\n\n"
            "pyfront doctor --target app:app --json\n"
            "if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }\n\n"
            "# Production launch (no dev flags, no reload):\n"
            "uvicorn app:app.asgi_app --host 0.0.0.0 --port 8000"
        ),
        "walkthrough": [
            ("Lines 2–3 · Static AST check", "Exits non-zero immediately if any `client/` file imports host-only modules or environment secrets."),
            ("Lines 5–6 · Machine-readable readiness check", "`--json` emits structured checks (`ok`, `warnings`, `errors`) that CI steps can parse cleanly without scraping ASCII tables."),
            ("Line 9 · Clean production handoff", "Hands `app:app.asgi_app` straight to Uvicorn using pre-verified `./.pyfront/` caches."),
        ],
        "checklist": [
            "Use `pyfront check` and `pyfront doctor` in every CI workflow—they never mutate files or virtual environments.",
            "Pass `--json` on `doctor`, `setup`, and `profile` when automating release checks.",
            "Remember there is no `pyfront build` in `0.1.0a1`; deploy directly with `uvicorn app:app.asgi_app`.",
        ],
        "pitfalls": [
            {
                "mistake": "Running `pyfront build` expecting a static `dist/` HTML directory.",
                "fix": "`pyfront build` does not exist in `0.1.0a1`. Pre-fetch caches with `pyfront setup --all --project --yes` and serve `uvicorn app:app`.",
            },
            {
                "mistake": "Running `pyfront check && pyfront doctor` in Windows PowerShell 5.1.",
                "fix": "PowerShell 5.1 only supports `;` and `$LASTEXITCODE` checks (`&&` is PowerShell 7+ syntax).",
            },
            {
                "mistake": "Forgetting `--with-three` or `--all` during offline prep when `pyfront.toml` uses `[runtime].three = 'auto'`.",
                "fix": "Always include `--all` (or `--with-three`) when building offline images that include 3D scenes.",
            },
        ],
        "note": "Running Playwright in CI is optional: if Chromium tests aren't needed in a build container, ignore the `[WARN] Browser E2E tooling` line from `pyfront doctor`.",
        "related": [("offline", "Offline & Self-Hosted Apps"), ("debugging", "Debugging & Profiling"), ("deployment", "Deployment, SEO & Browser Matrix")],
    },
]
