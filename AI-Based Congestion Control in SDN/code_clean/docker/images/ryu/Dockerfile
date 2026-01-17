# =====================================================================
# 🧠 AI-SDN RYU CONTROLLER DOCKERFILE (v2.7)
# Python 3.9 + Eventlet patched + AI Policy Bridge
# ---------------------------------------------------------------------
# ✅ Stable under WSL2 / slow networks
# ✅ Retries + timeout-safe pip installs
# ✅ Fully compatible with backend v2.7 & compose v2.6
# =====================================================================

FROM python:3.9-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    EVENTLET_NO_GREENDNS=1 \
    PIP_DEFAULT_TIMEOUT=90 \
    PIP_RETRIES=3 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TZ=Asia/Kolkata

WORKDIR /app

# ---------------------------------------------------------------------
# 🧩 System Dependencies
# ---------------------------------------------------------------------
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        git curl wget ca-certificates build-essential net-tools && \
    rm -rf /var/lib/apt/lists/*

# ---------------------------------------------------------------------
# 🧠 Clone and Patch Ryu (safe hook bypass)
# ---------------------------------------------------------------------
RUN set -eux; \
    echo "📦 Cloning Ryu controller repo..."; \
    git clone --depth 1 https://github.com/osrg/ryu.git /tmp/ryu; \
    echo "🩹 Patching /tmp/ryu/ryu/hooks.py ..."; \
    printf 'def save_orig():\n    """Safe stub for legacy setup hook (no-op)."""\n    return None\n\ndef setup_hook(config):\n    """Bypass legacy setuptools/pbr hook safely."""\n    return config\n' > /tmp/ryu/ryu/hooks.py; \
    echo "✅ Installing Ryu with retries..."; \
    pip install --no-cache-dir --retries=3 --timeout=90 /tmp/ryu || \
    (echo '⚠️ Ryu install failed — retrying after 10s...' && sleep 10 && pip install /tmp/ryu); \
    rm -rf /tmp/ryu

# ---------------------------------------------------------------------
# 📦 Additional Dependencies (AI bridge, REST, eventlet fixes)
# ---------------------------------------------------------------------
COPY requirements.txt ./

RUN pip install --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt || \
    (echo "⚠️ Retry pip install..." && sleep 5 && pip install --no-cache-dir -r requirements.txt)

# ---------------------------------------------------------------------
# 🧩 Copy Ryu Controller Source
# ---------------------------------------------------------------------
COPY . /app

# ---------------------------------------------------------------------
# ⚙️ EntryPoint
# ---------------------------------------------------------------------
EXPOSE 6633 6653

HEALTHCHECK --interval=15s --timeout=5s --start-period=30s --retries=5 \
  CMD pgrep -f "ryu.cmd.manager" >/dev/null || exit 1

ENTRYPOINT ["/bin/bash", "-lc"]
CMD ["ryu-manager", "--verbose", "--observe-links", "--ofp-tcp-listen-port", "6633", "controller.py"]

# ---------------------------------------------------------------------
# ✅ Notes:
# - Handles PyPI slowdowns with retries & long timeouts
# - Compatible with backend v2.7
# - Rebuild safe (idempotent Ryu patch)
# - Uses Python 3.9 for Ryu stability
# =====================================================================

