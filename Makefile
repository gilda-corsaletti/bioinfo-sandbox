# Makefile

ifeq ($(wildcard .venv/bin/python),)
BIN :=
else
BIN := .venv/bin/
endif

PYTHON ?= $(BIN)python
PIP ?= $(BIN)pip
RUFF ?= $(BIN)ruff
MYPY ?= $(BIN)mypy
PYTEST ?= $(BIN)pytest
PIP_LICENSES ?= $(BIN)pip-licenses


.PHONY: help install lint format format-check typecheck test check

help:
	@echo "Available targets :"
	@echo "  make install       Install the package and development tools"
	@echo "  make license-check Run `pip-licenses`"
	@echo "  make lint          Run `ruff check`"
	@echo "  make lint-fix      Run `ruff check` with `fix`"
	@echo "  make format        Format the code with `ruff format`"
	@echo "  make format-check  Check the formatting with `diff`"
	@echo "  make typecheck     Run `mypy`"
	@echo "  make test          Run `pytest` with code coverage"
	@echo "  make check         Run the entire CI pipeline locally"

install:
	$(PIP) install -e ".[dev]"

licenses-check:
	$(PIP_LICENSES) --from=mixed --fail-on="GPL;GPLv2;GPLv3;GNU General Public License;AGPL;AGPLv3;SSPL"

lint:
	$(RUFF) check .

lint-fix:
	$(RUFF) check --fix

format:
	$(RUFF) format .

format-check:
	$(RUFF) format --check --diff .

typecheck:
	$(MYPY)

test:
	$(PYTEST) -v --cov

check: licenses-check lint format-check typecheck test
