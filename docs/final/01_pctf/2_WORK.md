# PCTF(커스텀 병종 트리, 빌드 9단계) 최종 검수 작업 문서

Dec 04, 2026 · @claude

PCTF 생성기(`tools/pctf/`)와 관련 문서, 설치본 `build\ps3`의 생성 결과를 읽기 전용으로 대조했다(기준: Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 2026-12-04). 지적은 문서 정합성 15건, 코드 결함 7건, 시험 공백·게임 미확인 33건, 정리 후보 9건이다. 시험·빌드·게임은 실행하지 않았다.

## 1. 검수 범위와 읽은 파일

| 구분 | 파일 | 읽은 정도 |
| --- | --- | --- |
| 인계 | `HANDOFF.md` 23·63~66·120·122·132~157·209~223·257~311·420~437·537줄 | 해당 줄 전부 |
| 화면 문서 | `docs/ui/00`·`01`·`02`·`08` | 전부 |
| 화면 문서 | `docs/ui/03`·`04`·`05`·`06`·`07`·`09` | 07은 14~60줄, 나머지는 낡은 수치·미확인 줄만 Grep |
| 계획·기록 | `docs/pctf-unsupported-features-plan.md`(슬롯·미확인 줄), `docs/review/FIREARM_2026-12-02.md`(전부), `docs/review/README.md`(전부), `docs/review/antigravity/review_pctf.md`(제목 구조만) | 표기대로 |
| 보고서 | `reports/`의 PCTF 문서 6개 | MVP 1~62·90~130줄, Phase 1 56~87줄, 12트리 196~233줄, 불사조 트리 104~123줄, 나머지는 개수·미확인 줄만 Grep |
| 생성기 | `tools/pctf/pctf_const.py`·`core_patch.py`·`pctf_scripts.py`·`pctf_ui.py`·`pctf_screens.py` | 전부 |
| 도구 | `tools/pctf/tree_cfg.py`(225~300줄과 Grep), `trees/README.md`(전부), `proto_patch.py`·`upgrade_probe.py`·`phase0_audit.py`(머리말과 호출처) | 표기대로 |
| 시험 | `tools/pctf/test_core.py`(함수 목록, 467~565·943~1012·2161~2204·2293~2435줄), `test_tree_cfg.py`(구조), `tools/wbmerge/runall.sh`·`chain.py`의 PCTF 줄 | 무엇을 시험하는지만 |
| 생성 결과 | `build\ps3\09_pctf`·`build\ps3\module`의 `troops`·`scripts`·`menus`·`presentations`·`quick_strings`·`simple_triggers` | PCTF 레코드 집계, 훅 스크립트 6개 디코드, 메뉴 4개 문구 디코드 |

실측한 값(`build\ps3\09_pctf`): 병종 2,990개(PCTF 1,781개, 번호 1209~2989), 스크립트 874개(PCTF 73개 = `pctf_` 72개 + `wse_savegame_loaded`), 메뉴 388개(PCTF 4개), Presentation 74개(PCTF 13개), 빠른 문자열 3,900개(`qstr_pctf_` 549개). `build\ps3\module`에서도 PCTF 레코드 수와 번호는 같다. `build\ps3\09_pctf\presentations.txt`는 `build\fa4\09_pctf\presentations.txt`와 바이트가 같다(2026-12-02 게임 확인본 이후 PCTF 화면 변경 없음).

## 2. 검수 항목과 결과

| 항목 | 결과 | 비고 |
| --- | --- | --- |
| (1) 슬롯 구역 겹침 | 지적 없음 | `check_slot_ranges()`(`pctf_const.py:611-633`)의 구역을 손으로 정렬해 대조, 겹침 없음. 인접 경계 3곳(4419/4420, 14299/14300, 14363/14364)도 맞음 |
| (1) 문서의 슬롯 수치 | 1건 | 15810~16079, `CLS_BASE` 16080, `PSF_BASE` 14600은 일치. `16350~ 빈 슬롯`만 틀림(PCTF-D03) |
| (2) 화기 숙련 7종·복제 반영 | 코드 지적 없음, 문서 1건 | 편집(`s_open`·`s_apply`), 복제(`pctf_clone`), 트리 복제, 프리셋(`PSF_BASE`), 공용 파일(`f<Pool>`), `pctf_leaf_sync`(숙련 0~6), 미리보기 모두 반영. `pctf_restore_troop`은 능력치를 다루지 않는데, 능력치는 엔진이 세이브에 저장하고 다른 세이브는 공용 파일 불러오기가 처리하므로 빠진 것이 아님. 명세 문서만 누락(PCTF-D12) |
| (3) 쌍둥이·연결 병종 변환 경로 | 미확인 2건 | 본대만 변환하는 것은 문서의 알려진 한계. 장면 안에서 연 부대 창(PCTF-T29), PCTF 끔 상태의 훅(PCTF-T31)은 게임 확인 필요 |
| (3) 엔진 콜백 훅 재진입 | 지적 없음 | `LEAF_BUSY` 가드(`core_patch.py:198-203, 219-220`), 창 열림 콜백이 `LEAF_BUSY`를 0으로 되돌림(`core_patch.py:272`), 끝 `set_trigger_result -1`. 설치본의 `game_get_troop_wage` 지역 변수는 원본 0~7, PCTF 30~32·40~42로 겹치지 않음 |
| (3) 병과 기록(`cls_record`) | 3건 | 프리셋 불러오기·전체 초기화·새 게임에서 틀린 병과를 '직접 고른 병과'로 굳힐 수 있음(PCTF-C01~C03) |
| (4) 화면 13개 규칙 | 화면은 지적 없음, 메뉴 1건 | 13개 모두 `create_button_overlay` 0건, `qstr_pctf_` 549개에 금지 문자 0건, Esc 트리거(-61) 있음, 겹침 번호 슬롯을 열 때 -1로 초기화. 메뉴 문구에 `·` 1건(PCTF-C04) |
| (4) `docs/ui/08` 명세 미달 5건 | 5건 모두 지금도 유효 | 아래 참고. 뒤 작업으로 해소된 것 없음(공방 붙여넣기는 장비만이 아니라 병종 전체 복사) |
| (5) 안 쓰는 메뉴·옛 probe | 정리 후보 2건, 문서 1건 | 도달 못 하는 메뉴는 2개(문서는 3개, PCTF-D15). `phase0_audit.py`는 시험 20개와 생성기·도구 3개가 불러 쓰는 공용 모듈이라 정리 대상 아님 |
| (6) 개수 대조(61·13·2,449) | 1건 | 13개는 일치, 61개·2,449개는 낡음(PCTF-D01) |
| A 문서 정합성 | 15건 | 3-1 |
| B 코드 결함 | 7건 | 3-2 |
| C 시험 공백·미확인 | 33건 | 3-3 |
| D 정리 후보 | 9건 | 3-4 |

