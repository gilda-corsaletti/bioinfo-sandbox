PYTHON := .venv/bin/python
PIP := .venv/bin/pip
RUFF := .venv/bin/ruff
MYPY := .venv/bin/mypy
PYTEST := .venv/bin/pytest

.PHONY: help install lint format format-check typecheck test check

help:
	@echo "Available targets :"
	@echo "  make install       Install the package and development tools"
	@echo "  make lint          Run `ruff check`"
	@echo "  make format        Format the code with `ruff format`"
	@echo "  make format-check  Check the formatting with `diff`"
	@echo "  make typecheck     Run `mypy`"
	@echo "  make test          Run `pytest` with code coverage"
	@echo "  make check         Run the entire CI pipeline locally"

install:
	$(PIP) install -e ".[dev]"

lint:
	$(RUFF) check .

format:
	$(RUFF) format .

format-check:
	$(RUFF) format --check --diff .

typecheck:
	$(MYPY)

test:
	$(PYTEST) -v --cov

check: lint format-check typecheck test
