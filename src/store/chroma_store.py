from typing import List, Dict, Any, Optional, Union
from typing import Mapping  # Add Mapping import
import chromadb
from chromadb.api.models.Collection import Collection
from chromadb.types import Metadata  # Import the actual Metadata type
import numpy as np
from src.config import load_settings
from src.types import Chunk, Retrieved


class ChromaStore:
    """Store for CV embeddings using ChromaDB."""

    def __init__(
        self,
        persist_dir: str,
        collection: str = "cvs-v1",
        embedding_dim: int = 1024,
        metric: str = "cosine",
    ):
        """Initialize the Chroma store.

        Args:
            persist_dir: Directory to persist the database
            collection: Name of the collection
            embedding_dim: Dimension of embeddings
            metric: Distance metric for similarity search
        """
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection_name = collection
        self.embedding_dim = embedding_dim
        self.metric = metric
        self.collection: Optional[Collection] = None

    def start(self) -> None:
        """Connect to or create the collection."""
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name, metadata={"hnsw:space": self.metric}
        )

    def reset(self) -> None:
        """Drop the collection."""
        try:
            self.client.delete_collection(name=self.collection_name)
        except Exception:
            pass  # Collection doesn't exist, which is fine
        self.collection = None

    def add(self, chunks: list[Chunk], embeddings: list[list[float]]) -> None:
        """Add chunks with their embeddings to the store.

        Args:
            chunks: List of Chunk objects
            embeddings: List of embedding vectors
        """
        if self.collection is None:
            self.start()

        # Prepare data for ChromaDB
        ids = [chunk.id for chunk in chunks]
        documents = [chunk.text for chunk in chunks]
        metadatas: List[Metadata] = []

        for chunk in chunks:
            metadata = chunk.metadata.copy() if chunk.metadata else {}
            metadata.update({"cv_id": chunk.cv_id, "section": chunk.section, "page": chunk.page})

            # Filter out None values and convert all values to supported types
            filtered_metadata: Dict[str, Union[str, int, float, bool]] = {}
            for k, v in metadata.items():
                if v is not None:
                    # Convert to supported types (str, int, float, bool)
                    if isinstance(v, bool):
                        filtered_metadata[k] = v
                    elif isinstance(v, int):
                        filtered_metadata[k] = v
                    elif isinstance(v, float):
                        filtered_metadata[k] = v
                    else:
                        # Convert everything else to string
                        filtered_metadata[k] = str(v)
            metadatas.append(filtered_metadata)

        # Convert embeddings to numpy array with correct dtype
        embeddings_array = np.array(embeddings, dtype=np.float32)

        if self.collection is not None:
            self.collection.add(
                ids=ids, embeddings=embeddings_array, documents=documents, metadatas=metadatas
            )

    def query(
        self, query_embedding: list[float], k: int, where: dict | None = None
    ) -> list[Retrieved]:
        """Query the store for similar chunks.

        Args:
            query_embedding: Embedding vector to query with
            k: Number of results to return
            where: Optional filter conditions

        Returns:
            List of Retrieved objects with chunks and scores
        """
        if self.collection is None:
            self.start()

        if self.collection is None:
            return []

        # Convert query embedding to numpy array with correct dtype
        query_embedding_array = np.array(query_embedding, dtype=np.float32).reshape(1, -1)

        results = self.collection.query(
            query_embeddings=query_embedding_array, n_results=k, where=where
        )

        # Convert results to Retrieved objects
        retrieved_list = []
        if results["ids"] and len(results["ids"]) > 0:
            for i in range(len(results["ids"][0])):
                # Reconstruct the Chunk object from the result
                metadatas = (
                    results["metadatas"][0][i]
                    if results["metadatas"] and len(results["metadatas"]) > 0
                    else {}
                )
                documents = (
                    results["documents"][0][i]
                    if results["documents"] and len(results["documents"]) > 0
                    else ""
                )
                distances = (
                    results["distances"][0][i]
                    if results["distances"] and len(results["distances"]) > 0
                    else 0.0
                )

                # Extract required fields with defaults if missing
                cv_id = str(metadatas.get("cv_id", "")) if metadatas else ""
                section = str(metadatas.get("section", "")) if metadatas else ""
                page = metadatas.get("page") if metadatas and "page" in metadatas else None

                # Handle page being potentially not an int
                if page is not None:
                    try:
                        page = int(page)
                    except (ValueError, TypeError):
                        page = None

                # Extract additional metadata
                additional_metadata = (
                    {
                        k: v
                        for k, v in metadatas.items()
                        if k not in ["cv_id", "section", "page"] and v is not None
                    }
                    if metadatas
                    else {}
                )

                chunk = Chunk(
                    id=results["ids"][0][i] if results["ids"] and len(results["ids"]) > 0 else "",
                    cv_id=cv_id,
                    section=section,
                    page=page,
                    text=documents,
                    token_count=0,  # This information is not stored in ChromaDB
                    metadata=additional_metadata,
                )

                retrieved = Retrieved(chunk=chunk, vector_score=distances)
                retrieved_list.append(retrieved)

        return retrieved_list

    def count(self) -> int:
        """Get the number of items in the collection.

        Returns:
            Number of items in the collection
        """
        if self.collection is None:
            self.start()
        return self.collection.count() if self.collection is not None else 0
