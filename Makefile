SYS_PYTHON ?= python3
VENV ?= .venv
VENV_BIN ?= $(VENV)/bin
PYTHON ?= $(VENV_BIN)/python
PIP ?= $(VENV_BIN)/pip
FLASK ?= $(VENV_BIN)/flask
PYTEST ?= $(VENV_BIN)/pytest
COMPOSE ?= docker compose -f infrastructure/postgres/docker-compose.yml

.PHONY: install run test db-up db-down liquibase liquibase-validate fmt

install:
	$(SYS_PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip && $(PIP) install -r requirements.txt

run:
	FLASK_APP=manage.py FLASK_ENV=development $(FLASK) run --debug

test:
	$(PYTEST) --cov=app --cov-report=term-missing

db-up:
	$(COMPOSE) up -d

db-down:
	$(COMPOSE) down -v

liquibase:
	$(PYTHON) scripts/liquibase_runner.py --action update

liquibase-validate:
	$(PYTHON) scripts/liquibase_runner.py --action status
