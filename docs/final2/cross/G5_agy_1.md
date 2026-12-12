# G5 수정 결과 검토 — DPL(외교와 세력 규칙), NFR(중립 국가), RTC(전장 지휘), SAI(병사 AI)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 어떤 상황에서 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `SAI` · `SAI-U03` / `DPL` · `V051` | C | 중 | repo/tools/wbmerge/sai_patch.py:118, :121, :605-606, repo/tools/wbmerge/dpl_ui.py:35, :71, :322, repo/tools/wbmerge/test_sai.py:983, :1125 | 병사 AI 설정 화면(`prsnt_sai_settings`)은 오른쪽 복귀 버튼이 `완료`이고 Esc도 `prsnt_mod_options`로 돌아간다. `SAI-U03`은 외교 설정 화면과 같은 문구를 쓴다며 20단계의 `qstr_dpl_esc`(`Esc: 닫기`)를 빌려 쓰는데, 20단계의 `V051`이 외교 규칙 설정 화면(`prsnt_dpl_rules`)의 Esc 안내를 `qstr_dpl_r_esc`(`Esc: 완료`)로 옮기면서 합침 뒤 병사 AI 설정 화면만 `완료` 버튼 옆에 옛 `Esc: 닫기`를 보인다. | `sai_patch.py:121`·`:605`에서 `qstr_dpl_esc`를 `qstr_dpl_r_esc`(`Esc: 완료`)로 바꾸고 `test_sai.py:983`·`:1125`의 기대 문자열 이름을 맞춘다. |
| 2 | `RTC` · `V016` | U | 중 | repo/tools/wbmerge/rtc_patch.py:331, :385, :1232-1233, :1246, repo/tools/wbmerge/dpl_ui.py:71, :322, repo/tools/wbmerge/nfr_ui.py:48, :224, repo/tools/wbmerge/test_rtc.py:1909 | 전장 지휘 설정 화면(`prsnt_rtc_settings`)의 복귀 버튼은 `완료`이고 Esc도 `prsnt_mod_options`로 돌아가는데 하단 안내 문구가 `qstr_rtc_esc`(`Esc: 닫기`)다. 같은 종류의 설정 화면인 외교 규칙(`Esc: 완료`)·중립 국가 설정(`Esc: 완료`)과 복귀 버튼 이름(`완료`)·Esc 동작이 같은데 안내 문구만 다르다. | `rtc_patch.py:385`의 `('esc', 'Esc: 닫기')`를 `('esc', 'Esc: 완료')`로 바꾸고 `test_rtc.py:1909`의 기대값을 `'Esc: 완료'`로 갱신한다. |
| 3 | `DPL` · `V035` | E | 하 | repo/tools/wbmerge/test_dpl.py:1393-1395, :1400-1402, repo/tools/wbmerge/dpl_dfes.py:90-97, repo/tools/wbmerge/dfes_raid.py:37 | `test_dpl.py:1400-1402`의 `notes()`가 미판정 자리 집합 `more`에서 `'dpl_appear_new'`를 제외했으나, 바로 앞 지도 알림 색 검사 반복(`:1393-1395`)에는 `'dpl_appear_new'`가 없다. 생성 코드는 `D.COLOR_NEWS`를 유지하지만, `dpl_appear_new`의 알림 색을 잘못 어두운 색으로 바꾸어도 시험이 실패하지 않는다. | `test_dpl.py:1393`의 지도 알림 검사 튜플에 `'dpl_appear_new'`를 더한다. |
| 4 | `NFR` / `SAI` · `V015` | C | 하 | repo/docs/nfr/NFR_01_DESIGN.md:23, repo/tools/wbmerge/sai_patch.py:33-44 | `SAI` `V015`가 `sai_patch.VARS` 끝에 `sai_ui_ask`를 더해 병사 AI 변수가 30개(`3100~3129`)가 되었으나, `docs/nfr/NFR_01_DESIGN.md:23`은 합침 전 기준인 `병사 AI 3100~3128 뒤`로 남아 있다. | `docs/nfr/NFR_01_DESIGN.md:23`의 `3100~3128`을 `3100~3129`로 고친다. |
| 5 | `RTC` · `RTC-C09`, `U12` | C | 하 | repo/HANDOFF.md:222, repo/tools/wbmerge/rtc_patch.py:296-298 | `U12`·`RTC-C09`가 전투용 에이전트 슬롯 `1213~1215`(`SLOT_TN`, `SLOT_TP`, `SLOT_DH`)를 새로 쓰게 되었으나, `HANDOFF.md:222`는 `전투 동안만 쓰는 슬롯: 에이전트 1210~1212(전장 지휘), 1300~1311(병사 AI), 팀 100~248(병사 AI)`로 옛 범위만 적어 병사 AI의 갱신된 범위와 어긋나고 새 슬롯 셋이 누락되어 있다. | `HANDOFF.md:222`의 `1210~1212(전장 지휘)`를 `1210~1215(전장 지휘)`로 고친다. |
| 6 | `DPL` · `R2-WB12` | C | 하 | repo/tools/wbmerge/dpl_patch.py:6, :248-261, repo/tools/wbmerge/README.md:51, repo/tools/wbmerge/test_dpl.py:1563 | `R2-WB12`가 돈 부족 답 줄 둘(`dlga_dpl_gift_lord:lord_pretalk.2`, `dlga_dpl_gift_lady:lady_pretalk.2`)을 더해 외교 단계가 추가하는 대화 줄은 10줄이 되었으나, `dpl_patch.py:6`은 `대화 8`, `tools/wbmerge/README.md:51`은 `대화 상태 2와 8줄`로 남아 있다. | `dpl_patch.py:6`의 `대화 8`을 `대화 10`으로, `tools/wbmerge/README.md:51`의 `대화 상태 2와 8줄`을 `대화 상태 2와 10줄`로 고친다. |

## 2. 지시와 다르게 한 것의 판정

