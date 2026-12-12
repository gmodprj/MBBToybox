# G2 2차 최종 검수 보고서 — 묶음 B

검수 범위는 지정된 55장 전부이며, `SCREENS.md`, `RULES2.md`, `UX_FLOWS.md`, `G2_FLOW_OBS.md`, `CAPTURE_MAP.md`, `FEATURES.md`와 대조했다.

표기:

- `[캡처]`: 화면에서 직접 확인
- `[동작]`: `G2_FLOW_OBS.md`의 실제 조작 기록
- `[대조]`: 규칙·화면 정의와 비교한 결과
- 별도 표시가 없는 추정 지적은 없다.

## 결함

### G2-B01 — 상 — 야영 하위 메뉴의 복귀 항목이 화면 밖으로 잘림

- 화면/파일: CMP-S02 — `CMP-S02_T1_names_menu.jpg`
- 위치: 화면 맨 아래, 약 x440~700 / y985~1009
- `[캡처]` 마지막 복귀 항목이 `행동 메...` 정도만 보이고 나머지 글자와 항목 하단이 화면 밖으로 잘렸다. 복귀 목적지를 읽을 수 없다.
- 기준: R4
- 방향: 항목 전체를 위로 올리거나 줄 간격을 줄여 마지막 복귀 항목을 완전히 표시한다.

### G2-B02 — 상 — 선전포고 확인창이 모달로 동작하지 않아 대상 국가가 바뀜

- 화면/파일:
  - DPL-S10 — `DPL-S10_T2_war_confirm.jpg`
  - `T2_DPL-G07_war_confirm_overlap_2.jpg`
  - `T2_DPL-G25_confirm_target_changed_to_war_nation.jpg`
  - `T2_DPL-G25_declare_confirm_overlap.jpg`
- 위치: 중앙 확인창 전체, 약 x270~1650 / y250~790
- `[캡처]` 국가 목록, 조약 문구, 사절 버튼, 선물 버튼이 확인창 위로 비치거나 확인 문구와 겹친다. 바닥 화면의 하단 바도 그대로 남는다.
- `[동작]` 확인창이 열린 상태에서 뒤의 국가 줄을 누르면 선택 국가와 확인 대상이 함께 바뀌었다. 이미 전쟁 중인 바쿠스 제국으로도 대상을 바꿀 수 있었다.
- 기준: R4, R20, R21, UX U2·U3
- 방향: 확인창 아래 UI를 완전히 가리고 입력을 차단하며, 확인 대상을 창을 열던 시점의 국가로 고정한다.

### G2-B03 — 상 — 주간 예산 내용이 누적 알림에 가려져 읽을 수 없음

- 화면/파일: 화면 ID 없음 — `X_T2_budget_menu_notice_overlap.jpg`
- 위치: 왼쪽 예산 목록, 약 x40~970 / y370~860
- `[캡처]` 여러 색의 전투·정산 알림이 예산 항목명, 합계선, 기존/새로운 재산 영역을 덮는다. 일부 값과 항목은 사실상 판독할 수 없다.
- 원본/엔진 표시: 주간 예산 화면과 기록 표시 자체는 게임 본체/원본 모듈 형식이나, 자체 모드 알림도 함께 누적되어 충돌한다.
- 기준: R4, R5, UX U3
- 방향: 기록을 예산 화면 진입 전에 정리하거나 예산 본문과 겹치지 않는 전용 영역에 표시한다.

### G2-B04 — 상 — `즉시 건국`이 확인 없이 되돌리기 어려운 상태 변경을 실행함

- 화면/파일:
  - NFR-S14 — `NFR-S14_T1_cheat.jpg`
  - `X_T2_found_nation_fail_message.jpg`
  - `X_T2_founding_notice_faint.jpg`
