# 병사 AI 개선(SAI) — 시작

Dec 07, 2026 · @claude

Prophesy of Pendor Complete(통합 모듈)에 더할 병사 AI 개선(화기, 공성전, 그 밖의 전투 AI)을 고르기 위한 작업의 시작 기록이다. 지금 빌드에 이미 들어 있는 전투 AI를 먼저 정리하고, 인터넷에서 Warband용 AI 개선 모드를 찾아 기능별로 견준 뒤, 반영할 것을 추려 문서로 낸다. 구현은 이번 범위가 아니다.

## 1. 요청과 범위

| 항목 | 내용 |
| --- | --- |
| 요청(2026-12-07) | 1) 인계·작업·문제 해결 문서 확인 2) PoP Complete에 더할 병사 AI 개선(화승총 등 화기, 공성전, 그 밖) — 인터넷 검색, 각 모드 기능 검토와 반영 내용 추리기, 의문점은 질문 뒤 진행, 시작·진행·완결 문서 작성 |
| 작업 유형 | 모드 조사(목록 정리) + 반영안 정리(`CLAUDE.md` 4장. 필수 단계 0·1·2·3·7·8, 4~6 생략: 설치·구성 변경 없음) |
| 산출물 | 이 폴더의 `SAI_00_START.md`(시작), `SAI_01_PROGRESS.md`(진행 기록), `SAI_03_COMPLETE.md`(완결)와 정리 문서 `reports/Mount & Blade Warband PoP 병사 AI 개선 정리 (화기·공성·사기·근접 AI).md`(모드별 기능 검토와 반영안, `CLAUDE.md` 5-1 파일명) |
| 범위 밖 | 생성기 작성, 빌드, 설치, 게임 확인. 반영안에서 사용자가 고른 것은 다음 작업으로 구현한다 |
| 플레이 형태 | 싱글 플레이 전용(3-1 해당 없음) |
| 저장소 규칙 | 모드 제작자의 파일은 받지도 커밋하지도 않는다. 기능은 설명·공개 소스(OSP, 공개 저장소)로만 검토하고, 반영은 이 저장소의 생성기로 새로 쓴다(지금까지의 RTC·DPL과 같은 방식) |

## 2. 기준점

`Warband 1.174 (Steam) + WSE2 x64 + Prophesy of Pendor 3.9.5 (Workshop 875202420), 설치본 build\fin38, 기준일 2026-12-07` (`HANDOFF.md` 1절)

## 3. 지금 빌드에 있는 전투 AI (2026-12-07 설치본에서 확인)

설치본 `scripts.txt`의 스크립트 이름과 빠른 문자열, `FEATURES.md`, 설치 정리 문서로 확인했다.

| 출처 | 들어 있는 것 | 근거 |
| --- | --- | --- |
| PoP 3.9.5 원본 | 대형·전투 AI(스크립트 `formation_*`, `battlegroup_*`, `team_field_ranged_tactics`·`team_field_melee_tactics`, `field_tactics`, `formation_decide_run_away_or_not` 등. Motomataru 계열 이름, 판은 미확인), 원본 모드 설정의 `진형 활성화`·`전장 패주 비활성화`·기마 궁수 AI 강화·증원 횟수(일반·공성), 원본 공성 AI(`siege_init_ai_and_belfry`, 공성탑 이동, `siege_move_archers_to_archer_positions`), 수비대 출격(`castle_attack_walls_defenders_sally`) | `scripts.txt`, `quick_strings.txt`, `games` 문서 5절(2026-11-24 행) |
| Pendor Enhanced 1.0 | 웅크리기·창 버티기, WFAS 고급 대형, 공성 수비대 돌격 금지, 동적 재배치·재무장 | 설치 정리 문서 53행 |
| Immersive Pendor 0.45b | 화기 아이템과 리소스(`flying_bullet` 텍스처 누락 경고), 전투 계획(배치 I~III) | 설치 정리 문서 91행, `games` 문서 5절 |
| pandol 이식(10단계, 설정 화면에서 켬, 기본 꺼짐) | 보병 사격 AI(`pf_shooter_ai`, 0.3초마다 도보 사수의 지정 목적지 정리), 창기병·방패 AI(`pf_lancer_ai`·`pf_shield_ai`), AI 무기 교체, NPC 무기 2세트, 장비 무게 페널티 | `FEATURES.md` 4절, `features_selected.txt` |
| 이식하지 않은 pandol 전투 기능 | `battle_horn`, `perform_soldier`, `soldier_armament`, `equip_npcs`, `blood_bar` | `features.json`(선택 목록에 없음) |
| 자체 모드 전장 지휘(19단계) | 자유 카메라 명령, 일제 사격(수동·발사·자동 근사), 배치 단계, 줄 붙잡기 | `docs/rtc/` |

화기의 실제 쓰임: 설치본 아이템 2,835개 가운데 권총 6·머스킷 9·탄환 2. 처음부터 총을 든 병종은 3,384개 가운데 6개(`barclay_sapper_adv`, `barclay_Skirmishers`, `Holy_Sword_Knight`, NPC 3명)다. 그 밖에는 플레이어가 병종 공방·장비 개선 상점으로 총을 들릴 때 생긴다. 그래서 화기 AI 개선은 주로 플레이어 쪽 총병 부대에 효과가 난다.

## 4. 조사 계획

1. 인터넷 검색: TaleWorlds 포럼(모드 개발·OSP 게시판), Nexus Mods, ModDB, Steam 창작마당, 공개 저장소에서 Warband 병사 AI 개선 모드를 찾는다. 주제는 화기(장전·사격 대열·일제 사격·사수 거리 유지), 공성(사다리·공성탑·성문·수비대 배치·궁병 자리·출격), 들판 전투(대형 AI, 기병 돌격·재돌격, 방패벽, 패주·사기, 무기 교체, 증원), 개인 전투 AI.
2. 후보마다 링크·판·갱신일·라이선스(OSP 여부)·기능·기준점 호환(WSE2·PoP 3.9.5 위)을 적는다. 넥서스처럼 자동 조회가 막히는 곳은 사용자의 웨일 Claude 확장으로 읽는다(`TROUBLESHOOTING.md` 11절).
3. 지금 빌드에 있는 것(3절)과 겹치는지, 엔진·WSE2 연산으로 새로 쓸 수 있는지, 다른 자체 모드(전장 지휘의 줄 붙잡기·일제 사격, PoP 대형 재배치)와 부딪히는지를 기능 단위로 판정한다.
4. 반영 후보를 순위로 정리하고, 사용자 결정이 필요한 것을 질문으로 모은다.

## 5. 가정

- 반영은 지금까지처럼 컴파일 txt를 패치하는 생성기를 새 빌드 단계로 더하는 방식이다. 모드의 txt·소스를 그대로 붙이지 않는다.
- 새 기능은 설정 화면에서 켜고 끌 수 있게 하고, 세이브 호환(목록 끝에만 더하기, 변수 채움 칸)을 지킨다.
- 이번 작업은 문서만 바꾼다. 게임 폴더·세이브·빌드는 건드리지 않는다.

## 출처

- `HANDOFF.md`(1절 상태, 6절 결정, 7절 남은 일, 8절 주의), `docs/TROUBLESHOOTING.md`, `docs/FEATURES.md` 4·15절, `docs/rtc/README.md` 2-2절, `games/mount-blade-warband.md` 5절
- `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md`
- Prophesy of Pendor 3.9.5 (Steam Workshop): https://steamcommunity.com/sharedfiles/filedetails/?id=875202420
