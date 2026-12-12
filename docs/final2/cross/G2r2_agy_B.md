# 2차 최종 검수 G2(수정 전 화면·UX 검수) 보고서 — 묶음 B: 외교(DPL)·중립 국가(NFR)

- 검수 대상: `shots/` 폴더 PNG 36장(1920 × 1009) 전수 및 대조 자료([SCREENS.md](work/SCREENS.md), [RULES2.md](work/RULES2.md), [UX_FLOWS.md](work/UX_FLOWS.md), [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md), [FEATURES.md](context/FEATURES.md))
- 표기 원칙: **캡처 직접 관찰**, **흐름 자료(`G2_FLOW_OBS_R2.md`·`UX_FLOWS.md`) 관찰**, **추정**을 구분해 적었으며, 엔진·원본 모듈(PoP·pandol) 화면 동작은 별도 표시했다.

---

## 1. 캡처 전수 확인 표 (36장)

| # | 캡처 파일 | 화면 ID | 화면·상태 확인 결과 | 지적 번호 |
| --- | --- | --- | --- | --- |
| 1 | [DPL-G10_T3_town_donate.png](shots/DPL-G10_T3_town_donate.png) | `DPL-S21` | 레이븐스턴 도시 메뉴 9줄, 겹침·스크롤 없음. 확인 없음·돈 표기·효과 일부 누락 | B-17, B-21 |
| 2 | [DPL-G11_T2_village_emer_now_barclay_donate_line.png](shots/DPL-G11_T2_village_emer_now_barclay_donate_line.png) | `DPL-S21` | 에메르 마을 메뉴 8줄, 그림 아래 배치 정상. 확인 없음·돈 표기·효과 일부 누락 | B-17, B-21 |
| 3 | [DPL-G18_T2_treaty_log_after_accept.png](shots/DPL-G18_T2_treaty_log_after_accept.png) | `DPL-G18` | 원본 이벤트 메뉴(`무너진 길가 사당`). 조약 체결 로그는 캡처 프레임에 미표시(흐름 자료 근거 조사 병기 3회) | B-14 |
| 4 | [DPL-G19_T2_terms_accepted_log.png](shots/DPL-G19_T2_terms_accepted_log.png) | `DPL-S20` | 이어 뜬 멜리틴 제국 강화 제안 메뉴(`은(는)` 원본). 앞선 강화 수락 로그는 캡처 프레임에 미표시 | B-14 |
| 5 | [DPL-G19_T2_terms_filled.png](shots/DPL-G19_T2_terms_filled.png) | `DPL-S12`~`S14` | 파이어즈베인 강화 조건 입력 상태. `이전` 역방향 미동작(흐름 자료), 공물 부호·확인 없음·조사 병기·색·`Esc: 닫기` | B-02, B-08, B-18, B-21 |
| 6 | [DPL-G19_T2_terms_jatu_heavy.png](shots/DPL-G19_T2_terms_jatu_heavy.png) | `DPL-S12`~`S14` | 자투 강화 조건(`30000`, `용기방패 성`). 동일 결함 + 받침 없는 이름 `자투와(과)의` | B-02, B-08, B-18, B-21 |
| 7 | [DPL-G19_T2_terms_rejected_log.png](shots/DPL-G19_T2_terms_rejected_log.png) | `DPL-S20` | 자투 강화 제안 메뉴 복귀 상태(`은(는)` 원본). 거절 로그는 캡처 프레임에 미표시(창 없이 로그만 출력) | B-14 |
| 8 | [DPL-G19_T2_terms_screen.png](shots/DPL-G19_T2_terms_screen.png) | `DPL-S12`~`S14` | 파이어즈베인 강화 조건 초기 상태. 공물 `-`/`+` 방향 안내 없음·조사 병기·`Esc: 닫기` | B-02, B-08, B-18, B-21 |
| 9 | [DPL-S07_T3_not_king.png](shots/DPL-S07_T3_not_king.png) | `DPL-S07` | 외교(국왕 아님). 목록 줄 뒤 흑갈색 바탕판 없음, 하단 `외교 규칙` 치우침, 선물 정보·확인 없음 | B-05, B-17, B-21 |
| 10 | [DPL-S19_T2_offer_menu.png](shots/DPL-S19_T2_offer_menu.png) | `DPL-S19` | 드'샤르 방위 조약 제안 메뉴. `을(를)` 조사 병기, 기한·참전 의무 미안내, 연속 메뉴 오클릭, 제목·깃발 없음 | B-14, B-22 |
| 11 | [DPL-S20_T2_peace_offer_jatu.png](shots/DPL-S20_T2_peace_offer_jatu.png) | `DPL-S20` | 자투 강화 제안 메뉴 3줄. 화면 배치 자체 **지적 없음**(`자투은(는)`·호버 색은 원본; 연속 메뉴 흐름은 B-14) | 지적 없음(화면) |
| 12 | [DPL-S20_T2_peace_offer_three.png](shots/DPL-S20_T2_peace_offer_three.png) | `DPL-S20` | 파이어즈베인 강화 제안 메뉴 3줄. 화면 배치 자체 **지적 없음**(`왕국은(는)`·호버 색은 원본; 연속 메뉴 흐름은 B-14) | 지적 없음(화면) |
| 13 | [DPL-S22_T3_gift_refused_no_money.png](shots/DPL-S22_T3_gift_refused_no_money.png) | `DPL-S22` | 돈 부족 선물 거절(`지금은 받지 않겠소.`). 7일 대기와 구분 불가, 실패 사유 로그 프레임 미표시 | B-13 |
| 14 | [DPL-S22_T3_king_gift_lines.png](shots/DPL-S22_T3_king_gift_lines.png) | `DPL-S22` | 왕 그레고리 4세 대화. 선물 2줄이 `이만 물러가겠소.` 뒤에 붙어 7번째 줄 하단 반 잘림 | B-11, B-21 |
| 15 | [DPL-S29_T1_retirement.png](shots/DPL-S29_T1_retirement.png) | `DPL-S29` | 원본 은퇴 화면(T1). 겹침·잘림·깨짐 없음(T2 캡처 없음) | 지적 없음 |
| 16 | [DPL-S30_T1_faction_relations.png](shots/DPL-S30_T1_faction_relations.png) | `DPL-S30` | 원본(pandol) `각 국가와의 관계`(T1). 화면 자체 정상(`뒤로.` 원본). 여는 곳·기본 꺼짐 안내 불일치 | B-24 |
| 17 | [DPL-S31_T1_lord_relations_bottom.png](shots/DPL-S31_T1_lord_relations_bottom.png) | 원본 보고서 | 원본 PoP 보고서 메뉴 하단(스크롤바 그림 겹침·상단 줄 반 잘림은 엔진 동작) | 지적 없음 |
| 18 | [DPL-S31_T1_lord_relations_top.png](shots/DPL-S31_T1_lord_relations_top.png) | 원본 보고서 | 원본 PoP 보고서 메뉴 상단(스크롤바 그림 겹침·하단 줄 반 잘림은 엔진 동작) | 지적 없음 |
| 19 | [DPL-S31_T1_lords_by_faction.png](shots/DPL-S31_T1_lords_by_faction.png) | `DPL-S31` | 원본(pandol) 살레온 영주 관계 5열(T1). 화면 자체 정상(`뒤로.` 원본, T2 캡처 없음) | B-24(경로) |
| 20 | [DPL-S31_T1_player_faction_lords_gap.png](shots/DPL-S31_T1_player_faction_lords_gap.png) | `DPL-S31` | 펜도르 왕국 영주 관계. 1행 1~4열 빈칸 밀림, 2명뿐인데 스크롤바 생성 | B-15, B-24 |
| 21 | [DPL-S32_T1_faction_relations_report.png](shots/DPL-S32_T1_faction_relations_report.png) | `DPL-S32` | 원본(pandol) 타국 관계(T1). `와(과)`·`뒤로.`는 원본(pandol) 문구(T2 캡처 없음) | B-24(경로) |
| 22 | [DPL-S32_T1_relations_report_bottom.png](shots/DPL-S32_T1_relations_report_bottom.png) | 원본 보고서 | 원본 PoP 보고서 세력 관계 메뉴 하단(엔진 스크롤 동작) | 지적 없음 |
| 23 | [DPL-S32_T1_relations_report_top.png](shots/DPL-S32_T1_relations_report_top.png) | 원본 보고서 | 원본 PoP 보고서 세력 관계 메뉴 상단(엔진 스크롤 동작) | 지적 없음 |
| 24 | [DPL-S_T2_enemy_lord_dialog_gift_lines_at_war.png](shots/DPL-S_T2_enemy_lord_dialog_gift_lines_at_war.png) | `DPL-S22` | 전쟁 중 적 영주(`레가투스 클레온`) 대화에 선물 2줄 노출 + 작별 줄 뒤 배치·7번째 줄 반 잘림 | B-11, B-12, B-21 |
| 25 | [DPL-S_T2_looted_village_donate_line_under_picture.png](shots/DPL-S_T2_looted_village_donate_line_under_picture.png) | `DPL-S21` | 약탈당한 마을 메뉴에서 `주민에게 기부한다 (2천 디나르, 번영)` 뒷부분이 그림 밑에 깔려 판독 불가 | B-01 |
| 26 | [DPL-S_T2_own_castle_menu_donate_line_no_garrison.png](shots/DPL-S_T2_own_castle_menu_donate_line_no_garrison.png) | `DPL-S21` | 플레이어 소유 `마라스 성` 메뉴에 `주민에게 기부한다 (2천 디나르, 번영)` 잘못 노출 | B-09, B-21 |
| 27 | [DPL-S_T2_town_menu_scrolled_leave_pushed_below.png](shots/DPL-S_T2_town_menu_scrolled_leave_pushed_below.png) | `DPL-S21` | 살레온 도시 메뉴 11줄로 스크롤 발생, `떠난다`가 첫 화면 아래로 밀림 | B-10 |
| 28 | [NFR-G08_T3_no_room.png](shots/NFR-G08_T3_no_room.png) | `NFR-S11`, `S06` | `부대 남은 자리 0명`에 수량 상자 미잠금 + 모순된 실패 문구 2줄(흐름 자료), 고른 탭 `일반`, `Lv`, `닫기` | B-04, B-06, B-19, B-25 |
| 29 | [NFR-G08_T3_partial.png](shots/NFR-G08_T3_partial.png) | `NFR-S11`, `S06` | 부분 모집 직후 자리 0 화면(알림 로그는 캡처 프레임 미표시). 고른 탭 `일반`, 자리 0 미잠금, `Lv` | B-04, B-06, B-19, B-25 |
| 30 | [NFR-G21_T2_off_castle_menu.png](shots/NFR-G21_T2_off_castle_menu.png) | `NFR-S20` | NFR 끔 상태의 사바도르 성 바깥 메뉴. 병영 선택지 정상 숨김(`있습니다.성문`은 원본 문구) | 지적 없음 |
| 31 | [NFR-G29_T2_barracks_dfes_off_castle_outside.png](shots/NFR-G29_T2_barracks_dfes_off_castle_outside.png) | `NFR-S06` | DFES 끔 상태에서 바클레이 병영 정상 열림. 고른 탭 `일반` R1·R7, `Lv`, 열 머리글·단위 없음 | B-04, B-19 |
| 32 | [NFR-G29_T2_dfes_status_off_label.png](shots/NFR-G29_T2_dfes_status_off_label.png) | `DPL-S23` | DFES 현황(`사용 정지`). DPL이 더한 `[외교 규칙]` 버튼만 아이콘 없음·폭 불일치, `꺼짐` 표기 | B-20 |
| 33 | [NFR-G29_T2_status_dfes_off_nation_stays.png](shots/NFR-G29_T2_status_dfes_off_nation_stays.png) | `NFR-S02`, `S04`, `S05` | DFES 끔 상태 NFR 현황(바클레이 유지). `[치트]` 버튼 위치 R22 불일치, 켜짐/꺼짐 표시 없음 | B-16, B-23 |
| 34 | [NFR-G29_T2_status_dfes_on_baseline.png](shots/NFR-G29_T2_status_dfes_on_baseline.png) | `NFR-S02`, `S04`, `S05` | DFES 켬 기준선 NFR 현황. `[치트]` 버튼 위치 R22 불일치, 켜짐/꺼짐 표시 없음 | B-16, B-23 |
| 35 | [NFR-S09_T2_tier_used_up.png](shots/NFR-S09_T2_tier_used_up.png) | `NFR-S09` | 바클레이 상위 탭 한도 소진 상태. 고른 탭 `상위` R1·R7, `Lv`, 열 머리글·단위 없음 | B-04, B-19 |
| 36 | [NFR-S12_T2_sum_many_rows.png](shots/NFR-S12_T2_sum_many_rows.png) | `NFR-S12` | 여러 탭 합계 상태. `[모집 (9447 디나르)]` 글자 테두리 침범, 타 탭 선택 미표시·확인 없음, 고른 탭 `상위`, `Lv` | B-03, B-04, B-07, B-19 |