### FIX_REPORT_1_DPL.md
- `DPL-C20` 시험: 장비 물건 번호를 `next(iter(vm.items))` 대신 `1`로 심음(test_dpl.py:908-911, `vm.items`가 비어 `StopIteration`이 발생함) — **옳다**
- `DPL-C13` 시험: 진리표에 새 영웅 끝(`P1 - 1`)·구간 밖(`P1`)·표시 있는 다른 병종 경계 추가(test_dpl.py:232-238) — **옳다**
- `DPL-C11` 시험: 대기 종료·원 관계 상한 경계와 영주·귀부인 4줄 전체 위치 단언 추가(test_dpl.py:747-763, :1565-1566) — **옳다**
- `DPL-T03` (나): 줄 수 검사에 이미 걸리는 결함 대신 줄 수는 같고 이름만 다른 결함으로 회귀 검증 수행(test_dpl.py:459-463, :1563) — **옳다**
- `DPL-C07`: 기존 `DFES 국가 조약 칸` 단정에서 조약 전 두 나라의 관계를 0으로 설정(기대값 유지) — **옳다**

### FIX_REPORT_DPL23.md
- 2절 적용 순서(생성기 먼저 수정 뒤 시험 작성, 커밋 `8feb19b` 사본에서 수정 전 실패 확인) 및 19항목 1커밋 — **옳다**
- `test_dfes.py` 변이 시험 생략(문구 2건만 변경, 전체 묶음에서 실행) — **옳다**
- `DPL-D03`: 지시서 허용대로 docs/FEATURES.md:275의 `수도 근처`도 함께 수정 — **옳다**

### FIX_REPORT_V035.md
- `msgcol`: `self.msgcol[len(self.msgs):] = [...]` 슬라이스 대입으로 `msgs.clear()` 호출 시에도 길이 동기화(test_oso.py:120, :501) — **옳다**
- 병종 공방 메뉴 선택지 3건·화면 9개 전체 색 단정을 `test_core.py` 대신 완성 모듈을 읽는 test_tree_cfg.py:48-66에 배치 — **옳다**
- test_oso_cheat.py:165의 옛 색 숫자 `4474111`을 `O.NOTE_NEWS`로 갱신 — **옳다**

### FIX_REPORT_NFR.md
- `NFR-C07`: 통과 조건 문장 모순(`h1=80, h2=20` 합 100에서 특수 틀 기대)을 `바라는 동작`대로 해석해 `80·20`과 `80·15` 두 사례로 단정(test_nfr.py:959-977) — **옳다**
- `NFR-T01`: 구조·실행 단정을 `NFR-C01`·`NFR-C02` 단정과 함께 `quest_ends`에 통합 배치(test_nfr.py:1196, :1231-1296) — **옳다**
- `NFR-T02`: 비국가 영주 사례에서 원본 `cf_reinforce_party`가 틀을 고르도록 병종 슬롯 14와 세력 슬롯 77~79 설정(test_nfr.py:1212-1214) — **옳다**

### FIX_REPORT_1_RTC.md
- `RTC-C09`·`V003` 시험: 기존 정지 덮기 묶음에 `ordered()`와 `rtc_ofrm = 0`·`rtc_on = 1` 준비 추가(기대값 유지, test_rtc.py:713-737) — **옳다**
- `V001` 시험: 단정 이름·주석의 `버튼 둘레 클릭` 문구 정리(test_rtc.py:1325, :1347) — **옳다**
- `RTC-C08`·`RTC-C15` 시험: 반복 검증을 `stops()`·`broken()` 도우미로 묶음(test_rtc.py:2058-2084) — **옳다**
- `U12` 시험: 입력 모듈 미사용 슬롯 검사에 `1213~1215` 셋을 함께 포함(test_rtc.py:1230) — **옳다**
- `RTC-C01` 시험: `scope()`에서 `DC_TEMPLATES` 밖 템플릿의 시작 트리거 기대값에 `val_or rtc_fl 2` 반영(test_rtc.py:1581-1582) — **옳다**

### FIX_REPORT_RTC23.md
- `V005` 시험: `rtc_marks`가 프레임 끝에서 `reg1`을 덮는 영향 때문에 `VM`에 `display_message` 시점 레지스터 `mregs` 스냅샷 추가(기대값 50 유지, test_rtc.py:488, :1319) — **옳다**
- `V016` 시험: `scope()`의 모드 옵션 이벤트 훅 기대를 4줄에서 6줄로 갱신(test_rtc.py:1621) — **옳다**
- `V019` 시험: `refusals`의 옛 설치본 반복에서 `PortError`를 `FAIL`로 기록하게 감쌈(test_rtc.py:1992-1998) — **옳다**
- `RTC-C03`·`RTC-D01`·`RTC-D02`·`RTC-D04`·`R2-A33`: 문서의 코드 식별자에 백틱 표기 통일 — **옳다**

### FIX_REPORT_1_SAI.md
- `SAI-C03` 시험: 성벽 공격 2곳 외 나머지 7곳의 `call_script sai_volley_tick 1` 단언 추가(test_sai.py:305) — **옳다**
- `SAI-C06` 시험: 기존 `⑧ 발차기 대기` 단정 둘째 호출 앞에서 `SL_KSEEN = 0` 초기화(test_sai.py:659) — **옳다**
- `SAI-C06`·`SAI-C16`: 고치기 전 실패 확인 시 슬롯 상수 3개(`SL_SEEN`·`SL_FSEEN`·`SL_KSEEN`) 먼저 추가 — **옳다**
- `SAI-T02` 시험: 기대 목록(`NINE`·`WALLS`)을 모듈 최상위로 올려 공유(test_sai.py:242-244) — **옳다**
- `SAI-T05` 시험: `① 둔기 명령`·`③ 용기 하한` 경계 단정에서 앞 단정 상태를 이어 사용(필요 상태 재설정 후 검증, test_sai.py:370-371, :688-689) — **옳다**
- `SAI-C12` 시험: pandol 훅 실패 시 오류 문구 전체 부분문자열 단언(test_sai.py:1136-1164) — **옳다**

