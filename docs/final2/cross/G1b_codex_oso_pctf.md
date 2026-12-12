# G1b 코드 검토 — OSO2(OSO·OMCS의 변경분, 16·17단계)·PCTF2(PCTF의 변경분, 9단계와 트리 도구)

## 1. 판정 요약

지적 9건: **상 3건, 중 5건, 하 1건**.

- OSO의 B 보너스 기록이 하한에서 남아, 이후 돈을 내고 직접 올린 능력치가 다음 일일 반영 때 다시 내려갈 수 있다.
- 교환 창에서 상대 부대의 쌍둥이가 기존 원본 병종 스택과 합쳐지면, 넘어온 스택의 경험치와 승급 가능 수가 사라진다.
- 트리 컴파일러가 능력치 범위를 검사하지 않아 화면·엔진 상한 밖의 공용 파일을 정상 결과로 만든다.

## 2. 지적

| ID | 심각도(상/중/하) | 관점 | 대상 `파일:줄` | 문제(무엇이 어떻게 틀리는가, 사용자에게 보이는 결과) | 근거(읽은 코드의 흐름) | 실패를 보이는 방법(시험에 더할 단정, 해석기 입력, 게임 조작) | 고치는 안 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CC-01 | 상 | C1, C4, T | `code/tools/wbmerge/oso_ckstat.py:36`, `:132-152`, `:167-177`, `:230-231`; `context/oso/OSO_24_CK_STATS.md:39-51` | B 보너스가 적용된 능력치를 A 화면에서 하한까지 내린 뒤 B 설정도 내리면, 제거하지 못한 보너스가 `APPLIED`에 남는다. 그 뒤 돈을 내고 능력치를 다시 올려도 다음 `oso_daily`가 남은 기록만큼 다시 내려 버린다. | `oso_cks_add`는 하한으로 자른 뒤 실제 변화량만 반환한다. `oso_ck_bonus`는 `APPLIED += 실제 변화량`이므로 하한에서 변화량 0이면 옛 기록이 남는다. A 직접 적용은 능력치만 바꾸고 `APPLIED`를 건드리지 않는다. 보너스 계산은 매일 다시 돈다. 문서는 A와 B를 섞어도 어긋나지 않는다고 명시한다. | 근력 10에 B +5, `APPLIED=5`를 만든다. A에서 근력을 1로 내리고 B 설정을 0으로 저장하면 근력 1·`APPLIED=5`가 된다. 다시 A에서 6으로 올려 비용을 낸 뒤 `oso_daily`를 실행한다. 기대값 6과 달리 1로 내려가는 것을 단정한다. | 하한 때문에 제거되지 못한 B 기록을 목표값으로 정규화하거나, A 직접 수정 시 실제 값에 남아 있을 수 있는 B 기여분과 `APPLIED`를 함께 조정한다. 해당 순서를 시험에 추가한다. |
| CC-02 | 상 | C1, C2, T | `code/tools/pctf/pctf_scripts.py:1563-1577`, `:1609-1617`; `code/tools/pctf/test_core.py:2498-2517` | 교환 창에서 넘어간 쌍둥이 병종이 상대 부대의 기존 원본 병종 스택에 합쳐지면, 쌍둥이 스택의 경험치와 승급 가능 수가 복원되지 않고 사라진다. | 원본 스택 수를 `L15`에 저장한 뒤 쌍둥이를 제거하고 원본 병종을 더한다. 기존 원본 스택과 합쳐지면 최종 스택 수가 줄어 `eq L9,L15`가 실패한다. 경험치 재투입과 `party_stack_set_num_upgradeable`은 이 분기 안에만 있다. 새 교환 sweep은 모든 상대 부대에 이 경로를 실행한다. 현 시험은 상대 부대에 같은 원본 스택이 없는 경우만 검증한다. | 상대 부대에 `POOL+20` 경험치 900·승급 가능 2와 `LEAF+20` 경험치 50·승급 가능 1을 함께 둔 뒤 교환 sweep을 실행한다. 병력 수뿐 아니라 병합 뒤 경험치 950와 승급 가능 수 보존을 단정한다. | 병합 여부를 별도로 판별하고, 기존 목적 스택의 경험치·승급 가능 수와 유입 스택 값을 합쳐 복원한다. 새 스택·기존 스택 두 갈래를 각각 시험한다. |
| CC-03 | 상 | C2, C9, T | `code/tools/pctf/tree_cfg.py:256-265`, `:281-284`, `:306-343`; `code/tools/pctf/pctf_const.py:156-171`; `code/tools/pctf/pctf_scripts.py:1305-1314`; `code/tools/pctf/test_tree_cfg.py:85-106` | 트리 명세의 속성·숙련·기술 값이 허용 범위 밖이어도 컴파일과 공용 파일 검사가 통과한다. 잘못된 값이 게임 병종에 직접 적용된다. | `compile_spec`은 `int(v)`만 하고 `STAT_ALL`의 최소·최대값을 검사하지 않는다. `check_shared`도 `a...`·`f...` 능력치 키를 전혀 검사하지 않는다. 게임 불러오기는 파일 값을 `troop_set_attribute`·`troop_set_proficiency`·`troop_set_skill`에 바로 넘긴다. 시험의 수치 경계는 비용·주급·레벨·승급 경험치·병과뿐이다. | 명세에 `힘: 2`, `화기: 1000`, `강철 피부: 16`을 각각 넣고 `compile_spec`과 `check_shared`가 거부하는지 단정한다. 현재는 해당 능력치만 있는 유효 그래프라면 통과한다. | `STAT_ALL`의 종류별 최소·최대값으로 명세와 공용 파일 양쪽을 검사한다. 범위 밖 값을 파일에 쓰기 전에 실패시키고 경계값 시험을 추가한다. |
| CC-04 | 중 | C2, C9, D, T | `code/tools/pctf/tree_cfg.py:151-164`, `:402-413`, `:605-607`; `code/tools/pctf/tree_audit.py:45`, `:59-80`; `code/tools/pctf/trees/build_phoenix12.py:271-277`; `code/tools/pctf/trees/README.md:26`; `code/tools/pctf/test_tree_cfg.py:108-113` | `compile`·`install`의 장비 요구치 경고가 명세의 `@티어`·`@최고` 접두사 가산 요구치를 빠뜨린다. 걸작 무기 등의 실제 요구 힘이 부족해도 경고하지 않을 수 있다. | 컴파일 단계의 `parse_imod`는 `@티어`·`@최고`를 실제 접두사로 푼다. 그러나 `check_requirements`는 컴파일 결과가 아니라 원래 명세를 바로 `audit_node`에 넘긴다. `audit_node`의 요구치 가산 표는 `masterwork`·`strong` 등 실제 ID만 알아 `티어`·`최고`에는 0을 더한다. 반대로 독립 `tree_audit.load_trees`는 컴파일→추출 뒤 감사한다. | 최고 접두사가 `masterwork`인 무기와 기본 요구치만 충족한 병종을 만든다. 같은 명세에 대해 `check_requirements`는 C1을 내지 않고, 컴파일→추출 뒤 `audit_node`는 `+4` 부족을 내는지 비교한다. | `check_requirements`도 컴파일→추출한 병종을 감사하거나, 감사 전에 `parse_imod`와 같은 규칙으로 접두사를 실제 ID로 푼다. |
| CC-05 | 중 | C9, T | `code/tools/pctf/tree_cfg.py:629-641`, `:657-659` | `tree_cfg.py check`가 손상 오류나 장비 정책 위반을 출력하고도 종료 코드 0으로 끝난다. 자동 검수·CI가 잘못된 파일을 통과시킨다. | `errs`와 `pol`을 계산하고 출력한 뒤 조건 검사나 예외 없이 `return`한다. 최상위도 `main`의 결과를 `sys.exit`에 전달하지 않는다. | `magic`을 틀리게 한 공용 파일로 CLI `check`를 실행해 비정상 종료를 단정한다. 현재는 오류 문구를 출력하지만 종료 코드는 0이다. | `errs` 또는 `pol`이 있으면 `SystemExit(1)`로 끝낸다. 비손상 경고만 성공으로 둘지는 현재 문서 의미대로 분리한다. |
| CC-06 | 중 | C9 | `code/tools/pctf/tree_cfg.py:7-10`, `:547-551`, `:584-598` | 문서화된 선택 출력 경로에 디렉터리가 없는 파일명만 주면 `compile`이 실패한다. 예: `out.json`. | `write_shared`가 항상 `os.makedirs(os.path.dirname(path))`를 부른다. `out.json`의 dirname은 빈 문자열이므로 파일을 쓰기 전에 실패한다. | `tree_cfg.py compile <명세> out.json`을 임시 작업 폴더에서 실행해 `out.json` 생성과 성공 종료를 단정한다. | dirname이 비어 있지 않을 때만 디렉터리를 만든다. |
| CC-07 | 중 | C9 | `code/tools/pctf/tree_cfg.py:547-551`, `:612-628` | 여러 파일 설치 도중 두 번째 이후 쓰기가 실패하면 앞 파일은 이미 WSE 폴더에서 덮였는데 목록 파일은 옛 상태일 수 있다. 예외도 삼켜 종료 코드 0으로 끝나므로 부분 설치가 남는다. | `write_shared`는 대상 파일을 곧바로 `w`로 연다. `install`은 각 공용 파일과 인덱스를 순차 덮어쓴 뒤 전체를 하나의 `try`로 감싼다. `OSError`를 잡은 뒤 준비 폴더만 알리고 다시 예외를 내지 않는다. 롤백도 없다. | WSE 첫 공용 파일 쓰기는 성공하고 둘째 파일 또는 `pctfindex.json` 쓰기에서 `OSError`가 나게 한다. WSE 파일이 전부 이전 상태인지와 프로세스가 실패 종료하는지를 단정한다. | 같은 디렉터리의 임시 파일에 전부 쓴 뒤 모두 성공했을 때 원자적으로 교체한다. 실패하면 기존 파일을 유지하고 비정상 종료한다. |
| CC-08 | 중 | C9, D | `code/tools/pctf/trees/README.md:15-22`; `code/tools/pctf/tree_cfg.py:584-590` | README의 기사단 명세 일괄 설치 명령은 현재 PowerShell에서 동작하지 않는다. `orders/*.json`이 실제 파일 목록으로 확장되지 않고 문자 그대로 전달된다. | 문서는 wildcard 한 개를 인자로 준다. 도구는 `args`를 그대로 순회해 각 문자열을 `open`하며 glob 확장을 하지 않는다. 현재 검수 환경의 셸은 PowerShell이다. | README 20행 명령을 그대로 실행해 literal `orders/*.json`을 열려다 실패하는지 확인한다. | 도구가 `glob`을 직접 확장하고 무일치도 오류로 처리하거나, PowerShell에서 실제 파일 경로 목록을 넘기는 명령으로 문서를 바꾼다. |
| CC-09 | 하 | D | `code/tools/pctf/trees/README.md:55-59`; `code/tools/pctf/pctf_const.py:78-81`; `code/tools/pctf/tree_cfg.py:258-265`; `code/tools/pctf/test_tree_cfg.py:85-95` | README는 `level` 범위를 1~63이라고 하지만 코드와 시험은 0도 유효하게 받는다. 0은 “목표 레벨 지정 없음”이라는 별도 의미가 있다. | 상수 주석은 0을 지정 없음으로 정의하며 컴파일러는 0~63을 받고, 시험도 0을 성공으로 단정한다. | README만 보고 `level: 0`을 잘못된 명세로 판단하는 사용 사례와 실제 컴파일 성공을 대조한다. | 문서를 `0 = 지정 없음, 1~63 = 목표 레벨`로 고친다. |

