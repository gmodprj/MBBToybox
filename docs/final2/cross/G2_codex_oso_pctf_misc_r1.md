# G2 묶음 C 화면·UX 검수 보고서

## 결론

제공된 캡처 44장을 모두 확인했다. 지적은 총 12건이며, 상 2건·중 7건·하 3건이다.

가장 심각한 문제는 병종 공방의 5자리 숫자 입력값이 앞자리부터 잘리는 현상과, 목표 레벨 63이 현재 레벨 1979로 반영된 상태다. 둘 다 사용자가 실제 적용값을 잘못 판단하거나 병종 데이터를 크게 훼손할 수 있다.

중요한 검수 한계가 있다. 터미널 사용 금지 조건을 지켰으며, 현재 제공된 도구에는 작업 폴더의 Markdown을 직접 읽는 기능이 없어 `SCREENS.md`, `RULES2.md`, `UX_FLOWS.md`, `G2_FLOW_OBS.md`를 열지 못했다. 따라서 R1~R23 번호를 임의로 붙이지 않았고, 아래 판정은 캡처에서 직접 확인되는 증거와 파일명으로 확인되는 흐름만 사용했다. 이 보고서는 화면 판독 검수로는 완결되어 있으나 R1~R23 대조 검수는 미완이다.

## 지적 사항

### C-01 [상] 5자리 숫자 입력값의 선두 자리가 보이지 않음

- 화면·캡처:
  - PCTF2-G08 — `PCTF2-G08_T1_level63_becomes_1979.jpg`
  - PCTF2-S13 — `PCTF2-S13_T1_exp_cut_5000.jpg`
  - PCTF2-S14 — `PCTF2-S14_T1_cost_cut_0000.jpg`
- 위치: 병종 편집 화면 오른쪽 중앙 숫자 입력칸, 약 x=1200~1300, y=530~680.
- 직접 관찰:
  - 승급 비용의 비교값은 `처음 값 10000`인데 입력칸에는 `0000`만 보인다.
  - 승급 경험치의 비교값은 `처음 값 15000`인데 입력칸에는 `5000`만 보인다.
  - 같은 칸에서 `8000`, `5000` 같은 4자리 수는 정상적으로 보인다.
- 어긋남: 내용 읽기·숫자 입력값 잘림. 실제 적용값을 사용자가 확인할 수 없다.
- 고치는 방향: 입력칸을 5자리 이상 표시할 폭으로 넓히고, 최대 허용 자릿수로 경계값 표시를 점검한다.

### C-02 [상] 목표 레벨 63과 현재 레벨 1979가 서로 모순됨

- 화면·캡처:
  - PCTF2-G08 — `PCTF2-G08_T1_level63_becomes_1979.jpg`
  - PCTF2-S14 — `PCTF2-S14_T1_cost_cut_0000.jpg`
- 위치: 왼쪽 위 현재 병종 정보 및 오른쪽 아래 레벨 입력부.
- 직접 관찰:
  - 화면 왼쪽 위와 항목명에는 `레벨 1979`, `레벨(지금 1979)`가 표시된다.
  - 바로 옆 레벨 입력칸에는 `63`이 표시된다.
- 추정: 파일명과 화면 상태를 함께 보면 레벨 63 적용 동작이 1979로 계산된 것으로 보인다. 캡처만으로 내부 계산 원인은 확정할 수 없다.
- 어긋남: 표시값과 적용 결과의 일치, 고위험 데이터 변경 동작의 결과 확인.
- 고치는 방향: 레벨 입력을 목표 레벨과 증가량 중 하나로 명확히 정의하고, 계산·상한 검증 후 적용 전후 값을 함께 확인시킨다.

### C-03 [중] 설정 목록 마지막 행이 화면 아래에서 잘림

- 화면·캡처: MISC-S01 — `MISC-S01_T1_growth_exp_textbox.jpg`
- 위치: 설정 목록 아래쪽, 약 y=705 부근의 `관계 변화 %` 행.
- 직접 관찰: 행의 글자와 입력칸 하단이 콘텐츠 영역 경계에 걸려 반쯤 잘렸다. 현재 스크롤 위치에서는 항목 전체를 정상적으로 읽을 수 없다.
- 어긋남: 글자·값 잘림 및 스크롤 영역의 하단 여백.
- 고치는 방향: 마지막 표시 행 아래에 한 행 이상의 여백을 두거나, 클리핑 경계를 행 단위로 맞춘다.

