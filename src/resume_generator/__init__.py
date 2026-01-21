"""Resume Generator - Create ATS-compliant Word resumes from Markdown files."""

__version__ = "1.0.0"

# Re-export main components for convenient imports
from .models import (
    Link,
    TextRun,
    BulletPoint,
    JobEntry,
    Section,
    ContactInfo,
    Resume,
    CoverLetter,
)

from .parsers import (
    BaseParser,
    MarkdownParser,
    parse_resume,
    CoverLetterParser,
    parse_cover_letter,
)

from .generators import (
    Template,
    BaseDocumentGenerator,
    ResumeGenerator,
    generate_resume,
    CoverLetterGenerator,
    generate_cover_letter,
)

__all__ = [
    # Models
    "Link",
    "TextRun",
    "BulletPoint",
    "JobEntry",
    "Section",
    "ContactInfo",
    "Resume",
    "CoverLetter",
    # Parsers
    "BaseParser",
    "MarkdownParser",
    "parse_resume",
    "CoverLetterParser",
    "parse_cover_letter",
    # Generators
    "Template",
    "BaseDocumentGenerator",
    "ResumeGenerator",
    "generate_resume",
    "CoverLetterGenerator",
    "generate_cover_letter",
]
