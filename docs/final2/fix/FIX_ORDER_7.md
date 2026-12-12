# 수정 지시서 7 — 설치본 게임 확인에서 나온 결함 11건

Dec 12, 2026 · @claude

설치본 `build\final2\fx4`(코드 커밋 `f1c74a5`)의 게임 확인에서 나온 결함 11건(`V012`, `X1`~`X10`)을 고친다. 공통 규칙은 `FIX_COMMON.md`를 따른다. 다만 전체 빌드·`runall.sh` 전체 묶음·설치·게임 확인은 검수 세션이 한다. 여기에 없는 것은 고치지 않는다.

- 브랜치: 지금 폴더의 `fix/final2-7` 그대로(새로 만들지 않는다). 푸시·PR·병합·브랜치 바꾸기·`git stash`·`git add -A` 금지. 자기 파일만 골라 올린다.
- 단계 시험의 입력: `build\final2\fx4\base<단계>`(읽기만). `base12`는 14단계의 입력, `base18`은 19단계, `base19`는 20단계, `base22`는 23단계, `base23`은 24단계의 입력이다. 출력은 `build\final2\fix7` 아래에만 둔다.
- 번역 파일(`languages\*.csv`)과 모듈 txt는 모드 제작자의 파일이라 커밋하지 않는다. 시험이나 보고서에 번역 문장을 길게 옮기지 않는다(한 줄에 필요한 어절만).
- 손댈 수 있는 파일: 아래 항목이 적은 생성기와 그 시험, `tools/wbmerge/README.md`(14단계 설명 줄), `tools/build_complete.ps1`(14단계 설명 주석 줄), `docs/FEATURES.md`(83·90행 근처의 낱말), 보고서 `docs/final2/fix/FIX_REPORT_7.md`.

## 1. 항목

### A. 14단계 `tools/wbmerge/latefix.py`: 번역 고침(`FIX-5`)과 문자열 고침(`FIX-6`)

번역 원본은 8단계 오버레이의 `languages\en\*.csv`이고 13단계가 `languages\ko`로 복사한다. 오버레이는 git에 없으므로 14단계에서 규칙으로 고친다. 새 함수 `fix_translations(d, results)`가 `languages\en`과 `languages\ko` 두 폴더에 같은 규칙을 적용한다(지금 두 폴더는 내용이 같고, 고친 뒤에도 같아야 한다). 새 함수 `fix_strings(d, results)`는 `strings.txt` 한 줄을 고친다. 파일의 BOM(UTF-8 BOM 있음)·줄 끝(LF)·다른 줄은 그대로 둔다. 다시 돌려도 결과가 같아야 한다(이미 고친 줄은 `이미 적용됨`). 고칠 자리도 고친 자리도 못 찾으면 `SystemExit`로 멈추고, 여섯 파일의 계산이 모두 끝난 뒤에 쓴다(기존 `FIX-4`와 같은 방식). `main`에서 기존 세 함수 뒤에 부른다.

