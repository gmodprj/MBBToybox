# 병사 AI 개선(SAI) — 진행

Dec 07, 2026 · @claude

병사 AI 개선 조사의 진행 기록이다. 시작은 `SAI_00_START.md`, 결과는 `reports/Mount & Blade Warband PoP 병사 AI 개선 정리 (화기·공성·사기·근접 AI).md`(이하 '정리 문서'), 완결은 `SAI_03_COMPLETE.md`.

## 1. 진행 상태

| # | 단계 | 상태 | 결과 |
| --- | --- | --- | --- |
| 1 | 인계·작업·문제 해결 문서 확인 | 완료 | `HANDOFF.md`, `docs/TROUBLESHOOTING.md`, `docs/task-workflow.md`, `docs/FEATURES.md` 4·15절, `docs/rtc/README.md` 2-2절을 읽음. 자체 모드 12개, 설치본 `fin38`, 남은 일(외교 게임 확인, 전장 지휘 공성 템플릿 미확인 등) 파악 |
| 2 | 지금 빌드의 전투 AI 파악 | 완료 | `SAI_00_START.md` 3절, 정리 문서 1절 |
| 3 | 시작 문서 | 완료 | `SAI_00_START.md`, 작업 브랜치 `docs/soldier-ai-research`(develop에서) |
| 4 | 인터넷 조사 | 완료 | 2절 |
| 5 | 기능 검토와 반영안 | 완료 | 정리 문서 5절(후보 8, 보류 4, 제외 5) |
| 6 | 의문점 질문 | 완료 | 3절 |
| 7 | 완결 문서 | 완료 | `SAI_03_COMPLETE.md` |

## 2. 조사 기록 (2026-12-07)

| 대상 | 방법 | 얻은 것 |
| --- | --- | --- |
| 설치본 `scripts.txt`·`quick_strings.txt`·`mission_templates.txt` | 이름 훑기 | PoP의 Motomataru 계열 대형 AI, 원본 공성 스크립트(공성탑·수비 궁병), 사기 스크립트 3개, pandol `pf_shooter_ai`·`pf_lancer_ai`·`pf_shield_ai`·무기 세트, 원본 모드 설정 문구(진형·패주·기마 궁수·증원) |
| 설치본 `item_kinds1.txt`·`troops.txt` | 스크립트(`scratchpad\guns.py`) | 권총 6·머스킷 9·탄환 2, 처음부터 총을 든 병종 6개, 파비스 5개 |
| 웹 검색 | WebSearch 11회 | 후보 이름(PBOD, Motomataru, Brainy Bots, Diplomacy 4.litdum, BattlesMod, 1257 AD, 공성 사다리) |
| 넥서스 7쪽 | 사용자 웨일의 Claude 확장(자동 조회 차단 대비, `TROUBLESHOOTING.md` 11절) | 설명·판·갱신일·다운로드·권한 |
| 스팀 PoP 토론 | 같은 확장 | 총병이 총을 버리고 근접전을 하던 보고와 3.9.5 핫픽스 답 |
| TaleWorlds `Open Source Code and Kits` 게시판 | 같은 확장(처음 들어갈 때 사이트의 자동 대기 화면이 5초 뒤 저절로 넘어감). 게시판 글 목록 321개를 같은 사이트 요청으로 모아 전투 관련 29개의 첫 글을 읽음 | 일제 사격, 방진, 연사, 탄 스크립트, 파비스 AI, 공성탑, 사기·패주, 근접 AI, 발차기·방패 밀치기, 창 버티기 |
| WSE 연산 헤더 `tools/wbmerge/third_party/wreck/header_operations.py` | 이름 훑기 | WSE2 전용 `agent_ai_set_can_weapon_switch`(3343), `agent_ai_set_can_fight`(3344), `agent_ai_set_can_aim`(3352), `agent_ai_set_simple_behavior`(3314), `agent_ai_get_cached_enemy`(2671), `agent_set_reload_speed_modifier`(2094) |

알게 된 것(게임 확인 전, 추정 포함):

- 총병 문제의 가장 쉬운 고리는 WSE2 `agent_ai_set_can_weapon_switch`다. 엔진 AI가 무기를 바꾸지 못하게 막았다가 적이 붙으면 푸는 방식이면 PoP 대형·전장 지휘와 부딪히지 않는다(지정 목적지를 쓰지 않음).
- 사기 스크립트 `apply_effect_of_other_people_on_courage_scores`는 OSP 글에 따르면 Native에서 이중 `try_for_agents`라 큰 전투에서 부하가 크다. PoP 판의 본문은 아직 보지 않았다.
- PoP 3.9.5 초판의 '둔기 선호 명령이 끝까지 남는' 결함은 핫픽스로 고쳐졌다는 답이 있다. 설치본이 핫픽스 판인지는 확인하지 않았다.

## 3. 질문과 답

| # | 질문 | 답 | 반영 |
| --- | --- | --- | --- |
| Q1 | 후보 8개 가운데 다음 구현 범위에 넣을 묶음(화기 1·4·5, 공성 2·6, 사기 3, 근접 7·8) | **넷 다** | 후보 8개 모두 구현 범위 |
| Q2 | 어느 편에 적용할까 | **양쪽 모두** | 아군·적군 AI 모두 같은 규칙. 플레이어가 조종하는 몸은 빼고, 전장 지휘 대역은 사기·패주(도주)에서만 뺀다(구현 때 정한 세부) |
| Q3 | 기본값 | **기본 켬** | 기능마다 설정 화면에서 끄는 칸, 저장 값 0 = 켬(기존 세이브에서 새 변수가 0이므로 바로 켜짐, `OSO_DECISIONS` A14와 같은 방식) |
| Q4 | pandol `보병 사격 AI`·`AI 무기 교체`와 겹칠 때 | **새 AI 우선** | 새 화기 AI가 켜져 있으면 두 pandol 기능은 원거리 병사를 건드리지 않게 그 트리거에 조건을 붙임 |

질문은 2026-12-07에 한 번에 네 개를 했다(AskUserQuestion).
