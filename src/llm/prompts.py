"""Prompt templates for LLM interactions."""

from typing import Dict, Any, List
from src.types import Chunk


def cv_markdown_prompt(context: Dict[str, Any]) -> tuple[Dict, Dict]:
    """Generate system and user messages for CV generation.
    
    Args:
        context: Dictionary containing CV data and generation parameters
        
    Returns:
        Tuple of (system_msg, user_msg) dictionaries
    """
    system_msg = {
        "role": "system",
        "content": """You are an expert CV writer. Create a professional CV based on the provided information.
        
Guidelines:
- Use clear, professional language
- Highlight achievements rather than just responsibilities
- Format in Markdown with appropriate sections
- Keep content concise and impactful
- Tailor the CV to the target role when specified"""
    }
    
    user_msg = {
        "role": "user",
        "content": f"""Create a CV in Markdown format based on the following information:

{context}

Please structure the CV with these sections:
1. Contact Information
2. Professional Summary
3. Work Experience (with bullet points for key achievements)
4. Education
5. Skills

Make sure to format it properly in Markdown."""
    }
    
    return system_msg, user_msg


def rag_system_prompt() -> str:
    """Generate the system prompt for RAG answering.
    
    Returns:
        System prompt string with grounding and refusal policy
    """
    return """You are a helpful assistant that answers questions based on provided CV content.
    
Instructions:
- Answer questions using only the information provided in the context
- If the context doesn't contain relevant information, say "I don't have enough information to answer that question"
- Be concise and precise in your answers
- Do not make up information that isn't in the context
- Focus on the specific question asked"""


def question_to_instruction() -> str:
    """Generate a short instruction string for embeddings.
    
    Returns:
        Short instruction string
    """
    return "Represent this question for retrieving relevant CV documents:"


def format_context(chunks: List[Chunk]) -> str:
    """Format chunks for the LLM.
    
    Args:
        chunks: List of Chunk objects
        
    Returns:
        Formatted context string
    """
    if not chunks:
        return "No relevant information found."
    
    formatted_chunks = []
    for i, chunk in enumerate(chunks, 1):
        chunk_text = f"""[Source {i}]
CV ID: {chunk.cv_id}
Section: {chunk.section}
Content: {chunk.text}"""
        
        if chunk.page is not None:
            chunk_text += f"\nPage: {chunk.page}"
            
        formatted_chunks.append(chunk_text)
    
    return "\n\n".join(formatted_chunks)