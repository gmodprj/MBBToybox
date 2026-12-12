# 수정 보고서 1-BLD: 빌드 체인·시험 묶음·설치 스크립트

Dec 12, 2026 · @claude

수정 지시서 1의 단위 BLD(`unit/BLD.md` 1절) 18항목을 모두 고쳤다. 생성 결과는 바뀌지 않았다(고치기 전·뒤 체인 출력이 바이트까지 같다). 전체 시험 묶음은 마지막 단위 세션의 몫이라 돌리지 않았다.

| 항목 | 값 |
| --- | --- |
| 모델·추론 단계 | Claude Opus 5.5(`claude-opus-5-5`), high(앱의 세션 정보로 확인) |
| 브랜치 | `fix/final2-1` |
| 시작 커밋 | `1a76dfeeec42c57b3dd6443785e45d57060c03b4`(단위 CMP_MISC의 끝. `origin/develop`이 조상임과 작업 폴더가 깨끗함을 확인) |
| 수정 커밋 | `8ecca0aa63f13875461c51df594a506be6d798af` |
| 끝 커밋 | 이 보고서를 더한 커밋(수정 커밋 바로 다음) |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈, 기준 빌드 `build\er2`, 단계 입력 `build\final2\base`와 새 체인 `build\final2\u1_BLD\B`, 2026-12-12 |

## 1. 요약

- 고침 18 / `NEEDS_CONTEXT` 0 / 고치지 않은 항목 0.
- 게임에서 달라지는 것은 없다. 새 레코드·전역 변수·슬롯 0.
- 사용자가 알 변화: 시험을 인자 없이 돌리면 사용법을 찍고 멈춘다. `runall.sh`는 62건을 돌리고 실패나 건수 차이가 있으면 종료 코드 1로 끝난다. 설치 스크립트는 상대 경로를 받고, 게임에만 있는 파일을 알린다(지우지 않는다).
- 지시와 다르게 한 것(동작의 뜻이 다른 것은 없다):
  - `BLD-C10` 시험 (가): 비교 기준을 입력 원본이 아니라 FIX-3까지 끝난 상태로 잡았고(FIX-3도 `scripts.txt`를 고친다), 고장은 `game_start` 계산에서만 나게 좁혔다(새 검사 `_has_block`이 `_script_ops`를 먼저 부른다). 옛 `latefix.py` 사본으로 돌려 (가)(나)(다)가 모두 실패하는 것을 확인했다.
  - `BLD-C08`: 지시한 검사에 더해 로그 폴더 이름이 빈 문자열이어도 사용법으로 멈춘다.
  - `BLD-C03`·`C04` 시험: 가짜 폴더에 `module.ini`와 `Resource\z.brf`를 더 두어, 두 스크립트가 보지 않는 범위가 알림에 나오지 않는 것도 본다.
  - `BLD-C01`의 전체 빌드는 처음에 Git Bash에서 띄워 1단계에서 멈췄다(GNU tar가 잡히는 알려진 함정. `HANDOFF.md`에 적혀 있다). PowerShell에서 다시 돌렸다.

## 2. 항목별 결과

