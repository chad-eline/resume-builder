# Resume Data Folder

This folder contains your resume markdown source files.

## Structure

Place your resume files here following these naming conventions:

- `Resume*.md` - Resume files (e.g., `Resume_Software_Engineer.md`)
- `CV*.md` - Curriculum Vitae files (e.g., `CV_Academic.md`)

## Example

```
data/
├── README.md                      # This file
├── Resume.md                      # Base resume with all experience
├── Resume_Software_Engineer.md    # Tech-focused variant
├── Resume_Data_Science.md         # Data science variant
├── Resume_DevOps.md              # DevOps variant
└── CV_Academic.md                # Full academic CV
```

## Workflow

1. **Create a base resume**: Start with `Resume.md` containing all your experience
2. **Create variants**: Copy and customize for different roles/industries
3. **Generate documents**: Run `make run` from project root
4. **Find output**: Generated `.docx` files appear in this folder by default

## Sample Resume

See `Resume_Sample.md` in this folder for a complete working example.

## Format Guide

Refer to [docs/format-guide.md](../docs/format-guide.md) for detailed markdown format specifications.

## Tips

- Keep one master resume with all your experience
- Create role-specific variants emphasizing relevant skills
- Use descriptive filenames (e.g., `Resume_ML_Engineer.md`)
- Version control these files with git
- Update regularly with new achievements