| ID | 지금 | 방법 |
| --- | --- | --- |
| `X3` | `quick_strings.csv`의 키 `qstr_{s0}^{s1}:_{re_player` 값이 `{s0}{s1}{reg3}(본대): {s2}(^)`라 전투 결과의 처치 목록에서 줄바꿈과 괄호가 어긋난다 | 값을 `{s0}^{s1}(본대): {reg3} ({s2})`로(같은 파일의 아군·적군 줄과 같은 꼴) |
| `X5` | 값이 `"`로 시작하면 엔진이 첫 따옴표를 먹어 `울프보드" 살해자 울프보드`로 보인다. `troops.csv` 38, `quick_strings.csv` 9, `game_menus.csv` 1, `game_strings.csv` 21, `dialogs.csv` 10줄(모두 79줄. 14단계 입력에서의 수는 뒤 단계가 더하는 줄만큼 다를 수 있으니 세어서 보고) | 이 다섯 파일에서 값이 `"`로 시작하는 줄마다: (가) 값 안에 `""`가 있고 `"`로 끝나면(`str_bookseller_3_rumor_9` 한 줄) 바깥 따옴표를 떼고 `""`를 `"`로 줄인다. (나) 아니면 첫 `"`와 그다음 `"`를 `'`로 바꾼다. 다른 파일(`uimain.csv`의 엔진 설정 값)은 건드리지 않는다 |
| `X7` | `game_strings.csv`의 `<TAB>`·`<F>`·`<W>`·`<A>`·`<S>`·`<D>`를 엔진이 꾸밈 표시로 먹어 키 이름이 빈칸이다(`str_msg_battle_won` 무리 10줄, `str_tutorial_failed`, `str_tutorial_training_ground_intro_message`) | 값에서 `<TAB>` → `Tab 키`(뒤에 이미 ` 키`가 있으면 `Tab`), 한 글자 키 `<X>` → `X`. `<TAB> 을 ` → `Tab 키를 `로 조사도 맞춘다. 결과에 `<영문자>` 꼴이 남으면 멈춘다 |
| `X9` | 같은 인물이 `실라 우자스`(부대 이름 등 대부분)와 `실라 유자스`(`troops.csv` 2줄, `game_strings.csv`·`quick_strings.csv`)로 갈린다. 원문은 Uzas | `실라 유자스` → `실라 우자스`(모든 csv). 조사는 받침 유무가 같아 그대로다 |
| `X1` | `strings.txt`의 `str_s5_begins_offensive {!}{s5}_begins_offensive`가 전황 알림에서 영어로 나온다(`{!}` 문자열은 번역 파일을 타지 않는다. 원본은 치트 때만 보이던 줄이고 10단계 기능 `전황 알림`이 일반 판에서도 보이게 했다) | `strings.txt`의 그 줄 값을 `{!}{s5}의_공세가_시작되었습니다.`로. 줄 수와 순서는 그대로. `port_features.py`와 `features.json`은 고치지 않는다 |

시험(`tools/wbmerge/test_latefix.py`): 입력 복사에 `languages\en\*.csv`를 더하고 `ko`로도 복사해(13단계와 같게) 다음을 단정한다. 고치기 전 `latefix.py`로 실패하는 것을 먼저 본다.

1. 다섯 파일에 `"`로 시작하는 값이 0줄, `game_strings.csv`에 `<영문자들>` 꼴 0건, `유자스` 0건, `X3` 줄이 정확한 값, `X1` 줄이 정확한 값.
2. 바뀐 줄 말고는 그대로(줄 수, 키, BOM, 줄 끝), `uimain.csv`는 바이트가 같다, `en`과 `ko`가 같다.
3. 두 번째 실행이 아무 파일도 바꾸지 않는다.
4. `X3` 키를 지운 입력에서 멈추고 csv와 `strings.txt`가 하나도 바뀌지 않는다.

### B. `tools/wbmerge/rtc_patch.py` — `V012` 조작 설정 맨 아래의 이름 없는 줄

- 지금: 조작 설정 화면 끝에 이름이 빈 빨간 `키가 지정되지 않음` 줄이 남는다. 원인은 엔진이 틀이나 저장된 키 파일에 칸이 없어도 늘 20칸을 그리는 것이다(키 파일이 없는 새 모듈 이름으로 켜도 같은 줄이 나왔다, 2026-12-12 18:36). (정정: 처음 지시서는 사용자 문서 폴더에 저장된 옛 20칸을 원인으로 적었으나 틀렸다. 고치는 방법은 같다.)
- 방법: 이름표에 20번 줄 `ui_custom_key_20|전장 지휘: (쓰지 않음)`을 더한다(`ui_lines()` 끝. 이름을 상수로 두고 까닭을 주석 한 줄로 적는다). `CUSTOM`·`CUSTOM_MAX`·틀 파일(`controls_ini`)은 그대로 19칸이다. 새로 설치한 사람에게도 이 이름의 줄이 나온다.
- 받아들이는 옛 꼴: `ui_src`가 20번 줄이 없는 지금 설치본(`fx4`)의 19줄도 알아보고 떼어 내야 한다. 기존 옛 꼴(`OLD_NAMES` 19·18·12줄)은 그대로 받는다.
- 시험(`tools/wbmerge/test_rtc.py` 1596·1602·1988행 근처): 이름표가 20줄이고 끝 줄이 위 글, 틀은 19칸. 지금 설치본 꼴(19줄)과 새 꼴(20줄)을 입력으로 준 경우 둘 다 받아 같은 결과를 낸다.

