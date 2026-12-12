# G4 수정 지시서 검토 — X(단위 사이 맞물림), CMP_MISC(야영 메뉴·Pendor Tweaks·상점·보석 주머니), BLD(빌드 체인·시험 묶음·저장소 문서)

## 1. 지적

| 번호 | 단위·항목 ID | 관점 | 심각도 | 근거(`파일:줄`) | 지적(무엇이 틀렸나, 그대로 따르면 어떻게 되나) | 고칠 방향 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | BLD·`BLD-T03` | D·E·F | 상 | `fix/unit/BLD.md:130-138`; `repo/tools/wbmerge/test_dfes.py:13-15`; `repo/tools/wbmerge/test_dpl.py:15-17`; `repo/tools/wbmerge/test_nfr.py:15-23`; `repo/tools/wbmerge/test_omcs_core.py:14-17`; `repo/tools/wbmerge/test_sai.py:28-30` | 17개 시험의 모듈 최상위에서 인자를 필수화하면, `sys.argv`를 한 항목으로 줄인 뒤 다른 시험을 import하는 기존 경로가 모두 `SystemExit('사용: …')`로 끊긴다. 지시서가 보정한 것은 `dfes_preview.py`와 `oso_preview.py`뿐이다. 그대로 적용하면 적어도 `omcs_core`, `dfes`, `dpl`, `nfr`, `sai` 시험이 묶음에서 실행되지 않는다. | 명령행 인자 필수 검사를 `if __name__ == '__main__'` 진입 경로에 두어 시험 모듈의 도구 함수는 인자 없이 import할 수 있게 한다. 위 다섯 import 경로를 직접 회귀 시험에 넣고, 직접 실행할 때만 인자 없음이 실패하는지 단정한다. |
| 2 | CMP_MISC·`U17` / BLD·`BLD-C08`·`BLD-T02`·`BLD-D05` | E·F | 상 | `fix/unit/CMP_MISC.md:334`; `fix/unit/BLD.md:142-150,154-162,296-304`; `repo/tools/wbmerge/runall.sh:10-23` | 지시서 1을 마치면 `runall.sh`는 `EXPECT=62`가 된다. 지시서 2의 `U17`은 `run menu_group … test_menu_group.py`를 한 건 더하지만 `EXPECT` 갱신을 지시하지 않는다. 최종 묶음은 63건이 모두 성공해도 기대 건수 62와 달라 실패하며, `test_build_tools.py`에 추가할 “호출 수와 EXPECT가 같다” 단정도 실패한다. | `U17`의 빌드 연결에 `EXPECT`를 63으로 갱신하는 절차와 단정을 명시한다. `BLD-D05`의 “`BLD-T02` 뒤 62”도 최종 상태 63으로 정정한다. |
| 3 | CMP_MISC·`U17` / BLD·`BLD-D05`·`BLD-D07`·`BLD-D13` | A·E·X | 중 | `fix/FIX_COMMON.md:55`; `fix/unit/CMP_MISC.md:319-338`; `fix/unit/BLD.md:296-304,320-328,406-414`; `repo/tools/wbmerge/chain.py:1-7,19-26`; `repo/tools/build_complete.ps1:296-310`; `repo/tools/wbmerge/README.md:33,81` | 지시서 2가 24단계를 더한 뒤 지시서 3이 여전히 생성기 범위를 `9~23`, 체인을 `8·8b~23`, 무조건 실행 단계를 “21단계”로 쓰게 한다. 최종 문서에서 24단계와 그 무조건 실행 성질이 빠진다. | 지시서 3의 모든 단계 범위를 24단계 기준으로 다시 쓴다. `BLD-D13` 표에는 21단계와 24단계가 모두 무조건 실행된다고 적고, 스위치별 제외 단계에는 24가 들어가지 않게 한다. |
| 4 | X·`X-D02`·`O40` / CMP_MISC·`U17`·`MISC-D02` / BLD·`BLD-X02`·`BLD-X03` | E·G | 중 | `fix/FIX_COMMON.md:12,15`; `fix/unit/X.md:227-249`; `fix/unit/CMP_MISC.md:340,413-423`; `fix/unit/BLD.md:216-235`; `repo/tools/wbmerge/uis_patch.py:335-338`; `repo/tools/wbmerge/test_uis.py:527-528`; `repo/tools/verify_port.ps1:1-3` | 공통 규칙은 `docs/final2/`, `docs/final/`, `reports/`를 고치지 말고 시나리오 변경도 보고서의 `하지 않은 것`으로 넘기라고 한다. 그러나 해당 항목들은 그 경로를 직접 고치게 하며 통과 조건도 실제 변경을 요구한다. 작업자는 공통 규칙을 어기거나, 항목의 통과 조건을 실패한 채 끝내야 한다. | `X-D02`, `O40`, `U17`의 시나리오 부분, `MISC-D02`는 검수 세션의 후속 작업으로 명시하고 수정 세션에서는 보고만 하게 한다. `BLD-X02`는 `reports/` 변경을, `BLD-X03`은 `docs/final/` 변경을 방법과 통과 조건에서 분리한다. |
| 5 | CMP_MISC·`U17` | A·C | 하 | `fix/unit/CMP_MISC.md:319-323,350`; `repo/tools/build_complete.ps1:305-310`; `repo/tools/wbmerge/nfr_patch.py:193-202` | “새 메뉴 둘의 번호가 빌드 조합에 따라 달라지지 않는다”는 설명이 틀렸다. 23단계는 `-NoNfr`이면 빠지고, 실행되면 `nfr_patch.py`가 메뉴 하나를 더한다. 그 뒤 무조건 목록 끝에 붙는 24단계 메뉴 둘은 `-NoNfr` 빌드에서 각각 한 번호 앞선다. 기존 메뉴 번호는 보존되지만 새 메뉴 번호는 고정되지 않는다. | 새 메뉴 번호가 기준 전체 빌드에서만 402·403이라고 한정하고, 빌드 조합 불변이라는 설명은 뺀다. 조합 간 새 메뉴 번호까지 고정해야 한다면 생략된 23단계 자리를 예약하는 별도 설계가 필요하다. |
| 6 | BLD·`BLD-T02` | A·D | 하 | `fix/unit/BLD.md:154-162`; `repo/tools/wbmerge/test_port_features.py:837-848,872-875`; `repo/tools/wbmerge/README.md:60` | `--quick`을 “빌드 선택 목록만 시험”이라고 설명하지만 실제로는 기능별 이식과 전체 이식만 건너뛰고 `t0_tests`, `audit_tests`, `audit5_tests`, `design_tests`를 모두 실행한다. 묶음에 넣는 시험 범위와 예상 시간이 지시서 설명과 다르다. | 실제 동작을 “기능별·전체 이식은 생략하되 구조 감사와 디자인 시험은 실행”으로 적고, 그 상태의 실행 시간을 측정하게 한다. |
| 7 | BLD·`BLD-X03` | A·F | 하 | `fix/unit/BLD.md:228-236`; `repo/tools/verify_port.ps1:1-3` | `verify_port.ps1:1`에는 실제 계정명이 아니라 문자 그대로 `<account>`가 있다. 제시한 정규식 `C:\\Users\\[A-Za-z0-9_]+`은 `<`에서 실패하므로 이 파일을 한 건으로 세지 않는다. “계정 이름이 든 세 파일”, “지금 3건”이라는 증거와 통과 조건이 실제 파일과 맞지 않는다. | 이 스크립트는 개인정보 제거가 아니라 폐기된 하드코딩 경로의 이식성 수정으로 다시 기술한다. 실제 검색 결과에 맞춰 정규식과 건수를 고치고, 금지된 `docs/final/` 변경은 항목에서 분리한다. |

