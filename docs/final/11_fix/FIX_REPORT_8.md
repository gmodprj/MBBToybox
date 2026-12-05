# 수정 보고서 8 — 마지막 화면 확인에서 나온 두 건

Dec 05, 2026 · @claude

수정 지시서 `FIX_ORDER_8.md`의 두 항목(DSN-66, DSN-67)을 브랜치 `fix/final-audit-9`(`4d715e0`에서 시작)에서 수행한 결과다. 두 항목 모두 시험을 먼저 더해 고치기 전 생성기에서 실패하는 것을 본 뒤 고쳤고, 고친 뒤 두 시험 파일이 통과했다. `NEEDS_CONTEXT`는 없다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 앞 빌드(지금 설치본) `build\fin6a`, 기준일 2026-12-05. 게임은 실행하지 않았고 빌드를 새로 만들지 않았으며 게임 폴더에는 아무것도 복사하지 않았다.

## 1. 항목별 결과

줄 번호는 각 항목의 커밋 기준이다. 좌표는 1000 x 750(왼쪽 아래가 0, 0).

| ID | 결과 | 커밋 | 바꾼 파일·줄 | 내용 |
| --- | --- | --- | --- | --- |
| DSN-66 | 수정 | `d14a6b9` | `tools/wbmerge/oso_screens.py` 402줄, `tools/wbmerge/test_oso.py` 2966~2976줄(새 11줄) | `p11_presentation`의 `*rule(mesh, place, 70, 242, 860),` 한 줄을 지시서의 문장 그대로 바꿨다. 임무(`F_MISSION`)를 `:l41`에 읽어 1이면 폭 716(x 70~786), 아니면 폭 860(x 70~930)의 선을 만든다. 어느 쪽이든 선은 하나라 오버레이 개수와 만드는 순서는 그대로다. 줄 끝에 `# 수정 지시서 8 DSN-66` |
| DSN-67 | 수정 | `cbd8ff8` | `tools/pctf/pctf_const.py` 64줄(주석은 65줄), `tools/pctf/pctf_screens.py` 2210줄, `tools/pctf/test_core.py` 3321~3328줄(새 8줄) | `EQ_BTN`의 `x_apply` 가운데 x 727 → 719(버튼 x 656~782), 저장 아이콘 x 636 → 628. `x_cancel`·X 아이콘(798)·`x_next`는 그대로다. `다음` 오른쪽 끝 612와 저장 아이콘 628 사이 16, `적용` 오른쪽 끝 782와 X 아이콘 798 사이 16, 아이콘(폭 22.4)과 자기 버튼 사이는 둘 다 5.6 |

### 1-1. 고치기 전 시험의 실패 메시지

| ID | 시험 | 실패 메시지(고치기 전 생성기) |
| --- | --- | --- |
| DSN-66 | `test_oso.py` | `실패: DSN-66 추적 세력 줄의 구분선: 어긋난 임무 1개 [(1, [(70, 930.0)], [('바꾸기', 800.0, 930.0)], [], [])]` — 마지막 줄 `결과: 실패 1건`. 임무 1에서 선이 x 70~930이고 버튼(`op_next`, 화면 글 `바꾸기`)이 x 800~930이다. 임무 0·2·3·4는 통과 |
| DSN-67 | `test_core.py` | `AssertionError: ('DSN-67 하단 바 아이콘의 틈(앞 버튼과, 자기 버튼과)', 'x_cancel', 8.0, 5.6)` — `t_equip_order`(3328줄)에서 멈춤, 끝냄 코드 1. `x_apply`(24, 5.6)는 통과하고 `x_cancel`에서 8 < 2.5 x 5.6 = 14로 실패 |

### 1-2. 더한 시험

