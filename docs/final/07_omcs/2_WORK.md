# 기사단 군사 지휘 OMCS (U7) 최종 검수 작업 문서

Dec 04, 2026 · @claude

Warband 1.174 + WSE2 x64 + PoP 3.9.5 통합 모듈(설치본 `build\ps3\module`, 기준일 2026-12-04)을 기준으로, 빌드 17단계 OMCS(P22~P34)의 문서·생성기 코드·단계 출력(`build\ps3\16_oso`·`17_omcs`·`18_dfes`)을 읽기 전용으로 대조했다. 지적은 문서 정합성 8건(중 3, 하 5), 코드 결함 7건(중 2, 하 5), 시험 공백·게임 미확인 38건, 정리 후보 7건이다. 시험·빌드·게임은 실행하지 않았다.

## 1. 검수 범위와 읽은 파일

범위: OMCS 본체(지휘관 60명, 군대, 명령, 자율 작전, 장비, 공성, 영주 전환, 작전 그룹, 성장). 군대 프리셋(`omcs_preset.py`)은 U6 담당이라 접점(`hook()`, `omcs_ui_army.py`의 프리셋 분기)만 봤다.

| 구분 | 읽은 것 |
| --- | --- |
| 인계 문서 | `HANDOFF.md` 1절 OMCS 행, 5-7, 5-8, 5-11, 5-15의 OMCS 행과 '못 본 것' 행(:3, :28, :52, :69-71, :126, :356-386, :408-437, :448-500) |
| OMCS 문서 | `docs/omcs/README.md`, `OMCS_PLAN.md`, `OMCS_DECISIONS.md`, `OMCS_03`~`OMCS_15`의 규칙·'확인하지 않은 것' 절, `OMCS_06_NEXT.md` 전체, `OMCS_16_MANIFEST.md` 전체, `OMCS_02_SPIKE.md`:32 |
| 검수 문서 | `docs/review/README.md`, `docs/review/FIREARM_2026-12-02.md`, `docs/review/antigravity/review_omcs.md`(목차만), `docs/oso/OSO_20_ORDERS_RECHECK.md`·`OSO_22_PATROL_BASE_PICK.md`의 OMCS 관련 줄 |
| 생성기(전체) | `omcs_patch.py`, `omcs_ranges.py`, `omcs_core.py`, `omcs_army.py`, `omcs_cmd.py`, `omcs_names.py`, `omcs_order.py`, `omcs_ui.py`, `omcs_ui_cmd.py`, `omcs_ui_army.py`, `omcs_ui_order.py`, `omcs_manifest.py`, `runall.sh` |
| 생성기(일부) | `omcs_growth.py` 1-125, `omcs_siege.py` 1-75, `omcs_ai.py` 1-112, `omcs_lord.py` 1-88, `omcs_group.py` 스크립트 일부(54, 76-124), `omcs_preset.py` 머리와 `hook()`(150-168), `oso_cheat.py` 96-115, `oso_sets.py` 96-102, `oso_scripts.py` 10-19, `oso_screens.py` 12-25 |
| 시험(부분) | `test_omcs.py`:19, `test_omcs_core.py`:13, `test_omcs_group.py`:140-150·312·416, `test_omcs_growth.py`:296, `test_omcs_preset.py`:80-88·195, `test_oso.py`:72·286-300(해석기 산술) |
| 설정·배치 | `omcs_layout.json`, `omcs_ranges.json`, `omcs.json` |
| 빌드 출력 | `build\ps3\16_oso`·`17_omcs`·`18_dfes`·`base15`~`base17`의 레코드 수, `variables.txt` 배치, `presentations.txt`의 연산 912 수, 17단계에서 달라진 txt 목록 |

