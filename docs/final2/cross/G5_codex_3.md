# G5 수정 결과 검토 — DPL(외교와 세력 규칙), NFR(중립 국가)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 어떤 상황에서 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | DPL·`R2-WB12` | C 합침·문서 | 하 | `repo/tools/wbmerge/dpl_patch.py:6`, `repo/tools/wbmerge/README.md:51`, `repo/tools/wbmerge/dpl_patch.py:248`, `repo/tools/wbmerge/dpl_patch.py:258-260`, `repo/tools/wbmerge/test_dpl.py:1562-1570` | 최종 생성기는 영주·귀부인별 선택지 2줄과 답 3줄, 합계 10줄을 추가하고 시험도 정확히 10줄을 단정한다. 그러나 생성기 머리말과 도구 README는 현재도 `대화 8`·`대화 상태 2와 8줄`이라고 적어 최종 코드와 어긋난다. | `dpl_patch.py` 머리말과 `tools/wbmerge/README.md`의 현재 사양을 모두 `대화 10`으로 맞춘다. 날짜가 붙은 과거 구현 기록은 공통 규칙대로 원문을 덮어쓰지 않는다. |

## 2. 지시와 다르게 한 것의 판정

- `FIX_REPORT_1_DPL` — `DPL-C20` 시험에서 물건 번호 1 사용: **옳다**. 비우기 판정에는 물건 번호 자체가 영향을 주지 않는다.
- `FIX_REPORT_1_DPL` — `DPL-C13` 진리표 사례 추가: **옳다**. 지시된 경계를 약화하지 않고 구간 밖·다른 병종까지 강화했다.
- `FIX_REPORT_1_DPL` — `DPL-C11` 조건 사례와 네 대화 줄 전부 검사: **옳다**.
- `FIX_REPORT_1_DPL` — `DPL-T03`에서 줄 삭제 대신 이름 변경 변이도 검사: **옳다**. 기존 줄 수 단정으로 이미 잡히던 변이 대신 실제 약한 단정을 검증했다.
- `FIX_REPORT_1_DPL` — `DPL-C07` 뒤 기존 조약 시험 관계를 0으로 설정: **옳다**. 새 전쟁 중 체결 금지의 정상 전제를 맞춘 것이다.
- `FIX_REPORT_DPL23` — 생성기를 먼저 고친 뒤 옛 사본으로 실패 확인: **옳다**. 지시된 시험 우선 순서와는 다르지만 고치기 전 사본에서 새 단정의 실패를 별도로 확인했다.
- `FIX_REPORT_DPL23` — `test_dfes.py` 변이 시험 미실행: **옳다(최종 묶음에서 보완됨)**. `tests/summary.txt:37-40`의 `dfes0`~`dfes3`이 모두 종료 0이다.
- `FIX_REPORT_DPL23` — `DPL-D03`에서 `docs/FEATURES.md`의 같은 오류도 수정: **옳다**. 지시서가 사실이 틀린 같은 표현의 수정을 허용했다.
- `FIX_REPORT_V035` — `msgcol`을 `msgs` 길이에 맞추는 슬라이스 대입으로 변경: **옳다**. `msgs.clear()` 뒤에도 다음 기록에서 두 목록의 자리가 다시 맞는다(`repo/tools/wbmerge/test_oso.py:500-501`, `repo/tools/wbmerge/test_dfes.py:90-93`).
- `FIX_REPORT_V035` — 병종 공방 완성 결과 색 단정을 `test_tree_cfg.py`에 배치: **옳다**. 완성 화면·메뉴 전체를 읽는 시험이다(`repo/tools/pctf/test_tree_cfg.py:47-66`).
- `FIX_REPORT_V035` — `test_oso_cheat.py`의 옛 색 값을 상수로 변경: **옳다**.
- `FIX_REPORT_NFR` — `NFR-C07`의 80·80/난수 99 기대를 80·20 및 80·15 사례로 변경: **옳다**. 80·80은 정규화 뒤 80·20이어서 특수 확률이 0%이고 지시서 마지막 기대와 동시에 성립할 수 없다(`repo/tools/wbmerge/test_nfr.py:960-977`).
- `FIX_REPORT_NFR` — `NFR-T01` 단정을 `quest_ends`에 통합: **옳다**. 다섯 종료 경로와 실행 조각을 함께 검사한다(`repo/tools/wbmerge/test_nfr.py:1231-1240`).
- `FIX_REPORT_NFR` — `NFR-T02` 비국가 영주 세계에 원본 문화·증원 칸 설정 추가: **옳다**. 원본 `cf_reinforce_party`가 실제 틀 선택 경로에 들어가기 위한 전제이고 원본 틀이 유지되는지도 단정한다(`repo/tools/wbmerge/test_nfr.py:1199-1228`).

