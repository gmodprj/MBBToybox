# 2차 최종 검수 G2 화면·UX 검토 보고서 — 묶음 B (DPL · CMP · NFR)

- **검토 대상**: `shots/` 폴더 내 1920 × 1009 PNG 캡처 **55장 전체**(누락 없음)
- **대조 자료**: [SCREENS.md](work/SCREENS.md), [RULES2.md](work/RULES2.md), [UX_FLOWS.md](work/UX_FLOWS.md), [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md), [CAPTURE_MAP.md](work/CAPTURE_MAP.md), [FEATURES.md](context/FEATURES.md)
- **표기 원칙**: 캡처에서 직접 확인한 사실은 **[캡처 확인]**, 정지 캡처로 보이지 않는 동작·문구는 **[흐름 자료 확인]**, 코드·현상에서 추론한 내용은 **[추정]**으로 구분해 적는다.

---

## 1. 결함 목록

### 등급: 상 (4건)

#### B-01. [상] 외교 선전포고 확인 창 위로 아래 화면 겹침·비침 및 뒤 목록 클릭으로 대상 변경
- **화면 ID / 캡처**: `DPL-S10` — [DPL-S10_T2_war_confirm.png](shots/DPL-S10_T2_war_confirm.png), [T2_DPL-G07_war_confirm_overlap_2.png](shots/T2_DPL-G07_war_confirm_overlap_2.png), [T2_DPL-G25_declare_confirm_overlap.png](shots/T2_DPL-G25_declare_confirm_overlap.png), [T2_DPL-G25_confirm_target_changed_to_war_nation.png](shots/T2_DPL-G25_confirm_target_changed_to_war_nation.png)
- **위치**: 중앙 확인 창 전체(x 265~1650, y 250~780), 왼쪽 나라 목록(x 110~950, y 170~415), 오른쪽 상세·버튼(x 1000~1805, y 235~815), 하단 바(y 905~995)
- **보이는 내용**:
  - **[캡처 확인]** 확인 창 양피지 판 위로 아래 화면의 나라 목록 줄, 오른쪽 상세 글자(`플레이어와의 관계`, `맺은 조약`), 사절·선물 버튼이 그대로 비쳐 겹친다. 특히 [T2_DPL-G07_war_confirm_overlap_2.png](shots/T2_DPL-G07_war_confirm_overlap_2.png)에서는 7번째 줄 `바클레이 제국`이 `파이어즈베인 왕국에 선전포고합니다.`를 덮고, [T2_DPL-G25_confirm_target_changed_to_war_nation.png](shots/T2_DPL-G25_confirm_target_changed_to_war_nation.png)에서는 `살레온 왕국: 불가침 (5일)`·`드’샤르 공국: 불가침 (17일)`이 확인 문구 두 줄 전체와 겹쳐 읽을 수 없다. `[확인]` 버튼 아래로 `[불가침]`·`[무역]`(또는 `[강화 조건]`) 버튼이 삐져나와 잘못 누르게 된다. 또한 확인 상태인데도 맨 아래 하단 바 띠와 `[영주 전령]`·`[외교 규칙]`·`[닫기]` 버튼이 그대로 남아 있다.
  - **[흐름 자료 확인: G2_FLOW_OBS.md F7]** 확인 창이 열린 상태에서 아래 나라 목록의 다른 줄을 누르면 고른 나라와 확인 창의 대상 이름이 실시간으로 바뀌며, [T2_DPL-G25_confirm_target_changed_to_war_nation.png](shots/T2_DPL-G25_confirm_target_changed_to_war_nation.png)처럼 이미 전쟁 중인 `바쿠스 제국`으로까지 바뀌어 `바쿠스 제국에 선전포고합니다.`가 표시된다.
- **어긋난 규칙 / UX**: `R20`, `R4`, `R21`, `U2`
- **고치는 방향**: 선전포고 확인 상태에서는 뒤 화면의 목록·상세·버튼과 하단 바 띠를 그리지 않고 확인 창(`확인`·`취소`)만 표시해 뒤 클릭과 겹침을 원천 차단한다.

#### B-02. [상] 밝은 양피지 배경 위 옅은 하늘색·연분홍 알림 글자 가독성 붕괴
- **화면 ID / 캡처**: `NFR-S14`([X_T2_founding_notice_faint.png](shots/X_T2_founding_notice_faint.png), [X_T2_found_nation_fail_message.png](shots/X_T2_found_nation_fail_message.png)), `DPL-S02`·`DPL-S09`([X_T1_gift_notice_lines_on_parchment.png](shots/X_T1_gift_notice_lines_on_parchment.png), [DPL-S09_T2_four_treaties.png](shots/DPL-S09_T2_four_treaties.png), [X_T2_founded_nation_trade_treaties.png](shots/X_T2_founded_nation_trade_treaties.png)), `NFR-S21`([NFR-S21_T2_rank_change_box.png](shots/NFR-S21_T2_rank_change_box.png), [T2_NFR-G14_rank_change_box_after_defeat.png](shots/T2_NFR-G14_rank_change_box_after_defeat.png))
- **위치**: 화면 왼쪽 아래 엔진 알림 구역(x 35~680, y 790~895)
- **보이는 내용**:
  - **[캡처 확인]** 밝은 양피지 화면 위에 뜨는 DPL·NFR·DFES 알림 글자가 옅은 하늘색과 연분홍색이라 배경에 거의 묻혀 읽을 수 없다. 특히 [X_T2_founding_notice_faint.png](shots/X_T2_founding_notice_faint.png)의 옅은 하늘색 3건(`비아비시오사의 테르시오을(를) 당신 곁에 냈습니다.`, `루피오 빈센테 데 비야비시오사이(가) 사바도르 성을(를) 점령하고...`, `사바도르 성을(를) 차지해 나라를 세웠습니다.`)과 [DPL-S09_T2_four_treaties.png](shots/DPL-S09_T2_four_treaties.png)의 선물·점수 알림은 한글 획이 거의 식별되지 않는다. [NFR-S21_T2_rank_change_box.png](shots/NFR-S21_T2_rank_change_box.png)의 연분홍 `바클레이 제국 지위 점수 -2 (합계 59)` 역시 대비가 매우 낮으며, 글꼴 특성상 ASCII 숫자·괄호에만 검은 외곽선이 붙고 한글에는 외곽선이 없어 한글 부분이 더 흐려 보인다. (같은 구역의 흰색 `당신은 ...디나르을(를) 잃었습니다.`와 형광 초록 `왕 울릭의 관계가...`는 엔진·원본 모듈 알림이다.)
- **어긋난 규칙 / UX**: `U3` (배경 위 글자 가독성)
- **고치는 방향**: 양피지 위에서 출력되는 DPL·NFR·DFES 알림 글자색을 짙은 파랑·짙은 적갈색·짙은 녹색 등 고대비 어두운 색([X_T2_budget_menu_notice_overlap.png](shots/X_T2_budget_menu_notice_overlap.png)의 주간 정산 파랑 수준)으로 바꾼다.

#### B-03. [상] 패배 메뉴 위에 뜬 중립 국가 지위 변경 알림 창이 마우스 클릭으로 닫히지 않음
- **화면 ID / 캡처**: `NFR-S21` — [NFR-S21_T2_rank_change_box.png](shots/NFR-S21_T2_rank_change_box.png), [T2_NFR-G14_rank_change_box_after_defeat.png](shots/T2_NFR-G14_rank_change_box_after_defeat.png)
- **위치**: 화면 중앙 `중립 국가 지위` 알림 창 하단 `[확인]` 버튼(x 815~1080, y 615~670)
- **보이는 내용**:
  - **[캡처 확인]** 원본 전투 패배 메뉴(`전투에서 패했습니다. 당신의 부대는 완전히 궤멸했습니다.`) 위로 `중립 국가 지위` 알림 창(`dialog_box`)이 떠 있다.
  - **[흐름 자료 확인: G2_FLOW_OBS.md F12]** 이 상태에서 `[확인]` 버튼을 마우스로 두 번 눌러도 창이 닫히지 않으며, `Enter` 키를 눌러야만 닫힌다(지도 위에서 뜬 같은 알림 창은 마우스로 닫힘). 마우스로 조작하는 사용자는 나갈 길이 막힌 것처럼 보이게 된다.
- **어긋난 규칙 / UX**: `U1`, `U4`
- **고치는 방향**: 패배 직후 전투 결과·패배 메뉴 시점에는 `dialog_box`를 바로 띄우지 말고 지도 복귀 뒤로 미루거나 기록 줄 알림으로 대체한다.

