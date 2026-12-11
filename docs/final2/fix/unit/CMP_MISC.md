# 수정 지시서 단위 파일 — CMP_MISC

- 기준 빌드: `build\er2`(모듈 txt는 `build\er2\module`, 단계별 산출물은 `build\er2\<단계>`, 단계 시험 입력은 `build\er2\base14`~`base22`). 읽기만 했다.
- 임시 스크립트와 출력: `build\final2\g4\tmp_CMP_MISC\`(`dec.py`, `probe.py`·`probe.out`, `probe2.py`·`probe2.out`, `probe3.py`, `probe4.py`·`probe4.out`, `cm_mut.out`, `menu_bandit_lair.txt`, `mst_bandit_lair.txt`, `menus_u17.txt`, `probe5.py`). 증거를 만든 도구일 뿐이다. 통과 조건에는 쓰지 않는다(통과 조건은 저장소의 시험 단정이나 저장소 파일에 대한 명령이다).
- 옛 확인 출력(G1b, 그 뒤 단위 파일이 바뀌지 않음: `git log`의 마지막 변경 `baae875` 2026-12-07): `build\final2\g1b\scratch\CMP_MISC\`의 `tick_probe.out`, `pf_run.log`, `cm_mut.py`.
- 줄 번호는 2026-12-12의 `docs/final2-review` 브랜치 기준이다. 문서 줄은 고치기 전에 다시 연다.
- 적용 차례: 1절은 지시서 1에서 X 단위 뒤·BLD 단위 앞, 2절은 지시서 2의 맨 끝(RTC·SAI·DPL·NFR·OSO2·PCTF2 뒤), 3절은 지시서 3에서 PCTF2 뒤·BLD 앞에 적용된다. 각 항목의 `지금`과 '고치기 전' 상태는 앞 차례 항목이 모두 적용된 뒤가 기준이다. 앞 차례 항목이 같은 파일을 먼저 고친 곳은 줄 번호가 밀려 있을 수 있으므로 인용한 글·이름으로 찾는다: `tools/wbmerge/port_features.py`(X 단위가 `:47`·`:49`를 먼저 고침), `tools/wbmerge/runall.sh`·`chain.py`·`test_build_tools.py`와 시험 파일들의 기본 입력 줄(BLD 단위, 지시서 1), `tools/wbmerge/test_sai.py`(SAI 단위 `SAI-T04`, 지시서 1), `tools/wbmerge/dpl_patch.py:181~183`(DPL 단위 `R2-WB03`·`R2-WB24`, 지시서 2), `tools/pctf/`의 파일(PCTF2 단위, 지시서 2).
- 고치지 않는 문서: `docs/final2/`(시나리오·원장·화면 목록)와 지난 기록 폴더(`docs/final/`·`docs/archive/`·`docs/review/`·`reports/`). 날짜가 붙은 확인·구현 기록 줄은 덮어쓰지 않고 끝에 날짜와 함께 덧붙인다.

## 1. 코드

적용 순서: `CMP-C01` → `CMP-T01` → `CMP-T02` → `MISC-X01` → `MISC-T01` → `MISC-C02` → `MISC-T03` → `MISC-C01` → `MISC-C03` → `MISC-T02` → `MISC-U01` → `MISC-C05` → `MISC-T04`. (2절의 `V057`은 `CMP-C01` 뒤, `U19-다`·`R2-WC18`은 `MISC-C05` 뒤, `V097`·`U15`는 `MISC-U01` 뒤에 한다.)

### CMP-C01 (하) 모드 선택지가 하나도 없는 빌드 조합에서 21단계가 멈춘다
- 묶음: 코드
- 원장·시나리오: CMP-L05, 없음
- 지금: `tools/wbmerge/camp_menu.py:96~98` — 옮길 모드 선택지(`MODS_OPTS`, `:30~31`)가 입력에 하나도 없으면 `PortError('…모드 선택지가 하나도 없다')`로 멈춘다. 21단계는 `tools/build_complete.ps1:296~297`에서 스위치 없이 늘 돈다. 그래서 모드 선택지를 만드는 단계를 모두 뺀 조합(`-NoPctf -NoUis -NoQualisStack -NoOso` + 빈 기능 목록, `docs/final2/work/FINDINGS.md:325`)에서 전체 빌드가 멈춘다.
- 증거: `camp_menu.py:96~98` 인용. 그 조합의 20단계 출력이 기준 빌드에 없어 전체 빌드로는 돌리지 않았다(전체 빌드 금지). 만든 입력으로 보는 길은 `CMP-T02`의 (가) 사례다.
- 바라는 동작: 그 조합에서도 빌드가 끝난다. 야영 `행동을 취하기` 메뉴에는 `이름, 깃발, 복장을 바꾼다.` 줄만 생기고 `모드 기능을 연다.` 줄은 없다.
- 방법: `:96~98`의 멈춤을 없앤다. `mods_here`가 비면 `:111`의 `entry`에서 `mno_camp_mods_open`을 뺀다. `:120~123`은 그대로 돌려 `menu_camp_mods`를 돌아가기 한 줄짜리로 만든다(여는 줄이 없어 닿지 않는 메뉴). 메뉴를 늘 둘 만드는 까닭: 모드 선택지가 있든 없든 21단계가 더하는 메뉴 수(둘)를 같게 두려는 것이다(세이브가 메뉴 번호를 담는다 — `tools/wbmerge/nfr_data.py:109`의 `BACK` 칸. 단계 스위치로 앞 단계를 뺀 빌드의 메뉴 번호가 기준 전체 빌드와 다른 것은 지금도 그렇고, 이 항목이 바꾸지 않는다). 머리말 `:13`에 '하나도 없으면 여는 줄을 넣지 않는다'를 적는다. `:124`(메뉴 수 + 2)와 `:139`(출력 줄)는 그대로.
- 미치는 곳: 함께 고칠 곳 — `tools/wbmerge/test_camp_menu.py`(`CMP-T02` (가) 사례). 건드리지 말 곳 — `:91~95`·`:99~100`의 다른 멈춤, `tools/build_complete.ps1:295~297`(주석 '빠진 모드의 선택지는 건너뛴다'는 그대로 맞다). 22·23단계는 이 조합에서 건너뛴다(`build_complete.ps1:298`·`:305`의 `-NoOso` 조건)이라 `menu_camp_mods`에 줄을 끼우는 `nfr_patch.py:28`·`:193`과 부딪치지 않는다. 같은 파일: `V057`(2절). 적용 순서 `CMP-C01` → `V057`.
- 통과 조건: `test_camp_menu.py`에 더하는 `CMP-T02` (가) 사례 — 지금 코드에서는 `CM.build`가 `PortError`를 내 거짓, 고친 뒤에는 `r['mods'] == []`, 행동 메뉴에 `mno_camp_mods_open` 없음, `menu_camp_mods`의 선택지가 `['mno_camp_mods_back']`, 메뉴 수 = 입력 + 2. 기본 빌드에서는 21단계 출력 `menus.txt`가 고치기 전과 바이트 단위로 같다(`V057`을 넣기 전 시점에 `py -I -X utf8 tools/wbmerge/camp_menu.py build\er2\base20 <새 폴더>` 뒤 `build\er2\21_menu\menus.txt`와 비교).
- 게임 확인: 없음(기본 빌드에서는 닿지 않는 조합)
- 세이브·번호: 새 레코드 없음. 메뉴 둘은 지금처럼 목록 끝. 옛 세이브와 무관.

### CMP-T01 (중) 돌아가는 곳을 하위 메뉴로 바꾸는 갈래가 시험되지 않는다
- 묶음: 코드
- 원장·시나리오: CMP-L04, 없음
- 지금: `camp_menu.py:103~106`의 `moved()`가 옮긴 선택지 결과의 `jump_to_menu menu_camp_action`을 하위 메뉴로 바꾼다. 시험의 기대값은 `test_camp_menu.py:114` `want = [idx if j == cidx else j for j in jumps(b[3])]`인데, 입력(`base20`)의 옮긴 선택지 16개 결과에는 그 이동이 하나도 없다(`:118~119` 주석도 그렇게 적는다). 기대값이 늘 원래 값 그대로라 교체가 빠져도 통과한다.
- 증거: `build\final2\g4\tmp_CMP_MISC\cm_mut.out` — `moved()`의 교체식을 `list(o[3])`로 바꾼 사본으로 `test_camp_menu.py`를 `build\er2\base20`에 돌린 결과가 `결과: 통과`, `exit=0`(돌린 스크립트 `build\final2\g1b\scratch\CMP_MISC\cm_mut.py`).
- 바라는 동작: 교체가 빠지거나 다른 메뉴로 가게 바뀌면 시험이 실패한다.
- 방법: `test_camp_menu.py` 3절 뒤에 4절 `돌아가는 곳 바꾸기(만든 입력)`를 더한다. `copy()`로 만든 입력의 `menu_camp_action` 선택지 줄을 `CM.parse_opts`로 읽어, 모드 쪽 하나(`mno_pf_sort_party`. 입력에 없으면 `CM.MODS_OPTS` 가운데 있는 첫 것)와 이름 쪽 하나(`mno_action_rename_party`)의 결과 끝에 `jump_to_menu menu_camp_action` 연산을 하나씩 붙이고 `CM.opt_line`으로 다시 쓴다. `CM.build` 뒤 출력에서 두 선택지 결과의 마지막 이동이 각각 `menu_camp_mods`·`menu_camp_names`의 번호이고 나머지 연산이 입력과 같은지 단정한다.
- 미치는 곳: `tools/wbmerge/test_camp_menu.py`만. 같은 파일: `CMP-T02`, `V057`(`:81~82`·`:118~119`를 고침). 적용 순서 `CMP-T01` → `CMP-T02` → `V057`.
- 통과 조건: 새 시험 절 `4. 돌아가는 곳 바꾸기`의 두 단정(모드 쪽·이름 쪽)이 고치지 않은 생성기로 통과한다: `py -I -X utf8 tools/wbmerge/test_camp_menu.py build\er2\base20` → `결과: 통과`. 지금 거짓인 검사 — `grep -c "돌아가는 곳 바꾸기" tools/wbmerge/test_camp_menu.py`가 0보다 크다(지금 0). 변이 확인(손으로 해 보고 보고서에 적는다. 저장소에 남기지 않는다): `camp_menu.py` 사본에서 `moved()`의 교체식을 `list(o[3])`로 바꾸고 그 사본을 불러 시험을 돌리면 4절이 실패한다(지금 시험은 그 사본에서도 통과한다 — 위 증거).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험만)

### CMP-T02 (하) 21단계 생성기의 멈춤 갈래 다섯에 시험이 없다
- 묶음: 코드
- 원장·시나리오: CMP-L05, 없음
- 지금: 시험 3절(`test_camp_menu.py:120~142`)은 이미 적용된 입력, 이름 선택지 0개, 모드 일부만 있음, 출력이 입력과 같음 넷만 본다. `camp_menu.py:87~88`(머리 줄 구조), `:91~93`의 '둘 이상' 쪽, `:94~95`(같은 모드 선택지 둘 이상), `:96~98`(모드 선택지 0개), `:99~100`(새 선택지 이름이 이미 있음)은 닿는 사례가 없다.
- 증거: `grep -c "하나도 없다\|둘 이상 있다\|이름이 이미 있다\|머리 줄 구조" tools/wbmerge/test_camp_menu.py` → `0`(2026-12-12 실행).
- 바라는 동작: 앞 단계가 바뀌어 선택지가 겹치거나 구조가 달라지면 21단계가 멈춘다는 것을 시험이 지킨다.
- 방법: 3절에 사례를 더한다(모두 `copy()`로 만든 입력의 `menus.txt`를 고쳐 `refuses()`로 확인, `test_camp_menu.py:58~63`). 선택지를 하나 더 붙이는 (나)(다)(라)는 머리 줄 끝의 선택지 수도 1 늘린다: 늘리지 않으면 `camp_menu.py:87~88`의 머리 줄 구조 검사가 `:91~100`의 선택지 검사보다 먼저 걸려 기대한 사유가 나오지 않는다.
  - (가) 모드 선택지 0개: 선택지 줄에서 `CM.MODS_OPTS`에 든 것을 모두 뺌(머리 줄 끝의 수도 맞춤). `CMP-C01` 뒤의 기대는 '멈추지 않음'(통과 조건은 `CMP-C01`에 적은 대로).
  - (나) 같은 모드 선택지 둘: `mno_action_uis` 선택지를 한 번 더 붙이고 머리 줄의 수 + 1 → 사유에 `모드 선택지가 둘 이상`.
  - (다) 이름 선택지 둘: `mno_action_modify_banner`를 한 번 더 붙이고 머리 줄의 수 + 1 → 사유에 `mno_action_modify_banner가 2개`.
  - (라) 새 선택지 이름이 이미 있음: 아무 선택지나 복사해 이름을 `mno_camp_mods_x`로 바꿔 붙이고 머리 줄의 수 + 1 → 사유에 `새 선택지 이름이 이미 있다`.
  - (마) 머리 줄 구조: 선택지 줄은 그대로 두고 머리 줄 끝의 선택지 수만 실제보다 1 크게 → 사유에 `머리 줄 구조`.
- 미치는 곳: `tools/wbmerge/test_camp_menu.py`만. 같은 파일: `CMP-T01`, `V057`.
- 통과 조건: 위 다섯 사례의 단정. 지금 거짓인 검사 — 위 `grep -c`가 0보다 크다(지금 0). (가)는 `CMP-C01`을 고치기 전에는 거짓.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험만)

### MISC-X01 (하) 번역 줄 고침 함수의 오류 문구가 다른 표를 가리키고, 건너뛸 때 말이 없다
- 묶음: 코드
- 원장·시나리오: MISC-L08, 없음
- 지금: `tools/wbmerge/port_features.py:838` `fix_ko_terms(dst, out, table)`는 표 이름을 받지 않는다. `:858`의 오류 문구가 늘 `pf_settings.VASSAL_KO 확인`이라, `:765`가 넘긴 `ENCOUNTER_KO`(`:173~176`)의 줄이 달라 멈출 때도 엉뚱한 표를 가리킨다. 입력에 `languages\en`이 없으면 `:842~843`이 `dict(skipped=…)`만 돌려주고 화면 출력(`:908~915`)에는 아무 줄도 없다.
- 증거: `port_features.py:858`·`:842~843`·`:908~915` 인용(돌려 볼 것 없이 문구가 고정 문자열).
- 바라는 동작: 멈출 때 봐야 할 표 이름이 나온다. 문구 고침을 건너뛰면 빌드 출력에 한 줄이 남는다.
- 방법: `fix_ko_terms(dst, out, table, name)`으로 인자를 더해 `:858`의 끝을 `f'{name} 확인'`으로, `:862~863`의 사유 앞에도 `name`을 붙인다. 부르는 곳 `:764`는 `'pf_settings.VASSAL_KO'`, `:765`는 `'port_features.ENCOUNTER_KO'`를 넘긴다. 건너뜀은 함수 안에서 찍지 않고 `main()`의 `:911~913` 뒤에서 `log`의 `ko_terms`·`ko_encounter`에 `skipped`가 있으면 `  문구 고침 건너뜀(<키>): 입력에 languages/en 없음` 한 줄씩 찍는다(시험이 `port()`를 여러 번 불러도 출력이 늘지 않게).
- 미치는 곳: 함께 고칠 곳 — `port_features.py:764`·`:765`·`:838~863`, `main()`. 시험 `test_port_features.py:273~275`는 사유의 `번역 줄이 예상과 다르다`만 보므로 그대로 통과한다. 건드리지 말 곳 — `:909`·`:911`의 `pandol 기능:` 출력(빌드 단계 이름, `U15`에서 그대로 두는 줄). 같은 파일: `MISC-T01`(시험 쪽), `U15`(주석 없음). 적용 순서 `MISC-X01` → `MISC-T01`.
- 통과 조건: `MISC-T01`의 ④ 사례(전투 진입 문구를 제3의 문구로 바꾼 입력 → 사유에 `port_features.ENCOUNTER_KO`)가 지금은 거짓(`VASSAL_KO`가 나옴), 고친 뒤 참.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(빌드 도구의 출력 문구)

### MISC-T01 (중) pandol 이식 시험이 실패하고, 전투 진입 문구 수정을 단정하는 줄이 없다
- 묶음: 코드
- 원장·시나리오: MISC-L08, MISC-G10·MISC-G11
- 지금: `tools/wbmerge/test_port_features.py:258~263`은 `ps.VASSAL_KO`의 파일만 돌며 표 밖의 줄이 바뀌면 실패로 본다(`:263`). `port_features.py:765`가 `ENCOUNTER_KO`로 `game_menus.csv`의 `menu_simple_encounter`·`menu_join_battle` 두 줄을 바꾸므로 시험이 실패한다. 시험에 `ENCOUNTER_KO`·`ko_encounter`를 가리키는 줄이 없다. 이 시험은 `tools/wbmerge/runall.sh`에 없고 `HANDOFF.md:53`은 '통과(약 5분)'로 적혀 있다.
- 증거: `build\final2\g1b\scratch\CMP_MISC\pf_run.log` 끝 세 줄 — `실패: 099 game_menus.csv: 표에 없는 줄이 바뀜 ['menu_simple_encounter', 'menu_join_battle']`, `결과: 실패 1건`, `exit=1`. `grep -c "ENCOUNTER_KO\|ko_encounter" tools/wbmerge/test_port_features.py` → `0`. (다시 돌리지 않은 까닭: 한 번에 약 5분 30초이고 두 파일의 마지막 변경이 그 기록보다 앞이다.)
- 바라는 동작: 시험이 통과하고, 전투 진입 문구 두 줄의 자리(`아군 {reg10}`·`적군 {reg11}`, `{s2}`가 `{s1}`보다 앞)가 바뀌면 시험이 잡는다.
- 방법: `test_port_features.py`에서
  - ① `:258~263`의 순회 대상을 `ps.VASSAL_KO`와 `pf.ENCOUNTER_KO`를 파일별로 합친 표로 바꾼다(같은 `game_menus.csv`에 두 표의 키가 있다).
  - ② `:256` 옆에 `sorted(log['ko_encounter']['fixed']) == ['menu_join_battle', 'menu_simple_encounter']` 단정.
  - ③ 출력 `game_menus.csv`의 `menu_simple_encounter` 줄에 `아군 {reg10}명이 적군 {reg11}명`이 있고, `menu_join_battle` 줄에서 `{s2}`의 자리가 `{s1}`보다 앞인지 단정.
  - ④ `:270~275`와 같은 꼴로, `menu_simple_encounter` 줄을 제3의 문구로 바꾼 입력 → `PortError`, 사유에 `번역 줄이 예상과 다르다`와 `port_features.ENCOUNTER_KO`(`MISC-X01`).
  - ⑤ `HANDOFF.md:53`의 '`build\fin12` 입력으로 통과(약 5분)'를 고친 뒤 실제로 돌린 빌드·날짜·걸린 시간으로 바꾼다(지금은 사실이 틀린 줄). 묶음 편입은 이 항목이 하지 않는다: 같은 지시서 1의 뒤 차례 `BLD-T02`가 `--quick` 판을 `runall.sh`에 넣고(`run port_features … "$B/09_pctf" --quick`), 전수 판(`--quick` 없음, 약 5분 30초)만 묶음 밖에서 손으로 돌리는 것으로 둔다. 그 줄의 묶음 서술도 `BLD-T02`가 적는다.
- 미치는 곳: 함께 고칠 곳 — `test_port_features.py:256~275`, `HANDOFF.md:53`(위 ⑤의 사실만). 건드리지 말 곳 — `tools/wbmerge/runall.sh`(묶음 편입은 `BLD-T02`가 한다), `port_features.py:173~176`의 문구(게임에서 `MISC-G10` 통과: `build\final2\logs\G2_obs.md` 87행 `아군 634명이 적군 911명과`). 같은 파일: `U15`(`:232`·`:251`). 적용 순서 `MISC-X01` → `MISC-T01` → `U15`.
- 통과 조건: `py -I -X utf8 tools/wbmerge/test_port_features.py "build\er2\09_pctf"` — 지금 `exit=1`(위 증거), 고친 뒤 `결과: 통과`·`exit=0`. 끝에 `--quick`을 붙여도 같다: `--quick`은 기능별·전체 이식(2·3절)만 건너뛰고(`test_port_features.py:837~848`), 이 항목이 고치는 번역 줄 단정이 든 `design_tests`(`:201~279`, 부르는 곳 `:875`)는 그대로 돈다. 그래서 `BLD-T02`가 묶음에 넣는 `--quick` 판도 이 항목이 들어간 뒤에야 `exit=0`이다.
- 게임 확인: `MISC-G11`(수정 전 안 봄, `docs/final2/work/G2_SCN_STATUS.md:168`) — 지도에서 싸우는 두 부대에 접근해 합류 메뉴의 두 부대 이름이 돕는 쪽·맞서는 쪽 자리에 맞게 나오는지. `MISC-G10`은 수정 전 통과라 다시 볼 필요 없음.
- 세이브·번호: 해당 없음(시험과 문서)

### MISC-C02 (하) 도적 소굴 전투의 경험치가 전투 배율이 아니라 전투 외 배율로 들어간다
- 묶음: 코드
- 원장·시나리오: MISC-L01, MISC-G13
- 지금: 전투 표식 `ptw_battle_flag`는 `tools/wbmerge/tweaks.json:48`의 `battle_xp_pct` 훅 둘 — `count_mission_casualties_from_agents`의 `party_clear p_player_casualties` 앞, `party_give_xp_and_gold`의 `call_script calculate_main_party_shares` 앞 — 에서만 선다. 기준 빌드에서 표식을 쓰는 곳은 이 둘과 `ptw_tick`·`wse_savegame_loaded`뿐이다(`dec.py … find ptw_battle_flag`). 도적 소굴 전투는 두 스크립트를 부르지 않는다:
  - 전투 틀 `mst_bandit_lair`(`build\er2\module\mission_templates.txt:2731`, 트리거 44개)에 `count_mission_casualties_from_agents` 호출이 없다. 전투는 트리거 #18(결과에서 `party_set_slot g_encountered_party 8 2` 뒤 `finish_mission`)이나 #7(보물 소굴)로 끝난다(`tmp_CMP_MISC\mst_bandit_lair.txt` 561~595행·216~224행).
  - 끝나면 메뉴 `menu_bandit_lair`(`menus.txt:531`)로 돌아온다. 머리 블록은 소굴 칸 8의 값(0 = 공격 전, 1 = 공격했고 못 이김, 2 = 이김)으로 글만 고르고, 선택지 `mno_leave_victory`·`mno_leave_defeat`도 `party_give_xp_and_gold`를 부르지 않는다(`tmp_CMP_MISC\menu_bandit_lair.txt`).
  - 그래서 다음 추적(`ptw_tweaks.py:174`)이 전투 외 배율을 고른다.
- 증거: `build\final2\logs\G2_obs.md` 611행(설치본 읽기 판정)과 위 두 해독 파일. `py -I -X utf8 build\final2\g4\tmp_CMP_MISC\dec.py build\er2\module find ptw_battle_flag` 출력: `script party_give_xp_and_gold`, `script count_mission_casualties_from_agents`, `script wse_savegame_loaded`, `script ptw_tick` 넷뿐(메뉴·전투 틀 없음).
- 바라는 동작: 전투 경험치 %를 300으로 두고 소굴 전투를 치르면, 그 전투에서 얻은 경험치가 다음 한 시간 추적에서 전투 배율(300%)로 보정된다. 소굴 메뉴를 열기만 하고 공격하지 않고 떠나면 표식이 서지 않는다.
- 방법: `tweaks.json:48`의 `battle_xp_pct` 훅 목록에 하나를 더한다 — `{"type": "before", "menu": "menu_bandit_lair", "op": "party_stack_get_troop_id :l2 g_encountered_party 0", "custom": ["gt $V 0", "!party_slot_eq g_encountered_party 8 0", "assign ptw_battle_flag 1"]}`. 자리와 까닭:
  - 표식은 전투가 끝나 소굴 메뉴가 다시 그려질 때 선다(칸 8이 1 또는 2). 전투 틀 트리거에는 훅을 걸 수 없고(`ptw_tweaks.py:486`·`:518~525`: 대상은 스크립트·메뉴 머리 블록·화면·단순 트리거뿐), 메뉴 선택지 결과에도 걸 수 없다. 메뉴 머리 블록 훅은 이미 쓰는 방식이다(`tweaks.json:44~46` `menu_center_improve`).
  - 기준 연산 `party_stack_get_troop_id :l2 g_encountered_party 0`은 11단계 입력(`build\er2\10_features\menus.txt`의 `menu_bandit_lair` 머리 블록 17번 연산)과 끝 모듈(18번 연산)에 각각 정확히 1개다(`awk`로 머리 블록만 잘라 `grep -c` → `1`). 전리품을 본 뒤의 갈래(`eq loot_screen_shown 1`)가 아닌 쪽의 첫 연산이라 전투 직후 한 번은 반드시 지난다.
  - 지도 시간은 전투 중에 흐르지 않고 추적(`ptw_tick`)은 지도에서만 돌므로, 메뉴에서 세운 표식은 다음 추적까지 남아 그 전투의 증가분에 걸린다. 머리 블록이 여러 번 돌아도 값은 1 그대로다.
  - `gt $V 0`은 다른 두 훅과 같은 꼴(옛 세이브의 0 값에서는 세우지 않음).
- 미치는 곳: 함께 고칠 곳 — `tools/wbmerge/tweaks.json:48`, `docs/pendor-tweaks-design.md:532`(표식이 서는 곳 서술에 도적 소굴 메뉴를 더함)·`:538`(한계 줄은 그대로 맞음), 시험은 `MISC-T03`. 생성 결과에서 바뀌는 레코드 — `menus.txt`의 `menu_bandit_lair` 머리 줄(연산 5개 늘어남: `try_begin`·조건 둘·`assign`·`end_try`). 건드리지 말 곳 — 15단계가 같은 머리 앞에 붙이는 `call_script qgp_sync`(`qualis_stack.py:51`·`:397~399`, 맨 앞에 끼우므로 부딪치지 않음), 19단계 RTC가 다시 고치는 `count_mission_casualties_from_agents`. `test_ptw_tweaks.py:762~801`은 로그의 훅 대상 메뉴를 스스로 모아 '보정 블록을 빼면 원본과 같다'를 보므로 그대로 통과한다. 같은 파일: 없음(`tweaks.json`은 이 항목만).
- 통과 조건: `MISC-T03`이 더하는 단정 `MISC-T03: battle_xp_pct 표식 블록 셋`(훅 대상에 `menu:menu_bandit_lair`가 있고, 소굴 칸 8이 1·2일 때만 표식이 선다)과 `MISC-T03: 표식 블록의 기준 연산` — 지금은 블록이 둘뿐이라 거짓, 고친 뒤 참. 저장소 파일 검사: `grep -c "menu_bandit_lair" tools/wbmerge/tweaks.json` → 1(지금 0). `py -I -X utf8 tools/wbmerge/test_ptw_tweaks.py build\er2\10_features`가 통과한다(`:785~801`의 '보정 블록을 빼면 원본과 같다'가 새 메뉴 훅에도 걸린다).
- 게임 확인: `MISC-G13` — 전투 300%·전투 외 100%로 두고 소굴 전투 뒤 한 시간의 경험치 변화가 전투 배율(대상별 %와 곱)인지. 소굴을 열고 공격하지 않고 떠난 뒤의 한 시간은 전투 외 배율인지도 함께.
- 세이브·번호: 새 레코드 없음(기존 메뉴 머리 블록에 연산만 더함, 기존 변수 `ptw_battle_flag` 사용). 옛 세이브에서 `ptw_battle_xp_pct`가 0이면 세우지 않는다.

### MISC-T03 (하) '전투가 끝남 → 표식 → 다음 추적이 전투 배율'을 이어서 보는 시험이 없다
- 묶음: 코드
- 원장·시나리오: MISC-L01, 없음
- 지금: 추적 시험은 표식을 손으로 넣는다(`tools/wbmerge/test_ptw_tweaks.py:475` `V['ptw_battle_flag'] = 1`). 시험 파일의 `5. 보정 블록 해석` 절은 직접 쓴 블록을 건너뛰고(`:937~938`), 6절의 사례 표(`:968~974`)에 `battle_xp_pct`가 없다. 훅 대상 이름은 시험 파일에 나오지 않는다.
- 증거: `grep -c "count_mission_casualties_from_agents\|party_give_xp_and_gold" tools/wbmerge/test_ptw_tweaks.py` → `0`. `grep -n battle_xp_pct` 결과는 `:472`·`:477`·`:881` 셋(추적 값과 채움 칸).
- 바라는 동작: 훅이 빠지거나 표식을 세우는 조건이 바뀌면 시험이 실패한다.
- 방법: 두 자리에 더한다. 6절(`main()` 안 `:966~984`)에는 넣지 않는다: 6절이 쓰는 `run_ops`는 조건 연산 `party_slot_eq`를 모르고, 추적을 돌리는 `tick`·`troop`·`fresh`는 9절 `audit5()`(`:354~`) 안의 지역 함수라 6절에서 부를 수 없다.
  - (가) 기준 연산 단정 — `main()`의 '보정 블록을 넣은 역순으로 빼는' 순회(`:785~794`) 안. `r['key'] == 'battle_xp_pct'`이고 감싸는 훅이 아닌 블록이면, 그 줄(`:786`)이 잡은 빼기 전의 `ops`에서 블록 바로 뒤 연산 `ops[r['at'] + r['n']]`을 `ph.sym(…, No, K)`로 읽어 사전 `after_bx[r['target']]`에 모은다(빼기 전이어야 한다: `at`은 넣을 때의 자리라, 같은 대상에 뒤에 들어간 다른 블록을 먼저 뺀 상태에서만 맞는다). 순회 뒤 단정 `MISC-T03: 표식 블록의 기준 연산`: `after_bx == {'script:count_mission_casualties_from_agents': 'party_clear p_player_casualties', 'script:party_give_xp_and_gold': 'call_script calculate_main_party_shares', 'menu:menu_bandit_lair': 'party_stack_get_troop_id :l2 g_encountered_party 0'}`(`battle_xp_pct`가 선택 목록 `keys`에 있을 때만 단정한다. 오른쪽 글은 `tweaks.json:48`의 `op` 글 그대로다. `ph.sym`이 같은 꼴의 글을 내는 것은 `:1017`·`:1026`이 이미 쓰는 방식).
  - (나) 표식 블록과 이어진 추적 — 9절 `audit5()`의 출처 배율 사례(`:471~478`의 `if 'ptw_battle_flag' in No['var']:` 갈래) 끝. 이 자리에서는 `blocks`(인자), `of()`(`:370~371`), 모듈 수준의 `mini`(`:111`), 지역 함수 `fresh`·`troop`·`tick`을 모두 쓸 수 있다.
    - 블록 꺼내기: `bx = {r['target']: blk for r, blk in of('battle_xp_pct')}`. 단정 `MISC-T03: battle_xp_pct 표식 블록 셋`: `sorted(bx) == ['menu:menu_bandit_lair', 'script:count_mission_casualties_from_agents', 'script:party_give_xp_and_gold']`.
    - 해석기에 더할 것: 작은 해석기 `mini`는 `party_slot_eq`를 모른다(모르는 연산은 `world` 콜백에 묻는다, `:167~170`). `mini`는 고치지 않고 `audit5()` 안에 콜백을 만드는 지역 함수 하나를 더한다 — `lair(v8)`이 돌려주는 `world(n, a, val, put)`는 `n == 'party_slot_eq'`이고 `val(a[1]) == 8`이면 `v8 == val(a[2])`를 돌려주고(부정 표식 `!`는 `mini`의 `step`이 뒤집는다, `:171`), 그 밖의 연산에는 `strict`(`:361~362`)처럼 `AssertionError`를 낸다. 스크립트 블록 둘은 `strict`로 돌린다(`try_begin`·`gt`·`assign`·`end_try`뿐이다).
    - 스크립트 둘: `V = fresh(ptw_battle_xp_pct=300)`으로 `mini(블록, V, No['var'], strict)` → `V['ptw_battle_flag'] == 1`. `fresh(ptw_battle_xp_pct=0)` → 0 그대로.
    - 소굴 메뉴: 배율 300에서 `lair(0)` → 표식 0, `lair(1)` → 1, `lair(2)` → 1. 배율 0·`lair(2)` → 0. 사례마다 `fresh()`로 새 `V`를 만든다(앞 사례의 표식이 남지 않게).
    - 이어서: `:472~473`과 같은 시작 상태를 새로 만든다 — `V = fresh(ptw_hero_xp_pct=200, ptw_train_xp_pct=50, ptw_battle_xp_pct=300)`, `T = {5: troop(True), 7: troop(False)}`, `tick(V, [5, 7], T)`(기준 잡기), `T[5]['xp'] += 100; T[7]['sxp'] += 100`. 손으로 표식을 넣지 않고 `mini(bx['menu:menu_bandit_lair'], V, No['var'], lair(2))`를 돌린 뒤 `tick(V, [5, 7], T) == [('xp', 5, 500), ('sxp', 7, 200)]`와 `V['ptw_battle_flag'] == 0`을 단정한다(`:476`과 같은 값). 같은 시작 상태를 다시 만들어 `lair(0)`으로 돌리면 `tick`이 `[('sxp', 7, -50)]`(전투 외 배율, `:474`와 같은 값)이다.
- 미치는 곳: `tools/wbmerge/test_ptw_tweaks.py`만. 같은 파일: `MISC-C01`, `MISC-C03`, `MISC-T02`, `MISC-U01`, `V097`, `U15`. 적용 순서는 1절 머리의 순서.
- 통과 조건: 새 단정 둘 — `MISC-T03: 표식 블록의 기준 연산`((가)), `MISC-T03: battle_xp_pct 표식 블록 셋`과 그 아래 표식·추적 사례((나)). 지금 거짓 — 소굴 메뉴 블록이 없어 두 단정이 실패한다(`MISC-C02` 전). 스크립트 둘의 표식 사례는 지금도 참이어야 한다(회귀 보호).
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험만)

### MISC-C01 (중) 영웅 경험치 보정분이 30,000을 넘으면 넘는 만큼 사라진다
- 묶음: 코드
- 원장·시나리오: MISC-L01·MISC-L02, MISC-G12
- 지금: `tools/wbmerge/ptw_tweaks.py:185`가 영웅(플레이어·동료)의 보정분 `:l7`을 `add_xp_to_troop :l7 :l2` 한 번으로 넣고 곧바로 `troop_get_xp`로 새 기준을 잡는다(`:185~186`). 저장소 문서는 이 연산이 한 번에 최대 30,000만 더한다고 적는다(`games/mount-blade-warband.md:112`, `docs/TROUBLESHOOTING.md:207`, `tools/pctf/pctf_const.py:89~91`의 `XP_ADD_MAX = 30000`). `ptw_tweaks.py`에는 30,000 처리가 없다(`grep -c "30000\|XP_ADD_MAX"` → `0`). 출처 배율은 대상별 배율에 곱해지므로(`:162~164`) 낮은 값에서도 닿는다.
- 증거: `build\final2\g1b\scratch\CMP_MISC\tick_probe.out`의 C 사례 — 전투 300%·대상별 100%·한 시간 증가 20,000에서 `add_xp_to_troop`의 인수가 `('xp', 0, 40000)`, `('xp', 5, 40000)`(30,000 초과). 시험의 해석기는 한도 없이 그대로 더한다(`test_ptw_tweaks.py:423~424`).
- 바라는 동작: 보정분이 30,000을 넘어도 계산한 만큼 다 들어간다(위 사례에서 +40,000).
- 방법: `:185`의 `'add_xp_to_troop :l7 :l2'`를 다음으로 바꾼다 — `:l7`이 30,000 이하(음수 포함)면 지금처럼 한 번, 넘으면 30,000 이하 조각으로 나눠 넣는다: `'try_begin', 'gt :l7 30000', 'try_for_range :l19 0 <XP_LOOP>', 'gt :l7 0', 'assign :l20 :l7', 'val_min :l20 30000', 'add_xp_to_troop :l20 :l2', 'val_sub :l7 :l20', 'end_try', 'else_try_begin', 'add_xp_to_troop :l7 :l2', 'end_try'`. 상수 `XP_ADD_MAX = 30000`과 `XP_LOOP = MUL_LIMIT // 100 // XP_ADD_MAX + 1`(= 667. `_scale`이 보정분을 `MUL_LIMIT / 100` = 20,000,000 이하로 묶으므로 667번이면 다 들어간다)을 `:66` 근처에 둔다. 지역 변수 `:l19`·`:l20`은 `tick_ops`가 쓰지 않는 번호다(지금 가장 큰 번호 `:l18`, `:174~175`). 한 번으로 넣는 갈래를 남기는 까닭: 30,000 이하에서 지금과 같은 동작을 그대로 두려고.
  - 시험 해석기(`audit5()` 안 `tick()`의 `world` 콜백에서 `add_xp_to_troop`을 흉내 내는 갈래, `test_ptw_tweaks.py:423~424`)는 양수 인수를 `min(값, 30000)`으로 잘라 더하게 바꾼다(엔진과 같게).
  - 사례를 더한다: 전투 300%·증가 20,000·표식 1 → 영웅 경험치 합 +40,000(기록은 `('xp', 0, 30000)`, `('xp', 0, 10000)`).
  - `:466~467`의 PTW-C07 단정(`len(rec) == 1 and … 0 < rec[0][2] <= LIM`)은 조각이 여럿이 되므로 '`xp` 기록의 합이 양수이고 `LIM` 이하, 조각마다 30,000 이하'로 바꾼다.
