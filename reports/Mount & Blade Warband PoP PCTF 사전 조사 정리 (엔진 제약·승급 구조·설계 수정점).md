# Mount & Blade Warband PoP PCTF 사전 조사 정리 (엔진 제약·승급 구조·설계 수정점)

Nov 23, 2026 · @claude

`PCTF_PoP395_Development_Design_v1.md` 전체(19장)를 로컬 PoP 3.9.5·Complete 파일, 연산 헤더, WSE2 SDK, 공개 자료와 대조했다. 병종의 이름·능력치·장비는 런타임 편집 경로가 있지만 **승급 대상을 쓰는 연산은 Native 헤더와 WSE2 SDK 모두에 없어서**, 설계서의 Dynamic Upgrade Graph는 "사전 배선된 고정 트리 + 슬롯 편집" 구조로 바꾸는 것이 안전하다.

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 빌드 | Warband 1.174 (Steam, `module.ini`의 `compatible_with_warband`) |
| 로더·프레임워크 | WSE2 설치됨, 버전 미확인. SDK는 게임 폴더 `WSE2 SDK` |
| 대상 모드 | PoP 3.9.5 (Workshop 875202420), 현재 플레이 모듈은 `Prophesy of Pendor Complete` |
| 필요 런타임 | 게임 없음. 분석 도구 Python 3 |
| 호환 모드 수 | 해당 없음. 선례 모드 1종을 조사 |
| 기준일 | 2026-11-23 |

수치는 2026-11-23에 로컬 파일을 읽기 전용으로 측정한 값이다. 게임 실행 테스트는 하지 않았다.

- 작업 유형: 모드 조사(유형 B). 생략: 4~6단계(파일 변경·설치 없음).
- 근거 표시: **[로컬]** 파일 측정, **[헤더]** 연산 헤더·SDK 명세, **[공개]** 외부 자료, **[미검증]** 게임 내 프로토타입 필요.

## 핵심 결론

1. **승급 경로는 런타임에 바꿀 수 없는 것으로 판단한다.** Native에는 `troop_get_upgrade_troop`(읽기)만 있고, WSE2 SDK의 승급 연산도 스택 승급·승급 가능 수 조작뿐이다. WSE2 Lua 가이드에도 승급 API가 없다. [헤더]
2. **한 병종의 승급 대상은 최대 2개다.** 설계서 예시의 Recruit → Infantry·Archer·Cavalry 3분기는 Native 승급으로 구현할 수 없다. [공개·헤더]
3. **합류(FR-009)는 Native 데이터가 이미 지원한다.** Complete에는 부모가 여럿인 병종이 11개 있고, `trp_pendor_recruit`는 부모가 11개다. [로컬]
4. **병종 플래그를 쓰는 연산이 없다.** WSE2도 `troop_has_flag`(읽기)만 제공한다. 말·방패·원거리 보장(`tf_guarantee_*`)과 `tf_mounted`는 Pool 등록 시 정해야 하므로, 병종 유형을 자유롭게 바꾸는 설계는 제한된다. [헤더]
5. **PoP 3.9.5 Module System 소스는 공개 근거를 찾지 못했다.** 컴파일 txt 수정 경로가 현실적이며, 이 저장소의 `tools/wbmerge`가 이미 그 방식이다. [공개·로컬]

## 로컬 측정 결과

| 항목 | PoP 3.9.5 원본 | Complete |
| --- | ---: | ---: |
| 병종 | 1,203 | 1,209 |
| 승급 대상이 있는 병종 | 152 | 157 |
| 2분기 병종 | 50 | 49 |
| 부모가 여럿인 병종 | 7 | 11 |
| 스크립트 | 754 | 799 |
| 게임 메뉴 | 319 | 384 |
| Presentation | 61 | 61 |
| 전역 변수 | 1,448 | 1,479 |
| 아이템 | 1,573 | 1,664 |
| `scripts.txt`의 병종 슬롯 번호 최댓값 | 407 | 694 |

