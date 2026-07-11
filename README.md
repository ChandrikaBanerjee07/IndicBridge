# IndicBridge

AI-powered multilingual translation platform for Indian regional languages, built on IndicTrans2.

**Target languages:** English, Hindi, Tamil, Telugu, Kannada, Malayalam, Bengali, Marathi, Gujarati, Punjabi, Odia.

## Features

- **Text translation** — any pair of the 11 supported languages, with auto language detection, batching, and an LRU cache.
- **Speech translation** — microphone/file audio → Whisper speech-to-text → IndicTrans2 → MMS text-to-speech, with playback and download.
- **Document translation** — upload a PDF, DOCX, or TXT file and download a translated version with formatting preserved.
- **Image translation (OCR)** — upload an image, extract text with EasyOCR, translate it, and download the result.
- **Translation analytics** — live dashboard of translation volume, cache hit ratio, average response time, language-pair usage, and daily activity.
- **Confidence & alternatives** — beam-search confidence score, alternative phrasings, and back-translation similarity for a given translation.
- **Export** — download any translation as TXT, PDF, DOCX, or CSV.
- **Model benchmarking** — one-click latency/memory/CPU benchmark, plus an optional IndicTrans2-vs-Google-Translate comparison.

## Monorepo layout

```
IndicBridge/
├── backend/              FastAPI service (clean architecture)
├── frontend/              React + TypeScript + Tailwind SPA
└── docker-compose.yml     MongoDB + backend + frontend for local/dev use
```

## Backend architecture

The backend follows Clean Architecture: dependencies point inward, so `domain` never imports from `application`, `infrastructure`, or `api`.

```
backend/app/
├── domain/                  Pure business rules — no framework/library imports
│   └── entities/language.py    Language value object + the 11-language registry
├── application/             Use cases that orchestrate domain + infrastructure
│   └── use_cases/               list_supported_languages, check_system_health
├── infrastructure/          Concrete implementations of external concerns
│   ├── config/settings.py      All core environment variables are read here
│   ├── logging/setup.py        Process-wide structured JSON/text logging
│   ├── rate_limiter.py         Per-client request-rate limiting middleware
│   └── database/mongo_client.py   Owns the MongoDB (Motor) connection lifecycle
├── api/v1/                  HTTP boundary — FastAPI routers, schemas, DI wiring
│   └── routes/                  health, languages, translation, speech, vision, documents, analytics, benchmark
├── translation/              IndicTrans2 translation engine
│   ├── loader.py                 Thread-safe singleton: lazy-loads one HF model per direction
│   ├── cache.py                  Thread-safe LRU cache keyed by (source, target, text)
│   ├── inference.py               Preprocess -> tokenize -> generate -> decode -> postprocess, with timeout protection
│   ├── translator.py              TranslationService — validates, checks cache, calls inference, records analytics
│   └── analysis.py                Confidence score, alternative phrasings, back-translation similarity
├── speech/                  Whisper STT + Meta MMS-TTS speech translation pipeline
├── vision/                   EasyOCR image-to-text + translation pipeline
├── documents/                PDF/DOCX/TXT extraction, translation, and regeneration
├── analytics/                 In-memory translation usage tracker
├── benchmark/                 Latency/memory/CPU benchmarking + optional Google Translate comparison
└── main.py                  App factory: settings, logging, DB lifespan, CORS, routing
```

**Why this shape:** the `domain` layer defines *what* a language is and knows nothing about HTTP or MongoDB. `application` defines *what the app does* without knowing *how* requests arrive or *how* data is stored. `infrastructure` and `api` are the replaceable outer layers. Each feature module (`translation/`, `speech/`, `vision/`, `documents/`, `analytics/`, `benchmark/`) is self-contained: its own config, exceptions, schemas, and service logic, wired into the API only through `api/v1/routes/`.

Tests live in `backend/tests/` (one directory per module) and exercise the API through FastAPI's `TestClient`.

## Translation engine

IndicBridge translates between **any** pair of its 11 supported languages, not just English↔Indic. IndicTrans2 ships three separate distilled models, one per direction:

| Direction | Hugging Face model | Used when |
|---|---|---|
| `en-indic` | `ai4bharat/indictrans2-en-indic-dist-200M` | source is English |
| `indic-en` | `ai4bharat/indictrans2-indic-en-dist-200M` | target is English |
| `indic-indic` | `ai4bharat/indictrans2-indic-indic-dist-320M` | neither side is English (direct, no English pivot) |

**Performance choices:** lazy model loading (loaded once per direction, on first use), a local disk cache under `backend/models/` so restarts don't re-download from Hugging Face, an in-memory LRU translation cache, CPU/GPU auto-detection, and request batching for `/translate/batch`.