### FIX_REPORT_SAI23.md
- `SAI-U03`·`V015`: 빌려 쓰는 외교 문구·확인 창 메시 이름을 `DPL_TEXTS`·`POPUP_MESHES` 상수 목록으로 관리(sai_patch.py:121-122, :653-659) — **옳다** *(단, 합침 뒤 `qstr_dpl_esc`와 외교 `V051`의 어긋남은 1절 1번 지적)*
- `V015`·`V014` 시험: 확인 상태 단정 뒤 평소 화면 `redraw()` 추가(test_sai.py:1021) — **옳다**
- `SAI-D02`: `SAI_06_IMPL_COMPLETE.md`에서 `어디서 왔는지는 모른다`가 2건이 되도록 방법 3의 덧붙임 원문을 그대로 보존(SAI_06_IMPL_COMPLETE.md:44, :61) — **옳다**
- `SAI-D02`·`R2-A31`: HANDOFF.md:147의 조사 `은`을 `는`(`…6절)는 아직이다`)으로 맞춤 — **옳다**

## 3. 최종 코드에서 이행을 확인한 항목

### DPL
- `DPL-C15`: repo/tools/wbmerge/dpl_data.py:39-57
- `DPL-X03`: repo/tools/wbmerge/dpl_data.py:44
- `DPL-C14`: repo/tools/wbmerge/dpl_patch.py:40-50, :159-164, :242, :268, repo/tools/wbmerge/test_dpl.py:1598-1635
- `DPL-C05`: repo/tools/wbmerge/dpl_dfes.py:74-79, :105, repo/tools/wbmerge/test_dpl.py:363-381, :1031, :1053, repo/docs/dpl/README.md:27, repo/docs/dpl/DPL_02_LOG.md:37, repo/HANDOFF.md:94
- `DPL-C04`: repo/tools/wbmerge/dpl_dfes.py:139-146, repo/docs/dpl/README.md:60, repo/tools/wbmerge/test_dpl.py:485-513
- `DPL-C07`: repo/tools/wbmerge/dpl_treaty.py:73-76, :152-153, repo/tools/wbmerge/dpl_patch.py:33, :221, :230, repo/tools/wbmerge/dpl_ui.py:62-64, repo/tools/wbmerge/test_dpl.py:298-315, :693-697, :1487-1502
- `DPL-C08`: repo/tools/wbmerge/dpl_data.py:47, repo/tools/wbmerge/dpl_treaty.py:112, :115-116, repo/tools/wbmerge/test_dpl.py:556-567
- `DPL-C09`: repo/tools/wbmerge/dpl_treaty.py:149, :163, repo/tools/wbmerge/dpl_ui.py:65, repo/tools/wbmerge/test_dpl.py:671-691
- `DPL-C16`: repo/tools/wbmerge/dpl_treaty.py:136-142, repo/tools/wbmerge/dpl_ui.py:66-67, repo/tools/wbmerge/test_dpl.py:624-635
- `DPL-C10`: repo/tools/wbmerge/dpl_ui.py:36, repo/docs/dpl/README.md:30, repo/tools/wbmerge/test_dpl.py:1138-1139
- `DPL-C12`: repo/tools/wbmerge/dpl_treaty.py:165-171, repo/tools/wbmerge/dpl_patch.py:258, repo/tools/wbmerge/dpl_ui.py:68, repo/tools/wbmerge/test_dpl.py:735-746, :1567-1568
- `DPL-C21`: repo/tools/wbmerge/dpl_ui.py:266, repo/tools/wbmerge/test_dpl.py:64-65, :1215-1218
- `DPL-C06`: repo/tools/wbmerge/dpl_data.py:51, repo/tools/wbmerge/dpl_ui.py:267, repo/tools/wbmerge/dpl_patch.py:212-214, repo/tools/wbmerge/test_dpl.py:1207-1223
- `DPL-C02`: repo/tools/wbmerge/dpl_ui.py:232-235, :271-272, repo/tools/wbmerge/test_dpl.py:1177-1201
- `DPL-C11`: repo/tools/wbmerge/dpl_patch.py:244-257, repo/tools/wbmerge/test_dpl.py:747-763, :1565-1566
- `DPL-C13`: repo/tools/wbmerge/dpl_ranges.py:97-106, repo/tools/wbmerge/dpl_ranges.json:3-4, repo/tools/wbmerge/test_dpl.py:232-238, :1645-1646
- `DPL-C19`: repo/tools/wbmerge/dpl_dfes.py:179-182, repo/tools/wbmerge/test_dpl.py:895-906
- `DPL-C20`: repo/tools/wbmerge/dpl_dfes.py:162-163, repo/tools/wbmerge/test_dpl.py:907-911
- `DPL-T03`: repo/tools/wbmerge/test_dpl.py:459-463, :1519-1520, :1555, :1563
- `DPL-T04`: repo/tools/wbmerge/test_dpl.py:889-894, :1171-1175, :1296-1312, :1541-1553, :1619-1635
- `V034`: repo/tools/wbmerge/dpl_ui.py:96-100, :156-210, repo/tools/wbmerge/test_dpl.py:1140-1157
- `V056`: repo/tools/wbmerge/dpl_ui.py:192-196, repo/tools/wbmerge/test_dpl.py:1125-1130
- `V052`: repo/tools/wbmerge/dpl_ui.py:18, :139, repo/tools/wbmerge/test_dpl.py:1161-1162
- `DPL-U04`: repo/tools/wbmerge/dpl_data.py:50, repo/tools/wbmerge/dpl_patch.py:197, repo/tools/wbmerge/dpl_ui.py:19, :69, :120-134, :157, :163-172, :220-221, repo/tools/wbmerge/test_dpl.py:1322-1349
- `DPL-U05`: repo/tools/wbmerge/dpl_data.py:50, repo/tools/wbmerge/dpl_ui.py:19, :69, :120-134, :217, :286-297, :305-306, repo/tools/wbmerge/test_dpl.py:1244-1245, :1350-1375
- `DPL-U02`: repo/tools/wbmerge/dpl_ui.py:299, repo/tools/wbmerge/test_dpl.py:1253-1255
- `R2-WB21`: repo/tools/wbmerge/oso_ui.py:48-56, repo/tools/wbmerge/dpl_ui.py:158, :284, :288, repo/tools/wbmerge/test_dpl.py:1117, :1248, :1260, :1362
- `R2-WD04`: repo/tools/wbmerge/dpl_ui.py:69, :300, repo/tools/wbmerge/test_dpl.py:1249-1250
- `V062`: repo/tools/wbmerge/dpl_ui.py:254, :321, repo/tools/wbmerge/test_dpl.py:1379
- `V047`: repo/tools/wbmerge/dpl_data.py:50, repo/tools/wbmerge/dpl_patch.py:271, repo/tools/wbmerge/dpl_ui.py:70, :218, :316-333, repo/tools/wbmerge/test_dpl.py:1264-1292, :1300-1304
- `V051`: repo/tools/wbmerge/dpl_ui.py:71, :256, :322, repo/tools/wbmerge/test_dpl.py:1169, :1270
- `V040`: repo/tools/wbmerge/dpl_ui.py:38, repo/tools/wbmerge/test_dpl.py:1169
- `V039`: repo/tools/wbmerge/dpl_treaty.py:203, repo/tools/wbmerge/test_dpl.py:1319-1321
- `V055`: repo/tools/wbmerge/dpl_ui.py:72, repo/tools/wbmerge/dpl_treaty.py:174, repo/tools/wbmerge/test_dpl.py:769
- `R2-WB12`: repo/tools/wbmerge/dpl_ui.py:72, repo/tools/wbmerge/dpl_treaty.py:167, repo/tools/wbmerge/dpl_patch.py:258, repo/tools/wbmerge/test_dpl.py:734, :1563, :1569-1570 *(주석·README 수치는 1절 6번 지적)*
- `U16`: repo/tools/wbmerge/dpl_data.py:48, repo/tools/wbmerge/dpl_treaty.py:111, :115, repo/tools/wbmerge/dpl_ui.py:55, :73-76, repo/tools/wbmerge/dpl_patch.py:217-235, repo/docs/dpl/README.md:68, repo/tools/wbmerge/test_dpl.py:549-564, :1445-1486, :1572-1577
- `R2-WB03`: repo/tools/wbmerge/dpl_patch.py:201-202, repo/tools/wbmerge/test_dpl.py:1432-1436, :1441
- `R2-WB24`: repo/tools/wbmerge/dpl_patch.py:200, repo/tools/wbmerge/test_dpl.py:1437-1442
- `R2-WB32`: repo/tools/wbmerge/dfes_ui.py:60, :119, repo/tools/wbmerge/test_dfes.py:1560
- `V035`: repo/tools/wbmerge/oso_ui.py:17, repo/tools/wbmerge/dpl_ui.py:262, repo/tools/wbmerge/dpl_treaty.py:22-24, :147, :167-176, :185, repo/tools/wbmerge/nfr_logic.py:6, :91-104, :141-152, repo/tools/wbmerge/oso_ckstat.py:182, :209, :211, :228, repo/tools/pctf/pctf_const.py:1-70, repo/tools/pctf/pctf_ui.py:29, repo/tools/pctf/pctf_screens.py:125, repo/tools/pctf/pctf_scripts.py:542, :549, repo/tools/pctf/core_patch.py:424, :427, :434, repo/tools/wbmerge/test_oso.py:120, :501, :587-629, repo/tools/wbmerge/test_dfes.py:92, repo/tools/wbmerge/test_dpl.py:1382-1418, repo/tools/wbmerge/test_nfr.py:1077-1084, repo/tools/wbmerge/test_omcs_army.py:298-311, repo/tools/wbmerge/test_oso_cheat.py:165, repo/tools/pctf/test_core.py:2335-2355, repo/tools/pctf/test_tree_cfg.py:48-66 *(시험 누락은 1절 3번 지적)*
- `DPL-D01`: repo/docs/dpl/README.md:68
- `DPL-D02`: repo/docs/dpl/README.md:69
- `DPL-D03`: repo/docs/dpl/README.md:55, repo/tools/wbmerge/dpl_dfes.py:166, repo/docs/FEATURES.md:275
- `DPL-D04`: repo/docs/dpl/DPL_02_LOG.md:22, :36
- `DPL-D05`: repo/docs/dpl/README.md:27, :68
- `DPL-D06`: repo/docs/dpl/README.md:30

