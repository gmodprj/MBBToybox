# DFES 02 — 작업 계획

Dec 01, 2026 · @claude

| 단계 | 내용 | 통과 조건 |
| --- | --- | --- |
| 1 | 구간 변환기 `dfes_ranges.py`와 사용처 목록 | 목록 대조, 건너뛴 사유 기록, `validate.py` 오류 0 |
| 2 | 데이터 `dfes_data.py`(세력·병종·틀), 스크립트 `dfes_scripts.py`, 화면 `dfes_ui.py`, 조립 `dfes_patch.py` | `validate.py` 오류 0 |
| 3 | 시험 `test_dfes.py`: 변환기 진리표, 상태 전이 전부, 영주 신분, 문화권, 관계, 재생성 차단, 일부러 고장 낸 변환 검출 | 모두 통과 |
| 4 | `chain.py`·`build_complete.ps1`에 18단계 | 17단계까지 txt 변화 0 |
| 5 | 백업 → 설치 → 게임 확인 한 번(`p23`, 저장 안 함) | 스크립트 오류 0, 세이브 해시 그대로 |
| 6 | 문서·인계·커밋 | `docs/review-checklist.md` |

원칙: 새 레코드는 목록 끝에만, 단순 트리거는 더하지 않음, 변수 base 2700, 기존 단계의 출력은 바꾸지 않음.
