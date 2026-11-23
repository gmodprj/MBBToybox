# Mount & Blade Warband PoP PCTF Phase 0 Audit 정리 (병종 ID·슬롯·승급·메뉴)

Nov 23, 2026 · @claude

`Prophesy of Pendor Complete`의 컴파일 파일 10종에서 연산 15.7만 개를 전수 분석했다. Pool 병종은 `troops.txt` 끝(현재 1,209번 뒤)에 추가해도 기존 병종 범위 반복에 걸리지 않고, 진입 메뉴와 UI 삽입 위치도 정해졌다. **Phase 0 완료 조건 5개 중 세이브 구조만 게임 내 시험이 필요해 남았다.**

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 빌드 | Warband 1.174 (Steam) |
| 로더·프레임워크 | WSE2 설치됨, 버전 미확인 |
| 대상 모듈 | `Prophesy of Pendor Complete` (사용자 결정, 2026-11-23) |
| 필요 런타임 | Python 3 (`py -I -X utf8`) |
| 호환 모드 수 | 해당 없음 |
| 기준일 | 2026-11-23 |

수치는 2026-11-23의 Complete 파일을 읽기 전용으로 측정한 값이다. 게임 파일은 변경하지 않았고 게임을 실행하지 않았다.

- 작업 유형: 모드 조사(유형 B). 생략: 4~6단계(파일 변경·설치 없음).
- 재현: `py -I -X utf8 tools/pctf/phase0_audit.py <Complete 폴더> build/pctf_audit`
- 상세 표: `build/pctf_audit/`의 `troops.csv`, `slots.csv`, `troop_ranges.csv`, `open_ended_troop_compares.csv`, `op_sites.csv`, `camp_menu_options.csv`, `presentation_ui.csv`, `key_scripts.csv`, `main_party_add_sites.csv`, `summary.json`

## Phase 0 완료 조건

| 설계서 조건 | 상태 | 결과 |
| --- | --- | --- |
| ID 영역 | 확정 | Pool은 `trp_noldor_lady_2`(1,208번) 뒤에 추가 |
| 승급·모집 코드 위치 | 확정 | 아래 "승급·모집 코드" |
| UI 삽입 위치 | 확정 | `menu_camp_action`, 새 Presentation은 끝에 추가 |
| 컴파일·패치 경로 | 확정 | 컴파일 txt 끝 추가 + 지정 위치 패치 |
| 저장 구조 | **미확인** | 런타임 편집값의 세이브 유지는 프로토타입 필요 |

## 병종·ID

| 항목 | 값 |
| --- | ---: |
| 전체 병종 | 1,209 |
| 영웅 플래그 | 716 |
| 일반 병종 | 493 |
| 승급 대상이 있는 병종 | 157 |
| 2분기 병종 | 49 |
| 부모가 여럿인 병종 | 11 (최대 부모 11) |
| 전역 변수 | 1,479 |
| 스크립트 / 메뉴 / Presentation | 799 / 384 / 61 |
| 이름에 `pctf`가 들어간 기존 항목 | 0 |

끝 추가의 안전성:

- 병종 번호 범위 반복 44종의 상한 최댓값은 1,202다. 1,209번 이후는 어떤 범위에도 들어가지 않는다.
- 태그가 붙은 병종 참조의 최댓값은 1,208이고, 목록 끝을 가리키는 참조는 0건이다.
- 상한이 없는 병종 번호 비교는 12곳이며 아래와 같이 분류했다.

| 위치 | 수 | 판정 |
| --- | ---: | --- |
| 영주·인물 값 유효성 검사(`decide_faction_ai`, 궁정, 대신 대화 등) | 8 | 해당 값에 Pool 병종을 넣지 않으면 영향 없음. 값의 출처는 일부만 추적 |
| `assign_lords_to_empty_centers` | 1 | 영주 범위 반복 안이라 영향 없음 |
| `pop3_heartbeat_resolve`의 `gt trp_eventide_knight` | 3 | 기사단 병종 슬롯 비교. **Pool 병종을 기사단으로 지정하면 점수 -50 오판** |

세 번째 항목의 값은 거점 슬롯 289와 세력 슬롯 68에서 온다. MVP는 CKO를 제외하므로 PCTF가 이 슬롯에 쓰지 않으면 안전하다. 후속 CKO 연계 시에는 이 비교를 먼저 고쳐야 한다.

## 슬롯

| 대상 | 고유 슬롯 수 | 최대 번호 | 번호가 변수인 참조 |
| --- | ---: | ---: | ---: |
| troop | 241 | 694 | 392 |
| party | 197 | 661 | 133 |
| faction | 68 | 202 | 54 |
| item | 31 | 67 | 12 |
| quest | 24 | 26 | 0 |
| player | 21 | 39 | 67 |
| scene | 2 | 10 | 6 |

