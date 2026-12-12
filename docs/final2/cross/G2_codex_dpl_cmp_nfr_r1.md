# G2 2차 최종 검수 보고서 — 묶음 B

요청된 캡처 55장을 모두 원본 해상도로 확인했다. 확인된 결함은 총 15건이며, 등급별로 상 3건·중 10건·하 2건이다.

> 검수 한계: 터미널 사용 금지 조건을 준수했으며, 현재 제공된 도구에는 로컬 Markdown을 직접 여는 기능이 없어 `SCREENS.md`, `RULES2.md`, `UX_FLOWS.md`, `G2_FLOW_OBS.md`, `CAPTURE_MAP.md`, `FEATURES.md` 본문을 읽을 수 없었다. 따라서 R1~R23 번호를 추측해서 붙이지 않았고, 캡처에서 직접 확인되는 시각·UX 기준으로 판정했다. 동적 흐름이 필요한 항목은 별도로 추정임을 표시했다.

## 결함

### 1. [상] 선전포고 확인 창과 배경 화면이 심하게 겹침

- 화면/파일:
  - DPL-S10 — `DPL-S10_T2_war_confirm.jpg`
  - T2_DPL-G07 — `T2_DPL-G07_war_confirm_overlap_2.jpg`
  - T2_DPL-G25 — `T2_DPL-G25_confirm_target_changed_to_war_nation.jpg`
  - T2_DPL-G25 — `T2_DPL-G25_declare_confirm_overlap.jpg`
- 확인 방식: 직접 관찰
- 위치: 중앙 약 x270~1650, y250~790
- 관찰: 확인 창 본문이 배경의 국가 정보·조약 목록·선전포고 안내문 위에 겹친다. `확인/취소` 버튼도 뒤쪽 외교 버튼과 포개져 어느 계층의 버튼인지 알아보기 어렵다.
- 어긋난 기준: 글자·버튼 겹침, 모달 가독성, 배경 조작 차단
- 고치는 방향: 불투명한 모달 차단막을 사용하고 배경 버튼과 텍스트를 숨기거나 비활성화한다.

### 2. [상] 확인 창이 열린 상태에서 대상이 이미 전쟁 중인 국가로 바뀜

- 화면/파일: T2_DPL-G25 — `T2_DPL-G25_confirm_target_changed_to_war_nation.jpg`
- 확인 방식: 직접 관찰 + 파일명과 상태를 이용한 흐름 추정
- 위치: 왼쪽 국가 목록과 중앙 확인 창
- 관찰: 배경에서 선택된 `바쿠스 제국`의 상태가 이미 `전쟁`인데, 열린 확인 창은 바쿠스 제국에 선전포고한다고 표시한다. 모달 뒤 국가 선택이 입력을 받은 것으로 보인다.
- 어긋난 기준: 모달 입력 독점, 확인 대상 고정, 잘못된 대상에 대한 실행 방지
- 고치는 방향: 모달을 여는 순간 대상 ID를 고정하고, 닫힐 때까지 배경 목록의 마우스·키보드 입력을 차단한다.

### 3. [상] 주간 예산 화면을 월드 알림이 가려 수치를 읽을 수 없음

- 화면/파일: X — `X_T2_budget_menu_notice_overlap.jpg`
- 확인 방식: 직접 관찰
- 위치: 왼쪽 약 x55~970, y360~890
- 관찰: 여러 색의 전투·훈련·정산 알림이 예산 항목과 합계 위에 그대로 출력된다. 일부 항목 이름과 금액은 사실상 읽을 수 없다.
- 어긋난 기준: 글자 겹침, 재정 정보 가독성
- 고치는 방향: 예산 화면 진입 시 월드 알림 레이어를 숨기거나, 예산 영역 밖으로 클리핑한다.
- 원본/엔진 표시: 예산 화면 자체는 원본 계열로 보이며, 문제는 알림 레이어와의 통합이다.

### 4. [중] 관계 값이 `-120`까지 내려가 다른 화면의 범위와 불일치

