# BL 04 — 장비: 대체와 포팅

Dec 01, 2026 · @claude

설치된 PoP 통합 모듈의 장비 2,834개를 배너로드에서 기존 모드로 대신할 수 있는지, 도구로 직접 옮길 수 있는지 검토한 결과다. **기본은 기존 모드 대체, 상징 장비 30~150개만 개인용 직접 포팅**을 권한다. 도구는 문서만 읽었고 설치·실행하지 않았다.

## 1. 기준 정보와 보유 장비

기준: Bannerlord v1.5.7, PoP 3.9.5 통합 모듈, 2026-12-01. 종류별 개수는 `item_kinds1.txt`를 직접 세어 확인했다(2,835줄 - `itm_no_item`).

| 종류 | 아이템 | 고유 메시 |
| --- | ---: | ---: |
| 몸 갑옷 | 817 | 814 |
| 투구 | 599 | 768 |
| 신발 / 장갑 | 120 / 79 | 106 / 63 |
| 한손 / 양손 / 장병기 | 223 / 137 / 149 | 326 / 176 / 142 |
| 방패 | 218 | 206 |
| 말 | 170 | 166 |
| 활 / 석궁 | 71 / 22 | 111 / 18 |
| 화살 / 볼트 / 투척 | 50 / 16 / 63 | 80 / 21 / 72 |
| 권총 / 소총 / 탄 | 6 / 9 / 2 | 6 / 11 / 8 |
| 상품 / 책 | 51 / 32 | 47 / 19 |

메시는 2,852개(2,834개가 모듈 BRF, 18개가 게임 공용), 참조 텍스처 3,047개·1.19GB. 메시 수에는 칼집과 변형이 들어 있다.

## 2. 기존 모드로 대체

Steam 수치는 현재 구독 수, Nexus는 누적 다운로드. Nexus 권한 탭은 접근이 막혀(403) 모두 미확인이다.

