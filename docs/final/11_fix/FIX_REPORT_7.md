# 수정 보고서 7 — 디자인 재검수와 게임 확인에서 새로 나온 22항목

Dec 05, 2026 · @claude

수정 지시서 `FIX_ORDER_7.md`의 22항목(DSN-42~63)을 브랜치 `fix/final-audit-7`(`769ade5`에서 분기)에서 수행한 결과다. 처음 수행에서 20항목을 고쳤고 2항목(DSN-53의 (나), DSN-60)은 명세대로는 통과 조건을 만족할 수 없어 `NEEDS_CONTEXT`로 알렸다. 그 두 항목은 결정을 받아 추가 작업(Task 7-A, 6절)에서 고쳤고, 같은 작업에서 DSN-64·65도 고쳤다. 지금 `NEEDS_CONTEXT`는 없다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드 `build\ps3`, 앞 빌드 `build\fin5`, 새 빌드 `build\fin6`(추가 작업 뒤의 마지막 통과 빌드는 `build\fin6a`), 기준일 2026-12-05. 게임은 실행하지 않았고 게임 폴더에는 아무것도 복사하지 않았다.

## 0. 검수 세션이 먼저 볼 것

| 항목 | 내용 |
| --- | --- |
| DSN-53 (나) 추가 작업에서 수정(6절) | 처음에는 `NEEDS_CONTEXT`였다: 042의 `플레이어 추종` 버튼(폭 172, 높이 44)의 글 좌우 여백이 1.1인데, 열 간격 223 안에서는 폭만 넓혀서 12가 되지 않는다(아이콘과 맞붙인 폭 199.2에서 11.7). 결정(높이 44 → 40, 폭 186)을 받아 고쳤다. 여백 12.5, 아이콘과 자기 버튼 4.2, 앞 열 버튼과 9. 글자가 높이를 따라 조금 작아진다(게임에서 볼 것) |
| DSN-60 추가 작업에서 수정(6절) | 처음에는 `NEEDS_CONTEXT`였다: `HEAD_DY = -6`만 넣으면 스크롤 영역의 처음 위치가 14 내려가 14번째 줄이 아래 끝에 걸쳐 잘린다(영역 높이 442에서 잘림이 없는 음수는 -19 이하뿐). 결정((B)안: 위 끝 640을 둔 채 높이 442 → 428)을 받아 고쳤다. 소제목은 앞 줄과 40·첫 줄과 28, 걸쳐 잘리는 요소 없음, 영역 아래 끝 212 |
| DSN-45의 선택 | 지시서의 두 길 가운데 '다시 정렬'을 골랐다. 해산을 확정하면 정렬 표시(1~3)가 있을 때 `oso_sort_garrison`을 그 기준으로 다시 부른다. 그 스크립트가 내는 정렬 알림이 해산 뒤에 한 번 더 뜬다 |
| DSN-48의 덧붙임 | 쪽 줄을 2 올리면 그 위 머리 줄(자금·예산·이름·후보 글 y 640, 입력칸 y 639)과의 틈이 3 → 1, 2 → 0으로 준다(겹침은 아니다). 지시서의 "그 글도 같은 만큼 올리거나"를 적용해 머리 줄도 2 올렸다(`HEAD_Y = 642`) |
| DSN-52의 가정 | 버튼을 눌러 뜬 사유는 `overlay_set_color … 0`으로 되돌린다. 글자 겹침의 기본색이 검정(0)이라는 것은 다른 사유 줄이 색을 정하지 않고 검게 나오는 것에 기댄 가정이고, 게임에서 두 색을 견주어 보지는 않았다 |
| DSN-58의 틈 | 머리 영역은 간격만 줄여 들어갔다. 칸과 아이콘은 줄이지 않았다(비율 100%). 대신 검색 줄의 위아래 틈이 12·12 → 4(콤보 아래 끝 638과 버튼 위 끝 634)·5(버튼 아래 끝 598과 격자 위 끝 593)로 좁다. 오른쪽 패널 맨 위 세 줄의 틈도 약 10~12 → 6~7이다 |
| DSN-62의 자리 | 세 버튼은 폭 300 그대로(가장 긴 `문화권 기본 칭호 사용`의 좌우 여백이 12.6이라 줄일 수 없다) 가운데 x 190·500·810에 놓았다. 상자는 [40, 340]·[350, 650]·[660, 960]으로 버튼 사이 10, 하단 바(x 36~964) 안이다 |
| 명세 밖 관찰 → DSN-64로 수정(6절) | 046 기사단 순찰대의 임무 1 상태에서 `고르기`(아래 끝 283)와 추적 세력 줄의 버튼(위 끝 281) 사이 틈이 2였다. 추가 작업에서 그 줄을 4 내려 6으로 맞췄다. 이 버튼의 화면 글은 `바꾸기`다(`op_next`. 앞 판의 이 행과 지시서는 `다음`이라 적었다) |
| 범위 밖 문서의 옛 값 → DSN-65로 수정(6절) | `docs/uis-design.md` 461·462행, `docs/pendor-tweaks-design.md` 287·296·319·497·498·502행, `docs/oso/OSO_10_UI_UX.md` 156행을 지금 값으로 고쳤다. `HANDOFF.md` 236행의 `최대값(빌드 설정)`은 추가 작업 지시(`HANDOFF.md`는 건드리지 않는다)에 따라 그대로다 |
| 다른 세션의 변경 | 작업 중 `games/mount-blade-warband.md`가 다른 세션에서 바뀌었다. `docs/final/11_fix/INGAME_CHECK.md`도 그렇다. `docs/final/10_design/2_WORK.md`·`3_PROGRESS.md`, `docs/final/*/4_RESULT.md` 9개와 함께 건드리지 않았고 커밋에 넣지 않았다 |

