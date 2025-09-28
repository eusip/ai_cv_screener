#!/usr/bin/env python3
"""
Debug script for testing the RAG pipeline.
"""

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from src.config import load_settings
from src.llm.qwen3_embedder import Qwen3Embedder
from src.llm.qwen3_reranker import Qwen3Reranker
from src.store.chroma_store import ChromaStore
from src.llm.lmstudio_client import LMStudioClient
from src.rag.pipeline import RAGPipeline
import logging


def main():
    # Load settings
    settings = load_settings()

    # Set up logging
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
    logger = logging.getLogger(__name__)

    # Initialize components
    embedder = Qwen3Embedder()
    reranker = Qwen3Reranker()
    store = ChromaStore(
        persist_dir=settings.chroma_dir,
        collection="cvs-v1",
        embedding_dim=embedder.get_embedding_dim(),
        metric="cosine",
    )

    llm = LMStudioClient(
        base_url=settings.lm_studio_base_url,
        api_key=settings.lm_studio_api_key,
        default_model=settings.llm_chat_model,
    )

    # Initialize RAG pipeline
    pipeline = RAGPipeline(embedder, reranker, store, llm, settings, logger)

    # Test query
    query = "Who knows Python?"
    print(f"Running query: {query}")

    try:
        answer = pipeline.run(query)
        print(f"\nAnswer: {answer.text}")
        print(f"\nSources ({len(answer.sources)}):")
        for i, source in enumerate(answer.sources, 1):
            print(f"  {i}. CV ID: {source.cv_id}, Section: {source.section}")
    except Exception as e:
        print(f"Error running pipeline: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
