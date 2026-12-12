# 수정 보고서 5 OSO: 전투력 강화 알림의 이름

Dec 12, 2026 · @claude

`FIX_ORDER_5.md` 3절의 `W4`를 고쳤다. 강화가 끝난 알림이 기사 병종 이름 대신 확인 창과 같은 기사단(세력) 이름을 말한다. `NEEDS_CONTEXT`는 없다.

| 항목 | 값 |
| --- | --- |
| 모델 | Claude Opus 5.5(`claude-opus-5-5`) |
| 브랜치, 시작 커밋 | `fix/final2-1`, `3c1cac8` |
| 끝 커밋 | 이 보고서를 더한 커밋 |
| 기준점 | Warband 1.174 + WSE2 + PoP 3.9.5 통합 모듈, 입력 `build\final2\fx2\base15`(읽기만), 2026-12-12 |

## 1. 항목

| ID | 상태 | 고친 파일 | 내용 |
| --- | --- | --- | --- |
| `W4` | 고침 | `tools/wbmerge/oso_orders.py`(`extract`의 `post`) | 기사 병종 이름을 읽던 연산 하나를 `store_faction_of_troop` + `str_store_faction_name 1`로 바꿈. 문구 `od_imp_done`과 알림 색은 그대로 |
| `W4` | 시험 더함 | `tools/wbmerge/test_oso_orders.py`(`[4] 전투력 강화`) | 단정 다섯 |

지역 변수는 `:l25`를 썼다. 고치기 전 `oso_imp_do`가 쓰는 번호는 0~4, 10~14, 20~24다(원본 대화에서 떼어 온 연산은 0~4, 10~14).

## 2. 생성 결과의 차이

같은 입력을 고치기 전과 뒤의 생성기로 16단계만 조립해 견주었다(`build\final2\fix5\oso\pre`·`post`). 고치기 전 조립의 `scripts.txt`는 설치본 체인의 `fx2\base16`과 바이트까지 같다.

- 다른 파일은 `scripts.txt` 하나, 그 안에서 `oso_imp_do` 본문 한 줄뿐이다(연산 100개 → 101개).
- 스크립트·빠른 문자열·전역 변수·슬롯의 수와 순서는 그대로다. 세이브에 남는 번호는 바뀌지 않는다.

```
전  str_store_troop_name_plural 1 :l0
뒤  store_faction_of_troop :l25 :l0
    str_store_faction_name 1 :l25
```

## 3. 시험

| 시험(입력 `fx2\base15`) | 결과 |
| --- | --- |
| `test_oso_orders.py`, 고치기 전 생성기 + 새 단정 | 실패 2: 소속 기사단 `trp_phoenix_knight을(를) 1단계로…`, 개인 기사단 `trp_player_knight을(를) 1단계로…` |
| `test_oso_orders.py`, 고친 뒤 | 통과(실패 0, 종료 코드 0) |
| `test_oso.py`·`test_oso_cheat.py`·`test_oso_ckstat.py`, 고친 뒤 | 모두 통과(`test_oso_cheat`·`test_oso_ckstat`은 같은 스크립트를 실행한다) |

새 단정 다섯:

- 소속 기사단 강화: 알림 한 줄의 글과 색, `s1` = `fac_phoenix_knights`.
- 개인 기사단 강화: 알림 한 줄의 글과 색, `s1` = `fac_player_knights`.
- 명성 부족, 자금 부족, 최고 단계: 실패 알림 한 줄의 글과 색이 그대로. 이 셋은 고치기 전에도 참이다(그대로임을 지키는 단정).

전체 빌드와 전체 시험 묶음은 돌리지 않았다(검수 세션 몫).

## 4. 보고서 화면이 같은 일을 부르는 이름(고치지 않음)

보고서 화면의 강화 줄은 **기사 병종 이름(단수)**으로 나온다. 코드만 읽었다.

- 기록: `oso_imp_do`가 `oso_log 48(improve) <기사 병종> <단계> <비용>`을 남긴다. 첫 값은 병종 번호다.
- 화면: `oso_screens.py`의 `p9_presentation`은 종류 8~10(시설)만 시설 이름을 쓰고, 나머지는 첫 값이 0보다 크면 `str_store_troop_name 1`로 병종 이름을 넣는다.
- 문구 `rp_48`: `{reg1}일: {s1} 전투력 강화 {reg2}단계, {reg3} 디나르`.

그래서 시험 세이브라면 확인 창과 알림은 `G2ORD`, 보고서 줄은 `G2KNT`로 보인다.

## 5. 새로 본 것

- 4절의 보고서 줄 이름. 강화는 기사단 단위의 일이라 `W4`와 같은 종류의 어긋남이다. 고칠지는 검수 세션이 정한다.

## 6. 게임에서 볼 것

- 기사단 관리 → 전투력 강화 → 확인: 알림이 확인 창과 같은 기사단 이름을 말하는지(개인 기사단과 소속 기사단).

## 하지 않은 것

- `docs/final2/work/`의 관찰·원장 줄은 고치지 않았다.

## 출처

