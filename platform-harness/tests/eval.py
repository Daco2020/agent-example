"""평가(eval) 스크립트 — 골든 케이스를 실행하고 점수화한다.

사용 예 (Day 6 본격 사용):
    uv run python tests/eval.py --case case_01_chatbot
    uv run python tests/eval.py --all
    uv run python tests/eval.py --case case_01_chatbot --compare-to v2

지금은 인자 파싱과 케이스 로드까지만. 실제 점수 계산은 Day 6.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

CASES_DIR = Path(__file__).resolve().parent / "golden_cases"


def load_case(case_id: str) -> dict:
    path = CASES_DIR / f"{case_id}.json"
    if not path.exists():
        raise SystemExit(f"케이스 파일 없음: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def list_cases() -> list[str]:
    return sorted(p.stem for p in CASES_DIR.glob("*.json"))


def run_case(case_id: str, compare_to: str | None = None) -> int:
    """단일 케이스 실행. 0 = 합격, 1 = 불합격."""
    case = load_case(case_id)
    print(f"[eval] case={case_id} title={case['title']}")
    # TODO Day 6: orchestrator.flow.run(case["input"])
    # TODO Day 6: 5문서 × 3차원(정확성·구체성·사용성) 점수화
    # TODO Day 6: compare_to 인자가 있으면 직전 버전과 diff
    print(f"[eval] (Day 6에 구현 예정. compare_to={compare_to})")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Platform Harness eval runner")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--case", help="실행할 골든 케이스 ID (확장자 없이)")
    g.add_argument("--all", action="store_true", help="모든 골든 케이스 실행")
    g.add_argument("--list", action="store_true", help="사용 가능한 케이스 목록")
    p.add_argument("--compare-to", help="비교 기준 버전 태그 (예: v2)")
    args = p.parse_args(argv)

    if args.list:
        for c in list_cases():
            print(c)
        return 0

    if args.all:
        results = [run_case(c) for c in list_cases()]
        return 0 if all(r == 0 for r in results) else 1

    return run_case(args.case, compare_to=args.compare_to)


if __name__ == "__main__":
    sys.exit(main())
