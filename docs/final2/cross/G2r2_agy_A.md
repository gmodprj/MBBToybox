# 2차 최종 검수 G2 (수정 전 화면·UX 검수) 보고서 — 묶음 A: 전장 지휘(RTC)·병사 AI(SAI)

- **검수 대상**: `shots/` 폴더 내 2차 캡처 PNG **34장 전체** 및 대조 자료([SCREENS.md](work/SCREENS.md), [RULES2.md](work/RULES2.md), [UX_FLOWS.md](work/UX_FLOWS.md), [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md), [FEATURES.md](context/FEATURES.md))
- **해상도 기준**: 캡처 1920 × 1009 픽셀(좌표 표기는 왼쪽 위 원점 기준 대략의 픽셀 값)

---

## 1. 캡처 확인 및 미캡처 화면 현황

### 1-1. 직접 확인한 캡처 목록 (34/34장)

| # | 캡처 파일 | 대응 화면 ID / 시나리오 | 검수 결과 요약 |
| --- | --- | --- | --- |
| 1 | [RTC-G17_T1_rtc_off_battle_f10_nothing.png](shots/RTC-G17_T1_rtc_off_battle_f10_nothing.png) | `RTC-S22` / `RTC-G17` | **지적 없음** (전장 지휘 끔 상태, F10 무반응 정상) |
| 2 | [RTC-G20_T2_maras_siege_day_f10_ladders.png](shots/RTC-G20_T2_maras_siege_day_f10_ladders.png) | `RTC-S01`·`RTC-S25` / `RTC-G20` | 지적 A-01, A-03, A-09, A-16 |
| 3 | [RTC-G20_T2_siege_high_center_label_stuck.png](shots/RTC-G20_T2_siege_high_center_label_stuck.png) | `RTC-S01`·`RTC-S25` / `RTC-G20` | 지적 A-01, A-03, A-16 |
| 4 | [RTC-G20_T2_siege_join_f10_on.png](shots/RTC-G20_T2_siege_join_f10_on.png) | `RTC-S01`·`RTC-S06` / `RTC-G20` | 지적 A-03, A-09, A-16 |
| 5 | [RTC-G20_T2_siege_move_then_charge.png](shots/RTC-G20_T2_siege_move_then_charge.png) | `RTC-S01` / `RTC-G20` | 지적 A-03, A-09, A-16 |
| 6 | [RTC-G20_T2_siege_won_f10_on_victory_line.png](shots/RTC-G20_T2_siege_won_f10_on_victory_line.png) | `RTC-S01` / `RTC-G20` | 지적 A-09, A-16 + 원본 번역(`<TAB>` 누락) |
| 7 | [RTC-G26_T2_deploy_speed_125_night.png](shots/RTC-G26_T2_deploy_speed_125_night.png) | `RTC-S03`·`RTC-S25` / `RTC-G26` | 지적 A-13, A-16 + 참고 1 |
| 8 | [RTC-G34_G38_T1_night_deploy_long_keys_1000m.png](shots/RTC-G34_G38_T1_night_deploy_long_keys_1000m.png) | `RTC-S03`·`RTC-S25` / `RTC-G34`·`G38` | 지적 A-09, A-13, A-16 |
| 9 | [RTC-G34_T1_day_hints.png](shots/RTC-G34_T1_day_hints.png) | `RTC-S04`·`RTC-S25` / `RTC-G34` | 지적 A-09, A-16 |
| 10 | [RTC-G34_T1_day_hints_deploy.png](shots/RTC-G34_T1_day_hints_deploy.png) | `RTC-S03`·`RTC-S25` / `RTC-G34` | 지적 A-09, A-13, A-16 |
| 11 | [RTC-S11_T1_four_selected.png](shots/RTC-S11_T1_four_selected.png) | `RTC-S11`·`RTC-S03` | 지적 A-10, A-13, A-16 |
| 12 | [RTC-S15_T1_long_keys_1000m.png](shots/RTC-S15_T1_long_keys_1000m.png) | `RTC-S15` | 지적 A-06, A-07, A-15 |
| 13 | [RTC-S23_T1_keys_before_a.png](shots/RTC-S23_T1_keys_before_a.png) | `RTC-S23` | 지적 A-14 |
| 14 | [RTC-S23_T1_keys_before_b.png](shots/RTC-S23_T1_keys_before_b.png) | `RTC-S23` | 지적 A-08, A-14 |
| 15 | [RTC-S23_T1_keys_restored.png](shots/RTC-S23_T1_keys_restored.png) | `RTC-S23` | 지적 A-08, A-14 |
| 16 | [RTC-S23_T1_long_keys.png](shots/RTC-S23_T1_long_keys.png) | `RTC-S23` | 지적 A-10 (키 버튼 자체 잘림 없음) |
| 17 | [RTC-S24_T1_deploy_cam_off.png](shots/RTC-S24_T1_deploy_cam_off.png) | `RTC-S24` | 지적 A-05 |
| 18 | [RTC-S24_T1_deploy_cam_off_6s.png](shots/RTC-S24_T1_deploy_cam_off_6s.png) | `RTC-S24` | 지적 A-05 |
| 19 | [RTC_T2_encounter_menu_dread_legion.png](shots/RTC_T2_encounter_menu_dread_legion.png) | `RTC-S21`·`MISC-S06` | 지적 A-17 (연계 흐름 A-11) |
| 20 | [RTC_T2_field_night_tags_overlap_center_label_stuck.png](shots/RTC_T2_field_night_tags_overlap_center_label_stuck.png) | `RTC-S01`·`RTC-S06` | 지적 A-02, A-03, A-09, A-16 |
| 21 | [SAI-G09_T2_gunders_belfry_off_pushers_3_left_3_right.png](shots/SAI-G09_T2_gunders_belfry_off_pushers_3_left_3_right.png) | `RTC-S01`·`RTC-S06` / `SAI-G09` | 지적 A-01, A-16 (SAI 공성탑 끔 3+3 동작 자체 지적 없음) |
| 22 | [SAI-G09_T2_gunders_belfry_off_start.png](shots/SAI-G09_T2_gunders_belfry_off_start.png) | `RTC-S01` / `SAI-G09` | 지적 A-01, A-16 (SAI 동작 자체 지적 없음) |
| 23 | [SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png](shots/SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png) | `RTC-S01`·`RTC-S06` / `SAI-G09` | 지적 A-01, A-02, A-03, A-16 (SAI 동작 자체 지적 없음) |
| 24 | [SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.png](shots/SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.png) | `RTC-S01`·`RTC-S06` / `SAI-G09` | 지적 A-01, A-03, A-16 (SAI 동작 자체 지적 없음) |
| 25 | [SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.png](shots/SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.png) | `RTC-S01` / `SAI-G09` | 지적 A-01, A-03, A-16 (SAI 4+4 밀기 자체 지적 없음) |
| 26 | [SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png](shots/SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png) | `RTC-S01`·`RTC-S06` / `SAI-G10` | 지적 A-01, A-02, A-03, A-16 + 참고 3 |
| 27 | [SAI-G10_T2_maras_siege_day_two_ladders_lines.png](shots/SAI-G10_T2_maras_siege_day_two_ladders_lines.png) | `RTC-S01`·`RTC-S06` / `SAI-G10` | 지적 A-01, A-02, A-03, A-09, A-16 |
| 28 | [SAI-G10_T2_maras_siege_start_order_panel_hold.png](shots/SAI-G10_T2_maras_siege_start_order_panel_hold.png) | 원본 명령 패널 / `SAI-G10` | **자체 모드 지적 없음** (원본 공성 위치고수·원본 아군 문장 확대) |
| 29 | [SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png](shots/SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png) | `RTC-S01`·`RTC-S06`·`RTC-S13` / `SAI-G10` | 지적 A-01, A-02, A-03, A-04, A-09, A-16 + 원본 번역(`<TAB>` 누락) |
| 30 | [SAI-G10_T2_siege_ladders_climbing_after_charge.png](shots/SAI-G10_T2_siege_ladders_climbing_after_charge.png) | `RTC-S22` / `SAI-G10` | **자체 모드 지적 없음** (원본 시점 사다리 등반 정상) |
| 31 | [SAI-G10_T2_siege_victory_casualties.png](shots/SAI-G10_T2_siege_victory_casualties.png) | 원본 전투 결과 / `SAI-G10` | **자체 모드 지적 없음** (대역 오집계 없음; 스크롤 끝 잘림은 엔진 기본) |
| 32 | [SAI-G11_T2_ai_all_off_siege_start_order_panel_hold.png](shots/SAI-G11_T2_ai_all_off_siege_start_order_panel_hold.png) | 원본 명령 패널 / `SAI-G11` | **자체 모드 지적 없음** (병사 AI 끔 대조, 원본 공성 위치고수) |
| 33 | [SAI-G11_T2_rtc_off_siege_start_order_panel_hold.png](shots/SAI-G11_T2_rtc_off_siege_start_order_panel_hold.png) | 원본 명령 패널 / `SAI-G11` | **자체 모드 지적 없음** (전장 지휘 끔 대조, 원본 공성 위치고수) |
| 34 | [SAI-G15_T2_field_10_4_0_result.png](shots/SAI-G15_T2_field_10_4_0_result.png) | 원본 전투 결과 / `SAI-G15` | **자체 모드 화면 지적 없음** (연계 설정 흐름 A-12; `아군 사상자` 중복·스크롤 끝 잘림은 원본/엔진) |

