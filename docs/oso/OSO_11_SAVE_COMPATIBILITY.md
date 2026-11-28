# OSO 11 — 세이브 호환

Nov 28, 2026 · @claude

기사단 요새 통합 운영(OSO)이 세이브에 남기는 값과, 기존 세이브(OSO 이전에 만든 세이브)를 불러올 때의 처리다. 설계 근거는 `OSO_01_SYSTEM_ARCHITECTURE.md` 12절.

## 1. 번호를 고정하는 방법

| 대상 | 방법 | 근거 |
| --- | --- | --- |
| 전역 변수 | `tools/wbmerge/oso_layout.json`의 base 2000 뒤에 목록 순서대로. 입력 변수가 2000개보다 적으면 `oso_pad_*`로 채움(2026-11-28 입력 1,907개 → 채움 93개) | 세이브는 전역 변수를 번호로 저장한다. 앞 단계 변수가 늘어도 OSO 변수 번호가 그대로다(보석 주머니 `qualis_layout.json` base 1900과 같은 방식) |
| 병종 | `trp_oso_store_1~3`을 병종 목록 끝에(3,114 → 3,117) | 세이브는 병종을 위치 번호로 저장하고, 목록 끝 추가는 기존 세이브에서 정상(`games/mount-blade-warband.md`) |
| 단순 트리거 | P5 매일 처리(24시간) 1개를 목록 끝에(190 → 191개). 기존 트리거 번호 불변 | 목록 끝에 붙인 지도 트리거는 기존 세이브에서 정상(`games/mount-blade-warband.md`) |
| 빌드 단계 | 16단계(14단계 FIX-4 표식 `pf_var_layout_v2`, 15단계 보석 주머니 뒤) | 표식보다 앞에 변수를 붙이면 표식 번호가 밀려 기존 세이브에서 변수 이전이 다시 돈다 |
| 배치 파일 | 변수를 더할 때는 목록 끝에만(`--update-layout`), 순서가 생성기와 다르면 생성기가 멈춤 | 이미 나간 번호를 바꾸지 않기 위해 |

## 2. 변수 (P1 13개 + P2 12개 + P3 5개 + P4 2개 + P5 5개)

| 번호 | 변수 | 기본값 | 뜻 |
| --- | --- | --- | --- |
| 2000 | `oso_version` | 0 → `oso_init` 뒤 1 | 초기화 버전 |
| 2001 | `oso_off` | 0 | 0 = 켬(A14). 초기화가 건드리지 않음 |
| 2002 | `oso_funds` | 0 | 기사단 자금(P2부터 사용) |
| 2003 | `oso_last_day` | 초기화한 날 | 매일 처리 중복 방지(P5·P6부터 사용) |
| 2004 | `oso_suspended` | 0 | 유지비 부족으로 효과 정지(P6부터) |
| 2005~2011 | `oso_lv_barracks`·`training`·`school`·`storage`·`stable`·`supply`·`admin` | 병영 1, 나머지 0 | 시설 등급 |
| 2012 | `oso_ui_open` | — | 모드 옵션 버튼 오버레이 번호(화면용, 저장 의미 없음) |
| 2013~2015 | `oso_wk_in`·`oso_wk_wd`·`oso_wk_out` | 0 | 이번 주 입금·인출·지출(P2) |
| 2016~2018 | `oso_lw_in`·`oso_lw_wd`·`oso_lw_out` | 0 | 지난주 장부(P6 정산에서 채움) |
| 2019~2021 | `oso_rc_troop`·`oso_rc_dest`·`oso_rc_qty` | 0 | 모집소 선택(기사/하사관, 부대/주둔군, 수량) |
| 2022·2023 | `oso_confirm`·`oso_fin_amt` | 0 | 확인 패널 종류(1 모집, 2 입금, 3 인출)·입출금 금액(-1 = 전액) |
| 2024 | `oso_lv_infirmary` | 0 | 의무실 등급(A33, 효과는 P5) |
| 2025~2029 | `oso_pm_tab`·`oso_pm_party`·`oso_pm_row`·`oso_pm_qty`·`oso_pm_mode` | 0 | 승급소 선택(탭, 부대·주둔군, 줄, 수량, 지불 방식) (P3) |
| 2030·2031 | `oso_gs_filter`·`oso_gs_page` | 0 | 주둔군 화면 레벨 필터·쪽 (P4) |
| 2032~2035 | `oso_build_fac`·`oso_build_lv`·`oso_build_paid`·`oso_build_done` | 0 | 공사 중 시설·목표 등급·낸 비용·완공 시각(시간) (P5) |
| 2036 | `oso_fc_sel` | 0 | 시설 화면 선택(1~8) (P5) |