### 캡처 시점·미확인 범위 메모
- **로그 미표시 캡처 6장**: `DPL-G18_T2_treaty_log_after_accept.png`, `DPL-G19_T2_terms_accepted_log.png`, `DPL-G19_T2_terms_rejected_log.png`, `DPL-S22_T3_gift_refused_no_money.png`, `NFR-G08_T3_partial.png`, `NFR-G08_T3_no_room.png`에는 왼쪽 아래 엔진 알림 줄이 캡처 프레임 안에 찍혀 있지 않다(캡처 전 사라졌거나 해당 프레임에 미출력). 따라서 알림 문구·겹침 관련 근거는 `G2_FLOW_OBS_R2.md`와 `UX_FLOWS.md` 기록으로 명시하고 캡처 직접 관찰과 구분했다.
- **캡처 없음(추측으로 지적하지 않음)**:
  - DPL: `DPL-S01`~`S06`, `DPL-S08`~`S11`(19줄 최대 목록·선전포고 확인 창 포함), `DPL-S15`~`S18`(영주 전령·외교 규칙), `DPL-S24`(외교 알림 창), `DPL-S25`(지도 색), `DPL-S26`~`S28`, `DPL-S29`~`S32`의 T2(예비 영주·새 영웅 포함) 상태.
  - NFR: `NFR-S01`, `NFR-S03`, `NFR-S07`(13줄 최대 탭), `NFR-S08`(잠긴 등급), `NFR-S10`(조건 미달), `NFR-S13`(설정 화면), `NFR-S14`~`S17`(치트·영주 대화), `NFR-S18`~`S19`, `NFR-S21`(지위 변경 알림 창).

---

## 2. 결함 지적 목록

### 등급: 상 (2건)

#### B-01 | 등급: 상
- **화면 ID / 캡처**: `DPL-S21` — [DPL-S_T2_looted_village_donate_line_under_picture.png](shots/DPL-S_T2_looted_village_donate_line_under_picture.png)
- **화면 안 위치**: 가운데 아래 선택지 첫째 줄(`x≈350~930px, y≈655~680px`)과 불탄 마을 그림(`x≈450~1900px, y≈330~740px`) 겹침 구역.
- **관찰**:
  - (직접 관찰) 약탈당한 마을(`마을은 약탈당했습니다. 불타 버린 집 사이를 지나자 몇 안 남은 주민들이 흩어집니다.`)에서 일반 마을 선택지가 모두 숨겨지며 선택지가 두 줄만 남고, 첫 줄 `주민에게 기부한다 (2천 디나르, 번영)`가 그림 높이로 올라가 뒷부분 `나르, 번영)`이 불탄 집의 검은 외곽선과 어두운 채색 아래 완전히 깔려 읽을 수 없다.
  - (직접 관찰 + `G2_FLOW_OBS_R2.md:275`) 촌장·모병·보급품·마을 지원 등 다른 주민 행위가 모두 숨겨지는 약탈 마을인데도 주민 기부 선택지가 약탈 여부를 거르지 않아 그대로 노출된다.
