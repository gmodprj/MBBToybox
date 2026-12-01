# 배너로드 이식 문서 — PCTF·OSO·OMCS

Dec 01, 2026 · @claude

> **이 폴더는 원본 보관용이다.** 2026-12-01에 별도 저장소 `E:\Toybox's\MB2B Toybox`로 옮겼고, 설치본 1.5.7을 분석해 78건을 정정했다. 구현과 이후의 수정은 그쪽에서 한다(시작점 `docs\HANDOFF.md`). 아래의 '이 PC에 배너로드가 없다'는 문장은 옮기기 전의 것이다.

Warband PoP에서 만든 커스텀 병종 트리(PCTF), 기사단 요새 운영(OSO), 기사단 군사 지휘(OMCS)를 Mount & Blade II: Bannerlord C# 모드로 옮기기 위한 설계·계획 묶음이다. 이 문서만 읽고 구현을 시작할 수 있게 썼다. **구현은 아직 하지 않았다.** 이 PC의 Steam 라이브러리 두 곳에 배너로드가 없어 게임 안 실측은 하나도 없다.

## 1. 기준 정보

| 항목 | 값 |
| --- | --- |
| 이식 대상 | Bannerlord v1.5.7 (War Sails DLC는 v1.3.7, 선택). 2026-11-12 패치 노트 [A] |
| 원본 | Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 설치본 `build\rv11`(2026-12-01 재검수, `docs/review/README.md`). 규칙의 출처 파일은 10절 |
| 기준일 | 2026-12-01 |
| API 서명의 근거 | 공식 API 문서 1.4.8(핵심 이름 11개를 2026-12-01에 다시 확인, `BL_06`). 이 묶음의 모든 API 이름은 S10 실측 전까지 가정이다. **1.5.7과 같은지 확인하지 못했다**(1.5.7 문서는 404) |
| 컴파일 참조 | `Bannerlord.ReferenceAssemblies.Core` 1.5.7.125802 (NuGet에서 확인) |

표기: [A] 공식 문서·공지, [B] 공개 저장소 소스, [C] 커뮤니티 문서, [검] 검색 요약만 봄, [추] 추론. 표기가 없는 설계 선택은 이 문서가 정한 것이다.

## 2. 문서 목차와 읽는 순서

| 순서 | 문서 | 내용 |
| --- | --- | --- |
| 1 | 이 문서 | 판정, 공통 구조, 단계, 위험, 정할 것 |
| 2 | `BL_01_PCTF.md` | 커스텀 병종 트리 |
| 3 | `BL_02_OSO.md` | 기사단 요새 운영 |
| 4 | `BL_03_OMCS.md` | 기사단 군사 지휘 |
| 5 | `BL_04_EQUIPMENT.md` | 장비: 기존 모드로 대체, 직접 포팅, 저작권 |
| 6 | `BL_05_TEST_PLAN.md` | 시험 사례와 통과 조건, 실측(spike) 절차 |
| 7 | `BL_06_REVIEW.md` | 이 문서 묶음의 검수 기록 |

## 3. 판정 요약

| 기능 | 판정 | 이유 |
| --- | --- | --- |
| PCTF 병종·장비·능력치 | 재설계(낮은 위험) | XML로 미리 만든 빈 병종 풀. 1.5.7용 Retinues가 같은 방식 [B] |
| PCTF 승급 대상 3~4개 | 재설계(**실측 1순위**) | 데이터는 배열이나 파티 화면의 3·4번째 표시를 확인하지 못함 |
| PCTF 비용·주급·모집 | 직접 이식(모델) | 모델 클래스가 공개 [A] |
| 공용 JSON | 직접 이식 | 파일 입출력만 필요 |
| OSO 시설·자금·정산·훈련·창고 | 재설계(규칙은 그대로) | 자체 데이터 + 메뉴 + 하루 틱 |
| OSO 거점 | 재설계 | 플레이어 소유 성·도시를 '기사단 요새'로 지정. 새 거점 추가는 하지 않음 |
| OSO 순찰대 | 재설계 | 커스텀 파티 컴포넌트 |
| OMCS 지휘관·군대·명령·자율 | 재설계 | Hero·MobileParty·AI 점수 이벤트가 공개 [A] |
| OMCS 공성(무소속·봉신) | 재설계(**고위험**) | 상태별 공성 규칙 미확인 |
| OMCS 영주 임명 | 재설계, 엔진 지원 | `Clan.CreateCompanionToLordClan` [A]. 해임(되돌리기)은 공식 경로를 찾지 못함 |
| Warband txt, 병종 번호, 슬롯, 영주 구간 변환(769곳) | 버림 | 배너로드에 그 개념이 없음. 규칙과 시험 사례만 가져간다 |
| 장비 | 기존 모드 대체 + 일부 개인용 포팅 | `BL_04_EQUIPMENT.md` |

