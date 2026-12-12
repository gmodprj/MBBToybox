# 2차 최종 검수 관문 G2(2차 캡처) 화면·UX 검수 보고서 — 묶음 C

- **대상 묶음**: C — 기사단 요새(`OSO2`) · 병종 공방(`PCTF2`) · 그 밖(`MISC`·`X`·`U14`)
- **검토 범위**: `shots/` 폴더 PNG **29장 전수 열람**(1920 × 1009) 및 대조 자료([SCREENS.md](work/SCREENS.md), [RULES2.md](work/RULES2.md), [UX_FLOWS.md](work/UX_FLOWS.md), [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md), [FEATURES.md](context/FEATURES.md)) 교차 검토
- **표기 원칙**:
  - 캡처에서 **직접 확인**한 사실과, 흐름·관찰 자료 대조 및 **추정** 사항을 분명히 구분해 적었다.
  - 게임 엔진(본체) 또는 원본 모듈(PoP·pandol 번역) 화면에 속하는 사항은 별도 표기해 자체 모드 결함과 갈랐다.
  - 캡처가 없는 화면은 추측으로 지적하지 않고 「캡처 없음」 목록에 정리했다.

---

## 1. 캡처 29장 전수 점검 일람

| # | 캡처 파일 | 화면 ID / 장면 | 구분 | `SCREENS.md` 대조 | 판정 / 지적 번호 |
| --- | --- | --- | --- | --- | --- |
| 1 | [MISC-G09_T3_baggage_resell.png](shots/MISC-G09_T3_baggage_resell.png) | MISC-G09 (잡화상 거래) | 엔진/원본 | 보급 마차 판매가 100 일치 | **지적 없음** (엔진/원본 화면) |
| 2 | [MISC-S03_T1_camp_shop_baggage.png](shots/MISC-S03_T1_camp_shop_baggage.png) | `MISC-S03` (`prsnt_uis_main`) | 자체 모드 | 보급 마차 500 일치 | `C-06`, `C-22` (참고 1건) |
| 3 | [OSO2-G01_T2_renamed.png](shots/OSO2-G01_T2_renamed.png) | `OSO2-S01c` (개인 기사단 탭) | 자체 모드 | 개명 후 평상시 일치 | `C-08`, `C-20` (참고 1건) |
| 4 | [OSO2-G02_T2_after_restart_garrison.png](shots/OSO2-G02_T2_after_restart_garrison.png) | OSO2-G02 (주둔군 교환) | 엔진/원본 | `G2KNT (5)` 유지 일치 | **지적 없음** (엔진/원본 화면) |
| 5 | [OSO2-G02_T2_after_restart_order.png](shots/OSO2-G02_T2_after_restart_order.png) | `OSO2-S02a` (이름 바꾸기 패널) | 자체 모드 | R8·R20·R21 및 이름 3칸 유지 일치 | **지적 없음** |
| 6 | [OSO2-G02_T2_after_restart_party.png](shots/OSO2-G02_T2_after_restart_party.png) | OSO2-G02 (주둔군 교환·부대 끝) | 엔진/원본 | `G2KNT (5)` 유지 일치 | **지적 없음** (엔진/원본 화면) |
| 7 | [OSO2-G04_T2_private_order_tab_equip_pending_bottom_two_buttons.png](shots/OSO2-G04_T2_private_order_tab_equip_pending_bottom_two_buttons.png) | `OSO2-S01d` (개인 기사단 탭·교체 중) | 자체 모드 | 하단 2버튼 일치 | `C-07`, `C-08` |
| 8 | [OSO2-G06_T3_rename_menu_no_order_line_new_game.png](shots/OSO2-G06_T3_rename_menu_no_order_line_new_game.png) | `CMP-S02` (`menu_camp_names`) | 자체 메뉴 | 새 게임 기사단 줄 미표시 일치 | `C-13` (화면 자체 겹침 없음) |
| 9 | [OSO2-G09_T2_order_placed.png](shots/OSO2-G09_T2_order_placed.png) | `OSO2-S01d` (개인 기사단 탭·주문 직후) | 자체 모드 | 교체 중 2버튼 일치 | `C-07`, `C-08` |
| 10 | [OSO2-G15_T2_zero_cost_apply.png](shots/OSO2-G15_T2_zero_cost_apply.png) | `OSO2-S03a` (능력치 수정·일반) | 자체 모드 | 기본 배치 일치 | `C-12`, `C-20` |
| 11 | [OSO2-G17_T2_cheat_equip_changed_back_to_stat_edit.png](shots/OSO2-G17_T2_cheat_equip_changed_back_to_stat_edit.png) | `OSO2-S04a` (능력치 수정·치트) | 자체 모드 | 4버튼·갈래 줄 일치 | `C-09`, `C-10`, `C-12`, `C-20` (참고 2건) |
| 12 | [OSO2-G17_T2_cheat_stat_edit_before_equip.png](shots/OSO2-G17_T2_cheat_stat_edit_before_equip.png) | `OSO2-S04a` (능력치 수정·치트) | 자체 모드 | 4버튼·갈래 줄 일치 | `C-09`, `C-10`, `C-12`, `C-20` (참고 2건) |
| 13 | [OSO2-G32_T2_army_preset.png](shots/OSO2-G32_T2_army_preset.png) | `OSO2-S15` (`prsnt_oso_presets`) | 자체 모드 | 프리셋 사용 불가 표기 일치 | `C-21` |
| 14 | [OSO2-G32_T2_preset_compose.png](shots/OSO2-G32_T2_preset_compose.png) | `OSO2-S15` (`prsnt_oso_preset_edit`) | 자체 모드 | 후보 목록 `G2KNT` 정상 | `C-17` (참고 1건) |
| 15 | [OSO2-S01b_T1_chapter_building.png](shots/OSO2-S01b_T1_chapter_building.png) | `OSO2-S01b` (개인 기사단 탭·건설 중) | 자체 모드 | 건설 중 안내·하단 2버튼 일치 | `C-07`(대조), `C-19` (참고 1건) |
| 16 | [OSO2-S01c_T1_chapter_done.png](shots/OSO2-S01c_T1_chapter_done.png) | `OSO2-S01c` (개인 기사단 탭·완공 직후) | 자체 모드 | 평상시 3버튼 일치 | `C-08` (참고 1건) |
| 17 | [PCTF2-G12_T1_party_class_gunner.png](shots/PCTF2-G12_T1_party_class_gunner.png) | PCTF2-G12 (부대 창·총사대) | 엔진/원본+PCTF | 7번 병과 `Unnamed 1` 확인 | `C-14`(연관 엔진 화면) |
| 18 | [PCTF2-G12_T1_seventh_division.png](shots/PCTF2-G12_T1_seventh_division.png) | PCTF2-G12 (부대 창 병과 팝업) | 엔진/원본 | 7번 `Unnamed 1` 확인 | **지적 없음** (엔진/원본 화면 관찰만) |
| 19 | [PCTF2-G12_T1_seventh_division_label.png](shots/PCTF2-G12_T1_seventh_division_label.png) | `RTC-S03`·`S06` (전투 7번 표식) | 자체 모드(RTC) | 배치·7번 표식 일치 | `C-14`, `C-15`, `C-23` (참고 1건) |
| 20 | [PCTF2-G12_T1_seventh_division_selected.png](shots/PCTF2-G12_T1_seventh_division_selected.png) | `RTC-S03` (전투 7번 선택) | 자체 모드(RTC) | 7번 선택 힌트 일치 | `C-14`, `C-15`, `C-23` (참고 1건) |
| 21 | [PCTF2-G13_T2_new_name_saved.png](shots/PCTF2-G13_T2_new_name_saved.png) | `PCTF2-S07` (설정·새 이름 저장) | 자체 모드 | `24 / 30개` 일치 | `C-03`, `C-04`, `C-18` (참고 1건) |
| 22 | [PCTF2-G16_T2_full_notice.png](shots/PCTF2-G16_T2_full_notice.png) | `PCTF2-S10` (설정·30개 실패) | 자체 모드 | 30/30 만석 실패 직후 | `C-02`, `C-04`, `C-18` (참고 1건) |
| 23 | [PCTF2-S02_T1_two_upgrade_buttons.png](shots/PCTF2-S02_T1_two_upgrade_buttons.png) | `PCTF2-S02` (부대 창·2갈래 승급) | 엔진/원본+PCTF | 승급 버튼 2개 정상 일치 | **지적 없음** (엔진/원본 화면 관찰만) |
| 24 | [PCTF2-S06_T3_sync_state.png](shots/PCTF2-S06_T3_sync_state.png) | 파일명 `PCTF2-S06` / 실제 `PCTF2-S07` | 자체 모드 | **불일치**(동기화 `꺼짐` 상태) | `C-04`, `C-05`, `C-18` |
| 25 | [PCTF2-S10_T2_thirty_files.png](shots/PCTF2-S10_T2_thirty_files.png) | `PCTF2-S10` (설정·파일 30개) | 자체 모드 | `30 / 30개` 일치 | `C-02`, `C-03`, `C-04`, `C-18` (참고 1건) |
| 26 | [U14_T2_hq_main_bottom_band_one_button.png](shots/U14_T2_hq_main_bottom_band_one_button.png) | `OSO2-S10` / U14 (`prsnt_oso_hq`) | 자체 모드 | `변환 원본(승급소)` 문구 일치 | `C-11`, `C-16`, `C-25` |
| 27 | [U14_T2_stronghold_menu_six_lines.png](shots/U14_T2_stronghold_menu_six_lines.png) | U14 (요새 메뉴 6줄) | 원본+OSO 메뉴 | 6줄 표시 확인 | `C-25` (원본 문체 관찰 별도) |
| 28 | [X-G03_T3_relations_day1_bottom.png](shots/X-G03_T3_relations_day1_bottom.png) | X-G03 (보고서 세력 관계) | 엔진/원본 | 22줄 끝까지 정상 | **지적 없음** (엔진/원본 화면) |
| 29 | [X_T1_camp_mods_menu_10_lines_scroll.png](shots/X_T1_camp_mods_menu_10_lines_scroll.png) | `CMP-S03`·`NFR-S18` (`menu_camp_mods`) | 자체 메뉴 | 10줄 이상 스크롤 발생 | `C-01`, `C-11`, `C-13`, `C-24` |

