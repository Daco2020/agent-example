# 🔜 Learning Agent — V2 슬롯

> **현재 상태:** 미구현. 폴더만 존재.
> **활성화 시점:** MVP 완료 후 검토.

---

## 이 폴더가 왜 비어 있나요?

이번 MVP의 활성 에이전트는 **PM 하나**입니다. (`scope_v1.1.md` 참조)
Learning Agent는 V2에서 추가될 가능성을 위해 **자리만** 잡아둔 상태예요.

지금 코드/프롬프트를 만들지 않는 이유:
1. 스코프가 부풀어 오르는 가장 흔한 패턴이 "필요할지도 모르는 에이전트 미리 만들기"
2. PM이 잘 동작하는지 먼저 검증한 뒤 결정
3. 폴더 구조만 잡아 두면 V2 진입 비용이 거의 0

---

## V2에서 맡을 책임 (예상)

**교육 도메인 전문성**을 담당.

- 학습자 관점에서 콘텐츠/UX 검토
- 질문 진단 / 학습 효과 측정 기준 제공
- 교사·학부모용 가이드 생성

## 흡수할 현재 Validator

- `validators/education_check/` — V2에서 Learning Agent의 "리뷰 모드"로 흡수

> 즉, 지금 작성 중인 `education_check`의 PROMPT/rubric이 **Learning Agent의 씨앗 코드**가 됩니다.
> 버려지는 코드가 아닙니다.

---

## 활성화 체크리스트 (V2 진입 시)

- [ ] `system_prompt.md` 작성
- [ ] `skills/` 하위 스킬 정의
- [ ] `validators/education_check/`의 로직을 흡수
- [ ] Orchestrator의 흐름에 추가
