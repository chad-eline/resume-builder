"""
Cover Letter Parser for Resume Generator

Parses cover letter markdown files into structured data for Word document generation.

Expected Markdown Format:
- Lines 1-6: Header with name, address, contact, date, recipient, position
- Body: Plain paragraphs (no sections, no bullets)
- Closing: Sincerely, Name
"""

import re
from pathlib import Path

from ..models import TextRun, ContactInfo, CoverLetter
from .base import BaseParser


class CoverLetterParser(BaseParser):
    """Parser for cover letter markdown files."""
    
    def parse_file(self, filepath: str | Path) -> CoverLetter:
        """Parse a markdown file into a CoverLetter structure."""
        filepath = Path(filepath)
        if not filepath.exists():
            raise FileNotFoundError(f"Cover letter file not found: {filepath}")
        
        content = filepath.read_text(encoding='utf-8')
        return self.parse_content(content)
    
    def parse_content(self, content: str) -> CoverLetter:
        """Parse markdown content string into a CoverLetter structure."""
        lines = [l.rstrip() for l in content.strip().split('\n')]
        
        if len(lines) < 5:
            raise ValueError("Cover letter must have at least name, contact, date, recipient, and body")
        
        # Parse header section (first ~15 lines typically)
        header_end = 0
        name = ""
        contact_lines = []
        date = ""
        recipient_name = ""
        recipient_company = ""
        recipient_position = ""
        salutation = "Dear Hiring Manager,"
        
        # First line with ** is the name
        found_name = False
        found_date = False
        
        for i, line in enumerate(lines[:20]):
            line_stripped = line.strip()
            
            if not line_stripped:
                continue
            
            # Name line (bold)
            if line_stripped.startswith('**') and not found_name:
                name = self._extract_name(line_stripped)
                found_name = True
                continue
            
            # Date line (contains a year like 2026)
            if re.search(r'\b20\d{2}\b', line_stripped) and not found_date:
                date = line_stripped
                found_date = True
                continue
            
            # Salutation (Dear ...)
            if line_stripped.startswith('Dear'):
                salutation = line_stripped
                header_end = i + 1
                break
            
            # Contact lines (after name, before date)
            if found_name and not found_date:
                contact_lines.append(line_stripped)
                continue
            
            # Recipient information (after date, before salutation)
            if found_date and not line_stripped.startswith('Dear'):
                if not recipient_name:
                    recipient_name = line_stripped
                elif not recipient_company:
                    recipient_company = line_stripped
                elif not recipient_position:
                    recipient_position = line_stripped
                continue
        
        # Build contact info from all contact lines
        contact_info = self._build_contact_from_lines(contact_lines)
        
        # Parse body paragraphs (everything between salutation and closing)
        body_paragraphs = []
        closing = "Sincerely,"
        signature_name = name
        
        # Find closing (Sincerely, Best regards, etc.)
        closing_keywords = ['Sincerely', 'Best regards', 'Warm regards', 'Respectfully', 'Thank you']
        closing_line = -1
        
        for i in range(len(lines) - 1, header_end, -1):
            line = lines[i].strip()
            if any(keyword in line for keyword in closing_keywords):
                closing = line.rstrip(',')
                closing_line = i
                # Signature name is usually the line after closing
                if i + 1 < len(lines) and lines[i + 1].strip():
                    signature_name = lines[i + 1].strip()
                break
        
        # Parse body paragraphs
        current_paragraph = []
        for line in lines[header_end:closing_line if closing_line > 0 else len(lines)]:
            line_stripped = line.strip()
            
            # Empty line indicates paragraph break
            if not line_stripped:
                if current_paragraph:
                    body_paragraphs.append(current_paragraph)
                    current_paragraph = []
                continue
            
            # Parse inline formatting and add to current paragraph
            runs = self._parse_inline_formatting(line_stripped)
            if current_paragraph:
                # Add space before continuing paragraph
                current_paragraph.append(TextRun(text=' '))
            current_paragraph.extend(runs)
        
        # Don't forget last paragraph
        if current_paragraph:
            body_paragraphs.append(current_paragraph)
        
        return CoverLetter(
            name=name,
            contact=contact_info,
            date=date,
            recipient_name=recipient_name,
            recipient_company=recipient_company,
            recipient_position=recipient_position,
            salutation=salutation,
            body_paragraphs=body_paragraphs,
            closing=closing,
            signature_name=signature_name
        )


def parse_cover_letter(filepath: str | Path) -> CoverLetter:
    """Convenience function to parse a cover letter file."""
    parser = CoverLetterParser()
    return parser.parse_file(filepath)
