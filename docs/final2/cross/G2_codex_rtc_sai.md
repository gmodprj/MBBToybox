# G2 관문 A — 전장 지휘·병사 AI 수정 전 UI/UX 검수

## 결론

수정 전 상태로는 G2 통과를 권고하지 않는다. 40장 모두 확인했으며, 지적 17건 중 상 등급이 4건이다.

판정 근거는 다음과 같이 구분했다.

- `캡처 직접`: 정지 화면에서 보이는 결함
- `동작 직접`: `G2_FLOW_OBS.md`에 실제 조작 결과로 기록된 결함
- `흐름 자료`: `UX_FLOWS.md`에 명시된 진입·복귀·저장 동작
- 추정으로 추가한 지적은 없다.

## 지적

### A-01 — 상 — 전투 결과 사상자 목록을 읽을 수 없음

- 화면·파일: 화면 ID 없음(전투 결과 화면), `RTC-G19_T1_result_kill_list_garbled.jpg`
- 위치: 위쪽 왼편 목록, 대략 x 50~1290 / y 85~490
- 관찰: 영웅과 병종 기록이 줄바꿈 없이 붙고, 다음 줄이 `)`로 시작하거나 끝에 고립된 `)`가 남는다. 예를 들어 `레살다이런: 5 (5 사망, 0 부상)불사조…`처럼 서로 다른 항목이 한 줄로 합쳐져 사상자를 구분할 수 없다.
- 기준: R4
- 근거 구분: 캡처 직접. 원인이나 담당 코드는 추정하지 않았다. 틀 자체는 엔진/PoP 결과 화면이다.
- 고치는 방향: 항목마다 줄을 확정하고, 괄호를 항목 내부에서 닫은 뒤 화면 폭에 맞춰 줄바꿈한다.

### A-02 — 상 — 전투 직전 메뉴에 전투를 취소하거나 이전 화면으로 돌아갈 길이 없음

- 화면·파일: RTC-S19, `RTC-S19_T1_prebattle_nine_lines.jpg`, `RTC-S19_T3_prebattle_five_lines.jpg`, `RTC-S20_T1_back_to_prebattle.jpg`
- 위치: 화면 아래쪽 선택지 묶음
- 관찰: 화면에 있는 선택지는 모두 즉시 돌격·준비 위치·배치·전투 계획으로 이어진다. `취소`, `뒤로`, `조우 화면으로 돌아간다`가 없다. 전투 계획 화면의 `완료`도 같은 전투 직전 메뉴로만 돌아온다.
- 흐름: `RTC-S21_T1_encounter_attack_menu.jpg`의 `적을 향해 돌격한다.`를 고르면 이름과 달리 이 중간 메뉴가 열린다. `UX_FLOWS.md`에도 뒤로 선택지를 추가하지 않았다고 명시돼 있다.
- 기준: U1, U2, U6
- 근거 구분: 캡처 직접 + 흐름 자료
- 고치는 방향: 조우 화면으로 복귀하는 명시적 `취소` 선택지를 넣고, 공격 선택지 이름도 중간 계획 화면이 열린다는 사실을 드러낸다.

### A-03 — 상 — 보이는 시작 버튼 바깥을 눌러도 전투가 시작됨

- 화면·파일: RTC-S03 / 시나리오 RTC-G40, `RTC-G40_T1_click_beside_button_started_battle.jpg`
- 위치: 배치 화면 위쪽 가운데 `전투 시작` 버튼의 오른쪽 바깥
- 관찰: `G2_FLOW_OBS.md` B2에서 보이는 버튼 우측 끝보다 52px 바깥을 눌렀는데 `전장 지휘: 전투 시작!`이 발생했다. 캡처는 그 직후 안내와 버튼이 사라진 상태다.
- 기준: U2, U4
- 근거 구분: 동작 직접
- 고치는 방향: 클릭 판정을 보이는 버튼 경계와 일치시키고, 그 밖의 클릭은 배치 지면 입력으로 처리한다.

