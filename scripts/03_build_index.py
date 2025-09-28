#!/usr/bin/env python3
"""
Build search index from CVs.
"""

import argparse
import os
import glob
from typing import List
from src.config import load_settings
from src.llm.qwen3_embedder import Qwen3Embedder
from src.store.chroma_store import ChromaStore
from src.ingest.pdf_extract import extract_text_by_page
from src.ingest.markdown_parse import parse_md
from src.ingest.chunking import Chunker, TokenizerAdapter
from src.types import Chunk
from transformers import AutoTokenizer


def load_documents(src_type: str, pdf_dir: str, md_dir: str) -> List[tuple]:
    """Load documents based on source type.

    Args:
        src_type: Source type ('pdf' or 'md')
        pdf_dir: Directory containing PDF files
        md_dir: Directory containing Markdown files

    Returns:
        List of tuples containing (file_path, content)
    """
    documents = []

    if src_type == "pdf":
        pdf_files = glob.glob(os.path.join(pdf_dir, "*.pdf"))
        for pdf_file in pdf_files:
            try:
                pages_text = extract_text_by_page(pdf_file)
                documents.append((pdf_file, pages_text))
            except Exception as e:
                print(f"Error processing {pdf_file}: {e}")
    elif src_type == "md":
        md_files = glob.glob(os.path.join(md_dir, "*.md"))
        for md_file in md_files:
            try:
                with open(md_file, "r", encoding="utf-8") as f:
                    content = f.read()
                documents.append((md_file, content))
            except Exception as e:
                print(f"Error processing {md_file}: {e}")

    return documents


def process_pdf_documents(documents: List[tuple], chunker: Chunker) -> List[Chunk]:
    """Process PDF documents into chunks.

    Args:
        documents: List of (file_path, pages_text) tuples
        chunker: Chunker instance

    Returns:
        List of Chunk objects
    """
    all_chunks = []

    for file_path, pages_text in documents:
        cv_id = os.path.splitext(os.path.basename(file_path))[0]

        for page_num, page_text in enumerate(pages_text, 1):
            if page_text.strip():  # Only process non-empty pages
                chunks = chunker.split(
                    text=page_text, cv_id=cv_id, section="page_content", page=page_num
                )
                all_chunks.extend(chunks)

    return all_chunks


def process_md_documents(documents: List[tuple], chunker: Chunker) -> List[Chunk]:
    """Process Markdown documents into chunks.

    Args:
        documents: List of (file_path, content) tuples
        chunker: Chunker instance

    Returns:
        List of Chunk objects
    """
    all_chunks = []

    for file_path, content in documents:
        cv_id = os.path.splitext(os.path.basename(file_path))[0]

        try:
            # Parse the markdown content
            meta, section_texts = parse_md(content)

            # Process each section
            for section_name, section_text in section_texts.items():
                if section_text.strip():  # Only process non-empty sections
                    chunks = chunker.split(text=section_text, cv_id=cv_id, section=section_name)
                    all_chunks.extend(chunks)
        except Exception as e:
            print(f"Error processing {file_path}: {e}")

    return all_chunks


def batch_embed_documents(
    embedder: Qwen3Embedder, chunks: List[Chunk], batch_size: int
) -> List[List[float]]:
    """Generate embeddings for chunks in batches.

    Args:
        embedder: Qwen3Embedder instance
        chunks: List of Chunk objects
        batch_size: Batch size for embedding generation

    Returns:
        List of embeddings
    """
    all_embeddings = []
    texts = [chunk.text for chunk in chunks]

    # Process in batches
    for i in range(0, len(texts), batch_size):
        batch_texts = texts[i : i + batch_size]
        batch_embeddings = embedder.embed_documents(batch_texts)
        all_embeddings.extend(batch_embeddings)

    return all_embeddings


def main():
    parser = argparse.ArgumentParser(description="Build search index from CVs")
    parser.add_argument("--src", choices=["pdf", "md"], required=True, help="Source type")
    parser.add_argument("--pdf-dir", default="./data/pdf", help="Directory containing PDF files")
    parser.add_argument("--md-dir", default="./data/md", help="Directory containing Markdown files")
    parser.add_argument(
        "--persist-dir", default="./var/chroma", help="Directory to persist the index"
    )
    parser.add_argument("--reset", action="store_true", help="Reset the index before building")
    parser.add_argument(
        "--batch-size", type=int, default=32, help="Batch size for embedding generation"
    )

    args = parser.parse_args()

    # Load settings
    settings = load_settings()

    # Initialize embedder
    embedder = Qwen3Embedder(batch_size=args.batch_size)

    # Initialize store
    store = ChromaStore(
        persist_dir=args.persist_dir,
        collection="cvs-v1",
        embedding_dim=embedder.get_embedding_dim(),
        metric="cosine",
    )

    # Reset store if requested
    if args.reset:
        store.reset()
        print("Index reset successfully!")

    # Initialize chunker
    tokenizer_adapter = TokenizerAdapter(settings.embedding_model)
    chunker = Chunker(
        tokenizer=tokenizer_adapter,
        chunk_tokens=settings.chunk_tokens,
        overlap=settings.chunk_overlap,
    )

    # Load documents
    print(f"Loading {args.src} documents...")
    documents = load_documents(args.src, args.pdf_dir, args.md_dir)
    print(f"Loaded {len(documents)} documents")

    # Extract/parse documents
    print("Processing documents...")
    if args.src == "pdf":
        chunks = process_pdf_documents(documents, chunker)
    else:  # md
        chunks = process_md_documents(documents, chunker)

    print(f"Generated {len(chunks)} chunks")

    if not chunks:
        print("No chunks to process. Exiting.")
        return

    # Batch embed
    print("Generating embeddings...")
    embeddings = batch_embed_documents(embedder, chunks, args.batch_size)
    print(f"Generated {len(embeddings)} embeddings")

    # Store chunks with embeddings
    print("Storing chunks...")
    store.add(chunks, embeddings)

    # Print counts
    count = store.count()
    print(f"Index built successfully! Total items in index: {count}")


if __name__ == "__main__":
    main()
