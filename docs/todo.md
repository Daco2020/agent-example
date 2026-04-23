# Platform Harness — TODO

> 짝 문서: [`platform_harness_scope_v1.1.md`](./platform_harness_scope_v1.1.md), [`platform_harness_architecture_v1.0.md`](./platform_harness_architecture_v1.0.md), [`constitution_v1.0.md`](./constitution_v1.0.md)
>
> 진행 방식: **하나씩 처리**. 한 항목 끝나면 체크 → 다음 항목.
> 작업 단위가 끝날 때마다 `worklog/NNN-제목.md` 남기기.

---

## ✅ 완료

- [x] **0-1.** 스코프 v1.1 확정 (`docs/platform_harness_scope_v1.1.md`)
- [x] **0-2.** 아키텍처 v1.0 확정 (`docs/platform_harness_architecture_v1.0.md`)
- [x] **1.** 헌법 v1.0 작성 (`docs/constitution_v1.0.md`) — worklog 001
- [x] **2-A.** 폴더 구조 생성 (`platform-harness/` 전체 트리)
- [x] **2-B.** 의존성 관리 — `uv` 기반으로 `pyproject.toml` 초기화 + 5개 패키지 추가
- [x] **2-C.** 핵심 골격 코드:
  - `orchestrator/skill_loader.py` (실제 구현 — 헌법+에이전트+스킬 결합)
  - `orchestrator/state.py` (ProjectState dataclass + save/load)
  - `orchestrator/flow.py` (Step enum + run 시그니처)
  - `api/main.py` (FastAPI app + /health)
  - `api/routes/generate.py` (인터페이스만)
  - `api/clients/solar_client.py` (OpenAI SDK 래퍼)
- [x] **2-D.** 설정 파일: `.env.example`, `README.md`
- [x] **2-E.** 심볼릭 링크: `platform-harness/{constitution,scope}.md` → `docs/`
- [x] **2-F.** 환경 변수 → `pydantic-settings` 리팩터링 (`config.py` 단일 진입점) — worklog 005

---

## 🔜 Day 1 마무리 (지금 할 일)

### 3. PM 에이전트 시스템 프롬프트 + 스킬 5종

- [x] `agents/pm/system_prompt.md`
- [x] `agents/pm/skills/service_brief/SKILL.md`
- [x] **3-1.** `agents/pm/skills/mvp_scope/SKILL.md` 작성 — worklog 002
- [x] **3-2.** `agents/pm/skills/user_flow/SKILL.md` 작성 — worklog 002
- [x] **3-3.** `agents/pm/skills/build_plan/SKILL.md` 작성 — worklog 002
- [x] **3-4.** `agents/pm/skills/qa_plan/SKILL.md` 작성 — worklog 002

### 4. V2 슬롯 README 3종

- [x] **4-1.** `agents/learning/README.md` (Learning Agent 자리) — worklog 003
- [x] **4-2.** `agents/ui/README.md` (UI Agent 자리) — worklog 003
- [x] **4-3.** `agents/build/README.md` (Build Agent 자리) — worklog 003

### 5. Validator 스텁 (4종 + final 3종)

- [x] **5-1.** `validators/education_check/{PROMPT.md, rubric.md}` — worklog 004
- [x] **5-2.** `validators/tech_check/{PROMPT.md, rubric.md}` — worklog 004
- [x] **5-3.** `validators/ux_check/{PROMPT.md, rubric.md}` — worklog 004
- [x] **5-4.** `validators/qa_check/{PROMPT.md, rubric.md}` — worklog 004
- [x] **5-5.** `validators/final_check/{consistency,feasibility,education_effect}.md` — worklog 004

### 6. 테스트 인프라

- [x] **6-1.** `tests/golden_cases/case_01_chatbot.json` (질문력 챗봇 — scope v1.1 line 121~133 입력값) — worklog 006
- [x] **6-2.** `tests/eval.py` 스텁 (--case / --all / --compare-to 인자만) — worklog 006

### 7. .gitkeep / .gitignore 정리

- [x] **7-1.** 빈 폴더에 `.gitkeep` 추가: `state/projects/`, `logs/`, `outputs/`, `frontend/src/`, 각 skills/examples/ — worklog 007
- [x] **7-2.** `.gitignore`에 `state/projects/*.json` (단 .gitkeep 제외), `logs/*.log`, `outputs/*`, `.env`, `__pycache__/`, `.venv/` 추가 — worklog 007

### 8. Day 1 검증

- [x] **8-1.** `/health` 200 OK 확인 (TestClient로 검증, 서버 기동 불필요) — worklog 008
- [x] **8-2.** Solar API 키 발급 + `.env` 작성 — worklog 009
- [x] **8-3.** Solar API 호출 1회 성공 확인 — worklog 009
- [x] **8-4.** Day 1 마무리 worklog `008-Day1-마무리-서버검증.md` 작성 — worklog 008

---

## 📅 Day 2 — Service Brief 모범답안 + PM 호출 첫 성공

- [ ] **9-1.** Service Brief "황금 예시" 1장 손작성 → `agents/pm/skills/service_brief/examples/example_01_chatbot.md`
- [ ] **9-2.** `skill_loader.build_prompt("pm", "service_brief")` 결과를 출력해 검증
- [ ] **9-3.** Solar에 호출 → 첫 Service Brief 생성 → `outputs/`에 저장
- [ ] **9-4.** PM(A) 5분 스팟체크 → 프롬프트/예시 보강
- [ ] **9-5.** worklog `003-Service-Brief-첫-생성.md`

---

## 📅 Day 3 — Orchestrator 본 구현 + 5문서 순차 생성

- [ ] **10-1.** `orchestrator/flow.run()` 구현 (5문서 순차 생성)
- [ ] **10-2.** 자체 점검(self-critique) 1회 추가
- [ ] **10-3.** State JSON 저장/갱신 동작 확인
- [ ] **10-4.** `/generate` 라우트 연결
- [ ] **10-5.** worklog `004-Orchestrator-본구현.md`

---

## 📅 Day 4 — Validator Layer + 재작업 1회 + Final Check

- [ ] **11-1.** Validator 4종 실제 호출 구현
- [ ] **11-2.** 실패 시 재작업(최대 1회) 로직
- [ ] **11-3.** Final Check 3종 (정합성·실행성·교육 효과)
- [ ] **11-4.** worklog `005-검증-레이어.md`

---

## 📅 Day 5 — 프론트엔드

- [ ] **12-1.** React 프로젝트 셋업 (`frontend/`)
- [ ] **12-2.** 입력 폼 (target/problem/goal/constraints 4필드)
- [ ] **12-3.** 결과 화면 (5문서 탭/아코디언)
- [ ] **12-4.** worklog `006-프론트엔드.md`

---

## 📅 Day 6 — 골든 케이스 통과 + 데모 리허설

- [ ] **13-1.** `python tests/eval.py --case case_01_chatbot` 통과
- [ ] **13-2.** 골든 케이스 2~3개 추가 (eval 안정성 확인)
- [ ] **13-3.** 발표 시연 리허설 (사람 A 담당)
- [ ] **13-4.** worklog `007-Day6-데모-준비.md`

---

## 🚧 Backlog (Out of Scope, V2에서 검토)

- 동시 다중 프로젝트 처리
- 무한 재작업 루프
- 문서 편집/롤백 UI
- 사용자 인증
- 프롬프트 버전 관리 시스템
- Learning/UI/Build 에이전트 실제 구현
