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

from resume_generator.parser import parse_resume
from resume_generator.generator import generate_resume


def find_resume_files(directory: Path) -> list[Path]:
    """Find all resume markdown files in the directory."""
    resume_files = []
    
    for pattern in ['Resume*.md', 'CV*.md']:
        resume_files.extend(directory.glob(pattern))
    
    # Filter out any non-resume files and sort
    resume_files = sorted(set(resume_files))
    return resume_files


def generate_output_filename(input_path: Path, output_dir: Path) -> Path:
    """Generate output filename from input markdown file."""
    # Convert Resume_Data_Science.md -> Resume_Data_Science.docx
    stem = input_path.stem
    return output_dir / f"{stem}.docx"


def process_resume(input_path: Path, output_dir: Path, template_path: Path = None) -> bool:
    """Process a single resume file."""
    try:
        print(f"Processing: {input_path.name}")
        
        # Parse the markdown file
        resume = parse_resume(input_path)
        
        # Generate output path
        output_path = generate_output_filename(input_path, output_dir)
        
        # Generate the Word document
        result = generate_resume(resume, output_path, template_path)
        
        print(f"  ✓ Generated: {result.name}")
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {e}", file=sys.stderr)
        return False


def main():
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        description='Generate ATS-compliant Word resumes from Markdown files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                          Generate all Resume*.md and CV*.md files
  %(prog)s --file Resume.md         Generate a single resume
  %(prog)s --template custom.yaml   Use a custom styling template
  %(prog)s --output ./output        Specify output directory
        """
    )
    
    parser.add_argument(
        '--file', '-f',
        type=str,
        help='Process a single markdown file instead of all resume files'
    )
    
    parser.add_argument(
        '--template', '-t',
        type=str,
        help='Path to custom YAML template file'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        default='docs',
        help='Output directory for generated documents (default: docs)'
    )
    
    parser.add_argument(
        '--directory', '-d',
        type=str,
        default='data',
        help='Directory to search for resume files (default: data)'
    )
    
    args = parser.parse_args()
    
    # Resolve paths
    base_dir = Path(args.directory).resolve()
    output_dir = base_dir / args.output
    template_path = Path(args.template) if args.template else None
    
    # Ensure output directory exists
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Determine which files to process
    if args.file:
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
    print(f"Files to process: {len(resume_files)}")
    print()
    
    # Process each file
    success_count = 0
    for resume_file in resume_files:
        if process_resume(resume_file, output_dir, template_path):
            success_count += 1
    
    print()
    print(f"Completed: {success_count}/{len(resume_files)} files generated successfully")
    
    if success_count < len(resume_files):
        sys.exit(1)


if __name__ == '__main__':
    main()