| 모드 | 버전·갱신 | 호환 | 수 | 쓰임과 허가 |
| --- | --- | --- | ---: | --- |
| [Open Source Armory](https://steamcommunity.com/sharedfiles/filedetails/?id=3011479883) | 2.1.0 / 2026-11-21 | v1.5.7 | 12.1만 | 갑옷·투구의 기본. **필수 모드로 연결하는 것은 허가, 자산을 직접 넣는 것은 불가** |
| [Open Source Weaponry](https://steamcommunity.com/sharedfiles/filedetails/?id=3010984416) | 2026-11-21 | v1.5.7 | 10.2만 | 무기의 기본. 개별 허가 문구 미확인 |
| [Open Source Saddlery](https://steamcommunity.com/sharedfiles/filedetails/?id=3010990914) | 2026-11-21 | v1.5.7 | 8.3만 | 말·마갑의 기본. 같음 |
| [EOE_Armoury](https://steamcommunity.com/sharedfiles/filedetails/?id=3372040868) | 2026-08-24 | v1.4.8 | 6.8만 | 보조. 1.5.7 동작 미확인, 21.9GB |
| [Swadian Armoury](https://www.nexusmods.com/mountandblade2bannerlord/mods/2349) | 1.1.6 / 2023-11-28 | 1.5.7 미확인 | 77.0만 | 판금 보조. 오래됨 |
| [Vlandian Steel](https://www.nexusmods.com/mountandblade2bannerlord/mods/2522) | 1.2.1 / 2026-06-15 | 미확인 | 18.0만 | 병종도 바꿔 겹칠 수 있음 |
| [Xytels Armory](https://www.nexusmods.com/mountandblade2bannerlord/mods/2916) | 2.16 / 2026-11-29 | v1.5.7 | 8.0천 | 활·볼트·방패 보조 |
| [Fantasy Shields](https://www.nexusmods.com/mountandblade2bannerlord/mods/4855) | 1.01 / 2022-12-09 | 미확인 | 6.1천 | 방패 16종 |
| [The Old Realms Armory](https://steamcommunity.com/sharedfiles/filedetails/?id=3025575223) | 2026-05-06 | 1.3.15 | 24.8만 | 판타지 장비가 가장 많지만 **버전이 달라 제외** |
| [Realm of Thrones](https://www.nexusmods.com/mountandblade2bannerlord/mods/2907) | 8.1.2 / 2026-11-30 | 미확인 | 162.7만 | 전면 개조, 외부 자산을 개별 허가로 사용 → 제외 |
| [GoT Westeros Armory](https://www.nexusmods.com/mountandblade2bannerlord/mods/3469) | 2026-08-11 | 1.4.x | 15.5만 | 사전 허가 없는 의존성 사용도 금지 → 제외 |
| [Fantasy Forge 2](https://www.nexusmods.com/mountandblade2bannerlord/mods/7641) | 1 / 2026-09-27 | 미확인 | 2.4만 | 다른 게임 모드에서 옮긴 것이라고 적혀 있어 제외 |

PoP의 배너로드판 공개 배포본은 Nexus 이름 검색과 창작마당 검색에서 찾지 못했다. 개발팀의 현재 계획은 ModDB가 막혀 미확인이다. 장비 전체를 대신하는 모드는 없다.

## 3. 직접 포팅 도구

| 도구 | 버전·날짜 | 역할과 한계 |
| --- | --- | --- |
| [OpenBRF Redux](https://github.com/Swyter/openbrf-redux) | 2026-07-16, GPL-2.0 | BRF를 읽어 OBJ·SMD(리깅)로 내보내기 |
| [brf_sync_tools](https://github.com/markpryk/brf_sync_tools) | 2026-05-09, GPL-2.0 | 명령줄 일괄 처리. OBJ라 스킨 가중치가 없어 무기·방패용 |
| Blender | 설치 안 됨 | 본 재매핑, 자세 정렬, FBX |
| Modding Kit | Steam 도구 | 게임과 같은 버전·같은 드라이브가 필요. 자기 모듈에만 추가 |
| [TpacTool](https://github.com/szszss/TpacTool/releases) | 0.4.0 / 2022-09-07, MIT | 보기·내보내기 전용. 1.5.7 미확인 |
| [tpac-importer](https://github.com/Urien586/bannerlord-tpac-importer) | 0.3.1 / 2026-11-27, MIT | Kit 없이 FBX → tpac. 정적 메시만(스킨·LOD·충돌체·천·투명 없음) |
| [armor-port](https://github.com/sunhawken/bannerlord-tpac-armor-port) | 2026-11-29, 라이선스 없음 | 리깅 갑옷 사례(1.3.x). 방식만 참고 |

## 4. 포팅 절차 (개인용)

1. OpenBRF에서 메시와 LOD를 SMD로, 텍스처 DDS를 PNG로 꺼낸다.
2. Blender: 축·크기 변환 → Warband 본 20개를 `human_skeleton` 28개(리깅용 이름은 `human_skeleton_notused`)로. 이름만 바꾸지 말고 **기본 자세를 맞춘 뒤** 가중치를 옮기고 팔다리 꼬임본에 나눈다.
3. 재질 `pbr_metallic`: `_s` 텍스처는 R 금속, G 광택, B 차폐, A 투과 [A]. Warband의 반사 텍스처에서 금속을 자동으로 알 수 없으므로 재질군(판금·사슬·가죽·천)별 규칙을 정하고 손으로 고친다.
4. LOD 전환 거리 15/22.5/30/50/70/130m. 무기는 전투에서 LOD1을 쓴다 [C].
5. FBX → Modding Kit에서 메시·재질·충돌체(`bo_`, 방패는 `bo_cap_` 추가) → tpac 발행.
6. XML: 갑옷은 `ItemObject`의 `Armor`(`covers_body`, `body_mesh_type`), 무기는 통짜 `Item`으로 먼저, 제작 시스템을 쓰려면 날·가드·손잡이·폼멜로 나눠 `CraftingPiece`. 망토(어깨)는 별도 칸.
7. 값 환산: 무게·방어·피해·길이는 표로. 처음에는 같은 티어의 바닐라 장비 중앙값에 맞춘다.
8. 게임 안 확인: 남녀 체형, 말 탄 자세, 가까이·멀리, 전투 100명.

| 종류 | 1개당(추정) | 자동화 |
| --- | ---: | --- |
| 투척·탄약 | 15~30분 | 높음 |
| 근접 무기(통짜) | 20~45분 | 높음 |
| 투구 | 20~60분 | 높음 |
| 방패 | 30~60분 | 중간 |
| 장갑·신발 | 45~90분 | 중간 |
| 갑옷 | 2~5시간(천·여성형 4~8시간) | 낮음~중간 |
| 활·석궁 | 1~3시간 | 낮음 |
| 마갑 | 3~6시간. 말과 마갑이 한 메시라 분리 필요 | 낮음 |

시간은 실측이 아닌 추정이다. 전량을 손으로 하면 3천~7천 시간, 자동 파이프라인과 표본 검수라도 500~1,250시간으로 본다. 시험 포팅 4개의 실제 시간을 재서 이 표를 바꾼다.

## 5. 저작권

법률 자문이 아니다. 확인하지 못한 조건은 **금지로 다룬다**. 무단 배포 경로는 안내하지 않는다.

| 자산 | 개인 로컬 | 공개 배포 |
| --- | --- | --- |
| TaleWorlds Warband 본체 | 명시 허가 미확인. 비공개 시험에 한정 | 금지로 취급 |
| PoP 팀 | 정책 미확인 | 개별 저작자 허가 없이는 금지. 크레딧 표기는 재사용 허가가 아님 |
| Immersive Pendor | 열람 허용. 다른 모드 포함은 **사전 서면 허가**(README) | 금지 |
| pandol | 저장소 기록상 개인용·재배포 불가 | 금지 |
| Pendor Enhanced | 조건 미확인 | 금지로 취급 |
| VC·NW DLC | 바이너리 제외 | 금지 |
| OSP 자산 | 팩 원본의 조건을 따름 | 저작자·링크·크레딧·**다른 게임 허용**을 확인한 것만. 포럼이 막혀 이번에 확정한 팩은 0개 |
| 이 저장소의 아이콘 64개 | 가능 | 가능(새로 만든 그림) |
| Modding Kit으로 만든 모드 | 비상업 사용 [A] | 비상업 배포. DLC 자산을 쓰면 그 DLC 필수 지정 |

## 6. 종류별 판정

| 종류 | 판정 | 방법 |
| --- | --- | --- |
| 일반 갑옷·투구·장갑·신발 | 기존 모드 대체 | OSA, 필요하면 EOE·Swadian |
| 기사단·노아도르 고유 갑옷·투구 | 직접 포팅(개인용) | 투구 먼저, 갑옷 10~30벌 |
| 일반 근접 무기·투척 | 기존 모드 대체 | OS Weaponry + 바닐라 제작 부품 |
| 룬·유물·전설 무기 | OSP, 안 되면 직접 포팅(개인용) | 통짜 아이템 |
| 방패 | 기존 형태 + 새 문양 | 문양은 새로 그린다. 고유형 10~20개만 포팅 |
| 말·마갑 | 기존 모드 대체 | OS Saddlery |
| 활·석궁·탄약 | 기존 모드 대체 | 바닐라 + Xytels |
| 특수 효과(무기 23종·갑옷 35종) | 자산 제외, C#으로 다시 구현 | `MissionBehavior`의 타격 콜백. 파티클은 바닐라 것 |
| 접두사 43개 | `ItemModifier` | 값 배율과 능력치 표는 `tools/wbmerge/imods.py` |
| 화기 | 제외 | 장전·애니메이션 체계가 없음 |
| 상품·책 | XML로 다시 작성 | 바닐라 메시 |
| VC·NW, 다른 게임 추출물, 출처 불명 | 제외 | — |

## 7. 순서와 통과 조건

1. 게임 버전 고정(1.5.7)과 OSA 3종 설치·동작 확인.
2. 대응표 `equipment_map.csv`: Warband ID, 종류, 티어, 재질, 대체 아이템 ID, 출처 모드, 권리(대체·OSP·개인 포팅·제외). **2,834줄이 모두 채워져야 통과**(제외도 값).
3. 대응표로 PCTF·OSO·OMCS의 장비 세트를 만든다. 대체 모드가 없으면 바닐라로 내려가는 예비 ID를 둔다(모드가 없어도 병종이 벗지 않게).
4. 시험 포팅: 검 1 → 투구 1 → 방패 1 → 리깅 갑옷 1. 시간을 잰다.
5. 통과하면 고유 장비 30개, 이후 최대 100~150개.
6. 공개할 생각이 있으면 처음부터 새로 만든 것과 OSP만 담은 별도 모듈로 나눈다.

## 8. 확인하지 못한 것

- Warband EULA 원문, TaleWorlds 포럼의 OSP 조건, ModDB, Nexus 권한 탭.
- 각 모드의 1.5.7 실제 실행과 서로의 충돌, 변환 도구의 실행 결과.
- 장비별 원저작자(PoP·pandol·Immersive·OSP 구분).

## 출처

- 위 표의 링크. Steam 수치는 2026-12-01에 [공개 API](https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/)로 다시 확인(OSA·OSW·OSS·EOE·TOR)
- [재질 편집기](https://moddocs.bannerlord.com/editor/resource-editors/material_editor/), [무기 제작](https://moddocs.bannerlord.com/asset-management/weapon_smithing/), [자산 FAQ](https://moddocs.bannerlord.com/asset-management/faq/)
- [골격](https://docs.bannerlordmodding.lt/3d/armature_skeleton/), [LOD](https://docs.bannerlordmodding.lt/3d/create_lods/), [방패](https://docs.bannerlordmodding.lt/3d/shields/), [천](https://docs.bannerlordmodding.lt/3d/cloth_physics/)
- [Immersive Pendor README](https://github.com/aroktherevenger/Immersive-Pendor-Beta)
