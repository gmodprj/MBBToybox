# 수정 보고서 CMP23: 야영·도시 메뉴, 전체 아이템 상점, 설정 화면 이름 (지시서 2·3의 CMP_MISC)

Dec 12, 2026 · @claude

수정 지시서 2의 단위 CMP_MISC(`unit/CMP_MISC.md` 2절)에서 `V057`을 뺀 6항목과 지시서 3의 3항목(같은 파일 3절)을 모두 고쳤다. `V057`은 `통합 대기`다. 전체 빌드와 전체 시험 묶음은 검수 세션의 몫이라 돌리지 않았다.

| 항목 | 값 |
| --- | --- |
| 모델·추론 단계 | Claude Opus 5.5(`claude-opus-5-5`), high(앱의 세션 정보로 확인) |
| 브랜치 | `claude/final2-cmp23-8a9cec`(앱이 만든 작업 폴더의 브랜치. 푸시하지 않음) |
| 시작 커밋 | `85ba37a`(단위 SAI 보고서) |
| 2절 커밋 | `bdbfd5350004757c69415307c17694ce65c27a9c` |
| 3절 커밋 | `8e00ace80fb084623c2c0ff007eaba40738021c5` |
| 끝 커밋 | 이 보고서를 더한 커밋(3절 커밋 바로 다음) |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈, 기준 빌드 `build\er2`, 단계 입력 `build\final2\u1_BLD\B`·`u1_RTC\B`·`u1_SAI\B`, 2026-12-12 |

## 1. 요약

- 고침 9(2절 6, 3절 3) / `NEEDS_CONTEXT` 0 / `통합 대기` 1(`V057`).
- 새 빌드 24단계 `tools/wbmerge/menu_group.py`가 생겼다. 새 메뉴 둘(`menu_town_mods`, `menu_camp_view`)은 목록 맨 끝에 있다. 새 전역 변수·슬롯은 0이다.
- `runall.sh`의 `EXPECT`를 62 → 63으로 1 올렸다. 지시서의 '63 → 64'는 OSO2가 합쳐진 뒤의 값이다. 합칠 때 맞춘다.

### 통합 대기

| 자리 | 기다리는 것 | 그 뒤 할 일 |
| --- | --- | --- |
| `V057` | PCTF2(같은 자리를 먼저 고친다) | `unit/CMP_MISC.md`의 `V057`을 그대로 한다. 이 단위에서는 `camp_menu.py`와 `test_camp_menu.py`를 건드리지 않았다 |
| `EXPECT` | OSO2(함께 1 올린다) | 두 브랜치를 합친 뒤 시험 수에 맞게 64로 |
| 묶음 줄의 조건 | DPL `R2-WB03`·`R2-WB24`(기부 줄 조건) | 코드에서 할 일은 없다(조건을 입력에서 읽어 이어 붙인다). 합친 체인에서 `test_menu_group.py`를 다시 돌려 확인만 한다 |

고칠 것은 아니지만 합친 뒤 다시 볼 문서 값: 전체 묶음의 시험 건수를 적은 줄(BLD 문서 항목 몫이라 고치지 않음).

## 2. 항목별 결과

