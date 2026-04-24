# 010 — Day 2: Service Brief 황금 예시 + 첫 PM 호출 성공

- **날짜:** 2026-04-23
- **작업자:** A (PM) + Claude
- **결과물:**
  - `agents/pm/skills/service_brief/examples/example_01_chatbot.md` (황금 예시)
  - `outputs/case_01_chatbot__service_brief__20260423-143734.md` (첫 LLM 출력)
- **관련 todo:** 9-1, 9-2, 9-3, 9-4, 9-5

---

## 왜 이 작업을 했나요?

Day 1까지는 **그릇**을 만들었어요. Day 2는 그 그릇에 **무엇을 어떻게 담는지**를 보여 주는 첫 번째 실험이에요.

오늘 검증할 가설 4개:
1. **헌법+system prompt+SKILL.md+예시 결합**이 모델 출력을 우리가 원하는 형식으로 안내한다
2. `skill_loader.build_prompt()`가 4개 조각을 정확한 순서로 조립한다
3. **Solar Pro 2가 한국어 기획 문서**를 적절히 생성할 수 있다
4. 사람이 보기에 **"쓸 만한"** 결과가 나온다

---

## 어떤 문제가 있었나요?

### 문제 1. 황금 예시가 없으면 모델이 형식을 잡지 못한다

SKILL.md에 "필수 섹션 6개"라고 적어도, **어떤 톤·어떤 깊이·어떤 표 구조**를 원하는지는 예시 1장 보여 주는 게 천 마디 설명보다 빠름.

### 문제 2. 첫 호출에서 LLM의 행동이 보장되지 않음

처음 호출하기 전엔:
- Solar가 헌법의 표기 약속(`[가정: ...]`, `## 제안(Suggestion)`)을 따를지
- 분량 가이드(800~1200자)를 지킬지
- 황금 예시를 단순 복사할지, 응용할지

→ 호출해 봐야 알 수 있는 것들. **첫 결과가 어떻든 학습 신호**임.

---

## 어떻게 해결했나요?

### 1. 황금 예시 1장 손작성 (9-1)

질문력 코치 챗봇 케이스로 SKILL.md의 6개 섹션을 그대로 채웠어요. 의도적으로 넣은 요소:

| 요소 | 의도 |
|---|---|
| 첫 5분 시나리오를 **표**로 표현 | 다음 호출에서도 표 형식 유지 유도 |
| `## 제안(Suggestion)` 섹션 분리 | 헌법 #1(사용자 의도 보존)의 시각적 패턴 학습 |
| `[가정: ...]` 2개 박음 | 헌법 #5(불확실성 정직 표시) 패턴 학습 |
| **숫자·동사** 위주 표현 ("5배", "3가지") | 헌법 #6(구체성) 학습 |

### 2. 프롬프트 어셈블리 검증 (9-2)

```bash
$ uv run python -c "from orchestrator.skill_loader import build_prompt; p = build_prompt('pm', 'service_brief'); print(len(p), 'chars')"
3987 chars

✅ has_constitution    헌법 본문 포함 ("사용자 의도 보존")
✅ has_pm_prompt       PM system prompt 포함 ("제품 기획 PM 에이전트")
✅ has_skill           SKILL.md 본문 포함 ("필수 섹션")
✅ has_example_section "## 예시(Examples)" 섹션 자동 추가
✅ has_example_content 황금 예시 본문 포함 ("질문력 코치 챗봇")
```

`skill_loader.py`의 20줄이 의도대로 동작.

### 3. 첫 PM 호출 (9-3)

골든 케이스 `case_01_chatbot.json`의 입력값을 user message로 구성:

```python
inp = case["input"]
user_msg = f"""# 입력
- **타깃 사용자**: {inp['target']}
- **해결할 문제**: {inp['problem']}
- **목표**: {inp['goal']}
- **실행 제약**: {inp['constraints']}

위 입력을 바탕으로 **Service Brief**를 SKILL.md의 형식과 분량 가이드에 맞게 작성해 주세요."""

result = chat(build_prompt("pm", "service_brief"), user_msg, temperature=0.3)
```

→ 1,453자 출력. `outputs/case_01_chatbot__service_brief__{timestamp}.md`로 저장.

### 4. 사람 스팟체크 (9-4) — 헌법 #8 약점 먼저 3가지

**잘된 점**

- ✅ 6개 필수 섹션 모두 포함
- ✅ `[가정: ...]` 2개 + `[확인 필요: ...]` 1개 — 헌법 #5 자발적 적용
- ✅ `## 제안(Suggestion)` 섹션 분리
- ✅ 시나리오를 **표**로 작성 (예시 영향)
- ✅ 황금 예시(수학)를 그대로 복사하지 않고 **광합성 실험**으로 응용 — 일반화 능력 확인

**약점 3가지 (개선 필요)**

1. **자기 분량 메모 추가** — 출력 마지막에 `> **분량**: 1,023자` 라는 메타 정보를 자발적으로 붙임. SKILL.md에 요구하지 않은 군더더기. → SKILL.md에 "메타 정보 추가 금지" 한 줄 보강 필요.
2. **시나리오 0~4분 타이밍이 비현실적** — 사용자가 입력하고 답변 보고 응답하는 시간이 1분이라는 가정은 빠듯함. 황금 예시도 같은 문제 → 예시 자체를 "단계 1~5"로 바꿔 분 단위 표시 제거.
3. **"5배 더 구체적인 답변"** — 헌법 #6(구체성 의무) 위반. 측정 근거 없는 숫자. 황금 예시에서 그대로 가져온 표현. → 황금 예시 수정 시 "측정 근거 있는 표현으로만"이라는 학습 신호 보강.

**총평**: Solar Pro 2의 첫 출력이 **데모에 사용 가능한 수준**. 약점 3개는 모두 황금 예시 자체에 뿌리가 있으므로, **예시를 다듬으면** LLM 출력도 자연스럽게 개선될 것으로 예상.

---

## Day 2 가설 검증 결과

| 가설 | 결과 |
|---|---|
| 헌법+SKILL+예시 결합이 형식을 안내 | ✅ 6개 섹션 자동 준수 |
| `build_prompt` 어셈블리 정확 | ✅ 5개 체크 통과 |
| Solar Pro 2의 한국어 기획 능력 | ✅ 자연스럽고 구조적 |
| 사람이 보기에 쓸 만함 | ✅ (단, 약점 3개 보완 필요) |

---

## 결과 파일

```
agents/pm/skills/service_brief/examples/
└── example_01_chatbot.md       ← 신규 (황금 예시)

outputs/
└── case_01_chatbot__service_brief__20260423-143734.md   ← 첫 LLM 출력
```

todo 9-1 ~ 9-5 완료.

---

## 다음 단계 (Day 2 후속 + Day 3 진입 옵션)

### 즉시 처리 가능한 잔무 (오늘 추가)
- 황금 예시 다듬기 (분량 메모 금지·분 단위 제거·"5배" 같은 무근거 표현 제거)
- 다른 4개 스킬(mvp_scope, user_flow, build_plan, qa_plan)에도 황금 예시 1장씩 작성

### Day 3 (todo 10-1 ~ 10-5)
- `orchestrator/flow.run()` 본 구현 — 5문서 순차 생성
- self-critique 1회 추가
- `/generate` 라우트 연결
