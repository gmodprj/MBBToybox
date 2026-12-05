# 변경 내역 (`CHANGES.md`)

## 요약

1. **두 화면(`prsnt_oso_pick`, `prsnt_omcs_target`) 배치 정합**: 상단 필터 카드, 개수·쪽 요약 줄, 8줄 목록 바탕(`list_well`), 쪽 넘김 버튼, 선택 상태 카드, 하단 실행·뒤로 버튼의 좌표·크기·색상·글자 크기를 동일 규격으로 통일했다.
2. **겹침 및 알림 구역 위반 해소**: 목록 줄 간격을 `38`(`list_well` 하단 `y 222`)으로 조정해 쪽 넘김 버튼(`y 178`, 실제 `173~209`)과 `13`단위 여백을 확보했고, 쪽 넘김 버튼(`x 394~606`)과 선택 상태 카드(`x 394~950, y 88~160`)를 모두 왼쪽 아래 알림 금지 구역(`x 0~380, y 85~190`) 바깥으로 분리했다.
3. **탭 정렬·하단 버튼 균형·아이콘 개선**: 종류·소유 탭을 모두 `x 128`, 너비 `114`, 간격 `8`(피치 `122`, 최장 글자 폭 비율 `70.2% <= 78%`)로 맞춰 4열 세로 정렬을 맞추고, 미선택 시 `뒤로` 버튼을 `x 500` 중앙에 두었으며, 용도·명령별 제목 아이콘과 OMCS 비-거점 명령 안내 문구를 추가했다.
4. **호환성 유지**: 스크립트(`scripts()`), 이벤트 동작, 슬롯 번호 및 의미, `src/test_oso_pick.py`가 검사하는 문구·붉은 글씨 대상·클릭 슬롯을 모두 그대로 유지했다(`TEST_CHANGES.md` 불필요).

## 수정 파일

- `src/oso_pick.py`: `TEXTS_PK` (`pk_n60` 중복 표현 정리), `presentation()`의 불러오기(`ld`) 배치
- `src/omcs_ui_order.py`: `TEXTS` (`ot_sel` 용어 정합, 비-거점 명령 안내 `ot_nsiege`·`ot_natt`·`ot_nreg` 끝에 추가), `# ---- 목표` 아래 불러오기(`ld`) 배치

## 전후 좌표·규격 표

