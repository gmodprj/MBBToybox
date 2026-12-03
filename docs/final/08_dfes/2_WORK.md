# 중립 세력 국가화(DFES, 빌드 18단계) 최종 검수 작업 문서

Dec 04, 2026 · @claude

DFES 생성기(`tools/wbmerge/dfes_*.py`) 12개와 문서 9종, 지금 설치본(`build\ps3\module` = `build\ps3\18_dfes`)의 생성 결과를 읽기 전용으로 대조했다. 기준: Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 2026-12-04. 지적은 문서 정합성 10건(중 3·하 7), 코드 7건(중 1·하 6), 시험 공백·게임 미확인 22건, 정리 후보 6건이다. 세이브 번호와 '기본 꺼짐 = 원본 동작'에서는 결함을 찾지 못했다.

## 1. 검수 범위와 읽은 파일

시험·빌드·생성기·게임은 실행하지 않았다. 생성 결과는 읽기 전용 덤프(저장소 밖 임시 도구)와 Grep으로만 확인했다.

| 구분 | 파일 | 읽은 범위 |
| --- | --- | --- |
| 문서 | `HANDOFF.md` | 1절(13·29행), 5-9절(388~402행), DFES를 언급한 줄 전부(484행 등) |
| 문서 | `docs/dfes/README.md`, `DFES_00_REVIEW.md`, `DFES_01_DESIGN.md`, `DFES_02_PLAN.md`, `DFES_03_LOG.md`, `DFES_04_POWER_REVIEW.md`, `DFES_05_RECHECK.md`, `DFES_DECISIONS.md` | 전부 |
| 문서 | `docs/review/antigravity/review_dfes_code.md` | 항목 표 1~18, U1~U6, ?1~?10 |
| 문서 | `docs/review/antigravity/review_dfes_ui.md` | 제목, 5절, 6절만 |
| 문서 | `docs/oso/OSO_10_UI_UX.md` | 1-1절 |
| 코드 | `dfes_patch.py`, `dfes_data.py`, `dfes_dsl.py`, `dfes_hooks.py`, `dfes_scripts.py`, `dfes_ranges.py`, `dfes_state.py`, `dfes_raid.py`, `dfes_power.py`, `dfes_sites.py`, `dfes_view.py`, `dfes_ui.py` | 전부 |
| 코드 | `test_dfes.py` | 머리, `files()`, `MUT`·`mutate()`·`main`(1605~1714행) |
| 코드 | `dfes_probe.py`, `dfes_probe2.py`, `dfes_probe3.py`, `dfes_preview.py` | 머리, import, 쓰는 API |
| 코드 | `dfes_ranges.json` | 파이썬으로 종류별 집계(516건) |
| 접점 | `oso_scripts.py` 755~925행, `oso_const.py` 180~184행, `omcs_group.py`·`omcs_ai.py`·`omcs_core.py`의 관계 판정 줄, `ui_icons.py` 60~100행, `chain.py`·`build_complete.ps1`의 DFES 줄 | 해당 부분 |
| 생성 결과 | `build\ps3\16_oso`, `17_omcs`, `18_dfes`, `module`, `base17`의 `variables.txt`·`troops.txt`·`factions.txt`·`party_templates.txt`·`quick_strings.txt`·`conversation.txt`·`presentations.txt`·`scripts.txt`·`simple_triggers.txt`·`meshes.txt`·`module.ini` | 레코드 수, 끝 부분, DFES 스크립트 덤프, 화면 3개 덤프 |
| 설치본 | 게임 폴더의 `module.ini`, `Resource\ic_dfes.brf`, `Textures\ic_dfes.dds` | 빌드 결과와 비교(읽기만) |

## 2. 검수 항목과 결과

