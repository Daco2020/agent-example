"""상태 머신 — PM 5문서 + self-critique + Validator 4종 + 재작업 1회 + Final Check 3종.

실행 순서 (architecture v1.0 line 185~196):
1. for skill in DOC_KEYS: generate_doc → self_critique → 저장
2. Validator Layer (Education → Tech → UX → QA)
3. 실패 시 재작업 1회 (실패한 문서만 재생성 + critique)
4. Final Check 3종 (정합성 · 실행성 · 교육 효과)
5. DONE
"""
from __future__ import annotations
from enum import Enum
from typing import Any
import logging

from api.clients.solar_client import chat
from orchestrator import state as state_mod
from orchestrator.skill_loader import build_prompt
from orchestrator.state import DOC_KEYS, ProjectState
from validators.runner import (
    DOMAIN_VALIDATORS,
    FINAL_CHECKS,
    run_domain_validator,
    run_final_check,
)

log = logging.getLogger(__name__)


# 각 도메인 validator가 검토할 대상 문서 (1:1 매핑)
# mvp_scope는 final_check.consistency가 다른 문서들과 함께 본다.
VALIDATOR_TARGETS: dict[str, str] = {
    "education": "service_brief",
    "tech": "build_plan",
    "ux": "user_flow",
    "qa": "qa_plan",
}


class Step(str, Enum):
    INIT = "init"
    GENERATING = "generating"
    SELF_CRITIQUE = "self_critique"
    VALIDATING = "validating"
    REWORK = "rework"
    FINAL_CHECK = "final_check"
    DONE = "done"
    FAILED = "failed"


# ---------- 헬퍼 ----------

def _format_input_block(input_data: dict[str, Any]) -> str:
    return (
        "# 입력\n\n"
        f"- **타깃 사용자**: {input_data.get('target', '')}\n"
        f"- **해결할 문제**: {input_data.get('problem', '')}\n"
        f"- **목표**: {input_data.get('goal', '')}\n"
        f"- **실행 제약**: {input_data.get('constraints', '')}\n"
    )


def _format_prior_block(documents: dict[str, Any], exclude: str | None = None) -> str:
    parts = []
    for k in DOC_KEYS:
        if k == exclude:
            continue
        d = documents.get(k)
        if d and d.get("content"):
            parts.append(f"## 이전 단계: {k}\n\n{d['content']}")
    if not parts:
        return ""
    return "\n# 이전 단계 산출물 (정합성 유지 필수 — 헌법 #4)\n\n" + "\n\n---\n\n".join(parts) + "\n"


def _split_critique(response: str, fallback: str) -> tuple[str, str]:
    marker = "## 수정본"
    if marker not in response:
        return (response.strip(), fallback)
    idx = response.index(marker)
    weaknesses = response[:idx].strip()
    revised = response[idx + len(marker):].strip()
    if len(revised) < 100:
        return (weaknesses, fallback)
    return (weaknesses, revised)


# ---------- 단계별 액션 ----------

def generate_doc(state: ProjectState, skill: str) -> str:
    sys_prompt = build_prompt("pm", skill)
    user_msg = (
        _format_input_block(state.input)
        + _format_prior_block(state.documents)
        + f"\n# 작업 지시\n\n위 입력과 이전 단계 산출물을 바탕으로 **{skill}** 문서를 SKILL.md 형식대로 작성해 주세요. 본문만 출력합니다."
    )
    log.info(f"[generate] skill={skill} sys_len={len(sys_prompt)} user_len={len(user_msg)}")
    return chat(sys_prompt, user_msg, temperature=0.3)


def self_critique(state: ProjectState, skill: str, draft: str) -> str:
    sys_prompt = build_prompt("pm", skill)
    user_msg = (
        _format_input_block(state.input)
        + f"\n# 방금 작성한 초안\n\n{draft}\n\n"
        "# 작업 지시\n\n"
        "헌법 #8(자기 검증 편향 회피)에 따라 위 초안의 **약점 3가지를 먼저** 찾고, "
        "그 다음 약점을 반영한 **수정본**을 출력하세요.\n\n"
        "출력 형식 (정확히 이 두 섹션만):\n\n"
        "## 약점 3가지\n1. ...\n2. ...\n3. ...\n\n"
        "## 수정본\n\n(전체 마크다운 본문, 약점이 보완된 형태)\n"
    )
    log.info(f"[critique] skill={skill}")
    return chat(sys_prompt, user_msg, temperature=0.3)


def generate_with_critique(state: ProjectState, skill: str, prev_retries: int = 0) -> None:
    """단일 문서: 생성 + critique → state.documents[skill] 갱신."""
    draft = generate_doc(state, skill)
    state.documents[skill] = {"version": 1, "content": draft, "self_critique": None, "retries": prev_retries}
    state.step = Step.SELF_CRITIQUE.value
    state_mod.save(state)

    critique_resp = self_critique(state, skill, draft)
    weaknesses, revised = _split_critique(critique_resp, fallback=draft)
    state.documents[skill] = {
        "version": 2,
        "content": revised,
        "self_critique": weaknesses,
        "retries": prev_retries,
    }