전체가 불가능한 기능은 찾지 못했다.

## 4. 공통 구조

```text
KnightOrder.sln
├─ src/KnightOrder.Core/        netstandard2.0. 게임 DLL을 참조하지 않는 규칙·계산·저장 데이터
│   ├─ Troops/   (PCTF: 트리, 검증, 승급 비용)
│   ├─ Order/    (OSO: 시설, 자금, 정산, 모집, 훈련, 승급 계획)
│   ├─ Command/  (OMCS: 계급, 편성, 예산, 명령 검사, 자율 점수, 성장)
│   └─ Config/   (oso.json·omcs.json을 그대로 읽는 설정, 범위 자르기)
├─ src/KnightOrder.Game/        net472. CampaignBehavior, 모델, 파티 컴포넌트, 저장, Harmony
├─ src/KnightOrder.UI/          net472. ViewModel, ScreenBase + GauntletLayer
├─ tests/KnightOrder.Core.Tests/  xUnit
└─ module/KnightOrder/          SubModule.xml, ModuleData(병종 풀 XML, Languages/KO), GUI(Prefabs, Brushes, SpriteParts)
```

- 모드는 **하나**로 만들고 기능마다 켜고 끈다. 세 기능이 자금·병력·병종을 함께 쓰므로 나누면 저장과 순서가 복잡해진다.
- 규칙은 Core에만 둔다. Game은 엔진 값을 읽어 Core에 넘기고 결과를 적용한다. Warband의 해석기 시험을 대신하는 것이 Core 시험이다.
- 의존: Harmony, ButterLib, UIExtenderEx, MCM. 버전은 5절. Harmony는 공개 API로 할 수 없는 곳에만 쓰고, 대상마다 이유를 적는다.
- 모델은 `BaseModel`을 감싸는 데코레이터로 만든다 [A]. 다른 모드가 먼저 등록한 모델의 결과에 더하거나 조건부로 바꾼다.

### 4-1. 저장

| 항목 | 방식 |
| --- | --- |
| 저장 위치 | `CampaignBehaviorBase.SyncData`에 **버전 있는 JSON 문자열 하나**씩(`ko_troops`, `ko_order`, `ko_command`) |
| 참조 | Hero·MobileParty·Settlement·CharacterObject는 `StringId`로 적고 로드 때 다시 찾는다. 못 찾으면 무결성 처리(기능 문서) |
| 저장 형 추가 | 하지 않는다. `SaveableTypeDefiner`의 번호 충돌과 모드 제거 위험을 피한다 [추] |
| 공용 설정 | `Documents/Mount and Blade II Bannerlord/Configs/KnightOrder/*.json`. 이 PC는 문서 폴더 쓰기가 랜섬웨어 방지에 막힌 적이 있으니 첫 실행에서 쓰기를 확인하고, 실패하면 화면에 알린다 |
| 제거 준비 | `모드 제거 준비` 동작: 군대·순찰대 해산(병력 환원), Pool 병종을 바닐라 병종으로 치환, 지휘관 정리, 영지 회수 → 저장 → 이후 저장 차단. Warband의 `군사 지휘 정리`에 해당 |

### 4-2. 틱과 순서