### A-04 — 상 — 배치 단계에서도 전투 명령이 실행됨

- 화면·파일: RTC-S03, `RTC-S03_T1_deploy_guide_start_button.jpg`, `RTC-G06_G12_G38_T1_deploy_night_10m.jpg`
- 위치: 위쪽·아래쪽 조작 힌트와 배치 중 입력 처리
- 관찰: 배치 화면에도 N·M·V 등 전투 명령이 그대로 안내된다. `G2_FLOW_OBS.md` B1에서 N·M·V를 누르자 배치 중인데도 사격 중지·발사·돌격 명령과 알림이 실제로 들어갔다.
- 기준: U3, U4
- 근거 구분: 캡처 직접 + 동작 직접
- 고치는 방향: 배치가 끝날 때까지 전투 명령 입력을 막고, 힌트도 배치에 필요한 입력만 표시한다.

### A-05 — 중 — 엔진 기록 줄이 전투 직전 메뉴 선택지 위에 겹침

- 화면·파일: RTC-S19, `RTC-S19_T3_prebattle_five_lines.jpg`, `X_T1_engine_line_over_prebattle_menu.jpg`, `X_T3_prebattle_five_lines.jpg`
- 위치: 왼쪽 아래, 대략 x 40~420 / y 850~900
- 관찰: 주황색 엔진 기록 줄이 아래쪽 전투 선택지의 앞부분 위에 그려진다. 선택지가 많은 9줄 상태뿐 아니라 5줄 상태에서도 실제 겹침이 보인다.
- 기준: R4, R5, U3
- 근거 구분: 캡처 직접
- 소유: 엔진 알림과 RTC/Immersive Pendor 메뉴의 상호작용
- 고치는 방향: 메뉴가 열릴 때 기록 줄을 비우거나 숨기고, 하단 선택지를 R5 예약 구역 밖으로 옮긴다.

### A-06 — 중 — 가까운 대형의 이름표가 서로 겹침

- 화면·파일: RTC-S06, `X_T1_deploy_labels_overlap.jpg`
- 위치: 병력 덩어리 위, 대략 x 980~1160 / y 480~540
- 관찰: `2 Archers 11`, `3 Cavalry 51`, `1 Infantry 16`이 좁은 세로 범위에 겹쳐 표시된다. 흰색과 초록색 글자가 서로 덮여 대형과 인원을 빠르게 구분하기 어렵다.
- 기준: R4
- 근거 구분: 캡처 직접
- 고치는 방향: 화면 좌표 기준 충돌 회피, 세로 오프셋 또는 근접 대형 이름표 묶음을 적용한다.

### A-07 — 중 — 자유 카메라 전환 뒤 원본 병사 이름 상자가 남음

- 화면·파일: RTC-S01 / 시나리오 RTC-G01, `RTC-G01_T1_freecam_leftover_troop_label.jpg`
- 위치: 화면 중앙 아래, 대략 x 840~1075 / y 660~725
- 관찰: 자유 카메라 화면인데 원본 조준 대상 상자 `불사조 기사`가 남아 있다. 현재 카메라가 해당 병사를 조준하고 있다는 의미로 오인될 수 있다.
- 기준: U3
- 근거 구분: 캡처 직접 + `G2_FLOW_OBS.md` B4
- 소유: 원본 대상 상자와 자유 카메라 전환의 상호작용
- 고치는 방향: 자유 카메라를 켤 때 기존 조준 대상 HUD를 명시적으로 지운다.

### A-08 — 중 — 조작 설정에 이름 없는 20번째 줄이 생김

- 화면·파일: RTC-S23, `RTC-S23_T1_controls_default_keys.jpg`, `RTC-S23_T1_controls_backspace_assigned.jpg`, `X_T1_controls_unnamed_20th_row.jpg`
- 위치: 조작 목록 맨 아래, `배치 끝내고 전투 시작` 다음 줄
- 관찰: 왼쪽 동작 이름은 비어 있는데 오른쪽에는 빨간 `키가 지정되지 않음`이 표시된다. 사용자는 누락된 동작인지 단순 빈 줄인지 판단할 수 없다.
- 기준: R4, U4
- 근거 구분: 캡처 직접
- 소유: 엔진 조작 설정 화면에 삽입한 RTC 제어 목록
- 고치는 방향: 등록한 동작 수와 이름 목록을 맞추고, 불필요한 여분 항목을 제거한다.

