# 기사단 요새 통합 운영(OSO) 본편 최종 검수 작업 문서

Dec 04, 2026 · @claude

OSO 본편(P1~P21, 빌드 16단계)의 생성기 5개와 생성 결과(`build\ps3\16_oso`)를 문서(`HANDOFF.md` 5-6·5-8절, `docs/oso/`)와 대조해 읽기만으로 검수했다. 기준은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 설치본 `build\ps3\module`, 2026-12-04이다. 지적은 문서 정합성 14건, 코드 5건, 시험 공백·게임 미확인 24건, 정리 후보 7건이다.

## 1. 검수 범위와 읽은 파일

| 갈래 | 파일 | 읽은 정도 |
| --- | --- | --- |
| 생성기 | `tools/wbmerge/oso_patch.py`(572줄), `oso_const.py`(630줄), `oso_scripts.py`(1,034줄), `oso_screens.py`(853줄), `oso_ui.py`(163줄), `oso_meshes.py`(88줄) | 전부 |
| 설정·배치 | `tools/wbmerge/oso.json`, `oso_layout.json`, `omcs_layout.json`(시작 자리만) | 전부 |
| 시험·시험 도구 | `test_oso.py`(3,360줄: 함수 구성과 순찰대 복귀 시험 줄만), `oso_probe.py`·`oso_build_probe.py`·`od_probe.py`·`oso_preview.py`(머리말과 정식 빌드에서 불리는지), `runall.sh`·`chain.py`(OSO 줄만) | 부분 |
| 접점(U6 담당) | `oso_preset.py` 217~260줄(`oso_ps_opcan`·`oso_ps_opfill`), `oso_cheat.py`·`oso_sets.py`·`oso_gmq.py`의 화면 슬롯 상수, `test_oso_preset.py`(복귀 시험 유무만) | 접점만 |
| 생성 결과 | `build\ps3\15_qualis`·`16_oso`·`17_omcs`·`18_dfes`·`module`의 `variables`·`scripts`·`presentations`·`menus`·`simple_triggers`·`troops`(개수와 끝자리, 글자 버튼 유무) | 읽기 전용 파이썬으로 실측 |
| 사용자 설정 | `...\Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete\osoconfig.json`(읽기만) | 키·범위 대조 |
| 문서 | `HANDOFF.md` 1절 OSO 행(27줄), 5절 OSO 행(72·73줄), 5-6절(340~354줄), 5-8절(373~386줄), 5-16절(변수·못 본 것 줄만) | 해당 줄 |
| 문서 | `docs/oso/README.md`, `OSO_10_UI_UX.md`, `OSO_14_SETTINGS.md`, `OSO_16_NEXT.md` | 전부 |
| 문서 | `OSO_17_REVIEW.md`(1~96줄, 327~559줄), `OSO_13_IMPLEMENTATION_LOG.md`(미확인 절과 722~775줄), `OSO_12_TEST_PLAN.md`(84~100줄), `OSO_11`·`OSO_15`·`OSO_05`·`OSO_01`·`OSO_PLAN`·`OSO_00`·`OSO_00B`·`OSO_00C`·`OSO_DECISIONS`(Grep으로 수치·슬롯·미확인 줄) | 부분 |
| 문서 | `docs/review/README.md` 전부, `docs/review/antigravity/review_oso.md`(절 제목만) | 부분 |

## 2. 검수 항목과 결과

