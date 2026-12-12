# G2 화면·UX 검수 보고서 — 묶음 A (전장 지휘 RTC · 병사 AI SAI)

- **검수 대상**: `shots/` 내 PNG 40장 전부(1920 × 1009) 및 대조 자료([RULES2.md](work/RULES2.md), [SCREENS.md](work/SCREENS.md), [UX_FLOWS.md](work/UX_FLOWS.md), [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md), [CAPTURE_MAP.md](work/CAPTURE_MAP.md), [FEATURES.md](context/FEATURES.md))
- **범위**: 전장 지휘(`RTC-S01`~`RTC-S25`, `RTC-G*`), 병사 AI(`SAI-S01`~`SAI-S03`), 비정형 장면(`X_*`)

---

## 1. 결함 지적 목록 (총 25건: 상 3 · 중 15 · 하 7)

### [상] 3건

#### A-01 [상] 배치 `전투 시작` 버튼 바깥 영역 클릭으로 전투가 확인 없이 즉시 시작됨
- **화면 ID / 캡처**: `RTC-S03` ([RTC-S03_T1_deploy_guide_start_button.png](shots/RTC-S03_T1_deploy_guide_start_button.png)), [RTC-G06_G12_G38_T1_deploy_night_10m.png](shots/RTC-G06_G12_G38_T1_deploy_night_10m.png), [RTC-G40_T1_click_beside_button_started_battle.png](shots/RTC-G40_T1_click_beside_button_started_battle.png) / 동작 근거: [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md#L27) B2, [UX_FLOWS.md](work/UX_FLOWS.md#L22)
- **위치**: 화면 위쪽 가운데 `전투 시작 (Enter)` 버튼(캡처상 `x 830~1090, y 110~162`) 바깥쪽 오른쪽 빈 전장 영역(B2 기록: 보이는 버튼 폭 바깥 오른쪽 52px 지점)
- **본 그대로**: `RTC-S03`·`RTC-G06`에 갈색 게임 버튼 `전투 시작 (Enter)`이 놓여 있으며, B2 관찰에서 버튼 오른쪽 52px 바깥을 누르자 확인 절차 없이 바로 `전장 지휘: 전투 시작!`이 실행되었다. `RTC-G40`에서는 그 직후 배치 안내 줄과 시작 버튼이 사라지고 전투가 이미 시작된 화면이 보인다(`UX_FLOWS.md` 4-1에도 `버튼 둘레 클릭`이 시작 조건으로 기록됨). 배치 중 버튼 근처 지면을 클릭하려다 잘못 눌려 전투가 조기 시작된다.
- **어긋난 규칙 / UX**: **R1, U2**
- **고치는 방향**: `전투 시작` 판정에서 버튼 바깥 둘레 좌표 체크를 없애고, 보이는 버튼 경계 안쪽 클릭(또는 버튼 자체 이벤트)에만 반응하게 고친다.

#### A-02 [상] 새벽 밝은 하늘 및 밝은 나뭇잎 위에서 상단 힌트 줄·초록 배치 안내의 가독성이 크게 떨어짐
- **화면 ID / 캡처**: `RTC-S03`, `RTC-S12`, `RTC-S06`, `RTC-S25` ([RTC-S03_T1_deploy_guide_start_button.png](shots/RTC-S03_T1_deploy_guide_start_button.png), [RTC-S12_T1_selected_all.png](shots/RTC-S12_T1_selected_all.png), [RTC-S06_T1_marks_on_labels.png](shots/RTC-S06_T1_marks_on_labels.png))
- **위치**: `RTC-S03`·`RTC-S12` 화면 맨 위 왼쪽~가운데 첫째 줄 `가운데 클릭 대형 고르기  가운데 끌기 이동` (`x 145~545, y 25~45`) 및 둘째 줄 `배치 중: 대형을 고르고...` 앞부분 `배치` (`x 275~360, y 60~80`); `RTC-S06` 오른쪽 아래 `3 Cavalry 51` (`x 1295~1445, y 620~645`)
- **본 그대로**: `RTC-S03`의 밝은 주황·노란 새벽 하늘 위에서 첫째 줄 흰 글자의 외곽선이 얇아 배경에 뭉개져 읽기 어렵고, 바로 아래 연두색 `배치 중:` 줄에는 검은 외곽선이 보이지 않아 하늘에 겹친 `배치` 두 글자가 거의 보이지 않는다. `RTC-S06`에서도 외곽선 없는 연두색 `3 Cavalry 51`이 밝은 황갈색 단풍잎 위에 놓여 대비가 약하다.
- **어긋난 규칙 / UX**: **R16**
- **고치는 방향**: 초록 배치 안내 줄과 대형 이름표에도 검은 외곽선(또는 반투명 어두운 바탕 띠)을 넣고, 상단 힌트 줄의 작은 글자 대비를 높인다.

#### A-03 [상] 자유 카메라가 꺼진 상태에서도 원본 명령 키(F1·F2)가 덮어씌워지고 알림이 누를 때마다 반복됨
- **화면 ID / 캡처**: `RTC-S01` 관련 기능 — **캡처 없음** (직접 관찰 근거: [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md#L28) B3, 대조: [UX_FLOWS.md](work/UX_FLOWS.md#L35))
- **위치**: 전투 화면 왼쪽 아래 알림 구역(동작 관찰 B3)
- **본 그대로**: 캡처는 없으나 B3 관찰 사실에 따르면, 전투 중 **자유 카메라가 꺼진 상태**에서 원본 명령 키 `F1`을 두 번, `F2`를 한 번 눌렀을 때 `전장 지휘: 원본 명령 키 대신 고른 대형을 그 자리에 세웠습니다.` 알림이 누를 때마다 매번 다시 나와 기록 줄이 밀렸다. 자유 카메라가 켜진 동안 한 번만 알린다는 `UX_FLOWS.md` 4-2·`FEATURES.md` 15절 정의와 어긋나며 일반 전투의 F1·F2 조작을 방해한다.
- **어긋난 규칙 / UX**: **U3, U4**
- **고치는 방향**: 원본 이동 명령 키 덮어쓰기 조건을 자유 카메라 켜짐(`rtc_cam = 1`)으로 제한하고, 안내 문구의 1회 출력 플래그가 제대로 작동하게 고친다.

---

### [중] 15건

#### A-04 [중] 전투 결과 처치 목록의 줄바꿈·괄호 서식이 전면 깨지고 상단 줄이 잘림
- **화면 ID / 캡처**: 시나리오 `RTC-G19` ([RTC-G19_T1_result_kill_list_garbled.png](shots/RTC-G19_T1_result_kill_list_garbled.png))
- **위치**: 양피지 위쪽~가운데 처치 목록 영역 (`x 45~1240, y 85~490`)
- **본 그대로**:
  - `조셀린 경` 바로 위(`y ≈ 85`)에 윗줄 글자의 아랫부분만 잘린 채 노출되어 있다.
  - 셋째 줄에서 `레살다이런: 5 (5 사망, 0 부상)` 뒤에 줄바꿈이 없어 `불사조 대검 견습병2(본대): 2 사망, 0 부상(`이 한 줄에 붙어 왼쪽 양피지 끝(`x ≈ 45`)까지 길게 늘어난다.
  - 그 아래 모든 병종 줄(`불사조 화염 궁수5(본대)`~`펜도르 기병1(본대)`)에서 병종 이름과 숫자가 공백 없이 붙어 있고, 여는 괄호 `(`가 줄 끝에, 닫는 괄호 `)`가 다음 줄 맨 앞에 분리되어 출력되며 마지막 줄에 `)`만 단독으로 남는다.
  - *구분*: 화면 자체는 바탕 모듈(pandol 이식)의 `처치 수 통계` 화면이며, RTC가 대역 처치 집계를 위해 이 영역을 패치한다. 서식 파손이 pandol 원문 탓인지 RTC 패치 영향인지는 캡처만으로 단정할 수 없다(추정: 문자열 서식의 줄바꿈·괄호 자리 오류).
- **어긋난 규칙 / UX**: **R4, R19**
- **고치는 방향**: 동료 목록과 일반 병종 목록 사이에 줄바꿈을 넣고, 일반 병종 줄 서식을 `병종명: n (본대: a 사망, b 부상)`처럼 한 줄 안에서 괄호가 닫히도록 고친다.

#### A-05 [중] 전장 화면 표식에서 대형 이름표와 `[k]` 명령 위치 표식이 서로 겹침
- **화면 ID / 캡처**: `RTC-S01`, `RTC-S04`, `RTC-S08`, `RTC-S10`, `RTC-S13`, `RTC-S25` ([RTC-S01_T1_freecam_night_minimap.png](shots/RTC-S01_T1_freecam_night_minimap.png), [RTC-S04_T1_after_start_no_guide.png](shots/RTC-S04_T1_after_start_no_guide.png), [RTC-S08_T1_volley_tag_manual.png](shots/RTC-S08_T1_volley_tag_manual.png), [RTC-S10_T1_selected_names.png](shots/RTC-S10_T1_selected_names.png), [RTC-S13_T1_alive_tag_on.png](shots/RTC-S13_T1_alive_tag_on.png), [RTC-S25_T1_night.png](shots/RTC-S25_T1_night.png))
- **위치**: `RTC-S01` 등 위쪽 가운데 (`x 865~1025, y 92~122`), `RTC-S04` 왼쪽 가운데 (`x 485~640, y 620~655`) 및 오른쪽 가운데 (`x 1335~1490, y 645~675`)
- **본 그대로**: `RTC-S01`(및 동일 장면 사본 4장)에서 `[3]`이 `3 Cavalry 50`의 `Cavalry` 위쪽과 직접 겹쳐 있고, `RTC-S04`에서는 `[1]`이 초록 `1 Infantry 16`의 `y` 위를 덮으며 `[3]`이 `3 Cavalry 51`의 `Ca`와 겹쳐 글자가 뭉개진다.
- **어긋난 규칙 / UX**: **R4**
- **고치는 방향**: 대형 중심과 명령 위치의 화면 거리가 가까우면 `[k]` 표식을 숨기거나, 이름표와 `[k]` 사이에 최소 1줄 이상 세로 간격을 강제한다.

#### A-06 [중] 배치 시작 시 밀집한 대형들의 이름표끼리 세로로 겹침
- **화면 ID / 캡처**: 화면 ID 없음 ([X_T1_deploy_labels_overlap.png](shots/X_T1_deploy_labels_overlap.png))
- **위치**: 화면 가운데 병력 무리 위 (`x 975~1155, y 482~535`)
- **본 그대로**: 배치 시작 직후 병사들이 한곳에 모여 있을 때 `2 Archers 11`, `3 Cavalry 51`, 초록 `1 Infantry 16` 세 줄이 간격 없이 바짝 붙어 겹친다(`3 Cavalry 51`의 `y` 아랫부분이 `1 Infantry 16` 위쪽 글자와 맞닿아 겹침).
- **어긋난 규칙 / UX**: **R4**
- **고치는 방향**: 투영된 이름표 좌표끼리 겹치면 화면 y좌표를 한 줄 높이만큼 순차로 밀어내어 분리 표시한다.

#### A-07 [중] 병사를 조준한 채 자유 카메라를 켜면 원본 병사 이름 상자가 화면에 그대로 남음
- **화면 ID / 캡처**: 시나리오 `RTC-G01` ([RTC-G01_T1_freecam_leftover_troop_label.png](shots/RTC-G01_T1_freecam_leftover_troop_label.png)) / 동작 근거: [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md#L29) B4
- **위치**: 화면 가운데 아래 (`x 840~1080, y 655~710`)
- **본 그대로**: 자유 카메라가 켜진 전장 화면 중앙에 회색 테두리 상자 `불사조 기사`(원본 엔진의 조준 병사 이름 상자)가 `[2]` 표식 바로 밑에 그대로 고정되어 남아 있다. B4 관찰에 따르면 병사에게 조준이 간 순간 `F10`을 누르면 발생한다. (상자 자체는 엔진 HUD이나 자유 카메라 진입 시 지워지지 않은 결함.)
- **어긋난 규칙 / UX**: **R4, U3**
- **고치는 방향**: 자유 카메라를 켜는 순간 플레이어 시선/조준 대상을 해제해 원본 병사 이름 상자가 잔존하지 않게 처리한다.

#### A-08 [중] 전투 직전 메뉴 하단 선택지가 엔진 명성·전투 우위 알림 구역(R5)과 겹침
- **화면 ID / 캡처**: `RTC-S19` ([X_T1_engine_line_over_prebattle_menu.png](shots/X_T1_engine_line_over_prebattle_menu.png), [RTC-S19_T3_prebattle_five_lines.png](shots/RTC-S19_T3_prebattle_five_lines.png), [X_T3_prebattle_five_lines.png](shots/X_T3_prebattle_five_lines.png), [RTC-S19_T1_prebattle_nine_lines.png](shots/RTC-S19_T1_prebattle_nine_lines.png))
- **위치**: 왼쪽 아래 알림 구역 (`x 38~460, y 840~890`)과 7~8번째 선택지(`준비한 위치에 세운 뒤 배치하고 시작한다. (계획 II/III)`) 부근
- **본 그대로**: `X_T1_engine_line_over_prebattle_menu.png`에서 주황색 엔진 알림 `이 전투에서 얻게 될 명성은 41입니다.`가 7~8번째 선택지 사이에 파고들어 `준비한 위치에` 글자와 맞닿아 겹치고, `전투 우위 = 2.`가 8번째 선택지 바로 왼쪽 같은 높이에 붙는다. `RTC-S19_T3`에서도 `명성은 69입니다.`·`전투 우위 = -460.`이 4~5번째 선택지 왼쪽에 바짝 겹친다. (메뉴 틀과 주황 알림 출력은 엔진·원본 동작이나, RTC가 기존 4줄 메뉴를 최대 9줄로 늘려 선택지 묶음이 R5 구역까지 길게 내려온 영향이다.)
- **어긋난 규칙 / UX**: **R5, R4**
- **고치는 방향**: 전투 직전 메뉴의 선택지를 묶어 줄 수를 줄여(예: 계획별 `배치하고 시작`을 하위 선택으로 분리) 하단 선택지가 왼쪽 아래 알림 구역을 덜 침범하게 한다.

#### A-09 [중] 배치 단계에서도 사격 중지·발사·돌격 같은 전투 명령 키가 그대로 들어감
- **화면 ID / 캡처**: `RTC-S03` / `RTC-G40` ([RTC-G40_T1_click_beside_button_started_battle.png](shots/RTC-G40_T1_click_beside_button_started_battle.png)) / 동작 근거: [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md#L26) B1
- **위치**: 전투 화면 왼쪽 아래 알림 구역 및 중앙 대형 이름표 `2 Archers 9 (수동 사격)` (`x 755~1025, y 482~505`)
- **본 그대로**: B1 관찰에 따르면 전투 시작 전 병사가 붙잡혀 있는 배치 단계에서도 `N`(사격 중지)·`M`(발사)·`V`(돌격) 키를 누르면 그대로 실행되어 `…사격 중지!`, `전장 지휘: 고른 대형 돌격` 알림이 뜬다. `RTC-G40`에서도 전투 시작 직후 이미 `2 Archers 9 (수동 사격)`이 켜진 상태가 보인다. 움직이거나 쏠 수 없는 배치 단계에 `돌격`·`발사`가 접수되어 상태를 헷갈리게 한다.
- **어긋난 규칙 / UX**: **U3, U4**
- **고치는 방향**: 배치 중(`rtc_dep = 2`)에는 `V`(돌격)·`M`(발사) 등 전투 전용 명령 키를 막고 `배치 중에는 사용할 수 없습니다.` 알림을 띄운다.

#### A-10 [중] 일제 사격 사용 시 원본 명령 알림(`사격 개시!`·`사격 중지!`)이 주기마다 반복 출력됨
- **화면 ID / 캡처**: `RTC-S14` ([RTC-S14_T1_resume_after_command_map.png](shots/RTC-S14_T1_resume_after_command_map.png)) / 동작 근거: [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md#L30) B5
- **위치**: 왼쪽 아래 알림 구역 (`x 38~640, y 600~890`)
- **본 그대로**: `RTC-S14` 왼쪽 아래에 노란색 원본 명령 알림 `Archers, 사격 개시!`가 3차례나 찍히며 바로 아래마다 RTC 알림(`고른 대형 일제 사격!`, `자동 일제 사격`, `일제 사격 끔`)이 중복된다. B5 관찰에서도 자동 일제 사격을 켜 두면 사격 주기마다 원본 `사격 중지!`·`사격 개시!` 알림이 계속 반복된다고 확인되었다. (같은 묶음의 SAI는 내부 팀 명령 시 `set_show_messages 0`으로 원본 알림을 숨긴다.)
- **어긋난 규칙 / UX**: **U3, U5**
- **고치는 방향**: 일제 사격 트리거가 내부적으로 내리는 사격 중지·개시 명령 앞뒤에 `set_show_messages 0/1`을 감싸 원본 명령 알림 반복을 억제한다.

#### A-11 [중] `전장 지휘` 설정의 `전투 중 조작` 안내에 19번째 키(`Enter: 배치 끝내고 전투 시작`)가 빠져 있음
- **화면 ID / 캡처**: `RTC-S15`, `RTC-S23` ([RTC-S15_T1_default.png](shots/RTC-S15_T1_default.png), [RTC-S15_T1_backspace_hint.png](shots/RTC-S15_T1_backspace_hint.png), [RTC-S23_T1_controls_default_keys.png](shots/RTC-S23_T1_controls_default_keys.png))
- **위치**: `RTC-S15` 둘째 카드 `전투 중 조작` 본문 10줄 (`x 180~1630, y 380~705`)
- **본 그대로**: `RTC-S23` 조작 설정에는 19번째 항목으로 `전장 지휘: 배치 끝내고 전투 시작 (Enter)`가 존재하지만, `RTC-S15`의 `전투 중 조작` 10줄 목록에는 배치 시작 키(`Enter`) 항목이 전혀 적혀 있지 않다.
- **어긋난 규칙 / UX**: **U4, U6**
- **고치는 방향**: `RTC-S15` 조작 안내 카드에 현재 배정된 전투 시작 키(`Enter: 배치 끝내고 전투 시작`) 안내 줄을 추가한다.

#### A-12 [중] 조작 설정 맨 아래에 이름 없는 20번째 줄이 빨간 `키가 지정되지 않음`으로 노출됨
- **화면 ID / 캡처**: `RTC-S23` ([RTC-S23_T1_controls_default_keys.png](shots/RTC-S23_T1_controls_default_keys.png), [RTC-S23_T1_controls_backspace_assigned.png](shots/RTC-S23_T1_controls_backspace_assigned.png), [X_T1_controls_unnamed_20th_row.png](shots/X_T1_controls_unnamed_20th_row.png))
- **위치**: 엔진 조작 설정 목록 맨 아래 20번째 줄 (`x 50~1400, y 898~932`)
- **본 그대로**: `전장 지휘: 배치 끝내고 전투 시작` 바로 아래에 왼쪽 이름 칸이 완전히 비어 있는 줄이 하나 더 있고, 첫째 키 버튼 안에 빨간 글자로 `키가 지정되지 않음`, 둘째 키 버튼에 `/`가 표시된다. (화면 자체는 엔진의 조작 설정 화면. 추정: WSE2 모드 커스텀 키 슬롯 20개 중 RTC가 19개만 쓰고 20번이 빈 이름으로 남은 것.) 사용자는 무엇의 키가 빠졌는지 알 수 없어 오류로 오해하기 쉽다.
- **어긋난 규칙 / UX**: **U3, U6**
- **고치는 방향**: 사용하지 않는 20번째 커스텀 키 슬롯을 목록에서 숨기거나(엔진 제약으로 숨길 수 없다면) `전장 지휘: (미사용)` 같은 명확한 빈 슬롯 이름을 붙인다.

#### A-13 [중] 조작 설정에서 모드 키를 원본 사용 키로 재지정하면 경고 없이 전투에서 무반응이 됨
- **화면 ID / 캡처**: `RTC-S23`, `RTC-S15` ([RTC-S23_T1_controls_backspace_assigned.png](shots/RTC-S23_T1_controls_backspace_assigned.png), [RTC-S15_T1_default.png](shots/RTC-S15_T1_default.png)) / 동작 근거: [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md#L33) B8
- **위치**: `RTC-S23` 키 배정 열 및 `RTC-S15` 둘째 카드 제목 옆 안내 (`x 480~1400, y 310~340`)
- **본 그대로**: B8 관찰에 따르면 조작 설정에서 모드 키를 원본이 이미 쓰는 키로 바꾸면 전투에서 모드 동작이 전혀 듣지 않는다. `RTC-S15`의 변경 안내(`키는 설정 > 조작 설정의 "전장 지휘" 항목에서 바꿉니다`)에도 원본 키와 겹치면 작동하지 않는다는 경고가 없어 사용자가 원인을 알기 어렵다. (충돌 검사 자체는 엔진 조작 설정 기능.)
- **어긋난 규칙 / UX**: **U4, U2**
- **고치는 방향**: `RTC-S15` 안내 문구에 원본 키와 겹치지 않게 지정하라는 주의 사항을 적고, 가능하면 중복 키에서도 동작하도록 입력 읽기 방식을 보완한다.

#### A-14 [중] 고른 대형이 없을 때 대형 버튼·돌격·정지 동작에 비활성 구분이나 실패 사유가 없음
- **화면 ID / 캡처**: `RTC-S09` ([RTC-S09_T1_selected_none.png](shots/RTC-S09_T1_selected_none.png)) / 동작 근거: [UX_FLOWS.md](work/UX_FLOWS.md#L32)
- **위치**: 화면 오른쪽 대형 버튼 7개 (`x 1720~1885, y 320~668`) 및 하단 `고른 대형: 없음` (`x 875~1045, y 952~972`)
- **본 그대로**: `고른 대형: 없음` 상태에서도 오른쪽 `1열`~`5열`·`밀집`·`산개` 버튼이 평소와 똑같이 선명하게 보이고, `UX_FLOWS.md` 4-2에 따르면 이 상태에서 대형 버튼이나 돌격(`V`)·정지(`B`)를 눌러도 일제 사격(`전장 지휘: 고른 대형이 없습니다.`)과 달리 아무 실패 문구도 나오지 않는다.
- **어긋난 규칙 / UX**: **U2, U3, U5**
- **고치는 방향**: 고른 대형이 없을 때 대형 버튼·돌격·정지를 누르면 일제 사격과 동일하게 `전장 지휘: 고른 대형이 없습니다.` 알림을 출력한다.

#### A-15 [중] `병사 AI` 설정의 `기본값` 버튼이 붉은 글자가 아니며 확인 없이 즉시 초기화됨
- **화면 ID / 캡처**: `SAI-S01`, `SAI-S02` ([SAI-S01_T1_default.png](shots/SAI-S01_T1_default.png), [SAI-S02_T1_all_off_max.png](shots/SAI-S02_T1_all_off_max.png), [X_T1_sai_esc_drops_typed_value.png](shots/X_T1_sai_esc_drops_typed_value.png)) / 동작 근거: [UX_FLOWS.md](work/UX_FLOWS.md#L157)
- **위치**: 하단 바 왼쪽-가운데 `기본값` 버튼 (`x 440~710, y 915~972`)
- **본 그대로**: `기본값` 버튼 글자가 `완료`와 같은 검은색으로 그려져 위험 버튼 구분이 없고, `UX_FLOWS.md` 4-2에 따르면 누르면 확인 창 없이 즉시 설정 11개가 모두 초기화된다.
- **어긋난 규칙 / UX**: **R10, U2**
- **고치는 방향**: `기본값` 버튼 글자를 붉은색으로 바꾸고, 초기화 전 게임 원본 모양 확인 창(R8)을 거치게 한다.

#### A-16 [중] `전장 지휘`·`병사 AI` 설정 화면 하단 바 자리와 `기본값` 버튼 유무가 R21 및 서로 간에 어긋남
- **화면 ID / 캡처**: `RTC-S15`, `SAI-S01`, `SAI-S02` ([RTC-S15_T1_default.png](shots/RTC-S15_T1_default.png), [SAI-S01_T1_default.png](shots/SAI-S01_T1_default.png), [SAI-S02_T1_all_off_max.png](shots/SAI-S02_T1_all_off_max.png))
- **위치**: 두 설정 화면 맨 아래 하단 바 (`y 905~980`) 및 카드 영역
- **본 그대로**:
  - `RTC-S15`에는 `기본값` 버튼이 아예 없고 `완료` 버튼만 하단 바 정가운데(`x 825~1095`)에 놓여 있다.
  - `SAI-S01`·`SAI-S02`는 `기본값`(`x 440~710`)과 `완료`(`x 825~1095`)가 하단 바 왼쪽~가운데에 몰려 오른쪽 절반(`x 1095~1850`)이 비어 있으며 `완료`가 맨 오른쪽에 있지 않다.
  - 모드 설정 화면에서 나란히 여는 두 화면 사이에 카드 제목 아래 구분선 유무(`RTC` 있음 / `SAI` 없음), 안내 문구 자리(`RTC` 카드 안 / `SAI` 카드 밖)도 다르다.
- **어긋난 규칙 / UX**: **R21, U5**
- **고치는 방향**: 두 설정 화면 모두 하단 바 왼쪽에 붉은 `기본값`, 맨 오른쪽에 `완료`를 배치하고 카드 구분선·안내 줄 위치를 공통 틀로 맞춘다.

#### A-17 [중] `병사 AI` 설정에서 숫자 칸에 값을 입력한 직후 `Esc`로 닫으면 마지막 입력값이 저장되지 않고 유실됨
- **화면 ID / 캡처**: `SAI-S01` / `SAI-S02` ([X_T1_sai_esc_drops_typed_value.png](shots/X_T1_sai_esc_drops_typed_value.png), 대조: [SAI-S02_T1_all_off_max.png](shots/SAI-S02_T1_all_off_max.png)) / 동작 근거: [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md#L12) F4
- **위치**: 둘째 카드 `수치` 오른쪽 숫자 상자 3개 (`x 1460~1585, y 448~568`)
- **본 그대로**: F4 관찰에 따르면 숫자 칸에 값을 치고 다른 곳을 클릭하지 않은 채 `Esc`로 닫으면 그 칸의 값이 저장되지 않고 버려진다(`X_T1_sai_esc_drops_typed_value.png`에서 다시 열었을 때 앞의 두 칸은 `2`, `4`로 남았으나 마지막으로 고친 셋째 칸이 이전 값 `200`으로 돌아가 있음). `완료` 버튼으로 닫으면 저장되어 같은 닫기 수단끼리 결과가 다르다.
- **어긋난 규칙 / UX**: **U1, U2**
- **고치는 방향**: `Esc` 닫기 이벤트에서도 포커스 중인 숫자 상자의 현재 값을 읽어 저장하도록 맞추고(추정: `RTC-S15` 배치 거리 칸도 같은 점검 필요), 취소 동작이라면 그 차이를 명확히 알린다.

#### A-18 [중] `전장 지휘`·`병사 AI` 숫자 설정의 허용 범위와 `병사 AI` 거리 연동 보정이 화면에 표시되지 않음
- **화면 ID / 캡처**: `RTC-S15`, `SAI-S01`, `SAI-S02` ([RTC-S15_T1_default.png](shots/RTC-S15_T1_default.png), [RTC-S15_T1_distance_1000_warning.png](shots/RTC-S15_T1_distance_1000_warning.png), [SAI-S01_T1_default.png](shots/SAI-S01_T1_default.png), [SAI-S02_T1_all_off_max.png](shots/SAI-S02_T1_all_off_max.png)) / 동작 근거: [UX_FLOWS.md](work/UX_FLOWS.md#L158)
- **위치**: `RTC-S15` 첫째 카드 `배치 거리 (시작 자리에서, m)` (`x 178~1160, y 192~228`), `SAI-S01` 둘째 카드 `수치` 3줄 (`x 132~1585, y 448~568`)
- **본 그대로**:
  - `RTC-S15`의 `배치 거리 (시작 자리에서, m)`에는 기본값(`50`)도 허용 범위(`10~1000`)도 적혀 있지 않다(`RTC-S15_T1_default.png`에서도 기존 저장값 `100`만 보여 원래 기본값을 알 수 없다).
  - `SAI-S01`·`SAI-S02`의 수치 3줄은 기본값(`기본 4`, `기본 8`, `기본 100`)만 적고 허용 범위(`2~10`, `4~20`, `0~200`)를 적지 않았다. 또한 `UX_FLOWS.md` 4-2에 따르면 `물러나기 시작하는 거리`를 `근접 전환 거리 + 2 m`보다 작게 넣어도 화면에는 입력한 값이 그대로 남고, 전투 시작 때만 알림 없이 강제로 올려 쓰여 화면 표시값과 실제 동작이 어긋난다.
- **어긋난 규칙 / UX**: **U2, U3, U5**
- **고치는 방향**: 두 화면의 수치 이름 옆에 `기본 a, b~c` 형식으로 기본값과 범위를 함께 적고, `병사 AI`에서 물러나기 거리가 근접 전환 거리 + 2 m 미만이면 화면에서 즉시 보정하거나 안내를 띄운다.

---

### [하] 7건

#### A-19 [하] `전장 지휘` 설정 둘째 카드 제목 왼쪽 아이콘 상단이 잘려 보임
- **화면 ID / 캡처**: `RTC-S15` ([RTC-S15_T1_default.png](shots/RTC-S15_T1_default.png), [RTC-S15_T1_backspace_hint.png](shots/RTC-S15_T1_backspace_hint.png), [RTC-S15_T1_distance_1000_warning.png](shots/RTC-S15_T1_distance_1000_warning.png))
- **위치**: 둘째 카드 `전투 중 조작` 제목 왼쪽 작은 아이콘 (`x 140~180, y 312~345`)
- **본 그대로**: 화면 왼쪽 위 대표 아이콘(`x 105~155, y 45~90`)은 사각형 테두리 윗변이 온전하지만, 둘째 카드 제목 왼쪽의 같은 아이콘은 윗변 테두리가 수평으로 잘려 위쪽이 트여 보인다.
- **어긋난 규칙 / UX**: **R4**
- **고치는 방향**: 둘째 카드 제목 아이콘의 위치·크기를 조정해 상단 테두리가 잘리지 않게 한다.

#### A-20 [하] 조작 설정의 긴 `전장 지휘:` 항목 3줄만 글자 크기가 눈에 띄게 작아짐
- **화면 ID / 캡처**: `RTC-S23` ([RTC-S23_T1_controls_default_keys.png](shots/RTC-S23_T1_controls_default_keys.png), [RTC-S23_T1_controls_backspace_assigned.png](shots/RTC-S23_T1_controls_backspace_assigned.png), [X_T1_controls_unnamed_20th_row.png](shots/X_T1_controls_unnamed_20th_row.png))
- **위치**: 조작 설정 왼쪽 이름 열 아래쪽 3줄 (`x 75~430, y 710~875`) — `전장 지휘: 수동 일제 사격 켜고 끄기`, `전장 지휘: 자동 일제 사격 켜고 끄기`, `전장 지휘: 배치 끝내고 전투 시작`
- **본 그대로**: 바로 위 `전장 지휘: 일제 사격 발사`·`처음 이동 속도` 등 다른 줄에 비해 글자 수가 긴 위 3줄만 엔진의 고정 폭 축소 처리에 걸려 글자 크기가 약 25~30% 작게 그려진다. (칸 폭 축소는 엔진 조작 설정 화면의 동작.)
- **어긋난 규칙 / UX**: **R4**
- **고치는 방향**: 세 항목 이름을 `전장 지휘: 수동 일제 사격`, `전장 지휘: 자동 일제 사격`, `전장 지휘: 전투 시작`처럼 짧게 줄여 글자 크기를 통일한다.

#### A-21 [하] 작은 지도가 켜진 배치 화면에서 안내 줄과 `전투 시작 (Enter)` 버튼의 가로 중심이 어긋남
- **화면 ID / 캡처**: `RTC-S03`, `RTC-S06`, `RTC-S12` ([RTC-S03_T1_deploy_guide_start_button.png](shots/RTC-S03_T1_deploy_guide_start_button.png), [RTC-S06_T1_marks_on_labels.png](shots/RTC-S06_T1_marks_on_labels.png), [RTC-G06_G12_G38_T1_deploy_night_10m.png](shots/RTC-G06_G12_G38_T1_deploy_night_10m.png), [X_T1_deploy_labels_overlap.png](shots/X_T1_deploy_labels_overlap.png); 대조: [RTC-S02_T1_no_minimap_day.png](shots/RTC-S02_T1_no_minimap_day.png))
- **위치**: 화면 상단 힌트 줄·초록 배치 안내 줄(`중심 x ≈ 787`)과 바로 아래 `전투 시작 (Enter)` 버튼(`중심 x = 960, y 110~162`)
- **본 그대로**: 작은 지도가 꺼진 `RTC-S02`에서는 상단 힌트 줄·초록 안내 줄·`전투 시작 (Enter)` 버튼이 모두 화면 정가운데(`x = 960`)로 정렬되지만, 작은 지도가 켜진 `RTC-S03`·`RTC-S06`·`RTC-G06`에서는 위 두 줄만 왼쪽(`x ≈ 787`)으로 이동하고 버튼만 `x = 960`에 남아 안내 줄 기준 오른쪽으로 약 170px 어긋나 보인다.
- **어긋난 규칙 / UX**: **정렬·여백(화면 관점)**
- **고치는 방향**: 작은 지도가 켜진 상태에서는 `전투 시작` 버튼도 위 안내 줄과 같은 중심(`x 410`)으로 맞춘다.

#### A-22 [하] 자동 일제 사격 기본 키 `,`(쉼표) 표기가 문장 부호와 섞여 알아보기 어려움
- **화면 ID / 캡처**: `RTC-S01`, `RTC-S15`, `RTC-S23` ([RTC-S01_T1_freecam_night_minimap.png](shots/RTC-S01_T1_freecam_night_minimap.png), [RTC-S15_T1_default.png](shots/RTC-S15_T1_default.png), [RTC-S23_T1_controls_default_keys.png](shots/RTC-S23_T1_controls_default_keys.png))
- **위치**: `RTC-S01` 위쪽 오른쪽 끝 `, 자동` (`x 1365~1430, y 25~45`), `RTC-S15` 9번째 줄 `,: 자동 일제 사격` (`x 1350~1550, y 650~675`), `RTC-S23` 18번째 줄 키 버튼 `,` (`x 695, y 815`)
- **본 그대로**: 쉼표 키가 `,` 한 글자로만 출력되어 `RTC-S15`에서는 콜론과 붙은 `,: 자동 일제 사격`이 오탈자처럼 보이고, `RTC-S01`의 `, 자동`과 `RTC-S23` 넓은 버튼 가운데의 `,`도 눈에 잘 띄지 않는다. (`Up Arrow Down Arrow`, `Left Arrow Right Arrow`처럼 쌍 키 사이에 `/` 구분자가 없는 점도 읽기 어렵게 한다.)
- **어긋난 규칙 / UX**: **U4, U6**
- **고치는 방향**: 힌트와 설정 안내에서 `,` 키를 `쉼표(,)` 등으로 알아보기 쉽게 표시하고, 쌍 키 사이에 `/` 구분자를 넣는다.

#### A-23 [하] 전투 직전 메뉴에 조우 메뉴로 돌아가는 선택지가 없고 `계획 I~III` 두 묶음의 문구 구분이 헷갈림
- **화면 ID / 캡처**: `RTC-S19` ([RTC-S19_T1_prebattle_nine_lines.png](shots/RTC-S19_T1_prebattle_nine_lines.png), [RTC-S19_T3_prebattle_five_lines.png](shots/RTC-S19_T3_prebattle_five_lines.png), [RTC-S20_T1_back_to_prebattle.png](shots/RTC-S20_T1_back_to_prebattle.png)) / 동작 근거: [UX_FLOWS.md](work/UX_FLOWS.md#L20)
- **위치**: 양피지 하단 선택지 목록 (`x 230~1060, y 495~945`)
- **본 그대로**: 5번째 줄 `병력을 배치한 뒤 전투를 시작한다. (전장 지휘)`에만 `(전장 지휘)` 표기가 있고 6~8번째 줄 `준비한 위치에 세운 뒤 배치하고 시작한다. (계획 I~III)`에는 없어 위쪽 2~4번째 줄 `준비한 위치에 선다. (계획 I~III)`와의 차이를 처음 보는 사용자가 한눈에 파악하기 어렵다. 또한 조우 메뉴에서 공격을 눌러 들어온 뒤 조우 메뉴로 되돌아가는 선택지가 없다.
- **어긋난 규칙 / UX**: **U1, U6**
- **고치는 방향**: 6~8번째 줄에도 `(전장 지휘)` 또는 `수동 배치` 같은 구분 표기를 일관되게 넣고, 필요 시 직전 메뉴 복귀 선택지 추가를 검토한다.

#### A-24 [하] `병사 AI` 설정의 카드 제목이 본문보다 작고, 아이콘~첫 줄 간격과 이름~숫자 칸 간격이 불균형함
- **화면 ID / 캡처**: `SAI-S01`, `SAI-S02` ([SAI-S01_T1_default.png](shots/SAI-S01_T1_default.png), [SAI-S02_T1_all_off_max.png](shots/SAI-S02_T1_all_off_max.png))
- **위치**: 첫째 카드 제목 `기능 (체크하면 켭니다)` (`x 200~490, y 138~156`), 둘째 카드 톱니 아이콘(`y 402~434`)·제목 `수치` (`y 408~426`)와 첫 줄(`y 448`), 수치 이름(`x 132~735`)과 숫자 상자(`x 1460~1585`) 사이
- **본 그대로**: 두 카드 제목 글자가 바로 아래 항목 이름보다 작아 제목 위계가 뒤집혀 보이고, 둘째 카드 톱니 아이콘 아랫변(`y ≈ 434`)과 첫 줄 `근접 무기로 바꾸는 거리`(`y ≈ 448`) 사이의 시각 여백이 약 14px로 좁다(겹치지는 않음). 또 수치 이름 끝(`x ≈ 735`)과 숫자 상자(`x ≈ 1460`) 사이가 약 725px나 비어 있고 위쪽 오른쪽 체크 열(`x ≈ 945`)과도 세로 축이 맞지 않는다.
- **어긋난 규칙 / UX**: **R14(시각 간격 좁음), 정렬·여백(화면 관점)**
- **고치는 방향**: 카드 제목 글자를 본문보다 키우고 아이콘~첫 줄 사이 여백을 늘리며, 숫자 상자를 위쪽 오른쪽 체크 열(`x ≈ 945~1040`) 근처로 당겨 맞춘다.

#### A-25 [하] 자유 카메라 오른쪽 대형 버튼(`1열`~`5열`, `밀집`, `산개`)에 현재 적용 상태 표시가 없음
- **화면 ID / 캡처**: `RTC-S01`, `RTC-S04`, `RTC-S06` ([RTC-S01_T1_freecam_night_minimap.png](shots/RTC-S01_T1_freecam_night_minimap.png), [RTC-S04_T1_after_start_no_guide.png](shots/RTC-S04_T1_after_start_no_guide.png), [RTC-S06_T1_marks_on_labels.png](shots/RTC-S06_T1_marks_on_labels.png))
- **위치**: 화면 오른쪽 버튼 줄 `1열`~`5열`, `밀집`, `산개` (`x 1720~1885, y 320~668`)
- **본 그대로**: 7개 버튼 모두 항상 검은 글자·같은 모양으로 보여, 고른 대형에 현재 몇 열 횡대·밀집/산개가 적용되어 있는지(`FEATURES.md` 15절: 대형마다 줄 수·간격 기억) 화면에서 읽을 수 없다.
- **어긋난 규칙 / UX**: **R7, U3**
- **고치는 방향**: 단일 대형을 고른 상태에서는 기억된 줄 수(`1열`~`5열`)와 간격(`밀집`/`산개`) 버튼에 붉은 글자 등 선택 표시를 반영한다.

---

## 2. 지적 없음 화면 및 캡처 없음(미확인) 화면

### 지적 없음 (해당 상태 기준 자체 모드 결함 없음)
- **`RTC-S02` / `RTC-S07`** ([RTC-S02_T1_no_minimap_day.png](shots/RTC-S02_T1_no_minimap_day.png), [RTC-S07_T1_marks_off.png](shots/RTC-S07_T1_marks_off.png)): 작은 지도 숨김, 4째 줄 가운데 정렬(`x 500`), 화면 표식 꺼짐 상태가 정상 표시됨(공통 `, 자동` 표기 A-22 제외).
- **`RTC-S13` (쓰러진 뒤 켬 갈래)** ([RTC-S13_T1_alive_tag_off.png](shots/RTC-S13_T1_alive_tag_off.png)): `(몸은 숨기고 대역이 싸웁니다)` 꼬리표가 정상 제거됨(`alive_tag_on`은 A-05와 동일 장면).
- **`RTC-S17` / `SAI-S03`** ([RTC-S17_T1_mod_options_buttons.png](shots/RTC-S17_T1_mod_options_buttons.png), [SAI-S03_T1_mod_options_buttons.png](shots/SAI-S03_T1_mod_options_buttons.png)): `전장 지휘`(140)·`병사 AI`(290) 버튼이 R15 자리·간격과 버튼 크기 기준을 충족하며 겹침 없음.
- **`RTC-S20`** ([RTC-S20_T1_battle_plan_menu.png](shots/RTC-S20_T1_battle_plan_menu.png), [RTC-S20_T1_back_to_prebattle.png](shots/RTC-S20_T1_back_to_prebattle.png)): 전투 계획 메뉴에서 `완료.` 후 전투 직전 메뉴로 정상 복귀함.
- **`RTC-S21`** ([RTC-S21_T1_encounter_attack_menu.png](shots/RTC-S21_T1_encounter_attack_menu.png)): 조우 메뉴 공격 진입 자체에 결함 없음.
- **`RTC-S22`** ([RTC-S22_T2_killcount_hud_after_off.png](shots/RTC-S22_T2_killcount_hud_after_off.png)): 대역 쓰러짐으로 자유 카메라가 꺼진 뒤 왼쪽 위 `1 처치` HUD가 정상 복구됨.

### 캡처 없음 (추측 지적 제외)
- **`RTC-S05`**: 끌기 화살표(점 6개와 머리) — **캡처 없음**
- **`RTC-S08` 일부**: `(자동 사격)` 꼬리표 — **캡처 없음** (`(수동 사격)`만 확인)
- **`RTC-S10` 일부 / `RTC-S11`**: 대형 2~3개 이름 나열 및 4~8개 번호 나열 — **캡처 없음**
- **`RTC-S15` 일부**: 기본값(배치 거리 50) 상태(`default` 캡처의 거리는 100), 배치 거리 1000 + 긴 키 이름이 한 화면에 함께 있는 최대 폭 상태, 긴 키 이름이 전투 HUD 힌트에 반영된 화면 — **캡처 없음**
- **`RTC-S16`**: `RTC_DECOY=0` 대역 끔 빌드 — **캡처 없음**
- **`RTC-S18`**: 계획 0개(선택지 2개) 전투 직전 메뉴 — **캡처 없음** (`T3` 새 게임도 계획 I이 나와 5줄)
- **`RTC-S20` 일부**: 야영 메뉴 경로(`rtc_pbk=0`) 복귀 — **캡처 없음**
- **`RTC-S21` 일부**: 전장 지휘 꺼짐 갈래(바로 전투) 및 `menu_join_battle` 동맹 참전 메뉴 — **캡처 없음**
- **`RTC-S22` 일부**: 수동 `F10`으로 끈 뒤 복구 및 처치 수 외 전투 HUD 3종 — **캡처 없음**
- **`RTC-S23` 일부**: 스크롤 상단 3줄(`F10`·`W`·`S`) — **캡처 없음**
- **`RTC-S24`**: 배치 중 `F10`으로 자유 카메라를 끈 전투 화면 — **캡처 없음**
- **`RTC-S25` 일부**: 낮 바탕의 고른 대형 표식(`RTC-S25_T1_day.png`는 화면 표식이 꺼져 있어 이름표 없음), 눈 바탕, 성 안 전투(공성) 바탕 — **캡처 없음**

---

## 3. 엔진 · 원본(바탕) 모듈 화면/문구 구분

아래 항목은 자체 모드(RTC·SAI)가 아니라 게임 엔진 또는 바탕 모듈(PoP·Immersive Pendor·pandol)에서 비롯된 요소로 구분했다.

- **전투 킬 피드·우측 하단 HUD** ([RTC-G01_T1_freecam_leftover_troop_label.png](shots/RTC-G01_T1_freecam_leftover_troop_label.png), [X_T1_kill_messages_cover_left.png](shots/X_T1_kill_messages_cover_left.png), [RTC-S22_T2_killcount_hud_after_off.png](shots/RTC-S22_T2_killcount_hud_after_off.png)): 왼쪽 절반을 채우는 사상자 알림, `은(는)` 조사 병기, 우측 하단 체력바·무기 아이콘은 엔진 및 바탕 한글화 출력이다. (단 RTC 하단 힌트 첫째 줄 `y ≈ 892`는 엔진 킬 피드 하단 `y ≈ 888`과 약 4px 차이로 겹치지는 않으나 매우 가깝다.)
- **영어 대형 이름 (`Infantry`, `Archers`, `Cavalry`)** ([RTC-S01_T1_freecam_night_minimap.png](shots/RTC-S01_T1_freecam_night_minimap.png), [RTC-S06_T1_marks_on_labels.png](shots/RTC-S06_T1_marks_on_labels.png) 등): 바탕 모듈/세이브의 부대 분류 이름을 그대로 읽어 표시한다.
- **오른쪽 위 작은 지도 (`pf_g_mini_map`)** ([RTC-S01_T1_freecam_night_minimap.png](shots/RTC-S01_T1_freecam_night_minimap.png), [RTC-S03_T1_deploy_guide_start_button.png](shots/RTC-S03_T1_deploy_guide_start_button.png)): 바탕 PoP/pandol 미니맵이며, `RTC-S01`에서 배경 3D 병사 아이콘과 겹쳐 점 구분이 흐려지는 현상은 바탕 미니맵의 반투명 설계 특성이다.
- **원본 메뉴·설정 문구 및 스타일**:
  - `RTC-S17`/`SAI-S03`: `메인 설정의 ’사상자 보고’를 끈 상태에서...`(둥근 따옴표), 초록 `완료` 버튼, 배경 삽화, 타 단위 버튼(`pandol 기능`·`Pendor Tweaks`)의 글꼴·폭 차이는 PoP 원본 및 다른 단위 요소다.
  - `RTC-S19_T3`·`RTC-S20`: 양피지 위 연두색 마우스 호버 색과 `’완료’` 둥근 따옴표는 엔진 메뉴 및 Immersive Pendor 번역이다.
  - `RTC-S21`: `알라리크 폰 브루하하와(과) 마주쳤습니다.` 조사 병기는 바탕 PoP/pandol 조우 문구다.

---

## 4. 참고 (취향 · 글꼴 · 경미한 개선 의견)

- **`병사 AI` 제목의 `AI` 글꼴 번짐** ([SAI-S01_T1_default.png](shots/SAI-S01_T1_default.png)): 상단 가운데 제목 `병사 AI`에서 영문 `AI`가 겹쳐 찍힌 듯 두껍게 보인다(엔진 한글 글꼴의 영문 굵게/확대 렌더링 특성 탓으로 보임).
- **`RTC-S15` 하단 빨간 경고 줄** ([RTC-S15_T1_default.png](shots/RTC-S15_T1_default.png)): `R21`은 붉은 글자를 선택 항목·위험 버튼으로 제한하지만, 대역 기절 경고(`켜면 몸(말 포함)을 숨기고...`)는 설계상 의도된 강조 경고로 읽힌다.
- **배치 완료 알림의 대형 이름 생략** ([RTC-S06_T1_marks_on_labels.png](shots/RTC-S06_T1_marks_on_labels.png)): `전장 지휘: 고른 대형을 그 자리에 배치했습니다.`가 반복되는데 어느 대형을 놓았는지 이름을 넣으면 식별이 쉬워진다.
- **대역 쓰러짐 기절 알림 중복** ([RTC-S22_T2_killcount_hud_after_off.png](shots/RTC-S22_T2_killcount_hud_after_off.png)): 대역이 쓰러질 때 `Velkaressia은(는) 뱀 여사제에 의해 기절했습니다!`와 `Velkaressia은(는) 기절했습니다!`가 연달아 두 번 출력된다(대역 기절 후 본체 기절 처리에 따른 부수 효과).
- **증원 병력의 고정 대형 미합류 및 화면 열기 지연** ([G2_FLOW_OBS.md](work/G2_FLOW_OBS.md#L31) B6·3절): 증원군이 배치 고정 줄에 합류하지 않고 출현 지점 근처에 남는 점은 HUD에 별도 표시가 없어 혼동될 수 있으며, 모드 화면 열기(4~9초)·갱신(약 3초) 지연도 체감 흐름에 영향을 준다.
- **전투 직전 메뉴의 계획 I 노출** ([RTC-S19_T3_prebattle_five_lines.png](shots/RTC-S19_T3_prebattle_five_lines.png)): 새 게임(T3)에서 계획을 한 번도 편집하지 않았는데도 `계획 I` 선택지 2줄이 함께 노출된다(Immersive Pendor의 전술 기반 슬롯 판정 영향으로 추정).

---

## 5. 검수 요약표

| 항목 | 내용 |
| --- | --- |
| **본 캡처 수** | **40장** (`shots/` 내 PNG 40장 전부 직접 열람, 동일 장면 사본 포함) |
| **지적 수 (총 25건)** | **상 3건** (`A-01`~`A-03`) / **중 15건** (`A-04`~`A-18`) / **하 7건** (`A-19`~`A-25`) |
| **규칙·UX별 지적 수** *(복수 태그 포함)* | **R1**: 1 (`A-01`) · **R4**: 7 (`A-04`, `A-05`, `A-06`, `A-07`, `A-08`, `A-19`, `A-20`) · **R5**: 1 (`A-08`) · **R7**: 1 (`A-25`) · **R10**: 1 (`A-15`) · **R14**: 1 (`A-24`) · **R16**: 1 (`A-02`) · **R19**: 1 (`A-04`) · **R21**: 1 (`A-16`) · **정렬·여백**: 2 (`A-21`, `A-24`)<br>**U1**: 2 (`A-17`, `A-23`) · **U2**: 6 (`A-01`, `A-13`, `A-14`, `A-15`, `A-17`, `A-18`) · **U3**: 8 (`A-03`, `A-07`, `A-09`, `A-10`, `A-12`, `A-14`, `A-18`, `A-25`) · **U4**: 5 (`A-03`, `A-09`, `A-11`, `A-13`, `A-22`) · **U5**: 4 (`A-10`, `A-14`, `A-16`, `A-18`) · **U6**: 4 (`A-11`, `A-12`, `A-22`, `A-23`)<br>*(R2·R3·R6·R8·R9·R11·R12·R13·R15·R17·R18·R20·R22·R23: 자체 모드 지적 0건)* |
| **가장 중요한 지적 5건** | 1. **A-01 [상]**: 배치 `전투 시작` 버튼 바깥 클릭으로 전투가 확인 없이 즉시 시작됨 (`RTC-G40`, `RTC-S03`, B2)<br>2. **A-02 [상]**: 새벽 밝은 하늘 위 상단 힌트 줄·초록 배치 안내(`배치`) 가독성 불량 (`RTC-S03`, `RTC-S12`)<br>3. **A-03 [상]**: 자유 카메라 꺼짐 상태에서도 원본 `F1`·`F2` 키가 덮어씌워지고 알림이 매번 반복됨 (`G2_FLOW_OBS` B3)<br>4. **A-04 [중]**: 전투 결과 처치 목록의 줄바꿈·괄호 서식 전면 깨짐 및 상단 잘림 (`RTC-G19`)<br>5. **A-17 [중]**: `병사 AI` 설정 숫자 칸 입력 직후 `Esc`로 닫으면 마지막 입력값이 경고 없이 유실됨 (`X_T1_sai_esc_drops_typed_value`, F4) |