- 슬롯 값은 `scripts.txt`의 리터럴만 집계했다. 메뉴·Presentation·대화·트리거까지 포함한 전수 Audit은 Phase 0에서 해야 한다.
- 캠프 메뉴에는 이미 조건부 포함 19개 옵션이 있다. Reports 메뉴가 17개에서 넘친 전례가 있어, PCTF 진입 항목은 표시 개수를 확인한 뒤 넣어야 한다.
- 설계서 Pool 목표 270개를 더하면 Complete 병종은 1,479개가 된다. 엔진 상한은 미확인이지만 pandol이 1,901개를 쓰고 있어 이 규모는 선례가 있다.

## 기능별 구현 가능성

| 설계 항목 | 판정 | 경로와 제약 |
| --- | --- | --- |
| FR-001 캠프 진입 | 가능 | 메뉴 추가. 넘침 확인 필요 |
| FR-002 Static Pool | 가능 | `troops.txt` **끝에 추가**. 중간 삽입은 위치 참조를 깨뜨림 |
| FR-004 이름 | 가능 | `create_simple_text_box_overlay` + `troop_set_name`·`troop_set_plural_name`. 한글 입력은 [미검증] |
| FR-005 능력치·스킬·숙련 | 가능 | WSE2 `troop_set_attribute`·`troop_set_skill`·`troop_set_proficiency`. Native는 증가만 가능 |
| FR-005 레벨 | 제한 | `add_xp_to_troop`은 양수만 허용. 레벨 하향 경로 없음 |
| FR-005 Combat Type | 제한 | `troop_set_class`로 분류만 변경. 보장 플래그는 고정 |
| FR-006 장비 | 제한 | 인벤토리 조작은 가능. 일반 병종이 출전 시 무엇을 고르는지는 [미검증]. `troop_equip_items`는 헤더 주석에서 무기 선택 품질 문제를 경고 |
| FR-007/008 트리 편집 | **설계 변경** | 고정 배선 트리에 슬롯을 채우는 방식 |
| FR-008 3개 이상 분기 | **Native 불가** | 중간 노드로 나누거나 자체 Resolver 필요 |
| FR-009 합류 | 가능 | 컴파일 시 배선 |
| FR-010 자체 모집 | 가능 | `party_add_members`, 골드·인원 검사 |
| FR-011 승급 | 가능 | 고정 배선이면 Native 승급 UI 사용 |
| FR-012 프리셋 | 가능 | 세이브 내 슬롯 또는 WSE2 `dict_save`·`dict_save_json` |
| 11장 저장 | [미검증] | 런타임 편집값이 세이브에 유지되는지 프로토타입으로 확인 |
| 15.9 기존 세이브 호환 | **위험** | 병종 추가 시 기존 세이브 호환은 미확인. 현재 Complete도 새 게임 전용으로 운영 |

## 승급 구조 대안

| 방식 | 내용 | 장점 | 단점 |
| --- | --- | --- | --- |
| **A. 고정 트리 템플릿 (권장)** | 1-2-4-8-16 등 트리를 컴파일 시 배선하고 플레이어는 노드 내용을 편집 | Native 승급·XP·AI 동작 유지, 위험 최소 | 트리 모양은 템플릿 안에서만 선택 |
| B. 자체 Resolver | WSE2로 승급 가능 수를 읽고, 병력을 제거·추가해 임의 경로 처리 | 3분기 이상, 자유 그래프 | Native 승급 창과 분리, XP·부상 병력 처리 직접 구현, WSE2 필수 |
| C. `reload_troops` 파일 교체 | WSE2로 다른 troops 파일 로드 | 이론상 배선 교체 | 편집값·세이브에 미치는 영향 미확인, 권장하지 않음 |

A는 선례가 있다. Custom Troop Trees는 플레이어가 분기 수와 티어 한도를 맞바꿔 트리 구조를 고른 뒤 이름·능력치·장비를 정하는 방식으로 공개 페이지에 설명되어 있다. 내부 구현은 소스를 받아 보지 않아 미확인이다.

5티어 완전 이진 트리는 31노드이므로, Pool 270개로 약 8개 트리를 만들 수 있다.

## 선례 모드