`docs/ui/08-implementation-tracking.md:59-63` 명세 미달 5건의 지금 상태:

| # | 문서 내용 | 지금 코드 | 판정 |
| --- | --- | --- | --- |
| 1 | 장비 복사·장비 프리셋·무작위·장비 검사 없음 | 장비만 복사하는 기능 없음. 공방 붙여넣기(`pctf_clone`)는 이름·유형·장비·능력치·비용·레벨·병과 전체 복사. 장비 정책 검사는 게임 밖 `tree_cfg.py`에만 있음 | 유효 |
| 2 | S10 New Tree·Delete를 트리 수 +1·트리 비우기로 대체 | 그대로 | 유효 |
| 3 | S11 Tier 쪽 보기·편집기 안 미리보기 없음 | 편집기에 보기 필터 4종과 검색만 있음 | 유효 |
| 4 | S12~S15는 편집기 안 모드 | 그대로 | 유효 |
| 5 | 공방의 PoP 원본 병종 탭 없음 | 탭은 전체·트리 소속·미소속 | 유효 |

## 3. 발견 사항

### 3-1. 문서 정합성

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| PCTF-D01 | 중 | `HANDOFF.md:137` | 9단계 출력을 `병종 2,449개 … PCTF 스크립트 61개`로 적음. 실제는 병종 2,990개, PCTF 스크립트 73개 | `build\ps3\09_pctf\troops.txt` 2,990개(2,449 + `trp_pctf_x_name` 1 + 쌍둥이 540), `scripts.txt`의 PCTF 73개(`pctf_const.py`의 `SCRIPTS`). 메뉴 4개·Presentation 13개·v5는 일치 | 숫자를 2,990·73으로 고치고 기준 빌드(`build\ps3`)를 적는다 | 확정 |
| PCTF-D02 | 중 | `HANDOFF.md:214`, `HANDOFF.md:140` | `크기(overlay_set_size)를 바꾸지 않는다`, `버튼·상자 크기는 바꾸지 않음, check_sizes 시험`. 2026-12-01부터 게임 버튼 크기를 화면 단위로 정한다 | `tools/pctf/pctf_ui.py:61-63`(`Kit.size`), `tools/pctf/test_core.py:532-552`(게임 버튼 50~300 x 30~48 허용, 숫자 상자만 금지), `docs/ui/00-ui-principles.md:34` | 주의 절을 지금 규칙(종류별 크기 단위)으로 고친다. 다음 작업자가 옛 규칙을 따를 수 있다 | 확정 |
| PCTF-D03 | 중 | `HANDOFF.md:311`, `docs/pctf-unsupported-features-plan.md:29` | 새 데이터를 둘 `빈 슬롯(16350~)`. 16350은 2026-12-01에 `E_FROM`(편집기를 연 곳)으로 쓰기 시작했다 | `tools/pctf/pctf_const.py:69`(`E_FROM = UXP_BASE + 2 * POOL` = 16350), `:629`(`e_from` 구역), 커밋 `8d3a17b`(2026-12-01). 계획 문서 마지막 커밋은 2026-11-27 | `16351~`로 고친다(빌드 때 `check_slot_ranges()`가 겹침을 잡기는 한다) | 확정 |
| PCTF-D04 | 중 | `HANDOFF.md:141`, `HANDOFF.md:122` | `게임 내 확인 전: 숫자 상자 배치, 엔진이 숙련도 999를 그대로 저장하는지`와 남은 일의 `숫자 상자 배치·999 상한 게임 내 확인`. 둘 다 뒤에 확인됐다 | `docs/review/FIREARM_2026-12-02.md:38`(999 입력 → 적용 → 미리보기 999, `p23`), `docs/review/README.md:78`(rv10에서 능력치 화면 확인) | 두 줄에서 미확인 표시를 지우고 확인 출처를 적는다 | 확정 |
| PCTF-D05 | 중 | `docs/ui/02-screen-inventory.md:50` 등 문서 전체, `docs/ui/00-ui-principles.md:12` | 화면 목록이 2026-11-24 상태다(저장 데이터 v3, 대부분 화면 `없음`, 시험 메뉴 포함). 00은 `화면 25개`라고 가리킨다 | 지금은 v5(`pctf_const.py`의 `VERSION`), Presentation 13개, 시험 메뉴 제거(`docs/ui/08-implementation-tracking.md:23`) | 02를 지금 13개 화면 기준으로 고치거나 머리말에 '2026-11-24 분석 시점, 현재 상태는 08'을 적는다 | 확정 |
| PCTF-D06 | 하 | `HANDOFF.md:137` | `설치본` 행이 `2026-11-28 마지막 설치 build\family_full`로 시작한다. 현재 설치본은 `build\ps3\module` | 검수 공통 배경(오늘 바이트 일치 확인), `HANDOFF.md` 1절 | 행 첫머리에 '현재 설치본은 1절'을 적거나 옛 설치 이력을 줄인다 | 확정 |
| PCTF-D07 | 하 | `HANDOFF.md:140`, `HANDOFF.md:141` | 공방 숫자 상자 `x 690`·안내 `x 780`, 능력치 `x 400, - 610, + 790`. 2026-12-01 재배치로 바뀜 | `tools/pctf/pctf_screens.py:44`(488·628·718), `:1359-1363`(- 520, 상자 570, + 724) | 좌표를 지우고 '좌표는 `pctf_screens.py` 기준'(`docs/ui/08:77`)으로 맞춘다 | 확정 |
| PCTF-D08 | 하 | `HANDOFF.md:282` | `게임 안 도움말(S70)에는 공용 파일 설명이 없다` | `tools/pctf/pctf_const.py:427`(`h_text`에 '공용 파일과 자동 동기화를 관리합니다', '자동 동기화를 켜면 파일에도 저장됩니다') | 줄을 지우거나 고친다 | 확정 |
| PCTF-D09 | 하 | `docs/ui/08-implementation-tracking.md:31`, `:55` | 9.6단계에 `build\uifiles_full`(현재 설치본)이라 적음(같은 문서 5줄은 '지금 설치본은 HANDOFF 1장'). 단계 표에 쌍둥이(11-26)·병과(11-27)·화기와 복제(12-02)가 없고, 55줄은 '모든 화면을 2026-11-24 게임 내 조작으로 확인'이라 적음 | `HANDOFF.md:143`, `docs/review/FIREARM_2026-12-02.md:12-13`, `docs/review/README.md:76-79` | '(현재 설치본)'을 지우고 9.7 이후 단계를 덧붙인다 | 확정 |
| PCTF-D10 | 하 | `docs/ui/03-layout-spec.md:66`, `docs/ui/05-ui-state-model.md:39`, `reports/…PCTF MVP 정리….md:47` | 숙련 `6개`·`숙련 6` | 2026-12-02부터 7종(`pctf_const.py`의 `STAT_EXTRA`, `docs/review/FIREARM_2026-12-02.md:35`) | 7로 고친다(보고서는 작성일 기준이라 주석만 달아도 됨) | 확정 |
| PCTF-D11 | 하 | `docs/ui/06-engine-limitations.md:27`, `docs/ui/07-ui-test-cases.md:21-32` | `Esc 처리 미확인`, 시험 항목 결과가 전부 `미시험`·`미구현` | 전 화면 Esc 구현·게임 확인(`docs/review/README.md:33, 76`), 화면별 게임 확인(`docs/ui/08-implementation-tracking.md:14-31`) | 결과 칸을 갱신하거나 '2026-11-24 계획 시점' 표기를 단다 | 확정 |
| PCTF-D12 | 하 | `tools/pctf/trees/README.md:52` | 명세의 `stats` 키 목록에 `화기`가 없다 | `tools/pctf/tree_cfg.py:35`(`STAT_OF`가 `STAT_ALL`에서 만들어져 `화기` 사용 가능), `docs/review/FIREARM_2026-12-02.md:24` | 숙련 목록에 `화기`를 넣는다 | 확정 |
| PCTF-D13 | 하 | `reports/…PCTF MVP 정리….md:116`, `:97`, `:99` | `레벨은 직접 지정 연산이 없어 표시만 한다`(같은 문서 46줄은 '레벨 올리기'), 승급 대상 없는 버튼이 `(2000000000d)`로 보인다, 게임 버튼은 `기본 크기만 쓴다` | `tools/pctf/pctf_scripts.py:1461-1470`(`pctf_lv_apply`), `tools/pctf/core_patch.py:253`(`NO_UPGRADE_XP`로 버튼 숨김), `pctf_ui.py:61-63` | 보고서에 뒤 변경을 한 줄씩 덧붙이거나 그대로 두고 HANDOFF를 기준으로 삼는다 | 확정 |
| PCTF-D14 | 하 | `HANDOFF.md:63` | `tools/pctf/phase0_audit.py`를 `커스텀 병종 Phase 0 감사`로만 설명. 실제로는 OSO·OMCS·보석 주머니 시험과 생성기가 불러 쓰는 공용 모듈 | `tools/wbmerge/test_oso.py:30`, `test_omcs_core.py:24`, `oso_scripts.py:951`, `qualis_stack.py:245` 등 23개 파일(시험 20, 생성기·도구 3) | 설명에 '시험·생성기 공용 읽기 모듈'을 적는다(정리 대상으로 오인 방지) | 확정 |
| PCTF-D15 | 하 | `docs/review/README.md:43` | `PCTF 안 쓰는 메뉴 3개`. 도달할 수 없는 메뉴는 2개다 | `build\ps3\module\menus.txt`에서 `menu_pctf_equip`·`menu_pctf_enchant`는 서로만 참조. `menu_pctf_reset_confirm`은 `mno_pctf_repair`가 연다(`tools/pctf/core_patch.py:365`) | 2개로 고치고 메뉴 이름을 적는다 | 확정 |

