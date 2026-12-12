# 수정 보고서 OSO2: 기사단 요새와 기사단 군사 지휘

Dec 12, 2026 · @claude

수정 지시서 1·2·3의 단위 OSO2(`unit/OSO2.md`) 43항목을 모두 처리했다. 고침 42, 코드 항목에 합쳐 고칠 줄이 없는 문서 항목 1이다. 16단계부터 이어 만든 체인과 이 단위·뒤 단계 시험 55건이 실패 없이 통과했다(4절). 게임에서는 확인하지 않았다(5절). 전체 빌드와 전체 시험 묶음은 검수 세션이 돌린다.

| 항목 | 값 |
| --- | --- |
| 모델·추론 단계 | Claude Opus 5.5(`claude-opus-5-5`), high(앱의 세션 정보로 확인) |
| 브랜치 | `claude/final2-oso2-245afa`(작업 폴더 `.claude/worktrees/final2-oso2-245afa`). 푸시·병합하지 않음 |
| 시작 커밋 | `85ba37a`(`fix/final2-1`, SAI 보고서) |
| 수정 커밋 | 1절 `a39a35f`·`9a53213`·`9e0a8de`, 2절 `c6cec9c`, 3절 `ede6d29` |
| 끝 커밋 | 이 보고서를 더한 커밋(3절 커밋 바로 다음) |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈, 기준 빌드 `build\er2`, 단계 입력 `build\final2\u1_BLD\B\base15`·`base16`, 끝 산출물 `build\final2\w\OSO2\c4`, 2026-12-12 |

## 1. 요약

| 절 | 항목 | 고침 | `NEEDS_CONTEXT` | `통합 대기` | 고칠 줄 없음 |
| --- | --- | --- | --- | --- | --- |
| 1. 코드(지시서 1) | 23 | 23 | 0 | 0 | 0 |
| 2. 화면(지시서 2) | 12 | 12 | 0 | 0 | 0 |
| 3. 문서(지시서 3) | 8 | 7 | 0 | 0 | 1(`OSO2-D07`, `OSO2-C05`에 합침) |

사용자가 알 변화:

- 개인 기사단의 강화 추가 수치가 바꾼 병종 이름을 더는 덮어쓰지 않는다(`OSO2-C01`). 상·하한에서 잘린 몫을 날마다 다시 더하지 않으므로 직접 고친 값이 그대로 남는다(`OSO2-C02`).
- 요새 메뉴에 `기사단 요새 설정` 줄이 생겼다. 설정·수치 설정·치트 장비 고르기는 연 곳으로 돌아간다(`U14`, `OSO2-C03`).
- 설정 화면에서 `치트 사용` 칸을 켜야 `치트` 버튼이 나온다. 끄면 이 모드의 치트 값 8개가 모두 꺼진다. 치트를 켜 둔 옛 세이브는 칸이 켜진 것으로 읽는다(`OSO2-U03`).
- 장비 상점에 값 624 투구 넷이 나온다(`OSO2-C05`). 파일 가져오기에서 개인 기사단 지부는 건설 조건을 본다(`OSO2-T06`).
- 비용이 0인 알림에는 돈 이야기가 없고, 상한에 걸리면 까닭을 말한다(`R2-C11`, `R2-C14`).
- 영주의 군대를 본부 요약과 두 목록에서 작전 중으로 센다(`R2-C16`, `R2-C17`).
- 장비 갈래 42개와 수치 설정 19쪽에 `이전 5`·`다음 5` 버튼이 있다(`U19-나`). 켜고 끄는 값은 `켬`·`끔`으로 적는다(`V082`).

## 2. 항목별 결과

시험 명령은 `py -I -X utf8 tools/wbmerge/test_<이름>.py <입력> < /dev/null`이다. 입력은 `oso*`가 `base15`, `omcs*`가 `base16`이다. 새 문구·변수를 쓰는 `omcs*` 시험은 이어 만든 출력의 `base16`으로 돌렸다. '전 → 뒤'는 새 단정을 먼저 넣고 돌린 결과와 고친 뒤의 결과다. 경로를 적지 않은 파일은 `tools/wbmerge/`에 있다.

