# Resume Generator

Generate ATS-compliant Word resumes and cover letters from Markdown files with customizable templates.

## Features

- **Markdown-based** - Write resumes and cover letters in simple, readable format
- **ATS-Compliant** - Clean Word documents without tables or complex formatting
- **Customizable** - YAML templates for fonts, colors, margins, spacing
- **Fast** - Batch process all documents or generate single files
- **Clickable Links** - LinkedIn, GitHub, and other URLs work in output
- **Multiple Document Types** - Supports both resumes and professional cover letters

## Quick Start

```bash
# Install dependencies
make install

# Add your markdown files to data/ folder
cp your-resume.md data/Resume.md
cp your-cover-letter.md data/Cover_Letter_Company.md

# Generate all documents
make run

# Output appears in data/ folder by default
```

## Example Resume Format

```markdown
**Jane Smith**
jane@email.com | Boston, MA | [LinkedIn](https://linkedin.com/in/jane) | [GitHub](https://github.com/jane)

## Experience

**Senior Software Engineer** — Tech Corp, San Francisco (2020-Present)

- Led development of **microservices** serving 10M+ users
- Reduced deployment time by **60%** through CI/CD automation

## Education

**BS Computer Science** — MIT, Cambridge (2018)

- GPA: 3.8/4.0

## Skills

- Languages: Python, Go, TypeScript, SQL
- Cloud: AWS, Docker, Kubernetes
```

## Example Cover Letter Format

```markdown
**Jane Smith**
jane@email.com | Boston, MA | [LinkedIn](https://linkedin.com/in/jane)

January 15, 2026

John Doe
Tech Corp
Senior Hiring Manager

Dear Hiring Manager,

I am excited to apply for the Senior Software Engineer position at Tech Corp. With over 5 years of experience building **scalable microservices** and a proven track record of reducing deployment times, I am confident I can contribute to your team.

In my current role, I have led the development of systems serving **10M+ users** and implemented CI/CD pipelines that reduced deployment times by **60%**. These experiences align closely with Tech Corp's focus on high-performance systems.

I would welcome the opportunity to discuss how my background in distributed systems and cloud infrastructure can support Tech Corp's mission.

Sincerely,

Jane Smith
```

## Commands

| Command                                  | Description                              |
| ---------------------------------------- | ---------------------------------------- |
| `make install`                           | Install dependencies                     |
| `make run`                               | Generate all resumes from `data/` folder |
| `make run-single FILE=path/to/resume.md` | Generate one resume                      |
| `make test`                              | Run tests                                |
| `make clean`                             | Remove generated files                   |

## Project Structure

```
resume-builder/
├── data/                        # Input & output directory (default)
├── docs/                        # Documentation
├── templates/                   # YAML styling templates
├── src/
│   └── resume_generator/        # Python package
│       ├── models.py            # Data models (Resume, CoverLetter)
│       ├── parsers/             # Markdown parsers
│       │   ├── base.py          # BaseParser
│       │   ├── markdown.py      # MarkdownParser (resumes)
│       │   └── cover_letter.py  # CoverLetterParser
│       └── generators/          # Word document generators
│           ├── base.py          # Template + BaseDocumentGenerator
│           ├── resume.py        # ResumeGenerator
│           └── cover_letter.py  # CoverLetterGenerator
└── tests/                       # Unit tests
```

## Documentation

- [Usage Guide](docs/usage.md) - Detailed usage instructions and examples
- [Format Guide](docs/format-guide.md) - Markdown format specifications
- [Customization](docs/customization.md) - Template customization guide
- [Project Structure](docs/structure.md) - Folder organization and architecture
- [Testing Guide](docs/testing.md) - Development and testing
- [Design Documentation](docs/design.md) - Architecture and implementation

## Requirements

- Python 3.10+
- [UV](https://docs.astral.sh/uv/) for dependency management

## CLI Usage

```bash
# Generate all resumes from data/ directory
uv run python -m resume_generator.cli

# Generate single resume with custom template
uv run python -m resume_generator.cli \
  --file data/Resume.md \
  --template templates/modern.yaml

# See all options
uv run python -m resume_generator.cli --help
```

## Development

```bash
# Install with dev dependencies
make install

# Run tests
make test

# Format code and documentation
make lint

# Clean build artifacts
make clean
```

## License

See LICENSE file for details.

## Contributing

Contributions welcome! Please read the [Design Documentation](docs/design.md) first.