- **어긋난 규칙 / UX**: `R4`(글자와 그림이 겹쳐 판독 불가), `U6`(약탈 마을 문맥과 모순되는 선택지 노출)
- **고치는 방향**: 마을 기부 선택지 표시 조건에 약탈당하지 않은 정상 마을 조건을 추가해 약탈 마을에서는 숨긴다.

#### B-02 | 등급: 상
- **화면 ID / 캡처**: `DPL-S13` — [DPL-G19_T2_terms_filled.png](shots/DPL-G19_T2_terms_filled.png), [DPL-G19_T2_terms_screen.png](shots/DPL-G19_T2_terms_screen.png), [DPL-G19_T2_terms_jatu_heavy.png](shots/DPL-G19_T2_terms_jatu_heavy.png)
- **화면 안 위치**: 가운데 카드(`요구할 영지`)의 `이전` 버튼(`x≈1060~1245px, y≈550~600px`)과 아래 카드(`넘겨줄 영지`)의 `이전` 버튼(`x≈1060~1245px, y≈765~815px`).
- **관찰**:
  - (직접 관찰) 두 영지 카드에 각각 `이전`·`다음` 버튼이 나란히 배치되어 있다.
  - (흐름 자료 `G2_FLOW_OBS_R2.md:210`) `이전`을 눌러도 이전 영지로 돌아가지 않고 `다음`과 똑같이 앞으로만 넘어간다(`야빅스홀름 → 이전 → 발롱브레 → 다음 → 센더폴 → 다음 → 빈드홀름 → 이전 → 하이클리프 성`, `dpl_ui.py:222~223`에서 두 버튼이 같은 정방향 순환 함수를 호출). 지나친 거점으로 돌아가려면 목록 끝까지 한 바퀴 돌거나 `취소` 뒤 다시 열어야 한다.
- **어긋난 규칙 / UX**: `U1`(버튼 이름과 실제 동작이 반대, 의도와 다른 조작 유발)
- **고치는 방향**: `이전` 버튼 이벤트를 역방향 순환으로 분리해 직전 거점으로 돌아가게 고친다.

---

### 등급: 중 (15건)

#### B-03 | 등급: 중
- **화면 ID / 캡처**: `NFR-S12` — [NFR-S12_T2_sum_many_rows.png](shots/NFR-S12_T2_sum_many_rows.png)
- **화면 안 위치**: 하단 바 실행 버튼 `모집 (9447 디나르)`(`x≈1010~1445px, y≈920~980px`).
- **관찰**:
  - (직접 관찰) 합계가 네 자리(`9447`)일 뿐인데도 버튼 왼쪽 첫 글자 `모`가 어두운 갈색 왼쪽 테두리 위로 겹쳐 침범하고, 오른쪽 `)`도 오른쪽 테두리에 거의 닿아 있다.
  - (추정) 최상위·특수 병종이나 다수 병력을 골라 합계가 5~6자리(`100000 디나르` 이상)가 되면 양옆 글자가 버튼 바깥으로 삐져나가거나 테두리에 가려질 가능성이 높다.
- **어긋난 규칙 / UX**: `R4`(글자와 버튼 테두리 겹침, 버튼 안 글자가 버튼 폭에 비해 김)
- **고치는 방향**: `모집 (n 디나르)` 버튼 폭을 넓히거나 버튼 글자 크기를 줄여 큰 금액도 안쪽 여백을 유지하게 한다.

#### B-04 | 등급: 중
- **화면 ID / 캡처**: `NFR-S06`, `NFR-S09`, `NFR-S11`, `NFR-S12` — [NFR-G08_T3_no_room.png](shots/NFR-G08_T3_no_room.png), [NFR-G08_T3_partial.png](shots/NFR-G08_T3_partial.png), [NFR-G29_T2_barracks_dfes_off_castle_outside.png](shots/NFR-G29_T2_barracks_dfes_off_castle_outside.png), [NFR-S09_T2_tier_used_up.png](shots/NFR-S09_T2_tier_used_up.png), [NFR-S12_T2_sum_many_rows.png](shots/NFR-S12_T2_sum_many_rows.png)
- **화면 안 위치**: 병영 화면 상단 등급 탭 줄(`y≈235~285px`, `일반` `x≈350~405px` 또는 `상위` `x≈735~790px`).
- **관찰**:
  - (직접 관찰) 고르지 않은 탭 셋은 갈색 테두리 게임 버튼으로 표시되면서, 현재 고른 탭(`일반` 또는 `상위`)만 버튼 그림 없이 일반 검은 글자로 덩그러니 떠 있다. 붉은 글자도 눌린 버튼 모양도 아니라 탭 묶음에서 한 칸이 비어 보이고 단순 머리글처럼 읽힌다.
- **어긋난 규칙 / UX**: `R1`(글자만 있는 탭 형태), `R7`(고른 탭을 붉은 글자나 눌린 모양으로 표시하지 않음), `R21`
- **고치는 방향**: 고른 등급 탭도 게임 버튼 틀을 그대로 두고 글자색만 빨강으로 표시해 선택 상태를 드러낸다.

#### B-05 | 등급: 중
- **화면 ID / 캡처**: `DPL-S07` — [DPL-S07_T3_not_king.png](shots/DPL-S07_T3_not_king.png)
- **화면 안 위치**: 왼쪽 나라 목록 줄 버튼 5개 묶음 뒤(`x≈110~950px, y≈165~345px`).
- **관찰**:
  - (직접 관찰) 양 끝이 둥근 목록 줄 버튼 5개(`살레온 왕국`~`바쿠스 제국`) 뒤에 흑갈색 어두운 바탕판이 깔리지 않고 밝은 양피지 색 카드 위에 그대로 놓여 있다. 똑같은 줄 버튼 부품을 쓰는 DFES 현황([NFR-G29_T2_dfes_status_off_label.png](shots/NFR-G29_T2_dfes_status_off_label.png))에는 흑갈색 바탕판이 깔려 있어 시각적 대비와 마감 차이가 뚜렷하다.
- **어긋난 규칙 / UX**: `R6`(목록 줄 버튼 묶음 뒤 어두운 바탕판 누락)
- **고치는 방향**: 외교 화면 왼쪽 나라 목록 줄 묶음 뒤에 `prsnt_dfes`와 같은 흑갈색 바탕판을 추가한다.

#### B-06 | 등급: 중
- **화면 ID / 캡처**: `NFR-S11`, `NFR-S06` — [NFR-G08_T3_no_room.png](shots/NFR-G08_T3_no_room.png), [NFR-G08_T3_partial.png](shots/NFR-G08_T3_partial.png)
- **화면 안 위치**: 머리 셋째 줄(`부대 남은 자리 0명`, `y≈195px`)과 병종 목록 수량 입력칸 5개(`x≈785~910px, y≈305~535px`).
- **관찰**:
  - (직접 관찰) `부대 남은 자리 0명`으로 더는 모집할 수 없는 상태인데도 수량 상자 5개가 그대로 활성화되어 있고, 한도 소진 화면(`NFR-S09`)처럼 자리 부족을 알리는 문구가 목록 안에 없다.
  - (흐름 자료 `G2_FLOW_OBS_R2.md:139`) 이 상태에서 첫 줄에 `5`를 넣고 `모집`을 누르면 한 명도 모집되지 않는데도 `부대 자리나 이번 주 한도가 모자라 일부만 모집합니다.`와 `모집할 병력을 고르십시오.` 두 줄이 동시에 출력되어 사실과 다른 모순된 실패 원인을 알려 준다(캡처 프레임에는 알림 줄 미표시).
- **어긋난 규칙 / UX**: `U2`(실패 까닭 오표시), `U3`(모집 불가 상태 미표시)
- **고치는 방향**: `부대 남은 자리`가 0이면 수량 상자를 숨기고 `부대에 남은 자리가 없습니다.` 문구를 띄우며, 모집 스크립트에서도 실제 모집 인원이 0일 때 자리 부족 사유 한 줄만 알린다.

