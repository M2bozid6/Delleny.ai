from typing import List, Optional

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    top_k: int = Field(default=3, ge=1, le=5)


class SourceItem(BaseModel):
    intent: Optional[str] = None
    variation_group: Optional[str] = None
    canonical_question: Optional[str] = None
    score: float


class AskResponse(BaseModel):
    answer: str
    found: bool = True
    confidence: float = 0.0
    matched_intent: Optional[str] = None
    variation_group: Optional[str] = None
    canonical_question: Optional[str] = None
    sources: List[SourceItem] = Field(default_factory=list)