### C-04 [중] 조우 문장의 조사와 병력 수 문법이 깨짐

- 화면·캡처: MISC-S06 — `MISC-S06_T1_encounter_counts.jpg`
- 위치: 화면 위쪽 조우 설명, 약 x=30~1240, y=75~130.
- 직접 관찰:
  - `알라리크 폰 브루하하하와(과)`처럼 조사 선택지가 그대로 노출된다.
  - `아군 634명의 적군 911명과 맞서 싸웁니다`로 표시되어, 아군 수와 적군 수의 관계가 문법적으로 잘못 연결된다.
- 어긋남: 조사 병기 및 병력 수 전달의 명확성.
- 고치는 방향: 받침 여부에 따라 `와/과`를 확정하고, `아군 634명이 적군 911명과…`처럼 양쪽 병력 수를 독립된 성분으로 출력한다.

### C-05 [중] 참전 선택 화면에 조사 선택지가 그대로 노출됨

- 화면·캡처: MISC-S07 — `MISC-S07_T2_join_battle_names.jpg`
- 위치:
  - 상단 사건 설명, 약 y=78~130.
  - 왼쪽 아래 주황색 알림, 약 x=35, y=850.
- 직접 관찰:
  - `이사벨의 부대(이)가`
  - `레가투스 시도니우스의 부대(을)를`
  - 하단 알림의 이름 뒤 `(는)`
  같은 대체 조사 표기가 최종 문장에 남아 있다.
- 어긋남: 조사 병기와 최종 사용자 문장의 완결성.
- 고치는 방향: 단어의 마지막 음절이나 고정 명사구에 맞춰 실제 조사 하나만 출력한다.

### C-06 [중] 중요한 결과 알림의 명암 대비가 약함

- 화면·캡처:
  - MISC-S07 — `MISC-S07_T2_join_battle_names.jpg`
  - OSO2-S04c — `OSO2-S04c_T2_cheat_apply_notice.jpg`
  - OSO2-S05d — `OSO2-S05d_T1_equipment_unchanged.jpg`
  - OSO2-S16b — `OSO2-S16b_T2_reopen_from_map.jpg`
  - X — `X_T1_warehouse_notice_faint.jpg`
  - X — `X_T2_equipment_unchanged_notice_faint.jpg`
  - X — `X_T2_stat_applied_notice_faint.jpg`
- 위치: 주로 왼쪽 아래, 약 x=35~600, y=850~895.
- 직접 관찰:
  - 주황색 또는 푸른색의 작은 알림이 무늬가 있는 밝은 양피지에 바로 놓인다.
  - 창고 판매액, 능력치 적용, 장비 미변경처럼 동작 결과를 확인하는 유일한 문구도 같은 약한 표현을 사용한다.
  - 창고 알림은 두 줄로 꺾이면서 더욱 눈에 띄지 않는다.
- 어긋남: 배경 위 글자 가독성 및 돈·장비·능력치 변경 결과 피드백.
- 고치는 방향: 어두운 반투명 배경판, 외곽선 또는 더 진한 색을 사용하고 결과 알림 영역을 고정한다.

### C-07 [중] 다른 화면을 거쳐 다시 연 화면에 이전 알림이 남음

- 화면·캡처:
  - 이전 상태: `OSO2-S05d_T1_equipment_unchanged.jpg`
  - 다시 연 상태: `OSO2-S16b_T2_reopen_from_map.jpg`
- 위치: 능력치 화면 왼쪽 아래.
- 직접 관찰: 지도에서 다시 연 것으로 이름 붙은 캡처에도 이전 장비 화면의 `신 기사단 기사 장비가 그대로입니다.` 알림이 계속 표시된다.
- 추정: 현재 화면에서 발생한 결과로 오인할 수 있는 범위까지 화면 전환 후 알림 수명이 유지되는 것으로 보인다.
- 어긋남: 들어가기·나오기 뒤 화면 상태와 결과 피드백의 귀속.
- 고치는 방향: 화면을 닫거나 새로 진입할 때 이전 화면 전용 알림을 지우거나, 발생 출처와 시간을 명확히 표시한다.

### C-08 [중] 본부 화면의 기사단장 값이 비어 있음

