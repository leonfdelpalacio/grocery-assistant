# grocery-assistant

Local-first AI grocery assistant that tracks your pantry, forecasts what you'll run out of, and plans your shopping. LLM agent with tool calling + LightGBM demand forecasting + receipt OCR + semantic product matching. Runs fully local with Ollama.

## Architecture

```
 📱 Phone (PWA)  ──HTTPS──▶  Firebase Hosting   (static frontend only)
       │
       └────────HTTPS──────▶  Backend on your machine (FastAPI + Ollama)
                              exposed via Tailscale / Cloudflare Tunnel
```

The heavy stuff (LLM, models, data) stays local; Firebase only serves the app shell, so it's free and you can install it on your phone's home screen.

## Layout

```
backend/                 FastAPI API (Python)
  src/grocery_assistant/
    agent/               LLM agent + tools (Ollama)
    forecasting/         LightGBM demand forecasting
    ocr/                 Receipt OCR
    matching/            Semantic product matching
    pantry/              Pantry CRUD (API router + models)
    config.py            Settings from env vars (GA_*)
    main.py              App entrypoint
  tests/
frontend/                Installable PWA (no build step)
data/                    Local datasets (raw/processed are git-ignored)
models/                  Trained model artifacts (git-ignored)
notebooks/               Exploration
docs/                    Guides
.github/workflows/       CI + Firebase deploy
```

## Quick start

```bash
cp backend/.env.example backend/.env
make install     # backend deps (use a venv)
make dev         # API on http://localhost:8000  (docs at /docs)
make web         # PWA on http://localhost:5000
```

Or everything with Docker (backend + Ollama): `make up`.

ML extras (LightGBM, OCR, embeddings): `pip install -e "backend[ml]"`.

## Using it from your phone

See [docs/mobile.md](docs/mobile.md).