### 3-2. 코드 결함

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| PCTF-C01 | 중 | `tools/pctf/pctf_scripts.py:1111-1174` | 프리셋 불러오기(`pctf_p_load`)가 유형(`F_TYPE`)을 쓰고도 `pctf_cls_apply`를 부르지 않는다. 불러온 병종의 병과는 그 Pool 자리의 이전 값(또는 엔진 기본 Archers)으로 남고, 내 부대 보기 창을 닫으면 `cls_record`가 그 값을 '직접 고른 병과'로 `CLS_BASE`에 적어 로드 뒤에도 남는다(공용 파일로도 나간다) | `pctf_scripts.py:1136`(유형 쓰기), `:1142`(장비만 적용), `:1582-1590`(`cls_record`: 병과가 기대값과 다르면 기록), 호출 지점 Grep 결과 `pctf_cls_apply`는 `:144`·`:214`·`:246`·`:1326`과 `pctf_screens.py:311`뿐. `HANDOFF.md:143`의 적용 지점 목록에도 프리셋이 없음 | 불러온 노드마다 `CLS_BASE` 칸을 0으로 하고 `pctf_cls_apply`를 부른다. 시험에 병과 단언 추가 | 확정(코드), 게임 결과 미확인 |
| PCTF-C02 | 중 | `tools/pctf/pctf_scripts.py:37-69`, `:1209-1213` | 전체 초기화(`pctf_reset`)가 유형과 `CLS_BASE`를 0으로 만들지만, 병과를 다시 정하는 `pctf_reset_troop`은 이름·장비를 편집한 병종에만 부른다. 유형만 바꿨던 병종은 엔진 병과가 그대로라 다음에 내 부대 보기 창을 닫을 때 옛 병과가 '직접 고른 병과'로 기록된다(그 전에 저장 후 로드하면 정상) | `:40-44`(`F_EDITED + F_EQUIP_SET > 0`일 때만 `pctf_reset_troop`), `:1210`(`UW_BASE`~`CLS_BASE + POOL`을 0으로), `pctf_screens.py:2014`(설정의 전체 초기화는 `pctf_reset` → `pctf_validate`만) | 초기화 끝에 Pool 전체에 `pctf_cls_apply`를 부른다 | 확정(코드), 게임 결과 미확인 |
| PCTF-C03 | 중 | `tools/pctf/pctf_scripts.py:1582-1590`, `tools/pctf/core_patch.py:269-276` | 공용 파일이 없는 새 게임에서는 Pool 270개에 `pctf_cls_apply`가 한 번도 돌지 않는다(초기화는 `pctf_reset`만, 병과 적용은 로드·공용 파일 불러오기 때). 엔진 기본 병과가 Archers이므로 처음 내 부대 보기 창을 닫을 때 270개 모두 `CLS_BASE`에 Archers가 '직접 고른 병과'로 기록되고, 유형을 공방에서 적용하기 전까지 로드 뒤에도 Archers로 남는다 | `pctf_scripts.py:270-344`(`pctf_initialize`에 병과 적용 없음), `:568-571`(로드 때만 `pctf_restore_troop`), `:1316-1328`(공용 파일 불러오기 때 적용), `HANDOFF.md:143`('Pool 병종 플래그에 원거리 보장이 있어 엔진 기본 병과가 궁수') | `pctf_reset` 끝의 병과 적용(PCTF-C02 조치)으로 함께 해결된다 | 추정(엔진 기본 병과는 문서 근거, 게임 미확인) |
| PCTF-C04 | 중 | `tools/pctf/core_patch.py:422` | 데이터 오류 확인 메뉴(`menu_pctf_reset_confirm`) 문구에 금지 기호 `·`가 3개 있다. 같은 문구가 `능력치 편집을 지우고`라고 하지만 초기화는 속성·숙련·스킬을 되돌리지 않는다 | 설치본 `build\ps3\module\menus.txt` 775번째 줄을 디코드해 `·` 확인. `pctf_scripts.py:37-69`·`:196-215`에 능력치 연산 없음. 설정 화면의 확인 문구(`pctf_const.py:416`)는 쉼표를 쓰고 능력치를 말하지 않음. `pctf_const.py:266`은 같은 이유로 `·`를 `/`로 바꿔 씀 | `모든 트리, 병종 이름, 장비 편집을 지우고`처럼 고친다(능력치는 빼거나 실제로 되돌리게 한다) | 확정(문구), 글꼴 표시는 미확인 |
| PCTF-C05 | 하 | `tools/pctf/pctf_const.py:292` | 공방 `이 병종 초기화` 확인창이 `이름, 유형, 장비를 기본값으로`만 말하는데, 실제로는 승급 비용·주급·목표 레벨·승급 경험치·직접 고른 병과도 0으로 만든다 | `tools/pctf/pctf_scripts.py:209-214` | 문구에 `비용, 주급, 레벨 목표, 승급 경험치, 병과`를 넣는다(붙여넣기 문구 `:291`과 맞춤) | 확정 |
| PCTF-C06 | 하 | `tools/pctf/pctf_screens.py:199`, `:204`, `:209` | 숫자 상자 상한이 한 화면 안에서 다르게 쓰인다. 레벨·능력치는 `최대 + 1`을 주는데 승급 비용·주급·승급 경험치는 `UW_MAX_COST`·`UW_MAX_WAGE`·`UXP_MAX`를 그대로 줘, 입력 최대가 99,999·9,999·999,999가 된다. `HANDOFF.md:147`은 '최대 1,000,000' | `pctf_screens.py:217`(`LV_MAX + 1`), `:1360`(`hi + 1`), `pctf_const.py:59, 66`, `test_core.py:2392, 2425`(시험도 `+ 1` 없이 고정) | 세 상자도 `+ 1`로 맞추거나 상수 이름·문서를 '미만'으로 고친다 | 확정(불일치), 게임 입력 한계는 미확인 |
| PCTF-C07 | 하 | `tools/pctf/tree_cfg.py:258-262` | 명세 컴파일이 `upgrade_cost`·`wage`·`level`·`upgrade_xp`의 상한(`lim`)을 표에 넣어 두고 쓰지 않는다. 범위 밖 값(음수, 레벨 64 이상 등)이 검사 없이 공용 파일에 들어간다 | 반복문 본문이 `slots[base] = int(nd[key])`뿐. 같은 파일에서 `UW_MAX_*`·`LV_MAX`·`UXP_MAX`는 이 표에만 나옴(Grep) | `0 <= 값 <= lim`(레벨은 1 이상)을 검사해 `errs`에 넣는다 | 확정 |