슬롯 설계 제안:

1. 트리·노드·Profile 데이터는 **PCTF 전용 데이터 병종**(`trp_pctf_data_*`)의 슬롯에 저장한다. 기존 코드가 이 병종에 접근하지 않으므로 번호 충돌이 없다.
2. Pool 병종 자체의 PCTF 슬롯은 **1000번부터** 쓴다. Pool 병종은 파티 스택으로 기존 스크립트에 전달될 수 있어, 기존 슬롯 번호를 다른 뜻으로 재사용하면 안 된다.
3. 변수 번호 슬롯 참조는 값 범위를 정적으로 다 판정하지 못했다. 그래서 기존 파티·세력 슬롯에는 PCTF 데이터를 넣지 않는다.

## 승급·모집 코드

| 기능 | 위치 | PCTF 영향 |
| --- | --- | --- |
| 승급 XP | `game_get_upgrade_xp` (엔진 훅) | 레벨 기반. 2배 구간은 215~219번뿐이라 Pool은 일반 공식 |
| 승급 비용 | `game_get_upgrade_cost` (엔진 훅) | 레벨 구간별 10~200 골드. 수정 불필요 |
| 승급 트리 버튼 | `game_troop_upgrades_button_clicked` | **Adapter 필요**. Pool 병종은 페이지 50으로 빠짐 |
| 트리 화면 | `prsnt_faction_troop_trees` | 승급 대상을 읽어 표시. UI 구현 참고 대상 |
| AI 승급 | `party_upgrade_with_xp` 9곳 | Pool이 AI 파티에 들어가면 자동 승급 |
| 지원병 | `update_volunteer_troops_in_village` 등 | 세력 병종 기준. MVP 변경 없음 |
| 플레이어 파티 추가 | `party_add_members` 103곳 | PCTF 모집은 자체 스크립트로 처리 |

Complete는 현재 WSE2 전용 연산을 **하나도 쓰지 않는다**. PCTF가 `troop_set_attribute` 같은 연산을 쓰는 순간 Complete는 WSE2 없이 정상 동작하지 않는 모듈이 된다. 이 PC는 이미 WSE2로 실행 중이므로 WSE2 필수로 진행하는 것이 합리적이다.

## 메뉴·UI

- **진입 위치:** `menu_camp_action`의 `mno_action_retire` 앞. 현재 최대 11개라 12개가 되며, Reports가 넘친 17개보다 적다.
- `menu_camp`는 이미 최대 19개 옵션이 있어 사용하지 않는다.

| PCTF 화면 | 참고할 기존 Presentation |
| --- | --- |
| 이름 입력 | `prsnt_name_party` (단순 텍스트 박스) |
| 트리 편집기 | `prsnt_faction_troop_trees` (컨테이너·병종 그림) |
| 설정·목록 | `prsnt_mod_options` (콤보·체크박스·컨테이너) |
| 능력치 | `prsnt_sliders` (슬라이더) |
| 병종 미리보기 | `prsnt_retirement`, `prsnt_marshall_selection` (tableau) |

## 설치 시 참고

- `tools/build_complete.ps1`로 재빌드하면 Complete에 직접 적용한 한글화가 사라진다. PCTF는 **재빌드 뒤 다시 적용할 수 있는 후처리 패치**로 만든다.
- ID는 번호가 아니라 이름으로 찾아야 한다. 아이템 이관 등으로 목록이 바뀌어도 패치가 유지된다.
- 병종·변수 추가 후 기존 세이브 호환은 미확인이므로 시험은 새 게임으로 한다.
- Complete 기반 결과물은 Immersive Pendor 조건에 따라 개인용으로만 쓴다.
- 싱글 플레이 전용 범위다.

프로토타입에서 확인할 항목:

1. 편집한 이름·능력치·장비가 저장·불러오기 뒤 유지되는가.
2. 데이터 병종 슬롯이 저장·불러오기 뒤 유지되는가.
3. 일반 병종이 편집된 인벤토리에서 장비를 어떻게 고르는가.
4. Pool 병종이 Native 승급 창에 편집된 이름으로 표시되고 실제 승급되는가.
5. 텍스트 입력창에서 한글 이름을 입력할 수 있는가.

## 출처

- 로컬: Complete 컴파일 txt, `WSE2 SDK\header_operations_addon.py`
- [Vetrogor/wreck – GitHub](https://github.com/Vetrogor/wreck) (커밋 `027c968`의 연산·병종 헤더, `tools/wbmerge/third_party/wreck`)
- [WSE2 Releases – GitHub](https://github.com/Ruslan-700/WSE2-Releases)
