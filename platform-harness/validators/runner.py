"""Validator 호출 — 도메인 4종 + Final Check 3종.

각 validator는 [헌법 + PROMPT.md(또는 final/*.md) + rubric.md] 를 system prompt로 묶고,
검토 대상 문서를 user message로 전달한 뒤 JSON 응답을 파싱한다.
"""
from __future__ import annotations
import json
import logging
import re
from pathlib import Path

from api.clients.solar_client import chat

ROOT = Path(__file__).resolve().parent.parent
log = logging.getLogger(__name__)

DOMAIN_VALIDATORS = ("education", "tech", "ux", "qa")
FINAL_CHECKS = ("consistency", "feasibility", "education_effect")


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def extract_json(text: str) -> dict:
    """LLM 응답에서 JSON 추출. 코드펜스(```json ... ```) 또는 첫 { ~ 마지막 } 시도."""
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if m:
        return json.loads(m.group(1))
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        return json.loads(text[start:end + 1])
    raise ValueError(f"no JSON found in response head: {text[:200]}")


def load_domain_validator_prompt(name: str) -> str:
    constitution = _read(ROOT / "constitution.md")
    prompt = _read(ROOT / "validators" / f"{name}_check" / "PROMPT.md")
    rubric = _read(ROOT / "validators" / f"{name}_check" / "rubric.md")
    return f"{constitution}\n\n---\n\n{prompt}\n\n---\n\n{rubric}"


def load_final_check_prompt(name: str) -> str:
    constitution = _read(ROOT / "constitution.md")
    final = _read(ROOT / "validators" / "final_check" / f"{name}.md")
    return f"{constitution}\n\n---\n\n{final}"


def run_domain_validator(name: str, doc_name: str, doc_content: str) -> dict:
    sys_prompt = load_domain_validator_prompt(name)
    user_msg = (
        f"# 검토 대상 문서: {doc_name}\n\n"
        f"{doc_content}\n\n"
        "# 작업 지시\n\n"
        "위 문서를 PROMPT.md의 작업 지침과 rubric.md의 점수 기준에 따라 검토하세요.\n"
        "출력은 PROMPT.md에 명시된 **JSON 형식만** 출력합니다.\n"
        "JSON은 ```json 코드펜스로 감싸 주세요."
    )
    log.info(f"[validator:{name}] target={doc_name} sys_len={len(sys_prompt)} user_len={len(user_msg)}")
    response = chat(sys_prompt, user_msg, temperature=0.2)
    return extract_json(response)


def run_final_check(name: str, documents: dict[str, str]) -> dict:
    sys_prompt = load_final_check_prompt(name)
    parts = [f"## {k}\n\n{v}" for k, v in documents.items()]
    user_msg = (
        "# 5문서 전체\n\n"
        + "\n\n---\n\n".join(parts)
        + "\n\n# 작업 지시\n\n위 5문서 전체를 점검 항목 표에 따라 검토하고, "
        "명시된 JSON 형식만 출력하세요. JSON은 ```json 코드펜스로 감싸 주세요."
    )
    log.info(f"[final:{name}] docs={list(documents.keys())} sys_len={len(sys_prompt)} user_len={len(user_msg)}")
    response = chat(sys_prompt, user_msg, temperature=0.2)
    return extract_json(response)
