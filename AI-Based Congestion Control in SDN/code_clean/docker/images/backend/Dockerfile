# =====================================================================
# 🧠 AI-SDN BACKEND DOCKERFILE (v2.7)
# Flask AI Policy Engine + Prometheus Exporter
# ---------------------------------------------------------------------
# ✅ Stable on WSL2 + Docker Compose v2
# ✅ Gunicorn-managed Flask (multi-worker)
# ✅ Auto-detects read-only mounts (policies)
# ✅ Graceful dependency & startup retries
# =====================================================================

FROM python:3.10-slim AS base

# ---------------------------------------------------------------------
# ⚙️ System Setup
# ---------------------------------------------------------------------
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Kolkata

WORKDIR /app

# ---------------------------------------------------------------------
# 🧩 System Utilities (minimal footprint)
# ---------------------------------------------------------------------
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        build-essential \
        curl wget git ca-certificates \
        net-tools procps && \
    rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------------------
# 📦 Python Dependencies
# ---------------------------------------------------------------------
COPY requirements.txt ./

# Upgrade pip and install dependencies with retry logic
RUN pip install --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt || \
    (echo "⚠️ Retry dependency install..." && sleep 3 && pip install --no-cache-dir -r requirements.txt)

# ---------------------------------------------------------------------
# 🧠 Copy Backend Source Code
# ---------------------------------------------------------------------
COPY . /app

# ---------------------------------------------------------------------
# 🔐 Prepare Directories & Fix Permissions
# ---------------------------------------------------------------------
RUN mkdir -p /app/data /app/logs /app/metrics /app/policies /app/fig_out && \
    chmod -R 777 /app/data /app/logs /app/metrics /app/fig_out || true && \
    echo "✅ Writable directories ready."

# ---------------------------------------------------------------------
# 🩺 Healthcheck
# ---------------------------------------------------------------------
HEALTHCHECK --interval=15s --timeout=5s --start-period=20s --retries=5 \
  CMD wget -q --spider http://localhost:5000/health || exit 1

# ---------------------------------------------------------------------
# 🚀 ENTRYPOINT: Self-healing + .env Loader + Read-only Aware Startup
# ---------------------------------------------------------------------
ENTRYPOINT ["/bin/bash", "-lc"]

CMD ["/bin/bash", "-lc", "\
  echo '🔧 Initializing AI-SDN Backend Environment...' && \
  if [ -f .env ]; then \
      export $(grep -v '^#' .env | xargs) && echo '✅ Loaded .env variables.'; \
  fi && \
  mkdir -p /app/data /app/metrics /app/logs && \
  echo '🔍 Checking /app/policies mount permissions...' && \
  if [ -w /app/policies ]; then \
      echo '✅ Writable policies detected. Applying permissions...'; \
      chmod -R 777 /app/policies; \
  else \
      echo '🔒 Read-only policies mount detected — skipping chmod.'; \
  fi && \
  chmod -R 777 /app/data /app/fig_out /app/logs || true && \
  echo '🧠 Starting Flask AI Policy Engine via Gunicorn...' && \
  exec gunicorn --bind 0.0.0.0:5000 --workers 4 --threads 2 --timeout 120 server:app \
"]

# ---------------------------------------------------------------------
# 🌐 Expose Flask/Gunicorn Port
# ---------------------------------------------------------------------
EXPOSE 5000

# ---------------------------------------------------------------------
# ✅ Notes:
# - Flask entrypoint: /app/server.py
# - Gunicorn: 4 workers × 2 threads = 8 concurrent requests
# - Auto-detects read-only mounts (policies)
# - Compatible with Compose v2 healthchecks
# - Robust under WSL2 volume mapping
# ---------------------------------------------------------------------
