# BL 01 — PCTF(커스텀 병종 트리) 이식

Dec 01, 2026 · @claude

Pool 병종 270개로 트리 1~20개를 짜고 승급·모집·능력치·장비·비용을 편집하는 기능을 배너로드로 옮기는 설계다. API는 공식 문서 1.4.8 기준이고 1.5.7 일치는 확인 전이다.

## 1. 옮길 규칙 (원본 그대로)

| 항목 | 값 |
| --- | --- |
| Pool | 270개. 트리 1~20개, 병종 하나는 한 트리에만 |
| 그래프 | 승급 대상 최대 4개, 합류 허용, 자기 연결·중복·순환 거부, 시작 병종(Root) 하나 |
| 검증 | 미연결·손상·Root 없음 검사. 손상 트리는 승급·모집에서 제외 |
| 승급 비용 | 병종별 0~100,000. 0이면 게임 기본 |
| 주급 | 병종별 0~10,000. 0이면 게임 기본 |
| 승급 경험치 | 병종별 0~1,000,000. 0이면 게임 기본 |
| 모집 | 트리별 켜기·비용, Root만. 골드와 빈자리 검사 |
| 능력치 | 무기 숙련 0~999 등 |
| 공용 파일 | 최대 10개, 이름, 저장·불러오기·삭제, 세이브별 자동 동기화 대상(기본은 Warband와 같이 켬) |
| 프리셋 | 트리 하나를 통째로 저장하는 3칸. 빈 트리로만 불러오기 |

## 2. 구조 대응

| Warband | 배너로드 | 비고 |
| --- | --- | --- |
| Pool 병종 `trp_pctf_*` 270개 | `ModuleData/knightorder_pool.xml`의 NPCCharacter 270개(`ko_pool_000`~`269`) | 빈 병종으로 미리 등록. 실행 중에 새로 만들지 않는다 |
| 쌍둥이·연결 병종 540개(승급 버튼 우회) | **없앰** | `UpgradeTargets`가 배열이라 필요 없다 |
| 데이터 병종 슬롯 16,350칸 | `TroopBook`(Core) JSON | 병종마다 이름·유형·레벨·속성·장비·비용·자식 |
| 승급 비용·경험치 콜백 | `PartyTroopUpgradeModel.GetGoldCostForUpgrade`(ExplainedNumber), `GetXpCostForUpgrade`, `CanPartyUpgradeTroopToTarget` | 데코레이터 |
| 주급 콜백 | `PartyWageModel.GetCharacterWage` | Pool 병종이고 값이 0이 아닐 때만 바꿈 |
| 모집 화면 | 자체 화면에서 `MemberRoster.AddToCounts` + 골드 차감. 마을 모집에 섞으려면 `VolunteerModel.GetBasicVolunteer`(선택, 기본 끔) | |
| 파티 화면 병과 기억(`CLS_BASE`) | 배너로드는 편대를 파티 화면·전투 배치에서 정함 | 옮기지 않음 |
| 장비 = 아이템 9칸 + 접두사 | `Equipment`(무기 4, 머리, 몸, 다리, 손, **망토**, 말, 마갑) + `ItemModifier` | 칸이 11개. 민간 장비는 전투 장비를 복사 |
| 공용 JSON(WSE2 사전) | Newtonsoft JSON 파일 | 키 이름을 새로 정한다. Warband 파일을 읽지 않는다 |

## 3. 능력치 대응

| Warband | 배너로드 | 환산(초깃값, 밸런스는 BL3에서 조정) |
| --- | --- | --- |
| 한손·양손·폴암 숙련 | OneHanded·TwoHanded·Polearm | 그대로, 0~300으로 자름 |
| 활·석궁·투척 | Bow·Crossbow·Throwing | 그대로, 0~300 |
| 승마 | Riding | x 25, 0~300 |
| 운동 | Athletics | x 25, 0~300 |
| 강타·강투·강궁·강철 피부·방패·무기 숙련·기마 궁술 | 대응 스킬 없음 | 강타·강궁 등은 해당 무기 스킬에 +5 x 값. 강철 피부는 갑옷 장비로 대신 |
| 힘·민첩·지능·카리스마 | 병종에는 쓰이지 않음 | 옮기지 않음 |
| 레벨 | `Level` | 1~40으로 자름. 티어는 레벨에서 계산됨 |

배너로드에서는 레벨이 티어·주급·승급 경험치를 정한다. 레벨을 바꾸면 모델의 기본값도 함께 바뀐다는 것을 화면에 적는다.

## 4. 병종 데이터 적용

1. 로드 때(`OnGameLoadedEvent`, 새 게임은 `OnNewGameCreatedEvent`) `TroopBook`을 읽어 `ko_pool_*` 270개에 이름·문화·레벨·스킬·장비·승급 대상을 쓴다.
2. `UpgradeTargets`는 읽기 전용으로 노출되므로 설정 메서드 또는 리플렉션이 필요하다(Retinues는 리플렉션 [B]). 리플렉션 대상 이름은 S10에서 1.5.7로 확인하고, 없으면 시작할 때 기능을 끄고 알린다.
3. 병종 원본은 정적 데이터라 **다른 세이브를 열기 전에 270개를 모두 기본값으로 되돌린다**. 빠뜨리면 앞 세이브의 병종이 섞인다.
4. 이미 파티에 있는 병사는 같은 `CharacterObject`를 가리키므로 바뀐 능력치와 장비가 바로 반영된다. 승급 경험치 초과분은 바닐라 처리에 맡긴다.
5. 트리에서 빠진 병종이 파티에 있으면 그대로 두고 승급 대상만 비운다(Warband와 같음).

