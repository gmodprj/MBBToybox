# BL 03 — OMCS(기사단 군사 지휘) 이식

Dec 01, 2026 · @claude

지휘관 60명, 독립 군대, 명령과 자율 작전, 그룹, 공성, 영주 임명, 성장을 배너로드로 옮기는 설계다. 계급별 수치는 `tools/wbmerge/omcs.json`이 기준이다.

## 1. 계급 (원본 그대로)

| 계급 | 기본 병력 | 증원 한도 | 정예 기본 | 모집 | 급여/주 | 장비 상한 | 시작 레벨 | 본부 등급 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 평기사 | 50 | 100% | 15% | 25,000 | 500 | 3,000 | 28 | 1 |
| 기사대장 | 100 | 100% | 25% | 60,000 | 1,000 | 8,000 | 33 | 2 |
| 고위기사 | 180 | 100% | 35% | 120,000 | 1,800 | 15,000 | 38 | 3 |
| 군단장 | 300 | 100% | 45% | 250,000 | 3,000 | 30,000 | 43 | 4 |
| 총사령관 | 500 | 100% | 57% | 500,000 | 5,000 | 없음 | 48 | 5 |

증원 한도 100%는 기본 병력만큼 더 늘릴 수 있다는 뜻이다(고위기사 180 → 최대 360, 2026-12-01 게임 화면과 같음). 금액에는 `BL_02`의 금액 배율을 곱한다. 군사 본부 등급이 내려가도 이미 있는 지휘관은 남고 새 모집만 막힌다(2026-12-01 게임에서 본부를 1등급으로 낮춘 상태에서 지휘관 4명이 그대로인 것을 확인). 시작 레벨은 배너로드 영웅 레벨 체계가 달라 스킬로 환산한다(2절).

## 2. 지휘관

| 항목 | 설계 |
| --- | --- |
| 생성 | `HeroCreator.CreateSpecialHero(template, settlement, faction, supporterOfClan, age)`. template은 XML로 둔 `ko_commander_template_m/f` |
| 소속 | 플레이어 클랜. 다만 `Companions`에 넣지 않고 자체 명부에 둔다(동료 한도와 무관). 넣지 않아도 파티 리더가 되는지 S3에서 확인 |
| 한도 | 60명(설정). 자체 한도만 쓴다 |
| 상태 | 대기, 군대 지휘, 포로, 부상, 퇴역 처리 중. **Hero 상태에서 매번 다시 계산**하고 저장값은 검증에만 |
| 스킬 | 통솔 → Leadership, 전술 → Tactics, 훈련 → Steward, 길찾기 → Scouting, 공성 → Engineering. Warband 1당 25 |
| 이름 | `TextObject`로 지정, 바꾸기 가능 |
| 사망·노화·결혼·임신·이탈 | 기본 끔(Q4). `CanHeroDieEvent`·`CanMarry` 계열로 막을 수 있는지 S4에서 확인 |
| 포로 | 바닐라 탈출·몸값. 풀려나면 요새로 |
| 부상 회복 | 바닐라가 부대 밖 영웅도 회복시키는지 확인. Warband는 안 돼서 하루 10%를 직접 더했다(B68) |
| 퇴역 | 군대 해산 → 장비 반환 → Hero 비활성(`DisableHeroAction` 계열, 이름은 S10) |

## 3. 군대

- `LordPartyComponent.CreateLordParty(stringId, hero, position, radius, settlement, leader)`. 인원 한도는 `PartySizeLimitModel` 데코레이터에서 우리 명부의 파티만 계급 값으로 바꾼다.
- 편성은 Core의 `Compose`: 정예 = 올림(목표 x 정예%), 기사 = 정예 ÷ 3, 나머지 하사관, 일반은 병과 비율, 없는 병과의 몫은 남은 병과에 비례, 잔여는 비율이 높은 순.
- 병과: 보병·중장보병(티어 4 이상 보병)·기병·궁병·석궁병. `CharacterObject.IsMounted`, `IsRanged`와 무기 종류로 나눈다.
- 병력 이동은 `Transfer(from, to, troop, n)` 하나만 쓴다. 실제로 빠진 수만큼만 더하고 부상 수를 같이 옮긴다.
- 보충: 요새에 들어와 있을 때. 부상병을 주둔군의 건강한 같은 병종과 바꾸고, 주둔군 → 모집 순.
- 무결성(매일·로드·화면): 파티가 없거나 리더가 다르면 군대 없음, 한 파티에 지휘관 둘이면 리더만, 명령 목표가 사라지면 취소. Warband의 파티 번호 재사용 문제는 `StringId`를 쓰므로 없다.

## 4. 예산과 정산

군사 예산은 기사단 자금에서 옮긴다(배정·회수). 주간 정산: 유지비 → 급여, 높은 계급부터. 모자라면 유지비 부족 표시(모집·승급 막기, 보충 중지). 요새 시설의 유지비 정지(`BL_02` 3-1절)는 이것과 **다른 상태**이고 둘 다 검사한다. 급여에는 지휘관 숙소의 할인(등급당 10%)이 먼저 적용된다. 바닐라 파티 임금은 **플레이어 클랜이 내지 않도록** `PartyWageModel.GetTotalWage`에서 우리 군대를 0으로 하고 예산에서 낸다. 이렇게 하면 바닐라 재정 화면에 이중으로 나오지 않는다. 0으로 바꾸는 것이 탈영·사기에 영향을 주는지 확인한다(S5).

