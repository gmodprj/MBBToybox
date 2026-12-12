# G2 2차 화면·UX 검수 보고서 — 묶음 D

- **검수 대상**: `shots/` PNG 38장 전체(고유 원본 35장; `OSO2-S09a/S09c/S09g`는 동일 사본 3장, `OSO2-S05c/S16a`는 동일 사본 2장)
- **대조 자료**: [RULES2.md](work/RULES2.md), [SCREENS.md](work/SCREENS.md), [UX_FLOWS.md](work/UX_FLOWS.md), [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md), [CAPTURE_MAP_R2.md](work/CAPTURE_MAP_R2.md), [FEATURES.md](context/FEATURES.md)
- **근거 구분**: 각 지적에 **캡처 직접 확인**과 **흐름 자료(`UX_FLOWS.md`·`G2_FLOW_OBS_R2.md`·`SCREENS.md`) 대조**를 명시하고, **엔진·원본 모듈 화면 요소** 및 **캡처 없음/불확실 상태**는 따로 구분했다.

---

## 1. 결함 지적 목록 (총 23건: 상 1 / 중 13 / 하 9)

### 등급: 상 (1건)

#### #1. [상] 원본 장비 화면 위 파란 알림 겹침 및 가독성 극심 저하
- **화면 ID / 캡처**: `OSO2-S05b` / [OSO2-S05b_T1_cheat_shop_open_pending_finished.png](shots/OSO2-S05b_T1_cheat_shop_open_pending_finished.png)
- **위치**: 왼쪽 아래(`x ≈ 38~665px, y ≈ 860~885px`), 왼쪽 병사 모델 다리와 방어력 상자 하단 나무 테두리 위
- **본 그대로 (캡처 직접 확인)**: 치트 장비 창이 열리면서 출력된 파란 알림 `진행 중이던 TestKnight 장비 교체를 바로 끝냈습니다.`가 왼쪽 병사 인형과 방어력 정보 상자(`머리 방어력`~`장비 무게: 19.0`)의 어두운 갈색 테두리 위에 그대로 겹쳐 그려진다. 어두운 나무 벽과 갈색 상자 테두리 위에 어두운 채도의 파란 글자가 얹혀 실플레이 중 짧은 노출 시간 안에 내용을 읽기 어렵다. *(엔진·원본 모듈의 장비 창이므로 알림 출력 좌표 자체는 엔진 고정이나, 알림 글자색과 출력 시점은 모드 제어 범위)*
- **어긋난 규칙 / UX**: **R4**, **U3**, 가독성(어두운 배경 위 짙은 파랑)
- **고치는 방향**: 원본 장비 창 진입 시 알림 글자색을 흰색·밝은 노랑 등 고대비 색으로 바꾸거나, 장비 창을 열기 직전·복귀 화면에 표시한다.

---

### 등급: 중 (13건)

#### #2. [중] 기사단 요새 설정에 `치트 사용` 체크 칸이 없고 `치트` 버튼이 상시 노출됨
- **화면 ID / 캡처**: `OSO2-S08a` / [OSO2-S08a_T1_ei_repeat_off.png](shots/OSO2-S08a_T1_ei_repeat_off.png)
- **위치**: 윗줄 체크 칸 오른쪽(`x ≈ 1000~1460px, y ≈ 220~255px`) 및 가운데 네 번째 버튼(`x ≈ 760~1160px, y ≈ 670~730px`)
- **본 그대로 (캡처 직접 확인 + `SCREENS.md`·`UX_FLOWS.md` 대조)**: `기사단 요새 설정` 윗줄 체크 칸은 `기사단 요새 기능 사용`과 `가져오기 횟수 제한 없음` 둘뿐이며 `치트 사용` 체크 칸이 없다. 아래 `치트`(`이 세이브 전용 치트와 퀘스트`) 버튼도 기본 숨김 조건 없이 항상 노출된다. `NFR-S13`(`SCREENS.md`·`UX_FLOWS.md`)이 윗줄 오른쪽 `치트 사용`(기본 끔)을 켰을 때만 `치트` 버튼을 보이는 방식과 어긋난다.
- **어긋난 규칙 / UX**: **R22**, **U5**
- **고치는 방향**: `기사단 요새 설정`에도 기본 꺼짐인 `치트 사용` 체크 칸을 두고, 켰을 때만 `치트` 버튼과 치트 화면이 열리도록 OSO·OMCS·NFR 방식을 맞춘다.

#### #3. [중] `영주 전령` 하단 `Esc: 닫기` 문구와 실제 Esc 동작(`외교로`) 불일치
- **화면 ID / 캡처**: `DPL-S16`, `DPL-S17` / [DPL-S16_T1_lord_list_no_selection.png](shots/DPL-S16_T1_lord_list_no_selection.png), [DPL-S17_T1_lord_selected_four_orders.png](shots/DPL-S17_T1_lord_selected_four_orders.png)
- **위치**: 하단 바 가운데(`x ≈ 910~1020px, y ≈ 930~960px`) 및 왼쪽(`외교로`)·오른쪽(`닫기`) 버튼
- **본 그대로 (캡처 직접 확인 + `UX_FLOWS.md` 대조)**: 하단 바에 왼쪽 `외교로` 버튼과 오른쪽 `닫기` 버튼이 함께 있고 가운데에 `Esc: 닫기`가 적혀 있다. 그러나 `UX_FLOWS.md`(DPL 4-1절)에 따르면 `닫기`는 화면을 완전히 닫고 모드 기능 메뉴로 돌아가는 반면, `Esc`는 `외교로`와 동일하게 외교 화면(`prsnt_dpl`)으로 돌아간다. 화면 문구만 보면 `Esc`가 `닫기` 버튼과 같은 동작이라고 오해하게 된다.
- **어긋난 규칙 / UX**: **R11**, **U1**, **U3**
- **고치는 방향**: 실제 Esc 동작에 맞춰 하단 안내를 `Esc: 외교로`로 고치거나 Esc 동작을 `닫기`와 일치시킨다.

#### #4. [중] `영주 전령` 목록 줄 버튼 뒤에 어두운 바탕판(흑갈색) 누락
- **화면 ID / 캡처**: `DPL-S16`, `DPL-S17` / [DPL-S16_T1_lord_list_no_selection.png](shots/DPL-S16_T1_lord_list_no_selection.png), [DPL-S17_T1_lord_selected_four_orders.png](shots/DPL-S17_T1_lord_selected_four_orders.png)
- **위치**: 카드 왼쪽 위 목록 줄 구역(`x ≈ 115~930px, y ≈ 170~220px`)
- **본 그대로 (캡처 직접 확인)**: 양 끝이 둥근 목록 줄 버튼(`영주 불사조 발레리우스  자유 행동`)이 흑갈색 바탕판 없이 밝은 양피지 카드 위에 그대로 놓여 있다. 같은 둥근 목록 줄 묶음 뒤에 흑갈색 바탕판을 깐 [OSO2-S09a_T1_ei_repeat_off_header.png](shots/OSO2-S09a_T1_ei_repeat_off_header.png)와 뚜렷하게 대비된다.
- **어긋난 규칙 / UX**: **R6**, **U5**
- **고치는 방향**: 영주 목록 줄 구역 뒤에 어두운 흑갈색 바탕판을 깔아 R6 및 다른 목록 화면과 맞춘다.

