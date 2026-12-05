# 중립 세력 국가화(DFES) 최종 검수 진행 기록

Dec 04, 2026 · @claude

`2_WORK.md`의 지적(코드 7건, 문서 10건, 시험·게임 미확인 22건, 정리 후보 6건)을 이 세션이 다시 확인해 판정한 기록이다. 수정 왕복은 3절에 이어 적는다.

## 1. 시간순 기록

| 때 | 일 |
| --- | --- |
| 2026-12-04 | 검수자가 `2_WORK.md` 작성(읽기 전용) |
| 2026-12-04 | 전체 시험 40건 통과(`build\final\base_logs`), 묶음 밖 시험 11건 통과·4건은 인자가 필요한 1~8단계 시험이라 범위 밖(`build\final\extra_logs`) |
| 2026-12-04 | 게임에서 전 화면 캡처(`build\final\screens`, 97장). 세이브 3개·WSE 파일 43개는 게임 전과 같음 |
| 2026-12-04 | 지적 판정(2절) |
| 2026-12-04 | 수정 지시서 1 재확인 통과, `docs/final-audit`에 병합. 남긴 코드 지적 재판정(3절) |
| 2026-12-04 | 수정 지시서 5 재확인 통과, `docs/final-audit`에 병합(3절) |

## 2. 판정

확인 방법: `직접`은 이 세션이 인용된 코드 줄이나 설치본 txt·게임 캡처를 직접 대조한 것, `인용`은 검수자가 적은 `파일:줄` 근거를 받아들인 것이다. `인용` 항목은 수정 세션이 고치기 전에 재현 시험을 쓰고, 이 세션이 diff에서 다시 본다.

### 2-1. 코드 결함

