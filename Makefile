.PHONY: dev down test test-integration test-distributed test-e2e test-chaos test-security benchmark lint build gen-data demo e2e live-up live-ps
dev:
	docker compose up --build
down:
	docker compose down -v
test:
	python -m pytest tests/unit -q
test-integration:
	python -m pytest tests/integration -q
test-distributed:
	ATLAS_LIVE=1 python -m pytest tests/distributed -q
test-e2e:
	ATLAS_LIVE=1 python -m pytest tests/e2e -q
test-chaos:
	python -m pytest tests/chaos -q
test-security:
	python -m pytest tests/security tests/contract -q
benchmark:
	python -m pytest tests/performance -q
lint:
	python -m ruff check services packages cli tests || true
build:
	docker compose build
gen-data:
	python scripts/generate_data.py --out demo_data
live-up:
	docker compose -f docker-compose.prod.yml up -d
live-ps:
	docker compose -f docker-compose.prod.yml ps
demo:
	python scripts/live_demo.py
e2e:
	python scripts/live_e2e.py
topics:
	python scripts/ensure_topics.py
temporal-workflow:
	python scripts/live_temporal_workflow.py
