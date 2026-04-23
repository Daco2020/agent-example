# Final Check: Education Effect (교육 효과)

## 역할

5문서 전체가 **학습자에게 실제로 교육적 가치**를 만드는지 본다.
(첫 케이스가 "중학생 질문력 챗봇"이므로 교육 효과를 별도 차원으로 둠.)

## 점검 항목

| # | 점검 |
|---|---|
| 1 | Service Brief의 가치 제안이 학습 결과로 명확히 연결 |
| 2 | User Flow의 첫 5분에서 학습자가 새로운 것을 배움 |
| 3 | QA Plan에 학습 효과 측정 항목 포함 |
| 4 | 어려운 용어가 학습자 수준에 맞게 설명됨 |
| 5 | 학습자의 인지 부담이 한계 안 (한 번에 너무 많은 개념 X) |

## 출력 형식 (JSON)

```json
{
  "passed": true,
  "concerns": [
    {"area": "user_flow", "issue": "..."}
  ]
}
```

`concerns` 1건이라도 있으면 `passed: false`.
