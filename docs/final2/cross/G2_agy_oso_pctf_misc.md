# G2 화면·UX 검수 보고서 — 묶음 C (OSO2·PCTF2·MISC)

- **검수 대상**: `shots/` 폴더 PNG 44장 전부(1920 × 1009) 및 대조 자료([SCREENS.md](work/SCREENS.md), [RULES2.md](work/RULES2.md), [UX_FLOWS.md](work/UX_FLOWS.md), [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md), [CAPTURE_MAP.md](work/CAPTURE_MAP.md), [FEATURES.md](context/FEATURES.md))
- **검수 기준**: 화면 규칙 R1~R23, UX 관점 U1~U6. 캡처에서 직접 확인한 사실과 추정을 구분했고, 캡처에 없는 화면 상태는 `캡처 없음`으로만 기재했다.

---

## 1. 결함 지적 목록

### 등급: 상 (4건)

#### C-01. [상] 병종 편집 `승급 경험치` 5자리 값 앞자리 잘림 (`15000` → `5000`)
- **화면 ID / 캡처**: `PCTF2-S13` / [shots/PCTF2-S13_T1_exp_cut_5000.png](shots/PCTF2-S13_T1_exp_cut_5000.png)
- **위치**: 화면 오른쪽 중간 `승급 경험치` 숫자 상자 (대략 x 1205~1300px, y 648~685px)
- **관찰 내용**: `화룡 신탄사수` 편집 화면에서 오른쪽 안내 문구는 `처음 값 15000 / 0 = 게임 기본`으로 온전히 보이나, 왼쪽 `승급 경험치` 숫자 상자에는 앞자리 `1`이 잘려 **`5000`**으로 표시된다. (직접 관찰)
- **규칙 / UX**: **R3** (4자리 숫자 상자에 5자리 이상 값 배치 금지)
- **고치는 방향**: `승급 경험치` 입력칸을 4자리 숫자 상자 대신 넓은 글자 상자로 바꾼다.