- 미치는 곳: 함께 고칠 곳 — `ptw_tweaks.py:185`·`:66` 근처, `test_ptw_tweaks.py:423~424`·`:466~467`, `docs/pendor-tweaks-design.md` 20절(`:537` 뒤에 '30,000을 넘는 영웅 보정분은 나눠 넣는다' 한 줄). 생성 결과에서 바뀌는 레코드 — `scripts.txt`의 `ptw_tick`(목록 끝의 자체 스크립트, 연산 수만 늘어남). 건드리지 말 곳 — 병사 스택 쪽 `party_add_xp_to_stack`(`:212`. 이 연산에 한 번 한도가 있는지는 저장소 문서에 기록이 없어 그대로 둔다. 게임 확인 때 함께 본다), 음수 보정분(한 번으로 넣는 지금 동작 그대로). 같은 파일: `MISC-C03`(`:162~164`), `V097`(`:18`·`:387`·`:664`), `U15`(`:52` 주석). 적용 순서 `MISC-C01` → `MISC-C03` → `V097` → `U15`.
- 통과 조건: 더한 사례 `MISC-C01: 전투 300%에 증가 20,000` — 해석기에 한도를 넣은 뒤 지금 생성기로는 합이 +30,000이라 거짓, 고친 뒤 +40,000으로 참.
- 게임 확인: `MISC-G12` — 전투 경험치 %를 2000으로 두고 큰 전투 한 번 뒤 한 시간을 보내 플레이어 경험치 증가분이 계산값과 같은지(30,000에서 잘리지 않음). 한도 30,000은 병종 공방 병종으로 잰 값이므로(`games/mount-blade-warband.md:112`) 영웅에서도 같은지는 이 시나리오로 확인한다. 같은 전투 뒤 병사 스택의 승급 가능 수도 적어 둔다(병사 쪽 `party_add_xp_to_stack`에 한 번 한도가 있는지 판정할 자료).
- 세이브·번호: 새 레코드 없음. 옛 세이브에서도 같은 스크립트가 돈다(값 0 의존 없음).