### 2-1. 1절 코드(지시서 1)

| ID | 상태·커밋 | 고친 파일 | 통과 조건: 전 → 뒤 | 지시와 다르게 한 것 |
| --- | --- | --- | --- | --- |
| `OSO2-C01`·`OSO2-T01` | 고침 `a39a35f` | `oso_ckstat.py`, `test_oso_ckstat.py`, `docs/oso/OSO_24_CK_STATS.md` | `test_oso_ckstat`: 실패(`copy_complete_troop` 2건) → 통과(0건, `_save`에 같은 양) | 없음 |
| `OSO2-C02`·`OSO2-T02` | 고침 `a39a35f` | `oso_ckstat.py`, `port_features.py`(슬롯 예약), `test_oso_ckstat.py`, `docs/oso/OSO_11_SAVE_COMPATIBILITY.md`·`OSO_24` | `test_oso_ckstat`: 실패 → 통과 | 없음 |
| `OSO2-C06` | 고침 `a39a35f` | `oso_patch.py`, `test_oso_ckstat.py` | 반환값 10 → 1 | 없음 |
| `U14` | 고침 `a39a35f` | `oso_patch.py`, `oso_const.py`, `oso_scripts.py`, `test_oso.py` | `test_oso`: 실패(선택지 없음) → 통과 | 없음 |
| `OSO2-C03`·`OSO2-T03` | 고침 `a39a35f` | `oso_ckstat.py`, `oso_patch.py`, `test_oso_ckstat.py` | 요새 메뉴 5 → 야영 메뉴 6. 기능을 끈 세이브에서 열리지 않음 → 열림 | 없음 |
| `OSO2-U03` | 고침 `9a53213` | `oso_cheat.py`, `oso_patch.py`, `oso_sets.py`, `omcs_ui.py`, `oso_const.py`, `oso_layout.json`, 시험 넷, `OSO_20` 문서 | `test_oso_cheat`: 실패 → 통과. `test_oso_eximp`의 변수 수 271 | 없음 |
| `OSO2-C05`·`OSO2-T05` | 고침 `9a53213` | `oso_orders.py`, `test_oso_orders.py` | `test_oso_orders`: 실패 1건(걸리는 아이템 4개) → 통과 | 없음 |
| `OSO2-T06` | 고침 `9a53213` | `oso_eximp.py`, `oso_const.py`, `test_oso_eximp.py`, `HANDOFF.md`, `docs/FEATURES.md` | `test_oso_eximp`: 실패 → 통과 | 없음 |
| `OSO2-T07` | 고침 `9a53213` | `test_oso.py` | 굳히는 시험(전에도 통과). `grep -c "능력치 수정 3곳"` 0 → 1 | 없음 |
| `OSO2-T08` | 고침 `9a53213` | `test_omcs_order.py` | 굳히는 시험. `grep -c "custom_knights"` 0 → 2 | 없음 |
| `OSO2-X01` | 고침 `9a53213` | `test_oso_late.py`(새 파일), `runall.sh`, `README.md` | 파일 없음 → `test_oso_late.py <끝 모듈>` rc 0, 인자 없으면 `사용:`과 rc 1. `EXPECT` 62 → 63 | 전체 묶음의 `63건, 실패 0건`은 검수 세션이 확인한다 |
| `OSO2-X02` | 고침 `9a53213` | `oso_patch.py`, `test_oso.py`, `test_oso_late.py` | `PortError` 없음 → 냄 | 없음 |
| `R2-C01` | 고침 `9e0a8de` | `oso_screens.py`, `oso_cheat.py`, `oso_const.py`, `test_oso_cheat.py` | 패널 `기간 7일`과 알림 둘 → `바로 완공(치트)`와 알림 하나 | 없음 |
| `R2-C10` | 고침 `9e0a8de` | `oso_screens.py`, `oso_const.py`, `test_oso_cheat.py` | `보석 1개 = 0명` → `비용 없음 (비용 무료 치트)` 두 줄 | 없음 |
| `R2-C11` | 고침 `9e0a8de` | `oso_scripts.py`, `oso_orders.py`, `omcs_army.py`, `omcs_cmd.py`, `omcs_growth.py`, `omcs_ui.py`, `omcs_patch.py`, 시험 넷 | 여덟 알림의 `-0 디나르` → 없음 | 없음. 공통 도우미는 `oso_const.py`의 `paid_msg` |
| `R2-C14` | 고침 `9e0a8de` | `oso_cheat.py`, `oso_scripts.py`, `omcs_ui_cmd.py`, `omcs_ui.py`, 시험 넷, `docs/oso/OSO_06_FINANCE.md` | `0 디나르를 더했습니다` → `상한이라 더할 수 없습니다`. `test_oso` 재정 순회 실패 10건 → 통과 | 없음 |
| `R2-C16` | 고침 `9e0a8de` | `omcs_core.py`, `test_omcs_core.py` | 대기 1·작전 중 0 → 대기 0·작전 중 1 | 다름 1(아래) |
| `R2-C17` | 고침 `9e0a8de` | `omcs_cmd.py`, `omcs_army.py`, `test_omcs_cmd.py`, `test_omcs_army.py` | `대기` 거르기 2명 → 1명, `작전 중`에 영주 없음 → 있음 | 다름 2(아래) |
| `R2-C18` | 고침 `9e0a8de` | `omcs_ui_army.py`, `test_omcs_army.py` | 네 버튼의 색 없음·붉은색 → 흐린 색 | 없음 |

