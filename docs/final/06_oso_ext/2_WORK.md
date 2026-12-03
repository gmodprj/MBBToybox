# OSO 확장(OSO_18~OSO_23, 빌드 16·17단계) 최종 검수 작업 문서

Dec 04, 2026 · @claude

성채 내보내기/가져오기(OSO_18), 기사단 확장(OSO_19), 재검수·치트·설정 파일(OSO_20), 기사단 관계·기사단장 퀘스트 치트(OSO_21), 순찰대 거점 고르기(OSO_22), 순찰대 10개와 프리셋(OSO_23)을 문서·생성기 코드·설치본 `build\ps3`(기준일 2026-12-04, Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete) 기준으로 읽기 전용 검수했다. 지적은 문서 정합성 10건(중 5·하 5), 코드 13건(중 2·하 11), 시험 공백·게임 미확인 27건, 정리 후보 7건이다. 심각도 `상`은 없다.

## 1. 검수 범위와 읽은 파일

범위: OSO 확장 6개 문서와 그 생성기·시험, 16·17단계 접점(`oso_patch.py` 조립 순서, OMCS 쪽 훅). OSO 본편(P1~P21)과 OMCS 본편은 접점만 봤다. 시험·빌드·게임은 실행하지 않았다(읽기와 읽기 전용 집계만).

| 구분 | 파일 |
| --- | --- |
| 문서 | `HANDOFF.md` 1절(7~13줄)·5-10절·5-12~5-16절·6절, `docs/oso/OSO_18_EXPORT_IMPORT.md`, `OSO_19_ORDERS.md`, `OSO_20_ORDERS_RECHECK.md`, `OSO_21_ORDER_QUEST_CHEAT.md`, `OSO_22_PATROL_BASE_PICK.md`, `OSO_23_PRESETS.md`(전부), `OSO_10_UI_UX.md` 1-1·2절, `OSO_16_NEXT.md`, `OSO_DECISIONS.md` A125~A139, `games/mount-blade-warband.md` 125줄 |
| Antigravity | `docs/review/antigravity/review_pick.md`·`changes_pick.md`·`changes_gq_fix.md`·`changes_rows.md`(전부), `review_od_ui.md`·`review_gq_ui.md`(목차와 우선순위 표), `review_rows.md`(목차) |
| 생성기 | `tools/wbmerge/oso_eximp.py`, `oso_orders.py`, `oso_cheat.py`, `oso_sets.py`, `oso_gmq.py`, `oso_pick.py`, `oso_preset.py`, `omcs_preset.py`(전부), `oso_patch.py` 180~253·493~539줄, `oso_ui.py` 40~163줄, `oso_const.py`(상수), `oso_scripts.py`(버전 4 이전·순찰대 판단·`oso_op_xset`), `omcs_army.py` 143~198줄, `omcs_core.py` 189~195줄, `omcs_patch.py` 143~145·230~235줄, `omcs_order.py` 16~17줄, `oso_layout.json` |
| 시험·도구 | `test_oso_cheat.py`(전부), `test_oso_eximp/orders/sets/gmq/pick/preset.py`·`test_omcs_preset.py`(절 제목과 Grep), `test_ui_icons.py`, `test_oso.py`(연산 부분), `runall.sh`, `oso_preview.py`·`od_probe.py`(머리말) |
| 설치본 | `build\ps3\module`의 `variables.txt`·`presentations.txt`·`quick_strings.txt`·`meshes.txt`·`menus.txt`, `build\ps1\logs\summary.txt`, `build\pk2`·`gq6`·`od8`·`ps2` 모듈 txt(바이트 비교), 게임 폴더 `Resource\oso_ui.brf`(바이트 비교만) |

## 2. 검수 항목과 결과

