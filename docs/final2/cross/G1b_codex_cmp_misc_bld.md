# G1b 코드 검토 — CMP(야영 행동 메뉴 정리, 21단계)·MISC(Tweaks·전체 상점·pandol 기능 이식의 변경분)·BLD(빌드 체인·설치·시험 묶음·문서)

## 1. 판정 요약

판정: **통과 불가**. 지적은 **상 5건, 중 2건, 하 1건**이다.

- `install_apply.ps1`은 상대 `-Build` 경로에서 잘못된 하위 경로에 복사하고도 해시 확인 통과를 출력할 수 있다.
- `runall.sh`가 현재 저장소가 아닌 고정 경로의 다른 작업 트리를 시험할 수 있어, 녹색 시험 결과를 신뢰할 수 없다.
- `latefix.py`가 FIX-4 부분 실패 뒤 표식만 보고 적용 완료로 판정하여 옛 세이브 변수 이전을 영구히 빠뜨릴 수 있다.

## 2. 지적

| ID | 심각도(상/중/하) | 관점 | 대상 `파일:줄` | 문제(무엇이 어떻게 틀리는가, 사용자에게 보이는 결과) | 근거(읽은 코드의 흐름) | 실패를 보이는 방법(시험에 더할 단정, 해석기 입력, 게임 조작) | 고치는 안 |
|---|---|---|---|---|---|---|---|
| CD-01 | 상 | C4, C9, T | `code/tools/wbmerge/latefix.py:104-115, 130-140`<br>`code/tools/wbmerge/test_latefix.py:82-84` | FIX-4가 `variables.txt`에 표식을 쓴 뒤 `scripts.txt` 처리에 실패하면 부분 적용본이 남는다. 다음 실행은 표식만 보고 성공 처리하므로 `wse_savegame_loaded` 이전 블록과 새 게임 표식 설정이 영구히 빠진다. 옛 세이브의 이동된 전역 변수 값이 잘못 읽힌다. | 표식은 130행에서 먼저 기록된다. 그 뒤 138~139행의 `_script_ops`는 대상 스크립트 누락·구조 변화로 실패할 수 있다. 그러나 재실행 경로는 114~115행에서 스크립트 훅을 검사하지 않고 즉시 `FIX-4 이미 적용됨`으로 반환한다. 시험은 완전하게 적용된 출력의 두 번째 실행만 확인한다. | `pf_var_layout_v2`만 1774번에 추가하고 두 스크립트는 원본인 입력, 또는 130행 뒤 실패를 유도한 입력을 만든다. 재실행이 성공하거나 “이미 적용됨”이라고 하면 실패로 단정한다. 이전 블록과 `game_start`의 표식 대입까지 검사해야 한다. | 두 스크립트를 모두 파싱·검증하고 메모리에서 결과를 만든 뒤 마지막에 두 파일을 기록한다. 표식이 이미 있을 때도 이전 블록과 새 게임 대입의 정확한 존재를 확인하고, 불완전하면 중단하거나 복구한다. |
| CD-02 | 상 | C1, C9, BLD | `code/tools/install_plan.ps1:11-17`<br>`code/tools/install_apply.ps1:13-21, 47-55` | `-Build`를 상대 경로로 주면 파일 상대 경로를 잘못 잘라낸다. `install_apply.ps1`은 게임 모듈 루트가 아닌 엉뚱한 중첩 폴더에 파일을 복사한 뒤 그 잘못된 위치의 해시를 확인하고 “통과”를 출력할 수 있다. 실제 모듈의 `menus.txt` 등은 그대로 남는다. | `$src`는 상대 경로인 채인데 `Get-ChildItem`의 `$f.FullName`은 절대 경로다. `$f.FullName.Substring($src.Length + 1)`은 서로 다른 기준 문자열의 길이를 사용한다. 예를 들어 `build\fin\module` 기준에서 절대 경로를 자르면 `menus.txt`가 아니라 `oybox\build\fin\module\menus.txt` 같은 값이 된다. 적용 뒤 검사도 같은 잘못된 `$r.file`을 사용한다. | 임시 게임·빌드 폴더를 만들고 현재 디렉터리 기준 상대 `-Build`를 준다. 계획의 `file`이 정확히 `menus.txt`인지, 적용 뒤 `$Game\menus.txt`가 바뀌었는지, 불필요한 중첩 폴더가 없는지 단정한다. | 시작 시 `Resolve-Path -LiteralPath`로 `$src`, `$Game`, `$Backup`을 절대 경로로 정규화하고 `[IO.Path]::GetRelativePath($src, $f.FullName)`을 쓴다. 결과가 절대 경로나 `..`로 빠지면 중단한다. |
| CD-03 | 상 | C5, C9, D | `code/tools/wbmerge/chain.py:4, 37-47, 68-73, 81, 99-101`<br>`code/tools/build_complete.ps1:112-113` | 체인 산출물이 깨끗한 소스뿐 아니라 현재 설치본의 `module.ini`와 언어 CSV 상태에 의존한다. 설치본에 남은 수동 수정이나 낡은 CSV가 출력으로 전파돼도 `--compare`는 루트의 `.txt`만 보므로 차이 0으로 보고할 수 있다. 그 결과 같은 커밋으로 서로 다른 사용자 문구를 조용히 설치할 수 있다. | 68행이 설치본 전체에서 `.ini`·언어 `.csv`를 복사한다. 69~72행은 루트 `.txt`만 지운 뒤 깨끗한 txt와 오버레이를 덮는다. 설치본 `languages\en`의 덮이지 않은 줄은 남고 81행에서 그대로 `ko`에 복사된다. 반면 비교는 99~101행에서 루트 `.txt`만 검사한다. 전체 빌드는 112~113행의 자산 조립에서 시작한다. | 동일한 txt·오버레이를 쓰되 설치본 모형 두 개의 생성기가 건드리지 않는 CSV 한 줄만 다르게 둔다. 두 체인의 CSV 해시가 달라지는지와 `--compare`가 여전히 다른 txt 0개라고 출력하는지를 단정한다. | 언어·INI도 명시적인 깨끗한 기준 폴더나 `--base` 입력에서 가져온다. 설치본 사용이 필요하면 입력 해시를 기록하고, `--compare`에서 `.ini`와 모든 언어 CSV까지 비교해 차이가 있으면 실패 종료하도록 한다. |
| CD-04 | 상 | C9, T, D | `code/tools/wbmerge/runall.sh:1-7`<br>`code/README.md:69-73` | 시험 묶음이 실행 중인 저장소가 아니라 `/e/Toybox's/MBB Toybox`로 강제 이동한다. 복사본·다른 체크아웃에서 실행하면 고친 코드가 아닌 다른 작업 트리를 시험할 수 있다. 그 경로가 없을 때도 `cd` 실패 후 계속 실행한다. | 5행에 고정 `cd`가 있고 실패 검사와 `set -e`가 없다. README는 저장소에서 상대 명령으로 실행하도록 안내하지만 실제 스크립트는 호출 위치와 스크립트 위치를 무시한다. 현재 검수 복사본에서 실행해도 검수 폴더 밖으로 이동하려 한다. | 다른 경로에 둔 저장소에서 시험 실행 파일에 고유 표식을 넣고 `runall.sh`를 호출한다. 표식 있는 시험이 호출됐는지, 고정 경로가 없을 때 시험이 즉시 실패하는지 단정한다. | `runall.sh` 자신의 경로로 저장소 루트를 계산하여 이동하고 `cd ... || exit 1`로 검사한다. 인자 수와 입력 폴더도 시작 전에 검증한다. |
| CD-05 | 상 | C6, C9, T | `code/tools/build_complete.ps1:10, 178-190, 223-259, 295-297`<br>`code/tools/wbmerge/port_features.py:724-725`<br>`code/tools/wbmerge/camp_menu.py:30-31, 94-98`<br>`code/tools/wbmerge/test_camp_menu.py:120-137` | 지원한다고 표시된 스위치와 빈 기능 목록을 조합해 모드 선택지를 모두 빼면 21단계가 반드시 실패한다. 이름·깃발 하위 메뉴만 만들 수 있는 빌드까지 완성되지 않는다. | `features_selected.txt`가 비면 stage 10은 항등 반환한다. `-NoPctf -NoUis -NoQualisStack -NoOso`를 주면 PCTF·UIS·쿠알리스와 OSO 이후 연쇄 단계의 선택지가 없다. 그런데 21단계는 무조건 실행되고, `camp_menu.py`는 `mods_here`가 비면 97~98행에서 중단한다. 시험은 모드 선택지 한 개 누락만 검사한다. | 입력 `menu_camp_action`에서 `MODS_OPTS`를 모두 제거하고 `camp_menu.build`가 이름 하위 메뉴만 정상 생성하는지 단정한다. 빌드 조건 시험에는 위 스위치 조합과 빈 기능 선택을 넣는다. | `mods_here`가 비면 모드 하위 메뉴와 `mno_camp_mods_open`을 만들지 않고 이름 하위 메뉴만 만든다. 또는 이 구성을 지원하지 않을 결정이면 빌드 시작 전에 명시적인 스위치 조합 오류로 막고 문서도 맞춘다. |
| CD-06 | 중 | D, C9 | `code/README.md:57-60, 77-80`<br>`code/tools/build_complete.ps1:49, 112-113`<br>`code/tools/install_plan.ps1:1-3, 11-16`<br>`code/tools/install_apply.ps1:1-4, 13-20` | README는 설치 대상을 일반적인 “빌드 결과”로 설명하지만 설치 도구는 체인 출력 구조만 받는다. 안내대로 전체 빌드를 `build\<새 폴더>`에 만들고 그 경로를 넘기면 `<Build>\module`이 없어 중단한다. 산출물을 억지로 `module` 아래 만들더라도 전체 빌드의 정상 `module.ini`까지 무조건 제외되어 완전한 설치가 아니다. | 전체 빌드는 `$Dst` 자체에 자산을 조립한다. 두 설치 도구는 `$Build\module`만 소스로 삼고 체인용이라는 이유로 `module.ini`를 항상 건너뛴다. README 설치 절은 체인 산출물로만 제한한다는 경로 계약을 명확히 적지 않는다. | 전체 빌드를 `tmp\full`에 만든 뒤 `install_plan -Build tmp\full`이 성공해야 한다고 단정하면 현재 `module 폴더 없음`으로 실패한다. `tmp\module` 형태로 우회한 경우에는 전체 빌드의 `module.ini` 차이가 계획에 포함되는지도 검사한다. | `-Kind Chain/Full` 또는 명시적인 `-ModuleDir` 계약을 둔다. 체인 모드만 `module.ini`를 제외하고 전체 빌드 모드는 정상 INI와 리소스를 포함한다. 지원하지 않을 경우 README에 “체인 출력 전용”과 전체 빌드 설치 절차를 분리해 적는다. |
| CD-07 | 중 | C5, C9, T | `code/tools/wbmerge/uis_patch.py:165-180, 284-293`<br>`code/tools/wbmerge/test_uis.py:316-325, 527-528` | 보급 마차가 입력에서 빠지거나 이름이 바뀌면 생성기가 중단하지 않고 해당 기능을 조용히 생략한다. 잘못된 입력으로도 UIS 생성이 성공하지만 보급창고에서 보급 마차를 살 수 없다. | 284~287행은 여러 필수 ID를 엄격히 확인한다. 그러나 `SPECIAL_PRICE`는 289행에서 `if k in N['itm']`으로 없는 항목을 제거한다. 빈 `special`은 `special_values`의 `done == set(special)` 검사를 통과한다. 시험은 정상 입력에 보급 마차가 있다는 것만 확인하고 누락 입력을 시험하지 않는다. | `item_kinds1.txt`에서 `itm_baggage_train`을 다른 이름으로 바꾼 입력으로 `build`를 호출한다. 보급 마차 누락을 명시한 `PortError`가 나야 한다고 단정한다. | `SPECIAL_PRICE`의 모든 이름이 `N['itm']`에 정확히 하나 있는지 먼저 검사한 뒤 번호 표를 만든다. 선택 기능으로 만들 의도라면 별도 설정으로 명시하고 로그에 생략을 기록한다. |
| CD-08 | 하 | C9, D | `code/tools/wbmerge/port_features.py:762-765, 845-858` | 새 `ENCOUNTER_KO` 줄의 원문이 예상과 다를 때 오류가 항상 `pf_settings.VASSAL_KO 확인`이라고 안내한다. 전투 진입 문구 문제인데 봉신 칭호 표를 고치도록 잘못 지시한다. | `fix_ko_terms`는 임의의 `table`을 받지만 858행 오류 문자열은 `VASSAL_KO`로 고정돼 있다. 765행의 새 호출도 같은 함수를 사용한다. | `menu_simple_encounter` 번역을 old/new 어느 쪽도 아닌 값으로 바꿔 호출하고, 오류에 해당 키와 `ENCOUNTER_KO` 또는 중립적인 “번역 표” 이름이 표시되는지 단정한다. | 표 이름을 함수 인자로 받거나 오류를 “호출한 번역 교정 표 확인”으로 일반화한다. |

