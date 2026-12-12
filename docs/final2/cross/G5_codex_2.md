# G5 수정 결과 검토 — RTC(전장 지휘), SAI(병사 AI)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 어떤 상황에서 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | RTC·U12·RTC-C06 | C 합침 | 하 | `repo/HANDOFF.md:222`; `repo/tools/wbmerge/rtc_patch.py:296-298` | 현재 슬롯 현황표는 RTC 병사 슬롯을 `1210~1212`로 적었지만, 최종 생성기는 U12의 `1213`, `1214`와 RTC-C06의 `1215`까지 사용한다. 이 현황표를 기준으로 후속 슬롯을 배정하면 기존 RTC 슬롯과 충돌할 수 있다. | `HANDOFF.md`의 현재 슬롯 현황을 `1210~1215`로 고치고 `1213~1215`의 용도를 함께 적는다. |

## 2. 지시와 다르게 한 것의 판정

### `FIX_REPORT_1_RTC.md`

1. RTC-C09/V003 시험에 준비 코드의 순서와 `rtc_ofrm=0`, `rtc_on=1`을 추가한 것: **옳다**. 각 시험이 이전 시험 상태에 의존하지 않게 만드는 초기화다.
2. V001에서 시험 주석도 함께 바꾼 것: **옳다**. 바뀐 단정과 주석을 일치시킨 변경이다.
3. RTC-C08·RTC-C15 시험에 `stops()`·`broken()` 보조 함수를 둔 것: **옳다**. 중단·연결 단정을 반복 없이 표현하며 검사 의미를 바꾸지 않는다.
4. U12의 일곱 번째 단정이 `1213~1214`뿐 아니라 `1215`도 검사한 것: **옳다**. RTC-C06 슬롯과의 연속 배치를 함께 고정하여 충돌 회귀를 잡는다.
5. RTC-C01 범위 기대값에 `(val_or, "$rtc_fl", 2)`를 포함한 것: **옳다**. 최종 해당 갈래에 실제로 필요한 비트 설정을 검사한다.

### `FIX_REPORT_RTC23.md`

1. V005 시험 VM의 `display_message`가 호출 당시 레지스터 상태를 `mregs`에 저장하고 그 값을 검사한 것: **옳다**. 이후 연산의 레지스터 덮어쓰기로 잘못된 결과를 읽는 일을 막는다.
2. V016 범위 기대 훅을 4줄에서 6줄로 바꾼 것: **옳다**. 최종 훅의 실제 구성 전체를 검사한다.
3. V019 검사에서 `PortError`를 잡아 `FAIL`로 기록한 것: **옳다**. 빌드 검사가 예외로 중단되지 않고 결함으로 보고된다.
4. RTC 문서의 코드 식별자에 백틱을 보탠 것: **옳다**. 사실이나 동작을 바꾸지 않는 식별자 표기 정정이다.

### `FIX_REPORT_1_SAI.md`

1. SAI-C03 시험에서 남은 7개 궁병 템플릿의 volley 인자도 `1`인지 검사한 것: **옳다**. 아홉 템플릿 전체에 대한 회귀 검사가 된다.
2. SAI-C06의 기존 발차기 쿨다운 시험이 두 번째 호출 전에 `SL_KSEEN`을 다시 설정한 것: **옳다**. 첫 호출의 상태 변경 때문에 두 번째 호출이 다른 이유로 통과하는 일을 막는다.
3. SAI-C06·SAI-C16 시험이 슬롯 상수를 먼저 추가한 중간 상태에서 실패한 것: **옳다**. 최종 수정 전 실패를 확인한 정상적인 작업 순서이며 최종 코드에는 문제가 없다.
4. T02 기대 트리거 목록을 상단 상수로 옮기고 C03이 `NINE`·`WALLS`를 재사용한 것: **옳다**. 기대 집합의 뜻을 유지하면서 중복을 제거했다.
5. T05의 두 단정이 이전 준비를 재사용하되 필요한 상태를 다시 설정한 것: **옳다**. 시험 간 숨은 상태 의존을 남기지 않는다.
6. C12가 거부 오류의 정확한 문구도 검사한 것: **옳다**. 거부 여부뿐 아니라 잘못된 진단 문구까지 잡는다.

### `FIX_REPORT_SAI23.md`

