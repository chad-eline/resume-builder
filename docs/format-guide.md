# Resume and Cover Letter Format Guide

This guide explains the Markdown format expected by the resume generator for both resumes and cover letters.

## Basic Structure

Your resume markdown files should follow this format:

```markdown
**Your Name**
email@example.com | City, State | [LinkedIn](https://linkedin.com/in/you) | [GitHub](https://github.com/you)

## Experience

**Job Title** — Company Name, Location (Start Date - End Date)

- Achievement or responsibility with **bold emphasis** where needed
- Another bullet point describing your work

## Education

**Degree** — University Name, Location (Graduation Year)

- Relevant coursework or honors

## Skills

- Category: Skill 1, Skill 2, Skill 3
- Another Category: More skills
```

## Format Rules

### Header (Lines 1-2)

1. **Line 1**: Your name in bold format: `**Your Name**`
2. **Line 2**: Contact information separated by `|` pipes
   - Use `[Text](URL)` format for clickable links
   - Example: `email@example.com | City, State | [LinkedIn](https://linkedin.com/in/you)`

### Optional Title/Tagline

After the contact line, you can optionally include:

- A job title or professional headline
- A skills tagline or summary statement

### Sections

- Use `## Section Name` for major sections (Experience, Education, Skills, etc.)
- Section headers create visual separators with horizontal lines

### Job Entries (Experience Sections)

**Format**: `**Job Title** — Company Name, Location (Start Date - End Date)`

Examples:

```markdown
**Senior Software Engineer** — Tech Corp, San Francisco (2020-Present)
**Data Scientist** — Analytics Inc, Remote (Jan 2018 - Dec 2020)
```

Alternative format with `###`:

```markdown
### Senior Software Engineer — Tech Corp, San Francisco (2020-Present)
```

### Bullet Points

- Start with `-` (dash and space)
- Use `**text**` for bold emphasis on key achievements or technologies
- Each bullet should be a complete statement

Example:

```markdown
- Led development of **microservices architecture** serving 10M+ users
- Reduced deployment time by **60%** through CI/CD automation
```

### Education Entries

**Format**: `**Degree** — University Name, Location (Year)`

Example:

```markdown
**Bachelor of Science in Computer Science** — MIT, Cambridge (2018)

- GPA: 3.8/4.0
- Relevant coursework: Algorithms, Distributed Systems
```

### Skills Section

The Skills section supports multiple formats:

**Categorized lists**:

```markdown
## Skills

- Languages: Python, JavaScript, TypeScript, SQL
- Frameworks: FastAPI, React, Django
- Tools: Docker, Kubernetes, AWS
```

**Plain bullet points**:

```markdown
## Skills

- Python, Java, C++
- AWS, Azure, GCP
- Git, Docker, CI/CD
```

## Section Types

The parser recognizes two types of sections:

### Experience-Type Sections

These sections expect job headers and bullets:

- Experience
- Professional Experience
- Work Experience
- Employment
- Work History
- Career History

### Content-Type Sections

These sections render bullets as plain text (no bullet points):

- Summary
- Professional Summary
- Profile
- Objective
- Skills
- Technical Skills
- Core Competencies
- Education
- Certifications

## Advanced Features

### Hyperlinks

Links are clickable in the generated Word document:

```markdown
[LinkedIn](https://linkedin.com/in/yourprofile)
[Portfolio](https://yoursite.com)
[GitHub](https://github.com/yourusername)
```

### Bold Emphasis

Use bold to highlight:

- Key technologies and tools
- Metrics and achievements
- Important responsibilities

```markdown
- Implemented **machine learning** models achieving **95% accuracy**
- Reduced costs by **$2M annually** through optimization
```

### Multiple Jobs

List jobs chronologically (most recent first):

```markdown
## Experience

**Senior Engineer** — Company A, NYC (2021-Present)

- Recent work here

**Engineer** — Company B, Boston (2018-2021)

- Previous work here

**Junior Engineer** — Company C, SF (2016-2018)

- Earlier work here
```

## Cover Letter Format

Cover letters use a different format designed for business correspondence.

### File Naming

Cover letter files must start with `Cover_Letter`:

- `Cover_Letter_CompanyName.md`
- `Cover_Letter_Company_Position.md`

### Basic Structure

```markdown
**Your Name**
email@example.com | City, State | [LinkedIn](https://linkedin.com/in/you) | Phone

Date

Recipient Name
Company Name
Position Title

Dear Hiring Manager,

Opening paragraph introducing yourself and expressing interest in the position. Mention how you found the role and why you're excited about it.

Body paragraph highlighting relevant experience and achievements. Use **bold** to emphasize key skills or accomplishments that align with the job requirements.

Another body paragraph demonstrating your understanding of the company and explaining what you can contribute. Connect your experience to their needs.

Closing paragraph reiterating your interest and providing next steps. Thank them for their consideration.

Sincerely,

Your Name
```

### Cover Letter Format Rules

1. **Header** (Lines 1-2): Same format as resume header
   - Line 1: `**Your Name**` in bold
   - Line 2: Contact information with pipes: `email | location | links`

2. **Date** (Line 4): Full date or format of your choice

3. **Recipient** (Lines 6-8): Optional recipient information
   - Recipient name
   - Company name
   - Recipient's position title

4. **Salutation** (Line 10): `Dear [Name],` or `Dear Hiring Manager,`

5. **Body Paragraphs**: Regular paragraphs with text
   - Use `**text**` for bold emphasis on key points
   - Use `[text](url)` for links if needed
   - Leave blank lines between paragraphs

6. **Closing** (Second-to-last line): `Sincerely,` or similar

7. **Signature** (Last line): Your name

### Cover Letter Tips

- Keep it to one page (3-4 short paragraphs)
- Make it specific to the role and company
- Use bold sparingly to highlight key achievements or skills
- Match keywords from the job description
- Show enthusiasm and cultural fit
- Proofread carefully

## Tips for ATS Compatibility

1. **Use standard section names**: Experience, Education, Skills
2. **Avoid tables and complex formatting**: The generator creates clean, ATS-friendly documents
3. **Include keywords**: Use industry-standard terms and technologies
4. **Be specific**: Include company names, locations, and dates
5. **Use action verbs**: Led, Developed, Implemented, Reduced, etc.

## Examples

See `data/Resume_Sample.md` for a complete resume example.
See cover letters in your docs folder for cover letter examples.
