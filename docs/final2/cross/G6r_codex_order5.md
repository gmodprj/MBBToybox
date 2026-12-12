# G5 수정 결과 검토 — 지시서 5

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 어떤 상황에서 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | NFR·W6 | D 범위 밖 변경 | 하 | `repo/docs/nfr/NFR_PLAN.md:115-118` | W6의 허용 파일에 포함되지 않은 `NFR_PLAN.md`에 현재 스크립트 매개변수 설명을 추가했다. NFR 문서 수정 대상으로 지정된 파일은 `NFR_01_DESIGN.md`였으며, 이 계획 문서의 변경은 지시된 범위를 벗어난다. | `NFR_PLAN.md:115-118`에 추가한 괄호 안의 현재 매개변수 설명을 되돌리고, 필요한 설계 설명은 허용된 `NFR_01_DESIGN.md`에만 둔다. |

## 2. 지시와 다르게 한 것의 판정

- `FIX_REPORT_5_NFR.md`의 W1·W3·W5에 관한 “지시와 다르게 한 것은 없다”: 옳다.
- 같은 보고서의 W6 부분에서 밝힌 `NFR_PLAN.md` 매개변수 설명 추가: 틀렸다(1절 1번). 변경 사실은 보고했지만 허용 범위 밖 변경이다.
- `FIX_REPORT_5_PCTF.md`에서 `STAT_ROWS` 스키마 이름과 CLI·내부 기술 용어를 그대로 둔 것: 옳다. W2·W8은 화면 표시명과 지정된 문서 문구만 바꾸도록 했다.
- `FIX_REPORT_5_OSO.md`에서 `OSO_07_TRAINING.md`의 계산 설명인 “훈련 스킬 x 설정값”과 코드 주석을 그대로 둔 것: 옳다. 지정된 화면 문구와 동일한 문장이 아니다.

## 3. 최종 코드에서 이행을 확인한 항목

- W1 — `repo/tools/wbmerge/nfr_logic.py:166-200`, `repo/tools/wbmerge/nfr_logic.py:214-229`, `repo/tools/wbmerge/nfr_patch.py:37-40`
- W2 — `repo/tools/pctf/pctf_const.py:174-176`, `repo/tools/pctf/pctf_const.py:468`
- W3 — `repo/tools/wbmerge/nfr_logic.py:196-200`, `repo/tools/wbmerge/nfr_logic.py:243-244`
- W4 — `repo/tools/wbmerge/oso_orders.py:198`
- W5 — `repo/tools/wbmerge/nfr_patch.py:49-51`, `repo/tools/wbmerge/nfr_patch.py:173-179`
- W6 — `repo/tools/wbmerge/nfr_data.py:112`, `repo/tools/wbmerge/nfr_data.py:119`, `repo/tools/wbmerge/nfr_logic.py:202-206`, `repo/tools/wbmerge/nfr_patch.py:199-238`
- W7 — `repo/tools/wbmerge/oso_screens.py:516-518`
- W8 — `repo/tools/pctf/pctf_const.py:176`, `repo/tools/wbmerge/tweaks.json:18`, `repo/tools/wbmerge/ptw_tweaks.py:400-403`, `repo/tools/wbmerge/oso_const.py:383`, `repo/tools/wbmerge/oso_const.py:633`

## 4. 확인하지 못한 것

- 생성된 모듈 txt, 원본 모듈, 게임 캡처가 없으므로 실제 게임에서의 W1~W8 표시·색상·배치와 컴파일된 레코드는 확인하지 못했다.
- `tests/summary.txt`의 결과는 지시서 5 적용 전 결과이다. 보고서에 기록된 개별 시험 성공은 해당 실행 로그나 산출물이 없어 독립적으로 확인하지 못했다.
- W6의 13개 메뉴·20개 호출 지점은 생성기와 시험의 정적 단정으로 확인했지만, 실제 원본 메뉴를 합친 생성 결과에서의 개수와 전체 quest 종료 스크립트 실행 뒤 슬롯 해제는 확인하지 못했다.
- `diff/ORDER5.diff`에는 커밋별 제목·본문 구분이 없어 커밋 순서와 개별 커밋 설명은 확인하지 못했다.
- `diff/V035.diff`와 `diff/V057.diff`는 작업 폴더에 없었다.

## 5. 검토 범위

전체를 읽은 파일:

- `fix/FIX_ORDER_5.md`
- `fix/FIX_COMMON.md`
- `fix/FIX_REPORT_5_NFR.md`
- `fix/FIX_REPORT_5_PCTF.md`
- `fix/FIX_REPORT_5_OSO.md`
- `diff/ORDER5.diff`
- `tests/summary.txt`

최종 상태에서 변경 부분과 그 직접 호출·시험 범위를 읽은 파일:

- `repo/tools/wbmerge/nfr_data.py`
- `repo/tools/wbmerge/nfr_logic.py`
- `repo/tools/wbmerge/nfr_patch.py`
- `repo/tools/wbmerge/test_nfr.py`
- `repo/tools/pctf/pctf_const.py`
- `repo/tools/pctf/test_core.py`
- `repo/tools/wbmerge/oso_const.py`
- `repo/tools/wbmerge/oso_orders.py`
- `repo/tools/wbmerge/oso_screens.py`
- `repo/tools/wbmerge/test_oso.py`
- `repo/tools/wbmerge/test_oso_orders.py`
- `repo/tools/wbmerge/ptw_tweaks.py`
- `repo/tools/wbmerge/test_ptw_tweaks.py`
- `repo/tools/wbmerge/tweaks.json`
- `repo/docs/FEATURES.md`
- `repo/docs/nfr/NFR_01_DESIGN.md`
- `repo/docs/nfr/NFR_PLAN.md`
- `repo/docs/pendor-tweaks-design.md`
- `repo/docs/oso/OSO_07_TRAINING.md`
- `repo/tools/wbmerge/third_party/wreck/header_operations.py`

대형 생성기·시험 파일은 전체가 아니라 `ORDER5.diff`에서 바뀐 모든 구간과 그 변경이 직접 닿는 정의·호출·단정 구간까지 읽었다.