경로는 모두 `E:\Toybox's\MBB Toybox\` 아래다. 생성기는 `tools\wbmerge\`에 있다.

## 2. 검수 항목과 결과

| 항목 | 결과 | 비고 |
| --- | --- | --- |
| 1. 영주 구간 변환 769건이 16·18단계와 OSO_19~23 뒤에도 맞는가 | 통과 | `build\ps3\16_oso`와 `base16`을 다시 훑은 결과 769행이 `omcs_ranges.json`과 정확히 같다(skip 502, loop 145, test 97, loop_var 9, end 9, test_active 5, nearby 2, 바뀐 블록 177). 18단계 DFES 레코드는 영주 구간 경계를 쓰지 않는다 |
| 1. 수가 달라지면 빌드가 멈추는가 | 통과 | 병종 수 `omcs_patch.py:80-81`, 구간 경계 `omcs_ranges.py:25,114-116`, 행 비교 `omcs_ranges.py:325-327`에서 `PortError` |
| 1. 지휘관 60명 풀 | 통과(지적 1건) | 병종 3124~3183 60명, 레코드 수 고정. 이름 풀이 60명보다 작다 → OMCS-C03 |
| 2. 변수 배치 겹침·여유 | 통과 | OSO 2000~2225(226개), `omcs_pad` 2226~2399(OSO 여유 174칸), OMCS 2400~2575(176개 = `omcs_layout.json`), `dfes_gap` 2576~2699(OMCS 여유 124칸), DFES 2700~2715. 겹침 없음. 배치가 어긋나면 `omcs_patch.py:117-118`에서 멈춤 |
| 2. `OMCS_16_MANIFEST.md` 개수 | 불일치 | 변수·병종·부대 템플릿·메뉴 수는 맞고, 스크립트·화면 번호·문자열·바뀐 블록 수가 낡았다 → OMCS-D01 |
| 3. 주간 정산·보충·해산의 음수 예산 | 통과 | 지출은 모두 `ge omcs_budget`(`omcs_army.py:340,344`)나 상한 계산 뒤에만 뺀다. 음수가 되는 경로를 찾지 못했다 |
| 3. 지휘관 부상·포로·사망·퇴역 때 군대 정리 | 통과(지적 1건) | `omcs_validate`(`omcs_core.py:94-141`)가 매일·로드·정산·만남·화면 진입에서 부대 없는 군대와 상태를 맞춘다. 퇴역은 군대가 없어야 한다(`omcs_ui_cmd.py:16`). 사망·후계는 미구현(사용자 결정, `OMCS_15_FINAL.md` 7절). 유지비 미납과 그룹 임무의 상호작용 → OMCS-C02 |
| 4. 목표가 사라졌을 때 상태 전이 | 통과 | `omcs_target_ok`(`omcs_order.py:32-46`)가 부대 소멸, 부대 번호 재사용(키 비교), 평화, 소유 변경을 처리한다. 그룹은 공격 목표 키를 다시 본다(`omcs_group.py:84,87`) |
| 4. OSO_22 뒤 목표 고르기 쪽 계산 | 통과(지적 1건) | 8줄, 쪽 수 올림과 `val_clamp`, 탭을 바꾸면 쪽 0(`omcs_ui_order.py:76,108-109`). 탭을 바꿔도 선택이 남는다 → OMCS-C04 |
| 5. 숙련 7종(`N_PROF`) 누락 | 통과 | 모집 `omcs_cmd.py:143`, 승급 `omcs_growth.py:85`, 상세 화면 `omcs_ui_cmd.py:136`(문구 `dt_prof1`·`dt_prof2`에 7종), 내보내기는 지휘관 제외(OSO_18 설계) |
| 5. 변이 시험 `EQ` 목록의 연산 번호 의존 | 지적 | `omcs_rk_stats`만 `N_PROF` 기준으로 바뀌었고 나머지는 연산 번호가 그대로 박혀 있다 → OMCS-C07 |
| 6. 화면 규칙(글자 버튼, 금지 기호, 영어 잔재) | 통과 | 17단계 화면 24개에 `create_button_overlay`(912) 0개. 문구 1,282개가 KS X 1001 한글 + ASCII 범위. 화면에 보이는 영문은 `AI 자율 작전`의 `AI`뿐 |
| 6. 입력칸 값 잘림·버튼 시각 구분·기본 디자인 일치 | 미검수 | 게임 화면을 봐야 한다(5절) |
| 6. `OMCS_06_NEXT.md` 5절 '미확인' 수집 | 완료 | 3-3절 OMCS-T01~T14 |
| 7. `omcsconfig.json` 범위 검사 | 통과 | 기본값 범위 검사 `omcs_core.py:29-37`, 읽을 때와 고칠 때 `val_clamp`(`oso_scripts.py:10-19`). 나눗셈에 쓰는 `gw_div`·`gw_step`의 하한이 1(`omcs_growth.py:20`) |
| 7. `ososet*`에 실려 다니는 OMCS 값 | 통과 | 읽을 때 `val_clamp lo hi+1` 뒤 `omcs_cfg_save`(`oso_sets.py:96-102`) |
| 세이브 호환(레코드 순서) | 통과 | 17단계는 스크립트 1086~1282, 화면 106~129, 병종 3124~3188, 부대 템플릿 174, 메뉴 397, 문자열 5395~6676을 끝에만 붙이고 단순 트리거 수(192)를 바꾸지 않는다. `17_omcs/scripts.txt` = `base17/scripts.txt` |
| 정식 빌드에 섞인 시험용 코드 | 통과 | `omcs_probe*.py`는 `omcs_patch.py`·`chain.py`가 부르지 않고, 설치본에 탐침 메뉴·문구가 없다 |
| 비용 면제 치트와 OMCS 비용 계산 | 지적 | 값이 0일 때 나눗셈 → OMCS-C01 |

## 3. 발견 사항

### 3-1. 문서 정합성

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| OMCS-D01 | 중 | `docs/omcs/OMCS_16_MANIFEST.md`(전체, 생성 2026-12-01·커밋 acf1f77) | 목록이 지금 빌드와 다르다. 스크립트 193개(1030~1222) → 197개(1086~1282, `omcs_ch_budget`·`omcs_ps_plan`·`omcs_ps_fill`·`omcs_ps_set` 없음), 화면 번호 98~121 → 106~129, 문자열 1257개(4928~6184) → 1282개(5395~6676), 바뀐 원본 블록 193 → 199(`prsnt_oso_cheat`, `oso_ei_ext`, `oso_ps_ext`, `oso_set_ext_r`, `oso_set_ext_w` 없음). 소스 목록에 `omcs_preset.py`·`omcs_probe_kit.py`·`test_omcs_preset.py`가 없다. 변수 176·병종 65·부대 템플릿 1·메뉴 1은 맞다 | `build\ps3\16_oso`와 `17_omcs`의 레코드 수 비교, `omcs_patch.py`의 `SCRIPTS` 구성. `OMCS_06_NEXT.md:97`(K11)은 스크립트가 바뀌면 목록을 다시 만들라고 한다 | `omcs_manifest.py`로 `build\ps3` 기준 목록을 다시 만든다 | 확정 |
| OMCS-D02 | 중 | `docs/omcs/OMCS_06_NEXT.md:12,21,24,30`, `docs/omcs/README.md:5`, `HANDOFF.md:360` | 설치본과 시험 입력을 옛 이름(`build\od2\module`, `build\fa4`, `build\fa4\base15`, `--compare build\od2\module`)으로 적었다. 지금 설치본은 `build\ps3\module`, 시험 입력은 `build\ps3\base15`~`base17` | 검수 공통 배경(컨트롤러가 오늘 바이트 일치 확인), `build\ps3` 폴더 구성 | 세 문서의 설치본·입력 경로를 `ps3`로 고치거나 "작성 당시" 표시를 붙인다 | 확정 |
| OMCS-D03 | 중 | `tools/wbmerge/test_omcs.py:19`, `tools/wbmerge/test_omcs_core.py:13` ↔ `docs/omcs/OMCS_06_NEXT.md:57` | 문서는 "16단계를 다시 만들면 시험 파일의 기본 경로도 고친다"고 하는데 기본 경로가 아직 `build\fa4\base16`이다(스크립트 1037개, 지금 `base16`은 1086개). 인자 없이 돌리면 옛 16단계에 대고 시험한다. `runall.sh`는 폴더를 인자로 주므로 전체 시험에는 영향이 없다 | 두 파일의 `SRC` 줄, `build\fa4\base16`과 `build\ps3\base16`의 스크립트 수 | 기본 경로를 `build\ps3\base16`으로 바꾸거나 인자 없으면 멈추게 한다 | 확정 |
| OMCS-D04 | 하 | `HANDOFF.md:70` | 결정 범위를 "A100~A119, B1~B22"로 적었다. `docs/omcs/README.md:25`와 `OMCS_DECISIONS.md`는 B1~B68 | 두 문서 비교 | B1~B68로 고친다 | 확정 |
| OMCS-D05 | 하 | `docs/omcs/OMCS_06_NEXT.md:85` | 슬롯 지도가 낡았다. 목표 화면 1430~1446 → 1430~1452(`omcs_ui_order.py:10-12`, 탭 8칸 추가), 기록 종류 "44까지" → 51, `trp_omcs_store_3`의 1035(`OD_OWN`, `omcs_order.py:17`) 없음. "확인 패널 번호 20~37"은 이제 OSO도 같은 `oso_confirm`에서 20~22(`oso_orders.py`), 30(`oso_preset.py`), 60~62(`oso_sets.py`)를 쓴다(화면마다 들어올 때 0으로 되돌려 실제 충돌은 없다) | 해당 소스의 상수 | 슬롯 지도를 고치고 확인 패널 번호가 화면별로 독립이라는 점을 적는다 | 확정 |
| OMCS-D06 | 하 | `docs/omcs/OMCS_06_NEXT.md` 2·3절, `tools/wbmerge/runall.sh` | 파일 목록에 `omcs_preset.py`·`omcs_probe_kit.py`·`test_omcs_preset.py`가 없고, 전체 시험 40건에 `test_omcs_preset.py`가 들어 있지 않다(U6·U9 접점) | `runall.sh`의 작업 목록, `OMCS_06_NEXT.md:21` | 목록에 넣고 `runall.sh`에 프리셋 시험을 더할지 정한다 | 확정 |
| OMCS-D07 | 하 | `docs/omcs/OMCS_DECISIONS.md:56-57`, `docs/omcs/OMCS_PLAN.md:26` | B1 "17단계가 마지막이어야 함"과 B2 "OSO 2000 + 174"는 18단계(DFES)와 OSO 변수 226개 이전 서술이다. PLAN:26은 `triggers`·`languages`를 바뀌는 txt로 적었지만 17단계에서 실제로 달라지는 것은 conversation, menus, mission_templates, party_templates, presentations, quick_strings, scripts, simple_triggers, troops, variables다 | `build\ps3\16_oso`와 `17_omcs` 파일 비교, `variables.txt` 배치 | 뒤 단계가 영주 구간을 쓰지 않아야 한다는 조건과 지금 배치(여유 174칸)를 주석으로 붙인다 | 확정 |
| OMCS-D08 | 하 | `HANDOFF.md:3` ↔ `HANDOFF.md:500`, `docs/oso/OSO_22_PATROL_BASE_PICK.md:13,124` | 첫머리 요약이 "군사 명령 목표 고르기에도 소유 탭. 설치본 `build\pk2`, p23에서 게임 확인"으로 이어져 목표 고르기 화면까지 게임에서 본 것처럼 읽힌다. 뒤 절은 p23에 군대가 없어 이 화면을 게임에서 보지 못했다고 적는다 | 세 곳 비교 | 요약에 "목표 고르기 화면은 해석기만"을 덧붙인다 | 확정 |

### 3-2. 코드 결함

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| OMCS-C01 | 중(엔진이 0 나눗셈에서 멈추면 상) | `tools/wbmerge/omcs_army.py:195`, `tools/wbmerge/oso_cheat.py:107` | 치트 `비용, 유지비 면제`(`oso_ch_mfree`)를 켜면 `omcs_price`가 0을 돌려주는데, `omcs_plan`의 보충 계획(둘째 인자 0)은 `store_div :l32 :l23 :l33`에서 그 값으로 나눈다. 목표보다 병력이 모자란 군대가 있으면 군대 관리 목록(`omcs_ui_army.py:67`, 줄마다 `omcs_plan :l5 0 0`), 보충 확인(`omcs_ui_army.py:102,109`), 자동 보충(`omcs_army.py:295` → `omcs_fill` :226)에서 0으로 나눈다. 프리셋 쪽 `omcs_ps_plan`은 같은 자리에 `gt :l30 0`이 있다(`omcs_preset.py:93`) | 소스 대조. 해석기는 0 나눗셈에서 예외를 낸다(`test_oso.py:72`). 이 경로를 도는 시험이 없고(`mfree`는 `test_omcs_preset.py:87`의 프리셋 편성에서만), 게임 확인도 모집 패널과 상세 화면뿐이다(`OSO_20_ORDERS_RECHECK.md:132,142`) | `omcs_plan`에도 `gt :l33 0`을 넣고(0이면 예산 제한 없음), 비용 면제 + 일반 편성 보충 시험을 더한다 | 확정(코드 경로). Warband 엔진의 0 나눗셈 결과는 미확인 |
| OMCS-C02 | 중 | `tools/wbmerge/omcs_army.py:342`, `tools/wbmerge/omcs_core.py:69`, `tools/wbmerge/omcs_group.py:89-93` | 그룹 임무를 수행하던 군대가 주간 정산에서 유지비를 못 내면 `omcs_order_clear`가 불리는데, 칸 35(그룹이 내린 명령 표시)를 먼저 0으로 하지 않아 칸 37(받은 임무 번호)이 칸 36(마친 임무 번호)으로 복사된다. 다음 정산에서 유지비를 내도 `omcs_gr_run`이 이 군대를 '마침'으로 세어 같은 임무(순찰·방어·추종처럼 끝이 없는 임무 포함)를 다시 주지 않는다. 문서는 "유지비 부족은 풀린 뒤 받는다"(`OMCS_13_GROUPS.md:35`), "다음 정산에 내면 재개"(`OMCS_07_ARMIES.md:30`)라고 적고, `OMCS_06_NEXT.md:99`(K9)는 바로 이 표시를 조심하라고 한다 | 소스 대조. `test_omcs_group.py:142`는 임무를 받기 전에 미납이던 군대만 본다 | 미납 분기에서 칸 35를 0으로 한 뒤 명령을 거두거나, 미납으로 끊긴 임무는 마친 것으로 본다고 문서에 적는다 | 추정(코드 경로는 읽었으나 해석기로 돌려 보지 않았고, 의도일 가능성이 있다) |
| OMCS-C03 | 하 | `tools/wbmerge/omcs_names.py:30`, `tools/wbmerge/omcs_cmd.py:107` | 이름이 문화별 남 40 + 여 16 = 56개인데 지휘관 자리는 60개다. 안 쓰는 이름을 40번 뽑아 찾는 방식이라 한 기사단에서 56명을 넘거나 한 성별로 몰리면 같은 이름이 나온다. 계획의 "문화별 40개 이상"(`OMCS_PLAN.md` P25, `OMCS_05_COMMANDERS.md:20`)은 채웠다 | 소스 | 겹치면 번호를 붙이거나 이름을 늘린다. 그대로 두면 알려진 한계로 적는다 | 확정 |
| OMCS-C04 | 하 | `tools/wbmerge/omcs_ui_order.py:108-109` | 목표 고르기에서 종류·소유 탭을 바꾸면 쪽만 0으로 되돌리고 선택(`omcs_od_sel`)은 그대로 둔다. 바뀐 목록에 없는 목표가 선택된 채 남아 `명령` 버튼으로 내릴 수 있다 | 소스(탭 이벤트, 실행 버튼 :112-117) | 탭을 바꿀 때 선택을 지운다 | 확정(게임 미확인) |
| OMCS-C05 | 하 | `tools/wbmerge/omcs_ui.py:52-62`, `tools/wbmerge/oso_screens.py:24-25` | OMCS 수치 설정의 쪽 제목 바꿔치기가 0~9쪽만 다룬다. 매개변수가 늘어 11번째 쪽이 생기면 OSO 시설 제목이 나온다. 지금은 118개·10쪽이라 드러나지 않는다 | 소스 | 쪽 수를 매개변수에서 계산해 검사(빌드 중단)한다 | 추정(잠재) |
| OMCS-C06 | 하 | `tools/wbmerge/omcs_lord.py:72-83` | 원본 스크립트를 감싸는 훅이 지역 변수 `:l90`~`:l99`를 쓰는데, 원본 스크립트의 지역 변수 수가 그 번호에 닿는지 검사하지 않는다 | 소스 | 감쌀 때 원본의 가장 큰 지역 변수 번호를 확인해 겹치면 멈춘다 | 추정(지금 빌드에서 겹침을 재지 않았다) |
| OMCS-C07 | 하 | `tools/wbmerge/test_omcs_growth.py:296`, `tools/wbmerge/test_omcs_group.py:416` | 변이 시험의 동치 목록 `EQ`가 스크립트 이름과 연산 순번(`('omcs_bt_end', 12)`, `('omcs_gr_make', 17)` 등)으로 적혀 있다. `omcs_rk_stats`만 `N_PROF`로 계산하게 고쳤고 나머지는 연산이 하나만 끼어도 어긋난다(`FIREARM_2026-12-02.md` 4절과 같은 실패) | 소스 | 순번 대신 연산 문자열로 적는다(`test_omcs_lord.py:233` 방식) | 확정 |

### 3-3. 시험 공백·게임 미확인

| ID | 항목 | 출처 문서 | 지금도 유효한가 | 확인 방법 제안 |
| --- | --- | --- | --- | --- |
| OMCS-T01 | 용병·무소속·반란 상태의 본부 표시 | `OMCS_06_NEXT.md` 5절(:104-122), `docs/review/README.md` 7절 | 유효(해석기만) | 국가 상태가 다른 세이브로 본부 화면 진입 |
| OMCS-T02 | 군사 본부 2~4등급 건설 | `OMCS_06_NEXT.md` 5절 | 해소로 보임(`docs/review/README.md` 6절에 1→5등급 건설 확인) | 문서에서 지운다 |
| OMCS-T03 | 이름 입력칸에 한글 직접 입력 | `OMCS_06_NEXT.md` 5절 | 유효 | 모집·상세 화면에서 한글 이름 입력 |
| OMCS-T04 | 불사조 외 18개 기사단의 외형·장비·편성 | `OMCS_06_NEXT.md` 5절, `OMCS_10_GEAR.md` 5절 | 유효 | 다른 기사단 세이브나 치트로 기사단을 바꿔 모집·편성 |
| OMCS-T05 | 원본 빌드와 하루 처리 시간 비교 | `OMCS_06_NEXT.md` 5절 | 유효 | 같은 세이브로 하루 넘김 시간 재기 |
| OMCS-T06 | 병종 수만 줄었을 때(OMCS 없는 빌드) 로드 | `OMCS_06_NEXT.md` 5절, `OMCS_02_SPIKE.md:32`, `OMCS_15_FINAL.md` 8절 | 유효 | 시험 세이브 사본으로 이전 빌드 로드 |
| OMCS-T07 | 그룹: 집결 48시간 한도, 유지비 부족, 동결, 영주 구성원, 추종·공격·참여·복귀 임무 | `OMCS_06_NEXT.md` 5절, `OMCS_13_GROUPS.md` 7절(:76) | 유효(해석기만). OMCS-C02와 함께 볼 것 | 그룹 2개 이상 편성 뒤 임무별 진행 |
| OMCS-T08 | 영주(전환된 지휘관)의 공략·참여, 원수, 도시 영지 | `OMCS_06_NEXT.md` 5절, `OMCS_12_LORDS.md` 7절(:72) | 유효 | 독립 왕국 세이브에서 영주 임명 뒤 진행 |
| OMCS-T09 | 퇴역한 자리를 다시 쓸 때 옛 기록의 이름 | `OMCS_06_NEXT.md` 5절 | 알려진 한계(결함 아님) | 문서 유지 |
| OMCS-T10 | 방어·합류·긴급 후퇴를 끝까지, 만남 메뉴의 추종·명령 버튼 | `OMCS_06_NEXT.md` 5절, `OMCS_08_ORDERS.md` 5절(:57) | 유효 | 군대에 명령을 내려 끝까지 관찰 |
| OMCS-T11 | 거점 안 후퇴 대기, 한계 거리에서 놓아주기, 자율 작전 중 자동 보충 | `OMCS_06_NEXT.md` 5절, `OMCS_09_AI.md` 6절(:73) | 유효 | 자율 작전을 켜고 며칠 진행 |
| OMCS-T12 | 불사조 외 기사단의 계급별 장비 외형 | `OMCS_06_NEXT.md` 5절 | 유효 | OMCS-T04와 함께 |
| OMCS-T13 | 영주·플레이어 주도 공성 참여, 봉신 상태 참여, 도시 함락, 정상 수비대 | `OMCS_06_NEXT.md` 5절, `OMCS_11_SIEGE.md` 6절(:64) | 유효 | 전쟁 중 세이브에서 공략 명령 |
| OMCS-T14 | 만남 메뉴 `살펴본다` 뒤 지도 이탈 1회 | `OMCS_06_NEXT.md` 5절 | 유효(재현 미확인) | 만남 메뉴 반복 |
| OMCS-T15 | 인물 목록 전체 스크롤, P32에서 다시 보기로 한 항목 | `OMCS_03_RANGES.md` 6절(:60) | 유효 | 인물 기록 화면에서 지휘관 구간 스크롤 |
| OMCS-T16 | 기반 단계의 남은 항목 | `OMCS_04_BASE.md` 5절(:48) | 일부 유효(본부 등급은 T02로 해소) | T01과 함께 |
| OMCS-T17 | 지휘관 모집·상세의 남은 항목 | `OMCS_05_COMMANDERS.md` 5절(:49) | 일부 유효(한글 입력, 다른 기사단) | T03·T04와 함께 |
| OMCS-T18 | 군대 편성의 남은 항목 | `OMCS_07_ARMIES.md` 6절(:55) | 유효 | 편성·보충·넘기기 반복 |
| OMCS-T19 | 전투 문장, 순찰대 깃발, 중립 거점에 방어 명령이 거부되지 않는 점 | `OMCS_08_ORDERS.md` 5절 | 유효 | 방어 명령 목표를 중립 거점으로 |
| OMCS-T20 | 봉신·용병 상태의 자율 작전, 관리인 순찰대의 세력 | `OMCS_09_AI.md` 6절 | 유효 | 국가 상태별 세이브 |
| OMCS-T21 | 저장 뒤 장비와 접두사 유지, 화살 수량, 투척·화살의 전투 사용, 군마 접두사 | `OMCS_10_GEAR.md` 5절(:46) | 유효 | 장비를 바꾼 뒤 저장·로드·전투 |
| OMCS-T22 | 다른 영주 합류, 24시간 그대로 진행, 자율 공성의 자연 발생, 영지 배분 화면 | `OMCS_11_SIEGE.md` 6절 | 유효 | 공성 진행 관찰 |
| OMCS-T23 | 영주 12명 이상일 때 쪽 넘김, 영지 8곳 넘는 쪽, 자연 포로·탈출, 왕국에 거점이 없을 때 | `OMCS_12_LORDS.md` 7절 | 유효 | 영주·영지가 많은 세이브 |
| OMCS-T24 | 총사령관 효과, 군대 수십 개일 때 속도 | `OMCS_13_GROUPS.md` 7절 | 유효 | 치트로 군대를 늘려 측정 |
| OMCS-T25 | 성장: 자동 승급 장면 | `OMCS_14_GROWTH.md` 7절(:67), `HANDOFF.md:385` | 유효(5개 항목은 P34에서 확인, 자동 승급 장면은 남음) | 자동 승급 설정을 켜고 조건 충족 |
| OMCS-T26 | 수백 일 플레이, 왕국의 장기 흐름 비교, 정리하지 않은 세이브를 이전 OMCS 빌드로 | `OMCS_15_FINAL.md` 6절(:57), `docs/review/README.md` 7절 | 유효 | 장기 진행 세이브 |
| OMCS-T27 | 아이콘을 넣은 뒤 영지 배정 버튼, 확인 팝업 일부 | `docs/review/README.md:116`, `HANDOFF.md:385` | 유효 | 영주 화면에서 영지 배정, 각 확인 패널 열기 |
| OMCS-T28 | rv10 설치 직후 게임이 한 번 시작되지 않은 원인 | `docs/review/README.md:117` | 유효(원인 모름) | 재현되면 로그 확인 |
| OMCS-T29 | 승급 때 화기 숙련 상승, 기존 지휘관의 화기 0 | `docs/review/FIREARM_2026-12-02.md` 7절(:78) | 유효(논리 시험만) | 승급 뒤 상세 화면의 화기 값 |
| OMCS-T30 | OSO_22 뒤 군사 명령 목표 고르기(종류·소유 탭, 8줄) | `docs/oso/OSO_22_PATROL_BASE_PICK.md:13,124`, `HANDOFF.md:500` | 유효(p23에 군대가 없어 해석기만) | 군대가 있는 세이브에서 목표 화면, OMCS-C04도 같이 |
| OMCS-T31 | 비용 면제 중 모집 화면 주급 표시(od8) | `docs/oso/OSO_20_ORDERS_RECHECK.md:146` | 유효(게임 미확인) | 치트를 켜고 모집 화면 |
| OMCS-T32 | 비용 면제 + 일반 편성 군대의 보충·군대 목록(OMCS-C01) | 새로 찾음 | 유효(시험 없음, 게임 미확인) | 해석기 시험 추가 뒤 치트를 켜고 병력이 모자란 군대로 군대 관리 진입 |
| OMCS-T33 | 그룹 임무 중 유지비 미납 뒤 재개(OMCS-C02) | 새로 찾음 | 유효(시험 없음) | `test_omcs_group.py`에 임무 수행 중 미납 → 납부 경우 추가 |
| OMCS-T34 | `test_omcs_preset.py`가 전체 시험(`runall.sh`)에 없음 | 새로 찾음(U6·U9 접점) | 유효 | `runall.sh`에 넣을지 결정 |
| OMCS-T35 | 지휘관 이름 겹침(OMCS-C03) | 새로 찾음 | 유효(시험 없음) | 한 문화 57명 이상 모집하는 해석기 시험 |
| OMCS-T36 | 목표 고르기 탭 전환 뒤 선택 유지(OMCS-C04) | 새로 찾음 | 유효 | T30과 함께 |
| OMCS-T37 | 입력칸(이름 230폭, 편성 수치 칸)에서 값이 잘리지 않는지, 버튼과 글자의 구분, 기본 디자인 일치 | 화면 규칙(검수 공통) | 유효(이번 검수는 코드만) | 24개 화면을 차례로 열어 눈으로 확인 |
| OMCS-T38 | 용병·무소속·반란 본부, 불사조 외 기사단, 수백 일 플레이는 해석기만 | `docs/review/README.md` 7절 | 유효(T01·T04·T26과 겹침, 출처만 다름) | 위 항목으로 묶어 처리 |

### 3-4. 정리 후보

| ID | 대상 | 이유 |
| --- | --- | --- |
| OMCS-X01 | `build\omcs_p22a`~`omcs_p25b` 등 단계별 빌드 폴더와 `build\omcs_p*_result.json`, `omcsprobe*.json` | 개발 중 탐침 결과. `OMCS_06_NEXT.md` 7절도 정리 후보로 적었다 |
| OMCS-X02 | `tools/wbmerge/omcs_probe.py`, `omcs_probe2.py`~`omcs_probe13.py` | 정식 빌드가 부르지 않는 일회성 탐침. `omcs_probe_kit.py`는 DFES 탐침이 쓰므로 남긴다 |
| OMCS-X03 | 상태 `CS_RETIRE`와 문구 `s_ret`(`퇴역 처리 중`) — `omcs_core.py:10`, `omcs_cmd.py:88,227` | 이 상태로 바꾸는 코드가 없다(퇴역은 바로 처리). 상수는 범위 경계로 쓰이므로(`omcs_core.py:96,102,104`, `omcs_gear.py:63`, `omcs_lord.py:22`) 지울 때 경계를 같이 고쳐야 한다 |
| OMCS-X04 | "아직 열리지 않은 화면입니다" 분기와 문구 — `omcs_ui_cmd.py:28,173`(`dt_soon`), `omcs_ui_army.py:118`(`soon`), `omcs_ui.py:33`(`soon`) | 상세 8개, 군대 8개 버튼이 모두 구현되어 닿지 않는 코드다(본부 쪽은 `OPEN`이 6개 버튼을 모두 담아 같은 것으로 추정) |
| OMCS-X05 | `test_omcs.py:19`, `test_omcs_core.py:13`의 옛 기본 경로 | OMCS-D03과 같은 것 |
| OMCS-X06 | `docs/omcs/OMCS_06_NEXT.md` 1·5·6절의 옛 설치본 서술과 이미 해소된 미확인 항목(T02) | `HANDOFF.md`와 `docs/review/README.md`가 뒤 상태를 담고 있어 중복·낡은 서술 |
| OMCS-X07 | `docs/omcs/OMCS_16_MANIFEST.md` | 다시 만들지 않을 것이면 "2026-12-01 시점" 표시를 붙이거나 지운다(OMCS-D01) |

## 4. 화면 목록

게임 확인 여부는 문서 기록 기준이다. `docs/review/README.md` 6절은 rv4~rv11에서 "OMCS 20종"을 봤다고 적지만 화면 이름을 하나씩 적지 않아, 아래의 '확인'은 그 묶음에 들어간 것으로 본 것이다(추정).

| 화면(presentation·메뉴 이름) | 진입 경로 | 생성기 파일 | 문서상 게임 확인 여부 |
| --- | --- | --- | --- |
| `prsnt_omcs_hq` 군사 지휘 본부 | 기사단 본부 화면의 군사 지휘 버튼, 또는 야영 메뉴 `기사단 군대 지휘`(조회·명령만) | `omcs_ui.py` | 확인(용병·무소속·반란 상태는 미확인) |
| `prsnt_omcs_settings` 군사 지휘 설정 | 본부 화면(`omcs_ui.py:127`), OSO 설정 화면의 버튼(슬롯 1040) | `omcs_ui.py` | 확인(설정 4종) |
| `prsnt_omcs_config` 수치 설정(10쪽) | 군사 지휘 설정 → 수치 설정 | `omcs_ui.py`, `oso_screens.py` | 확인(rv11) |
| `prsnt_omcs_list` 지휘관 관리 | 본부 `지휘관 관리`, 군대 관리의 `대기 지휘관` | `omcs_ui_cmd.py` | 확인 |
| `prsnt_omcs_recruit` 지휘관 모집 | 지휘관 관리 `모집`(요새에서만) | `omcs_ui_cmd.py` | 확인(한글 입력 미확인) |
| `prsnt_omcs_detail` 지휘관 상세 | 지휘관 관리의 줄, 모집 직후 | `omcs_ui_cmd.py` | 확인 |
| `prsnt_omcs_budget` 군사 예산 | 본부 `군사 예산`(요새에서만) | `omcs_ui_cmd.py` | 확인 |
| `prsnt_omcs_armies` 군대 관리 | 본부 `군대 관리`·`군사 명령`, 예산의 `군대별 보기` | `omcs_ui_army.py` | 확인(비용 면제 중은 미확인, OMCS-C01) |
| `prsnt_omcs_army` 군대 상세 | 군대 관리의 줄, 상세의 `군대 상세`, 만남 메뉴 | `omcs_ui_army.py` | 확인 |
| `prsnt_omcs_compose` 병력 편성 | 군대 상세 `병력 편성`, 상세의 `군대 상세`(군대 없음), 모집의 `편성 설정` | `omcs_ui_army.py`(프리셋 분기는 U6) | 확인 |
| `prsnt_omcs_orders` 군사 명령 | 군대 상세·지휘관 상세 `군사 명령`, 만남 메뉴 | `omcs_ui_order.py` | 확인 |
| `prsnt_omcs_target` 목표 고르기 | 군사 명령·그룹 임무에서 목표가 필요한 명령 | `omcs_ui_order.py` | OSO_22 뒤 모습은 미확인(T30) |
| `prsnt_omcs_ai` 자율 작전 | 군사 명령의 자율 작전 | `omcs_ai.py` | 확인 |
| `prsnt_omcs_gear` 지휘관 장비 | 지휘관 상세 `장비 관리` | `omcs_gear.py` | 확인(불사조 외 기사단 미확인) |
| `prsnt_omcs_lords` 영주 관리 | 본부 `영주 관리`(독립 왕국 국왕만) | `omcs_lord.py` | 확인 |
| `prsnt_omcs_lord` 영주 임명·해임 | 지휘관 상세 `영주 관리`, 영주 관리의 줄 | `omcs_lord.py` | 확인 |
| `prsnt_omcs_fief` 영지 배정 | 영주 화면의 영지 배정 | `omcs_lord.py` | 아이콘 넣은 뒤 미확인(T27) |
| `prsnt_omcs_groups` 작전 관리 | 본부 `작전 관리`, 군대 상세 `작전 그룹`(그룹 없음) | `omcs_group.py` | 확인 |
| `prsnt_omcs_group` 작전 그룹 상세 | 작전 관리의 줄, 군대 상세 `작전 그룹` | `omcs_group.py` | 확인 |
| `prsnt_omcs_gpick` 그룹에 넣을 군대 | 그룹 상세의 군대 추가 | `omcs_group.py` | 미상(문서에 이름이 없다) |
| `prsnt_omcs_gorder` 그룹 임무 | 그룹 상세의 임무 | `omcs_group.py` | 미상(임무별 진행은 해석기만, T07) |
| `prsnt_omcs_council` 군사 회의 | 작전 관리 쪽 버튼(진입 버튼 위치는 화면 코드를 읽지 않아 추정) | `omcs_group.py` | 미상 |
| `prsnt_omcs_rank` 계급 관리 | 지휘관 상세 `계급 관리` | `omcs_growth.py` | 확인(자동 승급 장면 미확인) |
| `prsnt_omcs_loyal` 충성도 정보 | 지휘관 상세 `충성도 정보` | `omcs_growth.py` | 확인 |
| `menu_omcs_army` 군대 만남 메뉴 | 지도에서 기사단 군대와 만남 | `omcs_army.py` | 일부(추종·명령 버튼 미확인, T10·T14) |
| 야영 메뉴 항목 `mno_omcs_camp`(`기사단 군대 지휘`) | 야영 → 행동 | `omcs_patch.py`, `omcs_ui.py` | 확인 |
| OSO 치트 화면의 군사 예산 버튼(`omcs_ch_budget`) | 기사단 설정 → 치트 | `oso_cheat.py` | U3·U6 범위(여기서는 접점만) |
| 공용 확인 패널(`oso_confirm` 20~37) | 모집·퇴역·배정·회수·해산·편성·보충 등 | `oso_patch.py`, 각 화면 | 일부 미확인(T27) |

## 5. 검수하지 못한 것과 이유

- 읽지 못한 생성기 본문: `omcs_gear.py` 전체, `omcs_banner.py`, `omcs_vm.py`, `omcs_siege.py` 76-105, `omcs_ai.py` 113-159, `omcs_lord.py` 89-165(화면), `omcs_group.py`의 화면과 나머지 스크립트, `omcs_growth.py` 126-182(화면). 분량 때문에 스크립트 부분과 0 나눗셈·화면 연산 훑기만 했다. 이 파일들의 화면 이벤트 논리는 확인하지 않았다.
- 시험 파일 내용: 기본 경로, `EQ` 목록, 일부 경우만 Grep으로 봤다. 시험이 무엇을 빠뜨렸는지는 3-3절에 적은 것 이상으로 재지 않았다.
- `OMCS_00_AUDIT.md`, `OMCS_01_DESIGN.md`, `OMCS_02_SPIKE.md` 본문과 `docs/review/antigravity/review_omcs.md` 본문(목차만 봄). 뒤 문서와의 수치 대조는 하지 않았다.
- `HANDOFF.md` 5-15절은 OMCS 행과 '못 본 것' 행만 봤다.
- 입력칸 값 잘림, 버튼의 시각 구분, 팝업·버튼의 기본 디자인 일치는 게임 화면이 필요해 판단하지 않았다(T37).
- OMCS-C01의 실제 결과(멈춤인지 0인지)는 Warband 엔진 동작을 확인하지 못해 적지 않았다. OMCS-C02·C05·C06은 해석기로 돌려 보지 않았다(시험·생성기 실행 금지).
- 4절의 '확인'은 "OMCS 20종"이라는 묶음 기록에 기대어 적었고, 화면별 화면 기록(스크린샷)을 대조하지 않았다.
- 군대 프리셋(`omcs_preset.py` 본문, `test_omcs_preset.py`)은 U6 범위라 접점만 봤다.
