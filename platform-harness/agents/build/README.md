# 🔜 Build Agent — V2 슬롯

> **현재 상태:** 미구현. 폴더만 존재.
> **활성화 시점:** MVP 완료 후 검토.

---

## 이 폴더가 왜 비어 있나요?

이번 MVP의 활성 에이전트는 **PM 하나**입니다.
Build Agent는 V2에서 추가될 가능성을 위해 자리만 잡아둔 상태예요.

지금 만들지 않는 이유는 `agents/learning/README.md`와 동일.

---

## V2에서 맡을 책임 (예상)

**기술 구현·통합** 전문성을 담당.

- 코드 스캐폴드 자동 생성
- API/DB 스키마 초안
- CI / 배포 설정 가이드

## 흡수할 현재 Validator

- `validators/tech_check/` — V2에서 Build Agent의 "리뷰 모드"로 흡수

> 지금 작성 중인 `tech_check`의 PROMPT/rubric이 Build Agent의 씨앗 코드가 됩니다.

---

## 활성화 체크리스트 (V2 진입 시)

- [ ] `system_prompt.md` 작성
- [ ] `skills/` 하위 스킬 정의 (예: scaffold, api_schema, deploy_config)
- [ ] `validators/tech_check/`의 로직을 흡수
- [ ] Orchestrator의 흐름에 추가
