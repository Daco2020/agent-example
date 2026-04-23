# Final Check: Feasibility (실행 가능성)

## 역할

5문서 전체가 **주어진 제약 안에서 실제로 실행 가능한지** 본다.

## 점검 항목

| # | 점검 |
|---|---|
| 1 | 마감일까지 Build Plan의 모든 마일스톤 소화 가능 |
| 2 | 팀 인원으로 동시 작업 가능한 범위 |
| 3 | 외부 의존성(API 키·라이선스 등) 발급/확보 일정 반영 |
| 4 | QA Plan의 검증을 데모 직전 시간 안에 수행 가능 |
| 5 | 알려진 위험 요소에 대한 대응 명시 |

## 출력 형식 (JSON)

```json
{
  "passed": true,
  "concerns": [
    {"area": "build_plan", "issue": "..."}
  ]
}
```

`concerns` 1건이라도 있으면 `passed: false`.