1. `DPL_TEXTS`·`POPUP_MESHES` 목록과 반복 빌드 검사를 추가한 것: **옳다**. 지정된 대상 전체의 누락을 같은 방식으로 검사하며 범위를 넓히지 않는다.
2. V015 확인 창 뒤에 일반 화면을 다시 그려 겹치는 overlay ID를 검사한 것: **옳다**. 확인 창과 본 화면의 ID 재사용으로 생길 수 있는 잘못된 판정을 피한다.
3. SAI-D02에서 과거 문장을 보존하여 같은 구절이 두 번 남았고, 지시된 “한 번” 조건과 달라진 것: **옳다**. 해당 문서는 이력 문서이며 과거 기록 보존과 새 정정 문장 추가가 지시된 방법에 맞는다.
4. `HANDOFF.md`에서 구절 삭제 뒤 문법을 함께 고친 것: **옳다**. 삭제로 생긴 비문을 바로잡은 부수 정정이다.

## 3. 최종 코드에서 이행을 확인한 항목

### RTC

| 항목 ID | 확인 근거 |
| --- | --- |
| RTC-T03 | `repo/tools/wbmerge/test_rtc.py:1936-1938` |
| RTC-T01 | `repo/tools/wbmerge/test_rtc.py:1694-1700` |
| RTC-C12 | `repo/tools/wbmerge/rtc_patch.py:688-691`; `repo/tools/wbmerge/test_rtc.py:880-883` |
| RTC-C01·RTC-C02·RTC-C13 | `repo/tools/wbmerge/rtc_patch.py:443-456`; `repo/tools/wbmerge/test_rtc.py:1628-1635` |
| RTC-T02·RTC-T07 | `repo/tools/wbmerge/test_rtc.py:1628-1635` |
| RTC-C06 | `repo/tools/wbmerge/rtc_patch.py:468-474`; `repo/tools/wbmerge/rtc_patch.py:496-506` |
| RTC-C09 | `repo/tools/wbmerge/rtc_patch.py:1045-1058`; `repo/tools/wbmerge/test_rtc.py:1023` |
| V003 | `repo/tools/wbmerge/rtc_patch.py:1054-1057`; `repo/tools/wbmerge/test_rtc.py:729-737` |
| RTC-C11 | `repo/tools/wbmerge/rtc_patch.py:1311-1312`; `repo/tools/wbmerge/test_rtc.py:1188-1193` |
| V002·RTC-C10·R2-WD22·RTC-U01 | `repo/tools/wbmerge/rtc_patch.py:1170-1175`; `repo/tools/wbmerge/test_rtc.py:1374-1389` |
| V001·RTC-U02 | `repo/tools/wbmerge/rtc_patch.py:943-951`; `repo/tools/wbmerge/test_rtc.py:1054-1057` |
| RTC-C04·R2-WA14 | `repo/tools/wbmerge/rtc_patch.py:848-860`; `repo/tools/wbmerge/rtc_patch.py:1167-1175` |
| V004·U19-가 | `repo/tools/wbmerge/rtc_patch.py:679-706`; `repo/tools/wbmerge/test_rtc.py:894-903` |
| U12·O20 | `repo/tools/wbmerge/rtc_patch.py:748-768`; `repo/tools/wbmerge/rtc_patch.py:1315-1317`; `repo/tools/wbmerge/test_rtc.py:1196-1230` |
| RTC-C08 | `repo/tools/wbmerge/rtc_patch.py:1669-1673`; `repo/tools/wbmerge/test_rtc.py:2079-2081` |
| RTC-C15·RTC-T05 | `repo/tools/wbmerge/rtc_patch.py:1620-1622`; `repo/tools/wbmerge/test_rtc.py:2084` |
| RTC-T04 | `repo/tools/wbmerge/rtc_patch.py:147-160`; `repo/tools/wbmerge/test_rtc.py:47-69` |
| V005·U10·R2-WA15 | `repo/tools/wbmerge/rtc_patch.py:613-667`; `repo/tools/wbmerge/test_rtc.py:904-925` |
| V028 | `repo/tools/wbmerge/rtc_patch.py:1071-1104`; `repo/tools/wbmerge/test_rtc.py:1186-1187` |
| V006 | `repo/tools/wbmerge/rtc_patch.py:1074-1076`; `repo/tools/wbmerge/test_rtc.py:1940-1944` |
| V012 | `repo/tools/wbmerge/rtc_patch.py:147-166`; `repo/tools/wbmerge/rtc_patch.py:1344-1349` |
| V019·R2-WA11 | `repo/tools/wbmerge/rtc_patch.py:147-160` |
| R2-WA13 | `repo/tools/wbmerge/rtc_patch.py:309`; `repo/tools/wbmerge/rtc_patch.py:332` |
| V016·U19-라 | `repo/tools/wbmerge/rtc_patch.py:1209-1256`; `repo/tools/wbmerge/test_rtc.py:1899-1924` |
| V017·R2-WA12·V018 | `repo/tools/wbmerge/rtc_patch.py:313`; `repo/tools/wbmerge/rtc_patch.py:326`; `repo/tools/wbmerge/rtc_patch.py:370` |
| RTC-T06 | `repo/tools/wbmerge/test_rtc.py:1162` |
| RTC-C03 | `repo/docs/rtc/RTC_02_IMPLEMENTATION.md:228` |
| RTC-C05 | `repo/HANDOFF.md:238` |
| RTC-D01 | `repo/docs/FEATURES.md:245`; `repo/docs/rtc/RTC_02_IMPLEMENTATION.md:42` |
| RTC-D02 | `repo/docs/rtc/RTC_02_IMPLEMENTATION.md:158-164`; `repo/HANDOFF.md:93` |
| RTC-D03 | `repo/games/mount-blade-warband.md:144` |
| RTC-D04 | `repo/HANDOFF.md:221`; `repo/docs/rtc/RTC_02_IMPLEMENTATION.md:123` |
| V013 | `repo/docs/FEATURES.md:258` |
| R2-WA17 | `repo/docs/FEATURES.md:247`; `repo/docs/FEATURES.md:249` |
| R2-A14 | `repo/docs/FEATURES.md:255` |
| R2-A33 | `repo/docs/rtc/RTC_02_IMPLEMENTATION.md:219`; `repo/docs/rtc/RTC_02_IMPLEMENTATION.md:227` |

