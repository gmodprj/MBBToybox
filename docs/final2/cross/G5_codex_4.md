# G5 수정 결과 검토 — OSO2(기사단 요새·기사단 군사 지휘), PCTF2(병종 공방)

## 1. 지적

없음.

## 2. 지시와 다르게 한 것의 판정

### OSO2 보고서

- `R2-C16`: 옳다. 시험 세계에 영주 군대가 실제로 있으며 기대값도 작전 중으로 바뀌었다(`repo/tools/wbmerge/test_omcs_core.py:210`).
- `R2-C17`: 옳다. 지휘관·군대 목록 시험이 영주를 작전 중으로 분류한다(`repo/tools/wbmerge/test_omcs_cmd.py:179-183`, `repo/tools/wbmerge/test_omcs_army.py:291-295`).
- `R2-WC20`: 옳다. 원래 제목을 제외하고 새 안내 줄의 자리와 겹침을 검사한다(`repo/tools/wbmerge/test_oso_ckstat.py:295`).
- `R2-WC33`: 옳다. 단위 작업 당시의 숫자 색 사용은 합침 뒤 `NOTE_BAD`로 정리됐다(`repo/tools/wbmerge/oso_ckstat.py:301-302`).
- `OSO2-D03`: 옳다. 현재 문서는 움직이는 행 번호 대신 `OSO_24 5장`을 가리킨다(`repo/docs/oso/OSO_DECISIONS.md:137`, `repo/docs/oso/OSO_24_CK_STATS.md:57`).

### PCTF2 보고서

- `PCTF2-C09`: 옳다. `recruit_cost`의 `-1`은 무료이고 `-2` 이하만 거부한다(`repo/tools/pctf/tree_cfg.py:183-191`).
- `V080`: 옳다. 실제로 누르지 않은 두 버튼의 결과는 단정하지 않고, 관찰된 두 버튼만 문서화했다(`repo/docs/FEATURES.md:218`).
- `R2-C22`·`PCTF2-N01-D`: 옳다. 레벨 제한과 과거 1979 상태를 같은 괄호에 사실대로 합쳤다(`repo/docs/FEATURES.md:48`).
- `PCTF2-C02`: 옳다. `pop(..., None)`은 목록이 이미 없는 변형에서도 시험을 계속 진행하게 한다(`repo/tools/pctf/test_core.py:2277`).
- `PCTF2-C18`: 옳다. `준비한 파일:`과 `준비 폴더:`가 서로 다른 결과를 구별한다(`repo/tools/pctf/tree_cfg.py:732`, `repo/tools/pctf/tree_cfg.py:742`).
- `PCTF2-U01`: 옳다. 해당 세 칸은 실제로 글자 상자다(`repo/tools/pctf/pctf_const.py:216-218`, `repo/tools/pctf/pctf_screens.py:207-217`).
- `PCTF2-T04`의 되돌려 보기 설명: 옳다. 바깥 `gt`만 없애도 안쪽의 `ge lv, target`이 즉시 반복을 끝내므로 동작과 단정은 그대로다(`repo/tools/pctf/pctf_scripts.py:1491`, `repo/tools/pctf/pctf_scripts.py:1504`, `repo/tools/pctf/test_core.py:2818-2822`).

### V035 보고서

- `msgcol` 길이 맞춤 대입: 옳다. 메시지를 더하기 전에 현재 메시지 길이 이후를 새 색 하나로 바꿔 두 목록을 맞춘다(`repo/tools/wbmerge/test_oso.py:501`, `repo/tools/wbmerge/test_dfes.py:92-93`).
- PCTF 최종 메뉴·화면 색 단정을 `test_tree_cfg.py`에 둔 것: 옳다(`repo/tools/pctf/test_tree_cfg.py:65`).
- `fc_started` 시험을 색 상수에 맞춘 것: 옳다(`repo/tools/wbmerge/test_oso_cheat.py:165`).

### V057 보고서