## 3. 이미 알려진 후보(work/G1A_OPEN.md)에 대한 의견

- 틀렸다고 판정한 후보는 없다.
- `work/G1A_OPEN.md:151`의 “앞 단계를 뺀 빌드에서 21단계 시험 없음”은 시험 공백보다 범위가 넓다. 빈 기능 목록과 지원 스위치 조합에서 실제 빌드가 21단계에서 실패한다(CD-05).
- `work/G1A_OPEN.md:169`의 개인 경로 후보 범위에도 `runall.sh:5`가 추가되어야 한다. 이는 저장소 위생에 그치지 않고 다른 작업 트리를 시험하게 만드는 실행 결함이다(CD-04).
- `test_port_features.py`의 `ENCOUNTER_KO` 허용 표 실패 등 G1a에서 이미 확정한 항목은 다시 지적으로 올리지 않았다. CD-08은 같은 변경 지점의 별도 오류 진단 결함이다.

## 4. 대조한 범위

끝까지 읽은 대상:

- `code/CLAUDE.md`, `code/README.md`, `code/DIFF_MISC.diff`
- `code/tools/build_complete.ps1`, `install_plan.ps1`, `install_apply.ps1`
- `camp_menu.py`, `chain.py`, `latefix.py`, `runall.sh`
- `test_build_tools.py`, `test_camp_menu.py`, `test_latefix.py`
- 참고 의존 모듈 `brf.py`, `brfmesh.py`, `imods.py`, `oso_meshes.py`, `port_skin_hair.py`, `sigs.py`, `wbfmt.py`

