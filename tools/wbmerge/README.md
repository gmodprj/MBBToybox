# wbmerge — Warband 컴파일 모듈 병합 도구

## 국가·이관과 화면 재검수 (2026-12-31)

Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + P6/32. [계획](<../../docs/campaign/Warband 국가와 이관 계획 정리 (외교·모집·전투).md>) · [화면 대장](../../docs/campaign/screens.csv) · [결과와 복구](<../../docs/campaign/Warband 국가와 이관 종료 정리 (외교·모집·전투).md>). 오프라인 싱글 전용이다. 저장소 루트에서 Python 3.14로 실행했다. 원본·게임·사전·로그와 아래 기준 백업은 로컬에만 둔다.

1. 아래 운영 후처리까지 마친 뒤 그 34개 txt만 비어 있는 build/campaign/base에 복사한다. 직전 after.json과 backup/campaign_2026-12-31/module.json이 같아야 한다. [조립기](campaign_release.py)는 `python -I -B -X utf8 tools/wbmerge/campaign_release.py stage`로 실행한다. [국가](campaign_dfes.py) → [외교](campaign_dpl.py) → [중립](campaign_nfr.py) → [도감·상점](campaign_tx.py) → [가독성](campaign_readability.py) → [요새](campaign_fort.py) → [설정](campaign_ptw.py) → [승급 경로](campaign_routes.py) 순서다. 기존 candidate가 있으면 새 결과와 비교한다.
2. [시험 메뉴](campaign_trial.py)는 별도 실행 폴더 build/campaign/runtime의 Modules/Campaign_QA에 준비한 전체 사본에서만 쓴다. 사본에는 적용 전 언어 파일이 있어야 한다. `python -I -B -X utf8 tools/wbmerge/campaign_trial.py` 실행 후 전용 설정과 독립 WSE2로 띄운다. [조작 순서](<../../docs/campaign/Warband 국가와 이관 진행 정리 (외교·모집·전투).md>)대로 모듈 이름, 전용 메뉴, 건국·모집 숫자와 그림 겹침, 취소·복귀를 직접 확인한다. 자동 시험은 화면이 가려졌는지 판정하지 않는다.
3. 종료 직후 다른 기동으로 로그가 바뀌기 전에 `python -I -B -X utf8 tools/wbmerge/test_campaign_release.py`를 실행한다. [통합 시험](test_campaign_release.py)은 표별 변경 범위와 로그·보호 파일 대조 뒤 15개 시험군을 실행한다. [가독성 시험](test_campaign_readability.py)은 운영판의 보존 검사와 현행판의 31행, 공방·거래·보석 조작을 나눠 실행한다. 과거 단일 회차용 보존 검사는 각각 그 회차 산출물에 적용한다.
4. install은 게임이 닫혔고, 그때 승인한 원본과 백업·설치 상태·통과 파일·시험 로그가 모두 일치할 때 한 번만 한다. 중간 실패 시 기록한 순서의 역순으로 되돌린다. `python -I -B -X utf8 tools/wbmerge/campaign_release.py verify-live`로 설치와 재생성 결과 및 당시 보호 파일을 대조한다. 세이브가 이후 갱신되면 차이를 따로 확인한다. 시험 스크립트·번역은 설치하지 않는다.
5. [어두운 목록 4개](campaign_slots.py)는 1차 적용 후의 명세 after.json에서 시작한다. 같은 Python 옵션으로 campaign_slots.py stage와 verify를 차례로 실행한다. slots-d에서 표 34개 중 presentations.txt의 네 화면 로드 명령만 바뀐다. 기존 격리 프로필과 연결된 독립 실행 폴더의 RTC_Surface_B1에 첫 설치본을 복제하고 해당 표만 후보로 바꾼다. 실사용 p23과 내용이 같은 격리 저장으로 빈 자리 선택을 검사한다. 게임 종료 후 명세와 로그 비교, 직전 표 보존이 확인된 회차에 한해 install이 중간 명세 final.json을 만든다. 이 단계 이후에도 위 verify-live 명령을 쓴다.
6. 별도 장기 시험에는 campaign_trial.py rest를 사용한다. 전용 새 게임의 Map으로 들어간 뒤 휴식이 사건으로 멈추면 야영의 Map으로 재개한다. 강제 건국 선택지는 누르지 않는다. 이때 바꾼 시험 메뉴와 로그를 원래의 배포 판정 자료와 섞지 않는다.
7. final.json을 대조한 뒤 campaign_trial.py views를 쓰면 별도 새 게임에서 선택지 다섯 개로 전령·순찰대·이관·프리셋·도감을 연다. 전령 표본은 영주를 최대 26명 임시로 재배정한다. 저장하거나 전송·이관하지 않는다. 게임 종료 후 인자 없이 campaign_trial.py를 실행하면 기본 시험용 메뉴로 돌아간다.
8. 두 가지 배경에서 [목록 H안](../../docs/campaign/slots.html)을 대조한다. campaign_slots.py check-contrast는 slots-h 사본과 15개 시험군을 검사한다. views 시험 후 campaign_slots.py record-views로 실행 로그와 해당 표의 지문을 남긴다. before-edge에 직전 표를 보존하고 RTC_Surface_B1의 같은 표만 H로 바꿔 29일차의 5·10번과 종료 로그를 확인한다. 승인된 회차의 apply-contrast는 두 로그·표·백업·설치 지문 검사를 거쳐 contrast.json을 만든다. 마지막에 campaign_release.py verify-live를 실행한다.

## 운영 후처리 6종 (2026-12-29)

Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + P6/32 + 공방 보호·교환. [계획](<../../docs/supply/Warband 운영 계획 정리 (물자·성채·군대).md>) · [결과와 복구](<../../docs/supply/Warband 운영 종료 정리 (물자·성채·군대).md>). 아래 공방까지의 명령을 먼저 실행한다. 로컬 원본과 백업 명세가 있어야 한다.

1. 직전 후보 build/complete_checks/candidate의 34개 txt를 비어 있는 build/supply/base에 복사하고 [조립기](supply_release.py)를 `python -I -B -X utf8 tools/wbmerge/supply_release.py stage`로 실행한다. 직전 after.json과 backup/supply_2026-12-29/module.json이 같은지 확인한다. 기존 candidate가 있으면 새 작업 폴더의 생성 결과와 비교한다. [주급](supply_ptw.py) → [상점과 보석](supply_shop.py) → [요새](supply_fort.py) → [군사 지휘](supply_army.py) 순서다.
2. test_supply_ptw.py, test_supply_shop.py, test_supply_fort.py, test_supply_army.py, test_pctf_transfer.py, validate.py의 인수는 build/supply/candidate다. 기존 공방 전용 시험은 build/supply/base에서 실행한다. [통합 시험](test_supply_release.py)은 추가 변경의 허용 범위까지 대조한다.
3. [게임 시험](supply_trial.py)은 실사용과 분리한 build/supply/runtime/Modules/Supply_QA용이다. 메뉴와 한국어 파일, [F09](supply_army_probe.py)의 임시 세력·군대는 배포하지 않는다. O06 시험용 사전을 만드는 선택지는 WSE/Supply_QA에 기존 사전이 없을 때만 넣는다. 실제 실행과 재시작 기록은 로컬 백업에 둔다. 시험 복제본을 원위치로 회수한 뒤 test_supply_release.py를 인수 없이 실행한다.
4. install은 위 회차에 한해 실행한 단회 적용이다. verify-live는 해당 시점의 설치와 보호 파일을 대조한다. 이후 새로 진행한 세이브가 있으면 변경을 따로 확인한다. 이 검사를 통과시키기 위해 사용자 파일을 되돌리지 않는다.

## Complete 재현과 공방 보호 (2026-12-29)

[계획](<../../docs/complete_checks/Warband 후속 검증 계획 정리 (빌드·공방).md>) · [결과와 복구](<../../docs/complete_checks/Warband 후속 검증 종료 정리 (빌드·공방).md>). 입력은 ui8과 P6 자원, 32세력·외교 보정·깃발·장비 후처리와 각 설치 명세다. Warband 1.174, WSE2 1.1.5.9 x64, Python 3.14.3과 기존 Pillow 환경에서 확인했다. 공개 저장소에는 모듈·공용 파일·백업·텍스처가 없다.

