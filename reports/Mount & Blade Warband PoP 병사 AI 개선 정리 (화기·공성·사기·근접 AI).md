# Mount & Blade Warband PoP 병사 AI 개선 정리 (화기·공성·사기·근접 AI)

Dec 07, 2026 · @claude

Prophesy of Pendor Complete에 더할 병사 AI 개선을 고르려고 Warband용 AI 모드·공개 코드(OSP) 20여 개를 기능 단위로 견줬다. 지금 빌드에 이미 있는 것과 겹치는 것을 빼면 반영 후보는 8개이고, 그 가운데 **총병이 총을 버리고 근접 무기로 바꾸는 문제 막기**(WSE2 연산 하나로 됨)와 **공성탑 밀기 개선**, **사기·패주 개선**이 작고 효과가 분명하다. 모드의 코드를 옮기지 않고 기능을 이 저장소의 생성기로 새로 쓴다는 전제다.

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 빌드 | Mount & Blade: Warband 1.174 (Steam) |
| 로더·프레임워크 | WSE2 x64(이 저장소가 쓰는 판), Prophesy of Pendor 3.9.5 ([Workshop 875202420](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)), 통합 모듈 설치본 `build\fin38` |
| 필요 런타임 | WSE2(새 연산 `agent_ai_set_can_weapon_switch` 등은 WSE2 전용) |
| 조사한 모드 수 | 넥서스 7개, 스팀 토론 1개, TaleWorlds `Open Source Code and Kits` 게시판 글 321개 가운데 전투 관련 29개를 첫 글까지 읽음 |
| 기준일 | 2026-12-07 |

다운로드는 넥서스의 전체 다운로드 수(2026-12-07)다. 포럼 OSP 글은 다운로드 수가 없어 `—`로 적었다. 이 문서의 모드는 대부분 Native 1.143~1.168 기준이고 PoP 위에서 바로 돌릴 수 있는 것은 없다. '호환'은 "기능을 WSE2 + PoP 3.9.5 위에서 새로 쓸 수 있는가"로 판정했다.

## 1. 지금 빌드에 이미 있는 것

| 출처 | 전투 AI |
| --- | --- |
| PoP 3.9.5 | 대형·전투 AI(Motomataru 계열 스크립트 `formation_*`·`battlegroup_*`·`team_field_*_tactics`, 판 미확인), 원본 모드 설정의 진형 켜기·패주 끄기·기마 궁수 AI 강화·증원 횟수, Native 공성 AI(공성탑 밀기 `cf_siege_assign_men_to_belfry`, 수비 궁병 자리 `siege_move_archers_to_archer_positions`), 사기(`apply_effect_of_other_people_on_courage_scores`, `formation_decide_run_away_or_not`) |
| Pendor Enhanced 1.0 | 웅크리기·창 버티기, WFAS 고급 대형, 공성 수비대 돌격 금지, 동적 재배치·재무장 |
| Immersive Pendor 0.45b | 화기 아이템·리소스, 전투 계획(배치 I~III) |
| pandol 이식(기본 꺼짐) | 보병 사격 AI(`pf_shooter_ai`), 창기병·방패 AI, AI 무기 교체, NPC 무기 2세트 |
| 전장 지휘(자체) | 일제 사격(플레이어 대형, 수동·발사·자동 근사), 배치 단계, 줄 붙잡기 |

화기 쓰임: 아이템 2,835개 가운데 권총 6·머스킷 9·탄환 2, 처음부터 총을 든 병종은 6개(바클레이 공병·척후병, 성검 기사, NPC 3). 총병은 주로 플레이어가 병종 공방·장비 개선 상점으로 만든다.

## 2. 화기·원거리 AI