> **참고**: `OSO2-G04`의 `개인 기사단` 탭, `OSO2-G15`·`OSO2-G17_back`의 `적용`, `OSO2-G32_preset_compose`의 `저장`, `PCTF2-G13`·`G16`·`S10`의 `새 이름으로 저장` 버튼이 초록 글자로 보이는 것은 마우스 커서가 올라간 상태의 게임 엔진 기본 강조색이므로 결함으로 잡지 않았다.

---

## 2. 지적 상세

### 등급: 상 (0건)

본 묶음 29장에서 내용이 아예 읽히지 않거나 나갈 길이 완전히 막힌 `상` 등급 결함은 확인되지 않았다.

---

### 등급: 중 (15건)

#### C-01 [중] 모드 기능 메뉴 10줄 이상 시 유일한 나가기 선택지가 화면 밖으로 밀림
- **화면 ID / 캡처**: `CMP-S03` (`NFR-S18`) / [X_T1_camp_mods_menu_10_lines_scroll.png](shots/X_T1_camp_mods_menu_10_lines_scroll.png)
- **위치**: 중앙~하단 메뉴 선택지 목록(`x 360~930, y 495~950`) 및 오른쪽 스크롤 막대(`x 1345, y 495~980`)
- **무엇이 어떻게 보이는가**: [직접 확인] `모드 기능을 고르십시오.` 아래에 `병종 공방 (PCTF)`부터 `쿠알리스 보석 꺼내기 (주머니 14개)`까지 9줄이 화면 맨 아래 테두리까지 꽉 차고, 오른쪽에 가는 스크롤 막대가 생기며 10번째 줄인 `행동 메뉴로 돌아간다.`가 화면 아래 밖으로 밀려 보이지 않는다([G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L118) 확인). 게임 메뉴는 Esc로 닫히지 않으므로 사용자가 스크롤 막대를 놓치면 나가는 선택지를 찾기 어렵다.
- **어긋난 규칙 / UX**: `R4`, `U1`
- **고치는 방향**: `행동 메뉴로 돌아간다.`를 맨 첫 줄에 고정하거나, 모드 기능 항목을 하위 묶음으로 한 번 더 나눠 9줄 이내로 맞춘다.

#### C-02 [중] 공용 파일 30개 가득 찬 상태에서 저장 실패 시 이전 성공 알림이 상단에 그대로 남음
- **화면 ID / 캡처**: `PCTF2-S10` (시나리오 `PCTF2-G16`) / [PCTF2-G16_T2_full_notice.png](shots/PCTF2-G16_T2_full_notice.png), [PCTF2-S10_T2_thirty_files.png](shots/PCTF2-S10_T2_thirty_files.png)
- **위치**: 왼쪽 위 톱니 아이콘 오른쪽 알림 줄(`x 185~510, y 35~60`), 오른쪽 아래 `새 파일 이름`·`새 이름으로 저장` 줄(`x 725~1820, y 755~815`)
- **무엇이 어떻게 보이는가**: [직접 확인 + 관찰 대조] `파일 30 / 30개` 상태에서 `새 파일 이름` 칸에 `G2T08`을 넣고 `새 이름으로 저장`을 눌러 한도 초과로 실패한 직후([G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L152)), 왼쪽 아래 일시 알림이 사라진 뒤에도 화면 왼쪽 위 상시 알림에는 직전 성공 문구인 `[G2T07] 파일에 저장했습니다`가 그대로 남아 있다. 또한 `30 / 30개` 만석 상태인데도 `새 이름으로 저장` 버튼이 흐려지거나 만석 안내가 표시되지 않는다.
- **어긋난 규칙 / UX**: `U3`, `U2`
- **고치는 방향**: 저장 실패 시 왼쪽 위 상시 알림도 실패 문구(`공용 파일은 최대 30개입니다...`)로 교체하고, 30/30일 때는 화면에 만석 안내(또는 버튼 흐림)를 표시한다.