## 2. 문제없다고 확인한 것

- `X-C01`·`X-C02`·`X-T01`: `ORDER_SLOT = 900`과 PCTF 예약 파티 슬롯 900~902의 충돌 및 예약 범위 확대 방법을 `repo/tools/wbmerge/dpl_data.py:56-57`, `repo/tools/wbmerge/port_features.py:47-49`와 대조했다.

- `X-C03`: P1~P4와 예비 영주 보충에 DFES 사용 여부 검사가 없는 현재 상태 및 추가할 위치를 `repo/tools/wbmerge/dpl_treaty.py:78-104`, `repo/tools/wbmerge/dpl_dfes.py:130-165`와 대조했다.

- `X-C04`·`X-C06`·`X-T02`: `nfr_quest`·`nfr_gift`·`nfr_battle`의 `reg0`·`s1` 사용과 문자열 보존 범위를 `repo/tools/wbmerge/nfr_logic.py:154-200` 및 `repo/tools/wbmerge/third_party/wreck/header_operations.py`의 연산 서명과 대조했다.

- `X-C05`: 주기 트리거가 준비 표식을 지우는 현재 위치와 조건 가드 방법을 `repo/tools/wbmerge/sai_patch.py:205,240`과 대조했다.

- `CMP-C01`·`CMP-T02`: 모드 선택지가 없을 때의 중단과 메뉴 두 개를 유지하는 방법을 `repo/tools/wbmerge/camp_menu.py:91-124`와 대조했다.

- `MISC-X01`·`MISC-T01`: 고정된 허용 목록 때문에 실제 생성기의 진단문과 어긋나는 부분을 `repo/tools/wbmerge/port_features.py:764-765,838-867`과 대조했다.