## 5. 명령

모두 `MobileParty`의 멤버다(`MobilePartyAi`가 아님). 1.4.8 문서에서 이름과 인자를 확인했다.

| 명령 | API(1.4.8) | 끝나는 조건 |
| --- | --- | --- |
| 플레이어 추종 | `SetMoveEscortParty` | 취소 |
| 장소 이동 | `SetMoveGoToSettlement`/`GoToPoint` | 도착 → 대기 |
| 지역 순찰 | `SetMovePatrolAroundSettlement` | 취소 |
| 영지 방어 | `SetMoveDefendSettlement` | 취소·거점 상실 |
| 적군 공격 | `SetMoveEngageParty` | 목표 소멸·평화 |
| 영지 공략 | `SetMoveBesiegeSettlement` | 함락·평화·해제. **독립 왕국만** |
| 공성전 참여 | 포위 중인 아군 진영으로 이동 후 합류 | 포위 종료 |
| 합류 | `SetMoveEscortParty`(아군) | 도착·취소 |
| 복귀·보충·대기·해산·긴급 후퇴 | `SetMoveGoToSettlement`, `SetMoveModeHold` | Warband와 같음 |

- 이동 함수에는 `MobileParty.NavigationType`과 항구 여부 인자가 붙는다 [A]. 육상 값과 `false`로 고정한다. 인자 순서가 함수마다 다르다: `SetMoveGoToSettlement(settlement, navigationType, isTargetingThePort)`, `SetMoveDefendSettlement(settlement, isTargetingPort, navigationType)`.
- 명령을 내리면 `Ai.SetDoNotMakeNewDecisions(true)`, 끝나면 false. 저장·로드 뒤 다시 건다.
- 우선순위: 긴급 후퇴 → 직접 명령 → 그룹 명령 → 자율 → 대기.
- 명령 검사는 한 곳(`OrderCheck`)에서 하고 화면·그룹·회의가 모두 이것을 쓴다(K9).

## 6. 자율 작전

`AiHourlyTickEvent(MobileParty, PartyThinkParams)`에서 우리 군대면 바닐라 점수를 지우고 Core 점수로 바꾼다. 점수 = 우선순위 가중치 x 성향 배율 x 전투력 비 ÷ (거리 + 5), 전술 스킬 보정. 적 전투력 한계는 공격 130%·균형 100%·방어 80%(`omcs_ai.py`의 `ai_r1~r3`, 설정 10~500%). 손실 허용·자동 후퇴·한계 거리(요새에서 너무 멀면 돌아옴)도 그대로.

적 표는 Warband에서 120개로 잘랐다. 배너로드는 `MobileParty.FindFirstLocator` 계열로 **군대 둘레만** 찾으므로 자르지 않는다. 파티 등록 순서에 따라 가까운 적이 빠질 수 있다는 2026-12-01 검수 지적도 이 방식에서는 생기지 않는다.

## 7. 그룹·공성·외교

- 그룹: 최대 12개, 군대는 한 그룹에만. 자체 데이터 + Escort. 바닐라 `Army`는 Kingdom·응집도·영향력이 필요하므로 쓰지 않는다.
- 집결: 모두 도착 또는 48시간. 지도자를 잃으면 남은 군대 중 가장 높은 계급.
- 공성: 단독 공략은 병력·전투력이 수비의 150% 이상일 때. 그룹이면 합산. `SiegeEventManager.StartSiegeEvent`를 직접 부르지 않고 이동 명령으로 시작시킨다. 봉신·무소속에서의 동작은 S7.
- 함락지는 바닐라 왕국 결정에 맡긴다. 플레이어 혼자인 왕국이면 플레이어에게 온다.
- 국가 상태: 독립 왕국(플레이어 클랜이 왕가), 봉신, 용병, 무소속. 바뀌면 명령을 다시 검사한다. 파티 세력은 클랜을 따르므로 직접 바꾸지 않는다(Warband와 다름).

## 8. 영주와 성장

