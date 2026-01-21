# Quick Start

## Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) package manager

## Installation

### Install for Development

1. Clone the repository:

   ```bash
   git clone https://github.com/chad-eline/resume-builder.git
   cd resume-builder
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

### Generate All Documents

Place your markdown files in the `data/` folder and run:

```bash
make run
```

Or use the CLI directly:

```bash
uv run python -m resume_generator.cli
```

### Generate a Single File

```bash
uv run python -m resume_generator.cli --file data/Resume.md
```

### Custom Input/Output Directories

```bash
uv run python -m resume_generator.cli \
  --input /path/to/markdown/files \
  --output /path/to/output
```

### Use a Custom Template

```bash
uv run python -m resume_generator.cli --template templates/custom.yaml
```

## CLI Options

```
--file, -f      Process a single markdown file
--input, -i     Input directory (default: data/)
--output, -o    Output directory (default: same as input)
--template, -t  YAML template file (default: templates/default.yaml)
--help          Show help message
```

## Using as a Package

Import and use in your code:

```python
from resume_generator import parse_resume, generate_resume
from resume_generator import parse_cover_letter, generate_cover_letter

# Generate a resume
resume = parse_resume("path/to/Resume.md")
generate_resume(resume, "output/Resume.docx")

# Generate a cover letter
cover_letter = parse_cover_letter("path/to/Cover_Letter.md")
generate_cover_letter(cover_letter, "output/Cover_Letter.docx")
```

### Using Classes Directly

```python
from resume_generator.parsers import MarkdownParser, CoverLetterParser
from resume_generator.generators import ResumeGenerator, CoverLetterGenerator, Template

# Parse resume
parser = MarkdownParser()
resume = parser.parse_file("Resume.md")

# Generate with custom template
template = Template("templates/custom.yaml")
generator = ResumeGenerator(template)
generator.generate(resume, "output/Resume.docx")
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

### Clean Build Artifacts

```bash
make clean
```
