# 빌드 체인·공통 도구·인계 문서 전반 최종 검수 결과

Dec 05, 2026 · @claude

`3_PROGRESS.md`의 판정과 수정 왕복, 최종 빌드의 시험, 게임 확인을 모은 결과다. 코드 지적 9건 가운데 9건을 고쳤고 0건은 사유를 적어 두었다. 문서 지적 22건은 모두 반영했다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 최종 빌드 `build\fin7`(게임에 설치됨), 시험 세이브 `p23`, 기준일 2026-12-05.

## 1. 최종 판정

판정: **통과**.

| 통과 조건(`1_PLAN.md` 4절) | 결과 |
| --- | --- |
| 전체 시험 통과 | `build\fin7`에서 54건 통과(한 번의 묶음 실행에서 실패 0건)(`build\fin7\logs\summary.txt`) |
| 확정 지적이 모두 수정 또는 사유가 적힌 남김 | 코드 9건: 수정 9(FIX-1 7, FIX-5 2), 그 밖 0(4절). 문서 22건: 문서 정정(FIX-2) 6(그 가운데 1건은 최종 문서에서도 반영), 최종 문서에서만 반영 16 |
| 문서의 수치·경로·설치본 이름이 설치본과 맞음 | 수정 2와 최종 문서 정리에서 맞춤(`../11_fix/3_PROGRESS.md` 3-5절, 새 `HANDOFF.md`) |
| 게임 확인에서 스크립트 오류 없음 | 없음(5절) |

## 2. 지적과 처리

| 갈래 | 건수 | 처리 |
| --- | --- | --- |
| 코드 결함(`3_PROGRESS.md` 2-1절) | 9 | 수정 9(FIX-1 7, FIX-5 2), 그 밖 0 |
| 문서 정합성(2-2절) | 22 | 문서 정정(FIX-2) 6(그 가운데 1건은 새 인계 문서·게임별 문서에서도 반영), 최종 문서에서만 반영 16 |
| 정리 후보(2-4절) | 9 | 그대로 둠 2, 문서 정리에서 반영 1, 사용자 확인 뒤 정리 6 |
| 시험 공백·게임 미확인(2-3절) | — | 수정으로 바뀐 경로는 게임에서 봄(5절). 나머지는 `docs/FEATURES.md`의 확인 상태와 6절 |
| 화면(디자인) | — | `../10_design/4_RESULT.md` |

## 3. 고친 것

수정은 하위 작업자가 하고 이 세션이 diff·빌드·시험으로 다시 확인했다. 재확인 판정은 모두 통과다(근거는 `3_PROGRESS.md` 3절과 `../11_fix/3_PROGRESS.md` 3절).

| 때 | 지시서 | 결과 |
| --- | --- | --- |
| 2026-12-04 | `FIX_ORDER_1.md` | 7건 수정(커밋 `cb512a1`, `../11_fix/FIX_REPORT_1.md`). 시험 기본 입력은 지금 `build/ps3`이고 최종 빌드가 정해지면 다시 바꿈 |
| 2026-12-04 | `FIX_ORDER_5.md` | 남김에서 수정으로 재판정한 2건 수정(BLD-C02, BLD-C09. 커밋 `11be514`, `../11_fix/FIX_REPORT_5.md`). 두 스크립트 모두 경고가 아니라 오류로 끝냄 |
| 2026-12-05 | `FIX_ORDER_2.md` | 문서 지적 6건 수정(커밋 `6867c72`, 1-9절). 시험 기본 입력 13개 파일 18곳을 최종 빌드 `build\fin5`로(`7661590`, BLD-C04의 마무리), 설계 문서의 인계 문서 절 번호 참조를 새 판과 보관본으로(`b11badf`), `-NoOverlay`·`-NoTweaks` 미지원과 `port.ps1`의 `-SrcDir`을 `tools/wbmerge/README.md`에 |
| 2026-12-05 | `FIX_ORDER_6.md` | 문서 1건 수정(커밋 `b11ea16`, DOC-N01b): `docs/oso/OSO_PLAN.md`·`docs/ptw-build-time-plan.md`의 "HANDOFF 6절 방식"을 `docs/archive/HANDOFF_2026-12-03.md` 6절로. 설치 계획·설치 스크립트 `tools/install_plan.ps1`·`tools/install_apply.ps1` 추가(이 세션, 커밋 `f3abb77`) |
| 2026-12-05 | `FIX_ORDER_7.md` | 추가 작업 Task 7-C(커밋 `aa1d78c`): 인자 없이 돌리는 시험 13개의 기본 입력 폴더를 `build\fin5`에서 최종 빌드 `build\fin6a`로. DSN-65(커밋 `8c35c00`): `docs/uis-design.md`·`docs/pendor-tweaks-design.md`의 옛 수치 정정 |
| 2026-12-05 | `FIX_ORDER_8.md` | 추가 작업 Task 8-C(커밋 `bbcde1f`): 인자 없이 돌리는 시험 13개의 기본 입력 폴더를 `build\fin6a`에서 최종 빌드 `build\fin7`로 |

