"""ChromaDB store for CV embeddings."""

from typing import List, Dict, Any, Optional
import chromadb
from src.config import settings


class ChromaStore:
    """Store for CV embeddings using ChromaDB."""
    
    def __init__(self):
        """Initialize the Chroma store."""
        self.client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir
        )
        self.collection = None
    
    def create_collection(self, name: str = "cvs"):
        """Create a collection for storing CVs.
        
        Args:
            name: Name of the collection
        """
        self.collection = self.client.get_or_create_collection(name)
    
    def add_cv(self, cv_id: str, text: str, metadata: Optional[Dict[str, Any]] = None):
        """Add a CV to the store.
        
        Args:
            cv_id: Unique identifier for the CV
            text: Text content of the CV
            metadata: Optional metadata
        """
        if self.collection is None:
            self.create_collection()
            
        self.collection.add(
            documents=[text],
            metadatas=[metadata] if metadata else [{}],
            ids=[cv_id]
        )
    
    def search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search for CVs matching a query.
        
        Args:
            query: Search query
            n_results: Number of results to return
            
        Returns:
            List of search results
        """
        if self.collection is None:
            self.create_collection()
            
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        return results