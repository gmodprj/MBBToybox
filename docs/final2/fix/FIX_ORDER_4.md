# 수정 지시서 4 — G5 diff 교차 검증에서 인용한 지적

Dec 12, 2026 · @claude

통합 커밋 `74cd3b2`의 diff를 코덱스 네 묶음과 안티그라비티 두 묶음이 검토해 낸 지적 가운데 검수 세션이 코드에서 확인해 인용한 것이다. 공통 규칙은 `FIX_COMMON.md`를 그대로 따른다. 항목 하나가 한 가지 일이고, 여기에 없는 것은 고치지 않는다.

## 0. 코드

### G5-11 (중, 검수 세션) 치트 `비용, 유지비 면제`가 계급 장비 일괄 구입에는 걸리지 않는다
- 지금: 치트 설명은 `지휘관 모집, 승급, 보충, 장비 비용과 주급, 군대 유지비 0`(`tools/wbmerge/oso_cheat.py:38`)이다. 장비 한 칸 구입은 `omcs_gear_try` 훅(`:125`)으로 0이 되지만, `계급 장비 구입`(`omcs_gear_auto`, `omcs_gear.py:136~146`)에는 훅이 없어 군사 예산을 그대로 빼고, 예산이 모자라면 사유 14로 막는다.
- 바라는 동작: 치트가 켜지면 비용 합이 0이고 예산이 0이어도 된다. 바꿀 칸·강화 고르기·창고로 갈 수는 치트와 무관하게 같다. 확인 창은 예산의 앞뒤 값이 같게 보인다.
- 방법: `oso_cheat.omcs_hooks`의 `omcs_gear_try` 줄 다음에 `splice(B, 'omcs_gear_auto', ['call_script omcs_gear_free', 'try_begin', 'eq :l3 0', 'try_begin', 'eq :l9 0'], before=[*cheat_on('oso_ch_mfree'), 'assign :l8 0', 'end_try'])`. `omcs_gear_price`는 건드리지 않는다(낀 장비와 값을 견주는 데 쓴다). `:l8`은 비용 합이다.
- 문서: `docs/oso/OSO_20_ORDERS_RECHECK.md:78`의 훅 목록에 `omcs_gear_auto`(2026-12-12)를 더한다.
- 시험(`test_omcs_gear.py`): 치트를 켜고 예산 0에서 `omcs_gear_auto 1`이 0(성공)을 돌려주고, 장비는 치트를 끈 때와 같게 바뀌고, 예산과 `omcs_wk_out`이 그대로다. 치트를 끄면 비용이 그대로 나간다. 고치기 전 생성기에서 실패해야 한다.

### G5-12 (하, 안티그라비티) 비용이 0인 지휘관 장비 구입 알림에 `-0 디나르`가 붙는다
- 지금: `omcs_gear_do`(`omcs_gear.py:128`)는 알림을 비용이 아니라 출처(`omcs_gr_src`)로 가른다. 치트 `비용, 유지비 면제`로 사면 `(군사 예산 -0 디나르)`가 뜬다. 지시서 1의 `R2-C11`이 이 자리를 '이미 가른다'고 잘못 적어 빠졌다. `omcs_gear_auto`(`:146`)도 `G5-11` 뒤로 같은 꼴이 된다.
- 방법: 두 자리의 `display_message qstr_omcs_gr_done <색>`을 `try_begin` · `eq <비용> 0` · `display_message qstr_omcs_gr_done0 <같은 색>` · `else_try_begin` · `display_message qstr_omcs_gr_done <같은 색>` · `end_try`로 바꾼다(비용은 `omcs_gear_do` `:l2`, `omcs_gear_auto` `:l8`). 새 문구는 없다(`gr_done0`을 쓴다). 출처로 가르는 바깥 갈래는 그대로 둔다(`omcs_gw_gear` 호출 때문).
- 시험(`test_omcs_gear.py`): 치트를 켠 한 칸 구입과 일괄 구입의 알림이 `장비를 바꾸었습니다.`로 끝난다. 치트를 끄면 지금 문구 그대로다. 앞은 고치기 전 생성기에서 실패해야 한다. `test_omcs_army.py:298~311`의 알림 색 단정이 함께 통과해야 한다.

## 1. 화면

### G5-01 (중, 안티그라비티) 병사 AI 설정 화면의 안내 글이 버튼 이름과 다르다
- 지금: 하단 버튼은 `완료`인데 안내 글은 `Esc: 닫기`다(`tools/wbmerge/sai_patch.py:121`·`:605`, `qstr_dpl_esc`를 빌려 씀). 외교 규칙(`dpl_ui.py:322`, `qstr_dpl_r_esc`)과 중립 국가 설정(`nfr_ui.py:48`, `esc_ok`)은 같은 꼴에서 `Esc: 완료`다.
- 방법: `sai_patch.py`의 `DPL_TEXTS`와 안내 글 오버레이에서 `qstr_dpl_esc`를 `qstr_dpl_r_esc`로 바꾸고 그 줄의 주석을 맞춘다. 새 문자열은 더하지 않는다.
- 시험: `test_sai.py`의 하단 바 단정과 `refusals`의 문자열 이름을 바꾼다. 바꾼 단정은 고치기 전 생성기에서 실패해야 한다.