## 5. 승급 대상 3·4개

S1 실측 결과에 따라 셋 중 하나로 정한다.

| 결과 | 구현 |
| --- | --- |
| 4개가 파티 화면에 보이고 눌림 | 바닐라 화면 그대로 |
| 2개만 보임 | 첫째·둘째는 바닐라, 셋째·넷째는 자체 `전용 승급` 화면(Warband S33과 같음) |
| 3개부터 오류·충돌 | `UpgradeTargets`에는 2개만 넣고 나머지는 데이터에만 두어 전용 화면에서 처리 |

AI 파티(동료 부대, 주둔군, 순찰대, OMCS 군대)의 자동 승급은 바닐라 `PartyUpgraderCampaignBehavior`가 처리한다. Pool 병종이 AI에서 3·4번째로 승급하는지도 S1에서 본다.

## 6. 화면

| Warband | 배너로드 화면 |
| --- | --- |
| S01 메인, S60 설정, S70 도움말 | `병종 공방` 화면의 탭. 설정은 MCM이 아니라 화면 안(세이브별 값이므로) |
| S10 트리 관리, S11 편집기 | 한 화면: 왼쪽 트리 목록(스크롤·검색), 가운데 그래프, 오른쪽 상세 |
| S20 공방, S22 능력치, S25 미리보기 | 오른쪽 패널의 탭. 3D 인형은 바닐라 `CharacterTableauWidget` |
| S23 장비 | 장비 칸 11개 + 후보 목록(분류·검색·정렬), 마우스 올리면 바닐라 아이템 설명 |
| S30~32 모집, S33 승급 | 탭 |
| S40~42 프리셋, 공용 파일 | 파일 창 하나로 합침 |
| S50 검증 | 트리 목록의 상태 표시 + 오류 목록 |

미적용 변경 보호(나가기 전 확인), 위험 동작 확인, 되돌리기는 그대로 옮긴다. Esc는 항상 한 단계 뒤로 간다. Warband의 PCTF는 Esc가 듣지 않았고 2026-12-01 검수에서 전 화면에 넣었다.

2026-12-01 재검수에서 고친 결함이라 처음부터 지켜야 할 것:

| 결함 | 배너로드에서 |
| --- | --- |
| 검증 화면에서 연 편집기의 뒤로가 메인으로 감 | 화면 스택으로 온 곳으로 돌아간다 |
| 모집 확인창의 빈자리·인원에 포로가 섞임 | `MemberRoster`만 센다(`PrisonRoster` 제외) |
| 창을 바꿀 때 기록보다 정리가 먼저 일어나 값이 사라짐 | 화면을 닫는 처리에서 저장 → 정리 순서를 시험으로 고정 |
| 도움말이 실제 동작과 다름 | 도움말 문구도 기능과 같은 변경에서 고친다 |

## 7. 완료 기준

1. 270개 병종의 이름·장비·스킬·자식 4개를 정하고 저장 → 게임 재시작 → 로드한 값이 모두 같다.
2. 세이브 A와 B를 번갈아 열어도 병종이 섞이지 않는다.
3. 순환·중복·자기 연결·5번째 자식이 거부되고 데이터가 바뀌지 않는다.
4. 승급 비용·경험치·주급이 0이면 바닐라 값, 아니면 정한 값(파티 화면과 실제 차감이 같음).
5. 공용 파일 저장·불러오기·깨진 파일 거부(원본 유지).
6. 제거 준비 뒤 Pool 병종이 세계의 어느 파티에도 없다.
7. Improved Garrisons 등 겹치는 모드가 있으면 경고가 나온다.

## 8. 가져갈 시험 사례

`tools/pctf/test_core.py`(Graph 순환·합류·자식 4개·검증·프리셋·공용 파일·승급 수량)와 `tools/pctf/test_tree_cfg.py`. 불사조 군단 트리 명세(`tools/pctf/trees/*.json`)는 구조(티어·자식)만 시험 자료로 쓴다. 장비는 `BL_04`의 대응표로 바꿔야 한다.

## 출처

- [CharacterObject](https://apidoc.bannerlord.com/v/1.4.8/class_tale_worlds_1_1_campaign_system_1_1_character_object.html), [MBObjectManager](https://apidoc.bannerlord.com/v/1.4.8/class_tale_worlds_1_1_object_system_1_1_m_b_object_manager.html)
- [모델 교체 주의](https://docs.bannerlordmodding.lt/modding/models/)
- [Party Screen Enhancements](https://www.nexusmods.com/mountandblade2bannerlord/mods/492)(3개 이상 지원을 더했다는 검색 요약만 확인)
- `docs/ui/`, `docs/pctf-unsupported-features-plan.md`, `reports/Mount & Blade Warband PoP PCTF MVP 정리 (트리 편집·전용 승급·모집·능력치·장비).md`
