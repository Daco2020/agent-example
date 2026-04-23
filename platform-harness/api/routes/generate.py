"""POST /generate — 사용자 입력 → 5문서 생성 트리거.

Day 3에 구현. 지금은 인터페이스 윤곽만.
"""
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/generate", tags=["generate"])


class GenerateRequest(BaseModel):
    target: str            # 타깃 사용자
    problem: str           # 해결할 문제
    goal: str              # 목표
    constraints: str       # 실행 제약 (마감, 인원, 스택 등)


class GenerateResponse(BaseModel):
    project_id: str
    status: str            # "queued" | "running" | "done" | "failed"


@router.post("", response_model=GenerateResponse)
def generate(req: GenerateRequest) -> GenerateResponse:
    # TODO Day 3: orchestrator.flow.run(req) 호출
    raise NotImplementedError("Day 3에 구현")
