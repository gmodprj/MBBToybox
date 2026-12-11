# NFR 검수 (G1b)

Dec 11, 2026 · @claude

대상: 빌드 23단계 중립 국가 지위와 모집(`tools/wbmerge/nfr_patch.py`·`nfr_data.py`·`nfr_logic.py`·`nfr_ui.py`, 시험 `test_nfr.py`), 원장 줄 NFR-L01~NFR-L48. 기준 빌드 `build\final2\base`(입력 `base22`, 결과 `module`). 고치지 않고 결함과 근거만 적었다.

돌린 것: `py -I -X utf8 tools/wbmerge/test_nfr.py build/final2/base/base22` → 종료 코드 0, `기능 시험 통과`, `ok` 281줄(기준 기록 `build\final2\base_log\nfr.log`와 같은 수). 기록 `scratch\NFR\test_run.log`. 그 밖에 scratch 폴더의 확인 스크립트 5개(`dump.py`·`quest_calls.py`·`fail_ctx.py`·`data_chk.py`·`demo.py`)를 돌렸고 출력은 같은 폴더의 txt다.

## 1. 판정 요약

지적 24건: 상 1, 중 5, 하 18.

- NFR-C01(상): 퀘스트 성공 점수 갈고리가 스크립트 `finish_quest`에만 있는데, 기준 빌드에서 그 스크립트를 부르는 곳은 대화 3곳(퀘스트 3종)뿐이다. 그 밖의 영주 퀘스트는 `succeed_quest` 뒤 대화에서 `end_quest`로 끝나 점수가 오르지 않는다.
- NFR-C03(중): 전투 점수의 '그 나라의 적' 판정이 관계 음수뿐이라, 산적 세력(`fac_outlaws` 등) 부대를 이겨도 조건을 채운 나라마다 점수가 오른다(기준 빌드 `factions.txt`에서 13세력 가운데 10세력이 `fac_outlaws`와 음수). 설계 문구는 '전쟁 중인 세력'.
- NFR-C04(중): 치트 `즉시 건국`이 플레이어 세력 거점도 확인 없이 넘긴다(해석기에서 재현).

## 2. 지적

