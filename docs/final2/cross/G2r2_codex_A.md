# G2 2차 최종 검수 보고서 — 묶음 A

검토 범위는 지정된 JPEG 34장 전부와 `SCREENS.md`, `RULES2.md`, `UX_FLOWS.md`, `G2_FLOW_OBS_R2.md`, `FEATURES.md`다. 캡처와 직접 조작 기록에서 확인할 수 있는 사실만 결함으로 셌다.

## 결함

### 1. [상] 배치 중 자유 카메라를 끄면 배치 상태와 전투 시작 방법이 전부 사라진다

- 화면: RTC-S24
- 캡처: `RTC-S24_T1_deploy_cam_off.jpg`, `RTC-S24_T1_deploy_cam_off_6s.jpg`
- 위치: 화면 전체, 특히 위쪽 배치 안내와 가운데 `전투 시작` 버튼 자리
- 직접 관찰: F10을 끄면 배치 안내, `전투 시작 (Enter)` 버튼, 조작 힌트가 모두 없어져 평범한 전투 화면처럼 보인다. 6초 뒤에도 병사는 정지해 있다. 실제로는 Enter를 눌러야 시작되지만 화면에는 그 사실이 남지 않는다.
- 기준: U1, U3, U6
- 영향: 배치가 풀린 것으로 오해하거나 게임이 멈춘 것으로 판단할 수 있으며, 시작 키를 기억하지 못하면 진행 방법을 찾기 어렵다.
- 고치는 방향: F10을 꺼도 `배치 중 / Enter: 전투 시작 / F10: 배치 화면으로` 같은 최소 상태 표시를 유지한다.

### 2. [상] 가까운 대형들의 이름표가 같은 위치에 겹쳐 내용을 읽을 수 없다

- 화면: RTC-S06·RTC-S25
- 대표 캡처:
  - `RTC_T2_field_night_tags_overlap_center_label_stuck.jpg`
  - `SAI-G09_T2_gunders_belfry_on_all_released_on_wall.jpg`
  - `SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.jpg`
  - `SAI-G10_T2_maras_siege_day_two_ladders_lines.jpg`
  - `SAI-G10_T2_maras_siege_won_f10_health_bar_empty.jpg`
- 위치: 대략 x 680~1210, y 55~390
- 직접 관찰: `1 Infantry`, `2 Archers`, `3 Cavalry` 이름표가 같은 좌표에 여러 겹으로 그려진다. 숫자와 이름이 서로 덮여 어느 대형의 인원인지 읽을 수 없는 장면이 반복된다.
- 기준: R4
- 고치는 방향: 화면 좌표 기준 충돌 검사를 하고, 가까운 이름표를 세로로 쌓거나 대표 하나로 묶는다.

### 3. [상] 승리 후 전장을 떠나는 키가 빈칸으로 표시된다 — 원본/PoP 번역 문제

- 화면: 원본 전투 승리 HUD
- 캡처:
  - `RTC-G20_T2_siege_won_f10_on_victory_line.jpg`
  - `SAI-G10_T2_maras_siege_won_f10_health_bar_empty.jpg`
- 위치: 왼쪽 아래 x 38~650, y 780~890
- 직접 관찰: `을 누르면 전장에서 떠납니다...`처럼 조사 앞의 키 이름이 통째로 없다. 두 캡처에서 반복된다.
- 직접 조작 기록: 한국어 문자열의 `<TAB>`가 태그로 해석되어 화면에서 사라진 것으로 확인되어 있다.
- 기준: U1, U4
- 영향: 전투 종료에 필요한 핵심 조작을 화면에서 알 수 없다.
- 고치는 방향: 엔진에서 표시 가능한 키 이름 형식으로 바꾸고 실제 `Tab` 표기가 나오는지 확인한다.

### 4. [상] 원본 명령 패널의 대형 원형 표식이 명령과 통계 내용을 가린다 — 원본/PoP 화면

- 화면: 원본 Backspace 명령 패널
- 캡처:
  - `SAI-G10_T2_maras_siege_start_order_panel_hold.jpg`
  - `SAI-G11_T2_ai_all_off_siege_start_order_panel_hold.jpg`
  - `SAI-G11_T2_rtc_off_siege_start_order_panel_hold.jpg`
