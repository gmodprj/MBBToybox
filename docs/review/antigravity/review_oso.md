# OSO(기사단 요새 통합 운영) UI/UX 수석 리뷰 및 개선 명세

> 기준 좌표계: Mount&Blade Warband WSE2 `1000×750` (좌하단 원점), 렌더링 해상도 `1456×764` (`px_x = 1.456 * x`, `px_y = 764 - 1.019 * y`).  
> 모든 개선안은 저장 슬롯·전역 변수·스크립트 이름·문구 번호(`qstr` 순서)를 변경하지 않고 **배치·크기·색·장식 메시·글자 크기·문구 내용**만 조정한다.  
> 참조 소스: [oso_patch.py](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py), [oso_meshes.py](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_meshes.py), [OSO_10_UI_UX.md](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/OSO_10_UI_UX.md)

---

## (1) 전 화면 공통 문제 및 디자인 토큰 제안

### 1.1 기준 디자인([native_exchange.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/native_exchange.png)) 대비 OSO 전 화면 공통 문제

1. **`tbutton` 자동 너비 계산으로 인한 한글 글자 극심한 축소(심각도: 상)**
   - [oso_patch.py:2231-2234](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2231-L2234)의 `w = max(56, 12 * len(TEXT_OF[q]) + 36)` 공식이 2~3글자 한글 버튼(`전체`, `최대`, `귀환`, `해산`, `순찰`, `원정`, `다음`, `보병`, `기병`, `궁병`, `바꾸기`, `레벨순`, `인원순`, `병과순`, `명성만`)을 `w = 60~72`로 생성한다.
   - 엔진 특성상 `game_button` 글자가 버튼 너비에 맞춰 비례 축소되어, 같은 줄에서도 버튼마다 글자 크기가 제각각이고 2글자 버튼은 판독성이 급락한다.
   - 반대로 치환 토큰이 포함된 `sto_open`(`{reg1}쪽 열기`, [oso_patch.py:342](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L342))은 문자열 길이 `11`로 계산되어 실제 5글자(`1쪽 열기`) 대비 과도하게 넓은 `w = 168`로 생성된다.
2. **`simple_text_box`와 `number_box` 혼재에 따른 정렬·높이·글자 크기 불일치(심각도: 상)**
   - [oso_patch.py:2282-2286](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2282-L2286)의 `num()`은 `hi > 10000` 또는 `None`일 때 `simple_text_box`를 `size=(w, 900)`, `y+3`으로 생성한다.
   - `y_scale = 900` 때문에 상자 높이와 내부 숫자가 `number_box`보다 작고 좌상단에 치우쳐 보이며([oso_config.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_config.png), [oso_recruit.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_recruit.png), [oso_promote.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_promote.png)), 수치 설정 화면에서는 시작 X 좌표까지 `470`과 `450`으로 어긋나 열 정렬이 무너진다.
3. **영역 구획(구분선·패널·푸터 바) 부재 및 과도한 빈 공간(심각도: 상)**
   - 원본 [native_exchange.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/native_exchange.png)는 나무 테두리 프레임·어두운 목록 바탕·상단 두루마리 헤더·하단 올리브 푸터 바로 정보 위계를 명확히 나눈다.
   - 반면 OSO 전 화면은 맨 양피지(`mesh_load_window`) 위에 텍스트와 버튼이 구획선 없이 떠 있어, 헤더/본문/조작부/하단 이동의 경계가 흐리고 화면 하단 30~50%가 텅 빈 공백으로 남는다.
4. **라벨–값 거리 과다 및 게슈탈트 근접성 위반(심각도: 상)**
   - [oso_opatrol.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_opatrol.png)의 `순찰 반경`(x=520) ↔ 입력칸(x=860) 간격 255단위(371px), [oso_training.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_training.png)의 `최소 레벨`(x=60) ↔ 입력칸(x=440), [oso_config.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_config.png)의 14줄 표 등 라벨과 값이 지나치게 멀어 시선 추적이 끊긴다.
5. **파괴적·고위험 액션의 시각적·공간적 미분리(심각도: 상)**
   - `해산`, `모두 기본값`, `인출 전액`, 팝업 `확인`/`취소`가 일반 이동·조회 버튼과 동일한 외형으로 인접 배치되어 오조작 위험이 크다.
6. **화면 간 공통 패턴 불일치(심각도: 중)**
   - 유지비 정지 경고 위치가 화면마다 다르고(본부 `60, 425` 색 미적용 / 재정 `60, 470` 붉은색 / 시설 `560, 600` 붉은색 / 훈련 `500, 640` 붉은색 / 기사단 순찰대 `60, 577` 붉은색+행간 압축), 페이지 이동 버튼(`이전`/`다음`) 좌표·너비와 자동 기능 토글 위치도 화면마다 제각각이다.

---

### 1.2 OSO 공통 디자인 토큰 (`1000×750` 기준)

| 카테고리 | 토큰명 | 권장 값 (`1000×750`) | PNG 환산 (`1456×764`) | 적용 규칙 및 근거 |
| --- | --- | --- | --- | --- |
| **안전 그리드** | `MARGIN_X` | 좌 `60`, 우 `940` (폭 `880`) | `87px` ~ `1369px` | 모든 본문·버튼·카드 정렬 기준. 목록 `l`만 `50..950` 허용 |
| **수직 구역** | `ZONE_HEADER` | 제목 `y=695`, KPI `y=645`, 구분선 `y=624` | 상단 `0~140px` | 전 화면 동일 헤더 구조(수치 설정은 제목 `708`, 소제목 `674`) |
| **수직 구역** | `ZONE_FOOTER` | 구분선 `y=80`, 버튼 `y=22` | 하단 `682~764px` | `native_exchange.png` 하단 바 대응. 전역 이동(`본부로`/`완료`) 고정 |
| **글자 크기** | `FONT_TITLE` | `1000` (`TF_CENTER \| TF_OUTLINE`) | 약 `22px` | 화면 제목 전용 |
| **글자 크기** | `FONT_BODY` | `1000` (기본) | 약 `19px` | 본문·라벨·목록·KPI·버튼 텍스트 기본값 |
| **글자 크기** | `FONT_NOTE` | `900` (최소 하한) | 약 `17px` | 하단 안내·각주 전용. **`800` 이하 사용 금지** (한글 뭉개짐 방지) |
| **버튼 S (소형)** | `BTN_S` | 한글 `w=105~120`, 숫자 프리셋 `w=72`, **`h=36`** | `153~175px × 37px` | `tbutton` 최소 너비 `100`(숫자 1~2자리만 `72`). `TB_H: 34→36` |
| **버튼 M (중형)** | `BTN_M` | `w=136~170`, **`h=40~42`** | `198~248px × 41~43px` | 본부 대분류(136×40), 필터(140×36), 탭/대상(170×42) |
| **버튼 L (대형)** | `BTN_L` | `w=185~220`, **`h=44~46`** | `269~320px × 45~47px` | 하단 실행/본부로/완료, 설정 하위 이동, 팝업 확인/취소(210×46) |
| **목록 줄** | `ROW_S` / `ROW_L` | `s: w=385, h=32~34` / `l: w=900, h=34` | `561px` / `1310px` | `ROW_WIDTHS['s'] 355→385`로 장식 겹침 제거. 피치 `42`(시설 12줄 `38`) |
| **입력칸** | `INPUT_NUM` | `number_box`: 고정 폭(`~66`), `y` 기준 | 약 `96px × 27px` | 최대 `9999` 이하. 동일 열 배치 시 좌측 X를 `INPUT_TXT`와 일치 |
| **입력칸** | `INPUT_TXT` | `simple_text_box`: `w=110~135`, **`y_scale=1000`**, `y+1` | `160~197px × 27px` | 기존 `y_scale=900, y+3` 폐기. 4~5자리 `110`, 7~8자리 `135` |
| **라벨–값 간격** | `GAP_LV` | 인라인 폼 `20~35`, 2열 표 `40` + 행 배경띠 | `29~51px` | 그룹 간 간격(`45~60`)이 라벨–값 간격(`20~35`)보다 항상 넓어야 함 |
| **버튼 간격** | `GAP_BTN` | 같은 그룹 `12~16`, 다른 그룹 `45~60` | `17~23px` / `65~87px` | 선택 그룹과 파괴적 액션은 최소 `50` 이상 분리 |
| **구분선** | `DIVIDER` | 수평 `880×2`, 수직 `2×38`, 색 `0x6E553A` | `1281×2px` | `mesh_white_plane`(또는 전용 메시 `oso_divider_h`) |
| **색상** | `COL_TEXT` | `0x1A120B` (기본 검정/짙은 갈색) | — | 양피지 대비 확보 |
| **색상** | `COL_SELECT` | `0xAA2200` (현재 규칙 유지) | — | 활성 탭·선택 버튼 |
| **색상** | `COL_ROW_SEL` | `0xFFF0C8` (현재 규칙 유지) | — | 눌린 목록 줄 텍스트 |
| **색상** | `COL_WARN` | `0xAA2200` (경고·정지·파괴적 액션) | — | 유지비 정지 문구, `해산`·`모두 기본값`·`공사 취소` 등 위험 버튼 |
| **색상** | `COL_MUTED` | `0x4E3D2C` (보조 세피아) | — | 안내 각주·비활성 사유 문구 |

> **공통 헬퍼 수정 핵심([oso_patch.py:2231-2234](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2231-L2234), [2282-2286](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2282-L2286))**:
> - `TB_H = 36` (`ROW_DY`와 별도), `tbutton` 기본 너비를 `w = w or max(100, 14 * visible_len(TEXT_OF[q]) + 44)` (단, 숫자 전용 `qty_*`는 `w = 72` 명시 전달).
> - `num()`의 `simple_text_box`를 `position_set_y 1 1000`, `*place(x, y + 1)`, 기본 `w = 115`로 통일.

---

## (2) 화면별 상세 리뷰 및 좌표·크기 수정 명세

### 0. 기준 화면: [before/native_exchange.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/native_exchange.png)
- **구조 분석**: 좌측 주둔군/포로 패널(`px_x: 20~465`, 나무 액자 + 어두운 가죽 내부 + 두루마리 헤더) · 중앙 조작 버튼(`올리기`/`내리기`/`대화`) · 우측 부대/포로 패널(`px_x: 985~1435`) · 하단 올리브 푸터 바(`px_y: 686~764`, `초기화`/`완료` + 우하단 어두운 나무 요약 카드).
- **OSO에 이식할 기준 원칙**:
  1. 목록과 요약 구역은 프레임·음영·구분선으로 명시적으로 구획한다.
  2. 하단 전역 버튼(`본부로`/`완료`)은 별도 푸터 바(`y = 0..78`) 위에 고정한다.
  3. 모든 버튼의 한글 글자가 줄어들지 않는 충분한 너비(`w >= 105`)를 유지한다.

---

