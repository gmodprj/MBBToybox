# PCTF 트리 명세 (공통 설정파일)

> 2026-12-18 [기사단 전용 손발 배정판](../../../docs/armor_sets/README.md)은 아래 명세에서 파생된다. 원래 명세를 그대로 설치하면 해당 파일이 구형 공용 장갑과 신발로 돌아간다. 전용판은 b3 이후 기사단 장비 모듈과 함께 사용한다.

게임 밖에서 PCTF 트리를 정의하는 공통 설정파일(트리 명세)이다. 지금 있는 명세:

| 명세 | 생성기 | 공용 파일 자리·이름 | 내용 |
| --- | --- | --- | --- |
| `pctf_tree.json` | `build_phoenix.py` | 3 `불사조 군단` | 35병종(수련병 → 견습 3종 → 6계열 T3~T7, 영웅 1) |
| `phoenix12.json` | `build_phoenix12.py` | 4 `불사조 군단 12트리` | 12개 독립 트리 84병종(일반 6·특수 3·영웅 3) + `성전 불사조 총사대` 12병종(Pool 84~95, 2026-12-08). 장비에 맞춘 스킬·숙련 규칙은 `docs/pctf-phoenix12-tree-plan.md` |
| `orders/<기사단>.json` 18개 | `build_orders.py` | 10~27 `<기사단> 군단` | 불사조 군단 12트리 + 총사대(13트리 96병종)를 틀로 머리·몸통·말·방패·기병창을 그 기사단(문화권) 장비로, 이름을 기사단에 맞게(2026-12-10). `docs/pctf-order-legions-plan.md` |

명세는 생성기가 설계서 수치로 만든다. 고칠 때는 생성기를 고쳐 다시 실행한다. `tools/pctf/tree_cfg.py`가 이것을 PCTF 공용 파일(`pctfshared<자리>.json`, 게임 안 설정 → 파일 목록)로 바꾸고, 넣기 전에 게임과 같은 검증 규칙과 아래 장비 정책을 검사한다.

## 명령

```
py -I -X utf8 tools/pctf/tree_cfg.py catalog --out build/pctf_tree/catalog.md   # 불사조·효과(스킬) 장비, 허용 접두사
py -I -X utf8 tools/pctf/tree_cfg.py compile tools/pctf/trees/pctf_tree.json      # build/pctf_tree/pctfshared<자리>.json + 검사
py -I -X utf8 tools/pctf/tree_cfg.py dump build/pctf_tree/pctfshared3.json        # 트리 표로 확인
py -I -X utf8 tools/pctf/tree_cfg.py install tools/pctf/trees/pctf_tree.json      # WSE 폴더에 쓰기(막히면 build/pctf_tree/install에 준비)
py -I -X utf8 tools/pctf/tree_cfg.py install tools/pctf/trees/orders/*.json      # 명세 여러 개를 한 번에(목록 파일에 함께 넣음)
py -I -X utf8 tools/pctf/tree_cfg.py extract <공용 파일> <명세.json>              # 게임에서 만든 파일 → 명세
py -I -X utf8 tools/pctf/test_tree_cfg.py <모듈 폴더>
py -I -X utf8 tools/pctf/tree_audit.py tools/pctf/trees/phoenix12.json --intent C10   # 장비 대비 스킬·숙련·요구치 점검(읽기 전용)
```

모듈 폴더는 환경 변수 `PCTF_MODULE_DIR` 또는 `tree_cfg.py`의 `--module <폴더>`로 바꾼다(기본은 설치된 게임). 생성기(`build_phoenix12.py`·`build_orders.py`)와 `tree_audit.py`는 환경 변수를 따른다.

`compile`·`install`은 장비 요구치(힘·승마·강궁·방패·강투)와 말 위 사용 불가 무기를 경고로 알린다(게임은 그대로 받으므로 실패로 세지 않음). 분류 코드는 `tree_audit.py` 머리말.

WSE 폴더(문서 폴더)는 Windows 랜섬웨어 방지가 Python·PowerShell 쓰기를 막는다(2026-11-27). 그때 `install`은 `build/pctf_tree/install`에 공용 파일과 목록 파일(기존 목록 + 이 자리들)을 준비하고, 사용자가 탐색기로 그 파일들을 WSE 폴더에 복사한다.