### 2-2. 2절 화면(지시서 2)

| ID | 상태·커밋 | 고친 파일 | 통과 조건: 전 → 뒤 | 지시와 다르게 한 것 |
| --- | --- | --- | --- | --- |
| `U19-나` | 고침 `c6cec9c` | `oso_ckstat.py`, `oso_orders.py`, `oso_screens.py`, `oso_patch.py`, `oso_const.py`, 시험 셋 | 버튼 없음 → 세 화면에서 한 바퀴 돎. 겹침 순회 통과 | 없음 |
| `OSO2-T04` | 고침 `c6cec9c` | `test_oso.py`, `test_oso_ckstat.py`, `test_oso_orders.py` | 배치 전에 수치 설정 16·18·19쪽과 갈래 5개에서 실패(지시서와 같음) → 통과 | 없음 |
| `V082` | 고침 `c6cec9c` | `oso_const.py`, `tools/pctf/pctf_const.py`(일곱 줄만), `test_oso.py` | `oso_const.py` 2줄 → 0줄, `pctf_const.py` 7 → 0 | 없음 |
| `R2-WC14` | 고침 `c6cec9c` | `oso_orders.py`, `test_oso_orders.py` | 붉은색 → 초록 | 없음 |
| `R2-WC20` | 고침 `c6cec9c` | `oso_ckstat.py`, `oso_orders.py`, `oso_const.py`, 시험 둘 | 안내 없음 → 치트 화면 두 줄(y 104·80), 기사단 화면 한 줄(y 354) | 다름 3(아래) |
| `R2-WC23` | 고침 `c6cec9c` | `omcs_ui.py`, `docs/FEATURES.md`, `docs/omcs/OMCS_01_DESIGN.md`·`OMCS_04_BASE.md` | `기사단 군대 지휘` 코드 1·문서 3 → 0·0 | 없음 |
| `R2-WC24` | 고침 `c6cec9c` | `omcs_ui_cmd.py`, `test_omcs_cmd.py` | 실패(`힘`·`폴암`) → 통과(`근력`·`장병기`) | 없음 |
| `R2-WC32` | 고침 `c6cec9c` | `oso_ckstat.py`, `test_oso_ckstat.py` | 치트 화면 아래 띠의 아이콘 1 → 0 | 없음 |
| `R2-WC33` | 고침 `c6cec9c` | `oso_ckstat.py`, `oso_const.py`, `test_oso_ckstat.py` | 병종이 바뀌고 값이 사라짐 → 알림만 나오고 값이 남음 | 다름 4(아래) |
| `R2-WD30` | 고침 `c6cec9c` | `oso_ckstat.py`, `oso_const.py`, `test_oso_ckstat.py` | 글 하나 → 글 둘(둘째 y 390) | 없음 |
| `R2-WD37` | 고침 `c6cec9c` | `oso_ckstat.py`, `test_oso_ckstat.py` | 무료인데 비용 안내가 있음 → 없음 | 없음 |
| `R2-C09` | 고침 `c6cec9c` | `oso_ckstat.py`, `test_oso.py`(해석기 `msgcol`), `test_oso_ckstat.py` | 알림 색 4474111 → 없음(엔진 기본색) | 없음 |