| 항목 | 결과 | 비고 |
| --- | --- | --- |
| 1. 세이브 번호: 병종 | 일치 | 3189(`trp_dfes_singal_1`)~3241(`trp_dfes_store`), 모두 3242개. 17단계 출력은 3189개로 DFES 작성 때와 같다(OSO_19~23은 예약 병종 `trp_oso_store_5~10`과 `oso_pad`를 써서 수가 늘지 않았다) |
| 1. 세이브 번호: 전역 변수 | 일치 | 2576~2699 `dfes_gap_0~123`(124칸), 2700 `dfes_ver`, 2701~2714 설정 14개, 2715 `dfes_pad_v7`, 모두 2716개. `dfes_patch.py:37`이 병종 수가 3189가 아니거나 변수가 2700을 넘으면 멈춘다 |
| 1. 세이브 번호: 슬롯 | 일치 | 세력 슬롯 300, 거점 슬롯 790~792는 17단계까지 리터럴 사용 0건이고 18단계에서만 쓴다. 외교 배열 2520·2730·2940은 원본 것 그대로 쓴다 |
| 1. `dfes_ver` 3, `dfes_pad_v7` | 일치 | 문서(`DFES_05_RECHECK.md:107` '세이브 판 3 그대로')와 같다. 다만 `DFES_01_DESIGN.md:69`의 칸 번호가 하나 어긋난다(DFES-D03) |
| 1. 레코드 수 | 일치 | 스크립트 1283 → 1328(+45), 화면 130 → 133, 파티 틀 175 → 214(+39), 단순 트리거 192 그대로, `factions.txt` 그대로. 18단계가 바꾸는 txt는 12개 |
| 2. 기본 꺼짐 = 원본 동작 | 지적 없음 | `dfes_capture`·`dfes_order`·`dfes_assault`·`dfes_tick`의 목표·출현·선전포고·치유·`dfes_step`의 쇠퇴 전이가 모두 `dfes_on 1`로 거른다. 구간 확장(516건)은 세력 슬롯 300 = 1, 병종 슬롯 2 = 2일 때만 통과한다. 한 번도 켜지 않은 세이브는 상태 전이가 없다 |
| 2. 꺼져 있어도 남는 변화 | 문서와 같음 | `set_player_relation_with_faction` 동안 `ptw_relation_pct` 0(원본이 0보다 클 때만 곱하므로 배율 없음), 업적 칸 가드 2곳, 1시간 틱 비용, 처형된 중립 영웅의 병종 슬롯 10을 -1로. 건국 이력이 있으면 꺼도 유예·강화 금지·부대 크기·멸망 판정은 돈다(D7, 의도) |
| 2. 실패 조건 전파 | 지적 없음 | `dfes_*` 45개, `oso_op_tick`, `omcs_tick`, `oso_validate`의 맨 바깥에 조건 연산이 없다. 단순 트리거 191은 `oso_op_tick` → `omcs_tick` 순이고 `omcs_tick` 첫 줄이 `dfes_tick`이다 |
| 3. 상태 전이·멸망 뒤 남는 것 | 지적 5건 | DFES-C01~C05 |
| 4. 놀도르 제외·13세력 표 | 지적 없음 | `NATIONS` 13개, 영웅 17명, `SPOTS` 19개, `KIN` 13x13이 `factions.txt`와 맞다. 구간 25~43 안의 비대상 6개(dshar_raiders 26, noldor_elves 27, cb5_background 29, mettenheim 30, vanskerry 33, red_brotherhood 38)는 슬롯 300이 1이 될 일이 없다 |
| 4. `fac_custom_knights_1~7` 충돌 | 지적 없음 | 65~71로 구간 밖이다. `wse_savegame_loaded`의 `set_relation 65~71 ...`은 구간 확장이 건드리지 않는다 |
| 5. OMCS 접점 | 지적 없음 | OMCS는 `store_relation`만으로 적·우호를 가른다. `dfes_ranges.py:77-79`가 `omcs_`·`oso_` 스크립트의 지휘관 구간은 넓히지 않는다. 자율 공성이 건국 유예(`dfes_safe`)를 보지 않는 것은 '플레이어는 공격할 수 있다'와 같은 방향이다 |
| 5. OSO 접점 | 지적 1건 | DFES-C07 |
| 6. 화면 규칙 | 지적 없음 | `create_button_overlay` 0, 게임 버튼 12(현황 2·상세 6·설정 4), 그림 버튼 3(세력 줄, 팝업 확인·취소), 숫자 상자 12, 체크 1. `qstr_dfes` 149개와 가신 이름 52개가 모두 ASCII + 한글 2,350자다. 알림 자리(x 20~360, y 85~190)에 조작 요소 없음. 숫자 상자 최대 1000 |
| 6. 아이콘 16개, `module.ini` | 일치(지적 1건) | 메시 899~914가 `meshes.txt` 끝에 있고 `ic_dfes.brf`·`.dds`는 게임 폴더와 바이트가 같다. `load_mod_resource = ic_dfes` 있음(빌드 526행, 설치본 527행). 16개 중 2개는 쓰지 않는다(DFES-C06) |
| 6. 설치본 `module.ini` | 문서와 같음 | 설치본에는 빌드에 없는 `oso_ui` 줄(524행)과 줄 순서 차이가 있어 `HANDOFF.md:393`의 '통째로 덮지 말 것'은 지금도 맞다 |
| 7. 못 잡은 변이 39개 | 지적 1건 | DFES-D04. 성격을 적은 문서가 없고 그 수도 보강 전 측정이다 |
| 7. `DFES_05_RECHECK.md` 7절 미확인 | 모두 수집 | DFES-T01~T05 |
| 7. `DFES_04` H·I·J | 적절 | H 이단 영웅의 합류, I 영웅 연합, J 국고는 3차 선택 개선으로 미구현이다. `DFES_04_POWER_REVIEW.md:5,52-54,60`, `DFES_02_PLAN.md:16`, `HANDOFF.md:401`에 같은 내용으로 적혀 있다 |
| 판정 도구 분리 | 지적 없음 | `dfes_probe*.py`·`dfes_preview.py`는 따로 돌리는 도구이고 `chain.py`·`build_complete.ps1`·`dfes_patch.py`가 import하지 않는다. 쓰는 API는 리팩토링 뒤에도 있다 |

