# G4 수정 지시서 2차 검토 — X(단위 사이 맞물림), CMP_MISC(야영 메뉴·Pendor Tweaks·상점·보석 주머니), BLD(빌드 체인·시험 묶음·저장소 문서)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 그대로 따르면 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | X·`X-T01` | A·B | 상 | `fix/unit/X.md:75~80`; `repo/tools/wbmerge/dpl_patch.py:18~29`; `repo/tools/wbmerge/port_features.py:119~133` | 방법은 `import port_features as pf`를 추가하라고 하면서 입력 검사에서는 `port_features.slot_usage_text(src)`를 호출한다. `port_features`라는 이름은 정의되지 않으므로 20단계가 `NameError`로 멈추며, 의도한 슬롯 충돌 `PortError`와 회귀 시험까지 도달하지 못한다. | 호출을 `pf.slot_usage_text(src)['p']`로 고치거나 가져오기를 별칭 없이 하도록 한 가지 이름으로 통일한다. 시험에서 `P.build()`가 실제 충돌에는 `PortError`, 정상 입력에는 성공하는지도 확인한다. |
| 2 | BLD·`BLD-C10` | B·F | 중 | `fix/unit/BLD.md:83~86`; `repo/tools/wbmerge/latefix.py:104~140`; `repo/tools/wbmerge/wbfmt.py:33~35` | 계산을 먼저 한 뒤 `scripts.txt` → `variables.txt` 순서로 쓰는 것만으로는 “중간에 멈추면 어느 파일도 바뀌지 않는다”가 되지 않는다. `write_lines()`는 대상 파일을 직접 `wb`로 열어 덮는다. 첫 쓰기 뒤 두 번째 쓰기가 실패하면 `scripts.txt`만 바뀌고, 첫 쓰기 도중 실패하면 파일이 잘릴 수도 있다. 지시된 시험도 `_script_ops` 계산 실패만 흉내 내므로 이 갈래를 잡지 못한다. 표식이 없는 채 스크립트만 바뀐 출력을 다시 돌리면 이전 블록을 중복 삽입할 수 있다. | 두 결과를 임시 파일이나 임시 출력 폴더에 먼저 완성한 뒤 교체하고, 두 번째 교체 실패 시 첫 파일도 원문으로 복구하는 rollback을 둔다. 두 번째 쓰기·교체가 예외를 내는 시험을 추가해 두 원본의 바이트가 모두 그대로인지 단정한다. |
| 3 | BLD·`BLD-T05` | D·E·F | 중 | `fix/unit/BLD.md:127~138`; `repo/tools/wbmerge/runall.sh:12,15`; `repo/tools/wbmerge/chain.py:19~26,78~86` | `chain.py`는 각 단계를 누적 모듈에 적용한 뒤 `BASES` 사본을 남기므로 11·12·14단계의 실제 입력은 각각 새 `base10b`·`base11`·`base12`다. 그런데 새 입력에서 시험이 실패하면 `runall.sh`만 기존의 `10_features`·`11_tweaks`·`12_uis`로 되돌리고 완료로 인정하라고 한다. 그러면 항목의 바라는 동작인 “실제 단계 입력을 시험”하지 못한 결함이 그대로 남고, 뒤의 `BLD-T03` 사용법 문구와 `README`는 새 `base*`를 가리켜 실행 명령도 서로 어긋난다. | 옛 입력으로의 복귀를 통과 조건에서 없앤다. 새 입력 실패 시 생성기 결함인지 시험의 잘못된 전제인지 판정해 해당 코드를 고치고, 세 시험이 새 `base10b`·`base11`·`base12`에서 통과해야만 완료하도록 한다. 당장 판정할 수 없으면 완료가 아니라 미해결로 보고한다. |

## 2. 문제없다고 확인한 것

