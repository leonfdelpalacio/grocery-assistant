.PHONY: install dev test lint web up deploy

install:
	cd backend && pip install -e ".[dev]"

dev:
	cd backend && uvicorn grocery_assistant.main:app --reload --host 0.0.0.0 --port 8000

test:
	cd backend && pytest

lint:
	cd backend && ruff check . && ruff format --check .

web:
	cd frontend && python -m http.server 5000

up:
	docker compose up --build

deploy:
	firebase deploy --only hosting
