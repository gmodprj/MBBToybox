# 중립 국가 지위·모집(NFR) 구현 계획

Dec 08, 2026 · @claude

> **에이전트 작업자에게:** 이 계획은 superpowers:subagent-driven-development(권장) 또는 superpowers:executing-plans로 Task 단위로 실행한다. 단계는 체크박스(`- [ ]`)로 추적한다.

**목표:** DFES 국가가 된 중립 세력의 영웅·가신이 상위~특수 병종을 보충하고, 플레이어가 그 나라 지위 점수로 상위~특수 병종을 모집하게 하는 빌드 23단계 생성기를 만든다.

**구조:** 22단계(병사 AI) 출력 txt에 붙이는 `tools/wbmerge/nfr_patch.py`. 자료 `nfr_data.py`, 스크립트 `nfr_logic.py`, 화면 `nfr_ui.py`로 나눈다. 기록은 목록 끝에만 더하고, 원본은 보충(`cf_reinforce_party`)·DFES 하루 보충(`dfes_mend`)·퀘스트 끝(`finish_quest`·`fail_quest`)·승패 메뉴·외교 선물·기부·야영 모드 기능 메뉴·도시·성 메뉴·영주 대화에만 갈고리를 단다.

**기술:** Python 3(빌드 생성기), Warband 모듈 txt, 기존 DSL(`pf_hooks.assemble`, `dfes_dsl`), OSO 화면 도구(`oso_patch`/`oso_ui`), 해석기 시험(`test_dfes.VM`·`test_dpl.W`).

**명세:** `docs/nfr/NFR_01_DESIGN.md`(승인 Q20), 결정 `docs/nfr/README.md` 4절(Q1~Q20), 등급표 `docs/nfr/NFR_00_RESEARCH.md` 6절.

## 전역 제약

- 입력은 22단계 출력(체인의 새 `base22`). 출력이 입력 안이거나 `Modules` 아래면 멈춘다. 이미 NFR이 적용된 입력이면 멈춘다(`trp_nfr_store`가 있으면).
- 병종·부대 틀·변수·스크립트·빠른 문자열·화면·메뉴·대화·대화 상태는 **목록 끝에만** 더한다. 단순 트리거는 더하지 않는다.
- 변수: base 3200까지 `nfr_gap_*`로 채운 뒤 NFR 변수. 설정 변수는 **기본값과의 차**를 둔다(0 = 기본, 옛 세이브에서도 기본값). 켜기는 `nfr_off`(0 = 켬).
- 점수원 기본: 퀘스트 성공 +10, 실패 −5, 승리 +1 + 적 사상자/30(최대 +10), 패배 −2, 그 나라와 싸움 −30, 선물·기부 1천 디나르마다 +1(한 번 최대 +10).
- 지위 문턱 0/30/60/100/150/220/300, 이름 협력자·동지·전사·정예 전사·지휘관·장군·수호자. 열리는 등급: 지위 1·2 일반, 3·4 상위까지, 5·6 최상위까지, 7 특수까지.
- 점수 조건: 그 세력이 DFES 국가이고, 플레이어가 그 나라 봉신(`players_kingdom` = 그 세력)이거나 관계 ≥ 20(설정). '그 나라와 싸움 −30'만 조건 없이 늘 적용. 점수는 0 아래로 내려가지 않는다.
- 주간 한도(세력·등급별, 게임 시간 168시간): 일반 10×지위, 상위 6×(지위−2), 최상위 4×(지위−4), 특수 3(지위 7). 관계 40~59 ×1.5, 60 이상 ×2(내림). 지위 7 + 관계 ≥ 80이면 무제한.
- 비용 1명 = 원본 `game_get_join_cost`(reg0). 치트 `어디서나 조건 없이 모집`이 켜지면 무료·조건 없음·한도 없음(부대 인원 상한만 지킨다).
- 영웅 보충 50/35/15(상위/최상위/특수), 가신 10%(가신 정예 틀). 국가가 아닌 세력의 영웅·가신은 그대로.
- 치트 도구는 게임 치트 모드(`cheat_mode` = 1)일 때만 보인다. → 2026-12-09 사용자 수정: NFR 설정 화면의 `치트 사용`(`nfr_cheat` = 1)일 때만 보이고, 게임 치트 모드와는 무관하다(`NFR_03_COMPLETE.md` 6절).
- 문구는 한국어, 글꼴에 있는 글자만(`font_ok`). 화면은 공통 틀(`docs/final/10_design/RULES.md`: 왼쪽 위 아이콘, 제목, 하단 바, 실행 버튼 맨 아래 줄, 왼쪽 아래 엔진 알림 구역 x 20~360·y 85~190을 비움).
- 모든 명령은 `py -I -X utf8 <스크립트> <인자>`(stdin heredoc 금지). 커밋 작성자는 GitHub noreply, 브랜치 `feat/nfr-neutral-recruit` → develop PR.