| 항목 | 대상 파일·위치 | 변경 전 | 변경 후 | 비고 |
| --- | --- | --- | --- | --- |
| 제목 아이콘 (`frame`) | `src/oso_pick.py` (`presentation`) | `'compass'` 고정 `(54, 682, h 38)` | 기준 거점 `'compass'`, 원정 `'move'` `(54, 682, h 38)` | 용도별 기존 아이콘 분기 |
| 제목 아이콘 (`O.frame`) | `src/omcs_ui_order.py` (`# ---- 목표`) | `'move'` 고정 `(54, 682, h 38)` | 명령별 분기(`compass`·`defend`·`attack`·`siege`·`ladder`·`join`·`move`) | `od_icons` 기존 이름 사용 |
| 필터 카드 (`card`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `(50, 566, 900, 104)` (`y 566~670`) | `(50, 574, 900, 96)` (`y 574~670`) | 카드 내 상·중·하 여백 `8/8/8` 대칭 |
| 종류 라벨 (`pk_kind` / `omcs_ot_kindl`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `(66, 632)` | `(66, 631)` | 1행 탭과 수직 중앙 정합 |
| 종류 탭 4개 (`pk_k0..3` / `omcs_ok_0..3`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `x 140 + 104*i`, `y 632`, `w 96` (`140~548`) | `x 128 + 122*i`, `y 631`, `w 114` (`128~608`) | 소유 탭과 4열 세로 정렬 통일 |
| 소유 라벨 (`pk_own` / `omcs_ot_ownl`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `(66, 588)` | `(66, 587)` | 2행 탭과 수직 중앙 정합 |
| 소유 탭 4개 (`pk_o0..3` / `omcs_oo_0..3`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `x 140 + 118*i`, `y 588`, `w 110` (`140~604`) | `x 128 + 122*i`, `y 587`, `w 114` (`128~608`) | 최장 폭 `80/114 = 70.2% <= 78%` |
| 원정 안내 (`pk_enemy`) | `src/oso_pick.py` | `(66, 588)`, `size 900`, `MUTED` | `(66, 587)`, `size 900`, `MUTED` | 2행 기준선 정합 |
| 비-거점 명령 안내 (`ot_nsiege`·`ot_natt`·`ot_nreg`) | `src/omcs_ui_order.py` | 없음 (빈 필터 카드) | `(66, 609)`, `size 920`, `MUTED` | 카드 세로 중앙 배치 |
| 순찰 반경 구분선·문구·버튼 | `src/omcs_ui_order.py` (`CMD_PATROL`) | 문구 `(640, 588)` 좌정렬, 버튼 `(800, 588, w 92)` | 구분선 `(634, 582, 2, 36)`, 문구 `(830, 587, TF_RIGHT, size 920)`, 버튼 `(844, 587, w 92)` | 카드 우측 안쪽선 `936` 정렬 |
| 개수·쪽 요약 문구 (`pk_n`·`pk_n60` / `omcs_ot_n`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `(936, 632, TF_RIGHT)` (`omcs`는 `size`·`MUTED` 누락) | `(946, 544, TF_RIGHT)`, `size 880`, `MUTED` | 필터 카드와 목록 바탕 사이 전용 줄로 분리, `pk_n60` 중복 '가까운' 제거 |
| 목록 바탕 (`list_well`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `y_top 512`, `pitch 42`, `8`줄 (`y 208~550`) | `y_top 498`, `pitch 38`, `8`줄 (`y 222~536`) | 승급소 8줄 간격(`38`)과 통일 |
| 목록 줄 8개 (`pk_row` / `omcs_ot_row*`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `y 512 - 42*r` (`omcs`는 `size 1000`) | `y 498 - 38*r`, `size 920` | 두 화면 줄 높이·글자 크기 통일 |
| 빈 목록 문구 (`pk_none` / `omcs_ot_none`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `oso_pick` `(500, 380)` / `omcs` `(500, 390)` | `(500, 366)`, `TF_CENTER`, `WELL_TEXT` | 목록 바탕(`y 222~536`) 정중앙 정합 |
| 쪽 넘김 버튼 (`이전` / `다음`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `이전 (410, 186, w 92)`, `다음 (516, 186, w 92)` (실제 `y 181~217`, 바탕과 9단위 겹침, 중심 `509`) | `이전 (394, 178, w 96)`, `다음 (510, 178, w 96)` (실제 `y 173~209`, 바탕과 13단위 여백, 중심 `500`) | 보고서 화면 규격, 알림 구역(`x <= 380`) 밖 |
| 선택 상태 카드 (`card`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | 없음 | `(394, 88, 556, 72)` (`x 394~950, y 88~160`) | 알림 구역(`x <= 380`) 완전 회피 |
| 선택·안내 문구 (`pk_sel`·`pk_pick` / `st`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | `oso_pick` `(500, 140, TF_CENTER)` / `omcs` `(500, 106, TF_CENTER, size 850)` | `(412, 114, TF_LEFT)` (공성 선택 시 `omcs` `(412, 126)`), 선택 `size 920` / 미선택 `size 900, MUTED` | 알림 구역 회피, `ot_sel` `'고른 목표: {s1}'`로 통일 |
| 공성 전투력 안내 (`omcs_ot_pow`) | `src/omcs_ui_order.py` (`siege`) | `(500, 80, TF_CENTER, size 850)` | `(412, 96, TF_LEFT, size 880, MUTED)` | 선택 카드 하단 줄 배치, 하단 바(`y 74`)·알림 구역 회피 |
| 하단 실행 버튼·아이콘 (`pk_set` / `omcs_ot_go`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | 버튼 `(340, 24, w 170, h 42)`, 아이콘 `(222, 27, h 36)` | 버튼 `(350, 24, w 190, h 42)`, 아이콘 `(222, 27, h 36)` (간격 `7.8`) | OSO 표준 2버튼 규격 통일 |
| 하단 `뒤로` 버튼 (`pk_back` / `omcs_ot_back`) | `src/oso_pick.py`, `src/omcs_ui_order.py` | 항상 `(660, 24, w 170, h 42)` | 선택 시 `(650, 24, w 190, h 42)`, 미선택 시 `(500, 24, w 190, h 42)` | 미선택 시 단독 중앙 정렬 |