### NFR
- `NFR-X01`: repo/tools/wbmerge/nfr_logic.py:4, repo/tools/wbmerge/nfr_data.py:95-100, repo/tools/wbmerge/nfr_patch.py:32, repo/tools/wbmerge/nfr_ui.py:6, :108, :193, repo/tools/wbmerge/test_nfr.py:1304-1305, :1359
- `NFR-C09`: repo/tools/wbmerge/nfr_data.py:173-177, repo/tools/wbmerge/nfr_patch.py:109-111, repo/tools/wbmerge/test_nfr.py:1373-1384
- `NFR-C15`: repo/tools/wbmerge/nfr_data.py:153-160, repo/tools/wbmerge/test_nfr.py:1321-1328
- `NFR-C11`: repo/tools/wbmerge/nfr_data.py:143-144, repo/tools/wbmerge/test_nfr.py:158-160, :1340-1341
- `NFR-C12`: repo/tools/wbmerge/nfr_data.py:137-138, repo/tools/wbmerge/nfr_logic.py:74-89, repo/tools/wbmerge/test_nfr.py:1087-1125
- `NFR-C14`: repo/tools/wbmerge/nfr_logic.py:34, repo/tools/wbmerge/nfr_ui.py:232, repo/tools/wbmerge/test_nfr.py:397-401, :614-618, :912-917
- `NFR-C05`: repo/tools/wbmerge/nfr_logic.py:197, repo/tools/wbmerge/test_nfr.py:251-259
- `NFR-C01`: repo/tools/wbmerge/nfr_data.py:113, :120, repo/tools/wbmerge/nfr_logic.py:201-204, :246, repo/tools/wbmerge/nfr_patch.py:41-44, repo/tools/wbmerge/test_nfr.py:1237-1285, repo/tools/wbmerge/README.md:54, repo/HANDOFF.md:97
- `NFR-C02`: repo/tools/wbmerge/nfr_patch.py:46, repo/tools/wbmerge/test_nfr.py:1242-1243, :1286-1296, repo/tools/wbmerge/README.md:54, repo/HANDOFF.md:97
- `NFR-C03`: repo/tools/wbmerge/nfr_logic.py:5, :209-214, repo/tools/wbmerge/test_nfr.py:288-296, repo/docs/FEATURES.md:307
- `NFR-C08`: repo/tools/wbmerge/nfr_logic.py:60, repo/tools/wbmerge/test_nfr.py:162-168
- `NFR-C10`: repo/tools/wbmerge/nfr_logic.py:206-208, repo/tools/wbmerge/test_nfr.py:299-301
- `NFR-C13`: repo/tools/wbmerge/nfr_logic.py:157, :190-192, :241, repo/tools/wbmerge/test_nfr.py:329-343
- `NFR-C06`: repo/tools/wbmerge/nfr_data.py:112, :120, repo/tools/wbmerge/nfr_logic.py:132-153, :242, repo/tools/wbmerge/test_nfr.py:488-501
- `R2-B21`: repo/tools/wbmerge/nfr_logic.py:144-152, repo/tools/wbmerge/test_oso.py:119, :480-486, repo/tools/wbmerge/test_nfr.py:502-510
- `NFR-C04`: repo/tools/wbmerge/nfr_logic.py:95-104, repo/tools/wbmerge/nfr_ui.py:47, repo/tools/wbmerge/test_nfr.py:1128-1167
- `NFR-C07`: repo/tools/wbmerge/nfr_ui.py:35, :213, :227, :235, repo/tools/wbmerge/test_nfr.py:959-977
- `NFR-X03`: repo/tools/wbmerge/README.md:54
- `NFR-T01`: repo/tools/wbmerge/test_nfr.py:1231-1296
- `NFR-T02`: repo/tools/wbmerge/test_oso.py:495-496, repo/tools/wbmerge/test_nfr.py:1193-1228
- `NFR-T03`: repo/tools/wbmerge/test_nfr.py:858-870, :1164-1167
- `NFR-U02`: repo/tools/wbmerge/nfr_ui.py:48, :84-86, :198, :224, :265, repo/tools/wbmerge/test_nfr.py:763, :818, :887, :900, :994, repo/docs/FEATURES.md:311
- `NFR-U01`: repo/tools/wbmerge/nfr_data.py:113, :120, repo/tools/wbmerge/nfr_patch.py:240-242, repo/tools/wbmerge/nfr_ui.py:49, :71-95, :224-239, repo/tools/wbmerge/test_nfr.py:778-779, :932-958, repo/docs/FEATURES.md:311
- `NFR-U03`: repo/tools/wbmerge/nfr_ui.py:251-252, repo/tools/wbmerge/test_nfr.py:995-996
- `V041`: repo/tools/wbmerge/nfr_ui.py:21, :118-123, repo/tools/wbmerge/test_nfr.py:764-775, :791
- `V042`: repo/tools/wbmerge/nfr_ui.py:176-189, repo/tools/wbmerge/test_nfr.py:804-815, :835
- `V043`: repo/tools/wbmerge/nfr_ui.py:197-198, repo/tools/wbmerge/test_nfr.py:817-821
- `V044`: repo/tools/wbmerge/nfr_ui.py:51, :197, repo/tools/wbmerge/test_nfr.py:852, repo/docs/FEATURES.md:309
- `V045`: repo/tools/wbmerge/nfr_ui.py:190-193, repo/tools/wbmerge/test_nfr.py:820-821, :852-878, repo/docs/FEATURES.md:309
- `V046`: repo/tools/wbmerge/nfr_ui.py:37, :250, :256-258, repo/tools/wbmerge/test_nfr.py:997-1000
- `V049`: repo/tools/wbmerge/nfr_ui.py:249, :255, repo/tools/wbmerge/test_nfr.py:1001-1008
- `V063`: repo/tools/wbmerge/nfr_ui.py:52, :109, repo/tools/wbmerge/test_nfr.py:811-816, :836
- `V067`: repo/tools/wbmerge/test_nfr.py:820-821
- `V039-N`: repo/tools/wbmerge/nfr_logic.py:191, :229-231, :236, :243, repo/tools/wbmerge/test_nfr.py:344-351
- `V060-N`: repo/tools/wbmerge/nfr_patch.py:216-234, repo/tools/wbmerge/test_nfr.py:626-629
- `V059`(이미 참 확인): repo/tools/wbmerge/nfr_ui.py:217-219, :233
- `NFR-D02`: repo/docs/nfr/NFR_01_DESIGN.md:21
- `NFR-D03`: repo/docs/nfr/NFR_03_COMPLETE.md:101-117
- `NFR-D04`: repo/docs/nfr/NFR_01_DESIGN.md:39, :52-57, :83, :87, :97
- `R2-WB44`: repo/docs/FEATURES.md:309, repo/docs/nfr/NFR_01_DESIGN.md:87

