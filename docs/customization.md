# Customization Guide

Learn how to customize the appearance of your generated resumes using YAML templates.

## Template Location

Templates are stored in the `templates/` directory. The default template is `templates/default.yaml`.

## Using Custom Templates

You can create your own template and use it with the `--template` flag:

```bash
# Create a custom template
cp templates/default.yaml templates/my-custom.yaml

# Edit your template
nano templates/my-custom.yaml

# Generate resumes with your custom template
make run-single FILE=data/Resume.md TEMPLATE=templates/my-custom.yaml
```

Or use the CLI directly:
```bash
uv run python -m resume_generator.cli --template templates/my-custom.yaml
```

## Template Structure

The template YAML file has the following sections:

### Document Settings

```yaml
document:
  margins:
    top: 0.4      # inches
    bottom: 0.4   # inches
    left: 0.7     # inches
    right: 0.7    # inches
```

### Font Configuration

Each text element can be customized:

```yaml
fonts:
  # Name at top of resume
  name:
    name: "Calibri"
    size: 18        # points
    bold: true
    color: "000000" # hex color (black)
  
  # Contact information line
  contact:
    name: "Calibri"
    size: 10
    bold: false
    color: "000000"
  
  # Section headers (## Experience, ## Education)
  section_header:
    name: "Calibri"
    size: 11
    bold: true
    color: "000000"
  
  # Job title headers
  job_header:
    name: "Calibri"
    size: 10.5
    bold: true
    color: "000000"
  
  # Body text and bullet points
  body:
    name: "Calibri"
    size: 10.5
    bold: false
    color: "000000"
```

### Spacing Configuration

Control vertical spacing throughout the document:

```yaml
spacing:
  after_name: 0          # points after name
  after_contact: 8       # points after contact line
  before_section: 10     # points before section headers
  after_section: 4       # points after section headers
  after_job_header: 3    # points after job titles
  after_bullet: 2        # points after bullet points
  line_spacing: 1.0      # line spacing multiplier
```

### Horizontal Lines

Customize the lines under section headers:

```yaml
horizontal_line:
  enabled: true
  color: "000000"  # hex color
  width: 0.75      # points
```

### Hyperlink Styling

Configure how links appear:

```yaml
links:
  color: "0563C1"      # standard blue
  underline: true
```

### Job Header Format

Choose between two job header styles:

```yaml
# Pipe-separated format: Title | Company | Location | Dates
job_header_format: "pipes"

# Dash format: Title — Company, Location (Dates)
# job_header_format: "dash"

# Separator color for pipe format
separator_color: "646464"  # gray
```

## Common Customizations

### Modern Tech Resume

```yaml
fonts:
  name:
    name: "Arial"
    size: 20
    bold: true
    color: "2C3E50"  # dark blue-gray
  
  section_header:
    name: "Arial"
    size: 12
    bold: true
    color: "2980B9"  # blue
  
  body:
    name: "Arial"
    size: 10
    color: "000000"

horizontal_line:
  enabled: true
  color: "2980B9"  # blue to match headers
  width: 1.0
```

### Conservative/Executive Style

```yaml
fonts:
  name:
    name: "Times New Roman"
    size: 16
    bold: true
    color: "000000"
  
  section_header:
    name: "Times New Roman"
    size: 11
    bold: true
    color: "000000"
  
  body:
    name: "Times New Roman"
    size: 11
    color: "000000"

document:
  margins:
    top: 1.0
    bottom: 1.0
    left: 1.0
    right: 1.0
```

### Compact Format

```yaml
document:
  margins:
    top: 0.3
    bottom: 0.3
    left: 0.5
    right: 0.5

spacing:
  after_name: 0
  after_contact: 4
  before_section: 6
  after_section: 2
  after_job_header: 2
  after_bullet: 1

fonts:
  body:
    size: 9
```

## Color Reference

Common colors in hex format:

- Black: `000000`
- Dark Gray: `4A4A4A`
- Gray: `646464`
- Light Gray: `999999`
- Blue: `2980B9`
- Dark Blue: `2C3E50`
- Navy: `1A237E`
- Green: `27AE60`
- Standard Link Blue: `0563C1`

## Font Recommendations

### ATS-Friendly Fonts
These fonts are widely supported and parse well in ATS systems:
- Calibri (modern default)
- Arial (clean and professional)
- Times New Roman (traditional)
- Georgia (readable serif)
- Helvetica (clean sans-serif)

### Avoid
- Decorative fonts
- Script fonts
- Very thin or very bold fonts
- Fonts smaller than 9pt for body text

## Testing Your Template

After creating a custom template:

1. Generate a test resume:
   ```bash
   make run-single FILE=data/Resume_Sample.md
   ```

2. Open the generated `.docx` file in Microsoft Word or Google Docs

3. Verify:
   - Text is readable
   - Spacing looks balanced
   - Colors appear professional
   - Links are clickable
   - File size is reasonable (< 100KB for typical resume)

## Tips

- Keep margins between 0.3" and 1.0"
- Use font sizes 9-12pt for body text
- Maintain high contrast (dark text on white background)
- Test on multiple devices/viewers
- Keep file size small by avoiding unnecessary formatting
- Use standard fonts that render consistently across platforms