| 항목 | 결과 | 비고 |
| --- | --- | --- |
| (1) 변수 배치와 OMCS 앞 여유 | 겹침 없음, 문서 수치는 낡음 | `oso_layout.json` base 2000, 226개(2000~2225). 15단계 변수 1,907개 뒤에 `oso_pad` 93개. `omcs_layout.json` base 2400이라 OMCS 앞 채움 칸은 174개(2226~2399). 16단계 출력 변수 2,226줄, 17단계 2,576줄. `oso_patch.py`가 입력 변수 수 초과(126줄)와 배치 순서 불일치(128줄)에서 중단한다. 5-6절의 '174개'는 OSO-D02 |
| (2) `trp_oso_store_1~10` 슬롯 지도 | 본편 안 겹침 없음, 옛 자리 참조는 이전 분기와 주석뿐 | store_1: 화면 0~99, 기록 100~250, 260~499 화면·캐시, 560~613, 860~925. 옛 500~559·700~849는 `oso_init` 버전 4 분기가 store_5 0~·200~로 옮기고 0으로 둔다(`oso_scripts.py` 46~63줄). store_2~4·6~10은 U6·OMCS 것. 문서 슬롯 표는 OSO-D08·D09·D10 |
| (3) 매일·매시간 트리거 순서, 정지, 주간 정산 | 중복·누락 못 찾음 | 단순 트리거 190 → 192, 끝 두 개가 24시간 `oso_daily`, 1시간 `oso_op_tick`(17·18단계·설치본도 192 그대로). `oso_daily`(385~402줄)는 지난 날 수(0~30)만큼 [7의 배수 날 정산 → 훈련 → 의무실 → 자동 승급 → 자동 보충], 끝에 `oso_last_day = 오늘`이라 같은 날 두 번 돌아도 0회. 사용 불가·재건 중이면 날짜만 넘겨 그 기간 정산이 없는 것은 문서에 적힌 동작. 운영비 0일 때의 한 갈래는 OSO-C02 |
| (4) 자금·보석·명성 차감과 되돌리기, 음수 자금 | 음수 경로 못 찾음 | 모집·입출금·변환·승급·건설·정산 모두 `ge 자금 비용` 검사 뒤 같은 프레임에 차감. 유지비·운영비를 못 내면 차감 없이 정지·복귀. 프리셋 모집(`oso_ps_opfill`)도 자금 / 1명 값으로 인원을 자른다. 지부 건설 취소의 보석 환급은 OSO-C05(접점) |
| (5) 순찰대 상태 기계, 고정 3개 잔재 | 빠진 전이 1곳(프리셋 보충), 고정 3 잔재는 주석·문서뿐 | `oso_op_tick`(828~872줄)·`oso_op_form`·`oso_op_near`·정산 루프가 모두 `OP_MAX`(10)로 돈다. 보충 복귀의 재편성 갈래만 프리셋 모집을 부르지 않는다(OSO-C01). 관리인 순찰대의 `patrol_max` 3은 다른 기능 |
| (6) 화면 규칙(`OSO_10` 1-1절, A120~A122) | 글자 버튼 0건, 폭은 게임 확인 필요 | 설치본의 OSO 화면 22개에 `create_button_overlay` 0건. 생성기의 버튼은 `oso_ui.py` 104·108줄과 `oso_patch.py` 474줄의 `create_game_button_overlay`뿐. 글꼴 검사(`font_ok`)는 빌드 때 강제. 주둔군·시설·기사단 순찰대 목록 뒤에 `list_well`. 확인 패널은 건설·취소·해산·귀환·기본값·판매에 있다. 8자리 입력칸 3곳은 OSO-T20 |
| (7) 수치 설정 하한·상한과 개수 | 156개 모두 하한·상한 있음, 문서의 123개는 낡음 | `make_params` 결과 156개(화면 153 + 숨김 3), 15쪽(일반 1, 시설 13, 순찰대 1), 쪽당 최대 14줄. 로드·입력 때 값마다 범위로 자르고, 기본값이 범위 밖이면 빌드가 멈춘다. 값 사이 제약은 OSO-C03 |
| (8) '못 본 것' 수집, 옛 값을 지금처럼 적은 곳 | 3-3절 24건, 3-1절 | 5-6절 '지금 설치본 od2', `OSO_16` '지금 설치본 pk2'가 대표 |
| 시험용 코드가 정식 빌드에 섞이는지 | 분리됨 | `oso_probe.py`·`oso_build_probe.py`·`od_probe.py`·`oso_preview.py`는 `chain.py`·`build_complete.ps1`·`runall.sh`에서 불리지 않는다. 설치본 `menus.txt`의 OSO 선택지는 `mno_oso_hq`·`mno_oso_garrison` 둘뿐 |
| 목록 끝 추가 | 지킴 | 15 → 16단계: 스크립트 942 → 1,086, 화면 84 → 106, 병종 3,114 → 3,124(끝이 `trp_oso_store_1~10`), 파티 틀 +1, 단순 트리거 +2 |
| 사용자 설정 파일 | 범위 밖 0 | 키 152개(OSO_23의 `command n1~n3`·`ps mul` 4개 없음 → 로드 때 기본값), 기본값과 다른 값 16개 |

## 3. 발견 사항

