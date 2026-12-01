# BL 06 — 이식 문서 검수 기록

Dec 01, 2026 · @claude

작성자와 다른 검수자가 저장소 수치와 공식 API 문서를 대조했고, 지적을 다시 확인해 반영했다. 남은 한계는 3절이다.

## 1. 절차

| 단계 | 한 일 |
| --- | --- |
| 조사 | 기능·API 조사 1건, 장비·포팅 조사 1건을 따로 진행(웹·공개 저장소·Steam API) |
| 작성자 재확인 | 장비 종류별 개수(`item_kinds1.txt` 직접 집계), 게임 버전 공지, 창작마당 5개의 갱신일·구독 수, 도구 저장소의 갱신일·라이선스, 참조 어셈블리 버전 |
| 독립 검수 | 수치 전체 대조, API 표본 검사, 구현자 관점의 누락. 판정 REVISE(심각 1, 주요 3, 경미 4) |
| 반영 | 아래 표. 검수가 놓친 하루 처리 순서 오류 1건도 작성자가 찾아 고침 |

## 2. 지적과 처리

| 문서 | 지적 | 확인 | 처리 |
| --- | --- | --- | --- |
| BL_03 6절 | 전투력 한계가 빈칸 | `omcs_ai.py:27` 130·100·80 | 고침 |
| BL_02 4절 | 변환 명성 10~46 | `val_clamp`의 상한은 미만이라 45 | 고침 |
| BL_03 5절 | 이동 함수의 소속 클래스 | `MobileParty`의 멤버임을 공식 문서에서 확인(8개 모두 있음) | 클래스·인자 순서를 적음 |
| BL_02 2절 | 병영 한도가 `oso.json`과 다름 | 의도한 새 값 | 새 설정 이름과 이유를 적음 |
| BL_03 8절 | 영주 임명 인자, 숙소 값, 경험의 '몫' | 공식 문서, `omcs_growth.py`(분담량) | 고침. '몫'은 나눗셈 결과가 아니라 분담량이라 검수의 해석과 다름 |
| BL_02·BL_03 | 군사 지휘 탭의 소유 | — | `BL_03` 10절에 화면 표를 더함 |
| README 4-2절 | (작성자가 찾음) 정산을 하루 처리의 끝에 둠 | `oso_daily`는 정산이 먼저 | 고침 |

2026-12-01에 공식 API 1.4.8 문서에서 있는 것을 확인한 이름: `MobileParty.SetMoveEscortParty`·`SetMoveGoToSettlement`·`SetMoveGoToPoint`·`SetMovePatrolAroundSettlement`·`SetMoveDefendSettlement`·`SetMoveEngageParty`·`SetMoveBesiegeSettlement`·`SetMoveModeHold`, `Clan.CreateCompanionToLordClan`, `HeroCreator.CreateSpecialHero`, `CustomPartyComponent.CreateCustomPartyWithTroopRoster`.

### 2-1. 2026-12-01 재검수 반영

Warband 쪽 재검수(`docs/review/README.md`)와 시설 단계별 건설 시험이 끝난 뒤 문서를 다시 대조했다.

| 문서 | 다른 점 | 확인 | 처리 |
| --- | --- | --- | --- |
| BL_02 3절 | 정지 중 동작이 셋만 적혀 있음 | `oso_scripts.py`, `omcs_cmd.py`·`omcs_army.py`·`omcs_growth.py`·`omcs_gear.py`, A39·A40, 게임 | 3-1절 표 |
| BL_02 2절 | 등급별 효과의 확인값 없음 | 게임 | 표를 더함 |
| BL_05 | 시설 건설 시험 사례가 한 줄 | `oso_build_probe.py`, 게임 | 3-1절 |
| BL_01 6절 | 재검수에서 고친 결함이 없음 | 코드·시험 | 표를 더함 |
| BL_03 4절 | 시설 정지와 유지비 부족의 구분, 숙소 할인 | 코드, 게임 | 고침 |
| README | 소스 구조가 리팩토링 전, 아이콘 규칙·사용자 설정값 없음 | 코드, `osoconfig.json`(읽기만) | 4-3·9·10절, Q7 |

장비(`BL_04`)와 API·도구 버전은 바뀐 근거가 없어 고치지 않았다. 외부 사이트의 수치는 2026-12-01 조사 그대로다.

## 3. 남은 한계

- 게임이 설치돼 있지 않아 실행 확인이 없다. 1.5.7 서명은 S10에서 확인한다.
- Nexus 권한, TaleWorlds 포럼(OSP), ModDB, Warband EULA 원문은 접근이 막혀 미확인이다.
- 포팅 시간은 추정이다. 시험 포팅 4개로 바꾼다.

## 4. 확정

위 한계를 전제로 **BL0(준비)과 BL1(실측)을 시작할 수 있는 상태**로 확정한다. BL2 이후의 설계는 BL1 결과에 따라 고친다. README 8절의 Q1~Q7은 답이 없으면 기본값으로 진행한다.

## 출처

- `docs/bannerlord/README.md`의 출처, `tools/wbmerge/oso_scripts.py`, `omcs_ai.py`, `omcs_growth.py`