- 화면·캡처: OSO2-S10 — `OSO2-S10_T1_hq_phoenix.jpg`
- 위치: 왼쪽 위, 약 x=140, y=115.
- 직접 관찰: `불사조 기사단 기사단장:` 뒤에 이름이나 `없음` 같은 상태값이 전혀 없다.
- 어긋남: 빈 상태 표현 및 핵심 본부 정보의 완결성.
- 고치는 방향: 실제 기사단장 이름을 출력하고, 값이 없으면 `없음`이나 `미임명`을 명시한다.

### C-09 [중] 전투 후 부대 창에 완전히 같은 승급 버튼이 두 개 생김

- 화면·캡처:
  - 비교 기준: `PCTF2-G01_T1_garrison_exchange_one_upgrade_button.jpg`
  - 중복 상태:
    - `PCTF2-G01x_T1_postbattle_party_window_two_upgrade_buttons.jpg`
    - `PCTF2-S05_T1_postbattle_window.jpg`
- 위치: 화면 중앙, 약 x=700~1220, y=580~670.
- 직접 관찰: 전투 후 화면에는 `불사조 처형자(으)로 승급(600 디나르)` 버튼이 같은 문구와 같은 비용으로 연속 두 개 표시된다. 일반 교환 화면에는 하나만 표시된다.
- 어긋남: 같은 종류 동작의 중복과 선택지 구분.
- 고치는 방향: 목적 병종과 비용이 같은 승급 경로는 하나로 합치거나, 서로 다른 경로라면 차이를 버튼 문구에 명시한다.

### C-10 [하] 병과 이름 `Infantry`가 영어로 남음

- 화면·캡처:
  - `PCTF2-G01_T1_garrison_exchange_one_upgrade_button.jpg`
  - `PCTF2-G01x_T1_postbattle_party_window_two_upgrade_buttons.jpg`
  - `PCTF2-S01_T1_exchange_one_button.jpg`
  - `PCTF2-S04_T1_stack_moved_to_garrison.jpg`
  - `PCTF2-S05_T1_postbattle_window.jpg`
- 위치: 화면 중앙의 `병과` 아래 버튼.
- 직접 관찰: 나머지 화면은 한국어인데 해당 값만 `Infantry`로 표시된다.
- 어긋남: 번역 일관성.
- 고치는 방향: 같은 화면의 용어 체계에 맞춰 `보병`으로 표시한다.

### C-11 [하] 승급 버튼에 `(으)로`가 그대로 표시됨

- 화면·캡처:
  - `PCTF2-G01_T1_garrison_exchange_one_upgrade_button.jpg`
  - `PCTF2-G01x_T1_postbattle_party_window_two_upgrade_buttons.jpg`
  - `PCTF2-S01_T1_exchange_one_button.jpg`
  - `PCTF2-S05_T1_postbattle_window.jpg`
- 위치: 화면 중앙 승급 버튼.
- 직접 관찰: `불사조 처형자(으)로 승급`이라고 표시된다.
- 어긋남: 조사 병기.
- 고치는 방향: 대상 병종명에 맞는 조사 하나를 선택해 `불사조 처형자로 승급`으로 출력한다.

### C-12 [하] 숫자 0과 영문 O가 혼용됨

- 화면·캡처:
  - OSO2-S06a — `OSO2-S06a_T1_cheat_screen.jpg`
  - OSO2-S06b — `OSO2-S06b_T1_cheat_screen_buttons.jpg`
- 위치: `군사 지휘` 영역의 두 번째 치트 설명, 약 x=230, y=530.
- 직접 관찰: 설명 끝이 `군대 유지비 O`로 표시된다. 문맥상 숫자 0을 뜻하지만 영문 대문자 O처럼 보인다.
- 어긋남: 숫자·문자 표기의 명확성.
- 고치는 방향: 명시적으로 `군대 유지비 0` 또는 `군대 유지비 없음`으로 쓴다.

## 참고 — 지적 수에 포함하지 않음

- `MISC-S05_T1_supply_wagon_tooltip.jpg`: 툴팁이 화면 왼쪽 끝에 붙고 아이템 격자를 크게 가리지만, 형태가 Warband 원본 아이템 툴팁에 가까워 자체 모드 결함으로 확정하지 않았다.
- `T1_map_fortress.jpg`: `불사조 요새`의 큰 붉은 지도 라벨이 건물과 방향 표시를 가리지만, 월드맵 라벨 확대·색상은 게임 본체 동작의 영향일 수 있어 참고로만 남긴다.

