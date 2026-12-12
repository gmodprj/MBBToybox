# G5 수정 결과 검토 — 지시서 4

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 어떤 상황에서 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 공통 6절·G5-01~G5-14 | E 시험 | 중 | `repo/docs/final2/fix/FIX_REPORT_4_SCREEN.md:71`, `repo/docs/final2/fix/FIX_REPORT_4_GEAR.md:78`, `repo/docs/final2/fix/FIX_REPORT_4_DOCS.md:49` | `FIX_COMMON.md` 6절은 한 벌을 모두 고친 뒤 전체 빌드와 전체 시험 묶음을 요구한다. 세 보고서는 이를 실행하지 않았다고 명시한다. 제공된 `tests/summary.txt`도 지시서 4 적용 전 `74cd3b2`의 결과이므로 최종 합침 상태를 검증하지 않는다. | 지시서 4의 세 수정이 모두 합쳐진 `repo/`로 전체 빌드를 만들고 `runall.sh` 전체 묶음을 실행하여 실패 0건과 최종 산출물 검증 결과를 기록한다. |

## 2. 지시와 다르게 한 것의 판정

- `FIX_REPORT_4_SCREEN.md:59` — `mini_chain.py`를 고치지 않고 실행 입력만 `fx1\base18`로 바꿈: **옳다**. 앞 수정이 합쳐진 기준점으로 번호를 비교하면서 도구에는 범위 밖 변경을 남기지 않았다.
- `FIX_REPORT_4_GEAR.md:82` — 이어 만들기 입력을 `fx1\base16`으로 바꿈: **옳다**.
- `FIX_REPORT_4_GEAR.md:83` — 17단계가 아니라 16단계부터 만듦: **옳다**. `oso_cheat.py`는 16단계에서도 `oso_patch.py`가 가져와 사용한다(`repo/tools/wbmerge/oso_patch.py:39`, `:213`).
- `FIX_REPORT_4_GEAR.md:84` — 계급 0은 장비를 벗긴 상태로 시험함: **옳다**. 같은 장비라 변경 없음으로 끝나는 경우를 피하고 실제 빈칸 채움 경로를 검증한다.
- `FIX_REPORT_4_GEAR.md:85` — 새 회귀 시험을 기존 변이 묶음에 넣지 않음: **옳다**. 새 시험은 정상 실행에서 별도로 호출되고(`repo/tools/wbmerge/test_omcs_gear.py:337~340`), 기존 변이 생성은 치트 훅이 없는 본문을 사용한다(`:343~355`).
- `FIX_REPORT_4_DOCS.md:53` — 날짜 주석의 보충 문구를 줄 끝이 아니라 해당 `야영 메뉴로` 바로 뒤에 둠: **옳다**. 원문을 삭제하지 않았고 보충 설명의 대상도 명확하다.

## 3. 최종 코드에서 이행을 확인한 항목