### 2-3. 3절 문서(지시서 3)

| ID | 상태·커밋 | 고친 파일 | 통과 조건: 전 → 뒤 | 지시와 다르게 한 것 |
| --- | --- | --- | --- | --- |
| `OSO2-D01` | 고침 `ede6d29` | `docs/FEATURES.md` | 옛 수 1줄 → 0줄, 새 수 0 → 1 | 없음 |
| `OSO2-D02` | 고침 `ede6d29` | `HANDOFF.md`, `docs/oso/OSO_11_SAVE_COMPATIBILITY.md` | `2000~2225` 1 → 0(`HANDOFF.md`), `271개` 0 → 2(`OSO_11`) | 없음 |
| `OSO2-D03` | 고침 `ede6d29` | `docs/oso/OSO_DECISIONS.md` | 137행의 `2026-12-10` 없음 → 있음. `밖이면 야영 메뉴` 1 → 0(`OSO2-C03` 커밋에서) | 다름 5(아래) |
| `OSO2-D04` | 고침 `ede6d29` | `docs/oso/OSO_DECISIONS.md` | 129행의 `A144` 없음 → 있음 | 없음 |
| `OSO2-D05` | 고침 `ede6d29` | `OSO_14_SETTINGS.md`, `OSO_01_SYSTEM_ARCHITECTURE.md`, `OSO_11_SAVE_COMPATIBILITY.md`(`docs/oso/`) | `156개` 1·1 → 0·0, `지금은 200개, 화면에 196개` 0 → 1 | 없음 |
| `OSO2-D06` | 고침 `ede6d29` | `docs/oso/OSO_24_CK_STATS.md` | 51행의 `960` 없음 → 있음 | 없음 |
| `OSO2-D07` | 고칠 줄 없음 | 없음 | `OSO2-C05`의 시험과 같음(통과) | 지시대로 문서는 그대로 둠 |
| `OSO2-C04` | 고침 `ede6d29` | `docs/oso/OSO_24_CK_STATS.md` | `끈 세이브` 0줄 → 1줄 | 없음 |

`OSO2-D01`·`OSO2-D05`의 수는 생성기에서 다시 셌다: 값 200개, 화면 196개, 19쪽, 화면에 없는 값 `command_per`·`op_size`·`op_kpct`·`ei_repeat`, 변수 271개.

### 2-4. 지시와 다르게 한 것

