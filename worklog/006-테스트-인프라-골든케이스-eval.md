# 006 — 테스트 인프라 (골든 케이스 + eval.py 스텁)

- **날짜:** 2026-04-23
- **작업자:** A (PM) + Claude
- **결과물:**
  - `platform-harness/tests/golden_cases/case_01_chatbot.json`
  - `platform-harness/tests/eval.py`
- **관련 todo:** 6-1, 6-2

---

## 왜 이 작업을 했나요?

Day 1~5에 만든 **헌법·스킬·Validator·Orchestrator**가 정말로 좋아지는지를 측정할 도구가 필요해요.

스코프 v1.1이 정한 Definition of Done은 **"중학생 질문력 챗봇" 1건이 끊김 없이 도는 것**. 이걸 매번 사람이 손으로 검증하면 시간이 부족해요. **자동 평가** 기반이 있어야 하루에 5~10번 반복 실행하면서 프롬프트를 개선할 수 있습니다.

---

## 어떤 문제가 있었나요?

### 문제 1. "골든 케이스"가 추상적이면 매번 입력이 다름

매 실행마다 사용자가 비슷한 입력을 손으로 적으면 결과 비교가 어려워요. **고정된 입력 = 고정된 비교 기준**이라는 원칙이 필요해요.

### 문제 2. 본격 평가는 Day 6 작업

5문서 × 3차원(정확성·구체성·사용성) = 15개 점수를 매기는 본격 평가는 Orchestrator가 완성된 뒤(Day 6)에야 가능. 하지만 **인자 형태와 인터페이스**는 미리 잡아 둬야 다른 코드가 의존해요.

---

## 어떻게 해결했나요?

### 1. `case_01_chatbot.json` — 스코프 v1.1을 그대로 박제

스코프 v1.1 line 121~133의 입력값을 한 글자도 바꾸지 않고 JSON으로 옮겼어요.

```json
{
  "case_id": "case_01_chatbot",
  "input": {
    "target": "AI를 공부에 활용하지만 질문을 잘 못하는 중학생",
    "problem": "막연한 질문으로 AI 답변 품질이 낮음",
    "goal": "질문을 구체적으로 바꿔주는 코칭 챗봇 MVP",
    "constraints": "마감 5/1, 3명 팀, 평일 주간, 기획 초안 있음"
  },
  "expected_outputs": { ... },
  "notes": "이 케이스 1건이 끊김 없이 도는 게 MVP의 Definition of Done."
}
```

`expected_outputs`는 **각 문서의 합격 기준**을 한 줄로 메모. Day 6 평가 시 LLM 채점기에 컨텍스트로 주입할 예정.

### 2. `eval.py` — 인터페이스만 동작하는 스텁

argparse 기반의 인자 3종을 미리 잡았어요:

| 인자 | 역할 | 상태 |
|---|---|---|
| `--list` | 사용 가능한 케이스 출력 | ✅ 동작 |
| `--case <id>` | 단일 케이스 실행 | ⚠️ 케이스 로드까지만 |
| `--all` | 전체 실행 | ⚠️ 케이스 로드까지만 |
| `--compare-to <ver>` | 직전 버전과 비교 | 🔜 Day 6 |

핵심 결정: **케이스 파일 로드와 `argparse` 골격은 지금 완성**, 실제 점수화 로직만 Day 6로 미룸. 이렇게 하면 다른 코드(예: CI 스크립트)가 인자 형식에 의존해도 안 깨져요.

### 3. 동작 검증

```bash
$ uv run python tests/eval.py --list
case_01_chatbot

$ uv run python tests/eval.py --case case_01_chatbot
[eval] case=case_01_chatbot title=중학생 대상 질문력 향상 챗봇
[eval] (Day 6에 구현 예정. compare_to=None)
```

`--mutually_exclusive_group(required=True)`로 `--case`/`--all`/`--list` 중 하나를 안 주면 즉시 에러. 인자 누락이 조용히 흘러가지 않게.

---

## 결과

```
tests/
├── golden_cases/
│   └── case_01_chatbot.json   ← 신규
└── eval.py                    ← 신규 (스텁)
```

todo 6-1, 6-2 완료.

---

## 다음 단계

- 섹션 7 — `.gitkeep` / `.gitignore` 정리