**Gated models — `HF_TOKEN` required.** All three `ai4bharat/indictrans2-*` repos are gated (auto-approved): create a Hugging Face account, click "Agree and access repository" on each of the three model pages below, generate a read access token, and put it in `backend/.env` as `HF_TOKEN=hf_...`.

- [indictrans2-en-indic-dist-200M](https://huggingface.co/ai4bharat/indictrans2-en-indic-dist-200M)
- [indictrans2-indic-en-dist-200M](https://huggingface.co/ai4bharat/indictrans2-indic-en-dist-200M)
- [indictrans2-indic-indic-dist-320M](https://huggingface.co/ai4bharat/indictrans2-indic-indic-dist-320M)

The first translation request for a given direction triggers a one-time download into `backend/models/indictrans2/<direction>/` (~1.1 GB for `en-indic`, ~0.9 GB for `indic-en`, ~1.3 GB for `indic-indic`). Every request after that — including after a server restart — loads from that local cache in a couple of seconds.

**Known pin:** `transformers` is pinned to `4.46.3`, not the latest 5.x. IndicTrans2's `trust_remote_code` modeling file indexes `past_key_values[0][0]` unconditionally; `transformers>=4.5x` changed `generate()` to hand it an empty `Cache` object instead of `None` on the first decode step, which crashes there. `IndicTransToolkit` also imports symbols removed in `transformers` 5.x. 4.46.3 predates both changes.

## Speech, OCR, and document modules

- **Speech** (`app/speech/`) — Whisper (`openai-whisper`) transcribes uploaded/recorded audio; IndicTrans2 translates the transcript; Meta's `facebook/mms-tts-*` models (via `transformers`) synthesize the translated speech. Coqui TTS was originally specified but its `TTS` package requires Python <3.12 and ships no Windows wheels — MMS-TTS is a functionally equivalent substitute that covers all 11 languages. Requires `ffmpeg` on `PATH` (Whisper shells out to it to decode arbitrary audio formats).
- **Vision/OCR** (`app/vision/`) — EasyOCR extracts text from an uploaded image, then IndicTrans2 translates it. EasyOCR only ships recognition models for **7 of the 11** languages (English, Hindi, Tamil, Telugu, Kannada, Bengali, Marathi) — Malayalam, Gujarati, Punjabi, and Odia are not supported as OCR *source* languages (they still work as translation *targets*). `GET /api/v1/vision/supported-languages` returns the real, current list.
- **Documents** (`app/documents/`) — extracts text from PDF (`pypdf`), DOCX (`python-docx`), or TXT, translates it, and regenerates a document in the same format. PDF regeneration registers Windows' bundled `Nirmala.ttc` font (via `reportlab`) so Devanagari/Tamil/Bengali/etc. render correctly — this font path is Windows-specific; on Linux/macOS deployments a different Indic-script font must be supplied and registered instead.

## Frontend architecture

```
frontend/src/
├── config/env.ts             Single place that reads Vite env vars (VITE_API_BASE_URL)
├── types/                    Shared TypeScript interfaces per domain
├── services/                 Axios-based fetch wrappers per backend resource (one per module)
├── hooks/                     React hooks wrapping services with loading/error state
├── store/                     Context providers: theme, settings, history (localStorage), toast
├── components/
│   ├── layout/                Navbar, Sidebar, Footer, AppLayout
│   ├── common/                 Card, Spinner, StatCard, StatusBadge, LoadingSkeleton
│   ├── feedback/                Toasts, confirm/error dialogs
│   └── <module>/                Translation, speech, vision, documents, analytics, benchmark workspaces
├── pages/                     One page per route: Dashboard, Translate, Speech, OCR, Documents,
│                               Analytics, Benchmarks, History, Settings, About, NotFound
├── router/AppRouter.tsx        Route table (react-router-dom)
└── main.tsx                    React entry point
```

Only `services/` know about HTTP and the backend's snake_case JSON shape; everything above that layer works with clean camelCase TypeScript types. History/favorites are stored client-side in `localStorage` (`store/HistoryContext.tsx`) — there is no server-side persistence of translation history yet.

## Running locally

### Option A — Docker Compose (MongoDB + backend + frontend)

```bash
cp backend/.env.example backend/.env   # then fill in HF_TOKEN
docker compose up --build
```

Frontend: `http://localhost:5173`. Backend: `http://localhost:8000` (interactive docs at `http://localhost:8000/docs`). MongoDB models/downloaded ML models persist in named Docker volumes across restarts.

### Option B — run each service directly

**Backend**
```bash
cd backend
python -m venv .venv
.venv/Scripts/activate       # source .venv/bin/activate on macOS/Linux
pip install -r requirements.txt
cp .env.example .env         # then fill in HF_TOKEN
uvicorn app.main:app --reload --port 8000
```

If you use `--reload` while models are still downloading, add `--reload-exclude` pointed at the **absolute** path to `backend/models` (a relative path won't match — WatchFiles compares against absolute paths internally). Otherwise the reloader can restart mid-download/mid-request as new model files are written.

**Frontend**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

**MongoDB** — either run MongoDB locally on `27017`, point `MONGODB_URI` in `backend/.env` at a MongoDB Atlas cluster, or run `docker compose up mongo` from the repo root.

Visit `http://localhost:5173`.

## Public deployment (Vercel + Hugging Face Space)

IndicBridge deploys as two independent pieces: the React frontend on Vercel,
and the FastAPI backend as a Hugging Face Docker Space. Full step-by-step
instructions, including exactly which Secrets/Variables the Space needs, live
in [`deploy/huggingface/DEPLOY.md`](deploy/huggingface/DEPLOY.md). Summary:

**Backend → Hugging Face Docker Space**
- `backend/Dockerfile` already binds `0.0.0.0:8000`, installs `ffmpeg` and
  `fonts-noto-core`, and runs as a non-root user — it is deploy-ready as is.
- A Space is its own git repository, so `deploy/huggingface/push-to-space.sh`
  stages just what the Space needs (`app/`, `requirements.txt`, `Dockerfile`,
  `.dockerignore`, plus a Space-specific `README.md` with the required
  `sdk: docker` / `app_port` metadata) into a temporary directory and pushes
  it — nothing is duplicated inside this repository.
- `HF_TOKEN` must be added as a Space **Secret** (Settings → Repository
  secrets), never committed or baked into the image.

**Frontend → Vercel**
- **Root Directory:** `frontend`
- **Build Command:** `npm run build`
- **Output Directory:** `dist`
- **Environment Variables:** `VITE_API_BASE_URL` = your deployed Space URL
  with the API prefix, e.g. `https://<user>-indicbridge-backend.hf.space/api/v1`
- `frontend/vercel.json` rewrites all paths to `index.html` so direct
  navigation/refresh on routes like `/translate` or `/history` doesn't 404.

**CORS:** after Vercel gives you its production URL, set the Space's
`CORS_ORIGINS` variable to that exact URL (see `deploy/huggingface/DEPLOY.md`
Step 6). Local development continues to allow `http://localhost:5173` and
`http://localhost:5174` by default.

## Environment variables

**Backend** (`backend/.env`, see `backend/.env.example`):

| Variable | Default | Purpose |
|---|---|---|
| `APP_NAME`, `APP_ENV` | `IndicBridge`, `development` | Basic app identity |
| `API_V1_PREFIX` | `/api/v1` | URL prefix for all routes |
| `CORS_ORIGINS` | `http://localhost:5173` | Comma-separated list of allowed frontend origins |
| `MONGODB_URI`, `MONGODB_DB_NAME` | `mongodb://localhost:27017`, `indicbridge` | Mongo connection |
| `LOG_LEVEL`, `LOG_FORMAT` | `INFO`, `text` | Logging verbosity/format (`text` or `json`) |
| `RATE_LIMIT_PER_MINUTE` | `60` | Requests per client per minute before a 429 |
| `TRANSLATION_DEVICE` | `auto` | `auto` \| `cpu` \| `cuda` |
| `TRANSLATION_MAX_SEQUENCE_LENGTH`, `TRANSLATION_NUM_BEAMS`, `TRANSLATION_BATCH_SIZE`, `TRANSLATION_CACHE_SIZE`, `TRANSLATION_MAX_INPUT_CHARS`, `TRANSLATION_CHUNK_MAX_CHARS` | see `.env.example` | Inference/caching tuning |
| `HF_TOKEN` | *(required)* | Hugging Face read token with access to the three gated IndicTrans2 repos |
| `SPEECH_WHISPER_MODEL_SIZE` | `base` | `tiny` \| `base` \| `small` \| `medium` \| `large` |
| `SPEECH_MAX_AUDIO_SECONDS` | `120` | Max accepted upload duration |
| `GOOGLE_TRANSLATE_API_KEY` | *(optional, unset)* | Enables the IndicTrans2-vs-Google-Translate benchmark comparison; without it, that comparison is honestly reported as unavailable |

**Frontend** (`frontend/.env`, see `frontend/.env.example`):

| Variable | Default | Purpose |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000/api/v1` | Base URL the frontend calls |

## API reference

All endpoints are mounted under `/api/v1`. Full interactive documentation (request/response schemas, try-it-out) is served by FastAPI at **`http://localhost:8000/docs`** (Swagger UI) and **`/redoc`**.

| Module | Method | Path | Description |
|---|---|---|---|
| Health | GET | `/health` | Liveness + MongoDB connectivity check |
| Languages | GET | `/languages` | List of supported languages |
| Translation | POST | `/detect-language` | Detect the language of a piece of text |
| Translation | POST | `/translate` | Translate one piece of text |
| Translation | POST | `/translate/batch` | Translate a list of texts in one request |
| Translation | POST | `/translate/analyze` | Confidence score, alternatives, back-translation similarity |
| Translation | POST | `/warmup` | Eagerly load all three model directions |
| Speech | POST | `/speech/transcribe` | Speech-to-text only (Whisper) |
| Speech | POST | `/speech/translate` | Full pipeline: audio in, translated audio out |
| Speech | POST | `/speech/synthesize` | Text-to-speech only |
| Vision | GET | `/vision/supported-languages` | Languages EasyOCR can read |
| Vision | POST | `/vision/ocr` | Extract text from an image |
| Vision | POST | `/vision/translate-image` | OCR an image, then translate the text |
| Documents | POST | `/documents/translate` | Upload a PDF/DOCX/TXT, get a translated one back |
| Analytics | GET | `/analytics/summary` | Live translation usage metrics |
| Benchmark | POST | `/benchmark/performance` | Latency/memory/CPU benchmark |
| Benchmark | POST | `/benchmark/compare` | IndicTrans2 vs Google Translate (needs `GOOGLE_TRANSLATE_API_KEY`) |

```bash
curl -X POST http://localhost:8000/api/v1/translate \
  -H "Content-Type: application/json" \
  -d '{"source_language": "bn", "target_language": "ta", "text": "তুমি কেমন আছো?"}'
```
```json
{
  "success": true,
  "translated_text": "நீங்கள் எப்படி இருக்கிறீர்கள்?",
  "source_language": "bn",
  "target_language": "ta",
  "processing_time_ms": 612,
  "model": "IndicTrans2",
  "cache_hit": false
}
```

Errors are returned as `{"detail": "..."}`: `400` for an unsupported language code, `422` for empty/invalid input, `429` if the rate limit is exceeded, `503` if a model fails to load.

## Testing

```bash
cd backend
.venv/Scripts/activate
pytest -q
```

Every module (`translation`, `speech`, `vision`, `documents`, `analytics`, `benchmark`) has its own test directory under `backend/tests/`, covering services, pipelines, and API routes with FastAPI's `TestClient`. Route and service tests substitute a fake service/mocked inference function for the actual ML models so `pytest` stays fast and doesn't require a GPU or multi-hundred-MB downloads — model-quality is verified by making real requests against a running server.

## Troubleshooting

- **`ffmpeg` not found (speech transcription fails)** — install it (`winget install Gyan.FFmpeg` on Windows, `apt install ffmpeg` / `brew install ffmpeg` elsewhere) and make sure it's on `PATH`. The Docker image installs it automatically.
- **403 / gated repo error loading IndicTrans2** — you haven't clicked "Agree and access repository" on all three model pages, or `HF_TOKEN` isn't set/is invalid.
- **MongoDB connection errors in the logs** — the app degrades gracefully (translation still works), but `/health` and any future persistence features need a reachable `MONGODB_URI`. Run `docker compose up mongo` or point at Atlas.
- **CPU vs GPU** — set `TRANSLATION_DEVICE=cpu` explicitly if you have a GPU but want to force CPU inference (e.g. to match production), or `cuda` to force GPU.
- **Analyze endpoint (`/translate/analyze`) occasionally returns a 500 with a timeout message** — this is a known, bounded issue in a third-party post-processing library (see Known limitations below); the response is deliberately time-boxed rather than hanging, and every other translation endpoint is unaffected.

## Known limitations

- **`/translate/analyze` timeout bug** — generating alternative translations can trigger a deterministic hang inside `IndicTransToolkit`'s post-processing (traced to `indic_nlp_library`'s transliterator on certain decoded text). This is bounded by an internal timeout so the server never hangs — the endpoint returns a clear error instead — but it means this specific endpoint has a real, non-zero failure rate on some inputs. Core `/translate` and `/translate/batch` do not use this code path and are unaffected.
- **Blocking event loop** — translation/speech/OCR inference is synchronous CPU work called directly from `async def` route handlers, so one long-running request can delay other requests on the same process. Acceptable for a single-user/demo deployment; a production multi-user deployment should move inference calls to a thread pool (`run_in_threadpool`) or a background worker queue.
- **OCR language coverage** — EasyOCR only supports 7 of the 11 target languages as an OCR *source* (see Speech, OCR, and document modules above).
- **PDF font (documents module)** — Indic-script PDF generation registers a Windows system font (`Nirmala.ttc`); a Linux/macOS production deployment needs an equivalent Indic-script TTF supplied and registered in `app/documents/config.py`.
- **No server-side history/auth** — translation history and favorites live in browser `localStorage` only; there's no user accounts or cross-device sync.

## License

MIT — see [LICENSE](LICENSE).
