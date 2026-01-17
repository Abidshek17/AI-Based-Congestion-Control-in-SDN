# =====================================================================
# 💡 AI-SDN Project — Smart Makefile for Docker Orchestration (WSL2 Ready)
# Includes: Cleanup + Build + Health Check + Auto Startup
# =====================================================================

COMPOSE_FILE = ./docker/docker-compose.yml

# 🎨 Color setup
GREEN  = \033[1;32m
YELLOW = \033[1;33m
RED    = \033[1;31m
BLUE   = \033[1;34m
RESET  = \033[0m

# =====================================================================
# 🧹 Cleanup
# =====================================================================
.PHONY: clean
clean:
	@echo "$(YELLOW)🧹 Cleaning Docker environment...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) down -v --remove-orphans || true
	@docker system prune -a --volumes -f || true
	@echo "$(GREEN)✅ Cleanup complete.$(RESET)"

# =====================================================================
# 🏗️ Build
# =====================================================================
.PHONY: build
build:
	@echo "$(BLUE)🏗️ Building all Docker images...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) build --no-cache
	@echo "$(GREEN)✅ All images built successfully.$(RESET)"

# =====================================================================
# 🧠 Smart Health Check
# =====================================================================
.PHONY: healthcheck
healthcheck:
	@echo "$(YELLOW)🩺 Running Smart Health Checks for Ryu and Backend...$(RESET)"
	@RETRIES=12; \
	while [ $$RETRIES -gt 0 ]; do \
		RYU_HEALTH=$$(docker inspect -f '{{.State.Health.Status}}' docker-ryu 2>/dev/null || echo "unknown"); \
		BACK_HEALTH=$$(docker inspect -f '{{.State.Health.Status}}' docker-backend 2>/dev/null || echo "unknown"); \
		if [ "$$RYU_HEALTH" = "healthy" ] && [ "$$BACK_HEALTH" = "healthy" ]; then \
			echo "$(GREEN)✅ Ryu and Backend are healthy!$(RESET)"; \
			exit 0; \
		else \
			echo "$(BLUE)⏳ Waiting for services... (Ryu: $$RYU_HEALTH | Backend: $$BACK_HEALTH)$(RESET)"; \
			sleep 5; \
			RETRIES=$$((RETRIES - 1)); \
		fi; \
	done; \
	echo "$(RED)❌ Health check failed: Ryu or Backend did not become healthy.$(RESET)"; \
	docker ps; exit 1

# =====================================================================
# 🚀 Start Services
# =====================================================================
.PHONY: up
up: clean build
	@echo "$(YELLOW)🌐 Starting all AI-SDN services...$(RESET)"
	@sed -i '/credsStore/d' ~/.docker/config.json 2>/dev/null || true
	@docker compose -f $(COMPOSE_FILE) up -d --remove-orphans
	@echo "$(BLUE)⏳ Checking service health...$(RESET)"
	@$(MAKE) healthcheck
	@docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
	@echo "$(GREEN)🎯 All services started and verified successfully.$(RESET)"

.PHONY: up-fast
up-fast:
	@echo "$(BLUE)⚡ Starting services without rebuild...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) up -d
	@$(MAKE) healthcheck

# =====================================================================
# 🧩 Stop + Restart
# =====================================================================
.PHONY: down
down:
	@echo "$(RED)🛑 Stopping all containers...$(RESET)"
	@docker compose -f $(COMPOSE_FILE) down -v --remove-orphans
	@echo "$(GREEN)✅ All containers stopped.$(RESET)"

.PHONY: restart
restart: down up-fast
	@echo "$(GREEN)♻️ Restarted all services successfully.$(RESET)"

# =====================================================================
# 📜 Logs & Debugging
# =====================================================================
.PHONY: logs
logs:
	@echo "$(YELLOW)📜 Tailing all logs... (Ctrl+C to stop)$(RESET)"
	@docker compose -f $(COMPOSE_FILE) logs -f --tail=50

.PHONY: logs-ryu
logs-ryu:
	@echo "$(BLUE)📡 Ryu controller logs:$(RESET)"
	@docker compose -f $(COMPOSE_FILE) logs -f ryu

.PHONY: logs-backend
logs-backend:
	@echo "$(BLUE)🧠 Backend logs:$(RESET)"
	@docker compose -f $(COMPOSE_FILE) logs -f backend

.PHONY: status
status:
	@echo "$(BLUE)🔍 Service Status:$(RESET)"
	@docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# =====================================================================
# 🧠 Container Shell Access
# =====================================================================
.PHONY: exec-ryu
exec-ryu:
	@echo "$(YELLOW)🐍 Entering Ryu container shell...$(RESET)"
	@docker exec -it docker-ryu /bin/bash

.PHONY: exec-backend
exec-backend:
	@echo "$(YELLOW)🧩 Entering Backend container shell...$(RESET)"
	@docker exec -it docker-backend /bin/bash