| ID | 심각도 | 관점 | 원장 줄 | 문제(무엇이 어떻게 틀리는가, 사용자에게 보이는 결과) | 근거 `파일:줄` | 실패를 보이는 방법(직접 돌렸으면 결과) | 고치는 안 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NFR-C01 | 상 | C5 원본 훅 | NFR-L15 | 퀘스트 성공 점수(+10 x 완료율)가 대부분의 영주 퀘스트에서 오르지 않는다. 갈고리는 스크립트 `finish_quest` 머리에만 있고, 기준 빌드 전체에서 그 스크립트를 부르는 곳은 `conversation.txt` 3곳(`qst_lend_surgeon`·`qst_capture_prisoners`·`qst_troublesome_bandits`)뿐이다. 마지막 것은 의뢰인이 영주가 아니라 `nfr_quest`의 직업 조건에서 걸러지므로 실제로 점수가 오르는 것은 2종이다. 그 밖의 퀘스트는 `succeed_quest`(67곳) 뒤 `end_quest`(94곳)로 끝난다. 사용자에게는 그 나라 영주 퀘스트를 끝내도 `지위 점수 +n` 알림이 없다 | `tools/wbmerge/nfr_patch.py:41`, `nfr_logic.py:171~174`, `docs/nfr/NFR_01_DESIGN.md:52`, `docs/FEATURES.md:305`, `build\final2\g1b\scratch\NFR\quest_calls.txt`(`finish_quest` 줄) | 돌림: `py -I -X utf8 scratch\NFR\quest_calls.py build\final2\base\module` → `finish_quest`는 `conversation.txt` 3곳, `scripts.txt`·`menus.txt`·`triggers.txt`·`simple_triggers.txt`·`mission_templates.txt` 0곳. `test_nfr.py`는 통과(NFR-T01) | 성공으로 끝나는 길에 건다: `succeed_quest` 스크립트 머리 또는 `end_quest` 머리에서 `check_quest_succeeded`로 가름(`finish_quest`가 `end_quest`를 거치면 두 번 세지 않게 표시를 둠). 완료율이 없는 길은 100%로 볼지 결정 필요 |
| NFR-C02 | 중 | C5 원본 훅 | NFR-L15 | 퀘스트 실패 감점(−5)이 기한 초과·포기·취소로 끝난 퀘스트에는 적용되지 않는다. 갈고리는 스크립트 `fail_quest` 머리(호출 37곳)에 있는데, 스크립트 `abort_quest`(호출 31곳)는 스크립트가 아니라 연산 `fail_quest`를 직접 쓴다 | `nfr_patch.py:42`, `scratch\NFR\dump2.txt:242`(`abort_quest` 연산 240), `scratch\NFR\quest_calls.txt`(`fail_quest`·`abort_quest` 줄), `NFR_01_DESIGN.md:53` | 돌림: `dump.py … script:abort_quest` → 연산 240이 `fail_quest :l0`(스크립트 호출 아님). `quest_calls.py` → `abort_quest` 31곳 | NFR-C01과 같은 자리(`end_quest` 머리)에서 `check_quest_failed`로 가르거나 `abort_quest` 머리에도 건다. 포기·기한 초과를 실패로 셀지 결정 필요 |
| NFR-C03 | 중 | C1 논리 | NFR-L16 | 전투 점수의 적 판정이 '적 부대 세력과 그 나라의 관계 < 0'뿐이다. 기준 빌드 `factions.txt`에서 `fac_outlaws`와 관계가 음수인 국가 세력이 10개(싱갈·농민 반란군·이단자 빼고 전부)이고 `fac_forest_bandits`·`fac_mountain_bandits`·`fac_deserters`·기사단 세력도 여럿과 음수다. 조건(봉신이거나 관계 20 이상)을 채운 나라가 여럿이면 산적 한 무리를 이길 때마다 그 나라들 점수가 모두 오르고, 지면 모두 −2다. 설계는 '그 나라와 전쟁 중인 세력의 부대' | `nfr_logic.py:180~184`(182행 `store_relation`·`!ge :l10 0`), `NFR_01_DESIGN.md:54`, `nfr_data.py:122`(설정 이름 `그 나라의 적에게 이김`), `scratch\NFR\data_chk.txt`('관계 음수' 줄) | 돌림: `py -I -X utf8 scratch\NFR\data_chk.py base22 module` → 국가 세력별 관계 음수 세력 목록. 게임 판정은 NFR-G15(산적 전투로) | '적'의 뜻을 정한다(왕국·국가 사이의 전쟁만인지). 전쟁만이면 적 세력이 왕국·DFES 국가일 때만 세거나 외교 상태 스크립트로 판정 |
| NFR-C04 | 중 | C8 치트 | NFR-L33 | 치트 `즉시 건국 (가까운 거점)`이 고르는 거점 조건이 '그 세력 것이 아님'뿐이라 플레이어 세력의 도시·성도 고르고, 누르면 확인 없이 바로 넘어간다(치트 화면 안내대로 세이브에 남음). 가까운 거점이 없을 때(`ge :l3 0` 실패)는 문구도 없다 | `nfr_logic.py:85~92`(88행 `!eq :l6 :l1`), `tools/wbmerge/dfes_hooks.py:9~10`(`dfes_capture`에 소유 조건 없음), `nfr_ui.py:38`·`234`·`41` | 돌림: `py -I -X utf8 scratch\NFR\demo.py base22 <scratch 안 폴더>` → `fac_player_supporters_faction` 거점 곁에서 `nfr_cheat_found` → 그 거점이 넘어가고 `…차지해 나라를 세웠습니다.`(`scratch\NFR\demo.txt` 마지막 줄) | 플레이어 세력(`fac_player_supporters_faction`·`players_kingdom`) 거점을 빼거나, 누르면 대상 거점 이름을 보이는 확인 단계를 둔다 |
| NFR-C05 | 하 | C1 논리 | NFR-L15, NFR-L29 | 설정 `그 나라 영주 퀘스트 성공`을 0으로 두어도 성공 한 번에 +1이 오른다(`val_max :l5 1`). 다른 점수원(전투·선물)은 0이면 오르지 않는다 | `nfr_logic.py:173` | 돌림: `demo.py` → 설정 0·완료율 100에서 점수 100 → 101(`demo.txt`) | 최소 +1은 설정 값이 1 이상일 때만 |
| NFR-C06 | 하 | C1 논리 | NFR-L22 | 모집이 한 명도 안 됐는데 `…일부만 모집합니다.`가 먼저 나온다. (1) 부대 자리 0: 그 문구 뒤 `모집할 병력을 고르십시오.`, 수량 칸은 0으로 지워짐. (2) 돈 부족: 그 문구 뒤 `돈이 모자랍니다.`, 수량 칸은 한도로 줄어든 값으로 바뀐 채 남음(원장은 '바뀐 것 없음') | `nfr_logic.py:124`·`126`·`128~129` | 돌림: `demo.py` → 자리 0·수량 5: 문구 두 줄, 모집 0, 수량 칸 0. 돈 1·수량 99: 문구 두 줄, 수량 칸 30(`demo.txt`) | 줄인 뒤 합이 0이면 까닭(자리 없음·한도 다 씀) 문구 하나만, `일부만` 문구는 실제로 모집한 갈래에서만 |
| NFR-C07 | 하 | C1 논리 | NFR-L07, NFR-L29 | 설정의 영웅 상위·최상위 비율을 각각 0~100으로만 자르고 합이 100을 넘는지 보지 않는다. 합이 넘으면 특수가 0이 되고 최상위 몫이 줄지만 화면 안내는 '나머지'만 적는다 | `nfr_ui.py:205`, `nfr_logic.py:44~46`, `nfr_ui.py:35` | 돌림: `demo.py` → 상위 80 + 최상위 80에서 난수 80·99 모두 최상위 틀(`demo.txt`) | 최상위 상한을 100 − 상위로 자르거나, 합이 넘을 때의 결과를 안내에 적음 |
| NFR-C08 | 하 | C6 꺼짐 | NFR-L10 | 이단자 야전 영웅 부대 보충(`nfr_field`)이 DFES 하루 보충 조건 밖에서 돈다. `dfes_mend`의 본문은 그 세력의 하루 보충 수치가 0보다 클 때만 돌지만 NFR 갈고리는 그 조건 블록 뒤(스크립트 끝)에 붙어, 하루 보충을 0으로 둔 세력에서도 하루 한 번 영웅 틀이 붙는다 | `nfr_patch.py:37`·`145~146`, `tools/wbmerge/dfes_power.py:60~61`, `test_nfr.py:821`(끝에 붙은 것만 단정) | 읽음(돌리지 않음). 게임은 4절 | 하루 보충 0을 따를지 정하고, 따른다면 `nfr_field` 안에서 같은 수치를 본다 |
| NFR-C09 | 하 | C1 논리 | NFR-L09 | 부대 틀 인원 하한이 설계 범위(한 묶음 약 8~15, 특수 3~6)보다 낮게 나온다. 인원을 병종 수로 나눠 내림하므로 상위·가신 틀은 합 5~15(병종 5개)·6~12(6개)가 있고, 특수 틀은 싱갈·무법 기사 2~6, 이단자 4 고정이다 | `nfr_data.py:164~167`, `NFR_01_DESIGN.md:38`, `scratch\NFR\data_chk.txt`(`h1`~`h1c` 줄) | 돌림: `data_chk.py` → 종류별 `병종 수 x (최소, 최대) = 합` 표 | 합 기준으로 나머지를 앞 병종에 나눠 주거나, 문서의 범위를 실제 값으로 고침 |
| NFR-C10 | 하 | C1 논리 | NFR-L16 | '같은 전투' 판정이 (게임 시각, 적 부대 번호)뿐이다. 같은 시각 안에 같은 부대와 다시 싸우면(물러났다가 다시 붙음) 두 번째 결과는 점수에 들어가지 않는다. `g_enemy_party`가 음수면 아무 일도 없다 | `nfr_logic.py:176~178` | 읽음(돌리지 않음). 시험은 `fresh=False`로 같은 전투 한 번만 봄(`test_nfr.py:243~244`) | 결과를 센 뒤 만남이 끝날 때 기록을 지우거나, 승패 값도 기록에 넣음 |
| NFR-T01 | 중 | T 시험 공백 | NFR-L15 | 퀘스트 시험이 `nfr_quest`를 직접 부르고(`points` 3-5), 갈고리 시험은 `finish_quest`·`fail_quest` 머리에 줄이 들어갔는지만 본다. 원본에서 퀘스트가 실제로 끝나는 길(`succeed_quest`·`end_quest`·`abort_quest`)을 지나는 시험이 없어 NFR-C01·NFR-C02가 있어도 281건이 모두 통과한다 | `test_nfr.py:209~225`, `822~823` | 돌림: 위 시험 통과 + `quest_calls.txt` | 입력 모듈에서 `finish_quest`·`fail_quest` 호출 수를 세어 영주 퀘스트 목록과 대조하는 단정, 또는 `end_quest` 경로를 해석기로 돌리는 시험 |
| NFR-T02 | 중 | T 시험 공백 | NFR-L07, NFR-L08, NFR-L11 | 보충 시험이 `nfr_pick`을 직접 부르고, 갈고리 시험은 자리(틀 붙이기 바로 앞)와 나머지 연산이 그대로인지만 본다. 원본 `cf_reinforce_party` 전체를 돌려 붙는 틀이 바뀌는지 단정하는 시험이 없어, 앞 단계가 `:l3`(선두 병종)·`:l8`(고른 틀)의 뜻을 바꿔도 통과한다. 기준 빌드에서는 디코드로 뜻이 맞는 것을 확인했다 | `test_nfr.py:94~119`, `817~820`, `nfr_patch.py:36`, `scratch\NFR\dump1.txt`(`cf_reinforce_party` 연산 124~125 앞뒤) | 돌림: `dump.py … script:cf_reinforce_party` → `:l3`은 부대 종류 13일 때만 선두 병종, `:l8`은 고른 틀, 갈고리 뒤가 `try_begin`·`gt :l8 0`·`party_add_template :l0 :l8` | 해석기로 `cf_reinforce_party`를 영웅 부대에 돌려 붙은 틀 이름을 단정 |
| NFR-T03 | 하 | T 시험 공백 | NFR-L10, NFR-L16, NFR-L22, NFR-L27, NFR-L29, NFR-L33, NFR-L47 | 경계와 문구를 단정하지 않는 곳: 한도 다 씀 문구와 조건 미달 문구 두 가지(`rc_full`·`rc_c1`·`rc_c2`, `test_nfr.py`에 그 문구 없음), 부대 자리 0, 돈 부족 때 수량 칸, 상위 + 최상위 합 100 초과, 퀘스트 성공 0, 즉시 건국의 플레이어 거점·DFES 꺼짐(`give_center_to_faction`은 결과만 흉내), 하루 보충 0에서의 `nfr_field`, 산적 세력과의 전투. NFR-C04~NFR-C08이 있어도 통과한다 | `test_nfr.py:398~404`, `785~789`, `227~250`, `363~391`, `121~140`(해당 사례 없음), `docs/final2/work/SCENARIOS.md` 4절 NFR 표(429~479행) | 돌림: `demo.py`의 다섯 사례가 모두 재현되는데 `test_nfr.py`는 통과 | 위 사례를 시험에 더함 |
| NFR-U01 | 하 | U 화면 | NFR-L28, NFR-L46 | 설정 화면 `기본값` 버튼이 붉은 글자가 아니다(R10: 초기화·기본값은 붉은 글자). 누르면 확인 없이 수치 10개·`켜기`·`치트 사용`·`조건 없이 모집`이 한 번에 되돌아간다 | `nfr_ui.py:199`·`206`, `docs/final2/work/RULES2.md:29` | 읽음(색 연산 없음). 게임은 NFR-G02 | 버튼에 `O.color(O.RED)` |
| NFR-U02 | 하 | U 화면 | NFR-L28, NFR-L34, NFR-L46 | 설정 화면과 치트 화면의 복귀 버튼 이름이 `닫기`다. 둘 다 닫히지 않고 현황 화면으로 돌아간다. R21은 설정 화면 `완료`, 그 밖 `뒤로` | `nfr_ui.py:23`·`75`·`199`·`207`·`230`·`245`, `RULES2.md:45` | 읽음 | 설정은 `완료`, 치트는 `뒤로`(Esc 안내 문구도 같이) |
| NFR-U03 | 하 | U 화면 | NFR-L34, NFR-L46 | 치트 화면 세력 버튼 첫 열(가운데 x 140, 폭 190)의 왼쪽 끝이 x 45로 왼쪽 카드(x 50~460) 밖으로 5 나온다. 시험의 범위 기준은 x 40이라 걸리지 않는다 | `nfr_ui.py:216`·`218~219`, `tools/wbmerge/test_dfes.py:1510` | 읽음(좌표 계산). 실제 그림은 NFR-G26 | 첫 열 가운데를 150으로(둘째 열 360) |
| NFR-U04 | 하 | U 화면 | NFR-L34, NFR-L46 | 치트 화면에서 고른 세력 버튼을 초록(`O.GREEN`, 뜻 '충족')으로 칠한다. R7·R21은 고른 것을 붉은 글자로 | `nfr_ui.py:219`, `tools/wbmerge/oso_ui.py:16`, `RULES2.md:26`·`45` | 읽음. 게임 버튼에 색이 먹는지는 NFR-G26 | `O.RED` |
| NFR-D01 | 하 | D 문서 | NFR-L02, NFR-L09, NFR-L48 | 부대 틀 수가 문서 두 곳에서 52다. 코드는 78(세력마다 6) | `tools/wbmerge/README.md:54`, `tools/build_complete.ps1:308`(주석), `nfr_data.py:130~133`, `nfr_patch.py:7` | 읽음 | 두 곳을 78(세력마다 상위 3묶음·최상위·특수·가신 정예)로 |
| NFR-D02 | 하 | D 문서 | NFR-L05, NFR-L48 | 설계 문서의 세력 칸 목록이 '점수, 지위, 주 시작 시각, 등급별 이번 주 모집 수 4, 마지막 알림 지위'(8칸)다. 코드는 점수·알린 지위·주 시작·등급별 수 4(7칸)이고 지위는 저장하지 않고 점수에서 계산한다 | `docs/nfr/NFR_01_DESIGN.md:21`, `nfr_data.py:107~108`, `nfr_logic.py:152` | 읽음 | 문서에서 '지위'를 뺌 |
| NFR-D03 | 하 | D 문서 | NFR-L48 | 완결 문서 5절이 지적 수를 12건(important 1·minor 6·nit 5)이라 적지만 표는 11줄이고 마지막 줄이 'nit 3'이라 11이나 13으로만 세어진다 | `docs/nfr/NFR_03_COMPLETE.md:101`·`105~115` | 읽음 | 표를 지적 하나에 한 줄로 맞추거나 수를 고침 |
| NFR-X01 | 하 | X 정리 | NFR-L02 | 쓰이지 않거나 겹친 것: `ELSE` 가져오기(`nfr_logic.py:4`), `ROWS`(`nfr_data.py:97`), 문구 `camp`(빠른 문자열 `qstr_nfr_camp`는 만들어지지만 메뉴는 `ENTRY['camp']`를 직접 씀, `nfr_ui.py:19`·`nfr_patch.py:193`), `cfg_reg`가 `nfr_logic.cfg`와 같은 본문(`nfr_ui.py:111~112`·`nfr_logic.py:12~14`), 시험의 `getattr(P, 'HOOKED', {})`(`nfr_patch`에 `HOOKED` 없음, `test_nfr.py:882`), 예비 변수 `nfr_pad_2`·`nfr_pad_3`(`nfr_data.py:127`, 세이브 번호라 빼지 않음) | 왼쪽 칸 | 읽음·검색 | 안 쓰는 이름을 지움. 빠른 문자열은 목록 끝이라 지우면 뒤 번호가 당겨지는지 확인 뒤(변수는 그대로 둠) |
| NFR-X02 | 하 | X 정리 | NFR-L01 | `test_nfr.py`를 인자 없이 돌리면 옛 빌드 `build\sai5\module`을 입력으로 쓴다. 묶음은 `base22`를 주므로 영향은 손으로 돌릴 때뿐 | `test_nfr.py:15`, `tools/wbmerge/runall.sh:17` | 읽음 | 기본 경로를 없애고 인자를 필수로 |
| NFR-X03 | 하 | X 맞물림(계약) | NFR-L07, NFR-L10, NFR-L15, NFR-L16, NFR-L17 | 다른 단계가 만든·고친 스크립트에 거는 갈고리가 지역 변수의 뜻을 검사하지 않는다(자리 문양만 봄). 23단계가 기대하는 계약: `cf_reinforce_party`(18·20단계도 고침)에 `try_begin`·`gt :l8 0`·`party_add_template :l0 :l8`이 한 곳, `:l0` 부대·`:l3` 선두 병종·`:l8` 틀. `dfes_mend`(20단계도 고침)의 `:l0`이 세력 번호이고 끝까지 닿음. `dpl_gift`의 `:l0` 받는 병종·`:l1` 금액·끝의 `reg0` 1 = 성공, `:l20`·`:l21` 안 씀. `dpl_donate`의 `:l0` 거점, `:l20`~`:l23` 안 씀. `finish_quest`·`fail_quest`의 첫 매개변수 연산. 승리·패배 메뉴 머리의 맨 앞에 `nfr_battle`(뒤에 OMCS·보석 주머니 처리). 기준 빌드에서는 디코드로 모두 맞았다 | `nfr_patch.py:36~45`·`138~151`, `docs/final2/work/X_DIFF.md` 2절 23단계·3-4절, `scratch\NFR\dump1.txt`·`dump2.txt`·`dump3.txt` | 돌림: `dump.py`로 기준 빌드의 해당 스크립트·메뉴 머리를 풀어 확인 | 계약을 `tools/wbmerge/README.md`에 적고, 지역 변수 뜻은 NFR-T02 같은 실행 시험으로 지킴 |
| NFR-X04 | 하 | X 맞물림(R22) | NFR-L31 | R22는 치트 칸의 이름·자리·켰을 때의 버튼이 OSO·OMCS·NFR에서 같은 방식이어야 한다고 적는다. `치트 사용` 문구는 `nfr_ui.py`에만 있고, OSO·OMCS는 설정 화면의 `치트` 버튼으로 치트 화면을 열어 그 안의 체크박스로 켠다. 어느 쪽에 맞출지는 OSO 단위와 함께 정할 일 | `nfr_ui.py:34`·`193~194`, `tools/wbmerge/oso_cheat.py:3`·`29`·`39`, `RULES2.md:46` | 돌림: `tools/wbmerge`의 py에서 `치트 사용` 검색 → `nfr_ui.py:34`, `test_nfr.py:702`뿐 | 규칙 문장을 실제 방식에 맞추거나 한쪽 화면을 맞춤(결정 필요) |