## 3. 발견 사항

### 3-1. 문서 정합성

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| DFES-D01 | 중 | `HANDOFF.md:393`, `docs/dfes/DFES_05_RECHECK.md:5` | '지금 설치본은 fa4'라고 적혀 있다. 지금 설치본은 `build\ps3\module`이다 | `HANDOFF.md:13`, `build\ps3\18_dfes`와 `module`의 txt 7개·`module.ini` 동일 | 두 곳의 설치본 이름을 `ps3`로 고치거나 '1절 참조'로 바꾼다 | 확정 |
| DFES-D02 | 중 | `docs/dfes/DFES_05_RECHECK.md:104` | 되돌리기 순서가 `backup\firearm_2026-12-02` → `ei_2026-12-02`까지만 있다. 그 뒤 설치가 더 쌓여(`backup\orders_2026-12-02`, `recheck_2026-12-03`, `gq_2026-12-03`, `ps_2026-12-03` 등) 적힌 순서로는 DFES 재검수 전으로 돌아갈 수 없다 | `backup\` 폴더 목록 | 8절을 '지금은 단독으로 되돌릴 수 없음, 전체 되돌리기는 HANDOFF 참조'로 바꾼다 | 확정 |
| DFES-D03 | 하 | `docs/dfes/DFES_01_DESIGN.md:69` | '예비 칸(2709~2715)'이라고 적혀 있다. 실제로 쓴 변수 7개는 2708~2714이고 2715는 남은 `dfes_pad_v7`이다 | `build\ps3\18_dfes\variables.txt` 끝 | 번호를 고친다 | 확정 |
| DFES-D04 | 중 | `HANDOFF.md:399`, `docs/dfes/DFES_05_RECHECK.md:78`, `docs/dfes/DFES_03_LOG.md:116` | '변이 793개 중 39개를 못 잡음'은 시험 보강(커밋 0abf988) 직전에 잰 값이고 그 뒤 화면 변경(커밋 af15a96)까지 다시 재지 않았다. 39개가 무엇인지 적은 문서가 없다(`DFES_03_LOG.md:116`은 옛 28개를 '하나씩 판정하지는 않음'). 유일한 기록은 git 제외 폴더 `build\dfes_review\mut\0~9.log`인데 `HANDOFF.md:402`가 그 폴더를 지울 후보로 적었다 | 로그 집계: `dfes_marshal` 6, `dfes_fall` 5, `dfes_keep` 5, `dfes_wars` 4, `dfes_found` 4, `dfes_census` 3, `dfes_hero_party` 3, `dfes_step` 2, `dfes_of_party`·`dfes_mend`·`dfes_villages`·`dfes_fate`·`dfes_dismiss`·`dfes_dead`·`dfes_appoint` 각 1. 유효성 가드와 다시 정해지는 대입이 많지만, 화면 조회(`wars`·`census`·`fate` 8개), 감옥 판정(`dfes_mend`), 72시간 칸 초기화(`dfes_keep`), `fac_player_knights` 관계(`dfes_fall`)처럼 '방어용 중복'이 아닌 것도 있다. `test_dfes.py:1648-1649`의 대상에서 `dfes_load`·`dfes_of_hero`·`dfes_tick`·`dfes_reset`과 화면 3개가 빠져 있고, 못 잡은 변이는 종료 코드에 반영되지 않는다(`test_dfes.py:1708`) | 전수를 한 번 다시 돌려 수를 갱신하고, 남은 것을 스크립트별로 한 줄씩 문서에 적은 뒤에 로그 폴더를 지운다 | 확정(수와 분포), 추정(지금 코드에서의 수) |
| DFES-D05 | 하 | `HANDOFF.md:396` | '0(부대 크기는 100)이면 원본'은 설정마다 맞지 않는다. 활동 시작일 0은 '바로 활동', 필요 전력은 최소 50, 주둔군 0은 '주둔군 없음'이고, 국가 공격 전력을 0으로 해도 수도 방어 덮어쓰기와 공격적 성격은 남는다 | `dfes_power.py:29-30`, `dfes_ui.py:40` 부근 설정 표 | '국가의 힘 6개 설정은 0이면 원본'으로 범위를 좁혀 적는다 | 확정 |
| DFES-D06 | 하 | `docs/dfes/DFES_03_LOG.md:14,27` | 바뀐 txt 11개(지금 12개, `meshes.txt` 포함), 스크립트 40개(지금 45개) | 2절 레코드 수. 문서 머리에 '2026-12-01까지의 기록' 주석은 있다 | 주석에 '지금 수는 DFES_05'를 덧붙인다 | 확정 |
| DFES-D07 | 하 | `tools/wbmerge/test_dfes.py:13`, `HANDOFF.md` 5-9절 시험 행 | 시험의 기본 입력이 옛 17단계인 `build\rv11\module`이다. 문서에는 입력이 적혀 있지 않다. 지금 기준 입력은 `build\ps3\base17`이다 | `test_dfes.py:13` | 문서의 시험 줄에 입력 폴더를 적는다(기본값 변경은 사용자 판단) | 확정 |
| DFES-D08 | 하 | `docs/review/antigravity/review_dfes_code.md`, `review_dfes_ui.md` | 본문 링크가 `file:///E:/.../build/dfes_review/...`(git 제외, 지울 후보)를 가리킨다 | 두 문서의 링크 | 폴더를 지우면 끊긴다는 주석을 문서 머리에 단다 | 확정 |
| DFES-D09 | 하 | `docs/dfes/DFES_05_RECHECK.md:49-58` | Antigravity 지적 가운데 판정이 적히지 않은 것이 있다: 코드 15(b), 18(죽은 연산), ?3, ?4, ?6, ?7, ?8, ?9, ?10, 화면 P3(울프보드 한글 이름) | 이번에 본 결과: ?3·?7·?9는 아님(맨 바깥 조건 없음, 업적 가드는 자기 try 안), ?8은 맞음(DFES-C03), P3은 `languages/ko/troops.csv:615`의 이름이 그대로라 DFES 화면과 건국 알림에 보인다(번역 자료 쪽 일). ?4·?6·?10은 판정하지 못했다(5절) | '고치지 않은 지적' 표에 줄을 더한다 | 확정(누락), 추정(?4·?6·?10) |
| DFES-D10 | 하 | `HANDOFF.md:484`, `docs/dfes/DFES_05_RECHECK.md:60-71,94-100` | DFES 화면의 목록 바탕을 `list_well`로 바꾼 일(`dfes_ui.py:243,247`, 커밋 af15a96)과 '못 본 것: DFES 화면의 목록 바탕'이 OSO_21 쪽 절에만 있고 DFES 문서에는 없다 | 두 문서 | `DFES_05` 4절과 7절에 한 줄씩 더한다 | 확정 |

