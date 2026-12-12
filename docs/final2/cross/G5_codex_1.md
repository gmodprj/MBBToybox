# G5 수정 결과 검토 — X(단위 사이 맞물림), CMP_MISC(야영·도시 메뉴, Pendor Tweaks, 상점, 보석 주머니), BLD(빌드 체인·시험 묶음·저장소 문서)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 어떤 상황에서 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CMP_MISC·`V057`(`CMP-U01`) | C 합침 | 하 | `repo/tools/pctf/pctf_const.py:385`, `repo/tools/pctf/core_patch.py:323`, `repo/tools/pctf/pctf_screens.py:480`, `repo/docs/ui/03-layout-spec.md:9`, `repo/docs/ui/04-interaction-contracts.md:23`, `repo/docs/ui/08-implementation-tracking.md:91`, `repo/docs/oso/OSO_10_UI_UX.md:54` | 최종 코드는 PCTF 메인 복귀 버튼을 `뒤로`로 표시하고 `menu_pctf_main`으로 보낸다. 그러나 문서 네 곳은 지금 이름을 `야영 메뉴로`, 목적지를 야영 메뉴라고 적는다. V057 적용 뒤의 화면 계약과 문서가 서로 다르다. | 네 문서의 현재 동작 설명을 `뒤로` 및 `menu_pctf_main` 복귀로 고친다. 21단계 뒤에는 `menu_pctf_main`의 복귀가 `menu_camp_mods`로 바뀐다는 사실도 함께 적는다. |
| 2 | CMP_MISC·`U17`, BLD·`BLD-D07` | C 합침 | 하 | `repo/tools/wbmerge/README.md:33`, `repo/tools/wbmerge/README.md:35`, `repo/tools/wbmerge/chain.py:30`, `repo/tools/wbmerge/runall.sh:4`, `repo/tools/wbmerge/runall.sh:21` | 24단계 시험은 `base23`을 입력으로 쓰고 체인도 이를 남기지만, `tools/wbmerge/README.md`의 체인 산출물 및 `runall.sh` 입력 목록은 모두 `base22`에서 끝난다. 문서만 보고 시험 입력을 준비하면 `test_menu_group.py`의 입력이 빠진다. | 두 목록에 `base23`을 추가하고 각각 “23단계 뒤 모듈”, “24단계 시험 입력”임을 적는다. |

## 2. 지시와 다르게 한 것의 판정

- `FIX_REPORT_1_X.md`
  - `X-C04`의 보관·복원 연산을 `SAVE`·`LOAD` 공용 목록으로 만든 것: 옳다. 최종 생성 연산은 같고 세 갈고리가 동일 목록을 쓴다(`repo/tools/wbmerge/nfr_logic.py:158~161`).

- `FIX_REPORT_1_CMP_MISC.md`
  - 시험 입력을 `build\er2` 대신 `build\final2\base`로 사용한 것: 옳다. 최종 코드에는 영향을 주지 않는다. 다만 두 산출물의 바이트 동일성은 현재 폴더에 생성물이 없어 독립 재확인하지 못했다.
  - `MISC-C02` 관련 생성기 주석도 바로잡은 것: 옳다(`repo/tools/wbmerge/ptw_tweaks.py:175~177`).
  - `MISC-C01`의 정확히 30,000 및 큰 음수 사례를 추가한 것: 옳다. 경계와 음수 갈래를 별도로 잡는다(`repo/tools/wbmerge/test_ptw_tweaks.py:498~504`).

- `FIX_REPORT_1_BLD.md`
  - `BLD-C10` 시험 기준을 FIX-3까지 적용한 상태로 잡고 고장을 `game_start` 계산으로 좁힌 것: 옳다. FIX-3도 `scripts.txt`를 바꾸므로 원본과 직접 비교하면 다른 변경이 섞인다.
  - `BLD-C08`에서 빈 로그 폴더 인자도 거부한 것: 옳다(`repo/tools/wbmerge/runall.sh:7`).
  - `BLD-C03·C04` 가짜 게임 폴더에 `module.ini`와 `Resource\z.brf`를 넣은 것: 옳다. 설치 도구의 비교 범위 밖 파일이 잘못 보고되지 않는지도 확인한다.
  - Git Bash 실패 뒤 PowerShell에서 전체 빌드를 다시 실행한 것: 옳다. 빌드 스크립트 자체가 PowerShell용이다.

