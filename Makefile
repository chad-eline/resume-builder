SHELL = /bin/bash

help: Makefile
	@echo
	@echo "Choose a command to run:"
	@echo
	@sed -n 's/^##//p' $< | column -t -s ':' |  sed -e 's/^/ /'
	@echo

## clean: Remove all build, test, coverage and Python artifacts
clean:
	find . -name '*.pyc' -exec rm -f {} +
	find . -name '*.pyo' -exec rm -f {} +
	find . -name '*~' -exec rm -f {} +
	find . -name '__pycache__' -exec rm -fr {} +
	find . -name '*log' -exec rm -fr {} +
	rm -rf build/ dist/ *.egg-info src/*.egg-info .eggs/
	rm -rf .coverage htmlcov/ .pytest_cache/

## doc-lint: Run markdownlint on all markdown files in the docs directory
doc-lint:
	prettier --write "**/*.md"
	markdownlint-cli2

## doc-lint-fix: Run markdownlint and attempt to fix any errors
doc-lint-fix:
	prettier --write "**/*.md"
	markdownlint-cli2 *.md "docs/*.md" --fix

## doc-serve: Serve the documentation using mkdocs
doc-serve:
	mkdocs serve

black:
	uv tool install black
	uv run black .

## lint: Format all Python files with black (uses pyproject.toml config)
lint: doc-lint-fix black
	
## py-check-unused-imports: Check for unused imports in the project
py-check-unused-imports:
	uv run -m pylint src/python_template --disable=all --enable=unused-import 2>&1 | head -40

## build: Build the package
build: clean
	uv build

## run: Run the application
run: 
	uv run python -m python_template.main

## test: Run the test cases using pytest
test:
	uv run pytest tests

## test-coverage: Run tests with coverage report
test-coverage:
	uv run pytest tests --cov=src/python_template --cov-report=term-missing --cov-report=html

## test-and-lint: Lint and test the codebase
test-and-lint: lint test-coverage

## uv: Install and manage uv package manager
uv: uv
	@command -v uv >/dev/null 2>&1 || { \
		echo "Installing uv package manager..."; \
		curl -LsSf https://astral.sh/uv/install.sh | sh; \
	}
	@echo "uv is installed at: $$(command -v uv)"

## venv-create: Create a virtual environment and install dependencies using uv
venv-create: uv
	uv venv
	uv pip install -e ".[dev,docs]"

## venv-delete: Delete the virtual environment
venv-delete:
	rm -rf .venv

## venv-lock: Generate uv.lock from pyproject.toml
venv-lock:
	uv lock

## venv-sync: Sync dependencies from uv.lock
venv-sync:
	uv sync --all-extras

## venv-upgrade: Update dependencies in the virtual environment
venv-upgrade:
	uv lock --upgrade
	uv sync --all-extras