# 수정 지시서 8 — 마지막 화면 확인에서 나온 두 건

Dec 05, 2026 · @claude

수정 7 뒤의 화면 확인(`../10_design/3_PROGRESS.md` 9-2절)에서 사실로 확인한 작은 어긋남 두 건을 고친다. 사용자 결정(2026-12-05 "네, 고쳐 주세요")에 따른 것이다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 앞 빌드(지금 설치본) `build\fin6a`, 기준일 2026-12-05.

## 0. 범위와 규칙

- 이 지시서(FIX_ORDER_8)의 두 항목(Task 8)만 수행한다. 끝나면 보고하고 정지한다. 다른 지시서나 다른 작업으로 넘어가지 않는다.
- 명세에 없는 코드를 추측해 구현하지 않는다. 명세가 부족하면 그 항목은 멈추고 `NEEDS_CONTEXT`로 보고한다(다른 항목은 계속한다).
- 모든 git·파일 명령은 절대경로 또는 `git -C "E:/Toybox's/MBB Toybox"`를 쓴다. `cd` 뒤 상대경로로 명령하지 않는다.
- 브랜치: `fix/final-audit-9`(이미 만들어져 있고 체크아웃돼 있다)에서 작업한다. `develop`·`main`·`docs/final-audit-2`에 커밋하거나 병합하지 않는다. 푸시하지 않는다(원격 없음). 끝낼 때 브랜치는 `fix/final-audit-9`에 둔다.
- `git add`는 바꾼 파일의 경로를 적어서만 한다. `--amend`·`rebase`·`stash`·`reset --hard`·`clean`을 쓰지 않는다.
- 커밋은 항목마다 하나(소스와 시험을 함께), 보고서 하나. 메시지 끝에 `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- 고치는 파일은 `tools/wbmerge/oso_screens.py`, `tools/wbmerge/test_oso.py`, `tools/pctf/pctf_const.py`, `tools/pctf/pctf_screens.py`, `tools/pctf/test_core.py`, `docs/final/11_fix/FIX_REPORT_8.md`뿐이다.
- 세이브 호환: 레코드(문구·스크립트·화면·변수·메시)를 더하거나 빼거나 순서를 바꾸지 않는다. 화면의 오버레이 개수와 만드는 순서도 바꾸지 않는다.
- 건드리지 않는 것: 게임 폴더, 세이브·WSE 문서 폴더, `backup\`, `download\`, 다른 저장소(`E:\Toybox's\MB2B Toybox`). 게임을 실행하지 않는다. `build\` 아래에는 새 폴더를 만드는 것만 하고, 있는 폴더를 지우거나 옮기지 않는다(연결 폴더가 있다).
- 시험이 도는 동안 `tools\`를 고치지 않는다. 전체 시험 묶음(`runall.sh`)과 체인 빌드(`chain.py`)는 돌리지 않는다(검수 세션이 재확인 때 돌린다).
- Python은 `py -I -X utf8 <파일>`로 돌린다(Git Bash의 `python - <<EOF`는 아무 일도 하지 않고 끝난다).

## 1. 항목

| ID | 화면 | 위치 | 내용 | 조치 | 통과 조건 |
| --- | --- | --- | --- | --- | --- |
| DSN-66 | 기사단 순찰대(임무가 세력 추적일 때) | `tools/wbmerge/oso_screens.py` `p11_presentation`의 402줄 `*rule(mesh, place, 70, 242, 860),` | 임무 1(세력 추적)에서만 나오는 `추적 세력` 줄의 `op_next` 버튼(x 800~930, y 241~277)이 그 아래 가로 구분선(y 242, x 70~930)을 가린다. 수정 7의 DSN-64가 그 줄을 y 250 → 246으로 내린 결과다 | 그 한 줄을 다음으로 바꾼다: `*f_(F_MISSION, ':l41'), 'try_begin', 'eq :l41 1', *rule(mesh, place, 70, 242, 716), ELSE, *rule(mesh, place, 70, 242, 860), 'end_try',`. 임무 1일 때만 구분선이 x 786에서 끝난다(버튼 왼쪽 끝 800보다 14 앞). `:l31`은 그 앞의 `selb`가 이미 채웠고 `:l41`은 422줄에서 다시 읽으므로 다른 곳은 그대로 둔다. 줄 끝에 `# 수정 지시서 8 DSN-66` 주석 | 임무 0~4 각각에서 y 242의 구분선이 정확히 하나. 임무 1에서는 그 선의 오른쪽 끝이 `op_next` 버튼의 왼쪽 끝보다 8 이상 앞(786 <= 792). 임무 0·2·3·4에서는 x 70~930 그대로. 겹침·구역 침범 없음 |
| DSN-67 | PCTF 장비 편집 하단 바 | `tools/pctf/pctf_const.py` 64줄 `EQ_BTN`의 `x_apply=(727, 24, 126, 38)`, `tools/pctf/pctf_screens.py` 2210줄 `*k.icon('save', 636, 27, 32)` | `취소`의 X 아이콘(x 798~820.4)이 앞 버튼 `적용`의 오른쪽 끝(790)과 8, 자기 버튼 `취소`의 왼쪽 끝(826)과 5.6 떨어져 두 버튼의 한가운데에 있어 보인다. 수정 7의 DSN-57이 순서를 `적용`·`취소`로 바꾼 결과다 | `x_apply`의 가운데 x를 727 → 719로(버튼 x 656~782), 저장 아이콘 x를 636 → 628로. `취소` 버튼과 X 아이콘, `다음` 버튼은 그대로 둔다. 결과: `다음` 오른쪽 끝 612와 저장 아이콘 628 사이 16, `적용` 오른쪽 끝 782와 X 아이콘 798 사이 16, 아이콘과 자기 버튼 사이는 둘 다 5.6. 바꾼 줄에 `수정 지시서 8 DSN-67` 주석 | `적용`과 `취소` 각각에서 (앞 버튼의 오른쪽 끝과 아이콘 왼쪽 끝의 틈) >= 2.5 x (아이콘 오른쪽 끝과 자기 버튼 왼쪽 끝의 틈). 하단 바의 버튼·아이콘이 서로 겹치지 않음. `x_default`의 상자는 (72, 228, 24, 62) 그대로 |

