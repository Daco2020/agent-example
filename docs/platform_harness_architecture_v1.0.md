# Platform Harness — 기술 아키텍처 v1.0

> Platform Harness MVP의 구현 방식을 정의하는 문서.
> 무엇을 만들지는 `scope_v1.1.md`를 참조.

- **작성일:** 2026-04-23
- **상태:** 초안 (v1.0)
- **짝 문서:** `platform_harness_scope_v1.1.md`

---

## 🗺 시스템 개요

사용자 입력 → Orchestrator → PM Agent (5문서 생성) → Validator Layer (4검증) → Final Check → 5문서 출력.

3-레이어로 이해:

- **1층 — 피부 (UI)**: React 입력 폼 + 결과 화면
- **2층 — 뇌 (Orchestrator)**: Python/FastAPI 상태 머신. 순서·재시도·상태 관리 담당
- **3층 — 손발 (Agents/Validators)**: Solar API 호출 단위들

> 💡 2층이 하네스의 진짜 심장임. 1층과 3층은 교체 가능하지만 2층의 설계가 시스템 전체 성격을 정함.

---

## 🤖 에이전트 모델

### MVP: 단일 활성 에이전트

```
[활성 — 이번 MVP에서 구현]
agents/pm/
├── system_prompt.md        # 헌법 + PM 전용 지침
└── skills/
    ├── service_brief/
    ├── mvp_scope/
    ├── user_flow/
    ├── build_plan/
    └── qa_plan/

[미래 슬롯 — README만]
agents/learning/README.md
agents/ui/README.md
agents/build/README.md
```

### Validator → Future Agent 매핑

현재 Validator는 미래 에이전트의 "리뷰 모드"로 설계. V2에서 자연스럽게 흡수됨.


| 현재 Validator      | V2에서 흡수        |
| ----------------- | -------------- |
| `education_check` | Learning Agent |
| `ux_check`        | UI Agent       |
| `tech_check`      | Build Agent    |
| `qa_check`        | PM Agent 자체 점검 |


이 설계의 장점: 지금 작성하는 검증 로직이 미래 에이전트의 씨앗이 됨. 버리는 코드가 아님.

---

## 📂 폴더 구조 (전체)

```
platform-harness/
├── README.md
├── constitution.md              # 헌법 — 모든 에이전트 공통 원칙
├── scope.md                     # 스코프 선언문 v1.1
│
├── api/                         # FastAPI 서버
│   ├── main.py
│   ├── routes/
│   │   └── generate.py          # POST /generate
│   └── clients/
│       └── solar_client.py      # Solar API wrapper
│
├── orchestrator/
│   ├── flow.py                  # 상태 머신
│   ├── skill_loader.py          # 스킬 폴더 → 프롬프트 조립
│   └── state.py                 # 프로젝트별 작업 상태 관리
│
├── agents/
│   ├── pm/                      # ✅ MVP 활성
│   │   ├── system_prompt.md
│   │   └── skills/
│   │       ├── service_brief/
│   │       │   ├── SKILL.md     # 작성 원칙 + 필수 항목
│   │       │   └── examples/    # 황금 예시 2~3개 (md)
│   │       ├── mvp_scope/
│   │       ├── user_flow/
│   │       ├── build_plan/
│   │       └── qa_plan/
│   ├── learning/README.md       # 🔜 V2 자리 — 설계 메모만
│   ├── ui/README.md             # 🔜 V2
│   └── build/README.md          # 🔜 V2
│
├── validators/
│   ├── education_check/
│   │   ├── PROMPT.md
│   │   └── rubric.md
│   ├── tech_check/
│   ├── ux_check/
│   ├── qa_check/
│   └── final_check/
│       ├── consistency.md       # 정합성 검증
│       ├── feasibility.md       # 실행 가능성
│       └── education_effect.md  # 교육 효과
│
├── state/projects/              # 런타임 작업 상태 (JSON)
│
├── logs/                        # 실행 로그, 에러
├── outputs/                     # 생성된 문서 (md)
│
├── tests/
│   ├── golden_cases/            # 황금 예시 입력
│   │   ├── case_01_chatbot.json
│   │   ├── case_02_*.json
│   │   └── ...
│   └── eval.py                  # 자동 평가 스크립트
│
└── frontend/                    # React (Day 5에 작성)
    └── src/
```

