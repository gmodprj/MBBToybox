# 공성전 맵 교체(PSOS) — 적용 범위 검토

Dec 14, 2026 · @claude

공개 맵 묶음 7종의 장면 파일을 실제로 풀어 지금 설치본(`Prophesy of Pendor Complete`)과 대조했다. **도시 12곳과 성 17곳은 공성에 필요한 진입점을 모두 갖춘 1차 후보**(23번은 잠정 면제, 2절)이고, 세이브에 남는 장면 번호도 그대로 쓴다. 다만 도시는 전투 중 짐 상자와 숨은 보물 상자를 잃지 않도록 소품 하나씩을 더 넣는 것이 좋다(4-1절). 나머지 도시 2곳과 성 여러 곳은 진입점을 보충해야 하고, 묶음 5종은 쓰지 않는 것을 권한다.

기준점: Warband 1.174 (Steam) + WSE2 1.1.5.8 x64 + PoP 3.9.5 Complete(설치본 `build\final2\t5\module`), 기준일 2026-12-14. 파일 대조까지만 했고 **게임에서 띄워 보지 않았다**(6절). 아래의 "쓸 수 있다"는 모두 파일 조건을 채웠다는 뜻이고, 병사가 실제로 성벽에 오르는지는 게임에서 확인해야 한다. 근거 출력은 `docs/psos/evidence/`에 있다.

## 1. 결론