### 3-3. 시험 공백·게임 미확인

| ID | 항목 | 출처 문서 | 지금도 유효한가 | 확인 방법 제안 |
| --- | --- | --- | --- | --- |
| PCTF-T01 | 새 게임의 Pool 레벨 1 시작 | `HANDOFF.md:122` | 유효 | 새 게임에서 공방 미리보기로 미사용 Pool 병종 레벨 확인 |
| PCTF-T02 | 공용 파일을 거친 다른 세이브의 레벨 적용 | `HANDOFF.md:122` | 일부 유효. 수동 불러오기 직후 레벨은 확인됨(`reports/…불사조 군단 트리….md:123`), 로드 때 자동 적용 경로는 미확인 | 자동 동기화가 켜진 다른 세이브를 불러와 레벨 확인 |
| PCTF-T03 | 강화(접두사) 장비의 전투 내 수치 | `HANDOFF.md:122` | 유효 | 강화 장비 병종으로 전투, 피해·방어 비교 |
| PCTF-T04 | 동료·영주 부대로 넘긴 Pool 병력의 자동 승급(연결 병종이 실제 병종으로 안 바뀜) | `HANDOFF.md:122` | 유효(알려진 한계, 실제 현상은 본 적 없음) | 수비대에 Pool 병력을 넣고 시간 경과 뒤 병종 확인 |
| PCTF-T05 | 능력치 숫자 상자 배치·999 상한 | `HANDOFF.md:122`, `:141` | 해소(`docs/review/FIREARM_2026-12-02.md:38`, `docs/review/README.md:78`). 문서만 고치면 됨(PCTF-D04) | — |
| PCTF-T06 | 장비 편집의 고유 아이템 407개 목록 표시 | `HANDOFF.md:122`, `:150` | 유효(뒤 문서에서 확인 기록을 찾지 못함) | 장비 편집에서 고유 장비 이름 검색 |
| PCTF-T07 | 실제 전투 뒤 승급 가능 수 누적 | `HANDOFF.md:122`, `docs/ui/06-engine-limitations.md:91-98`, `reports/…PCTF MVP….md:117` | 유효(사용자 지시로 제외했던 항목) | Pool 병종으로 전투 승리 뒤 파티 화면 승급 버튼 |
| PCTF-T08 | 공방 유형 적용 직후 병과 | `HANDOFF.md:143` | 유효(논리 시험만) | 유형 적용 → 파티 화면 병과 확인(저장 안 함) |
| PCTF-T09 | 궁기병 유형 → `Cav. Archers` 매핑 | `HANDOFF.md:143` | 유효 | 궁기병 유형 병종의 파티 화면 병과 |
| PCTF-T10 | 저장 뒤 다시 불러온 '직접 고른 병과' | `HANDOFF.md:143` | 유효 | 시험 세이브 `p23`에서 병과 변경 → 저장 → 로드 |
| PCTF-T11 | 공용 파일의 새 게임 첫 적용 | `HANDOFF.md:271` | 유효 | 새 게임 → PCTF 열기 → 자동 적용 메시지 |
| PCTF-T12 | 대상 자리 1 이상 파일의 로드 때 자동 적용 | `HANDOFF.md:271` | 유효(논리 시험만) | 자리 3을 대상으로 한 세이브를 다시 불러옴 |
| PCTF-T13 | 이름·장비·능력치를 바꾼 병종의 다른 세이브 적용 | `HANDOFF.md:271` | 유효(논리 시험만) | 다른 세이브 로드 뒤 미리보기 |
| PCTF-T14 | 공용 파일이 없을 때 WSE2 경고, 그 시험의 `rgl_log` | `HANDOFF.md:271` | 유효 | 파일을 옮겨 둔 뒤 로드, 로그 확인 |
| PCTF-T15 | 불사조 군단(35병종) 실제 전투·파티 화면 승급·나머지 28병종 화면 | `HANDOFF.md:295`, `reports/…불사조 군단 트리….md:117` | 유효 | 전투 1회, 파티 화면 승급, 병종별 미리보기 |
| PCTF-T16 | 12트리(84병종) 전투·파티 화면 승급·79병종 화면·새 세이브에서의 레벨 | `reports/…불사조 군단 12트리….md:215` | 유효 | 같음 |
| PCTF-T17 | 화기 값의 공용 파일 실제 쓰기·읽기, 프리셋 저장·불러오기 | `HANDOFF.md:433`, `docs/review/FIREARM_2026-12-02.md:39, 82` | 유효(논리 시험만) | 시험용 파일 자리에 저장 → 다른 세이브에서 불러와 화기 값 확인 |
| PCTF-T18 | 총을 든 Pool 병종의 전투 | 같음 | 유효 | 권총·머스킷 병종으로 전투 |
| PCTF-T19 | PCTF를 끈 상태의 장기 진행, PCTF 도입 전 세이브 로드, 메모리·세이브 크기 | `reports/…PCTF Phase 1 Core….md:71-77` | 유효(도입 전 세이브는 논리 시험 `test_core.py:509-511`만) | 필요할 때만 |
| PCTF-T20 | 콤보 화살표 결과 | `docs/ui/01-navigation-map.md:56`, `docs/ui/06-engine-limitations.md:19` | 해소로 보임(공방 유형 선택이 게임 확인됨, `HANDOFF.md:140`). 문서 표기만 낡음 | — |
| PCTF-T21 | 아이콘을 넣은 뒤 못 본 확인 팝업 일부 | `docs/review/README.md:116` | 유효(어느 팝업인지 문서에 없음) | PCTF 확인창(붙여넣기·초기화·프리셋 삭제·파일 삭제)을 한 번씩 연다 |
| PCTF-T22 | 숙련도·스킬의 화면 값 | `reports/…PCTF Phase 0 Audit….md:66` | 해소(S22·S25 게임 확인) | — |
| PCTF-T23 | 일반 병종이 같은 종류 무기를 여러 개 가질 때 착용 표시 | `reports/…PCTF MVP….md:114` | 유효(알려진 점) | 미리보기와 전투 착용 비교 |
| PCTF-T24 | 프리셋 불러오기 뒤 병과(시험 없음) | `tools/pctf/test_core.py:973-988`에 병과 단언 없음 | 유효(PCTF-C01) | 기병 유형이 든 프리셋을 빈 트리에 불러와 파티 화면 병과 확인 |
| PCTF-T25 | 전체 초기화 뒤 병과(시험 없음) | `tools/pctf/test_core.py:504-507, 2434-2435` | 유효(PCTF-C02) | 논리 시험에 단언 추가, 게임은 저장하지 않는 세이브에서 |
| PCTF-T26 | 공용 파일 없는 새 게임의 Pool 병과 | 코드(PCTF-C03) | 유효 | 공용 파일을 옮겨 두고 새 게임 → 모집 → 부대 창 닫고 다시 열기 |
| PCTF-T27 | 메뉴 문구의 금지 문자 자동 검사 없음 | `tools/pctf/test_core.py`에 메뉴 문자열 검사 없음(Grep), `build_tests`는 화면만 봄(`:2161-2203`) | 유효(PCTF-C04가 걸러지지 않은 이유) | `build_tests`에 `menu_pctf_*` 문구 검사 추가 |
| PCTF-T28 | 실제 빌드 시험이 `backup\pctf_proto_2026-11-23\module`(git 제외)에 의존하고 없으면 조용히 건너뜀 | `tools/pctf/test_core.py:2164-2166` | 유효(지금은 폴더가 있어 돈다) | 건너뛸 때 메시지를 내거나 체인 출력 폴더를 인수로 받는다 |
| PCTF-T29 | 임무 장면(마을·성 안) 안에서 내 부대 보기를 열었다 닫은 뒤 지도 프레임 없이 전투·대화로 이어지는 경우의 쌍둥이 병종 | 코드: 되돌림은 지도 단순 트리거와 다음 창 열림에서만(`tools/pctf/core_patch.py:269-276, 438-447`) | 유효(추정) | 마을 장면에서 부대 창을 본 뒤 그 장면에서 전투, 전투 뒤 부대 구성·`rgl_log` 확인 |
| PCTF-T30 | 목표 레벨 53~63의 한 번 적용 | 코드: `pctf_lv_apply`는 20,000회 x (레벨 x 100) 경험치(`tools/pctf/pctf_scripts.py:1461-1470`). 게임 확인 최고 레벨은 52(`reports/…12트리….md:211`) | 유효(추정) | 공방에서 목표 63을 넣고 올리기, 걸린 시간과 도달 레벨 확인 |
| PCTF-T31 | PCTF를 끈 상태·데이터 오류 상태에서 부대 창 훅과 지도 트리거 | 코드: 두 곳 모두 `S_ENABLED`·`S_STATE`를 보지 않고 `pctf_up_names`·`pctf_up_convert`·`pctf_leaf_*`를 부른다(`tools/pctf/core_patch.py:269-276, 443-445`) | 유효(추정) | 설정에서 끈 뒤 부대 창 열기·닫기, 스크립트 오류 여부 |
| PCTF-T32 | `menu_pctf_reset_confirm` 화면 자체와 `·` 표시 | 문서에서 이 메뉴를 본 기록을 찾지 못함(`reports/…Phase 1 Core….md:70`은 오류 수 표시만) | 유효 | 시험 세이브에서 데이터 오류를 만든 뒤 메뉴 확인(저장 안 함) |
| PCTF-T33 | 승급 비용·주급·승급 경험치 숫자 상자에 상한 값 입력 | 코드(PCTF-C06) | 유효 | 100000·10000·1000000을 넣어 저장되는 값 확인 |