#### #5. [중] `영주 전령` 명령 버튼 4개의 글자 크기 불균형 및 구역 연결 약함
- **화면 ID / 캡처**: `DPL-S17` / [DPL-S17_T1_lord_selected_four_orders.png](shots/DPL-S17_T1_lord_selected_four_orders.png)
- **위치**: 카드 오른쪽 아래 명령 버튼 줄(`x ≈ 725~1775px, y ≈ 825~880px`)
- **본 그대로 (캡처 직접 확인 + `SCREENS.md` 대조)**: 같은 폭의 버튼 4개 중 1·4번째(`거점 주변 순찰`, `가까운 거점으로`)는 글자가 버튼 폭에 눌려 2·3번째(`자유 행동`, `나를 따르라`)보다 눈에 띄게 작게 축소되어 그려진다. 또한 R5 알림 구역을 피해 오른쪽 아래에 배치되었으나 구역 제목이 없어 왼쪽 위의 고른 영주 줄과 시각적으로 동떨어져 보이고, 버튼 순서(`거점 주변 순찰`·`자유 행동`·`나를 따르라`·`가까운 거점으로`)도 `SCREENS.md`(`자유 행동` 시작)와 어긋난다.
- **어긋난 규칙 / UX**: **R12**(좁은 폭으로 인한 글자 축소 갈래) / 글자 크기 균일성, **U3**
- **고치는 방향**: 4개 명령 버튼의 폭을 넓히거나 문구 길이를 줄여 글자 크기를 맞추고, 위에 `고른 영주 명령:` 짧은 제목을 추가한다.

#### #6. [중] 중립 국가 병영(`NFR-S06`)의 고른 탭 `일반`이 테두리 없는 일반 검은 글자로 표시됨
- **화면 ID / 캡처**: `NFR-S06` *(파일명 `NFR-S16`, 실제 `바클레이 제국 병영`)* / [NFR-S16_T2_barracks_screen_after_menu_line.png](shots/NFR-S16_T2_barracks_screen_after_menu_line.png)
- **위치**: 상단 탭 줄 왼쪽 첫 칸(`x ≈ 340~415px, y ≈ 240~270px`)
- **본 그대로 (캡처 직접 확인)**: 등급 탭 4개 중 현재 고른 탭 `일반`이 게임 버튼 틀도, 붉은 글자도, 눌린 모양도 없이 일반 검은 글자만 양피지 위에 놓여 있고 나머지 셋(`상위`·`최상위`·`특수`)만 갈색 테두리 버튼이다. 오른쪽 버튼 묶음의 제목처럼 보여 현재 고른 탭인지 한눈에 구분되지 않으며, 고른 탭을 버튼+붉은 글자로 표시하는 OSO(`OSO2-S01d`·`S02c`)와도 방식이 다르다.
- **어긋난 규칙 / UX**: **R7**, **R1**, **U5**
- **고치는 방향**: 고른 탭도 게임 버튼 모양을 유지하고 붉은 글자(또는 눌린 모양)로 표시한다.

#### #7. [중] 중립 국가 병영(`NFR-S06`) 병종 줄 가격 `88`에 단위(`디나르`)·열 머리글 누락 및 활성 정보 저대비·영어 `Lv`
- **화면 ID / 캡처**: `NFR-S06` *(파일명 `NFR-S16`)* / [NFR-S16_T2_barracks_screen_after_menu_line.png](shots/NFR-S16_T2_barracks_screen_after_menu_line.png)
- **위치**: 병종 목록 첫 줄 가운데(`x ≈ 535~740px, y ≈ 310~335px`)
- **본 그대로 (캡처 직접 확인)**: 활성 모집 줄이 `바클레이 모험가   Lv 15  보병   88   [0]`으로 표시된다. `88` 뒤에 `디나르` 단위도, 목록 위에 열 머리글도 없어 처음 보는 사용자는 `88`이 1명당 모집비인지 다른 수치인지 즉시 알기 어렵다. 또한 모집 가능한 활성 줄인데도 `Lv 15 보병 88`이 잠긴 칸처럼 흐린 회색으로 그려져 대비가 낮고, 레벨 표기도 영어 약자 `Lv`로 남아 있다.
- **어긋난 규칙 / UX**: **R21**(돈 `n 디나르`·흐린 색 규칙), **R11**(영어 `Lv` 잔재), **U6**
- **고치는 방향**: `레벨 15 / 보병 / 88 디나르`처럼 한국어와 `디나르` 단위를 붙이거나 열 머리글을 추가하고, 활성 병종 줄의 글자색은 검정으로 통일한다.

#### #8. [중] 중립 국가 병영(`NFR-S06`)의 확인 없는 즉시 모집·숨겨진 타 탭 누적 수량 및 자리 0일 때 모순 알림
- **화면 ID / 캡처**: `NFR-S06` *(파일명 `NFR-S16`)* / [NFR-S16_T2_barracks_screen_after_menu_line.png](shots/NFR-S16_T2_barracks_screen_after_menu_line.png)
- **위치**: 하단 바 `모집 (0 디나르)` 버튼(`x ≈ 1015~1445px, y ≈ 915~975px`) 및 등급 탭 구역
- **본 그대로 (캡처 직접 확인 + `UX_FLOWS.md`·`G2_FLOW_OBS_R2.md` 대조)**: 화면에는 현재 탭의 수량 칸과 하단 합계 금액 버튼 `모집 (0 디나르)`만 보이고, 다른 탭에 입력해 둔 모집 인원을 확인하는 표시가 없다. `UX_FLOWS.md`(NFR 4-2절)·`G2_FLOW_OBS_R2.md`(161행)에 따르면 탭을 옮겨도 이전 탭 수량이 유지되며 `모집`을 누르면 확인 창 없이 돈과 주간 한도가 즉시 소모된다. 또한 `G2_FLOW_OBS_R2.md`(139행, 흐름 기록 확인)에 따르면 부대 남은 자리가 0명일 때 수량을 넣고 `모집`을 누르면 `부대 자리나 이번 주 한도가 모자라 일부만 모집합니다.`와 `모집할 병력을 고르십시오.` 두 줄이 동시에 떠 실패 까닭이 모순된다.
- **어긋난 규칙 / UX**: **U2**, **U3**
- **고치는 방향**: `모집` 클릭 시 탭별 총 모집 인원·비용 확인 창을 띄우거나 다른 탭 누적 인원을 화면에 함께 표시하고, 부대 남은 자리가 0명일 때는 `부대에 남은 자리가 없습니다.` 한 줄만 알린다.