#### C-03 [중] `새 이름으로 저장`이 기존 공용 파일과 같은 이름일 때 확인 없이 덮어씀
- **화면 ID / 캡처**: `PCTF2-S07` / `PCTF2-S10` (시나리오 `PCTF2-G13`) / [PCTF2-G13_T2_new_name_saved.png](shots/PCTF2-G13_T2_new_name_saved.png), [PCTF2-S10_T2_thirty_files.png](shots/PCTF2-S10_T2_thirty_files.png)
- **위치**: 오른쪽 아래 `새 파일 이름` 입력칸 및 `새 이름으로 저장` 버튼(`x 725~1820, y 755~815`)
- **무엇이 어떻게 보이는가**: [직접 확인 + 흐름 자료] 바로 위 `선택 파일에 저장`·`선택 파일 불러오기`·`자동 동기화 켜기`·`선택 파일 삭제`는 모두 확인 절차를 거치지만, [UX_FLOWS.md](work/UX_FLOWS.md#L329)에 따르면 `새 이름으로 저장`은 모든 세이브가 함께 쓰는 기존 공용 파일과 같은 이름을 넣어도 확인 창 없이 즉시 그 자리에 덮어쓴다.
- **어긋난 규칙 / UX**: `U2`
- **고치는 방향**: 입력한 이름이 기존 공용 파일 목록에 이미 있으면 `선택 파일에 저장`과 같은 덮어쓰기 확인 창을 띄운다.

#### C-04 [중] PCTF 설정 화면의 `켜짐`/`꺼짐` 표기(R23), 복귀 버튼 `뒤로`(R21), 설정 틀 불일치
- **화면 ID / 캡처**: `PCTF2-S07` / `PCTF2-S10` / [PCTF2-G13_T2_new_name_saved.png](shots/PCTF2-G13_T2_new_name_saved.png), [PCTF2-G16_T2_full_notice.png](shots/PCTF2-G16_T2_full_notice.png), [PCTF2-S06_T3_sync_state.png](shots/PCTF2-S06_T3_sync_state.png), [PCTF2-S10_T2_thirty_files.png](shots/PCTF2-S10_T2_thirty_files.png)
- **위치**: 상단 요약 카드(`x 270~1650, y 115~255`), 가운데 동기화 줄(`x 790~1130, y 495~520`), 맨 오른쪽 아래 복귀 버튼(`x 1555~1820, y 915~975`), 왼쪽 아래 초기화 버튼(`x 160~645, y 915~975`)
- **무엇이 어떻게 보이는가**: [직접 확인] ① `병종 공방 사용: 켜짐`, `이 세이브의 자동 동기화: 꺼짐`으로 적혀 있어 `켬`·`끔` 통일 규칙(R23)에 어긋난다. ② 설정 화면(`병종 공방 설정`)인데 맨 오른쪽 아래 복귀 버튼 이름이 `완료`(R21)가 아니라 `뒤로`다. ③ 다른 모드 설정 화면이 체크 상자·숫자 상자와 설정만 되돌리는 `기본값` 버튼을 쓰는 데 비해, 여기서는 `사용 켜기/끄기`·증감 버튼만 있고 `기본값` 버튼 없이 데이터 전체를 지우는 `병종 공방 전체 초기화`만 하단 왼쪽에 놓여 있다.
- **어긋난 규칙 / UX**: `R23`, `R21`, `R11`, `U5`
- **고치는 방향**: `켜짐`·`꺼짐`을 `켬`·`끔`으로 바꾸고, 설정 화면 복귀 버튼은 `완료`(또는 목적지를 밝힌 이름)로 통일하며, 설정값만 되돌리는 방식과 `전체 초기화`를 구분한다.

#### C-05 [중] `PCTF2-S06_T3_sync_state.png` 화면 상태 불일치(실제 `PCTF2-S07`) 및 새 게임 초기 동기화 값 대조 필요
- **화면 ID / 캡처**: 파일명 `PCTF2-S06` (실제 표시 상태 `PCTF2-S07`) / [PCTF2-S06_T3_sync_state.png](shots/PCTF2-S06_T3_sync_state.png)
- **위치**: 가운데 공용 파일 구역(`x 400~1550, y 490~740`)
- **무엇이 어떻게 보이는가**: [직접 확인 + 문서 대조] [SCREENS.md](work/SCREENS.md#L207)의 `PCTF2-S06`은 "파일 있음 + 동기화 켜짐(초록 글·`자동 동기화 끄기` 버튼)" 상태지만, 이 캡처는 회색 `이 세이브의 자동 동기화: 꺼짐`과 `자동 동기화 켜기` 버튼이 보이는 `PCTF2-S07` 상태다. 또한 [UX_FLOWS.md](work/UX_FLOWS.md#L351)는 자동 동기화의 새 게임 기본값을 `켜짐(X_OFF=0)`으로 적고 있으나, T3 새 게임(`fin2n`)에서 찍은 본 캡처는 `꺼짐`으로 나타난다([G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L132); *추정*: `fin2n` 저장 시 이미 꺼져 있었거나 초기값 코드가 문서와 다를 수 있음). 결과적으로 `PCTF2-S06`(동기화 켜짐) 화면 자체는 본 묶음에 캡처가 없다.
- **어긋난 규칙 / UX**: `U3` (`SCREENS.md` 상태 불일치)
- **고치는 방향**: 새 게임에서 `X_OFF` 초기값이 `UX_FLOWS.md`와 같은지 확인해 문서나 코드를 맞추고, 동기화 켜짐(`PCTF2-S06`) 상태 캡처를 따로 확보해 검수한다.

#### C-06 [중] 전체 아이템 상점에서 분류를 바꾼 뒤에도 이전 분류의 선택 품목이 구매 창에 그대로 남음
- **화면 ID / 캡처**: `MISC-S03` / [MISC-S03_T1_camp_shop_baggage.png](shots/MISC-S03_T1_camp_shop_baggage.png)
- **위치**: 왼쪽 위 `분류` 칸(`x 270~885, y 105~155`)과 오른쪽 구매 상세 구역(`x 1250~1880, y 265~820`)
- **무엇이 어떻게 보이는가**: [직접 확인] `분류`를 `무역품`으로 바꾼 2/2쪽 화면에서 왼쪽 격자에는 무역품 14개만 표시되는데, 오른쪽 구매 구역에는 이전 분류에서 골라 둔 방패 `에우노미아의 증표`(`종류: 방패`, `개당 52500 디나르`, `합계 52500 디나르`)와 활성화된 `구매` 버튼이 그대로 남아 있다. 마우스로 `보급 마차`를 보다가 `구매`를 누르면 현재 목록에 있지도 않은 52,500 디나르짜리 방패를 잘못 살 수 있다.
- **어긋난 규칙 / UX**: `U3`, `U2`
- **고치는 방향**: `분류`·`범위`·`이름 검색`을 바꿀 때 오른쪽 선택 품목을 현재 목록의 첫 번째 아이템으로 갱신하거나 선택을 비워 둔다.

#### C-07 [중] 개인 기사단 탭 장비 교체 중 문구의 조사 병기 `(으)로` 및 진행 상태 붉은 글자·색상 불일치
- **화면 ID / 캡처**: `OSO2-S01d` (대조: `OSO2-S01b`) / [OSO2-G04_T2_private_order_tab_equip_pending_bottom_two_buttons.png](shots/OSO2-G04_T2_private_order_tab_equip_pending_bottom_two_buttons.png), [OSO2-G09_T2_order_placed.png](shots/OSO2-G09_T2_order_placed.png) (대조: [OSO2-S01b_T1_chapter_building.png](shots/OSO2-S01b_T1_chapter_building.png))
- **위치**: 아래 `장비 개선` 카드 안 상태 줄(`x 140~860, y 640~675`)
- **무엇이 어떻게 보이는가**: [직접 확인] ① `G2KNT: 연꼴 방패(으)로 교체 중, 1일 남음`처럼 조사 병기 `(으)로`가 자체 모드 화면 문구에 그대로 노출된다. ② 이 진행 중 상태가 **붉은 글자**로 표시되어 R21("붉은 글자는 고른 것과 위험 버튼에만")에 어긋나며, 같은 `개인 기사단` 탭의 `OSO2-S01b`(`개인 기사단 지부를 건설 중입니다. 완공까지 168시간 남았습니다.`)에서는 진행 중 상태를 **초록 글자**로 표시해 같은 화면 안에서 진행 상태 색 의미가 엇갈린다.
- **어긋난 규칙 / UX**: `R21`, 문구(조사 병기)
- **고치는 방향**: 문구를 `G2KNT: 교체 중 - 연꼴 방패 (1일 남음)`처럼 조사가 필요 없는 꼴로 고치고, 진행 중 상태의 글자색을 R21에 맞게 붉은색이 아닌 일관된 색으로 통일한다.

#### C-08 [중] `능력치 수정` 버튼이 `장비 개선` 카드 안에 묶이고 `장비 고르기`는 하단 바로 분리됨 + 장비 화면 안내 부족
- **화면 ID / 캡처**: `OSO2-S01c` / `OSO2-S01d` / [OSO2-G01_T2_renamed.png](shots/OSO2-G01_T2_renamed.png), [OSO2-S01c_T1_chapter_done.png](shots/OSO2-S01c_T1_chapter_done.png), [OSO2-G04_T2_private_order_tab_equip_pending_bottom_two_buttons.png](shots/OSO2-G04_T2_private_order_tab_equip_pending_bottom_two_buttons.png), [OSO2-G09_T2_order_placed.png](shots/OSO2-G09_T2_order_placed.png)
- **위치**: `장비 개선` 카드 오른쪽 위 `능력치 수정` 버튼(`x 1230~1635, y 560~620`), 카드 상단 안내(`x 410~940, y 500~525`), 하단 바 `장비 고르기` 버튼(`x 200~600, y 910~975`)
- **무엇이 어떻게 보이는가**: [직접 확인 + 관찰 대조] ① `능력치 수정`은 장비가 아닌 속성·숙련·기술 편집 화면인데 `장비 개선` 카드 안에 놓여 있고, 정작 카드에서 `기사`/`하사관`과 `갈래`를 고른 뒤 누르는 `장비 고르기`는 하단 바로 떨어져 있어 시각적 묶음이 엇갈린다. ② 카드 상단 안내가 `장비 화면에서 맨 왼쪽 병사의 장비를 바꿉니다` 한 줄뿐이라, 실제 조작 시 가운데 인형 칸에도 아이템이 들어가지만 주문되지 않는 점과 병종 기술이 모자란 장비가 말없이 거부되는 점([G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L31), [L184-L187](work/G2_FLOW_OBS_R2.md#L184-L187))을 화면에서 미리 알기 어렵다.
- **어긋난 규칙 / UX**: `U6`, `U2`, `U3`
- **고치는 방향**: 카드 제목을 `병종 장비와 능력치`로 넓히거나 `능력치 수정`·`장비 고르기` 자리를 기능 묶음에 맞게 정리하고, 안내에 `가운데 칸은 적용되지 않으며 병종 기술 미달 장비는 장착 불가`를 짧게 덧붙인다.

#### C-09 [중] 치트 경로 `개인 기사단 능력치 수정` 화면에 치트 제목 구분이 없고 쓰지 않는 `기사단 자금`이 표시됨
- **화면 ID / 캡처**: `OSO2-S04a` / [OSO2-G17_T2_cheat_stat_edit_before_equip.png](shots/OSO2-G17_T2_cheat_stat_edit_before_equip.png), [OSO2-G17_T2_cheat_equip_changed_back_to_stat_edit.png](shots/OSO2-G17_T2_cheat_equip_changed_back_to_stat_edit.png) (대조: [OSO2-G15_T2_zero_cost_apply.png](shots/OSO2-G15_T2_zero_cost_apply.png))
- **위치**: 위쪽 가운데 제목(`x 755~1165, y 40~80`) 및 왼쪽 위 머리 줄(`x 125~605, y 105~145`)
- **무엇이 어떻게 보이는가**: [직접 확인] 치트 경로로 연 화면인데 제목이 일반 유료 화면(`OSO2-G15`)과 똑같은 `개인 기사단 능력치 수정`이고, 비용이 전혀 들지 않는데도 왼쪽 위에 `기사단 자금 4885938 디나르`가 크게 표시된다. 아래쪽 작은 초록 글자(`바꾼 곳 0개, 치트: 비용 없이 바로 적용`)를 보기 전까지는 일반 화면과 첫인상이 같다.
- **어긋난 규칙 / UX**: `U3`
- **고치는 방향**: 치트 경로 제목을 `개인 기사단 능력치 수정 (치트)`로 구분하고, 왼쪽 위 `기사단 자금` 대신 치트 모드와 현재 선택 병종 이름(`G2KNT` 등)을 표시한다.

#### C-10 [중] 기사단 요새 설정 화면에 `치트 사용` 체크 상자가 없어 NFR과 치트 진입 방식 불일치 (R22)
- **화면 ID / 캡처**: `OSO2-S08a`·`OSO2-S06a` (`prsnt_oso_settings` **캡처 없음**; 진입 결과 화면 `OSO2-S04a` / [OSO2-G17_T2_cheat_stat_edit_before_equip.png](shots/OSO2-G17_T2_cheat_stat_edit_before_equip.png))
- **위치**: `기사단 요새 설정` 화면(본 묶음에 직접 캡처 없음; [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L44), [L188](work/G2_FLOW_OBS_R2.md#L188) 및 [UX_FLOWS.md](work/UX_FLOWS.md#L253), [L257](work/UX_FLOWS.md#L257) 대조)
- **무엇이 어떻게 보이는가**: [관찰·흐름 자료 확인, 설정 화면 캡처 없음] 관찰 기록과 흐름 자료에 따르면 `기사단 요새 설정`에는 체크 상자가 `기사단 요새 기능 사용`·`가져오기 횟수 제한 없음` 두 개뿐이고 `치트 사용` 체크 상자가 없으며, `치트` 버튼이 기본 상태부터 바로 표시된다. 이는 설정 화면의 `치트 사용`(기본 끔)으로 치트 버튼을 켜고 끄는 NFR 방식 및 R22 기준과 어긋난다.
- **어긋난 규칙 / UX**: `R22`, `U5`
- **고치는 방향**: `기사단 요새 설정`에도 기본 꺼짐인 `치트 사용` 체크 상자를 두고, 켰을 때만 `치트` 버튼과 치트 화면이 열리게 OSO·OMCS·NFR을 통일한다.

#### C-11 [중] 메뉴 이름 `기사단 군대 지휘`와 본부·화면 명칭 `군사 지휘` 불일치
- **화면 ID / 캡처**: `CMP-S03` / `OSO2-S10` / [X_T1_camp_mods_menu_10_lines_scroll.png](shots/X_T1_camp_mods_menu_10_lines_scroll.png), [U14_T2_hq_main_bottom_band_one_button.png](shots/U14_T2_hq_main_bottom_band_one_button.png)
- **위치**: `X_T1_camp_mods_menu_10_lines_scroll.png` 6번째 선택지(`x 505~785, y 755~785`) 및 `U14_T2_hq_main_bottom_band_one_button.png` 오른쪽 끝 분류 버튼(`x 1550~1805, y 440~495`)
- **무엇이 어떻게 보이는가**: [직접 확인 + 관찰 대조] 같은 화면(`군사 지휘 본부`, [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L50))으로 들어가는데 야영 `모드 기능` 메뉴에는 `기사단 군대 지휘`, 기사단 본부 탭에는 `군사 지휘`(설정 버튼도 `군사 지휘 설정`, [L44](work/G2_FLOW_OBS_R2.md#L44))로 적혀 이름이 서로 다르다.
- **어긋난 규칙 / UX**: `R11`, `U1`, `U5`
- **고치는 방향**: 야영 `모드 기능` 메뉴의 `기사단 군대 지휘`를 `기사단 군사 지휘`로 고쳐 모든 진입점과 화면 이름을 통일한다.

#### C-12 [중] 속성 용어 `근력`·`지력`·`매력`이 타 모드의 `힘`·`지능`·`카리스마`와 불일치
- **화면 ID / 캡처**: `OSO2-S03a` / `OSO2-S04a` / [OSO2-G15_T2_zero_cost_apply.png](shots/OSO2-G15_T2_zero_cost_apply.png), [OSO2-G17_T2_cheat_stat_edit_before_equip.png](shots/OSO2-G17_T2_cheat_stat_edit_before_equip.png)
- **위치**: 왼쪽 `속성` 열(`x 135~250, y 265~425`)
- **무엇이 어떻게 보이는가**: [직접 확인 + 관찰·기능 자료 대조] `개인 기사단 능력치 수정` 화면의 4대 속성은 `근력`·`민첩`·`지력`·`매력`으로 표기된다. 반면 [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L20), [L51](work/G2_FLOW_OBS_R2.md#L51) 및 [FEATURES.md](context/FEATURES.md#L82)에 따르면 OMCS 지휘관 상세는 `힘`·`민첩`·`지능`·`매력`, PCTF와 Pendor Tweaks는 `카리스마`를 쓰고 있어(타 모드 캡처는 본 묶음에 없음) 모드마다 같은 속성 이름이 다르다.
- **어긋난 규칙 / UX**: `R11`, `U5`
- **고치는 방향**: 게임 한국어 번역 기준(원본 캐릭터 창 표기)에 맞춰 OSO·OMCS·PCTF·Tweaks 전체의 4대 속성 용어를 하나로 통일한다.

#### C-13 [중] 야영 하위 메뉴(`모드 기능`·`이름, 깃발, 복장`)에서 다른 메뉴로 들어간 뒤 복귀 시 원래 하위 메뉴로 돌아오지 않음
- **화면 ID / 캡처**: `CMP-S03` / `CMP-S02` / [X_T1_camp_mods_menu_10_lines_scroll.png](shots/X_T1_camp_mods_menu_10_lines_scroll.png), [OSO2-G06_T3_rename_menu_no_order_line_new_game.png](shots/OSO2-G06_T3_rename_menu_no_order_line_new_game.png)
- **위치**: `X_T1_camp_mods_menu_10_lines_scroll.png` 첫 줄 `병종 공방 (PCTF)`(`x 485~805, y 495~525`), `OSO2-G06_T3_rename_menu_no_order_line_new_game.png` 첫 줄 `민간 복장 설정.`(`x 520~765, y 655~685`)
- **무엇이 어떻게 보이는가**: [흐름 자료 확인] [FEATURES.md](context/FEATURES.md#L32)는 "하위 메뉴에서 고른 일이 끝나면 그 하위 메뉴로 돌아온다"고 정의하지만, [UX_FLOWS.md](work/UX_FLOWS.md#L102)에 따르면 `모드 기능`의 `병종 공방 (PCTF)`과 `이름, 깃발, 복장`의 `민간 복장 설정.`·칭호·기사단 이름 등 메뉴형 선택지는 돌아갈 때 원래 하위 메뉴가 아니라 상위 `행동 메뉴`로 빠져나간다.
- **어긋난 규칙 / UX**: `U1`
- **고치는 방향**: `병종 공방`과 `민간 복장·칭호·기사단 이름` 메뉴의 `돌아가기` 목적지를 각각 `menu_camp_mods`·`menu_camp_names`로 맞춘다.

#### C-14 [중] 전투 7번 대형(총사대) 표식이 `7 Unnamed 1 1`로 영어·숫자가 이어져 인원수 오독 유발
- **화면 ID / 캡처**: `RTC-S03`·`RTC-S06` (시나리오 `PCTF2-G12`) / [PCTF2-G12_T1_seventh_division_label.png](shots/PCTF2-G12_T1_seventh_division_label.png), [PCTF2-G12_T1_seventh_division_selected.png](shots/PCTF2-G12_T1_seventh_division_selected.png) (연관 엔진 화면: [PCTF2-G12_T1_party_class_gunner.png](shots/PCTF2-G12_T1_party_class_gunner.png))
- **위치**: 전장 중앙 아군 머리 위 초록 이름표(`x 1020~1205, y 455~480`), 하단 3번째 힌트 줄(`x 635~895, y 948~970`), 연관 부대 창 `병과` 버튼(`x 1015~1215, y 405~450`)
- **무엇이 어떻게 보이는가**: [직접 확인] ① PCTF 미리 만든 군단(`불사조 군단 12트리`)의 총사대가 7번 병과에 배정되면서 기본 영어 이름 `Unnamed 1`이 전투 이름표와 하단 `고른 대형: Unnamed 1`에 그대로 나타난다(나머지 `Infantry`·`Archers`·`Cavalry`도 엔진/원본 영어 병과명 그대로 노출). ② 특히 RTC 이름표 형식이 구분자 없는 `<번호> <이름> <인원>`이라 `7 Unnamed 1 1`처럼 병과명 끝 숫자 `1`과 인원수 `1`이 나란히 붙어 인원수를 `11`로 오독하기 쉽다. ③ 연관된 **엔진/원본 부대 창**([PCTF2-G12_T1_party_class_gunner.png](shots/PCTF2-G12_T1_party_class_gunner.png))에서도 `병과` 버튼 폭이 좁아 `Unnamed 1`의 끝자리 `1`이 오른쪽 테두리에 잘려 `Unnamed`만 보인다.
- **어긋난 규칙 / UX**: `U3`, `R4`(연관 부대 창 잘림 — 엔진/원본 UI + PCTF 7번 배정 영향), 문구(영어 잔재)
- **고치는 방향**: RTC 이름표에 구분자(예: `7. Unnamed 1 (1명)`)를 넣어 병과명 숫자와 인원수를 가르고, PCTF 군단 불러오기 또는 번역 단계에서 7번 병과(총사대) 기본 이름을 짧은 한글로 지정할 수 있는지 검토한다.

#### C-15 [중] 전장 지휘 사용자 키에 `Left Ctrl` 배정 시 고정 키 `Ctrl 더하기`와 충돌·경고 없음
- **화면 ID / 캡처**: `RTC-S03` (시나리오 `PCTF2-G12`, `RTC-G02`) / [PCTF2-G12_T1_seventh_division_label.png](shots/PCTF2-G12_T1_seventh_division_label.png), [PCTF2-G12_T1_seventh_division_selected.png](shots/PCTF2-G12_T1_seventh_division_selected.png)
- **위치**: 상단 힌트 줄 가운데(`x 560~1065, y 25~45`, `Up Arrow Down Arrow 속도 (Left Ctrl 처음)`) 및 하단 둘째 줄 왼쪽(`x 330~665, y 920~945`, `1~9 대형 고르기 (Ctrl 더하기)`)
- **무엇이 어떻게 보이는가**: [직접 확인 + 관찰 대조] 상단 힌트의 `Left Ctrl 처음`과 하단 힌트의 `Ctrl 더하기`가 동시에 표시되어 같은 `Ctrl` 키가 두 동작에 겹쳐 배정되어 있다. [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L97)에 따르면 `Ctrl + 숫자`로 대형을 추가 선택할 때마다 카메라 속도가 `100%`로 함께 초기화되나, 고정 키(`Ctrl`, `1~9`, `0`)와의 충돌을 알려 주는 경고가 어디에도 없다.
- **어긋난 규칙 / UX**: `U4`
- **고치는 방향**: `전장 지휘` 설정 화면의 조작 안내에 고정 예약 키(`Ctrl`, `1~9`, `0`)를 피하라는 문구를 넣거나, 예약 키가 배정되었을 때 경고를 표시한다.

---

### 등급: 하 (10건)

#### C-16 [하] 기사단 본부 화면의 하단 안내 문구가 위쪽 카드 아래 테두리선에 맞닿음
- **화면 ID / 캡처**: `OSO2-S10` (U14) / [U14_T2_hq_main_bottom_band_one_button.png](shots/U14_T2_hq_main_bottom_band_one_button.png)
- **위치**: 중앙 하단 `분류: 병력` 카드 바로 아래(`x 635~1290, y 705~735`)
- **무엇이 어떻게 보이는가**: [직접 확인] `기능 버튼을 누르면 해당 화면으로 갑니다.` 문구의 윗머리가 바로 위 `분류: 병력` 카드의 하단 테두리선에 틈 없이 맞닿아 살짝 겹쳐 보인다.
- **어긋난 규칙 / UX**: `R4` (간격·정렬)
- **고치는 방향**: 안내 문구의 y 좌표를 아래로 12~16 내려 카드 테두리와 여백을 띄운다.

#### C-17 [하] 군대 프리셋 구성 화면의 `빼기` 버튼끼리 위아래 테두리가 틈 없이 맞닿음
- **화면 ID / 캡처**: `OSO2-S15` (시나리오 `OSO2-G32`) / [OSO2-G32_T2_preset_compose.png](shots/OSO2-G32_T2_preset_compose.png)
- **위치**: 오른쪽 구성 목록의 `빼기` 버튼 열(`x 1620~1795, y 245~345`)
- **무엇이 어떻게 보이는가**: [직접 확인] `불사조 기사` 줄과 `불사조 잿불단원` 줄의 `빼기` 버튼 갈색 외곽 테두리가 틈 없이 맞닿아 한 덩어리로 붙어 보인다(바로 옆 숫자 상자 `[200]`끼리는 명확한 틈이 있음).
- **어긋난 규칙 / UX**: `R4` (간격)
- **고치는 방향**: `빼기` 버튼 높이를 약간 줄이거나 목록 행 간격을 4~6 늘려 버튼 사이에 빈 틈을 둔다.

#### C-18 [하] PCTF 설정 화면 공용 파일 버튼 세로 간격 과밀, 구분선 비대칭, 버튼 글자 크기 들쭉날쭉
- **화면 ID / 캡처**: `PCTF2-S07` / `PCTF2-S10` / [PCTF2-G13_T2_new_name_saved.png](shots/PCTF2-G13_T2_new_name_saved.png), [PCTF2-G16_T2_full_notice.png](shots/PCTF2-G16_T2_full_notice.png), [PCTF2-S06_T3_sync_state.png](shots/PCTF2-S06_T3_sync_state.png), [PCTF2-S10_T2_thirty_files.png](shots/PCTF2-S10_T2_thirty_files.png)
- **위치**: 가운데 공용 파일 4버튼 묶음(`x 440~1535, y 625~740`), 그 아래 얇은 가로선(`x 715~1810, y 748`), 하단 버튼 줄(`y 915~975`)
- **무엇이 어떻게 보이는가**: [직접 확인] ① `선택 파일에 저장`과 `자동 동기화 켜기`, `선택 파일 불러오기`와 `선택 파일 삭제` 사이의 세로 틈이 약 2~3px로 테두리가 거의 맞닿아 있다. ② 그 아래 `새 파일 이름` 줄 위 가로 구분선이 왼쪽 끝이 아니라 화면 가운데(`x≈715px`)에서 시작해 위쪽 전체 폭 구분선과 비대칭이다(*추정*: R5 구역 회피). ③ 가운데 버튼 글자 크기가 하단 `병종 공방 전체 초기화`·`뒤로` 버튼 글자 크기보다 눈에 띄게 크다. *(참고: [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L74)에는 긴 군단 이름 불러오기 시 좌상단 알림이 제목 `병종 공방 설정`에 닿는 현상이 적혀 있으나 해당 장면 캡처는 본 묶음에 없다.)*
- **어긋난 규칙 / UX**: `R4` (간격·정렬)
- **고치는 방향**: 공용 파일 2행 버튼의 세로 간격을 8~10 넓히고, 버튼 글꼴 크기와 구분선 시작 위치를 화면 전체 틀에 맞게 다듬는다.

#### C-19 [하] 개인 기사단 지부 건설 중 화면의 `완공 시` 안내에 OSO2 신규 기능 누락
- **화면 ID / 캡처**: `OSO2-S01b` / [OSO2-S01b_T1_chapter_building.png](shots/OSO2-S01b_T1_chapter_building.png)
- **위치**: 중앙 카드 하단 안내 줄(`x 140~1020, y 535~565`)
- **무엇이 어떻게 보이는가**: [직접 확인] `완공 시: 신병 성별 기준, 장비 개선, 모집소와 승급소에서 개인 기사단 선택`만 적혀 있고, 지부 완공 후 실제로 함께 열리는 OSO2 기능인 `능력치 수정`과 `이름 바꾸기`가 빠져 있다([OSO2-S01c_T1_chapter_done.png](shots/OSO2-S01c_T1_chapter_done.png)와 대조).
- **어긋난 규칙 / UX**: `U3`, `U6`
- **고치는 방향**: 안내 문구에 `능력치 수정, 이름 바꾸기`를 추가한다.

#### C-20 [하] 능력치 수정 화면의 개명 병종 이름 미표시, 치트 모드 하단 아이콘 누락, 탭 전환 시 미저장 값 폐기
- **화면 ID / 캡처**: `OSO2-S03a` / `OSO2-S04a` / [OSO2-G15_T2_zero_cost_apply.png](shots/OSO2-G15_T2_zero_cost_apply.png), [OSO2-G17_T2_cheat_stat_edit_before_equip.png](shots/OSO2-G17_T2_cheat_stat_edit_before_equip.png), [OSO2-G17_T2_cheat_equip_changed_back_to_stat_edit.png](shots/OSO2-G17_T2_cheat_equip_changed_back_to_stat_edit.png) (연관: [OSO2-G01_T2_renamed.png](shots/OSO2-G01_T2_renamed.png))
- **위치**: 상단 `기사`/`하사관` 버튼(`x 1110~1710, y 110~170`), 하단 바(`x 165~1750, y 910~975`)
- **무엇이 어떻게 보이는가**: [직접 확인 + 문서 대조] ① 병종 이름을 `G2KNT`·`G2SGT`로 바꾼 뒤에도 능력치 수정 화면 어디에도 개명된 병종 이름이 나오지 않고 `기사`·`하사관`만 표시된다(`OSO2-G01` 개인 기사단 탭에서도 개명한 기사단 이름 `G2ORD` 자체는 보이지 않음). ② 같은 화면인데 일반 모드(`OSO2-G15`)에서는 하단 `되돌리기`·`적용` 왼쪽에 아이콘이 있고, 치트 모드(`OSO2-G17`)에서는 `장비 고르기`만 아이콘이 남아 `되돌리기`·`적용` 아이콘이 빠졌다. ③ [SCREENS.md](work/SCREENS.md#L153)에 따르면 수정 중 `기사`↔`하사관`을 바꾸면 고치던 값이 확인 없이 버려진다.
- **어긋난 규칙 / UX**: `R9` (같은 화면 안 틀 일관성), `U3`, `U2`
- **고치는 방향**: 상단 머리 줄에 선택 병종의 실제 이름(`G2KNT` 등)을 표시하고, 치트 모드 하단 버튼 아이콘 규칙을 일반 모드와 맞추며, 탭 전환 시 미적용 값 소실 안내를 둔다.

#### C-21 [하] 군대 프리셋 화면의 붉은 글자 용도(R21) 및 `사용 불가` 프리셋의 예상 비용 표시
- **화면 ID / 캡처**: `OSO2-S15` (시나리오 `OSO2-G32`) / [OSO2-G32_T2_army_preset.png](shots/OSO2-G32_T2_army_preset.png)
- **위치**: 오른쪽 상세 카드(`x 885~1490, y 295~590`)
- **무엇이 어떻게 보이는가**: [직접 확인] ① `사용 불가: 모집도 주둔군도 안 되는 병종이 있습니다.`와 구할 수 없는 병종 4줄(`그리폰 기사 100명` 등)이 붉은 글자로 표시되어 있다. 아래 범례(`붉은색: 구할 수 없음`)로 뜻은 읽히지만 R21("붉은 글자는 고른 것과 위험 버튼에만")과 어긋난다. ② 아예 편성할 수 없는 `사용 불가` 프리셋인데도 `모자란 인원 모집 예상 비용 119600 디나르`가 그대로 표시되어 구할 수 없는 병종까지 포함한 비용처럼 오해할 수 있다.
- **어긋난 규칙 / UX**: `R21`, `U3`
- **고치는 방향**: `사용 불가` 상태에서는 예상 비용 줄을 흐리게 표시하거나 `(구할 수 없는 병종 제외)`를 덧붙이고, 구할 수 없는 항목 색상을 R21 기준에 맞게 정리한다.

#### C-22 [하] 전체 아이템 상점 검색 줄과 격자 사이 틈 과밀 및 하단 바 좌우 비대칭
- **화면 ID / 캡처**: `MISC-S03` / [MISC-S03_T1_camp_shop_baggage.png](shots/MISC-S03_T1_camp_shop_baggage.png)
- **위치**: `이름 찾기`·`검색 지우기` 버튼 아래(`x 650~1180, y 202~208`), 하단 바(`x 75~1850, y 910~990`)
- **무엇이 어떻게 보이는가**: [직접 확인] ① `이름 찾기`·`검색 지우기` 버튼의 하단 테두리가 아이템 격자 상단 검은 틀에 거의 맞닿아 있다(약 2~4px; [FEATURES.md](context/FEATURES.md#L221) 알려진 제한 기재). ② 하단 바의 `이전` 버튼은 왼쪽 끝에 바짝 붙어 있는 반면 `닫기` 버튼은 오른쪽 끝이 아니라 오른쪽 상세 구역 가운데에 놓여 오른쪽 여백이 크게 남으며, 마지막 쪽(2/2)에서 `다음` 버튼이 흐리게 남지 않고 아예 사라진다.
- **어긋난 규칙 / UX**: `R4` (간격), `R21` (하단 바 오른쪽 끝 정렬)
- **고치는 방향**: 검색 줄과 격자 사이 간격을 넓히고, `닫기` 버튼을 하단 바 맨 오른쪽 끝으로 맞춘다.

#### C-23 [하] 전투 화면 하단 3번째 힌트 줄의 과도한 빈 공백
- **화면 ID / 캡처**: `RTC-S03` (시나리오 `PCTF2-G12`) / [PCTF2-G12_T1_seventh_division_label.png](shots/PCTF2-G12_T1_seventh_division_label.png), [PCTF2-G12_T1_seventh_division_selected.png](shots/PCTF2-G12_T1_seventh_division_selected.png)
- **위치**: 화면 맨 아래 힌트 3번째 줄(`x 635~1280, y 948~970`)
- **무엇이 어떻게 보이는가**: [직접 확인] `고른 대형: Unnamed 1`과 `(몸은 숨기고 대역이 싸웁니다)` 사이에 약 120px(8~10칸 상당)의 빈 공백이 벌어져 한 줄이 둘로 끊겨 보인다.
- **어긋난 규칙 / UX**: 정렬·간격 ([RULES2.md](work/RULES2.md#L53))
- **고치는 방향**: `고른 대형` 문자열 뒤에 꼬리표를 2칸 안팎 간격으로 자연스럽게 이어 붙인다.

#### C-24 [하] 야영 `모드 기능` 메뉴의 `병종 공방 (PCTF)` 영어 약자 잔재
- **화면 ID / 캡처**: `CMP-S03` / [X_T1_camp_mods_menu_10_lines_scroll.png](shots/X_T1_camp_mods_menu_10_lines_scroll.png)
- **위치**: 첫 번째 메뉴 줄(`x 485~805, y 495~525`)
- **무엇이 어떻게 보이는가**: [직접 확인] `외교`, `중립 세력 국가화`, `전체 아이템 상점`, `중립 국가 지위와 모집` 등 다른 항목은 모두 한국어만 쓰는데 첫 줄 `병종 공방 (PCTF)`만 내부 영어 약자 `(PCTF)`를 그대로 노출한다.
- **어긋난 규칙 / UX**: `R11`, 문구(영어 잔재)
- **고치는 방향**: `(PCTF)`를 빼고 `병종 공방` 또는 `병종 공방 (커스텀 병종 트리)`로 고친다.

#### C-25 [하] 기사단 요새·본부 안에서 `기사단 요새 설정`으로 바로 가는 진입점 부재 (U14)
- **화면 ID / 캡처**: `OSO2-S10` / U14 / [U14_T2_hq_main_bottom_band_one_button.png](shots/U14_T2_hq_main_bottom_band_one_button.png), [U14_T2_stronghold_menu_six_lines.png](shots/U14_T2_stronghold_menu_six_lines.png)
- **위치**: `U14_T2_hq_main_bottom_band_one_button.png` 하단 바(`x 70~1850, y 905~985`), `U14_T2_stronghold_menu_six_lines.png` 메뉴 줄(`x 420~870, y 655~950`)
- **무엇이 어떻게 보이는가**: [직접 확인 + 흐름 자료 대조] 기사단 본부 하단 바에 `요새 메뉴로` 버튼 하나만 가운데 있어 좌우가 비어 있고, 요새 메뉴 6줄에도 설정 항목이 없어 요새 운영 중 설정을 바꾸려면 요새를 나가 `야영 → [펜도르의 예언] 모드 설정 → 기사단 요새`로 돌아가야 한다([UX_FLOWS.md](work/UX_FLOWS.md#L257)).
- **어긋난 규칙 / UX**: `U1`, `U6`
- **고치는 방향**: `기사단 본부` 하단 바 왼쪽(또는 가운데)에 `요새 설정` 버튼을 더하고, `요새 메뉴로`를 오른쪽에 배치(R21)해 요새 안에서 바로 설정을 열 수 있게 한다.

---

## 3. 엔진(게임 본체)·원본 모듈 화면 관찰 (자체 모드 결함 제외)

- **원본 부대 창** ([PCTF2-G12_T1_party_class_gunner.png](shots/PCTF2-G12_T1_party_class_gunner.png), [PCTF2-G12_T1_seventh_division.png](shots/PCTF2-G12_T1_seventh_division.png), [PCTF2-S02_T1_two_upgrade_buttons.png](shots/PCTF2-S02_T1_two_upgrade_buttons.png)):
  - 병과 목록(`Infantry`~`Unnamed 3`) 영어 표기, 비활성 승급 버튼 `불사조 화기신병(으)로 승급(1200 디나르)` 및 `병과 이름 변경` 버튼 글자의 좌우 테두리 접촉, 조사 병기 `(으)로`·`은(는)`, 병과 팝업 내 현재 선택 강조 없음, `주간유지비:` vs `주간 유지비:` 띄어쓰기 차이는 원본/pandol 번역 화면의 동작이다. (단, 7번 `Unnamed 1`이 전투 이름표 `7 Unnamed 1 1`에 이어지는 문제는 `C-14`로 별도 지적.)
- **원본 상인 거래·주둔군 교환·보고서 메뉴** ([MISC-G09_T3_baggage_resell.png](shots/MISC-G09_T3_baggage_resell.png), [OSO2-G02_T2_after_restart_garrison.png](shots/OSO2-G02_T2_after_restart_garrison.png), [OSO2-G02_T2_after_restart_party.png](shots/OSO2-G02_T2_after_restart_party.png), [X-G03_T3_relations_day1_bottom.png](shots/X-G03_T3_relations_day1_bottom.png)):
  - `소지금: 50디나르` 띄어쓰기, 보고서 스크롤 상단 반쪽 걸침 및 스크롤바와 일러스트 겹침은 모두 엔진/원본 화면 기본 동작이다.
- **원본 게임 메뉴 강조색·문체** ([OSO2-G06_T3_rename_menu_no_order_line_new_game.png](shots/OSO2-G06_T3_rename_menu_no_order_line_new_game.png), [U14_T2_stronghold_menu_six_lines.png](shots/U14_T2_stronghold_menu_six_lines.png)):
  - 마우스를 올린 첫 줄(`민간 복장 설정.`, `기사단 성의 회관으로 간다.`)의 밝은 연두색 저대비는 엔진 기본 `game_menu` 강조색이며, `기사단 성의 회관으로 간다.`에만 마침표가 붙은 것은 원본 번역 문자열과 추가 선택지가 섞인 영향이다.
- **아이템 툴팁 위치·색상** ([MISC-S03_T1_camp_shop_baggage.png](shots/MISC-S03_T1_camp_shop_baggage.png)):
  - 왼쪽 첫 칸(`보급 마차`) 호버 툴팁이 화면 왼쪽 테두리 가장자리까지 걸치는 점과 `부대 사기 +60`의 어두운 파란 글자색은 엔진 기본 툴팁 처리다.

---

## 4. 참고 (취향 수준·확인 거리)

1. **무역품 2쪽의 값 `1` 퀘스트 아이템 진열** ([MISC-S03_T1_camp_shop_baggage.png](shots/MISC-S03_T1_camp_shop_baggage.png)): [직접 확인] 2행 5·6열에 갑옷·말 아이콘 아이템이 값 `1`로 진열되어 있다([G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L124)에 따르면 퀘스트 아이템 `오래된 마갑`·`펜도르 왕실 혈통마`). 전체 아이템 상점 설계상 퀘스트 아이템 진열을 허용하는지 확인해 볼 만하다.
2. **장비 개선 42갈래 순차 넘김** ([OSO2-G01_T2_renamed.png](shots/OSO2-G01_T2_renamed.png), [OSO2-S01c_T1_chapter_done.png](shots/OSO2-S01c_T1_chapter_done.png), [OSO2-G17_T2_cheat_stat_edit_before_equip.png](shots/OSO2-G17_T2_cheat_stat_edit_before_equip.png)): 42개 갈래를 `이전`/`다음`으로 한 칸씩만 넘겨야 해(최대 21회 클릭) 대분류 점프나 콤보 상자가 있으면 편리하다([G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L187)).
3. **버튼 어미·남은 시간 단위 차이** ([OSO2-S01b_T1_chapter_building.png](shots/OSO2-S01b_T1_chapter_building.png)): 하단 `시설로 이동` 버튼이 옆의 `본부로` 및 [SCREENS.md](work/SCREENS.md#L144)(`시설로`)와 어미가 다르고, 건설 남은 시간은 `168시간`·장비 교체 남은 시간(`OSO2-S01d`)은 `1일 남음`으로 단위가 다르다.
4. **치트 능력치 수정 안내 문구 다듬기 및 하단 버튼 순서** ([OSO2-G17_T2_cheat_stat_edit_before_equip.png](shots/OSO2-G17_T2_cheat_stat_edit_before_equip.png)): `장비 화면에서 바꾼 장비는 돌아오면 바로 바뀝니다(치트).`는 `바꾼 ... 바뀝니다`가 겹치므로 `고른 장비는 돌아오면 바로 적용됩니다(치트).`처럼 다듬으면 자연스럽다. 또한 하단 바에서 `장비 고르기`가 `되돌리기` 왼쪽에 놓여 일반 모드(`되돌리기`가 맨 왼쪽)와 순서가 다르다.
5. **기존 자동 이름 프리셋 편집 시 빈 입력칸** ([OSO2-G32_T2_preset_compose.png](shots/OSO2-G32_T2_preset_compose.png)): `프리셋 1`을 열었을 때 `이름:` 칸이 비어 있어(`비우면 자동 이름` 안내 있음) 처음에는 이름이 지워진 것으로 잠깐 헷갈릴 수 있다.
6. **전투 하단 힌트와 초상 사이 좁은 틈** ([PCTF2-G12_T1_seventh_division_label.png](shots/PCTF2-G12_T1_seventh_division_label.png)): 하단 둘째 줄 끝 `F10 끝내기`와 오른쪽 아래 투구 초상 사이 간격이 약 20px로 좁아, `F10`보다 긴 키 이름을 배정하면 닿을 여지가 있다.
7. **글꼴 미세 번짐 및 미촬영 이중 알림** ([PCTF2-G13_T2_new_name_saved.png](shots/PCTF2-G13_T2_new_name_saved.png), [PCTF2-G16_T2_full_notice.png](shots/PCTF2-G16_T2_full_notice.png), [PCTF2-S10_T2_thirty_files.png](shots/PCTF2-S10_T2_thirty_files.png)): 좌상단 `[G2T01] 파일에 저장했습니다`의 `에` 오른쪽 위에 아주 작은 점이 찍혀 보이나 비트맵 글꼴 아틀라스 번짐으로 추정된다(오탈자 아님). [G2_FLOW_OBS_R2.md](work/G2_FLOW_OBS_R2.md#L72), [L74](work/G2_FLOW_OBS_R2.md#L74)의 좌상단·좌하단 이중 알림과 긴 군단 이름 시 제목 접촉은 해당 장면 캡처가 없어 참고로만 적는다.

---

## 5. 캡처 없음 (묶음 C 대상 `SCREENS.md` 화면 중 본 폴더 미포함)

아래 화면 상태는 `shots/`에 캡처가 없으므로 직접 시각 검수를 하지 않고 **캡처 없음**으로 둔다.

- **OSO2**: `OSO2-S01a`(지부 없음), `OSO2-S02b~d`(이름 오류·적용·취소), `OSO2-S03b~k`(하사관·올림/내림 색·자금 부족·확인 패널·비용 무료 치트), `OSO2-S04b~c`, `OSO2-S05a~d`(치트 장비 화면), `OSO2-S06a~b`(치트 화면), `OSO2-S07a~c`(수치 설정 16~19쪽), `OSO2-S08a~b`(기사단 요새 설정 화면), `OSO2-S09a~g`(내보내기/가져오기), `OSO2-S11`(모집소), `OSO2-S12`(승급소), `OSO2-S13a~b`(장비 개선 상점), `OSO2-S14`(운영 기록), `OSO2-S16a~b`
- **PCTF2**: `PCTF2-S01`, `PCTF2-S03`~`S05`, **`PCTF2-S06`**(파일 있음+동기화 켜짐 — 파일명은 있으나 실제 캡처는 꺼짐 상태 `S07`), `PCTF2-S08`~`S09`, `PCTF2-S11`(확인창 5종), `PCTF2-S12`~`S14`(병종 편집 비용·경험치 5자리 숫자 상자 잘림)
- **MISC**: `MISC-S01`~`S02`(Pendor Tweaks 성장·부대 쪽), `MISC-S04`(요새 보급창고 10% 할인 450), `MISC-S06`~`S07`(들판 조우·전투 합류 메뉴) *(단, `MISC-S05` 보급 마차 구매가 500 툴팁은 `MISC-S03` 캡처에 함께 찍혀 확인됨)*

---

## 6. 최종 요약표

| 항목 | 내용 |
| --- | --- |
| **본 캡처 수** | **29장** (`shots/` 전수 열람; 지적 없음 7장[자체 모드 1장 + 엔진/원본 6장], 지적 연관 22장) |
| **지적 수 (상 / 중 / 하)** | **총 25건** — **상 0건** / **중 15건**(`C-01`~`C-15`) / **하 10건**(`C-16`~`C-25`) |
| **규칙·UX별 지적 수** *(복수 해당 중복 집계)* | **화면 규칙**: `R4` 6건(`C-01`, `C-14`, `C-16`, `C-17`, `C-18`, `C-22`), `R11` 4건(`C-04`, `C-11`, `C-12`, `C-24`), `R21` 4건(`C-04`, `C-07`, `C-21`, `C-22`), `R9` 1건(`C-20`), `R22` 1건(`C-10`), `R23` 1건(`C-04`) *(그 밖 `R1`~`R3`, `R5`~`R8`, `R10`, `R12`~`R20` 직접 위반 0건)*<br>**UX 관점**: `U3` 9건(`C-02`, `C-05`, `C-06`, `C-08`, `C-09`, `C-14`, `C-19`, `C-20`, `C-21`), `U2` 5건(`C-02`, `C-03`, `C-06`, `C-08`, `C-20`), `U1` 4건(`C-01`, `C-11`, `C-13`, `C-25`), `U5` 4건(`C-04`, `C-10`, `C-11`, `C-12`), `U6` 3건(`C-08`, `C-19`, `C-25`), `U4` 1건(`C-15`)<br>**기타(문구·간격)**: 4건(`C-07` 조사 병기, `C-14`·`C-24` 영어 잔재, `C-23` 힌트 공백) |
| **가장 중요한 지적 5건** | 1. **C-01 (중, `R4`·`U1`)**: 야영 `모드 기능` 메뉴([X_T1_camp_mods_menu_10_lines_scroll.png](shots/X_T1_camp_mods_menu_10_lines_scroll.png))가 10줄 이상이 되며 유일한 복귀 선택지 `행동 메뉴로 돌아간다.`가 화면 밖 아래로 밀림.<br>2. **C-02 (중, `U3`·`U2`)**: PCTF 설정([PCTF2-G16_T2_full_notice.png](shots/PCTF2-G16_T2_full_notice.png))에서 30/30 만석으로 `G2T08` 저장이 실패했는데 좌상단 상시 알림에 이전 성공 문구(`[G2T07] 파일에 저장했습니다`)가 그대로 남아 실패를 가림.<br>3. **C-03 (중, `U2`)**: PCTF 설정([PCTF2-G13_T2_new_name_saved.png](shots/PCTF2-G13_T2_new_name_saved.png), [UX_FLOWS.md](work/UX_FLOWS.md#L329))의 `새 이름으로 저장`이 모든 세이브가 공유하는 기존 공용 파일과 같은 이름일 때 확인 없이 즉시 덮어씀.<br>4. **C-06 (중, `U3`·`U2`)**: 전체 아이템 상점([MISC-S03_T1_camp_shop_baggage.png](shots/MISC-S03_T1_camp_shop_baggage.png))에서 `분류`를 `무역품`으로 바꾼 뒤에도 이전 분류의 방패 `에우노미아의 증표`(52,500 디나르)가 오른쪽 구매 창에 남아 오구매 위험이 있음.<br>5. **C-04 (중, `R23`·`R21`·`R11`·`U5`)**: PCTF 설정 화면([PCTF2-S06_T3_sync_state.png](shots/PCTF2-S06_T3_sync_state.png) 외 3장)에서 `켜짐`/`꺼짐`(R23), 설정 복귀 버튼 `뒤로`(R21), `기본값` 버튼 부재 등 공통 규칙·타 모드 설정 화면과의 불일치가 집중됨. |
