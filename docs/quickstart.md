# Quick Start

## Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) package manager

## Installation

### Install from GitHub

Install directly from the repository:

```bash
# Latest version
uv pip install git+https://github.com/chad-eline/python-template.git

# Specific version tag
uv pip install git+https://github.com/chad-eline/python-template.git@v1.0.0

# From a release wheel
uv pip install https://github.com/chad-eline/python-template/releases/download/v1.0.0/python_template-1.0.0-py3-none-any.whl
```

Add as a dependency in your `pyproject.toml`:

```toml
dependencies = [
    "python-template @ git+https://github.com/chad-eline/python-template.git@v1.0.0",
]
```

### Install for Development

1. Clone the repository:

   ```bash
   git clone https://github.com/chad-eline/python-template.git
   cd python-template
   ```

2. Create a virtual environment and install dependencies:

   ```bash
   make venv-create
   ```

3. Activate the virtual environment:

   ```bash
   source .venv/bin/activate
   ```

## Usage

Run the application:

```bash
make run
```

Or use the CLI entry point (after installation):

```bash
python-template
```

## Using as a Package

Import and use in your code:

```python
from python_template import Main, run

# Create an instance
app = Main()

# Or use the run function
run()
```

## Building

Build distributable packages:

```bash
make build
```

This creates wheel and source distribution files in `dist/`.

## Development

### Running Tests

```bash
make test
```

### Linting

```bash
make lint
```

### Available Commands

Run `make help` to see all available commands.
