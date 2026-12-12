# 수정 보고서 4 DOCS: 지시서 4의 문서와 주석

Dec 12, 2026 · @claude

`FIX_ORDER_4.md`의 `G5-04`~`G5-10`, `G5-13`, `G5-14` 아홉 항목을 모두 고쳤다(파일 13개, 17자리). `NEEDS_CONTEXT`는 없다. 코드 파일 둘은 주석 한 글과 줄 끝 공백만 바뀌었고 생성 결과는 그대로다.

| 항목 | 값 |
| --- | --- |
| 모델·추론 단계 | Claude Opus 5.5(`claude-opus-5-5`), high(앱의 세션 정보로 확인) |
| 브랜치 | `fix/final2-1`(세 세션이 같은 폴더를 씀) |
| 시작 커밋 | `067f437` |
| 끝 커밋 | 없음(커밋은 검수 세션이 한다) |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈, 대조한 빌드 `build\final2\fx1`, 2026-12-12 |

## 1. 항목별 결과

`확인한 자리`는 적은 값을 코드에서 다시 읽은 곳이다. 생성 결과에서도 센 값은 `모듈`로 적었다.

| ID | 고친 자리 | 앞 → 뒤 | 확인한 자리 |
| --- | --- | --- | --- |
| G5-04 | `HANDOFF.md:222` | `1210~1212(전장 지휘)` → `1210~1215(전장 지휘. 1213 줄 자리 번호 + 1, 1214 그 줄의 한 줄 인원, 1215 대역이 처음 탄 말의 에이전트 번호 + 1)` | `tools/wbmerge/rtc_patch.py:296`(1210~1212)·`:297`(1213·1214)·`:298`(1215). 쓰는 곳 `:505`·`:768`·`:803` |
| G5-05 | `tools/wbmerge/dpl_patch.py:6` | `대화 8` → `대화 10` | `tools/wbmerge/test_dpl.py:1563`. 만드는 곳 `dpl_patch.py:240~259`. 모듈: `base19` → `base20`의 `conversation.txt`가 10줄 늘고 `dpl_gift` 줄이 10 |
| G5-05 | `tools/wbmerge/README.md:51` | `대화 상태 2와 8줄` → `대화 상태 2와 10줄` | 위와 같음 |
| G5-05 | `docs/dpl/DPL_02_LOG.md:12` | `대화 +8줄` 뒤에 `(2차 검수 뒤 10줄)` | 위와 같음. 원문은 그대로 |
| G5-06 | `docs/nfr/NFR_01_DESIGN.md:23` | `3100~3128` → `3100~3129` | `tools/wbmerge/sai_patch.py:33`(`BASE` 3100)·`:39~44`(`VARS` 30개, 끝 `sai_ui_ask`). 모듈: `base22`의 변수 3100~3129가 병사 AI, 모두 3130개 |
| G5-07 | `tools/wbmerge/README.md:33` | 입력 목록 끝에 `base23`, 단계 목록 끝에 `23` | `tools/wbmerge/chain.py:30`(`BASES`의 `'23_nfr': 'base23'`)·`:8`. `build\final2\fx1\base23`이 있음 |
| G5-07 | `tools/wbmerge/README.md:35` | `base14`~`base22` → `base14`~`base23` | `tools/wbmerge/runall.sh:10`(`B23`)·`:21`(`run menu_group … "$B23"`)·`:4` |
| G5-08 | `docs/ui/03-layout-spec.md:9`, `docs/ui/04-interaction-contracts.md:7`, `docs/ui/08-implementation-tracking.md:91`, `docs/oso/OSO_10_UI_UX.md:54` | 날짜가 붙은 문장의 `야영 메뉴로` 뒤에 `(2026-12-12부터 '뒤로', 병종 공방 메뉴로)` | 이름 `tools/pctf/pctf_const.py:385`. 가는 곳 `tools/pctf/core_patch.py:323`(`back_menu`) → `tools/pctf/pctf_screens.py:480`(`jump_to_menu`), 그 번호에 `menu_pctf_main`을 붙이는 곳 `core_patch.py:385`. Esc도 같은 버튼을 누른다(`pctf_const.py:705`). 모듈: `prsnt_pctf_main`의 `jump_to_menu`가 모두 `menu_pctf_main`(384번), 글은 `{!}뒤로` |
| G5-08 | `docs/ui/03-layout-spec.md:40` | `야영 메뉴로(설계 때 이름 캠프로)` → `뒤로(설계 때 이름 캠프로)` | 위와 같음 |
| G5-08 | `docs/ui/04-interaction-contracts.md:23` | 라벨 `야영 메뉴로` → `뒤로`, 이동 `야영 메뉴` → `병종 공방 메뉴(menu_pctf_main)` | 위와 같음 |
| G5-09 | `tools/wbmerge/nfr_logic.py:191` | 줄 끝 공백 하나 지움 | `git diff --check`가 조용함 |
| G5-10 | `docs/final2/fix/FIX_REPORT_V035.md:9` | `추론 단계 8(세션에 주어진 값)` → `추론 단계 High` | 지시서의 값(코드에 없는 값) |
| G5-13 | `docs/oso/OSO_24_CK_STATS.md:64` | `940~959` → `940~979` | `tools/wbmerge/port_features.py:50`(`range(940, 980)`), `tools/wbmerge/oso_ckstat.py:23`(`APPLIED` 940)·`:24`(`LAST` 960), 같은 문서 `:39`·`:51` |
| G5-14 | `tools/pctf/trees/README.md:22` | `test_tree_cfg.py` → `test_tree_cfg.py <모듈 폴더>` | `tools/pctf/test_tree_cfg.py:27~28`, 머리말 `:3`. 인자 없이 돌리면 사용법을 찍고 끝나는 것을 봄. 앞 명령의 `<공용 파일>`과 같은 꼴 |

