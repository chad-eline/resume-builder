"""
Data Models for Resume Generator

Contains all data structures used by parsers and generators.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Link:
    """Represents a hyperlink."""

    text: str
    url: str


@dataclass
class TextRun:
    """A run of text with optional formatting."""

    text: str
    bold: bool = False
    link: Optional[Link] = None


@dataclass
class BulletPoint:
    """A bullet point with formatted text runs."""

    runs: list[TextRun] = field(default_factory=list)


@dataclass
class JobEntry:
    """A job or experience entry."""

    title: str
    company: str = ""
    location: str = ""
    dates: str = ""
    bullets: list[BulletPoint] = field(default_factory=list)


@dataclass
class Section:
    """A resume section (e.g., Experience, Education)."""

    name: str
    jobs: list[JobEntry] = field(default_factory=list)
    bullets: list[BulletPoint] = field(
        default_factory=list
    )  # For sections without job headers


@dataclass
class ContactInfo:
    """Parsed contact information."""

    parts: list[TextRun] = field(default_factory=list)


@dataclass
class Resume:
    """Complete parsed resume structure."""

    name: str
    contact: ContactInfo
    title: str = ""  # Optional title/headline under name
    tagline: str = ""  # Optional skills tagline
    sections: list[Section] = field(default_factory=list)


@dataclass
class CoverLetter:
    """Complete parsed cover letter structure."""

    name: str
    contact: ContactInfo
    date: str
    recipient_name: str = ""
    recipient_company: str = ""
    recipient_position: str = ""
    salutation: str = "Dear Hiring Manager,"
    body_paragraphs: list[list[TextRun]] = field(default_factory=list)
    closing: str = "Sincerely,"
    signature_name: str = ""
