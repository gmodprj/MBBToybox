# OMCS 06 — 다음 작업 (새 세션 시작점)

Nov 30, 2026 · @claude

P22~P25가 끝난 시점의 시작 상태와 다음 일을 모았다. 다음은 **P26 군대·예산**이고, 사용자 지시 뒤에 시작한다.

## 1. 시작 상태

| 항목 | 값 |
| --- | --- |
| 기준 | Warband 1.174 + WSE2 x64 1.1.5.6 + PoP 3.9.5 Complete, 2026-11-30 |
| 설치본 | `build\omcs_p25c`의 txt 34개 + `Resource\oso_ui.brf`·`module.ini`(A122에서 설치, 그 뒤 바뀌지 않음) |
| 입력 | 15단계 `build\uisst_base_txt` → 16단계 `build\oso_p25a` → 17단계 `build\omcs_p25c` |
| 백업 | `backup\omcs_p25_2026-11-30`(P25 설치 전 세이브·WSE·txt). 그 전: `omcs_p24_`, `omcs_p23_`, `omcs_p22_`, `oso_rows_`, `oso_ui_2026-11-30` |
| 세이브 | P23 설치 뒤 저장한 세이브를 P23 이전 빌드로 여는 것은 지원하지 않는다. P24·P25에서 저장한 세이브를 그 앞 빌드로 여는 것은 시험하지 않았다 |
| git | 로컬 전용. `develop`에서 `feat/omcs-p26-<이름>`을 만들어 작업하고 `--no-ff`로 병합한다 |

## 2. 만들기와 시험

새 출력 폴더를 쓴다(기존 폴더를 지우지 않는다).

```powershell
py -I -X utf8 tools/wbmerge/oso_patch.py build\uisst_base_txt build\oso_p26a
```

```powershell
py -I -X utf8 tools/wbmerge/omcs_patch.py build\oso_p26a build\omcs_p26a
```

```powershell
py -I -X utf8 tools/wbmerge/validate.py build\omcs_p26a
```

| 시험 | 대상 | 시간(어림) |
| --- | --- | --- |
| `test_oso.py` | 16단계 전체 | 약 2분 |
| `test_omcs.py` | 구간 변환(기능을 뺀 출력으로 비교) + 변이 8종 | 약 3분 |
| `test_omcs_core.py` | P24 기록·무결성·동결·본부 화면 + 변이 20종 | 약 1분 |
| `test_omcs_cmd.py` | P25 지휘관·화면 + 변이 24종 | 약 4분 |

- `test_omcs*.py`의 기본 입력은 16단계 출력(`build\oso_p25a`), `test_oso.py`는 15단계 출력(`build\uisst_base_txt`)이다. 16단계를 다시 만들면 시험 파일의 기본 경로도 고친다.
- 변수는 `oso_layout.json`·`omcs_layout.json` 끝에만 더하고 `--update-layout`으로 저장한 뒤 커밋한다.
- 새 병종·단순 트리거는 더하지 않는다. 문구·스크립트·화면은 목록 끝에 둔다.
- 해석기에 없는 연산은 `omcs_vm.py`에 더한다.
- Git Bash의 긴 heredoc은 멈출 때가 있다. 긴 스크립트는 파일로 쓰고 실행한다.

## 3. 파일

| 파일 | 내용 |
| --- | --- |
| `omcs_patch.py` | 17단계 조립(구간 변환, 병종, 변수, 훅) |
| `omcs_ranges.py`, `omcs_ranges.json` | 구간 변환기, 사용처 769건 |
| `omcs_core.py`, `omcs.json` | 기록 칸, 무결성, 국가 상태, 동결, 정리, 계급별 값 |
| `omcs_cmd.py`, `omcs_names.py` | 지휘관 모집·목록·퇴역·예산, 이름표 |
| `omcs_ui.py`, `omcs_ui_cmd.py` | 본부·설정, 목록·모집·상세·예산 화면 |
| `omcs_probe.py`·`omcs_probe2.py`·`omcs_probe3.py`·`omcs_probe4.py` | 게임 내 판정(P22·P23·P24·P25). 정식 빌드에 넣지 않음 |