## 1. 항목별 결과

줄 번호는 각 절의 커밋 기준이다. 좌표는 1000 x 750(왼쪽 아래가 0, 0).

### 1-1. 병종 공방 (커밋 `2c95512`)

| ID | 결과 | 바꾼 파일·줄 | 내용 |
| --- | --- | --- | --- |
| DSN-42 | 수정 | `tools/pctf/pctf_ui.py` 81~88줄, `pctf_screens.py` 54·578·1340·1461·1765·1926·2209줄 근처 | `Kit.frame`에 `bar` 인자를 두고 하단 바 띠를 `Kit.bar()`로 뗐다. 확인·입력 상태가 있는 일곱 화면(069·067·068·071~074·078·080·081)은 `frame(…, bar=False)`로 부르고, 하단 버튼이 있는 상태에서만 띠를 만든다. 067의 복제 입력은 쪽 버튼이 있을 때(트리가 한 쪽을 넘을 때)만 띠를 만든다. 제목 아래 선과 아이콘은 그대로 |
| DSN-55 | 수정 | `pctf_screens.py` 773줄 | 068의 `병종 편집` 버튼 아이콘 `edit` → `workshop`(모루). 자리 (754, 216) 그대로 |
| DSN-56 | 수정 | `tools/pctf/pctf_const.py` 365줄 | `s10_open`: `병종 편집 열기` → `병종 편집` |
| DSN-57 | 수정 | `pctf_const.py` 64줄, `pctf_screens.py` 767·768줄 | 장비 편집 하단 바: `적용` 가운데 x 889 → 727, `취소` 727 → 889(맨 오른쪽). 아이콘은 `save` 798 → 636, `cancel` 636 → 798. 만드는 순서와 단축 동작은 그대로 |

함께 고친 문서: `docs/ui/08-implementation-tracking.md` 90·92행.

### 1-2. 기사단 요새 통합 운영 (커밋 `a633f8c`)

| ID | 결과 | 바꾼 파일·줄 | 내용 |
| --- | --- | --- | --- |
| DSN-43 | 수정 | `tools/wbmerge/oso_const.py` 328줄, `oso_screens.py` 592·593줄 | (가) `fc_why_busy`: `다른 공사가 진행 중입니다.` → `공사가 진행 중이라 지금은 건설할 수 없습니다.` (나) `공사 취소`를 `건설`과 같은 자리로: 아이콘 x `dx + 232` → `dx`, 버튼 가운데 `dx + 358` → `dx + 126`(화면 좌표로 버튼 x 340~524 → 108~292). 아이콘도 붉은색. 공사 중에는 `건설`이 그려지지 않는 것을 코드와 시험(두 버튼이 함께 나온 상태 0)으로 확인했다 |
| DSN-44 | 수정 | `oso_screens.py` 319줄 | 관리인 순찰대 `귀환` 버튼 왼쪽 아이콘(`home`)을 붉은색으로 |
| DSN-45 | 수정 | `oso_screens.py` 155~158줄 | 해산 확정 뒤 정렬 표시(상태 슬롯 909)가 1~3이면 `oso_sort_garrison`을 그 기준으로 다시 부른다. 0이면 아무것도 하지 않는다 |
| DSN-46 | 수정 | `oso_screens.py` 45~50줄, `oso_eximp.py` 346줄 | 기사단 순찰대 칸의 `(빈 자리)`·`잠김`, 내보내기/가져오기의 빈 파일 줄을 흐린 색(`MUTED`)으로. 고른 줄·칸은 고른 색 그대로 |
| DSN-47 | 수정 | `oso_screens.py` 404·421~424줄 | 임무 줄(라벨·버튼 5개) y 326 → 330, 임무 아이콘 y 324 → 328. 임무 버튼 아래 끝 325와 `고르기` 버튼 위 끝 319 사이 2 → 6 |
| DSN-48 | 수정 | `tools/wbmerge/oso_preset.py` 303·304·314·396~402줄 | 쪽 줄 `PAGE_Y` 606 → 608(버튼 아래 끝 603, 목록 판 위 끝 598: 틈 3 → 5). 머리 줄 `HEAD_Y` 640 → 642(입력칸 639 → 641) |
| DSN-49 | 수정 | `oso_preset.py` 421~424줄 | 오른쪽 구성 목록의 쪽 표시 x 640 → 703(구성 상자 x 456~950의 가운데), `이전` 왼쪽 끝 470 → 533, `다음` 714 → 777(버튼 가운데 581·825). 총 인원 글 크기 900(옆의 `구성 n/20종`과 같다) |
| DSN-50 | 수정 | `oso_screens.py` 390~392줄 | 설정 하단 바: `모두 기본값` 가운데 x 740 → 500(아이콘 618 → 378), `완료` 500 → 740(맨 오른쪽). `이 쪽 기본값` 260 그대로. 같은 틀을 쓰는 OMCS 수치 설정도 함께 바뀐다 |

