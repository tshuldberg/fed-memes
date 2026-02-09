PYTHON ?= python3

.PHONY: dev test lint format migrate makemigrations seed verify-storage docker-up docker-down

dev:
	$(PYTHON) manage.py runserver

test:
	pytest --cov=. --cov-report=term-missing

lint:
	ruff check .
	black --check .
	isort --check-only .

format:
	black .
	isort .

migrate:
	$(PYTHON) manage.py migrate

makemigrations:
	$(PYTHON) manage.py makemigrations

seed:
	$(PYTHON) manage.py seed_memes

verify-storage:
	$(PYTHON) manage.py verify_storage

docker-up:
	@if command -v docker-compose >/dev/null 2>&1; then \
		docker-compose up -d; \
	elif command -v docker >/dev/null 2>&1; then \
		docker compose up -d; \
	else \
		echo "Docker not found"; \
		exit 1; \
	fi

docker-down:
	@if command -v docker-compose >/dev/null 2>&1; then \
		docker-compose down; \
	elif command -v docker >/dev/null 2>&1; then \
		docker compose down; \
	else \
		echo "Docker not found"; \
		exit 1; \
	fi
