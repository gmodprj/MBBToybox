# R01 진행 기록

Dec 15, 2026 · Codex

Warband 1.174 + WSE2 1.1.5.8 x64 + PoP 3.9.5 Complete. BLD-01 시험은 Python 3.14.3, PowerShell 7, 과거 orders2 입력과 임시 시험 모듈에서 수행했다.

## 진행

| 시각(KST) | 작업 | 결과와 근거 |
| --- | --- | --- |
| 14:42~14:43 | 원인과 호출 경로 확인 | validate.py는 errors 목록을 출력하고 정상 반환했다. chain.py의 py 함수와 build_complete.ps1의 Invoke-PyTool은 모두 종료 코드로 실패를 판단한다. |
| 14:44 | 새 회귀 시험을 먼저 실행 | 수정 전 실패 5건. 헤더 오류, 스크립트 개수 오류, 범위 밖 참조가 모두 종료 0이었다. 헤더 오류 시 체인이 정상 반환하고 PowerShell에서 다음 단계 표시도 출력했다. |
| 14:44~14:45 | 종료 코드 수정 후 재시험 | 진단과 참조 횟수를 출력한 뒤 errors가 있으면 1로 끝나게 했다. 동일 시험 실패 0건, test_build_tools.py 전체 통과. 설치 시험은 임시 게임 폴더를 썼다. |
| 14:45 | 기존 빌드 입력에서 검증기 재실행 | build/txt, orders2/09_pctf, base10b·11·12·14~24, module의 17개 모두 종료 0·오류 0·경고 0. orders2의 dpl_prio, prsnt_dpl, qstr_dpl_title 참조는 각각 2·26·7회다. |

## BLD-01 시험 방법

| 입력 | 검증기 | Python 체인과 PowerShell 호출부 |
| --- | --- | --- |
| 정상 임시 모듈 | 종료 0 | 두 경로 모두 계속 진행 |
| quick_strings 실제 0개, 헤더 1개 | 헤더 불일치 출력 후 종료 1 | 체인에서 SystemExit와 원인, PowerShell에서 실패 코드와 원인을 확인하고 다음 단계 표식이 없음을 검사 |
| scripts 실제 0개, 헤더 1개 | 개수 차이 출력 후 종료 1 | 검증기 직접 시험 |
| 범위 밖 태그가 있는 병종 참조 | 인덱스 오류 출력 후 종료 1 | 검증기 직접 시험 |
| 같은 번호의 태그가 없는 참조 | 경고 1건, 종료 0 | 기존 경고 정책 보존 |

PowerShell 시험은 원본 빌드 스크립트에서 Need와 Invoke-PyTool 두 함수만 추출해 실행한다. 실행 중인 Python으로 py.exe를 연결한 범위는 자식 PowerShell 프로세스뿐이다. 실제 설치 경로나 공유 빌드 중간 폴더를 변경하지 않는다.

로컬 근거는 `build/final3/check01/`의 before.log, after.log, build-tools.log, orders2.log, baselines.log, installed-before.log다. 시작 시 설치 계획은 변경·신규·게임 전용 검사 대상 0개였다.

## 출처

[착수 기록](00_START.md) · [빌드 도구 시험](../../../tools/wbmerge/test_build_tools.py) · [검증기 종료 처리](../../../tools/wbmerge/validate.py) · [기존 계획](../01_PLAN.md)
