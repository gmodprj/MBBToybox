# 수정 보고서 1-CMP_MISC: 야영 메뉴·Pendor Tweaks·상점·보석 주머니·pandol 기능

Dec 12, 2026 · @claude

수정 지시서 1의 단위 CMP_MISC(`unit/CMP_MISC.md` 1절) 13항목을 모두 고쳤다. 전체 빌드와 전체 시험 묶음은 마지막 단위 세션의 몫이라 돌리지 않았다.

| 항목 | 값 |
| --- | --- |
| 모델·추론 단계 | Claude Opus 5.5(`claude-opus-5-5`), high(앱의 세션 정보로 확인) |
| 브랜치 | `fix/final2-1` |
| 시작 커밋 | `98224306470d83eab1528fbf70c98f438a3ef596`(단위 X의 끝. `origin/develop`이 조상임과 작업 폴더가 깨끗함을 확인) |
| 수정 커밋 | `99f7cbc5be7a6cde1c588f113341bbdc24726da8` |
| 끝 커밋 | 이 보고서를 더한 커밋(수정 커밋 바로 다음) |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈, 기준 빌드 `build\er2`, 단계 입력 `build\final2\base`, 2026-12-12 |

## 1. 요약

- 고침 13 / `NEEDS_CONTEXT` 0 / 고치지 않은 항목 0.
- 게임에서 달라지는 것은 레코드 둘뿐이다: 메뉴 `menu_bandit_lair`의 머리 연산(+5개)과 스크립트 `ptw_tick`.
- 새 레코드·전역 변수·슬롯 0.
- 지시와 다르게 한 것(동작이 다른 것은 없다):
  - 시험 입력을 지시서의 `build\er2\<단계>` 대신 공통 지침대로 `build\final2\base\<단계>`로 돌렸다. `09_pctf`·`10_features`·`11_tweaks`·`base20`의 txt가 두 폴더에서 바이트까지 같은 것을 확인했다.
  - `MISC-C02`: `ptw_tweaks.py`의 표식 설명 주석에도 '도적 소굴 전투 뒤 메뉴에서'를 더했다(지시서에는 문서 줄만 있다. 그대로 두면 주석이 틀린다).
  - `MISC-C01`: 30,000에 딱 맞는 값(15,000 증가에 300%)과 큰 음수(50,000 증가에 1%)가 지금처럼 한 번에 들어가는 사례 둘을 더했다.

## 2. 항목별 결과

