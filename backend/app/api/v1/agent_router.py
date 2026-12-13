# -*- coding: utf-8 -*-
from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import List, Optional
from app.agents.chick_agent import chick_agent

router = APIRouter(prefix="/agent", tags=["Chick AI Agent"])


class AgentQuestion(BaseModel):
    question: str = Field(..., min_length=1, max_length=180)
    student_level: str = Field(default="high_school")


class AgentSolveResponse(BaseModel):
    subject: str
    category: str
    subtype: str
    answer: List[str]
    steps: List[str]
    verified: bool
    confidence: float
    agent_note: str
    recommended_topics: List[str]
    warning: Optional[str] = None


@router.post("/solve", response_model=AgentSolveResponse)
def agent_solve(req: AgentQuestion):
    """Expose the polynomial subset of the original solver."""
    import re
    from fastapi import HTTPException
    # Keep arbitrary Python syntax away from the legacy expression parser.
    q = req.question
    if (not re.fullmatch(r"[一-龥x0-9=+*/^().,，：？? ²-]+", q)
            or re.search(r"\*\*|\d{7}|\^(?![1-6](?!\d))|\.[a-zA-Z]|[a-zA-Z]{2,}", q)
            or q.count("^") > 3 or re.search(r"\^\d\s*\^", q) or q.count("(") > 4):
        raise HTTPException(422, "請使用簡短的多項式或微分題目，次方以 ^1 到 ^6 表示。")
    result = chick_agent.solve(req.question, req.student_level)
    return AgentSolveResponse(
        subject=result.subject,
        category=result.category,
        subtype=result.subtype,
        answer=result.answer,
        steps=result.steps,
        verified=result.verified,
        confidence=result.confidence,
        agent_note=result.agent_note,
        recommended_topics=result.recommended_topics,
        warning=result.warning,
    )


@router.get("/info")
def agent_info():
    return {"version":"2.0.0", "mode":"SymPy", "subjects":["mathematics"],
            "capabilities":["polynomial equations","derivatives"]}