함께 고친 문서: `docs/oso/OSO_04_GARRISON.md` 73행, `OSO_05_FACILITIES.md` 48행, `OSO_10_UI_UX.md` 33·57·152·153·155·156행, `OSO_13_IMPLEMENTATION_LOG.md` 276행, `OSO_14_SETTINGS.md` 17행, `OSO_23_PRESETS.md` 101·102행.

### 1-3. 기사단 군사 지휘 (커밋 `b09f049`)

| ID | 결과 | 바꾼 파일·줄 | 내용 |
| --- | --- | --- | --- |
| DSN-51 | 수정 | `tools/wbmerge/omcs_ui_cmd.py` 124~126·146줄 | 행동 버튼 묶음: 아이콘 왼쪽 끝 x 372 → 362, 열 간격 193 → 200, 아이콘 왼쪽 끝에서 버튼 왼쪽 끝까지 31 → 27. 아이콘 x 372·565·758 → 362·562·762, 버튼 가운데 483·676·869 → 469·669·869. 상자로 잰 틈은 자기 버튼 7.2 → 3.2(다른 화면의 아이콘~버튼 틈 약 3.1과 같다), 앞 열 버튼 2 → 13. 버튼 폭 160과 글 여백 11.4, 3열 오른쪽 끝 949는 그대로 |
| DSN-52 | 수정 | `tools/wbmerge/omcs_gear.py` 205·211·212줄 | 처음 상태의 10번 안내는 `MUTED`, 버튼을 눌러 뜬 사유(10번 포함 모든 번호)는 글자 색을 0으로 되돌린다. 지금 변수만으로 갈렸다(처음 상태는 화면을 그릴 때, 누른 뒤는 글만 바꿀 때). 새 변수·문구 없음 |
| DSN-53 (가) | 수정 | `tools/wbmerge/omcs_ui_order.py` 15줄 | `AI 자율 작전` → `자율 작전` |
| DSN-53 (나) | `NEEDS_CONTEXT` | 없음 | 0절 |
| DSN-54 | 수정 | `tools/wbmerge/omcs_ai.py` 132줄 | `au_re0`: `자동` → `켬`. 저장 값 그대로 |

함께 고친 문서: `docs/omcs/OMCS_06_NEXT.md` 150·151·155행, `OMCS_09_AI.md` 16·24행. `docs/omcs/source/`와 `OMCS_PLAN.md`의 `AI 자율 작전`은 원본·계획 문서라 그대로 두었다.

### 1-4. 전체 아이템 상점 (커밋 `1089ea1`)

| ID | 결과 | 바꾼 파일·줄 | 내용 |
| --- | --- | --- | --- |
| DSN-58 | 수정 | `tools/wbmerge/uis_patch.py` 77~83·85·379~381·395·411~423·462~464·498줄 | (가) 하단 바 띠(x 36, y 14, 928 x 60, 색 0x2C2418, 알파 0x70)를 깔고 `이전`·`다음`·`닫기` y 42 → 24, 쪽 표시 y 52 → 34. (나) 제목 아래 선(x 50, y 678, 900 x 2, 색 0x5A4630, 알파 0x90)을 넣고 분류·범위 줄을 15 내렸다: 콤보 y 650 → 635(위 끝 672, 선과 6), 라벨·고정 글 y 655 → 640. 검색 줄 y 605 → 598. 오른쪽 패널 맨 위: 소지금 줄 y 626 → 614, 할인·값 상한·지불 줄 606 → 598, `지불 바꾸기` 버튼 560 → 557. 두 판은 글자·버튼보다 먼저 만든다. 격자(7 x 5, 아래 끝 191)·칸·아이콘·쪽 계산과 이름 줄(y 530) 아래는 그대로 |

### 1-5. pandol 기능, Pendor Tweaks, 봉신 칭호 (커밋 `9aaf2c5`)

| ID | 결과 | 바꾼 파일·줄 | 내용 |
| --- | --- | --- | --- |
| DSN-59 | 수정 | `tools/wbmerge/ptw_tweaks.py` 53~55줄 | `BUTTON_W` 216 → 250(상자 x 692~908 → 675~925). 글 좌우 여백 13.0 → 26.3. `완료`(431~569)·`pandol 기능`·화면 오른쪽 끝과 겹치지 않는다 |
| DSN-60 | `NEEDS_CONTEXT` | 없음 | 0절 |
| DSN-61 | 수정 | `ptw_tweaks.py` 380·382줄 | `ptw_info_2`: `한 번에 투입하는 병사 수는 게임 옵션의 전투 규모에서 바꿉니다 (WSE2에서 9100까지)`, `ptw_info_head`: `최대값 (빌드 설정)`. 같은 문단의 다른 세 줄은 이미 괄호 앞이 띄어져 있어 그대로 |
| DSN-62 | 수정 | `tools/wbmerge/pf_settings.py` 36~39·233~237·251~258·269~274줄 | 셋째 게임 버튼 `닫기`(원본 레코드 `qstr_Close`, 번역 `닫기`)를 버튼 2와 붉은 색 지정 뒤에 만든다. 버튼 가운데 x 338·662 → 190·500·810(폭 300 x 높이 42, y 24 그대로). 이벤트 트리거(-62)는 원본 61개 연산 가운데 앞 60개를 그대로 두고 마지막 `end_try` 앞에 닫기 분기 4개를 더했다: 버튼 2 분기의 머리 셋(`else_try_begin`, `val_add :l1 1`, `eq :l0 :l1`)과 닫는 연산(`presentation_set_duration 0`). 칭호·슬롯을 바꾸는 연산은 없다. 원본 구조가 다르거나 `qstr_Close`가 없으면 빌드가 멈춘다. 화면 레코드 수·이름·순서 그대로 |