### 3-2. 코드 결함

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| DFES-C01 | 하 | `tools/wbmerge/dfes_state.py:50,54-62,98` | 루피오 부대의 세력이 재중립화 때 돌아오지 않는다. `pt_barclay_rufio` 틀의 세력은 `fac_outlaws`인데 건국 때 `party_set_faction`으로 `fac_barclay`가 되고, `dfes_dismiss`에는 되돌림이 없다. 그 부대가 없어질 때까지 바클레이 세력으로 남는다 | `party_templates.txt`의 틀 세력, `dfes_state.py:50,98`(바꿈), `:54-62`(되돌림 없음). 처음 관계는 `fac_barclay`와 `fac_outlaws`가 -5, `fac_outlaws`끼리 50이라 도적 무리와 싸우는 사이가 된다. 왕국과의 관계는 둘 다 음수라 거점 공격(`dfes_raid.py:13-14`)은 이어진다 | `dfes_dismiss`에서 부대 세력을 틀의 세력으로 되돌린다 | 확정(코드), 게임 미확인(영향) |
| DFES-C02 | 중 | `tools/wbmerge/dfes_hooks.py:12-14`, `dfes_raid.py:29-30`, `dfes_state.py:56` | 플레이어의 성·도시 감옥에 든 중립 영웅이 지도에 또 나올 수 있다. 재중립화 때 `dfes_dismiss` 둘째 가지가 감옥에 든 영웅의 슬롯 8을 -1로 하는데, 출현 판정(`can`)은 슬롯 8과 부대 유무만 보고 `dfes_spawn_ok`와 원본 `unique_hero_can_spawn`은 본대 포로만 본다. 출현 간격(기본 7일)마다 같은 영웅이 감옥과 지도에 함께 있게 된다 | `dfes_state.py:56`(슬롯 8 = -1), `dfes_raid.py:30`(`!troop_slot_ge :l7 8 1`), `dfes_hooks.py:13-14`(`dfes_cell` 호출 없음). 원본에도 있던 틈이지만 DFES의 주기 출현이 드러나게 한다. 재검수 결함 6(`DFES_05_RECHECK.md:40`)의 남은 갈래 | `dfes_spawn_ok`나 `can`에 `dfes_cell` 판정을 더한다 | 확정(코드), 게임 미확인(장면) |
| DFES-C03 | 하 | `tools/wbmerge/dfes_state.py:123,130-131` | 무너진 뒤 남는 부대가 있다. `dfes_fall`은 전투 중이 아닌 상단만 지우고, `dfes_sweep`은 틀 `pt_sea_raider_army`~`pt_refugees` 구간(용병 구간 제외)과 영주 부대 틀만 본다. 전투 중이던 상단과 구간 밖 틀의 부대는 쇠퇴·멸망 정리에도 남는다. 가신 부대는 `dfes_step`이 전투 뒤 치운다(`dfes_state.py:162-164`, 정상) | 해당 줄. Antigravity ?8과 같은 지적 | `dfes_sweep`의 대상에 상단 틀을 더한다 | 확정(코드) |
| DFES-C04 | 하 | `tools/wbmerge/dfes_state.py:44,48-49` | 재중립화 때 전투 중이던 가신이 져서 AI 영주의 포로가 된 뒤 다시 건국하면, `dfes_appoint`가 슬롯 8을 -1로 하고(플레이어 감옥만 확인) 새 부대를 만들어 가신이 둘이 될 수 있다 | `dfes_state.py:44`(슬롯 8 = -1), `:48-49`(`dfes_cell`은 플레이어 쪽만), `:103-104`(부대 생성) | AI 쪽 포로 여부도 본다 | 추정(경로를 코드로만 따라감) |
| DFES-C05 | 하 | `tools/wbmerge/dfes_state.py:138-139` | 거점 슬롯 792(주인 없이 지난 시간)가, 72시간이 차기 전에 다른 경로로 주인이 생기면 0으로 돌아가지 않는다. 다음에 비었을 때 72시간보다 짧게 기다린다 | 초기화는 하사 직전에만 있다(`:139` 끝). 이 대입은 변이 시험에서도 살아남았다(DFES-D04) | 주인이 있는 거점은 0으로 되돌린다 | 확정(코드) |
| DFES-C06 | 하 | `tools/wbmerge/dfes_ui.py:677` | 아이콘 16개 가운데 `peace`·`target`은 화면 어디서도 쓰지 않는다 | `dfes_ui.py`의 아이콘 호출 전부와 화면 덤프 | 쓰거나 다음에 묶음을 다시 만들 때 뺀다(메시 번호가 세이브에 묶이지는 않지만 목록 끝 규칙상 지금 빼지는 않는다) | 확정 |
| DFES-C07 | 하 | `tools/wbmerge/oso_const.py:182-184`, `oso_scripts.py:762-772` | OSO `RAIDER_FACS`에 DFES 세력 6개(rebel_peasants, robber_knights, mett_renegades, jatu, heretics, snake_cult)가 들어 있다. 임무 3 순찰대는 그 세력이 국가가 된 뒤에도 적대이면 영주 부대와 상단을 '약탈군'으로 노리고, 나머지 7개 국가는 임무 1·4의 관계 판정으로만 다룬다. 주석('왕국이 아닌 도적·습격 세력')과 어긋나고 13개 국가의 취급이 둘로 갈린다. 플레이어가 그 나라의 봉신이면 제외된다 | 해당 줄. 여섯 세력의 처음 관계는 플레이어와 -10~-50이다 | 의도인지 정해 문서에 적거나, 슬롯 300 = 1인 세력은 임무 3에서 뺀다 | 확정(코드), 게임 미확인(영향) |

