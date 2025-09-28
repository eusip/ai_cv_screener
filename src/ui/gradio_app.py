"""Gradio UI for CV screening."""

import argparse
import gradio as gr
from typing import List, Tuple

from src.config import load_settings
from src.llm.lmstudio_client import LMStudioClient
from src.llm.qwen3_embedder import Qwen3Embedder
from src.llm.qwen3_reranker import Qwen3Reranker
from src.rag.pipeline import RAGPipeline
from src.store.chroma_store import ChromaStore


def build_interface(pipeline: RAGPipeline) -> gr.ChatInterface:
    """Build Gradio ChatInterface for CV screening.

    Args:
        pipeline: RAGPipeline instance

    Returns:
        gr.ChatInterface instance
    """

    def respond(message: str, history: List[Tuple[str, str]]) -> str:
        """Respond to user message using RAG pipeline.

        Args:
            message: User's query
            history: Chat history

        Returns:
            Formatted response with answer and sources
        """
        # Run the RAG pipeline
        answer = pipeline.run(message)

        # Format the response with sources
        response_text = answer.text

        if answer.sources:
            response_text += "\n\nSources:"
            for source in answer.sources:
                if source.page is not None:
                    source_text = f"- {source.cv_id}: {source.section} (Page {source.page})"
                else:
                    source_text = f"- {source.cv_id}: {source.section}"
                response_text += f"\n{source_text}"
        else:
            response_text += "\n\nNo sources found."

        return response_text

    # Create and return ChatInterface
    return gr.ChatInterface(
        fn=respond,
        title="AI CV Screener",
        description="Chat with CVs using AI-powered search",
        examples=[
            "Find candidates with Python experience",
            "Who has worked as a Data Scientist?",
            "Show me candidates with machine learning skills",
        ],
        chatbot=gr.Chatbot(type="messages"),
    )


def main():
    """Launch the Gradio app."""
    # Load settings
    settings = load_settings()

    # Initialize components
    embedder = Qwen3Embedder(model_name=settings.embedding_model, device=settings.inference_device)

    reranker = Qwen3Reranker(model_name=settings.reranker_model, device=settings.inference_device)

    store = ChromaStore(persist_dir=settings.chroma_dir)
    store.start()  # Connect to or create the collection

    llm = LMStudioClient(
        base_url=settings.lm_studio_base_url,
        api_key=settings.lm_studio_api_key,
        default_model=settings.llm_chat_model,
    )

    # Initialize RAG pipeline
    pipeline = RAGPipeline(
        embedder=embedder, reranker=reranker, store=store, llm=llm, settings=settings
    )

    # Parse CLI arguments
    parser = argparse.ArgumentParser(description="Launch Gradio UI for CV screening")
    parser.add_argument("--server-port", type=int, default=None, help="Port to run the server on")
    parser.add_argument("--share", action="store_true", help="Create a public share link")
    args = parser.parse_args()

    # Build and launch interface
    app = build_interface(pipeline)
    app.launch(server_port=args.server_port, share=args.share)


if __name__ == "__main__":
    main()