### 1-6. 중립 세력 국가화 (커밋 `55dd0e7`)

| ID | 결과 | 바꾼 파일·줄 | 내용 |
| --- | --- | --- | --- |
| DSN-63 | 수정 | `tools/wbmerge/dfes_ui.py` 77줄 | `r_hint`: `… 줄을 누르세요` → `… 줄을 누르십시오` |

`docs/dfes/`·`docs/ui/`·`docs/FEATURES.md`에는 1-4~1-6의 옛 문구·자리를 적은 줄이 없어 고친 문서가 없다.

### 1-7. 번역 줄 확인

`build\fin6\module\languages\ko`·`en`의 csv 전부에서 `다른 공사가 진행`, `병종 편집 열기`, `AI 자율 작전`, `Battle Size`, `최대값(빌드`와 이 저장소 문구의 이름표(`qstr_oso_`·`qstr_omcs_`·`qstr_ptw_`·`qstr_dfes_`·`qstr_pctf_`)를 찾았고 0건이다. `누르세요`는 `ui.csv` 397줄 `ui_press_a_key|키를 누르세요` 한 곳인데 게임 기본 문구라 대상이 아니다. DSN-62가 쓰는 `qstr_Close|닫기`는 `quick_strings.csv` 191줄에 있다. 함께 바꾼 번역 줄은 없다.

## 2. 시험

### 2-1. 고치기 전(검사만 넣은 판)과 고친 뒤

입력은 `build\fin5`의 단계 폴더다.

| 시험 | 고치기 전 실패 | 항목별 | 고친 뒤 |
| --- | --- | --- | --- |
| `tools/pctf/test_core.py` | 4 | DSN-42 1(띠가 남은 상태 18개), DSN-55 1, DSN-56 1, DSN-57 1. 더한 검사 6개 가운데 2개(그 밖의 화면은 띠 하나, 확인 상태의 선·아이콘·버튼)는 지켜야 할 것을 단정해 처음부터 통과 | 통과 |
| `test_oso.py` | 24 | DSN-43 4(옛 문구 검사 1, 새 검사 3), DSN-44 1, DSN-45 2, DSN-46 1(48 상태), DSN-47 1(임무 5개, 틈 2), DSN-50 15(쪽마다) | 통과 |
| `test_oso_preset.py` | 16 | 옛 자리(y 606) 검사를 새 값으로 고친 것 14, DSN-48 1(14 상태, 틈 3), DSN-49 1(6 상태) | 통과 |
| `test_oso_eximp.py` | 1 | DSN-46 1 | 통과 |
| `test_omcs_core.py` | 5, 그 뒤 2 | OSO 단계에서 DSN-50 5(쪽마다). OMCS 단계에서 DSN-53 1, DSN-54 1 | 통과 |
| `test_omcs_cmd.py` | 1 | DSN-51 1(2·3열 네 버튼: 자기 버튼 7.2, 앞 버튼 2.0) | 통과 |
| `test_omcs_gear.py` | 2 | DSN-52 2 | 통과 |
| `test_omcs_order.py` | 1 | DSN-53 1 | 통과 |
| `test_omcs_ai.py` | 1 | DSN-54 1 | 통과 |
| `test_uis.py` | 16 | DSN-58 16(다섯 상태마다 틀·하단 버튼·선에 걸친 상자 3건, 하단 버튼 자리 1) | 아래 2-2 |
| `test_ptw_tweaks.py` | 3 | DSN-59 1, DSN-61 2(옛 머리 글 검사 1, 새 검사 1) | 아래 2-2 |
| `test_port_features.py` | 28 | DSN-62 28(화면을 네 번 그려 보는데 그때마다 7건) | 아래 2-2 |
| `test_dfes.py`(조각 4,0) | 2 | DSN-63 2 | 아래 2-2 |

DSN-53 (나)와 DSN-60은 고치지 않았으므로 검사를 넣지 않았다.

### 2-2. 새 빌드에서 돌린 것

체인 빌드: `py -I -X utf8 tools\wbmerge\chain.py "E:\Toybox's\MBB Toybox\build\fin6" --compare "E:\Toybox's\MBB Toybox\build\ps3\module"` 통과(88초, 12단계. 기준 빌드와 다른 txt 8개는 앞 빌드와 같은 목록이다). 다시 빌드하지 않았다. 이 절의 시험은 `build\fin6` 기준이다. 추가 작업(6절) 뒤의 마지막 통과 빌드는 `build\fin6a`다.

