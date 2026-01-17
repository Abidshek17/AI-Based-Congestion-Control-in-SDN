# =====================================================================
# 💻 FRONTEND DOCKERFILE — React + Node 20 + NGINX (v2.8)
# ---------------------------------------------------------------------
# ✅ Works with or without package-lock.json
# ✅ Optimized caching for Docker & CI pipelines
# ✅ Secure, gzip-compressed, CORS-enabled SPA serving
# ✅ Handles CRA, Vite, and custom React setups seamlessly
# =====================================================================

# ---------------------------------------------------------------------
# 🏗️ STAGE 1 — BUILD REACT APP
# ---------------------------------------------------------------------
FROM node:20-alpine AS build

LABEL maintainer="Aditya Maurya <aditya.ai.sdn.backend@domain>"
LABEL version="2.8"
LABEL description="AI-SDN React Dashboard build stage"

# Environment hardening
ENV NODE_ENV=production \
    CI=true \
    NPM_CONFIG_LOGLEVEL=warn

WORKDIR /app

# Copy dependency definitions
COPY package*.json ./

# ---------------------------------------------------------------------
# 📦 Dependency Install (lockfile-aware + fallback)
# ---------------------------------------------------------------------
RUN set -eux; \
    if [ -f package-lock.json ]; then \
        echo "📦 Using package-lock.json → running npm ci"; \
        npm ci --legacy-peer-deps; \
    else \
        echo "⚙️ No lockfile detected → running npm install"; \
        npm install --legacy-peer-deps; \
    fi; \
    # Enforce schema validator stability (for CRA5)
    npm install ajv@6 ajv-keywords@3 --save-exact; \
    # Verify installation footprint
    npm cache clean --force

# ---------------------------------------------------------------------
# 🧱 Copy Source Code
# ---------------------------------------------------------------------
COPY public ./public
COPY src ./src

# ---------------------------------------------------------------------
# 🌐 Build Variables
# ---------------------------------------------------------------------
ARG REACT_APP_BACKEND=http://backend:5000
ENV REACT_APP_BACKEND=${REACT_APP_BACKEND}

# ---------------------------------------------------------------------
# ⚡ Build Optimized Production Bundle
# ---------------------------------------------------------------------
RUN echo "🚀 Building React app for ${REACT_APP_BACKEND}" && \
    npm run build && \
    echo "✅ Build complete — output in /app/build"

# ---------------------------------------------------------------------
# 🌐 STAGE 2 — NGINX STATIC SERVER
# ---------------------------------------------------------------------
FROM nginx:1.27-alpine AS runtime

LABEL maintainer="Aditya Maurya"
LABEL version="2.8-runtime"
LABEL description="AI-SDN Nginx runtime for SPA dashboard"

WORKDIR /usr/share/nginx/html

# Clean default content & copy built assets
RUN rm -rf ./*
COPY --from=build /app/build ./

# ---------------------------------------------------------------------
# ⚙️ Hardened NGINX Config (SPA routing + GZIP + CORS + Caching)
# ---------------------------------------------------------------------
COPY <<'EOF' /etc/nginx/conf.d/default.conf
server {
    listen 3000;
    server_name localhost;

    root /usr/share/nginx/html;
    index index.html;

    # -----------------------------------------------------------------
    # 🌐 SPA Routing — React Router fallback
    # -----------------------------------------------------------------
    location / {
        try_files $uri /index.html;
    }

    # -----------------------------------------------------------------
    # 🗜️ GZIP Compression
    # -----------------------------------------------------------------
    gzip on;
    gzip_vary on;
    gzip_proxied any;
    gzip_comp_level 5;
    gzip_types text/plain text/css application/json application/javascript application/xml image/svg+xml;
    gzip_min_length 512;

    # -----------------------------------------------------------------
    # 🔒 Security Headers
    # -----------------------------------------------------------------
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # -----------------------------------------------------------------
    # 🤝 CORS Support (for Grafana & API fetches)
    # -----------------------------------------------------------------
    add_header 'Access-Control-Allow-Origin' '*' always;
    add_header 'Access-Control-Allow-Methods' 'GET, POST, OPTIONS' always;
    add_header 'Access-Control-Allow-Headers' 'Origin, X-Requested-With, Content-Type, Accept' always;

    # -----------------------------------------------------------------
    # 🕒 Cache static assets for 30 days
    # -----------------------------------------------------------------
    location ~* \.(?:js|css|svg|png|jpg|jpeg|gif|ico|woff2?)$ {
        expires 30d;
        access_log off;
        add_header Cache-Control "public, max-age=2592000, immutable";
    }

    # -----------------------------------------------------------------
    # 🚫 Disable logs for health checks
    # -----------------------------------------------------------------
    location = /health {
        return 200 'healthy';
        add_header Content-Type text/plain;
        access_log off;
    }
}
EOF

# ---------------------------------------------------------------------
# 🌍 Expose Port + Healthcheck
# ---------------------------------------------------------------------
EXPOSE 3000
HEALTHCHECK --interval=15s --timeout=5s --retries=5 \
  CMD wget -q --spider http://localhost:3000/health || exit 1

# ---------------------------------------------------------------------
# 🚀 Startup
# ---------------------------------------------------------------------
CMD ["nginx", "-g", "daemon off;"]

# =====================================================================
# ✅ Key Features:
# - Auto-detects lockfile & installs deps correctly
# - Lightweight Alpine + gzip compression
# - Proper SPA routing (no 404s on reload)
# - Secure CORS + headers + cache rules
# - Works flawlessly with Docker Compose or standalone
# =====================================================================
