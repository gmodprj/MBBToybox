# 빌드 체인·공통 도구·인계 문서 최종 검수 작업 문서

Dec 04, 2026 · @claude

검수 단위 U9. 빌드 체인(`build_complete.ps1`·`chain.py`)과 공통 도구, 인계 문서(`HANDOFF.md`)·규칙 문서·게임 문서·모드별 목차 문서를 Warband 1.174 + WSE2 x64 + PoP 3.9.5 통합 모듈(`Prophesy of Pendor Complete`), 설치본 `build\ps3\module`, 기준일 2026-12-04 기준으로 읽기 전용 검수했다. 지적은 문서 정합성 22건(상 0·중 9·하 13), 코드 결함 9건(상 1·중 3·하 5), 시험 공백·게임 미확인 19건, 정리 후보 9건이다.

## 1. 검수 범위와 읽은 파일

범위는 "전체를 꿰는 것"이다. 개별 모드(PCTF·pandol 기능·Pendor Tweaks·UIS·쿠알리스·OSO·OMCS·DFES)의 생성기 본문과 모드별 설계 문서 본문은 다른 단위 몫이라 보지 않았다.

| 구분 | 읽은 것 |
| --- | --- |
| 인계·규칙 문서 | `HANDOFF.md`(545줄 전부), `CLAUDE.md`, `games/mount-blade-warband.md`(198줄), `games/_template.md`(존재만), `docs/task-workflow.md`·`docs/backup-rollback.md`(경로·이름 규칙만) |
| 목차 문서 | `tools/wbmerge/README.md`(86줄), `docs/oso/README.md`, `docs/omcs/README.md`, `docs/dfes/README.md`, `docs/review/README.md`, `docs/oso/OSO_16_NEXT.md`·`docs/omcs/OMCS_06_NEXT.md`(설치본 서술만) |
| 빌드 체인 | `tools/build_complete.ps1`(271줄), `tools/wbmerge/chain.py`(79줄), `tools/wbmerge/ui_icons.py`(103줄), `tools/wbmerge/oso_meshes.py`(88줄), `tools/wbmerge/latefix.py`(143줄), `tools/wbmerge/dfes_patch.py`(179줄, 자원 출력과 인자만), `tools/port.ps1`·`tools/apply.ps1`·`tools/verify_port.ps1`·`tools/pctf/proto_patch.py`(머리와 참조 여부) |
| 시험 체계 | `tools/wbmerge/runall.sh`(12줄), `tools/wbmerge/test_ui_icons.py`(57줄), 모든 `test_*.py`의 docstring과 기본 입력 줄 |
| 배치 고정 파일 | `tools/wbmerge/var_baseline.txt`, `features.json`·`features_selected.txt`, `tweaks.json`·`tweaks_selected.txt`, `tweaks_layout.json`·`oso_layout.json`·`omcs_layout.json`·`qualis_layout.json`·`features_layout.json`(개수만) |
| 설치 상태(읽기만) | 게임 폴더 `Modules\Prophesy of Pendor Complete`(txt 34개·`languages`·`module.ini`·`Resource`·`Textures`의 해시), `build\ps3`·`build\ps2\res`·`build\txt`, WSE 폴더와 Savegames 폴더(파일 이름·크기·시각, 작은 색인 파일 내용) |
| git(읽기만) | `git log`·`git branch`·`git ls-files`·`git merge-tree --write-tree`(작업 트리를 바꾸지 않는 계산) |

