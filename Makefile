.PHONY: test lint reproduce

test:
	python -m pytest -q

lint:
	ruff check src scripts tests

reproduce:
	python scripts/reproduce.py