### SAI

| 항목 ID | 확인 근거 |
| --- | --- |
| SAI-T01 | `repo/tools/wbmerge/test_sai.py:197-201` |
| SAI-C01 | `repo/tools/wbmerge/sai_patch.py:251-256`; `repo/tools/wbmerge/sai_patch.py:283-284` |
| SAI-T03 | `repo/tools/wbmerge/sai_patch.py:151-161`; `repo/tools/wbmerge/test_sai.py:342-350` |
| SAI-C04 | `repo/tools/wbmerge/sai_patch.py:522-526` |
| SAI-C14 | `repo/tools/wbmerge/sai_patch.py:151-161`; `repo/tools/wbmerge/sai_patch.py:523` |
| SAI-C02 | `repo/tools/wbmerge/sai_patch.py:213-231` |
| SAI-C03 | `repo/tools/wbmerge/sai_patch.py:555-562`; `repo/tools/wbmerge/test_sai.py:303-305` |
| SAI-C15 | `repo/tools/wbmerge/sai_patch.py:279-280`; `repo/tools/wbmerge/sai_patch.py:518-528` |
| SAI-N01 | `repo/tools/wbmerge/sai_patch.py:513-528` |
| SAI-C05 | `repo/tools/wbmerge/sai_patch.py:448-497` |
| SAI-C06 | `repo/tools/wbmerge/sai_patch.py:370-425`; `repo/tools/wbmerge/test_sai.py:603-658` |
| SAI-C16 | `repo/tools/wbmerge/sai_patch.py:421-424` |
| SAI-C07 | `repo/tools/wbmerge/sai_patch.py:429-445`; `repo/tools/wbmerge/sai_patch.py:500-530` |
| SAI-C11 | `repo/tools/wbmerge/sai_patch.py:360-363` |
| SAI-C17 | `repo/tools/wbmerge/sai_patch.py:312-316`; `repo/tools/wbmerge/sai_patch.py:354-359` |
| SAI-C09 | `repo/tools/wbmerge/sai_patch.py:173-175`; `repo/tools/wbmerge/test_sai.py:871` |
| SAI-C10 | `repo/tools/wbmerge/sai_patch.py:696-703` |
| CA-05 | `repo/tools/wbmerge/sai_patch.py:706-729` |
| SAI-C12 | `repo/tools/wbmerge/sai_patch.py:853-857` |
| SAI-T02 | `repo/tools/wbmerge/test_sai.py:228-305`; `repo/tools/wbmerge/test_sai.py:877-921` |
| SAI-T04 | `repo/tools/wbmerge/test_sai.py:1031-1043` |
| SAI-T05 | `repo/tools/wbmerge/test_sai.py:330-332`; `repo/tools/wbmerge/test_sai.py:1078-1164` |
| SAI-X01 | `repo/tools/wbmerge/sai_patch.py:500-530`; `repo/tools/wbmerge/test_sai.py:864` |
| SAI-U03 | `repo/tools/wbmerge/sai_patch.py:603-606` |
| SAI-U01·SAI-U02 | `repo/tools/wbmerge/sai_patch.py:115-116`; `repo/tools/wbmerge/test_sai.py:973-980` |
| SAI-N02 | `repo/tools/wbmerge/sai_patch.py:112-114`; `repo/tools/wbmerge/test_sai.py:971` |
| V015 | `repo/tools/wbmerge/sai_patch.py:39-44`; `repo/tools/wbmerge/sai_patch.py:591-617`; `repo/tools/wbmerge/test_sai.py:1005-1016` |
| V014 | `repo/tools/wbmerge/sai_patch.py:618-622`; `repo/tools/wbmerge/test_sai.py:1018-1020` |
| SAI-D01 | `repo/docs/FEATURES.md:287` |
| SAI-D02·R2-A32 | `repo/docs/sai/SAI_06_IMPL_COMPLETE.md:61` |
| R2-A31 | `repo/docs/sai/SAI_06_IMPL_COMPLETE.md:62`; `repo/HANDOFF.md:147` |
| SAI-D03 | `repo/HANDOFF.md:147` |
| SAI-C08 | `repo/docs/FEATURES.md:297` |

