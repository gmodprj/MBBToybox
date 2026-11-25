# PCTF 화면 목록

Nov 24, 2026 · @claude

기준: Warband 1.174, WSE2 x64, PoP Complete, 2026-11-24. 현재 구현은 `tools/pctf/core_patch.py` 기준이다.

상태 표기: `부분`은 기능 일부가 있음, `없음`은 `NOT IMPLEMENTED`를 뜻한다.

| ID | 화면 | 구현 수단 | 현재 상태 | 참고 화면 | 구현 단계 |
| --- | --- | --- | --- | --- | --- |
| S00 | 캠프 진입 | Game Menu | 부분: `mno_action_pctf`, `menu_pctf_main`(시험 메뉴 포함) | `menu_camp_action` | 3 |
| S01 | 메인 | Presentation | 없음 | `prsnt_mod_options` | 3 |
| S10 | 트리 관리 | Presentation | 없음. 8개 트리는 고정 슬롯으로 존재 | `prsnt_mod_options` | 4 |
| S11 | 트리 편집기 | Presentation | 없음 | `prsnt_faction_troop_trees` | 4 |
| S12 | 노드 추가 | Presentation | 없음 | 리스트박스 사용 화면 | 5 |
| S13 | 노드 연결 | Presentation | 없음. 구조 결정 필요 | 없음 | 5 |
| S14 | 노드 속성 | Presentation | 없음 | `prsnt_mod_options` | 5 |
| S15 | 트리 검증 | Presentation | 부분: 전체 데이터 검증 스크립트만 있음 | 없음 | 5 |
| S20 | 병종 공방 | Presentation | 부분: `prsnt_pctf_workshop` | `prsnt_mod_options` | 6 |
| S21 | 프로필 편집 | Presentation | 부분: 이름·유형이 공방에 있음 | `prsnt_name_party` | 6 |
| S22 | 능력치 | Presentation | 없음 | `prsnt_sliders` | 6 |
| S23 | 장비 편집 | Presentation | 구현: `prsnt_pctf_equip` 한 화면(착용 칸 9·후보 5x5·무기 분류·강화 등급·검색·칸 접두사·벗기기·기본 장비·취소·적용), 2026-11-25 게임 내 확인 | `prsnt_upgrade_screen`류 | 6 |
| S24 | 장비 선택 | (S23에 흡수) | 폐지: 2026-11-25 S23 한 화면 편집기로 대체 | — | 6 |
| S25 | 미리보기 | Presentation | 없음 | `prsnt_retirement`(tableau) | 6 |
| S30 | 모집 관리 | Presentation | 없음 | 없음 | 7 |
| S31 | 모집 설정 | Presentation | 없음 | `prsnt_mod_options` | 7 |
| S32 | 모집 확인 | Presentation | 없음 | 없음 | 7 |
| S40 | 프리셋 관리 | Presentation | 없음 | 없음 | 8 |
| S41 | 프리셋 저장 | 대화상자 | 없음 | `prsnt_name_party` | 8 |
| S42 | 프리셋 불러오기 | 대화상자 | 없음 | 없음 | 8 |
| S50 | 검증 센터 | Presentation | 부분: `pctf_validate`, `pctf_report` | 없음 | 5 |
| S60 | 설정 | Presentation | 부분: 사용 켜기·끄기 | `prsnt_mod_options` | 8 |
| S70 | 도움말 | Presentation | 없음 | 없음 | 3부터 화면별 |
| S80 | 확인 대화상자 | 공용 Presentation | 없음 | 없음 | 3 |
| S81 | 메시지 대화상자 | 공용 Presentation | 부분: `display_message` 알림만 있음 | 없음 | 3 |

## 시험 메뉴 처리

`menu_pctf_main`의 시험 항목(시험 병종 편집, 오류 데이터 넣기)은 S01 완성 뒤 일반 메뉴에서 뺀다. 개발 확인이 필요하면 S60의 개발자 항목으로 옮긴다.

## 현재 데이터 자원

| 자원 | 값 |
| --- | --- |
| 트리 슬롯 | 8개 |
| 트리당 고정 노드 | 31개(1-2-4-8-16) |
| 예비 병종 | 22개 |
| 전체 Pool | 270개 |
| 이름 보관 영웅 | 270개 |
| 저장 데이터 버전 | v3 |