## 3. 원장 줄 대조

| 원장 줄 | 코드를 끝까지 읽었는가 | 시험이 이 줄을 단정하는가(예 / 일부: 무엇이 빠짐 / 아니오) | 지적 ID(없으면 '없음') |
| --- | --- | --- | --- |
| NFR-L01 | 예(`nfr_patch.check_input`, `chain.py:25`, `runall.sh:17`, `build_complete.ps1:305~310`) | 일부: 거부 4건은 단정. `-NoNfr`와 앞 단계 건너뜀 조건은 시험 없음 | NFR-X02 |
| NFR-L02 | 예 | 예 | NFR-D01, NFR-X01 |
| NFR-L03 | 예 | 아니오(옛 세이브를 불러오는 시험 없음) | 없음(4절) |
| NFR-L04 | 예 | 아니오 | 없음(4절) |
| NFR-L05 | 예 | 일부: 가져올 때의 구역 겹침 assert뿐. 화면을 연 뒤 12·13번째 세력 점수가 남는지 직접 단정 없음 | NFR-D02 |
| NFR-L06 | 예(등급표 161칸, 서로 다른 병종 150종을 스크립트로 셈) | 일부: 상위 18 초과·중복·줄 60 초과 사례 없음 | 없음 |
| NFR-L07 | 예(원본 `cf_reinforce_party` 디코드 포함) | 일부: 원본 스크립트 전체 실행 없음 | NFR-C07, NFR-T02, NFR-X03 |
| NFR-L08 | 예(가신 범위 52명·120명에 영웅 목록이 겹치지 않음을 스크립트로 확인) | 일부: 같음 | NFR-T02 |
| NFR-L09 | 예 | 예 | NFR-C09, NFR-D01 |
| NFR-L10 | 예 | 일부: 하루 보충 0 사례 없음 | NFR-C08, NFR-T03 |
| NFR-L11 | 예 | 일부: `nfr_pick` 직접 호출로만 | NFR-T02 |
| NFR-L12 | 예 | 예 | 없음 |
| NFR-L13 | 예 | 예 | 없음 |
| NFR-L14 | 예 | 예 | 없음(4절) |
| NFR-L15 | 예(원본 `finish_quest`·`fail_quest`·`abort_quest` 디코드, 호출 수 셈) | 일부: 원본에서 퀘스트가 끝나는 길을 지나지 않음, 설정 0 없음 | NFR-C01, NFR-C02, NFR-C05, NFR-T01 |
| NFR-L16 | 예(승리·패배 메뉴 머리 디코드) | 일부: 왕국 세력 한 사례뿐. 산적 세력, 같은 시각 재전투, `g_enemy_party` 음수 없음 | NFR-C03, NFR-C10, NFR-T03, NFR-X03 |
| NFR-L17 | 예(원본 `dpl_gift`·`dpl_donate` 디코드) | 일부: 설정 0 없음 | NFR-X03 |
| NFR-L18 | 예 | 예 | 없음 |
| NFR-L19 | 예 | 일부: 지위 5와 관계 40·59 경계 없음 | 없음 |
| NFR-L20 | 예 | 일부: 주 시작 0이고 시각이 168 미만인 첫 주 없음 | 없음 |
| NFR-L21 | 예(원본 `game_get_join_cost` 디코드) | 예 | 없음 |
| NFR-L22 | 예 | 일부: 자리 0, 돈 부족 때 수량 칸, `party_add_members` 결과 없음 | NFR-C06, NFR-T03 |
| NFR-L23 | 예 | 예 | 없음 |
| NFR-L24 | 예 | 예 | 없음 |
| NFR-L25 | 예 | 일부: 숫자 상자 상한 값 자체는 단정 없음 | 없음(4절) |
| NFR-L26 | 예 | 예 | 없음 |
| NFR-L27 | 예 | 일부: `rc_full`·`rc_c1`·`rc_c2` 없음 | NFR-T03 |
| NFR-L28 | 예 | 예 | NFR-U01, NFR-U02 |
| NFR-L29 | 예 | 일부: 비율 0, 합 100 초과, 점수원 0 없음 | NFR-C05, NFR-C07, NFR-T03 |
| NFR-L30 | 예 | 일부: 보충·점수는 단정. 꺼진 채 병영·대화 선택지가 걸러지는 것은 단정 없음 | 없음 |
| NFR-L31 | 예 | 예 | NFR-X04 |
| NFR-L32 | 예 | 예 | 없음 |
| NFR-L33 | 예(`dfes_capture`·`dfes_found` 원본 포함) | 일부: 플레이어 거점·DFES 꺼짐 없음, 거점 넘기기는 흉내 | NFR-C04, NFR-T03 |
| NFR-L34 | 예 | 예(원본 관계 스크립트는 흉내) | NFR-U02, NFR-U03, NFR-U04 |
| NFR-L35 | 예 | 예 | 없음 |
| NFR-L36 | 예 | 예 | 없음 |
| NFR-L37 | 예(생성 결과 `menu_town` 디코드: 외교 기부 다음, `떠난다` 앞) | 예 | 없음 |
| NFR-L38 | 예(`menu_castle_outside` 디코드) | 예 | 없음(4절) |
| NFR-L39 | 예 | 예 | 없음(4절) |
| NFR-L40 | 예 | 예 | 없음 |
| NFR-L41 | 예 | 일부: `talk_context` 0·16 없음 | 없음(4절) |
| NFR-L42 | 예 | 예 | 없음(4절) |
| NFR-L43 | 예(생성 결과 `menu_nfr_open` 디코드) | 예 | 없음(4절) |
| NFR-L44 | 예(NFR 코드에 표식을 읽는 곳 없음. 자료는 `base22\troops.txt`로 직접 대조: 0x80 표식 17종 = 뱀 교단 9·이단 8, `TROUBLESHOOTING.md` 380행 목록과 같음) | 아니오 | 없음 |
| NFR-L45 | NFR 코드 없음(원본 급료·사기 스크립트는 읽지 않음) | 아니오 | 없음(6절) |
| NFR-L46 | 예 | 일부: 범위·겹침·알림 구역·버튼 폭은 단정. R7·R10·R21과 카드 경계는 보지 않음 | NFR-U01~NFR-U04 |
| NFR-L47 | 예(`dfes_power.py:8~10`, `dfes_hooks.py:9~10`) | 아니오 | NFR-T03 |
| NFR-L48 | 문서 | 해당 없음 | NFR-D01, NFR-D02, NFR-D03 |