#### B-04. [상] 건국 직후 새 국가의 30일 휴전이 4개 왕국과의 `무역 (10일)` 조약으로 잘못 표시됨
- **화면 ID / 캡처**: `DPL-S09` — [DPL-S09_T2_four_treaties.png](shots/DPL-S09_T2_four_treaties.png), [X_T2_founded_nation_trade_treaties.png](shots/X_T2_founded_nation_trade_treaties.png)
- **위치**: 오른쪽 상세 패널 `맺은 조약` 영역(x 1040~1400, y 360~485)
- **보이는 내용**:
  - **[캡처 확인]** 방금 건국한 `바클레이 제국`의 `맺은 조약` 목록에 `살레온 왕국: 무역 (10일)`, `레이븐스턴 왕국: 무역 (10일)`, `드’샤르 공국: 무역 (10일)`, `파이어즈베인 왕국: 무역 (10일)` 4줄이 표시된다.
  - **[흐름 자료 확인: G2_FLOW_OBS.md 4절]** 실제로 무역 협정을 맺은 적이 없으며 건국 때 30일 휴전이 걸렸을 뿐이다. **[추정]** DPL이 조약 4단계를 원본 휴전 칸 20일 단위(21~40일 = 무역)에 겹쳐 저장하기 때문에 30일 휴전이 `무역` 10일(`30 - 20`)로 오인·표시되는 구조적 충돌이며, 플레이어와도 같은 휴전이 걸리면 외교 상태와 조약 버튼 표시까지 틀어질 수 있다.
- **어긋난 규칙 / UX**: `U3` (사실과 다른 조약 종류·일수 표시)
- **고치는 방향**: 건국 휴전과 DPL 조약 단계를 별도 슬롯으로 분리하거나, 휴전 기간이 DPL 조약 구간(21일 이상)으로 오인되지 않게 판정 기준을 고친다.

---

### 등급: 중 (18건)

#### B-05. [중] 강화 조건 `요구할 영지`의 `[이전]` 버튼이 앞 거점이 아니라 다음 거점으로 이동
- **화면 ID / 캡처**: `DPL-S13` — [DPL-S13_T2_demand_fief_red.png](shots/DPL-S13_T2_demand_fief_red.png)
- **위치**: 가운데 `요구할 영지` 카드 오른쪽 아래 `[이전]` 버튼(x 1060~1245, y 545~595)
- **보이는 내용**:
  - **[캡처 확인]** `요구할 영지` 카드에 `세즈`가 표시되고 아래에 `[이전]`·`[다음]` 버튼이 놓여 있다.
  - **[흐름 자료 확인: G2_FLOW_OBS.md F5]** `다음` → `다음` → `이전` 순으로 누르면 `에토스 → 야노스 → 세즈`로 바뀌어 `[이전]`이 이전 거점으로 돌아가지 않고 다음 거점으로 진행한다.
- **어긋난 규칙 / UX**: `U1`, `U4` (버튼 이름과 동작 불일치)
- **고치는 방향**: `이전` 버튼의 거점 순환 방향을 역순으로 고치고, `넘겨줄 영지`의 `이전` 버튼도 함께 검증한다.

#### B-06. [중] 자체 모드 제목·알림 창·알림 줄 전반에 조사 병기(`와(과)`·`이(가)`·`을(를)`·`(으)로`) 노출
- **화면 ID / 캡처**: `DPL-S12`·`S13`·`S14`([DPL-S12_T2_no_tribute.png](shots/DPL-S12_T2_no_tribute.png), [DPL-S12_T2_tribute_we_pay.png](shots/DPL-S12_T2_tribute_we_pay.png), [X_T2_peace_terms_title_particle.png](shots/X_T2_peace_terms_title_particle.png)), `DPL-S24`([DPL-S24_T2_treaty_signed.png](shots/DPL-S24_T2_treaty_signed.png), [X_T2_treaty_notice_particles.png](shots/X_T2_treaty_notice_particles.png), [DPL-S24_T2_peace_refused.png](shots/DPL-S24_T2_peace_refused.png)), `DPL-S02`·`S09`([X_T1_gift_notice_lines_on_parchment.png](shots/X_T1_gift_notice_lines_on_parchment.png), [DPL-S09_T2_four_treaties.png](shots/DPL-S09_T2_four_treaties.png)), `NFR-S21`([NFR-S21_T2_rank_change_box.png](shots/NFR-S21_T2_rank_change_box.png), [T2_NFR-G14_rank_change_box_after_defeat.png](shots/T2_NFR-G14_rank_change_box_after_defeat.png)), `NFR-S14`([X_T2_founding_notice_faint.png](shots/X_T2_founding_notice_faint.png))
- **위치**: 강화 조건 상단 제목(x 755~1155, y 50~75), 외교·지위 알림 창 본문(x 585~1310, y 315~360), 왼쪽 아래 알림 구역(x 35~680, y 790~895)
- **보이는 내용**:
  - **[캡처 확인]** DPL·NFR·DFES 문구에 조사 병기가 광범위하게 쓰였다.
    - 강화 조건 제목: `바쿠스 제국와(과)의 강화 조건` ([G2_FLOW_OBS.md](work/G2_FLOW_OBS.md) 4절의 `파이어즈베인 왕국와(과)의 강화 조건` 동일)
    - 조약 체결 알림 창·지도 로그: `펜도르 왕국와(과) 살레온 왕국이(가) 불가침 조약을(를) 맺었습니다.`(한 문장에 3곳), `살레온 왕국이(가) 불가침 조약 제안을 받아들였습니다.`
    - 거절 알림 창·지도 로그: `바쿠스 제국이(가) 강화 제안을 거절했습니다.`
    - 선물 알림: `왕 울릭이(가) 선물을 받았습니다.`, `루피오 빈센테 데 비야비시오사이(가) 선물을 받았습니다.`
    - 지위 변경 알림 창: `바클레이 제국에서 당신의 지위가 동지(으)로 바뀌었습니다.`
    - 치트·건국 알림: `비아비시오사의 테르시오을(를) 당신 곁에 냈습니다.`, `사바도르 성을(를) 차지해 나라를 세웠습니다.`, `루피오 빈센테 데 비야비시오사이(가) 사바도르 성을(를) 점령하고...`
    - 참고: 알림 창 문장 자체에 날짜 끼어듦이나 `<fac=...>` 링크 표식(`R17`)은 보이지 않았다.
- **어긋난 규칙 / UX**: 화면 문구 기준(조사 병기 금지)
- **고치는 방향**: 고정 명칭(조약 4종은 모두 받침 있음 → `을`, 지위 7종은 `로`/`으로` 분기)은 정확한 조사를 쓰고, 가변 이름은 조사 병기가 필요 없는 어순(`강화 조건: 바쿠스 제국`, `새 지위: 동지`, `조약 체결: A - B (불가침 조약)` 등)으로 고친다.

#### B-07. [중] 병영 모집 화면의 선택된 등급 탭이 테두리 없는 검정 일반 글자로 표시됨
- **화면 ID / 캡처**: `NFR-S06`·`NFR-S07`·`NFR-S08`·`NFR-S11` — [NFR-S06_T2_recruit_open_tab.png](shots/NFR-S06_T2_recruit_open_tab.png), [NFR-S07_T2_upper_tab_13_rows.png](shots/NFR-S07_T2_upper_tab_13_rows.png), [NFR-S08_T2_locked_tier.png](shots/NFR-S08_T2_locked_tier.png), [NFR-S11_T2_free_recruit.png](shots/NFR-S11_T2_free_recruit.png), [X_T2_recruit_no_column_headers.png](shots/X_T2_recruit_no_column_headers.png)
- **위치**: 상단 등급 탭 줄(x 250~1670, y 235~285)
- **보이는 내용**: **[캡처 확인]** 고르지 않은 탭 3개는 갈색 테두리의 게임 버튼인데, 현재 고른 탭(`일반`·`상위`·`최상위`)만 버튼 테두리 없는 검정 일반 글자로 표시된다. 붉은 글자나 눌린 버튼 모양이 아니어서 선택 표시 규칙과 어긋나고, 옆 버튼 안 글자보다 세로 중심이 위로 떠 보인다.
- **어긋난 규칙 / UX**: `R1`, `R7`, `R21`
- **고치는 방향**: 고른 등급 탭도 같은 크기의 게임 버튼으로 두고 글자색을 붉은색으로 표시한다.