1. `R2-C16`: 지시서는 `test_omcs_core.py:240`이 영주가 없는 세계라 그대로 참이라고 적지만, 그 시험은 첫 군대를 영주로 만든다. 새 규칙에 맞춰 기대값을 `작전 중 1개`·`대기 중 1개`로 고쳤다.
2. `R2-C17`: 지시서는 `test_omcs_cmd.py:173`의 거르기 표도 영주가 없는 세계라고 적지만, 7로 나누어떨어지는 번호가 영주다. 거르기 2·3의 기대식을 새 규칙(영주의 군대는 작전 중)으로 고쳤다.
3. `R2-WC20`: 통과 조건의 'y 300~352에 놓인 글자가 없다'에는 원래 있던 구역 제목 `장비 개선`이 걸린다. 시험에서 그 제목만 뺐다. 화면 배치는 지시서 그대로다.
4. `R2-WC33`: 지시서가 쓰라는 색 상수 `NOTE_BAD`는 단위 DPL의 `V035`가 만들므로 이 브랜치에 없다. 같은 값을 숫자(`0x8A1C00`)로 적었다.
5. `OSO2-D03`: 덧붙인 글의 `OSO_24 56행`을 `OSO_24 5장`으로 적었다. `OSO2-C04`가 같은 문서에 한 줄을 더해 행 번호가 밀린다.

## 3. 번호와 레코드

| 종류 | 새로 쓴 것 |
| --- | --- |
| 전역 변수 | `oso_cheat` 하나, 2270번(OSO 배치 끝). 바로 뒤 채움 칸 `omcs_pad_*`가 130개에서 129개로 줄었다(2271~2399). 전체 변수 3,215개 그대로 |
| 병종 슬롯 | 개인 기사단 병종 둘과 `_save` 사본의 960~979(지난번 목표 + 1). `port_features.py`의 예약에 더했다 |
| 보관 병종 슬롯(화면용) | `trp_oso_store_1` 287(설정 화면을 연 곳), 가져오기 결과 칸 127(지부 조건 미달), 치트 사용 칸 36, 수치 설정 화면 칸 25·26, 기사단 화면 칸 29·33, 능력치 수정 화면 칸 49·50 |
| 메뉴 | 레코드 수 그대로. `menu_stronghold`에 선택지 `mno_oso_settings` 하나 |
| 문구 | 16단계 16개(`TEXTS_F2`), 17단계 5개(`TEXTS_F2`). 두 단계 모두 목록 맨 끝 |
| 스크립트·화면·병종·아이템·세력·부대 틀·지도 트리거 | 더한 것 없음 |

세이브 호환: `build\er2\module`과 끝 산출물 `c4\module`을 이름 차례로 견줬다. 병종 3,385, 아이템 2,835, 세력 76, 부대 틀 312, 지도 부대 256, 메뉴 402, 화면 145, 임무 89, 장면 489, 전투 틀 57, 단순 트리거 192, 트리거 45로 수와 차례가 같다. 변수는 2270~2399의 채움 칸 이름만 다르고 2400 뒤는 같다. 빠른 문자열은 7,459 → 7,482로 뒤 번호가 밀리지만 세이브에 남지 않는다. 스크립트 하나(`rtc_line_join`)와 문구 둘(`rtc_h2d`, `rtc_dep_off`)의 차이는 이 단위가 아니라 앞서 들어간 RTC의 것이다.

## 4. 시험

| 확인 | 결과 |
| --- | --- |
| 이어 만들기 `mini_chain.py … w/OSO2/c4 --from 16` | 16~23단계, `validate 통과` |
| 이 단위 시험: `oso` 9종(`base15`), `omcs` 11종, `omcs_growth`·`omcs_group` 각각 12조각(`base16`) | 44건, 실패 0건 |
| 뒤 단계 시험: `ui_icons`·`oso_late`(끝 모듈), `dfes` 4조각, `rtc`, `dpl`, `camp_menu`, `sai`, `nfr` | 11건, 실패 0건 |
| `test_build_tools.py` | 통과(인자 없는 직접 실행 36개) |
| `tools/pctf/test_core.py`(`V082`가 닿는 파일) | 통과 |
| `test_port_features.py … 09_pctf --quick`(`OSO2-C02`의 슬롯 예약이 닿는 10단계) | 통과. 작업 폴더에는 제작자의 번역 csv가 없어 그대로 돌리면 실패 3건(`번역 csv 입력 없음`)이다. 본 폴더 `build\pandol_overlay`의 csv를 읽기만 하는 임시 감싸개로 돌렸다 |