화면 슬롯(`trp_oso_store_1`): 1000~ 본부, 1040 OSO 설정의 버튼, 1050~ 설정, 1100~ 목록, 1140~ 모집, 1180~ 상세, 1220~ 예산. 확인 패널 번호(`oso_confirm`): 20~24 사용. 기록 종류: 40까지 사용.

## 4. P26에서 할 일

`OMCS_PLAN.md`의 P26에 아래를 더한다.

| # | 할 일 | 이유 |
| --- | --- | --- |
| N1 | 모집 화면에 편성·병력 출처·자동 보충 | P25에서 한 화면으로 만들며 미룸 |
| N2 | 주급·유지비 주간 정산, 주간 장부(`omcs_wk_*` → `omcs_lw_*`) 넘김 | 지금은 예상만 표시하고 장부를 넘기지 않는다 |
| N3 | 이름을 바꾸면 군대 파티 이름도 | `omcs_rename`은 병종 이름만 바꾼다 |
| N4 | 목록·상세·요약의 병력 표시를 실제 군대로 확인 | 해석기와 시험용 군대로만 봤다 |
| N5 | 요새 옆에서 멈춘 군대가 적에게 공격받는 문제 | P24에서 81명 군대가 동결 중 요새 옆에서 사라졌다(지휘관은 부상). 대기 군대를 요새 안에 두는 방식 검토 |

예산 배정·회수 화면은 P25에서 이미 만들었다.

## 5. 아직 확인하지 못한 것

| 항목 | 지금까지 확인한 정도 |
| --- | --- |
| `build_complete.ps1` 전체 실행(17단계 포함) | 문법만. 설치는 16·17단계만 다시 만들어 해 왔다 |
| 봉신·용병·무소속에서의 본부 표시 | 해석기 |
| 군사 본부 2~4등급 건설 | 해석기(1등급은 게임) |
| 글자 상자에 한글 직접 입력 | 영문 입력, 한글 이름 저장·검색 |
| 불사조 외 18개 기사단의 외형·장비 | 해석기 |
| 원본 빌드와 하루 시간 직접 비교 | 이론값 대비 +2.3% |
| 병종 수만 줄었을 때의 로드 | 재지 않음 |
| 임명한 영주가 부대를 잃고 원본이 새 부대를 만들었을 때의 기록 연결 | P32에서 |
| 퇴역한 자리를 다시 쓰면 보고서의 옛 기록에 새 이름이 보임 | 알려진 한계 |

## 6. 게임 안 시험

- 시험 세이브: `omcsk`(sg03, 플레이어 국왕, 지휘관 0명), `p23`(sg04, 지휘관 4명·본부 5등급·예산 100만), `oso12`(sg06). `sg02`는 사용자 진행분이라 쓰지 않는다. 새 칸 저장과 덮어쓰기는 매번 사용자 확인을 받는다.
- 판정 빌드를 설치해 야영 메뉴의 `OMCS 판정`으로 돌리고 결과는 `omcsprobeN.json`에서 읽는다. 끝나면 정식 빌드로 되돌려 txt 해시와 세이브 해시를 대조한다.
- 저장하면 게임이 `last_savegame_backup.sav`를 새로 쓰거나 지운다. 사본은 백업 폴더에 남긴다.
- 쉬는 동안 주간 예산과 지도 이벤트에서 멈춘다. 화면을 보며 넘긴다.
- 게임을 끄면 원격 조작도 바로 끝낸다.

## 7. 정리 후보 (지울지는 사용자가 정한다)

`build\omcs_p22a~e·k`, `omcs_p23a_probe`, `omcs_p24a`, `omcs_p24b_probe`·`_probe2`, `omcs_p25a`·`omcs_p25a_probe`, `omcs_p25b`·`_probe`, `omcs_r1`, `oso_p24a`(약 210MB). 설치본 `omcs_p25c`, 그 입력 `oso_p25a`·`uisst_base_txt`, 되돌리기용 `omcs_p23a`·`omcs_p24b`·`oso_ui5`·`oso_p24b`는 남긴다. 게임 문서 폴더의 `omcsprobe*.json` 4개도 시험 기록이라 없어도 된다.

## 출처

- `OMCS_PLAN.md`, `OMCS_03_RANGES.md`, `OMCS_04_BASE.md`, `OMCS_05_COMMANDERS.md`