- `FIX_REPORT_CMP23.md`
  - `U19-다`에서 목록뿐 아니라 생성된 `uis_match` 실행도 검사한 것: 옳다. 구간 계산 오류까지 잡는다(`repo/tools/wbmerge/test_uis.py:375~380`).
  - `U17·U18`에 중간 선택지 및 앞 단계 조건 변경 시험을 추가한 것: 옳다.
  - 21·24단계 무조건 실행 검사를 한 함수로 묶은 것: 옳다. 두 단계를 각각 한 번, 조건 없이 실행하는지를 모두 검사한다(`repo/tools/wbmerge/test_build_tools.py:53~56`).

- `FIX_REPORT_V057.md`
  - 실측 95초를 30초 단위로 올려 `약 2분`을 유지한 것: 옳다.
  - 규모 기준을 설치본이 아니라 `2차 검수 수정 빌드의 체인 출력`이라고 적은 것: 옳다(`repo/HANDOFF.md:15`).
  - `docs/nfr/NFR_PLAN.md:159`의 23단계 삽입 위치 설명을 유지한 것: 옳다. 24단계는 그 뒤에 줄을 옮기며 23단계의 삽입 위치는 바꾸지 않는다.

- `FIX_REPORT_DOCS3.md`
  - `X-D01`의 661을 “원본”이 아니라 “4b단계 통합 모듈”의 최대라고 쓴 것: 옳다(`repo/docs/omcs/OMCS_04_BASE.md:36`).
  - `docs/sai/README.md` 대신 `SAI_00_START.md`부터라고 안내한 것: 옳다. 최종 `repo/docs/sai/`에는 README가 없다.
  - `-NoOso`의 16단계에 16b를 포함시킨 것: 옳다(`repo/tools/wbmerge/README.md:122`).
  - 묶음 밖 시험 날짜를 2026-12-11로 쓰고 출력은 `Modules` 밖이어야 한다고 추가한 것: 옳다(`repo/tools/wbmerge/README.md:111`).

## 3. 최종 코드에서 이행을 확인한 항목

