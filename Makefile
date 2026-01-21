.PHONY: install run run-single test clean help

# Default target
help:
	@echo "Resume Generator - Available Commands:"
	@echo "  make install      Install dependencies with UV"
	@echo "  make run          Generate all resumes from markdown files"
	@echo "  make run-single   Generate a single resume (use FILE=path/to/resume.md)"
	@echo "  make test         Run unit tests"
	@echo "  make clean        Remove generated files and cache"

# Install dependencies using UV
install:
	uv sync --extra dev

# Generate all resumes
run:
	uv run python -m resume_generator.cli --input "$(INPUT)"

# Generate a single resume
# Usage: make run-single FILE=Resume_Data_Science.md
run-single:
	uv run python -m resume_generator.cli --file "$(FILE)"

# Run tests
test:
	.venv/bin/pytest tests/ -v

# Clean generated files
clean:
	find . -name '*.pyc' -exec rm -f {} +
	find . -name '*.pyo' -exec rm -f {} +
	find . -name '*~' -exec rm -f {} +
	find . -name '__pycache__' -exec rm -fr {} +
	find . -name '*log' -exec rm -fr {} +
	rm -rf build/ dist/ *.egg-info src/*.egg-info .eggs/
	rm -rf .coverage htmlcov/ .pytest_cache/

## doc-lint: Run markdownlint on all markdown files in the docs directory
## Note: prettier and markdownlint-cli2 must be installed separately via npm
doc-lint:
	prettier --write "**/*.md"
	markdownlint-cli2

## doc-lint-fix: Run markdownlint and attempt to fix any errors
## Note: prettier and markdownlint-cli2 must be installed separately via npm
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