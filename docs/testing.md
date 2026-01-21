# Testing

## Overview

This project uses [pytest](https://docs.pytest.org/) as the testing framework.
Tests are located in the `tests/` directory.

## Test Structure

```
tests/
├── test_parser.py        # Resume markdown parser tests
└── test_cover_letter.py  # Cover letter parser tests
```

## Running Tests

### Basic Test Run

```bash
make test
```

Or directly with uv:

```bash
uv run pytest tests
```

### Verbose Output

```bash
uv run pytest tests -v
```

### Run Specific Test File

```bash
uv run pytest tests/test_parser.py
uv run pytest tests/test_cover_letter.py
```

### Run Specific Test Function

```bash
uv run pytest tests/test_parser.py::TestMarkdownParser::test_extract_name_bold
```

### Run Tests by Keyword

```bash
uv run pytest -k "contact"  # Run all tests with "contact" in name
```

## Test Coverage

Run tests with coverage report:

```bash
make test-coverage
```

This generates:

- Terminal output with missing line numbers
- HTML report in `htmlcov/` directory

## Writing Tests

### Test File Naming

- Test files should be named `test_<module>.py`
- Test classes should be named `Test<ClassName>`
- Test functions should be named `test_<description>`

### Example Parser Test

```python
"""Tests for resume parser."""

import pytest
from resume_generator.parsers import MarkdownParser
from resume_generator.models import Resume


class TestMarkdownParser:
    """Tests for MarkdownParser class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.parser = MarkdownParser()
    
    def test_extract_name_bold(self):
        """Test extracting name from bold format."""
        name = self.parser._extract_name("**John Doe**")
        assert name == "John Doe"
    
    def test_parse_content(self):
        """Test parsing complete resume content."""
        content = """**Jane Smith**
jane@email.com | 555-1234

## Experience

**Engineer** — Company, City (2020-2023)
- Built things
"""
        resume = self.parser.parse_content(content)
        
        assert resume.name == "Jane Smith"
        assert len(resume.sections) == 1
        assert resume.sections[0].name == "Experience"
```

### Example Cover Letter Test

```python
"""Tests for cover letter parser."""

import pytest
from resume_generator.parsers import CoverLetterParser
from resume_generator.models import CoverLetter


class TestCoverLetterParser:
    """Tests for CoverLetterParser class."""
    
    def test_parse_name(self):
        """Test extracting name from cover letter."""
        content = """**John Smith**
john@email.com

January 1, 2026

Dear Hiring Manager,

Test paragraph.

Sincerely,

John Smith"""
        
        parser = CoverLetterParser()
        cover_letter = parser.parse_content(content)
        
        assert cover_letter.name == "John Smith"
        assert cover_letter.date == "January 1, 2026"
```

### Using Fixtures

pytest fixtures provide reusable test setup:

```python
import pytest
from resume_generator.parsers import MarkdownParser


@pytest.fixture
def parser():
    """Provide a MarkdownParser instance."""
    return MarkdownParser()


@pytest.fixture
def sample_resume_content():
    """Provide sample resume markdown."""
    return """**Test User**
test@email.com

## Skills

- Python, SQL
"""


def test_parse_resume(parser, sample_resume_content):
    """Test parsing with fixtures."""
    resume = parser.parse_content(sample_resume_content)
    assert resume.name == "Test User"
```

### Testing File Not Found

```python
import pytest
from resume_generator.parsers import parse_resume


def test_file_not_found():
    """Test that missing file raises appropriate error."""
    with pytest.raises(FileNotFoundError):
        parse_resume("/nonexistent/path/resume.md")
```

## Test Data

For integration tests, place sample markdown files in `tests/data/`:

```
tests/
├── data/
│   ├── sample_resume.md
│   └── sample_cover_letter.md
├── test_parser.py
└── test_cover_letter.py
```

## Continuous Integration

Tests run automatically on push via GitHub Actions. See `.github/workflows/`
for CI configuration.