### MISC-C03 (하) 출처 배율과 대상별 배율의 곱이 계산이 감당하는 범위를 넘는다
- 묶음: 코드
- 원장·시나리오: MISC-L01·MISC-L02·MISC-L04, 없음
- 지금: `ptw_tweaks.py:162~164`의 `_mix`가 대상별 배율에 출처 배율을 곱해 100으로 나누고 아래쪽만 1로 묶는다. 둘 다 화면 최댓값 40000이면 곱은 16,000,000%다. `_scale`(`:132~140`)은 넘침을 막으려고 곱하기 전 증가분을 `MUL_LIMIT / (배율 − 100)`로 자르므로, 곱이 이만큼 크면 증가분이 125에서 잘려 그 위로는 얼마가 오르든 같은 보정분이 나온다.
- 증거: `tick_probe.out`의 D 사례 — 전투 40000% × 플레이어 40000%, 증가 100,000 → 보정분 19,999,875(= 125 × 15,999,900 / 100). 증가 125여도 같은 값이 된다.
- 바라는 동작: 두 배율의 곱은 40000%까지만 걸린다(설정 하나의 최댓값과 같은 범위). 그 안에서는 증가분에 비례한다.
- 방법: `_mix`의 끝 `val_max {v} 1` 뒤에 `val_min {v} 40000`을 더한다(상수는 `MIX_MAX = 40000`으로 `:66` 근처). 곱을 묶는 쪽을 고른 까닭: 문서만 고치면 화면에서 넣을 수 있는 값으로 뜻 없는 결과가 그대로 남는다. 화면의 입력 범위(각 1~40000)와 라벨은 바꾸지 않는다(라벨을 늘리면 `MISC-U01`의 왼쪽 끝 여유 104.5가 모자란다: 한글 10자 ≈ 87).
- 미치는 곳: 함께 고칠 곳 — `ptw_tweaks.py:162~164`, `docs/pendor-tweaks-design.md:537`('곱한 결과는 1 이상으로 묶는다' → '1 이상 40000 이하'), 시험 사례. 건드리지 말 곳 — `tweaks.json:48~49`의 범위와 이름, `_scale`. 같은 파일: `MISC-C01`·`V097`·`U15`.
- 통과 조건: `test_ptw_tweaks.py`에 더할 사례 `MISC-C03: 40000 x 40000에 증가 1,000` — 지금 보정분 19,999,875(증가분이 125로 잘림)라 거짓, 고친 뒤 399,000(= 1,000 × 39,900 / 100, 30,000 이하 조각 14개)으로 참. 함께: 300 × 200(곱 600)은 지금과 같은 값(`:476`의 `('xp', 5, 500)`).
- 게임 확인: 없음(극단 값. 해석기 시험으로 판정)
- 세이브·번호: 새 레코드 없음. 저장된 값은 바꾸지 않는다(곱한 결과만 묶음).

### MISC-T02 (중) 두 출처 배율이 100일 때 넣기 전과 같다는 단정이 없다
- 묶음: 코드
- 원장·시나리오: MISC-L04, MISC-G01
- 지금: `test_ptw_tweaks.py:451~454`의 `fresh()`가 `ptw_battle_xp_pct`·`ptw_train_xp_pct`를 0으로 둔다. 그래서 `:465~469`의 추적 시험은 모두 '출처 배율 0 = 곱하지 않음' 갈래(`_mix`의 `gt :l17 0`)로 돈다. 게임에서는 `ptw_validate`가 0을 100으로 바꾸므로 실제로 도는 것은 '100을 곱하고 100으로 나눔' 갈래인데, 이 갈래는 50·300·1 사례(`:472~478`)로만 간접 확인된다.
- 증거: `tick_probe.out`의 A·B·B2 — 출처 배율 0·0, 100·100, 100·100 + 표식 1의 결과가 모두 `[('xp', 5, 100), ('sxp', 7, -50)]`이고 `A == B == B2: True`(동작은 맞다. 시험에 그 단정이 없을 뿐).
- 바라는 동작: 100·100에서 결과가 달라지면(나눗셈 자리, 반올림) 시험이 실패한다.
- 방법: `fresh()`의 기본값에 `ptw_battle_xp_pct=100, ptw_train_xp_pct=100`을 더한다(변수가 있는 입력일 때만: `'ptw_battle_flag' in No['var']`). `:468~469` 뒤에 사례를 더한다 — 같은 시작 상태에서 출처 배율 (0, 0)과 (100, 100), (100, 100) + 표식 1의 `tick` 기록이 서로 같다.
- 미치는 곳: `tools/wbmerge/test_ptw_tweaks.py:451~454`와 9절(`audit5()` 안의 `:465~478`. `main()`은 `:1050~1051`에서 부른다). `fresh()`를 쓰는 다른 사례(`:457`·`:465`·`:467`·`:472`·`:477` 등)는 기대값이 그대로여야 한다(100·100은 0·0과 같은 결과이므로). 같은 파일: `MISC-T03` 등.
- 통과 조건: 새 사례 이름 `MISC-T02: 출처 배율 100·100은 0·0과 같다`. 지금 거짓인 검사 — `grep -c "ptw_battle_xp_pct=100" tools/wbmerge/test_ptw_tweaks.py`가 0보다 크다(지금 0). 변이 확인: `_mix`에서 `val_div {v} 100`을 뺀 사본으로 돌리면 이 사례가 실패한다.
- 게임 확인: `MISC-G01`(수정 전 결과가 있으면 다시 볼 필요 없음. 화면 값 100 확인)
- 세이브·번호: 해당 없음(시험만)

### MISC-U01 (하) Tweaks 설정 화면 라벨의 왼쪽 끝이 영역 안인지 단언하는 시험이 없다
- 묶음: 코드
- 원장·시나리오: MISC-L01·MISC-L02, MISC-S01
- 지금: 라벨은 오른쪽 끝이 `LABEL_X = 680`(`ptw_tweaks.py:61`)에 맞는 글이다. 새 두 설정의 라벨이 63자·66자로 가장 길어, 계산 폭 552.0·575.5, 왼쪽 끝 128.0·104.5다(영역 `AREA = (50, 212, 900, 428)` 안의 좌표, `:60`). 시험은 라벨의 x와 크기만 본다(`test_ptw_tweaks.py:675`). 소제목 쪽은 `head_x`가 20 아래로 내려가지 않게 묶지만(`ptw_tweaks.py:342~344`) 라벨 자체는 묶는 곳도 단정도 없다.
- 증거: 캡처 `build\final2\shots\G2\MISC-S01_T1_growth_exp_textbox.png`(보기 문제 없음 — `build/final2/g2r2/verdict_pending.md` 10행). 위 폭과 왼쪽 끝 값은 `build\final2\g1b\scratch\CMP_MISC\ptw_layout.py`로 구했다(식은 아래 방법의 단정과 같다).
- 바라는 동작: 화면은 그대로. 나중에 이름이 길어져 라벨이 영역 왼쪽 밖으로 나가면 시험이 실패한다.
- 방법: `test_ptw_tweaks.py:675` 옆에 단정을 더한다 — 모든 설정에 대해 `pt.LABEL_X - ps.TEXT_REAL * ps.text_w(pt.label(s), 850) >= 20`(20은 `head_x`의 아래쪽 한계와 같은 값). 실패 글에 가장 긴 라벨의 키와 왼쪽 끝 값을 넣는다.
- 미치는 곳: `tools/wbmerge/test_ptw_tweaks.py`만. 화면 생성 코드(`ptw_tweaks.py`)는 건드리지 않는다.
- 통과 조건: 새 단정 이름 `항목 라벨 왼쪽 끝이 영역 안`. 지금 코드에서도 참이다(가장 작은 값 104.5). 지금 거짓인 검사 — `grep -c "라벨 왼쪽 끝" tools/wbmerge/test_ptw_tweaks.py`가 0보다 크다(지금 0). 변이 확인: `tweaks.json` 사본에서 `battle_xp_pct`의 이름에 한글 12자를 더하면(폭 약 +104) 이 단정이 실패한다.
- 게임 확인: 없음(화면 변화 없음)
- 세이브·번호: 해당 없음(시험만)

### MISC-C05 (하) 전체 상점 생성기가 보급 마차가 입력에 없으면 말없이 뺀다
- 묶음: 코드
- 원장·시나리오: MISC-L07, 없음
- 지금: `tools/wbmerge/uis_patch.py:289` `special = {N['itm'].index(k): v for k, v in SPECIAL_PRICE.items() if k in N['itm']}` — 고정 값 아이템(`SPECIAL_PRICE`, `:54`의 `itm_baggage_train`)의 이름이 입력에 없으면 걸러져 `special`이 비고, `special_values`(`:165~180`)의 '못 찾음' 검사(`:178~179`)도 빈 표라 통과한다. 원본에서 이름이 바뀌면 보급 마차가 다시 상점에서 사라져도(2026-12-05의 회귀, `docs/TROUBLESHOOTING.md:253`) 빌드가 알리지 않는다.
- 증거: `uis_patch.py:289`·`:178~179` 인용(`FINDINGS.md:327` CD-07). 시험에도 닿는 사례가 없다(`MISC-T04`의 증거).
- 바라는 동작: 고정 값 아이템이 입력에 없으면 12단계가 사유와 함께 멈춘다.
- 방법: `:289` 앞에 `miss = [k for k in SPECIAL_PRICE if k not in N['itm']]`를 두고 있으면 `PortError(f'고정 값 아이템이 입력에 없다: {miss}')`. `:289`의 `if k in N['itm']`는 없앤다. 같은 파일 `:248`의 주석('값 0 보급 마차 등은 빌드 때 `excluded_ranges`로 모든 목록에서 빠짐')은 지금 동작과 다르므로 함께 고친다: `:288~290`이 고정 값 아이템을 제외에서 빼므로 보급 마차는 식량 고정 목록에 나온다(`test_uis.py:526`이 그것을 단정한다) → '값 0 아이템은 빌드 때 빠진다. 고정 값 아이템(보급 마차)은 남는다'.
- 미치는 곳: 함께 고칠 곳 — `uis_patch.py:248`(주석)·`:288~289`, 시험은 `MISC-T04`. 건드리지 말 곳 — `:165~180`. 같은 파일: `U19-다`(`:152~162`·`:290`), `R2-WC18`(`:536~541`), `CMP-D01`(`:16`). 적용 순서 `MISC-C05` → `U19-다` → `R2-WC18`.
- 통과 조건: `MISC-T04`의 (다) 사례 — 지금은 멈추지 않아 거짓, 고친 뒤 참.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(빌드 검사). 기본 빌드의 12단계 출력은 바이트 단위로 같다.

### MISC-T04 (하) 고정 값 아이템의 멈춤 갈래에 시험이 없다
- 묶음: 코드
- 원장·시나리오: MISC-L07, 없음
- 지금: `uis_patch.py:174~175`(원래 값이 0이 아님 → 멈춤), `:178~179`(번호를 못 찾음 → 멈춤)에 닿는 시험이 없다. `tools/wbmerge/test_uis.py`는 정상 입력의 결과만 본다(`:316~325`, `:525~528`).
- 증거: `grep -c "special_values\|값이 0이 아니다\|찾지 못함" tools/wbmerge/test_uis.py` → `0`.
- 바라는 동작: 원본이 바뀌어 보급 마차에 값이 생기거나 이름이 없어졌을 때 12단계가 멈춘다는 것을 시험이 지킨다.
- 방법: `test_uis.py`의 3절 앞(`:313` 뒤)에 '멈춤' 사례를 더한다(모두 임시 폴더의 사본에서).
  - (가) `item_kinds1.txt` 사본에서 `itm_baggage_train` 줄의 값 칸을 `7`로 바꾸고 `U.special_values(사본, {BT: 500})` → `PortError`, 사유에 `값이 0이 아니다`.
  - (나) `U.special_values(사본, {아이템 수 + 5: 500})` → `PortError`, 사유에 `찾지 못함`.
  - (다) 입력 사본의 `item_kinds1.txt`에서 `itm_baggage_train`의 이름을 `itm_baggage_train_x`로 바꾸고 `U.build(사본, 출력)` → `PortError`, 사유에 `고정 값 아이템이 입력에 없다`(`MISC-C05`).