- `BLD-D07`: 옳다. 실제 문서는 계속 약 2분이라고 적는다(`repo/tools/wbmerge/README.md:33`).
- `BLD-D08`: 옳다. 수치는 ‘2차 검수 수정 빌드’ 기준이라고 명시했다(`repo/HANDOFF.md:15`).
- `docs/nfr/NFR_PLAN.md`의 위치 설명 유지: 옳다. NFR 선택지는 여전히 `menu_camp_mods`에 들어간다(`repo/docs/nfr/NFR_PLAN.md:158`).

## 3. 최종 코드에서 이행을 확인한 항목

- `OSO2-C01`·`OSO2-T01`: 목표 차이를 병종과 `_save` 양쪽에 반영한다(`repo/tools/wbmerge/oso_ckstat.py:148-159`, `repo/tools/wbmerge/test_oso_ckstat.py:136-148`).
- `OSO2-C02`·`OSO2-T02`·`OSO2-X03`: 지난 목표 슬롯 960~979와 옛 세이브 처리를 넣고 예약했다(`repo/tools/wbmerge/oso_ckstat.py:23-24`, `repo/tools/wbmerge/port_features.py:50`, `repo/tools/wbmerge/test_oso_ckstat.py:171`).
- `OSO2-C06`: 가져오기 뒤 `reg0` 반환값을 보존한다(`repo/tools/wbmerge/oso_patch.py:252`).
- `U14`: 요새 메뉴 설정 진입, 진입 경로 보관, 경로별 복귀가 들어갔다(`repo/tools/wbmerge/oso_patch.py:334-339`, `repo/tools/wbmerge/oso_patch.py:461-462`, `repo/tools/wbmerge/oso_patch.py:513`).
- `OSO2-C03`·`OSO2-T03`: 장비 화면 복귀가 요새 경로와 야영 경로를 구분한다(`repo/tools/wbmerge/oso_ckstat.py:228-231`, `repo/tools/wbmerge/test_oso_ckstat.py:338-354`).
- `OSO2-U03`: `oso_cheat`가 배치 끝 2270번에 있으며 설정·OMCS 화면이 같은 값을 쓴다(`repo/tools/wbmerge/oso_layout.json:274`, `repo/tools/wbmerge/oso_patch.py:80`, `repo/tools/wbmerge/oso_cheat.py:176-184`, `repo/tools/wbmerge/omcs_ui.py:161-170`).
- `OSO2-C05`·`OSO2-T05`·`OSO2-D07`: 값 624 장비가 빠지던 가격대 틈을 닫았다(`repo/tools/wbmerge/oso_orders.py:242-249`, `repo/tools/wbmerge/test_oso_orders.py:329`).
- `OSO2-T06`: 개인 기사단 지부의 건설 조건 미달 상태를 따로 보존한다(`repo/tools/wbmerge/oso_eximp.py:258-262`, `repo/tools/wbmerge/oso_eximp.py:370`).
- `OSO2-T07`·`OSO2-T08`: 능력치 기록과 건너뛰는 기사단 경계 시험이 추가됐다(`repo/tools/wbmerge/test_oso.py:3814`, `repo/tools/wbmerge/test_omcs_order.py:176`).
- `OSO2-X01`·`OSO2-X02`: 끝 모듈 계약 시험과 야영 메뉴 머리의 화면 전환 거부가 있다(`repo/tools/wbmerge/test_oso_late.py:1`, `repo/tools/wbmerge/oso_patch.py:583-596`).
- `R2-C01`·`R2-C10`·`R2-C11`: 즉시 완공·무료 문구와 비용 0 알림 처리가 들어갔다(`repo/tools/wbmerge/oso_screens.py:604`, `repo/tools/wbmerge/oso_const.py:539-549`, `repo/tools/wbmerge/test_oso_cheat.py:78-98`).
- `R2-C14`·`R2-C15`: 상한에서 0 디나르 성공 문구 대신 상한 사유를 알린다(`repo/tools/wbmerge/oso_const.py:546`, `repo/tools/wbmerge/test_oso_cheat.py:68-69`, `repo/tools/wbmerge/test_omcs_cmd.py:297-299`).
- `R2-C16`·`R2-C17`: 영주 군대가 작전 중 수와 목록에 포함된다(`repo/tools/wbmerge/omcs_core.py:167-176`, `repo/tools/wbmerge/omcs_cmd.py:199-207`, `repo/tools/wbmerge/omcs_army.py:355-362`).
- `R2-C18`: 영주 군대의 실행 불가 버튼 넷이 흐린 색이다(`repo/tools/wbmerge/omcs_ui_army.py:82-100`).
- `U19-나`·`OSO2-T04`: 네 쪽 넘김 버튼과 순환·겹침 시험이 들어갔다(`repo/tools/wbmerge/oso_screens.py:46-54`, `repo/tools/wbmerge/test_oso.py:1926-1937`, `repo/tools/wbmerge/test_oso_orders.py:341-351`).
- `V082`: 최종 PCTF 켬/끔 문구와 시험이 맞는다(`repo/tools/pctf/test_core.py:3500-3501`).
- `R2-WC14`·`R2-WC20`: 교체 중 줄의 초록색과 요구치 안내 두 줄을 확인했다(`repo/tools/wbmerge/test_oso_orders.py:388-392`, `repo/tools/wbmerge/oso_const.py:548`).
- `R2-WC23`·`R2-WC24`: ‘기사단 군사 지휘’와 게임 번역식 속성·숙련 이름을 쓴다(`repo/tools/wbmerge/omcs_ui.py:34`, `repo/tools/wbmerge/omcs_ui_cmd.py:26`).
- `R2-WC32`·`R2-WC33`: 하단 아이콘을 없애고 미적용 값이 있으면 병종 전환을 막는다(`repo/tools/wbmerge/test_oso_ckstat.py:281-296`, `repo/tools/wbmerge/oso_ckstat.py:301-305`).
- `R2-WD30`·`R2-WD37`: 확인 패널 두 줄을 분리하고 무료 치트에서는 비용 안내를 숨긴다(`repo/tools/wbmerge/oso_ckstat.py:280`, `repo/tools/wbmerge/oso_ckstat.py:289-290`).
- `R2-C09`: 원본 장비 창의 알림은 색 인자를 붙이지 않는다(`repo/tools/wbmerge/oso_ckstat.py:206-211`, `repo/tools/wbmerge/test_oso_ckstat.py:315`).
- `OSO2-D01`~`OSO2-D06`·`OSO2-C04`: 수치 설정 수, 변수 범위, 복귀 방식, A144, 지난 목표 슬롯, 기능을 꺼도 적용되는 보너스가 문서에 반영됐다(`repo/docs/FEATURES.md:142`, `repo/docs/oso/OSO_11_SAVE_COMPATIBILITY.md:20`, `repo/docs/oso/OSO_11_SAVE_COMPATIBILITY.md:175-182`, `repo/docs/oso/OSO_24_CK_STATS.md:39-57`, `repo/docs/oso/OSO_DECISIONS.md:132-137`).
- `V078`·`PCTF2-T01`·`PCTF2-N01`: 목표와 쌍둥이 레벨 상한이 62이며 63을 글자로 거부하는 시험이 있다(`repo/tools/pctf/pctf_const.py:81-82`, `repo/tools/pctf/pctf_scripts.py:1500-1504`, `repo/tools/pctf/pctf_scripts.py:1543-1545`, `repo/tools/pctf/test_tree_cfg.py:139-148`).
- `PCTF2-C05`·`PCTF2-T04`: 입력 없는 레벨 올리기가 목표를 덮지 않고 목표 이상·0에서 경험치를 넣지 않는다(`repo/tools/pctf/test_core.py:2800-2822`).
- `PCTF2-C01`·`PCTF2-T02`: 합쳐지는 스택의 경험치와 승급 가능 수를 보존하고 양방향을 시험한다(`repo/tools/pctf/pctf_scripts.py:1574-1600`, `repo/tools/pctf/test_core.py:2667`, `repo/tools/pctf/test_core.py:2841`).
- `PCTF2-C02`·`PCTF2-C03`: 목록에 없는 기존 파일을 등록하고 같은 이름 저장은 덮어쓰기 확인을 거친다(`repo/tools/pctf/pctf_scripts.py:1412-1418`, `repo/tools/pctf/pctf_screens.py:1934-1936`, `repo/tools/pctf/pctf_screens.py:2051-2080`).
- `PCTF2-T03`·`PCTF2-C04`: 저장 콜백을 공용 함수로 만들고 저장 실패 알림을 낸다(`repo/tools/pctf/core_patch.py:56-61`, `repo/tools/pctf/core_patch.py:300`, `repo/tools/pctf/test_core.py:2304-2310`).
- `PCTF2-T07`·`PCTF2-C06`·`PCTF2-C08`·`PCTF2-C09`·`PCTF2-C07`: 모듈 경로 변경, Root 누락, 명세 오류 수집, 값 범위와 접두사 요구치를 처리한다(`repo/tools/pctf/tree_cfg.py:14`, `repo/tools/pctf/tree_cfg.py:172-191`, `repo/tools/pctf/tree_cfg.py:243-247`, `repo/tools/pctf/tree_cfg.py:291-317`).
- `PCTF2-T05`·`PCTF2-C17`·`PCTF2-C10`·`PCTF2-C16`·`PCTF2-C11`·`PCTF2-C18`·`PCTF2-X01`·`PCTF2-D04`: CLI 인수, 검증 전 쓰기 금지, 검사 종료 코드, WSE 경고, 부분 실패, 준비 폴더 정리와 glob 처리가 구현됐다(`repo/tools/pctf/tree_cfg.py:645-704`, `repo/tools/pctf/tree_cfg.py:721-742`, `repo/tools/pctf/test_tree_cfg.py:416-558`).
- `PCTF2-C12`: 장비·능력치가 없는 병종도 감사 과정이 끝까지 돈다(`repo/tools/pctf/test_tree_cfg.py:331`).
- `PCTF2-C13`·`PCTF2-C14`: 접두사 요구치 가산과 모든 병종의 화기 숙련값을 생성한다(`repo/tools/pctf/trees/build_phoenix12.py:319-373`, `repo/tools/pctf/trees/build_phoenix12.py:443-460`).
- `PCTF2-C15`: 방패 후보 누락은 실패하고 기병창 대체는 결과에 기록한다(`repo/tools/pctf/trees/build_orders.py:310-323`, `repo/tools/pctf/trees/build_orders.py:355-376`).
- `PCTF2-T06`: 불사조 총사대 생성 함수를 직접 시험한다(`repo/tools/pctf/trees/build_phoenix12.py:417-443`, `repo/tools/pctf/test_tree_cfg.py:388`).
- `PCTF2-U01`: 세 비용 칸을 글자 상자로 만들고 정수 확인·범위 제한 뒤 저장한다(`repo/tools/pctf/pctf_screens.py:46-51`, `repo/tools/pctf/pctf_screens.py:207-217`).
- `O30`·`R2-WC46`·`R2-WC02`: 상태 줄이 y=724에 있고 즉시 갱신할 오버레이 번호를 별도 슬롯에 둔다(`repo/tools/pctf/pctf_ui.py:19-38`, `repo/tools/pctf/pctf_const.py:241`).
- `R2-WC05`·`V086`·`R2-WC24-P`: 설정 복귀 버튼은 ‘완료’이고 속성·숙련 이름과 폭 시험이 있다(`repo/tools/pctf/pctf_const.py:313`, `repo/tools/pctf/pctf_const.py:163-175`, `repo/tools/pctf/test_core.py:3479-3537`).
- `PCTF2-D03`·`PCTF2-D05`: 글자 상자와 0~62 범위가 문서에 반영됐다(`repo/HANDOFF.md:165`, `repo/docs/ui/08-implementation-tracking.md:49`, `repo/tools/pctf/trees/README.md:58`).
- `V080`·`R2-C22`·`R2-C27`·`PCTF2-N01-D`: 전투 결과 버튼 제한, 교환 중 중복 줄, 레벨 제한과 1979 상태가 문서화됐다(`repo/docs/FEATURES.md:48`, `repo/docs/FEATURES.md:218`, `repo/docs/TROUBLESHOOTING.md:205`).
- `PCTF2-N02-D`: PCTF 슬롯 끝 16389와 `UI_STATUS_OV` 14341을 문서에 맞췄다(`repo/HANDOFF.md:222`, `repo/docs/pctf-unsupported-features-plan.md:29`).
- `V035`: OSO·PCTF의 양피지 알림 색 상수가 일치하고 원본 장비 창 예외가 유지된다(`repo/tools/wbmerge/oso_ui.py:17`, `repo/tools/pctf/pctf_const.py:239`, `repo/tools/wbmerge/test_oso.py:614`).
- `V057`: 병종 공방 복귀 대상이 `menu_camp_mods`이며 화면 문구는 ‘뒤로’다(`repo/tools/wbmerge/camp_menu.py:30-36`, `repo/tools/wbmerge/camp_menu.py:121`, `repo/tools/pctf/pctf_const.py:385`, `repo/tools/wbmerge/test_camp_menu.py:192`).

