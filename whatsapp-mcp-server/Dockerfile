# syntax=docker/dockerfile:1
FROM python:3.12-slim-bookworm

WORKDIR /app

# Install system dependencies: ffmpeg for voice note conversion, ca-certificates
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    ca-certificates \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv package manager
RUN pip install --no-cache-dir uv

# Copy dependencies definitions
COPY pyproject.toml uv.lock ./

# Install project dependencies
RUN uv sync --frozen --no-dev

# Copy application source
COPY . .

ENV PYTHONUNBUFFERED=1
ENV WHATSAPP_MCP_TRANSPORT=sse
ENV WHATSAPP_MCP_HOST=0.0.0.0
ENV WHATSAPP_MCP_PORT=8000
ENV WHATSAPP_API_URL=http://whatsapp-bridge:8080/api
ENV WHATSAPP_DB_PATH=/app/store/messages.db
ENV WHATSMEOW_DB_PATH=/app/store/whatsapp.db

EXPOSE 8000

CMD ["uv", "run", "main.py"]