### C. `tools/wbmerge/dpl_ui.py` — `X6` 강화 조건 답 알림이 양피지 위에서 안 읽힌다

- 지금: 264행 근처 `display_log_message qstr_dpl_t_yes 16772710`(옅은 노랑), 266행 `qstr_dpl_t_no 16737877`. 두 알림 모두 양피지 화면·메뉴 위에 뜬다.
- 방법: 앞은 `{O.NOTE_NEWS}`, 뒤는 `{O.NOTE_BAD}`로.
- 시험(`test_dpl.py`): 강화 조건 화면(`TERMS`)의 알림 세 줄 색이 모두 어두운 색이라는 단정. 같은 파일에서 두 문구의 밝은 색을 단정하던 곳이 있으면 새 색으로 고친다.

### D. `tools/wbmerge/nfr_logic.py`·`nfr_patch.py`·`nfr_data.py` — `X4`, `X10`

**`X4` 전투 뒤 지위 점수 알림이 대화 화면에서 안 보인다**

- 지금: 승리·패배 메뉴 머리의 `nfr_battle`이 `nfr_add … 1`로 어두운 파랑 알림을 띄운다. 승리 메뉴는 곧바로 대화(붙잡은 적 영주, 구한 사람, 도와준 영주, 영지 수여)로 넘어가는 일이 많고 대화 화면 바탕은 어두운 나무판이라 글이 묻힌다. 한 색으로는 양피지와 나무판에서 다 읽히게 할 수 없다.
- 방법: 점수는 지금처럼 바로 반영하고 **알림만 지도로 돌아온 뒤**(밝은 색)에 낸다.
  1. `nfr_data.py`: 세력 칸에 `HOLD = 7`(전투 뒤 아직 알리지 않은 점수 변화의 합)을 더한다. 세력 칸은 `FB + FW * k`, `FW` = 16이고 0~6이 쓰이므로 7은 비어 있다. 아래 `assert`의 조건을 `FW >= HOLD + 1`도 담게 넓힌다.
  2. `nfr_logic.py` `nfr_add`: 넷째 매개변수가 2면 `HOLD`에 실제로 바뀐 값(`:l6`)을 더하고 알림·지위 비교(`SHOWN` 갱신 포함)를 하지 않는다. 0·1일 때는 지금과 같다. 알림과 지위 비교 부분은 파이썬 함수 하나로 떼어 아래 스크립트와 함께 쓴다(생성되는 `nfr_add`의 0·1 동작은 그대로).
  3. 새 스크립트 `nfr_tell`(`NAMES` 끝): 세력마다 `HOLD`를 읽어 0이 아니면 먼저 0으로 비우고, `nfr_off`가 0이면 지금 점수를 합계로 써서 같은 알림(밝은 색)과 지위 비교를 한다. `reg0`~`reg2`를 `SAVE`·`LOAD`로 보존한다.
  4. `nfr_battle`의 `nfr_add` 호출 두 곳의 넷째 값을 1 → 2로.
  5. `nfr_patch.py`: `nfr_tell` 호출을 지도에서 한 시간마다 도는 `dfes_tick`의 끝(`TAIL`)에 붙인다. 먼저 23단계 입력의 `dfes_tick` 끝에 조건 연산이 블록 밖에 있어 호출이 건너뛰어지는 일이 없는지 본다(있으면 멈추고 `NEEDS_CONTEXT`). 새 단순 트리거는 만들지 않는다.
  6. `nfr_gift`(마을·도시 메뉴의 기부)와 퀘스트의 색 처리는 그대로다.
