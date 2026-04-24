# 013 — Day 3: Orchestrator 본 구현 + self-critique + `/generate` 라우트 (todo 10-1 ~ 10-5)

- **날짜:** 2026-04-23
- **작업자:** A (PM) + Claude
- **결과물:**
  - `platform-harness/orchestrator/flow.py` (본 구현)
  - `platform-harness/api/routes/generate.py` (본 구현)
  - `platform-harness/api/main.py` (`generate_router` 연결)
  - `platform-harness/state/projects/91f97bd4841e.json` (첫 본 실행 결과)
- **관련 todo:** 10-1, 10-2, 10-3, 10-4, 10-5

---

## 왜 이 작업을 했나요?

Day 1~2까지는 **그릇과 학습 신호**(폴더, 헌법, SKILL.md, 황금 예시)만 갖춘 상태였어요. Day 3에서 비로소 그것들을 **하나의 흐름으로 자동 연결**합니다.

Orchestrator의 역할은 단순합니다:
1. 사용자 입력을 받아
2. 5문서를 **순차로** 생성하고 (이전 문서를 다음 단계 컨텍스트로 전달)
3. 각 단계 직후 **자체 점검(self-critique)** 1회로 약점 보완
4. 모든 단계의 진행 상태를 JSON으로 저장
5. HTTP `/generate` 엔드포인트로 외부에 노출

이 5가지가 오늘의 범위. (Validator 4종과 Final Check 3종은 Day 4.)

---

## 어떤 문제가 있었나요?

### 문제 1. 5문서가 독립적으로 생성되면 정합성이 깨진다

Service Brief에서 정한 타깃이 MVP Scope에서 다른 표현으로 바뀌고, User Flow의 화면이 Build Plan에 없는 식. → **이전 문서의 본문을 다음 단계 user message에 컨텍스트로 강제 주입**해야 함.

### 문제 2. self-critique 응답을 어떻게 파싱할 것인가

LLM에게 "약점 3가지 + 수정본"을 한 번에 받으면 문제는 풀리지만, 텍스트에서 **수정본만 정확히 끄집어내야** state.documents.content를 갱신할 수 있어요. 자유 텍스트 파싱은 깨지기 쉬움.

### 문제 3. Solar API 호출이 실패하면?

5문서 × 2회(생성 + critique) = **최대 10번 호출**. 한 번이라도 실패하면 부분 결과를 어떻게 처리할지.

### 문제 4. /generate 호출 1회가 60초 이상 걸린다

동기 처리이므로 클라이언트(브라우저)는 60초 동안 기다림. MVP 한계로 수용.

---

## 어떻게 해결했나요?

### 1. `_format_prior_block()` — 정합성 자동 주입

```python
def _format_prior_block(documents: dict[str, Any]) -> str:
    parts = []
    for k in DOC_KEYS:
        d = documents.get(k)
        if d and d.get("content"):
            parts.append(f"## 이전 단계: {k}\n\n{d['content']}")
    if not parts:
        return ""
    return "\n# 이전 단계 산출물 (정합성 유지 필수 — 헌법 #4)\n\n" + "\n\n---\n\n".join(parts) + "\n"
```

`generate_doc()`은 입력 + 이전 단계들 + "이 단계를 작성" 지시를 user_msg로 묶음. 헌법 #4(정합성)을 명시적으로 인용해 정합성 우선순위를 환기.

검증 로그에서 user_msg 길이가 단계마다 누적되는 것이 보임:
- service_brief: 285자 → mvp_scope: 2,055자 → user_flow: 3,719자 → build_plan: 5,925자 → qa_plan: 8,354자

### 2. self-critique 출력 형식 강제 + `_split_critique()` 파싱

LLM에게 정확히 두 섹션만 출력하라고 요구:

```
## 약점 3가지
1. ...
2. ...
3. ...

## 수정본

(전체 마크다운 본문)
```

파서는 `## 수정본` 마커로 분할. 안전장치:
- 마커 없음 → fallback to original draft
- 수정본 길이 < 100자 → 파싱 실패로 간주, fallback

```python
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
```

검증: 5문서 모두 `critique parsed: True` 로 정상 분리됨.

### 3. 단계별 try/except + state.step 즉시 저장