| 항목 | 결과 | 비고 |
| --- | --- | --- |
| 1. 새 변수·store 슬롯 겹침, 문서 수치 | 지적 3건 | 변수 2197·2198~2213·2214~2220은 문서와 일치. OSO_23의 새 변수 5개(2221~2225) 번호가 문서에 없다(OSX-D01). 병종 슬롯은 `_2` 0~469, `_3` 95~98·100~120, `_4` 0~204, `_5` 0~699가 서로 겹치지 않는다. `trp_oso_store_8` 안에서만 잠재 겹침(OSX-C04). OSO_18 문서의 시설 12개는 지금 13개(OSX-D02) |
| 2. 내보내기/가져오기 | 지적 3건 | 갈래별 한 번 제한(`oso_ei_done` 비트), 지문 거부, PCTF 환급, 건물 '높은 쪽' 규칙은 코드와 문서가 맞다. 13번째 시설(개인 기사단 지부)과 OSO_19~23 상태의 범위가 문서에 없다(OSX-D02·D10). 병종 번호 상한 검사 없음(OSX-C08) |
| 3. 치트 + 설정 파일, `splice()` | 지적 3건 | `splice()`는 표식 개수가 다르면 `PortError`로 멈춘다(`oso_cheat.py:57-64`). 표식 없이 끼우는 곳 4군데(OSX-C05). 치트 8개가 설정 파일에 들어가고 읽을 때 0~1로 자른다. 문서·주석은 '7개'(OSX-D07). 빈 자리 덮어쓰기 이름(OSX-C06) |
| 4. 퀘스트 치트 | 지적 2건(하) | `처음으로`(1~4단계만)·`재건 끝내기`·단계 이동·소속 바꾸기에 확인 패널이 있다(`oso_gmq.py:288-298`). 레지스터 재사용(OSX-C09), 문구 레지스터(OSX-C10). 원본 대화 결과와의 연산 단위 대조는 하지 못했다(5절) |
| 5. 거점 고르기 | 지적 1건(하) | 60개 상한, 0개일 때 1쪽, 8줄 쪽 계산 정상. `OD_OWN = 1035`는 `trp_oso_store_3`의 다른 쓰임(10~15, 100~291, 460·461, 900~959, 970~1029, 2000~, 2600~)과 겹치지 않는다. 필터를 바꾼 뒤 `정하기`(OSX-C11) |
| 6. 프리셋 | 지적 4건 | 20자리, 키 `k<종류>p<자리>n/t/c/a/m`, 이름 대조로 다른 빌드 병종 제외, 주둔군 우선 + 자금 한도 안 모집, 귀족 신병 주간 인원, A139 비율 축소(602명 → 199·100·1 재현, 합계 = 최대, 0명 병종 제거), 버전 4 기록 이전 한 번만(`oso_scripts.py:46-63`)은 문서와 맞다. 화면 좌표(OSX-C02), 슬롯 겹침(OSX-C04), 예상 비용(OSX-C07), 치트와 0 나누기(OSX-C01) |
| 7. 화면 규칙, Antigravity '적용 안 함' | 지적 2건 | 글자 버튼(`create_button_overlay`) 없음. `qstr_oso_*`·`qstr_omcs_*` 문구는 한글 2,350자 + ASCII만(설치본 전수 집계, 금지 기호 0). 알림 구역 위반은 OSX-C02·C03. 문서에는 리뷰 가운데 '적용하지 않은 것' 목록이 따로 없다(적용한 것만 표로 있음). 우선순위 표(od 10개·gq 12개·pick 11건)는 OSO_20 4절·OSO_21 4절·OSO_22 4절의 적용 표와 대조해 빠진 항목을 찾지 못했다. OSO_23의 두 화면은 Antigravity 리뷰를 거치지 않았다(OSO_23 문서에 리뷰 기록 없음) |
| 8. 문서별 시험 건수·설치본 | 지적 2건 | 아래 표. 40·43·44·47·48과 화면 53·55·56·57·59는 구성과 맞는다. `ps3`만 총 건수와 최종 코드 전체 실행 기록이 없다(OSX-D06) |
| 9. 못 본 것 수집 | 27건 | 3-3절 |

시험 건수·설치본 대조(항목 8, `ps3` 기준):

| 시험한 빌드(설치본) | 적힌 곳 | 적힌 건수·화면 | 구성(직접 계산) | 판정 |
| --- | --- | --- | --- | --- |
| `ei1`(설치 `ei2`) | `HANDOFF.md:413`, `OSO_18_EXPORT_IMPORT.md:182` | 40/40 + `test_dfes` + `test_oso_eximp`, 화면 52(`test_ui_icons.py:52` 주석) | `runall.sh` 40(= 1 + 10 + 5 + 12 + 12) | 일치. `HANDOFF.md:410`의 "지금은 `fa4`"는 낡음(OSX-D08) |
| `fa4` | `HANDOFF.md:429`(5-11절, 이 단위 밖) | 43/43 | 40 + dfes + ui_icons + eximp | 일치 |
| `od2` | `HANDOFF.md:450`, `OSO_19_ORDERS.md:67` | 44/44, 화면 53 | 40 + dfes + ui_icons + eximp + orders | 일치 |
| `od8` | `HANDOFF.md:465` | 총 건수 없음, 화면 55·그림 70 | 40 + 4(orders·cheat·sets·eximp) + ui_icons + dfes = 46 | 합계 미기재(OSX-D06) |
| `gq6` | `HANDOFF.md:481`, `OSO_21_ORDER_QUEST_CHEAT.md:105,157` | 47건, 화면 56·그림 76 | 40 + 5 + 1 + 1 | 일치 |
| `pk2` | `HANDOFF.md:498`, `OSO_22_PATROL_BASE_PICK.md:102` | 48건, 화면 57 | 40 + 6 + 1 + 1 | 일치 |
| `ps3` | `HANDOFF.md:514`, `OSO_23_PRESETS.md:126` | 총 건수 없음, 화면 59 | 40 + 8 + 1 + 1 = 50 | 로그는 `build\ps1\logs`뿐이고 `summary.txt`에 `oso exit=1`·`omcs_core exit=1`이 남아 있다. `ps3` 폴더에 로그 없음(OSX-D06). 화면 59는 `build\ps3\module\presentations.txt` 집계(pctf 13 + oso 22 + omcs 24)와 일치 |

설치본 사이 txt 차이는 문서와 같다(바이트 비교): `od8`→`gq6` 6개, `gq6`→`pk2` 5개, `pk2`→`ps3` 7개(menus·meshes·presentations·quick_strings·scripts·simple_triggers·variables), `ps2`→`ps3` 2개(quick_strings·scripts).

## 3. 발견 사항

