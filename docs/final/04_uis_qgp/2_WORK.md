# 전체 아이템 상점(UIS)·후기 고정 수정(latefix)·쿠알리스 보석 주머니(QGP)·접두사 표(imods) 최종 검수 작업 문서

Dec 04, 2026 · @claude

빌드 12단계(UIS)·14단계(latefix)·15단계(보석 주머니)와 접두사 표를 문서·생성기 코드·생성 결과(`build\ps3`) 세 쪽에서 맞춰 보았다(읽기 전용, 시험·빌드·게임 실행 없음). 지적은 문서 정합성 11건(중 3·하 8), 코드 결함 9건(중 2·하 7), 시험 공백·게임 미확인 19건, 정리 후보 4건이다. 세이브 손상·크래시급(상)은 없다.

## 1. 검수 범위와 읽은 파일

| 구분 | 파일 | 읽은 범위 |
| --- | --- | --- |
| 문서 | `HANDOFF.md` | 1절의 UIS(26행)·전투 안정성(21행)·보석 주머니(30행), 2절(37행), 3절(53·74·77·78행), 5절(111·122·128행), 5-5절(313~338행), 6절(538행). 그 밖은 키워드 검색만 |
| 문서 | `docs/uis-design.md` | 전부(430줄) |
| 문서 | `docs/qualis-stack-design.md` | 전부(269줄) |
| 문서 | `reports/Mount & Blade Warband PoP 아이템 접두사 정리 (상태·강화·가격 배율).md` | 전부(133줄) |
| 문서 | `games/mount-blade-warband.md`, `docs/oso/OSO_13_IMPLEMENTATION_LOG.md` | UIS·보석·FIX 관련 줄만(74·99~106·132·133행, 347~393·590~644행) |
| 코드 | `tools/wbmerge/uis_patch.py`(524줄), `imods.py`(84줄), `qualis_stack.py`(495줄), `qualis_layout.json`, `latefix.py`(143줄) | 전부 |
| 코드 | `tools/wbmerge/test_uis.py`, `test_qualis_stack.py` | 무엇을 시험하는지(머리말, `main`, 해석기의 조건 처리) |
| 코드(연결부) | `tools/wbmerge/chain.py`, `runall.sh`, `oso_patch.py`의 UIS·보석 연결(93·99·211~243·496~505행), `tools/build_complete.ps1`의 12~15단계 | 해당 줄 |
| 생성 결과 | `build\ps3\11_tweaks`·`12_uis`·`15_qualis`·`base15`·`16_oso`·`module` | 레코드 수, 변수 목록, 기호로 풀어 본 스크립트·메뉴·화면(`uis_*`, `qgp_*`, `prsnt_uis_main`, `prsnt_qgp_take_out`, `wse_savegame_loaded`, `game_start`, `loot_player_items`, `ip_decap_effects`, `oso_open_shop`, `oso_build_cancel` 등) |

확인 방법: `wbfmt`·`pf_hooks.sym`·`phase0_audit.walk`로 txt를 읽기만 하는 짧은 파이썬(임시 스크립트는 scratchpad). 아이템 수·강화 단계 표·접두사 표는 `build\ps3\12_uis\item_kinds1.txt`와 게임 `Data\item_modifiers.txt`로 다시 계산했다.

## 2. 검수 항목과 결과