1. 저장소 루트에서 `python -I -B -X utf8 tools/wbmerge/complete_lineage.py rebuild`. [조립기](complete_lineage.py)는 B4 이전 부분 기록과 전수 명세 11개를 대조하고 ui8 및 P6 원본을 지문으로 확인한다. 국가화와 외교 → 중립기 → 장비와 승급 경로를 같은 프로세스에서 두 번 생성한다. `build/complete_checks/module`이 있으면 내용만 확인한다. verify는 기존 재현판 검사다. stages.json과 lineage.csv는 단계와 경로별 마지막 변경 주체다. B4 이전의 출처 미상은 pre-B4로 묶는다.
2. `python -I -B -X utf8 tools/wbmerge/pctf_checks_release.py stage`. [공용 파일](pctf_guard.py) → [병력 교환](pctf_transfer.py) → [화면](pctf_guard_ui.py) 순서로 격리한 후보 표를 만든다. `build/complete_checks/candidate`는 검사할 표가 있는 폴더다. 전체 게임 모듈로 사용하지 않는다.
3. [재현 시험](test_complete_lineage.py)은 인수 없이 실행한다. [파일](test_pctf_guard.py)·[교환](test_pctf_transfer.py)·[화면](test_pctf_guard_ui.py)·[승급](test_order_ux_pctf.py)·[구조](validate.py) 검사의 인수는 후보 폴더다. [격리 시험](pctf_checks_trial.py)은 복제한 runtime/Modules/PCTF_Checks에서만 사용한다. 시작 메뉴와 시험 계측은 후보 세 표와 분리한다.
4. [설치기](pctf_checks_release.py)의 install은 이 회차의 사전 검증·백업·격리 실행 및 사용자 적용 승인에 따른 단회 동작이다. verify-live는 같은 입력으로 재생성해 설치와 보호 대상을 비교한다. 이후 새 저장이 생기면 차이가 나는 것이 정상이다. 기존 저장을 과거 백업으로 맞추지 않는다.

## 중립기 이후 기사단 장비와 승급 경로 (2026-12-28)

Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + P6/32 + 중립기가 입력이다. [장비](order_equipment.py) → [PCTF](order_ux_pctf.py) → [확인창과 기사단기 안내](order_ux_screens.py) 순으로 [통합 도구](order_ux_release.py)가 조립한다. [설치·복구 기록](<../../docs/order_ux/Warband 기사단 장비와 화면 종료 정리 (문장·승급).md>)에 이 회차의 경로가 있다.

- 저장소 루트, Python 3.14.3에서 `python -I -B -X utf8 tools/wbmerge/order_ux_release.py verify`로 백업 module을 입력으로 7개를 다시 생성해 build/order_ux/module과 비교한다. 출력 모듈이 처음부터 없을 때는 reproduce로 만들 수 있다. verify-live는 설치 결과·실사용·보호 파일을 대조한다. install은 승인된 이 회차의 일회용 동작이며 after.json이 있으면 거부한다.
- [격리 장면](order_equipment_trial.py)은 복사한 runtime/Modules/Order_UX에서만 사용한다. prepare(True)는 비교용 도안을 쓰며 prepare()는 설치 후보와 같은 도안을 사용한다. 격리 시작 메뉴·번역·미션은 배포하지 않는다. [장비 검사](test_order_equipment.py), [승급 검사](test_order_ux_pctf.py), [표시 변경 검사](test_order_ux_screens.py)와 기존 validate, 지도기, 전장 F 검사를 함께 한다.
- 공유 표 번호 보존을 위해 전체 체인·중립기·먼저 나온 후처리의 출력으로 실사용을 덮지 않는다. 복구도 이 단계를 먼저 되돌린다.

## 천현열전 P6/32 외교 수정 이후 중립 지도기 (2026-12-28)

[neutral_flags.py](tianxuan/neutral_flags.py)는 일반 체인과 분리된 32세력 후처리다. [이번 회차](<../../docs/advance/Warband 작업 종료 정리 (문장·중립기·고도화).md>)의 백업 module과 같은 새 사본을 build/tx_flags/module에 준비한 뒤 Python 3.14.3, Pillow 12.1.1과 catalog.SOURCE 원본으로 실행한다. 이미 생성된 후보에 중복 적용하지 않는다. 재검사만 할 때 저장소 루트에서 `python -B -X utf8 tools/wbmerge/tianxuan/neutral_flags_test.py`를 실행한다. 검사에는 로컬 P6 백업도 필요하다.

neutral_flags_trial.py는 별도 런타임 전용 계측 모듈을 만든다. neutral_flags_install.py는 회차별 기준 지문과 실게임 확인 후에만 사용하는 설치기다. 기존 after.json이 있으면 재설치를 거부한다. 시험 메뉴·번역은 배포 대상에서 제외한다.

Prophesy of Pendor 3.9.5처럼 소스가 공개되지 않은 모듈의 서브모드를 **컴파일된 txt 수준에서** 합치는 도구.
방식과 근거는 `reports/Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md` 참고.

실행: `py -I -X utf8 <스크립트>` (Python 3.14 확인)

## 기사단 장비 후속 제작

2026-12-18 [제작·검사·복구 안내](../../docs/armor_sets/README.md). 지면 safe 다음에 [불사조 b3](phoenix_armor.py)를 만들고 [기사단 19세트](order_armor/build.py)를 추가한다. 일반 빌드나 불사조 b3에서 멈추면 신규 공용 군단의 2837~3064번을 처리할 수 없다.

## 구성