## 4. 확인하지 못한 것

- 생성된 모듈 txt, 원본 모듈 및 게임 캡처가 없으므로 실제 컴파일 결과와 게임 실행 중 표시·동작은 확인하지 못했다.
- RTC-C09의 실제 `ti_on_order_issued` 호출 시점, V006의 실제 전장 오브젝트 표시, V028 지도 가독성과 화면 충돌, V012·V019의 실제 WSE2 화면 동작은 정적 생성기 코드까지만 확인했다.
- SAI의 개별 병사 AI 실행 결과, V014의 실제 엔진 `overlay_get_val` 동작 및 팝업 렌더링은 정적 코드까지만 확인했다.
- 이번 검토에서는 시험을 실행하지 않았다. `tests/summary.txt:34`, `tests/summary.txt:36`에는 SAI·RTC 시험 종료 코드가 각각 0으로 기록되어 있으나, `tests/summary.txt:67`에 이 결과가 V035·V057 합침 전 실행이라고 적혀 있다. 최종 합침 상태의 전체 시험 성공 여부는 이 자료만으로 확인할 수 없다.
- `diff/V035.diff`와 `diff/V057.diff`는 작업 폴더에 없었다.

## 5. 검토 범위

- 지시·공통 결정: `fix/FIX_COMMON.md`, `fix/unit/RTC.md`, `fix/unit/SAI.md`
- 작업자 보고서: `fix/FIX_REPORT_1_RTC.md`, `fix/FIX_REPORT_RTC23.md`, `fix/FIX_REPORT_1_SAI.md`, `fix/FIX_REPORT_SAI23.md`
- diff: `diff/RTC.diff`, `diff/SAI.diff`의 각 3개 커밋 제목·본문, 변경 파일 목록 및 항목 관련 hunk. 두 diff 전체를 처음부터 끝까지 줄 단위로 대조하지는 않았다.
- 최종 생성기·시험: `repo/tools/wbmerge/rtc_patch.py`, `repo/tools/wbmerge/test_rtc.py`, `repo/tools/wbmerge/sai_patch.py`, `repo/tools/wbmerge/test_sai.py`, `repo/tools/wbmerge/port_features.py`의 관련 부분
- 최종 문서: `repo/HANDOFF.md`, `repo/docs/FEATURES.md`, `repo/docs/TROUBLESHOOTING.md`, `repo/docs/rtc/RTC_02_IMPLEMENTATION.md`, `repo/docs/sai/SAI_04_IMPL_START.md`, `repo/docs/sai/SAI_06_IMPL_COMPLETE.md`, `repo/games/mount-blade-warband.md`
- 시험 기록: `tests/summary.txt`