- 위치: 오른쪽 둘째 버튼 `즉시 건국 (가까운 거점)`, 약 x1100~1640 / y225~275
- `[캡처]` 다른 일반 치트 버튼과 같은 검은 글자 버튼이다.
- `[동작]` 버튼을 누르면 별도 확인 없이 가까운 거점을 넘겨 국가를 세운다. 대상 거점과 이전될 소유권을 누르기 전에 알 수 없다.
- 기준: R10, UX U2
- 방향: 위험 동작으로 표시하고, 대상 거점·소유권 변경 결과를 명시한 확인창을 거친다.

### G2-B05 — 상 — 건국 직후 휴전 상태가 무역 조약으로 잘못 표시됨

- 화면/파일:
  - DPL-S09 — `DPL-S09_T2_four_treaties.jpg`
  - 화면 ID 없음 — `X_T2_founded_nation_trade_treaties.jpg`
- 위치: 외교 화면 오른쪽 `맺은 조약`, 약 x1040~1500 / y375~480
- `[캡처]` 새 바클레이 제국에 살레온·레이븐스턴·드샤르·파이어즈베인과 각각 `무역 (10일)`이 표시된다.
- `[동작/대조]` 해당 국가들과 무역 조약을 맺지 않았고, 건국 시 생긴 것은 30일 휴전이었다.
- 기준: R11, UX U3
- 방향: 건국 휴전 슬롯과 무역 조약 슬롯을 분리하여 실제 조약 종류와 남은 기간을 표시한다.

### G2-B06 — 중 — 민간 복장 설정을 마치면 호출한 하위 메뉴가 아닌 상위 메뉴로 이동함

- 화면/파일:
  - CMP-S02 — `CMP-S02_T1_names_menu.jpg`
  - `X_T1_civilian_outfit_notice_menu.jpg`
  - `X_T1_civilian_outfit_lands_action_menu.jpg`
- 위치: `계속...` 이후 복귀 화면 전체
- `[동작]` `이름, 깃발, 복장` 메뉴에서 민간 복장을 설정했지만, 안내를 닫으면 해당 메뉴가 아니라 `어떤 행동을 하시겠습니까?` 상위 메뉴로 이동했다.
- 기준: UX U1
- 방향: 안내 종료 후 민간 복장을 호출한 이름·깃발·복장 메뉴로 복귀한다.

### G2-B07 — 중 — 강화 조건의 `이전` 버튼이 다음 영지로 이동함

- 화면/파일:
  - DPL-S12 — `DPL-S12_T2_no_tribute.jpg`, `DPL-S12_T2_tribute_we_pay.jpg`
  - DPL-S13 — `DPL-S13_T2_demand_fief_red.jpg`
  - DPL-S14 — `DPL-S14_T2_from_diplomacy_send_envoy.jpg`
  - `X_T2_peace_terms_title_particle.jpg`
- 위치: 요구할/넘겨줄 영지 카드의 `이전` 버튼
- `[동작]` `다음 → 다음 → 이전` 조작 결과가 에토스 → 야노스 → 세즈 순서였다. `이전`도 앞으로 진행했다.
- 기준: UX U1
- 방향: `이전`은 반대 방향으로 순환하도록 이동 계산을 고친다.

### G2-B08 — 중 — 패전 화면 위 지위 알림의 마우스 확인 버튼이 작동하지 않음

- 화면/파일:
  - NFR-S21 — `NFR-S21_T2_rank_change_box.jpg`
  - `T2_NFR-G14_rank_change_box_after_defeat.jpg`
- 위치: 중앙 팝업의 `확인` 버튼
- `[동작]` 패전 화면에서는 `확인`을 클릭하거나 두 번 클릭해도 닫히지 않았고 Enter로만 닫혔다. 지도 위에 뜬 같은 팝업은 마우스로 닫혔다.
- 기준: UX U1
- 방향: 배경 화면과 관계없이 확인 버튼이 입력을 받아 동일하게 닫히도록 한다.

### G2-B09 — 중 — 선물·마을 기부가 금액 변경 확인 없이 즉시 실행됨