### A-09 — 중 — 원본 키와 충돌하는 키를 지정할 수 있지만 RTC 동작은 실행되지 않음

- 화면·파일: RTC-S23, `RTC-S23_T1_controls_backspace_assigned.jpg`
- 위치: `전장 지휘: 처음 이동 속도` 줄
- 관찰: 원본 명령 지도 키인 `Back Space`를 RTC 동작에 정상적으로 배정된 것처럼 초록색으로 보여 준다. `G2_FLOW_OBS.md` B8에서는 원본이 이미 쓰는 키를 배정하면 모드 동작이 듣지 않았다.
- 기준: U3, U4
- 근거 구분: 캡처 직접 + 동작 직접
- 고치는 방향: 충돌 키 배정을 거부하거나 경고하고, 허용한다면 입력 우선순위를 실제 동작과 일치시킨다.

### A-10 — 중 — 병사 AI 숫자 입력 중 Esc로 나가면 마지막 값만 사라짐

- 화면·파일: SAI-S01/S02, `X_T1_sai_esc_drops_typed_value.jpg`
- 위치: 오른쪽 수치 입력칸과 화면 닫기 흐름
- 관찰: 숫자를 친 뒤 다른 곳을 누르지 않고 Esc로 닫으면 그 칸만 저장되지 않는다. 같은 입력을 `완료`로 닫으면 저장된다. Esc와 완료가 모두 같은 모드 옵션 화면으로 돌아가지만 저장 결과는 다르다.
- 기준: U1, U5
- 근거 구분: `G2_FLOW_OBS.md` F4의 동작 직접 + 재진입 캡처
- 고치는 방향: Esc에서도 활성 입력칸 값을 먼저 확정하거나, Esc가 취소라면 전체 변경을 취소하고 그 의미를 화면에 표시한다.

### A-11 — 중 — `기본값`이 일반 버튼처럼 보이며 확인 없이 즉시 11개 값을 초기화함

- 화면·파일: SAI-S01/S02, `SAI-S01_T1_default.jpg`, `SAI-S02_T1_all_off_max.jpg`, `X_T1_sai_esc_drops_typed_value.jpg`
- 위치: 아래쪽 왼편 `기본값`
- 관찰: 위험 동작인데 글자가 검정색이다. `UX_FLOWS.md`상 누르면 확인 없이 체크 8개와 수치 3개를 즉시 초기화하고 화면을 다시 연다.
- 기준: R10, U2
- 근거 구분: 버튼 색은 캡처 직접, 동작은 흐름 자료
- 고치는 방향: 버튼 글자를 빨간색으로 표시하고 확인 단계 또는 완료 전까지의 임시 변경으로 처리한다.

### A-12 — 중 — RTC 내부 명령이 알림을 반복 생성해 기록 영역을 밀어냄

- 화면·파일: RTC-S14, `RTC-S14_T1_resume_after_command_map.jpg`
- 위치: 왼쪽 아래 엔진 알림 영역
- 관찰: 캡처에 `Archers, 사격 개시!`와 RTC 일제 사격 관련 문구가 반복된다. `G2_FLOW_OBS.md` B3에서는 F1 경고가 누를 때마다 다시 나오고, B5에서는 자동 일제 사격의 원본 사격 중지·개시 알림이 주기마다 반복됐다.
- 기준: R5, U3
- 근거 구분: 캡처 직접 + 동작 직접
- 고치는 방향: 내부 반복 명령의 원본 알림을 숨기고, 충돌 안내는 상태가 바뀔 때 한 번만 표시한다.

### A-13 — 중 — RTC 대형 이름이 영어로 남아 있음

