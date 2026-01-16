# Resume Generator

Generate ATS-compliant Word resumes from Markdown files with customizable templates.

## Features

- **Markdown-based** - Write resumes in simple, readable format
- **ATS-Compliant** - Clean Word documents without tables or complex formatting  
- **Customizable** - YAML templates for fonts, colors, margins, spacing
- **Fast** - Batch process all resumes or generate single files
- **Clickable Links** - LinkedIn, GitHub, and other URLs work in output

## Quick Start

```bash
# Install dependencies
make install

# Add your resume markdown files to data/ folder
cp your-resume.md data/Resume.md

# Generate all resumes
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

## Commands

| Command | Description |
|---------|-------------|
| `make install` | Install dependencies |
| `make run` | Generate all resumes from `data/` folder |
| `make run-single FILE=path/to/resume.md` | Generate one resume |
| `make test` | Run tests |
| `make clean` | Remove generated files |

## Project Structure

```
resume-builder/
├── data/              # Resume markdown files (input & output by default)
├── docs/              # Documentation (and optional output location)
├── templates/         # YAML styling templates
├── src/              
│   └── resume_generator/  # Python package
└── tests/            # Unit tests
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
