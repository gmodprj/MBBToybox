# 수정 지시서 5 — G6 게임 확인에서 찾은 것

Dec 12, 2026 · @claude

설치본 `fx2`(커밋 `8fab445`)를 게임에서 돌려 찾은 다섯 건이다. 관찰은 `docs/final2/work/G6_OBS.md`. 공통 규칙은 `FIX_COMMON.md`를 그대로 따른다(전체 빌드·전체 시험 묶음·설치는 검수 세션이 한다). 여기에 없는 것은 고치지 않는다.

세션 셋이 같은 폴더의 `fix/final2-1` 브랜치에서 서로 다른 파일을 동시에 고친다. 자기 파일만 골라 `git add <파일>`로 올린다(`git add -A`·`git commit -a`·`git stash`·브랜치 바꾸기 금지).

| 묶음 | 항목 | 고치는 파일 | 보고서 |
| --- | --- | --- | --- |
| NFR | W1·W3·W5 | `tools/wbmerge/nfr_data.py`·`nfr_logic.py`·`nfr_patch.py`·`test_nfr.py`, `docs/nfr/NFR_01_DESIGN.md` | `FIX_REPORT_5_NFR.md` |
| PCTF | W2 | `tools/pctf/pctf_const.py`, `tools/pctf/test_core.py` | `FIX_REPORT_5_PCTF.md` |
| OSO | W4 | `tools/wbmerge/oso_orders.py`, `tools/wbmerge/test_oso_orders.py` | `FIX_REPORT_5_OSO.md` |

## 1. NFR

### W1 (중) 지위 점수 알림이 양피지 위에서 안 읽힌다
- 지금: `nfr_logic.py`의 `nfr_add`가 `pts_up`을 `GOOD`(`D.COLOR_NEWS`), `pts_down`을 `BAD`(`D.COLOR_BAD`)로 내보낸다. 지도·대화·전투에서는 맞지만, 외교 화면의 군주 선물(`prsnt_dpl`)과 메뉴(마을·도시 기부, 승리·패배 메뉴)는 양피지라 밝은 글자가 묻힌다.
- 바라는 동작: 양피지 위(아래 두 경우)에서는 `NOTE_NEWS`·`NOTE_BAD`, 그 밖에서는 지금 색 그대로.
- 방법:
  - `nfr_add`에 넷째 매개변수 `<메뉴 1>`을 더한다. 어두운 색 조건은 `넷째가 1`이거나 `is_presentation_active prsnt_dpl`이다. 조건을 지역 변수 하나로 먼저 셈하고 알림마다 `tri`로 가른다.
  - `nfr_gift`에 셋째 매개변수 `<메뉴 1>`을 더해 `nfr_add`로 넘긴다. `nfr_patch.TAIL`의 `dpl_gift`는 0, `dpl_donate`는 1을 준다.
  - `nfr_battle`의 `nfr_add` 호출은 1(승리·패배 메뉴 머리에서만 불린다: `MENU_HEAD`), `nfr_quest`는 0.
  - `nfr_add`·`nfr_gift`를 부르는 모든 자리(시험 포함)가 새 매개변수를 준다. 매개변수를 빠뜨린 호출은 엔진에서 앞 호출의 값을 읽는다. 새 전역 변수·슬롯은 만들지 않는다.
- 시험(`test_nfr.py`): 기부·승리·패배에서 어두운 색, 외교 화면이 떠 있을 때의 선물에서 어두운 색, 대화 선물과 퀘스트에서 밝은 색. `notes()`의 색 단정을 새 꼴에 맞춘다. 생성 결과에서 `nfr_add` 호출이 모두 인자 넷, `nfr_gift` 호출이 모두 인자 셋임을 단정한다.

### W3 (중) 메뉴 선택지에서 지위가 바뀌면 알림이 보이지 않는다
- 지금: 마을 메뉴의 기부로 점수가 98 → 100이 되어 `전사` → `정예 전사`가 됐는데 `중립 국가 지위` 알림 창이 뜨지 않았다(지도와 요새 메뉴로 나온 뒤에도). 패배 메뉴를 넘길 때(`nfr_battle`)는 떴다. 메뉴 선택지 안에서 부른 `dialog_box`가 메뉴를 다시 그리며 사라지는 것으로 보인다(추정).
- 방법: `nfr_add`에서 지위가 바뀌었음을 알리는 자리(창을 띄우는 그 갈래 안)에서 같은 문장 `qstr_nfr_rank_new`를 `display_message`로도 내보낸다. 색은 W1과 같은 조건이고 오르면 NEWS·내리면 BAD(`:l6`의 부호). 창은 그대로 둔다. `s101`·`s102`·`reg2`를 채운 뒤, 창 묶음의 앞이나 뒤 한 번만 낸다. 새 문구는 없다.
- 시험: 지위가 오를 때와 내릴 때 기록 줄 하나씩, 지위가 그대로일 때와 처음 맞출 때(알린 지위 0) 없음. 창의 단정은 그대로 통과.