- 화면·파일: `RTC-S04_T1_after_start_no_guide.jpg`, `RTC-S06_T1_marks_on_labels.jpg`, `RTC-S08_T1_volley_tag_manual.jpg`, `RTC-S10_T1_selected_names.jpg`, `RTC-S14_T1_resume_after_command_map.jpg`, `RTC-S25_T1_day.jpg`, `RTC-S25_T1_night.jpg`, `X_T1_deploy_labels_overlap.jpg`
- 위치: 병사 위 이름표와 아래쪽 `고른 대형` 줄
- 관찰: 한국어 UI 안에서 `Infantry`, `Archers`, `Cavalry`가 반복된다. 키 이름처럼 원문 유지가 필요한 항목이 아니라 대형 종류다.
- 기준: 문구 품질, U5
- 근거 구분: 캡처 직접
- 소유: 엔진 대형 이름을 RTC 사용자 정의 이름표에 그대로 노출한 상호작용
- 고치는 방향: RTC 표시 단계에서 `보병`, `궁병`, `기병`으로 매핑한다.

### A-14 — 중 — 조사 병기 문구가 여러 전투 화면에 노출됨

- 화면·파일: `RTC-S21_T1_encounter_attack_menu.jpg`, `RTC-G01_T1_freecam_leftover_troop_label.jpg`, `RTC-S09_T1_selected_none.jpg`, `RTC-S14_T1_resume_after_command_map.jpg`, `RTC-S22_T2_killcount_hud_after_off.jpg`, `X_T1_kill_messages_cover_left.jpg`
- 위치: 조우 화면 머리말과 전투 처치·사상자 알림
- 관찰: `브루하하와(과)`, `탈영병은(는)`처럼 선택되지 않은 조사가 그대로 표시된다. 전투 알림에서는 같은 형태가 여러 줄 반복된다.
- 기준: 문구 품질
- 근거 구분: 캡처 직접
- 소유: 엔진/PoP 원본 또는 원본 현지화 문구. RTC 자체 문자열로 단정하지 않았다.
- 고치는 방향: 실제 받침에 맞춰 조사 하나만 고르거나 조사가 필요 없는 문장으로 바꾼다.

### A-15 — 하 — RTC·SAI 설정 화면의 하단 동작 배치와 기본값 제공 방식이 공통 틀과 다름

- 화면·파일: RTC-S15 및 SAI-S01/S02, `RTC-S15_T1_default.jpg`, `RTC-S15_T1_distance_1000_warning.jpg`, `SAI-S01_T1_default.jpg`, `SAI-S02_T1_all_off_max.jpg`
- 위치: 하단 바
- 관찰: `완료`가 맨 오른쪽이 아니라 화면 가운데에 있다. SAI에는 왼쪽 `기본값`이 있지만 RTC에는 기본값 복귀 동작이 없다.
- 기준: R21, U5
- 근거 구분: 캡처 직접
- 고치는 방향: 기본값 계열은 하단 왼쪽, 완료는 맨 오른쪽에 맞추고 RTC의 기본 복귀 방식도 명시한다.

### A-16 — 하 — 같은 속도 초기화 동작의 이름이 화면마다 다름

- 화면·파일: RTC-S15/S23, `RTC-S15_T1_backspace_hint.jpg`, `RTC-S15_T1_default.jpg`, `RTC-S23_T1_controls_backspace_assigned.jpg`
- 위치: 설정 안내문, 전투 HUD 위쪽 힌트, 엔진 조작 설정
- 관찰: 각각 `처음 속도`, `(Home 처음)`, `처음 이동 속도`로 표시된다.
- 기준: R11, U4
- 근거 구분: 캡처 직접
- 고치는 방향: 세 화면 모두 `처음 이동 속도`처럼 같은 이름을 쓴다.

### A-17 — 하 — 전투 계획 화면의 PoP 표기가 `Pop`로 잘못됨

