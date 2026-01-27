"""
Word Document Generator for Resume Generator

Generates ATS-compliant Word documents from parsed resume data using templates.
"""

from pathlib import Path
from typing import Optional

import yaml
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn, nsmap
from docx.oxml import OxmlElement

from .parser import Resume, Section, JobEntry, BulletPoint, TextRun, ContactInfo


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
                Path(__file__).parent.parent.parent / "templates" / "default.yaml",  # From src/resume_generator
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
        
        with open(template_path, 'r') as f:
            return yaml.safe_load(f)
    
    def _default_config(self) -> dict:
        """Return default configuration if no template file exists."""
        return {
            'document': {
                'margins': {'top': 0.4, 'bottom': 0.4, 'left': 0.5, 'right': 0.5}
            },
            'fonts': {
                'name': {'name': 'Calibri', 'size': 18, 'bold': True, 'color': '000000'},
                'contact': {'name': 'Calibri', 'size': 9, 'bold': False, 'color': '000000'},
                'section_header': {'name': 'Calibri', 'size': 11, 'bold': True, 'color': '000000'},
                'job_header': {'name': 'Calibri', 'size': 10, 'bold': True, 'color': '000000'},
                'body': {'name': 'Calibri', 'size': 9, 'bold': False, 'color': '000000'},
            },
            'spacing': {
                'after_name': 2,
                'after_contact': 4,
                'before_section': 6,
                'after_section': 2,
                'after_job_header': 1,
                'after_bullet': 1,
                'line_spacing': 1.0,
            },
            'horizontal_line': {'enabled': True, 'color': '000000', 'width': 0.5},
            'links': {'color': '0563C1', 'underline': True},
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


class ResumeGenerator:
    """Generates Word documents from parsed resume data."""
    
    def __init__(self, template: Optional[Template] = None):
        self.template = template or Template()
        self.doc: Optional[Document] = None
    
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
    
    def _set_margins(self):
        """Set document margins from template."""
        margins = self.template.get('document', 'margins', default={})
        for section in self.doc.sections:
            section.top_margin = Inches(margins.get('top', 0.4))
            section.bottom_margin = Inches(margins.get('bottom', 0.4))
            section.left_margin = Inches(margins.get('left', 0.5))
            section.right_margin = Inches(margins.get('right', 0.5))
    
    def _hex_to_rgb(self, hex_color: str) -> RGBColor:
        """Convert hex color string to RGBColor."""
        hex_color = hex_color.lstrip('#')
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        return RGBColor(r, g, b)
    
    def _add_name(self, name: str):
        """Add the name header."""
        font_config = self.template.get('fonts', 'name', default={})
        spacing = self.template.get('spacing', default={})
        
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(spacing.get('after_name', 0))
        para.paragraph_format.space_before = Pt(0)
        
        run = para.add_run(name)
        run.font.name = font_config.get('name', 'Calibri')
        run.font.size = Pt(font_config.get('size', 18))
        run.font.bold = font_config.get('bold', True)
        run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
    
    def _add_title(self, title: str):
        """Add title/headline under name."""
        font_config = self.template.get('fonts', 'contact', default={})
        
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(0)
        para.paragraph_format.space_before = Pt(0)
        
        run = para.add_run(title)
        run.font.name = font_config.get('name', 'Calibri')
        run.font.size = Pt(font_config.get('size', 10))
        run.font.italic = True
        run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
    
    def _add_tagline(self, tagline: str):
        """Add skills tagline under contact."""
        font_config = self.template.get('fonts', 'contact', default={})
        spacing = self.template.get('spacing', default={})
        
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(spacing.get('after_contact', 8))
        para.paragraph_format.space_before = Pt(0)
        
        run = para.add_run(tagline)
        run.font.name = font_config.get('name', 'Calibri')
        run.font.size = Pt(font_config.get('size', 10))
        run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
    
    def _add_contact(self, contact: ContactInfo, has_tagline: bool = False):
        """Add contact information line."""
        font_config = self.template.get('fonts', 'contact', default={})
        spacing = self.template.get('spacing', default={})
        link_config = self.template.get('links', default={})
        
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # If tagline follows, use minimal spacing; otherwise use full after_contact spacing
        if has_tagline:
            para.paragraph_format.space_after = Pt(0)
        else:
            para.paragraph_format.space_after = Pt(spacing.get('after_contact', 8))
        para.paragraph_format.space_before = Pt(0)
        
        for text_run in contact.parts:
            if text_run.link:
                self._add_hyperlink(
                    para, 
                    text_run.link.url, 
                    text_run.link.text,
                    font_config.get('name', 'Calibri'),
                    font_config.get('size', 9),
                    link_config.get('color', '0563C1'),
                    link_config.get('underline', True)
                )
            else:
                run = para.add_run(text_run.text)
                run.font.name = font_config.get('name', 'Calibri')
                run.font.size = Pt(font_config.get('size', 9))
                run.font.bold = text_run.bold or font_config.get('bold', False)
                run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
    
    def _add_hyperlink(self, paragraph, url: str, text: str, font_name: str, 
                       font_size: int, color: str, underline: bool):
        """Add a clickable hyperlink to a paragraph."""
        part = paragraph.part
        r_id = part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
        
        hyperlink = OxmlElement('w:hyperlink')
        hyperlink.set(qn('r:id'), r_id)
        
        new_run = OxmlElement('w:r')
        rPr = OxmlElement('w:rPr')
        
        # Font name
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:ascii'), font_name)
        rFonts.set(qn('w:hAnsi'), font_name)
        rPr.append(rFonts)
        
        # Font size
        sz = OxmlElement('w:sz')
        sz.set(qn('w:val'), str(font_size * 2))  # Half-points
        rPr.append(sz)
        
        # Color
        c = OxmlElement('w:color')
        c.set(qn('w:val'), color)
        rPr.append(c)
        
        # Underline
        if underline:
            u = OxmlElement('w:u')
            u.set(qn('w:val'), 'single')
            rPr.append(u)
        
        new_run.append(rPr)
        
        # Text
        t = OxmlElement('w:t')
        t.text = text
        new_run.append(t)
        
        hyperlink.append(new_run)
        paragraph._p.append(hyperlink)
    
    def _add_plain_text(self, bullet: BulletPoint):
        """Add plain text paragraph without bullet (for summary sections)."""
        font_config = self.template.get('fonts', 'body', default={})
        spacing = self.template.get('spacing', default={})
        link_config = self.template.get('links', default={})
        
        para = self.doc.add_paragraph()
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after = Pt(spacing.get('after_bullet', 2))
        
        for text_run in bullet.runs:
            if text_run.link:
                self._add_hyperlink(
                    para,
                    text_run.link.url,
                    text_run.link.text,
                    font_config.get('name', 'Calibri'),
                    font_config.get('size', 10.5),
                    link_config.get('color', '0563C1'),
                    link_config.get('underline', True)
                )
            else:
                run = para.add_run(text_run.text)
                run.font.name = font_config.get('name', 'Calibri')
                run.font.size = Pt(font_config.get('size', 10.5))
                run.font.bold = text_run.bold
                run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
    
    def _add_section(self, section: Section):
        """Add a resume section."""
        font_config = self.template.get('fonts', 'section_header', default={})
        spacing = self.template.get('spacing', default={})
        line_config = self.template.get('horizontal_line', default={})
        
        # Section header with underline
        para = self.doc.add_paragraph()
        para.paragraph_format.space_before = Pt(spacing.get('before_section', 8))
        para.paragraph_format.space_after = Pt(spacing.get('after_section', 4))
        
        run = para.add_run(section.name.upper())
        run.font.name = font_config.get('name', 'Calibri')
        run.font.size = Pt(font_config.get('size', 11))
        run.font.bold = font_config.get('bold', True)
        run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
        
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
        
        para = self.doc.add_paragraph()
        para.paragraph_format.space_before = Pt(spacing.get('after_section', 4))
        para.paragraph_format.space_after = Pt(spacing.get('after_job_header', 3))
        
        # Job title (bold)
        run = para.add_run(job.title)
        run.font.name = font_config.get('name', 'Calibri')
        run.font.size = Pt(font_config.get('size', 10.5))
        run.font.bold = True
        run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
        
        if job_format == 'pipes':
            # Pipe-separated format: Title | Company | Location | Dates
            if job.company:
                sep = para.add_run("  |  ")
                sep.font.size = Pt(font_config.get('size', 10.5))
                sep.font.color.rgb = self._hex_to_rgb(separator_color)
                
                run = para.add_run(job.company)
                run.font.name = font_config.get('name', 'Calibri')
                run.font.size = Pt(font_config.get('size', 10.5))
                run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
            
            if job.location:
                sep = para.add_run("  |  ")
                sep.font.size = Pt(font_config.get('size', 10.5))
                sep.font.color.rgb = self._hex_to_rgb(separator_color)
                
                run = para.add_run(job.location)
                run.font.name = font_config.get('name', 'Calibri')
                run.font.size = Pt(font_config.get('size', 10.5))
                run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
            
            if job.dates:
                sep = para.add_run("  |  ")
                sep.font.size = Pt(font_config.get('size', 10.5))
                sep.font.color.rgb = self._hex_to_rgb(separator_color)
                
                run = para.add_run(job.dates)
                run.font.name = font_config.get('name', 'Calibri')
                run.font.size = Pt(font_config.get('size', 10.5))
                run.font.italic = True
                run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
        else:
            # Dash format: Title — Company, Location (Dates)
            if job.company:
                company_text = f" — {job.company}"
                if job.location:
                    company_text += f", {job.location}"
                
                run = para.add_run(company_text)
                run.font.name = font_config.get('name', 'Calibri')
                run.font.size = Pt(font_config.get('size', 10.5))
                run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
            
            if job.dates:
                run = para.add_run(f" ({job.dates})")
                run.font.name = font_config.get('name', 'Calibri')
                run.font.size = Pt(font_config.get('size', 10.5))
                run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))
        
        # Bullets
        for bullet in job.bullets:
            self._add_bullet(bullet)
    
    def _add_bullet(self, bullet: BulletPoint):
        """Add a bullet point."""
        font_config = self.template.get('fonts', 'body', default={})
        spacing = self.template.get('spacing', default={})
        link_config = self.template.get('links', default={})
        
        para = self.doc.add_paragraph()
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after = Pt(spacing.get('after_bullet', 2))
        para.paragraph_format.left_indent = Inches(0.25)
        
        # Add bullet character
        bullet_run = para.add_run("• ")
        bullet_run.font.name = font_config.get('name', 'Calibri')
        bullet_run.font.size = Pt(font_config.get('size', 10.5))
        
        for text_run in bullet.runs:
            if text_run.link:
                self._add_hyperlink(
                    para,
                    text_run.link.url,
                    text_run.link.text,
                    font_config.get('name', 'Calibri'),
                    font_config.get('size', 10.5),
                    link_config.get('color', '0563C1'),
                    link_config.get('underline', True)
                )
            else:
                run = para.add_run(text_run.text)
                run.font.name = font_config.get('name', 'Calibri')
                run.font.size = Pt(font_config.get('size', 10.5))
                run.font.bold = text_run.bold
                run.font.color.rgb = self._hex_to_rgb(font_config.get('color', '000000'))


def generate_resume(resume: Resume, output_path: str | Path, 
                   template_path: Optional[str | Path] = None) -> Path:
    """Convenience function to generate a resume document."""
    template = Template(template_path)
    generator = ResumeGenerator(template)
    return generator.generate(resume, output_path)