#### #9. [중] 밝은 양피지 위 OSO2 왼쪽 아래 알림의 옅은 파랑·연분홍 가독성 저하 및 테두리 걸림
- **화면 ID / 캡처**: `OSO2-S01d`, `OSO2-S02b`, `OSO2-S02c`, `OSO2-S02d`, `OSO2-S03f`, `OSO2-S03i`, `OSO2-S03j`, `OSO2-S03k`, `OSO2-S05c`, `OSO2-S16a` / [OSO2-S01d_T1_equipment_change_pending.png](shots/OSO2-S01d_T1_equipment_change_pending.png), [OSO2-S02b_T1_rename_panel_empty_name.png](shots/OSO2-S02b_T1_rename_panel_empty_name.png), [OSO2-S02b_T1_rename_panel_21_chars.png](shots/OSO2-S02b_T1_rename_panel_21_chars.png), [OSO2-S02c_T1_rename_applied_tab_line.png](shots/OSO2-S02c_T1_rename_applied_tab_line.png), [OSO2-S02d_T1_rename_cancelled_tab.png](shots/OSO2-S02d_T1_rename_cancelled_tab.png), [OSO2-S03f_T1_free_cheat_applied.png](shots/OSO2-S03f_T1_free_cheat_applied.png), [OSO2-S03i_T1_apply_no_change_notice.png](shots/OSO2-S03i_T1_apply_no_change_notice.png), [OSO2-S03j_T1_lower_only_applied.png](shots/OSO2-S03j_T1_lower_only_applied.png), [OSO2-S03k_T1_before_reset.png](shots/OSO2-S03k_T1_before_reset.png), [OSO2-S05c_T1_back_to_cheat_stat_equipment_changed.png](shots/OSO2-S05c_T1_back_to_cheat_stat_equipment_changed.png), [OSO2-S16a_T1_stat_edit_reopened_after_equipment.png](shots/OSO2-S16a_T1_stat_edit_reopened_after_equipment.png)
- **위치**: 왼쪽 아래 알림 구역(`x ≈ 35~710px, y ≈ 840~895px`)
- **본 그대로 (캡처 직접 확인)**: 밝은 베이지 양피지 바탕 위에 성공·안내 알림(`개인 기사단 이름을 바꿨습니다.`, `바꾼 능력치가 없습니다.`, `TestKnight 장비를 바꿨습니다.` 등)이 옅은 연파랑으로, 오류 알림(`이름은 1~20자여야 합니다. 바꾸지 않았습니다.`)이 옅은 연분홍으로 그려져 대비가 크게 낮다(`OSO2-S03j`의 사라지는 윗줄은 거의 안 보임). 영문·숫자에만 어두운 외곽 잔상이 번지고 한글은 희미하며, `OSO2-S01d`의 두 줄 알림은 `장비 개선` 카드 아래쪽 테두리 선을 가로지른다. *(알림 첫 글자 `T`·`자`가 화면 왼쪽 검은 테두리에 닿는 위치 자체는 엔진 기본 알림 좌표이나, 밝은 양피지 위 글자색 지정과 카드 하단 높이는 모드 제어 범위)*
- **어긋난 규칙 / UX**: 가독성(양피지 위 옅은 색), **U3**, **R4**(카드 하단 선 교차)
- **고치는 방향**: 양피지 화면에서 출력하는 `display_message` 색상을 짙은 남색·짙은 적갈색 등 고대비로 변경하고, `장비 개선` 카드 아래 선을 알림 구역 위로 올려 겹침을 없앤다.

#### #10. [중] 능력치 수정 확인·자금 부족 패널의 1행 `g`와 2행 `기` 세로 겹침
- **화면 ID / 캡처**: `OSO2-S03g`, `OSO2-S03h` / [OSO2-S03g_T1_confirm_panel_two_changes.png](shots/OSO2-S03g_T1_confirm_panel_two_changes.png), [OSO2-S03h_T1_confirm_panel_fund_short.png](shots/OSO2-S03h_T1_confirm_panel_fund_short.png)
- **위치**: 가운데 확인 패널 본문(`x ≈ 670~1250px, y ≈ 365~425px`)
- **본 그대로 (캡처 직접 확인)**: 두 캡처 모두 1행 `TestKnight 능력치 ...`와 2행 `비용 ... (기사단 자금 ...)` 사이의 줄 간격이 지나치게 좁아 1행 `TestKnight`의 소문자 `g` 아래쪽 고리가 2행 `(기사단`의 `기` 윗부분과 직접 겹쳐 보인다. 두 줄을 여유 있게 띄워 그린 [OSO2-S09f_T1_confirm_repeat_off.png](shots/OSO2-S09f_T1_confirm_repeat_off.png)와 대조된다.
- **어긋난 규칙 / UX**: **R4**
- **고치는 방향**: `^` 줄바꿈 하나로 묶인 두 줄을 `OSO2-S09f`처럼 별도 텍스트 오버레이 두 개로 분리해 줄 간격을 확보한다.

#### #11. [중] 능력치 내리기만 적용 시 확인 없이 즉시 확정됨 + `기사`/`하사관` 전환 시 미저장 수정 값 무경고 폐기
- **화면 ID / 캡처**: `OSO2-S03j`, `OSO2-S03a`, `OSO2-S03b` / [OSO2-S03j_T1_lower_only_applied.png](shots/OSO2-S03j_T1_lower_only_applied.png), [OSO2-S03a_T1_stat_edit_knight_initial.png](shots/OSO2-S03a_T1_stat_edit_knight_initial.png), [OSO2-S03b_T1_stat_edit_sergeant.png](shots/OSO2-S03b_T1_stat_edit_sergeant.png)
- **위치**: 하단 `적용` 버튼(`x ≈ 790~1130px, y ≈ 915~970px`) 및 위쪽 `기사`·`하사관` 버튼(`x ≈ 1110~1710px, y ≈ 115~170px`)
- **본 그대로 (캡처 직접 확인 + `SCREENS.md`·`G2_FLOW_OBS_R2.md` 대조)**:
  1. 화면 안내대로 `내린 값은 돌려받지 못합니다.`라 한 번 내린 능력치를 복구하려면 기사단 자금을 다시 써야 한다. 그런데도 `OSO2-S03j`에서는 내리기만 적용(비용 0)할 때 확인 패널 없이 즉시 적용된다(`G2_FLOW_OBS_R2.md` 25행).
  2. `SCREENS.md`(`OSO2-S03b`)에 따르면 상단 `기사`/`하사관` 버튼을 누르면 수정하던 값이 경고나 확인 없이 버려지고 다시 읽히며, 화면에도 미저장 값 초기화 안내가 없다.
- **어긋난 규칙 / UX**: **U2**(확인 없이 되돌릴 수 없는 동작), **U1**
- **고치는 방향**: 일반 모드에서는 비용이 0인 내리기만 있더라도 확인 패널을 띄우고, 미저장 변경이 있는 상태에서 `기사`/`하사관`을 누르면 확인을 거치거나 경고를 표시한다.

#### #12. [중] 치트 능력치 수정 화면에 장비 화면 `맨 왼쪽 병사` 안내가 누락됨
- **화면 ID / 캡처**: `OSO2-S04b`, `OSO2-S05c`, `OSO2-S16a` / [OSO2-S04b_T1_cheat_branch_36_of_42.png](shots/OSO2-S04b_T1_cheat_branch_36_of_42.png), [OSO2-S05c_T1_back_to_cheat_stat_equipment_changed.png](shots/OSO2-S05c_T1_back_to_cheat_stat_equipment_changed.png), [OSO2-S16a_T1_stat_edit_reopened_after_equipment.png](shots/OSO2-S16a_T1_stat_edit_reopened_after_equipment.png)
- **위치**: 카드 아래 오른쪽 안내 줄(`x ≈ 735~1380px, y ≈ 810~835px`)
- **본 그대로 (캡처 직접 확인 + `OSO2-S05b`·`G2_FLOW_OBS_R2.md` 대조)**: 일반 `개인 기사단` 탭(`OSO2-S02c`·`S13a`)에는 `장비 화면에서 맨 왼쪽 병사의 장비를 바꿉니다` 안내가 있으나, 치트 화면(`OSO2-S04b`·`S05c`)에는 `장비 화면에서 바꾼 장비는 돌아오면 바로 바뀝니다(치트).`만 있고 어느 칸에 놓아야 하는지 빠졌다. 실제 열리는 원본 장비 화면(`OSO2-S05b`)에는 왼쪽 병사와 나란히 가운데에 `비용 없음`이 적힌 빈 맨몸 인형 칸이 나타나는데, 가운데 칸에 장비를 놓으면 반영되지 않는다(`G2_FLOW_OBS_R2.md` 184·289행).
- **어긋난 규칙 / UX**: **U6**, **R11**
- **고치는 방향**: 치트 화면 안내 줄에도 `장비 화면에서 맨 왼쪽 병사의 장비를 바꾸면 돌아올 때 바로 바뀝니다(치트).`로 대상 칸을 명시한다.