### 1-2. 이번 묶음에 캡처가 없는 화면 ID (화면 모양 추측 지적 제외)

- **RTC**: `RTC-S02`(작은 지도 없음), `RTC-S05`(끌기 화살표), `RTC-S06` 중 `[k]` 명령 위치 표식, `RTC-S07`(표식 끔), `RTC-S08`(일제 사격 꼬리표), `RTC-S09`(고른 대형: 없음), `RTC-S10`(1~3개 이름 나열), `RTC-S13`의 쓰러진 뒤 켠 상태, `RTC-S14`(명령 지도 닫은 뒤 이어 가기), `RTC-S16`(대역 끔 빌드), `RTC-S17`(모드 옵션), `RTC-S18`·`RTC-S19`(전투 직전 메뉴 `menu_ip_prebattle`), `RTC-S20`(전투 계획 메뉴), `RTC-S21` 중 `menu_join_battle`, `RTC-S25` 중 성 안 실내 전투.
- **SAI**: `SAI-S01`·`SAI-S02`(`prsnt_sai_settings` 설정 화면), `SAI-S03`(`prsnt_mod_options`).
- 위 미캡처 화면의 시각 배치·겹침은 추측하지 않으며, UX 흐름 지적(A-11, A-12, A-18)은 [UX_FLOWS.md](work/UX_FLOWS.md)와 [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md)에 적힌 확인 사실만 근거로 적었다.

---

## 2. 결함 지적 목록 (총 18건)

### A-01 [상] 위쪽 넷째 전투 힌트 줄이 밝은 낮 하늘·구름 위에서 배경에 묻혀 읽히지 않음
- **화면 ID / 캡처**: `RTC-S01`, `RTC-S25`
  - 대표: [RTC-G20_T2_siege_high_center_label_stuck.png](shots/RTC-G20_T2_siege_high_center_label_stuck.png), [SAI-G09_T2_gunders_belfry_off_start.png](shots/SAI-G09_T2_gunders_belfry_off_start.png), [SAI-G09_T2_gunders_belfry_off_pushers_3_left_3_right.png](shots/SAI-G09_T2_gunders_belfry_off_pushers_3_left_3_right.png), [SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.png](shots/SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.png), [SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.png](shots/SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.png), [SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png](shots/SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png)
  - 경미한 저하 포함: [RTC-G20_T2_maras_siege_day_f10_ladders.png](shots/RTC-G20_T2_maras_siege_day_f10_ladders.png), [SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png](shots/SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png), [SAI-G10_T2_maras_siege_day_two_ladders_lines.png](shots/SAI-G10_T2_maras_siege_day_two_ladders_lines.png), [SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png](shots/SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png)
- **화면 안 위치**: 화면 맨 위쪽 가로 띠 (`x ≈ 140~1430 px`, `y ≈ 25~45 px`)
- **본 그대로 (직접 관찰)**: 위쪽 넷째 힌트 줄(`가운데 클릭 대형 고르기   가운데 끌기 이동   Up Arrow Down Arrow 속도 (Home 처음)   N 수동 일제 사격   M 발사   , 자동`)은 아래쪽 힌트 세 줄보다 글자 크기가 작고 획·외곽선 대비가 약하다. 그 때문에 [RTC-G20_T2_siege_high_center_label_stuck.png](shots/RTC-G20_T2_siege_high_center_label_stuck.png)에서는 밝은 황혼 구름 위 `속도 (Home 처음)   N 수동 일제 사격   M 발사   , 자동` 구간이 배경에 묻혀 읽을 수 없고, [SAI-G09_T2_gunders_belfry_off_start.png](shots/SAI-G09_T2_gunders_belfry_off_start.png)·[SAI-G09_T2_gunders_belfry_off_pushers_3_left_3_right.png](shots/SAI-G09_T2_gunders_belfry_off_pushers_3_left_3_right.png)에서는 `가운데 끌기 이동`이 밝은 하늘에 녹아 사라지며, [SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.png](shots/SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.png)·[SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.png](shots/SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.png)·[SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png](shots/SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png)에서는 `속도` 글자가 밝은 하늘 위에서 거의 판독되지 않는다.
- **어긋난 규칙 / UX**: `R16` (전투 힌트 가독성 확보 실패)
- **고치는 방향**: 위쪽 힌트 줄 뒤에 얇은 반투명 어두운 띠 바탕을 깔거나 글자 크기와 검은 외곽선 대비를 아래쪽 힌트 줄 수준 이상으로 보강한다.

### A-02 [상] 전투 화면의 대형 이름표끼리 서로 포개져 대형 이름과 인원수를 읽을 수 없음
- **화면 ID / 캡처**: `RTC-S06`
  - 완전 포개짐(판독 불가): [RTC_T2_field_night_tags_overlap_center_label_stuck.png](shots/RTC_T2_field_night_tags_overlap_center_label_stuck.png), [SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png](shots/SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png)
  - 부분 겹침: [SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png](shots/SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png), [SAI-G10_T2_maras_siege_day_two_ladders_lines.png](shots/SAI-G10_T2_maras_siege_day_two_ladders_lines.png), [SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png](shots/SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png)
