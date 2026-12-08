# NFR 00 — 중립 세력 병종 조사

Dec 08, 2026 · @claude

중립 세력 국가화(DFES) 대상 13개 세력이 가진 병력을 일반 병종부터 최상위·특수 병종까지 설치본 txt에서 모두 뽑아 정리했다. 영웅·가신을 뺀 병종은 160줄(세력 사이 중복 포함)이고, 제안 등급으로 나누면 일반 32, 상위 60, 최상위 24, 특수 37, 제외 7이다. 이 조사는 '중립 국가 지위·모집(NFR)' 작업(`docs/nfr/README.md`)의 2-0 단계다.

## 1. 기준 정보

| 항목 | 내용 |
| --- | --- |
| 기준점 | Warband 1.174 (Steam) + WSE2 x64 + PoP 3.9.5 Complete(Workshop 875202420), 설치본 `build\sai5\module`, 기준일 2026-12-08 |
| 입력 | 게임 모듈 폴더 `Modules\Prophesy of Pendor Complete`의 `troops.txt`·`party_templates.txt`·`item_kinds1.txt`·`scripts.txt`·`conversation.txt`(읽기만), 한국어 이름은 `languages\ko\troops.csv` |
| 방법 | 세력마다 (가) `troops.txt`의 세력 칸이 그 세력인 병종, (나) 그 세력 파티 틀(`party_templates.txt`의 세력 칸)에 나오는 병종을 모았다. 병과는 기본 장비(말·활·쇠뇌·총)로, '쓰이는 곳'은 파티 틀의 첫 칸이 영웅인 틀(영웅 부대)과 나머지(일반 부대)로 나눴다. 파티 틀에 없는 병종은 스크립트·대화에서 병종 번호를 찾아 쓰이는 곳을 확인했다 |
| 대상 | DFES 대상 13개 세력(놀도르 제외, `docs/dfes/DFES_DECISIONS.md` 결정 1). 세력·영웅·가신 목록은 `tools/wbmerge/dfes_data.py`의 `NATIONS` |
| 범위 | 싱글 플레이 전용(`CLAUDE.md` 3-1) |

## 2. 조사로 알게 된 사실