지적으로 올리지 않은 것: 화면 문구는 '원작', 문서는 '원본'으로 적는 표기 차이. `dfes_patch.py:165`의 동작 없는 인자 `--update-layout`은 3-4절에 적었다.

### 3-3. 시험 공백·게임 미확인

| ID | 항목 | 출처 문서 | 지금도 유효한가 | 확인 방법 제안 |
| --- | --- | --- | --- | --- |
| DFES-T01 | 재검수 결함 3~13의 게임 장면(해석기 시험만) | `DFES_05_RECHECK.md:96` | 유효 | 판정 도구(`dfes_probe3.py`)로 상태를 만들어 4(수도 포위), 6(감옥), 12(빈 거점 72시간)부터 본다 |
| DFES-T02 | 위기·쇠퇴·멸망 상태의 화면 색과 아이콘(해석기 배치 시험까지) | `DFES_05_RECHECK.md:97` | 유효 | 판정 도구로 세 상태를 만든 뒤 현황·상세 화면을 연다 |
| DFES-T03 | 정식 빌드의 100일 이상 진행과 균형 | `DFES_05_RECHECK.md:98` | 유효 | 켠 채 빠른 진행으로 100일, `rgl_log`의 SCRIPT ERROR와 국가 수 변화를 본다 |
| DFES-T04 | 4:3 해상도 | `DFES_05_RECHECK.md:99` | 유효 | 화면 3개와 팝업 2종 |
| DFES-T05 | 봉신으로 영지 하사(원정 소집까지만 봄) | `DFES_05_RECHECK.md:100`, `DFES_03_LOG.md` 5-3절 | 유효(일부 해소) | 봉신 상태에서 그 나라가 거점을 얻을 때까지 진행 |
| DFES-T06 | 구출·업적·붕괴 관계의 게임 화면 | `DFES_03_LOG.md` 5-3절 | 유효 | 국가의 포로 영주 구출 대사, 업적 화면 |
| DFES-T07 | 판정 메뉴가 없는 정식 빌드의 장기 진행 | `DFES_03_LOG.md` 5-3절 | 유효(T03과 함께) | T03과 같은 실행 |
| DFES-T08 | 120일 넘는 균형(설정당 한 번만 봄) | `DFES_03_LOG.md` 5-3절 | 유효 | 기본값으로 한 번 더 |
| DFES-T09 | 힘을 올린 국가와 플레이어의 직접 전투, 유예 중인 국가를 플레이어가 공성 | `DFES_03_LOG.md` 5-3절 | 유효 | 유예 기간 안에 수도 공성 |
| DFES-T10 | 무작위 사건·알림 팝업이 함께 나오는 실제 플레이 | `DFES_03_LOG.md` 5-3절 | 유효 | 장기 진행 중에 관찰 |
| DFES-T11 | 못 잡은 변이의 개별 판정(28개 → 39개, 지금 수는 모름) | `DFES_03_LOG.md:116`, `DFES_05_RECHECK.md:78` | 유효 | DFES-D04의 조치 |
| DFES-T12 | 자연 진행에서 영웅 전멸·위기 상태는 나오지 않았다 | `DFES_03_LOG.md:111` | 유효 | 판정 도구로만 만들 수 있다(T02와 함께) |
| DFES-T13 | `dfes_17`에서 저장한 세이브를 `dfes_15`로 여는 것 | `DFES_05_RECHECK.md:107` | 의미 낮음(두 빌드 모두 지금은 설치하지 않는다) | 확인하지 않고 문서에서 닫는다 |
| DFES-T14 | OSO_18 변수가 든 세이브를 그 전 빌드로 여는 것 | `DFES_05_RECHECK.md:104` | 의미 낮음(같은 이유) | 확인하지 않고 문서에서 닫는다 |
| DFES-T15 | DFES 화면의 목록 바탕(`list_well`) | `HANDOFF.md:484` | 유효 | 현황 화면을 한 번 연다 |
| DFES-T16 | 지금 빌드(`ps3`, OSO_19~23 포함)에서 DFES를 켠 진행. DFES의 게임 확인은 `dfes_16`·`dfes_17`까지다 | 이번 검수 | 유효 | 켜고 건국 한 번, 화면 3개, 하루 진행 |
| DFES-T17 | 플레이어가 DFES 국가의 봉신일 때 OMCS 지휘관의 영주화, 그 국가가 무너질 때의 지휘관 | 이번 검수 | 유효 | 봉신 상태에서 지휘관을 영주로 올린 뒤 재중립화 |
| DFES-T18 | OSO 임무 3 순찰대와 DFES 국가의 영주 부대(DFES-C07) | 이번 검수 | 유효 | 자투나 뱀 교단을 건국시킨 뒤 임무 3 순찰대의 목표를 본다 |
| DFES-T19 | 루피오의 재중립화 뒤 부대 세력(DFES-C01) | 이번 검수 | 유효 | 바클레이 건국 → 붕괴 뒤 루피오 부대의 세력과 도적과의 교전 |
| DFES-T20 | 플레이어 감옥에 든 영웅의 재출현(DFES-C02) | 이번 검수 | 유효 | 영웅을 성 감옥에 넣고 출현 간격만큼 진행 |
| DFES-T21 | 플레이어 왕국과 DFES 국가의 전쟁·강화, DFES 국가끼리의 전쟁 | 이번 검수 | 유효 | 장기 진행(T03) 중에 외교 화면과 알림 |
| DFES-T22 | 변이 대상 밖인 `dfes_load`·`dfes_tick`·`dfes_reset`·`dfes_of_hero`와 화면 이벤트 | `test_dfes.py:1648-1649` | 유효 | 시험 쪽 일: 대상에 넣거나 빠진 이유를 문서에 적는다 |