- 미치는 곳: `tools/wbmerge/test_uis.py`만. 같은 파일: `U19-다`(`:316~319`·`:525`), `R2-WC18`(이벤트 사례). 적용 순서 `MISC-T04` → `U19-다` → `R2-WC18`.
- 통과 조건: 세 사례의 단정. 지금 거짓인 검사 — 위 `grep -c`가 0보다 크다(지금 0). (다)는 `MISC-C05` 전에는 거짓.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(시험만)

## 2. 화면

적용 순서: `V057`(1절 `CMP-C01`·`CMP-T02` 뒤) → `V097` → `U15` → `U19-다` → `R2-WC18` → `U17` → `U18`. `U17`·`U18`은 새 24단계 하나로 함께 만든다. 이 절은 지시서 2의 맨 끝에 적용된다: `지금`은 지시서 1 전체(이 지시서의 1절, BLD 단위가 고친 `runall.sh`·`chain.py`·`test_build_tools.py`·시험의 기본 입력, SAI 단위의 `SAI-T04`)와 지시서 2의 앞 단위(RTC·SAI·DPL·NFR·OSO2·PCTF2)가 적용된 뒤가 기준이다.

### V057 (중) 하위 메뉴에서 연 병종 공방·민간 복장·봉신 칭호에서 나오면 한 단계 위 행동 메뉴로 간다 (`CMP-U01`·`O03`·`R2-WC25`와 같은 건)
- 묶음: 화면
- 원장·시나리오: CMP-L04·CMP-L06, CMP-G02·CMP-G03·CMP-G05
- 지금: 21단계의 `camp_menu.py:103~106`은 옮긴 선택지 자신의 결과만 바꾼다. 옮긴 선택지가 여는 다른 메뉴·화면 안의 복귀는 그대로 `menu_camp_action`(행동 메뉴)으로 간다. 기준 빌드에서 행동 메뉴로 뛰는 곳(`dec.py build\er2\module jumps menu_camp_action`):
  - `menu_civilian_info.mno_info_continue`(`menus.txt` 768행. 민간 복장 안내의 계속),
  - `menu_pctf_main.mno_pctf_back`(772행. 병종 공방 메뉴의 `돌아가기`, 만드는 곳 `tools/pctf/core_patch.py:370`),
  - `menu_lord_new_title_module.mno_go_back`(796행. 봉신 칭호 메뉴의 돌아가기),
  - `presentations.txt`의 `prsnt_pctf_main` 두 곳(버튼 `야영 메뉴로`의 이벤트와 Esc. 만드는 곳 `tools/pctf/pctf_screens.py:462~465`, 넘기는 메뉴 `core_patch.py:311~312`, 라벨 `tools/pctf/pctf_const.py:380`, Esc 연결 `:700`),
  - 그리고 제자리인 것 셋: `menu_camp.mno_camp_action`, `menu_camp_names.mno_camp_names_back`, `menu_camp_mods.mno_camp_mods_back`.
  같은 하위 메뉴의 다른 선택지(상점·외교·DFES·OMCS·이름 입력·깃발)는 화면을 닫으면 하위 메뉴로 온다.
- 증거: 캡처 `build\final2\shots\G2\X_T1_pctf_exit_lands_action_menu.png`, `build\final2\shots\G2\X_T1_civilian_outfit_lands_action_menu.png`. `build\final2\logs\G2_obs.md` 69행(병종 공방 메인의 `야영 메뉴로` → 행동 메뉴, '버튼 이름·온 곳 어느 쪽과도 다름'), 44행(민간 복장만 행동 메뉴로). 토큰 열 `2060 1 <행동 메뉴의 표식 붙은 번호>`(`jump_to_menu`)를 세면 기준 빌드의 `presentations.txt`에 2개, `menus.txt`에 6개다(`tmp_CMP_MISC\probe5.py`의 출력. 아래 통과 조건의 새 단정이 세는 방식).
- 바라는 동작: 나오면 온 곳으로 돌아온다.
  - 병종 공방 화면(메인)의 복귀 버튼은 `뒤로`이고 누르면(Esc도) 그 화면을 연 `병종 공방 (PCTF)` 메뉴로 간다.
  - 병종 공방 메뉴의 `돌아가기`는 `모드 기능` 메뉴로 간다.
  - 민간 복장 안내의 계속, 봉신 칭호 메뉴의 돌아가기는 `이름, 깃발, 복장` 메뉴로 간다.
- 방법: 두 곳을 고친다.
  - (가) 9단계 `tools/pctf/core_patch.py:311` — 화면에 넘기는 복귀 메뉴를 `menu_camp_action`에서 `menu_pctf_main`으로: `tagged('menu', len(names['menu']))`(`menu_pctf_main`이 생길 번호. `:346~347`이 `mbase == len(names['menu'])`를 검사하고 `:373`이 그 자리에 메뉴를 붙인다). `pctf_screens.py:361`의 인자 이름 `camp_menu`는 `back_menu`로 바꾸고 `:465`도 맞춘다. 라벨 `pctf_const.py:380`은 `'{!}뒤로'`(RULES2 R21: 목적지가 본부·목록이 아니면 `뒤로`). 저장·자동 내보내기(`pctf_screens.py:462~464`)는 그대로 둔다.
  - (나) 21단계 `camp_menu.py` — `moved()` 뒤에 표 `FOLLOW = {NAMES_MENU: ['menu_civilian_info', 'menu_lord_new_title_module'], MODS_MENU: ['menu_pctf_main']}`를 두고, 표의 메뉴가 입력에 있으면 그 선택지 줄(`L[k + 1]`)을 `parse_opts`로 읽어 모든 선택지 결과의 `jump_camp`를 그 하위 메뉴로 가는 이동으로 바꿔 다시 쓴다. 메뉴가 입력에 없으면 건너뛴다(병종 공방을 뺀 빌드, 봉신 칭호 기능을 고르지 않은 빌드). 메뉴는 있는데 바꿀 이동이 0개면 `PortError`(앞 단계가 바뀐 것을 알아채게). 돌려주는 기록에 `follow=[(메뉴, 바꾼 수)]`를 더한다. 머리말 `:9`의 설명을 고친다.
  - 이 길을 고른 까닭: 병종 공방 화면은 `병종 공방 (PCTF)` 메뉴에서 열리므로 그 메뉴로 돌아가는 것이 '온 곳'이고, 21단계가 `presentations.txt`까지 고칠 필요가 없다. G2_code_check 3절의 다른 길(화면 버튼을 `menu_camp_mods`로 보내고 라벨을 그 이름으로)은 라벨 `모드 기능으로`가 버튼 폭 155에서 글자 여백 3.4로 기준 10에 못 미친다(`tools/pctf/test_core.py:2800~2802`의 식: (0.78 × 155 − 114) / 2. 지금 `야영 메뉴로`는 11.9, `뒤로`는 43.4).
  - 세 메뉴의 다른 들어오는 길이 없는 것을 확인했다(`dec.py … jumps`): `menu_civilian_info`는 `mno_camp_civilian_outfit`에서만, `menu_lord_new_title_module`은 `mno_action_change_vassal_title`에서만, `menu_pctf_main`은 `mno_action_pctf`와 병종 공방 자체 메뉴(`menu_pctf_equip`의 적용·취소, `menu_pctf_reset_confirm`의 확인·취소)에서만 온다.
- 미치는 곳: 함께 고칠 곳 —
  - `tools/pctf/core_patch.py:311~312`, `tools/pctf/pctf_screens.py:361`·`:465`, `tools/pctf/pctf_const.py:380`.
  - `tools/pctf/test_core.py:3191`(`s01_camp='야영 메뉴로'` → `'뒤로'`), `:3246`(같은 문구 단정), `:1564`·`:1567`·`:1588`(이름 `CAMP`는 임의 번호 77이라 값은 그대로. 변수 이름만 뜻에 맞게).
  - `tools/wbmerge/camp_menu.py:9`·`:103~108`, `tools/wbmerge/test_camp_menu.py:81~82`('행동 메뉴 밖의 줄이 바뀌었다' 단정에서 세 메뉴의 선택지 줄을 빼고, 그 세 줄은 이동 하나만 다른지 따로 단정), `:118~119`(주석).
  - 문서: `docs/TROUBLESHOOTING.md:209`(자동 동기화가 쓰는 때 '저장·`야영으로` 때' → 버튼 이름 `뒤로`. 지금 문구 `야영 메뉴로`와도 다르게 적혀 있는 줄이다), `HANDOFF.md:94`·`tools/wbmerge/README.md:52`의 21단계 설명(옮긴 선택지가 여는 메뉴의 복귀도 바꾼다는 한 구절).
  - 생성 결과에서 바뀌는 레코드: `quick_strings.txt`의 병종 공방 `s01_camp` 문구(내용만), `presentations.txt`의 `prsnt_pctf_main` 트리거 둘(이동 대상), `menus.txt`의 세 메뉴 선택지 줄(이동 대상).
  - 건드리지 말 곳: `core_patch.py:370`(9단계에서는 `menu_camp_mods`가 아직 없어 행동 메뉴를 가리키는 것이 맞다. 21단계가 바꾼다), `pctf_const.py:497`(`e_back`. 다른 화면들의 복귀 버튼 글이다. 설정 화면의 복귀 버튼은 PCTF2의 `R2-WC05`가 `:308` `ws_reserve`와 `pctf_screens.py:1999`로 고친다), `docs/ui/08-implementation-tracking.md:91`(2026-12-04 구현 기록), `menu_auto_name_order`(기사단 이름 메뉴. 위 `jumps` 출력에 없다 — 행동 메뉴로 뛰지 않는다).
  - 같은 파일: `CMP-C01`(`camp_menu.py`), `CMP-T01`·`CMP-T02`(`test_camp_menu.py`). 적용 순서 `CMP-C01` → `CMP-T01` → `CMP-T02` → `V057`. PCTF 쪽 파일(`core_patch.py`·`pctf_screens.py`·`pctf_const.py`·`test_core.py`)은 지시서 2의 앞 차례 PCTF2 단위가 먼저 고칠 수 있다(`R2-WC05`는 `pctf_const.py:308` `ws_reserve`와 `pctf_screens.py:1999`로 자리가 다르다. 지시서 1의 `PCTF2-T03`이 `test_core.py`에 더한 `callback_tests()`도 `CAMP`·`S01_CAMP`를 쓰므로 이름을 바꿀 때 `test_core.py` 전체에서 그 이름을 찾아 함께 고친다). 줄 번호가 밀려 있으면 `s01_camp`·`camp_menu` 이름으로 찾는다.
- 통과 조건: 모두 저장소 시험의 단정이다.
  - `test_camp_menu.py` 2절에 `세 메뉴의 복귀가 하위 메뉴` — 출력의 `menu_civilian_info`·`menu_lord_new_title_module`에 `menu_camp_names`로 가는 이동 1개씩, `menu_pctf_main`에 `menu_camp_mods`로 가는 이동 1개, 세 메뉴에 행동 메뉴로 가는 이동 0개(입력에 그 메뉴가 있을 때).
  - 같은 절에 `행동 메뉴로 가는 이동은 세 곳뿐` — 출력 `menus.txt`의 모든 선택지 결과를 `jumps()`(`:54~55`)로 훑어 행동 메뉴 번호로 가는 것이 `mno_camp_action`·`mno_camp_names_back`·`mno_camp_mods_back` 셋뿐이다(지금 6곳이라 거짓). 그리고 입력의 `presentations.txt`(있을 때. 21단계는 이 파일을 쓰지 않는다)를 빈칸으로 나눈 토큰에서 `2060 1 <행동 메뉴의 표식 붙은 번호>` 열이 0개다(`jump_to_menu`의 연산 번호 2060, 인수 1개, 메뉴 표식 12 곧 `(12 << 56) | 번호`. 옛 체인 출력 `build\er2\base20`에서는 `prsnt_pctf_main`의 2개라 거짓, (가)를 넣고 체인을 다시 돌린 `base20`에서 참).
  - 3절에 '메뉴는 있는데 이동이 없음 → 멈춤', '메뉴가 없음 → 건너뜀'.
  - `test_core.py`의 `t_words`(`:3187~3193`)·`t_long_buttons`(`:3241~3246`)가 새 문구 `뒤로`로 통과한다.
- 게임 확인: `CMP-G05` — 모드 기능 → `병종 공방 (PCTF)` → `병종 공방 열기` → 화면의 `뒤로`(와 Esc) → `병종 공방 (PCTF)` 메뉴 → `돌아가기` → `모드 기능` 메뉴. 이름 메뉴 → 민간 복장(장비 창을 닫고 안내 메뉴의 계속) → 이름 메뉴. 이름 메뉴 → 봉신 칭호(기능을 켠 세이브) → 돌아가기 → 이름 메뉴. `CMP-G02`·`CMP-G03`의 기대('행동 메뉴(코드대로)')는 이 항목 뒤에는 '하위 메뉴'다.
- 세이브·번호: 새 레코드 없음. 빠른 문자열 한 줄의 내용만 바뀌고, 메뉴·화면 레코드의 순서와 수는 그대로다. 변수·슬롯 없음.

### V097 (하) Tweaks 설정 화면의 되돌리기 버튼 이름이 다른 한 쪽짜리 설정 화면과 다르다
- 묶음: 화면
- 원장·시나리오: 없음(용어 맞춤), MISC-S01
- 지금: Pendor Tweaks 설정 화면의 되돌리기 버튼 문구가 `기본값으로`다(`tools/wbmerge/ptw_tweaks.py:387` `('ptw_reset', '{!}기본값으로')`, 자리 (250, 24)·붉은 글자 `:663~664`). 한 쪽짜리 다른 설정 화면(외교·중립 국가·병사 AI)은 `기본값`, 여러 쪽인 기사단 요새 수치 설정은 `이 쪽 기본값`·`모두 기본값`이다(`docs/final2/work/G2_CODE_CHECK.md` 10절).
- 증거: 캡처 `build\final2\shots\G2\MISC-S01_T1_growth_exp_textbox.png`(화면 아래 왼쪽 버튼), `docs/final2/work/G2_FINDINGS.md:149`.
- 바라는 동작: Tweaks 설정 화면의 버튼이 `기본값`으로 보인다. 자리·색·동작은 그대로.
- 방법: `ptw_tweaks.py:387`의 문구를 `'{!}기본값'`으로. 머리말 `:18`과 주석 `:664`의 이름도 맞춘다. 기사단 요새의 `이 쪽 기본값`·`모두 기본값`은 여러 쪽 화면의 이름이라 그대로 둔다(RULES2 R21의 예).
- 미치는 곳: 함께 고칠 곳 — `ptw_tweaks.py:18`·`:387`·`:664`, `tools/wbmerge/test_ptw_tweaks.py:625`·`:692`(주석)·`:704`(실패 글), `docs/pendor-tweaks-design.md:500`(19절 `2026-12-04 최종 검수에서 바뀐 것`의 `버튼·안내` 줄. 날짜가 붙은 기록이라 원문 `기본값으로`는 두고 줄 끝에 '2026-12 2차 최종 검수 뒤 버튼 이름은 `기본값`'을 덧붙인다). 생성 결과에서 바뀌는 레코드 — `quick_strings.txt`의 `qstr_ptw_reset`(내용만). 건드리지 말 곳 — `docs/pendor-tweaks-design.md:242`(14절 `P0 결과 (2026-11-24)` 표의 `게임 내` 줄)·`:463`·`:484`(2026-11-29 날짜의 확인 기록), `tools/wbmerge/oso_const.py:520~521`·`dfes_ui.py:170`(확인 문장 속의 '기본값으로'). 글자 수가 줄어드는 쪽이라 글자 폭 검사에는 걸리지 않는다. 같은 파일: `MISC-C01`·`MISC-C03`·`U15`(`ptw_tweaks.py`), `MISC-T03` 등(`test_ptw_tweaks.py`).
- 통과 조건: `test_ptw_tweaks.py:704` 옆에 더할 단정 `Q['qstr_ptw_reset'] == '기본값'`(시험 이름 `기본값 버튼의 이름`) — 지금은 `기본값으로`라 거짓.
- 게임 확인: `MISC-S01` — 야영 → 모드 설정 → `Pendor Tweaks` 화면 아래 왼쪽 버튼이 붉은 글자 `기본값`, 오른쪽 `완료`.
- 세이브·번호: 새 레코드 없음(빠른 문자열 내용만).