## 검토 초점

1. **승패 메뉴 재진입**: `menu_total_victory`·`menu_total_defeat`의 머리 연산은 메뉴를 다시 그릴 때마다 돈다. 같은 전투에서 점수가 두 번 오르면 안 된다 → 보관 슬롯에 (시각, 적 부대)를 적어 한 번만. Task 4 시험 `battle_once`.
2. **부대 인원 상한**: 모집 수가 남은 자리보다 많으면 남은 만큼만 더하고 알린다(돈·한도도 그만큼만). Task 5 시험 `buy_capacity`.
- 3. **돈 부족**: 합계가 가진 돈보다 많으면 하나도 사지 않고 알린다. Task 5 시험 `buy_gold`.
- 4. **나라가 무너진 뒤**: 점수는 남고 모집·점수 증감은 막히며(−30 제외), 영웅 보충은 원래 틀. Task 3 `pick_fallen`, Task 4 `points_fallen`.
- 5. **대화에서 화면 열기**: 장면(성 안 홀) 대화와 지도 대화 모두 끝나면 원래 자리(도시·성 메뉴 또는 지도)로 돌아가야 한다. Task 7 시험 `open_back` + 게임 확인.

---

## 파일 구조

| 파일 | 책임 |
| --- | --- |
| `tools/wbmerge/nfr_data.py` (새) | 등급표, 지위, 슬롯·변수·설정 자리, 부대 틀 이름, 상수 |
| `tools/wbmerge/nfr_logic.py` (새) | 스크립트 본문 dict(`scripts() -> dict[str, list[str]]`), `NAMES` |
| `tools/wbmerge/nfr_ui.py` (새) | 화면 4개, 문구 `TEXTS`, 화면 이름 |
| `tools/wbmerge/nfr_patch.py` (새) | 입력 검사, 기록 추가, 원본 갈고리, 메뉴·대화, 진입점 `build(src, out)` |
| `tools/wbmerge/test_nfr.py` (새) | 해석기 시험(입력 22단계 출력) |
| `tools/wbmerge/chain.py` | 23단계와 `base22` |
| `tools/wbmerge/runall.sh` | `test_nfr.py "$B/base22"` |
| `tools/build_complete.ps1` | 23단계, `-NoNfr` |
| `docs/nfr/NFR_02_PROGRESS.md`, `NFR_03_COMPLETE.md`, `HANDOFF.md`, `docs/FEATURES.md`, `docs/TROUBLESHOOTING.md`, `CLAUDE.md` 0절 표, `games/` 문서 | 기록 |

---

### Task 1: 자료(`nfr_data.py`)와 진행 문서

**Files:** Create `tools/wbmerge/nfr_data.py`, `tools/wbmerge/test_nfr.py`(뼈대), `docs/nfr/NFR_02_PROGRESS.md`

