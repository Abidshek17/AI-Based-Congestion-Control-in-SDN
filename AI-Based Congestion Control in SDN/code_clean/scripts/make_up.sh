#!/usr/bin/env bash
set -Eeuo pipefail

# -------------------------------------------------------------------
# AI-SDN stack launcher
# Flags:
#   --fresh       : prune old containers/volumes/images before build
#   --no-cache    : build images without cache
#   --pull        : pull base images before build
#   --logs        : show backend logs after start
#   --down        : stop & remove the stack (no up)
# -------------------------------------------------------------------

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
COMPOSE_DIR="$ROOT_DIR/code_clean/docker"
cd "$COMPOSE_DIR"

NC='\033[0m'; GRN='\033[0;32m'; YEL='\033[0;33m'; RED='\033[0;31m'; BLU='\033[0;34m'

NO_CACHE=false
PULL=false
FRESH=false
SHOW_LOGS=false
DO_DOWN=false

for arg in "$@"; do
  case "$arg" in
    --no-cache) NO_CACHE=true ;;
    --pull)     PULL=true ;;
    --fresh)    FRESH=true ;;
    --logs)     SHOW_LOGS=true ;;
    --down)     DO_DOWN=true ;;
    -h|--help)
      cat <<EOF
Usage: $(basename "$0") [--fresh] [--no-cache] [--pull] [--logs] [--down]
EOF
      exit 0
      ;;
    *) echo -e "${YEL}Ignoring unknown flag:${NC} $arg" ;;
  esac
done

trap 'echo -e "'$RED'❌ Error. See output above.'$NC'"' ERR

if $DO_DOWN; then
  echo -e "${BLU}⏹  Bringing stack down…${NC}"
  docker compose down -v || true
  echo -e "${GRN}🧹 Stack stopped & volumes removed.${NC}"
  exit 0
fi

if $FRESH; then
  echo -e "${BLU}🧽 Pruning old Docker resources (containers, images, networks, volumes)…${NC}"
  docker system prune -af --volumes || true
fi

BUILD_OPTS=()
$NO_CACHE && BUILD_OPTS+=(--no-cache)
$PULL && BUILD_OPTS+=(--pull)

echo -e "${BLU}🔧 Building images${NC} ${YEL}${BUILD_OPTS[*]:-}(if any)${NC}"
docker compose build "${BUILD_OPTS[@]}"

echo -e "${BLU}🚀 Starting stack (detached)…${NC}"
docker compose up -d

# --- Wait for backend health (if healthcheck exists) or basic TCP check ---
echo -e "${BLU}⏳ Waiting for backend to be ready…${NC}"
for i in {1..40}; do
  # Prefer health status if defined
  health=$(docker compose ps --format json 2>/dev/null | jq -r '.[] | select(.Service=="backend") | .Health' 2>/dev/null || echo "")
  if [[ "$health" == "healthy" ]]; then break; fi
  # Fallback: simple HTTP/port probe
  if curl -fsS http://localhost:5000/health >/dev/null 2>&1 || curl -fsS http://localhost:5000/ >/dev/null 2>&1; then
    break
  fi
  sleep 1
  [[ $i -eq 40 ]] && echo -e "${YEL}⚠️  Backend health not confirmed (continuing anyway).${NC}"
done

echo -e "${GRN}🔥 Stack running!${NC}"
echo -e "${GRN}✅ Backend  :${NC} http://localhost:5000"
echo -e "${GRN}✅ Frontend :${NC} http://localhost:3000"
echo -e "${GRN}✅ Grafana  :${NC} http://localhost:3001"
echo -e "${GRN}✅ Prometheus:${NC} http://localhost:9090"

if $SHOW_LOGS; then
  echo -e "${BLU}📜 Backend logs (tailing; Ctrl+C to exit)…${NC}"
  docker compose logs -f --tail=200 backend
fi