### 3-1. 문서 정합성

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| OSX-D01 | 중 | `docs/oso/OSO_23_PRESETS.md:118`, `HANDOFF.md:513` | OSO_23이 더한 전역 변수 5개의 번호가 어느 문서에도 없다. `oso_c_command_n1~n3` = 2221~2223, `oso_c_ps_mul` = 2224, `oso_ch_preset` = 2225. 문서는 "OSO 변수 배치 끝"이라고만 적었고, OSO 변수가 221 → 226개가 됐지만 총수 2716은 그대로(예비 칸 5개 소비)라는 것, `oso_c_command_per`(2136)가 자리만 남은 미사용 변수라는 것도 없다. OSO_18~22는 번호를 적어 왔다(2197, 2198~2213, 2214~2220) | `tools/wbmerge/oso_layout.json` 끝 5개, `build/ps3/module/variables.txt` 2221~2225번, `oso_const.py:582`. `pk2`는 2221번이 `omcs_pad_0`, `ps3`는 2226번 | OSO_23 8절 또는 새 절에 변수 번호 표를 더하고 HANDOFF 5-16 '코드' 줄에 한 줄 | 확정 |
| OSX-D02 | 중 | `docs/oso/OSO_18_EXPORT_IMPORT.md:28,133,172` | 문서는 시설 12개, 키 `b1~b12`, 등급 보관 슬롯 170~181이라고 적었다. OSO_19가 13번째 시설 `cko`(개인 기사단 지부)를 더해 지금은 `b1~b13`, 슬롯 170~182다. 가져오면 개인 기사단 지부가 명예·보석 조건 없이 생기는데(건물 '높은 쪽' 규칙) 이 동작이 OSO_18·OSO_19 어디에도 없다 | `oso_const.py:21-22`(FACILITIES 13개), `oso_eximp.py:22,195,248,251-253` | OSO_18 3·9-1·9-4절 수치 고침, OSO_19에 '가져오기로 지부가 생김' 한 줄. 의도가 아니면 사용자 결정 필요 | 확정 |
| OSX-D03 | 중 | `HANDOFF.md:513` | 설치본을 "`build\ps3`(txt 7개 + `Resource\oso_ui.brf`, 새 메시 `oso_row_c`)"라고 적었지만 `build\ps3`에는 brf가 없다. 실제 파일은 `build\ps2\res\Resource\oso_ui.brf`(게임 폴더와 바이트 일치). `OSO_23_PRESETS.md`에는 새 메시·brf·`oso_meshes.py` 변경이 아예 없다(`games/mount-blade-warband.md:125`에만 있음). txt만 다시 설치하면 순찰대 칸이 그려지지 않는다 | `build\ps3\module`에는 txt·`languages`·`module.ini`만 있음, `oso_meshes.py:15`(`'c': 172`), `oso_screens.py:386` | HANDOFF 5-16과 OSO_23에 brf 경로(`build\ps2\res`)와 생성 방법을 적는다 | 확정 |
| OSX-D04 | 중 | `docs/oso/OSO_23_PRESETS.md:61`, `HANDOFF.md:513` | OSO_23 3절은 "`pk2`로 되돌리면 순찰대 기록을 잃는다 … 문서와 HANDOFF에 적는다"고 했지만 HANDOFF 5-16의 되돌리기 설명은 "그 백업을 모듈 폴더에 다시 복사"뿐이다. `ps3`에서 저장한 세이브는 기록이 `trp_oso_store_5`로 옮겨진 뒤라는 경고가 없다 | `oso_scripts.py:46-63`(옛 칸을 0으로 지움) | HANDOFF 5-16 설치본 줄에 경고 한 줄 | 확정 |
| OSX-D05 | 중 | `docs/oso/OSO_20_ORDERS_RECHECK.md:136,148` | "지휘관 상태 고정(… 해석기 시험만)", "모두 해석기 시험으로 확인했다"고 적었지만 저장소에는 `oso_ch_rank`·`oso_ch_state`를 켜는 시험이 없고, `oso_ch_mfree`도 프리셋 경로 한 군데뿐이다. 같은 문서 84줄은 "OMCS 훅은 표식 개수 검사 + 꺼짐 동작"이라고 해 문서 안에서도 서로 다르다 | `tools/` 전체 Grep: `oso_ch_rank`·`oso_ch_state`는 `oso_cheat.py`·`oso_layout.json`에만, `oso_ch_mfree`는 `test_omcs_preset.py:34,87,195` | 문서를 '켬 동작 시험 없음'으로 고치거나 시험을 더한다(OSX-T07·T08·T21) | 확정 |
| OSX-D06 | 하 | `HANDOFF.md:514`, `docs/oso/OSO_23_PRESETS.md:126`, `HANDOFF.md:465` | `ps3`의 시험 기록이 다른 설치본과 달리 총 건수가 없고, 전체 40건의 로그가 `build\ps1\logs`(실패 2건이 그대로 남은 `summary.txt`)다. HANDOFF는 프리셋·치트·설정 파일·화면·DFES만 열거하고 OSO_23은 "OSO_19~22 시험"을 포함한다고 적어 범위가 다르다. `od8`도 총 건수(46)가 없다 | `build\ps1\logs\summary.txt`, `build\ps3`에 로그 폴더 없음 | 컨트롤러의 오늘 전체 실행 결과로 HANDOFF 5-16을 "50건(40 + 8 + 아이콘 + DFES)"처럼 고친다 | 확정 |
| OSX-D07 | 하 | `tools/wbmerge/oso_sets.py:4`, `docs/oso/OSO_20_ORDERS_RECHECK.md:93` | 설정 파일이 담는 치트를 "7개"라고 적었다. OSO_23 뒤로 8개(`oso_ch_preset`). OSO_20 5절 치트 표에도 `프리셋 제한 없음`이 없다(OSO_23 8절에만) | `oso_cheat.py:24,44-46` | 7 → 8, OSO_20 5절에 OSO_23 참조 한 줄 | 확정 |
| OSX-D08 | 하 | `HANDOFF.md:410`, `docs/oso/OSO_19_ORDERS.md:12`, `docs/oso/OSO_16_NEXT.md:7,33` | 낡은 '지금' 표기: 5-10절 "지금은 `fa4`", OSO_19 "`build\od2`(현재 설치본)", OSO_16_NEXT "지금 설치본(`pk2`) … 다음 결정 번호는 A132". 지금 설치본은 `ps3`, 결정은 A139까지 썼다 | `HANDOFF.md:13`, `OSO_DECISIONS.md:127` | '당시'로 바꾸거나 `ps3`·A140으로 고친다 | 확정 |
| OSX-D09 | 하 | `docs/oso/OSO_10_UI_UX.md:27` | 알림 구역 범위가 문서마다 다르다. 규칙 문서는 x 20~360, Antigravity 리뷰·변경표와 코드 주석은 x 0~380 | `docs/review/antigravity/review_pick.md:3`, `changes_gq_fix.md:7`, `oso_gmq.py:213`, `oso_orders.py:344`(20~360) | 한 값으로 통일(넓은 쪽 0~380 권장) | 확정 |
| OSX-D10 | 하 | `docs/oso/OSO_18_EXPORT_IMPORT.md:107`(7절) | '들지 않는 것'에 OSO_19~23 상태가 없다. 귀족 신병 인원, 전투력 강화 단계, 개인 기사단 장비·성별, 치트, 순찰대 기록은 내보내지 않는데 개인 기사단 지부 등급만 간다(OSX-D02) | `oso_eximp.py:195`(건물)·창고·주둔군·자금 갈래만 씀 | 7절에 한 줄 | 확정 |