### 3-1. 문서 정합성

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| OSO-D01 | 중 | `HANDOFF.md:344` | 5-6절 설치 행이 "지금 설치본은 1장·5-12절의 `od2`"라고 적는다 | `HANDOFF.md:13`의 현재 설치본은 `build\ps3\module`(이력 od2 → od8 → gq6 → pk2 → ps3), 5-16절이 새 시작점 | "지금 설치본은 1장·5-16절의 `ps3`"로 고치거나 이 괄호를 지우고 1장만 가리킨다 | 확정 |
| OSO-D02 | 중 | `HANDOFF.md:348` | "변수 base 2000 + 174개"는 P21 때 값이다. 절 제목이 '현재 상태'인데 지금 값으로 가는 안내가 없다 | `tools/wbmerge/oso_layout.json` vars 226개(2000~2225), `build\ps3\16_oso\variables.txt` 2,226줄 | 226개로 고치고 OMCS 앞 여유 174칸을 함께 적는다(옛 변수 수와 지금 여유 칸 수가 같은 174라 헷갈리기 쉽다) | 확정 |
| OSO-D03 | 중 | `HANDOFF.md:27` | 1절 OSO 행이 "시설: 10종", "수치 설정(P10): 값 123개"라고 적는다 | `oso_const.py`의 `FACILITIES` 13종, `make_params` 156개(화면 153 + 숨김 3, `oso_const.py:606`) | 13종, 156개로 고친다 | 확정 |
| OSO-D04 | 하 | `HANDOFF.md:72`, `HANDOFF.md:73` | 결정 범위 "A1~A124", 상태 "P0~P17 완료" | `OSO_DECISIONS.md:112~127`에 A125~A139가 있고, 5-6절 제목은 P21까지 | A1~A139, P21 + OSO_18~23으로 고친다 | 확정 |
| OSO-D05 | 중 | `HANDOFF.md:73`, `HANDOFF.md:351`, `docs/oso/README.md:55`, `tools/wbmerge/test_oso.py:3`, `tools/wbmerge/test_oso.py:35` | 인자 없이 돌릴 때의 시험 기본 입력이 `build\fa4\base15`로 적혀 있고 코드도 그렇다. 지금 15단계 출력 `build\ps3\base15`와 `meshes.txt`·`presentations.txt` 두 파일이 다르다. `test_oso.py` 머리말은 `build\qst_full2`라고 적어 코드와도 다르다 | `test_oso.py:35`의 기본 경로, `runall.sh:2·6`은 `$2/base15`를 넘기므로 묶음 시험은 영향 없음 | 문서의 실행 예에 입력 폴더를 적거나 기본값을 지금 빌드로 바꾼다. 머리말은 코드와 맞춘다 | 확정 |
| OSO-D06 | 중 | `docs/oso/OSO_16_NEXT.md:7`, `docs/oso/OSO_16_NEXT.md:33` | "지금 설치본(`pk2`)은 5-15절", "다음 결정 번호는 A132", "A132부터" | 설치본은 `ps3`(5-16절), A132~A139는 `OSO_23`이 썼다(`OSO_DECISIONS.md:120~127`) | `ps3`·5-16절·다음 결정 A140으로 고친다. 이 문서가 '남은 일'의 기준이라 다음 작업이 결정 번호를 겹쳐 쓸 수 있다 | 확정 |
| OSO-D07 | 중 | `docs/oso/README.md:5`, `:14`, `:28`, `:42~44`, 3절 | 현재 상태가 `OSO_22`·`pk2`에서 멈춤, "결정 A1~A99", "시설 10종", 문서 표에 `OSO_23_PRESETS.md` 없음, 구현 파일 표에 `oso_meshes.py`·OSO_18~23 생성기·`od_probe.py`·`oso_preview.py` 없음 | `docs/oso/OSO_23_PRESETS.md`와 위 파일들이 저장소에 있다 | 문서 색인을 지금 파일 목록과 맞춘다 | 확정 |
| OSO-D08 | 중 | `docs/oso/OSO_10_UI_UX.md:79`, `:93`, `:69`, `:80`, `:41` | 슬롯 표가 순찰대 기록 `500~559`(20칸 x 3)·기본 인원 `700~849`(50칸 x 3)를 `trp_oso_store_1`에 둔다. 시설 줄 "9 + 10번째", 주둔군 "줄 10(360~369)", "작은 버튼 높이 34", 줄 너비 "355·900" | 기록은 `trp_oso_store_5` 0~199·200~699(`oso_const.py:125`, `oso_scripts.py:46~63`), 시설 13줄, 주둔군 `GS_ROWS` 6(`oso_const.py:201`), `ROW_WIDTHS` 3종(`oso_meshes.py:15`) | 슬롯 표를 병종별로 다시 쓰고 옛 구간은 '비움(다시 쓰지 않음)'으로 적는다 | 확정 |
| OSO-D09 | 중 | `docs/oso/OSO_11_SAVE_COMPATIBILITY.md:18`, `:75`, `:85`, `:91` | 세이브 호환 문서가 변수 174개, 버전 분기 3까지, 순찰대 기록 store_1 500~559·700~849로 끝난다. 마지막 절이 `OSO_18`(123줄)이고 그 뒤 OSO_19~23에서 늘어난 변수(지금 226개), 버전 4 분기, store_3~10 슬롯 사용이 없다 | `oso_layout.json` 226개, `oso_const.py:20` `VERSION = 4` | OSO_19~23 절을 더한다. 슬롯 배치의 기준 문서라서 빠진 채로는 store_5~10을 빈 것으로 읽을 수 있다 | 확정 |
| OSO-D10 | 중 | `docs/oso/OSO_15_ORDER_PATROL.md:9`, `:16`, `:17` | "전체 최대 3개", 기록 "`trp_oso_store_1` 슬롯 500 + 20 x 번호", 기본 인원 "슬롯 700 + 50 x 번호" | A132(`OSO_DECISIONS.md:120`): 3·6·10개, `OP_MAX` 10, 기록은 store_5 | 1·2절에 A132를 반영하거나 `OSO_23` 3절을 가리킨다 | 확정 |
| OSO-D11 | 하 | `docs/oso/OSO_14_SETTINGS.md:14`, `:38`, `docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md:25` | 쪽 "2~11 시설 10종", "123개" | 15쪽(시설 13쪽), 156개 | 수치를 고친다 | 확정 |
| OSO-D12 | 하 | `docs/oso/OSO_PLAN.md:5`, `docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md:5` | "P0~P17 완료", "P9 남음" | P21까지 끝났다(`HANDOFF.md:340`) | 상태 문장을 고치거나 `README.md`를 가리킨다 | 확정 |
| OSO-D13 | 하 | `docs/oso/OSO_05_FACILITIES.md:46` | 시설 화면 왼쪽을 "시설 10줄 … (글자 버튼, 선택은 붉은 글씨)"로 적는다 | 지금은 13줄, 줄 버튼(`row_button`, A122)이고 글자 버튼은 규칙상 쓰지 않는다 | 화면 절을 지금 구성으로 고친다 | 확정 |
| OSO-D14 | 중 | `docs/oso/OSO_23_PRESETS.md:144`, `HANDOFF.md:516` | 프리셋 순찰대의 '귀환·재보충'을 "해석기 시험만"으로 적었는데 해석기 시험이 없다 | `test_oso_preset.py`에 `oso_op_home` 호출이 없고(Grep 0건), `test_oso.py`의 복귀 시험(2057~2218줄)은 프리셋 표시를 쓰지 않는다 | '시험 없음'으로 고치고 OSO-C01과 함께 시험을 더한다(U6 문서, 본편 스크립트 접점) | 확정 |

