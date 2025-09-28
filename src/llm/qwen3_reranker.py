"""Qwen3 reranker for re-ranking search results."""

from typing import List, Optional
from sentence_transformers import CrossEncoder
from src.config import load_settings
import numpy as np


class Qwen3Reranker:
    """Reranker using Qwen3 model."""

    def __init__(self, model_name: Optional[str] = None, device: str = "mps", batch_size: int = 32):
        """Initialize the Qwen3 reranker.

        Args:
            model_name: Name of the model to use (defaults to config setting)
            device: Device to run the model on (mps, cuda, cpu)
            batch_size: Batch size for processing documents
        """
        settings = load_settings()
        self.model_name = model_name or settings.reranker_model
        self.device = device or settings.inference_device
        self.batch_size = batch_size

        # Load model
        self.model = CrossEncoder(self.model_name, device=self.device, trust_remote_code=True)

    def score(self, query: str, docs: List[str]) -> List[float]:
        """Score documents based on their relevance to the query.

        Args:
            query: Search query
            docs: List of documents to score

        Returns:
            List of float scores (higher is better)
        """
        # Create pairs of query and documents for the CrossEncoder
        pairs = [[query, doc] for doc in docs]

        # Get scores from the model
        # Handle padding issue by processing one at a time if needed
        try:
            scores = self.model.predict(pairs, batch_size=self.batch_size, convert_to_numpy=True)
        except ValueError as e:
            if "Cannot handle batch sizes > 1 if no padding token is defined" in str(e):
                # Process one at a time
                scores = []
                for pair in pairs:
                    score = self.model.predict([pair], batch_size=1, convert_to_numpy=True)
                    scores.append(score[0] if isinstance(score, (list, np.ndarray)) else score)
            else:
                raise e

        # Convert to list of floats
        if isinstance(scores, np.ndarray):
            return scores.tolist()
        elif isinstance(scores, list):
            return scores
        else:
            # Handle scalar case by converting to list
            return [float(scores)]
