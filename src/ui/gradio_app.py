"""Gradio UI for CV screening."""

import gradio as gr
from typing import List, Dict, Any


def search_cvs(query: str) -> str:
    """Search CVs based on a query.
    
    Args:
        query: Search query
        
    Returns:
        Search results
    """
    # TODO: Implement CV search
    return f"Search results for: {query}"


def main():
    """Launch the Gradio app."""
    with gr.Blocks() as app:
        gr.Markdown("# AI CV Screener")
        gr.Markdown("Search and screen CVs using AI")
        
        with gr.Row():
            query = gr.Textbox(label="Search Query", placeholder="Enter your search query...")
            search_btn = gr.Button("Search")
        
        results = gr.Textbox(label="Results", interactive=False)
        
        search_btn.click(
            fn=search_cvs,
            inputs=[query],
            outputs=[results]
        )
    
    app.launch()


if __name__ == "__main__":
    main()