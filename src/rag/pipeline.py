"""RAG pipeline for CV querying."""

import logging
from typing import List, Optional

from src.config import Settings
from src.llm.lmstudio_client import LMStudioClient
from src.llm.prompts import format_context, question_to_instruction, rag_system_prompt
from src.llm.qwen3_embedder import Qwen3Embedder
from src.llm.qwen3_reranker import Qwen3Reranker
from src.store.chroma_store import ChromaStore
from src.types import Answer, Chunk, Retrieved, SourceRef


class RAGPipeline:
    """RAG pipeline for CV querying."""

    def __init__(
        self,
        embedder: Qwen3Embedder,
        reranker: Qwen3Reranker,
        store: ChromaStore,
        llm: LMStudioClient,
        settings: Settings,
        logger: Optional[logging.Logger] = None,
    ):
        """Initialize the RAG pipeline.

        Args:
            embedder: Qwen3Embedder instance for query embedding
            reranker: Qwen3Reranker instance for reranking
            store: ChromaStore instance for vector storage
            llm: LMStudioClient instance for LLM interaction
            settings: Settings instance for configuration
            logger: Logger instance (optional)
        """
        self.embedder = embedder
        self.reranker = reranker
        self.store = store
        self.llm = llm
        self.settings = settings
        self.logger = logger or logging.getLogger(__name__)

    def retrieve(self, query: str, k: Optional[int] = None) -> List[Retrieved]:
        """Retrieve relevant chunks using vector similarity search.

        Args:
            query: Query string
            k: Number of chunks to retrieve (defaults to settings.retrieve_k)

        Returns:
            List of Retrieved objects
        """
        if k is None:
            k = self.settings.retrieve_k

        # Get embedding instruction
        instruction = question_to_instruction()

        # Embed the query
        query_embedding = self.embedder.embed_query(query, instruction)

        # Retrieve chunks from store
        retrieved = self.store.query(query_embedding, k)

        return retrieved

    def rerank(
        self, query: str, retrieved: List[Retrieved], top_k: Optional[int] = None
    ) -> List[Retrieved]:
        """Rerank retrieved chunks using cross-encoder.

        Args:
            query: Query string
            retrieved: List of Retrieved objects
            top_k: Number of top chunks to return (defaults to settings.rerank_top_k)

        Returns:
            List of reranked Retrieved objects
        """
        if top_k is None:
            top_k = self.settings.rerank_top_k

        if not retrieved:
            return []

        # Extract chunk texts
        chunk_texts = [r.chunk.text for r in retrieved]

        # Get reranker scores
        scores = self.reranker.score(query, chunk_texts)

        # Add scores to retrieved objects
        for i, retrieved_obj in enumerate(retrieved):
            retrieved_obj.vector_score = scores[i]

        # Sort by scores (descending) and return top_k
        reranked = sorted(retrieved, key=lambda x: x.vector_score, reverse=True)
        return reranked[:top_k]

    def build_context(self, top_chunks: List[Chunk]) -> str:
        """Build context string for LLM.

        Args:
            top_chunks: List of top Chunk objects

        Returns:
            Formatted context string
        """
        if not top_chunks:
            return "No relevant information found."

        formatted_chunks = []
        for i, chunk in enumerate(top_chunks, 1):
            # Use lightweight headers as requested
            header = f"[CV #{chunk.cv_id} — {chunk.section}]"
            chunk_text = f"{header}\n{chunk.text}"

            if chunk.page is not None:
                chunk_text += f"\nPage: {chunk.page}"

            formatted_chunks.append(chunk_text)

        return "\n\n".join(formatted_chunks)

    def answer(self, query: str, top_chunks: List[Chunk]) -> Answer:
        """Generate answer using LLM with context.

        Args:
            query: Query string
            top_chunks: List of top Chunk objects

        Returns:
            Answer object with text and sources
        """
        # Build context
        context = self.build_context(top_chunks)

        # Compose chat messages
        messages = [
            {"role": "system", "content": rag_system_prompt()},
            {"role": "user", "content": f"Question: {query}\n\nContext:\n{context}"},
        ]

        # Get LLM response
        response = self.llm.chat(messages, model=self.settings.llm_chat_model)
        answer_text = response["text"]

        # Remove reasoning text wrapped in <think> tags
        if "<think>" in answer_text and "</think>" in answer_text:
            # Find the end of the last </think> tag
            end_think_idx = answer_text.rfind("</think>")
            if end_think_idx != -1:
                # Return text after the last </think> tag
                answer_text = answer_text[end_think_idx + len("</think>") :].strip()

        # Extract sources from top_chunks
        sources = []
        for chunk in top_chunks:
            # Create a SourceRef for each chunk
            source = SourceRef(
                cv_id=chunk.cv_id,
                name=chunk.cv_id,  # In a real implementation, we'd extract the actual name
                section=chunk.section,
                page=chunk.page,
            )
            sources.append(source)

        return Answer(text=answer_text, sources=sources)

    def run(self, query: str) -> Answer:
        """Run the complete RAG pipeline.

        Args:
            query: Query string

        Returns:
            Answer object with text and sources
        """
        # Step 1: Retrieve
        retrieved = self.retrieve(query, self.settings.retrieve_k)

        # Step 2: Rerank
        reranked = self.rerank(query, retrieved, self.settings.rerank_top_k)

        # Step 3: Extract top chunks
        top_chunks = [r.chunk for r in reranked]

        # Step 4: Generate answer
        answer = self.answer(query, top_chunks)

        return answer