### W5 (하) 치트 `즉시 건국`의 건국 소식이 양피지에서 안 읽힌다
- 지금: `nfr_cheat_found`가 `dfes_capture`를 부르고, 그 안의 `dfes_found`가 `display_log_message qstr_dfes_n_found <COLOR_NEWS>`를 낸다. 치트 화면(`prsnt_nfr_cheat`) 위라 묻힌다.
- 방법: `nfr_patch.py`에 원본 줄을 바꾸는 갈고리 하나를 더한다. `dfes_found` 본문에서 그 연산이 정확히 한 번 있어야 하고(아니면 `PortError`), `is_presentation_active prsnt_nfr_cheat`이면 `NOTE_NEWS`, 아니면 지금 색으로 같은 문장을 내는 갈래로 바꾼다. `dfes_found`를 갈고리 스크립트 목록(`HOOK_SCRIPTS`)에 넣어 바뀐 스크립트 검사가 이를 안다. `dfes_state.py`는 고치지 않는다(19단계 시험이 그 꼴을 단정한다).
- 시험: 두 갈래의 색, 그 연산이 없거나 둘이면 멈춤.

## 2. PCTF

### W2 (중) 병종 공방의 기술 이름이 게임과 다르다
- 지금: 능력치 편집과 미리보기가 `강철 피부·강타·강투·강궁·운동·승마`로 보인다. 게임 번역(`languages/ko/skills.csv`)과 개인 기사단 화면(`tools/wbmerge/oso_ckstat.py:34`)은 `강인함·타격술·투척술·궁술·육상·승마술`이다. `무기 숙련`·`방패`·`기마 궁술`은 같다.
- 방법: `tools/pctf/pctf_const.py`의 `STAT_SHOWN`에 여섯을 더하고(명세의 키인 `STAT_ROWS`의 이름은 그대로 둔다: 군단 파일·`tree_cfg.py`·`trees/`가 쓴다), `v_skill`의 문장을 같은 이름으로 바꾼다. 이 두 자리 말고 게임 화면에 옛 이름이 나오는 문구가 `tools/pctf/`에 더 있으면 고치지 말고 보고서에 적는다.
- 시험(`test_core.py`): 능력치 줄 문구와 미리보기 문장에 옛 여섯 이름이 없고 새 이름이 있다. `test_tree_cfg.py`는 고치지 않고 그대로 통과해야 한다.

## 3. OSO

### W4 (중) 전투력 강화 알림이 기사 병종 이름을 말한다
- 지금: 확인 창은 `G2ORD 전투력을 2단계로 강화합니다`(기사단 이름)인데 끝난 뒤 알림은 `G2KNT을(를) 2단계로 강화했습니다.`(기사 병종 이름)다. `oso_orders.py`의 `extract` 안 `post`가 `str_store_troop_name_plural 1 :l0`을 쓴다. 화면 쪽은 `fname`(병종의 세력 이름, `:508`)을 쓴다.
- 방법: 그 한 줄을 화면과 같은 방식(`store_faction_of_troop`으로 세력을 얻어 `str_store_faction_name 1`)으로 바꾼다. 지역 변수는 이 스크립트에서 쓰지 않는 번호를 쓴다(원본에서 떼어 온 연산이 쓰는 번호도 확인한다). 문구는 그대로 둔다.
- 시험(`test_oso_orders.py`): 소속 기사단과 개인 기사단을 강화했을 때 알림의 `s1`이 세력 이름이다. 강화 실패 알림은 그대로다.
- 보고서에 적을 것: 보고서 화면(`oso_log` 종류 `improve`)이 같은 일을 어떤 이름으로 보이는지 코드만 읽어 적는다(고치지 않는다).

## 4. 끝내기

- 묶음의 시험을 `runall.sh`의 그 줄과 같은 인자로 돌린다. 입력은 바로 앞 단계의 `build\final2\fx2\base*`를 쓰고(읽기만), 조립한 출력은 `build\final2\fix5\<묶음>` 아래에 둔다. 새 단정은 고치기 전 생성기에서 실패하는지 먼저 본다.
- 커밋 하나, 메시지 머리 `fix(final2-5): <묶음> - <요약>`. 보고서(항목 표, 전후 생성 결과의 차이, 시험 결과, 새로 본 것)를 함께 넣는다.