- 화면/파일:
  - DPL-S02 — `DPL-S02_T1_king_peace_buttons.jpg`
  - DPL-S21 — `DPL-S21_T2_village_donate_option.jpg`
  - `X_T1_gift_notice_lines_on_parchment.jpg`
- 위치: `1천 디나르`, `5천 디나르`, `주민에게 기부한다 (2천 디나르, 번영)`
- `[동작]` 누르는 즉시 돈과 관계 또는 번영이 바뀌며 중간 확인이 없다.
- 기준: UX U2
- 방향: 금액·대상·변경 효과를 보여 주는 확인 단계나 명시적인 2단계 실행을 둔다.

### G2-B10 — 중 — 설정 초기화가 위험 동작처럼 보이지 않고 확인도 없음

- 화면/파일:
  - DPL-S18 — `DPL-S18_T1_rules.jpg`
  - NFR-S13 — `NFR-S13_T1_settings.jpg`
- 위치: 왼쪽 아래 `기본값`
- `[캡처]` 외교 설정은 일반 검은 글자, NFR 설정은 초록 호버 상태이며 위험 동작의 빨간 글자가 아니다.
- `[동작/대조]` 여러 설정을 한 번에 초기화하지만 확인창이 없다.
- 기준: R10, UX U2·U5
- 방향: `기본값으로 초기화`를 위험 색으로 표시하고 적용 전 확인한다.

### G2-B11 — 중 — 강화 조건 화면 제목에 조사 선택지가 그대로 노출됨

- 화면/파일:
  - DPL-S12 — `DPL-S12_T2_no_tribute.jpg`, `DPL-S12_T2_tribute_we_pay.jpg`
  - DPL-S13 — `DPL-S13_T2_demand_fief_red.jpg`
  - DPL-S14 — `DPL-S14_T2_from_diplomacy_send_envoy.jpg`
  - `X_T2_peace_terms_title_particle.jpg`
- 위치: 상단 중앙 제목
- `[캡처]` `바쿠스 제국와(과)의 강화 조건`으로 표시된다.
- 기준: R11
- 방향: 국가명 뒤 조사를 확정하여 `바쿠스 제국과의 강화 조건`처럼 표시한다.

### G2-B12 — 중 — 외교 결과 알림에 조사 병기가 그대로 표시됨

- 화면/파일:
  - DPL-S24 — `DPL-S24_T2_peace_refused.jpg`
  - DPL-S24 — `DPL-S24_T2_treaty_signed.jpg`
  - `X_T2_treaty_notice_particles.jpg`
- 위치: 중앙 알림 본문
- `[캡처]` `바쿠스 제국이(가)`, `펜도르 왕국와(과)`, `살레온 왕국이(가)`, `조약을(를)`이 그대로 보인다.
- 기준: R11, R17
- 방향: 팝업 생성 전에 고유명사별 조사를 확정한 완성 문장을 사용한다.

### G2-B13 — 중 — 지위 변경 알림에 `동지(으)로`가 그대로 표시됨

- 화면/파일:
  - NFR-S21 — `NFR-S21_T2_rank_change_box.jpg`
  - `T2_NFR-G14_rank_change_box_after_defeat.jpg`
- 위치: 중앙 알림 본문
- `[캡처]` `당신의 지위가 동지(으)로 바뀌었습니다.`라고 표시된다.
- 기준: R11, R17
- 방향: 최종 지위명에 맞는 조사로 확정한다.

### G2-B14 — 중 — 화면 기록 문구에 조사 병기와 금액 띄어쓰기 오류가 반복됨

- 화면/파일:
  - `X_T1_gift_notice_lines_on_parchment.jpg`
  - `X_T1_relation_notice_minus120.jpg`
  - `X_T2_founded_nation_trade_treaties.jpg`
  - `X_T2_founding_notice_faint.jpg`
