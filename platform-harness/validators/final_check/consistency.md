# Final Check: Consistency (정합성)

## 역할

5문서가 **서로 충돌하지 않는지** 본다.

## 점검 항목

| # | 점검 |
|---|---|
| 1 | Service Brief의 타깃 = MVP Scope의 타깃 |
| 2 | MVP Scope의 In Scope = User Flow의 등장 화면 |
| 3 | MVP Scope의 In Scope = Build Plan의 구현 항목 |
| 4 | Build Plan의 산출물 = QA Plan의 테스트 시나리오 |
| 5 | 5문서 전반의 핵심 용어 일치 (예: "질문력 코칭" vs "질문 코치") |

## 출력 형식 (JSON)

```json
{
  "passed": true,
  "violations": [
    {"docs": ["mvp_scope", "user_flow"], "issue": "..."}
  ]
}
```

`violations` 1건이라도 있으면 `passed: false`.