### 3-2. 코드 결함

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| OSO-C01 | 중 | `tools/wbmerge/oso_scripts.py:800` | 보충 복귀한 순찰대를 다시 편성하는 갈래가 `oso_op_pick`(주둔군 몫)만 부르고 `oso_ps_opfill`(프리셋 모집)을 부르지 않는다. 출동 조건 `oso_op_avail`은 모집 가능 인원까지 세므로(666줄) 조건은 통과하고, 모집할 몫은 빠진 채 '임무 중'이 된다. 주둔군에 그 병종이 없으면 0명 파티가 임무 중이 될 수 있다 | 같은 일을 하는 `oso_op_form`(737줄)과 `oso_op_near`(693줄)는 `oso_op_pick` 뒤에 `oso_ps_opfill`을 부른다. 800줄만 빠졌다. 다음 1시간 판단의 `oso_op_near`(847줄)는 요새 거리 2 미만일 때만 돌아 그 사이 떠나면 채워지지 않는다(게임 안 영향은 추정) | 800줄의 `oso_op_pick` 뒤에 `oso_ps_opfill :l0 :l2`를 더하고 보충 알림 인원에 합친다. 프리셋 표시를 켠 `oso_op_home` 시험을 더한다 | 확정(코드), 게임 영향은 추정 |
| OSO-C02 | 하 | `tools/wbmerge/oso_scripts.py:417~429` | 정산 때 순찰대 운영비 합이 0이면 상태 전환 루프를 건너뛴다. 운영비 복귀(상태 6) 중인 순찰대가 보충 복귀(2)로 돌아가지 않고 요새에 닿아 운영비 대기(5)가 된 뒤 다음 정산에서야 풀린다 | 417줄 `gt :l1 0` 안에만 428줄의 6 → 2 전환이 있고 429줄의 다른 갈래는 `assign :l6 1`뿐. 운영비 비율(`op upkeep`)을 0으로 바꾼 경우에만 생긴다 | 운영비 0이면 낸 것으로 보고 같은 루프를 돌린다 | 확정(코드) |
| OSO-C03 | 하 | `tools/wbmerge/oso_const.py:526~538` | 값 사이 제약(병영 한도가 등급에 따라 줄지 않음 등)은 빌드 때 `oso.json` 기본값에만 검사한다. 게임 안 수치 설정은 값마다 범위로만 잘라 등급별 한도·창고 쪽 수를 거꾸로 넣을 수 있다 | `check_config`는 `build()`에서만 불리고, 화면 입력은 `oso_screens.py:37`의 범위 자르기뿐 | 알려진 한계로 문서에 적거나, 저장 때 앞 등급 값 이상으로 맞춘다 | 확정(코드), 영향은 추정 |
| OSO-C04 | 하 | `tools/wbmerge/oso_patch.py:19`, `oso_const.py:144`, `oso_screens.py:69`, `:326`, `:500`, `oso_build_probe.py:5` | 옛 주석: "보관 병종 trp_oso_store_1~3", "기본 인원 = 슬롯 700 + 50 x 번호", 주둔군 "10줄", 순찰대 "3줄 … 인원·기사 비율", "시설 8줄", "시설 12종" | 지금은 보관 병종 10개, store_5 200~, 6줄, 칸 10개, 13줄·13종 | 주석만 고친다(출력 txt는 그대로여야 한다) | 확정 |
| OSO-C05 | 하 | `tools/wbmerge/oso_patch.py:503~505` | 개인 기사단 지부 공사를 취소하면 쿠알리스 보석을 설정값만큼 전부 인벤토리로 돌려준다. 낼 때는 보석 주머니(`qgp_take`)에서 빼고, 자금 환불은 50%인데 보석은 전량이며, 인벤토리가 차면 `troop_add_item`이 넣지 못한다 | 505줄 `try_for_range :l5 0 {cko_gems}` + `troop_add_item trp_player`. 의도인지는 `OSO_19`(U6 문서)에서 확인해야 한다 | U6에서 결정 문서와 대조한다. 의도면 문서에 적는다 | 추정 |