- 위치: 왼쪽 아래 엔진 기록 영역
- `[캡처]` `1000디나르을(를)`, `4440디나르을(를)`, `왕 울릭이(가)`, `농민 반란군이(가)`, `7(으)로` 등이 보인다. 숫자와 `디나르` 사이 공백도 빠져 있다.
- 원본/엔진 표시: 기록을 그리는 방식은 엔진 것이지만 문장 내용은 자체 모드 동작에서 생성된 부분이 포함된다.
- 기준: R11
- 방향: 조사 치환과 `n 디나르` 표기를 공통 문구 함수에서 처리한다.

### G2-B15 — 중 — 양피지 위 연한 알림색의 대비가 부족함

- 화면/파일:
  - DPL-S09 — `DPL-S09_T2_four_treaties.jpg`
  - `X_T1_gift_notice_lines_on_parchment.jpg`
  - `X_T2_founded_nation_trade_treaties.jpg`
  - `X_T2_founding_notice_faint.jpg`
- 위치: 왼쪽 아래 알림 영역
- `[캡처]` 흰색과 옅은 하늘색 문구가 밝은 양피지 위에서 배경과 섞인다. 특히 건국 알림은 여러 줄이 매우 흐리다.
- 기준: UX U3, 배경 위 글자 가독성
- 방향: 양피지 화면에서는 어두운 색이나 외곽선·반투명 바탕을 사용한다.

### G2-B16 — 중 — 마을 기부 선택지가 엔진 알림 예약 영역에 들어감

- 화면/파일:
  - DPL-S21 — `DPL-S21_T2_village_donate_option.jpg`
  - `T2_DPL-G10_village_donate_limit_overlap.jpg`
- 위치: `주민에게 기부한다...`, 약 x350~1050 / y875~905
- `[캡처]` 추가 선택지의 시작 부분이 R5의 엔진 알림 영역인 화면 y750~900과 겹친다.
- 직접 겹친 알림 자체는 이 두 캡처에 없으며, 겹침 위험은 좌표와 R5 대조 결과다.
- 기준: R5
- 방향: 기부 항목과 `떠난다`를 위로 올려 알림 영역을 비운다.

### G2-B17 — 중 — 마을 기부 한도 실패 문구가 기부를 `선물`이라고 부름

- 화면/파일: DPL-S21 맥락 — `T2_DPL-G10_village_donate_limit_overlap.jpg`
- 위치: 기부 재시도 뒤 실패 알림
- `[동작]` 마을 기부를 다시 시도했을 때 `선물은 7일에 한 번만 보낼 수 있습니다.`가 표시됐다.
- 정확한 실패 문구가 뜬 순간의 캡처는 없음. 동작 관찰에만 근거한다.
- 기준: R11, UX U2
- 방향: `마을 기부는 7일에 한 번만 할 수 있습니다.`처럼 행동명과 실패 원인을 일치시킨다.

### G2-B18 — 중 — 병영 병종 줄에 열 제목이 없어 숫자 의미를 알기 어려움

- 화면/파일:
  - NFR-S06 — `NFR-S06_T2_recruit_open_tab.jpg`
  - NFR-S07 — `NFR-S07_T2_upper_tab_13_rows.jpg`
  - NFR-S11 — `NFR-S11_T2_free_recruit.jpg`
  - `X_T2_recruit_no_column_headers.jpg`
- 위치: 탭 아래 병종 목록
- `[캡처]` `바클레이 모험가  Lv 15  보병  88  [수량]`만 있고 `레벨/병과/1명 값/수량` 제목이 없다. 특히 `88`의 의미를 화면만 보고 확정하기 어렵다.
- 기준: UX U3·U6
- 방향: 첫 줄 위에 병종·레벨·병과·단가·수량 열 제목을 표시한다.

### G2-B19 — 중 — 실제 관계 -120과 지위 화면의 -100 표시가 일치하지 않음

- 화면/파일:
  - NFR-S01 — `NFR-S01_T1_status_default.jpg`
  - NFR-S05 — `NFR-S05_T2_neutral_rows.jpg`
  - `X_T1_relation_notice_minus120.jpg`