- 화면·파일: RTC-S20, `RTC-S20_T1_battle_plan_menu.jpg`
- 위치: 보병·궁수·기병·동료 설명 네 줄
- 관찰: 네 줄 모두 `기본값 (Pop가 결정).`이라고 표시된다. 다른 자료와 모드 이름은 `PoP`다.
- 기준: R11
- 근거 구분: 캡처 직접
- 소유: 원본 Immersive Pendor 전투 계획 문구로 보이며, RTC 변경은 주로 복귀 경로다.
- 고치는 방향: 네 줄의 표기를 모두 `PoP`로 통일한다.

## 캡처 전수 대조

| # | 캡처 파일 | 상태 대조와 판정 |
|---:|---|---|
| 1 | `RTC-G01_T1_freecam_leftover_troop_label.jpg` | 자유 카메라 상태 확인. A-07, A-14 |
| 2 | `RTC-G06_G12_G38_T1_deploy_night_10m.jpg` | 10m 배치 안내·시작 버튼 정합. A-04 |
| 3 | `RTC-G19_T1_result_kill_list_garbled.jpg` | 결과 화면. A-01 |
| 4 | `RTC-G40_T1_click_beside_button_started_battle.jpg` | 버튼 바깥 클릭 뒤 전투 상태. A-03 |
| 5 | `RTC-S01_T1_freecam_night_minimap.jpg` | 야간·작은 지도·버튼·힌트 정합. A-13 |
| 6 | `RTC-S02_T1_no_minimap_day.jpg` | 작은 지도 없음·힌트 이동 정합. A-13 |
| 7 | `RTC-S03_T1_deploy_guide_start_button.jpg` | 배치 안내·시작 버튼 정합. A-04 |
| 8 | `RTC-S04_T1_after_start_no_guide.jpg` | 시작 뒤 안내와 버튼 숨김 정합. A-13 |
| 9 | `RTC-S06_T1_marks_on_labels.jpg` | 표식·선택 색 정합. A-13 |
| 10 | `RTC-S07_T1_marks_off.jpg` | 이름표·명령 위치 숨김 정합. A-13 |
| 11 | `RTC-S08_T1_volley_tag_manual.jpg` | 수동 사격 꼬리표 정합. A-13 |
| 12 | `RTC-S09_T1_selected_none.jpg` | `고른 대형: 없음` 정합. A-13, A-14 |
| 13 | `RTC-S10_T1_selected_names.jpg` | 한 대형 이름 표시 정합. A-13 |
| 14 | `RTC-S12_T1_selected_all.jpg` | `고른 대형: 전체` 정합. 지적 없음 |
| 15 | `RTC-S13_T1_alive_tag_off.jpg` | 쓰러진 뒤 살아 있음 꼬리표 없음 정합. A-13, A-14 |
| 16 | `RTC-S13_T1_alive_tag_on.jpg` | 대역 꼬리표 표시 정합. A-13 |
| 17 | `RTC-S14_T1_resume_after_command_map.jpg` | 명령 지도 뒤 재개 화면 정합. A-12, A-13, A-14 |
| 18 | `RTC-S15_T1_backspace_hint.jpg` | 바꾼 키 이름 표시 정합. A-15, A-16 |
| 19 | `RTC-S15_T1_default.jpg` | 기본 설정 상태 정합. A-15, A-16 |
| 20 | `RTC-S15_T1_distance_1000_warning.jpg` | 1000 네 자리 표시·경고 정합. A-15, A-16 |
| 21 | `RTC-S17_T1_mod_options_buttons.jpg` | 버튼 간격과 위치가 R15 기준에 맞음. 지적 없음 |
| 22 | `RTC-S19_T1_prebattle_nine_lines.jpg` | 계획 3개의 9줄 상태 정합. A-02 |
| 23 | `RTC-S19_T3_prebattle_five_lines.jpg` | 계획 1개의 5줄 상태 정합. A-02, A-05 |
| 24 | `RTC-S20_T1_back_to_prebattle.jpg` | 계획 완료 뒤 전투 직전 메뉴 복귀 확인. A-02 |
| 25 | `RTC-S20_T1_battle_plan_menu.jpg` | 전투 계획 화면 정합. A-17 |
| 26 | `RTC-S21_T1_encounter_attack_menu.jpg` | RTC 켬 상태의 조우 메뉴 확인. A-02, A-14 |
| 27 | `RTC-S22_T2_killcount_hud_after_off.jpg` | 대역 사망 뒤 처치 HUD 복구 정합. A-14 |
| 28 | `RTC-S23_T1_controls_backspace_assigned.jpg` | 바꾼 키 표시 확인. A-08, A-09 |
| 29 | `RTC-S23_T1_controls_default_keys.jpg` | 기본 키 19줄 확인. A-08 |
| 30 | `RTC-S25_T1_day.jpg` | 낮 배경의 흰 글자·검은 외곽선 가독성 양호. A-13 |
| 31 | `RTC-S25_T1_night.jpg` | 밤 배경에서도 힌트 가독성 양호. A-13 |
| 32 | `SAI-S01_T1_default.jpg` | 체크 8개·4/8/100 정합. A-11, A-15 |
| 33 | `SAI-S02_T1_all_off_max.jpg` | 모두 끔·10/20/200 정합. A-11, A-15 |
| 34 | `SAI-S03_T1_mod_options_buttons.jpg` | RTC-S17과 동일, 버튼 겹침 없음. 지적 없음 |
| 35 | `X_T1_controls_unnamed_20th_row.jpg` | A-08의 직접 근거 |
| 36 | `X_T1_deploy_labels_overlap.jpg` | A-06, A-13의 직접 근거 |
| 37 | `X_T1_engine_line_over_prebattle_menu.jpg` | A-05의 직접 근거 |
| 38 | `X_T1_kill_messages_cover_left.jpg` | A-14. 엔진 처치 알림 자체가 화면 왼쪽을 덮는 현상은 원본/PoP 소유로 별도 결함 수에 추가하지 않음 |
| 39 | `X_T1_sai_esc_drops_typed_value.jpg` | A-10의 재진입 결과 근거 |
| 40 | `X_T3_prebattle_five_lines.jpg` | A-02, A-05의 직접 근거 |