### 3-3. 시험 공백·게임 미확인

| ID | 항목 | 출처 문서 | 지금도 유효한가 | 확인 방법 제안 |
| --- | --- | --- | --- | --- |
| OSO-T01 | 프리셋 순찰대가 출동 뒤 귀환·재보충하는 과정 | `HANDOFF.md:516`, `OSO_23_PRESETS.md:144` | 유효. 해석기 시험도 없다(OSO-D14), 코드 누락 있음(OSO-C01) | 프리셋 순찰대를 복귀 기준 아래로 만들어 요새 옆에 두고 1시간씩 흘려 인원·자금을 잰다 |
| OSO-T02 | 편성 뒤 구할 수 없게 된 병종은 보충하지 않음 | `HANDOFF.md:516` | 유효(해석기만, U6) | 프리셋 적용 뒤 모집소 조건을 바꿔 보충 |
| OSO-T03 | 사라진 파티 번호가 다시 쓰이는 경우(R3)의 실제 발생 | `OSO_16_NEXT.md` 4절, `OSO_17_REVIEW.md` 13절, `OSO_13:744` | 유효(해석기만) | 게임에서 만들기 어려움. 해석기 시험 유지 |
| OSO-T04 | 더 빠른 적에게 잡혀 전멸까지 간 후퇴 | `OSO_13:738`, `OSO_16_NEXT.md` 4절 | 유효(따라잡혀 전투까지만 봄) | 보병 소수 순찰대를 기병이 쫓게 하고 전멸 뒤 상태·정비 시각 확인 |
| OSO-T05 | 게임이 띄운 지 1분 만에 오류 없이 종료(2026-11-29 한 번) | `OSO_16_NEXT.md:46`, `OSO_13:744` | 유효(원인 미확인, 재현 안 됨) | 다시 생기면 `rgl_log.txt` 보존 |
| OSO-T06 | rv10 설치 직후 게임이 한 번 시작되지 않음 | `docs/review/README.md:117`, `HANDOFF.md:385` | 유효(원인 미확인) | 같음 |
| OSO-T07 | 아이콘을 넣은 뒤 못 본 확인 팝업 일부 | `docs/review/README.md:116`, `HANDOFF.md:385` | 일부 유효. 승급소 하사관·순찰대 해산·건설·취소 팝업은 뒤에 봄(`OSO_13:769`, review 6-1절). 재고 판매, 관리인 순찰대 귀환·해산, 수치 설정 기본값 팝업은 본 기록이 없다 | 세 팝업을 열어 본다 |
| OSO-T08 | 수치 설정 3쪽 이후를 게임에서 열지 않음 | `OSO_13:758` | 유효. 지금은 15쪽이고 rv11의 '수치 설정 2종' 확인은 쪽 범위가 적혀 있지 않다 | 15쪽을 차례로 넘겨 줄 겹침·잘림 확인 |
| OSO-T09 | 자동 승급으로 실제 승급되는 인원 | `docs/review/README.md:112`, `HANDOFF.md:385` | 화면 교체 뒤로는 유효(P7 때 확인) | 주둔군에 원본 계열 병종을 두고 하루 경과 |
| OSO-T10 | OSO를 뺀 빌드로 OSO 세이브 불러오기, 순찰대가 있는 세이브에서 파티 틀이 없어질 때 | `HANDOFF.md:353`, `OSO_11:14` | 유효(미확인) | `-NoOso` 빌드를 별도 폴더에 만들어 사본 세이브로 |
| OSO-T11 | 파티 스택 40종 초과 때 `party_add_members` | `OSO_00:159`, `OSO_17_REVIEW.md` R39 | 유효(하지 않음 판정) | 주둔군 40종 초과 구성으로 변환·보충 |
| OSO-T12 | 30일 연속 휴식 따라잡기, 기본 인원 20병종·500명 상한, 세력 추적·영지 방어 중 실제 전투 | `OSO_13:496` | 유효(단위 시험 또는 목표 찾기까지) | 30일 휴식 뒤 정산 4회·기록 확인 |
| OSO-T13 | 훈련비를 켠 채 여러 날, 20병종 넘는 주둔군의 둘째 쪽 고르기 | `OSO_13:524` | 유효(단위 시험만). 저장·재로드는 P17에서 확인(`OSO_11:113`) | 훈련비 설정 뒤 3일 휴식 |
| OSO-T14 | 연속 전멸로 정비 기간 2배·4배 | `OSO_13:546` | 유효(단위 시험만) | 시험 선택지로 전멸을 잇달아 만든다 |
| OSO-T15 | 부대 대상 하사관 승급 | `OSO_13:584` | 유효(단위 시험만). 정지 중 보충은 P21에서 확인 | 부대에 하사관을 두고 승급소에서 실행 |
| OSO-T16 | 실제 전투에서 구출한 병력의 인계, 병과 가중치로 달라진 실전 판단, 회관에서 걸어가 관리인에게 말 걸기 | `OSO_13:619` | 유효. 담당자 보너스는 P17에서 실측(`OSO_12:79`) | 요새 회관 장면에서 대화 |
| OSO-T17 | 원정 중 전투로 얻은 포로의 인계 | `OSO_13:656` | 유효. 7일 원정 종료와 무기고 건설은 뒤에 확인 | 원정 순찰대에 포로를 넣고 복귀 |
| OSO-T18 | 시설 화면에서의 완공(A96), 확인 패널 가운데 부분 | `OSO_13:727` | 일부 유효. 패널은 뒤 화면 확인에서 봄, 시설 화면 완공은 단위 시험만 | 본부를 거치지 않고 시설 화면을 여는 길이 없으면 닫는다 |
| OSO-T19 | 창고 쪽 간격 42와 안내 글자 자리(A122 확인 뒤 고침) | `OSO_13:769` | 문서상 불명(뒤 화면 리뷰에서 봤는지 적혀 있지 않다) | 창고 화면을 10쪽 설정으로 연다 |
| OSO-T20 | 8자리 값이 입력칸에서 잘리지 않는지: 자동 보충 남길 자금(폭 140), 수치 설정(폭 125), 자동 승급 하루 비용 상한(폭 120) | 문서에 없음(이번 검수). `oso_screens.py:773`, `:37`, `:176` | 유효 | 각 칸에 최대값을 넣고 눈으로 본다 |
| OSO-T21 | `osoconfig.json`에 없는 키 4개(OSO_23)가 기본값으로 채워지고 다시 쓸 때 더해지는지 | `OSO_14:38`(100 → 123 때 확인) | 152 → 156에서는 기록 없음 | 수치 설정을 한 번 저장한 뒤 파일 키 수 확인 |
| OSO-T22 | 버전 3 세이브의 순찰대 기록이 store_5로 옮겨지는지(실제 세이브) | `OSO_23_PRESETS.md:124`(해석기 시험) | 게임 확인 기록은 U6에서 확인 필요 | 순찰대가 있는 옛 세이브 사본을 불러온다 |
| OSO-T23 | 운영비 미납으로 부른 순찰대의 복귀와 다음 정산의 해제 | `OSO_13:476` | 문서상 불명(납부는 P21에서 봄) | 자금 0으로 정산일을 넘긴다 |
| OSO-T24 | `runall.sh`가 OSO 계열에서 `test_oso.py`만 돌린다. `test_oso_eximp`·`orders`·`cheat`·`sets`·`gmq`·`pick`·`preset` 7개는 묶음에 없다 | `tools/wbmerge/runall.sh:6` | 유효(U6·U9 접점) | 묶음에 넣거나 문서에 따로 돌린다고 적는다 |

