"""
Unit tests for the Markdown parser.
"""

import pytest
from resume_generator.parsers import MarkdownParser, parse_resume
from resume_generator.models import Resume


class TestMarkdownParser:
    """Tests for MarkdownParser class."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.parser = MarkdownParser()
    
    def test_extract_name_bold(self):
        """Test extracting name from bold format."""
        name = self.parser._extract_name("**John Doe**")
        assert name == "John Doe"
    
    def test_extract_name_plain(self):
        """Test extracting name from plain text."""
        name = self.parser._extract_name("John Doe")
        assert name == "John Doe"
    
    def test_parse_contact_with_links(self):
        """Test parsing contact line with hyperlinks."""
        contact_line = "email@test.com | [LinkedIn](https://linkedin.com/in/test) | [GitHub](https://github.com/test)"
        contact = self.parser._parse_contact_line(contact_line)
        
        # Should have parts for text, separators, and links
        assert len(contact.parts) > 0
        
        # Find the LinkedIn link
        links = [p for p in contact.parts if p.link]
        assert len(links) == 2
        assert links[0].link.text == "LinkedIn"
        assert links[0].link.url == "https://linkedin.com/in/test"
    
    def test_parse_inline_formatting_bold(self):
        """Test parsing bold text."""
        runs = self.parser._parse_inline_formatting("This is **bold** text")
        
        assert len(runs) == 3
        assert runs[0].text == "This is "
        assert runs[0].bold is False
        assert runs[1].text == "bold"
        assert runs[1].bold is True
        assert runs[2].text == " text"
    
    def test_parse_inline_formatting_link(self):
        """Test parsing hyperlink."""
        runs = self.parser._parse_inline_formatting("Check [this link](https://example.com)")
        
        assert len(runs) == 2
        assert runs[0].text == "Check "
        assert runs[1].link is not None
        assert runs[1].link.text == "this link"
        assert runs[1].link.url == "https://example.com"
    
    def test_parse_section_header(self):
        """Test parsing section headers."""
        content = """**John Doe**
email@test.com | 555-1234

## Experience

**Software Engineer** — Acme Corp, NYC (2020-2023)
- Built amazing things
- Led important projects
"""
        resume = self.parser.parse_content(content)
        
        assert resume.name == "John Doe"
        assert len(resume.sections) == 1
        assert resume.sections[0].name == "Experience"
    
    def test_parse_job_entry(self):
        """Test parsing job entries."""
        content = """**Jane Smith**
jane@email.com

## Experience

**Senior Developer** — Tech Corp, San Francisco (2021-Present)
- Developed scalable systems
- Mentored junior developers
"""
        resume = self.parser.parse_content(content)
        
        assert len(resume.sections) == 1
        section = resume.sections[0]
        assert len(section.jobs) == 1
        
        job = section.jobs[0]
        assert job.title == "Senior Developer"
        assert job.company == "Tech Corp"
        assert job.location == "San Francisco"
        assert job.dates == "2021-Present"
        assert len(job.bullets) == 2
    
    def test_parse_h3_job_header(self):
        """Test parsing H3 style job headers."""
        content = """**Test Person**
test@email.com

## Experience

### Data Scientist — Analytics Inc, Boston (2019-2022)
- Analyzed big data
"""
        resume = self.parser.parse_content(content)
        
        job = resume.sections[0].jobs[0]
        assert job.title == "Data Scientist"
        assert job.company == "Analytics Inc"
    
    def test_parse_multiple_sections(self):
        """Test parsing multiple sections."""
        content = """**Test User**
test@email.com

## Experience

**Engineer** — Company A, City (2020-2023)
- Did work

## Education

**BS Computer Science** — University, Location (2016-2020)
- GPA: 3.8
"""
        resume = self.parser.parse_content(content)
        
        assert len(resume.sections) == 2
        assert resume.sections[0].name == "Experience"
        assert resume.sections[1].name == "Education"
    
    def test_parse_section_with_standalone_bullets(self):
        """Test sections that have bullets without job headers (like Skills)."""
        content = """**Test User**
test@email.com

## Skills

- Python, JavaScript, Go
- AWS, Docker, Kubernetes
"""
        resume = self.parser.parse_content(content)
        
        skills_section = resume.sections[0]
        assert skills_section.name == "Skills"
        assert len(skills_section.jobs) == 0
        assert len(skills_section.bullets) == 2
    
    def test_empty_content_raises_error(self):
        """Test that empty content raises an error."""
        with pytest.raises(ValueError):
            self.parser.parse_content("")
    
    def test_minimal_content(self):
        """Test parsing minimal valid content."""
        content = """**Name**
contact info"""
        
        resume = self.parser.parse_content(content)
        assert resume.name == "Name"
        assert len(resume.sections) == 0


class TestParseResumeFunction:
    """Tests for the convenience parse_resume function."""
    
    def test_file_not_found(self):
        """Test that missing file raises appropriate error."""
        with pytest.raises(FileNotFoundError):
            parse_resume("/nonexistent/path/resume.md")
