# Build Plan — 질문력 코치 챗봇 (예시)

## 기술 스택 한 표

| 항목 | 값 |
|---|---|
| Frontend | React 18 + Vite, 단일 페이지 (`localhost:3000`) |
| Backend | FastAPI (Python 3.12, uvicorn, `localhost:8000`) |
| LLM | Solar Pro 2 (Upstage), OpenAI 호환 SDK 사용 |
| 저장소 | 로컬 JSON 파일 (`state/sessions/{id}.json`) — DB 없음 |
| 배포 | 발표용 노트북 로컬 실행. 외부 배포 없음 |

## 시스템 구성도

```
[사용자 모바일 브라우저]
        │ HTTPS (개발 시 HTTP)
        ▼
[React Frontend  :3000]
        │ POST /improve_question
        ▼
[FastAPI Backend :8000] ──► [Solar Pro 2 API]
        │
        ▼
[로컬 JSON 세션 파일]
```

## 일자별 마일스톤

| 일자 | 산출물 |
|---|---|
| 4/24 (D-7) | Backend 골격 + `/improve_question` 라우트 + Solar 호출 1회 성공 |
| 4/25 (D-6) | 산파법 3턴 누적 → 개선된 질문 생성 로직, JSON 응답 형식 확정 |
| 4/28 (D-3) | Frontend 4화면(입력→3후속질문→결과) 구현 + 백엔드 연결 |
| 4/29 (D-2) | 모바일 폭 390px 레이아웃 점검, 에러 분기 2개 처리 |
| 4/30 (D-1) | 골든 케이스 1건 끝까지 흐름 점검, 데모 시연 리허설 |
| 5/1 (D-Day) | 발표 |

## 개발 순서 (Critical Path)

- [ ] 1. `.env` + Solar API 키 발급 확인
- [ ] 2. FastAPI 골격 + `/health` 200 OK
- [ ] 3. `POST /improve_question` 입력 스키마 정의 (`Pydantic`)
- [ ] 4. Solar 클라이언트 1턴 호출 함수 작성, 콘솔 응답 확인
- [ ] 5. 산파법 3턴 누적 → 단일 프롬프트 조립 → 응답 파싱
- [ ] 6. React 입력 화면 + 후속 질문 화면 (단순 단계 state)
- [ ] 7. 결과 화면 + 복사 버튼 + 토스트
- [ ] 8. 에러 분기 2개 (API 실패 / 빈 입력)
- [ ] 9. 모바일 폭 390px CSS 점검
- [ ] 10. 골든 케이스 시연 리허설

## 위험 요소 + 대응

| 위험 | 대응 |
|---|---|
| Solar API 응답 지연(>5초) | 응답 도착 전 "생각 중..." 로딩 표시. 10초 초과 시 자동 재시도 1회. |
| 후속 질문 누적 길이가 토큰 한도 초과 | 학생 답변 1턴당 200자 제한 (UI 차원). |
| 시연 당일 인터넷 끊김 | Solar 응답을 미리 캐시한 폴백 데모 모드 1개 준비. |

## 사용한 가정

`[가정: 팀 3명 중 B(Frontend) 1명, C(Tech/AI) 1명이 평일 주간 가용. A(PM)는 기획/QA에 시간 사용]`
`[가정: Solar Pro 2 단가가 시연 1주 합계 5,000원 미만]`
`[확인 필요: 학교 와이파이에서 api.upstage.ai 도메인이 차단되지 않는지 시연 전 점검]`

---

## 제안(Suggestion)

> 입력 의도를 바꾸지 않은 별도 제안.
- **시연 직전 30분에 1회 통합 점검 스크립트** — `tests/eval.py --case case_01_chatbot` 으로 흐름 1회 자동 실행, 끝까지 도는지 확인. 발표 전 안전망.
