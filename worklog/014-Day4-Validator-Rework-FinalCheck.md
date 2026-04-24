# 014 — Day 4: Validator Layer + 재작업 1회 + Final Check 3종 (todo 11-1 ~ 11-4)

- **날짜:** 2026-04-23
- **작업자:** A (PM) + Claude
- **결과물:**
  - `platform-harness/validators/__init__.py` (신규)
  - `platform-harness/validators/runner.py` (신규 — 도메인+final 호출 함수)
  - `platform-harness/orchestrator/flow.py` (validate / rework / finals 단계 추가)
  - `platform-harness/api/routes/generate.py` (응답에 validation_results, final_check 노출)
  - `state/projects/97ca97da2898.json` (첫 풀 파이프라인 결과)
- **관련 todo:** 11-1, 11-2, 11-3, 11-4

---

## 왜 이 작업을 했나요?

Day 3 끝에서는 **PM이 5문서를 쓰고 자체 점검까지** 했지만, 그 글이 **외부 검증을 통과하는지** 확인할 길이 없었어요. 자체 점검은 "내가 쓴 글의 약점을 인정"하는 안전장치이지만, 헌법 #8(자기 검증 편향)이 경고하듯 **자기 글에 후한 점수를 주는 본능**을 100% 잡지는 못합니다.

그래서 Day 4의 핵심:
1. **별도의 Validator 4종**이 외부자 시점으로 채점
2. 실패하면 **재작업 1회**로 약점을 반영
3. 마지막에 **Final Check 3종**이 5문서를 통합 점검 (정합성 · 실행성 · 교육 효과)

---

## 어떤 문제가 있었나요?

### 문제 1. 어느 Validator가 어느 문서를 보는가?

PROMPT.md는 "5문서를 검토"라고 두루뭉술. 매번 4 validator × 5 문서 = 20회 호출하면 시간/비용 폭증. → **1:1 매핑** 단순화.

### 문제 2. LLM 응답에서 JSON을 어떻게 안전하게 빼는가?

LLM은 가끔 ` ```json ... ``` ` 코드펜스로 감싸고, 가끔 그냥 본문에 JSON을 붙여요. 둘 다 처리하는 추출기가 필요.

### 문제 3. 재작업 컨텍스트는 어떻게 구성하는가?

재작업 시 PM 에이전트가 받는 정보:
- 원래 입력
- 다른 4개 문서 (정합성)
- 자기가 쓴 이전 초안
- Validator의 약점 + 재작업 제안

이 4가지를 한 user_msg에 묶어 줘야 의미 있는 재시도가 됨.

### 문제 4. 재작업을 또 실패하면 무한 루프?

scope v1.1 line 86: "재작업: 최대 1회". → `state.documents[skill].retries` 카운터로 강제. 이미 1회 재작업한 문서는 두 번째 검증에서 또 실패해도 그냥 결과로 남김.

---

## 어떻게 해결했나요?

### 1. 1:1 Validator → Document 매핑

```python
VALIDATOR_TARGETS = {
    "education": "service_brief",   # 학습 가치 제안 검토
    "tech":      "build_plan",      # 실행 가능성 검토
    "ux":        "user_flow",       # 사용자 경험 검토
    "qa":        "qa_plan",         # 검증 설계 검토
}
# mvp_scope는 final_check.consistency가 다른 4개와 함께 본다.
```

각 도메인 Validator가 가장 관련 큰 1개 문서만 봄. **호출 4회**로 4종 모두 검증.

### 2. `validators/runner.py` — 통합 호출 모듈

```python
def load_domain_validator_prompt(name: str) -> str:
    constitution = _read(ROOT / "constitution.md")
    prompt = _read(ROOT / "validators" / f"{name}_check" / "PROMPT.md")
    rubric = _read(ROOT / "validators" / f"{name}_check" / "rubric.md")
    return f"{constitution}\n\n---\n\n{prompt}\n\n---\n\n{rubric}"
```

도메인: 헌법 + PROMPT.md + rubric.md 결합.
Final: 헌법 + final_check/{name}.md 결합.

JSON 추출:
```python
def extract_json(text: str) -> dict:
    # 1. 코드펜스 우선
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if m: return json.loads(m.group(1))
    # 2. 첫 { ~ 마지막 } 폴백
    start, end = text.find("{"), text.rfind("}")
    if start >= 0 and end > start:
        return json.loads(text[start:end+1])
    raise ValueError(...)
```

두 패턴 모두 처리.

### 3. `flow.py` — 상태 머신 4단계 확장

```
GENERATING → SELF_CRITIQUE (각 문서)
   → VALIDATING (4 도메인)
   → REWORK (실패 문서만, retries=0인 것만)
   → VALIDATING (재검증)
   → FINAL_CHECK (3종, 통과 여부 무관 보고 목적)
   → DONE
```

