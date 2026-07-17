SERVICES := user_service account_service pix_service

install:
	@for service in $(SERVICES); do \
		echo "Instalando $$service com Poetry..."; \
		(cd services/$$service && poetry install --no-root) || exit 1; \
	done

up:
	docker compose up --build

down:
	docker compose down

test:
	@for service in $(SERVICES); do \
		echo "Testando $$service..."; \
		(cd services/$$service && poetry run pytest -q) || exit 1; \
	done

coverage:
	@for service in $(SERVICES); do \
		(cd services/$$service && poetry run pytest --cov=app --cov-report=term-missing) || exit 1; \
	done

format:
	@for service in $(SERVICES); do \
		(cd services/$$service && poetry run ruff format .) || exit 1; \
	done

lint:
	@for service in $(SERVICES); do \
		(cd services/$$service && poetry run ruff check .) || exit 1; \
	done
