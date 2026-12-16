"""Detailed Operations & Production guides distilled from D:\\PYFRONT\\docs."""

from __future__ import annotations

OPERATIONS_SECTIONS: list[dict[str, object]] = [
    {
        "slug": "offline",
        "group": "Operations & Production",
        "title": "Offline & Self-Hosted Apps",
        "read_time": "~8 MIN READ · AIR-GAPPED DEPLOY",
        "summary": "Keep runtimes and Python wheels local inside ./.pyfront/, enforce deterministic lockfiles (--locked vs --frozen), and understand IndexedDB warm snapshots.",
        "mental_model": (
            "If you have used React, Vue, or older Python web demos, you might expect the browser to fetch scripts from public CDNs like jsDelivr or unpkg. "
            "**PyFront never depends on third-party public CDNs at runtime.** Your own Starlette/Uvicorn server hosts every WebAssembly file, pure-Python wheel, "
            "and Three.js module directly over HTTP from local disk. Once downloaded and SHA-256 verified ahead of time, your app starts cleanly on corporate intranets, Docker containers without internet access, or air-gapped laptops."
        ),
        "who_its_for": {
            "beginner": "Learn why `./.pyfront/` exists, where Python downloads browser files, and the 3 commands to make any project work without Wi-Fi.",
            "experienced": "Audit exact `--locked` vs `--frozen` CI semantics, `--no-auto-setup` read-only gates, `PF_SNAP_V1` IndexedDB eviction, and self-hosted `/_pyfront/...` serving.",
            "prereqs": "A working project created with `pyfront create` (or existing `pyfront.toml` + `app.py`) and one initial online pass—or an internal wheelhouse.",
        },
        "body": (
            "Many developers are surprised to find that installing the `pyfront-web` wheel (`~46 kB`) does **not** embed a `200+ MB` Pyodide WebAssembly runtime inside the Python package itself. "
            "Instead, PyFront downloads runtime binaries on demand, checks every archive's cryptographic **SHA-256 / SHA-512** hash, and stores them locally. "
            "With `pyfront setup --all --project --yes`, those assets live inside your repository under `./.pyfront/` so you can run `pyfront dev app:app --offline` or deploy behind `uvicorn app:app` with zero external network calls."
        ),
        "subsections": [
            {
                "id": "self-hosted-pipeline",
                "heading": "How Self-Hosted Offline Delivery Works",
                "paragraphs": [
                    "Think of PyFront offline deployment as two distinct stages: **Prepare once** (download + hash-check into local disk) and **Serve deterministically** (serve locally + cache warm snapshots in visitor browsers).",
                    "Unlike tools that silently hit PyPI at container startup, `pyfront dev --offline` performs a pre-flight check before Uvicorn binds a port: if any required `.wasm` binary or wheel is missing or corrupt, PyFront exits immediately and prints the exact file path and recovery command.",
                ],
                "diagram": {
                    "id": "self-hosted-pipeline",
                    "title": "SELF-HOSTED ASSET & WARM SNAPSHOT FLOW",
                    "content": (
                        "  [1. Build / Prep Host]   pyfront setup --all --project --yes\n"
                        "           |\n"
                        "           v   (SHA-512 / SHA-256 verified)\n"
                        "  [2. Project Cache]       ./.pyfront/runtime/pyodide/314.0.8/\n"
                        "                           ./.pyfront/runtime/three/0.187.0/\n"
                        "                           ./.pyfront/wheels/ + pyfront.lock.json\n"
                        "           |\n"
                        "           v   Served by your Starlette / Uvicorn process\n"
                        "  [3. Local ASGI URLs]     GET /_pyfront/pyodide/314.0.8/...\n"
                        "                           GET /_pyfront/three/0.187.0/...\n"
                        "                           GET /_pyfront/bridge/main.js\n"
                        "           |\n"
                        "           v   First visit writes PF_SNAP_V1\n"
                        "  [4. Browser Tab]         IndexedDB warm snapshot (instant reload)"
                    ),
                },
                "callout": {
                    "label": "BEGINNER TIP · TWO CACHE LOCATIONS",
                    "text": "By default (without `--project`), PyFront saves Pyodide `314.0.8` in your shared user folder (`%LOCALAPPDATA%\\pyfront\\` on Windows or `~/.cache/pyfront/` on Linux/macOS) so 10 projects don't duplicate 200 MB. Pass `--project` when building Docker images or USB/air-gapped bundles that must travel together.",
                },
            },
            {
                "id": "airgap-setup",
                "heading": "Step-by-Step Offline Provisioning",
                "paragraphs": [
                    "Follow these four steps whenever you want to guarantee that a laptop, CI runner, or production server needs **zero external network calls** at launch:",
                ],
                "steps": [
                    ("Provision Pyodide, Three.js, and client wheels", "While online (or connected to your corporate mirror), run `pyfront setup --all --project --yes`. This downloads Pyodide `314.0.8`, optional Three.js `0.187.0`, and every `[client].dependencies` wheel into `./.pyfront/`, verifies every checksum, and updates `pyfront.lock.json`."),
                    ("Audit everything read-only with doctor", "Run `pyfront doctor --target app:app` to confirm every SHA-256 digest, lockfile entry, Python version, and AST client boundary reports `[OK]` without modifying any files."),
                    ("Launch in strict offline mode", "Run `pyfront dev app:app --offline` (or disconnect Wi-Fi to prove it). PyFront disables all network resolution and fails fast before Uvicorn starts if anything is absent."),
                    ("Ship to production with Uvicorn", "Copy the project folder (including `./.pyfront/`, `pyfront.toml`, and `pyfront.lock.json`) into your runtime image and serve `uvicorn app:app --host 0.0.0.0 --port 8000`."),
                ],
                "code": {
                    "lang": "bash",
                    "filename": "airgap_tree_and_check.ps1",
                    "highlight": (1, 4),
                    "code": (
                        "# Inside your project after `pyfront setup --all --project --yes`:\n"
                        "# ./.pyfront/\n"
                        "#   +-- runtime/pyodide/314.0.8/   (pyodide.asm.wasm, stdlib zip, lock)\n"
                        "#   +-- runtime/three/0.187.0/     (Three.js ESM modules when enabled)\n"
                        "#   +-- wheels/                    (verified pure-Python client wheels)\n\n"
                        "pyfront setup --all --project --yes\n"
                        "pyfront doctor --target app:app"
                    ),
                },
            },
            {
                "id": "locked-vs-frozen",
                "heading": "`--locked` vs `--frozen` vs `--no-auto-setup`",
                "paragraphs": [
                    "As projects move from your laptop to team CI and finally to locked production environments, you need stricter guarantees so a surprise dependency edit does not silently alter your shipped wheels.",
                    "`pyfront setup` and `pyfront dev` support three distinct lockfile & network guards:",
                ],
                "table": {
                    "columns": [
                        ("flag", "CLI Flag"),
                        ("behavior", "Lockfile & Manifest Rule"),
                        ("network", "Downloads?"),
                        ("when", "Best Used In"),
                    ],
                    "rows": [
                        {
                            "flag": "(default dev)",
                            "behavior": "Resolves changes in pyfront.toml and caches missing assets",
                            "network": "If missing from cache",
                            "when": "Day-to-day local feature work",
                        },
                        {
                            "flag": "--locked",
                            "behavior": "Requires pyfront.lock.json AND verifies exact match to pyfront.toml",
                            "network": "Only if verified wheel absent",
                            "when": "PR CI checks catching forgot-to-lock errors",
                        },
                        {
                            "flag": "--frozen",
                            "behavior": "Installs exact versions pinned inside pyfront.lock.json, ignoring unrelated pyfront.toml edits",
                            "network": "Only if verified wheel absent",
                            "when": "Reproducible release builds & hotfixes",
                        },
                        {
                            "flag": "--no-auto-setup",
                            "behavior": "Read-only gate: never downloads runtimes or updates lockfiles",
                            "network": "Never",
                            "when": "Staging / smoke checks online",
                        },
                        {
                            "flag": "--offline",
                            "behavior": "Strict air-gap gate: zero external sockets allowed",
                            "network": "Never (strict fail-fast)",
                            "when": "Air-gapped networks & offline Docker",
                        },
                    ],
                },
                "bullets": [
                    ("Combining flags cleanly", "Use `pyfront dev app:app --locked --offline` in CI or production dry-runs so both manifest drift AND external network calls are impossible."),
                    ("Custom archive pipelines", "If your security team imports archives over sneakernet instead of PyPI/CDNs, use the lower-level primitives `pyfront runtime fetch`, `pyfront runtime verify`, `pyfront deps lock`, and `pyfront deps fetch --wheelhouse ./mirror`."),
                ],
            },
            {
                "id": "warm-snapshots",
                "heading": "Browser IndexedDB Warm Snapshots (`PF_SNAP_V1`)",
                "paragraphs": [
                    "Self-hosting fixes where files come from, while **warm snapshots** fix how fast repeat visits feel. On a user's **very first visit**, WebAssembly must download from your server and run Python interpreter startup (`~4.9–5.8 s` measured cold TTI).",
                    "After that initial boot finishes cleanly, PyFront serializes the initialized Pyodide memory heap as a `PF_SNAP_V1` entry inside the browser's **IndexedDB**, keyed by both the **Pyodide version** (`314.0.8`) and your **client bundle SHA-256 hash**.",
                ],
                "bullets": [
                    ("Zero stale-code risk", "Whenever you edit a single line under `client/`, your bundle hash changes cleanly. Visitors automatically skip stale snapshots, generate a fresh `PF_SNAP_V1` entry, and stay on the newest code."),
                    ("QuotaExceededError protection", "If a visitor's browser storage hits disk quota or becomes corrupted, PyFront catches `QuotaExceededError`, purges old snapshots cleanly, and falls back to standard cold boot without crashing `#pf-root`."),
                    ("Toggling snapshot cache", "Set `snapshot_cache = false` under `[runtime]` in `pyfront.toml` if you want deterministic cold boots during memory benchmarking."),
                ],
            },
        ],
        "rows": [
            {"api": "pyfront setup --all --project --yes", "role": "Download & SHA-256 verify Pyodide 314.0.8, Three.js 0.187.0, and client wheels into ./.pyfront/"},
            {"api": "pyfront dev app:app --offline", "role": "Boot app while strictly forbidding any external network call"},
            {"api": "pyfront dev app:app --locked --offline", "role": "Fail on missing or drifted pyfront.lock.json relative to pyfront.toml"},
            {"api": "pyfront dev app:app --frozen --offline", "role": "Verify & serve existing pyfront.lock.json verbatim without modifying it"},
            {"api": "pyfront dev app:app --no-auto-setup", "role": "Disable automatic setup downloads and lockfile edits even online"},
            {"api": "pyfront runtime fetch / deps lock", "role": "Low-level commands for internal wheelhouses and custom air-gap build scripts"},
            {"api": "uvicorn app:app --host 0.0.0.0 --port 8000", "role": "Serve self-hosted ASGI app directly in production containers"},
        ],
        "lang": "bash",
        "filename": "offline_workflow.ps1",
        "highlight": (1, 8),
        "code": (
            "# Step 1 (Online prep machine): bundle runtimes & wheels locally inside ./.pyfront/\n"
            "pyfront setup --all --project --yes\n\n"
            "# Step 2: verify SHA-256 digests, lockfile, and AST client boundary read-only\n"
            "pyfront check app:app\n"
            "pyfront doctor --target app:app\n\n"
            "# Step 3 (Air-gapped host): test strict locked + zero-network mode\n"
            "pyfront dev app:app --locked --offline\n\n"
            "# Or if shipping a lockfile verbatim ahead of pyfront.toml edits:\n"
            "pyfront dev app:app --frozen --offline"
        ),
        "walkthrough": [
            ("Line 2 · Bundle into project directory", "`--all` pulls Pyodide `314.0.8`, Three.js `0.187.0`, and any `[client].dependencies`; `--project` isolates them in `./.pyfront/` instead of `%LOCALAPPDATA%\\pyfront\\`."),
            ("Lines 5–6 · Pre-flight boundary & checksum audit", "`pyfront check` validates Python client imports via AST; `pyfront doctor` verifies every file hash and lockfile match read-only."),
            ("Line 9 · Strict CI / offline verification", "`--locked --offline` proves your app starts with zero outbound sockets and zero drift between `pyfront.toml` and `pyfront.lock.json`."),
            ("Line 12 · Exact historical lockfile mode", "`--frozen --offline` skips re-resolving and honors existing pinned hashes in `pyfront.lock.json` as-is."),
        ],
        "secondary_code": {
            "lang": "toml",
            "filename": "pyfront.toml",
            "code": (
                '[runtime]\n'
                'python = "3.14"\n'
                'engine = "pyodide"\n'
                'version = "314.0.8"\n'
                'snapshot_cache = true\n'
                'three = true'
            ),
        },
        "checklist": [
            "Run `pyfront setup --all --project --yes` before copying your project into Docker images or offline networks.",
            "Commit `pyfront.lock.json` to Git so teammates and CI install identical pure-Python browser wheels.",
            "Keep large server-only runtime caches clean by deleting `./.pyfront/` only when rebuilding fresh; never delete caches on offline hosts.",
            "Always run `pyfront check app:app` and `pyfront doctor --target app:app` as pre-start CI gates.",
        ],
        "pitfalls": [
            {
                "mistake": "Editing `[client].dependencies` in `pyfront.toml` and expecting `pyfront dev` to silently overwrite `pyfront.lock.json`.",
                "fix": "PyFront refuses silent lockfile mutations so dependencies never drift unpredictably. Run `pyfront deps lock` explicitly after intentional changes.",
            },
            {
                "mistake": "Shipping `.venv` alone into an offline Docker container without copying `%LOCALAPPDATA%\\pyfront\\` or creating `./.pyfront/`.",
                "fix": "The `pyfront-web` wheel inside `.venv` intentionally excludes the `200+ MB` Pyodide files. Always run `pyfront setup --all --project --yes` so `./.pyfront/` sits inside your build context.",
            },
            {
                "mistake": "Placing custom `.wasm` or Three.js files behind an external CDN URL to 'save server disk'.",
                "fix": "PyFront enforces strict `default-src 'self'` CSP isolation and self-hosted routes under `/_pyfront/...`. Keep runtimes local so browsers stay fast and immune to CDN outages.",
            },
        ],
        "note": "If an offline machine lacks even a single cached wheel or `.wasm` chunk, `pyfront dev --offline` exits **before** Uvicorn listens on a port and prints the exact missing path plus recovery command.",
        "related": [("runtime", "Runtime Architecture"), ("debugging", "Debugging & Profiling"), ("deployment", "Deployment, SEO & Browser Matrix")],
    },
    {
        "slug": "debugging",
        "group": "Operations & Production",
        "title": "Debugging & Profiling",
        "read_time": "~7 MIN READ · DIAGNOSTICS",
        "summary": "Audit environment health read-only via pyfront doctor, inspect Worker tracebacks cleanly with #pf-runtime-banner, and profile TTI & WASM heap.",
        "mental_model": (
            "In multi-runtime frameworks, half the frustration comes from guessing *where* a bug happened: missing installation, bad client import, Python crash inside WebAssembly, or slow startup. "
            "**PyFront cleanly separates debugging into two stages**: pre-flight read-only static checks (`pyfront check` and `pyfront doctor`) before a browser opens, and live Worker/bridge diagnostics (`debug=True` + `pyfront profile`) while the app runs."
        ),
        "who_its_for": {
            "beginner": "Learn how to spot Python errors inside the browser tab, understand why `pyfront doctor` is safe to run anytime, and decode common error banners.",
            "experienced": "Integrate `--json` diagnostics into CI pipelines, measure shell-paint vs cold/warm TTI + WASM heap MB, and inspect Worker/bridge tracebacks safely.",
            "prereqs": "Installed `pyfront` CLI inside your active virtualenv and an ASGI target such as `app:app`.",
        },
        "body": (
            "A key safety design of the `pyfront` toolchain is that **`pyfront doctor` is strictly read-only**. Running `pyfront doctor --target app:app` never downloads files, edits your lockfile, or mutates `.venv`—it tells you truthfully what passed, what failed, and the single command that repairs it."
        ),
        "subsections": [
            {
                "id": "two-phase-debugging",
                "heading": "Two-Stage Diagnostic Pipeline",
                "paragraphs": [
                    "Whenever something stops working, avoid guessing blindly. Start at Layer 1 (`check` + `doctor`) on your terminal, and only inspect browser DevTools once static environment health reports green:",
                ],
                "diagram": {
                    "id": "two-phase-debugging",
                    "title": "STATIC PRE-FLIGHT VS LIVE RUNTIME DIAGNOSTICS",
                    "content": (
                        "  STAGE 1: TERMINAL (before starting server)\n"
                        "    1. pyfront check app:app          -> AST client/server boundaries\n"
                        "    2. pyfront doctor --target app:app-> Python, bridge, hashes, lockfile\n"
                        "    3. pyfront profile app:app --json -> Cold/warm TTI & memory metrics\n"
                        "                 |\n"
                        "                 v (environment & bundle verified)\n"
                        "  STAGE 2: BROWSER WORKER (live execution)\n"
                        "    * debug=True  -> #pf-runtime-banner shows full Python traceback\n"
                        "    * debug=False -> Friendly error UI only; traceback stays in server logs\n"
                        "    * pf.runtime_diagnostics() -> Query implementation, version, snapshots"
                    ),
                },
            },
            {
                "id": "doctor-audit-list",
                "heading": "All Seven Layers Checked by `pyfront doctor`",
                "paragraphs": [
                    "Run `pyfront doctor --target app:app` (append `--json` for CI dashboards) to audit seven layers simultaneously:",
                ],
                "bullets": [
                    ("1. Python & Bridge Assets", "Verifies host Python `>= 3.11` and confirms `bridge/main.js`, `bridge/worker.js`, and `bridge/styles.css` ship cleanly inside the installed `pyfront-web` package."),
                    ("2. Project Manifest (`pyfront.toml`)", "Validates `[app]`, `[runtime]`, `[client]`, and `[server]` syntax before runtime execution."),
                    ("3. Host Server Dependencies", "Checks `[server].dependencies` read-only against installed distribution metadata (`ERROR` + `uv sync` hint if missing; never runs `pip install` automatically)."),
                    ("4. Pyodide 314.0.8 & Three.js 0.187.0 Digests", "Verifies full cryptographic SHA-256 digests on cached WebAssembly runtime archives and optional Three.js files (Tree.js only flagged if enabled/used)."),
                    ("5. Lockfile & Wheel Integrity", "Confirms `pyfront.lock.json` is valid JSON, matches `pyfront.toml`, and matches every cached browser wheel hash."),
                    ("6. Client/Server AST Boundaries", "Traces every reachable `client/` import recursively and ensures no forbidden server module (`sqlite3`, `os.environ`, etc.) sneaks into browser bundles."),
                    ("7. Target ASGI App & Optional Playwright", "Imports `app:app` cleanly and checks optional Playwright E2E tooling (`WARN` only when absent—never blocks readiness)."),
                ],
                "callout": {
                    "label": "EXPECTED OPTIONAL WARNING",
                    "text": "Seeing `[WARN] Browser E2E tooling: Optional Playwright dev dependency not installed` in `pyfront doctor` is completely normal unless you installed Playwright (`uv sync --extra dev`) for automated Chromium suites.",
                },
            },
            {
                "id": "recovery-and-profile",
                "heading": "Benchmarking (`pyfront profile`) & Fast Recovery",
                "paragraphs": [
                    "To find out why a page takes longer to hydrate or allocates too much WebAssembly memory, run `pyfront profile app:app --json`. The profiler captures objective timing phases cleanly without guessing:",
                ],
                "table": {
                    "columns": [
                        ("metric", "Symptom or Metric"),
                        ("meaning", "What It Measures / Means"),
                        ("action", "Exact Fix or Target"),
                    ],
                    "rows": [
                        {
                            "metric": "Shell first paint",
                            "meaning": "Time until minimal HTML `#pf-shell-loader` draws (~45 ms baseline)",
                            "action": "Keep `app.py` module import fast; defer DB pools to startup",
                        },
                        {
                            "metric": "Cold vs Warm TTI",
                            "meaning": "First-visit Pyodide boot (~4.9–5.8 s) vs IndexedDB `PF_SNAP_V1` restore",
                            "action": "Trim `[client].dependencies` & keep `snapshot_cache = true`",
                        },
                        {
                            "metric": "Corrupt runtime SHA-256",
                            "meaning": "Interrupted archive download left mismatched checksums",
                            "action": "Run `pyfront setup --force` (atomic swap preserves valid fallbacks)",
                        },
                        {
                            "metric": "Stale pyfront.lock.json",
                            "meaning": "`pyfront.toml` changed without refreshing lockfile",
                            "action": "Run `pyfront deps lock` explicitly",
                        },
                        {
                            "metric": "`#pf-runtime-banner` visible",
                            "meaning": "Uncaught Python traceback in Worker bootstrap or route mount",
                            "action": "Inspect module/line in banner (`debug=True`) & fix client code",
                        },
                    ],
                },
            },
        ],
        "rows": [
            {"api": "pyfront check app:app", "role": "AST-verify all client/server boundaries cleanly before boot"},
            {"api": "pyfront doctor --target app:app [--json]", "role": "Read-only 7-layer audit (Python, hashes, lockfiles, deps, & app target)"},
            {"api": "pyfront profile app:app [--json]", "role": "Measure shell paint ms, cold/warm TTI, import ms, DOM patches, & heap MB"},
            {"api": "pf.App(..., debug=True)", "role": "Render full Worker Python tracebacks on `#pf-runtime-banner` in local dev"},
            {"api": "pf.runtime_diagnostics()", "role": "Inspect `implementation`, `python_version`, `pyodide_version`, and `snapshot_hit`"},
            {"api": "pyfront setup --force / pyfront deps lock", "role": "Repair broken WASM archives atomically or regenerate drifted lockfiles"},
        ],
        "lang": "python",
        "filename": "debug_config.py",
        "highlight": (1, 10),
        "code": (
            "import os\n"
            "import pyfront as pf\n\n"
            "# Enable tracebacks on #pf-runtime-banner ONLY during local development.\n"
            "# In production (debug=False), server paths and line numbers stay hidden.\n"
            "IS_DEV = os.getenv('PYFRONT_DEBUG', '0') == '1'\n\n"
            "app = pf.App(\n"
            "    title='Diagnostics Demo',\n"
            "    debug=IS_DEV,\n"
            ")\n\n"
            "@app.page('/')\n"
            "def home():\n"
            "    diag = pf.runtime_diagnostics()\n"
            "    return pf.Page(\n"
            "        pf.Column(\n"
            "            pf.Heading('Runtime Status'),\n"
            "            pf.Text(f\"Engine: {diag['implementation']} {diag['python_version']}\"),\n"
            "            pf.Text(f\"Warm Snapshot Hit: {diag['snapshot_hit']}\"),\n"
            "        )\n"
            "    )"
        ),
        "walkthrough": [
            ("Lines 6–10 · Environment-gated `debug` flag", "Reads `PYFRONT_DEBUG` safely on the **host CPython side** inside `app.py` (never inside `client/`) so `debug=False` stays the safe production default."),
            ("Line 15 · Worker self-inspection", "Inside `@app.page`, `pf.runtime_diagnostics()` runs in Pyodide and returns live CPython version, Pyodide version, and whether `PF_SNAP_V1` hit IndexedDB."),
            ("Line 19 · Plain text mount", "If any import inside `@app.page` throws while `debug=True`, PyFront's bridge surfaces `#pf-runtime-banner` with the formatted Python stack trace."),
        ],
        "checklist": [
            "Run `pyfront check app:app` and `pyfront doctor --target app:app` before hunting browser issues—broken bundles often trace back to one AST violation.",
            "Keep `debug=False` in production ASGI deployments so visitors never see internal file paths or exception details.",
            "When measuring load performance, run `pyfront profile app:app --json` and compare cold vs warm `PF_SNAP_V1` boots cleanly.",
            "Never fix a corrupt cache by randomly deleting system folders—run `pyfront setup --force` so atomic replacement keeps valid fallbacks intact.",
        ],
        "pitfalls": [
            {
                "mistake": "Leaving `debug=True` enabled in public production configs.",
                "fix": "When `debug=True`, unhandled exceptions display internal file paths, function names, and stack lines in `#pf-runtime-banner`. Always deploy `debug=False`.",
            },
            {
                "mistake": "Running `os.getenv('PYFRONT_DEBUG')` inside `client/` files to toggle client behavior.",
                "fix": "The AST boundary forbids `os.getenv` in browser code because client scripts execute on visitors' machines. Pass client config explicitly or run checks in `app.py`.",
            },
            {
                "mistake": "Assuming slow first-visit hydration (`~5 s`) repeats on every click.",
                "fix": "Only the first cold WebAssembly boot pays WASM initialization; repeat page loads restore from IndexedDB (`PF_SNAP_V1`), and SPA clicks perform `0` reloads (`~16.6 ms` rAF patch).",
            },
        ],
        "note": "In Playwright or Chromium DevTools, check `#pf-runtime-banner` first whenever a page stalls on `#pf-shell-loader`—syntax errors and missing `COLORS` keys show directly inside it when `debug=True`.",
        "related": [("offline", "Offline & Self-Hosted Apps"), ("cli", "CLI Reference"), ("runtime", "Runtime Architecture")],
    },
    {
        "slug": "deployment",
        "group": "Operations & Production",
        "title": "Deployment, SEO & Browser Matrix",
        "read_time": "~8 MIN READ · PRODUCTION",
        "summary": "Deploy PyFront behind Uvicorn + TLS reverse proxies, configure WebSocket Origin checks accurately, and understand honest 0.1.0a1 SSR/SEO & browser support boundaries.",
        "mental_model": (
            "Because `pyfront-web==0.1.0a1` hydrates UI inside a WebAssembly Worker rather than compiling static HTML files at build time, **there is no `pyfront build` command in `0.1.0a1`**. "
            "Instead, you deploy `app:app` (or `app:app.asgi_app`) as a standard Python ASGI service using **Uvicorn** behind a TLS proxy (Caddy or Nginx), forwarding WebSockets on `/_pyfront/rpc`."
        ),
        "who_its_for": {
            "beginner": "Understand how deploying a PyFront app resembles deploying FastAPI/Starlette with Uvicorn, plus which browsers are tested today.",
            "experienced": "Configure reverse-proxy WebSocket `Upgrade` & `Origin` headers, CSP `default-src 'self'` expectations, and verify honest SSR/SEO limitations in `0.1.0a1`.",
            "prereqs": "Clean `pyfront check app:app` & `pyfront doctor --target app:app` outputs and cached runtimes (`pyfront setup --all --project --yes`).",
        },
        "body": (
            "PyFront treats transparency with developers as non-negotiable: this page documents exact production ASGI setup alongside the **truthful current boundaries of `pyfront-web==0.1.0a1`**. "
            "In `0.1.0a1`, PyFront shines for interactive web apps, dashboards, internal engineering tools, 2D/3D playgrounds, and full-stack Python SPAs—while full component HTML SSR, static site generation, and `<meta>` SEO automation remain outside `0.1.0a1`."
        ),
        "subsections": [
            {
                "id": "asgi-and-proxy",
                "heading": "Production ASGI Architecture & Reverse Proxying",
                "paragraphs": [
                    "In production, place a TLS reverse proxy (Nginx, Caddy, Cloudflare Tunnel, or AWS ALB) in front of `uvicorn app:app.asgi_app --host 127.0.0.1 --port 8000`.",
                    "Because `@app.server` RPC calls stream over `/_pyfront/rpc` WebSockets and PyFront validates both `Origin` and `Host` headers strictly (rejecting mismatches with WebSocket close code `1008`), your proxy **must forward WebSocket upgrade headers cleanly**.",
                ],
                "diagram": {
                    "id": "deployment-topology",
                    "title": "PRODUCTION TLS + WEBSOCKET + SELF-HOSTED ASSET TOPOLOGY",
                    "content": (
                        "  [Browser] --HTTPS / WSS--> [Caddy / Nginx TLS Proxy]\n"
                        "                                  |\n"
                        "       +--------------------------+--------------------------+\n"
                        "       | Upgrade: websocket                                  |\n"
                        "       | Origin + Host forwarded                             |\n"
                        "       v                                                     v\n"
                        "  /_pyfront/rpc (WSS)                           GET /, /_pyfront/..., /assets/...\n"
                        "       |                                                     |\n"
                        "       +----------------> [uvicorn app:app.asgi_app] <-------+\n"
                        "                               |                 |\n"
                        "                        [@app.server]     [./.pyfront/ & assets/]"
                    ),
                },
                "steps": [
                    ("Pre-fetch and verify locally", "Run `pyfront setup --all --project --yes`, `pyfront check app:app`, and `pyfront doctor --target app:app` during container build."),
                    ("Launch ASGI without dev reloader", "Run `uvicorn app:app.asgi_app --host 0.0.0.0 --port 8000` (skip `--reload` in production). Set `allowed_origins=['https://your-domain.com']` in `pf.App(...)` if proxied across hosts."),
                    ("Forward WebSocket upgrades on `/_pyfront/rpc`", "Ensure `Upgrade` and `Connection: upgrade` reach Uvicorn and proxy timeouts allow long streaming RPCs (`@app.server` generators)."),
                ],
            },
            {
                "id": "ssr-seo-boundaries",
                "heading": "Honest SSR / SSG & SEO Capabilities (`0.1.0a1`)",
                "paragraphs": [
                    "Before launching a marketing site or documentation portal on `0.1.0a1`, check exact HTML rendering behavior verified in `browser_runtime/server.py` (`_render_pyodide_shell`):",
                ],
                "table": {
                    "columns": [
                        ("capability", "Feature / Capability"),
                        ("status", "0.1.0a1 Reality"),
                        ("detail", "Developer Implication"),
                    ],
                    "rows": [
                        {
                            "capability": "HTML Shell & Hydration",
                            "status": "Supported (`_render_pyodide_shell`)",
                            "detail": "Returns `<div id='pf-root'>` + `#pf-shell-loader` immediately; Python UI mounts in browser Worker",
                        },
                        {
                            "capability": "Per-route `<title>`",
                            "status": "Supported",
                            "detail": "`pf.browser.document.set_title(...)` updates browser tab title dynamically on navigation",
                        },
                        {
                            "capability": "Full HTML Component SSR",
                            "status": "Not implemented in 0.1.0a1",
                            "detail": "No pre-rendered server HTML for Python VNodes; non-JS crawlers see loader shell only",
                        },
                        {
                            "capability": "`pyfront export` Static Site",
                            "status": "Not implemented in 0.1.0a1",
                            "detail": "Requires live ASGI server (`uvicorn`); no `dist/` static HTML generator yet",
                        },
                        {
                            "capability": "Custom `<meta>`, `og:*`, sitemap",
                            "status": "Not implemented in 0.1.0a1",
                            "detail": "No public `pf.App` `<head>` meta injection or `robots.txt` helper yet (track `/roadmap`)",
                        },
                    ],
                },
                "callout": {
                    "label": "HONEST RECOMMENDATION",
                    "text": "Today on `0.1.0a1`, PyFront is ideal for interactive tools, authenticated portals, dashboards, educational labs, and full-stack apps where live Python executes in the browser. For crawler-critical marketing pages, wait for server-rendered HTML/meta milestones on `/roadmap`.",
                },
            },
            {
                "id": "browser-matrix",
                "heading": "Verified OS & Browser Compatibility Matrix",
                "paragraphs": [
                    "Every pass listed below reflects actual suites run on hardware—platforms that have not been exercised locally are marked transparently as **Not Tested** rather than assumed:",
                ],
                "table": {
                    "columns": [
                        ("platform", "Browser / OS Platform"),
                        ("status", "Verification Status"),
                        ("scope", "Verified Capabilities & Notes"),
                    ],
                    "rows": [
                        {
                            "platform": "Windows 11 · Chrome (158.0) / Edge (159.0) / Chromium (160.0)",
                            "status": "Tested & Passed",
                            "scope": "Core Worker, History Router, RPC/Upload, 2D Canvas, Native SVG, Three.js 3D WebGL2",
                        },
                        {
                            "platform": "Windows 11 · Mozilla Firefox Desktop (159.0)",
                            "status": "Tested & Passed",
                            "scope": "Core Worker hydration, Router, RPC, 2D Canvas (`H1`), and Native SVG DOM (`H2`)",
                        },
                        {
                            "platform": "Windows 11 · Chromium Pixel 7 Emulation",
                            "status": "Tested & Passed",
                            "scope": "Responsive desktop/mobile breakpoints and `0` horizontal scroll audits",
                        },
                        {
                            "platform": "Linux Core Suite (WSL)",
                            "status": "Tested & Passed",
                            "scope": "AST boundaries, CLI setup/doctor, Starlette server, and runtime pytest suites",
                        },
                        {
                            "platform": "macOS / Safari WebKit & Physical Mobile",
                            "status": "Not Tested Locally",
                            "scope": "IndexedDB `PF_SNAP_V1` + Safari WebGL2 + real mobile ~30 MB WASM heap not verified on hardware",
                        },
                    ],
                },
            },
        ],
        "rows": [
            {"api": "uvicorn app:app.asgi_app --host 0.0.0.0 --port 8000", "role": "Production ASGI process entrypoint (no dev auto-reloader)"},
            {"api": "pf.App(..., allowed_origins=['https://...'])", "role": "Explicit WebSocket Origin allowlist behind reverse proxies"},
            {"api": "/_pyfront/rpc (WebSocket Upgrade)", "role": "RPC & streaming endpoint requiring Upgrade/Connection proxy headers"},
            {"api": "/_pyfront/pyodide/... & /_pyfront/three/...", "role": "Immutable 1-year cacheable self-hosted runtime assets"},
            {"api": "pf.App(..., debug=False)", "role": "Production error handling hiding stack traces from visitors"},
        ],
        "lang": "bash",
        "filename": "deploy_production.sh",
        "highlight": (1, 5),
        "code": (
            "# 1. Populate local ./.pyfront/ runtime cache (container build stage)\n"
            "pyfront setup --all --project --yes\n\n"
            "# 2. Fail CI if client boundaries or SHA-256 digests fail\n"
            "pyfront check app:app\n"
            "pyfront doctor --target app:app --json\n\n"
            "# 3. Launch production ASGI server (put Caddy / Nginx TLS in front)\n"
            "uvicorn app:app.asgi_app --host 0.0.0.0 --port 8000"
        ),
        "walkthrough": [
            ("Line 2 · Self-contained image cache", "Ensures Pyodide `314.0.8` and Three.js `0.187.0` live inside `./.pyfront/` so running containers never touch external networks."),
            ("Lines 5–6 · Read-only release gate", "Both `pyfront check` and `pyfront doctor --json` catch missing dependencies or accidental `os.environ` leaks before traffic shifts."),
            ("Line 9 · Standard ASGI hosting", "Uvicorn serves `/` HTML shell, `/_pyfront/*` runtimes, `/assets/*`, `/_pyfront/upload`, and `/_pyfront/rpc` WebSockets from one process."),
        ],
        "secondary_code": {
            "lang": "nginx",
            "filename": "nginx_pyfront.conf",
            "code": (
                "location / {\n"
                "    proxy_pass http://127.0.0.1:8000;\n"
                "    proxy_http_version 1.1;\n"
                "    proxy_set_header Upgrade $http_upgrade;\n"
                "    proxy_set_header Connection \"upgrade\";\n"
                "    proxy_set_header Host $host;\n"
                "    proxy_set_header Origin $http_origin;\n"
                "    proxy_read_timeout 300s;\n"
                "}"
            ),
        },
        "checklist": [
            "Pass `Upgrade`, `Connection`, `Host`, and `Origin` through your reverse proxy so `/_pyfront/rpc` passes WebSocket Origin verification.",
            "Set `workers=1` (or sticky sessions / shared `SessionStore`) when storing per-user state in `session.data`.",
            "Expose long-running streaming routes cleanly with larger proxy read timeouts (`proxy_read_timeout 300s`).",
            "Keep `debug=False` and run `pyfront check` before every deploy.",
        ],
        "pitfalls": [
            {
                "mistake": "Assuming custom `<meta name='description'>`, `og:*` tags, `robots.txt`, or `Link(..., target='_blank')` exist in `0.1.0a1`.",
                "fix": "`pf.App` does not yet inject custom `<head>` SEO meta tags or arbitrary anchor `target`/`rel` attributes. Check `LIMITATIONS.md` and `/roadmap` for planned head/SSR support.",
            },
            {
                "mistake": "Scaling Uvicorn with `--workers 4` while storing chat/wizard state only in default in-memory `session.data`.",
                "fix": "Without sticky routing or a shared external store (Redis/Postgres), WebSocket reconnects or uploads hitting a different worker miss in-memory `session.data`.",
            },
            {
                "mistake": "Stripping the `Origin` header at your load balancer or reverse proxy.",
                "fix": "PyFront closes `/_pyfront/rpc` connections with code `1008` when `Origin` mismatches `Host` and isn't listed in `allowed_origins`.",
            },
        ],
        "note": "Default `pf.App` security headers apply `default-src 'self'` CSP, `X-Frame-Options: DENY`, and `X-Content-Type-Options: nosniff` automatically—avoid punching unnecessary holes in CSP.",
        "related": [("offline", "Offline & Self-Hosted Apps"), ("debugging", "Debugging & Profiling"), ("server-rpc", "ASGI Backend, RPC & Streaming")],
    },
]
