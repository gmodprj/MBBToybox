# 수정 보고서 DOCS3: 단위 X·BLD의 문서 정정(지시서 3)

Dec 12, 2026 · @claude

`unit/X.md` 3절의 1항목과 `unit/BLD.md` 3절의 13항목, 모두 14항목을 다뤘다. 7항목은 끝났고, 4항목은 다른 단위가 끝나야 정해지는 값만 남겼다. 코드 동작은 바꾸지 않았다.

| 항목 | 값 |
| --- | --- |
| 모델·추론 단계 | Claude Opus 5.5(`claude-opus-5-5`), high(앱의 세션 정보로 확인) |
| 브랜치 | `claude/final2-docs3-77483b`(앱이 만든 작업 폴더) |
| 작업 폴더 | `E:\Toybox's\MBB Toybox\.claude\worktrees\final2-docs3-77483b` |
| 시작 커밋 | `85ba37a` |
| 수정 커밋 | X `8a7280b`, BLD `d7c87ac` |
| 끝 커밋 | 이 보고서를 더한 커밋(수정 커밋 바로 다음) |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈. 작업 폴더의 코드(지시서 1의 X·CMP_MISC·BLD·RTC·SAI까지)와 `build\final2\u1_BLD\B`·`u1_SAI\B`, 2026-12-12 |

## 1. 요약

- 고침 7: `X-D01`, `BLD-D03`, `BLD-D04`, `BLD-D06`, `BLD-D09`, `BLD-D10`, `BLD-D12`.
- 일부 고침, 나머지 `통합 대기` 4: `BLD-D01`, `BLD-D05`, `BLD-D08`, `BLD-D13`.
- 전부 `통합 대기` 2: `BLD-D07`, `BLD-D02`(원래 확인만 하는 항목).
- 수정 세션 몫이 없음 1: `BLD-D11`(검수 세션).
- `NEEDS_CONTEXT` 0.

## 2. 항목별 결과

통과 조건은 작업 폴더에서 고치기 전과 뒤에 모두 돌렸다.

| ID | 상태 | 고친 파일 | 통과 조건(전 → 뒤) |
| --- | --- | --- | --- |
| `X-D01` | 고침 | `HANDOFF.md`, `docs/omcs/OMCS_04_BASE.md`, `tools/wbmerge/oso_const.py`(주석) | `903~905`: 세 파일 0 → 각 1. `파티 슬롯 900~902`: 1 → 0. 661 원문: 1 유지 |
| `BLD-D01` | 일부 고침 | `README.md` | 옛 값 8줄 → 3줄(남은 셋은 단계 범위). `docs/nfr` 0 → 1. `1~24` 0 → 0(통합 대기) |
| `BLD-D02` | 통합 대기 | 없음 | `903~905` 1(참). 나머지 셋은 거짓: `PCTF2-N02-D`가 이 브랜치에 없다 |
| `BLD-D03` | 고침 | `tools/wbmerge/README.md` | `묶음 밖 시험` 0 → 1, 소절에 `CommonRes`·`pre8` 있음 |
| `BLD-D04` | 고침 | `CLAUDE.md`, `README.md` | `자체 모드 12개` 1 → 0, `모드 10개` 2 → 0 |
| `BLD-D05` | 일부 고침 | `tools/wbmerge/README.md`, `docs/FEATURES.md`, `README.md` | `55건\|56건` 각 1 → 0, `기준 56건` 1 → 0, `EXPECT.가 기준` 0 → 1. 81행의 `9~19단계`만 남음 |
| `BLD-D06` | 고침 | `tools/wbmerge/README.md`, `tools/build_complete.ps1`(주석) | `부대 틀 52` 각 1 → 0 |
| `BLD-D07` | 통합 대기 | 없음 | 그대로(`약 1분)` 1, `약 2분` 1, `약 80초` 1, `9~24단계` 0) |
| `BLD-D08` | 일부 고침 | `games/mount-blade-warband.md` | `마지막 갱신: 2026-12-05` 1 → 0. `HANDOFF.md`의 두 조건은 그대로 1 |
| `BLD-D09` | 고침 | `latefix.py`·`build_complete.ps1`(주석), `tools/wbmerge/README.md` | `15~18단계` 1 → 0, `15~19단계` 각 1 → 0 |
| `BLD-D10` | 고침 | `HANDOFF.md`, `docs/FEATURES.md`, `docs/TROUBLESHOOTING.md`, `games/mount-blade-warband.md` | `39c29cd` 네 파일 각 1 → 0줄 |
| `BLD-D11` | 검수 세션 몫 | 없음 | 수정 세션의 통과 조건 없음 |
| `BLD-D12` | 고침 | `HANDOFF.md`, `docs/TROUBLESHOOTING.md` | 1 → 0, 1 → 0, `옛 시험 기본 입력` 0 → 1 |
| `BLD-D13` | 일부 고침 | `tools/wbmerge/README.md` | 네 스위치 0 → 5줄. 소절의 `24단계`는 통합 대기 |