### 3-2. 코드 결함

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| OSX-C01 | 중 | `tools/wbmerge/omcs_army.py:195`, `oso_cheat.py:107` | 치트 `비용, 유지비 면제`(`oso_ch_mfree`)를 켜면 `omcs_price`가 0을 돌려주는데, 자동 편성 군대의 보충 계획(`omcs_plan` 보충 모드)이 가드 없이 `store_div :l32 :l23 :l33`(남은 예산 / 1명 값)을 한다. 모자란 병종 줄마다 0으로 나눈다. 프리셋 경로(`omcs_preset.py:93`, `oso_preset.py:249`)는 `gt 값 0` 가드가 있다. 이 조합의 시험이 없고(해석기는 Python 나눗셈이라 시험이 있었다면 멈췄다) 게임 확인은 지휘관 모집 화면뿐이다 | `omcs_army.py:171-172,191,195`, `test_oso.py:72`, `test_omcs_preset.py:87`(프리셋 경로만) | `try_begin, gt :l33 0, store_div …` 가드를 더하고 시험 추가. 게임에서 치트를 켜고 자동 편성 군대 보충을 확인 | 코드 경로 확정, 엔진 결과(오류 알림·0 처리·멈춤) 추정 |
| OSX-C02 | 중 | `tools/wbmerge/oso_preset.py:300-301,381-382,393` | 프리셋 목록·구성 화면의 왼쪽 목록 쪽 버튼과 문구가 알림 구역 안에 있다. `이전` (60, 150, 폭 96), 쪽 문구 (237, 150), `다음` (319, 150)과 구성 화면의 합계 문구 `ps_total` (60, 100). OSO_10 1-1절(버튼·글자 금지) 위반이고, 같은 문제를 OSO_20~22에서는 모두 구역 밖으로 옮겼다 | `OSO_10_UI_UX.md:27`, 버튼 좌표 기준은 `changes_pick.md:33`(x = 왼쪽 끝, 실제 y = 값 - 5 ~ + 31) | 쪽 버튼을 목록 바탕 위·오른쪽(예: 거점 고르기처럼 x 394 이상)이나 y 190 위로 옮기고 게임에서 확인 | 확정 |
| OSX-C03 | 하 | `tools/wbmerge/oso_orders.py:343`, `oso_cheat.py:142`, `oso_eximp.py:369-371` | 알림 구역에 남은 글자. 강화 탭의 고른 기사단 비용 줄 `od_imp_sel` (70, 174), 치트 화면 안내 `ch_note` (500, 134 가운데 정렬, 문구가 길어 왼쪽이 x 360 안쪽으로 들어감), 내보내기 상태 줄 (500, 86 가운데 정렬) | `OSO_10_UI_UX.md:27`. `OSO_20_ORDERS_RECHECK.md:120`은 치트 안내를 y 250으로 옮겼다고 적었는데 OSO_21 뒤 다시 y 134 | 구역 밖으로 옮기거나 문서에 '허용'으로 적는다 | 좌표 확정, 실제 가림 정도 추정 |
| OSX-C04 | 하 | `tools/wbmerge/oso_preset.py:34-36` | `trp_oso_store_8` 안에서 후보 인원 칸 `CCNT` 2601 + 최대 1500 = 2601~4100이 모집 범위 칸 `P_OK` 3000·`P_NB` 3001·`P_K` 3010~·`P_L` 3100~3500과 겹친다. 후보가 400개를 넘는 것은 치트 `프리셋 제한 없음`일 때뿐이고, 그때는 인원을 화면에 쓰지 않으며 값을 읽기 전에 늘 `oso_ps_prep`를 다시 부르므로 지금은 증상이 없다 | `oso_preset.py:124-130,196-200,377-380`, 머리말 9~10줄 | `CCNT`를 4000 뒤로 옮기거나 `CMAX`를 398로(세이브에 남는 값이 아니라 옮겨도 호환 문제 없음) | 확정(잠재) |
| OSX-C05 | 하 | `tools/wbmerge/oso_cheat.py:71,82,107,110` | 치트 훅 가운데 4곳은 `splice()`를 쓰지 않고 스크립트 끝(또는 끝 한 칸 앞)에 무조건 끼운다. 대상 스크립트의 끝 모양이 바뀌면 빌드가 멈추지 않고 조용히 틀어진다. C01의 `omcs_price`가 그 하나 | `oso_cheat.py:57-64`(다른 곳은 표식 개수 검사) | 끝 연산을 표식으로 검사(`splice(… ['assign reg0 :l2'])`) | 확정 |
| OSX-C06 | 하 | `tools/wbmerge/oso_sets.py:131-133,147-151` | 빈 자리를 고르면 `덮어쓰기`가 보이고, 이름 칸이 비어 있으면 그 자리의 표시 이름(빈 자리 문구)이 저장 이름으로 등록된다 | `oso_sets.py:150`(`str_is_empty 23` → `s3` 복사) | 빈 자리에서는 `덮어쓰기`를 숨기거나 자동 이름을 쓴다 | 코드 경로 확정, 화면 결과 추정 |
| OSX-C07 | 하 | `tools/wbmerge/oso_preset.py:152` | 프리셋 카드의 '모집 예상 비용'이 치트 `비용 무료`·`비용, 유지비 면제`를 반영하지 않는다(실제 모집은 0). 귀족 신병은 남은 주간 인원이 0이어도 판정이 '모집으로 채움'이라 `사용 가능`·비용 0으로 나온다(실제로는 채워지지 않음, 문서 6절의 부분 적용과는 맞음) | 실제 값은 `oso_preset.py:247-249`, `omcs_preset.py:85` | 판정에서 치트와 남은 인원을 반영하거나 문구로 알림 | 확정 |
| OSX-C08 | 하 | `tools/wbmerge/oso_eximp.py:286-287` | 가져오기가 주둔군 병종 번호의 상한을 검사하지 않는다(아이템은 261줄에서 `is_between`). 지문 검사(240~241줄)가 더 새 빌드 파일을 막으므로 손으로 고친 파일에서만 문제 | `oso_eximp.py:240-241,261` | `is_between :l 1 n_trp` 추가 | 확정 |
| OSX-C09 | 하 | `tools/wbmerge/oso_gmq.py:131,137,155` | `oso_gq_step`이 2·3단계 분기에서 `:l0`·`:l1`을 거점 값으로 덮어쓴 뒤 155줄에서 다시 단계 비교에 쓴다. 거점 번호가 단계 값과 달라 지금은 동작하지만 우연에 기댄다 | 같은 줄 | 분기 안에서 다른 지역 변수 사용 | 확정(증상 없음) |
| OSX-C10 | 하 | `tools/wbmerge/oso_gmq.py:68-74` | 문구가 `{s7}`·`{s8}`을 쓴다. OSO_10 2절은 `s6~s8`을 화면 문구에 쓰지 않도록 했다. 문구 사이에 `get_knighthood_order_info` 호출이 없어 동작은 정상 | `OSO_10_UI_UX.md:38` | `s0~s5`로 바꾸거나 규칙 문서에 예외 명시 | 확정(증상 없음) |
| OSX-C11 | 하 | `tools/wbmerge/oso_pick.py:129-130`, `oso_scripts.py:881-884` | 줄을 고른 뒤 탭을 바꿔 그 거점이 목록에서 사라져도 `정하기`가 남아 처음 고른 거점으로 정해진다(카드에 이름은 계속 보임). 원정에서 그 거점이 그사이 적이 아니게 되면 `oso_op_xset`이 다른 적 거점을 알림 없이 고른다 | 같은 줄 | 필터를 바꿀 때 선택을 비우거나 그대로 둔다고 문서에 적는다 | 확정 |
| OSX-C12 | 하 | `tools/wbmerge/oso_patch.py:505` | 개인 기사단 지부 공사를 취소할 때 돌려주는 보석 수가 시작 때 쓴 수가 아니라 취소 시점의 설정값이다. 그사이 수치 설정을 바꾸면 더 받거나 덜 받는다 | 같은 줄 | 시작 때 쓴 수를 기록하거나 한계로 문서화 | 확정 |
| OSX-C13 | 하 | `tools/wbmerge/oso_scripts.py:666`, `oso_preset.py:124-130,242` | `oso_op_avail`이 순찰대 판단 때마다 `oso_ps_opcan` → `oso_ps_prep`(기사단마다 `oso_lines`)를 부른다. 프리셋 순찰대가 여럿이고 `모든 기사단 모집` 치트를 켜면 1시간 판단 비용이 커질 수 있다 | 같은 줄 | 측정 뒤 필요하면 `prep` 결과를 판단 한 번에 한 번만 | 추정(미측정) |