## 3. 최종 코드에서 이행을 확인한 항목

### DPL

- `DPL-C15` — `repo/tools/wbmerge/dpl_data.py:39-71`
- `DPL-X03` — `repo/tools/wbmerge/dpl_data.py:43-45`
- `DPL-C14` — `repo/tools/wbmerge/dpl_patch.py:39-42`, `repo/tools/wbmerge/dpl_patch.py:156-164`
- `DPL-C05`·`V037` — `repo/tools/wbmerge/dpl_dfes.py:74-79`, `repo/tools/wbmerge/dpl_dfes.py:103-106`
- `DPL-C04` — `repo/tools/wbmerge/dpl_dfes.py:137-146`, `repo/tools/wbmerge/dpl_treaty.py:97-99`
- `DPL-C07` — `repo/tools/wbmerge/dpl_treaty.py:62-76`, `repo/tools/wbmerge/dpl_patch.py:220-231`
- `DPL-C08` — `repo/tools/wbmerge/dpl_treaty.py:106-116`
- `DPL-C09` — `repo/tools/wbmerge/dpl_treaty.py:148-163`
- `DPL-C16` — `repo/tools/wbmerge/dpl_treaty.py:130-142`
- `DPL-C10` — `repo/tools/wbmerge/dpl_ui.py:36`, `repo/tools/wbmerge/dpl_treaty.py:50-52`
- `DPL-C12` — `repo/tools/wbmerge/dpl_treaty.py:164-171`
- `DPL-C21` — `repo/tools/wbmerge/dpl_ui.py:43`, `repo/tools/wbmerge/dpl_ui.py:263-267`
- `DPL-C06` — `repo/tools/wbmerge/dpl_patch.py:203-214`, `repo/tools/wbmerge/dpl_ui.py:263-267`
- `DPL-C02`·`V038` — `repo/tools/wbmerge/dpl_ui.py:226-235`
- `DPL-C11`·`V060` — `repo/tools/wbmerge/dpl_patch.py:243-260`
- `DPL-C13` — `repo/tools/wbmerge/dpl_ranges.py:86-105`, `repo/tools/wbmerge/dpl_ranges.json:3-4`
- `DPL-C19` — `repo/tools/wbmerge/dpl_dfes.py:179-182`
- `DPL-C20` — `repo/tools/wbmerge/dpl_dfes.py:156-165`
- `DPL-T03` — `repo/tools/wbmerge/test_dpl.py:463`, `repo/tools/wbmerge/test_dpl.py:1562-1570`
- `DPL-T04` — `repo/tools/wbmerge/test_dpl.py:873-894`, `repo/tools/wbmerge/test_dpl.py:1175`, `repo/tools/wbmerge/test_dpl.py:1301-1312`, `repo/tools/wbmerge/test_dpl.py:1546-1553`, `repo/tools/wbmerge/test_dpl.py:1633-1635`
- `V034`·`DPL-U01` — `repo/tools/wbmerge/dpl_ui.py:202-210`
- `V056` — `repo/tools/wbmerge/dpl_ui.py:191-197`
- `V052` — `repo/tools/wbmerge/dpl_ui.py:18`, `repo/tools/wbmerge/dpl_ui.py:137-139`
- `DPL-U04` — `repo/tools/wbmerge/dpl_ui.py:151-172`, `repo/tools/wbmerge/dpl_ui.py:220-222`
- `DPL-U05` — `repo/tools/wbmerge/dpl_ui.py:278-307`
- `DPL-U02` — `repo/tools/wbmerge/dpl_ui.py:299-305`
- `R2-WB21` — `repo/tools/wbmerge/dpl_ui.py:157-161`, `repo/tools/wbmerge/dpl_ui.py:284-288`
- `R2-WD04` — `repo/tools/wbmerge/dpl_ui.py:69`, `repo/tools/wbmerge/dpl_ui.py:300-301`
- `V062` — `repo/tools/wbmerge/dpl_ui.py:254-256`, `repo/tools/wbmerge/dpl_ui.py:320-324`
- `V047`·`DPL-U06` — `repo/tools/wbmerge/dpl_ui.py:311-333`
- `V051` — `repo/tools/wbmerge/dpl_ui.py:71`, `repo/tools/wbmerge/dpl_ui.py:256`, `repo/tools/wbmerge/dpl_ui.py:322`
- `V040` — `repo/tools/wbmerge/dpl_ui.py:38`, `repo/tools/wbmerge/dpl_ui.py:241-244`
- `V039` — `repo/tools/wbmerge/dpl_treaty.py:202-204`
- `V055` — `repo/tools/wbmerge/dpl_treaty.py:172-176`
- `R2-WB12` — 동작은 `repo/tools/wbmerge/dpl_treaty.py:164-171`, `repo/tools/wbmerge/dpl_patch.py:248-260`에서 확인했으며 문서 수치 오류는 1절에 적었다.
- `U16`·`R2-WB09`·`R2-WB34` — `repo/tools/wbmerge/dpl_patch.py:215-235`, `repo/tools/wbmerge/dpl_ui.py:55-56`, `repo/tools/wbmerge/dpl_ui.py:73-76`
- `R2-WB03` — `repo/tools/wbmerge/dpl_patch.py:198-202`
- `R2-WB24` — `repo/tools/wbmerge/dpl_patch.py:198-202`
- `R2-WB32` — `repo/tools/wbmerge/dfes_ui.py:60`, `repo/tools/wbmerge/dfes_ui.py:119`
- `V035` — `repo/tools/wbmerge/oso_ui.py:17`, `repo/tools/wbmerge/dpl_treaty.py:22-24`, `repo/tools/wbmerge/nfr_logic.py:90-104`, `repo/tools/wbmerge/nfr_logic.py:141-152`, `repo/tools/wbmerge/test_oso.py:600-624`, `repo/tools/pctf/test_tree_cfg.py:47-66`
- `DPL-D01` — `repo/docs/dpl/README.md:68`
- `DPL-D02` — `repo/docs/dpl/README.md:69`
- `DPL-D03` — `repo/docs/dpl/README.md:55`, `repo/tools/wbmerge/dpl_dfes.py:166-168`
- `DPL-D04` — `repo/docs/dpl/DPL_02_LOG.md:22`, `repo/docs/dpl/DPL_02_LOG.md:36`
- `DPL-D05` — `repo/docs/dpl/README.md:27`, `repo/docs/dpl/README.md:68`
- `DPL-D06` — `repo/docs/dpl/README.md:30`

