"""Text chunking utilities for RAG."""

from typing import List, Dict, Any


class TextChunker:
    """Chunker for splitting text into smaller pieces."""
    
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        """Initialize the text chunker.
        
        Args:
            chunk_size: Maximum size of each chunk
            overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str) -> List[str]:
        """Split text into chunks.
        
        Args:
            text: Text to chunk
            
        Returns:
            List of text chunks
        """
        # TODO: Implement text chunking
        # This is a simple implementation that splits by sentences
        import re
        sentences = re.split(r'[.!?]+', text)
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
                
            if len(current_chunk) + len(sentence) <= self.chunk_size:
                current_chunk += sentence + ". "
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + ". "
        
        if current_chunk:
            chunks.append(current_chunk.strip())
            
        return chunks
    
    def chunk_cv(self, cv_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Chunk CV data into smaller pieces.
        
        Args:
            cv_data: CV data to chunk
            
        Returns:
            List of chunked CV data
        """
        # TODO: Implement CV chunking
        return [cv_data]