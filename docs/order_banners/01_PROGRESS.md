# Warband 기사단 깃발 진행 기록

Dec 17, 2026 · Codex · Warband 1.174 / WSE2 1.1.5.8 / PoP 3.9.5 Complete v19

> 이전 b2 준비 기록이다. 최종 범위와 원본 순서는 [R1 계획](<Warband 기사단 깃발 작업 계획 정리 (순찰대·플레이어·요새).md>), 확인 결과는 [R1 시험](<Warband 기사단 깃발 테스트 정리 (자격·표시·복구).md>)을 따른다.

[계획](00_PLAN.md) · [시험](02_TESTS.md)

## 준비

- 인계 1~4·8절, 작업 절차, 트러블슈팅 v19·재발 방지, 게임 기준, 최종 검수 r06, 기능·OSO·OMCS·UI·빌드 관련 기록과 CLAUDE.md를 확인했다.
- 시작 시 develop에 docs/TROUBLESHOOTING.md 수정이 있었다. 이 파일을 변경하지 않는다. 기존 AGENTS.md는 없다.
- AGENTS.md 복사 및 전문 확인 완료. 원본과 SHA-256이 같다. 사용자에게 현재 Complete 설치 승인을 받았다.
- v19에서 기사단 세력 44~62와 기사·종사 각 19개, 플레이어 가입 슬롯 162, 관계 fac_player_faction, 요새 p_snake_stronghold, 원본 일반·직접 그린 깃발 화면을 대조했다. slot_usage_text 결과 병종 슬롯 985·986은 비어 있다. 기존 omcs_banner는 지도에서 플레이어 깃발을 복사하고 있었다. 전투 문장은 별도다.
