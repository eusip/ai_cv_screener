"""CV generation module."""

from typing import Dict, Any
from src.llm.lmstudio_client import LMStudioClient
from src.llm import prompts
import logging


class CVGenerator:
    """Orchestrate LLM calls for Markdown CVs."""
    
    def __init__(self, client: LMStudioClient, logger: logging.Logger):
        """Initialize the CV generator.
        
        Args:
            client: LMStudioClient instance for making LLM calls
            logger: Logger instance for logging
        """
        self.client = client
        self.logger = logger
    
    def generate_markdown(self, context: Dict[str, Any]) -> str:
        """Generate a Markdown CV using the LLM.
        
        Args:
            context: Dictionary containing profile data for CV generation
            
        Returns:
            Generated Markdown CV content
        """
        self.logger.debug(f"Generating CV for {context.get('name', 'Unknown')}")
        
        # Generate system and user messages using prompts
        system_msg, user_msg = prompts.cv_markdown_prompt(context)
        
        # Call the LLM
        messages = [system_msg, user_msg]
        response = self.client.chat(
            messages=messages,
            temperature=0.2
        )
        
        markdown_content = response["text"]
        self.logger.debug(f"Generated CV with {len(markdown_content)} characters")
        
        return markdown_content