## 3. 이미 알려진 후보(work/G1A_OPEN.md)에 대한 의견

- 더 넓은 범위가 확인됐다. `work/G1A_OPEN.md:131`은 교환 창 되돌림이 어디서 실행되는지만 미확인으로 남겼다. 실제 호출은 `pctf_scripts.py:1613-1617`의 전체 부대 sweep에 있으며, CC-02처럼 되돌림이 실행되더라도 기존 원본 스택과 합쳐지는 갈래에서는 경험치·승급 가능 수가 사라진다.
- 틀렸다고 판정할 수 있는 기존 결함 후보는 없음.
- `G1A_OPEN.md:147-169`에 이미 적힌 숫자 칸 잘림, 빌드 복사 누락, 옛 시험 입력, 공용 파일 덮어쓰기·자동 동기화 등은 다시 지적으로 세지 않았다.

## 4. 대조한 범위

끝까지 읽음:

- `code/DIFF_OSO.diff`, `code/DIFF_PCTF.diff`
- `code/tools/pctf/tree_cfg.py`, `tree_audit.py`, `test_tree_cfg.py`
- `code/tools/pctf/trees/build_orders.py`, `build_phoenix12.py`, `README.md`
- `code/tools/wbmerge/oso.json`, `oso_layout.json`, `oso_cheat.py`, `oso_ckstat.py`, `oso_eximp.py`, `oso_sets.py`
- `code/tools/wbmerge/test_oso_cheat.py`, `test_oso_ckstat.py`, `test_oso_eximp.py`, `test_oso_orders.py`
- `work/G1A_OPEN.md`
- 관련 설계인 `context/oso/OSO_24_CK_STATS.md`