- 시험은 커밋할 코드의 사본(임시 폴더)에서 `runall.sh`와 같은 인자로 돌렸다. 입력은 모두 `c4`의 산출물이다.
- 처음 한 번은 실행 방법이 잘못돼(`env`로 부르면 `py`가 아무것도 하지 않고 0으로 끝난다) 빈 로그에 성공으로 나왔다. 그 결과는 버렸고, 빈 로그를 실패로 세도록 고쳐 다시 돌렸다.
- 이어 만들기는 16단계부터라 9·10단계 코드의 변경(`pctf_const.py` 일곱 줄, `port_features.py`의 슬롯 예약)은 끝 산출물 `c4`에 들어 있지 않다. 10단계가 고르는 슬롯 번호가 그대로인지는 전체 빌드에서 함께 확인해야 한다.
- 전체 빌드(`build_complete.ps1`)와 전체 묶음(`runall.sh`)은 지시대로 돌리지 않았다.

## 5. 게임에서 볼 것

게임을 켜지 않았다. 항목의 `게임 확인`을 그대로 모았다.

| 시나리오 | 항목 | 볼 것 |
| --- | --- | --- |
| OSO2-G34 | `OSO2-C01` | 이름을 바꾼 세이브에서 개인 기사단 강화 값을 바꾼 채 저장 → 게임 끄기 → 불러오기. 기사·하사관 이름과 능력치가 저장 전과 같다 |
| OSO2-G36 | `OSO2-C02` | 강화 단계 10에서 기술 하나를 상한에 걸리게 한 뒤 `능력치 수정`으로 내리고 하루를 넘긴다. 내린 값이 그대로다 |
| 새 시나리오 | `U14` | 요새 메뉴 → `기사단 요새 설정` → `수치 설정` → `완료` → `완료`: 요새 메뉴로 돌아온다. `기사단 요새 기능 사용`을 끄면 이 줄만 남고, 다시 켜면 두 줄이 돌아온다. 야영 → 모드 설정 → `기사단 요새` → `완료`는 모드 설정 화면 |
| OSO2-G35 | `OSO2-C03` | 요새 바로 옆에서 야영 → 모드 설정 → 기사단 요새 → `치트` → `개인 기사단` → `장비 고르기` → `돌아가기`: 야영 메뉴 위에 능력치 수정(치트) 화면 |
| OSO2-G17 | `OSO2-C03`·`R2-WC20`·`R2-WC32` | 요새 메뉴의 설정 줄로 같은 조작: 요새 메뉴 위에 다시 뜬다. 치트 화면 아래쪽의 갈래 글·버튼 넷·안내 두 줄이 서로 닿지 않고 하단 바를 넘지 않는다 |
| OSO2-G16 | `OSO2-U03` | 치트를 쓴 적 없는 세이브는 `치트 사용` 칸만 보인다. 켜면 `치트` 버튼. `비용 무료`를 켜고 돌아와 칸을 끄면 버튼이 사라지고, 다시 켜면 `비용 무료`가 꺼져 있다. 군사 지휘 설정 화면도 같은 값. 치트를 켠 옛 세이브는 칸이 켜져 있다 |
| OSO2-G08 | `OSO2-C05`·`U19-나` | 투구 갈래에 값 624인 아멧 투구 넷. `다음 5`를 아홉 번 눌러 한 바퀴. 가장 긴 갈래 글(`민수용 몸통 방어구와 의복 2/2 (12/42)`)과 버튼이 겹치지 않는다 |
| OSO2-G14·G37 | `U19-나`·`OSO2-T04` | 수치 설정에서 `다음 5`로 16쪽까지 간 뒤 16~19쪽 제목이 버튼과 겹치지 않고 줄 아래에 설명 한 줄 |
| OSO2-G29 | `OSO2-T06` | 새 게임(명예·보석 미달)에서 지부 등급이 있는 파일을 가져온다. 미리보기에 조건 미달 문구, 가져온 뒤 지부는 0등급, 상태 줄에 까닭 |
| OSO2-G04 | `R2-WC14` | 장비 교체를 걸어 둔 개인 기사단 탭의 교체 중 줄이 초록 |
| OSO2-G07 | `R2-WC20` | 개인 기사단 탭의 장비 안내 한 줄이 카드 오른쪽 끝을 넘지 않고 구분선·버튼 줄과 닿지 않는다 |
| OSO2-G12·G13 | `R2-WD30`·`R2-WC33` | 이름에 `g`·`y`가 든 병종의 확인 패널과 자금 부족 패널에서 두 줄이 닿지 않는다. 값을 올린 채 `하사관`을 누르면 알림만 나오고 값이 남는다 |
| OSO2-G15 | `R2-WD37` | `비용 무료`를 켠 뒤 `능력치 수정`에 비용 안내가 없다 |
| OSO2-G19 | `R2-C09` | 장비 교체를 걸어 둔 채 치트 `장비 고르기`를 열 때 왼쪽 아래 알림이 읽힌다 |
| OSO2-S11, 번호 없음 | `V082` | 모집소의 자동 모집, 훈련소의 자동 승급 버튼, 병종 공방 설정의 사용·자동 동기화 줄 |
| 번호 없음 | `R2-C01`·`R2-C10`·`R2-C11`·`R2-C14` | 치트 `즉시 건설`의 확인 패널과 알림, `비용 무료`의 승급소, 비용 0 알림, 자금 상한에서의 `자금 +` 알림 |
| 번호 없음 | `R2-C16`~`R2-C18` | 영주 지휘관이 있는 세이브의 본부 요약과 군대 목록, 군대 상세의 흐린 버튼 넷 |
| 번호 없음 | `R2-WC23`·`R2-WC24` | 모드 기능 메뉴의 `기사단 군사 지휘`, 지휘관 상세의 `근력`·`장병기` |