| 파일 | 역할 |
| --- | --- |
| `logs/` | 2026-11-20 병합 기록. git 추적: `assets_log.json`, `build_output.txt`, `complete_txt_sha256.txt`, `port_log.txt`. `merge_log.json`·`module.ini.merged`는 바탕 모드의 원문 줄이 들어 있어 2026-12-12부터 추적하지 않는다(이 PC에만 있다. 전체 빌드를 돌리면 `build\merge_log.json`으로 다시 생긴다) |
| `wbfmt.py` | txt 파서·ID 목록(`load_names`, 중복 이름은 `name#2`로 고유화), 연산 블록 파싱 |
| `sigs.py` | 연산 시그니처 표: 연산 코드별 매개변수 ID 종류. 근거 `third_party/wreck/header_operations.py` |
| `diff3.py` | 시퀀스 3-way 병합(우선 측 I, 충돌 기록) |
| `merge.py` | B(원본)·I(우선)·U 3-way 병합 → 통합 txt. `merge.py <출력> <U> <I> [<B>]` |
| `assets.py` | 모듈 폴더 조립: 자산 3-way + module.ini 3-way |
| `validate.py` | 헤더 수, 태그/무태그 ID 범위, `call_script`, 화자 필드, 대화 상태 도달성을 검사한다. [BLD-01](../../docs/final3/r01/00_START.md)부터 검증 오류가 있으면 진단과 참조 횟수를 출력한 뒤 종료 코드 1로 체인과 전체 빌드를 중단한다. 경고만 있으면 종료 코드 0이다. |
| `symdecode.py` | 모듈 레코드를 이름 기반 심볼로 해석(테스트용) |
| `test_identity.py` | 항등 왕복 테스트: B·B·B=B, I·B·B=I, I·I·B=I (토큰 열 비교) |
| `test_semantic.py` | 의미 보존 테스트: 한쪽만 바꾼 레코드가 결과에서 그 입력과 같은 의미인지 |
| `port_items.py` | 출발 모듈의 아이템·아이템 트리거를 이름 기준으로 대상 끝에 이식. `--src --dst --list --out [--unlock-npc-skills]`, 게임 `Modules` 아래 출력 금지. 개방 옵션은 대상에 없는 NPC 조건을 플레이어로 바꾸고 범위 피해에 아군 보호 조건을 넣는다 |
| `test_port_items.py` | 이식 결과 검증: 빈 목록 항등, 기존 레코드 불변, 이식 레코드 의미 동일 |
| `port_resources.py`, `brfmesh.py` | 이식 아이템이 쓰는 메시·재질·텍스처만 새 BRF로 추출. 메시 기하 바이트는 그대로 복사 |
| `test_port_resources.py` | 리소스 누락·이름 충돌·메시 바이트·`module.ini` 변경 검증 |
| `port_features.py` | pandol 고유 기능(스크립트·화면·메뉴·변수와 그 참조)을 이름 기준으로 대상 끝에 이식. `<입력 모듈> <출력> [--select 목록|키,키|none]`. 새 스크립트·변수는 `pf_` 접두어, 충돌 슬롯은 빈 낮은 번호로 재배정, 병종 구간이 PCTF 병종에 닿으면 중단. 기능 정의 `features.json`, 빌드용 선택 `features_selected.txt`(비면 항등). 추가한 문자열·빠른 문자열·메뉴(본문·선택지)의 번역은 pandol `languages/en`에서 대상 csv 끝에 붙이고, 기능 정의의 `ko`(csv 키 -> 문구)가 있으면 그것을 먼저 쓴다(pandol에 없는 키·오역 수정) |
| `pf_settings.py` | 기능이 하나라도 이식되면 설정 화면 `prsnt_pf_settings`(기능별 체크박스, 토글 변수는 `features.json`의 `toggles` 또는 `pf_on_<키>`, 기본 0)와 `prsnt_mod_options`의 `Pendor 기능` 버튼을 붙인다. 바꾸는 기존 레코드는 모드 옵션 화면 하나(연산 추가만) |
| `pf_hooks.py` | `features.json`의 `hooks`로 이식 코드를 기존 흐름에 연결: 메뉴 옵션·단순 트리거·미션 트리거 추가(미션 트리거는 `guard` 토글 조건·`drop` 연산 제외 지원), 이식 스크립트의 연산 제외(`script_drop`), 기호 줄 조립(`splice`의 `ops`, 위치 `before`·`after`·`replace`·`end`), 엔진 콜백을 원래 이름으로 추가(`add_script`), 대화 줄 조건·결과 교체(`dlg:<id>`)와 부분 전체 교체(`mode: all`+`expect`), 단순 트리거 `src_index`·`ops`, 새 변수 `@이름`, 기준 연산열 뒤·대체·끝에 pandol try 블록 끼워 넣기(지역 변수 재번호), 끼워 넣기만 있는 레코드 교체. 편집 기록으로 시험이 원본 복원을 확인 |
| `features_layout.json` | 추가 변수·단순 트리거·이식 병종(`trp`)·부대 틀(`pt`)·지도 트리거(`trigger`)의 고정 순서(세이브 호환). 고르지 않은 기능도 자리를 유지하고 새 항목은 끝에만. 빌드 10단계가 `--update-layout`으로 갱신 |
| `ptw_tweaks.py` | 빌드 11단계 Pendor Tweaks(훅 종류 result·param·before·after·tick·guard와 직접 쓴 보정 `custom`, 대상은 스크립트·메뉴(`menu`)·화면(`prsnt`)·단순 트리거(`simple`). 설계 `docs/pendor-tweaks-design.md` 15절(22개)·15-2절(7개)·15-1절(빌드 설정)·16절(9개)·17절(4개). 새 변수는 `pad_vars` = base 앞 채움 칸). `<입력 모듈> <출력> [--select 목록|키,키|none] [--update-layout]`. `tweaks.json`의 설정마다 `ptw_<키>`·`ptw_ui_<키>` 변수, 화면 `prsnt_ptw_settings`(숫자 상자), `ptw_validate`·`ptw_reset`, `game_start`·`wse_savegame_loaded` 끝 호출, 모드 옵션 `Pendor Tweaks` 버튼. 변수는 `tweaks_layout.json`의 `base`까지 `ptw_pad_*`로 채운 뒤 배치 순서대로. 선택이 비면 이 단계의 출력은 입력과 같다(항등). 다만 선택을 비우거나 `build_complete.ps1 -NoTweaks`로 11단계를 뺀 빌드는 지금 세이브와 함께 쓸 수 없다(2026-12-04부터 `-NoTweaks`·`-NoOverlay`를 주면 `build_complete.ps1`이 시작할 때 오류로 멈춘다. 아래 알려진 한계): 14단계 FIX-4가 기준선(`var_baseline.txt`)의 `ptw_` 변수 80개를 찾지 못해 멈추고, `build` 설정(스킬 최대 15)도 적용되지 않는다. 기능을 되돌리는 방법은 설치 전 백업 txt를 되돌리는 것뿐이다(설계 6절) |
| `test_ptw_tweaks.py` | 1 항등, 2 훅 외 기존 레코드 불변·`validate.py` 오류 0, 3 배치(일부 제외·pandol 변수 증가·base 초과 중단·이중 적용 중단)와 채움 칸 변수, 4 `ptw_validate`·`ptw_reset` 해석, 5 보정 블록 해석(pct·add), 6 직접 쓴 보정 블록 해석, 7 영지 건설 시간·요새 재건, 8~10 최종 검수 결함·수정 지시서 5·화면 배치와 문구. `[<10단계 출력>]` |
| `imods.py` | 아이템 접두사 43개 표(가격 배율·한국어·위키 능력치)와 상점 콤보 순서·최고 등급 순서. 상점·PCTF 공용 |
| `chain.py` | 8 오버레이·8b 아이콘·9~26단계를 새 폴더에 다시 만든다. `<새 폴더(Windows 절대 경로)> [--compare <모듈 폴더>]`(루트 txt·ini와 `languages`를 견줘 다른 파일·한쪽에만 있는 파일을 찍는다). 단계마다의 출력 폴더와 쌓인 `module`, 다음 단계 시험의 입력 `base10b`·`base11`·`base12`·`base14`·`base15`·`base16`·`base17`·`base18`·`base19`·`base20`·`base21`·`base22`·`base23`·`base24`(각각 10b·11·12·14·15·16b·17·18·19·20·21·22·23·24단계 뒤의 모듈)을 남긴다. 끝에서 `validate.py`를 한 번 돌린다. 전체 빌드와 다른 점: 단계마다 검증하지 않고 `--update-layout`을 주지 않는다. 배치 파일(`*_layout.json`)은 바꾸지 않고 설치도 하지 않는다. 출력의 `module.ini`는 설치용이 아니다. 배치가 달라 멈추면 그 생성기를 `<체인 출력>\base<앞 단계>`를 입력으로 `--update-layout`과 함께 한 번 돌린다 |
| `ui_icons.py`, `icons/`, `test_ui_icons.py` | 빌드 8b단계 화면 아이콘. 그림(`icons/sheet*.jpg`)을 아틀라스로 만들어 `meshes.txt` 끝에 붙인다. 묶음은 `ic_ui`(PCTF·OSO·OMCS)와 `ic_od`(OSO_20·OSO_21)이고, DFES 묶음 `ic_dfes`는 18단계 `dfes_patch.py`가, 전장 지휘 묶음 `ic_rtc`(`sheet7.jpg`)는 19단계 `rtc_patch.py`가 같은 도구로 만든다. 아이콘 이름과 수는 `ui_icons.py`의 `NAMES`·`NAMES_OD`와 `dfes_ui.py`의 `ICONS`가 기준이다. `test_ui_icons.py [module]`은 화면별 아이콘 누락과 안 쓰는 그림을 본다 |
| `runall.sh` | 전체 시험 묶음. `bash tools/wbmerge/runall.sh <로그 폴더> <chain 폴더>`. 체인 출력의 `09_pctf`·`base10b`·`base11`·`base12`·`base14`~`base24`·`module`을 입력으로 쓰고, 결과는 `<로그 폴더>/summary.txt`에 남는다(건수는 `runall.sh`의 `EXPECT`가 기준이고 돈 건수가 다르면 실패로 끝난다. 구성은 파일이 기준). DFES 변이는 표본만 돈다(전수는 `test_dfes.py`의 `FULL=1`). 도는 동안 `tools/`를 고치지 않는다 |
| `oso_const.py`·`oso_ui.py`·`oso_scripts.py`·`oso_screens.py` | 16단계 생성기의 나눈 부분: 상수·문구·설정, 화면 공통 도구(OMCS·DFES 화면도 쓴다), 스크립트, 화면. 조립은 `oso_patch.py` |
| `oso_orders.py`·`test_oso_orders.py`·`od_probe.py` | 16단계 기사단 확장(다른 기사단·귀족 신병·개인 기사단 지부·전투력 강화, `docs/oso/OSO_19_ORDERS.md`), 그 시험(`[15단계 출력]`), 게임 내 임시 선택지 |
| `oso_eximp.py`·`test_oso_eximp.py` | 16단계 성채 내보내기·가져오기 스크립트·화면(`docs/oso/OSO_18_EXPORT_IMPORT.md`)과 그 시험(`py -I -X utf8 tools/wbmerge/test_oso_eximp.py [15단계 출력]`) |
| `oso_cheat.py`·`test_oso_cheat.py` | 16단계 OSO·OMCS 치트 설정(세이브별 체크박스, `docs/oso/OSO_20_ORDERS_RECHECK.md` 5절)과 그 시험(`[15단계 출력]`) |
| `oso_sets.py`·`test_oso_sets.py` | 16단계 설정 파일 저장·불러오기(수치 설정과 치트를 모든 세이브 공용 파일에, `OSO_20_ORDERS_RECHECK.md` 6절)와 그 시험(`[15단계 출력]`) |
| `oso_gmq.py`·`test_oso_gmq.py` | 16단계 치트: 기사단 관계와 기사단장 퀘스트 진행 관리(`docs/oso/OSO_21_ORDER_QUEST_CHEAT.md`)와 그 시험(`[15단계 출력]`) |
| `oso_pick.py`·`test_oso_pick.py` | 16단계 기사단 순찰대 거점 고르기 화면(`docs/oso/OSO_22_PATROL_BASE_PICK.md`)과 그 시험(`[15단계 출력]`. OMCS 목표 소유 필터도 본다) |
| `oso_preset.py`·`test_oso_preset.py` | 16단계 기사단 순찰대 10개와 순찰대·군대 프리셋의 OSO 쪽(프리셋 저장소, 목록·구성 화면, 순찰대 적용·모집. `docs/oso/OSO_23_PRESETS.md`)과 그 시험(`[15단계 출력]`) |
| `omcs_preset.py`·`test_omcs_preset.py` | 17단계 군대 프리셋의 OMCS 쪽(프리셋 편성의 계획·보충·저장, `OSO_23_PRESETS.md` 7절)과 그 시험(`[16단계 출력]`) |
| `oso_meshes.py` | 빌드 16b단계 OSO 목록 줄 버튼 메시. `<모듈 폴더> <출력 폴더>`. 출력은 `Resource/oso_ui.brf`와 `module.ini`의 `load_mod_resource = oso_ui` 한 줄 |
| `oso_preview.py`, `dfes_preview.py` | 해석기로 화면을 열어 그린 배치 근사 그림(글꼴·버튼은 근사). 정식 빌드에 넣지 않는다. `oso_preview.py <출력 폴더> <15단계 출력(체인 출력의 base15)> <한국어 이름을 읽을 모듈(체인 출력의 module)>`, `dfes_preview.py <출력 폴더> <17단계 출력(체인 출력의 base17)>` |
| `oso_patch.py`, `oso.json`, `oso_layout.json`, `test_oso.py` | 빌드 16단계 기사단 요새 통합 운영(`docs/oso/`)의 조립과 실행. `<입력 모듈> <출력> [--config oso.json] [--layout oso_layout.json] [--update-layout] [--log]`. 새 레코드는 목록 끝에만 붙이고, 변수는 `oso_layout.json`(base 2000)의 순서를 지킨다. 이미 적용된 입력과 옛 UIS(진입 인자 없음) 입력은 거부하고 게임 `Modules` 아래로는 출력하지 않는다. 변수·스크립트·화면의 목록과 수는 `oso_layout.json`과 `docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md`·`OSO_11_SAVE_COMPATIBILITY.md`가 기준이다(여기에는 수를 적지 않는다). 시험 `test_oso.py [15단계 출력]`(입력 모듈은 꼭 준다(체인 출력의 `base15`)). 뒤 단계가 지킬 계약은 끝 모듈을 받는 `test_oso_late.py <module>`이 본다: 16단계 뒤에 아이템을 더하는 단계는 장비 개선 상점의 순회 끝(16단계의 아이템 수)을 함께 고친다. `menu_camp` 머리에 화면을 바꾸는 연산을 넣는 단계는 OSO 복귀 훅 뒤에 둔다 |
| `omcs_patch.py` | 빌드 17단계 기사단 군사 지휘(`docs/omcs/`). `<16단계 출력> <출력> [--update-ranges] [--layout <omcs_layout.json>] [--update-layout]`. `omcs_ranges.py`(영주 구간 변환, 사용처 목록 `omcs_ranges.json`과 다르면 멈춤), 스크립트 `omcs_core.py`·`omcs_cmd.py`·`omcs_army.py`·`omcs_order.py`·`omcs_ai.py`·`omcs_gear.py`·`omcs_siege.py`·`omcs_group.py`·`omcs_lord.py`·`omcs_growth.py`·`omcs_banner.py`·`omcs_preset.py`, `omcs_names.py`(이름표), 화면 `omcs_ui.py`·`omcs_ui_cmd.py`·`omcs_ui_army.py`·`omcs_ui_order.py`, `omcs.json`(계급별 값), 변수 `omcs_layout.json`(base 2400). 시험 `test_omcs*.py`(`[16단계 출력]`, 해석기 연산 추가 `omcs_vm.py`), 결과물 목록 `omcs_manifest.py`(`docs/omcs/OMCS_16_MANIFEST.md`를 다시 쓴다), 게임 내 판정 `omcs_probe*.py`(공용 `omcs_probe_kit.py`, 정식 빌드에 넣지 않음). 자세한 것은 `docs/omcs/OMCS_06_NEXT.md` |
| `dfes_patch.py` | 빌드 18단계 중립 세력 국가화(`docs/dfes/`). `<17단계 출력> <출력> [--update-ranges]`. `dfes_data.py`(세력·설정·슬롯 자료), `dfes_ranges.py`(구간 확장, 사용처 목록 `dfes_ranges.json`과 대조), 스크립트 `dfes_dsl.py`·`dfes_state.py`·`dfes_raid.py`·`dfes_hooks.py`·`dfes_power.py`·`dfes_view.py`(합치기와 순서는 `dfes_scripts.py`), `dfes_sites.py`(원본 레코드에 끼우는 자리. 못 찾거나 여러 개면 멈춤), `dfes_ui.py`(화면 3개와 아이콘 묶음 `ic_dfes`). 시험 `test_dfes.py [17단계 출력]`(변이 없이 보려면 `NOMUT=1`, 변이 전수는 `FULL=1`, 나눠 돌리기 `PART=조각 수,순번`), 게임 내 판정 `dfes_probe.py`·`dfes_probe2.py`·`dfes_probe3.py`(정식 빌드에 넣지 않음) |
| `rtc_markers.py` | 19단계 F10 병사 색원과 1~9번 번호 깃발. `rtc_patch.py`에서 화면 생성과 갱신, 휠 감속 전환을 연결한다. `test_rtc.py` 입력은 `base18`이다. [표식과 줌 기록](../../docs/rtc/README.md) |
| `rtc_orders.py` | 19단계 F10 하단 명령 4개 분류와 27개 하위 명령. `ROWS`는 버튼 순서, `can`은 표시와 실행의 공통 조건이다. 휠 높이 입력은 `rtc_patch.py`의 `wheel_input`에서 처리한다. [조작·검증·복구](../../docs/rtc/RTC_08_ORDERS.md) |
| `rtc_split.py` | 19단계가 부르는 나누기·합치기·편성대로(창, 증원 규칙, 원본이 병과를 바꾸는 줄 감싸기). `hold_after`는 전장 지휘가 내는 명령 바로 뒤에 나눈 병사를 되돌리는 호출을 넣는다(`docs/rtc/RTC_02_IMPLEMENTATION.md` 3-12절) |
| `rtc_form.py` | 19단계가 부르는 저장 편성(부대 편성 화면, 병종 슬롯 980~984의 규칙, 전투 배정). 화면의 편집 값은 대역 병종의 슬롯에 두고 `적용`에서만 병종 슬롯에 적는다(`docs/rtc/RTC_02_IMPLEMENTATION.md` 3-13절) |
| `rtc_kinds.py` | 19단계가 부르는 병종별 고르기와 명령(병종 묶음, 줄 지키기, 대기열, 목록 조작, 전투 정보 숨기기). 목록 그리기는 `rtc_units.py`에 있다(`docs/rtc/RTC_02_IMPLEMENTATION.md` 3-14절) |
| `rtc_units.py`, `rtc_probe.py` | 19단계가 부르는 부대 카드(고르기·세기·카드 화면)와 실험판 기록 장치(`RTC_PROBE=2`일 때만 들어간다. 정식 빌드에는 넣지 않는다). 따로 돌리지 않는다(`docs/rtc/RTC_02_IMPLEMENTATION.md` 3-10절) |
| `rtc_patch.py` | 빌드 19단계 전장 지휘(`docs/rtc/`). `<18단계 출력> <출력>`. 전투 템플릿 9곳(`TARGETS`)의 트리거 끝에 `TRIGGERS`의 트리거들(원본 트리거는 PoP 전투 HUD를 여는 블록만 `!eq rtc_cam 1`로 감쌈), 스크립트(`NAMES`)·화면 2·빠른 문자열(`TEXTS`)(목록은 `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-4절), 들판 전투 메뉴를 Immersive 전투 직전 메뉴로 잇고 배치 선택지를 더함(`menus.txt`), 변수는 base 2800까지 채움 칸 `rtc_gap_*`를 넣고 `VARS`(늘릴 때는 끝에만). 20단계 외교가 변수 3000번부터 세이브 자리로 쓰므로 `VARS`는 `VAR_END`(3000) 앞에서 끝나야 하고 넘으면 멈춘다(2026-12-12 기준 2998번까지, 남은 칸 1. 화면을 열 때 연달아 만드는 오버레이는 첫 번호 하나만 변수로 둔다). 2026-12-07: 왼쪽 끌기 방향(`rtc_move_dir` = 지도 클릭 연산에서 적 쪽으로 돌리는 두 줄을 뺀 판)과 화살표, 대형 버튼 7개와 원본 대형 명령(줄 수 1~5·밀집·산개, 명령 번호 22~26·7·8)을 받는 명령 트리거(`ti_on_order_issued` -71), 배치 중 다시 세우기, PoP 작은 지도(`prsnt_mini_map` 불러오기의 지도 부분을 빌드 때 뽑아 `rtc_minimap`으로). 키는 WSE2 모드용 게임 키(`CUSTOM`, `gk_custom_1`~)라 `module_controls_template.ini`와 `languages\en`·`ko\ui.csv` 끝의 `ui_custom_key_N` 줄도 쓴다. 원본 `prsnt_battle`의 지도 클릭 연산을 빌드 때 뽑아 `rtc_move`로 쓰고, 모드 옵션 화면에 버튼을 단다. 이미 적용된 입력·DFES 없는 입력·필요한 PoP 변수와 스크립트가 없는 입력·다른 모드의 `module_controls*.ini`나 `ui_custom_key_` 줄이 있는 입력은 거부(앞서 설치한 이 단계의 출력은 받아들임). 대역 전용 병종을 기본으로 넣고 환경 변수 `RTC_DECOY=0`이면 뺀다(`RTC_02` 5-1절). 시험 `test_rtc.py [18단계 출력]`(배치 단계 판은 `build\fin28\base18`, 묶음은 `base18`. 대역 판으로 돈 뒤 `RTC_DECOY=0`으로 한 번 더 돈다) |
| `dpl_patch.py`, `dpl_data.py`, `dpl_ranges.py`(+`dpl_ranges.json`), `dpl_dfes.py`, `dpl_treaty.py`, `dpl_ui.py`, `dpl_colors.py` | 빌드 20단계 외교(`docs/dpl/`). `<19단계 출력> <출력> [--update-ranges]`. 병종 141(새 영웅 20, 예비 영주 120, 보관 `trp_dpl_store`)을 3243부터, 부대 틀 20, 변수 base 3000까지 채움 칸 `dpl_gap_*` 뒤 `VARS`(늘릴 때는 끝에만), 스크립트 26, 화면 4, 메뉴 1과 선택지(야영·도시·마을·강화 제안), 대화 상태 2와 10줄. DFES가 넓힌 영주 순회·판정에 P 구간을 더하고(사용처는 `dpl_ranges.json`과 대조, 바뀌면 `--update-ranges`로 다시 쓰고 커밋) DFES 스크립트를 확장 자료로 다시 만든다. 원본 훅은 `randomly_start_war_peace_new`·`diplomacy_start_war_between_kingdoms`·`npc_decision_checklist_party_ai` 끝. 나라가 될 수 있는 세력 19개의 색을 `factions.txt`에서 바꾸고 불러올 때(`dpl_load`) 맞춘다(입력의 색이 표의 옛 색이 아니면 멈춤, 시험의 색 거리 계산은 `palette_check.py`). 이미 적용된 입력·19단계 출력이 아닌 입력·Modules 아래 출력은 거부. 시험 `test_dpl.py [19단계 출력]`(묶음은 `base19`, DFES 시나리오 회귀 포함) |
| `camp_menu.py`, `test_camp_menu.py` | 빌드 21단계 야영 `행동을 취하기` 메뉴 정리(2026-12-07). `<20단계 출력> <출력>`. 선택지가 늘어 화면에서 잘리던 `menu_camp_action`의 이름·깃발·옷 선택지를 `menu_camp_names`로, 모드 기능 선택지(상점·쿠알리스·DFES·외교 등)를 `menu_camp_mods`로 옮기고(두 메뉴는 메뉴 목록 끝에 더함), 행동 메뉴에는 두 하위 메뉴로 가는 선택지와 원래 선택지만 남긴다. 옮긴 선택지는 조건·문구가 같고 돌아가는 곳만 바뀐다. 옮긴 선택지가 여는 메뉴(`FOLLOW`: 민간 복장 안내·봉신 칭호·병종 공방)의 복귀도 그 하위 메뉴로 바꾼다(그 메뉴가 없으면 건너뛰고, 있는데 바꿀 이동이 없으면 멈춤). 모드 기능 메뉴의 보기 기능 셋은 24단계 `menu_group.py`가 다시 한 줄로 묶는다. 없는 선택지는 건너뛴다(일부 모드를 뺀 빌드). 이미 적용된 입력·이름 선택지가 없는 입력·바뀐 것이 없는 출력은 거부. 시험 `test_camp_menu.py [20단계 출력]`(묶음은 `base20`) |
| `sai_patch.py`, `test_sai.py` | 빌드 22단계 병사 AI 개선(2026-12-08, `docs/sai/`). `<21단계 출력> <출력>`. 원거리 무기 고정·공성탑 밀기·사기와 패주(들판)·거리 유지·AI 일제·교대 사격(총·쇠뇌)·공성 궁병·AI 창벽과 방패벽·근접 막기와 발차기 8개. 전투 템플릿 9곳(전장 지휘와 같은 곳) 끝에 트리거 6개, 들판은 사기 트리거, 공성탑·사다리는 공성 궁병 트리거를 더하고 거리 유지 트리거는 뺀다(사다리를 막아서, `agent_triggers`). 변수 base 3100까지 채움 칸 `sai_gap_*` 뒤 `VARS`(늘릴 때는 끝에만), 스크립트 10, 화면 1(`prsnt_sai_settings`, 모드 옵션 위 줄 (290,680) 버튼), 문구 18. 에이전트 슬롯 1300~1311·팀 슬롯 100~248은 전투 동안만 쓰고 입력이 이미 쓰면 멈춘다. 원본 훅: pandol 보병 사격 AI 트리거 조건 끝(①·④·⑤가 모두 꺼졌을 때만), pandol AI 무기 교체 트리거(①이 켜져 있으면 원거리 무기 병사 건너뜀), 공성탑 배정 트리거 조건(켬 = `cf_sai_belfry`, 끔 = 원본). 새 스크립트가 기대는 원본 스크립트 4개는 지문(`EXPECT`)이 다르면 멈춘다. 이미 적용된 입력·21단계 출력이 아닌 입력·Modules 아래 출력은 거부. 시험 `test_sai.py [21단계 출력]`(묶음은 `base21`) |
| `nfr_patch.py`, `nfr_data.py`, `nfr_logic.py`, `nfr_ui.py`, `test_nfr.py` | 빌드 23단계 중립 국가 지위·모집(2026-12-09, `docs/nfr/`). `<22단계 출력> <출력>`. 보관 병종 `trp_nfr_store`(목록 끝), 부대 틀 78(13세력 x 6: 영웅 상위 3묶음·최상위·특수, 가신 정예. 머리는 DFES 증원 틀 `pt_dfes_<키>_a`), 변수 base 3200까지 채움 칸 `nfr_gap_*` 뒤 `VARS`(늘릴 때는 끝에만), 스크립트 21, 화면 4(현황 `prsnt_nfr`·모집·설정·시험과 치트), 빠른 문자열, 메뉴 1(`menu_nfr_open`, 대화 뒤 모집 화면을 여는 곳)과 선택지 3(야영 모드 기능 `mno_dfes_camp` 다음, 도시 `mno_town_leave` 앞, 성 바깥 `mno_castle_leave` 앞), 대화 상태 1과 2줄(영주 대화). 원본 훅: `cf_reinforce_party`의 틀 붙이기 바로 앞(국가 영웅 50/35/15, 가신 10%), `dfes_mend` 끝(이단자 야전 부대), `finish_quest`·`finish_quest_simple`·`end_quest`·`fail_quest`·`abort_quest` 머리(퀘스트 점수), `dpl_gift`·`dpl_donate`(선물·기부 점수), `menu_total_victory`·`menu_total_defeat` 머리(전투 점수), `dfes_tick` 끝(`nfr_tell`: 미뤄 둔 전투 점수 알림). 등급표(`nfr_data.TIERS`)의 병종이 없거나 영웅이면, DFES 증원 틀이 없으면, 이미 적용된 입력·22단계 출력이 아닌 입력·Modules 아래 출력이면 멈춘다. 보관 병종 슬롯 구역 겹침은 `nfr_data`가 불러올 때 검사한다. 시험 `test_nfr.py [22단계 출력]`(묶음은 `base22`). 갈고리가 기대는 지역 변수(앞 단계에서 뜻이 바뀌면 `test_nfr.py`의 실행 시험이 실패한다): `cf_reinforce_party`는 `try_begin`·`gt :l8 0`·`party_add_template :l0 :l8`이 한 곳이고 `:l0` 부대, `:l3` 선두 병종(영주 부대일 때), `:l8` 고른 틀. `dfes_mend`의 `:l0`은 세력 번호이고 끝까지 닿는다. `dpl_gift`의 `:l0` 받는 병종, `:l1` 금액, 끝의 `reg0` 1 = 성공이고 `:l20`·`:l21`은 안 쓴다. `dpl_donate`의 `:l0` 거점이고 `:l20`~`:l23`은 안 쓴다. `finish_quest`·`finish_quest_simple`·`abort_quest`의 `:l0` 퀘스트, `:l1` 완료율(`abort_quest`는 종류), `fail_quest`·`end_quest`의 `:l0` 퀘스트. 승리·패배 메뉴 머리의 맨 앞이 `nfr_battle` |
| `menu_group.py`, `test_menu_group.py` | 빌드 24단계 메뉴 묶기(2026-12-12). `<23단계 출력> <출력>`, `menus.txt`만 쓴다. 도시 메뉴 `menu_town`의 자체 줄 셋(보석 꺼내기·기부·병영)을 `menu_town_mods`로, `menu_camp_mods`의 보기 기능 셋(소지품 정렬·세력 관계 보기·부대 정렬)과 보석 꺼내기(2026-12-14)를 `menu_camp_view`로 옮기고 원래 자리에는 묶음 줄 하나를 둔다. 묶음 줄의 조건은 옮기는 줄들의 조건을 입력에서 읽어 이어 붙인 '하나라도' 블록이라 앞 단계가 조건을 바꾸면 따라간다. 묶을 줄이 하나 이하면 원래 메뉴를 그대로 두고, 새 메뉴 둘은 그때도 만든다(메뉴 번호 유지). 스위치 없이 늘 돈다. 메뉴 번호가 세이브에 남으므로 앞으로 더하는 메뉴는 앞 단계가 아니라 이 단계의 두 메뉴 뒤에 둔다. 이미 적용된 입력·선택지 중복·짝이 맞지 않는 조건은 거부. 시험 `test_menu_group.py <23단계 출력>`(묶음은 `base23`) |
| `psos_patch.py`, `psos.json`, `test_psos.py` | 빌드 25단계 공성전 맵 교체(2026-12-14, `docs/psos/`). `<24단계 출력> <출력>`. 도시 18곳(야노스는 성벽만)·성 40곳(장면 75개). 고치면 안 되는 맵은 `keep`, 그 맵에서 알고 두는 것은 `known`. 배정표의 고치기: 소품·진입점 더하고 지우기, 열리는 상자 정리, 설원 식물, 땅 칠 옮기기, 평평한 지형 코드의 땅 종류. 받은 맵(`download/scenes`)을 배정표의 해시로 확인해 `SceneObj`에 쓰고 `scenes.txt`·`scene_props.txt`·`Data/flora_kinds.txt`·`module.ini`를 고친다. 받은 맵이 없으면 멈추므로 전체 빌드는 `-NoPsos`로 건너뛴다(체인에는 건너뛰기가 없다). 시험 입력은 체인의 `base24` |
| `order_banners.py`, `order_banner_assets.py`, `order_textures.ps1`, `order_banner_ui.py`, `test_order_banners.py` | [26단계](<../../docs/order_banners/Warband 기사단 깃발 작업 계획 정리 (순찰대·플레이어·요새).md>)에는 OSO·OMCS와 로컬 `build/order_banners/png/<키>.png` 19개가 필요하다. 원본 해시를 확인한 뒤 PowerShell 7에서 DDS를 만든다. 체인은 연결 폴더를 푼 뒤 전용 Resource·Textures를 module로 복사한다. 전체 빌드에서 OSO 또는 OMCS를 빼면 이 단계도 생략된다. 26단계에서 [야영지 통합 화면](<../../docs/order_banners/camp/Warband 야영지 기사단 작업 계획 정리 (현황·깃발·요새 설정).md>)과 요새 설정의 세 번째 복귀 경로를 연결한다. 시험 입력은 `<체인 폴더>/module [비교 모듈]`이다. |
| `oso_build_probe.py` | 시설 단계별 건설 시험용 임시 선택지 5개. `<17단계 출력> <새 폴더> [osoconfig.json]`. 정식 빌드에 넣지 않는다 |
| `oso_probe.py` | OSO 게임 내 시험용 임시 선택지(요새 메뉴 맨 위). `<OSO 모듈 txt 폴더> <출력(새 폴더)> [키,키,…]`, menus·quick_strings만 쓴다. 설치본에 잠시 덮고 끝나면 정식 생성 결과로 되돌린다. 키 목록은 파일 머리말 |
| `qualis_stack.py` | 빌드 15단계 쿠알리스 보석 주머니(`docs/qualis-stack-design.md`). `<입력 모듈> <출력> [--layout qualis_layout.json] [--update-layout] [--log]`. 아이템 `itm_qualis_pouch`(목록 끝), 변수 7개(`qualis_layout.json` base 1900 뒤), 스크립트 10개(`qgp_*`), 화면 `prsnt_qgp_take_out`, 원본 플레이어 대상 보석 연산 치환(대화의 변수 아이템은 감쌈), 매시간 트리거 #2·메뉴 머리 17곳·`loot_player_items` 훅, `languages\en·ko\item_kinds.csv` 2줄. 허용 밖 보석 연산이 남으면 멈춤. 이미 적용된 입력은 거부. 14단계 FIX-4 표식 뒤에 변수를 붙이려고 15단계. 시험 `test_qualis_stack.py`(항등·validate·해석기 실행·중단 조건) |
| `uis_patch.py` | 빌드 12단계 전체 아이템 상점(`docs/uis-design.md` 10절). `<입력 모듈> <출력> [--log]`. 한 화면 상점 `prsnt_uis_main`(아이콘 격자·정보창·선택 상세·수량·구매), 스크립트 8개(P16 `uis_balance`·`uis_pay` 포함)·빠른 문자열을 끝에 추가, 캠프 행동 메뉴 옵션 하나. 새 메뉴·전역 변수·트리거 없음. 이미 적용된 입력은 거부. 진입 인자(슬롯 229 분류 고정 1 말·2 식량·3 무기와 방어구, 337 할인율, 10-10절)는 OSO 마구간·보급창고가 쓰고 캠프 진입이 0으로 되돌림 |
| `test_uis.py` | 항등, 기존 줄 불변, `validate.py` 오류 0, s70 미사용, 생성 스크립트·화면 트리거를 해석기로 실행(112개 조합, 가격·구매, 칸·수량·구매·정보창·쪽·검색 이벤트), 중단 조건 |
| `test_port_features.py` | `--quick`이면 기능별·전체 이식(2·3번)을 건너뛴다(빌드 선택 목록 이식과 감사·디자인 시험은 돈다. 묶음은 이 판을 돌린다). 항등, 기존 레코드 불변, `validate.py` 오류·경고 0, 추가 레코드가 pandol 원본과 기호 단위 동일(슬롯 재배정·접두어·차단 병종 반영), 막힌 기능과 까닭 출력 |
| `postfix.py` | 빌드 4b단계 병합 뒤 고정 수정(원본 서브모드 문제 보정. 목록은 파일 머리말). `<모듈 또는 txt 폴더>`를 제자리에서 고치고, 이미 적용된 수정은 건너뛴다 |
| `latefix.py`, `var_baseline.txt`, `test_latefix.py` | 빌드 14단계 고정 수정: FIX-3(참수 머리 소품), FIX-4(`var_baseline.txt` 기준 전역 변수 배치 이전), FIX-5(`languages\en`·`languages\ko`의 번역 csv: 큰따옴표로 시작하는 값, 꺾쇠로 묶은 키 이름, 인물 이름, 전투 결과의 본대 줄, 영주의 첫 인사), FIX-6(`strings.txt`의 공세 알림 한 줄). `<모듈 폴더>`를 제자리에서 고친다. 15단계부터 끝 단계까지(변수를 더하는 단계)는 그 뒤에 붙는다. 시험 `test_latefix.py [12단계 출력]`. `var_baseline.txt`는 FIX-4를 넣을 때(2026-11-28)의 직전 설치본 전역 변수 **이름 목록**이다(값·연산 없음, 바탕 모드의 변수 이름 포함). 14단계가 이 목록과 최종 목록을 이름으로 맞춰 옛 세이브의 값을 옮기는 연산을 만들므로 빌드 입력이고, 없으면 14단계가 멈추며 내용이 달라지면 기존 세이브의 값 이전이 달라진다. 그래서 git 추적에 남긴다(2026-12-11 사용자 결정) |
| `port_skin_hair.py` | 빌드 10b단계: pandol 스킨의 머리 모양 가운데 빠진 것을 대상 스킨 목록 끝에 더하고 메시·재질·텍스처를 새 BRF로 옮긴다. `<입력 모듈> <출력 폴더> [--src <pandol>] [--skins …]` |
| `test_build_tools.py` | 빌드 도구 시험: `tools/build_complete.ps1`의 스위치 열둘과 19~23단계 조건, 생성기 출력에서 옮기는 복사 목록, `tools/port.ps1`의 `-SrcDir`, 체인(`chain.py`의 단계 순서·범위·입력 폴더·비교), 묶음(`runall.sh`), 설치 스크립트 둘(임시 가짜 폴더로), 시험 기본 입력(인자 없이 돌리면 사용법으로 끝남). 전체 빌드는 돌리지 않는다. 전체 묶음에 들어 있다 |
| `decompile.py` | 모듈 txt를 기호 글로 푼다(진단용). `<모듈 폴더> <출력 폴더>` |
| `overlay.py` | 깨끗한 빌드와 완성 모듈의 차이를 저장·재적용. `capture <깨끗한 빌드> <완성 모듈> <오버레이>`, `apply <대상> <오버레이>`, `compare <A> <B>`. 오버레이는 모드 파일을 포함하므로 개인용, git 제외 |
| `brf.py`, `vc_plan.py`, `vc_import.py` | BRF 재질·텍스처 섹션 처리, VC 장비 이식(개인용) |
| `diag.py`, `conflicts.py`, `similar.py`, `u_triggers.py`, `dlc_scan.py` | 진단·분석 |
| `sco.py` | 장면 파일(`.sco`)의 소품·식물·진입점·출입구·AI 면을 읽는다. 물체를 더하거나 지우거나 바꾼 바이트를 만드는 `pack`·`edit`, 지형 덩이의 칠 층을 읽고 옮기는 `ground`·`paint`도 있다. `<파일 또는 폴더> [--props <모듈 폴더>]`로 모듈에 없는 소품을 찾는다 |

## ID 처리 범위

- 태그 피연산자 `(tag << 56) | index` — 전부.
- 태그 없는 ID 피연산자 — `sigs.py` 시그니처로 위치 판정, `UNTAGGED_KINDS`만(문자열 제외: 헤더가 레지스터 s0~s67에도 `<string_id>`를 써서 구분 불가, 실제 str_ ID는 항상 태그가 붙음).
- 대화 화자 필드(하위 12비트 병종/파티 템플릿, 20비트 위 상대 화자), 대화 상태 번호.
- 미션 템플릿 출현 항목의 아이템 번호, 아이템 세력 목록.
- 해석기가 없는 파일(`party_templates`·`parties`·`factions`): U가 정수 필드를 바꾸면 **중단**(실수 좌표·관계값만 허용).
- 파일 단위 병합기가 없는 파일(예: `troops.txt`): I 채택, 버린 U 변경 줄을 `merge_log.json`의 `dropped_u_lines`에 기록.

## 테스트 (2026-11-20 결과)

아래 표는 병합 도구 시험(`test_identity.py`·`test_semantic.py`·`validate.py`)의 2026-11-20 결과다. 그 뒤에 생긴 생성기 단계(9~26단계)의 시험은 위 표의 `runall.sh` 하나로 돌리고, 결과는 `<로그 폴더>\summary.txt`에 남는다.

| 테스트 | 결과 |
| --- | --- |
| `test_identity.py` T1 B·B·B | 34파일 불일치 0 |
| `test_identity.py` T2 I·B·B | 34파일 불일치 0 |
| `test_identity.py` T3 I·I·B | 34파일 불일치 0 |
| `test_semantic.py` Immersive+Enhanced | 스크립트 U만 15·I만 31·무변경 691, 대화 U만 21·I만 112·무변경 3984 전부 일치 |
| `validate.py` 병합 결과 | 오류 0, 경고 0, 무태그 ID 검사 fac 2·trp 10·itm 1 |

### 묶음 밖 시험

`runall.sh`가 돌리지 않는 시험이다. 입력이 체인 출력이 아니라서 손으로 준비한다.

| 시험 | 인자 | 준비 |
| --- | --- | --- |
| `test_identity.py` | `<작업 폴더> <build\I>` | 전체 빌드 2단계의 `build\I`. 원본은 게임 워크숍 폴더에서 읽는다 |
| `test_semantic.py` | `<원본(워크숍 폴더)> <build\I> <build\U> <build\txt>` | 전체 빌드의 5단계가 같은 인자로 부른다 |
| `test_port_items.py` | `<pandol> <pre8> <p1> <목록 csv>` | 아래 절차 1·3 |
| `test_port_resources.py` | `<pandol> <pre8> <p1> <p2>` | 아래 절차 1~4 |
| `test_port_features.py` 전수 판 | `<9단계 출력(체인 출력의 09_pctf)>` | `--quick` 없이 돌린다. 약 5분 30초 |

`test_port_items.py`·`test_port_resources.py`는 옛 산출물 `build\m1_port`·`build\m2_res`로는 돌지 않는다(그때의 대상 모듈이 남아 있지 않다). 8단계 앞 모듈을 새로 조립하고 이식 도구를 다시 돌린 결과로 본다. 전제는 전체 빌드의 1~4b단계 산출물(`build\txt`·`build\I`·`build\U`·`build\src\popot\Optimized Textures`), 게임의 `Modules\pandol`, 목록 `build\pandol_audit\m0_scope.csv`다.

1. 8단계 앞 모듈 `pre8`을 게임 꼴 폴더 `<작업>\fg` 아래에 조립한다(이미 있는 폴더면 멈춘다): `py -I -X utf8 tools\wbmerge\assets.py build\txt <작업>\fg\Modules\pre8 build\I build\U "build\src\popot\Optimized Textures" <로그 json>`
2. 리소스 도구와 그 시험은 대상 모듈의 두 단계 위에서 `CommonRes`와 `Textures`를 읽는다. `<작업>\fg\CommonRes`와 `<작업>\fg\Textures`를 게임 폴더의 같은 이름 폴더로 잇는다(`mklink /J`, 읽기만). 끝나면 `cmd /c rmdir`로 연결만 푼다. 재귀 삭제하면 게임 폴더의 원본이 지워질 수 있다.
3. 아이템: `port_items.py --src <pandol> --dst <pre8> --list <csv> --out <p1> --unlock-npc-skills`를 돌린 뒤 `test_port_items.py <pandol> <pre8> <p1> <csv>`
4. 리소스: `port_resources.py --src <pandol> --dst <pre8> --port <p1> --out <p2>`를 돌린 뒤 `test_port_resources.py <pandol> <pre8> <p1> <p2>`

`<p1>`·`<p2>`는 `Modules` 폴더 밖에 둔다(두 도구가 `Modules` 아래로는 출력하지 않는다). 2026-12-11에 이 절차로 네 명령이 모두 종료 코드 0이었다.

## 전체 빌드의 스위치

`tools/build_complete.ps1`의 스위치 열둘과 그때 건너뛰는 단계. 뒤 단계가 앞 단계의 결과를 쓰므로 함께 빠지는 단계가 있다.

| 스위치 | 건너뛰는 단계 |
| --- | --- |
| `-NoPctf` | 9 |
| `-NoUis` | 12 |
| `-NoQualisStack` | 15 |
| `-NoOso` | 16(16b 포함)·17·18·19·20·22·23 |
| `-NoOmcs` | 17·18·19·20·22·23 |
| `-NoDfes` | 18·19·20·22·23 |
| `-NoRtc` | 19·20·22·23 |
| `-NoDpl` | 20·22·23 |
| `-NoSai` | 22·23 |
| `-NoNfr` | 23 |
| `-NoOverlay`, `-NoTweaks` | 지원하지 않는다. 시작할 때 오류로 멈춘다(아래 알려진 한계) |

21단계(야영 메뉴 정리)와 24단계(메뉴 묶기)는 스위치 없이 늘 돌고, 빠진 모드의 선택지는 건너뛴다. `-NoPctf`·`-NoUis`·`-NoQualisStack`만 준 빌드가 끝까지 가는지는 2차 검수에서 확인하지 않았다.

## 알려진 한계

- `tools/build_complete.ps1`의 `-NoOverlay`·`-NoTweaks` 빌드는 지원하지 않는다(최종 검수 BLD-C02). 14단계 `latefix.py` FIX-4의 기준선(`var_baseline.txt`)이 8단계 오버레이와 11단계 Pendor Tweaks가 든 빌드다. 2026-12-04(수정 지시서 5)부터 이 스위치를 주면 아무것도 만들기 전에 오류로 멈춘다(`test_build_tools.py`). 그 밖의 스위치(`-NoPctf`·`-NoUis`·`-NoQualisStack`·`-NoOso`·`-NoOmcs`·`-NoDfes`·`-NoRtc`·`-NoDpl`·`-NoSai`·`-NoNfr`)는 그대로 있다.
- `tools/build_complete.ps1`은 공용 중간 폴더(`build\src`·`I`·`U`·`txt`와 `build\*_build`)를 `-Dst`와 무관하게 지우고 다시 쓴다. `build\txt`는 체인(`chain.py`)의 입력이다. 두 벌을 겹쳐 돌리지 않는다.
- `tools/port.ps1`(1~8단계 가운데 트윅 이식)은 `-SrcDir`를 꼭 적어야 한다. 기본값은 없다(최종 검수 BLD-C09).
- `port_resources.build`는 `module.ini`의 줄 끝이 `\r\n`이라고 가정한다(최종 검수 PF-C14의 남은 것). 줄 끝이 `\n`뿐인 `module.ini`를 입력으로 주는 경우는 다루지 않는다. 10b단계 `port_skin_hair.py`는 수정 지시서 5에서 줄 끝에 기대지 않게 고쳤다.

## 보완 이력

- 2026-11-20: 무태그 ID(시그니처 표), 화자 필드, 미션 템플릿 아이템, 아이템 세력, 중복 이름 고유화(PoP 원본에 str 26·trp 3·itm·spr·snd 각 1 중복 — 이전 빌드에서 `itm_helmet_knight_helm_black` 두 번째 레코드가 첫 번째를 덮어쓰던 버그 수정), 헤더 형식 보존, 위치 기반 파일 가드, 항등·의미 테스트 추가.
- 2026-11-23: `port_items.py` 추가. `wbfmt` 읽기·쓰기가 UTF-8 한글의 `0x85`·`0xA0` 바이트를 공백으로 처리하지 않도록 보존(항등 테스트 34파일 불일치 0).
- 2026-11-23: `port_resources.py`가 장갑의 `_r` 메시를 함께 옮기고 분리 텍스처를 소문자 `.dds`로 기록하도록 수정. `overlay.py` 추가, 재빌드 결과가 완성 모듈과 파일 5,890개 모두 바이트 일치.
- 2026-11-24: `port_features.py`·`test_port_features.py` 추가(F1). Complete 기준 27개 중 19개 이식 가능(한 번에 이식해도 시험 통과, 병종 슬롯 200→179 재배정 1건), 8개는 대상에 없는 병종·메시·부대 템플릿·지도 아이콘 때문에 중단.
- 2026-11-28: `port_skin_hair.py` 추가(빌드 10b단계) — pandol 스킨 머리 모양 중 빠진 것을 목록 끝에 붙이고 메시를 새 BRF로. `port_resources.build`에 `need`(메시 이름 직접 지정), `loaded`에 `game`(Modules 밖 build 폴더 입력).
- 2026-11-28: `port_features.py` NPC 이관 — `holders`(보관 병종), `troops`(병종 전체 이식: 장비·세력·승급 이름 변환), `dialogs`(대화 줄 선택·번호 상태 등록·번역), 병종 슬롯 재배정에서 Pendor Tweaks 구역 180~189 예약. 시범 `npc_companions_pilot`.
- 2026-11-28: 경유 인물 이관 — 대화 사양을 기능별로 고름(목록 가능, `only`·`exclude`는 그 사양에만), 이식 병종 순서를 배치 목록 `trp`로 고정(시드보다 먼저), 직접 이식하는 병종에는 대체표 미적용, 끝이 시작 이하인 빈 병종 구간은 PCTF 구간 검사 제외.
- 2026-11-28: `port_features.py` T0 확장 — `features.json`의 `subst`(ID 대체표)·`meshes`(대상 리소스에 있는 메시 추가 허용)·`menus`(pandol 메뉴 선택지 순서·결과 덮어쓰기)·`no_setting`, 양끝이 대상에 없는 병종 범위 무력화(`range_null`). `pf_hooks.py` `menu_option`에 `always`·`after`. 새 게임 시작 옵션 `start_choice`·`start_as_lord` 설치.
- 2026-11-28: 남은 NPC 이관 — 기능 정의 `party_templates`(부대 틀 이식: 병종·세력·지도 아이콘 이름 변환), `qstrs`(새 빠른 문자열 `qstr_pf_*` {이름: 한국어}), 훅 `trigger`(`triggers.txt`에 원본 `src_index`+`src_anchor` 또는 기호 `head`·`cond`·`cons`), 이식 병종 묶음 안의 범위는 이름 순서가 같으면 PCTF 검사 통과, `ERR_SHOW`. `latefix.py` FIX-4: `var_baseline.txt` 기준 전역 변수 배치 이전(세이브 불러오기 때 한 번).
- 2026-11-29 뒤의 변경(OSO·OMCS·DFES 단계와 그 시험, 최종 검수의 수정)은 이 이력에 적지 않았다. 단계별 문서(`docs/oso/`·`docs/omcs/`·`docs/dfes/`·`docs/pendor-tweaks-design.md`·`docs/uis-design.md`)와 git 기록이 기준이다.

## 제3자 파일

- `third_party/wreck/` — [Vetrogor/wreck](https://github.com/Vetrogor/wreck) 커밋 `027c968` 의 헤더 7개 + LICENSE(MIT). 실행하지 않고 주석만 파싱.
