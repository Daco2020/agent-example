# 009 — Solar API 첫 호출 성공 + `.env` 운용 룰 정리

- **날짜:** 2026-04-23
- **작업자:** A (PM) + Claude
- **결과물:**
  - `platform-harness/.env.example` (실키 → placeholder로 복구)
  - `platform-harness/api/clients/solar_client.py` (`os.environ` → `settings` 재리팩터)
- **관련 todo:** 8-2, 8-3

---

## 왜 이 작업을 했나요?

Day 1 막바지에 사용자 A가 Solar API 키를 발급받고 호출 테스트를 했더니 다음 에러가 났어요:

```
KeyError: 'SOLAR_API_KEY'
```

키를 분명히 넣었는데 왜 못 찾을까요? 두 가지 원인이 겹쳐 있었어요.

---

## 어떤 문제가 있었나요?

### 문제 1. 키가 잘못된 파일에 들어감 (또는 양쪽 다)

`.env.example`에 실제 키가 들어가 있었어요. 이 파일은:

- **`.gitignore`에서 예외(`!.env.example`)로 처리됨 = git 추적 대상**
- **앱은 `.env`를 읽도록 설계됨** (`.env.example`은 템플릿용)

따라서 키를 `.env.example`에만 두면:
1. 앱이 못 읽음 → `KeyError`
2. 커밋하면 키가 git history에 영구 박힘 → **보안 사고**

### 문제 2. `solar_client.py`가 `.env`를 자동 로드하지 않음

worklog 005에서 `pydantic-settings`로 리팩터한 `solar_client.py`가 어느 시점에 `os.environ` 직접 호출 버전으로 되돌아가 있었어요.

- `os.environ`은 OS 환경 변수만 읽음. **`.env` 파일을 자동으로 읽지 않음.**
- `pydantic-settings`의 `BaseSettings(env_file=...)`만 자동 로드 가능.

즉, **`.env`에 키를 넣어도 `os.environ`은 그걸 모름**.

---

## 어떻게 해결했나요?

### 1. `.env.example` 복구 (placeholder)

```bash
SOLAR_API_KEY=up_xxxxxxxxxxxxxxxxxxxxxxxx
SOLAR_BASE_URL=https://api.upstage.ai/v1
SOLAR_MODEL=solar-pro2
FRONTEND_ORIGIN=http://localhost:3000
LOG_LEVEL=INFO
DEV_MODE=true
```

이 파일은 **항상 placeholder만** 들어갑니다. 새 팀원이 보고 `cp .env.example .env` 후 자기 키를 채우는 용도.

### 2. `.env`는 이미 같은 키로 작성되어 있었음

확인해보니 사용자 A가 `.env`에도 같은 내용을 복사해 둔 상태. 추가 작업 없음.

### 3. `solar_client.py`를 `settings` 사용으로 재리팩터

```python
# Before (os.environ - .env 자동 로드 X)
def get_client() -> OpenAI:
    return OpenAI(
        api_key=os.environ["SOLAR_API_KEY"],
        base_url=os.environ.get("SOLAR_BASE_URL", "https://api.upstage.ai/v1"),
    )

# After (settings - .env 자동 로드 O)
from config import settings

def get_client() -> OpenAI:
    return OpenAI(api_key=settings.solar_api_key, base_url=settings.solar_base_url)
```

worklog 005의 의도를 다시 적용. `config.Settings`의 `env_file` 옵션이 자동으로 `.env`를 읽어요.

### 4. 호출 테스트

```bash
$ uv run python -c "from api.clients.solar_client import chat; print(chat('짧게 인사', '안녕'))"

안녕하세요! 😊
반갑습니다. 무엇을 도와드릴까요?
(간단한 인사나 질문, 요청 사항을 알려주시면 빠르게 답변해 드릴게요!)
```

✅ **Solar Pro 2 첫 응답 수신**.

---

## 보안 액션 — ⚠️ 사용자 A에게

노출된 키 `up_C47WPkVgS55xDbfEIHUw1t4RenxB9` 는 다음 위치에 한 번이라도 들어갔어요:

- `.env.example` (git 추적 대상)
- 채팅 메시지

따라서 **즉시 회전(rotate)하세요**:

1. Upstage 콘솔에서 해당 키 무효화
2. 새 키 발급
3. **`.env`에만** 새 키 입력
4. 만약 `git add .env.example` 또는 `git commit` 했었다면 git history에서 제거 (`git filter-repo` 등) 또는 새 저장소로 이전

---

## 운용 규칙 (앞으로 지킬 것)

| 파일 | 용도 | git 상태 |
|---|---|---|
| `.env.example` | 새 팀원용 템플릿 (placeholder만) | **커밋함** |
| `.env` | 실제 키 | **커밋 절대 금지** (`.gitignore`로 차단됨) |

테스트는 항상:
```bash
cd platform-harness && uv run python -c "..."
```

`uv run`이 `.env`를 자동 로드하지 않아도, `pydantic-settings`의 `Settings(env_file=...)`이 절대경로로 `.env`를 읽으므로 동작.

---

## 결과

- todo 8-2, 8-3 완료 → **Day 1 모든 항목 ✅**
- Solar Pro 2 호출 동작 확인
- `.env` / `.env.example` 운용 규칙 명문화

---

## 다음 단계

**Day 2 진입 가능** — Service Brief 황금 예시 1장 작성 + 첫 PM 호출.

todo.md의 Day 2 항목 (9-1 ~ 9-5) 으로 이어집니다.
