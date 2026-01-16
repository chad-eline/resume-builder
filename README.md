# Resume Generator

Generate ATS-compliant Word resumes from Markdown files with customizable templates.

## Features

- **Markdown-based**: Write resumes in simple Markdown format
- **ATS-Compliant**: Generates clean Word documents without tables or complex formatting
- **Customizable**: YAML-based templates for fonts, colors, margins, and spacing
- **Batch Processing**: Generate all resumes at once or process individual files
- **Clickable Links**: LinkedIn, GitHub, and other URLs are clickable in the output

## Quick Start

```bash
# Install dependencies
make install

# Generate all resumes
make run

# Generate a single resume
make run-single FILE=Resume_Data_Science.md
```

## Markdown Format

Your resume markdown files should follow this format:

```markdown
**Your Name**
email@example.com | City, State | [LinkedIn](https://linkedin.com/in/you) | [GitHub](https://github.com/you)

## Experience

**Job Title** — Company Name, Location (Start Date - End Date)
- Achievement or responsibility with **bold emphasis** where needed
- Another bullet point describing your work

## Education

**Degree** — University Name, Location (Graduation Year)
- Relevant coursework or honors

## Skills

- Category: Skill 1, Skill 2, Skill 3
- Another Category: More skills
```

### Format Rules

1. **Line 1**: Your name in bold (`**Name**`)
2. **Line 2**: Contact information separated by `|`, with `[Text](URL)` for links
3. **Sections**: Use `## Section Name` for each section
4. **Job Headers**: Use `**Title** — Company, Location (Dates)` format
5. **Bullets**: Use `- ` for bullet points, `**text**` for bold emphasis

## Customization

Edit `templates/default.yaml` to customize the document appearance:

```yaml
fonts:
  name:
    name: "Calibri"
    size: 18
    bold: true
    color: "000000"
  
  body:
    name: "Calibri"
    size: 9
    color: "000000"

document:
  margins:
    top: 0.4
    bottom: 0.4
    left: 0.5
    right: 0.5
```

## Project Structure

```
resume-builder/
├── src/
│   └── resume_generator/    # Python package
│       ├── __init__.py
│       ├── parser.py         # Markdown parser
│       ├── generator.py      # Word document generator
│       └── cli.py            # Command-line interface
├── templates/
│   └── default.yaml          # Default styling template
├── tests/
│   └── test_parser.py        # Unit tests
├── docs/                     # Generated Word documents
├── pyproject.toml            # UV/Python project config
├── Makefile                  # Build commands
└── README.md                 # This file
```

## Commands

| Command | Description |
|---------|-------------|
| `make install` | Install dependencies with UV |
| `make run` | Generate all Resume*.md and CV*.md files |
| `make run-single FILE=<file>` | Generate a single resume |
| `make test` | Run unit tests |
| `make clean` | Remove generated files and cache |

## Requirements

- Python 3.10+
- [UV](https://docs.astral.sh/uv/) for dependency management

## Dependencies

- `python-docx`: Word document generation
- `pyyaml`: Template configuration parsing
- `pytest`: Testing (dev dependency)
