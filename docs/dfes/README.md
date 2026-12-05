# 중립 세력 국가화(DFES) 문서

Dec 02, 2026 · @claude

중립 영웅이 있는 중립 세력 13개가 성·도시를 점령해 국가가 되고, 다시 중립으로 돌아가거나 멸망한다. 빌드 18단계(`tools/wbmerge/dfes_*.py`).

| 문서 | 내용 |
| --- | --- |
| `DFES_00_REVIEW.md` | 인계 확인, 설치본 실측, 제안서 검토와 추가로 찾은 문제 |
| `DFES_DECISIONS.md` | 사용자 결정과 구현 판단 |
| `DFES_01_DESIGN.md` | 상태·규칙·데이터·스크립트·화면 설계 |
| `DFES_02_PLAN.md` | 작업 단계와 시험 |
| `DFES_03_LOG.md` | 구현·설치·게임 확인 기록, 남은 것 |
| `DFES_05_RECHECK.md` | **새 세션 시작점**: 2026-12-02 재검수(결함 13건, 화면 3개, 리팩토링, 게임 확인) |
| `DFES_04_POWER_REVIEW.md` | 건국 뒤 유지력·확장력 검토(원인 10개, 개선안) |

설치 상태: 지금 설치본과 다시 만드는 법은 `HANDOFF.md` 1·2절이 기준이다. 2026-12-05 최종 빌드 `build\fin6a`에 18단계로 들어 있다. 문서 안의 설치본 이름(`dfes_15`·`dfes_17`·`fa4` 등)은 그때의 것이다.

## 출처

- 문서마다의 출처는 각 문서의 `## 출처` 절
- 코드: `tools/wbmerge/dfes_patch.py`와 `dfes_*.py`, 시험 `tools/wbmerge/test_dfes.py`
- 설치 상태: `HANDOFF.md` 1절