## 4. 게임에서 봐야 판정되는 것

| 원장 줄 | 볼 것 | 까닭 | 이미 있는 시나리오 번호 또는 '새로 필요' |
| --- | --- | --- | --- |
| NFR-L15 | `qst_capture_prisoners`·`qst_lend_surgeon`과 그 밖의 영주 퀘스트(전갈·세금·도망자 등)를 끝냈을 때 점수 알림이 뜨는지, 기한 초과·포기 때 −5가 있는지 | NFR-C01·NFR-C02의 게임 확인 | NFR-G16(퀘스트 종류를 나눠서) |
| NFR-L16, NFR-L14 | 산적 부대를 이겼을 때 여러 나라 점수가 함께 오르는지, 승리 메뉴 첫 그리기 시점에 적 사상자 수가 채워져 있는지, 지위가 바뀐 나라가 여럿일 때 알림 창이 차례로 뜨는지, 승리 뒤 OMCS·보석 주머니 처리가 그대로인지 | `nfr_battle`이 메뉴 머리 맨 앞에서 돌고 `dialog_box`를 나라마다 부른다. 엔진이 메뉴를 여러 번 그린다 | NFR-G15, NFR-G25 |
| NFR-L14, NFR-L17 | 선물 대화·외교 화면·기부 메뉴 위에서 알림 창이 한 번만 뜨고 뒤 화면이 멈추지 않는지 | 알림 창이 다른 화면 위에 뜸 | NFR-G14 |
| NFR-L07, NFR-L08, NFR-L11 | 병력을 잃은 국가 영웅·가신 부대가 며칠 뒤 상위~특수 틀로 채워지는지, 다른 세력 영주·주둔군은 원본대로인지 | 해석기 시험이 원본 스크립트 전체를 돌리지 않는다(NFR-T02) | NFR-G17 |
| NFR-L10 | 이단자 야전 영웅 부대가 최소 인원 아래일 때만 하루 한 번 채워지는지. 그 세력 하루 보충을 0으로 둔 채로도 한 번 | NFR-C08 | NFR-G18, 하루 보충 0은 새로 필요 |
| NFR-L03, NFR-L04 | 옛 세이브에서 처음 열 때 점수 0·설정 기본·치트 끔, 저장 뒤 다시 불러와도 값이 남는지 | 세이브 상태 | NFR-G01, NFR-G20 |
| NFR-L22 | 부대의 병종 묶음 수가 가득 찬 상태에서 새 병종을 모집할 때 실제 들어온 수와 빠진 돈·주간 수가 맞는지 | 코드는 `party_add_members`가 `reg0`으로 돌려주는 실제 추가 수(`tools/wbmerge/third_party/wreck/header_operations.py:699~700`)를 보지 않고 요청 수만큼 돈과 주간 수를 뺀다(`nfr_logic.py:131~134`). 엔진이 덜 더하는 조건은 저장소에서 확인 불가 | 새로 필요(NFR-G08에 덧붙임) |
| NFR-L22 | 자리 0·돈 부족 때의 문구 두 줄과 수량 칸 | NFR-C06 | NFR-G08, NFR-G06 |
| NFR-L25 | 수량 상자에 두 자리 수를 직접 쳐 넣을 때 첫 글자 뒤 화면이 다시 열려 입력이 끊기는지, 상자 상한이 남은 수와 같은지 | 값이 바뀔 때마다 `start_presentation`으로 화면을 다시 연다(`nfr_ui.py:181~182`), 상한 인자는 남은 수 + 1(`163~164`) | 새로 필요(NFR-G07에 덧붙임) |
| NFR-L38 | 성 바깥 메뉴의 병영과 닫은 뒤 돌아오는 메뉴. 디코드로는 성(부대 종류 2)은 관계 0 이상이어도 허가·무방비·소속 왕국이 아니면 바깥 메뉴에 머물고, 허가된 뒤에는 `menu_town`으로 넘어가 `mno_nfr_town`이 보인다 | 메뉴 머리가 다시 돌며 넘겨 줌 | NFR-G09 |
| NFR-L41 | 장면 안(궁정·도시 걷기·주점·정원) 대화로 연 뒤 닫으면 도시는 `menu_town`, 성은 `menu_castle_outside`를 거쳐 성 메뉴로 가는지 | `finish_mission` 뒤 메뉴 이동 순서 | NFR-G11 |
| NFR-L42 | 성문 면담으로 연 뒤 닫으면 성 바깥 메뉴인지 | 해석기 시험만 있음 | NFR-G12 |
| NFR-L39, NFR-L43 | `menu_nfr_open`(`병영`·`돌아간다`)이 눈에 보이는 순간이 있는지. `talk_context`가 0·1·2·3·14·16이 아닌 영주 대화(포로·공성 지휘관 등)에서 선택지가 보이면 닫은 뒤 어디로 가는지 | 그 밖의 값은 장면 밖으로 처리해 임무를 끝내지 않고 만남을 떠난다(`nfr_patch.py:214~221`) | NFR-G10, 그 밖의 대화는 새로 필요 |
| NFR-L33 | 플레이어 세력 거점 곁에서 `즉시 건국`을 눌렀을 때 | NFR-C04 | NFR-G04(주의 사항으로 이미 적힘) |
| NFR-L34, NFR-L46 | 치트 화면 첫 열 버튼이 카드 왼쪽으로 나와 보이는지, 고른 세력의 초록 표시가 보이는지, `기본값` 버튼 색 | NFR-U01, NFR-U03, NFR-U04 | NFR-G26, NFR-G02 |
| NFR-L44, NFR-L45 | 표식 17종의 사망과 표식 없는 병종의 부상, 용병 범위 급료 | 엔진·원본 계산 | NFR-G23 |
| NFR-L47 | DFES 꺼짐(새 게임)에서 `건국하지 못했습니다.`. 국가가 있는 채 DFES를 끈 뒤 병영·보충·점수가 어떻게 되는지 | `dfes_of_fac`은 `dfes_on`을 보지 않고 세력 슬롯과 상태만 본다(`dfes_power.py:9~10`) | NFR-G03, 뒤쪽은 새로 필요 |
| NFR-L20 | 168시간 뒤 한도 초기화와 `n일 뒤` 표시 | 게임 시간 | NFR-G19 |

