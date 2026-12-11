# X 검수 (G1b)

Dec 11, 2026 · @claude

X(맞물린 곳 회귀) 2~4항을 기준 빌드 `build\final2\base\`의 단계 출력과 끝 모듈을 해독해 대조했다. 시험·체인·빌드·게임은 돌리지 않았고, 모든 판정은 생성기 소스와 끝 모듈 연산을 읽은 결과다. 연산 번호 `@N`은 `scratch\X\hist.py`가 찍는 0부터의 번호다.

## 1. 판정 요약

- 지적 11건: 상 1, 중 3, 하 7 (결함 `X-C` 7건, 시험 공백 `X-T` 2건, 문서 `X-D` 2건).
- 가장 큰 것은 **파티 슬롯 900~902를 20단계(외교 전령)와 17단계(OMCS)·16단계(OSO)가 같이 쓰는 것**이다. 20단계의 `dpl_order_ai`가 영주 AI 판단 끝에서 조건 없이 돌면서 OMCS 군대의 생성 시각(900)을 0으로 지운다. OMCS 지휘관을 영주로 임명하는 그 호출 안에서 바로 일어난다(X-C01).
- 2항의 나머지 대상(전투 템플릿 9곳, 공성탑, `cf_reinforce_party`·`dfes_mend`, 퀘스트·선물 갈고리, 메뉴 훅, `prsnt_mod_options`, 영주 대화)은 단계별 삽입이 서로의 자리를 밀거나 가리지 않았고, 생성기의 대조 검사가 앞 단계 결과에서 통과하는 꼴임을 확인했다. 삭제·자리 바뀜 0건.
- 3항: RTC·SAI·OSO `가져오기 횟수 제한 없음`·개인 기사단 강화 0·Tweaks 100%는 머리 조건이나 차이 0 계산으로 막힌다. NFR은 꺼도 갈고리가 레지스터를 덮고(X-C06), DFES가 꺼져 있어도 DPL 규칙 P4는 중립 세력 관계를 바꾼다(X-C03).
- 4항: 이름 목록 19종은 단계마다 끝에만 붙었고(같은 번호 이름 바뀜 0, 없어짐 0), 변수 구간은 겹치지 않으며 남은 칸은 모두 0 이상이다. `trp_rtc_decoy`가 3242번에 있어 `RTC_DECOY=0` 빌드가 아니다. `check_slot_ranges()`·`SLOT_RESERVED`의 '통과'는 시험을 돌리지 않아 정적 표로만 봤다.
- X-Q1·Q4·Q5·Q6에 답했다(3-5절). Q1·Q6은 설명 안 되는 변경 0건.

## 2. 지적 표

| ID | 심각도 | 관점 | 원장 줄 | 문제 | 근거 `파일:줄` | 실패를 보이는 방법 | 고치는 안 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| X-C01 | 상 | 슬롯 겹침(E4), 다른 단위 훅 | DPL 전령(영주 전령 줄), OMCS 영주(P32), OSO2-L26 계열 | 외교의 전령 명령 슬롯 `ORDER_SLOT = 900`(+1 대상, +2 끝 시각)이 OMCS 군대 파티의 생성 시각 `BORN_SLOT = 900`과 같은 번호다. `dpl_order_ai`는 `npc_decision_checklist_party_ai` 끝에 조건 없이 붙어, 영주가 이끄는 파티의 900이 0보다 크고 902(끝 시각, 전령을 준 적 없으면 0)가 지금 시각 이하이면 900을 0으로 쓴다. OMCS 지휘관 영주의 파티는 900에 생성 시각이 들어 있으므로 지워진다. `omcs_ld_appoint`가 임명 끝에 `calculate_troop_ai`를 부르므로 임명하는 그 호출 안에서 일어난다. 그 뒤 `omcs_army_ok`가 0을 돌려주고, 영주 파티의 틀이 `pt_omcs_army`라 `omcs_ld_link`의 다시 잇기(`pt_kingdom_hero_party`만)가 안 돼 `omcs_validate`가 지휘관의 부대 연결(병종 슬롯 10)을 -1로, 군대 기록을 0으로 지운다. 902는 OSO의 `CKO_GEM_SLOT`과도 같은 번호다(대상이 요새 파티뿐이라 지금은 만나지 않음) | `tools/wbmerge/dpl_data.py:56~57`, `dpl_treaty.py:154~166`, `dpl_patch.py:147`, `omcs_core.py:18`·`:66`, `omcs_lord.py:25~51`, `oso_const.py:245~247`, `port_features.py:49`(`'p': {900, 901, 902}` 예약). 끝 모듈 `scripts.txt`: `dpl_order_ai` @7~13, `omcs_ld_appoint` @19·@54, `calculate_troop_ai` @7, `npc_decision_checklist_party_ai` @1127, `omcs_army_ok` @22, `omcs_ld_link` @14~20, `omcs_validate` @23~38 | 정적: `py -I -X utf8 build\final2\g1b\scratch\X\slotq.py party 900-902`. 시험: 20단계 뒤 모듈로 가상 실행기에서 `omcs_ld_appoint` 뒤 군대 파티 슬롯 900이 그대로이고 `omcs_army_ok`가 1인지 단정(지금은 0이 될 것). 게임: 독립 왕국 국왕 세이브에서 지휘관을 영주로 임명한 뒤 OMCS 영주 화면을 다시 열어 군대가 남아 있는지 | 외교 전령 슬롯을 쓰이지 않는 번호(예: 903~905)로 옮기고 `SLOT_RESERVED['p']`에 넣는다. `dpl_patch.py`에 22단계와 같은 입력 슬롯 충돌 검사(`sai_patch.py:562~581` 방식)를 둔다. 옛 세이브의 영주 파티에 남은 900~902 값은 72시간 뒤 스스로 끝나는 값이므로 `dpl_load`에서 한 번 비우는지 결정 필요 |
| X-C02 | 중 | 슬롯 겹침(E4) | DPL 전령, OMCS 성장(합류 기록) | 외교 전령의 대상 거점 슬롯 901이 OMCS의 `JOIN_SLOT = 901`(플레이어 전투에 합류한 시각 + 1)과 같다. OMCS 훅은 `let_nearby_parties_join_current_battle`의 아군 합류 갈래에서 합류한 **모든** 파티(영주 부대 포함)의 901에 시각을 쓴다. `거점으로`·`순찰` 명령(2·3)을 받은 영주가 72시간 안에 플레이어 전투에 합류하면 `dpl_order_ai`가 그 시각 값을 파티 번호로 삼아 `party_set_ai_state`의 대상으로 넘긴다 | `tools/wbmerge/omcs_growth.py:13`·`:131`, `dpl_treaty.py:154~166`. 끝 모듈 `let_nearby_parties_join_current_battle` @103~121, `dpl_order` @21, `dpl_order_ai` @19~29 | 정적: 위 `slotq.py`. 게임: 전령 화면에서 영주에게 `거점으로`를 준 뒤 그 영주가 합류하는 전투를 치르고, 영주의 목적지와 스크립트 오류 줄을 본다 | X-C01과 같이 번호를 옮긴다 |
| X-C03 | 중 | 꺼 두었을 때(3항), 다른 단위 훅 | DPL 규칙 P4(원정대), DFES 켜짐 | DFES가 꺼져 있어도(`dfes_on` 0, 첫 초기화 값) 외교 규칙 P4(`dpl_p4`, 기본 1)가 날마다 바클레이·멜리틴과 다른 중립 세력의 관계가 -30보다 높으면 -30으로 내린다. 두 쪽이 모두 국가일 때만 전쟁 갈래로 가고, 아니면 조건 없이 `set_relation`이다. `dpl_daily`의 문은 `dpl_ver >= 1`뿐이다. 국가가 하나도 없는 세이브에서도 원본 세력 관계가 달라진다(G1a DPL 후보와 같은 것, 판정: 맞음) | `tools/wbmerge/dpl_treaty.py:87~90`, `:104`. 끝 모듈 `dpl_rules` @249~(짝마다 `set_relation … -30`), `dpl_daily` @1~3·@76, `dfes_load` @302, `dpl_load` @7 | 시험: `dfes_on` 0·국가 0인 상태로 `dpl_daily 1`을 돌린 뒤 `store_relation fac_barclay fac_singalians`가 그대로인지 단정. 게임: DFES를 켠 적 없는 세이브에서 하루 뒤 세력 관계 보기 | P4의 관계 맞춤을 두 세력 가운데 하나라도 국가(`세력 슬롯 300 = 1`)일 때로 묶거나, 설계 문서에 'DFES와 무관하게 적용'으로 정하고 화면 안내를 고친다(결정 필요) |
| X-C04 | 하 | 갈고리 순서(2항) | NFR 퀘스트 점수 | `fail_quest` 머리에 낀 `nfr_quest`가 의뢰인이 국가 영주이면 `nfr_add`에서 문자열 1(세력 이름)·2, `reg0~2`를 덮는다. `menu_collect_taxes_failed` 머리는 문자열 1에 의뢰 영주 이름을 넣은 **뒤** `fail_quest`를 부르고 메뉴 글이 `{s1}`을 쓴다. NFR이 켜져 있고 점수 조건이 맞으면 영주 이름 자리에 세력 이름이 나온다 | `tools/wbmerge/nfr_patch.py:41~42`, `nfr_logic.py:160~174`. 끝 모듈 `menu_collect_taxes_failed` 머리 @3·@5와 글, `fail_quest` @1, `nfr_add` @23 | 시험: 의뢰인이 국가 영주인 `qst_collect_taxes`에서 `fail_quest` 앞뒤 문자열 1이 같은지 단정. 게임: 국가 영주의 세금 징수 퀘스트에서 폭동을 내 실패 메뉴 글을 본다 | `nfr_quest`에서 `reg0~2`와 문자열 1·2를 다른 칸에 옮겨 두었다가 되돌리거나, 알림 문구가 쓰는 문자열 칸을 높은 번호로 바꾼다 |
| X-C05 | 하 | 같은 프레임 값 읽기(2항) | SAI 주기 트리거, RTC 배치 | 22단계 주기 트리거의 조건은 `rtc_dep != 2`뿐이다. 19단계가 원본 전술 트리거에 붙인 조건은 `rtc_dreq != 2`와 `rtc_dep` 1·2를 모두 막는다. 배치를 고른 전투의 진입 전 구간(`rtc_dep` 1, 3프레임)에 주기가 찬 SAI 트리거는 돈다. 또 ④·⑤가 걸어 둔 지정 이동이 끝날 때의 `agent_clear_scripted_mode`는 그 사이 전장 지휘가 붙잡은 병사(슬롯 1210 ≠ 0)의 목적지도 지운다(붙잡음 트리거가 0.5초마다 다시 줌) | `tools/wbmerge/sai_patch.py:456`, `:205`, `:240`; `rtc_patch.py:258`. 끝 모듈 `mst_lead_charge` 트리거 #96(조건·결과 @0~5), #99, #101~106 조건 | 게임: 배치를 고르고 들어간 전투에서 배치 시작 직전에 병사가 한 번 움직이는지, 붙잡은 궁병이 0.5초쯤 자리를 뜨는지 | SAI의 `READY`를 `rtc_dep`이 1·2가 아닐 때로 넓히고, 만료 때 슬롯 1210이 0인 병사만 지정 이동을 푼다 |
| X-C06 | 하 | 꺼 두었을 때(3항) | NFR `중립 국가 기능 끔` | NFR을 꺼도 갈고리가 아무 일도 안 하는 것은 아니다. `nfr_quest`·`nfr_gift`는 `nfr_off`를 보지 않고 `dfes_of_fac`(→ `reg0`)를 부르고, 국가 세력이면 `nfr_add` → `nfr_can`이 `reg0~2`를 쓴 뒤에야 `nfr_off`에서 멈춘다. 지금 끝 모듈에서 이 값을 다시 쓰기 전에 읽는 호출자는 찾지 못했다(호출 뒤 15연산, 대화 다음 줄 글, 메뉴 글까지 봄) | `tools/wbmerge/nfr_logic.py:154~174`, `:186~187`. 끝 모듈 `nfr_quest` @2~9, `nfr_gift` @2, `nfr_add` @3~6, `nfr_can` @27~29 | `py -I -X utf8 build\final2\g1b\scratch\X\callers.py <tools/wbmerge> fail_quest reg0,reg1,reg2,s1,s2 --n 15`(지금 0곳). 원본 쪽에 읽는 곳이 생기면 드러난다 | 갈고리 스크립트 머리에 `eq nfr_off 0`을 두어 꺼짐이면 바로 나간다 |
| X-C07 | 하 | 빌드 입력(X-Q5) | BLD-L04, RTC-L12 | 체인은 설치된 모듈의 `*.ini`·`languages`를 첫 상태로 받는다. 19단계는 `module_controls_template.ini`가 자기가 만드는 내용(지금 키 수 또는 옛 12·18개 판)과 같으면 받아 다시 만들고 다르면 멈추므로 이 파일은 조용히 달라지지 않는다. 그러나 `module.ini`와 `languages\*.csv`는 설치본의 것 위에 단계가 덧쓰는 꼴이라, 어떤 단계가 줄을 더 이상 만들지 않게 돼도 체인 출력에는 설치본의 줄이 남는다(체인으로는 그런 회귀를 못 본다) | `tools/wbmerge/chain.py:66~70`·`:38~47`, `rtc_patch.py:1325~1329`·`:1201`, `tools/build_complete.ps1:141~169` | 설치본 없는 빈 모듈 폴더를 `GAME`으로 두고 체인을 돌려 `languages`·ini가 지금 출력과 같은지 견준다(돌리지 않음) | 체인의 첫 상태를 `build\txt`와 오버레이에서만 만들고 ini·csv는 원본 것을 쓴다. 전체 빌드는 `Invoke-TxtPatch`가 단계 출력의 `*.ini`도 옮기게 한다(G1a 확정 결함 BLD와 한 묶음) |
| X-T01 | 중 | 시험 공백 | E4 슬롯 검사 | 단위 사이의 파티·병종 상수 슬롯 겹침을 잡는 검사가 20단계에 없다. `SLOT_RESERVED`는 10단계 재배정이 그 번호를 고르지 않게 할 뿐이고, 22단계만 입력 전체에서 자기 슬롯을 찾는 검사가 있다. `test_dpl.py`의 전령 시험은 빈 파티로만 돈다. X-C01·C02가 시험 통과 상태로 남은 까닭이다 | `tools/wbmerge/port_features.py:49`·`:643`, `sai_patch.py:562~581`, `dpl_patch.py:44`(입력 검사에 슬롯 없음), `test_dpl.py:590~601` | X-C01의 시험 줄 | 끝 모듈 전체에서 단위별 상수 슬롯을 모아 겹침을 단정하는 시험을 묶음에 넣는다(`scratch\X\slots.py`·`slotsum.py` 방식) |
| X-T02 | 하 | 시험 공백 | NFR 갈고리 | 원본 스크립트 머리·끝에 낀 갈고리(`nfr_quest`·`nfr_battle`·`nfr_gift`·`nfr_pick`)가 호출자의 레지스터·문자열을 보존하는지 보는 시험을 찾지 못했다(`dpl_gift` 쪽 `reg0` 보존만 코드에 있음) | `tools/wbmerge/nfr_patch.py:36~45` | X-C04의 시험 줄 | 갈고리마다 앞뒤 `reg0~2`·문자열 1·2 비교를 넣는다 |
| X-D01 | 하 | 문서 | OSO2-L26, HANDOFF 8절 | 파티 슬롯 902가 '모든 단계 txt에서 쓰이지 않음'(2026-12-04)이라는 주석과 OMCS 문서의 '모듈이 쓰는 최대 661과 겹치지 않음'은 20단계가 900~902를 쓰기 전의 사실이다. `HANDOFF.md`는 `파티 슬롯 900~902`만 적고 어느 단위가 어느 번호를 쓰는지 없다 | `tools/wbmerge/oso_const.py:245~247`, `docs/omcs/OMCS_04_BASE.md:36`, `HANDOFF.md:220` | 읽어서 대조 | X-C01을 고친 뒤 번호 표(단위·번호·뜻)를 `HANDOFF.md`에 둔다 |
| X-D02 | 하 | 문서 | E4 문구 | E4는 '기존 레코드의 순서·번호가 `er2`와 같다'를 보라고 하지만 `build\er2\module`의 주요 txt 10종은 기준 빌드 끝 모듈과 바이트가 같다(이름 목록 19종도 같음). 이 대조는 지금 빌드에서 아무것도 가르지 못한다. 실제 가름은 단계 사이 앞머리 보존 검사다 | `scratch\X\order_out.txt` 1행, `scratch\X\vars.py` 출력('er2 목록과 완전히 같은가' 모두 True) | `cmp build\er2\module\scripts.txt build\final2\base\module\scripts.txt` | E4의 기준을 '설치 전 마지막으로 세이브를 만든 빌드'로 다시 정하거나 단계 사이 검사로 바꿔 적는다 |

## 3. 대상별 대조

### 3-1. 2항 대상

| 대상 | 단계별로 더한 것(끝 모듈 순서) | 전제와 대조 검사 | 판정 |
| --- | --- | --- | --- |
| ① 전투 템플릿 9곳 | 원본 → 10단계 pandol 트리거 → 19단계 14개 → 22단계 6개(`mst_lead_charge` 7개: 사기 포함, 사다리·공성탑은 ④를 빼고 성벽 궁병을 더해 6개). `mst_lead_charge`는 107개(#0~75 원본, #76~85 pandol, #86~99 RTC, #100~106 SAI). 삭제·자리 바뀜 0. 19단계가 고친 기존 트리거: 생성 조건 `rtc_spawn != 1`, 전술 트리거 머리 `rtc_dreq != 2`·`rtc_dep` 1·2 아님, 처치 수·작은 지도 감싸기 `rtc_cam != 1`. 22단계가 고친 기존 트리거: pandol 사격 AI 조건 끝에 ①④⑤ 모두 꺼짐, pandol 무기 교체 순회 안 10연산, 공성탑 조건. 17·18·20단계는 기마 궁수 AI 결과에 구간 판정 한 줄씩 | 19단계는 입력에 `trp_dfes_store`가 병종 끝일 것(`rtc_patch.py:1333`), 22단계는 `menu_camp_mods`·`rtc_dep`·`dpl_on`이 있을 것과 지문 4개(`sai_patch.py:84~85`, `:536~539`), 자기 슬롯이 입력에 없을 것(`:562~581`). RTC 시작 트리거(#86, 한 번)가 `rtc_on`·`rtc_cam`·`rtc_spawn`·`rtc_bh`·`rtc_dep`·`rtc_dreq`를 매 전투 초기화하고, 같은 프레임에서 뒤 번호인 SAI 트리거가 새 값을 본다. 맞음 트리거(-28)는 원본 #74 → pandol #81 → RTC #95 순서이고 SAI는 없다. RTC 상태 변수를 읽는 곳은 이 9곳과 `rtc_` 스크립트뿐이다(다른 템플릿에 남은 값이 새지 않음) | 순서·전제 맞음. 같은 프레임 읽기에서 X-C05 |
| ② 공성탑 배정 | 원본 조건 한 줄(`cf_siege_assign_men_to_belfry`, 한 번 트리거) → 22단계가 13연산으로 바꿈: `sai_off_tower` 0이면 `cf_sai_belfry`, 실패 표시가 0일 때만 원본 호출 | 원본 조건이 그 한 줄이고 결과가 비어 있을 때만 바꾸고, 못 찾으면 중단(`sai_patch.py:694~705`). 22단계가 쓰는 에이전트 슬롯 1·2는 원본 공성탑 자리 슬롯 | 꺼짐이면 원본과 같은 흐름. 맞음 |
| ③ `cf_reinforce_party`·`dfes_mend`·DFES 스크립트 | `cf_reinforce_party`: 10단계 용병 영웅 블록 3곳(+40) → 17·18·20단계 구간 판정(@161~167) → 23단계 `nfr_pick` 2연산(@124~125, 틀을 더하는 `try_begin` 바로 앞). `dfes_mend`: 18단계 본문 → 20단계가 본문을 다시 만들며 새 영웅 구간 순회(+38) → 23단계 끝에 `nfr_field` | 23단계는 앵커(`try_begin / gt :l8 0 / party_add_template`)가 한 곳일 때만 끼우고(`nfr_patch.py:36~40`), 입력에 `sai_lock_cm`·`dpl_gift`가 있어야 한다(`:55`). `nfr_pick` 뒤 `reg0`를 읽는 호출자 0곳(13곳 확인). `dfes_mend`의 순회는 `party_get_ideal_size`로 `reg0`를 매번 다시 쓴다 | 맞음 |
| ④ 퀘스트·선물 갈고리와 승패 메뉴 | `finish_quest`: 원본 인자 2연산 → 23단계 `nfr_quest`(@2) → 원본 → 11단계 경험치·금 배율 블록 2개. `fail_quest`: 인자 → `nfr_quest … -1`(@1). `dpl_gift`: 20단계 본문 끝에 23단계 7연산(`reg0` 보존). `dpl_donate`: 머리 금 기록 1연산 + 끝 7연산(`:l20~:l23`, 본문은 `:l6`까지). `menu_total_victory` 머리: `nfr_battle 1`(23) → `omcs_pb_end 1`(17) → `qgp_sync`(15) → 원본, 중간에 10단계 포로·구출 블록, 17·18·20단계 구간 판정. `menu_total_defeat`: `nfr_battle 0` → `omcs_pb_end 0` → 원본 | `finish_quest`·`fail_quest`는 앞 연산 대조 뒤 끼움, 승패 메뉴는 머리 대조 없이 맨 앞(`nfr_patch.py:41~45`). `dpl_gift` 호출 4곳이 바로 뒤에 `reg0`를 읽는데 23단계가 되돌려 놓음. 승패 메뉴 머리는 들어올 때의 `reg0~2`를 읽지 않음(첫 읽기 @305는 그 앞 호출의 결과) | 순서 맞음. 레지스터에서 X-C04·X-C06 |
| ⑤ 메뉴 훅 | `menu_camp` 머리: `qgp_sync`(15) → 원본 2연산 → OSO 6연산(보관 병종 슬롯 286이 6이면 능력치 수정 화면). `menu_camp_action`: 10·12·15·17·18·20단계가 선택지를 더하고 21단계가 하위 메뉴 둘로 옮김(남는 것 6개). `menu_camp_mods`: 병종 공방·상점·외교·국가화·(23단계가 직접 끼운) 지위·OMCS·pandol 3개·보석·돌아가기. `menu_town`: 머리 `qgp_sync`, 선택지 끝쪽에 보석(15) → 기부(20) → 병영(23) → 나가기 순서(모두 `mno_town_leave` 앞). `menu_simple_encounter`·`menu_join_battle`: 10단계 무기 세트 선택지, 17·18·20단계는 `떠나기` 결과만, 19단계는 `공격` 결과 끝 2연산을 감쌈 | 19단계는 공격 결과의 끝 3연산을 대조(`rtc_patch.py:1534~1564`). 앞 단계가 공격 결과를 건드리지 않아 전제 성립. 21단계는 이름·깃발 쪽이 하나라도 없으면 중단, 모드 쪽은 있는 것만(`camp_menu.py:91~98`). 21단계 뒤에도 `menu_camp_action`으로 가는 곳은 원본 메뉴·병종 공방의 `돌아가기`뿐이고 23단계는 `menu_camp_mods`에 직접 끼운다(`nfr_patch.py:168~178`) | 맞음. 선택지 수는 4절 |
| ⑥ `prsnt_mod_options` | 불러오기 끝: 완료 (500,24) → pandol (200,24)(10) → Tweaks (800,22, 크기 250x41)(11) → 기사단 요새 (860,680)(16) → 전장 지휘 (140,680)(19) → 병사 AI (290,680)(22). 이벤트: 인자 2연산 바로 뒤에 SAI → RTC → OSO → Tweaks → pandol 분기(뒤 단계가 앞쪽), 그 뒤 원본 분기 | 19단계는 이벤트 머리 2연산 대조 뒤 끼움(`rtc_patch.py:1430~1453`). 버튼 번호를 담는 전역 변수 5개는 서로 다르고 이 화면에서만 읽는다(`ptw_ui_open`에 쓰는 다른 한 곳은 옛 세이브 변수 옮기기) | RULES2 R15와 같음(위 줄 140·290·860, 아래 줄 200·500·800, 같은 줄 간격 150 이상). 맞음 |
| ⑦ 영주 대화 | `lord_talk`에서 시작하는 플레이어 줄 66개. 20단계 선물 2줄(#5208~5209, 조건 없음)과 23단계 `nfr_ask`(#5216, 조건 8연산)가 목록 끝. `lady_talk` 11줄 가운데 선물 2줄(#5212~5213). 선물 결과 줄은 `trp_dpl_store` 슬롯 31로 갈림 | 모두 플레이어 선택지라 서로를 가리지 않는다(조건 맞는 것이 다 나옴). 새 줄이 원본 `떠난다` 줄보다 뒤에 놓임 | 가림 없음. 맞음. 줄 수·순서의 보기 문제는 4절 |

### 3-2. 앞 단계를 스위치로 뺐을 때

`tools/build_complete.ps1:273~305`: 뒤 단계는 앞 단계의 스위치를 모두 물려받아 건너뛴다(18 ← OSO·OMCS·DFES, 19 ← +RTC, 20 ← +DPL, 22 ← +SAI, 23 ← +NFR). 21단계만 늘 돌고 없는 모드의 선택지는 건너뛴다. `-NoOverlay`·`-NoTweaks`는 받지 않는다(`:31`). `RTC_DECOY=0`이면 병종 수가 3242가 되어 20단계가 멈춘다(`dpl_patch.py:44`, 읽기로만 확인).

### 3-3. 꺼 두었을 때(3항)

| 끈 것 | 원본 레코드에 남는 연산 | 판정 |
| --- | --- | --- |
| RTC(`rtc_cfg_load`의 `reg0` 0) | 공격 선택지: `rtc_dreq 0`, `rtc_cfg_load`(`reg0~2` 덮음) 뒤 원본 2연산으로. 템플릿: 시작 트리거가 상태 변수 6개를 0으로, 나머지 13개는 `rtc_on`·`rtc_cam`·`rtc_dep`·`rtc_bh` 조건에서 멈춤. 기존 트리거에 붙인 조건은 0에서 통과 | 없는 것과 같음(레지스터 덮기는 뒤에서 읽지 않음) |
| SAI 8개(`sai_off_*` 1) | 주기 트리거는 첫 조건에서 멈춤. `sai_start`는 늘 돌지만 자기 변수만 씀. 공성탑은 원본 호출로. 무기 교체 건너뛰기는 ① 꺼짐이면 통과. pandol 사격 AI는 ①④⑤가 **모두** 꺼져야 돈다 | 여덟 개를 다 끄면 없는 것과 같음. 일부만 끈 조합은 6절 메모 |
| DPL 규칙(`dpl_on`·`dpl_p1~p4` 0) | `dpl_join`은 `dpl_on`, 규칙은 `dpl_p*`에서 멈춤. `dpl_daily`의 만료 처리와 `dpl_order_ai`는 스위치가 없다. 구간 확장은 끌 수 없고 새 영웅·예비 영주 구간은 병종 슬롯 2가 2일 때만 걸린다 | 규칙은 막힘. `dpl_order_ai`는 X-C01 |
| NFR(`nfr_off` 1) | `nfr_pick`·`nfr_battle`·`nfr_field`는 머리에서 멈춤. `nfr_quest`·`nfr_gift`는 레지스터를 덮은 뒤 멈춤 | X-C06 |
| NFR `치트 사용` 끔 | `nfr_can`·`nfr_left`·`nfr_cost`가 부를 때마다 `nfr_free`를 0으로 맞춤. 메뉴 조건은 `nfr_can` 뒤에 `nfr_free`를 읽음 | 막힘 |
| DFES(`dfes_on` 0) | `dfes_step`·`dfes_tick`·`dfes_order`·`dfes_capture`·`dfes_assault`와 `dpl_tick`이 `dfes_on`에서 멈춤. `dfes_load`·`dpl_load`는 늘 돎(고정 표 쓰기). (2026-12-12 덧붙임: `dfes_tick`·`dpl_tick`은 `dfes_on`에서 통째로 멈추지 않는다. `dfes_tick`은 `dfes_ver`만 보고 돌며 안의 겨눔·등장·선전포고 갈래만 `dfes_on`을 본다, `dfes_state.py:193~196`. `dpl_tick`은 `dpl_dfes.py:99`·`:196~198`) | DFES 자체는 막힘. DPL P4는 X-C03 |
| OSO `가져오기 횟수 제한 없음` 끔 | 읽는 곳이 OSO 스크립트·화면뿐 | 다른 단위에 영향 없음 |
| 개인 기사단 강화 추가 수치 0 | `oso_ck_bonus`는 목표(단계 x 설정 / 10)와 적어 둔 양(슬롯 940~959)의 차이가 0이면 아무것도 안 함. `menu_camp` 머리 훅은 슬롯 286이 6일 때만 | 없는 것과 같음 |
| Tweaks 배율 100% | `finish_quest`의 두 블록은 100이면 건너뜀. `count_mission_casualties_from_agents`·`party_give_xp_and_gold` 머리는 표시 변수만 세움(0은 `ptw_validate`가 100으로) | 원본 값은 안 바뀜. tick 안 계산이 100에서 같은지는 MISC 단위 몫 |

### 3-4. 슬롯·변수 겹침 표(4항)

전역 변수(끝 모듈 `variables.txt` 실제 자리, 총 3,215개):

| 구간 | 채움 칸 | 쓰는 칸 | 다음 base까지 남은 칸 |
| --- | --- | --- | --- |
| 원본·PoP 0~1478, pandol 1479~1626 | - | 1,627 | - |
| Tweaks | `ptw_pad_0~44` 1627~1671 | 1672~1773(102) | 채움 45 |
| 표식 `pf_var_layout_v2` | - | 1774 | - |
| 쿠알리스 | 1775~1899(125) | 1900~1906(7) | 125 |
| OSO(base 2000) | 1907~1999(93) | 2000~2269(270) | OMCS 앞 채움 130 |
| OMCS(base 2400) | 2270~2399(130) | 2400~2575(176) | DFES 앞 채움 124 |
| DFES(base 2700) | 2576~2699(124) | 2700~2714(15) + 채움 1 | RTC 앞 채움 84 |
| RTC(base 2800) | 2716~2799(84) | 2800~2996(197) | 3(`dpl_gap_0~2`) |
| DPL(base 3000) | 2997~2999(3) | 3000~3008(9) + 채움 3 | SAI 앞 채움 88 |
| SAI(base 3100) | 3012~3099(88) | 3100~3128(29) | NFR 앞 채움 71 |
| NFR(base 3200) | 3129~3199(71) | 3200~3212(13) + 채움 2 | 끝 |

- 구간 겹침 0, 남은 칸 모두 0 이상. RTC는 3칸만 남았다.
- 이름 목록 19종(변수·병종·아이템·세력·부대 틀·부대·퀘스트·장면·메뉴·스크립트·화면·문자열 등)을 9단계 → 끝 모듈까지 단계마다 견줌: 같은 번호에서 이름이 바뀐 것 0, 없어진 것 0, 모두 끝에 붙음(`scratch\X\order_out.txt`). 병종 끝 순서는 `trp_dfes_store`(3241) → `trp_rtc_decoy`(3242) → 20단계 141개 → `trp_nfr_store`(3384), 총 3,385. 단순 트리거 192·트리거 45는 16단계 뒤로 그대로다.
- 옛 세이브를 불러올 때의 순서(`wse_savegame_loaded`): 변수 배치 옮기기(표식 0일 때만, @0~194) → PCTF → pandol → `ptw_validate`(@1582) → `qgp_init` → `oso_cfg_load`·`oso_init`·`oso_op_restore`·`oso_ck_bonus` → 기사단 이름 맞춤 → `omcs_load` → `dfes_load` → 그 끝에서 `dpl_load`(`dpl_ver < 1`일 때만 기본값). RTC는 세이브 밖 파일(`rtc_cfg_load`)이고, SAI·NFR은 불러오기 훅이 없으며 0이 기본(켜짐)이다. 새 게임(`game_start`)은 같은 사슬에 표식 1 대입이 있다(@2711~2724).

슬롯(끝 모듈의 슬롯 연산 43,670개를 처음 나타난 단계로 나눠 모음, 상수 슬롯만):

| 종류 | 단위별 쓰는 번호(쓰기) | 겹침 |
| --- | --- | --- |
| 에이전트 | pandol 10·100·104, RTC 1210~1212(+대역에만 16·46, 작은 지도 10), SAI 1300~1308(+원본 1·2 공성탑 자리, 16 용기) | RTC 1210을 SAI가 읽음(의도). 그 밖 없음 |
| 팀 | SAI만(번호를 계산해 씀, 57곳. 생성기 상수 100~228) | 상수로는 확인 불가. 원본은 0만 |
| 파티 | pandol 92·93·103·107·289·290, 쿠알리스 109, OSO 123·902(요새 파티), OMCS 64·900·901, DFES 790~792, DPL 900~902 | **900·901 OMCS x DPL, 902 OSO x DPL** → X-C01·C02 |
| 세력 | DFES 300(국가 표식, OMCS·DPL이 읽음: 의도), DPL 조약 칸은 원본 휴전 칸(120~) 계산 | 없음 |
| 부대 틀 | pandol 101, DFES·DPL·NFR 6·7(출현 부대 기록, 원본 슬롯) | 의도된 공유 |
| 병종(보관) | `trp_dfes_store`는 DFES와 DPL(본문을 다시 만든 것)·NFR(읽기), `trp_dpl_store`·`trp_nfr_store`는 각 단위만, `trp_oso_store_1`·`_8`은 OSO와 OMCS(선언된 구역), `trp_find_item_cheat`는 상점(200~386)과 OSO(상점 여는 인자 337·383~385) | 선언된 공유뿐 |
| 병종(일반) | Tweaks 180·181·189·906~908, OSO 940~959(개인 기사단)·156·162, RTC `trp_player` 202·230~233·240~243·250~253, pandol 214·222~225(용병 영웅), DFES·DPL·OMCS는 원본 영주 슬롯 | 겹침 없음(pandol 214·222~225와 상점의 같은 번호는 대상 병종이 다름) |

- `SLOT_RESERVED`(`port_features.py:49`)의 병종 180~189·906~909·940~959, 파티 900~902는 끝 모듈 사용처와 맞는다. 다만 파티 900~902는 세 단위가 나눠 쓴다(위).
- 화면 요소·트리거 변수: 갈고리가 쓰는 지역 변수는 `:l20~:l23`(`dpl_donate`)·`:l90~:l91`(OMCS·SAI 훅)으로 본문 것과 겹치지 않는다.

### 3-5. X-Q 답

- **X-Q1**: 설명 안 되는 것 0건. 식별자가 원장에 없는 7종을 따로 대조했다. `prsnt_pctf_settings`는 공용 파일 자리 10 → 30과 표 자리 14354 → 16360(PCTF2-L10)뿐이고(18줄), `pctf_leaf_sync` 43 → 545는 레벨별 경험치 표(PCTF2-L04)다(`scratch\X\q1.py`). `ptw_tick`은 MISC-L01~03, `uis_match`는 MISC-L07, `fac_player_knights`·`trp_player_knight*`의 txt·csv는 OSO2-L02, `menu_stronghold`는 OSO2-L14, `oso_ei_import`는 OSO2-L20·L21, `oso_ck_setcat`은 OSO2-L05·L06, `oso_ps_prep`은 OSO2-L19, `prsnt_oso_report·orders·cheat`는 OSO2-L28·L01·L11·L16으로 읽힌다. 뒤 여섯은 기능 대조로만 맞췄고 연산 단위로 풀어 보지는 않았다.
- **X-Q4**: 3-1절. 여러 단계가 고친 곳의 삽입은 모두 서로 다른 자리(머리·끝·고유 앵커)이고, 대조 검사는 앞 단계가 건드리지 않는 연산을 본다. 순서 문제 없음. 값 겹침은 X-C01·C02·C04·C05.
- **X-Q5**: 19단계는 설치본에서 온 `module_controls_template.ini`를 자기 출력과 바이트가 같을 때만 받아 다시 만들고 다르면 멈춘다. 이 파일은 설치본에 따라 조용히 달라지지 않는다. 전체 빌드 산출물에 이 파일이 빠지는 것은 G1a 확정 결함 그대로다(`build_complete.ps1:141~169`가 `*.txt`·`module.ini`·`languages`만 옮김). 남는 위험은 X-C07.
- **X-Q6**: 20단계가 바꾼 기존 레코드 199개(없어진 것 0)는 모두 설명된다. 구간 확장(`dpl_ranges.json` 272행, 레코드 178개)이 대화 57·메뉴 18·템플릿 6·화면 7·스크립트 65·단순 트리거 23, 훅이 메뉴 4·화면 1·스크립트 2, 둘 다가 2, DFES 본문 재생성 14(45개 가운데 본문이 달라진 것)다. 목록에 있는데 안 바뀐 것 0, 그 밖 0. 더해진 연산은 기존 절 복제 308, 순회 머리 302, 순회 끝·대입 152, 새 구간 판정 107이다(`scratch\X\q6_out.txt`). 훅 가운데 `npc_decision_checklist_party_ai` 끝의 `dpl_order_ai`가 X-C01의 자리다.

## 4. 게임에서 봐야 판정되는 것

1. X-C01: 지휘관 영주 임명 직후와 하루 뒤의 OMCS 영주·군대 화면, 지도 위 부대(군대가 남고 영주에게 새 부대가 또 생기는지).
2. X-C02: 전령 명령(거점으로·순찰)을 받은 영주가 플레이어 전투에 합류한 뒤의 움직임과 오류 줄.
3. X-C03: DFES를 켠 적 없는 세이브에서 바클레이·멜리틴과 중립 세력의 관계.
4. X-C04: 국가 영주의 세금 징수 실패 메뉴 글.
5. X-C05: 배치를 고른 전투의 첫 순간, 붙잡은 궁병의 흔들림.
6. `menu_town` 선택지 수: 플레이어 소유 도시에서 영주 관저·거리·선술집·상인·투기장·사업장·시장·길드장·관리·집사·궁정·주둔군·대기·보석·기부·나가기까지 16~17개가 될 수 있다. 화면에서 잘리는지.
7. `lord_talk` 선택지: 선물 2줄과 병영 줄이 `떠난다` 뒤에 놓여 보이는 순서, 한 화면에 다 들어가는지. 선물 줄이 적대·포로 영주에게도 나오는 것(G1a DPL 후보).
8. 메뉴 글이 선택지 조건보다 먼저 그려지는지(23단계 메뉴 선택지 조건이 문자열 1·`reg0~2`를 쓴다. `menu_town` 글이 영향을 받는지).
9. 승패 메뉴 머리의 `nfr_battle`이 계급 알림 창을 띄울 때 메뉴 진행.

## 5. G1a 결함 후보의 판정

| 후보 | 판정 | 근거 |
| --- | --- | --- |
| DPL: P4 관계 맞춤에 DFES 켜짐 조건 없음 | 맞음 → X-C03 | `dpl_treaty.py:87~90`, 끝 모듈 `dpl_rules` @249~ |
| DPL: 선물 대화 줄에 조건 없음 | 맞음(조건 연산 0개). 한 단위 안의 일이라 DPL 단위로 | 끝 모듈 `conversation.txt` #5208·5209·5212·5213 |
| SAI 1: 주기 트리거 조건이 `rtc_dep != 2`뿐 | 맞음 → X-C05. 창은 `rtc_dep` 1인 3프레임 | 끝 모듈 `mst_lead_charge` #96·#101~106 |
| RTC 5: `RTC_DECOY=0`이면 20단계가 멈춤 | 코드로는 맞음(실행 안 함). 기준 빌드는 대역이 있어 해당 없음 | `dpl_patch.py:44`, 끝 모듈 병종 3242 |
| RTC 4: 변수 남은 칸 3 | 맞음(3) | 3-4절 표 |
| 컨트롤러 확정(BLD): 전체 빌드에 `module_controls_template.ini` 없음 | 맞음. X-Q5·X-C07과 한 묶음 | `build_complete.ps1:141~169` |
| 컨트롤러 확인(X-Q3): 번호를 세이브 값에 담는 곳 없음 | 다시 보지 않음 | - |

## 6. 확인하지 못한 것

- 게임 실행 없이 판정했다. X-C01~C05의 화면 결과는 4절로 넘겼다.
- `check_slot_ranges()`·`SLOT_RESERVED` 검사의 '통과'(E4)는 시험을 돌리지 않아 확인 불가. 3-4절 표는 정적 대조다.
- 계산된 번호로 쓰는 슬롯(팀 슬롯의 SAI 57곳, 보관 병종의 동적 접근 수백 곳, 병종 인자가 변수인 `trp_oso_store_9`·`_10` 접근)은 겹침 표에 들어가지 않는다.
- 슬롯 연산의 단위 나눔은 '그 줄이 처음 나타난 단계' 기준이다. 9단계 출력에 이미 든 PCTF의 원본 훅은 원본으로 세었고, 21단계가 옮긴 선택지의 연산은 메뉴 단계로 잡힌다.
- `p23`(2026-11-30 저장) 세이브 파일을 열지 않았다. 표식 값과 그때의 변수 수는 확인 불가. FIX-4가 2026-11-28이므로 표식 1일 것으로 읽힌다(추정).
- `fail_quest` 호출 37곳은 호출 뒤 15연산과 메뉴·대화 글까지만 봤다. 그 밖의 늦은 읽기는 확인 불가.
- X-Q1의 OSO 여섯 레코드는 원장 줄과 기능으로만 맞췄다.
- X-C07의 체인 동작은 코드 읽기만 했다.

단위 안에서 끝나는 것(넘김, 한 줄씩):

- SAI: pandol 사격 AI는 ①④⑤를 모두 꺼야 되살아난다(`sai_patch.py:478`). ①만 끄고 ④를 켜면 둘 다 안 돈다. 무기 고정·근접·성벽·성벽 궁병은 대역 병종을 가리지 않는다(사기만 제외).
- NFR: 영주 대화 줄 조건에는 `nfr_free` 갈래가 없고 메뉴 선택지에는 있다(`nfr_patch.py:194~225`).
- DPL: `dpl_order_ai`에 `dpl_on` 등 스위치가 없다(전령은 규칙과 무관한 기능이면 의도).
- RTC: 원본 전술 초기화 트리거가 RTC 시작 트리거보다 앞 번호라 지난 전투의 `rtc_dep`을 첫 프레임에 읽을 수 있다(그 트리거가 다음 프레임에 다시 돌아 무해로 읽힘).

## 출처

- 지시와 기준: `build\final2\g1b\BRIEF.md`, `docs\final2\01_PLAN.md`(E4, X 1~4항), `docs\final2\work\X_DIFF.md`, `docs\final2\work\LEDGER.md`, `docs\final2\work\G1A_OPEN.md`, `docs\final2\work\RULES2.md`(R15)
- 기준 빌드: `build\final2\base\`(단계 출력과 `module`), `build\er2\module`, `build\fin7\09_pctf`
- 확인 스크립트와 출력: `build\final2\g1b\scratch\X\`(`xlib.py`, `hist.py`, `refs.py`, `callers.py`, `menuopts.py`, `mt1.py`, `q1.py`, `q6.py`, `order.py`, `vars.py`, `slots.py`, `slotsum.py`, `slotq.py`, `conv2.py`, `conv3.py`와 `*_out.txt`·`h_*.txt`·`slots_raw.json`)