읽기 전용 분석 스크립트 5개(`paths.py`·`facts.py`·`cfgdiff.py`·`prs.py`·`prs2.py`)는 `C:\Users\deepe\AppData\Local\Temp\claude\s\174409171181\scratchpad\u9\` 아래에만 두었다. 저장소 파일은 이 문서 하나만 썼다.

## 2. 검수 항목과 결과

| 항목 | 결과 | 비고 |
| --- | --- | --- |
| A. HANDOFF.md 내부 모순·낡은 서술('지금' 표현·3절 수치·2절 다시 만들기·세이브) | 지적 12건 | DOC-D01~D12 |
| A. 문서가 가리키는 경로의 실재 | 지적 없음(1건 하) | `HANDOFF.md`의 `build\…`·`backup\…` 명시 경로 116개와 하위 경로, 백틱으로 쓴 저장소 안 경로가 모두 있다. 범위 표기 `oso_p1`~`oso_p20` 가운데 `oso_p9`·`oso_p10`만 없다(DOC-D12) |
| A. 목차 문서(wbmerge·oso·omcs·dfes·review README) | 지적 5건 | DOC-D13~D17 |
| A. CLAUDE.md·games 문서 | 지적 5건 | DOC-D18~D22 |
| B. 빌드 체인(`build_complete.ps1`과 `chain.py`의 차이, `load_mod_resource`, `oso_ui` 누락 원인, 18단계·OSO_18~23 반영) | 지적 6건 | BLD-C01~C03, C05~C07. `oso_ui` 누락의 근본 원인은 BLD-C03 |
| B. 설치본과 `build\ps3`의 일치 | 지적 없음 | txt 34개, `languages\en`·`ko` csv 34개씩 바이트 일치. `module.ini`는 자원 줄 순서만 다르고(아래 참고), `module.ini`의 자원 줄 202개가 가리키는 BRF가 모두 있다 |
| B. 시험 체계(`runall.sh`, 시험 기본 입력) | 지적 2건 | BLD-C04·C08 |
| B. 공통 도구(`port.ps1` 등) | 지적 1건 | BLD-C09 |
| C. 시험 공백 | 8건 | BLD-T01~T08 |
| C. 문서의 게임 미확인(공통 항목) | 11건 | DOC-T01~T11. 모드별 항목은 줄 번호만 넘긴다(DOC-T11) |
| D. 정리 후보(git 추적 군더더기·`build\`·WSE 폴더·게임 폴더) | 9건 | BLD-X01~X09 |
| D. `.omc`·`__pycache__`의 git 추적 | 지적 없음 | `.gitignore`가 막고 있어 추적되지 않는다(디스크에만 있음, BLD-X03) |
| git(main과 develop) | 지적 없음(1건 하) | `main..develop` 334커밋(first-parent 116), main의 마지막 병합은 2026-11-25 `c9b8d39`, `git merge-tree --write-tree main develop`가 충돌 없이 끝난다. develop 직접 커밋 2건은 DOC-D19 |
| 화면 전수 목록 | 133개 | 4절 |

`module.ini` 끝의 모드 자원 줄 순서(참고, 결함 아님): 설치본은 `pandol_port_meshes_hair` → `oso_ui` → `ic_ui` → `ic_od` → `ic_dfes`, 체인 출력(`build\ps3\module`)은 `ic_ui` → `ic_od` → `pandol_port_meshes_hair` → `ic_dfes`(`oso_ui` 없음), 전체 빌드라면 `ic_ui` → `ic_od` → `pandol_port_meshes_hair` → `oso_ui` → `ic_dfes`가 된다. 세 가지가 같은 줄의 순서와 `oso_ui` 유무만 다르다.

## 3. 발견 사항

### 3-1. 문서 정합성

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| DOC-D01 | 중 | `HANDOFF.md:344`, `:360`, `:393`, `:410`, `:427`, `:429`, `:437`, `:446`, `:464` | '지금 설치본'·'시험 기본 입력'을 `od2` 또는 `fa4`로 적은 곳이 9군데 남아 있다. 5-11~5-16 여섯 절의 제목도 모두 "새 세션 시작점"이다 | `HANDOFF.md:13`은 현재 설치본을 `build\ps3\module`로 적고, 게임 폴더 txt 34개가 `build\ps3\module`과 바이트 일치 | 절마다 '지금'을 그 절의 날짜로 바꾸거나 "당시 설치본"으로 고치고, 시작점 절은 5-16 하나만 남긴다 | 확정 |
| DOC-D02 | 중 | `HANDOFF.md:37-39` | 2절 '다시 만들기'가 16단계까지만 적혀 있다. 8b·17·18단계, `-NoOmcs`·`-NoDfes`, `chain.py`가 없고 "`-NoOso`는 16단계만 건너뛴다"·"`-NoOverlay`(8·9단계 생략)"는 코드와 다르다 | `tools/build_complete.ps1:255`(17단계는 `-NoOverlay`·`-NoOso`·`-NoOmcs`에서 건너뜀), `:262`(18단계는 `-NoOso`·`-NoOmcs`·`-NoDfes`에서 건너뜀), `:7`("-NoOverlay는 8단계 이후를 모두 건너뛴다") | 2절을 18단계 기준으로 다시 쓰고 `chain.py` 사용법(인자·`base15~17`)을 넣는다 | 확정 |
| DOC-D03 | 중 | `HANDOFF.md:157`, `:240`, `:272` ↔ `:381`, `:432`, `:122` | 세이브 서술이 서로 다르다. 앞쪽은 "시험은 sg01로만, sg00은 실제 진행 세이브"·"sg00·sg01 불변"·"sg00을 불러오면", 뒤쪽은 "sg00·sg01은 없음"·"sg02·sg04만". `:122`는 지금 없는 sg01의 복구를 안내한다 | Savegames 폴더에는 `last_savegame_backup.sav`(2026-12-03 12:23), `sg02.sav`(2026-12-03 20:11), `sg04.sav`(2026-11-30 10:40)만 있다 | 세이브 서술을 한 곳(5절 머리)에 모으고 앞 절들은 "당시"로 표시한다 | 확정 |
| DOC-D04 | 하 | `HANDOFF.md:125` | sg02의 "지금 해시는 3B52D1…"이 낡았다 | 현재 `sg02.sav`는 2026-12-03 20:11에 다시 저장됐고 sha256이 `97CB9EEF90EE…`로 시작한다 | 해시를 지우거나 기준일을 붙인다 | 확정 |
| DOC-D05 | 하 | `HANDOFF.md:127` | "WSE 폴더의 빈 `ososetindex.json`(지워도 됨)"이라고 적었지만 지금은 비어 있지 않다 | `ososetindex.json`은 `{"f0":"0"}`(19바이트)이고 `ososet0.json`(6,464바이트, 2026-12-03 11:53)이 함께 있다 | 병종 세트 저장 기능의 색인 파일이라고 고쳐 적는다(지울지 여부는 BLD-X07) | 확정 |
| DOC-D06 | 중 | `HANDOFF.md:57`, `:59`, `:70`, `:72`, `:73`, `:80`, `:104` | 3절 도구 표의 수치가 낡았다. 기능 정의 46개(실제 47개, 선택 34개), OMCS 결정 `B1~B22`(실제 B68까지), OSO 결정 `A1~A124`·`A1~A99`(실제 A139까지), "P0~P17 완료"(P21·OSO_23까지), 설정 정의 29개·base 1602·`ptw_` 62개(실제 42개·1694·80개) | `tools/wbmerge/features.json` 47개, `features_selected.txt` 34개, `tweaks.json` 42개, `tweaks_layout.json` base 1694·vars 80, `docs/omcs/README.md:25`(B1~B68), `HANDOFF.md:248`·`:538`(1694로 맞게 적힘) | 3절 표의 수치를 현재 값으로 고치거나 수치를 빼고 해당 문서를 가리킨다 | 확정 |
| DOC-D07 | 하 | `HANDOFF.md:348`, `:537`, `:16` | "변수 base 2000 + 174개"(실제 226개), "현재 3114개"(설치본 병종 3,242개), 아이템 2,834개(설치본 `item_kinds1.txt` 머리는 2,835) | `tools/wbmerge/oso_layout.json` vars 226, 설치본 `variables.txt`에서 oso 변수 2000~2225, `build\ps3\module\troops.txt` 3,242, `item_kinds1.txt` 2835 | 수치에 기준일을 붙이거나 현재 값으로 고친다 | 확정 |
| DOC-D08 | 중 | `HANDOFF.md:513` | 설치본 `build\ps3`에 `Resource\oso_ui.brf`가 있다고 적었지만 그 폴더에는 없다 | `oso_ui.brf`는 `build\ps2\res\Resource\oso_ui.brf`에만 있고 설치본의 것과 해시가 같다(`c48469884b1e…`). `build\ps3`에는 txt와 단계 폴더뿐 | 출처를 `build\ps2\res`로 고치고 '남길 것'에 넣는다(DOC-D10) | 확정 |
| DOC-D09 | 하 | `HANDOFF.md:521` | 체인 `module.ini`에 `oso_ui` 줄이 빠지는 것을 "설치본에만 있는 줄"이라고만 적어 원인이 드러나지 않는다 | 근본 원인은 `chain.py`에 `oso_meshes.py` 단계가 없는 것(BLD-C03). `games/mount-blade-warband.md:124-125`에는 사실이 적혀 있다 | 원인과 임시 절차(메시 파일 출처)를 한 줄로 적는다 | 확정 |
| DOC-D10 | 중 | `HANDOFF.md:386`, `:402`, `:437` | `build\` '남길 것' 목록(rv11, rv9\res, ui_review, pandol_overlay, wiki, dfes_17, dfes_15, dfes_probe_result, fa4, ei2)에 지금 필요한 폴더가 빠져 있다. OSO_19~23 작업 폴더는 정리 후보에도 남길 것에도 없다 | 빠진 것: `build\txt`(`chain.py` 입력), `build\ps3`(설치본), `build\ps2\res`(`oso_ui.brf`), `build\tweaks_build`·`features_build`·`qst_pre15`·`pctf_build`(시험 기본 입력), `pandol_audit`, `pctf_tree`. 목록대로 지우면 설치본 재현 수단과 체인 입력이 없어진다 | '남길 것'을 현재 기준으로 한 번 다시 쓴다(BLD-X04·X05와 함께) | 확정 |
| DOC-D11 | 하 | `HANDOFF.md:3`, `:27`, `:50`, `:52`, `:336` | '마지막 갱신' 한 줄에 전체 이력이 쌓여 읽기 어렵다. 1장 OSO 행에 OSO_19~23이 없다. `build_complete.ps1` 행에 8b·10b단계가 없다. "지금 OSO 입력은 `build\ptw42_base_txt`"는 낡았다 | 체인의 16단계 입력은 `base15`(`chain.py:62-63`) | 갱신 줄은 날짜만 남기고 이력은 5장으로, 나머지는 현재 값으로 고친다 | 확정 |
| DOC-D12 | 하 | `HANDOFF.md:27`, `:352`, `:143` | 백업 범위 `oso_p1`~`oso_p20` 가운데 `oso_p9`·`oso_p10` 폴더가 없다. 게임 모듈 폴더의 `.omc\state` 파일을 1개로 적었지만 4개다 | `backup\` 목록, 게임 폴더 `Modules\Prophesy of Pendor Complete\.omc\state` | 범위 표기에 빠진 번호를 적고 파일 수를 고친다 | 확정 |
| DOC-D13 | 중 | `tools/wbmerge/README.md:32`, `:33`, `:38`, `:59`, `:86` | chain 설명이 "9~17단계 … base15·base16"(18단계·base17 빠짐), "아이콘 64개", `oso_patch.py` 행이 "P1~P20, 변수 174개, 기본 입력 `build\ptw42_base_txt`", 시험 결과 기준이 2026-11-20이다. '제3자 파일' 절 아래에 이력 항목이 잘못 붙었고 보완 이력의 날짜 순서가 섞였다. `oso_cheat`·`oso_sets`·`oso_gmq`·`oso_pick`·`oso_preset`·`omcs_preset`·`oso_meshes`·`dfes_*`·`latefix`와 새 시험 파일의 행이 없다 | `tools/wbmerge/chain.py:16-17`·`:62-63`, `tools/wbmerge/ui_icons.py:20-21`·`:96-99`, `tools/wbmerge/oso_layout.json` | 파일 표를 현재 파일 목록으로 다시 만들고 낡은 수치를 뺀다 | 확정 |
| DOC-D14 | 중 | `docs/oso/README.md:5`, `:14`, `:55` | 머리말이 OSO_22(`pk2`)까지이고 2절 표에 `OSO_23_PRESETS.md` 행이 없다(파일은 있음). 결정 범위 "A1~A99", 시험 기본 입력 `fa4/base15`, 3절에 `oso_orders`·`oso_cheat`·`oso_sets`·`oso_gmq`·`oso_pick`·`oso_preset`·`oso_eximp`·`oso_meshes`가 없다 | `docs/oso/OSO_23_PRESETS.md` 존재, `OSO_DECISIONS.md`는 A139까지 | 목차에 OSO_23과 새 생성기를 넣고 범위를 고친다 | 확정 |
| DOC-D15 | 하 | `docs/oso/OSO_16_NEXT.md:7`, `:14`, `docs/omcs/README.md:5`, `docs/omcs/OMCS_06_NEXT.md:12` | 설치본을 `pk2`·`omcs_p25c`·`fa4`·`od2`로 적었다 | 현재 설치본은 `build\ps3\module`(`HANDOFF.md:13`) | "작성 당시 설치본"으로 표시하거나 `HANDOFF.md` 1장을 가리킨다 | 확정 |
| DOC-D16 | 하 | `docs/review/README.md:27`, `:123-128` | "8b~18단계와 시험 입력(base15·base16)"에 base17이 없고, 후속 작업 목록에 OSO_19·OSO_23이 없다 | `tools/wbmerge/chain.py:62-63` | base17과 빠진 후속 작업을 넣는다 | 확정 |
| DOC-D17 | 하 | `docs/dfes/README.md` | `## 출처` 절이 없고 설치 상태 언급이 없다 | `CLAUDE.md` 5-2(꼬리말 `## 출처`). 목차 문서라 적용 여부는 판단 대상 | 목차 문서 예외를 `CLAUDE.md`에 적거나 출처 절을 넣는다 | 추정 |
| DOC-D18 | 중 | `CLAUDE.md` 0절 문서 표 | 문서 표에 `HANDOFF.md`, `docs/<모드>/`, `docs/review`, 빌드 체인(`tools/wbmerge/README.md`)이 없어 새 세션이 규칙 문서만으로는 인계 문서에 닿지 못한다 | `CLAUDE.md` 0절 표의 8개 행 | 0절 표에 `HANDOFF.md`와 모드 문서 폴더를 넣는다 | 확정 |
| DOC-D19 | 하 | `CLAUDE.md` 9절 | "`main`과 `develop`에 직접 커밋하지 않는다"와 달리 develop 직접 커밋이 2건 있다(모두 문서 커밋) | `git log --first-parent develop`의 `77febea`(2026-11-29), `beb9288`(2026-11-27) | 기록만 남긴다(되돌릴 필요 없음) | 확정 |
| DOC-D20 | 하 | `docs/backup-rollback.md`(백업 이름 규칙) ↔ `HANDOFF.md:40` | 규칙은 `<game-slug>_backup_YYYYMMDD_HHMM`, 실제는 `backup\<작업>_<YYYY-MM-DD>` | `backup\` 폴더 이름 전부가 뒤 형식 | 규칙 문서를 실제 형식에 맞추거나 게임 문서에 예외를 적는다 | 확정 |
| DOC-D21 | 하 | `games/mount-blade-warband.md:5`, `:120-123`, `:173-187`, `:189` | "마지막 갱신: 2026-12-02"인데 `:124-127`·`:169-171`에 2026-12-03 항목이 있다. `:120-123` 표 행의 칸 수가 모자란다. 6절 관련 문서에 `reports`의 정리 문서 3개와 `docs/oso`·`omcs`·`dfes`가 없다. `:189` "## 중립 세력과 왕국 구간"이 6절 뒤에 번호 없이 붙었다 | 같은 파일의 해당 줄 | 갱신일·표·관련 문서를 고치고 마지막 절을 5절 안으로 옮긴다 | 확정 |
| DOC-D22 | 하 | `HANDOFF.md:348` | "2026-12-01 사용자가 바꾼 값 16개"는 지금 `osoconfig.json`과 다시 대조해야 한다 | `osoconfig.json`은 `backup\ei_2026-12-02`(2026-12-02 09:44) 뒤로 키가 123 → 152개(cko·nb·quarters·warhq 29개 추가)로 늘고 값 4개(barracks days2~5: 5/10/15/20 → 3/5/8/10)가 달라졌다. 2026-12-03 06:52 백업부터 지금 값과 같다. 누가 바꿨는지는 판정하지 못했다 | 사용자 값인지 확인한 뒤 서술을 고친다 | 추정 |

### 3-2. 코드 결함

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| BLD-C01 | 상 | `tools/build_complete.ps1:162-165` | 8b단계가 `ic_od.brf`·`ic_od.dds`를 결과 폴더로 복사하지 않는다. 전체 빌드 결과의 `module.ini`는 `load_mod_resource = ic_od`를 갖는데 BRF와 텍스처가 없게 된다 | 복사 목록이 `'meshes.txt', 'module.ini', 'Resource\ic_ui.brf', 'Textures\ic_ui.dds'`뿐. `tools/wbmerge/ui_icons.py:96-99`는 `ic_od`를 만들고 `module.ini`에 줄을 쓴다. 자원 존재 검사는 7단계(`build_complete.ps1:109-115`)뿐이라 걸리지 않는다. 마지막 커밋 `dd604bc`는 `ic_od`를 넣은 `e092bbe`보다 앞 | 복사 목록에 `Resource\ic_od.brf`·`Textures\ic_od.dds`를 넣고, 마지막에 `load_mod_resource` 줄 전체의 파일 존재 검사를 한 번 더 한다 | 코드 판독은 확정. 게임에서의 결과(자원 로드 오류)는 실행하지 않아 추정 |
| BLD-C02 | 중 | `tools/build_complete.ps1:231-234`, `tools/wbmerge/latefix.py:108-113` | 14단계 latefix가 스위치와 무관하게 항상 실행되고, 기준선 변수가 최종 목록에 없으면 `SystemExit`로 멈춘다. `-NoOverlay`·`-NoTweaks` 빌드나 `features_selected.txt`·`tweaks_selected.txt`를 비운 빌드는 14단계에서 중단된다 | `var_baseline.txt`에 `pf_` 92개·`ptw_` 80개(채움 31개 제외)가 있고 `build\txt\variables.txt`(오버레이 전)에는 0개. `HANDOFF.md:37-39`·`:175`·`:243`의 `-NoOverlay` 절차와 충돌 | 스위치로 빠진 모드의 접두사는 기준선 검사에서 빼거나, 문서에서 그 절차를 지운다 | 코드 판독은 확정. 실행 확인은 하지 않음 |
| BLD-C03 | 중 | `tools/wbmerge/chain.py:16-17` | 체인 `STEPS`에 `oso_meshes.py` 단계가 없다. 체인으로 만든 `module.ini`에는 `load_mod_resource = oso_ui`가 없고 `oso_ui.brf`도 만들어지지 않는다(`oso_ui` 누락의 근본 원인) | `tools/build_complete.ps1:243-254`는 `oso_patch.py` 뒤에 `oso_meshes.py`를 돌려 `Resource\oso_ui.brf`와 `module.ini`를 복사한다. `chain.py:46`·`:50`은 8단계 상태의 `module.ini`로 덮어쓴다. 설치본은 `build\ps2\res`의 BRF와 손으로 넣은 줄로 맞춰져 있다 | 체인 16단계 뒤에 `oso_meshes.py`를 넣거나, 설치 절차에 "체인 `module.ini`를 그대로 설치하지 않는다"를 적는다 | 확정 |
| BLD-C04 | 중 | `tools/wbmerge/test_oso.py:35`, `test_oso_orders.py:28`, `test_oso_eximp.py:26`, `test_omcs.py:19`, `test_omcs_core.py:13`, `test_dfes.py:13`, `test_ui_icons.py:12`·`:52` | 시험의 기본 입력이 옛 빌드(`build/fa4/base15`·`base16`·`module`, `build/rv11/base15`·`module`)다. 인자 없이 돌리면 현재 코드와 맞지 않는 입력으로 시험한다. `test_ui_icons.py`는 기본 입력으로는 `:52`의 `n != 59` 때문에 반드시 실패한다 | `build\fa4\base15\meshes.txt`·`build\rv11\base15`에는 `mesh_ic_cko` 등 새 아이콘이 0개(`build\ps3\base15`에는 있음). `HANDOFF.md:465`도 기본 입력으로는 실패한다고 적었다. `test_oso.py` docstring은 "기본 build\qst_full2" | 기본 입력을 없애 인자를 필수로 하거나 현재 설치본 폴더 이름을 한 곳(상수)에서 읽게 한다 | 확정 |
| BLD-C05 | 하 | `tools/wbmerge/chain.py:1-6`, `:41` | docstring의 `[--keep]`이 argparse에 없어 주면 오류로 끝난다. "9~18단계만"이라는 설명도 8b(`08_icons`)가 들어간 실제와 다르다 | `chain.py:41`에는 `out`과 `--compare`만 있다 | docstring을 고치거나 `--keep`을 구현한다 | 확정 |
| BLD-C06 | 하 | `tools/wbmerge/chain.py:52-53`, `:66-67` | `mklink /J`가 try/finally 밖에 있고 `rmdir` 결과를 확인하지 않는다. 연결 폴더가 남은 채 출력 폴더를 재귀 삭제하면 연결 대상(게임 폴더 `Data`·`Resource`·`Textures`)이 지워질 수 있다 | 줄 판독. `build\ps3\module`에는 연결이 남아 있지 않음을 확인. `full_iso` 계열의 같은 위험은 문서에 적혀 있다 | 연결 생성부터 try로 감싸고, 지운 뒤 연결이 없는지 확인한다 | 추정 |
| BLD-C07 | 하 | `tools/wbmerge/ui_icons.py:1-5`, `:20-21`, `tools/build_complete.ps1:6`, `:161`, `:177` | 낡은 주석. `ui_icons.py`는 "그림 4장, 64개"와 `sheet7.jpg`를 말하지만 `icons` 폴더에는 `sheet1~6.jpg`뿐이고 `ic_od` 12개는 모두 `sheet6.jpg`에서 나온다. `build_complete.ps1` 사용법 줄에 `-NoOmcs`·`-NoDfes`가 없고 "meshes.txt 끝에 64개", 경로 오타 `tools\wbmergeeatures_layout.json`이 있다 | `tools/wbmerge/ui_icons.py:98`(`('sheet6.jpg',)`), `tools/wbmerge/icons` 목록 | 주석을 현재 값으로 고친다 | 확정 |
| BLD-C08 | 하 | `tools/wbmerge/runall.sh:1`, `:2`, `:8` | 저장소 경로가 고정이고, `$1`·`$2`에 따옴표가 없어 공백 있는 경로에서 깨진다. `test_uis.py`·`test_qualis_stack.py`·`test_ptw_tweaks.py`·`test_core.py`·`test_tree_cfg.py` 5건은 인자 없이 돌아 `$2`와 무관한 고정 입력(`build\tweaks_build`·`features_build`·`qst_pre15`, 2026-11-28~29)을 쓴다. 종합 종료 코드가 없다 | `runall.sh:8`, 각 시험의 기본 입력 | 5건에 현재 단계 출력을 넘기고 `summary.txt`의 실패 수로 종료 코드를 낸다 | 확정 |
| BLD-C09 | 하 | `tools/port.ps1:1` | 기본 `-SrcDir`가 지금 없는 모듈 `Modules\Prophesy of Pendor Unified`다 | 게임 `Modules`에는 Napoleonic Wars·Native·Prophesy of Pendor Complete·Viking Conquest·pandol뿐. `build_complete.ps1:86`은 인자를 명시해 부르므로 전체 빌드에는 영향 없음 | 기본값을 없애 필수 인자로 한다 | 확정 |

### 3-3. 시험 공백·게임 미확인

| ID | 항목 | 출처 문서 | 지금도 유효한가 | 확인 방법 제안 |
| --- | --- | --- | --- | --- |
| BLD-T01 | 전체 빌드(1~18단계) 재현. 마지막 재현은 2026-12-01의 1~17단계(`build\full_iso3`)이고, 18단계·`ic_od`(OSO_20)·OSO_18~23을 넣은 전체 빌드는 돌린 적이 없다 | `HANDOFF.md:370`, `:378` | 유효. BLD-C01 때문에 지금 돌리면 `ic_od` 파일이 빠진다 | BLD-C01을 고친 뒤 격리 사본에서 `build_complete.ps1`을 한 번 돌리고 txt 34개를 `build\ps3\module`과, `module.ini` 자원 줄을 설치본과 비교 |
| BLD-T02 | `-NoOverlay`·`-NoPctf`·`-NoTweaks`·`-NoUis`·`-NoQualisStack`·`-NoOso`·`-NoOmcs`·`-NoDfes` 스위치 빌드는 시험이 없다 | `HANDOFF.md:37-39` | 유효. BLD-C02로 일부는 14단계에서 멈춘다 | 스위치별 한 번씩 빌드가 끝나는지만 확인하거나, 쓰지 않는 스위치를 지운다 |
| BLD-T03 | `runall.sh` 40건 밖의 시험 10건을 한 번에 돌리는 수단이 없다: `test_oso_eximp.py`·`test_oso_orders.py`·`test_oso_cheat.py`·`test_oso_sets.py`·`test_oso_gmq.py`·`test_oso_pick.py`·`test_oso_preset.py`(인자 `<base15>`), `test_omcs_preset.py`(`<base16>`), `test_dfes.py`(`<base17>`, `NOMUT=1` 또는 `FULL=1 PART=10,0`~`10,9`), `test_ui_icons.py`(`<module>`) | `HANDOFF.md:399`, `:412-413`, `:450`, `:465`, `:481`, `:496-498`, `:512-514` | 유효. 합계 50건 가운데 10건은 사람이 인자를 기억해 따로 돌려야 한다 | `runall.sh`에 10건을 넣거나 두 번째 스크립트를 만든다 |
| BLD-T04 | `runall.sh`의 uis·qualis·ptw·pctf core·tree 5건이 현재 빌드가 아니라 2026-11-28~29의 고정 입력으로 돈다 | `tools/wbmerge/runall.sh:8` | 유효(BLD-C08) | 현재 단계 출력(`11_tweaks`·`12_uis`·`15_qualis` 등)을 인자로 넘겨 다시 돌린다 |
| BLD-T05 | `build\ps3` 기준으로 40건이 한 번에 통과한 기록이 없다. `build\ps1\logs\summary.txt`에는 oso `exit=1`·omcs_core `exit=1`이 있고 고친 뒤 따로 통과했다고만 적혀 있다 | `HANDOFF.md:514` | 컨트롤러가 지금 전체 시험을 돌리는 중이라 그 결과로 닫힌다 | 컨트롤러의 `summary.txt`로 확인 |
| BLD-T06 | 이식·동일성 시험(`test_port_items.py`·`test_port_resources.py`·`test_port_features.py`·`test_identity.py`·`test_semantic.py`)의 마지막 기록이 2026-11-20~28이다. `test_port_features.py`는 기본이 전수(수십 분) | `tools/wbmerge/README.md:59`, `HANDOFF.md:59` | 유효. 1~8단계 코드가 그 뒤 바뀌지 않았다면 위험은 낮다 | BLD-T01의 전체 빌드에 묶어 한 번 돌린다(5단계가 `test_semantic.py`를 실행) |
| BLD-T07 | `test_ui_icons.py`가 새 화면의 기능 아이콘과 DFES 아이콘을 검사하지 않는다. `NEED`에 `prsnt_oso_eximp`·`oso_gmq`·`oso_pick`·`oso_presets`·`oso_preset_edit`·`oso_training`·`oso_report`, `prsnt_omcs_list`·`omcs_lords`·`omcs_fief`·`omcs_gpick`·`omcs_gorder`·`omcs_loyal`, `prsnt_pctf_help`·`pctf_preview` 항목이 없고(제목 아이콘만 검사), 접두사 필터로 DFES 화면이 빠지며 `ALL`에 `ic_dfes` 16개가 없다 | `tools/wbmerge/test_ui_icons.py:14-28`, `:34` | 유효 | 화면별 기대 아이콘을 채우거나, 디자인 검수의 화면 전수 확인으로 대신한다 |
| BLD-T08 | 체인 출력의 자원 쪽(`module.ini` 자원 줄, BRF·DDS 존재)을 검사하는 수단이 없다. `chain.py`는 `validate.py`도 돌리지 않는다 | `tools/wbmerge/chain.py:68-72`(설치본에만 있는 자원 줄을 경고만 함) | 유효(BLD-C03) | 체인 끝에 `load_mod_resource` 줄과 파일 존재를 대조하는 검사를 넣는다 |
| DOC-T01 | FIX-3(머리 소품) 적용 뒤 실제 모습과 장시간 전투 | `HANDOFF.md:111` | 유효(뒤 절에서 확인 기록을 찾지 못함) | 시험 세이브에서 해당 병종이 있는 전투 한 번 |
| DOC-T02 | 이식 무기·갑옷의 효과 발동 | `HANDOFF.md:112` | 유효 | 해당 아이템을 들고 전투에서 발동 조건 재현 |
| DOC-T03 | 토너먼트(새 게임 시작은 뒤 절에서 여러 번 확인돼 부분 해소) | `HANDOFF.md:113` | 토너먼트만 유효 | 도시에서 토너먼트 한 번 참가 |
| DOC-T04 | 상점 구매와 품목 비율 | `HANDOFF.md:114` | 유효 | 도시 상점 3곳의 품목 구성 확인과 구매 한 번 |
| DOC-T05 | 메모리 사용량(장시간) | `HANDOFF.md:115` | 유효 | 한 시간 이상 진행하며 작업 관리자 값 기록 |
| DOC-T06 | 캠프·행동 메뉴 항목이 화면을 넘치는지. 지금 `menu_camp` 19개, `menu_camp_action` 19개, `menu_town` 30개 | `HANDOFF.md:117` | 유효. OSO·OMCS·DFES가 항목을 더한 뒤라 다시 봐야 한다 | 야영 메뉴와 행동 메뉴를 열어 마지막 항목이 보이는지 확인 |
| DOC-T07 | 기존 세이브의 장기 진행(목록 끝 추가 뒤 호환) | `HANDOFF.md:22` | 유효 | sg04로 게임 내 수십 일 진행 |
| DOC-T08 | rv10 직후 게임이 시작되지 않았던 원인 | `HANDOFF.md:385` | 유효(원인 미상으로 남음, 재발 기록 없음) | 재발하면 `rgl_log.txt`를 보존 |
| DOC-T09 | 나무·바위 충돌 누락과 텍스처 6개 경고(문서가 미해결·기존 문제로 적은 알려진 한계) | `HANDOFF.md:118-119` | 유효. 알려진 한계라 결함은 아니고 게임 확인 계획에서는 뺄 수 있다 | 볼 경우 야전 한 번과 `rgl_log.txt`의 경고 줄 확인 |
| DOC-T10 | 게임 문서의 미확인 표기 | `games/mount-blade-warband.md:53`, `:72`, `:93`, `:105-106`, `:119`, `:130`, `:147`, `:151`, `:159` | 판정하지 않음(모드별 엔진 사실이 섞여 있어 담당 단위 확인 필요) | 각 줄을 담당 단위의 3-3과 대조 |
| DOC-T11 | `HANDOFF.md`의 모드별 미확인 표기 줄(내용 판정은 담당 단위 몫이라 줄 번호만 넘긴다) | `HANDOFF.md:25`, `:94`, `:122-125`, `:127-128`, `:141`, `:143`, `:146`, `:149-150`, `:170-172`, `:184`, `:189`, `:191-192`, `:194`, `:196`, `:198`, `:241`, `:271`, `:295`, `:327`, `:353`, `:371`, `:380`, `:415`, `:433`, `:466`, `:484`, `:500`, `:516`, `:541` | 판정하지 않음 | 컨트롤러가 U1~U8의 3-3과 줄 번호로 대조해 빠진 줄이 없는지 확인 |

### 3-4. 정리 후보

| ID | 대상 | 이유 |
| --- | --- | --- |
| BLD-X01 | `tools/verify_port.ps1`, `tools/apply.ps1`, `tools/pctf/proto_patch.py`(git 추적) | 어떤 `.md`에서도 언급되지 않는다. `verify_port.ps1`은 다른 세션의 임시 폴더 경로와 지금 없는 모듈(`Prophesy of Pendor Unified`·`Custom`)을 하드코딩했다 |
| BLD-X02 | `tools/wbmerge/logs/`(6개), `tools/l10n/logs/`(2개) — 2026-11-20 로그(git 추적) | 문서가 참조하는 것은 `complete_txt_sha256.txt` 하나(`HANDOFF.md:38`)뿐이고 그 해시도 2026-11-20 기준이다 |
| BLD-X03 | 디스크의 `.omc` 6곳(저장소 루트, `docs/oso`, `reports`, `tools/pctf`, `tools/wbmerge`, `tools/wbmerge/third_party/wreck`)과 `__pycache__` | git에는 추적되지 않는 도구 상태 폴더. 지워도 된다 |
| BLD-X04 | `build\`(511개 항목: 폴더 426, 파일 85) 가운데 문서가 이미 정리 후보로 적은 것 — `rv0_*`~`rv10`, `rv11_bp*`, `rv_old`, `rv_probe`, `full_iso*`, `ui_work*`, `dfes_1`~`dfes_14`, 판정 빌드, `fa1`~`fa3`, `rv12`, `rv12h` | `HANDOFF.md:386`·`:402`·`:437`의 목록. `full_iso*`에는 junction이 있어 그냥 지우면 연결 대상이 지워질 수 있으므로 연결부터 `rmdir`로 푼다 |
| BLD-X05 | `build\`에서 문서의 정리 후보에도 남길 것에도 없는 OSO_19~23 작업 폴더 — `od1`~`od8`, `od1_probe`, `od1_tests`, `od_impl`, `od_logs`, `od_review`, `gq1`~`gq6`, `gq*_runall`, `gq_fix`, `gq_impl`, `gq_review`, `pk1`, `pk2`, `pk2_runall`, `pk_impl`, `ps1`, `ps_base`, `ch_lay`, `rw_impl`, `rw_review`, 파일 `build\omcs_s5.py` | 설치본(`ps3`)과 `ps2\res`가 있으면 필요 없다. 지우기 전에 DOC-D10의 '남길 것'(`txt`, `ps3`, `ps2\res`, `tweaks_build`, `features_build`, `qst_pre15`, `pctf_build`, `pandol_overlay`, `pandol_audit`, `pctf_tree`, `wiki`, `ui_review`, 이번 검수의 `final`)을 먼저 확정한다 |
| BLD-X06 | 게임 모듈 폴더의 `.omc\state`(파일 4개)와 `languages\en\ui.csv.bak` | 게임이 읽지 않는 군더더기. 게임 폴더 변경이라 사용자 확인 뒤에 지운다 |
| BLD-X07 | WSE 폴더(`…\Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete`)의 시험 잔재 — `dfesprobe1`~`6.json`, `dfesq1`~`9.json`, `omcsprobe.json`·`omcsprobe2`~`13.json`, `omcsp34a.json`·`omcsp34b.json`, `pctfproto.wsedict`, `osoexport1.json`, `ososet0.json`+`ososetindex.json`, `osopreset.json`의 시험 프리셋("test immortal" 등), `pctfshared1.json`("궁수 실험")·`pctfshared2.json`("AAAA")과 `pctfindex.json`의 해당 항목 | 탐침·시험이 남긴 파일. 남길 것은 `osoconfig.json`, `omcsconfig.json`, `pctfindex.json`, `pctfshared.json`, `pctfshared3.json`·`pctfshared4.json`(불사조 군단). 문서 폴더는 쓰기 보호가 걸려 있어 사용자가 탐색기로 지운다. `ososet0`·`osoexport1`·`osopreset`이 사용자 것인지는 지우기 전에 확인한다 |
| BLD-X08 | WSE2 문서 루트의 모듈 이름 폴더 `oso_wprobe`(`module_config.ini`와 빈 `Savegames`) | 쓰기 탐침이 남긴 폴더로 보인다(추정). 같은 자리의 `pandol` 폴더에는 `sg00.sav`가 있어 건드리지 않는다 |
| BLD-X09 | `HANDOFF.md`의 5-11~5-15절 "새 세션 시작점"과 3절의 낡은 수치 행 | DOC-D01·D06. 시작점은 최신 절 하나만 두고 앞 절은 이력으로 내린다 |

## 4. 화면 목록

지금 빌드(`build\ps3\module\presentations.txt`)의 presentation은 133개다. 지시의 비교 기준인 `build\ps3\08_icons`에는 `presentations.txt`가 없어(8b단계는 메시와 `module.ini`만 쓴다) 오버레이 전 전체 빌드 출력인 `build\txt\presentations.txt`(61개)를 원본 기준으로 삼고, 단계 폴더(`09_pctf` → `18_dfes`)의 이름 집합 차이로 단계를 붙였다. 모든 단계가 목록 끝에만 추가하고 앞 순서를 보존한다. 원본 61 + 모드 72(PCTF 13, pandol 기능 7, Pendor Tweaks 1, UIS 1, 쿠알리스 1, OSO 22, OMCS 24, DFES 3) = 133.

진입 경로와 게임 확인 여부는 단계 공통으로 문서에 적힌 것만 옮겼다. 화면별 세부 진입 버튼과 확인 여부는 모드 담당 단위의 4절이 기준이다. 칸에 "이름 뜻"이라고 적은 것은 화면 이름에서 읽은 뜻일 뿐 확인한 경로가 아니다.

### 4-1. 원본 화면 61개(번호 0~60, 모드가 만들지 않음)

`prsnt_game_credits`, `prsnt_game_profile_banner_selection`, `prsnt_game_custom_battle_designer`, `prsnt_game_multiplayer_admin_panel`, `prsnt_multiplayer_welcome_message`, `prsnt_multiplayer_team_select`, `prsnt_multiplayer_troop_select`, `prsnt_multiplayer_item_select`, `prsnt_multiplayer_message_1`, `prsnt_multiplayer_message_2`, `prsnt_multiplayer_message_3`, `prsnt_multiplayer_round_time_counter`, `prsnt_multiplayer_team_score_display`, `prsnt_multiplayer_flag_projection_display`, `prsnt_multiplayer_flag_projection_display_bt`, `prsnt_multiplayer_destructible_targets_display`, `prsnt_multiplayer_respawn_time_counter`, `prsnt_multiplayer_stats_chart`, `prsnt_multiplayer_stats_chart_deathmatch`, `prsnt_multiplayer_escape_menu`, `prsnt_multiplayer_poll_menu`, `prsnt_multiplayer_show_players_list`, `prsnt_multiplayer_show_maps_list`, `prsnt_multiplayer_show_factions_list`, `prsnt_multiplayer_show_number_of_bots_list`, `prsnt_multiplayer_poll`, `prsnt_tutorial_show_mouse_movement`, `prsnt_name_party`, `prsnt_name_old_ruins`, `prsnt_name_stronghold`, `prsnt_name_kingdom`, `prsnt_set_vassal_title`, `prsnt_name_order`, `prsnt_banner_selection`, `prsnt_custom_banner`, `prsnt_banner_charge_positioning`, `prsnt_banner_charge_selection`, `prsnt_banner_background_selection`, `prsnt_banner_flag_type_selection`, `prsnt_banner_flag_map_type_selection`, `prsnt_color_selection`, `prsnt_marshall_selection`, `prsnt_battle`, `prsnt_sliders`, `prsnt_arena_training`, `prsnt_retirement`, `prsnt_budget_report`, `prsnt_game_before_quit`, `prsnt_multiplayer_duel_start_counter`, `prsnt_achievement_report`, `prsnt_achievement_notify`, `prsnt_order_founded`, `prsnt_victory_screen_simple`, `prsnt_group_photo`, `prsnt_world_map`, `prsnt_mod_options`, `prsnt_faction_troop_trees`, `prsnt_fade_from_black`, `prsnt_troop_ratio_bar`, `prsnt_killcount`, `prsnt_killcount_and_troop_ratio_bar`.

모드 단계가 내용을 고친 원본 화면(디자인 검수에서 함께 볼 것):

| 원본 화면 | 고친 단계 |
| --- | --- |
| `prsnt_killcount_and_troop_ratio_bar` | 9(PCTF) |
| `prsnt_mod_options` | 10(pandol 기능), 11(Pendor Tweaks), 16(OSO) |
| `prsnt_budget_report` | 11(Pendor Tweaks) |
| `prsnt_set_vassal_title`, `prsnt_banner_selection`, `prsnt_marshall_selection`, `prsnt_retirement` | 17(OMCS), 18(DFES) |
| `prsnt_world_map` | 18(DFES) |

모드 화면 가운데 뒤 단계가 다시 고친 것: `prsnt_pctf_equip`(10단계), `prsnt_relations_with_factions`·`prsnt_relations_with_lords_by_faction`·`prsnt_faction_relations_report`(17·18단계), `prsnt_oso_settings`·`prsnt_oso_cheat`(17단계).

### 4-2. 모드 화면 72개

| 화면(presentation·메뉴 이름) | 진입 경로 | 생성기 파일 | 문서상 게임 확인 여부 |
| --- | --- | --- | --- |
| **9단계 PCTF(번호 61~73, 13개)** | | | |
| `prsnt_pctf_workshop` | 야영 → 행동 → `병종 공방 (PCTF)` → `PCTF 열기` | `tools/pctf/core_patch.py`, `tools/pctf/pctf_screens.py` | 확인(`docs/review/README.md` 6절 "PCTF 13화면") |
| `prsnt_pctf_main` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_trees` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_editor` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_upgrade` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_stats` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_recruit` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_check` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_help` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_presets` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_settings` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_preview` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_pctf_equip` | 위와 같음 | 위와 같음(10단계가 다시 고침) | 확인(위와 같음) |
| **10단계 pandol 기능(74~80, 7개)** | | | |
| `prsnt_mini_map` | 전투 중 표시(추정) | `tools/wbmerge/port_features.py`, `features.json`(pandol 원본 이식) | 미확인(`HANDOFF.md` 5-2절) |
| `prsnt_relations_with_factions` | 야영 → 행동 → `세력 관계 보기` | 위와 같음 | 확인(`HANDOFF.md:190` 화면 3종) |
| `prsnt_relations_with_lords_by_faction` | 위와 같음 | 위와 같음 | 확인(위와 같음) |
| `prsnt_relations_with_factions_by_faction` | 위와 같음 | 위와 같음 | 화면 3종에 드는지 문서로는 가릴 수 없음(추정: 미확인) |
| `prsnt_faction_relations_report` | 위와 같음 | 위와 같음 | 확인(`HANDOFF.md:190`) |
| `prsnt_set_lord_title` | 문서로 확인하지 못함(U2 4절 기준) | 위와 같음 | 임시 메뉴로만 확인, 실제 왕국에서는 미확인(`HANDOFF.md:192`) |
| `prsnt_pf_settings` | 모드 설정 → `pandol 기능` | `tools/wbmerge/pf_settings.py` | 확인 |
| **11단계 Pendor Tweaks(81, 1개)** | | | |
| `prsnt_ptw_settings` | 모드 설정 → `Pendor Tweaks` | `tools/wbmerge/ptw_tweaks.py` | 확인 |
| **12단계 UIS(82, 1개)** | | | |
| `prsnt_uis_main` | 야영 → 행동 → `전체 아이템 상점`. OSO 마구간·보급·무기고에서도 열림 | `tools/wbmerge/uis_patch.py` | 확인 |
| **15단계 쿠알리스 보석 주머니(83, 1개)** | | | |
| `prsnt_qgp_take_out` | 야영 → 행동 맨 위 항목, 도시 메뉴 | `tools/wbmerge/qualis_stack.py` | 확인 |
| **16단계 OSO(84~105, 22개)** | | | |
| `prsnt_oso_hq` | 요새 메뉴 → `기사단 본부` | `tools/wbmerge/oso_patch.py`, `oso_screens.py`(이름은 `oso_const.py`) | 확인(`docs/review/README.md` 6절 "OSO 12종 + 설정". 12종이 어느 화면인지는 그 문서 기준) |
| `prsnt_oso_settings` | 모드 설정 → `기사단 요새` | 위와 같음(17단계가 다시 고침) | 확인(위와 같음) |
| `prsnt_oso_recruit` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위 12종 범위(화면별 대응은 추정) |
| `prsnt_oso_finance` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위와 같음 |
| `prsnt_oso_promote` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위와 같음 |
| `prsnt_oso_garrison` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위와 같음 |
| `prsnt_oso_facility` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위와 같음 |
| `prsnt_oso_training` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위와 같음 |
| `prsnt_oso_storage` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위와 같음 |
| `prsnt_oso_patrol` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위와 같음 |
| `prsnt_oso_config` | 모드 설정 → `기사단 요새` → 설정 파일 | 위와 같음 | 위와 같음 |
| `prsnt_oso_orderpatrol` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준, 이름 뜻: 기사단 순찰대) | 위와 같음 | 위와 같음 |
| `prsnt_oso_report` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위와 같음 |
| `prsnt_oso_stock` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준) | 위와 같음 | 위와 같음 |
| `prsnt_oso_eximp` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준, 이름 뜻: 내보내기·가져오기) | `tools/wbmerge/oso_eximp.py` | 확인(`HANDOFF.md:414`) |
| `prsnt_oso_orders` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준, 이름 뜻: 기사단 목록) | `tools/wbmerge/oso_orders.py` | 확인(`HANDOFF.md:451`) |
| `prsnt_oso_cheat` | 모드 설정 → `기사단 요새` → 치트 | `tools/wbmerge/oso_cheat.py`(17단계가 다시 고침) | 확인(`HANDOFF.md:466`, `od7`까지) |
| `prsnt_oso_sets` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준, 이름 뜻: 병종 세트) | `tools/wbmerge/oso_sets.py` | 확인(`HANDOFF.md:466`, `od7`까지) |
| `prsnt_oso_gmq` | 모드 설정 → `기사단 요새` → 기사단 관계와 퀘스트 | `tools/wbmerge/oso_gmq.py` | 확인(`HANDOFF.md:482`) |
| `prsnt_oso_pick` | 문서로 확인하지 못함(U6 4절 기준). 선택 창으로 보임(추정) | `tools/wbmerge/oso_pick.py` | 확인(`HANDOFF.md:499`) |
| `prsnt_oso_presets` | 요새 메뉴 → `기사단 본부` 안(세부 경로는 U5·U6 4절 기준, 이름 뜻: 순찰대·군대 프리셋) | `tools/wbmerge/oso_preset.py` | 확인(`HANDOFF.md:515`) |
| `prsnt_oso_preset_edit` | `prsnt_oso_presets`에서 여는 것으로 보임(추정) | `tools/wbmerge/oso_preset.py` | 확인(`HANDOFF.md:515`) |
| **17단계 OMCS(106~129, 24개)** | | | |
| `prsnt_omcs_hq` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 지휘관 본부(OMCS 첫 화면) | `tools/wbmerge/omcs_ui.py` | 확인(`docs/review/README.md` "OMCS 20종". 20종이 어느 화면인지는 그 문서 기준) |
| `prsnt_omcs_settings` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 모드 설정 | `tools/wbmerge/omcs_ui.py` | 위 20종 범위(화면별 대응은 추정) |
| `prsnt_omcs_config` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 설정 파일 | `tools/wbmerge/omcs_ui.py` | 위와 같음 |
| `prsnt_omcs_list` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 지휘관 목록 | `tools/wbmerge/omcs_ui_cmd.py` | 위와 같음 |
| `prsnt_omcs_recruit` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 지휘관 영입 | `tools/wbmerge/omcs_ui_cmd.py` | 위와 같음 |
| `prsnt_omcs_detail` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 지휘관 상세 | `tools/wbmerge/omcs_ui_cmd.py` | 위와 같음 |
| `prsnt_omcs_budget` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 예산 | `tools/wbmerge/omcs_ui_army.py` | 위와 같음 |
| `prsnt_omcs_armies` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 군대 목록 | `tools/wbmerge/omcs_ui_army.py` | 위와 같음 |
| `prsnt_omcs_army` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 군대 상세 | `tools/wbmerge/omcs_ui_army.py` | 위와 같음 |
| `prsnt_omcs_compose` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 군대 편성 | `tools/wbmerge/omcs_ui_army.py` | 위와 같음 |
| `prsnt_omcs_orders` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 명령 | `tools/wbmerge/omcs_ui_order.py` | 위와 같음 |
| `prsnt_omcs_target` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 명령 대상 선택 | `tools/wbmerge/omcs_ui_order.py` | OSO_22 뒤로는 해석기 확인만(`HANDOFF.md:500`) |
| `prsnt_omcs_ai` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 지휘관 AI 설정 | `tools/wbmerge/omcs_ai.py` | 위 20종 범위(추정) |
| `prsnt_omcs_gear` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 지휘관 장비 | `tools/wbmerge/omcs_gear.py` | 위와 같음 |
| `prsnt_omcs_lords` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 영주 목록 | `tools/wbmerge/omcs_lord.py` | 위와 같음 |
| `prsnt_omcs_lord` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 영주 상세 | `tools/wbmerge/omcs_lord.py` | 위와 같음 |
| `prsnt_omcs_fief` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 영지 배정 | `tools/wbmerge/omcs_lord.py` | 배정 버튼과 확인 팝업 일부를 못 봄(`docs/review/README.md` 7절) |
| `prsnt_omcs_groups` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 군단 목록 | `tools/wbmerge/omcs_group.py` | 위 20종 범위(추정) |
| `prsnt_omcs_group` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 군단 상세 | `tools/wbmerge/omcs_group.py` | 위와 같음 |
| `prsnt_omcs_gpick` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 군단 구성원 선택 | `tools/wbmerge/omcs_group.py` | 20종에 드는지 미확인(추정) |
| `prsnt_omcs_gorder` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 군단 명령 | `tools/wbmerge/omcs_group.py` | 위와 같음 |
| `prsnt_omcs_council` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 작전 회의 | `tools/wbmerge/omcs_group.py` | 위와 같음 |
| `prsnt_omcs_rank` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 계급 | `tools/wbmerge/omcs_growth.py` | 위와 같음 |
| `prsnt_omcs_loyal` | 문서로 확인하지 못함(U7 4절 기준). 이름 뜻: 충성도 | `tools/wbmerge/omcs_growth.py` | 위와 같음 |
| **18단계 DFES(130~132, 3개)** | | | |
| `prsnt_dfes` | 야영 → 행동 → `중립 세력 국가화` | `tools/wbmerge/dfes_ui.py` | 확인(`docs/dfes` DFES_05). 목록 바탕은 못 봄(`HANDOFF.md:484`) |
| `prsnt_dfes_detail` | `prsnt_dfes`에서 여는 것으로 보임(추정) | `tools/wbmerge/dfes_ui.py` | 확인(위와 같음) |
| `prsnt_dfes_settings` | 문서로 확인하지 못함(U8 4절 기준) | `tools/wbmerge/dfes_ui.py` | 확인(위와 같음) |