## 5. G1a 결함 후보의 판정

| 후보 | 판정(확정 → 지적 ID / 아님) | 근거 |
| --- | --- | --- |
| `tools/wbmerge/README.md` 54행의 부대 틀 52(코드 78) | 확정 → NFR-D01(`build_complete.ps1:308` 주석도 52) | `README.md:54`, `build_complete.ps1:308`, `nfr_data.py:130~133` |
| 전투 점수의 적 판정이 관계 음수뿐 | 확정 → NFR-C03 | `nfr_logic.py:182`, `NFR_01_DESIGN.md:54`, `scratch\NFR\data_chk.txt` |
| 부대 자리 0에서 `일부만 모집` 뒤 `모집할 병력을 고르십시오` | 확정 → NFR-C06(돈 부족 갈래도 같은 원인) | `nfr_logic.py:124~129`, `scratch\NFR\demo.txt` |
| 영웅 상위·최상위 비율 합 100 초과 미검사 | 확정 → NFR-C07 | `nfr_ui.py:205`, `nfr_logic.py:44~46`, `demo.txt` |
| 즉시 건국이 플레이어 거점도 고름, 확인 없음 | 확정 → NFR-C04 | `nfr_logic.py:88`, `dfes_hooks.py:9~10`, `demo.txt` |
| (확인하지 못한 것) `cf_reinforce_party`의 `:l3`·`:l8` 뜻 | 아님(뜻이 맞음). 시험 공백은 NFR-T02 | `scratch\NFR\dump1.txt` |
| (확인하지 못한 것) 성 안 대화 뒤 `menu_castle_outside`가 성 메뉴로 넘겨 주는지 | 아님(머리에 `menu_town`으로 가는 갈래가 있음: 성은 관계 0 이상 + 허가·무방비·소속 왕국). 게임 확인은 4절 | `scratch\NFR\co.txt` 연산 144~159 |
| (확인하지 못한 것) 표식 17종 자료 대조 | 아님(기준 빌드 `base22\troops.txt`에서도 17종, 목록 같음) | `scratch\NFR\data_chk.txt` |
| `test_nfr.py` 기본 입력이 옛 빌드 | 확정 → NFR-X02 | `test_nfr.py:15` |
| `NFR_03` 5절의 12건과 표 줄 수 | 확정 → NFR-D03 | `NFR_03_COMPLETE.md:101`·`105~115` |

