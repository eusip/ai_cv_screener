"""Validation utilities for CV generation."""

import re
import yaml
from src.types import CVMeta


def has_yaml_front_matter(md: str) -> bool:
    """Check if Markdown content has YAML front matter.
    
    Args:
        md: Markdown content to check
        
    Returns:
        True if YAML front matter is present, False otherwise
    """
    lines = md.strip().split('\n')
    if len(lines) < 3:
        return False
    
    # Check if it starts with ---
    if lines[0].strip() != '---':
        return False
    
    # Find the closing ---
    for i in range(1, len(lines)):
        if lines[i].strip() == '---':
            return True
    
    return False


def parse_yaml_front_matter(md: str) -> CVMeta:
    """Parse YAML front matter from Markdown content.
    
    Args:
        md: Markdown content with YAML front matter
        
    Returns:
        CVMeta object with parsed metadata
    """
    if not has_yaml_front_matter(md):
        raise ValueError("No valid YAML front matter found")
    
    lines = md.strip().split('\n')
    
    # Find the YAML content between --- markers
    yaml_lines = []
    in_yaml = False
    
    for line in lines:
        if line.strip() == '---':
            if not in_yaml:
                in_yaml = True
                continue
            else:
                # Found closing ---, stop parsing
                break
        if in_yaml:
            yaml_lines.append(line)
    
    if not yaml_lines:
        raise ValueError("No YAML content found between --- markers")
    
    # Parse the YAML
    yaml_content = yaml.safe_load('\n'.join(yaml_lines))
    
    # Create CVMeta object
    return CVMeta(
        id=yaml_content.get('id', ''),
        name=yaml_content.get('name', ''),
        email=yaml_content.get('email', ''),
        phone=yaml_content.get('phone', ''),
        location=yaml_content.get('location', ''),
        links=yaml_content.get('links', {}),
        target_role=yaml_content.get('target_role', ''),
        seniority=yaml_content.get('seniority', ''),
        languages=yaml_content.get('languages', []),
        skills_core=yaml_content.get('skills_core', []),
        skills_secondary=yaml_content.get('skills_secondary', []),
        education_focus=yaml_content.get('education_focus', ''),
        photo_filename=yaml_content.get('photo_filename')
    )