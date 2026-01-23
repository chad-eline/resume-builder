"""
Markdown Parser for Resume Generator

Parses resume markdown files into structured data for Word document generation.

Expected Markdown Format:
- Line 1: **Name** (bold)
- Line 2: Contact info with | separators, [Link](url) format for hyperlinks
- ## H2: Section headers (creates new sections dynamically)
- ### H3 or **Job Title** — Company, Location (Dates): Job entries
- - : Bullet points with optional **bold** emphasis
"""

import re
from pathlib import Path
from typing import Optional

from ..models import TextRun, BulletPoint, JobEntry, Section, ContactInfo, Resume
from .base import BaseParser


class MarkdownParser(BaseParser):
    """Parser for resume markdown files."""

    # Resume-specific patterns
    JOB_HEADER_PATTERN = re.compile(
        r"^\*\*(.+?)\*\*\s*[—–-]\s*(.+?)(?:,\s*(.+?))?\s*\(([^)]+)\)\s*$"
    )
    H3_JOB_PATTERN = re.compile(
        r"^###\s+(.+?)\s*[—–-]\s*(.+?)(?:,\s*(.+?))?\s*\(([^)]+)\)\s*$"
    )
    SECTION_HEADER_PATTERN = re.compile(r"^##\s+(.+)$")
    BULLET_PATTERN = re.compile(r"^[-*]\s+(.+)$")

    def __init__(self):
        self.resume: Optional[Resume] = None

    def parse_file(self, filepath: str | Path) -> Resume:
        """Parse a markdown file into a Resume structure."""
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"Resume file not found: {filepath}")

        content = filepath.read_text(encoding="utf-8")
        return self.parse_content(content)

    def parse_content(self, content: str) -> Resume:
        """Parse markdown content string into a Resume structure."""
        lines = content.strip().split("\n")

        if len(lines) < 2:
            raise ValueError("Resume must have at least a name and contact line")

        # Parse name from first line
        name = self._extract_name(lines[0])

        # Find header lines before first section (##)
        # Expected formats:
        # 1. Name / Contact / Sections
        # 2. Name / Title / Contact / Sections
        # 3. Name / Title / Contact / Tagline / Sections
        header_end = 1
        for i, line in enumerate(lines[1:], start=1):
            if line.strip().startswith("##"):
                header_end = i
                break
            if i > 10:  # Safety limit
                header_end = i
                break

        header_lines = [l.strip() for l in lines[1:header_end] if l.strip()]

        # Detect which line is contact (has | separators or email pattern)
        title = ""
        tagline = ""
        contact_line = ""

        for i, line in enumerate(header_lines):
            # Contact line typically has | separators and email/phone
            if "|" in line and ("@" in line or "(" in line):
                contact_line = line
                # Lines before contact are title
                if i > 0:
                    title = header_lines[0]
                # Lines after contact are tagline
                if i < len(header_lines) - 1:
                    tagline = header_lines[i + 1]
                break

        # Fallback: first line is contact if no | pattern found
        if not contact_line and header_lines:
            contact_line = header_lines[0]

        contact = self._parse_contact_line(contact_line)

        # Parse sections
        sections = self._parse_sections(lines[header_end:])

        return Resume(
            name=name, contact=contact, title=title, tagline=tagline, sections=sections
        )

    def _parse_sections(self, lines: list[str]) -> list[Section]:
        """Parse the main content into sections."""
        sections = []
        current_section: Optional[Section] = None
        current_job: Optional[JobEntry] = None

        # Sections where we should look for job headers (experience-type sections)
        job_header_sections = [
            "experience",
            "professional experience",
            "work experience",
            "employment",
            "work history",
            "career history",
        ]

        for line in lines:
            line_stripped = line.strip()

            if not line_stripped:
                continue

            # Check for section header (## Header)
            section_match = self.SECTION_HEADER_PATTERN.match(line_stripped)
            if section_match:
                if current_section:
                    sections.append(current_section)
                current_section = Section(name=section_match.group(1).strip())
                current_job = None
                continue

            # Check for job header only in experience-type sections
            is_job_section = current_section and any(
                s in current_section.name.lower() for s in job_header_sections
            )

            if is_job_section:
                job_match = self.H3_JOB_PATTERN.match(
                    line_stripped
                ) or self.JOB_HEADER_PATTERN.match(line_stripped)
                if job_match:
                    current_job = JobEntry(
                        title=job_match.group(1).strip(),
                        company=(
                            job_match.group(2).strip() if job_match.group(2) else ""
                        ),
                        location=(
                            job_match.group(3).strip() if job_match.group(3) else ""
                        ),
                        dates=job_match.group(4).strip() if job_match.group(4) else "",
                    )
                    if current_section:
                        current_section.jobs.append(current_job)
                    continue

            # Check for bullet point
            bullet_match = self.BULLET_PATTERN.match(line_stripped)
            if bullet_match:
                bullet_text = bullet_match.group(1)
                runs = self._parse_inline_formatting(bullet_text)
                bullet = BulletPoint(runs=runs)

                if current_job:
                    current_job.bullets.append(bullet)
                elif current_section:
                    current_section.bullets.append(bullet)
                continue

            # Handle plain text lines (could be education entries, skills, etc.)
            if current_section:
                # Treat as a bullet without the dash
                runs = self._parse_inline_formatting(line_stripped)
                current_section.bullets.append(BulletPoint(runs=runs))

        # Don't forget the last section
        if current_section:
            sections.append(current_section)

        return sections


def parse_resume(filepath: str | Path) -> Resume:
    """Convenience function to parse a resume file."""
    parser = MarkdownParser()
    return parser.parse_file(filepath)
