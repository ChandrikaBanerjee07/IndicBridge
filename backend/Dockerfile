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

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