- 위치: NFR `관계` 열과 지도 왼쪽 아래 기록
- `[캡처]` 지도 기록은 농민 반란군과의 현재 관계를 `-120`으로 표시하지만 NFR 현황은 `-100`으로 표시한다.
- 기준: R11, UX U3
- 방향: 실제 저장값을 표시하거나, 화면에서 제한값으로 잘라 보여 준다는 사실을 명시한다.

### G2-B20 — 중 — 일부 즉시 건국 실패에서 실제 실패 원인과 다른 안내가 나옴

- 화면/파일: NFR-S14 — `NFR-S14_T1_cheat.jpg`
- 정확한 잘못된 실패 문구 캡처: 없음
- `[동작]` DFES가 켜져 있고 영웅 부대가 없는 경우에도 `DFES가 꺼져 있거나 세력이 남아 있지 않음`이라는 일반 실패 문구가 나온 경로가 있었다. 다른 경로의 `X_T2_found_nation_fail_message.jpg`는 영웅 부대 문제를 구체적으로 표시해 서로 일관되지 않는다.
- 기준: R11, UX U2
- 방향: 조건별 실패 분기를 나눠 최초로 실패한 실제 조건을 표시한다.

### G2-B21 — 중 — 외교·NFR 화면의 진입 및 갱신이 길지만 진행 상태가 없음

- 화면/파일: DPL-S01~S10 계열, NFR-S01~S14 계열의 대표 캡처 전반
- `[동작]` 화면을 여는 데 약 4~9초, 일부 목록 재그리기에 약 3초가 걸렸다. 그동안 별도 대기 표시가 없어 입력 누락이나 멈춤으로 오인할 수 있다.
- 기준: UX U3
- 방향: 계산·목록 구성을 줄이고, 지연 중에는 최소한 입력 잠금과 대기 표시를 제공한다.

### G2-B22 — 하 — 병영의 선택 탭이 규정된 선택 표시를 사용하지 않음

- 화면/파일:
  - NFR-S06 — `NFR-S06_T2_recruit_open_tab.jpg`
  - NFR-S07 — `NFR-S07_T2_upper_tab_13_rows.jpg`
  - NFR-S08 — `NFR-S08_T2_locked_tier.jpg`
  - NFR-S11 — `NFR-S11_T2_free_recruit.jpg`
  - `X_T2_recruit_no_column_headers.jpg`
- 위치: `일반/상위/최상위/특수` 탭 줄
- `[캡처]` 선택된 탭은 버튼 테두리가 사라진 검은 평문이고, 빨간 글자나 눌린 버튼 모양이 아니다.
- 기준: R7, R21
- 방향: 선택 탭을 빨간 글자 또는 명확한 눌림 상태로 통일한다.

### G2-B23 — 하 — 설정 화면의 종료 용어가 `완료`가 아닌 `닫기`

- 화면/파일:
  - DPL-S18 — `DPL-S18_T1_rules.jpg`
  - NFR-S13 — `NFR-S13_T1_settings.jpg`
- 위치: 오른쪽 아래 버튼
- `[캡처]` 두 설정 화면 모두 `닫기`를 사용한다.
- 기준: R21, UX U5
- 방향: 값 적용을 끝내는 설정 화면은 공통 용어 `완료`로 통일한다.

### G2-B24 — 하 — 치트 화면의 현재 세력 선택색이 외교 화면과 다름

- 화면/파일:
  - NFR-S14 — `NFR-S14_T1_cheat.jpg`
  - `X_T2_founding_notice_faint.jpg`
- 위치: 왼쪽 세력 버튼
- `[캡처]` 우측 요약에 표시된 현재 세력 `싱갈 부족` 또는 `바클레이 제국`의 버튼 글자가 초록색이다. 외교 화면의 선택 행은 빨간색을 사용한다.
- 정지 화면만으로 호버색과 지속 선택색을 분리할 수는 없지만, 캡처 시점의 현재 대상 표시가 초록색이라는 사실은 확인된다.
- 기준: R7, R21
- 방향: 호버와 선택을 분리하고 현재 선택은 공통 빨간색/눌림 상태로 표시한다.

