# Production image for the Document Assistant (used by Render; works on any container host).
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app
COPY sql ./sql

# run as an unprivileged user
RUN useradd --create-home appuser
USER appuser

# Render sets $PORT. --proxy-headers: read the real client IP behind Render's proxy (rate limit).
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]