| 모드 | 버전 | 다운로드 | 내용 |
| --- | --- | --- | --- |
| [PoP 3.9.5 토론: CKO arquebusier not firing](https://steamcommunity.com/workshop/filedetails/discussion/875202420/2826511721279668411) | 2020-03-16 | — | (문제 보고) 개인 기사단 총병이 한두 발 쏘고 방패·한손무기로 바꿔 끝까지 근접전을 함. 활·쇠뇌도 같음. 원인은 PoP 초판의 '둔기 선호' 명령이 끝까지 남던 결함으로 3.9.5 핫픽스에서 고쳤다는 답(커뮤니티 의견) |
| [Pre-Battle Orders and Deployment (PBOD)](https://www.nexusmods.com/mbwarband/mods/2340) | 0.963beta (2012-08-14) | 1.1만 | 무기 종류·방패 사용·원거리 병사의 근접 여부 명령, 산개(skirmish)·일제 사격·창 버티기·파비스, AI가 이 특수 명령을 쓰는 옵션(명령마다 켜고 끔), 창기병·기마 궁수·창병 무기 사용 수정. 소스 키트는 [별도 페이지](https://www.nexusmods.com/mountandblade/mods/2325)(수정·재배포 허락 필요) |
| [OSP: Order: Volley Fire!](https://forums.taleworlds.com/index.php?threads/161079/) (Caba`drin) | 2011-03-06 | — | 플레이어 궁병·쇠뇌병의 일제 사격(궁 3초·쇠뇌 5초 간격). 원리는 AI와 총에도 쓸 수 있다고 작성자가 적음 |
| [OSP: Form Musket Square](https://forums.taleworlds.com/index.php?threads/331570/) | 2015-05-06 | — | 키 하나로 보병을 속 빈 방진(최대 3열)으로. 병사마다 자리를 계산해 지정 목적지로 보냄 |
| [OSP: Auto-fire, 2026 edition](https://forums.taleworlds.com/index.php?threads/469891/) | 2026-03-17 | — | 총·쇠뇌 연사(조준을 오래 하면 AI도 연사), 탄을 씀 |
| [OSP: Agent Take Ammo Script](https://forums.taleworlds.com/index.php?threads/226768/) | 2012-04-24 | — | 병사의 탄 수를 읽고 빼는 스크립트(연사용) |
| [OSP: AI deploy pavise shields](https://forums.taleworlds.com/index.php?threads/447902/) | 2021-11-04 | — | AI가 쏠 때 파비스를 세우고 움직이면 거둠(소품 생성) |

## 3. 공성 AI

| 모드 | 버전 | 다운로드 | 내용 |
| --- | --- | --- | --- |
| [OSP: Improved Siege Tower mechanics](https://forums.taleworlds.com/index.php?threads/289532/) (Somebody) | 2013-10-30 | — | 공성탑을 미는 인원을 늘리고 방패 든 병사를 먼저 고름, 탄이 떨어진 궁병도 밂, 다친 병사는 물러나고 성한 병사로 교대, 플레이어도 힘에 비례해 밂. Native 공성 스크립트를 바꿔 끼우는 방식 |
| [Diplomacy 4.litdum](https://www.nexusmods.com/mbwarband/mods/6120) | 1.7 (2023-03-01) | 2.5만 | 새 공성 AI: 공격측 궁병이 수비 세력과 위치를 보고 땅에서 쏠지 성벽으로 갈지 정함, 수비 궁병 강화와 불화살, 새 공성탑. 통합 모드라 소스 비공개(설명만 참고) |
| [1257 AD - Enhanced Edition](https://www.nexusmods.com/mbwarband/mods/6251) | 2024-01-24 | 미확인 | 공격측 궁병이 원거리 무기를 안 쓰던 문제 수정, 수비 중 플레이어(영주·원수·왕)가 궁병을 처음 자리로 보내는 명령, 기마 궁수 AI. 통합 모드(설명만 참고) |
| [OSP: Village Raids & Sieges—Allow Player Party Actions](https://forums.taleworlds.com/index.php?threads/148290/) | 2010-12-08 | — | 공성·약탈 중 플레이어 행동(전략 지도). 병사 AI가 아님 |
| [Siege Ladder Improvements](https://forums.taleworlds.com/index.php/topic,210501.msg5012633.html), [L'aigle siege scene fix](https://www.nexusmods.com/mbwarband/mods/6096) | 미확인, 2016-05-24 | 미확인 | 사다리 수·AI 메시를 고친 **장면** 수정. AI 코드가 아니고 장면 파일을 바꿔야 함 |

## 4. 들판 전투·사기·근접 AI

| 모드 | 버전 | 다운로드 | 내용 |
| --- | --- | --- | --- |
| [Formations and AI (Motomataru)](https://www.nexusmods.com/mountandblade/mods/3784) | v5 (2016-02-22, 페이지 갱신 2019-02-23) | 미확인 | 대형(열·쐐기·방진)과 Native AI를 대신하는 전투 AI. PoP에 이 계열이 이미 들어 있음(판 미확인) |
| [Diplomacy 4.litdum](https://www.nexusmods.com/mbwarband/mods/6120) | 1.7 | 2.5만 | Motomataru 키트를 고친 전투 AI(궁병·회전 결함 수정, 궁병 앞의 방패벽 보병이 밀집·방어), AI 창벽(spearwall), AI 웅크리기 |
| [OSP: Overhauled Morale and Routing](https://forums.taleworlds.com/index.php?threads/320256/) | 2014-12-13 | — | `apply_effect_of_other_people_on_courage_scores`의 이중 `try_for_agents`(400대400에서 3초마다 16만 번)를 없애고, 전장 전체의 적 수와 아군 사상자 비율로 사기를 정함. 끊김도 줄인다고 함 |
| [OSP: Battle Morale code](https://forums.taleworlds.com/index.php?threads/38237/) | 2008-06-04 | — | 초기 사기 체계(위 것의 앞 세대) |
| [Doghotel's Brainy Bots](https://www.nexusmods.com/mbwarband/mods/6033) | 2021-11-16 | 8.8천 | 근접 AI: 발차기, 막기 확률(숙련에 따라 70~90%, 설정), 페인트, 공격 멈춤, 공격 간격 없앰, 발차기 피하기 |
| [OSP: Hardcore fighting AI](https://forums.taleworlds.com/index.php?threads/374608/) | 2018-02-20 | — | 병종별 수준으로 막기·페인트·자리 잡기·반격(일부 동작은 별도 애니메이션 필요) |
| [OSP: AI Shield Bash based on shield skill](https://forums.taleworlds.com/index.php?threads/354406/), [OSP: AI Kicking!](https://forums.taleworlds.com/index.php?threads/349959/), [ULTIMATE COMBAT OSP](https://forums.taleworlds.com/index.php?threads/353860/) | 2016 | — | 방패 기술에 비례한 AI 방패 밀치기, 막거나 막혔을 때 AI 발차기. 작성자 스스로 "AI의 밀치기·발차기 남발"을 고친 판을 따로 둠 |
| [OSP: Spear Bracing Kit](https://forums.taleworlds.com/index.php?threads/61051/), [Shield Bash (xenoargh)](https://forums.taleworlds.com/index.php?threads/134163/) | 2009, 2010 | — | 창 버티기·방패 밀치기의 옛 키트(Enhanced에 비슷한 것이 있음) |
| [OSP: Lancers: Use the right weapon!](https://forums.taleworlds.com/index.php?threads/128605/) | 2010-08-04 | — | 말 위에선 창, 말을 잃으면 곧바로 보조 무기 |
| [OSP: AI Improvise Stick Weapon](https://forums.taleworlds.com/index.php?threads/349722/) | 2016-04-23 | — | 무기가 없는 AI에게 막대기 |

## 5. 반영안 (직접 분류)

판정: **후보** = 넣을 만함(순위), **보류** = 먼저 정할 것이 있음, **제외** = 넣지 않음. '방법'은 WSE2 연산 헤더(`tools/wbmerge/third_party/wreck/header_operations.py`)와 설치본 스크립트 이름으로 본 추정이고 게임에서는 아직 확인하지 않았다.

### 5-1. 후보

사용자 결정(2026-12-07, `docs/sai/SAI_01_PROGRESS.md` 3절): 후보 8개를 **모두** 다음 구현 범위에 넣고, **아군·적군 양쪽**에 적용하며, 기능마다 설정 화면에서 끌 수 있되 **기본 켬**, pandol `보병 사격 AI`·`AI 무기 교체`와 겹치면 **새 AI 우선**.

| 순위 | 기능 | 참고 | 방법(추정) | 크기 | 겹치는 곳 |
| --- | --- | --- | --- | --- | --- |
| 1 | **원거리 병사가 근접 무기로 바꾸지 않게** — 탄이 남아 있고 가장 가까운 적이 정한 거리(예: 6 m) 밖이면 총·활·쇠뇌를 든 채로 둠. 적이 붙으면 풀어 근접 무기로 | PoP 3.9.5 토론, PBOD '원거리 병사 근접 금지' | 0.5~1초 트리거에서 `agent_ai_set_can_weapon_switch`(3343, WSE2)를 켜고 끔. 탄은 `agent_get_ammo`, 거리는 `agent_ai_get_cached_enemy` | 작음 | pandol `AI 무기 교체`(켜 있으면 서로 바꿈), PoP 둔기 명령 |
| 2 | **공성탑 밀기 개선** — 미는 인원 늘림, 방패 든 병사 먼저, 탄 떨어진 궁병도, 다친 병사 교대 | OSP Improved Siege Tower | 원본 `cf_siege_assign_men_to_belfry`를 새로 씀(공성탑 템플릿 `castle_attack_walls_belfry`) | 작음~중간 | 없음 |
| 3 | **사기·패주 개선** — 전장 전체의 병력·사상자 비율로 사기, 이중 반복 제거로 부하 줄임 | OSP Overhauled Morale | 원본 `apply_effect_of_other_people_on_courage_scores` 본문을 바꿈. PoP `formation_decide_run_away_or_not`·패주 끄기 설정은 그대로 따름 | 중간 | PoP 패주 끄기 설정, 전장 지휘 대역(대역은 빼야 함) |
| 4 | **총병·궁병 거리 유지(산개)** — 적 보병이 가까워지면 몇 걸음 물러나 쏘고, 장전 중엔 뒤로 | PBOD skirmish, Motomataru 궁병 목표 | 0.5초 트리거에서 원거리 병사에 `agent_set_scripted_destination`(공격 허용)으로 뒤쪽 자리. 전장 지휘가 붙잡은 대형·배치 중은 건드리지 않음 | 중간 | pandol `보병 사격 AI`(지정 목적지를 지움), 전장 지휘 줄 붙잡기(슬롯 1210~1212) |
| 5 | **AI 편 일제 사격·열 교대 사격** — AI 대형의 총병이 사격 중지·발사를 되풀이, 앞줄이 쏘고 뒤로 | PBOD AI volley, Caba`drin Volley Fire, 전장 지휘 일제 사격 | 전장 지휘의 `rtc_volley_tick`과 같은 `mordr_hold_fire`·`mordr_fire_at_will` 되풀이를 AI 팀 대형에. 열 교대는 지정 목적지로 앞뒤 자리 바꿈 | 중간~큼 | 전장 지휘 일제 사격(플레이어 대형) |
| 6 | **공성 궁병 판단** — 공격측 궁병은 성벽 위 수비가 강하면 땅에서 엄호, 약하면 오름. 수비측 궁병은 자리를 비우면 원래 궁병 자리로 되돌림 | Diplomacy 4.litdum(설명), 1257 AD | 공격측: 궁병 대형의 지정 목적지를 성벽 앞 사거리 안으로. 수비측: 원본 `siege_move_archers_to_archer_positions`를 주기적으로 다시 부름 | 중간 | Enhanced '공성 수비대 돌격 금지' |
| 7 | **AI 창벽·방패벽** — 기병이 다가오면 창병 대형이 밀집·창 버티기, 화살이 오면 방패병이 밀집·막기 | Diplomacy 4.litdum, PBOD AI spear brace | AI 팀 대형에 `mordr_stand_closer`와 Enhanced의 창 버티기(먼저 AI가 쓸 수 있는지 확인) | 중간 | Enhanced 창 버티기, PoP 대형 재배치(5초마다) |
| 8 | **근접 AI 강화** — 숙련에 따른 막기 확률, 페인트, 가끔 발차기·방패 밀치기(남발 막는 대기 시간) | Brainy Bots, Hardcore fighting AI, OSP AI Kicking·Shield Bash | `agent_set_defend_action`·`agent_set_attack_action`·발차기 동작을 근접 중인 병사에 확률로 | 중간 | pandol 창기병·방패 AI |

### 5-2. 보류

| 기능 | 까닭 |
| --- | --- |
| 총병 방진(Form Musket Square) | 처음부터 총을 든 병종이 6개뿐이라 효과가 작다. 4·5번을 넣은 뒤에 본다 |
| AI 파비스 | PoP에 파비스 아이템 5개(`itm_tab_shield_pavise_a`~`d`, `itm_spak_pavise_1`)가 있으나 든 병종·소품 메시를 아직 보지 않았다 |
| 전투 중 탄 보급(보급 마차 근처에서 보충 등) | 밸런스가 크게 바뀐다. 사용자 결정 필요 |
| 사다리 쏠림 분산 | 사다리 수는 장면 문제이고 AI로 나눌 연산을 찾지 못했다(미확인) |

### 5-3. 제외

| 기능 | 까닭 |
| --- | --- |
| 연사(Auto-fire), 막대기 즉석 무기 | PoP 세계관·장비 체계와 맞지 않는다 |
| 장면 수정(Siege Ladder Improvements, L'aigle 장면) | 장면 파일 재배포가 필요하고 PoP 장면과 다르다 |
| BattlesMod | 멀티플레이 전용 |
| 창기병 무기 선택, 말 잃은 기병의 무기 전환 | pandol `창기병·방패 AI`, `AI 무기 교체`와 겹친다 |
| Motomataru 대형 AI 교체 | PoP에 이미 같은 계열이 있고, 교체하면 PoP 대형·전장 지휘 줄 붙잡기 조사(`games` 문서 5절)를 다시 해야 한다 |

## 반영 시 참고

- **라이선스**: PBOD·Motomataru 넥서스 페이지는 수정·자산 사용에 허락이 필요하다고 적혀 있다. OSP 글은 출처 표시 조건으로 자유 사용이다. 어느 쪽이든 코드를 옮기지 않고 기능을 이 저장소 생성기로 새로 쓰며, 문서에 참고 출처를 적는다. Diplomacy 4.litdum·1257 AD는 소스를 보지 않고 설명만 참고했다.
- **겹치는 AI**: 새 AI는 ① 전장 지휘가 붙잡은 대형·배치 중인 병사(슬롯 1210~1212, 배치 상태)를 건드리지 않고 ② pandol `보병 사격 AI`·`AI 무기 교체`가 켜져 있을 때의 우선을 정하고 ③ PoP가 5초마다 대형 0~2를 다시 세우는 것(`games` 문서 5절)과 부딪히지 않아야 한다.
- **부하**: pandol `AI 무기 교체`는 제작자가 CPU 부하·튕김을 경고했다. 새 트리거는 0.5초 이상 간격, 원거리·근접 병사만 훑기, 큰 전투(전투 규모 1000 이상)에서 측정한다.
- **세이브 호환**: 설정 변수는 채움 칸에, 슬롯은 `SLOT_RESERVED`에 등록한다(`HANDOFF.md` 8절). 원본 스크립트를 바꾸는 2·3·6번은 `expect`로 원본이 바뀌지 않았는지 확인한다.
- **확인할 것**: 설치본에 PoP 3.9.5 핫픽스(둔기 명령 결함 수정)가 들어 있는지(게임 확인), Enhanced 창 버티기를 AI가 쓰는지, 공성탑 장면이 몇 곳인지.
- **싱글 전용**: 모두 싱글 플레이 전투 템플릿에만 넣는다.

## 출처

- PoP 3.9.5 Steam Workshop: https://steamcommunity.com/sharedfiles/filedetails/?id=875202420
- PoP 토론 'CKO arquebusier not firing': https://steamcommunity.com/workshop/filedetails/discussion/875202420/2826511721279668411
- Pre-Battle Orders and Deployment: https://www.nexusmods.com/mbwarband/mods/2340 , 키트 https://www.nexusmods.com/mountandblade/mods/2325
- Formations and AI (Motomataru): https://www.nexusmods.com/mountandblade/mods/3784
- Diplomacy 4.litdum: https://www.nexusmods.com/mbwarband/mods/6120
- 1257 AD - Enhanced Edition: https://www.nexusmods.com/mbwarband/mods/6251
- Doghotel's Brainy Bots: https://www.nexusmods.com/mbwarband/mods/6033
- (Fix) L'aigle siege scene: https://www.nexusmods.com/mbwarband/mods/6096
- Siege Ladder Improvements: https://forums.taleworlds.com/index.php/topic,210501.msg5012633.html
- TaleWorlds 'Open Source Code and Kits' 게시판의 글 161079, 331570, 469891, 226768, 447902, 289532, 148290, 320256, 38237, 374608, 354406, 349959, 353860, 61051, 134163, 128605, 349722 (주소는 각 표의 링크)
- 이 저장소: `HANDOFF.md`, `docs/FEATURES.md` 4·15절, `games/mount-blade-warband.md` 5절, `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md`, `docs/sai/SAI_00_START.md`