#### B-08. [중] 병영 모집 목록에 열 제목과 금액 단위(`디나르`)가 없음
- **화면 ID / 캡처**: `NFR-S06`·`NFR-S07`·`NFR-S08`·`NFR-S11` — [NFR-S06_T2_recruit_open_tab.png](shots/NFR-S06_T2_recruit_open_tab.png), [NFR-S07_T2_upper_tab_13_rows.png](shots/NFR-S07_T2_upper_tab_13_rows.png), [NFR-S08_T2_locked_tier.png](shots/NFR-S08_T2_locked_tier.png), [NFR-S11_T2_free_recruit.png](shots/NFR-S11_T2_free_recruit.png), [X_T2_recruit_no_column_headers.png](shots/X_T2_recruit_no_column_headers.png)
- **위치**: 병영 목록 카드 안쪽 각 병종 줄(x 125~1750, y 305~630)
- **보이는 내용**: **[캡처 확인]** 병종 줄이 `바클레이 모험가  Lv 15  보병  88  [0]`처럼 열 제목 없이 값만 나열되며, 1명 모집 비용(`88`, `0`, `1016`, `508`)에 `디나르` 단위가 없다. 특히 무료 모드([NFR-S07_T2_upper_tab_13_rows.png](shots/NFR-S07_T2_upper_tab_13_rows.png))에서는 `Lv 26  궁병  0  [0]`처럼 `0`이 나란히 놓여 앞 숫자가 1명 비용인지 남은 수인지 한눈에 알기 어렵다.
- **어긋난 규칙 / UX**: `R21` (돈은 `n 디나르`), `U6`
- **고치는 방향**: 목록 카드 상단에 열 제목(`병종`·`레벨`·`병과`·`1명 값(디나르)`·`수량`)을 넣거나 각 줄 비용 뒤에 `디나르`를 붙인다.

#### B-09. [중] 병영 `[모집 (5016 디나르)]` 버튼 글자가 안쪽 테두리에 맞닿고, 다른 탭에 담은 내역·확인이 없음
- **화면 ID / 캡처**: `NFR-S08` — [NFR-S08_T2_locked_tier.png](shots/NFR-S08_T2_locked_tier.png)
- **위치**: 하단 바 오른쪽 `[모집 (5016 디나르)]` 버튼(x 1015~1445, y 920~975)
- **보이는 내용**:
  - **[캡처 확인]** 4자리 합계(`5016`) 단계에서 이미 `모`와 `)`가 버튼 안쪽 좌우 갈색 테두리에 맞닿아 여백이 없다(5자리 이상 큰 금액에서는 테두리를 넘거나 잘릴 위험이 있음 — `NFR-S12` 최대값 상태는 캡처 없음). 또한 수량 칸이 없는 잠긴 `최상위` 탭을 보고 있는데도 하단에 `모집 (5016 디나르)`가 떠 있어 어느 탭에서 몇 명을 골라 둔 상태인지 화면에서 읽히지 않는다.
  - **[흐름 자료 확인: UX_FLOWS.md 209행]** `[모집 (n 디나르)]`을 누르면 확인 절차 없이 즉시 돈이 차감되고 병력이 추가된다.
- **어긋난 규칙 / UX**: `R4`, `U2`, `U3`
- **고치는 방향**: `모집` 버튼 폭을 넓히고(예: 280 이상), 각 탭에 담은 인원 수 또는 합계 인원을 표시하며 결제 전 확인을 둔다.

#### B-10. [중] 병영 머리의 지위 이름과 잠금 문구의 지위 번호가 이어지지 않고, 잠금 안내가 빨간색임
- **화면 ID / 캡처**: `NFR-S08` — [NFR-S08_T2_locked_tier.png](shots/NFR-S08_T2_locked_tier.png)
- **위치**: 상단 머리 첫 줄(x 160~740, y 125~145)과 카드 하단 잠금 문구(x 820~1110, y 635~655)
- **보이는 내용**: **[캡처 확인]** 머리 첫 줄은 `지위 전사 (점수 60)`처럼 지위 이름만 적혀 있는 반면, 잠금 안내는 `지위 5 이상에서 열립니다.`처럼 지위 번호만 적혀 있다. `NFR-S01`~`S08` 어느 화면에도 `전사`가 몇 단계인지(지위 3), 지위 5까지 몇 점이 더 필요한지 안내가 없어 잠금 해제 목표를 알 수 없다. 또한 잠긴 칸 안내는 흐린 색을 쓰도록 한 `R21`과 달리 빨간색으로 표시된다.
- **어긋난 규칙 / UX**: `U3`, `U6`, `R21`
- **고치는 방향**: 머리에 `지위 3 전사 (점수 60)`처럼 단계 번호를 함께 적고, 잠금 안내를 `지위 5(지휘관, 150점) 이상에서 열립니다.`로 고쳐 흐린 색으로 표시한다.

#### B-11. [중] NFR 치트 화면의 고른 세력 버튼이 초록색(마우스 올림 색과 동일)이고 현재 지위 표시가 없음
- **화면 ID / 캡처**: `NFR-S14` — [NFR-S14_T1_cheat.png](shots/NFR-S14_T1_cheat.png), [X_T2_found_nation_fail_message.png](shots/X_T2_found_nation_fail_message.png), [X_T2_founding_notice_faint.png](shots/X_T2_founding_notice_faint.png)
- **위치**: 왼쪽 카드 세력 버튼 13개(x 100~845, y 130~530), `지위 바로 정하기` 버튼 7개(x 120~860, y 605~710), 오른쪽 카드 머리(x 950~1480, y 130~150)
- **보이는 내용**: **[캡처 확인]** 고른 세력 버튼(`싱갈 부족`, `바클레이 제국`)이 붉은 글자가 아니라 초록 글자로 표시되어 엔진의 마우스 올림 강조 색과 구분되지 않는다([X_T2_founding_notice_faint.png](shots/X_T2_founding_notice_faint.png)에서 고른 `[바클레이 제국]`과 마우스가 올라간 `[즉시 건국 (가까운 거점)]`이 똑같은 초록색). 또한 `지위 1`~`지위 7` 버튼과 오른쪽 카드 머리(`바클레이 제국: 국가, 지위 점수 0, 관계 -10`) 어디에도 현재 지위 단계가 표시되지 않는다.
- **어긋난 규칙 / UX**: `R7`, `R21`, `U3`
- **고치는 방향**: 고른 세력 버튼을 붉은 글자로 바꾸고, 오른쪽 머리에 현재 지위(번호·이름)를 적으며 해당하는 `지위 n` 버튼도 강조한다.

#### B-12. [중] 초기화·기본값·선전포고 등 위험 버튼이 붉은 글자로 구분되지 않음
- **화면 ID / 캡처**: `DPL-S18`([DPL-S18_T1_rules.png](shots/DPL-S18_T1_rules.png)), `NFR-S14`([NFR-S14_T1_cheat.png](shots/NFR-S14_T1_cheat.png)), `DPL-S02`·`DPL-S03`([DPL-S02_T1_king_peace_buttons.png](shots/DPL-S02_T1_king_peace_buttons.png), [DPL-S03_T2_nonaggression_20days.png](shots/DPL-S03_T2_nonaggression_20days.png))
- **위치**: `DPL-S18` 왼쪽 아래 `[기본값]`(x 160~455, y 920~975), `NFR-S14` 오른쪽 카드 `[지위 점수 0으로]`·`[이번 주 한도 초기화]`(x 1090~1635, y 530~630), `DPL-S02`·`S03` 오른쪽 아래 `[선전포고]`(x 1430~1755, y 680~730)
- **보이는 내용**:
  - **[캡처 확인]** `DPL-S18`의 `[기본값]`, `NFR-S14`의 `[지위 점수 0으로]`·`[이번 주 한도 초기화]`, `DPL-S02`·`S03`의 `[선전포고]`가 모두 일반 검정 글자로 그려져 위험·초기화 동작이 한눈에 구분되지 않는다(같은 묶음의 [DPL-S26_T1_vassal_title.png](shots/DPL-S26_T1_vassal_title.png)는 `[문화권 기본 칭호 사용]`에 붉은 글자를 적용함. 참고로 [NFR-S13_T1_settings.png](shots/NFR-S13_T1_settings.png)의 `[기본값]`은 캡처 시점에 마우스가 올라가 초록색이라 평소 글자색을 캡처만으로 판정할 수 없다).
  - **[흐름 자료 확인: UX_FLOWS.md 115·213행]** `DPL-S18`과 `NFR-S13`의 `[기본값]`은 확인 없이 즉시 모든 설정을 되돌린다(`NFR-S13`은 `치트 사용`·`무료 모집`까지 알림 없이 끔).
- **어긋난 규칙 / UX**: `R10`, `U2`
- **고치는 방향**: `기본값`·`지위 점수 0으로`·`이번 주 한도 초기화`·`선전포고` 버튼의 글자색을 붉은색으로 통일하고, `NFR-S13`의 `기본값` 글자색도 함께 확인·수정한다.