### NFR

- `NFR-X01` — `repo/tools/wbmerge/test_nfr.py:1299-1305`
- `NFR-C09` — `repo/tools/wbmerge/nfr_data.py:169-172`
- `NFR-C15` — `repo/tools/wbmerge/nfr_data.py:147-159`
- `NFR-C11` — `repo/tools/wbmerge/nfr_data.py:137-143`, `repo/tools/wbmerge/nfr_logic.py:57-64`
- `NFR-C12` — `repo/tools/wbmerge/nfr_logic.py:74-104`
- `NFR-C14` — `repo/tools/wbmerge/nfr_logic.py:32-34`, `repo/tools/wbmerge/nfr_ui.py:231-238`
- `NFR-C05` — `repo/tools/wbmerge/nfr_logic.py:193-199`
- `NFR-C01` — `repo/tools/wbmerge/nfr_patch.py:41-44`, `repo/tools/wbmerge/nfr_logic.py:200-204`
- `NFR-C02` — `repo/tools/wbmerge/nfr_patch.py:44-47`
- `NFR-C03`·`U3` — `repo/tools/wbmerge/nfr_logic.py:205-215`
- `NFR-C10` — `repo/tools/wbmerge/nfr_logic.py:205-208`
- `NFR-C13` — `repo/tools/wbmerge/nfr_logic.py:157-162`, `repo/tools/wbmerge/nfr_logic.py:189-192`, `repo/tools/wbmerge/nfr_logic.py:240-243`
- `NFR-C08` — `repo/tools/wbmerge/nfr_logic.py:58-64`
- `NFR-C06` — `repo/tools/wbmerge/nfr_logic.py:129-153`
- `R2-B21` — `repo/tools/wbmerge/nfr_logic.py:144-152`, `repo/tools/wbmerge/third_party/wreck/header_operations.py:699-700`
- `NFR-C04`·`V058` — `repo/tools/wbmerge/nfr_logic.py:94-104`
- `NFR-C07` — `repo/tools/wbmerge/nfr_ui.py:209-239`
- `NFR-X03` — `repo/tools/wbmerge/README.md:54`
- `NFR-T01` — `repo/tools/wbmerge/test_nfr.py:1231-1240`, `repo/tools/wbmerge/test_nfr.py:1290-1296`
- `NFR-T02` — `repo/tools/wbmerge/test_nfr.py:1199-1228`
- `NFR-T03` — `repo/tools/wbmerge/test_nfr.py:1299-1335`
- `NFR-U02`·`V051`·`R2-WB39` — `repo/tools/wbmerge/nfr_ui.py:47-49`, `repo/tools/wbmerge/nfr_ui.py:84-86`, `repo/tools/wbmerge/nfr_ui.py:198-205`
- `NFR-U01` — `repo/tools/wbmerge/nfr_ui.py:224-239`
- `NFR-U03` — `repo/tools/wbmerge/nfr_ui.py:248-251`
- `V046`·`NFR-U04` — `repo/tools/wbmerge/nfr_ui.py:37`, `repo/tools/wbmerge/nfr_ui.py:251-255`
- `V049` — `repo/tools/wbmerge/nfr_ui.py:257-262`
- `V041` — `repo/tools/wbmerge/nfr_ui.py:166-168`
- `V042` — `repo/tools/wbmerge/nfr_ui.py:169-189`
- `V043` — `repo/tools/wbmerge/nfr_ui.py:195-198`
- `V044`·`U11` — `repo/tools/wbmerge/nfr_ui.py:51`, `repo/tools/wbmerge/nfr_ui.py:195-197`
- `V045` — `repo/tools/wbmerge/nfr_ui.py:30-31`, `repo/tools/wbmerge/nfr_ui.py:190-193`
- `V067` — `repo/tools/wbmerge/nfr_ui.py:25`, `repo/tools/wbmerge/nfr_ui.py:121`
- `V063` — `repo/tools/wbmerge/nfr_ui.py:52`, `repo/tools/wbmerge/nfr_ui.py:109-123`
- `V039-N` — `repo/tools/wbmerge/nfr_logic.py:224-231`, `repo/tools/wbmerge/nfr_logic.py:240-243`
- `V060-N` — `repo/tools/wbmerge/nfr_patch.py:211-234`
- `V059`·`U8` — `repo/tools/wbmerge/nfr_ui.py:34`, `repo/tools/wbmerge/nfr_ui.py:217-219`, `repo/tools/wbmerge/nfr_ui.py:233`, `repo/tools/wbmerge/nfr_ui.py:246`, `repo/tools/wbmerge/nfr_ui.py:274-278`
- `NFR-D02` — `repo/docs/nfr/NFR_01_DESIGN.md:21`
- `NFR-D03` — `repo/docs/nfr/NFR_03_COMPLETE.md:117`
- `NFR-D04` — `repo/docs/nfr/NFR_01_DESIGN.md:52-54`, `repo/docs/nfr/NFR_01_DESIGN.md:87`, `repo/docs/nfr/NFR_01_DESIGN.md:97`
- `R2-WB44` — `repo/docs/nfr/NFR_01_DESIGN.md:87`, `repo/docs/FEATURES.md:309`