```python
for skill in DOC_KEYS:
    try:
        draft = generate_doc(state, skill)
        state.documents[skill] = {"version": 1, "content": draft, ...}
        state.step = Step.SELF_CRITIQUE.value
        state_mod.save(state)  # 매 단계 저장 → 실패 시 부분 결과 보존
        ...
    except Exception as e:
        state.step = Step.FAILED.value
        state.documents[skill] = {"error": str(e), "version": 0}
        state_mod.save(state)
        return state
```

`save(state)`를 매 단계 호출하므로 실패해도 **어느 문서까지 성공했는지 JSON에 남음**. Day 4 재작업 1회 로직의 입력 자료가 됨.

### 4. `/generate` — 동기 처리 1엔드포인트

```python
@router.post("", response_model=GenerateResponse)
def generate(req: GenerateRequest) -> GenerateResponse:
    state = run(req.model_dump())
    docs = {k: DocumentOut(...) if v and "content" in v else None
            for k, v in state.documents.items()}
    return GenerateResponse(project_id=state.project_id, step=state.step, documents=docs)
```

scope v1.1의 알려진 한계("동시 다중 프로젝트 처리 X / 단일 요청 순차 처리")를 그대로 수용.

### 5. main.py에 라우터 연결

```python
from api.routes.generate import router as generate_router
app.include_router(generate_router)
```

OpenAPI 검증으로 라우트 등록 확인:
```
routes: ['/docs', '/generate', '/health', '/openapi.json', ...]
GenerateRequest fields=['target', 'problem', 'goal', 'constraints']
GenerateResponse fields=['project_id', 'step', 'documents']
```

빈 입력 422 응답도 정상.

---

## 본격 실행 결과

골든 케이스(`case_01_chatbot.json`) 입력으로 첫 본 실행:

```
project_id: 91f97bd4841e
final step: done
elapsed: 67.2s
Solar API calls: 10/10 (200 OK)
```

| 문서 | 분량 | self-critique 파싱 |
|---|---|---|
| service_brief | 1,714자 | ✅ 263자 약점 |
| mvp_scope | 1,636자 | ✅ 287자 약점 |
| user_flow | 2,177자 | ✅ 522자 약점 |
| build_plan | 2,403자 | ✅ 345자 약점 |
| qa_plan | 1,860자 | ✅ 313자 약점 |

**State JSON 23KB, 모든 문서 v=2(critique 반영본).**

### 자체 점검 품질 — 헌법 위반을 LLM이 스스로 짚어냄

Service Brief의 self-critique 첫 줄:

> 1. **핵심 가치 제안의 측정 가능성 부재**: "5분 내" "스스로 깨닫는 경험" 등 측정 기준이 명시되지 않아 효과 검증이 어려움.
> 2. **타깃 사용자 구체화 부족**: 사용 환경(스마트폰/PC, 학습 수준 차이)이 반영되지 않음.
> 3. **실행 제약 미반영**: 3인 팀의 기술 스택/역량이 고려되지 않아 MVP에 적합한지 불확실.

→ **헌법 #6(구체성 의무), #7(타깃 사용자 관점), #2(실행 제약 반영)** 을 LLM이 자발적으로 인용. 헌법이 system prompt 맨 위에 들어가 있으니 자체 점검 패턴이 자연스럽게 학습됨.

---

## 결과

todo 10-1 ~ 10-5 모두 완료. **Day 3 종료**.

```
첫 본 실행 산출물:
state/projects/91f97bd4841e.json    (23KB, 5문서 v=2)
```

---

## 알려진 한계 (Day 4·5에서 다룸)

- Validator 4종이 아직 동작하지 않음 → Day 4
- Final Check 3종 미구현 → Day 4
- 실패 시 재작업 1회 미구현 → Day 4
- 동기 처리라 60초 이상 걸리는 요청 동안 클라이언트가 멈춤 → 향후 비동기/SSE 검토 후보 (V2)
- 일부 문서 분량이 가이드를 초과(qa_plan 1,860자 등) → todo 9-8 백로그에서 다룸

---

## 다음 단계

- **Day 4** — Validator Layer + 재작업 1회 + Final Check 3종
- 또는 9-8 백로그(분량 가이드 강화)를 먼저 처리해 Day 4 진입 시 출력 분량을 길들이고 시작