## 6. 확인하지 못한 것

- `fail_quest` 호출 37곳과 `finish_quest` 호출 3곳이 호출 뒤 `reg0`~`reg2`·`s1`·`s2`를 읽는지 전수로 보지 않았다. 갈고리(`nfr_quest`)는 의뢰인이 영주면 기능이 꺼져 있어도 `dfes_of_fac`을 불러 `reg0`을 바꾸고, 국가 영주면 `nfr_add`가 `reg1`·`reg2`·`s1`을 바꾼다(`nfr_logic.py:171~174`·`160~169`). 도시·성 메뉴 선택지 조건과 영주 대화 조건도 `reg0`~`reg2`·`s1`을 바꾼다(`nfr_patch.py:195~196`·`210~211`).
- `party_add_members`가 요청보다 적게 더하는 조건(부대 묶음 수 한도 등)과 그때의 돈·주간 수(4절).
- `talk_context`의 값별 뜻은 `nfr_patch.py:212~216` 주석과 `games/mount-blade-warband.md` 211행 기록만 봤다. 0·1·2·3·14·16 밖의 값에서 `lord_talk` 상태에 닿는 대화가 있는지 `conversation.txt`를 전수로 보지 않았다.
- 메뉴 머리·대화 결과 안에서 부른 `dialog_box`가 엔진에서 어떻게 쌓이는지, 화면 안에서 부른 `game_get_join_cost`의 `set_trigger_result`가 해가 없는지는 엔진 동작이라 확인 불가.
- 국가가 '위기' 상태일 때 `dfes_of_fac`이 −1을 돌려(`dfes_power.py:8`) 현황에 `중립`으로 보이고 모집·보충·점수가 멈춘다. 이것이 DFES 설계와 맞는지 `docs/dfes/`를 대조하지 않았다.
- 화면 좌표 판정은 코드의 좌표와 시험의 글자 폭 어림(`test_dfes.py:1483~1485`)으로만 했다. 계산으로는 네 화면의 글자·버튼이 x 40~960, 알림 구역 밖이고 서로 겹치지 않았다(NFR-U03 빼고). 실제 그림은 보지 않았다.
- 문서 가운데 `docs/nfr/NFR_00_RESEARCH.md`·`NFR_PLAN.md`·`NFR_02_PROGRESS.md`는 검색으로 해당 줄만 봤다(전체를 읽지 않음). 등급표가 `NFR_00` 6절과 같은지 대조하지 않았다. `HANDOFF.md`·`docs/TROUBLESHOOTING.md`·`games/mount-blade-warband.md`도 NFR이 든 줄만 봤다.
- 18·20단계 생성기가 `cf_reinforce_party`·`dfes_mend`·승리·패배 메뉴를 고치는 본문은 읽지 않았다. 기준 빌드의 결과물에서 23단계 갈고리 자리만 확인했다(NFR-X03).
- 단순 트리거의 `fail_quest` 호출 6곳이 한 퀘스트에서 두 번 불릴 수 있는지(감점 두 번)는 앞뒤 조건 일부만 봤다(`scratch\NFR\fail_ctx.txt`).
- 원본 급료·사기 계산(NFR-L45)은 읽지 않았다.

## 출처

- 원장·목록: `docs/final2/work/LEDGER.md` 2절 NFR, `SCENARIOS.md` 2절·4절 NFR(147~178행, 429~479행), `G1A_OPEN.md` NFR, `X_DIFF.md` 2절 23단계, `RULES2.md`
- 설계·기록: `docs/nfr/README.md`, `NFR_01_DESIGN.md`, `NFR_03_COMPLETE.md`, `docs/FEATURES.md` 18절
- 확인 스크립트와 출력: `build\final2\g1b\scratch\NFR\`