- 위치: 중앙 명령 버튼 구역과 오른쪽 아래 통계판, 대략 x 200~1880, y 240~750
- 직접 관찰: 가까운 병사의 원형 문장 표식이 화면의 1/4에 달하는 크기로 확대된다. 특히 `ai_all_off` 캡처에서는 중앙의 명령 버튼과 이름표가 거대한 표식 아래에 놓여 읽기 어렵다. 여러 표식은 오른쪽 통계판에도 겹친다.
- 기준: R4
- 고치는 방향: 명령 패널을 열었을 때 표식 크기에 상한을 두거나, 명령·통계 패널보다 뒤에 그리고 불투명도를 크게 낮춘다.

### 5. [중] F10 진입 직전 조준하던 원본 이름표가 화면 중앙에 고정된다

- 화면: RTC-S01·RTC-S06·RTC-S25
- 대표 캡처:
  - `RTC-G20_T2_maras_siege_day_f10_ladders.jpg`
  - `RTC-G20_T2_siege_high_center_label_stuck.jpg`
  - `RTC-G20_T2_siege_join_f10_on.jpg`
  - `RTC-G20_T2_siege_move_then_charge.jpg`
  - `RTC_T2_field_night_tags_overlap_center_label_stuck.jpg`
  - `SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.jpg`
  - `SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.jpg`
- 위치: 화면 중앙 x 795~1125, y 650~725
- 직접 관찰: `제국 백인대장`, `불사조 수호병`, `조셀린 경` 등의 원본 조준 이름표가 자유 카메라를 멀리 이동한 뒤에도 중앙에 남는다. F10을 끄고 해당 병사에게서 멀어져야 사라진다는 조작 기록도 있다.
- 기준: R4, U3
- 고치는 방향: 자유 카메라 진입 시 원본 조준 대상과 이름표를 명시적으로 지우고, 자유 카메라 동안 원본 조준 이름표 갱신을 막는다.

### 6. [중] 낮 공성에서 위쪽 조작 힌트가 밝은 하늘·지평선에 묻힌다

- 화면: RTC-S01·RTC-S25
- 대표 캡처:
  - `RTC-G20_T2_maras_siege_day_f10_ladders.jpg`
  - `RTC-G20_T2_siege_high_center_label_stuck.jpg`
  - `SAI-G09_T2_gunders_belfry_off_start.jpg`
  - `SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.jpg`
  - `SAI-G10_T2_maras_siege_day_two_ladders_lines.jpg`
  - `SAI-G10_T2_maras_siege_won_f10_health_bar_empty.jpg`
- 위치: 위쪽 x 145~1425, y 20~55
- 직접 관찰: 흰색 힌트의 검은 외곽선이 밝은 하늘에서 충분하지 않아 글자 일부가 거의 사라진다. 같은 글자는 밤·어두운 지면에서는 읽힌다.
- 기준: R16
- 고치는 방향: 외곽선을 더 두껍게 하거나 위 힌트 전용 반투명 어두운 바탕을 둔다.

### 7. [중] 변경 가능한 키가 고정 Ctrl 조합과 충돌한다

- 화면: RTC-S11·RTC-S23
- 캡처: `RTC-S11_T1_four_selected.jpg`, `RTC-S23_T1_long_keys.jpg`
- 위치: 조작 설정의 `처음 이동 속도` 줄, 전투 화면 아래 `Ctrl 더하기` 힌트
- 직접 관찰·조작 기록: `처음 이동 속도`를 `Left Ctrl`로 배정한 뒤 Ctrl+숫자로 대형을 더해 고를 때마다 `카메라 이동 속도 100%`도 함께 실행됐다. 화면에는 이 충돌 가능성을 알려 주는 표시가 없다.
- 기준: U4
- 고치는 방향: Ctrl을 해당 동작에 배정하지 못하게 하거나, 고정 Ctrl 조합과 충돌할 때 경고하고 다른 키를 요구한다.

### 8. [중] 한국어 전투 UI에 대형 이름이 영어로 남는다

- 화면: RTC-S06 및 원본 명령 패널
- 대표 캡처:
  - `RTC-G20_T2_siege_join_f10_on.jpg`
  - `RTC_T2_field_night_tags_overlap_center_label_stuck.jpg`
  - `SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.jpg`
  - `SAI-G10_T2_maras_siege_day_two_ladders_lines.jpg`
  - `SAI-G10_T2_maras_siege_start_order_panel_hold.jpg`
