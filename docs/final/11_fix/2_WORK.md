# 수정 작업 문서 목록

Dec 05, 2026 · @claude

수정 작업의 작업 문서는 지시서(`FIX_ORDER_<n>.md`, 이 세션이 씀)와 보고서(`FIX_REPORT_<n>.md`, 하위 작업자가 씀)다. 이 문서는 그 여덟 벌이 무엇을 다뤘고 어느 브랜치·병합 커밋으로 들어갔는지를 모은 목록이다. 기준 빌드 `build\ps3`, 최종 빌드 `build\fin7`(앞 설치본 `build\fin6a`), 기준일 2026-12-05.

## 1. 지시서와 보고서

실행한 순서대로 적었다. 번호는 지시서를 쓴 순서라 실행 순서와 다르다.

| 순서 | 지시서 | 다룬 것 | 브랜치 | 보고서 | 병합 커밋 |
| --- | --- | --- | --- | --- | --- |
| 1 | `FIX_ORDER_1.md` | 코드 결함 44건(단위 1~9) | `fix/final-audit-1` | `FIX_REPORT_1.md` | `f7a8847` |
| 2 | `FIX_ORDER_5.md` | 코드 검수에서 남겼다가 수정으로 재판정한 31건, 지시서 1 재확인에서 나온 4건, 재확인 중 더한 1건 | `fix/final-audit-5` | `FIX_REPORT_5.md` | `3f1f118` |
| 3 | `FIX_ORDER_4.md` | 화면 수정 16건: PCTF, 전체 아이템 상점, 보석 주머니, pandol 기능, Pendor Tweaks, DFES. 병종 기본 이름 1,081개 | `fix/final-audit-4` | `FIX_REPORT_4.md` | `df7b305` |
| 4 | `FIX_ORDER_3.md` | 화면 수정 39건 + 추가 작업 6건: OSO, OMCS | `fix/final-audit-3` | `FIX_REPORT_3.md` | `5300ea4` |
| 5 | `FIX_ORDER_2.md` | 문서 정정 99건 | `fix/final-audit-2` | `FIX_REPORT_2.md` | `ba0d904` |
| 6 | `FIX_ORDER_6.md` | 재확인 뒤에 남은 다섯 건(PF-D09, DSN-41b, 인계 문서 절 번호 등) | `fix/final-audit-6` | `FIX_REPORT_6.md` | `13efef4` |
| 7 | `FIX_ORDER_7.md` | 재검수의 새 지적 22항목(DSN-42~63), 추가 작업 Task 7-A(DSN-53 (나)·60의 방법, DSN-64·65), Task 7-B(아이콘 시험의 기대값) | `fix/final-audit-7` | `FIX_REPORT_7.md` | `33756ac` |
| 8 | `FIX_ORDER_7.md` 5절의 Task 7-C | 인자 없이 돌리는 시험 13개의 기본 입력을 `build\fin6a`로 | `fix/final-audit-8` | `FIX_REPORT_7.md` 8절 | `a918f9f` |
| 9 | `FIX_ORDER_8.md` | 수정 7 뒤 화면 확인에서 나온 두 건: DSN-66(기사단 순찰대의 추적 세력 줄 구분선), DSN-67(PCTF 장비 편집 하단 바의 아이콘 간격). 1차 마무리 뒤 사용자 결정으로 더함 | `fix/final-audit-9` | `FIX_REPORT_8.md` | `90fd295` |
| 10 | `FIX_ORDER_8.md` 4절의 Task 8-C | 인자 없이 돌리는 시험 13개의 기본 입력을 `build\fin7`로 | `fix/final-audit-10` | `FIX_REPORT_8.md` 5절 | `3a70a96` |

## 2. 그 밖의 작업 문서

| 문서 | 내용 |
| --- | --- |
| `INGAME_CHECK.md` | 게임에서 볼 것의 목록(이 세션이 씀). 결과는 `3_PROGRESS.md` 3-7절과 3-9절. 수정 8의 두 화면은 3-11절 |
| `1_PLAN.md` | 위임과 재확인의 절차 |
| `3_PROGRESS.md` | 시간순 기록, 재판정, 지시서별 재확인 판정, 설치와 게임 확인, 미통과 원인 |
| `4_RESULT.md` | 결과 요약 |

## 3. 위임 방식

- 수정은 모두 하위 에이전트가 했다. 사용자 지시는 하위 세션이었지만 하위 세션 시작 도구가 거부되어 하위 에이전트로 바꿨다(`1_PLAN.md` 1절).
- 지시서마다 범위 고정 문구(이 작업만, 끝나면 보고하고 정지, 명세에 없는 것은 `NEEDS_CONTEXT`)와 절대경로 규칙을 넣었다.
- 작업자는 자기 브랜치에 커밋만 하고 병합하지 않았다. 병합은 이 세션이 재확인(커밋 범위, diff, 빌드 비교, 전체 시험, 인접 저장소) 뒤에 `--no-ff`로 했다.

## 출처

- 이 폴더의 `FIX_ORDER_1.md`~`FIX_ORDER_8.md`, `FIX_REPORT_1.md`~`FIX_REPORT_8.md`
- 병합 기록: `git log --merges develop..docs/final-audit`(병합 전 기준). 순서 9·10은 1차 마무리 뒤라 `docs/final-audit-2`에 모았다
