"""Markdown parsing utilities."""

import re
from typing import Tuple
from src.types import CVMeta
from src.generation.validators import parse_yaml_front_matter


def parse_md(md_text: str) -> tuple[CVMeta, dict[str, str]]:
    """Parse a Markdown CV into metadata and section texts.
    
    Args:
        md_text: Markdown content of the CV
        
    Returns:
        Tuple of (CVMeta, section_texts) where section_texts is keyed by heading
    """
    # Parse YAML front matter for metadata
    meta = parse_yaml_front_matter(md_text)
    
    # Extract content after YAML front matter (everything after the second ---)
    parts = md_text.split('---', 2)
    if len(parts) >= 3:
        content = parts[2].strip()
    else:
        content = md_text
    
    # Parse section texts by heading
    section_texts = {}
    
    # Split content by headings (## or ###)
    sections = re.split(r'(^#{2,3}\s+.+)$', content, flags=re.MULTILINE)
    
    # Remove empty sections
    sections = [s for s in sections if s.strip()]
    
    # Process sections
    current_section = None
    for section in sections:
        # Check if this is a heading
        heading_match = re.match(r'^(#{2,3})\s+(.+)$', section.strip())
        if heading_match:
            # This is a heading, set current section
            heading_level = len(heading_match.group(1))
            heading_text = heading_match.group(2).strip()
            current_section = heading_text
            section_texts[current_section] = ""
        elif current_section:
            # This is content, add to current section
            section_texts[current_section] += section.strip() + "\n"
    
    # Clean up section texts
    for section in section_texts:
        section_texts[section] = section_texts[section].strip()
    
    return meta, section_texts