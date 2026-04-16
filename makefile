# ── Development ──────────────────────────────────────
dev:
	uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

worker:
	uv run celery -A app.celery_app worker --loglevel=info

flower:
	uv run celery -A app.celery_app flower --port=5555

# ── Production ───────────────────────────────────────
prod:
	uv run uvicorn app.main:app \
		--host 0.0.0.0 \
		--port 8000 \
		--workers 4 \
		--worker-class uvicorn.workers.UvicornWorker \
		--timeout-keep-alive 30 \
		--access-log \
		--log-level info

prod-worker:
	uv run celery -A app.celery_app worker \
		--loglevel=info \
		--concurrency=4 \
		--max-tasks-per-child=1000

# ── Database ─────────────────────────────────────────
migrate:
	uv run alembic revision --autogenerate -m "$(msg)"

upgrade:
	uv run alembic upgrade head

downgrade:
	uv run alembic downgrade -1

# ── Testing ──────────────────────────────────────────
test:
	uv run pytest -v

test-cov:
	uv run pytest -v --cov=app --cov-report=term-missing

# ── Utilities ────────────────────────────────────────
lint:
	uv run ruff check app/

format:
	uv run ruff format app/