확인했지만 지적 없음: 글자 버튼 미사용, 금지 기호·영어 잔재 없음(설치본 `qstr_oso_*` 1,175개), 시험용 선택지(`odset` 등)가 설치본 `menus.txt`에 없음, 새 화면 8개가 OSO 화면 목록 끝에 차례로 붙음, 17단계 이후 병종(3124~)이 모두 영웅이라 프리셋 읽기의 `n_trp` 상한이 일반 병종을 빼지 않음, 기사·하사관 대응(`trp_dragon_knight` 328 ↔ `trp_dragon_drake` 385, 개인 기사단 347 ↔ 404).

### 3-3. 시험 공백·게임 미확인

| ID | 항목 | 출처 문서 | 지금도 유효한가 | 확인 방법 제안 |
| --- | --- | --- | --- | --- |
| OSX-T01 | 새 게임에서 성채를 해금한 뒤 가져오기 | `OSO_18` 9-6절, `OSO_16_NEXT.md:47`, HANDOFF 5-10 | 유효(같은 게임에 가져오기만 확인) | 새 게임 + 치트로 요새 해금 뒤 `osoexport1` 가져오기, 저장 안 함 |
| OSX-T02 | 다른 기사단 기록 가져오기, PCTF 병종이 섞인 주둔군(대응·환급) | 같음 | 유효(해석기만) | 소속이 다른 세이브에서 가져와 환급 줄 확인 |
| OSX-T03 | 접두사 아이템이 든 창고 가져오기 뒤 창고 화면 | 같음 | 유효(해석기만) | 가져온 뒤 창고·재고 화면에서 접두사 표시 |
| OSX-T04 | 더 새 빌드에서 내보낸 파일의 지문 거부 한계 | 같음 | 유효(구조적 한계, 수만 비교) | 문서 유지 |
| OSX-T05 | 개인 기사단 지부(13번째 시설)의 내보내기·가져오기 | 없음(이 검수) | 유효. `test_oso_eximp.py`에 `cko` 단언 없음, 게임 확인 기록 없음 | 지부 없는 세이브로 가져와 기사단 화면 확인(OSX-D02 결정 뒤) |
| OSX-T06 | 기사단 확장을 넣은 세이브를 이전 빌드로 되돌리기 | `OSO_19` 3-2절 | 유효(미확인) | 필요하면 사본 세이브로 |
| OSX-T07 | 치트 `계급 제한 해제` | `OSO_20` 7-3절, HANDOFF 5-13 | 유효. 게임 미확인이고 해석기 시험도 없음(OSX-D05) | 군사 본부 등급이 낮은 세이브(새 게임)에서 모집·승급 |
| OSX-T08 | 치트 `지휘관 상태 고정`(부상 회복·충성도 100) | 같음 | 유효. 게임·해석기 모두 없음 | 부상 지휘관이 있는 상태로 하루 경과 |
| OSX-T09 | 귀족 신병 모집가 0 수정 | 같음 | 게임 미확인(해석기는 `test_oso_cheat.py:67-69`) | 수치 설정에서 0으로 두고 모집 |
| OSX-T10 | `od8` 주급 표시(면제 중 모집 화면 `주급 0`) | `OSO_20` 7-3절 | 게임 미확인 | 치트를 켜고 지휘관 모집 상세 |
| OSX-T11 | `oso_ck_open` 사용 불가 경로의 해석기 시험 | `OSO_20` 2절 | 유효(표식 검사로 대신) | 시험 추가 |
| OSX-T12 | `menu_upgrade_screen` 훅 흐름의 해석기 시험 | `OSO_20` 2절 | 일부 해소: 장비 개선·교체 완료는 게임에서 확인(HANDOFF 5-12), 해석기 시험만 없음 | 그대로 둬도 됨 |
| OSX-T13 | 사자 기사단 지부 회관에 직접 들어가 본 결과 | `OSO_21`, HANDOFF 5-14 | 유효 | 퀘스트 치트로 단계를 옮긴 뒤 회관 대화 |
| OSX-T14 | 새 게임 요새의 본부·모집소·시설 외 화면 | 같음 | 유효 | 새 게임 + `재건 끝내기` 뒤 화면 순회 |
| OSX-T15 | 어두운 목록 바탕(안 A): DFES와 나머지 목록 화면 | `OSO_21` 7-1절 | 일부 해소(거점 고르기·프리셋 목록은 OSO_22·23에서 봄). DFES·OMCS 그룹·영주 화면은 해석기만 | 게임 확인 계획에 화면 순회로 |
| OSX-T16 | 원본 결함 후보 "소속 0으로 4단계 승리" | `OSO_21` 2-3절 | 게임 미확인 | 재현 가치가 낮으면 문서 유지 |
| OSX-T17 | 군사 명령 목표 고르기 화면(`prsnt_omcs_target`)의 탭·8줄 | `OSO_22` 7절, HANDOFF 5-15 | 유효(해석기만) | 군대를 편성한 뒤 명령 → 목표 고르기 |
| OSX-T18 | 나가 있는 순찰대의 기준 거점 바꾸기(AI 재설정) | 같음 | 유효(해석기만) | 순찰대 출동 뒤 `고르기`, 쫓는 적 + 1시간 단위로 관찰 |
| OSX-T19 | 출동한 프리셋 순찰대의 귀환·재보충 | `OSO_23` 10절, HANDOFF 5-16 | 유효(해석기만) | 출동 뒤 시간 경과, 모집 기록·자금 확인 |
| OSX-T20 | 편성 뒤 구할 수 없게 된 병종을 보충하지 않는 것(A135) | 같음 | 유효(해석기만) | 지부 거점을 잃게 한 뒤 재보충 |
| OSX-T21 | OMCS 쪽 치트 3종의 켬 동작 해석기 시험 | 없음(이 검수, OSX-D05) | 유효. `oso_ch_mfree`는 프리셋 경로 한 건뿐 | `test_oso_cheat.py`에 17단계 시험 추가 |
| OSX-T22 | `비용, 유지비 면제`를 켠 상태의 자동 편성 군대 보충(OSX-C01) | 없음(이 검수) | 유효. 시험·게임 모두 없음 | 치트를 켜고 병력이 모자란 군대를 요새에서 보충 |
| OSX-T23 | `ps3` 최종 코드의 전체 시험 재실행 | HANDOFF 5-16 | 컨트롤러가 오늘 실행 중. 결과로 OSX-D06 정리 | 실행 결과 반영 |
| OSX-T24 | 버전 3 → 4 순찰대 기록 이전(나가 있는 순찰대가 있는 세이브) | `OSO_23` 3절 | 해석기 시험 있음(`test_oso_preset.py` 1절). 게임에서 '출동 중인 순찰대가 있던 세이브'로 봤는지는 문서에 없음 | `p23`에서 불러온 직후 순찰대 화면의 기존 편성·출동 상태 |
| OSX-T25 | 프리셋 화면 쪽 버튼과 왼쪽 아래 알림의 겹침(OSX-C02) | 없음(이 검수) | 유효. 게임 확인 기록은 "배치 정상"뿐 | 쪽을 넘기며 알림이 뜨는 동작(적용·모집)과 겹치는지 |
| OSX-T26 | 프리셋 목록 문구 "새로 만들기로 구성합니다"와 버튼 이름 `구성` | `OSO_23_PRESETS.md:144` | 유효, 고치지 않음(`oso_preset.py:59,321`) | 문구 수정 |
| OSX-T27 | 설정 파일의 `osochpreset` 키 왕복, 빈 자리 덮어쓰기 이름(OSX-C06) | `OSO_23` 8절 | 해석기만(HANDOFF 5-16 "설정 파일 통과"), 게임 미확인 | 치트를 켠 채 저장 → 다른 세이브에서 불러오기 |