## 3. 병종 슬롯

| 병종 | 슬롯 | 쓰임 |
| --- | --- | --- |
| `trp_oso_store_1` | 0~99 | 화면 오버레이 번호(`OSO_10_UI_UX.md` 3절) |
| `trp_oso_store_1` | 100 | 운영 기록 누계(P2) |
| `trp_oso_store_1` | 101~250 | 운영 기록 30건 x 5칸(일자, 종류 1 모집·2 입금·3 인출, 대상 병종, 인원, 금액). 누계 mod 30 자리에 덮어씀(P2) |
| `trp_oso_store_1` | 260 | 원본 계열 단계 수(P3, 승급소를 열 때마다 `oso_lines`가 다시 씀) |
| `trp_oso_store_1` | 261~276 | 단계 (아래 병종, 위 병종) 쌍 최대 8개 |
| `trp_oso_store_1` | 280 | 주둔군 화면 `교환 화면` 요청 표시(요새 메뉴 머리가 보고 0으로) (P4) |
| `trp_oso_store_1` | 310~340 | 승급소 화면 오버레이 번호(`OSO_10` 3절) |
| `trp_oso_store_1` | 350~375 | 주둔군 화면 오버레이 번호 (P4) |
| `trp_oso_store_1` | 380~399 | 시설 화면 오버레이 번호 (P5) |
| `trp_oso_store_1~3` 인벤토리 | — | 창고 쪽(P5 창고 1~3등급) |

슬롯은 병종마다 0번부터 통째로 저장되어 높은 번호를 하나 쓰면 그만큼 커진다(약 8KB/병종 사례). 큰 번호를 쓰지 않는다.

## 4. 초기화 `oso_init`

- `game_start`·`wse_savegame_loaded` 끝(보석 주머니 `qgp_init` 뒤)에서 부른다.
- `oso_version`이 1보다 작으면 기본값을 넣고 1로 둔다. 이미 1이면 아무것도 하지 않는다(로드할 때마다 값이 지워지지 않음).
- `oso_off`는 건드리지 않는다. 기존 세이브의 새 변수는 0으로 시작해 켜진 상태다.
- 기존 요새·주둔군·퀘스트 값은 읽기만 한다. 추대 전 세이브, OSO 이전 세이브 모두 같은 초기화를 거친다.
- 다음 단계에서 기본값이 필요한 변수를 더하면 `oso_version` 2 분기를 더한다(1 분기는 그대로 둠).

## 5. 확인 상태

| 항목 | 상태 |
| --- | --- |
| 기존 병종·변수 번호 불변, 새 변수 번호 = base | 단위 시험 `test_oso.py` 항등 |
| 초기화 한 번만, `oso_off` 보존 | 단위 시험 해석기 |
| OSO 이전 세이브 로드 | `OSO_13_IMPLEMENTATION_LOG.md` P1~P5 게임 내 시험(변수를 더한 뒤에도 같은 세이브 정상) |

## 출처

- `tools/wbmerge/oso_patch.py`, `tools/wbmerge/oso_layout.json`, `tools/wbmerge/test_oso.py`
- `games/mount-blade-warband.md`(세이브가 변수·병종을 번호로 저장), `docs/qualis-stack-design.md` 8절(빌드 단계 위치)