| # | 사실 | 이 작업에 주는 뜻 |
| --- | --- | --- |
| R1 | 세력 칸이 그 세력인 일반 병종은 적다. 중립 세력의 군대는 대부분 `fac_neutral`·`fac_commoners`·`fac_outlaws` 소속 병종을 파티 틀로 묶어 만든다(예: 자투 병종 5개는 모두 `fac_neutral`) | '그 세력의 병종'은 세력 칸이 아니라 **그 세력 파티 틀에 나오는 병종 + 세력 칸이 그 세력인 병종**으로 정해야 한다 |
| R2 | 여러 세력이 같은 병종을 쓴다(전설의 모험가는 모험가단·반란 농민·자투, 흑갑 기사는 모험가단·바클레이, 용병 병종은 모험가단·이단심문단) | 세력별 모집 목록은 병종이 겹쳐도 된다. 모집 한도는 세력마다 따로 센다 |
| R3 | 세력 칸이 그 세력이고 파티 틀에 없는 병종 25개(멜리틴 12개)는 대부분 pandol 동료 고유 병종이다(`pf_tavern_hero_party_set_slot`, 동료 대화 `npc_*`, `pf_player_wife_reinforcements`, 멜리틴 외인 경기병은 술집 용병, 멜리틴 기수는 쓰는 곳이 없음). 예: 그리폰 검 중장 기병, 아나콘다 폭군 기사, 멜리틴 친위대, 이단 흑기사, 백랑 부족 족장 | 지금 게임에서 그 세력의 군대로는 나오지 않는다. 모집 목록에 넣을지는 결정할 일(아래 3절 '특수') |
| R4 | 영웅 부대에만 나오는 고레벨 병종이 세력의 '근위대'다: 카자하·냉혹한 기수(자투), 울프보드 근위병(안개산), 독사선봉대(뱀 교단), 사령 기사·파멸 인도자(이단자), 징조 탐구자(싱갈), 파이어즈베인 광전사(모험가단 코단), 제국 기사·제국 불멸자·그림자 군단 백인대장·바람기수(도적 기사) | 영웅 전용 보충과 플레이어의 최고 지위 모집 대상 후보 |
| R5 | 국가 영주 부대의 보충은 원본 `cf_reinforce_party`가 한다. 영주 부대(파티 슬롯 0 = 13)는 병종 슬롯 14(문화 세력)의 세력 슬롯 77·78·79 증원 틀을 30·30·40% 확률로 붙인다. DFES는 건국한 세력의 문화를 그 세력으로 두고 증원 틀 `pt_dfes_<세력>_a/b/c`를 만든다(5단계 병종표 `tiers`에서, c 틀이 4·5단계). 영웅과 가신·예비 영주를 가리지 않는다 | 영웅만 상위~특수로 보충하려면 이 스크립트에서 영웅을 따로 가른다 |
| R6 | `cf_reinforce_party`에는 이미 pandol 동료 8명(`trp_npc_lethaldiran` 등)만 자기 증원 틀 a/b/c를 쓰게 하는 분기가 있다 | 영웅별(또는 세력별 영웅용) 증원 틀을 고르는 분기를 같은 방식으로 더할 수 있다 |
| R7 | 원본 기사단 계급: 세력 슬롯 71 = 계급 점수, 72 = 계급(1~7, `str_order_rank_1~7` 기사·정예 기사·기사 지휘관·시종 군단장·콘스터블·군단장·기사단장). `get_rank_from_rank_points`의 경계는 30·60·100·150·220·300점. 점수는 `change_rank_points_with_order`가 더하며 '넘긴 값 x 2 x (관계 + 100) / 100'이고, 플레이어가 그 기사단 소속일 때만 오른다. 점수원은 회관 퀘스트·대화(예: 기사단 경쟁 퀘스트 15점) | 중립 국가 지위를 같은 꼴(점수 → 단계)로 만들 수 있다. 다만 원본 슬롯 71·72와 이 스크립트는 기사단 소속 판정이 들어 있어 그대로 쓰지 않는다(기사단 성채와 별개, 요청 2-3-1) |
| R8 | 원본 168시간 트리거가 **국가가 아닌** 중립 세력과 플레이어의 관계에 상한을 건다(이단자 -15, 뱀 교단 -5, 자투 2, 나머지 10). DFES 국가가 된 세력에는 걸지 않는다(`docs/dfes/DFES_05_RECHECK.md` 3절 #1) | 국가가 되기 전에는 관계로 '우호'를 판정할 수 있는 폭이 좁다(최대 10, 세력마다 다름) |
| R9 | 플레이어는 DFES 국가의 국왕에게 원본 조건으로 봉신 서약을 할 수 있다(`docs/dfes/DFES_03_LOG.md` 5절). 나라가 무너지면 벌점 없이 자동 탈퇴한다 | '그 국가에 들어감' = 봉신(용병 계약 포함 여부는 결정할 일) |
| R10 | 중립 세력 슬롯 71·72에 값을 쓰는 곳은 원본에 없다(자투 150점 대화는 기사단 소속 판정에 걸려 실제로 오르지 않는다). 다만 원본이 기사단 계급 칸으로 쓰는 번호라 새 기능은 보관 병종(`trp_*_store`) 슬롯에 둔다 | 세이브 칸 설계 |
| R11 | 세력마다 DFES 가신 4명 + 외교 새 영웅(9세력 2명, 자투·이단자 1명) + 원작 영웅 1~3명이다. 이단자는 영웅 병종이 없어 아이그림·여예언자 부대가 영웅 역할을 한다(DFES X7) | 영웅 보충 대상 = 원작 영웅 + 외교 새 영웅(+ 이단자 두 부대). 가신 = DFES 가신 + 예비 영주 |

## 3. 등급 제안 규칙

이 문서 4절 표의 '제안 등급'은 아래 규칙으로 자동으로 매겼다. 확정은 사용자 결정 뒤 `NFR_01_START.md`에 적는다.

| 등급 | 규칙 |
| --- | --- |
| 일반 | 레벨 25 이하 |
| 상위 | 레벨 26~40 |
| 최상위 | 레벨 41 이상 |
| 특수 | 파티 틀에 없는 세력 고유 병종(R3), 또는 레벨 40 이상이면서 영웅 부대에만 나오는 병종(R4) |
| 제외 | 난민·농민·귀족 시녀(부대에 딸려 나오는 비전투원) |

## 4. 세력별 병종

표의 ID는 `trp_`를 뗀 이름이다. ID 뒤 괄호는 그 병종의 세력 칸이 그 세력이 아닐 때의 실제 세력이다. 영웅·가신 줄은 병종 번호 순이 아니라 레벨 순이다(`dfes_*`는 DFES 가신, `dpl_h_*`는 외교 새 영웅).

### 싱갈 (`fac_singalians`)

영웅·가신: 자라(`dfes_singal_2`, 20), 살리마(`dfes_singal_4`, 20), 카심(`dpl_h_singal_1`, 20), 뻔뻔한 프루즈(`firuz`, 35), 하미드(`dfes_singal_1`, 35), 무스타크(`dfes_singal_3`, 35), 라시다(`dpl_h_singal_2`, 35), "천리이" 짐(`Mercenary_npc14`, 40), 찬탈자 부릴기(`hero_burilgi`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 싱갈 전사 | `singalian_spearman` | 16 | 보병 | singalian_horseman | 일반 부대 2, 영웅 부대 4 | 일반 |
| 신갈 기수 | `singalian_horseman` | 20 | 궁기병 | - | 일반 부대 2, 영웅 부대 4 | 일반 |
| 신갈 요부 | `singalian_temptress` | 35 | 궁기병 | - | 일반 부대 2, 영웅 부대 4 | 상위 |
| 신갈 방랑자 | `Singalian_Adulterer` | 35 | 궁기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 싱갈 비두나 | `singal_lair_leader` (outlaws) | 31 | 원거리 | - | 일반 부대 2, 영웅 부대 4 | 상위 |
| 징조 탐구자 | `omen_seeker` (dshar_raiders) | 40 | 궁기병 | - | 영웅 부대 3 | 특수 |

### 모험가단 (`fac_adventurers`)

영웅·가신: 제리니 말스워(`merc_leader_merc`, 35), 에이다(`dfes_advent_2`, 35), 빈센트(`dfes_advent_4`, 35), 오스왈드 드 플뢰르(`hero_oswald`, 60), 메르간 키릭(`hero_meregan`, 60), 강철검 코단(`hero_kodan`, 60), 로데릭(`dfes_advent_1`, 60), 할스텐(`dfes_advent_3`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 그리폰 검 중장 기병 | `griffonsword_Cavalry` | 40 | 기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 용병 호위병 | `caravan_guard` (commoners) | 18 | 보병 | mercenary_swordsman, mercenary_cavalry | 영웅 부대 1 | 일반 |
| 여성 순찰 기병 | `sword_sister` (commoners) | 20 | 궁기병 | maiden_cavalry | 일반 부대 1 | 일반 |
| 울프헤딘 | `squire_western` (neutral) | 20 | 보병 | knight_western | 영웅 부대 2 | 일반 |
| 흑갑 종자 | `rogue_squire` (neutral) | 20 | 기병 | rogue_knight | 일반 부대 1, 영웅 부대 1 | 일반 |
| 반스케리 약탈자 | `sea_raider` (neutral) | 21 | 보병 | vanskerry_warrior | 영웅 부대 1 | 일반 |
| 용병 정예 석궁병 | `mercenary_armcrossbow` (commoners) | 26 | 원거리 | mercenary_sharp | 일반 부대 1 | 상위 |
| 용병 중보병 | `mercenary_swordsman` (commoners) | 27 | 보병 | mercenary_sergeants | 일반 부대 1 | 상위 |
| 용병 기마병 | `mercenary_cavalry` (commoners) | 27 | 기병 | hired_blade | 일반 부대 1, 영웅 부대 1 | 상위 |
| 여성 기병 | `maiden_cavalry` (commoners) | 30 | 궁기병 | maiden_adventurer | 일반 부대 1 | 상위 |
| 모험가 | `adventurer` (neutral) | 31 | 궁기병 | hero_adventurer | 일반 부대 1, 영웅 부대 2 | 상위 |
| 파이어즈베인 노련한 히르드만 | `fierd_armored_axeman` (neutral) | 31 | 보병 | fierd_huscarl | 영웅 부대 2 | 상위 |
| 반스케리 헤르시르 | `vanskerry_warrior` (neutral) | 31 | 보병 | - | 영웅 부대 1 | 상위 |
| 여성 모험가 | `maiden_adventurer` (commoners) | 35 | 궁기병 | maiden_noble, heroine_adventurer | 일반 부대 1, 영웅 부대 1 | 상위 |
| 노련한 울프헤딘 | `knight_western` (neutral) | 35 | 보병 | - | 영웅 부대 2 | 상위 |
| 레이븐스턴 귀족 추적자 | `knight_northern` (neutral) | 35 | 원거리 | - | 영웅 부대 1 | 상위 |
| 흑갑 기사 | `rogue_knight` (neutral) | 35 | 궁기병 | - | 일반 부대 1, 영웅 부대 1 | 상위 |
| 용병 석궁 명사수 | `mercenary_sharp` (commoners) | 36 | 원거리 | - | 일반 부대 1, 영웅 부대 1 | 상위 |
| 용병 미늘창병 | `mercenary_sergeants` (commoners) | 37 | 보병 | - | 일반 부대 1, 영웅 부대 1 | 상위 |
| 용병 중기병 | `hired_blade` (commoners) | 38 | 기병 | - | 일반 부대 1, 영웅 부대 1 | 상위 |
| 귀족 여기사 | `maiden_noble` (commoners) | 45 | 기병 | - | 일반 부대 1, 영웅 부대 1 | 최상위 |
| 파이어즈베인 광전사 | `fierd_berserker` (neutral) | 50 | 보병 | - | 영웅 부대 2 | 특수 |
| 전설의 여모험가 | `heroine_adventurer` (neutral) | 60 | 궁기병 | - | 일반 부대 1, 영웅 부대 1 | 최상위 |
| 전설의 모험가 | `hero_adventurer` (neutral) | 60 | 궁기병 | - | 일반 부대 1, 영웅 부대 1 | 최상위 |

### 도적 기사 (`fac_robber_knights`)

영웅·가신: 가레온(`dfes_robber_1`, 35), 모르칸(`dfes_robber_2`, 35), 타리크(`dfes_robber_3`, 35), 브란(`dfes_robber_4`, 35), 키스그리프 하이젤다인(`Mercenary_npc8_1`, 50), 실라 유자스(`hero_syla`, 60), 셰이크 샬라반(`hero_shalavan`, 60), '까마귀 경' 보리스(`hero_boris`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 레이븐스턴 귀족 길잡이 | `squire_northern` (neutral) | 20 | 원거리 | knight_northern | 영웅 부대 1 | 일반 |
| 노련한 맘루크 | `squire_foreign` (neutral) | 21 | 기병 | knight_foreign, adventurer | 영웅 부대 1 | 일반 |
| 레이븐스턴 귀족 추적자 | `knight_northern` (neutral) | 35 | 원거리 | - | 영웅 부대 1 | 상위 |
| 드'샤르 가지 데르비시 | `dshar_ghazi_dervish` (neutral) | 36 | 보병 | - | 영웅 부대 1 | 상위 |
| 드'샤르 죽음바람 사바란 | `dshar_deathwind` (outlaws) | 36 | 궁기병 | - | 영웅 부대 1 | 상위 |
| 정예 맘루크 | `knight_foreign` (neutral) | 36 | 기병 | - | 영웅 부대 1 | 상위 |
| 제국 필멸의 수호자 | `empire_mortal` (immortal_knights) | 36 | 보병 | - | 영웅 부대 1 | 상위 |
| 도마뱀까마귀 창 용병 | `raven_spear_raven` (raven_knights) | 36 | 기병 | - | 영웅 부대 1 | 상위 |
| 그림자 군단 마리누스 | `shadow_marinus` (shadow_knights) | 36 | 보병 | - | 영웅 부대 1 | 상위 |
| 제국 기사 | `empire_knight` (neutral) | 40 | 기병 | - | 영웅 부대 1 | 특수 |
| 까마귀 창 기사 | `raven_spear_knight` (raven_knights) | 40 | 기병 | - | 영웅 부대 1 | 특수 |
| 드'샤르 바람기수 | `dshar_windrider` (windriders_knights) | 47 | 궁기병 | - | 영웅 부대 1 | 특수 |
| 제국 불멸자 | `empire_immortal` (immortal_knights) | 50 | 보병 | - | 영웅 부대 1 | 특수 |
| 그림자 군단 백인대장 | `shadow_centurion` (shadow_knights) | 50 | 기병 | - | 영웅 부대 1 | 특수 |

### 반란 농민 (`fac_rebel_peasants`)

영웅·가신: 오토(`dfes_rebel_1`, 10), 마르타(`dfes_rebel_3`, 10), 레나(`dpl_h_rebel_2`, 10), 알라리크 폰 브루하하(`hero_alaric`, 60), 군터(`dfes_rebel_2`, 60), 디터(`dfes_rebel_4`, 60), 하인츠(`dpl_h_rebel_1`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 신참 민병 | `manhunter` (militia) | 5 | 보병 | slave_driver, pendor_recruit | 일반 부대 1, 영웅 부대 3 | 일반 |
| 젊은 살레온 종자 | `noble_eastern` (neutral) | 10 | 보병 | young_eastern | 영웅 부대 3 | 일반 |
| 레이븐스턴 탈영병 | `rav_deserter` (deserters) | 10 | 원거리 | watchman, pendor_recruit | 일반 부대 1 | 일반 |
| 살레온 탈영병 | `sarleon_deserter` (deserters) | 15 | 보병 | watchman, pendor_recruit | 일반 부대 1, 영웅 부대 3 | 일반 |
| 제국 탈영병 | `empire_deserter` (deserters) | 15 | 원거리 | watchman, pendor_recruit | 일반 부대 1 | 일반 |
| 파이어즈베인 탈영병 | `fierd_deserter` (deserters) | 16 | 보병 | watchman, pendor_recruit | 일반 부대 1 | 일반 |
| 전설의 모험가 | `hero_adventurer` (neutral) | 60 | 궁기병 | - | 일반 부대 1 | 최상위 |

### 안개산 (`fac_mystmountain`)

영웅·가신: 블랙스톤(`Mercenary_npc15`, 43), 울가르(`dfes_myst_1`, 45), 크라그(`dfes_myst_3`, 45), 실바(`dpl_h_myst_2`, 45), 스토라(`dfes_myst_2`, 50), 헤르야(`dfes_myst_4`, 50), 그롬바크(`dpl_h_myst_1`, 50), "울프보드" 살해자 울프보드(`hero_wolfbode`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 검은돌 부족 주술사 | `myst_shaman_Blackrock` | 36 | 궁기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 곰이빨 부족 전사 | `bearclaw_berserker_Beartooth` | 50 | 보병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 백랑 부족 족장 | `myst_shaman_Whitewolf` | 54 | 기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 난민 | `refugee` (commoners) | 1 | 보병 | pendor_recruit, pilgrim | 일반 부대 1 | 제외 |
| 레이븐스턴 귀족 시녀 | `ravenstern_lady_in_waiting` (kingdom_2) | 2 | 보병 | - | 일반 부대 1 | 제외 |
| 도적 | `bandit` (outlaws) | 5 | 원거리 | brigand, watchman | 일반 부대 1 | 일반 |
| 안개산 습격자 | `mountain_bandit` (outlaws) | 10 | 원거리 | myst_warrior | 일반 부대 2, 영웅 부대 3 | 일반 |
| 안개산 습격대장 | `myst_lair_leader` (outlaws) | 20 | 보병 | - | 일반 부대 1 | 일반 |
| 안개산 전사 | `myst_warrior` (neutral) | 21 | 보병 | - | 일반 부대 3, 영웅 부대 3 | 일반 |
| 안개산 주술사 | `myst_shaman` (neutral) | 36 | 기병 | - | 일반 부대 2, 영웅 부대 3 | 상위 |
| 곰발톱 광전사 | `bearclaw_berserker` (neutral) | 45 | 보병 | - | 일반 부대 2, 영웅 부대 3 | 최상위 |
| 울프보드 근위병 | `wolfbode_guard` (neutral) | 50 | 기병 | - | 일반 부대 1, 영웅 부대 3 | 최상위 |

### 뱀 교단 (`fac_snake_cult`)

영웅·가신: 아즈라(`dfes_snake_2`, 20), 이쉬타(`dfes_snake_4`, 20), 세트라(`dpl_h_snake_1`, 20), 셀리스(`dfes_snake_1`, 55), 네피스(`dfes_snake_3`, 55), 나가린(`dpl_h_snake_2`, 55), 말티세(`hero_maltise`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 아나콘다 중장보병 | `anaconda_juggernaught` | 45 | 보병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 아나콘다 폭군 기사 | `anaconda_tyrant` | 55 | 기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 뱀 교단 신도 | `snake_follower` (neutral) | 1 | 보병 | snake_armsman | 일반 부대 4 | 일반 |
| 바쿠스 시녀 | `empire_lady_in_waiting` (kingdom_5) | 2 | 보병 | - | 일반 부대 1 | 제외 |
| 농부 | `farmer` (commoners) | 4 | 보병 | pendor_recruit | 일반 부대 3 | 제외 |
| 뱀 교단 무장병 | `snake_armsman` (neutral) | 10 | 원거리 | cobra_warrior | 일반 부대 4 | 일반 |
| 코브라 전사 | `cobra_warrior` (neutral) | 20 | 기병 | - | 일반 부대 4 | 일반 |
| 고대 제국 강시 | `zombie` (neutral) | 20 | 보병 | - | 영웅 부대 3 | 일반 |
| 뱀 교단 견습 여사제 | `snake_lair_leader` (outlaws) | 31 | 원거리 | - | 일반 부대 1 | 상위 |
| 고대 제국 보병 | `dread_infantry` (neutral) | 35 | 보병 | - | 일반 부대 1, 영웅 부대 3 | 상위 |
| 멜리틴 타락 귀족 | `azi_dahaka_cav` (neutral) | 40 | 기병 | - | 일반 부대 1 | 상위 |
| 아나콘다 기사 | `anaconda_knight` (neutral) | 55 | 기병 | - | 일반 부대 3, 영웅 부대 3 | 최상위 |
| 뱀 여사제 | `snake_priestess` (neutral) | 60 | 궁기병 | - | 일반 부대 4, 영웅 부대 3 | 최상위 |
| 독사선봉대 | `asp_vanguard` (neutral) | 60 | 기병 | - | 일반 부대 1, 영웅 부대 3 | 최상위 |
| 아지 다하카의 여사제 | `azi_dahaka_priestess` (neutral) | 60 | 궁기병 | - | 일반 부대 2 | 최상위 |

### 자투 (`fac_jatu`)

영웅·가신: 칼다사르(`npc_kaldasar`, 20), 아르반(`dfes_jatu_2`, 40), 우란(`dfes_jatu_4`, 40), 테무게(`dpl_h_jatu_1`, 40), 신성한 화살의 스자하(`merc_leader_jatu`, 47), 오구즈 파샤(`Mercenary_npc2`, 48), 토그릴(`dfes_jatu_1`, 50), 코르치(`dfes_jatu_3`, 50), 투글루크 족장(`Mercenary_npc3`, 53), 파괴자 K'유다(`hero_kjuda`, 60), 전쟁군주 줄카(`hero_zulkar`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 줄카의 냉혹한 기수 | `zulkar_guard` | 40 | 궁기병 | - | 영웅 부대 1 | 특수 |
| 샤하루 호위기병 | `Sha_Halu_escort` | 40 | 궁기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| K'유다의 카자하 | `kjuda_kajahar` | 50 | 궁기병 | - | 영웅 부대 2 | 특수 |
| 난민 | `refugee` (commoners) | 1 | 보병 | pendor_recruit, pilgrim | 일반 부대 1 | 제외 |
| 놀도르 사냥꾼 | `noldor_hunter` (neutral) | 16 | 원거리 | noldor_warrior | 일반 부대 1, 영웅 부대 1 | 일반 |
| 자투 기병 | `jatu_merc` (neutral) | 20 | 기병 | jatu_raider | 일반 부대 1, 영웅 부대 1 | 일반 |
| 자투 습격자 | `jatu_raider` (neutral) | 30 | 궁기병 | jatu_lancer | 일반 부대 3, 영웅 부대 4 | 상위 |
| 자투 창기병 | `jatu_lancer` (neutral) | 35 | 기병 | jatu_battlerider | 일반 부대 3, 영웅 부대 4 | 상위 |
| 자투 전투기수 | `jatu_battlerider` (neutral) | 40 | 기병 | - | 일반 부대 3, 영웅 부대 4 | 상위 |
| 자투 전쟁군주 | `jatu_warlord` (neutral) | 50 | 궁기병 | - | 일반 부대 4, 영웅 부대 2 | 최상위 |
| 전설의 모험가 | `hero_adventurer` (neutral) | 60 | 궁기병 | - | 일반 부대 1 | 최상위 |

### 메텐하임 이탈자 (`fac_mett_renegades`)

영웅·가신: 프리츠(`dfes_mett_1`, 45), 루트거(`dfes_mett_3`, 45), 오토칼(`dpl_h_mett_2`, 45), 베른트(`dfes_mett_2`, 55), 지크(`dfes_mett_4`, 55), 라인하르트(`dpl_h_mett_1`, 55), 오브리스트 하인리히(`hero_heynrich`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 메텐하임 중장쇠뇌병 | `mett_heavy_crossbow` (neutral) | 35 | 원거리 | - | 영웅 부대 3 | 상위 |
| 메텐하임 대검병 | `mett_greatsword` (neutral) | 36 | 보병 | mett_hauptmann | 영웅 부대 3 | 상위 |
| 메텐하임 슈피스크네히트 | `mett_spieszknecht` (mettenheim) | 36 | 보병 | - | 영웅 부대 3 | 상위 |
| 메텐하임 하우프트만 | `mett_hauptmann` (neutral) | 45 | 보병 | - | 영웅 부대 3 | 특수 |
| 메텐하임 결사대 | `mett_forlorn` (neutral) | 55 | 보병 | - | 영웅 부대 3 | 특수 |

### 베카비아 (`fac_veccavia`)

영웅·가신: 이르카(`dfes_vecc_2`, 36), 베스나(`dfes_vecc_4`, 36), 드라가나(`dpl_h_vecc_1`, 36), 테르시테스(`Mercenary_npc12`, 42), 토블릭(`merc_leader_veccavia`, 47), 밀레나(`dfes_vecc_1`, 47), 야나(`dfes_vecc_3`, 47), 레이나(`dpl_h_vecc_2`, 47), 베랑테 크루스(`hero_verante`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 베카비아 장원주 | `veccavi_manor_owner` | 15 | 기병 | veccavi_squire | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 베카비아 종자 | `veccavi_squire` | 20 | 기병 | veccavi_knight, maiden_noble | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 베카비아 비거세병 | `veccavi_uncut` | 40 | 보병 | - | 영웅 부대 4 | 특수 |
| 베카비아 크랄 근위대 | `veccavi_kral` (neutral) | 20 | 보병 | veccavi_krom | 일반 부대 1, 영웅 부대 1 | 일반 |
| 베카비아 크롬 근위대 | `veccavi_krom` (neutral) | 30 | 보병 | - | 일반 부대 1, 영웅 부대 1 | 상위 |
| 베카비아 파수병 | `veccavi_archer` (commoners) | 31 | 원거리 | - | 일반 부대 1, 영웅 부대 4 | 상위 |
| 베카비아 친위 기병 | `veccavi_horse` (commoners) | 31 | 기병 | veccavi_knight | 일반 부대 1, 영웅 부대 4 | 상위 |
| 베카비아 기사 | `veccavi_knight` (commoners) | 36 | 기병 | - | 일반 부대 1, 영웅 부대 3 | 상위 |
| 베카비아 혈서약 근위대 | `veccavi_queen_guard` (neutral) | 47 | 기병 | - | 일반 부대 1, 영웅 부대 3 | 최상위 |

### 바클레이 (`fac_barclay`)

영웅·가신: 엘리스(`npc_elris`, 15), 이사벨라 아이비 크리스틴(`Mercenary_npc10`, 39), 로드리고(`dfes_barclay_2`, 45), 디에고(`dfes_barclay_4`, 45), 알폰소(`dpl_h_barclay_1`, 45), 벨라스코 페르펙타 반데라스 두란테(`merc_leader_barclay`, 47), 부싯불(`Mercenary_npc10_1`, 48), Barclay_Imperial_Chevalier_save(`barclay_knight_save`, 55), 에스테반(`dfes_barclay_1`, 55), 이사벨(`dfes_barclay_3`, 55), 마르코스(`dpl_h_barclay_2`, 55)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 바클레이 산병 | `barclay_Skirmishers` | 30 | 원거리 | barclay_sapper_adv | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 바클레이 왕실 보병 | `barclay_Royal_Guard` | 45 | 보병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 바클레이 모험가 | `barclay_adventurer` (neutral) | 15 | 보병 | barclay_footman, barclay_sapper | 일반 부대 1 | 일반 |
| 바클레이 귀족 보병 | `barclay_footman` (neutral) | 31 | 보병 | barclay_lancer | 일반 부대 1, 영웅 부대 3 | 상위 |
| 바클레이 발레스트라 | `barclay_sapper` (neutral) | 31 | 원거리 | barclay_sapper_adv | 일반 부대 1, 영웅 부대 1 | 상위 |
| 흑갑 기사 | `rogue_knight` (neutral) | 35 | 궁기병 | - | 영웅 부대 2 | 상위 |
| 바클레이 아르케뷔지에 | `barclay_sapper_adv` (neutral) | 36 | 원거리 | - | 일반 부대 1, 영웅 부대 3 | 상위 |
| 바클레이 제국 랑시에 | `barclay_lancer` (commoners) | 45 | 기병 | - | 일반 부대 1, 영웅 부대 3 | 최상위 |
| 바클레이 정복자 | `barclay_knight` (commoners) | 55 | 기병 | - | 일반 부대 1, 영웅 부대 3 | 최상위 |

### 멜리틴 (`fac_melitine`)

영웅·가신: 테오도라(`dfes_melitine_2`, 35), 레온티오(`dfes_melitine_4`, 35), 안드로니코(`dpl_h_melitine_1`, 35), 바실리오(`dfes_melitine_1`, 45), 니케포로(`dfes_melitine_3`, 45), 조에(`dpl_h_melitine_2`, 45), 사르노의 뤼디아(`merc_leader_melitine`, 47), 미카엘 하사관(`Mercenary_npc13`, 47), 세바스토크라토르 카스파스(`hero_kaspax`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 멜리틴 귀족 | `melitine_nobleman` | 15 | 기병 | melitine_armed_nobleman | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 멜리틴 외인 경기병 | `melitine_merc` | 20 | 원거리 | melitine_infantry, melitine_archer | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 헤룰리인 | `melitine_recruit` | 20 | 궁기병 | melitine_merc | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 멜리틴 경보병 | `melitine_shield_skirmisher` | 20 | 보병 | melitine_infantry, melitine_horseman | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 멜리틴 기수 | `melitine_horseman` | 25 | 기병 | melitine_lancer | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 바랑기아인 | `melitine_militia` | 25 | 보병 | melitine_shock_infantry | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 멜리틴 궁병 | `melitine_archer` | 30 | 원거리 | melitine_horse_archer | 일반 부대 1, 영웅 부대 4 | 상위 |
| 멜리틴 보병 | `melitine_infantry` | 30 | 보병 | melitine_lancer, melitine_shock_infantry | 일반 부대 1, 영웅 부대 4 | 상위 |
| 멜리틴 무장귀족 | `melitine_armed_nobleman` | 30 | 기병 | melitine_knight | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 멜리틴 창기병 | `melitine_lancer` | 35 | 기병 | melitine_cataphract | 일반 부대 1, 영웅 부대 1 | 상위 |
| 멜리틴 중장 궁기병 | `melitine_horse_archer` | 35 | 궁기병 | - | 일반 부대 1, 영웅 부대 4 | 상위 |
| 멜리틴 근위 궁병 | `melitine_imperial_guard_archer` | 40 | 원거리 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 멜리틴 외인 중기병 | `melitine_foreign_mercenary_cavalry` | 40 | 기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 멜리틴 외인 궁기병 | `melitine_foreign_mercenary_horse_archer` | 40 | 궁기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 멜리틴 기사 | `melitine_knight` | 40 | 기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 굉음의 카타프락토이 | `melitine_cataphract` | 45 | 기병 | - | 일반 부대 1, 영웅 부대 3 | 최상위 |
| 멜리틴 황실 근위병 | `melitine_shock_infantry` | 47 | 보병 | - | 일반 부대 1, 영웅 부대 4 | 최상위 |
| 멜리틴 친위대 | `melitine_shock_infantry2` | 50 | 보병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |

### 이단심문단 (`fac_inquisition`)

영웅·가신: 베네딕타(`dfes_inquis_2`, 40), 이그나스(`dfes_inquis_4`, 40), 그레고리오(`dpl_h_inquis_1`, 40), 안셀무스(`dfes_inquis_1`, 45), 코르넬리오(`dfes_inquis_3`, 45), 클레멘스(`dpl_h_inquis_2`, 45), 신성재판관 라스무스스 데바티카(`hero_rasmus`, 60)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 용병 정예 석궁병 | `mercenary_armcrossbow` (commoners) | 26 | 원거리 | mercenary_sharp | 일반 부대 1 | 상위 |
| 용병 기마병 | `mercenary_cavalry` (commoners) | 27 | 기병 | hired_blade | 일반 부대 1 | 상위 |
| 성직자 | `pendorian_cleric` (commoners) | 28 | 보병 | pendorian_warpriest, pendorian_battle | 일반 부대 3, 영웅 부대 3 | 상위 |
| 용병 석궁 명사수 | `mercenary_sharp` (commoners) | 36 | 원거리 | - | 일반 부대 3, 영웅 부대 3 | 상위 |
| 용병 중기병 | `hired_blade` (commoners) | 38 | 기병 | - | 일반 부대 3, 영웅 부대 3 | 상위 |
| 전쟁사제 | `pendorian_warpriest` (commoners) | 38 | 보병 | pendorian_righteous | 일반 부대 4 | 상위 |
| 전투수사 | `pendorian_battle` (commoners) | 40 | 보병 | - | 일반 부대 4, 영웅 부대 3 | 상위 |
| 이단심문관 | `pendorian_righteous` (commoners) | 45 | 보병 | - | 일반 부대 3, 영웅 부대 3 | 최상위 |

### 이단자 (`fac_heretics`)

영웅·가신: 베스티아(`dfes_heretic_2`, 35), 네카르(`dfes_heretic_4`, 35), 모르테스(`dpl_h_heretic_1`, 35), 말라그(`dfes_heretic_1`, 55), 조라스(`dfes_heretic_3`, 55)

| 병종 | ID | 레벨 | 병과 | 승급 | 쓰이는 곳 | 제안 등급 |
| --- | --- | --- | --- | --- | --- | --- |
| 예언자 수련생 | `seer_initiate` | 15 | 원거리 | seer_favorite | 일반 부대 1 | 일반 |
| 예언자의 측근 | `seer_favorite` | 30 | 원거리 | doomguide | 일반 부대 2 | 상위 |
| 피의 서약자 | `bloodsworn_witch` | 40 | 보병 | - | 일반 부대 2 | 상위 |
| 피의 인도자 | `poss_doomguide` | 40 | 궁기병 | - | 일반 부대 1 | 상위 |
| 이단 흑기사 | `Heretic_Death` | 55 | 기병 | - | 파티 틀 없음(pandol 동료 고유 병종 등) | 특수 |
| 파멸 인도자 | `doomguide` | 60 | 궁기병 | - | 일반 부대 1 | 최상위 |
| 여예언자 | `seeress` | 60 | 궁기병 | - | 일반 부대 1 | 최상위 |
| 포식자 아이그림 | `hero_eyegrim` | 60 | 기병 | - | 일반 부대 1 | 최상위 |
| 살레온 귀족 시녀 | `sarleon_lady_in_waiting` (kingdom_1) | 2 | 보병 | - | 일반 부대 1 | 제외 |
| 농부 | `farmer` (commoners) | 4 | 보병 | pendor_recruit | 일반 부대 1 | 제외 |
| 이단 하수인 | `heretic_minion` (neutral) | 15 | 원거리 | heretic_worshipper | 일반 부대 2 | 일반 |
| 타락한 자 | `fallen` (neutral) | 20 | 보병 | fallen_footman | 일반 부대 1, 영웅 부대 1 | 일반 |
| 이단 고위사제 | `heretic_lair_leader` (outlaws) | 20 | 보병 | - | 일반 부대 1 | 일반 |
| 타락한 보병 | `fallen_footman` (neutral) | 25 | 보병 | fallen_veteran | 일반 부대 2, 영웅 부대 1 | 일반 |
| 타락한 숙련병 | `fallen_veteran` (neutral) | 30 | 기병 | fallen_warrior | 일반 부대 2, 영웅 부대 1 | 상위 |
| 이단 숭배자 | `heretic_worshipper` (neutral) | 30 | 기병 | heretic_magnus | 일반 부대 2 | 상위 |
| 살레온 보병 기사 | `knight_eastern` (neutral) | 35 | 보병 | - | 일반 부대 1 | 상위 |
| 타락한 정예 전사 | `fallen_warrior` (neutral) | 35 | 보병 | fallen_revenant | 일반 부대 1, 영웅 부대 1 | 상위 |
| 이단 마그누스 | `heretic_magnus` (neutral) | 35 | 기병 | - | 일반 부대 2 | 상위 |
| 이단 소환사 | `heretic_invoker` (neutral) | 55 | 기병 | - | 일반 부대 2 | 최상위 |
| 사령 기사 | `fallen_revenant` (neutral) | 60 | 기병 | - | 일반 부대 2, 영웅 부대 1 | 최상위 |
| 불사의 악마 | `demonic_magnus` (neutral) | 60 | 기병 | - | 일반 부대 1 | 최상위 |

## 5. 다음 단계

- 등급 규칙, 영웅·가신의 보충 비율, 플레이어 지위·점수·모집 규칙은 사용자 질문으로 정한다(`NFR_01_START.md`).
- 이 표는 생성기의 자료(`tools/wbmerge/nfr_data.py`)로 옮기고, 빌드 때 설치본 txt와 대조해 병종이 없거나 레벨이 바뀌면 멈추게 한다.

## 6. 손으로 정한 등급 (2026-12-08 확정, 사용자 결정 Q17·Q18)

사용자 결정('세력마다 손으로')에 따라 3절 자동 규칙을 세력마다 고쳤다. `(+)`는 4절 표에 없던 병종(그 세력 병종의 하위 단계라 일반 등급을 채우려고 더함), `(고유)`는 파티 틀 밖 세력 고유 병종(R3)이다. 고유 병종은 사용자 결정('특수로 넣음')대로 모두 넣되, 레벨이 낮은 것(장원주·헤룰리인 등)까지 특수에 두면 특수가 약해지므로 레벨에 맞는 등급에 두었다. 숫자는 레벨이다. 이 표가 확정되면 생성기 자료가 된다.

| 세력 | 일반 | 상위 | 최상위 | 특수 | 제외 |
| --- | --- | --- | --- | --- | --- |
| 싱갈 | 싱갈 전사 16, 신갈 기수 20 | 싱갈 비두나 31 | 신갈 요부 35 | 징조 탐구자 40, 신갈 방랑자(고유) 35 | |
| 모험가단 | 용병 호위병 18, 여성 순찰 기병 20, 울프헤딘 20, 흑갑 종자 20, 반스케리 약탈자 21 | 용병 정예 석궁병 26, 용병 중보병 27, 용병 기마병 27, 여성 기병 30, 모험가 31, 노련한 히르드만 31, 반스케리 헤르시르 31, 여성 모험가 35, 노련한 울프헤딘 35, 레이븐스턴 귀족 추적자 35, 용병 석궁 명사수 36, 용병 미늘창병 37, 용병 중기병 38 | 흑갑 기사 35, 귀족 여기사 45, 파이어즈베인 광전사 50 | 전설의 모험가 60, 전설의 여모험가 60, 그리폰 검 중장 기병(고유) 40 | |
| 도적 기사 | 레이븐스턴 귀족 길잡이 20, 노련한 맘루크 21 | 레이븐스턴 귀족 추적자 35, 가지 데르비시 36, 죽음바람 사바란 36, 정예 맘루크 36, 제국 필멸의 수호자 36, 도마뱀까마귀 창 용병 36, 그림자 군단 마리누스 36 | 제국 기사 40, 까마귀 창 기사 40, 드'샤르 바람기수 47 | 제국 불멸자 50, 그림자 군단 백인대장 50 | |
| 반란 농민 | 신참 민병 5, 젊은 살레온 종자 10, 레이븐스턴 탈영병 10, 살레온 탈영병 15, 제국 탈영병 15, 파이어즈베인 탈영병 16, 살레온 보병 종자(+) 15, 살레온 사관(+) 20 | 살레온 보병 기사(+) 35, 보안관(+) 30, 추적자(+) 30 | 용병 미늘창병(+) 37, 용병 중기병(+) 38 | 전설의 모험가 60 | |
| 안개산 | 도적 5, 안개산 습격자 10, 안개산 습격대장 20, 안개산 전사 21 | 안개산 주술사 36, 검은돌 부족 주술사(고유) 36 | 곰발톱 광전사 45 | 울프보드 근위병 50, 곰이빨 부족 전사(고유) 50, 백랑 부족 족장(고유) 54 | 난민, 레이븐스턴 귀족 시녀 |
| 뱀 교단 | 뱀 교단 신도 1, 뱀 교단 무장병 10, 코브라 전사 20, 고대 제국 강시 20 | 뱀 교단 견습 여사제 31, 고대 제국 보병 35, 멜리틴 타락 귀족 40 | 아나콘다 중장보병(고유) 45, 아나콘다 기사 55, 뱀 여사제 60 | 독사선봉대 60, 아지 다하카의 여사제 60, 아나콘다 폭군 기사(고유) 55 | 농부, 바쿠스 시녀 |
| 자투 | 자투 기병 20 | 자투 습격자 30, 자투 창기병 35, 자투 전투기수 40 | 자투 전쟁군주 50, 샤하루 호위기병(고유) 40 | K'유다의 카자하 50, 줄카의 냉혹한 기수 40, 전설의 모험가 60 | 난민, 놀도르 사냥꾼(놀도르 병종) |
| 메텐하임 이탈자 | 메텐하임 모험가(+) 15 | 메텐하임 정규쇠뇌병(+) 30, 정규보병(+) 30, 중장쇠뇌병 35, 대검병 36, 슈피스크네히트 36 | 메텐하임 하우프트만 45 | 메텐하임 결사대 55 | |
| 베카비아 | 크랄 근위대 20, 장원주(고유) 15, 베카비아 종자(고유) 20 | 크롬 근위대 30, 베카비아 파수병 31, 베카비아 친위 기병 31 | 베카비아 기사 36, 베카비아 비거세병 40 | 베카비아 혈서약 근위대 47 | |
| 바클레이 | 바클레이 모험가 15 | 귀족 보병 31, 발레스트라 31, 바클레이 산병(고유) 30, 아르케뷔지에 36, 흑갑 기사 35 | 제국 랑시에 45, 왕실 보병(고유) 45 | 바클레이 정복자 55 | |
| 멜리틴 | 멜리틴 귀족(고유) 15, 외인 경기병(고유) 20, 헤룰리인(고유) 20, 경보병(고유) 20, 기수(고유) 25, 바랑기아인(고유) 25 | 궁병 30, 보병 30, 무장귀족(고유) 30, 창기병 35, 중장 궁기병 35, 외인 중기병(고유) 40, 외인 궁기병(고유) 40 | 멜리틴 기사(고유) 40, 근위 궁병(고유) 40, 굉음의 카타프락토이 45, 황실 근위병 47 | 멜리틴 친위대(고유) 50 | |
| 이단심문단 | 수도사(+) 18, 용병 정예 석궁병 26, 용병 기마병 27, 성직자 28 | 용병 석궁 명사수 36, 용병 중기병 38, 전쟁사제 38 | 전투수사 40 | 이단심문관 45 | |
| 이단자 | 이단 하수인 15, 예언자 수련생 15, 타락한 자 20, 이단 고위사제 20, 타락한 보병 25 | 타락한 숙련병 30, 이단 숭배자 30, 예언자의 측근 30, 이단 마그누스 35, 타락한 정예 전사 35, 살레온 보병 기사 35 | 피의 서약자 40, 피의 인도자 40, 이단 소환사 55 | 사령 기사 60, 불사의 악마 60, 파멸 인도자 60, 이단 흑기사(고유) 55 | 농부, 살레온 귀족 시녀, 여예언자·포식자 아이그림(영웅 역할 병종, DFES X7) |

비거나 약한 칸: 반란 농민은 최상위가 없어 민병·탈영병 승급 줄기의 보안관·추적자(상위), 용병 미늘창병·용병 중기병(최상위)을 더했다(사용자 결정 Q18). 싱갈·자투·메텐하임 이탈자·바클레이는 일반이 1~2개뿐이다.

## 출처

- Prophesy of Pendor 3.9.5 (Steam Workshop 875202420): https://steamcommunity.com/sharedfiles/filedetails/?id=875202420 — 설치본 `troops.txt`·`party_templates.txt`·`item_kinds1.txt`·`scripts.txt`·`conversation.txt`(2026-12-08, `build\sai5` 설치 상태)
- DFES 세력·영웅·가신 자료: `tools/wbmerge/dfes_data.py`, `docs/dfes/DFES_00_REVIEW.md`·`DFES_01_DESIGN.md`·`DFES_DECISIONS.md`·`DFES_05_RECHECK.md`
- 외교 새 영웅: `docs/dpl/README.md`
- 기사단 계급: `docs/oso/OSO_00_SOURCE_AUDIT.md` 3-4절, 설치본 `get_rank_from_rank_points`·`change_rank_points_with_order`(역컴파일 `tools/wbmerge/decompile.py`)
