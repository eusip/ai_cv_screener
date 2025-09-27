"""PDF rendering utilities."""

from pathlib import Path
from typing import Any, Dict

from src.generation.validators import parse_yaml_front_matter
from src.rendering.markdown_render import md_to_html


def render_pdf_from_html(html: str, css_path: str, out_pdf_path: str) -> None:
    """Render PDF from HTML content.

    Args:
        html: HTML content to render
        css_path: Path to CSS file
        out_pdf_path: Output PDF file path
    """
    # Import weasyprint here to avoid issues with environment variables
    import weasyprint

    # Load CSS
    with open(css_path, 'r') as f:
        css = f.read()

    # Convert to PDF
    html_doc = weasyprint.HTML(string=html)
    css_doc = weasyprint.CSS(string=css)
    html_doc.write_pdf(out_pdf_path, stylesheets=[css_doc])


def render_cv_markdown_to_pdf(md_path: str, template_path: str, css_path: str, out_pdf_path: str, assets_dir: str | None = None) -> None:
    """Render CV Markdown to PDF.

    Args:
        md_path: Path to Markdown CV file
        template_path: Path to HTML template
        css_path: Path to CSS file
        out_pdf_path: Output PDF file path
        assets_dir: Optional assets directory path
    """
    # Import weasyprint and jinja2 here to avoid issues with environment variables
    import weasyprint
    from jinja2 import Environment, FileSystemLoader

    # Read Markdown file
    with open(md_path, 'r') as f:
        content = f.read()

    # Parse YAML front matter
    meta = parse_yaml_front_matter(content)

    # Extract Markdown body (everything after the second ---)
    parts = content.split('---', 2)
    if len(parts) >= 3:
        markdown_body = parts[2].strip()
    else:
        markdown_body = ""

    # Convert Markdown to HTML
    body_html = md_to_html(markdown_body)

    # Load template
    template_dir = Path(template_path).parent
    template_name = Path(template_path).name
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template(template_name)

    # Render HTML
    html_content = template.render(
        name=meta.name,
        email=meta.email,
        phone=meta.phone,
        location=meta.location,
        links=meta.links,
        target_role=meta.target_role,
        seniority=meta.seniority,
        languages=meta.languages,
        skills_core=meta.skills_core,
        skills_secondary=meta.skills_secondary,
        education_focus=meta.education_focus,
        body=body_html
    )

    # Convert to PDF
    render_pdf_from_html(html_content, css_path, out_pdf_path)


class PDFRenderer:
    """Renderer for PDF CVs."""

    def __init__(self, template_dir: str = "templates"):
        """Initialize the PDF renderer.

        Args:
            template_dir: Directory containing templates
        """
        self.template_dir = Path(template_dir)

    def render_cv(self, data: Dict[str, Any], output_path: str) -> None:
        """Render a CV as PDF.

        Args:
            data: CV data
            output_path: Path to save the PDF
        """
        # TODO: Implement PDF rendering
        print(f"Rendering PDF to {output_path}")        print(f"Rendering PDF to {output_path}")