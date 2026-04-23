"""상태 머신 — PM 5문서 생성 → 자체 점검 → 4 Validator → 재작업 1회 → Final Check.

Day 3~4에 본격 구현. 지금은 단계 enum과 entrypoint 시그니처만.
실행 순서는 architecture v1.0 line 185~196 참조.
"""
from __future__ import annotations
from enum import Enum
from typing import Any

from orchestrator import state as state_mod


class Step(str, Enum):
    INIT = "init"
    GENERATING = "generating"          # PM 5문서 순차 생성
    SELF_CRITIQUE = "self_critique"    # 자체 점검 1회
    VALIDATING = "validating"          # Education → Tech → UX → QA
    REWORK = "rework"                  # 실패 시 재작업 (최대 1회)
    FINAL_CHECK = "final_check"        # 정합성 · 실행성 · 교육 효과
    DONE = "done"
    FAILED = "failed"


def run(input_data: dict[str, Any]) -> str:
    """전체 파이프라인 실행. project_id 반환.

    Day 3 구현 예정. 지금은 state 객체 초기화만.
    """
    state = state_mod.new_project(input_data)
    state_mod.save(state)
    # TODO Day 3:
    # 1. for skill in DOC_KEYS: generate_doc(state, skill)
    # 2. validate(state)
    # 3. if failed: rework(state)  # 1회 한정
    # 4. final_check(state)
    raise NotImplementedError("Day 3에 구현")
