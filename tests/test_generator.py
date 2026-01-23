"""
Tests for document generators.
"""

import pytest
from pathlib import Path
import tempfile

from resume_generator.models import (
    Resume,
    CoverLetter,
    ContactInfo,
    Section,
    JobEntry,
    BulletPoint,
    TextRun,
    Link,
)
from resume_generator.generators import (
    Template,
    ResumeGenerator,
    CoverLetterGenerator,
    generate_resume,
    generate_cover_letter,
)


class TestTemplate:
    """Tests for Template class."""

    def test_default_config(self):
        """Test that default config is used when no template provided."""
        template = Template(None)

        # Should have default values
        assert template.get("document", "margins", "top") is not None
        assert template.get("fonts", "name", "size") is not None

    def test_get_nested_value(self):
        """Test getting nested configuration values."""
        template = Template(None)

        margins = template.get("document", "margins", default={})
        assert "top" in margins
        assert "bottom" in margins

    def test_get_with_default(self):
        """Test that default is returned for missing keys."""
        template = Template(None)

        result = template.get("nonexistent", "key", default="fallback")
        assert result == "fallback"

    def test_load_template_file(self):
        """Test loading template from YAML file."""
        # Uses the default template file
        template = Template("templates/default.yaml")

        assert template.get("fonts", "name", "name") is not None


class TestResumeGenerator:
    """Tests for ResumeGenerator class."""

    @pytest.fixture
    def sample_resume(self):
        """Create a sample resume for testing."""
        return Resume(
            name="Test User",
            contact=ContactInfo(
                parts=[
                    TextRun(text="test@email.com"),
                    TextRun(text=" | "),
                    TextRun(
                        text="LinkedIn",
                        link=Link(text="LinkedIn", url="https://linkedin.com/in/test"),
                    ),
                ]
            ),
            sections=[
                Section(
                    name="Experience",
                    jobs=[
                        JobEntry(
                            title="Software Engineer",
                            company="Tech Corp",
                            location="Boston",
                            dates="2020-Present",
                            bullets=[
                                BulletPoint(runs=[TextRun(text="Built ")]),
                                BulletPoint(
                                    runs=[
                                        TextRun(text="amazing", bold=True),
                                        TextRun(text=" things"),
                                    ]
                                ),
                            ],
                        )
                    ],
                ),
                Section(
                    name="Skills",
                    bullets=[BulletPoint(runs=[TextRun(text="Python, SQL, AWS")])],
                ),
            ],
        )

    def test_generate_creates_file(self, sample_resume):
        """Test that generate creates an output file."""
        generator = ResumeGenerator()

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_resume.docx"
            result = generator.generate(sample_resume, output_path)

            assert result.exists()
            assert result.suffix == ".docx"

    def test_generate_resume_convenience_function(self, sample_resume):
        """Test the convenience function."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_resume.docx"
            result = generate_resume(sample_resume, output_path)

            assert result.exists()


class TestCoverLetterGenerator:
    """Tests for CoverLetterGenerator class."""

    @pytest.fixture
    def sample_cover_letter(self):
        """Create a sample cover letter for testing."""
        return CoverLetter(
            name="Test User",
            contact=ContactInfo(
                parts=[
                    TextRun(text="test@email.com"),
                    TextRun(text=" | "),
                    TextRun(text="Boston, MA"),
                ]
            ),
            date="January 15, 2026",
            recipient_name="Jane Smith",
            recipient_company="Tech Corp",
            salutation="Dear Ms. Smith,",
            body_paragraphs=[
                [TextRun(text="I am writing to apply for the position.")],
                [
                    TextRun(text="I have "),
                    TextRun(text="extensive experience", bold=True),
                    TextRun(text=" in this field."),
                ],
            ],
            closing="Sincerely",
            signature_name="Test User",
        )

    def test_generate_creates_file(self, sample_cover_letter):
        """Test that generate creates an output file."""
        generator = CoverLetterGenerator()

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_cover_letter.docx"
            result = generator.generate(sample_cover_letter, output_path)

            assert result.exists()
            assert result.suffix == ".docx"

    def test_generate_cover_letter_convenience_function(self, sample_cover_letter):
        """Test the convenience function."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_cover_letter.docx"
            result = generate_cover_letter(sample_cover_letter, output_path)

            assert result.exists()


class TestBaseDocumentGenerator:
    """Tests for shared BaseDocumentGenerator functionality."""

    def test_hex_to_rgb(self):
        """Test hex color conversion."""
        generator = ResumeGenerator()

        rgb = generator._hex_to_rgb("FF0000")
        # RGBColor uses index access: [0]=R, [1]=G, [2]=B
        assert rgb[0] == 255
        assert rgb[1] == 0
        assert rgb[2] == 0

        rgb = generator._hex_to_rgb("#00FF00")
        assert rgb[0] == 0
        assert rgb[1] == 255
        assert rgb[2] == 0