## 4. 확인하지 못한 것

- 생성 결과 모듈 txt와 원본 모듈이 없어 실제 컴파일 결과의 레코드 번호·앞머리 동일성·대화 및 메뉴 줄 배치를 직접 대조하지 못했다.
- 게임 캡처가 없어 확인 창 가림, 글자 잘림, 실제 알림 색 대비, 메뉴에서 화면으로 다시 들어갈 때의 상태를 직접 확인하지 못했다.
- `U16`에서 `jump_to_menu menu_dpl_offer` 뒤 `g_notification_menu_var1/2`가 그대로 유지되는지는 저장소의 해석기만으로 판정할 수 없다.
- DPL의 사절 답·AI 조약·예비 영주 보충·조약 확인 메뉴와 NFR의 실제 영웅/가신 보충·퀘스트/전투/선물 점수·성문 및 장면 대화 복귀는 게임 결과가 없어 확인하지 못했다.
- `tests/summary.txt:1`은 `tree exit=1`이고, `tests/summary.txt:67`은 이 요약이 `V035`·`V057` 합침 전이며 실패는 뒤 커밋에서 고쳤다고만 적는다. 따라서 제공된 시험 요약만으로는 V035 이후 최종 합친 저장소의 전체 시험 성공을 독립적으로 확인할 수 없다. `FIX_REPORT_V035.md`에는 64줄 통과가 보고되어 있다.
- `diff/V035.diff`는 빈 파일이었다. 다만 V035 커밋 본문과 변경 내용은 `diff/DPL.diff:2635` 이후에 포함되어 있어 그 부분으로 검토했다.

