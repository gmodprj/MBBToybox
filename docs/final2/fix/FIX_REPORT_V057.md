# 수정 보고서 V057: 하위 메뉴에서 연 화면의 복귀와 합친 뒤 남은 문서 값

Dec 12, 2026 · @claude

`unit/CMP_MISC.md`의 `V057`을 고치고, `FIX_REPORT_DOCS3.md` 3절의 통합 대기 값과 세션 글이 적은 문서 다섯 건을 정리했다. `NEEDS_CONTEXT`는 없다.

| 항목 | 값 |
| --- | --- |
| 모델·추론 단계 | Claude Opus 5.5(`claude-opus-5-5`), high(앱의 세션 정보로 확인) |
| 브랜치 | `claude/final2-v057-d67d8f`(앱이 만든 작업 폴더) |
| 작업 폴더 | `E:\Toybox's\MBB Toybox\.claude\worktrees\final2-v057-d67d8f` |
| 시작 커밋 | `3606f60` |
| 수정 커밋 | V057 `c6e3e93`, 문서 값 `1a2a524` |
| 끝 커밋 | 이 보고서를 더한 커밋(문서 값 커밋 바로 다음) |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈. 일곱 단위를 합친 코드와 `build\final2\m1b`, 2026-12-12 |

## 1. 요약

- 고침: `V057`, `BLD-D01`·`D04`·`D05`·`D07`·`D08`·`D13`의 남은 값, 12단계 여는 길(주석), 체인 출력 폴더 목록, 도시 병영의 여는 곳.
- 이미 참: `BLD-D02`(확인만), `tools/wbmerge/README.md`의 부대 틀 78, `docs/dpl/`의 기부 여는 곳.
- `NEEDS_CONTEXT` 0.

## 2. 항목별 결과

### 2-1. V057

| 나오는 곳 | 전 | 뒤 |
| --- | --- | --- |
| 병종 공방 메인의 복귀 버튼과 Esc | 행동 메뉴, 이름 `야영 메뉴로` | `병종 공방 (PCTF)` 메뉴, 이름 `뒤로` |
| `병종 공방 (PCTF)` 메뉴의 `돌아가기` | 행동 메뉴 | `모드 기능` 메뉴 |
| 민간 복장 안내의 계속 | 행동 메뉴 | `이름, 깃발, 복장` 메뉴 |
| 봉신 칭호 메뉴의 돌아가기 | 행동 메뉴 | `이름, 깃발, 복장` 메뉴 |

- (가) 9단계: `core_patch.py`, `pctf_screens.py`, `pctf_const.py`. 저장·자동 내보내기 연산은 그대로다.
- (나) 21단계: `camp_menu.py`의 표 `FOLLOW`. 메뉴가 없으면 건너뛰고, 있는데 바꿀 이동이 없으면 `PortError`.
- 시험: `test_camp_menu.py`(2절·3절), `test_core.py`(문구 둘, 변수 이름 `CAMP` → `BACK_MENU`).
- 문서: `docs/TROUBLESHOOTING.md`(동기화가 쓰는 때), `HANDOFF.md`와 `tools/wbmerge/README.md`의 21단계 설명.

통과 조건은 고치기 전에 거짓인 것을 보았다. `m1b\base20`에서 행동 메뉴로 가는 이동이 선택지 4곳(21단계 뒤 6곳)과 화면 2곳이었고, 문구 단정 둘은 `test_core.py --layout`에서 실패했다. 새 체인에서는 모두 참이다.

24단계 뒤 끝 모듈(`w\V057\c1\module`)에서 확인한 이동:

| 가는 메뉴 | 오는 선택지 | 화면 |
| --- | --- | --- |
| 행동 메뉴(61) | `mno_camp_action`, `mno_camp_names_back`, `mno_camp_mods_back` | 0 |
| `menu_camp_names`(399) | `mno_camp_names_open`, `mno_info_continue`, `mno_go_back`(봉신 칭호) | 0 |
| `menu_camp_mods`(400) | `mno_camp_mods_open`, `mno_pctf_back`, `mno_camp_view_back` | 0 |
| `menu_pctf_main`(384) | 모드 기능 메뉴의 `mno_action_pctf`, 장비 적용·취소, 초기화 확인·취소 | `prsnt_pctf_main` 2(버튼과 Esc) |

24단계는 병종 공방 줄을 옮기지 않고 모드 기능 메뉴에 남겨 두므로, 세 메뉴의 복귀는 모두 그 줄이 있는 메뉴다.