#### B-13. [중] 설정 화면 복귀 버튼(`닫기` vs `완료`)과 `Esc: 닫기` 안내가 규칙·실제 동작과 불일치
- **화면 ID / 캡처**: `DPL-S18`([DPL-S18_T1_rules.png](shots/DPL-S18_T1_rules.png)), `NFR-S13`([NFR-S13_T1_settings.png](shots/NFR-S13_T1_settings.png)), `DPL-S15`([DPL-S15_T1_no_lords.png](shots/DPL-S15_T1_no_lords.png)), `DPL-S12`~`S14`([DPL-S12_T2_no_tribute.png](shots/DPL-S12_T2_no_tribute.png)), `NFR-S14`([NFR-S14_T1_cheat.png](shots/NFR-S14_T1_cheat.png))
- **위치**: 각 화면 하단 바(y 915~975) 오른쪽 복귀 버튼 및 가운데 `Esc: 닫기` 문구
- **보이는 내용**:
  - **[캡처 확인]** 설정 화면인 `DPL-S18`(`외교 규칙`)과 `NFR-S13`(`중립 국가 지위와 모집 설정`)의 오른쪽 끝 버튼이 `완료`가 아니라 `닫기`이다(`R21`은 설정 화면 `완료`, 다른 모드 설정 화면도 `완료`). 또한 하위 화면인 `DPL-S18`·`NFR-S13`·`NFR-S14`의 `[닫기]`는 앞 화면 복귀를 뜻하지만, `DPL-S01`·`DPL-S15`·`NFR-S01`의 `[닫기]`는 메뉴 복귀를 뜻해 같은 버튼 이름의 의미가 화면마다 다르다.
  - **[캡처 확인 + UX_FLOWS.md 93~95행]** `DPL-S15`(`영주 전령`)는 왼쪽 `[외교로]`, 오른쪽 `[닫기]`, 가운데 `Esc: 닫기`가 놓여 있는데, 실제로 `Esc`를 누르면 `[닫기]`(메뉴 복귀)가 아니라 `[외교로]`(외교 화면 복귀)로 동작한다. `DPL-S12`~`S14`(`강화 조건`)도 오른쪽 버튼은 `[취소]`인데 가운데 안내는 `Esc: 닫기`로 적혀 있다.
- **어긋난 규칙 / UX**: `R21`, `R11`, `U1`, `U5`
- **고치는 방향**: 설정 화면은 `완료`, 앞 화면으로 돌아가는 하위 화면은 `뒤로` 또는 목적지 이름(`외교로`·`현황으로`)으로 통일하고, `Esc` 안내 문구를 실제 `Esc` 동작(`Esc: 외교로`·`Esc: 취소`·`Esc: 완료`)과 일치시킨다.

#### B-14. [중] 외교 화면 나라 목록 뒤 어두운 바탕판 누락 및 `전쟁` 빨강과 선택 빨강 혼동
- **화면 ID / 캡처**: `DPL-S01`~`DPL-S06`·`DPL-S09` — [DPL-S01_T1_no_selection.png](shots/DPL-S01_T1_no_selection.png), [DPL-S02_T1_king_peace_buttons.png](shots/DPL-S02_T1_king_peace_buttons.png), [DPL-S03_T2_nonaggression_20days.png](shots/DPL-S03_T2_nonaggression_20days.png), [DPL-S04_T1_war_peace_terms_button.png](shots/DPL-S04_T1_war_peace_terms_button.png), [DPL-S05_T2_envoy_away.png](shots/DPL-S05_T2_envoy_away.png), [DPL-S06_T1_own_nation.png](shots/DPL-S06_T1_own_nation.png), [DPL-S09_T2_four_treaties.png](shots/DPL-S09_T2_four_treaties.png), [X_T2_selected_row_red.png](shots/X_T2_selected_row_red.png)
- **위치**: 왼쪽 나라 목록 영역(x 105~955, y 165~415)
- **보이는 내용**:
  - **[캡처 확인]** 양 끝이 둥근 목록 줄 버튼 묶음 뒤에 흑갈색 바탕판이 없고 밝은 양피지 카드 위에 그대로 놓여 있다(같은 목록 줄 부품을 쓰는 [DPL-S23_T1_dfes_rules_button.png](shots/DPL-S23_T1_dfes_rules_button.png)는 흑갈색 바탕판을 깔아 뚜렷하게 대조됨).
  - **[캡처 확인]** 고른 나라 이름(`살레온 왕국` 등)이 빨간색인데, 고르지 않은 줄의 `전쟁` 상태 글자(`바쿠스 제국`)도 같은 빨간색이라 [DPL-S01_T1_no_selection.png](shots/DPL-S01_T1_no_selection.png)(미선택)나 [DPL-S02_T1_king_peace_buttons.png](shots/DPL-S02_T1_king_peace_buttons.png)(다른 나라 선택)에서 어느 줄을 골랐는지 시선이 분산된다. 한편 오른쪽 상세의 `우리 쪽과: 전쟁`([DPL-S04_T1_war_peace_terms_button.png](shots/DPL-S04_T1_war_peace_terms_button.png))은 검정 글자로 처리되어 색 기준도 일관되지 않다.
- **어긋난 규칙 / UX**: `R6`, `R21`, `R7`
- **고치는 방향**: 나라 목록 뒤에 DFES와 같은 흑갈색 바탕판을 추가하고, `전쟁` 상태 글자는 선택 빨강과 구분되는 짙은 주황·갈색으로 바꾼다.

#### B-15. [중] 강화 조건 공물 `-`/`+` 방향 안내 부재, 가진 돈·확인 누락, `요구할 영지` 색 의미 충돌
- **화면 ID / 캡처**: `DPL-S12`·`DPL-S13` — [DPL-S12_T2_no_tribute.png](shots/DPL-S12_T2_no_tribute.png), [DPL-S12_T2_tribute_we_pay.png](shots/DPL-S12_T2_tribute_we_pay.png), [DPL-S13_T2_demand_fief_red.png](shots/DPL-S13_T2_demand_fief_red.png)
- **위치**: 상단 `공물` 카드(x 230~1690, y 145~375), 가운데 `요구할 영지` 카드(x 230~1690, y 400~625)
- **보이는 내용**:
  - **[캡처 확인]** `공물` 카드에 `[-5천]`, `[-1천]`, `[+1천]`, `[+5천]` 버튼만 있고 부호 방향 설명이 없다. [DPL-S12_T2_tribute_we_pay.png](shots/DPL-S12_T2_tribute_we_pay.png)에서 `[+5천]`을 누르면 빨간 글자로 `우리가 5000 디나르를 준다`가 되어, 일반적인 `+`(받기/이득) 직관과 반대라 헷갈린다. 버튼 쌍 사이의 중앙 공백도 약 430px로 지나치게 벌어져 있다.
  - **[캡처 확인 + UX_FLOWS.md 109행]** 최대 5만 디나르 공물과 `넘겨줄 영지`를 걸 수 있는데도 현재 `가진 돈`이 화면에 보이지 않으며, `[사절 보내기]`에 확인 절차가 없다.
  - **[캡처 확인]** `요구할 영지`의 `세즈`는 우리가 받는 영지인데도 빨간색으로 표시되어, 바로 위 공물의 빨간색(우리가 돈을 줌)과 의미가 충돌하며 `R21`(빨강은 고른 것과 위험 버튼만)과도 어긋난다.
- **어긋난 규칙 / UX**: `U2`, `U3`, `R21`
- **고치는 방향**: 버튼에 `받기`/`주기` 안내를 붙이고 `가진 돈` 표시 및 영지·공물 양도 시 확인 절차를 추가하며, `요구할 영지` 글자색을 초록·검정으로 구분한다.