#### B-07 | 등급: 중
- **화면 ID / 캡처**: `NFR-S12` — [NFR-S12_T2_sum_many_rows.png](shots/NFR-S12_T2_sum_many_rows.png)
- **화면 안 위치**: 등급 탭 줄(`y≈235~285px`)과 하단 실행 버튼 `모집 (9447 디나르)`(`x≈1010~1445px, y≈920~980px`).
- **관찰**:
  - (직접 관찰) 현재 `상위` 탭에서 고른 수량은 `5×267 + 7×656 = 5927 디나르`(12명)인데, 하단 버튼은 보이지 않는 `일반` 탭의 40명(3,520 디나르)까지 합쳐 `모집 (9447 디나르)`로 표시한다. 그러나 `[일반]` 탭 버튼에 선택 인원 표식이 없고, 화면 어디에도 총 모집 인원(`52명`)이나 "다른 탭 수량이 함께 모집된다"는 안내가 없다.
  - (흐름 자료 `UX_FLOWS.md:209`, `G2_FLOW_OBS_R2.md:161`) `모집`을 누르면 확인 절차 없이 즉시 모든 탭의 병력이 모집되고 돈이 차감된다.
- **어긋난 규칙 / UX**: `U2`(확인·미리보기 없이 돈과 병력 즉시 변경), `U3`(숨겨진 탭 선택 상태·총 인원 미표시)
- **고치는 방향**: 수량이 들어 있는 탭에 인원 수를 붙이거나(예: `일반 (40)`) 하단에 전체 선택 인원 요약을 두고, 유료 모집 시 확인 패널을 추가한다.

#### B-08 | 등급: 중
- **화면 ID / 캡처**: `DPL-S12`, `DPL-S13`, `DPL-S14` — [DPL-G19_T2_terms_screen.png](shots/DPL-G19_T2_terms_screen.png), [DPL-G19_T2_terms_filled.png](shots/DPL-G19_T2_terms_filled.png), [DPL-G19_T2_terms_jatu_heavy.png](shots/DPL-G19_T2_terms_jatu_heavy.png)
- **화면 안 위치**: 첫째 카드 `공물` 버튼 줄(`-5천`·`-1천` `x≈330~745px`, `+1천`·`+5천` `x≈1175~1590px, y≈295~345px`)과 하단 실행 버튼(`조건 제시`, `x≈1050~1410px, y≈920~980px`).
- **관찰**:
  - (직접 관찰) 초기 화면(`DPL-G19_T2_terms_screen.png`)은 `공물 없음` 아래에 `-5천`·`-1천`·`+1천`·`+5천`만 보여 어느 쪽이 요구이고 어느 쪽이 지급인지 알 수 없다.
  - (직접 관찰 + `G2_FLOW_OBS_R2.md:59`) `-5천`을 누르면 `상대가 5000 디나르를 준다`(우리 이득, 초록)가 되고 `+5천`을 누르면 `우리가 5000 디나르를 준다`(우리 지출, 빨강)가 되어 플레이어 자금 증감 직관과 부호가 반대다.
  - (직접 관찰 + `UX_FLOWS.md:109-110`) 화면에 플레이어 현재 소지금이 표시되지 않으며, 최대 5만 디나르 지급이나 아군 거점(`넘겨줄 영지: 칼렌다인 성`) 양도 같은 되돌릴 수 없는 조건을 걸고도 `조건 제시`·`사절 보내기`에 확인 절차가 없다.
- **어긋난 규칙 / UX**: `U2`(확인 없이 돈·영지 변동), `U3`(현재 소지금 미표시), `U6`(부호 의미 미안내·역직관)
- **고치는 방향**: 공물 버튼에 `상대 요구`·`우리 지급` 라벨을 붙이거나 부호 방향을 직관적으로 바꾸고, 현재 소지금 표시와 지급·양도 조건 포함 시 확인 창을 추가한다.