모두 커밋 `99f7cbc`에 있다. 시험을 먼저 더해 고치기 전 코드의 결과를 본 뒤 생성기를 고쳤다. 로그는 `build\final2\u1_CMP_MISC\`(git 제외)에 있다.

명령(저장소 폴더 기준):

- C: `py -I -X utf8 tools\wbmerge\test_camp_menu.py build\final2\base\base20 < /dev/null`
- P: `py -I -X utf8 tools\wbmerge\test_ptw_tweaks.py build\final2\base\10_features < /dev/null`
- F: `py -I -X utf8 tools\wbmerge\test_port_features.py build\final2\base\09_pctf < /dev/null`(전수 판과 `--quick` 판)
- U: `py -I -X utf8 tools\wbmerge\test_uis.py build\final2\base\11_tweaks < /dev/null`

| ID | 상태 | 고친 파일 | 통과 조건 | 고치기 전 | 고친 뒤 |
| --- | --- | --- | --- | --- | --- |
| `CMP-C01` | 고침 | `camp_menu.py` | C: (가) 모드 선택지 0개. 기본 빌드의 21단계 `menus.txt`가 그대로 | 실패(`menu_camp_action에 모드 선택지가 하나도 없다`로 멈춤) | 통과. `menus.txt`는 `build\final2\base\21_menu`·`build\er2\21_menu`와 바이트 단위로 같다 |
| `CMP-T01` | 고침 | `test_camp_menu.py` | C: 4절 `돌아가는 곳 바꾸기`(모드 쪽·이름 쪽). `grep -c "돌아가는 곳 바꾸기"` | 0 | 2. 두 단정은 고치지 않은 생성기에서도 통과(지시서의 예고대로) |
| `CMP-T02` | 고침 | `test_camp_menu.py` | C: 3절 (가)~(마). `grep -c`(지시서의 식) | 0, (가)만 실패 | 4, 다섯 사례 통과 |
| `MISC-X01` | 고침 | `port_features.py` | F: 제3의 문구 사례의 사유에 `port_features.ENCOUNTER_KO` | 실패(사유가 `pf_settings.VASSAL_KO`) | 통과. `languages\en`이 없는 입력에서 `문구 고침 건너뜀(ko_terms)`·`(ko_encounter)` 두 줄이 나온다 |
| `MISC-T01` | 고침 | `test_port_features.py`, `HANDOFF.md` | F: `결과: 통과`, `exit=0` | `exit=1`(`표에 없는 줄이 바뀜 ['menu_simple_encounter', 'menu_join_battle']`) | 전수 판 `exit=0`(336초), `--quick` 판 `exit=0`(178초) |
| `MISC-C02` | 고침 | `tweaks.json`, `docs/pendor-tweaks-design.md`(+ `ptw_tweaks.py` 주석) | P: `MISC-T03`의 두 단정. `grep -c "menu_bandit_lair" tweaks.json` | 실패 둘, 0 | 통과, 1 |
| `MISC-T03` | 고침 | `test_ptw_tweaks.py` | P: `표식 블록의 기준 연산`, `battle_xp_pct 표식 블록 셋`, 표식·추적 사례 | 앞의 둘 실패. 스크립트 둘의 표식 사례는 처음부터 통과(예고대로) | 통과 |
| `MISC-C01` | 고침 | `ptw_tweaks.py`, `test_ptw_tweaks.py`, `docs/pendor-tweaks-design.md` | P: `전투 300%에 증가 20,000` | 실패(`('xp', 0, 40000)` 한 번, 경험치 합 51,000) | 통과(30,000 + 10,000, 합 61,000) |
| `MISC-C03` | 고침 | 위와 같음 | P: `40000 x 40000에 증가 1,000` | 실패(합 19,999,875) | 통과(399,000, 14번). 300 x 200은 전과 같이 500 |
| `MISC-T02` | 고침 | `test_ptw_tweaks.py` | P: `출처 배율 100·100은 0·0과 같다`. `grep -c "ptw_battle_xp_pct=100"` | 0 | 1, 통과. `fresh()`의 기본값을 바꾼 뒤에도 다른 사례의 기대값은 그대로다 |
| `MISC-U01` | 고침 | `test_ptw_tweaks.py` | P: `항목 라벨 왼쪽 끝이 영역 안`. `grep -c "라벨 왼쪽 끝"` | 0 | 1, 통과 |
| `MISC-C05` | 고침 | `uis_patch.py` | U: `MISC-T04` (다). 기본 빌드의 12단계 출력이 그대로 | 실패(멈추지 않음) | 통과. 12단계 txt 34개가 `build\final2\base\12_uis`·`build\er2\12_uis`와 바이트 단위로 같다 |
| `MISC-T04` | 고침 | `test_uis.py` | U: 2b절 (가)·(나)·(다). `grep -c`(지시서의 식) | 0, (다)만 실패 | 2, 셋 다 통과 |

- 기존 단정을 바꾼 곳은 지시서가 적은 하나다: `PTW-C07: 플레이어 경험치 40000%에 100000`을 '기록 하나'에서 '합이 양수이고 2,000,000,000 이하, 조각마다 30,000 이하'로. 지운 시험은 없다.
- 변이 확인(저장소에 남기지 않음):

| 변이 | 결과 |
| --- | --- |
| `camp_menu.py`의 `moved()` 교체식을 `list(o[3])`로 | C 4절 두 단정이 실패(전에는 통과하던 변이) |
| `_mix`에서 `val_div {v} 100`을 뺌 | `MISC-T02` 사례를 포함해 실패 14건 |
| `tweaks.json` 사본에서 `battle_xp_pct` 이름에 한글 12자 | `항목 라벨 왼쪽 끝이 영역 안` 실패(왼쪽 끝 -17.0). 소제목 자리 단정도 함께 실패 |
| 소굴 훅에서 칸 8 조건을 뺌(지시서 밖에서 더 본 것) | `MISC-T03`의 칸 8 = 0 사례 둘이 실패 |

## 3. 번호와 레코드

- 새 레코드 없음. 새 전역 변수 없음(쓴 채움 칸 0). 새 슬롯 없음.
- `ptw_tick`이 새로 쓰는 지역 변수: `:l19`(나눠 넣는 횟수), `:l20`(조각).
- 세이브 호환: `build\final2\base`의 8~10b단계와 16b단계 출력에 이어 나머지 단계(11~23)를 새로 만든 끝 모듈(`build\final2\u1_CMP_MISC\chain\module`, 만든 스크립트 `u1_CMP_MISC\mini.py`)을 `build\er2\module`과 견줬다.
  - 이름 목록 19종(전역 변수 3215, 병종 3385, 아이템 2835, 세력 76, 부대 틀 312, 메뉴 402, 스크립트 1420, 빠른 문자열 7459, 화면 145 등)이 수와 순서까지 모두 같다.
  - 줄 수가 달라진 txt는 없다. 이 단위 때문에 달라진 줄은 `menus.txt`의 `menu_bandit_lair` 1줄과 `scripts.txt`의 `ptw_tick` 1줄이다. 나머지 다른 줄(스크립트 11, 빠른 문자열 3, 화면 1, 전투 틀 46)은 단위 X의 보고서 3절과 같은 목록이다.
  - 8~10b단계는 이 단위의 변경으로 출력이 바뀌지 않는다(10단계를 새로 돌려 txt 34개가 `build\final2\base\10_features`와 같음을 확인. 번역 csv는 이 입력에 없어 만들어지지 않았고, 시험 F의 9절이 본다). 16b단계(메시)는 게임 `Resource` 폴더를 읽어야 해서 기준 출력을 썼다(입력 `meshes.txt`가 같음을 확인).

## 4. 시험

| 시험 | 입력 | 결과 |
| --- | --- | --- |
| `test_camp_menu.py` | `base\base20` | 통과, 실패 0 |
| `test_ptw_tweaks.py` | `base\10_features` | 통과, 실패 0 |
| `test_uis.py` | `base\11_tweaks` | 통과, 실패 0(297초) |
| `test_port_features.py` 전수 판 | `base\09_pctf` | 통과, 실패 0(336초) |
| `test_port_features.py --quick` | `base\09_pctf` | 통과, 실패 0(178초) |
| `test_camp_menu.py` | 새 체인 `chain\base20` | 통과 |
| `test_uis.py` | 새 체인 `chain\11_tweaks` | 통과 |
| `test_qualis_stack.py`(같은 `menu_bandit_lair` 머리 앞에 끼우는 15단계) | 새 체인 `chain\base14` | 통과 |
| `test_rtc.py`(표식 훅이 든 사상자 집계 스크립트를 고치는 19단계) | 새 체인 `chain\base18` | 실패 0건 |
| `validate.py` | 새 체인 `chain\module` | 오류 0, 경고 0 |

이 시험들은 단정 수를 찍지 않는다. 고치기 전 기준(로그 `u1_CMP_MISC\log0`): `test_camp_menu`·`test_ptw_tweaks`·`test_uis`는 통과, `test_port_features --quick`은 실패 1건(`MISC-T01`의 증거와 같다). 고친 뒤 로그는 `u1_CMP_MISC\log1`이다.

## 5. 게임에서 볼 것

- `MISC-G11`(`MISC-T01`): 지도에서 싸우는 두 부대에 접근해 합류 메뉴의 두 부대 이름이 돕는 쪽·맞서는 쪽 자리에 맞게 나오는지. `MISC-G10`은 수정 전 통과라 다시 볼 필요 없음.
- `MISC-G12`(`MISC-C01`): 전투 경험치 %를 2000으로 두고 큰 전투 한 번 뒤 한 시간을 보내 플레이어 경험치 증가분이 계산값과 같은지(30,000에서 잘리지 않음). 한도 30,000은 병종 공방 병종으로 잰 값이므로 영웅에서도 같은지는 이 시나리오로 확인한다. 같은 전투 뒤 병사 스택의 승급 가능 수도 적어 둔다(`party_add_xp_to_stack`에 한 번 한도가 있는지 판정할 자료).
- `MISC-G13`(`MISC-C02`): 전투 300%·전투 외 100%로 두고 소굴 전투 뒤 한 시간의 경험치 변화가 전투 배율(대상별 %와 곱)인지. 소굴을 열고 공격하지 않고 떠난 뒤의 한 시간은 전투 외 배율인지도 함께.

## 6. 새로 본 것

항목 밖의 새 결함 후보는 없다.

- 소굴 칸 8(`MISC-C02`의 조건)이 남아 다음 방문에서 표식이 잘못 서지는 않는지 따로 봤다. 공격을 고르면 1(`mno_continue_1`), 이기면 2(전투 틀), 지고 나오는 선택지(`mno_leave_defeat`)가 0으로 되돌린다. 문제 없음.

뒤 단위가 알아야 할 것:

- BLD(`BLD-T02`): `test_port_features.py --quick`은 이제 `exit=0`이다. 이 세션에서 다른 시험 둘과 함께 돌려 178초 걸렸다. 전수 판 336초. `HANDOFF.md`의 pandol 이식 행은 '기준' 칸만 실측값으로 바꿨고 묶음 서술은 적지 않았다.
- BLD(`BLD-T03`): `test_camp_menu.py`의 기본 입력 줄(`fin32\module`)과 머리말의 실행 줄은 그대로 두었다. 시험 함수 `camp_opts`가 더해져 줄이 밀렸다.
- `port_features.fix_ko_terms`는 네 번째 인자로 표 이름을 받는다.
- 지시서 2의 같은 단위: `test_ptw_tweaks.py`의 `fresh()` 기본값이 출처 배율 100·100이고, `audit5()` 안에 도적 소굴 칸 8의 대역 `lair(v8)`이 있다. 라벨을 늘리면 `항목 라벨 왼쪽 끝이 영역 안`이 잡는다(`battle_xp_pct`의 왼쪽 끝은 지시서의 계산으로 104.5).

## 7. 하지 않은 것

- 전체 빌드와 전체 시험 묶음(`runall.sh`): 이 세션의 범위 밖(마지막 단위 세션).
- 게임 실행·설치·푸시·PR: 범위 밖. 5절은 게임에서 확인하지 않았다.
- 모드 선택지가 하나도 없는 조합(`-NoPctf -NoUis -NoQualisStack -NoOso` + 빈 기능 목록)의 전체 빌드: 돌리지 않았다. 만든 입력으로 21단계만 확인했다.
- `docs/final2/work/`의 시나리오·원장 줄(검수 세션 몫): 이 단위에서 사실이 달라진 줄은 `SCENARIOS.md`의 시험 자리 표 둘(`MISC-L01·MISC-L02`의 `test_ptw_tweaks.py:472~478`은 줄이 밀렸고, `MISC-L08`의 '없음'은 이제 `test_port_features.py` 9절)과 `LEDGER.md`의 `MISC-L01`(전투 표식이 서는 곳에 도적 소굴 메뉴, 곱의 범위 1~40000%)이다.

## 출처

- `docs/final2/fix/FIX_COMMON.md`, `docs/final2/fix/FIX_ORDER_1.md`, `docs/final2/fix/unit/CMP_MISC.md`, `docs/final2/fix/FIX_REPORT_1_X.md`(저장소 안 문서)
- 시험 로그와 확인 빌드: `build\final2\u1_CMP_MISC\`(git 제외)