모두 커밋 `8ecca0a`에 있다. 시험을 먼저 더해 고치기 전 코드의 실패를 본 뒤 고쳤다. 로그는 `build\final2\u1_BLD\log\`(git 제외)에 있다.

명령(저장소 폴더 기준):

- D: `py -I -X utf8 tools\wbmerge\test_build_tools.py < /dev/null`
- L: `py -I -X utf8 tools\wbmerge\test_latefix.py build\final2\base\12_uis < /dev/null`
- 체인: `py -I -X utf8 tools\wbmerge\chain.py <새 폴더> --compare <고치기 전 체인의 module>`

| ID | 상태 | 고친 파일 | 통과 조건 | 고치기 전 | 고친 뒤 |
| --- | --- | --- | --- | --- | --- |
| `BLD-C01` | 고침 | `tools/build_complete.ps1`, `test_build_tools.py`, `HANDOFF.md`, `docs/TROUBLESHOOTING.md` | D: 절 `복사 목록`. 전체 빌드 산출물의 `module_controls_template.ini` | 실패(ini가 안 옮겨짐). `build\final2\full`에 파일 없음 | 통과. 전체 빌드 `build\final2\u1_BLD\full`에 파일이 있고 체인의 `19_rtc`와 해시가 같다 |
| `BLD-C07` | 고침 | `tools/build_complete.ps1`, README | D: 첫 `Need` 앞의 안내 줄. `grep -c "공용 중간 폴더" README.md` | 실패, 0 | 통과, 1. 전체 빌드 첫 줄에 안내가 찍힌다 |
| `BLD-X01` | 고침 | `dfes`·`rtc`·`dpl`·`sai`·`nfr_patch.py` | `git grep -c "하는 일 없음" -- tools/wbmerge`, 다섯 단위 시험 | 5 | 0줄, 통과(4절) |
| `BLD-C02` | 고침 | `ptw_tweaks.py`, `oso_patch.py`, `qualis_stack.py`, `omcs_patch.py`와 그 시험 넷, README | 네 시험의 (가)(나)(다) | (나) 실패(OSO·보석·Tweaks). OMCS는 `--layout`이 없어 셋 다 실패 | 통과. 추적된 배치 `*.json`은 바뀌지 않았다 |
| `BLD-C10` | 고침 | `latefix.py`, `test_latefix.py` | L: 4절 (가)(나)(다) | 실패 3건 | 통과 |
| `BLD-C09` | 고침 | `chain.py`, `rtc_patch.py`, `test_build_tools.py` | D: `chain.drop_installed`. 체인 출력의 `module_controls_template.ini`가 기준 A와 같음 | 실패(함수 없음) | 통과. 바이트까지 같다 |
| `BLD-C06` | 고침 | `chain.py`, `test_build_tools.py` | D: `validate.py` 호출 자리, `copytree` 없음. 체인 화면의 `validate 통과` | 실패 2건 | 통과, 화면에 나온다 |
| `BLD-C05` | 고침 | `chain.py`, `test_build_tools.py`, README | D: `chain.compare_dirs` 사례 | 실패(함수 없음) | 통과 |
| `BLD-T05` | 고침 | `chain.py`, `runall.sh`, `tools/pctf/test_tree_cfg.py` | `grep -c base10b chain.py`, `test_tree_cfg.py` 인자 없이, 새 입력으로 네 시험 | 0, 설치본으로 돎 | 1 이상, `사용:`과 코드 1, 네 시험 통과(4절) |
| `BLD-T03` | 고침 | 시험 34개, `dfes_preview.py`, `oso_preview.py`, README | D: 절 `시험 기본 입력` | 실패(기본 입력 17줄, 미리보기 2줄) | 통과(직접 실행 35개가 모두 사용법으로 멈춤). 미리보기 둘은 새 체인 출력으로 그림 생성 확인(4절) |
| `BLD-C08` | 고침 | `runall.sh`, `test_build_tools.py`, README | D: 절 `runall.sh`. `bash tools/wbmerge/runall.sh; echo $?` | 실패 2건(박힌 경로, `EXPECT` 없음) | 통과. 사용법과 2 |
| `BLD-T02` | 고침 | `runall.sh`, `test_port_features.py`, README, `HANDOFF.md` | D: `EXPECT=62`. 전체 묶음의 요약 두 줄 | 60건, 두 줄 없음 | D 통과. `build_tools`·`port_features --quick`을 묶음과 같은 명령으로 돌려 통과(4절). 전체 묶음의 요약 줄은 마지막 단위가 본다 |
| `BLD-C03` | 고침 | `install_plan.ps1`, `install_apply.ps1`, `HANDOFF.md` | D: 절 `설치 스크립트` (가)(나) | 실패(새 파일 2개로 나오고, 가짜 게임 폴더에 엉뚱한 폴더를 만듦) | 통과 |
| `BLD-C04` | 고침 | 위와 같음 | D: `게임에만 있음`, `-Json`의 `gameOnly` | 실패 | 통과 |
| `BLD-T01` | 고침 | `test_build_tools.py`, README | D: 절 `19~23단계 조건` ①②③ | 절 없음(옛 시험 글에 네 스위치 이름이 하나도 없다) | 통과 |
| `BLD-T04` | 고침 | `test_build_tools.py` | D: (가) 단계 순서 (나) 입력 폴더 (다) 옮기는 범위 | 절 없음 | 통과 |
| `BLD-X02` | 고침 | 추적 제외 2, `.gitignore`, README, `latefix.py` 주석, `reports/` 두 문서 | `git ls-files tools/wbmerge/logs`, `git check-ignore -v`, `grep -c "사용자 결정" README.md`, `git grep -c "git 추적 제외" -- reports` | 6개 추적, 없음, 0, 0 | 4개 추적(두 파일은 디스크에 그대로), `.gitignore:6`·`:7`, 1, 1과 2. `var_baseline.txt`는 추적에 남음 |
| `BLD-X03` | 고침 | `tools/verify_port.ps1`, `docs/final/03_ptw/2_WORK.md`, `docs/final/09_build_docs/2_WORK.md` | 계정 이름이 든 경로를 찾는 `git grep`(지시서의 식). 인자 없이 `verify_port.ps1` | 세 파일에 한 건씩, 없는 경로를 읽다 오류 | 0줄. 필수 매개변수 `Out DirU DirA`가 없다는 오류 |

- 기존 단정을 지우거나 기대값을 바꾼 시험은 없다. 시험 34개에서 바꾼 것은 기본 입력 줄과 인자 처리, 머리말뿐이다.
- `docs/final/`과 `reports/`의 다섯 줄은 항목이 줄을 밝혀 허용한 예외다. 그 줄의 나머지 글은 그대로다.
- 변이 확인(저장소에 남기지 않음. 스크립트 `u1_BLD\py\mut.py`):

| 변이 | 결과 |
| --- | --- |
| `chain.STEPS`에서 `oso_patch.py`와 `omcs_patch.py`의 자리를 바꿈 | `BLD-T04` (가) 실패, 되돌리면 통과 |
| `chain.BASES`에서 `base10b`를 뺌 | `BLD-T04` (나) 실패, 되돌리면 통과 |
| 21단계 줄에 들여쓰기(조건 안으로 넣은 꼴) | `BLD-T01`이 잡음 |
| 19단계 조건에서 `$NoDfes`를 뺌, `param(`에서 `$NoNfr`를 뺌 | `BLD-T01`이 잡음 |
| 시험 하나가 실패하는 `runall.sh` 사본, 건수가 다른 사본 | 둘 다 종료 코드 1 |

## 3. 번호와 레코드

- 새 레코드·전역 변수·슬롯 없음. 쓴 채움 칸 0.
- 생성 결과 불변: 고치기 전 코드로 만든 체인 A와 고친 코드로 만든 체인 B가 `다른 txt 0`, `다른 ini·languages 0`, `출력에만 0`, `비교 폴더에만 0`, `validate 통과`. 체인 B의 화면에 주의·경고 줄은 없었다.
- 세이브 호환: 체인 B의 이름 목록 18종(전역 변수 3215, 병종 3385, 아이템 2835, 세력 76, 부대 틀 312, 부대 256, 메뉴 402, 스크립트 1420, 화면 145 등)이 `build\er2\module`과 수·순서까지 같다.
- 추적된 배치 파일(`*_layout.json`)은 바뀌지 않았다.

## 4. 시험

입력은 새 체인 `build\final2\u1_BLD\B`이고 인자는 `runall.sh`와 같다. 로그 `build\final2\u1_BLD\unit\`.

| 시험 | 입력 | 결과 | 걸린 초(함께 돌린 값) |
| --- | --- | --- | --- |
| `test_build_tools.py` | 없음 | 통과 | 18 |
| `test_core.py`(PCTF) | 없음 | 통과 | 77 |
| `test_tree_cfg.py` | `module` | 모두 통과 | 3 |
| `test_ui_icons.py` | `module` | 통과 | 1 |
| `test_port_features.py --quick` | `09_pctf` | 통과 | 183 |
| `test_ptw_tweaks.py` | `base10b` | 통과 | 17 |
| `test_uis.py` | `base11` | 통과 | 301 |
| `test_latefix.py` | `base12`(`build\final2\base\12_uis`로도 통과) | 통과 | 5 |
| `test_qualis_stack.py` | `base14` | 통과(첫 실행은 실패. 아래) | 13 |
| `test_oso.py` | `base15` | 통과 | 68 |
| `test_oso_*.py` 8개 | `base15` | 모두 통과 | 12·12·11·11·13·12·22·16 |
| `test_omcs.py`와 `test_omcs_*.py` 11개 | `base16` | 모두 통과 | 55·66·146·88·223·382·214·208·315·203·29 |
| `test_dfes.py`(`PART=4,0`~`4,3`) | `base17` | 네 조각 통과. 못 잡은 변이 4개는 고치기 전 기준 로그와 수가 같다 | 290·272·294·285 |
| `test_rtc.py` | `base18` | 실패 0건 | 38 |
| `test_dpl.py` | `base19` | 통과 | 36 |
| `test_camp_menu.py` | `base20` | 통과 | 4 |
| `test_sai.py` | `base21` | 실패 0건 | 8 |
| `test_nfr.py` | `base22` | 통과 | 8 |

- 묶음의 62건 가운데 `test_omcs_group`·`test_omcs_growth`의 24줄을 뺀 38건이고, 마지막 결과는 실패 0이다.
- `test_qualis_stack.py`의 첫 실행은 실패했다. `BLD-C02` 시험으로 더한 함수가 이미 있던 `layout_tests`(화면 배치 시험)와 이름이 같아 그것을 가렸다. `layout_file_tests`로 바꿔 다시 돌려 통과했고, 바뀐 파이썬 파일 49개에 같은 이름 충돌이 없음을 훑어 확인했다(`u1_BLD\py\dup.py`).
- 미리보기: `oso_preview.py <출력> <B>\base15 <B>\module`과 `dfes_preview.py <출력> <B>\base17` 모두 종료 0, 그림 생성. OSO의 `presets`·`ckstat` 두 장은 해석기에 없는 연산 때문에 그리지 못하는데 고치기 전 코드도 같다(6절).
- `validate.py`: 새 체인 `module`에서 통과(체인이 끝에 돌린다).

- 전체 빌드: `pwsh -NoProfile -File tools\build_complete.ps1 -Dst "<저장소>\build\final2\u1_BLD\full"` — 종료 0, 각 단계의 `validate.py` 경고 0건, 파일 5,916개. 루트 txt·ini와 `languages`가 체인 B의 `module`과 모두 같다(`module.ini`는 견주지 않음)

## 5. 게임에서 볼 것

없음(18항목 모두 `게임 확인: 없음`).

## 6. 새로 본 것

- `tools/pctf/test_tree_cfg.py`는 이제 첫 인자의 모듈을 보지만, 이 시험이 불러오는 `tools/pctf/trees/build_orders.py` → `build_phoenix12.py:285`의 `M = TC.Module()`은 여전히 게임 폴더의 설치본을 읽는다(지시서가 그대로 두라고 한 줄). 그래서 설치본이 없는 PC에서는 이 시험이 돌지 않고, 설치본과 시험 대상의 병종·아이템이 다르면 군단 명세 부분의 판정이 섞인다.
- `tools/install_plan.ps1`·`install_apply.ps1`의 `게임 모듈 폴더 없음` 검사는 앞에 들어간 `Resolve-Path`가 먼저 오류로 멈춰 닿지 않는 줄이 됐다. 멈추는 것은 같고 문구만 PowerShell의 것이다.
- `oso_preview.py`가 `presets`·`ckstat` 화면을 그리지 못한다(`해석기에 없는 연산 str_is_empty`·`overlay_set_display`). 고치기 전 코드로도 같다. 종료 코드는 0이라 로그를 봐야 안다.
- `test_omcs*`·`test_dfes.py`·`test_dpl.py` 머리말과 README 몇 행은 입력을 `[N단계 출력]`처럼 빼도 되는 꼴로 적는다. 이제 꼭 줘야 한다. 지시서의 24줄에 없어 고치지 않았다.

뒤 단위가 알아야 할 것:

- 시험은 입력 폴더를 꼭 준다. 새 체인 출력에는 `base10b`(11단계 입력)·`base11`(12단계 입력)·`base12`(14단계 입력)가 더 있다. `build\final2\base`에는 이 세 폴더가 없으므로 거기서는 `10b_hair`·`11_tweaks`·`12_uis`를 준다.
- `runall.sh`에 시험 줄을 더하거나 빼면 `EXPECT`(지금 62)를 함께 고친다. `test_build_tools.py`가 줄 수와 견준다.
- `oso`·`qualis`·`ptw`·`omcs` 생성기는 배치가 추적 파일과 다르면 `중단:`으로 멈춘다. 변수나 레코드를 일부러 늘린 단위는 그 생성기를 `--update-layout`으로 한 번 돌려 배치 파일을 고친 뒤 커밋한다. 체인 안에서는 배치 파일이 저절로 바뀌지 않는다.
- `latefix.py`를 15단계 뒤의 모듈(설치본 포함)에 다시 돌리면 `이미 적용됨`이 아니라 '표식은 있는데 …' 문구로 멈춘다. `game_start`의 마지막 연산을 보기 때문이다(뒤 단계가 그 뒤에 연산을 더한다). 14단계 출력에 다시 돌리면 전처럼 `이미 적용됨`이다.
- 체인은 게임 폴더의 `module_controls_template.ini`를 더 받지 않고, 다른 ini의 글이 달라지면 `--compare`의 `다른 ini·languages` 줄에 나온다. RTC·SAI·NFR 단위가 그 파일을 바꾸면 그 줄에 뜨는 것이 정상이다.
- `build_complete.ps1`은 PowerShell에서 돌린다(Git Bash에서 `pwsh`를 불러도 GNU tar가 잡혀 1단계에서 멈춘다). 이번 실행으로 `build\src`·`I`·`U`·`txt`와 `build\*_build`가 다시 만들어졌고 `build\txt`의 내용은 앞과 같다(txt 전부 해시가 같음. 병합 기록 `merge_log.json` 하나가 더 있을 뿐이다).

## 7. 하지 않은 것

- 전체 시험 묶음(`runall.sh`): 이 세션의 범위 밖. `BLD-T02`의 `시험 62건, 실패 0건` 줄과 묶음 판 실행 시간은 마지막 단위 세션이 확인한다. `test_omcs_group`·`test_omcs_growth`(묶음의 24줄)는 인자 처리와 머리말만 바꿔 돌리지 않았다(`py_compile`과 인자 없는 실행만).
- 설치 스크립트로 실제 게임 폴더에 쓰기: 하지 않았다. 임시 폴더의 가짜 게임 폴더로만 시험했다.
- 과거 커밋에 남은 두 로그와 계정 이름이 든 경로: 기록을 다시 쓰는 것은 지시의 범위 밖이다.
- 묶음 밖 시험 4건(`test_identity.py`·`test_semantic.py`·`test_port_items.py`·`test_port_resources.py`): 옛 설치본 입력이 필요해 지시대로 묶음에 넣지 않고 안내 줄만 남겼다.
- 푸시·PR·설치·게임 실행: 범위 밖.
- `docs/final2/work/`의 시나리오·원장 줄(검수 세션 몫): 이 단위에서 사실이 달라진 것은 `BLD-L01`~`BLD-L09`가 적은 `chain.py`·`runall.sh`·`build_complete.ps1`·`latefix.py`의 줄 번호, 묶음 건수(60 → 62), `logs/`의 추적 파일 수(6 → 4)다.

## 출처

- `docs/final2/fix/FIX_COMMON.md`, `docs/final2/fix/FIX_ORDER_1.md`, `docs/final2/fix/unit/BLD.md`, `docs/final2/fix/FIX_REPORT_1_CMP_MISC.md`(저장소 안 문서)
- 시험 로그와 확인 빌드: `build\final2\u1_BLD\`(git 제외)