#### C-02. [상] 병종 편집 `승급 비용(1명)` 5자리 값 앞자리 잘림 (`10000` → `0000`) 및 `주급` 동일 위험
- **화면 ID / 캡처**: `PCTF2-S14`, `PCTF2-G08` / [shots/PCTF2-S14_T1_cost_cut_0000.png](shots/PCTF2-S14_T1_cost_cut_0000.png), [shots/PCTF2-G08_T1_level63_becomes_1979.png](shots/PCTF2-G08_T1_level63_becomes_1979.png)
- **위치**: 화면 오른쪽 중간 `승급 비용(1명)` 숫자 상자 (대략 x 1205~1300px, y 525~565px) 및 바로 아래 `주급` 숫자 상자 (y 585~625px)
- **관찰 내용**: `화룡 엽병대장` 편집 화면에서 오른쪽 안내는 `처음 값 10000 / 0 = 기본 200`이나, 왼쪽 `승급 비용(1명)` 숫자 상자에는 앞자리 `1`이 잘려 **`0000`**(사실상 0처럼 보임)으로 표시된다. (직접 관찰) 또한 바로 아래 `주급`도 같은 4자리 숫자 상자이며 [SCREENS.md](work/SCREENS.md#L215) 기준 상한이 10,000이므로 5자리 입력 시 동일하게 잘릴 수 있다. (캡처의 주급 값은 `450`이라 실제 잘림은 미관찰, 코드 기준 위험)
- **규칙 / UX**: **R3**
- **고치는 방향**: `승급 비용(1명)`과 `주급`(상한 10,000) 모두 숫자 상자 대신 넓은 글자 상자로 바꾼다.

#### C-03. [상] 병종 편집 목표 레벨 `63` 적용 시 현재 레벨이 `1979`로 비정상 표시
- **화면 ID / 캡처**: `PCTF2-G08`, `PCTF2-S14` / [shots/PCTF2-G08_T1_level63_becomes_1979.png](shots/PCTF2-G08_T1_level63_becomes_1979.png), [shots/PCTF2-S14_T1_cost_cut_0000.png](shots/PCTF2-S14_T1_cost_cut_0000.png)
- **위치**: 왼쪽 위(`화룡 엽병대장: 레벨 1979`, x 180~460px, y 40~65px), 중앙 요약 카드(`레벨 1979`, y 420~445px), 오른쪽 `레벨(지금 1979)`과 숫자 상자 `63` (x 940~1330px, y 710~750px), `PCTF2-S14` 왼쪽 아래 알림
- **관찰 내용**: `화룡 엽병대장`의 목표 레벨 칸이 `63`인데 현재 레벨이 `63`이 아닌 **`1979`**로 화면 네 곳에 표시된다. (직접 관찰. [UX_FLOWS.md](work/UX_FLOWS.md#L332)에 레벨 적용 시 별도 경고·확인 없음. Warband 엔진의 레벨 62 초과 경험치/레벨 처리 한계로 인한 오버플로로 추정)
- **규칙 / UX**: **U2, U3** (치명적 값 표시 오류 및 상한 미제어)
- **고치는 방향**: 레벨 입력 상한을 엔진 안전 범위(예: 62 이하)로 제한하고 한도를 안내한다.

#### C-04. [상] 양피지 배경 위 병종 편집 좌하단 알림이 흰색으로 출력되어 거의 판독 불가
- **화면 ID / 캡처**: `PCTF2-S14` / [shots/PCTF2-S14_T1_cost_cut_0000.png](shots/PCTF2-S14_T1_cost_cut_0000.png)
- **위치**: 왼쪽 아래 알림 구역 (대략 x 38~330px, y 862~888px)
- **관찰 내용**: `화룡 엽병대장: 레벨 1979` 알림이 밝은 베이지 양피지 위에 **순백색**으로 출력되어 한글 글자가 배경에 묻혀 거의 읽히지 않는다. 숫자 `1979`와 콜론 `:`에만 어두운 외곽이 보여(글꼴/엔진 렌더링 특성 추정) 글자 색 균형도 깨진다. (직접 관찰)
- **규칙 / UX**: **U3** (양피지 위 배경 대비·가독성)
- **고치는 방향**: 양피지 화면에서 띄우는 `display_message` 색을 어두운 갈색·검정 등 고대비 색으로 지정하거나 화면 내부 상단·중앙 안내 텍스트를 활용한다.

---

### 등급: 중 (9건)

#### C-05. [중] `기사단 요새 설정`에 `치트 사용` 체크박스 누락 및 `치트` 버튼 상시 노출
- **화면 ID / 캡처**: `OSO2-S08b` / [shots/OSO2-S08b_T1_ei_repeat_on.png](shots/OSO2-S08b_T1_ei_repeat_on.png)
- **위치**: 상단 체크박스 줄 (x 280~1480px, y 215~250px) 및 하단 `치트` 버튼 (x 760~1160px, y 670~725px)
- **관찰 내용**: 상단 체크박스는 `기사단 요새 기능 사용`과 `가져오기 횟수 제한 없음` 두 개뿐이며 **`치트 사용` 칸이 없다**. 그럼에도 아래 목록 맨 끝에 `치트` 버튼(`이 세이브 전용 치트와 퀘스트`)이 별도 활성화 스위치 없이 항상 보인다. (직접 관찰)
- **규칙 / UX**: **R22, U5** (OSO·OMCS·NFR 모두 설정 화면의 `치트 사용` 기본 끔 칸으로 치트 버튼·화면 노출 제어)
- **고치는 방향**: `기사단 요새 설정`에 기본 꺼짐 `치트 사용` 체크박스를 추가하고, 켰을 때만 `치트` 버튼과 치트 화면을 열리게 맞춘다.

#### C-06. [중] 병종 공방(PCTF) `야영 메뉴로` 버튼이 야영 메뉴도 진입 메뉴도 아닌 `행동` 메뉴로 이동
- **화면 ID / 캡처**: `X` / [shots/X_T1_pctf_exit_lands_action_menu.png](shots/X_T1_pctf_exit_lands_action_menu.png) (흐름 근거: [G2_FLOW_OBS.md](work/G2_FLOW_OBS.md#L9) F1, [UX_FLOWS.md](work/UX_FLOWS.md#L102))
- **위치**: 화면 전체(`어떤 행동을 하시겠습니까?` 행동 메뉴)
- **관찰 내용**: `야영 → 행동 → 모드 기능 → 병종 공방` 경로로 들어가 병종 공방 메인 하단의 **`야영 메뉴로`** 버튼을 누르면, 버튼 이름인 `야영 메뉴`도 원래 진입한 `모드 기능` 메뉴도 아닌 중간 단계의 **`행동` 메뉴**(`이름, 깃발, 복장을 바꾼다.` / `모드 기능을 연다.` 등이 있는 화면)가 열린다. (캡처 + G2_FLOW_OBS F1 직접 확인)
- **규칙 / UX**: **U1** (버튼 이름과 실제 이동 목적지 불일치, 진입 경로 복귀 실패)
- **고치는 방향**: 복귀 목적지를 진입 경로인 `모드 기능` 메뉴로 맞추고 버튼 이름도 `모드 기능으로`(또는 실제 이동지에 맞는 이름)로 일치시킨다.

#### C-07. [중] 병종 공방 설정 `새 이름으로 저장` 시 기존 동명 파일을 확인 없이 덮어씀
- **화면 ID / 캡처**: `PCTF2-S07` / [shots/PCTF2-S07_T1_sync_off.png](shots/PCTF2-S07_T1_sync_off.png) (흐름 근거: [UX_FLOWS.md](work/UX_FLOWS.md#L329))
- **위치**: 공용 파일 구역 하단 `새 파일 이름` 입력칸과 `새 이름으로 저장` 버튼 (x 720~1820px, y 760~815px)
- **관찰 내용**: 바로 위의 `선택 파일에 저장`·`선택 파일 불러오기`·`선택 파일 삭제`·`자동 동기화 켜기`에는 모두 확인 창이 있으나, `새 이름으로 저장`은 이미 같은 이름의 공용 파일이 있을 때 확인 절차 없이 그 자리에 곧바로 덮어쓴다([UX_FLOWS.md](work/UX_FLOWS.md#L329) 코드 확인; 23/30개 파일이 있는 실제 화면에서 실수 위험 높음).
- **규칙 / UX**: **U2** (되돌릴 수 없는 덮어쓰기 동작에 확인 절차 없음)
- **고치는 방향**: 입력한 이름이 기존 공용 파일 목록에 이미 있으면 `선택 파일에 저장`과 같은 덮어쓰기 확인 창을 띄운다.

#### C-08. [중] 모집소에서 `귀족 신병` 선택 시 `변환 경로` 안내 줄 누락
- **화면 ID / 캡처**: `OSO2-S11` / [shots/OSO2-S11_T1_recruit_noble.png](shots/OSO2-S11_T1_recruit_noble.png)
- **위치**: 중앙 병종 정보 카드 (x 100~1820px, y 250~485px) 및 카드 아래 구역 (y 510~550px)
- **관찰 내용**: [SCREENS.md](work/SCREENS.md#L185) OSO2-S11과 [UX_FLOWS.md](work/UX_FLOWS.md#L282)는 `귀족 신병` 선택 시 `변환 경로: {s2} -> {s1} (승급소)`가 보여야 한다고 적고 있다. 그러나 실제 캡처에서는 `병종: 제국 귀족 군단 신병 (레벨 10)` 등 5줄과 `지금은 모집할 수 없습니다.`만 보이고 **`변환 경로` 줄이 화면 어디에도 나타나지 않는다.** (직접 관찰. 귀족 신병 인원이 0명일 때 분기에서 빠졌거나 해당 줄이 미출력된 것으로 추정)
- **규칙 / UX**: **U3, U6** (상태·경로 정보 누락)
- **고치는 방향**: 모집 가능 인원이 0명인 상태에서도 귀족 신병 정보 카드 안에 `변환 경로: … -> … (승급소)` 줄을 항상 표시한다.

#### C-09. [중] OSO2 양피지 화면 좌하단 옅은 파란색 알림 가독성 저하 및 숫자 번짐
- **화면 ID / 캡처**: `OSO2-S04c`, `OSO2-S05d`, `OSO2-S16b`, `X` / [shots/OSO2-S04c_T2_cheat_apply_notice.png](shots/OSO2-S04c_T2_cheat_apply_notice.png), [shots/X_T2_stat_applied_notice_faint.png](shots/X_T2_stat_applied_notice_faint.png), [shots/OSO2-S05d_T1_equipment_unchanged.png](shots/OSO2-S05d_T1_equipment_unchanged.png), [shots/OSO2-S16b_T2_reopen_from_map.png](shots/OSO2-S16b_T2_reopen_from_map.png), [shots/X_T2_equipment_unchanged_notice_faint.png](shots/X_T2_equipment_unchanged_notice_faint.png), [shots/X_T1_warehouse_notice_faint.png](shots/X_T1_warehouse_notice_faint.png)
- **위치**: 왼쪽 아래 알림 구역 (대략 x 38~635px, y 845~888px)
- **관찰 내용**: `신 기사단 기사 능력치 1곳을 바꿨습니다.`, `신 기사단 기사 장비가 그대로입니다.`, `창고의 말 32개를 팔아 기사단 자금 39680 디나르를 얻었습니다.`가 밝은 양피지 위에 **옅은 파란색**으로 표시되어 대비가 낮고 흐리다. 특히 `X_T1_warehouse_notice_faint.png`의 `32`, `39680`과 `OSO2-S04c`의 `1` 뒤에는 어두운 사각형·번짐이 겹쳐(한글 글꼴/엔진 색상 메시지 렌더링 특성 추정) 핵심 숫자가 지저분하고 읽기 어렵다. (직접 관찰)
- **규칙 / UX**: **U3** (배경 위 글자 가독성)
- **고치는 방향**: 양피지 프레젠테이션 위 `display_message` 색을 진한 남색·진한 녹색·어두운 갈색 등 고대비 색으로 조정한다.

#### C-10. [중] 전투 뒤 부대 창에서 단일 갈래 PCTF 병종 승급 버튼이 2개 중복 표시됨
- **화면 ID / 캡처**: `PCTF2-S05`, `PCTF2-G01x` / [shots/PCTF2-S05_T1_postbattle_window.png](shots/PCTF2-S05_T1_postbattle_window.png), [shots/PCTF2-G01x_T1_postbattle_party_window_two_upgrade_buttons.png](shots/PCTF2-G01x_T1_postbattle_party_window_two_upgrade_buttons.png)
- **위치**: 엔진 부대 창 가운데 승급 버튼 구역 (x 695~1225px, y 575~670px)
- **관찰 내용**: 요새 주둔군 교환 창([shots/PCTF2-S01_T1_exchange_one_button.png](shots/PCTF2-S01_T1_exchange_one_button.png))에서는 `불사조 약탈자`의 승급 버튼이 1개만 표시되는데, 전투 뒤 부대 창(`구출된 포로`/`포획한 적`)에서는 똑같은 문구의 버튼 **`불사조 처형자(으)로 승급(600 디나르)`이 위아래로 2개 중복 표시**된다. (직접 관찰. 엔진 부대 창이며 [SCREENS.md](work/SCREENS.md#L206)에 전투 결과 모드 4는 쌍둥이 처리를 제외했다고 명시되어 있으나, 사용자 입장에서는 창마다 버튼 수가 달라지고 동일 버튼이 2개 보여 혼란스럽다)
- **규칙 / UX**: **U5** (같은 병종의 부대 창별 동작·표시 불일치)
- **고치는 방향**: 전투 결과 부대 창(모드 4)에서도 승급 버튼 중복을 없애거나(쌍둥이 처리 안전성 확인 뒤 적용), 불가하면 알려진 제한·도움말에 명시한다.

#### C-11. [중] 병종 공방 설정 확인 창이 원본 예/아니오 팝업 모양(양피지 판 + 긴 버튼 2개)과 다름
- **화면 ID / 캡처**: `PCTF2-S11` / [shots/PCTF2-S11_T1_confirm_load.png](shots/PCTF2-S11_T1_confirm_load.png)
- **위치**: 화면 중앙 전체 (x 460~1460px, y 335~685px)
- **관찰 내용**: OSO2 확인 창([shots/OSO2-S09e_T1_confirm_repeat_on.png](shots/OSO2-S09e_T1_confirm_repeat_on.png))은 테두리가 있는 양피지 팝업 판 안에 세로로 긴 `확인`·`취소` 버튼을 두지만, `병종 공방 설정` 불러오기 확인 창은 팝업 판 없이 빈 화면 배경 위에 안내 문구와 가로로 나란한 짧은 버튼 두 개(`불러오기`·`취소`)만 둔다. (직접 관찰. [FEATURES.md](context/FEATURES.md#L220) 13절에도 알려진 차이로 기록되어 있으나 R8·U5 기준에 어긋남)
- **규칙 / UX**: **R8, U5**
- **고치는 방향**: 병종 공방 확인 창도 양피지 팝업 판 + 세로 긴 버튼 2개(R8 표준) 모양으로 통일한다.

#### C-12. [중] 켜고 끄는 상태 표기가 `켬`·`끔`으로 통일되지 않음 (`꺼짐 (누르면 켬)`, `켜짐`/`꺼짐`)
- **화면 ID / 캡처**: `OSO2-S11`, `PCTF2-S07` / [shots/OSO2-S11_T1_recruit_noble.png](shots/OSO2-S11_T1_recruit_noble.png), [shots/PCTF2-S07_T1_sync_off.png](shots/PCTF2-S07_T1_sync_off.png)
- **위치**: `OSO2-S11` 하단 `자동 보충` 카드 오른쪽 버튼 (x 1395~1780px, y 640~690px); `PCTF2-S07` 상단 요약 카드 (y 155~175px) 및 중앙 동기화 상태 줄 (y 495~520px)
- **관찰 내용**: `OSO2-S11`에서는 한 버튼 안에 **`꺼짐 (누르면 켬)`**이라 적어 `꺼짐`과 `켬`을 섞어 썼고, `PCTF2-S07`에서는 **`병종 공방 사용: 켜짐`**과 **`이 세이브의 자동 동기화: 꺼짐`**으로 `켜짐`/`꺼짐`을 사용했다. (직접 관찰)
- **규칙 / UX**: **R23, R11** (켜고 끄는 값은 `켬`·`끔`으로 통일)
- **고치는 방향**: 각각 `끔 (누르면 켬)`, `병종 공방 사용: 켬`, `이 세이브의 자동 동기화: 끔`으로 통일한다.

#### C-13. [중] 조우·전투 합류 메뉴 문구에 조사 병기(`와(과)`, `(이)가`, `(을)를`) 노출 및 표기 형식 불일치
- **화면 ID / 캡처**: `MISC-S06`, `MISC-S07` / [shots/MISC-S06_T1_encounter_counts.png](shots/MISC-S06_T1_encounter_counts.png), [shots/MISC-S07_T2_join_battle_names.png](shots/MISC-S07_T2_join_battle_names.png)
- **위치**: 두 메뉴 화면 상단 본문 (x 30~1240px, y 75~140px)
- **관찰 내용**: `MISC-S06`에 `당신은 알라리크 폰 브루하하와(과) 마주쳤습니다.`가, `MISC-S07`에 `이사벨의 부대(이)가 레가투스 시도니우스의 부대(을)를 공격하고 있습니다.`가 보인다. 두 메뉴 모두 `port_features.py`가 손댄 한국어 문구([SCREENS.md](work/SCREENS.md#L226-L227))인데 조사 병기가 그대로 남았으며, 한쪽은 `와(과)`, 다른 쪽은 `(이)가`·`(을)를`로 괄호 위치 형식마저 다르다. (직접 관찰. 참고: `MISC-S07` 왼쪽 아래 주황색 `바클레이 제국의 디에고은(는) 전투에서 패했으나 가까스로 탈출했습니다.`의 `은(는)`과 저대비는 원본 한글화·엔진 출력임)
- **규칙 / UX**: **R11** (문구 일관성·조사 병기 지적)
- **고치는 방향**: 조사가 필요 없는 문장 구조(예: `만난 상대: …`, `공격: … / 방어: …` 또는 `… 부대와 마주쳤습니다` 등)나 받침 판별 분기로 고쳐 조사 병기를 없앤다.

---

### 등급: 하 (8건)

#### C-14. [하] 수치 설정 14쪽에 비ASCII 곱셈 기호 `×` 사용
- **화면 ID / 캡처**: `OSO2-S07b` / [shots/OSO2-S07b_T1_page14_cost.png](shots/OSO2-S07b_T1_page14_cost.png)
- **위치**: 11번째 항목 이름 `능력치 수정: 기술 1 올리는 비용 × 새 등급` (대략 x 520~550px, y 595~615px)
- **관찰 내용**: `비용`과 `새 등급` 사이에 ASCII 소문자 `x`가 아니라 글자 세로 중앙에 놓인 대칭 곱셈 기호 **`×` (U+00D7)**가 쓰였다. 깨지지는 않고 정상 렌더링되나 한글+ASCII만 쓰도록 한 규칙과 어긋난다. (직접 관찰)
- **규칙 / UX**: **R2**
- **고치는 방향**: `×`를 ASCII `x`(또는 `*`)로 바꾼다.

#### C-15. [하] 설정·치트 화면 하단 복귀 버튼과 기본값 버튼 이름·위치 불일치
- **화면 ID / 캡처**: `PCTF2-S07`, `OSO2-S06b`, `MISC-S01`, `MISC-S02` / [shots/PCTF2-S07_T1_sync_off.png](shots/PCTF2-S07_T1_sync_off.png), [shots/OSO2-S06b_T1_cheat_screen_buttons.png](shots/OSO2-S06b_T1_cheat_screen_buttons.png), [shots/MISC-S01_T1_growth_exp_textbox.png](shots/MISC-S01_T1_growth_exp_textbox.png), [shots/MISC-S02_T1_food_percent.png](shots/MISC-S02_T1_food_percent.png)
- **위치**: 각 화면 하단 바 (y 915~975px)
- **관찰 내용**: ① 설정 화면인 `병종 공방 설정`(`PCTF2-S07`)의 오른쪽 복귀 버튼이 `완료`가 아니라 **`뒤로`**다(`Pendor Tweaks 설정`·`기사단 요새 설정`·`수치 설정`은 모두 `완료`). ② 설정 화면이 아닌 `치트`(`OSO2-S06b`)는 하단 오른쪽에 **`완료`**를 쓴다(하위 화면 `OSO2-S04a`는 `뒤로`). ③ `Pendor Tweaks 설정`(`MISC-S01`·`S02`)의 초기화 버튼은 **`기본값으로`**로, 다른 모드 설정(`기본값`, `이 쪽 기본값`/`모두 기본값`)과 이름이 다르다. ④ `MISC-S01`·`S02`·`OSO2-S06b`·`OSO2-S07a~c`는 `완료`가 오른쪽 끝이 아닌 중앙-오른쪽 대칭 배치인 반면, `PCTF2-S07`·`PCTF2-S12~14`·`MISC-S05`는 오른쪽 끝에 배치되어 정렬 기준이 조금씩 다르다. (직접 관찰)
- **규칙 / UX**: **R11, R21, U5**
- **고치는 방향**: 설정 화면은 `완료`, 치트 화면은 `뒤로`, `Pendor Tweaks` 초기화 버튼은 `기본값`으로 이름을 통일하고 하단 바 우측 정렬 기준을 맞춘다.

#### C-16. [하] 같은 능력치(Charisma) 명칭 불일치 (`카리스마` vs `매력`)
- **화면 ID / 캡처**: `MISC-S02` vs `OSO2-S04a`, `OSO2-S07a` / [shots/MISC-S02_T1_food_percent.png](shots/MISC-S02_T1_food_percent.png), [shots/OSO2-S04a_T1_cheat_stat_screen.png](shots/OSO2-S04a_T1_cheat_stat_screen.png), [shots/OSO2-S07a_T1_page16.png](shots/OSO2-S07a_T1_page16.png)
- **위치**: `MISC-S02` 부대 분류 4번째 줄 (`카리스마 1당 부대 규모`, y 320~345px); `OSO2-S04a` 왼쪽 열 4번째 줄 (`매력`, y 400~425px)
- **관찰 내용**: 같은 능력치를 `Pendor Tweaks 설정`에서는 **`카리스마`**, OSO2 능력치 수정·수치 설정에서는 **`매력`**으로 서로 다르게 부른다. (직접 관찰)
- **규칙 / UX**: **R11, U5**
- **고치는 방향**: 게임 한국어 번역 기준(`매력`)으로 `Pendor Tweaks` 문구를 `매력 1당 부대 규모`로 통일한다.

#### C-17. [하] 금액·비용 항목 일부에 `디나르` 단위 누락
- **화면 ID / 캡처**: `OSO2-S07b`, `OSO2-S09b`/`S09d`, `PCTF2-S12`~`S14` / [shots/OSO2-S07b_T1_page14_cost.png](shots/OSO2-S07b_T1_page14_cost.png), [shots/OSO2-S09b_S09d_T1_ei_repeat_on_full.png](shots/OSO2-S09b_S09d_T1_ei_repeat_on_full.png), [shots/PCTF2-S12_T1_exp_4digits.png](shots/PCTF2-S12_T1_exp_4digits.png)
- **위치**: `OSO2-S07b` 9~11번째 줄 (y 500~620px); `OSO2-S09b` 파일 1·2 목록 줄 오른쪽 끝 (x 1330~1610px, y 235~325px); `PCTF2-S12` 오른쪽 `승급 비용(1명)`·`주급` 줄 (y 525~625px)
- **관찰 내용**: `OSO2-S07b`의 기존 비용 항목에는 `(디나르)`가 붙지만 새로 추가된 `능력치 수정` 비용 3줄에는 단위가 빠졌고, `OSO2-S09b` 파일 줄의 `자금 200000000`과 `PCTF2-S12`의 `승급 비용(1명)`·`주급`에도 `디나르` 표기가 없다. (직접 관찰)
- **규칙 / UX**: **R21, R11** (돈 표기는 `n 디나르`)
- **고치는 방향**: 항목 라벨에 `(디나르)`를 덧붙이거나 숫자 뒤에 `디나르`를 일관되게 표기한다.

#### C-18. [하] `Pendor Tweaks 설정` 분류 제목에 붉은 글자 사용
- **화면 ID / 캡처**: `MISC-S01`, `MISC-S02` / [shots/MISC-S01_T1_growth_exp_textbox.png](shots/MISC-S01_T1_growth_exp_textbox.png), [shots/MISC-S02_T1_food_percent.png](shots/MISC-S02_T1_food_percent.png)
- **위치**: 왼쪽 분류 제목 `평판`(`MISC-S01`, y 568~595px), `부대`·`포로`·`경제`(`MISC-S02`, y 145px·460px·640px)
- **관찰 내용**: OSO2·PCTF2 화면의 구역 제목(`속성`, `기사단 요새`, `공용 파일` 등)은 모두 검정인데, `Pendor Tweaks 설정`만 분류 제목에 하단 위험 버튼 `기본값으로`와 같은 붉은 글자를 쓴다. (직접 관찰)
- **규칙 / UX**: **R21** (붉은 글자는 고른 것과 위험 버튼에만 사용)
- **고치는 방향**: `Pendor Tweaks 설정`의 분류 제목 색을 검정(또는 진한 갈색)으로 바꾼다.

#### C-19. [하] `전체 아이템 상점` 검색 줄 버튼 하단이 아이템 격자 상단과 거의 맞닿음
- **화면 ID / 캡처**: `MISC-S05` / [shots/MISC-S05_T1_supply_wagon_tooltip.png](shots/MISC-S05_T1_supply_wagon_tooltip.png)
- **위치**: 상단 검색 줄 `이름 찾기`·`검색 지우기` 버튼 아래와 검은 아이템 격자 상단 경계 (x 645~1180px, y 200~212px)
- **관찰 내용**: `이름 찾기`와 `검색 지우기` 버튼의 아래쪽 테두리가 바로 아래 아이템 격자의 상단 검은 경계에 틈이 거의 없이 맞닿아 답답하게 보인다. (직접 관찰. [FEATURES.md](context/FEATURES.md#L221) 13절에도 알려진 제한으로 적혀 있음)
- **규칙 / UX**: **R4** (요소 간 간격·맞닿음)
- **고치는 방향**: 검색 줄을 소폭 위로 올리거나 격자 시작 y를 내려 버튼과 격자 사이에 최소 여백을 확보한다.

#### C-20. [하] OSO2 내부 소규모 용어·버튼 표기 불일치 (`빈 칸` vs `빈칸`, `창고` vs `시설로 이동`/`본부로`)
- **화면 ID / 캡처**: `OSO2-S09b`/`S09d`, `OSO2-warehouse`, `OSO2-S01a`, `X` / [shots/OSO2-S09b_S09d_T1_ei_repeat_on_full.png](shots/OSO2-S09b_S09d_T1_ei_repeat_on_full.png), [shots/OSO2-S09d_T1_warehouse_full_line.png](shots/OSO2-S09d_T1_warehouse_full_line.png), [shots/OSO2-warehouse_T1_full.png](shots/OSO2-warehouse_T1_full.png), [shots/X_T1_warehouse_notice_faint.png](shots/X_T1_warehouse_notice_faint.png), [shots/OSO2-S01a_T1_no_chapter.png](shots/OSO2-S01a_T1_no_chapter.png)
- **위치**: `OSO2-S09b`/`S09d` 미리보기 3번째 줄 (`창고: 빈 칸이 없어`); `X_T1_warehouse_notice_faint` 하단 바 (`창고` | `본부로`); `OSO2-S01a` 하단 바 (`시설로 이동` | `본부로`)
- **관찰 내용**: 같은 OSO2 안에서 `창고` 화면(`OSO2-warehouse`)은 통일 용어 `빈칸`을 쓰는데 `내보내기/가져오기`(`OSO2-S09d`)는 `빈 칸`으로 띄어 썼다. 또한 하단 이동 버튼이 같은 줄·인접 화면에서 `창고`, `시설로 이동`, `본부로`로 조사 사용이 들쭉날쭉하다. (직접 관찰)
- **규칙 / UX**: **R11, R21**
- **고치는 방향**: `빈 칸`을 `빈칸`으로, 이동 버튼은 `창고로`·`시설로`·`본부로`처럼 한 형식으로 맞춘다.

#### C-21. [하] OSO2 신규 기능 안내 문구 누락 및 버튼 이름 불명확
- **화면 ID / 캡처**: `OSO2-S01a`, `OSO2-S06a`/`S06b`, `OSO2-S08b` / [shots/OSO2-S01a_T1_no_chapter.png](shots/OSO2-S01a_T1_no_chapter.png), [shots/OSO2-S06a_T1_cheat_screen.png](shots/OSO2-S06a_T1_cheat_screen.png), [shots/OSO2-S06b_T1_cheat_screen_buttons.png](shots/OSO2-S06b_T1_cheat_screen_buttons.png), [shots/OSO2-S08b_T1_ei_repeat_on.png](shots/OSO2-S08b_T1_ei_repeat_on.png)
- **위치**: `OSO2-S01a` 카드 하단 `완공 시:` 줄 (y 535~565px); `OSO2-S06a` `비용 무료:` 줄 (y 270~295px) 및 하단 `개인 기사단` 버튼 (x 385~730px, y 915~970px); `OSO2-S08b` 우상단 `가져오기 횟수 제한 없음` 체크박스 아래 (x 1000~1500px, y 260~360px)
- **관찰 내용**: ① `OSO2-S01a`의 `완공 시: 신병 성별 기준, 장비 개선, 모집소와 승급소에서 개인 기사단 선택`에 OSO2에서 새로 열린 **`이름 바꾸기`·`능력치 수정`**이 빠져 있다. ② `OSO2-S06a`의 `비용 무료` 설명에 **`능력치 수정`**([SCREENS.md](work/SCREENS.md#L157) OSO2-S03f)이 빠졌고, 하단 **`개인 기사단`** 버튼은 이름만으로 능력치·장비 수정 화면이 열린다는 것을 알기 어렵다(바로 위 `기사단 관계와 퀘스트`와 대비). ③ `OSO2-S08b`의 `가져오기 횟수 제한 없음` 체크박스에는 켰을 때의 동작(매번 더함, 공용 저장) 설명이 전혀 없다. (직접 관찰)
- **규칙 / UX**: **U6** (처음 쓰는 사람의 기능 인지)
- **고치는 방향**: 완공·비용 무료 설명에 `이름 바꾸기`·`능력치 수정`을 보태고, 치트 하단 버튼 이름을 `개인 기사단 수정`(또는 `능력치·장비`)으로 구체화하며, `가져오기 횟수 제한 없음`에 짧은 한 줄 설명을 덧붙인다.

---

## 2. 캡처별·화면 상태별 검수 현황

### 2-1. 직접 확인한 캡처 44장 판정

| 캡처 파일 | 화면 ID | 판정 | 비고 |
| --- | --- | --- | --- |
| [shots/MISC-S01_T1_growth_exp_textbox.png](shots/MISC-S01_T1_growth_exp_textbox.png) | `MISC-S01` | 지적 있음 (C-15, C-18) | 경험치 % 글자 상자 정상(R3 충족), 하단 `관계 변화 %`는 스크롤 경계 잘림 |
| [shots/MISC-S02_T1_food_percent.png](shots/MISC-S02_T1_food_percent.png) | `MISC-S02` | 지적 있음 (C-15, C-16, C-18) | `식량 소모 %` 숫자 상자(1~1000) 정상 |
| [shots/MISC-S05_T1_supply_wagon_tooltip.png](shots/MISC-S05_T1_supply_wagon_tooltip.png) | `MISC-S05` | 지적 있음 (C-19) | `보급 마차` 구매가 500 정상 확인 (툴팁 위치는 엔진 기본) |
| [shots/MISC-S06_T1_encounter_counts.png](shots/MISC-S06_T1_encounter_counts.png) | `MISC-S06` | 지적 있음 (C-13) | 아군 634명·적군 911명 자리 정상, `와(과)` 병기 남음 |
| [shots/MISC-S07_T2_join_battle_names.png](shots/MISC-S07_T2_join_battle_names.png) | `MISC-S07` | 지적 있음 (C-13) | 두 부대 이름 자리 정상, `(이)가`·`(을)를` 병기 남음(좌하단 주황 알림은 원본/엔진) |
| [shots/OSO2-G37_T1_cheat_stat_branch_civil.png](shots/OSO2-G37_T1_cheat_stat_branch_civil.png) | `OSO2-G37` (`S04a`) | 지적 없음 | 긴 갈래 이름(`민수용 몸통 방어구와 의복 1/2 (11/42)`) 겹침·잘림 없음 |
| [shots/OSO2-S01a_T1_no_chapter.png](shots/OSO2-S01a_T1_no_chapter.png) | `OSO2-S01a` | 지적 있음 (C-20, C-21) | 지부 없음 상태 배치 정상 |
| [shots/OSO2-S04a_T1_cheat_stat_screen.png](shots/OSO2-S04a_T1_cheat_stat_screen.png) | `OSO2-S04a` | 지적 없음 | 치트 비용 줄·갈래 줄·하단 버튼 4개 및 R5 회피 정상 |
| [shots/OSO2-S04c_T2_cheat_apply_notice.png](shots/OSO2-S04c_T2_cheat_apply_notice.png) | `OSO2-S04c` | 지적 있음 (C-09) | 적용 알림 문구 자체는 맞으나 양피지 위 옅은 파란색 가독성 저하 |
| [shots/OSO2-S05a_T1_equipment_screen.png](shots/OSO2-S05a_T1_equipment_screen.png) | `OSO2-S05a` | 지적 없음 (원본/엔진 화면) | 고른 갈래 상점 정상 열림 (`소지금: …디나르` 등은 원본 화면) |
| [shots/OSO2-S05d_T1_equipment_unchanged.png](shots/OSO2-S05d_T1_equipment_unchanged.png) | `OSO2-S05d` | 지적 있음 (C-09) | 복귀·`장비가 그대로입니다.` 알림 옅은 파란색 가독성 저하 |
| [shots/OSO2-S06a_T1_cheat_screen.png](shots/OSO2-S06a_T1_cheat_screen.png) | `OSO2-S06a` | 지적 있음 (C-21) | 두 묶음 판 여백·선 정렬 정상 |
| [shots/OSO2-S06b_T1_cheat_screen_buttons.png](shots/OSO2-S06b_T1_cheat_screen_buttons.png) | `OSO2-S06b` | 지적 있음 (C-15, C-21) | `OSO2-S06a`와 같은 장면 |
| [shots/OSO2-S07a_T1_page16.png](shots/OSO2-S07a_T1_page16.png) | `OSO2-S07a` | 지적 없음 | 16/19쪽 제목·숫자 상자·안내 줄 정상 |
| [shots/OSO2-S07b_T1_page14_cost.png](shots/OSO2-S07b_T1_page14_cost.png) | `OSO2-S07b` | 지적 있음 (C-14, C-17) | 비용 3줄 글자 상자 정상(R3 충족), `×` 기호·단위 누락 |
| [shots/OSO2-S07c_T1_page19_last.png](shots/OSO2-S07c_T1_page19_last.png) | `OSO2-S07c` | 지적 없음 | 19/19쪽 `다음` 버튼 숨김 정상 |
| [shots/OSO2-S08b_T1_ei_repeat_on.png](shots/OSO2-S08b_T1_ei_repeat_on.png) | `OSO2-S08b` | 지적 있음 (C-05, C-21) | `치트 사용` 체크박스 없음(R22) |
| [shots/OSO2-S09b_S09d_T1_ei_repeat_on_full.png](shots/OSO2-S09b_S09d_T1_ei_repeat_on_full.png) | `OSO2-S09b`, `S09d` | 지적 있음 (C-17, C-20) | 머리 문구 R18 충족, 창고 만석 문구 정상 |
| [shots/OSO2-S09d_T1_warehouse_full_line.png](shots/OSO2-S09d_T1_warehouse_full_line.png) | `OSO2-S09d` | 지적 있음 (C-17, C-20) | `OSO2-S09b_S09d`와 동일 상태 |
| [shots/OSO2-S09e_T1_confirm_repeat_on.png](shots/OSO2-S09e_T1_confirm_repeat_on.png) | `OSO2-S09e` | 지적 없음 | R8 팝업·R20 비침 없음·R21 하단 띠 숨김 모두 충족 |
| [shots/OSO2-S10_T1_hq_phoenix.png](shots/OSO2-S10_T1_hq_phoenix.png) | `OSO2-S10` | 지적 없음 | `변환 원본(승급소)` 줄 및 배치 정상 |
| [shots/OSO2-S11_T1_recruit_noble.png](shots/OSO2-S11_T1_recruit_noble.png) | `OSO2-S11` | 지적 있음 (C-08, C-12) | `변환 경로` 줄 누락, `꺼짐 (누르면 켬)` 표기 |
| [shots/OSO2-S12_T1_promote_noble.png](shots/OSO2-S12_T1_promote_noble.png) | `OSO2-S12` | 지적 없음 | 기사·하사관 변환 원본 통일 및 목록 바탕판(R6·R13) 정상 |
| [shots/OSO2-S14_T1_report.png](shots/OSO2-S14_T1_report.png) | `OSO2-S14` | 지적 없음 (상태 불확실) | 보고서 화면 자체는 정상이나 능력치 적용 전 캡처라 `능력치 수정` 기록 줄 미확인 |
| [shots/OSO2-S16a_T1_fort_menu.png](shots/OSO2-S16a_T1_fort_menu.png) | `OSO2-S16a` | 지적 없음 (상태 불확실) | 요새 메뉴 자체는 정상이나 장비 화면 복귀 분기(표시 5)는 정지 캡처로 미확인 |
| [shots/OSO2-S16b_T2_reopen_from_map.png](shots/OSO2-S16b_T2_reopen_from_map.png) | `OSO2-S16b` | 지적 있음 (C-09) | 지도 경로 복귀 정상, 좌하단 옅은 파란색 알림 가독성 저하 |
| [shots/OSO2-manage_T1_power.png](shots/OSO2-manage_T1_power.png) | (ID 없음) | 지적 없음 | `기사단 관리` 전투력 강화 탭 정상 |
| [shots/OSO2-warehouse_T1_full.png](shots/OSO2-warehouse_T1_full.png) | (ID 없음) | 지적 없음 | `창고` 3쪽 만석 화면 정상 |
| [shots/PCTF2-G01_T1_garrison_exchange_one_upgrade_button.png](shots/PCTF2-G01_T1_garrison_exchange_one_upgrade_button.png) | `PCTF2-G01` (`S01`) | 지적 없음 (원본/엔진 화면) | 주둔군 교환 창 단일 갈래 승급 버튼 1개 정상 표시 |
| [shots/PCTF2-G01x_T1_postbattle_party_window_two_upgrade_buttons.png](shots/PCTF2-G01x_T1_postbattle_party_window_two_upgrade_buttons.png) | `PCTF2-G01x` (`S05`) | 지적 있음 (C-10) | 엔진 부대 창, 단일 갈래 승급 버튼 2개 중복 |
| [shots/PCTF2-G08_T1_level63_becomes_1979.png](shots/PCTF2-G08_T1_level63_becomes_1979.png) | `PCTF2-G08` (`S14`) | 지적 있음 (C-02, C-03, C-17) | `레벨 1979` 이상 표시 및 `승급 비용` `0000` 잘림 |
| [shots/PCTF2-S01_T1_exchange_one_button.png](shots/PCTF2-S01_T1_exchange_one_button.png) | `PCTF2-S01` | 지적 없음 (원본/엔진 화면) | 승급 후에도 버튼 1개 정상 유지 |
| [shots/PCTF2-S04_T1_stack_moved_to_garrison.png](shots/PCTF2-S04_T1_stack_moved_to_garrison.png) | `PCTF2-S04` | 지적 없음 (원본/엔진 화면) | 주둔군으로 넘긴 `불사조 약탈자 (1)` 정상 표시 |
| [shots/PCTF2-S05_T1_postbattle_window.png](shots/PCTF2-S05_T1_postbattle_window.png) | `PCTF2-S05` | 지적 있음 (C-10) | `PCTF2-G01x`와 같은 장면(버튼 2개 중복) |
| [shots/PCTF2-S07_T1_sync_off.png](shots/PCTF2-S07_T1_sync_off.png) | `PCTF2-S07` | 지적 있음 (C-07, C-12, C-15) | 파일 23/30개·동기화 끔 표시는 명확, R23·R21·U2 위반 |
| [shots/PCTF2-S11_T1_confirm_load.png](shots/PCTF2-S11_T1_confirm_load.png) | `PCTF2-S11` | 지적 있음 (C-11) | R8 팝업 형태 불일치 (하단 띠 숨김·붉은 실행 버튼은 정상) |
| [shots/PCTF2-S12_T1_exp_4digits.png](shots/PCTF2-S12_T1_exp_4digits.png) | `PCTF2-S12` | 지적 있음 (C-17) | 4자리 값(`500`) 표시는 정상, 비용·주급 단위 누락 |
| [shots/PCTF2-S13_T1_exp_cut_5000.png](shots/PCTF2-S13_T1_exp_cut_5000.png) | `PCTF2-S13` | 지적 있음 (C-01, C-17) | `승급 경험치` `15000` → `5000` 잘림 |
| [shots/PCTF2-S14_T1_cost_cut_0000.png](shots/PCTF2-S14_T1_cost_cut_0000.png) | `PCTF2-S14` | 지적 있음 (C-02, C-03, C-04, C-17) | `0000` 잘림 + `레벨 1979` + 흰색 알림 판독 불가 |
| [shots/T1_map_fortress.png](shots/T1_map_fortress.png) | (ID 없음) | 지적 없음 (참고 항목) | 지도 밤 장면, 어두운 적색 라벨 가독성은 참고란 기록 |
| [shots/X_T1_pctf_exit_lands_action_menu.png](shots/X_T1_pctf_exit_lands_action_menu.png) | `X` | 지적 있음 (C-06) | PCTF `야영 메뉴로` → `행동` 메뉴 착지 |
| [shots/X_T1_warehouse_notice_faint.png](shots/X_T1_warehouse_notice_faint.png) | `X` | 지적 있음 (C-09, C-20) | `창고 재고` 좌하단 옅은 파란 알림 및 숫자 번짐 |
| [shots/X_T2_equipment_unchanged_notice_faint.png](shots/X_T2_equipment_unchanged_notice_faint.png) | `X` | 지적 있음 (C-09) | `OSO2-S16b`와 같은 장면 |
| [shots/X_T2_stat_applied_notice_faint.png](shots/X_T2_stat_applied_notice_faint.png) | `X` | 지적 있음 (C-09) | `OSO2-S04c`와 같은 장면 |

### 2-2. 캡처 없음 (추측 지적 제외)

- **OSO2 (29개 상태)**: `OSO2-S01b`, `OSO2-S01c`, `OSO2-S01d`, `OSO2-S02a`~`S02d`, `OSO2-S03a`~`S03k`, `OSO2-S04b`, `OSO2-S05b`, `OSO2-S05c`, `OSO2-S08a`, `OSO2-S09a`, `OSO2-S09c`, `OSO2-S09f`, `OSO2-S09g`, `OSO2-S13a`, `OSO2-S13b`, `OSO2-S15`
- **PCTF2 (6개 상태)**: `PCTF2-S02`, `PCTF2-S03`, `PCTF2-S06`, `PCTF2-S08`, `PCTF2-S09`, `PCTF2-S10`
- **MISC (2개 상태)**: `MISC-S03`, `MISC-S04` (요새 보급창고 고정 열기 캡처 없음)
- **상태 불확실 (2개 상태)**: `OSO2-S14`(능력치 수정 기록 줄 미포함), `OSO2-S16a`(복귀 분기 미확인)

---

## 3. 참고 (엔진·원본 동작 및 취향 수준 의견)

- **엔진·원본 모듈 동작(결함 제외)**:
  - [shots/OSO2-S05a_T1_equipment_screen.png](shots/OSO2-S05a_T1_equipment_screen.png)의 `소지금: 95735588디나르` 붙여쓰기·중앙 빈 캐릭터, [shots/PCTF2-G01_T1_garrison_exchange_one_upgrade_button.png](shots/PCTF2-G01_T1_garrison_exchange_one_upgrade_button.png) 계열의 `Infantry`·`(으)로 승급`·`소지금: …디나르`, [shots/MISC-S05_T1_supply_wagon_tooltip.png](shots/MISC-S05_T1_supply_wagon_tooltip.png)의 툴팁이 첫 칸을 덮는 위치, [shots/MISC-S06_T1_encounter_counts.png](shots/MISC-S06_T1_encounter_counts.png)의 `후방에서 전투 지휘하기` 마침표 누락, [shots/MISC-S07_T2_join_battle_names.png](shots/MISC-S07_T2_join_battle_names.png) 좌하단 원본 주황 알림(`바클레이 제국의 디에고은(는)…`)의 저대비·`은(는)`은 게임 엔진 또는 원본 모듈·원본 한글화 영역이다.
  - [shots/T1_map_fortress.png](shots/T1_map_fortress.png) 밤 지도에서 `불사조 요새`(주황빛 빨강)와 `사렌 마을`(노랑)은 잘 읽히나 `일곱 십자가 성채`·`크란 요새`·`사리마시 마을` 등 짙은 적색 라벨은 야간 어두운 지형 위에서 다소 어둡게 보인다(엔진 야간 조명과 세력 색이 겹친 영향).
  - 색상 알림(`OSO2-S04c`, `X_T1_warehouse_notice_faint`, `PCTF2-S14`, `MISC-S07`)에서 ASCII 숫자·기호(`1`, `32`, `39680`, `(`, `)`, `:`, `.`)에만 어두운 번짐·외곽이 생기는 현상은 한글 글꼴 텍스처와 엔진 렌더링 특성으로 추정된다.
- **취향·다듬기 의견**:
  - [shots/OSO2-S04a_T1_cheat_stat_screen.png](shots/OSO2-S04a_T1_cheat_stat_screen.png)에서 `장비 고르기` 버튼은 왼쪽 아래, 연동되는 `갈래` 선택 줄은 오른쪽 아래에 떨어져 있어 처음엔 연관이 한눈에 안 들어온다(R5 알림 구역을 피한 배치로 보임). 치트 화면이지만 `기사단 자금`이 상단에 그대로 표시되는 점도 정리 여지가 있다.
  - [shots/OSO2-S06a_T1_cheat_screen.png](shots/OSO2-S06a_T1_cheat_screen.png)에서 `기사단 요새` 카드 우상단에는 `기사단 자금`이 표시되는데, `군사 지휘` 카드 우상단에는 `군사 예산` 현재액이 없어 `군사 예산 +100만`을 누를 때 현재액을 함께 보기 어렵다.
  - [shots/OSO2-S16a_T1_fort_menu.png](shots/OSO2-S16a_T1_fort_menu.png)의 `주둔군 관리 (328/500)`에 `명`을 붙이면 본부·모집소의 `328/500명`과 통일감이 높아진다.
  - [shots/X_T1_warehouse_notice_faint.png](shots/X_T1_warehouse_notice_faint.png)에서 재고가 0개인 `말`·`식량`·`기타` 줄은 `팔기` 버튼이 숨겨져 있어 깔끔하지만, `FEATURES.md`의 “비활성·사유 안내” 원칙과는 결이 약간 다르다.
  - 문서 참고: [UX_FLOWS.md](work/UX_FLOWS.md#L256)에는 OSO2 수치 설정 복귀 버튼이 `뒤로`로 적혀 있으나 실제 화면([shots/OSO2-S07a_T1_page16.png](shots/OSO2-S07a_T1_page16.png))은 R21에 맞는 `완료`로 정상 구현되어 있다.

---

## 4. 종합 요약표

| 항목 | 내용 |
| --- | --- |
| **본 캡처 수** | **44장** (`shots/` 전체 44/44장 직접 확인; OSO2·PCTF2·MISC 미캡처 상태 37개는 제외) |
| **지적 수 (합계 / 등급별)** | **총 21건** — **상 4건** (C-01~C-04) / **중 9건** (C-05~C-13) / **하 8건** (C-14~C-21) |
| **규칙별 지적 수** *(복수 해당 중복 집계)* | **R2**: 1건(C-14) · **R3**: 2건(C-01, C-02) · **R4**: 1건(C-19) · **R8**: 1건(C-11) · **R11**: 6건(C-12, C-13, C-15, C-16, C-17, C-20) · **R21**: 4건(C-15, C-17, C-18, C-20) · **R22**: 1건(C-05) · **R23**: 1건(C-12) · **R1·R5~R7·R9·R10·R12~R14·R18~R20**: 0건 · **R15~R17**: 해당 화면 없음<br>**UX 관점**: **U1**: 1건(C-06) · **U2**: 2건(C-03, C-07) · **U3**(가독성 포함): 4건(C-03, C-04, C-08, C-09) · **U4**: 0건 · **U5**: 5건(C-05, C-10, C-11, C-15, C-16) · **U6**: 2건(C-08, C-21) |
| **가장 중요한 지적 5건** | 1. **C-03 (`상`)**: 병종 편집 목표 레벨 `63` 적용 시 **`레벨 1979`**로 비정상 표시 (`PCTF2-G08`, `PCTF2-S14`)<br>2. **C-01 (`상`)**: 병종 편집 `승급 경험치` `15000`이 4자리 숫자 상자에서 **`5000`**으로 잘림 (`PCTF2-S13`, R3)<br>3. **C-02 (`상`)**: 병종 편집 `승급 비용(1명)` `10000`이 4자리 숫자 상자에서 **`0000`**으로 잘림 (`PCTF2-S14`, `PCTF2-G08`, R3)<br>4. **C-04 (`상`)**: 밝은 양피지 위 병종 편집 좌하단 **흰색 알림** 판독 불가 (`PCTF2-S14`, U3 — OSO2 옅은 파란 알림 C-09와 함께 우선 수정 필요)<br>5. **C-05 (`중`)**: `기사단 요새 설정`에 **`치트 사용` 체크박스 누락** 및 `치트` 버튼 상시 노출 (`OSO2-S08b`, R22·U5) |
