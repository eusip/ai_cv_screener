#!/usr/bin/env python3
"""
Render PDFs from Markdown CVs.
"""

import argparse
import os
from pathlib import Path

from src.rendering.pdf_renderer import render_cv_markdown_to_pdf


def main():
    """Main function to render PDFs from Markdown CVs."""
    parser = argparse.ArgumentParser(description="Render PDFs from Markdown CVs")
    parser.add_argument("--md-dir", type=str, default="data/md", help="Input Markdown directory (default: data/md)")
    parser.add_argument("--pdf-dir", type=str, default="data/pdf", help="Output PDF directory (default: data/pdf)")
    parser.add_argument("--css", type=str, default="templates/cv.css", help="CSS file path (default: templates/cv.css)")
    parser.add_argument("--template", type=str, default="templates/cv.html.j2", help="HTML template path (default: templates/cv.html.j2)")
    parser.add_argument("--force", action="store_true", help="Force re-rendering of existing PDFs")
    parser.add_argument("--skip-existing", action="store_true", help="Skip rendering of existing PDFs")

    args = parser.parse_args()

    # Resolve paths
    md_dir = Path(args.md_dir).resolve()
    pdf_dir = Path(args.pdf_dir).resolve()
    css_path = Path(args.css).resolve()
    template_path = Path(args.template).resolve()

    # Create output directory
    pdf_dir.mkdir(parents=True, exist_ok=True)

    # Check if input directory exists
    if not md_dir.exists():
        print(f"Error: Markdown directory {md_dir} does not exist")
        return

    # Check if CSS file exists
    if not css_path.exists():
        print(f"Error: CSS file {css_path} does not exist")
        return

    # Check if template file exists
    if not template_path.exists():
        print(f"Error: Template file {template_path} does not exist")
        return

    # Process Markdown files
    md_files = list(md_dir.glob("*.md"))
    if not md_files:
        print(f"No Markdown files found in {md_dir}")
        return

    print(f"Found {len(md_files)} Markdown files to process")

    rendered_count = 0
    for md_file in md_files:
        # Determine output PDF path
        pdf_file = pdf_dir / f"{md_file.stem}.pdf"

        # Check if PDF already exists
        if pdf_file.exists():
            if args.skip_existing:
                print(f"Skipping {md_file.name} (PDF already exists)")
                continue
            elif not args.force:
                print(f"Skipping {md_file.name} (PDF already exists, use --force to overwrite)")
                continue

        # Render PDF
        try:
            print(f"Rendering {md_file.name}...")
            render_cv_markdown_to_pdf(
                md_path=str(md_file),
                template_path=str(template_path),
                css_path=str(css_path),
                out_pdf_path=str(pdf_file)
            )
            rendered_count += 1
        except Exception as e:
            print(f"Error rendering {md_file.name}: {e}")
            continue

    print(f"PDF rendering complete! Rendered {rendered_count} PDFs in {pdf_dir}")


if __name__ == "__main__":
    main()    main()