변경분 전체와 현재 코드의 해당 문맥을 읽음:

- PCTF: `core_patch.py`, `pctf_const.py`, `pctf_screens.py`, `pctf_scripts.py`, `pctf_ui.py`, `test_core.py`
- OSO·OMCS: `omcs_banner.py`, `oso_const.py`, `oso_orders.py`, `oso_patch.py`, `oso_preset.py`, `oso_screens.py`, `oso_scripts.py`

필요한 상수·호출부·원본 훅 주변만 일부 읽음:

- `phase0_audit.py`, `proto_patch.py`
- `brf.py`, `brfmesh.py`, `imods.py`, `omcs_army.py`, `omcs_cmd.py`, `omcs_core.py`, `omcs_names.py`, `omcs_order.py`
- `oso_gmq.py`, `oso_meshes.py`, `oso_pick.py`, `oso_ui.py`
- `pf_hooks.py`, `pf_settings.py`, `port_features.py`, `port_items.py`, `sigs.py`, `uis_patch.py`, `wbfmt.py`
- `test_oso.py`
- `work/LEDGER.md`, `work/SCENARIOS.md`, `work/RULES2.md`, `context/TROUBLESHOOTING.md`의 해당 단위·결함 유형 절

## 5. 확인하지 못한 것

- 제약에 따라 읽기 명령만 사용했으며 자동 시험과 생성기를 실행하지 않았다.
- 생성 결과 모듈 txt와 원본 모듈이 없어 실제 레코드에 대한 `expect` 대조, 최종 opcode 배열, 원본 훅 간 순서는 실행 결과로 확인하지 못했다.
- 설치 모듈과 WSE 문서 폴더가 작업 폴더 밖에 있어 실제 아이템 요구치·접두사 표, 설치된 `pctfshared*.json`·`pctfindex.json`, `osoconfig.json`은 읽지 않았다.
- 게임 엔진에서의 실제 화면 잘림·겹침, 교환 창의 장면 내 재진입, 지도 AI의 관계 반응, 레벨 63 경험치 적용 시간은 확인하지 못했다.
