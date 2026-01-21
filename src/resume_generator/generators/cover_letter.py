"""
Cover Letter Generator for Resume Generator

Generates professional Word documents from parsed cover letter data.
"""

from pathlib import Path
from typing import Optional

from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

from ..models import CoverLetter
from .base import Template, BaseDocumentGenerator


class CoverLetterGenerator(BaseDocumentGenerator):
    """Generates Word documents from parsed cover letter data."""
    
    def generate(self, cover_letter: CoverLetter, output_path: str | Path) -> Path:
        """Generate a Word document from a parsed cover letter."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.doc = Document()
        # Cover letters use slightly larger margins
        self._set_margins(top=0.75, bottom=0.75, left=0.75, right=0.75)
        
        # Add cover letter content
        self._add_name(cover_letter.name)
        self._add_contact(cover_letter.contact)
        self._add_spacing(Pt(12))  # Space after contact
        
        if cover_letter.date:
            self._add_date(cover_letter.date)
            self._add_spacing(Pt(12))
        
        # Recipient information
        if cover_letter.recipient_name:
            self._add_text_line(cover_letter.recipient_name)
        if cover_letter.recipient_company:
            self._add_text_line(cover_letter.recipient_company)
        if cover_letter.recipient_position:
            self._add_text_line(cover_letter.recipient_position)
        
        if cover_letter.recipient_name or cover_letter.recipient_company:
            self._add_spacing(Pt(12))
        
        # Salutation
        self._add_text_line(cover_letter.salutation)
        self._add_spacing(Pt(6))
        
        # Body paragraphs
        for paragraph in cover_letter.body_paragraphs:
            self._add_body_paragraph(paragraph)
            self._add_spacing(Pt(6))
        
        # Closing
        self._add_closing(cover_letter.closing)
        if cover_letter.signature_name:
            self._add_text_line(cover_letter.signature_name)
        
        self.doc.save(output_path)
        return output_path
    
    def _add_name(self, name: str):
        """Add the name header."""
        font_config = self.template.get('fonts', 'name', default={})
        
        para = self._create_paragraph(
            alignment=WD_ALIGN_PARAGRAPH.LEFT,
            space_after=Pt(2)
        )
        self._add_styled_run(para, name, font_config)
    
    def _add_contact(self, contact):
        """Add contact information line."""
        font_config = self.template.get('fonts', 'body', default={})
        
        para = self._create_paragraph(alignment=WD_ALIGN_PARAGRAPH.LEFT)
        self._add_text_runs(para, contact.parts, font_config)
    
    def _add_date(self, date: str):
        """Add date line."""
        font_config = self.template.get('fonts', 'body', default={})
        
        para = self._create_paragraph(alignment=WD_ALIGN_PARAGRAPH.LEFT)
        self._add_styled_run(para, date, font_config)
    
    def _add_text_line(self, text: str):
        """Add a simple text line."""
        font_config = self.template.get('fonts', 'body', default={})
        
        para = self._create_paragraph(alignment=WD_ALIGN_PARAGRAPH.LEFT)
        self._add_styled_run(para, text, font_config)
    
    def _add_body_paragraph(self, paragraph_runs: list):
        """Add a body paragraph with formatted text runs."""
        font_config = self.template.get('fonts', 'body', default={})
        
        para = self._create_paragraph(alignment=WD_ALIGN_PARAGRAPH.LEFT)
        para.paragraph_format.line_spacing = 1.15  # Slightly more spacing for readability
        
        self._add_text_runs(para, paragraph_runs, font_config)
    
    def _add_closing(self, closing: str):
        """Add closing line with extra space before."""
        font_config = self.template.get('fonts', 'body', default={})
        
        para = self._create_paragraph(
            alignment=WD_ALIGN_PARAGRAPH.LEFT,
            space_before=Pt(12)
        )
        self._add_styled_run(para, closing, font_config)


def generate_cover_letter(cover_letter: CoverLetter, output_path: str | Path,
                          template_path: Optional[str | Path] = None) -> Path:
    """Convenience function to generate a cover letter document."""
    template = Template(template_path)
    generator = CoverLetterGenerator(template)
    return generator.generate(cover_letter, output_path)