변경분 전체와 관련 함수·시험 주변을 대조한 대상:

- `port_features.py`, `ptw_tweaks.py`, `uis_patch.py`
- `test_port_features.py`, `test_ptw_tweaks.py`, `test_uis.py`
- `DIFF_MISC.diff`에 포함된 `tweaks_layout.json`, `tweaks_selected.txt` 변경

참조가 필요한 부분만 읽은 의존 모듈:

- `oso_ckstat.py`, `oso_const.py`, `oso_ui.py`
- `pf_hooks.py`, `pf_settings.py`
- `port_items.py`, `port_resources.py`
- `third_party/wreck/header_operations.py`

배경 자료는 `work/G1A_OPEN.md`, `work/RULES2.md`를 전체 대조했고, `LEDGER.md`, `SCENARIOS.md`, `UX_FLOWS.md`, `X_DIFF.md`, `context/HANDOFF.md`, `TROUBLESHOOTING.md`, 게임·도구 문서와 Tweaks 설계의 관련 절을 읽었다.

## 5. 확인하지 못한 것

- 원본 모듈과 생성 결과 txt가 없으므로 실제 생성 결과의 레코드 번호·바이트 동일성·게임 내 문구와 화면은 확인하지 못했다.
- 파일 시스템이 읽기 전용이고 대상 시험들이 임시 폴더·로그·산출물을 쓰므로 시험은 실행하지 않았다. 위 결과는 코드 흐름과 시험 단정의 정적 검토다.
- 설치본과 고정 경로는 작업 폴더 밖이므로 존재 여부나 현재 내용을 읽지 않았다. CD-03·CD-04는 그 외부 상태와 무관하게 발생 가능한 코드 경로를 판정했다.
- `tweaks.json`, `features.json`, 실제 선택 파일은 이 검수 사본에 없어서 DIFF와 설계·원장의 내용만 대조했다.
- 버튼 잘림, 실제 글꼴 폭, 야영 메뉴 23단계 최종 화면과 세이브 로드 동작은 게임 실행으로 확인하지 못했다.
