# Official PyFront Website

The official public-facing website and live capability validation for **PyFront** (`pyfront-web==0.1.0a1`), built entirely with PyFront itself—Python UI components, reactive signals, client-side SPA routing, native SVG, 2D Canvas, 3D WebGL (`Three.js 0.187.0`), and a CPython Starlette ASGI backend.

**PyFront is now available on PyPI as an experimental public alpha.** Install it with:

```bash
pip install pyfront-web
```

See the [PyPI package](https://pypi.org/project/pyfront-web/), [framework documentation](https://github.com/pyfront/pyfront/tree/main/docs), or [framework repository](https://github.com/pyfront/pyfront).

## Project Structure

- [app.py](app.py) — CPython ASGI application (`pf.App`) with monochrome engineering `pf.Theme` tokens and `@app.server` RPC / streaming handlers
- [pyfront.toml](pyfront.toml) — PyFront runtime configuration (`pyodide 314.0.8`, `three = true`)
- [pyproject.toml](pyproject.toml) — Python project metadata (`pyfront-web==0.1.0a1`)
- [client/main.py](client/main.py) — Browser Python entrypoint registering all 8 SPA routes (`/`, `/features`, `/playground`, `/docs`, `/examples`, `/showcase`, `/roadmap`, `/community`) and 404
- `client/theme/` — Single-source monochrome design tokens (`tokens.py`)
- `client/components/` — Modular PyFront components (`wordmark.py`, `primitives.py`, `code_block.py`, `runner.py`, `diagrams.py`, `shell.py`)
- `client/pages/` — Editorial & IDE pages (`home.py`, `docs_data.py`, `docs.py`, `playground.py`, `features.py`, `examples.py`, `showcase.py`, `roadmap.py`, `community.py`)
- [AUDIT.md](AUDIT.md), [LIMITATIONS.md](LIMITATIONS.md), [DESIGN_NOTES.md](DESIGN_NOTES.md), and [PYFRONT_COMPATIBILITY_REPORT.md](PYFRONT_COMPATIBILITY_REPORT.md)

## Setup & Installation

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install pyfront-web==0.1.0a1

# Provision self-hosted Pyodide 314.0.8 and Three.js 0.187.0 assets
& ".\.venv\Scripts\pyfront.exe" runtime fetch
& ".\.venv\Scripts\pyfront.exe" runtime fetch --three --project
```

## Validation & Running

```powershell
# Verify client/server execution boundaries and runtime checksums
& ".\.venv\Scripts\pyfront.exe" check app:app
& ".\.venv\Scripts\pyfront.exe" doctor --target app:app

# Run in local development mode
& ".\.venv\Scripts\pyfront.exe" dev app:app --offline

# Or serve the production ASGI app directly with Uvicorn
& ".\.venv\Scripts\uvicorn.exe" app:app --host 127.0.0.1 --port 8000
```

## Render Deployment

- **Python version:** pinned to `3.11` via [.python-version](.python-version) (`requires-python = ">=3.11,<3.14"` in [pyproject.toml](pyproject.toml)).
- **Build Command:** `uv sync --frozen --no-install-project && uv run --no-sync pyfront setup --all --project --yes`
- **Start Command:** `uv run --no-sync uvicorn app:app --host 0.0.0.0 --port $PORT`
