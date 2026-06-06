COMPOSE := docker compose
WORKER  := $(COMPOSE) run --rm worker

.PHONY: help build build-data validate run run-live test export dashboard dashboard-dev clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN{FS=":.*?## "}{printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

build: ## Build the worker image (melt + ffmpeg + python)
	$(COMPOSE) build worker

build-data: build ## Compile + render every candidate -> golden fingerprints, manifests, web assets
	$(WORKER) mltforge build

validate: build ## Validate every task.json
	$(WORKER) mltforge validate

run: build ## Offline: grade recorded fingerprints -> results/results.json
	$(WORKER) mltforge run --offline --check

run-live: build ## Live: compile + render every candidate with melt and grade
	$(WORKER) mltforge run --live --check

test: build ## Run the test suite
	$(WORKER) pytest

export: build ## Export AI-training data (dataset/)
	$(WORKER) mltforge export

dashboard: ## Build the static dashboard
	@mkdir -p dashboard/public/assets && cp results/results.json dashboard/public/results.json
	@cp -f assets/* dashboard/public/assets/ 2>/dev/null || true
	cd dashboard && npm install && npm run build
	@echo "Static site in dashboard/out/"

dashboard-dev: ## Dashboard in dev mode
	@mkdir -p dashboard/public/assets && cp results/results.json dashboard/public/results.json
	@cp -f assets/* dashboard/public/assets/ 2>/dev/null || true
	cd dashboard && npm install && npm run dev

clean: ## Remove generated artifacts
	rm -rf results/run-* dashboard/.next dashboard/out dashboard/public/results.json dashboard/public/assets