### 3-4. 정리 후보

| ID | 대상 | 이유 |
| --- | --- | --- |
| OSO-X01 | `tools/wbmerge/oso_const.py:190` `FC_ROW_P` | `tools/wbmerge`의 다른 파일에서 쓰이지 않는다(Grep 1건) |
| OSO-X02 | `oso_const.py:255` `hq_soon`, `oso_patch.py:410`의 분기 | 쓰지 않는 문구. 문구 번호를 지키려고 남긴 것(R27)이라 지우지 말고 표시만 유지 |
| OSO-X03 | `oso_const.py:379` `pt_row` | 화면은 `pt_row_top`·`pt_row_st`만 쓴다. 같은 이유로 번호 보존 대상인지 표시 필요 |
| OSO-X04 | `oso_const.py:606` 숨김 설정 `op_size`·`op_kpct` | P12부터 쓰지 않고 변수 번호만 지킨다고 주석에 있다. `OSO_01_SYSTEM_ARCHITECTURE.md:25`는 '화면에 없는 2개'로 적는데 지금 숨김은 `command_per`까지 3개다 |
| OSO-X05 | `tools/wbmerge/oso_preview.py:4`, `:16~17` | 기본 입력이 `build\od8`로 고정 |
| OSO-X06 | `trp_oso_store_1` 500~559, 700~849 | 버전 4에서 비운 구간. 다시 쓰면 버전 3 세이브의 옮기기와 겹치므로 문서에 '다시 쓰지 않음'으로 적는다 |
| OSO-X07 | `docs/oso/OSO_16_NEXT.md` 1절, `OSO_PLAN.md`·`OSO_01` 상태 문장 | 낡은 진행 상태가 세 문서에 흩어져 있다. `README.md` 한 곳만 기준으로 둔다 |