### 1. 기사단 본부 — [before/oso_hq.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_hq.png) (`prsnt_oso_hq`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 정렬·여백 이탈 | `31~1425, 366~407` | 대분류 6개(`병력`~`군사 지휘`)가 `x=21..979`까지 뻗어 본문 마진(`60..940`)을 벗어나고 양쪽 검은 양피지 테두리에 바짝 붙음. 버튼 간격도 `14`단위로 좁음 |
| **상** | 정보 위계·색 누락 | `87~410, 315~336` | `hq_suspended`(유지비 부족 정지)가 본부 화면에서는 `0xAA2200` 붉은색 미적용([oso_patch.py:2695](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2695)) |
| **중** | 빈 공간·정보 위계 | `815~1370, 170~340` | 상단 요약의 우측 절반이 완전히 비어 있고, 요약·대분류·기능 버튼·하단 사이 구분선과 패널이 없어 평면적임 |
| **중** | 버튼 배치·축소 | `102~1354, 492~536` | 기능 버튼이 기본 크기(`~145×42`) 고정이라 `관리인 순찰대`/`기사단 순찰대`(7자)가 좁아지고, 2개짜리 분류(`재정`·`순찰`)는 좌측에 치우쳐 우측이 텅 빔 |
| **하** | 문구 오류·불일치 | `87~690, 185~305` | `기사 불사조 기사, 하사관 불사조 잿불단원`에 콜론 누락(`기사` 반복 가독성 저하), `관리인 순찰대 1/3개`도 다른 줄(`건설:`, `시설 상태:`)과 달리 콜론 없음 |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 상단 헤더 카드 & 구분선 | 없음 | 카드 `(50, 592, 900, 82)`, 구분선 `(60, 584, 880, 2)` | 기사단장·자금·주둔군 KPI를 본문 요약과 시각적으로 분리 |
| `hq_title` | `(500, 690)` ([oso_patch.py:2682](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2682)) | `(500, 696)` | 상단 카드 여백 확보 |
| `hq_head` / `hq_funds` / `hq_garrison` | `(60, 640)` / `(60, 605)` / `(560, 605)` ([2683-2686](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2683-L2686)) | `(70, 644)` / `(70, 606)` / `(560, 606)` | 헤더 카드 내부 패딩 정렬 |
| 요약 5줄 (2열 카드화) | 전부 `x=60`, `y=545, 515, 485, 455, 425` ([2687-2695](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2687-L2695)) | 좌열 `x=70`: `hq_troops(538)`, `hq_convert(504)`, `hq_build(470)` / 우열 `x=560`: `hq_patrol(538)`, `hq_ok/hq_suspended(504)` (`hq_suspended` 색 `0xAA2200`) | 우측 빈 공간 해소, 정지 경고 붉은색 통일, 세로 높이 절감 |
| 문구 `hq_troops` / `hq_patrol` | `'기사 {s2}, 하사관 {s3}'` / `'관리인 순찰대 {reg1}/{reg2}개'` ([244, 247](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L244-L247)) | `'기사: {s2} / 하사관: {s3}'` / `'관리인 순찰대: {reg1}/{reg2}개'` | 콜론 표기 통일 및 `기사 불사조 기사` 반복 어색함 제거 |
| 대분류 6개 (`hqb`) | `size=(148, 40)`, `x=95+162*c, y=350` ([2702-2706](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2702-L2706)) | `size=(136, 40)`, `x=128, 277, 426, 574, 723, 872`, `y=375` | `x=60..940` 안전 그리드 완벽 정렬, 외곽 테두리 침범 제거 |
| 하위 기능 패널 & `hq_cat` | `hq_cat (60, 300)`, 패널 없음 ([2708](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2708)) | 패널 `(50, 175, 900, 160)`, `hq_cat (70, 302)` 색 `0x4E3D2C` | 대분류와 하위 기능의 종속 관계 시각화 |
| 기능 버튼 (`f_{key}`) | 기본 크기(`~145×42`), `x=140+240*j, y=225` ([2710](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2710)) | `size=(190, 44)`, `x=175+216*j` (`175, 391, 607, 823`), `y=220` | 7글자 버튼(`기사단 순찰대`) 글자 축소 방지 및 패널 내 균등 정렬 |
| `hq_status` / 푸터 바 / `hq_back` | `(500, 140)` / 없음 / `(500, 24)` ([2712-2713](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2712-L2713)) | `(500, 112)` 색 `0x4E3D2C` / 푸터 구분선 `(60, 80, 880, 2)` / `size=(190, 44)`, `(500, 22)` | 하단 여백 균형 확보 및 푸터 일관성 확보 |

---

### 2. 기사단 요새 설정 — [before/oso_settings.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_settings.png) (`prsnt_oso_settings`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 작은 글자 | `364~1190, 238~284` | 설명 두 줄(`set_note`, `set_note2`)에 `overlay_set_size(800, 800)`이 적용되어 한글 획이 얇고 흐릿함([oso_patch.py:2741-2742](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2741-L2742)) |
| **상** | 빈 공간·정보 위계 | `100~1350, 440~695` | 화면 중앙~하단 60%가 빈 양피지이며, 체크박스와 하위 설정 이동 버튼 사이에 구획선/카드 프레임이 없음 |
| **중** | 버튼 크기 불균형 | `625~830, 315~430` | `수치 설정`(5자)과 OMCS가 추가한 `군사 지휘 설정`(8자)이 기본 `game_button` 폭이라 `군사 지휘 설정` 글자가 눈에 띄게 작아짐 |
| **하** | 체크박스 간격 | `364~425, 175~198` | 체크박스(`x=250`)와 라벨(`x=290`) 간격이 `40`단위(체크박스 폭 제외 ~22단위)로 다소 느슨함 |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 중앙 설정 카드 & 구분선 | 없음 | 카드 `(130, 210, 740, 410)`, 내부 구분선 `(160, 425, 680, 2)` | 광활한 빈 공간 정리 및 켜기 옵션/세부 설정 구획 분리 |
| 체크박스 (`slot 30`) & `set_on` | `(250, 560)` / `(290, 555)` ([oso_patch.py:2738-2740](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2738-L2740)) | `(180, 560)` / `(212, 556)` | 좌측 패딩 정렬 및 체크박스–라벨 밀착 개선 |
| `set_note` / `set_note2` | `(250, 500)` / `(250, 470)`, `size=(800, 800)` ([2741-2742](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2741-L2742)) | `(180, 504)` / `(180, 468)`, **`size=(920, 920)`**, 색 `0x4E3D2C` | `800` 축소 글자 판독성 저하 해소, 카드 폭 안에 여유 있게 수용 |
| `set_cfg` (`수치 설정`) | `(500, 400)`, 기본 크기 ([2743](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2743)) | `size=(230, 44)`, `(500, 345)` *(OMCS 버튼도 동일 폭 `230×44`, `y=280` 권장)* | 8글자 버튼까지 동일 폰트 크기 유지, 카드 중앙 수직 균형 |
| 푸터 구분선 & `set_done` (`완료`) | 없음 / `(500, 24)` ([2744](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2744)) | 구분선 `(60, 80, 880, 2)` / `size=(190, 44)`, `(500, 22)` | 전 화면 푸터 토큰 통일 |

---

### 3. 기사단 요새 수치 설정 — [before/oso_config.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_config.png) (`prsnt_oso_config`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 입력칸 정렬·높이 불일치 | `655~815, 112~586` | `number_box`(x=470)와 `simple_text_box`(x=450, w=100, `y_scale=900`)의 좌측 끝이 `20`단위 어긋나 열이 지그재그로 깨짐. `simple_text_box` 우측 끝(`550`)이 `현재 ...`(`560`)에 `10`단위(14px)로 바짝 붙음([oso_patch.py:650-651](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L650-L651)) |
| **상** | 겹침 임박 | `230~1220, 625~665` | `cfg_note`(`y=115`)가 아래 버튼 줄(`y=70`, 상단 `~112`)과 불과 **3단위(3px)** 간격으로 사실상 붙어 있음([oso_patch.py:653-656](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L653-L656)) |
| **상** | 오조작 위험 | `440~1355, 652~694` | `다음 쪽`(x=370)과 모든 세이브 공용 파일을 덮어쓰는 `이 쪽 기본값`(620)·`모두 기본값`(860)이 같은 줄에 동일 스타일로 배치됨. 1쪽에서 `이전 쪽`이 사라져 좌측이 비대칭 |
| **중** | 라벨–값 거리·행 추적 | `87~700, 112~586` | 짧은 라벨(`보석 1개 = 기사 n명`)과 입력칸 사이가 `210`단위(305px) 벌어져 14줄을 가로로 훑을 때 줄 착시 발생 |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| `cfg_title` / `cfg_page` | `(500, 700)` / `(500, 660)` ([oso_patch.py:645, 647](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L645-L647)) | `(500, 710)` / `(500, 676)` + 구분선 `(60, 658, 880, 2)` | 상단 10단위 올려 14줄 + 안내문 + 하단 2단 버튼 여유 확보 |
| 14줄 행 배경띠(Zebra) | 없음 | 짝수 줄(`j % 2 == 0`) `(50, y - 3, 900, 32)` 반투명 띠 | 14줄 좌측 라벨→중앙 입력칸→우측 범위 간 시선 추적력 대폭 향상 |
| 14줄 Y 피치 및 라벨 | `y = 615 - 34 * j`, 라벨 `(60, y)` ([649-650](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L649-L650)) | `y = 626 - 33 * j` (`626..197`), 라벨 `(60, y)` | 마지막 줄(`197`)과 하단 안내문 사이 `47`단위 여유 확보 |
| 입력칸 (`num`) | `x = 470` (`hi<10000`) / `450` (`hi>=10000`), `w=100, y_scale=900` ([650, 2285](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L650)) | **모두 `x = 435` 통일**, `simple_text_box`는 `w=120, y_scale=1000, y+1` | 좌측 수직선 완벽 정렬 및 `simple_text_box` 높이·글자 크기 정상화 |
| `cfg_range` (`현재 ...`) | `(560, y)` ([651](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L651)) | `(575, y)`, `size=(940, 940)` | `435+120=555` 대비 `20`단위 여백 확보, 긴 범위(`0~10000000`) 우측 여유 확보 |
| `cfg_note` | `(500, 115)` ([656](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L656)) | `(500, 146)`, `size=(920, 920)`, 색 `0x4E3D2C` | 버튼 상단(`116`)과 `30`단위 이격하여 근접 겹침 완전 해소 |
| 하단 조작 줄 (`이전`/`다음`/`기본값`) | `(130, 70)`, `(370, 70)`, `(620, 70)`, `(860, 70)` ([653-655](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L653-L655)) | `size=(155, 38)`: `이전 쪽(140, 78)`, `다음 쪽(310, 78)` / `이 쪽 기본값(675, 78)`, `모두 기본값(855, 78)` (**`모두 기본값` 글자색 `0xAA2200`**) | 탐색(좌)과 위험 초기화(우) 사이 `210`단위 공간 분리 + 위험 색 강조 |
| `set_done` (`완료`) | `(500, 24)` ([656](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L656)) | `size=(190, 42)`, `(500, 20)` | 위 버튼 줄(`y=78`)과 `16`단위 명확한 단차 확보 |

---