| Warband | 배너로드 이벤트 | 하는 일 |
| --- | --- | --- |
| 24시간 트리거 | `CampaignEvents.DailyTickEvent` | 공사 완공 → 순찰대 확인 → (7의 배수 날이면) 정산(시설 유지비 → OMCS 유지비 → 급여) → 훈련 → 의무실 → 자동 승급 → 자동 보충 → OMCS 하루 처리(회복 → 무결성 → 탈출 → 성장). 놓친 날은 날짜 순서로 따라잡음 |
| 1시간 트리거 | `HourlyTickEvent` | 순찰대 판단, 군대 상태·명령·그룹 |
| 자율 작전 | `AiHourlyTickEvent(MobileParty, PartyThinkParams)` | 우리 군대의 행동 점수를 정함 |
| 로드 콜백 | `OnGameLoadedEvent` | 설정 → 병종 풀 복원 → 무결성 |
| 전투 끝 | `MapEventEnded` | 성장, 포로, 순찰대 정산 |

하루 처리의 순서는 위 표로 고정한다(`oso_scripts.py`의 `oso_daily`). **정산이 훈련·회복보다 먼저**라야 그날의 정지가 그날 효과에 바로 적용된다(OSO A38).

### 4-3. 화면

- 진입: 마을·성 메뉴에 `기사단 본부`(`AddGameMenuOption`), 지도에서는 단축키 또는 캠프 메뉴. 병종 공방은 클랜 화면의 버튼(UIExtenderEx) 또는 단축키.
- 화면은 `ScreenBase` + `GauntletLayer` + ViewModel. Warband의 1000x750 좌표는 옮기지 않는다. 같은 묶음(머리 → 본문 카드 → 하단 바)으로 다시 배치한다. 기준 그림은 `build/ui_review/after`의 새 화면.
- Warband에서 막혔던 것이 풀린다: 스크롤 목록, 툴팁, 드롭다운, 폭이 바뀌는 입력칸, 겹침 창. 쪽 넘김·숫자 네 자리 제한·확인 화면 다시 열기 같은 우회는 옮기지 않는다.
- 아이콘 64개(`tools/wbmerge/icons/sheet1~4.jpg`, 이름 순서는 `ui_icons.py`의 `NAMES`)는 이 저장소에서 새로 만든 그림이라 그대로 쓸 수 있다. `GUI/SpriteParts/ui_knightorder`로 잘라 넣는다.
- **아이콘 규칙(A124)**: 모든 화면의 제목과 기능 버튼에 아이콘을 넣는다. '뒤로' 같은 이동 버튼과 `바꾸기`·수량 버튼에는 넣지 않는다. 조건부 버튼은 아이콘도 함께 숨긴다(버튼 위젯의 자식으로 두면 저절로 된다). 같은 뜻에는 같은 그림을 쓴다. 화면과 그림의 짝은 `tools/wbmerge/test_ui_icons.py`의 `NEED` 표를 그대로 쓴다.
- 위험한 버튼(해산·초기화·삭제·강등·전액)은 **글자만** 붉게 하고 떼어 놓는다. 아이콘은 먹색으로 둔다(붉게 칠하면 분홍으로 떠 보였다).
- 한글은 `ModuleData/Languages/KO`와 `TextObject`. 글꼴은 게임 기본 한글 글꼴을 쓴다. 누락 글자는 실측한다.

## 5. 도구 버전 (2026-12-01)