| 묶음 | 판정 | 이유 |
| --- | --- | --- |
| [Native Scene Replacement Pack](https://www.nexusmods.com/mbwarband/mods/6067) 1.5.2 | **1순위(도시)** | 도시 14곳의 거리·성벽 한 벌. 도시 번호가 PoP와 세력까지 겹치고, 공성탑 도시 13·16도 같다. 없는 소품은 장식 1종(`spr_mine_a`, 빈드홀름에만) |
| [MBMC](https://www.nexusmods.com/mbwarband/mods/6378) 1.0 | **1순위(성)** | 성 35곳(31번과 32번은 거의 같은 성이라 실제로는 34가지). 15곳은 파일을 고치지 않고 조건을 채운다. 나머지는 예비 9곳과, 진입점 보충이 필요하거나 걸리는 점이 있는 11곳이다 |
| [SCER 2](https://www.nexusmods.com/mbwarband/mods/6403) 1.2, [Adorno's Llansteffan Redone](https://www.nexusmods.com/mbwarband/mods/6707) 1.0 | **1순위(성 2곳)** | 없는 소품 0, 진입점·출입구 모두 있음. 고치지 않고 그대로만 쓴다(권한 조건, 5절) |
| [52 Native Scenes Megapack](https://www.nexusmods.com/mbwarband/mods/6732) 1.0 | 공성 제외 | 공성 진입점(10·11·15·40~46)이 없는 들판 전투용. 들판 전투 맵으로 쓰려 해도 없는 소품 9종(`spr_mine_a`, `spr_banner_g01` 등)을 따로 처리해야 한다 |
| [33 Calrade Castles](https://www.nexusmods.com/mbwarband/mods/5913) 2 | 제외 | 새 소품 550종(메시 파일 53개)이 필요하고, 대부분 공격측 진입점이 없으며 44개 중 18개는 AI 길(AI 메시)이 없다. 제작자도 장식용이라고 적었다 |
| [Gokiller Castles Scene Pack](https://www.moddb.com/games/mount-blade-warband/addons/castle-scenes-pack) 2020-04-07 | 제외 | Adorno의 새 소품 83종이 필요한데 묶음에 들어 있지 않다. 성 2는 공격측 진입점도 없고, 성 3의 지형 코드 파일은 비어 있다 |
| [Historic Castles Project](https://www.nexusmods.com/mountandblade/mods/1929) 1.2 | 제외(내려받지 않음) | 원작 M&B용이고, 권한 칸이 사용·수정에 허가를 요구하고 다른 게임 변환을 막는다 |
| [Immersive Pendor](https://www.nexusmods.com/mbwarband/mods/6794) 0.510 | 해당 없음 | 장면 22개는 은신처·마을이고 성·도시 공성 장면이 없다 |

## 2. 지금 공성 장면과 교체 방법 (실측)

- 성 40곳(`scn_castle_1~40_exterior`)과 도시 18곳(`scn_town_N_walls` 공성, `scn_town_N_center` 거리)이 공성에 쓰인다. 장면 파일은 PoP 3.9.5 원본 그대로이고(`scn_town_2_center`만 다름), Native 장면과 같은 것은 하나도 없다.
- 장면 파일(`.sco`)은 소품을 번호가 아니라 **이름**(`spr_...`)으로 적는다. 조사 글이 걱정한 "소품 인덱스 불일치"는 생기지 않는다. 대신 이름이 없는 소품과, 이름은 같지만 정의나 동작이 다른 소품(3-3절)을 봐야 한다.
- 거점마다 쓰는 장면 번호와 공성탑 여부는 새 게임을 시작할 때 한 번 정해져 세이브에 남는다. 그래서 **장면 자리를 늘리지 않고 같은 자리의 `.sco`와 `scenes.txt`의 깃발·지형 코드·바깥 지형만 바꾼다.** 세이브의 값은 건드리지 않는다. `scenes.txt`에서 장면 수·순서·이름, 출입 목록, 상자 병종 목록은 PoP 값을 그대로 둔다. 수위와 경계 값은 PoP의 거점 76줄과 도시 묶음이 모두 같아(`0.0`, `0,0`~`100,100`, `-100.0`) 바꿀 것이 없다. 깃발은 도시 묶음의 7·8·20번 거리·성벽만 4352(흐린 물)이고 나머지는 256이다. MBMC는 배정한 성의 설명 파일에서 깃발이 모두 256인 것을 확인했고, 예비 Northmarch만 4352다. 설명 파일에 장면 줄이 없는 Avolire·Six Traitor(그리고 Escalona·Fargrave·Unsettled)는 지형 코드만 쓰고 나머지는 PoP 값을 둔다. MichaelHan의 30·31·32번은 설명 파일이 같고 성 세 곳의 줄이 함께 들어 있다. Overlooking Reef에는 **`scn_castle_49_exterior` 줄의 지형 코드**(`0xb0000500…`, 1,000×1,000)를 쓴다. 첫 줄(`castle_10`, 298×295)은 Viking Earthwood 것이고, Reef의 물체 좌표(세로 487까지)가 그 안에 들어가지 않는다(`evidence/terrain_size.txt`). 같은 줄의 경계 ±1,000,000과 출입 목록 `100000`은 다른 장면과 달라 옮기지 않고 PoP 값을 쓰며, 바깥 지형은 `0`(없음)이라 지금 성 36의 것(평지)을 둔다(`evidence/mbmc_rows.txt`, `mbmc.txt`의 31·32번 지형 칸은 첫 줄을 읽은 값이라 쓰지 않는다). 그 맵의 건물이 경계 안에서 제대로 나오는지는 게임에서 본다.
- 공성탑을 쓰는 곳: 도시 13·16, 성 1·2·4·7·8·9·11·13·21·34·35·38. 나머지는 사다리다. 탑 자리에는 탑 맵, 사다리 자리에는 사다리 맵을 넣으면 스크립트를 고치지 않아도 될 것으로 본다(추정). 진입점 번호와 소품이 있다는 것까지 확인했고, 탑이 성벽에 닿는 위치와 병사가 오르는 길은 게임에서 봐야 한다.
- 공성에 필요한 진입점: 0·10·11·15·40~46, 탑은 47·50~55도. 수비측 출격은 0·3. 시가전은 거리 장면의 0·2·23~28. 방문은 1·2·7·24 등. 23번은 지금 성 4곳(11·12·14·15)에도 없고 스크립트에 23번을 직접 쓰는 줄도 없어 빠져도 되는 것으로 잠정 판단했다. 변수로 쓰는 경우까지는 가리지 못했으니 시험 교체에서 성 방문을 한 번 본다.
- 출입구(방문 때 문을 눌러 들어가는 곳)는 마을 메뉴 항목 번호로 이어진다. Native와 PoP의 0~8번 항목이 같아서 Native용 장면의 출입구가 그대로 맞는다. 출입구가 없는 맵도 메뉴의 `성 홀`·`감옥`으로 들어갈 수 있다.

## 3. 1차 후보 (장면 파일을 고치지 않아도 공성 조건을 채움)

아래 배정은 공성 방식, 지형(설원·초원·사막), 시작 세력으로 맞춘 **초안**이다. 세력은 새 게임 시작 스크립트의 배정에서 읽었다(`evidence/start_factions.txt`). 겉모습은 게임에서 보고 확정해야 한다.

### 3-1. 도시 12곳과 사막 도시 2곳 (Native Scene Replacement Pack)

| PoP 도시(시작 세력) | 넣을 장면 | 공성 | 비고 |
| --- | --- | --- | --- |
| 1 야빅스홀름, 2 발롱브레, 12 빈드홀름(파이어즈베인) | 묶음의 1·2·12(노드 도시) | 사다리 | 2는 숨은 보물 상자를 더 넣어야 한다(4-1절). 바깥 지형이 바닷가로 바뀐다. 12에만 `spr_mine_a`가 거리·성벽에 1개씩 |
| 4 라리아, 7 말레온, 16 아벤도르(살레온) | 4·7·16(스와디아 도시) | 4·7 사다리, 16 공성탑 | |
| 6 살레온(살레온 왕국) | 6(스와디아 도시) | 사다리 | 시작 때 레이븐스턴에 준 뒤 살레온 왕에게 다시 주어 살레온 왕국 도시가 된다. 바깥 지형: 거리는 평지 → 바닷가, 성벽은 바다 → 바닷가 |
| 8 레이븐스턴, 9 포인스브룩, 11 센더폴, 13 레인(레이븐스턴) | 8·9·11·13(베이기르 도시) | 13 공성탑, 나머지 사다리 | 9·11은 지금도 설원이라 맞는다 |
| 17 날 타르(드'샤르) | 19(사라니드 샤리즈) | 사다리 | 지금도 사막 지형 |
| 10 토르바, 18 이슈코만(드'샤르) | 20, 21(사라니드 두르쿠바·아흐메라드) | 사다리 | 결정 Q4. 초원 도시지만 사막에 가까운 두 곳. 진입점 3을 하나씩 보충해야 한다(4-2절) |

- 14곳 모두 거리(`center`)와 성벽(`walls`)이 같은 도시로 만들어져 있어, 성벽 전투에서 이겨 시가전으로 넘어가도 같은 곳이다. 지금 PoP는 두 장면의 모양이 다르다.
- 술집·상점·투기장 같은 실내 장면은 바꾸지 않는다. PoP가 실내 장면 번호 구간을 대화와 퀘스트 조건으로 쓴다.
- `scenes.txt`에서는 지형 코드와 바깥 지형, 장면 깃발만 바꾸고, 장면마다 따로 적힌 상자 병종 목록(도시 2·6·9·13의 `1055`·`1057`·`1056`·`1053`)은 PoP 값을 그대로 둔다. 묶음 설명서대로 `town_` 자리를 통째로 바꾸면 이 값이 Native 번호(827 등)로 바뀌어 다른 병종을 가리킨다.
> 남은 도시 4곳의 배정(2026-12-14 4단계)은 `PSOS_04_IMPL_START.md` 8절에 있다. 아래는 검토 때의 판단이다.

- 남는 도시: 제국 3곳(3 에토스, 5 야노스, 15 세즈)은 맞는 장면이 없어 지금 것을 둔다. 드'샤르의 초원 도시 세 곳 가운데 두 곳에 사막 장면 두 개를 넣기로 했고(Q4), 지도에서 사막까지 거리가 가까운 18 이슈코만(6.1)·10 토르바(6.6)로 정했다. 14 싱갈(7.1)은 지금 것을 둔다. 바꾼 두 곳은 세계 지도는 초원, 전투 장면은 사막이 된다.

### 3-2. 성 17곳

> 나머지 성 23곳의 배정(2026-12-14 3단계)은 `PSOS_04_IMPL_START.md` 7절에 있다.

| 성(시작 세력, 지형) | 넣을 장면 | 공성 | 근거·주의 |
| --- | --- | --- | --- |
| 13 켈레단(살레온, 평지) | MBMC 19 Eryas | 공성탑 | 성문 `spr_gate_house_b` 3개의 충돌체가 Native와 다르다(3-3절) |
| 35 해링고스(살레온, 평지) | MBMC 34 Six Traitor | 공성탑 | |
| 34 군데르스 산장(파이어즈베인, 숲) | MBMC 20 Karlsfell | 공성탑 | 숲 지형, `spr_suspension_bridge_a` 15개 |
| 7 고갯마루 요새(파이어즈베인, 설원) | MBMC 25 The Rock | 공성탑 | 땅은 설원, 바깥 지형은 평지 → 설원 것으로 바꿔 쓸지 게임에서 본다. 감옥 출입구 없음(메뉴로) |
| 4 에바솔데(레이븐스턴, 평지) | MBMC 12 Crow's Stronghold(싱글판) | 공성탑 | 바깥 지형이 평지 → 바닷가 |
| 8 펜브레(레이븐스턴, 평지) | MBMC 27 Claremont | 공성탑 | 바깥 지형이 평지 → 바닷가. 출입구 없음(메뉴로) |
| 21 렐라 성채(제국, 평지) | MBMC 29 Muidestein(싱글판) | 공성탑 | 소품 162개로 가벼움. 출입구 없음(메뉴로) |
| 10 무쇠참나무(파이어즈베인) | MBMC 30 Viking Earthwood | 사다리 | 지형 코드가 지금 성 10과 같다. 출격문 왼쪽이 Complete에서는 부서지지 않는다(3-3절) |
| 31 용기방패(살레온) | MBMC 18 Krak des Serfes | 사다리 | 지형 코드가 지금 성 31과 같다 |
| 6 다곤(레이븐스턴) | Llansteffan Redone | 사다리 | 지형 코드가 지금 성 6과 같다 |
| 24 케넷(살레온, 평지) | MBMC 10 Château de la Marche(싱글판) | 사다리 | |
| 26 일곱 십자가 성채(살레온, 평지) | MBMC 21 Tower of Eternity | 사다리 소품 없음 | 지금 성 26도 사다리 소품이 없다 |
| 36 흐롤프손(파이어즈베인, 평지) | MBMC 31 Overlooking Reef | 사다리 | 성문 `spr_gate_house_b` 1개 |
| 32 크누다르(파이어즈베인, 평지) | MBMC 1 Avolire | 사다리 | 소품 283개로 가벼움. 출입구 없음(메뉴로). 바깥 지형은 지금 것(평지)을 둔다 |
| 15 사바도르(제국, 평지) | SCER 2 | 사다리 | 소품 142개로 가벼움 |
| 17 사이두 샤리프(드'샤르, 초원) | MBMC 11 Forteresse de Mornas(싱글판) | 사다리 | |
| 30 무카다스 파니(드'샤르, 세계 지도는 사막) | MBMC 16 Oasis(싱글판) | 사다리 소품 없음 | 장면의 땅과 바깥 지형이 초원 → 사막으로 바뀐다. 세계 지도에서는 사막 위에 있어 오히려 맞다. 넣기로 함(Q4) |

진입점 검사를 통과해 바꿔 넣을 후보로 둔 예비 장면(출입구나 23번이 없는 것도 있고, 아래 조건이 저마다 다르다): Death Lighthouse(32), Escalona(15), Northmarch(17, 소품 3,573개), Wizard's Tower(22), Lakeview(24), Nordhaven(26), Muros de Cecilia(4), Fall of Fargrave(5), Volcanic Keep(6). Death Lighthouse는 Overlooking Reef와 소품 918개가 같은 자리에 있는 사실상 같은 성이라(931개 가운데, `evidence/duplicates.txt`) 둘 중 하나만 쓴다. 나머지까지 쓰면 사다리 성을 더 늘릴 수 있다. 다만 Wizard's Tower에는 없는 소품이 하나 더 있고(`multiplayer_coop_item_drop` 1개), Wizard's Tower와 Fall of Fargrave에는 Complete에서 부서지지 않는 문(`spr_castle_f_door_a`)이 하나씩 있어 그 문으로 길이 막히는지 봐야 하고, Escalona·Muros·Volcanic에는 공성탑 소품이 서 있어 사다리 공성에서 움직이지 않는 장식이 된다.

### 3-3. 함께 넣어야 하는 것

| 항목 | 내용 |
| --- | --- |
| 없는 소품 6종 | `mine_a`, `prison_cart`, `prison_cart_door_left`·`_right`, `suspension_bridge_a`, `rock_bridge_a`를 `scene_props.txt` 끝에 더한다. 감옥 수레 문 2종은 트리거가 2개씩 있고, 그 안의 소리 번호(160·161)와 입자 번호(37·38)가 Native 기준이라 Complete에서는 같은 번호가 만남 대사 소리와 촛불이다. 같은 이름의 Complete 번호(소리 360·361, 입자 40·41, `evidence/codex2_checks.txt`)로 바꾸거나, 전투에 필요 없으니 트리거를 빼고 넣는다. 파일 머리의 소품 수도 함께 늘리고, 이미 있으면 더하지 않는다 |
| 메시 파일 | 게임 본체 `CommonRes`의 `wb_mp_objects_a.brf`, `prisonCart.brf`에 들어 있다. `module.ini`에 `load_resource` 두 줄을 더하면 된다. 두 파일이 쓰는 재질 7종이 모두 Complete에서 이미 로드되는 것을 확인했다. 파일을 새로 배포하지 않는다 |
| 없는 식물 2종 | `dry_bush`, `dry_leaves`. 게임 본체 `Data/flora_kinds.txt`에는 있고 Complete의 파일에는 없다. 정의 두 개를 끝에 더한다. 메시는 Complete가 이미 로드하는 `tree_f.brf`에 있다 |
| 모양이 다른 소품 | Native와 이름이 같고 메시가 다른 것이 37종인데, 후보 장면에 쓰인 28종은 거의 음식·그릇·깃발·화로다. **충돌체까지 다른 것은 `spr_gate_house_b`(성문)와 `spr_cauldron_a`(솥) 두 종**이다. 성문이 든 Eryas·Overlooking Reef(예비 Death Lighthouse도)는 병사가 성문을 지나는지 따로 본다 |
| 동작이 다른 소품 | Native에서는 부서지는 문인 `spr_castle_f_door_a`, `spr_earth_sally_gate_left`가 Complete에서는 트리거 없는 고정 소품이다. 배정한 장면 가운데 성 10(Viking Earthwood)과 도시 1 성벽에 왼쪽 출격문이 하나씩 있다. 그 문은 부서지지 않으니 막힌 길이 될 것으로 본다(추정) |

## 4. 장면 파일을 고쳐야 하는 것

`.sco`에 물체를 더하는 쓰기 도구가 필요하다. 지금 `tools/wbmerge/sco.py`는 읽기 전용이다.

### 4-1. 도시에 더 넣을 것

고치지 않아도 공성은 진행되지만, 지금 도시에 있는 것이 사라진다.

| 소품 | 지금 | 새 장면 | 잃는 것 |
| --- | --- | --- | --- |
| `spr_inventory` | 도시 성벽 18곳에 1개씩 | 14곳 모두 없음 | 도시 공성 중 플레이어가 짐을 여는 자리. 작은 지도의 표시도 사라진다(없을 때의 처리는 스크립트에 있어 오류는 나지 않는다) |
| `spr_container_chest_b` | 도시 2·13 거리에 1개씩 | 13에는 있음, **2에는 없음** | 발롱브레의 숨은 보물 상자(`trp_bonus_chest_3`). 안의 물건을 꺼낼 길이 없어진다(도시 6·9에도 상자 병종 `1057`·`1056`이 적혀 있지만 지금 장면에 상자형 소품이 없다) |

도시 1·16의 거리·성벽과 13·17의 성벽처럼, 새 장면에는 상자 소품이 있는데 PoP 쪽 상자 병종이 없는 자리는 열었을 때 어떻게 되는지 확인이 필요하다. 지금 성 28에도 병종 없는 상자(`spr_chest_a`)가 하나 있다.

### 4-2. 진입점 보충

| 장면 | 빠진 것 |
| --- | --- |
| 묶음 도시 20(거리), 21(성벽) | 진입점 3(21은 수비측 출격 자리). 넣기로 해 쓰기 도구로 보충한다(Q4) |
| MBMC 8 Theodosian Walls | 1(23은 잠정 면제) |
| MBMC 35 Brenawacht(공성탑) | 0(공격측·플레이어 시작)(23은 잠정 면제) |
| MBMC 14 Monastery, 28 Unsettled, 7 Stonehill | 2·7·23·24(방문용) |
| MBMC 2 Eldren | 2·**3(출격)**·7·23·24·44(수비) |
| MBMC 3 Numenor | 1·2·7·23·24·46(수비) |
| MBMC 13 Sea Raider | 2·7·23·24·46(수비) |
| MBMC 33 Camp of Hawks | 1·2·7·23·24·44(수비) |
| MBMC 9 Brunwud | 0, 멀티플레이 배치 |
| MBMC 23 Nighthelm | 진입점은 모두 있다. 눈 덮인 폐허 소품 4종(5개)을 쓰려면 소품 정의, `destroy_snowy.brf` 로드, 없는 재질과 그 텍스처를 모두 더해야 한다. 소품 5개를 지우는 쪽이 간단하다 |

## 5. 권한과 출처 표시

| 묶음 | 조건(페이지 기준) | 지킬 것 |
| --- | --- | --- |
| MBMC | TaleWorlds OSP 라이선스 | 제작자별 이름을 크레딧에 적는다. 수정 가능 |
| Native Scene Replacement Pack | OSP. 누구나 어떤 목적으로든 쓸 수 있고 허가가 필요 없다. 출처를 밝히고, 고쳤으면 고쳤다고 적어야 한다 | 크레딧 `The Bowman, Native Scene Replacement Pack (modifications applied)` |
| SCER 2 | 크레딧으로 사용, 수정 허용. 단 생성형 AI로 고치려면 먼저 문의. 재업로드 금지 | **고치지 않고 그대로** |
| Llansteffan Redone | 크레딧으로 사용. 수정은 허가 필요 | **고치지 않고 그대로** |

고치지 않기로 한 두 장면이 게임 확인에서 수정이 필요한 것으로 나오면, 고치지 말고 예비 장면으로 바꾼다. 권한은 2026-12-14에 각 페이지에서 읽었다.

이 저장소는 공개라 장면 파일은 커밋하지 않는다(`CLAUDE.md` 3-2, 9장). 저장소에는 배정표와 파일 해시만 두고, 빌드는 각자 내려받은 `download/scenes/`에서 읽는다.

## 6. 확인하지 못한 것과 위험

| # | 내용 | 확인 방법 |
| --- | --- | --- |
| R1 | **성능.** 배정한 자리만 견주면 도시 성벽은 소품 101~237 → 965~2,078개, 식물 43~369 → 799~2,643개, AI 면 251~873 → 4,896~7,378개다. 도시 거리도 소품 96~466 → 778~1,923개. 성은 소품 57~383 → 142~1,257개. 대규모 공성에서 프레임이 얼마나 떨어지는지 모른다 | 같은 병력으로 앞뒤 프레임 비교 |
| R2 | 병사가 사다리·성벽·문을 실제로 잘 지나는지. 공성탑 소품 수가 장면마다 5~9개로 다르고(지금은 6개), Oasis와 Tower of Eternity에는 사다리도 탑도 없어 다른 길로 올라야 한다 | 구조가 다른 장면마다(탑, 사다리, 사다리 없음, `gate_house_b` 성문) 공격과 수비를 한 번씩 끝까지 |
| R3 | 병사 AI(공성탑 밀기 8자리, 공성 궁병의 높이 2.5 m·거리 45 m 조건)와 전장 지휘 카메라가 새 지형에서 그대로 맞는지. 코드는 장면 이름이나 좌표에 묶여 있지 않다 | R2와 함께 |
| R4 | 없는 소품·식물 이름을 만났을 때 엔진이 건너뛰는지 멈추는지. 3-3절대로 넣으면 피한다 | 넣은 뒤 `rgl_log` |
| R5 | 보물 상자가 있는 도시(2·13)에서 물건이 그대로 열리는지, 기존 세이브가 열리고 다시 저장되는지 | 시험 세이브 사본으로 열기 → 저장 → 다시 열기. 설치를 되돌린 뒤에도 그 세이브가 열리고 물건이 남는지 |

## 7. 조사 글의 제안에 대한 판정

| 제안 | 판정 |
| --- | --- |
| 성은 MBMC, 도시는 Native Scene Replacement Pack 우선 | 맞다. 실측으로도 같은 순서 |
| 35개 성 교체 | 진입점 검사를 통과한 MBMC는 예비를 포함해 24곳(같은 성 한 쌍이 있어 실제로는 23가지, Wizard's Tower는 소품 하나를 더 처리해야 함), 1차 권장은 15곳(+SCER 2·Llansteffan) |
| 15도시 | 파일에 든 도시는 14곳(1·2·4·6·7·8·9·11·12·13·16·19·20·21)이고 페이지 표기도 "partial"이다 |
| 33 Calrade, Gokiller도 함께 | 빼는 것을 권함(1절) |
| 세력별 맵 디자인 | 시작 세력에 맞춘 배정(3절)으로 대신한다. 주인이 바뀔 때 맵이 바뀌는 것은 장면 자리와 슬롯 갱신이 필요하고, 성을 빼앗았다고 건물이 바뀌는 것은 어색해 권하지 않는다 |
| 다단계 공성 | PoP에 이미 성벽 → 시가전 → 성 내부 전투가 있다. 도시 장면을 바꾸면 성벽과 시가전이 같은 도시로 이어져 효과가 난다. 새 단계를 만들 필요는 낮다 |
| 요새 등급별 맵 변경(OSO 연계) | 보류. 기사단 요새는 AI 공성 대상이 아니어서 방어 시설은 빼기로 이미 결정했다(`docs/oso/OSO_DECISIONS.md` A33). 등급에 따라 겉모습만 바꾸는 것은 그 결정에 들어 있지 않지만, 등급마다 장면 자리와 맵이 따로 필요하고 전투에는 쓰이지 않아 도시·성 교체 뒤로 미룬다 |
| 개발 순서 1~10단계 | 시험 교체 → 도시 → 성 → 보충이 필요한 맵의 4단계로 줄인다(8절) |

## 8. 이식 순서 제안 (구현 결정을 받으면)

1. **시험 교체 6곳**: 도시 16 아벤도르(공성탑)·2 발롱브레(사다리, 보물 상자), 성 13 켈레단(공성탑, 성문)·31 용기방패(사다리)·26 일곱 십자가 성채(사다리 없음)·15 사바도르(움직이는 사다리). 넣을 소품, `module.ini` 줄, 4-1절의 상자를 넣는 쓰기 도구도 함께 만든다. 게임에서 R1~R5를 모두 통과해야 다음으로 간다.
2. **도시**: 나머지 10곳과 사막 도시 2곳(진입점 3 보충).
3. **성**: 나머지 13곳. 겉모습이 안 맞으면 예비 장면과 바꾼다.
4. **진입점 보충이 필요한 맵**(4-2절): 하고 싶으면 그 뒤에.

구현은 빌드 체인의 새 단계(25단계) 생성기 하나로 한다: 배정표(JSON, 원본·대상 파일 해시) → `scenes.txt`·`scene_props.txt`·`module.ini`·`flora_kinds.txt` 수정 → `SceneObj`에 복사. 되돌리기는 배정표에서 빼고 다시 빌드하거나, 설치 전 백업한 `SceneObj` 파일 45개(도시 14곳 28 + 성 17)와 설정 파일 4개를 되돌리는 것이다.

## 9. 대조 방법

이 문서의 개수는 검증에 쓰는 실측값이라 만·천 단위로 줄이지 않고 그대로 적는다. 정리 문서(`reports/`)는 저장소 표기를 따른다.

- 읽기 도구 `tools/wbmerge/sco.py`(새로 만듦, 읽기 전용)로 소품·진입점·출입구·AI 면을 뽑아 Complete의 `scene_props.txt`·`Data/flora_kinds.txt`와 견줬다. 출력은 `docs/psos/evidence/`: 묶음별 `fit_*.txt`·`mbmc.txt`·`towns.txt`, 설치본 `complete_*.txt`, 배정 검사 `assignment_check.txt`, 규모 비교 `scale.txt`, 소품 차이 `props_diff.txt`, 상자·트리거 `boxes_and_triggers.txt`, 재질 `materials.txt`, 묶음별 요약 `summary.txt`, 지형 크기 검사 `terrain_size.txt`, 시작 세력 `start_factions.txt`, 2차 검수 확인 `codex2_checks.txt`. Immersive Pendor의 장면 구성과 권한 조건은 페이지에서 읽은 것이라 근거 출력이 없다. 지형 코드와 트리거 원문은 줄였다.
- 받은 파일은 `download/scenes/`(git 제외)에 묶음마다 따로 풀었다.

| 묶음 | 받은 파일 | 장면 |
| --- | --- | --- |
| MBMC | 9.2 MB rar | 42개(성 35곳, 멀티·싱글 판 포함) |
| Native Scene Replacement Pack | 24.6 MB zip | 117개(도시 14곳) |
| SCER 2 / Llansteffan | 233 KB / 379 KB zip | 1개씩 |
| 52 Megapack | 60.1 MB zip | 맵 52개(시험 모듈 포함 `.sco` 642개) |
| 33 Calrade | 220.2 MB zip | 44개, 메시 53개 |
| Gokiller | 285 KB rar(MD5 페이지 값과 같음) | 4개 |

## 출처

- [(OSP) - Native Scene Replacement Pack (Warband). – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6067)
- [MBMC Scening Q3 2019 – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6378)
- [SCER 2 castle LSP – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6403)
- [Adorno's Llansteffan Redone – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6707)
- [52 Native Scenes Megapack by Iceqatius (OSP) – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6732)
- [33 Calrade castles and fortresses – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/5913)
- [Castles Scene Pack – ModDB](https://www.moddb.com/games/mount-blade-warband/addons/castle-scenes-pack)
- [Historic Castles Project – Nexus Mods](https://www.nexusmods.com/mountandblade/mods/1929)
- [Immersive Pendor – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6794)
