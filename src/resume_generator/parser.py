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
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class Link:
    """Represents a hyperlink."""
    text: str
    url: str


@dataclass
class TextRun:
    """A run of text with optional formatting."""
    text: str
    bold: bool = False
    link: Optional[Link] = None


@dataclass
class BulletPoint:
    """A bullet point with formatted text runs."""
    runs: list[TextRun] = field(default_factory=list)


@dataclass
class JobEntry:
    """A job or experience entry."""
    title: str
    company: str = ""
    location: str = ""
    dates: str = ""
    bullets: list[BulletPoint] = field(default_factory=list)


@dataclass
class Section:
    """A resume section (e.g., Experience, Education)."""
    name: str
    jobs: list[JobEntry] = field(default_factory=list)
    bullets: list[BulletPoint] = field(default_factory=list)  # For sections without job headers


@dataclass
class ContactInfo:
    """Parsed contact information."""
    parts: list[TextRun] = field(default_factory=list)


@dataclass
class Resume:
    """Complete parsed resume structure."""
    name: str
    contact: ContactInfo
    title: str = ""  # Optional title/headline under name
    tagline: str = ""  # Optional skills tagline
    sections: list[Section] = field(default_factory=list)


class MarkdownParser:
    """Parser for resume markdown files."""
    
    # Regex patterns
    BOLD_PATTERN = re.compile(r'\*\*(.+?)\*\*')
    LINK_PATTERN = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
    JOB_HEADER_PATTERN = re.compile(r'^\*\*(.+?)\*\*\s*[—–-]\s*(.+?)(?:,\s*(.+?))?\s*\(([^)]+)\)\s*$')
    H3_JOB_PATTERN = re.compile(r'^###\s+(.+?)\s*[—–-]\s*(.+?)(?:,\s*(.+?))?\s*\(([^)]+)\)\s*$')
    SECTION_HEADER_PATTERN = re.compile(r'^##\s+(.+)$')
    BULLET_PATTERN = re.compile(r'^[-*]\s+(.+)$')
    
    def __init__(self):
        self.resume: Optional[Resume] = None
    
    def parse_file(self, filepath: str | Path) -> Resume:
        """Parse a markdown file into a Resume structure."""
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"Resume file not found: {filepath}")
        
        content = filepath.read_text(encoding='utf-8')
        return self.parse_content(content)
    
    def parse_content(self, content: str) -> Resume:
        """Parse markdown content string into a Resume structure."""
        lines = content.strip().split('\n')
        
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
            if line.strip().startswith('##'):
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
            if '|' in line and ('@' in line or '(' in line):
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
        
        return Resume(name=name, contact=contact, title=title, tagline=tagline, sections=sections)
    
    def _extract_name(self, line: str) -> str:
        """Extract name from first line (expected format: **Name**)."""
        match = self.BOLD_PATTERN.search(line)
        if match:
            return match.group(1).strip()
        # Fallback: return the line stripped of markdown
        return line.strip().strip('*').strip('#').strip()
    
    def _parse_contact_line(self, line: str) -> ContactInfo:
        """Parse contact line with links and pipe separators."""
        contact = ContactInfo()
        
        # Split by pipe, preserving the separator
        parts = re.split(r'(\s*\|\s*)', line.strip())
        
        for part in parts:
            if not part.strip():
                continue
            
            if part.strip() == '|':
                contact.parts.append(TextRun(text=' | '))
                continue
            
            # Parse links and text within each part
            runs = self._parse_inline_formatting(part)
            contact.parts.extend(runs)
        
        return contact
    
    def _parse_inline_formatting(self, text: str) -> list[TextRun]:
        """Parse inline formatting (bold, links) into TextRuns."""
        runs = []
        remaining = text
        
        while remaining:
            # Find the earliest match
            link_match = self.LINK_PATTERN.search(remaining)
            bold_match = self.BOLD_PATTERN.search(remaining)
            
            earliest_match = None
            match_type = None
            
            if link_match and bold_match:
                if link_match.start() <= bold_match.start():
                    earliest_match = link_match
                    match_type = 'link'
                else:
                    earliest_match = bold_match
                    match_type = 'bold'
            elif link_match:
                earliest_match = link_match
                match_type = 'link'
            elif bold_match:
                earliest_match = bold_match
                match_type = 'bold'
            
            if earliest_match:
                # Add text before the match
                if earliest_match.start() > 0:
                    runs.append(TextRun(text=remaining[:earliest_match.start()]))
                
                if match_type == 'link':
                    link_text = earliest_match.group(1)
                    link_url = earliest_match.group(2)
                    runs.append(TextRun(
                        text=link_text,
                        link=Link(text=link_text, url=link_url)
                    ))
                else:  # bold
                    runs.append(TextRun(text=earliest_match.group(1), bold=True))
                
                remaining = remaining[earliest_match.end():]
            else:
                # No more matches, add remaining text
                if remaining:
                    runs.append(TextRun(text=remaining))
                break
        
        return runs
    
    def _parse_sections(self, lines: list[str]) -> list[Section]:
        """Parse the main content into sections."""
        sections = []
        current_section: Optional[Section] = None
        current_job: Optional[JobEntry] = None
        
        # Sections where we should look for job headers (experience-type sections)
        job_header_sections = ['experience', 'professional experience', 'work experience', 
                               'employment', 'work history', 'career history']
        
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
                job_match = self.H3_JOB_PATTERN.match(line_stripped) or self.JOB_HEADER_PATTERN.match(line_stripped)
                if job_match:
                    current_job = JobEntry(
                        title=job_match.group(1).strip(),
                        company=job_match.group(2).strip() if job_match.group(2) else "",
                        location=job_match.group(3).strip() if job_match.group(3) else "",
                        dates=job_match.group(4).strip() if job_match.group(4) else ""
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