- 옛 세이브의 `HOLD`는 0이라 아무 일도 없다.
- 시험(`test_nfr.py`): 281·1142·1276·1352·1704행 근처의 관련 단정을 새 동작으로 고치고 더한다. 전투 직후 점수는 올랐고 알림은 0줄, `dfes_tick`(또는 `nfr_tell`)을 돌리면 밝은 색 한 줄, 다시 돌리면 0줄. 두 전투가 이어지면 합친 값으로 한 줄. 지위가 바뀌면 `nfr_tell` 때 기록 줄과 창이 하나씩. 기부·퀘스트·선물의 색은 지금과 같다. `reg0`~`reg2` 보존.

**`X10` 치트 `영웅 부대 부르기`가 거점 안의 부대를 못 옮기고도 옮겼다고 한다**

- 지금: `nfr_cheat_move`(90행 근처)가 `party_relocate_near_party :l1 p_main_party 3`만 한다. 도시·성에 들어가(붙어) 있는 부대는 그대로 남는다.
- 방법: 옮기기 바로 앞에 붙어 있으면 떼는 연산을 넣는다: `party_get_attached_to :l9 :l1`, `try_begin`, `ge :l9 0`, `party_detach :l1`, `end_try`. `:l9`이 이 스크립트에서 쓰이는 번호면 빈 번호로 바꾼다. 연산 이름이 조립기(`pf_hooks.assemble`)에 없으면 `NEEDS_CONTEXT`.
- 시험(`test_nfr.py` `cheat_move`): 거점에 붙은 부대 사례를 더한다(떼어진 뒤 옮겨짐). 해석기에 `party_detach`가 없으면 `test_oso.py`의 해석기에 그 뜻대로 더하고, 그 해석기를 쓰는 시험을 한 번씩 돌린다.

### E. 낱말

| ID | 파일 | 방법 |
| --- | --- | --- |
| `X2` | `tools/wbmerge/tweaks.json` 29·30·34행, `tools/wbmerge/omcs_ui_cmd.py` 27행 `dt_sk`, `tools/wbmerge/omcs_growth.py` `TEXTS`의 능력 이름과 43행 주석, `docs/FEATURES.md` 83·90행 근처, 시험 `test_omcs_growth.py` 255행 | 게임 화면의 이름에 맞춰 `통솔` → `지도력`, `카리스마` → `매력`. 조사도 맞춘다. `tools/pctf/`(명세의 옛 키), `test_oso.py`의 출력문, `omcs_probe*.py`는 그대로 둔다. 이름이 길어져 화면 폭을 넘지 않는지 기존 폭 단정으로 본다 |
| `X8` | `tools/wbmerge/menu_group.py` 36행 `town_open`, 시험 `test_menu_group.py` 177행 | `모드 기능을 연다. (보석 꺼내기, 기부, 병영)` → `모드 기능을 연다.`(성 메뉴도 같은 문구를 쓰는데 성에는 없는 기능을 말한다) |

## 2. 끝내기

1. 항목마다 시험을 먼저 고쳐 실패를 보고, 고친 뒤 통과를 본다. `tools/wbmerge/runall.sh`의 줄과 같은 인자로 `test_latefix`, `test_rtc`, `test_dpl`, `test_nfr`, `test_omcs_growth`, `test_menu_group`, `test_ptw_tweaks`(`tweaks.json`을 읽는 시험)를 돌린다.
2. `docs/final2/fix/FIX_REPORT_7.md`: 항목 표(상태·커밋·고치기 전 실패·고친 뒤 결과), 새 레코드(스크립트 `nfr_tell`, 세력 칸 `HOLD`), 게임에서 볼 것, 새로 본 것, 하지 않은 것.
3. 커밋은 다섯 묶음(A~E)과 보고서로 나눈다. 머리 `fix(final2-7): <묶음> - <요약>`.

## 출처

- 게임 확인 관찰: `build/final2/g6/obs2.md`(git 제외), 저장소 요약은 `docs/final2/work/G6_OBS.md`
- 공통 규칙: `docs/final2/fix/FIX_COMMON.md`
