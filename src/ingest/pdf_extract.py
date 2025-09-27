"""PDF extraction utilities."""

import fitz  # PyMuPDF
from typing import List


def extract_text_by_page(pdf_path: str) -> list[str]:
    """Extract text from a PDF file by page.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        List of text extracted from each page
    """
    doc = fitz.open(pdf_path)
    pages_text = []
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text()
        pages_text.append(text)
    
    doc.close()
    return pages_text


def extract_text(pdf_path: str) -> str:
    """Extract all text from a PDF file.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        All text extracted from the PDF
    """
    doc = fitz.open(pdf_path)
    text = ""
    
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text += page.get_text() + "\n"
    
    doc.close()
    return text


def page_count(pdf_path: str) -> int:
    """Get the number of pages in a PDF file.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Number of pages in the PDF
    """
    doc = fitz.open(pdf_path)
    count = len(doc)
    doc.close()
    return count