| 도구 | 버전 (날짜) | 지원 표기 | 출처 |
| --- | --- | --- | --- |
| Harmony 모듈 | 2.4.2.248 (2026-07-21) | 표기 없음 | [GitHub](https://github.com/BUTR/Bannerlord.Harmony/releases) |
| ButterLib | 2.12.0 (2026-08-23) | 1.0~1.5.x, "1.5.1까지 갱신" | [GitHub](https://github.com/BUTR/Bannerlord.ButterLib/releases) |
| UIExtenderEx | 3.0.3 (2026-10-07) | 1.3~1.5.x | [GitHub](https://github.com/BUTR/Bannerlord.UIExtenderEx/releases) |
| MCM | 5.13.1 (2026-10-17) | 1.0~1.5.x | [GitHub](https://github.com/Aragas/Bannerlord.MBOptionScreen/releases) |
| BLSE | 1.7.5 (2026-10-17) | 1.0~1.5.x | [GitHub](https://github.com/BUTR/Bannerlord.BLSE/releases) |
| 프로젝트 틀 | `Bannerlord.Templates` (`dotnet new blmodsdk`) | 틀에 적힌 의존 버전이 낡아 위 값으로 올린다 | [GitHub](https://github.com/BUTR/Bannerlord.Module.Template) |
| .NET | Steam판 `net472` | 이 PC에 SDK 8.0.428·10.0.404 있음 | — |
| Modding Kit | Steam 도구(버전 미확인) | 스프라이트·장비 포팅에만 필요 | [문서](https://moddocs.bannerlord.com/) |

다른 장비 모드까지 함께 쓰려면 **게임 버전을 먼저 고정**한다. The Old Realms는 1.3.15용이라 1.5.7 구성과 함께 쓰지 않는다.

## 6. 단계와 통과 조건

| 단계 | 내용 | 통과 조건 |
| --- | --- | --- |
| BL0 준비 | 게임·Modding Kit 설치, 버전 고정, 세이브 백업, 틀 생성 | 빈 모드가 1.5.7에서 켜지고 새 게임·저장·로드 |
| BL1 실측 | `BL_05` 2절의 실측 S1~S10 | 표마다 결과 기록. S1·S2·S3 가운데 하나라도 실패하면 그 기능의 대안으로 설계를 고친 뒤 진행 |
| BL2 Core | Core 전체와 단위 시험 | `BL_05` 3절 사례 전부 통과, 게임 DLL 참조 0 |
| BL3 PCTF | 풀·트리·승급·모집·화면·공용 파일 | `BL_01` 7절 |
| BL4 OSO | 본부·자금·시설·모집·훈련·창고·순찰대 | `BL_02` 8절 |
| BL5 OMCS-1 | 지휘관·군대·예산·명령 | `BL_03` 9절 1~6 |
| BL6 OMCS-2 | 자율·그룹·공성·영주·성장 | `BL_03` 9절 7~12 |
| BL7 장비 | 대응표, 병종 장비 세트, 시험 포팅 4개 | `BL_04` 7절 |
| BL8 통합 | 60부대 60일, 저장·재시작, 제거 준비, War Sails 유무 | `BL_05` 4절 |

BL3과 BL4는 Core가 끝나면 서로 독립이다. BL5는 BL4의 자금·주둔군이 필요하다.

## 7. 위험과 대응

| # | 위험 | 대응 |
| --- | --- | --- |
| R1 | 1.4.8 문서와 1.5.7의 서명 차이 | 첫 빌드를 1.5.7 참조 어셈블리로 컴파일해 차이를 목록으로 만든다(S10) |
| R2 | 파티 화면이 승급 대상 3·4개를 그리지 못함 | 첫째·둘째만 파티 화면, 나머지는 자체 승급 화면(Warband와 같은 구성) |
| R3 | Pool 병종이 남은 세이브에서 모드를 빼면 깨짐 | 제거 준비, 제거하지 않은 저장에 경고 |
| R4 | 지휘관 부대 60개의 성능 | 시간당 15개씩 나눠 처리(OMCS B18). 1일 처리 시간을 재고 한도를 낮출 수 있게 설정 |
| R5 | 지휘관 Hero가 늙고 결혼하고 죽음 | Warband 결정(사망·이탈 없음)을 지키려면 억제가 필요. 억제 지점을 S4에서 찾는다. 못 찾으면 사망을 받아들이고 자리를 비우는 규칙으로 바꾼다(사용자 확인) |
| R6 | 바닐라 AI와 명령의 다툼 | 명령이 있는 동안 `SetDoNotMakeNewDecisions`, 끝나면 되돌림 |
| R7 | 다른 모드(Improved Garrisons, Party AI Controls 계열)와 겹침 | 같이 쓰는 구성을 지원하지 않는다고 적고, 감지하면 경고 |
| R8 | 역공학 금지 조항(EULA 1.3(i)) | 공식 API 문서와 참조 어셈블리만 기준으로 삼는다. 디컴파일이 필요하면 사용자에게 먼저 알린다 |

## 8. 사용자가 정할 것

| # | 항목 | 기본값(답이 없을 때) |
| --- | --- | --- |
| Q1 | 거점 | 플레이어 소유 성 하나를 기사단 요새로 지정. 옮기기는 30일에 한 번 |
| Q2 | 기사단 정체성 | PoP의 19개 기사단 이름·문장은 옮기지 않는다(원저작물). 이름·색·병종은 플레이어가 정하는 한 개의 기사단 |
| Q3 | 변환(쿠알리스 보석) | 보석이 없으므로 명성(Renown) 비용만. 영향력(Influence) 사용은 넣지 않음 |
| Q4 | 지휘관 사망 | 끔(R5) |
| Q5 | 장비 공개 배포 | 하지 않음(개인용). 공개하면 `BL_04` 5절의 자산만 담은 별도 모듈 |
| Q6 | War Sails | 필요 없음. 있으면 육상 이동만 사용 |
| Q7 | 설정 초깃값 | `oso.json` 기본값. 화면에 `사용자 값 불러오기` 버튼 하나(9절 표) |

## 9. 설정 초깃값

Core의 기본값은 `oso.json`·`omcs.json`이다. 사용자가 Warband에서 실제로 쓰는 값은 기본값과 다르므로 **첫 실행의 초깃값 후보**로 함께 둔다(2026-12-01 `osoconfig.json`의 123개를 생성기의 기본값과 모두 대조한 차이 16개 전부. 설정은 144개이고 파일에 없는 21개는 기본값이다. 배너로드는 그 파일을 읽지 않는다).

| 항목 | 기본값 | 사용자 값 |
| --- | --- | --- |
| 병영 주둔 한도 1~5등급 | 400 / 600 / 800 / 1000 / 1500 | 500 / 700 / 900 / 1500 / 3000 |
| 병영 공사 기간 2~5등급(일) | 10 / 15 / 20 / 30 | 5 / 10 / 15 / 20 |
| 학교 주간 유지비(등급당) | 1000 | 300 |
| 훈련 경험치(등급당) / 담당자 보너스 % | 300 / 5 | 500 / 10 |
| 기사 모집가(주급 배수) | 40 | 50 |
| 순찰대 최소 인원 | 10 | 50 |
| 순찰대 상성(기병 / 궁병 %) | 130 / 110 | 150 / 120 |

병영 한도는 `BL_02` 2절처럼 배너로드에서 새 값(`barracks.bl_add`)을 쓰므로 사용자 값도 그대로 옮기지 않고 **비율**만 참고한다. 나머지는 그대로 옮길 수 있다. 어느 쪽을 초깃값으로 할지는 Q7.

## 10. 규칙의 출처 파일 (2026-12-01 리팩토링 뒤)

| 기능 | 파일 | Core의 자리 |
| --- | --- | --- |
| PCTF 상수·스크립트·화면 | `tools/pctf/pctf_const.py`, `pctf_scripts.py`, `pctf_screens.py`(조립 `core_patch.py`) | `Troops/` |
| OSO 상수 / 규칙 / 화면 | `tools/wbmerge/oso_const.py` / `oso_scripts.py` / `oso_screens.py`, `oso_patch.py`(본부·설정) | `Order/` |
| OMCS 기록·지휘관·군대 | `omcs_core.py`, `omcs_cmd.py`, `omcs_army.py` | `Command/` |
| OMCS 명령·자율·그룹·공성·영주·장비·성장 | `omcs_order.py`, `omcs_ai.py`, `omcs_group.py`, `omcs_siege.py`, `omcs_lord.py`, `omcs_gear.py`, `omcs_growth.py` | `Command/` |
| 화면 공통(카드·제목 선·아이콘) | `oso_ui.py`, `pctf_ui.py` | UI의 공용 Prefab·Brush |

## 11. 온라인

싱글 캠페인 전용이다. 멀티플레이 모듈에는 등록하지 않는다(`SubModule.xml`의 `SingleplayerModule`만 참).

## 출처

- [Bannerlord 공지 목록(Steam API)](https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=261550&count=12)
- [공식 API 문서 1.4.8](https://apidoc.bannerlord.com/v/1.4.8/)
- [공식 모딩 문서](https://moddocs.bannerlord.com/), [커뮤니티 모딩 문서](https://docs.bannerlordmodding.lt/)
- [Modding Kit EULA](https://store.steampowered.com/eula/1393600_eula_0)
- [Retinues](https://github.com/bolaft/bannerlord-retinues)(라이선스 표기 없음: 코드를 복사하지 않고 방식만 참고)
- [Bannerlord.ReferenceAssemblies](https://github.com/BUTR/Bannerlord.ReferenceAssemblies)
- 이 저장소의 `docs/ui`, `docs/oso`, `docs/omcs`