로그는 `build\final2\w\CMP23\`(git 제외)에 있다. `log0`은 고치기 전, `log1`은 고친 뒤, `log2`는 이어 만든 새 체인(`B\`)의 결과다.

명령(저장소 폴더 기준, `B1` = `build\final2\u1_BLD\B`, `N` = `build\final2\w\CMP23\B`):

- P: `py -I -X utf8 tools\wbmerge\test_ptw_tweaks.py B1\base10b < /dev/null`
- F: `py -I -X utf8 tools\wbmerge\test_port_features.py B1\09_pctf --quick < /dev/null`
- U: `py -I -X utf8 tools\wbmerge\test_uis.py B1\base11 < /dev/null`
- G: `py -I -X utf8 tools\wbmerge\test_menu_group.py N\base23 < /dev/null`
- T: `py -I -X utf8 tools\wbmerge\test_build_tools.py < /dev/null`

### 2-1. 지시서 2 (커밋 `bdbfd53`)

| ID | 상태 | 고친 파일 | 통과 조건 | 고치기 전 | 고친 뒤 |
| --- | --- | --- | --- | --- | --- |
| `V097` | 고침 | `ptw_tweaks.py`, `test_ptw_tweaks.py`, `docs/pendor-tweaks-design.md` | P: `기본값 버튼의 이름` | 실패 1건(`기본값으로`) | 통과, `exit=0` |
| `U15` | 고침 | `pf_settings.py`, `test_port_features.py`, 주석(`ptw_tweaks.py`·`oso_const.py`·`oso_patch.py`·`sai_patch.py`·`test_ptw_tweaks.py`·`test_sai.py`), 문서 7줄 | 10단계 `quick_strings.txt`의 `grep -c` 둘, 저장소 `git grep`(지시서의 식), F: 두 문구 단정 | 0과 2 | 1과 0, `git grep` 0건, F 통과 |
| `U19-다` | 고침 | `uis_patch.py`, `test_uis.py` | U: 3절의 더한 단정 | 실패(대상 2,776, 값 1 아이템이 남음, 돌 이름이 없어도 멈추지 않음) | 통과. 대상 2,770, 한손 214, 방패 215, 무역품 47, 책과 기타 26, 투척과 총기 76 |
| `R2-WC18` | 고침 | `uis_patch.py`, `test_uis.py`, `docs/uis-design.md` | U: 분류·범위·이름 찾기·검색 지우기 뒤 선택 비움, 쪽 넘김 둘은 남음 | 실패 | 통과 |
| `U17` | 고침 | 새 `menu_group.py`·`test_menu_group.py`, `build_complete.ps1`, `chain.py`, `runall.sh`, `test_build_tools.py`, 문서 | G: 1~4절, T: 24단계가 조건 없이 한 번 | 시험 없음, 끝 모듈에 새 메뉴 0개. 시험을 먼저 더한 T는 실패 1건 | 통과. `menu_town_mods`·`menu_camp_view`가 끝 두 자리, `떠난다` 바로 앞이 묶음 줄 |
| `U18` | 고침 | 위와 같음 | G: 5절 | 위와 같음 | 통과. `menu_camp_mods` 11줄 → 9줄 |

U의 고치기 전 실패 기록 39줄에는 개수가 바뀌어 따라온 단정(쪽 수, 칸 수)이 섞여 있다.

`U15`의 새 단정은 '고치기 전 실패'를 F로 직접 보지 못했다. F의 고치기 전 실행이 다른 까닭(6절의 번역 csv)으로 3건 실패했기 때문이다. 대신 10단계 출력의 `grep -c`로 앞뒤를 봤다.

지시와 다르게 하거나 더한 것:

- `U19-다`: 지시서의 단정에 더해, 생성된 스크립트 `uis_match`를 돌려 값 1 아이템 가운데 돌만 남는지도 본다(빼는 목록만 보면 구간 계산이 틀려도 지나간다).
- `U17`·`U18`: 시험을 둘 더했다. `떠난다` 앞에 다른 줄이 낀 입력과, 앞 단계가 조건을 바꾼 입력에서 묶음 줄이 따라가는지.
- `U17`: `test_build_tools.py`에 24단계 검사를 따로 두지 않고 21단계 검사와 한 고리로 묶었다(보는 것은 같다).

변이 확인(저장소에 남기지 않음. `menu_group.py` 사본): 마지막 조건을 뺌, `else_try_begin`을 없앰, 돌아가는 곳을 바꾸지 않음, 지역 변수 번호가 겹침, 묶음 줄을 첫 줄 자리에 둠, 새 메뉴 순서를 바꿈. 여섯 모두 G가 실패로 잡는다. 다섯째(첫 줄 자리)는 처음에 살아남아 위의 '낀 줄' 시험을 더한 뒤 잡혔다.

### 2-2. 지시서 3 (커밋 `8e00ace`)

| ID | 상태 | 고친 파일 | 통과 조건 | 고치기 전 | 고친 뒤 |
| --- | --- | --- | --- | --- | --- |
| `CMP-D01` | 고침 | `docs/FEATURES.md`, `docs/qualis-stack-design.md`, `docs/uis-design.md`, `docs/dpl/README.md`, `tools/pctf/trees/README.md`, `uis_patch.py`(머리말 한 줄) | 지시서의 `git grep` | 8건 | 1건(`docs/uis-design.md:357`, 기록 줄. 지시서의 예고대로) |
| `MISC-D01` | 고침 | `docs/uis-design.md`, `docs/FEATURES.md`, `HANDOFF.md` | 지시서의 `grep` | 5건 | 1건(`docs/uis-design.md:308`, 기록 줄) |
| `MISC-C04` | 고침 | `games/mount-blade-warband.md`, `docs/uis-design.md` | `grep -n "재고 판매\|sell_pct" games/mount-blade-warband.md` | 0건 | 1건(150행) |

`MISC-D01`의 수는 고친 12단계 출력으로 다시 센 값이다(U의 로그). `uis_patch.py`의 머리말을 고친 뒤 12단계를 다시 돌려 txt 34개가 고치기 전 출력과 바이트 단위로 같음을 확인했다.

## 3. 번호와 레코드

- 새 메뉴 2: `menu_town_mods`(402번), `menu_camp_view`(403번). 메뉴 402 → 404개이고 앞의 402개는 이름과 순서가 그대로다. 번호는 기준 전체 빌드의 값이며, 단계 스위치로 일부를 뺀 빌드에서는 다르다.
- 새 선택지: `mno_town_mods_open`·`mno_town_mods_back`, `mno_camp_view_open`·`mno_camp_view_back`.
- 새 전역 변수 0, 새 슬롯 0, 새 스크립트·화면·빠른 문자열 0. 채움 칸은 쓰지 않았다.
- 세이브 호환: 이어 만든 끝 모듈 `N\module`을 `build\er2\module`과 견줬다. 병종 3385, 아이템 2835, 세력 76, 부대 틀 312, 전역 변수 3215 등은 수가 같다. 전역 변수의 이름 차이 3개(2997번부터)와 스크립트 +1, 빠른 문자열 +2는 앞 단위 RTC의 변경이다.
- 직전 단위의 끝 모듈(`build\final2\u1_SAI\B\module`)과 다른 것은 넷뿐이다: `menus.txt`(`menu_town`·`menu_camp_mods`, 개수, 새 메뉴 둘), `presentations.txt` 1줄(상점 이벤트), `quick_strings.txt` 3줄(`pf_title`·`pf_open`·`ptw_reset`), `scripts.txt` 1줄(`uis_match`).
- 앞으로 메뉴를 더하는 작업은 24단계의 두 메뉴 뒤에 붙인다. 앞 단계에서 더하면 이 두 메뉴의 번호가 밀린다(`menu_group.py` 머리말에 적음).

## 4. 시험

| 시험 | 입력 | 결과 |
| --- | --- | --- |
| `test_ptw_tweaks.py` | `u1_BLD\B\base10b` | 통과 |
| `test_port_features.py --quick` | `u1_BLD\B\09_pctf` | 통과(번역 csv 사본을 두고 돌림. 6절) |
| `test_uis.py` | `u1_BLD\B\base11` | 통과 |
| `test_camp_menu.py` | `u1_RTC\B\base20` | 통과 |
| `test_menu_group.py` | 새 체인 `base23` | 통과. 인자 없이 돌리면 사용법 한 줄을 찍고 `exit=1` |
| `test_build_tools.py` | 없음 | 통과(인자 없는 직접 실행 36개) |
| `mini_chain.py --from 8` | 작업 폴더의 코드 | 24단계까지 성공, `validate 통과` |

새 체인(`N`)에서 8단계 뒤의 시험을 하나씩 돌린 결과:

| 시험 | 입력 | 결과 | 걸린 시간(초) |
| --- | --- | --- | --- |
| `test_ptw_tweaks.py` | `base10b` | 통과 | 29 |
| `test_uis.py` | `base11` | 통과 | 568 |
| `test_latefix.py` | `base12` | 통과 | 5 |
| `test_qualis_stack.py` | `base14` | 통과 | 23 |
| `test_oso.py` | `base15` | 통과 | 136 |
| `test_omcs.py` | `base16` | 통과 | 88 |
| `test_dfes.py` | `base17` | 통과. 변이 134개 가운데 못 잡은 것 4개(단위 BLD의 로그와 같은 넷) | 1461 |
| `test_rtc.py` | `base18` | 실패 0건 | 109 |
| `test_dpl.py` | `base19` | 통과 | 80 |
| `test_camp_menu.py` | `base20` | 통과 | 7 |
| `test_sai.py` | `base21` | 실패 0건 | 61 |
| `test_nfr.py` | `base22` | 통과 | 16 |
| `test_menu_group.py` | `base23` | 통과 | 15 |
| `test_ui_icons.py` | `module` | 통과 | 1 |
| `test_build_tools.py` | 없음 | 통과 | 20 |

시간은 다른 세션의 시험과 함께 돈 값이라 기준으로 쓰지 않는다.

## 5. 게임에서 볼 것

게임에서는 아무것도 확인하지 않았다.

- `MISC-S01`(`V097`): 야영 → 모드 설정 → `Pendor Tweaks` 화면 아래 왼쪽 버튼이 붉은 글자 `기본값`, 오른쪽 `완료`.
- `SAI-S03` 캡처 자리(`U15`): 모드 설정 화면 아래 줄 왼쪽 버튼이 `Pendor 기능`(글자가 줄지 않음), 누르면 제목 `Pendor 기능 설정`, `완료`로 모드 설정 화면에 돌아옴.
- `MISC-S03`(`U19-다`): `전체 아이템 상점`의 `전체` 2770개, `무역품` 47개(2쪽에 값 1인 칸 없음, `보급 마차` 500은 그대로), `책과 기타` 26개, `투척과 총기` 76개(값 1인 돌이 그대로 있음).
- `MISC-S03`(`R2-WC18`): 칸을 골라 오른쪽에 구매 칸이 뜬 상태에서 분류를 바꾸면 오른쪽이 안내 글로 돌아가고 `구매` 버튼이 없다. 같은 분류에서 `다음`을 누르면 고른 것이 남는다.
- `X-G05`(`U17`): 도시 메뉴의 줄 수와 `떠난다`의 자리를 두 곳에서 캡처. 자기 소유 도시는 10줄이고 휠을 한 칸 내리면 `떠난다`가 보인다(U21로 받아들인 상태). 남의 도시는 9줄 이하로 스크롤 없이 보인다. 묶음 줄 → `쿠알리스 보석 꺼내기`를 열고 닫으면 하위 메뉴, `주민에게 기부한다`는 알림 뒤 하위 메뉴에 머묾, `돌아간다.` → 도시 메뉴. 중립 국가의 도시에서 `<나라> 병영`을 열고 닫으면 하위 메뉴. 주머니 0개·관계 음수·중립 국가 아님인 도시에서는 묶음 줄이 없다.
- `CMP-G01`(`U18`): 세 보기 기능(`Pendor 기능 설정`에서 켬)과 기사단 군사 지휘·쿠알리스 주머니 조건을 다 켠 세이브에서 `모드 기능` 메뉴가 9줄이고 스크롤 없이 `행동 메뉴로 돌아간다.`가 보인다. 묶음 줄 → `소지품 정렬`(메뉴에 머묾)·`세력 관계 보기`(닫으면 하위 메뉴)·`부대 정렬` → `모드 기능으로 돌아간다.` → `모드 기능` 메뉴. 셋을 다 끄면 묶음 줄이 없다.
- `MISC-G07`(`MISC-D01`): 위 `MISC-S03`에서 수를 함께 본다.
- `MISC-G14`(`MISC-C04`): 보급 마차 1개를 창고에 넣고 `재고`의 `기타`에서 팔 수 있는 것에 드는지, 판매 확인 창의 금액이 설정 비율대로인지(기본 20%면 100).

## 6. 새로 본 것

고치지 않았다(항목 밖).

- `tools/build_complete.ps1` 14행의 12단계 설명이 아직 `캠프 → 행동 → 전체 아이템 상점`이다. `CMP-D01`의 파일 목록에 없다.
- `HANDOFF.md` 2절 2항의 체인 출력 폴더 목록에 `base23`·`24_group`이 없다(BLD의 `BLD-D07`이 고치는 줄).
- `docs/nfr/`의 도시 병영 여는 곳은 24단계 뒤로 한 단계 깊어졌다. `U17`의 문서 목록 밖이다.
- `test_port_features.py`는 `build\pandol_overlay\files\languages\en`의 번역 csv가 있어야 통과한다. `build\`는 추적하지 않으므로 새 작업 폴더에서는 `번역 csv 입력 없음` 3건으로 실패한다. 이번에는 csv를 작업 폴더의 `build\`에 잠깐 복사해 돌리고 사본을 지웠다(연결 폴더는 만들지 않음).

## 7. 하지 않은 것

- `V057`: `통합 대기`(1절).
- 전체 빌드(`build_complete.ps1`)와 전체 시험 묶음(`runall.sh`): 검수 세션 몫. 24단계는 `mini_chain.py`와 `test_build_tools.py`로만 확인했다.
- 게임 실행·설치·병합·푸시·PR: 범위 밖.
- `docs/final2/work/`의 시나리오·원장 줄(검수 세션 몫). 이 단위로 사실이 달라진 줄:
  - `SCENARIOS.md`: `CMP-G01`의 기대 '모드 기능 최대 11줄' → 9줄. `CMP-G02`의 `소지품 정렬`·`세력 관계 보기`·`부대 정렬`은 `정렬과 보기 기능을 연다.` 아래이고 닫으면 그 하위 메뉴. `MISC-G14`의 기대 '일괄 판매 대상에 들지 않음(또는 설계에 적힌 값)' → 대상에 들고 100 디나르(`MISC-C04`로 문서에 적음).
  - `LEDGER.md`: `CMP-L03`(모드 기능 메뉴의 구성), `CMP-L06`(보기 기능 셋과 도시 쪽 줄의 여는 곳).

## 출처

- `docs/final2/fix/FIX_COMMON.md`, `docs/final2/fix/FIX_ORDER_2.md`, `docs/final2/fix/FIX_ORDER_3.md`, `docs/final2/fix/unit/CMP_MISC.md`, `docs/final2/fix/FIX_REPORT_1_CMP_MISC.md`(저장소 안 문서)
- 시험 로그와 이어 만든 체인: `build\final2\w\CMP23\`(git 제외)
