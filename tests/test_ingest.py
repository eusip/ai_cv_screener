#!/usr/bin/env python3
"""
Test script for the ingestion and chunking pipeline.
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from src.ingest.pdf_extract import extract_text_by_page, extract_text, page_count
from src.ingest.markdown_parse import parse_md
from src.ingest.chunking import TokenizerAdapter, Chunker


def test_pdf_extraction():
    """Test PDF extraction functions."""
    print("Testing PDF extraction...")
    
    # Get a sample PDF file
    pdf_dir = Path("data/pdf")
    pdf_files = list(pdf_dir.glob("*.pdf"))
    
    if not pdf_files:
        print("No PDF files found in data/pdf")
        return
    
    pdf_path = pdf_files[0]
    print(f"Testing with {pdf_path}")
    
    # Test page count
    count = page_count(str(pdf_path))
    print(f"Page count: {count}")
    
    # Test text extraction by page
    pages_text = extract_text_by_page(str(pdf_path))
    print(f"Pages extracted: {len(pages_text)}")
    if pages_text:
        print(f"First page text length: {len(pages_text[0])}")
    
    # Test full text extraction
    full_text = extract_text(str(pdf_path))
    print(f"Full text length: {len(full_text)}")


def test_markdown_parsing():
    """Test Markdown parsing function."""
    print("\nTesting Markdown parsing...")
    
    # Get a sample Markdown file
    md_dir = Path("test_output")
    md_files = list(md_dir.glob("*.md"))
    
    if not md_files:
        print("No Markdown files found in test_output")
        return
    
    md_path = md_files[0]
    print(f"Testing with {md_path}")
    
    # Read Markdown content
    with open(md_path, 'r') as f:
        md_content = f.read()
    
    # Test parsing
    meta, sections = parse_md(md_content)
    print(f"Metadata name: {meta.name}")
    print(f"Sections found: {list(sections.keys())}")
    if sections:
        first_section = list(sections.keys())[0]
        print(f"First section text length: {len(sections[first_section])}")


def test_chunking_with_bert():
    """Test chunking functions with BERT tokenizer."""
    print("\nTesting chunking with BERT tokenizer...")
    
    # Test tokenizer
    tokenizer = TokenizerAdapter("bert-base-uncased")
    text = "This is a test sentence. This is another test sentence. Let's see how tokenization works."
    token_count = tokenizer.count(text)
    print(f"Token count for test text: {token_count}")
    
    # Test chunker
    chunker = Chunker(tokenizer, chunk_tokens=20, overlap=5)
    
    # Get some text to chunk
    md_dir = Path("test_output")
    md_files = list(md_dir.glob("*.md"))
    
    if not md_files:
        print("No Markdown files found in test_output")
        return
    
    md_path = md_files[0]
    with open(md_path, 'r') as f:
        md_content = f.read()
    
    # Parse to get section texts
    meta, sections = parse_md(md_content)
    
    # Chunk a section
    if sections:
        first_section = list(sections.keys())[0]
        section_text = sections[first_section]
        print(f"Chunking section '{first_section}' with text length: {len(section_text)}")
        
        chunks = chunker.split(section_text, meta.id, section=first_section)
        print(f"Created {len(chunks)} chunks")
        if chunks:
            print(f"First chunk token count: {chunks[0].token_count}")
            print(f"First chunk text preview: {chunks[0].text[:100]}...")


def test_chunking_with_qwen():
    """Test chunking functions with Qwen tokenizer."""
    print("\nTesting chunking with Qwen tokenizer...")
    
    # Test tokenizer with Qwen model
    tokenizer = TokenizerAdapter("Qwen/Qwen3-4B-Thinking-2507")
    text = "This is a test sentence. This is another test sentence. Let's see how tokenization works."
    token_count = tokenizer.count(text)
    print(f"Token count for test text: {token_count}")
    
    # Test chunker
    chunker = Chunker(tokenizer, chunk_tokens=512, overlap=128)
    
    # Get some text to chunk
    md_dir = Path("test_output")
    md_files = list(md_dir.glob("*.md"))
    
    if not md_files:
        print("No Markdown files found in test_output")
        return
    
    md_path = md_files[0]
    with open(md_path, 'r') as f:
        md_content = f.read()
    
    # Parse to get section texts
    meta, sections = parse_md(md_content)
    
    # Chunk a section
    if sections:
        first_section = list(sections.keys())[0]
        section_text = sections[first_section]
        print(f"Chunking section '{first_section}' with text length: {len(section_text)}")
        
        chunks = chunker.split(section_text, meta.id, section=first_section)
        print(f"Created {len(chunks)} chunks")
        if chunks:
            print(f"First chunk token count: {chunks[0].token_count}")
            print(f"First chunk text preview: {chunks[0].text[:100]}...")


def main():
    """Main function to run all tests."""
    print("Testing ingestion and chunking pipeline...")
    
    test_pdf_extraction()
    test_markdown_parsing()
    test_chunking_with_bert()
    test_chunking_with_qwen()
    
    print("\nAll tests completed!")


if __name__ == "__main__":
    main()