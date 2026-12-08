.PHONY: setup test api frontend docker-up migrate

setup:
	python3 -m venv backend/.venv
	backend/.venv/bin/pip install -r backend/requirements.txt
	cd frontend && npm install

test:
	backend/.venv/bin/pytest -q backend/tests
	cd frontend && npm run lint

e2e:
	cd frontend && npx playwright install chromium && npm run test:e2e

api:
	backend/.venv/bin/uvicorn app.main:app --app-dir backend --reload

frontend:
	cd frontend && npm run dev

migrate:
	backend/.venv/bin/alembic -c backend/alembic.ini upgrade head

docker-up:
	docker compose up --build