### 3-4. 정리 후보

| ID | 대상 | 이유 |
| --- | --- | --- |
| PCTF-X01 | `menu_pctf_equip`·`menu_pctf_enchant`와 전용 스크립트 `pctf_eq_open`·`pctf_eq_fill`·`pctf_eq_collect` | 어디서도 열 수 없다(서로만 참조). 다만 `docs/review/README.md:43`에서 메뉴·스크립트 번호 보존을 위해 '유지'로 결정됐으므로 지우지 말고, 생성기에 '번호 보존용' 주석과 문서의 개수만 맞춘다 |
| PCTF-X02 | `pctf_sample_edit`·`pctf_inject_error` | 게임 안 호출처가 없고 논리 시험만 쓴다(`tools/pctf/test_core.py:477, 484`). 번호 보존 때문에 남겨야 하므로 HANDOFF에 '시험 전용, 번호 보존'을 적는다 |
| PCTF-X03 | `tools/pctf/core_patch.py:176`의 `equip_menu` 문맥 값 | 화면 생성기에서 쓰이지 않는다(옛 S24 흔적). 시험 문맥(`test_core.py:949, 2384`)에도 남아 있다 |
| PCTF-X04 | `tools/pctf/pctf_const.py:557`, `:564`의 중복 키 `xk_f` | 같은 문자열이 두 번 정의됨. 파일 목록 키(`f<자리>`)와 화기 키(`f<Pool>`)가 한 빠른 문자열을 같이 쓴다는 주석을 달고 하나로 줄인다 |
| PCTF-X05 | `tools/pctf/pctf_const.py:18`의 `ITP_UNIQUE` | 주석에 '쓰지 않음'이라 적힌 상수 |
| PCTF-X06 | `tools/pctf/.omc/state/`(파일 5개), `tools/pctf/__pycache__/` | git 제외지만 작업 폴더에 남은 도구 흔적 |
| PCTF-X07 | `tools/pctf/upgrade_probe.py`, `tools/pctf/proto_patch.py`의 실행부 | probe는 2026-11-24 사전 측정용으로 체인·시험이 부르지 않는다(문서 2곳만 언급). `proto_patch.py`는 도우미 함수만 쓰인다(`pctf_const.py:8`, `test_core.py:13`, `tree_cfg.py:24`). 지우기보다 머리말에 '측정 기록용'·'도우미 모듈'을 적는다 |
| PCTF-X08 | `docs/ui/02-screen-inventory.md`, `docs/ui/07-ui-test-cases.md` | 2026-11-24 계획 시점 그대로(PCTF-D05·D11). 갱신하거나 보관 표기 |
| PCTF-X09 | `HANDOFF.md:137` '설치본' 행의 옛 설치본 나열 | 11-25~11-28 설치 이력이 길게 남아 현재 상태를 가린다(PCTF-D01·D06과 함께 정리) |