### G5-02 (중, 안티그라비티) 전장 지휘 설정 화면의 안내 글이 버튼 이름과 다르다
- 지금: 하단 버튼은 `완료`인데 `rtc_patch.py:385`의 `('esc', 'Esc: 닫기')`가 보인다.
- 방법: 그 글을 `Esc: 완료`로 바꾼다. 이 글을 `prsnt_rtc_settings` 말고 다른 화면도 쓰면 멈추고 `NEEDS_CONTEXT`로 알린다.
- 시험: `test_rtc.py:1909` 근처의 기대값을 바꾼다. 고치기 전 생성기에서 실패해야 한다.

## 2. 시험

### G5-03 (하, 안티그라비티) 새 영웅 출현 알림의 색을 지키는 단정이 없다
- 지금: `test_dpl.py:1400~1401`의 `more`는 `dpl_appear_new`를 판정된 자리로 빼지만, 지도 알림 색을 보는 반복(`:1393`)에는 없다.
- 방법: `:1393`의 묶음에 `'dpl_appear_new'`를 더한다. 코드의 색은 바꾸지 않는다.
- 확인: `dpl_dfes.py`의 그 알림 색을 임시로 `NOTE_NEWS`로 바꾸면 실패하는지 보고 되돌린다.

## 3. 문서와 주석

| 번호 | 낸 곳 | 자리 | 고칠 것 |
| --- | --- | --- | --- |
| G5-04 | 코덱스·안티그라비티 | `HANDOFF.md:222` | 에이전트 슬롯 `1210~1212(전장 지휘)` → `1210~1215(전장 지휘)`. 1213·1214·1215의 쓰임은 `rtc_patch.py:296~298`에서 읽어 짧게 적는다 |
| G5-05 | 코덱스·안티그라비티 | `tools/wbmerge/dpl_patch.py:6`, `tools/wbmerge/README.md:51` | 외교가 더하는 대화 `8` → `10`(`test_dpl.py:1563`이 10을 단정). `docs/dpl/DPL_02_LOG.md`의 줄은 그날의 기록이라 원문을 두고, `:12`의 수 뒤에 `(2차 검수 뒤 10줄)`만 덧붙인다 |
| G5-06 | 안티그라비티 | `docs/nfr/NFR_01_DESIGN.md:23` | `병사 AI 3100~3128 뒤` → `병사 AI 3100~3129 뒤` |
| G5-07 | 코덱스 | `tools/wbmerge/README.md:33`·`:35` | 체인이 남기는 입력과 묶음이 쓰는 입력 목록에 `base23`(24단계 시험의 입력)을 더한다 |
| G5-08 | 코덱스 | `docs/ui/03-layout-spec.md:9`·`:40`, `docs/ui/04-interaction-contracts.md:23`, `docs/ui/08-implementation-tracking.md:91`, `docs/oso/OSO_10_UI_UX.md:54` | 병종 공방 메인의 복귀 버튼은 `V057` 뒤로 `뒤로`이고 병종 공방 메뉴(`menu_pctf_main`)로 간다(`tools/pctf/pctf_const.py:385`, `core_patch.py:323`). 날짜가 붙은 기록 문장은 지우지 말고 뒤에 `(2026-12-12부터 '뒤로', 병종 공방 메뉴로)`를 덧붙이고, 날짜 없는 표의 값은 새 값으로 고친다. 같은 사실을 `야영 메뉴로`로 적은 다른 줄이 `docs/ui`·`docs/oso`에 있으면 같이 고치고 보고서에 적는다 |
| G5-09 | 검수 세션 | `tools/wbmerge/nfr_logic.py:191` | 줄 끝 공백 하나를 지운다(생성 결과 그대로) |
| G5-10 | 검수 세션 | `docs/final2/fix/FIX_REPORT_V035.md:9` | 추론 단계 `8(세션에 주어진 값)` → `High` |
| G5-13 | 안티그라비티 | `docs/oso/OSO_24_CK_STATS.md:64` | `기록 슬롯 940~959` → `기록 슬롯 940~979`(같은 문서 3·4절, `port_features.SLOT_RESERVED`와 맞춤) |
| G5-14 | 안티그라비티 | `tools/pctf/trees/README.md:22` | 명령에 `<모듈 폴더>` 인자를 더한다(`test_tree_cfg.py:27~28`은 인자가 없으면 끝난다). 바로 앞뒤 명령이 모듈을 적는 꼴과 맞춘다 |

`G5-07`·`G5-08`은 안티그라비티 둘째 묶음도 같은 지적을 냈다. `docs/ui/04-interaction-contracts.md:7`의 주석도 `G5-08`에 든다.
