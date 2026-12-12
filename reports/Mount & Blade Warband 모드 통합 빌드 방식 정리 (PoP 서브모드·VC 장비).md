# Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비)

Nov 20, 2026 · @claude

결론: Prophesy of Pendor 3.9.5는 Module System 소스가 공개되지 않았고, 디컴파일해도 다시 컴파일되는 소스가 나온다는 보장이 없습니다. 그래서 여러 서브모드를 하나로 합치는 최선의 방법은 **워크숍 원본을 기준(B)으로 삼아 컴파일된 txt를 "이름 기반 3-way 병합 → 통합 번호로 재인코딩"하는 것**입니다. 여기에 위키 트윅 번호로 중복을 걸러내고, OpenBRF로 자산·셰이더를 검사하는 단계를 붙입니다. 다만 이 저장소의 `tools/wbmerge`는 **태그가 붙은 피연산자만 재매핑**합니다. 태그 없이 저장되는 파라미터와 데이터 파일의 일반 인덱스는 보완해야 하고, Viking Conquest 장비는 **개인용 별도 모듈에만** 얹어야 합니다(공유 금지).

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 빌드 | Mount & Blade: Warband 1.174 (Steam). `mb_warband.exe`는 32비트이며 Large Address Aware 플래그가 이미 켜져 있음(로컬 PE 헤더 확인) |
| 모드 기반 | Prophesy of Pendor 3.9.5 (Workshop [875202420](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420), 최종 갱신 2020-03-12). `module.ini`: `module_version = 3950`, `compatible_with_warband = 1.174`. "3.9.5", "3.9.5.1", "v3.9.5.6.zip"은 모두 같은 빌드 |
| 로더·프레임워크 | 없음. 엔진 기본 모듈 방식(`Modules\<모듈>` 폴더 + `module.ini`)을 씀. WSE2(최신 표기 1.1.2.0, 미확인)는 선택 사항 |
| 필요 런타임 | 병합 도구: Python 3(`py -I -X utf8`). 원본 Module System·W.R.E.C.K.: Python 2.6/2.7(Python 3용 W.R.E.C.K. 포크 있음). 자산 검사: OpenBRF Redux. WSE2를 쓸 경우 x86 VC++ 2013 런타임 |
| 대상 모드 수 | PoP 기반 1개 + 서브모드 10개(아래 표) + DLC 2종(VC·NW). 산출 방법: 연구 노트에 있는 Nexus·GitHub 페이지 기준 |
| 기준일 | 2026-11-20 |

표의 버전은 각 모드 페이지(Nexus·GitHub) 표기입니다. 다운로드 수는 이번 조사에서 수집하지 못해 모두 "미확인"으로 적었습니다(기준일 2026-11-20).

## 엔진·모듈 구조 — 모든 참조가 "목록 위치"라서 병합은 곧 재번호 작업이다