- 위치: 병사 위 대형 이름표 및 Backspace 패널 왼쪽 열
- 직접 관찰: `Infantry`, `Archers`, `Cavalry`가 한국어 힌트·버튼과 함께 표시된다. RTC가 만든 대형 이름표에도 그대로 노출된다.
- 기준: R11, U5
- 고치는 방향: 기본 대형명은 표시 단계에서 `보병·궁병·기병`으로 대응시키고 사용자 지정 이름만 원문을 유지한다.

### 9. [중] 공성탑 끔 비교 화면에 큰 빈 반투명 판이 남는다

- 화면: RTC 전투 HUD
- 캡처:
  - `SAI-G09_T2_gunders_belfry_off_start.jpg`
  - `SAI-G09_T2_gunders_belfry_off_pushers_3_left_3_right.jpg`
- 위치: 오른쪽 위 x 1480~1900, y 15~315
- 직접 관찰: 작은 지도보다 훨씬 큰 빈 검은 반투명 사각형이 전장을 가린다. 이후 공성탑 켬 캡처에서는 같은 판이 보이지 않는다.
- 추정 구분: 빈 판의 출처가 원본 명령 지도인지 RTC 지도 배경인지는 캡처만으로 확정할 수 없다.
- 기준: U3
- 고치는 방향: 자유 카메라를 그릴 때 사용하지 않는 지도·명령 패널 배경을 확실히 숨기고 작은 지도 크기로만 생성한다.

### 10. [중] 승리 시점에 체력 막대가 0인데 자유 카메라와 전투 HUD는 계속 유지된다

- 화면: RTC 전투 HUD
- 캡처: `SAI-G10_T2_maras_siege_won_f10_health_bar_empty.jpg`
- 위치: 오른쪽 아래 x 1640~1890, y 895~930
- 직접 관찰: 적을 박살냈다는 승리 문구가 나온 상태에서 체력 막대는 완전히 비어 있지만 RTC 카메라와 대형 UI는 유지된다.
- 직접 조작 기록: 이 뒤 부대 화면에서 플레이어 체력은 104%였고, 막대가 빈 뒤에도 대역 이름의 처치 기록이 이어졌다.
- 추정 구분: 빈 막대가 숨긴 몸·대역 중 누구의 체력인지, 혹은 갱신 누락인지는 캡처만으로 확정할 수 없다.
- 기준: U3
- 고치는 방향: 막대가 나타내는 대상을 명확히 하거나 RTC 진입 중에는 올바른 대상의 체력을 연결하고, 승리 시 상태를 즉시 동기화한다.

### 11. [중] 전투 결과의 사상자 목록 마지막 줄이 가로 경계에서 반쯤 잘린다 — 원본 화면

- 화면: 원본 전투 결과
- 캡처:
  - `SAI-G10_T2_siege_victory_casualties.jpg`
  - `SAI-G15_T2_field_10_4_0_result.jpg`
- 위치: 목록 아래쪽 x 430~900, y 485~500
- 직접 관찰: 목록 마지막 병종 줄이 글자 중간 높이에서 잘려 윗부분만 보인다. 스크롤바가 있지만 한 줄 단위로 깔끔하게 끊기지 않는다.
- 기준: R4
- 고치는 방향: 목록 표시 영역의 높이를 한 줄 단위로 맞추거나 마지막 부분 줄은 완전히 숨긴다.

### 12. [중] SAI 설정에 보이는 거리 값과 실제 적용 값이 달라질 수 있다

- 화면: SAI-S01·SAI-S02
- 캡처: **캡처 없음**
- 직접 조작 기록: `근접 전환 거리 10`, `물러나기 거리 4`를 입력하면 화면에는 `10·4·0`이 그대로 남는다.
- 흐름 자료의 직접 사실: 전투 시작 때 물러나기 거리는 자동으로 `근접 전환 거리 + 2m`, 즉 12m 이상으로 올리지만 사용자에게 알리지 않는다.
- 기준: U3, U4
- 영향: 사용자는 4m로 동작한다고 읽지만 실제 AI는 12m부터 물러난다.
- 고치는 방향: 입력 단계에서 둘째 값을 최소 12로 보정해 다시 표시하거나, 적용값과 보정 이유를 즉시 보여 준다.

### 13. [중] 전투 직전 계획 메뉴에 돌아가기·취소 경로가 없다

