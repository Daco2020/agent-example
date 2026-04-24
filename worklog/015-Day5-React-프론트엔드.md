# 015 — Day 5: React 프론트엔드 (입력 폼 + 결과 화면) (todo 12-1 ~ 12-4)

- **날짜:** 2026-04-23
- **작업자:** A (PM) + Claude
- **결과물:**
  - `platform-harness/frontend/` (Vite + React 18 + TS 셋업)
  - `frontend/src/App.tsx` (단일 페이지: 입력 폼 + 결과 화면)
  - `frontend/src/index.css` (네이티브 details/summary 기반 아코디언 스타일)
  - `frontend/vite.config.ts` (3000 포트 + `/generate`/`/health` 백엔드 프록시)
  - `.gitignore` (`*.tsbuildinfo` 추가)
- **관련 todo:** 12-1, 12-2, 12-3, 12-4

---

## 왜 이 작업을 했나요?

Day 4 끝에서 백엔드는 끝부터 끝까지 동작하지만, **HTTP curl이나 Python 스크립트로만** 호출 가능했어요. 발표 시연에서는 사람(A)이 입력값을 바꿔가며 결과를 보는 흐름이 자연스러워야 합니다. → **단일 페이지 React 앱** 1개로 충분.

요구 사항:
1. 4개 입력 필드 (target / problem / goal / constraints)
2. 결과 화면에 5문서 + Validator 4종 + Final Check 3종 모두 표시
3. **2~3분 걸리는 동기 호출** 동안 진행 표시
4. 발표 노트북 1대에서 실행 (배포 X, scope v1.1 line 295~301)

---

## 어떤 문제가 있었나요?

### 문제 1. Vite scaffolder의 인터랙티브 프롬프트

`npm create vite@latest` 는 프롬프트가 뜨고, 자동화 환경에서 멈춤. → **템플릿 파일을 직접 작성**해 회피.

### 문제 2. 60~150초 걸리는 동기 요청을 어떻게 다룰 것인가

`/generate`는 평균 2분. fetch가 그동안 펜딩 상태. 사용자에게 "멈춘 게 아니다"를 명확히 알려야 이탈 안 함. → **스피너 + "보통 2~3분 소요" 안내 메시지**.

### 문제 3. 5문서 + 7개 검증 결과 = 12개 큰 블록을 어떻게 보여줄까

탭은 모바일에서 좁고, 모달은 깊이가 생김. → **네이티브 `<details>/<summary>`** 아코디언. 라이브러리 0개, 접근성 무료, 코드 짧음.

### 문제 4. 백엔드 CORS 어떻게 해결?

별도 도메인이면 CORS preflight 처리가 번거로움. → **Vite proxy** 로 `/generate`, `/health` 를 `localhost:8000`에 프록시. 프론트는 같은 origin에 요청하는 셈.

---

## 어떻게 해결했나요?

### 1. Vite + React 18 + TypeScript 최소 템플릿

수동 작성한 파일 9개:
```
frontend/
├── package.json          (react, react-dom, vite, plugin-react, ts)
├── vite.config.ts        (port 3000 + proxy)
├── tsconfig.json         (strict + noUnusedLocals/Parameters)
├── index.html
└── src/
    ├── main.tsx
    ├── App.tsx           (메인 UI)
    ├── index.css         (스타일)
    └── vite-env.d.ts
```

`npm install`: 114 packages, 5초.
`npm run build`: 265ms, dist 148KB JS / 48KB gzip.
**TypeScript strict 통과**.

### 2. 진행 상태 UI

```tsx
{loading && (
  <div className="status">
    <span className="spinner" />
    5개 문서 + 자체 점검 + 검증 + 재작업 1회 + Final Check까지 순차 실행 중.
    (보통 2~3분 소요)
  </div>
)}
```

스피너는 CSS `@keyframes spin` 12줄로 구현. 라이브러리 없음.

### 3. `<details>/<summary>` 아코디언

5문서, 4 Validator, 3 Final Check 모두 동일한 `<details>` 패턴:

