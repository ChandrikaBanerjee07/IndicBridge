# Deploying IndicBridge: Vercel (frontend) + Hugging Face Docker Space (backend)

This document is the deployment procedure for turning the local IndicBridge
monorepo into a public site: a React frontend on Vercel talking to a FastAPI
backend running as a Hugging Face Docker Space.

## Why a separate Space repo instead of pointing at GitHub directly

A Hugging Face Docker Space is its own git remote (`huggingface.co/spaces/...`),
and its `Dockerfile` must live at that repo's root. This project's backend
lives in `backend/`, a subdirectory of the IndicBridge monorepo, so the Space
repo's root needs to contain what's currently inside `backend/` — not the
whole monorepo. `deploy/huggingface/push-to-space.sh` automates exactly that
copy into a throwaway staging directory and pushes it to the Space; nothing
gets duplicated inside the GitHub repository itself. The GitHub repo remains
the single source of truth; the Space is just a deploy target you re-push to
whenever `backend/` changes.

## Step 1 — Create the Hugging Face Space

1. Go to <https://huggingface.co/new-space>.
2. Owner: your account. Space name: e.g. `indicbridge-backend`.
3. **SDK: Docker.** Template: blank.
4. Visibility: Public (or Private if you'd rather keep the API private and
   only let your Vercel frontend call it — either works for this project).
5. Hardware: the free CPU tier is enough to run this project (it is CPU-only
   already; see `TRANSLATION_DEVICE=auto` in `backend/.env.example`, which
   resolves to CPU when no CUDA device is present).
6. Click **Create Space**. Do not upload anything through the web UI yet —
   the push script populates it.

## Step 2 — Push the backend to the Space

From the repository root, with `git` installed and Docker not required for
this step:

```bash
bash deploy/huggingface/push-to-space.sh https://huggingface.co/spaces/<your-username>/indicbridge-backend
```

You'll be prompted for HF credentials on push: username = your HF username,
password = a Hugging Face **access token with write permission**
(create one at <https://huggingface.co/settings/tokens> if you don't already
have one — this is separate from the `HF_TOKEN` model-access secret below,
though it can be the same token if it has both `read` and `write` scope).

## Step 3 — Add Space Secrets and Variables

In the Space's **Settings → Repository secrets / Variables**, add:

**Secrets** (hidden, never shown in logs or the UI after saving):
| Name | Value |
|---|---|
| `HF_TOKEN` | A Hugging Face **read** token from an account that has clicked "Agree and access repository" on all three gated `ai4bharat/indictrans2-*` model pages. This is what `TranslationSettings.hf_token` (in `backend/app/translation/config.py`) reads via the `HF_TOKEN` env var — no code change needed, it already reads from the environment. |
| `GOOGLE_TRANSLATE_API_KEY` | Optional. Only needed for the benchmark module's IndicTrans2-vs-Google-Translate comparison; leave unset to have that comparison reported as unavailable rather than faked. |
| `MONGODB_URI` | Optional. Only used for `/health`'s MongoDB status field; every translation/speech/OCR/document feature works without it. Point this at a MongoDB Atlas free-tier connection string if you want it to report healthy; otherwise leave unset and it reports as a non-blocking "unhealthy" field. |

**Variables** (plain, visible — fine for non-secret config):
| Name | Value |
|---|---|
| `CORS_ORIGINS` | Your Vercel production URL, e.g. `https://your-project.vercel.app` (see Step 5 — you won't know this until after the first Vercel deploy). Comma-separate multiple origins if you also want to allow a Vercel preview-deployment URL. |
| `MONGODB_DB_NAME` | `indicbridge` (only relevant if `MONGODB_URI` is set) |
| `LOG_LEVEL` | `INFO` |
| `LOG_FORMAT` | `json` |

Never put any of the above directly into `Dockerfile`, code, or a committed
file — Space Secrets are injected as environment variables at container
runtime only.

## Step 4 — Watch the build

The Space rebuilds automatically after the push in Step 2. Open the Space's
**Logs** tab. First build: several minutes to install `torch`/`transformers`/
`easyocr`/`openai-whisper`. First *request* against a given translation
direction/model additionally downloads that model from Hugging Face Hub
(gated repos require the `HF_TOKEN` secret from Step 3), which is why the
health endpoint is designed to respond immediately regardless of model-load
state (`models_loaded` starts at `0` and increments as each direction is
first used) rather than blocking startup.

Once running, the Space URL is:
```
https://<your-username>-indicbridge-backend.hf.space
```
Verify with:
```
https://<your-username>-indicbridge-backend.hf.space/api/v1/health
```

## Step 5 — Deploy the frontend to Vercel

See the root `README.md`'s deployment section for the exact Vercel project
settings (Root Directory, Build Command, Output Directory, Environment
Variables). In short: `VITE_API_BASE_URL` must be set to
`https://<your-username>-indicbridge-backend.hf.space/api/v1` (note the
`/api/v1` suffix — the backend's `API_V1_PREFIX`).

## Step 6 — Close the loop on CORS

After Vercel gives you the production URL (e.g.
`https://indicbridge.vercel.app`), go back to the Space's Variables and set:
```
CORS_ORIGINS=https://indicbridge.vercel.app
```
(comma-separate additional origins, e.g. a custom domain, if you add one
later). The Space restarts automatically when a Variable changes.

## Deploy order

1. Create and populate the Hugging Face Space (Steps 1–2).
2. Add Secrets/Variables and confirm `/health` responds (Steps 3–4).
3. Deploy the frontend to Vercel with `VITE_API_BASE_URL` pointing at the
   Space (Step 5).
4. Update `CORS_ORIGINS` on the Space with the real Vercel URL (Step 6).

Frontend-before-backend doesn't work (there's nothing to call yet); backend
without the final CORS update works for direct API calls (e.g. `/docs`) but
the deployed frontend's browser requests will be blocked by CORS until Step 6.

## Known limitations of this deployment target

- **Free-tier CPU inference.** Translation/speech/OCR run on CPU on the free
  Space tier, same as local development — no code path here assumes GPU, but
  expect multi-second latency per request (consistent with the ~2.5s average
  measured locally in the project's own reliability testing), and CPU
  contention under concurrent load is bounded by the existing pipeline lock
  (see `app/translation/process_isolation.py`), not eliminated.
- **Non-persistent model storage on the free tier.** Free Hugging Face Spaces
  do not guarantee persistent disk across restarts/sleep. Downloaded
  IndicTrans2/Whisper/MMS-TTS/EasyOCR weights (multiple GB combined) are
  re-downloaded on a cold start unless you attach a paid persistent storage
  volume to the Space. This means the *first* request after any restart is
  significantly slower than steady-state.
- **Sleeping Spaces.** Free CPU Spaces sleep after a period of inactivity and
  cold-start on the next request, compounding the model re-download above.
- **~2.7–2.8 GB RAM after all three IndicTrans2 models load**, plus whatever
  Whisper/EasyOCR/MMS-TTS add on top when those features are used — confirm
  the selected Space hardware tier's memory limit comfortably exceeds this.
