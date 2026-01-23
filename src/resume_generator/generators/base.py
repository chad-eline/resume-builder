"""
Base Generator for Resume Generator

Provides common document generation functionality using python-docx.
"""

from pathlib import Path
from typing import Optional

import yaml
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


class Template:
    """Document styling template loaded from YAML."""

    def __init__(self, template_path: Optional[str | Path] = None):
        self.config = self._load_template(template_path)

    def _load_template(self, template_path: Optional[str | Path]) -> dict:
        """Load template configuration from YAML file."""
        if template_path is None:
            # Use default template - look for it relative to project root
            # Try multiple possible locations
            possible_paths = [
                Path(__file__).parent.parent.parent.parent
                / "templates"
                / "default.yaml",  # From src/resume_generator/generators
                Path("templates/default.yaml"),  # Relative to working directory
            ]
            for default_path in possible_paths:
                if default_path.exists():
                    template_path = default_path
                    break
            else:
                return self._default_config()

        template_path = Path(template_path)
        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")

        with open(template_path, "r") as f:
            return yaml.safe_load(f)

    def _default_config(self) -> dict:
        """Return default configuration if no template file exists."""
        return {
            "document": {
                "margins": {"top": 0.4, "bottom": 0.4, "left": 0.5, "right": 0.5}
            },
            "fonts": {
                "name": {
                    "name": "Calibri",
                    "size": 18,
                    "bold": True,
                    "color": "000000",
                },
                "contact": {
                    "name": "Calibri",
                    "size": 9,
                    "bold": False,
                    "color": "000000",
                },
                "section_header": {
                    "name": "Calibri",
                    "size": 11,
                    "bold": True,
                    "color": "000000",
                },
                "job_header": {
                    "name": "Calibri",
                    "size": 10,
                    "bold": True,
                    "color": "000000",
                },
                "body": {
                    "name": "Calibri",
                    "size": 9,
                    "bold": False,
                    "color": "000000",
                },
            },
            "spacing": {
                "after_name": 2,
                "after_contact": 4,
                "before_section": 6,
                "after_section": 2,
                "after_job_header": 1,
                "after_bullet": 1,
                "line_spacing": 1.0,
            },
            "cover_letter": {
                "margins": {"top": 0.75, "bottom": 0.75, "left": 0.75, "right": 0.75},
                "spacing": {
                    "after_name": 2,
                    "after_contact": 12,
                    "after_date": 12,
                    "after_recipient": 12,
                    "after_salutation": 6,
                    "after_paragraph": 6,
                    "before_closing": 12,
                    "line_spacing": 1.15,
                },
            },
            "horizontal_line": {"enabled": True, "color": "000000", "width": 0.5},
            "links": {"color": "0563C1", "underline": True},
        }

    def get(self, *keys, default=None):
        """Get a nested configuration value."""
        value = self.config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value


class BaseDocumentGenerator:
    """Base class for document generators with common functionality."""

    def __init__(self, template: Optional[Template] = None):
        self.template = template or Template()
        self.doc: Optional[Document] = None

    def _set_margins(
        self,
        top: float = None,
        bottom: float = None,
        left: float = None,
        right: float = None,
    ):
        """Set document margins from template or override values."""
        margins = self.template.get("document", "margins", default={})
        for section in self.doc.sections:
            section.top_margin = Inches(
                top if top is not None else margins.get("top", 0.5)
            )
            section.bottom_margin = Inches(
                bottom if bottom is not None else margins.get("bottom", 0.5)
            )
            section.left_margin = Inches(
                left if left is not None else margins.get("left", 0.5)
            )
            section.right_margin = Inches(
                right if right is not None else margins.get("right", 0.5)
            )

    def _hex_to_rgb(self, hex_color: str) -> RGBColor:
        """Convert hex color string to RGBColor."""
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return RGBColor(r, g, b)

    def _add_hyperlink(
        self,
        paragraph,
        url: str,
        text: str,
        font_name: str,
        font_size: int,
        color: str,
        underline: bool,
    ):
        """Add a clickable hyperlink to a paragraph."""
        part = paragraph.part
        r_id = part.relate_to(
            url,
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
            is_external=True,
        )

        hyperlink = OxmlElement("w:hyperlink")
        hyperlink.set(qn("r:id"), r_id)

        new_run = OxmlElement("w:r")
        rPr = OxmlElement("w:rPr")

        # Font name
        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), font_name)
        rFonts.set(qn("w:hAnsi"), font_name)
        rPr.append(rFonts)

        # Font size
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(font_size * 2))  # Half-points
        rPr.append(sz)

        # Color
        c = OxmlElement("w:color")
        c.set(qn("w:val"), color)
        rPr.append(c)

        # Underline
        if underline:
            u = OxmlElement("w:u")
            u.set(qn("w:val"), "single")
            rPr.append(u)

        new_run.append(rPr)

        # Text
        t = OxmlElement("w:t")
        t.text = text
        new_run.append(t)

        hyperlink.append(new_run)
        paragraph._p.append(hyperlink)

    def _add_styled_run(
        self,
        paragraph,
        text: str,
        font_config: dict,
        bold: bool = None,
        italic: bool = False,
    ):
        """Add a styled text run to a paragraph."""
        run = paragraph.add_run(text)
        run.font.name = font_config.get("name", "Calibri")
        run.font.size = Pt(font_config.get("size", 11))
        run.font.bold = bold if bold is not None else font_config.get("bold", False)
        run.font.italic = italic
        run.font.color.rgb = self._hex_to_rgb(font_config.get("color", "000000"))
        return run

    def _add_text_runs(self, paragraph, text_runs: list, font_config: dict):
        """Add multiple text runs with formatting (bold, links) to a paragraph."""
        link_config = self.template.get("links", default={})

        for text_run in text_runs:
            if text_run.link:
                self._add_hyperlink(
                    paragraph,
                    text_run.link.url,
                    text_run.link.text,
                    font_config.get("name", "Calibri"),
                    font_config.get("size", 11),
                    link_config.get("color", "0563C1"),
                    link_config.get("underline", True),
                )
            else:
                self._add_styled_run(
                    paragraph, text_run.text, font_config, bold=text_run.bold
                )

    def _add_spacing(self, space: Pt):
        """Add vertical spacing paragraph."""
        para = self.doc.add_paragraph()
        para.paragraph_format.space_after = space
        para.paragraph_format.space_before = Pt(0)

    def _create_paragraph(
        self,
        alignment=WD_ALIGN_PARAGRAPH.LEFT,
        space_before: Pt = None,
        space_after: Pt = None,
    ):
        """Create a paragraph with common formatting."""
        para = self.doc.add_paragraph()
        para.alignment = alignment
        para.paragraph_format.space_before = space_before or Pt(0)
        para.paragraph_format.space_after = space_after or Pt(0)
        return para