### RTC
- `RTC-C01`: repo/tools/wbmerge/rtc_patch.py:110, :120-121, :449-456, :1642, :1660-1666, repo/tools/wbmerge/test_rtc.py:1581-1582, :1628-1635, :1852-1854
- `RTC-C04`: repo/tools/wbmerge/rtc_patch.py:854-859, :927, :1168-1175, repo/tools/wbmerge/test_rtc.py:884-893
- `RTC-C06`: repo/tools/wbmerge/rtc_patch.py:298, :472-473, :505, repo/tools/wbmerge/test_rtc.py:687-690
- `RTC-C08`: repo/tools/wbmerge/rtc_patch.py:273-274, :1670-1673, repo/tools/wbmerge/test_rtc.py:2058-2081
- `RTC-C09`: repo/tools/wbmerge/rtc_patch.py:1045-1058, :1076, :1280, :1307-1308, repo/tools/wbmerge/test_rtc.py:713-737, :1014-1029
- `RTC-C11`: repo/tools/wbmerge/rtc_patch.py:1312, repo/tools/wbmerge/test_rtc.py:1189-1194
- `RTC-C12`: repo/tools/wbmerge/rtc_patch.py:690, :926, repo/tools/wbmerge/test_rtc.py:360-361, :881-883, :1937-1938
- `RTC-C15`: repo/tools/wbmerge/rtc_patch.py:1620-1622, repo/tools/wbmerge/test_rtc.py:2082-2084
- `V001`: repo/tools/wbmerge/rtc_patch.py:210, repo/tools/wbmerge/test_rtc.py:1053-1056, :1342-1348
- `V002`: repo/tools/wbmerge/rtc_patch.py:381-382, :455, :690, :1091, repo/tools/wbmerge/test_rtc.py:1375-1389
- `V003`: repo/tools/wbmerge/rtc_patch.py:1057, repo/tools/wbmerge/test_rtc.py:730-737
- `V004`: repo/tools/wbmerge/rtc_patch.py:679, :683-684, :700-706, :860, repo/tools/wbmerge/test_rtc.py:145, :468-469, :895-903
- `U12`: repo/tools/wbmerge/rtc_patch.py:297, :411, :748-769, :1036, :1317, repo/tools/wbmerge/test_rtc.py:1196-1230 *(문서 슬롯 범위는 1절 5번 지적)*
- `RTC-T01`: repo/tools/wbmerge/test_rtc.py:1294, :1699-1700
- `RTC-T02`: repo/tools/wbmerge/test_rtc.py:143, :149-152, :444-447, :705-710
- `RTC-T03`: repo/tools/wbmerge/test_rtc.py:1628-1635, :1935
- `RTC-T04`: repo/tools/wbmerge/test_rtc.py:1729-1790
- `V005`: repo/tools/wbmerge/rtc_patch.py:197, :355-357, :613-667, repo/tools/wbmerge/test_rtc.py:488, :814-836, :905-925
- `V028`: repo/tools/wbmerge/rtc_patch.py:237-238, :1068-1073, :1095, :1102, repo/tools/wbmerge/test_rtc.py:1142-1144, :1185-1187, :1331-1338
- `V006`: repo/tools/wbmerge/rtc_patch.py:456, :1076, :1281, repo/tools/wbmerge/test_rtc.py:147, :515-516, :1941-1944
- `V012`: repo/tools/wbmerge/rtc_patch.py:165-166, :1327-1335, :1481-1484, repo/tools/wbmerge/test_rtc.py:1589-1596, :1985-1998
- `V019`: repo/tools/wbmerge/rtc_patch.py:157-160, :1346-1369, repo/tools/wbmerge/test_rtc.py:66-69, :1597-1598, :1985-1998
- `R2-WA13`: repo/tools/wbmerge/rtc_patch.py:332, repo/tools/wbmerge/test_rtc.py:1694
- `V016`: repo/tools/wbmerge/rtc_patch.py:384-388, :1218-1257, :1582-1584, :1606, repo/tools/wbmerge/test_rtc.py:1621, :1900-1924 *(하단 Esc 문구 일관성은 1절 2번 지적)*
- `V017`: repo/tools/wbmerge/rtc_patch.py:313, :326, :370, repo/tools/wbmerge/test_rtc.py:1925-1927
- `RTC-T06`: repo/tools/wbmerge/test_rtc.py:41-62, :1152-1168
- `RTC-C03`: repo/docs/rtc/RTC_02_IMPLEMENTATION.md:228, repo/docs/FEATURES.md:258
- `RTC-C05`: repo/HANDOFF.md:238
- `RTC-D01`: repo/docs/FEATURES.md:245, repo/docs/rtc/RTC_02_IMPLEMENTATION.md:42, :82, :106, :165, :170
- `RTC-D02`: repo/docs/rtc/RTC_02_IMPLEMENTATION.md:158-164, repo/HANDOFF.md:93, repo/tools/wbmerge/README.md:50, repo/tools/wbmerge/rtc_patch.py:8, repo/tools/wbmerge/test_rtc.py:3
- `RTC-D03`: repo/docs/TROUBLESHOOTING.md:166, repo/games/mount-blade-warband.md:144
- `RTC-D04`: repo/HANDOFF.md:221, repo/tools/wbmerge/README.md:50, repo/docs/TROUBLESHOOTING.md:46, repo/docs/rtc/RTC_02_IMPLEMENTATION.md:123
- `V013`: repo/docs/FEATURES.md:258
- `R2-WA17`: repo/docs/FEATURES.md:247, :249
- `R2-A14`: repo/docs/FEATURES.md:255, repo/docs/rtc/RTC_02_IMPLEMENTATION.md:102
- `R2-A33`: repo/docs/FEATURES.md:258, repo/HANDOFF.md:174, :194, repo/docs/TROUBLESHOOTING.md:464, repo/docs/rtc/RTC_02_IMPLEMENTATION.md:219, :225, :227