OMCS 24개 가운데 재검수가 본 것은 20종이라 4개는 재검수 범위 밖이다. 어느 4개인지는 `docs/review/README.md`와 U7의 4절로 가려야 한다. PCTF 13 + OSO 22 + OMCS 24 = 59는 `test_ui_icons.py:52`의 기대값과 같다.

## 5. 검수하지 못한 것과 이유

- **실행 확인 전부**: 시험·빌드·생성기·게임을 돌리지 않는 것이 이번 규칙이다. BLD-C01(전체 빌드에서 `ic_od` 파일 누락)과 BLD-C02(`-NoOverlay` 빌드 중단)는 코드 판독으로만 확정했고 실제 빌드 결과와 게임에서의 증상은 보지 못했다.
- **`build\ps3\08_icons`와의 화면 비교**: 그 폴더에 `presentations.txt`가 없어 `build\txt\presentations.txt`를 원본 기준으로 썼다. `build\txt`가 오버레이 전 전체 빌드 출력이라는 것은 `chain.py`의 입력 경로와 화면 수(61개)로 판단했다.
- **화면별 진입 경로와 게임 확인 여부**: 단계 공통 서술만 옮겼다. OSO "12종"과 OMCS "20종"이 정확히 어느 화면인지, 화면별 버튼 경로는 모드 담당 단위(U1~U8)와 디자인 검수 몫이다.
- **모드별 문서 본문과 생성기 본문**: 다른 단위 범위라 읽지 않았다. `HANDOFF.md`의 모드별 미확인 표기(DOC-T11)와 `games` 문서의 미확인 표기(DOC-T10)는 줄 번호만 모았고 지금도 유효한지는 판정하지 않았다.
- **`osoconfig.json` 값 변경의 주체**(DOC-D22): 백업과의 차이만 확인했다. 사용자가 바꾼 것인지 시험이 바꾼 것인지는 파일로 가릴 수 없다.
- **WSE·세이브 폴더의 파일 내용**: 이름·크기·시각과 작은 색인 파일(`ososetindex.json`, `pctfindex.json`, `osopreset.json`)만 읽었다. 세이브 파일 안의 내용은 보지 않았다.
- **`runall.sh` 40건의 현재 통과 여부**(BLD-T05): 컨트롤러가 돌리는 중이라 결과를 보지 않았다.
- **main 병합 충돌**: `git merge-tree --write-tree`의 계산 결과(충돌 없음)만 확인했다. 실제 병합은 하지 않았다.
- **`chain.py`의 연결 폴더 삭제 위험**(BLD-C06): 실패 상황을 재현하지 않아 추정으로 남겼다.

## 출처

- 저장소 문서: `HANDOFF.md`, `CLAUDE.md`, `games/mount-blade-warband.md`, `tools/wbmerge/README.md`, `docs/oso/README.md`, `docs/omcs/README.md`, `docs/dfes/README.md`, `docs/review/README.md`
- 저장소 코드: `tools/build_complete.ps1`, `tools/wbmerge/chain.py`, `tools/wbmerge/ui_icons.py`, `tools/wbmerge/oso_meshes.py`, `tools/wbmerge/latefix.py`, `tools/wbmerge/runall.sh`, `tools/wbmerge/test_ui_icons.py`
- 빌드 산출물: `build\ps3`(단계 폴더와 `module`), `build\ps2\res`, `build\txt`
- 설치 상태: 게임 폴더 `Modules\Prophesy of Pendor Complete`, WSE 폴더와 Savegames 폴더(2026-12-04 읽음)
