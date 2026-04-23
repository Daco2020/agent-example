"""프로젝트별 작업 상태(JSON) 관리.

state/projects/{project_id}.json 구조는 architecture v1.0 line 200~222 참조.
Day 3에 실제 구현. 지금은 스키마와 기본 함수 시그니처만.
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import json
import uuid

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / "state" / "projects"

DOC_KEYS = ("service_brief", "mvp_scope", "user_flow", "build_plan", "qa_plan")
VALIDATOR_KEYS = ("education", "tech", "ux", "qa")


@dataclass
class ProjectState:
    project_id: str
    created_at: str
    input: dict[str, Any]
    step: str = "init"
    documents: dict[str, Any] = field(default_factory=lambda: {k: None for k in DOC_KEYS})
    validation_results: dict[str, Any] = field(default_factory=lambda: {k: None for k in VALIDATOR_KEYS})
    final_check: dict[str, Any] | None = None


def new_project(input_data: dict[str, Any]) -> ProjectState:
    return ProjectState(
        project_id=uuid.uuid4().hex[:12],
        created_at=datetime.now(timezone.utc).isoformat(),
        input=input_data,
    )


def save(state: ProjectState) -> Path:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    path = STATE_DIR / f"{state.project_id}.json"
    path.write_text(json.dumps(asdict(state), ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load(project_id: str) -> ProjectState:
    path = STATE_DIR / f"{project_id}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return ProjectState(**data)
