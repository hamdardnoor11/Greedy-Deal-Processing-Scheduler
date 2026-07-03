.PHONY: run test

PYTHON ?= python3

run:
	$(PYTHON) src/main.py

test:
	$(PYTHON) -m unittest discover tests
