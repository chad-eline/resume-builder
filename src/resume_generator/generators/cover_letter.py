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

        # Get cover letter config with fallbacks to document defaults
        cl_margins = self.template.get("cover_letter", "margins", default={})
        doc_margins = self.template.get("document", "margins", default={})
        cl_spacing = self.template.get("cover_letter", "spacing", default={})

        # Set margins from cover letter config, fallback to document config
        self._set_margins(
            top=cl_margins.get("top", doc_margins.get("top", 0.75)),
            bottom=cl_margins.get("bottom", doc_margins.get("bottom", 0.75)),
            left=cl_margins.get("left", doc_margins.get("left", 0.75)),
            right=cl_margins.get("right", doc_margins.get("right", 0.75)),
        )

        # Add cover letter content
        self._add_name(cover_letter.name)
        self._add_contact(cover_letter.contact)
        self._add_spacing(Pt(cl_spacing.get("after_contact", 12)))

        if cover_letter.date:
            self._add_date(cover_letter.date)
            self._add_spacing(Pt(cl_spacing.get("after_date", 12)))

        # Recipient information
        if cover_letter.recipient_name:
            self._add_text_line(cover_letter.recipient_name)
        if cover_letter.recipient_company:
            self._add_text_line(cover_letter.recipient_company)
        if cover_letter.recipient_position:
            self._add_text_line(cover_letter.recipient_position)

        if cover_letter.recipient_name or cover_letter.recipient_company:
            self._add_spacing(Pt(cl_spacing.get("after_recipient", 12)))

        # Salutation
        self._add_text_line(cover_letter.salutation)
        self._add_spacing(Pt(cl_spacing.get("after_salutation", 6)))

        # Body paragraphs
        for paragraph in cover_letter.body_paragraphs:
            self._add_body_paragraph(paragraph)
            self._add_spacing(Pt(cl_spacing.get("after_paragraph", 6)))

        # Closing
        self._add_closing(cover_letter.closing)
        if cover_letter.signature_name:
            self._add_text_line(cover_letter.signature_name)

        self.doc.save(output_path)
        return output_path

    def _add_name(self, name: str):
        """Add the name header."""
        font_config = self.template.get("fonts", "name", default={})
        cl_spacing = self.template.get("cover_letter", "spacing", default={})

        para = self._create_paragraph(
            alignment=WD_ALIGN_PARAGRAPH.LEFT,
            space_after=Pt(cl_spacing.get("after_name", 2)),
        )
        self._add_styled_run(para, name, font_config)

    def _add_contact(self, contact):
        """Add contact information line."""
        font_config = self.template.get("fonts", "body", default={})

        para = self._create_paragraph(alignment=WD_ALIGN_PARAGRAPH.LEFT)
        self._add_text_runs(para, contact.parts, font_config)

    def _add_date(self, date: str):
        """Add date line."""
        font_config = self.template.get("fonts", "body", default={})

        para = self._create_paragraph(alignment=WD_ALIGN_PARAGRAPH.LEFT)
        self._add_styled_run(para, date, font_config)

    def _add_text_line(self, text: str):
        """Add a simple text line."""
        font_config = self.template.get("fonts", "body", default={})

        para = self._create_paragraph(alignment=WD_ALIGN_PARAGRAPH.LEFT)
        self._add_styled_run(para, text, font_config)

    def _add_body_paragraph(self, paragraph_runs: list):
        """Add a body paragraph with formatted text runs."""
        font_config = self.template.get("fonts", "body", default={})
        cl_spacing = self.template.get("cover_letter", "spacing", default={})

        para = self._create_paragraph(alignment=WD_ALIGN_PARAGRAPH.LEFT)
        para.paragraph_format.line_spacing = cl_spacing.get("line_spacing", 1.15)

        self._add_text_runs(para, paragraph_runs, font_config)

    def _add_closing(self, closing: str):
        """Add closing line with extra space before."""
        font_config = self.template.get("fonts", "body", default={})
        cl_spacing = self.template.get("cover_letter", "spacing", default={})

        para = self._create_paragraph(
            alignment=WD_ALIGN_PARAGRAPH.LEFT,
            space_before=Pt(cl_spacing.get("before_closing", 12)),
        )
        self._add_styled_run(para, closing, font_config)


def generate_cover_letter(
    cover_letter: CoverLetter,
    output_path: str | Path,
    template_path: Optional[str | Path] = None,
) -> Path:
    """Convenience function to generate a cover letter document."""
    template = Template(template_path)
    generator = CoverLetterGenerator(template)
    return generator.generate(cover_letter, output_path)
