"""Text chunking utilities for RAG."""

from typing import List, Optional
from dataclasses import dataclass
from transformers import AutoTokenizer
from src.types import Chunk
import re


@dataclass
class ChunkConfig:
    """Configuration for chunking."""

    chunk_tokens: int = 512
    overlap_tokens: int = 128


class TokenizerAdapter:
    """Adapter for Hugging Face tokenizer."""

    def __init__(self, hf_model_name: str):
        """Initialize the tokenizer adapter.

        Args:
            hf_model_name: Name of the Hugging Face model to use for tokenization
        """
        self.tokenizer = AutoTokenizer.from_pretrained(hf_model_name)

    def count(self, text: str) -> int:
        """Count tokens in text.

        Args:
            text: Text to count tokens for

        Returns:
            Number of tokens in the text
        """
        return len(self.tokenizer.encode(text))


class Chunker:
    """Chunker for splitting text into smaller pieces."""

    def __init__(self, tokenizer: TokenizerAdapter, chunk_tokens: int = 512, overlap: int = 128):
        """Initialize the chunker.

        Args:
            tokenizer: Tokenizer adapter to use for token counting
            chunk_tokens: Maximum number of tokens per chunk
            overlap: Number of overlapping tokens between chunks
        """
        self.tokenizer = tokenizer
        self.chunk_tokens = chunk_tokens
        self.overlap = overlap
        self._chunk_counter = 0  # Global counter for unique IDs

    def split(
        self, text: str, cv_id: str, section: str | None = None, page: int | None = None
    ) -> list[Chunk]:
        """Split text into chunks.

        Args:
            text: Text to split into chunks
            cv_id: ID of the CV
            section: Section name (optional)
            page: Page number (optional)

        Returns:
            List of Chunk objects
        """
        # Split text into sentences
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())

        chunks = []
        current_chunk_sentences = []
        current_token_count = 0

        for sentence in sentences:
            sentence_token_count = self.tokenizer.count(sentence)

            # If adding this sentence would exceed chunk size, create a new chunk
            if (
                current_token_count + sentence_token_count > self.chunk_tokens
                and current_chunk_sentences
            ):
                # Create chunk from current sentences
                chunk_text = " ".join(current_chunk_sentences)
                chunk = Chunk(
                    id=f"{cv_id}_{self._chunk_counter}",
                    cv_id=cv_id,
                    section=section or "",
                    page=page,
                    text=chunk_text,
                    token_count=current_token_count,
                    metadata={},
                )
                chunks.append(chunk)
                self._chunk_counter += 1

                # Start new chunk with overlap
                overlap_tokens = 0
                overlap_sentences = []
                for s in reversed(current_chunk_sentences):
                    s_tokens = self.tokenizer.count(s)
                    if overlap_tokens + s_tokens <= self.overlap:
                        overlap_sentences.insert(0, s)
                        overlap_tokens += s_tokens
                    else:
                        break

                current_chunk_sentences = overlap_sentences
                current_token_count = overlap_tokens

            # Add sentence to current chunk
            current_chunk_sentences.append(sentence)
            current_token_count += sentence_token_count

        # Create final chunk if there's remaining text
        if current_chunk_sentences:
            chunk_text = " ".join(current_chunk_sentences)
            chunk = Chunk(
                id=f"{cv_id}_{self._chunk_counter}",
                cv_id=cv_id,
                section=section or "",
                page=page,
                text=chunk_text,
                token_count=current_token_count,
                metadata={},
            )
            chunks.append(chunk)
            self._chunk_counter += 1

        return chunks