### 4. 시설 — [before/oso_facility.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_facility.png) (`prsnt_oso_facility`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 잘림·장식 침범 | `87~604, 263~678` | 좌측 시설 12줄(`ROW_WIDTHS['s']=355`)에서 `기사단 학교: 0등급 미건설 (최대 3)`, `지휘관 숙소: 0등급 미건설 (최대 3)` 문구가 양 끝 매듭 장식에 닿아 좌우 패딩 0([oso_meshes.py:15](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_meshes.py#L15), [oso_patch.py:299](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L299)) |
| **상** | 하단 침범·오배치 | `87~604, 643~678` | 시설이 12개로 늘면서 12번째 줄(`y=88`)이 하단 버튼 영역(`건설 (250, 24)`) 바로 위 18단위까지 내려옴. 게다가 `건설` 버튼이 우측 상세 패널이 아닌 좌측 목록 아래에 동떨어져 배치됨([oso_patch.py:1971, 1986](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1971-L1986)) |
| **중** | 정보 위계·공백 | `640~1350, 170~680` | 우측 상세 영역에 카드 테두리가 없고, 최대 등급 시설 선택 시 `y=490`과 `y=365` 사이에 125단위 공백이 뚫림([oso_patch.py:1974-1985](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1974-L1985)) |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 상단 헤더·공사 상태 구분선 | `fc_upkeep (560, 640)`, `fc_idle (60, 600)`, `fc_susp (560, 600)` ([oso_patch.py:1961-1965](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1961-L1965)) | `fc_upkeep (540, 642)`, `fc_idle/fc_building (60, 606)`, `fc_susp (540, 606)` + 구분선 `(60, 592, 880, 2)` | 상단 상태 영역과 본문 2열 영역 구분 |
| 시설 줄 메시 (`oso_row_s`) | `ROW_WIDTHS['s'] = 355`, `ROW_H = 34` ([oso_meshes.py:15-16](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_meshes.py#L15-L16)) | **`ROW_WIDTHS['s'] = 385`**, `ROW_X['s'] = 55` (`55..440`), 행 피치 **`38`** (`y = 556 - 38 * (i - 1)`, 12번째 줄 `y = 138`) | 양 끝 장식 침범 제거 + 12줄 전체가 `y=136` 위에서 끝나 하단 푸터(`y=80`)와 `56`단위 확보 |
| 문구 `fc_row` | `'{s1}: {reg1}등급 {s2} (최대 {reg2})'` ([oso_patch.py:299](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L299)) | `'{s1}: {reg1}/{reg2}등급 ({s2})'` | 4~5글자 단축으로 `기사단 학교`·`지휘관 숙소`도 넉넉한 좌우 여백 확보 |
| 우측 상세 카드 패널 | 없음 | 카드 `(465, 130, 480, 444)` + 제목 아래 구분선 `(485, 514, 440, 2)` | 상세 정보 응집 및 선택 시설 집중도 향상 |
| 상세 텍스트 7줄 | `x=440`, `y=555, 520, 490, 460, 430, 400, 365` ([1974-1985](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1974-L1985)) | `x=485`, `fc_sel(530)`, `fc_now(480)`, `fc_next(444)`, `fc_cost(402)`, `fc_upkeep_add(368)`, `fc_req(332)`, `fc_why_*(265)` (`fc_why_*` 색 `0xAA2200`) | 우측 카드 내부 정렬 및 사유 문구를 하단 액션 자리로 고정 |
| `fc_build` / `fc_cancel` | `(250, 24)` / `(500, 24)` ([1986-1987](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1986-L1987)) | 카드 내부 `size=(185, 44)`: `fc_build (585, 155)`, `fc_cancel (795, 155)` (**`fc_cancel` 글자색 `0xAA2200`**) | 상세 정보 바로 아래에 건설/취소 버튼 배치(시선 이동 최소화), 좌측 목록과 충돌 제거 |
| 푸터 구분선 & `to_hq` | `(750, 24)` ([1988](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1988)) | 구분선 `(60, 80, 880, 2)`, `size=(190, 44)`, `(500, 22)` | 전역 이동 버튼 중앙 고정 |

---

### 5. 재정 — [before/oso_finance.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_finance.png) (`prsnt_oso_finance`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 오조작 위험·버튼 간격 | `262~1210, 332~415` | `입금`(y=395)과 `인출`(y=350) 버튼 줄 사이 수직 간격이 불과 `11`단위(11px)이고, 위험도 높은 `전액` 버튼이 `1,000,000` 오른쪽 `10`단위(14px)에 동일 스타일로 붙어 있음([oso_patch.py:2386-2389](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2386-L2389)) |
| **상** | 빈 공간·정보 위계 | `87~1360, 178~695` | 5줄 요약이 장부/시설 유지비/상태/순찰대 운영비 순으로 뒤섞여 평면 나열되었고, `y=346` 아래 `280px`(화면 37%)가 완전히 비어 있음([oso_patch.py:2380-2385](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2380-L2385)) |
| **하** | 라벨–버튼 거리 | `87~262, 332~415` | `입금`/`인출`(x=60)과 첫 버튼(`x=180`) 사이 `75`단위 공백이 길고, `전액` 폭(`90`)만 나머지(`130`)보다 좁음 |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 상단 자산 카드 & 구분선 | `hq_funds (60, 640)`, `fn_gold (560, 640)` ([oso_patch.py:2229, 2378](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2378)) | 카드 `(50, 622, 900, 52)` 안에 `(70, 638)` / `(560, 638)` | 두 핵심 잔액을 대등한 헤더 KPI로 강조 |
| 장부 & 고정비 카드 | `y=560, 530, 500, 470, 440` 평면 ([2380-2385](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2380-L2385)) | 카드 `(50, 390, 900, 210)`: 장부 `fn_week (70, 560)`, `fn_last (70, 528)` / 내부 구분선 `(70, 510, 860, 2)` / 유지비 `fn_upkeep (70, 478)`, `fn_op (70, 446)`, `fn_ok/fn_susp (70, 412)` | 관련 정보 재그룹화(시설 유지비+순찰대 운영비를 나란히, 상태는 맨 아래로) |
| 입출금 패널 | 없음 | 카드 `(50, 175, 900, 195)` | 하단 빈 공간 균형 확보 및 조작부 구획화 |
| 입금 줄 (`fn_in`, `amt_*`, `fn_all`) | `y=395`, `amt 180+140*i (w=130)`, `all 740 (w=90)` ([2386-2387](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2386-L2387)) | `y=305`: `fn_in (70, 305)`, `amt_*` `w=135, h=38` at `x=150, 297, 444, 591` / 수직선 `(744, 298, 2, 42)` / `fn_all` `w=120, h=38` at `x=765` | 라벨 밀착, `전액` 공간 분리 및 폭 확대 |
| 인출 줄 (`fn_out`, `amt_*`, `fn_all`) | `y=350`, 동일 X ([2388-2389](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2388-L2389)) | `y=235`: `fn_out (70, 235)`, `amt_*` `w=135, h=38` at `x=150, 297, 444, 591` / 수직선 `(744, 228, 2, 42)` / `fn_all` `w=120, h=38` at `x=765` (**글자색 `0xAA2200`**) | 입금–인출 간 수직 간격 `11→32`단위(3배 확대) + `인출 전액` 위험 색 표시 |
| 푸터 구분선 & `to_hq` | `(500, 24)` ([2390](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2390)) | 구분선 `(60, 80, 880, 2)`, `size=(190, 44)`, `(500, 22)` | 푸터 표준화 |

---

### 6. 주둔군 — [before/oso_garrison.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_garrison.png) (`prsnt_oso_garrison`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 작은 글자·버튼 불균일 | `87~175, 168~203` & `233~745, 626~661` | 필터 `전체`(w=60)와 정렬 `레벨순`/`인원순`/`병과순`(w=72)이 극도로 작게 축소됨. 필터 간격도 `110`·`50`·`38`으로 들쭉날쭉함([oso_patch.py:977, 1006](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L977-L1006)) |
| **상** | 작은 글자·비대칭 | `524~960, 530~565` | 쪽 이동 `이전`(360, w=60)·`다음`(600, w=60)과 해산용 `전부`/`해산`(w=60)이 모두 축소 버튼이며, `이전`(360..420)과 `다음`(600..660)이 `1/1쪽`(500) 기준 좌우 비대칭([oso_patch.py:999-1005](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L999-L1005)) |
| **중** | 정렬 불일치·정보 위계 | `87~1380, 220~565` | 헤더 `병종 / 인원(부상) / 레벨 / 1명 주급`(좌측 정렬 `x=60`)과 아래 목록 줄 텍스트(가운데 정렬 `x=500`)가 따로 놂. 6줄 컨테이너 테두리가 없어 4줄만 있을 때 `1/1쪽`이 허공에 뜸 |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 상단 헤더 구분선 | 없음 ([oso_patch.py:974-976](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L974-L976)) | `(60, 590, 880, 2)` (`gs_free/paid`는 `y=602`) | 자금·주둔군·임금 안내를 필터/목록과 구분 |
| 필터 버튼 4개 (`gs_f0~3`) | `x=60+170*i, y=555`, `w=60~132` ([977](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L977)) | **균일 `w=145, h=36`**, `x=60, 220, 380, 540`, `y=550` | `전체` 글자 크기 정상화, 간격 `15`단위 완전 균등화 |
| `gs_head` & 목록 컨테이너 | `gs_head (60, 515)`, 컨테이너 없음 ([978](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L978)) | 컨테이너 `(46, 240, 908, 286)`, `gs_head (500, 506, TF_CENTER)` 색 `0x4E3D2C` | 아래 중앙 정렬 목록 줄과 수직 축 일치 + 빈 줄 공간 시각적 안정화 |
| 병종 줄 6개 (`gs_row`) | `y = 477 - 42 * r` ([992-994](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L992-L994)) | `y = 472 - 42 * r` (`472..262`) | 컨테이너 내부 상하 패딩 확보 |
| 쪽 이동 (`gs_prev`/`gs_page`/`gs_next`) | `(360, 203)` / `(500, 203)` / `(600, 203)`, `w=60` ([999-1001](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L999-L1001)) | `prev w=105, h=36` at `(340, 202)` / `page (500, 205)` / `next w=105, h=36` at `(555, 202)` | `500` 기준 완전 대칭(`445`↔`500`↔`555`), 한글 축소 제거 |
| 해산 줄 (`gs_sel`, 단위 4, `gs_dismiss`) | `(60, 158)`, `500+70*i`, `(820, 158)` ([1002-1005](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1002-L1005)) | 구분선 `(60, 188, 880, 2)`, `gs_sel/hint (60, 152)`, 숫자 `1·5·10` `w=72, h=36` at `450, 532, 614`, `전부` `w=96, h=36` at `696`, `해산` `w=110, h=36` at `825` (**`해산` 글자색 `0xAA2200`**) | `전부`/`해산` 가독성 확보 + 파괴적 액션 색/거리 분리 |
| 정렬 줄 (`gs_sort`, `gs_sort0~2`) | `(60, 105)`, `160/300/440` (`w=72`) ([1006](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1006)) | `gs_sort (60, 102)`, `w=115, h=36` at `x=145, 275, 405`, `y=102` | 정렬 3버튼 글자 정상화 및 `15`단위 균등 간격 |
| 푸터 구분선 & 하단 2버튼 | `(370, 24)` / `(630, 24)` ([1007](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1007)) | 구분선 `(60, 80, 880, 2)`, `size=(190, 44)` at `(360, 22)` / `(640, 22)` | 푸터 표준화 |

---

### 7. 기사단 순찰대 — [before/oso_opatrol.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_opatrol.png) (`prsnt_oso_orderpatrol`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 라벨–값 거리 과다(근접성 위반) | `87~1345, 368~398` | `순찰 반경`(x=520)이 자기 입력칸(`x=860`, 거리 `255`단위=371px!)보다 왼쪽 `복귀 기준`의 `50` 입력칸(`x=486`, 거리 `34`단위)에 훨씬 가까워 보임([oso_patch.py:1844-1845](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1844-L1845)) |
| **상** | 버튼 크기·글자 불균일 | `291~1250, 405~441` | 임무 5버튼 중 `순찰`(w=60)·`원정`(w=60)은 극소 축소, `세력 추적`·`영지 방어`(96)·`약탈군 추적`(108)은 제각각. 우측 `인원 선택`(96)과 `바꾸기`(72)도 폭·글자 크기 불일치([oso_patch.py:1843, 1848, 1854](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1843-L1854)) |
| **상** | 정지 시 행간 압착 | (정지 조건 분기) | 유지비 정지 시 `op_susp`를 `y=577`에 끼워 넣으며 3줄 피치를 `36`으로 줄여 줄 사이 간격이 `2`단위(2px)로 압착됨([oso_patch.py:1813](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1813)) |
| **중** | 오조작 위험·정보 위계 | `655~1250, 695~742` | `편성` 조건 미달 시 `해산`(520, 24)이 일반 버튼 색으로 중앙에 노출됨. 상단 3줄 / 설정 / 하단 병종 미리보기 사이에 구분선이 없음 |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| `op_susp` (유지비 정지 경고) | `(60, 577)` + 3줄 피치 `36` 압축 ([oso_patch.py:1813](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1813)) | **`(480, 640)`** 붉은색 (헤더 우측 고정), 3줄은 항상 `y=560`, 피치 `42` 유지 | 정지 시 행간 압착 버그 완전 제거, 시설 화면과 경고 위치 통일 |
| 설정 카드 패널 & `op_sel` | `op_sel (60, 432)`, 패널 없음 ([1840](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1840)) | 카드 `(50, 96, 900, 354)`, `op_sel (70, 424)` + 내부 구분선 `(70, 412, 860, 2)` | 선택 순찰대 설정 영역 명확히 구획 |
| 기본 인원 줄 & `op_roster` | `(60, 398)` / `op_roster (620, 398)` (`w=96`) ([1842-1843](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1842-L1843)) | `(70, 386)` / `op_roster w=125, h=36` at `(620, 386)` | 우측 액션 버튼 열(`x=620`) 크기 통일 |
| `op_ret` & `op_radius` 입력칸 | `ret (60, 362)`→box `(420, 362)` / `radius (520, 362)`→box `(860, 362)` ([1844-1845](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1844-L1845)) | `ret (70, 346)`→box **`(325, 346)`** / `radius (495, 346)`→box **`(620, 346)`** | 라벨–값 거리 `255→35`단위로 단축, `620` 열 정렬, 근접성 오류 해결 |
| 임무 5버튼 (`op_m0~4`) | `x=200+150*m, y=324`, `w=60~108` ([1846-1848](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1846-L1848)) | `op_mission (70, 304)`, **5개 균일 `w=136, h=36`**, `x=175, 323, 471, 619, 767`, `y=304` | `순찰`·`원정` 축소 해소, `12`단위 균일 간격 |
| 거점/원정/추적 세력 줄 | `y=284, 246`, `op_next (620, y)` (`w=72`), `xdays` box `(420, 246)` ([1852-1856](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1852-L1856)) | `y=262, 224`: `op_next` 모두 **`w=125, h=36` at `(620, y)`**, `op_xdays` box **`(325, 224)`** | `인원 선택`·`순찰 반경`·`바꾸기`가 모두 `x=620` 수직선, 숫자 상자는 `x=325` 수직선 일치 |
| `op_note`, `op_wage`, 병종 6칸 | `note(208)`, `wage(174)`, `entry(140/112)`, `more(84)` ([1857-1867](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1857-L1867)) | 구분선 `(70, 206, 860, 2)`, `op_note (70, 184)` (`size=920`, 색 `0x4E3D2C`), `op_entry` `70+290*(i%3), 152-26*(i//3)`, `op_more (70, 102)` (`op_wage`는 우측 상단 `(480, 640)` 또는 `(70, 184)` 대체) | `op_more`와 하단 버튼(`y=66`) 충돌 여유 `16→36`단위 확보 |
| 하단 3버튼 & 푸터 구분선 | `form/back(250, 24)`, `disband(520, 24)`, `to_hq(790, 24)` ([1868-1871](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1868-L1871)) | 구분선 `(60, 80, 880, 2)`, `size=(195, 44)`: `(220, 22)`, `(500, 22)` (**`op_disband` 글자색 `0xAA2200`**), `(780, 22)` | 좌우 대칭(`220/500/780`) 및 `해산` 위험 표시 |

---

### 8. 관리인 순찰대 — [before/oso_patrol.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_patrol.png) (`prsnt_oso_patrol`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 작은 글자 | `1106~1340, 185~220` | `귀환`(w=60), `해산`(w=60) 두 버튼의 한글이 매우 작고, 왼쪽 순찰대 설명 텍스트와 `260px` 이상 떨어져 있음([oso_patch.py:1441-1442](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1441-L1442)) |
| **상** | 빈 공간·정보 위계 | `87~1360, 250~695` | 최대 3줄뿐인 목록이 테두리 없이 맨 양피지에 떠 있고, 안내문(`y=340`) 아래가 275px 빈 공백임 |
| **중** | 긴 한 줄·오조작 위험 | `87~1315, 395~420` | `pt_note`가 1줄로 900단위 가까이 길게 늘어져 읽기 어렵고, `해산`(병력 즉시 소멸)이 `귀환`과 동일 색상임([oso_patch.py:378, 1442-1443](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1442-L1443)) |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 헤더 구분선 & `pt_count` | `pt_count (60, 590)` ([oso_patch.py:1428](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1428)) | `pt_count (60, 602)` + 구분선 `(60, 586, 880, 2)` | 헤더 영역 정리 |
| 순찰대 행 카드 3개 | 없음, `y = 540 - 60 * k` ([1432, 1440](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1432-L1440)) | 행 카드 `(50, y - 14, 900, 54)` (`y = 528 - 68 * k`), `pt_row (70, y)` | 좌측 텍스트와 우측 `귀환`/`해산`을 하나의 시각적 행으로 결속 |
| `pt_return` / `pt_disband` | `(760, y)` / `(860, y)`, `w=60` ([1441-1442](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1441-L1442)) | **`w=105, h=36`**: `pt_return (705, y)`, `pt_disband (825, y)` (**`pt_disband` 글자색 `0xAA2200`**) | 2글자 축소 해소 + 즉시 해산 위험 색 구분 |
| `pt_note` 안내 박스 & 문구 | `(60, 340)` 1줄 ([378, 1443](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1443)) | 안내 카드 `(50, 118, 900, 84)`, `(70, 166)` `size=(940, 940)` 색 `0x4E3D2C`, 문구에 `^` 줄바꿈 추가(`'귀환: 요새로 돌아와 해산합니다. / 해산: 바로 해산합니다.^어느 쪽이든 포로는 요새로 넘어가고, 병력은 사라집니다.'`) | 2줄 분리로 가독성 개선 + 하단 배치로 중간 허공 제거 |
| 푸터 구분선 & `to_hq` | `(500, 24)` ([1443](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1443)) | 구분선 `(60, 80, 880, 2)`, `size=(190, 44)`, `(500, 22)` | 푸터 표준화 |

---

### 9. 승급소 — [before/oso_promote.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_promote.png) (`prsnt_oso_promote`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 입력칸 축소·버튼 축소 | `189~1018, 400~440` | 수량 `simple_text_box`(`y_scale=900`) 내부 `1`이 극소 표시되고, 프리셋 `1`까지 `60`단위 공백이 큼. `최대`(w=60) 글자가 심하게 축소됨([oso_patch.py:2111-2112](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2111-L2112)) |
| **상** | 버튼 불균일·간격 과다 | `87~454, 353~390` | 지불 방식 `보석 우선`(w=96)과 `명성만`(w=72)이 서로 크기가 다르고 `84`단위(122px)나 떨어져 있음([oso_patch.py:2148-2149](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2148-L2149)) |
| **상** | 탭–대상 그룹 혼동 | `115~1355, 122~165` | 탭(`변환`/`원본 계열 승급`)과 대상(`부대`/`주둔군`) 4버튼이 한 줄에 구분 없이 나열되어 붉은 선택 버튼이 2개 동시에 뜨고, `원본 계열 승급`(8자) 글자가 작아짐([oso_patch.py:2128-2129](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2128-L2129)) |
| **중** | 하단 공백·원본계열 8줄 밀집 | `87~1360, 475~695` | 변환 탭 하단 220px 공백, 반면 원본 계열 승급 탭(최대 8줄)에서는 마지막 줄(`y=206`)과 수량 줄(`y=158`)이 빠듯함([oso_patch.py:2160-2165](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2160-L2165)) |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 상단 헤더 KPI & 구분선 | `funds(60,640)`, `renown(420,640)`, `gems(720,640)` ([oso_patch.py:2125](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2125)) | `funds(60,644)`, `renown(430,644)`, `gems(725,644)` + 구분선 `(60, 628, 880, 2)` | 재화 3종 헤더 고정 |
| 탭 2개 & 대상 2개 | `(150,590)`, `(370,590)`, `(640,590)`, `(860,590)`, 기본 크기 ([2128-2129](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2128-L2129)) | **`size=(175, 40)`**: 탭 `(148, 578)`, `(338, 578)` / **수직선 `(500, 578, 2, 40)`** / 대상 `(662, 578)`, `(852, 578)` | 8글자 `원본 계열 승급` 축소 제거 + 탭과 대상 그룹 명확히 분리 |
| `pm_where_*` & 목록 줄 | `where(60, 545)`, 줄 `500 - 42 * i` ([2131, 2138, 2160](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2131-L2160)) | `where (60, 542)`, 변환 3줄 `502 - 42 * r` / 원본 계열 8줄 `504 - 40 * i` (`504..224`) | 8줄 모드에서 하단 수량 줄과의 여유 +18단위 추가 확보 |
| 지불 방식 (`pm_mode_gem/renown`) | `(60, 374, w=96)` / `(240, 374, w=72)` ([2148-2149](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2148-L2149)) | 조작 카드 `(50, 250, 900, 148)` 내부: **균일 `w=135, h=36`** at `(70, 346)` / `(220, 346)` | 두 방식 크기 통일, `15`단위 밀착으로 라디오 그룹 인지성 향상 |
| `qty_row` (`rc_qty`, `num`, 프리셋, `rc_max`) | `num(130, y, w=100, y_scale=900)`, `qty 290+70*i`, `max(640, w=60)` ([2110-2112](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2110-L2112)) | `rc_qty(70, y)`, `num(135, y, w=110, y_scale=1000, y+1)`, `1~50` `w=72, h=36` at `265, 345, 425, 505, 585`, `최대` **`w=105, h=36`** at `670` (변환 `y=298`, 원본계열 `y=166`) | 입력칸–버튼 간격 `60→20`단위 축소, 숫자 크기 정상화, `최대` 축소 제거 |
| 합계/계획 줄 (`pm_conv_plan`/`pm_line_total`) | 변환 `(60, 282)`, 원본계열 `(60, 116)` ([2144, 2152, 2165](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2144-L2165)) | 변환 `(70, 260)` (조작 카드 하단), 원본계열 `(70, 118)` | 조작 카드 내 결과 요약으로 정돈 |
| 푸터 구분선 & 하단 버튼 | `pm_go(250, 24)`, `pm_all(500, 24)`, `to_hq(750, 24)` ([2145, 2168, 2171](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2145-L2171)) | 구분선 `(60, 80, 880, 2)`, `size=(195, 44)`: `(230, 22)`, `(500, 22)`, `(770, 22)` | 푸터 표준화 및 3버튼 균형 |

---

### 10. 모집소 — [before/oso_recruit.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_recruit.png) (`prsnt_oso_recruit`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 입력칸 혼재·과밀 | `87~1354, 530~568` | 자동 보충 한 줄에 `simple_text_box`(좌·우, 높이 작음)와 `number_box`(중앙, 스핀 화살표, 높이 큼)가 뒤섞여 높낮이가 들쭉날쭉하고, 우측 끝이 `x=930`까지 꽉 참([oso_patch.py:2341-2343](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2341-L2343)) |
| **상** | 입력칸·버튼 축소 | `189~1018, 405~445` | 수동 모집 수량 `simple_text_box`(`y_scale=900`) 내부 `1`이 극소 표시, 프리셋까지 `60`단위 공백, `최대`(w=60) 한글 축소([oso_patch.py:2333-2335](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2333-L2335)) |
| **중** | 그룹 구분 미흡 | `115~1335, 130~175` | 상단 `기사`/`하사관`과 `부대로`/`주둔군으로`가 구분선 없이 같은 줄에 배치되어 붉은 버튼 2개가 혼재. `주둔군으로`(5자) 글자가 약간 축소됨([oso_patch.py:2322-2323](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2322-L2323)) |
| **중** | 정보 위계 부재 | `87~1250, 225~635` | 수동 모집 영역과 자동 보충(정책) 영역이 구분선 없이 이어져 있어 별개 기능임이 직관적으로 드러나지 않음 |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 상단 헤더 구분선 | 없음 ([oso_patch.py:2229, 2319](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2319)) | `(60, 626, 880, 2)` | 자금·주둔군 헤더 고정 |
| 병종 2개 & 배치 2개 | `(150,580)`, `(350,580)`, `(620,580)`, `(840,580)` ([2322-2323](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2322-L2323)) | **`size=(170, 40)`**: `(145, 576)`, `(330, 576)` / **수직선 `(500, 576, 2, 40)`** / `(670, 576)`, `(855, 576)` | 승급소와 완전 동일한 상단 2+2 토글 패턴 + `주둔군으로` 글자 크기 유지 |
| 병종 정보 5줄 | `x=60`, `y=515, 485, 455, 425, 395` ([2324-2331](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2324-L2331)) | 정보 카드 `(50, 384, 900, 170)` 내부 `x=70`, `y=524, 494, 464, 434, 404` | 모집 상세 정보 묶음화 |
| 수량 줄 & 합계 | `num(130, 330)`, `qty 290+70*i`, `max(640, w=60)`, `total(60, 280)` ([2333-2336](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2333-L2336)) | `rc_qty(70, 338)`, `num(135, 338, w=110, y_scale=1000, y+1)`, `1~50` `w=72, h=36` at `265, 345, 425, 505, 585`, `최대` `w=105, h=36` at `670`, `rc_total (70, 294)` | 승급소와 수량 바 완전 통일, 입력칸·`최대` 정상화 |
| 자동 보충 패널 (`ar_*`) | `head(60,235)`, toggle `(700,235)`, 3입력 `(265/550/815, 198)`, `state(60,158)`, `wage(60,123)` ([2340-2345](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2340-L2345)) | 패널 `(50, 102, 900, 174)` + 상단 구분선 `(60, 278, 880, 2)`: `ar_head (70, 244)`, toggle **`w=165, h=36` at `(765, 240)`** / 3입력 `y=198`: `ar_target(70)`+box`(235, w=95, y_scale=1000)`, `ar_day(365)`+box`(505)`, `ar_min(625)`+box`(755, w=135, y_scale=1000)` / `ar_state (70, 156)` / `ar_wage (70, 122)` 색 `0xAA2200` | 수동 모집과 자동 보충 명확히 분리, 3입력 높이 통일 및 그룹 간 여백 확보, 무료 임금 해제 경고 붉은색 강조 |
| 푸터 구분선 & 하단 버튼 | `rc_go(300, 24)`, `to_hq(700, 24)` ([2337, 2346](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2337-L2346)) | 구분선 `(60, 80, 880, 2)`, `size=(195, 44)`: `(350, 22)`, `(650, 22)` | 하단 2버튼 시선 폭 단축(주둔군과 통일) |

---

### 11. 보고서 — [before/oso_report.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_report.png) (`prsnt_oso_report`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 작은 글자·비대칭·맥락 단절 | `873~961, 620~655` | `다음`(w=60) 버튼 글자가 극소 축소되었고, 가운데 쪽 번호 없이 우측에 혼자 붕 떠 있음(`이전` 360..420 vs `다음` 600..660 비대칭)([oso_patch.py:1935-1936](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1935-L1936)) |
| **중** | 빈 공간·가독성 저하 | `500~1400, 130~600` | 15줄 로그가 장부 프레임·행 구분 없이 맨 양피지에 나열되어, 짧은 로그 시 우측 65%가 허전하고 연속 15줄을 눈으로 구분하기 피로함([oso_patch.py:1934](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1934)) |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 상단 헤더 & `rp_page` | `rp_page (560, 640)` ([oso_patch.py:1924](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1924)) | `rp_page (660, 642)` + 구분선 `(60, 626, 880, 2)` | 장부 우측 상단으로 시선 균형 |
| 로그 장부 패널 & 짝수 행띠 | 없음, 15줄 `y = 590 - 30 * r` ([1934](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1934)) | 패널 `(50, 148, 900, 466)`, 짝수 줄(`r % 2 == 0`) 행 배경띠 `(56, y - 3, 888, 28)`, 텍스트 `(72, 584 - 29 * r)` (`584..178`) | 15줄 가독성 극대화 및 우측 빈 공간 시각적 채움 |
| 쪽 이동 (`gs_prev`/`gs_page`/`gs_next`) | `prev(360,110)`, `next(600,110)` `w=60` ([1935-1936](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1935-L1936)) | `prev w=105, h=36` at `(340, 102)` / 기존 `qstr_oso_gs_page` 재사용 `(500, 105, TF_CENTER)` / `next w=105, h=36` at `(555, 102)` | 신규 문구 번호 추가 없이 중앙 쪽 표시 확보, 주둔군 화면과 완전 대칭·일치 |
| 푸터 구분선 & `to_hq` | `(500, 24)` ([1936](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1936)) | 구분선 `(60, 80, 880, 2)`, `size=(190, 44)`, `(500, 22)` | 푸터 표준화 |

---

### 12. 창고 — [before/oso_storage.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_storage.png) (`prsnt_oso_storage`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 버튼 너비 과대 계산 버그 | `757~1002, 165~295` | `sto_open`(`{reg1}쪽 열기`)의 `{reg1}` 길이가 그대로 계산되어 실제 5글자 버튼이 `w=168`(245px)로 과대 생성됨. 좌측 라벨(`60..280`)과 `240`단위(350px) 떨어져 연결성이 약함([oso_patch.py:342, 1305, 2232](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1305)) |
| **상** | 빈 공간 | `87~1360, 295~595` | 최대 10쪽을 1열로 예약해 3쪽 사용 시 화면 중앙 320px이 텅 비어 있음([oso_patch.py:1300-1306](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1300-L1306)) |
| **하** | 모호한 문구 | `335~545, 700~742` | 하단 좌측 버튼 `재고`만으로는 일괄 보관/판매 화면임이 불명확하고, `빈칸 0 / 96`은 `남은 칸` 의미가 직관적이지 않음([oso_patch.py:341, 346](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L341-L346)) |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 상단 헤더 구분선 & `sto_level` | `sto_level (60, 600)` ([oso_patch.py:1298-1299](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1298-L1299)) | `sto_level (60, 602)` + 구분선 `(60, 586, 880, 2)` | 상단 상태 영역 구분 |
| 창고 1~10쪽 2열 카드 배치 | 1열 `y=560-42*(k-1)`, `sto_row(60,y)`, `sto_open(520,y, w=168)` ([1300-1305](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1300-L1305)) | **2열 카드**: `k=1..5` 좌열 `bx=50`, `k=6..10` 우열 `bx=515`, `y = 526 - 62 * ((k-1) % 5)` (`526..278`), 카드 `(bx, y-12, 435, 50)`, `sto_row (bx+18, y)`, `sto_open` **`w=125, h=36`** at `(bx+292, y)` | 10쪽까지 5행 안에 여유 수용, 라벨–버튼 거리 `240→60`단위 단축, `w=168` 과대 버튼 수정 |
| 문구 `sto_row` / `sto_stock` | `'창고 {reg1}쪽: 빈칸 {reg2} / {reg3}'` / `'재고'` ([341, 346](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L341-L346)) | `'창고 {reg1}쪽  남은 칸 {reg2}/{reg3}'` / `'재고 정리·판매'` *(가운뎃점 미사용: `'재고 정리 / 판매'`)* | 의미 명확화(가운뎃점 글리프 제약 준수) |
| `sto_note` 안내 박스 | `(60, 130)` ([1306](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1306)) | 안내 카드 `(50, 118, 900, 66)`, `(70, 144)` `size=(940, 940)` 색 `0x4E3D2C` | 안내문 시인성 확보 및 하단 안정감 |
| 푸터 구분선 & 하단 2버튼 | `sto_stock(300, 24)`, `to_hq(700, 24)` ([1306](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1306)) | 구분선 `(60, 80, 880, 2)`, `size=(195, 44)`: `(350, 22)`, `(650, 22)` | 버튼 폭 확대(`재고 정리 / 판매` 수용) 및 주둔군/모집소와 하단 통일 |

---

### 13. 훈련 — [before/oso_training.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/oso_training.png) (`prsnt_oso_training`)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 작은 글자 | `349~960, 204~240` & `1106~1211, 535~570` | `전체`/`보병`/`기병`/`궁병`(w=60)과 `바꾸기`(w=72) 모두 한글이 극도로 축소됨([oso_patch.py:1255, 1265, 1269](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1255-L1269)) |
| **상** | 정보 구조 오류·빈 구멍 | `87~1215, 300~530` | 훈련 관련 항목인 `훈련 담당자`가 `자동 승급` 아래(`y=195`)로 밀려 있어, 학교 3등급 미만일 때 화면 한가운데에 **250px 빈 구멍**이 뚫림([oso_patch.py:1257-1269](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1257-L1269)) |
| **상** | 수직 밀착·라벨 거리 과다 | `87~735, 204~280` | `훈련 대상` 버튼 하단(`y=516`)과 `최소 레벨` 입력칸 상단(`y=508`) 사이가 불과 `8`단위(8px). `최소 레벨` 라벨(끝 `~280`)과 입력칸(`x=440`) 거리는 `160`단위(233px)([oso_patch.py:1253-1256](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1253-L1256)) |
| **중** | 정지 경고 우측 근접·입력칸 불일치 | (조건부 표시) | `tr_susp`(`500, 640`, 27자)가 우측 끝(`~915`)에 근접하고, 학교 3등급 해금 시 `oso_ap_cap`(`simple_text_box`, `y_scale=900`)이 위아래 `number_box`와 높이 불일치([oso_patch.py:1251, 1260-1263](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1251-L1263)) |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 상단 헤더 & `tr_susp` | `tr_susp (500, 640)` ([oso_patch.py:1251](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1251)) | `tr_susp (440, 642)` 붉은색 + 헤더 구분선 `(60, 626, 880, 2)` | 우측 경계 여유 +60단위 확보 |
| **[상단 카드: 훈련 설정]** | `tr_level(590)`, `tr_fee(555)`, `target(520)`, `minlv(480)`, `tr_npc(195)` ([1249-1256, 1268-1269](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1249-L1269)) | 카드 `(50, 390, 900, 224)`: `tr_level/none (70, 584)`, `tr_fee (70, 550)` / `tr_target (70, 506)` + **4버튼 `w=115, h=36`** at `x=215, 345, 475, 605`, `y=506` / `tr_minlv (70, 456)` + `num` **`(340, 456)`** / `tr_npc* (70, 410)` + `바꾸기` **`w=120, h=36` at `(795, 410)`** | `훈련 담당자`를 훈련 카드로 통합해 정보 구조 정상화 + 중앙 250px 빈 구멍 완전 제거 + 4버튼·`바꾸기` 글자 크기 정상화 + `최소 레벨` 수직(`8→22`단위)/수평(`160→60`단위) 간격 개선 |
| **[하단 카드: 자동 승급]** | `ap_head/locked(440)`, `ap_on/off(60, 400)`, `day/cap/maxlv/excl(360..240)` ([1257-1266](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1257-L1266)) | 카드 `(50, 108, 900, 266)`: `ap_head/locked (70, 342)`, `ap_on/off` **`w=165, h=36` at `(765, 338)`** (모집소 `자동 보충`과 동일 위치!) / `ap_day (70, 290)` + `num (390, 290)` / `ap_cap (70, 248)` + `num (390, 248, w=125, y_scale=1000, y+1)` + `ap_cap_now (535, 248)` / `ap_maxlv (70, 206)` + `num (390, 206)` / `ap_excl (70, 158)` + `바꾸기` **`w=120, h=36` at `(795, 158)`** | 모집소 `자동 보충`과 UI 패턴 통일, 입력칸 `x=390` 수직선·높이 일치, `바꾸기` 버튼 `x=795` 상하 정렬 |
| 푸터 구분선 & `to_hq` | `(500, 24)` ([1270](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1270)) | 구분선 `(60, 80, 880, 2)`, `size=(190, 44)`, `(500, 22)` | 푸터 표준화 |

---

### 14. 확인 팝업 — [before/popup.png](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/before/popup.png) (`panel()` 공통)

#### 발견된 문제
| 심각도 | 유형 | PNG 위치 (`px_x, px_y`) | 문제 설명 |
| --- | --- | --- | --- |
| **상** | 오조작 위험·과대 버튼 | `393~1063, 447~560` | `확인`과 `취소`가 `w=460`(670px!)짜리 거대한 막대로 세로 불과 `14`단위(14px) 간격으로 겹치듯 쌓여 있어 빠른 클릭 시 오조작 위험이 매우 높음([oso_patch.py:212](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L212)) |
| **상** | 모달 분리 부족 | `0~1456, 0~764` | 팝업 뒤에 반투명 어두운 배경막(scrim)이 없어 밝은 양피지 배경 위에 상자만 덩그러니 떠 보임([oso_patch.py:2239-2244](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2239-L2244)) |
| **중** | 텍스트 수직 편중·충돌 위험 | `400~1060, 255~330` | 팝업 본문(`y=430`)과 버튼(`y=262`) 사이가 115px 비고, 모집소 추가 경고 `rc_wage_note`(`y=500`, [oso_patch.py:2352](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2352))는 2줄일 때 상단 테두리(`~535`)에 매우 근접함 |
| **하** | 메시 비율 왜곡 | `204~1252, 188~596` | `POPUP = (140, 165, 720, 400)`이 원본 `message_window(693×436)` 비율 대비 가로로 13% 늘어나 모서리 장식이 약간 납작함 |

#### 수정 명세
| 대상 요소 | 현재 좌표·크기 (`소스:행`) | 새 좌표·크기 (`1000×750`) | 변경 이유 |
| --- | --- | --- | --- |
| 배경 딤 막 (`mesh_oso_scrim`) | 없음 | `(0, 0, 1000, 750)` 검은 반투명(알파 55%) 메시를 `mesh_oso_popup` 직전에 배치 | 모달 집중도 확보 및 뒷화면 제목 시각적 억제 |
| `POPUP` 판 (`mesh_oso_popup`) | `(140, 165, 720, 400)` ([oso_patch.py:211](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L211)) | **`(160, 170, 680, 410)`** (원본 `693:436` 비율 오차 4% 이내) | 모서리 매듭 장식 비율 왜곡 최소화 |
| `POPUP_TEXT_Y` & `rc_wage_note` | `POPUP_TEXT_Y = 430` ([212](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L212)), `rc_wage_note (500, 500)` ([2352](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2352)) | `POPUP_TEXT_Y = 420` (본문), `rc_wage_note` **`(500, 330)`** 색 `0xAA2200` | 상단 장식 테두리 충돌 방지 및 본문–버튼 수직 균형 개선 |
| `확인` / `취소` 버튼 (`pbutton`) | 세로 적층 `w=460, h=46`, `ok y=262`, `cancel y=202` ([212, 2246-2248](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2246-L2248)) | **좌우 병렬 배치 `w=210, h=46`**: `확인 (260, 215)` *(중심 365)* / `취소 (530, 215)` *(중심 635)* — 간격 **`60`단위(87px)**, 파괴적 확인(`해산`·`기본값`·`팔기`·`공사 취소`) 시 `확인` 글자색 `0xAA2200` | 670px 과대 버튼 제거 + 오조작 방지 + `native_exchange.png` 하단 좌우 버튼 관습 일치 |

---

## (3) 화면별 개선 후 ASCII 와이어프레임 (`1000×750`)

### 1. 기사단 본부 (`oso_hq`)
```text
y=750 +--------------------------------------------------------------------+
y=696 |                           기사단 본부                               |
y=674 |  +--------------------------------------------------------------+  |
y=644 |  | 불사조 기사단 기사단장                                        |  |
y=606 |  | 기사단 자금 5000000 디나르         주둔군 328/500명           |  |
y=592 |  +--------------------------------------------------------------+  |
y=584 |  ----------------------------------------------------------------  |
y=538 |  기사: 불사조 기사 / 하사관: 불사조 잿불단원   관리인 순찰대: 1/3개 |
y=504 |  변환 원본: 기사 <- 제국 기사, 하사관 <- 제국 기병  시설 상태: 정상 |
y=470 |  건설: 진행 중인 공사 없음                                          |
      |                                                                    |
y=375 |  [ 병력* ] [ 시설 ]  [ 재정 ]  [ 군수 ]  [ 순찰 ] [ 군사 지휘 ]    |
      |  (x=60..940, 6개 각 136x40, 간격 13)                               |
y=335 |  +--------------------------------------------------------------+  |
y=302 |  | 분류: 병력                                                   |  |
y=220 |  |  [  모집소  ]   [  승급소  ]   [  주둔군  ]   [   훈련   ]   |  |
y=175 |  +--------------------------------------------------------------+  |
y=112 |               기능 버튼을 누르면 해당 화면으로 갑니다.              |
y=80  |  ================================================================  |
y=22  |                         [  요새 메뉴로  ]                          |
y=0   +--------------------------------------------------------------------+
```

### 2. 기사단 요새 설정 (`oso_settings`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                         기사단 요새 설정                            |
      |                                                                    |
y=620 |        +--------------------------------------------------+        |
y=556 |        |  [■] 기사단 요새 기능 사용                        |        |
y=504 |        |  끄면 요새 메뉴의 기사단 본부와 주둔군 관리...    |        |
y=468 |        |  나가 있는 기사단 순찰대는 그대로 남고...         |        |
y=425 |        |  ----------------------------------------------  |        |
y=345 |        |                [     수치 설정     ]              |        |
y=280 |        |                [  군사 지휘 설정   ]              |        |
y=210 |        +--------------------------------------------------+        |
      |                                                                    |
y=80  |  ================================================================  |
y=22  |                           [   완료   ]                             |
y=0   +--------------------------------------------------------------------+
```

### 3. 기사단 요새 수치 설정 (`oso_config`)
```text
y=750 +--------------------------------------------------------------------+
y=710 |                       기사단 요새 수치 설정                         |
y=676 |               일반 (모집, 변환, 환불, 자동 승급) (1/14쪽)           |
y=658 |  ----------------------------------------------------------------  |
y=626 |  ░░ 기사 모집가 (주급 x 배수)       [50  ▲▼]   현재 50 (기본 40..) |
y=593 |     하사관 모집가 (주급 x 배수)     [30  ▲▼]   현재 30 (기본 30..) |
y=560 |  ░░ 보석 1개 = 기사 n명             [5   ▲▼]   현재 5 (기본 5..)   |
  ... |     ... (x=435 수직선 정렬, 짝수 줄 배경띠 ░░, 피치 33) ...         |
y=296 |  ░░ 자동 승급 기본 하루 비용 상한   [5000    ] 현재 5000 (기본...) |
y=263 |     자동 보충 기본 목표 주둔군 인원 [400     ] 현재 400 (기본...)  |
y=230 |  ░░ 자동 보충 기본 하루 최대 인원   [10  ▲▼]   현재 10 (기본 10..) |
y=197 |     자동 보충 기본 남겨 둘 자금     [10000   ] 현재 10000 (기본..) |
y=146 |      바꾼 값은 바로 적용되고, 모든 세이브 공용 파일(osoconfig)...   |
y=78  |  [ 이전 쪽 ] [ 다음 쪽 ]            [ 이 쪽 기본값 ] [ 모두 기본값*]|
y=20  |                           [   완료   ]                             |
y=0   +--------------------------------------------------------------------+
```

### 4. 시설 (`oso_facility`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                              시설                                   |
y=642 |  기사단 자금 5000000 디나르       현재 주간 시설 유지비 6600 디나르 |
y=606 |  진행 중인 공사 없음 (한 번에 하나만)   (정지 시 우측 붉은 경고)    |
y=592 |  ----------------------------------------------------------------  |
y=556 |  [ 병영: 1/5등급 (기본)         ]  +----------------------------+  |
y=518 |  [ 훈련장: 0/5등급 (미건설)     ]  | 지휘부 - 3등급 발전        |  |
y=480 |  [ 기사단 학교: 0/3등급 (미건설)]  | -------------------------- |  |
y=442 |  [ 창고: 3/3등급 (발전)         ]  | 현재: 기사단 순찰대 최대3개|  |
y=404 |  [ 마구간: 0/2등급 (미건설)     ]  | 다음: 최대 등급입니다.     |  |
y=366 |  [ 보급창고: 0/2등급 (미건설)   ]  | (비용/기간/유지비/선행조건)|  |
y=328 |  [ 행정청: 0/3등급 (미건설)     ]  |                            |  |
y=290 |  [ 의무실: 0/3등급 (미건설)     ]  | 최대 등급이라 더 지을 수   |  |
y=252 |  [[지휘부: 3/3등급 (발전)      ]]  | 없습니다.                  |  |
y=214 |  [ 무기고: 0/3등급 (미건설)     ]  |                            |  |
y=176 |  [ 군사 본부: 5/5등급 (최고급)  ]  | [  건설  ]  [ 공사 취소* ] |  |
y=138 |  [ 지휘관 숙소: 0/3등급 (미건설)]  +----------------------------+  |
y=80  |  ================================================================  |
y=22  |                           [  본부로  ]                             |
y=0   +--------------------------------------------------------------------+
```

### 5. 재정 (`oso_finance`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                              재정                                   |
y=674 |  +--------------------------------------------------------------+  |
y=638 |  | 기사단 자금 5000000 디나르        소지금 95724933 디나르      |  |
y=622 |  +--------------------------------------------------------------+  |
y=600 |  +--------------------------------------------------------------+  |
y=560 |  | 이번 주: 입금 0, 인출 0, 지출 0 디나르                       |  |
y=528 |  | 지난주:  입금 0, 인출 0, 지출 0 디나르                       |  |
y=510 |  | ------------------------------------------------------------ |  |
y=478 |  | 예상 주간 시설 유지비 6600 디나르 (7일마다 정산, 7일 남음)   |  |
y=446 |  | 예상 주간 기사단 순찰대 운영비 92 디나르                     |  |
y=412 |  | 시설 상태: 정상                                              |  |
y=390 |  +--------------------------------------------------------------+  |
y=370 |  +--------------------------------------------------------------+  |
y=305 |  | 입금   [ 1,000 ] [ 10,000 ] [ 100,000 ] [1,000,000] | [ 전액 ]|
y=235 |  | 인출   [ 1,000 ] [ 10,000 ] [ 100,000 ] [1,000,000] | [ 전액*]|
y=175 |  +--------------------------------------------------------------+  |
y=80  |  ================================================================  |
y=22  |                           [  본부로  ]                             |
y=0   +--------------------------------------------------------------------+
```

### 6. 주둔군 (`oso_garrison`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                             주둔군                                  |
y=640 |  기사단 자금 5000000 디나르             주둔군 328/500명            |
y=602 |  예상 주간 임금 6206 디나르 (병종 주급 합 x 3/4 + 500, 소지금에서)  |
y=590 |  ----------------------------------------------------------------  |
y=550 |  [   전체*   ] [ 레벨 1~20 ] [ 레벨 21~30 ] [ 레벨 31 이상 ]        |
y=526 |  +--------------------------------------------------------------+  |
y=506 |  |              병종 / 인원(부상) / 레벨 / 1명 주급              |  |
y=472 |  | [          불사조 기사: 48명 (부상 0), 레벨 50, 주급 46     ] |  |
y=430 |  | [        불사조 잿불단원: 80명 (부상 0), 레벨 36, 주급 25   ] |  |
y=388 |  | [       용병 정예 석궁병: 100명 (부상 0), 레벨 26, 주급 16  ] |  |
y=346 |  | [         용병 중보병: 100명 (부상 0), 레벨 27, 주급 18     ] |  |
y=262 |  |                         (최대 6줄 영역)                       |  |
y=240 |  +--------------------------------------------------------------+  |
y=202 |                  [ 이전 ]      1/1쪽      [ 다음 ]                  |
y=188 |  ----------------------------------------------------------------  |
y=152 |  해산: 불사조 기사 (48명)         [1] [5] [10] [ 전부 ]   [ 해산* ] |
y=102 |  정렬:   [ 레벨순 ]  [ 인원순 ]  [ 병과순 ]                         |
y=80  |  ================================================================  |
y=22  |                 [  교환 화면  ]       [  본부로  ]                  |
y=0   +--------------------------------------------------------------------+
```

### 7. 기사단 순찰대 (`oso_opatrol`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                          기사단 순찰대                              |
y=640 |  기사단 자금 5000000 디나르       (정지 시 우측 붉은 경고 문구)     |
y=605 |  지휘부 3등급: 최대 3개 (주둔군에서 편성, 주간 운영비 = 주급 x 100%)|
y=560 |  [      순찰대 1: 임무 중 (순찰), 병력 2/2명 (건강 2), 포로 0명   ] |
y=518 |  [[     순찰대 2: 기본 인원 3명 (최소 50명이라야 출동)           ]] |
y=476 |  [                        순찰대 3: 비어 있음                     ] |
y=450 |  +--------------------------------------------------------------+  |
y=424 |  | 순찰대 2 설정                                                |  |
y=412 |  | ------------------------------------------------------------ |  |
y=386 |  | 기본 인원 3명, 1개 병종                    [  인원 선택  ]   |  |
y=346 |  | 복귀 기준 (기본 인원의 %)  [50 ▲▼]  순찰 반경  [10 ▲▼]       |  |
y=304 |  | 임무   [ 순찰 ] [세력 추적] [영지 방어] [약탈군 추적*] [ 원정 ]|  |
y=262 |  | 기준 거점: 레베란 마을                     [   바꾸기    ]   |  |
y=224 |  | (추적 세력 / 원정 기간 행: box x=325, 바꾸기 x=620 정렬)      |  |
y=206 |  | ------------------------------------------------------------ |  |
y=184 |  | 구성은 복귀 때(요새 옆이면 바로) 맞추고, 모자란 병종은 보충. |  |
y=152 |  | 용병 정예 석궁병 0/3     (병종 2)            (병종 3)        |  |
y=102 |  | (병종 4..6 / 외 n개 병종)                                    |  |
y=96  |  +--------------------------------------------------------------+  |
y=80  |  ================================================================  |
y=22  |        [   편성 / 복귀   ]   [   해산*   ]   [   본부로   ]         |
y=0   +--------------------------------------------------------------------+
```

### 8. 관리인 순찰대 (`oso_patrol`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                          관리인 순찰대                              |
y=640 |  기사단 자금 5000000 디나르                                         |
y=602 |  관리인 순찰대 1/3개 (새 순찰대는 요새 관리인과 대화해 만듭니다)    |
y=586 |  ----------------------------------------------------------------  |
y=568 |  +--------------------------------------------------------------+  |
y=528 |  | 기사단 요새 순찰대: 병력 37명, 포로 2명, 에토스 주변   [귀환] [해산*]|
y=514 |  +--------------------------------------------------------------+  |
y=460 |  (2번 순찰대 카드 자리)                                             |
y=392 |  (3번 순찰대 카드 자리)                                             |
      |                                                                    |
y=202 |  +--------------------------------------------------------------+  |
y=166 |  | 귀환: 요새로 돌아와 해산합니다. / 해산: 바로 해산합니다.     |  |
y=136 |  | 어느 쪽이든 포로는 요새로 넘어가고, 병력은 사라집니다.       |  |
y=118 |  +--------------------------------------------------------------+  |
y=80  |  ================================================================  |
y=22  |                           [  본부로  ]                             |
y=0   +--------------------------------------------------------------------+
```

### 9. 승급소 (`oso_promote`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                             승급소                                  |
y=644 |  기사단 자금 5000000 디나르     가용 명성 1731     쿠알리스 보석 15개|
y=628 |  ----------------------------------------------------------------  |
y=578 |  [    변환*    ] [ 원본 계열 승급 ]  |  [    부대*    ] [   주둔군   ]|
y=542 |  변환 - 대상: 플레이어 부대                                         |
y=502 |  [[ 제국 기사 -> 불사조 기사: 건강 7명, 1명 명성 17, 보석 1개=5명]] |
y=460 |  [  제국 기병 -> 불사조 잿불단원: 건강 28명, 명성 10, 보석 1=10명 ] |
y=418 |  [  불사조 잿불단원 -> 불사조 기사: 건강 68명, 1명 1550 디나르    ] |
      |  *(원본 계열 승급 탭: 8줄 y=504..224 피치 40, 수량 y=166, 합계 118)*|
y=398 |  +--------------------------------------------------------------+  |
y=346 |  | [  보석 우선*  ]  [   명성만   ]                             |  |
y=298 |  | 수량  [ 1       ]  [1] [5] [10] [25] [50]  [  최대  ]        |  |
y=260 |  | 보석 0개 -> 0명, 명성 17 -> 1명, 미실행 0명                  |  |
y=250 |  +--------------------------------------------------------------+  |
y=80  |  ================================================================  |
y=22  |         [   실행   ]     [  가능한 모두  ]     [   본부로   ]       |
y=0   +--------------------------------------------------------------------+
```

### 10. 모집소 (`oso_recruit`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                             모집소                                  |
y=640 |  기사단 자금 5000000 디나르             주둔군 328/500명            |
y=626 |  ----------------------------------------------------------------  |
y=576 |  [    기사*    ] [    하사관    ]  |  [   부대로*   ] [  주둔군으로  ]|
y=554 |  +--------------------------------------------------------------+  |
y=524 |  | 병종: 불사조 기사 (레벨 50)                                  |  |
y=494 |  | 주급 46 디나르, 1명 모집가 2300 디나르 (주급 x 50)           |  |
y=464 |  | 변환 경로: 제국 기사 -> 불사조 기사 (작전실 또는 승급소)     |  |
y=434 |  | 배치: 부대 (빈 자리 4408명)                                  |  |
y=404 |  | 모집 가능 최대 2173명 (제한: 기사단 자금)                    |  |
y=384 |  +--------------------------------------------------------------+  |
y=338 |  수량  [ 1       ]  [1] [5] [10] [25] [50]  [  최대  ]              |
y=294 |  합계 2300 디나르, 늘어나는 주급 46 디나르                          |
y=278 |  ----------------------------------------------------------------  |
y=276 |  +--------------------------------------------------------------+  |
y=244 |  | 자동 보충 (매일 하사관을 기사단 자금으로 모집) [ 꺼짐 (누르면 켬)]|
y=198 |  | 목표 인원 [400    ]  하루 최대 [10 ▲▼]  남겨 둘 자금 [10000   ]|
y=156 |  | 주둔군 328명, 목표 400명, 하루 10명, 남겨 둘 자금 10000 디나르|  |
y=122 |  | (무료 임금 상태 시 붉은색 주의 문구)                         |  |
y=102 |  +--------------------------------------------------------------+  |
y=80  |  ================================================================  |
y=22  |                  [   모집   ]         [   본부로   ]                |
y=0   +--------------------------------------------------------------------+
```

### 11. 보고서 (`oso_report`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                             보고서                                  |
y=642 |  기사단 자금 5000000 디나르                     최근 30건 (1/2쪽)   |
y=626 |  ----------------------------------------------------------------  |
y=614 |  +--------------------------------------------------------------+  |
y=584 |  | ░░ 28일: 군사 예산 배정 700 디나르                           |  |
y=555 |  |    28일: 불사조 게오르기 퇴역                                |  |
y=526 |  | ░░ 28일: 불사조 아우렐 퇴역                                  |  |
  ... |  |    ... (15줄, 피치 29, 짝수 줄 배경띠 ░░) ...                |  |
y=178 |  | ░░ 28일: 불사조 하드리안 퇴역                                |  |
y=148 |  +--------------------------------------------------------------+  |
y=102 |                  [ 이전 ]      1/2쪽      [ 다음 ]                  |
y=80  |  ================================================================  |
y=22  |                           [  본부로  ]                             |
y=0   +--------------------------------------------------------------------+
```

### 12. 창고 (`oso_storage`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                              창고                                   |
y=640 |  기사단 자금 5000000 디나르                                         |
y=602 |  창고 3등급: 3쪽 사용 가능                                          |
y=586 |  ----------------------------------------------------------------  |
y=526 |  +----------------------------+  +----------------------------+    |
      |  | 창고 1쪽  남은 칸 0/96 [1쪽 열기]|  | (6쪽 확장 시 우열 배치)   |    |
      |  +----------------------------+  +----------------------------+    |
y=464 |  +----------------------------+  +----------------------------+    |
      |  | 창고 2쪽  남은 칸 0/96 [2쪽 열기]|  | (7쪽)                     |    |
      |  +----------------------------+  +----------------------------+    |
y=402 |  +----------------------------+                                    |
      |  | 창고 3쪽  남은 칸 0/96 [3쪽 열기]|  (최대 10쪽 = 좌 1~5, 우 6~10)|
      |  +----------------------------+                                    |
y=184 |  +--------------------------------------------------------------+  |
y=144 |  | 열기를 누르면 요새 메뉴로 돌아가 창고 화면이 열립니다...     |  |
y=118 |  +--------------------------------------------------------------+  |
y=80  |  ================================================================  |
y=22  |               [ 재고 정리 / 판매 ]    [   본부로   ]                |
y=0   +--------------------------------------------------------------------+
```

### 13. 훈련 (`oso_training`)
```text
y=750 +--------------------------------------------------------------------+
y=690 |                              훈련                                   |
y=642 |  기사단 자금 5000000 디나르         (정지 시 우측 붉은 경고 문구)   |
y=626 |  ----------------------------------------------------------------  |
y=614 |  +--------------------------------------------------------------+  |
y=584 |  | 훈련장이 없습니다 (시설에서 건설). / 훈련장 n등급...         |  |
y=550 |  | (오늘 훈련 대상 n명, 훈련비 m 디나르)                        |  |
y=506 |  | 훈련 대상   [ 전체* ]  [ 보병 ]  [ 기병 ]  [ 궁병 ]          |  |
y=456 |  | 최소 레벨 (0 = 제한 없음)      [0  ▲▼]                       |  |
y=410 |  | 훈련 담당자: 없음 (부대의 동료를 정하면...)     [  바꾸기  ] |  |
y=390 |  +--------------------------------------------------------------+  |
y=374 |  +--------------------------------------------------------------+  |
y=342 |  | 자동 승급: 학교 3등급에서 열림 / 설명       [ 꺼짐 (누르면 켬)]|
y=290 |  | 하루 최대 인원                  [20 ▲▼]                      |  |
y=248 |  | 하루 비용 상한                  [5000    ]  현재 5000 디나르 |  |
y=206 |  | 승급 결과 최대 레벨 (0 = 무제한)[0  ▲▼]                      |  |
y=158 |  | 제외 병종: 없음                                 [  바꾸기  ] |  |
y=108 |  +--------------------------------------------------------------+  |
y=80  |  ================================================================  |
y=22  |                           [  본부로  ]                             |
y=0   +--------------------------------------------------------------------+
```

### 14. 확인 팝업 (`popup`)
```text
y=750 +--------------------------------------------------------------------+
      |░░░░░░░░░░░░░░░░░░░░░░░░░ (어두운 반투명 막) ░░░░░░░░░░░░░░░░░░░░░░░|
y=580 |░░░░░░░░░░ +============================================+ ░░░░░░░░░░|
      |░░░░░░░░░░ ║ ╔                                        ╗ ║ ░░░░░░░░░░|
y=420 |░░░░░░░░░░ ║        불사조 요안: 군대를 편성합니다.     ║ ░░░░░░░░░░|
      |░░░░░░░░░░ ║           주둔군에서 63명, 모집 117명      ║ ░░░░░░░░░░|
      |░░░░░░░░░░ ║     병력 비용 9620 디나르 (예산 1000000)   ║ ░░░░░░░░░░|
y=330 |░░░░░░░░░░ ║      (필요 시 추가 경고 문구 — 붉은색)     ║ ░░░░░░░░░░|
      |░░░░░░░░░░ ║                                            ║ ░░░░░░░░░░|
y=215 |░░░░░░░░░░ ║      [     확인     ]  [     취소     ]    ║ ░░░░░░░░░░|
      |░░░░░░░░░░ ║ ╚  (x=260..470, w=210)  (x=530..740, w=210)║ ░░░░░░░░░░|
y=170 |░░░░░░░░░░ +============================================+ ░░░░░░░░░░|
      |░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░|
y=0   +--------------------------------------------------------------------+
```

---

## (4) 신규 이미지·메시·아이콘 제작 명세 (`Resource/oso_ui.brf` + DDS)

> 엔진 제약상 9-slice 자동 스케일이 없으므로, `oso_meshes.py`의 가로 3분할 기법(또는 9분할 메시 생성)과 DXT5(BC3) 알파 DDS 텍스처를 조합한다.

| 에셋(메시)명 | 용도 및 적용 화면 | 텍스처 해상도 / 포맷 | 모양 및 구조 명세 | 색 명세 (Hex / Alpha) |
| --- | --- | --- | --- | --- |
| `oso_row_s` / `oso_row_s_down` *(기존 수정)* | 시설 목록 12줄 ([oso_meshes.py:15](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_meshes.py#L15)) | 기존 `pop_ui` 재질 재사용 | `ROW_WIDTHS['s'] = 385`, 높이 `32~34`. 양 끝 매듭 비율 유지, 가운데만 확장 | 기존 `party_member_button` 동일 |
| `oso_panel_card` | 본부·설정·재정·시설 상세·모집소·훈련·순찰대·보고서 섹션 카드 | `512×512` / DXT5 | 얇은 이중 나무/잉크 선 테두리(외곽 3px + 내부 1px) + 살짝 어두운 반투명 양피지 바탕, 모서리 4px 둥근 꺾임. (폭별 3분할 또는 9분할 메시로 왜곡 방지) | 바탕 `#3B2B1A` (Alpha `22~30`, 약 10%), 외곽선 `#5C4328` (Alpha `210`), 내선 `#A88D68` (Alpha `100`) |
| `oso_footer_bar` | 전 화면 하단 푸터 바 (`y=0..80`, `native_exchange.png` 하단 대응) | `1024×128` / DXT5 | 상단에 어두운 나무/청동 수평 몰딩(6px) + 하단부 올리브-우드 그라데이션 바 | 상단 몰딩 `#2E2215`→`#6E5638`, 바탕 `#4A4D38`→`#353828` (Alpha `215`) |
| `oso_divider_h` / `oso_divider_v` | 헤더·섹션 구분선(수평) 및 탭/대상·전액 분리선(수직) | `256×16` / DXT5 | 양 끝이 부드럽게 가늘어지며 중앙에 작은 마름모 장식이 있는 중세 양피지 잉크 구분선 | `#5E462E` (중앙 Alpha `230`, 양 끝 페이드 Alpha `40`) |
| `oso_row_stripe` | 수치 설정 14줄·보고서 15줄 짝수 행 배경띠 | `64×64` / DXT5 | 테두리 없는 단색 반투명 사각형 (스케일 왜곡 없음) | `#4B3621` (Alpha `26`, 약 10%) |
| `oso_popup_scrim` | 확인 팝업 뒤 전체 화면 어둡게 처리 (`1000×750`) | `32×32` / DXT5 | 단색 반투명 검은 평면 (비네팅 선택 적용 시 `256×256`) | `#0D0A07` (Alpha `145`, 약 57%) |
| `oso_popup_btn` / `_down` | 확인 팝업 좌우 `확인`/`취소` 버튼 (`210×46`) | 기존 `pop_ui` (`longer_button`) 재질 재사용 | `oso_meshes.py`의 3분할 방식으로 `w=210, h=46` 전용 메시 생성 (양 끝 둥근 나무 캡 찌그러짐 방지) | 기존 `longer_button` 동일 |
| `oso_row_card` | 관리인 순찰대 3줄·창고 1~10쪽 2열 카드 행 | `512×128` / DXT5 | 양피지보다 살짝 밝은 베이지-탄 바탕 + 상하 얇은 그림자, 좌측 끝 세로 강조 바(4px) | 바탕 `#D9C7A3` (Alpha `140`), 테두리 `#6B5135` (Alpha `190`), 좌측 강조 바 `#7A5630` |
| `oso_icons` (아틀라스 또는 4개 개별 메시) | 헤더 KPI(자금·보석·주둔군) 및 유지비 정지 경고 보조 아이콘 | 각 `32×32` / DXT5 (또는 `128×32` 아틀라스) | 1) **금화**(디나르), 2) **보석**(쿠알리스), 3) **방패**(주둔군), 4) **경고 삼각형**(유지비 정지/파괴적 주의). `18×18` 화면 단위로 텍스트 왼쪽 배치 | 금화 `#D4A438` 테두리 `#4A320C` / 보석 `#5BC0DE`→`#1E6B8C` / 방패 `#8C8C8C`+`#5C3B1E` / 경고 `#B52600`+`#FFF0C8` |