- 지시서: `docs/final2/fix/FIX_ORDER_5.md` 3절, 공통 규칙 `docs/final2/fix/FIX_COMMON.md`
- 관찰: `docs/final2/work/G6_OBS.md`(16:41 줄, `W4`)
- 조립·견줌 도구와 기록(git 제외): `build\final2\fix5\oso\`

## 7. 이어진 항목: W7·W8(OSO 묶음)

`FIX_ORDER_5.md` 5절(커밋 `0281e79`). 4절과 5절에 적은 보고서 화면의 이름이 `W7`로 고쳐졌다. `NEEDS_CONTEXT`는 없다.

| ID | 상태 | 고친 파일 | 내용 |
| --- | --- | --- | --- |
| `W7` | 고침 | `tools/wbmerge/oso_screens.py`(`p9_presentation`) | 이름을 넣는 갈래에 `improve`(48)를 따로 두어 병종의 세력 이름을 넣음. 병종이 0 이하면 빈 이름. 기록에 남는 값은 그대로라 옛 기록도 새 이름으로 보임 |
| `W8` | 고침 | `tools/wbmerge/oso_const.py` | `tr_npc`의 `훈련 스킬` → `훈련 기술`, `npc_pct` 이름표의 `담당자 훈련 스킬 1당` → `담당자 훈련 기술 1당` |
| `W7`·`W8` | 시험 더함 | `tools/wbmerge/test_oso.py`(3-P9, 3-P16) | 아래 |

지역 변수는 `:l13`을 썼다. 고치기 전 보고서 화면이 쓰는 번호는 0~12, 20~23, 89다.

### 7-1. 생성 결과의 차이

`W4`까지 고친 조립(`post`)과 견주었다(`build\final2\fix5\oso\post2`). 다른 파일은 둘이다.

- `presentations.txt`: `prsnt_oso_report` 한 줄. 14줄마다 연산 다섯이 늘어 6,454개 → 6,524개.
- `quick_strings.txt`: 위 두 문구. 문자열의 수·순서·글자 수는 같다.

### 7-2. 시험(입력 `fx2\base15`)

- 고치기 전 생성기 + 새 단정: `test_oso.py` 실패 5(`W7` 2, `W8` 3).
- 고친 뒤: `test_oso.py`와 `test_oso_sets`·`cheat`·`gmq`·`pick`·`orders`·`eximp`·`preset`·`ckstat` 아홉 모두 통과(실패 0).
- `test_oso_late.py`(입력 `fx2\module`)도 통과한다. 이 시험은 이미 만든 모듈을 읽으므로 이번 고침을 보지는 않는다.

단정:

- `W7`: 소속 기사단과 개인 기사단의 강화 줄이 세력 이름. 병종이 0과 −1인 강화 줄은 빈 이름. 장비 주문, 능력치 수정, 모집 줄은 병종 이름 그대로.
- `W8`: 훈련 화면의 담당자 줄, 수치 설정 이름표, `qstr_oso_` 문구 전체에 `스킬`이 없음.

### 7-3. 기록 종류가 보이는 이름(`LOG_KINDS` 52종)

`improve` 말고 기사단 전체의 일인데 병종 이름으로 보이는 종류는 **없다**. 기록하는 자리와 문구 `rp_<번호>`를 모두 읽었다.

| 종류 | 줄의 이름 | 판정 |
| --- | --- | --- |
| `improve` 48 | 기사단(세력) 이름 | `W7`로 고침 |
| `recruit` 1, `convert` 4, `convert_gem` 5, `line` 6, `garrison_return` 7, `auto_promote` 13, `dismiss` 24, `auto_recruit` 27 | 병종 이름 | 그 병종 몇 명의 일. 맞음 |
| `ck_order` 49, `ck_stat` 52 | 병종 이름 | 개인 기사단의 기사나 하사관 하나의 장비·능력치. 맞음 |
| `build_start` 8, `build_done` 9, `build_cancel` 10 | 시설 이름 | 맞음 |
| `cmd_recruit` 31, `cmd_disband` 32, `cmd_order` 33, `cmd_rank` 35, `cmd_lord` 36, `cmd_loyal` 37, `cmd_retire` 38, `army_new` 41, `army_fill` 42, `army_unpaid` 43, `cmd_escape` 44 | 지휘관(병종) 이름 | 지휘관 한 사람의 일. 맞음 |
| `deposit` 2, `withdraw` 3, `settle` 11, `suspend` 12, `patrol_return` 14, `patrol_disband` 15, `op_form` 16, `op_return` 17, `op_disband` 18, `op_lost` 19, `op_upkeep` 20, `op_unpaid` 21, `op_roster` 22, `op_wait` 23, `op_shelter` 25, `op_refuge` 26, `shop` 28, `sell` 29, `op_xend` 30, `cmd_settle` 34, `bg_in` 39, `bg_out` 40, `ei_out` 45, `ei_in` 46, `noble` 47, `op_preset` 50, `op_recruit` 51 | 이름 없음 | 해당 없음 |

### 7-4. 하지 않은 것

- `docs/oso/OSO_07_TRAINING.md`는 고치지 않았다. `스킬`이 있는 줄은 64행(`훈련 스킬 x 설정값`) 하나인데, 화면 문구를 옮긴 줄이 아니라 `oso_trainer`의 셈을 풀어 쓴 설명이다. 지시서는 화면 문구를 그대로 옮긴 줄만 맞추라고 했다.
- `tools/wbmerge/`의 주석에 남은 `스킬`(`oso_patch.py`·`oso_scripts.py`·`oso_probe.py`)은 화면에 나오지 않아 그대로 두었다.

### 7-5. 게임에서 볼 것

- 본부 → 보고서: 전투력 강화 줄이 알림과 같은 기사단 이름인지(옛 기록 포함).
- 훈련 화면의 담당자 줄과 수치 설정의 훈련장 쪽 이름표가 `훈련 기술`인지.