| 모드 | 버전 | 다운로드 | 내용 |
| --- | --- | --- | --- |
| [Custom Troop Trees](https://www.moddb.com/mods/custom-troop-trees) | 2.2 (2017-08-13), 이후 2017-09-03 파일 있음 | 미확인 | Diplomacy 기반, Warband 1.161 이상, 전체 소스 동봉, 다른 모드 세이브와 비호환. v2.2 안내에 WSE 비호환 기재 |
| [D4L Custom Troop Trees Expansion](https://www.moddb.com/mods/diplomacy-4litdum/addons/d4l-custom-troop-trees-expansion-royal-armory) | 1.2.2 | 미확인 | 1-2-4 분기 5티어 레이아웃을 추가한 애드온 |

ModDB·Nexus·PoP 위키 본문은 자동 조회가 403/402로 거부되어, 위 내용은 검색 결과에 노출된 페이지 요약 기준이다.

## 설계서 수정 제안

1. 2.2 핵심 전략을 **Static Troop Pool + Fixed Tree Templates + Editable Profile**로 바꾼다.
2. 5.4 Edge는 런타임 데이터가 아니라 템플릿 정의로 옮기고, Connect/Disconnect는 "템플릿 선택 + 노드 활성화"로 대체한다.
3. 3.8 예시의 3분기를 2분기 구조로 고친다.
4. 6장 Pool을 병종 계열별 대신 **장비 보장 플래그 조합별**로 나눈다.
5. 3.6에서 레벨 하향을 제외하거나, 레벨별 Pool로 분리한다.
6. WSE2를 필수 의존성으로 할지 명시한다. 능력치 직접 설정과 dict 저장이 여기에 달려 있다.
7. 기준 모듈을 원본 PoP와 Complete 중 하나로 확정한다. Complete 기준이면 `tools/build_complete.ps1` 재빌드 시 한글화 변경이 사라지는 문제(L6 통합)를 함께 처리해야 한다.
8. 15.9의 "PCTF 미사용 기존 세이브 정상"은 검증 전까지 목표에서 "새 게임 전용"으로 낮춘다.

## 설치 시 참고

- 다음 검증은 `Modules`의 작업 복사본에서 해야 한다. 창작마당 폴더는 Steam이 되돌릴 수 있다. 다만 새 모듈 폴더를 만들지 말라는 기존 지시가 있어, 시험 방식은 착수 전에 정해야 한다.
- Immersive Pendor는 허락 없는 재사용·재업로드를 금지하므로, Complete 기반 PCTF는 **개인용**으로만 쓸 수 있다.
- 싱글 플레이 전용 범위다.

프로토타입에서 먼저 확인할 항목:

1. 런타임으로 바꾼 이름·능력치·장비가 저장·불러오기 후 유지되는가.
2. 일반 병종이 편집된 인벤토리에서 장비를 어떻게 고르는가.
3. 사전 배선된 Pool 병종이 Native 승급 창에서 편집된 이름으로 표시되는가.
4. 텍스트 입력창에서 한글 이름을 입력할 수 있는가.

## 출처

- 로컬: `WSE2 SDK\header_operations_addon.py`, `WSE2 SDK\luaGuide.html`, `tools/wbmerge/third_party/wreck/header_operations.py`, `header_troops.py`, PoP 3.9.5·Complete 컴파일 txt
- [WSE2 Releases – GitHub](https://github.com/Ruslan-700/WSE2-Releases)
- [Warband Script Enhancer 2 – TaleWorlds Forums](https://forums.taleworlds.com/index.php/topic,384882.0.html)
- [Custom Troop Trees – ModDB](https://www.moddb.com/mods/custom-troop-trees)
- [Custom Troop Trees v2.2 – ModDB](https://www.moddb.com/mods/custom-troop-trees/downloads/custom-troop-trees-version-22)
- [D4L Custom Troop Trees Expansion – ModDB](https://www.moddb.com/mods/diplomacy-4litdum/addons/d4l-custom-troop-trees-expansion-royal-armory)
- [Prophesy of Pendor v3.9.5 – ModDB](https://www.moddb.com/mods/saxondragon/downloads/prophesy-of-pendor-v395)
- [Tweaking guide – PoP Wiki](https://pop3.fandom.com/wiki/Tweaking_guide)
- [module_troops 문서 – TaleWorlds Forums](https://forums.taleworlds.com/index.php/topic,11902.msg200366.html)
- [Operations – M&B Commands Wiki](https://mbcommands.fandom.com/wiki/Operations)