#### B-16. [중] 외교 선물·마을 기부·조약 사절의 사전 정보·확인 부족 및 기부 제한 문구 오류
- **화면 ID / 캡처**: `DPL-S02`·`DPL-S05`·`DPL-S09`·`DPL-S21` — [DPL-S02_T1_king_peace_buttons.png](shots/DPL-S02_T1_king_peace_buttons.png), [DPL-S05_T2_envoy_away.png](shots/DPL-S05_T2_envoy_away.png), [DPL-S09_T2_four_treaties.png](shots/DPL-S09_T2_four_treaties.png), [DPL-S21_T2_village_donate_option.png](shots/DPL-S21_T2_village_donate_option.png), [T2_DPL-G10_village_donate_limit_overlap.png](shots/T2_DPL-G10_village_donate_limit_overlap.png), [X_T1_gift_notice_lines_on_parchment.png](shots/X_T1_gift_notice_lines_on_parchment.png)
- **위치**: 외교 화면 오른쪽 아래 `사절 보내기`·`군주에게 선물`(x 1000~1810, y 565~820), 마을 메뉴 하단 `주민에게 기부한다 (2천 디나르, 번영)`(x 345~940, y 870~895)
- **보이는 내용**:
  - **[캡처 확인 + UX_FLOWS.md 112~113행]** `군주에게 선물`(`1천 디나르`, `5천 디나르`)과 `주민에게 기부한다 (2천 디나르, 번영)` 모두 확인 없이 즉시 돈이 차감된다. 외교 화면에는 `가진 돈`, `군주와의 개인 관계`, `7일 선물 대기 상태`가 표시되지 않아 [X_T1_gift_notice_lines_on_parchment.png](shots/X_T1_gift_notice_lines_on_parchment.png)에서 왕 울릭 개인 관계는 `0→7` 올랐는데 화면의 `플레이어와의 관계: 100`은 그대로이고, [DPL-S09_T2_four_treaties.png](shots/DPL-S09_T2_four_treaties.png)에서는 `관계 +0`인데도 사전 안내 없이 5천 디나르가 빠져나갔다.
  - **[흐름 자료 확인: G2_FLOW_OBS.md 4절, UX_FLOWS.md 113행]** 마을 **기부**를 7일 안에 다시 눌렀을 때 `기부는`이 아니라 `선물은 7일에 한 번만 보낼 수 있습니다.`가 출력된다. (참고: [T2_DPL-G10_village_donate_limit_overlap.png](shots/T2_DPL-G10_village_donate_limit_overlap.png) 캡처 자체에는 겹치는 알림 문구가 찍히지 않았고 선택지만 초록색 마우스 올림 상태로 보인다.)
  - **[캡처 확인 + G2_FLOW_OBS.md F6]** [DPL-S05_T2_envoy_away.png](shots/DPL-S05_T2_envoy_away.png)의 `사절이 바쿠스 제국에 가 있습니다.`에는 남은 일수와 보낸 제안 종류가 없고, 사절이 나간 동안 다른 모든 나라의 `선전포고` 버튼까지 이유 설명 없이 사라진다(조약 제안도 확인 없이 즉시 출발해 2~4일간 외교 전체가 잠김).
- **어긋난 규칙 / UX**: `U2`, `U3`, `R11`
- **고치는 방향**: 외교 화면에 `가진 돈`·`군주 개인 관계`·`선물 대기일`·`사절 남은 일수`를 표시하고, 마을 기부 7일 제한 문구를 `기부는 7일에 한 번만 할 수 있습니다.`로 분리하며, 사절 외출 중 선전포고 차단 여부·이유를 화면에 명시한다.

#### B-17. [중] 야영 하위 메뉴(`민간 복장`, `병종 공방`)에서 돌아올 때 온 메뉴·버튼 이름과 다른 `행동` 메뉴로 이동
- **화면 ID / 캡처**: `CMP-S02`·`CMP-S01`·`CMP-S03` — [CMP-S02_T1_names_menu.png](shots/CMP-S02_T1_names_menu.png), [X_T1_civilian_outfit_notice_menu.png](shots/X_T1_civilian_outfit_notice_menu.png), [X_T1_civilian_outfit_lands_action_menu.png](shots/X_T1_civilian_outfit_lands_action_menu.png), [CMP-S01_T1_action_menu.png](shots/CMP-S01_T1_action_menu.png), [CMP-S03_T1_mod_functions.png](shots/CMP-S03_T1_mod_functions.png)
- **위치**: 야영 하위 메뉴 복귀 흐름 전체
- **보이는 내용**:
  - **[캡처 확인 + G2_FLOW_OBS.md F2·F3]** `이름, 깃발, 복장` 메뉴(`CMP-S02`)의 다른 4개 항목은 닫으면 `CMP-S02`로 돌아오지만, `민간 복장 설정.`만 장비 화면 뒤 안내 메뉴([X_T1_civilian_outfit_notice_menu.png](shots/X_T1_civilian_outfit_notice_menu.png))의 `계속...`을 누르면 `CMP-S02`가 아니라 상위 `행동` 메뉴([X_T1_civilian_outfit_lands_action_menu.png](shots/X_T1_civilian_outfit_lands_action_menu.png))로 이동한다.
  - **[흐름 자료 확인: G2_FLOW_OBS.md F1, UX_FLOWS.md 102행]**(PCTF 복귀 캡처는 이번 묶음에 없음) `모드 기능` 메뉴(`CMP-S03`) → `병종 공방 (PCTF)` 메인 화면에서 하단 `야영 메뉴로` 버튼을 누르면 `야영 메뉴`도, 온 곳인 `모드 기능` 메뉴도 아닌 `행동` 메뉴(`어떤 행동을 하시겠습니까?`)가 열린다.
- **어긋난 규칙 / UX**: `U1` (들어가는 길과 나오는 길, 버튼 이름과 목적지 불일치)
- **고치는 방향**: 민간 복장 안내 메뉴의 복귀 대상과 PCTF 복귀 대상을 각각 온 하위 메뉴(`menu_camp_names`·`menu_camp_mods`)로 고치거나 버튼 이름을 실제 목적지와 맞춘다.

#### B-18. [중] NFR 치트 `즉시 건국 (가까운 거점)` 실패 문구가 실제 원인과 어긋나고 대상 거점 미리보기·확인이 없음
- **화면 ID / 캡처**: `NFR-S14` — [X_T2_found_nation_fail_message.png](shots/X_T2_found_nation_fail_message.png), [NFR-S14_T1_cheat.png](shots/NFR-S14_T1_cheat.png)
- **위치**: 왼쪽 아래 알림 구역(x 35~590, y 840~890), 오른쪽 카드 `[즉시 건국 (가까운 거점)]` 버튼(x 1090~1635, y 225~270)
- **보이는 내용**:
  - **[캡처 확인 + CAPTURE_MAP.md 187행]** `싱갈 부족`에서 `[즉시 건국 (가까운 거점)]`을 눌렀는데, 건국 실패 안내 대신 `영웅 부대 부르기`의 오류 문구(`이 나라의 영웅 부대를 부를 수 없습니다. (영웅이 포로이거나 부대 없이 머묾)`)가 그대로 뜬다.
  - **[흐름 자료 확인: G2_FLOW_OBS.md 4절]** DFES가 켜져 있는데 영웅 부대가 지도에 없는 상황에서도 `건국하지 못했습니다. (DFES가 꺼져 있거나 세력이 남아 있지 않음)`가 떠 원인을 오도한다.
  - **[흐름 자료 확인: UX_FLOWS.md 216행]** 누르면 어느 거점이 넘어가는지 미리 알 수 없고 확인 없이 즉시 거점이 넘어간다.
- **어긋난 규칙 / UX**: `U2` (실패 까닭 정확성, 되돌릴 수 없는 동작 확인·미리보기)
- **고치는 방향**: `즉시 건국`의 실패 원인을 `DFES 꺼짐`·`영웅 부대 없음/포로`·`대상 거점 없음`으로 분리해 안내하고, 넘어갈 거점 이름을 미리 보여 준다.

#### B-19. [중] NFR 치트 버튼 위치·체크박스 이름이 OSO 설정 화면 방식과 불일치
- **화면 ID / 캡처**: `NFR-S13`·`NFR-S02` — [NFR-S13_T1_settings.png](shots/NFR-S13_T1_settings.png), [NFR-S02_T1_cheat_button.png](shots/NFR-S02_T1_cheat_button.png)
- **위치**: `NFR-S13` 오른쪽 위 체크박스 `치트 사용 (현황 화면에 치트 버튼)`(x 1230~1710, y 145~175) 및 `NFR-S02` 하단 바 왼쪽 두 번째 `[치트]` 버튼(x 460~735, y 920~975)
- **보이는 내용**: **[캡처 확인 + SCREENS.md OSO2-S06a, UX_FLOWS.md 253행]** NFR은 `치트 사용`을 켰을 때 `[치트]` 버튼이 설정 화면(`NFR-S13`)이 아니라 상위 현황 화면(`NFR-S02`)에 생겨 설정을 닫고 나가야 치트 화면을 열 수 있으며, 체크박스 이름도 괄호 설명이 붙은 `치트 사용 (현황 화면에 치트 버튼)`으로 오른쪽 위에 놓여 있다. OSO는 설정 화면에 `[치트]` 버튼이 바로 놓여 있어 `R22`(OSO·OMCS·NFR에서 칸 이름·자리·치트 버튼 방식 통일)와 어긋난다.
- **어긋난 규칙 / UX**: `R22`, `U5`
- **고치는 방향**: `치트 사용` 체크박스를 켰을 때 설정 화면(`NFR-S13`)에 `[치트]` 버튼을 바로 표시하고 칸 이름과 자리를 OSO·OMCS와 맞춘다.