## 2. 시험

고치기 전에 시험부터 더하고, 그 시험이 고치기 전 생성기에서 실패하는 것을 확인한 뒤에 생성기를 고친다(실패 메시지를 보고서에 적는다).

| ID | 시험 파일 | 더할 것 |
| --- | --- | --- |
| DSN-66 | `tools/wbmerge/test_oso.py`의 DSN-64 단정(2959~2965줄) 바로 뒤 | 임무 m = 0~4마다 DSN-47 단정의 준비 줄(`setup(command=3); vm.s('oso_confirm', 0); vm.run('oso_op_defaults', 0); put(0, O.F_SIZE, 20); put(0, O.F_MISSION, m); vm.tslots[(T[O.STORE], O.OP_SEL_SLOT)] = 0; load(O.OPATROL)`)과 같은 상태를 만들고, `mesh_boxes(vm)`에서 높이가 2이고 아래 끝 y가 242인 선을 고른다. 1절의 통과 조건을 `check(...)` 하나로 단정한다(메시지 머리 `DSN-66 추적 세력 줄의 구분선`). `mesh_boxes`가 선을 어떤 이름으로 돌려주는지는 그 함수(2744줄)를 읽어 맞춘다 |
| DSN-67 | `tools/pctf/test_core.py`의 `t_equip_order`(3307줄) 끝 | `icon_left_of(vm, bx, ic, name)[1]`(아이콘 상자)와 `named(bx, name)[1]`(버튼 상자), 하단 바 버튼 목록으로 1절의 통과 조건을 `x_apply`·`x_cancel` 둘 다 단정한다. 상자의 순서는 (x0, x1, y0, y1)이다(3319줄의 `x_default` 단정 참고) |