- `MISC-C01`·`MISC-T02`·`U01`: 경험치 인수의 30,000 조각 처리, 반복 상한과 시험 해석기 변경을 `repo/tools/wbmerge/ptw_tweaks.py:162-186`과 대조했다.

- `MISC-C02`·`MISC-T03`: 도적 소굴 전투 경험치도 전투 배율 갈래를 사용하게 하는 훅 위치를 `repo/tools/wbmerge/port_features.py:764-765`와 대조했다.

- `MISC-C03`, `MISC-C05`·`MISC-T04`: 영지 건설 시간 하한과 `itm_baggage_train` 누락 중단 조건을 각각 `repo/tools/wbmerge/ptw_tweaks.py`, `repo/tools/wbmerge/uis_patch.py` 및 해당 시험과 대조했다.

- `V057`·`V097`·`U15`·`U19-다`·`R2-WC18`: 버튼 이름, 경로, 상점 제외 목록과 선택 초기화 범위를 `repo/tools/pctf/core_patch.py`, `repo/tools/pctf/pctf_screens.py`, `repo/tools/wbmerge/pf_settings.py`, `repo/tools/wbmerge/uis_patch.py`와 대조했다. 코드상 버튼 폭·알림 구역 침범·허용 문자 위반은 찾지 못했다.

- `BLD-C01`·`BLD-C03`·`BLD-C04`·`BLD-C05`·`BLD-C06`·`BLD-C07`·`BLD-C09`: 복사 범위, 상대 경로 처리, 비교 방향, 체인 입력 정리와 공용 중간 폴더 설명을 `repo/tools/build_complete.ps1`, `repo/tools/install_plan.ps1`, `repo/tools/install_apply.ps1`, `repo/tools/wbmerge/chain.py`, `repo/tools/wbmerge/rtc_patch.py`와 대조했다.

- `BLD-D02`·`BLD-D06`·`BLD-D09`·`BLD-D10`: 슬롯 끝, NFR 부대 틀 수, 14단계 뒤 단계 범위와 커밋 해시 정정 대상이 인용된 저장소 줄에 존재함을 확인했다.

## 3. 확인하지 못한 것

- `U17`·`U18`: 생성된 `menus.txt`가 없어 기준 번호 402·403, 실제 메뉴 줄 수, 옮겨지는 조건 블록 전체를 확인하지 못했다. 특히 `U18`이 `U17`의 “가장 큰 지역 변수 번호 + 1” 규칙을 그대로 쓸 때 선택할 `:lF`는 원본 선택지 조건이 없는 자료라 확정하지 못했다.

- X·CMP_MISC의 모든 게임 확인 항목: 생성 모듈, 원본 모듈과 캡처가 없어 렌더링, 복귀 경로, 엔진 알림 및 세이브 불러오기 결과는 판정하지 않았다.

- `BLD-C01`·`BLD-C05`·`BLD-C06`·`BLD-C09`·`BLD-T04`: 전체 빌드·체인 출력과 비교 로그가 없어 최종 파일 해시 및 생성 결과 동등성은 확인하지 못했다.

- `BLD-X02`: 저장소 사본의 실제 Git 추적 상태와 로컬 파일 보존 여부는 주어진 읽기 전용 파일 자료만으로 확인하지 못했다.

- `BLD-D01`: 지시서가 대상으로 삼은 루트 `README.md`가 `repo/` 사본에 없어 현재 줄과 정정문을 대조하지 못했다. 24단계 반영 누락 가능성도 이 파일에 대해서는 별도로 판정하지 않았다.

- `BLD-X02`·`BLD-X03`이 가리키는 일부 `reports/` 및 `docs/final/` 파일은 사실 대조 자료에 없어 그 안의 경로 문구와 건수를 확인하지 못했다.

## 4. 검토 범위

검토 대상 7개 파일을 모두 읽었다: `FIX_COMMON.md`, 세 `FIX_ORDER_*.md`, `X.md`, `CMP_MISC.md`, `BLD.md`의 머리말·0절·1절·2절·3절·4절 전부.

사실 대조로 서로 다른 `repo/` 파일 57개를 줄 단위로 열어 인용부와 주변 함수·시험을 확인했다. `work/RULES2.md`는 규칙 전체를, `work/LEDGER.md`, `work/SCENARIOS.md`, `work/SCREENS.md`는 이번 단위의 원장·시나리오·화면 ID가 있는 줄을 확인했다. 작업 폴더 밖 파일, 네트워크, 생성 결과와 지시서가 가리킨 `build\...` 증거 파일은 읽지 않았고 파일은 만들거나 고치지 않았다.