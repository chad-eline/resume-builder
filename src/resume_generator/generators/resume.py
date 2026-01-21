"""
Resume Generator for Resume Generator

Generates ATS-compliant Word documents from parsed resume data.
"""

from pathlib import Path
from typing import Optional

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from ..models import Resume, Section, JobEntry, BulletPoint, ContactInfo
from .base import Template, BaseDocumentGenerator


class ResumeGenerator(BaseDocumentGenerator):
    """Generates Word documents from parsed resume data."""
    
    def generate(self, resume: Resume, output_path: str | Path) -> Path:
        """Generate a Word document from a parsed resume."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.doc = Document()
        self._set_margins()
        
        # Add resume content
        self._add_name(resume.name)
        if resume.title:
            self._add_title(resume.title)
        # If there's a tagline, contact gets minimal spacing; tagline gets the full spacing
        self._add_contact(resume.contact, has_tagline=bool(resume.tagline))
        if resume.tagline:
            self._add_tagline(resume.tagline)
        
        for section in resume.sections:
            self._add_section(section)
        
        self.doc.save(output_path)
        return output_path
    
    def _add_name(self, name: str):
        """Add the name header."""
        font_config = self.template.get('fonts', 'name', default={})
        spacing = self.template.get('spacing', default={})
        
        para = self._create_paragraph(
            alignment=WD_ALIGN_PARAGRAPH.CENTER,
            space_after=Pt(spacing.get('after_name', 0))
        )
        self._add_styled_run(para, name, font_config)
    
    def _add_title(self, title: str):
        """Add title/headline under name."""
        font_config = self.template.get('fonts', 'contact', default={})
        
        para = self._create_paragraph(alignment=WD_ALIGN_PARAGRAPH.CENTER)
        self._add_styled_run(para, title, font_config, italic=True)
    
    def _add_tagline(self, tagline: str):
        """Add skills tagline under contact."""
        font_config = self.template.get('fonts', 'contact', default={})
        spacing = self.template.get('spacing', default={})
        
        para = self._create_paragraph(
            alignment=WD_ALIGN_PARAGRAPH.CENTER,
            space_after=Pt(spacing.get('after_contact', 8))
        )
        self._add_styled_run(para, tagline, font_config)
    
    def _add_contact(self, contact: ContactInfo, has_tagline: bool = False):
        """Add contact information line."""
        font_config = self.template.get('fonts', 'contact', default={})
        spacing = self.template.get('spacing', default={})
        
        space_after = Pt(0) if has_tagline else Pt(spacing.get('after_contact', 8))
        para = self._create_paragraph(
            alignment=WD_ALIGN_PARAGRAPH.CENTER,
            space_after=space_after
        )
        self._add_text_runs(para, contact.parts, font_config)
    
    def _add_plain_text(self, bullet: BulletPoint):
        """Add plain text paragraph without bullet (for summary sections)."""
        font_config = self.template.get('fonts', 'body', default={})
        spacing = self.template.get('spacing', default={})
        
        para = self._create_paragraph(space_after=Pt(spacing.get('after_bullet', 2)))
        self._add_text_runs(para, bullet.runs, font_config)
    
    def _add_section(self, section: Section):
        """Add a resume section."""
        font_config = self.template.get('fonts', 'section_header', default={})
        spacing = self.template.get('spacing', default={})
        line_config = self.template.get('horizontal_line', default={})
        
        # Section header with underline
        para = self._create_paragraph(
            space_before=Pt(spacing.get('before_section', 8)),
            space_after=Pt(spacing.get('after_section', 4))
        )
        self._add_styled_run(para, section.name.upper(), font_config)
        
        # Add bottom border directly to section header paragraph
        if line_config.get('enabled', True):
            pPr = para._p.get_or_add_pPr()
            pBdr = OxmlElement('w:pBdr')
            bottom = OxmlElement('w:bottom')
            bottom.set(qn('w:val'), 'single')
            bottom.set(qn('w:sz'), str(int(line_config.get('width', 0.75) * 8)))
            bottom.set(qn('w:space'), '1')
            bottom.set(qn('w:color'), line_config.get('color', '000000'))
            pBdr.append(bottom)
            pPr.append(pBdr)
        
        # Add jobs if present
        for job in section.jobs:
            self._add_job(job)
        
        # Add standalone content (for sections like Skills, Summary without job headers)
        # Check if this is a non-bulleted section
        section_lower = section.name.lower()
        no_bullets_sections = [
            'summary', 'professional summary', 'profile', 'objective',
            'skills', 'technical skills', 'core competencies',
            'education', 'education & certifications', 'certifications',
        ]
        is_no_bullets = any(s in section_lower for s in no_bullets_sections)
        for bullet in section.bullets:
            if is_no_bullets:
                self._add_plain_text(bullet)
            else:
                self._add_bullet(bullet)
    
    def _add_job(self, job: JobEntry):
        """Add a job entry."""
        font_config = self.template.get('fonts', 'job_header', default={})
        spacing = self.template.get('spacing', default={})
        job_format = self.template.get('job_header_format', default='pipes')
        separator_color = self.template.get('separator_color', default='646464')
        
        para = self._create_paragraph(
            space_before=Pt(spacing.get('after_section', 4)),
            space_after=Pt(spacing.get('after_job_header', 3))
        )
        
        # Job title (bold)
        self._add_styled_run(para, job.title, font_config, bold=True)
        
        if job_format == 'pipes':
            # Pipe-separated format: Title | Company | Location | Dates
            if job.company:
                sep = para.add_run("  |  ")
                sep.font.size = Pt(font_config.get('size', 10.5))
                sep.font.color.rgb = self._hex_to_rgb(separator_color)
                self._add_styled_run(para, job.company, font_config)
            
            if job.location:
                sep = para.add_run("  |  ")
                sep.font.size = Pt(font_config.get('size', 10.5))
                sep.font.color.rgb = self._hex_to_rgb(separator_color)
                self._add_styled_run(para, job.location, font_config)
            
            if job.dates:
                sep = para.add_run("  |  ")
                sep.font.size = Pt(font_config.get('size', 10.5))
                sep.font.color.rgb = self._hex_to_rgb(separator_color)
                self._add_styled_run(para, job.dates, font_config, italic=True)
        else:
            # Dash format: Title — Company, Location (Dates)
            if job.company:
                company_text = f" — {job.company}"
                if job.location:
                    company_text += f", {job.location}"
                self._add_styled_run(para, company_text, font_config)
            
            if job.dates:
                self._add_styled_run(para, f" ({job.dates})", font_config)
        
        # Bullets
        for bullet in job.bullets:
            self._add_bullet(bullet)
    
    def _add_bullet(self, bullet: BulletPoint):
        """Add a bullet point."""
        font_config = self.template.get('fonts', 'body', default={})
        spacing = self.template.get('spacing', default={})
        
        para = self._create_paragraph(space_after=Pt(spacing.get('after_bullet', 2)))
        para.paragraph_format.left_indent = Inches(0.25)
        
        # Add bullet character
        bullet_run = para.add_run("• ")
        bullet_run.font.name = font_config.get('name', 'Calibri')
        bullet_run.font.size = Pt(font_config.get('size', 10.5))
        
        self._add_text_runs(para, bullet.runs, font_config)


def generate_resume(resume: Resume, output_path: str | Path, 
                   template_path: Optional[str | Path] = None) -> Path:
    """Convenience function to generate a resume document."""
    template = Template(template_path)
    generator = ResumeGenerator(template)
    return generator.generate(resume, output_path)