2026-12-29 [일괄 설치 보호](<../../../docs/complete_checks/Warband 후속 검증 종료 정리 (빌드·공방).md>)부터 설치 도구는 게임을 닫고 사용하는 것을 전제로 한다. 기존 대상과 목록을 `build/pctf_tree/before-*/` 아래에 보관하며 `new-files.json`에는 이전에 없던 이름을 적는다. 파일 교체 후 목록을 마지막에 쓴다. 오류 시 변경된 대상만 역순으로 복구한다. 복구 미완료 메시지가 있거나 강제 종료했으면 현재본을 별도 보존하고 그 실행의 백업과 준비본을 대조한다. 다른 변경이 있으면 덮지 않는다. CLI 자리 1은 화면 2번이다.

게임 안에서 야영 → `부대 관리` → `병종 공방` → `병종 공방 열기` → 설정 → 파일 목록에서 이 이름 → `선택 파일 불러오기`(이 세이브만) 또는 `자동 동기화 켜기`. 불러오면 Pool 270개 전체의 트리·프로필이 파일 내용으로 바뀐다(다른 트리는 지워짐). 파티 병력은 그대로.

## 최상위 키

| 키 | 뜻 |
| --- | --- |
| `file.slot`, `file.name` | 공용 파일 자리(1~29, 0은 기본 공용 파일이라 설치 안 함. 2026-12-10에 1~9에서 늘림), 목록 표시 이름 |
| `recruit_cost` | 기본 모집 비용(0 = 50디나르, -1 = 무료) |
| `active_tree` | 활성 트리(1부터, 또는 트리 이름) |
| `tier_order` | 쓸 수 있는 티어 이름 |
| `tier_rules` | 티어별 장비 정책(아래) |
| `trees` | 트리 1~20개 |

## 트리·병종

트리: `name`, `recruit`(모집 사용), `recruit_cost`(0 = 기본), `root`(생략하면 부모가 없는 첫 병종), `nodes`.

병종(`nodes`의 항목):

| 키 | 뜻 |
| --- | --- |
| `key` | 트리 안 고유 이름(승급 연결용) |
| `name` | 병종 이름(없으면 PCTF 기본 이름) |
| `type` | 신병·보병·중보병·창병·궁병·석궁병·기병·중기병·궁기병·특수병(병과 기본값이 이것을 따름) |
| `tier` | `tier_order`의 이름. 장비 정책 검사 기준 |
| `up` | 승급 대상 `key` 목록(최대 4, 앞 2개가 파티 화면 버튼) |
| `level` | 목표 레벨(0~62, 0이나 적지 않으면 지정 없음. 올리기만 됨. 63은 엔진이 1979로 만들어 받지 않는다) |
| `stats` | `힘 민첩 지능 매력(옛 표기 카리스마도 받음)`, `한손 무기 양손 무기 폴암 활 석궁 투척 화기`(0~999, `화기`는 2026-12-02부터), `강철 피부 강타 강투 강궁 무기 숙련 방패 운동 승마 기마 궁술`(0~15). 적지 않은 값은 파일에 쓰지 않아 세이브의 현재 값이 남는다 |
| `equip` | `무기1~무기4 머리 몸통 발 손 말` → `"itm_id"` 또는 `"itm_id@접두사"`. 접두사: 영문 id·한국어 이름, `최고`(아이템이 허용하는 가장 좋은 것), `티어`(그 티어의 `armor_imod`). 아이템이 허용하지 않는 접두사는 컴파일 오류 |
| `upgrade_cost`, `wage`, `upgrade_xp` | 승급 비용(1명)·주급·승급 경험치(0 = 게임 기본) |
| `class` | 병과 직접 지정: 보병·궁수·기병·궁기병 또는 병과 번호 0~8(5번째 이후 부대, 게임 화면의 번호 − 1). 없으면 유형을 따름 |
| `pool` | Pool 번호 고정(0~269). 없으면 앞에서부터 차례로 |

## 장비 정책(`tier_rules`)

| 키 | 검사 |
| --- | --- |
| `phoenix_armor` | 머리·몸통이 이름에 '불사조'가 든 장비 |
| `order_armor` | 머리·몸통이 명세 최상위 `order_armor_items`(기사단·문화권 장비 아이디 목록) 안에 있다(기사단 군단, 2026-12-10) |
| `armor_imod` | 머리·몸통의 접두사가 이 값(`티어` 표기의 기준이기도 함) |
| `effect_weapons` | 무기 칸 4개 중 효과(스킬) 장비 최소 개수. 효과 장비 = 아이템 설명에 `[효과]` 줄이 있는 것 |
| `effect_weapons_ranged` | 활·석궁·총을 든 병종의 최소 개수(효과 탄약이 없어 탄약 칸을 하나 뺀다) |
| `all_best` | 모든 장비가 그 아이템의 최고 접두사 |
