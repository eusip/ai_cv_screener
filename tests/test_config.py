"""Tests for configuration management."""

import pytest
from src.config import Settings


def test_settings_defaults():
    """Test that settings have correct defaults."""
    settings = Settings()
    
    # Test LLM settings
    assert settings.llm_base_url == "http://localhost:1234/v1"
    assert settings.llm_api_key == "your-api-key-here"
    assert settings.llm_model == "qwen3"
    
    # Test ChromaDB settings
    assert settings.chroma_host == "localhost"
    assert settings.chroma_port == 8000
    assert settings.chroma_persist_dir == "./var/chroma"
    
    # Test generation settings
    assert settings.temperature == 0.7
    assert settings.max_tokens == 2048
    
    # Test UI settings
    assert settings.ui_port == 7860