| 항목 | 설계 |
| --- | --- |
| 임명 | 독립 왕국에서만. `Clan.CreateCompanionToLordClan(Hero hero, Settlement settlement, TextObject clanName, int newClanIconId)`. 지휘관은 새 클랜의 수장이 되고 영지 하나를 받는다 |
| 임명 뒤 | 바닐라 영주로 움직인다. 명령이 있으면 5절이 우선. 명부에는 남되 유지비는 내지 않는다 |
| 해임 | 되돌리는 공식 경로를 찾지 못했다. **S8이 실패하면 해임을 없애고** 임명 확인에 '되돌릴 수 없음'을 적는다 |
| 배신·이탈 | 바닐라 규칙을 따른다. Warband는 막았지만 새 클랜은 엔진의 투표·망명 대상이다. 막을 수 있는지 S8에서 확인 |
| 충성도 | 시작 60, 원인별 누계. 승리 +2, 공성 +5, 급여 +1/-5, 장비 +3, 영지 +10, 승급 +8, 강등 -15, 해산 -5, 실패 -3, 방치 30일 -1, 숙소 등급당 매주 +1 |
| 승급 조건 | 복무 30/60/90/120일, 승리 5/12/25/40, 경험 500/1,500/4,000/9,000, 충성도 50/60/70/80, 공성 0/0/1/3, 본부 등급, 차액 |
| 경험 | `MapEventEnded`에서 (줄어든 적 전투력 중 이 군대의 분담량) ÷ 100, 패배·중단은 25%, 숙소 등급당 +10%. 분담량 = 줄어든 적 전투력 x 이 군대 전투력 ÷ 우리 편 전체 전투력. 승리는 최소 1 |
| 장비 | 11칸. 계급 상한 이하만, 구입(예산) 또는 지급(소지품·창고) |

정산은 전투마다 한 번. Warband에서는 플레이어 전투 뒤 엔진이 빈 전투를 한 번 더 불러 이중 정산이 났다(P33). `MapEvent`를 키로 중복을 막는다.

## 9. 완료 기준

1. 지휘관 60명을 모집하고 61번째는 거부된다. 저장·재시작 뒤 이름·스킬·장비가 같다.
2. 계급 5종의 군대를 만들고 편성·보충·축소·해산 앞뒤로 총원이 같다.
3. 주간 정산의 유지비·급여가 Core 계산과 같고 바닐라 재정에 겹쳐 나오지 않는다.
4. 명령 12종의 시작·끝·취소·거부 사유.
5. 포로·부상·전멸·해산 뒤 상태가 맞고 다시 편성할 수 있다.
6. 동결(요새 상실)과 해제.
7. 자율: 요새 근처의 적을 치고, 강한 적을 피하고, 한계 거리에서 돌아온다(쫓아오는 적으로).
8. 그룹 집결·공략·지도자 상실·해산.
9. 단독 공략·참여·함락 뒤 처리. 국가 상태 네 가지.
10. 영주 임명·영지·(가능하면) 해임.
11. 충성도·경험·승급·강등·자동 승급이 원인별 누계와 맞음, 전투마다 한 번만.
12. 60부대 60일: 예외 0, 무결성 오류 0, 하루 처리 시간이 늘지 않음.

## 10. 화면

본부(`BL_02` 7절)의 `군사 지휘` 탭이 진입점이고, 지도에서는 캠프 메뉴로도 연다(이때는 조회·명령·그룹만).

| 화면 | 내용 | ViewModel |
| --- | --- | --- |
| 지휘관 | 목록(검색·계급·상태·정렬), 상세(초상·능력·버튼), 모집(계급·이름·성별·다시 뽑기·편성) | `CommanderListVM`, `CommanderVM`, `RecruitVM` |
| 계급·충성도 | 조건 충족 표시, 승급·강등·자동 승급, 원인별 누계 | `CommanderVM`의 탭 |
| 장비 | 칸 11개, 후보 목록, 구입·지급, 평가 | `GearVM` |
| 군대 | 목록·상세·편성 미리보기·보충·해산 | `ArmyListVM`, `ArmyVM`, `ComposeVM` |
| 명령·자율 | 명령 12종, 목표 고르기(거리순), 성향·손실 허용·자동 후퇴 | `OrderVM`, `StanceVM` |
| 그룹·회의 | 목록·구성원·임무·집결지, 제안 3개 | `GroupVM`, `CouncilVM` |
| 영주 | 임명·영지·해임 | `LordVM` |
| 예산 | 잔액·예상·배정·회수·내역 | `BudgetVM` |

## 11. 가져갈 시험 사례

`tools/wbmerge/test_omcs_*.py` 12개의 사례와 `test_omcs_final.py`의 60명 60일 무작위 시험(28종 작업, 매시간 불변식). 영주 구간 변환 시험(`test_omcs.py`)은 옮기지 않는다. 결정 A100~A119, B1~B68(`docs/omcs/OMCS_DECISIONS.md`) 가운데 B의 엔진 제약에서 나온 것은 새로 판단한다.

## 출처

- [HeroCreator](https://apidoc.bannerlord.com/v/1.4.8/class_tale_worlds_1_1_campaign_system_1_1_hero_creator.html), [MobileParty](https://apidoc.bannerlord.com/v/1.4.8/class_tale_worlds_1_1_campaign_system_1_1_party_1_1_mobile_party.html), [Clan](https://apidoc.bannerlord.com/v/1.4.8/class_tale_worlds_1_1_campaign_system_1_1_clan.html)
- [Party AI Controls Reforged](https://www.nexusmods.com/mountandblade2bannerlord/mods/13516)(검색 요약만), [CompanionPartyLimitsExpanded](https://github.com/AtanuDebbarma/CompanionPartyLimitsExpanded)
- `docs/omcs/`