## 4. 화면 목록

게임 확인 근거: 13개 화면 전체는 `docs/review/README.md:76-79`(rv4~rv7에서 13화면, rv9·rv10에서 아이콘·빈자리 재확인). 그 뒤 바뀐 화면은 `docs/review/FIREARM_2026-12-02.md:38, 52`.

| 화면(presentation·메뉴 이름) | 진입 경로 | 생성기 파일 | 문서상 게임 확인 여부 |
| --- | --- | --- | --- |
| `menu_pctf_main` (진입 메뉴) | 캠프 → 행동 → `병종 공방 (PCTF)` | `tools/pctf/core_patch.py:352-370` | 확인(2026-11-24, `reports/…PCTF MVP….md:36-37`) |
| `menu_pctf_reset_confirm` | 진입 메뉴 → `데이터 오류: 전체 초기화`(오류 상태일 때만) | `tools/pctf/core_patch.py:417-423` | 화면을 본 기록 없음(PCTF-T32) |
| `menu_pctf_equip`, `menu_pctf_enchant` | 없음(도달 불가, 번호 보존) | `tools/pctf/core_patch.py:371-435` | 해당 없음(옛 S24) |
| `prsnt_pctf_main` (S01) | 진입 메뉴 → `PCTF 열기` | `tools/pctf/pctf_screens.py` `build_core_screens` | 확인(rv4~rv7, rv9·rv10) |
| `prsnt_pctf_trees` (S10) | S01 → 트리 관리 | `pctf_screens.py` `build_core_screens` | 확인 |
| `prsnt_pctf_editor` (S11) | S10 → 편집, S50 → 편집기로 | `pctf_screens.py` `build_editor` | 확인(검증 센터 복귀는 2026-12-01) |
| `prsnt_pctf_workshop` (S20) | S01 → 병종 공방, S10 → 공방 | `pctf_screens.py` `build_workshop` | 확인. 붙여넣기 확인창 새 문구는 `fa3`에서 확인 |
| `prsnt_pctf_stats` (S22) | S20 → 능력치 편집 | `pctf_screens.py` `build_stats` | 확인. 화기 줄·999 입력은 `fa1`에서 확인 |
| `prsnt_pctf_equip` (S23) | S20 → 장비 편집 | `pctf_screens.py` `build_equip_editor` | 확인(rv10 포함). 고유 아이템 목록은 미확인(PCTF-T06) |
| `prsnt_pctf_preview` (S25) | S20 → 미리보기 | `pctf_screens.py` `build_preview` | 확인. 숙련 7종 표시는 `fa1`·`fa3`에서 확인 |
| `prsnt_pctf_upgrade` (S33) | S01 → 전용 승급 | `pctf_screens.py` `build_upgrade` | 확인(실제 전투 뒤 누적은 미확인, PCTF-T07) |
| `prsnt_pctf_recruit` (S30~S32) | S01 → 모집 | `pctf_screens.py` `build_recruit` | 확인(모집 확인창 인원 수정 포함) |
| `prsnt_pctf_check` (S50) | S01 → 검증 센터 | `pctf_screens.py` `build_check` | 확인(rv10) |
| `prsnt_pctf_presets` (S40~S42) | S01 → 프리셋 | `pctf_screens.py` `build_presets` | 확인. 화기 값 저장·불러오기는 미확인(PCTF-T17) |
| `prsnt_pctf_settings` (S60) | S01 → 설정 | `pctf_screens.py` `build_settings` | 확인(rv10). 파일 없을 때 경고는 미확인(PCTF-T14) |
| `prsnt_pctf_help` (S70) | S01 → 도움말 | `pctf_screens.py` `build_help` | 확인(문구 수정 2026-12-01) |