### SAI
- `SAI-T01`: repo/tools/wbmerge/test_sai.py:36-38, :68-78, :123-137, :207-215, :340-350
- `SAI-C01`: repo/tools/wbmerge/sai_patch.py:151-161, :218, :247, :514, :523, repo/tools/wbmerge/test_sai.py:378-385, :429-430, :805-806, :857-863
- `SAI-T03`: repo/tools/wbmerge/test_sai.py:197-201, :425-427, :485-489, :785
- `SAI-C04`: repo/tools/wbmerge/sai_patch.py:522, repo/tools/wbmerge/test_sai.py:800-804
- `SAI-C14`: repo/tools/wbmerge/sai_patch.py:158-161, :218, :514, repo/tools/wbmerge/test_sai.py:380-385, :859-863
- `SAI-C02`: repo/tools/wbmerge/sai_patch.py:70, :219-224, repo/tools/wbmerge/test_sai.py:104-105, :387-394, repo/docs/FEATURES.md:287
- `SAI-C03`: repo/tools/wbmerge/sai_patch.py:269, :281, :545, :551-562, repo/tools/wbmerge/test_sai.py:303-305, :507-520, repo/docs/FEATURES.md:291, repo/HANDOFF.md:96
- `SAI-C15`: repo/tools/wbmerge/sai_patch.py:505, :513, :522, :528, repo/tools/wbmerge/test_sai.py:808-815, :852-856
- `SAI-N01`: repo/tools/wbmerge/sai_patch.py:280, :495, repo/tools/wbmerge/test_sai.py:490-492, :727-730, :822-825
- `SAI-C05`: repo/tools/wbmerge/sai_patch.py:467-473, :481-482, :493, repo/tools/wbmerge/test_sai.py:734-754, repo/docs/FEATURES.md:288
- `SAI-C06`·`SAI-C16`: repo/tools/wbmerge/sai_patch.py:59-60, :78-79, :370-426, repo/tools/wbmerge/test_sai.py:586-665, :1079, repo/docs/FEATURES.md:294, repo/docs/sai/SAI_04_IMPL_START.md:61, repo/HANDOFF.md:96, :222, repo/tools/wbmerge/README.md:53
- `SAI-C07`: repo/tools/wbmerge/sai_patch.py:178-180, :433-441, :507-508, :650-652, repo/tools/wbmerge/test_sai.py:691-699, :816-820, :1118
- `SAI-C11`: repo/tools/wbmerge/sai_patch.py:63-64, :312-316, :356-358, repo/tools/wbmerge/test_sai.py:542, :566-573, :1081, repo/docs/FEATURES.md:293, repo/HANDOFF.md:96, :222, repo/tools/wbmerge/README.md:53
- `SAI-C17`: repo/tools/wbmerge/sai_patch.py:360-361, repo/tools/wbmerge/test_sai.py:575-583
- `SAI-C09`: repo/tools/wbmerge/sai_patch.py:174-175, :217, :232, :240, :257, :317, :367, :378, :426, :506, :530, repo/tools/wbmerge/test_sai.py:867-871
- `SAI-C10`: repo/tools/wbmerge/sai_patch.py:94-97, :696-700, :853-855, repo/tools/wbmerge/test_sai.py:1128-1147
- `CA-05`: repo/tools/wbmerge/sai_patch.py:704-729, repo/tools/wbmerge/test_sai.py:1084-1112
- `SAI-C12`: repo/tools/wbmerge/test_sai.py:1077-1169
- `SAI-T02`: repo/tools/wbmerge/test_sai.py:229-248, :276-295, :908-921
- `SAI-T04`: repo/tools/wbmerge/test_sai.py:929-954, :987-989, :1041-1043
- `SAI-T05`: repo/tools/wbmerge/test_sai.py:329-330, :370-371, :494-505, :608, :688-689, :745-749, :969-970, :1148-1164
- `SAI-X01`: repo/tools/wbmerge/sai_patch.py:506, :745, repo/tools/wbmerge/test_sai.py:760, :864
- `SAI-U03`: repo/tools/wbmerge/sai_patch.py:121, :604-606, :653-655, repo/tools/wbmerge/test_sai.py:981-983, :1125 *(합침 뒤 Esc 안내 문구 어긋남은 1절 1번 지적)*
- `SAI-U01`(+`SAI-U02`): repo/tools/wbmerge/sai_patch.py:116, :603, repo/tools/wbmerge/test_sai.py:974-980, repo/docs/FEATURES.md:295
- `SAI-N02`: repo/tools/wbmerge/sai_patch.py:112-114, repo/tools/wbmerge/test_sai.py:971
- `V015`: repo/tools/wbmerge/sai_patch.py:44, :116, :121-122, :590-633, :653-659, :796, repo/tools/wbmerge/test_sai.py:1002-1016, :1032, :1126, repo/docs/FEATURES.md:295 *(NFR 설계 문서 변수 끝 번호는 1절 4번 지적)*
- `V014`: repo/tools/wbmerge/sai_patch.py:620-622, repo/tools/wbmerge/test_sai.py:195-196, :1017-1020
- `SAI-D01`: repo/docs/FEATURES.md:287
- `SAI-D02`(+`R2-A32`): repo/docs/TROUBLESHOOTING.md:365, repo/HANDOFF.md:147, repo/docs/sai/SAI_06_IMPL_COMPLETE.md:44, :60-61
- `R2-A31`: repo/HANDOFF.md:147, repo/docs/FEATURES.md:297, repo/docs/sai/SAI_06_IMPL_COMPLETE.md:57, :62
- `SAI-D03`: repo/docs/TROUBLESHOOTING.md:474
- `SAI-C08`: repo/docs/FEATURES.md:297