## 4. 남긴 것과 이유

코드 지적 가운데 고치지 않은 것은 없다.

정리 후보 가운데 그대로 둔 것과 사용자 확인이 필요한 것.

| ID | 대상 | 판정 |
| --- | --- | --- |
| BLD-X01 | `tools/verify_port.ps1`, `tools/apply.ps1`, `tools/pctf/proto_patch.py`(git 추적) | 남김(지우면 번호·시험이 바뀜) 또는 FIX-1에서 주석만 정리 |
| BLD-X02 | `tools/wbmerge/logs/`(6개), `tools/l10n/logs/`(2개) — 2026-11-20 로그(git 추적) | 남김(지우면 번호·시험이 바뀜) 또는 FIX-1에서 주석만 정리 |
| BLD-X03 | 디스크의 `.omc` 6곳(저장소 루트, `docs/oso`, `reports`, `tools/pctf`, `tools/wbmerge`, `t… | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X04 | `build\`(511개 항목: 폴더 426, 파일 85) 가운데 문서가 이미 정리 후보로 적은 것 — `rv0_*`~`rv10`, `rv11… | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X05 | `build\`에서 문서의 정리 후보에도 남길 것에도 없는 OSO_19~23 작업 폴더 — `od1`~`od8`, `od1_probe`, `o… | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X06 | 게임 모듈 폴더의 `.omc\state`(파일 4개)와 `languages\en\ui.csv.bak` | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X07 | WSE 폴더(`…\Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete`)의 시험 잔재 — `… | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X08 | WSE2 문서 루트의 모듈 이름 폴더 `oso_wprobe`(`module_config.ini`와 빈 `Savegames`) | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |

## 5. 시험과 게임 확인

시험: `build\fin7`에서 전체 시험 묶음 54건 통과(한 번의 묶음 실행에서 실패 0건). 이 단위의 시험 파일과 건수는 `tools/wbmerge/README.md`와 `build\fin7\logs\summary.txt`에 있다.

게임 확인(2026-12-05, `p23`을 불러와 저장하지 않음. 전체 기록은 `../11_fix/3_PROGRESS.md` 3-7절(`build\fin5`)과 3-9절(`build\fin6a`, 수정 7의 화면), 3-11절(`build\fin7`, 수정 8의 두 화면)).

| 본 것 | 결과 |
| --- | --- |
| 최종 빌드 | `build\fin7`(이 세션이 병합된 소스로 만듦). 전체 시험 54건 통과(한 번의 묶음 실행에서 실패 0건), `test_build_tools` 통과. `test_port_features`는 작업자가 `build\fin6`에서 통과시켰고 그 뒤 바뀐 것은 화면뿐이라 다시 돌리지 않음 |
| 설치 | 사용자 확인 뒤 `tools\install_apply.ps1`로 바뀐 파일만 복사. 복사 뒤 빌드와 게임 폴더의 해시가 같음. 백업과 목록은 `../11_fix/3_PROGRESS.md` |
| 세이브·WSE | 세 번의 게임 확인 모두 전후 세이브 3개의 해시가 같음. WSE 문서 폴더는 `build\fin5` 확인 때 `osoconfig.json`만 달라졌고(빠져 있던 키 4개가 기본값으로 더해짐) `build\fin6a`와 `build\fin7` 확인 때는 43개 모두 같음 |
| `build\fin6a` 설치 | `build\fin5` 설치본과 다른 파일은 `presentations.txt`·`quick_strings.txt` 둘. 백업 `backup\final_2026-12-05_2`, 설치 뒤 차이 0 |
| `build\fin7` 설치 | `build\fin6a` 설치본과 다른 파일은 `presentations.txt` 하나. 백업 `backup\final_2026-12-05_3`, 설치 뒤 차이 0 |

## 6. 확인하지 못한 것

- 묶음 밖 시험 4건(`test_identity`·`test_semantic`·`test_port_items`·`test_port_resources`): 1~8단계 입력이 있어야 돌아 범위 밖
- 전체 빌드(1~18단계, `build_complete.ps1`)는 다시 돌리지 않음(체인 8b~18단계만)

## 출처

- 지적과 판정: 이 폴더의 `2_WORK.md`, `3_PROGRESS.md`
- 수정 지시서·보고서·재확인: `../11_fix/FIX_ORDER_<n>.md`, `FIX_REPORT_<n>.md`, `../11_fix/3_PROGRESS.md`
- 화면 대조: `../10_design/3_PROGRESS.md` 7~10절, `../10_design/4_RESULT.md`
- 시험 기록: `build\fin7\logs\summary.txt`, 캡처 `build\final\screens2\`, `build\final\agy3\screens\`, `build\final\fin7_screens\`(git 제외)