## 4. 화면 목록

본편(U5) 화면 14개, 메뉴 선택지 2개, 그 밖의 진입 2곳이다. 16단계가 더하는 나머지 화면 8개(`prsnt_oso_eximp`·`orders`·`cheat`·`sets`·`gmq`·`pick`·`presets`·`preset_edit`)는 U6 담당이다. 마지막 열은 문서의 확인 기록을 옮긴 것이고 이번에 게임을 열어 본 것이 아니다.

| 화면(presentation·메뉴 이름) | 진입 경로 | 생성기 파일 | 문서상 게임 확인 여부 |
| --- | --- | --- | --- |
| `mno_oso_hq` | 요새 메뉴 `기사단 본부`(기사단장, 재건 끝) | `oso_patch.py` | 확인(P1~, review 6절) |
| `mno_oso_garrison` | 요새 메뉴 `주둔군 관리 (현재/한도)`(재건 중에도) | `oso_patch.py` | 확인(P4) |
| 부단장 대화 줄 | 요새 회관의 관리인 대화 → 본부 열기 | `oso_patch.py` | 판정으로만. 걸어가 말 걸기는 못 봄(OSO-T16) |
| 모드 옵션 버튼 `기사단 요새` | 펜도르의 예언 모드 설정 오른쪽 위 | `oso_patch.py` | 확인(rv9~rv11) |
| `prsnt_oso_hq` | `mno_oso_hq` | `oso_patch.py` | 확인(rv4~rv9) |
| `prsnt_oso_settings` | 모드 옵션 버튼 | `oso_patch.py`(치트 버튼은 `oso_cheat.py`) | 확인(P20, rv9) |
| `prsnt_oso_config` | 설정 → `수치 설정` | `oso_screens.py` | 일부. 뒤쪽 쪽과 기본값 팝업은 기록 없음(OSO-T07·T08) |
| `prsnt_oso_recruit` | 본부 → 모집소 | `oso_screens.py` | 확인(P2, P21 임금 안내) |
| `prsnt_oso_finance` | 본부 → 재정 | `oso_screens.py` | 확인(P2, P20) |
| `prsnt_oso_promote` | 본부 → 승급소 | `oso_screens.py` | 확인(A122). 부대 대상 하사관 승급은 못 봄(OSO-T15) |
| `prsnt_oso_garrison` | 본부 → 주둔군, `mno_oso_garrison` | `oso_screens.py` | 확인(A122). 둘째 쪽 고르기는 못 봄(OSO-T13) |
| `prsnt_oso_facility` | 본부 → 시설 | `oso_screens.py` | 확인(review 6-1절, 12종 기준). 13번째 지부 줄은 U6 |
| `prsnt_oso_training` | 본부 → 훈련 | `oso_screens.py` | 확인(review 6-1절). 비용 상한 칸 폭은 OSO-T20 |
| `prsnt_oso_storage` | 본부 → 창고 | `oso_screens.py` | 확인(A122). 고친 간격은 불명(OSO-T19) |
| `prsnt_oso_stock` | 창고 → 재고 | `oso_screens.py` | 확인(P17). 판매 팝업은 아이콘 뒤 기록 없음 |
| `prsnt_oso_patrol` | 본부 → 순찰대(관리인) | `oso_screens.py` | 확인(P8). 귀환·해산 팝업은 아이콘 뒤 기록 없음 |
| `prsnt_oso_orderpatrol` | 본부 → 기사단 순찰대 | `oso_screens.py` | 확인(A122, 칸 10개는 `OSO_23`·5-16절) |
| `prsnt_oso_report` | 본부 → 보고서 | `oso_screens.py` | 확인(P9·P12) |

