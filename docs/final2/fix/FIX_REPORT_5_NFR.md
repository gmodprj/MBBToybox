# 수정 보고서 5 NFR: 지위 알림 색, 지위 기록 줄, 건국 소식 색

Dec 12, 2026 · @claude

`FIX_ORDER_5.md` 1절의 `W1`·`W3`·`W5`를 모두 고쳤다. `NEEDS_CONTEXT`는 없다. `test_nfr.py`는 506건에서 532건이 됐고 실패 0이다. 게임에서는 확인하지 않았다(5절).

| 항목 | 값 |
| --- | --- |
| 모델·추론 단계 | Claude Opus 5.5(`claude-opus-5-5`), High(세션을 연 쪽의 지정. 이 세션에서 따로 확인하지 못함) |
| 브랜치 | `fix/final2-1`(세 세션이 같은 폴더를 씀) |
| 시작 커밋 | `3c1cac8` |
| 끝 커밋 | 이 보고서가 든 커밋 |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈, 입력 `build\final2\fx2\base22`, 2026-12-12 |

## 1. 항목별 결과

| ID | 상태 | 고친 자리 | 한 일 |
| --- | --- | --- | --- |
| W1 | 고침 | `nfr_logic.py`의 `note`(새 도우미)·`nfr_add`·`nfr_gift`·`nfr_battle`·`nfr_quest`, `nfr_patch.py`의 `TAIL` | `nfr_add`에 넷째 매개변수 `<메뉴 1>`. `:l10`에 받고 `is_presentation_active prsnt_dpl`이면 1로 만든 뒤 알림마다 `tri`로 색을 가른다. `nfr_gift`에 셋째 매개변수 `<메뉴 1>`(`dpl_gift` 0, `dpl_donate` 1). `nfr_battle`은 1, `nfr_quest`는 0 |
| W3 | 고침 | `nfr_logic.py`의 `nfr_add` | 지위가 바뀌어 창을 띄우는 갈래 안, 창 묶음 바로 앞에서 `qstr_nfr_rank_new`를 `display_message`로 한 번. 오르면 NEWS, 내리면 BAD, 밝기는 W1과 같은 조건. 창은 그대로 |
| W5 | 고침 | `nfr_patch.py`의 `SWAP`(새 갈고리 종류)·`HOOK_SCRIPTS`·`scripts()` | `dfes_found`의 `display_log_message qstr_dfes_n_found <COLOR_NEWS>`가 정확히 하나일 때만 두 갈래로 바꾼다. 치트 화면(`prsnt_nfr_cheat`)이 떠 있으면 `NOTE_NEWS`, 아니면 원래 색. 0개나 2개면 `PortError`. `dfes_state.py`는 그대로 |

`docs/nfr/NFR_01_DESIGN.md` 5-2절(지위 기록 줄, 알림 색, 매개변수)과 7절(건국 소식 색)에 반영했다. 지시와 다르게 한 것은 없다.

## 2. 번호와 생성 결과

- 새 레코드·전역 변수·슬롯·빠른 문자열·스크립트 없음. 지역 변수 둘(`nfr_add`의 `:l10`, `nfr_gift`의 `:l5`)은 그 스크립트에서 쓰지 않던 번호다. 목록 수와 번호가 그대로라 세이브 호환에 바뀌는 것이 없다.
- 같은 입력으로 고치기 전·뒤를 조립해 견줬다(`build\final2\fix5\nfr\before`·`after`). `before`의 `scripts.txt`는 `fx2\base23`의 것과 바이트까지 같다. 달라진 파일은 `scripts.txt` 하나, 달라진 스크립트는 일곱이다.

| 스크립트 | 차이 |
| --- | --- |
| `dfes_found` | 소식 한 줄 → 두 갈래 여섯 줄 |
| `dpl_gift`·`dpl_donate` | `nfr_gift` 호출 끝에 `0`·`1` |
| `nfr_add` | 넷째 매개변수와 외교 화면 조건, 점수 알림 둘이 두 갈래, 지위 기록 줄(네 갈래) |
| `nfr_gift` | 셋째 매개변수를 받아 `nfr_add`로 넘김 |
| `nfr_battle`·`nfr_quest` | `nfr_add` 호출 끝에 `1`·`0` |