| 항목 | 결과 | 비고 |
| --- | --- | --- |
| 1. UIS 상태 슬롯과 다른 기능의 겹침 | 겹침 없음 | 설치본 전체에서 `trp_find_item_cheat`(병종 4번) 슬롯을 쓰는 곳은 pandol 정렬 0~19(`pf_new_order_of_item_types`), UIS 200~386, OSO 진입(`oso_open_shop`: 200·201·207·208·209·216·228·229·337·383·384·385)뿐. 변수 병종에 200~386번 슬롯을 쓰는 다른 코드(영웅·대화 상대 대상)는 이 병종에 닿지 않음. 문서의 범위 표기는 낡음(UIS-D02) |
| 2. 가격 계산·넘침·검사 순서 | 지금 설정에서는 문제없음, 추정 1건·미확인 2건 | 값 x 배율 / 100 x 계수 / 100(두 번 버림), 최소 1, 할인 뒤 다시 최소 1(`uis_patch.py:282~290`). 가장 비싼 `itm_Cloaked_Blade`(200,000)·걸작 x17.5·계수 130%·수량 100 = 455,000,000으로 32비트 안. 검사 순서는 소지금 → 빈칸 → 지불 → 지급(`:294~298`). UIS-C03, UIS-T02, UIS-T10 |
| 3. OSO가 UIS를 여는 경로와 인자 초기화 | 고정이 남는 결함 없음 | 진입은 두 곳뿐(`menu_camp_action.mno_action_uis`, `oso_open_shop`). 캠프 진입은 고정·할인·자금·지불·상한 5개를 0으로(`:333~334`), OSO 진입은 5개를 모두 새로 쓰고 쪽·선택·결과·강화·검색을 비움(`oso_patch.py:211~216`). 닫을 때는 비우지 않지만 다음 진입이 반드시 덮는다. `uis_balance`·`uis_pay`는 설치본에서 OSO판으로 바뀌어 있음. 남는 것은 결과 문구(UIS-C01) |
| 4. 대상 아이템 수, 강화 단계 수치 | 코드·빌드·설계서 일치, 인계 문서만 낡음 | 지금 대상 2,775개(= 2,834 - 0번 1 - 튜토리얼·연습 44 - 모델 없음 5 - 값 0 추가 9). 설치본 아이템은 2,835개(끝의 `itm_qualis_pouch`는 구운 범위 `1~2,833` 밖). 강화 단계 재계산: 장비 2,699 = 다 있음 455 + 전부 없음 169 + 일부 없음 2,075, 추가 단계 6,291, csv 2,244줄 - 설계서 10-7-0과 같음. 엔진 접두사 43개의 이름·배율·빈도가 `imods.IMODS`와 같음. UIS-D01 |
| 5. 보석 주머니 | 치환 수 일치, 결함 2건·연결부 1건 | `build\ps3\base15`에서 `cf_qgp_has` 123 + `qgp_take` 104 + `qgp_give` 10 = 237, `cf_qgp_has_item` 4 + `qgp_remove_item` 4 = 8, 합 245. 허용 6곳 외 보석 연산 0. 흡수 호출: 메뉴 머리 17·매시간 트리거 #2 맨 앞·`game_start`/`wse_savegame_loaded` 끝·`loot_player_items` 끝. 패배 손실은 개마다 독립 20% 굴림이라 반올림이 없음(`qualis_stack.py:127`). 주머니 판매 뒤 복원은 `qgp_sync`의 '0개면 추가'(`:111~112`). OSO 승급소·지부는 `qgp_count`·`qgp_take`로 연결. QGP-C01~C03 |
| 6. latefix FIX-3·FIX-4가 15~18단계 뒤에도 유효한가 | 유효, 잠재 결함 1건 | 표식 `pf_var_layout_v2`는 `base15`·`16_oso`·`module` 모두 1774번(1775번째 줄), 12단계 변수 1,774개가 설치본 목록의 앞부분과 같음. 설치본 `wse_savegame_loaded` 맨 앞 195개 연산이 이전 블록(이동 80·비움 111, 다시 계산한 값과 같음), `game_start`는 표식 1 뒤에 15~18단계 호출. `spr_ip_head`는 플래그 0·충돌체 없음, `ip_decap_effects`는 지면 +10. 싱글 전투에서 소품을 새로 만드는 코드는 여전히 이것 하나. LFX-C01·C02 |
| 7. 화면 규칙과 '미확인' 목록 | 규칙 위반 없음 | `prsnt_uis_main`: 게임 버튼 7, 칸 이미지 버튼 1종, 글자 버튼 0. `prsnt_qgp_take_out`: 게임 버튼 2, 글자 버튼 0. 문구는 빌드 때 `font_ok`로 걸러지고 설치본 문자열에 금지 기호 없음. 화폐 표기 '디나르'는 모듈 번역(417곳)과 같음. 미확인 목록은 3-3절 |
| A. 문서 정합성 | 11건 | 3-1절 |
| B. 코드 결함 | 9건 | 3-2절 |
| C. 시험 공백·게임 미확인 | 19건 | 3-3절 |
| D. 정리 후보 | 4건 | 3-4절 |

## 3. 발견 사항