### 3-4. 정리 후보

| ID | 대상 | 이유 |
| --- | --- | --- |
| OSX-X01 | 시험 기본 입력: `test_oso_eximp.py:3`(`build\rv11\base15`), `test_oso_orders/cheat/sets/gmq/pick/preset.py:3`(`build\fa4\base15`), `oso_preview.py`(`build\od8`) | 낡은 기본값. `fa4`에는 새 아이콘이 없어 인자 없이 돌리면 실패한다고 HANDOFF 5-13이 이미 적었다. `ps3`로 올리거나 인자를 필수로 |
| OSX-X02 | `tools/wbmerge/runall.sh` | OSO 확장 시험 8개와 `test_ui_icons`·`test_dfes`가 빠져 있어 문서마다 총 건수를 손으로 더한다(OSX-D06의 원인). 한 스크립트로 묶으면 건수 표기가 고정된다 |
| OSX-X03 | Antigravity 격리 사본 `build\od_review`·`od_impl`·`gq_review`·`gq_impl`·`gq_fix`·`rw_review`·`rw_impl`·`pk_impl` | 리뷰·변경표는 `docs/review/antigravity/`에 남아 있다. 지울지는 사용자 확인(읽기 전용 검수라 건드리지 않음) |
| OSX-X04 | 중간 빌드 `build\ei1`·`od1`·`od7`·`gq3`~`gq5`·`ps1`·`pk2_runall` | 설치본 이력의 중간 단계. `ps2`는 `res\Resource\oso_ui.brf` 때문에 남겨야 한다(OSX-D03). 되돌리기에 쓰는 `gq6`·`pk2`·`od8`도 남김 |
| OSX-X05 | `tools/wbmerge/od_probe.py` | OSO_19 게임 시험용 임시 선택지. 설치본에는 섞이지 않았다. 보관할지 정리할지 결정 |
| OSX-X06 | `tools/wbmerge/oso_sets.py:159`, `oso_gmq.py:67` | 죽은 코드(`:l4`에 읽고 쓰지 않음)와 쓰지 않는 문구 `gq_list_head`·`gq_mem_legend`(문구 번호 유지용으로 남김, `changes_gq_fix.md:15`) |
| OSX-X07 | `docs/oso/OSO_16_NEXT.md` | 2026-11-29 기록 위에 '지금' 안내를 덧붙여 왔고 그 안내가 낡았다(OSX-D08). HANDOFF 5-16을 가리키는 한 줄로 줄일 수 있다 |