| 시험 | 입력 | 결과 |
| --- | --- | --- |
| `test_oso.py` | `build\fin6\base15` | 통과 |
| `test_oso_preset.py` | `build\fin6\base15` | 통과 |
| `test_oso_eximp.py` | `build\fin6\base15` | 통과 |
| `test_omcs_core.py` | `build\fin6\base16` | 통과 |
| `test_omcs_cmd.py` | `build\fin6\base16` | 통과 |
| `test_omcs_gear.py` | `build\fin6\base16` | 통과 |
| `test_omcs_order.py` | `build\fin6\base16` | 통과 |
| `test_omcs_ai.py` | `build\fin6\base16` | 통과 |
| `test_uis.py` | `build\fin6\11_tweaks` | 통과 |
| `test_ptw_tweaks.py` | `build\fin6\10_features` | 통과 |
| `test_port_features.py` | `build\fin6\09_pctf` | 처음 실패 3건, 시험을 고친 뒤 통과(아래) |
| `test_dfes.py`(조각 4,0~4,3) | `build\fin6\base17` | 네 조각 모두 통과 |
| `tools/wbmerge/test_build_tools.py` | 없음 | 통과 |
| `tools/pctf/test_core.py` | 없음 | 통과 |

`test_port_features.py`의 처음 실패 3건은 모두 같은 옛 단정이다: 봉신 칭호 화면의 '이벤트 트리거는 원본 그대로'(299~303줄, 기능 묶음 셋에서 한 번씩). DSN-62가 이벤트 트리거에 닫기 분기를 더하므로 그 단정을 '원본 연산 60개는 그대로, 마지막 `end_try` 앞에 4개만 더함'으로 고쳤고, 같은 입력으로 다시 돌려 통과했다. 생성기는 그 사이에 바꾸지 않았으므로 `build\fin6`은 그대로다. 고치기 전 판에서 이 단정은 통과했다(2-1의 28건에 들지 않는다).

전체 시험 묶음(`runall.sh`), `test_omcs_group.py`·`test_omcs_growth.py`는 돌리지 않았다(지시서 3절).

## 3. 앞 빌드와 비교 (`build\fin6\module` 대 `build\fin5\module`)

| 구분 | 결과 |
| --- | --- |
| 파일 수 | 213 / 213, 한쪽에만 있는 파일 없음 |
| 해시가 다른 파일 | 2개: `presentations.txt`, `quick_strings.txt`. 나머지 211개(`module.ini`, 번역 csv, `variables.txt`·`scripts.txt`·`menus.txt`·`troops.txt`·`item_kinds1.txt`·`meshes.txt`·`strings.txt` 포함)는 같다 |
| `presentations.txt` | 줄 수 550 / 550, 다른 줄 24(화면 22개의 트리거 줄), 크기 2,722,624 / 2,719,220바이트 |
| `quick_strings.txt` | 줄 수 6,828 / 6,828, 다른 줄 7, 크기 469,210 / 469,204바이트 |

다른 줄이 든 화면 22개: `prsnt_set_vassal_title`(불러오기·이벤트 2줄), `prsnt_mod_options`, `prsnt_pctf_workshop`·`trees`·`editor`·`stats`·`recruit`·`presets`·`settings`·`equip`, `prsnt_uis_main`, `prsnt_oso_garrison`(이벤트), `prsnt_oso_facility`·`patrol`·`config`·`orderpatrol`·`eximp`·`presets`·`preset_edit`, `prsnt_omcs_config`, `prsnt_omcs_detail`, `prsnt_omcs_gear`(불러오기·이벤트 2줄).

다른 문구 7개: `qstr_pctf_s10_open`(DSN-56), `qstr_ptw_info_head`·`qstr_ptw_info_2`(DSN-61), `qstr_oso_fc_why_busy`(DSN-43), `qstr_omcs_ob_ai`(DSN-53), `qstr_omcs_au_re0`(DSN-54), `qstr_dfes_r_hint`(DSN-63).

레코드 수와 이름 순서(새 / 앞):

| 파일 | 레코드 수 | 이름 순서 |
| --- | --- | --- |
| `variables.txt` | 2,716 / 2,716 | 같음 |
| `quick_strings.txt` | 6,826 / 6,826 | 같음 |
| `scripts.txt` | 1,328 / 1,328 | 같음 |
| `presentations.txt` | 133 / 133 | 같음 |
| `menus.txt` | 398 / 398 | 같음 |
| `troops.txt` | 3,242 / 3,242 | 같음 |
| `item_kinds1.txt` | 2,835 / 2,835 | 같음 |
| `meshes.txt` | 913 / 913 | 같음 |
| `strings.txt` | 5,134 / 5,134 | 같음 |

새 전역 변수, 새 병종 슬롯, 새 문구·화면·스크립트 레코드는 없다.

## 4. 커밋

| 커밋 | 내용 |
| --- | --- |
| `2c95512` | fix(pctf): 1-1(DSN-42·55·56·57) |
| `a633f8c` | fix(oso): 1-2(DSN-43~50) |
| `b09f049` | fix(omcs): 1-3(DSN-51·52·53가·54) |
| `1089ea1` | fix(uis): 1-4(DSN-58) |
| `9aaf2c5` | fix(ptw, pf): 1-5(DSN-59·61·62) |
| `55dd0e7` | fix(dfes): 1-6(DSN-63) |
| 이 문서를 담은 커밋 | docs: 수정 보고서 7 |

모두 `fix/final-audit-7`에만 있다. `develop`·`main`·`docs/final-audit`에는 커밋하거나 병합하지 않았고 푸시하지 않았다.

## 5. 확인하지 못한 것

