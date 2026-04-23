"""스킬 폴더 → 프롬프트 블록 변환.

Anthropic Agent Skills의 자동 로딩을 직접 구현한 것.
이 20줄이 Solar API에서 Skills 개념을 흉내냄.
"""
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_skill(skill_dir: Path) -> str:
    """스킬 폴더(SKILL.md + examples/*.md)를 단일 프롬프트 블록으로 변환."""
    skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    examples_dir = skill_dir / "examples"
    if examples_dir.exists():
        example_files = sorted(examples_dir.glob("*.md"))
        if example_files:
            examples = "\n\n---\n\n".join(
                f.read_text(encoding="utf-8") for f in example_files
            )
            return f"{skill_md}\n\n## 예시(Examples)\n\n{examples}"
    return skill_md


def build_prompt(agent_name: str, skill_name: str) -> str:
    """헌법 + 에이전트 시스템 프롬프트 + 스킬을 결합한 system prompt 생성."""
    constitution = (ROOT / "constitution.md").read_text(encoding="utf-8")
    agent_prompt = (ROOT / "agents" / agent_name / "system_prompt.md").read_text(encoding="utf-8")
    skill_block = load_skill(ROOT / "agents" / agent_name / "skills" / skill_name)
    return f"{constitution}\n\n---\n\n{agent_prompt}\n\n---\n\n{skill_block}"
