---
title: IndicBridge Backend
emoji: 🌉
colorFrom: blue
colorTo: green
sdk: docker
app_port: 8000
pinned: false
---

# IndicBridge Backend (Hugging Face Space)

FastAPI backend for IndicBridge — IndicTrans2 translation, Whisper speech
recognition, Meta MMS-TTS synthesis, EasyOCR image translation, and document
translation.

This Space serves the API only. The web frontend is deployed separately on
Vercel and talks to this Space over HTTPS; see `deploy/huggingface/DEPLOY.md`
in the main [IndicBridge repository](https://github.com/ChandrikaBanerjee07/IndicBridge)
for the full deployment procedure and the exact Secrets/Variables this Space
requires (`HF_TOKEN` is mandatory — the IndicTrans2 models are gated).

API docs are available at `/docs` once the Space is running.