**Produces:**
- `S = 'trp_nfr_store'`, `BASE = 3200`, `N = 13`(=`dfes_data.N`, 순서 = `dfes_data.NATIONS`)
- `TIERS: dict[str, list[list[str]]]` 세력 키 → [일반, 상위, 최상위, 특수] 병종 id 목록(연구 문서 6절 표를 id로 옮긴 것. 이름→id는 `languages/ko/troops.csv`·`nft.json`으로 맞춘다)
- `RANKS = [0, 30, 60, 100, 150, 220, 300]`, `RANK_NAMES`(7개), `OPEN = [0, 0, 1, 1, 2, 2, 3]`(지위 1~7이 여는 가장 높은 등급)
- 슬롯: 세력 k 칸 `FB = 100`, `FW = 32`(구현은 16, 13세력 x 16 = 100~307) → `PTS, SHOWN, WEEK, CNT0 = 0, 1, 2, 3`(CNT0~CNT0+3 등급별 이번 주 수). 전역 `SEL, FROM, BACK, PEND, CSEL, BT_HOUR, BT_PARTY = 0, 1, 2, 3, 4, 5, 6`, 화면 요소 `UI = 400`, 모집 목록 줄 병종 `ROWT = 500`, 줄 수량 `ROWN = 560`
- 설정 `OPTS = [(키, 기본, 최소, 최대, 이름표)]`: `rel` 20 0 100, `q_ok` 10 0 50, `q_fail` 5 0 50, `win` 10 0 50, `loss` 2 0 50, `attack` 30 0 200, `gift` 10 0 50, `h1` 50 0 100, `h2` 35 0 100, `vassal` 10 0 100. 변수 이름 `nfr_d_<키>`(기본과의 차)
- `VARS = ['nfr_off', 'nfr_free', *[f'nfr_d_{k}' ...], 'nfr_pad_1', 'nfr_pad_2', 'nfr_pad_3']`(2026-12-09 `nfr_pad_1` 자리를 `nfr_cheat`로 써서 변수 번호는 그대로)
- 부대 틀 `PT[k] = [f'pt_nfr_{key}_h1', '_h2', '_h3', '_v']`(세력 순서대로 4개씩 = 52), `PTS_ALL`. 2026-12-09 최종 검토 뒤 상위 둘째·셋째 묶음 `_h1b`·`_h1c`를 더해 6개씩 = 78(`NFR_03_COMPLETE.md` 5절)
- `def check(N, troops_lines) -> list[str]`: 등급표 병종이 모두 있고 영웅 플래그가 없으며 세력마다 4등급이 비지 않았는지(오류 문장 목록)

- [ ] **Step 1: 실패하는 시험** — `test_nfr.py`에 `data(src)`: `NFR.check(load_names(src), ...) == []`, `len(NFR.TIERS) == 13`, 모든 세력의 4등급 길이 ≥ 1, `len(PTS_ALL) == 52`, `RANKS`가 오름차순, `OPEN`.
- [ ] **Step 2: 실행해 실패 확인** — `py -I -X utf8 tools/wbmerge/test_nfr.py build/<체인>/base22` → `ModuleNotFoundError: nfr_data`. (base22가 아직 없으면 Task 8의 chain 변경을 먼저 하지 말고 `build\sai5\module`을 입력으로 쓴다: 22단계 출력과 같음.)
- [ ] **Step 3: `nfr_data.py` 작성**
- [ ] **Step 4: 통과 확인** — 같은 명령, `data` 줄 모두 `ok`.
- [ ] **Step 5: `NFR_02_PROGRESS.md` 작성**(구현 시작 기록: 브랜치, 기준점, Task 목록과 상태) 후 커밋 `feat: NFR 자료(등급표·지위·슬롯)와 진행 기록 시작`

### Task 2: 생성기 뼈대(기록 추가)

**Files:** Create `tools/wbmerge/nfr_patch.py`; Modify `test_nfr.py`

**Consumes:** Task 1 전부. **Produces:** `build(src: str, out: str) -> dict`(요약 수치), `main()`(argparse `src out`, `--update-layout` 무시), 상수 `P0 = len(N['trp'])`(입력에서 읽음).