## 4. 확인하지 못한 것

- **최종 통합본(`V035`·`V057` 포함) 빌드 산출물 및 전체 시험 실행 결과**: tests/summary.txt:67은 `V035`·`V057`을 합치기 전 빌드의 요약이며, 이 작업 폴더에는 생성된 모듈 txt·원본 모듈·`build\...` 산출물이 없고 터미널 실행도 금지되어 있으므로, 최종 합본에서 `validate.py`·`runall.sh` 64건 재실행 결과와 레코드 번호 일치(`build\er2\module` 대비)를 직접 확인하지 못했다.
- **엔진·WSE2 런타임 동작 및 실제 게임 화면 렌더링(캡처 필요 항목)**:
  - `DPL` `U16`: `menu_dpl_offer`에서 `jump_to_menu menu_dpl_offer`로 확인 단계에 재진입할 때 `g_notification_menu_var1`·`var2`가 유지되는지, 깃발·제목·긴 본문이 메뉴 영역에 맞는지.
  - `DPL` `V035`: 양피지·메뉴 위 어두운 알림(`dpl_donate`, `oso_ck_back`, `oso_op_close`, `oso_enforce_limit`, `omcs_xc_close`, `pctf_*` 등)과 어두운 원본 창 위 밝은 알림(`oso_cks_equip`)의 실제 배경 대비 및 가독성.
  - `NFR` `NFR-C13`: 문자열 레지스터 `s103`~`s115`가 게임 엔진의 `dialog_box`에서 정상 출력되는지(기존 확인 한계 100 초과).
  - `NFR` `R2-B21`: 본대 병종 묶음(스택) 상한 시 엔진 `party_add_members`가 실제 추가 수를 `reg0`으로 돌려주는지.
  - `NFR` `V060-N`: `conversation.txt`의 `dlga_lord_talk:nfr_ask` 위치 이동이 기존 세이브 불러오기에서 대화 상태·줄을 깨지 않는지.
  - `RTC` `RTC-C01`: 쓰러진 뒤 자유 카메라 종료 시 `deathcam_total_rotx` 부호가 실제 시점 기울기와 맞는지.
  - `RTC` `RTC-C09`: F1~F8 입력 시 엔진 명령 트리거(`ti_on_order_issued`)가 키 입력과 같은 프레임~7프레임 안에 도달하는지.
  - `RTC` `V006`: `show_object_details_overlay 0/1`이 자유 카메라 동안 병사 이름 상자를 실제로 숨기고 종료·다음 장면에서 복원하는지.
  - `RTC` `V012`·`V019`·`RTC-T06`: 19칸 `module_controls_template.ini`에서 엔진이 20번째 빈 줄을 그리지 않는지, 긴 키 이름 및 작은 지도 표시 때 위쪽 힌트 줄·바탕판의 실제 픽셀 폭과 겹침 여부.
  - `SAI` `SAI-C14`: `agent_get_ammo_for_slot`이 활·투창 혼용 병사에서 오류 없이 칸별 탄 수를 돌려주는지.
  - `SAI` `V014`·`V015`: WSE2 연산 `overlay_get_val`(4900)이 Esc 직전 입력 중인 숫자 상자 값을 오류 없이 읽어 저장하는지, 조건 치환과 `^` 줄바꿈이 섞인 `qstr_sai_note`가 양쪽 상태에서 깨지지 않는지.