### U15 (-) 모드 설정 화면의 `pandol 기능` 버튼과 그 화면 제목을 `Pendor 기능`으로
- 묶음: 화면
- 원장·시나리오: 없음(사용자 추가 요청 U15), 없음
- 지금: `tools/wbmerge/pf_settings.py:145` `('pf_open', '{!}pandol 기능')`(모드 옵션 화면 아래 줄 (200, 24)의 버튼, `:24`), `:143` `('pf_title', '{!}pandol 기능 설정')`(그 버튼이 여는 화면의 제목).
- 증거: 캡처 `build\final2\shots\G2\SAI-S03_T1_mod_options_buttons.png`, `build\final2\shots\G2\RTC-S17_T1_mod_options_buttons.png`(아래 줄 왼쪽 버튼). `build\final2\logs\G2_obs.md`에는 이 이름을 문제로 적은 줄이 없다(사용자 요청). 생성 결과: `build\er2\module\quick_strings.txt:3953` `qstr_pf_title {!}pandol_기능_설정`, `:3955` `qstr_pf_open {!}pandol_기능`(`tmp_CMP_MISC\probe.out` B절. 끝 모듈의 다른 txt에는 `pandol`이 든 줄이 없다).
- 바라는 동작: 야영 → 모드 설정 화면의 버튼이 `Pendor 기능`, 누르면 뜨는 화면의 제목이 `Pendor 기능 설정`이다.
- 방법: `pf_settings.py:143`을 `'{!}Pendor 기능 설정'`, `:145`를 `'{!}Pendor 기능'`으로. 글자 수와 글자 종류가 같아(ASCII 6자 + 빈칸 + 한글) 버튼 폭 계산(`test_ptw_tweaks.py:711`의 식으로 106)과 제목 폭(`pf_settings.py:80~82`의 `text_w`)이 그대로다. 아래 목록대로 이름을 쓴 곳을 함께 바꾼다.
- 미치는 곳:
  - 바꿀 줄(화면·버튼의 이름으로 쓴 곳):
    - 게임 문구: `tools/wbmerge/pf_settings.py:143`·`:145`.
    - 단언하는 시험: `tools/wbmerge/test_port_features.py:251`(`ps.text_w('pandol 기능 설정')` — 제목 폭 계산 문자열), `tools/wbmerge/test_ptw_tweaks.py:722`(실패 글 `pandol 기능 버튼은 그대로…`). `tools/wbmerge/test_sai.py:638`(`known` 사전의 키 `'pandol 기능'`)은 이 항목을 적용할 때 없다: 지시서 1의 `SAI-T04`가 그 적어 둔 표를 없애고 생성 결과에서 읽게 바꾼다. `git grep -n "pandol 기능" -- tools/wbmerge/test_sai.py`로 남은 줄이 있으면 그것만 `Pendor 기능`으로 바꾼다.
    - 주석: `pf_settings.py:1`·`:6`, `test_port_features.py:232`, `test_ptw_tweaks.py:707`, `test_sai.py:634`(`SAI-T04`가 표와 함께 고쳐 썼으면 없다), `tools/wbmerge/ptw_tweaks.py:52`, `tools/wbmerge/oso_const.py:236`, `tools/wbmerge/oso_patch.py:489`, `tools/wbmerge/sai_patch.py:45`.
    - 문서: `HANDOFF.md:26`(여는 곳 `야영 → 모드 설정 → pandol 기능`), `docs/FEATURES.md:22`(같음), `docs/TROUBLESHOOTING.md:366`(버튼 자리 `200(pandol 기능)`), `docs/oso/OSO_10_UI_UX.md:127`, `docs/pendor-tweaks-design.md:62`·`:502`, `tools/wbmerge/README.md:27`.
    - 생성 결과의 레코드: `quick_strings.txt`의 `qstr_pf_title`·`qstr_pf_open`(내용만 바뀜, 자리 그대로).
  - 그대로 둘 줄(원본 모드 이름·빌드 단계 이름으로 쓴 곳):
    - `HANDOFF.md:46`·`:83`, `docs/FEATURES.md:295`, `docs/TROUBLESHOOTING.md:227`·`:228`, `docs/oso/OSO_00_SOURCE_AUDIT.md:12`, `docs/pctf-unsupported-features-plan.md:32`·`:64`, `docs/pendor-tweaks-design.md:19`·`:47`·`:50`·`:164`·`:212`·`:213`·`:378`·`:440`·`:479`·`:480`, `docs/sai/SAI_01_PROGRESS.md:44`, `docs/sai/SAI_03_COMPLETE.md:5`, `docs/uis-design.md:16`·`:87`·`:232`, `games/mount-blade-warband.md:229`.
    - `tools/build_complete.ps1:10`·`:140`·`:185`·`:187`·`:189`(단계 이름), `tools/wbmerge/chain.py:5`, `tools/wbmerge/features_selected.txt:1`, `tools/wbmerge/latefix.py:18`, `tools/wbmerge/pf_hooks.py:1`, `tools/wbmerge/port_features.py:909`·`:911`(빌드 출력 `pandol 기능:`), `tools/wbmerge/test_port_features.py:12`·`:27`.
    - 식별자 `pf_*`, 파일·폴더 이름(`pandol_overlay` 등), 설정 파일 이름.
    - 지난 기록: `docs/final/`, `docs/archive/`, `docs/final2/`(그 안의 `work/RULES2.md:39` R15 포함), `reports/`, 그리고 `docs/sai/SAI_06_IMPL_COMPLETE.md:42`(2026-12-08 구현 기록의 사건 서술 — `FIX_COMMON.md` 8-3절의 목록에 없어 여기서 '그대로'로 갈랐다).
  - 같은 파일: `MISC-T01`(`test_port_features.py`), `V097` 등(`test_ptw_tweaks.py`·`ptw_tweaks.py`). `test_sai.py`·`sai_patch.py`·`oso_const.py`·`oso_patch.py`는 SAI·OSO2 단위가 지시서 1·2에서 먼저 고치는 파일이다(여기서는 주석 한 줄씩. 줄 번호가 밀려 있으면 `pandol 기능` 글로 찾는다).
- 통과 조건: 10단계 출력에서 `grep -c "^qstr_pf_open {!}Pendor_기능$" quick_strings.txt` → 1, `grep -c "pandol_기능" quick_strings.txt` → 0(지금은 각각 0과 2). 더할 회귀 시험 — `test_port_features.py`의 090 절(`:232~254`)에 `두 문구가 Pendor 기능·Pendor 기능 설정` 단정. 저장소 검사: `git grep -n "pandol 기능" -- tools/wbmerge/pf_settings.py tools/wbmerge/test_sai.py tools/wbmerge/sai_patch.py tools/wbmerge/oso_const.py tools/wbmerge/oso_patch.py tools/wbmerge/ptw_tweaks.py tools/wbmerge/test_ptw_tweaks.py tools/wbmerge/README.md docs/oso/OSO_10_UI_UX.md` → 0건(2026-12-12의 저장소에서는 14건. `SAI-T04` 뒤에는 `test_sai.py`의 줄이 줄어 12~13건에서 시작한다).
- 게임 확인: 야영 → `[펜도르의 예언] 모드 설정` — 아래 줄 왼쪽 버튼이 `Pendor 기능`(글자가 줄지 않음), 누르면 제목 `Pendor 기능 설정`, `완료`로 모드 설정 화면에 돌아옴. 시나리오 ID는 없다(화면 목록에 이 버튼의 ID가 없어 `SAI-S03` 캡처 자리에서 함께 본다).
- 세이브·번호: 새 레코드 없음. 빠른 문자열 두 줄의 내용만 바뀐다.

### U19-다 (하) 전체 아이템 상점 목록에서 값 1짜리 내부·퀘스트 아이템을 뺀다 (돌은 남긴다)
- 묶음: 화면
- 원장·시나리오: MISC-L07, MISC-S03
- 지금: `tools/wbmerge/uis_patch.py:152~162`의 `zero_value_items`가 값 0인 아이템만 고르고 `:290`이 그것을 제외 구간에 합친다. 값 1인 아이템은 목록에 남는다. 기준 빌드의 12단계 입력(`build\er2\11_tweaks\item_kinds1.txt`)에서 값이 1인 아이템은 8개다(`tmp_CMP_MISC\probe4.out`):
  - 지금 상점에 나오는 7개 — `itm_book_old_diary`(책), `itm_horse_armor`·`itm_horse_for_armor`(무역품), `itm_ebony_knight_sword_rusty`(한손 무기, 고유)·`itm_heater_shield_16_rusty`(방패, 고유), `itm_items_end`(기타. 원본의 목록 끝 표식 아이템), 그리고 `itm_stones`(돌. 원본의 투척 무기).
  - 이미 빠져 있는 1개 — `itm_book_noldor_end`(모델 없는 아이템으로 빠짐, 제외 구간 (137, 138)).
- 증거: 캡처 `build\final2\shots\G2\MISC-S03_T1_camp_shop_baggage.png`(무역품 2쪽 2행 5·6열의 값 `1`, `build/final2/g2r2/verdict_C.md` 51행 WC39), `build\final2\logs\G2_obs.md` 426행. `probe4.out`의 '지금' 줄: 대상 2,776개(한손 215, 방패 216, 무역품 49, 책과 기타 28).
- 바라는 동작: 내부·퀘스트 아이템 5종(`itm_book_old_diary`, `itm_horse_armor`, `itm_horse_for_armor`, `itm_ebony_knight_sword_rusty`, `itm_heater_shield_16_rusty`)과 목록 끝 표식 `itm_items_end`가 전체 아이템 상점의 어느 분류·고정 상점(말·식량·무기고)에도 나오지 않는다. 돌은 `투척과 총기`에 값 1로 그대로 나온다(`FIX_COMMON.md` 8-6절 조정 1). 대상 **2,770개**(한손 214, 방패 215, 무역품 47, 책과 기타 26. 투척과 총기 76을 비롯한 나머지 분류와 식량 15개는 그대로 — `probe4.out`의 '돌 남김' 줄).
- 방법: 가르는 조건은 '값이 1이고, 남길 아이템(`itm_stones`)이 아님'이다.
  - 이 조건을 고른 까닭: 아이템 표식으로는 돌을 가를 수 없다 — 값 1인 여덟 가운데 상인 표식(0x10000, `tools/wbmerge/port_items.py:23`)이 있는 것이 하나도 없고 돌도 없다(`probe4.out`의 위 여덟 줄). 이름 여섯을 적는 목록보다 '값 1 + 예외 하나'가 짧고, 원본에 값 1 내부 아이템이 새로 생기면 저절로 빠지는 쪽이라 안전하다(값 0을 뺀 2026-11-28 변경과 같은 꼴, `docs/uis-design.md:306`). 값 2 이상(기준 빌드에서 `itm_only_sandals` 3, `itm_wrapping_boots`·`itm_mail_boots_for_tableau` 5)은 그대로 둔다.
  - `uis_patch.py:54` 옆에 상수 `KEEP_VALUE1 = ('itm_stones',)`(값 1이어도 파는 아이템)를 둔다.
  - `:152~162` 옆에 `one_value_items(d)`(값이 1인 아이템 번호. `zero_value_items`와 같은 꼴)를 더한다.
  - `:289` 뒤에서 `keep = {N['itm'].index(k) for k in KEEP_VALUE1}`. 이름이 입력에 없으면 `PortError(f'값 1 예외 아이템이 입력에 없다: {…}')`로 멈춘다(`MISC-C05`와 같은 까닭: 원본에서 이름이 바뀌면 돌이 말없이 빠진다).
  - `:290`의 제외 집합에 합친다: `no_mesh_items(out) | (zero_value_items(out) - set(special)) | (one_value_items(out) - keep)`.
  - 고정 값 아이템(`SPECIAL_PRICE`)의 처리(`:289`·`:293`)는 그대로다(보급 마차는 값 0 → 500이라 값 1 집합에 들지 않는다).
  - `:153~154`의 설명과 `:184`의 설명('모델 없는 아이템·값 0 아이템')에 '값 1(돌 제외)'을 더해 적는다.
- 미치는 곳: 함께 고칠 곳 —
  - `tools/wbmerge/uis_patch.py:54` 옆·`:152~162`·`:184`·`:289~290`.
  - `tools/wbmerge/test_uis.py:316`(시험이 스스로 만드는 제외 구간에 '값 1 − 돌'을 더함)·`:319`(제외 구간 수 단정)·`:320`(출력 글)·`:525`('어느 분류에도 값 0 아이템 없음' 옆에 값 1).
  - 문서는 `MISC-D01`에서 한 번에(`docs/uis-design.md:304`·`:306`·`:308`, `docs/FEATURES.md:104`, `HANDOFF.md:28`).
  - 생성 결과에서 바뀌는 레코드: `scripts.txt`의 `uis_match`(제외 구간이 16개에서 18개로: (137, 138)이 (137, 141)로 넓어지고 (1570, 1572)·(1662, 1663)이 생긴다. 빠지는 번호 58개 → 64개. `probe4.out`의 '돌 남김' 줄. 목록 끝 쪽 자체 스크립트라 번호 영향 없음). `item_kinds1.txt`는 그대로(값을 바꾸지 않는다).
  - 건드리지 말 곳: 기사단 요새 창고 분류(`tools/wbmerge/oso_scripts.py:547~548`, 값 > 0 기준 — 값 1 아이템은 지금처럼 넣고 팔 수 있다), 병종 공방 장비 목록, 돌의 값(1 그대로. 상점 칸 값도 1).
  - 같은 파일: `MISC-C05`(`:289`), `R2-WC18`(`:536~541`), `MISC-T04`(`test_uis.py`). 적용 순서 `MISC-C05` → `U19-다` → `R2-WC18`.
- 통과 조건: `test_uis.py` 3절에 더할 단정 셋.
  - `값 1 아이템은 돌만 남는다` — 모든 분류의 `want_of(c, 0, '')`를 합친 것 가운데 `items[i][3] == 1`인 이름이 `['itm_stones']`와 같다. 지금 코드에서는 일곱이 나와 거짓.
  - `값 1로 빠지는 아이템 이름` — 12단계 입력에서 값이 1이고 돌이 아닌 이름이 기준 빌드의 일곱(위 여섯 + 이미 빠져 있던 `itm_book_noldor_end`)과 같다(원본에 값 1 아이템이 새로 생기면 이 단정이 알려 준다).
  - `돌 이름이 없으면 멈춘다` — 입력 사본에서 `itm_stones`의 이름을 바꾸고 `U.build` → `PortError`, 사유에 `값 1 예외 아이템이 입력에 없다`(`MISC-T04`의 (다)와 같은 방식). 지금 코드에서는 멈추지 않아 거짓.
- 게임 확인: `MISC-S03` — 야영 → 행동 → 모드 기능 → `전체 아이템 상점`: 분류 `전체`의 결과 2770개, `무역품` 47개(2쪽에 값 `1`인 칸 없음, `보급 마차` 500은 그대로), `책과 기타` 26개, `투척과 총기` 76개(값 1인 돌 `itm_stones` 칸이 그대로 있음).
- 세이브·번호: 새 레코드 없음. 상점은 저장된 상태가 없어 옛 세이브에서도 바로 같은 목록이다. 이미 가진 아이템에는 영향 없음.