- 화면/파일: X — `X_T1_relation_notice_minus120.jpg`
- 확인 방식: 직접 관찰 + 범위 추정
- 위치: 왼쪽 아래 알림, 약 x40~650, y790~880
- 관찰: `현재 -120`이라고 표시된다. 외교 목록의 적대 관계는 `-100`으로 표시되는 것과 범위가 일치하지 않는다.
- 어긋난 기준: 값 범위·표시값 일관성
- 고치는 방향: 관계 값을 공통 범위로 제한하고, 상태표와 알림이 같은 원천 값을 사용하게 한다.

### 5. [중] 한국어 조사가 해결되지 않고 선택지 형태로 노출됨

- 화면/파일:
  - `DPL-S12_T2_no_tribute.jpg`
  - `DPL-S12_T2_tribute_we_pay.jpg`
  - `DPL-S13_T2_demand_fief_red.jpg`
  - `DPL-S14_T2_from_diplomacy_send_envoy.jpg`
  - `DPL-S24_T2_peace_refused.jpg`
  - `DPL-S24_T2_treaty_signed.jpg`
  - `NFR-S21_T2_rank_change_box.jpg`
  - `T2_NFR-G14_rank_change_box_after_defeat.jpg`
  - `X_T1_gift_notice_lines_on_parchment.jpg`
  - `X_T2_founding_notice_faint.jpg`
  - `X_T2_peace_terms_title_particle.jpg`
  - `X_T2_treaty_notice_particles.jpg`
- 확인 방식: 직접 관찰
- 위치: 화면 제목, 확인 창 본문, 왼쪽 아래 알림
- 관찰 예:
  - `바쿠스 제국와(과)의 강화 조건`
  - `왕국이(가)`, `조약을(를)`
  - `동지(으)로`
  - `디나르을(를)`
- 어긋난 기준: 조사 병기 및 문자열 완성도
- 고치는 방향: 명칭의 마지막 음절에 따라 조사 하나만 출력하는 공통 조사 처리기를 적용한다.

### 6. [중] 선택 행의 빨간색이 전쟁·위험 상태 색과 충돌함

- 화면/파일:
  - DPL-S02~S06 및 DPL-S09 계열
  - X — `X_T2_selected_row_red.jpg`
- 확인 방식: 직접 관찰
- 위치: 왼쪽 국가 목록
- 관찰: 선택된 평화 국가 `살레온 왕국`의 이름이 빨간색이다. 같은 목록에서 `전쟁` 상태도 빨간색이므로 선택과 적대 상태를 색만으로 구별하기 어렵다.
- 어긋난 기준: 선택 상태와 위험 상태 구분
- 고치는 방향: 선택은 행 배경·테두리·녹색 등 별도 표현을 사용하고 빨간색은 전쟁·오류에만 사용한다.

### 7. [중] 병영 병종 표에 열 제목이 없음

- 화면/파일:
  - NFR-S06 — `NFR-S06_T2_recruit_open_tab.jpg`
  - NFR-S07 — `NFR-S07_T2_upper_tab_13_rows.jpg`
  - NFR-S08 — `NFR-S08_T2_locked_tier.jpg`
  - NFR-S11 — `NFR-S11_T2_free_recruit.jpg`
  - X — `X_T2_recruit_no_column_headers.jpg`
- 확인 방식: 직접 관찰
- 위치: 병종 목록 위, 약 x130~1760, y300~620
- 관찰: `Lv 15`, `보병`, `88`, 수량 입력칸이 나오지만 각각 무엇을 뜻하는지 설명하는 열 제목이 없다. 13행 화면에서는 대응 관계를 추적하기 더 어렵다.
- 어긋난 기준: 표 구조·값 의미의 가독성
- 고치는 방향: `병종 / 레벨 / 분류 / 보유·남은 수 / 모집 수` 등의 고정 열 제목을 추가한다.

### 8. [중] 국가 창설 성공 알림이 양피지 위에서 지나치게 옅음

- 화면/파일: X — `X_T2_founding_notice_faint.jpg`
- 확인 방식: 직접 관찰
- 위치: 왼쪽 아래 약 x38~700, y800~890
- 관찰: 밝은 하늘색 알림 네 줄이 밝은 양피지 배경과 거의 합쳐진다. 조사 병기까지 포함되어 문장을 빠르게 읽기 어렵다.
- 어긋난 기준: 배경 대비·중요 결과 알림 가독성
- 고치는 방향: 어두운 글자나 반투명 어두운 배경판을 사용하고 성공 결과를 한 묶음으로 표시한다.