---

## (5) 우선순위 20개 개선 백로그 표

> 저장 슬롯·전역 변수·스크립트·문구 번호(ID) 무변경 조건 준수. 영향도(전 화면 파급 + 심각도)와 구현 난이도 기준으로 정렬.

| 순위 | 대상 화면 | 항목 | 심각도 | 수정 파일:행 | 핵심 변경 요약 |
| --- | --- | --- | --- | --- | --- |
| **1** | 전 화면 공통 | `tbutton` 최소 너비·높이 상향 및 치환 토큰 길이 보정 | **상** | [oso_patch.py:213, 2231-2234](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2231-L2234) | `TB_H 34→36`, 한글 최소 `w=100` 보장(숫자 프리셋만 `w=72`), `{reg1}` 길이 과계산 수정 |
| **2** | 전 화면 공통 | `simple_text_box` 높이·오프셋 정상화 (`num()`) | **상** | [oso_patch.py:2282-2286](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2282-L2286) | `y_scale 900→1000`, `y+3→y+1`, 기본 `w=115`로 `number_box`와 높이·폰트 통일 |
| **3** | 확인 팝업 | `확인`/`취소` 좌우 병렬화 + 배경 딤 막 추가 | **상** | [oso_patch.py:211-212, 2239-2248](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2239-L2248) | 460×46 세로 적층(14px 간격) → 210×46 좌우 병렬(60단위 간격) + `oso_popup_scrim` 추가 |
| **4** | 시설 | 12줄 하단 침범 해소 + `건설`/`취소` 우측 상세 이동 | **상** | [oso_patch.py:1971, 1986-1988](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1971-L1988) | 12줄 피치 `42→38`(최하단 `y=138`), `건설`/`공사 취소`를 우측 상세 패널(`y=155`)로 이동 |
| **5** | 시설 | `oso_row_s` 폭 확대 및 `fc_row` 문구 단축 | **상** | [oso_meshes.py:15](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_meshes.py#L15), [oso_patch.py:299](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L299) | `ROW_WIDTHS['s'] 355→385`, `{s1}: {reg1}/{reg2}등급 ({s2})`로 양 끝 장식 겹침 제거 |
| **6** | 기사단 순찰대 | `순찰 반경`/`복귀 기준` 라벨–입력칸 근접성 수정 | **상** | [oso_patch.py:1844-1845](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1844-L1845) | `복귀 기준` box `420→325`, `순찰 반경` box `860→620` (간격 255→35단위 단축) |
| **7** | 수치 설정 | 입력칸 좌측 `x=435` 단일 정렬 + `cfg_note` 겹침 해소 | **상** | [oso_patch.py:645-656](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L645-L656) | `470/450` 이원화 제거, `cfg_note` `y=115→146`, 페이지 이동(좌) vs 기본값(우) 분리+위험색 |
| **8** | 기사단 본부 | 대분류 6개 안전 그리드(`60..940`) 정렬 및 정지 색 적용 | **상** | [oso_patch.py:2695, 2702-2710](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2695-L2710) | 대분류 `w=136`으로 마진 안 수납, `hq_suspended` `0xAA2200` 적용, 기능 버튼 `190×44` |
| **9** | 훈련 | `훈련 담당자` 상단 이동으로 중앙 250px 공백 제거 | **상** | [oso_patch.py:1249-1269](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1249-L1269) | 훈련 카드(대상·최소레벨·담당자) / 자동승급 카드로 재구조화, 4버튼 `115×36` 확대 |
| **10** | 재정 | 입금–인출 행간 3배 확대 + `전액` 분리 및 위험색 | **상** | [oso_patch.py:2380-2389](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2380-L2389) | 입금(`y=305`)/인출(`y=235`) 분리, `전액` 수직선 분리+`w=120`, `인출 전액` `0xAA2200` |
| **11** | 승급소·모집소 | 상단 2+2 토글 그룹 수직 구분선 + 버튼 `170×40` 통일 | **상** | [oso_patch.py:2128-2129, 2322-2323](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2128-L2129) | 탭/병종(좌) vs 대상/배치(우) `x=500` 수직선 분리, `원본 계열 승급`·`주둔군으로` 축소 해소 |
| **12** | 주둔군 | 필터 4·정렬 3·쪽 이동·해산 버튼 크기 통일 및 대칭화 | **상** | [oso_patch.py:977, 999-1006](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L977-L1006) | 필터 `145×36`, 정렬 `115×36`, `이전/다음` `105×36` 대칭, `해산` `0xAA2200` |
| **13** | 기사단 순찰대 | 임무 5버튼 균일화(`136×36`) + 정지 시 행간 압착 제거 | **상** | [oso_patch.py:1813, 1848, 1854](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1813-L1854) | `op_susp` 헤더 우측(`480, 640`) 이동으로 3줄 피치 `42` 유지, 임무·바꾸기 폭 통일 |
| **14** | 관리인 순찰대 | `귀환`/`해산` `105×36` 확대 + 행 카드·2줄 안내 박스 | **상** | [oso_patch.py:378, 1432-1443](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1432-L1443) | 60폭 축소 해소, `해산` 붉은색, 3줄 카드화 + 안내문 `^` 2줄 분리 하단 이동 |
| **15** | 창고 | 1~10쪽 2열 카드 전환 + `sto_open` `w=125` 명시 | **상** | [oso_patch.py:341, 346, 1300-1306](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1300-L1306) | `w=168` 과대 버튼 수정, 2열 카드로 3쪽 공백 및 10쪽 확장 동시 대응, `재고 정리 / 판매` |
| **16** | 승급소·모집소 | 수량 바(`num`+프리셋+`최대`) 및 지불 방식 버튼 정렬 | **상** | [oso_patch.py:2110-2112, 2148-2149, 2333-2335](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2110-L2112) | 입력칸–프리셋 간격 `60→20`, `최대` `w=105`, `보석 우선`/`명성만` `135×36` 간격 `15` |
| **17** | 설정 | 설명문 `800→920` 확대 + 중앙 설정 카드·버튼 `230×44` | **상** | [oso_patch.py:2738-2744](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2738-L2744) | 흐린 80% 축소 글자 제거, `수치 설정`·OMCS 버튼 폭 통일 및 카드 중앙 정렬 |
| **18** | 전 화면 공통 | `oso_footer_bar`·`oso_panel_card`·`oso_divider_h` 도입 | **중** | [oso_meshes.py](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_meshes.py) + `ui_kit` ([oso_patch.py:2217](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L2217)) | 기준 화면(`native_exchange.png`) 수준의 영역 위계와 하단 푸터 안정감 확보 |
| **19** | 보고서·수치 설정 | 짝수 줄 배경띠(`oso_row_stripe`) + 보고서 중앙 쪽 표시 | **중** | [oso_patch.py:649-651, 1934-1936](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L1934-L1936) | 14~15줄 밀집 목록 가독성 강화, 보고서 `이전`/`다음` 대칭화 및 기존 `gs_page` 재사용 |
| **20** | 본부·모집소·팝업 | 문구 정돈(`hq_troops`/`hq_patrol` 콜론, `rc_wage_note` 위치) | **하** | [oso_patch.py:244, 247, 2352](file:///E:/Toybox's/MBB%20Toybox/build/ui_review/src/oso_patch.py#L244-L247) | 본부 요약 표기 일관화, 팝업 무료 임금 경고 `y=500→330` 이동으로 상단 테두리 충돌 방지 |