def validate_all(state: ProjectState) -> list[str]:
    """4종 도메인 validator 호출. 실패한 validator 이름 리스트 반환."""
    failed = []
    for vname in DOMAIN_VALIDATORS:
        target = VALIDATOR_TARGETS[vname]
        doc = state.documents.get(target)
        if not doc or "content" not in doc:
            log.warning(f"[validate:{vname}] target {target} missing — skip (counted as failed)")
            state.validation_results[vname] = {"error": f"target {target} missing", "passed": False}
            failed.append(vname)
            continue
        try:
            result = run_domain_validator(vname, target, doc["content"])
            state.validation_results[vname] = result
            if not bool(result.get("passed", False)):
                failed.append(vname)
        except Exception as e:
            log.exception(f"[validate:{vname}] error")
            state.validation_results[vname] = {"error": str(e), "passed": False}
            failed.append(vname)
        state_mod.save(state)
    return failed


def rework_doc(state: ProjectState, vname: str) -> None:
    """validator vname 의 target 문서를 재작업 (1회만; retries 카운터로 보장)."""
    target = VALIDATOR_TARGETS[vname]
    prev = state.documents.get(target, {})
    if prev.get("retries", 0) >= 1:
        log.info(f"[rework:{target}] retries=1 already, skip")
        return
    rework_suggestion = state.validation_results.get(vname, {}).get("rework_suggestion") or ""
    weaknesses_arr = state.validation_results.get(vname, {}).get("weaknesses") or []
    weaknesses_text = "\n".join(f"- {w}" for w in weaknesses_arr) if weaknesses_arr else "(없음)"

    sys_prompt = build_prompt("pm", target)
    user_msg = (
        _format_input_block(state.input)
        + _format_prior_block(state.documents, exclude=target)
        + f"\n# 이전 초안 ({target})\n\n{prev.get('content', '')}\n\n"
        + f"\n# 검증기({vname})가 지적한 약점\n\n{weaknesses_text}\n\n"
        + f"# 검증기 재작업 제안\n\n{rework_suggestion}\n\n"
        + f"# 작업 지시\n\n위 약점과 제안을 반영해 **{target}** 문서를 다시 작성하세요. 본문만 출력합니다."
    )
    log.info(f"[rework:{target}] sys_len={len(sys_prompt)} user_len={len(user_msg)}")
    try:
        draft = chat(sys_prompt, user_msg, temperature=0.3)
        critique_resp = self_critique(state, target, draft)
        weaknesses, revised = _split_critique(critique_resp, fallback=draft)
        state.documents[target] = {
            "version": prev.get("version", 1) + 1,
            "content": revised,
            "self_critique": weaknesses,
            "retries": prev.get("retries", 0) + 1,
        }
        state_mod.save(state)
    except Exception as e:
        log.exception(f"[rework:{target}] error")


def run_finals(state: ProjectState) -> dict[str, dict]:
    docs = {k: v["content"] for k, v in state.documents.items() if v and "content" in v}
    finals: dict[str, dict] = {}
    for fname in FINAL_CHECKS:
        try:
            finals[fname] = run_final_check(fname, docs)
        except Exception as e:
            log.exception(f"[final:{fname}] error")
            finals[fname] = {"error": str(e), "passed": False}
    state.final_check = finals
    state_mod.save(state)
    return finals


# ---------- 메인 entrypoint ----------

def run(input_data: dict[str, Any]) -> ProjectState:
    state = state_mod.new_project(input_data)
    state.step = Step.GENERATING.value
    state_mod.save(state)
    log.info(f"[run] project_id={state.project_id} starting")

    # 1. PM 5문서 + critique
    for skill in DOC_KEYS:
        try:
            generate_with_critique(state, skill)
            state.step = Step.GENERATING.value
            state_mod.save(state)
            log.info(f"[run] skill={skill} done")
        except Exception as e:
            log.exception(f"[run] failed at skill={skill}")
            state.step = Step.FAILED.value
            state.documents[skill] = {"error": str(e), "version": 0}
            state_mod.save(state)
            return state

    # 2. Validator 4종
    state.step = Step.VALIDATING.value
    state_mod.save(state)
    failed = validate_all(state)
    log.info(f"[run] validation pass1: {len(failed)} failed → {failed}")

    # 3. 재작업 1회 (실패한 문서만)
    if failed:
        state.step = Step.REWORK.value
        state_mod.save(state)
        for vname in failed:
            rework_doc(state, vname)
        # 재검증
        state.step = Step.VALIDATING.value
        state_mod.save(state)
        failed_after = validate_all(state)
        log.info(f"[run] validation pass2: {len(failed_after)} still failed → {failed_after}")

    # 4. Final Check 3종 (보고 목적, 통과 여부와 무관하게 진행)
    state.step = Step.FINAL_CHECK.value
    state_mod.save(state)
    run_finals(state)

    state.step = Step.DONE.value
    state_mod.save(state)
    log.info(f"[run] project_id={state.project_id} DONE")
    return state
