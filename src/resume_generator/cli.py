"""
Command Line Interface for Resume Generator

Usage:
    python -m resume_generator.cli                    # Generate all resumes
    python -m resume_generator.cli --file Resume.md   # Generate single resume
    python -m resume_generator.cli --template custom.yaml  # Use custom template
"""

import argparse
import sys
from pathlib import Path

from resume_generator.parsers import parse_resume, parse_cover_letter
from resume_generator.generators import generate_resume, generate_cover_letter
from resume_generator.ats_validator import (
    validate_ats_compatibility,
    format_validation_report,
)
from docx import Document


def estimate_page_count(docx_path: Path) -> float:
    """
    Estimate the number of pages in a Word document.

    This is a rough approximation based on content analysis.
    Actual page count depends on formatting, margins, and renderer.
    """
    try:
        doc = Document(docx_path)

        # Count non-empty paragraphs
        content_paragraphs = sum(1 for p in doc.paragraphs if p.text.strip())

        # Count total characters (rough metric)
        total_chars = sum(len(p.text) for p in doc.paragraphs)

        # Rough estimates (adjust based on typical resume formatting):
        # - ~40-50 lines per page with typical spacing
        # - ~80-100 chars per line
        # - So roughly 3200-5000 chars per page

        # Use conservative estimate: 3500 chars per page
        estimated_pages = total_chars / 3500

        # Also check paragraph count (typical resume has ~25-35 paragraphs per page)
        paragraph_based_estimate = content_paragraphs / 30

        # Return the higher of the two estimates (more conservative warning)
        return max(estimated_pages, paragraph_based_estimate)
    except Exception:
        # If we can't estimate, return 0 to avoid false warnings
        return 0.0


def find_resume_files(directory: Path) -> list[Path]:
    """Find all resume markdown files in the directory."""
    resume_files = []

    for pattern in ["Resume*.md", "CV*.md", "Cover_Letter*.md"]:
        resume_files.extend(directory.glob(pattern))

    # Filter out any non-resume files and sort
    resume_files = sorted(set(resume_files))
    return resume_files


def generate_output_filename(input_path: Path, output_dir: Path) -> Path:
    """Generate output filename from input markdown file."""
    # Convert Resume_Data_Science.md -> Resume_Data_Science.docx
    stem = input_path.stem
    return output_dir / f"{stem}.docx"


def is_cover_letter(filename: str) -> bool:
    """Determine if file is a cover letter based on filename."""
    return filename.lower().startswith("cover_letter")


def process_resume(
    input_path: Path,
    output_dir: Path,
    template_path: Path = None,
    validate_ats: bool = True,
    verbose_ats: bool = False,
) -> bool:
    """Process a single resume or cover letter file."""
    try:
        print(f"Processing: {input_path.name}")

        # Generate output path
        output_path = generate_output_filename(input_path, output_dir)

        # Determine if this is a cover letter or resume
        if is_cover_letter(input_path.name):
            # Parse and generate cover letter
            cover_letter = parse_cover_letter(input_path)
            result = generate_cover_letter(cover_letter, output_path, template_path)
            print(f"  ✓ Generated cover letter: {result.name}")

            # ATS validation for cover letters
            if validate_ats:
                ats_result = validate_ats_compatibility(result)
                print(format_validation_report(ats_result, verbose=verbose_ats))
        else:
            # Parse and generate resume
            resume = parse_resume(input_path)
            result = generate_resume(resume, output_path, template_path)
            print(f"  ✓ Generated: {result.name}")

            # Check if resume is over one page
            estimated_pages = estimate_page_count(result)
            if estimated_pages > 1.0:
                print(
                    f"  ⚠ Warning: Resume appears to be {estimated_pages:.1f} pages long (recommended: 1 page)"
                )

            # ATS validation for resumes
            if validate_ats:
                ats_result = validate_ats_compatibility(result)
                print(format_validation_report(ats_result, verbose=verbose_ats))

        return True

    except Exception as e:
        print(f"  ✗ Error: {e}", file=sys.stderr)
        return False


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description="Generate ATS-compliant Word resumes and cover letters from Markdown files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                                  Generate all Resume*.md, CV*.md, and Cover_Letter*.md files
  %(prog)s --file Resume.md                 Generate a single resume
  %(prog)s --file Cover_Letter_Company.md   Generate a single cover letter
  %(prog)s --template custom.yaml           Use a custom styling template
  %(prog)s --input ./input                  Specify input directory
  %(prog)s --output ./output                Specify output directory
        """,
    )

    parser.add_argument(
        "--file",
        "-f",
        type=str,
        help="Process a single markdown file instead of all resume files",
    )

    parser.add_argument(
        "--template",
        "-t",
        type=str,
        default="templates/default.yaml",
        help="Path to YAML template file (default: templates/default.yaml)",
    )

    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="Output directory for generated documents (default: same as input directory, or data/)",
    )

    parser.add_argument(
        "--input",
        "-i",
        type=str,
        default="data",
        help="Input directory to search for resume files (default: data)",
    )

    parser.add_argument(
        "--no-ats-check",
        action="store_true",
        help="Disable ATS compatibility validation",
    )

    parser.add_argument(
        "--ats-verbose",
        "-v",
        action="store_true",
        help="Show detailed ATS validation messages including recommendations",
    )

    args = parser.parse_args()

    # Resolve paths
    base_dir = Path(args.input).resolve()

    # Output directory logic (in priority order):
    # 1. Use CLI argument if provided
    # 2. Use same as input directory if processing specific file or finding files
    # 3. Fallback to data directory
    if args.output:
        # CLI argument provided - use it
        if Path(args.output).is_absolute():
            output_dir = Path(args.output)
        else:
            output_dir = Path.cwd() / args.output
    else:
        # No CLI argument - use input directory (base_dir)
        output_dir = base_dir

    template_path = Path(args.template)

    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)

    # Determine which files to process
    if args.file:
        # If file path is absolute or contains directory separators, use it directly
        # Otherwise, look for it in base_dir
        file_path = Path(args.file)
        if not file_path.is_absolute():
            # Check if file exists relative to current directory first
            if file_path.exists():
                file_path = file_path.resolve()
            else:
                # Try relative to base_dir
                file_path = base_dir / args.file

        if not file_path.exists():
            print(f"Error: File not found: {file_path}", file=sys.stderr)
            sys.exit(1)
        resume_files = [file_path]
    else:
        resume_files = find_resume_files(base_dir)
        if not resume_files:
            print(f"No resume files found in: {base_dir}", file=sys.stderr)
            print("Looking for files matching: Resume*.md, CV*.md")
            sys.exit(1)

    print(f"Resume Generator")
    print(f"================")
    print(f"Source directory: {base_dir}")
    print(f"Output directory: {output_dir}")
    if template_path:
        print(f"Template: {template_path}")
    print(f"ATS validation: {'disabled' if args.no_ats_check else 'enabled'}")
    print(f"Files to process: {len(resume_files)}")
    print()

    # Process each file
    success_count = 0
    for resume_file in resume_files:
        if process_resume(
            resume_file,
            output_dir,
            template_path,
            validate_ats=not args.no_ats_check,
            verbose_ats=args.ats_verbose,
        ):
            success_count += 1

    print()
    print(
        f"Completed: {success_count}/{len(resume_files)} files generated successfully"
    )

    if success_count < len(resume_files):
        sys.exit(1)


if __name__ == "__main__":
    main()