#### #13. [중] `내보내기/가져오기`에서 이미 가져온 회색 갈래의 체크박스가 빨갛게 체크된 채 유지되고, 확인 패널에도 실제 대상 갈래가 안 나옴
- **화면 ID / 캡처**: `OSO2-S09c`, `OSO2-S09f`, `OSO2-S09g` / [OSO2-S09c_T1_imported_branches_gray.png](shots/OSO2-S09c_T1_imported_branches_gray.png), [OSO2-S09f_T1_confirm_repeat_off.png](shots/OSO2-S09f_T1_confirm_repeat_off.png), [OSO2-S09g_T1_preview_remaining_branches.png](shots/OSO2-S09g_T1_preview_remaining_branches.png)
- **위치**: `갈래` 줄 오른쪽 두 칸(`x ≈ 970~1480px, y ≈ 435~465px`) 및 확인 패널 중앙(`x ≈ 540~1380px, y ≈ 385~480px`)
- **본 그대로 (캡처 직접 확인)**: `OSO2-S09c`에서 `주둔군`과 `자금`은 회색 글자(`회색 갈래는 이 게임에서 이미 가져왔습니다.`)로 표시되고 미리보기에서도 제외되어 있으나, 체크박스 자체는 `시설(등급)`·`창고 물품`과 똑같이 빨간 네모로 체크되어 있다. 이어 `가져오기`를 누른 `OSO2-S09f` 확인 패널은 아래 미리보기를 가린 채 `파일 1에서 고른 갈래를 가져옵니다.`라고만 적어, 4갈래가 다 체크된 상태에서 실제로 어느 갈래만 적용되고 어느 갈래가 제외·실패(창고 빈칸 부족)되는지 확인 순간에 읽을 수 없다.
- **어긋난 규칙 / UX**: **U3**, **U2**, **R7**
- **고치는 방향**: 확인 패널에 실제로 가져올 갈래 이름(예: `대상: 시설, 창고(빈 칸 부족)`)을 명시하고, 이미 가져온 갈래의 체크 상태가 가져오기 대상과 혼동되지 않게 안내한다.

#### #14. [중] 전장 지휘(`RTC-S05`)의 사용자 지정 키(`Left Ctrl`)와 고정 `Ctrl 더하기` 충돌, 및 배치 중 `F10 끝내기` 힌트 오해 유발
- **화면 ID / 캡처**: `RTC-S05` / [RTC-S05_T1_ground_drag_arrow.png](shots/RTC-S05_T1_ground_drag_arrow.png)
- **위치**: 맨 위 힌트 줄 가운데(`x ≈ 550~1065px, y ≈ 25~45px`) 및 맨 아래 힌트 둘째 줄(`x ≈ 325~1570px, y ≈ 920~945px`)
- **본 그대로 (캡처 직접 확인 + `UX_FLOWS.md`·`G2_FLOW_OBS_R2.md` 대조)**:
  1. 위 힌트 줄에 `(Left Ctrl 처음)`이 보이고 아래 둘째 줄에 `1~9 대형 고르기 (Ctrl 더하기)`가 함께 표시된다. `UX_FLOWS.md`(RTC 4-3절)에 따라 `Ctrl 더하기`는 바꿀 수 없는 고정 키이므로, `Left Ctrl`에 다른 기능을 배정하면 다중 선택을 누를 때마다 속도 초기화가 함께 발동한다(`G2_FLOW_OBS_R2.md` 97행). 화면·설정에 충돌 경고가 없다.
  2. 위쪽 초록 안내와 버튼이 `배치 중`·`전투 시작 (Enter)` 상태인데도 아래 둘째 줄 힌트는 전투 중 문구 그대로 `왼쪽 클릭/끌기 이동   V 돌격   B 정지   F10 끝내기`를 표시한다. 배치 중 `F10 끝내기`를 눌러 배치를 끝내려 하면 HUD·버튼만 사라지고 병사는 붙잡힌 채 남아 시작 방법을 알기 어렵다(`SCREENS.md` `RTC-S24`, `G2_FLOW_OBS_R2.md` 96행).
- **어긋난 규칙 / UX**: **U4**, **U3**
- **고치는 방향**: 설정·안내에 `Ctrl`·`1~9`·`0` 고정 키와의 충돌 주의를 알리고, 배치 중에는 아래 힌트를 `왼쪽 클릭/끌기 배치`, `Enter 전투 시작`, `F10 카메라 숨기기`처럼 배치 상태에 맞게 바꾼다.

---

### 등급: 하 (9건)

#### #15. [하] `OSO2-S01d` 장비 교체 중 문구의 조사 병기 `(으)로` 및 하단 버튼 위치 이동
- **화면 ID / 캡처**: `OSO2-S01d` / [OSO2-S01d_T1_equipment_change_pending.png](shots/OSO2-S01d_T1_equipment_change_pending.png)
- **위치**: `장비 개선` 카드 안 붉은 줄(`x ≈ 140~1120px, y ≈ 645~675px`) 및 하단 바(`x ≈ 420~1420px, y ≈ 915~975px`)
- **본 그대로 (캡처 직접 확인)**: `TestKnight: 짙은색 금속 원형 방패(으)로 교체 중, 1일 남음`에 조사 병기 `(으)로`가 쓰였다. 또한 교체 진행 중일 때 하단 `장비 고르기` 버튼이 사라지면서 `이름 바꾸기`·`본부로`가 가운데로 이동해 평상시(`OSO2-S02c`·`S13a`)의 `본부로` 오른쪽 끝 위치와 달라진다.
- **어긋난 규칙 / UX**: 조사 병기(문구), **R21**
- **고치는 방향**: `교체 대상: 짙은색 금속 원형 방패 (1일 남음)`처럼 조사 병기를 없애고, `본부로` 버튼을 오른쪽 끝에 고정(또는 `장비 고르기`를 흐린 비활성 버튼으로 유지)한다.

#### #16. [하] 중립 국가 병영(`NFR-S06`)의 제목 아래 구분선 누락 및 하단 `Esc: 닫기` 치우침
- **화면 ID / 캡처**: `NFR-S06` *(파일명 `NFR-S16`)* / [NFR-S16_T2_barracks_screen_after_menu_line.png](shots/NFR-S16_T2_barracks_screen_after_menu_line.png)
- **위치**: 제목 `바클레이 제국 병영` 바로 아래(`y ≈ 85~110px`) 및 하단 바(`x ≈ 735~845px, y ≈ 930~960px`)
- **본 그대로 (캡처 직접 확인)**: 제목과 왼쪽 위 아이콘 바로 아래에 공통 틀의 가로 구분선이 빠져 있다(`DPL-S16`, `OSO2-S01d`·`S03a`·`S08a`·`S09a`·`S14`는 모두 제목 아래 선이 있음). 하단 바의 `Esc: 닫기`도 가운데가 아니라 왼쪽으로 치우쳐 놓였다.
- **어긋난 규칙 / UX**: **R21**, **R9**, **U5**
- **고치는 방향**: 제목 아래 가로 구분선을 추가해 공통 틀을 맞추고 하단 바 배치 균형을 정리한다.

