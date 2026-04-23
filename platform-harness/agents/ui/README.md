# 🔜 UI Agent — V2 슬롯

> **현재 상태:** 미구현. 폴더만 존재.
> **활성화 시점:** MVP 완료 후 검토.

---

## 이 폴더가 왜 비어 있나요?

이번 MVP의 활성 에이전트는 **PM 하나**입니다.
UI Agent는 V2에서 추가될 가능성을 위해 자리만 잡아둔 상태예요.

지금 만들지 않는 이유는 `agents/learning/README.md`와 동일.

---

## V2에서 맡을 책임 (예상)

**사용자 경험·시각 디자인 전문성**을 담당.

- 화면별 정보 위계 / 컴포넌트 추천
- 톤·보이스(보이스 가이드) 정리
- 접근성·반응형 검토

## 흡수할 현재 Validator

- `validators/ux_check/` — V2에서 UI Agent의 "리뷰 모드"로 흡수

> 지금 작성 중인 `ux_check`의 PROMPT/rubric이 UI Agent의 씨앗 코드가 됩니다.

---

## 활성화 체크리스트 (V2 진입 시)

- [ ] `system_prompt.md` 작성
- [ ] `skills/` 하위 스킬 정의 (예: screen_layout, voice_guide)
- [ ] `validators/ux_check/`의 로직을 흡수
- [ ] Orchestrator의 흐름에 추가