#### B-20. [중] 지도 영주 대화에서 모드가 추가한 선물·병영 선택지 3줄이 작별 줄 아래에 숨어 있음
- **화면 ID / 캡처**: `DPL-S22`·`NFR-S17` — **캡처 없음** ([G2_FLOW_OBS.md](work/G2_FLOW_OBS.md) F9 근거)
- **위치**: 지도에서 영주 부대와 만남 대화 선택지 목록 맨 아래(작별 줄 `이만 물러가겠소.` 아래)
- **보이는 내용**: **[흐름 자료 확인: G2_FLOW_OBS.md F9]** DPL 선물 2줄(`작은 선물을 드리고 싶습니다. (1천 디나르)`, `귀한 선물을… (3천 디나르)`)과 NFR 병영 1줄(`<나라> 병영에서 병력을 청하러 왔습니다.`)이 작별 줄 `이만 물러가겠소.` 아래에 붙어 있어 목록을 스크롤해야만 보인다. 처음 쓰는 플레이어가 해당 기능을 발견하기 어렵다.
- **어긋난 규칙 / UX**: `U6`, `U1`
- **고치는 방향**: 영주 대화에 추가한 선택지 3줄을 작별 선택지(`이만 물러가겠소.`) 바로 위로 삽입한다.

#### B-21. [중] 외교 규칙 화면에 비-ASCII 기호(`×`) 사용 및 하단 안내 줄이 왼쪽 아래 알림 구역(R5)에 진입
- **화면 ID / 캡처**: `DPL-S18` — [DPL-S18_T1_rules.png](shots/DPL-S18_T1_rules.png)
- **위치**: 둘째 줄 `드’샤르`(x 400~480, y 225~245), 하단 안내 첫째·둘째 줄(x 175~1120, y 725~775)
- **보이는 내용**:
  - **[캡처 확인]** 하단 첫째 안내 줄 `건국한 나라는 영지 수 × 3명(최대 30명)까지 공용 예비 영주 120명에서 영주를 받습니다.`에 ASCII `x`가 아닌 비-ASCII 곱셈 기호 `×`가 들어가 있다(둘째 체크박스 `드’샤르`의 둥근 따옴표 `’`는 원본 세력명 표기와 같으나 비-ASCII).
  - **[캡처 확인]** 하단 둘째 안내 줄 `규칙은 다음 날부터 적용됩니다. 끈 규칙은 이미 일어난 전쟁과 조약을 되돌리지 않습니다.`가 x 175~1070, y ~765px에 자리해 엔진 알림 구역(x 38~690, y 750~900) 안으로 들어간다.
- **어긋난 규칙 / UX**: `R2`, `R5`
- **고치는 방향**: `×`를 ASCII `x`로 고치고, 하단 안내 두 줄을 y 740px 위쪽(또는 x 700px 오른쪽)으로 옮긴다.

#### B-22. [중] 중립 국가 지위 현황 화면에 기능 켜짐/꺼짐 표시와 DFES 활성화 안내가 없음
- **화면 ID / 캡처**: `NFR-S01`·`NFR-S02` — [NFR-S01_T1_status_default.png](shots/NFR-S01_T1_status_default.png), [NFR-S02_T1_cheat_button.png](shots/NFR-S02_T1_cheat_button.png)
- **위치**: 화면 오른쪽 위 머리 구역(비어 있음) 및 하단 안내 두 줄(x 720~1510, y 755~800)
- **보이는 내용**:
  - **[캡처 확인 + SCREENS.md NFR-S05]** 현황 화면 어디에도 NFR 기능 자체가 켜져 있는지 꺼져 있는지 표시되지 않는다(바로 위 메뉴의 DFES 현황 [DPL-S23_T1_dfes_rules_button.png](shots/DPL-S23_T1_dfes_rules_button.png)는 오른쪽 위에 `사용 정지`를 명확히 표시).
  - **[캡처 확인]** 기본값에서 DFES가 꺼져 있어 13개 세력이 모두 `중립`으로 보이는데, 하단 안내는 `그 나라가 국가이고...`라고만 적어 처음 쓰는 사용자가 `중립 세력 국가화 (현황과 설정)`에서 먼저 켜야 한다는 경로를 화면에서 알기 어렵다.
- **어긋난 규칙 / UX**: `U3`, `U6`
- **고치는 방향**: 오른쪽 위 머리에 NFR 켜짐/꺼짐 상태를 표시하고, 국가화된 세력이 없거나 DFES가 꺼져 있을 때 `중립 세력 국가화`에서 켜도록 안내를 덧붙인다.

---

### 등급: 하 (8건)

#### B-23. [하] 외교 화면 오른쪽 버튼 정렬 비대칭, 숨김 버튼 공백, 우리 나라 빈 구분선
- **화면 ID / 캡처**: `DPL-S02`·`DPL-S03`·`DPL-S04`·`DPL-S06` — [DPL-S02_T1_king_peace_buttons.png](shots/DPL-S02_T1_king_peace_buttons.png), [DPL-S03_T2_nonaggression_20days.png](shots/DPL-S03_T2_nonaggression_20days.png), [DPL-S04_T1_war_peace_terms_button.png](shots/DPL-S04_T1_war_peace_terms_button.png), [DPL-S06_T1_own_nation.png](shots/DPL-S06_T1_own_nation.png)
- **위치**: 오른쪽 패널 하단 `사절 보내기`·`군주에게 선물` 영역(x 1000~1810, y 560~820)
- **보이는 내용**: **[캡처 확인]** `DPL-S03`에서 `불가침`이 숨겨지자 `무역`·`방위`·`동맹`이 왼쪽으로 붙지 않고 오른쪽에 쏠려 1번 자리가 비어 보인다. `DPL-S02`·`S03`의 `[선전포고]`는 오른쪽 아래에 치우쳐 있고(`[동맹]`·`[5천 디나르]`와 오른쪽 끝선도 어긋남), `DPL-S04`의 `[강화 조건]`은 왼쪽에 붙어 있다. `DPL-S06`(우리 나라)에서는 아래에 버튼이 없는데도 y ~560 가로 구분선만 빈 공간에 남아 있다.
- **어긋난 규칙 / UX**: 정렬·여백 일관성
- **고치는 방향**: 보이는 조약 버튼을 왼쪽부터 차례로 배치하고, `선전포고`·`강화 조건`·선물 버튼의 좌우 기준선을 맞추며, 우리 나라 선택 시 아래 구분선을 숨긴다.

#### B-24. [하] NFR 현황 무료 모드 `[모집]` 13개 및 치트 오른쪽 카드 버튼 10개가 세로 간격 없이 맞닿음
- **화면 ID / 캡처**: `NFR-S03`·`NFR-S14` — [NFR-S03_T2_free_mode_status.png](shots/NFR-S03_T2_free_mode_status.png), [NFR-S14_T1_cheat.png](shots/NFR-S14_T1_cheat.png)
- **위치**: `NFR-S03` 오른쪽 열 `[모집]` 버튼 13개(x 1635~1805, y 165~735), `NFR-S14` 오른쪽 카드 버튼 10개(x 1090~1635, y 175~680)
- **보이는 내용**: **[캡처 확인]** 세로로 늘어선 버튼들 사이 간격이 0px에 가까워 위아래 테두리와 그림자가 맞닿아 답답해 보인다(`NFR-S14` 왼쪽 세력 버튼 13개는 약 6px 여백이 있어 대비됨).
- **어긋난 규칙 / UX**: `R4` (간격·맞닿음)
- **고치는 방향**: 버튼 높이를 2~4px 줄이거나 줄 간격을 조금 넓혀 위아래 버튼 사이에 여백을 둔다.

#### B-25. [하] NFR 설정 화면의 영웅 보충 안내 문구가 `가신 보충` 아래에 좁은 간격으로 배치됨
- **화면 ID / 캡처**: `NFR-S13` — [NFR-S13_T1_settings.png](shots/NFR-S13_T1_settings.png)
- **위치**: 카드 맨 아래 `가신 보충: 정예 확률 (%)` 바로 아래(x 245~1020, y 695~715)
- **보이는 내용**: **[캡처 확인]** `영웅 보충의 특수 비율은 100에서 상위와 최상위 비율을 뺀 나머지입니다.`가 관련 항목(`영웅 보충: 최상위 비율 (%)`) 아래가 아니라 `가신 보충: 정예 확률 (%)` 바로 아래에 약 6px 간격으로 바짝 붙어 있다.
- **어긋난 규칙 / UX**: 정렬·정보 구조
- **고치는 방향**: 해당 안내 줄을 `영웅 보충: 최상위 비율 (%)` 바로 아래로 옮기거나 `가신 보충` 아래 여백을 15~20px 확보한다.

