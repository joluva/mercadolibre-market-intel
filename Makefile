up:
	docker compose up -d --build
down:
	docker compose down
logs:
	docker compose logs -f collector
collect:
	docker compose run --rm collector mlmarket run
psql:
	docker compose exec db psql -U $${POSTGRES_USER:-mlmarket} -d $${POSTGRES_DB:-mlmarket}
test:
	pytest -q
lint:
	ruff check src tests
