# 수정 지시서 단위 파일 — BLD

Dec 12, 2026 · @claude

빌드 체인·전체 빌드·설치 스크립트·시험 묶음·저장소 문서 단위의 31건이다. 줄 번호는 2026-12-12 브랜치 `docs/final2-review`(머리 `d916325`)의 파일에서 다시 열어 적었다. 경로는 모두 저장소 뿌리(`E:\Toybox's\MBB Toybox`) 기준이다. 기준 빌드는 설치본 `build\er2`(체인 출력)와 G1a 산출물 `build\final2\base`(체인)·`build\final2\full`(전체 빌드)이다(`build\final2\er2`라는 폴더는 없다). 증거 스크립트와 출력은 `build\final2\g4\tmp_BLD\`에 있다(`counts.py`, `c10_demo.py`, `t01_demo.py`, `mk_layout.py`·`mk_layout2.py`, `src_funcs.py`, `t04_probe.py`, `inst_demo\`, `o1.out`·`o2.out`·`q2.out`). 이 스크립트들은 증거용이고 작업자는 고치지 않는다.

이 단위의 모든 항목에 공통인 것.

- **줄 번호는 수정 전 기준이다.** 앞 차례 단위(지시서 1의 X·CMP_MISC, 지시서 2·3의 앞 단위)와 앞 항목이 같은 파일을 고친 뒤에는 줄이 밀린다. 인용한 글로 찾는다.
- 게임에 나가는 글·화면·레코드를 바꾸는 항목이 없다. **이 단위의 1절은 생성 결과를 바꾸지 않는다.** 1절을 시작하기 전에 `py -I -X utf8 tools\wbmerge\chain.py "<절대 경로 새 폴더 A>"`로 기준 출력을 한 번 만들고(앞 단위 X·CMP_MISC까지 든 상태), 1절을 다 적용한 뒤 `chain.py "<절대 경로 새 폴더 B>" --compare "<A>\module"`을 돌려 `다른 txt 0`, `다른 ini·languages 0`, `출력에만 0`, `비교 폴더에만 0`을 확인한다(뒤 세 줄은 `BLD-C05`가 더한다).
- 세이브·번호 칸은 따로 적지 않은 한 `새 레코드 없음, 생성 결과 불변`이다.
- 주석·시험 이름에 이번 ID를 적을 때는 `2차 BLD-C01`처럼 `2차`를 붙인다. 1차 최종 검수(2026-12-04~05)의 같은 번호가 다른 뜻으로 이미 있다: `tools/build_complete.ps1:30`(`수정 지시서 5 BLD-C02`)·`:175`(`최종 검수 BLD-C01`), `tools/wbmerge/test_build_tools.py:3`·`:40`·`:59`, `tools/wbmerge/README.md:93`·`:94`, `docs/TROUBLESHOOTING.md:56`.
- `HANDOFF.md`·`docs/FEATURES.md`·`docs/TROUBLESHOOTING.md`는 항목이 줄과 바꿀 글을 적은 구절만 고친다(이 단위의 변경으로 틀리게 되는 구절, 이미 틀린 사실). 날짜, 설치본 이름, 시험 결과 기록, 남은 확인 목록은 검수 세션이 최종 갱신 때 맞춘다.
- `tools/wbmerge/test_build_tools.py`는 여러 항목이 절을 하나씩 더한다. 항목을 적용할 때 그 항목의 절(또는 단정)을 함께 넣고 그 자리에서 `py -I -X utf8 tools\wbmerge\test_build_tools.py < /dev/null`로 확인한다. 절 번호는 기존 `[1]`~`[3]` 뒤로 잇는다.
- `tools/wbmerge/runall.sh`에 시험 줄을 더하거나 빼는 항목은(다른 단위의 항목도) `EXPECT`(`BLD-C08`이 만든다)를 함께 고친다.

## 1. 코드

적용 순서대로 적었다. 같은 파일을 여러 항목이 고치는 곳은 항목 끝에 적었다.

### BLD-C01 (상) 전체 빌드가 `module_controls_template.ini`를 모듈로 옮기지 않는다
- 묶음: 코드
- 원장·시나리오: `BLD-L04`, 시나리오 없음(전체 빌드 산출물로 확인)
- 지금: `tools/build_complete.ps1:141~169` `Invoke-TxtPatch`는 생성기 출력에서 루트 `*.txt`(`:146`), `module.ini`(`:153~156`), `languages\` 아래(`:157~165`)만 `$Dst`로 옮긴다. 19단계(`:286`)의 생성기는 출력 루트에 `module_controls_template.ini`를 쓴다(`tools/wbmerge/rtc_patch.py:160` `CONTROLS`, `:1567`). 체인은 `.ini`를 옮긴다(`tools/wbmerge/chain.py:45`).
- 증거: `py -I -X utf8 build\final2\g4\tmp_BLD\counts.py` → `step 19_rtc extra ['module_controls_template.ini']`(9~23단계에서 txt·`module.ini`·`languages` 밖의 루트 출력은 이것 하나. 나머지 `extra`는 `Resource`·`Textures`와 10b의 로그 json), `base only ['module_controls_template.ini']`, `common diff [] common 213`(체인과 전체 빌드의 txt·ini·`languages` 213개는 해시가 같고 이 파일만 전체 빌드에 없다).
- 바라는 동작: 전체 빌드로 만든 모듈에 `module_controls_template.ini`가 있고 체인 출력의 것과 같다(조작 설정의 전장 지휘 19줄에 기본 키가 나온다).
- 방법: `Invoke-TxtPatch`의 `module.ini` 블록(`:152~156`) 바로 뒤에, 출력 루트의 `*.ini` 가운데 이름이 `module.ini`가 아닌 것을 대상에 없거나 해시가 다르면 복사하고 `$n++`, `"  $name 반영: <이름>"`을 찍는 블록을 더한다. 19단계 뒤에 파일 하나를 이름으로 복사하는 길도 있으나, 체인의 `overlay_files`(txt·ini·`languages`)와 범위를 같게 두어야 두 경로가 다시 어긋나지 않으므로 함수 쪽을 고친다.
- 미치는 곳: 함께 고칠 곳 — `tools/wbmerge/test_build_tools.py`(시험 추가, 아래), `HANDOFF.md:79`의 구절 '생성기가 쓴 txt·`languages`·`module.ini`만 복사'를 '생성기가 쓴 txt·`languages`·`module.ini`와 루트의 다른 ini(`module_controls_template.ini`)를 복사'로. 건드리지 말 곳 — 8b·10b·16b·18단계의 이름 지정 복사(`:176`, `:200~211`, `:263~264`, `:279`), 설치 스크립트(체인 출력만 본다).
- 통과 조건: `test_build_tools.py`에 새 절 `복사 목록(2차 BLD-C01)`을 더한다. 기존 도우미 `pwsh(...)`와 환경 변수 `BLD_PS1`(`:38`)을 쓰는 방식으로, PowerShell 구문 트리(`[System.Management.Automation.Language.Parser]::ParseFile`)에서 이름이 `Invoke-TxtPatch`인 함수 정의의 글만 뽑아 임시 폴더에서 정의하고, `Invoke-PyTool`을 '인자 배열에 값이 셋 이상이면 셋째 값(출력 폴더)에 `a.txt`·`module_controls_template.ini`·`languages\en\x.csv`를 쓰고, 둘뿐이면(끝의 `validate.py` 호출) 아무것도 하지 않는' 가짜 함수로, `Need`를 스크립트의 것과 같게(`:38`, 조건이 거짓이면 throw), `$buildRoot`·`$Dst`·`$toolDir`를 임시 폴더 아래 경로로 두고(`$Dst`에는 빈 `module.ini`를 미리 둔다) 불러 `$Dst`에 세 파일이 모두 생겼는지 본다. 지금 코드에서는 ini가 없어 실패한다. 덧붙여 전체 빌드를 한 번 돌린 산출물에서 `Test-Path "<Dst>\module_controls_template.ini"`가 참이고 해시가 체인 출력 `19_rtc`의 것과 같다(G1a 산출물 `build\final2\full`에서는 거짓).
- 게임 확인: 없음(설치는 체인 출력으로 하므로 설치본은 달라지지 않는다).
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.
- 같은 파일: `build_complete.ps1` — `BLD-C07`(1절), `BLD-D06`·`BLD-D09`(3절, 주석). 이 항목을 먼저.

### BLD-C07 (하) 전체 빌드가 `-Dst`와 무관하게 공용 중간 폴더를 지우고 다시 쓴다
- 묶음: 코드
- 원장·시나리오: `BLD-L03`, `BLD-L06`, 시나리오 없음
- 지금: `tools/build_complete.ps1:53~54`(`build\src`), `:76`(`build\I`·`U`, `Stage-Base`), `:101~102`(`build\txt`), `:142~143`(`build\<단계>_build`)이 `$Dst`와 상관없이 지우고 다시 쓴다. `build\txt`는 체인 입력이다(`tools/wbmerge/chain.py:72`). `build\pctf_build`·`features_build`·`tweaks_build`는 인자 없는 시험의 기본 입력이다(`test_port_features.py:30`, `test_ptw_tweaks.py:32`, `test_uis.py:33`). 스크립트 머리 주석(`:1~27`)에 이 사실이 없다.
- 증거: 위 줄의 코드. `build_complete.ps1`·`tools/wbmerge/README.md`에서 `공용 중간 폴더` 검색 결과 0건.
- 바라는 동작: 전체 빌드를 돌리는 사람이 시작 줄에서 '어느 폴더가 다시 쓰이는지, 겹쳐 돌리면 안 된다는 것'을 본다.
- 방법: 구조는 바꾸지 않는다(`BLD-T03`으로 시험의 기본 입력이 없어지면 남는 영향은 체인 입력 `build\txt`와 두 벌 겹쳐 돌리기뿐이라, 중간 폴더 자리를 옮기는 변경은 얻는 것보다 위험이 크다). (1) 머리 주석 `:5` 줄 뒤에 한 줄: `공용 중간 폴더 build\src·I·U·txt와 build\*_build를 -Dst와 무관하게 지우고 다시 쓴다. build\txt는 체인(chain.py) 입력이다. 두 벌을 겹쳐 돌리지 않는다.` (2) `:49`의 첫 `Need` 앞(막는 줄 `:31` 뒤)에 같은 내용을 `Write-Output` 한 줄로 찍는다(글은 `공용 중간 폴더`로 시작). (3) `tools/wbmerge/README.md` '알려진 한계' 절(`:91~95`)에 같은 내용 한 항목.
- 미치는 곳: `tools/wbmerge/test_build_tools.py:46`의 '첫 작업 줄' 정규식은 `Need|Step|Copy-Tree|Invoke-PyTool|New-Item|Remove-Item|robocopy|&`만 보므로 `Write-Output`을 `:49` 앞에 두어도 막는 줄 검사에 걸리지 않는다.
- 통과 조건: `test_build_tools.py`에 단정 추가 — 스크립트에 `공용 중간 폴더`가 든 `Write-Output` 줄이 막는 줄 뒤·첫 `Need` 앞에 있다. 지금은 거짓. `grep -c "공용 중간 폴더" tools/wbmerge/README.md`가 1 이상(지금 0).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.

### BLD-X01 (하) 하는 일 없는 `--update-layout` 인자 (`RTC-X01` 합침)
- 묶음: 코드
- 원장·시나리오: `BLD-L03`, 없음
- 지금: `tools/wbmerge/dfes_patch.py:165`, `rtc_patch.py:1600`, `dpl_patch.py:253`, `sai_patch.py:720`, `nfr_patch.py:250`이 `--update-layout`을 `(build_complete.ps1 호환, 하는 일 없음)`으로 받는다. `tools/build_complete.ps1:278`·`:286`·`:293`·`:303`·`:310`은 이 다섯 단계에 그 인자를 주지 않고, 체인(`chain.py:84`)도 주지 않는다.
- 증거: `git grep -n -F -e "--update-layout" -- tools` 결과에서 이 다섯 줄 말고 그 인자를 이 다섯 생성기에 넘기는 곳이 없다(시험 파일 포함).
- 바라는 동작: 다섯 생성기에 `--update-layout`을 주면 '모르는 인자' 오류로 끝난다(있는 척하지 않는다).
- 방법: **다섯 생성기 모두 이 항목이 지운다.** 전장 지휘 단위의 `RTC-X01`(같은 인자를 `rtc_patch.py`에서 지우는 지적)은 이 항목에 합쳤으므로 RTC 단위는 그 줄을 다시 다루지 않는다. 각 파일에서 `하는 일 없음`이 든 `add_argument` 줄 하나를 지운다. 지우기 전에 그 파일에서 `update_layout`을 검색해 다른 줄이 읽지 않는지 확인한다(지금 다섯 파일 모두 그 한 줄뿐).
- 미치는 곳: 건드리지 말 곳 — `port_features.py:876`, `ptw_tweaks.py:721`, `qualis_stack.py:482`, `oso_patch.py:590`, `omcs_patch.py:243`(실제로 쓰는 인자).
- 통과 조건: `git grep -c "하는 일 없음" -- tools/wbmerge`가 0줄(지금 다섯 파일에 한 건씩). 단위 시험 `test_dfes.py`·`test_rtc.py`·`test_dpl.py`·`test_sai.py`·`test_nfr.py`를 묶음과 같은 인자로 돌려 통과.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.
- 같은 파일: `rtc_patch.py` — `BLD-C09`.

### BLD-C02 (중) 변수 배치가 추적 파일과 달라도 네 생성기가 성공으로 끝나고 체인은 그 경고를 버린다
- 묶음: 코드
- 원장·시나리오: `BLD-L01`, `BLD-L03`, 없음
- 지금: 결과 배치가 `*_layout.json`과 다르고 저장하지 않았을 때 `tools/wbmerge/ptw_tweaks.py:734~742`, `qualis_stack.py:491~497`, `oso_patch.py:602~609`, `omcs_patch.py:256~260`은 `주의`(OMCS는 `변수 배치 파일과 다름`) 한 줄만 찍고 종료 코드 0이다. 10단계 `port_features.py:890~907`만 실패로 끝난다. 체인은 `--update-layout` 없이 부르고(`chain.py:84`) 성공한 단계의 표준 출력을 버린다(`:30~34` `py`가 돌려준 글을 `:82`·`:84`에서 쓰지 않음). 전체 빌드는 이 넷에 `--update-layout`을 준다(`build_complete.ps1:221`·`:252`·`:259`·`:271`). 순서가 바뀌거나 줄어든 배치는 지금도 `build()`가 멈춘다(`oso_patch.py:135`, `qualis_stack.py:307~308`, `omcs_patch.py:117~118`. 실행 확인: 앞 두 변수 순서를 바꾼 사본으로 `중단: 배치 파일의 변수 순서가 생성기와 다르다(세이브 호환)`, 종료 코드 1). 그래서 조용히 지나가는 경우는 '새 변수가 끝에 늘었는데 저장하지 않은 것'과 '배치 파일이 없는 것'이다. 이때 이번 빌드의 변수 번호는 바르지만 새 변수의 순서가 고정 목록에 남지 않는다.
- 증거: 끝 변수 하나를 뺀 배치 사본으로 생성기 하나씩을 임시 폴더에 돌렸다. `py -I -X utf8 tools\wbmerge\oso_patch.py build\er2\base15 <tmp>\o_o2 --layout <tmp>\short_oso_layout.json` → 종료 코드 0, `  주의: 배치 고정 목록과 다름(--update-layout으로 저장). 세이브 호환을 위해 목록을 커밋할 것`(`tmp_BLD\o2.out`). 같은 방법의 `qualis_stack.py build\er2\base14 … short_qualis_layout.json`도 종료 코드 0과 같은 줄(`q2.out`).
- 바라는 동작: 새 변수를 더하고 배치 파일을 저장·커밋하지 않은 채로는 체인도 전체 빌드도 성공으로 끝나지 않는다(무엇을 하면 되는지 한 줄로 알려 준다). 성공한 단계가 찍은 `주의`·`경고` 줄은 체인 화면에 보인다.
- 방법:
  - (1) 네 생성기의 `main`을 `port_features.py:890~907`과 같은 규칙으로: 결과 배치가 파일과 다를 때 `--update-layout`이 있고 '끝에만 늘어난 것'이면 저장하고 계속, 그 밖(인자 없음, 또는 끝에만 늘어난 것이 아님)에는 `SystemExit('중단: 결과가 배치 고정 목록(<경로>)과 다름. 새 변수가 끝에 더해진 것이면 이 생성기를 --update-layout으로 한 번 돌려 저장하고 목록을 커밋할 것')`. '끝에만 늘어난 것'의 식은 Tweaks는 지금의 `grown`(`ptw_tweaks.py:735~736`) 그대로, OSO도 지금의 `grown`(`oso_patch.py:603`) 그대로, 보석 주머니와 OMCS는 OSO와 같은 식(배치 파일이 없거나, `base`가 같고 옛 `vars`가 새 `vars`의 앞부분)을 새로 둔다. Tweaks의 항등 갈래(`log['identity']`)는 지금처럼 검사하지 않는다.
  - (2) `omcs_patch.py:243`에 `--layout`(기본 `DEF_LAYOUT`)을 더해 `:245~246`의 읽기와 `:258`의 쓰기가 그 경로를 쓰게 한다(시험이 사본으로 돌릴 수 있게. 지금은 추적 파일에만 쓴다).
  - (3) `chain.py`: `py()`가 돌려준 글에서 앞 공백을 뺀 줄 머리가 `주의`·`경고`인 줄을 단계 이름과 함께 찍는다(`:82`·`:84`). 적용 뒤 체인을 한 번 돌려, 배치가 맞는 지금 상태에서 이 줄이 하나도 나오지 않는지 본다. 나오는 줄이 있으면 그 글을 보고서에 그대로 적는다(지우거나 숨기지 않는다).
- 미치는 곳: 함께 고칠 곳 — 시험 넷(아래), `tools/wbmerge/README.md:33`(`chain.py` 행 끝에 한 구절: '배치가 달라 멈추면 그 생성기를 `<체인 출력>\base<앞 단계>`를 입력으로 `--update-layout`과 함께 한 번 돌린다'. 이 행의 시간·단계 범위 표기는 3절 `BLD-D07`이 고치므로 건드리지 않는다), `:48`(OMCS 행의 인자 설명에 `[--layout <omcs_layout.json>]`). 건드리지 말 곳 — 각 `build()` 안의 배치 검사, `*_layout.json`, `port_features.py`, `docs/TROUBLESHOOTING.md:57`(1차의 PF-C08 기록).
- 통과 조건: 네 시험에 `test_port_features.py:685~696`(PF-C08)과 같은 꼴의 단정을 더한다 — 생성기를 하위 프로세스로 (가) 지금 배치(`--layout <추적 파일>`)로 돌리면 종료 0이고 출력에 `다름`이 없다, (나) **끝 변수 하나를 뺀 사본**으로 `--update-layout` 없이 돌리면 종료 코드가 0이 아니고 사본이 그대로다, (다) 같은 사본에 `--update-layout`을 주면 종료 0이고 사본이 추적 파일과 같아진다. 넣을 곳과 사본 만드는 법:
  - `test_oso.py`(입력 = 그 시험의 `SRC`, 사본은 `oso_layout.json`의 `vars`에서 끝 하나를 뺀 것), `test_qualis_stack.py`(`qualis_layout.json`의 `vars` 끝 하나), `test_omcs.py`(`omcs_layout.json`의 `vars` 끝 하나. `--layout`은 (2)가 더한 인자).
  - `test_ptw_tweaks.py`: **`tweaks_layout.json`의 `pad_vars`에서 끝 하나를 뺀 것.** `vars`를 빼면 안 된다: 생성기가 빠진 변수를 `vars`가 아니라 `pad_vars` 끝에 다시 넣어(`ptw_tweaks.py:375~376`) (다)의 사본이 `vars` 79·`pad_vars` 23이 되고 추적 파일(80·22)과 달라진다. 실행 확인(`tmp_BLD\mk_layout2.py`의 사본, 입력 `build\er2\10_features`, `--update-layout`): `vars` 끝을 뺀 사본 → 저장된 사본 ≠ 추적 파일, `pad_vars` 끝을 뺀 사본 → 저장된 사본 = 추적 파일. OSO·보석 주머니는 `vars` 끝을 뺀 사본으로 같음을 확인했다. OMCS는 `--layout` 인자가 아직 없어 돌려 보지 못했다(코드상 `omcs_patch.py:117`이 앞부분 일치만 보고 `r['layout']`에 생성기의 전체 목록을 담는다).
  - (나)는 지금 코드에서 종료 0이라 실패한다.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변. 추적 배치 파일은 바뀌지 않아야 한다(`git status --short tools/wbmerge`로 확인).
- 같은 파일: `chain.py` — 이 항목 → `BLD-C09` → `BLD-C06` → `BLD-C05` → `BLD-T05` 순으로 이어 고친다.

### BLD-C10 (중) 14단계 FIX-4가 표식을 먼저 쓰고, 다시 돌릴 때 스크립트 쪽을 보지 않는다
- 묶음: 코드
- 원장·시나리오: 없음(교차 검토 `CD-01`에서 받은 지적), 없음
- 지금: `tools/wbmerge/latefix.py:130`이 `variables.txt`에 표식 `pf_var_layout_v2`를 쓴 뒤 `:136~140`에서 `scripts.txt`를 고친다. `:138`·`:139`의 `_script_ops`(`:96~101`)가 멈추면 표식만 남는다. 다시 돌리면 `:114~115`가 표식만 보고 `FIX-4 이미 적용됨`으로 돌아간다(`wse_savegame_loaded` 머리의 값 옮기기 블록과 `game_start` 끝의 표식 대입이 없는 출력). 체인과 전체 빌드는 멈추면 거기서 끝나므로 지금 경로에서는 반쯤 된 폴더가 다음 입력이 되지 않는다(손으로 다시 돌릴 때의 위험).
- 증거: `py -I -X utf8 build\final2\g4\tmp_BLD\c10_demo.py`(`build\er2\12_uis`의 txt 사본에 `_script_ops`만 멈추게 바꿔 `fix_var_layout`을 부른 뒤 원래 함수로 다시 부름) → `1차 뒤 표식 있음: True / scripts.txt 그대로: True`, `2차: ['FIX-4 이미 적용됨'] / scripts.txt 그대로(이전 블록 없음): True`.
- 바라는 동작: FIX-4의 계산이 중간에 멈추면 어느 파일도 바뀌지 않는다. 파일을 쓰는 도중에 멈춰 둘 중 하나만 바뀐 폴더를 다시 돌리면, 어느 쪽이 빠졌든 까닭을 적은 오류로 멈춘다(블록을 두 번 넣거나 `이미 적용됨`으로 지나가지 않는다).
- 방법: `fix_var_layout`에서 (1) 두 스크립트의 새 줄 계산(`:136~139`)을 `variables.txt` 쓰기(`:130`) 앞으로 옮겨, 계산이 모두 끝난 뒤에 `scripts.txt` → `variables.txt` 순으로 쓴다. (2) `:114~115`의 `이미 적용됨` 갈래에서 `scripts.txt`를 읽어 `wse_savegame_loaded`의 첫 두 연산이 `try_begin`, `eq <표식 변수> 0`이고 `game_start`의 마지막 연산이 `assign <표식 변수> 1`인지 본다(표식 변수의 번호는 `names.index(MARKER)`, 연산 읽기는 `_script_ops`). 아니면 `SystemExit('FIX-4: 표식은 있는데 scripts.txt에 이전 블록이 없다(앞 실행이 중간에 멈췄다). 14단계 앞의 txt로 다시 만들 것')`. (3) 반대쪽(표식이 없는데 `scripts.txt`에는 블록이 있음 — 첫 쓰기만 되고 멈춘 폴더)도 막는다: 표식이 없는 갈래에서 새 줄을 계산하기 전에 `wse_savegame_loaded`의 첫 두 연산이 `try_begin`, `eq <변수 번호 MARKER_INDEX> 0`이면 `SystemExit('FIX-4: scripts.txt에 이전 블록이 있는데 표식이 없다(앞 실행이 중간에 멈췄다). 14단계 앞의 txt로 다시 만들 것')`. 두 파일을 한꺼번에 바꾸는 되돌리기 장치는 만들지 않는다.
- 미치는 곳: 함께 고칠 곳 — `tools/wbmerge/test_latefix.py`(아래). 건드리지 말 곳 — `MARKER_INDEX`(1774)와 표식 번호 검사(`:110~113`), 옮기기 연산의 내용(`:124~135`), FIX-3.
- 통과 조건: `test_latefix.py`(`import latefix as LF` `:18`, 도우미 `run(d)` `:42`가 (멈춘 까닭 또는 None, 출력)을 돌려준다)에 세 단정 추가. 모두 입력의 새 사본(이 시험의 `copy`)에서 한다. (가) `LF._script_ops`를 `SystemExit`을 내는 함수로 바꿔 `run`을 부르면 멈추고 `variables.txt`·`scripts.txt`가 처음과 바이트까지 같다. 끝나면 `LF._script_ops`를 원래 함수로 되돌린다(`try`·`finally`). 지금은 `variables.txt`에 표식이 붙어 실패. (나) 정상으로 한 번 돌린 사본의 `scripts.txt`만 처음 것으로 되돌리고 다시 돌리면 `표식은 있는데`가 든 까닭으로 멈춘다(지금은 `이미 적용됨`). (다) 정상으로 한 번 돌린 사본의 `variables.txt`만 처음 것으로 되돌리고 다시 돌리면 `이전 블록이 있는데`가 든 까닭으로 멈추고 `scripts.txt`가 바뀌지 않는다(지금은 블록이 한 번 더 들어간다). 기존 단정(`:81~97`, 두 번째 실행이 결과를 바꾸지 않음)은 그대로 통과해야 한다.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음. 표식 번호 1774와 옮기기 연산이 그대로라 생성 결과 불변.

### BLD-C09 (하) 체인이 설치본의 `module_controls_template.ini`를 입력으로 받는다 (`RTC-C07`·`X-C07` 합침)
- 묶음: 코드
- 원장·시나리오: `BLD-L01`, `BLD-L04`, `RTC-L12`, `RTC-L13`, 시나리오 `BLD-G01`(끝남)
- 지금: `tools/wbmerge/chain.py:68`이 게임 모듈 폴더의 루트 `*.txt`·`*.ini`와 `languages\`의 txt·ini·csv를 첫 상태로 받는다(`:37~47`). 주석(`:4`, `:68`)은 `module.ini·languages`만 적는다. txt는 `:69~71`에서 지우고, `module.ini`와 `languages\en` 17개는 오버레이(`:72`)가 덮고, `ko`는 `:73`에서 지웠다가 13단계에서 다시 만든다. 그래서 결과에 남는 설치본 유래 파일은 `module_controls_template.ini`와 다른 언어 폴더(`cns`·`cnt`·`cz`·`de`·`es`·`fr`·`hu`·`pl`·`ru`·`tr`)뿐이다(`X-C07`이 걱정한 '설치본의 줄이 남는다'는 `module.ini`·`en`·`ko`에는 해당하지 않는다). 19단계는 입력의 그 파일이 자기 출력의 세 판(지금 키 수, 옛 12·18개 = `rtc_patch.py:1201` `OLD_KEYS`) 가운데 하나와 바이트까지 같을 때만 받고 아니면 `입력에 module_controls_template.ini가 이미 있다(모드용 게임 키를 다른 데서 쓴다)`로 멈춘다(`:1325~1329`). 세 판은 모두 **지금** `CUSTOM`의 기본 키로 다시 만든 것이라(`:1326~1328`), 기본 키를 하나 바꾸거나 키 수를 바꾸고 `OLD_KEYS`를 안 고치면 '지금 설치본을 입력으로 받는 다음 체인'이 그 엉뚱한 문구로 멈춘다(`RTC-C07`). `ui.csv` 끝 줄 떼기(`:1205~1216`)는 체인에서는 닿지 않는다: 19단계 입력 `base18\languages\en\ui.csv`에 `ui_custom_key_` 줄이 0건이다(오버레이가 덮은 것).
- 증거: `counts.py` → `game root ini ['module.ini', 'module_controls_template.ini']`, `game lang dirs [… 12개]`. `build\pandol_overlay\files\languages\en`과 게임 `languages\en`의 csv 17개 이름이 같다(게임 쪽에만 `ui.csv.bak`). `grep -c ui_custom_key_ build\er2\base18\languages\en\ui.csv` = 0, `build\er2\module\languages\en\ui.csv` = 19. 게임 확인 `BLD-G01`(`docs/final2/work/G2_OBS.md:168`): 조작 설정에서 키를 바꿔도 게임 모듈 폴더에 `module_controls.ini`는 생기지 않는다(바뀐 값은 문서 폴더에 쓰인다) → '게임 폴더에 그 파일이 생겨 체인이 멈춘다'는 걱정은 해당 없음.
- 바라는 동작: 전장 지휘의 기본 키나 키 수를 바꾼 뒤 체인을 돌려도 설치본 때문에 멈추지 않는다. 체인의 결과는 설치본의 `module_controls_template.ini` 내용과 무관하다.
- 방법: (1) `chain.py`: 첫 상태에서 `module_controls*.ini`를 받지 않는다. `:69~71`의 '받은 것 가운데 지우기'를 모듈 함수 `drop_installed(M)`(루트의 `*.txt`와, 이름이 `module_controls`로 시작하고 `.ini`로 끝나는 파일을 지움)으로 빼고 `:68` 뒤에서 부른다(시험이 임시 폴더로 부를 수 있게). `module.ini`를 받는 것은 그대로 둔다(오버레이에 `module.ini`가 없는 경우의 동작을 바꾸지 않는다). 주석 `:4`·`:68`을 '받는 것: `module.ini`와 `languages`(en은 오버레이가 덮고 ko는 13단계가 다시 만든다. 남는 것은 다른 언어 폴더). `module_controls*.ini`는 받지 않는다(19단계가 새로 쓴다)'로 고친다. (2) `rtc_patch.py:1325` 주석과 `:1329` 문구: `module_controls.ini`는 지금 문구 그대로, `module_controls_template.ini`가 세 판과 다를 때는 `입력에 module_controls_template.ini가 있는데 이 단계가 만드는 판(키 N개, 옛 12·18개)과 다르다. 입력 폴더에서 그 파일을 빼고 다시 돌릴 것`으로 가른다(N은 지금 키 수). 받아들이는 동작과 `OLD_KEYS`는 그대로 둔다(`test_rtc.py:1680~1701`이 단정한다. 문구는 `:1701`이 `module_controls_template.ini` 글자만 본다).
- 미치는 곳: 함께 고칠 곳 — `HANDOFF.md:235`의 항목 글을 '`chain.py`는 게임 모듈 폴더의 `module.ini`·`languages`를 첫 상태로 받는다(en은 오버레이가 덮고 ko는 13단계가 다시 만든다). `module_controls*.ini`는 받지 않고 19단계가 새로 쓴다. 전체 빌드가 아닌 길로 설치본 폴더를 19단계 입력으로 줄 때만 `rtc_patch`가 앞서 설치한 자기 출력(`module_controls_template.ini`·`ui.csv` 끝 줄)을 받아들인다. 그런 파일을 손으로 바꾸면 그 입력으로는 거부한다.'로 고친다. `tools/wbmerge/README.md:50`의 '(앞서 설치한 이 단계의 출력은 받아들임)'은 그대로 사실. 건드리지 말 곳 — `rtc_patch.py:1205~1216`(`ui.csv` 줄 떼기)와 `test_rtc.py:1707~`, `CUSTOM`.
- 통과 조건: `test_build_tools.py`에 새 절 `chain.py(2차 BLD)`를 만든다(이 항목이 만들고 `BLD-C06`·`BLD-C05`·`BLD-T04`가 단정을 잇는다). 시험 파일은 `tools/wbmerge`에 있으므로 `import chain`으로 불러온다(불러오기만으로는 아무것도 돌지 않는다. 체인 실행은 `__main__`에서만). 단정 — 임시 폴더에 `a.txt`·`module.ini`·`module_controls_template.ini`·`module_controls.ini`·`languages\en\x.csv`를 두고 `chain.drop_installed`를 부르면 `module.ini`와 `languages\en\x.csv`만 남는다(지금은 그 함수가 없어 실패). 체인을 한 번 돌려 `<출력>\module\module_controls_template.ini`가 공통 절차의 기준 출력 `<A>\module`의 것과 바이트까지 같다(19단계가 새로 쓴 것). 이 바이트 견줌은 이 항목을 작업할 때 한 번 하는 확인이고 시험 파일에는 넣지 않는다(지시서 2의 `V012`·`V019`가 그 파일의 칸 수와 이름을 바꾸므로 굳은 단정으로 두면 그때 거짓이 된다).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.
- 같은 파일: `chain.py`(`BLD-C02` 뒤), `rtc_patch.py`(`BLD-X01` 뒤).

### BLD-C06 (하) 체인과 전체 빌드의 세 군데 차이
- 묶음: 코드
- 원장·시나리오: `BLD-L01`, 없음
- 지금: (1) 전체 빌드는 단계마다 `validate.py`를 돌리고(`tools/build_complete.ps1:168`, `:213`, `:245`) 체인은 한 번도 돌리지 않는다(`tools/wbmerge/chain.py` 전체에 `validate` 글자 없음). (2) 전체 빌드만 10·11·15·16·17단계에 `--update-layout`을 준다(`:189`·`:221`·`:252`·`:259`·`:271`). (3) 13단계: 체인은 `languages\en` 폴더를 통째로(`chain.py:81` `copytree`), 전체 빌드는 `*.csv`만(`build_complete.ps1:239`) `ko`로 옮긴다. 지금 결과는 같다.
- 증거: `grep -c validate tools/wbmerge/chain.py` = 0. `counts.py`의 `common diff [] common 213`. 지금 설치본에서 `py -I -X utf8 tools\wbmerge\validate.py build\er2\module`은 종료 0, 1초.
- 바라는 동작: 체인만 돌리는 보통의 작업 경로에서도 끝 모듈이 정적 검증을 거친다. 13단계가 두 경로에서 같은 범위를 옮긴다.
- 방법: (1) `chain.py`에서 연결 폴더를 푼 뒤(`:92~93` 다음), `module.ini` 자원 줄 알림(`:94~98`) 앞에 `py('wbmerge/validate.py', M)`을 한 번 부르고 `  validate 통과`를 찍는다(실패하면 `py`가 멈춘다). 단계마다 돌리지 않는 까닭: 어느 단계가 깼는지는 단계 시험과 전체 빌드가 가르고, 체인은 약 1초만 늘린다. (2)는 코드를 바꾸지 않고 문서에 적는다. (3) `chain.py:81`을 '`ko` 폴더를 만들고 `en`의 `*.csv`만 복사'로 바꾼다.
- 미치는 곳: 함께 고칠 곳 — `tools/wbmerge/README.md:33`(`chain.py` 행에 두 구절: '끝에서 `validate.py`를 한 번 돌린다', '전체 빌드와 다른 점: 단계마다 검증하지 않고 `--update-layout`을 주지 않는다'. 시간·단계 범위 표기는 건드리지 않는다), `chain.py:1~9` 머리말에 같은 두 구절(`:1`의 시간·단계 범위 표기는 건드리지 않는다). 이 항목으로 `BLD-T04`의 한 부분(보통의 경로에서 20·21·23단계 출력에 `validate.py`가 돌지 않음)이 함께 풀린다.
- 통과 조건: `test_build_tools.py`의 절 `chain.py(2차 BLD)`에 단정 — `chain.py` 글에서 `validate.py` 호출 줄이 `drop_links` 호출 줄 뒤에 있다, `copytree`가 든 줄이 없다. 지금 둘 다 거짓. 체인을 돌린 화면에 `validate 통과`가 있다.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.

### BLD-C05 (하) 체인의 `--compare`가 루트 txt만, 한쪽만 본다
- 묶음: 코드
- 원장·시나리오: `BLD-L01`, 없음
- 지금: `tools/wbmerge/chain.py:99~101`은 출력 `module`의 루트 `*.txt`만 견주고 `다른 txt N [...]`을 찍는다. `languages\*.csv`와 루트 ini의 차이는 잡히지 않고, 비교 폴더에만 있는 파일도 보지 않는다(교차 검토 `CA-06`). 비교 폴더에 같은 이름 파일이 없으면 모든 단계를 끝낸 뒤 `open()`의 `FileNotFoundError`로 끝난다.
- 증거: `:100` `bad = [f for f in sorted(os.listdir(M)) if f.endswith('.txt') and open(os.path.join(M, f), 'rb').read() != open(os.path.join(a.compare, f), 'rb').read()]`.
- 바라는 동작: 비교 결과가 설치 스크립트가 옮기는 범위(txt·ini·`languages`, `module.ini` 제외) 전체에 대해 '다른 파일', '출력에만 있는 파일', '비교 폴더에만 있는 파일'로 나온다. 없는 파일 때문에 예외로 끝나지 않는다.
- 방법: 비교를 모듈 함수 `compare_dirs(a, b)`로 뺀다. 두 폴더에서 `overlay_files`와 같은 범위(루트의 `.txt`·`.ini`, `languages\` 아래의 `.txt`·`.ini`·`.csv`)의 상대 경로를 모으고 루트의 `module.ini`는 뺀다(체인 출력의 `module.ini`는 설치용이 아니다). 돌려주는 것: (내용이 다른 것, a에만, b에만) 세 정렬 목록. `main`은 `다른 txt N [...]` 줄을 지금 꼴 그대로 먼저 찍고(루트 txt만. 문서와 손에 익은 확인 줄), 이어 `다른 ini·languages N [...]`, `출력에만 N [...]`, `비교 폴더에만 N [...]`을 찍는다. 종료 코드는 지금처럼 바꾸지 않는다. `--compare`를 준 폴더가 없으면 단계를 시작하기 전에 `SystemExit('비교 폴더 없음: <경로>')`.
- 미치는 곳: 함께 고칠 곳 — `chain.py:1~3` 머리말의 `--compare <txt 폴더>`를 `--compare <모듈 폴더>`로(시간·단계 범위 표기는 건드리지 않는다), `tools/wbmerge/README.md:33`의 `[--compare <txt 폴더>]`를 `[--compare <모듈 폴더>]`로 고치고 '루트 txt·ini와 `languages`를 견줘 다른 파일·한쪽에만 있는 파일을 찍는다' 한 구절. 건드리지 말 곳 — `:94~98`의 자원 줄 알림.
- 통과 조건: `test_build_tools.py`의 절 `chain.py(2차 BLD)`에 단정 — 임시 폴더 둘(`a`: `x.txt`·`languages\en\y.csv`·`only_a.ini`·`module.ini`, `b`: 같은 `x.txt`·내용이 다른 `languages\en\y.csv`·`only_b.txt`·내용이 다른 `module.ini`)로 `chain.compare_dirs(a, b)`를 부르면 (`languages\en\y.csv`), (`only_a.ini`), (`only_b.txt`)가 나온다(경로 구분자는 `os.sep`). 지금은 함수가 없어 실패.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.

### BLD-T05 (하) 묶음의 두 곳이 시험 대상 빌드를 보지 않는다
- 묶음: 코드
- 원장·시나리오: `BLD-L02`, 없음
- 지금: (1) `tools/pctf/test_tree_cfg.py:23` `m = T.Module()`은 인자 없이 `tools/pctf/tree_cfg.py:28` `MODULE`(게임에 설치된 모듈)을 읽는다(`:44`). 묶음도 인자를 주지 않는다(`tools/wbmerge/runall.sh:12`). 설치 전 빌드의 변경을 보지 못하고 설치본이 없으면 실패한다. (2) 11·12·14단계 시험은 쌓인 상태가 아니라 앞 단계의 출력 폴더를 받는다: `runall.sh:12` `test_ptw_tweaks.py "$B/10_features"`, `test_uis.py "$B/11_tweaks"`, `:15` `test_latefix.py "$B/12_uis"`. `10_features`의 `skins.txt`는 10b단계 앞의 것이고 그 폴더에는 `module.ini`가 없다.
- 증거: 위 줄. `sha256sum build/er2/10_features/skins.txt build/er2/10b_hair/skins.txt` → `d972f5b4bddd…` ≠ `3fd9a7125bd3…`, `build\er2\10_features\module.ini` 없음. `Module`이 읽는 것은 모듈 폴더의 txt와 `languages\en`의 csv뿐이다(`tree_cfg.py:62`·`:72`·`:82`·`:107`·`:112`)라 체인 출력 `module`로 돌 수 있다.
- 바라는 동작: 전체 묶음의 모든 시험이 인자로 받은 체인 출력만 본다(게임 폴더를 읽지 않는다). 11·12·14단계 시험의 입력이 실제 그 단계의 입력과 같다.
- 방법:
  - (1) `test_tree_cfg.py`가 모듈 폴더를 첫 인자로 받는다. `:23` 앞에 `if len(sys.argv) < 2: raise SystemExit('사용: py -I -X utf8 tools/pctf/test_tree_cfg.py <모듈 폴더(체인 출력의 module)>')`를 두고 `:23`을 `m = T.Module(sys.argv[1])`로 바꾼다(이 파일은 최상위에서 바로 도는 스크립트이고 다른 파일이 불러오지 않는다). `:3` 머리말의 '(설치 모듈을 읽는다)'를 '<모듈 폴더(체인 출력의 module)>'로. `tree_cfg.py`의 `MODULE` 기본값은 그대로 둔다(도구 `tree_cfg.py`·`tree_audit.py:143`·`trees/build_phoenix12.py:285`는 설치본을 읽는 것이 맞다). `runall.sh:12`는 `test_tree_cfg.py "$B/module"`.
  - (2) `chain.py:26` `BASES`에 `'10b_hair': 'base10b'`, `'11_tweaks': 'base11'`, `'12_uis': 'base12'`를 더한다. `runall.sh`: `test_ptw_tweaks.py "$B/base10b"`, `test_uis.py "$B/base11"`, `test_latefix.py "$B/base12"`. 머리 주석 `runall.sh:3~4`와 `chain.py:7`을 맞춘다. 체인 출력이 약 100 MB 는다(`base14`가 34 MB).
  - (3) 적용 뒤 체인을 돌리고 세 시험을 새 입력으로 하나씩 돌린다. 검수 세션이 2026-12-12에 수정 전 코드로 미리 돌려 봤다(`build\final2\g4\t05_chain.py`가 `BASES`만 더해 만든 `build\final2\t05`): 출력은 `build\er2\module`과 txt가 모두 같고 세 시험이 새 입력에서 모두 통과했다. 그러므로 실패가 나오면 앞 항목이 만든 결함이거나 시험의 전제가 틀린 것이다. 옛 입력으로 되돌리지 말고 원인을 찾아 고친다. 이 지시서의 범위에서 고칠 수 없으면 `NEEDS_CONTEXT`로 보고한다.
- 미치는 곳: 함께 고칠 곳 — `tools/wbmerge/README.md:33`(남기는 폴더 목록에 `base10b`·`base11`·`base12`. 시간·단계 범위 표기는 건드리지 않는다)·`:35`(`runall.sh` 행의 입력 폴더 설명. 건수 표기는 건드리지 않는다). 생성 결과(`11_tweaks`·`12_uis`·`module`)는 달라지면 안 된다.
- 통과 조건: `grep -c "base10b" tools/wbmerge/chain.py`가 1 이상(지금 0). `py -I -X utf8 tools\pctf\test_tree_cfg.py < /dev/null`이 `사용:` 줄을 찍고 0이 아닌 코드로 끝난다(지금은 설치본으로 돈다). 체인 출력으로 돌린 `test_tree_cfg.py "<출력>\module"`이 통과. `ptw`·`uis`·`latefix`가 새 입력(`base10b`·`base11`·`base12`)으로 통과한다.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.
- 같은 파일: `runall.sh` — 이 항목 → `BLD-C08` → `BLD-T02`.

### BLD-T03 (중) 인자 없이 돌리는 시험의 기본 입력이 옛 빌드다 (`CMP-T03`·`SAI-T06`·`NFR-X02` 합침)
- 묶음: 코드
- 원장·시나리오: `BLD-L06`, `BLD-L09`, `CMP-L05`, `SAI-L24`, `NFR-L01`, 없음
- 지금: 기본 입력이 코드에 박힌 줄 17개 — `tools/wbmerge/test_dfes.py:13`(`fin7\base17`), `test_latefix.py:23`(`fin7\12_uis`), `test_omcs.py:19`·`test_omcs_core.py:14`(`fin7\base16`), `test_oso.py:36`·`test_oso_eximp.py:26`·`test_oso_orders.py:28`(`fin7\base15`), `test_ui_icons.py:12`(`fin7\module`), `test_camp_menu.py:22`(`fin32\module`: 21단계가 생기기 전 빌드, `CMP-T03`), `test_dpl.py:15`(`fin31\base19`), `test_nfr.py:15`(`sai5\module`, `NFR-X02`), `test_rtc.py:31`(`fin18\base18`), `test_sai.py:28`(`sai1\base21`, `SAI-T06`), `test_port_features.py:30`(`pctf_build`), `test_ptw_tweaks.py:32`(`features_build`), `test_qualis_stack.py:34`(`qst_pre15`), `test_uis.py:33`(`tweaks_build`). 묶음은 모두 인자를 준다(`runall.sh:10~20`). 손으로 인자 없이 돌리면 옛 생성 결과로 통과 여부가 나온다.
  - **시험 모듈은 서로 불러온다.** 다섯 파일이 자기 인자를 읽은 직후 `sys.argv = sys.argv[:1]`로 비우고 앞 단계의 시험 모듈을 불러온다: `test_omcs_core.py:15`→`:17`(`import test_oso`), `test_dfes.py:14`→`:15`(`import test_oso`), `test_dpl.py:16`→`:17`(`import test_dfes`), `test_nfr.py:16`→`:23`(`import test_dpl`), `test_sai.py:29`→`:30`(`import test_rtc`). 불려 온 쪽(`test_oso`·`test_dfes`·`test_dpl`·`test_rtc`)의 `SRC`는 그때 기본 경로가 된다. 그래서 **모듈 최상위에서 '인자 없으면 끝'으로 바꾸면 인자를 바로 준 묶음 실행도 불러오는 자리에서 끝난다**(`omcs_*` 11개, `dfes0~3`, `dpl`, `nfr`, `sai`).
  - 불려 온 모듈의 `SRC`를 최상위에서 쓰는 곳은 없다(`py -I -X utf8 build\final2\g4\tmp_BLD\src_funcs.py tools\wbmerge`: `test_oso`·`test_oso_orders`·`test_oso_eximp`·`test_dpl`·`test_nfr`·`test_omcs`·`test_qualis_stack`·`test_uis`는 `main`에서만, `test_dfes`는 `game`·`main`·`wrap_guard`, `test_omcs_core`는 `identity_tests`·`main`, `test_rtc`는 `dec07_tests`·`main`·`menu_tests`·`refusals`·`scope`, `test_sai`는 `main`·`refusals`·`scope`, `test_ptw_tweaks`는 `audit5`·`main`. 다른 모듈이 별칭으로 부르는 것은 `test_dpl.py:794`의 `TD.game` 하나이고 `:791`에서 `TD.SRC`를 채운 뒤 부른다). 최상위에서 쓰는 파일은 셋이다: `test_camp_menu.py`(`:23`·`:24` 등, `main` 없는 스크립트), `test_latefix.py`(`:24`·`:25`), `test_port_features.py`(`:31` `DST`), 그리고 `M`을 쓰는 `test_ui_icons.py`(`main` 없는 스크립트). 이 넷은 다른 파일이 불러오지 않는다.
  - 자기 줄 없이 남의 `SRC`를 읽는 시험 17개: `test_oso_cheat`·`test_oso_ckstat`·`test_oso_gmq`·`test_oso_pick`·`test_oso_preset`·`test_oso_sets`는 `main`에서 `TT.SRC`(`test_oso_orders`)를, `test_omcs_ai`·`army`·`cmd`·`final`·`gear`·`group`·`growth`·`lord`·`order`·`preset`·`siege`는 `TC.SRC`(`test_omcs_core`)를 읽는다. 이들은 `sys.argv`를 비우지 않고 불러오므로 인자가 그대로 전해진다.
  - 미리보기 도구 둘도 걸려 있다: `tools/wbmerge/dfes_preview.py:11~15`는 최상위에서 `OUT = sys.argv[1]`, `SRC = sys.argv[2] …(기본 build\rv11\module)`, `sys.argv = sys.argv[:1]`, `import test_dfes`를 한다. `oso_preview.py:16~18`은 기본값(`build\od8`)을 두고 `sys.argv = sys.argv[:1] + [SRC]`로 줄인 뒤 `:30`에서 `from dfes_preview import draw`를 한다(그때 `dfes_preview`의 `OUT`에 15단계 경로가 들어가고 `SRC`는 기본값이 된다 — 쓰이지 않아 탈이 없을 뿐이다).
  - 머리말에 옛 기본값이 적힌 곳 24줄: `test_oso_cheat.py:3`·`test_oso_gmq.py:3`·`test_oso_pick.py:3`·`test_oso_preset.py:3`·`test_oso_sets.py:3`(`fin7\base15`), `test_oso_ckstat.py:3`(`기본 test_oso_orders.SRC`), `test_rtc.py:1`(머리말은 `fin12\module`, 코드는 `fin18\base18`), `test_sai.py:1`, `test_nfr.py:1`, `test_camp_menu.py:8`, `test_latefix.py:7`, `test_oso.py:3`, `test_oso_eximp.py:3`, `test_oso_orders.py:3`, `test_ui_icons.py:2`, `test_port_features.py:12`·`:27`, `test_ptw_tweaks.py:14`, `test_qualis_stack.py:3`·`:32~33`, `test_uis.py:3`, `dfes_preview.py:3`, `oso_preview.py:4`.
- 증거: 위 줄(`grep -n -E "else os\.path\.join\(.*'build'" tools/wbmerge/test_*.py` 17줄). 그 폴더들은 지금 `build\` 아래에 있어 인자 없이도 돈다. 지금 `sys.argv`를 비운 채 `import test_omcs_core, test_nfr, test_sai`는 된다(0.5초).
- 바라는 동작: 시험 파일을 **직접** 인자 없이 돌리면 옛 빌드로 도는 대신 `사용: … <입력 폴더(체인 출력의 어느 폴더)>` 한 줄을 찍고 0이 아닌 코드로 끝난다. 다른 시험·도구가 **불러올 때**는 인자가 없어도 그대로 불러와진다.
- 방법: 기본 입력을 없애되(한 곳에서 읽는 표식 파일·환경 변수 방식은 그 값이 다시 낡는다), '인자 없음'의 실패는 직접 실행의 들머리에만 둔다.
  - (1) 17줄의 `… else <기본 경로>`를 `… else None`으로 바꾼다(`SRC = ARGS[0] if ARGS else None`, `SRC = sys.argv[1] if len(sys.argv) > 1 else None`, `test_port_features.py`는 `DST`, `test_ui_icons.py`는 `M`). `sys.argv = sys.argv[:1]` 줄과 불러오기 줄은 그대로 둔다.
  - (2) `main()`이 있고 `SRC`를 함수 안에서만 쓰는 13개 — `test_dfes`·`test_dpl`·`test_nfr`·`test_omcs`·`test_omcs_core`·`test_oso`·`test_oso_eximp`·`test_oso_orders`·`test_rtc`·`test_sai`·`test_ptw_tweaks`·`test_qualis_stack`·`test_uis`: `main()`의 첫 문장으로 `if SRC is None: raise SystemExit('사용: py -I -X utf8 tools/wbmerge/<파일> <체인 출력의 <폴더>>')`.
  - (3) 최상위에서 입력을 쓰는 4개 — `test_camp_menu`·`test_latefix`·`test_port_features`·`test_ui_icons`: (1)에서 고친 줄 바로 다음 줄에 같은 `if … is None: raise SystemExit('사용: …')`을 둔다(`test_port_features.py`는 `:31`의 `입력 없음` 검사 앞). 이 넷은 누구도 불러오지 않는다.
  - (4) 남의 `SRC`를 읽는 17개: `main()`의 첫 문장으로 `if TT.SRC is None: raise SystemExit('사용: …')`(OSO 6개) 또는 `if TC.SRC is None: …`(OMCS 11개).
  - (5) 사용법 문구의 폴더 이름은 `runall.sh`가 주는 것(`BLD-T05` 적용 뒤): `test_oso*` `base15`, `test_omcs*` `base16`, `test_dfes` `base17`, `test_rtc` `base18`, `test_dpl` `base19`, `test_camp_menu` `base20`, `test_sai` `base21`, `test_nfr` `base22`, `test_qualis_stack` `base14`, `test_ptw_tweaks` `base10b`, `test_uis` `base11`, `test_latefix` `base12`, `test_ui_icons` `module`, `test_port_features` `09_pctf`. 머리말 24줄의 '(기본 …)'을 같은 폴더 이름으로 고친다(`test_port_features.py:27`과 `test_qualis_stack.py:32~33`의 '기본 입력' 주석은 '입력'으로).
  - (6) `dfes_preview.py`: 최상위의 `:11`·`:12`(인자 읽기)를 지우고 `:13`·`:15`를 '`sys.argv`를 잠깐 비우고 불러온 뒤 되돌리기'로 바꾼다 — `_argv = sys.argv; sys.argv = sys.argv[:1]`, `import test_dfes as T`, `sys.argv = _argv`. `main()`의 첫머리에 `if len(sys.argv) < 3: raise SystemExit('사용: py -I -X utf8 tools/wbmerge/dfes_preview.py <출력 폴더> <17단계 출력(체인 출력의 base17)>')`, `OUT, SRC = sys.argv[1:3]`을 둔다(`OUT`·`SRC`는 `main` 안 `:74`·`:77`·`:91`에서만 쓰인다. `draw`는 쓰지 않는다). 이렇게 하면 `oso_preview.py:30`의 `from dfes_preview import draw`가 `sys.argv`와 무관해진다.
  - (7) `oso_preview.py`: `:15~17`을 `if len(sys.argv) < 4: raise SystemExit('사용: py -I -X utf8 tools/wbmerge/oso_preview.py <출력 폴더> <15단계 출력(체인 출력의 base15)> <한국어 이름을 읽을 모듈(체인 출력의 module)>')`, `OUT, SRC, KO = sys.argv[1:4]`로 바꾼다(기본값 `build\od8` 제거. 이 파일은 누구도 불러오지 않는다). `:18` 이하는 그대로 둔다.
- 미치는 곳: 함께 고칠 곳 — `tools/wbmerge/README.md:47`의 '인자가 없으면 최종 빌드의 `base15`'를 '입력 모듈은 꼭 준다(체인 출력의 `base15`)'로, `:46`(미리보기 도구 행)에 두 도구의 인자 꼴. 3절 `BLD-D12`가 `HANDOFF.md:59`·`:100`과 `docs/TROUBLESHOOTING.md:83`을 고친다(이 항목에서는 건드리지 않는다). 건드리지 말 곳 — `omcs_manifest.py:24`(이미 인자를 받는다), `test_rtc.py:1776`(자신을 다시 부를 때 `sys.argv[1:]`을 넘긴다), `tools/pctf/test_core.py`(입력 없음), `test_identity.py`·`test_semantic.py`·`test_port_items.py`·`test_port_resources.py`(인자를 자리로 꼭 받는다), `test_oso.py:3240`·`:3255`(화면 낱말 `'build'`), `test_port_features.py:539` `LANG_BASE`(8단계 오버레이 폴더라는 고정 입력), `tools/wbmerge/README.md:50`의 '배치 단계 판은 `build\fin28\base18`'(기본값이 아니라 그 판의 입력 안내).
- 통과 조건: `test_build_tools.py`에 새 절 `시험 기본 입력(2차 BLD-T03)`. **이 절은 (1)~(7)을 다 넣은 뒤에 돌린다**(고치기 전에 (다)를 돌리면 옛 빌드로 시험 35개가 실제로 돈다).
  - (가) 정적: `tools/wbmerge/test_*.py`와 `tools/pctf/test_*.py`의 글에서 정규식 `else os\.path\.join\(.*'build'`에 맞는 줄이 0개(지금 17개). `dfes_preview.py`에서 `def main` 앞의 글에 `sys.argv[1]`·`sys.argv[2]`가 없다(지금 있음). `oso_preview.py`에 `'od8'`이 없다(지금 있음).
  - (나) 불러오기 경로: 하위 프로세스 `py -I -X utf8 -c "import sys; sys.path[:0] = [<tools/wbmerge>, <tools/pctf>]; sys.argv = sys.argv[:1]; import test_omcs_core, test_dfes, test_dpl, test_nfr, test_sai"`가 종료 0(위 다섯 경로 전부. 고치기 전에도 참이어야 하고 고친 뒤에도 참이어야 한다 — 최상위에서 끝내게 고치면 거짓이 된다).
  - (다) 직접 실행: `tools/wbmerge/test_*.py` 가운데 `test_build_tools`·`test_identity`·`test_semantic`·`test_port_items`·`test_port_resources`를 뺀 전부(지금 34개. 뒤에 생기는 시험 파일도 저절로 든다)와 `tools/pctf/test_tree_cfg.py`를 인자 없이 하위 프로세스로 돌리면 모두 종료 코드가 0이 아니고 출력에 `사용:`이 있다(파일마다 0.5~1초).
  - 손 확인: `py -I -X utf8 tools\wbmerge\oso_preview.py <임시 출력 폴더> "<체인 출력>\base15" "<체인 출력>\module" < /dev/null`이 그림을 만들고 종료 0(`from dfes_preview import draw` 경로). 묶음과 같은 인자로 `test_omcs_ai.py`·`test_dfes.py`(`PART=4,0`)·`test_dpl.py`·`test_nfr.py`·`test_sai.py`를 하나씩 돌려 통과. 전체 묶음의 건수와 결과는 그대로.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.

### BLD-C08 (하) `runall.sh`에 방어가 없다
- 묶음: 코드
- 원장·시나리오: `BLD-L02`, 없음
- 지금: `tools/wbmerge/runall.sh:5` `cd "/e/Toybox's/MBB Toybox"`는 경로가 박혀 있고 실패를 보지 않는다. `:6`은 인자 둘을 검사 없이 쓴다(비면 `mkdir -p ""`가 실패하고 로그가 `/summary.txt`로 간다). `:21~23`은 `exit=0`이 아닌 줄 수만 세어, 시험 줄이 빠지거나 한 건도 못 돌아도 `실패 0건`과 종료 코드 0이다(교차 검토 `CD-04`).
- 증거: 빈 요약 파일로 `:21`·`:23`의 식만 돌림 → `시험 0건, 실패 0건`, 종료 코드 0(`tmp_BLD\empty_summary.txt`로 재현).
- 바라는 동작: 인자가 모자라거나 체인 출력이 아닌 폴더를 주면 시작하기 전에 사용법과 함께 끝난다. 돈 건수가 기대 건수와 다르면 실패로 끝난다. 저장소를 다른 자리에 두어도 돈다.
- 방법: (1) 맨 앞에서 `[ $# -eq 2 ]`가 아니면 사용법을 표준 오류로 찍고 `exit 2`. (2) `cd "$(dirname "$0")/../.." || exit 2`(스크립트 자리에서 저장소 뿌리를 구한다. 두 인자가 '저장소 기준 상대 경로 또는 절대 경로'라는 뜻은 그대로다). (3) `[ -d "$2/base14" ] && [ -d "$2/module" ]`가 아니면 `체인 출력이 아니다: $2`와 `exit 2`. (4) 파일 위쪽에 `EXPECT=60` 한 줄을 두고(이 항목 시점의 건수. `BLD-T02`가 62로 고치고, 그 뒤 시험 줄을 더하는 항목 — 지시서 1의 `OSO2-X01`, 지시서 2의 `U17` — 이 그때마다 1씩 올린다) 끝 줄을 `[ "$f" -eq 0 ] && [ "$n" -eq "$EXPECT" ]`로, 건수가 다르면 `시험 건수 $n이 기대 $EXPECT와 다르다`를 찍는다. (5) 머리말 `:1~2`에 '시험 줄을 더하거나 빼면 `EXPECT`를 함께 고친다'.
- 미치는 곳: `tools/wbmerge/README.md:35`의 건수 표기는 3절 `BLD-D05`가 고친다(이 항목에서는 건드리지 않는다).
- 통과 조건: `bash tools/wbmerge/runall.sh; echo $?` → 사용법과 2(지금은 시험을 빈 경로로 띄운다. **고치기 전에는 이 명령을 돌려 보지 말 것**). `test_build_tools.py`에 새 절 `runall.sh(2차 BLD-C08)` — 글에 박힌 경로 `/e/Toybox`가 없다(지금 있음), `EXPECT=` 값이 시험 줄 수와 같다. 시험 줄 수 세는 법: 주석이 아닌 줄마다, `for <변수> in <목록>; do <몸> done` 꼴은 (목록의 낱말 수) × (몸 안의 `run <이름> $P ` 수), 그 밖의 부분은 `run <이름> $P `의 수(정규식 `\brun \S+ \$P `). 이 규칙으로 지금 파일은 60이다(`tmp_BLD\t04_probe.py`로 확인).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.

### BLD-T02 (중) 묶음 밖 시험 6개가 깨져도 알 길이 없다
- 묶음: 코드
- 원장·시나리오: `BLD-L02`, 없음
- 지금: `tools/wbmerge/runall.sh:10~20`의 60건에 `test_build_tools`·`test_port_features`·`test_identity`·`test_semantic`·`test_port_items`·`test_port_resources`가 없다(`test_semantic`만 전체 빌드 5단계 `tools/build_complete.ps1:110`이 부른다). `test_port_features.py`는 수정 전 코드에서 실패하는데(앞 단위의 `MISC-T01`이 시험의 허용 표를 고쳐 통과하게 한다) 묶음은 60건 통과로 끝난다. `MISC-T01`이 '묶음에 넣지 않는다'고 한 것은 전수 판(약 5분)이고, 이 항목이 넣는 것은 `--quick` 판이다.
- 증거: `build\final2\extra_log\summary.txt` → `port_features exit=1 337s`(전수 판), `build\final2\base_log\summary.txt`는 60줄 모두 `exit=0`. `--quick`이 하는 일: `test_port_features.py:837~848`이 '2·3. 기능별·전체 이식'만 건너뛰고, 빌드 선택 목록 이식과 `t0_tests`·`audit_tests`·`audit5_tests`·`design_tests`(`:872~875`)는 그대로 돈다(`:29`의 주석과 `tools/wbmerge/README.md:60`의 '`--quick`이면 빌드 선택 목록만 시험'은 좁게 적은 것이다).
- 바라는 동작: 체인 출력만으로 돌 수 있는 묶음 밖 시험 둘은 전체 묶음에 들어 있다. 1~8단계 입력이 있어야 도는 넷은 묶음이 끝날 때 '돌리지 않았다'고 찍힌다.
- 방법: `runall.sh`의 첫 묶음 줄(`:12`)에 `run build_tools $P tools/wbmerge/test_build_tools.py &`와 `run port_features $P tools/wbmerge/test_port_features.py "$B/09_pctf" --quick &`를 더한다. 끝 줄 앞에 `echo "묶음 밖 시험 4건(test_identity·test_semantic·test_port_items·test_port_resources)과 test_port_features 전수 판은 돌리지 않았다. 준비 절차: tools/wbmerge/README.md"`. `EXPECT`를 62로 고친다(이 단위 시점의 건수다. 뒤 차례의 `OSO2-X01`과 지시서 2의 `U17`이 시험 줄을 더할 때 각자 1씩 올린다). 전수 판(`--quick` 없음)은 묶음에 넣지 않고 손으로 돌리는 것으로 둔다. `--quick` 판이 걸린 초(`summary.txt`의 `port_features` 줄)를 보고서에 적는다(몇 초든 넣는 것은 그대로다. 다른 건과 함께 돌므로 묶음의 벽시계 시간은 같은 무리의 가장 긴 건만큼만 는다).
- 미치는 곳: 함께 고칠 곳 — `tools/wbmerge/README.md:60`의 '`--quick`이면 빌드 선택 목록만 시험'을 '`--quick`이면 기능별·전체 이식(2·3번)을 건너뛴다(빌드 선택 목록 이식과 감사·디자인 시험은 돈다. 묶음은 이 판을 돌린다)'로, `:64`(`test_build_tools.py` 행 끝에 '전체 묶음에 들어 있다'), `test_port_features.py:29`의 주석을 같은 뜻으로. `test_build_tools.py`는 `pwsh`를 부른다: Git Bash의 경로에 `pwsh`가 있다(`/c/Program Files/PowerShell/7/pwsh` 확인). 묶음의 건수를 적은 문서 줄(`tools/wbmerge/README.md:35`, `docs/FEATURES.md:232`)은 3절 `BLD-D05`가 고친다. `HANDOFF.md:52`(묶음 결과 기록)·`:53`(`MISC-T01`이 고침)은 건드리지 않는다.
- 통과 조건: 전체 묶음의 `summary.txt`에 `build_tools exit=0`과 `port_features exit=0` 줄이 있고 끝 줄이 `시험 62건, 실패 0건`(지금은 두 줄이 없고 60건). `test_build_tools.py`의 절 `runall.sh(2차 BLD-C08)`이 `EXPECT=62`로 통과.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.

### BLD-C03 (중) 설치 스크립트에 상대 경로 `-Build`를 주면 파일 이름이 어긋난다
- 묶음: 코드
- 원장·시나리오: `BLD-L05`, 없음
- 지금: `tools/install_plan.ps1:11`·`:15`와 `tools/install_apply.ps1:13`·`:19`가 `$src = Join-Path $Build 'module'`(상대일 수 있음)의 길이로 `$f.FullName.Substring($src.Length + 1)`을 구한다. 상대 경로를 주면 모든 파일이 엉뚱한 이름의 `새 파일`이 된다. `install_apply.ps1`은 그 상태에서 백업 0개로 `manifest.json`을 쓰고(백업 단계 `:33~45`), 복사 단계(`:47~50`)에서 게임 모듈 폴더 안에 엉뚱한 하위 폴더를 `New-Item -Force`로 만든 뒤 원본 없음 오류로 멈춘다(읽어서 판정. 실제 게임 폴더로 돌려 보지 않았다).
- 증거: 임시 가짜 폴더로 실제 `install_plan.ps1`을 돌림(읽기 전용). 작업 폴더 `tmp_BLD\inst_demo`, `-Build bx -Game <가짜 게임 폴더 절대 경로>`(두 쪽 `scripts.txt` 내용 같음) → `새 파일  s\MBB Toybox\build\final2\g4\tmp_BLD\inst_demo\bx\module\scripts.txt  ( -> 2 바이트)`, `바뀔 파일 1개 (새 파일 1개)`. 같은 폴더를 절대 경로로 주면 `바뀔 파일 0개 (새 파일 0개)`.
- 바라는 동작: 상대 경로로 주어도 절대 경로와 같은 목록이 나온다. 게임 폴더에 엉뚱한 폴더가 생기는 길이 없다.
- 방법: 두 스크립트 머리(`$ErrorActionPreference` 다음)에서 `$Build`와 `$Game`을 `(Resolve-Path -LiteralPath …).Path`로 바꾼다(없으면 그 자리에서 오류). `install_apply.ps1`의 `$Backup`은 아직 없는 폴더이므로 `$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Backup)`로 절대 경로로 바꾼다. 상대 이름은 `[IO.Path]::GetRelativePath($src, $f.FullName)`로 구한다(`install_plan.ps1:15`, `install_apply.ps1:19`).
- 미치는 곳: 함께 고칠 곳 — `HANDOFF.md:44`의 '(읽기 전용. 상대 경로를 주면 경로가 어긋나 모든 파일이 새 파일로 나온다)'를 '(읽기 전용)'으로, `docs/TROUBLESHOOTING.md:67` 행의 조치 칸 '빌드 폴더를 절대 경로로 준다' 뒤에 '(2차 수정부터 상대 경로도 받는다)'. `manifest.json`의 `build`·`game` 값이 절대 경로가 된다(읽는 코드는 없다).
- 통과 조건: `test_build_tools.py`에 새 절 `설치 스크립트(2차 BLD-C03·C04)`: 임시 폴더에 `bx\module\a.txt`·`bx\module\languages\en\b.csv`와 가짜 게임 폴더(같은 `a.txt`, 내용이 다른 `languages\en\b.csv`)를 만들고 하위 프로세스의 작업 폴더를 그 임시 폴더로 두어 (가) `install_plan.ps1 -Build bx -Game <가짜 게임 폴더 절대 경로>` → 출력에 `languages\en\b.csv`가 든 `바뀜` 줄과 `바뀔 파일 1개 (새 파일 0개)`(지금은 새 파일 2개), (나) `install_apply.ps1 -Build bx -Backup bk -Game <절대>` → 종료 0, 가짜 게임의 `b.csv`가 빌드 것과 같고 `bk\module\languages\en\b.csv`가 옛 내용이며 가짜 게임 폴더에 새 하위 폴더가 없다. `install_apply.ps1`은 게임 프로세스가 떠 있으면 멈추므로(`:12`) 출력에 `게임이 실행 중이다`가 있으면 (나)는 건너뛰고 건너뛴 사실을 찍는다. **두 스크립트를 `-Game` 없이 부르는 단정은 쓰지 않는다**(기본값이 실제 게임 폴더다).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음. 게임 폴더를 건드리지 않는다.
- 같은 파일: 두 설치 스크립트 — `BLD-C04`(이 항목 뒤).

### BLD-C04 (하) 설치 계획이 게임 쪽에만 있는 파일을 알리지 않는다
- 묶음: 코드
- 원장·시나리오: `BLD-L05`, 없음
- 지금: `tools/install_plan.ps1:14`와 `tools/install_apply.ps1:18`은 빌드의 `module`에 있는 파일만 훑는다. 게임 폴더에만 있는 파일은 나오지 않고 `바뀔 파일 0개`가 된다.
- 증거: `BLD-C03`의 가짜 게임 폴더에 빌드에 없는 `gone.txt`를 두고 돌림 → `바뀔 파일 0개 (새 파일 0개)`뿐. `counts.py` → `game only (vs er2 module) ['languages\\en\\ui.csv.bak']`(지금 게임 폴더에만 있는 것. 체인 출력에는 없고 전체 빌드 산출물 `build\final2\full`에는 있는 백업 파일이다).
- 바라는 동작: 설치 계획 끝에 '게임에만 있는 파일'이 따로 나온다(지우지는 않는다).
- 방법: `install_plan.ps1`에서 게임 폴더의 루트 `*.txt`·`*.ini`(`module.ini` 제외)와 `languages\` 아래 모든 파일 가운데 빌드의 `module`에 같은 상대 경로가 없는 것을 모아, 기존 목록 뒤에 `게임에만 있음  <상대 경로>` 줄들과 `게임에만 있는 파일 N개(지우지 않는다)`를 찍는다. `-Json`에는 `state = 'gameOnly'` 행으로 더한다. `바뀔 파일 N개 (새 파일 M개)` 줄의 뜻과 꼴은 그대로 둔다(문서의 '차이 0 확인'이 이 줄을 본다). `install_apply.ps1`은 같은 수만 한 줄로 알리고(`게임에만 있는 파일 N개: install_plan.ps1로 목록을 본다. 지우지 않았다`) 복사·백업 동작은 바꾸지 않는다. `Resource`·`Textures`·`Data`는 보지 않는다(체인 출력에 없는 폴더다).
- 미치는 곳: 건드리지 말 곳 — 백업·복사·해시 확인(`install_apply.ps1:33~56`), `manifest.json`의 `files`.
- 통과 조건: `test_build_tools.py`의 절 `설치 스크립트(2차 BLD-C03·C04)`에 단정 — 가짜 게임 폴더에 `gone.txt`를 두면 `install_plan.ps1` 출력에 `게임에만 있음  gone.txt`와 `게임에만 있는 파일 1개`가 있고 `바뀔 파일` 줄의 수는 그대로다(지금은 앞 두 줄이 없다). `-Json` 파일에 `gameOnly` 행 1개.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음. 게임 폴더를 건드리지 않는다.

### BLD-T01 (중) `test_build_tools.py`가 새 스위치 넷과 19~23단계 조건을 단정하지 않는다
- 묶음: 코드
- 원장·시나리오: `BLD-L03`, `BLD-L04`, 없음
- 지금: `tools/wbmerge/test_build_tools.py:42`의 스위치 이름 목록이 `NoDfes`에서 끝난다. `tools/build_complete.ps1:28`의 `-NoRtc`·`-NoDpl`·`-NoSai`·`-NoNfr`, 건너뛰기 조건 `:281`·`:288`·`:298`·`:305`, 늘 도는 21단계 `:296~297`을 보는 단정이 없다.
- 증거: `py -I -X utf8 build\final2\g4\tmp_BLD\t01_demo.py`(시험의 `:42~43` 검사를 고친 사본 글에 적용) → `-NoRtc를 매개변수에서 지운 사본: 사라진 스위치 []`, `시험 파일에 NoSai·NoRtc 글자: []`.
- 바라는 동작: 스위치를 지우거나 연쇄 조건을 틀리게 고치면 `test_build_tools.py`가 실패한다.
- 방법: 새 검사를 '스크립트 글을 받아 실패 문구 목록을 돌려주는' 함수 `switch_fails(text)`로 쓴다. 검사 내용 — (가) `param(` 줄에 `[switch]$NoRtc`·`$NoDpl`·`$NoSai`·`$NoNfr`가 있다. (나) `Step 'N. … 건너뜀'` 줄(N = 19, 20, 22, 23)을 찾아 바로 앞 줄이 `if (…) {`이고 그 조건에 든 `$No…` 이름 집합이 다음과 같다 — 19: `NoOverlay, NoOso, NoOmcs, NoDfes, NoRtc`, 20: 그것 + `NoDpl`, 22: 그것 + `NoSai`, 23: 그것 + `NoNfr`. (다) 21단계: `Step '21.`으로 시작하는 줄이 하나뿐이고 들여쓰기가 없으며 `건너뜀`이 없고, 다음 줄이 `Invoke-TxtPatch '메뉴 정리' "$toolDir\camp_menu.py" 'menu_build'`다. 새 절 `19~23단계 조건(2차 BLD-T01)`은 ① 실제 스크립트 글에 `switch_fails`가 빈 목록, ② 글에서 `[switch]$NoRtc`를 지운 사본에 빈 목록이 아님, ③ 23단계 조건 줄에서 ` -or $NoSai`를 지운 사본에 빈 목록이 아님을 단정한다(사본은 메모리의 문자열. 파일을 만들지 않는다). `[2]` 절의 목록(`:42`)에도 넷을 더한다.
- 미치는 곳: 함께 고칠 곳 — `test_build_tools.py:1~4` 머리말, `tools/wbmerge/README.md:64`(이 시험이 보는 것: 스위치 열둘, 19~23단계 조건, 복사 목록, 체인, 묶음, 설치 스크립트, 시험 기본 입력). 지시서 2의 `U17`이 24단계(조건 없이 도는 단계)를 더해도 위 단정은 그대로 참이다.
- 통과 조건: 절 `19~23단계 조건(2차 BLD-T01)`의 ①~③이 통과한다. 지금 시험에는 이 절이 없고, 지금의 `:42~43` 검사는 ②의 사본을 잡지 못한다(증거).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.
- 같은 파일: `test_build_tools.py` — `BLD-C01`·`C07`·`C09`·`C06`·`C05`·`T03`·`C08`·`C03`·`C04`가 앞에서 절을 더했고 `BLD-T04`가 뒤에 잇는다.

### BLD-T04 (하) 체인 자체를 단정하는 시험이 없다
- 묶음: 코드
- 원장·시나리오: `BLD-L01`, `BLD-L09`, 없음
- 지금: `tools/wbmerge/chain.py:19~26`의 `STEPS` 순서·`BASES`, `:37~47` `overlay_files`의 범위, `tools/wbmerge/runall.sh:6`·`:10~20`이 쓰는 입력 폴더와의 맞물림을 보는 시험이 수정 전에는 없다(`chain`을 불러오는 시험 파일 0개. 앞의 `BLD-C09`·`C06`·`C05`가 절 `chain.py(2차 BLD)`와 자기 단정을 만들었다). 보통의 경로(체인 → 묶음 → 설치)에서 `validate.py`가 20·21·23단계 출력에 돌지 않는 것은 `BLD-C06`이 풀었다.
- 증거: 수정 전 `grep -l "import chain" tools/wbmerge/test_*.py tools/pctf/test_*.py` 결과 없음.
- 바라는 동작: 체인의 단계 순서를 전체 빌드와 다르게 고치거나, 묶음이 쓰는 폴더를 체인이 남기지 않게 고치면 시험이 실패한다.
- 방법: `test_build_tools.py`의 절 `chain.py(2차 BLD)`에 세 단정을 잇는다.
  - (가) 단계 순서: `chain.STEPS`의 스크립트 파일 이름 순서(값이 `None`인 14단계는 `latefix.py`로 읽는다)가, `build_complete.ps1`에서 `function Invoke-TxtPatch`가 시작하는 줄부터 끝까지 가운데 **앞 공백을 뺀 줄 머리가 `Invoke-PyTool` 또는 `Invoke-TxtPatch`인 호출 줄**에서 뽑은 첫 `<이름>.py`의 순서(`validate.py`는 뺀다)와 같다. `Step '… (tools\wbmerge\<이름>.py)'` 안내 줄과 주석 줄에서는 뽑지 않는다(같은 이름이 안내 줄에 한 번 더 나와, 주석 아닌 줄 전체에서 뽑으면 29개가 된다). 이름 목록을 시험에 적어 두지 않고 두 파일에서 뽑아 견준다. 이 규칙으로 지금 두 쪽 모두 17개이고 순서가 같다(`tmp_BLD\t04_probe.py`로 확인: `ui_icons.py`, `core_patch.py`, `port_features.py`, `port_skin_hair.py`, `ptw_tweaks.py`, `uis_patch.py`, `latefix.py`, `qualis_stack.py`, `oso_patch.py`, `oso_meshes.py`, `omcs_patch.py`, `dfes_patch.py`, `rtc_patch.py`, `dpl_patch.py`, `camp_menu.py`, `sai_patch.py`, `nfr_patch.py`). 지시서 2의 `U17`이 24단계 `menu_group.py`를 두 파일에 함께 더하면 이 단정은 그대로 참이다.
  - (나) 입력 폴더: `runall.sh`의 글에서 `$B/<이름>`(정규식 `\$B/([A-Za-z0-9_]+)`)으로 쓰는 폴더 이름이 모두 `STEPS`의 단계 이름 ∪ `BASES`의 값 ∪ `{module}` 안에 있다(지금 참: `10_features`·`11_tweaks`·`12_uis`·`base14`~`base22`·`module`. `BLD-T05` 뒤에는 `base10b`·`base11`·`base12`·`09_pctf`가 든다).
  - (다) 옮기는 범위: 임시 폴더에 루트 `a.txt`·`b.ini`·`c.json`, `languages\en\d.csv`, `Resource\x.brf`를 두고 `chain.overlay_files(src, dst)`를 부르면 `a.txt`·`b.ini`·`languages\en\d.csv`만 옮겨진다.
- 미치는 곳: `tools/wbmerge/README.md:64`는 `BLD-T01`이 고쳤다.
- 통과 조건: `py -I -X utf8 tools\wbmerge\test_build_tools.py < /dev/null` 출력에 (가)~(다)가 있고 통과한다(수정 전 시험에는 없다). 확인 한 번: `chain.py`의 `STEPS`에서 두 단계의 자리를 바꾼 채 돌리면 (가)가 실패하고, 되돌리면 통과한다(바꾼 것은 남기지 않는다).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.

### BLD-X02 (중) 로그 둘을 추적에서 뺀다 (사용자 결정 U1)
- 묶음: 코드
- 원장·시나리오: `BLD-L08`, 없음
- 지금: `git ls-files tools/wbmerge/logs` → `assets_log.json`, `build_output.txt`, `complete_txt_sha256.txt`, `merge_log.json`, `module.ini.merged`, `port_log.txt` 여섯이 추적된다. `module.ini.merged`는 통합 모듈 `module.ini` 전문 520줄(바탕 모드들의 설정을 합친 것), `merge_log.json`(1,037줄)은 버린 줄 기록에 바탕 모드 `troops.txt` 원문 줄과 충돌 기록의 연산 풀이가 들어 있다. `tools/wbmerge/var_baseline.txt`(1,682줄, 변수 이름 목록)는 14단계의 빌드 입력이다(`tools/wbmerge/latefix.py:92` `BASELINE`, `:116`에서 읽음). `.gitignore`는 `backup/`·`download/`·`.omc/`·`build/`·`__pycache__/` 다섯 줄이다.
- 증거: 위 명령. **그 두 로그를 읽는 코드·시험은 없다**: `git grep -n -e "merge_log.json" -e "module.ini.merged" -e "wbmerge/logs" -e 'wbmerge\\logs'`의 결과 가운데 코드는 빌드 산출물의 같은 이름 파일뿐이다(`tools/wbmerge/merge.py:788`이 `<출력>\merge_log.json`을 쓰고, `tools/build_complete.ps1:114~115`가 `build\merge_log.json`으로 옮기고, `tools/wbmerge/test_semantic.py:15`가 넷째 인자 폴더의 것을 읽는다). 추적에서 빼도 빌드·체인·시험은 달라지지 않는다. 두 파일을 가리키는 문서 줄(전부): 살아 있는 문서 `tools/wbmerge/README.md:12`(추적 목록). 지난 기록 `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md:57`(`상세는 tools\wbmerge\logs\merge_log.json`), `reports/Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md:44`(`(tools/wbmerge/logs/merge_log.json)`)·`:146`(`tools\wbmerge\logs\merge_log.json`), `reports/archive/INSTALL_LOG.md:110`, `docs/final/09_build_docs/2_WORK.md:116`·`3_PROGRESS.md:77`·`4_RESULT.md:50`(로그 폴더 '6개'). `tools/wbmerge/README.md:77`은 산출물의 `merge_log.json` 설명이라 그대로 사실이고, 설치 정리 `:99`(`complete_txt_sha256.txt`)·`:117`(폴더 `tools/wbmerge/logs/`)과 `docs/archive/HANDOFF_2026-12-03.md:40`은 남는 파일·폴더를 가리킨다.
- 바라는 동작: 공개 저장소의 추적 파일에 두 로그가 없다. 파일은 이 PC에 그대로 남는다. `var_baseline.txt`는 추적에 남고, 왜 남기는지가 문서에 적혀 있다.
- 방법:
  - (1) 명령(작업 브랜치에서): `git -C "E:/Toybox's/MBB Toybox" rm --cached tools/wbmerge/logs/module.ini.merged tools/wbmerge/logs/merge_log.json`. 파일은 지우지 않는다(`--cached`).
  - (2) `.gitignore` 끝에 두 줄: `tools/wbmerge/logs/module.ini.merged`, `tools/wbmerge/logs/merge_log.json`.
  - (3) `tools/wbmerge/README.md:12`의 `logs/` 행을 '2026-11-20 병합 기록. git 추적: `assets_log.json`, `build_output.txt`, `complete_txt_sha256.txt`, `port_log.txt`. `merge_log.json`·`module.ini.merged`는 바탕 모드의 원문 줄이 들어 있어 2026-12-12부터 추적하지 않는다(이 PC에만 있다. 전체 빌드를 돌리면 `build\merge_log.json`으로 다시 생긴다)'로 고친다.
  - (4) **지난 기록 폴더 `reports/`의 세 줄을 고친다. 이것은 공통 규칙 1절('수정 세션은 지난 기록을 고치지 않는다')의 예외다**(추적에서 빠진 파일을 공개 문서가 저장소에 있는 것처럼 가리키게 두지 않으려는 것. 사용자 결정 U1의 뒤처리). 고치는 줄은 이 셋뿐이고, 원문을 지우지 않고 경로 바로 뒤에 `(2026-12-12부터 git 추적 제외, 로컬에만 있음)`을 붙인다: 설치 정리 `:57`의 `` `tools\wbmerge\logs\merge_log.json` `` 뒤, 빌드 방식 정리 `:44`의 `` `tools/wbmerge/logs/merge_log.json` `` 뒤(괄호 안), 빌드 방식 정리 `:146`의 `` `tools\wbmerge\logs\merge_log.json` `` 뒤. `reports/archive/INSTALL_LOG.md:110`, `docs/final/09_build_docs/`의 세 줄, `docs/archive/`는 그때의 기록이라 고치지 않는다.
  - (5) `var_baseline.txt`를 남기는 까닭은 **`tools/wbmerge/README.md:62`(`latefix.py`, `var_baseline.txt`, `test_latefix.py` 행)의 끝**에 적는다: '`var_baseline.txt`는 FIX-4를 넣을 때(2026-11-28)의 직전 설치본 전역 변수 **이름 목록**이다(값·연산 없음, 바탕 모드의 변수 이름 포함). 14단계가 이 목록과 최종 목록을 이름으로 맞춰 옛 세이브의 값을 옮기는 연산을 만들므로 빌드 입력이고, 없으면 14단계가 멈추며 내용이 달라지면 기존 세이브의 값 이전이 달라진다. 그래서 git 추적에 남긴다(2026-12-11 사용자 결정)'. 같은 뜻을 한 줄로 `tools/wbmerge/latefix.py:92`(`BASELINE` 정의) 위 주석에 둔다. `HANDOFF.md:87`은 지금 글이 사실이라 그대로 둔다.
- 미치는 곳: 위 문서들. 과거 커밋에는 두 파일이 남는다(기록을 다시 쓰는 것은 이 결정의 범위가 아니다). 건드리지 말 곳 — `logs/`의 나머지 넷, `var_baseline.txt`의 내용, `build_complete.ps1:114~115`. `tools/wbmerge/README.md:62`는 3절 `BLD-D09`도 고친다(다른 구절).
- 통과 조건: `git -C "E:/Toybox's/MBB Toybox" ls-files tools/wbmerge/logs`에 두 이름이 없다(지금 있음). `git ls-files tools/wbmerge/var_baseline.txt`는 그대로 한 줄. 두 파일이 디스크에 있고(`Test-Path` 참) `git status --short tools/wbmerge/logs`에 `??` 줄이 없다(`git check-ignore -v`가 두 경로에 `.gitignore`의 줄을 댄다). `grep -c "사용자 결정" tools/wbmerge/README.md`가 1 이상(지금 0). `git grep -c "git 추적 제외" -- reports`가 설치 정리 1, 빌드 방식 정리 2(지금 0). `test_latefix.py`는 그대로 통과.
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음, 생성 결과 불변.

### BLD-X03 (하) 사용자 계정 이름이 든 로컬 경로가 추적 파일 세 곳에 있다
- 묶음: 코드
- 원장·시나리오: `BLD-L08`, 없음
- 지금: `tools/verify_port.ps1:1`의 `$out = "C:\Users\<계정>\AppData\Local\Temp\claude\…\scratchpad\port_out"`(그 세션의 임시 폴더라 다른 PC는 물론 지금 이 PC에서도 없는 경로다. `:2~3`은 지금은 없는 옛 모듈 폴더 `Prophesy of Pendor Unified`·`Custom`을 가리킨다), `docs/final/03_ptw/2_WORK.md:23`(`검수에 쓴 임시 스크립트는 C:\Users\<계정>\AppData\Local\Temp\claude\s\174409171181\scratchpad\u3\ 아래에만 두었다`), `docs/final/09_build_docs/2_WORK.md:21`(`읽기 전용 분석 스크립트 5개 … 는 C:\Users\<계정>\AppData\Local\Temp\claude\s\174409171181\scratchpad\u9\ 아래에만 두었다`). 저장소의 세 파일에는 `<계정>` 자리에 실제 계정 이름이 들어 있다(이 지시서에서는 가려 적었다).
- 증거: `git grep -n -E 'C:\\Users\\[A-Za-z0-9_]+'`의 결과가 이 세 파일에 한 줄씩, 모두 3줄이다(`docs/final2/` 포함 저장소 전체). 토큰·키·개인 이메일은 추적 파일에 없다.
- 바라는 동작: 추적 파일의 지금 판에 계정 이름이 든 경로가 없다. `verify_port.ps1`은 경로를 인자로 받는다.
- 방법:
  - (1) `tools/verify_port.ps1`의 첫 세 줄을 `param([Parameter(Mandatory)][string]$Out, [Parameter(Mandatory)][string]$DirU, [Parameter(Mandatory)][string]$DirA)`로 바꾸고 본문의 `$out`·`$dirU`·`$dirA`는 그대로 쓴다(PowerShell 변수는 대소문자를 가리지 않는다). 이 스크립트를 부르는 곳은 없다(`git grep -l verify_port`는 `docs/final/09_build_docs/`와 `docs/final2/work/`의 검수 기록뿐).
  - (2) **지난 기록 폴더 `docs/final/`의 두 줄을 고친다. 이것은 공통 규칙 1절의 예외다**(개인 정보는 공개 저장소 규칙 `CLAUDE.md` 9절이 지난 기록 보존보다 앞선다). 고치는 줄은 `docs/final/03_ptw/2_WORK.md:23`과 `docs/final/09_build_docs/2_WORK.md:21` 둘뿐이고, 각 줄에서 `C:\Users\<계정>\AppData\Local\Temp\claude\s\174409171181\scratchpad` 부분만 `<세션 임시 폴더>`로 바꾼다(뒤의 `\u3\`·`\u9\`와 그 줄의 나머지 글은 그대로). 과거 커밋에 남은 것은 건드리지 않는다(기록을 다시 쓰는 것은 사용자 결정 사항이고 받지 않았다).
- 미치는 곳: 건드리지 말 곳 — 두 문서의 그 밖의 글, `docs/final2/`.
- 통과 조건: `git -C "E:/Toybox's/MBB Toybox" grep -c -E 'C:\\Users\\[A-Za-z0-9_]+'`가 0줄(지금 세 파일에 한 건씩). `pwsh -NoProfile -File tools\verify_port.ps1`이 `Out` 매개변수가 필요하다는 오류로 끝난다(지금은 없는 경로를 읽다가 오류).
- 게임 확인: 없음
- 세이브·번호: 새 레코드 없음.

## 2. 화면

없음(이 단위에는 게임에 나가는 화면·문구 항목이 없다).

## 3. 문서

지시서 3에서 이 단위는 마지막 차례다. 아래 `지금`의 줄 번호와 글은 수정 전 저장소 기준이고, 지시서 1·2가 같은 줄의 다른 구절을 이미 고쳤을 수 있다(예: 지시서 2의 `U17`이 단계 범위의 `23`을 `24`로). 인용한 구절로 찾는다. 통과 조건의 '지금' 수는 지시서 1·2가 건드리지 않는 구절만 세도록 적었다.

지시서 1·2 뒤의 값: 빌드는 **24단계**까지다(`U17`이 24단계 `menu_group.py`를 더한다. 21단계와 24단계는 스위치 없이 늘 돈다). 전체 묶음의 건수는 **`tools/wbmerge/runall.sh`의 `EXPECT` 값과 같다**(`BLD-T02` 뒤 62에, 지시서 1의 `OSO2-X01`과 지시서 2의 `U17`이 시험 줄을 더하며 각각 1씩 올린다). 이 절의 항목은 건수를 고정된 수로 적지 않는다: 문서에는 '`runall.sh`의 `EXPECT`'를 가리키는 글을 쓰고, 수를 꼭 적어야 하는 자리에서는 작업할 때 그 파일의 `EXPECT` 값을 읽어 적는다.

### BLD-D01 (중) 루트 `README.md`가 2026-12-06 상태에 멈춰 있다
- 묶음: 문서
- 원장·시나리오: `BLD-L07`, 없음
- 지금: `README.md:3` `Dec 06, 2026`, `:5` '모드 10개 … 기준일 2026-12-06, 설치본 `build\fin30`', `:11~23` 단계 표가 19단계까지(20 외교·21 야영 메뉴 정리·22 병사 AI·23 중립 국가 지위와 모집·24 메뉴 묶기 없음), `:16` '게임 수치 42개', `:32` '자체 모드 10개', `:42` 모드별 기록 폴더에 `docs/dpl/`·`docs/sai/`·`docs/nfr/` 없음, `:46` '전체 빌드(1~19단계)', `:48` '10~19단계 생성기·시험', `:63` '8~19단계만 다시 만들기', `:69` '전체 시험 56건', `:75` '마지막 결과는 `build\fin30`에서 실패 0건'. `:59~61`·`:79`의 설치 설명은 설치 도구의 입력이 체인 출력의 `<빌드>\module`이라는 것을 적지 않는다(교차 검토 `CD-06`: `tools/install_plan.ps1:11`은 `<Build>\module`을 찾으므로 전체 빌드를 만든 폴더는 그대로 넘길 수 없다). 지시서 1·2는 이 파일을 고치지 않는다.
- 증거: 위 줄과 `tools/wbmerge/chain.py:19~25`(수정 전 23단계까지), `tools/wbmerge/runall.sh`(수정 전 60건), `HANDOFF.md:27`·`:85`(Tweaks 설정 45개). `git log -1 --format=%cs -- README.md` = 2026-12-06.
- 바라는 동작: 저장소 첫 문서가 지금 상태(24단계, 자체 모드 13개)를 말하고, 자주 바뀌는 값(설치본 이름, 시험 건수, 마지막 결과)은 그 값을 가진 문서를 가리킨다.
- 방법: 절 구성은 그대로 두고 값을 고친다. 작성일 줄은 고친 날. `:5` 모드 13개(세는 법은 `BLD-D04`), '기준일 2026-12-06, 설치본 `build\fin30`'은 '설치본과 그 날짜는 `HANDOFF.md` 1절'로. 단계 표에 20·21·22·23·24행을 더한다(20·22·23은 `HANDOFF.md:35`·`:37`·`:38`의 설명을 한 줄로 줄여서, 21 '야영 행동 메뉴 정리(모드로 세지 않음)', 24는 `tools/wbmerge/README.md`의 24단계 줄(`U17`이 더한 것)을 줄여 쓰고 '(모드로 세지 않음)'). `:16` 42 → 45. `:32` 10 → 13. `:42`에 `docs/dpl/`·`docs/sai/`·`docs/nfr/`. `:46` `1~19` → `1~24`, `:48` `10~19` → `10~24`, `:63` `8~19단계만` → `8·8b~24단계만`. `:69` '전체 시험 56건'은 '전체 시험(건수는 `tools/wbmerge/runall.sh`의 `EXPECT`)'. `:75`는 '마지막 결과와 묶음 밖 시험은 `HANDOFF.md` 3절에 있다'(빌드 이름을 적지 않는다). 설치 절(`:79`)에 한 문장: '설치 도구는 체인 출력 폴더(`<빌드>\module`이 든 폴더)를 `-Build`로 받는다. `build_complete.ps1`로 만든 폴더는 그 꼴이 아니다'.
- 미치는 곳: `README.md` 하나.
- 통과 조건: `grep -c -E "fin30|1~19|8~19|10~19|56건|모드 10개|42개" README.md`가 0(지금 8줄). `grep -c "docs/nfr" README.md`가 1 이상(지금 0). `grep -c "1~24" README.md`가 1 이상(지금 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### BLD-D02 (중) PCTF 슬롯의 끝과 빈 자리 (`PCTF2-D01` 합침)
- 묶음: 문서
- 원장·시나리오: `BLD-L07`, `PCTF2-L10`, 없음
- 지금: `HANDOFF.md:220` 'PCTF 16350(`E_FROM`)까지(빈 슬롯은 16351부터)'. `docs/pctf-unsupported-features-plan.md:29` '새 데이터는 … `E_FROM` 16350 다음, 16351~에 두고'. 코드는 `tools/pctf/pctf_const.py:102` `E_FROM`(16350), `:198` `X_FILES = 30`, `:200` `X_MAP = 16360`으로 16360~16389를 공용 파일 자리 표로 쓰고 `:666` `check_slot_ranges`에 `x_map`으로 등록돼 있다.
- 증거: 위 줄. `docs/pctf-order-legions-plan.md:58`이 2026-12-10에 `X_MAP`을 16360~16389로 옮겼다고 적는다. 문서대로 16351부터 새 슬롯 10개 이상을 잡으면 16360에서 겹친다.
  - 지시서 3에서 이 단위 앞에 같은 줄을 고치는 항목이 둘 있다. `X-D01`이 `HANDOFF.md:220`의 '파티 슬롯 900~902'를 '파티 슬롯 790~792(DFES 거점)·900(…)·901(…)·902(…)·903~905(외교 전령의 명령·대상 거점·끝 시각)'로 바꾼다. `PCTF2-N02-D`가 같은 줄의 PCTF 구절을 'PCTF 16389까지(`check_slot_ranges`의 구역표가 기준. 16351~16359는 비어 있고 빈 슬롯은 16390부터. …)'로 바꾸고, `docs/pctf-unsupported-features-plan.md:29`의 '16351~' 뒤에 '(16360~16389는 2026-12 군단 파일 자리 표가 씀. …)'을 덧붙인다. 그래서 이 항목 차례에는 위 두 줄이 이미 고쳐져 있다.
- 바라는 동작: 두 문서가 'PCTF는 16389(`X_MAP` 끝)까지 쓴다. 빈 자리는 16351~16359와 16390부터'라고 말한다.
- 방법: **이 항목이 고칠 글은 없다.** 병종 공방 슬롯 끝 번호의 두 줄은 PCTF2 단위의 `PCTF2-N02-D`가 고친다(같은 구절을 두 항목이 고치지 않게 이 항목에서 뺐다). 이 항목은 지시서 3의 끝에서 아래 통과 조건으로 두 줄을 확인만 한다. 조건이 거짓이면 글을 고치지 말고 보고서의 `하지 않은 것`에 '`BLD-D02`: `PCTF2-N02-D`가 적용되지 않았다'와 그 줄의 지금 글을 적는다. `docs/final/11_fix/FIX_NOTE_9.md:67`은 그때 기록이라 둔다.
- 미치는 곳: 없음(확인만). `HANDOFF.md:220`의 파티 슬롯 구절은 `X-D01`, PCTF 구절은 `PCTF2-N02-D`의 것이다.
- 통과 조건: `grep -c "빈 슬롯은 16351부터" HANDOFF.md`가 0(수정 전 1), `grep -c "16389" HANDOFF.md`가 1 이상(수정 전 0), `grep -c "16360~16389" docs/pctf-unsupported-features-plan.md`가 1 이상(수정 전 0), `grep -c "903~905" HANDOFF.md`가 1 이상(수정 전 0. `X-D01`의 구절이 남아 있음).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(문서만).

### BLD-D03 (중) 묶음 밖 시험 `test_port_items.py`·`test_port_resources.py`의 실행 조건이 문서에 없다
- 묶음: 문서
- 원장·시나리오: `BLD-L02`, `BLD-L06`, 없음
- 지금: `HANDOFF.md:55`·`:208`, `docs/TROUBLESHOOTING.md:89`·`:471`은 '1~8단계 입력이 있어야 돈다, 최종 검수에서는 돌리지 않았다'만 적는다. `tools/wbmerge/README.md:22~25`는 두 시험이 무엇을 보는지만 적는다. 실제 조건: (1) 옛 산출물 `build\m1_port`·`build\m2_res`로는 실패한다(대상 모듈이 남아 있지 않다). (2) 리소스 시험은 대상이 `<게임 꼴 폴더>\Modules\<모듈>`이어야 하고 그 두 단계 위에 `CommonRes`와 `Textures`가 있어야 한다(`tools/wbmerge/test_port_resources.py:33` `R.loaded(DST)`, `:53` `os.path.join(game, 'Textures')`, `tools/wbmerge/port_resources.py:132`). (3) 6단계 조립으로 8단계 앞 모듈을 새로 만들어 이식 도구를 다시 돌린 결과로만 통과한다.
- 증거: `build\final2\extra_log\summary.txt` → `port_items_m1 exit=1`, `port_resources_m2 exit=1`. 새로 조립해 돌린 `summary2.txt` → `port_items_now exit=0`, `test_port_items_now exit=0`, `port_resources_now exit=0`, `test_port_resources_now exit=1` 뒤 끝 줄 `test_port_resources_now exit=0 (연결 폴더 Textures를 더한 뒤 다시 돌린 값 …)`. 절차는 `build\final2\run_extra.ps1:24`와 `run_extra2.ps1` 전체.
- 바라는 동작: 두 시험을 돌리려는 사람이 준비 절차를 `tools/wbmerge/README.md`에서 찾는다(`BLD-T02`가 `runall.sh` 끝에 찍는 안내가 이 문서를 가리킨다).
- 방법: `tools/wbmerge/README.md`의 '테스트' 절(`:79~89`) 끝에 '묶음 밖 시험' 소절을 더한다. 내용 — 전제: 전체 빌드의 1~4b단계 산출물(`build\txt`·`build\I`·`build\U`·`build\src\popot\Optimized Textures`)과 `Modules\pandol`, 목록 `build\pandol_audit\m0_scope.csv`. 절차: ① `py -I -X utf8 tools\wbmerge\assets.py build\txt <작업>\fg\Modules\pre8 build\I build\U "build\src\popot\Optimized Textures" <로그 json>`으로 8단계 앞 모듈을 조립, ② `<작업>\fg\CommonRes`와 `<작업>\fg\Textures`를 게임 폴더의 같은 이름 폴더로 잇는 연결(`mklink /J`, 읽기만. 끝나면 `cmd /c rmdir`로 연결만 풀고 재귀 삭제하지 않는다), ③ `port_items.py --src <pandol> --dst <pre8> --list <csv> --out <p1> --unlock-npc-skills` → `test_port_items.py <pandol> <pre8> <p1> <csv>`, ④ `port_resources.py --src <pandol> --dst <pre8> --port <p1> --out <p2>` → `test_port_resources.py <pandol> <pre8> <p1> <p2>`. 옛 산출물 `build\m1_port`·`m2_res`로는 돌지 않는다는 한 줄. `test_identity.py <작업 폴더> <build\I>`와 `test_semantic.py`(전체 빌드 5단계가 부른다)의 인자도 한 줄씩. `test_port_features.py`의 전수 판(`--quick` 없음, 약 5분 30초)도 묶음 밖이라는 한 줄. `HANDOFF.md`·`docs/TROUBLESHOOTING.md`의 네 줄은 고치지 않는다(1차 검수의 기록과 남은 확인 목록. 검수 세션의 최종 갱신 몫).
- 미치는 곳: `tools/wbmerge/README.md`.
- 통과 조건: `grep -c "묶음 밖 시험" tools/wbmerge/README.md`가 1 이상(지금 0), 그 소절에 `CommonRes`와 `pre8`이 있다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### BLD-D04 (하) 자체 모드 수가 문서마다 다르다
- 묶음: 문서
- 원장·시나리오: `BLD-L07`, 없음
- 지금: `CLAUDE.md:24` '자체 모드 12개의 기능 정의', `docs/FEATURES.md:5` '모드 9개 … 10번째 … 13번째 모드 중립 국가 지위와 모집', `README.md:5`·`:32` '10개'.
- 증거: `docs/FEATURES.md`의 모드 절은 3~11절 9개(PCTF, pandol 이식, Tweaks, UIS, 후기 고정 수정, 보석 주머니, OSO, OMCS, DFES)와 15~18절 4개(RTC, DPL, SAI, NFR)로 13개다(`grep -n "^## " docs/FEATURES.md`). 8b 화면 아이콘, 21단계 야영 메뉴 정리, 24단계 메뉴 묶기는 모드 절이 없다.
- 바라는 동작: `CLAUDE.md`와 `README.md`가 13개로 같고, 무엇을 세지 않는지 `README.md`에 적혀 있다.
- 방법: `CLAUDE.md:24`의 12 → 13. `README.md`는 `BLD-D01`에서 13으로 고치고 `:32`의 문장 끝에 '(8b 화면 아이콘, 21단계 야영 메뉴 정리, 24단계 메뉴 묶기는 모드로 세지 않는다)'. `docs/FEATURES.md:5`는 틀린 말이 아니므로 고치지 않는다(9개에서 13번째까지를 차례로 적은 글).
- 미치는 곳: 두 문서의 그 줄.
- 통과 조건: `grep -c "자체 모드 12개" CLAUDE.md`가 0(지금 1), `grep -c "모드 10개" README.md`가 0(지금 2).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### BLD-D05 (하) 전체 묶음 건수가 문서마다 다르다
- 묶음: 문서
- 원장·시나리오: `BLD-L02`, `BLD-L07`, 없음
- 지금: `docs/FEATURES.md:5` '전체 시험 54건'(기준 빌드 `fin7` 때의 값), `:232` '전체 묶음 `tools/wbmerge/runall.sh` 54건(2026-12-06 기준 56건: 전장 지휘·개인 기사단 강화 더함)과 묶음 밖 시험(`test_port_features`, `test_build_tools`)', `tools/wbmerge/README.md:35` '2026-12-09 `build\nfr5` 기준 60건', `:81` '생성기 단계(9~19단계)의 시험은 … 2026-12-05 `build\fin23` 기준 55건', `README.md:69` '전체 시험 56건'. 수정 전 실제는 60건이고, 지시서 1·2 뒤의 건수는 `runall.sh`의 `EXPECT` 값이다(작업할 때 그 파일에서 읽는다).
- 증거: `build\final2\base_log\summary.txt`의 `exit=` 줄 60개(모두 `exit=0`), `HANDOFF.md:52`.
- 바라는 동작: 건수가 한 곳(`runall.sh`의 `EXPECT`)에서만 나온다. 다른 문서는 그곳을 가리킨다.
- 방법: `tools/wbmerge/README.md:35`의 '(2026-12-09 `build\nfr5` 기준 60건. 구성은 파일이 기준)'을 '(건수는 `runall.sh`의 `EXPECT`가 기준이고 돈 건수가 다르면 실패로 끝난다. 구성은 파일이 기준)'으로, `:81`의 '생성기 단계(9~19단계)'를 '생성기 단계(9~24단계)'로 고치고 '(2026-12-05 `build\fin23` 기준 55건, 실패 0건)'을 뺀다. `docs/FEATURES.md:232`의 그 구절을 '전체 묶음 `tools/wbmerge/runall.sh`(건수는 그 파일의 `EXPECT`)와 묶음 밖 시험(`test_port_features` 전수 판, 1~8단계 입력이 있어야 도는 4건)'으로 고친다(`BLD-T02`로 `test_build_tools`와 `test_port_features --quick`이 묶음에 들어갔다). `README.md:69`는 `BLD-D01`. `docs/FEATURES.md:5`의 54건은 같은 문장이 '`fin7` 때'라고 밝힌 값이므로 둔다. `HANDOFF.md:52`는 묶음을 돌린 결과 기록이라 고치지 않는다(검수 세션이 최종 묶음 결과를 잇는다).
- 미치는 곳: 위 줄.
- 통과 조건: `grep -c -E "55건|56건" tools/wbmerge/README.md README.md`가 둘 다 0(지금 각 1), `grep -c "기준 56건" docs/FEATURES.md`가 0(지금 1. `:5`의 '전체 시험은 56건이다'는 날짜가 붙은 그때 값이라 남는다), `grep -c "EXPECT.가 기준" tools/wbmerge/README.md`가 1 이상(지금 0. 그 파일 `:53`의 `EXPECT`는 다른 뜻이다).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### BLD-D06 (하) NFR 부대 틀 수 52 → 78 (`NFR-D01` 합침)
- 묶음: 문서
- 원장·시나리오: `BLD-L07`, `NFR-L02`, `NFR-L09`, `NFR-L48`, 없음
- 지금: `tools/wbmerge/README.md:54` '부대 틀 52(13세력 x 상위·최상위·특수·가신 정예 …)', `tools/build_complete.ps1:308` 주석 '보관 병종 1·부대 틀 52'. 코드는 세력마다 6개다(`tools/wbmerge/nfr_data.py:130` `PT_KIND` 6종, `:132` `PT`, `tools/wbmerge/nfr_patch.py:7` '부대 틀 78(세력마다 6)'). `HANDOFF.md:96`과 `docs/FEATURES.md:312`는 78로 맞다.
- 증거: `counts.py` → `pt_nfr 78`(`build\er2\module\party_templates.txt`의 `pt_nfr*`).
- 바라는 동작: 두 곳이 코드와 같은 수다.
- 방법: `tools/wbmerge/README.md:54`를 '부대 틀 78(13세력 x 6: 영웅 상위 3묶음·최상위·특수, 가신 정예. 머리는 …)'로(뒤의 글은 그대로), `tools/build_complete.ps1:308`의 52를 78로. 지시서 1·2의 NFR 항목이 부대 틀 수를 바꿨으면 `nfr_patch.py` 머리말의 수(끝 모듈의 `grep -c "^pt_nfr" party_templates.txt`)로 적는다.
- 미치는 곳: 두 줄(하나는 주석).
- 통과 조건: `grep -c "부대 틀 52" tools/wbmerge/README.md tools/build_complete.ps1`가 각각 0(지금 각 1).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(주석과 문서만).

### BLD-D07 (하) 체인의 범위와 소요 시간 표기가 다르다
- 묶음: 문서
- 원장·시나리오: `BLD-L01`, `BLD-L07`, 없음
- 지금: `tools/wbmerge/chain.py:1` '8b~23단계만 다시 만든다(… 약 1분)', `tools/wbmerge/README.md:33` '8 오버레이·8b 아이콘·9~23단계 … 약 2분', `HANDOFF.md:43` '8~23단계만 … (약 80초)', `README.md:63` '8~19단계만'. 지시서 2의 `U17`이 `chain.py:1`과 `HANDOFF.md:43`의 단계 수를 24로 고쳤을 수 있다(시간 표기는 남아 있다).
- 증거: 수정 전 단계 폴더의 시각 — `build\er2\08_icons` 05:44:42 → `23_nfr` 05:46:09(87초), `build\final2\base\08_icons` 09:54:17 → `23_nfr` 09:55:47(90초). 여기에 8단계 덮기와 8b단계 시간이 앞에 붙는다.
- 바라는 동작: 네 곳이 '8(오버레이 덮기)·8b~24단계'와 같은 시간으로 같다.
- 방법: 이 항목을 할 때 체인을 한 번 돌려 처음부터 끝까지 걸린 시간을 잰다(지시서 1의 `BLD-C06`·`BLD-T05`와 지시서 2의 24단계가 든 상태). 잰 값을 30초 단위로 올림해 '약 N분 M초'로 적는다(수정 전 기준으로는 약 1분 30초였다). `chain.py:1`을 '8(오버레이 덮기)·8b~24단계만 다시 만든다(… 약 N분 M초)', `tools/wbmerge/README.md:33`을 '8 오버레이·8b 아이콘·9~24단계를 … 약 N분 M초', `HANDOFF.md:43`의 단계 범위를 '8·8b~24단계만'으로, '(약 80초)'를 같은 시간으로 고친다. `README.md:63`은 `BLD-D01`.
- 미치는 곳: 위 네 줄.
- 통과 조건: `grep -c "약 1분)" tools/wbmerge/chain.py`가 0(지금 1), `grep -c "약 2분" tools/wbmerge/README.md`가 0(지금 1), `grep -c "약 80초" HANDOFF.md`가 0(지금 1), `grep -c "9~24단계" tools/wbmerge/README.md`가 1 이상.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### BLD-D08 (하) 날짜와 기준이 본문보다 옛것이다
- 묶음: 문서
- 원장·시나리오: `BLD-L07`, 없음
- 지금: 아래 표. 값은 수정 전 설치본 `build\er2`에서 센 것이다.

| 자리 | 지금 | 누가, 무엇으로 |
| --- | --- | --- |
| `HANDOFF.md:15` | 규모(설치본 `fin34` 기준) 병종 3,384, 아이템 2,835, 전역 변수 3,012, 빠른 문자열 7,329, 스크립트 1,392, 화면 140, 메뉴 401 (수정 전 `er2`는 3,385 / 2,835 / 3,215 / 7,459 / 1,420 / 145 / 402) | 수정 세션: 이 항목을 할 때의 끝 체인 출력을 세어 적는다 |
| `HANDOFF.md:219` | 병종 목록 끝 순서 …(설치본 3,242개) (수정 전 `er2`는 3,385개) | 수정 세션: 같은 출력의 병종 수 |
| `games/mount-blade-warband.md:5` | 마지막 갱신: 2026-12-05(본문에는 2026-12-10 항목이 있다) | 수정 세션: 고친 날 |
| `HANDOFF.md:89` | OSO 변수 2000~2225(226개) | 이 항목에서는 건드리지 않는다(OSO2 단위의 `OSO2-D02`가 고친다) |
| `HANDOFF.md:3`·`:7`·`:50`, `docs/TROUBLESHOOTING.md:3`·`:11~12`, `docs/FEATURES.md:3`·`:5` | 마지막 갱신 2026-12-08, 현재 상태 (2026-12-10), 시험 표 머리의 기준 `fin12`·`fin33`, `Dec 05, 2026`, 기준일 2026-12-10·설치본 `build\nb1\module`, `Dec 05, 2026`·기준 빌드 `fin7` | 이 항목에서는 건드리지 않는다(설치본 이름과 날짜는 설치한 뒤에야 정해진다. 검수 세션의 최종 갱신) |

- 증거: `py -I -X utf8 build\final2\g4\tmp_BLD\counts.py` → `kinds {'var': 3215, … 'qstr': 7459, 'itm': 2835, 'trp': 3385, … 'menu': 402, 'script': 1420, … 'prsnt': 145 …}`.
- 바라는 동작: 인계 문서의 규모와 게임 문서의 갱신 날짜가 수정 뒤의 값이다.
- 방법: 끝 체인 출력의 `module`을 저장소 뿌리에서 `py -I -X utf8 -c "import sys; sys.path.insert(0, 'tools/wbmerge'); from wbfmt import load_names; N = load_names(sys.argv[1]); print({k: len(N[k]) for k in ('trp', 'itm', 'var', 'qstr', 'script', 'prsnt', 'menu')})" "<체인 출력>\module" < /dev/null`로 센다(차례로 병종, 아이템, 전역 변수, 빠른 문자열, 스크립트, 화면, 메뉴. `build\er2\module`에 돌리면 위 수가 나온다). `HANDOFF.md:15`의 머리를 '규모(2차 수정 뒤 체인 출력 기준, <날짜>)'로, 일곱 수를 센 값으로 고친다. `HANDOFF.md:219`의 '(설치본 3,242개)'를 '(<센 병종 수>개, <날짜>)'로. `games/mount-blade-warband.md:5`의 날짜를 고친 날로.
- 미치는 곳: 위 세 줄. `HANDOFF.md:219`는 앞 차례의 `RTC-D04`가 같은 줄 뒤쪽의 '남은 칸은 4다' 구절을 먼저 고친다. 이 항목은 '(설치본 3,242개)' 구절만 고친다.
- 통과 조건: `grep -c "fin34. 기준" HANDOFF.md`가 0(지금 1), `grep -c "3,242개" HANDOFF.md`가 0(지금 1), `grep -c "마지막 갱신: 2026-12-05" games/mount-blade-warband.md`가 0(지금 1). 적은 일곱 수가 위 명령의 출력과 같다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### BLD-D09 (하) 14단계 뒤에 변수를 붙이는 단계의 범위가 옛것이다
- 묶음: 문서
- 원장·시나리오: `BLD-L07`, 없음
- 지금: `tools/wbmerge/latefix.py:23` '15~18단계가 그 뒤에 변수를 붙이므로', `tools/build_complete.ps1:25` '15~19단계가 그 뒤에 변수를 붙이므로', `tools/wbmerge/README.md:62` '15~19단계는 그 뒤에 붙는다'. 실제로는 15단계부터 끝 단계까지다(21·24단계는 변수를 더하지 않는다).
- 증거: 위 세 줄과 `tools/wbmerge/chain.py:19~25`.
- 바라는 동작: 세 곳이 단계가 늘어도 낡지 않는 말로 같다.
- 방법: 세 곳의 '15~18단계'·'15~19단계'를 '15단계부터 끝 단계까지(변수를 더하는 단계)'로 고친다(수를 적지 않는다).
- 미치는 곳: 주석 둘과 문서 한 줄. `tools/wbmerge/README.md:62`는 `BLD-X02`가 같은 행 끝에 글을 더했다(다른 구절).
- 통과 조건: `grep -c "15~18단계" tools/wbmerge/latefix.py`가 0(지금 1), `grep -c "15~19단계" tools/build_complete.ps1 tools/wbmerge/README.md`가 각각 0(지금 각 1).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(주석과 문서만).

### BLD-D10 (하) 교환 창 승급 버튼 수정의 커밋 `39c29cd` → `1c5c26d` (`PCTF2-D02` 합침)
- 묶음: 문서
- 원장·시나리오: `BLD-L07`, `PCTF2-L01`, `PCTF2-L02`, 없음
- 지금: `HANDOFF.md:200`, `docs/FEATURES.md:217`, `docs/TROUBLESHOOTING.md:199`, `games/mount-blade-warband.md:188`, `docs/final/README.md:86`, `docs/final/11_fix/FIX_NOTE_9.md:79` 여섯 곳이 `39c29cd`로 적는다.
- 증거: `git branch -a --contains 39c29cd` 빈 출력. `git branch -a --contains 1c5c26d` → `develop`, `main`, `docs/final2-review`, `origin/develop`, `origin/main`. `git log -1 --format='%h tree=%T parent=%p'`가 `39c29cd tree=02b17ac… parent=3afa98b`, `1c5c26d tree=02b17ac… parent=58b7fa0`(내용은 같고 부모만 다르다. 제목도 같다: `fix: PCTF 교환 창에서도 승급 대상이 하나인 병종의 승급 버튼을 하나로(FIX_NOTE_9)`).
- 바라는 동작: 살아 있는 문서 넷이 브랜치에 든 커밋 `1c5c26d`를 가리킨다.
- 방법: `HANDOFF.md:200`·`docs/FEATURES.md:217`·`docs/TROUBLESHOOTING.md:199`·`games/mount-blade-warband.md:188`의 `39c29cd`를 `1c5c26d`로 바꾼다(사실이 틀린 구절). `docs/final/`의 두 곳은 그때 기록(작업 브랜치의 해시)이라 둔다.
- 미치는 곳: 네 줄.
- 통과 조건: `git grep -c "39c29cd" -- HANDOFF.md docs/FEATURES.md docs/TROUBLESHOOTING.md games/`가 0줄(지금 네 파일에 한 건씩).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### BLD-D11 (하) `docs/TROUBLESHOOTING.md` '풀리지 않은 것'에 병사 AI·중립 국가 모집·PCTF 군단의 남은 확인이 없다
- 묶음: 문서
- 원장·시나리오: `BLD-L07`, 없음
- 지금: `docs/TROUBLESHOOTING.md:452~473` 표(19줄)에 `병사 AI`·`SAI`·`NFR`·`중립 국가`·`군단`·`승급 경험치`가 없다. `HANDOFF.md:145`(병사 AI: 공성탑 배정, 병사별 동작, 엔진 동작 4가지), `:152`(PCTF 기사단 군단의 나머지 17개 파일), `:153`(NFR: 영웅·가신 보충, 점수원, 주 초기화·지위 알림 창 등), `:163`(승급 경험치 숫자 칸이 5자리의 앞자리를 잘라 보임)은 남은 확인으로 적혀 있다. `README.md:87`은 미확인 항목을 이 표에서 찾으라고 안내한다.
- 증거: 위 범위에서 그 낱말 검색 결과 0건.
- 바라는 동작: '풀리지 않은 것' 표에 2차 검수가 끝난 시점에 남은 미확인이 모두 있다.
- 방법: **수정 세션은 이 항목에서 고칠 것이 없다.** 이 표에 무엇이 남는지는 수정 뒤의 게임 확인이 끝나야 정해진다(2차 검수의 게임 확인과 이번 수정으로 닫히는 것, 수정 뒤 게임 확인에서 판정하기로 미룬 것 — `FIX_COMMON.md` 8-3절). 검수 세션이 최종 갱신 때 그 표(이미 있는 표)에 줄을 더한다. 후보 넷: 병사 AI(`HANDOFF.md:145`), NFR(`:153`), PCTF 기사단 군단 17개 파일(`:152`), PCTF 승급 경험치 칸 잘림(`:163`). 작업자는 보고서의 `하지 않은 것`에 '`BLD-D11`: 검수 세션 몫'이라고 적는다.
- 미치는 곳: 없음(수정 세션).
- 통과 조건: 게임 확인만(수정 세션의 통과 조건 없음. 검수 세션이 최종 갱신 뒤 `sed -n '/^## 풀리지 않은 것/,/^## 재발 방지/p' docs/TROUBLESHOOTING.md | grep -c -E "병사 AI|중립 국가|군단"`이 1 이상인지, 또는 남은 것이 없다는 것이 `HANDOFF.md` 7절에 적혔는지 본다. 지금 0).
- 게임 확인: 없음(이 항목은 기록만 다룬다)
- 세이브·번호: 해당 없음.

### BLD-D12 (하) 인자 없는 시험의 기본 입력 설명이 모자란다
- 묶음: 문서
- 원장·시나리오: `BLD-L06`, 없음
- 지금: `HANDOFF.md:59`와 `docs/TROUBLESHOOTING.md:83`은 '기본 입력은 `build\fin7`, 예외 4개는 옛 단계 폴더'만 적고 `fin32`(`test_camp_menu`)·`fin31`(`test_dpl`)·`sai5`(`test_nfr`)·`sai1`(`test_sai`)·`fin18`(`test_rtc`)을 적지 않는다. `HANDOFF.md:100`은 `fin18`(`test_rtc` 기본 입력 `base18`), `fin7`(최종 검수 빌드, 시험 기본 입력), '시험 기본 입력(`tweaks_build`·`features_build`·`qst_pre15`·`pctf_build`)'을 남길 것으로 적는다. 지시서 1의 `BLD-T03`이 기본 입력을 없앴으므로 세 줄 모두 사실이 아니게 됐다.
- 증거: `BLD-T03`의 17줄.
- 바라는 동작: 문서가 고친 뒤의 사실('시험은 직접 돌릴 때 입력 폴더를 꼭 받는다')을 말한다.
- 방법: `HANDOFF.md:59`의 항목 글을 '시험은 입력 폴더를 인자로 꼭 받는다(직접 인자 없이 돌리면 사용법을 찍고 끝난다). 어느 폴더를 주는지는 `tools/wbmerge/runall.sh`의 줄이 기준이다.'로 바꾼다. `docs/TROUBLESHOOTING.md:83` 행은 증상 칸을 두고 원인 칸을 '2026-12-12까지 기본 입력이 고정 경로(`build\fin7` 등)였다', 조치 칸을 '체인 출력의 단계 폴더를 인자로 준다. 2차 수정부터는 인자 없이 돌리면 사용법을 찍고 끝난다'로 바꾼다. `HANDOFF.md:100`의 세 구절에서 '기본 입력'을 '옛 기본 입력'으로만 바꾼다(`fin18`(`test_rtc` 옛 기본 입력 `base18`), `fin7`(최종 검수 빌드, 옛 시험 기본 입력), 옛 시험 기본 입력(`tweaks_build`·…)). 폴더를 남길지 지울지는 건드리지 않는다(삭제는 사용자 확인 사항).
- 미치는 곳: 위 세 줄.
- 통과 조건: `grep -c "기본 입력은 .build.fin7" HANDOFF.md`가 0(지금 1), `grep -c "지금 .build.fin7., 예외 4개" docs/TROUBLESHOOTING.md`가 0(지금 1), `grep -c "옛 시험 기본 입력" HANDOFF.md`가 1(지금 0).
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

### BLD-D13 (하) 새 스위치 넷이 스위치를 설명한다는 문서에 없다
- 묶음: 문서
- 원장·시나리오: `BLD-L03`, 없음
- 지금: `HANDOFF.md:42`는 '단계 구성과 스위치는 `tools/wbmerge/README.md`'라고 한다. 그 문서에는 `-NoRtc`·`-NoDpl`·`-NoSai`·`-NoNfr`가 한 번도 나오지 않고, '알려진 한계' `:93`의 '그 밖의 스위치' 목록이 `-NoDfes`에서 끝난다. 스위치와 연쇄는 `tools/build_complete.ps1:6`·`:19~23`과 `HANDOFF.md:79`에만 있다.
- 증거: `grep -c -E "NoRtc|NoDpl|NoSai|NoNfr" tools/wbmerge/README.md` = 0.
- 바라는 동작: `tools/wbmerge/README.md`에서 스위치 열둘과 '무엇을 빼면 무엇이 함께 빠지는지'를 본다.
- 방법: `tools/wbmerge/README.md`의 '알려진 한계' 절 앞에 '전체 빌드의 스위치' 소절을 더하고 표로 적는다(값은 `tools/build_complete.ps1`의 조건 줄 `:178`·`:216`·`:223`·`:246`·`:254`·`:266`·`:273`·`:281`·`:288`·`:298`·`:305` 그대로. `BLD-T01`의 시험이 19~23단계의 같은 연쇄를 단정한다): `-NoPctf` 9단계만, `-NoUis` 12단계만, `-NoQualisStack` 15단계만, `-NoOso` 16·17·18·19·20·22·23단계, `-NoOmcs` 17·18·19·20·22·23, `-NoDfes` 18·19·20·22·23, `-NoRtc` 19·20·22·23, `-NoDpl` 20·22·23, `-NoSai` 22·23, `-NoNfr` 23, `-NoOverlay`·`-NoTweaks`는 시작할 때 오류. **21단계(야영 메뉴 정리)와 24단계(메뉴 묶기)는 스위치 없이 늘 돌고**, 빠진 모드의 선택지는 건너뛴다(어느 스위치의 '빠지는 단계'에도 21·24를 넣지 않는다). 표 아래 한 줄: '`-NoPctf`·`-NoUis`·`-NoQualisStack`만 준 빌드가 끝까지 가는지는 2차 검수에서 확인하지 않았다'. `:93`의 목록에 넷을 더한다.
- 미치는 곳: `tools/wbmerge/README.md`.
- 통과 조건: `grep -c -E "NoRtc|NoDpl|NoSai|NoNfr" tools/wbmerge/README.md`가 1 이상(지금 0). 그 소절에 '24단계'가 있다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음.

## 4. 항목 대조

| ITEMS의 ID | 지시서의 자리 | 상태 |
| --- | --- | --- |
| BLD-C01 | 1절 | 썼음 |
| BLD-C02 | 1절 | 썼음(지적의 사실 보정은 항목의 `지금` 끝 세 문장) |
| BLD-C03 | 1절 | 썼음 |
| BLD-C04 | 1절 | 썼음 |
| BLD-C05 | 1절 | 썼음(교차 검토 `CA-06` 포함) |
| BLD-C06 | 1절 | 썼음 |
| BLD-C07 | 1절 | 썼음 |
| BLD-C08 | 1절 | 썼음(교차 검토 `CD-04` 포함) |
| BLD-C09 | 1절 | 썼음(`RTC-C07`·`X-C07` 포함) |
| BLD-T01 | 1절 | 썼음 |
| BLD-T02 | 1절 | 썼음 |
| BLD-T03 | 1절 | 썼음(`CMP-T03`·`SAI-T06`·`NFR-X02` 포함) |
| BLD-T04 | 1절 | 썼음(`validate.py` 부분은 `BLD-C06`이 푼다) |
| BLD-T05 | 1절 | 썼음 |
| BLD-D01 | 3절 | 썼음(교차 검토 `CD-06` 포함) |
| BLD-D02 | 3절 | 썼음(고칠 글은 `PCTF2-N02-D`가 맡고 이 항목은 확인만. 같은 줄의 파티 슬롯 구절은 `X-D01`) |
| BLD-D03 | 3절 | 썼음 |
| BLD-D04 | 3절 | 썼음 |
| BLD-D05 | 3절 | 썼음 |
| BLD-D06 | 3절 | 썼음(`NFR-D01` 포함) |
| BLD-D07 | 3절 | 썼음 |
| BLD-D08 | 3절 | 썼음(날짜·설치본 이름 줄은 검수 세션 몫, `HANDOFF.md:89`는 `OSO2-D02`) |
| BLD-D09 | 3절 | 썼음 |
| BLD-D10 | 3절 | 썼음(`PCTF2-D02` 포함) |
| BLD-D11 | 3절 | 썼음(검수 세션 몫. 수정 세션 작업 없음) |
| BLD-D12 | 3절 | 썼음 |
| BLD-D13 | 3절 | 썼음 |
| BLD-X01 | 1절 | 썼음(`RTC-X01` 포함) |
| BLD-X03 | 1절 | 썼음(공통 규칙 1절의 예외: `docs/final/` 두 줄) |
| BLD-C10 | 1절 | 썼음 |
| BLD-X02 | 1절 | 썼음(사용자 결정 U1. 공통 규칙 1절의 예외: `reports/` 세 줄) |

`NEEDS_CONTEXT` 0건.