## 캡처 없음으로 판정하지 않은 상태

다음은 `CAPTURE_MAP.md`상 이번 묶음에 증거 캡처가 없으므로 지적을 만들지 않았다.

- RTC-S05 끌기 화살표
- RTC-S08 자동 사격 꼬리표
- RTC-S10의 2~3개 이름 나열
- RTC-S11의 4~8개 번호 나열
- RTC-S16 대역 끔 빌드
- RTC-S18 계획 0개 전투 직전 메뉴
- RTC-S24 배치 중 자유 카메라를 끈 화면
- RTC-S25 성 안 전투 배경
- 배치 거리 1000과 가장 긴 키 이름이 한 화면에 함께 나온 RTC-S15 최대 폭 상태

| 최종 집계 | 결과 |
|---|---|
| 본 캡처 수 | **40/40장** |
| 지적 수 | **17건 — 상 4 / 중 10 / 하 3** |
| 화면 규칙별 지적 수 | R1 0, R2 0, R3 0, **R4 4**, **R5 2**, R6 0, R7 0, R8 0, R9 0, **R10 1**, **R11 2**, R12 0, R13 0, R14 0, R15 0, R16 0, R17 0, R18 0, R19 0, R20 0, **R21 1**, R22 0, R23 0 |
| UX 관점별 지적 수 | **U1 2, U2 3, U3 5, U4 5, U5 3, U6 1** |
| 규칙 번호 밖 문구 결함 | 영어 잔재 1건, 조사 병기 1건 |
| 가장 중요한 5건 | **A-01** 결과 목록 파손 / **A-02** 전투 직전 메뉴 복귀 불가 / **A-03** 버튼 밖 클릭으로 전투 시작 / **A-04** 배치 중 전투 명령 실행 / **A-09** 충돌 키를 정상 배정처럼 표시하지만 동작하지 않음 |