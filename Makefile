VENV=.venv
PYTHON=$(VENV)/bin/python
PYTEST=$(PYTHON) -m pytest
TY=uv run --frozen --extra dev ty
UVICORN=$(VENV)/bin/uvicorn
RUFF=$(VENV)/bin/ruff
PACKAGE=dddpy
TY_FLAGS=
RUFF_FLAGS=

.PHONY: sync venv install lint typecheck test format dev

sync:
	uv sync --frozen --extra dev

venv:
	uv venv $(VENV) --allow-existing --seed

install: sync

lint: install
	$(RUFF) check . $(RUFF_FLAGS)

typecheck: install
	$(TY) check $(TY_FLAGS)

test: typecheck
	$(PYTEST) -vv 

format: install
	$(RUFF) format

dev: install
	uv run fastapi dev
