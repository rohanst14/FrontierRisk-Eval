.PHONY: test lint reproduce check

test:
	python -m pytest -q

lint:
	ruff check src scripts tests

check:
	python scripts/check_repository.py

reproduce:
	python scripts/reproduce.py