돌릴 시험(인자 없이): `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/wbmerge/test_oso.py"`, `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py"`. 둘 다 통과해야 한다. 한 번에 하나씩 돌린다.

## 3. 보고

`docs/final/11_fix/FIX_REPORT_8.md`에 적는다(제목, `Dec 05, 2026 · @claude` 줄, 한두 문장 요약, 본문, `## 출처`).

- 항목별: 바꾼 파일과 줄, 고치기 전 시험의 실패 메시지, 고친 뒤 결과
- 돌린 시험과 결과(마지막 줄)
- 커밋 목록(`git -C "E:/Toybox's/MBB Toybox" log --oneline docs/final-audit-2..fix/final-audit-9`)
- 지시서와 다르게 한 것, 지시서에서 틀린 것이 있으면 그대로 적는다

## 4. 추가 작업 Task 8-C — 시험 기본 입력을 새 최종 빌드로

본 작업(DSN-66·67)이 재확인을 통과해 `docs/final-audit-2`에 병합된 뒤에 더한 작업이다. 새 최종 빌드 `build\fin7`(검수 세션이 병합된 소스로 만듦, 전체 시험 통과)을 인자 없이 도는 시험의 기본 입력으로 삼는다. 수정 7의 Task 7-C와 같은 일이다.

- 이 작업(Task 8-C)만 수행한다. 끝나면 보고하고 정지한다. 다른 작업으로 넘어가지 않는다.
- 명세에 없는 코드를 추측해 구현하지 않는다. 명세가 부족하면 멈추고 `NEEDS_CONTEXT`로 보고한다.
- 모든 git·파일 명령은 절대경로 또는 `git -C "E:/Toybox's/MBB Toybox"`를 쓴다. `cd` 뒤 상대경로로 명령하지 않는다.
- 브랜치: `fix/final-audit-10`(이미 만들어져 있고 체크아웃돼 있다). `develop`·`main`·`docs/final-audit-2`에 커밋하거나 병합하지 않는다. 0절의 나머지 규칙(금지 명령, 건드리지 않는 것, Python 실행 방법)은 그대로다.
- 고치는 파일은 아래 13개와 `docs/final/11_fix/FIX_REPORT_8.md`뿐이다.

| 대상 | 조치 |
| --- | --- |
| `tools/wbmerge/`의 `test_dfes.py`, `test_latefix.py`, `test_omcs.py`, `test_omcs_core.py`, `test_oso.py`, `test_oso_cheat.py`, `test_oso_eximp.py`, `test_oso_gmq.py`, `test_oso_orders.py`, `test_oso_pick.py`, `test_oso_preset.py`, `test_oso_sets.py`, `test_ui_icons.py` | 파일 안의 `fin6a`를 모두 `fin7`로 바꾼다(기본 입력 경로 `'build', 'fin6a', ...`와 머리 주석의 `build\\fin6a\\...`·`build/fin6a/...`). 13개 파일에 18줄이다. 다른 글자는 바꾸지 않는다 |

통과 조건: `tools/` 아래 `*.py`에 `fin6a`가 0곳, `fin7`이 18줄(13개 파일). `git diff --stat`이 13개 파일에 18줄 추가·18줄 삭제. 인자 없이 `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/wbmerge/test_ui_icons.py"`와 `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/wbmerge/test_latefix.py"`가 통과(한 번에 하나씩).

커밋 하나(13개 파일), 보고서 하나(`FIX_REPORT_8.md` 끝의 `## 출처` 앞에 `## 5. 추가 작업 Task 8-C` 절을 더해 바꾼 곳 수, 돌린 시험의 마지막 줄, 커밋을 적는다. 절 번호가 이미 쓰였으면 다음 번호를 쓴다).

## 출처

- 판정: `docs/final/10_design/3_PROGRESS.md` 9-2절, Antigravity 보고서 `docs/final/10_design/agy/REVIEW3.md` 3절
- 앞 수정: `FIX_ORDER_7.md`의 DSN-47·57·64
