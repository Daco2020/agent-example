# Platform Harness

5개의 제품 기획 문서를 자동 생성하는 AI 협업 시스템.

## 짝 문서 (필독)

- [`scope.md`](./scope.md) — 무엇을 만들까 (북극성)
- [`../docs/platform_harness_architecture_v1.0.md`](../docs/platform_harness_architecture_v1.0.md) — 어떻게 만들까 (설계도)
- [`constitution.md`](./constitution.md) — 헌법 (모든 에이전트 공통 원칙)

## 실행 (개발)

의존성은 [`uv`](https://docs.astral.sh/uv/)로 관리합니다.

```bash
# 의존성 동기화 (최초 + 변경 시)
uv sync

# 백엔드
uv run uvicorn api.main:app --reload --port 8000

# 패키지 추가
uv add <package>

# 프론트엔드 (Day 5)
cd frontend && npm run dev
```

## 디렉터리 한눈에

| 폴더 | 역할 |
|---|---|
| `api/` | FastAPI 서버 (HTTP 인터페이스) |
| `orchestrator/` | 상태 머신 (시스템의 뇌) |
| `agents/pm/` | PM 에이전트 (5문서 생성) — MVP 활성 |
| `agents/{learning,ui,build}/` | V2 슬롯 (지금은 README만) |
| `validators/` | 4종 + final_check (3종) 검증 |
| `state/projects/` | 런타임 작업 상태 (JSON) |
| `outputs/` | 생성된 5문서 |
| `tests/` | 골든 케이스 + eval |
| `frontend/` | React (Day 5) |

## 환경 변수

`.env.example`을 복사해서 `.env`로 저장하세요.

```bash
cp .env.example .env
# SOLAR_API_KEY를 실제 값으로 채우기
```
