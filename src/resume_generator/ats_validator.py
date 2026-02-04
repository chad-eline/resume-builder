"""
ATS (Applicant Tracking System) Validator for Resume Generator

Validates generated Word documents for ATS compatibility by checking
for common formatting issues that can cause parsing problems.
"""

from dataclasses import dataclass, field
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn


@dataclass
class ATSIssue:
    """Represents a single ATS compatibility issue."""

    severity: str  # "error", "warning", "info"
    category: str  # "formatting", "content", "structure"
    message: str
    details: str = ""


@dataclass
class ATSValidationResult:
    """Results of ATS validation check."""

    is_valid: bool
    score: int  # 0-100
    issues: list[ATSIssue] = field(default_factory=list)

    @property
    def errors(self) -> list[ATSIssue]:
        """Return only error-level issues."""
        return [i for i in self.issues if i.severity == "error"]

    @property
    def warnings(self) -> list[ATSIssue]:
        """Return only warning-level issues."""
        return [i for i in self.issues if i.severity == "warning"]


# ATS-friendly fonts that are widely supported
ATS_FRIENDLY_FONTS = {
    "calibri",
    "arial",
    "helvetica",
    "times new roman",
    "georgia",
    "garamond",
    "cambria",
    "verdana",
    "tahoma",
    "trebuchet ms",
}


def validate_ats_compatibility(docx_path: Path) -> ATSValidationResult:
    """
    Validate a Word document for ATS compatibility.

    Checks for:
    - Tables (can confuse ATS parsers)
    - Headers/footers (often ignored by ATS)
    - Images/graphics (not parsed by ATS)
    - Text boxes (content may be skipped)
    - Non-standard fonts
    - Complex formatting
    - Document structure

    Args:
        docx_path: Path to the Word document to validate

    Returns:
        ATSValidationResult with score and list of issues
    """
    issues = []
    doc = Document(docx_path)

    # Check for tables
    issues.extend(_check_tables(doc))

    # Check for headers/footers
    issues.extend(_check_headers_footers(doc))

    # Check for images
    issues.extend(_check_images(doc))

    # Check for text boxes
    issues.extend(_check_text_boxes(doc))

    # Check fonts
    issues.extend(_check_fonts(doc))

    # Check for hyperlinks (info only - they're fine but worth noting)
    issues.extend(_check_hyperlinks(doc))

    # Check document structure
    issues.extend(_check_structure(doc))

    # Calculate score
    score = _calculate_score(issues)

    # Document is valid if no errors and score >= 70
    is_valid = len([i for i in issues if i.severity == "error"]) == 0 and score >= 70

    return ATSValidationResult(is_valid=is_valid, score=score, issues=issues)


def _check_tables(doc: Document) -> list[ATSIssue]:
    """Check for tables which can confuse ATS parsers."""
    issues = []
    table_count = len(doc.tables)

    if table_count > 0:
        issues.append(
            ATSIssue(
                severity="error",
                category="formatting",
                message=f"Document contains {table_count} table(s)",
                details="Tables can cause ATS parsing failures. Content may be read out of order or skipped entirely.",
            )
        )

    return issues


def _check_headers_footers(doc: Document) -> list[ATSIssue]:
    """Check for content in headers/footers."""
    issues = []

    for section in doc.sections:
        # Check header
        header = section.header
        if header and header.paragraphs:
            header_text = "".join(p.text for p in header.paragraphs).strip()
            if header_text:
                issues.append(
                    ATSIssue(
                        severity="warning",
                        category="formatting",
                        message="Document has content in header",
                        details="Header content may be ignored by ATS. Important info like name/contact should be in the main body.",
                    )
                )
                break

        # Check footer
        footer = section.footer
        if footer and footer.paragraphs:
            footer_text = "".join(p.text for p in footer.paragraphs).strip()
            if footer_text:
                issues.append(
                    ATSIssue(
                        severity="warning",
                        category="formatting",
                        message="Document has content in footer",
                        details="Footer content may be ignored by ATS. Avoid placing important information in footers.",
                    )
                )
                break

    return issues


def _check_images(doc: Document) -> list[ATSIssue]:
    """Check for images/graphics in the document."""
    issues = []

    # Check for inline shapes (images embedded in paragraphs)
    image_count = 0
    for para in doc.paragraphs:
        for run in para.runs:
            # Check for drawings (images)
            drawings = run._element.findall(
                ".//" + qn("w:drawing")
            ) + run._element.findall(".//" + qn("w:pict"))
            image_count += len(drawings)

    if image_count > 0:
        issues.append(
            ATSIssue(
                severity="error",
                category="formatting",
                message=f"Document contains {image_count} image(s) or graphic(s)",
                details="Images cannot be parsed by ATS. Any text in images will be lost.",
            )
        )

    return issues