### 2-2. 문서 값

| ID | 상태 | 고친 파일 | 확인 |
| --- | --- | --- | --- |
| `BLD-D01`·`D04` | 고침 | `README.md`(단계 범위 셋, 24행, 세지 않는 것) | 옛 값 3줄 → 0, `1~24` 0 → 1 |
| `BLD-D05` | 고침 | `tools/wbmerge/README.md` | `9~24단계` 0 → 2 |
| `BLD-D07` | 고침 | `chain.py`(머리말), `tools/wbmerge/README.md`, `HANDOFF.md` | 네 곳 모두 8·8b~24단계. 시간은 `약 2분`(검수 세션이 잰 95초를 30초 단위로 올림) |
| `BLD-D08` | 고침 | `HANDOFF.md`(규모, 병종 수) | `m1b\module`과 이 세션의 새 체인에서 같은 수: 병종 3,385, 아이템 2,835, 전역 변수 3,215, 빠른 문자열 7,546, 스크립트 1,423, 화면 145, 메뉴 404 |
| `BLD-D13` | 고침 | `tools/wbmerge/README.md` | 스위치 소절에 `24단계` 있음 |
| `BLD-D02` | 이미 참 | 없음 | 통과 조건 넷 모두 참(0, 1, 1, 1) |
| 부대 틀 78 | 이미 참 | 없음 | `tools/wbmerge/README.md`의 NFR 줄은 앞 단위가 이미 78로 고쳤다. `PT_KIND` 6 x 13세력, `m1b\module`의 `pt_nfr` 78 |
| 12단계 여는 길 | 고침 | `tools/build_complete.ps1`(주석) | `야영 → 행동 → 모드 기능 → 전체 아이템 상점` |
| 체인 출력 폴더 | 고침 | `HANDOFF.md` 2절 2항 | `base23`, `24_group` |
| 도시 병영의 여는 곳 | 고침 | `docs/nfr/`의 네 파일 한 줄씩 | `NFR_01_DESIGN.md`는 현재형 표라 고치고 날짜를 적었다. `README.md`의 Q9, `NFR_02_PROGRESS.md`의 Task 7, `NFR_03_COMPLETE.md`의 게임 확인 줄은 끝에 덧붙였다 |
| 도시 기부의 여는 곳 | 이미 참 | 없음 | `docs/dpl/README.md`는 DPL 단위가 이미 고쳤다 |

검수 세션이 나중에 더한 것: `tools/pctf/test_tree_cfg.py`가 모듈 폴더 인자를 절대 경로로 바꿔 쓴다(`PCTF2-C17` 검사가 작업 폴더를 옮겨서 상대 경로 입력이 실패하던 것). 본 폴더 루트에서 `build/final2/m1b/module`로 실패 1 → `모두 통과`, 절대 경로도 `모두 통과`.

지시와 다르게 한 것.

- `BLD-D07`의 통과 조건 가운데 `grep -c "약 2분" tools/wbmerge/README.md`가 0이라는 것은 맞지 않는다. 잰 시간이 약 2분이라 그 글이 옳다.
- `BLD-D08`: 지금 게임에 깔린 것은 `build\er2`이므로 두 줄에 '2차 검수 수정 빌드'의 수라고 적었다.
- `docs/nfr/NFR_PLAN.md:159`는 23단계가 줄을 넣는 자리를 적은 계획이고 그 자리는 지금도 같아서 두었다.

## 3. 번호와 레코드

새 레코드·전역 변수·슬롯 없음. `m1b\module`과 새 체인의 `module`을 견주면 txt 셋만 다르다.

| 파일 | 다른 줄 | 내용 |
| --- | --- | --- |
| `menus.txt` | 3(768·772·796) | 세 메뉴의 이동 대상 하나씩 |
| `presentations.txt` | 2(213·214) | `prsnt_pctf_main`의 버튼·Esc 이동 대상 |
| `quick_strings.txt` | 1(3605) | `qstr_pctf_s01_camp`의 글 |

`build\er2\module`과 견준 이름 목록: 메뉴(402 → 404)·병종·아이템·세력·부대 틀은 앞머리가 그대로다. 전역 변수는 수가 같고 2270번의 이름만 다르다(`omcs_pad_0` → `oso_cheat`, 앞 단위 OSO2가 채움 칸에 넣은 것). 빠른 문자열과 스크립트 번호가 밀린 것도 앞 단위의 것이다.