- 화면: RTC-S18·RTC-S19
- 캡처: **캡처 없음**
- 직접 흐름 자료: 전투 직전 메뉴에는 전투 선택지와 계획 수정만 있으며 뒤로 가는 선택지가 추가되지 않았다. 어느 선택을 해도 전투로 진행한다.
- 기준: U1
- 고치는 방향: 직전 조우 메뉴로 돌아가는 `공격을 취소한다` 선택지를 두거나 Esc 복귀를 지원한다.

### 14. [하] 위 힌트의 `속도`가 카메라 속도인지 게임 속도인지 불분명하다

- 화면: RTC-S01·RTC-S03
- 대표 캡처: `RTC-G26_T2_deploy_speed_125_night.jpg`, `RTC-G34_T1_day_hints.jpg`
- 위치: 위쪽 힌트 x 580~1050, y 25~50
- 직접 관찰: `Up Arrow Down Arrow 속도`라고만 적혀 있다. 실제 조작 결과는 게임 진행 속도가 아니라 `카메라 이동 속도 125%`다.
- 기준: U4
- 고치는 방향: `카메라 이동 속도`로 명시한다.

### 15. [하] 조사 선택 표기가 그대로 노출된다 — 원본/PoP 번역 문제

- 화면: 원본 조우 메뉴와 전투 처치 알림
- 대표 캡처:
  - `RTC_T2_encounter_menu_dread_legion.jpg`
  - `RTC-G20_T2_maras_siege_day_f10_ladders.jpg`
  - `SAI-G10_T2_siege_ladders_climbing_after_charge.jpg`
- 위치: 조우 메뉴 위 문장, 전투 왼쪽 아래 처치 기록
- 직접 관찰: `공포의 군단와(과)`, `식뇌병은(는)`처럼 조사 후보가 그대로 표시된다. 특히 `군단와(과)`는 앞말과 첫 조사까지 맞지 않아 문장이 더 어색하다.
- 기준: R11
- 고치는 방향: 이름 끝소리에 따라 조사 하나를 선택하거나 조사 없이 자연스러운 문장으로 바꾼다.

### 16. [중] 결과 화면의 서로 다른 사상자 구역이 같은 `아군 사상자` 이름을 쓴다 — 원본 화면

- 화면: 원본 전투 결과
- 캡처: `SAI-G15_T2_field_10_4_0_result.jpg`
- 위치: x 450~790, y 130~310
- 직접 관찰: 첫 목록 제목 `[아군 사상자]` 뒤에 다시 `아군 사상자: 없음`이 나온다. 두 구역이 본대와 동맹군을 뜻하는 것으로 보이지만 화면 문구만으로 구분되지 않는다.
- 기준: R11, U5
- 고치는 방향: `우리 부대 사상자`와 `동맹군 사상자`처럼 구역 이름을 구분한다.

## 캡처별 확인 결과