---

## 🌞 Solar API 연동

### 기본 호출 (OpenAI SDK 재사용)

```python
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["SOLAR_API_KEY"],
    base_url="https://api.upstage.ai/v1"   # 공식 문서에서 최신 경로 확인
)

response = client.chat.completions.create(
    model="solar-pro2",   # 정확한 모델 문자열은 Upstage 문서 확인
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_input}
    ],
    temperature=0.3,      # 기획 문서는 일관성 중요 → 낮게
)
```

### Agent Skills 대체 구현 (스킬 로더)

Claude의 Agent Skills 자동 로딩을 못 쓰므로 직접 구현:

```python
from pathlib import Path

def load_skill(skill_dir: Path) -> str:
    """스킬 폴더를 프롬프트 블록으로 변환."""
    skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    examples_dir = skill_dir / "examples"
    if examples_dir.exists():
        examples = "\n\n---\n\n".join(
            f.read_text(encoding="utf-8")
            for f in sorted(examples_dir.glob("*.md"))
        )
        return f"{skill_md}\n\n## 예시(Examples)\n\n{examples}"
    return skill_md


def build_prompt(agent_name: str, skill_name: str) -> str:
    """헌법 + 에이전트 시스템 프롬프트 + 스킬 결합."""
    constitution = Path("constitution.md").read_text(encoding="utf-8")
    agent_prompt = Path(f"agents/{agent_name}/system_prompt.md").read_text(encoding="utf-8")
    skill_block = load_skill(Path(f"agents/{agent_name}/skills/{skill_name}"))
    return f"{constitution}\n\n{agent_prompt}\n\n{skill_block}"
```

이 20줄이 Anthropic Agent Skills의 "자동 로딩"을 대신함.

---

## 🔁 실행 흐름 (Orchestrator)

### 단계별

1. 사용자 입력 수신 (`POST /generate`)
2. Orchestrator가 `state` 객체 초기화
3. **PM Agent가 5개 문서를 순차 생성**:
  - Service Brief → MVP Scope → User Flow → Build Plan → QA Plan
  - 각 단계는 이전 단계 출력을 컨텍스트로 받음
4. **자체 점검 (self-critique)** — 각 문서 생성 직후 같은 에이전트가 "이 글의 약점을 3가지 말하라" 프롬프트로 1회 수정
5. **Validator Layer** 순차 실행 (Education → Tech → UX → QA)
6. 실패 시 **재작업 1회** (실패한 문서만 재생성)
7. **Final Check** (정합성 · 실행성 · 교육 효과)
8. 5개 문서 출력 및 저장

### 상태 관리 (JSON)

```jsonc
// state/projects/{project_id}.json
{
  "project_id": "abc123",
  "created_at": "2026-04-23T10:00:00Z",
  "input": { "target": "...", "problem": "...", ... },
  "step": "validating",
  "documents": {
    "service_brief": { "version": 2, "retries": 1, "content": "...", "self_critique": "..." },
    "mvp_scope": { "version": 1, "retries": 0, "content": "..." },
    "user_flow": null,
    "build_plan": null,
    "qa_plan": null
  },
  "validation_results": {
    "education": { "passed": true, "feedback": "..." },
    "tech": null,
    "ux": null,
    "qa": null
  },
  "final_check": null
}
```

> 이 JSON이 모든 에이전트가 공유하는 "작업 메모장". V2에서 4-에이전트가 협업할 때도 이 구조를 그대로 확장.

---

## 📊 평가(eval) 시스템

### 구조

