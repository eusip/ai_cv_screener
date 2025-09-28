"""Qwen3 embedder for generating text embeddings."""

from typing import List, Optional
from sentence_transformers import SentenceTransformer
from src.config import load_settings
import numpy as np


class Qwen3Embedder:
    """Embedder using Qwen3 model."""

    def __init__(self, model_name: Optional[str] = None, device: str = "mps", batch_size: int = 16):
        """Initialize the Qwen3 embedder.

        Args:
            model_name: Name of the model to use (defaults to config setting)
            device: Device to run the model on (mps, cuda, cpu)
            batch_size: Batch size for embedding generation
        """
        settings = load_settings()
        self.model_name = model_name or settings.embedding_model
        self.device = device or settings.inference_device
        self.batch_size = batch_size

        # Load model
        self.model = SentenceTransformer(self.model_name, device=self.device)

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a list of documents.

        Args:
            texts: List of documents to embed

        Returns:
            List of embeddings
        """
        embeddings = self.model.encode(
            texts, batch_size=self.batch_size, show_progress_bar=False, convert_to_numpy=True
        )
        # Convert to list of lists if needed
        if isinstance(embeddings, np.ndarray):
            embeddings = embeddings.tolist()
        return embeddings

    def embed_query(self, text: str, instruction: Optional[str] = None) -> List[float]:
        """Generate embedding for a query with optional instruction prepending.

        Args:
            text: Query text to embed
            instruction: Optional instruction to prepend to the query

        Returns:
            Embedding for the query
        """
        # For Qwen3, we can prepend an instruction for queries if provided
        if instruction:
            text_with_instruction = f"{instruction} {text}"
        else:
            # Default instruction for search queries
            text_with_instruction = (
                f"Represent this sentence for searching relevant passages: {text}"
            )

        embedding = self.model.encode(
            text_with_instruction, show_progress_bar=False, convert_to_numpy=True
        )
        # Convert to list if needed
        if isinstance(embedding, np.ndarray):
            embedding = embedding.tolist()
        return embedding

    def get_embedding_dim(self) -> int:
        """Get the dimension of the embeddings.

        Returns:
            Embedding dimension
        """
        dim = self.model.get_sentence_embedding_dimension()
        if dim is None:
            # Fallback to a default dimension if the model doesn't provide it
            return 768
        return dim