### 9. [중] 외교·선물 결과 알림이 밝은 양피지 위에 누적됨

- 화면/파일:
  - DPL-S09 — `DPL-S09_T2_four_treaties.jpg`
  - X — `X_T1_gift_notice_lines_on_parchment.jpg`
  - X — `X_T2_founded_nation_trade_treaties.jpg`
- 확인 방식: 직접 관찰
- 위치: 왼쪽 아래 약 x38~720, y800~895
- 관찰: 흰색·하늘색·빨간색 알림이 여러 줄 쌓인다. 특히 흰색과 하늘색은 배경 대비가 낮고 하단 버튼 줄과도 가깝다.
- 어긋난 기준: 알림 가독성, 정보 레이어 분리
- 고치는 방향: 알림 전용 배경판을 두거나 결과를 중앙 요약 창으로 묶는다.

### 10. [중] 국가 창설 실패 이유가 실행 버튼에서 너무 멀리 표시됨

- 화면/파일: X — `X_T2_found_nation_fail_message.jpg`
- 확인 방식: 직접 관찰
- 위치: 실행 버튼은 오른쪽 상단, 실패 문구는 왼쪽 아래 x38~590, y850~895
- 관찰: 실패 이유 자체는 적혀 있지만 `영웅 부대 부르기` 버튼과 화면 대각선 반대쪽에 있어 사용자가 놓치기 쉽다.
- 어긋난 기준: 실패 원인 표시와 원인 동작의 공간적 연결
- 고치는 방향: 눌렀던 버튼 바로 아래 또는 중앙 확인 창에 실패 이유를 표시한다.

### 11. [중] 마을 기부의 한도·재사용 상태를 화면에서 알 수 없음

- 화면/파일:
  - DPL-S21 — `DPL-S21_T2_village_donate_option.jpg`
  - T2_DPL-G10 — `T2_DPL-G10_village_donate_limit_overlap.jpg`
- 확인 방식: 직접 관찰
- 위치: 화면 아래 선택지, 약 y830~950
- 관찰: `주민에게 기부한다 (2천 디나르, 번영)`만 있고 현재 사용 가능 여부, 재사용 대기, 남은 횟수는 표시되지 않는다.
- 어긋난 기준: 한도·남은 횟수·잠김 사유의 사전 표시
- 고치는 방향: 선택지 옆에 사용 가능 여부와 남은 기간을 표시하고, 제한 중에는 비활성 색과 이유를 함께 보여준다.

### 12. [중] 외교 규칙 설정에는 `기본값` 복구 버튼이 없음

- 화면/파일:
  - 결함 화면: DPL-S18 — `DPL-S18_T1_rules.jpg`
  - 비교 화면: NFR-S13 — `NFR-S13_T1_settings.jpg`
- 확인 방식: 직접 비교
- 위치: 하단 버튼 줄
- 관찰: 두 화면 모두 다수의 체크박스·숫자 설정을 제공하지만 NFR에는 `기본값`이 있고 DPL에는 `외교로/닫기`만 있다.
- 어긋난 기준: 모드 설정 화면의 구조·용어·복구 기능 일관성
- 고치는 방향: 외교 규칙에도 동일한 위치와 모양의 `기본값` 버튼을 제공한다.

### 13. [중] 잠긴 병종 탭에서도 모집 버튼이 활성 상태처럼 보임

- 화면/파일: NFR-S08 — `NFR-S08_T2_locked_tier.jpg`
- 확인 방식: 직접 관찰
- 위치: 중앙 잠금 문구와 하단 `모집 (5016 디나르)` 버튼
- 관찰: `지위 5 이상에서 열립니다`라고 표시되지만 하단 모집 버튼은 보통 버튼과 같은 모양이다. 비용도 표시되어 잠긴 병종을 살 수 있는지, 다른 탭 선택분을 사는 것인지 불분명하다.
- 어긋난 기준: 잠금 범위와 실행 가능 상태 구분
- 고치는 방향: 잠긴 탭에서는 버튼을 흐리게 하거나 `다른 탭 선택분 모집`처럼 적용 범위를 명시한다.

### 14. [하] 한국어 안내문에 내부 영문 속성명 `civilian`이 노출됨