## 5. 검토 범위

읽은 지시·보고 자료:

- `fix/FIX_COMMON.md`
- `fix/unit/DPL.md`, `fix/unit/NFR.md`
- `fix/FIX_REPORT_1_DPL.md`, `fix/FIX_REPORT_DPL23.md`, `fix/FIX_REPORT_V035.md`, `fix/FIX_REPORT_NFR.md`
- `tests/summary.txt`

읽은 diff:

- `diff/DPL.diff`: 세 커밋 머리(`fbb3903`, `bf3a77f`, `8f6d390`), 전체 변경 파일 색인과 DPL·NFR·V035 관련 훅
- `diff/NFR.diff`: 세 커밋 머리(`168495b`, `e77f57d`, `f4d8953`), 전체 변경 파일 색인과 관련 훅
- `diff/V035.diff`: 0줄
- 두 큰 diff의 모든 원문 줄을 순서대로 재독한 것은 아니며, 커밋별 파일 목록과 지시 항목에 대응하는 변경 훅을 읽고 최종 판정은 `repo/`에서 했다.

읽은 최종 저장소 파일:

- DPL: `dpl_data.py`, `dpl_dfes.py`, `dpl_ranges.py`, `dpl_ranges.json`, `dpl_patch.py`, `dpl_treaty.py`, `dpl_ui.py`, `test_dpl.py`, `dfes_ui.py`
- NFR: `nfr_data.py`, `nfr_logic.py`, `nfr_patch.py`, `nfr_ui.py`, `test_nfr.py`
- 공용·V035: `oso_ui.py`, `test_oso.py`, `test_dfes.py`, `test_omcs_army.py`, `test_oso_cheat.py`, `tools/pctf/pctf_const.py`, `tools/pctf/test_core.py`, `tools/pctf/test_tree_cfg.py`
- 문서: `tools/wbmerge/README.md`, `docs/dpl/README.md`, `docs/dpl/DPL_02_LOG.md`, `docs/nfr/NFR_01_DESIGN.md`, `docs/nfr/NFR_02_PROGRESS.md`, `docs/nfr/NFR_03_COMPLETE.md`, `docs/nfr/NFR_PLAN.md`, `docs/FEATURES.md`, `HANDOFF.md`
- 연산 계약: `repo/tools/wbmerge/third_party/wreck/header_operations.py:699-700`