- **화면 안 위치**:
  - [RTC_T2_field_night_tags_overlap_center_label_stuck.png](shots/RTC_T2_field_night_tags_overlap_center_label_stuck.png): 화면 위쪽 가운데 (`x ≈ 680~875 px`, `y ≈ 55~85 px`)
  - [SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png](shots/SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png): 성벽 위 (`x ≈ 1085~1245 px`, `y ≈ 155~178 px`)
  - 마라스 성 캡처 3장: 성벽 위 아군 밀집 지점 (`x ≈ 780~1170 px`, `y ≈ 315~460 px`)
- **본 그대로 (직접 관찰)**: 여러 대형이 성벽·사다리·교전 지점에 가까이 모이거나 높은 카메라에서 내려다볼 때, 초록색 대형 이름표가 겹침 방지 없이 그대로 그려진다. [RTC_T2_field_night_tags_overlap_center_label_stuck.png](shots/RTC_T2_field_night_tags_overlap_center_label_stuck.png)에서는 `1 Infantry 6`과 `3 Cavalry 37`이 정확히 같은 줄에 겹쳐 `1 3nCavalry637`처럼 뭉개졌고, [SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png](shots/SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png)에서도 성벽 위 두 대형(`1 Infantry 15`, `3 Cavalry 35` 추정) 이름표가 완전히 겹쳐 글자와 숫자를 읽을 수 없다. 마라스 성 캡처 3장에서도 `1 Infantry`·`3 Cavalry`·`2 Archers` 이름표가 서로 맞물려 겹친다.
- **어긋난 규칙 / UX**: `R4` (글자끼리 겹침), `U3` (대형별 생존 인원 판독 불가)
- **고치는 방향**: 화면 투영 좌표가 겹치는 대형 이름표는 일정 픽셀 이상 세로로 밀어내어 겹치지 않게 배치한다.

### A-03 [중] F10 자유 카메라 진입 전 조준하던 원본 병사 이름표가 화면 한가운데에 고정되어 사라지지 않음
- **화면 ID / 캡처**: `RTC-S01`, `RTC-G20`
  - [RTC-G20_T2_maras_siege_day_f10_ladders.png](shots/RTC-G20_T2_maras_siege_day_f10_ladders.png) (`불사조 수호병`), [RTC-G20_T2_siege_high_center_label_stuck.png](shots/RTC-G20_T2_siege_high_center_label_stuck.png)·[RTC-G20_T2_siege_join_f10_on.png](shots/RTC-G20_T2_siege_join_f10_on.png)·[RTC-G20_T2_siege_move_then_charge.png](shots/RTC-G20_T2_siege_move_then_charge.png) (`제국 백인대장`), [RTC_T2_field_night_tags_overlap_center_label_stuck.png](shots/RTC_T2_field_night_tags_overlap_center_label_stuck.png) (`불사조 화염 궁수`), [SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.png](shots/SAI-G09_T2_gunders_belfry_on_pushers_4_left_4_right.png)·[SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.png](shots/SAI-G09_T2_gunders_belfry_on_arrived_bridge_down.png)·[SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png](shots/SAI-G09_T2_gunders_belfry_on_all_released_on_wall.png) (`조셀린 경`), [SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png](shots/SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png)·[SAI-G10_T2_maras_siege_day_two_ladders_lines.png](shots/SAI-G10_T2_maras_siege_day_two_ladders_lines.png)·[SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png](shots/SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png) (`불사조 수호병`)
- **화면 안 위치**: 화면 중앙 아래쪽 (`x ≈ 790~1130 px`, `y ≈ 650~715 px`)
- **본 그대로 (직접 관찰)**: F10을 누르기 직전 조준하던 아군 병사의 원본 이름표 상자(검은 테두리 상자 + 초록 병종명)가 자유 카메라를 켜고 상공으로 이동하거나 빈 땅을 바라봐도, 심지어 전투 승리 뒤에도 화면 중앙에 고정된 채 남아 시야와 지면 클릭 영역을 가린다([G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L249) 등 들판·사다리 공성·공성탑 공성에서 5회 재현).
- **어긋난 규칙 / UX**: `R4` (불필요한 상자가 전장 화면 중앙을 가림), `U3` (가리키지 않는 병사 표시가 잔류)
- **고치는 방향**: 자유 카메라를 켤 때 숨긴 플레이어의 시선 방향을 허공/지면 아래로 돌리거나 타깃 포커스를 풀어 엔진의 조준 이름표가 남지 않게 한다.

### A-04 [중] 자유 카메라 중 플레이어 체력 막대가 0으로 비었는데도 자유 카메라와 `(몸은 숨기고 대역이 싸웁니다)` 표시가 유지되어 상태·경고가 모순됨
- **화면 ID / 캡처**: `RTC-S01`, `RTC-S13`, `RTC-S15`
  - [SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png](shots/SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png) (대조: [RTC-S15_T1_long_keys_1000m.png](shots/RTC-S15_T1_long_keys_1000m.png))
