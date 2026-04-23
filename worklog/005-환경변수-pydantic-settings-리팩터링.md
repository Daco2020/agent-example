# 005 — 환경 변수 로드를 `pydantic-settings`로 리팩터링

- **날짜:** 2026-04-23
- **작업자:** A (PM) + Claude
- **결과물:**
  - `platform-harness/config.py` (신규)
  - `platform-harness/api/clients/solar_client.py` (수정)
  - `platform-harness/api/main.py` (안 쓰는 `os` import 제거)
  - `platform-harness/pyproject.toml` (`pydantic-settings` 추가)

---

## 왜 이 작업을 했나요?

기존 코드는 환경 변수를 **`os.environ.get(...)`** 으로 직접 읽었어요.

```python
api_key=os.environ["SOLAR_API_KEY"]
base_url=os.environ.get("SOLAR_BASE_URL", "https://api.upstage.ai/v1")
```

이 방식의 문제:

1. **타입이 항상 `str`** — `DEV_MODE=true` 같은 bool/int 값은 매번 수동 변환
2. **기본값이 코드 곳곳에 흩어짐** — `os.environ.get(..., "기본값")` 이 여러 파일에 산재
3. **필수값 검증이 늦음** — 실제 호출 시점에 `KeyError`가 터짐. 앱 기동 시점에 못 잡음
4. **`.env` 파일 자동 로드 X** — 별도로 `python-dotenv` 호출 필요

`pydantic-settings`로 옮기면 위 4가지가 한 번에 해결돼요.

---

## 어떤 문제가 있었나요?

### 문제 1. 환경 변수가 한 군데에 모이지 않음

새 환경 변수가 추가될 때마다 어디서 어떻게 읽고 있는지 grep해야 했어요. 일관된 진입점이 없으면 시간이 갈수록 정합성이 무너집니다.

### 문제 2. `.env` 파일 사용이 명시적이지 않음

스코프 v1.1·아키텍처 v1.0에 `.env` 사용 의도는 있는데, 코드 차원에서 자동 로드 메커니즘이 없었어요.

### 문제 3. 타입 안정성 부재

`DEV_MODE=true` 가 `"true"` 라는 문자열로 들어와도 모델이 모름 → `if settings.dev_mode:` 에서 항상 truthy.

---

## 어떻게 해결했나요?

### 1. 단일 진입점 `config.py` 생성

```python
# platform-harness/config.py
class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    solar_api_key: str = Field(..., description="Upstage 콘솔에서 발급")
    solar_base_url: str = "https://api.upstage.ai/v1"
    solar_model: str = "solar-pro2"
    frontend_origin: str = "http://localhost:3000"
    log_level: str = "INFO"
    dev_mode: bool = True

settings = get_settings()
```

핵심 결정:

| 항목 | 선택 | 이유 |
|---|---|---|
| `env_file=ROOT / ".env"` | 절대 경로 | 어느 디렉터리에서 실행해도 `.env` 발견 |
| `extra="ignore"` | 모르는 키 무시 | 시스템 환경 변수와 충돌 방지 |
| `solar_api_key: str = Field(...)` | 필수 | 누락 시 **앱 기동 시점에 즉시 실패** (지연 실패 X) |
| 나머지 필드 기본값 | 있음 | `.env` 없이도 개발 가능 (필수는 API 키만) |
| `@lru_cache` 싱글톤 | 적용 | 매 호출마다 `.env` 재파싱 안 함 |
| `dev_mode: bool` | bool 타입 | `"true"` → `True` 자동 변환 |

### 2. 호출자는 `from config import settings` 한 줄

```python
# api/clients/solar_client.py
from config import settings

def get_client() -> OpenAI:
    return OpenAI(api_key=settings.solar_api_key, base_url=settings.solar_base_url)
```

호출자가 `os.environ` 을 알 필요가 없어요. 새 설정 추가 시 `Settings` 클래스에 한 줄 추가만 하면 됨.

### 3. `main.py`의 안 쓰는 `os` import 제거

사용자가 직접 `allow_origins=["*"]`로 바꾼 상태(개발 편의)라 그건 그대로 두고, 안 쓰는 `os` import만 제거해 린터 경고 해소.

### 4. 동작 검증

```bash
$ SOLAR_API_KEY=dummy uv run python -c "from config import settings; print(settings.solar_base_url, settings.dev_mode)"
https://api.upstage.ai/v1 True

$ SOLAR_API_KEY=dummy uv run python -c "from api.clients.solar_client import get_client; print(type(get_client()).__name__)"
OpenAI
```

`SOLAR_API_KEY` 누락 시 즉시 `ValidationError`로 실패함도 의도대로 동작.

---

## 결과

```
platform-harness/
├── config.py                          ← 신규: 단일 설정 진입점
├── api/
│   ├── main.py                        ← 안 쓰는 os import 제거
│   └── clients/solar_client.py        ← settings 사용으로 전환
└── pyproject.toml                     ← pydantic-settings 추가
```

---

## 다음 단계

- 섹션 6 — 테스트 인프라 (`tests/golden_cases/case_01_chatbot.json` + `tests/eval.py` 스텁)
