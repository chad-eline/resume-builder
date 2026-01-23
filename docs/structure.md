# Resume Generator - Project Structure

This document describes the organization and architecture of the Resume Generator project.

## Directory Layout

```
resume-builder/
├── data/                         # Resume source files (input & output)
│   ├── README.md                 # Guide for organizing resume files
│   ├── Resume_Sample.md          # Example resume
│   └── *.docx                    # Generated Word documents (output, by default)
│
├── docs/                         # Documentation
│   ├── customization.md          # Template customization guide
│   ├── design.md                 # Architecture documentation
│   ├── format-guide.md           # Markdown format specifications
│   ├── quickstart.md             # Quick start guide
│   ├── testing.md                # Testing documentation
│   ├── usage.md                  # Detailed usage instructions
│   └── structure.md              # This file
│
├── src/                          # Python package source
│   └── resume_generator/
│       ├── __init__.py           # Package initialization
│       ├── cli.py                # Command-line interface
│       ├── generator.py          # Word document generator
│       └── parser.py             # Markdown parser
│
├── templates/                    # Styling templates
│   └── default.yaml              # Default resume styling
│
├── tests/                        # Unit tests
│   └── test_parser.py            # Parser tests
│
├── .github/                      # GitHub configuration
│   ├── copilot-instructions.md   # AI coding agent guidelines
│   └── pull-request-template.md  # PR template
│
├── Makefile                      # Build automation
├── pyproject.toml                # Python project configuration
├── README.md                     # Main project README
└── uv.lock                       # Dependency lock file

```

## Module Overview

### Core Modules

#### `parser.py` - Markdown Parser

- **Purpose**: Parse Markdown resume files into structured Python objects
- **Key Classes**:
  - `MarkdownParser`: Main parser class
  - `Resume`: Complete resume data structure
  - `Section`: Resume section (Experience, Education, etc.)
  - `JobEntry`: Individual job/position entry
  - `BulletPoint`: Bullet point with formatting
  - `TextRun`: Text with formatting (bold, links)
  - `ContactInfo`: Contact information data
  - `Link`: Hyperlink data

- **Key Functions**:
  - `parse_resume(filepath)`: Parse a markdown file into a Resume object

#### `generator.py` - Word Document Generator

- **Purpose**: Generate ATS-compliant Word documents from parsed resume data
- **Key Classes**:
  - `Template`: YAML template loader and configuration manager
  - `ResumeGenerator`: Main document generation class

- **Key Functions**:
  - `generate_resume(resume, output_path, template_path)`: Generate a Word document

- **Features**:
  - Clickable hyperlinks
  - Custom fonts and colors
  - Configurable spacing and margins
  - Section formatting with horizontal lines
  - Bold emphasis support

#### `cli.py` - Command-Line Interface

- **Purpose**: Provide command-line access to the resume generator
- **Key Functions**:
  - `main()`: CLI entry point
  - `find_resume_files(directory)`: Find all Resume*.md and CV*.md files
  - `process_resume(input_path, output_dir, template_path)`: Process a single resume

- **CLI Arguments**:
  - `--file, -f`: Process single file
  - `--template, -t`: Use custom template
  - `--output, -o`: Specify output directory (default: docs)
  - `--directory, -d`: Resume source directory (default: data)

### Data Flow

```
Markdown File (data/)
    ↓
MarkdownParser.parse_file()
    ↓
Resume Object (structured data)
    ↓
ResumeGenerator.generate()
    ↓
Word Document (docs/)
```

### Template System

Templates are YAML files that control document appearance:

```yaml
document:
  margins: {top, bottom, left, right}

fonts:
  name: {name, size, bold, color}
  contact: {name, size, bold, color}
  section_header: {name, size, bold, color}
  job_header: {name, size, bold, color}
  body: {name, size, bold, color}

spacing:
  after_name: points
  after_contact: points
  before_section: points
  after_section: points
  after_job_header: points
  after_bullet: points

horizontal_line:
  enabled: boolean
  color: hex
  width: points

links:
  color: hex
  underline: boolean

job_header_format: "pipes" | "dash"
separator_color: hex
```

## Dependencies

### Core Dependencies (Production)

- `python-docx` (>= 1.1.0) - Word document generation
- `pyyaml` (>= 6.0) - YAML template parsing
- `lxml` - XML processing (python-docx dependency)
- `typing-extensions` - Type hints backport

### Development Dependencies

- `pytest` (>= 8.0) - Testing framework
- `black` (>= 24.0) - Code formatting (optional)
- `ruff` (>= 0.1) - Linting (optional)