### 3-1. 문서 정합성

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| UIS-D01 | 중 | `HANDOFF.md:26`, `HANDOFF.md:319`, `HANDOFF.md:326` | 대상을 '2,784개(0번·튜토리얼·연습 44개·모델 없는 5개 제외)', 게임 확인을 '무역품 50개 2쪽'으로 적었다. 2026-11-28 값 0 아이템 9개 제외 뒤로 대상은 2,775개, 무역품은 48개다 | `docs/uis-design.md:304~308`, `build\ps3\12_uis`로 다시 센 값(제외 59, 대상 2,775, 무역품 48), `uis_patch.py:128~138`·`246` | 세 곳을 2,775개·값 0 제외·무역품 48개로 고친다. `docs/uis-design.md:328`·`333`은 2026-11-25 기록이므로 '당시 값' 표시만 | 확정 |
| UIS-D02 | 중 | `HANDOFF.md:325`, `tools/wbmerge/uis_patch.py:19`, `docs/uis-design.md:316` | 상태 저장을 '슬롯 200~334'로 적었으나 실제는 200~386이다(228 강화, 229 고정, 336 최근 강화, 337 할인, 338 콤보, 340~382 콤보 순번, 383~386 지불·상한). 설계서 316행은 범위가 겹치게 적혀 있고(200~219와 210~226) 뒤 절(10-7-1·10-10·10-11)에 흩어져 있다. 다음 작업이 335~386을 빈 칸으로 보고 쓸 수 있다 | `uis_patch.py:43~59`(`SLOT_END = 387`), 설치본 `uis_*`·`prsnt_uis_main` 해석 결과 | 인계 문서와 생성기 머리말을 '200~386(204·205·335·339 빈 칸)'으로, 설계서 10-5에 전체 표 한 개 | 확정 |
| UIS-D03 | 중 | `HANDOFF.md:336`, `docs/uis-design.md:423` | '12~15단계만 다시 만들기'가 `build\tweaks_build`·`build\ptw42_tweaks`·`build\ptw42_base_txt`(모두 2026-11-29)를 입력으로 가리킨다. 지금 흐름은 `chain.py` → `build\ps3`이고, `build\ptw42_tweaks`는 `build\ps3\11_tweaks`와 txt 7개(`conversation`·`meshes`·`presentations`·`quick_strings`·`scripts`·`simple_triggers`·`triggers`)가 다르다. 적힌 대로 하면 그 뒤 8b~11단계 변경이 빠진 결과가 나온다 | 폴더 바이트 비교(이번 검수), `tools/wbmerge/chain.py:16~17`·`55~63` | 두 곳을 '`chain.py <새 폴더>`로 9~18단계를 다시 만든다, 12단계 입력은 `build\ps3\11_tweaks`'로 바꾼다 | 확정 |
| UIS-D04 | 하 | `docs/uis-design.md:314`, `docs/uis-design.md:318` | '스크립트 6개, 빠른 문자열 61개', '`INIT_VERSION`(2)'. 지금은 스크립트 8개(`uis_balance`·`uis_pay` 추가), 빠른 문자열 161개, `INIT_VERSION` 3 | `uis_patch.py:61`·`84`·`89~113`, `quick_strings.txt` 4,047 → 4,208, 설치본 `uis_init`의 `!troop_slot_eq … 206 3` | 수치 갱신 | 확정 |
| UIS-D05 | 하 | `docs/uis-design.md:300`, `HANDOFF.md:323`, `tools/wbmerge/uis_patch.py:15` | 구매를 '`troop_add_items` + `troop_remove_gold`'로 적었다. 지금은 `uis_pay`가 성공한 뒤 `troop_add_item`(접두사)를 수량만큼 반복한다 | `uis_patch.py:291~298`, 설치본 `uis_buy` | 문구 갱신 | 확정 |
| UIS-D06 | 하 | `HANDOFF.md:128`, `docs/uis-design.md:385` | 남은 확인에 '저장·재로드'가 그대로 있다. 구매품의 저장·불러오기는 2026-11-29에 확인됐다(`uis8`에 저장 → 불러온 뒤 강화 세 개 유지) | `docs/uis-design.md:372`, `games/mount-blade-warband.md:106` | '저장·재로드'를 지우거나 '화면 상태(쪽·선택·검색어) 재로드'로 좁힌다(UIS-T03) | 확정 |
| UIS-D07 | 하 | `docs/uis-design.md:43` | `trp_find_item_cheat`를 'troops.txt 30번'으로 적었다. 병종 번호는 4이고(파일 31번째 줄), 같은 이름이 1198번에도 있어 도구는 첫 번째를 쓴다 | `build\ps3\module\troops.txt`, `games/mount-blade-warband.md:99`('4번') | '4번'으로 | 확정 |
| UIS-D08 | 하 | `reports/…아이템 접두사 정리 (상태·강화·가격 배율).md:41`, `:47`, `:109`, `:118` | 상점 행이 '그 아이템이 허용하는 접두사만'(2026-11-29 뒤 유형 단계 전부), 우수한·정교한 능력치가 '미확인'으로 남아 있다. 같은 문서 114행과 설계서는 실측(우수한 피해 +1, 정교한 변화 없음)을 적었다 | `docs/uis-design.md:372`, `imods.py:49~58` | 109행 문구와 표·미확인 목록을 실측에 맞춘다 | 확정 |
| QGP-D01 | 하 | `docs/qualis-stack-design.md:76`, `:78` | `qgp_take`·`qgp_take_out`이 'reg0 = 뺀(꺼낸) 개수'를 돌려준다고 적었다. 코드는 reg0을 쓰지 않는다(같은 문서 205행 '`qgp_count`만 reg0을 씀'과도 어긋남) | `qualis_stack.py:89~103`, 설치본 `qgp_take`(16연산)에 reg0 대입 없음 | 5절 표에서 reg0 문구 삭제 | 확정 |
| QGP-D02 | 하 | `docs/qualis-stack-design.md:110`, `:117`, `:119`, `:121`, `:184` | 설계 절(4~8절)이 결과와 다르다: 정리 호출 '메뉴 머리 끝'(실제 맨 앞), '새 스크립트 7개'(10개), '1시간 트리거 1개 끝에'(기존 #2 맨 앞, 새 트리거 없음), '새 변수 3개'(7개). 184행 '0 데나르'는 게임 표기 '디나르' | `qualis_stack.py:44`·`72~73`·`384`·`392`, `docs/qualis-stack-design.md:203~206`(결과 절은 맞음) | 4~8절 머리에 '설계 기록, 결과는 13절' 한 줄(UIS 문서 9~10행과 같은 방식), 오기 수정 | 확정 |
| LFX-D01 | 하 | `HANDOFF.md:37`, `tools/wbmerge/latefix.py:22`, `tools/build_complete.ps1:17` | 2절이 14단계를 'FIX-3'만으로 적고 단계 나열이 16단계에서 끝난다(17·18단계 없음, 빌드 문서 단위와 겹침). '표식이 변수 목록 끝'이라는 표현은 14단계 시점 기준이고 지금은 표식 뒤에 941개가 더 있다 | `HANDOFF.md:53`(FIX-4 설명은 있음), `build\ps3\module\variables.txt`(2,716줄, 표식 1775번째) | 2절에 FIX-4와 17·18단계를 더하고, '끝'을 '14단계 시점의 끝(1774번 고정)'으로 | 확정 |

### 3-2. 코드 결함

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| QGP-C01 | 중 | `tools/wbmerge/oso_patch.py:505`(설치본 `oso_build_cancel`) | 개인 기사단 지부 건설을 취소할 때 보석을 `troop_add_item trp_player itm_qualis`로 낱개 지급한다. 시작 때는 `qgp_take`로 주머니에서 뺐다(`oso_patch.py:503`). 낱개는 다음 정리 때 주머니로 들어가지만, 인벤토리 빈 칸이 모자라면 지급이 조용히 빠져 보석이 사라질 수 있고, 흡수 때 `손실 물품` 메시지가 뜬다. 15단계의 '허용 밖 보석 연산 0' 검사는 16단계 출력을 보지 않아 잡지 못했다(설치본에서 허용 밖 2곳: 이것과 `oso_stock_class`의 비교) | 설치본 해석: `try_for_range :l5 0 oso_c_cko_gems` / `troop_add_item trp_player itm_qualis 0`. `docs/oso/OSO_DECISIONS.md:115`(A127 '취소하면 돌려줌') | `call_script qgp_give <개수>`로 바꾼다(OSO 단위 소관, 여기서는 연결부로 보고). 빈 칸이 없을 때 지급이 빠지는지는 엔진 동작이라 게임 확인 필요(QGP-T07) | 코드 확정, 손실 조건은 추정 |
| LFX-C01 | 중(잠재) | `tools/wbmerge/latefix.py:116`, `:122~123` | FIX-4가 값을 옮긴 뒤 '기준선 범위에서 이름이 달라진 자리'를 모두 0으로 비우는데, 옮겨 간 자리도 이름이 달라진 자리라 기준선 범위 안이면 방금 옮긴 값이 0이 된다. 지금은 목적지 1694~1773이 기준선(1,682개) 밖이라 겹침 0건으로 영향이 없다. 인계 문서가 정한 다음 절차('기준선을 그때의 설치본 목록으로 바꾸고 판 번호를 올린다', `HANDOFF.md:538`)를 따르면 기준선이 2,716개가 되어 목적지가 범위 안에 들어가 옮긴 값이 지워진다 | 다시 계산: 이동 80(1602~1681 → 1694~1773), 비움 111(1571~1681), 목적지 ∩ 비움 = 0. 설치본 `wse_savegame_loaded` 앞 195연산과 같음 | `clear`에서 이동 목적지를 뺀다(`if i not in {j for _, j in moves}`). 지금 설치본·세이브에는 손대지 않아도 된다 | 확정(코드), 지금 영향 없음 |
| UIS-C01 | 하 | `tools/wbmerge/uis_patch.py:333~335`, `:448~456` | 캠프에서 상점을 닫았다 다시 열면 지난 결과 문구('샀습니다: …', '소지금이 부족합니다')가 그대로 보인다. 결과 슬롯(216)은 분류·검색·칸 선택·강화·지불을 바꿀 때만 지워지고, 닫기와 평소 캠프 진입(고정 0)에서는 지우지 않는다. 슬롯이 세이브에 남아 불러온 뒤 첫 진입에도 보인다 | `camp_reset`은 고정이 0이 아닐 때만 `res`를 0으로. `close`는 `close_item_details`·`presentation_set_duration 0`뿐 | 캠프 진입에서 `res`를 항상 0으로 | 확정 |
| UIS-C02 | 하 | `tools/wbmerge/uis_patch.py:377~380`, `:221~223` | 무기고(고정 3)에서 분류 콤보에 `말`·`무역품`·`책과 기타`가 그대로 나오고, 고르면 '조건에 맞는 아이템이 없습니다'만 보인다 | `test_uis.py:536`이 무기고에서 두 분류가 0개임을 확인. 설계서 10-12는 '분류 콤보는 그대로 쓴다'만 적음 | 고정 3일 때 세 분류를 콤보에서 빼거나 설계서에 알려진 한계로 적는다 | 확정 |
| UIS-C03 | 하 | `tools/wbmerge/uis_patch.py:286~292` | 합계 = 단가 x 수량에 상한이 없다. 기본 설정의 최댓값은 455,000,000이지만 Pendor Tweaks 구매 배율 상한 20000%(`tweaks.json:11`)에서는 단가 1,050,000,000, 수량 100 합계 105,000,000,000이 된다. 엔진 연산이 64비트면 '소지금 부족'으로 끝나고, 32비트로 잘리면 음수 합계가 소지금 검사를 지나 `troop_remove_gold`·`val_sub oso_funds`에 음수가 들어간다 | 값 최댓값 200,000(`itm_Cloaked_Blade`), 접두사 최대 1750. 엔진 변수 폭은 이 저장소 자료로 확인하지 못함 | `uis_buy`에서 합계가 0 이하이거나 정해 둔 상한을 넘으면 부족으로 처리. Pendor Tweaks 단위의 같은 종류 지적과 함께 판단 | 추정 |
| UIS-C04 | 하 | `tools/wbmerge/uis_patch.py:296~298` | `uis_pay`가 0을 돌려주면 그 가지가 조용히 끝나 결과 슬롯이 바뀌지 않는다. 직전에 구매에 성공했다면 '샀습니다'가 다시 보인다. 지금은 바로 앞에서 같은 잔액으로 검사하므로 닿지 않는 길이다 | 설치본 `uis_buy` 20~29번 연산, OSO판 `uis_pay`는 자금 부족이면 reg0 0 | 지불 실패 가지에 `res = RES_GOLD` | 확정(지금은 도달 불가) |
| QGP-C02 | 하 | `tools/wbmerge/qualis_stack.py:89~95` | `qgp_take`가 주머니로 모자라는 만큼을 낱개에서 뺄 때, 아직 흡수되지 않은 낱개(방금 받은 것)와 꺼내 둔 몫을 가리지 않고 `qgp_kept`를 줄인다. 예: 주머니 0·꺼낸 몫 2·낱개 5에서 3개를 쓰면 `qgp_kept`가 0이 되어 꺼내 둔 2개가 이어지는 정리에서 주머니로 들어간다(A28과 다름, 총 개수는 맞음). 정리가 메뉴마다 돌아 조건이 드물다 | 설치본 `qgp_take`: `val_sub qgp_kept :l3` / `val_max qgp_kept 0` 뒤 `call_script qgp_sync` | 빼기 전에 `qgp_sync`를 먼저 부르거나 '낱개 - 꺼낸 몫'을 먼저 소진 | 확정 |
| QGP-C03 | 하 | `tools/wbmerge/qualis_stack.py:50~53` | 정리 호출 메뉴 17곳은 15단계 시점 목록이다. 16단계가 요새 메뉴(`menu_stronghold`)에 창고 전리품 화면 10개(`trp_oso_store_1`~`10`)를 붙였지만 그 메뉴 머리에는 정리가 없어, 창고에서 꺼낸 낱개 보석과 창고에 넣은 주머니의 복원이 다음 매시간 정리까지 늦는다 | 설치본에서 `change_screen_loot`를 여는 메뉴와 `call_script qgp_sync` 머리 대조 | 설계의 매시간 정리로 보완되므로 문서에 알려진 한계로 적거나 16단계가 요새 메뉴 머리에 정리를 더한다 | 확정 |
| LFX-C02 | 하 | `tools/wbmerge/latefix.py:102~118` | FIX-4는 표식을 '그 시점 목록 끝'에 붙일 뿐, 그 번호가 기존 세이브와 같은 1774인지 검사하지 않는다. 9~12단계가 채움 칸 밖에 변수를 하나라도 더하면 표식이 밀려 기존 세이브에서 이전이 다시 도는데(실제로 한 번 겪음), 빌드는 그대로 통과한다. 뒤 단계 시험은 자기 단계 앞뒤 번호가 같은지만 본다 | `docs/pendor-tweaks-design.md:450`, `test_qualis_stack.py:268`, `test_oso.py:607` | `latefix.py`에 '표식 번호 = 1774' 고정 검사를 넣어 다르면 멈춘다 | 확정 |

### 3-3. 시험 공백·게임 미확인

| ID | 항목 | 출처 문서 | 지금도 유효한가 | 확인 방법 제안 |
| --- | --- | --- | --- | --- |
| UIS-T01 | 소지금 부족·빈칸 부족의 게임 내 표시(해석기만). 기사단 자금 지불의 '기사단 자금이 부족합니다'도 기록 없음 | `docs/uis-design.md:385`, `HANDOFF.md:128` | 유효 | 소지금보다 비싼 아이템 구매, 인벤토리를 채운 뒤 구매, 마구간에서 지불을 자금으로 바꿔 자금보다 비싼 말 |
| UIS-T02 | 가격 계수가 100이 아닐 때 화면 가격 = 엔진 정보창 가격. 문서의 게임 기록(988 → 2,568·11,362, 473 → 425)은 계수 100으로 계산한 값과 같아, 거래 스킬·Pendor Tweaks 구매 배율이 섞인 상태의 일치 기록이 없다. 코드는 접두사 배율과 계수에서 각각 버림(`uis_patch.py:288`)이라 엔진 계산 순서와 다르면 1 차이가 날 수 있다. 시험의 계수 130은 대역 | `docs/uis-design.md:385`, `HANDOFF.md:128`, `test_uis.py:35`·`64` | 유효(Pendor Tweaks 단위 PTW-T18과 겹침) | 구매 배율 200%, 거래 스킬 낮은 세이브에서 접두사 있는 값싼 아이템(예: 값 7·녹슨)의 칸 가격과 정보창 가격 비교 |
| UIS-T03 | 저장·재로드 | `docs/uis-design.md:385`, `HANDOFF.md:128` | 부분 해소: 구매품은 2026-11-29 확인(`docs/uis-design.md:372`). 화면 상태(쪽·선택·검색 표시 슬롯은 남고 s70은 사라짐)의 재로드는 기록 없음 | 검색 중 저장 → 불러와 상점 열기 |
| UIS-T04 | 한글 검색어 입력 | `docs/uis-design.md:386`, `HANDOFF.md:128` | 유효 | 사용자가 직접 한글 입력 |
| UIS-T05 | 해상도·창 크기가 다를 때 배치(1456 x 819만 확인) | `docs/uis-design.md:387`, `HANDOFF.md:128` | 유효 | 다른 창 크기에서 격자·오른쪽 패널·아래 버튼 |
| UIS-T06 | 강화 단계: 말·활·투척·총기의 화면(해석기만), 강화 장비의 실제 전투 수치 | `docs/uis-design.md:374`, `HANDOFF.md:122`, `games/mount-blade-warband.md:106` | 유효 | 네 유형에서 강화 콤보·정보창, 강화 무기로 전투 피해 비교 |
| UIS-T07 | 가격 계산 중 시세 대상을 `p_temp_party`로 바꿨다 되돌리는 동작(직전 마을 무역품 시세가 섞이지 않음) | `games/mount-blade-warband.md:102`('시험 해석기로만') | 유효 | 시세가 다른 마을을 나온 직후 캠프 상점의 무역품 가격 |
| UIS-T08 | 문서에 게임 기록이 없는 화면 요소: 범위 콤보 `고유 장비만`, 수량 100 직접 입력, 여섯 자리 가격(200,000 x 계수)의 칸 안 표시 폭, 무기고의 빈 분류(UIS-C02), 재진입 결과 문구(UIS-C01) | `docs/uis-design.md:324~336`(확인 표에 없음) | 유효 | 한 번에 화면으로 확인. 버튼·글자 구분과 값 잘림도 함께 |
| UIS-T09 | 전체 시험(`runall.sh`)이 `test_uis.py`를 인수 없이 돌려 기본 입력 `build\tweaks_build`(2026-11-29)를 쓴다. 지금 11단계 출력 `build\ps3\11_tweaks`와 txt 9개가 다르다 | `tools/wbmerge/runall.sh:8`, `test_uis.py:33` | 유효 | `runall.sh`에서 `test_uis.py $2/11_tweaks`로 넘기거나 기본값을 바꾼다 |
| UIS-T10 | `test_uis.py`에 없는 경우: 할인 뒤 최소 1, 수량 100 x 고가 합계, 소지금·빈칸 동시 부족, `uis_pay` 실패 가지, 닫았다 다시 열 때 결과 문구, 진입 옵션이 든 캠프 행동 메뉴(지금 선택지 19개)의 화면 표시 | `test_uis.py:324~344`·`482~549` | 유효 | 해석기 경우 추가. 메뉴 표시는 게임 화면(끝 선택지가 보이는지) |
| QGP-T01 | 패배 손실(개당 20%)과 약탈 기록 | `docs/qualis-stack-design.md:262` | 유효(단위 시험만) | 주머니 보석을 가진 채 패배 → 손실 메시지·개수 |
| QGP-T02 | 실제 대화 경로(마법 무기 교환·노도르 병사 교환·영약 교환)와 `!call_script cf_qgp_has`(4곳)·`or:call_script cf_qgp_has`(1곳)·`!call_script cf_qgp_has_item`(2곳)의 엔진 동작. 게임 확인은 임시 선택지로 했고, 해석기는 `or:` 표식을 벗겨 내 처리하지 않는다 | `docs/qualis-stack-design.md:160`·`234`, `test_qualis_stack.py:146` | 유효 | 보석 0개·1개에서 `dlga_trainer_talk_combat`, `dlga_elixir_trade`, `dlga_recruiter_warrior_gem` 선택지 유무 |
| QGP-T03 | 문서에 게임 기록이 없는 경로: 도시 메뉴의 꺼내기 선택지(`mno_qgp_take_out_town`), 새 게임 초기화(`game_start` → `qgp_init`), UIS로 산 보석의 흡수, 지급 경로(`campvader_pimpmeup`의 `qgp_give 10`, `menu_camp_ownorder`의 `qgp_give 3` 두 곳)의 메시지 | `docs/qualis-stack-design.md:158~165`(기대 항목) 대 `:236~254`(결과) | 유효 | 도시 메뉴에서 꺼내기, 새 게임 뒤 보석 받기, 캠프 상점 무역품에서 보석 1개 구매 뒤 닫기 |
| QGP-T04 | 흡수 때 엔진의 `손실 물품: 쿠알리스 보석` 메시지가 보석마다 뜸(끄는 연산 미확인) | `docs/qualis-stack-design.md:261`, `HANDOFF.md:30` | 유효(관찰, 사용자 결정 대기) | 결정이 나면 별도 작업 |
| QGP-T05 | 전체 시험이 `test_qualis_stack.py`를 기본 입력 `build\qst_pre15`(2026-11-28)로 돌린다. `build\ps3`에는 14단계 뒤·15단계 앞 상태의 사본이 없어(`base15`는 15단계 뒤) 지금 빌드를 입력으로 쓸 수 없다 | `tools/wbmerge/runall.sh:8`, `test_qualis_stack.py:34`, `chain.py:62~63` | 유효 | `chain.py`가 14단계 뒤에 `base14`를 남기고 시험이 그것을 받게 한다 |
| QGP-T06 | '허용 밖 보석 연산 0' 검사가 15단계 출력에서만 돈다. 16~18단계가 더한 보석 연산은 어떤 시험도 보지 않는다(QGP-C01이 그렇게 들어옴) | `qualis_stack.py:242~263`·`460~464` | 유효 | 최종 모듈에 같은 검사를 돌리는 시험(허용 목록에 `oso_stock_class` 비교 추가) |
| QGP-T07 | 인벤토리가 가득 찬 상태: `qgp_give` 뒤 주머니 아이템 생성, 꺼내기 화면의 '빈 칸이 없습니다', 지부 취소 환불(QGP-C01) | `test_qualis_stack.py`(해석기만), 게임 기록 없음 | 유효 | 인벤토리를 채우고 세 경우 확인 |
| LFX-T01 | FIX-3: 머리 소품이 지면에 놓인 모습(자유 시점으로 찾지 못함), 장시간 대규모 전투 재현 | `HANDOFF.md:111` | 유효 | 참수 확률을 임시로 올린 큰 야전에서 지면 확인, 10분 이상 전투 |
| LFX-T02 | `latefix.py` 단위 시험이 없다(FIX-3 연산 치환, FIX-4 이동·비움·표식). 다른 시험은 표식 번호가 단계 앞뒤로 같은지만 본다 | `test_qualis_stack.py:268`, `test_oso.py:607` | 유효(Pendor Tweaks 단위 PTW-T22와 같은 항목) | 기준선 배치의 값 표를 해석기로 옮겨 이름별 값 보존 확인, LFX-C01의 겹침 경우 포함 |

### 3-4. 정리 후보

| ID | 대상 | 이유 |
| --- | --- | --- |
| UIS-X01 | `tools/wbmerge/uis_patch.py:13~22` 머리말, `test_uis.py:3`·`:14` 머리말 | 구매 연산·슬롯 범위(200~334)·새 스크립트 5개·'허용하는 접두사만'·기본 입력이 지금 코드와 다르다(UIS-D02·D05와 같은 내용) |
| UIS-X02 | `docs/uis-design.md` 3~9절(91~267행) | 폐기한 v1 설계(메뉴 + 엔진 거래 화면). 9~10행에 폐기 표시는 있으나 본문 절반을 차지하고, `menu_uis_main`·슬롯 0~6·'옵션 수 13' 같은 지금과 다른 내용이 현행처럼 읽힌다. 부록으로 내리거나 별도 기록 문서로 분리 |
| UIS-X03 | `build\tweaks_build`, `build\uis_build`, `build\qualis_build`, `build\ptw42_tweaks`, `build\ptw42_base_txt`, `build\uisst_txt`, `build\uisst_base_txt`, `build\p16_base_txt`, `build\qst_full`, `build\qst_full2`, `build\qst_pre15` | 2026-11-28~29의 중간 산출물(git 제외). `build\ps3`가 대신한다. 단 `test_uis.py`·`test_qualis_stack.py`의 기본 입력이 아직 가리키므로 UIS-T09·QGP-T05를 먼저 처리한 뒤 지운다. 문서가 가리키는 `build\qgp_full`(`docs/qualis-stack-design.md:150`)은 이미 없다 |
| QGP-X01 | `docs/qualis-stack-design.md` 4~8절, 제목의 '(QST)' | 설계 기록과 결과(13절)가 섞여 수치가 둘씩 있다(QGP-D01·D02). 제목 약어는 QST인데 이름표·문서 본문은 `qgp_` |

latefix에는 정리 후보가 없다(지적 없음).

## 4. 화면 목록

| 화면(presentation·메뉴 이름) | 진입 경로 | 생성기 파일 | 문서상 게임 확인 여부 |
| --- | --- | --- | --- |
| `menu_camp_action.mno_action_uis`(`전체 아이템 상점`) | 캠프 → 행동 | `uis_patch.py:323~338` | 확인(2026-11-25, `docs/uis-design.md:328`). 지금 행동 메뉴 선택지 19개에서의 표시는 기록 없음(UIS-T10) |
| `prsnt_uis_main` 평소(제목 '전체 아이템 상점') | 위 선택지 | `uis_patch.py:340~503` | 확인: 격자·정보창·선택·수량·구매·쪽·검색(2026-11-25), 강화 콤보(2026-11-25·29), 값 0 제외 뒤 2,775개(2026-11-28). 미확인: UIS-T01~T08 |
| `prsnt_uis_main` 말 고정(제목 '말 상점') | 요새 → 기사단 본부 → 마구간(`oso_open_shop 5`) | `uis_patch.py`(고정 1) + `oso_patch.py:211~216` | 확인(2026-11-28 P7 할인, 2026-11-29 P16 값 상한·자금 구매, `docs/oso/OSO_13_IMPLEMENTATION_LOG.md:378`·`603~604`). 자금 부족 문구는 기록 없음 |
| `prsnt_uis_main` 식량 고정(제목 '식량 상점') | 본부 → 보급창고(`oso_open_shop 6`) | 같음(고정 2) | 확인(2026-11-28, 같은 문서 `:379`·`:387`) |
| `prsnt_uis_main` 무기고(제목 '무기고') | 본부 → 무기고(`oso_open_shop 10`) | 같음(고정 3) | 확인(2026-11-29 P17 '값 2000 이하' 1,210종, 같은 문서 `:644`). 빈 분류는 기록 없음(UIS-C02) |
| `menu_camp_action.mno_qgp_take_out`(`쿠알리스 보석 꺼내기 (주머니 n개)`) | 캠프 → 행동 맨 위(주머니 0개면 숨김) | `qualis_stack.py:393~402` | 확인(2026-11-28, `docs/qualis-stack-design.md:239`) |
| `menu_town.mno_qgp_take_out_town` | 도시 메뉴, `떠나기` 앞 | `qualis_stack.py:396~407` | 기록 없음(QGP-T03) |
| `prsnt_qgp_take_out` | 위 두 선택지 | `qualis_stack.py:410~439` | 확인(2026-11-28 수정 뒤 재시험, `docs/qualis-stack-design.md:254`). 빈 칸 없음 문구는 기록 없음 |
| 주머니 정보창(`game_get_item_extra_text` 앞 분기) | 인벤토리에서 `쿠알리스 보석 주머니`에 마우스 | `qualis_stack.py:359~363` | 확인(2026-11-28, `docs/qualis-stack-design.md:182~183`·`240`) |
| latefix | 화면 없음 | `latefix.py` | 해당 없음 |

## 5. 검수하지 못한 것과 이유

- 엔진 동작에 달린 판단: 정보창 가격의 계산 순서와 반올림, 스크립트 정수의 폭(32·64비트), `call_script`에 붙은 `!`·`or:`의 처리, 가득 찬 인벤토리에 `troop_add_item`을 했을 때의 결과. 게임을 실행하지 않는 검수라 '추정'·'미확인'으로만 적었다(UIS-C03, UIS-T02, QGP-T02, QGP-C01의 손실 조건).
- 시험 실행: `test_uis.py`·`test_qualis_stack.py`·`runall.sh`를 돌리지 않았다(지시). 시험 건수·통과 여부는 컨트롤러의 전체 시험 결과로 확인해야 한다.
- 화면 배치·색·잘림: 좌표와 연산만 읽었다. 할인 글자(560, 612)와 지불 글자(700, 618)가 붙어 보이는지 같은 것은 화면으로만 판단할 수 있다.
- OSO 쪽 코드: UIS·보석과 맞닿는 줄만 읽었다(`oso_open_shop`, `uis_balance`·`uis_pay` 교체, `qgp_*` 호출, 지부 환불). 본부 화면이 닫힌 UIS에서 돌아오는 처리(`trp_oso_store_1` 슬롯 286)는 OSO 단위 범위로 남겼다.
- `imods.py`의 PCTF 쪽 사용(`AUTO_ORDER`, 장비 값 = 아이템 + 접두사 x 65536)은 PCTF 단위 범위라 보지 않았다.
- `HANDOFF.md`는 1절의 세 행, 2·3·5·5-5·6절의 해당 줄만 읽었다. 그 밖의 절에 UIS·보석·latefix 서술이 더 있으면 빠졌을 수 있다(키워드 `2,784`·`200~334`·`FIX-4`·`uis_patch`·`qualis_stack`·`ptw42`로는 추가 발견 없음).
- `backup\` 폴더는 문서가 가리키는 이름이 있는지만 보았다(`uis_2026-11-25`·`uis_fix`·`uis_v2`·`uis_zero_2026-11-28`·`uisst_2026-11-29`·`qgp_install`·`qgp_fix` 모두 있음). 안의 파일 수·해시는 대조하지 않았다.