#### #17. [하] 이름 바꾸기 유효성 오류(`OSO2-S02b`)가 패널 밖에만 뜨고 실패 항목을 알려 주지 않음
- **화면 ID / 캡처**: `OSO2-S02b` / [OSO2-S02b_T1_rename_panel_empty_name.png](shots/OSO2-S02b_T1_rename_panel_empty_name.png), [OSO2-S02b_T1_rename_panel_21_chars.png](shots/OSO2-S02b_T1_rename_panel_21_chars.png)
- **위치**: 가운데 패널 입력칸(`x ≈ 825~1400px, y ≈ 360~510px`) 및 왼쪽 아래 알림(`x ≈ 35~560px, y ≈ 865~890px`)
- **본 그대로 (캡처 직접 확인)**: 21자(`abcdefghijklmnopqrstu`)가 입력칸에 그대로 들어가며, 빈 값·21자 상태에서 `확인`을 눌러도 패널 안에는 아무 변화가 없고 화면 왼쪽 아래 구석에만 `이름은 1~20자여야 합니다. 바꾸지 않았습니다.`가 뜬다. 세 칸 중 어느 칸이 조건을 넘겼는지 패널 안에서 바로 파악하기 어렵다.
- **어긋난 규칙 / UX**: **U2**, **U3**
- **고치는 방향**: 잘못된 입력이 있는 칸 이름(예: `기사단 이름이 1~20자를 벗어났습니다.`)을 패널 안 안내 줄에 직접 표시한다.

#### #18. [하] 능력치 수정(`OSO2-S03a`)의 속성 이름 불일치(`근력·지력·매력` vs `힘·지능·카리스마`) 및 범위·단가 미안내
- **화면 ID / 캡처**: `OSO2-S03a`, `OSO2-S03b` / [OSO2-S03a_T1_stat_edit_knight_initial.png](shots/OSO2-S03a_T1_stat_edit_knight_initial.png), [OSO2-S03b_T1_stat_edit_sergeant.png](shots/OSO2-S03b_T1_stat_edit_sergeant.png)
- **위치**: 왼쪽 `속성` 열(`x ≈ 135~250px, y ≈ 265~425px`) 및 세 열 머리글(`y ≈ 195~225px`)
- **본 그대로 (캡처 직접 확인 + `UX_FLOWS.md`·`G2_FLOW_OBS_R2.md` 대조)**: 이 화면은 `근력`·`민첩`·`지력`·`매력`으로 표기하지만, `G2_FLOW_OBS_R2.md`(20·51행)와 `UX_FLOWS.md`(292행)에 따르면 OMCS 지휘관 상세·OSO 수치 설정 16쪽은 `힘`·`지능`, PCTF·Pendor Tweaks는 `카리스마`를 써서 같은 속성의 이름이 화면마다 다르다. 또한 화면에 입력 가능 범위(`1~60`, `0~1000`, `0~15`)나 항목당 기본 비용 안내가 없어 숫자를 올려 보기 전에는 비용 구조를 알 수 없다.
- **어긋난 규칙 / UX**: **R11**, **U5**, **U3**
- **고치는 방향**: 4대 속성 용어를 모든 모드에서 하나로 통일하고, 각 열 제목 옆 등에 허용 범위나 비용 기준을 간략히 표기한다.

#### #19. [하] `비용 무료 치트` 활성 상태의 능력치 수정 화면에 유료 안내 문구 잔존
- **화면 ID / 캡처**: `OSO2-S03f` / [OSO2-S03f_T1_free_cheat_cost_line.png](shots/OSO2-S03f_T1_free_cheat_cost_line.png), [OSO2-S03f_T1_free_cheat_applied.png](shots/OSO2-S03f_T1_free_cheat_applied.png)
- **위치**: 비용 줄 아래 안내 첫째 줄(`x ≈ 735~1355px, y ≈ 765~790px`)
- **본 그대로 (캡처 직접 확인)**: 왼쪽 초록 비용 줄이 `바꾼 곳 0개, 비용 없음 (비용 무료 치트)`인데도 바로 아래 안내 첫째 줄에 `올린 값만 비용이 듭니다. 내린 값은 돌려받지 못합니다.`가 그대로 남아 앞줄과 어긋난다.
- **어긋난 규칙 / UX**: **U3**
- **고치는 방향**: `비용 무료 치트`가 켜져 있을 때는 무료 즉시 적용 안내로 첫째 줄 문구를 교체한다.

#### #20. [하] `OSO2-S03g`·`OSO2-S09a` 금액 `디나르` 단위 누락 및 `OSO2-S03h` 거부 패널의 `취소` 버튼 이름
- **화면 ID / 캡처**: `OSO2-S03g`, `OSO2-S03h`, `OSO2-S09a`, `OSO2-S09c`, `OSO2-S09g` / [OSO2-S03g_T1_confirm_panel_two_changes.png](shots/OSO2-S03g_T1_confirm_panel_two_changes.png), [OSO2-S03h_T1_confirm_panel_fund_short.png](shots/OSO2-S03h_T1_confirm_panel_fund_short.png), [OSO2-S09a_T1_ei_repeat_off_header.png](shots/OSO2-S09a_T1_ei_repeat_off_header.png), [OSO2-S09c_T1_imported_branches_gray.png](shots/OSO2-S09c_T1_imported_branches_gray.png), [OSO2-S09g_T1_preview_remaining_branches.png](shots/OSO2-S09g_T1_preview_remaining_branches.png)
- **위치**: `OSO2-S03g` 패널 2행 끝(`x ≈ 1140~1445px, y ≈ 395~425px`), `OSO2-S03h` 패널 하단 버튼(`x ≈ 525~1395px, y ≈ 670~735px`), `OSO2-S09a` 파일 1·2 줄 오른쪽(`x ≈ 1280~1610px, y ≈ 235~325px`)
- **본 그대로 (캡처 직접 확인)**: `OSO2-S03g`의 `(기사단 자금 4970000 -> 4960000)`과 `OSO2-S09a` 목록의 `자금 2000000000`·`자금 1996297882`에 `디나르` 단위가 빠졌다(`OSO2-S03h`와 상단 머리에는 `디나르` 표기). 또한 `OSO2-S03h`는 적용 불가 사유를 알리는 단일 버튼 패널인데 버튼 이름이 `취소`로 되어 있어 고치던 능력치까지 취소되는지 헷갈린다(실제로는 편집 값이 유지됨).
- **어긋난 규칙 / UX**: **R21**(돈 `n 디나르`), **R11**
- **고치는 방향**: 금액 뒤에 `디나르`를 일관되게 붙이고, 적용 불가 안내 패널(`OSO2-S03h`)의 단일 버튼은 `닫기` 또는 `확인`으로 바꾼다.

