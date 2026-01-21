# Architecture Design

## Overview

Resume Generator is a Python tool that converts Markdown resumes and cover letters
into ATS-compliant Word documents using customizable YAML templates.

## Project Structure

```text
resume-builder/
├── src/
│   └── resume_generator/        # Main package
│       ├── __init__.py          # Package exports
│       ├── cli.py               # Command-line interface
│       ├── models.py            # Data models (Resume, CoverLetter, etc.)
│       ├── parsers/             # Markdown parsing
│       │   ├── __init__.py      # Parser exports
│       │   ├── base.py          # BaseParser with shared logic
│       │   ├── markdown.py      # MarkdownParser for resumes
│       │   └── cover_letter.py  # CoverLetterParser
│       └── generators/          # Word document generation
│           ├── __init__.py      # Generator exports
│           ├── base.py          # Template + BaseDocumentGenerator
│           ├── resume.py        # ResumeGenerator
│           └── cover_letter.py  # CoverLetterGenerator
├── tests/                       # Test suite
│   ├── test_parser.py           # Resume parser tests
│   └── test_cover_letter.py     # Cover letter parser tests
├── templates/                   # YAML styling templates
│   └── default.yaml             # Default document styling
├── data/                        # Input/output directory
├── docs/                        # Documentation
│   ├── design.md                # Architecture documentation
│   ├── quickstart.md            # Getting started guide
│   └── testing.md               # Testing guide
├── pyproject.toml               # Project configuration
├── Makefile                     # Development commands
└── README.md                    # Project overview
```

## Architecture

### Data Flow

```
Markdown File → Parser → Data Model → Generator → Word Document
     │              │          │           │
     │              │          │           └── Uses Template (YAML)
     │              │          │
     │              │          └── Resume or CoverLetter dataclass
     │              │
     │              └── MarkdownParser or CoverLetterParser
     │
     └── Resume*.md or Cover_Letter*.md
```

### Module Organization

The codebase follows a **layered architecture** grouped by responsibility:

- **models.py**: All data structures (Link, TextRun, ContactInfo, Resume, CoverLetter)
- **parsers/**: Convert markdown text into structured data models
- **generators/**: Convert data models into formatted Word documents

### Class Hierarchy

**Parsers:**

```
BaseParser (base.py)
├── MarkdownParser (markdown.py)     # Resumes
└── CoverLetterParser (cover_letter.py)
```

**Generators:**

```
BaseDocumentGenerator (base.py)
├── ResumeGenerator (resume.py)
└── CoverLetterGenerator (cover_letter.py)
```

## Technology Stack

- **Python 3.10+**: Minimum supported Python version
- **python-docx**: Word document generation
- **PyYAML**: Template configuration parsing
- **uv**: Fast Python package manager
- **hatchling**: Modern build backend
- **pytest**: Testing framework

## Configuration

All project configuration is centralized in `pyproject.toml`:

- Project metadata (name, version, description)
- Dependencies (python-docx, pyyaml)
- Build system configuration (hatchling)
- Tool configurations (pytest)

## Extending the Tool

To add a new document type (e.g., reference letter):

1. Add data model to `models.py`:

   ```python
   @dataclass
   class ReferenceLetter:
       name: str
       # ... fields
   ```

2. Create parser in `parsers/reference.py`:

   ```python
   class ReferenceLetterParser(BaseParser):
       def parse_content(self, content: str) -> ReferenceLetter:
           # ... parsing logic
   ```

3. Create generator in `generators/reference.py`:

   ```python
   class ReferenceLetterGenerator(BaseDocumentGenerator):
       def generate(self, letter: ReferenceLetter, output_path: Path) -> Path:
           # ... generation logic
   ```

4. Export in package `__init__.py` files

5. Add CLI detection in `cli.py`

## Building the Package

Build distributable packages:

```bash
make build
```

This creates distribution files in `dist/` for installation or distribution.
