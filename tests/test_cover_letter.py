"""
Tests for cover letter parsing and generation.
"""

import pytest
from pathlib import Path

from resume_generator.parsers import CoverLetterParser, parse_cover_letter


class TestCoverLetterParser:
    """Test suite for CoverLetterParser class."""
    
    def test_parse_name(self):
        """Test extracting name from cover letter header."""
        content = """**John Smith**
john@email.com | Boston, MA

January 1, 2026

Dear Hiring Manager,

Test paragraph.

Sincerely,

John Smith"""
        
        parser = CoverLetterParser()
        cover_letter = parser.parse_content(content)
        
        assert cover_letter.name == "John Smith"
    
    def test_parse_contact_info(self):
        """Test parsing contact information with multi-line format."""
        content = """**Jane Doe**
jane@email.com
New York, NY
[LinkedIn](https://linkedin.com/in/jane)

January 15, 2026

Dear Hiring Manager,

Test paragraph.

Sincerely,

Jane Doe"""
        
        parser = CoverLetterParser()
        cover_letter = parser.parse_content(content)
        
        # Multi-line contact format: parts joined with ' | ' separators
        # [email, ' | ', location, ' | ', LinkedIn link]
        assert len(cover_letter.contact.parts) == 5
        assert cover_letter.contact.parts[0].text == "jane@email.com"
        assert cover_letter.contact.parts[2].text == "New York, NY"
        assert cover_letter.contact.parts[4].link.text == "LinkedIn"
        assert cover_letter.contact.parts[4].link.url == "https://linkedin.com/in/jane"
    
    def test_parse_date(self):
        """Test extracting date."""
        content = """**John Smith**
john@email.com

January 15, 2026

Dear Hiring Manager,

Test paragraph.

Sincerely,

John Smith"""
        
        parser = CoverLetterParser()
        cover_letter = parser.parse_content(content)
        
        assert cover_letter.date == "January 15, 2026"
    
    def test_parse_recipient(self):
        """Test parsing recipient information."""
        content = """**John Smith**
john@email.com

January 1, 2026

Jane Doe
Tech Corp
Senior Hiring Manager

Dear Hiring Manager,

Test paragraph.

Sincerely,

John Smith"""
        
        parser = CoverLetterParser()
        cover_letter = parser.parse_content(content)
        
        assert cover_letter.recipient_name == "Jane Doe"
        assert cover_letter.recipient_company == "Tech Corp"
        assert cover_letter.recipient_position == "Senior Hiring Manager"
    
    def test_parse_salutation(self):
        """Test extracting salutation."""
        content = """**John Smith**
john@email.com

January 1, 2026

Dear Hiring Manager,

Test paragraph.

Sincerely,

John Smith"""
        
        parser = CoverLetterParser()
        cover_letter = parser.parse_content(content)
        
        assert cover_letter.salutation == "Dear Hiring Manager,"
    
    def test_parse_body_paragraphs(self):
        """Test parsing body paragraphs with formatting."""
        content = """**John Smith**
john@email.com

January 1, 2026

Dear Hiring Manager,

I am excited to apply for this position. I have **5 years** of experience.

In my current role, I work with **Python** and **SQL**. Visit my [portfolio](https://example.com).

Thank you for your consideration.

Sincerely,

John Smith"""
        
        parser = CoverLetterParser()
        cover_letter = parser.parse_content(content)
        
        assert len(cover_letter.body_paragraphs) == 3
        
        # Check first paragraph
        first_para = cover_letter.body_paragraphs[0]
        assert any("5 years" in run.text and run.bold for run in first_para)
        
        # Check second paragraph has link
        second_para = cover_letter.body_paragraphs[1]
        assert any(run.link and run.link.url == "https://example.com" for run in second_para)
    
    def test_parse_closing_and_signature(self):
        """Test extracting closing and signature."""
        content = """**John Smith**
john@email.com

January 1, 2026

Dear Hiring Manager,

Test paragraph.

Sincerely,

John Smith"""
        
        parser = CoverLetterParser()
        cover_letter = parser.parse_content(content)
        
        # Closing without comma - parser strips whitespace
        assert cover_letter.closing == "Sincerely"
        assert cover_letter.signature_name == "John Smith"
    
    def test_minimal_cover_letter(self):
        """Test parsing minimal cover letter without optional fields."""
        content = """**John Smith**
john@email.com

Dear Hiring Manager,

Test paragraph.

Sincerely,

John Smith"""
        
        parser = CoverLetterParser()
        cover_letter = parser.parse_content(content)
        
        assert cover_letter.name == "John Smith"
        # Parser sets empty string instead of None for missing date
        assert cover_letter.date == ""
        assert cover_letter.recipient_name == ""
        assert len(cover_letter.body_paragraphs) >= 1
    
    def test_parse_cover_letter_convenience_function(self, tmp_path):
        """Test the parse_cover_letter convenience function."""
        content = """**Test User**
test@email.com

January 1, 2026

Dear Hiring Manager,

Test content.

Sincerely,

Test User"""
        
        # Write to temp file
        test_file = tmp_path / "Cover_Letter_Test.md"
        test_file.write_text(content)
        
        # Parse using convenience function
        cover_letter = parse_cover_letter(test_file)
        
        assert cover_letter.name == "Test User"
        assert cover_letter.date == "January 1, 2026"