#### #21. [하] `기사단 요새 설정`(`OSO2-S08a`)의 `가져오기 횟수 제한 없음` 체크 칸에 설명 누락
- **화면 ID / 캡처**: `OSO2-S08a` / [OSO2-S08a_T1_ei_repeat_off.png](shots/OSO2-S08a_T1_ei_repeat_off.png)
- **위치**: 위쪽 체크 줄 오른쪽(`x ≈ 1005~1460px, y ≈ 220~255px`)
- **본 그대로 (캡처 직접 확인)**: 왼쪽 `기사단 요새 기능 사용` 아래에는 두 줄짜리 상세 설명이 있으나, 오른쪽 `가져오기 횟수 제한 없음`에는 어느 화면의 가져오기인지, 모든 세이브 공용인지 설명이 전혀 없다.
- **어긋난 규칙 / UX**: **U6**, **U3**
- **고치는 방향**: `내보내기/가져오기에서 갈래마다 한 게임 한 번 제한을 풉니다(공용).` 같은 짧은 설명을 덧붙인다.

#### #22. [하] 운영 `보고서`(`OSO2-S14`)의 1행·2행 영문 글자 세로 맞닿음
- **화면 ID / 캡처**: `OSO2-S14` / [OSO2-S14_T1_report_stat_edit_lines.png](shots/OSO2-S14_T1_report_stat_edit_lines.png)
- **위치**: 보고서 목록 1·2행 왼쪽(`x ≈ 380~445px, y ≈ 195~260px`)
- **본 그대로 (캡처 직접 확인)**: 1행 `28일: TestKnight 능력치 수정 1곳, 0 디나르`의 `g` 아래 고리와 2행 `28일: TestKnight 능력치 수정 2곳, 10000 디나르`의 `h` 윗기둥이 세로로 맞닿아 겹친다.
- **어긋난 규칙 / UX**: **R4**
- **고치는 방향**: 보고서 줄 글자 크기를 소폭 줄이거나 쪽당 줄 수를 조정해 행간을 띄운다.

#### #23. [하] 전장 지휘(`RTC-S05`) 힌트 줄 쌍 키 구분자 부재, 쉼표 키(`, 자동`) 시인성 저하 및 긴 키 배정 시 폭 확장
- **화면 ID / 캡처**: `RTC-S05` / [RTC-S05_T1_ground_drag_arrow.png](shots/RTC-S05_T1_ground_drag_arrow.png)
- **위치**: 위 힌트 줄(`x ≈ 125~1445px, y ≈ 25~45px`) 및 아래 첫째·셋째 줄(`x ≈ 355~1560px, y ≈ 890~975px`)
- **본 그대로 (캡처 직접 확인)**: `Up Arrow Down Arrow 속도`, `Left Arrow Right Arrow 회전`, `휠 Page Up Page Down 높이`처럼 쌍 키 사이에 `/` 구분자가 없어 끊어 읽기 어렵다. 위 줄 끝 `, 자동`의 쉼표(`,`)가 아주 작아 문장 부호 오타처럼 보이며, 긴 키(`Left Ctrl`) 배정 시 위 힌트 줄이 1000 좌표 환산 대략 `x ≈ 66~760`으로 R16 권고 범위(`x 78~742`)를 소폭 넘는다(화면 밖 잘림이나 작은 지도 겹침은 없음). 아래 셋째 줄 `고른 대형: 1 2 3 4       (몸은 숨기고 대역이 싸웁니다)` 가운데에도 과도한 공백이 있다.
- **어긋난 규칙 / UX**: **R16**, **U4**
- **고치는 방향**: 쌍 키를 `/`로 구분하거나 축약(`Up/Down`, `PgUp/PgDn`)하고, 쉼표 키는 `쉼표` 또는 `[,]`로 표기하며 셋째 줄 중간 공백을 줄인다.

---

## 2. 캡처 38장 전체 대조표 (지적 없음·불확실/캡처 없음·엔진 화면 구분)

