# 007 — `.gitignore` 확장 + `.gitkeep` 9개로 빈 폴더 보존

- **날짜:** 2026-04-23
- **작업자:** A (PM) + Claude
- **결과물:**
  - `/.gitignore` (확장)
  - `.gitkeep` 9개: `state/projects/`, `logs/`, `outputs/`, `frontend/src/`, 5개 스킬 `examples/`
- **관련 todo:** 7-1, 7-2

---

## 왜 이 작업을 했나요?

루트 `.gitignore`에는 `.env` 한 줄만 있었어요. uv로 `.venv/`를 만들고, Python 캐시(`__pycache__/`)가 생기고, 런타임 산출물(state JSON, logs, outputs)이 쌓일 텐데 이 모두를 별도 처리하지 않으면 git에 잡음이 들어갑니다.

또 git은 **빈 폴더를 추적하지 않아요**. `state/projects/`, `logs/`, `outputs/` 같은 폴더는 런타임에 생성되는 파일들의 자리인데, 빈 채로는 클론한 사람의 디렉터리에 안 만들어져요. → `.gitkeep`으로 강제 보존.

---

## 어떤 문제가 있었나요?

### 문제 1. 산출물의 "구조는 유지, 내용은 무시" 패턴

`state/projects/{uuid}.json`은 git에 들어가면 안 되지만(런타임 데이터), 폴더는 유지돼야 해요. 단순히 `state/projects/` 라고 무시하면 폴더 자체가 git 인식에서 빠집니다.

### 문제 2. `.gitkeep`이 무시되면 안 됨

`platform-harness/state/projects/*` 로 모든 파일을 무시하면 `.gitkeep`도 함께 무시돼요. 명시적으로 `!` 패턴으로 예외 처리해야 합니다.

### 문제 3. uv 잠금 파일의 처리

`.venv/`는 무시. 하지만 `uv.lock`은 **재현성을 위해 커밋**합니다. 둘을 헷갈리지 않게 주석으로 명시.

---

## 어떻게 해결했나요?

### 1. `.gitignore` 카테고리 분리

```gitignore
# --- 비밀/환경 ---
.env
*.env
!.env.example          # 예시는 커밋

# --- Python ---
__pycache__/
*.py[cod]
.venv/

# --- uv ---
# uv.lock 은 커밋함 (재현성)

# --- IDE / OS ---
.DS_Store .vscode/ .idea/

# --- Node / Frontend (Day 5 이후) ---
node_modules/

# --- 런타임 산출물 ---
platform-harness/state/projects/*
!platform-harness/state/projects/.gitkeep

platform-harness/logs/*
!platform-harness/logs/.gitkeep

platform-harness/outputs/*
!platform-harness/outputs/.gitkeep
```

핵심 결정:

| 결정 | 이유 |
|---|---|
| 카테고리 주석 6개 | 새 항목 추가 시 어디에 넣을지 명확 |
| `*.env` + `!.env.example` | 예시 파일은 보존하되 실제 값 파일은 모두 차단 |
| `state/projects/*` + `!.gitkeep` | 폴더 구조만 유지, 런타임 JSON은 차단 |
| `.python-version` 무시 | 버전은 `pyproject.toml`의 `requires-python`이 SOT |
| Node 관련 미리 추가 | Day 5에 빠뜨리지 않게 |

### 2. `.gitkeep` 9개 배치

```
platform-harness/
├── state/projects/.gitkeep     ← 런타임 상태 자리
├── logs/.gitkeep               ← 로그 자리
├── outputs/.gitkeep            ← 생성 문서 자리
├── frontend/src/.gitkeep       ← Day 5 React 자리
└── agents/pm/skills/
    ├── service_brief/examples/.gitkeep
    ├── mvp_scope/examples/.gitkeep
    ├── user_flow/examples/.gitkeep
    ├── build_plan/examples/.gitkeep
    └── qa_plan/examples/.gitkeep
```

### 3. 동작 검증

```bash
$ git check-ignore -v platform-harness/state/projects/test.json
.gitignore:30:platform-harness/state/projects/*    platform-harness/state/projects/test.json   ✅

$ git status
A  platform-harness/state/projects/.gitkeep    ← 폴더는 유지됨 ✅
```

---

## 결과

- 루트 `.gitignore` 6개 카테고리로 확장
- 빈 폴더 9개에 `.gitkeep`
- `git status`상 빈 폴더가 모두 추적되며, 런타임 파일은 자동으로 무시됨

todo 7-1, 7-2 완료.

---

## 다음 단계

- 섹션 8 — Day 1 검증 (서버 기동 / Solar API 키 / 첫 호출 / 최종 worklog)