### Documentation Dependencies

- `mkdocs` (>= 1.5) - Documentation site generator
- `mkdocs-material` (>= 9.0) - Material theme for MkDocs

### External Tools (not in pyproject.toml)

- `prettier` - Markdown formatting (npm package)
- `markdownlint-cli2` - Markdown linting (npm package)

## Build System

### UV Package Manager

The project uses [UV](https://docs.astral.sh/uv/) for:

- Dependency management
- Virtual environment creation
- Package installation
- Lock file management

### Makefile Targets

| Target       | Purpose                                       |
| ------------ | --------------------------------------------- |
| `help`       | Display available commands                    |
| `install`    | Install dependencies with dev tools           |
| `run`        | Generate all resumes from data/               |
| `run-single` | Generate one resume file                      |
| `test`       | Run pytest tests                              |
| `clean`      | Remove generated files and cache              |
| `lint`       | Format code with black and docs with prettier |
| `doc-lint`   | Check markdown formatting                     |
| `doc-serve`  | Serve docs with mkdocs                        |
| `venv-*`     | Virtual environment management                |

## Configuration Files

### `pyproject.toml`

Python project configuration including:

- Package metadata
- Dependencies
- Build system (hatchling)
- Package entry points
- Optional dependency groups

### `.gitignore`

Excludes:

- Python cache files (`__pycache__`, `*.pyc`)
- Virtual environments (`.venv`)
- Build artifacts (`dist/`, `build/`, `*.egg-info`)
- Test artifacts (`.pytest_cache`, `.coverage`)

### `.github/copilot-instructions.md`

Guidelines for AI coding assistants including:

- Code style requirements
- Configuration management
- Testing expectations
- Documentation standards

## Design Principles

### Separation of Concerns

- **Parsing**: Independent of document generation
- **Generation**: Independent of input format
- **Configuration**: Separate from code logic

### Extensibility

- Easy to add new markdown features (parser.py)
- Easy to customize output (templates)
- Easy to add new output formats (new generator classes)

### Testability

- Pure functions where possible
- Minimal external dependencies
- Comprehensive unit tests

### User Experience

- Simple markdown format
- Clear error messages
- Sensible defaults
- Comprehensive documentation

## File Naming Conventions

### Input Files (data/)

- `Resume*.md` - Resume files (detected by CLI)
- `CV*.md` - Curriculum Vitae files (detected by CLI)
- Descriptive names: `Resume_Software_Engineer.md`, `CV_Academic.md`

### Output Files (docs/)

- Same basename as input: `Resume_Software_Engineer.md` → `Resume_Software_Engineer.docx`
- Generated in docs/ folder by default
- Can be customized with `--output` flag

### Template Files (templates/)

- `*.yaml` format
- Descriptive names: `default.yaml`, `modern.yaml`, `conservative.yaml`

## Testing Strategy

### Unit Tests

- Parser tests: Verify markdown parsing correctness
- Comprehensive test cases for edge cases
- Located in `tests/` directory

### Manual Testing

- Generate sample resumes
- Verify Word document output
- Check ATS compatibility
- Test on multiple platforms

### Continuous Testing

- Run tests before commits
- Test after dependency updates
- Test with different Python versions

## Development Workflow

1. **Setup**: `make install`
2. **Make changes**: Edit source files
3. **Test**: `make test`
4. **Format**: `make lint`
5. **Generate**: `make run`
6. **Verify**: Check generated .docx files
7. **Commit**: Git commit changes

## Future Enhancements

Potential improvements documented in `docs/design.md`:

- PDF output support
- HTML output format
- Additional template options
- Resume diff/comparison tool
- Resume validation
- Multi-language support
- Interactive web interface

## Maintenance

### Updating Dependencies

```bash
make venv-upgrade  # Update all dependencies
make install       # Reinstall
make test         # Verify
```

### Adding New Features

1. Update relevant module (parser, generator, cli)
2. Add tests in `tests/`
3. Update documentation in `docs/`
4. Update README if user-facing
5. Test thoroughly
6. Commit changes

### Troubleshooting

- Check `docs/usage.md` for common issues
- Verify file paths and permissions
- Ensure dependencies are installed
- Check Python version compatibility
- Review error messages carefully

## Resources

- [Main README](../README.md) - Quick start and overview
- [Usage Guide](usage.md) - Detailed usage instructions
- [Format Guide](format-guide.md) - Markdown format specs
- [Customization](customization.md) - Template customization
- [Testing Guide](testing.md) - Development and testing
- [Design Document](design.md) - Architecture details
