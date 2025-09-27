"""LMStudio client for interacting with local LLMs."""

import openai
from typing import List, Dict, Optional


class LMStudioClient:
    """OpenAI-compatible wrapper targeting LM Studio."""
    
    def __init__(self, base_url: str, api_key: str, default_model: str):
        """Initialize the LMStudio client.
        
        Args:
            base_url: Base URL for the LM Studio API
            api_key: API key for authentication
            default_model: Default model to use for completions
        """
        self.client = openai.OpenAI(
            base_url=base_url,
            api_key=api_key
        )
        self.default_model = default_model
    
    def chat(self, messages: List[Dict], model: Optional[str] = None, temperature: float = 0.2, 
             max_tokens: Optional[int] = None, stop: Optional[List[str]] = None, 
             extra: Optional[Dict] = None) -> Dict:
        """Send a chat completion request to LM Studio.
        
        Args:
            messages: List of message dictionaries with role and content
            model: Model to use (defaults to default_model)
            temperature: Sampling temperature (default: 0.2)
            max_tokens: Maximum tokens to generate
            stop: Stop sequences
            extra: Additional parameters to pass to the API
            
        Returns:
            Dict with text, usage, and raw response
        """
        if model is None:
            model = self.default_model
            
        # Prepare the request parameters
        params = {
            "model": model,
            "messages": messages,
            "temperature": temperature
        }
        
        if max_tokens is not None:
            params["max_tokens"] = max_tokens
            
        if stop is not None:
            params["stop"] = stop
            
        if extra is not None:
            params.update(extra)
            
        # Make the API call
        response = self.client.chat.completions.create(**params)
        
        # Extract the text content
        text = response.choices[0].message.content or ""
        
        # Return the structured response
        return {
            "text": text,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens if response.usage else 0,
                "completion_tokens": response.usage.completion_tokens if response.usage else 0,
                "total_tokens": response.usage.total_tokens if response.usage else 0
            },
            "raw": response
        }
    
    def healthcheck(self) -> bool:
        """Check if the LM Studio server is healthy.
        
        Returns:
            True if healthy, False otherwise
        """
        try:
            # Try to get the list of available models
            self.client.models.list()
            return True
        except Exception:
            # If that fails, try a small completion
            try:
                self.client.chat.completions.create(
                    model=self.default_model,
                    messages=[{"role": "user", "content": "Hello"}],
                    max_tokens=10
                )
                return True
            except Exception:
                return False