### R2-WC18 (하) 전체 아이템 상점에서 분류·범위·검색을 바꿔도 앞서 고른 품목의 구매 칸이 남는다
- 묶음: 화면
- 원장·시나리오: 없음(새 지적), MISC-S03
- 지금: 화면 이벤트(`tools/wbmerge/uis_patch.py:531~554`)에서 분류 콤보(`:533~536`), 범위 콤보(`:537`), 이름 찾기(`:540`), 검색 지우기(`:541`)는 쪽(`page`)과 결과(`res`)만 0으로 하고 선택(`sel`)은 그대로 둔다. 오른쪽 구매 칸은 `sel > 0`이면 그려지므로(`:494~516`) 목록에 없는 품목의 이름·값·`구매` 버튼이 남고, 누르면 그 품목이 사진다. 선택을 비우는 곳은 처음(`:319~321`)과 야영 진입에서 잠금이 걸려 있던 때(`:387~388`)뿐이다.
- 증거: 캡처 `build\final2\shots\G2\MISC-S03_T1_camp_shop_baggage.png`(분류 `무역품` 2 / 2쪽인데 오른쪽에 `에우노미아의 증표`·`종류: 방패`·`구매`), `build/final2/g2r2/verdict_C.md` 30행 WC18, `build\final2\logs\G2_obs.md` 426행.
- 바라는 동작: 분류·범위를 바꾸거나 이름 찾기·검색 지우기를 누르면 오른쪽이 처음 안내(`아이템 칸을 누르면 여기에서 수량을 정해 살 수 있습니다.`)로 돌아간다. 쪽 넘김(`이전`·`다음`)에서는 고른 것이 그대로 남는다.
- 방법: `:536`·`:537`·`:540`·`:541`의 `slot_set('page', 0)` 옆에 `slot_set('sel', 0)`을 더한다. 쪽 넘김 `:542~543`, 강화 콤보 `:547~548`, 지불 바꾸기 `:549`는 그대로. 네 갈래 모두 이미 `slot_set('res', 0)`을 하므로 결과 문구(`:519~525`, `RES_OK`일 때 `sel`에서 이름을 읽음)와 부딪치지 않는다. 수량·강화 슬롯은 다음에 칸을 누를 때 `:553`이 다시 잡는다.
- 미치는 곳: 함께 고칠 곳 — `uis_patch.py:536`·`:537`·`:540`·`:541`, `tools/wbmerge/test_uis.py`(아래 시험), `docs/uis-design.md:330`(슬롯 표의 선택 슬롯 설명 칸에 '분류·범위·검색을 바꾸면 0으로 비운다' 한 구절). 같은 이벤트를 쓰는 고정 상점(말·식량·무기고, 기사단 요새에서 여는 것)도 함께 바뀐다(같은 화면 `prsnt_uis_main`). 건드리지 말 곳 — `:542~543`. 같은 파일: `MISC-C05`·`U19-다`.
- 통과 조건: `test_uis.py`의 `# 분류·검색·쪽·닫기` 블록(`:489~512`) 안에 단정을 더한다. 칸 클릭 시험(`:412~415`) 바로 뒤에는 넣지 않는다: `:416~442`가 그 선택 상태(고른 품목, 그때의 분류·쪽)에 기대어 강조·큰 아이콘·수량·구매를 단정하므로, 그 사이에서 이벤트를 돌리면 뒤 단정이 줄줄이 깨진다. 이 블록 뒤에서 `sel`을 읽는 사례는 모두 스스로 `setslot('sel', …)`로 준비한다(`:530`·`:540`·`:609`·`:617`·`:623`·`:628`·`:731`). 고른 상태로 화면을 다시 그리는 일이 없도록 선택은 이벤트 바로 앞에 넣고 바로 뒤에 단정한다(`k = want[2] + 1`, `:414`가 쓰는 값).
  - 분류(`:491`): `vm.trig` 앞에 `setslot('sel', k)`, 뒤에 `slot('sel') == 0` — `R2-WC18: 분류를 바꾸면 선택을 비운다`.
  - 쪽 넘김(`:494`·`:496`): 각 `vm.trig` 앞에 `setslot('sel', k)`, 뒤에 `slot('sel') == k` — `R2-WC18: 쪽 넘김은 선택을 남긴다`. 단정 뒤 `setslot('sel', 0)`으로 비우고 기존 `draw()`(`:495`·`:497`)로 넘어간다.
  - 범위(새 사례, `:498`의 '첫 쪽에는 이전 쪽 버튼 없음' 뒤): `setslot('sel', k)`, `vm.trig(trig[-62.0], vm.slots[(T, U.OV['uniq'])], 1)` → `slot('uniq') == 1 and slot('sel') == 0` — `R2-WC18: 범위를 바꾸면 선택을 비운다`. 이어서 같은 오버레이로 값 0을 보내 범위를 되돌리고 `draw()`를 한 번 부른다(뒤의 `이름 찾기` 단정 `:502`가 `want_of(9, 0, 'mail')`, 곧 범위 0을 전제한다).
  - 이름 찾기(`:501`): `vm.trig` 앞에 `setslot('sel', k)`, `:502` 뒤에 `slot('sel') == 0` — `R2-WC18: 이름 찾기는 선택을 비운다`.
  - 검색 지우기(`:507`): 앞에 `setslot('sel', k)`, `:508` 뒤에 `slot('sel') == 0` — `R2-WC18: 검색 지우기는 선택을 비운다`.
  - 지금 코드에서는 비우는 넷이 거짓, 쪽 넘김 둘은 참이다(회귀 보호). 블록은 `sel` 0으로 끝난다. 가짜 엔진에 더할 연산은 없다(이벤트 코드에 느는 것은 이미 도는 슬롯 쓰기뿐이다).
- 게임 확인: `MISC-S03` — 상점에서 아무 칸을 골라 오른쪽에 구매 칸이 뜬 상태에서 분류를 바꾸면 오른쪽이 안내 글로 돌아가고 `구매` 버튼이 없다. 같은 분류에서 `다음`을 누르면 고른 것이 남는다.
- 세이브·번호: 새 레코드 없음. 선택 슬롯(`trp_find_item_cheat`의 208번)은 지금 것 그대로, 값 0 = 없음.

### U17 (중) 도시 메뉴의 자체 줄 셋을 한 줄로 묶어 하위 메뉴에서 고른다
- 묶음: 화면
- 원장·시나리오: CMP-L03(같은 방식), X-G05
- 지금: 도시 메뉴 `menu_town`(`build\er2\module\menus.txt` 317~318행, 선택지 32개)에 자체 줄 셋이 `떠난다`(`mno_town_leave`) 바로 앞에 차례로 끼어 있다(`tmp_CMP_MISC\menus_u17.txt` 1055~1074행):
  - `mno_qgp_take_out_town` `쿠알리스 보석 꺼내기 (주머니 {reg1}개)` — 조건 `gt qgp_pouch 0`(15단계 `tools/wbmerge/qualis_stack.py:400`·`:403`),
  - `mno_dpl_donate_town` `주민에게 기부한다 (2천 디나르, 번영)` — 조건 '거점 세력과의 관계 0 이상'(20단계 `tools/wbmerge/dpl_patch.py:181~182`. 지시서 2의 앞 차례 DPL 단위 `R2-WB24`가 이 조건에 '도시일 때만'을 더한다),
  - `mno_nfr_town` `{s1} 병영 (지위에 따른 모집)` — 조건 '그 거점이 중립 국가의 것이고 모집 가능(또는 치트)'(23단계 `tools/wbmerge/nfr_patch.py:29`·`:194~197`).
  자기 소유 도시에서는 원본 줄 9개 + 자체 줄 2개 = 11줄이 되어 `떠난다`가 스크롤 아래로 밀린다(한 화면에 9줄).
- 증거: 캡처 `build\final2\shots\G2\DPL-S_T2_town_menu_scrolled_leave_pushed_below.png`, `build\final2\logs\G2_obs.md` 597행('원본 줄 9개 + 자체 줄 2개'), `build/final2/g2r2/verdict_B.md` 27행 WB15.
- 바라는 동작: 도시(와 성 안) 메뉴에서 자체 줄 셋 대신 `모드 기능을 연다. (보석 꺼내기, 기부, 병영)` 한 줄이 `떠난다` 바로 앞에 나온다. 누르면 하위 메뉴 `모드 기능을 고르십시오.`에서 조건이 맞는 줄(보석 꺼내기·기부·병영)과 `돌아간다.`가 나온다. 셋 가운데 조건이 맞는 줄이 하나도 없으면 묶음 줄도 나오지 않는다. 하위 메뉴에서 연 화면(보석 꺼내기, 병영)을 닫으면 하위 메뉴로 돌아오고, 기부는 하위 메뉴에 머문다. 자기 소유 도시는 10줄이라 휠을 한 칸 내려야 `떠난다`가 보인다(사용자 결정 U21, `FIX_COMMON.md` 8-6절).
- 방법: 새 빌드 단계 **24단계 `tools/wbmerge/menu_group.py`**(새 파일)가 23단계 뒤의 `menus.txt`에서 묶음 줄과 하위 메뉴를 만든다. `U18`도 이 단계에서 함께 한다.
  - 단계를 새로 두는 까닭: 새 메뉴는 메뉴 목록 맨 끝에만 둘 수 있는데(`FIX_COMMON.md` 8-5절, 6절 조정 4), 23단계가 `menu_nfr_open`을 `menu_camp_mods` 뒤에 더한다(`build\er2\base22`의 메뉴 401개 → `module` 402개, 끝이 `menu_nfr_open`). 15·20·21단계에서 메뉴를 만들면 그 뒤 단계의 메뉴 번호가 밀린다. 메뉴 번호는 세이브에 담긴다(`tools/wbmerge/nfr_data.py:109`의 `BACK` 칸, `tools/wbmerge/test_nfr.py:524`). 세 생성기(15·20·23단계)는 지금처럼 `menu_town`에 줄을 끼우게 그대로 두고, 맨 끝 단계가 모아 옮긴다(21단계 `camp_menu.py`가 행동 메뉴에 한 것과 같은 방식).
  - 사용: `py -I -X utf8 tools/wbmerge/menu_group.py <23단계까지 적용한 모듈> <출력 폴더>`. 인자는 이 둘뿐이다(지시서 1의 `BLD-X01`이 없앤 `--update-layout` 같은 받기만 하는 인자를 두지 않는다). `menus.txt`만 쓴다. 늘 돈다(22·23단계를 건너뛴 빌드에서도. 21단계처럼 스위치 없음). 메뉴 둘을 늘 더하므로 출력 `menus.txt`는 입력과 늘 다르다(`build_complete.ps1:167`의 '아무 파일도 바꾸지 않음' 검사에 걸리지 않는다).
  - 쓰는 부품: 메뉴 줄 읽기·쓰기는 `camp_menu.parse_opts`·`opt_line`(`camp_menu.py:43~58`), 연산 블록은 `wbfmt.parse_block`·`block_tokens`, 연산 조립은 `camp_menu.py`와 같은 `pf_hooks.assemble`, 문구는 `pf_settings.txt`·`font_ok`, 멈춤은 `port_items.PortError`.
  - 상수: `TOWN = 'menu_town'`, `TOWN_OPTS = ['mno_qgp_take_out_town', 'mno_dpl_donate_town', 'mno_nfr_town']`, `TOWN_ANCHOR = 'mno_town_leave'`, `TOWN_MENU = 'menu_town_mods'`, 새 선택지 `mno_town_mods_open`·`mno_town_mods_back`. (`U18` 쪽 상수는 그 항목에.)
  - 새 메뉴의 순서: 목록 끝에 `menu_town_mods`, 그 다음 `menu_camp_view`(`U18`). 묶을 줄이 모자라도 두 메뉴는 늘 만든다 — 묶을 줄 수에 따라 24단계가 더하는 메뉴 수가 달라지지 않게 하려는 것이다. 번호는 기준 전체 빌드에서 402·403번이다. 단계 스위치로 뺀 빌드는 번호가 다르다(예: `-NoNfr`이면 23단계의 `menu_nfr_open`이 없어 401·402번).
  - 묶는 규칙: `menu_town`에 있는 `TOWN_OPTS`를 원래 순서로 모은다(`here`).
    - `len(here) >= 2`: 선택지 줄에서 `here`를 빼고 `TOWN_ANCHOR` 바로 앞에 묶음 줄 `mno_town_mods_open`을 넣는다. 머리 줄 끝의 선택지 수를 맞춘다.
    - `len(here) <= 1`: `menu_town`은 그대로 둔다(한 줄을 묶을 까닭이 없다). `menu_town_mods`는 `돌아간다.` 한 줄만 가진 채 만든다(여는 줄이 없어 닿지 않는다).
  - 묶음 줄의 조건(셋 가운데 하나라도 맞으면 보임): 옮기는 선택지들의 조건 블록을 그대로 이어 붙인 '하나라도' 블록 — `assign :lF 0`, `try_begin`, <첫째 조건 연산들>, `assign :lF 1`, `else_try_begin`, <둘째 조건 연산들>, `assign :lF 1`, …, `end_try`, `eq :lF 1`. `:lF`의 번호는 옮기는 조건들에 나오는 지역 변수 인수(인수의 위 8비트 표식이 17인 것, `wbfmt.TAG_SHIFT`)의 가장 큰 번호 + 1이고, 지역 변수가 하나도 없으면 0이다(도시 쪽은 기준 빌드에서 `:l2`). 조건을 생성기가 따로 적지 않고 그때 입력에 있는 조건을 그대로 쓰는 까닭: DPL 단위의 `R2-WB24`처럼 앞 단계가 조건을 바꾸면 묶음 줄도 저절로 따라간다. 세 조건은 지역 변수를 쓰기 전에 스스로 채우므로(`store_faction_of_party :l0 …`, `assign :l1 reg0`) 이어 붙여도 서로 물들지 않는다. 조건이 `reg1`·`s1`에 값을 넣는 것(보석 수, 나라 이름)은 묶음 줄 글이 고정 문구라 화면에 영향이 없다.
  - 묶음 줄의 결과: `jump_to_menu menu_town_mods`.
  - 하위 메뉴 `menu_town_mods`: 머리 줄은 깃발 `4096`, 글 `모드 기능을 고르십시오.`(21단계의 `menu_camp_mods`와 같은 글), 메시 `none`, 머리 연산은 `call_script qgp_sync`(스크립트가 입력에 있을 때. 보석을 꺼내고 돌아왔을 때 주머니 수를 다시 맞춘다 — 15단계가 `menu_town` 머리에 붙이는 것과 같은 호출, `qualis_stack.py:51`·`:397~399`)와 `call_script set_town_picture`(도시 메뉴 머리의 마지막 연산과 같은 호출. 배경 그림이 도시 메뉴와 같게). 선택지는 옮긴 줄들(조건·글·문 그대로. 결과의 `jump_to_menu menu_town`만 `menu_town_mods`로 바꾼다 — 지금 세 줄에는 그 이동이 없다) + `mno_town_mods_back` `돌아간다.`(조건 없음, 결과 `jump_to_menu menu_town`). 복귀 줄 글에 '도시'를 넣지 않는 까닭: 성 안 메뉴도 `menu_town`을 쓴다.
  - 멈춤: 출력 폴더가 입력 안이거나 `Modules` 아래, 이미 적용된 입력(새 메뉴 이름이 이미 있음), `menus.txt` 개수 불일치, `menu_town`·`TOWN_ANCHOR`가 정확히 1개가 아님, 같은 `TOWN_OPTS` 선택지가 둘 이상, 새 선택지 이름이 이미 있음, 옮기는 조건 블록 하나 안에서 `try_begin`·`try_for_*`와 `end_try`의 수가 맞지 않음(이어 붙이면 '하나라도' 블록이 깨진다), 글꼴에 없는 문자(`pf_settings.font_ok`).
  - 마을 메뉴(`menu_village`)와 성 밖 메뉴(`menu_castle_outside`)는 묶지 않는다. 자체 줄이 각각 하나(`mno_dpl_donate_village`, `mno_nfr_castle`)뿐이다.
  - DPL 단위 `R2-WB03`(조정 3: 약탈된 마을·도적이 점거한 마을, 곧 파티 슬롯 35 ≠ 0 또는 39 ≥ 1에서 기부 줄을 숨김)과 맞는지 확인: 24단계는 `menu_village`를 읽지도 쓰지도 않으므로 그 조건(20단계 `dpl_patch.py:183`의 마을 줄 조건)이 그대로 끝 모듈에 남는다. 시험 `1. 도시 메뉴 묶기`의 '두 메뉴 밖의 줄은 바이트 단위로 같음'이 이것을 지킨다.
  - 묶은 뒤 줄 수: 자체 줄 n개(2~3)가 1줄이 된다. 자기 소유 도시(위 캡처의 상태)는 원본 9줄 + 묶음 1줄 = **10줄로, 한 화면 9줄을 1줄 넘는다**. 사용자 결정 U21(`FIX_COMMON.md` 8-6절)로 이 10줄을 받아들인다: 묶음 줄은 `떠난다` 바로 앞 그대로이고, 자기 소유 도시에서는 휠을 한 칸 내려야 `떠난다`가 보인다. 원본 줄이 8개 이하인 도시(남의 도시 등)에서는 9줄 이하로 한 화면에 든다. 하위 메뉴는 최대 3줄 + 복귀 1줄.
  - 빌드 연결(지시서 1의 BLD 단위가 고친 뒤의 파일 위에서 한다. 줄 번호는 지금 저장소 기준이므로 인용한 글로 찾는다):
    - `tools/build_complete.ps1`: 23단계 블록(`:305~311`)의 닫는 `}` 뒤, `$files = Get-ChildItem $Dst -Recurse -File`(`:312`) 앞에 두 줄 — `Step '24. 메뉴 묶기 (tools\wbmerge\menu_group.py)'`와 `Invoke-TxtPatch '메뉴 묶기' "$toolDir\menu_group.py" 'group_build'`. 21단계(`:296~297`)와 같은 꼴로 조건 없이, 들여쓰기 없이 둔다. 머리 설명 `:23` 뒤에 한 줄(`24단계에서 도시 메뉴와 야영 모드 기능 메뉴의 자체 줄을 하위 메뉴로 묶는다(tools\wbmerge\menu_group.py). 늘 돈다.`).
    - `tools/wbmerge/chain.py`: `STEPS`(`:19~25`) 끝에 `('24_group', 'wbmerge/menu_group.py')`, `BASES`(`:26`. 지시서 1 `BLD-T05`가 `base10b`·`base11`·`base12`를 더한 뒤의 사전)에 `'23_nfr': 'base23'`. 머리말 `:1`·`:6`·`:7`의 단계 범위(`8b~23단계` → `8b~24단계`, 단계 나열 끝에 `→ 24 메뉴 묶기`, 남기는 폴더에 `base23`).
    - `tools/wbmerge/runall.sh`(지시서 1 `BLD-T05`·`BLD-C08`·`BLD-T02` 뒤의 꼴): 폴더 변수 줄에 `B23="$B/base23"`, `run nfr …`과 같은 꼴로 `run menu_group $P tools/wbmerge/test_menu_group.py "$B23" &` 한 줄(어느 묶음 줄이든 그 줄의 `wait` 앞), **`EXPECT`를 1 올린다(지시서 1 끝 63 → 64. 지시서 1에서 OSO2 단위의 `OSO2-X01`이 `run oso_late … test_oso_late.py "$B/module"` 한 줄을 더하며 62 → 63으로 올려 둔다)**, 머리 주석의 폴더 목록에 `base23(24단계)`.
    - `tools/wbmerge/test_build_tools.py`(지시서 1 `BLD-T01`·`BLD-T04`·`BLD-C08`·`BLD-T03`이 더한 절): ① `BLD-T01`이 더한 절 `19~23단계 조건(2차 BLD-T01)`의 검사에 24단계 검사를 더한다(21단계 검사와 같은 꼴): `Step '24.`으로 시작하는 줄이 하나뿐이고 들여쓰기가 없으며 `건너뜀`이 없고, 다음 줄이 `Invoke-TxtPatch '메뉴 묶기' "$toolDir\menu_group.py" 'group_build'`다. ② 그 밖의 단정은 고치지 않고 위 연결만으로 통과해야 한다 — `BLD-T04`의 (가)(`chain.STEPS`의 생성기 순서 = `build_complete.ps1`의 호출 줄에서 뽑은 순서. 이름을 시험에 적어 두지 않고 두 파일에서 뽑아 견주므로 두 파일에 24단계를 함께 더하면 참이고 한쪽에만 더하면 실패한다)와 (나)(묶음이 쓰는 `$B/<이름>` 폴더가 `STEPS` ∪ `BASES` ∪ `{module}` 안: `base23`), `BLD-C08`의 단정(`EXPECT=` 값 = `run ` 호출 수), `BLD-T03`의 단정(시험 파일에 기본 입력 경로가 없다: 새 `test_menu_group.py`에도 걸린다). 실패하면 연결에서 빠뜨린 줄이 있는 것이다.