- `X-C01·X-C02` — `repo/tools/wbmerge/dpl_data.py:58~59`, `repo/tools/wbmerge/port_features.py:50`
- `X-T01` — `repo/tools/wbmerge/dpl_patch.py:62~64`, `repo/tools/wbmerge/test_dpl.py:1580~1595`
- `X-C03` — `repo/tools/wbmerge/dpl_treaty.py:87~99`, `repo/tools/wbmerge/dpl_dfes.py:139~145`, `repo/tools/wbmerge/dpl_dfes.py:172~174`
- `X-C04·X-C06` — `repo/tools/wbmerge/nfr_logic.py:158~161`, `repo/tools/wbmerge/nfr_logic.py:194~220`
- `X-T02` — `repo/tools/wbmerge/test_nfr.py:1427~1440`
- `X-C05` — `repo/tools/wbmerge/sai_patch.py:243~245`, `repo/tools/wbmerge/sai_patch.py:279~282`, `repo/tools/wbmerge/sai_patch.py:540`
- `X-D01` — `repo/HANDOFF.md:222`, `repo/docs/omcs/OMCS_04_BASE.md:36`
- `CMP-C01` — `repo/tools/wbmerge/camp_menu.py:101~115`
- `CMP-T01·CMP-T02` — `repo/tools/wbmerge/test_camp_menu.py:155~218`
- `MISC-X01` — `repo/tools/wbmerge/port_features.py:765~766`, `repo/tools/wbmerge/port_features.py:839~864`, `repo/tools/wbmerge/port_features.py:918~919`
- `MISC-T01` — `repo/tools/wbmerge/test_port_features.py:290`
- `MISC-C02·MISC-T03` — `repo/tools/wbmerge/ptw_tweaks.py:175~190`, `repo/tools/wbmerge/test_ptw_tweaks.py:509~520`
- `MISC-C01·MISC-C03·MISC-T02` — `repo/tools/wbmerge/ptw_tweaks.py:67~69`, `repo/tools/wbmerge/ptw_tweaks.py:165~190`, `repo/tools/wbmerge/test_ptw_tweaks.py:479~508`
- `MISC-U01` — `repo/tools/wbmerge/test_ptw_tweaks.py:719`
- `MISC-C05·MISC-T04` — `repo/tools/wbmerge/uis_patch.py:303~310`, `repo/tools/wbmerge/test_uis.py:317~340`
- `V057` 코드 — `repo/tools/pctf/pctf_const.py:385`, `repo/tools/pctf/pctf_screens.py:480`, `repo/tools/wbmerge/camp_menu.py:121~131`
- `V097` — `repo/tools/wbmerge/ptw_tweaks.py:391~393`, `repo/tools/wbmerge/test_ptw_tweaks.py:749`
- `U15` — `repo/tools/wbmerge/pf_settings.py:143~145`, `repo/tools/wbmerge/test_port_features.py:237`
- `U19-다` — `repo/tools/wbmerge/uis_patch.py:54~56`, `repo/tools/wbmerge/uis_patch.py:167~176`, `repo/tools/wbmerge/uis_patch.py:311`, `repo/tools/wbmerge/test_uis.py:344~380`
- `R2-WC18` — `repo/tools/wbmerge/uis_patch.py:557~563`, `repo/tools/wbmerge/test_uis.py:526~554`
- `U17·U18` 코드 — `repo/tools/wbmerge/menu_group.py:27~56`, `repo/tools/wbmerge/menu_group.py:79~126`, `repo/tools/build_complete.ps1:322~323`, `repo/tools/wbmerge/chain.py:29~30`
- `CMP-D01` — `repo/HANDOFF.md:28~39`, `repo/tools/wbmerge/README.md:52~55`
- `MISC-D01·MISC-C04` — `repo/docs/uis-design.md:304~306`, `repo/docs/uis-design.md:433`
- `BLD-C01·BLD-C07` — `repo/tools/build_complete.ps1:51`, `repo/tools/build_complete.ps1:144~178`
- `BLD-X01` — `repo/tools/wbmerge/chain.py:10`
- `BLD-C02` — `repo/tools/wbmerge/ptw_tweaks.py:749`, `repo/tools/wbmerge/qualis_stack.py:499`, `repo/tools/wbmerge/oso_patch.py:626`, `repo/tools/wbmerge/omcs_patch.py:265`
- `BLD-C10` — `repo/tools/wbmerge/latefix.py:109~155`
- `BLD-C09·BLD-C06·BLD-C05·BLD-T05` — `repo/tools/wbmerge/chain.py:30`, `repo/tools/wbmerge/chain.py:64~75`, `repo/tools/wbmerge/chain.py:100~126`
- `BLD-T03` — `repo/tools/wbmerge/test_build_tools.py:177~200`, `repo/tools/pctf/test_tree_cfg.py:27~30`
- `BLD-C08·BLD-T02`의 묶음 구성 — `repo/tools/wbmerge/runall.sh:6~29`
- `BLD-C03·BLD-C04` — `repo/tools/install_plan.ps1:12~49`, `repo/tools/install_apply.ps1:13~64`
- `BLD-T01·BLD-T04` — `repo/tools/wbmerge/test_build_tools.py:53~64`, `repo/tools/wbmerge/test_build_tools.py:110~168`, `repo/tools/wbmerge/test_build_tools.py:227~285`
- `BLD-D01·BLD-D04` — `repo/README.md:37`, `repo/README.md:68~74`
- `BLD-D02` — `repo/HANDOFF.md:222`
- `BLD-D03` — `repo/tools/wbmerge/README.md:92~111`
- `BLD-D05` — `repo/README.md:74`, `repo/tools/wbmerge/README.md:35`
- `BLD-D06` — `repo/tools/wbmerge/README.md:54`, `repo/tools/build_complete.ps1:318`
- `BLD-D08` — `repo/HANDOFF.md:15`, `repo/games/mount-blade-warband.md:5`
- `BLD-D09` — `repo/tools/wbmerge/latefix.py:23`, `repo/tools/build_complete.ps1:27`, `repo/tools/wbmerge/README.md:63`
- `BLD-D10` — `repo/HANDOFF.md:202`, `repo/docs/TROUBLESHOOTING.md:199`, `repo/games/mount-blade-warband.md:188`
- `BLD-D12` — `repo/HANDOFF.md:102`, `repo/docs/TROUBLESHOOTING.md:83`
- `BLD-D13` — `repo/tools/wbmerge/README.md:113~135`