| # | 캡처 파일 이름 | 화면 ID(실제) | 검수 결과 | 비고 |
| --- | --- | --- | --- | --- |
| 1 | [DPL-S16_T1_lord_list_no_selection.png](shots/DPL-S16_T1_lord_list_no_selection.png) | `DPL-S16` | 지적 `#3`, `#4` | `Esc: 닫기` 불일치, R6 바탕판 누락 |
| 2 | [DPL-S17_T1_lord_selected_four_orders.png](shots/DPL-S17_T1_lord_selected_four_orders.png) | `DPL-S17` | 지적 `#3`, `#4`, `#5` | 4버튼 글자 크기 불균형·순서 차이 |
| 3 | [NFR-S16_T2_castle_menu_barracks_line.png](shots/NFR-S16_T2_castle_menu_barracks_line.png) | `NFR-S20` *(표기 `NFR-S16`)* | **지적 없음** *(원본 메뉴)* | **`NFR-S16`(`menu_nfr_open`)은 캡처 없음**. `있습니다.성문`·연두 호버는 원본/엔진 |
| 4 | [NFR-S16_T2_barracks_screen_after_menu_line.png](shots/NFR-S16_T2_barracks_screen_after_menu_line.png) | `NFR-S06` *(표기 `NFR-S16`)* | 지적 `#6`, `#7`, `#8`, `#16` | **`NFR-S16`은 캡처 없음**; 실제 모집 화면(`NFR-S06`) 검수 |
| 5 | [OSO2-S01d_T1_equipment_change_pending.png](shots/OSO2-S01d_T1_equipment_change_pending.png) | `OSO2-S01d` | 지적 `#9`, `#15` | `(으)로` 병기, 알림 저대비·카드 선 교차, 하단 이동 |
| 6 | [OSO2-S02a_T1_rename_panel_initial.png](shots/OSO2-S02a_T1_rename_panel_initial.png) | `OSO2-S02a` | **지적 없음** | R8·R20·R21 양호(`신 기사단!`은 설계된 기본값) |
| 7 | [OSO2-S02b_T1_rename_panel_21_chars.png](shots/OSO2-S02b_T1_rename_panel_21_chars.png) | `OSO2-S02b` | 지적 `#9`, `#17` | 연분홍 저대비, 패널 밖 오류·실패 칸 미지정 |
| 8 | [OSO2-S02b_T1_rename_panel_empty_name.png](shots/OSO2-S02b_T1_rename_panel_empty_name.png) | `OSO2-S02b` | 지적 `#9`, `#17` | 위와 같음 |
| 9 | [OSO2-S02c_T1_rename_applied_tab_line.png](shots/OSO2-S02c_T1_rename_applied_tab_line.png) | `OSO2-S02c` | 지적 `#9` | 연파랑 알림 저대비(본문 배치는 양호) |
| 10 | [OSO2-S02d_T1_rename_cancelled_tab.png](shots/OSO2-S02d_T1_rename_cancelled_tab.png) | `OSO2-S02d` | 지적 `#9` | 이전 연분홍 오류 잔존(본문 배치는 양호) |
| 11 | [OSO2-S03a_T1_stat_edit_knight_initial.png](shots/OSO2-S03a_T1_stat_edit_knight_initial.png) | `OSO2-S03a` | 지적 `#11`, `#18` | 속성 용어 불일치, 범위·단가 미안내, 탭 전환 폐기 |
| 12 | [OSO2-S03b_T1_stat_edit_sergeant.png](shots/OSO2-S03b_T1_stat_edit_sergeant.png) | `OSO2-S03b` | 지적 `#11`, `#18` | 위와 같음(시각 배치 자체는 양호) |
| 13 | [OSO2-S03c_T1_stat_raised_row.png](shots/OSO2-S03c_T1_stat_raised_row.png) | `OSO2-S03c` | **지적 없음** | 초록 강조·`(18)` 표시·비용 갱신 양호 |
| 14 | [OSO2-S03e_T1_cost_over_fund_line.png](shots/OSO2-S03e_T1_cost_over_fund_line.png) | `OSO2-S03e` | **지적 없음** | 자금 초과 붉은 비용 줄 명확 |
| 15 | [OSO2-S03f_T1_free_cheat_applied.png](shots/OSO2-S03f_T1_free_cheat_applied.png) | `OSO2-S03f` | 지적 `#9`, `#19` | 연파랑 알림 저대비, 유료 안내 잔존 |
| 16 | [OSO2-S03f_T1_free_cheat_cost_line.png](shots/OSO2-S03f_T1_free_cheat_cost_line.png) | `OSO2-S03f` | 지적 `#19` | `비용 무료 치트` 아래 유료 안내 잔존 |
| 17 | [OSO2-S03g_T1_confirm_panel_two_changes.png](shots/OSO2-S03g_T1_confirm_panel_two_changes.png) | `OSO2-S03g` | 지적 `#10`, `#20` | `g`/`기` 겹침, `디나르` 단위 누락 |
| 18 | [OSO2-S03h_T1_confirm_panel_fund_short.png](shots/OSO2-S03h_T1_confirm_panel_fund_short.png) | `OSO2-S03h` | 지적 `#10`, `#20` | `g`/`기` 겹침, 거부 패널 버튼 이름 `취소` |
| 19 | [OSO2-S03i_T1_apply_no_change_notice.png](shots/OSO2-S03i_T1_apply_no_change_notice.png) | `OSO2-S03i` | 지적 `#9` | 연파랑 알림 저대비 |
| 20 | [OSO2-S03j_T1_lower_only_applied.png](shots/OSO2-S03j_T1_lower_only_applied.png) | `OSO2-S03j` | 지적 `#9`, `#11` | 내리기만 무확인 즉시 적용, 알림 저대비 |
| 21 | [OSO2-S03k_T1_after_reset.png](shots/OSO2-S03k_T1_after_reset.png) | `OSO2-S03k` | **지적 없음** | 되돌리기 후 상태 양호 |
| 22 | [OSO2-S03k_T1_before_reset.png](shots/OSO2-S03k_T1_before_reset.png) | `OSO2-S03k` | 지적 `#9` | 이전 연파랑 알림 저대비(수정 상태 표시는 양호) |
| 23 | [OSO2-S04b_T1_cheat_branch_36_of_42.png](shots/OSO2-S04b_T1_cheat_branch_36_of_42.png) | `OSO2-S04b` *(불확실)* | 지적 `#12` | `맨 왼쪽 병사` 안내 누락 *(42↔1 순환 순간은 캡처 없음)* |
| 24 | [OSO2-S05b_T1_cheat_shop_open_pending_finished.png](shots/OSO2-S05b_T1_cheat_shop_open_pending_finished.png) | `OSO2-S05b` | 지적 `#1` | 원본 장비 창 위 파란 알림 겹침·판독 곤란 |
| 25 | [OSO2-S05c_T1_back_to_cheat_stat_equipment_changed.png](shots/OSO2-S05c_T1_back_to_cheat_stat_equipment_changed.png) | `OSO2-S05c` | 지적 `#9`, `#12` | 연파랑 알림 저대비, `맨 왼쪽 병사` 안내 누락 |
| 26 | [OSO2-S08a_T1_ei_repeat_off.png](shots/OSO2-S08a_T1_ei_repeat_off.png) | `OSO2-S08a` | 지적 `#2`, `#21` | R22 `치트 사용` 누락·상시 노출, 체크 설명 누락 |
| 27 | [OSO2-S09a_T1_ei_repeat_off_header.png](shots/OSO2-S09a_T1_ei_repeat_off_header.png) | `OSO2-S09a` | 지적 `#20` | 파일 줄 `디나르` 단위 누락(R6·R18은 양호) |
| 28 | [OSO2-S09c_T1_imported_branches_gray.png](shots/OSO2-S09c_T1_imported_branches_gray.png) | `OSO2-S09c` | 지적 `#13`, `#20` | `S09a`와 동일 이미지; 회색 갈래 빨간 체크 유지 |
| 29 | [OSO2-S09f_T1_confirm_repeat_off.png](shots/OSO2-S09f_T1_confirm_repeat_off.png) | `OSO2-S09f` | 지적 `#13` | 확인 패널에 실제 가져올 갈래 미표시(R8·R20 양호) |
| 30 | [OSO2-S09g_T1_preview_remaining_branches.png](shots/OSO2-S09g_T1_preview_remaining_branches.png) | `OSO2-S09g` *(불확실)* | 지적 `#13`, `#20` | `S09a`와 동일 이미지; **가져온 갈래만 고른 사유 5 상태는 캡처 없음** |
| 31 | [OSO2-S13a_T1_branch_42_of_42.png](shots/OSO2-S13a_T1_branch_42_of_42.png) | `OSO2-S13a` | **지적 없음** | `갈래: 총알 (42/42)` 배치·가독성 양호 |
| 32 | [OSO2-S13a_T1_branch_split_name_3_of_42.png](shots/OSO2-S13a_T1_branch_split_name_3_of_42.png) | `OSO2-S13a` | **지적 없음** | `최상급 몸통 방어구 1/4 (3/42)` 잘림 없음 |
| 33 | [OSO2-S13b_T1_shop_pistols.png](shots/OSO2-S13b_T1_shop_pistols.png) | `OSO2-S13b` | **지적 없음** *(원본 장비 창)* | 권총 6종 정상 표시 |
| 34 | [OSO2-S13b_T1_shop_shields.png](shots/OSO2-S13b_T1_shop_shields.png) | `OSO2-S13b` | **지적 없음** *(원본 장비 창)* | 방패 21칸+스크롤 정상 표시 |
| 35 | [OSO2-S14_T1_report_stat_edit_lines.png](shots/OSO2-S14_T1_report_stat_edit_lines.png) | `OSO2-S14` | 지적 `#22` | 1·2행 `g`/`h` 세로 맞닿음 |
| 36 | [OSO2-S16a_T1_stat_edit_reopened_after_equipment.png](shots/OSO2-S16a_T1_stat_edit_reopened_after_equipment.png) | `OSO2-S16a` *(불확실)* | 지적 `#9`, `#12` | `S05c`와 동일 이미지; **경유하는 요새 메뉴 화면은 캡처 없음** |
| 37 | [PCTF2-S03_T1_tree_end_troop_selected.png](shots/PCTF2-S03_T1_tree_end_troop_selected.png) | `PCTF2-S03` | **지적 없음** *(원본 부대 창)* | 트리 끝 병종 승급 버튼 미표시 정상 |
| 38 | [RTC-S05_T1_ground_drag_arrow.png](shots/RTC-S05_T1_ground_drag_arrow.png) | `RTC-S05` | 지적 `#14`, `#23` | `Left Ctrl` 충돌, 배치 중 `F10 끝내기` 오해, 힌트 구분자·쉼표 |

