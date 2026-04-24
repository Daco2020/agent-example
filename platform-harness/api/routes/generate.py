"""POST /generate — 사용자 입력 → 5문서 + 검증 + 재작업 1회 + Final Check.

MVP는 동기 처리 (단일 요청 순차 처리, scope v1.1 알려진 한계).
"""
from __future__ import annotations
from typing import Any, Optional
from fastapi import APIRouter
from pydantic import BaseModel, Field

from orchestrator.flow import run


router = APIRouter(prefix="/generate", tags=["generate"])


class GenerateRequest(BaseModel):
    target: str = Field(..., description="타깃 사용자")
    problem: str = Field(..., description="해결할 문제")
    goal: str = Field(..., description="목표")
    constraints: str = Field(..., description="실행 제약")


class DocumentOut(BaseModel):
    version: int
    content: str
    self_critique: Optional[str] = None
    retries: int = 0


class GenerateResponse(BaseModel):
    project_id: str
    step: str
    documents: dict[str, Optional[DocumentOut]]
    validation_results: dict[str, Optional[dict[str, Any]]]
    final_check: Optional[dict[str, Any]] = None


@router.post("", response_model=GenerateResponse)
def generate(req: GenerateRequest) -> GenerateResponse:
    state = run(req.model_dump())
    docs: dict[str, Optional[DocumentOut]] = {}
    for k, v in state.documents.items():
        if v and "content" in v:
            docs[k] = DocumentOut(
                version=v.get("version", 1),
                content=v["content"],
                self_critique=v.get("self_critique"),
                retries=v.get("retries", 0),
            )
        else:
            docs[k] = None
    return GenerateResponse(
        project_id=state.project_id,
        step=state.step,
        documents=docs,
        validation_results=state.validation_results,
        final_check=state.final_check,
    )