- 화면/파일: X — `X_T1_civilian_outfit_notice_menu.jpg`
- 확인 방식: 직접 관찰
- 위치: 상단 설명 두 번째 문단
- 관찰: 나머지는 한국어인데 아이템 속성만 `'civilian'`으로 표시된다.
- 어긋난 기준: 미번역 영문 노출
- 고치는 방향: `민간인 속성`으로 번역하고 필요하면 내부 태그를 괄호에 병기한다.

### 15. [하] 깃발 선택 화면에 나가는 방법이 표시되지 않음

- 화면/파일: DPL-S27 — `DPL-S27_T1_banner_selection.jpg`
- 확인 방식: 직접 관찰, 흐름 의도는 확인 불가
- 위치: 화면 전체, 특히 하단
- 관찰: 깃발 격자와 스크롤바만 있고 `취소`, `뒤로`, `닫기`, Esc 안내가 없다. 상단 안내도 문장 중간에서 두 줄로 갈라져 있다.
- 어긋난 기준: 나오는 길의 발견성, 안내문 정렬
- 고치는 방향: 하단에 `취소/뒤로`를 추가하고 안내문을 의도된 폭으로 중앙 정렬한다.

## 판정에서 제외한 흐름 항목

다음은 정지 캡처만으로 확정할 수 없어 결함 수에 넣지 않았다.

- `1천/5천 디나르 선물`, `2천 디나르 기부`, 병영 모집에 실제 확인 단계가 없는지 여부
- Esc·닫기·뒤로가 정확히 어느 화면으로 복귀하는지
- 전투 키 충돌 및 힌트 키 이름
- 깃발 선택이 실제로 즉시 확정되는지 여부
- `CAPTURE_MAP.md`에만 기록된 추가 미촬영 화면

## 55장 검토 대조표

| 묶음 | 파일별 결과 |
|---|---|
| CMP 3장 | `CMP-S01_T1_action_menu.jpg` — 별도 지적 없음<br>`CMP-S02_T1_names_menu.jpg` — 별도 지적 없음<br>`CMP-S03_T1_mod_functions.jpg` — 별도 지적 없음 |
| DPL 21장 | `DPL-S01_T1_no_selection.jpg` — 별도 지적 없음<br>`DPL-S02_T1_king_peace_buttons.jpg` — #6<br>`DPL-S03_T2_nonaggression_20days.jpg` — #6<br>`DPL-S04_T1_war_peace_terms_button.jpg` — #6<br>`DPL-S05_T2_envoy_away.jpg` — #6<br>`DPL-S06_T1_own_nation.jpg` — #6<br>`DPL-S09_T1_no_treaties.jpg` — #6<br>`DPL-S09_T2_four_treaties.jpg` — #6, #9<br>`DPL-S10_T2_war_confirm.jpg` — #1<br>`DPL-S12_T2_no_tribute.jpg` — #5<br>`DPL-S12_T2_tribute_we_pay.jpg` — #5<br>`DPL-S13_T2_demand_fief_red.jpg` — #5<br>`DPL-S14_T2_from_diplomacy_send_envoy.jpg` — #5<br>`DPL-S15_T1_no_lords.jpg` — 별도 지적 없음<br>`DPL-S18_T1_rules.jpg` — #12<br>`DPL-S21_T2_village_donate_option.jpg` — #11<br>`DPL-S23_T1_dfes_rules_button.jpg` — 별도 지적 없음<br>`DPL-S24_T2_peace_refused.jpg` — #5<br>`DPL-S24_T2_treaty_signed.jpg` — #5<br>`DPL-S26_T1_vassal_title.jpg` — 별도 지적 없음<br>`DPL-S27_T1_banner_selection.jpg` — #15 |
| NFR 14장 | `NFR-S01_T1_status_default.jpg` — 별도 지적 없음<br>`NFR-S02_T1_cheat_button.jpg` — 별도 지적 없음<br>`NFR-S03_T2_free_mode_status.jpg` — 별도 지적 없음<br>`NFR-S04_T2_nation_row.jpg` — 별도 지적 없음<br>`NFR-S05_T2_neutral_rows.jpg` — 별도 지적 없음<br>`NFR-S06_T2_recruit_open_tab.jpg` — #7<br>`NFR-S07_T2_upper_tab_13_rows.jpg` — #7<br>`NFR-S08_T2_locked_tier.jpg` — #7, #13<br>`NFR-S11_T2_free_recruit.jpg` — #7<br>`NFR-S13_T1_settings.jpg` — #12의 정상 비교 화면<br>`NFR-S14_T1_cheat.jpg` — 별도 지적 없음<br>`NFR-S18_T1_mod_functions_option.jpg` — 별도 지적 없음<br>`NFR-S20_T2_castle_outside_option.jpg` — 별도 지적 없음<br>`NFR-S21_T2_rank_change_box.jpg` — #5 |
| T2 시나리오 5장 | `T2_DPL-G07_war_confirm_overlap_2.jpg` — #1<br>`T2_DPL-G10_village_donate_limit_overlap.jpg` — #11<br>`T2_DPL-G25_confirm_target_changed_to_war_nation.jpg` — #1, #2<br>`T2_DPL-G25_declare_confirm_overlap.jpg` — #1<br>`T2_NFR-G14_rank_change_box_after_defeat.jpg` — #5 |
| X 장면 12장 | `X_T1_civilian_outfit_lands_action_menu.jpg` — 별도 지적 없음<br>`X_T1_civilian_outfit_notice_menu.jpg` — #14<br>`X_T1_gift_notice_lines_on_parchment.jpg` — #5, #9<br>`X_T1_relation_notice_minus120.jpg` — #4<br>`X_T2_budget_menu_notice_overlap.jpg` — #3<br>`X_T2_found_nation_fail_message.jpg` — #10<br>`X_T2_founded_nation_trade_treaties.jpg` — #9<br>`X_T2_founding_notice_faint.jpg` — #5, #8<br>`X_T2_peace_terms_title_particle.jpg` — #5<br>`X_T2_recruit_no_column_headers.jpg` — #7<br>`X_T2_selected_row_red.jpg` — #6<br>`X_T2_treaty_notice_particles.jpg` — #5 |