| 캡처 파일 | 결과 |
|---|---|
| `RTC-G17_T1_rtc_off_battle_f10_nothing.jpg` | 지적 없음. 설정을 끈 상태에서 RTC HUD가 나오지 않는 설명과 일치 |
| `RTC-G20_T2_maras_siege_day_f10_ladders.jpg` | #5, #6, #15 |
| `RTC-G20_T2_siege_high_center_label_stuck.jpg` | #5, #6 |
| `RTC-G20_T2_siege_join_f10_on.jpg` | #5, #8, #15 |
| `RTC-G20_T2_siege_move_then_charge.jpg` | #5, #15 |
| `RTC-G20_T2_siege_won_f10_on_victory_line.jpg` | #3 |
| `RTC-G26_T2_deploy_speed_125_night.jpg` | #14 |
| `RTC-G34_G38_T1_night_deploy_long_keys_1000m.jpg` | #14. 길어진 키 이름·1000m 값의 잘림은 없음 |
| `RTC-G34_T1_day_hints.jpg` | #14 |
| `RTC-G34_T1_day_hints_deploy.jpg` | #14. 배치 문구와 버튼 자체의 겹침은 없음 |
| `RTC-S11_T1_four_selected.jpg` | #7, #14 |
| `RTC-S15_T1_long_keys_1000m.jpg` | 지적 없음. 1000과 긴 키 안내가 카드 안에 들어감 |
| `RTC-S23_T1_keys_before_a.jpg` | 지적 없음 |
| `RTC-S23_T1_keys_before_b.jpg` | 지적 없음 |
| `RTC-S23_T1_keys_restored.jpg` | 지적 없음. Home 복원 표시 확인 |
| `RTC-S23_T1_long_keys.jpg` | #7. `Left Ctrl` 자체는 잘리지 않음 |
| `RTC-S24_T1_deploy_cam_off.jpg` | #1 |
| `RTC-S24_T1_deploy_cam_off_6s.jpg` | #1 |
| `RTC_T2_encounter_menu_dread_legion.jpg` | #15 |
| `RTC_T2_field_night_tags_overlap_center_label_stuck.jpg` | #2, #5, #8, #15 |
| `SAI-G09_T2_gunders_belfry_off_pushers_3_left_3_right.jpg` | #6, #8, #9, #15 |
| `SAI-G09_T2_gunders_belfry_off_start.jpg` | #6, #9, #15 |
| `SAI-G09_T2_gunders_belfry_on_all_released_on_wall.jpg` | #2, #5, #6, #8, #15 |
| `SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.jpg` | #5, #6, #8 |
| `SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.jpg` | #5, #6, #15 |
| `SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.jpg` | #2, #5, #6, #8, #15 |
| `SAI-G10_T2_maras_siege_day_two_ladders_lines.jpg` | #2, #5, #6, #8, #15 |
| `SAI-G10_T2_maras_siege_start_order_panel_hold.jpg` | #4, #8, #15 |
| `SAI-G10_T2_maras_siege_won_f10_health_bar_empty.jpg` | #2, #3, #5, #6, #8, #10 |
| `SAI-G10_T2_siege_ladders_climbing_after_charge.jpg` | #15. 사다리 두 줄의 이동 자체는 정상 |
| `SAI-G10_T2_siege_victory_casualties.jpg` | #11 |
| `SAI-G11_T2_ai_all_off_siege_start_order_panel_hold.jpg` | #4, #8, #15 |
| `SAI-G11_T2_rtc_off_siege_start_order_panel_hold.jpg` | #4, #8, #15 |
| `SAI-G15_T2_field_10_4_0_result.jpg` | #11, #16 |

## 참고·판정 보류

- `SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.jpg`에서 아군이 1분 이상 성벽 위에 뭉쳤다는 직접 관찰은 있으나, 원본 길찾기와 SAI 중 어느 쪽 원인인지 비교가 끝나지 않았다. 결함 수에는 넣지 않았다.
- 공성탑 켬은 4+4명, 끔은 원본 3+3명으로 보이며 다리가 내려간 뒤 병사가 모두 풀렸다. SAI-G09 기능 흐름에는 별도 결함이 보이지 않았다.
- SAI-S01·SAI-S02 설정 화면 자체의 캡처는 이번 묶음에 없어 카드 간격, 기본값 버튼 색, 체크 상태 표현은 판정하지 않았다.
- RTC-S18·RTC-S19의 9줄 전투 직전 메뉴도 캡처가 없으므로 정적 배치·겹침은 판정하지 않았다. #13은 흐름 자료에 명시된 복귀 경로 부재만 지적했다.

## 집계

| 항목 | 결과 |
|---|---:|
| 본 캡처 수 | 34 |
| 총 지적 수 | 16 |
| 상 | 4 |
| 중 | 10 |
| 하 | 2 |

규칙·UX 관점은 한 결함에 여러 항목을 붙여 중복 집계했다.

| 규칙·관점 | 지적 수 | 해당 번호 |
|---|---:|---|
| R4 | 4 | #2, #4, #5, #11 |
| R11 | 3 | #8, #15, #16 |
| R16 | 1 | #6 |
| U1 | 3 | #1, #3, #13 |
| U3 | 5 | #1, #5, #9, #10, #12 |
| U4 | 4 | #3, #7, #12, #14 |
| U5 | 2 | #8, #16 |
| U6 | 1 | #1 |
| 그 밖의 R1~R23·U2 | 0 | — |

## 가장 중요한 지적 5건

| 우선 | 번호 | 요약 |
|---:|---:|---|
| 1 | #1 | 배치 중 F10을 끄면 배치 상태와 Enter 시작 방법이 완전히 사라짐 |
| 2 | #2 | 대형 이름표가 겹쳐 대형명과 인원을 읽을 수 없음 |
| 3 | #3 | 승리 후 전장을 떠나는 Tab 키가 빈칸으로 표시됨 |
| 4 | #5 | 자유 카메라 진입 전 조준 이름표가 화면 중앙에 계속 고정됨 |
| 5 | #12 | SAI 화면에 표시된 거리 값과 실제 전투 적용 값이 조용히 달라짐 |