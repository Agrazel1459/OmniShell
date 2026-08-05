.PHONY: install install-dev lint format typecheck test cov build clean docker

install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"
	pre-commit install

lint:
	ruff check omnishell tests

format:
	ruff format omnishell tests

typecheck:
	mypy omnishell

test:
	pytest

cov:
	pytest --cov=omnishell --cov-report=html

build:
	python -m build

docker:
	docker build -t omnishell:latest -f docker/Dockerfile .

clean:
	rm -rf build dist *.egg-info .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