### G2-B25 — 하 — 허용 문자 밖의 기호가 사용자 문구에 포함됨

- 화면/파일:
  - DPL-S18 — `DPL-S18_T1_rules.jpg`
  - `X_T1_civilian_outfit_notice_menu.jpg`
- 위치:
  - 외교 규칙 하단 설명의 `영지 수 × 3명`
  - 민간 복장 안내의 곡선 따옴표 `’civilian’`
- `[캡처]` ASCII가 아닌 곱하기 기호와 곡선 따옴표가 사용됐다.
- 기준: R2
- 방향: `x` 또는 풀어쓴 한국어와 ASCII 작은따옴표를 사용한다.

### G2-B26 — 하 — 선전포고 확인 뒤 원본 알림이 다시 떠 피드백이 중복됨

- 화면/파일: 출발 화면 DPL-S10 — `DPL-S10_T2_war_confirm.jpg`
- 후속 원본 알림 캡처: 없음
- `[동작]` 자체 확인창에서 선전포고를 확정한 뒤 외교 상태가 바뀌고, 지도에서 원본 선전포고 알림이 다시 나타났다.
- 원본/엔진 표시: 두 번째 알림은 원본 게임 알림이다.
- 기준: UX U3
- 방향: 자체 확인과 원본 알림의 역할을 정리하여 같은 결정에 대한 확인을 한 번만 요구한다.

## 파일별 검수 확인

`지적 없음`은 해당 정지 캡처 자체에서 별도 결함을 확정하지 못했다는 뜻이다.

### CMP·DPL

- `CMP-S01_T1_action_menu.jpg` — 지적 없음
- `CMP-S02_T1_names_menu.jpg` — B01, B06
- `CMP-S03_T1_mod_functions.jpg` — 지적 없음
- `DPL-S01_T1_no_selection.jpg` — 지적 없음
- `DPL-S02_T1_king_peace_buttons.jpg` — B09
- `DPL-S03_T2_nonaggression_20days.jpg` — 지적 없음
- `DPL-S04_T1_war_peace_terms_button.jpg` — 지적 없음
- `DPL-S05_T2_envoy_away.jpg` — 지적 없음
- `DPL-S06_T1_own_nation.jpg` — 지적 없음
- `DPL-S09_T1_no_treaties.jpg` — 지적 없음
- `DPL-S09_T2_four_treaties.jpg` — B05, B14, B15
- `DPL-S10_T2_war_confirm.jpg` — B02, B26
- `DPL-S12_T2_no_tribute.jpg` — B07, B11
- `DPL-S12_T2_tribute_we_pay.jpg` — B07, B11
- `DPL-S13_T2_demand_fief_red.jpg` — B07, B11
- `DPL-S14_T2_from_diplomacy_send_envoy.jpg` — B07, B11
- `DPL-S15_T1_no_lords.jpg` — 지적 없음
- `DPL-S18_T1_rules.jpg` — B10, B23, B25
- `DPL-S21_T2_village_donate_option.jpg` — B09, B16, B17
- `DPL-S23_T1_dfes_rules_button.jpg` — 지적 없음
- `DPL-S24_T2_peace_refused.jpg` — B12
- `DPL-S24_T2_treaty_signed.jpg` — B12
- `DPL-S26_T1_vassal_title.jpg` — 지적 없음
- `DPL-S27_T1_banner_selection.jpg` — 지적 없음

### NFR

- `NFR-S01_T1_status_default.jpg` — B19
- `NFR-S02_T1_cheat_button.jpg` — 지적 없음
- `NFR-S03_T2_free_mode_status.jpg` — 지적 없음
- `NFR-S04_T2_nation_row.jpg` — 지적 없음
- `NFR-S05_T2_neutral_rows.jpg` — B19
- `NFR-S06_T2_recruit_open_tab.jpg` — B18, B22
- `NFR-S07_T2_upper_tab_13_rows.jpg` — B18, B22
- `NFR-S08_T2_locked_tier.jpg` — B22
- `NFR-S11_T2_free_recruit.jpg` — B18, B22
- `NFR-S13_T1_settings.jpg` — B10, B23
- `NFR-S14_T1_cheat.jpg` — B04, B20, B24
- `NFR-S18_T1_mod_functions_option.jpg` — 지적 없음
- `NFR-S20_T2_castle_outside_option.jpg` — 지적 없음
- `NFR-S21_T2_rank_change_box.jpg` — B08, B13