> **캡처 없음(추측 지적 제외)**: `CAPTURE_MAP_R2.md`의 `못 찾음` 15건(`DPL-S28`, `NFR-S17`, `OSO2-S03d`, `MISC-S04`, `RTC-S16`, `RTC-S18`, `DPL-S08`, `DPL-S11`, `DPL-S25`, `NFR-S10`, `NFR-S15`, `NFR-S19`, `OSO2-S15`, `PCTF2-S08`, `PCTF2-S09`)과, 사본은 있으나 해당 상태가 찍히지 않은 `NFR-S16`(`menu_nfr_open`), `OSO2-S04b`(42↔1 순환), `OSO2-S09g`(이미 가져온 갈래만 선택한 사유 5), `OSO2-S16a`(경유 요새 메뉴)의 미촬영 구간은 추측으로 지적하지 않았다.

---

## 3. 엔진·원본 모듈 화면 요소 (자체 모드 결함에서 제외)

- **원본 부대 창** ([PCTF2-S03_T1_tree_end_troop_selected.png](shots/PCTF2-S03_T1_tree_end_troop_selected.png)): `병과` 버튼의 영어 `Infantry`, `주간유지비: 63 디나르`·`소지금: 99630776디나르` 띄어쓰기 불일치는 엔진·원본 번역 문자열이다.
- **원본 성 바깥 메뉴** ([NFR-S16_T2_castle_menu_barracks_line.png](shots/NFR-S16_T2_castle_menu_barracks_line.png)): 본문 `있습니다.성문` 마침표 뒤 공백 누락과 메뉴 호버 시 밝은 연두색은 원본 모듈·엔진 기본 메뉴 동작이다.
- **원본 장비 화면** ([OSO2-S05b_T1_cheat_shop_open_pending_finished.png](shots/OSO2-S05b_T1_cheat_shop_open_pending_finished.png), [OSO2-S13b_T1_shop_pistols.png](shots/OSO2-S13b_T1_shop_pistols.png), [OSO2-S13b_T1_shop_shields.png](shots/OSO2-S13b_T1_shop_shields.png)): 가운데 맨몸 인형과 `비용 없음` 칸, 오른쪽 아래 플레이어 `소지금: ...디나르` 표기, `OSO2-S13b_T1_shop_shields.png` 일부 방패의 점박이 문장 텍스처, 병사 기술 미달 시 무응답 거부 및 툴팁의 플레이어 기준 초록 요구치(`G2_FLOW_OBS_R2.md` 31·185행)는 워밴드·PoP 원본 장비 화면의 구조적 동작이다.
- **엔진 알림 출력 좌표**: `OSO2-S03f`·`S03j`·`S05c` 등에서 알림 첫 글자가 왼쪽 테두리에 닿는 x 좌표와 취소 뒤 직전 오류가 몇 초 남는 현상(`OSO2-S02d`)은 엔진 기본 알림 로그 동작이다.

---

## 4. 참고 (취향·다듬기 수준 제안, 지적 수 미포함)

- **`OSO2-S02c` (`개인 기사단` 탭)**: 이름을 바꾼 뒤 기사 병종 이름(`TestKnight`)은 보이지만 바꾼 기사단 이름(`TestOrder`)은 탭 어디에도 표시되지 않아 개명 결과를 한눈에 확인하기 어렵다.
- **`OSO2-S03a`~`S03c` (`능력치 수정`)**: 상단 `기사`/`하사관` 버튼 옆에 현재 개명된 병종 이름(`TestKnight` 등)을 함께 보여 주면 대상이 더 명확해지고, 바뀐 줄의 원래 값 `(18)`이 숫자 칸에서 오른쪽으로 멀리 떨어져 있어 바로 옆으로 당기면 읽기 쉽다.
- **`OSO2-S03g` (`능력치 수정` 확인 패널)**: `능력치 2곳을 바꿉니다.`만 적혀 있고 바꾼 항목 내역은 보이지 않아(아래 표가 가려짐), 바꾼 곳이 적을 때는 요약(예: `근력 18->19`)을 보여 주면 실수를 줄일 수 있다.
- **`OSO2-S04b`·`OSO2-S13a` (장비 갈래 42개 탐색)**: `이전`·`다음`으로 42갈래를 한 칸씩 넘겨야 하고 `최상급 몸통 방어구 1/4 (3/42)`처럼 분수가 둘 겹쳐 처음엔 의미가 낯설다. 큰 분류 바로가기나 짧은 설명이 있으면 편리하다.
- **`OSO2-S09a`·`S09g` (`내보내기/가져오기`)**: 제목 `내보내기/가져오기`의 `/`가 양쪽 글자에 바짝 붙어 보이고(`내보내기 / 가져오기`로 띄우면 깔끔), 미리보기의 `빈 칸` 띄어쓰기는 `FEATURES.md` 용어 기준(`빈칸`)과 미세하게 다르다.
- **`DPL-S17` (`영주 전령`)**: 현재 명령이 `자유 행동`인 영주를 골랐을 때 아래 4개 버튼 중 `자유 행동`에 현재 상태 표시가 없어 같은 명령을 중복 내리기 쉽다.
- **`RTC-S05` (배치 화면)**: 위 두 줄 힌트(작은 지도를 피해 왼쪽 중심)와 바로 아래 `전투 시작 (Enter)` 버튼(화면 정가운데)의 중심축이 어긋나 보인다.

---

## 5. 종합 요약 표

| 항목 | 내용 |
| --- | --- |
| **본 캡처 수** | **38장** (고유 이미지 35장; `지적 없음` 10장, 지적 포함 28장, 상태 불확실·부분 캡처 없음 5장) |
| **지적 수 합계** | **총 23건** — **상 1건** / **중 13건** / **하 9건** |
| **규칙별 지적 수** *(중복 집계)* | **화면 규칙**: R1(1), R4(4), R6(1), R7(2), R9(1), R11(5), R12(1), R16(1), R21(4), R22(1) *(R2·R3·R5·R8·R10·R13·R14·R15·R17·R18·R19·R20·R23: 0건, 이 중 R15·R17은 캡처 없음)*<br>**UX 관점**: U1(2), U2(4), U3(11), U4(2), U5(5), U6(3)<br>**기타**: 가독성(2: `#1`, `#9`), 조사 병기(1: `#15`) |
| **가장 중요한 지적 5건** | 1. **`#1` [상] `OSO2-S05b`** — 원본 장비 화면 위 짙은 파란 알림이 병사·방어력 상자 테두리와 겹쳐 판독이 매우 어려움(R4·U3·가독성)<br>2. **`#2` [중] `OSO2-S08a`** — `기사단 요새 설정`에 `치트 사용` 체크 칸이 없고 `치트` 버튼이 상시 노출되어 모드 간 치트 규칙을 어김(R22·U5)<br>3. **`#8` [중] `NFR-S06`** — 중립 국가 병영에서 확인 없이 즉시 모집되고 타 탭 누적 수량이 숨겨지며, 부대 자리 0명 실패 시 모순 알림 두 줄 출력(U2·U3)<br>4. **`#11` [중] `OSO2-S03j`·`S03b`** — 유료 복구가 필요한 능력치 내리기가 확인 없이 즉시 확정되고, `기사`/`하사관` 전환 시 미저장 값이 경고 없이 폐기됨(U2·U1)<br>5. **`#3` [중] `DPL-S16`·`S17`** — `영주 전령` 하단에 `외교로`·`닫기`가 공존하는데 `Esc: 닫기`로 적혀 실제 Esc 동작(`외교로`)과 어긋남(R11·U1·U3) |