| ID | 심각도 | 내용 | 판정 | 확인 | 조치 | 사유 |
| --- | --- | --- | --- | --- | --- | --- |
| DFES-C01 | 하 | 루피오 부대의 세력이 재중립화 때 돌아오지 않는다. `pt_barclay_rufio` 틀의 세력은 `fac_outlaws`인데 건국 때 `party_set_fa… | 확정 | 인용 | FIX-1 |  |
| DFES-C02 | 중 | 플레이어의 성·도시 감옥에 든 중립 영웅이 지도에 또 나올 수 있다. 재중립화 때 `dfes_dismiss` 둘째 가지가 감옥에 든 영웅의 슬롯 8을 -1로 하… | 확정 | 직접 | FIX-1 |  |
| DFES-C03 | 하 | 무너진 뒤 남는 부대가 있다. `dfes_fall`은 전투 중이 아닌 상단만 지우고, `dfes_sweep`은 틀 `pt_sea_raider_army`~`pt_… | 확정 | 인용 | 수정(FIX-5) | 전투 중이던 상단과 구간 밖 틀의 부대가 남는 한계. 문서에 적는다. 처음 판정은 남김, 2026-12-04 사용자 지시로 수정 대상이 됨(`../11_fix/FIX_ORDER_5.md`) |
| DFES-C04 | 하 | 재중립화 때 전투 중이던 가신이 져서 AI 영주의 포로가 된 뒤 다시 건국하면, `dfes_appoint`가 슬롯 8을 -1로 하고(플레이어 감옥만 확인) 새… | 보류 | 인용 | 수정(FIX-5) | 코드 경로만 따라간 추정. 처음 판정은 남김, 2026-12-04 사용자 지시로 수정 대상이 됨(`../11_fix/FIX_ORDER_5.md`) |
| DFES-C05 | 하 | 거점 슬롯 792(주인 없이 지난 시간)가, 72시간이 차기 전에 다른 경로로 주인이 생기면 0으로 돌아가지 않는다. 다음에 비었을 때 72시간보다 짧게 기다린다 | 확정 | 인용 | FIX-1 |  |
| DFES-C06 | 하 | 아이콘 16개 가운데 `peace`·`target`은 화면 어디서도 쓰지 않는다 | 확정 | 인용 | 남김 | 아이콘 묶음을 다시 만들 때 뺀다. 지금 빼면 메시 번호가 밀린다. 2026-12-04 재판정에서도 그대로 둠(`../11_fix/FIX_ORDER_5.md` 8절) |
| DFES-C07 | 하 | OSO `RAIDER_FACS`에 DFES 세력 6개(rebel_peasants, robber_knights, mett_renegades, jatu, heret… | 확정 | 인용 | 남김 | 국가가 된 뒤에도 적대인 세력의 부대를 순찰대가 치는 것은 자연스러운 동작으로 본다. 동작을 문서에 적는다. 2026-12-04 재판정에서도 그대로 둠(`../11_fix/FIX_ORDER_5.md` 8절) |

### 2-2. 문서 정합성

| ID | 심각도 | 위치 | 내용 | 판정 | 조치 |
| --- | --- | --- | --- | --- | --- |
| DFES-D01 | 중 | `HANDOFF.md:393`, `docs/dfes/DFES_05_RECHECK.md:5` | '지금 설치본은 fa4'라고 적혀 있다. 지금 설치본은 `build\ps3\module`이다 | 확정(인용) | FIX-2 + 최종 문서 |
| DFES-D02 | 중 | `docs/dfes/DFES_05_RECHECK.md:104` | 되돌리기 순서가 `backup\firearm_2026-12-02` → `ei_2026-12-02`까지만 있다. 그 뒤 설치가 더 쌓여(`backup\orders… | 확정(인용) | FIX-2 |
| DFES-D03 | 하 | `docs/dfes/DFES_01_DESIGN.md:69` | '예비 칸(2709~2715)'이라고 적혀 있다. 실제로 쓴 변수 7개는 2708~2714이고 2715는 남은 `dfes_pad_v7`이다 | 확정(인용) | FIX-2 |
| DFES-D04 | 중 | `HANDOFF.md:399`, `docs/dfes/DFES_05_RECHECK.md:78`, `docs/… | '변이 793개 중 39개를 못 잡음'은 시험 보강(커밋 0abf988) 직전에 잰 값이고 그 뒤 화면 변경(커밋 af15a96)까지 다시 재지 않았다. 39개… | 확정(인용) | FIX-2 + 최종 문서 |
| DFES-D05 | 하 | `HANDOFF.md:396` | '0(부대 크기는 100)이면 원본'은 설정마다 맞지 않는다. 활동 시작일 0은 '바로 활동', 필요 전력은 최소 50, 주둔군 0은 '주둔군 없음'이고, 국가… | 확정(인용) | 최종 문서(이 세션) |
| DFES-D06 | 하 | `docs/dfes/DFES_03_LOG.md:14,27` | 바뀐 txt 11개(지금 12개, `meshes.txt` 포함), 스크립트 40개(지금 45개) | 확정(인용) | FIX-2 |
| DFES-D07 | 하 | `tools/wbmerge/test_dfes.py:13`, `HANDOFF.md` 5-9절 시험 행 | 시험의 기본 입력이 옛 17단계인 `build\rv11\module`이다. 문서에는 입력이 적혀 있지 않다. 지금 기준 입력은 `build\ps3\base17`… | 확정(인용) | FIX-2 + 최종 문서 |
| DFES-D08 | 하 | `docs/review/antigravity/review_dfes_code.md`, `review_dfes… | 본문 링크가 `file:///E:/.../build/dfes_review/...`(git 제외, 지울 후보)를 가리킨다 | 확정(인용) | FIX-2 |
| DFES-D09 | 하 | `docs/dfes/DFES_05_RECHECK.md:49-58` | Antigravity 지적 가운데 판정이 적히지 않은 것이 있다: 코드 15(b), 18(죽은 연산), ?3, ?4, ?6, ?7, ?8, ?9, ?10, 화면… | 확정(인용) | FIX-2 |
| DFES-D10 | 하 | `HANDOFF.md:484`, `docs/dfes/DFES_05_RECHECK.md:60-71,94-10… | DFES 화면의 목록 바탕을 `list_well`로 바꾼 일(`dfes_ui.py:243,247`, 커밋 af15a96)과 '못 본 것: DFES 화면의 목록… | 확정(인용) | FIX-2 + 최종 문서 |

`최종 문서(이 세션)`은 인계 문서(`HANDOFF.md`)·규칙 문서·게임별 문서를 마지막에 다시 정리할 때 반영한다. `FIX-2`는 문서 정정 지시서로 하위 세션에 넘긴다.

### 2-3. 시험 공백·게임 미확인

22건. 모두 게임에서 다시 볼 수는 없으므로 다음처럼 나눈다.

- 수정으로 바뀌는 경로와 `중` 이상 결함의 재현 경로: 최종 게임 확인에서 본다(`4_RESULT.md`).
- 나머지: `미확인`으로 최종 기능 정의 문서(`docs/FEATURES.md`)의 기능별 확인 상태에 옮긴다. 낡은 `미확인`(뒤에 확인된 것)은 문서 정정에서 지운다.

### 2-4. 정리 후보

| ID | 대상 | 판정 |
| --- | --- | --- |
| DFES-X01 | `tools/wbmerge/dfes_probe.py`, `dfes_probe2.py` | 남김(지우면 번호·시험이 바뀜) 또는 FIX-1에서 주석만 정리 |
| DFES-X02 | 아이콘 `peace`·`target`(`dfes_ui.py:677`) | 남김(지우면 번호·시험이 바뀜) 또는 FIX-1에서 주석만 정리 |
| DFES-X03 | `build\dfes_1~14` 등 옛 빌드 폴더, `build\dfes_test.log`, `build\dfes_test2.log` | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| DFES-X04 | `HANDOFF.md:393`, `DFES_05_RECHECK.md:5,104`의 `fa4`·되돌리기 서술 | 문서 정리 단계에서 반영(낡은 문서는 보관 표시) |
| DFES-X05 | `tools/wbmerge/dfes_patch.py:165`의 `--update-layout` | 남김(지우면 번호·시험이 바뀜) 또는 FIX-1에서 주석만 정리 |
| DFES-X06 | `docs/review/antigravity/review_dfes_*.md`의 `file:///` 링크 | 문서 정리 단계에서 반영(낡은 문서는 보관 표시) |

### 2-5. 집계

코드 7건: 수정(FIX-1) 3, 화면 수정(FIX-3) 0, 남김 4, 기각 0. 문서 10건: 문서 정정(FIX-2) 9, 최종 문서에서 반영 1.

2026-12-04 재판정: 남김 2건을 수정(FIX-5)으로 옮겼다(DFES-C03, DFES-C04). 위 집계의 남김은 처음 판정의 수다.

## 3. 수정 왕복

수정 지시서와 재확인 결과는 `../11_fix/3_PROGRESS.md`에 모으고, 이 단위에 해당하는 결과만 아래에 옮긴다.

| 때 | 지시서 | 결과 | 재확인 판정 |
| --- | --- | --- | --- |
| 2026-12-04 | `FIX_ORDER_1.md` | 3건 수정(커밋 `406a5a4`, `../11_fix/FIX_REPORT_1.md`). | 통과: 이 세션이 새로 만든 체인 빌드(`build\finv1`)에서 전체 시험 54건 실패 0건, `test_port_features` 통과, 작업자 빌드(`build\fin1`)와 txt 동일, 독립 diff 검토 문제 0건, 레코드 수·순서와 `variables.txt` 불변 |
| 2026-12-04 | `FIX_ORDER_5.md` | 남김에서 수정으로 재판정한 2건 수정(DFES-C03, DFES-C04. 커밋 `2eacc8a`, `../11_fix/FIX_REPORT_5.md`). DFES-C03은 `dfes_sweep`에 따로 한 블록(국가·위기가 아닌 상태에서 그 세력의 상단을 지움, 전투 중이면 둠) | 통과: 이 세션이 새로 만든 체인 빌드(`build\finv2`)에서 전체 시험 54건 실패 0건, `test_port_features`(남은 범위 경고 0건)·`test_build_tools` 통과, 작업자 빌드(`build\fin2`)와 파일 단위로 동일, 레코드 수·순서 불변, `variables.txt`는 채움 칸 6개 이름만 바뀜, 독립 diff 검토(앞 네 커밋·뒤 세 커밋) 문제 0건. 추가 수정 PF-N03 뒤 빌드 `build\fin2b`는 번역 csv 한 줄씩만 다름 |
| 2026-12-04 | `FIX_ORDER_4.md` | 화면 수정(DSN-21c 커밋 `481d211`, DSN-34 커밋 `29dd856`, `../11_fix/FIX_REPORT_4.md`): 복귀 버튼 `세력 목록으로`·`Esc: 목록으로`. DSN-34는 지시서의 통과 조건이 고치기 전부터 참이어서 `NEEDS_CONTEXT`로 돌아왔고, 명세를 바꿔 세력 상세의 대기 모래시계 두 곳만 한 단계 짙은 색(`THIN_MUTED` `0x2B1D12`)으로 고침 | 통과: 이 세션이 새로 만든 체인 빌드(`build\finv3`)에서 전체 시험 54건 실패 0건, `test_port_features`·`test_build_tools` 통과, 작업자 빌드(`build\fin3`)와 213개 파일 동일, 독립 diff 검토 문제 0건, `build\fin2b`와 레코드 이름 순서·`variables.txt` 동일(`../11_fix/3_PROGRESS.md` 3-3절). 게임 화면 대조는 `../11_fix/INGAME_CHECK.md` 3-4절 추가 수정 뒤의 `build\fin3b`는 `build\finv3`과 `presentations.txt`의 색 값 두 곳, `troops.txt`의 이름 칸만 다르고 이 세션이 돌린 `test_dfes.py` 4조각 통과 |
| 2026-12-05 | `FIX_ORDER_2.md` | 문서 지적 9건 수정(커밋 `5d1bde6`, 1-8절). 변이 전수 810개 가운데 못 잡은 29개를 `DFES_05_RECHECK.md` 5-1절에 스크립트별로 적음. 그대로 두는 DFES-C06·C07을 알려진 한계에 적음(`417997a`). 옛 로그 폴더 삭제는 하지 않음 | 통과: 이 세션이 그 브랜치의 소스로 만든 `build\finv5pre`가 `build\fin4c`와 213개 파일 동일, `tools\` 변경은 시험 기본 입력과 주석뿐, 독립 문서 검토 문제 0건(수치 표본 42곳 일치), `../11_fix/3_PROGRESS.md` 3-5절. 인계 문서 쪽은 새 `HANDOFF.md`에 반영 |