def _check_text_boxes(doc: Document) -> list[ATSIssue]:
    """Check for text boxes which may not be parsed."""
    issues = []

    # Text boxes appear as w:txbxContent in the XML
    text_boxes = doc._element.findall(".//" + qn("w:txbxContent"))

    if len(text_boxes) > 0:
        issues.append(
            ATSIssue(
                severity="error",
                category="formatting",
                message=f"Document contains {len(text_boxes)} text box(es)",
                details="Text boxes are often skipped by ATS parsers. Use regular paragraphs instead.",
            )
        )

    return issues


def _check_fonts(doc: Document) -> list[ATSIssue]:
    """Check for non-standard fonts that may not render correctly."""
    issues = []
    fonts_used = set()

    for para in doc.paragraphs:
        for run in para.runs:
            if run.font.name:
                fonts_used.add(run.font.name.lower())

    # Check for non-ATS-friendly fonts
    non_standard = fonts_used - ATS_FRIENDLY_FONTS
    if non_standard:
        issues.append(
            ATSIssue(
                severity="info",
                category="formatting",
                message=f"Uses non-standard font(s): {', '.join(sorted(non_standard))}",
                details="Some ATS may substitute fonts. Standard fonts like Calibri, Arial, Times New Roman are safest.",
            )
        )

    return issues


def _check_hyperlinks(doc: Document) -> list[ATSIssue]:
    """Check for hyperlinks (informational only)."""
    issues = []

    # Count hyperlinks
    hyperlinks = doc._element.findall(".//" + qn("w:hyperlink"))
    if len(hyperlinks) > 0:
        issues.append(
            ATSIssue(
                severity="info",
                category="content",
                message=f"Document contains {len(hyperlinks)} hyperlink(s)",
                details="Hyperlinks are generally ATS-friendly. Link text will be parsed; URLs may or may not be captured.",
            )
        )

    return issues


def _check_structure(doc: Document) -> list[ATSIssue]:
    """Check document structure for ATS compatibility."""
    issues = []

    # Check for content
    total_text = "".join(p.text for p in doc.paragraphs)
    if len(total_text.strip()) < 100:
        issues.append(
            ATSIssue(
                severity="warning",
                category="content",
                message="Document appears to have very little text content",
                details="ATS may flag documents with insufficient content. Ensure all relevant experience is included.",
            )
        )

    # Check for very long paragraphs (can indicate formatting issues)
    for para in doc.paragraphs:
        if len(para.text) > 1000:
            issues.append(
                ATSIssue(
                    severity="warning",
                    category="structure",
                    message="Document contains very long paragraph(s)",
                    details="Very long paragraphs may indicate missing line breaks or formatting issues.",
                )
            )
            break

    # Check for columns (multi-column layouts)
    for section in doc.sections:
        cols = section._sectPr.find(qn("w:cols"))
        if cols is not None:
            num_cols = cols.get(qn("w:num"))
            if num_cols and int(num_cols) > 1:
                issues.append(
                    ATSIssue(
                        severity="error",
                        category="formatting",
                        message="Document uses multi-column layout",
                        details="Multi-column layouts confuse ATS parsers. Use single-column format.",
                    )
                )
                break

    return issues


def _calculate_score(issues: list[ATSIssue]) -> int:
    """Calculate ATS compatibility score based on issues found."""
    score = 100

    for issue in issues:
        if issue.severity == "error":
            score -= 25
        elif issue.severity == "warning":
            score -= 10
        # Info issues don't affect score

    return max(0, score)


def format_validation_report(result: ATSValidationResult, verbose: bool = False) -> str:
    """Format validation result as a human-readable report."""
    lines = []

    # Score summary
    if result.score >= 90:
        status = "✓ Excellent"
    elif result.score >= 70:
        status = "✓ Good"
    elif result.score >= 50:
        status = "⚠ Fair"
    else:
        status = "✗ Poor"

    lines.append(f"  ATS Score: {result.score}/100 ({status})")

    # Show issues
    if result.errors:
        for issue in result.errors:
            lines.append(f"  ✗ {issue.message}")
            if verbose and issue.details:
                lines.append(f"    → {issue.details}")

    if result.warnings:
        for issue in result.warnings:
            lines.append(f"  ⚠ {issue.message}")
            if verbose and issue.details:
                lines.append(f"    → {issue.details}")

    if verbose:
        info_issues = [i for i in result.issues if i.severity == "info"]
        for issue in info_issues:
            lines.append(f"  ℹ {issue.message}")

    return "\n".join(lines)