## 4. 확인하지 못한 것

- 최종 생성 모듈이 없어 생성된 txt의 레코드 수·번호·바이트 동일성, `HANDOFF.md:15`의 규모 수치, 실제 메뉴 10줄·9줄을 다시 세지 못했다.
- 제공된 전체 시험 결과는 최종 합침 뒤 결과가 아니다. `tests/summary.txt:1`에는 `tree exit=1`, `tests/summary.txt:67`에는 V035·V057 합치기 전 결과라고 명시되어 있다. 최종 코드는 상대 경로 문제를 고친 상태지만(`repo/tools/pctf/test_tree_cfg.py:29`), 최종 64건 실패 0회 실행은 확인하지 못했다.
- 게임 캡처·원본 모듈·실행 로그가 없어 화면의 실제 글자 렌더링, 도시·야영 복귀 흐름, SCRIPT ERROR 0건, 옛 세이브 불러오기는 확인하지 못했다.
- `repo/` 사본에 `.gitignore`와 Git 인덱스가 없어 `BLD-X02`의 로그 두 파일 추적 해제 및 `BLD-X03`의 추적 상태는 최종 사본에서 확인하지 못했다. 변경 내용은 `diff/BLD.diff`에서만 확인했다.
- 보고서가 근거로 든 `build\er2`, `build\final2\base`, 임시 변이 시험 폴더가 없으므로 역사적 빌드끼리의 바이트 동일성 및 실측 시간은 재확인하지 못했다.

## 5. 검토 범위

읽은 지시서·보고서:

- `fix/FIX_COMMON.md`
- `fix/unit/X.md`, `fix/unit/CMP_MISC.md`, `fix/unit/BLD.md`
- `fix/FIX_REPORT_1_X.md`, `fix/FIX_REPORT_1_CMP_MISC.md`, `fix/FIX_REPORT_1_BLD.md`
- `fix/FIX_REPORT_CMP23.md`, `fix/FIX_REPORT_V057.md`, `fix/FIX_REPORT_DOCS3.md`
- `tests/summary.txt`

읽은 diff:

- `diff/X.diff`, `diff/CMP_MISC.diff`, `diff/BLD.diff`, `diff/V057.diff`
- 네 diff의 커밋 설명·변경 파일 목록과 지시 항목에 해당하는 코드·시험·문서 훅을 확인했다. `BLD.diff`의 대형 기존 로그 삭제 본문은 줄마다 다시 읽지 않고 삭제 대상과 최종 코드 쪽을 확인했다.

직접 읽은 주요 최종 파일:

- X: `dpl_data.py`, `dpl_patch.py`, `dpl_treaty.py`, `dpl_dfes.py`, `nfr_logic.py`, `sai_patch.py`, `port_features.py`, `test_dpl.py`, `test_nfr.py`, `test_sai.py`
- CMP_MISC: `camp_menu.py`, `menu_group.py`, `ptw_tweaks.py`, `uis_patch.py`, `pf_settings.py`와 해당 시험 다섯 파일
- BLD: `build_complete.ps1`, `chain.py`, `runall.sh`, `latefix.py`, 설치 스크립트 둘, `test_build_tools.py`, `test_tree_cfg.py`
- 문서: 루트 `README.md`, `HANDOFF.md`, `CLAUDE.md`, `tools/wbmerge/README.md`, `docs/FEATURES.md`, `docs/TROUBLESHOOTING.md`, 관련 DPL·UIS·PCTF·NFR·UI·OSO 문서

작업 폴더 밖 접근, 네트워크 사용, 파일 생성·수정은 하지 않았다.