#### B-26. [하] NFR 무료 모집 치트 안내 문구가 빨간색으로 표시됨
- **화면 ID / 캡처**: `NFR-S03`·`NFR-S07`·`NFR-S11` — [NFR-S03_T2_free_mode_status.png](shots/NFR-S03_T2_free_mode_status.png), [NFR-S07_T2_upper_tab_13_rows.png](shots/NFR-S07_T2_upper_tab_13_rows.png), [NFR-S11_T2_free_recruit.png](shots/NFR-S11_T2_free_recruit.png)
- **위치**: `NFR-S03` 하단 안내(x 720~1510, y 760~785), `NFR-S07`·`S11` 머리 첫 줄(x 160~650, y 125~145)
- **보이는 내용**: **[캡처 확인]** 치트 무료 모집 안내 문구가 빨간색으로 그려져 있어 `R21`(붉은 글자는 고른 것과 위험 버튼에만) 기준과 어긋난다.
- **어긋난 규칙 / UX**: `R21`
- **고치는 방향**: 치트 활성 상태 안내는 짙은 주황이나 짙은 녹색 등 선택·위험 빨강과 구분되는 색으로 바꾼다.

#### B-27. [하] 병영 모집 목록에 영어 약자 `Lv`가 남아 있음
- **화면 ID / 캡처**: `NFR-S06`·`NFR-S07`·`NFR-S08`·`NFR-S11` — [NFR-S06_T2_recruit_open_tab.png](shots/NFR-S06_T2_recruit_open_tab.png), [NFR-S07_T2_upper_tab_13_rows.png](shots/NFR-S07_T2_upper_tab_13_rows.png), [NFR-S08_T2_locked_tier.png](shots/NFR-S08_T2_locked_tier.png), [NFR-S11_T2_free_recruit.png](shots/NFR-S11_T2_free_recruit.png)
- **위치**: 병영 목록 각 병종 줄의 레벨 표기(x 535~605, x 1380~1450, y 310~620)
- **보이는 내용**: **[캡처 확인]** 모든 병종 줄에 한글 `레벨` 대신 영어 약자 `Lv`(예: `Lv 15`, `Lv 26`, `Lv 45`)가 쓰였다.
- **어긋난 규칙 / UX**: 문구(영어 잔재)
- **고치는 방향**: 열 제목 `레벨`을 두고 숫자만 적거나 `레벨 15`로 한글화한다.

#### B-28. [하] 강화 조건 화면 `[이전]`·`[다음]` 오른쪽 끝선 불일치 및 하단 안내의 R5 경계 걸침
- **화면 ID / 캡처**: `DPL-S12`·`DPL-S13`·`DPL-S14` — [DPL-S12_T2_no_tribute.png](shots/DPL-S12_T2_no_tribute.png), [DPL-S12_T2_tribute_we_pay.png](shots/DPL-S12_T2_tribute_we_pay.png), [DPL-S13_T2_demand_fief_red.png](shots/DPL-S13_T2_demand_fief_red.png), [DPL-S14_T2_from_diplomacy_send_envoy.png](shots/DPL-S14_T2_from_diplomacy_send_envoy.png)
- **위치**: `요구할 영지`·`넘겨줄 영지`의 `[이전]`·`[다음]` 버튼(x 1060~1475, y 545~815)과 카드 아래 안내 줄(x 620~1300, y 860~880)
- **보이는 내용**: **[캡처 확인]** `[다음]` 버튼 오른쪽 끝선(x ~1475)이 위 `공물` 카드의 `[+5천]` 끝선(x ~1590)과 어긋나고, 아래 안내 줄 `사절이 2~4일 뒤 답을 가져옵니다. 공물은 받아들여질 때 냅니다.`의 왼쪽 시작(x ~620, y ~865)이 `R5` 알림 구역 오른쪽 끝(x 690, y 750~900)에 살짝 걸린다.
- **어긋난 규칙 / UX**: `R5`, 정렬
- **고치는 방향**: `[이전]`·`[다음]` 오른쪽 끝선을 `[+5천]`에 맞추고, 하단 안내 줄을 x 700px 오른쪽으로 옮긴다.

#### B-29. [하] DFES 현황 화면 하단 `[외교 규칙]` 버튼에만 아이콘 없음
- **화면 ID / 캡처**: `DPL-S23` — [DPL-S23_T1_dfes_rules_button.png](shots/DPL-S23_T1_dfes_rules_button.png)
- **위치**: 하단 바 왼쪽 두 번째 `[외교 규칙]` 버튼(x 495~770, y 920~975)
- **보이는 내용**: **[캡처 확인]** 같은 하단 바의 `[규칙 설정]`(톱니 아이콘)과 `[닫기]`(X 아이콘)에는 왼쪽에 아이콘이 붙어 있으나 새로 추가된 `[외교 규칙]` 버튼에만 아이콘이 없다(위치·간격·크기는 겹침 없이 정상).
- **어긋난 규칙 / UX**: 시각 일관성
- **고치는 방향**: `[외교 규칙]` 왼쪽에도 저울 아이콘을 두거나 하단 바 버튼 아이콘 규칙을 맞춘다.

#### B-30. [하] 외교 화면에서 선전포고 확인 뒤 지도 복귀 시 원본 선전포고 알림 메뉴 중복 노출
- **화면 ID / 캡처**: `DPL-S10` — [DPL-S10_T2_war_confirm.png](shots/DPL-S10_T2_war_confirm.png) (지도 알림 메뉴는 캡처 없음, [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md) F8 근거)
- **위치**: 선전포고 확인 뒤 지도로 나간 직후
- **보이는 내용**: **[흐름 자료 확인: G2_FLOW_OBS.md F8]** 외교 화면에서 `선전포고` → `확인`을 눌러 이미 전쟁 상태가 적용됐는데도 지도로 나가면 원본 선전포고 알림 메뉴가 한 번 더 뜬다.
- **어긋난 규칙 / UX**: `U3` (중복 알림)
- **고치는 방향**: 외교 화면의 선전포고 실행 경로에서는 원본 중복 알림 메뉴가 추가로 쌓이지 않게 한다.

---

## 2. 지적 없음 · 캡처 없음 · 엔진/원본 화면 구분

### 지적 없음 (캡처로 확인한 화면·상태 기준)
- `CMP-S01` ([CMP-S01_T1_action_menu.png](shots/CMP-S01_T1_action_menu.png)): 화면 배치·문구 **지적 없음** (PCTF 복귀 흐름 F1은 B-17 참고).
- `CMP-S03` / `NFR-S18` ([CMP-S03_T1_mod_functions.png](shots/CMP-S03_T1_mod_functions.png), [NFR-S18_T1_mod_functions_option.png](shots/NFR-S18_T1_mod_functions_option.png)): 화면 배치·문구 **지적 없음**.
- `DPL-S26` ([DPL-S26_T1_vassal_title.png](shots/DPL-S26_T1_vassal_title.png)): T1 상태 화면 자체 **지적 없음** (T2 상태는 캡처 없음; 버튼 순서는 3절 참고).
- `DPL-S27` ([DPL-S27_T1_banner_selection.png](shots/DPL-S27_T1_banner_selection.png)): 원본 깃발 선택 화면, T1 상태 **지적 없음** (T2 상태는 캡처 없음).
- `NFR-S04` ([NFR-S04_T2_nation_row.png](shots/NFR-S04_T2_nation_row.png)): 국가 줄(`바클레이 제국`) 자체 겹침·잘림 없이 **지적 없음** (`정예 전사`·숫자 최대 폭 갈래는 캡처 없음).
- `NFR-S05` ([NFR-S05_T2_neutral_rows.png](shots/NFR-S05_T2_neutral_rows.png)): 중립 줄 자체 **지적 없음**.
- `NFR-S20` ([NFR-S20_T2_castle_outside_option.png](shots/NFR-S20_T2_castle_outside_option.png)): 추가된 `<나라> 병영 (지위에 따른 모집)` 선택지 배치·문구 **지적 없음**.

### 캡처 없음 (추측으로 지적하지 않음)
- **DPL (15개 화면 ID)**: `DPL-S07`(국왕 아님), `DPL-S08`(군주 없음), `DPL-S11`(나라 19줄 최대), `DPL-S16`(영주 목록), `DPL-S17`(영주 고름), `DPL-S19`(AI 조약 제안 메뉴), `DPL-S20`(원본 강화 제안 메뉴), `DPL-S22`(영주·귀부인 대화 — F9 관찰만 B-20 기재), `DPL-S25`(지도 세력 색, 불확실), `DPL-S28`(원수 선출), `DPL-S29`~`S32`(은퇴 및 보고서 관계 화면 3종, 불확실).
- **NFR (7개 화면 ID)**: `NFR-S09`(한도 다 씀), `NFR-S10`(조건 미달 3종), `NFR-S12`(합계 최대값), `NFR-S15`(치트 꺼짐 자동 닫힘), `NFR-S16`(`menu_nfr_open`), `NFR-S17`(영주 대화 — F9 관찰만 B-20 기재), `NFR-S19`(도시 메뉴).
- **부분 미캡처 갈래**: `DPL-S03`(동맹 버튼 0개), `DPL-S09`(6개 이상 `외 n개`), `DPL-S12`(초록 `상대가 n 디나르를 준다`·50000), `DPL-S14`(상대 제안 `조건 제시`), `DPL-S21`(도시 메뉴·기부 숨김), `DPL-S24`(강화 수락·공물 모자람), `DPL-S26`·`DPL-S27`(T2 예비 영주·새 영웅 추가 상태), `NFR-S04`(`정예 전사`·숫자 최대 폭), `NFR-S05`(NFR 꺼짐 상태).