#### B-09 | 등급: 중
- **화면 ID / 캡처**: `DPL-S21` — [DPL-S_T2_own_castle_menu_donate_line_no_garrison.png](shots/DPL-S_T2_own_castle_menu_donate_line_no_garrison.png)
- **화면 안 위치**: `마라스 성` 메뉴 아래에서 둘째 선택지(`x≈345~935px, y≈865~895px`).
- **관찰**:
  - (직접 관찰) `당신은 마라스 성에 있습니다. 이 성에는 주둔군이 없습니다.` 메뉴에 **`주민에게 기부한다 (2천 디나르, 번영)`** 선택지가 노출되어 있다. 워밴드에서 성 내부 메뉴도 `menu_town`을 공용으로 쓰기 때문에 발생한 현상으로 보이며(추정: `menu_town` 조건에서 성 거점을 제외하지 않음), 성에는 주민과 도시 번영 체계가 없고 [FEATURES.md](context/FEATURES.md#L270)도 도시·마을 메뉴 전용으로 정의했다.
- **어긋난 규칙 / UX**: `U1`(엉뚱한 거점 메뉴에 선택지 노출), `U6`(성에서 의미가 맞지 않는 `주민`·`번영` 선택지)
- **고치는 방향**: `menu_town` 기부 선택지 조건에 현재 거점이 도시(`spt_town`)일 때만 보이도록 제한을 추가한다.

#### B-10 | 등급: 중
- **화면 ID / 캡처**: `DPL-S21` — [DPL-S_T2_town_menu_scrolled_leave_pushed_below.png](shots/DPL-S_T2_town_menu_scrolled_leave_pushed_below.png)
- **화면 안 위치**: 살레온 도시 메뉴 선택지 구역(`x≈280~1360px, y≈495~970px`, 스크롤바 포함).
- **관찰**:
  - (직접 관찰 + `G2_FLOW_OBS_R2.md:294`) 원본 9줄에 `쿠알리스 보석 꺼내기 (주머니 14개)`와 `주민에게 기부한다 (2천 디나르, 번영)`이 더해져 총 11줄이 되면서 스크롤바가 생겼고, 맨 아래 `떠난다`가 첫 화면 밖으로 밀려 휠 스크롤 없이는 나갈 수 없다. 또한 스크롤바 위쪽 끝(`x≈1350px, y≈495~545px`)이 도시 그림 하단에 겹친다.
- **어긋난 규칙 / UX**: `U1`(나오는 길 `떠난다`가 첫 화면에서 밀려남), `R4`(스크롤바가 그림 하단과 겹침)
- **고치는 방향**: 도시 메뉴의 추가 선택지를 줄이거나 `주민에게 기부한다`·`보석 꺼내기` 등을 하위 항목으로 묶어 기본 화면에 `떠난다`가 바로 보이게 한다.

#### B-11 | 등급: 중
- **화면 ID / 캡처**: `DPL-S22` — [DPL-S22_T3_king_gift_lines.png](shots/DPL-S22_T3_king_gift_lines.png), [DPL-S_T2_enemy_lord_dialog_gift_lines_at_war.png](shots/DPL-S_T2_enemy_lord_dialog_gift_lines_at_war.png)
- **화면 안 위치**: 대화 화면 하단 선택지 목록 6~7번째 줄(`y≈900~988px`).
- **관찰**:
  - (직접 관찰) DPL의 선물 두 줄(`작은 선물을 드리고 싶습니다. (1천 디나르)`, `귀한 선물을 드리고 싶습니다. (3천 디나르)`)이 작별 선택지(`이만 물러가겠소.` / `이 자리의 이야기는 끝났소. 이만 가겠소.`) **뒤**에 붙어 대화 종료 위치가 중간에 끼어 버렸으며, 7번째 줄 `귀한 선물을 드리고 싶습니다. (3천 디나르)`가 하단 테두리에 세로로 반쯤 잘려 스크롤해야 온전히 읽고 누를 수 있다.
  - (흐름 자료 `UX_FLOWS.md:112`) 선택 시 확인 없이 즉시 돈이 빠져나가며 관계 상승량(+1/+3)과 7일 대기 안내가 없다.
- **어긋난 규칙 / UX**: `R4`(7번째 선택지 하단 반 잘림), `U1`(작별 줄 뒤 배치로 대화 흐름 어긋남), `U2`(확인 없음)
- **고치는 방향**: 선물 선택지를 `선물을 드리고 싶습니다.` 한 줄로 묶어 작별 줄 앞에 두고, 하위 대화에서 금액(관계 상승량·확인 포함)을 고르게 한다.

#### B-12 | 등급: 중
- **화면 ID / 캡처**: `DPL-S22` — [DPL-S_T2_enemy_lord_dialog_gift_lines_at_war.png](shots/DPL-S_T2_enemy_lord_dialog_gift_lines_at_war.png)
- **화면 안 위치**: 전쟁 중인 바쿠스 제국 영주(`레가투스 클레온`) 대화 선택지 6~7번째 줄(`y≈900~988px`).
- **관찰**:
  - (직접 관찰 + `G2_FLOW_OBS_R2.md:263, 276`) 4번째 줄에 `한 번만 말하겠소, 레가투스 클레온! 항복하든가 죽으시오!`가 뜬 전쟁 중 교전 대화인데도 선물 선택지 두 줄이 조건 없이 그대로 나타난다(`SCREENS.md:82`: 조건 블록 없음). 외교 화면(`DPL-S04`)과 도시·마을 기부(`DPL-S21`)가 전쟁 상대(관계 0 미만)를 차단하는 것과 일관되지 않는다.
- **어긋난 규칙 / UX**: `U5`(전쟁 상대 선물·기부 규칙 불일치), `U6`(교전 직전 적 영주에게 선물 제시)
- **고치는 방향**: 영주·귀부인 대화의 선물 선택지에 상대 세력과 평화 상태(관계 0 이상)일 때만 보이도록 조건을 추가한다.

#### B-13 | 등급: 중
- **화면 ID / 캡처**: `DPL-S22` — [DPL-S22_T3_gift_refused_no_money.png](shots/DPL-S22_T3_gift_refused_no_money.png)
- **화면 안 위치**: 오른쪽 위 군주 응답 대화창(`x≈585~1900px, y≈20~615px`, 대사 `지금은 받지 않겠소.`).
- **관찰**:
  - (직접 관찰 + `G2_FLOW_OBS_R2.md:135`, `UX_FLOWS.md:112`) 소지금이 550 디나르뿐이라 1천 디나르 선물을 못 주는 상황인데도, 군주 응답이 7일 대기 거절과 똑같은 `지금은 받지 않겠소.` 한 줄로 나온다. 실제 사유(`돈이 모자랍니다.`)는 금방 사라지는 왼쪽 아래 로그로만 출력되어(이 캡처 프레임에는 보이지 않음) 대화창만 보면 왜 거절당했는지 알 수 없다.
- **어긋난 규칙 / UX**: `U2`(실패 까닭이 대화창에서 구분되지 않음)
- **고치는 방향**: 돈이 부족하면 대화 선택지를 숨기거나 거절 응답 대사를 '돈 부족'과 '7일 대기'로 분리해 명확히 표시한다.

#### B-14 | 등급: 중
- **화면 ID / 캡처**: `DPL-S19`, `DPL-S20`, `DPL-G18`, `DPL-G19` — [DPL-S19_T2_offer_menu.png](shots/DPL-S19_T2_offer_menu.png), [DPL-G18_T2_treaty_log_after_accept.png](shots/DPL-G18_T2_treaty_log_after_accept.png), [DPL-G19_T2_terms_accepted_log.png](shots/DPL-G19_T2_terms_accepted_log.png), [DPL-G19_T2_terms_rejected_log.png](shots/DPL-G19_T2_terms_rejected_log.png)
- **화면 안 위치**: `DPL-S19` 상단 문구(`x≈60~1210px, y≈75~195px`) 및 선택지(`x≈555~725px, y≈655~735px`).
- **관찰**:
  - (직접 관찰) `DPL-S19_T2_offer_menu.png` 첫 줄에 조사 병기 `방위 조약을(를) 제안합니다.`가 있다. 조약 이름 4종(`불가침 조약`·`무역 협정`·`방위 조약`·`동맹`)이 모두 받침으로 끝나 `을` 하나로 쓸 수 있는 문구다.
  - (직접 관찰) 둘째 줄 `받아들이면 관계가 좋아지고, 조약 기한(20일 단위) 동안 서로 전쟁을 하지 않습니다.`는 실제 기한 일수(예: 방위 조약 60일)를 알려 주지 않으며, 방위 조약·동맹 수락 시 발생하는 **자동 참전 의무**([FEATURES.md](context/FEATURES.md#L265))를 전혀 알리지 않는다.
  - (흐름 자료 `G2_FLOW_OBS_R2.md:230`) 원본 강화 제안 메뉴(`DPL-S20`) 직후 DPL 조약 제안 메뉴(`DPL-S19`)가 연속으로 뜰 때 첫 줄(`수락한다`·`받아들인다`)의 좌표가 같아 알림을 넘기던 클릭이 곧바로 수락으로 들어가는 오클릭이 실제로 발생했다.
  - (흐름 자료 `G2_FLOW_OBS_R2.md:197-198, 212`, `UX_FLOWS.md:110` — 해당 3장 캡처 프레임에는 로그 미표시) 조약 체결 기록 문구에도 `펜도르 왕국와(과) 드'샤르 공국이(가) 방위 조약을(를) 맺었습니다.`처럼 조사 병기가 한 문장에 3회 반복되고(`파이어즈베인 왕국이(가)...`도 동일), 상대 제안에 조건 제시가 거절됐을 때 알림 창 없이 사라지는 로그만 쓰고 같은 질문 메뉴로 돌아와 결과를 놓치기 쉽다.
- **어긋난 규칙 / UX**: `R2`(조사 병기), `U2`(연속 메뉴 오클릭·거절 피드백 약함), `U3`, `U6`(조약 기간·참전 의무 미안내)
- **고치는 방향**: 제안·기록 문구의 조사 병기를 정리하고, 조약 제안 문구에 실제 일수와 참전 의무를 명시하며, 조건 제시 거절 시 알림 창을 띄우고 연속 알림 메뉴 오클릭을 방지한다.

#### B-15 | 등급: 중
- **화면 ID / 캡처**: `DPL-S31` — [DPL-S31_T1_player_faction_lords_gap.png](shots/DPL-S31_T1_player_faction_lords_gap.png)
- **화면 안 위치**: `펜도르 왕국 각 영주와의 관계` 본문 1행 1~4열 빈 구역(`x≈80~1480px, y≈130~330px`), 1행 5열(`Velkaressia`, `x≈1490~1750px`), 2행 1열(`영주 불사조 발레리우스`, `x≈70~440px, y≈370~570px`), 오른쪽 스크롤바(`x≈1875px`).
- **관찰**:
  - (직접 관찰) 살레온 왕국 화면([DPL-S31_T1_lords_by_faction.png](shots/DPL-S31_T1_lords_by_faction.png))은 1행 1열부터 차례대로 채워지는 반면, 플레이어 왕국 화면에서는 1행 1~4열이 통째로 비어 있고 5열(오른쪽 끝)에 플레이어 본인(`Velkaressia`, 관계 0)이, 2행 1열에 `영주 불사조 발레리우스`가 놓인다. 표시된 영주가 2명뿐인데도 오른쪽에 긴 스크롤바가 생긴다.
  - (추정) `G2_FLOW_OBS_R2.md:117`에 적힌 대로 원본(pandol) 배치 탓인지 `dpl_ranges.py` 구간 확장이나 OMCS 지휘관 소속 슬롯 4개가 그리지 않고 열 인덱스만 밀어낸 것인지는 코드 확인이 필요하다.
- **어긋난 규칙 / UX**: `R4`(레이아웃 큰 여백 쏠림·불필요한 스크롤바)
- **고치는 방향**: `prsnt_relations_with_lords_by_faction`에서 실제로 그리는 영주만 칸 번호와 컨테이너 높이에 반영하도록 순회 조건을 고친다.

#### B-16 | 등급: 중
- **화면 ID / 캡처**: `NFR-S02` — [NFR-G29_T2_status_dfes_on_baseline.png](shots/NFR-G29_T2_status_dfes_on_baseline.png), [NFR-G29_T2_status_dfes_off_nation_stays.png](shots/NFR-G29_T2_status_dfes_off_nation_stays.png)
- **화면 안 위치**: `중립 국가 지위와 모집` 현황 화면 하단 바 왼쪽 둘째 버튼 `치트`(`x≈460~730px, y≈920~980px`).
- **관찰**:
  - (직접 관찰 + `G2_FLOW_OBS_R2.md:44, 188`, `UX_FLOWS.md:196, 230`) NFR은 `치트 사용`을 켜면 **현황 화면** 하단에 `[치트]` 버튼이 생기지만, OSO는 **설정 화면**(`기사단 요새 설정`) 안에 `[치트]` 버튼이 있다. 치트를 켰을 때 버튼이 놓이는 자리와 방식이 모드마다 다르다.
- **어긋난 규칙 / UX**: `R22`(OSO·OMCS·NFR 간 치트 버튼 방식 불일치), `U5`
- **고치는 방향**: NFR의 `[치트]` 버튼도 설정 화면 안으로 옮기거나 OSO·OMCS·NFR 전체의 치트 버튼 자리를 하나로 통일한다.

#### B-17 | 등급: 중
- **화면 ID / 캡처**: `DPL-S07`, `DPL-S21` — [DPL-S07_T3_not_king.png](shots/DPL-S07_T3_not_king.png), [DPL-G10_T3_town_donate.png](shots/DPL-G10_T3_town_donate.png), [DPL-G11_T2_village_emer_now_barclay_donate_line.png](shots/DPL-G11_T2_village_emer_now_barclay_donate_line.png)
- **화면 안 위치**: 외교 화면 오른쪽 아래 `군주에게 선물` 구역(`x≈1015~1810px, y≈770~825px`)·하단 바 `[외교 규칙]` 버튼(`x≈540~840px, y≈920~980px`) 및 도시·마을 메뉴 `주민에게 기부한다` 줄.
- **관찰**:
  - (직접 관찰 + `UX_FLOWS.md:112-113`) 외교 화면 어디에도 플레이어 소지금, 선물 시 오르는 관계(+1/+6), 7일 대기 상태가 보이지 않으며 버튼 클릭 시 확인 없이 즉시 돈이 빠져나간다. 도시·마을의 `주민에게 기부한다 (2천 디나르, 번영)`도 관계 상승(+2)과 7일 대기가 빠졌고 확인 없이 즉시 2,000 디나르를 지출한다.
  - (직접 관찰) `DPL-S07_T3_not_king.png` 하단 바에서 국왕 전용 `영주 전령` 버튼이 빠지며 `[외교 규칙]` 버튼이 왼쪽 끝이 아니라 `x≈540px` 부근에 붕 떠 좌측 여백이 크게 비어 있다.
- **어긋난 규칙 / UX**: `U2`(확인·미리보기 없이 즉시 지출), `U3`(소지금·대기 상태 미표시), `R21`(하단 바 정렬 치우침)
- **고치는 방향**: 외교 화면에 현재 소지금과 선물 효과·7일 대기 표시(및 확인 절차)를 더하고, `영주 전령`이 숨겨질 때 `[외교 규칙]` 버튼을 하단 바 왼쪽 끝 자리로 당긴다.

---

### 등급: 하 (8건)

#### B-18 | 등급: 하
- **화면 ID / 캡처**: `DPL-S12`, `DPL-S13`, `DPL-S14` — [DPL-G19_T2_terms_screen.png](shots/DPL-G19_T2_terms_screen.png), [DPL-G19_T2_terms_filled.png](shots/DPL-G19_T2_terms_filled.png), [DPL-G19_T2_terms_jatu_heavy.png](shots/DPL-G19_T2_terms_jatu_heavy.png)
- **화면 안 위치**: 상단 제목(`x≈710~1210px, y≈50~80px`), `요구할 영지` 값(`x≈295~430px, y≈475~500px`), 하단 바 `Esc: 닫기`(`x≈680~785px, y≈935~960px`).
- **관찰**:
  - (직접 관찰) 제목에 `파이어즈베인 왕국와(과)의 강화 조건`, `자투와(과)의 강화 조건`처럼 조사 병기가 나온다.
  - (직접 관찰) 위 카드 `공물`에서는 우리 이득을 초록, 손실을 빨강으로 가르면서, 바로 아래 `요구할 영지`(우리 이득)의 고른 거점 이름(`야빅스홀름`, `용기방패 성`)도 `넘겨줄 영지`(손실)와 똑같이 빨강으로 표시해 색 의미가 엇갈린다.
  - (직접 관찰) 하단 맨 오른쪽 버튼 이름은 `취소`인데 같은 줄 단축키 안내는 `Esc: 닫기`로 되어 있다.
- **어긋난 규칙 / UX**: `R2`(조사 병기), `R11`(버튼 `취소`와 안내 `닫기` 불일치), `R21`
- **고치는 방향**: 제목을 `강화 조건: <나라>`처럼 조사 없는 꼴로 바꾸고, `요구할 영지` 강조 색을 초록 등으로 구분하며, 하단 안내를 `Esc: 취소`로 맞춘다.

#### B-19 | 등급: 하
- **화면 ID / 캡처**: `NFR-S06`, `NFR-S09`, `NFR-S11`, `NFR-S12` — [NFR-G08_T3_no_room.png](shots/NFR-G08_T3_no_room.png), [NFR-G08_T3_partial.png](shots/NFR-G08_T3_partial.png), [NFR-G29_T2_barracks_dfes_off_castle_outside.png](shots/NFR-G29_T2_barracks_dfes_off_castle_outside.png), [NFR-S09_T2_tier_used_up.png](shots/NFR-S09_T2_tier_used_up.png), [NFR-S12_T2_sum_many_rows.png](shots/NFR-S12_T2_sum_many_rows.png)
- **화면 안 위치**: 병영 병종 목록 열(`x≈535~755px, y≈310~535px`).
- **관찰**:
  - (직접 관찰) 모든 병종 줄에 영어 `Lv`(`Lv 15`, `Lv 18`, `Lv 31` 등)가 남아 있다(원본 은퇴 화면 `DPL-S29`·OSO·PCTF는 `레벨`).
  - (직접 관찰) 목록 위에 열 머리글(`병종`·`레벨`·`병과`·`비용`·`수량`)이 없고, 1명 비용 칸이 `88`, `267`, `344`, `656`, `0`처럼 단위(`디나르`) 없는 숫자만 옅은 회색으로 놓여 처음 보는 사람은 뜻이 한눈에 들어오지 않는다.
- **어긋난 규칙 / UX**: `R2`(영어 잔재), `R11`, `R21`(`n 디나르` 단위 누락), `U6`
- **고치는 방향**: `Lv`를 `레벨`로 바꾸고 목록 상단에 열 머리글을 두거나 비용 뒤에 `디나르`를 붙이며 회색 글자 대비를 조금 높인다.

#### B-20 | 등급: 하
- **화면 ID / 캡처**: `DPL-S23` — [NFR-G29_T2_dfes_status_off_label.png](shots/NFR-G29_T2_dfes_status_off_label.png)
- **화면 안 위치**: 하단 바 `[외교 규칙]` 버튼(`x≈500~770px, y≈925~981px`)과 상단 요약 둘째 줄 `다음 영웅 출현: 꺼짐`(`x≈170~410px, y≈170~195px`).
- **관찰**:
  - (직접 관찰) 하단 바의 `[규칙 설정]`(왼쪽 톱니 아이콘)과 `[닫기]`(왼쪽 X 아이콘)에는 아이콘이 있는데 DPL이 덧붙인 `[외교 규칙]` 버튼만 아이콘이 없고 폭(`~270px`)도 `[규칙 설정]`(`~250px`)과 다르며 왼쪽 간격이 넓게 떨어져 있다.
  - (직접 관찰) 상단 요약의 `다음 영웅 출현: 꺼짐`은 R23의 `켬`·`끔` 통일 기준과 어긋나며, 설정 버튼 이름도 `규칙 설정`(DFES)·`외교 규칙`(DPL)·`설정`(NFR)으로 갈린다.
- **어긋난 규칙 / UX**: `R9`, `R11`, `R21`, `R23`
- **고치는 방향**: `[외교 규칙]` 왼쪽에 아이콘을 넣고 버튼 폭·간격을 `[규칙 설정]`과 맞추며, `꺼짐`을 `끔`으로 고친다.

#### B-21 | 등급: 하
- **화면 ID / 캡처**: `DPL-S07`, `DPL-S12`, `DPL-S21`, `DPL-S22` — [DPL-S07_T3_not_king.png](shots/DPL-S07_T3_not_king.png), [DPL-G19_T2_terms_filled.png](shots/DPL-G19_T2_terms_filled.png), [DPL-G10_T3_town_donate.png](shots/DPL-G10_T3_town_donate.png), [DPL-G11_T2_village_emer_now_barclay_donate_line.png](shots/DPL-G11_T2_village_emer_now_barclay_donate_line.png), [DPL-S22_T3_king_gift_lines.png](shots/DPL-S22_T3_king_gift_lines.png), [DPL-S_T2_enemy_lord_dialog_gift_lines_at_war.png](shots/DPL-S_T2_enemy_lord_dialog_gift_lines_at_war.png), [DPL-S_T2_own_castle_menu_donate_line_no_garrison.png](shots/DPL-S_T2_own_castle_menu_donate_line_no_garrison.png)
- **화면 안 위치**: 외교 선물 버튼, 강화 조건 공물 버튼, 도시·마을 기부 선택지, 영주 대화 선물 선택지.
- **관찰**:
  - (직접 관찰) 같은 강화 조건 화면에서도 문구는 `5000 디나르`, 버튼은 `-5천`·`+5천`으로 섞여 있고, 외교·기부·선물에서는 `1천 디나르`·`2천 디나르`·`3천 디나르`·`5천 디나르`를 써 R21의 `n 디나르` 숫자 표기(NFR·OSO·PCTF 방식)와 불일치한다.
- **어긋난 규칙 / UX**: `R11`, `R21`
- **고치는 방향**: DPL 화면·메뉴·대화의 금액 표기를 `1000 디나르`·`2000 디나르`·`3000 디나르`·`5000 디나르` 형태로 통일한다.

#### B-22 | 등급: 하
- **화면 ID / 캡처**: `DPL-S19` — [DPL-S19_T2_offer_menu.png](shots/DPL-S19_T2_offer_menu.png)
- **화면 안 위치**: 상단 둘째 문장(`x≈60~1210px, y≈135~195px`) 및 오른쪽 공백 영역(`x≈1250~1900px`).
- **관찰**:
  - (직접 관찰) 원본 강화 제안 메뉴(`DPL-S20_T2_peace_offer_three.png`)에는 제목 줄과 오른쪽 상대 깃발 그림이 있어 화면 균형이 맞는데, DPL 조약 제안 메뉴에는 제목과 깃발이 없어 오른쪽이 텅 비어 보이고, 둘째 줄이 길어 마지막 단어 `않습니다.`만 혼자 다음 줄로 떨어져 어색하다.
- **어긋난 규칙 / UX**: `R19`(긴 문장 줄바꿈 불균형), 게임 기본 알림 메뉴와 형태 차이
- **고치는 방향**: 조약 제안 메뉴에 제목과 상대 깃발을 붙이고 본문을 30자 안팎 두 줄로 고르게 나눈다.

#### B-23 | 등급: 하
- **화면 ID / 캡처**: `NFR-S02`, `NFR-S04`, `NFR-S05` — [NFR-G29_T2_status_dfes_on_baseline.png](shots/NFR-G29_T2_status_dfes_on_baseline.png), [NFR-G29_T2_status_dfes_off_nation_stays.png](shots/NFR-G29_T2_status_dfes_off_nation_stays.png)
- **화면 안 위치**: `중립 국가 지위와 모집` 현황 화면 상단 머리 영역(`y≈40~115px`).
- **관찰**:
  - (직접 관찰) DFES 현황([NFR-G29_T2_dfes_status_off_label.png](shots/NFR-G29_T2_dfes_status_off_label.png))은 오른쪽 위에 `사용 중` / `X 사용 정지`를 보여 주지만, NFR 현황 화면에는 NFR 자체의 켜짐/꺼짐 상태 표시가 없다.
  - (흐름 자료 `G2_FLOW_OBS_R2.md:166`, NFR 끔 상태의 현황 캡처 없음) NFR을 꺼도 점수는 남고 지위·남은 수만 `없음`·`-`로 바뀌어 기능 정지 상태인지 조건 미달인지 현황 화면만으로는 즉시 구분하기 어렵다.
- **어긋난 규칙 / UX**: `U3`(기능 켜짐·꺼짐 상태 미표시)
- **고치는 방향**: NFR 현황 화면 오른쪽 위에 `사용 중` / `사용 정지` 상태 표시를 추가한다.

#### B-24 | 등급: 하
- **화면 ID / 캡처**: `DPL-S30`, `DPL-S31`, `DPL-S32` — [DPL-S30_T1_faction_relations.png](shots/DPL-S30_T1_faction_relations.png), [DPL-S31_T1_lords_by_faction.png](shots/DPL-S31_T1_lords_by_faction.png), [DPL-S31_T1_player_faction_lords_gap.png](shots/DPL-S31_T1_player_faction_lords_gap.png), [DPL-S32_T1_faction_relations_report.png](shots/DPL-S32_T1_faction_relations_report.png)
- **화면 안 위치**: 화면 진입 경로([SCREENS.md](work/SCREENS.md#L90-L92), [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L116-L120)).
- **관찰**:
  - (직접 관찰 + 흐름 자료) 지도 `보고서 → 보고서 더 보기...`에서 열리는 것은 원본 글자 목록 메뉴([DPL-S31_T1_lord_relations_top.png](shots/DPL-S31_T1_lord_relations_top.png), [DPL-S32_T1_relations_report_top.png](shots/DPL-S32_T1_relations_report_top.png))뿐이고, 막대 그래프 화면 셋은 기본 꺼짐인 `pandol 기능 설정 → 세력 관계 화면`을 켜야 `야영 → 행동 → 모드 기능 → 세력 관계 보기 (막대 그래프)`로 열린다(켜면 `모드 기능` 메뉴가 10줄이 되어 `행동 메뉴로 돌아간다`가 스크롤 아래로 밀림). 처음 쓰는 사람이 기본 꺼짐인 이 화면을 찾기 어렵고 문서 경로와도 어긋난다.
- **어긋난 규칙 / UX**: `U1`(문서와 실제 여는 곳 불일치), `U6`(기본 꺼짐 기능 발견 어려움)
- **고치는 방향**: 문서 여는 경로를 실제 메뉴 경로로 수정하고, 기본 꺼짐 기능 안내나 `모드 기능` 메뉴 스크롤 정리를 검토한다.

#### B-25 | 등급: 하
- **화면 ID / 캡처**: `DPL-S18`, `NFR-S13`, `NFR-S06` — [NFR-G08_T3_no_room.png](shots/NFR-G08_T3_no_room.png), [NFR-G08_T3_partial.png](shots/NFR-G08_T3_partial.png) 및 [UX_FLOWS.md](work/UX_FLOWS.md#L96)(`prsnt_dpl_rules`·`prsnt_nfr_settings`는 캡처 없음)
- **화면 안 위치**: 병영 화면 하단 오른쪽 복귀 버튼 `닫기`(`x≈1525~1780px, y≈920~980px`) 및 설정 화면 복귀 버튼(`UX_FLOWS.md`).
- **관찰**:
  - (흐름 자료 `UX_FLOWS.md:96, 195`) R21은 설정 화면 복귀 버튼을 `완료`로 규정하고 있으나, `prsnt_dpl_rules`(외교 규칙)와 `prsnt_nfr_settings`(NFR 설정)의 복귀 버튼이 `닫기`로 되어 있다(두 설정 화면의 캡처는 이번 묶음에 없음).
  - (직접 관찰 + `UX_FLOWS.md:197`) `NFR-G08_T3_*`처럼 `현황` 화면에서 연 무료 모드 병영 화면의 복귀 버튼도 `현황으로`나 `뒤로`가 아닌 `닫기`다.
- **어긋난 규칙 / UX**: `R11`, `R21`, `U5`
- **고치는 방향**: 외교 규칙·NFR 설정 화면의 복귀 버튼 이름을 `완료`로 맞추고, 현황에서 연 병영 화면은 `현황으로`(또는 `뒤로`)로 통일한다.

---

## 3. 원본 모듈·엔진 화면 구분 (자체 모드 결함 제외)

- **원본 PoP 은퇴·보고서 메뉴**: [DPL-S29_T1_retirement.png](shots/DPL-S29_T1_retirement.png)(텍스트 버튼 모양 포함), [DPL-S31_T1_lord_relations_top.png](shots/DPL-S31_T1_lord_relations_top.png)·[bottom](shots/DPL-S31_T1_lord_relations_bottom.png), [DPL-S32_T1_relations_report_top.png](shots/DPL-S32_T1_relations_report_top.png)·[bottom](shots/DPL-S32_T1_relations_report_bottom.png) — 스크롤 상자 상·하단 줄 반 잘림과 스크롤바가 오른쪽 그림을 가로지르는 것은 엔진 기본 메뉴 스크롤 동작이다.
- **원본(pandol) 세력 관계 화면**: [DPL-S30_T1_faction_relations.png](shots/DPL-S30_T1_faction_relations.png), [DPL-S31_T1_lords_by_faction.png](shots/DPL-S31_T1_lords_by_faction.png), [DPL-S32_T1_faction_relations_report.png](shots/DPL-S32_T1_faction_relations_report.png) — 공통 아이콘/하단 띠 틀 미적용, `뒤로.` 마침표, `살레온 왕국와(과) 타국 간의 관계`의 `와(과)`는 pandol 원본 화면·문자열이다.
- **원본 PoP/한글화 문구 및 메뉴 호버 색**: [DPL-S20_T2_peace_offer_three.png](shots/DPL-S20_T2_peace_offer_three.png)·[jatu](shots/DPL-S20_T2_peace_offer_jatu.png)·[accepted](shots/DPL-G19_T2_terms_accepted_log.png)의 `은(는)` 조사 병기, [NFR-G21_T2_off_castle_menu.png](shots/NFR-G21_T2_off_castle_menu.png)의 `있습니다.성문` 및 [DPL-S_T2_town_menu_scrolled_leave_pushed_below.png](shots/DPL-S_T2_town_menu_scrolled_leave_pushed_below.png)의 `(0).늦은` 띄어쓰기 누락, 메뉴 호버 시 연두색 글자(양피지 위 대비 낮음)는 원본 모듈·엔진 동작이다.
- **엔진 글꼴 특성**: `에` 오른쪽 위의 미세한 세로 점(`바클레이 아르케뷔지에`, `투기장에`, `마라스 성에` 등 공통)과 `드'샤르`의 작은따옴표 모양은 워밴드 한글 비트맵 글꼴 자체의 출력 특성이다(잘림·깨짐 아님).

---

## 4. 참고 (취향·다듬기 의견)

1. `prsnt_dpl_terms`([DPL-G19_T2_terms_filled.png](shots/DPL-G19_T2_terms_filled.png)): 2·3번 카드의 `이전`·`다음` 버튼(`x≈1060~1475px`)이 1번 카드의 `+1천`·`+5천`(`x≈1175~1590px`)과 세로 열이 어긋나 있다. 또한 거점 순환 시 `1/N` 같은 순번 표시가 있으면 남은 영지 수를 가늠하기 쉽다.
2. `prsnt_dpl`([DPL-S07_T3_not_king.png](shots/DPL-S07_T3_not_king.png)): `전쟁` 상태(빨강)와 선택된 나라 이름(빨강)이 같은 색이라 첫 시선에 선택 줄 구분이 약간 약해질 수 있고, `관계` 열 숫자가 열 제목 가운데보다 왼쪽에 치우쳐 있다. 오른쪽 패널의 `플레이어와의 관계` / `우리 쪽과` 호칭도 통일하면 더 자연스럽다.
3. `DPL-S22`([DPL-S22_T3_king_gift_lines.png](shots/DPL-S22_T3_king_gift_lines.png)): 주변 영주 대화는 하오체(`있소`, `물러가겠소`)인데 선물 선택지만 합쇼체(`드리고 싶습니다`)다.
4. `prsnt_nfr`([NFR-G29_T2_status_dfes_on_baseline.png](shots/NFR-G29_T2_status_dfes_on_baseline.png)): 하단 안내 `그 나라 영주 대화나 도시나 성 메뉴에서 모집합니다.`의 `~나 ~나` 중복을 `그 나라 영주 대화나 도시·성 메뉴에서`로 다듬으면 간결하고, `남은 수` 칸의 `-` 기호가 다소 옅다.
5. `NFR-S09`([NFR-S09_T2_tier_used_up.png](shots/NFR-S09_T2_tier_used_up.png)): 한도를 다 쓴 탭에서 수량 상자는 숨겨지지만 병종 이름이 검정 그대로다. 잠긴 탭처럼 흐린 색으로 맞추면 모집 불가 인지가 더 직관적이다.
6. `prsnt_nfr_recruit`(`G2_FLOW_OBS_R2.md:138, 140, 164` 관찰, 캡처 미표시): 무제한 모드에서도 1회 수량 상자 상한이 `99`라는 안내가 화면에 없고, 양피지 배경 위 하늘색 모집 알림은 대비가 약해 읽기 어렵다.
7. `prsnt_dfes`([NFR-G29_T2_dfes_status_off_label.png](shots/NFR-G29_T2_dfes_status_off_label.png)): 기본 꺼짐(`X 사용 정지`) 상태일 때 `규칙 설정에서 사용을 켤 수 있습니다.` 같은 한 줄 안내를 두면 처음 쓰는 사람이 더 쉽게 찾는다.

---

## 5. 검수 요약 표

| 항목 | 내용 |
| --- | --- |
| **본 캡처 수** | **36장** (`shots/` 폴더 PNG 전체) |
| **지적 수 (상 / 중 / 하)** | **총 25건** — **상 2건** / **중 15건** / **하 8건** |
| **규칙별 지적 수** *(복수 규칙 중복 집계)* | **화면 규칙(R)**: R1 `1` · R2 `3` · R4 `5` · R6 `1` · R7 `1` · R9 `1` · R11 `5` · R19 `1` · R21 `7` · R22 `1` · R23 `1` *(R3·R5·R8·R10·R12~R18·R20: `0`)*<br>**UX 관점(U)**: U1 `5` · U2 `7` · U3 `6` · U4 `0` · U5 `3` · U6 `7` |
| **가장 중요한 지적 5건** | 1. **B-01 (`상`)** — 약탈당한 마을 메뉴에서 `주민에게 기부한다 (2천 디나르, 번영)`가 불탄 마을 그림 밑에 깔려 읽을 수 없고 약탈 마을에 노출됨 ([DPL-S_T2_looted_village_donate_line_under_picture.png](shots/DPL-S_T2_looted_village_donate_line_under_picture.png))<br>2. **B-02 (`상`)** — 강화 조건 화면(`prsnt_dpl_terms`)의 `이전` 버튼이 뒤로 가지 않고 `다음`처럼 앞으로만 순환함 ([DPL-G19_T2_terms_filled.png](shots/DPL-G19_T2_terms_filled.png), `G2_FLOW_OBS_R2.md`)<br>3. **B-03 (`중`)** — NFR 병영 `[모집 (9447 디나르)]` 버튼에서 4자리 금액만으로 글자 `모`가 버튼 왼쪽 테두리를 침범함 ([NFR-S12_T2_sum_many_rows.png](shots/NFR-S12_T2_sum_many_rows.png))<br>4. **B-06 (`중`)** — NFR 병영에서 `부대 남은 자리 0명`인데도 수량 상자가 열려 있고, 모집 시도 시 모순된 실패 문구 2줄(`일부만 모집합니다.` + `모집할 병력을 고르십시오.`)이 동시 출력됨 ([NFR-G08_T3_no_room.png](shots/NFR-G08_T3_no_room.png), `G2_FLOW_OBS_R2.md`)<br>5. **B-08 (`중`)** — 강화 조건 공물 `-`/`+` 부호가 안내 없이 소지금 직관과 반대로 동작하며, 현재 소지금 표시와 돈·영지 양도 시 확인 절차가 없음 ([DPL-G19_T2_terms_screen.png](shots/DPL-G19_T2_terms_screen.png)·[filled](shots/DPL-G19_T2_terms_filled.png)) |