### 3-4. 정리 후보

| ID | 대상 | 이유 |
| --- | --- | --- |
| DFES-X01 | `tools/wbmerge/dfes_probe.py`, `dfes_probe2.py` | `dfes_probe3.py`가 대신하고 `HANDOFF.md`도 3만 안내한다 |
| DFES-X02 | 아이콘 `peace`·`target`(`dfes_ui.py:677`) | 쓰지 않는다(DFES-C06). 묶음을 다시 만들 때 뺀다 |
| DFES-X03 | `build\dfes_1~14` 등 옛 빌드 폴더, `build\dfes_test.log`, `build\dfes_test2.log` | `HANDOFF.md:402`가 지울 후보로 적었다. 단 `build\dfes_review\mut\*.log`는 못 잡은 변이 39개의 유일한 기록이라 문서로 옮긴 뒤에 지운다(DFES-D04) |
| DFES-X04 | `HANDOFF.md:393`, `DFES_05_RECHECK.md:5,104`의 `fa4`·되돌리기 서술 | 낡았다(DFES-D01, D02) |
| DFES-X05 | `tools/wbmerge/dfes_patch.py:165`의 `--update-layout` | 받기만 하고 쓰지 않는 인자 |
| DFES-X06 | `docs/review/antigravity/review_dfes_*.md`의 `file:///` 링크 | 가리키는 폴더가 git 제외이고 지울 후보다(DFES-D08) |

