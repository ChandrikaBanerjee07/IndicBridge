FROM python:3.11-slim

WORKDIR /app

# ffmpeg is required by Whisper (app/speech) to decode uploaded audio formats.
# fonts-noto-core provides Devanagari/Tamil/Telugu/Kannada/Bengali/etc. glyph
# coverage so translated PDFs (app/documents) render Indic scripts correctly
# instead of falling back to the Latin-only Helvetica font.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg fonts-noto-core \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
# --extra-index-url pulls the CPU-only torch/torchvision wheels (much smaller
# than the default CUDA-enabled build); this image runs inference on CPU.
RUN pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt

COPY app ./app

# Runs as a non-root user rather than the container default (root), per
# Hugging Face Spaces' recommended Docker setup and general public-deployment
# hardening. This user must own /app so the translation/speech/vision cache
# directories under app/models/... (created lazily at runtime via
# Path.mkdir(parents=True, exist_ok=True) in each module's config.py) can
# actually be written — HF_TOKEN-authenticated model downloads land there.
RUN useradd --create-home --uid 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Hugging Face Docker Spaces route external traffic to the port declared as
# `app_port` in the Space's README.md metadata (see deploy/huggingface/); it
# does not have to be 7860, but whatever is declared there must match this
# EXPOSE/--port pair. Kept at 8000 so it matches docker-compose.yml and local
# `uvicorn --port 8000` usage without any environment-specific branching.
EXPOSE 8000

# Binds 0.0.0.0 (not 127.0.0.1) so the port is reachable from outside the
# container — required by both Hugging Face Spaces and any other host-network
# deployment target.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