- **V035의 타 단위 생성기 본문 전체**: `V035`가 고친 타 단위 파일 중 `oso_ckstat.py`, `oso_ui.py`, `pctf_const.py`, `pctf_ui.py`, `pctf_screens.py`, `pctf_scripts.py`, `core_patch.py` 및 각 시험(`test_oso.py`, `test_oso_cheat.py`, `test_omcs_army.py`, `test_core.py`, `test_tree_cfg.py`)은 직접 확인했으나, 나머지 `oso_*.py`·`omcs_*.py` 생성기 개별 줄의 색 인자 치환은 `test_oso.py:600-629`·`test_omcs_army.py:298-311`의 전수 검사 정의와 `diff/DPL.diff`의 `8f6d390` 커밋 diff로 확인했고 해당 타 단위 생성기 파일 자체는 전수 열람하지 않았다.

## 5. 검토 범위

- **공통 문서·규칙·요약**: fix/FIX_COMMON.md, work/RULES2.md, work/SCREENS.md, tests/summary.txt
- **단위 지시서(전부)**: fix/unit/DPL.md, fix/unit/NFR.md, fix/unit/RTC.md, fix/unit/SAI.md
- **작업자 보고서(8편 전부)**: fix/FIX_REPORT_1_DPL.md, fix/FIX_REPORT_DPL23.md, fix/FIX_REPORT_V035.md, fix/FIX_REPORT_NFR.md, fix/FIX_REPORT_1_RTC.md, fix/FIX_REPORT_RTC23.md, fix/FIX_REPORT_1_SAI.md, fix/FIX_REPORT_SAI23.md
- **Diff(전부)**: diff/DPL.diff(`V035` 커밋 `8f6d390` 포함), diff/NFR.diff, diff/RTC.diff, diff/SAI.diff, diff/V035.diff(빈 파일)
- **최종 `repo/` — DPL**: dpl_data.py, dpl_dfes.py, dpl_treaty.py, dpl_ui.py, dpl_patch.py, dpl_ranges.py, dpl_ranges.json, dpl_colors.py, test_dpl.py, dfes_ui.py(1~160), dfes_raid.py(1~38), test_dfes.py(70~120, 1540~1580), docs/dpl/README.md, docs/dpl/DPL_02_LOG.md
- **최종 `repo/` — NFR**: nfr_data.py, nfr_logic.py, nfr_ui.py, nfr_patch.py, test_nfr.py, docs/nfr/NFR_01_DESIGN.md, docs/nfr/NFR_03_COMPLETE.md
- **최종 `repo/` — RTC**: rtc_patch.py, test_rtc.py, docs/rtc/RTC_02_IMPLEMENTATION.md, games/mount-blade-warband.md(120~170)
- **최종 `repo/` — SAI**: sai_patch.py, test_sai.py, docs/sai/SAI_04_IMPL_START.md, docs/sai/SAI_06_IMPL_COMPLETE.md
- **최종 `repo/` — 공용·합침 확인 파일**: HANDOFF.md, docs/FEATURES.md(230~321), docs/TROUBLESHOOTING.md(35~75, 150~190, 355~502), tools/wbmerge/README.md, menu_group.py, oso_ui.py(1~170), oso_const.py(210~235), oso_ckstat.py(175~250), port_features.py(1~120), pf_settings.py(1~120), chain.py, runall.sh, test_oso.py(105~140, 460~650), test_oso_cheat.py(155~185), test_omcs_army.py(290~330), pctf_const.py(1~70), pctf_ui.py(15~55), pctf_screens.py(105~135), pctf_scripts.py(525~560), core_patch.py(405~445), test_core.py(2325~2365), test_tree_cfg.py(35~95), header_operations.py(420~450, 690~730, 1185~1310, 1780~1860, 2450~2690, 3550~3680, 3865~3900)