## 캡처 확인 목록

지적이 확인된 캡처:

- `MISC-S01_T1_growth_exp_textbox.jpg` → C-03
- `MISC-S06_T1_encounter_counts.jpg` → C-04
- `MISC-S07_T2_join_battle_names.jpg` → C-05, C-06
- `OSO2-S04c_T2_cheat_apply_notice.jpg` → C-06
- `OSO2-S05d_T1_equipment_unchanged.jpg` → C-06, C-07의 이전 상태
- `OSO2-S06a_T1_cheat_screen.jpg` → C-12
- `OSO2-S06b_T1_cheat_screen_buttons.jpg` → C-12
- `OSO2-S10_T1_hq_phoenix.jpg` → C-08
- `OSO2-S16b_T2_reopen_from_map.jpg` → C-06, C-07
- `PCTF2-G01_T1_garrison_exchange_one_upgrade_button.jpg` → C-09 비교, C-10, C-11
- `PCTF2-G01x_T1_postbattle_party_window_two_upgrade_buttons.jpg` → C-09, C-10, C-11
- `PCTF2-G08_T1_level63_becomes_1979.jpg` → C-01, C-02
- `PCTF2-S01_T1_exchange_one_button.jpg` → C-10, C-11
- `PCTF2-S04_T1_stack_moved_to_garrison.jpg` → C-10
- `PCTF2-S05_T1_postbattle_window.jpg` → C-09, C-10, C-11
- `PCTF2-S13_T1_exp_cut_5000.jpg` → C-01
- `PCTF2-S14_T1_cost_cut_0000.jpg` → C-01, C-02
- `X_T1_warehouse_notice_faint.jpg` → C-06
- `X_T2_equipment_unchanged_notice_faint.jpg` → C-06
- `X_T2_stat_applied_notice_faint.jpg` → C-06

참고로만 분류한 캡처:

- `MISC-S05_T1_supply_wagon_tooltip.jpg`
- `T1_map_fortress.jpg`

새 지적이 없었던 캡처:

- `MISC-S02_T1_food_percent.jpg`
- `OSO2-G37_T1_cheat_stat_branch_civil.jpg`
- `OSO2-S01a_T1_no_chapter.jpg`
- `OSO2-S04a_T1_cheat_stat_screen.jpg`
- `OSO2-S05a_T1_equipment_screen.jpg`
- `OSO2-S07a_T1_page16.jpg`
- `OSO2-S07b_T1_page14_cost.jpg`
- `OSO2-S07c_T1_page19_last.jpg`
- `OSO2-S08b_T1_ei_repeat_on.jpg`
- `OSO2-S09b_S09d_T1_ei_repeat_on_full.jpg`
- `OSO2-S09d_T1_warehouse_full_line.jpg`
- `OSO2-S09e_T1_confirm_repeat_on.jpg`
- `OSO2-S11_T1_recruit_noble.jpg`
- `OSO2-S12_T1_promote_noble.jpg`
- `OSO2-S14_T1_report.jpg`
- `OSO2-S16a_T1_fort_menu.jpg`
- `OSO2-manage_T1_power.jpg`
- `OSO2-warehouse_T1_full.jpg`
- `PCTF2-S07_T1_sync_off.jpg`
- `PCTF2-S11_T1_confirm_load.jpg`
- `PCTF2-S12_T1_exp_4digits.jpg`
- `X_T1_pctf_exit_lands_action_menu.jpg`

| 최종 항목 | 결과 |
|---|---|
| 본 캡처 수 | 44장 |
| 지적 수 | 12건 — 상 2 / 중 7 / 하 3 |
| 판정축별 지적 수 | 입력값·텍스트 잘림 2, 값·동작 불일치 1, 조사·문장 3, 알림 대비 1, 화면 전환 상태 1, 빈 상태 1, 중복 동작 1, 번역 1, 문자 혼동 1 |
| R1~R23 번호별 수 | `RULES2.md`를 열 수 없어 산정 불가. 번호를 추정해 붙이지 않음 |
| 가장 중요한 5건 | C-01 5자리 입력 잘림, C-02 레벨 63/1979 불일치, C-03 설정 마지막 행 잘림, C-04 조우 병력 문장 오류, C-06 결과 알림 저대비 |