## 4. 시험

이어 만들기: `mini_chain.py <작업 폴더> build\final2\w\V057\c1 --from 8`, `validate.py` 통과. 시험 로그는 `build\final2\w\V057\log`.

| 시험 | 입력 | 결과 |
| --- | --- | --- |
| `test_uis.py` | `c1\base11` | 통과 |
| `test_ptw_tweaks.py` | `c1\base10b` | 통과 |
| `test_port_features.py --quick` | `c1\09_pctf` | 실패 3건(아래) |
| `test_latefix.py` | `c1\base12` | 통과 |
| `test_qualis_stack.py` | `c1\base14` | 통과 |
| `test_oso.py` | `c1\base15` | 통과 |
| `test_oso_ckstat.py` | `c1\base15` | 통과 |
| `test_omcs.py` | `c1\base16` | 통과 |
| `test_omcs_cmd.py` | `c1\base16` | 통과 |
| `test_dfes.py` | `c1\base17` | 통과(변이 표본을 넷으로 나누지 않고 한 번에) |
| `test_rtc.py` | `c1\base18` | 통과 |
| `test_dpl.py` | `c1\base19` | 통과 |
| `test_camp_menu.py` | `c1\base20` | 통과 |
| `test_sai.py` | `c1\base21` | 통과 |
| `test_nfr.py` | `c1\base22` | 통과 |
| `test_menu_group.py` | `c1\base23` | 통과 |
| `test_tree_cfg.py` | `c1\module` | 통과 |
| `test_ui_icons.py` | `c1\module` | 통과 |
| `test_oso_late.py` | `c1\module` | 통과 |
| `test_core.py`, `test_core.py --layout` | 없음(해석기) | 통과 |
| `test_build_tools.py`(문서 값을 고친 뒤) | 없음 | 통과 |

`test_port_features.py --quick`의 실패 3건은 작업 폴더에 번역 csv 입력(`build\pandol_overlay`)이 없어서 나는 것으로, 지침이 미리 적은 것과 같다. 이 세션의 변경과 관계없다.

## 5. 게임에서 볼 것

- `CMP-G05`: 모드 기능 → `병종 공방 (PCTF)` → `병종 공방 열기` → 화면의 `뒤로`(와 Esc) → `병종 공방 (PCTF)` 메뉴 → `돌아가기` → `모드 기능` 메뉴. 이름 메뉴 → 민간 복장(장비 창을 닫고 안내 메뉴의 계속) → 이름 메뉴. 이름 메뉴 → 봉신 칭호(기능을 켠 세이브) → 돌아가기 → 이름 메뉴.
- `CMP-G02`·`CMP-G03`의 기대 '행동 메뉴(코드대로)'는 이제 '하위 메뉴'다.

## 6. 새로 본 것

- `tools/wbmerge/README.md`의 `chain.py` 줄(33행)과 `runall.sh` 줄(35행)의 폴더 목록이 `base22`에서 끝난다. `base23`이 빠졌다(세션 글은 `HANDOFF.md`만 가리켜 두었다).
- `docs/ui/03-layout-spec.md:9`·`:40`, `docs/ui/04-interaction-contracts.md:7`·`:23`이 메인 화면 복귀 버튼의 지금 이름을 `야영 메뉴로`로, 04의 23행은 가는 곳을 야영 메뉴로 적는다. 항목의 '미치는 곳'에 없어 두었다.
- `HANDOFF.md`의 수는 V035 세션과 합친 끝 체인에서 한 번 더 세어 보면 된다. V035가 문구 레코드를 더하면 빠른 문자열 수가 달라진다.

## 7. 하지 않은 것

- `docs/final2/work/SCENARIOS.md`의 `CMP-G02`·`CMP-G03`·`CMP-G05`와 `LEDGER.md`의 `CMP-L04` 기대 글: 검수 세션 몫.
- 전체 빌드, 전체 시험 묶음(기사단 군대 편성·성장 변이 시험 등), 게임 실행, 설치, 병합, 푸시: 범위 밖.

## 출처

- `docs/final2/fix/FIX_COMMON.md`, `unit/CMP_MISC.md`, `unit/BLD.md`, `FIX_REPORT_DOCS3.md`(저장소 안 문서)
- `build\final2\g5\WT_BRIEF.md`·`WT_BRIEF2.md`, `build\final2\m1b`, `build\final2\w\V057`(git 제외)