## 4. 화면 목록

| 화면(presentation·메뉴 이름) | 진입 경로 | 생성기 파일 | 문서상 게임 확인 여부 |
| --- | --- | --- | --- |
| `prsnt_oso_eximp` | 요새 본부 → 재정 → `내보내기/가져오기` | `oso_eximp.py` | 확인(p23, 같은 게임에 가져오기). 새 게임·다른 기사단은 미확인 |
| `prsnt_oso_orders` (강화 탭·개인 기사단 탭, 확인 패널 3종) | 본부 → 병력 → `기사단 관리` | `oso_orders.py` | 확인(od2·od7) |
| 모집소·승급소 제목 줄 `기사단 바꾸기`, 귀족 신병 | 본부 → 모집소·승급소 | `oso_orders.py`(`sel_head`), `oso_screens.py` | 확인 |
| 시설 13번째 줄(개인 기사단 지부) | 본부 → 시설 | `oso_screens.py`, `oso_patch.py`(`od_hooks`) | 확인 |
| `menu_upgrade_screen` 훅(장비 개선) | 기사단 화면 → 장비 개선 | `oso_patch.py`(`upgrade_menu_hook`) | 확인(od2, 교체 완료까지) |
| `prsnt_oso_cheat` | 모드 옵션 → 기사단 요새 설정 → `치트` | `oso_cheat.py`(예산 버튼은 `omcs_patch.py`) | 확인(od7·gq5·ps3). 계급 제한 해제·상태 고정은 미확인 |
| `prsnt_oso_sets` | 기사단 요새 설정 → `설정 파일` | `oso_sets.py` | 확인(od7, 저장·불러오기·삭제) |
| `prsnt_oso_gmq` (확인 패널 5종) | 치트 → `기사단 관계와 퀘스트` | `oso_gmq.py` | 확인(새 게임, gq3~gq6). 회관 직접 진입은 미확인 |
| `prsnt_oso_pick` | 기사단 순찰대 → 기준 거점·원정 목표 `고르기` | `oso_pick.py` | 확인(pk2) |
| `prsnt_omcs_target` (탭·8줄로 바뀜) | 군사 지휘 → 군대 → 명령 → 목표 고르기 | `omcs_ui_order.py` | 미확인(해석기만) |
| `prsnt_oso_orderpatrol` (10칸 5 x 2) | 본부 → 순찰 → 기사단 순찰대 | `oso_screens.py`, `oso_preset.py`(칸 문구) | 확인(ps2·ps3). 귀환·재보충은 미확인 |
| `prsnt_oso_presets` | 본부 → 순찰 → `기사단 순찰대 프리셋` / 군사 지휘 본부 → `군대 프리셋` / 순찰대·병력 편성의 `프리셋` | `oso_preset.py` | 확인(ps2·ps3). 알림 구역 겹침은 기록 없음 |
| `prsnt_oso_preset_edit` | 프리셋 목록 → `새로 만들기`·`구성` | `oso_preset.py` | 확인(이름 입력, 치트 후보 150쪽·검색) |
| `prsnt_omcs_compose` 프리셋 편성 줄, `자동 편성으로` | 군사 지휘 → 군대 → 병력 편성 | `omcs_ui_army.py`, `omcs_preset.py` | 확인(ps2·ps3, 비율 축소 포함) |
| `prsnt_oso_hq`·`prsnt_omcs_hq` 새 버튼 | 본부 | `oso_patch.py`, `omcs_ui.py` | 확인 |