```
tests/
├── golden_cases/
│   ├── case_01_chatbot.json       # 질문력 챗봇 (실제 타겟)
│   ├── case_02_math_tutor.json    # 가상 서비스 1
│   ├── case_03_language.json      # 가상 서비스 2
│   └── ...
└── eval.py
```

### 평가 차원 (각 문서당)


| 차원  | 기준                   |
| --- | -------------------- |
| 정확성 | 입력 정보를 올바르게 반영했는가    |
| 구체성 | 모호하지 않고 실행 가능한가      |
| 사용성 | 실제 팀이 보고 바로 일할 수 있는가 |


각 1~5점, 5개 문서 × 3차원 = 15개 점수. 버전별로 기록.

### 실행 방식

```bash
# 단일 케이스 실행 + 점수화
python tests/eval.py --case case_01_chatbot

# 이전 버전과 비교
python tests/eval.py --case case_01_chatbot --compare-to v2

# 모든 골든 케이스 일괄 실행
python tests/eval.py --all
```

### Development 모드 스팟체크

eval 자동화와 별개로, PM(A)은 Day 2~6 동안 매일:

- 무작위 1개 문서를 5분간 읽기
- "AI가 통과시켰는데 내 눈에는 이상한가?" 체크
- 이상하면 프롬프트/스킬 수정

이 5분이 LLM 자체 검증의 맹점을 메움.

---

## 🏛 헌법(Constitution) 위치

`constitution.md`는 **모든 에이전트와 Validator의 시스템 프롬프트 맨 위에 삽입**됨.

확정 원칙 8개 (전문은 `constitution_v1.0.md` 참조):

1. 사용자 의도 보존 — 임의 변경 금지, 제안은 별도 섹션
2. 실행 제약 반영 — 팀·마감·스택 무시한 답은 실패
3. 시연 가능성 우선 — "있으면 좋은"은 Out of Scope
4. 문서 간 정합성 — 충돌은 `⚠️ 정합성 경고` 블록으로 보고
5. 불확실성의 정직한 표시 — `[확인 필요]` / `[가정: ...]`
6. 구체성 의무 — 숫자·동사·기한, 무내용 표현 금지
7. 타깃 사용자 관점 — 사용자의 첫 5분을 먼저 그린다
8. 자기 검증 편향 회피 — 약점 3가지 먼저, 통과보다 실패 사유에 엄격

> 충돌 시 **번호가 빠른 원칙이 우선**.

---

## 🚀 배포 / 실행 환경

MVP 단계에서는 **로컬 개발 서버만 사용**:

- Frontend: `localhost:3000` (React dev server)
- Backend: `localhost:8000` (FastAPI uvicorn)
- 발표 시: 팀원 노트북에서 직접 시연

배포 불필요. URL 공유 불필요. 이 결정은 시간을 크게 아낌.

---

## 🔐 환경 변수

```
SOLAR_API_KEY=<업스테이지 콘솔에서 발급>
SOLAR_BASE_URL=https://api.upstage.ai/v1
FRONTEND_ORIGIN=http://localhost:3000
LOG_LEVEL=INFO
DEV_MODE=true    # true면 self-critique와 상세 로그 활성
```

---

## ⚠️ 알려진 한계 (v1.0 기준)

이번 MVP는 **의도적으로** 다음을 포함하지 않음:

- 동시에 여러 프로젝트 처리 (단일 요청 순차 처리)
- 실패 시 자동 재시도 무한 루프 (최대 1회)
- 문서 편집/롤백 UI (생성 1회만)
- 사용자 인증 (로컬 전용)
- 프롬프트 버전 관리 시스템 (git으로 수동 관리)

V2에서 검토.

---

## 📝 변경 이력


| 버전   | 날짜         | 주요 변경                                                                         |
| ---- | ---------- | ----------------------------------------------------------------------------- |
| v1.0 | 2026-04-23 | 최초 버전 — 4-에이전트 준비 구조, Solar API, 스킬 로더 직접 구현, self-critique + 검증 패턴, eval 시스템 |