요청 목록 기준 누락되거나 열리지 않은 캡처는 없다.

## 참고

- CMP·DPL·NFR의 양피지·목재 버튼 틀은 전반적으로 Warband/PoP 원본 계열과 일관되어 별도 결함으로 보지 않았다.
- `PCTF`, `AI`, 고유 병종명과 플레이어 이름처럼 보이는 영문은 번역 누락으로 단정하지 않았다.
- NFR 지위 변경 모달은 전투 패배 화면을 덮지만, 모달 본문 자체는 읽을 수 있어 조사 문제 외에는 지적하지 않았다.
- 녹색 글자는 대부분 현재 선택·활성 상태로 일관되게 사용되고 있었다.

## 최종 집계

| 항목 | 결과 |
|---|---:|
| 본 캡처 | 55/55 |
| 캡처 없음 | 요청 목록 기준 0 |
| 전체 지적 | 15 |
| 상 | 3 |
| 중 | 10 |
| 하 | 2 |
| RULES2 R1~R23별 집계 | 원문을 열 수 없어 미산정 |

### 규칙군별 지적 수

| 검수 규칙군 | 지적 수 | 번호 |
|---|---:|---|
| 겹침·배경 대비·가독성 | 4 | #1, #3, #8, #9 |
| 모달 입력 차단·대상 고정 | 1 | #2 |
| 값 범위 일관성 | 1 | #4 |
| 조사·문자열·번역 | 2 | #5, #14 |
| 선택·잠금 상태 구분 | 2 | #6, #13 |
| 표의 열 의미 표시 | 1 | #7 |
| 실패·한도 피드백 | 2 | #10, #11 |
| 설정 화면 일관성 | 1 | #12 |
| 나오는 길의 발견성 | 1 | #15 |

### 가장 중요한 지적 5건

| 우선순위 | 결함 | 등급 |
|---:|---|---|
| 1 | 선전포고 확인 창과 배경 UI의 대규모 겹침 | 상 |
| 2 | 확인 중 대상이 이미 전쟁 중인 국가로 바뀌는 모달 입력 누출 | 상 |
| 3 | 주간 예산 수치를 월드 알림이 가리는 문제 | 상 |
| 4 | 관계 값이 `-120`까지 내려가는 범위 불일치 | 중 |
| 5 | 여러 핵심 화면에 `와(과)·이(가)·을(를)·(으)로`가 그대로 노출되는 문제 | 중 |