- `X-C01`·`X-C02`: 현재 `ORDER_SLOT = 900`과 연속 세 슬롯 사용을 `repo/tools/wbmerge/dpl_data.py:57`, `dpl_treaty.py:155~160`에서 대조했다. 903~905로 함께 옮기는 범위와 회귀 사례는 맞다.
- `X-C03`: DFES 확장 스크립트 구성과 조건 블록 흐름을 `repo/tools/wbmerge/dpl_dfes.py`, `dfes_dsl.py`에서 대조했다. DFES 켬 및 양쪽 국가 조건을 바깥 갈래에 두는 수정과 시험 상태 복구가 맞다.
- `X-C04`·`X-C06`·`X-T02`: `repo/tools/wbmerge/nfr_logic.py:155~168`의 레지스터·문자열 사용과 `test_oso.py`의 문자열 레지스터 처리를 대조했다. 문자열 101·102 보존 및 NFR 꺼짐 갈래를 포함한 포장 방법은 맞다.
- `X-C05`: `repo/tools/wbmerge/sai_patch.py:205~208,240~253`을 대조했다. 전장 지휘 목적지를 지우는 ④·⑤에만 조건을 붙이고 다른 만료 갈래를 그대로 두는 범위가 맞다.
- `CMP-C01`·`CMP-T01`·`CMP-T02`: `repo/tools/wbmerge/camp_menu.py`의 선택지 분리·하위 메뉴 생성·실패 갈래와 기존 시험 구조를 대조했다. 빈 모드 선택지 처리와 돌아가는 메뉴 단정의 위치가 맞다.
- `MISC-C01`·`MISC-C03`·`MISC-T02`: `repo/tools/wbmerge/ptw_tweaks.py:132~180` 및 `third_party/wreck/header_operations.py:208~223`을 대조했다. 배율 상한, 30,000 단위 분할과 사용 연산의 매개변수 순서는 맞다.
- `MISC-U01`: `repo/tools/wbmerge/ptw_tweaks.py:628~665`의 고정 소수점 배율과 위치 연산을 `work/RULES2.md`에 대조했다. 화면 코드를 바꾸지 않고 라벨 왼쪽 끝 회귀 단정만 더하는 범위는 맞다.
- `MISC-C05`·`MISC-T04`·`U19-다`: `repo/tools/wbmerge/uis_patch.py:54,153~180,288~293`과 `test_uis.py`를 대조했다. 보급 마차 고정 가격을 남긴 채 값 1 내부 아이템만 거르는 방향이 맞다.
- `MISC-C04`: 보급 마차 값 변경과 요새 창고 판매 계산을 `repo/tools/wbmerge/uis_patch.py:54`, `oso_scripts.py:540~555`, `oso.json:15`에서 확인했다. 문서에 기본 판매가 100을 추가하는 정정이 코드와 맞다.
- `BLD-C02`: Tweaks의 `vars`·`pad_vars` 배치와 `grown` 판정을 `repo/tools/wbmerge/ptw_tweaks.py:371~376,734~742`에서 대조했다. Tweaks 시험에서 `pad_vars` 끝을 빼도록 바로잡은 내용이 맞다.
- `BLD-T03`: `repo/tools/wbmerge/dfes_preview.py:11~15,72~92`, `oso_preview.py:15~18,30,55`를 대조했다. `dfes_preview`의 인자 읽기를 `main()` 안으로 옮기고 import 동안 `sys.argv`를 복구하는 수정은 순환 불러오기를 깨지 않는다.
- `BLD-T04`·`BLD-C08`·`BLD-T02`: `repo/tools/wbmerge/chain.py:19~26`, `runall.sh:10~20`, `build_complete.ps1`의 단계 호출을 대조했다. 호출 줄에서 단계 이름을 뽑는 방식과 시험 수 증가 차례는 맞다.
- `X-D01`, `CMP-D01`, `MISC-D01`, `MISC-C04`, `BLD-D02`·`D04`·`D05`·`D06`·`D09`·`D12`·`D13`: 제공된 `HANDOFF.md`, `docs/FEATURES.md`, `docs/TROUBLESHOOTING.md`, 모드별 문서와 해당 생성기 주석을 대조했다. 지시서가 인용한 현재 문구와 교체 대상은 실제 줄에 있다.

## 3. 확인하지 못한 것

- `BLD-D01` 및 `BLD-D04`·`D05`·`D07`의 루트 문서 부분: 사본에 `repo/README.md`가 없어 현재 줄과 교체 결과를 확인할 수 없다.
- `BLD-X02`·`BLD-D10`: `repo/.git`이 없어 추적 여부, ignore 상태, 커밋 포함 관계와 해시의 부모 관계를 확인할 수 없다.
- `X-C01`·`X-C02`·`X-T01`의 기준 빌드 슬롯 사용 수, `U17`·`U18`의 메뉴 수·변수 번호·빠른 문자열 번호: 생성 모듈 txt와 지시서가 인용한 증거 출력이 없어 정확한 현재 수를 확인할 수 없다.
- `MISC-C02`·`MISC-T03`: 원본 `menu_bandit_lair`·`menu_total_victory`가 든 생성 결과가 없어 훅의 정확한 삽입 위치와 도적 소굴 슬롯 8의 수명은 확인할 수 없다.
- `V057`, `V097`, `U15`, `U19-다`, `R2-WC18`, `U17`, `U18`의 실제 메뉴 이동·스크롤·표시 결과와 모든 게임 확인 항목: 게임과 캡처가 없어 확인할 수 없다.
- `BLD-C01`의 실제 게임 폴더 `module_controls*.ini`, 전체 체인·전체 빌드·`runall.sh`의 최종 실행 결과, 생성 결과 불변 해시, `BLD-D07`의 소요 시간은 해당 입력·출력이 없어 확인할 수 없다.

## 4. 검토 범위

- `fix/FIX_COMMON.md` 전 절, `FIX_ORDER_1.md`·`FIX_ORDER_2.md`·`FIX_ORDER_3.md` 전체를 읽었다.
- `fix/unit/X.md`, `fix/unit/CMP_MISC.md`, `fix/unit/BLD.md`의 머리말·0절과 1~4절 전체를 읽었다.
- `work/VERDICT_X.md`, `work/VERDICT_CMP_MISC.md`, `work/VERDICT_BLD.md`의 판정과 `초안에서 고친 곳`, `work/RULES2.md`를 대조했다.
- 개별 줄을 직접 열어 대조한 `repo/` 파일은 53개다. 생성기·시험·연산 헤더·빌드/설치 스크립트·인계 문서·기능/문제해결/모드별 문서를 포함한다. 그 밖의 이름과 참조는 `repo/` 안에서만 `rg`로 검색했다.