- 게임 화면. 모든 자리·색·문구는 생성 결과와 화면을 그려 재는 시험으로만 확인했다. 특히 DSN-52의 두 색 차이, DSN-58의 좁아진 틈(4~7), DSN-62의 세 버튼 간격(10)과 `닫기` 동작, DSN-51의 아이콘 틈은 게임에서 봐야 한다.
- 인접 저장소(`E:\Toybox's\MB2B Toybox`)와 `E:\Toybox's\` 아래 다른 폴더는 읽지도 쓰지도 않았으므로 상태를 확인하지 않았다. 이 작업의 git·파일 명령은 모두 이 저장소의 절대경로로 냈다.

## 6. 추가 작업 (Task 7-A)

2026-12-05, 같은 브랜치에서 이어서 했다. 대상은 `NEEDS_CONTEXT` 두 건의 결정(DSN-53 (나), DSN-60)과 이 보고서 0절이 알린 두 가지(DSN-64, DSN-65)다. 명세는 `FIX_ORDER_7.md` 5절이다. 네 항목 모두 명세의 첫 수치로 통과했고, 명세가 허락한 다른 값(폭 184~190, 아이콘 x 58~62, 영역 높이 408~442)은 쓰지 않았다. 세이브 호환에 닿는 레코드(문구·변수·스크립트·화면·메뉴·메시)는 더하거나 빼거나 순서를 바꾸지 않았다. 게임은 실행하지 않았고 게임 폴더·세이브 폴더·WSE 폴더에는 아무것도 쓰지 않았다.

### 6-1. 항목별 결과

| 항목 | 결과 | 파일 | 바꾼 것 | 시험 | 잰 값 |
| --- | --- | --- | --- | --- | --- |
| DSN-53 (나) | 수정 | `tools/wbmerge/omcs_ui_order.py` 48·53~56줄 | 042 군사 명령의 명령 버튼 12개 172 x 44 → 186 x 40, y `470 - 84 x 행` → `472 - 84 x 행`(가운데 높이 492·408·324 그대로). 그 아이콘 x `64 + 223 x 열` → `60 + 223 x 열`(y 그대로). `자율 작전`(200)·`명령 취소`(190)는 높이 44 → 40, y 210 → 212(폭·아이콘 그대로, 가운데 높이 232 그대로) | `test_omcs_order.py` `DSN-53(나) 군사 명령 버튼` | 버튼 14·아이콘 14. 가장 좁은 글 여백 12.5(`플레이어 추종`, 앞 1.1). 아이콘과 자기 버튼 4.2(아래 줄 두 버튼은 7.8), 앞 열 버튼과 9. 4열 버튼의 오른쪽 끝 943, 1열 아이콘의 왼쪽 끝 60. 버튼끼리·요소끼리 겹침 없음, 알림 구역 침범 없음 |
| DSN-60 | 수정 | `tools/wbmerge/ptw_tweaks.py` 51·58~62줄 | 091 Pendor Tweaks 설정: `HEAD_DY` 8 → -6. `AREA` (50, 198, 900, 442) → (50, 212, 900, 428)(위 끝 640 그대로). `VIEW_ROWS`·`ROW_H`·`HEAD_H`는 그대로 | `test_ptw_tweaks.py` `DSN-60 영역 높이`, `DSN-60 소제목 간격`, 그대로 둔 `처음 위치에서 영역 아래 끝에 걸쳐 잘리는 요소` | 높이 428 = 34 x 13 - 14. 모든 소제목이 앞 줄과 40·첫 줄과 28, 이웃 줄의 라벨·입력 상자와 겹치지 않음. 맨 위 요소는 소제목이고 잘리지 않음. 걸쳐 잘리는 요소 없음. 영역 아래 끝 212(190 이상) |
| DSN-64 | 수정 | `tools/wbmerge/oso_screens.py` 432줄 | 046 기사단 순찰대(임무 1)의 추적 세력 줄: `text('op_fac', 70, …)`와 `tbutton('op_next', 800, …)`의 y 250 → 246. 그 줄에 딸린 아이콘은 없다. 같은 블록의 원정 일수 줄(`op_xdays`, 임무 4)은 다른 줄이라 그대로 | `test_oso.py` `DSN-64 추적 세력 줄` | `고르기` 아래 끝 283과 `바꾸기`(`op_next`) 위 끝 277 사이 6(앞 2). 줄과 아래 요소 사이 6·30(앞 10·34, 5 이상). 겹침 없음, 알림 구역 침범 없음 |
| DSN-65 | 수정 | `docs/uis-design.md`, `docs/pendor-tweaks-design.md`, `docs/oso/OSO_10_UI_UX.md` | 아래 6-2 | — | — |

### 6-2. 문서 (DSN-65)

| 문서 | 행 | 앞 → 지금 |
| --- | --- | --- |
| `docs/uis-design.md` | 461 | 검색 줄 y 605, 라벨 (40, 614) → y 598, 라벨 (40, 607), 입력칸 (124, 602) (`uis_patch.py`의 `SEARCH_Y = 598`, 라벨 + 9, 입력칸 + 4) |
| `docs/uis-design.md` | 462 | 소지금 (820, 626) → (820, 614), 그 아래 줄 y 598·버튼 y 557을 덧붙임(`GOLD_Y, INFO_Y, PAY_BTN_Y = 614, 598, 557`) |
| `docs/pendor-tweaks-design.md` | 287·296·319 | `최대값(빌드 설정)` → `최대값 (빌드 설정)`. 319행은 지시에 없지만 같은 문구라 함께 고쳤다. 287행은 절 제목이다(이 제목으로 거는 링크는 `docs/`와 `HANDOFF.md`에 없다) |
| `docs/pendor-tweaks-design.md` | 497 | 스크롤 영역 (50, 198)에서 900 x 442 → (50, 212)에서 900 x 428(DSN-60) |
| `docs/pendor-tweaks-design.md` | 498 | 소제목 `줄보다 8 위` → `줄보다 6 아래`(앞 줄과 40, 첫 줄과 28) (DSN-60) |
| `docs/pendor-tweaks-design.md` | 502 | 버튼 216 x 41, x 692~908 → 250 x 41, x 675~925(DSN-59) |
| `docs/oso/OSO_10_UI_UX.md` | 156 | 상세 상자의 줄 y 목록에 추적 세력 줄 250 → 246을 덧붙임(DSN-64) |

`docs/omcs/`와 `docs/ui/`에는 군사 명령 버튼의 크기·자리(172, 44, 470, 64 + 223)나 091의 영역 수치를 적은 줄이 없어 고칠 곳이 없었다(`docs/` 전체를 그 값으로 찾았다. `docs/final/` 제외). `HANDOFF.md`와 `docs/final/`의 다른 문서는 건드리지 않았다.

### 6-3. 시험

검사를 먼저 넣고 고치기 전 판(`build\fin6` 입력)에서 실패를 확인한 뒤 고쳤다.

| 시험 | 고치기 전 | 고친 뒤(`build\fin6a` 입력) |
| --- | --- | --- |
| `test_omcs_order.py`(`base16`) | 실패 1건: DSN-53(나). `플레이어 추종` 여백 1.1, 높이 44, 아이콘 틈 7.2 | 통과 |
| `test_ptw_tweaks.py`(`10_features`) | 실패 2건: 영역 높이 442·`HEAD_DY` 8, 소제목 간격 앞 줄 26·첫 줄 42 | 통과 |
| `test_oso.py`(`base15`) | 실패 1건: DSN-64. `고르기`와 그 아래 버튼 사이 2 | 통과 |
| `test_omcs_core.py`(`base16`) | — | 통과 |
| `test_build_tools.py` | — | 통과 |
| 지시 밖에 더 돌린 것: `test_oso_preset.py`·`test_oso_eximp.py`(`base15`), `test_omcs_cmd.py`·`test_omcs_gear.py`·`test_omcs_ai.py`(`base16`), `test_uis.py`(`11_tweaks`) | — | 모두 통과 |

체인 빌드: `py -I -X utf8 tools\wbmerge\chain.py "E:\Toybox's\MBB Toybox\build\fin6a" --compare "E:\Toybox's\MBB Toybox\build\ps3\module"` 통과(79초, 12단계. 기준 빌드와 다른 txt 8개는 앞 빌드와 같은 목록이다). **마지막 통과 빌드는 `build\fin6a`다.** 빌드 뒤에 `ptw_tweaks.py` 51줄의 주석 한 줄(줄 간격 설명)을 맞췄다. 코드는 바뀌지 않았고 그 뒤에 `test_ptw_tweaks.py`를 다시 돌려 통과했다. `test_dfes.py`, `test_port_features.py`, `tools/pctf`의 시험은 이번에 바뀐 파일을 쓰지 않아 다시 돌리지 않았다.

### 6-4. 앞 빌드와 비교 (`build\fin6a\module` 대 `build\fin6\module`)

| 구분 | 결과 |
| --- | --- |
| 파일 수 | 213 / 213, 한쪽에만 있는 파일 없음 |
| 해시가 다른 파일 | 1개: `presentations.txt`. 나머지 212개는 같다 |
| `presentations.txt` | 줄 수 550 / 550, 다른 줄 3(`prsnt_omcs_orders` 값 52개, `prsnt_ptw_settings` 값 14개, `prsnt_oso_orderpatrol` 값 2개. 세 줄 모두 값의 개수는 같다), 크기 2,722,623 / 2,722,624바이트 |
| 아홉 파일의 레코드 수 | `variables` 2,716, `quick_strings` 6,826, `scripts` 1,328, `presentations` 133, `menus` 398, `troops` 3,242, `item_kinds1` 2,835, `meshes` 913, `strings` 5,134. 모두 앞 빌드와 같고 이름 순서도 같다 |

### 6-5. 커밋

| 커밋 | 내용 |
| --- | --- |
| `bb6262d` | fix(omcs): 추가 작업 DSN-53(나) |
| `3dd80c7` | fix(ptw): 추가 작업 DSN-60 |
| `a9bace2` | fix(oso): 추가 작업 DSN-64 |
| 이 절을 담은 커밋 | docs: 추가 작업 DSN-65와 보고서 6절 |

모두 `fix/final-audit-7`에만 있다. `develop`·`main`·`docs/final-audit`에는 커밋하거나 병합하지 않았고 푸시하지 않았다. 검수 세션의 미커밋 문서(`docs/final/10_design/2_WORK.md`·`3_PROGRESS.md`, `docs/final/11_fix/INGAME_CHECK.md`·`FIX_ORDER_7.md`, `games/mount-blade-warband.md`, `docs/final/*/4_RESULT.md`)는 건드리지 않았고 커밋에 넣지 않았다.

### 6-6. 확인하지 못한 것

- 게임 화면. 042의 버튼 글자가 높이 40에서 얼마나 작아 보이는지와 아이콘 틈, 091에서 소제목이 묶음에 붙어 보이는지와 스크롤했을 때의 줄 자리, 046의 추적 세력 줄 자리는 화면을 그려 재는 시험으로만 확인했다.
- 글 여백은 시험의 글 폭 계산(한글 17, 빈칸 12, 그 밖 10에 높이 / 38을 곱한 값)으로 잰 것이다. 게임 글꼴의 실제 폭과는 다를 수 있다.
- 091의 걸쳐 잘림은 처음 위치(스크롤하지 않은 상태)에서만 검사한다. 스크롤한 위치에서는 줄이 영역 끝에 걸칠 수 있고, 이것은 앞 판(높이 442)에서도 같다.

## 7. 추가 작업 (Task 7-B)

2026-12-05, 같은 브랜치에서 이어서 했다. 시험의 기대값 한 줄만 고쳤다. 생성기는 고치지 않았고 다시 빌드하지 않았다(마지막 통과 빌드는 그대로 `build\fin6a`).

| 구분 | 내용 |
| --- | --- |
| 실패 | 전체 시험에서 `test_ui_icons.py` 1건(`build\fin6a\logs\ui_icons.log`): `prsnt_pctf_editor: 빠진 아이콘 ['edit']` |
| 원인 | DSN-55가 068(`prsnt_pctf_editor`)의 `병종 편집` 버튼 아이콘을 `edit` → `workshop`으로 바꿨는데(`tools/pctf/pctf_screens.py` 773줄 `k.icon('workshop', 754, 216, 32)`), 이 시험의 기대표가 옛 값이었다. 지시서 7의 시험 목록에 이 시험이 없어 1-1에서 돌리지 않았다 |
| 고친 줄 | `tools/wbmerge/test_ui_icons.py` 17줄(앞 16줄): `'prsnt_pctf_editor': 'add link unlink root edit remove check save'` → `'… root workshop remove check save'`. 바로 위 16줄에 까닭을 적은 주석 한 줄을 더했다. 다른 화면의 기대값은 그대로다 |
| 다시 돌린 결과 | `py -I -X utf8 tools/wbmerge/test_ui_icons.py "E:\Toybox's\MBB Toybox\build\fin6a\module"` 통과: 화면 59개, 쓴 그림 76/76, 안 쓴 것 없음. 다른 실패는 없다 |
| 커밋 | 이 절을 담은 커밋 하나(시험 + 보고서). `fix/final-audit-7`에만 있다 |

## 8. 추가 작업 (Task 7-C)

2026-12-05. 수정 7이 `docs/final-audit`(`33756ac`)에 병합된 뒤, 거기서 만든 새 브랜치 `fix/final-audit-8`에서 했다. 시험의 기본 입력 폴더 이름을 최종 빌드 `build\fin6a`로 바꿨다(수정 지시서 2의 12절에서 `fin5`로 맞춘 것과 같은 일). 생성기와 시험의 판정 코드는 고치지 않았고 다시 빌드하지 않았다.

| 구분 | 내용 |
| --- | --- |
| 바꾼 것 | `tools/wbmerge`의 시험 13개에서 `fin5` → `fin6a` 18곳(경로 조각 `'build', 'fin5', …` 8곳, 사용법 독스트링 10곳): `test_dfes.py` 1, `test_latefix.py` 2, `test_omcs.py` 1, `test_omcs_core.py` 1, `test_oso.py` 2, `test_oso_cheat.py` 1, `test_oso_eximp.py` 2, `test_oso_gmq.py` 1, `test_oso_orders.py` 2, `test_oso_pick.py` 1, `test_oso_preset.py` 1, `test_oso_sets.py` 1, `test_ui_icons.py` 2. `tools/` 아래 `*.sh`·`*.ps1`과 `tools/pctf`에는 `fin5`가 없었다 |
| 인자 없는 실행 | `test_ui_icons.py`(화면 59개, 쓴 그림 76/76, 안 쓴 것 없음), `test_latefix.py`, `test_oso_gmq.py`, `test_oso_pick.py`, `test_oso_sets.py` 모두 통과. `build\fin6a`의 `module`·`12_uis`·`base15`를 읽는다 |
| 남긴 줄 | `tools/wbmerge/README.md` 34·75행의 `build\fin5` 기준 문장 두 곳(지시대로 그대로. 검수 세션이 최종 시험 결과와 함께 고친다). 과거 일을 적은 기록 주석에는 `fin5`가 없었다. `grep -rn fin5 tools`에 남는 것은 그 두 행과 `__pycache__`의 옛 `.pyc`(git이 추적하지 않는 파일)뿐이다 |
| 커밋 | 이 절을 담은 커밋 하나(시험 13개 + 보고서). `fix/final-audit-8`에만 있다. `develop`·`main`·`docs/final-audit`에는 커밋하거나 병합하지 않았고 푸시하지 않았다 |

## 출처

- `docs/final/11_fix/FIX_ORDER_7.md`(수정 지시서 7)
- `tools/pctf/`, `tools/wbmerge/`의 생성기와 시험(위 표의 파일·줄)
- 빌드 산출물 `build\fin6`(새 빌드), `build\fin6a`(추가 작업 뒤의 마지막 통과 빌드), `build\fin5`(앞 빌드), `build\ps3\module`(기준 빌드)
- 게임 번역 파일 `languages\ko\ui.csv`의 `ui_battle_size`(읽기만 했다)