Warband 모듈은 Python Module System이 뽑아낸 평문 "컴파일" 파일 묶음입니다. PoP 3.9.5에는 스크립트 754개, 대화 4.2천 줄, 메뉴 319개, 병종 1.2천 개, 아이템 1.6천 개가 들어 있습니다(로컬 파일 헤더). 파일 안 레코드는 `trp_player`, `dlga_start:member_talk`처럼 **이름**으로 적혀 있습니다. 하지만 엔진과 바이트코드는 레코드를 **위치(인덱스)**로 가리킵니다. 모든 교차 참조는 64비트 정수 `(tag << 56) | index`입니다([header_common.py](https://github.com/vornne/pw_module_system/blob/HEAD/header_common.py)). 예를 들어 PoP `scripts.txt`의 `game_start` 안에 있는 `432345564227567630`은 `6<<56 | 14`, 즉 세력 14번입니다(로컬 디코딩). 그래서 어느 목록이든 항목 하나가 끼어들거나 빠지면 그 뒤 항목을 가리키는 모든 파일의 숫자가 **조용히 다른 대상**을 가리키게 됩니다.

| 구성 요소 | 확인된 사실 | 병합에서의 의미 | 근거 |
| --- | --- | --- | --- |
| 컴파일 txt | `scripts.txt`(헤더 `scriptsfile version 1`), `conversation.txt`(`dialogsfile version 2`) 등은 헤더와 레코드 수로 시작함. `variables.txt`, `dialog_states.txt`는 이름만 한 줄씩 나열 | 레코드를 더하면 헤더 개수도 고쳐야 함. 헤더보다 많은 줄은 로드되지 않음 | 로컬 파일 |
| ID 태그 | 1 레지스터, 2 전역변수, 3 문자열, 4 아이템, 5 병종, 6 세력, 8 파티 템플릿, 9 파티, 11 미션 템플릿, 12 메뉴, 13 스크립트, 16 사운드, 17 지역변수, 22 퀵스트링 등 25종 | 태그로 종류를 알아내 이름으로 바꿀 수 있음 | [header_common.py](https://github.com/vornne/pw_module_system/blob/HEAD/header_common.py) |
| **태그 없는 파라미터** | 컴파일러의 `get_id()`는 일부 파라미터를 `& 0xffffffff`(remove_opmask)로 태그를 떼고 기록함 | **태그만 보는 재매핑 도구는 이런 값을 찾지 못함** | [process_operations.py](https://github.com/vornne/pw_module_system/blob/HEAD/process_operations.py) |
| 퀵스트링 | 컴파일러가 이전 `quick_strings.txt`를 다시 읽어 기존 번호를 유지하고 새 문자열을 뒤에 붙임 | 병합할 때도 **끝에 추가**해야 함. 서브모드끼리 같은 번호에 다른 문자열이 있을 수 있어 텍스트로 대조해야 함 | [process_operations.py](https://github.com/vornne/pw_module_system/blob/HEAD/process_operations.py) |
| 대화 화자 | 대화의 화자 필드는 병종 인덱스이며, 버전이 바뀌면 병종 오프셋을 반영해야 함(4095, 69631 제외) | 태그 없는 병종 번호이므로 별도 처리가 필요함 | [PoP 위키 Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide) |
| 세이브 | 세이브가 전역변수 등을 인덱스로 저장한다는 설명 | 끝에 추가하면 기존 세이브가 열린다는 말이 있으나 커뮤니티 의견(미확인). 이 빌드는 새 게임 전용으로 가정 | 커뮤니티 의견 |
| module.ini 리소스 | `load_resource`는 `CommonRes`, `load_mod_resource`(또는 `load_module_resource`)는 모듈 `Resource`에서 읽음 | 같은 이름의 BRF는 키워드로 어느 쪽을 쓸지 정할 수 있음 | 로컬 Native `module.ini`, [OpenBRF iniData.cpp](https://github.com/Swyter/openbrf-redux/blob/HEAD/iniData.cpp) |
| BRF 이름공간 | OpenBRF는 모든 BRF의 텍스처·셰이더·재질·메시·바디·스켈레톤·애니메이션 이름을 **대소문자 무시** 전역 이름공간으로 보고, 중복이면 "Duplicate", 없으면 "Missing"으로 보고함 | 같은 이름이 두 번 있을 때 어느 쪽이 이기는지는 문서가 없음(미확인). **중복은 이름을 바꿔 없애는 것**이 안전함. PoP는 `use_case_insensitive_mesh_searches = 1` | [OpenBRF iniData.cpp](https://github.com/Swyter/openbrf-redux/blob/HEAD/iniData.cpp), 로컬 PoP `module.ini` |
| 재질 → 셰이더 | 재질은 셰이더 1개와 텍스처 슬롯을 **이름으로** 참조함 | 옮겨 온 재질의 셰이더 이름이 대상 모듈의 셰이더 세트에 있어야 함 | [brfMaterial.h](https://github.com/Swyter/openbrf-redux/blob/HEAD/brfMaterial.h) |
| 모듈 셰이더 | Native와 PoP 3.9.5는 fxo가 없음. NW는 `mb_2a/2b.fxo`, VC는 `mb.fx`(컴파일본)와 `mbsrc.fx`(소스, 기법 119개), Pendor Enhanced는 자체 `.fxo`를 동봉함 | 셰이더 세트를 하나 고르면 다른 세트의 기법에 의존하는 재질이 깨질 수 있음 | 로컬 파일, [Pendor Enhanced GitHub](https://github.com/SlyCrackz/Pendor-Enhanced) |
| 메모리 | 1.174 exe는 이미 LAA여서 4GB 패치를 해도 효과가 없음. 가상 주소 공간 약 4GB를 텍스처·메시·게임 상태가 나눠 씀 | 텍스처가 많은 모드를 합칠수록 메모리 부족으로 튕길 위험이 커짐. 쓰지 않는 BRF를 빼고 압축 DDS를 씀 | 로컬 PE 헤더, `rgl_log.txt` |
| WSE2 | 자체 셰이더 형식을 씀. 모듈이 셰이더를 바꿨다면 지우거나 WSE2용 셰이더가 필요하고, 그러지 않으면 튕긴다는 안내가 있음. 64비트 여부는 미확인 | Enhanced의 fxo가 들어간 통합 모듈은 WSE2에서 그 fxo를 빼야 함 | [Steam WSE2 가이드](https://steamcommunity.com/sharedfiles/filedetails/?id=2682584826) |
| rgl_log.txt | 실행할 때마다 새로 씀. `get_object failed for <종류>: <이름>`은 로드된 BRF에 없는 이름을 참조했다는 뜻. `UNABLE TO MAP SOUND CODE`는 엔진이 이름으로 찾는 사운드가 없다는 뜻 | 병합 후 경고를 입력 모듈들의 로그와 **diff**해서 새로 생긴 경고만 추적함 | 로컬 `rgl_log.txt` |

### 기존 `tools/wbmerge` 도구에 대한 정정 — 태그 없는 값은 재매핑되지 않는다

이 저장소의 병합 도구는 구조상 **태그 비트(`a >> 56`)가 있는 값만** 심볼로 바꾸고 다시 인코딩합니다. 대상은 `wbfmt.remap_ops`, `merge.sym_arg`/`enc_arg`, `vc_import.fix_ops`이고, 검증 도구 `validate.check_ops`도 태그로만 범위를 검사합니다. 엔진 노트에 따르면 컴파일러는 일부 파라미터를 `& 0xffffffff`로 태그 없이 기록합니다([process_operations.py](https://github.com/vornne/pw_module_system/blob/HEAD/process_operations.py)). 태그만 보는 재매핑 도구에는 이런 값이 그냥 작은 정수로 보이므로 **옛 번호 그대로 남습니다**. 데이터 파일 쪽도 같은 문제를 안고 있습니다. `conversation.txt` 두 번째 필드(화자 병종 + 플래그)는 위키가 병종 오프셋을 따로 반영하라고 명시한 태그 없는 값입니다. `merge.py`는 이 필드(`flags`)를 원문 그대로 둡니다. `party_templates.txt`·`factions.txt`·`parties.txt`는 `merge_positional`이 토큰 단위로 3-way 병합할 뿐 재번호하지 않습니다. `troops.txt`의 인벤토리·세력 번호도 태그 없는 정수로 저장된다고 봅니다(파일 형식에서 나온 추론, 미확인).

통합 모듈(`Prophesy of Pendor Complete`)이 "검증 오류 0"을 받은 데에는 이유가 있습니다. 통합 이름표가 I(Immersive) 순서를 그대로 쓰고 U 전용 항목만 끝에 붙였기 때문에, **I에서 온 레코드는 태그 없는 값도 우연히 맞습니다**. 위험은 U(Enhanced 계열)에서 옮겨 온 레코드에 몰려 있습니다. 병합 로그상 스크립트 18개, 대화 89줄, 메뉴 6개, 미션 템플릿 변경 21건이 여기에 해당합니다(`tools/wbmerge/logs/merge_log.json`(2026-12-12부터 git 추적 제외, 로컬에만 있음)). 같은 이름의 대상이 I와 U에서 다른 위치에 있다면 이 레코드들의 태그 없는 값은 틀린 대상을 가리킵니다. 또 `validate.py`가 검사하는 것은 태그 있는 값뿐이므로 "오류 0"은 태그 없는 값에 대해서는 아무것도 보증하지 않습니다.

보완 방법은 세 가지입니다. 첫째, Module System 1.171의 `header_operations.py`(또는 위키가 안내하는 Dalion 헤더)에서 **연산 코드별 파라미터 타입 표**를 만들어, 태그가 없어도 그 위치의 값을 해당 종류로 디코딩합니다. 둘째, 대화 화자 필드, 파티 템플릿의 병종 목록, 파티의 템플릿·세력, 아이템 세력 목록, 병종 인벤토리에 **필드 스키마**를 정의하고 이름 기반으로 재번호합니다. 셋째, B·B·B를 넣으면 B와 바이트 단위로 같고 I·B·B를 넣으면 I와 같은지 확인하는 **항등 왕복 테스트**를 회귀 테스트로 둡니다. 덧붙여 VC 장비 이식기 `vc_import.py`는 새 아이템을 `itm_items_end` 바로 앞에 끼워 넣습니다. PoP에서는 이 항목이 맨 끝(원본 기준 1572번)이라 기존 아이템 번호는 바뀌지 않습니다. 하지만 `itm_items_end`를 가리키는 태그 없는 참조가 있다면 마찬가지로 놓칩니다.

## 빌드 방식 비교 — PoP에서는 소스 빌드가 막혀 있고, 컴파일 txt 병합만 실제로 굴러간다

정석은 소스(Module System) 수준에서 병합하는 것입니다. 커뮤니티도 "컴파일 txt 병합은 매우 어렵다"는 쪽입니다([Steam 토론](https://steamcommunity.com/app/48700/discussions/0/1696043263490844410/), 커뮤니티 의견). 그런데 PoP 개발진은 소스를 내놓지 않고, 알려진 디컴파일러로는 컴파일 가능한 결과가 나오지 않는다고 PoP 위키가 직접 밝힙니다([Tweaking guide](https://pop3.fandom.com/wiki/Tweaking_guide)). 2026-11 출시된 TrueLoot도 소스가 비공개라 컴파일 파일에 직접 패처를 적용했다고 적었습니다([Nexus 6861](https://www.nexusmods.com/mbwarband/mods/6861)). PoP 서브모드 생태계 전체가 **이미 컴파일 txt 위에서 돌아가고 있다**는 뜻입니다.

| 방식 | 도구 | PoP 3.9.5 적용 가능성 | 장점 | 한계 | 판정 |
| --- | --- | --- | --- | --- | --- |
| Module System 소스 빌드 | 공식 MS 1.171 계열, [Scrubbed Module System](https://www.moddb.com/games/mount-blade-warband/downloads/scrubbed-module-system), W.R.E.C.K. | **불가**: PoP 소스 비공개 | ID를 심볼로 다루므로 병합이 가장 깔끔함 | 서브모드도 전부 소스가 없음 | 제외 |
| 디컴파일 → py 병합 → 재컴파일 | [cuellius/decomp](https://github.com/cuellius/decomp), [mateusbentes/decomp](https://github.com/mateusbentes/decomp), [Vetrogor/wreck](https://github.com/Vetrogor/wreck) | **입증 안 됨**: PoP 왕복 컴파일 성공 사례 없음. 헤더 문제가 decomp 이슈로 보고됨 | 이론상 소스 수준 병합이 가능함 | 지역변수·퀵스트링 이름이 사라짐. 개인용 전용이라는 경고가 있음. mateusbentes판은 2026-07 생성, 대형 모드 테스트 문서 없음 | **읽기 참고용**. 쓰려면 원본 왕복 diff 0을 먼저 증명해야 함 |
| 컴파일 txt 수작업 트윅 | Notepad++, PoP 위키 Tweaks(292개), [PoP Helper (macOS)](https://github.com/DenisPavlik/pop-helper-mac) | 가능(위키가 3.9.5.1 기준) | 트윅마다 정확한 코드·ID 공식이 있음 | 서브모드 하나는 수십 개 트윅에 자체 코드가 섞인 묶음이라 손으로 옮기기에는 양이 많음 | 소량 이식에 적합. 이 저장소의 `port.ps1`(정확히 1곳 일치할 때만 적용)이 이 방식 |
| **컴파일 txt 이름 기반 3-way 재매핑 병합** | 이 저장소의 `tools/wbmerge` | 가능. Immersive와 Unified 통합(Complete)을 실제로 조립함(게임 실행 테스트는 아직 안 함) | 원본 대비 양쪽 변경을 레코드 단위로 합치고 새 항목은 끝에 추가함. 실제 충돌만 사람이 결정함(충돌 8건) | 이름 없는 트리거는 유사도로 짝지어야 함. **태그 없는 값 미처리**(위 정정). 같은 기능을 서로 다르게 구현한 경우는 사람이 판정해야 함 | **주 방식으로 채택**(보완 후) |
| 에디터 도구 | Morgh's Editor(지원 표기 1.113–1.143), TweakMB, OpenBRF Redux | 부분 가능. Morgh's는 병종·아이템·세력·파티 같은 데이터만 다루고, TweakMB는 3.9.5에서 오래돼 맞지 않는다는 보고가 있음 | 데이터 수치 조정과 BRF 검사·이름 변경에 강함 | 스크립트·대화·트리거 같은 로직은 다루지 못함. Immersive 병종은 Morgh's v1.50에서 Error #6이 남 | 병합 후 **수치 조정과 자산 검사**에 사용 |
| 덮어쓰기 설치 | 수동 복사 | 서브모드 1개 또는 제작자가 설계한 스택만 가능 | 간단함 | 같은 txt를 바꾸는 모드끼리는 **마지막에 복사한 쪽이 통째로 이김** | 통합 용도로는 부적합 |

도구별 근거와 버전은 아래와 같습니다.

| 도구 | 버전·갱신 | 용도 | 근거 |
| --- | --- | --- | --- |
| [OpenBRF Redux](https://github.com/Swyter/openbrf-redux) | 마지막 푸시 2026-07-16. 원본 OpenBRF는 0.0.82e(2016-06-19) | BRF 열람·편집, 모듈 스캔(Duplicate/Missing) | GitHub(A) |
| [cuellius/decomp](https://github.com/cuellius/decomp) | 2017-09-06 생성, 마지막 푸시 2020-03-26 | txt → module_*.py 디컴파일(개인용 경고). PoP는 Native 헤더가 필요함([issue #2](https://github.com/cuellius/decomp/issues/2)) | GitHub(A) |
| [mateusbentes/decomp](https://github.com/mateusbentes/decomp) | 마지막 푸시 2026-10-02 | .NET 10 CLI/GUI, Warband1171·WSE 프로필, Python 3 소스 출력 | GitHub(A) |
| [Vetrogor/wreck](https://github.com/Vetrogor/wreck) | 마지막 푸시 2026-10-10 | W.R.E.C.K. 컴파일러의 Python 3 포크 | GitHub(A) |
| [W.R.E.C.K.](https://www.nexusmods.com/mbwarband/mods/5981) | v1.0.0(2015-03-01) | MS 대체 컴파일러(빠름, 오류 보고 개선) | 검색 요약(미확인) |
| [Morgh's Editor](https://www.nexusmods.com/mountandblade/mods/1798) | 지원 표기 1.113–1.143, 사용 버전 v1.50(Immersive README) | 병종·아이템 등 데이터 편집 | 검색 요약 + [Immersive README](https://github.com/aroktherevenger/Immersive-Pendor-Beta) |
| `tools/wbmerge` (로컬) | 2026-11-20 작성 | 이름 기반 3-way 병합(`merge.py`), 자산 병합(`assets.py`), 검증(`validate.py`), VC 장비 계획·이식(`vc_plan.py`·`vc_import.py`) | 로컬 파일 |

## PoP 서브모드 — 대부분 "원본 + 위키 트윅 묶음 + 자체 코드"이고, 서로 덮어쓰도록 만들어져 있다

모든 3.9.5 서브모드는 원본 3.9.5 위에 컴파일 txt를 **덮어쓰는** 형태입니다. 빌드 가능한 소스를 공개한 모드는 없습니다. PoP 위키는 트윅 묶음(Dani·Rebel 컴파일, Pendor Enhanced, ReVision, Unofficial Patch)이 **서로 배타적**이라고 명시합니다([Tweaks](https://pop3.fandom.com/wiki/Tweaks)). 여기서 "배타적"은 기능끼리 충돌한다는 뜻이 아니라 파일이 통째로 서로를 덮어쓴다는 뜻입니다. 같은 위키 트윅(예: 1i, 1k, 1t, 9d, 10w, 11c, 12k, 14f, 17n, 17x)이 여러 모드에 겹쳐 들어 있으므로 **위키 트윅 번호가 자연스러운 중복 제거 키**가 됩니다. 실제로 이 저장소에서 Unofficial Patch가 바꾼 스크립트 13개를 비교했더니, 11개가 Enhanced에도 있었고 그중 9개는 코드가 같았습니다(INSTALL_LOG).

| 모드 | 버전 | 다운로드 | 내용 |
| --- | --- | --- | --- |
| [Prophesy of Pendor 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) | 3.9.5 (2020-03-12) | 미확인 | 기반 모듈, 1.555 GB. 3.9.4 세이브와 호환 안 됨. 저작권 표기 "all rights reserved"(로컬 Changelog) |
| [The Complete Arsenal of Al-Aziz](https://www.nexusmods.com/mbwarband/mods/6315) | 1.5 (2021-03-28) | 미확인 | 공통 의존 모드(장비). 3.9.5.1을 덮어쓰는 방식이며 위키에 트윅 형태 판이 있음. 새 판금만 세이브와 호환 안 됨 |
| [Immersive Pendor](https://www.nexusmods.com/mbwarband/mods/6794) | 0.45b (Nexus, 2026-10-17). GitHub 체인지로그는 0.500 | 미확인 | 외교 확장, 동료 퀘스트, 여행 이벤트 30–45종, Freelancer, 메인 스토리 1–4장, 병종 약 200종 재조정. 위키 트윅 56종 포함. 설치 순서: 원본 → Al-Aziz → Immersive(항상 마지막). **0.500은 0.46 이하 세이브를 깨뜨림**. 저장소에 소스나 빌드 도구는 없음 |
| [Pendor Enhanced](https://www.nexusmods.com/mbwarband/mods/6594) | 1.0 (2024-03-18) | 미확인 | 위키 21개 분류를 그대로 따르는 트윅 묶음 + Al-Aziz + Dynamic Reassignment + Arena Overhaul + Polished Landscapes + HD 스카이박스 + 셰이더(.fxo). 라이선스 없음([GitHub](https://github.com/SlyCrackz/Pendor-Enhanced)) |
| [Improved troop trees](https://www.nexusmods.com/mbwarband/mods/6654) | 1.0 (Nexus 표기, 2025-03-15 갱신). 로컬 적용본은 1.1 | 미확인 | Pendor Enhanced 전용 애드온. 원본 PoP와 호환 안 되고 세이브도 호환 안 됨 |
| [Prophesy of Pendor Unofficial Patch](https://www.nexusmods.com/mbwarband/mods/6693) | 2.2 (2025-09-21) | 미확인 | 순수 위키 트윅 묶음 약 35개(1j, 2d, 2q, 8d, 15p, 16l, 21b, 21h, 21m 등). 호환성·세이브 관련 안내 없음 |
| [Pendor Restored](https://www.nexusmods.com/mbwarband/mods/6857) | v1 (2026-11-06) | 미확인 | 트윅을 깨끗한 3.9.5 위에 적용하는 것이 전제. 위키 트윅 다수 + 대량의 자체 대화·진행 코드. 새 게임 필요 |
| [Pendor Rearmed](https://www.nexusmods.com/mbwarband/mods/6367) | 2.5.1 (2025-08-25) | 미확인 | Morgh's Editor·TweakMB·위키 트윅으로 제작. Al-Aziz 필요. 버전마다 세이브가 깨짐. 병종 `troops.txt`만 다른 묶음에 써도 된다고 안내함 |
| [Falkrun's Pendor ReVision](https://www.nexusmods.com/mbwarband/mods/6596) | 3.1 (2026-02-07) | 미확인 | 트윅 묶음에서 시작해 개편 모드로 커짐(Al-Aziz 재조정, 화기, 세력 개편). 대체 txt를 선택 사항으로 제공 |
| [Legions submod](https://www.nexusmods.com/mbwarband/mods/6715) | beta (2025-08-19) | 미확인 | 제국 군단을 후기 로마 양식으로 바꿈. **Viking Conquest 애니메이션을 사용한다고 밝힘**. 교체 파일 목록 없음 |
| [TrueLoot and CutEveryone](https://www.nexusmods.com/mbwarband/mods/6861) | 1.1.0 (2026-11-17) | 미확인 | 커스텀 패처로 `scripts`·`mission_templates`·`menus`·`variables`·`quick_strings`를 교체함. 같은 파일을 바꾸는 다른 모드와 함께 쓸 수 없고 "마지막에 복사한 쪽이 이김". Restored 전용판이 따로 있음 |

설계상 함께 쓰도록 만든 스택은 세 가지뿐입니다. Enhanced → Improved troop trees, Al-Aziz → Immersive, Al-Aziz → Rearmed입니다. Immersive와 Enhanced·Unofficial Patch·Restored·ReVision을 합친 공개 빌드는 찾지 못했습니다. 이 저장소의 Complete 빌드에서는 Improved troop trees를 일부러 뺐습니다. 이 모드는 병종 말고도 아이템 238개, 재상 대화 7줄, 파티 템플릿, `game_start`를 자기 병종 설계에 맞춰 바꾸기 때문에 Immersive 병종과 엇갈립니다(INSTALL_LOG). 위키 트윅 중 9g(공성 원거리병 분산)와 2t(기사단 하사관 훈련)도 Enhanced의 구조 개편과 겹쳐 제외했습니다.

| 모드 | 재사용·허용 정책 | 등급 |
| --- | --- | --- |
| Prophesy of Pendor | 개발진의 공식 서브모드 허용 문구는 찾지 못함(미확인). 소스는 공개하지 않음. 실제로는 크레딧을 달고 편집한 txt를 배포하는 관행이 수년째 이어짐 | A(로컬 Changelog) + 추론 |
| **Immersive Pendor** | **2026-11-19 README 추가: 작가의 서면 허락 없이 Immersive의 파일·코드·병종·아이템·퀘스트 등을 다른 모드나 서브모드에 일부라도 넣거나 재업로드하는 것을 금지함.** Immersive가 들어간 통합 빌드는 개인용으로만 써야 하고, 공개하려면 작가의 허락이 필요함 | A([README](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/README.md)) |
| Pendor Enhanced | 라이선스 파일 없음. 저장소에는 결과 txt만 있음 | A([GitHub](https://github.com/SlyCrackz/Pendor-Enhanced)) |
| Al-Aziz | 트윅을 적용한 파일이 있으면 직접 맞추거나 트윅을 다시 적용하라고 안내함. 위키에 트윅 형태 판이 있음 | A([Nexus 6315](https://www.nexusmods.com/mbwarband/mods/6315)) |
| Pendor Rearmed | 병종 `troops.txt`를 다른 묶음에 써도 된다고 명시함 | A([Nexus 6367](https://www.nexusmods.com/mbwarband/mods/6367)) |
| 위키 트윅 | 트윅별로 작성자 크레딧을 둔 공개 지침 | A([Tweaks](https://pop3.fandom.com/wiki/Tweaks)) |

## DLC(VC·NW) — 코드와 셰이더 소스는 크레딧을 달면 쓸 수 있지만, 바이너리 자산은 다른 모드에 쓸 수 없다

두 DLC 모두 모더용 소스가 나왔습니다. Viking Conquest는 Reforged 2.023 패치와 함께 소스 코드와 추가 자산을 공개했습니다([Steam 공지 토론](https://steamcommunity.com/app/48700/discussions/0/365163686051506992/)). Napoleonic Wars는 1.006 패치(2012-09-11)와 함께 전체 소스를 공개했습니다([ModDB 뉴스](https://www.moddb.com/games/mountblade-warband-napoleonic-wars/news/napoleonic-wars-version-source-code-and-patch-1006-released)). 다만 라이선스 문구는 원문을 열지 못했고 검색 요약으로만 확인했습니다. 따라서 아래 정책 표의 세부 문구는 **"공식 페이지 내용이지만 원문 미확인"**으로 읽어야 합니다.

| DLC | 소스 공개 | 허용 범위 | 금지 | 근거 |
| --- | --- | --- | --- | --- |
| Viking Conquest (로컬 `module_version = 2072`) | Module System(커뮤니티 목록상 2.044)과 모더용 Binary Files | VC가 아닌 모드에도 **VC 모드·셰이더 소스**를 크레딧을 달고 쓸 수 있음 | **VC 바이너리 파일(텍스처, 모델, 애니메이션, 사운드, 음악, 장면)을 VC가 아닌 모드에 사용** | [VC 공식 사이트](https://store.steampowered.com/appofficialsite/321300), [포럼 t349080](https://forums.taleworlds.com/index.php?threads/module-source-dowload-license-and-rules.349080/) (검색 요약, 원문 미확인) |
| Napoleonic Wars (`has_single_player = 0`) | 소스 1.006, 이후 1.104 패키지 | — | 설치 과정에서 NW 시리얼 키를 확인하지 않는 한 NW 콘텐츠(모델, 텍스처, 스크립트, 셰이더, 사운드)를 Warband 등으로 옮기는 것 | [ModDB NW 소스](https://www.moddb.com/games/mountblade-warband-napoleonic-wars/downloads/napoleonic-wars-source-code) (검색 요약, 원문 미확인) |
| 포럼 운영 원칙 | — | 특정 자산은 개발사에 허락을 요청하라는 안내 | DLC 자산을 Warband 모드에 쓰는 것. 규칙을 어기고 얻은 자산은 "도용"으로 보며 포럼 영구 차단 사유 | [포럼 t434279](https://forums.taleworlds.com/index.php?threads/vc-nw-wfas-and-the-question-can-i-take-some-stuff-from-there-for-my-mod.434279/), [Modding Guidelines](https://forums.taleworlds.com/index.php/topic,374313.0.html) (검색 요약, 원문 미확인) |

**정책 결론**: 개인 PC에서 배포하지 않고 쓰는 경우를 명시적으로 허용하거나 금지하는 공식 문구는 찾지 못했습니다(미확인). VC 라이선스를 엄격히 읽으면 개인용 예외 없이 "VC가 아닌 모드에서의 바이너리 사용"을 금지합니다. 따라서 **VC 메시·텍스처가 들어간 PoP 빌드는 두 DLC를 모두 가진 사용자가 자기 PC에서만 쓰는 개인용이며, 어떤 형태로도 공유하지 않습니다**(Workshop, Nexus, ModDB, GitHub 업로드 금지). 이 저장소의 git에는 VC 바이너리나 그 파생 BRF를 넣지 않습니다. 이식 스크립트 같은 코드만 추적합니다. 공개해도 되는 것은 VC 코드·셰이더 소스를 크레딧을 달고 쓴 부분뿐입니다. NW 콘텐츠는 이 프로젝트에서 다루지 않습니다.

기술 제약도 큽니다. VC `module.ini`는 PoP와 전투 모델이 다릅니다. `missile_damage_speed_power = 6`(PoP 원본은 1.2, 로컬 확인), 방어 흡수 계수 cut 0.8 / pierce 0.65 / blunt 0.65 같은 값입니다. 그래서 아이템 수치를 그대로 옮기면 너무 세거나 약해집니다. VC 재질은 `La_Grandmasters_Shaders.brf`의 계절·`envmap_metal`·물 셰이더 기법을 참조합니다. PoP에는 이 기법들이 없으므로 셰이더를 바꾸지 않은 재질은 깨지거나 엉뚱한 반사로 렌더링됩니다. 셰이더가 없을 때 엔진이 오류를 내는지 조용히 대체하는지는 미확인입니다. NW 화기는 멀티플레이 전용 모듈의 스크립트(장전·일제사격)와 colorspec 셰이더에 묶여 있어 싱글 PoP로 옮기기에는 득보다 손이 큽니다. colorspec을 읽는 Native 셰이더는 없다는 커뮤니티 의견도 있습니다([포럼 t447241](https://forums.taleworlds.com/index.php?threads/need-help-with-correcting-textures-transferred-from-iron-europe-to-between-empires.447241/)). Immersive가 이미 자체 화기 아이템을 넣었으므로(INSTALL_LOG) 화기는 그쪽을 쓰는 편이 낫습니다. 이 저장소의 `vc_import.py`는 이런 제약에 맞춰 설계되어 있습니다. VC 셰이더 레코드에 기록된 **첫 대체 셰이더**로 재질을 바꾸고, 수치를 종류별 **백분위로 PoP 분포에 맞추고**, 상점 판매 장비 가운데 아이템 트리거가 없고 이름이 겹치지 않는 것만 고릅니다. 다만 INSTALL_LOG에는 실행 기록이 없습니다.

## 권장 빌드 방식과 단계 — "기준 고정 → 입력별 단독 조립 → 심볼 병합 → 무태그 보정 → 정적·실행 검증", VC는 마지막 개인용 층

권장 방식은 **워크숍 원본을 B로 두는 컴파일 txt 이름 기반 3-way 재매핑 병합**입니다. 여기에 위키 트윅 번호 기반 중복 제거와 OpenBRF 자산·셰이더 검사를 붙이고, 앞에서 정정한 **무태그 피연산자 보완**을 반드시 넣습니다. 디컴파일은 코드를 읽고 이해하는 용도로만 쓰고, Morgh's Editor는 병합이 끝난 뒤 수치를 조정할 때 씁니다. 우선순위는 이 저장소에서 이미 정한 대로입니다. 병종·충돌 시 기본값은 Immersive(+Al-Aziz)이고, Enhanced는 겹치는 기능을 뺀 나머지를, Unofficial Patch는 패치 파일이 아니라 **위키 트윅 지침**으로 옮긴 11개를 넣습니다.

| 단계 | 작업 | 도구 | 통과 조건 |
| --- | --- | --- | --- |
| 0 | 기준 고정: 워크숍 875202420을 `Modules`로 복사해 읽기 전용 기준 B로 쓰고 SHA-256 목록을 저장함 | 복사·해시 | 사본 해시가 원본과 일치. 워크숍 원본은 건드리지 않음 |
| 1 | 입력 조립: 서브모드마다 "B + 공식 설치 순서"로 단독 모듈을 만듦(I = B→폰트→최적화 텍스처→Al-Aziz→Immersive, U = B→Enhanced→위키 트윅 11개) | 수동 복사, `port.ps1` | 각 입력이 단독으로 실행됨. `rgl_log.txt`의 기준 경고 목록 저장 |
| 2 | 변경 목록화: B 대비 이름 단위 diff. 체인지로그·README의 위키 트윅 번호를 붙여 겹치는 트윅을 표시함 | `diff3.py`, `similar.py`, 위키 Tweaks | 양쪽 모두 바꾼 레코드 목록과 트윅 번호 대응표 |
| 3 | 정책 결정: 실제 충돌 시 I 채택, 같은 기능의 중복 구현(경호원, 둔기 명령)은 한쪽만 남김. 제외 목록(`EXCLUDE`, Improved troop trees, 9g·2t) 확정 | `conflicts.py` | 충돌마다 결정과 사유를 기록 |
| 4 | 병합: 태그 피연산자를 심볼로 바꿔 3-way 병합. 새 항목은 **끝에만 추가**하고, 퀵스트링은 텍스트로 대조하고, 트리거는 유사도로 짝지은 뒤 헤더 개수를 다시 계산함 | `merge.py` | 병합 로그 생성, 예상 밖 신규 종류는 0 |
| 5 | **무태그 보정(신규)**: 연산 코드 시그니처 표로 태그 없는 파라미터를 디코딩·재번호. 대화 화자 필드, 파티 템플릿, 파티, 아이템 세력, 병종 인벤토리는 필드 스키마로 재번호 | `header_operations.py`(MS 1.171 또는 Dalion 헤더) 기반 확장 | U에서 온 레코드의 무태그 값이 이름 기준으로 I 번호와 일치 |
| 6 | 정적 검증: 헤더 수 = 실제 줄 수(Enhanced `conversation.txt`가 헤더 4303보다 5줄 많은 문제), 태그·무태그 모든 ID 범위, `call_script` 대상, 대화 상태 도달성, 화자 병종 범위. B·B·B와 I·B·B **항등 왕복 테스트** | `validate.py` 확장 | 오류 0, 왕복 결과 바이트 동일 |
| 7 | 자산: 자산 3-way, `module.ini` 3-way, OpenBRF 모듈 스캔(Duplicate/Missing 0). 재질의 셰이더 이름이 활성 셰이더 세트(Enhanced fxo 포함 여부)에 있는지 확인 | `assets.py`, OpenBRF Redux, `brf.py` | 리소스 누락 0, 이름 중복은 바꿔서 해소 |
| 8 | 실행 검증: **새 게임**으로 시작. 입력 모듈 대비 `rgl_log` 경고 diff, 핵심 기능 점검(외교, 기사단, H 휘파람, 민간인 복장 등), 대규모 전투에서 메모리 확인 | 게임, `rgl_log.txt` | 새 경고 0 또는 원인 확인 완료, 기능 점검 통과 |
| 9 | (선택, 개인용) VC 장비 층: 검증된 통합 모듈을 복사한 뒤 `vc_import.py` 실행(대체 셰이더, 백분위 재조정, `itm_items_end` 앞에 삽입). 다시 7·8단계 수행 | `vc_plan.py`, `vc_import.py`, OpenBRF | VC 메시·재질의 Missing 0. **결과물은 git·Workshop·Nexus에 올리지 않음** |
| 10 | 기록·고정: INSTALL_LOG에 입력 버전·해시·충돌 결정을 남기고 백업함 | — | 다른 사람이 같은 결과를 재현할 수 있는 수준 |

## 설치 시 참고

함께 쓰면 안 되는 조합은 같은 txt를 교체하는 모드끼리입니다. 예를 들어 TrueLoot와 다른 트윅 묶음, Unofficial Patch와 Enhanced·Restored·ReVision·Rearmed, Improved troop trees와 Immersive 병종이 그렇습니다. 이런 조합은 덮어쓰기로는 하나만 남으므로 위 병합 절차를 거쳐야 합니다. Immersive 설치 뒤에 Al-Aziz를 다시 설치하면 Immersive의 아이템·대화·메뉴·스크립트를 덮어씁니다([README](https://github.com/aroktherevenger/Immersive-Pendor-Beta/blob/main/README.md)). WSE2는 Immersive·Rearmed가 권장합니다. 그러나 PoP 3.8 이하 안내문에는 WSE가 맞지 않는다고 적혀 있습니다(WSE1 시절 기준이라 지금과 다를 수 있음, 미확인). 또 Enhanced의 fxo를 포함한 통합 모듈은 WSE2에서 셰이더 충돌로 튕길 수 있으므로 **먼저 기본 exe로 검증**합니다. 메모리는 exe가 이미 LAA여서 4GB 패치로 얻을 것이 없습니다. 텍스처를 많이 넣을수록 위험해지므로 쓰지 않는 BRF를 `module.ini`에서 뺍니다.

세이브 호환은 없다고 보고 **새 게임 전용**으로 운영합니다. 병합하면 인덱스가 바뀌고, Immersive 0.500은 0.46 이하 세이브를 깨뜨리며, Rearmed·Improved troop trees·Restored도 세이브 비호환을 명시합니다. 백업은 덮어쓴 원본을 `backup\<항목>\`에 상대 경로를 유지해 보관하고, 새로 추가한 파일 목록을 남깁니다(INSTALL_LOG 방식). 작업은 언제나 `Modules`의 **사본**에서 합니다. Steam Workshop은 업데이트할 때 모드 파일을 덮어쓴다고 경고하므로([Workshop 875202420](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)) 워크숍 폴더를 직접 고치면 자동 업데이트에 사라질 수 있습니다. Steam "게임 파일 무결성 검사"를 하면 본체 `Textures`·`TexturesHD`가 원래대로 돌아올 수 있습니다. 소가 물속에 서 있는 버그는 PoP 공식 알려진 문제로, 본체 `TexturesHD`를 비활성화하면 해결됩니다(로컬 PoP 3.9.4 Changelog). 참고로 2026-11-20 확인 시점에 게임 `Modules` 폴더에는 Native·Napoleonic Wars·Viking Conquest만 있고, INSTALL_LOG에 적힌 Custom·Immersive·Enhanced·Unified·Complete 사본은 없습니다. 실행 테스트 전에 위 단계로 다시 조립해야 합니다.

## 출처

A등급(모드 페이지, GitHub, 위키, 로컬 파일)

- 로컬: `E:\SteamLibrary\steamapps\workshop\content\48700\875202420\` (PoP 3.9.5 txt 헤더, `module.ini`, `_README_POP` Changelog)
- 로컬: `E:\SteamLibrary\steamapps\common\MountBlade Warband\` (`mb_warband.exe` PE 헤더, `rgl_log.txt`, `Modules\Native|Viking Conquest|Napoleonic Wars\module.ini`, VC `mbsrc.fx`·`mb.fx`, NW `mb_2a/2b.fxo`)
- 로컬: `reports\archive\INSTALL_LOG.md`(작성 당시 루트 `INSTALL_LOG.md`), `tools\wbmerge\*.py`, `tools\wbmerge\logs\merge_log.json`(2026-12-12부터 git 추적 제외, 로컬에만 있음)
- [Prophesy of Pendor 3.9.5 – Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)
- [The Complete Arsenal of Al-Aziz – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6315)
- [Immersive Pendor – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6794)
- [Immersive-Pendor-Beta README·CHANGELOG – GitHub](https://github.com/aroktherevenger/Immersive-Pendor-Beta)
- [Pendor Enhanced – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6594)
- [SlyCrackz/Pendor-Enhanced – GitHub](https://github.com/SlyCrackz/Pendor-Enhanced)
- [Improved troop trees – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6654)
- [Prophesy of Pendor Unofficial Patch – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6693)
- [Pendor Restored – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6857)
- [Pendor Rearmed – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6367)
- [Falkrun's Pendor ReVision – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6596)
- [Legions submod – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6715)
- [TrueLoot and CutEveryone – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6861)
- [Tweaks – Prophesy of Pendor Wiki](https://pop3.fandom.com/wiki/Tweaks)
- [Tweaking guide – Prophesy of Pendor Wiki](https://pop3.fandom.com/wiki/Tweaking_guide)
- [header_common.py – vornne/pw_module_system (GitHub)](https://github.com/vornne/pw_module_system/blob/HEAD/header_common.py)
- [process_operations.py – vornne/pw_module_system (GitHub)](https://github.com/vornne/pw_module_system/blob/HEAD/process_operations.py)
- [Swyter/openbrf-redux – GitHub](https://github.com/Swyter/openbrf-redux) ([iniData.cpp](https://github.com/Swyter/openbrf-redux/blob/HEAD/iniData.cpp), [brfMaterial.h](https://github.com/Swyter/openbrf-redux/blob/HEAD/brfMaterial.h))
- [cuellius/decomp – GitHub](https://github.com/cuellius/decomp) ([issue #2](https://github.com/cuellius/decomp/issues/2))
- [mateusbentes/decomp – GitHub](https://github.com/mateusbentes/decomp)
- [Vetrogor/wreck – GitHub](https://github.com/Vetrogor/wreck)
- [DenisPavlik/pop-helper-mac – GitHub](https://github.com/DenisPavlik/pop-helper-mac)
- [Scrubbed Module System – ModDB](https://www.moddb.com/games/mount-blade-warband/downloads/scrubbed-module-system)
- [Napoleonic Wars Source Code and Patch 1.006 – ModDB](https://www.moddb.com/games/mountblade-warband-napoleonic-wars/news/napoleonic-wars-version-source-code-and-patch-1006-released)

B·C등급(포럼·토론·검색 요약, "커뮤니티 의견" 또는 "원문 미확인")

- [Viking Conquest 공식 사이트 – Steam](https://store.steampowered.com/appofficialsite/321300) (라이선스 문구는 검색 요약)
- [VC RE 2.023 patch and module source – Steam 토론](https://steamcommunity.com/app/48700/discussions/0/365163686051506992/)
- [Module Source Download, license and rules – TaleWorlds 포럼](https://forums.taleworlds.com/index.php?threads/module-source-dowload-license-and-rules.349080/) (검색 요약)
- [VC, NW, WFaS and the question "Can I take some stuff…" – TaleWorlds 포럼](https://forums.taleworlds.com/index.php?threads/vc-nw-wfas-and-the-question-can-i-take-some-stuff-from-there-for-my-mod.434279/) (검색 요약)
- [Updated Modding Guidelines – TaleWorlds 포럼](https://forums.taleworlds.com/index.php/topic,374313.0.html) (검색 요약)
- [Napoleonic Wars Source Code – ModDB 다운로드](https://www.moddb.com/games/mountblade-warband-napoleonic-wars/downloads/napoleonic-wars-source-code) (라이선스 문구는 검색 요약)
- [Iron Europe → Between Empires 텍스처 이전 – TaleWorlds 포럼](https://forums.taleworlds.com/index.php?threads/need-help-with-correcting-textures-transferred-from-iron-europe-to-between-empires.447241/) (검색 요약)
- [All-in-One WSE2 – Steam 가이드](https://steamcommunity.com/sharedfiles/filedetails/?id=2682584826)
- [W.R.E.C.K. – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/5981) (검색 요약)
- [Morgh's Editor – Nexus Mods](https://www.nexusmods.com/mountandblade/mods/1798) (검색 요약)
- [Is there a way to combine mods? – Steam 토론](https://steamcommunity.com/app/48700/discussions/0/1696043263490844410/) (검색 요약)
- [PoP 3.9.5 Workshop 토론(TweakMB·Morgh's) – Steam](https://steamcommunity.com/workshop/filedetails/discussion/875202420/133258593397435848)