| ID | 자리 | 단정 |
| --- | --- | --- |
| DSN-66 | `vm_p19_tests`의 DSN-64 단정 바로 뒤 | 임무 0~4마다 DSN-47 단정과 같은 준비 줄로 화면을 그리고, `mesh_boxes(vm)`에서 이름이 `판 `으로 시작하고 아래 끝 y가 242, 높이가 2인 상자를 고른다(그 함수는 구분선을 `판 (x, y, 너비 x 높이)`라는 이름으로 낸다). 선이 정확히 하나이고, 임무 1이면 `op_next` 버튼이 하나 있고 선의 오른쪽 끝 <= 버튼 왼쪽 끝 - 8, 다른 임무면 선이 (70, 930). 임무마다 `overlaps(vm)`·`zone_hits(vm)`가 비어야 한다. 어긋난 임무를 모아 `check(...)` 하나로 단정한다(메시지 머리 `DSN-66 추적 세력 줄의 구분선`) |
| DSN-67 | `t_equip_order`의 끝 | `x_apply`·`x_cancel`마다 `icon_left_of(vm, bx, ic, name)[1]`(아이콘 상자)와 `named(bx, name)[1]`(버튼 상자), 하단 바 버튼 목록 `low`에서 아이콘 왼쪽에 있는 버튼 가운데 가장 오른쪽 끝을 구해 (앞 버튼 오른쪽 끝과 아이콘 왼쪽 끝의 틈) >= 2.5 x (아이콘 오른쪽 끝과 자기 버튼 왼쪽 끝의 틈)을 단정한다 |

## 2. 돌린 시험과 결과

한 번에 하나씩, 인자 없이 돌렸다. 전체 시험 묶음(`runall.sh`)과 체인 빌드(`chain.py`)는 돌리지 않았다(지시서 0절).

| 시험 | 고치기 전(시험만 더한 상태) | 고친 뒤 마지막 줄 |
| --- | --- | --- |
| `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/wbmerge/test_oso.py"` | `결과: 실패 1건`(DSN-66 하나) | `결과: 통과` |
| `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/pctf/test_core.py"` | `AssertionError`(DSN-67, 끝냄 코드 1) | `공용 파일·Core·Workshop·S01·S10·Graph·S11·S33·S22·S30·S50·장비 취소·트리 관리·프리셋·설정 논리 시험 통과` |

## 3. 커밋 목록

`git -C "E:/Toybox's/MBB Toybox" log --oneline docs/final-audit-2..fix/final-audit-9`(이 보고서를 커밋하기 전):

```
cbd8ff8 fix: PCTF 장비 편집 하단 바의 적용 버튼과 저장 아이콘을 8 왼쪽으로(수정 지시서 8 DSN-67)
d14a6b9 fix: 기사단 순찰대의 추적 세력 줄 버튼이 구분선을 가리지 않게(수정 지시서 8 DSN-66)
```

이 보고서의 커밋이 그 위에 하나 더 놓인다. 병합·푸시는 하지 않았고 브랜치는 `fix/final-audit-9`에 있다.

## 4. 지시서와 다르게 한 것, 지시서에서 틀린 것

| 구분 | 내용 |
| --- | --- |
| 지시서에서 틀린 것 | 없다. 지시서의 줄 번호(`oso_screens.py` 402·422줄, `test_oso.py` 2744·2959~2965줄, `pctf_const.py` 64줄, `pctf_screens.py` 2210줄, `test_core.py` 3307·3319줄)와 좌표는 실제 코드와 모두 맞았다 |
| 주석 자리(DSN-67) | `EQ_BTN`은 64~65줄 두 줄에 걸친 한 문장이고 바뀐 값(`x_apply`)은 64줄에 있다. `수정 지시서 8 DSN-67` 주석은 그 문장 끝(65줄)에 원래 있던 주석 뒤에 이어 붙였다. `pctf_screens.py` 2210줄은 바꾼 줄 끝에 달았다 |
| 시험의 범위(DSN-66) | 임무 1에서는 통과 조건이 적은 대로 선의 오른쪽 끝만 본다(왼쪽 끝 70은 단정하지 않는다). 고친 생성기의 값은 x 70~786이다 |
| 시험의 범위(DSN-67) | 통과 조건 가운데 "하단 바의 버튼·아이콘이 서로 겹치지 않음"과 "`x_default`의 상자는 (72, 228, 24, 62) 그대로"는 `t_equip_order`에 이미 있던 단정(3319·3320줄)이 보고 있어 새로 더하지 않았다. 더한 것은 틈 비율 단정이다 |
| 확인하지 않은 것 | 게임 화면에서의 모습(구분선이 버튼 앞에서 끊겨 보이는 정도, 하단 바의 아이콘 간격)은 보지 않았다. 새 빌드와 전체 시험 묶음은 검수 세션의 재확인 몫이다 |