## 6. 새로 본 것

- 병합할 때(DPL `V035`): 그 항목은 같은 알림 줄들의 색을 바꾼다. 이 단위가 나눈 `_free` 문구와 상한 알림도 같은 색이 돼야 한다. 자리는 `oso_const.py`의 `paid_msg`를 부르는 곳(색이 인자다)과 `fn_cap`·`bg_cap`을 띄우는 곳이다. `V035`도 시험 해석기(`test_oso.py`)에 같은 이름의 알림 색 기록 `msgcol`을 더한다. 병합 때 한 번만 남긴다(두 번 더하면 `msgs`와 길이가 어긋난다). `oso_ckstat.py`의 `0x8A1C00`은 `V035`의 상수로 바꿀 수 있다. `oso_cks_equip`의 알림은 색을 주지 않은 채 둔다(`R2-C09`).
- 지시서의 틀린 줄: `R2-C16`·`R2-C17`의 '영주가 없는 세계'(2-4절 1·2).

## 7. 하지 않은 것

- 게임 실행, 설치, 전체 빌드, 전체 시험 묶음, 푸시, PR, 병합: 지시대로 하지 않았다.
- DPL의 `V035`(알림 글자색)는 이 단위 몫이 아니어서 손대지 않았다.
- 화면 이름 `기사단 군대 지휘`가 남은 `docs/final/07_omcs/2_WORK.md` 136·161행은 지난 검수 기록이라 그대로 두었다.

## 출처

- [FIX_COMMON.md](FIX_COMMON.md), [unit/OSO2.md](unit/OSO2.md)
- [FEATURES.md](../../FEATURES.md), [OSO_24_CK_STATS.md](../../oso/OSO_24_CK_STATS.md), [OSO_11_SAVE_COMPATIBILITY.md](../../oso/OSO_11_SAVE_COMPATIBILITY.md)
