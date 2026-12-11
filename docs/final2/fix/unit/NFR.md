# 수정 지시서 단위 파일 — NFR

Dec 12, 2026 · @claude

단위: 빌드 23단계 중립 국가 지위와 모집(`tools/wbmerge/nfr_patch.py`·`nfr_data.py`·`nfr_logic.py`·`nfr_ui.py`, 시험 `test_nfr.py`). 항목 40건(`build\final2\g4\ITEMS_NFR.md`)을 코드 21, 화면 13, 문서 4로 나눠 썼고 2건은 다른 항목에 합쳤다. 교차 검토(2026-12-12) 뒤 화면 항목 2건(`V039-N`·`V060-N`, 외교 지시서가 중립 국가 몫으로 넘긴 것)을 더해 화면은 15건이다. `NEEDS_CONTEXT` 0건.

모든 항목에 공통인 것(항목마다 되풀이하지 않는다).

- 기준 빌드: `build\er2\module`(끝 모듈), 23단계 입력 `build\er2\base22`. 증거 스크립트는 `build\final2\g4\tmp_NFR\` 아래에 있고 `py -I -X utf8 <스크립트> <인자> < /dev/null`로 돌렸다. 출력은 같은 폴더의 `ev.txt`(해석기 값), `q4.txt`·`q7.txt`(퀘스트 끝 길), `test_run.log`(`test_nfr.py build\er2\base22` → 종료 0, `ok` 281줄, `FAIL` 0).
- 새 빠른 문자열은 기존 목록 사이에 끼우지 않는다. `nfr_logic.py`에 `TEXTS2`, `nfr_ui.py`에 `TEXTS2`를 새로 두고 `nfr_patch.py:46`을 `TEXTS = LG.TEXTS + UI.TEXTS + LG.TEXTS2 + UI.TEXTS2`로 바꾼다(기존 `qstr_nfr_*` 번호 그대로). 아래에서 '새 문구'라고 적은 것은 모두 `TEXTS2`에 넣는다. 항목을 적용하는 차례대로 `TEXTS2`의 끝에 더한다(먼저 적용한 항목의 문구가 앞). 기존 문구는 지우지 않고 내용만 바꾼다. 글꼴에 없는 글자나 겹친 키가 있으면 생성기가 멈춘다(`nfr_patch.py:64`).
- 새 스크립트는 `nfr_logic.py:201~202` `NAMES` 끝에만 더한다. 새 변수는 없다(`nfr_pad_2`·`nfr_pad_3` 그대로). 새 보관 병종 슬롯은 `QDONE` 10(NFR-C01), `RPOP` 11(NFR-U01), `ROWC` 720~779(NFR-C06) 셋이고 `nfr_data.py:116` `_AREAS`에 넣는다(첫 구역 `(0, 10)`을 NFR-C01이 `(0, 11)`로, NFR-U01이 `(0, 12)`로). 셋 다 옛 세이브의 0에서 기존 동작과 같다.
- 차례: 지시서 1(1절)에서 이 단위는 X·CMP_MISC·BLD·RTC·SAI·DPL 뒤, 지시서 2(2절)에서는 RTC·SAI·DPL 뒤, 지시서 3(3절)에서는 X·RTC·SAI·DPL 뒤다. 절 안에서는 적힌 차례대로 한다. `지금`과 '지금은 …'으로 적은 고치기 전 상태는 앞 차례 항목이 모두 적용된 뒤를 말한다. 줄 번호는 2026-12-12의 저장소 기준이라 앞 항목이 같은 파일을 고친 뒤에는 밀리므로 줄의 내용으로 찾는다.
- `test_nfr.py`의 줄 번호: 이 단위보다 먼저 `X-T02`가 새 시험 함수 `keep(out)`을 더하고 `main`의 `points(out)` 줄(`:929`) 바로 뒤에 `keep(out)`을 넣으므로, 아래에 적은 `test_nfr.py:<줄>`은 그만큼 밀려 있다. 함수 이름과 단언 글로 찾는다. 저장소 기준 줄과 함수: `:41~55` `VM`, `:57~75` `W`, `:81~141` `reinforce`(영웅·가신 `pick`, 야전 `field`), `:143~272` `points`(`add`, 퀘스트, `battle`), `:274~396` `recruit`(한도, `rows`·`buy`), `:398~420` `SVM`, `:435~554` `entries`(메뉴 선택지, 영주 대화), `:556~561` `layout`, `:564~803` `screen`(현황·모집·설정·치트 화면), `:811~828` `hooks`, `:830~865` `data`, `:867~902` `files`, `:904~918` `reject`, `:920~940` `main`. `X-T02`의 `keep`은 지위가 바뀌는 사례에서 `len(vm.dialogs) == 1`과 창 문장에 세력 이름·지위 이름(`동지`)이 드는지를 단언한다. 이 지시서의 NFR-C13(창 흉내가 `vm.dialogs`에 계속 쌓는다)과 V039-N(문장이 `동지로 바뀌었습니다`)을 적용한 뒤에도 그 단언은 그대로 통과해야 한다.
- 문자열 칸: 101·102는 `X-C04`가 세력 이름·지위 이름에 쓴다. 이 단위가 새로 쓰는 칸은 NFR-C13의 103~115뿐이라 겹치지 않는다.
- X 지시서의 `X-C04`·`X-C06`·`X-T02`가 `nfr_logic.py`의 `nfr_add`·`nfr_quest`·`nfr_gift`·`nfr_battle`과 문구 셋을 먼저 고친다(조정 2, `FIX_COMMON.md 8절:71`). 레지스터·문자열 보존은 그쪽 한 곳에서만 하고, 이 지시서의 `nfr_logic.py` 항목은 모두 그 뒤에 적용한다. 줄 번호는 그 적용 전 기준이다.
- 통과 조건의 '단언'은 `tools/wbmerge/test_nfr.py`에 더하는 `check(...)`를 말한다. 모든 코드·화면 항목의 공통 통과 조건: `py -I -X utf8 tools/wbmerge/test_nfr.py build/er2/base22` 종료 0, 실패(`FAIL`) 0건. `ok` 줄 수는 통과 조건으로 쓰지 않는다(앞 단위와 앞 항목이 단언을 더해 수가 달라진다. 기준 빌드에서는 281줄이었다). 새 문구의 글꼴은 같은 명령이 본다(시험이 생성기를 돌리고, 생성기는 글꼴에 없는 글자가 있으면 멈춘다: `nfr_patch.py:64`).
- 시험을 끼우는 자리: 새 사례는 앞 사례가 남긴 값에 기대지 않는다. 그 사례가 읽는 값(지위 점수, 설정 변수, `nfr_off`·`nfr_free`·`nfr_cheat`, 수량 칸, 돈, 부대 자리)을 사례 머리에서 스스로 정하고, 세계(부대·세력 상태)를 바꾸는 사례는 새 `VM(out)`·`W(vm)`(화면 사례는 `SVM(out)`)를 만든다. 항목이 자리의 상태를 따로 적었으면 그것을 따른다. 해석기에 새 속성을 둘 때는 `reset()`에서 초기화한다(`test_nfr.VM`에는 `reset`이 없으므로 `def reset(self): super().reset(); …`을 새로 둔다. 공용 `test_oso.VM`은 `test_oso.py:115`의 `reset`).
- `게임 확인`의 '실행 때 더 볼 것'은 그 시나리오를 돌릴 때 함께 보라는 뜻이다. 시나리오 문서(`docs/final2/`)는 수정 세션이 고치지 않는다.

## 1. 코드

적용 순서대로 적었다. `nfr_logic.py`·`nfr_data.py`·`nfr_patch.py`·`nfr_ui.py`·`test_nfr.py`를 여러 항목이 고치므로 이 순서를 지킨다.

### NFR-X01 (하) 쓰이지 않는 이름과 겹친 본문 정리

- 묶음: 코드
- 원장·시나리오: 원장 줄 없음(쓰이지 않는 이름 정리). 시나리오 없음.
- 지금: `nfr_logic.py:4`가 `ELSE`를 가져오지만 쓰지 않는다. `nfr_data.py:97` `ROWS`는 어디서도 읽지 않는다. `nfr_ui.py:19` 문구 `camp`와 `nfr_patch.py:32` `ENTRY['camp']`가 같은 글을 따로 들고 메뉴는 뒤쪽만 쓴다(`nfr_patch.py:193`). `nfr_ui.py:111~112` `cfg_reg`는 `nfr_logic.py:12~14` `cfg`와 본문이 같다. `test_nfr.py:882`의 `getattr(P, 'HOOKED', {})`는 `nfr_patch`에 없는 이름이라 늘 빈 사전이다.
- 증거: 저장소 검색(`tools/wbmerge`에서 `ROWS`·`cfg_reg`·`HOOKED`·`ELSE`). `ROWS`는 `nfr_data.py:97` 한 곳, `HOOKED`는 `test_nfr.py:882` 한 곳, `cfg_reg`는 `nfr_ui.py:100`·`:111`·`:169` 세 곳.
- 바라는 동작: 생성 결과는 그대로이고 죽은 이름만 없어진다.
- 방법: (1) `nfr_logic.py:4`에서 `ELSE`를 뺀다. (2) `nfr_data.py:97` 줄을 지운다. (3) `nfr_patch.py:32`의 `camp='중립 국가 지위와 모집'`을 `camp=dict(UI.TEXTS)['camp']`로 바꿔 글의 출처를 하나로 한다(빠른 문자열 `qstr_nfr_camp`는 번호 때문에 남긴다). (4) `nfr_ui.py:6`의 가져오기에 `cfg`를 더하고 `:100`·`:169`의 `cfg_reg`를 `cfg`로 바꾼 뒤 `:111~112`를 지운다. (5) `test_nfr.py:882`에서 `and not getattr(P, 'HOOKED', {}).get(...)(x, b[i])` 조각을 뺀다. 예비 변수 `nfr_pad_2`·`nfr_pad_3`(`nfr_data.py:127`)은 세이브 번호라 그대로 둔다.
- 미치는 곳: 함께 고칠 곳 없음. 건드리지 말 곳: `nfr_data.py:127` `VARS`, 빠른 문자열 `camp` 줄. 같은 파일: 뒤의 모든 코드·화면 항목(이 항목을 맨 먼저).
- 통과 조건: `hasattr(nfr_data, 'ROWS')`·`hasattr(nfr_ui, 'cfg_reg')`가 거짓이고 `nfr_logic.py`·`test_nfr.py`에 `ELSE`·`HOOKED` 글자가 없다는 단언(지금은 넷 다 있음). 생성 결과가 그대로인지: 이 항목을 적용하기 바로 전과 바로 뒤에 `py -I -X utf8 tools/wbmerge/nfr_patch.py build/er2/base22 <빈 임시 폴더>`를 한 번씩 돌린 두 출력 폴더가 `diff -r`로 차이 없음(임시 폴더는 저장소 밖에 두고 끝나면 지운다).
- 게임 확인: 필요 없음.
- 세이브·번호: 바뀌는 것 없음.

### NFR-C09 (하) 부대 틀 인원 합이 설계 범위보다 낮다

- 묶음: 코드
- 원장·시나리오: NFR-L09. NFR-G17.
- 지금: `nfr_data.py:164~167` `stack_size`가 인원을 병종 수로 나눠 내림한 값을 모든 병종에 똑같이 준다. `nfr_patch.py:104~105`가 그 값으로 틀 줄을 만든다.
- 증거: `tmp_NFR\ev.py` → `ev.txt`의 `== C09`: `병종 5 x (1, 3) = 합 5~15: 10틀`, `병종 6 x (1, 2) = 합 6~12: 10틀`, `특수 병종 2 x (1, 3) = 합 2~6: 2틀`, `특수 병종 4 x (1, 1) = 합 4~4: 1틀`. 설계는 `docs/nfr/NFR_01_DESIGN.md:38`의 한 묶음 약 8~15, 특수 3~6.
- 바라는 동작: 78개 틀 모두 최대 합 15·최소 합 8(특수는 6·3). 병종이 최소 인원보다 많은 특수 틀(이단자, 4종)은 병종마다 1명 이상을 지켜 최소 합 4.
- 방법: `stack_size(kind, n)`이 병종마다의 `(최소, 최대)` 목록을 돌려주게 한다. `lo, hi = (3, 6) if kind == 'h3' else (8, 15)`, i번째 병종은 `(max(1, lo // n + (i < lo % n)), hi // n + (i < hi % n))`(나머지를 앞 병종부터 하나씩). 최소 0인 줄을 엔진이 어떻게 다루는지 확인한 적이 없어 병종마다 1 이상을 지킨다. `nfr_patch.py:104~105`는 `sz = NF.stack_size(kind, len(tr))`, `st = [f'{ti[t]} {lo} {hi} 0' for t, (lo, hi) in zip(tr, sz)] + …`로 바꾼다. 문서의 범위를 실제 값으로 낮추는 길도 있지만 설계 값이 사용자 승인 값(`NFR_01_DESIGN.md:5`)이라 코드를 맞춘다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:893~901`(틀마다 같은 값이라고 보는 단언과 `hs` 기대값). 건드리지 말 곳: 틀 이름·순서(`nfr_data.py:130~133`), `template_min`(`:157~161`, 원본 틀을 읽음). 같은 파일: NFR-C15, NFR-C11, NFR-C12(`nfr_data.py`. 이 항목 다음에).
- 통과 조건: 단언: n 1~6 모두에서 `NF.stack_size(k, n)`의 최대 합이 `k`가 `h3`이면 6, 아니면 15이고, 최소 합이 `max(3, n)`(`h3`)·8(그 밖). `NF.stack_size('h1', 6) == [(2, 3), (2, 3), (1, 3), (1, 2), (1, 2), (1, 2)]`, `NF.stack_size('h3', 2) == [(2, 3), (1, 3)]`, `NF.stack_size('h3', 4) == [(1, 2), (1, 2), (1, 1), (1, 1)]`. 출력 `party_templates.txt`의 `pt_nfr_*` 78줄에서 합이 위와 같다(지금은 합 5~15, 6~12, 2~6, 4~4인 틀이 있어 거짓).
- 게임 확인: NFR-G17(병력을 잃은 국가 영웅 부대가 며칠 뒤 채워질 때 한 번에 붙는 수가 8~15 안인지)는 긴 시간이 걸려 해석기 값으로 판정하고, 게임에서는 오류 줄이 없는지만 본다.
- 세이브·번호: 부대 틀 78개의 이름·순서 그대로, 줄의 인원 수치만 바뀐다. 이미 지도에 있는 부대는 그대로다.

### NFR-C15 (하) 상위 병종 7~12종인 세력의 영웅 보충 틀 둘이 같은 묶음이다

- 묶음: 코드
- 원장·시나리오: NFR-L07, NFR-L09. NFR-G17.
- 지금: `nfr_data.py:148~150`이 묶음 수를 `ceil(상위 수 / 6)`으로 잡는다. 상위가 7~12종이면 묶음이 2개라 `h1`과 `h1c`가 같은 조각이 되고, 영웅 보충은 셋 가운데 하나를 고르므로(`nfr_logic.py:45`) 그 묶음이 두 배로 나온다.
- 증거: `ev.txt`의 `== C15`: `robber: 상위 7종, h1 == h1c True`, `melitine: 상위 7종, h1 == h1c True`.
- 바라는 동작: 상위가 6종을 넘으면 세 묶음이 서로 다르고 합치면 상위 전부(`NFR_01_DESIGN.md:22`의 '세 묶음').
- 방법: `nfr_data.py:149`를 `n = 1 if len(t[1]) <= 6 else 3`으로 바꾼다(13종인 모험가단은 지금도 3이라 그대로, 6종 이하는 셋이 같은 한 묶음 그대로). 7종이면 3·2·2종으로 갈린다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:848~850`(묶음 검사에 '셋이 모두 같거나 모두 다르다'를 더함), `nfr_data.py:145`의 설명 글. 건드리지 말 곳: 가신 정예 틀(`:151~153`). 같은 파일: NFR-C09(먼저), NFR-C11.
- 통과 조건: 단언: 모든 세력에서 `h1`·`h1b`·`h1c`의 병종 목록이 셋 다 같거나(상위 6종 이하) 서로 겹치는 병종이 없다. 지금은 무법 기사·멜리틴에서 `h1 == h1c`라 거짓.
- 게임 확인: 필요 없음(자료 대조로 판정).
- 세이브·번호: 틀 이름·순서 그대로, 무법 기사·멜리틴의 `h1`·`h1b`·`h1c` 줄 내용만 바뀐다.

### NFR-C11 (중) 20단계가 더한 이단자 영웅 부대 틀이 보충에서 빠진다

- 묶음: 코드
- 원장·시나리오: NFR-L10, NFR-L07. NFR-G18.
- 지금: `nfr_data.py:138` `FIELD_PT`가 원본 `dfes_data.NATIONS`의 야전 틀만 읽는다. 20단계는 이단자에 새 영웅(모르테스, `trp_dpl_h_heretic_1`·`pt_dpl_h_heretic_1`)을 더한다(`dpl_data.py:10~13`, `dpl_dfes.py:25~33`). 야전 세력의 영웅은 영주로 임명되지 않으므로(`dfes_state.py:109`) `nfr_pick`의 영주 부대 조건(`nfr_logic.py:50`)도 지나지 못한다.
- 증거: `ev.txt`의 `== C11·C12`: `FIELD_PT ['pt_eyegrim', 'pt_three_seers'] | 20단계의 야전 세력 새 영웅 틀 ['pt_dpl_h_heretic_1']`, `nfr_field 본문에 pt_dpl_h_heretic_1: False`.
- 바라는 동작: 이단자가 국가일 때 모르테스의 부대도 원래 틀 최소 인원 아래로 줄면 하루 한 번 영웅 보충 틀을 받는다.
- 방법: `nfr_data.py:138`을 `FIELD_PT = [p for n in D.NATIONS if n.get('field') for _, p in n['heroes']] + [p for (k, _, _), p in zip(DD.HEROES, DD.HERO_PT) if D.NATIONS[DD.KEY[k]].get('field')]`로 바꾼다. 최소 인원은 지금처럼 입력 `party_templates.txt`에서 읽는다(`nfr_patch.py:110`. `base22`에 그 틀이 있다). `dpl_dfes.nations()`를 불러오는 길도 있지만 DFES 모듈 여럿을 끌어오므로 자료 두 목록을 직접 잇는다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:864`(틀 수 3 단언을 더함), `test_nfr.py:121~140`(3-2 야전 시험에 새 틀 사례). 문서 `docs/nfr/NFR_01_DESIGN.md:39`는 NFR-D04가 고친다. 건드리지 말 곳: `HEROES`(`:136`, 새 영웅 병종은 이미 들어 있음). 같은 파일: NFR-C09·NFR-C15(먼저), NFR-C12.
- 통과 조건: 단언 `NF.FIELD_PT == ['pt_eyegrim', 'pt_three_seers', 'pt_dpl_h_heretic_1']`. 해석기: 이단자 국가, 하루 보충 수치 1 이상, 틀이 `pt_dpl_h_heretic_1`이고 인원 1인 부대를 두고 `nfr_field` → `party_add_template`이 그 부대에 한 번(지금은 0번).
- 게임 확인: NFR-G18 실행 때 더 볼 것: 이단자 국가에서 모르테스의 부대를 치트로 줄인 뒤 하루. 못 보면 해석기 값으로 판정.
- 세이브·번호: 바뀌는 기록 없음(스크립트 본문만).

### NFR-C12 (하) 치트 `영웅 부대 부르기`가 새 영웅 부대를 못 찾고, 새로 낼 때 영구 이탈 표식과 세력 상태를 보지 않는다

- 묶음: 코드
- 원장·시나리오: NFR-L32. NFR-G03, NFR-G04.
- 지금: `nfr_logic.py:72~75` `nfr_hero_party`가 원본 `D.NATIONS`의 영웅 수만큼만 `dfes_hero_party`를 부른다. `:77~79`의 새로 내기는 첫 영웅이 포로가 아닌지(`troop_slot_ge … 8 1`, `dfes_cell`)만 보고, `:82`는 '국가가 아님'(`dfes_of_fac`이 그 세력 번호가 아님)만 본다. DFES 자신의 출현은 `unique_hero_can_spawn`(틀 슬롯 6의 영구 이탈 표식, 이미 있는 부대, `dfes_spawn_ok`의 쇠퇴·멸망)을 거치고 상태가 중립일 때만 낸다(`dfes_raid.py:29~33`).
- 증거: `ev.txt`의 `== C11·C12`: `nfr_hero_party의 dfes_hero_party 호출 수 19 (세력 13 x 영웅 3 = 39가 기대)`, `nfr_cheat_move: unique_hero_can_spawn 호출 0 | party_template_slot_eq(영구 이탈 표식) 조건 0`.
- 바라는 동작: 부르기는 새 영웅의 부대도 찾아 옮긴다. 새로 내기는 세력 상태가 중립이고 DFES 출현 조건이 맞을 때만 낸다(영구 이탈한 영웅, 쇠퇴·멸망한 세력은 `…부를 수 없습니다.`).
- 방법: (1) `nfr_data.py`에 `HEROES_OF = [list(n['heroes']) + [(t, p) for (k, _, _), t, p in zip(DD.HEROES, DD.HERO_TRP, DD.HERO_PT) if k == n['key']] for n in D.NATIONS]`를 더하고 `nfr_hero_party`가 `range(len(NF.HEROES_OF[k]))`을 돈다. (2) `:77~79` `spawn`은 세력마다 갈래를 만드므로 갈래 조건 맨 앞(`eq :l0 {k}` 바로 뒤)에 `troop_slot_eq {D.S} {D.BASE + D.W * k + D.STATE} {D.NEUTRAL}`을 둔다(DFES가 영웅을 내는 조건, `dfes_raid.py:33`). `:82`의 `'call_script dfes_of_fac :l2', '!eq reg0 :l0'`는 그대로 둔다. (3) 같은 갈래의 조건 끝에, 야전 세력이 아니면 `call_script unique_hero_can_spawn <첫 영웅> <그 틀>`, `eq reg34 1`을(`dfes_raid.py:31~32`. 이 스크립트 끝의 `dfes_spawn_ok`가 쇠퇴 이상인 세력을 막는다, `dfes_hooks.py:12~14`), 야전 세력(이단자)이면 `dfes_raid.py:29`와 같은 조건을 더한다: `troop_get_slot :l5 {D.S} {D.BASE + D.W * k + DD.KILL}`, `store_num_parties_destroyed_by_player :l6 <틀>`, `!gt :l6 :l5`, `store_num_parties_of_template :l6 <틀>`, `!gt :l6 0`(`<틀>`은 그 갈래가 내는 첫 영웅의 틀 `n["heroes"][0][1]`, `:l5`·`:l6`은 `nfr_cheat_move`에서 안 쓰는 지역 변수). 칸 주소는 세력 k의 칸 머리 `D.BASE + D.W * k`(`dfes_data.py`의 `BASE, W = 100, 64`)에 처치 기록 자리와 영웅 번호 0을 더한 값이다. 처치 기록 자리는 20단계가 16에서 56으로 옮겨 DFES를 다시 만든다(`dpl_data.py:19` `KILL = 56`, `dpl_dfes.py:48`·`:187~189`). 그래서 `D.KILL`(16)이 아니라 `DD.KILL`을 쓴다. `nfr_logic.py`는 `dpl_data`를 가져오지 않으므로(`:2~4`) `:3` 아래에 `import dpl_data as DD`를 더한다(`nfr_data.py:5`가 이미 같은 모듈을 가져오고, 23단계는 20단계 뒤에만 돈다). DFES 출현 조건을 그대로 쓰는 까닭: 이 치트의 설명이 'DFES 출현과 같은 방식'이다(`nfr_logic.py:76`의 주석).
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:768~797`(부르기·내기 사례). 해석기의 `unique_hero_can_spawn` 흉내는 `test_dfes.py:61~64`에 이미 있다. 건드리지 말 곳: `nfr_cheat_found`의 `nfr_hero_party` 호출(`:85`)은 그대로(새 영웅 부대도 건국에 쓸 수 있게 됨). 같은 파일: NFR-C11(`nfr_data.py`), NFR-C04(`nfr_logic.py:85~92`. 이 항목 다음에).
- 통과 조건: 해석기 단언 셋. (가) 싱갈 부족, 틀 `pt_dpl_h_singal_1`에 `trp_dpl_h_singal_1`이 든 부대만 지도에 두고 `nfr_hero_party` → `reg0`이 그 부대(지금 −1). (나) 무법 기사 첫 영웅 틀의 슬롯 6을 1로 두고 `영웅 부대 부르기` → 부대 수 그대로, 문구에 `부를 수 없습니다`(지금은 부대가 생김). (다) 그 세력 상태를 `D.DECLINE`으로 두고 같은 조작 → 부대 수 그대로(지금은 생김). (라) 이단자(상태 중립, 지도에 영웅 부대 없음)에서 세력 칸 `D.BASE + D.W * k + DD.KILL`의 값을 0으로 두고 해석기의 그 틀 처치 수를 1로 한 뒤 같은 조작 → 부대 수 그대로, 처치 수가 칸 값과 같으면 부대가 하나 생긴다. 해석기 쪽: (나)의 '슬롯 6을 1로'는 `vm.tslot6[(틀 번호, 6)] = 1`이다(`unique_hero_can_spawn` 흉내가 이 사전을 보고 이어서 실제 `dfes_spawn_ok`를 돌린다, `test_dfes.py:40`·`:61~64`). (라)의 처치 수는 `vm.killed`(`test_dfes.py:40`·`:85`의 `store_num_parties_destroyed_by_player` 흉내가 읽는 사전)에 넣는다. 네 사례는 서로 부대·상태를 바꾸므로 사례마다 새 `SVM(out)`·`W(vm)`로 한다.
- 게임 확인: NFR-G04 실행 때 더 볼 것: 치트로 부른 영웅 부대를 무찌른 뒤(영구 이탈) 다시 `영웅 부대 부르기` → 붉은 줄 `…부를 수 없습니다.`
- 세이브·번호: 바뀌는 기록 없음.

### NFR-C14 (하) NFR을 꺼도 `조건 없이 모집`이 켜져 있으면 병영과 모집이 듣는다

- 묶음: 코드
- 원장·시나리오: NFR-L30, NFR-L35. NFR-G21.
- 지금: `nfr_logic.py:32` `SYNC_FREE`는 치트(`nfr_cheat`)가 꺼졌을 때만 `nfr_free`를 0으로 한다. `nfr_left`는 `nfr_free`를 `nfr_can`보다 먼저 보고(`:107`), 거점 메뉴 조건은 `or:eq reg0 0`·`eq nfr_free 1`(`nfr_patch.py:196`)이다. 설정의 `켜기` 칸은 `nfr_free`를 건드리지 않는다(`nfr_ui.py:203`).
- 증거: `ev.txt`의 `== C14`: `NFR 끔 + 조건 없이 모집 켬: nfr_left(특수) = -1 (-1 무제한), nfr_can = 1 (1 꺼짐)`.
- 바라는 동작: 기능을 끄면 무료 모집도 꺼진다(치트를 끌 때와 같다). 다시 켜도 무료 모집은 꺼진 채다.
- 방법: `SYNC_FREE`를 `['try_begin', '!eq nfr_cheat 1', 'assign nfr_free 0', 'else_try_begin', '!eq nfr_off 0', 'assign nfr_free 0', 'end_try']`로 바꾸고, `nfr_ui.py:203`의 `켜기` 이벤트에 `*iff('eq :l1 0', 'assign nfr_free 0')`을 더한다. `SYNC_FREE`는 `nfr_left`·`nfr_cost`·`nfr_can` 머리에서 돌고, 메뉴 조건·현황·모집·치트 화면은 `nfr_free`를 읽기 전에 `nfr_can`을 부르므로(`nfr_patch.py:196`, `nfr_ui.py:92`·`:140`·`:220`) 한 곳만 고치면 모두 따라온다. 읽는 곳마다 `nfr_off`를 먼저 보게 하는 길은 고칠 줄이 여섯 곳이라 고르지 않았다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:716~719`(끄기 사례에 `nfr_free` 단언. 그 자리는 `:715`가 `nfr_cheat`를 1로, `:716`이 `nfr_free`를 1로 해 둔 뒤라 `:718`의 `켜기` 끄기 바로 뒤(`:719`)에 `nfr_free == 0`을 단언하면 된다. `nfr_left`·메뉴 조건 사례는 값을 머리에서 스스로 정한다). 건드리지 말 곳: `nfr_patch.py:194~197`(도시·성 메뉴 줄은 U17을 CMP_MISC 지시서가 고친다). 문서 `docs/FEATURES.md:310`은 사실이 틀리지 않는다(치트를 끄면 꺼진다는 문장 그대로). 같은 파일: 뒤의 `nfr_logic.py` 항목 모두.
- 통과 조건: 해석기 단언: `nfr_cheat` 1·`nfr_free` 1·`nfr_off` 1로 두고 `nfr_left <k> 3` → `reg0 == 0`이고 `nfr_free == 0`(지금 −1, 1). 설정 화면에서 `켜기`를 0으로 누른 뒤 `nfr_free == 0`(지금 1). 그 상태에서 `mno_nfr_castle` 조건 블록이 실패(지금 통과).
- 게임 확인: NFR-G21 실행 때 더 볼 것: `조건 없이 모집: 켬`인 채 설정의 `켜기`를 끄고 국가 거점 메뉴 → 병영 줄 없음, 현황 줄의 `모집` 버튼 없음. 끈 채 치트 화면에서 `조건 없이 모집`을 눌러도 `끔`으로 남는지.
- 세이브·번호: 바뀌는 기록 없음.

### NFR-C05 (하) 퀘스트 성공 설정이 0이어도 +1이 오른다

- 묶음: 코드
- 원장·시나리오: NFR-L15, NFR-L29. 시나리오 없음.
- 지금: `nfr_logic.py:173`이 완료율 75% 이상이면 `val_max :l5 1`로 늘 1 이상을 준다.
- 증거: `ev.txt`의 `== C05`: `퀘스트 성공 설정 0, 완료율 100 → 점수 101 (기대 100)`.
- 바라는 동작: 설정 `그 나라 영주 퀘스트 성공`이 0이면 점수가 오르지 않는다. 1 이상이면 지금처럼 최소 +1.
- 방법: `:173`의 첫 갈래를 `['ge :l1 75', *cfg('q_ok', ':l5'), 'assign :l6 :l5', 'val_mul :l5 :l1', 'val_div :l5 100', *iff('gt :l6 0', 'val_max :l5 1')]`로 바꾼다(`:l6`은 이 스크립트에서 안 쓰는 지역 변수).
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:209~225`(설정 0 사례). 같은 파일: `X-C04`·`X-C06`(X 지시서가 같은 스크립트 `nfr_quest`의 본문을 감싼다. 그 뒤에 이 항목. 이 항목이 쓰는 `:l6`은 그쪽의 `:l80`~`:l82`와 겹치지 않는다), NFR-C01·NFR-C02(같은 스크립트 둘레. 이 항목 다음에).
- 통과 조건: 해석기 단언: `nfr_d_q_ok = -10`(설정 0), 점수 100에서 `nfr_quest <q> 100` → 100(지금 101). 설정 1에서 완료율 75 → 101.
- 게임 확인: 필요 없음.
- 세이브·번호: 바뀌는 것 없음.

### NFR-C01 (상) 퀘스트 성공 점수가 대부분의 영주 퀘스트에서 오르지 않는다

- 묶음: 코드
- 원장·시나리오: NFR-L15. NFR-G16, NFR-G31.
- 지금: 성공 갈고리는 `nfr_patch.py:41`의 `finish_quest` 머리 하나다. 기준 빌드에서 퀘스트가 끝나는 길은 아래와 같고(`tmp_NFR\q7.py`·`q4.py`로 셈), `finish_quest`는 그 가운데 3곳뿐이다.
  - 끝점: 연산 `complete_quest`는 스크립트 `end_quest` 한 곳, 연산 `cancel_quest`는 스크립트 `cancel_quest` 한 곳뿐이다. 벌 없이 걷는 `cancel_quest` 스크립트 호출은 19곳(스크립트 16, 대화 1, 단순 트리거 2).
  - `finish_quest_simple <퀘스트> <완료율>`: 58곳(대화 53, 메뉴 4, 단순 트리거 1). 완료율 인자는 100이 41곳, 0~70이 16곳, 지역 변수 1곳. 머리는 `store_script_param_1 :l0`, `store_script_param_2 :l1`, `val_clamp :l1 0 101`이고 끝에서 `end_quest`를 조건 없이 부른다. **갈고리 없음.**
  - `finish_quest <퀘스트> <완료율>`: 대화 3곳(`qst_lend_surgeon`·`qst_capture_prisoners`·`qst_troublesome_bandits`). 끝에서 `end_quest`. 갈고리 있음.
  - `end_quest` 직접 호출: 94곳(스크립트 13, 대화 68, 메뉴 9, 트리거 1, 단순 트리거 3). 완료율이 없다. 영주 퀘스트 가운데 성공 표시(`succeed_quest`) 뒤 이 길로 끝나는 것: `qst_hunt_down_fugitive`(대화 `dlga_lord_hunt_down_fugitive_reward_accept`·`reward_reject`), `qst_collect_debt`(`dlga_lord_collect_debt_pay`·`no_pay`), 군 퀘스트 `qst_deliver_cattle_to_army`·`qst_scout_waypoints`(영주 대화 `lord_deliver_cattle_to_army_thank`·`lord_scout_waypoints_thank`). **갈고리 없음.**
  - 영주가 주는 퀘스트(`get_quest` 범위 0~16과 61, 동적 55·57·59·60)별 성공 길: 0 `deliver_message`·1 `deliver_message_to_enemy_lord`·2 `raise_troops`·3 `escort_lady`·4 `deal_with_bandits_at_lords_village`·5 `collect_taxes`·7 `kill_local_merchant`·8 `bring_back_runaway_serfs`·9 `follow_spy`·10 `capture_enemy_hero`·11 `lend_companion`·13 `incriminate_loyal_commander`·14 `meet_spy_in_enemy_town`·57 `retaliate_for_border_incident`·59 `cause_provocation`·60 `rescue_prisoner`·61 `destroy_bandit_lair`은 `finish_quest_simple`, 15·16은 `finish_quest`, 6·12는 `end_quest` 직접. 55 `track_down_bandits`는 의뢰인이 시장이라 `nfr_quest`의 영주 조건(`nfr_logic.py:172`)에서 걸러진다.
- 증거: `tmp_NFR\q7.py build\er2\module` → `q7.txt`: `finish_quest_simple: 합 58 (conversation 53, menus 4, simple_triggers 1)`, `finish_quest: 합 3 (conversation 3)`. `ev.txt`의 `== C01·C02 갈고리`: `finish_quest_simple: nfr 호출 []`, `end_quest: nfr 호출 []`. 퀘스트별 줄은 `q4.txt`.
- 바라는 동작: 국가의 영주가 준 퀘스트가 완료율 75% 이상으로 끝나면 +설정 x 완료율, 완료율 없이 성공 표시로 끝나면 100%로 센다. 한 번 끝날 때 한 번만 센다.
- 방법: 새 스크립트 둘과 머리 갈고리 둘을 더한다. 상태는 보관 병종 슬롯 `QDONE = 10`(방금 완료율로 센 퀘스트 번호 + 1, 0 = 없음. `nfr_data.py:109~110` 옆에 더하고 `_AREAS`의 `(0, 10)`을 `(0, 11)`로)에 둔다. `finish_*`는 같은 호출 안에서 `end_quest`로 이어지므로 슬롯 하나로 두 번 세기를 막을 수 있다.
  - 레지스터·문자열 보존은 이 항목에서 하지 않는다(조정 2, `DECISIONS.md:71`). `X-C04`·`X-C06`이 `nfr_quest` 안에서 `reg0`~`reg2`를 보관·복원하고 세력·지위 이름을 문자열 101·102로 옮기며 본문을 `eq nfr_off 0`으로 감싼다(`build\final2\g4\unit/X.md`의 `X-C04` 방법). 새 스크립트 둘은 `nfr_quest`를 바로 부르고, 스스로는 레지스터와 문자열을 쓰지 않는다(지역 변수와 슬롯 10, 조건 연산뿐).
  - `nfr_quest_fin <퀘스트> <완료율>`: `store_script_param :l0 1`, `store_script_param :l1 2`, `store_add :l2 :l0 1`, `troop_set_slot trp_nfr_store 10 :l2`, `call_script nfr_quest :l0 :l1`.
  - `nfr_quest_end <퀘스트>`: `store_script_param :l0 1`, 슬롯 10을 읽어 `:l1`에 두고 0으로 지운 뒤, `store_add :l2 :l0 1`, `try_begin`, `!eq :l1 :l2`, `check_quest_succeeded :l0`, `!check_quest_failed :l0`, `call_script nfr_quest :l0 100`, `end_try`.
  - `nfr_patch.py:41~43` `HEAD`: `finish_quest`의 넣을 줄을 `call_script nfr_quest_fin :l0 :l1`로 바꾸고, `'finish_quest_simple': (['store_script_param_1 :l0', 'store_script_param_2 :l1', 'val_clamp :l1 0 101'], ['call_script nfr_quest_fin :l0 :l1'])`, `'end_quest': (['store_script_param :l0 1'], ['call_script nfr_quest_end :l0'])`를 더한다.
  - 시험 해석기(이 항목에서 함께 넣는다. 새 스크립트가 쓰는 조건 연산 `check_quest_succeeded`·`check_quest_failed`를 해석기가 모른다): `test_nfr.VM`(`test_nfr.py:41~46`)에 `def reset(self): super().reset(); self.qmark = {}`를 두고(`qmark`: 퀘스트 번호 → `'ok'`·`'fail'`, 없으면 표시 없음), `def extra_cond(self, n, a, v)`를 새로 둔다: `n`이 `check_quest_succeeded`면 `self.qmark.get(self.ix(v(0))) == 'ok'`를, `check_quest_failed`면 `== 'fail'`을 돌려주고, 그 밖은 `super().extra_cond(n, a, v)`(`test_oso.py:160`의 자리. 모르는 조건 연산만 이리로 온다). 시험에서 표시는 `vm.qmark[q] = 'ok'`처럼 직접 넣는다(연산 `succeed_quest`·`fail_quest`는 머리 조각에 없어 흉내 내지 않는다).
  - 완료율 없는 길을 100%로 보는 까닭: 원본이 그 대화에서 보상과 관계 +를 그대로 준다(`dlga_lord_hunt_down_fugitive_reward_accept`의 `change_player_relation_with_troop … 1`). `succeed_quest` 스크립트 머리에 거는 길은 성공 표시 뒤 대화에서 완료율이 낮게 끝나는 퀘스트(세금 33%·10% 등)를 가르지 못해 고르지 않았다.
  - 알고 넘어가는 길: `dlga_lord_collect_debt_no_pay`(받은 돈을 주지 않음)도 성공 표시라 100%로 세어진다. 대화 결과에는 생성기 갈고리 수단이 없어 그대로 둔다. 성공 표시 없이 `end_quest`로 끝나는 군 퀘스트(`follow_army`·`report_to_army`·`join_siege_with_army`)와 `cancel_quest` 길은 점수 없음.
- 미치는 곳:
  - 적용 순서: `X-C04`·`X-C06`(X 초안) 먼저, 그 뒤 NFR-C01·NFR-C02. 새 갈고리는 `finish_quest_simple`·`end_quest`를 부르는 152곳으로 `nfr_quest`가 닿는 곳을 넓히므로, `nfr_quest` 안의 보존이 먼저 들어가 있어야 한다. 이 지시서의 `nfr_logic.py` 줄 번호는 `X-C04` 적용 전 기준이다.
  - 함께 고칠 곳: `nfr_logic.py:201~202` `NAMES` 끝에 새 이름 둘(`nfr_quest_fin`, `nfr_quest_end`), `test_nfr.py:816`(`HOOK_SCRIPTS`에서 저절로 늘어남)·`:822`(`finish_quest` 머리 줄 기대값을 `call_script nfr_quest_fin :l0 :l1`로), `tools/wbmerge/README.md:54`(`스크립트 18` → `스크립트 20`, 원본 훅 목록에 `finish_quest_simple`·`end_quest` 머리), `HANDOFF.md:96`(갈고리를 거는 원본 스크립트 목록에 `finish_quest_simple`·`end_quest`). 설계 문서 `NFR_01_DESIGN.md:52`는 NFR-D04.
  - 건드리지 말 곳: `docs/FEATURES.md:312`의 `확인 상태: 해석기 시험 test_nfr.py 281건 통과(build\nfr5, 2026-12-09 …)`는 날짜와 빌드가 붙은 확인 기록이다. 이 항목에서도 뒤 항목에서도 덮어쓰지 않는다(시험 건수는 뒤 항목들이 계속 늘린다. 수정 뒤의 빌드·날짜·건수는 검수 세션이 마지막에 덧붙인다).
  - X 초안과 닿는 줄: `X-C04`는 `nfr_patch.py:36~45`의 갈고리 줄을 '건드리지 말 곳'으로 적었다(`unit/X.md`의 `X-C04` 미치는 곳). 이 항목은 그 가운데 `:41`(`finish_quest` 머리에 넣는 줄)을 바꾸고 `HEAD`에 두 줄을 더한다. `:42`(`fail_quest` 머리 줄 `call_script nfr_quest :l0 -1`)는 그대로 둔다.
  - `X-T02`의 시험 `keep`(`unit/X.md`의 `X-T02` 방법)이 `nfr_quest`의 보존을 본다. 이 항목은 새 스크립트 둘의 보존 단언만 더한다(통과 조건 (다)).
  - 같은 파일: NFR-C05(먼저), NFR-C02(바로 다음), NFR-T01.
- 통과 조건(모두 `test_nfr.py`의 `hooks`에 더하는 단언이다. 사례마다 새 `VM(out)`·`W(vm)`를 만들고 점수는 `vm.set_pts(k, 100, shown=4)`로 정한다): (가) 출력 `scripts.txt`에서 `finish_quest_simple`의 넷째 연산과 `finish_quest`의 셋째 연산이 `call_script nfr_quest_fin :l0 :l1`, `end_quest`의 둘째 연산이 `call_script nfr_quest_end :l0`(지금은 앞 둘에 없거나 `nfr_quest`). 출력의 `nfr_`로 시작하는 스크립트가 20개(지금 18). (나) 해석기(성공·실패 표시를 사전으로 흉내, NFR-T01): 국가 영주가 의뢰인인 퀘스트에서 점수 100일 때 `finish_quest_simple` 머리 네 연산을 인자 `(q, 100)`으로 돌리면 110, 이어서 `end_quest` 머리 두 연산을 돌려도 110. 표시를 성공으로 두고 `end_quest` 머리만 돌리면 110(지금 100). 표시 없음이면 100. (다) `X-C04` 적용 뒤: `vm.regs[0~2] = 111, 222, 333`, `vm.strs[1], vm.strs[2]`를 아무 글로 두고 `vm.run('nfr_quest_fin', q, 100)`과 `vm.run('nfr_quest_end', q)`를 부른 앞뒤가 같다(지금은 두 스크립트가 없어 거짓). (라) `nfr_off` 1이면 점수 그대로이고 `nfr_quest_end` 뒤 슬롯 10이 0.
- 게임 확인: NFR-G31(전갈 전달처럼 `finish_quest_simple`로 끝나는 영주 퀘스트 하나를 끝내 `<나라> 지위 점수 +10` 알림과 현황 점수). 국가 영주에게서 퀘스트를 받을 수 있는 세이브가 필요하다. `X-G04`와 같은 실행에서 본다(`unit/X.md`의 `X-C04` 게임 확인).
- 세이브·번호: 스크립트 2개가 목록 끝에 더해진다(18 → 20). 보관 병종 슬롯 10을 새로 쓴다(옛 세이브 0 = 표시 없음). 원본 스크립트 `finish_quest_simple`·`end_quest`의 본문이 한 줄씩 길어진다(번호 그대로).

### NFR-C02 (중) 포기·기한 초과로 끝난 퀘스트에 실패 감점이 없다

- 묶음: 코드
- 원장·시나리오: NFR-L15. NFR-G16, NFR-G31.
- 지금: 실패 갈고리는 스크립트 `fail_quest` 머리(`nfr_patch.py:42`, 호출 37곳)뿐이다. 스크립트 `abort_quest <퀘스트> <종류>`(호출 31곳: 스크립트 13, 대화 9, 메뉴 1, 트리거 4, 단순 트리거 4)는 연산 `fail_quest`를 직접 쓰고 끝에서 `end_quest`를 부른다. 종류 0은 사정으로 끝남, 1은 포기·기한 초과, 2는 실패이고 원본은 종류가 0보다 클 때만 관계를 깎는다. 영주에게 포기하는 대화 `dlga_lord_mission_failed:lord_pretalk`와 기한 초과(단순 트리거 줄 93, 24시간)는 `abort_quest <퀘스트> 1`이다. 연산 `fail_quest`를 직접 쓰는 곳은 이 스크립트와 `fail_quest` 스크립트, 대화 2곳(`qst_wed_betrothed`·`qst_ghost_lady`, 영주 퀘스트 범위 밖)이다.
- 증거: `ev.txt`의 `== C01·C02 갈고리`: `abort_quest: nfr 호출 [] | 연산 fail_quest 1 | 끝의 end_quest 호출 1`. `q7.txt`: `abort_quest: 합 31 (scripts 13, conversation 9, menus 1, triggers 4, simple_triggers 4)`와 `단순 트리거 줄 93 … call_script abort_quest :l2 1`.
- 두 번 깎이지 않는지(원본 스크립트로 다시 확인):
  - 스크립트 `abort_quest`(연산 290개, `tmp_NFR\q5.py build\er2\module abort_quest` → `tmp_NFR\abort_dump.txt`)가 부르는 스크립트는 `change_debt_to_troop`·`get_number_of_hero_centers`·`change_player_relation_with_faction`·`diplomacy_start_war_between_kingdoms`·`change_player_honor`·`change_player_relation_with_center`·`change_player_relation_with_troop`·`objectionable_action`·`change_player_right_to_rule`·`troop_change_relation_with_troop`·`add_notification_menu`·`end_quest`뿐이다. 스크립트 `fail_quest`는 부르지 않고 연산 `fail_quest :l0`(연산 240)을 직접 쓴다. 따라서 포기 대화 → `abort_quest <퀘스트> 1`에서 `fail_quest` 머리 갈고리는 돌지 않고, 새 `abort_quest` 머리 갈고리만 한 번 돈다.
  - 스크립트 `fail_quest`(연산 6개)는 `nfr_quest` 말고 부르는 스크립트가 없다(`abort_quest`·`end_quest`를 부르지 않음).
  - `abort_quest` 끝의 `end_quest`(연산 289)에서 `nfr_quest_end`가 돌지만, 그때는 연산 240이 실패 표시를 해 둔 뒤라 `!check_quest_failed`에서 걸러진다.
  - 한 기록 줄(스크립트·대화 줄·메뉴·트리거)이 같은 퀘스트로 스크립트 `fail_quest`와 `abort_quest`를 함께 부르는 곳은 0곳, `fail_quest`와 `finish_quest`·`finish_quest_simple`을 함께 부르는 곳도 0곳이다. `fail_quest`와 `end_quest`를 함께 부르는 곳은 7곳이고(`tmp_NFR\q8.py build\er2\module` → `q8.txt` 끝 줄 `{'fail+abort': 0, 'fail+end': 7, 'fail+finish': 0, 'abort+abort': 0, 'fail+fail': 0}`) 이때 `nfr_quest_end`는 실패 표시라 아무 일도 하지 않는다.
  - 스크립트 `fail_quest`로 먼저 실패한 퀘스트(−5)가 나중에 포기 대화나 기한 초과로 `abort_quest <퀘스트> 1`에 닿는 길은 새 갈고리의 `!check_quest_failed :l0`이 막는다. 거꾸로 `abort_quest` 뒤에는 퀘스트가 끝나(`complete_quest`) 같은 퀘스트로 `fail_quest`가 다시 불리지 않는다.
- 바라는 동작: 국가의 영주가 준 퀘스트를 포기하거나 기한을 넘기면(종류 1·2) −설정 값. 사정으로 끝난 것(종류 0)과 `cancel_quest`는 점수 없음. 이미 실패 표시가 된 퀘스트를 다시 포기해도 한 번만 깎인다.
- 방법: `nfr_patch.py:41~43` `HEAD`에 `'abort_quest': (['store_script_param_1 :l0', 'store_script_param_2 :l1'], ['try_begin', 'gt :l1 0', '!check_quest_failed :l0', 'call_script nfr_quest :l0 -1', 'end_try'])`를 더한다(레지스터·문자열 보존은 `X-C04`가 `nfr_quest` 안에서 한다. 이 다섯 줄은 조건 연산과 호출뿐이라 스스로는 레지스터를 쓰지 않는다). 종류 0을 빼는 까닭: 원본이 관계를 깎는 조건(`gt :l1 0`)과 같게 한다(설계가 완료율 75% 미만을 '원본은 이때 관계를 깎는다'로 맞춘 것과 같은 기준, `NFR_01_DESIGN.md:52`). `end_quest` 머리에서 실패 표시로 가르는 길은 `fail_quest` 스크립트 머리 갈고리와 겹쳐 두 번 깎이므로 고르지 않았다(`nfr_quest_end`는 실패 표시면 아무 일도 하지 않는다).
- 미치는 곳:
  - 적용 순서: `X-C04`·`X-C06`(X 초안) 먼저, 그 뒤 NFR-C01, 그 뒤 이 항목.
  - 함께 고칠 곳: `test_nfr.py:816`·`:823` 둘레(갈고리 자리 단언), `tools/wbmerge/README.md:54`(원본 훅 목록에 `abort_quest` 머리), `HANDOFF.md:96`. `docs/FEATURES.md:305`의 `실패 −5`는 포기·기한 초과가 더해져도 틀린 줄이 아니라 그대로 둔다.
  - 건드리지 말 곳: `fail_quest` 머리 줄(`nfr_patch.py:42`. `X-C04`도 그대로 둔다, `unit/X.md`의 `X-C04` 미치는 곳).
  - 같은 파일: NFR-C01(먼저), NFR-T01.
- 통과 조건: 출력 `abort_quest`의 셋째~일곱째 연산이 위 다섯 줄(지금 없음). 해석기: 국가 영주 퀘스트, 점수 100에서 `abort_quest` 머리 일곱 연산을 `(q, 1)`로 돌리면 95(지금 100), `(q, 0)`이면 100, 실패 표시가 이미 있으면 `(q, 1)`이어도 100. 겹침: `fail_quest` 머리 두 연산을 돌리고(95) 실패 표시를 한 뒤 `abort_quest` 머리 일곱 연산 `(q, 1)`과 `end_quest` 머리 두 연산을 이어 돌려도 95. `X-C04` 적용 뒤 `abort_quest` 머리 일곱 연산 앞뒤의 `vm.regs[0~2]`·`vm.strs[1]`·`vm.strs[2]`가 같다.
- 게임 확인: NFR-G31 실행 때 더 볼 것: 국가 영주 퀘스트를 받아 영주에게 포기 대화 → `<나라> 지위 점수 -5`.
- 세이브·번호: 원본 스크립트 `abort_quest` 본문이 다섯 줄 길어진다(번호 그대로). 새 기록 없음.

### NFR-C03 (중) 전투 점수의 적을 전쟁 중인 국가·왕국으로 좁힌다 (U3)

- 묶음: 코드
- 원장·시나리오: NFR-L16. NFR-G15.
- 지금: `nfr_logic.py:182`가 적 부대 세력과 그 나라의 관계가 음수이기만 하면 승리·패배 점수를 준다. 산적·탈영병·기사단 세력도 든다.
- 증거: `ev.txt`의 `== C03`: `산적 세력(fac_outlaws, 관계 -10, 전쟁 상태 아님) 부대를 이김 → 싱갈 104 모험가단 104 (기대: 둘 다 100)`. 전쟁 중인 왕국 상대는 게임에서 +4가 맞게 나왔다(`build\final2\logs\G2_obs.md` 569행, 00:13).
- 바라는 동작: 적 부대의 세력이 왕국(`fac_player_supporters_faction`~`fac_kingdoms_end`)이거나 DFES 국가(세력 슬롯 300 = 1)이고 그 나라와 관계가 음수일 때만 +·−2. 그 나라 자신의 부대를 친 −30은 그대로.
- 방법: `nfr_logic.py:4`의 가져오기에 `realm`을 더하고(`dfes_dsl.py:81~83`), `:179`의 `store_faction_of_party :l5 g_enemy_party` 바로 뒤에 `*realm(':l5', ':l12')`를 둔 다음 `:182` 갈래 머리를 `['eq :l12 1', 'store_relation :l10 :l5 :l8', '!ge :l10 0', …]`로 바꾼다(`:l12`는 이 스크립트에서 안 쓰는 지역 변수). 외교 상태 스크립트로 판정하는 길도 있지만 DFES가 왕국·국가를 가르는 기존 도구가 있어 그것을 쓴다. 설정 이름표 `nfr_data.py:122`의 `그 나라의 적에게 이김 (최대)`를 `그 나라와 전쟁 중인 나라에 이김 (최대)`로 바꾼다(글자 폭 어림 285, 설정 줄 x 124에서 시작해 숫자 상자 x 600 앞).
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:227~250`(`:246`의 '전쟁 중이 아닌 상대'는 관계 값만 보는 사례라 산적·국가 아닌 중립 세력·다른 DFES 국가 사례를 더함), `docs/FEATURES.md:305`의 `그 나라의 적을 이김`(→ `그 나라와 전쟁 중인 왕국·국가의 부대를 이김`). 설계 문서 `NFR_01_DESIGN.md:54`는 NFR-D04. 건드리지 말 곳: `:181`의 −30 갈래. 같은 파일: NFR-C10(같은 스크립트. 이 항목 다음에).
- 통과 조건: 해석기 단언: 적 세력 `fac_outlaws`·관계 −10에서 `nfr_battle 1` → 점수 그대로(지금 +4). 적 세력이 국가가 아닌 `fac_jatu`(슬롯 300 = 0)·관계 −10 → 그대로. `fac_kingdom_1`·관계 −10 → +4, 다른 DFES 국가·관계 −10 → +4, `fac_kingdom_1`·관계 5 → 그대로.
- 게임 확인: NFR-G15: 국가와 관계 20 이상인 채 산적 부대를 이김 → 점수 알림 없음. 그 나라와 전쟁 중인 왕국 부대를 이김 → `지위 점수 +n`.
- 세이브·번호: 바뀌는 것 없음(빠른 문자열 `opt_win`의 내용만 바뀜).

### NFR-C10 (하) 같은 시각에 같은 부대와 다시 싸운 결과가 점수에 빠진다

- 묶음: 코드
- 원장·시나리오: NFR-L16. NFR-G15.
- 지금: `nfr_logic.py:176~178`이 (게임 시각, 적 부대 번호)가 기록과 같으면 아무 일도 하지 않는다. 물러났다가 같은 시각에 다시 붙어 결과가 달라져도 빠진다.
- 증거: `ev.txt`의 `== C10`: `같은 시각·같은 적 부대: 짐 → 98 , 이어서 이김 → 98 (기대: 두 번째도 반영 = 102)`.
- 바라는 동작: 메뉴가 여러 번 그려져 같은 결과가 되풀이되는 것만 막고, 같은 시각이라도 승패가 다른 결과는 센다.
- 방법: 기록 값에 승패를 넣는다. `:176`의 `store_current_hours :l1` 뒤에 `val_mul :l1 2`, `val_add :l1 :l0`을 더한다(슬롯 `BT_HOUR`에 시각 x 2 + 승패가 들어간다. 새 슬롯 없음). 만남이 끝날 때 기록을 지우는 길은 갈고리 자리가 하나 더 필요해 고르지 않았다. `g_enemy_party`가 음수면 적 세력을 알 수 없으므로 지금처럼 아무 일도 하지 않는다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:243~244`(같은 결과 되풀이는 0, 다른 결과는 반영), `nfr_data.py:109`의 주석(전투 기록의 뜻). 같은 파일: NFR-C03(먼저).
- 통과 조건: 해석기 단언: 같은 시각·같은 적 부대로 `nfr_battle 0` 뒤 `nfr_battle 1` → 98, 102(지금 98, 98). `nfr_battle 1`을 두 번 → 두 번째는 그대로.
- 게임 확인: 필요 없음(해석기 값으로 판정).
- 세이브·번호: 슬롯 5(`BT_HOUR`)의 뜻이 시각에서 시각 x 2 + 승패로 바뀐다. 옛 세이브의 값(시각)은 새 값과 같아질 수 없어(지금 시각의 두 배 이상과 견줌) 첫 전투가 그대로 세어진다.

### NFR-C13 (하) 지위 알림 창이 한 프레임에 둘 이상이면 모두 마지막 문장으로 뜬다

- 묶음: 코드
- 원장·시나리오: NFR-L14. NFR-G14, NFR-S21.
- 지금: `nfr_logic.py:168~169`가 나라마다 같은 문자열 100에 문장을 넣고 `dialog_box qstr_nfr_box qstr_nfr_title`을 부른다(`qstr_nfr_box`는 `{s100}`, `:197`). 엔진은 창을 그릴 때 문장을 채운다(`docs/TROUBLESHOOTING.md:357`). 전투 한 번에 여러 나라 점수가 움직인다(`:180~184`).
- 증거: `ev.txt`의 `== C13`: `한 프레임에 두 나라 지위 변화 → 창 2 개, 그릴 때의 s100 = fac_adventurers에서 당신의 지위가 동지(으)로 바뀌었습니다. (지위 점수 35)`(먼저 부른 싱갈 부족 문장은 덮임).
- 바라는 동작: 나라마다 제 문장이 든 창이 뜬다.
- 방법: 나라 k의 창은 문자열 103 + k(103~115)를 쓴다. 101·102는 `X-C04`가 세력 이름·지위 이름에 쓰므로 비켜 둔다(조정 2, `unit/X.md`의 `X-C04` 방법 1). 새 문구 `box0`~`box12`(내용 `{s103}`~`{s115}`)를 `nfr_logic.TEXTS2`에 더하고, `:169`의 `str_store_string {BOX} qstr_nfr_rank_new`, `dialog_box qstr_nfr_box qstr_nfr_title`을 `*[x for k in range(NF.N) for x in iff(f'eq :l0 {k}', f'str_store_string {103 + k} qstr_nfr_rank_new', f'dialog_box qstr_nfr_box{k} qstr_nfr_title')]`로 바꾼다. 한 프레임인지 가려 한 문장으로 잇는 길은 프레임을 알 수단이 없어 고르지 않았다. 문구 `box`(`{s100}`)는 지우지 않는다.
- 미치는 곳: 적용 순서: `X-C04`(같은 `nfr_add`의 `:163`·`:168`·`:169`와 문구 `rank_new`를 고친다) 먼저, 그 뒤 이 항목. 함께 고칠 곳(시험 해석기): `test_dpl.py:60~64`의 `dialog_box` 흉내는 창 문구가 `{s100}`이어야 한다고 단언하므로 새 문구에서 실패한다. `test_nfr.VM.extra`(`test_nfr.py:42~46`) 맨 앞에 갈래를 더한다: `n == 'dialog_box'`이고 창 문구의 원문 `raw`(`self.qtext[a[0] & TP.IDX_MASK]`, `a[0] >> TP.TAG_SHIFT == 22`일 때)가 `{s103}`~`{s115}` 가운데 하나면 `self.dialogs.append(self.text(a[0]))`, `self.boxraw.append(raw)`, 문장에 링크 표식(`\b(faction|troop|party)\d`)이 없다는 `check`를 하고 `True`를 돌려준다. 그 밖의 `dialog_box`(외교 창의 `{s100}`)는 지금처럼 `super().extra`로 넘긴다. 새 속성 `self.boxraw = []`는 NFR-C01이 만든 `test_nfr.VM.reset`에 더하고, `test_nfr.py` 머리에 `import re`를 더한다(`test_dpl.py`는 고치지 않는다). 해석기는 창 문장을 부를 때 채우므로(`test_dpl.py:61`) 엔진의 '그릴 때 채움'은 `vm.strs`에 남은 값으로 본다(통과 조건). `X-T02`의 지위 변경 사례(`unit/X.md`의 `X-T02` 방법)는 창 문장에 세력·지위 이름이 드는지만 보므로 그대로 통과해야 한다. 건드리지 말 곳: 외교 창(`dpl_treaty.py`, 문자열 100). 같은 파일: `nfr_logic.py`의 다른 항목.
- 통과 조건: 해석기 단언: 두 나라를 지위 1에서 2로 올리는 `nfr_add`를 이어 부른 뒤 문자열 103 + k1과 103 + k2에 각 나라 이름이 든 다른 문장이 남아 있고, `vm.boxraw[-2:]`가 `['{s<103 + k1>}', '{s<103 + k2>}']`다(지금은 둘 다 `{s100}`이고 문자열 100에 뒤 문장만 남음). 사례는 새 `VM(out)`·`W(vm)`에서 두 나라를 국가로 만들고 `vm.set_pts(k, 29, shown=1)` 뒤 `vm.run('nfr_add', k, 1, 1)`을 나라마다 부른다.
- 게임 확인: 문자열 칸 103~115는 게임에서 처음 쓰는 번호다(게임에서 확인된 것은 100까지: `docs/TROUBLESHOOTING.md:357`. 101·102는 `X-G04`가 본다). 아래 차례로 판정한다.
  1. 칸 번호 확인(NFR-G14 실행 때): NFR-G14의 준비대로 나라 하나의 지위 점수를 문턱 바로 아래로 맞추고(치트 화면의 점수 버튼은 창을 띄우지 않는다: `nfr_logic.py:93~94` `nfr_cheat_pts`는 알림 없이 바꾸고 알린 지위도 맞춘다) 선물·기부·전투 같은 점수원으로 문턱을 넘긴다. 창 `중립 국가 지위`의 글이 `<나라>에서 당신의 지위가 <지위 이름>… (지위 점수 n)` 꼴로 다 보이면 통과. 창은 뜨는데 글이 비었거나 `{s103}` 같은 글자가 그대로 보이면 실패다(엔진이 그 칸을 받지 않는 것). 실패하면 수정 세션은 이 항목을 다른 번호로 고쳐 보지 말고 멈추고 보고한다.
  2. 볼 나라: 칸은 103 + 세력 번호다(번호는 `nfr_data.KEYS` 차례: 0 싱갈 부족, 1 모험가단, 2 무법 기사, 3 농민 반란군, 4 안개산 부족, 5 뱀 교단, 6 자투, 7 메텐하임 변절자, 8 베카비아 왕국, 9 바클레이 제국, 10 멜리틴 제국, 11 이단심문단, 12 이단자들). 그 실행에서 국가로 만들 수 있는 나라 가운데 번호가 가장 큰 것 하나와 다른 나라 하나를 본다(13칸을 다 보지는 못한다). 본 칸 번호를 기록에 적는다.
  3. 창 둘: 지위 문턱 바로 아래인 나라 둘과 관계 20 이상인 채 두 나라가 함께 전쟁 중인 나라의 부대를 이김 → 창 둘이 각 나라 이름으로 뜨는지. 창이 하나만 뜨면 그대로 기록한다(엔진이 한 프레임의 창을 쌓는지는 확인된 적 없음. 이때 뜬 창의 글이 그 나라 것이면 이 항목은 통과로 본다).
- 세이브·번호: 빠른 문자열 13개가 목록 끝에 더해진다.

### NFR-C08 (하) 하루 보충을 0으로 둔 세력에서도 야전 영웅 부대가 보충된다

- 묶음: 코드
- 원장·시나리오: NFR-L10. NFR-G27.
- 지금: `dfes_mend` 본문은 그 세력의 하루 보충 수치가 0보다 클 때만 돈다(`dfes_power.py:60~61`). NFR 갈고리는 그 조건 블록 밖인 스크립트 끝에 붙고(`nfr_patch.py:37`·`:145~146`) `nfr_field`(`nfr_logic.py:56~61`)는 그 수치를 보지 않는다.
- 증거: `ev.txt`의 `== C08`: `이단자 하루 보충 수치 0에서 dfes_mend → 야전 부대에 붙은 틀 [('party_add_template', 'pt_nfr_heretic_h1')] (기대: 없음)`.
- 바라는 동작: 그 세력의 DFES 하루 보충 수치가 0이면 야전 영웅 부대도 보충하지 않는다.
- 방법: `nfr_logic.py:57`의 `'eq reg0 :l0'` 뒤에 `store_mul :l91 :l0 {D.W}`, `val_add :l91 {D.BASE + D.HEAL}`, `troop_get_slot :l5 {D.S} :l91`, `gt :l5 0`을 더한다. 갈고리를 `dfes_mend`의 조건 블록 안으로 옮기는 길은 20단계도 고치는 스크립트의 가운데를 건드려야 해 고르지 않았다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:121~140`(3-2 야전 시험 세계에서 하루 보충 칸을 1로 두고, 0 사례를 더함). 건드리지 말 곳: `nfr_patch.py:37`의 갈고리 줄. 같은 파일: NFR-C11.
- 통과 조건: 해석기 단언: 이단자 국가, DFES 세력 칸 `HEAL` 0, 틀 `pt_eyegrim`·인원 1인 부대에서 `dfes_mend <k>` → `party_add_template` 0번(지금 1번). `HEAL` 1이면 1번.
- 게임 확인: NFR-G27(이단자 국가의 하루 보충을 0으로 두고 야전 영웅 부대를 줄인 뒤 하루). 이단자 국가를 만들 수단이 치트뿐이라 못 보면 해석기 값으로 판정.
- 세이브·번호: 바뀌는 것 없음.

### NFR-C06 (하) 한 명도 모집하지 못했는데 `…일부만 모집합니다.`가 나오고 수량 칸이 바뀐다

- 묶음: 코드
- 원장·시나리오: NFR-L22. NFR-G08, NFR-G06.
- 지금: `nfr_logic.py:119~135` `nfr_buy`가 줄마다 한도·자리로 줄인 수를 수량 칸에 바로 쓰고(`:124`), 줄인 줄이 하나라도 있으면 `cut` 문구를 먼저 낸 뒤(`:126`) 합이 0이면 `none`(`:128`), 돈이 모자라면 `nogold`(`:129`)를 낸다.
- 증거: `ev.txt`의 `== C06`: `자리 0·수량 5 → 모집 0 문구 ['부대 자리나 이번 주 한도가 모자라 일부만 모집합니다.', '모집할 병력을 고르십시오.'] 수량 칸 0`, `돈 1·수량 99 → 모집 0 문구 ['…일부만 모집합니다.', '돈이 모자랍니다. (3390 디나르 필요)'] 수량 칸 30`. 게임 관찰: `G2_obs.md` 440~442행(21:24), 캡처 `build\final2\shots\G2\NFR-G08_T3_no_room.png`.
- 바라는 동작: 문구는 갈래마다 하나다. 고른 것이 없으면 `모집할 병력을 고르십시오.`, 골랐는데 자리가 0이면 `부대에 남은 자리가 없어 모집하지 못했습니다.`, 자리는 있는데 한도가 0이면 `이번 주 한도가 남지 않아 모집하지 못했습니다.`, 돈이 모자라면 `돈이 모자랍니다. (n 디나르 필요)`만 낸다. 한 명도 모집하지 못한 갈래에서는 수량 칸을 바꾸지 않는다. `…일부만 모집합니다.`는 실제로 모집했고 줄어든 줄이 있을 때만 `n명을 모집했습니다.` 앞에 낸다.
- 방법: 줄인 수를 수량 칸이 아니라 새 임시 구역 `ROWC = 720`(60칸, `nfr_data.py:112~116`에 더하고 `_AREAS`에 `(ROWC, ROWC + 60)`)에 쓴다. `nfr_buy`(`nfr_logic.py:119~135`)를 아래처럼 고친다. 지역 변수 `:l17`·`:l18`·`:l22`는 이 스크립트에서 안 쓴다(쓰는 것은 `:l0`~`:l16`과 `:l90`).
  1. `:120`의 `val_max :l3 0` 뒤에 `assign :l17 :l3`(처음 자리 수), `assign :l18 0`(고른 줄이 있었는지).
  2. 첫 순환(`:121~125`): 순환 몸통의 **맨 앞**, 곧 `gt :l11 0`보다 앞에 `store_add :l22 :l1 {NF.ROWC}`, `troop_set_slot {S} :l22 0`을 둔다. 순환 안의 `gt :l11 0`은 고르지 않은 줄에서 그 줄의 나머지를 건너뛰므로, 앞에서 비우지 않으면 지난 호출(돈 부족으로 끝난 모집 등)이 남긴 값이 남아 고르지 않은 병종까지 모집된다. `gt :l11 0` 바로 뒤에 `assign :l18 1`. `:124`의 `troop_set_slot {S} :l10 :l11`을 `troop_set_slot {S} :l22 :l11`로 바꾼다(이 순환은 수량 칸 `ROWN`을 읽기만 한다).
  3. `:126`의 `cut` 줄을 지운다.
  4. `:128~134`의 갈래를 넷으로 한다: `['eq :l5 0', 'eq :l18 0', none]`, `['eq :l5 0', *tri(['eq :l17 0', none_room], [none_week])]`, `['gt :l4 :l7', 'assign reg1 :l4', nogold]`, 모집 갈래. 앞의 세 갈래는 수량 칸을 건드리지 않는다.
  5. 모집 갈래의 순환 몸통: `store_add :l10 :l1 {NF.ROWN}`, `troop_set_slot {S} :l10 0`(모든 줄의 수량 칸을 비운다. `gt`보다 **앞**에 둔다: 자리·한도로 0명이 된 줄도 지금처럼 비워져야 한다), `store_add :l22 :l1 {NF.ROWC}`, `troop_get_slot :l11 {S} :l22`, `gt :l11 0`, 그 뒤는 지금 그대로(`ROWT`에서 병종 읽기, `party_add_members p_main_party :l15 :l11`, 주간 수 더하기). `:131`에 있던 `troop_set_slot {S} :l10 0`은 앞으로 옮겼으므로 뺀다. 순환 뒤는 `*iff('eq :l6 1', cut)`, 돈 빼기, `reg1`·`reg2`, `bought`, `assign :l9 :l5` 차례다(`cut`은 `bought` 바로 앞).
  6. 새 문구 `none_room`(`부대에 남은 자리가 없어 모집하지 못했습니다.`)·`none_week`(`이번 주 한도가 남지 않아 모집하지 못했습니다.`)는 `nfr_logic.TEXTS2`.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:363~391`(`:369`·`:375`의 `일부` 단언은 그대로 통과해야 하고, 자리 0·돈 부족 사례를 더함), `docs/FEATURES.md:307`의 `돈·부대 자리가 모자라면 알림`은 사실이 틀리지 않아 그대로. 건드리지 말 곳: `nfr_ui.py:139`(새로 열 때 수량 비움). 같은 파일: R2-B21(같은 스크립트의 모집 갈래. 이 항목 바로 다음에).
- 통과 조건: 해석기 단언: 자리 0·수량 5 → 문구가 `['부대에 남은 자리가 없어 모집하지 못했습니다.']` 한 줄, 수량 칸 5(지금 두 줄, 0). 돈 1·수량 99·한도 30 → 문구 `돈이 모자랍니다.…` 한 줄, 수량 칸 99(지금 두 줄, 30). 자리 2·수량 5 → `…일부만 모집합니다.`와 `2명을 모집했습니다.…` 두 줄(지금과 같음). 남은 값: 돈 1에서 첫째 줄에 수량 5를 넣어 `nfr_buy`(돈 부족) → 첫째 줄 수량을 0으로, 둘째 줄을 2로 바꾸고 돈을 넉넉히 준 뒤 `nfr_buy` → 돌려준 수 2이고 본대에 첫째 줄 병종이 없다(2번 단계를 빼면 5명이 더 들어와 거짓). 자리 2에서 두 줄에 5씩 → 모집 뒤 두 줄의 수량 칸이 모두 0(둘째 줄은 0명으로 줄었어도 비워짐). 사례마다 `vm.free[본대]`·`vm.gold`·수량 칸·주간 수 칸을 머리에서 정한다(`test_nfr.py:363~391`의 사례가 쓰는 방식).
- 게임 확인: NFR-G08: 부대 자리 0에서 수량을 넣고 `모집` → 붉은 줄 하나. NFR-G06: 돈이 모자랄 때 → 붉은 줄 하나, 칸 값 그대로.
- 세이브·번호: 보관 병종 슬롯 720~779를 임시 값으로 쓴다(첫 순환이 줄마다 먼저 0으로 비우고 쓴 뒤에만 읽는다). 빠른 문자열 2개가 목록 끝에.

### R2-B21 (중) 모집이 실제로 들어온 수를 읽지 않고 요청 수로 돈과 주간 수를 뺀다

- 묶음: 코드
- 원장·시나리오: NFR-L22. NFR-G30.
- 지금: `nfr_logic.py:131`이 `party_add_members p_main_party :l15 :l11` 뒤 `reg0`을 읽지 않고, `:133`이 주간 수에 `:l11`을, `:134`가 돈에서 미리 셈한 `:l4`를 뺀다. 엔진은 실제로 더한 수를 `reg0`으로 돌려준다(`tools/wbmerge/third_party/wreck/header_operations.py:699~700`).
- 증거: `ev.txt`의 `== B21`: `nfr_buy: ['party_add_members p_main_party :l15 :l11'] 뒤 세 연산 ['troop_set_slot trp_nfr_store :l10 0', 'try_begin', 'eq nfr_free 0']`(`reg0`을 읽는 연산 없음). 엔진이 병종 묶음이 가득 찼을 때 덜 넣는지는 저장소에서 확인되지 않았다(`build\final2\g2r2\verdict_B.md:75`).
- 바라는 동작: 들어온 수만큼만 주간 수와 돈이 빠지고 알림도 그 수를 적는다. 한 명도 들어오지 않았으면 실패 알림 한 줄만 나오고 돈·주간 수·수량 칸은 그대로다(NFR-C06의 '한 명도 모집하지 못한 갈래'와 같게).
- 방법: NFR-C06이 고친 모집 갈래를 아래처럼 바꾼다(`:l19`~`:l21`은 이 스크립트에서 안 쓰는 지역 변수).
  1. 모집 순환 앞에 `assign :l20 0`(실제 든 돈), `assign :l21 0`(실제 들어온 수).
  2. 순환 몸통: NFR-C06이 머리에 둔 수량 칸 비우기(`store_add :l10 :l1 {NF.ROWN}`, `troop_set_slot {S} :l10 0`)를 뺀다(4번으로 옮김). `party_add_members p_main_party :l15 :l11` **바로 뒤**에 `assign :l19 reg0`(다음 줄의 `nfr_cost`가 `reg0`을 덮기 전에), 이어서 `call_script nfr_cost :l15`, `store_mul :l16 reg0 :l19`, `val_add :l20 :l16`, `val_add :l21 :l19`, `*iff('!eq :l19 :l11', 'assign :l6 1')`. 주간 수 더하기(`:133`)의 `val_add :l14 :l11`을 `val_add :l14 :l19`로.
  3. 순환 뒤를 두 갈래로 한다: `tri(['gt :l21 0', …들어온 갈래…], [f'display_message qstr_nfr_none_room {BAD}'])`. 한 명도 들어오지 않았으면(`:l21` 0) `…일부만 모집합니다.`와 `0명을 모집했습니다.`를 내지 않고 NFR-C06의 `none_room`(`부대에 남은 자리가 없어 모집하지 못했습니다.`) 한 줄만 낸다. 돈·주간 수·수량 칸은 그대로다(새 문구 없음).
  4. 들어온 갈래: 모든 줄의 수량 칸을 비우는 순환(`*rows(f'store_add :l10 :l1 {NF.ROWN}', f'troop_set_slot {S} :l10 0')`), `*iff('eq :l6 1', cut)`, `*iff('gt :l20 0', 'troop_remove_gold trp_player :l20')`, `assign reg1 :l21`, `assign reg2 :l20`, `bought`, `assign :l9 :l21`.
  5. 돈이 되는지의 판정(`gt :l4 :l7`)은 요청 합 그대로 둔다.
- 미치는 곳: 함께 고칠 곳: 해석기의 `party_add_members`(`tools/wbmerge/test_oso.py:472~474`)가 `reg0`을 쓰지 않으므로 엔진처럼 실제 더한 수를 `reg0`에 넣게 하고, 시험이 덜 넣는 경우를 만들 수 있게 `self.add_cap`(부대 → 한 번에 받는 최대 수, 없으면 제한 없음)을 본다: 그 갈래에서 `k = min(v(2), self.add_cap.get(pt, v(2)))`를 구해 지금의 `v(2)` 세 곳(병종 수·`companions`·`free`)을 `k`로 바꾸고 끝에 `self.regs[0] = k`를 둔다. `self.add_cap = {}`는 `test_oso.VM.reset`(`test_oso.py:115~`)에서 초기화한다. 이 파일은 다른 단위 시험이 함께 쓰는 해석기다: 이 변경으로 다른 시험이 실패하면 그 스크립트가 `party_add_members` 뒤 `reg0`을 믿는다는 뜻이므로 고치지 말고 보고한다. `test_nfr.py:363~391`에 사례를 더한다. 같은 파일: NFR-C06(먼저).
- 통과 조건: 해석기 단언: `add_cap`으로 본대가 2명만 받게 하고 상위 병종 5명(자리·한도·돈 넉넉) 모집 → 돌려준 수 2, 돈은 1명 값 x 2만 줄고, 그 등급 주간 수 +2, 알림 `2명을 모집했습니다.…`(지금은 5명 값·+5). `add_cap`으로 본대가 0명만 받게 하고 같은 모집 → 돌려준 수 0, 돈과 주간 수 그대로, 문구는 `부대에 남은 자리가 없어 모집하지 못했습니다.` 한 줄(`일부만`·`0명을` 없음), 그 줄의 수량 칸 5 그대로. 사례 끝에서 `vm.add_cap.clear()`.
- 게임 확인: NFR-G30(본대의 병종 묶음을 가득 채운 뒤 새 병종 모집). 묶음을 가득 채울 수단이 없어 수정 전에도 못 봤다(`G2_obs.md` 471행). 못 보면 해석기 값으로 판정하고 엔진 동작은 미확인으로 남긴다.
- 세이브·번호: 바뀌는 것 없음.

### NFR-C04 (중) 치트 `즉시 건국`이 플레이어 거점도 넘기고, 실패 문구가 까닭과 다르다 (V058을 합침)

- 묶음: 코드
- 원장·시나리오: NFR-L33. NFR-G04, NFR-G03.
- 지금: `nfr_logic.py:88`의 거점 조건은 '그 세력 것이 아님'(`!eq :l6 :l1`)뿐이다. 고를 거점이 없으면 `:90`의 `ge :l3 0`에서 갈래가 조용히 끝난다. 영웅 부대가 지도에 없으면 부르기용 문구 `c_nohero`를 쓴다(`:86`, `nfr_ui.py:42`).
- 증거: `ev.txt`의 `== C04`: `플레이어 세력 거점(c0) 곁에서 즉시 건국 → 넘긴 거점 [(40, 35)] c0 = 40`, `고를 거점이 하나도 없을 때 문구 [] (기대: 한 줄)`, `영웅 부대가 지도에 없을 때 문구 ['이 나라의 영웅 부대를 부를 수 없습니다. (영웅이 포로이거나 부대 없이 머묾)']`. 게임 관찰: `G2_obs.md` 205행(14:56)·286행(16:17), 캡처 `X_T2_found_nation_fail_message.png`.
- 바라는 동작: 플레이어 세력(`fac_player_supporters_faction`)과 플레이어가 속한 왕국(`players_kingdom`)의 거점은 고르지 않는다. 실패 문구는 갈래마다 다르다: 영웅 부대가 지도에 없음 `이 나라의 영웅 부대가 지도에 없습니다. 먼저 영웅 부대 부르기를 누르십시오.`, 고를 거점 없음 `차지할 수 있는 도시나 성이 없습니다.`, DFES가 받지 않음은 지금 문구 `c_fail`.
- 방법: `:88`의 순환 조건에 `!eq :l6 fac_player_supporters_faction`, `!eq :l6 players_kingdom`을 더한다. `:86`의 `c_nohero`를 새 문구 `c_f_nohero`로 바꾼다. `:87~92`의 셋째 갈래를 둘로 나눈다: `[거점 고르기…, '!ge :l3 0', display c_f_nocenter]`, `['call_script dfes_capture :l2 :l3', …지금의 안쪽 갈래]`(셋째가 `!ge :l3 0`에서 실패하면 고른 `:l3`을 든 채 넷째로 간다). 새 문구 둘은 `nfr_ui.TEXTS2`. 대상 거점 이름을 보이는 확인 단계를 두는 길은 화면 상태가 하나 더 필요하고 치트 화면에서 플레이어 것을 넘길 일이 없어 고르지 않았다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:785~797`(즉시 건국 사례. `:774`·`:797`의 `부를 수 없습니다`는 부르기 문구라 그대로), `docs/TROUBLESHOOTING.md:374`(사실 그대로라 고치지 않음). 건드리지 말 곳: `dfes_hooks.py:9~10`(`dfes_capture`). 같은 파일: NFR-C12(먼저).
- 통과 조건: 해석기 단언: 가장 가까운 거점이 `fac_player_supporters_faction` 것이면 그 거점은 넘어가지 않고 그다음 가까운 거점이 넘어간다(지금은 플레이어 거점이 넘어감). `players_kingdom`의 거점도 같다. 모든 도시·성이 그 세력·플레이어 것이면 문구 `차지할 수 있는 도시나 성이 없습니다.` 한 줄(지금 0줄). 영웅 부대가 없으면 문구에 `지도에 없습니다`(지금 `부를 수 없습니다`).
- 게임 확인: NFR-G04: 플레이어 거점 곁에서 `즉시 건국` → 플레이어 거점은 그대로이고 다른 거점이 넘어감. NFR-G03: 영웅 부대를 부르지 않고 `즉시 건국` → 새 문구. 저장하지 않는다(건국은 세이브에 남는다).
- 세이브·번호: 빠른 문자열 2개가 목록 끝에.

### NFR-C07 (하) 영웅 보충의 상위·최상위 비율 합이 100을 넘어도 받는다

- 묶음: 코드
- 원장·시나리오: NFR-L07, NFR-L29. NFR-G02.
- 지금: `nfr_ui.py:205`가 두 값을 각각 0~100으로만 자른다. `nfr_logic.py:44~46`은 난수가 상위 미만이면 상위, 상위 + 최상위 미만이면 최상위, 나머지는 특수라 합이 100을 넘으면 특수가 0이 된다. 안내(`nfr_ui.py:35` `set_note`)는 '나머지'만 적는다.
- 증거: `ev.txt`의 `== C07`: `상위 80 + 최상위 80(합 160) → 난수별 틀 {0: 'pt_nfr_singal_h1', 79: 'pt_nfr_singal_h1c', 80: 'pt_nfr_singal_h2', 99: 'pt_nfr_singal_h2'}`.
- 바라는 동작: 최상위 비율은 100 − 상위 비율을 넘지 못한다. 넘는 값을 넣으면 그만큼으로 줄어 상자에 보인다.
- 방법: 맞추는 연산 `norm`을 한 번 정의한다: `*cfg('h1', ':l2')`, `*cfg('h2', ':l3')`, `assign :l4 :l3`, `store_sub :l5 100 :l2`, `val_min :l3 :l5`, `store_sub nfr_d_h2 :l3 {NF.DEF['h2']}`. (1) 설정 화면을 불러올 때 상자를 그리기 전에 `norm`(옛 세이브의 넘는 값도 화면을 열면 맞춰짐). (2) `:205`의 `h1`·`h2` 상자 이벤트에서 값을 넣은 뒤 `norm`, `:l3`이 `:l4`와 다르면 `start_presentation prsnt_nfr_settings`(줄어든 값을 상자에 보이려고. 줄지 않았으면 다시 열지 않는다). 안내 문구 `set_note`의 내용을 `영웅 보충의 특수 비율은 100에서 상위와 최상위 비율을 뺀 나머지입니다. 상위와 최상위의 합은 100을 넘지 못합니다.`로 바꾼다(글자 폭 어림 787, x 124~911).
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:698~727`(설정 사례). 건드리지 말 곳: `nfr_logic.py:44~46`. 같은 파일: 화면 묶음의 `nfr_ui.py` 항목(NFR-U01·NFR-U02가 같은 설정 화면).
- 통과 조건: 해석기 단언: 설정 화면에서 상위 상자에 80, 최상위 상자에 80을 차례로 넣으면 `nfr_d_h2 + 35 == 20`(지금 80)이고 화면이 다시 열린다. 최상위 80을 먼저 넣고 상위 80을 넣어도 같다. 그 뒤 난수 99에서 `nfr_hero_pt`가 특수 틀(지금 최상위 틀).
- 게임 확인: NFR-G02 실행 때 더 볼 것: 설정에서 상위 80 뒤 최상위 80 → 상자가 20으로 바뀜. 안내 글이 카드 안에 들어오는지.
- 세이브·번호: 바뀌는 것 없음(빠른 문자열 `set_note` 내용만).

### NFR-X03 (하) 다른 단계 스크립트에 거는 갈고리의 계약을 적고 시험으로 지킨다

- 묶음: 코드
- 원장·시나리오: NFR-L07, NFR-L10, NFR-L15, NFR-L16, NFR-L17. 시나리오 없음.
- 지금: `nfr_patch.py:36~45`·`:138~151`의 갈고리는 자리 문양(앞 연산 몇 줄)만 보고 지역 변수의 뜻은 보지 않는다. 계약은 어디에도 적혀 있지 않다(`tools/wbmerge/README.md:54`는 자리만 적음).
- 증거: `README.md:54`에 `:l0`·`:l3`·`:l8` 같은 변수 뜻이 없다. 기준 빌드에서는 뜻이 맞다(`tmp_NFR\q5.py build\er2\module cf_reinforce_party` → 연산 6 `party_stack_get_troop_id :l3 :l0`, 연산 124~128이 갈고리와 틀 붙이기).
- 바라는 동작: 앞 단계(18·20단계)가 그 스크립트를 고쳐 변수 뜻이 달라지면 시험이 실패한다. 계약이 문서에 있다.
- 방법: `tools/wbmerge/README.md:54` 줄 끝에 계약 문장을 덧붙인다: `cf_reinforce_party`는 `try_begin`·`gt :l8 0`·`party_add_template :l0 :l8`이 한 곳, `:l0` 부대·`:l3` 선두 병종(영주 부대일 때)·`:l8` 고른 틀. `dfes_mend`의 `:l0`은 세력 번호이고 끝까지 닿음. `dpl_gift`의 `:l0` 받는 병종·`:l1` 금액·끝의 `reg0` 1 = 성공, `:l20`·`:l21`은 안 씀. `dpl_donate`의 `:l0` 거점, `:l20`~`:l23`은 안 씀. `finish_quest`·`finish_quest_simple`·`abort_quest`의 `:l0` 퀘스트·`:l1` 완료율(종류), `fail_quest`·`end_quest`의 `:l0` 퀘스트. 승리·패배 메뉴 머리의 맨 앞이 `nfr_battle`. 변수 뜻은 NFR-T01·NFR-T02의 실행 시험이 지킨다(이 항목의 코드 변경은 없다).
- 미치는 곳: 함께 고칠 곳 없음(시험은 NFR-T01·NFR-T02). 건드리지 말 곳: `docs/final2/work/X_DIFF.md`(지난 기록). 같은 파일: NFR-C01·NFR-C02(같은 `README.md:54` 줄의 훅 목록. 그 뒤에).
- 통과 조건: `tools/wbmerge/README.md`의 NFR 줄에 `:l8`과 `선두 병종`이 있다(지금 없음). 실행 쪽은 NFR-T02의 통과 조건.
- 게임 확인: 필요 없음.
- 세이브·번호: 바뀌는 것 없음.

### NFR-T01 (중) 퀘스트가 실제로 끝나는 길을 지나는 시험이 없다

- 묶음: 코드
- 원장·시나리오: NFR-L15. 시나리오 없음.
- 지금: `test_nfr.py:209~225`(`points`의 퀘스트 사례)는 `nfr_quest`를 직접 부르고, `:822~823`(`hooks`의 머리 줄 단언)은 `finish_quest`·`fail_quest` 머리에 줄이 들어갔는지만 본다. `X-T02`가 더한 `keep`도 `nfr_quest`를 직접 부른다. 원본 스크립트의 머리 조각을 실제로 돌리는 단언은 NFR-C01·NFR-C02가 자기 통과 조건으로 넣은 것뿐이고, 끝점이 늘었는지 보는 구조 단언은 없다. (줄 번호는 `X-T02` 적용 전 기준이다. 함수 이름으로 찾는다.)
- 증거: `test_run.log`: 갈고리가 58곳의 길에 없는데도(NFR-C01) `ok` 281줄, `FAIL` 0.
- 바라는 동작: 끝 길이 늘거나 갈고리가 빠지면 시험이 실패한다.
- 방법: (1) 해석기의 표시 사전 `self.qmark`와 조건 연산 `check_quest_succeeded`·`check_quest_failed`는 NFR-C01이 이미 넣었다(그 항목의 '시험 해석기'. 이 항목은 더하지 않는다). (2) 구조 단언: 출력 `scripts.txt`에서 연산 `complete_quest`가 든 스크립트는 `end_quest` 하나, 연산 `fail_quest`가 든 스크립트는 `abort_quest`·`fail_quest` 둘, 연산 `cancel_quest`가 든 스크립트는 `cancel_quest` 하나(끝점이 늘면 실패). 완료율을 받아 끝내는 `finish_quest`·`finish_quest_simple`까지 다섯 스크립트 모두에 `nfr_quest`로 시작하는 호출이 있다. (3) 실행 단언: 출력 스크립트의 머리 조각을 `vm.block(vm.scripts[이름], 0, n, {}, [인자…])`로 돌린다(NFR-C01·NFR-C02의 통과 조건 값). 원본 스크립트 전체는 해석기에 없는 연산(경험치·메모)이 많아 머리 조각만 돌린다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:811~827`(`hooks`). 같은 파일: NFR-C01·NFR-C02(먼저 적용), NFR-T02·NFR-T03.
- 통과 조건(`test_nfr.py`의 `hooks`에 더하는 단언): (2)의 '다섯 스크립트 모두에 `nfr_quest` 호출'은 NFR-C01·NFR-C02 앞에서 거짓(`finish_quest_simple`·`abort_quest`·`end_quest`에 없음, `ev.txt`). 수정 뒤 참. (2)의 앞 세 단언은 기준 빌드에서도 참이어야 한다(끝점이 늘 때만 실패하는 지킴이다. 초안을 쓰며 본 값, `tmp_NFR\t01.py` 출력: `complete_quest 연산이 든 스크립트 ['end_quest']`, `fail_quest … ['abort_quest', 'fail_quest']`, `cancel_quest … ['cancel_quest']`).
- 게임 확인: 필요 없음.
- 세이브·번호: 해당 없음.

### NFR-T02 (중) 원본 보충 스크립트를 돌려 붙는 틀을 단정하는 시험이 없다

- 묶음: 코드
- 원장·시나리오: NFR-L07, NFR-L08, NFR-L11. NFR-G17.
- 지금: `test_nfr.py:94~119`는 `nfr_pick`을 직접 부르고, `:817~820`은 갈고리 자리와 나머지 연산이 그대로인지만 본다. 해석기는 `cf_reinforce_party`를 이름으로 부르면 흉내로 바꾼다(`test_dfes.py:53~57`).
- 증거: `test_run.log`에 `cf_reinforce_party` 본문을 돌린 단언이 없다(검색 0건). `tmp_NFR\t02.py tmp_NFR\mod` 출력: 그대로 돌리면 `난수 0 멈춤 IndexError list index out of range`(인자 둘짜리 `party_stack_get_troop_id`), 그 연산에 묶음 번호 0을 덧붙인 사본으로 돌리면 `난수 0 붙은 틀 [(3001, 'pt_nfr_singal_h1')]`, `난수 60 … 'pt_nfr_singal_h2'`, `난수 90 … 'pt_nfr_singal_h3'`.
- 바라는 동작: 앞 단계가 `:l3`(선두 병종)·`:l8`(고른 틀)의 뜻을 바꾸면 실패한다.
- 방법: 출력의 `cf_reinforce_party`를 처음부터 첫 `party_add_template` 연산(기준 빌드에서 129번째)까지 `vm.block(ops, 0, i + 1, {}, [부대])`로 돌린다(`i`는 연산 이름으로 찾는다. 이 구간의 연산 16종은 모두 해석기에 있다. 그 뒤는 해석기에 없는 원본 연산이라 돌리지 않는다). 부대는 `W.lord_party(영웅, fac=세력)`(슬롯 0 = 13, 선두가 영웅). 사례: 국가 영웅(난수 0·60·90) → `pt_nfr_singal_h1`·`h2`·`h3`, 국가 가신(난수 0) → `pt_nfr_singal_v`, 국가가 아닌 세력의 영주 → 붙은 틀 이름이 `pt_nfr_`로 시작하지 않음. 해석기의 `party_stack_get_troop_id`가 인자 둘(묶음 번호 생략 = 0)을 받게 `tools/wbmerge/test_oso.py:487~488`의 `v(2)`를 `(v(2) if len(a) > 2 else 0)`으로 고친다. 원본이 둘짜리 꼴을 쓰기 때문이다: 끝 모듈 `build\er2\module\scripts.txt` 전체에서 이 연산 202개 가운데 인자 둘짜리는 `cf_reinforce_party` 안의 2개뿐이고(원본 스크립트) 나머지 200개는 셋이다. 자체 생성기가 둘짜리를 새로 내지 않는지 같은 시험에서 본다: 출력에서 인자 둘짜리 `party_stack_get_troop_id`가 든 스크립트가 `cf_reinforce_party` 하나이고 2개다(`둘짜리 묶음 병종 연산은 원본 두 곳뿐`).
- 미치는 곳: 함께 고칠 곳 `test_oso.py:487~488`(다른 단위와 함께 쓰는 해석기. 인자 셋일 때 동작은 그대로). 같은 파일: R2-B21(같은 `test_oso.py`), NFR-T01.
- 통과 조건: 새 단언 '원본 보충 전체 실행: 국가 영웅 부대에 붙은 틀이 `pt_nfr_singal_h2`(난수 60)'가 `test_nfr.py`에 있고 통과한다(지금은 단언이 없고, 해석기가 인자 둘짜리 연산에서 멈춘다).
- 게임 확인: NFR-G17(병력을 잃은 국가 영웅·가신 부대가 며칠 뒤 채워지는지)은 수정 뒤 한 번 본다.
- 세이브·번호: 해당 없음.

### NFR-T03 (하) 경계와 문구를 단정하지 않는 곳

- 묶음: 코드
- 원장·시나리오: NFR-L10, NFR-L16, NFR-L22, NFR-L27, NFR-L29, NFR-L33, NFR-L47. 시나리오 없음.
- 지금: `test_nfr.py`에 한도 다 씀 문구·조건 미달 문구 둘(`rc_full`·`rc_c1`·`rc_c2`)의 단언이 없고(`:672`·`:676`은 잠김과 관계 미달만), DFES가 꺼진 채의 즉시 건국 사례가 없다(`:785~789`는 켠 채만).
- 증거: `test_nfr.py`에서 `한도를 다 썼습니다`·`꺼져 있습니다`·`국가가 아닙니다`·`건국하지 못했` 검색 0건.
- 바라는 동작: 아래 사례가 시험에 있다. 자리 0·돈 부족(NFR-C06), 합 100 초과(NFR-C07), 퀘스트 0(NFR-C05), 플레이어 거점(NFR-C04), 하루 보충 0(NFR-C08), 산적 전투(NFR-C03)는 각 항목의 통과 조건으로 들어가므로 이 항목은 남은 것만 더한다.
- 방법: `screen`에 (1) 그 등급의 주간 수를 한도만큼 채우고 모집 화면 → 수량 상자 없음, 글에 `이번 주 이 등급의 한도를 다 썼습니다.` (2) `nfr_off` 1 → `이 기능이 꺼져 있습니다. (설정)` (3) 세력 상태를 중립으로 → `이 나라는 지금 국가가 아닙니다.` (4) `dfes_on` 0에서 영웅 부대를 두고 `즉시 건국` → 문구에 `건국하지 못했습니다`, 넘긴 거점 없음.
- 미치는 곳: 같은 파일: V045(같은 까닭 문구의 색 단언을 여기 사례에 붙임), NFR-C04.
- 통과 조건: 위 네 단언이 `test_nfr.py`에 있고 통과한다(지금은 없음: 위 검색 0건).
- 게임 확인: 필요 없음.
- 세이브·번호: 해당 없음.

## 2. 화면

`V039-N`(`nfr_logic.py`)과 `V060-N`(`nfr_patch.py`) 말고는 모두 `nfr_ui.py`다. 코드 묶음(1절)을 다 적용한 뒤 아래 순서로 한다. 색 상수는 `oso_ui.py:16`의 `RED`(고른 것·위험), `MUTED`(안내), `GREEN`(충족). 통과 조건의 색은 해석기의 `vm.ovcol[요소]`로 본다.

### NFR-U02 (하) 돌아가는 버튼 이름이 `닫기`다 (V051·R2-WB39의 중립 국가 쪽)

- 묶음: 화면
- 원장·시나리오: NFR-L28, NFR-L34, NFR-L46. NFR-S13, NFR-S14, NFR-G02, NFR-G26.
- 지금: `nfr_ui.py:74~75` `foot`이 늘 `done`(`닫기`)·`esc`(`Esc: 닫기`)를 쓴다. 설정(`:199`)과 치트(`:230`)는 현황으로 돌아가고(`:207`·`:245`·`:200`·`:231`), 현황에서 연 병영도 현황으로 돌아간다(`:136`·`:175`).
- 증거: 캡처 `build\final2\shots\G2\NFR-S13_T1_settings.png`·`NFR-S14_T1_cheat.png`·`NFR-S12_T2_sum_many_rows.png`의 하단 `닫기`. 관찰 `G2_obs.md` 47행(12:47, 설정을 닫으면 현황). 규칙 `docs/final2/work/RULES2.md:45`(R21: 설정 `완료`, 그 밖 `뒤로`).
- 바라는 동작: 설정 화면 `완료`·`Esc: 완료`, 치트 화면 `뒤로`·`Esc: 뒤로`, 현황에서 연 병영 `뒤로`·`Esc: 뒤로`. 화면이 닫히는 현황과 대화·메뉴에서 연 병영은 `닫기` 그대로.
- 방법: 새 문구 `ok`(`완료`)·`esc_ok`(`Esc: 완료`)·`back`(`뒤로`)·`esc_back`(`Esc: 뒤로`)를 `nfr_ui.TEXTS2`에 더한다. `foot(close_slot, q='done', e='esc')`로 인자를 늘려 설정은 `foot(21, 'ok', 'esc_ok')`, 치트는 `foot(40, 'back', 'esc_back')`. 병영 `:175`는 `tri([f'troop_slot_eq {S} {NF.FROM} 0', (esc_back 글, back 버튼)], [(esc 글, done 버튼)])`. 좌표·요소 번호는 그대로(병영의 글 자리는 V043이 옮긴다).
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:688`·`:691`·`:727`(이름 단언을 더함), `docs/FEATURES.md:309`의 `` `기본값`(치트도 끔)·`닫기` ``(→ `완료`). 중립 국가 설정·치트·병영 화면의 하단 문구와 복귀 버튼 이름은 이 항목만 고친다(외교 지시서의 `V051`은 외교 화면만 고치고 `nfr_ui.py`를 건드리지 않는다. 그래서 이 항목의 `지금`은 `V051` 뒤에도 그대로다). 건드리지 말 곳: 외교·병종 공방의 같은 건은 각 단위 초안. 같은 파일: NFR-U01(같은 설정 화면. 이 항목 다음에), V043(같은 `:175`. 이 항목 다음에).
- 통과 조건: 해석기 단언: 설정 화면 글에 `완료`·`Esc: 완료`가 있고 `닫기`가 없다. 치트 화면에 `뒤로`·`Esc: 뒤로`. 병영은 `FROM` 0이면 `뒤로`, 1이면 `닫기`(지금은 넷 다 `닫기`).
- 게임 확인: NFR-G02·NFR-G26: 세 화면의 하단 버튼 이름과 Esc 글, 누르면 지금과 같은 곳으로.
- 세이브·번호: 빠른 문자열 4개가 목록 끝에.

### NFR-U01 (중) 설정 `기본값`을 붉은 글자로, 누르면 확인 창 (V047의 중립 국가 쪽)

- 묶음: 화면
- 원장·시나리오: NFR-L28, NFR-L46. NFR-S13, NFR-G02.
- 지금: `nfr_ui.py:199`의 `btn('b_reset', 140, 22, 20, 150, 42)` 뒤에 색 연산이 없다. 이벤트 `:206`의 요소 20은 누르는 즉시 `nfr_off`·`nfr_cheat`·`nfr_free`와 수치 변수 10개를 0으로 하고 화면을 다시 연다. `test_nfr.py:726`이 그 동작을 단언한다. 설정 화면이 쓰는 요소 번호는 0(켜기), 1~10(수치), 18(치트 사용), 20(기본값), 21(복귀)이다.
- 증거: 캡처 `build\final2\shots\G2\NFR-S13_T1_settings.png`(검은 글자). 판정 `docs/final2/work/G2_FINDINGS.md:94`(V047, 단위 DPL·NFR, 확정: 붉은 글자가 아니고 확인이 없다). 규칙 `docs/final2/work/RULES2.md:29`(R10). 검수 세션의 결정: 설정 화면의 `기본값`은 네 화면(전장 지휘, 병사 AI, 외교 규칙, 중립 국가) 모두 붉은 글자이고 확인 창을 거치며, 창의 꼴은 병사 AI `V015`와 같다(양피지 판, 물음 글, `확인`·`취소`).
- 바라는 동작: `기본값`은 붉은 글자다. 누르면 값은 그대로이고 확인 창(양피지 판, 물음 글 한 줄, `확인`·`취소` 긴 버튼)이 뜬다. `확인`을 눌러야 되돌린다. `취소`와 Esc는 아무것도 바꾸지 않고 설정 화면으로 돌아온다. 확인 창이 떠 있는 동안 뒤의 체크 상자·숫자 상자·안내·하단 버튼·하단 바 띠는 보이지 않는다. 현황에서 설정을 열면 늘 평소 상태다.
- 방법:
  1. 상태 자리: 보관 병종 슬롯 `RPOP = 11`(0 평소, 1 확인 창)을 `nfr_data.py:110` 옆에 더하고 `_AREAS`의 첫 구역을 `(0, 12)`로 한다(NFR-C01이 `(0, 11)`로 바꿔 둔 것). 빈 자리인 근거: 이름이 붙은 칸은 0~9뿐이고(`nfr_data.py:109~110`) 10은 NFR-C01의 `QDONE`, 다음 구역은 100부터다(`:107`·`:116`). `nfr_data.py`·`nfr_logic.py`·`nfr_ui.py`·`nfr_patch.py`는 보관 병종 슬롯을 이름(`NF.…`)으로만 쓰고 숫자를 직접 쓰는 곳이 없다. 화면을 열 때 지우는 구역은 요소 400~499뿐이라(`nfr_ui.py:68`) 11은 지워지지 않는다. 전역 변수는 예비가 둘(`nfr_pad_2`·`nfr_pad_3`)뿐이라 쓰지 않는다.
  2. 색: `:199`의 `btn('b_reset', …)` 바로 뒤에 `*O.color(O.RED)`(`:219`와 같은 꼴: `btn`은 `reg20`에 버튼을 남긴다. `oso_ui.py:16` `RED = 0xAA2200`).
  3. 틀: `kit`의 `frame(ic)`(`:62~65`)와 `head(title, ic)`(`:67~69`)에 인자 `foot=False`를 더한다. `frame`은 `O.frame(mesh, place, ic, foot)`을 부르고(하단 바 띠의 번호가 `O.FOOT_L` = `:l89`에 남는다, `oso_ui.py:71~73`), 아이콘 메시가 없는 갈래는 `O.plate(mesh, place, *O.FOOT, O.INK_BAR)` 뒤에 `*([f'assign {O.FOOT_L} reg20'] if foot else [])`를 둔다. `head`는 `frame(ic, foot)`으로 넘긴다. 설정 화면만 `K['head']('set_title', 'settings', foot=True)`로 부른다(다른 세 화면의 생성 결과는 그대로). `keep`의 지역 변수 갈래가 `:l89`를 쓰지만(`:57`) 설정 화면은 `keep`을 숫자로만 부르므로 겹치지 않는다.
  4. 확인 창 도구: `kit`에 `popup(q, ok_slot, cancel_slot)`을 더하고 돌려주는 사전(`:76`)에 넣는다. 본문은 외교 화면의 것(`dpl_ui.py:92~98`)과 같은 배치다: `x, y, w, h = O.POPUP`, `bw, bh = O.POPUP_BTN`으로 `create_mesh_overlay reg20 {mesh["mesh_oso_popup"]}`, `position_set_x 1 {w * 1000 // 693}`, `position_set_y 1 {h * 1000 // 436}`, `overlay_set_size reg20 1`, `*place(x, y)`, `*text(q, 500, O.POPUP_TEXT_Y, 900, O.TF_CENTER)`, `*O.image_button(mesh, place, 500 - bw // 2, O.POPUP_OK_Y, bw, bh)`, `*keep(ok_slot)`, `*text('pop_ok', 500, O.POPUP_OK_Y + bh // 2 - 13, 900, O.TF_CENTER)`, `*O.image_button(mesh, place, 500 - bw // 2, O.POPUP_CANCEL_Y, bw, bh)`, `*keep(cancel_slot)`, `*text('pop_cancel', 500, O.POPUP_CANCEL_Y + bh // 2 - 13, 900, O.TF_CENTER)`. 값은 `oso_const.py:222~223`(판 (140, 165) 720 x 400, 버튼 460 x 46, `확인` y 262, `취소` y 202, 글 y 430).
  5. 불러오기(`:189~199`): 머리 다음을 둘로 가른다. `ld = [*K['head']('set_title', 'settings', foot=True), <NFR-C07의 norm>, *tri([f'troop_slot_eq {S} {NF.RPOP} 1', f'overlay_set_alpha {O.FOOT_L} 0', *K['popup']('pop_reset', 22, 23)], [<본문>])]`. `<본문>`은 지금 머리 뒤에 만드는 것 전부다(카드, 체크 상자 둘과 글, 수치 10줄, `set_note`, `b_reset`과 그 색, 하단 `foot`). 확인 갈래에서는 본문을 만들지 않는다. 요소 22(`확인`)·23(`취소`)은 이 화면에서 안 쓰는 번호다.
  6. 이벤트(`:202~207`): 요소 20의 갈래를 `m(20, f'troop_set_slot {S} {NF.RPOP} 1', f'start_presentation {SETTINGS}')`로 바꾼다(값을 바꾸지 않는다). 같은 `tri`의 끝에 `m(22, 'assign nfr_off 0', 'assign nfr_cheat 0', 'assign nfr_free 0', *[f'assign nfr_d_{k} 0' for k, *_ in NF.OPTS], f'troop_set_slot {S} {NF.RPOP} 0', f'start_presentation {SETTINGS}')`와 `m(23, f'troop_set_slot {S} {NF.RPOP} 0', f'start_presentation {SETTINGS}')`를 더한다. 확인 상태에서는 22·23만 듣는다: `head`가 요소 칸을 모두 −1로 비우고(`:68`) 그 상태에서 만들지 않은 요소는 `match`의 `!eq :l2 -1`에서 걸러진다(`:71~72`). 평소 상태에서는 22·23이 −1이라 듣지 않는다.
  7. Esc(`:200`): `rn = iff('key_clicked 1', *tri([f'troop_slot_eq {S} {NF.RPOP} 1', f'troop_set_slot {S} {NF.RPOP} 0', f'start_presentation {SETTINGS}'], [f'start_presentation {STATUS}']))`.
  8. 여는 곳: 현황 화면의 `설정` 버튼(`:105`의 `m(20, f'start_presentation {SETTINGS}')`)을 `m(20, f'troop_set_slot {S} {NF.RPOP} 0', f'start_presentation {SETTINGS}')`로. 설정 화면을 여는 곳은 이것과 설정 화면 자신뿐이다(`nfr_ui.py`·`nfr_patch.py`에서 `SETTINGS` 검색: `:105`·`:206`).
  9. 새 문구 셋을 `nfr_ui.TEXTS2`에 더한다: `pop_reset`(`설정을 모두 기본값으로 되돌리고 치트 사용을 끕니다.` 크기 900에서 폭 어림 407 → x 297~703, 판 x 140~860 안), `pop_ok`(`확인`), `pop_cancel`(`취소`). NFR-U02의 `ok`(`완료`)와 키가 다르다.
  10. 입력 검사: `nfr_patch.py`의 `pres`가 `mesh` 사전을 만든 바로 뒤에 `mesh_oso_popup`·`mesh_oso_button`·`mesh_oso_button_down`이 없으면 `PortError`로 멈춘다(`O.image_button`이 뒤 둘을 쓴다, `oso_ui.py:142~146`. 22단계 출력에는 있다: `build\er2\base22\meshes.txt:890~892`).
- 미치는 곳: 함께 고칠 곳 `nfr_data.py`(`RPOP`, `_AREAS`), `nfr_patch.py`(입력 검사), `test_nfr.py:726`(아래 통과 조건의 차례로 다시 쓴다), `docs/FEATURES.md:309`의 `` `기본값`(치트도 끔) ``(→ `` `기본값`(확인 창을 거침, 치트도 끔) ``). 외교 지시서의 `V047`은 외교 규칙 화면만 고친다(중립 국가 설정 화면의 `기본값`은 이 항목이 혼자 고친다). 건드리지 말 곳: `nfr_ui.py:204`의 `치트 사용` 끄기(확인 없이 그대로), 다른 세 화면의 `K['head']` 호출. 같은 파일: NFR-U02(먼저. 본문 안의 하단 `foot`), NFR-C07(1절. `norm`은 두 갈래 앞에 둔다).
- 통과 조건: `test_nfr.py`의 `screen`에서 `:726` 자리를 아래 단언으로 바꾼다. 이 자리의 상태: `nfr_d_rel` 80(`:724`), `nfr_cheat` 1(`:715`), `nfr_off` 0(`:720`)이고 `nfr_free`는 NFR-C14 뒤에 0이므로(`:718`의 `켜기` 끄기) 머리에서 `vm.s('nfr_free', 1)`로 다시 정한다. 해석기는 `start_presentation` 뒤에 불러오기를 스스로 돌리지 않으므로 누를 때마다 `show(SETTINGS)`로 다시 그린다.
  - `기본값` 글자색: `show(SETTINGS)` 뒤 `vm.ovcol.get(slot(20)) == 0xAA2200`(지금 색 없음).
  - `press(SETTINGS, 20) == [SETTINGS]`이고 `sl(NF.RPOP) == 1`, `(vm.g('nfr_d_rel'), vm.g('nfr_cheat'), vm.g('nfr_free')) == (80, 1, 1)`(지금은 곧바로 `(0, 0, 0)`).
  - 확인 상태의 화면: `show(SETTINGS)` 뒤 `create_check_box_overlay`·`create_number_box_overlay`·`create_game_button_overlay`가 0개, `create_image_button_overlay`가 2개, 글에 `설정을 모두 기본값으로 되돌리고 치트 사용을 끕니다.`·`확인`·`취소`가 있고 `slot(20) == slot(21) == -1`, `slot(22) != -1`, `slot(23) != -1`.
  - 취소: `press(SETTINGS, 23) == [SETTINGS]`, `sl(NF.RPOP) == 0`, 세 값 `(80, 1, 1)` 그대로.
  - 확인: `show`, `press(SETTINGS, 20)`, `show`, `press(SETTINGS, 22) == [SETTINGS]` → `sl(NF.RPOP) == 0`, 세 값 `(0, 0, 0)`, `vm.g('nfr_off') == 0`.
  - Esc: `show`, `press(SETTINGS, 20)`, `show` 뒤 `vm.key = 1`로 실행 블록(`P_[SETTINGS][1]`)을 돌리면 `vm.opened == [SETTINGS]`이고 `sl(NF.RPOP) == 0`. 평소 상태에서 같은 조작은 `[STATUS]`(지금과 같음). 끝나면 `vm.key = 0`.
  - 여는 곳: `vm.tslots[(St, NF.RPOP)] = 1`로 두고 `show(STATUS)`, `press(STATUS, 20) == [SETTINGS]` → `sl(NF.RPOP) == 0`.
  - 이어지는 `:727`(`설정 닫기 → 현황`)은 `show(SETTINGS)` 뒤에 그대로 통과해야 한다.
- 게임 확인: NFR-G02: `기본값`이 붉은 글자. 누르면 확인 창이 뜨고 뒤의 칸·하단 버튼·하단 바 띠가 보이지 않는다. `취소`와 Esc는 값을 그대로 둔 채 설정 화면으로, `확인`은 기본값으로 되돌리고 `치트 사용`을 끈다. 물음 글이 판 안에 들어오는지, 병사 AI·외교 규칙 화면의 확인 창과 같은 모양인지 캡처로 견준다.
- 세이브·번호: 보관 병종 슬롯 11을 새로 쓴다(옛 세이브 0 = 평소 상태). 빠른 문자열 3개가 목록 끝에.

### NFR-U03 (하) 치트 화면 세력 버튼 첫 열이 카드 왼쪽으로 5 나온다

- 묶음: 화면
- 원장·시나리오: NFR-L34, NFR-L46. NFR-S14, NFR-G26.
- 지금: `nfr_ui.py:218`의 가운데 x가 `140 + 210 * (k // 7)`, 폭 190(`:219`)이라 첫 열 왼쪽 끝이 45다. 왼쪽 카드는 x 50~460(`:216`).
- 증거: `ev.txt`의 `== 화면`: `치트 화면 세력 버튼 첫 열 왼쪽 끝 45 (카드 왼쪽 50)`. 캡처 `NFR-S14_T1_cheat.png`.
- 바라는 동작: 두 열 모두 카드 안.
- 방법: `:218`을 `cx, y = 150 + 210 * (k // 7), 620 - 44 * (k % 7)`로(첫 열 55~245, 둘째 열 265~455). 지위 버튼(`:229`, 60~450)은 그대로.
- 미치는 곳: 같은 파일: V046(같은 `:219`).
- 통과 조건: 해석기 단언: 치트 화면의 세력 버튼 13개가 모두 왼쪽 끝 50 이상·오른쪽 끝 460 이하(지금 첫 열 45).
- 게임 확인: NFR-G26: 첫 열 버튼이 카드 테두리 안.
- 세이브·번호: 없음.

### V046 (중) 치트 화면의 고른 세력이 초록이고 지금 지위가 안 보인다 (NFR-U04를 합침)

- 묶음: 화면
- 원장·시나리오: NFR-L34, NFR-L46. NFR-S14, NFR-G26, NFR-G05.
- 지금: `nfr_ui.py:219`가 고른 세력 버튼에 `O.GREEN`을 칠한다. 머리 `ch_head`(`:37`, `{s1}: {s2}, 지위 점수 {reg1}, 관계 {reg2}`)에 지위가 없다.
- 증거: 캡처 `NFR-S14_T1_cheat.png`(판정 `docs/final2/work/G2_FINDINGS.md:93`: `싱갈 부족` 초록). 관찰 `G2_obs.md` 47행(머리 `싱갈 부족: 중립, 지위 점수 0, 관계 -70`). 규칙 `RULES2.md:26`·`:45`(R7·R21).
- 바라는 동작: 고른 세력은 붉은 글자. 머리에 점수로 계산한 지위 이름이 보인다(`지위 n` 버튼을 누른 결과가 바로 보이게, 점수 조건과 무관하게).
- 방법: `:219`의 `O.GREEN`을 `O.RED`로. `ch_head`의 내용을 `{s1}: {s2}, {s4}, 지위 점수 {reg1}, 관계 {reg2}`로 바꾸고 `:220~222`에서 `ch_head`를 만들기 전에 `call_script nfr_rank :l61`, `assign :l4 reg0`, `*rank_name(':l4', 4)`를 둔다(`reg1`·`reg2`를 넣기 전에). 지위 이름이 들어가 글이 길어지므로 `:222`의 `text('ch_head', 490, 636, 850)`을 크기 800으로 낮춘다. 가장 긴 경우 `메텐하임 변절자: 국가, 정예 전사, 지위 점수 300, 관계 -100`의 폭 어림(`test_dfes.width`: 한글 18, 빈칸 8, 그 밖 9)은 크기 850에서 436(x 490~926), 800에서 410(x 490~900)이다. 치트로 점수가 여섯 자리(100000)가 되면 850에서 459(x 949까지, 오른쪽 카드 끝 950에 닿음), 800에서 432(x 922까지)라 800이 카드(470~950) 안에 남는다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:729~760`(치트 화면 사례). 같은 파일: NFR-U03(먼저).
- 통과 조건: 해석기 단언: 고른 세력 버튼의 `vm.ovcol`이 `O.RED`(지금 `O.GREEN`). 점수 60인 세력을 고르면 머리 글에 `전사`가 있다(지금 없음). 머리 글의 크기: `show(CHEAT)` 뒤 `[vm.ovsize[k] for k, o in vm.overlays.items() if o[1] and '지위 점수' in o[1]] == [(800, 800)]`(지금 `(850, 850)`).
- 게임 확인: NFR-G26: 고른 세력 붉은 글자. NFR-G05: `지위 3`을 누르면 머리에 `전사`.
- 세이브·번호: 없음(빠른 문자열 `ch_head` 내용만).

### V049 (중) 치트 `지위 점수 0으로`·`이번 주 한도 초기화`가 검은 글자다

- 묶음: 화면
- 원장·시나리오: NFR-L34, NFR-L46. NFR-S14, NFR-G26.
- 지금: `nfr_ui.py:224~225`가 행동 버튼 10개를 색 없이 만든다. `ACTS`(`:15`)의 7·8번이 `c_p0`·`c_week`다.
- 증거: 캡처 `NFR-S14_T1_cheat.png`(판정 `G2_FINDINGS.md:96`: 두 버튼 검정). 규칙 `RULES2.md:29`(R10).
- 바라는 동작: 두 버튼이 붉은 글자.
- 방법: `:225`를 `ld += [*btn(q, 710, 586 - 38 * i, 20 + i, 300, 32), *(O.color(O.RED) if q in ('c_p0', 'c_week') else [])]`로.
- 미치는 곳: 같은 파일: V046.
- 통과 조건: 해석기 단언: 치트 화면 요소 27·28의 `vm.ovcol`이 `O.RED`, 20~26·29는 색 없음(지금 모두 없음).
- 게임 확인: NFR-G26: 두 버튼만 붉은 글자.
- 세이브·번호: 없음.

### V041 (중) 병영에서 고른 탭이 테두리 없는 글자로만 그려진다

- 묶음: 화면
- 원장·시나리오: NFR-L25, NFR-L46. NFR-S08, NFR-S09, NFR-G06, NFR-G26.
- 지금: `nfr_ui.py:150`이 고른 탭은 글자(`text(f't{t}', cx, 548, 950, …)`), 나머지는 버튼으로 만든다.
- 증거: 캡처 `NFR-S08_T2_locked_tier.png`·`NFR-G08_T3_no_room.png`·`NFR-S09_T2_tier_used_up.png`(판정 `G2_FINDINGS.md:88`, `build\final2\g2r2\verdict_B.md:32`). 관찰 `G2_obs.md` 463행(21:41~21:43).
- 바라는 동작: 탭 넷이 모두 버튼이고 고른 탭만 붉은 글자.
- 방법: `:150`을 `ld += [*btn(f't{t}', cx, 538, t, 150, 34), *iff(f'eq :l66 {t}', *O.color(O.RED))]`로. 고른 탭을 눌러도 같은 탭으로 다시 열릴 뿐이다(`:179`).
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:657~661`(탭 사례에 색 단언). 같은 파일: V042(같은 불러오기 블록. 이 항목 다음에).
- 통과 조건: 해석기 단언: 모집 화면의 요소 0~3이 모두 게임 버튼이고, 고른 탭의 `vm.ovcol`만 `O.RED`(지금은 고른 탭의 요소가 −1).
- 게임 확인: NFR-G06·NFR-G26: 탭 넷이 버튼, 고른 탭 붉은 글자.
- 세이브·번호: 없음.

### V042 (중) 모집 목록에 열 머리가 없고 값에 단위가 없다

- 묶음: 화면
- 원장·시나리오: NFR-L25, NFR-L26, NFR-L46. NFR-S06, NFR-S07, NFR-S08, NFR-G06, NFR-G26.
- 지금: `nfr_ui.py:147`이 카드(x 50~950, y 250~530)를 깔고 `:155~167`이 줄을 y `500 − 36 x 행`에 그린다(이름 x, 레벨 +210, 병과 +255, 값 +295, 수량 상자 +345). 머리 줄이 없다. 까닭 문구는 y 256(`:168~171`).
- 증거: 캡처 `X_T2_recruit_no_column_headers.png`·`NFR-S08_T2_locked_tier.png`(판정 `G2_FINDINGS.md:89`: 줄 `바클레이 제국 랑시에  Lv 45 기병 1016`). 관찰 `G2_obs.md` 464행.
- 바라는 동작: 카드 맨 위에 열 머리 한 줄(`병종`·`레벨`·`병과`·`값(디나르)`·`수`)이 흐린 색으로 있다. 줄이 8개 이상이면 둘째 열에도 있다.
- 방법: 줄 자리를 한 칸 내린다: `:157`의 `store_mul :l7 :l5 36`, `store_sub :l7 500 :l7`을 `store_mul :l7 :l5 33`, `store_sub :l7 478 :l7`로(행 y 478~280, 수량 상자 y 472~274·높이 30·간격 33. 현황 화면의 줄 간격과 같다 `:91`). 까닭 문구(`:168~171`)의 y 256을 254로(일곱째 줄 y 280과 간격 8). 줄 순환 뒤에 `*iff('gt :l70 0', *hdr(64))`, `*iff('gt :l70 7', *hdr(504))`를 두고 `hdr(x0)`은 y 508·크기 800·`O.MUTED`로 `hd_name`(`병종`, x0), `hd_lv`(`레벨`, x0 + 210), `hd_cls`(`병과`, x0 + 255), `hd_cost`(`값(디나르)`, x0 + 295, 폭 어림 72 → x0 + 367), `hd_n`(`수`, x0 + 380. 수량 상자 x0 + 345~407 위). 머리 줄(y 508~526)은 탭 버튼(y 538~572) 아래, 첫 수량 상자 위 끝(502) 위다. 새 문구 다섯은 `nfr_ui.TEXTS2`. 셋째 머리는 항목 목록의 `종류`가 아니라 문서와 코드가 쓰는 `병과`로 적는다(`docs/FEATURES.md:307`, `nfr_ui.CLASS_NAMES`). 줄마다 `n 디나르`로 쓰는 길은 값 칸 폭 50에 들어가지 않아 고르지 않았다.
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:644~661`(배치 검사는 `layout`이 그대로 본다. 머리 글 단언을 더함). 건드리지 말 곳: 레벨·병과의 흐린 색(`:159`·`:161`, `verdict_D.md:38`이 그대로 두라고 판정). 같은 파일: V041(먼저), V045(같은 까닭 문구), V044.
- 통과 조건: 해석기 단언: 모험가단 일반 탭(줄 7개 이하)을 열면 글에 `병종`·`레벨`·`병과`·`값(디나르)`·`수`가 한 번씩, 상위 탭(13줄)에서는 두 번씩 있고 모두 y 508(지금 없음). 줄 글자의 y가 478 이하이고 `layout`이 겹침 없이 통과.
- 게임 확인: NFR-G06·NFR-G26: 머리 줄이 탭 버튼·첫 줄과 겹치지 않고 수량 상자 위에 `수`가 놓이는지, 일곱째 줄과 까닭 문구가 겹치지 않는지(잠긴 탭에서).
- 세이브·번호: 빠른 문자열 5개가 목록 끝에.

### V043 (중) `모집 (n 디나르)` 글자가 버튼 양 끝 장식에 닿는다

- 묶음: 화면
- 원장·시나리오: NFR-L25, NFR-L46. NFR-S08, NFR-S12, NFR-G06, NFR-G26.
- 지금: `nfr_ui.py:175`가 `btn('b_buy', 640, 22, 30, 240, 42)`(x 520~760), Esc 글 가운데 x 410, 돌아가는 버튼 `btn('done', 860, 22, 31, 140, 42)`(x 790~930)이다.
- 증거: 캡처 `NFR-S12_T2_sum_many_rows.png`(판정 `verdict_B.md:31`: 버튼 x 1015~1445, 글자 x 1045~1408 화소). 화소를 좌표로 바꾸면(1920 → 1000) 글자 폭 약 189로 버튼 폭 240의 0.79다. Esc 글은 x 약 740~845 화소(`verdict_D.md:46`) = 좌표 385~440.
- 바라는 동작: 버튼 폭 300. Esc 글·돌아가는 버튼과 겹치지 않는다.
- 방법: `:175`를 `btn('b_buy', 610, 22, 30, 300, 42)`(x 460~760), Esc 글 가운데 x를 410에서 400으로(폭 어림 64 → 368~432, 캡처로 잰 폭 55면 372~428) 바꾼다. 돌아가는 버튼은 그대로(790~930). 간격: Esc 글 오른쪽 끝 432와 버튼 왼쪽 끝 460 사이 28, 두 버튼 사이 30. 글자 폭 0.79 x 300 대비: 아홉 자리 합계 `모집 (95709397 디나르)`의 어림 196은 시험 기준 300 x 0.78 = 234 안이다. 알림 구역(y 85~190)과는 y 22~64라 무관하다.
- 미치는 곳: 함께 고칠 곳 없음(`test_nfr.py:667`의 글 단언은 그대로). 같은 파일: NFR-U02(먼저. 같은 줄의 글·버튼 이름), V044.
- 통과 조건: 해석기 단언: 모집 화면 요소 30의 폭이 300이고 왼쪽 끝 460·오른쪽 끝 760, Esc 글의 오른쪽 끝(가운데 + 폭 어림 / 2)이 460보다 작다(지금 폭 240).
- 게임 확인: NFR-G06·NFR-G26: 합계가 네 자리·여덟 자리일 때 글자가 버튼 장식에 닿지 않는지, Esc 글과 버튼이 떨어져 보이는지.
- 세이브·번호: 없음.

### V044 (중) 합계가 모든 탭의 수량을 세는 것을 화면에 밝힌다 (U11)

- 묶음: 화면
- 원장·시나리오: NFR-L25, NFR-L22. NFR-S12, NFR-S09, NFR-G06.
- 지금: `nfr_ui.py:173~174`가 모든 줄의 수량으로 합계를 내고 `:175`의 버튼에 적는다. 다른 탭에 넣은 수량이 있다는 표시가 없다.
- 증거: 캡처 `NFR-S12_T2_sum_many_rows.png`. 관찰 `G2_obs.md` 464행(상위 탭으로 바꿔도 합계 3520 유지 → 9447). 결정 `FIX_COMMON.md 8절:19`(U11).
- 바라는 동작: 합계는 지금처럼 모든 탭 합이고, `모집` 버튼 바로 위에 흐린 색 한 줄 `모든 탭에 넣은 수량의 합계입니다.`가 있다. 잠긴 탭·한도를 다 쓴 탭에서도 버튼은 살아 있다(다른 탭 수량을 모집하므로. `verdict_B.md:30`).
- 방법: 새 문구 `rc_sum`을 `nfr_ui.TEXTS2`에 더하고 `:175`의 버튼 앞에 `*text('rc_sum', 610, 78, 800, O.TF_CENTER, O.MUTED)`(폭 어림 234 → x 493~727, y 78~96. 알림 구역은 x 20~360이라 밖이고 카드 아래 끝 250보다 아래).
- 미치는 곳: 함께 고칠 곳 `docs/FEATURES.md:307`의 `합계 디나르`(→ `모든 탭 합계 디나르`). 같은 파일: V043(먼저. 버튼 가운데 x 610에 맞춤).
- 통과 조건: 해석기 단언: 모집 화면 글에 `모든 탭에 넣은 수량의 합계입니다.`가 있고 x 493 이상·y 78(지금 없음). 일반 탭에 수량 2를 넣고 상위 탭으로 바꿔도 버튼 합계가 그대로(지금도 참: 바뀌지 않아야 하는 동작).
- 게임 확인: NFR-G06: 안내 줄이 버튼 위에 읽히고 왼쪽 아래 알림 줄과 겹치지 않는지.
- 세이브·번호: 빠른 문자열 1개가 목록 끝에.

### V045 (중) 잠김·조건 안내가 붉은 글자이고 지위를 번호로 적는다

- 묶음: 화면
- 원장·시나리오: NFR-L27, NFR-L46. NFR-S08, NFR-S09, NFR-G06.
- 지금: `nfr_ui.py:168~171`의 까닭 문구 다섯(`rc_c1`·`rc_c2`·`rc_c3`·`rc_locked`·`rc_full`)이 모두 `O.RED`다. `rc_locked`(`:30`)는 `지위 {reg1} 이상에서 열립니다.`이고 `:170`이 `reg1`에 번호(`NEED`, `:16`)를 넣는다. 머리 줄은 지위를 이름으로 적는다(`:27` `rc_h1`).
- 증거: 캡처 `NFR-S08_T2_locked_tier.png`(판정 `G2_FINDINGS.md:92`: `지위 5 이상에서 열립니다.` 붉은색). 관찰 `G2_obs.md` 298행(15:09). 규칙 `RULES2.md:45`(R21: 붉은 글자는 고른 것·위험 버튼만, 잠긴 칸·안내는 흐린 색).
- 바라는 동작: 다섯 문구 모두 흐린 색. 잠김 문구는 `지위 지휘관 이상에서 열립니다.`처럼 이름으로.
- 방법: `:168~171`의 `O.RED` 다섯 곳을 `O.MUTED`로. `rc_locked`의 내용을 `지위 {s3} 이상에서 열립니다.`로 바꾸고 `:170`의 `assign reg1 {NEED[t]}`를 `str_store_string 3 qstr_nfr_rk{NEED[t]}`로 바꾼다(문자열 3은 이 화면에서 안 쓴다. 머리의 문자열 2를 건드리지 않으려고 3을 쓴다).
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:672`(`지위 5 이상에서 열립니다` → `지위 지휘관 이상에서 열립니다`), `docs/FEATURES.md:307`의 `` `지위 n 이상에서 열립니다.` ``(→ `` `지위 <이름> 이상에서 열립니다.` ``). `docs/nfr/NFR_03_COMPLETE.md:41`은 지난 게임 확인 기록이라 그대로. 같은 파일: V042(먼저. 같은 문구의 y), NFR-T03.
- 통과 조건: 해석기 단언: 최상위 탭(지위 4)에서 글에 `지위 지휘관 이상에서 열립니다.`가 있고 그 요소의 `vm.ovcol`이 `O.MUTED`(지금 `지위 5…`, `O.RED`). `rc_full`·`rc_c1`·`rc_c2`·`rc_c3`도 `O.MUTED`.
- 게임 확인: NFR-G06: 잠긴 탭의 안내가 흐린 색·지위 이름.
- 세이브·번호: 없음(빠른 문자열 `rc_locked` 내용만).

### V067 (하) 무료 모집 치트 안내가 붉은 글자다

- 묶음: 화면
- 원장·시나리오: NFR-L35, NFR-L46. NFR-S03, NFR-S11, NFR-G13.
- 지금: `nfr_ui.py:100`의 `st_free`와 `:142`의 `rc_free`가 `O.RED`다.
- 증거: 캡처 `NFR-S03_T2_free_mode_status.png`·`NFR-S11_T2_free_recruit.png`. 관찰 `G2_obs.md` 276행·277행(16:09, '빨간 안내'). 규칙 `RULES2.md:45`(R21).
- 바라는 동작: 두 안내가 흐린 색.
- 방법: `:100`·`:142`의 `O.RED`를 `O.MUTED`로.
- 미치는 곳: `docs/nfr/NFR_03_COMPLETE.md:46`·`:83`의 '빨간 안내 줄'은 지난 확인 기록이라 그대로. 같은 파일: V063(같은 `:100`. 이 항목 다음에).
- 통과 조건: 해석기 단언: 무료 모드의 현황·모집 화면에서 `치트:`로 시작하는 글의 `vm.ovcol`이 `O.MUTED`(지금 `O.RED`).
- 게임 확인: NFR-G13: 두 안내가 흐린 색으로 읽히는지.
- 세이브·번호: 없음.

### V063 (중) 현황 화면에 기능 켬·끔과 DFES 꺼짐 안내가 없다

- 묶음: 화면
- 원장·시나리오: NFR-L23, NFR-L47. NFR-S01, NFR-G01, NFR-G29.
- 지금: `nfr_ui.py:89~101`의 현황 불러오기에 `nfr_off`·`dfes_on`을 보이는 글이 없다. 아래 안내는 무료 안내 아니면 점수 조건 안내뿐이다(`:100`).
- 증거: 캡처 `NFR-S01_T1_status_default.png`·`NFR-G29_T2_status_dfes_on_baseline.png`(판정 `verdict_B.md:47`: 머리에 상태 줄 없음, DFES 현황은 오른쪽 위에 `사용 정지`). 관찰 `G2_obs.md` 46행(12:46, 13줄 모두 중립).
- 바라는 동작: 제목 줄 오른쪽에 `사용 중`(초록) 또는 `사용 정지`(흐린 색). DFES가 꺼져 있으면 아래 안내 자리에 켜는 곳을 적은 두 줄.
- 방법: 새 문구 `st_on`(`사용 중`)·`st_off`(`사용 정지`)·`st_dfes`(`중립 세력 국가화가 꺼져 있어 새 나라가 생기지 않습니다.^모드 기능의 중립 세력 국가화에서 규칙 설정을 열어 켭니다.`)를 `nfr_ui.TEXTS2`에 더한다. `:89` 머리 뒤에 `*tri(['eq nfr_off 0', *text('st_on', 842, 688, 900, c=O.GREEN)], [*text('st_off', 842, 688, 900, c=O.MUTED)])`(DFES 현황과 같은 자리 `dfes_ui.py:259~260`. 끔을 붉게 하지 않는 까닭은 R21). `:100`의 갈래를 셋으로: 무료 안내, `['eq dfes_on 0', *text('st_dfes', O.NOTE_X, 150, 800, c=O.MUTED)]`, 점수 조건 안내. `st_dfes`의 폭 어림은 404(x 370~774).
- 미치는 곳: 함께 고칠 곳 `test_nfr.py:613~638`(현황 사례. 시험 세계는 `dfes_on` 1이다, `test_dfes.py:148`), `docs/FEATURES.md:308`은 사실이 틀리지 않아 그대로. 같은 파일: V067(먼저).
- 통과 조건: 해석기 단언: 현황 글에 `사용 중`이 있다(지금 없음). `nfr_off` 1이면 `사용 정지`, `dfes_on` 0이면 `국가화가 꺼져`가 든 글이 있고 점수 조건 안내는 없다. `layout`이 통과.
- 게임 확인: NFR-G01(새 게임: DFES 꺼짐 안내가 보이는지), NFR-G29(DFES를 켜면 점수 조건 안내로 바뀌는지), 상태 글자가 제목·닫기 버튼과 겹치지 않는지.
- 세이브·번호: 빠른 문자열 3개가 목록 끝에.

### V039-N (중) 지위 알림 창의 `(으)로` 병기 (V039의 중립 국가 쪽)

- 묶음: 화면(문구)
- 원장·시나리오: NFR-L14. NFR-S21, NFR-G14.
- 지금: 문구 `rank_new`(`nfr_logic.py:197`)가 `…당신의 지위가 {s2}(으)로 바뀌었습니다. (지위 점수 {reg2})`다. `X-C04` 뒤에는 `{s2}` 자리가 `{s102}`이고(조사 병기는 그대로), `nfr_add`의 알림 갈래가 `rank_name(':l8', S_RANK)`로 지위 이름을 문자열 102에 넣는다(`:169`). NFR-C13 뒤에는 이 문구를 문자열 103 + k에 채워 창에 쓴다. 지위 이름은 일곱 개로 정해져 있다(`nfr_data.py:101` `RANK_NAMES`).
- 증거: 판정 `docs/final2/work/G2_FINDINGS.md:86`(V039, 단위 DPL·NFR·DFES, 일부 확정: 받침이 정해진 낱말 뒤의 병기(지위 이름 뒤 `(으)로`)는 고친다. 이름 `{s1}` 뒤 병기는 둔다). 받침: `tmp_NFR\rv.py` 출력 — `협력자`·`동지`·`전사`·`정예 전사`·`수호자`는 받침 없음(→ `로`), `지휘관`·`장군`은 받침 ㄴ(→ `으로`). 한 문구에 고정 글자로는 둘을 다 맞출 수 없다.
- 바라는 동작: 창 글이 지위에 맞는 조사로 나온다(`…지위가 동지로 바뀌었습니다.`, `…지위가 지휘관으로 바뀌었습니다.`). 세력 이름 뒤(`{s101}에서`)는 그대로다.
- 방법: 조사를 붙인 지위 이름을 따로 둔다.
  1. `nfr_logic.rank_name(r, s)`(`:191~193`)에 인자 `q='rk'`를 더해 `qstr_nfr_{q}{i + 1}`을 넣게 한다(기본값이면 지금과 같다. 현황·모집·치트 화면의 호출 `nfr_ui.py:95`·`:143`과 V046은 그대로).
  2. 새 문구 일곱 개 `rkto1`~`rkto7`을 `nfr_logic.TEXTS2`에 더한다. 글은 코드로 만든다: `RO = lambda nm: nm + ('로' if (ord(nm[-1]) - 0xAC00) % 28 in (0, 8) else '으로')`(끝 글자에 받침이 없거나 ㄹ이면 `로`), `*[(f'rkto{i + 1}', RO(nm)) for i, nm in enumerate(NF.RANK_NAMES)]`. 결과는 `협력자로`, `동지로`, `전사로`, `정예 전사로`, `지휘관으로`, `장군으로`, `수호자로`다(지위 이름을 바꾸면 조사도 따라온다).
  3. `nfr_add` 알림 갈래의 `rank_name(':l8', S_RANK)`(`X-C04`가 바꿔 둔 꼴)를 `rank_name(':l8', S_RANK, 'rkto')`로 바꾼다. 그 문자열을 읽는 곳은 `rank_new` 하나다.
  4. `rank_new`의 `{s102}(으)로 바뀌었습니다`를 `{s102} 바뀌었습니다`로 바꾼다(앞뒤 글과 `{s101}`·`{reg2}`는 그대로).
  - 고르지 않은 길: 조건 치환(`{reg1?으로:로}`, `pf_settings.py:43`과 같은 꼴)은 새 문구가 없어 가볍지만 시험 해석기의 글 채우기(`test_oso.py:203~206`)가 그 꼴을 몰라 공용 해석기를 고쳐야 한다. 문구를 둘로 나누는 길은 NFR-C13의 나라별 13갈래가 두 배가 된다.
- 미치는 곳: 함께 고칠 곳 `nfr_logic.py`(문구·`rank_name`·`nfr_add`). `test_nfr.py`에 `(으)로`를 적은 단언은 없다. `X-T02`의 `keep`은 창 문장에 `동지`가 드는지만 보므로 그대로 통과한다. 건드리지 말 곳: 치트 알림 `c_moved`·`c_spawned`·`c_founded`의 `{s1}을(를)`(`nfr_ui.py:42~43`. 이름 뒤 병기는 두기로 한 판정), `docs/nfr/NFR_PLAN.md:115`(계획 기록). 외교 지시서의 `V039`는 조약 이름만 고친다(중립 국가 문구는 이 항목이 혼자 고친다). 같은 파일: 1절의 `nfr_logic.py` 항목 모두와 `X-C04`(먼저).
- 통과 조건: `test_nfr.py`의 `points`에 더하는 단언. 새 `VM(out)`·`W(vm)`에서 나라 하나를 국가로 만들고 `vm.set_pts(k, 29, shown=1)`, `vm.run('nfr_add', k, 1, 1)` → `vm.dialogs[-1]`에 `동지로 바뀌었습니다`가 있고 `(으)로`가 없다(지금은 `동지(으)로`). `vm.set_pts(k, 149, shown=4)`, `vm.run('nfr_add', k, 1, 1)` → `지휘관으로 바뀌었습니다`. 자료 단언: `dict(nfr_logic.TEXTS2)`의 `rkto1`~`rkto7`이 위 일곱 글과 같고 `rank_new` 글에 `(으)로`가 없다.
- 게임 확인: NFR-G14 실행 때 더 볼 것: 지위가 바뀌는 창의 글에 `(으)로`가 없고 조사가 맞는지(받침 없는 지위 하나, `지휘관`이나 `장군` 하나를 볼 수 있으면 둘 다).
- 세이브·번호: 빠른 문자열 7개가 목록 끝에. `rank_new`는 내용만 바뀐다.

### V060-N (중) 영주 대화의 병영 선택지가 작별 줄 아래에 붙는다 (V060의 중립 국가 쪽)

- 묶음: 화면(대화 줄의 자리)
- 원장·시나리오: NFR-L39. NFR-S17, NFR-G10, X-G05.
- 지금: `nfr_patch.py:207~225`의 `talk`가 선택지 줄 `dlga_lord_talk:nfr_ask`와 답 줄 `dlga_nfr_ask:close_window`를 `conversation.txt` 끝에 붙인다(`:225` `return L + add`). 끝 모듈에서 두 줄은 `build\er2\module\conversation.txt:5219`·`:5220`이고, 영주 대화의 작별 줄은 `:2165`(`dlga_lord_talk:lord_leave_prison`)·`:2167`·`:2168`(`lord_leave`·`lord_leave.1`)이라 선택지가 작별 줄 아래에 나온다. 외교 지시서의 `DPL-C11`(지시서 1) 뒤에는 20단계 선물 선택지 두 줄이 `lord_leave_prison` 줄 바로 앞에 와 있고 중립 국가 줄만 끝에 남는다.
- 증거: `build\er2\module\conversation.txt`에서 `^dlga_lord_talk:(lord_leave|nfr_ask|dpl_gift)` 검색(위 줄 번호). 게임 관찰 `build\final2\logs\G2_obs.md` 219행(15:05, 자체 선택지 3개가 작별 인사 아래에 붙어 굴리지 않으면 안 보임). 판정 `docs/final2/work/G2_FINDINGS.md:107`(V060, 단위 DPL·NFR, 확정: 작별 줄 앞 `dlga_lord_talk:lord_leave_prison` 앞에 넣는다).
- 바라는 동작: `<나라> 병영에서 병력을 청하러 왔습니다.` 선택지가 작별 줄 바로 위에 나온다. 20단계 선물 두 줄이 있으면 그 아래다(선물 1천, 선물 3천, 병영, 작별 차례).
- 방법: `talk`의 끝 두 줄(`:224~225`)을 고친다. 선택지 줄 `add[0]`은 `L`에서 `dlga_lord_talk:lord_leave_prison `(끝에 빈칸)으로 시작하는 첫 줄의 자리 `i`를 찾아 `L.insert(i, add[0])`로 끼우고(없으면 `PortError('conversation.txt에 dlga_lord_talk:lord_leave_prison 줄이 없다')`), 답 줄 `add[1]`은 지금처럼 끝에 붙인다(`return L + [add[1]]`). 줄 수 머리 `L[1]`은 지금처럼 2를 더한다. 조건 블록·결과 블록·화자·상태 번호는 그대로다. `DPL-C11`이 쓴 방식과 같다(선택지는 `lord_leave_prison` 줄 앞, 답 줄은 끝).
  - 20단계 줄과의 놓임: 이 단계는 22단계 출력에서 `lord_leave_prison` 줄만 찾는다. `DPL-C11` 뒤의 입력에서는 선물 선택지 둘이 그 줄 바로 앞에 있으므로 그 사이에 끼어 `선물 둘, 병영, 작별`이 된다. `DPL-C11`이 없는 입력(지금의 `build\er2\base22`: 선물 줄이 끝 `:5211~5212`)에서도 같은 코드가 돈다. 이 항목은 `DPL-C11`의 결과에 기대지 않는다.
  - 세이브: 대화 줄의 차례는 세이브에 남지 않는다. 줄이 서로를 가리키는 것은 상태 번호뿐이고(`talk`의 `sid`가 `dialog_states.txt` 차례에서 번호를 구한다, `:208~209`. 선택지 줄의 `475` = `lord_talk`, 답 줄의 `2385` = `nfr_ask`), 새 상태 `nfr_ask`는 지금처럼 상태 목록 끝에 더한다(`:204~205`). 생성기에 대화 줄의 번호를 가리키는 곳은 없다. 대화 줄을 더한 모듈이 기존 세이브에서 그대로 돈 기록은 끝에 붙인 경우뿐이므로(`games/mount-blade-warband.md:172`) 가운데에 끼운 경우는 게임 확인에서 본다.
- 미치는 곳: 함께 고칠 곳(시험 두 곳. 고치지 않으면 둘 다 실패한다).
  - `test_nfr.py:494`(`entries`의 단언 `대화 2줄 끝에, 상태 nfr_ask`): '기존 줄이 앞에 그대로 있고 새 두 줄이 끝'이라는 조건을 다음으로 바꾼다 — 줄 수 +2, `len(new) == 2`, `st[-1] == 'nfr_ask'`, 새 줄을 뺀 나머지가 입력과 같음(`[x for x in b_[2:] if x not in new] == a_[2:]`), 답 줄(`dlga_nfr_ask:close_window `로 시작)이 맨 끝(`b_[-1]`), 선택지 줄(`dlga_lord_talk:nfr_ask `로 시작)의 바로 다음 줄이 `dlga_lord_talk:lord_leave_prison `으로 시작. 그 아래의 조건·결과 블록 단언은 `new`를 이름으로 찾으므로 그대로다.
  - `test_nfr.py:874~883`(`files`의 순환 `기존 줄 그대로(갈고리 제외)`): 줄 자리로 견주므로 가운데에 한 줄이 끼면 그 뒤의 모든 줄이 어긋난다. 순환 머리의 건너뛰는 파일(`scripts.txt`·`menus.txt`)에 `conversation.txt`를 더한다(대화 줄은 위 `entries`의 단언이 본다).
  - 문서: `tools/wbmerge/README.md:54`·`HANDOFF.md:96`의 '대화 2줄'은 그대로 맞아 고치지 않는다. 건드리지 말 곳: `dpl_patch.py`의 대화 줄(`DPL-C11` 몫), `dialog_states.txt`. 같은 파일: NFR-C01·NFR-C02(`nfr_patch.py`의 `HEAD`. 1절), NFR-X01(`test_nfr.py`의 같은 순환에서 `HOOKED` 조각을 뺌. 1절), NFR-U01(`nfr_patch.py`의 `pres`).
- 통과 조건: 위 `entries` 단언이 통과한다(지금 코드에 새 단언만 넣으면 선택지 줄의 다음 줄이 답 줄이라 거짓). `py -I -X utf8 tools/wbmerge/nfr_patch.py build/er2/base22 <빈 임시 폴더>`의 출력 `conversation.txt`에서 `dlga_lord_talk:nfr_ask` 줄의 번호가 `dlga_lord_talk:lord_leave_prison` 줄의 번호보다 1 작다(지금은 5219 > 2165).
- 게임 확인: NFR-G10·X-G05: 국가 영주와의 대화 선택지에서 병영 줄이 작별 줄 바로 위에 보이고(굴리지 않아도), 누르면 답 뒤에 모집 화면이 열린다. 수정 전 빌드로 저장한 세이브를 불러와 같은 대화가 그대로 되는지도 한 번 본다(대화 줄을 가운데에 끼운 모듈을 기존 세이브로 여는 것은 처음이다. 대화가 엉뚱한 줄로 이어지면 멈추고 보고한다).
- 세이브·번호: 대화 줄의 차례만 바뀐다. 줄 수(+2)·상태 번호(끝에 1)는 지금과 같다.

### V059 (중) 치트 켜는 방식 (U8): 중립 국가 쪽은 바꿀 것이 없다

- 묶음: 화면
- 원장·시나리오: NFR-L31. NFR-S02, NFR-S13.
- 지금: `nfr_ui.py:34`의 `치트 사용 (현황 화면에 치트 버튼)` 칸(설정 화면 윗줄 오른쪽, `:193~194`)을 켜면 현황 하단에 `치트` 버튼이 나온다(`:101`). 결정 U8은 이 방식을 세 모드의 기준으로 삼았고 지시서는 OSO2 지시서가 쓴다(`DECISIONS.md:16`).
- 증거: 캡처 `NFR-S02_T1_cheat_button.png`·`NFR-S13_T1_settings.png`. 관찰 `G2_obs.md` 47행·160행·280행. 판정 `verdict_B.md:48`(기각: 중립 국가 방식이 기준).
- 바라는 동작: 지금 그대로.
- 방법: 고치지 않는다. 다른 모드가 기준으로 삼을 사실은 아래와 같다(OSO2 지시서가 쓴다).
  - 칸: 설정 화면 `prsnt_nfr_settings` 윗줄 오른쪽의 체크 상자. 상자 자리 (640, 621), 글 자리 (674, 620)·크기 900, 글 `치트 사용 (현황 화면에 치트 버튼)`(`nfr_ui.py:34`·`:193~194`). 왼쪽 (90, 621)에는 `켜기 (…)` 상자가 있다(`:190~191`).
  - 값: 전역 변수 `nfr_cheat`(0 꺼짐·1 켬, 기본 0, 세이브마다). 콘솔 치트 모드와 무관하다(`test_nfr.py:631~633`).
  - 켰을 때: 현황 화면 하단 띠에 `설정`(가운데 x 140) 오른쪽으로 `치트` 버튼(가운데 x 310, y 22, 폭 150, 높이 42)이 나온다(`:101`). 꺼져 있으면 버튼을 만들지 않는다.
  - 치트 화면 `prsnt_nfr_cheat`은 `nfr_cheat`가 1이 아니면 열자마자 닫히고(`:214`) 이벤트도 받지 않는다(`:241`).
  - 끌 때: 칸을 끄거나 설정의 `기본값`을 확인하면 치트 안의 스위치 `조건 없이 모집`(`nfr_free`)도 0이 된다(`:204`·`:206`, `nfr_logic.py:32`).
  - 게임에서 본 것: `G2_obs.md` 47행·160행·280행(켜면 버튼, 끄면 버튼과 무료 모집이 사라짐).
- 미치는 곳: 건드리지 말 곳: `nfr_ui.py:34`·`:101`·`:193~194`·`:204`·`:214`. 이 지시서의 다른 항목이 설정 화면에서 바꾸는 것은 `기본값`의 색과 확인 창(NFR-U01. 확인 창이 뜬 동안에는 이 칸도 보이지 않는다), 복귀 버튼 이름(NFR-U02), 비율 합 고침(NFR-C07)뿐이다. OSO2 지시서가 기준 문구를 그대로 인용하면 `치트 사용` 뒤의 괄호 글은 화면마다 다를 수 있다.
- 통과 조건: 게임 확인만(바뀌는 코드 없음. 기존 단언 `test_nfr.py:702`·`:706`·`:711`·`:713`이 그대로 통과).
- 게임 확인: 다른 화면 항목을 고친 뒤 NFR-S02·NFR-S13에서 칸의 이름·자리와 `치트` 버튼이 수정 전 캡처와 같은지.
- 세이브·번호: 없음.

## 3. 문서

### NFR-D02 (하) 설계 문서의 세력 칸 목록이 코드와 다르다

- 묶음: 문서
- 원장·시나리오: NFR-L05, NFR-L48.
- 지금: `docs/nfr/NFR_01_DESIGN.md:21`이 세력 칸을 '점수, 지위, 주 시작 시각, 등급별 이번 주 모집 수 4, 마지막 알림 지위'(8칸)로 적는다.
- 증거: `tools/wbmerge/nfr_data.py:108`은 점수 0, 마지막으로 알린 지위 1, 주 시작 시각 2, 등급별 수 3~6(7칸)이고, 지위는 `nfr_logic.py:152` `nfr_rank`가 점수에서 계산한다.
- 바라는 동작: 문서가 코드의 7칸과 같다.
- 방법: `:21`의 칸 목록을 `점수, 마지막으로 알린 지위, 주 시작 시각, 등급별 이번 주 모집 수 4(지위는 저장하지 않고 점수에서 계산한다)`로 바꾼다.
- 미치는 곳: 같은 파일: NFR-D04, R2-WB44(`NFR_01_DESIGN.md`. 이 항목을 먼저).
- 통과 조건: `NFR_01_DESIGN.md:21`에 `점수, 지위, 주 시작`이라는 글이 없고 `마지막으로 알린 지위`가 있다(지금 반대).
- 게임 확인: 필요 없음.
- 세이브·번호: 없음.

### NFR-D03 (하) 완결 문서의 검토 지적 수(12건)와 표 줄 수가 맞지 않고 원래 목록이 없다

- 묶음: 문서
- 원장·시나리오: NFR-L48.
- 지금: `docs/nfr/NFR_03_COMPLETE.md:101`이 '12건(important 1·minor 6·nit 5)'이라 적는데 표(`:105~115`)는 11줄이고 마지막 줄(`:115`)이 'nit 3'을 한 줄로 묶어 11이나 13으로만 세어진다.
- 증거: `NFR_03_COMPLETE.md:101`·`:105~115`. 같은 수를 적은 다른 곳 `docs/nfr/NFR_02_PROGRESS.md:40`도 고친 일 11가지를 든다. 12건의 원래 목록은 저장소와 PR 기록(검토 글 0건)에 없다.
- 바라는 동작: 읽는 사람이 12건의 지적별 목록이 남아 있지 않다는 것과 표 줄 수가 지적 수와 다르다는 것을 안다. 그때 적은 글은 그대로 남는다.
- 방법: `NFR_03_COMPLETE.md`는 점검일(2026-12-09)이 붙은 지난 기록이므로 `:101`의 문장과 표를 고쳐 쓰지 않는다. 5절 표의 마지막 줄(`:115`) 바로 아래에 빈 줄을 두고, 적용하는 날의 날짜와 함께 한 문단을 덧붙인다: `(YYYY-MM-DD 덧붙임) 위 12건의 지적별 원래 목록은 저장소와 PR #23 기록(검토 글 0건)에 남아 있지 않다. 표는 고친 일을 묶은 11줄이고 마지막 줄이 nit 3건을 한 줄로 묶어, 표만으로는 12건으로 세어지지 않는다(줄마다 1건이면 11건, 마지막 줄을 3건으로 세면 13건). 건수와 등급별 수는 그때 적은 값 그대로 둔다.` 12건이 무엇이었는지는 지어내지 않는다.
- 미치는 곳: 건드리지 말 곳: `NFR_03_COMPLETE.md:101`과 표(`:105~115`), `NFR_02_PROGRESS.md:30`·`:40`, `NFR_03_COMPLETE.md:163`(같은 12건을 가리킴).
- 통과 조건: `NFR_03_COMPLETE.md`의 5절에 `원래 목록은 저장소와`와 `남아 있지 않다`가 있고(지금 없음), `:101`의 `12건(important 1·minor 6·nit 5)` 글은 그대로다.
- 게임 확인: 필요 없음.
- 세이브·번호: 없음.

### NFR-D04 (하) 설계 문서가 코드와 다른 줄

- 묶음: 문서
- 원장·시나리오: NFR-L48.
- 지금: `docs/nfr/NFR_01_DESIGN.md`의 아래 줄이 코드와 다르다(문서 108줄을 처음부터 끝까지 코드와 대조).
- 증거와 방법(줄마다. 코드 묶음을 적용한 뒤의 코드에 맞춘다):
  - `:39` 이단자의 영웅 역할 부대를 '아이그림·세 예언자'로 적음 ↔ NFR-C11 뒤 `nfr_data.FIELD_PT`는 셋. → `아이그림·세 예언자와 20단계의 새 영웅 모르테스`. 같은 줄에 `그 세력의 DFES 하루 보충이 0이면 붙이지 않는다`를 더한다(NFR-C08).
  - `:52` 붙는 곳 '원본 `finish_quest`' ↔ `nfr_patch.py:41~43`(NFR-C01 뒤). → `원본 finish_quest·finish_quest_simple 머리, 완료율 없이 성공 표시로 끝나면 end_quest 머리에서 100%`. 기본 칸의 '(최소 +1)'에 `설정이 0이면 0`을 더한다(NFR-C05).
  - `:53` '원본 `fail_quest`' → `원본 fail_quest 머리, 포기·기한 초과는 abort_quest 머리(사정으로 끝난 것은 없음)`(NFR-C02).
  - `:54` '그 나라와 전쟁 중인 세력의 부대를 이김', 붙는 곳 '원본 `party_give_xp_and_gold` 앞' ↔ `nfr_patch.py:45`(`menu_total_victory` 머리), `nfr_logic.py:182`. → `그 나라와 전쟁 중인 왕국·국가의 부대를 이김`, `승리 메뉴 menu_total_victory 머리`.
  - `:55` '패배 처리' → `패배 메뉴 menu_total_defeat 머리`. `:56` '전투 결과 처리(승패 무관)' → `두 메뉴 머리(승패 무관)`.
  - `:57` 선물·기부 ↔ `nfr_patch.py:39`의 `ge :l22 2000`. → 기본 칸에 `기부는 한 번에 2천 디나르 이상일 때만`을 더한다.
  - `:83` 메뉴 이름 `중립 국가 지위·모집` ↔ `nfr_ui.py:19`·`nfr_patch.py:32`의 `중립 국가 지위와 모집`.
  - `:87` '잠긴 등급은 흐린 색 + `지위 n 필요`', '하단 `모집`(합계 디나르)·`닫기`' ↔ `nfr_ui.py:30`·`:175`. → `잠긴 등급은 흐린 색 안내 "지위 <이름> 이상에서 열립니다."`, `하단 모집(모든 탭 합계 디나르)과 닫기(현황에서 열었으면 뒤로)`.
  - `:97` '영웅 비율 3개' ↔ `nfr_data.py:123`(상위·최상위 둘, 특수는 나머지). → `영웅 비율 2개(상위·최상위. 합은 100 이하, 특수는 나머지)`.
- 바라는 동작: 위 줄이 코드와 같다.
- 미치는 곳: 건드리지 말 곳: `docs/nfr/NFR_PLAN.md`(`:101`·`:116`·`:119` 등 계획 문서는 지난 기록으로 둔다), `NFR_02_PROGRESS.md`. 같은 파일: NFR-D02(먼저), R2-WB44(같은 `:87`. 이 항목 다음에).
- 통과 조건: `NFR_01_DESIGN.md`에서 `party_give_xp_and_gold`·`지위 n 필요`·`영웅 비율 3개`·`중립 국가 지위·모집` 검색 0건(지금 각 1건)이고 `finish_quest_simple`·`abort_quest`·`menu_total_victory`가 있다(지금 없음).
- 게임 확인: 필요 없음.
- 세이브·번호: 없음.

### R2-WB44 (하) 수량 칸 한 줄 상한 99를 문서에 적는다

- 묶음: 문서
- 원장·시나리오: NFR-L25. NFR-G08, NFR-G28.
- 지금: `docs/FEATURES.md:307`과 `docs/nfr/NFR_01_DESIGN.md:87`에 수량 칸의 상한이 없다.
- 증거: `tools/wbmerge/nfr_ui.py:163~164`(숫자 상자 위 끝 100, 남은 수가 있으면 남은 수 + 1과 100 가운데 작은 값 → 최대 99). 게임 관찰 `G2_obs.md` 441행(`200` → `99`로 잘림).
- 바라는 동작: 두 문서가 상한을 적는다.
- 방법: `FEATURES.md:307`의 `병종마다 레벨·병과·1명 값·수량` 뒤에 `(수량은 한 줄에 한 번 99명까지)`를, `NFR_01_DESIGN.md:87`의 `수량 숫자 칸` 뒤에 같은 괄호를 더한다.
- 미치는 곳: 같은 파일: V044·V045·NFR-U02·NFR-C03(`FEATURES.md:305~309`의 다른 고침과 함께), NFR-D04(`NFR_01_DESIGN.md:87`. 그 뒤에).
- 통과 조건: 두 파일의 그 줄에 `99명까지`가 있다(지금 없음).
- 게임 확인: 필요 없음.
- 세이브·번호: 없음.

## 4. 항목 대조

| ITEMS의 ID | 지시서의 자리 | 상태 |
| --- | --- | --- |
| NFR-C01 | 1절 NFR-C01 | 썼음 |
| NFR-C02 | 1절 NFR-C02 | 썼음 |
| NFR-C04 | 1절 NFR-C04 | 썼음 |
| NFR-C05 | 1절 NFR-C05 | 썼음 |
| NFR-C06 | 1절 NFR-C06 | 썼음 |
| NFR-C07 | 1절 NFR-C07 | 썼음 |
| NFR-C08 | 1절 NFR-C08 | 썼음 |
| NFR-C09 | 1절 NFR-C09 | 썼음 |
| NFR-C10 | 1절 NFR-C10 | 썼음 |
| NFR-T01 | 1절 NFR-T01 | 썼음 |
| NFR-T02 | 1절 NFR-T02 | 썼음 |
| NFR-T03 | 1절 NFR-T03 | 썼음 |
| NFR-U01 | 2절 NFR-U01 | 썼음(교차 검토 뒤 확인 창을 더함: V047의 중립 국가 쪽) |
| NFR-U02 | 2절 NFR-U02 | 썼음 |
| NFR-U03 | 2절 NFR-U03 | 썼음 |
| NFR-U04 | 2절 V046 | 다른 항목에 합침(V046) |
| NFR-D02 | 3절 NFR-D02 | 썼음 |
| NFR-D03 | 3절 NFR-D03 | 썼음 |
| NFR-X01 | 1절 NFR-X01 | 썼음 |
| NFR-X03 | 1절 NFR-X03 | 썼음 |
| NFR-C11 | 1절 NFR-C11 | 썼음 |
| NFR-C12 | 1절 NFR-C12 | 썼음 |
| NFR-C13 | 1절 NFR-C13 | 썼음 |
| NFR-C14 | 1절 NFR-C14 | 썼음 |
| NFR-C15 | 1절 NFR-C15 | 썼음 |
| NFR-D04 | 3절 NFR-D04 | 썼음 |
| V041 | 2절 V041 | 썼음 |
| V042 | 2절 V042 | 썼음 |
| V043 | 2절 V043 | 썼음 |
| V044 | 2절 V044 | 썼음 |
| V045 | 2절 V045 | 썼음 |
| V046 | 2절 V046 | 썼음 |
| V049 | 2절 V049 | 썼음 |
| V058 | 1절 NFR-C04 | 다른 항목에 합침(NFR-C04) |
| V059 | 2절 V059 | 썼음(바꿀 것 없음을 확인해 적음) |
| V063 | 2절 V063 | 썼음 |
| V067 | 2절 V067 | 썼음 |
| NFR-C03 | 1절 NFR-C03 | 썼음 |
| R2-B21 | 1절 R2-B21 | 썼음 |
| R2-WB44 | 3절 R2-WB44 | 썼음 |

교차 검토(2026-12-12) 뒤 더한 항목(ITEMS에는 다른 단위의 ID로 올라 있고, 판정이 중립 국가의 문구·대화를 함께 가리킨다).

| 판정 ID | 지시서의 자리 | 까닭 |
| --- | --- | --- |
| V039(`G2_FINDINGS.md:86`) | 2절 V039-N | 외교 지시서의 `V039`는 조약 이름만 고친다. 지위 알림 창의 `(으)로`는 이 지시서이 고친다 |
| V060(`G2_FINDINGS.md:107`) | 2절 V060-N | 외교 지시서의 `DPL-C11`은 20단계 선물 줄만 옮긴다. 병영 선택지 줄은 이 지시서이 옮긴다 |
| V047(`G2_FINDINGS.md:94`) | 2절 NFR-U01 | 외교 지시서의 `V047`은 외교 규칙 화면만 고친다. 중립 국가 설정 화면의 색과 확인 창은 이 지시서이 고친다 |
| V051 | 2절 NFR-U02 | 외교 지시서의 `V051`은 외교 화면만 고친다. 중립 국가 화면의 하단 문구·복귀 버튼 이름은 이 지시서이 고친다 |