- **화면 안 위치**: 오른쪽 아래 플레이어 체력 막대 (`x ≈ 1615~1890 px`, `y ≈ 865~930 px`) 및 아래 힌트 셋째 줄 (`x ≈ 915~1230 px`, `y ≈ 952~972 px`)
- **본 그대로 (직접 관찰 및 흐름 기록)**: [SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png](shots/SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png)에서 오른쪽 아래 플레이어 체력 막대가 빨간 게이지 없이 완전히 비어(0) 있는데도, 자유 카메라는 꺼지지 않은 채 전투가 끝까지 이어졌고 아래 힌트 줄에도 `(몸은 숨기고 대역이 싸웁니다)`가 그대로 표시된다. [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L274) 및 [287행](work/G2_FLOW_OBS_R2.md#L287)에 따르면 체력 막대가 빈 뒤에도 대역(`Velkaressia`)의 처치 줄이 계속 떴고 전투 뒤 부대 화면 플레이어 체력은 104%였다. 이는 [RTC-S15_T1_long_keys_1000m.png](shots/RTC-S15_T1_long_keys_1000m.png)의 빨간 경고("대역이 쓰러지면 기절합니다") 및 [UX_FLOWS.md](work/UX_FLOWS.md#L17)의 자동 종료 동작과 모순된다.
- **어긋난 규칙 / UX**: `U3` (체력·생존 상태 표시가 실제 대역 상태 및 경고 문구와 불일치)
- **고치는 방향**: 자유 카메라 중 체력 막대가 대역의 실제 체력을 정확히 반영하도록 맞추고(숨긴 몸의 체력이 0으로 오표시되거나 빠지지 않게 점검), 대역 쓰러짐 판정과 안내 문구를 일치시킨다.

### A-05 [중] 배치 중 F10으로 자유 카메라를 끄면 배치 대기 상태와 전투 시작 키(`Enter`) 안내가 완전히 사라져 전투가 멈춘 것처럼 보임
- **화면 ID / 캡처**: `RTC-S24`, `RTC-S03`
  - [RTC-S24_T1_deploy_cam_off.png](shots/RTC-S24_T1_deploy_cam_off.png), [RTC-S24_T1_deploy_cam_off_6s.png](shots/RTC-S24_T1_deploy_cam_off_6s.png) (대조: [RTC-G26_T2_deploy_speed_125_night.png](shots/RTC-G26_T2_deploy_speed_125_night.png), [RTC-G34_G38_T1_night_deploy_long_keys_1000m.png](shots/RTC-G34_G38_T1_night_deploy_long_keys_1000m.png))
- **화면 안 위치**: 전투 화면 전체(배치 안내·시작 버튼이 모두 사라진 상태) 및 배치 중 아래 둘째 힌트 줄 오른쪽 끝 `F10 끝내기` (`x ≈ 1470~1588 px`, `y ≈ 920~942 px`)
- **본 그대로 (직접 관찰)**: 배치 중 아래 힌트 줄 끝에는 `F10 끝내기`라고 적혀 있다. 이때 F10을 눌러 자유 카메라를 끄면([RTC-S24_T1_deploy_cam_off.png](shots/RTC-S24_T1_deploy_cam_off.png)) 화면은 일반 전투([RTC-G17_T1_rtc_off_battle_f10_nothing.png](shots/RTC-G17_T1_rtc_off_battle_f10_nothing.png))와 겉모습이 완전히 같아지는데, 6초 뒤인 [RTC-S24_T1_deploy_cam_off_6s.png](shots/RTC-S24_T1_deploy_cam_off_6s.png)에서도 아군 기병이 그대로 멈춰 서 있다. 화면 어디에도 아직 배치 중이라는 표시나 `Enter`로 전투를 시작해야 한다는 안내가 없어, 사용자가 `F10 끝내기`로 배치가 끝난 줄 오해하거나 전투가 얼어붙은 것으로 착각하기 쉽다.
- **어긋난 규칙 / UX**: `U3` (배치 대기 상태 미표시), `U4` (`F10 끝내기`가 배치 종료처럼 읽힘), `U6` (처음 쓰는 사람이 전투 시작 방법을 알 수 없음)
- **고치는 방향**: 배치 중 F10을 끌 때 왼쪽 아래 알림(또는 상단 1줄 표시)으로 `배치 중입니다. Enter로 전투 시작, F10으로 배치 화면 복귀`를 알리고, 배치 중 힌트의 `F10 끝내기`는 `F10 카메라 끄기`처럼 구분해 적는다.

### A-06 [중] 전장 지휘 설정 화면(`RTC-S15`) 하단 바에 `기본값` 버튼이 없고 `완료` 버튼이 가운데에 놓여 공통 틀과 어긋남
- **화면 ID / 캡처**: `RTC-S15` (`prsnt_rtc_settings`)
  - [RTC-S15_T1_long_keys_1000m.png](shots/RTC-S15_T1_long_keys_1000m.png)
- **화면 안 위치**: 화면 맨 아래 하단 바 (`y ≈ 910~985 px`, `완료` 버튼 `x ≈ 825~1095 px`)
- **본 그대로 (직접 관찰)**:
  1. 하단 바의 `완료` 버튼이 맨 오른쪽이 아니라 정가운데에 혼자 놓여 있다.
  2. 하단 바 왼쪽에 설정을 초기값으로 되돌리는 `기본값` 버튼(붉은 글자)이 없다. 병사 AI·외교 규칙·NFR 설정·OSO 수치 설정·Pendor Tweaks 등 다른 자체 모드 설정 화면에는 모두 `기본값` 버튼이 있으나 전장 지휘 설정 화면만 빠져 있다.
- **어긋난 규칙 / UX**: `R21` ("하단 바는 되돌리는 버튼이 왼쪽, `완료`·`닫기`·`취소`가 맨 오른쪽"), `U5` (모드 간 설정 화면 틀·`기본값` 버튼 불일치)
- **고치는 방향**: 하단 바 왼쪽에 붉은 글자 `기본값` 버튼(사용 켬·화면 표식 켬·배치 거리 50 m 복원)을 추가하고, `완료` 버튼을 하단 바 맨 오른쪽으로 이동한다.

### A-07 [중] 전장 지휘 설정 화면(`RTC-S15`)에 `배치 끝내고 전투 시작 (Enter)` 안내가 누락되고 배치 거리의 기본값·범위 미표시 및 입력칸 정렬 분리
- **화면 ID / 캡처**: `RTC-S15` (`prsnt_rtc_settings`)
  - [RTC-S15_T1_long_keys_1000m.png](shots/RTC-S15_T1_long_keys_1000m.png) (대조: [RTC-S23_T1_keys_before_b.png](shots/RTC-S23_T1_keys_before_b.png))
- **화면 안 위치**: 첫째 카드 둘째 줄 (`x ≈ 180~1165 px`, `y ≈ 190~225 px`) 및 둘째 카드 `전투 중 조작` 본문 (`x ≈ 180~1625 px`, `y ≈ 380~740 px`)
- **본 그대로 (직접 관찰)**:
  1. [RTC-S23_T1_keys_before_b.png](shots/RTC-S23_T1_keys_before_b.png)의 19번째 키 `전장 지휘: 배치 끝내고 전투 시작` (`Enter`)이 `RTC-S15` 둘째 카드의 조작 안내 10줄 어디에도 적혀 있지 않다.
  2. 첫째 카드의 `배치 거리 (시작 자리에서, m)` 항목에 기본값(`50`)과 허용 한도(`10~1000`)가 표시되지 않아 사용자가 유효 범위를 알 수 없다(병사 AI·NFR·OSO·Pendor Tweaks 설정은 모두 기본값·범위를 함께 표기함).
  3. 또한 `배치 거리 (시작 자리에서, m)` 글자(`x ≈ 180~650 px`)와 숫자 상자 `1000`(`x ≈ 1040~1165 px`) 사이가 약 390 px 떨어져 있고, 숫자 상자가 오른쪽 열 `화면 표식` 체크 상자 바로 아래에 놓여 있어 시각적으로 어느 항목의 값인지 바로 묶이지 않는다.
- **어긋난 규칙 / UX**: `U3` (한도·기본값 미표시), `U4` (조작 설정 19개 키 중 배치 시작 키 안내 누락), `U5` (타 모드 설정 화면과 표시 방식 불일치), `U6` (처음 쓰는 사용자가 배치 시작 키와 거리 범위를 알기 어려움)
- **고치는 방향**: 라벨에 기본값과 범위(`배치 거리 (시작 자리에서, m, 기본 50, 10~1000)`)를 적고 숫자 상자를 라벨 바로 옆으로 당겨 배치하며, 둘째 카드에 `Enter: 배치 끝내고 전투 시작` 안내를 추가한다.

### A-08 [중] 조작 설정 화면(`RTC-S23`)의 전장 지휘 항목 맨 끝에 이름 없는 빈 줄(`키가 지정되지 않음`)이 노출됨
- **화면 ID / 캡처**: `RTC-S23` (엔진 조작 설정 화면)
  - [RTC-S23_T1_keys_before_b.png](shots/RTC-S23_T1_keys_before_b.png), [RTC-S23_T1_keys_restored.png](shots/RTC-S23_T1_keys_restored.png)
- **화면 안 위치**: 조작 목록 맨 아래 줄 (왼쪽 이름 칸 `x ≈ 90~420 px`, 가운데 키 버튼 `x ≈ 508~915 px`, 오른쪽 보조 키 버튼 `x ≈ 990~1395 px`, `y ≈ 898~930 px`)
- **본 그대로 (직접 관찰)**: 19번째 줄 `전장 지휘: 배치 끝내고 전투 시작` (`Enter`) 바로 아래에 왼쪽 항목 이름이 완전히 비어 있고 가운데 버튼에는 빨간 `키가 지정되지 않음`, 오른쪽 칸에는 빨간 `/`가 표시된 클릭 가능한 줄이 하나 더 보인다.
- **추정**: WSE2 커스텀 키 고정 슬롯 중 미사용 슬롯(예: `gk_custom_20`)이 이름 없이 노출되었거나 템플릿 끝의 빈 항목이 남은 것으로 추정된다(엔진 화면 자체의 동작인지 모듈 템플릿 항목인지 확인 필요).
- **어긋난 규칙 / UX**: `U3`·`U6` (이름 없는 미지정 키가 전장 지휘 블록 끝에 붙어 있어 사용자가 기능 누락·미설정으로 혼동하거나 잘못 키를 배정할 수 있음)
- **고치는 방향**: 미사용 커스텀 키 항목을 템플릿에서 숨길 수 있으면 제거하고, 엔진 제약으로 노출이 불가피하면 `(미사용)` 등으로 명확히 표기한다.

### A-09 [중] 아래쪽 전투 힌트 줄이 왼쪽 아래 엔진 알림과 거의 맞닿고, 오른쪽 끝은 플레이어 초상과 여백이 지나치게 좁음
- **화면 ID / 캡처**: `RTC-S01`, `RTC-S03`, `RTC-S04`
  - 왼쪽 아래 알림 근접: [RTC-G20_T2_siege_won_f10_on_victory_line.png](shots/RTC-G20_T2_siege_won_f10_on_victory_line.png), [SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png](shots/SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png), [RTC-G20_T2_siege_join_f10_on.png](shots/RTC-G20_T2_siege_join_f10_on.png), [SAI-G10_T2_maras_siege_day_two_ladders_lines.png](shots/SAI-G10_T2_maras_siege_day_two_ladders_lines.png), [RTC_T2_field_night_tags_overlap_center_label_stuck.png](shots/RTC_T2_field_night_tags_overlap_center_label_stuck.png)
  - 오른쪽 아래 초상 근접: [RTC-G34_T1_day_hints.png](shots/RTC-G34_T1_day_hints.png), [RTC-G34_T1_day_hints_deploy.png](shots/RTC-G34_T1_day_hints_deploy.png), [RTC-G34_G38_T1_night_deploy_long_keys_1000m.png](shots/RTC-G34_G38_T1_night_deploy_long_keys_1000m.png), [RTC-G20_T2_maras_siege_day_f10_ladders.png](shots/RTC-G20_T2_maras_siege_day_f10_ladders.png)
- **화면 안 위치**:
  - 왼쪽 아래 (`x ≈ 355~690 px`, `y ≈ 868~910 px`): 엔진 알림 맨 아랫줄과 첫째 힌트 줄(`W A S D 이동 ...`) 경계
  - 오른쪽 아래 (`x ≈ 1470~1615 px`, `y ≈ 915~945 px`): 둘째 힌트 줄 끝 `F10 끝내기`와 플레이어 투구 초상 경계
- **본 그대로 (직접 관찰)**:
  1. [RTC-G20_T2_siege_won_f10_on_victory_line.png](shots/RTC-G20_T2_siege_won_f10_on_victory_line.png)·[SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png](shots/SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png)에서 왼쪽 아래 승리 안내 `떠납니다...` 끝이 첫째 힌트 줄 `W` 바로 위 약 3~4 px까지 내려와 사실상 맞닿고, [SAI-G10_T2_maras_siege_day_two_ladders_lines.png](shots/SAI-G10_T2_maras_siege_day_two_ladders_lines.png)에서도 처치 알림 마지막 줄이 `W A S D 이동   Left Arrow` 바로 위 약 5 px까지 바짝 붙어 있다.
  2. [RTC-G34_T1_day_hints.png](shots/RTC-G34_T1_day_hints.png) 등에서는 기본 짧은 키(`V`, `B`, `F10`)를 쓴 상태인데도 둘째 힌트 줄 끝 `F10 끝내기`(`x ≈ 1588 px`)가 플레이어 초상(`x ≈ 1605 px`)과 약 15~17 px밖에 떨어져 있지 않다.
- **추정**: [RTC-G34_G38_T1_night_deploy_long_keys_1000m.png](shots/RTC-G34_G38_T1_night_deploy_long_keys_1000m.png)는 위쪽 줄 키(`처음 이동 속도`)만 긴 이름으로 바꾼 상태라 겹침이 나타나지 않았으나, 사용자가 아래 둘째 줄 키(`V`·`B`·`F10`) 중 하나라도 `Left Ctrl`·`Right Shift`·`Page Down` 같은 긴 키로 바꾸면 플레이어 초상·체력 막대와 곧바로 겹칠 것으로 추정된다.
- **어긋난 규칙 / UX**: `R4`, `R5` (왼쪽 아래 알림 구역과 안전 여백 부족), `R16`
- **고치는 방향**: 아래쪽 힌트 문구를 더 간결하게 줄여 좌우 폭을 축소하고, 첫째 줄 상단과 엔진 알림 구역·오른쪽 플레이어 초상 사이에 충분한 여백을 확보한다.

### A-10 [중] 조작 설정에서 `Left Ctrl`을 전장 지휘 기능 키에 배정할 때 고정 단축키(`Ctrl 더하기`)와 충돌하나 경고나 안내가 없음
- **화면 ID / 캡처**: `RTC-S23`, `RTC-S11`
  - [RTC-S23_T1_long_keys.png](shots/RTC-S23_T1_long_keys.png), [RTC-S11_T1_four_selected.png](shots/RTC-S11_T1_four_selected.png) (+ [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L97), [UX_FLOWS.md](work/UX_FLOWS.md#L63))
- **화면 안 위치**: [RTC-S23_T1_long_keys.png](shots/RTC-S23_T1_long_keys.png) 맨 아래 `전장 지휘: 처음 이동 속도` = `Left Ctrl` (`x ≈ 508~915 px`, `y ≈ 905~932 px`)
- **본 그대로 (직접 관찰 및 흐름 기록)**: 조작 설정에서 `Left Ctrl`을 자유롭게 배정할 수 있고 설정 화면이나 조작 안내 어디에도 충돌 안내가 없다. 그러나 [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L97) 기록대로 전투 중 `Ctrl+2·3·4`로 여러 대형을 더해서 고를 때마다([RTC-S11_T1_four_selected.png](shots/RTC-S11_T1_four_selected.png)) `Left Ctrl`에 묶인 `처음 이동 속도`가 함께 눌려 `전장 지휘: 카메라 이동 속도 100%`가 의도치 않게 발동한다.
- **어긋난 규칙 / UX**: `U4` (사용자 배정 가능 키와 모드 고정 조합 키의 충돌)
- **고치는 방향**: `Ctrl` 조합 입력 중에는 `Ctrl`에 배정된 단독 기능 키가 함께 실행되지 않도록 처리하거나, `RTC-S15` 조작 안내에 `Ctrl은 대형 추가 선택에 고정되어 키 배정 시 겹침`을 명시한다.

### A-11 [중] 전투 직전 메뉴(`menu_ip_prebattle`)에 조우 메뉴로 되돌아가는 선택지가 없음
- **화면 ID / 캡처**: `RTC-S18`, `RTC-S19` (**해당 화면 캡처 없음**, [UX_FLOWS.md](work/UX_FLOWS.md#L20) 흐름 근거; 진입 직전 화면 [RTC_T2_encounter_menu_dread_legion.png](shots/RTC_T2_encounter_menu_dread_legion.png) 대조)
- **화면 안 위치**: 조우 메뉴(`적을 향해 돌격한다.` 선택) 다음 단계인 전투 직전 메뉴 선택지 목록 (화면 모양 자체는 캡처 없음)
- **본 그대로 (흐름 자료 근거)**: [UX_FLOWS.md](work/UX_FLOWS.md#L20)에 따르면 전장 지휘가 켜져 있을 때 조우 메뉴([RTC_T2_encounter_menu_dread_legion.png](shots/RTC_T2_encounter_menu_dread_legion.png))의 `적을 향해 돌격한다.`를 누르면 전투 직전 메뉴(`menu_ip_prebattle`, 2~9개 선택지)로 넘어가지만, **조우 메뉴로 돌아가는 선택지가 없다**. 실수로 공격을 눌렀거나 전투 계획을 확인한 뒤 후퇴·대화를 택하려 해도 전투에 들어갈 수밖에 없다.
- **어긋난 규칙 / UX**: `U1` (들어온 곳으로 되돌아가는 길 부재)
- **고치는 방향**: `menu_ip_prebattle` 맨 아래에 들어온 조우·참전 메뉴로 돌아가는 `뒤로 돌아간다.` 선택지를 추가한다.

### A-12 [중] 병사 AI `물러나기 시작 거리`를 `근접 전환 거리 + 2 m`보다 작게 입력해도 화면 값은 그대로 남고 전투에서만 알림 없이 보정됨
- **화면 ID / 캡처**: `SAI-S01`, `SAI-S02` (**설정 화면 캡처 없음**, [UX_FLOWS.md](work/UX_FLOWS.md#L158) 및 [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L262) `SAI-G15` 근거; 해당 전투 결과 [SAI-G15_T2_field_10_4_0_result.png](shots/SAI-G15_T2_field_10_4_0_result.png))
- **화면 안 위치**: `prsnt_sai_settings` 수치 입력칸(`근접 무기로 바꾸는 거리`, `물러나기 시작하는 거리` — 설정 화면 캡처 없음)
- **본 그대로 (흐름·관찰 근거)**: [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L262)에서 수치를 `10·4·0`으로 입력했을 때 화면에는 `10·4·0`이 그대로 표시되었으나, [UX_FLOWS.md](work/UX_FLOWS.md#L158)에 따르면 전투 시작 시 실제 적용 값만 알림 없이 `근접 전환 거리 + 2 m`(`12 m`)로 올려 쓴다. 화면에 적힌 값(`4 m`)과 실제 동작 값(`12 m`)이 서로 다른데도 사용자에게 아무 안내가 없다.
- **어긋난 규칙 / UX**: `U2` (유효하지 않은 조합 입력 시 까닭 안내 없음), `U3` (실제 적용 값이 화면에서 읽히지 않음)
- **고치는 방향**: 설정 화면에서 값이 제약(`근접 전환 거리 + 2 m` 이상)보다 작으면 입력 즉시 하한으로 보정해 화면에 반영하고, 해당 조건을 안내 문구로 알린다.

### A-13 [하] 배치 화면 위쪽 초록 안내 줄(`배치 중: ...`)이 `전투 시작 (Enter)` 버튼과 가로 중심이 어긋남
- **화면 ID / 캡처**: `RTC-S03`
  - [RTC-G26_T2_deploy_speed_125_night.png](shots/RTC-G26_T2_deploy_speed_125_night.png), [RTC-G34_G38_T1_night_deploy_long_keys_1000m.png](shots/RTC-G34_G38_T1_night_deploy_long_keys_1000m.png), [RTC-G34_T1_day_hints_deploy.png](shots/RTC-G34_T1_day_hints_deploy.png), [RTC-S11_T1_four_selected.png](shots/RTC-S11_T1_four_selected.png)
- **화면 안 위치**: 상단 초록 안내 줄 (`x ≈ 265~1300 px`, `y ≈ 58~78 px`) vs `전투 시작 (Enter)` 버튼 (`x ≈ 825~1095 px`, `y ≈ 108~165 px`)
- **본 그대로 (직접 관찰)**: `전투 시작 (Enter)` 버튼은 화면 정가운데(`x ≈ 960 px`)에 놓여 있으나, 바로 위의 초록 안내 줄(`배치 중: 대형을 고르고 시작 자리에서 1000 m 안을 클릭하면 옮깁니다 (끌면 그 방향이 앞)`)은 중심이 `x ≈ 782 px` 부근으로 약 180 px 왼쪽에 치우쳐 있다. 오른쪽 위 작은 지도(`x ≈ 1630 px` 이후)와도 충분한 여유가 있어 왼쪽으로 밀지 않아도 겹치지 않는데 버튼과 중심선이 어긋나 비뚤어져 보인다.
- **어긋난 규칙 / UX**: [RULES2.md](work/RULES2.md#L53) 3절 (정렬 및 여백 쏠림)
- **고치는 방향**: 초록 배치 안내 줄의 중심 x 좌표를 `전투 시작` 버튼과 같은 화면 가운데(x 500)로 맞춘다.

### A-14 [하] 조작 설정 화면(`RTC-S23`)에서 긴 전장 지휘 항목명 2줄의 글자 크기가 줄어 들쭉날쭉하고 `켜기와 끄기`·`켜고 끄기` 용어가 엇갈림
- **화면 ID / 캡처**: `RTC-S23`
  - [RTC-S23_T1_keys_before_a.png](shots/RTC-S23_T1_keys_before_a.png), [RTC-S23_T1_keys_before_b.png](shots/RTC-S23_T1_keys_before_b.png), [RTC-S23_T1_keys_restored.png](shots/RTC-S23_T1_keys_restored.png)
- **화면 안 위치**: 왼쪽 항목 이름 열 (`x ≈ 80~420 px`; `켜기와 끄기` `y ≈ 262 px`, `수동 일제 사격 켜고 끄기` `y ≈ 715 px`, `자동 일제 사격 켜고 끄기` `y ≈ 810 px`)
- **본 그대로 (직접 관찰)**:
  1. `전장 지휘: 수동 일제 사격 켜고 끄기`, `전장 지휘: 자동 일제 사격 켜고 끄기` 두 줄은 문구가 길어 엔진이 글자 크기를 눈에 띄게 줄여 그렸으며, 위아래 항목(`전장 지휘: 처음 이동 속도`, `전장 지휘: 일제 사격 발사`)과 글자 크기가 들쭉날쭉하다(`전장 지휘: 배치 끝내고 전투 시작`도 약간 좁혀짐).
  2. 같은 `전장 지휘:` 항목 목록 안에서 1번째 줄은 `켜기와 끄기`, 16·18번째 줄은 `켜고 끄기`로 같은 뜻의 표현이 다르다.
- **어긋난 규칙 / UX**: `R11` (같은 뜻 용어 불일치), [RULES2.md](work/RULES2.md#L53) 3절 (글자 크기 들쭉날쭉)
- **고치는 방향**: 항목명을 `전장 지휘: 수동 일제 사격`, `전장 지휘: 자동 일제 사격`처럼 줄여 글자 축소를 없애고, 켜기·끄기 표현을 하나로 통일한다.

### A-15 [하] 전장 지휘 설정 화면(`RTC-S15`)의 문구·문장 부호 다듬기 부족 (`,:` 연접, 주어 모호, 용어 미세 불일치)
- **화면 ID / 캡처**: `RTC-S15` (`prsnt_rtc_settings`)
  - [RTC-S15_T1_long_keys_1000m.png](shots/RTC-S15_T1_long_keys_1000m.png) (대조: [RTC-S23_T1_keys_before_a.png](shots/RTC-S23_T1_keys_before_a.png), [RTC-S23_T1_keys_before_b.png](shots/RTC-S23_T1_keys_before_b.png))
- **화면 안 위치**: 첫째 카드 셋째 줄 (`x ≈ 180~1090 px`, `y ≈ 238~258 px`) 및 둘째 카드 9번째 줄 끝 (`x ≈ 1380~1585 px`, `y ≈ 648~670 px`)
- **본 그대로 (직접 관찰)**:
  1. 둘째 카드 9번째 줄 끝이 `,: 자동 일제 사격`으로 쉼표 바로 뒤에 콜론이 붙어 문장 부호 오탈자처럼 보인다.
  2. 첫째 카드 안내 `끄면 전투에 아무것도 더하지 않습니다.`는 바로 위에 체크 상자가 두 개(`전장 지휘 사용`, `화면 표식`) 나란히 있어 무엇을 끄는 경우인지 주어가 빠져 모호하다.
  3. 기능 이름이 조작 설정(`RTC-S23`: `처음 이동 속도`, `왼쪽으로 돌기`/`오른쪽으로 돌기`)과 설정 화면(`RTC-S15`: `처음 속도`, `좌우로 돌기`), 전투 힌트(`처음`, `회전`) 사이에서 조금씩 다르다.
- **어긋난 규칙 / UX**: `R11`, [RULES2.md](work/RULES2.md#L56) 3절 (문구·문장 부호)
- **고치는 방향**: 쉼표 키는 `쉼표(,): 자동 일제 사격`처럼 풀어 쓰고, 첫째 카드 안내는 `전장 지휘 사용을 끄면...`으로 주어를 분명히 하며 기능 용어를 통일한다.

### A-16 [하] 전투 힌트 줄의 셋째 줄 과도한 빈칸, 두 단어 영문 키 사이 구분자 부재, `, 자동` 시인성 약화
- **화면 ID / 캡처**: `RTC-S01`, `RTC-S03`, `RTC-S11`
  - [RTC-G20_T2_maras_siege_day_f10_ladders.png](shots/RTC-G20_T2_maras_siege_day_f10_ladders.png), [RTC-G26_T2_deploy_speed_125_night.png](shots/RTC-G26_T2_deploy_speed_125_night.png), [RTC-G34_G38_T1_night_deploy_long_keys_1000m.png](shots/RTC-G34_G38_T1_night_deploy_long_keys_1000m.png), [RTC-G34_T1_day_hints.png](shots/RTC-G34_T1_day_hints.png), [RTC-S11_T1_four_selected.png](shots/RTC-S11_T1_four_selected.png) 등 F10 켬 캡처 전반
- **화면 안 위치**: 위쪽 넷째 힌트 줄 (`y ≈ 25~45 px`) 및 아래쪽 힌트 첫째·셋째 줄 (`y ≈ 890~972 px`)
- **본 그대로 (직접 관찰)**:
  1. 아래 셋째 줄에서 `고른 대형: 전체` (또는 `고른 대형: 1 2 3 4`)와 `(몸은 숨기고 대역이 싸웁니다)` 사이에 약 70~80 px의 지나치게 넓은 빈 구멍이 벌어져 있다.
  2. 두 단어 영문 키 쌍(`Left Arrow Right Arrow 회전`, `휠 Page Up Page Down 높이`, `Up Arrow Down Arrow 속도`)이 `/` 같은 구분자 없이 띄어쓰기 한 칸으로만 붙어 있어 키 경계를 한눈에 끊어 읽기 어렵다.
  3. 위쪽 줄 끝 `, 자동`은 쉼표 문자 하나가 아주 작게 표시되어 공백 뒤에 `자동`만 뜬 것처럼 보인다.
- **어긋난 규칙 / UX**: [RULES2.md](work/RULES2.md#L53) 3절 (간격·문구), `U4`
- **고치는 방향**: 셋째 줄 공백을 2~3칸 수준으로 줄이고, 키 쌍은 `Left Arrow/Right Arrow`처럼 `/`로 구분하며 쉼표 키는 `[,]` 또는 `쉼표`로 알아보기 쉽게 표기한다.

### A-17 [하] 자체 모드가 수정한 들판 조우 메뉴(`menu_simple_encounter`) 문구에 조사 병기 `와(과)`가 남아 있음
- **화면 ID / 캡처**: `RTC-S21`, `MISC-S06` (`menu_simple_encounter`)
  - [RTC_T2_encounter_menu_dread_legion.png](shots/RTC_T2_encounter_menu_dread_legion.png)
- **화면 안 위치**: 화면 왼쪽 위 본문 첫 줄 (`x ≈ 45~1225 px`, `y ≈ 78~132 px`)
- **본 그대로 (직접 관찰)**: 자체 모드가 아군·적군 수 자리 바뀜을 고쳐 둔 들판 조우 메뉴([SCREENS.md](work/SCREENS.md#L226) `MISC-S06`, `port_features.py:173~176`) 본문에 `당신은 공포의 군단와(과) 마주쳤습니다. 아군 695명이 적군 800명과 맞서 싸웁니다.`가 표시된다. 병력 수 자리는 정상이나 `공포의 군단와(과)`에 조사 병기 `와(과)`가 남아 있다.
- **어긋난 규칙 / UX**: 조사 병기 (`와(과)`), [RULES2.md](work/RULES2.md#L56) 3절
- **고치는 방향**: `당신은 {s1} 부대와 마주쳤습니다.`처럼 받침에 관계없는 자연스러운 문장으로 고쳐 `와(과)` 병기를 없앤다.

### A-18 [하] 고른 대형이 없을 때 대형 버튼(`1열`~`5열`, `밀집`, `산개`)과 돌격(`V`)·정지(`B`)가 실패 사유를 알리지 않음
- **화면 ID / 캡처**: `RTC-S09` (**해당 화면 캡처 없음**, [UX_FLOWS.md](work/UX_FLOWS.md#L32-L39) 흐름 근거)
- **화면 안 위치**: 자유 카메라 오른쪽 대형 버튼 7개 및 `V`·`B` 명령 알림 (`RTC-S09` 캡처 없음)
- **본 그대로 (흐름 자료 근거)**: [UX_FLOWS.md](work/UX_FLOWS.md#L33)에 따르면 고른 대형이 0개일 때 일제 사격 키(`N`·`M`·`,`)를 누르면 `전장 지휘: 고른 대형이 없습니다.`가 뜨지만, 같은 상황에서 `V`(돌격)·`B`(정지)나 오른쪽 대형 버튼(`1열`~`5열`, `밀집`, `산개`)을 누를 때는 실패 안내 문구가 따로 없다([UX_FLOWS.md](work/UX_FLOWS.md#L32), [39행](work/UX_FLOWS.md#L39)).
- **어긋난 규칙 / UX**: `U2` (실패 시 까닭 미표시), `U5` (같은 모드 안 일제 사격과 명령 버튼의 실패 알림 불일치)
- **고치는 방향**: 고른 대형이 없을 때 대형 버튼과 `V`·`B` 키도 일제 사격과 동일하게 `전장 지휘: 고른 대형이 없습니다.` 알림을 띄운다.

---

## 3. 엔진·원본 모듈(바탕 모듈) 화면 관찰 (자체 모드 결함과 구분)

아래 항목은 이번 34장 캡처에서 직접 확인했으나, 자체 모드(RTC·SAI)가 아니라 게임 엔진 본체나 원본/바탕 모듈(PoP 3.9.5·pandol 한글화) 영역으로 판단되어 자체 모드 결함 집계에서 분리했다.

1. **전투 승리 알림의 `<TAB>` 키 이름 누락 (바탕 모듈 pandol 번역)**
   - 캡처: [RTC-G20_T2_siege_won_f10_on_victory_line.png](shots/RTC-G20_T2_siege_won_f10_on_victory_line.png), [SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png](shots/SAI-G10_T2_maras_siege_won_f10_health_bar_empty.png) (왼쪽 아래 `  을 누르면 전장에서 떠납니다...`).
   - [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L258) 확인: 바탕 모듈 번역 문자열에 `<TAB>`이 적혀 엔진이 태그로 삼킨 현상.
2. **전투 처치 알림의 조사 병기(`은(는)`) 및 전투 결과 화면 `아군 사상자` 중복 표기 (바탕 모듈 pandol 번역)**
   - 캡처: 다수 전투 캡처의 `…은(는) …에 의해 죽었습니다!/기절했습니다!`, [SAI-G15_T2_field_10_4_0_result.png](shots/SAI-G15_T2_field_10_4_0_result.png)의 `[아군 사상자]` 아래 `아군 사상자: 없음`(동맹군 사상자 칸의 중복 번역으로 보임).
3. **병과 이름 영어 표기 (`Infantry`, `Archers`, `Cavalry`) (엔진/원본 모듈 기본 병과명)**
   - 캡처: 원본 Backspace 명령 패널([SAI-G10_T2_maras_siege_start_order_panel_hold.png](shots/SAI-G10_T2_maras_siege_start_order_panel_hold.png), [SAI-G11_T2_ai_all_off_siege_start_order_panel_hold.png](shots/SAI-G11_T2_ai_all_off_siege_start_order_panel_hold.png), [SAI-G11_T2_rtc_off_siege_start_order_panel_hold.png](shots/SAI-G11_T2_rtc_off_siege_start_order_panel_hold.png)) 및 RTC 대형 이름표 전반.
4. **1인칭 시점 근접 아군의 원형 문장(전투 표식) 과도 확대 (엔진 기본 표시)**
   - 캡처: [SAI-G10_T2_maras_siege_start_order_panel_hold.png](shots/SAI-G10_T2_maras_siege_start_order_panel_hold.png), [SAI-G11_T2_ai_all_off_siege_start_order_panel_hold.png](shots/SAI-G11_T2_ai_all_off_siege_start_order_panel_hold.png), [SAI-G11_T2_rtc_off_siege_start_order_panel_hold.png](shots/SAI-G11_T2_rtc_off_siege_start_order_panel_hold.png)에서 바로 앞 아군의 원형 문장이 크게 확대되어 명령 패널 일부를 가림.
5. **승리 사상자 스크롤 상자 하단 줄 세로 반 잘림 (엔진 기본 메뉴 스크롤 박스)**
   - 캡처: [SAI-G10_T2_siege_victory_casualties.png](shots/SAI-G10_T2_siege_victory_casualties.png), [SAI-G15_T2_field_10_4_0_result.png](shots/SAI-G15_T2_field_10_4_0_result.png).

---

## 4. 참고 (취향·보조 개선·미확정 관찰)

1. **카메라 이동 속도(%) 상시 표시 부재 (`RTC-G26`)**: [RTC-G26_T2_deploy_speed_125_night.png](shots/RTC-G26_T2_deploy_speed_125_night.png)처럼 카메라 속도를 125%로 바꾸고 세이브 전역 변수로 유지되더라도, 일시 알림이 사라진 뒤에는 현재 속도(%)가 화면에 남지 않는다. 다만 전투 HUD가 이미 빽빽하므로 상시 표기는 100%가 아닐 때만 짧게 붙이는 정도가 적당하다.
2. **대형 이름표의 숫자·영어 나열 가독성**: `1 Infantry 12`, `3 Cavalry 41`처럼 번호·영어 병과명·인원이 구분 기호 없이 한 줄로 이어져 있으며(특히 `Unnamed 1` 같은 병과는 `7 Unnamed 1 1`처럼 숫자가 연달아 붙음, [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L110)), `[1] Infantry (12)`처럼 괄호로 구분하면 가독성이 좋아진다.
3. **마라스 성 성벽 위 아군 일시 뭉침 (원인 미확정)**: [SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png](shots/SAI-G10_T2_maras_siege_day_allies_bunched_wall_top.png)에서 성벽 위 왼쪽 탑 앞에 아군 30여 명이 1분 넘게 머문 현상([G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L271))은 병사 AI를 끈 동일 낮 마라스 성 대조 캡처가 없어 원본 공성 경로/증원 대기인지 SAI 영향인지 판정할 수 없다.

---

## 5. 검수 요약 표

| 항목 | 내용 |
| --- | --- |
| **본 캡처 수** | **34장** (`shots/` PNG 전부 확인) |
| **총 지적 수 (상 / 중 / 하)** | **18건** — **상 2건** (A-01, A-02) / **중 10건** (A-03~A-12) / **하 6건** (A-13~A-18) |
| **규칙·UX 관점별 지적 수** *(1건이 여러 항목에 걸친 경우 중복 집계)* | `R4`: **3건**(A-02, A-03, A-09) · `R5`: **1건**(A-09) · `R11`: **2건**(A-14, A-15) · `R16`: **2건**(A-01, A-09) · `R21`: **1건**(A-06) <br> `U1`: **1건**(A-11) · `U2`: **2건**(A-12, A-18) · `U3`: **7건**(A-02, A-03, A-04, A-05, A-07, A-08, A-12) · `U4`: **4건**(A-05, A-07, A-10, A-16) · `U5`: **3건**(A-06, A-07, A-18) · `U6`: **3건**(A-05, A-07, A-08) <br> `기타 화면·문구(정렬·글자 크기·간격·조사 병기)`: **5건**(A-13, A-14, A-15, A-16, A-17) <br> *(그 밖의 규칙 `R1~R3`, `R6~R10`, `R12~R15`, `R17~R20`, `R22~R23`: 캡처 범위 내 0건)* |
| **가장 중요한 지적 5건** | 1. **A-01 [상]** `RTC-S01`·`RTC-S25` — 위쪽 넷째 전투 힌트 줄이 밝은 하늘·구름 위에서 배경에 묻혀 읽히지 않음 (`R16`) <br> 2. **A-02 [상]** `RTC-S06` — 전투 중 대형 이름표끼리 서로 포개져 대형 이름과 인원수를 읽을 수 없음 (`R4`, `U3`) <br> 3. **A-03 [중]** `RTC-S01` — F10 진입 직전 조준하던 원본 병사 이름표가 화면 한가운데에 전투 끝까지 고정되어 시야를 가림 (`R4`, `U3`) <br> 4. **A-04 [중]** `RTC-S01`·`RTC-S13` — 자유 카메라 중 플레이어 체력 막대가 0으로 비었는데도 자유 카메라와 `(몸은 숨기고 대역이 싸웁니다)` 표시가 유지되어 상태와 경고가 모순됨 (`U3`) <br> 5. **A-05 [중]** `RTC-S24` — 배치 중 F10으로 자유 카메라를 끄면 배치 대기 상태와 전투 시작 키(`Enter`) 안내가 완전히 사라져 전투가 멈춘 것처럼 보임 (`U3`, `U4`, `U6`) |
