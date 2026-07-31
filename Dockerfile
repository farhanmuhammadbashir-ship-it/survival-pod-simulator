# ── AUREXIS — production container ───────────────────────────────────────────
# Serves the FastAPI backend + web HUD. Works on any Docker host, Render,
# Fly.io, Railway, Google Cloud Run, or a Hugging Face Docker Space.
#
#   docker build -t aurexis .
#   docker run -p 8000:8000 aurexis      →  http://localhost:8000
#
FROM python:3.12-slim

# small, no bytecode, unbuffered logs
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000

WORKDIR /app

# deps first (better layer caching)
COPY code/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# app
COPY code/ ./code/
WORKDIR /app/code

# hosts that inject $PORT (Render/Cloud Run/HF) override the default
EXPOSE 8000
CMD ["sh", "-c", "uvicorn server:app --host 0.0.0.0 --port ${PORT:-8000}"]