- `G5-01` — `repo/tools/wbmerge/sai_patch.py:121`, `:605`; 시험 `repo/tools/wbmerge/test_sai.py:983`, `:1125`.
- `G5-02` — `repo/tools/wbmerge/rtc_patch.py:385`, `:1232`; 시험 `repo/tools/wbmerge/test_rtc.py:1908~1909`. `esc` 사용처도 설정 화면 한 곳뿐이다.
- `G5-03` — `repo/tools/wbmerge/test_dpl.py:1393~1395`; 원래 밝은 색 생성은 `repo/tools/wbmerge/dfes_dsl.py:64~65`, `dfes_raid.py:35~37`.
- `G5-04` — `repo/HANDOFF.md:222`; 정의 근거 `repo/tools/wbmerge/rtc_patch.py:296~298`.
- `G5-05` — `repo/tools/wbmerge/dpl_patch.py:6`, `repo/tools/wbmerge/README.md:51`, `repo/docs/dpl/DPL_02_LOG.md:12`; 수 단정 `repo/tools/wbmerge/test_dpl.py:1563`.
- `G5-06` — `repo/docs/nfr/NFR_01_DESIGN.md:23`; 변수 목록 `repo/tools/wbmerge/sai_patch.py:33`, `:39~44`.
- `G5-07` — `repo/tools/wbmerge/README.md:33`, `:35`; 실제 입력 정의 `repo/tools/wbmerge/chain.py:8`, `:30`, `runall.sh:4`, `:10`.
- `G5-08` — `repo/docs/ui/03-layout-spec.md:9`, `:40`; `04-interaction-contracts.md:7`, `:23`; `08-implementation-tracking.md:91`; `repo/docs/oso/OSO_10_UI_UX.md:54`. 실제 이름·이동은 `repo/tools/pctf/pctf_const.py:385`, `:705`, `core_patch.py:323`, `pctf_screens.py:480`.
- `G5-09` — `repo/tools/wbmerge/nfr_logic.py:191`.
- `G5-10` — `repo/docs/final2/fix/FIX_REPORT_V035.md:9`.
- `G5-11` — 훅 `repo/tools/wbmerge/oso_cheat.py:125~127`; 비용 판정·차감 흐름 `repo/tools/wbmerge/omcs_gear.py:138~148`; 시험 `repo/tools/wbmerge/test_omcs_gear.py:253~268`, `:329~330`; 문서 `repo/docs/oso/OSO_20_ORDERS_RECHECK.md:78`.
- `G5-12` — 비용 0 분기 `repo/tools/wbmerge/omcs_gear.py:118~130`, `:148`; 한 칸·일괄 알림 시험 `repo/tools/wbmerge/test_omcs_gear.py:253~265`, `:269~273`.
- `G5-13` — `repo/docs/oso/OSO_24_CK_STATS.md:64`; 실제 예약 범위 `repo/tools/wbmerge/port_features.py:50`, 정의 `oso_ckstat.py:23~24`.
- `G5-14` — `repo/tools/pctf/trees/README.md:22`; 인자 요구 `repo/tools/pctf/test_tree_cfg.py:27~29`.

## 4. 확인하지 못한 것

- 생성된 모듈 txt와 게임 캡처가 없어 `G5-01`·`G5-02`·`G5-11`·`G5-12`의 실제 게임 표시와 동작은 확인하지 못했다.
- `tests/summary.txt`는 모든 종료 코드가 0이지만 파일 자체가 지시서 4 적용 전 결과라고 밝힌다. 최종 합침 상태의 전체 시험 결과는 확인하지 못했다.
- 기준 모듈과 최종 생성 모듈의 이름 목록·번호 비교는 보고서의 기록만 확인했다. 산출물이 없어 독립적으로 재검증하지 못했다.
- `ORDER4.diff`에는 커밋 제목·본문이나 커밋 경계가 없어 단위별 커밋 순서와 메시지는 확인하지 못했다.

## 5. 검토 범위

모두 읽음:

- `diff/ORDER4.diff` 전체. `diff/V035.diff`와 `diff/V057.diff`는 이 작업 폴더에 없음.
- `fix/FIX_ORDER_4.md`, `fix/FIX_COMMON.md`, `fix/FIX_REPORT_4_SCREEN.md`, `FIX_REPORT_4_GEAR.md`, `FIX_REPORT_4_DOCS.md`.
- `tests/summary.txt`, `work/RULES2.md`.
- diff가 고친 최종 `repo/` 파일 전부와 보고서 사본.
- 직접 닿는 생성·시험 흐름: `omcs_patch.py`, `oso_patch.py`, `dpl_ui.py`, `dpl_dfes.py`, `dfes_raid.py`, `dfes_dsl.py`, `dfes_data.py`, `chain.py`, `runall.sh`, `port_features.py`, `oso_ckstat.py`, `pctf_const.py`, `core_patch.py`, `pctf_screens.py`, `test_core.py`, `test_tree_cfg.py`의 관련 부분.