- 병종: 끝에 `trp_nfr_store` 1개(`dfes_data.S` 줄을 복사해 이름만 바꿈, dpl_patch의 보관 병종과 같은 방법).
- 부대 틀 52개: 틀 머리는 `pt_dfes_<key>_a` 줄의 플래그·메뉴·세력·성격을 복사, 이름 `nfr_<key>_<h1|h2|h3|v>`. 병력(최대 6 줄, 등급 목록 앞에서부터, 부족하면 있는 만큼): h1·h2·v는 줄마다 min = max(1, 8 // n), max = max(1, 15 // n); h3은 min = max(1, 3 // n), max = max(1, 6 // n). v는 상위 + 최상위 목록을 합쳐 앞 6개. 구성원 플래그 0.
- 변수: `nfr_gap_*`(BASE − 입력 변수 수) + `VARS`.
- 입력 검사: 22단계 출력인지(`'sai_lock_cm' in N['var']`, `'dpl_gift' in N['script']`, 변수 수 ≤ BASE), 이미 적용(`S in N['trp']`), 출력 위치.

- [ ] **Step 1: 실패하는 시험** — `files(src, out)`: 바뀐 파일이 troops·party_templates·variables(이 Task 기준) 및 이후 Task의 파일뿐, 기존 줄 동일(개수 줄 제외), 새 병종 번호 = 입력 병종 수, 새 틀 52개가 입력 틀 수부터 순서대로, 각 틀 병력이 등급표 안 병종, 변수 `nfr_off`의 번호 = `BASE`. `reject()`: 다시 적용·Modules 출력·21단계 출력을 넣으면 `PortError`.
- [ ] **Step 2: 실패 확인**
- [ ] **Step 3: 구현**(`dpl_patch.build`의 `edit`·`troops`·`templates` 꼴을 따른다)
- [ ] **Step 4: 통과 확인**
- [ ] **Step 5: 커밋** `feat: NFR 생성기 뼈대(보관 병종·부대 틀 52·변수)`

### Task 3: 영웅·가신 보충

**Files:** Create `tools/wbmerge/nfr_logic.py`; Modify `nfr_patch.py`, `test_nfr.py`

**Produces (스크립트):**
- `nfr_cfg <i>` 없이, 설정 값은 파이썬 도우미 `cfg(key, reg) -> list[str]`(= `store_add reg nfr_d_<key> <기본>`)로 펼친다.
- `nfr_kind <병종>` → reg0: 1 영웅(`dfes_data.NATIONS` heroes 중 field가 아닌 세력의 병종 + `dpl_data.HERO_TRP`), 2 가신(`dfes_data.VASSALS` 구간 + `dpl_data.POOL` 구간), 0 그 밖.
- `nfr_pick <부대> <영주 병종> <원래 틀>` → reg0 틀: `nfr_off` = 0, 부대 슬롯 0 = 13, `store_troop_faction` → `dfes_of_fac` ≥ 0일 때만 바꾼다. 영웅: 난수 0~99 < h1 → `_h1`, < h1+h2 → `_h2`, 나머지 `_h3`. 가신: 난수 < vassal → `_v`. 그 밖은 원래 틀.
- `nfr_field <세력 번호 k>`: k가 이단자이고 국가이며 켬일 때, `party_get_template_id`가 `pt_eyegrim`·`pt_three_seers`인 살아 있는 부대마다 인원 < 60이면 영웅 규칙으로 고른 틀을 한 번 `party_add_template`.
- 갈고리: `cf_reinforce_party`의 `try_begin / gt :l8 0 / party_add_template :l0 :l8` 바로 앞(정확히 한 곳인지 확인, 아니면 멈춤)에 `call_script nfr_pick :l0 :l3 :l8`, `assign :l8 reg0`. `dfes_mend` 끝에 `call_script nfr_field :l0`.

- [ ] **Step 1: 실패하는 시험** — `pick(vm)`: 국가 영웅 부대에서 난수 0/49 → h1, 50/84 → h2, 85/99 → h3; 가신 난수 9 → v, 10 → 원래 틀; 국가 아닌 세력 영웅 → 원래 틀(`pick_fallen`: 국가였다가 상태가 바뀐 경우 포함); 주둔군(슬롯 0 = 2) → 원래 틀; `nfr_off` = 1 → 원래 틀; h1 설정 차 +10 → 난수 55가 h1. `field(vm)`: 이단자 국가에서 아이그림 부대 인원 30 → 틀 1회 추가, 60 → 추가 없음, 국가 아님 → 없음. `hook(out)`: 갈고리 위치가 원본 연산 사이 정확히 그 자리.
- [ ] **Step 2: 실패 확인** — **Step 3: 구현** — **Step 4: 통과 확인**
- [ ] **Step 5: 커밋** `feat: NFR 국가 영웅·가신 상위 병종 보충`

### Task 4: 점수와 지위

**Files:** Modify `nfr_logic.py`, `nfr_patch.py`, `test_nfr.py`

**Produces:**
- `nfr_can <k>` → reg0: 0 가능, 1 꺼짐, 2 국가 아님, 3 조건 미달(봉신 아님·관계 < 문턱). reg1 = 관계, reg2 = 지위(조건 미달이면 0).
- `nfr_rank <k>` → reg0 지위 1~7(점수로).
- `nfr_add <k> <변화> <강제>`(지금은 `nfr_add <k> <변화> <강제> <메뉴 1>`): 강제 0이면 `nfr_can` = 0일 때만. 점수 0 아래로 내리지 않음. 알림 줄 `{s1} 지위 점수 {reg1}`(+는 초록, −는 빨강). 지위가 `SHOWN`과 다르면 `SHOWN` 갱신 + `dialog_box`(`{s100}`에 미리 완성한 문장, DPL 방식) `{나라} 지위가 {지위 이름}(으)로 바뀌었습니다.`
- `nfr_quest <퀘스트> <성공 1/0>`(지금은 `nfr_quest <퀘스트> <완료율, -1 = 실패>`): 퀘스트 슬롯 6 의뢰 병종이 영주(병종 슬롯 2 = 2)이고 그 세력이 국가면 +q_ok(성공) / −q_fail.
- `nfr_battle <이김 1/0>`: (`store_current_hours`, `g_enemy_party`)가 `BT_HOUR`·`BT_PARTY`와 같으면 아무 일도 안 함, 아니면 적는다. 적 세력 = `store_faction_of_party g_enemy_party`, 사상자 = `party_get_num_companions p_total_enemy_casualties`. 세력 k마다: 적 세력 = k의 세력 → `nfr_add k −attack 1`(지금은 `nfr_add k −attack 1 1`); 아니면 적 세력과 k가 전쟁(`store_relation` < 0) → 이김 `+min(1 + 사상자/30, win)`, 짐 `−loss`.
- `nfr_gift_pts <병종> <금액>`(지금은 `nfr_gift <세력> <금액> <메뉴 1>`): 그 병종 세력이 국가면 `+min(금액/1000, gift)`.
- 갈고리: `finish_quest` 머리(매개변수 읽은 뒤)에 `call_script nfr_quest :l0 1`, `fail_quest` 머리에 `call_script nfr_quest :l0 0`. `menu_total_victory` 머리 연산 맨 앞에 `call_script nfr_battle 1`, `menu_total_defeat`에 `nfr_battle 0`(OMCS `omcs_growth.MENUS` 방식). `dpl_gift` 끝에 성공(그 스크립트가 남기는 성공 표시, `dpl_treaty.py`에서 확인)일 때 `nfr_gift_pts`, `dpl_donate` 끝도 같게(거점 세력 기준, 기부 금액).

- [ ] **Step 1: 실패하는 시험** — `points(vm)`: 국가 + 관계 20 → +10 반영, 관계 19 → 변화 없음, 봉신이면 관계 0에서도 반영; 점수 3에서 −5 → 0; 지위 경계 29→1, 30→2, 299→6, 300→7; 지위 바뀔 때 알림 창 1회, 같은 지위면 0회. `points_fallen`: 국가 아님 → +10 무시, −30은 적용. `quest(vm)`: 국가 영주 의뢰 성공 +10, 실패 −5, 국가 아닌 영주 의뢰는 0. `battle_once`: 같은 시각·같은 적으로 두 번 → 한 번만. `battle(vm)`: 적이 k의 적, 사상자 90 → +4, 사상자 600 → +10(최대), 짐 → −2, 적이 k 자신 → −30(조건 미달이어도). `gift(vm)`: 3천 → +3, 2만 → +10.
- [ ] **Step 2~4: 실패 확인 → 구현 → 통과**
- [ ] **Step 5: 커밋** `feat: NFR 지위 점수(퀘스트·전투·선물·기부)와 지위`

### Task 5: 모집 계산

**Files:** Modify `nfr_logic.py`, `test_nfr.py`

**Produces:**
- `nfr_week <k>`: 지금 시각 − WEEK ≥ 168이면 WEEK = 지금, 등급별 수 0.
- `nfr_left <k> <등급>` → reg0 이번 주 남은 수(−1 무제한, 0 잠김 포함). `nfr_free` = 1이면 −1.
- `nfr_cost <병종>` → reg0(무료 모드면 0, 아니면 `game_get_join_cost`의 reg0).
- `nfr_buy <k>`: 목록 줄 `ROWT+i`·`ROWN+i`(i < 줄 수, 보관 슬롯)를 읽어 합계를 정한다. 순서: 수량을 등급 남은 수로 줄임 → 부대 남은 자리(`party_get_free_companions_capacity p_main_party`)로 줄임(줄인 사실 알림) → 합계 > 가진 돈이면 아무것도 안 사고 알림 → `party_add_members`, `troop_remove_gold`, 등급별 수 증가. 무료 모드는 돈·한도 무시.

- [ ] **Step 1: 실패하는 시험** — `limits(vm)`: 지위 1 관계 20 일반 10·상위 0; 지위 4 관계 45 → 일반 60, 상위 18; 지위 6 관계 60 → 최상위 16; 지위 7 관계 79 → 특수 6; 지위 7 관계 80 → −1; 무료 → −1. `week(vm)`: 167시간 뒤 유지, 168시간 뒤 0. `buy(vm)`: 상위 3명 사면 돈 = 3 × join cost 감소, 상위 수 3. `buy_capacity`: 남은 자리 2인데 5명 → 2명, 돈·수도 2명만큼, 알림. `buy_gold`: 돈 부족 → 변화 없음, 알림. `buy_free`: 무료 → 돈 그대로, 잠긴 등급도 됨, 수 증가 없음.
- [ ] **Step 2~4**
- [ ] **Step 5: 커밋** `feat: NFR 모집 계산(주간 한도·비용·무료 모드)`

### Task 6: 화면 4개

**Files:** Create `tools/wbmerge/nfr_ui.py`; Modify `nfr_patch.py`, `test_nfr.py`

**Produces:** `STATUS, RECRUIT, SETTINGS, CHEAT = 'prsnt_nfr', 'prsnt_nfr_recruit', 'prsnt_nfr_settings', 'prsnt_nfr_cheat'`, `SCREENS`, `TEXTS: list[tuple[str, str]]`(빠른 문자열 `qstr_nfr_<키>`), `presentations(mesh) -> list[(load, run, event)]`.

- 현황 `prsnt_nfr`(제목 `중립 국가 지위·모집`): 13세력 줄 — 이름, 상태(국가/중립), 지위 이름(조건 미달 `없음`), 점수, 관계, 이번 주 남은 수(일반/상위/최상위/특수, 무제한 `∞` 대신 `무제한` 글자). `nfr_free` = 1일 때만 줄마다 `모집` 버튼(SEL = k, FROM = 0, 모집 화면). 하단: `설정`, `시험·치트`(`cheat_mode` = 1일 때만), `닫기`.
- 모집 `prsnt_nfr_recruit`: 머리에 나라 이름·지위·점수·관계·초기화까지 남은 날. 목록은 스크롤 컨테이너(`pf_settings.py` 168행 방식, `TF_SCROLL`) 안에 등급 머리줄 + 병종 줄(이름, 레벨, 1명 값, 수량 숫자 상자 0~min(남은 수, 99)). 잠긴 등급은 흐린 색 + `지위 {reg1} 필요`, 숫자 상자 없음. 하단: `모집 ({reg1} 디나르)`, `닫기`. 닫기·모집 뒤: FROM 0 → 현황 화면, 1·2 → 화면 닫음(Task 7이 돌아감 처리).
- 설정 `prsnt_nfr_settings`: `켜기` 체크, `OPTS` 10개 숫자 상자, `기본값`, `닫기`(현황으로).
- 치트 `prsnt_nfr_cheat`: 세력 13 줄 버튼(CSEL) + 동작 버튼 — `영웅 부대를 내 곁으로`(그 나라 첫 살아 있는 영웅 부대 `party_relocate_near_party ... p_main_party 3`), `즉시 건국`(플레이어에게 가장 가까운 도시·성을 DFES가 영웅 점령 때 부르는 경로로 그 세력에 넘김: `dfes_found` 인자 뜻은 `dfes_state.py`·`dfes_power.py` 정의에서 확인), `관계 +10`, `관계 −10`, `관계 80으로`, `점수 +10`, `점수 +50`, `점수 0`, `지위 1`~`지위 7`(점수 = 문턱), `이번 주 한도 초기화`, `어디서나 조건 없이 모집: 켬/끔`, `닫기`. 열 때·동작마다 `cheat_mode` = 1 확인.

- [ ] **Step 1: 실패하는 시험** — `screen(vm, out)`: 화면마다 공통 틀 요소(제목·하단 바·아이콘), 버튼이 하단 줄 y 24, 알림 구역(x 20~360, y 85~190)에 요소 없음, `presentation_set_duration 999999`, 치트 버튼은 `cheat_mode` 0이면 안 생김, 현황의 `모집` 버튼은 무료 끔이면 0개·켬이면 13개, 모집 화면 잠긴 등급에 숫자 상자 없음, 설정 숫자 상자 값 = 기본 + 차, 기본값 버튼이 차를 0으로, 치트 동작마다 기대한 변화(관계·점수·지위·한도·무료). 배치 검사는 `test_dpl.layout` 방식을 쓴다.
- [ ] **Step 2~4**
- [ ] **Step 5: 커밋** `feat: NFR 화면(현황·모집·설정·치트)`

### Task 7: 여는 곳(야영·도시·성·영주 대화)

**Files:** Modify `nfr_patch.py`, `test_nfr.py`

- 야영: `menu_camp_mods`에서 `mno_dfes_camp` 바로 뒤에 `mno_nfr_camp` `중립 국가 지위·모집` → `start_presentation prsnt_nfr`(FROM 0).
- 도시·성: `menu_town`의 `mno_town_leave` 앞, `menu_castle_outside`의 나가기 선택지 앞(이름을 찾아 정확히 하나인지 확인)에 `mno_nfr_town`·`mno_nfr_castle` `{s1} 병영 (지위에 따른 모집)`. 조건: 거점 세력 → `dfes_of_fac` ≥ 0, `nfr_can` = 0, `str_store_faction_name 1`. 결과: SEL = k, FROM = 2, `start_presentation prsnt_nfr_recruit`.
- 영주 대화: `dlga_lord_talk:nfr_ask` `병력을 청하러 왔습니다.`(조건: `g_talk_troop` 병종 슬롯 2 = 2, 세력 국가, `nfr_can` = 0) → 새 상태 `nfr_ask` → 영주 답 `우리 병영을 쓰시오.` → `close_window`, 결과 SEL = k, FROM = 1, PEND = 1, BACK = (`current_town`이 도시면 `menu_town`, 성이면 `menu_castle_outside`, 아니면 0), `jump_to_menu menu_nfr_open`, 장면 안이면 `finish_mission`(PoP `dlga_pop2_war_room_buy_horses` 방식).
- 새 메뉴 `menu_nfr_open`(목록 끝): 머리 연산 — PEND = 1이면 PEND = 0, `start_presentation prsnt_nfr_recruit`; 아니면 BACK > 0 → `jump_to_menu BACK`, BACK = 0 → `leave_encounter`, `change_screen_return`.

- [ ] **Step 1: 실패하는 시험** — `entries(vm, out)`: 모드 기능 메뉴의 선택지 순서(`mno_dfes_camp` 다음), 도시·성 선택지 조건(국가+조건 충족만 보임, 문구에 나라 이름), 대화 조건(국가 영주만), `open_back`: PEND 1 → 모집 화면 열림, 다음 진입 BACK = menu_town → 그 메뉴로, BACK = 0 → `leave_encounter`·`change_screen_return`. 메뉴·대화 개수 줄 증가가 맞는지.
- [ ] **Step 2~4**
- [ ] **Step 5: 커밋** `feat: NFR 여는 곳(야영 모드 기능·도시·성 병영·영주 대화)`

### Task 8: 빌드 체인과 전체 시험

**Files:** Modify `tools/wbmerge/chain.py`(STEPS 끝 `('23_nfr', 'wbmerge/nfr_patch.py')`, BASES `'22_sai': 'base22'`, 머리 설명), `tools/wbmerge/runall.sh`(두 번째 묶음에 `run nfr $P tools/wbmerge/test_nfr.py "$B/base22" &`, 머리 설명), `tools/build_complete.ps1`(23단계 `Invoke-TxtPatch '중립 국가 모집' "$toolDir\nfr_patch.py" 'nfr_build'`, `-NoNfr`, 앞 단계 건너뜀 조건에 `$NoSai` 포함)

- [ ] **Step 1:** `py -I -X utf8 tools/wbmerge/chain.py build/nfr1` → 단계 23까지 출력, 오류 없음, 연결 폴더 풀림.
- [ ] **Step 2:** `bash tools/wbmerge/runall.sh build/nfr1_log build/nfr1`(백그라운드) → `시험 N건, 실패 0건`.
- [ ] **Step 3:** `validate.py` 오류 0(`runall`에 포함되지 않으면 따로).
- [ ] **Step 4: 커밋** `build: 23단계 NFR을 체인·전체 시험·빌드 스크립트에 추가`

### Task 9: 설치, 게임 확인, 마무리 문서, PR

- [ ] **Step 1:** `git fetch` 후 develop을 이 브랜치에 병합, 설치본과 비교(`install-base-check`). 설치는 사용자 확인 뒤(CLAUDE.md 3-3), 백업 `backup\nfr_<날짜>`.
- [ ] **Step 2:** `build_complete.ps1`로 빌드·설치.
- [ ] **Step 3: 게임 확인(새 게임, 저장 없음, 치트 모드)** — 치트 화면으로 한 세력 즉시 건국 → 관계 80·점수로 지위 1/3/5/7 → 영주 대화·도시 병영·야영(무료 켬/끔) 모집, 잠김 표시, 한도·무제한, 인원 상한·돈 부족 알림 → 1~2일 진행 뒤 그 나라 영웅 부대 구성 확인. 화면마다 잘린 글자·버튼 구분·기본 디자인 일치를 눈으로 확인. `rgl_log.txt` SCRIPT ERROR 0건. 게임을 끄면 바로 차례를 끊는다.
- [ ] **Step 4:** `NFR_03_COMPLETE.md`(결과·기준점·확인 못한 것), `NFR_02_PROGRESS.md` 마감, `HANDOFF.md`(빌드 23단계·결정·남은 일), `docs/FEATURES.md`(자체 모드 13번째), `docs/TROUBLESHOOTING.md`(겪은 문제), `CLAUDE.md` 0절 표에 `docs/nfr/` 줄, `games/` 문서에 새로 안 사실. `docs/review-checklist.md` 통과.
- [ ] **Step 5:** 커밋, 푸시, develop으로 PR(merge commit).