## 4. 확인하지 못한 것

- 생성된 모듈 txt, 원본 모듈, 게임 캡처와 실제 WSE2 실행물이 없으므로 최종 컴파일 결과의 레코드 수·번호, 게임 화면의 실제 글자 폭·겹침, 엔진에서의 레벨·부대 스택·복귀 동작은 확인하지 못했다.
- `tests/summary.txt:1`의 `tree exit=1`은 합침 전 상대 경로 문제이고 `tests/summary.txt:67`에 후속 수정이 기록돼 있다. 보고서에는 최종 `test_tree_cfg.py` 통과가 있으나 V035·V057까지 합친 뒤 전체 시험 묶음을 다시 돌린 결과는 이 폴더에 없다.
- `diff/V035.diff`는 빈 파일이어서 V035의 커밋 단위 변경 범위는 검토할 수 없었다. 최종 코드는 `repo/`와 보고서로 확인했다.

## 5. 검토 범위

- 지시·결정: `fix/FIX_COMMON.md`, `fix/unit/OSO2.md`, `fix/unit/PCTF2.md`.
- 보고서: `fix/FIX_REPORT_OSO2.md`, `fix/FIX_REPORT_PCTF2.md`, `fix/FIX_REPORT_V035.md`, `fix/FIX_REPORT_V057.md`.
- diff: `diff/OSO2.diff`, `diff/V057.diff` 전체와 `diff/PCTF2.diff`의 커밋·코드·시험·문서 변경 부분. PCTF 기사단 명세 JSON의 대량 반복 줄은 전부 한 줄씩 대조하지 않았다. `diff/V035.diff`는 0바이트였다.
- 시험 자료: `tests/summary.txt`.
- 최종 코드: `repo/tools/wbmerge/`의 OSO·OMCS·야영 메뉴 생성기와 관련 시험, `repo/tools/pctf/`의 상수·스크립트·화면·UI·패치·트리 도구·생성기와 관련 시험.
- 최종 문서: `repo/README.md`, `repo/HANDOFF.md`, `repo/docs/FEATURES.md`, `repo/docs/TROUBLESHOOTING.md`, 관련 `repo/docs/oso/`, PCTF 계획·UI 문서, `repo/tools/pctf/trees/README.md`.
