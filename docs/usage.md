# Usage Guide

This guide covers all the ways to use the Resume Generator tool for both resumes and cover letters.

## Installation

```bash
# Clone or navigate to the repository
cd resume-builder

# Install dependencies (includes dev tools)
make install
```

This installs:

- `python-docx` - Word document generation
- `pyyaml` - Template configuration
- `pytest` - Testing framework (dev)

## Basic Usage

### Generate All Resumes and Cover Letters

Place your markdown files in the `data/` directory with names matching:

- `Resume*.md` (e.g., `Resume_Data_Science.md`, `Resume_Engineering.md`)
- `CV*.md` (e.g., `CV.md`, `CV_Academic.md`)
- `Cover_Letter*.md` (e.g., `Cover_Letter_Reddit.md`, `Cover_Letter_Company_Position.md`)

Then run:

```bash
make run
```

Generated Word documents appear in the same directory as the input files (by default, `data/`).

### Generate Single File

```bash
# Generate a resume
make run-single FILE=data/Resume_Data_Science.md

# Generate a cover letter
make run-single FILE=data/Cover_Letter_Company.md
```

## CLI Options

The tool provides several command-line options:

```bash
uv run python -m resume_generator.cli [OPTIONS]
```

### Available Options

| Option       | Short | Default                  | Description                                       |
| ------------ | ----- | ------------------------ | ------------------------------------------------- |
| `--file`     | `-f`  | None                     | Process a single file instead of all files        |
| `--template` | `-t`  | `templates/default.yaml` | Use a custom template                             |
| `--output`   | `-o`  | Same as input            | Output directory for generated documents          |
| `--input`    | `-i`  | `data`                   | Directory to search for resume/cover letter files |
| `--help`     | `-h`  | -                        | Show help message                                 |

### Examples

**Generate all resumes and cover letters from custom directory:**

```bash
uv run python -m resume_generator.cli --input ~/my-documents
```

**Generate single resume with custom template:**

```bash
uv run python -m resume_generator.cli \
  --file data/Resume.md \
  --template templates/modern.yaml \
  --output ~/Desktop
```

**Generate single cover letter:**

```bash
uv run python -m resume_generator.cli \
  --file data/Cover_Letter_Company.md \
  --output ~/job-applications
```

**Generate all documents to different output directory:**

```bash
uv run python -m resume_generator.cli \
  --output ~/job-applications/2026
```

## Makefile Commands

For convenience, use these Makefile commands:

| Command                       | Description                                              |
| ----------------------------- | -------------------------------------------------------- |
| `make help`                   | Show available commands                                  |
| `make install`                | Install dependencies with UV                             |
| `make run`                    | Generate all resumes and cover letters from data/ folder |
| `make run-single FILE=<path>` | Generate a single resume or cover letter                 |
| `make test`                   | Run unit tests                                           |
| `make clean`                  | Remove generated files and cache                         |
| `make lint`                   | Format code and docs                                     |
| `make doc-lint`               | Check markdown formatting                                |
| `make doc-serve`              | Serve documentation with mkdocs                          |

## Workflow Examples

### Job Application Workflow

1. Create a base resume in `data/Resume.md` with all your experience
2. Create role-specific variants:

   ```
   data/Resume_Software_Engineer.md
   data/Resume_Data_Scientist.md
   data/Resume_DevOps.md
   ```

3. Customize each for the target role (emphasize relevant experience)
4. Generate all variants:

   ```bash
   make run
   ```

5. Find generated documents in `docs/` folder

### Maintaining Multiple Formats

You can maintain different resume styles:

```bash
# Conservative style for traditional companies
uv run python -m resume_generator.cli \
  --file data/Resume_Banking.md \
  --template templates/conservative.yaml

# Modern style for tech companies
uv run python -m resume_generator.cli \
  --file data/Resume_Tech.md \
  --template templates/modern.yaml
```

### Batch Generation

Create a script to generate multiple versions:

```bash
#!/bin/bash
# generate-all.sh

roles=("Software_Engineer" "Data_Scientist" "ML_Engineer")

for role in "${roles[@]}"; do
  echo "Generating resume for $role..."
  make run-single FILE="data/Resume_${role}.md"
done

echo "All resumes generated!"
```

## Directory Structure

### Input Files (data/)

```
data/
├── Resume.md                    # Base resume
├── Resume_Software_Engineer.md # Role-specific variant
├── Resume_Data_Science.md      # Another variant
└── CV_Academic.md              # Academic CV
```

### Output Files (docs/)

```
docs/
├── Resume.docx
├── Resume_Software_Engineer.docx
├── Resume_Data_Science.docx
└── CV_Academic.docx
```

### Templates

```
templates/
├── default.yaml        # Default styling
├── modern.yaml         # Modern tech style
└── conservative.yaml   # Traditional style
```

## Troubleshooting

### No Files Found

If you see "No resume files found":

```bash
# Check if files are in the correct location
ls data/Resume*.md data/CV*.md

# Verify you're in the project root
pwd

# Specify directory explicitly
make run DIRECTORY=~/path/to/resumes
```

### Import Errors

If you see `ModuleNotFoundError`:

```bash
# Reinstall the package
make install

# Or manually
uv sync --extra dev
```

### Template Not Found

If template is missing:

```bash
# Verify template exists
ls templates/

# Use absolute path
uv run python -m resume_generator.cli \
  --template /full/path/to/template.yaml
```

### Permission Errors

If you can't write to output directory:

```bash
# Use different output directory
uv run python -m resume_generator.cli --output ~/Documents
```

## Advanced Usage

### Programmatic Usage

You can use the library in your own Python scripts:

```python
from resume_generator.parser import parse_resume
from resume_generator.generator import generate_resume

# Parse a resume
resume = parse_resume('data/Resume.md')

# Generate Word document
output_path = generate_resume(
    resume,
    'output/Resume.docx',
    template_path='templates/default.yaml'
)

print(f"Generated: {output_path}")
```

### Custom Processing

```python
from resume_generator.parser import MarkdownParser
from resume_generator.generator import ResumeGenerator, Template

# Parse with custom parser
parser = MarkdownParser()
resume = parser.parse_file('data/Resume.md')

# Modify resume data
resume.name = resume.name.upper()

# Generate with custom template
template = Template('templates/custom.yaml')
generator = ResumeGenerator(template)
generator.generate(resume, 'output/Custom_Resume.docx')
```

## Tips

1. **Keep source files organized**: Use clear naming conventions
2. **Version control**: Track your markdown files in git
3. **Test regularly**: Run `make test` after making changes
4. **Backup originals**: Keep copies of your markdown files
5. **Review output**: Always review generated Word documents before sending
6. **Customize per role**: Tailor each resume to the target position
7. **Keep it concise**: Aim for 1-2 pages maximum
8. **Update regularly**: Maintain your base resume with new achievements

## Next Steps

- Review the [Format Guide](format-guide.md) for markdown syntax
- Learn about [Customization](customization.md) options
- Check [Testing Guide](testing.md) for development
- See [Design Documentation](design.md) for architecture details
