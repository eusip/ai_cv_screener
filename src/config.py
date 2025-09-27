"""Configuration management for the AI CV Screener."""

from typing import List, Literal
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # LLM / Local API (LM Studio)
    lm_studio_base_url: str = "http://localhost:1234/v1"
    lm_studio_api_key: str = "lmstudiokey"
    llm_chat_model: str = "qwen/qwen3-4b-thinking-2507"
    
    # Embeddings & Reranker
    embedding_model: str = "Qwen/Qwen3-Embedding-0.6B"
    reranker_model: str = "Qwen/Qwen3-Reranker-0.6B"
    inference_device: Literal["mps", "cuda", "cpu"] = "mps"
    
    # Paths
    data_dir: str = "./data"
    md_dir: str = "./data/md"
    pdf_dir: str = "./data/pdf"
    img_dir: str = "./data/img"
    chroma_dir: str = "./var/chroma"
    
    # RAG retrieval knobs
    retrieve_k: int = 16
    rerank_top_k: int = 6
    
    # Chunking
    chunk_tokens: int = 400
    chunk_overlap: int = 40
    
    # Generation controls
    num_cvs: int = 30
    random_seed: int = 42
    target_roles: List[str] = [
        "Data Scientist",
        "Machine Learning Engineer",
        "Backend Engineer",
        "DevOps Engineer",
        "Product Manager",
        "UX Designer",
        "Security Engineer",
        "Frontend Developer",
        "Fullstack Developer"
    ]
    languages: List[str] = [
        "Python",
        "Javascript",
        "C++",
        "Go",
        "Rust"
    ]
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_prefix = ""  # No prefix for environment variables
        env_file = ".env"  # Load environment variables from .env file
        env_file_encoding = "utf-8"


def load_settings() -> Settings:
    """Load and return application settings."""
    return Settings()