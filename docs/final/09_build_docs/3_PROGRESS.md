# 빌드 체인·공통 도구·인계 문서 전반 최종 검수 진행 기록

Dec 04, 2026 · @claude

`2_WORK.md`의 지적(코드 9건, 문서 22건, 시험·게임 미확인 19건, 정리 후보 9건)을 이 세션이 다시 확인해 판정한 기록이다. 수정 왕복은 3절에 이어 적는다.

## 1. 시간순 기록

| 때 | 일 |
| --- | --- |
| 2026-12-04 | 검수자가 `2_WORK.md` 작성(읽기 전용) |
| 2026-12-04 | 전체 시험 40건 통과(`build\final\base_logs`), 묶음 밖 시험 11건 통과·4건은 인자가 필요한 1~8단계 시험이라 범위 밖(`build\final\extra_logs`) |
| 2026-12-04 | 게임에서 전 화면 캡처(`build\final\screens`, 97장). 세이브 3개·WSE 파일 43개는 게임 전과 같음 |
| 2026-12-04 | 지적 판정(2절) |
| 2026-12-04 | 수정 지시서 1 재확인 통과, `docs/final-audit`에 병합. 남긴 코드 지적 재판정(3절) |
| 2026-12-04 | 수정 지시서 5 재확인 통과, `docs/final-audit`에 병합(3절) |

## 2. 판정

확인 방법: `직접`은 이 세션이 인용된 코드 줄이나 설치본 txt·게임 캡처를 직접 대조한 것, `인용`은 검수자가 적은 `파일:줄` 근거를 받아들인 것이다. `인용` 항목은 수정 세션이 고치기 전에 재현 시험을 쓰고, 이 세션이 diff에서 다시 본다.

### 2-1. 코드 결함