## 5. 추가 작업 Task 8-C

지시서 4절의 추가 작업을 브랜치 `fix/final-audit-10`에서 수행한 결과다(2026-12-05). 인자 없이 도는 시험의 기본 입력을 `build\fin6a`에서 새 최종 빌드 `build\fin7`로 바꿨다. 글자 `fin6a`를 `fin7`로 바꾼 것뿐이고 다른 글자와 줄 끝 문자(13개 모두 CRLF)는 그대로다. `NEEDS_CONTEXT`는 없고 지시서와 다르게 한 것도 없다.

| 구분 | 내용 |
| --- | --- |
| 바꾼 파일 | `tools/wbmerge/`의 13개. 2줄씩: `test_latefix.py`, `test_oso.py`, `test_oso_eximp.py`, `test_oso_orders.py`, `test_ui_icons.py`. 1줄씩: `test_dfes.py`, `test_omcs.py`, `test_omcs_core.py`, `test_oso_cheat.py`, `test_oso_gmq.py`, `test_oso_pick.py`, `test_oso_preset.py`, `test_oso_sets.py` |
| 바꾼 줄 수 | 18줄(18곳). 기본 입력 경로 `'build', 'fin7', ...` 8줄, 머리 주석 10줄 |
| 통과 조건 | `tools/` 아래 `*.py`에 `fin6a` 0줄, `fin7` 18줄(13개 파일). `git diff --stat`은 13개 파일, 18줄 추가·18줄 삭제 |
| 커밋 | `bbcde1f` chore: 인자 없이 도는 시험 13개의 기본 입력을 build\fin7로(수정 지시서 8 Task 8-C) |

돌린 시험(한 번에 하나씩, 인자 없이, 입력은 `build\fin7`):

| 시험 | 마지막 줄 |
| --- | --- |
| `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/wbmerge/test_ui_icons.py"` | `결과: 통과`(그 앞줄 `화면 59개, 쓴 그림 76/76, 안 쓴 것 []`) |
| `py -I -X utf8 "E:/Toybox's/MBB Toybox/tools/wbmerge/test_latefix.py"` | `결과: 통과` |

나머지 11개 시험과 전체 시험 묶음(`runall.sh`), 체인 빌드(`chain.py`)는 돌리지 않았다(지시서 0절). 병합·푸시는 하지 않았고 브랜치는 `fix/final-audit-10`에 있다.

## 출처

- 지시서: `docs/final/11_fix/FIX_ORDER_8.md`
- 판정: `docs/final/10_design/3_PROGRESS.md` 9-2절, Antigravity 보고서 `docs/final/10_design/agy/REVIEW3.md` 3절
- 앞 수정: `docs/final/11_fix/FIX_ORDER_7.md`의 DSN-47·57·64, `docs/final/11_fix/FIX_REPORT_7.md`
- 고친 소스: `tools/wbmerge/oso_screens.py`, `tools/pctf/pctf_const.py`, `tools/pctf/pctf_screens.py`
- 시험: `tools/wbmerge/test_oso.py`, `tools/pctf/test_core.py`