## 4. 화면 목록

| 화면(presentation·메뉴 이름) | 진입 경로 | 생성기 파일 | 문서상 게임 확인 여부 |
| --- | --- | --- | --- |
| 야영 메뉴 줄 `mno_dfes_camp` '중립 세력 국가화 (현황과 설정)' | 야영 → 행동(`mno_omcs_camp` 앞) | `dfes_patch.py:129-138` | 확인(`dfes_16`·`dfes_17`, `DFES_05_RECHECK.md` 6절) |
| 현황 `prsnt_dfes` | 위 메뉴 줄 | `dfes_ui.py` | 확인. 위기·쇠퇴·멸망의 색과 아이콘, 4:3, `list_well` 바탕은 미확인 |
| 상세 `prsnt_dfes_detail` | 현황의 세력 줄, 상세의 이전·다음 세력 | `dfes_ui.py` | 확인(보충 버튼·상자 포함). 위기·쇠퇴·멸망 상태와 4:3은 미확인 |
| 설정 `prsnt_dfes_settings` | 현황의 '규칙 설정' | `dfes_ui.py` | 확인(체크, 설정 11개). 4:3은 미확인 |
| 확인 팝업 2종(모든 설정 기본값, 일괄 보충 적용) | 설정 화면의 버튼 | `dfes_ui.py` | 확인(Esc 포함) |

지금 빌드(`ps3`)에서 다시 연 기록은 없다(DFES-T16).

## 5. 검수하지 못한 것과 이유

- `review_dfes_ui.md` 본문 전체: 제목과 5·6절만 읽었다. 화면은 생성 결과와 규칙으로 직접 확인했다.
- `test_dfes.py` 본문: 구조와 `files()`·`mutate()`·대상 목록만 읽었다. 시험 하나하나가 무엇을 단정하는지는 보지 않았다.
- `dfes_preview.py` 본문, `dfes_ranges.json` 516건 낱낱: 종류별 집계와 표본만 봤다.
- `dfes_order`가 기대는 원본 세력 AI 슬롯(94~98 등)의 의미와 Antigravity ?4·?6·?10: 원본 스크립트를 끝까지 대조하지 못해 판정하지 않았다.
- 지금 코드에서 못 잡는 변이 수, 시험 통과 여부, 게임 안 동작: 시험·빌드·게임 실행이 금지라 보지 않았다.
- `pt_barclay_rufio`의 처음 관계에 따른 실제 교전(DFES-C01), 감옥 영웅 재출현 장면(DFES-C02): 코드로만 따라갔다.