`G5-08`의 `같은 사실을 적은 다른 줄`: `docs/ui`·`docs/oso`에서 `야영 메뉴로`·`캠프로`를 찾아 지시서가 적은 여섯 줄(`04-interaction-contracts.md:7` 포함) 말고는 없음을 봤다. `docs/ui/01-navigation-map.md:38`의 S01 부모는 이미 S00(`menu_pctf_main`)이라 지금 동작과 맞다.

## 2. 시험

| 시험 | 결과 |
| --- | --- |
| `py -I -X utf8 tools/wbmerge/test_build_tools.py` | 통과(끝값 0) |
| `py -I -X utf8 tools/pctf/test_tree_cfg.py build/final2/fx1/module` | 모두 통과(`G5-14`의 명령 꼴 확인) |
| 생성 결과 견주기 | 커밋 `067f437`의 `tools` 사본과 거기에 고친 두 파일만 넣은 사본으로 20단계(입력 `base19`)와 23단계(입력 `base22`)를 각각 만듦. 두 벌이 바이트까지 같고 `fx1\20_dpl`·`fx1\23_nfr`과도 같음. 폴더 `build\final2\w\fix4-docs`(지워도 된다) |
| 구문 나무 견주기 | `nfr_logic.py`는 앞뒤가 같음. `dpl_patch.py`는 머리말 문자열을 빼면 같음(머리말은 실행에 쓰지 않음) |
| 줄 끝 | 고친 13개 파일 모두 CRLF만 있고 LF만·CR만 있는 줄이 0 |
| 변경 범위 | `git -C … diff`에서 맡은 파일은 17줄 빠지고 17줄 더해짐. 모두 위 표의 줄 |

전체 빌드와 전체 시험 묶음은 돌리지 않았다(생성 결과가 바뀌지 않음).

## 3. 지시와 다르게 한 것

없다. 자리를 정한 것 하나: 날짜가 붙은 문장에 덧붙이는 글은 줄 맨 끝이 아니라 `야영 메뉴로` 바로 뒤에 뒀다. 한 문장이 이름 여러 개를 나열해 맨 끝에 두면 어느 버튼 얘기인지 알 수 없다.

## 4. 게임에서 볼 것

없다.

## 5. 새로 본 것 (고치지 않음)

- `tools/wbmerge/rtc_patch.py:295`의 주석 끝이 `슬롯 번호는 모든 모드가 쓰지 않는 1210~1212`다. 그 주석이 설명하는 줄 붙잡기 슬롯 셋은 맞지만 바로 아래 1213~1215까지 쓰므로 범위를 넓혀 적을 수 있다. 다른 세션이 맡은 파일이다.
- 같은 범위 `1210~1212`가 `docs/sai/SAI_04_IMPL_START.md:28`, `docs/rtc/RTC_02_IMPLEMENTATION.md:181`, `docs/TROUBLESHOOTING.md:340`에도 있다. 앞의 둘은 그날의 기록이고 셋째는 붙잡기 슬롯 셋만 말해 틀리지 않다.