### 재현·화면 ID 없음

- `T2_DPL-G07_war_confirm_overlap_2.jpg` — B02
- `T2_DPL-G10_village_donate_limit_overlap.jpg` — B16, B17
- `T2_DPL-G25_confirm_target_changed_to_war_nation.jpg` — B02
- `T2_DPL-G25_declare_confirm_overlap.jpg` — B02
- `T2_NFR-G14_rank_change_box_after_defeat.jpg` — B08, B13
- `X_T1_civilian_outfit_lands_action_menu.jpg` — B06
- `X_T1_civilian_outfit_notice_menu.jpg` — B06, B25
- `X_T1_gift_notice_lines_on_parchment.jpg` — B09, B14, B15
- `X_T1_relation_notice_minus120.jpg` — B14, B19
- `X_T2_budget_menu_notice_overlap.jpg` — B03
- `X_T2_found_nation_fail_message.jpg` — B04
- `X_T2_founded_nation_trade_treaties.jpg` — B05, B14, B15
- `X_T2_founding_notice_faint.jpg` — B04, B14, B15, B24
- `X_T2_peace_terms_title_particle.jpg` — B07, B11
- `X_T2_recruit_no_column_headers.jpg` — B18, B22
- `X_T2_selected_row_red.jpg` — 지적 없음
- `X_T2_treaty_notice_particles.jpg` — B12

## 캡처 없음·판정 제외

이번 묶음에서 캡처가 없어 화면 결함을 추측하지 않은 주요 상태:

- DPL-S07, S08, S11, S16, S17, S19, S20, S22, S28
- DPL-S25, S29, S30은 `CAPTURE_MAP`상 불확실
- DPL-S03 동맹 갈래, S09 조약 6개 이상, S12 상대 공물·최대값, S14 상대 제안, S24 강화 수락·공물 부족, S26·S27의 T2 상태
- NFR-S09, S10, S12, S15, S16, S17, S19

## 참고

- CMP의 평문 선택지와 DPL-S27 깃발 선택은 게임 본체/원본 모듈의 메뉴 형식으로 보아 R1 결함으로 세지 않았다.
- JPEG 변환에 따른 미세한 번짐은 결함으로 세지 않았다.
- 초록색 `닫기`, `5천 디나르` 등 명백한 마우스 호버 상태도 선택색 결함으로 세지 않았다. B24는 우측 현재 대상과 일치하는 세력 버튼에 한정했다.

## 최종 집계

규칙별 수는 하나의 결함이 여러 규칙에 해당하면 각각 한 번씩 센 값이므로 합계가 26과 일치하지 않을 수 있다.

| 항목 | 결과 |
|---|---|
| 본 캡처 수 | **55장** |
| 지적 수 | **26건 — 상 5 / 중 16 / 하 5** |
| 규칙별 지적 수 | R1 0, R2 1, R3 0, R4 3, R5 2, R6 0, R7 2, R8 0, R9 0, R10 2, R11 8, R12 0, R13 0, R14 0, R15 0, R16 0, R17 2, R18 0, R19 0, R20 1, R21 4, R22 0, R23 0 |
| UX 관점별 | U1 3, U2 6, U3 8, U4 0, U5 2, U6 1 |
| 가장 중요한 5건 | **B02** 확인창 뒤 국가 선택 가능·확인 대상 변경 / **B05** 휴전을 무역 조약으로 오표시 / **B04** 즉시 건국 무확인 / **B03** 예산 내용과 알림 중첩 / **B01** 야영 복귀 항목 절단 |