## 5. 검수하지 못한 것과 이유

- 시험·빌드·게임을 돌리지 않았다(검수 규칙). 3-2절의 '게임 영향'은 코드 읽기에서 나온 추정이다.
- `test_oso.py`는 함수 구성과 순찰대 복귀 시험 줄만 읽었다. 시험 칸마다의 빠짐(R23·R24 뒤로 더해진 기능)은 대조하지 못했다.
- `docs/review/antigravity/review_oso.md`(94KB)는 절 제목만 봤다. 개선 전 화면 기준의 리뷰라 지금 화면과 항목별로 대조하지 않았다.
- `OSO_02`·`03`·`04`·`06`·`07`·`08`·`09` 본문과 `OSO_DECISIONS.md` 전체는 읽지 않고 수치·슬롯·미확인 줄만 찾았다. 이 문서들의 화면 좌표·문구 서술은 대조하지 않았다.
- 화면 좌표의 겹침·글자 잘림은 코드로 판정하지 않았다(`OSO_10` 1-1절이 좌표는 코드가 기준이라고 밝힘). OSO-T20만 따로 올렸다.
- OSO_18~23 생성기는 접점만 봤다. OSO-C05, OSO-T02·T22·T24, 화면 8개, store_2~10 슬롯의 서로 겹침은 U6에서 확인해야 한다.
- `HANDOFF.md`는 지정된 절만 읽었다. 5-16절은 변수·못 본 것 줄만 봤다.