## 5. 검수하지 못한 것과 이유

- `oso_gq_step`·`oso_gq_reset`·`oso_gq_rebuild`가 원본 대화·메뉴의 결과 연산과 연산 단위로 같은지: 원본 `conversation.txt`·`menus.txt`를 역해석해 대조해야 해서 하지 않았다. 문서의 대조 표(OSO_21 2절)와 시험 절 제목(`test_oso_gmq.py` 4~6절)만 확인했다.
- OSX-C01의 엔진 결과: 게임·시험 실행 금지라 0으로 나눌 때 엔진이 오류 알림만 내는지 멈추는지 확인하지 못했다.
- `ps3` 최종 코드의 시험 통과 여부: 실행하지 않았다. `build\ps1\logs`의 옛 로그만 읽었다(컨트롤러가 실행 중).
- 시험 파일 8개는 `test_oso_cheat.py`만 전부 읽고 나머지는 절 제목과 Grep으로 범위만 봤다. 각 단언이 충분한지는 판정하지 않았다.
- Antigravity 리뷰 본문(`review_od_ui.md` 432줄, `review_gq_ui.md` 458줄, `review_rows.md` 216줄)은 목차와 우선순위 표만 읽었다. 우선순위 밖 개별 지적(gq 54건 가운데 나머지)이 적용됐는지는 하나씩 대조하지 않았다.
- 화면 겹침·글자 잘림의 실제 모습: 좌표로만 판단했다. 게임 화면과 해석기 근사 그림은 보지 않았다.
- `oso_screens.py`의 순찰대 10칸 그리기, `omcs_ui_army.py`의 프리셋 편성 줄은 줄 단위로 읽지 않았다(접점 호출부만).
- 문서 폴더의 `osopreset.json`·`ososet*.json`·`osoexport*.json` 실제 내용은 열어 보지 않았다.

## 출처

- `HANDOFF.md` 1절, 5-10절, 5-12~5-16절
- `docs/oso/OSO_18_EXPORT_IMPORT.md`, `OSO_19_ORDERS.md`, `OSO_20_ORDERS_RECHECK.md`, `OSO_21_ORDER_QUEST_CHEAT.md`, `OSO_22_PATROL_BASE_PICK.md`, `OSO_23_PRESETS.md`, `OSO_10_UI_UX.md`, `OSO_16_NEXT.md`, `OSO_DECISIONS.md`
- `docs/review/antigravity/` 리뷰·변경표 7개
- `tools/wbmerge/`의 생성기·시험(1절 표), `build\ps3\module`(설치본 txt)
