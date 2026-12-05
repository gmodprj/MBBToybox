# '안 A(어두운 목록 바탕)' 구현 내역

## 0단계: 공통 도우미 (`src/oso_ui.py`)
- 상수 5종 추가:
  - `INK_WELL = (0x18120C, 0xD8)`
  - `INK_WELL_TOP = (0x0C0805, 0xE8)`
  - `INK_WELL_EDGE = (0x5A4630, 0xA0)`
  - `WELL_TEXT = 0xD4C4A8`
  - `WELL_PAD = (6, 6, 6, 8)`
- 도우미 함수 `list_well(mesh, place, k, y_top, n_rows, pitch=ROW_P, x=None, w=None, dy=ROW_DY, pad=WELL_PAD)` 추가 (`oso_const.py`에서 재내보내는 `ROW_P`, `ROW_DY`, `ROW_H`, `ROW_X`, `ROW_WIDTHS` 사용).

---

## 1~4단계: 목록별 변경 표 (총 20화면, 22개 목록)

> 바탕 좌표 `(x, y, w, h) [y0..y1]`은 `WELL_PAD = (6, 6, 6, 8)` 기준 `list_well()`이 그리는 판 좌표다.

| # | 화면 (프레젠테이션) | 파일 | 유형 | 바탕 좌표 `(x, y, w, h)` `[y범위]` | 바뀐 간격 (`y_top`, 간격) | 옮긴 요소 · 카드/구분선 · 글자색 변경 |
|---|---|---|---|---|---|---|
| 1 | 관계와 퀘스트 (`prsnt_oso_gmq`) | `src/oso_gmq.py` | 유형 2 | `(54, 197, 367, 381)` `[197..578]` | `540`, `36 → 37` | `card(50, 204, 375, 422)` → `card(50, 192, 375, 434)`, 중복 `rule(60, 578, 355)` 제거 |
| 2 | 기사단 강화 탭 (`prsnt_oso_orders` 탭0) | `src/oso_orders.py` | 유형 2 | `(44, 212, 912, 314)` `[212..526]` | 유지 (`488`, `38`) | `card(44, 102, 912, 464)` → `card(40, 102, 920, 464)` |
| 3 | 주둔군 (`prsnt_oso_garrison`) | `src/oso_screens.py` | 유형 2 | `(44, 264, 912, 248)` `[264..512]` | `478→474`, `42 → 40` | `card(44, 260, 912, 282)` → `card(40, 258, 920, 286)`, `gs_head` `(500, 514)` → `(500, 518)`, `gs_none`에 `*color(WELL_TEXT)` 추가 |
| 4 | 기사단 순찰대 (`prsnt_oso_orderpatrol`) | `src/oso_screens.py` | 유형 3 | `(44, 482, 912, 126)` `[482..608]` | `568→570`, 유지 (`39`) | `op_head` `(60, 608)` → `(60, 614)`, 하단 상세 `card(50, 84, 900, 394)` → `card(50, 84, 900, 392)` |
| 5 | 시설 (`prsnt_oso_facility`) | `src/oso_screens.py` | 유형 3 | `(54, 94, 367, 492)` `[94..586]` | `554→548`, `36 → 37` (`fc_p=37`, `oso_const.py` 미수정) | 우측 상세 `card(442, 118, 508, 468)` → `card(442, 94, 508, 492)` |
| 6 | 승급소 — 변환 탭 (`prsnt_oso_promote` 탭0) | `src/oso_screens.py` | 유형 3 | `(44, 402, 912, 132)` `[402..534]` | 유지 (`496`, `42`) | `pm_where_party`/`pm_where_garrison` `(60, 544)` → `(60, 550)` (탭0·탭1 공용) |
| 7 | 승급소 — 원본 계열 탭 (`prsnt_oso_promote` 탭1) | `src/oso_screens.py` | 유형 3 | `(44, 230, 912, 314)` `[230..544]` | `504→506`, `37 → 38` | `pm_where_*` `(60, 544)` → `(60, 550)`, 하단 `card(50, 118, 900, 116)` → `card(50, 114, 900, 110)`, `qty_row` `196→190`, `pm_line_cant` `196→190`, `pm_line_total` `142→138`, `pm_line_none` `(70, 480)` → `(500, 380, TF_CENTER)` + `*color(WELL_TEXT)` |
| 8 | 설정 파일 (`prsnt_oso_sets`) | `src/oso_sets.py` | 유형 1 | `(44, 197, 912, 381)` `[197..578]` | `538→540`, `36 → 37` | `card(44, 198, 912, 380)` 제거 후 `list_well()`로 대체(상단 카드와 함께 본문 글자·버튼보다 먼저 생성) |
| 9 | 내보내기/가져오기 (`prsnt_oso_eximp`) | `src/oso_eximp.py` | 유형 2 | `(44, 454, 912, 132)` `[454..586]` | 유지 (`548`, `42`) | `card(44, 452, 912, 168)` → `card(40, 450, 920, 172)` |
| 10 | 작전 그룹 목록 (`prsnt_omcs_groups`) | `src/omcs_group.py` | 유형 1 | `(44, 182, 912, 426)` `[182..608]` | 유지 (`570`, `42`) | `card(50, 180, 900, 426)` 대체, `omcs_gl_none` `O.MUTED → O.WELL_TEXT` |
| 11 | 작전 그룹 상세 (`prsnt_omcs_group`) | `src/omcs_group.py` | 유형 1 | `(44, 330, 912, 248)` `[330..578]` | `544→540`, `42 → 40` | `card(50, 328, 900, 252)` 대체 (`nav(294)`와 겹침 해소) |
| 12 | 그룹에 넣을 군대 (`prsnt_omcs_gpick`) | `src/omcs_group.py` | 유형 1 | `(44, 174, 912, 448)` `[174..622]` | `588→584`, `42 → 40` | `card(50, 166, 900, 458)` 대체 (`nav(130)`와 겹침 해소), `omcs_gp_none` `O.MUTED → O.WELL_TEXT` |
| 13 | 군사 회의 (`prsnt_omcs_council`) | `src/omcs_group.py` | 유형 1 | `(44, 374, 912, 148)` `[374..522]` | 유지 (`484`, `50`) | `card(50, 344, 900, 192)` 대체, `omcs_co_none`/`omcs_co_no` `y: 430→448`, `O.MUTED → O.WELL_TEXT` |
| 14 | 영주 관리 (`prsnt_omcs_lords`) | `src/omcs_lord.py` | 유형 1 | `(44, 171, 912, 417)` `[171..588]` | `552→550`, `42 → 41` | `card(50, 166, 900, 420)` 대체, `omcs_ld_none` `O.MUTED → O.WELL_TEXT` |
| 15 | 지휘관 영주 신분 (`prsnt_omcs_lord`) | `src/omcs_lord.py` | 유형 2 | `(44, 200, 912, 342)` `[200..542]` | `508→504`, 유지 (`42`) | `card(50, 194, 900, 384)` → `card(40, 194, 920, 384)`, `omcs_lo_nof` `O.MUTED → O.WELL_TEXT` |
| 16 | 영지 배정 (`prsnt_omcs_fief`) | `src/omcs_lord.py` | 유형 1 | `(44, 182, 912, 426)` `[182..608]` | 유지 (`570`, `42`) | `card(50, 180, 900, 426)` 대체, `omcs_fd_none` `O.MUTED → O.WELL_TEXT` |
| 17 | 군대 관리 (`prsnt_omcs_armies`) | `src/omcs_ui_army.py` | 유형 1 | `(44, 182, 912, 426)` `[182..608]` | 유지 (`570`, `42`) | `card(50, 180, 900, 426)` 대체, `omcs_al_none` `O.MUTED → O.WELL_TEXT` |
| 18 | 지휘관 관리 (`prsnt_omcs_list`) | `src/omcs_ui_cmd.py` | 유형 1 | `(44, 166, 912, 417)` `[166..583]` | `548→545`, `42 → 41` | `card(50, 162, 900, 420)` 대체, `omcs_ls_none` `O.MUTED → O.WELL_TEXT` |
| 19 | 지휘관 모집 (`prsnt_omcs_recruit`) | `src/omcs_ui_cmd.py` | 유형 3 | `(54, 418, 367, 208)` `[418..626]` | `594→588`, `42 → 40` | 좌측 상세 `card(50, 152, 434, 262)` → `card(50, 152, 434, 260)` |
| 20 | 목표 고르기 (`prsnt_omcs_target`) | `src/omcs_ui_order.py` | 유형 1 | `(44, 182, 912, 426)` `[182..608]` | 유지 (`570`, `42`) | `card(50, 180, 900, 426)` 대체, `omcs_ot_none` `O.MUTED → O.WELL_TEXT` |
| 21 | 중립 세력 국가화 메인 좌측 (`prsnt_dfes`) | `src/dfes_ui.py` | 유형 2 | `(52, 246, 436, 288)` `[246..534]` | `506→500`, `42 → 40` | `card(50, 240, 440, 346)` 유지, 중복 `O.rule(58, 536, 424)` 제거 |
| 22 | 중립 세력 국가화 메인 우측 (`prsnt_dfes`) | `src/dfes_ui.py` | 유형 2 | `(512, 286, 436, 248)` `[286..534]` | `506→500`, `42 → 40` | `card(510, 240, 440, 346)` 유지, 중복 `O.rule(518, 536, 424)` 제거, `r_hint` `(730, 250)` → `(730, 256)` |
