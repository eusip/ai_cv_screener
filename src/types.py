"""Type definitions for the AI CV Screener."""

from typing import List, Optional, Dict
from dataclasses import dataclass


@dataclass
class CVMeta:
    """Metadata for a CV."""
    id: str
    name: str
    email: str
    phone: str
    location: str
    links: Dict[str, str]
    target_role: str
    seniority: str
    languages: List[str]
    skills_core: List[str]
    skills_secondary: List[str]
    education_focus: str
    photo_filename: Optional[str]


@dataclass
class CVDocument:
    """Complete CV document with metadata and content."""
    meta: CVMeta
    markdown: str
    pages: Optional[List[str]] = None
    text: Optional[str] = None


@dataclass
class Chunk:
    """A chunk of text from a CV."""
    id: str
    cv_id: str
    section: str
    page: Optional[int]
    text: str
    token_count: int
    metadata: dict


@dataclass
class Retrieved:
    """A retrieved chunk with vector score."""
    chunk: Chunk
    vector_score: float


@dataclass
class RerankScore:
    """Reranking score for a chunk."""
    chunk_id: str
    score: float


@dataclass
class SourceRef:
    """Reference to a source chunk."""
    cv_id: str
    name: str
    section: str
    page: Optional[int]


@dataclass
class Answer:
    """Answer to a query with source references."""
    text: str
    sources: List[SourceRef]