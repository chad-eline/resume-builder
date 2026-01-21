"""
Parsers Package for Resume Generator

Provides markdown parsers for resumes and cover letters.
"""

from .base import BaseParser
from .markdown import MarkdownParser, parse_resume
from .cover_letter import CoverLetterParser, parse_cover_letter

__all__ = [
    "BaseParser",
    "MarkdownParser",
    "parse_resume",
    "CoverLetterParser",
    "parse_cover_letter",
]