- 미치는 곳:
  - 새 파일: `tools/wbmerge/menu_group.py`, `tools/wbmerge/test_menu_group.py`.
  - 함께 고칠 곳(코드): `tools/build_complete.ps1:21~23`·`:311` 뒤, `tools/wbmerge/chain.py:1`·`:6`·`:7`·`:19~26`, `tools/wbmerge/runall.sh`(변수 줄·묶음 줄·`EXPECT`·머리 주석), `tools/wbmerge/test_build_tools.py`(위 ①).
  - 함께 고칠 곳(문서, 24단계와 새 경로 때문에 사실이 틀리게 되는 줄):
    - 여는 곳: `HANDOFF.md:30`(쿠알리스 `도시 메뉴`)·`:35`(외교의 `도시·마을 메뉴의 기부` → 도시는 `모드 기능을 연다.` 아래, 마을은 그대로)·`:38`(중립 국가 모집의 도시 메뉴), `docs/FEATURES.md:26`·`:34`·`:123`·`:270`·`:307`, `docs/dpl/README.md:71`, `docs/qualis-stack-design.md:113`·`:209`(설계 서술은 원문을 두고 끝에 날짜와 함께 지금 경로를 덧붙인다).
    - 단계 범위(숫자 `23` → `24`만 바꾼다): `HANDOFF.md:42`(`전체 빌드(1~23단계)`)·`:43`(`8~23단계만 다시 만들기`)·`:79`(`전체 빌드 1~23단계`)·`:80`(`8b~23단계 재생성`), `docs/FEATURES.md:13`(`8~23단계만은`), `docs/TROUBLESHOOTING.md:14`(자체 모드 단계 목록에 `24 메뉴 묶기`). 이 줄들의 나머지 글(스위치 설명, 소요 시간, 묶음 건수 64)은 지시서 3의 BLD 문서 항목(`BLD-D05`·`BLD-D07`·`BLD-D13`)이 지시서 1·2 뒤의 값으로 적는다.
    - 단계 표: `docs/FEATURES.md:34` 뒤(2절 표에 24단계 `메뉴 묶기` 줄: 도시 메뉴의 `모드 기능을 연다. (보석 꺼내기, 기부, 병영)`와 야영 `모드 기능` 메뉴의 `정렬과 보기 기능을 연다.`), `HANDOFF.md:38` 뒤(단계 표에 24단계 줄)와 `:96` 뒤(파일 표의 23단계 줄 다음에 `menu_group.py`, `test_menu_group.py` 줄), `tools/wbmerge/README.md:54` 뒤(생성기 표의 23단계 줄 다음에 24단계 줄).
    - U21: `docs/FEATURES.md` 13절 `알려진 제한` 표의 끝 줄(`:226` `화면 글자 폭`) 뒤에 한 줄 — 대상 칸 '도시 메뉴', 내용 칸 '자기 소유 도시는 원본 줄이 9개라 모드 줄을 하나로 묶어도 10줄이다. 휠을 한 칸 내려야 떠난다 줄이 보인다(2026-12-12 사용자 결정). 다른 도시는 9줄 이하'(`떠난다`는 문서에서 코드 글꼴로). 같은 사실을 `games/mount-blade-warband.md` 202행 근처의 메뉴 줄 수 기록에도 한 줄(한 화면 9줄, 10줄부터 스크롤).
  - 생성 결과에서 바뀌는 레코드: `menus.txt`의 `menu_town` 머리 줄(선택지 수)과 선택지 줄, 목록 끝의 새 메뉴 둘, 첫 줄 아래의 메뉴 수.
  - 건드리지 말 곳: 세 생성기의 끼우는 자리(`qualis_stack.py:403~412`, `dpl_patch.py:182`, `nfr_patch.py:194~197`)와 그 단계 시험(`test_qualis_stack.py:343`·`:481`, `test_dpl.py:979`, `test_nfr.py`. 모두 자기 단계 출력만 본다). 영주 대화에서 병영을 열고 돌아오는 길(`nfr_patch.py:217~221`, `menu_town`으로 복귀)은 그대로 맞다(도시 메뉴에서 연 것이 아니다). `menu_town`의 원본 줄 순서. 묶음 건수를 적은 문서 줄(`HANDOFF.md:52`, `tools/wbmerge/README.md:35`: 지시서 3 `BLD-D05`가 64로 적는다). 야영 메뉴 `menu_camp`: 24단계는 `menu_camp`를 읽지도 쓰지도 않으므로 그 머리의 연산을 고치지 않는다(24단계가 쓰는 것은 `menu_town`·`menu_camp_mods`의 머리 줄 끝 선택지 수와 선택지 줄, 목록 끝의 새 메뉴 둘뿐이고, 새 메뉴의 머리 연산은 `menu_town`·`menu_camp_mods`의 것에서 온다). 그래서 지시서 1 `OSO2-X02`의 단정(`test_oso_late.py`: 끝 모듈 `menu_camp` 머리의 OSO 복귀 훅 6연산 앞에 화면을 바꾸는 연산 `jump_to_menu`·`start_presentation`·`change_screen_*`이 없다)은 24단계 뒤에도 그대로 선다. 시험 `1. 도시 메뉴 묶기`의 '`menu_town`·`menu_camp_mods`의 머리 줄·선택지 줄 밖의 줄은 바이트 단위로 같음'이 `menu_camp` 줄도 지킨다.
  - 같은 파일: `U18`(`menu_group.py`·`test_menu_group.py`).
- 통과 조건:
  - 새 시험 `tools/wbmerge/test_menu_group.py`가 통과한다. 사용 `py -I -X utf8 tools/wbmerge/test_menu_group.py <체인 출력의 base23>`. 지시서 1 `BLD-T03`의 규칙대로 기본 입력을 두지 않는다: 직접 실행했는데 인자가 없으면 `사용: py -I -X utf8 tools/wbmerge/test_menu_group.py <체인 출력의 base23>` 한 줄을 찍고 0이 아닌 코드로 끝난다(검사는 `if __name__ == '__main__':` 진입부에 둔다). 임시 폴더에 생성기를 돌려 본다(`test_camp_menu.py`의 `copy()`·`menus()`·`refuses()`와 같은 꼴의 도우미, `:35~63`).
    - `1. 도시 메뉴 묶기` — 메뉴 수 = 입력 + 2, 끝 두 이름이 `menu_town_mods`·`menu_camp_view`, 기존 메뉴 순서 그대로, `menu_town`·`menu_camp_mods`의 머리 줄·선택지 줄 밖의 줄은 바이트 단위로 같음, `menu_town`의 남은 선택지 순서(자체 줄 셋 자리에 `mno_town_mods_open` 하나, 바로 뒤가 `mno_town_leave`).
    - `2. 묶음 줄 조건` — (구조) 묶음 줄의 조건 블록이 `[assign :lF 0, try_begin] + A + [assign :lF 1, else_try_begin] + B + [assign :lF 1, else_try_begin] + C + [assign :lF 1, end_try, eq :lF 1]`과 연산 단위로 같다(A·B·C = 입력에서 읽은 세 선택지의 조건 블록 그대로, `:lF` = 위 규칙의 번호). (갈래) 시험 안의 작은 함수로 그 블록을 여덟 조합에서 돌린다: 제어 연산(`try_begin`, `else_try_begin`, `end_try`, `assign`, `eq`)만 스스로 처리하고, A·B·C 구간에 든 연산은 그 구간의 참·거짓 값이 거짓이면 구간 첫 연산에서 실패한 것으로(같은 깊이의 다음 `else_try_begin`·`end_try`로 감), 참이면 모두 지나간 것으로 본다. 여덟 조합 모두에서 '블록이 끝까지 통과 ⇔ 셋 가운데 하나라도 참'. 연산 이름은 `port_items.op_name`으로 얻는다(`test_ptw_tweaks.py:117`과 같은 방식). 기존 가짜 엔진을 쓰지 않으므로 해석기에 더할 연산은 없다.
    - `3. 하위 메뉴` — 옮긴 줄의 조건·글·결과·문이 입력과 같음, 복귀 줄 `mno_town_mods_back`이 `menu_town`으로, 머리 줄 깃발 `4096`·글·머리 연산 둘.
    - `4. 멈춤과 일부` — 이미 적용된 입력(출력을 다시 입력으로), 선택지 중복(`mno_dpl_donate_town`을 한 번 더 붙이고 머리 줄 끝의 선택지 수도 1 늘림), `TOWN_OPTS`가 하나뿐인 입력(둘을 빼고 수를 맞춤 → 도시 메뉴 그대로 + 복귀 줄뿐인 하위 메뉴, 메뉴 수는 그래도 + 2), 결과에 `jump_to_menu menu_town`을 붙인 만든 입력에서 그 이동이 하위 메뉴로 바뀜, `try_begin`만 있고 `end_try`가 없는 조건을 가진 만든 입력 → 멈춤.
  - `py -I -X utf8 tools/wbmerge/test_build_tools.py`가 통과한다(위 ①·②. 24단계 검사는 빌드 연결 전에는 거짓이다).
  - 체인을 새로 돌린 출력으로 `bash tools/wbmerge/runall.sh <로그 폴더> <체인 출력>` → `시험 64건, 실패 0건`이고 `summary.txt`에 `menu_group exit=0`(고치기 전 63건). 끝 모듈에서 `grep -c "^menu_town_mods " menus.txt` → 1(고치기 전 0).
- 게임 확인: `X-G05` — 도시 메뉴의 줄 수와 `떠난다`의 자리를 두 곳에서 캡처. 자기 소유 도시(T2 살레온): 자체 줄이 묶음 줄 하나, 모두 10줄이고 휠을 한 칸 내리면 `떠난다`가 보인다(U21로 받아들인 상태). 남의 도시: 9줄 이하로 스크롤 없이 `떠난다`가 보인다. 묶음 줄 → 하위 메뉴에서 `쿠알리스 보석 꺼내기`를 열고 닫으면 하위 메뉴, `주민에게 기부한다`를 누르면 알림이 뜨고 하위 메뉴에 머묾, `돌아간다.` → 도시 메뉴. 중립 국가의 도시에서 `<나라> 병영`을 열고 닫으면 하위 메뉴. 주머니 0개·관계 음수·중립 국가 아님인 도시에서는 묶음 줄이 없다.
- 세이브·번호: 새 메뉴 둘(목록 끝. 기준 전체 빌드에서 402·403번, 단계 스위치로 뺀 빌드는 번호가 다르다). 기존 메뉴 번호와 순서는 그대로. 변수·슬롯 없음. 옛 세이브에서도 바로 새 메뉴 구성으로 보인다(메뉴는 세이브에 담기지 않고 번호만 담긴다).

### U18 (중) 야영 `모드 기능` 메뉴의 보기 기능 세 줄을 한 줄 하위 메뉴로 묶는다
- 묶음: 화면
- 원장·시나리오: CMP-L03, CMP-G01·CMP-G02
- 지금: 끝 모듈의 `menu_camp_mods`(`build\er2\module\menus.txt` 803~804행)는 선택지 11개다: `병종 공방 (PCTF)`, `전체 아이템 상점`, `외교 (…)`, `중립 세력 국가화 (…)`, `중립 국가 지위와 모집`(23단계가 끼움), `기사단 군사 지휘`(조건. 지시서 2의 앞 차례 OSO2 단위 `R2-WC23`이 `tools/wbmerge/omcs_ui.py:34`에서 바꾼 뒤의 글이다. 기준 빌드 `build\er2`에서는 `기사단 군대 지휘`), `소지품 정렬`(조건 `pf_on_inventory_sort`), `세력 관계 보기 (막대 그래프)`(조건 `pf_on_faction_relations`), `부대 정렬 (레벨 높은 순)`(조건 `pf_on_party_sort`), `쿠알리스 보석 꺼내기 (…)`(조건), `행동 메뉴로 돌아간다.`. 조건이 다 맞으면 11줄이고, 10줄부터 스크롤이 생겨 복귀 줄이 화면 밖으로 밀린다.
- 증거: 캡처 `build\final2\shots\G2\X_T1_camp_mods_menu_10_lines_scroll.png`, `build\final2\logs\G2_obs.md` 421행, `build/final2/g2r2/verdict_C.md` 13행 WC01·`verdict_B.md` 50행 WB38.
- 바라는 동작: `모드 기능` 메뉴에서 세 줄 대신 `정렬과 보기 기능을 연다. (소지품, 부대, 세력 관계)` 한 줄이 나온다(세 기능 가운데 하나라도 켜져 있을 때만). 누르면 하위 메뉴 `정렬과 보기 기능을 고르십시오.`에서 켜진 줄과 `모드 기능으로 돌아간다.`가 나온다. `모드 기능` 메뉴는 조건부 줄이 다 켜져도 9줄이고 맨 아래가 `행동 메뉴로 돌아간다.`다.
- 방법: `U17`의 24단계 `menu_group.py`에서 함께 한다(새 메뉴 `menu_camp_view`는 `menu_nfr_open` 뒤여야 하므로 21단계에서 만들 수 없다).
  - 상수: `CAMP_MODS = 'menu_camp_mods'`, `VIEW_OPTS = ['mno_pf_sort_inventory', 'mno_pf_faction_relations', 'mno_pf_sort_party']`, `VIEW_MENU = 'menu_camp_view'`, 새 선택지 `mno_camp_view_open`·`mno_camp_view_back`.
  - 규칙은 `U17`과 같다: `menu_camp_mods`에 있는 `VIEW_OPTS`가 2개 이상이면 빼고, 첫 것이 있던 자리에 묶음 줄을 넣는다(복귀 줄 `mno_camp_mods_back`은 맨 아래 그대로). 묶음 줄 조건은 세 조건의 '하나라도' 블록(`U17`과 같은 꼴, 같은 `:lF` 규칙. 세 조건은 `!eq pf_on_inventory_sort 0`·`!eq pf_on_faction_relations 0`·`!eq pf_on_party_sort 0`으로 지역 변수를 쓰지 않으므로 `:lF`는 `:l0`이다 — 끝 모듈 `menus.txt` 804행), 결과는 `jump_to_menu menu_camp_view`.
  - 하위 메뉴 `menu_camp_view`: 머리 줄의 깃발·메시·머리 연산은 `menu_camp_mods`의 것을 그대로(주머니 수 맞추기와 배경, `camp_menu.py:122`와 같은 방식), 글 `정렬과 보기 기능을 고르십시오.`. 선택지는 옮긴 줄들(조건·글·결과 그대로. 두 정렬은 스크립트만 돌리고 메뉴에 머물고, 세력 관계 보기는 화면을 닫으면 이 하위 메뉴로 온다) + `mno_camp_view_back` `모드 기능으로 돌아간다.`(결과 `jump_to_menu menu_camp_mods`).
  - 줄 수를 센 결과(끝 모듈, 조건부 줄을 다 켬): 병종 공방, 상점, 외교, 중립 세력 국가화, 중립 국가 지위와 모집, 기사단 군사 지휘, **묶음 줄**, 쿠알리스 보석 꺼내기, 돌아가기 = **9줄**(지금 11줄). 하위 메뉴는 최대 4줄.
  - 멈춤: `menu_camp_mods`·`mno_camp_mods_back`가 정확히 1개가 아님, 같은 `VIEW_OPTS` 선택지가 둘 이상, 그 밖은 `U17`과 같다.
