# 수정 작업과 재확인 계획

Dec 04, 2026 · @claude

최종 검수에서 확정한 지적을 하위 세션이 고치고 이 세션이 다시 확인하는 절차다. 기준 빌드 `build\ps3`, 기준일 2026-12-04.

## 1. 지시서

| 순서 | 지시서 | 내용 | 브랜치 | 보고 |
| --- | --- | --- | --- | --- |
| 1 | `FIX_ORDER_1.md` | 코드 결함 44건(단위 1~9) | `fix/final-audit-1` | `FIX_REPORT_1.md` |
| 2 | `FIX_ORDER_5.md` | 코드 검수에서 남겼던 지적 31건과 지시서 1 재확인에서 나온 4건 | `fix/final-audit-5` | `FIX_REPORT_5.md` |
| 3 | `FIX_ORDER_4.md` | 화면 수정: PCTF, 전체 아이템 상점, 보석 주머니, pandol 기능, Pendor Tweaks, DFES | `fix/final-audit-4` | `FIX_REPORT_4.md` |
| 4 | `FIX_ORDER_3.md` | 화면 수정: OSO, OMCS(OSX-C02·C03 포함) | `fix/final-audit-3` | `FIX_REPORT_3.md` |
| 5 | `FIX_ORDER_2.md` | 문서 정정(단위별 `3_PROGRESS.md` 2-2절의 `FIX-2`, 수정 3~5로 바뀐 결정과 한계) | `fix/final-audit-2` | `FIX_REPORT_2.md` |
| 6 | `FIX_ORDER_6.md` | 재확인 뒤에 남은 다섯 건(계획을 세운 뒤에 더함) | `fix/final-audit-6` | `FIX_REPORT_6.md` |
| 7 | `FIX_ORDER_7.md` | 화면 재검수의 새 지적(DSN-42~65)과 추가 작업 Task 7-A·7-B·7-C(계획을 세운 뒤에 더함) | `fix/final-audit-7`, `fix/final-audit-8` | `FIX_REPORT_7.md` |
| 8 | `FIX_ORDER_8.md` | 수정 7 뒤 화면 확인에서 나온 두 건(DSN-66·67)과 추가 작업 Task 8-C(1차 마무리 뒤 사용자 결정으로 더함. 모으는 곳은 `docs/final-audit-2`) | `fix/final-audit-9`, `fix/final-audit-10` | `FIX_REPORT_8.md` |

맡는 쪽은 모두 하위 작업자다. 하위 세션 시작 도구가 거부되어 하위 에이전트로 진행한다. 지시서들이 같은 파일과 같은 작업 폴더를 쓰므로 한 번에 하나씩 차례로 돌리고, 앞 지시서가 재확인을 통과해 `docs/final-audit`에 병합된 뒤 그 커밋에서 다음 브랜치를 만든다. 작업자가 일하는 동안 이 세션은 추적 파일을 고치거나 커밋하지 않는다. 문서 정정은 설치본 이름이 문서에 들어가므로 설치와 게임 확인 뒤에 한다.

2026-12-04 사용자 지시("남긴 것도 전부 지시서에 추가해서 수정")로 처음에 남겼던 지적을 다시 판정해 지시서 3을 둘로 나누고(3·4) 지시서 5를 더했다. 재판정 기록은 `3_PROGRESS.md` 2절.

## 2. 재확인 (이 세션)

1. 커밋 범위: `git log docs/final-audit..fix/final-audit-<n>`이 지시서 범위 안인지, 지시하지 않은 파일이 바뀌지 않았는지.
2. diff: 항목마다 지시와 맞는지, 기존 레코드의 순서·번호가 그대로인지.
3. 시험: 전체 시험과 묶음 밖 시험을 이 세션이 새로 만든 체인 빌드에서 직접 다시 돌린다. diff는 읽기 전용 검토 에이전트에게도 따로 읽힌다(작업자 보고와 이 세션의 판단에 기대지 않는 눈).
4. 빌드 비교: 새 빌드와 `build\ps3\module`의 txt 차이가 보고서와 맞는지.
5. 인접 저장소(`E:\Toybox's\MB2B Toybox`)에 낯선 브랜치·커밋이 없는지.

통과하면 `docs/final-audit`에 병합한다. 미통과면 원인을 `3_PROGRESS.md`에 적고 그 항목만 다시 넘긴다.

## 3. 설치와 게임 확인

통과한 빌드의 변경 파일 목록을 사용자에게 보이고 확인을 받은 뒤 설치한다(백업 먼저, 체인 `module.ini`는 설치하지 않음). 게임 확인은 `p23`에서 한 번에 하고 저장하지 않는다. 세이브·WSE 해시를 전후로 비교한다.