색 값은 `COLOR_NEWS` 6737151, `COLOR_BAD` 16737877, `NOTE_NEWS` 1716075, `NOTE_BAD` 9051136이다.

## 3. 시험

| 명령 | 결과 |
| --- | --- |
| `py -I -X utf8 tools/wbmerge/test_nfr.py build/final2/fx2/base22`, 고치기 전 시험·전 생성기 | 506건 통과 |
| 같은 명령, 새 시험·전 생성기 | 실패 19건(색 8, 기록 줄 6, 인자 수 2, 건국 소식 갈래 1, 멈추지 않음 2. 모두 예상한 까닭) |
| 같은 명령, 새 시험·새 생성기 | **532건 통과, 실패 0** |
| `py -I -X utf8 tools/wbmerge/test_menu_group.py build/final2/fix5/nfr/after`(24단계가 새 23단계 출력을 받는지) | 통과 |

- 더한 시험: `colors()`(메뉴·외교 화면·대화·퀘스트·전투의 색, 지위가 오르고 내릴 때의 기록 줄, 그대로일 때와 처음 맞출 때 없음), `notes()`의 문구별 두 색과 호출 인자 수(`nfr_add` 넷, `nfr_gift` 셋, 모듈 전체의 호출을 셈), `cheat_found()`의 두 갈래 색, `hooks()`의 `dfes_found` 본문, `reject()`의 소식 줄 0개·2개.
- 기대값을 바꾼 기존 단정은 하나다. `keep()`의 퀘스트 실패는 점수가 100 → 95가 되어 지위도 내려가므로 알림이 한 줄에서 두 줄이 됐다(W3의 뜻대로).
- 전체 빌드와 전체 시험 묶음은 지시대로 돌리지 않았다.

## 4. 새로 본 것 (고치지 않음)

- **W5의 '두 줄'**: 해석기에서 `즉시 건국`이 내는 밝은 색 알림은 `qstr_dfes_n_found` 한 줄뿐이다. 관찰의 두 줄은 긴 문장이 접힌 것일 수 있다(추정). 다른 후보는 건국 뒤 `dpl_found`가 부르는 `dpl_rules`의 원본 선전포고·강화 스크립트 알림이다. 설치본에서 둘째 줄이 여전히 밝으면 이쪽이다.
- **메뉴에서 끝나는 퀘스트**: 원본은 `end_quest`·`finish_quest_simple`·`fail_quest`·`abort_quest`를 메뉴에서도 부른다(예: `menu_village_infestation_removed`, `menu_collect_taxes_failed`, `menu_train_peasants_against_bandits_success`, `menu_total_victory` 머리). 의뢰인이 국가의 영주면 이때의 지위 알림은 `nfr_quest`가 0을 넘기므로 양피지 위에서 밝은 색이다. 지시서가 퀘스트를 밝은 색으로 정해 그대로 뒀다.
- `docs/nfr/NFR_PLAN.md`의 `nfr_add <k> <변화> <강제>`는 옛 매개변수 꼴이다. 구현 전 계획 문서이고 고칠 수 있는 파일 목록에 없어 그대로 뒀다.

## 5. 게임에서 볼 것

- 마을·도시 기부와 외교 화면 선물의 `지위 점수` 줄이 짙은 파랑으로 읽히는지. 지도 대화의 선물은 밝은 하늘색 그대로인지.
- 메뉴의 기부로 지위가 바뀔 때 `…지위가 … 바뀌었습니다` 기록 줄이 보이는지. 패배 메뉴처럼 창도 뜨는 곳에서는 창과 기록 줄이 함께 나온다.
- 치트 `즉시 건국`의 건국 소식이 양피지 위에서 짙은 파랑인지, 밝은 줄이 더 남는지.

## 6. 하지 않은 것

전체 빌드, 전체 시험 묶음, 설치, 게임 실행(검수 세션의 일).

## 출처

- 지시: `docs/final2/fix/FIX_ORDER_5.md` 1절·4절, `docs/final2/fix/FIX_COMMON.md`
- 관찰: `docs/final2/work/G6_OBS.md`(W1·W3·W5)
- 생성 결과와 기록: `build\final2\fix5\nfr`(저장소에 넣지 않음)