지시와 다르게 쓴 것 넷. 모두 확인한 값이 지시의 글과 달라서다.

- `X-D01`: 덧붙임의 '661은 원본 모듈의 상수 파티 슬롯 최대다'를 '661은 자체 모드를 더하기 전 통합 모듈(4b단계 병합 결과)의 상수 파티 슬롯 최대다'로 적었다. 워크숍 원본의 최대는 349이고, `build\txt`와 `base\09_pctf`의 최대가 661이다(`tmp_X\pslots.py`로 셈).
- `BLD-D01`: `docs/sai/`에는 `README.md`가 없어 '`docs/sai/`는 `SAI_00_START.md`부터'를 함께 적었다.
- `BLD-D13`: `-NoOso`의 16단계에 '(16b 포함)'을 붙였다(`build_complete.ps1`에서 16b가 같은 조건 안에 있다).
- `BLD-D03`: 절차로 통과한 날을 2026-12-11로 적었다(`extra_log\summary2.txt`의 시각). 출력 폴더는 `Modules` 밖이어야 한다는 줄을 더했다(두 이식 도구의 검사).

적은 사실의 근거.

| 사실 | 확인 |
| --- | --- |
| 파티 슬롯 790~792, 900~905의 쓰임 | `dfes_data.py:9~10`, `omcs_core.py:18`, `omcs_growth.py:13`·`:131`, `oso_const.py:247`, `dpl_data.py:56~57`. `u1_SAI\B\module`에서 그 번호가 모두 상수로 쓰이고 최대는 905 |
| 부대 틀 78 | `u1_SAI\B\module\party_templates.txt`의 `pt_nfr` 78줄, `nfr_data.PT_KIND` 6종 |
| Tweaks 설정 45개 | `tweaks.json`의 `settings` 45, `tweaks_selected.txt` 45줄 |
| 14단계 뒤에 변수를 더하는 단계 | `u1_BLD\B`의 변수 수: `base14` 1775 → … → `base20` 3012 → `base21` 3012 → `base22` 3129 → `module` 3215. 표식은 늘 1774번. 21단계만 그대로 |
| 스위치 열둘과 빠지는 단계 | `build_complete.ps1`의 조건 줄을 풀어 문서 표와 견줌. 모두 같음 |
| 커밋 `1c5c26d` | `develop`·`main`에 있음. `39c29cd`는 어느 브랜치에도 없고 트리(`02b17ac…`)와 제목이 같음 |
| 자체 모드 13개 | `docs/FEATURES.md` 3~11절 9개 + 15~18절 4개 |

## 3. 통합 대기

합친 뒤 아래대로 고치면 된다. 줄 번호는 이 브랜치의 끝 기준이다.