```tsx
<details>
  <summary>
    {label}
    <span className="badge muted">v{doc.version}</span>
    {doc.retries > 0 && <span className="badge muted">rework {doc.retries}회</span>}
  </summary>
  <div className="doc-body">{doc.content}</div>
  {doc.self_critique && (
    <details>{/* 중첩 — self-critique 별도 펼치기 */}</details>
  )}
</details>
```

장점:
- 키보드 접근성 자동
- ARIA 속성 자동
- 라이브러리 0
- 코드 1/3 분량

### 4. Validator/Final 표시 — PASS/FAIL 배지 + 점수

```tsx
function PassBadge({ passed }: { passed?: boolean }) {
  if (passed === true) return <span className="badge pass">PASS</span>
  if (passed === false) return <span className="badge fail">FAIL</span>
  return <span className="badge muted">—</span>
}
```

각 Validator 카드에 점수도 작은 칩으로:
```
Education Check  [FAIL]  cognitive_load: 3   learning_effect: 4   vocabulary: 4
```

### 5. Vite proxy로 CORS 회피

```ts
server: {
  port: 3000,
  proxy: {
    '/generate': 'http://localhost:8000',
    '/health': 'http://localhost:8000',
  },
}
```

브라우저는 항상 `localhost:3000/generate` 로 요청 → Vite가 백엔드로 전달 → CORS 무관.

### 6. 골든 케이스 입력값을 폼 기본값으로

`SAMPLE_INPUT` 상수에 case_01_chatbot 입력값 박아 둠. 사용자가 페이지 열면 즉시 [생성] 버튼 누를 수 있음 — 시연 친화적.

### 7. 빌드/타입 검증

```bash
$ npm run build
> tsc -b && vite build
✓ 31 modules transformed.
dist/index.html                   0.41 kB
dist/assets/index-*.css           2.37 kB │ gzip: 0.99 kB
dist/assets/index-*.js          147.51 kB │ gzip: 48.07 kB
✓ built in 265ms
```

`tsc -b` 는 strict + noUnusedLocals 모두 통과 — 컴파일 시점에 타입 안전 보장.

---

## 사용 흐름 (시연 시나리오)

```bash
# 백엔드
cd platform-harness && uv run uvicorn api.main:app --reload --port 8000

# 프론트엔드 (다른 터미널)
cd platform-harness/frontend && npm run dev
# → http://localhost:3000
```

1. 페이지 로드 → 입력 폼에 골든 케이스 값이 미리 채워져 있음
2. [5문서 생성] 클릭
3. 스피너 + "보통 2~3분 소요" 안내
4. 응답 도착 → 5문서 아코디언 + 검증/Final 결과 모두 표시
5. 각 문서 펼쳐서 본문 확인, self-critique 별도 펼치기
6. 입력값 수정 후 다시 생성 가능

---

## 결과

todo 12-1 ~ 12-4 완료. **Day 5 종료**.

| 항목 | 결과 |
|---|---|
| Vite + React 18 + TS 셋업 | ✅ 114 packages, 5초 install |
| 4 필드 입력 폼 | ✅ |
| 5문서 + Validator + Final 표시 | ✅ 모두 아코디언 |
| 진행 상태 표시 (60~150초 동기 호출) | ✅ 스피너 + 안내 |
| TypeScript strict 빌드 | ✅ 0 error, 265ms |
| Vite proxy로 CORS 회피 | ✅ |
| 골든 케이스 입력값 기본값 박음 | ✅ 시연 친화 |

---

## 알려진 한계 (Day 6 또는 V2)

- **응답 동안 부분 진행 표시 X** — `state.step`이 갱신돼도 클라이언트는 응답 전엔 모름. SSE/polling은 V2 후보.
- **정렬 / 검색 / 비교 UI 없음** — 단일 세션 시연만 다룸. 과거 결과를 다시 보려면 `state/projects/{id}.json` 직접 읽어야 함.
- **다국어 X** — 한국어 고정.
- **모바일 폭(390px)** 점검은 시연 직전 수동. (자동 스냅샷 X)

---

## 다음 단계

- **Day 6** — 골든 케이스 통과 + 데모 리허설 (todo 13-1 ~ 13-4)
- 또는 9-8(분량 가이드) + Validator rubric 톤 보정 후 Day 6
