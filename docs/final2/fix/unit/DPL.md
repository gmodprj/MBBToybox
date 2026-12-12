# 수정 지시서 단위 파일 — DPL

- 단위: DPL(외교와 DFES 세력 규칙). 항목 57건(`build\final2\g4\ITEMS_DPL.md`), 결정은 `FIX_COMMON.md 8절`(U2·U10·U16·U17 반영).
- 수정 전 기준 빌드: `build\er2`(20단계 입력 `build\er2\base19`, 20단계 출력 `build\er2\20_dpl`, 완성 모듈 `build\er2\module`).
- 증거 스크립트는 모두 `build\final2\g4\tmp_DPL\`에 있다. 증거로만 쓰고 고치지 않는다(읽고 돌리는 것은 된다). 돌리는 꼴: `py -I -X utf8 "E:\Toybox's\MBB Toybox\build\final2\g4\tmp_DPL\<이름>.py" < /dev/null`. 출력은 같은 폴더의 `ev1.log`(코드), `ev2.log`(화면), `note_sites.log`(알림 자리), `contrast.py` 출력, `dec_town.txt`·`dec_village.txt`·`dec_offer.txt`(메뉴 해독, `dec.py`). 통과 조건은 이 스크립트가 아니라 저장소 시험(`tools/wbmerge/test_dpl.py` 등)의 단정과 저장소·생성 결과에 대한 명령으로 적었다.
- 줄 번호는 이 단위의 앞 차례 항목을 적용하기 전 저장소에서 직접 연 줄이다. 고치기 전에 다시 연다. `test_dpl.py`는 앞 차례인 X 단위가 줄을 넣어 번호가 밀리므로(가져오기 네 줄, `rules`·`gates`·`orders` 끝과 `pool` 가운데의 단정, 새 함수 `slots`와 `main`의 부르는 줄) 함수 이름과 단정 이름으로 찾는다.
- 차례: 1절은 지시서 1, 2절은 지시서 2, 3절은 지시서 3에서 적용한다. 절 안에서는 적힌 차례대로다. 지시서 1에서 이 단위 앞에 X·CMP_MISC·BLD·RTC·SAI가 적용돼 있다. 이 지시서의 `지금`은 그 위에서 읽는다. X가 이 단위의 파일에 남긴 것:
  - `X-C01`: `dpl_data.py:57`의 `ORDER_SLOT`이 903이다(903~905를 쓴다). 이 단위는 그 줄을 건드리지 않는다.
  - `X-C03`: `dpl_treaty.py:90`이 `B['dpl_rules'] = iff('eq dfes_on 1', *p1, *p2, *p3, *p4)`이고, P4(`:87~89`)는 `iff(*nation(fac(e)), *nation(fac(k)), f'store_relation :l1 {fac(e)} {fac(k)}', 'gt :l1 -30', *war(fac(e), fac(k)))`다(관계를 −30으로 쓰는 갈래가 없다). `dpl_dfes.py:130~134`의 `dpl_nopeace`는 판정 셋(`:131~133`)이 `iff('eq dfes_on 1', …)` 안에 있다. `dpl_dfes.py:160`의 보충 조건에 `eq dfes_on 1`이 있다. `test_dpl.py:387`의 `-30`은 `0`이다.
- 시험: `py -I -X utf8 tools\wbmerge\test_dpl.py build\final2\base\base19 < /dev/null`. 통과 조건의 「…」는 `check`의 둘째 인자(단정 이름)다. 단정이 거짓이면 출력에 `  실패: <이름>`이 찍히고 끝 줄이 `기능 시험 실패 N건`이 된다. '고치기 전 실패'는 그 단정만 먼저 넣고 돌렸을 때를 말한다. 새 단정을 기존 함수에 넣을 때는 앞 단정이 남긴 값에 기대지 않게 `g = W(vm)`으로 새 세계에서 시작한다(`W`는 해석기를 비우고 `dfes_on`을 1로 둔다: `test_dfes.py:119`·`:148`, `test_dpl.py:82~95`).

## 0. 이 지시서이 함께 쓰는 것 (여러 항목이 나눠 쓰는 자리)

### 0-1. 보관 병종(`trp_dpl_store`)의 새 슬롯

지금 쓰는 번호: 0~5(사절), 10·11(제안), 20~26(화면 상태), 27(`dpl_treaty.py`의 `JOIN`), 28·29·31·32(`dpl_ui.py:15~18`), 100~(이름), 250~, 270~, 290~, 400~539(화면 요소), 10000~(`dpl_data.py:44~56`). 아래 번호는 비어 있다. 옛 세이브에서 값은 0이고, 0이면 모두 지금과 같은 동작이다.

| 슬롯 | 이름(제안) | 쓰는 항목 | 0일 때 |
| --- | --- | --- | --- |
| 12 | `OFFER_DAY` | DPL-C08 | 제안을 낸 날 모름. 다음 `dpl_daily`에서 남은 제안 칸을 비움 |
| 13 | `OFFER_STEP` | U16 | 제안 메뉴 첫 단계(지금과 같은 두 줄) |
| 33 | `PAGE` | DPL-U04 | 외교 화면 나라 목록 1쪽 |
| 34 | `LPAGE` | DPL-U05 | 전령 화면 영주 목록 1쪽 |
| 35 | `RPOP` | V047 | 규칙 화면 확인 창 없음 |
| 36·37 | `TRIED_FAC`·`TRIED_DAY` | DPL-C06 | 조건을 낸 적 없음(`조건을 내건다` 줄이 보임) |

`dpl_data.py:49`의 `CRUSADE_AT = 30`은 정의뿐이고 읽는 곳이 없다(세력별 30 + k 칸에 쓴 적이 없다). DPL-C15가 그 줄을 지운다. 위 표의 12·13·33~37은 `dpl_*.py` 어디에도 쓰는 상수가 없어 비어 있다. 상수는 표의 '쓰는 항목'이 `dpl_data.py:47` 아래에 한 줄씩 더한다. 이 슬롯은 20단계가 만드는 보관 병종의 것이라 `port_features.SLOT_RESERVED`(`port_features.py:49`, 10단계가 원본 병종·파티 슬롯을 재배정할 때 쓰는 목록)에 넣을 것이 없다. 겹침은 0-1의 표와 `dpl_data.py:44~56`의 주석으로 본다.

### 0-2. 새 문구를 두는 자리

`dpl_patch.py:31`은 문구를 `DT.TEXTS + DX.TEXTS + DU.TEXTS + DX.NAME_TEXTS` 순서로 붙인다. 각 목록의 끝에 더하면 뒤 목록의 번호가 밀린다. 새 문구는 **`dpl_ui.py`에 새 목록 `TEXTS2`를 만들어 `dpl_patch.py:31`의 맨 끝(`DX.NAME_TEXTS` 뒤)에 붙인다.** 그러면 이 단계의 기존 문구 번호는 그대로다. 21~23단계가 붙이는 문구 번호는 밀리지만 생성 때 이름으로 다시 풀린다(`docs/dpl/README.md:44` "문구… 끝에 더함(세이브에 남지 않음)"). 고치는 사람은 21~23단계 생성기가 DPL 문구를 **숫자로** 가리키는 곳이 없는지 `tools/wbmerge/`에서 `qstr_dpl_`을 검색해 확인한다.

새 문구(이 지시서 전체). `TEXTS2`는 지시서 1의 DPL-C07이 처음 만들어 `dpl_patch.py:31`에 붙인다. 그 뒤 항목은 자기 문구를 그때 `TEXTS2`의 끝에 더한다(문구 번호는 세이브에 남지 않으므로 표의 순서와 달라도 된다):

| 키 | 글 | 쓰는 항목 |
| --- | --- | --- |
| `n_void` | `{s1}과(와) 전쟁이 나서 {s2} 제안은 없던 일이 되었습니다.` | DPL-C07 |
| `n_keep` | `{s1}과(와)는 이미 더 높은 조약을 맺고 있어 {s2} 제안은 없던 일이 되었습니다.` | DPL-C07 |
| `n_lost` | `사절이 돌아왔지만 {s1}에 낸 제안은 없던 일이 되었습니다. 공물과 영지는 그대로입니다.` | DPL-C09 |
| `n_fief_x` | `{s1}의 주인이 바뀌어 영지 이전은 이루어지지 않았습니다.` | DPL-C16 |
| `n_fief_s` | `{s1}이(가) 포위당하고 있어 영지 이전은 이루어지지 않았습니다.` | DPL-C16 |
| `n_gift_full` | `{s1}과(와)의 관계는 더 오를 수 없어 선물을 보내지 않았습니다.` | DPL-C12 |
| `n_donate_wait` | `기부는 7일에 한 번만 할 수 있습니다.` | V055 |
| `g_poor` | `선물을 마련할 돈이 모자라 보이는구려.` | R2-WB12 |
| `pop_reset` | `외교 규칙 6개와 예비 영주 보충 간격을 기본값으로 되돌립니다.` | V047 |
| `r_done` | `완료` | V051 |
| `r_esc` | `Esc: 완료` | V051 |
| `t_esc` | `Esc: 취소` | V051 |
| `l_esc` | `Esc: 외교로` | R2-WD04 |
| `l_page` | `{reg1} / {reg2}쪽` | DPL-U04, DPL-U05 |
| `q_join3` | `^방위 조약: 한쪽이 공격받으면 다른 쪽이 공격한 나라에 선전포고합니다.` | U16 |
| `q_join4` | `^동맹: 한쪽이 공격받거나 전쟁을 시작하면 다른 쪽도 그 상대에 선전포고합니다.` | U16 |
| `q_sure` | `조약을 맺습니다^^{s1}과(와) {s2}을 맺습니다. 조약은 20일마다 한 단계씩 낮아지며, 모두 {reg1}일 동안 서로 전쟁을 하지 않습니다.{s3}^^기한이 끝나기 전에 선전포고하면 조약을 깬 것이 되어 명예를 잃습니다.` | U16 |
| `q_ok` | `조약을 맺는다` | U16 |
| `q_back` | `다시 생각한다` | U16 |

글자는 모두 한글 완성형 2,350자와 ASCII 안이다(가운뎃점·말줄임표·둥근 따옴표·화살표 없음). 이름(`{s1}`) 뒤 조사 병기는 앞선 검수의 결정대로 둔다(V039).

### 0-3. 같은 파일을 고치는 항목과 적용 순서

벌마다 위에서 아래로 적용한다(지시서의 항목 차례와 같다). 지시서 2의 항목은 지시서 1의 결과 위에서, 지시서 3은 지시서 2의 결과 위에서 고친다.

| 파일 | 지시서 1 (1절) | 지시서 2 (2절) | 지시서 3 (3절) |
| --- | --- | --- | --- |
| `tools/wbmerge/dpl_data.py` | DPL-C15 → DPL-X03 → 슬롯 상수 12(DPL-C08), 36·37(DPL-C06) | 슬롯 상수 33(DPL-U04), 34(DPL-U05), 35(V047), 13(U16) | 없음 |
| `tools/wbmerge/dpl_patch.py` | DPL-C14 → DPL-C07(`:31`에 `TEXTS2`, `:197` `mno_dpl_offer_yes`) → DPL-C12(`:215~217` 답 줄) → DPL-C06(`:192` 조건 블록) → DPL-C11(`:207~219`) | DPL-U04(`:180`) → V047(`:228`) → R2-WB12(답 줄) → U16(`:194~202`) → R2-WB03(`:183`) → R2-WB24(`:182`) | 없음 |
| `tools/wbmerge/dpl_treaty.py` | DPL-C07 → DPL-C08 → DPL-C09 → DPL-C16 → DPL-C12 | V039 → V055 → R2-WB12 → U16 → V035 | 없음 |
| `tools/wbmerge/dpl_dfes.py` | DPL-C05 → DPL-C04 → DPL-C19 → DPL-C20 | 없음 | DPL-D03(주석) |
| `tools/wbmerge/dpl_ranges.py`, `dpl_ranges.json` | DPL-C13 | 없음 | 없음 |
| `tools/wbmerge/dpl_ui.py` | DPL-C07(`TEXTS2`) → DPL-C10(`:34`) → DPL-C21 → DPL-C06 → DPL-C02 | V034 → V056 → V052 → DPL-U04 → DPL-U05 → DPL-U02 → R2-WB21 → R2-WD04 → V062 → V047 → V051 → V040 → U16(`q_offer` 글) → V035 | 없음 |
| `tools/wbmerge/oso_ui.py` | 없음 | R2-WB21(`list_well`에 줄 높이 인자) → V035(색 상수) | 없음 |
| `tools/wbmerge/dfes_ui.py` | 없음 | R2-WB32 | 없음 |
| `tools/wbmerge/test_dpl.py` | 항목마다 자기 단정을 함께 넣고, 끝에 DPL-T03 → DPL-T04 | 항목마다 자기 단정을 함께 넣는다(V062가 구역 검사를 켠다) | 없음 |
| `tools/wbmerge/test_dfes.py` | 없음 | R2-WB32(`:1559`) → V035(알림 색 기록 `msgcol`) | 없음 |
| `tools/wbmerge/test_oso.py` | 없음 | V035(알림 색 기록 `msgcol`. OSO2의 `R2-C09`보다 먼저 더한다) | 없음 |
| `docs/dpl/README.md`, `HANDOFF.md`, `docs/dpl/DPL_02_LOG.md` | DPL-C05, DPL-C04, DPL-C10(코드와 함께 사실이 바뀌는 줄) | U16(`README.md:68` 둘레) | DPL-D01~D06 |

다른 단위와 같은 파일: `dpl_patch.py:253`의 `--update-layout`은 BLD 단위의 `BLD-X01`이 지운다(이 단위는 건드리지 않는다). `dpl_patch.py:182~183`의 기부 줄은 지시서 2에서 이 단위 뒤에 CMP_MISC의 `U17`(새 24단계)이 도시 메뉴의 자체 줄을 하위 메뉴로 모을 때 조건과 함께 옮긴다(R2-WB03·R2-WB24에 적음). `nfr_*.py`는 이 단위가 고치지 않는다(`NFR-U01`·`NFR-U02`·`V039-N`·`V060-N`). 하나만 예외다: V035(알림 색)는 지시서 2에서 `nfr_logic.py`, `oso_*.py`·`omcs_*.py`, `tools/pctf/`의 알림 줄에 색 인자만 바꾼다(대상은 V035의 목록. 그 파일을 고치는 다른 단위 항목과 줄이 겹치면 알림 키로 다시 찾는다).

## 1. 코드

### DPL-C15 (하) 쓰지 않는 상수

- 묶음: 코드
- 원장·시나리오: DPL-L03·L31(쓰지 않는 상수와 인자) / 없음(생성 결과 대조)
- 지금: `tools/wbmerge/dpl_data.py:42` `NEED = {…}`와 `:49` `CRUSADE_AT = 30`은 어디서도 읽지 않는다. `CRUSADE_AT`는 "세력별 30 + k"라 쓰면 31(`GIFT_OK`)·32(`DONE`)(`dpl_ui.py:17~18`)와 겹친다. 조약 단계 문턱은 `dpl_treaty.py:95~96`에 숫자로 있다.
- 증거: `tools/wbmerge/*.py`에서 `CRUSADE_AT`·`DD.NEED`를 찾으면 정의 줄뿐이다(이 지시서에서 `grep`으로 확인. `NEED`라는 이름은 `nfr_ui.py:16`·`test_ui_icons.py:14`의 다른 상수뿐).
- 바라는 동작: 쓰지 않는 두 상수가 없다. 생성 결과는 바이트 단위로 같다.
- 방법: `dpl_data.py:42`·`:49` 두 줄을 지운다. `:57`의 `ORDER_SLOT`은 X-C01이 바꾼 값(903) 그대로 둔다. `dpl_patch.py:253`의 `--update-layout`(받기만 하는 인자)은 이 항목에서 건드리지 않는다: 다섯 생성기의 그 인자는 BLD 단위의 `BLD-X01`이 한꺼번에 지운다.
- 미치는 곳: `dpl_data.py`뿐. 같은 파일: DPL-X03. 단정하는 시험 없음.
- 통과 조건: (가) `tools/wbmerge/`에서 `CRUSADE_AT`와 `dpl_data`의 `NEED`가 검색되지 않는다(지금은 검색됨). (나) 이 항목을 적용하기 전과 뒤에 같은 입력(`build\final2\base\base19`)으로 `dpl_patch.py`를 돌린 두 출력 폴더가 파일마다 같다(`diff -r`).
- 게임 확인: 없음.
- 세이브·번호: 영향 없음.

### DPL-X03 (하) 사절 칸 주석의 공물 부호

- 묶음: 코드
- 원장·시나리오: DPL-L06·L07 / 없음
- 지금: `tools/wbmerge/dpl_data.py:45` 주석이 `공물(+받기 -주기)`다. 실제는 양수면 플레이어가 준다(`dpl_treaty.py:133~134` `gt :l4 0`이면 플레이어 돈을 봄, `dpl_ui.py:199` `gt :l2 0`이면 `t_gp` `우리가 … 준다`).
- 증거: `ev1.log` `C16`: 공물 +8000으로 보낸 사절이 수락되자 돈 20000 → 12000.
- 바라는 동작: 주석이 코드와 같다.
- 방법: `dpl_data.py:45`의 `공물(+받기 -주기)`를 `공물(+주기 -받기)`로. `dpl_treaty.py:107`의 주석 `공물(플레이어가 주면 +)`은 맞으므로 그대로.
- 미치는 곳: 주석뿐. 같은 파일: DPL-C15.
- 통과 조건: `dpl_data.py`에서 `+받기 -주기`가 검색되지 않는다(지금은 검색됨).
- 게임 확인: 없음.
- 세이브·번호: 영향 없음.

### DPL-C14 (하) 입력 구조를 대조하지 않는 훅

- 묶음: 코드
- 원장·시나리오: DPL-L31 / 없음(생성기 시험)
- 지금: `tools/wbmerge/dpl_patch.py:140`(`at`)·`:170`(`insert_opt`)·`:185`·`:226`은 `next(...)`로 줄을 찾아 없으면 `StopIteration`이 난다. `:208~209`의 `sid`는 `.index`라 없으면 `ValueError`다. `:145~147`의 `tail`은 스크립트 세 개(`randomly_start_war_peace_new`, `diplomacy_start_war_between_kingdoms`, `npc_decision_checklist_party_ai`) 끝에 훅을 덧붙이기만 하고 머리의 매개변수 읽기를 대조하지 않는다. `:255~259`의 `main`은 `PortError`만 잡는다.
- 증거: 코드 줄(위). 세 스크립트의 머리(`dec.py`로 `build\er2\base19`를 해독): `randomly_start_war_peace_new`의 첫 연산은 `store_script_param_1 :l0`, `diplomacy_start_war_between_kingdoms`의 첫 세 연산은 `store_script_param :l0 1`·`store_script_param :l1 2`·`store_script_param :l2 3`, `npc_decision_checklist_party_ai`의 첫 연산은 `store_script_param :l0 1`. 훅은 차례로 `call_script dpl_daily :l0`, `call_script dpl_join :l0 :l1 :l2`, `call_script dpl_order_ai :l0`다(`dpl_patch.py:145~147`).
- 바라는 동작: 입력이 기대와 다르면 어느 것이 없는지 적은 `중단:` 한 줄로 끝난다(추적 출력 없음, 종료 코드 0 아님).
- 방법: (1) `dpl_patch.py`에 `find(L, pred, what)`을 두어 없으면 `PortError(what)`. `:140`·`:170`·`:185`·`:226`의 `next`를 이것으로 바꾼다. (2) `tail`로 붙이기 전에 세 스크립트의 첫 연산이 위 `증거`의 연산과 같은지 본다(`nfr_patch.py:41~43`의 `HEAD`가 쓰는 "있어야 하는 앞 연산" 방식 그대로). 다르면 스크립트 이름을 적은 `PortError`. (3) `sid`(`:208~209`)는 상태 이름이 없으면 `PortError`를 낸다. `main`의 `except`에 `ValueError`·`StopIteration`을 더하지 않는다(잡는 범위를 넓히면 다른 버그가 가려진다).
- 미치는 곳: `dpl_patch.py`. 같은 파일: 0-3 표. 생성 결과는 같아야 한다. `test_dpl.py`의 `main`(거부해야 하는 입력 반복)에 입력 둘을 더한다(아래).
- 통과 조건: `test_dpl.main`의 거부 입력 반복(`for src, dst in (…)`, `P.build`가 `PortError`를 내야 통과)에 `SRC`를 임시 폴더에 복사해 고친 입력 둘을 더한다. (가) `presentations.txt`에서 `prsnt_dfes `로 시작하는 줄의 이름을 `prsnt_dfesx`로 바꾼 입력 — 고치기 전에는 `StopIteration`이 `except PortError`를 지나쳐 시험이 추적 출력으로 죽는다. (나) `scripts.txt`에서 `diplomacy_start_war_between_kingdoms ` 줄 다음 줄(연산 줄)의 첫 연산 끝 인자(매개변수 번호 `1`, 줄을 나눈 다섯째 토큰)를 `2`로 바꾼 입력 — 고치기 전에는 예외 없이 생성돼 「거부해야 하는 입력」이 실패한다. (다) 이 항목을 적용하기 전과 뒤에 `build\final2\base\base19`로 돌린 두 출력 폴더가 파일마다 같다.
- 게임 확인: 없음.
- 세이브·번호: 영향 없음.

### DPL-C05 (중) 건국 휴전 30이 무역으로 읽힌다 (V037을 여기에 합침)

- 묶음: 코드
- 원장·시나리오: DPL-L01·L02·L15 / DPL-G15·G16, X-G04
- 지금: `tools/wbmerge/dfes_state.py:98`·`:102`가 건국 때 전쟁이 아닌 나라와의 휴전 칸에 30을 넣는다(주석 `:94` "나머지와 30일 휴전"). 이 단계는 21~40을 무역으로 읽는다(`dpl_data.py:39~40`, `dpl_treaty.py:171~173`).
- 증거: `ev1.log` `C05`: `건국 True 왕국2와의 휴전 칸 30 30`, `dpl_status → (2, 10)`, 칸 21에서 `dpl_daily`가 `…무역 협정 기한이 끝나 불가침 조약으로 낮아집니다.`를 냄. 게임: `build\final2\shots\G2\X_T2_founded_nation_trade_treaties.png`, `build\final2\logs\G2_obs.md` 211~212·259행.
- 바라는 동작: 건국 직후 다른 나라와의 상태가 `불가침`(20일)으로 보이고, 맺은 적 없는 무역의 만료 알림이 나오지 않는다.
- 방법: `dpl_dfes.py`가 DFES 본문을 다시 만드는 자리(`:80` `B = DS.scripts(banner0)` 뒤, `:90~99`의 치환 묶음)에서 건국 스크립트 본문의 `faction_set_slot … 30` 네 줄(`dfes_state.py:98`에 두 줄, `:102`에 두 줄)의 끝 값을 20으로 바꾼다. 같은 줄이 두 번 나오므로 `replace_one`(`dpl_dfes.py:66`) 대신 줄마다 끝 토큰을 보는 치환을 쓰고, 바뀐 줄이 넷이 아니면 `PortError`를 낸다(이 파일의 `insert_after`·`replace_one`은 `ValueError`를 내지만(`:62`·`:69`) `dpl_patch.main`은 `PortError`만 잡는다. 새 검사는 `PortError`로 낸다. 이 파일은 지금 `PortError`를 가져오지 않으므로 `:18` 뒤에 `from port_items import PortError`를 더한다). `dfes_state.py`를 직접 고치지 않는 까닭: 19단계 출력에 도는 DFES 시험이 30을 단정하고(`test_dfes.py:327`·`:527`) DFES 결정 기록도 30일이다(`docs/dfes/DFES_DECISIONS.md:12`). 칸의 뜻을 바꾼 쪽(20단계)이 맞춘다.
- 미치는 곳: `dpl_dfes.py`. 같은 파일: DPL-C04, DPL-C19, DPL-C20.
  - 시험: `test_dpl.py`의 `dfes_again`(`:782~801`)은 20단계 출력에 `TD.game`을 다시 돌리므로 `test_dfes.py:327`의 「<세력 키> 외교」(세력 13개, 칸 30을 단정)와 `:527`의 「두 신생국의 휴전」이 거기서 실패로 잡힌다. `test_dpl.py:778~779`의 `DFES_DIFF`에 `'두 신생국의 휴전'`과 세력마다의 `f'{n["key"]} 외교'`(`D.NATIONS` 13개)를 더하고, `:801`의 `len(diff) == 22`를 `36`(22 + 13 + 1)으로 고친다. 수가 36이 아니거나 예상 밖 이름이 나오면 멈추고 그 이름을 보고한다. `test_dfes.py` 자체(`:327`·`:527`)는 고치지 않는다(19단계 출력에서는 30이 맞다).
  - 문서: `HANDOFF.md:93`의 `예상 차이 22건`을 `36건`으로(지금 상태를 적은 줄). `docs/dpl/DPL_02_LOG.md:37`은 그날의 기록이라 원문을 두고 줄 끝에 `(YYYY-MM-DD 수정: 건국 휴전을 20일로 맞춘 뒤 예상 차이 36건)`을 덧붙인다(날짜는 고친 날). `docs/dpl/README.md:27` 끝에 `건국 휴전은 이 단계에서 20일이며 불가침으로 보인다`를 더한다.
- 통과 조건: `test_dpl.py`에 새 단정 「건국 휴전은 불가침」: `g = W(vm)`, `g.rules()`, `test_dfes.py:300~327`이 세력을 건국시키는 꼴(`g.party`·`g.take`)로 자투를 건국시킨 뒤 `F = g.F(DD.KEY['jatu'])`, `K2 = g.K[1]`에 대해 `vm.fslots[(F, g.ts(K2))] == 20 and vm.fslots[(K2, g.ts(F))] == 20`이고 `vm.run('dpl_status', F, K2)` 뒤 `(vm.regs[0], vm.regs[1]) == (1, 20)`. 고치기 전에는 칸이 30, 상태가 `(2, 10)`이라 실패한다. `dfes_again`의 「DFES 회귀 …」가 36건으로 통과한다. 거부 시험 「건국 휴전 치환: 넷이 아니면 멈춤」: 치환을 함수로 떼어(예: `found_truce(body)`) 끝 값 30인 줄을 하나 지운 본문으로 부르면 `PortError`가 난다(`NameError`·`ValueError`가 아님).
- 게임 확인: 치트로 건국(지위와 모집 치트 화면) → 외교 화면에서 새 나라 줄의 상태가 `불가침`·남은 일 20.
- 세이브·번호: 새 레코드 없음. 옛 세이브에서 이미 21~30인 칸은 그대로 무역으로 보이다가 줄어든다(진짜 무역 조약과 가를 수 없어 옮기지 않는다). 그 쌍마다 만료 알림이 한 번 나온다.

### DPL-C04 (중) P4가 강화 뒤 날마다 다시 선전포고한다

- 묶음: 코드
- 원장·시나리오: DPL-L21 / DPL-G14, DPL-G22
- 지금: X-C03 뒤의 P4(`tools/wbmerge/dpl_treaty.py:87~89`)는 DFES가 켜져 있고 두 세력이 모두 국가이며 관계가 −30보다 좋으면 `war`를 부른다. `dpl_dfes.py:130~134`의 `dpl_nopeace`는 판정 셋(P2·P3·P1, `:131~133`)이 `iff('eq dfes_on 1', …)` 안에 있고 P4 쌍은 없다. 그래서 AI가 원정대(바클레이·멜리틴)와 다른 DFES 국가를 강화시킬 수 있고, 강화하면(관계 0, 휴전 칸 20) 다음 `dpl_rules`가 다시 선전포고한다.
- 증거: `ev1.log` `C04`: 관계 0·휴전 칸 20으로 되돌린 뒤 `dpl_rules`를 세 번 돌리면 세 번 모두 `wars [(28, 37)]`, `nopeace 0`.
- 바라는 동작: DFES와 규칙 P4가 켜져 있는 동안 원정대와 다른 DFES 세력 사이는 AI가 강화하지 않는다(P2·P3과 같은 처리). 강화가 없으므로 강화와 선전포고가 되풀이되지 않는다.
- 방법: `dpl_nopeace`(`dpl_dfes.py:130~134`)의 `dfes_on` 조건 **안**, P3 줄(`:132`) 뒤·P1 줄(`:133`) 앞에 P4 쌍을 더한다: `*[x for a, b in ((':l0', ':l1'), (':l1', ':l0')) for x in iff('eq dpl_p4 1', *is_fac(a, DD.EXPED), *is_dfes_fac(b), 'assign :l2 1')]`. `is_fac`·`is_dfes_fac`는 같은 파일의 `dpl_prio`(`:123~124`)가 쓰는 것 그대로다. P1의 예외 줄(`:133`)은 맨 뒤에 그대로 둔다. P4 본문(`dpl_treaty.py:87~89`)은 고치지 않는다. 휴전 칸이 남은 동안만 쉬게 하는 다른 길은 쓰지 않는다: X-C03의 '같은 파일' 설명과 검수 세션의 조정이 이 항목을 '`dpl_nopeace`의 `dfes_on` 조건 안에 P4 쌍을 더한다'로 정했고, 한 문제를 두 곳에서 막지 않는다.
- 미치는 곳: `dpl_dfes.py:130~134`. `dpl_nopeace`를 부르는 곳: `dfes_nopeace` 끝(`dpl_dfes.py:95`, AI의 강화 판단), 참전(`dpl_treaty.py:60`·`:72`·`:74`), AI 조약(`:99`), `dpl_accept`(`:110`). P4 쌍은 참전·AI 조약 대상에서도 빠진다(둘 다 국가면 P4가 이미 전쟁으로 만든다). `dpl_accept`는 플레이어 세력과의 판정이고 플레이어 세력은 DFES 세력이 아니라 달라지지 않는다. 문서: `docs/dpl/README.md:60`(X-C03이 고친 P4 문장) 끝에 `이 쌍은 AI가 강화하지 않는다`를 더한다. 규칙 화면의 P4 줄 문구(`dpl_data.py:62`)는 그대로. 같은 파일: DPL-C05, DPL-C19, DPL-C20.
- 통과 조건: `test_dpl.py` `gates`의 강화 금지 `cases`에 `((B, J), dict(p4=1), 1)`, `((J, B), dict(p4=1), 1)`, `((B, J), {}, 0)`, `((B, K1), dict(p4=1), 0)`을 더한다(단정 이름은 그 반복의 「강화 금지 …」). 고치기 전에는 앞 둘이 `reg0 = 0`이라 실패한다. 있는 사례 `((K1, g.K[1]), dict(p1=1, p2=1, p3=1, p4=1), 0)`은 그대로 통과한다. 새 단정 「강화 금지: DFES 꺼짐이면 P4도 없음」: `g.rules(p4=1)`, `vm.s('dfes_on', 0)`, `vm.run('dpl_nopeace', B, J)` → `reg0 == 0`, 끝에 `vm.s('dfes_on', 1)`.
- 게임 확인: 게임 확인만으로는 날짜가 길어 시험으로 판정(DPL-G22는 U2로 X 단위).
- 세이브·번호: 영향 없음.

### DPL-C07 (중) 조약을 맺을 때 지금 상태를 다시 보지 않는다

- 묶음: 코드
- 원장·시나리오: DPL-L01·L04·L06 / DPL-G02, DPL-G18
- 지금: `tools/wbmerge/dpl_treaty.py:61~66`의 `dpl_treaty`는 `:62`에서 `:l2 x 20`을 두 칸에 그대로 쓴다. 사절 귀환(`:131~140`)과 제안 메뉴 수락(`dpl_patch.py:194~198`의 `mno_dpl_offer_yes`)은 그 사이 전쟁이 났는지, 더 높은 조약이 생겼는지 보지 않는다.
- 증거: `ev1.log` `C07`: 불가침 사절을 보낸 뒤 칸을 80으로 만들고 귀환시키면 칸 20. 관계 −20(전쟁)에서 메뉴 `받아들인다`를 실행하면 칸 20·관계 −17.
- 바라는 동작: 조약이 맺어지는 순간 (가) 두 나라가 전쟁 중이면 맺지 않고 알린다, (나) 이미 같거나 더 높은 조약이 있으면 낮추지 않고 알린다.
- 방법:
  1. `dpl_treaty`(`dpl_treaty.py:61~66`): 매개변수 셋을 읽은 뒤의 본문 전체를 세 갈래로 감싸고 끝에서 `reg0`을 준다. `*tri(['store_relation :l15 :l0 :l1', '!ge :l15 0', 'assign :l16 0'], [*tslot(':l1', ':l15'), 'faction_get_slot :l15 :l0 :l15', 'store_mul :l16 :l2 20', 'ge :l15 :l16', 'assign :l16 2'], [<지금 본문: `*bonus`부터 `assign g_recalculate_ais 1`까지>, 'assign :l16 1']), 'assign reg0 :l16'`. `reg0` 0은 전쟁 중이라 맺지 않음, 2는 같거나 더 높은 조약이 있어 그대로 둠, 1은 맺음이다. `:l15`·`:l16`은 이 스크립트가 쓰지 않는 번호다(`:l0~:l14`와 `war`의 `:l60`을 쓴다).
  2. `dpl_envoy`(`:131~140`): `:135~140`의 `tri` 맨 앞에 두 갈래를 더한다. `['is_between :l3 1 5', f'store_relation :l9 {PSF} :l2', '!ge :l9 0', news('n_void', D.COLOR_BAD), *box('n_void', 'str_store_faction_name 1 :l2')]`, `['is_between :l3 1 5', *tslot(':l2', ':l9'), f'faction_get_slot :l9 {PSF} :l9', 'store_mul :l10 :l3 20', 'ge :l9 :l10', news('n_keep', D.COLOR_BAD), *box('n_keep', 'str_store_faction_name 1 :l2')]`. 이름 `s1`과 종류 `s2`는 `:133`이 바로 앞에서 담는다. 공물·영지는 건드리지 않는다. `:l9`·`:l10`은 이 스크립트가 쓰지 않는 번호다(`:l0~:l8`).
  3. 제안 메뉴(`dpl_patch.py:197`의 `mno_dpl_offer_yes`): 결과 블록을 `['call_script dpl_treaty fac_player_supporters_faction g_notification_menu_var1 g_notification_menu_var2', *note, *clear]`로 바꾼다. `note = tri(['eq reg0 0', 'str_store_faction_name_link 1 g_notification_menu_var1', *kinds, DT.news('n_void', D.COLOR_BAD)], ['eq reg0 2', 'str_store_faction_name_link 1 g_notification_menu_var1', *kinds, DT.news('n_keep', D.COLOR_BAD)])`. 이름과 종류를 다시 담는 까닭: 메뉴 머리가 담은 `s1`·`s2`는 선택지를 누를 때까지 엔진 스크립트가 덮을 수 있다(`docs/TROUBLESHOOTING.md:357`, `docs/dpl/DPL_02_LOG.md:64`). `kinds`는 `:194`의 것이다. 지시서 2의 U16이 이 결과 블록을 새 확정 줄 `mno_dpl_offer_ok`로 옮긴다.
  4. 새 문구 `n_void`·`n_keep`: `dpl_ui.py`에 목록 `TEXTS2`를 만들어 넣고 `dpl_patch.py:31`의 맨 끝에 `+ DU.TEXTS2`를 붙인다(0-2).
  - `dpl_daily`의 AI끼리 조약(`:103`)은 1의 검사로 충분하다.
- 미치는 곳: `dpl_treaty.py`, `dpl_patch.py:31`·`:197`, `dpl_ui.py`(`TEXTS2`). `dpl_deal`(`:119~124`)이 조약 종류일 때 `dpl_treaty`를 부르는 길은 `reg0`을 쓰지 않으므로 그대로. `envoy`의 「사절 수락」 단정은 그대로 통과해야 한다. NFR 갈고리는 `dpl_gift`·`dpl_donate`만 건드린다(`nfr_patch.py:37~39`). 같은 파일: 0-3 표.
- 통과 조건: `test_dpl.py`의 새 단정(모두 새 세계 `g = W(vm)`에서, `K2 = g.K[1]`).
  - `treaty`: 「조약: 전쟁 중이면 맺지 않음」 — `g.rel(g.K[0], K2, -20)`, `vm.run('dpl_treaty', g.K[0], K2, 1)` → `reg0 == 0`, 두 칸 0, 관계 −20(고치기 전: 칸 20). 「조약: 높은 조약은 낮추지 않음」 — `g.treaty(g.K[0], K2, 80)` 뒤 같은 호출 → `reg0 == 2`, 칸 80(고치기 전: 칸 20). 「조약: 맺으면 reg0 1」.
  - `envoy`: 「사절: 높은 조약이 있으면 없던 일」 — `g.player_king()`, 관계 30, `dpl_send`로 불가침 사절을 보낸 뒤 `g.treaty(g.PSF, K2, 80)`, 시간을 100 보내 `dpl_envoy` → 칸 80, `vm.msgs[-1]`이 `n_keep` 글, `len(vm.dialogs) == 1`(고치기 전: 칸 20). 「사절: 전쟁이 나면 없던 일」 — 사절을 보낸 뒤 `g.rel(g.PSF, K2, -20)` → 칸 0, 관계 −20, `n_void` 글과 알림 창 1.
  - 제안 메뉴: 도우미 `menu_opts(out, m)`을 `test_dpl.py`에 둔다(`test_nfr.py:422~432`의 `menu_options`와 같은 방법으로 `menus.txt`의 메뉴 `m`에서 `[(선택지 ID, 조건 블록, 문구, 결과 블록)]`을 얻는다. `test_nfr`를 가져오지 않는다). `screen`에 「제안 수락: 전쟁 중이면 없던 일」 — `vm.s('g_notification_menu_var1', K2)`, `vm.s('g_notification_menu_var2', 1)`, `g.rel(g.PSF, K2, -20)`, `mno_dpl_offer_yes`의 결과 블록을 `vm.ops`로 돌림 → 칸 0, 관계 −20, `vm.msgs[-1]`이 `n_void` 글, `OFFER_FAC` 0(고치기 전: 칸 20, 관계 −17). 「제안 수락: 평소에는 조약」 — 관계 10에서 같은 블록 → 칸 20.
- 게임 확인: 지시서 2의 U16과 함께 본다(DPL-G18: 제안 메뉴가 떠 있는 판에서 확정까지 한 번). 전쟁 길은 시험으로 판정.
- 세이브·번호: 새 문구 2개(0-2, `TEXTS2`의 처음). 스크립트·슬롯 번호 불변.

### DPL-C08 (중) 제안 메뉴가 뜨지 못하면 제안 칸이 남는다

- 묶음: 코드
- 원장·시나리오: DPL-L04 / DPL-G18
- 지금: `tools/wbmerge/dpl_treaty.py:101~102`가 제안 칸(슬롯 10·11)을 세운 뒤 `add_notification_menu`를 부른다. 완성 모듈의 그 스크립트는 `g_infinite_camping`이 0이 아니면 대기열에 넣지 않는다(`dec.py`로 해독, 22연산). 칸을 비우는 곳은 메뉴의 두 선택지뿐이다(`dpl_patch.py:194~198`). `:101`의 `!troop_slot_ge … OFFER_FAC 1` 때문에 칸이 남으면 다음 제안이 막힌다.
- 증거: `ev1.log` `C08`: 첫날 `OFFER_FAC 16`·호출 1번, 둘째·셋째 날 `OFFER_FAC 16`·호출 0번.
- 바라는 동작: 메뉴가 뜨지 못했거나 버려진 제안은 3일 뒤 저절로 지워지고 AI가 다시 제안할 수 있다.
- 방법: 슬롯 12(`OFFER_DAY`)에 제안을 낸 날(`store_current_day`)을 함께 적는다(`:101~102`의 `OFFER_FAC`를 세우는 자리). `dpl_daily`(`:104`)에서 `call_script dpl_rules` 뒤, `*iff('eq dpl_on 1', *ai)` 앞(조약 AI를 꺼도 지워지도록 그 조건 밖)에 넣는다: `*iff(f'troop_slot_ge {S} {DD.OFFER_FAC} 1', 'store_current_day :l11', f'troop_get_slot :l12 {S} {DD.OFFER_DAY}', 'val_sub :l11 :l12', 'ge :l11 3', f'troop_set_slot {S} {DD.OFFER_FAC} 0')`. `:l11`·`:l12`는 `dpl_daily`가 쓰지 않는 번호다(`:l0~:l10`). 3일로 둔 까닭: 알림 메뉴는 보통 같은 날 뜨고, 사절 왕복(48~96시간, `:127`)과 같은 길이다. 지시서 2의 U16이 이 자리에 단계 칸(슬롯 13)을 0으로 하는 연산을 더한다.
- 미치는 곳: `dpl_treaty.py`, `dpl_data.py`(상수 `OFFER_DAY = 12`). `ai`의 제안 단정(`:446~456`)은 그대로 통과해야 한다. 뒤늦게 뜬 메뉴는 `g_notification_menu_var1`·`var2`로 움직이므로 칸이 비어도 수락·거절이 된다.
- 통과 조건: `test_dpl.py` `ai`에 새 단정(새 세계, 플레이어 국왕, 관계와 난수는 `:436~456`이 제안을 세우는 꼴 그대로). 「제안 칸: 이틀째는 그대로」 — 제안이 선 뒤 `vm.day += 2`, `vm.s('dpl_on', 0)`, `vm.run('dpl_daily', 1)` → `OFFER_FAC`가 그대로. 「제안 칸: 3일 뒤 비움」 — `vm.day += 1` 뒤 다시 → `OFFER_FAC == 0`(고치기 전: 그대로 남음). 「제안 칸: 비운 뒤 다시 제안」 — `vm.s('dpl_on', 1)`로 다시 돌리면 `len(vm.got('add_notification_menu'))`가 1 늘어난다(고치기 전: 늘지 않음).
- 게임 확인: 게임 확인만으로는 조건을 만들기 어려워 시험으로 판정.
- 세이브·번호: 새 슬롯 12. 옛 세이브에 제안이 남아 있으면(날 0) 다음 날 비워진다. 그때 대기열에 있던 메뉴가 나중에 떠도 정상 동작한다.

### DPL-C09 (하) 사절이 말없이 사라진다

- 묶음: 코드
- 원장·시나리오: DPL-L06·L07 / DPL-G02, DPL-G04
- 지금: `tools/wbmerge/dpl_treaty.py:132~133`은 사절 칸을 비운 뒤 `call_script dpl_ruler`, `eq reg0 1`, `faction_slot_eq :l2 21 0`을 조건으로 두어, 국왕이 아니거나 상대 나라가 사라졌으면 그대로 끝난다. `test_dpl.py:548~554`는 이 무알림을 기대값으로 단정한다.
- 증거: `ev1.log` `C09`: `not_king`·`gone` 둘 다 `사절 칸 0 기록 줄 [] 알림 창 []`.
- 바라는 동작: 두 경우 모두 기록 줄과 알림 창으로 제안이 없던 일이 됐음을 알린다. 돈·영지는 움직이지 않는다.
- 방법: `dpl_envoy`에서 사절 칸을 비운 뒤를 두 갈래로: 국왕이 아니거나 상대 세력 칸 21이 0이 아니면 `str_store_faction_name_link 1 :l2`, `news('n_lost', D.COLOR_BAD)`, `box('n_lost', 'str_store_faction_name 1 :l2')`. 아니면 지금 본문.
- 미치는 곳: `dpl_treaty.py`. 단정: `test_dpl.py:548~554`를 "기록 줄 1, 알림 창 1, 돈 그대로"로 바꾼다.
- 통과 조건: `test_dpl.py` `envoy`의 「사절: 왕이 아니면 무효」(`:548~554`)를 「사절: 왕이 아니면 알림」으로 바꾼다 — 사절 칸 0, `vm.msgs[-1]`이 `n_lost` 글(`say(vm, 'n_lost', s1=f'faction{K2}')`), `len(vm.dialogs) == 1`, 돈 그대로(고치기 전: 기록 줄·알림 창 0). 새 단정 「사절: 상대 나라가 사라지면 알림」 — 새 세계에서 사절을 보낸 뒤 `vm.fslots[(K2, 21)] = 1`, 귀환 → 같은 결과.
- 게임 확인: 없음(시험으로 판정).
- 세이브·번호: 새 문구 1개.

### DPL-C16 (중) 영지 주인이 바뀌면 이전만 말없이 빠진다

- 묶음: 코드
- 원장·시나리오: DPL-L07 / DPL-G28
- 지금: `tools/wbmerge/dpl_treaty.py:119~124`의 `dpl_deal`은 강화·공물을 먼저 처리하고, 요구 영지는 주인이 상대이고 슬롯 54가 −1 이하일 때만(`:123`), 양도 영지는 주인이 플레이어 나라일 때만(`:124`) 옮긴다. 조건이 안 맞으면 알림 없이 건너뛴다.
- 증거: `ev1.log` `C16`: 사절 대기 중 두 거점의 주인을 바꾸면 `강화 [(14, 16, 1)] 돈 12000 영지 이전 []`, 알림은 `…강화 제안을 받아들였습니다.`뿐.
- 바라는 동작: 조건에 실은 영지를 옮기지 못했으면 거점 이름을 적은 기록 줄이 나온다.
- 방법: `:123`·`:124`를 갈래로 나눈다.
  - 요구 영지(`:123`): `*iff('ge :l3 0', 'store_faction_of_party :l6 :l3', 'party_get_slot :l7 :l3 54', *tri(['eq :l6 :l0', '!gt :l7 -1', f'call_script give_center_to_faction :l3 {PSF}'], ['eq :l6 :l0', 'str_store_party_name_link 1 :l3', news('n_fief_s', D.COLOR_BAD)], ['str_store_party_name_link 1 :l3', news('n_fief_x', D.COLOR_BAD)]))`. 주인은 그대로인데 포위 중(슬롯 54가 0 이상)이면 `n_fief_s`, 주인이 바뀌었으면 `n_fief_x`다.
  - 양도 영지(`:124`): `*iff('ge :l4 0', 'store_faction_of_party :l6 :l4', *tri([f'eq :l6 {PSF}', 'call_script give_center_to_faction :l4 :l0'], ['str_store_party_name_link 1 :l4', news('n_fief_x', D.COLOR_BAD)]))`.
  - 수락 자체를 무르지 않는 까닭: 무르려면 사절이 조건을 다시 들고 오가는 흐름이 새로 필요하고 설계 문서에 없다. 여기서는 "말없이"만 없앤다.
- 미치는 곳: `dpl_treaty.py`. `dpl_deal`은 `dpl_envoy`(`:137`)와 `dpl_ui.py:217`에서 불린다. `dpl_ui.py:217`은 `dpl_deal` 뒤에 `s1`을 다시 담으므로(같은 줄) 문구가 섞이지 않는다. `dpl_envoy`도 `:138`에서 다시 담는다.
- 통과 조건: `test_dpl.py` `deal`(`:496~512`)에 새 단정(새 세계). 「영지: 주인이 바뀌면 알림」 — 요구 거점의 주인을 다른 왕국으로, 양도 거점의 주인을 다른 왕국으로 바꾼 뒤 `vm.run('dpl_deal', K2, 5, 0, 요구, 양도)` → `vm.got('give_center_to_faction') == []`이고 `vm.msgs`에 `n_fief_x` 글이 2줄(고치기 전: 0줄). 「영지: 포위 중이면 알림」 — 요구 거점의 주인은 `K2` 그대로, 파티 슬롯 54에 0 → 양도 호출 없음, `n_fief_s` 글 1줄(고치기 전: 0줄). 강화 호출과 돈은 `:496~512`의 기존 단정대로다.
- 게임 확인: DPL-G28은 시험으로 판정(사절 대기 중 거점 주인을 바꾸기 어렵다).
- 세이브·번호: 새 문구 2개(`n_fief_x`·`n_fief_s`).

### DPL-C10 (하) 선전포고 확인 글과 참전의 명예

- 묶음: 코드(게임에 나가는 글 포함)
- 원장·시나리오: DPL-L05·L09 / DPL-G07
- 지금: `tools/wbmerge/dpl_ui.py:34` `pop_war`는 `…맺어 둔 조약이 있으면 깨지고 명예를 잃습니다.`다. 완성 모듈의 `diplomacy_start_war_between_kingdoms`는 인자 1일 때 상태가 평화(휴전·명분 칸 0)면 정책 80, 휴전 칸이 있으면 84를 부르고, `faction_follows_controversial_policy`는 그 세력의 군주가 플레이어면 80에서 명예 −1, 84에서 −5를 준다(`tmp_DPL\dec_war.txt`, `dec.py`로 해독). AI 쪽 `war()`(`dpl_treaty.py:44~46`)는 휴전 칸을 먼저 0으로 만들고 인자 1로 부르므로 늘 80이다.
- 증거: `ev1.log` `C10`: 방위 조약에 따른 플레이어 나라의 참전이 `[(14, 15, 1)]`(인자 1)로 원본을 부른다.
- 바라는 동작: 확인 창이 조약이 없어도 명예를 잃을 수 있음을 알린다. 설계 문서에 묻지 않는 참전의 명예 −1이 적혀 있다.
- 방법: (1) `pop_war`의 글을 `{s1}에 선전포고합니다.^명분 없이 선전포고하면 명예를 1 잃고, 맺어 둔 조약을 깨면 5 잃습니다.`로 바꾼다(키·번호 그대로). (2) `docs/dpl/README.md:30`의 참전 설명 끝에 "플레이어 나라가 조약에 따라 참전할 때도 원본은 명분 없는 선전포고로 처리한다(군주가 플레이어면 명예 −1)"를 더한다. 참전 호출을 인자 0으로 바꾸지 않는 까닭: 인자 0이면 원본 55~95행(전쟁 기록 줄, 휴전·명분 칸 비우기, 선전포고 알림 메뉴, 세력 기록, AI 재계산)이 통째로 빠져 전쟁이 반쯤만 시작된다(`tmp_DPL\dec_war.txt`: 그 행 전체가 `eq :l2 1` 안에 있다).
- 미치는 곳: `dpl_ui.py:34`, `docs/dpl/README.md:30`. `screen`의 선전포고 확인 단정(`:863~865`)은 글을 보지 않아 그대로 통과한다. `docs/FEATURES.md` 16절에 같은 문장이 있으면 사실이 틀린 줄만 고친다.
- 통과 조건: `test_dpl.py` `screen`의 선전포고 확인 단정 옆에 「선전포고 확인 글」: 확인 창 상태에서 글자 오버레이 가운데 `명분 없이`가 든 것이 있고, 그 글을 `^`로 나눈 줄마다 `TD.width(줄, 900) <= 680`(고치기 전: `명분 없이`가 없어 실패). 둘째 줄의 폭은 549다(교차 검토가 같은 함수로 잼).
- 게임 확인: DPL-G07 — 조약 없는 나라에 선전포고해 확인 창 글, 확정 뒤 명예 −1을 캐릭터 화면에서.
- 세이브·번호: 문구 내용만 바뀜.

### DPL-C12 (하) 관계가 상한인데 돈을 받는다

- 묶음: 코드
- 원장·시나리오: DPL-L10·L11 / DPL-G08
- 지금: `tools/wbmerge/dpl_treaty.py:142~147`의 `dpl_gift`는 관계를 올리기 전에 돈을 뺀다(`:145`). 상한이면 `(관계 +0)`이 나온다.
- 증거: `ev1.log` `C12`: 관계 100에서 5000을 주면 `돈 0 reg0 1`, `…선물을 받았습니다. (관계 +0)`. 게임: `build\final2\logs\G2_obs.md` 213행(`(관계 +0)`). `build\er2\base19` 해독(`dec.py`): `change_player_relation_with_troop`(59연산)은 3~16행에서 Pendor Tweaks 관계 배율을 곱하고 100으로 나눈 나머지를 `ptw_acc_relation_pct`에 쌓는다(`tweaks.json:22`의 `"carry": true`, `ptw_tweaks.py:91~115`). 22행 뒤에서 병종 슬롯 22(원 관계)에 더해 −100~100으로 자른다. `troop_get_player_relation`(30연산)은 슬롯 22에 성향·명예 보정을 더해 −100~100으로 자른다. 즉 (가) 슬롯 22가 100이면 더 오를 수 없고, (나) 보정된 값이 100이면 화면에 보이는 관계가 더 오르지 않으며, (다) 배율 때문에 이번 오름폭이 0이어도 나머지는 쌓여 다음에 오른다.
- 바라는 동작: 그 상대와의 관계가 상한(원 관계 100 또는 보이는 관계 100)이면 선물을 보내지 않는다: 돈을 받지 않고 7일 대기도 걸지 않으며 관계 스크립트를 부르지 않고(배율의 나머지가 쌓이지 않게) 그 사실을 알린다. 상한이 아니면 지금과 같다(배율 때문에 이번 표시가 `(관계 +0)`이어도 나머지가 쌓이므로 돈을 받는 것이 맞다).
- 방법:
  1. `dpl_gift`(`dpl_treaty.py:142~147`)의 `tri`에서 돈 부족 갈래(`:144`의 둘째) 뒤, 주는 갈래(`:145~147`) 앞에 갈래를 하나 더한다: `['call_script troop_get_player_relation :l0', 'troop_get_slot :l9 :l0 22', 'or:ge :l9 100', 'ge reg0 100', 'str_store_troop_name_link 1 :l0', news('n_gift_full', D.COLOR_BAD), 'assign reg0 3']`. 판정이 관계를 바꾸기 **전**이라 돈·대기 칸·누산 변수가 그대로다. 이 갈래가 거짓이면 `reg0`에 관계 값이 남지만 주는 갈래가 끝에서 `assign reg0 1`로 덮는다. 주는 갈래 본문은 고치지 않는다. `:l9`는 이 스크립트가 쓰지 않는 번호다(`:l0~:l8`. NFR 갈고리는 `:l20~:l23`).
  2. `reg0`의 뜻: 0 대기 중 또는 돈 부족, 1 줌, 3 상한이라 보내지 않음(2는 지시서 2의 R2-WB12가 돈 부족에 쓴다).
  3. 대화 답 줄(`dpl_patch.py:215~217`): `for ok, q in ((1, 'g_ok'), (0, 'g_no'))`의 둘째 줄(`g_no`)을 조건 없는 줄(조건 블록 `0`)로 바꾼다. 줄 이름(`…{back}.0`)과 차례(`g_ok` 줄 다음)는 그대로다. `GIFT_OK`가 1이 아닌 모든 값(0·3, 뒤에 2)에서 답이 나와 대화가 멈추지 않는다.
- 미치는 곳: `dpl_treaty.py`, `dpl_patch.py:215~217`, `dpl_ui.py`(`TEXTS2`에 `n_gift_full`). NFR 갈고리는 `reg0 == 1`일 때만 점수를 준다(`nfr_patch.py:38` `eq :l20 1`). 외교 화면의 선물 버튼(`dpl_ui.py:173~174`)은 `reg0`을 쓰지 않는다. `gifts`의 기존 단정(`:557~581`)은 그대로 통과해야 한다(「선물 5천」은 관계 −70에서 시작한다). 같은 파일: 0-3 표.
- 통과 조건: `test_dpl.py` `gifts`에 새 단정(새 세계, `t`는 `:559`의 병종, `vm.gold = 6000`). 「선물: 보이는 관계 100이면 보내지 않음」 — `vm.relmul, vm.lordrel = 1, 100`, `vm.run('dpl_gift', t, 5000)` → `reg0 == 3`, 돈 6000, `vm.got('change_player_relation_with_troop') == []`, 대기 칸 `vm.tslots.get((vm.trp[DD.S], DD.GIFT_AT + t), 0) == 0`, `vm.msgs[-1]`이 `n_gift_full` 글(고치기 전: `reg0 1`, 돈 1000, 호출 1번). 「선물: 원 관계 100이면 보내지 않음」 — `vm.lordrel = 50`, `vm.tslots[(t, 22)] = 100` → 같은 결과이고 `vm.lordrel == 50`. 「선물: 배율로 0이어도 받는다」 — `vm.tslots[(t, 22)] = 0`, `vm.relmul, vm.lordrel = 0, 50` → `reg0 == 1`, 돈 1000, 알림이 `n_gift`의 `reg1 = 0` 글(지금도 통과하는 회귀 막이). `files`에 「선물 답 줄: 기본 줄」 — 생성 결과 `conversation.txt`의 `dlga_dpl_gift_lord:lord_pretalk.0`·`dlga_dpl_gift_lady:lady_pretalk.0` 줄의 조건 블록 연산 수가 0(고치기 전: 1).
- 게임 확인: DPL-G08 — 치트로 관계를 100으로 만든 군주에게 외교 화면에서 선물: 돈 그대로, 알림 한 줄. 같은 군주와의 대화에는 선물 줄이 없다(DPL-C11).
- 세이브·번호: 새 문구 1개.

### DPL-C21 (하) 강화 조건 거절 문구의 세력 이름

- 묶음: 코드
- 원장·시나리오: DPL-L08 / DPL-G19
- 지금: `tools/wbmerge/dpl_ui.py:218` 거절 갈래는 `display_log_message qstr_dpl_t_no …`만 있다. `:214`에서 담은 `s1`을 `:216`의 `dpl_accept`가 부르는 원본 판단 스크립트가 덮을 수 있다(수락 갈래 `:217`은 다시 담는다).
- 증거: `ev1.log` `C21`: 판단 스크립트가 `s1`을 덮게 한 해석기에서 거절 기록 줄이 `<덮인 글>의 사절이 조건을 거절했습니다.`
- 바라는 동작: 거절 기록 줄의 이름이 늘 상대 세력이다.
- 방법: `:218`의 `display_log_message` 앞에 `str_store_faction_name_link 1 :l11`.
- 미치는 곳: `dpl_ui.py`. 같은 줄을 DPL-C06·V035가 고친다(0-3 순서).
- 통과 조건: 해석기에 덮어쓰기 흉내를 더한다: `test_dpl.VM.run`의 `npc_decision_checklist_peace_or_war` 갈래에서 `self.clobber`가 비어 있지 않으면 `self.strs[1] = self.clobber`, `reset()`에 `self.clobber = ''`. `test_dpl.py` `screen`의 강화 조건 화면 구간에 새 단정 「거절 줄의 이름」: 상대가 낸 제안(`TERMS_FROM` 1)에서 `vm.pw`와 `vm.roll`을 거절이 나오게 두고(`dpl_accept`의 점수가 0 미만: `vm.pw = -1`, `vm.roll = 29`) `vm.clobber = '덮인 글'`로 보내기 버튼을 누르면 `vm.msgs[-1] == say(vm, 't_no', s1=f'faction{상대}')`(고치기 전: `덮인 글의 사절이…`). 끝에 `vm.clobber = ''`.
- 게임 확인: DPL-G19 거절 길에서 기록 줄 이름.
- 세이브·번호: 영향 없음.

### DPL-C06 (중) 거절된 조건을 비용 없이 다시 낼 수 있다

- 묶음: 코드
- 원장·시나리오: DPL-L08 / DPL-G19, DPL-G27
- 지금: `tools/wbmerge/dpl_ui.py:216~218`은 상대가 낸 강화 제안(`TERMS_FROM` 1)에서 조건이 거절되면 화면만 닫는다. `DONE`은 0이라 원본 질문 메뉴가 그대로 남고(`dpl_patch.py:185~192`), `조건을 내건다`를 다시 누를 수 있다. 수락은 난수 0~29에 달려 있다(`dpl_treaty.py:116`).
- 증거: `ev1.log` `C06`: 난수 29로 세 번 거절(`DONE 0`, 강화 0) 뒤 난수 0에서 같은 조건이 수락(`DONE 1`, 강화 1).
- 바라는 동작: 한 번 거절된 뒤에는 그 제안에서 `조건을 내건다` 줄이 사라진다. 원본의 `수락`·`거절` 두 줄은 남는다.
- 방법: 거절 갈래(`dpl_ui.py:218`)에서 슬롯 36(`TRIED_FAC`)에 상대 세력(`:l11`), 슬롯 37(`TRIED_DAY`)에 `store_current_day` 값을 적는다. `dpl_patch.py:192`가 넣는 `mno_dpl_peace_terms`에 조건 블록을 단다(`opt`의 `cond` 인자, `:166~167`): `[f'troop_get_slot :l0 {S} {DD.TRIED_FAC}', f'troop_get_slot :l1 {S} {DD.TRIED_DAY}', 'store_current_day :l2', 'assign :l3 1', 'try_begin', 'eq :l0 g_notification_menu_var1', 'eq :l1 :l2', 'assign :l3 0', 'end_try', 'eq :l3 1']`. 날짜를 함께 보는 까닭: 메뉴가 떠 있는 동안은 날이 바뀌지 않고, 나중에 같은 나라가 새로 낸 제안에서는 줄이 다시 보여야 한다. 비우는 연산을 원본 선택지에 덧붙이지 않아도 된다.
- 미치는 곳: `dpl_ui.py:218`, `dpl_patch.py:192`, `dpl_data.py`(상수 `TRIED_FAC, TRIED_DAY = 36, 37`). `files`의 메뉴 키 단정(`:979~980`)은 그대로 통과한다(선택지 수·키 불변).
- 통과 조건: `test_dpl.py` `screen`의 강화 조건 화면 구간에 새 단정(DPL-C07의 도우미 `menu_opts(out, 'menu_question_peace_offer')`로 `mno_dpl_peace_terms`의 조건 블록을 얻어 `vm.cond`로 돌린다. `vm.s('g_notification_menu_var1', 상대)`). 「조건 줄: 처음에는 보임」 — 슬롯 36·37이 0 → `True`. 「조건 줄: 거절 뒤 숨김」 — 상대가 낸 제안에서 조건이 거절된 뒤(DPL-C21의 단정과 같은 길) → `False`(고치기 전: 조건 블록이 비어 `True`). 「조건 줄: 날이 바뀌면 보임」 — `vm.day += 1` → `True`. 「조건 줄: 다른 나라의 제안에는 보임」 — `g_notification_menu_var1`을 다른 왕국으로 → `True`.
- 게임 확인: DPL-G19 — 일부러 받기 어려운 조건(공물 5만 받기)을 내 거절당한 뒤 메뉴에 두 줄만 남는지.
- 세이브·번호: 새 슬롯 36·37(0이면 지금과 같음). 선택지 순서·키 불변.

### DPL-C02 (상) 강화 조건 `이전`이 `다음`과 같다 (V038을 여기에 합침)

- 묶음: 코드
- 원장·시나리오: DPL-L07 / DPL-G27
- 지금: `tools/wbmerge/dpl_ui.py:222~223`에서 요소 5·6이 같은 `cycle(DD.TERMS_WANT, ':l1')`, 7·8이 같은 `cycle(DD.TERMS_GIVE, …)`을 부른다. `cycle`(`:185~188`)은 다음 방향만 있다. `test_dpl.py:876~880`은 요소 5·7 누름을 "순환"으로 단정한다.
- 증거: `ev1.log` `C02`: 요소 6, 6, 5, 5, 5 → `22, 23, 24, -1, 22`(5를 눌러도 앞으로 감). 게임: `build\final2\logs\G2_obs.md` 512~513행.
- 바라는 동작: `이전`은 거꾸로 돈다(없음 → 마지막 → … → 첫째 → 없음).
- 방법: `cycle` 옆에 `cycle_prev(slot, fac_)`를 둔다: 지금 값이 −1이면 그 세력의 마지막 도시·성, 아니면 지금보다 번호가 작은 것 가운데 가장 큰 것, 없으면 −1. 오름차순 반복 하나로 된다(조건 `or:eq :l5 -1`, `gt :l5 :l7`, 세력 일치일 때마다 `assign :l6 :l7`을 덮어써 마지막 것이 남는다). `:222`의 5와 `:223`의 7을 이것으로 바꾼다.
- 미치는 곳: `dpl_ui.py`. 단정: `test_dpl.py:876~880`을 "6, 6, 5 → 둘째, 첫째"와 "없음에서 5 → 마지막"으로 고친다.
- 통과 조건: `test_dpl.py` `screen`의 순환 단정(`:875~880`)을 고친다. 「요구 영지: 다음·다음·이전」 — 요소 6, 6, 5를 누르면 `TERMS_WANT`가 그 세력의 둘째 거점을 거쳐 첫째 거점(고치기 전: 5도 앞으로 가 셋째 거점). 「요구 영지: 없음에서 이전은 마지막」 — −1에서 요소 5 → 마지막 거점. 「양도 영지: 다음·다음·이전」 — 요소 8, 8, 7 → 플레이어 나라의 첫째 거점(고치기 전: −1 또는 셋째).
- 게임 확인: DPL-G27 — 요구할 영지에서 `다음` 두 번 뒤 `이전` 한 번이 첫 거점으로 돌아오는지.
- 세이브·번호: 영향 없음.

### DPL-C11 (하) 선물 대화 줄의 조건과 자리 (V060을 여기에 합침)

- 묶음: 코드(대화 줄의 자리 포함)
- 원장·시나리오: DPL-L11 / DPL-G09, X-G05
- 지금: `tools/wbmerge/dpl_patch.py:207~219`의 `talk`는 선물 줄 4개(`:214`)를 조건 블록 `0`으로 `conversation.txt` 끝에 붙인다. 완성 모듈에서 `build\er2\module\conversation.txt:5211~5218`이 그 줄이고, 원본 작별 줄은 `:2165`(`dlga_lord_talk:lord_leave_prison`)·`:2167~2168`·`:2413`(`dlga_lady_talk:lady_leave`)이라 선물 줄이 작별 줄 아래에 나온다.
- 증거: 위 줄(해독: `5211: … 475  0 작은_선물을…` — 상태 번호 뒤의 `0`이 빈 조건 블록). 게임: `build\final2\logs\G2_obs.md` 216~218행, 364행(선택지 9줄).
- 바라는 동작: 선물 줄은 (가) 상대 세력이 플레이어와 전쟁 중이 아니고, (나) 그 상대의 7일 대기가 끝났고, (다) 관계가 100 미만일 때만 나온다. 자리는 작별 줄 바로 위다.
- 방법: (1) 조건 블록: `store_faction_of_troop :l0 g_talk_troop`, `store_relation :l1 :l0 fac_player_faction`, `ge :l1 0`(기부 줄 조건 `:181`과 같은 세력 기준), `store_add :l2 g_talk_troop <GIFT_AT>`, `troop_get_slot :l3 <S> :l2`, `store_current_day :l4`, `!gt :l3 :l4`, `call_script troop_get_player_relation g_talk_troop`, `troop_get_slot :l5 g_talk_troop 22`, `!ge :l5 100`, `!ge reg0 100`(DPL-C12의 상한 판정과 같은 두 값). (2) 자리: 선택지 줄 2개씩을 `dlga_lord_talk:lord_leave_prison ` 줄 앞과 `dlga_lady_talk:lady_leave ` 줄 앞에 끼운다(그 줄이 하나가 아니면 `PortError`). 답 줄(`dlga_dpl_gift_lord:…`·`dlga_dpl_gift_lady:…`)은 지금처럼 끝에 붙인다. 줄 수 머리(`L[1]`)는 더한 만큼.
- 미치는 곳: `dpl_patch.py:207~219`. 23단계 `nfr_patch.py:223~225`의 병영 줄(`nfr_ask`)을 작별 줄 앞으로 옮기는 일은 NFR 단위 항목 `V060-N`이 같은 방식으로 한다. 이 항목은 `nfr_*.py`를 고치지 않는다. 지시서 차례상 이 항목이 먼저라 `V060-N` 뒤의 영주 대화 차례는 선물 둘, 병영, 작별이 된다. 대화 줄은 세이브에 남지 않는다. `files`의 대화 줄 수 단정(`:977`)은 줄 수가 같아 그대로 통과한다(정확한 수로 조이는 것은 DPL-T03).
- 통과 조건: `test_dpl.py`의 새 단정. `files`에 「선물 줄은 작별 줄 위」 — 생성 결과 `conversation.txt`에서 `dlga_lord_talk:dpl_gift_lord_1000`·`…_3000`의 줄 번호가 `dlga_lord_talk:lord_leave_prison`보다 작고, `dlga_lady_talk:dpl_gift_lady_1000`·`…_3000`이 `dlga_lady_talk:lady_leave`보다 작다(고치기 전: 선물 줄이 파일 끝). `gifts`에 선물 줄의 조건 블록(그 줄을 나눈 넷째 토큰부터, `parse_block(t, 3)`)을 `vm.cond`로 돌리는 단정 넷(새 세계, `vm.s('g_talk_troop', t)`): 「선물 줄: 평소에는 보임」 — 관계 0, 대기 없음, `vm.lordrel = 0` → `True`. 「선물 줄: 전쟁 중인 세력은 숨김」 — 그 영주의 세력과 `fac_player_faction`의 관계 −5 → `False`. 「선물 줄: 대기 중 숨김」 — 선물 직후 → `False`. 「선물 줄: 상한이면 숨김」 — `vm.lordrel = 100` → `False`. 고치기 전에는 조건 블록이 비어 뒤의 셋이 `True`라 실패한다.
- 게임 확인: DPL-G09 — 영주 대화 선택지에서 선물 두 줄이 작별 줄 위에 있고, 선물 직후 다시 말을 걸면 두 줄이 없다. 전쟁 중인 나라의 영주(포로 대화 등)에게 줄이 없다.
- 세이브·번호: 대화 줄 순서가 바뀌지만 세이브에 남지 않는다. 대화 상태 번호(`dialog_states.txt`)는 끝에 더한 것 그대로.

### DPL-C13 (중) 활동 영주 판정에 예비 영주가 빠진다

- 묶음: 코드
- 원장·시나리오: DPL-L26 / DPL-G23·G24
- 지금: `tools/wbmerge/dpl_ranges.py:86~96`의 긍정 규칙은 `or:is_between x V…` 바로 뒤에 `or:is_between x H…`가 있는 절에만 `or:P`를 더한다(기록 종류 `test`, 92곳). 그런 절은 뒤에 영주 표시 검사(`troop_slot_eq x 2 2`)가 따라오는 곳이다. `dfes_ranges.py:140~153`은 뒤에 그 검사가 없는 곳(`lord_test_active`, `dfes_ranges.json:24~25`의 2곳)에는 V만 넣고 H를 넣지 않는다(`:150`). 그 2곳에는 P가 들어가지 않는다. P 구간(임명 전 예비 영주, 나타나기 전 새 영웅 포함)은 병종 슬롯 2가 2일 때만 영주다(`dpl_ranges.py:1~4`).
- 증거: `tmp_DPL\c13.py`를 `build\er2\base19`에 돌린 출력: `V 뒤에 H가 있는 절 92`, `V 뒤에 H가 없는 절 2`. 그 둘은 `game_event_simulate_battle` 블록 0의 연산 173·316에서 시작하는 세 연산짜리 절 `or:is_between x V0 V1`, `or:is_between x 505 635`(원본 영주), `is_between x 3124 3184`(DFES 지휘관)이고 V가 절의 맨 앞이다. 쓰임새(`build\final2\g1b\scratch\DPL\sim_battle.txt`): 174~178행은 이긴 부대의 선두가 영주면 진 쪽 선두를 포로로 넣고, 317~321행은 선두가 영주면 점령한 거점의 영주 칸(파티 슬롯 28)에 넣는다. 둘 다 "부대 선두가 활동 중인 영주인가"다.
- 바라는 동작: 그 두 판정에서 영주로 활동 중인 예비 영주·새 영웅(슬롯 2 = 2)은 가신 V와 같이 영주로 통과한다. 임명 전 예비 영주와 나타나기 전 새 영웅(슬롯 2가 2가 아님)은 통과하지 않는다.
- 방법:
  1. `dpl_ranges.py`의 `block`(`:86~104`)에 셋째 꼴을 더한다. 절 `cl`을 처음부터(`range(len(cl))`) 훑어, 부정이 아닌 `is_between x V0 V0+N_V`(OR 표시가 있든 없든)가 있고 바로 다음 연산이 같은 `x`의 `or:is_between x H0 H1`이 **아닌** 절을 찾는다(지금 입력에서는 위 2곳뿐이고 V는 절의 0번째다. 있는 긍정 규칙은 `range(1, len(cl))`로 H를 찾으므로 이 절을 보지 못한다).
  2. 그 절을 두 절로 바꿔 낸다(`A or (P and 슬롯)`을 `(A or P) and (A or 슬롯)`으로 푼 것. `dfes_ranges.py:59`의 `cnf`와 같은 방식). 첫 절: `cl`의 모든 연산에 OR 표시를 붙이고 끝에 `is_between x P0 P1`. 둘째 절: `cl`의 모든 연산에 OR 표시를 붙이고 끝에 `troop_slot_eq x 2 2`. P0·P1은 이 파일이 긍정 규칙에 쓰는 값 그대로다(P 구간 전체).
  3. `self.note(where, 'test_active', <V 연산의 글>)`로 적는다.
  4. `tools/wbmerge/dpl_ranges.json`을 다시 만든다: `py -I -X utf8 tools\wbmerge\dpl_patch.py build\final2\base\base19 <임시 출력 폴더> --update-ranges < /dev/null`. 272행에서 274행이 되고 더해진 2행의 종류가 `test_active`, 자리가 `scripts|game_event_simulate_battle|0`이어야 한다. 다르면 멈추고 보고한다. 이 파일을 함께 커밋한다(`dpl_ranges.py:132~135`가 기록과 파일이 다르면 `PortError`로 멈춘다).
- 미치는 곳: `dpl_ranges.py`, `dpl_ranges.json`. `game_event_simulate_battle`의 가장 큰 지역 변수는 `:l83`이고 이 방법은 새 지역 변수를 쓰지 않는다. `docs/dpl/DPL_02_LOG.md:22`의 사용처 수는 그날의 기록이라 이 항목에서 고치지 않고 지시서 3의 DPL-D04가 줄 끝에 덧붙인다. DFES의 `lord_test_active`가 중립 영웅 H를 넣지 않는 것은 이 항목의 범위가 아니다(19단계 `dfes_ranges.py`).
- 통과 조건: `test_dpl.py` `ranges`(`:167~204`)에 새 단정. 「활동 영주 절: 진리표」 — 위 세 연산짜리 절을 `C = DR.Conv()`, `C.block('scripts|x|0', ops)[0]`으로 변환해 `vm.cond`로 돌린다: `x`가 V0, 505, 3124일 때 `True`, P0(슬롯 2가 0)일 때 `False`, P0(슬롯 2 = 2)일 때 `True`, 그 밖의 병종(예: 100)일 때 `False`(고치기 전: P0·슬롯 2 = 2가 `False`). 「활동 영주 절: 기록 2건」 — `main`의 `P.build(SRC, out)`이 돌려주는 기록(`rows`) 가운데 종류(`r[1]`)가 `test_active`인 것이 2건이고 모두 `scripts|game_event_simulate_battle|0`(고치기 전: 0건). `dpl_ranges.json`을 다시 만들지 않으면 `P.build`가 `PortError`로 멈춰 시험 전체가 죽는다.
- 게임 확인: DPL-G23 — 시험으로 판정(자동 전투에서 예비 영주가 이기는 판을 만들기 어렵다).
- 세이브·번호: 스크립트 내용만 바뀜.

### DPL-C19 (중) 옮겨 간 예비 영주까지 해임한다

- 묶음: 코드
- 원장·시나리오: DPL-L25 / DPL-G15
- 지금: `tools/wbmerge/dpl_dfes.py:167~169`의 `dpl_release`는 `NAME_AT` 칸의 나라 번호만 보고 `dfes_dismiss`와 `troop_set_faction … fac_commoners`를 한다. 지금 소속을 보지 않는다.
- 증거: `ev1.log` `C19`: 왕국(세력 15)으로 옮겨 간 예비 영주가 옛 나라가 무너지자 `세력 1`(평민)·`영주 표시 0`·이름 `예비 영주`가 됨.
- 바라는 동작: 무너진 나라에 지금도 속한 예비 영주만 해임한다. 다른 나라로 옮겨 간 사람은 그 나라의 영주로 남는다.
- 방법: `dpl_release`(`dpl_dfes.py:167~169`)의 매개변수 읽기 뒤, 반복 앞에 무너진 나라의 세력을 구한다: `*base(':l0', ':l7'), *get(':l8', ':l7', D.FAC)`(`dfes_state.py:121~134`의 `dfes_fall`이 같은 값을 구하는 꼴. `base`·`get`은 `dpl_dfes.py:19`가 이미 가져온다. `get`은 `:l90`을 쓴다). 반복 안, `is_between :l5 :l1 :l2`와 `store_add :l6 :l3 …` 뒤·`call_script dfes_dismiss :l6 1` 앞에 `'store_faction_of_troop :l9 :l6', 'eq :l9 :l8'`을 넣는다. 연산 이름은 `store_faction_of_troop`이다(`dpl_treaty.py:158`이 쓴다). 옮겨 간 사람의 `NAME_AT` 칸은 그대로 둔다(이름을 유지해야 한다). `:l7~:l9`는 이 스크립트가 쓰지 않는 번호다(`:l0~:l6`).
- 미치는 곳: `dpl_dfes.py:167~169`. 같은 파일: DPL-C05, DPL-C04, DPL-C20.
- 통과 조건: `test_dpl.py` `pool`의 해제 단정(`:649~651`) 뒤에 새 단정 「해제: 옮겨 간 영주는 그대로」(새 세계). 한 나라에 예비 영주 둘을 임명한 뒤 한 명의 소속을 왕국으로 바꾸고(`vm.fac_of[그 병종] = g.K[0]`) `vm.run('dpl_release', k)` → 옮겨 간 사람은 `vm.fac_of`가 `g.K[0]` 그대로, 병종 슬롯 2가 2, `NAME_AT` 칸이 그대로이고, 남아 있던 사람은 `:649~651`의 단정대로 해임된다(고치기 전: 옮겨 간 사람도 평민 세력·슬롯 2 = 0).
- 게임 확인: 없음(시험으로 판정).
- 세이브·번호: 영향 없음.

### DPL-C20 (하) 예비 영주의 옛 장비

- 묶음: 코드
- 원장·시나리오: DPL-L25 / DPL-G15
- 지금: `tools/wbmerge/dpl_dfes.py:150`은 `troop_clear_inventory :l2`만 한 뒤 정예 병종의 물건을 더하고 `:152`에서 `troop_equip_items`를 부른다. 장착 칸은 비우지 않는다.
- 증거: 코드 줄(위). 착용 칸은 0~9다: `games/mount-blade-warband.md:91`(`troop_clear_inventory`는 착용 칸(0~9)을 비우지 않고 `troop_equip_items`는 이미 찬 칸을 유지한다), `oso_const.py:110` `EQUIP_SLOTS = 10`, `omcs_cmd.py:142`(`try_for_range :l4 0 {O.EQUIP_SLOTS}`로 착용 칸을 비움).
- 바라는 동작: 다시 임명된 예비 영주가 앞선 나라의 장비를 걸치고 있지 않다.
- 방법: `:150`의 `troop_clear_inventory :l2` 앞에 `*loop(':l11', 0, 10, 'troop_set_inventory_slot :l2 :l11 -1')`(0~9 열 칸. `:l11`은 바로 뒤 반복이 다시 쓰는 변수라 겹치지 않는다).
- 미치는 곳: `dpl_dfes.py:150`. 시험 해석기는 이 연산을 이미 안다(`test_oso.py:422~425`의 `troop_set_inventory_slot`, `:440~441`의 `troop_clear_inventory`는 칸 10 미만을 남긴다. 가방은 `vm.inv[(병종, 칸)]`). 더할 것이 없다. 같은 파일: DPL-C05, DPL-C04, DPL-C19.
- 통과 조건: `test_dpl.py` `pool`에 새 단정 「임명: 옛 장비를 벗김」(새 세계). 임명될 예비 영주 병종 `t`에 `vm.inv[(t, 0)]`과 `vm.inv[(t, 9)]`를 심고(값은 `[물건 번호, 0, 1]`, 물건 번호는 `next(iter(vm.items))`) 임명(`:612~660`이 `dpl_pool_day`로 임명시키는 꼴)한 뒤 `all((t, j) not in vm.inv for j in range(10))`(고치기 전: 칸 0·9가 남는다. `0~8`만 비우면 칸 9가 남아 실패한다).
- 게임 확인: DPL-G15 — 새 가신 영주 부대와 만나 대화 화면에서 장비가 그 나라 정예 병종과 같은지.
- 세이브·번호: 영향 없음.

DPL-T01(확인 창·영주를 고른 상태의 배치 검사)과 DPL-T02(목록 줄·글자의 알림 구역 검사)는 지시서 2의 화면 항목이 적용된 뒤에야 통과하는 단정이라 2절로 옮겼다. DPL-T01의 넷은 V034(외교 확인 창), DPL-U02(영주를 고른 상태), DPL-U05(쪽 넘김), V047(규칙 확인 창)의 통과 조건에, DPL-T02의 구역 검사는 V062의 방법과 통과 조건에 있다.

### DPL-T03 (중) 결함을 넣어도 통과하는 단정

- 묶음: 코드(시험)
- 원장·시나리오: DPL-L11·L21·L27·L30 / 없음
- 지금: `tools/wbmerge/test_dpl.py` `files`의 「기존 병종 그대로」(`:969`)는 `or` 뒤쪽(앞 100줄)만으로 참이 된다. 「대화 8줄」(`:977`)은 선물 줄 수를 `>= 4`로 본다(지금 8줄). `rules`의 「P4 멜리틴도」(`:388`)는 X-C03 뒤 관계 값이 없어 `else True`로 통과한다. `colors`의 문턱(`:947~948`)은 `>= 18`·`< 50`이다.
- 증거: 코드 줄(위). `tmp_DPL\t03.py`를 `build\final2\base\base19`에 돌린 출력: `앞 절 True 뒤 절 True`, `다른 줄 수 0`, 선물 줄 이름 8개(`dlga_lord_talk:dpl_gift_lord_1000`·`_3000`, `dlga_dpl_gift_lord:lord_pretalk.1`·`.0`, 귀부인 쪽 같은 넷). 색의 실제 값은 `build\final2\g1b\scratch\DPL\col.py`: 가장 가까운 색차 18.55, 밝기 54.1.
- 바라는 동작: 네 단정이 정확한 값을 본다.
- 방법: (가) 「기존 병종 그대로」의 `or T1[2:102] == T0[2:102]`를 지운다(앞 절이 지금도 참이다). (나) 「대화 8줄」의 `>= 4`를 `== 8`로(지시서 1 끝의 선물 줄은 선택지 4 + 답 4. 지시서 2의 R2-WB12가 답 줄 둘을 더하며 이 단정을 10으로 고친다). (다) 「P4 멜리틴도」: `rules`의 P4 사례에서 `vm.run('dpl_rules')` 앞에 `Mn = g.nation(DD.KEY['melitine'])`, `g.rel(Mn, J, 0)`을 넣고 `:388`을 `check((Mn, J) in vm.wars(), f'P4 멜리틴도 {vm.wars()}')`로 바꾼다. 「P4 원정대」(`:387`, X-C03 뒤)는 멜리틴이 국가여도 해석기에서 전쟁 호출이 관계를 바꾸지 않으므로 그대로 통과한다. (라) `:947`을 `>= 18.5`, `:948`을 `>= 54`로 문서 주장과 같게.
- 미치는 곳: `test_dpl.py`. 색 문턱을 올려도 `dpl_colors.py`의 색은 통과한다(18.55, 54.1).
- 통과 조건: 네 단정이 지금 코드에서 통과하고, 결함을 넣으면 각각 실패한다(지금은 넷 다 통과한다): (가) 생성 결과 `troops.txt`의 150번째 줄을 바꿈, (나) 선물 답 줄 하나를 뺌, (다) P4의 `DD.EXPED`에서 멜리틴을 뺌, (라) `dpl_colors.py`의 색 하나를 가장 가까운 색과 18.2 거리로 바꿈. 결함은 확인만 하고 되돌린다.
- 게임 확인: 없음.
- 세이브·번호: 영향 없음.

### DPL-T04 (중) 단정이 없는 경계

- 묶음: 코드(시험)
- 원장·시나리오: DPL-L04·L06·L07·L09·L11·L12·L17·L21·L25·L30 / DPL-G07, DPL-G09~G11, DPL-G18
- 지금: `tools/wbmerge/test_dpl.py:33~35`의 해석기는 원본 전쟁·강화·영지 양도 스크립트를 빈 것으로 둔다. 아래 경계에 단정이 없다(ITEMS 원문의 목록).
- 증거: `test_dpl.py` 전문(1007줄)에서 해당 단정이 없음을 읽어 확인.
- 바라는 동작: 아래 경계마다 단정이 하나 이상 있다.
- 방법: 지시서 1에서 넣는 단정은 다섯이다(모두 지금 코드에서 통과하는 회귀 막이).
  1. 「공물 끝값」(`screen`의 강화 조건 화면): `+5천`을 11번 눌러 `TERMS_GOLD == 50000`, `-5천`을 21번 눌러 `-50000`(`dpl_ui.py:212`).
  2. 「현황의 외교 규칙 버튼」(`screen`): `prsnt_dfes`를 불러 `외교 규칙` 버튼(`dpl_patch.py:227~229`, `D.S` 슬롯 55에 번호가 든 요소)을 누르면 `FROM`(슬롯 29)이 1이고 `prsnt_dpl_rules`가 열린다. 그 상태에서 규칙 화면의 요소 21과 Esc가 각각 `prsnt_dfes`를 연다(Esc는 `test_dfes.py:1672~1674`처럼 `vm.key`로).
  3. 「거부: 변수가 3000을 넘는 입력」(`main`의 거부 입력 반복): `SRC` 사본의 `variables.txt`에 줄을 더해 3001개로 만든 입력에서 `P.build`가 `PortError`(`dpl_patch.py:44`의 `len(N['var']) > DD.BASE`, `dpl_data.py:6` `BASE = 3000`).
  4. 「훅 셋의 결속」(`files`): 생성 결과 `scripts.txt`에서 `randomly_start_war_peace_new`의 끝 연산이 `call_script dpl_daily :l0`, `diplomacy_start_war_between_kingdoms`의 끝이 `call_script dpl_join :l0 :l1 :l2`, `npc_decision_checklist_party_ai`의 끝이 `call_script dpl_order_ai :l0`이고, 세 스크립트의 첫 연산이 DPL-C14의 `증거`에 적은 것과 같다.
  5. 「예비 영주가 바닥나면 임명 없음」(`pool`, 새 세계): 예비 영주 120명(`DD.N_POOL`)의 `NAME_AT` 칸을 모두 0이 아닌 값으로 채운 뒤 `vm.run('dpl_pool_day')` → 영주 수가 그대로이고 예외가 없다.
  - 지시서 2의 항목으로 옮긴 것: 제안 메뉴의 단계(U16), 선물 답의 돈 부족 갈래(R2-WB12), 기부 줄 조건(R2-WB03·R2-WB24), 확인 창의 `취소`·Esc(V034). 선물 줄의 조건 세 경우는 DPL-C11에, DFES를 끈 상태의 P4는 X-C03에 있다.
- 미치는 곳: `test_dpl.py`. 원본 스크립트를 실제로 돌리는 것은 하지 않는다(해석기가 원본 전체를 흉내 내지 못한다). 명예·휴전 칸의 원본 쪽 결과는 게임 확인(DPL-G07)으로 본다.
- 통과 조건: 고치기 전에는 `test_dpl.py`에서 위 다섯 단정 이름이 검색되지 않는다. 고친 뒤에는 검색되고 시험이 통과한다. 다섯은 지금 코드에서도 참이어야 한다(단정이 없던 자리를 채우는 것이다). 하나라도 거짓이면 코드를 고치지 말고 멈춰 보고한다.
- 게임 확인: DPL-G07(선전포고 뒤 휴전 칸·명예).
- 세이브·번호: 영향 없음.

## 2. 화면

좌표는 1000 x 750 기준이다. 알림 구역은 x 20~360, y 85~190이고, 침범이 아니려면 상자의 왼쪽 끝이 360 이상이거나 아래 끝이 190 이상이거나 위 끝이 85 이하여야 한다(`test_oso.py:2794~2797`). 버튼 글자 폭은 버튼 폭의 78% 이하(`test_dfes.py:1488~1512`), 글자 폭은 `test_dfes.width`(한글 18, 빈칸 8, 나머지 9. `:1483~1485`)로 잰 값이다.

이 절은 지시서 2에서 적용한다(지시서 1의 1절이 모두 적용된 뒤). 통과 조건의 `show`·`press`·`slot`·`layout`은 `test_dpl.py` `screen` 안의 도우미(`:805~822`, `:139~163`)이고, `TO`는 `test_oso`, `O`는 `oso_ui`, `TD`는 `test_dfes`다. `test_dpl.py`의 가져오기에 `TO`·`O`가 없으면 `import test_oso as TO  # noqa: E402`, `import oso_ui as O  # noqa: E402`를 더한다.

### V034 (상) 선전포고 확인 창 아래 화면이 비치고 눌린다 (DPL-U01을 여기에 합침)

- 묶음: 화면
- 원장·시나리오: DPL-L09 / DPL-G25, DPL-G07
- 지금: `tools/wbmerge/dpl_ui.py:165`가 본문(카드·나라 줄·버튼·하단 바)을 다 만든 뒤 확인 창을 덧그린다. 이벤트(`:168~181`)는 확인 상태를 가리지 않고 모든 요소를 받는다. 확정(`:178`의 요소 40)은 전쟁 여부를 다시 보지 않는다. `K['frame']`(`:77~80`)은 `O.frame`을 `foot=True` 없이 불러 하단 바 띠 번호를 남기지 않는다.
- 증거: `ev2.log` `U01/V034`: 확인 상태에서 요소 11~14·21~23·30~32와 나라 줄 6개가 그대로 있고, `layout` 겹침 3건(`불가침`·`무역`·`방위`와 창의 `확인` 버튼 `(270, 264, 729, 309)`), 창이 뜬 채 요소 11을 누르면 사절이 나가고(`사절 16 종류 1`), 나라 줄을 누르면 대상이 바뀌고(`고른 나라 14`), 이미 전쟁 중(관계 −20)인데 요소 40이 전쟁을 부른다(`[(14, 16)]`). 캡처 `build\final2\shots\G2\T2_DPL-G25_declare_confirm_overlap.png`·`T2_DPL-G25_confirm_target_changed_to_war_nation.png`, `build\final2\logs\G2_obs.md` 176~180·265행.
- 바라는 동작: 확인 창이 떠 있는 동안 본문과 하단 버튼·하단 바 띠가 없다. 누를 수 있는 것은 `확인`·`취소`뿐이고 Esc는 `취소`와 같다. `확인`은 그 나라가 아직 전쟁 중이 아니고 플레이어가 국왕일 때만 선전포고한다.
- 방법: (1) `main_screen`의 불러오기 블록을 `머리 + 틀 + 제목` 다음에 `tri(['eq :l63 1', 확인 창], [본문 전체와 하단 버튼])`으로 바꾼다(DFES 설정 화면 `dfes_ui.py:636`과 같은 꼴). (2) `K['frame']`이 `O.frame(mesh, place, title_ic, foot=True)`를 부르게 하고 확인 갈래에서 `overlay_set_alpha {O.FOOT_L} 0`으로 띠를 숨긴다(`oso_ui.py:72~73`, `:116~117`과 같은 연산). (3) 이벤트 블록 머리에서 `POP`을 읽어, 1이면 요소 40·41만 견준다. (4) 요소 40: `POP`을 0으로 한 뒤 `call_script dpl_ruler`의 `reg0`이 1이고 `store_relation`(플레이어 나라와 `:l61`)이 0 이상일 때만 원본 전쟁 스크립트를 부른다. (5) Esc(`:166`)는 지금처럼 `POP`이 1이면 0으로 하고 다시 그린다(그대로). 상태는 지금 쓰는 슬롯 21(`POP`)에 그대로 담는다. `K['frame']`은 네 화면이 함께 쓰므로 `foot=True`로 바꿔도 띠를 숨기는 것은 확인 갈래뿐이다(`FOOT_L`은 `:l89`, 화면들이 쓰지 않는 번호 `oso_ui.py:19`).
- 미치는 곳: `dpl_ui.py`. 같은 파일: 0-3 표(V056·DPL-U04보다 먼저). `screen`의 선전포고 확인 단정(`:863~865`)과 DPL-C10의 「선전포고 확인 글」은 그대로 통과해야 한다. 원본 전쟁 스크립트 끝의 `dpl_join` 훅은 건드리지 않는다.
- 통과 조건: `test_dpl.py` `screen`의 새 단정(플레이어 국왕, 대상 나라를 고른 뒤 `vm.tslots[(S0, DD.POP)] = 1`, `show(MAIN)`). 「확인 창: 본문 없음」 — `all(slot(i) == -1 for i in (11, 12, 13, 14, 21, 22, 23, 30, 31, 32))`이고 나라 줄 요소(`DD.UI + ROWUI + 자리`)가 모두 −1, `slot(40)`·`slot(41)`만 −1이 아니다(고치기 전: 본문 요소가 그대로 있다). 「확인 창 배치」 — `layout(vm, '외교 확인 창')`이 0건(고치기 전: `불가침`·`무역`·`방위`와 창 버튼의 겹침 3건). 「확인 창: 취소」 — 요소 41을 누르면 `POP` 0, `vm.wars() == []`. 「확인 창: Esc」 — `vm.key = 1`로 실행 블록을 돌리면(`test_dfes.py:1672~1674`의 꼴) `POP` 0이고 화면이 닫히지 않는다. 「확인: 이미 전쟁 중이면 선전포고 없음」 — `POP` 1에서 그 나라와의 관계를 −20으로 두고 요소 40 → `vm.wars() == []`(고치기 전: 전쟁 호출 1). 「확인: 국왕이 아니면 선전포고 없음」 — `vm.fslots[(g.PSF, 11)] = -1`에서 요소 40 → `vm.wars() == []`.
- 게임 확인: DPL-G25 — 확인 창 아래에 나라 줄·버튼·하단 바가 보이지 않는지, 줄이 있던 자리를 눌러도 대상이 바뀌지 않는지, Esc가 창만 닫는지. 캡처 한 장.
- 세이브·번호: 새 레코드 없음.

### V056 (중) 사절이 나가 있으면 `선전포고`가 사라진다

- 묶음: 화면
- 원장·시나리오: DPL-L06·L09 / DPL-G07
- 지금: `tools/wbmerge/dpl_ui.py:154~159`의 `acts`에서 `b_war`(`:159`, 가운데 x 830, y 206, 폭 180)가 "사절이 나가 있지 않음" 갈래 안, 조약 버튼과 같은 자리에 있다. `test_dpl.py:857`은 사절 중 요소 21이 없음을 단정한다.
- 증거: `ev2.log` `V056`: 사절 대상 15, 고른 나라 16에서 `선전포고(21) False 조약(11) False`. `build\final2\logs\G2_obs.md` 185행.
- 바라는 동작: 사절이 나가 있어도 전쟁 중이 아닌 나라에는 `선전포고`가 보인다. 조약·강화 버튼은 지금처럼 사절 글로 바뀐다.
- 방법: `acts`를 "사절 글 / 강화 버튼 / 조약 버튼 넷"의 세 갈래와, 그 뒤에 따로 두는 `iff(상태가 5가 아님, b_war)`로 나눈다. 상태(`dpl_status`)는 사절 갈래 밖에서 먼저 구해 둔다. 사절 글(`d_envoy`, x 530, y 270)과 `b_war`(740~920, 206~242)는 겹치지 않는다. 사절이 가 있는 그 나라에 선전포고하는 것도 막지 않는다(돌아온 사절은 DPL-C07의 `n_void`로 끝난다).
- 미치는 곳: `dpl_ui.py`. 단정: `test_dpl.py:857`을 `slot(11) == -1 and slot(21) != -1`로 바꾼다.
- 통과 조건: `test_dpl.py` `screen`의 사절 중 단정(`:857`)을 「사절 중: 선전포고는 보임」으로 바꾼다 — 사절이 다른 나라에 가 있고 전쟁 중이 아닌 나라를 고른 상태에서 `slot(11) == -1 and slot(21) != -1`(고치기 전: `slot(21) == -1`). 그 상태의 `layout(vm, '외교(사절 중)')`이 0건.
- 게임 확인: DPL-G07 — 사절을 보낸 직후 다른 나라를 골라 `선전포고`가 보이는지.
- 세이브·번호: 영향 없음.

### V052 (중) 고른 나라와 `전쟁`이 같은 붉은색이다

- 묶음: 화면
- 원장·시나리오: DPL-L15 / DPL-G01
- 지금: `tools/wbmerge/dpl_ui.py:102~104`의 `st_text`가 상태 5(전쟁)에 `O.RED`를 준다. 고른 나라 이름도 `O.RED`다(`:128`).
- 증거: 캡처 `build\final2\shots\G2\X_T2_selected_row_red.png`, `T2_DPL-G25_declare_confirm_overlap.png`(고른 `살레온 왕국`과 바쿠스 줄의 `전쟁`이 같은 색).
- 바라는 동작: 붉은 글자는 고른 줄에만 쓰인다(R21). `전쟁`은 다른 색으로 구분된다.
- 방법: `:104`의 `O.RED if i == 5`를 호박색 `0x9A4800`으로 바꾼다. DFES 화면이 `쇠퇴`에 쓰는 값과 같다(`dfes_ui.py:20` `AMBER`). `dpl_ui.py` 머리에 같은 값의 상수를 둔다(`dfes_ui`를 불러오지 않는다).
- 미치는 곳: `dpl_ui.py`. `st_text`는 나라 목록과 오른쪽 상세(`우리 쪽과: …`) 두 곳에 쓰이므로 둘 다 바뀐다. 강화 조건 화면의 붉은 글자(`:199`·`:202`·`:205`, 주는 돈·고른 영지)는 "고른 것"이라 그대로. 색을 단정하는 시험은 `test_dpl.py`에서 `RED`로 검색해 확인.
- 통과 조건: 생성 결과 `prsnt_dpl`의 불러오기 블록에서 `st5` 글자 뒤의 `overlay_set_color` 값이 `0x9A4800`(지금 `0xAA2200`). 해석기로는 전쟁 중인 나라가 있는 판에서 `st5` 오버레이의 색을 읽는다.
- 게임 확인: DPL-G01 — 전쟁 중인 나라 줄을 고르지 않은 채와 고른 채로 한 장씩.
- 세이브·번호: 영향 없음.

### DPL-U04 (하) 외교 화면 나라 17번째 줄부터 알림 구역에 든다

- 묶음: 화면
- 원장·시나리오: DPL-L15 / DPL-G26, DPL-G16
- 지금: `tools/wbmerge/dpl_ui.py:126`이 나라 줄을 간격 26으로 `y = 604 − 26 x 순번`에 놓는다(줄 그림은 `y − 5`, x 58, 폭 434). 줄 수 상한이 없다(플레이어 나라 1 + 왕국 5 + DFES 국가 13 = 19).
- 증거: `ev2.log` `U04 외교: 나라 19줄`: `줄 수 19`, 구역에 든 줄 `(58, 183, 491, 207)`, `(58, 157, 491, 181)`, `(58, 131, 491, 155)`, 구역 안 글자 9개, `layout 지적: []`.
- 바라는 동작: 나라 줄과 그 글자가 알림 구역에 들지 않는다. 17번째부터는 다음 쪽에서 본다.
- 방법: 한 쪽 16줄(16번째 줄 그림의 아래 끝 `604 − 26 x 15 − 5 = 209`, 190 이상)로 쪽을 나눈다. 쪽 번호는 슬롯 33(`PAGE`, 0부터). 지역 변수는 `main_screen`이 쓰지 않는 `:l64`(쪽), `:l65`(전체 수), `:l66`·`:l67`(임시)을 쓴다(지금 `:l0~:l35`, `:l60~:l63`).
  1. 불러오기 블록, 나라 줄 반복(`:126`) 앞: 같은 조건의 반복으로 전체 수를 먼저 센다(`assign :l65 0`, `*realms(':l66', ':l67', 'val_add :l65 1')`). `troop_get_slot :l64 {S} 33`, `store_mul :l66 :l64 16`, `*iff('ge :l66 :l65', 'assign :l64 0', f'troop_set_slot {S} 33 0')`(나라가 줄어 쪽이 범위를 넘으면 그 자리에서 1쪽으로. 다시 그리기를 부르지 않는다).
  2. 나라 줄 반복: 순번 `:l0`은 지금처럼 나라마다 1씩 올리되, `:l64 x 16 <= :l0 < :l64 x 16 + 16`인 나라만 그린다. 줄 자리는 `:l0 − :l64 x 16`으로 계산한다(y, 요소 자리 `UI + ROWUI + 자리`, 세력 칸 `ROWF + 자리`).
  3. 반복 뒤, 왼쪽 카드 아래: `:l65 > 16`일 때 `l_page`(x 372, y 146, 크기 800, `reg1` = `:l64 + 1`, `reg2` = `(:l65 + 15) / 16`). `:l64 > 0`일 때만 `이전`(가운데 x 398, y 100, 폭 60, 요소 42). `(:l64 + 1) x 16 < :l65`일 때만 `다음`(x 462, y 100, 폭 60, 요소 43). 문구는 있는 `b_prev`·`b_next`(`:203`이 쓰는 것)를 쓴다.
  4. 이벤트(`:168~181`): 요소 42는 `PAGE − 1`(0 미만이면 0)을, 43은 `PAGE + 1`을 슬롯 33에 적고 `start_presentation {MAIN}`. 줄 찾기 반복(`:180`의 `loop(':l3', 0, 20, …)`)은 `0, 16`으로 줄인다.
  5. `dpl_patch.py:180`의 야영 줄 결과에 `troop_set_slot {S} 33 0`을 더한다(야영 메뉴에서 새로 열면 1쪽). 강화 조건·전령·규칙 화면에서 돌아올 때는 쪽을 유지한다.
  - 줄 간격을 줄이지 않는 까닭: 19줄을 넣으려면 간격 22가 필요한데 줄 그림 높이가 24라 겹친다.
- 미치는 곳: `dpl_ui.py`(V034의 본문 갈래 안에 들어간다. 확인 창 상태에서는 쪽 버튼도 없다), `dpl_patch.py:180`, `dpl_data.py`(상수 `PAGE = 33`), `dpl_ui.py`의 `TEXTS2`(`l_page`). 자리 계산: `이전` 368~428, `다음` 432~492(카드 오른쪽 끝 500 안, 왼쪽 끝 368 >= 360), 글자 폭 36 <= 60 x 0.78 = 46.8, 폭 60 >= 50(R12). 요소 42·43은 이 화면이 쓰지 않는 번호다(11~14, 20~23, 30~32, 40·41, 줄은 50~). `screen`의 「…12줄」 단정(`:847`, `n_rows == 1 + 5 + 6`)은 12줄이라 그대로. R2-WB21의 바탕판과 같은 16줄 기준을 쓴다. 고른 나라가 다른 쪽에 있어도 오른쪽 상세는 그대로 보인다.
- 통과 조건: `test_dpl.py` `screen`의 새 단정(새 세계, 플레이어 국왕, DFES 세력 13개를 모두 `g.nation(k)`로 국가로 만들어 나라 19개. 줄 수는 `:847`이 세는 방법 그대로). 「외교 19줄: 1쪽 16줄」 — `show(MAIN)` 뒤 줄 16, `slot(43) != -1`, `slot(42) == -1`(고치기 전: 줄 19, 쪽 버튼 없음). 「외교 19줄: 2쪽 3줄」 — 요소 43을 누른 뒤 줄 3, `slot(42) != -1`, `slot(43) == -1`. 「외교 2쪽: 줄을 고르면 그 나라」 — 2쪽 첫 줄을 누르면 `SEL`이 17번째 나라. 「외교: 나라가 줄면 1쪽」 — 슬롯 33이 1인 채 DFES 국가를 6개로 줄이고 `show(MAIN)` → 슬롯 33이 0, 줄 12. 「외교: 야영에서 열면 1쪽」 — 슬롯 33을 1로 두고 `menus.txt`의 야영 줄(`U.CAMP_OPT`) 결과 블록을 `vm.ops`로 돌리면 슬롯 33이 0. 1쪽·2쪽에서 `layout`이 0건. 알림 구역 검사는 V062가 켠 뒤 이 상태들에도 돈다.
- 게임 확인: DPL-G26 — 치트로 DFES 국가를 11개 이상 세운 판에서 1쪽·2쪽 캡처. 못 만들면 시험으로 판정하고 그렇게 적는다.
- 세이브·번호: 새 슬롯 33(0 = 1쪽). 새 문구 `l_page`.

### DPL-U05 (하) 전령 화면이 영주 24명까지만 그린다 (전령 화면의 구역 침범 포함)

- 묶음: 화면
- 원장·시나리오: DPL-L13 / DPL-G12·G13, DPL-G26
- 지금: `tools/wbmerge/dpl_ui.py:236`의 `'!ge :l0 24'`로 24명에서 멈춘다. 자리는 `:238`의 열 = 순번 // 12, `y = 600 − (순번 % 12) x 38`이라 열마다 12번째 줄(y 182, 줄 그림 177~201)이 알림 구역에 든다. 넘김이 없다.
- 증거: `ev2.log` `U04/U05 전령: 영주 30명`: `줄 24`, `쪽 넘김 버튼 []`, 구역에 든 줄 `(62, 177, 481, 201)`, 구역 안 글자 `예비 영주`·`자유 행동`.
- 바라는 동작: 영주가 몇 명이든 모두 명령할 수 있고, 줄과 글자가 알림 구역에 들지 않는다.
- 방법: 한 쪽 22명(열 2개 x 11줄. 11번째 줄 그림의 아래 끝 `600 − 38 x 10 − 5 = 215`). 쪽 번호는 슬롯 34(`LPAGE`, 0부터). 지역 변수는 `lords_screen`이 쓰지 않는 `:l62`(쪽), `:l63`(전체 수), `:l64`·`:l65`(임시)를 쓴다(지금 `:l0~:l14`, `:l61`).
  1. 불러오기 블록: 그리는 반복 앞에, 같은 조건(`:236~237`에서 `'!ge :l0 24'`만 뺀 것)으로 전체 수 `:l63`을 먼저 센다. `troop_get_slot :l62 {S} 34`, `store_mul :l64 :l62 22`, `*iff('ge :l64 :l63', 'assign :l62 0', f'troop_set_slot {S} 34 0')`.
  2. 그리는 반복: `'!ge :l0 24'`를 지운다. 순번 `:l0`은 조건을 지난 영주마다 1씩 올리고, `:l62 x 22 <= :l0 < :l62 x 22 + 22`인 영주만 그린다. 자리 `p = :l0 − :l62 x 22`, 열 `p // 11`, 줄 `p % 11`(`:238`의 `12`를 `11`로), 요소 `UI + p`, 병종 칸 `ROWF + p`.
  3. `:l63 > 22`일 때 `l_page`(x 372, y 146, 크기 800, `reg1` = `:l62 + 1`, `reg2` = `(:l63 + 21) / 22`). `:l62 > 0`일 때만 `이전`(가운데 x 400, y 100, 폭 60, 요소 42). `(:l62 + 1) x 22 < :l63`일 때만 `다음`(x 466, y 100, 폭 60, 요소 43).
  4. 이벤트(`:249~253`)의 `tri`에 갈래 둘을 더한다: `m(42, …)`는 `LPAGE − 1`(0 미만이면 0)을, `m(43, …)`은 `LPAGE + 1`을 슬롯 34에 적고 `start_presentation {LORDS}`. 줄 찾기 반복(`:252`의 `loop(':l3', 0, 24, …)`)은 `0, 22`로.
  5. 외교 화면의 요소 30(`:175`)이 `LSEL`을 −1로 할 때 슬롯 34도 0으로 한다(전령 화면을 새로 열면 1쪽).
- 미치는 곳: `dpl_ui.py`, `dpl_data.py`(상수 `LPAGE = 34`). 요소 42·43은 이 화면이 쓰지 않는 번호다(줄 0~21, 명령 30~33, 40·41). DPL-U02의 명령 버튼 자리(가운데 x 660·850)와 겹치지 않는다(`다음`의 오른쪽 끝 496). `screen`의 전령 단정(`:906~911`)은 그대로 통과해야 한다.
- 통과 조건: `test_dpl.py` `screen`의 새 단정(새 세계, 플레이어 국왕, 플레이어 나라 소속이고 부대가 있는 영주 30명을 `:906~911`이 영주를 만드는 꼴로 만든다). 「전령 30명: 1쪽 22줄」 — `show(LORDS)` 뒤 줄 요소(`DD.UI + 0~21`)가 22개, `slot(43) != -1`, `slot(42) == -1`(고치기 전: 줄 24, 쪽 버튼 없음). 「전령 30명: 2쪽 8줄」 — 요소 43 뒤 줄 8, `slot(42) != -1`, `slot(43) == -1`. 「전령 2쪽: 명령」 — 2쪽 첫 줄을 고르고 요소 31(나를 따르라)을 누르면 23번째 영주 부대의 `vm.parties[부대]['slots'][DD.ORDER_SLOT] == DD.ORD_FOLLOW`(`ORDER_SLOT`은 X-C01 뒤 903이다. 숫자를 적지 않고 상수를 쓴다). 「전령: 새로 열면 1쪽」 — 슬롯 34를 1로 두고 외교 화면의 요소 30을 누르면 0. 두 쪽에서 `layout`이 0건.
- 게임 확인: DPL-G12 — 영주가 있는 판(T1 세이브에 1명)에서 고르기·명령. 23명 이상은 시험으로 판정.
- 세이브·번호: 새 슬롯 34(0 = 1쪽).

### DPL-U02 (중) 전령 명령 버튼에 글자가 들어가지 않는다

- 묶음: 화면
- 원장·시나리오: DPL-L13 / DPL-G26, DPL-G13
- 지금: `tools/wbmerge/dpl_ui.py:245`가 명령 버튼 넷을 `zip(range(4), (580, 720, 860, 440))`, y 100, 폭 130에 둔다. 넷째(`거점 주변 순찰`)가 맨 왼쪽이다.
- 증거: `ev2.log` `U02`: `버튼 글자 폭 가까운 거점으로 134/130`, `거점 주변 순찰 124/130`(한도 101.4). 넷의 가운데 x 580, 720, 860, 440. 캡처 `build\final2\shots\G2\DPL-S17_T1_lord_selected_four_orders.png`, `build\final2\logs\G2_obs.md` 361행.
- 바라는 동작: 네 버튼의 글자가 버튼 안에 온전히 보이고, 명령 번호 순서(자유 행동, 나를 따르라, 가까운 거점으로, 거점 주변 순찰)대로 왼쪽 위부터 놓인다.
- 방법: 두 줄 두 칸으로 놓는다. 폭 180(가장 긴 글자 134 <= 180 x 0.78 = 140.4), 높이 36. 윗줄 y 146: `o0` 가운데 x 660, `o1` x 850. 아랫줄 y 100: `o2` x 660, `o3` x 850. 요소 번호 30~33은 그대로. 한 줄로 두지 않는 까닭: 네 글자에 필요한 폭의 합(103 + 126 + 172 + 159 = 560)에 간격을 더하면 x 360~950을 꽉 채워 카드 끝에 닿는다.
- 미치는 곳: `dpl_ui.py`. **DPL-U05 뒤에 적용한다**(열마다 12줄이면 12번째 줄 177~201이 윗줄 버튼 146~182와 겹친다. 11줄이면 줄 아래 끝 215). 자리: 570~750, 760~940(카드 50~950 안, 왼쪽 끝 570 >= 360이라 알림 구역 밖). R2-WB21의 바탕판 아래 끝 207보다 아래.
- 통과 조건: `test_dpl.py` `screen`의 새 단정(영주 한 명을 만들어 `LSEL`에 넣고 `show(LORDS)`). 「전령 고름 배치」 — `layout(vm, '전령 고름')`이 0건(고치기 전: 버튼 글자 폭 2건 — `가까운 거점으로` 134/130, `거점 주변 순찰` 124/130). 「전령 명령 버튼 자리」 — 요소 30~33 오버레이의 `vm.ovpos`가 차례로 (660, 146), (850, 146), (660, 100), (850, 100)(고치기 전: x 580, 720, 860, 440에 y 100).
- 게임 확인: DPL-G26 — 영주를 고른 화면 캡처에서 네 버튼 글자가 잘리지 않는지.
- 세이브·번호: 영향 없음.

### R2-WB21 (하) 나라 목록과 영주 목록 뒤에 어두운 바탕판이 없다

- 묶음: 화면
- 원장·시나리오: DPL-L13·L15 / DPL-G01, DPL-G12
- 지금: `tools/wbmerge/dpl_ui.py:126`(나라 줄)·`:239`(영주 줄) 앞에 `O.list_well`이 없다. DFES 현황은 `dfes_ui.py:244`·`:248`에서 깐다. `O.list_well`(`oso_ui.py:47~62`)은 줄 높이를 상수 `ROW_H`(34, `oso_const.py:225` 주석)로 계산하는데 외교 화면의 줄 그림은 크기 720이라 높이 24다(`dpl_ui.py:88~90`).
- 증거: 캡처 `build\final2\shots\G2\DPL-S07_T3_not_king.png`, `DPL-S16_T1_lord_list_no_selection.png`(양피지 위에 줄만 놓임). 규칙 R6.
- 바라는 동작: 두 목록 뒤에 DFES 현황과 같은 어두운 바탕판이 있다. 바탕판은 알림 구역에 들지 않는다.
- 방법: (1) `O.list_well`에 `row_h=ROW_H` 인자를 더해 높이 계산의 `ROW_H` 자리에 쓴다(기본값이 같아 OSO·DFES 출력은 그대로). (2) 외교 화면: 줄 반복 앞에 `O.list_well(mesh, place, None, 604, 16, 26, x=58, w=434, dy=-5, row_h=24)`. 판은 x 52~498, y 201~629(아래 끝 201 >= 190, 위 끝 629 < 머리글 선 632). (3) 전령 화면: DPL-U05의 세는 반복 뒤, 전체가 1 이상일 때 왼쪽 열 `O.list_well(mesh, place, None, 600, 11, 38, x=62, w=420, dy=-5, row_h=24)`(x 56~488, y 207~625), 이 쪽에 12명 이상일 때 오른쪽 열 `x=512`(x 506~938). 위 끝 625 < 선 630. 영주가 없으면 판을 깔지 않는다(빈 안내 `l_none`이 흐린 글자라 어두운 판 위에서 안 보인다). 줄 수가 달라도 판 높이를 한 쪽 분량으로 고정하는 것은 DFES 현황(7줄 고정)과 같다.
- 미치는 곳: `oso_ui.py`(인자 하나, 같은 파일: V035), `dpl_ui.py`. DPL-U04·DPL-U05 뒤에 적용(쪽당 줄 수가 정해져야 한다). `test_oso.py:2776~2797`의 목록 바탕 검사 기준으로 구역 밖. `O.list_well`을 부르는 다른 곳은 인자를 주지 않으므로 그대로(`tools/wbmerge/`에서 `list_well(`로 검색해 확인).
- 통과 조건: `test_dpl.py` `screen`의 새 단정. 「외교 목록 바탕」 — `show(MAIN)` 뒤 `TO.mesh_boxes(vm)`에 이름이 `목록 바탕`으로 시작하는 것이 1개이고 자리가 x 52~498, y 201~629(고치기 전: 0개). 「전령 목록 바탕」 — 영주 1명에서 1개, x 56~488, y 207~625. 영주 0명에서 0개. OSO·DFES 생성 결과는 이 항목 앞뒤로 같다(`build\final2\base`의 해당 단계 입력으로 앞뒤 출력을 `diff -r`). 알림 구역 검사는 V062가 켠다(바탕판의 아래 끝 201·207은 190 이상이라 걸리지 않는다).
- 게임 확인: DPL-G01·G12 — 두 화면 캡처에서 바탕판과 줄 끝이 맞는지(R6), 글자가 줄 안쪽에 있는지(R13).
- 세이브·번호: 영향 없음.

### R2-WD04 (하) 전령 화면의 `Esc: 닫기`가 실제와 다르다

- 묶음: 화면
- 원장·시나리오: DPL-L13 / DPL-G12
- 지금: `tools/wbmerge/dpl_ui.py:246`이 `esc`(`Esc: 닫기`, `:33`)를 보이는데 `:247`의 Esc는 외교 화면으로 돌아간다.
- 증거: 캡처 `build\final2\shots\G2\DPL-S16_T1_lord_list_no_selection.png`, `build\final2\logs\G2_obs.md` 54행(`외교로` → 외교 화면).
- 바라는 동작: 안내가 `Esc: 외교로`다.
- 방법: `:246`의 `text('esc', …)`를 새 문구 `l_esc`로 바꾼다(0-2).
- 미치는 곳: `dpl_ui.py`. 글자 폭 98(가운데 x 500, 451~549)은 `b_back`(80~240)·`done`(760~920)과 겹치지 않는다.
- 통과 조건: 해석기로 전령 화면을 불러오면 글자 `Esc: 외교로`가 있고 `Esc: 닫기`가 없다(지금 반대).
- 게임 확인: DPL-G12 — 안내 글과 Esc 동작이 같은지.
- 세이브·번호: 새 문구 1개.

### V062 (중) 규칙 밑글과 강화 조건 안내가 알림 구역에 걸친다

- 묶음: 화면
- 원장·시나리오: DPL-L07·L17 / DPL-G14, DPL-G27
- 지금: `tools/wbmerge/dpl_ui.py:267`이 `r_pool_note`를 (90, 190), `r_note`를 (90, 160)에, `:207`이 `t_hint`·`t_hint2`를 가운데 (500, 90)에 둔다.
- 증거: `ev2.log` `V062/U03`: 규칙 `(90, 685, 190)`·`(90, 693, 160)`, 강화 조건 `(284, 716, 90)`·`(351, 649, 90)`(왼쪽 끝, 오른쪽 끝, y) — 모두 x 360 미만에서 시작해 y 85~190 안.
- 바라는 동작: 세 글이 알림 구역 밖에 있다.
- 방법:
  1. 규칙 화면: `r_pool_note`를 (90, 218), `r_note`를 (90, 194)로 올린다(위의 `r_days_r` 246과 28 간격, 글자 높이 약 18). 오른쪽으로 옮기지 않는 까닭: x 370에서 시작하면 폭 603이 카드 끝 950을 넘는다.
  2. 강화 조건 화면: 안내(`t_hint`·`t_hint2`)를 제목 아래 가운데 (500, 650)으로 올린다(제목 선 678과 첫 카드 위 끝 640 사이, 가운데 정렬 유지).
  3. 알림 구역 검사를 켠다(DPL-T02를 여기에 합침): `test_dpl.py` `screen`의 끝에 `TO.zone_sweep(check, 'test_dpl')`을 부른다. 해석기는 화면을 불러올 때마다 구역에 걸친 글자·버튼·목록 줄·목록 바탕을 `TO.ZONE_LOG`에 모은다(`test_oso.py:174~175`, `:2794~2809`. 기준은 상자의 왼쪽 끝이 360 이상이거나 아래 끝이 190 이상이거나 위 끝이 85 이하면 구역 밖). `zone_sweep`(`test_oso.py:2816~2820`)은 모인 것이 있으면 화면 제목마다 「test_dpl: 알림 구역 침범 [제목] …」으로 실패시킨다. 새 검사 함수를 쓰지 않는다(`test_omcs_*.py`가 같은 호출을 쓴다). `dfes_again`보다 앞(`screen` 안)에서 부르므로 다시 돌리는 DFES 화면은 들지 않는다.
- 미치는 곳: `dpl_ui.py:207`·`:267`, `test_dpl.py`(`screen` 끝). V047의 확인 창이 뜨면 밑글도 본문과 함께 안 만든다. `zone_sweep`이 DPL 화면 넷(외교, 강화 조건, 영주 전령, 외교 규칙)이 아닌 제목을 잡으면 그 화면은 이 항목의 범위가 아니므로 멈추고 보고한다(`screen`은 DFES 현황 화면도 불러온다).
- 통과 조건: `test_dpl.py` `screen` 끝의 `TO.zone_sweep(check, 'test_dpl')`이 실패 0건이다. 이 호출만 먼저 넣으면(1·2를 적용하기 전, DPL-U04·DPL-U05·R2-WB21을 적용한 뒤) 두 제목에서 실패한다: 강화 조건 화면의 안내 두 글(왼쪽 끝 336·262, y 90~114)과 규칙 화면의 `r_note`(x 90~754, y 160~184). (이 셋은 기준 빌드에서 미리 본 값이다. 통과 판정은 `test_dpl.py`의 출력으로만 한다.) 1·2를 적용하면 0건이고, DPL-U04의 19줄 두 쪽, DPL-U05의 30명 두 쪽, DPL-U02의 영주를 고른 상태도 같은 검사에 든다(그 항목들의 단정이 그 화면 상태를 불러오므로).
- 게임 확인: DPL-G14·G27 — 두 화면 캡처에서 왼쪽 아래 알림 줄과 글이 겹치지 않는지.
- 세이브·번호: 영향 없음.

### V047 (중) 규칙 화면 `기본값`이 붉지 않고 확인이 없다 (DPL-U06의 앞 두 가지)

- 묶음: 화면
- 원장·시나리오: DPL-L17 / DPL-G14
- 지금: `tools/wbmerge/dpl_ui.py:268`의 `b_reset` 뒤에 색이 없다. `:274`의 요소 20은 곧바로 기본값을 넣는다. `test_dpl.py:922`가 이것을 단정한다. DFES 설정은 붉은 글자(`dfes_ui.py:624`)와 확인 창(`:571~581`, `:636`)이 있다.
- 증거: 캡처 `build\final2\shots\G2\DPL-S18_T1_rules.png`, `build\final2\logs\G2_obs.md` 23행(`기본값` 버튼 글자 검정). 규칙 R10.
- 바라는 동작: `기본값`이 붉은 글자이고, 누르면 확인 창이 떠 `확인`에서만 되돌린다.
- 방법: (1) `:268` `b_reset` 뒤에 `*O.color(O.RED)`(`0xAA2200`). (2) 확인 상태를 슬롯 35(`RPOP`)에 둔다. 불러오기 블록 머리에서 `troop_get_slot :l63 {S} 35`(이 화면의 불러오기 블록은 지역 변수를 쓰지 않는다)로 읽어, `머리 + 틀 + 제목` 다음을 `tri(['eq :l63 1', *K['popup']('pop_reset', 40, 41), f'overlay_set_alpha {O.FOOT_L} 0'], [본문(카드·체크 칸·숫자 상자·밑글)과 하단 버튼])`으로 바꾼다. 하단 띠를 숨기려면 V034가 바꾼 `K['frame']`(`foot=True`)이 있어야 한다. (3) 이벤트: 머리에서 슬롯 35를 읽어 1이면 요소 40·41만 견준다. 요소 20은 슬롯 35를 1로 하고 `start_presentation {RULES}`, 40은 지금 20이 하던 기본값 대입 뒤 슬롯 35를 0으로 하고 다시 열기, 41은 슬롯 35만 0으로 하고 다시 열기. (4) Esc(`:269`의 `rn`): 슬롯 35가 1이면 0으로 하고 다시 열고, 아니면 지금처럼 `back`. (5) 화면을 여는 두 곳(`dpl_ui.py:176`의 요소 31, `dpl_patch.py:227~229`의 DFES 현황 버튼)에서 슬롯 35를 0으로 한다.
  - 확인 창의 꼴은 병사 AI `V015`가 정한 값과 같다: `K['popup']`(`dpl_ui.py:92~98`)이 `oso_const.py:222~223`의 값(판 (140, 165) 720 x 400, 물음 글 (500, 430) 크기 900, 긴 버튼 460 x 46에 y 262·202)으로 그리고 `확인`·`취소` 문구(`ok`·`cancel`)를 쓴다. 새 배치를 만들지 않는다.
- 미치는 곳: `dpl_ui.py`, `dpl_patch.py:228`(한 줄), `dpl_data.py`(상수 `RPOP = 35`), `TEXTS2`(`pop_reset`). 요소 40·41은 이 화면이 쓰지 않는 번호다(0~5, 10, 20, 21). 중립 국가 설정 화면의 `기본값`은 NFR 단위 항목 `NFR-U01`이 고친다. 이 항목은 `nfr_*.py`를 고치지 않는다. `screen`의 「기본값」 단정(`:922`)을 아래처럼 바꾼다.
- 통과 조건: `test_dpl.py` `screen`의 규칙 화면 구간. 「기본값: 확인 창을 거침」(`:922`를 바꿈) — 조약 AI 칸을 끄고 보충 간격을 7로 둔 뒤 요소 20을 누르면 `dpl_on`이 0·`dpl_pool_days`가 7 그대로이고 슬롯 35가 1, 다시 그린 화면에 `slot(40)`·`slot(41)`이 있고 `slot(0)`·`slot(10)`·`slot(20)`·`slot(21)`이 −1(고치기 전: 곧바로 기본값). 「기본값: 확인」 — 요소 40 → `dpl_on == 1`, `dpl_pool_days == DD.POOL_DAYS[0]`, 슬롯 35가 0. 「기본값: 취소」 — 다시 20, 41 → 값 그대로, 슬롯 35가 0. 「기본값: Esc는 창만 닫음」 — 슬롯 35가 1일 때 `vm.key = 1`로 실행 블록 → 슬롯 35가 0이고 다른 화면이 열리지 않는다. 「기본값 글자색」 — `TO.text_color(vm, '기본값') == [O.RED]`(고치기 전: `[None]`). 「규칙 확인 창 배치」 — 확인 상태에서 `layout(vm, '규칙 확인 창')`이 0건. 「규칙: 열 때 확인 창 없음」 — 슬롯 35를 1로 두고 외교 화면의 요소 31 → 0.
- 게임 확인: DPL-G14 — `기본값` 글자색, 확인 창, `취소`.
- 세이브·번호: 새 슬롯 35(0 = 창 없음), 새 문구 `pop_reset`.

### V051 (중) 설정 화면의 복귀 버튼 이름과 Esc 안내 (DPL-U06의 셋째)

- 묶음: 화면
- 원장·시나리오: DPL-L07·L17 / DPL-G14
- 지금: `tools/wbmerge/dpl_ui.py:268`의 규칙 화면이 `done`(`닫기`)·`esc`(`Esc: 닫기`)를 쓴다(`:33`). `:209`의 강화 조건 화면은 버튼 `취소`에 안내 `Esc: 닫기`다.
- 증거: 캡처 `build\final2\shots\G2\DPL-S18_T1_rules.png`. 규칙 R21(설정 화면은 `완료`).
- 바라는 동작: 규칙 화면의 버튼은 `완료`, 안내는 `Esc: 완료`. 강화 조건 화면의 안내는 `Esc: 취소`. 외교·전령 화면의 `닫기`는 그대로(목록 화면).
- 방법: `:268`의 `done`을 `r_done`으로, `esc`를 `r_esc`로. `:209`의 `esc`를 `t_esc`로(0-2). `done`·`esc` 문구는 다른 화면이 쓰므로 바꾸지 않는다.
- 미치는 곳: `dpl_ui.py`. 중립 국가 설정 화면의 하단 문구와 복귀 버튼 이름은 NFR 단위 항목 `NFR-U02`가, 병종 공방 설정 화면의 복귀 버튼은 PCTF2 단위 항목 `R2-WC05`가 고친다. 이 항목은 `nfr_*.py`와 `tools/pctf/`를 고치지 않는다. 기사단 요새 치트 화면은 이미 `완료`다. `screen`의 규칙 닫기 단정(`:923~925`)의 버튼 번호는 그대로 21.
- 통과 조건: 해석기로 규칙 화면을 불러오면 글자 `완료`·`Esc: 완료`가 있고 `닫기`·`Esc: 닫기`가 없다(지금 반대). 강화 조건 화면에 `Esc: 취소`.
- 게임 확인: DPL-G14, DPL-G27 캡처.
- 세이브·번호: 새 문구 3개.

### V040 (중) 강화 조건 제목의 조사 병기

- 묶음: 화면
- 원장·시나리오: DPL-L07 / DPL-G27
- 지금: `tools/wbmerge/dpl_ui.py:36` `t_title`이 `{s1}와(과)의 강화 조건`이다.
- 증거: `build\final2\logs\G2_obs.md` 50·181·266행(`바쿠스 제국와(과)의 강화 조건`).
- 바라는 동작: 제목이 `강화 조건: 바쿠스 제국`처럼 조사 없이 읽힌다.
- 방법: `t_title`의 글을 `강화 조건: {s1}`로(키 그대로).
- 미치는 곳: `dpl_ui.py`. 제목을 단정하는 시험은 `test_dpl.py:874` 둘레를 확인.
- 통과 조건: 생성 결과 `qstr_dpl_t_title`의 글이 `강화_조건:_{s1}`(지금 `{s1}와(과)의_강화_조건`).
- 게임 확인: DPL-G27 캡처.
- 세이브·번호: 문구 내용만.

### V039 (중) 받침이 정해진 낱말 뒤의 조사 병기

- 묶음: 화면
- 원장·시나리오: DPL-L01·L04 / DPL-G02, DPL-G18
- 지금: `tools/wbmerge/dpl_treaty.py:179` `n_treaty`·`n_treaty_me`가 `{s1}와(과) {s2}이(가) {s3}을(를) 맺었습니다.`다. `{s3}`은 조약 이름(`:178` `k1 불가침 조약`, `k2 무역 협정`, `k3 방위 조약`, `k4 동맹`)으로 넷 다 받침이 있다. `dpl_ui.py:53` `q_offer`의 `{s2}을(를)`도 같은 이름이다.
- 증거: `ev1.log` `C07`: `…불가침 조약을(를) 맺었습니다.` `build\final2\logs\G2_obs.md` 197·501행.
- 바라는 동작: 조약 이름 뒤는 `을`로 적는다. 이름(`{s1}`·`{s2}`) 뒤 병기는 그대로 둔다(앞선 검수의 결정, `test_oso.py:3129`).
- 방법: `n_treaty`·`n_treaty_me`의 `{s3}을(를)`을 `{s3}을`로. `q_offer`는 U16이 글을 새로 쓰면서 `{s2}을`로 한다. `dpl_treaty`가 종류 5(`k5 강화`, 받침 없음)로 불리지 않음을 `dpl_deal`(`:119~124`)에서 확인하고 바꾼다(강화는 원본 강화 스크립트로 간다).
- 미치는 곳: `dpl_treaty.py`. `nfr_logic.py:197`의 `{s2}(으)로 바뀌었습니다`(지위 이름 뒤)는 NFR 단위 항목 `V039-N`이 고친다. 이 항목은 `nfr_*.py`를 고치지 않는다. DFES 생성기(`dfes_ui.py`·`dfes_data.py`·`dfes_view.py`)에서는 고정 낱말 뒤 병기를 찾지 못했다(이 지시서에서 `grep`). 단정: `test_dpl.py`에서 `을(를) 맺었습니다`로 검색해 함께 고친다.
- 통과 조건: 생성 결과 `qstr_dpl_n_treaty`·`qstr_dpl_n_treaty_me`에 `{s3}을_맺었습니다`가 있고 `을(를)`이 없다(지금 있음).
- 게임 확인: DPL-G02 — 조약 체결 알림 창의 글.
- 세이브·번호: 문구 내용만.

### V055 (중) 기부 대기 알림이 `선물은 …`이다

- 묶음: 화면
- 원장·시나리오: DPL-L12 / DPL-G10·G11
- 지금: `tools/wbmerge/dpl_treaty.py:150`의 `dpl_donate`가 대기 중일 때 `n_gift_wait`(`:185` `선물은 7일에 한 번만 보낼 수 있습니다.`)를 낸다.
- 증거: `ev1.log` `V055`: 기부 두 번째에 `['선물은 7일에 한 번만 보낼 수 있습니다.']`.
- 바라는 동작: `기부는 7일에 한 번만 할 수 있습니다.`
- 방법: `:150`의 `n_gift_wait`를 새 문구 `n_donate_wait`로(0-2).
- 미치는 곳: `dpl_treaty.py`. NFR 갈고리(`nfr_patch.py:39`·`:43`)는 `dpl_donate`의 첫 연산과 `:l20~:l23`만 쓴다 — 지역 변수를 더 쓰지 않으므로 영향 없음.
- 통과 조건: `test_dpl.py` `gifts`의 「기부 대기, 돈 모자람」(`:579~581`) 옆에 새 단정 「기부 대기 알림」 — 같은 거점에 두 번째 `dpl_donate`를 부른 직후 `vm.msgs[-1] == say(vm, 'n_donate_wait')`(고치기 전: `선물은 7일에 한 번만 보낼 수 있습니다.`).
- 게임 확인: DPL-G10 — 같은 마을에서 기부 두 번.
- 세이브·번호: 새 문구 1개.

### R2-WB12 (하) 돈이 모자란데 `지금은 받지 않겠소.`라고 답한다

- 묶음: 화면(대화 문구)
- 원장·시나리오: DPL-L10·L11 / DPL-G09
- 지금: `tools/wbmerge/dpl_treaty.py:144`의 `dpl_gift`는 대기와 돈 부족 둘 다 `reg0` 0으로 끝난다. `dpl_patch.py:213`이 `reg0`을 `GIFT_OK`(슬롯 31)에 담고 `:215~217`의 답은 1(`g_ok`)과 0(`g_no`) 두 갈래뿐이다(완성 모듈 `conversation.txt:5213~5214`·`:5217~5218`).
- 증거: `ev1.log` `R2-WB12`: `돈 모자람 reg0 0 / 7일 대기 reg0 0`. 캡처 `build\final2\shots\G2\DPL-S22_T3_gift_refused_no_money.png`, `build\final2\logs\G2_obs.md` 438행.
- 바라는 동작: 돈이 모자라면 상대가 돈 이야기를 한다.
- 방법: (1) `dpl_gift`의 돈 부족 갈래(`dpl_treaty.py:144`의 둘째)에 `assign reg0 2`를 더한다. (2) 대화 답 줄(`dpl_patch.py:215~217`, 지시서 1의 DPL-C12 뒤에는 `g_ok` 줄(조건 `GIFT_OK` = 1)과 조건 없는 `g_no` 줄이다): 그 둘 사이에 영주·귀부인마다 한 줄을 더한다 — 조건 `troop_slot_eq <S> 31 2`, 글 `g_poor`, 다음 상태는 다른 답 줄과 같고 줄 이름은 `…{back}.2`. 차례는 `.1`, `.2`, 조건 없는 `.0`이다(조건 없는 줄이 맨 뒤여야 앞 줄들이 먼저 견주어진다). 대화 줄은 세이브에 남지 않는다.
- 미치는 곳: `dpl_treaty.py:144`, `dpl_patch.py:215~217`, `TEXTS2`(`g_poor`). NFR 갈고리는 `reg0`을 `:l20`에 옮겨 1일 때만 점수를 주고 `reg0`을 되돌린다(`nfr_patch.py:38`) — 2·3은 그대로 지나간다. 외교 화면의 선물 버튼(`dpl_ui.py:173~174`)은 `reg0`을 쓰지 않는다. 고칠 단정: `gifts`의 「선물 돈 모자람」(`:575`, `regs[0] == 0`을 `== 2`로), `files`의 「대화 8줄」(DPL-T03 뒤 `len(C0) + 8`과 선물 줄 `== 8`)을 「대화 10줄」(`+ 10`, `== 10`)로.
- 통과 조건: `test_dpl.py`. `gifts`의 「선물 돈 모자람」이 `reg0 == 2`로 통과하고(고치기 전: 0), 「선물 7일 대기」(`:568`)는 0 그대로 통과한다. `files`의 「대화 10줄」이 통과한다(고치기 전: 8줄). 새 단정 「선물 답 줄: 돈 부족」 — 생성 결과 `conversation.txt`에 `dlga_dpl_gift_lord:lord_pretalk.2`와 `dlga_dpl_gift_lady:lady_pretalk.2`가 있고, 각각 `.1` 줄과 `.0` 줄 사이에 있으며, 글이 `g_poor`의 글이고 조건 블록의 연산이 1개(고치기 전: 그 줄이 없다).
- 게임 확인: DPL-G09 — 돈 1천 미만으로 영주에게 선물: 새 답이 나오는지.
- 세이브·번호: 새 문구 1개, 대화 줄 2개.

### U16 (상) 조약 제안 메뉴의 확인 단계 (R2-WB09·R2-WB34를 여기에 합침)

- 묶음: 화면(메뉴)
- 원장·시나리오: DPL-L04 / DPL-G18
- 지금: `tools/wbmerge/dpl_patch.py:194~198`의 `menu_dpl_offer`는 글이 `q_offer`(`dpl_ui.py:53`, `…조약 기한(20일 단위) 동안…`)이고 머리는 이름과 종류만 담는다. 첫 줄 `mno_dpl_offer_yes`(`받아들인다`)가 곧바로 `dpl_treaty`를 부른다. 제목 줄과 깃발이 없다. 완성 모듈 `build\er2\module\menus.txt:799~800`.
- 증거: `dec_offer.txt`(해독): 머리 16연산에 깃발 연산 없음, `mno_dpl_offer_yes`의 결과가 `call_script dpl_treaty …`. 원본 강화 제안 메뉴(`menus.txt:451`)는 머리 7~11행이 `set_fixed_point_multiplier 100`, `position_set_x 0 65`, `position_set_y 0 30`, `position_set_z 0 170`, `set_game_menu_tableau_mesh tab_faction_note_mesh_banner g_notification_menu_var1 0`이고 글이 `제목^^본문` 꼴이다. `ev1.log` `C07`: 첫 줄 실행만으로 칸 20. 캡처 `build\final2\shots\G2\DPL-S19_T2_offer_menu.png`(제목·깃발 없음, 첫 줄 `받아들인다`), `build\final2\logs\G2_obs.md` 500~502·533행(알림을 넘기려던 클릭이 첫 줄에 닿음).
- 바라는 동작: (가) 메뉴에 제목 줄 `조약 제안을 받았습니다`와 상대 깃발이 있다. (나) 본문이 실제 기한(종류 x 20일)과, 방위·동맹이면 참전 의무를 적는다. (다) `받아들인다`를 누르면 같은 내용을 다시 적은 확인 단계로 가고, 거기서 `조약을 맺는다`를 눌러야 맺어진다. `다시 생각한다`는 첫 단계로 돌아온다.
- 방법: 새 메뉴를 만들지 않고 **같은 메뉴를 두 단계로** 쓴다. 까닭: 20단계에 메뉴를 더하면 21~23단계가 붙이는 메뉴 번호가 밀리는데, 메뉴 번호는 알림 메뉴 대기열과 NFR의 복귀 슬롯(`nfr_patch.py:220~221`의 `NF.BACK`)처럼 세이브에 남는 곳이 있다. 단계는 슬롯 13(`OFFER_STEP`).
  1. 메뉴 글을 `{s5}`로 바꾼다. `q_offer`(`dpl_ui.py:53`)의 글을 `조약 제안을 받았습니다^^{s1}의 사절이 {s2}을 제안합니다. 조약은 20일마다 한 단계씩 낮아지며, 모두 {reg1}일 동안 서로 전쟁을 하지 않습니다.{s3}`로 바꾼다(키 그대로).
  2. 머리(`dpl_patch.py:196`)에 더한다: `store_mul reg1 g_notification_menu_var2 20`, `str_clear 3` 뒤 종류 3이면 `str_store_string 3 qstr_dpl_q_join3`, 4이면 `q_join4`, 슬롯 13이 1이면 `str_store_string 5 qstr_dpl_q_sure`, 아니면 `qstr_dpl_q_offer`, 끝에 깃발 다섯 연산(원본 강화 제안 메뉴와 같은 값): `set_fixed_point_multiplier 100`, `position_set_x 0 65`, `position_set_y 0 30`, `position_set_z 0 170`, `set_game_menu_tableau_mesh tab_faction_note_mesh_banner g_notification_menu_var1 0`.
  3. 선택지(`:197~198`, `:202`의 선택지 수 `2`를 `4`로). 지시서 1의 DPL-C07 뒤 `mno_dpl_offer_yes`의 결과 블록은 `[조약 호출, *note, *clear]`다.
     - `mno_dpl_offer_yes`: 조건 `troop_slot_eq {S} 13 0`, 결과를 `[f'troop_set_slot {S} 13 1', 'jump_to_menu menu_dpl_offer']`로 바꾼다.
     - `mno_dpl_offer_no`: 조건 `troop_slot_eq {S} 13 0`, 결과는 `[f'troop_set_slot {S} 13 0', *clear]`.
     - 새 `mno_dpl_offer_ok`(글 `q_ok`): 조건 `troop_slot_eq {S} 13 1`, 결과는 `[f'troop_set_slot {S} 13 0', 조약 호출, *note, *clear]`(DPL-C07의 결과 블록을 그대로 옮긴다).
     - 새 `mno_dpl_offer_back`(글 `q_back`): 조건 `troop_slot_eq {S} 13 1`, 결과는 `[f'troop_set_slot {S} 13 0', 'jump_to_menu menu_dpl_offer']`.
  4. `dpl_treaty.py:101~102`에서 제안을 낼 때 슬롯 13을 0으로 한다. DPL-C08이 `dpl_daily`에 넣은 비움(`OFFER_FAC` 0)에도 슬롯 13을 0으로 하는 연산을 더한다.
  5. 시험 해석기: `position_set_z`와 `set_game_menu_tableau_mesh`를 모른다. `test_dpl.VM.extra`에 두 연산을 아무 일도 하지 않는 갈래로 더한다(`elif n in ('position_set_z', 'set_game_menu_tableau_mesh'): pass`). `jump_to_menu`(`vm.jumped`에 이름이 쌓인다, `test_oso.py:523`)·`str_clear`·`str_store_string`·`change_screen_return`은 이미 안다.
  - 기한 글의 사실: 휴전 칸은 종류 x 20으로 시작해(`dpl_treaty.py:62`) 61·41·21에서 한 단계씩 낮아진다(`:92~94`). 참전의 사실: 방위(41 이상)는 공격받은 쪽 편으로, 동맹(61 이상)은 공격한 쪽 편으로도 참전한다(`:68~76`, `docs/dpl/README.md:30`).
- 미치는 곳: `dpl_patch.py:194~202`, `dpl_treaty.py:101~104`, `dpl_ui.py:53`과 `TEXTS2`(`q_join3`·`q_join4`·`q_sure`·`q_ok`·`q_back`), `dpl_data.py`(상수 `OFFER_STEP = 13`), `test_dpl.py`. 고칠 단정: DPL-C07이 넣은 「제안 수락: 전쟁 중이면 없던 일」·「제안 수락: 평소에는 조약」은 `mno_dpl_offer_yes` 대신 `mno_dpl_offer_ok`의 결과 블록을 돌리게 바꾼다. `files`의 메뉴 키 단정(`:979~980`)의 목록에 `mno_dpl_offer_ok`·`mno_dpl_offer_back`을 더한다. DPL-C08의 「제안 칸: 3일 뒤 비움」에 슬롯 13이 0인 것을 더한다. 문서: `docs/dpl/README.md:68` 둘레의 제안 설명에 확인 단계 한 줄. `jump_to_menu`로 같은 메뉴에 다시 들어올 때 `g_notification_menu_var1`·`var2`가 그대로인지는 게임 확인 항목이다(원본 알림 대기열 처리기가 다시 채우지 않는 한 전역 변수는 남는다).
- 통과 조건: `test_dpl.py`의 새 단정(도우미 `menu_opts(out, 'menu_dpl_offer')`는 DPL-C07이 둔 것. 메뉴 머리 블록은 그 메뉴 줄을 나눠 `parse_block(t, 4)`로 얻는다).
  - `files`: 「제안 메뉴: 글과 깃발」 — 메뉴 줄의 글 토큰이 `{s5}`이고 머리 블록에 `set_game_menu_tableau_mesh`가 1개(고치기 전: 글이 문장, 깃발 연산 없음). 「제안 메뉴: 선택지 넷」 — 선택지 ID가 차례로 `mno_dpl_offer_yes`, `mno_dpl_offer_no`, `mno_dpl_offer_ok`, `mno_dpl_offer_back`(고치기 전: 둘).
  - `screen`(새 세계, 플레이어 국왕, `g_notification_menu_var1` = `K2`, 관계 10): 「제안 메뉴: 기한과 참전 글」 — `var2` 3으로 머리 블록을 `vm.ops`로 돌리면 `vm.regs[1] == 60`, `vm.strs[3]`이 `q_join3`의 글, `vm.strs[5]`가 `조약 제안을 받았습니다`로 시작. 슬롯 13이 1이면 `vm.strs[5]`가 `조약을 맺습니다`로 시작. 「제안 메뉴: 단계마다 보이는 줄」 — 슬롯 13이 0이면 조건 블록이 `yes`·`no`만 `True`, 1이면 `ok`·`back`만 `True`. 「제안 메뉴: 받아들인다는 확인 단계로」 — `yes`의 결과 블록 뒤 조약 칸 0, 슬롯 13이 1, `vm.jumped[-1] == 'menu_dpl_offer'`(고치기 전: 칸 60). 「제안 메뉴: 조약을 맺는다」 — `ok`의 결과 블록 뒤 칸 60, `OFFER_FAC` 0, 슬롯 13이 0. 「제안 메뉴: 다시 생각한다」 — 슬롯 13이 1일 때 `back`의 결과 블록 뒤 슬롯 13이 0, 칸 0. 「제안 메뉴: 거절」 — `no` 뒤 `OFFER_FAC` 0, 슬롯 13이 0, 칸 0.
  - `ai`: 「제안을 낼 때 첫 단계」 — 슬롯 13을 1로 둔 채 제안이 서면 0.
- 게임 확인: DPL-G18 — 제목과 깃발, 기한 숫자(방위 60일), 참전 줄, `받아들인다` → 확인 단계의 글과 두 줄, `다시 생각한다` → 첫 단계, `조약을 맺는다` → 알림 창과 외교 화면의 조약. 캡처 두 장(두 단계).
- 세이브·번호: 새 메뉴 없음(선택지 둘은 이 메뉴의 끝에). 새 슬롯 13(0 = 첫 단계), 새 문구 5개. 옛 세이브에서 대기열에 있던 제안 메뉴는 첫 단계로 뜬다.

### R2-WB03 (중) 약탈당했거나 도적이 점거한 마을에 기부 줄이 남는다

- 묶음: 화면(메뉴)
- 원장·시나리오: DPL-L12 / DPL-G10
- 지금: `tools/wbmerge/dpl_patch.py:181`의 기부 조건은 거점 세력과 `fac_player_faction`의 관계가 0 이상인지뿐이고, `:183`이 그 조건으로 `menu_village`의 `mno_village_leave` 앞에 줄을 넣는다.
- 증거: 완성 모듈 `build\er2\module\menus.txt:247`(`menu_village`, 선택지는 `:248`)을 `dec.py`로 해독한 `dec_village.txt`. 머리 143~144행 `party_slot_eq current_town 35 2` → `…The_village_has_bee…`(약탈됨), 151~152행 `party_slot_eq current_town 35 1` → `…The_village_is_bein…`(약탈 중). 머리 115~119행 `party_slot_ge current_town 39 1` 아래에서 슬롯 39를 읽어 도적 소탕 퀘스트(`qst_eliminate_bandits_infesting_village`)의 도적 수를 정한다. 원본 선택지 `mno_village_buy_food`의 조건은 `party_slot_eq current_town 35 0`과 `!party_slot_ge current_town 39 1` 두 줄이다(해독 파일 276~278행). `mno_dpl_donate_village`의 조건은 세력 관계 3연산뿐(386~390행). 즉 파티 슬롯 35가 마을 상태(0 평소, 1 약탈 중, 2 약탈됨)이고 슬롯 39가 1 이상이면 도적이 점거한 마을이다. 캡처 `build\final2\shots\G2\DPL-S_T2_looted_village_donate_line_under_picture.png`(약탈된 마을). 도적이 점거한 마을의 캡처는 없다(G2에서 보지 않음).
- 바라는 동작: 마을 상태가 평소(슬롯 35 = 0)이고 도적이 점거하지 않았을 때(슬롯 39가 1 미만)만 기부 줄이 나온다. 원본의 `농민에게서 보급품을 산다` 줄과 같은 때에 보이고 같은 때에 숨는다(`FIX_COMMON.md` 8-6절 조정 3).
- 방법: 공용 조건 목록 `donate`(`dpl_patch.py:181`, 세력 관계 세 줄)는 그대로 두고, 마을 줄(`:183`)에 넘기는 조건만 `['party_slot_eq current_town 35 0', '!party_slot_ge current_town 39 1', *donate]`로 바꾼다. 원본 `mno_village_buy_food`의 조건 두 줄과 같은 연산, 같은 차례다. 도시 줄(`:182`)에는 이 두 줄을 넣지 않는다. 부정은 이 생성기가 쓰는 `!` 머리 표기 그대로다(`dpl_ui.py:236`의 `'!ge :l0 24'`와 같은 꼴). 상태는 새로 두지 않는다(원본 슬롯을 읽기만 한다).
- 미치는 곳: `dpl_patch.py:183`. 같은 자리: R2-WB24(도시 줄 `:182`). 지시서 2에서 이 단위 뒤에 CMP_MISC의 `U17`(새 24단계)이 도시 메뉴(`menu_town`)의 자체 줄 셋을 하위 메뉴로 모으고, 묶음 줄의 조건을 그때 입력에 있는 줄의 조건을 그대로 이어 만든다. 이 항목과 R2-WB24가 넣는 조건은 `current_town`과 그 블록 안의 지역 변수(`:l0`·`:l1`)만 읽고 레지스터·문자열을 바꾸지 않으므로 줄과 함께 옮겨져도 뜻이 같다. 마을 메뉴(`menu_village`)는 `U17`의 묶음 대상이 아니다. 문서: `docs/FEATURES.md` 16절 `선물`의 기부 설명에 사실이 틀린 줄이 생기면(마을이면 늘 나온다고 적은 줄) 그 줄만 고친다.
- 통과 조건: `test_dpl.py` `screen`의 새 단정(도우미 `menu_opts(out, 'menu_village')`로 `mno_dpl_donate_village`의 조건 블록을 얻어 `vm.cond`로 돌린다. `vm.s('current_town', 마을)`, 그 마을의 세력과 `fac_player_faction`의 관계는 0 이상, 파티 슬롯은 `vm.parties[마을]['slots']`). 「마을 기부 줄: 약탈됨」 — 슬롯 35 = 2 → `False`(고치기 전: `True`). 「마을 기부 줄: 약탈 중」 — 슬롯 35 = 1 → `False`(고치기 전: `True`). 「마을 기부 줄: 도적 점거」 — 슬롯 35 = 0, 슬롯 39 = 1 → `False`(고치기 전: `True`). 「마을 기부 줄: 평소」 — 슬롯 35 = 0, 슬롯 39 = 0 → `True`. 「마을 기부 줄: 원본과 같은 머리」 — 조건 블록의 첫 두 연산이 `mno_village_buy_food`의 조건 블록 두 연산과 같다(고치기 전: 다름). 「도시 기부 줄에는 마을 조건 없음」 — `menu_opts(out, 'menu_town')`의 `mno_dpl_donate_town` 조건 블록에 파티 슬롯 35·39를 읽는 연산이 없다.
- 게임 확인: DPL-G10 — 약탈된 마을 메뉴에 기부 줄이 없는지, 평소 마을에는 있는지. 도적이 점거한 마을(마을 메뉴 글이 도적 이야기로 바뀌고 `농민에게서 보급품을 산다` 줄이 없는 마을)이 시험 세이브의 판에 있으면 그 메뉴에 기부 줄이 없는지 캡처 한 장. 그런 마을이 판에 없으면 통과 조건 (다)의 시험으로 판정하고 그렇게 적는다.
- 세이브·번호: 영향 없음(선택지 순서·키 그대로, 새 슬롯 없음).

### R2-WB24 (중) 성 안 메뉴에도 기부 줄이 나온다

- 묶음: 화면(메뉴)
- 원장·시나리오: DPL-L12 / DPL-G10·G11
- 지금: `tools/wbmerge/dpl_patch.py:182`가 `menu_town`의 `mno_town_leave` 앞에 기부 줄을 넣는다. `menu_town`은 도시와 성이 함께 쓴다.
- 증거: 완성 모듈 `build\er2\module\menus.txt:317`(`menu_town`, 선택지는 `:318`)을 해독한 `dec_town.txt`: 머리 137행 `party_slot_eq current_town 0 2` 아래가 성 글(`…This_castle_has_no_…`), 168행 `party_slot_eq current_town 0 3` 아래가 도시 글. 도시 전용 원본 선택지 `mno_town_tavern`·`mno_town_arena`·`mno_trade_with_merchants`·`mno_guildmaster_talk`의 조건 첫 줄이 모두 `party_slot_eq current_town 0 3`(499~501, 825~827, 1064~1066, 1073~1075행). `mno_dpl_donate_town`의 조건에는 없다(1235~1239행). 즉 파티 슬롯 0이 거점 종류(2 성, 3 도시)다. 캡처 `build\final2\shots\G2\DPL-S_T2_own_castle_menu_donate_line_no_garrison.png`(성 메뉴에 `주민에게 기부한다 (2천 디나르, 번영)`).
- 바라는 동작: 기부 줄은 도시(슬롯 0 = 3)와 마을에서만 나온다(`docs/dpl/README.md`의 기부 설명과 같게).
- 방법: 공용 목록 `donate`(`dpl_patch.py:181`)는 그대로 두고, 도시 줄(`:182`)에 넘기는 조건만 `['party_slot_eq current_town 0 3', *donate]`로 바꾼다. 마을 줄(`:183`)에는 넣지 않는다(마을의 슬롯 0은 3이 아니다).
- 미치는 곳: `dpl_patch.py:182`. 같은 자리: R2-WB03(마을 줄 `:183`). CMP_MISC의 `U17`(새 24단계, 지시서 2에서 이 단위 뒤)이 `menu_town`의 기부 줄을 하위 메뉴로 옮기고 묶음 줄의 조건을 그때 입력의 세 조건을 이어 만들므로, 이 항목이 바꾼 조건은 저절로 따라간다(성에서는 기부가 빠진다). 조건이 줄과 함께 옮겨져도 뜻이 같은 까닭은 R2-WB03에 적었다.
- 통과 조건: `test_dpl.py` `screen`의 새 단정(`menu_opts(out, 'menu_town')`의 `mno_dpl_donate_town` 조건 블록, `vm.s('current_town', 거점)`, 세력 관계 0 이상). 「도시 기부 줄: 성에서는 숨김」 — 파티 슬롯 0 = 2 → `False`(고치기 전: `True`). 「도시 기부 줄: 도시」 — 슬롯 0 = 3 → `True`. 「마을 기부 줄에는 도시 조건 없음」 — `mno_dpl_donate_village`의 조건 블록에 파티 슬롯 0을 읽는 연산이 없다.
- 게임 확인: DPL-G11 — 자기 성 메뉴에 기부 줄이 없는지, 도시에는 있는지.
- 세이브·번호: 영향 없음.

### R2-WB32 (하) DFES 현황의 `꺼짐`

- 묶음: 화면
- 원장·시나리오: DPL-L24(영웅 출현을 보이는 DFES 현황 화면. 이 글 자체는 DPL 원장 줄에 없음) / NFR-G29
- 지금: `tools/wbmerge/dfes_ui.py:60` `sum_appx`가 `다음 영웅 출현: 꺼짐`, `:119` `d_app_x`가 `다음 영웅 출현: 기능 꺼짐`이다. `test_dfes.py:1559`가 앞의 글을 단정한다.
- 증거: 캡처 `build\final2\shots\G2\NFR-G29_T2_dfes_status_off_label.png`. 규칙 R23(`켬`·`끔`). 같은 규칙으로 OSO2 단위의 `V082`가 기사단 요새·병종 공방의 `켜짐`·`꺼짐`을 `켬`·`끔`으로 바꾼다(판정 원문 `docs/final2/work/G2_FINDINGS.md:134`). `V082`는 DFES 화면을 고치지 않는다. 이 두 글은 설정 `사용`(`dfes_on`)이 꺼졌을 때 그 상태를 보이는 낱말이라(`dfes_view.py:10`·`:15`의 −1, `dfes_ui.py:268`·`:444`) 같은 규칙이 닿는다.
- 바라는 동작: `다음 영웅 출현: 끔`, `다음 영웅 출현: 기능 끔`.
- 방법: 두 문구의 글만 바꾼다(키·순서 그대로).
- 미치는 곳: `dfes_ui.py:60`·`:119`, `test_dfes.py:1559`(`'다음 영웅 출현: 끔'`으로. 단정 이름 「현황: 꺼짐」과 주석의 `꺼짐`은 그대로). 20단계는 DFES 문구를 다시 만들므로(`dpl_dfes.py`) 생성 결과의 두 문자열이 함께 바뀌고, `test_dpl.py`의 `dfes_again`이 같은 단정을 20단계 출력에서 다시 돌린다. 저장소의 다른 추적 파일에는 이 두 글이 없다(`git grep -n "출현: 꺼짐\|출현: 기능 꺼짐" -- . ':!docs/final2'`가 위 세 줄뿐). 문서의 기본 상태 칸(`docs/FEATURES.md`의 `꺼짐`)은 화면 글이 아니라 그대로.
- 통과 조건: `git grep -c "출현: 꺼짐\|출현: 기능 꺼짐" -- tools/wbmerge/dfes_ui.py`가 0(지금 2). `test_dfes.py:1559`의 기대값을 `'다음 영웅 출현: 끔'`으로 바꾸면 지금 코드에서 「현황: 꺼짐」이 실패하고 고친 뒤 통과한다(18단계 시험과 `test_dpl.py`의 `dfes_again` 둘 다).
- 게임 확인: NFR-G29 — 사용 정지 상태의 현황 화면과 세력 상세.
- 세이브·번호: 문구 내용만.

### V035 (상) 양피지 화면 위 알림 글자색 (외교·중립 국가·기사단 요새·병종 공방에 걸친 한 항목)

- 묶음: 화면
- 원장·시나리오: DPL-L06·L07·L10·L12·L13(외교 몫) / DPL-G08, NFR·OSO2·PCTF2의 알림이 뜨는 시나리오 전부(수정 뒤 캡처로 확인)
- 지금: 자체 알림의 색. 외교·DFES·중립 국가는 하늘색 `0x66CCFF`·분홍 `0xFF6655`(`dfes_data.py:90`, `nfr_logic.py:140`), 외교의 플레이어 관련 알림은 노랑 `0xFFEE66`(`dpl_treaty.py:65`·`:138`)과 같은 값의 숫자(`dpl_ui.py:215`·`:217`·`:218`의 `16737877`·`16772710`). 기사단 요새·군사 지휘는 파랑 `4474111`(`0x4444FF`)·빨강 `16732240`(`0xFF5050`)을 줄마다 숫자로 적는다(`oso_scripts.py:116`·`:118` 등, `oso_gmq.py:81` `MSG`). 병종 공방은 색 인자가 없어 흰색이다(`tools/pctf/pctf_screens.py:333` 등).
- 증거: `contrast.py` 출력 — 캡처 세 장의 왼쪽 아래 양피지 평균색 `C3B599`·`BAAC91`·`BBAD92`에 대한 명도 대비(1이 같은 밝기): 하늘색 1.12~1.24, 분홍 1.29~1.43, 노랑 1.70~1.88, 기사단 파랑 2.67~2.95, 기사단 빨강 1.44~1.59, 흰색 2.02~2.23. 화면의 본문 글자색은 `O.MUTED` 4.63~5.12, `O.RED` 3.20~3.54. `build\final2\logs\G2_obs.md` 52·184·269~270행(`파란 알림 글자가 양피지…`, `연보라, 매우 흐림`). 알림을 내는 자리는 `note_sites.log`·`note_sites2.log`(완성 모듈의 화면·메뉴·스크립트를 풀어 색과 부르는 곳을 모음).
- 바라는 동작: 자체 양피지 화면이 떠 있을 때만 뜨는 알림은 어두운 색이다. 지도·대화·전투에서도 뜨는 알림과, 어두운 원본 창 위에 뜨는 알림은 지금의 밝은 색 그대로다(`FIX_COMMON.md` 8-3절).
- 방법:
  1. 색 상수를 한 곳에 둔다: `oso_ui.py:16`(`RED, MUTED, GREEN`) 아래에 `NOTE_NEWS, NOTE_BAD, NOTE_ME = 0x1A2F6B, 0x8A1C00, 0x6E3400`(짙은 남색·짙은 빨강·짙은 호박). 대비는 5.65~6.25, 4.18~4.62, 4.36~4.82다(`contrast.py`의 후보 줄). 병종 공방은 다른 폴더라 `tools/pctf/pctf_const.py`에 같은 값의 상수를 둔다.
  2. 가르는 규칙: 알림이 뜬 직후 플레이어가 머무는 곳이 (가) 자체 양피지 화면이거나 (나) 게임 메뉴(메뉴의 왼쪽 아래도 양피지다: `contrast.py`가 캡처 `DPL-S19_T2_offer_menu.png`에서 잰 평균색 `C3B599`)이면 어두운 색으로 바꾼다 — 지금의 파랑·하늘색·흰색 자리는 `NOTE_NEWS`, 빨강·분홍 자리는 `NOTE_BAD`, 노랑 자리는 `NOTE_ME`. (다) 지도·대화·전투로 나가거나 지도 트리거·대화·임무·엔진이 부르는 스크립트에서도 뜨는 알림은 그대로. (라) 알림 뒤 어두운 원본 창(장비·거래 창)이 열리는 것은 그대로(U10. `oso_ckstat.py:202`·`:204`의 `cks_eq_busy`가 그 예다).
  3. 외교(이 단위): `dpl_ui.py:215` `t_nogold` → `NOTE_BAD`(강화 조건 화면이 남는다). `dpl_treaty.py:129` `n_sent` → `NOTE_NEWS`(`dpl_send`는 화면 두 곳에서만 불린다). `:161` `n_ord0~3` → `NOTE_NEWS`(`dpl_order`는 전령 화면에서만). `:150`·`:152` `dpl_donate`의 세 알림 → 대기(V055 뒤 `n_donate_wait`)·돈 부족은 `NOTE_BAD`, `n_donate`는 `NOTE_NEWS`(도시·마을 메뉴에서만 불린다). `dpl_gift`(`:144`·`:147`)의 네 알림(`n_gift_wait`, `n_nogold2`, DPL-C12의 `n_gift_full`, `n_gift`)은 외교 화면과 영주 대화 두 곳에서 뜨므로 알림마다 `*tri(['is_presentation_active prsnt_dpl', news(키, 어두운 색)], [news(키, 지금 색)])`로 가른다(`is_presentation_active`는 `rtc_patch.py:660`이 쓰는 연산이다). `dpl_ui.py:217`·`:218`(`t_yes`·`t_no`)은 화면이 닫히고 원본 강화 제안 메뉴나 지도로 돌아가며 기록 줄로 남으므로 그대로. `dpl_daily`·`dpl_envoy`·`dpl_treaty`·`dpl_join`·`dpl_appoint`·`dpl_hero_check`·`dpl_appear_new`와 DPL-C07·DPL-C16의 새 알림(`n_void`·`n_keep`·`n_fief_x`·`n_fief_s`)은 지도에서 뜨므로 그대로.
  4. 다른 세 모드(스크립트 단위 목록. 부르는 곳은 `note_sites2.log`의 호출 관계와 각 생성기의 줄로 확인했다). 대상은 줄 번호가 아니라 '그 스크립트의 그 알림'이다: 아래의 줄 번호는 지시서 1을 적용하기 전 기준의 길잡이이고, 적용할 때는 알림 키로 다시 찾는다. 지시서 1에서 OSO2 단위가 기존 알림 옆에 같은 색 값으로 더한 갈래 — `oso_rc_done_free`, `oso_pm_done_line_free`(두 곳), `oso_od_ck_ordered_free`, `oso_fn_cap`(`oso_ch_gift`와 입금 쪽 두 곳), `omcs_ar_new_free`, `omcs_ar_fill_free`, `omcs_rc_done_free`, `omcs_gw_rank_free`, `omcs_bg_cap` — 는 바로 옆의 원래 알림(`oso_rc_done`, `oso_pm_done_line`, `oso_od_ck_ordered`, 재정 입금·선물 알림, `omcs_ar_new`, `omcs_ar_fill`, `omcs_rc_done`, `omcs_gw_rank`, 예산 선물 알림)이 든 스크립트의 판정(어둡게 또는 그대로)을 그대로 따른다:
     - 중립 국가: 어둡게 — `nfr_buy`(`nfr_logic.py:126~134`), `nfr_cheat_found`·`nfr_cheat_move`(`:81~92`). 그대로 — `nfr_add`(`:164~165`, 대화·메뉴·임무·지도에서도 불림).
     - 기사단 요새, 화면 블록 안: `prsnt_oso_ckstat`(1), `prsnt_oso_orderpatrol`(1), `prsnt_oso_orders`(6), `prsnt_oso_preset_edit`(13), `prsnt_oso_presets`(9), `prsnt_oso_sets`(12) → 어둡게.
     - 기사단 요새, 화면에서만 불리는 스크립트 → 어둡게: `oso_build_cancel`, `oso_build_start`, `oso_ch_gift`, `oso_ck_buy`, `oso_ck_remove`, `oso_cks_apply`, `oso_convert_do`, `oso_deposit`, `oso_dismiss`, `oso_fin_plan`, `oso_gq_join`, `oso_gq_leave`, `oso_gq_pts`, `oso_gq_rank`, `oso_gq_rebuild`, `oso_gq_rel`, `oso_gq_reset`, `oso_gq_step`, `oso_imp_do`, `oso_line_do`, `oso_op_xset`, `oso_patrol_return`, `oso_pm_plan`, `oso_ps_apply_op`, `oso_recruit_do`, `oso_sort_garrison`, `oso_squire_do`, `oso_stock_put`, `oso_stock_sell`, `oso_withdraw`. `oso_gmq.py`에는 색 상수 `MSG`(`:81`)를 쓰지 않는 줄이 둘 있다: `:114`의 `display_message str_quest_log_updated 6737151`(`oso_gq_step` 등이 쓰는 `note`)과 `:166`의 `display_message qstr_Your_Order_Stronghol`(`oso_gq_rebuild`, 색 인자 없음). 둘 다 `NOTE_NEWS`를 색 인자로 준다. `oso_gq_step`·`oso_gq_rebuild`는 `oso_gmq.py:319`·`:322`(화면)에서만 불린다.
     - 기사단 요새, 메뉴에 머무는 알림 → 어둡게: `oso_ck_open`(`oso_orders.py:358`의 `oso_od_ck_why_busy` → `NOTE_BAD`. 교체 중이면 이 알림만 내고 `prsnt_oso_orders`에 머문다. 장비 창은 다른 갈래에서만 열린다), `oso_ck_back`(`oso_orders.py:366`의 `oso_od_ck_nochange` → `NOTE_NEWS`. 알림 뒤 메뉴를 거쳐 `prsnt_oso_orders`가 열린다: `oso_patch.py:306`), `oso_op_close`(`oso_scripts.py:733`·`:735`·`:736`의 `op_zero`·`op_saved`·`op_cut` → `NOTE_BAD`·`NOTE_NEWS`·`NOTE_BAD`. 알림 뒤 순찰대 화면이 열린다), `oso_enforce_limit`(`oso_scripts.py:291`·`:293`의 `gs_moved_susp`·`gs_moved` → `NOTE_NEWS`, `gs_over` → `NOTE_BAD`. 교환 창이 닫힌 뒤 요새 메뉴 머리에서 불린다: `oso_patch.py:311`).
     - 기사단 요새, 그대로: `oso_cks_equip`(`oso_ckstat.py:202`·`:204`의 `cks_eq_busy`, 어두운 원본 장비 창 위. OSO2 단위의 `R2-C09`가 다루는 줄이며 이 항목은 고치지 않는다). 화면과 지도 둘 다 — `oso_build_check`, `oso_op_clear`, `oso_op_form`, `oso_op_home`, `oso_op_lose`, `oso_patrol_disband`, `oso_ps_opfill`. 지도만 — `oso_auto_promote`, `oso_auto_recruit`, `oso_nb_week`, `oso_op_tick`, `oso_settle`, `oso_train`.
     - 군사 지휘, 화면 블록 안: `prsnt_omcs_army`(1), `compose`(3), `council`(1), `fief`(1), `gear`(1), `gorder`(3), `group`(2), `orders`(6), `recruit`(1), `settings`(2), `target`(3) → 어둡게. 화면에서만 불리는 스크립트 → 어둡게: `omcs_army_create`, `omcs_bg_move`, `omcs_ch_budget`, `omcs_gear_auto`, `omcs_gear_do`, `omcs_ld_appoint`, `omcs_ps_set`, `omcs_recruit`, `omcs_retire`, `omcs_rk_down`. 메뉴에 머무는 알림 → 어둡게: `omcs_xc_close`(`omcs_army.py:312`의 `omcs_xc_over` → `NOTE_BAD`. 부르는 곳은 `:314`의 `omcs_sh_head`와 `:317`의 `omcs_meet`이고 둘 다 알림 뒤 군대 화면이나 메뉴에 머문다). 그대로: `omcs_ai_flee`, `omcs_army_tick`, `omcs_disband`, `omcs_fill_auto`, `omcs_gr_run`, `omcs_ld_end`, `omcs_order_run`, `omcs_rk_up`, `omcs_sg_run`(화면과 지도 둘 다), `omcs_escape`, `omcs_gw_daily`, `omcs_heal`, `omcs_settle`, `omcs_sg_auto`, `omcs_exp`(지도), `menu_omcs_army`의 `follow` 선택지 알림(`omcs_army.py:391`의 `omcs_od_set`. 알림 뒤 `leave_encounter`·`change_screen_return`으로 지도에 나간다).
     - 병종 공방: 화면 아홉 개(`prsnt_pctf_editor`·`main`·`presets`·`recruit`·`settings`·`stats`·`trees`·`upgrade`·`workshop`)의 알림 → `NOTE_NEWS` 값. 이벤트 블록의 알림은 `tools/pctf/pctf_ui.py:19~27`의 `with_status`가 `event`의 `display_message`를 하나씩 지나가므로 그 자리에서 색 인자가 없는 것에 색을 붙인다. `with_status`는 불러오기 블록을 돌지 않는다: `tools/pctf/pctf_screens.py:118`(`build_workshop`의 불러오기 블록 안 `ws_discarded`)에는 그 줄에 직접 색 인자를 준다. 지시서 1의 `PCTF2-C04`가 게임 저장 콜백(`core_patch.py`의 `saved_ops`)에 더한 `e_list` 알림은 지도에서 뜨므로 색 없이 그대로 둔다('그대로' 목록). 메뉴에 머무는 알림 → 어둡게(줄에 직접 색 인자. 앞 차례가 줄을 밀었으므로 알림 문구 키로 찾는다): `tools/pctf/core_patch.py:412`(`menu_pctf_equip`의 `eq_default_done`), `:415`(`eq_cancelled`), `:422`(`menu_pctf_reset_confirm`의 `reset_done`), `tools/pctf/pctf_scripts.py:542`(`pctf_report`의 `status`. 부르는 곳은 `core_patch.py:367`의 메뉴 선택지뿐), `:549`(`pctf_toggle`의 `toggled`. 부르는 곳은 `core_patch.py:368`의 메뉴와 `pctf_screens.py:2043`의 설정 화면. 스크립트 안의 알림이라 `with_status`가 잡지 못한다). 그대로: `pctf_initialize`(`pctf_scripts.py:341`의 `x_auto_loaded`. 세이브를 불러올 때(`:564`, 지도)도 불린다).
     - DFES: `dfes_found`의 건국 알림은 중립 국가 치트 화면에서도 뜨지만 엔진이 부르는 길에서도 불리므로 그대로.
  5. 시험 해석기(`test_dpl.VM`): `is_presentation_active`를 모른다. `extra_cond`를 더해 `if n == 'is_presentation_active': return self.N['prsnt'][self.ix(v(0))] == self.active_prsnt`, 그 밖은 `super().extra_cond(n, a, v)`. `reset()`에 `self.active_prsnt = None`. 알림 색은 기록되지 않는다(`test_oso.py:499~500`의 `display_message` 갈래와 `test_dfes.py:90~92`의 `display_log_message` 갈래가 글만 `msgs`에 모은다). 기록 이름은 `msgcol`이다: `test_oso.VM`의 `reset()`(`:115~123`)에 `self.msgcol = []`을 더하고, 위 두 갈래에서 `msgs`에 글을 더하는 자리마다 `self.msgcol.append(a[1] if len(a) > 1 else None)`을 더한다(`a`는 연산의 인자 목록이고 색은 꼬리표 없는 정수다. `msgs`와 길이가 늘 같다. 기존 단정은 `msgs`만 본다). 지시서 2에서 이 단위가 OSO2보다 먼저이므로 이 항목이 기록을 먼저 더하고, OSO2의 `R2-C09`는 있는 `msgcol`을 그대로 쓴다.
- 미치는 곳: `oso_ui.py`(상수), `dpl_ui.py`, `dpl_treaty.py`, `nfr_logic.py`, `oso_*.py`·`omcs_*.py`(위 목록의 스크립트를 만드는 줄), `tools/pctf/pctf_ui.py`·`pctf_const.py`·`pctf_screens.py:118`·`core_patch.py:412`·`:415`·`:422`·`pctf_scripts.py:542`·`:549`, `test_oso.py`·`test_dfes.py`(알림 색 기록 `msgcol`), `test_dpl.py`(해석기와 단정). 다른 단위의 생성기를 이 항목이 고친다(색 인자만). `oso_ckstat.py`의 `cks_eq_busy` 알림은 이 항목이 그대로 두고 OSO2의 `R2-C09`가 고친다. 상수 이름 `NOTE_NEWS`·`NOTE_BAD`·`NOTE_ME`(`oso_ui.py`)는 OSO2의 `R2-WC33`이 쓰므로 이름과 자리를 바꾸지 않는다. 알림 색을 단정하는 기존 시험은 각 시험 파일에서 `4474111`·`16732240`·`COLOR_`로 검색해 새 값으로 맞춘다. 같은 파일: 0-3 표(각 파일의 맨 뒤에 적용).
- 통과 조건: 색 인자는 생성 결과의 연산에서 읽는다(해석기가 읽어 둔 `vm.scripts[이름]`과 화면·메뉴 블록의 연산 가운데 이름이 `display_message`·`display_log_message`인 것의 둘째 인자. 없으면 흰색).
  - (가) `test_dpl.py` `screen`의 새 단정. 「알림 색: 강화 조건 돈 부족」 — `prsnt_dpl_terms` 이벤트 블록의 `t_nogold` 알림 색이 `O.NOTE_BAD`(고치기 전: `0xFF6655`). 「알림 색: 사절 출발·전령」 — `dpl_send`·`dpl_order`의 알림 색이 모두 `O.NOTE_NEWS`(고치기 전: `0x66CCFF`). 「알림 색: 기부」 — `dpl_donate`의 대기·돈 부족이 `O.NOTE_BAD`, `n_donate`가 `O.NOTE_NEWS`. 「알림 색: 지도 알림은 그대로」 — `dpl_treaty`·`dpl_envoy`·`dpl_join`·`dpl_daily`의 알림 색이 `{D.COLOR_NEWS, D.COLOR_BAD, 0xFFEE66}` 안. 「알림 색: 화면 위 선물은 어둡게」 — `vm.active_prsnt = MAIN`에서 `dpl_gift`를 돌리면 `vm.msgcol[-1] == O.NOTE_NEWS`, 대기 중이면 `O.NOTE_BAD`(고치기 전: 해석기가 연산을 몰라 멈추거나 밝은 색). 「알림 색: 대화의 선물은 밝게」 — `vm.active_prsnt = None`에서 `D.COLOR_NEWS`·`D.COLOR_BAD`.
  - (나) 다른 세 모드: 그 스크립트·화면을 만드는 단계의 시험(기사단 요새 `test_oso.py`, 군사 지휘 `test_omcs_army.py`, 중립 국가 `test_nfr.py`, 병종 공방 `tools/pctf/test_core.py`)에 같은 꼴의 새 단정 「알림 색: 어둡게」·「알림 색: 그대로」를 넣는다 — 방법 4의 '어둡게' 목록에 든 스크립트·화면 블록·메뉴 선택지의 알림 색이 모두 `{NOTE_NEWS, NOTE_BAD, NOTE_ME}` 안이고(고치기 전: `0x4444FF`·`0xFF5050`·`0x66CCFF`·`0xFF6655`·흰색), '그대로' 목록의 알림 색은 고치기 전 값 그대로다. 목록의 이름이 그 시험의 생성 결과에 없으면(다른 단계가 만드는 스크립트) 그 이름은 만드는 단계의 시험으로 옮겨 단정한다.
  - (다) 각 단계 시험이 통과한다(알림 색을 단정하던 기존 줄은 새 값으로).
- 게임 확인: DPL-G08(외교 화면에서 선물 알림), 영주 대화의 선물 알림(밝은 색 그대로), 기사단 요새 재정 입금 알림, 개인 기사단 능력치 적용 알림, 장비 창의 `cks_eq_busy`(밝은 색 그대로), 병종 공방 능력치 화면의 레벨 알림, 병종 공방 메뉴의 상태 보고 알림, 중립 국가 모집 알림 — 각 한 장씩 캡처해 글자가 읽히는지 본다. 메뉴에 머무는 알림 가운데 어둡게 바꾼 것이 실제로는 어두운 창 위에 뜨면 그 줄만 밝은 색으로 되돌린다.
- 세이브·번호: 영향 없음(색 인자만).

## 3. 문서

문서 항목은 "사실이 틀린 줄"만 고친다. 새 절을 만들지 않는다. 줄 번호는 다시 연다. 이 절은 지시서 3에서 적용한다(지시서 1·2가 모두 적용된 뒤). 날짜가 붙은 구현·확인 기록(`docs/dpl/DPL_02_LOG.md`)은 원문을 덮어쓰지 않고 줄 끝에 날짜와 함께 덧붙인다. `docs/final2/`의 문서는 수정 세션이 고치지 않는다.

### DPL-D01 (중) 설계 문서의 외교 화면 여는 곳

- 묶음: 문서
- 원장·시나리오: DPL-L15 / 없음
- 지금: `docs/dpl/README.md:68`이 `**외교**(야영 → 행동 → 외교, 화면 `prsnt_dpl`)`이다. 실제는 `야영 → 행동 → 모드 기능 → 외교`(`HANDOFF.md:35`, `build\final2\logs\G2_obs.md` 358행).
- 증거: 문서 줄과 게임 관찰 줄(위).
- 바라는 동작: 문서의 길이 게임과 같다.
- 방법: `:68`의 `야영 → 행동 → 외교`를 `야영 → 행동 → 모드 기능 → 외교`로.
- 미치는 곳: `docs/dpl/`에서 `행동 → 외교`로 검색해 같은 표기를 함께 고친다(`docs/dpl/DPL_02_LOG.md`의 지난 기록 줄은 그때의 사실이면 둔다). 같은 줄: DPL-D05.
- 통과 조건: `docs/dpl/README.md`에서 `행동 → 외교`가 검색되지 않는다(지금 `:68`에 있음).
- 게임 확인: 없음.
- 세이브·번호: 해당 없음.

### DPL-D02 (하) 공물 범위

- 묶음: 문서
- 원장·시나리오: DPL-L07 / 없음
- 지금: `docs/dpl/README.md:69`가 `공물 주기·받기(0~5만, 1천 단위)`다. 코드는 −5만~+5만이고 버튼은 1천·5천이다(`dpl_ui.py:212` `val_clamp :l3 -50000 50001`, `:200`의 `b_m5`·`b_m1`·`b_p1`·`b_p5`). `docs/FEATURES.md:268`은 맞다.
- 증거: 문서 줄과 코드 줄(위).
- 바라는 동작: 문서가 코드와 같다.
- 방법: `:69`의 괄호를 `(주기·받기 각각 최대 5만, 1천·5천 단위 버튼)`으로.
- 미치는 곳: `docs/dpl/README.md`뿐.
- 통과 조건: `docs/dpl/README.md`에서 `0~5만, 1천 단위`가 검색되지 않는다(지금 `:69`에 있음).
- 게임 확인: 없음.
- 세이브·번호: 해당 없음.

### DPL-D03 (하) 예비 영주 부대가 생기는 자리

- 묶음: 문서(코드 주석 포함)
- 원장·시나리오: DPL-L25 / 없음
- 지금: `docs/dpl/README.md:55`는 `수도 근처에 부대를 만든다`, `tools/wbmerge/dpl_dfes.py:153` 주석은 `부대: 가장 큰 거점 근처`다. 코드 `:154`는 도시·성을 번호 순으로 돌아 그 나라의 첫 거점(번호가 가장 낮은 곳)을 고른다.
- 증거: 문서 줄과 코드 줄(위).
- 바라는 동작: 문서와 주석이 코드와 같다.
- 방법: `README.md:55`의 `수도 근처`를 `그 나라 도시·성 가운데 번호가 가장 낮은 곳 근처`로, `dpl_dfes.py:153`의 주석을 `부대: 그 나라 거점 가운데 번호가 가장 낮은 곳 근처`로. 코드는 바꾸지 않는다(자리 규칙을 바꾸라는 지적이 아니다).
- 미치는 곳: 두 줄. `docs/FEATURES.md` 16절에 같은 표현이 있으면 사실이 틀린 줄만.
- 통과 조건: `docs/dpl/README.md`에서 `수도 근처`, `dpl_dfes.py`에서 `가장 큰 거점`이 검색되지 않는다(지금 둘 다 있음).
- 게임 확인: 없음.
- 세이브·번호: 해당 없음.

### DPL-D04 (하) 기록의 수치

- 묶음: 문서
- 원장·시나리오: DPL-L15·L30 / 없음
- 지금: `docs/dpl/DPL_02_LOG.md:36`이 `외교 화면(줄 13개, …`다. 시험은 12줄을 단정한다(`test_dpl.py:847` `n_rows == 1 + 5 + 6`). `:22`는 사용처를 `순회 153, 0부터 순회 2, 긍정 판정 92, 부정 판정 15, 끝 대입 10`(272행)으로 적는데 지시서 1의 DPL-C13 뒤에는 274행이다. `:12`의 `변수 base 3000(+틈 72, +12)`는 그날의 사실 그대로라 맞다.
- 증거: 문서 줄과 코드 줄(위).
- 바라는 동작: 틀린 수와 달라진 수가 기록 끝의 덧붙임으로 바로잡혀 있다. 원문은 남는다.
- 방법: `docs/dpl/DPL_02_LOG.md`는 날짜가 붙은 구현·시험 기록이라 원문을 덮어쓰지 않는다. (1) `:36`의 줄 끝에 `(YYYY-MM-DD 바로잡음: 외교 화면 시험이 단정하는 줄은 12개다)`를 덧붙인다. (2) `:22`의 칸 끝에 `(YYYY-MM-DD 수정: 영주 표시 조건을 붙인 긍정 판정 2건이 더해져 274행)`을 덧붙인다. 날짜는 고친 날이다. `:12`는 고치지 않는다.
- 미치는 곳: `docs/dpl/DPL_02_LOG.md:22`·`:36`. `:37`의 예상 차이 수는 지시서 1의 DPL-C05가 같은 꼴로 덧붙였다.
- 통과 조건: `DPL_02_LOG.md:36`에 `줄은 12개다`가 있고 `:22`에 `274행`이 있다(지금 둘 다 없음). 두 줄의 원문(`줄 13개`, `긍정 판정 92`)은 그대로 남아 있다. `:12`는 바뀌지 않았다.
- 게임 확인: 없음.
- 세이브·번호: 해당 없음.

### DPL-D05 (하) 상태 이름 `휴전`

- 묶음: 문서
- 원장·시나리오: DPL-L01·L02·L15 / 없음
- 지금: `docs/dpl/README.md:68`의 상태 목록이 `전쟁·휴전·무역·방위·동맹·평화`, `:27`이 `값 1~20 불가침(휴전)`·`휴전 20일`이다. 화면은 `불가침`이다(`dpl_ui.py:25`의 `st1`).
- 증거: 문서 줄과 코드 줄(위).
- 바라는 동작: 화면에 나오는 이름으로 적는다.
- 방법: `:68`의 `휴전`을 `불가침`으로. `:27`의 `불가침(휴전)`은 원본 칸 이름을 풀이한 것이라 그대로 두고, 같은 줄의 `→ 휴전 20일`만 `→ 불가침 20일`로. 지시서 1의 DPL-C05가 `:27` 끝에 붙인 문장(`건국 휴전은 이 단계에서 20일이며 불가침으로 보인다`)은 그대로 둔다.
- 미치는 곳: `docs/dpl/README.md`. 같은 줄: DPL-D01.
- 통과 조건: `README.md:68`의 상태 목록에 `휴전`이 없다(지금 있음).
- 게임 확인: 없음.
- 세이브·번호: 해당 없음.

### DPL-D06 (하) 참전에서 강화 금지 쌍을 뺀다는 설명

- 묶음: 문서
- 원장·시나리오: DPL-L05·L19·L20 / 없음
- 지금: `docs/dpl/README.md:30`의 참전 설명에 예외가 없다. 코드는 참전 전에 `dpl_nopeace`를 불러 강화 금지 규칙이 막는 쌍(P1~P3)을 뺀다(`dpl_treaty.py:60`, `:72`·`:74`). 시험도 이것을 단정한다(`test_dpl.py:290~297`).
- 증거: 문서 줄과 코드 줄(위).
- 바라는 동작: 설계 문서에 이 예외가 있다.
- 방법: `:30` 끝에 한 문장: `다만 세력 규칙이 강화를 막는 쌍(영구 동맹·성전·이교·원정대)은 참전으로 맞서지 않는다.` 원정대는 지시서 1의 DPL-C04가 `dpl_nopeace`에 더한 P4 쌍이다. DPL-C10이 붙인 명예 문장과 같은 줄에 붙는다.
- 미치는 곳: `docs/dpl/README.md:30`. 같은 줄: DPL-C10.
- 통과 조건: `README.md:30`에 `참전으로 맞서지 않는다`가 있다(지금 없음).
- 게임 확인: 없음.
- 세이브·번호: 해당 없음.

R2-WB37(화면 목록 문서의 `세력 관계 보기` 여는 길)과 R2-B08(화면 목록 문서의 DPL-S28 여는 길)은 `docs/final2/work/SCREENS.md`·`SCENARIOS.md`를 고치는 일이다. 그 문서는 수정 세션이 고치지 않으므로 이 지시서에서 빼고 검수 세션 몫으로 옮겼다(판정표 `build\final2\g4\x\verdict_DPL.md`의 `검수 세션 몫`). 수정 세션이 할 일은 없다.

## 4. 항목 대조

| ITEMS의 ID | 지시서의 자리 | 상태 |
| --- | --- | --- |
| DPL-C02 | 1절 DPL-C02 | 썼음 |
| DPL-C04 | 1절 DPL-C04 | 썼음 |
| DPL-C05 | 1절 DPL-C05 | 썼음 |
| DPL-C06 | 1절 DPL-C06 | 썼음 |
| DPL-C07 | 1절 DPL-C07 | 썼음 |
| DPL-C08 | 1절 DPL-C08 | 썼음 |
| DPL-C09 | 1절 DPL-C09 | 썼음 |
| DPL-C10 | 1절 DPL-C10 | 썼음 |
| DPL-C11 | 1절 DPL-C11 | 썼음 |
| DPL-C12 | 1절 DPL-C12 | 썼음 |
| DPL-C13 | 1절 DPL-C13 | 썼음 |
| DPL-C14 | 1절 DPL-C14 | 썼음 |
| DPL-C15 | 1절 DPL-C15 | 썼음 |
| DPL-U01 | 2절 V034 | 다른 항목에 합침(V034) |
| DPL-U02 | 2절 DPL-U02 | 썼음 |
| DPL-U05 | 2절 DPL-U05 | 썼음 |
| DPL-U06 | 2절 V047, V051 | 다른 항목에 합침(붉은 글자·확인은 V047, `완료`는 V051) |
| DPL-T01 | 2절 V034, DPL-U02, DPL-U05, V047의 통과 조건 | 다른 항목에 합침(지시서 2의 화면 항목이 적용돼야 통과하는 단정이라 그 항목으로 옮김) |
| DPL-T02 | 2절 V062 | 다른 항목에 합침(V062가 알림 구역 검사를 켠다) |
| DPL-T03 | 1절 DPL-T03 | 썼음 |
| DPL-T04 | 1절 DPL-T04 | 썼음 |
| DPL-D01 | 3절 DPL-D01 | 썼음 |
| DPL-D02 | 3절 DPL-D02 | 썼음 |
| DPL-D03 | 3절 DPL-D03 | 썼음 |
| DPL-D04 | 3절 DPL-D04 | 썼음 |
| DPL-D05 | 3절 DPL-D05 | 썼음 |
| DPL-C16 | 1절 DPL-C16 | 썼음 |
| DPL-C19 | 1절 DPL-C19 | 썼음 |
| DPL-C20 | 1절 DPL-C20 | 썼음 |
| DPL-C21 | 1절 DPL-C21 | 썼음 |
| DPL-D06 | 3절 DPL-D06 | 썼음 |
| DPL-X03 | 1절 DPL-X03 | 썼음 |
| V034 | 2절 V034 | 썼음 |
| V035 | 2절 V035 | 썼음 |
| V037 | 1절 DPL-C05 | 다른 항목에 합침(DPL-C05) |
| V038 | 1절 DPL-C02 | 다른 항목에 합침(DPL-C02) |
| V039 | 2절 V039 | 썼음 |
| V040 | 2절 V040 | 썼음 |
| V047 | 2절 V047 | 썼음 |
| V051 | 2절 V051 | 썼음 |
| V052 | 2절 V052 | 썼음 |
| V055 | 2절 V055 | 썼음 |
| V056 | 2절 V056 | 썼음 |
| V060 | 1절 DPL-C11 | 다른 항목에 합침(DPL-C11) |
| V062 | 2절 V062 | 썼음 |
| DPL-U04 | 2절 DPL-U04(외교 화면), DPL-U05(전령 화면) | 썼음 |
| R2-WB03 | 2절 R2-WB03 | 썼음 |
| R2-WB24 | 2절 R2-WB24 | 썼음 |
| R2-WB09 | 2절 U16 | 다른 항목에 합침(U16) |
| R2-WB34 | 2절 U16 | 다른 항목에 합침(U16) |
| R2-WB12 | 2절 R2-WB12 | 썼음 |
| R2-WB21 | 2절 R2-WB21 | 썼음 |
| R2-WB32 | 2절 R2-WB32 | 썼음 |
| R2-WD04 | 2절 R2-WD04 | 썼음 |
| R2-WB37 | 3절 끝의 알림 글 | 검수 세션 몫으로 옮김(`docs/final2/` 문서) |
| R2-B08 | 3절 끝의 알림 글 | 검수 세션 몫으로 옮김(`docs/final2/` 문서) |
| U16 | 2절 U16 | 썼음 |

합계 57건: 썼음 46(코드 20, 화면 20, 문서 6), 다른 항목에 합침 9, 검수 세션 몫으로 옮김 2, `NEEDS_CONTEXT` 0.