### 엔진(게임 본체) · 원본/바탕 모듈 화면 및 알림 구분
- [X_T2_budget_menu_notice_overlap.png](shots/X_T2_budget_menu_notice_overlap.png): **게임 원본 `주간 예산` 화면** 위에 엔진 알림 로그(원본 + 타 모드 OSO·OMCS 주간 정산 파란 줄)가 겹친 장면이다. 본 묶음(DPL·CMP·NFR)의 화면 결함이 아니며 엔진 알림 누적 특성이다.
- [X_T1_relation_notice_minus120.png](shots/X_T1_relation_notice_minus120.png): **원본 모듈(PoP) 지도 알림**(`농민 반란군이(가) 당신을 덜 좋게 봅니다 (-20). 현재 -120.`)이다. `NFR-S01` 현황 화면에서 `농민 반란군` 관계가 `-100`으로 나오는 것은 엔진의 세력 관계 저장 범위(-100~100)에 따른 정상 표시다.
- [X_T1_civilian_outfit_notice_menu.png](shots/X_T1_civilian_outfit_notice_menu.png): **바탕 모듈(Immersive Pendor + PoP 한글화)의 민간 복장 안내 메뉴**이다. 이 화면 안의 `’civilian’`·`인벤토리` 문구는 바탕 모듈 번역이며, 본 보고서는 이 메뉴 뒤 복귀 경로(B-17)만 지적했다.
- [DPL-S26_T1_vassal_title.png](shots/DPL-S26_T1_vassal_title.png)·[DPL-S27_T1_banner_selection.png](shots/DPL-S27_T1_banner_selection.png): 원본 모듈 화면(DPL-S26은 기존 단계에서 공통 틀로 재정리).
- [DPL-S21_T2_village_donate_option.png](shots/DPL-S21_T2_village_donate_option.png) 상단 마을 설명의 어색한 줄바꿈(`...토지가 / 의 소유라는...`), [NFR-S20_T2_castle_outside_option.png](shots/NFR-S20_T2_castle_outside_option.png) 상단의 `있습니다.성문` 띄어쓰기 누락, `드’샤르 공국` 세력명 표기, 그리고 [X_T1_gift_notice_lines_on_parchment.png](shots/X_T1_gift_notice_lines_on_parchment.png)·[NFR-S21_T2_rank_change_box.png](shots/NFR-S21_T2_rank_change_box.png)의 흰색 `당신은 ...디나르을(를) 잃었습니다.` 및 형광 초록 관계 알림은 모두 원본 게임/PoP 한글화 문구다.

---

## 3. 참고 (취향·다듬기 의견)

- **우리 나라의 `관계 100` 표기 (`DPL-S01`·`DPL-S06`)**: 플레이어 자신의 나라(`펜도르 왕국`) 줄에 `관계 100`과 상세 `플레이어와의 관계: 100`이 나오는데, 자기 나라 행은 `-`로 비우거나 생략하면 더 깔끔하다.
- **`DPL-S26` 하단 버튼 순서**: 기존 단계에서 재정리된 `봉신 칭호 설정` 화면은 `[지정한 칭호 사용]`·`[문화권 기본 칭호 사용]`(빨강)·`[닫기]` 순서로, `R21`의 되돌리기 버튼 왼쪽 배치와 다르다(DPL 변경 범위 밖).
- **`CMP-S03` 메뉴 이름 짝 맞춤**: 바로 위 `중립 세력 국가화 (현황과 설정)`처럼 `중립 국가 지위와 모집 (현황과 설정)`으로 괄호 설명을 맞추면 처음 쓰는 사람이 설정 위치를 더 빨리 찾는다.
- **`NFR-S03` 가로 행 시선 추적**: 13줄 전체에 오른쪽 끝 `[모집]` 버튼이 생길 때 왼쪽 나라 이름과 오른쪽 `[모집]` 버튼 사이 거리가 멀어, 옅은 가로 구분선이나 짝수 줄 음영이 있으면 줄을 잘못 누를 위험이 줄어든다.
- **화면 재생성 반응 시간 (`G2_FLOW_OBS.md` 3절)**: 버튼 1회 클릭마다 화면이 다시 그려지며 약 3초가 걸리므로, 여러 번 클릭해야 하는 `DPL-S12` 공물·영지 조절이나 `NFR-S14` 치트 반복 조작에서는 체감 대기 시간이 길다.

---

## 4. 검수 요약 표

### 전체 집계

| 항목 | 수치 / 내용 |
| --- | --- |
| 본 캡처 수 | **55장** (`shots/` 폴더 PNG 55장 전체 확인) |
| 지적 수 (합계 / 상 / 중 / 하) | **총 30건** — 상 **4건** / 중 **18건** / 하 **8건** |

### 규칙·UX 관점별 지적 수 *(복수 규칙 해당 건 중복 집계)*

| 규칙 / 관점 | 지적 수 | 해당 지적 번호 |
| --- | --- | --- |
| `R1` (게임 버튼만 사용) | 1 | B-07 |
| `R2` (한글·ASCII만) | 1 | B-21 |
| `R4` (겹침·잘림·맞닿음) | 3 | B-01, B-09, B-24 |
| `R5` (왼쪽 아래 알림 구역 회피) | 2 | B-21, B-28 |
| `R6` (목록 줄 뒤 흑갈색 바탕판) | 1 | B-14 |
| `R7` (고른 버튼·줄·탭 표시) | 3 | B-07, B-11, B-14 |
| `R10` (위험 버튼 붉은 글자) | 1 | B-12 |
| `R11` (버튼 이름·용어 통일) | 2 | B-13, B-16 |
| `R20` (확인 패널 위로 아래 화면 비침) | 1 | B-01 |
| `R21` (공통 틀·버튼 이름·색 규칙·단위) | 9 | B-01, B-07, B-08, B-10, B-11, B-13, B-14, B-15, B-26 |
| `R22` (치트 칸·버튼 일관성) | 1 | B-19 |
| `R3`·`R8`·`R9`·`R12`~`R19`·`R23` | 0 | — (`R15`·`R16`은 본 묶음 대상 외) |
| `U1` (들어가는 길과 나오는 길) | 5 | B-03, B-05, B-13, B-17, B-20 |
| `U2` (되돌리기·확인·실패 까닭) | 6 | B-01, B-09, B-12, B-15, B-16, B-18 |
| `U3` (상태 알림·가독성·정확성) | 9 | B-02, B-04, B-09, B-10, B-11, B-15, B-16, B-22, B-30 |
| `U4` (조작) | 2 | B-03, B-05 |
| `U5` (모드 간 일관성) | 2 | B-13, B-19 |
| `U6` (처음 쓰는 사람) | 4 | B-08, B-10, B-20, B-22 |
| 기타 (조사 병기·영어 잔재·정렬·시각 일관성) | 5 | B-06, B-23, B-25, B-27, B-29 |

### 가장 중요한 지적 5건

| 순위 | 번호 | 등급 | 화면 ID | 핵심 내용 |
| --- | --- | --- | --- | --- |
| 1 | **B-01** | 상 | `DPL-S10` | 선전포고 확인 창 위로 뒤 목록·조약·버튼이 비쳐 겹치고, 뒤 줄 클릭으로 전쟁 중인 나라까지 대상이 바뀜(`R20`, `R4`, `R21`, `U2`) |
| 2 | **B-02** | 상 | `NFR-S14`·`DPL-S02`/`S09`·`NFR-S21` | 밝은 양피지 위 옅은 하늘색·연분홍 모드 알림 글자가 배경에 묻혀 읽을 수 없음(`U3`) |
| 3 | **B-03** | 상 | `NFR-S21` | 패배 메뉴 위에 뜬 중립 국가 지위 변경 알림 창이 마우스 `[확인]` 클릭으로 닫히지 않음(`U1`, `U4`, `F12`) |
| 4 | **B-04** | 상 | `DPL-S09` | 건국 직후 새 국가의 30일 휴전이 4개 왕국과의 `무역 (10일)` 조약으로 잘못 해석·표시됨(`U3`) |
| 5 | **B-05** | 중 | `DPL-S13` | 강화 조건 `요구할 영지`의 `[이전]` 버튼이 앞 거점이 아니라 다음 거점으로 이동함(`U1`, `U4`, `F5`) |
