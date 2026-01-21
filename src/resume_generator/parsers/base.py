"""
Base Parser for Resume Generator

Provides common parsing functionality for markdown-based documents.
"""

import re
from pathlib import Path

from ..models import TextRun, Link, ContactInfo


class BaseParser:
    """Base class for markdown parsers with common functionality."""
    
    # Shared regex patterns
    BOLD_PATTERN = re.compile(r'\*\*(.+?)\*\*')
    LINK_PATTERN = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
    
    def parse_file(self, filepath: str | Path):
        """Parse a markdown file. Subclasses should override parse_content."""
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")
        
        content = filepath.read_text(encoding='utf-8')
        return self.parse_content(content)
    
    def parse_content(self, content: str):
        """Parse markdown content. Must be implemented by subclasses."""
        raise NotImplementedError("Subclasses must implement parse_content")
    
    def _extract_name(self, line: str) -> str:
        """Extract name from a line (expected format: **Name**)."""
        match = self.BOLD_PATTERN.search(line)
        if match:
            return match.group(1).strip()
        # Fallback: return the line stripped of markdown
        return line.strip().strip('*').strip('#').strip()
    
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
    
    def _build_contact_from_lines(self, contact_lines: list[str]) -> ContactInfo:
        """Build ContactInfo from multiple contact lines."""
        contact = ContactInfo()
        
        for i, line in enumerate(contact_lines):
            # Parse links and formatting in each line
            runs = self._parse_inline_formatting(line)
            
            # Add separator between lines (except last)
            if contact.parts and runs:
                contact.parts.append(TextRun(text=' | '))
            
            contact.parts.extend(runs)
        
        return contact