## 5. 검수하지 못한 것과 이유

- 게임·시험·빌드를 실행하지 않았다(검수 규칙). 동작 판단은 생성기 코드와 `build\ps3` 생성 결과의 디코드에만 근거한다. 그래서 엔진 쪽 사실(Pool 병종의 기본 병과, 숫자 상자 상한이 배타적인지, `·`가 글꼴에 있는지, 장면 안에서 단순 트리거가 도는지)은 문서 서술이나 코드의 관례로만 추정했고 해당 지적에 '추정'·'게임 미확인'을 달았다.
- `docs/review/antigravity/review_pctf.md`(682줄)는 제목 구조만 봤다. 좌표·크기 제안이 지금 화면에 어떻게 반영됐는지는 대조하지 않았다(문서가 '그대로 적용하지 않은 것도 있다'고 밝힘).
- `docs/ui/03`·`04`·`05`·`06`·`09`와 `docs/pctf-unsupported-features-plan.md`는 낡은 수치·미확인 줄만 Grep으로 봤다. 명세 항목 하나하나와 구현의 대조는 하지 않았다.
- `tools/pctf/trees/build_phoenix.py`·`build_phoenix12.py`·`pctf_tree.json`·`phoenix12.json`은 읽지 않았다. `tree_cfg.py`는 컴파일 구간(225~300줄)과 Grep만, `test_core.py`는 함수 목록과 네 구간만, `test_tree_cfg.py`는 구조만 봤다.
- `phase0_audit.py`·`upgrade_probe.py`·`proto_patch.py`는 머리말과 호출처만 확인했다.
- `build\ps3\08_icons`에는 txt가 없어 9단계 적용 직전 파일과 직접 비교하지 못했다. 훅의 지역 변수 충돌은 설치본 스크립트 디코드로만 확인했다.
- WSE 폴더의 실제 공용 파일(`pctfshared*.json`·`pctfindex.json`)과 세이브는 열지 않았다.
- 범위 밖 참고: `HANDOFF.md:537`의 '현재 3114개'는 설치본 병종 3,242개와 다르다. 10단계 이후 단위의 소관이라 지적 번호를 붙이지 않았다.