- 미치는 곳:
  - 함께 고칠 곳: `tools/wbmerge/menu_group.py`·`test_menu_group.py`(`U17`과 같은 파일), 문서 `docs/FEATURES.md:32`(21단계 줄의 `모드 기능을 연다.` 아래 목록)·`HANDOFF.md:94`·`tools/wbmerge/README.md:52`(모드 기능 메뉴에 남는 줄과 24단계가 묶는다는 사실).
  - 생성 결과에서 바뀌는 레코드: `menus.txt`의 `menu_camp_mods` 머리 줄(선택지 수)·선택지 줄, 목록 끝의 `menu_camp_view`.
  - 건드리지 말 곳: `tools/wbmerge/camp_menu.py:30~31`의 `MODS_OPTS`(21단계는 지금처럼 9개를 옮긴다. `test_camp_menu.py:136` 등 21단계 시험은 21단계 출력만 본다), 23단계가 `mno_dfes_camp` 뒤에 끼우는 자리(`nfr_patch.py:28`·`:193`. `mno_omcs_camp`가 그대로 남아 있어 영향 없다), 세 기능의 설정 변수와 그것을 켜고 끄는 `Pendor 기능 설정` 화면(`U15`가 바꾼 이름). 선택지 `mno_omcs_camp`의 글(`R2-WC23`이 `기사단 군사 지휘`로 바꾼다. 24단계는 선택지를 이름으로 찾으므로 글이 바뀌어도 영향 없다). 야영 메뉴 `menu_camp`: `U17`에 적은 대로 24단계는 `menu_camp` 머리의 연산을 고치지 않는다(새 메뉴 `menu_camp_view`의 머리 연산은 `menu_camp_mods`의 것이다. `OSO2-X02`의 `test_oso_late.py` 단정과 부딪치지 않는다).
  - 같은 파일: `U17`.
- 통과 조건: `test_menu_group.py`의 `5. 야영 보기 기능 묶기` — `menu_camp_mods`의 선택지 수가 입력보다 2 적고(기준 입력 `base23`에서 11 → 9) 마지막이 `mno_camp_mods_back`, 묶음 줄 `mno_camp_view_open`이 첫 보기 줄이 있던 자리, 묶음 줄 조건의 구조와 여덟 조합(`U17`의 `2. 묶음 줄 조건`과 같은 방식: 연산 단위 구조 비교 + 제어 연산만 도는 작은 함수), `menu_camp_view`의 줄(옮긴 셋의 조건·글·결과·문이 입력과 같음)과 복귀 줄(`menu_camp_mods`로), `VIEW_OPTS`가 하나뿐인 만든 입력에서는 `menu_camp_mods`가 그대로이고 `menu_camp_view`는 복귀 줄뿐. 끝 모듈에서 `grep -c "^menu_camp_view " menus.txt` → 1(고치기 전 0).
- 게임 확인: `CMP-G01` — 세 보기 기능과 기사단 군사 지휘·쿠알리스 주머니 조건을 다 켠 세이브(`p23`에서 모드 설정 → `Pendor 기능` 버튼이 여는 `Pendor 기능 설정` 화면으로 셋을 켬, 저장하지 않음)에서 `모드 기능` 메뉴가 9줄이고 스크롤 없이 `행동 메뉴로 돌아간다.`가 보이는지. 묶음 줄 → `소지품 정렬`(메뉴에 머묾)·`세력 관계 보기`(닫으면 하위 메뉴)·`부대 정렬` → `모드 기능으로 돌아간다.` → `모드 기능` 메뉴. 셋을 다 끄면 묶음 줄이 없다.
- 세이브·번호: 새 메뉴 `menu_camp_view`(목록 끝. 기준 전체 빌드에서 403번, 단계 스위치로 뺀 빌드는 번호가 다르다). 기존 번호 그대로. 변수·슬롯 없음(설정 변수 `pf_on_*`는 지금 것).

## 3. 문서

### CMP-D01 (하) 21단계 뒤에도 옛 경로(행동 메뉴 바로 아래)로 적힌 문서 줄
- 묶음: 문서
- 원장·시나리오: CMP-L06, 없음
- 지금: 21단계(`camp_menu.py`) 뒤 모드 기능은 `야영 → 행동을 취하기 → 모드 기능을 연다. → …`로 열린다. 아래 줄들은 행동 메뉴 바로 아래로 적는다.
  - `docs/FEATURES.md:123` — '야영 → 행동 맨 위와 도시 메뉴에서 개수를 정해 꺼낸다',
  - `docs/qualis-stack-design.md:113`·`:209` — '캠프 행동 맨 위 `mno_qgp_take_out`, 도시 메뉴 떠나기 앞',
  - `docs/uis-design.md:284` — '진입: 캠프 → 행동 → `전체 아이템 상점`(…닫으면 행동 메뉴)', `:431`의 같은 경로, `:357`·`:363`(확인 기록 표의 진입 경로와 '닫으면 행동 메뉴'),
  - `tools/wbmerge/uis_patch.py:16` — 머리말의 '진입: 캠프 → 행동 → 전체 아이템 상점 … 닫으면 행동 메뉴로',
  - `tools/pctf/trees/README.md:30` — '캠프 → 행동 → 병종 공방 → PCTF 열기',
  - `docs/dpl/README.md:68` — '야영 → 행동 → 외교'.
- 증거: 위 문서 줄과 코드 줄 `camp_menu.py:30~31`(옮기는 선택지 9개)·`:111`(행동 메뉴에는 여는 줄만 남음). 끝 모듈 `menus.txt` 125~126행의 행동 메뉴는 6줄이다.
- 바라는 동작: 문서의 여는 곳이 게임과 같다.
- 방법: 위 줄들의 경로를 `야영 → 행동을 취하기 → 모드 기능을 연다. → <줄 이름>`으로 고치고, '닫으면'은 '모드 기능 메뉴'로 고친다. 지시서 2의 `U17`·`U18`을 적용한 뒤의 구성으로 적는다(보기 기능 셋은 `정렬과 보기 기능을 연다.` 아래, 병종 공방은 `병종 공방 (PCTF)` → `병종 공방 열기`). 같은 줄의 도시 메뉴 쪽(`docs/FEATURES.md:123`, `docs/qualis-stack-design.md:113`·`:209`)은 `U17`이 지시서 2에서 이미 고쳤다: 남아 있으면 `모드 기능을 연다. (보석 꺼내기, 기부, 병영)` 아래로 함께 고친다. `docs/uis-design.md:357`·`:363`은 2026-11 확인 기록 표의 줄이므로 지우지 않고 뒤에 '21단계 뒤에는 모드 기능 메뉴'를 덧붙인다. 설계 문서의 구현 당시 서술(`docs/qualis-stack-design.md:113`)은 줄 끝에 지금 경로를 덧붙인다.
- 미치는 곳: 위 여섯 파일의 줄. `HANDOFF.md`의 표(25~38행)는 이미 새 경로다(`U17`에서 도시 메뉴 쪽만 고침). 건드리지 말 곳 — `docs/dpl/DPL_02_LOG.md` 5절(날짜가 붙은 구현 기록), `docs/final/`·`docs/archive/`·`reports/`.
- 통과 조건: `git grep -n "캠프 → 행동 → \`전체\|야영 → 행동 → 외교\|행동 맨 위\|캠프 → 행동 → 병종 공방\|진입: 캠프 → 행동" -- docs/FEATURES.md docs/uis-design.md docs/dpl/README.md docs/qualis-stack-design.md tools/wbmerge/uis_patch.py tools/pctf/trees/README.md` → 지금 8건(`FEATURES.md:123`, `dpl/README.md:68`, `qualis-stack-design.md:209`, `uis-design.md:284`·`:357`·`:431`, `trees/README.md:30`, `uis_patch.py:16`). 고친 뒤에는 기록 표의 `uis-design.md:357`(뒤에 지금 경로를 덧붙인 줄)만 남는다.
- 게임 확인: 없음
- 세이브·번호: 해당 없음(문서)

### MISC-D01 (하) 전체 상점 문서의 보급 마차·대상 수 서술이 지금 동작과 다르다 (`O11`과 같은 문서, 함께 고침)
- 묶음: 문서
- 원장·시나리오: MISC-L07, MISC-G07
- 지금: 2026-12-05부터 보급 마차는 값 0이어도 500 디나르 고정으로 팔린다(`uis_patch.py:54`·`:288~293`). 문서는 그 전 상태다.
  - `docs/uis-design.md:304` — '대상 2,775개 = … 값 0 아이템 9', 분류별 '무역품 48',
  - `docs/uis-design.md:306` — 값 0으로 빠지는 9개에 보급 마차를 넣어 적음,
  - `docs/uis-design.md:433` — '식량은 이 빌드에서 14개. `itm_baggage_train`은 … 고정 목록과 평소 무역품 분류 모두에서 빠진다',
  - `docs/FEATURES.md:104` — '아이템 2,775개', `HANDOFF.md:28` — '대상 2,775개'.
  게임에서는 무역품 49개·전체 2,776개이고 보급 마차가 500에 나온다.
- 증거: `build\final2\logs\G2_obs.md` 56행('전체 2776개(80쪽), 무역품 49개(2쪽). 무역품 2쪽 첫 칸에 보급 마차 500 디나르'), 127행. `tmp_CMP_MISC\probe2.out`의 '지금' 줄(전체 2776, 무역품 49, 식량 15).
- 바라는 동작: 문서가 고친 뒤의 게임과 같다.
- 방법: `U19-다`를 적용한 뒤의 수로 적는다(`probe4.out`의 '돌 남김' 줄. 고친 12단계 출력으로 다시 세어 확인): 대상 **2,770개** = 2,834 − 0번 − 튜토리얼·연습 44 − 모델 없는 아이템 5 − 값 0 아이템 8(보급 마차 제외) − 값 1 아이템 6(돌 제외). 분류별 한손 214, 양손 134, 폴암 136, 방패 215, 활과 화살 113, 석궁과 볼트 33, 투척과 총기 76, 머리 599, 몸통 813, 손과 발 196, 말 168, 무역품 47, 책과 기타 26. 식량 15개(보급 마차 포함).
  - `docs/uis-design.md:304`·`:306`: 위 수와 '보급 마차는 값 0이지만 2026-12-05부터 500 디나르 고정으로 판다(`SPECIAL_PRICE`), 값 1 아이템 가운데 돌(`itm_stones`)을 뺀 6개는 2026-12에 뺐다(이름 여섯)'로 고친다. `:308`은 2026-11-28 확인 기록이므로 그대로 두고 뒤에 '그 뒤 바뀐 것' 한 줄(보급 마차 다시 나옴, 값 1 항목 빠짐)을 덧붙인다.
  - `docs/uis-design.md:433`: '식량 15개. 보급 마차는 500 디나르 고정 값, 진입 할인 10%면 칸 가격·차감 450, 정보창은 할인 전 500'(`uis_patch.py:336~338`, `:432`의 서술과 맞춤).
  - `docs/FEATURES.md:104`, `HANDOFF.md:28`: 2,770개.
- 미치는 곳: 위 세 문서의 줄. `docs/TROUBLESHOOTING.md:253`, `games/mount-blade-warband.md:150`, `HANDOFF.md:120`은 지금 동작과 맞다(그대로). 같은 문서: `MISC-C04`(`docs/uis-design.md:433`에 한 구절), `R2-WC18`(`:330`·`:431`), `CMP-D01`(`:284`·`:363`·`:431`). `O11`(`docs/final2/work/G2_FINDINGS.md:159`)은 이 항목에 합친다.
- 통과 조건: `grep -n "2,775\|식량은 이 빌드에서 14개" docs/uis-design.md docs/FEATURES.md HANDOFF.md` → `docs/uis-design.md:308`의 기록 줄 말고는 0건(지금 `uis-design.md:304`·`:308`·`:433`, `FEATURES.md:104`, `HANDOFF.md:28`).
- 게임 확인: `MISC-G07`(수정 전 통과. 고친 뒤에는 `U19-다`의 `MISC-S03` 확인에서 수 2770·47을 함께 본다)
- 세이브·번호: 해당 없음(문서)

### MISC-C04 (하) 보급 마차의 값 500이 전체 상점 밖(기사단 요새 창고 판매)에도 걸리는 것이 문서에 없다
- 묶음: 문서
- 원장·시나리오: MISC-L07, MISC-G09·MISC-G14
- 지금: 12단계가 `item_kinds1.txt`의 보급 마차 값을 0 → 500으로 쓴다(`uis_patch.py:54`·`:165~180`·`:293`). 값을 읽는 다른 곳에도 걸린다: 기사단 요새 창고의 분류 스크립트는 값이 0보다 크면 '넣을 수 있음·팔 수 있음'으로 보므로(`tools/wbmerge/oso_scripts.py:547~548`) 보급 마차가 창고 일괄 판매 대상이 되고, 판매가는 값 × 접두사 배율 × `sell_pct`%(`:551~555`, 기본값 `tools/wbmerge/oso.json:15`의 20 → 100 디나르, 줄어든 양은 비례)다. 원본에서 선술집 주인이 전리품 2개로 주는 보급 마차(`games/mount-blade-warband.md:150`)도 그렇게 팔 수 있다. 문서(`HANDOFF.md:120`, `docs/TROUBLESHOOTING.md:253`, `games/mount-blade-warband.md:150`)에는 '정보창도 500', '되팔기 이득 없음'만 있다.
- 증거: 문서 줄 `games/mount-blade-warband.md:150`과 코드 줄 `oso_scripts.py:547~548`·`:551~555`. 게임 관찰 `build\final2\logs\G2_obs.md` 128행(창고 `기타` 15개 모두 '팔 수 있는 것'), 445행(상인에게 되팔 때 정보창 `판매가: 100`).
- 바라는 동작: 코드는 그대로. 문서에 이 동작이 적혀 있다. 코드를 바꾸지 않는 까닭: 500에 사서 100에 파는 것이라 되팔기 이득이 없고, 창고 판매에서 보급 마차만 빼라는 결정이 없다.
- 방법: `games/mount-blade-warband.md:150`의 끝에 '아이템 값이 500이 되어 기사단 요새 창고의 재고 판매 대상에 든다(판매가 값의 `sell_pct`%, 기본 20% = 100 디나르). 원본 상인에게 되팔 때 정보창 판매가 100(2026-12-11 게임 확인)'을 더한다. `docs/uis-design.md:433`(`MISC-D01`에서 고치는 줄)에도 같은 사실 한 구절.
- 미치는 곳: `games/mount-blade-warband.md:150`, `docs/uis-design.md:433`. `HANDOFF.md:120`·`docs/TROUBLESHOOTING.md:253`은 틀린 줄이 아니므로 그대로. 코드·시험은 건드리지 않는다.
- 통과 조건: `grep -n "재고 판매\|sell_pct" games/mount-blade-warband.md` → 150행에 1건(지금 0건).
- 게임 확인: `MISC-G14` — 보급 마차 1개를 창고에 넣고 `재고`의 `기타`에서 '팔 수 있는 것'에 들어가는지, 판매 확인 창의 금액이 설정 비율대로인지(수정 전에는 창고 칸에서 마차를 눈으로 찾지 못하고 수로만 판정, `G2_obs.md` 128행). `MISC-G09`는 수정 전 통과.
- 세이브·번호: 해당 없음(문서)

## 4. 항목 대조

| ITEMS의 ID | 지시서의 자리 | 상태 |
| --- | --- | --- |
| CMP-T01 | 1절 CMP-T01 | 썼음 |
| CMP-T02 | 1절 CMP-T02 | 썼음 |
| CMP-U01 | 2절 V057 | 다른 항목에 합침(V057) |
| CMP-D01 | 3절 CMP-D01 | 썼음 |
| MISC-T01 | 1절 MISC-T01 | 썼음 |
| MISC-C01 | 1절 MISC-C01 | 썼음 |
| MISC-T02 | 1절 MISC-T02 | 썼음 |
| MISC-C03 | 1절 MISC-C03 | 썼음 |
| MISC-T03 | 1절 MISC-T03 | 썼음 |
| MISC-T04 | 1절 MISC-T04 | 썼음 |
| MISC-C04 | 3절 MISC-C04 | 썼음(문서로) |
| MISC-D01 | 3절 MISC-D01 | 썼음 |
| MISC-D02 | (지시서에서 뺌) | 검수 세션 몫으로 옮김: 고칠 곳이 `docs/final2/work/SCENARIOS.md:262`뿐이라 수정 지시서에 넣지 않는다(`build\final2\g4\x\verdict_CMP_MISC.md`의 `검수 세션 몫`) |
| MISC-X01 | 1절 MISC-X01 | 썼음 |
| CMP-C01 | 1절 CMP-C01 | 썼음 |
| MISC-C05 | 1절 MISC-C05 | 썼음 |
| V057 | 2절 V057 | 썼음(PCTF 쪽 자리까지 한 항목) |
| V097 | 2절 V097 | 썼음 |
| O11 | 3절 MISC-D01 | 다른 항목에 합침(MISC-D01) |
| U15 | 2절 U15 | 썼음 |
| MISC-C02 | 1절 MISC-C02 | 썼음 |
| MISC-U01 | 1절 MISC-U01 | 썼음(시험 보강만) |
| R2-WC18 | 2절 R2-WC18 | 썼음 |
| U17 | 2절 U17 | 썼음(U21 반영: 자기 소유 도시는 10줄. 새 24단계, 묶음 `EXPECT` 63 → 64) |
| U18 | 2절 U18 | 썼음 |
| U19-다 | 2절 U19-다 | 썼음(조정 1 반영: 돌은 남기고 6개를 뺌) |

`NEEDS_CONTEXT`: 없음.
