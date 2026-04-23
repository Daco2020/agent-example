# 004 — Validator 스텁 7종 (4 + final 3) 작성

- **날짜:** 2026-04-23
- **작업자:** A (PM) + Claude
- **결과물:**
  - `validators/{education_check,tech_check,ux_check,qa_check}/{PROMPT.md, rubric.md}` (4×2 = 8 파일)
  - `validators/final_check/{consistency, feasibility, education_effect}.md` (3 파일)
- **관련 todo:** 5-1 ~ 5-5

---

## 왜 이 작업을 했나요?

5문서가 만들어진 후 **누가 통과 여부를 결정하느냐**의 문제예요.

PM 자신이 "내 글 좋아!" 라고 통과시키면 데모 직전에 엉성한 문서가 나옵니다. (스코프 v1.1의 sycophancy 경고)
그래서 **별도의 Validator 레이어**가 한 번 더 검토해야 해요.

이번 MVP의 Validator 구조:

| 종류 | 역할 |
|---|---|
| Education Check | 학습자 관점 |
| Tech Check | 개발 실행 가능성 |
| UX Check | 사용자 경험 |
| QA Check | 검증 설계 |
| Final Check (3종) | 5문서 전체의 정합성·실행성·교육 효과 |

---

## 어떤 문제가 있었나요?

### 문제 1. Validator도 sycophancy 위험에서 자유롭지 않다

검증기 역시 LLM이라 "통과 쪽으로 기울기" 쉬워요.
헌법 #8(자기 검증 편향 회피)을 적용하지 않으면 **검증의 검증**이 필요한 무한 루프에 빠집니다.

### 문제 2. "통과/불통과"의 기준이 모호하면 디버깅이 안 됨

LLM이 그냥 "이 문서는 좋습니다"라고만 답하면 어느 부분이 약한지 모릅니다. 약점 → 점수 → 합격선의 분리가 필요해요.

### 문제 3. Validator는 곧 V2 에이전트의 씨앗

`education_check` → Learning Agent, `tech_check` → Build Agent, `ux_check` → UI Agent. 지금 만드는 코드가 V2에 흡수될 거라는 점을 README에 박아 둬야 일관된 설계를 유지합니다.

---

## 어떻게 해결했나요?

### 1. 7개 Validator 모두 동일한 PROMPT/rubric 패턴

**4종 (각 도메인)**
```
PROMPT.md → 역할 / 입력 / 작업 지침 4단계 / 출력 JSON 스키마
rubric.md → 1·3·5점 기준 표 + 합격선 (모든 항목 4점 이상)
```

**Final Check 3종**
```
역할 한 줄 + 점검 항목 표 (5개) + 출력 JSON 스키마
```

### 2. 헌법 #8을 PROMPT.md 작업 지침 1번에 박음

각 PROMPT.md의 첫 번째 작업 지침이 동일해요:

> 1. 헌법 #8(자기 검증 편향 회피)을 따른다 — **약점 3가지를 먼저** 찾는다.

이걸로 Validator가 "통과 쪽 편향"에 자동으로 저항합니다. 출력 JSON에도 `weaknesses` 필드를 강제로 넣어 LLM이 약점을 안 찾으면 빈 배열로 자백하게 했어요.

### 3. "합격선 = 모든 항목 4점 이상"으로 단순화

평균 점수가 아니라 **최소 점수**를 쓴 이유: 한 항목이라도 1~2점이면 그 영역이 빵꾸 난 거예요. 평균은 높을 수 있어도 빵꾸가 있으면 데모가 망합니다.

### 4. JSON 출력 스키마 강제

```json
{
  "passed": false,
  "scores": {...},
  "weaknesses": ["...", "...", "..."],
  "feedback": "...",
  "rework_suggestion": "..."
}
```

`rework_suggestion`은 재작업(헌법보다는 워크플로우 룰: 1회 한정)에 그대로 input으로 넣을 수 있게 만든 필드. PM 에이전트가 "뭐 고치라고요?"를 묻지 않게.

### 5. Final Check 3종은 5문서 **전체**를 본다

각 도메인 Validator가 단일 문서를 보는 반면, Final Check는 5문서가 **합쳐졌을 때 일관된지**를 봅니다.

| Final Check | 비추는 것 |
|---|---|
| consistency | 문서끼리 충돌 (예: Brief 타깃 ≠ Scope 타깃) |
| feasibility | 마감·인원·외부 의존성 등 현실 제약 |
| education_effect | 학습자 가치가 실제로 만들어지는가 |

---

## 결과

```
validators/
├── education_check/{PROMPT.md, rubric.md}   ← 신규
├── tech_check/{PROMPT.md, rubric.md}        ← 신규
├── ux_check/{PROMPT.md, rubric.md}          ← 신규
├── qa_check/{PROMPT.md, rubric.md}          ← 신규
└── final_check/
    ├── consistency.md         ← 신규
    ├── feasibility.md         ← 신규
    └── education_effect.md    ← 신규
```

todo 5-1 ~ 5-5 완료.

---

## 다음 단계

- 새 요청: 환경 변수를 `pydantic-settings`로 리팩터링
- 이어서 섹션 6 — 테스트 인프라 (golden_cases JSON + eval.py 스텁)
