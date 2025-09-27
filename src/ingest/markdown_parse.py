"""Markdown parsing utilities."""

from typing import Dict, Any, List
from pathlib import Path
import re


class MarkdownParser:
    """Parser for Markdown CVs."""
    
    def __init__(self):
        """Initialize the Markdown parser."""
        pass
    
    def parse_cv(self, markdown_content: str) -> Dict[str, Any]:
        """Parse a Markdown CV into structured data.
        
        Args:
            markdown_content: Markdown content of the CV
            
        Returns:
            Structured CV data
        """
        # TODO: Implement Markdown parsing
        data = {
            "name": "",
            "email": "",
            "phone": "",
            "experience": [],
            "education": [],
            "skills": []
        }
        
        # Extract name from H1 heading
        name_match = re.search(r"^#\s+(.+)$", markdown_content, re.MULTILINE)
        if name_match:
            data["name"] = name_match.group(1)
        
        return data