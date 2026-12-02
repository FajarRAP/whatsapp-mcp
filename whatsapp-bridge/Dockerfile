# syntax=docker/dockerfile:1
FROM golang:1.26-bookworm AS builder

WORKDIR /app

# Ensure gcc and C libraries are available for CGO (sqlite3)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc6-dev \
    && rm -rf /var/lib/apt/lists/*

COPY go.mod go.sum ./
RUN go mod download

COPY . .

# Build the bridge binary with CGO enabled
RUN CGO_ENABLED=1 GOOS=linux go build -ldflags="-s -w" -o whatsapp-bridge .

# Runtime image
FROM debian:bookworm-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /app/whatsapp-bridge /app/whatsapp-bridge

ENV WHATSAPP_BRIDGE_HOST=0.0.0.0
ENV WHATSAPP_BRIDGE_PORT=8080

EXPOSE 8080
VOLUME ["/app/store"]

ENTRYPOINT ["/app/whatsapp-bridge"]