| ID | 심각도 | 내용 | 판정 | 확인 | 조치 | 사유 |
| --- | --- | --- | --- | --- | --- | --- |
| BLD-C01 | 상 | 8b단계가 `ic_od.brf`·`ic_od.dds`를 결과 폴더로 복사하지 않는다. 전체 빌드 결과의 `module.ini`는 `load_mod_resourc… | 확정 | 직접 | FIX-1 |  |
| BLD-C02 | 중 | 14단계 latefix가 스위치와 무관하게 항상 실행되고, 기준선 변수가 최종 목록에 없으면 `SystemExit`로 멈춘다. `-NoOverlay`·`-NoT… | 확정 | 인용 | 수정(FIX-5) | `-NoOverlay`·`-NoTweaks` 빌드는 FIX-4 뒤로 지원하지 않는다. 문서를 그렇게 고친다(PTW-D04, DOC-D02). 처음 판정은 남김, 2026-12-04 사용자 지시로 수정 대상이 됨(`../11_fix/FIX_ORDER_5.md`) |
| BLD-C03 | 중 | 체인 `STEPS`에 `oso_meshes.py` 단계가 없다. 체인으로 만든 `module.ini`에는 `load_mod_resource = oso_ui`가… | 확정 | 직접 | FIX-1 |  |
| BLD-C04 | 중 | 시험의 기본 입력이 옛 빌드(`build/fa4/base15`·`base16`·`module`, `build/rv11/base15`·`module`)다. 인자… | 확정 | 인용 | FIX-1 |  |
| BLD-C05 | 하 | docstring의 `[--keep]`이 argparse에 없어 주면 오류로 끝난다. "9~18단계만"이라는 설명도 8b(`08_icons`)가 들어간 실제와… | 확정 | 인용 | FIX-1 |  |
| BLD-C06 | 하 | `mklink /J`가 try/finally 밖에 있고 `rmdir` 결과를 확인하지 않는다. 연결 폴더가 남은 채 출력 폴더를 재귀 삭제하면 연결 대상(게임… | 확정 | 인용 | FIX-1 |  |
| BLD-C07 | 하 | 낡은 주석. `ui_icons.py`는 "그림 4장, 64개"와 `sheet7.jpg`를 말하지만 `icons` 폴더에는 `sheet1~6.jpg`뿐이고 `ic… | 확정 | 인용 | FIX-1 |  |
| BLD-C08 | 하 | 저장소 경로가 고정이고, `$1`·`$2`에 따옴표가 없어 공백 있는 경로에서 깨진다. `test_uis.py`·`test_qualis_stack.py`·`te… | 확정 | 인용 | FIX-1 |  |
| BLD-C09 | 하 | 기본 `-SrcDir`가 지금 없는 모듈 `Modules\Prophesy of Pendor Unified`다 | 확정 | 인용 | 수정(FIX-5) | `tools/port.ps1`은 1~8단계 도구로 검수 범위 밖이다. 처음 판정은 남김, 2026-12-04 사용자 지시로 수정 대상이 됨(`../11_fix/FIX_ORDER_5.md`) |

### 2-2. 문서 정합성

| ID | 심각도 | 위치 | 내용 | 판정 | 조치 |
| --- | --- | --- | --- | --- | --- |
| DOC-D01 | 중 | `HANDOFF.md:344`, `:360`, `:393`, `:410`, `:427`, `:429`, `… | '지금 설치본'·'시험 기본 입력'을 `od2` 또는 `fa4`로 적은 곳이 9군데 남아 있다. 5-11~5-16 여섯 절의 제목도 모두 "새 세션 시작점"이다 | 확정(인용) | 최종 문서(이 세션) |
| DOC-D02 | 중 | `HANDOFF.md:37-39` | 2절 '다시 만들기'가 16단계까지만 적혀 있다. 8b·17·18단계, `-NoOmcs`·`-NoDfes`, `chain.py`가 없고 "`-NoOso`는 16… | 확정(인용) | 최종 문서(이 세션) |
| DOC-D03 | 중 | `HANDOFF.md:157`, `:240`, `:272` ↔ `:381`, `:432`, `:122` | 세이브 서술이 서로 다르다. 앞쪽은 "시험은 sg01로만, sg00은 실제 진행 세이브"·"sg00·sg01 불변"·"sg00을 불러오면", 뒤쪽은 "sg00·… | 확정(인용) | 최종 문서(이 세션) |
| DOC-D04 | 하 | `HANDOFF.md:125` | sg02의 "지금 해시는 3B52D1…"이 낡았다 | 확정(인용) | 최종 문서(이 세션) |
| DOC-D05 | 하 | `HANDOFF.md:127` | "WSE 폴더의 빈 `ososetindex.json`(지워도 됨)"이라고 적었지만 지금은 비어 있지 않다 | 확정(인용) | 최종 문서(이 세션) |
| DOC-D06 | 중 | `HANDOFF.md:57`, `:59`, `:70`, `:72`, `:73`, `:80`, `:104` | 3절 도구 표의 수치가 낡았다. 기능 정의 46개(실제 47개, 선택 34개), OMCS 결정 `B1~B22`(실제 B68까지), OSO 결정 `A1~A124`… | 확정(인용) | 최종 문서(이 세션) |
| DOC-D07 | 하 | `HANDOFF.md:348`, `:537`, `:16` | "변수 base 2000 + 174개"(실제 226개), "현재 3114개"(설치본 병종 3,242개), 아이템 2,834개(설치본 `item_kinds1.tx… | 확정(인용) | 최종 문서(이 세션) |
| DOC-D08 | 중 | `HANDOFF.md:513` | 설치본 `build\ps3`에 `Resource\oso_ui.brf`가 있다고 적었지만 그 폴더에는 없다 | 확정(인용) | 최종 문서(이 세션) |
| DOC-D09 | 하 | `HANDOFF.md:521` | 체인 `module.ini`에 `oso_ui` 줄이 빠지는 것을 "설치본에만 있는 줄"이라고만 적어 원인이 드러나지 않는다 | 확정(인용) | 최종 문서(이 세션) |
| DOC-D10 | 중 | `HANDOFF.md:386`, `:402`, `:437` | `build\` '남길 것' 목록(rv11, rv9\res, ui_review, pandol_overlay, wiki, dfes_17, dfes_15, dfes… | 확정(인용) | 최종 문서(이 세션) |
| DOC-D11 | 하 | `HANDOFF.md:3`, `:27`, `:50`, `:52`, `:336` | '마지막 갱신' 한 줄에 전체 이력이 쌓여 읽기 어렵다. 1장 OSO 행에 OSO_19~23이 없다. `build_complete.ps1` 행에 8b·10b단계… | 확정(인용) | 최종 문서(이 세션) |
| DOC-D12 | 하 | `HANDOFF.md:27`, `:352`, `:143` | 백업 범위 `oso_p1`~`oso_p20` 가운데 `oso_p9`·`oso_p10` 폴더가 없다. 게임 모듈 폴더의 `.omc\state` 파일을 1개로 적었… | 확정(인용) | 최종 문서(이 세션) |
| DOC-D13 | 중 | `tools/wbmerge/README.md:32`, `:33`, `:38`, `:59`, `:86` | chain 설명이 "9~17단계 … base15·base16"(18단계·base17 빠짐), "아이콘 64개", `oso_patch.py` 행이 "P1~P20,… | 확정(인용) | FIX-2 |
| DOC-D14 | 중 | `docs/oso/README.md:5`, `:14`, `:55` | 머리말이 OSO_22(`pk2`)까지이고 2절 표에 `OSO_23_PRESETS.md` 행이 없다(파일은 있음). 결정 범위 "A1~A99", 시험 기본 입력… | 확정(인용) | FIX-2 |
| DOC-D15 | 하 | `docs/oso/OSO_16_NEXT.md:7`, `:14`, `docs/omcs/README.md:5`… | 설치본을 `pk2`·`omcs_p25c`·`fa4`·`od2`로 적었다 | 확정(인용) | FIX-2 |
| DOC-D16 | 하 | `docs/review/README.md:27`, `:123-128` | "8b~18단계와 시험 입력(base15·base16)"에 base17이 없고, 후속 작업 목록에 OSO_19·OSO_23이 없다 | 확정(인용) | FIX-2 |
| DOC-D17 | 하 | `docs/dfes/README.md` | `## 출처` 절이 없고 설치 상태 언급이 없다 | 확정(인용) | FIX-2 |
| DOC-D18 | 중 | `CLAUDE.md` 0절 문서 표 | 문서 표에 `HANDOFF.md`, `docs/<모드>/`, `docs/review`, 빌드 체인(`tools/wbmerge/README.md`)이 없어 새 세… | 확정(인용) | 최종 문서(이 세션) |
| DOC-D19 | 하 | `CLAUDE.md` 9절 | "`main`과 `develop`에 직접 커밋하지 않는다"와 달리 develop 직접 커밋이 2건 있다(모두 문서 커밋) | 확정(인용) | 최종 문서(이 세션) |
| DOC-D20 | 하 | `docs/backup-rollback.md`(백업 이름 규칙) ↔ `HANDOFF.md:40` | 규칙은 `<game-slug>_backup_YYYYMMDD_HHMM`, 실제는 `backup\<작업>_<YYYY-MM-DD>` | 확정(인용) | FIX-2 + 최종 문서 |
| DOC-D21 | 하 | `games/mount-blade-warband.md:5`, `:120-123`, `:173-187`, `… | "마지막 갱신: 2026-12-02"인데 `:124-127`·`:169-171`에 2026-12-03 항목이 있다. `:120-123` 표 행의 칸 수가 모자란… | 확정(인용) | 최종 문서(이 세션) |
| DOC-D22 | 하 | `HANDOFF.md:348` | "2026-12-01 사용자가 바꾼 값 16개"는 지금 `osoconfig.json`과 다시 대조해야 한다 | 확정(인용) | 최종 문서(이 세션) |

`최종 문서(이 세션)`은 인계 문서(`HANDOFF.md`)·규칙 문서·게임별 문서를 마지막에 다시 정리할 때 반영한다. `FIX-2`는 문서 정정 지시서로 하위 세션에 넘긴다.

### 2-3. 시험 공백·게임 미확인

19건. 모두 게임에서 다시 볼 수는 없으므로 다음처럼 나눈다.

- 수정으로 바뀌는 경로와 `중` 이상 결함의 재현 경로: 최종 게임 확인에서 본다(`4_RESULT.md`).
- 나머지: `미확인`으로 최종 기능 정의 문서(`docs/FEATURES.md`)의 기능별 확인 상태에 옮긴다. 낡은 `미확인`(뒤에 확인된 것)은 문서 정정에서 지운다.

### 2-4. 정리 후보

| ID | 대상 | 판정 |
| --- | --- | --- |
| BLD-X01 | `tools/verify_port.ps1`, `tools/apply.ps1`, `tools/pctf/proto_patch.py`(git 추적) | 남김(지우면 번호·시험이 바뀜) 또는 FIX-1에서 주석만 정리 |
| BLD-X02 | `tools/wbmerge/logs/`(6개), `tools/l10n/logs/`(2개) — 2026-11-20 로그(git 추적) | 남김(지우면 번호·시험이 바뀜) 또는 FIX-1에서 주석만 정리 |
| BLD-X03 | 디스크의 `.omc` 6곳(저장소 루트, `docs/oso`, `reports`, `tools/pctf`, `tools/wbmerge`, `t… | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X04 | `build\`(511개 항목: 폴더 426, 파일 85) 가운데 문서가 이미 정리 후보로 적은 것 — `rv0_*`~`rv10`, `rv11… | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X05 | `build\`에서 문서의 정리 후보에도 남길 것에도 없는 OSO_19~23 작업 폴더 — `od1`~`od8`, `od1_probe`, `o… | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X06 | 게임 모듈 폴더의 `.omc\state`(파일 4개)와 `languages\en\ui.csv.bak` | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X07 | WSE 폴더(`…\Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete`)의 시험 잔재 — `… | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X08 | WSE2 문서 루트의 모듈 이름 폴더 `oso_wprobe`(`module_config.ini`와 빈 `Savegames`) | 사용자 확인 뒤 정리(파일 삭제). 목록은 `../COMPLETION.md` |
| BLD-X09 | `HANDOFF.md`의 5-11~5-15절 "새 세션 시작점"과 3절의 낡은 수치 행 | 문서 정리 단계에서 반영(낡은 문서는 보관 표시) |

### 2-5. 집계

코드 9건: 수정(FIX-1) 7, 화면 수정(FIX-3) 0, 남김 2, 기각 0. 문서 22건: 문서 정정(FIX-2) 6, 최종 문서에서 반영 16.

2026-12-04 재판정: 남김 2건을 수정(FIX-5)으로 옮겼다(BLD-C02, BLD-C09). 위 집계의 남김은 처음 판정의 수다.

## 3. 수정 왕복

수정 지시서와 재확인 결과는 `../11_fix/3_PROGRESS.md`에 모으고, 이 단위에 해당하는 결과만 아래에 옮긴다.

| 때 | 지시서 | 결과 | 재확인 판정 |
| --- | --- | --- | --- |
| 2026-12-04 | `FIX_ORDER_1.md` | 7건 수정(커밋 `cb512a1`, `../11_fix/FIX_REPORT_1.md`). 시험 기본 입력은 지금 `build/ps3`이고 최종 빌드가 정해지면 다시 바꿈 | 통과: 이 세션이 새로 만든 체인 빌드(`build\finv1`)에서 전체 시험 54건 실패 0건, `test_port_features` 통과, 작업자 빌드(`build\fin1`)와 txt 동일, 독립 diff 검토 문제 0건, 레코드 수·순서와 `variables.txt` 불변 |
| 2026-12-04 | `FIX_ORDER_5.md` | 남김에서 수정으로 재판정한 2건 수정(BLD-C02, BLD-C09. 커밋 `11be514`, `../11_fix/FIX_REPORT_5.md`). 두 스크립트 모두 경고가 아니라 오류로 끝냄 | 통과: 이 세션이 새로 만든 체인 빌드(`build\finv2`)에서 전체 시험 54건 실패 0건, `test_port_features`(남은 범위 경고 0건)·`test_build_tools` 통과, 작업자 빌드(`build\fin2`)와 파일 단위로 동일, 레코드 수·순서 불변, `variables.txt`는 채움 칸 6개 이름만 바뀜, 독립 diff 검토(앞 네 커밋·뒤 세 커밋) 문제 0건. 추가 수정 PF-N03 뒤 빌드 `build\fin2b`는 번역 csv 한 줄씩만 다름 |
| 2026-12-05 | `FIX_ORDER_2.md` | 문서 지적 6건 수정(커밋 `6867c72`, 1-9절). 시험 기본 입력 13개 파일 18곳을 최종 빌드 `build\fin5`로(`7661590`, BLD-C04의 마무리), 설계 문서의 인계 문서 절 번호 참조를 새 판과 보관본으로(`b11badf`), `-NoOverlay`·`-NoTweaks` 미지원과 `port.ps1`의 `-SrcDir`을 `tools/wbmerge/README.md`에 | 통과: 이 세션이 그 브랜치의 소스로 만든 `build\finv5pre`가 `build\fin4c`와 213개 파일 동일, `tools\` 변경은 시험 기본 입력과 주석뿐, 독립 문서 검토 문제 0건(수치 표본 42곳 일치), `../11_fix/3_PROGRESS.md` 3-5절. 인계 문서 쪽은 새 `HANDOFF.md`에 반영 |
| 2026-12-05 | `FIX_ORDER_6.md` | 문서 1건 수정(커밋 `b11ea16`, DOC-N01b): `docs/oso/OSO_PLAN.md`·`docs/ptw-build-time-plan.md`의 "HANDOFF 6절 방식"을 `docs/archive/HANDOFF_2026-12-03.md` 6절로. 설치 계획·설치 스크립트 `tools/install_plan.ps1`·`tools/install_apply.ps1` 추가(이 세션, 커밋 `f3abb77`) | 통과: 병합 뒤 소스로 이 세션이 만든 최종 빌드 `build\fin5`가 작업자 빌드(`build\fin4d`)와 213개 파일 동일, `build\fin4c`와는 `menus.txt` 126줄과 `languages\en`·`ko`의 `game_menus.csv` 1630줄만 다름. 전체 시험 54건 실패 0건, `test_port_features`·`test_build_tools` 통과, 인자 없는 실행 5건(`test_ui_icons`·`test_latefix`·`test_oso_sets`·`test_oso_pick`·`test_oso_gmq`)도 최종 빌드를 기본 입력으로 통과(`../11_fix/3_PROGRESS.md` 3-6절). 게임에서 볼 것은 `../11_fix/INGAME_CHECK.md` 3-5절 |