| ID | 기다리는 것 | 자리 | 지금 | 바꿀 글 |
| --- | --- | --- | --- | --- |
| `BLD-D01` | CMP_MISC `U17`·`U18`의 24단계 | `README.md:50` | `전체 빌드(1~19단계)` | `전체 빌드(1~24단계)` |
| `BLD-D01` | 같음 | `README.md:52` | `10~19단계 생성기·시험` | `10~24단계 생성기·시험` |
| `BLD-D01` | 같음 | `README.md:67` | `8~19단계만` | `8·8b~24단계만` |
| `BLD-D01` | 같음 | `README.md:27`(23행) 다음 | 줄 없음 | 24단계 행. `tools/wbmerge/README.md`의 24단계 줄(`U17`이 더함)을 줄여 쓰고 '(모드로 세지 않음)' |
| `BLD-D01`·`D04` | 같음 | `README.md:36` | `8b 화면 아이콘과 21단계 야영 메뉴 정리는` | `8b 화면 아이콘, 21단계 야영 메뉴 정리, 24단계 메뉴 묶기는` |
| `BLD-D05` | 같음 | `tools/wbmerge/README.md:81` | `생성기 단계(9~19단계)` | `생성기 단계(9~24단계)` |
| `BLD-D13` | 같음 | `tools/wbmerge/README.md:130` | `21단계(야영 메뉴 정리)는 스위치 없이` | `21단계(야영 메뉴 정리)와 24단계(메뉴 묶기)는 스위치 없이` |
| `BLD-D07` | 24단계가 든 체인을 한 번 돌려 잰 시간 | `chain.py:1`, `tools/wbmerge/README.md:33`, `HANDOFF.md:43` | `약 1분`, `약 2분`, `약 80초` | 단위 파일의 글대로, 잰 시간은 30초 단위로 올림 |
| `BLD-D08` | 모든 단위가 든 끝 체인 출력 | `HANDOFF.md:15`(일곱 수), `:219`(`설치본 3,242개`) | `fin34` 기준 수 | 단위 파일의 `load_names` 명령으로 센 수 |
| `BLD-D02` | PCTF2 `PCTF2-N02-D` | `HANDOFF.md:220`, `docs/pctf-unsupported-features-plan.md:29` | `PCTF 16350(E_FROM)까지(빈 슬롯은 16351부터)`, `16351~` | 고칠 글 없음. 합친 뒤 통과 조건 넷을 다시 본다 |

합칠 때 같은 줄에서 충돌할 수 있는 곳.

| 줄 | 이 브랜치가 바꾼 구절 | 다른 단위가 바꿀 구절 |
| --- | --- | --- |
| `HANDOFF.md:220` | 파티 슬롯 구절 | PCTF 슬롯 구절(`PCTF2-N02-D`) |
| `docs/FEATURES.md:217` | 커밋 해시 | 승급 버튼 설명(`V080`·`R2-C27`) |

두 쪽의 구절을 모두 남기면 된다.

## 4. 번호와 레코드

새 레코드·전역 변수·슬롯 없음. `oso_const.py`와 `latefix.py`는 주석과 머리말을 뺀 구문이 시작 커밋과 같고, `build_complete.ps1`은 주석 두 줄(26·317행)만 다르다. 생성 결과가 달라질 것이 없어 체인은 다시 만들지 않았다.

## 5. 시험

| 시험 | 결과 |
| --- | --- |
| `test_build_tools.py`(고치기 전·뒤) | 둘 다 통과 |
| 바꾼 문서 8개와 파이썬·PowerShell 3개의 줄 끝 | CRLF 유지 |

## 6. 게임에서 볼 것

없음(14항목 모두 `게임 확인: 없음`).

## 7. 새로 본 것

- 지시서의 틀린 사실: `unit/X.md` `X-D01`의 '661은 원본의 최대'. 위 2절대로 4b단계 병합 결과의 최대다.
- `docs/FEATURES.md:232`의 끝 구절 '결과는 `docs/final/COMPLETION.md`'는 1차 검수의 결과를 가리킨다. 항목에 없어 두었다. 최종 묶음 결과를 적을 때 함께 보면 된다.

## 8. 하지 않은 것

- `BLD-D02`: `PCTF2-N02-D`가 적용되지 않았다. 그 줄의 지금 글은 3절 표에 있다.
- `BLD-D11`: 검수 세션 몫.
- 묶음 밖 시험의 절차(`BLD-D03`)는 다시 돌리지 않았다. 도구의 인자와 검사 줄, 2026-12-11의 스크립트와 결과 기록을 읽어 적었다.
- 전체 빌드, 전체 시험 묶음, 게임 실행, 설치, 병합, 푸시: 범위 밖.

## 출처

- `docs/final2/fix/FIX_COMMON.md`, `FIX_ORDER_3.md`, `unit/X.md`, `unit/BLD.md`, `FIX_REPORT_1_*.md`(저장소 안 문서)
- `build\final2\g5\WT_BRIEF.md`, `build\final2\run_extra.ps1`·`run_extra2.ps1`, `build\final2\extra_log\`(git 제외)