핵심 함수:
- `validate_all(state) → list[failed_validator_names]`
- `rework_doc(state, vname)` — retries 카운터로 1회 한도 보장
- `run_finals(state)` — 5문서 전체를 묶어 3종 final check

### 4. 재작업 user_msg 구성

```python
user_msg = (
    _format_input_block(state.input)
    + _format_prior_block(state.documents, exclude=target)
    + f"# 이전 초안 ({target})\n\n{prev['content']}\n\n"
    + f"# 검증기({vname})가 지적한 약점\n\n{weaknesses_text}\n\n"
    + f"# 검증기 재작업 제안\n\n{rework_suggestion}\n\n"
    + f"# 작업 지시\n\n위 약점과 제안을 반영해 **{target}** 문서를 다시 작성하세요."
)
```

PM 에이전트는 자기 약점을 **명시적으로 보고** 재작성 — sycophancy 회피.

### 5. `/generate` 응답 확장

```python
class GenerateResponse(BaseModel):
    project_id: str
    step: str
    documents: dict[str, Optional[DocumentOut]]
    validation_results: dict[str, Optional[dict[str, Any]]]   # 신규
    final_check: Optional[dict[str, Any]] = None              # 신규
```

`DocumentOut`에 `retries` 필드 추가 — 클라이언트가 재작업 여부 식별.

---

## 풀 파이프라인 첫 실행 결과

```
project_id: 97ca97da2898
elapsed: 151.4s
Solar API 호출: 27회 (200 OK)
   = 5 PM gen + 5 critique
   + 4 validator pass1
   + 3 rework + 3 critique (실패한 3건만)
   + 4 validator pass2
   + 3 final check
final step: done
```

### 상세 결과

**Documents (재작업 흔적)**
| 문서 | version | retries | 분량 |
|---|---|---|---|
| service_brief | 3 | 1 | 1,517자 (rework 됨) |
| mvp_scope | 2 | 0 | 1,715자 |
| user_flow | 3 | 1 | 2,345자 (rework 됨) |
| build_plan | 2 | 0 | 2,359자 |
| qa_plan | 3 | 1 | 1,938자 (rework 됨) |

**Validator pass1 → pass2**
| Validator | pass1 | pass2 | rework로 전환? |
|---|---|---|---|
| education | ❌ (3,4,4) | ❌ (3,4,4) | 변화 없음 — 인지 부담 항목이 4점 미만 |
| tech | ✅ (5,4,5) | (재실행 안 함) | 처음부터 통과 |
| ux | ❌ | ✅ (5,5,5) | **재작업으로 통과 전환** |
| qa | ❌ | ❌ (5,3,4) | auto_vs_manual 항목이 4점 미만 |

**Final Check** — 3종 모두 부적합 (각 5건 violations/concerns)

### 의미 있는 관찰

1. ✅ **재작업 메커니즘이 실제로 작동** — ux는 첫 검증 실패 → 재작업 → 통과로 전환
2. ✅ **Validator 4개 모두 sycophancy 회피** — 헌법 #8 따라 약점 3개 식별 후 점수
3. ✅ **재작업 한도 1회 강제 정상** — retries=1인 문서는 검증 또 실패해도 더 안 만짐
4. ✅ **Final Check가 부적합을 솔직하게 보고** — 통과 쪽으로 기울지 않음
5. ⚠️ **Final Check가 너무 엄격할 수 있음** — 5문서 모두 모든 final 항목에서 5건씩 violations가 나옴. 이는 (a) 시스템이 정직하다는 신호이거나 (b) 점검 항목이 너무 많아 거의 항상 무언가 걸린다는 신호. → Day 5/6에서 rubric/항목 톤 보정 후보.

---

## 결과

todo 11-1 ~ 11-4 완료. **Day 4 종료**.

```
state/projects/97ca97da2898.json    # 풀 파이프라인 결과 (검증·재작업·final 모두 포함)
```

---

## 알려진 한계 (다음 단계에서 다룸)

- **Final Check가 거의 항상 부적합**으로 판정 — rubric 톤 조정 또는 합격선 완화 필요. Day 6 eval 본 구현과 함께 보정.
- 일부 문서 분량 초과(~2,400자) 여전 — todo 9-8 백로그
- **27회 호출 × 60원/회 = 1,600원/실행** 가량. 골든 케이스 1회 검증 비용 감안. Day 6에서 캐시·요약 검토.

---

## 다음 단계

- **Day 5** — 프론트엔드 (todo 12-1 ~ 12-4)
- 또는 9-8(분량 가이드 강화) + Validator rubric 톤 보정 먼저
