# G1b 코드 검토 — X(단위 사이의 맞물림) — 여러 빌드 단계가 함께 고치는 곳, 꺼 두었을 때, 슬롯·변수 배치와 세이브 호환

## 1. 판정 요약

상 2건, 중 1건, 하 0건이다.

- OMCS 영주 부대와 DPL 전령 명령이 같은 파티 슬롯 900~902를 사용하여 OMCS 부대 식별값과 DPL 명령이 서로 파괴된다.
- OSO·OMCS·Tweaks의 변수 배치 불일치가 실패 종료되지 않으며, `chain.py`에서는 경고마저 숨겨져 세이브 비호환 결과를 받아들일 수 있다.
- SAI 슬롯 충돌 검사는 스크립트·전투 템플릿 일부만 검사하고 파싱 실패도 건너뛰므로, 문서가 보장하는 충돌 차단 범위보다 좁다.

## 2. 지적

| ID | 심각도(상/중/하) | 관점 | 대상 `파일:줄` | 문제(무엇이 어떻게 틀리는가, 사용자에게 보이는 결과) | 근거(읽은 코드의 흐름) | 실패를 보이는 방법(시험에 더할 단정, 해석기 입력, 게임 조작) | 고치는 안 |
|---|---|---|---|---|---|---|---|
| CX-01 | 상 | C1, C3, C4, C5 | `code/tools/wbmerge/omcs_core.py:18,64-68`<br>`code/tools/wbmerge/omcs_lord.py:25-31,47-51`<br>`code/tools/wbmerge/omcs_growth.py:13,68-74`<br>`code/tools/wbmerge/dpl_data.py:56-58`<br>`code/tools/wbmerge/dpl_ui.py:229-253`<br>`code/tools/wbmerge/dpl_treaty.py:153-169`<br>`code/tools/wbmerge/dpl_patch.py:142-147` | OMCS의 파티 생성 시각과 DPL의 전령 명령이 같은 파티 슬롯 900을 사용한다. OMCS 지휘관을 영주로 임명하면 그 부대도 DPL 영주 목록에 들어가므로 실제로 같은 파티에서 충돌한다. 원본 영주 AI가 한 번 돌면 DPL은 OMCS 생성 시각을 만료된 전령 명령으로 읽어 0으로 지우고, 이후 `omcs_army_ok`가 부대를 자기 부대로 인정하지 않는다. 반대로 DPL 명령을 내리면 OMCS 생성 시각과 슬롯 901의 전투 합류 시각을 덮는다. 결과적으로 OMCS 영주 부대 연결·명령·전투 공적과 DPL 전령 명령이 사라지거나 반복해서 다시 연결된다. | OMCS는 슬롯 900을 `BORN_SLOT`로 선언하고, 저장된 `A_BORN`과 파티 슬롯 900이 같아야만 부대를 유효하다고 판정한다(`omcs_core.py:18,64-68`). 영주 임명은 기존 군대를 그대로 `pt_kingdom_hero_party` 영주 부대로 사용한다(`omcs_lord.py:25-31`). DPL 화면은 병종 1부터 `DD.P1`까지 슬롯 2가 2이고 활성 파티가 있는 플레이어 세력 영주를 모두 열거하므로 병종 3124부터인 OMCS 지휘관도 포함한다(`omcs_patch.py:41-44`, `dpl_data.py:5,17`, `dpl_ui.py:235-243`). DPL은 같은 파티의 900·901·902에 명령·대상·만료 시각을 쓰며(`dpl_treaty.py:155-160`), 모든 `npc_decision_checklist_party_ai` 끝에서 슬롯 900이 양수이고 슬롯 902의 기본값 0이 만료됐으면 슬롯 900을 0으로 만든다(`dpl_treaty.py:163-169`, `dpl_patch.py:145-147`). 슬롯 901은 OMCS가 플레이어 전투 합류 시각으로 읽는다(`omcs_growth.py:13,68-74`). `context/X_SUMMARY.md:63,69`의 번호 표 자체는 코드와 일치하지만, 표에는 같은 OMCS 영주 파티에 두 의미가 함께 놓이는 흐름이 빠져 있다. | 해석기에 OMCS 영주 병종과 활성 `pt_kingdom_hero_party`를 만들고 파티 슬롯 900과 `A_BORN`을 같은 양수, 슬롯 902를 0으로 둔다. `dpl_order_ai` 전후에 슬롯 900과 `omcs_army_ok`가 그대로 1인지 단정한다. 현재는 900이 0이 되고 `omcs_army_ok`가 0이 된다. 이어 슬롯 901에 OMCS 합류 시각을 둔 뒤 DPL 명령을 내리고 그 값이 보존되는지도 단정한다. | DPL 파티 슬롯을 OMCS·OSO와 겹치지 않는 구간으로 옮기거나, 전령 상태를 `trp_dpl_store`에서 영주 번호별로 보관한다. 이미 저장된 전령 명령은 일반 영주 파티만 새 위치로 옮기고, OMCS 지휘관 파티는 OMCS 생성 시각을 우선 보존하는 세이브 이전이 필요하다. |
| CX-02 | 상 | C3, C4, C9 | `code/tools/wbmerge/oso_patch.py:595-609`<br>`code/tools/wbmerge/omcs_patch.py:243-260`<br>`code/tools/wbmerge/ptw_tweaks.py:724-742`<br>`code/tools/wbmerge/chain.py:30-34,78-84` | OSO·OMCS·Tweaks의 변수 배치 파일이 없거나 생성 결과와 다를 때 생성기가 정상 종료한다. 결과 폴더는 이미 작성되어 있고 체인은 이를 그대로 덮어쓴다. `chain.py`는 성공한 자식 프로세스의 표준 출력을 반환만 하고 표시하지 않으므로 경고도 사용자에게 보이지 않는다. 변수 순서가 바뀐 변경이 들어오면 옛 세이브 값이 다른 변수 이름으로 읽히는 결과를 체인이 조용히 완성할 수 있다. OMCS는 `--update-layout`일 때 끝에 추가된 변경인지도 확인하지 않고 재배열·축소된 배치까지 저장한다. | OSO는 배치 파일이 없으면 `load_json`이 `None`을 반환하고(`oso_const.py:538-542`), 결과가 다를 때 메시지만 출력한다(`oso_patch.py:595-609`). OMCS도 파일이 없으면 `lay=None`으로 계속하며, 불일치 때 경고만 하고 `--update-layout`이면 성장 방향 검사 없이 덮어쓴다(`omcs_patch.py:244-260`). Tweaks 역시 없는 배치를 `None`으로 받고 불일치를 경고만 한다(`ptw_tweaks.py:296-300,724-742`). 반면 같은 목적의 pandol 배치는 불일치를 모아 `SystemExit`으로 중단한다(`port_features.py:890-907`). 체인은 성공 시 포착한 `stdout`을 표시하지 않고, 반환 코드가 0이면 출력물을 즉시 누적 모듈에 덮는다(`chain.py:30-34,78-84`). | 임시 배치 사본의 앞 변수 두 개를 맞바꾸거나 배치 파일을 없는 경로로 지정한 뒤 각 생성기를 `--update-layout` 없이 실행한다. 반환 코드가 0이 아니며 출력이 누적 모듈에 반영되지 않아야 한다. 현재는 0으로 끝난다. OMCS에는 재배열된 배치로 `--update-layout`을 주어 저장을 거부하는 단정도 추가한다. 체인 시험에서는 자식이 배치 경고를 낸 경우 해당 단계에서 멈췄는지 확인한다. | 배치 파일 누락과 불일치를 기본적으로 실패 종료한다. `--update-layout`은 기존 목록이 정확한 접두사이고 새 항목이 끝에만 추가된 경우에만 허용한다. `chain.py`도 단계 출력을 표시하고, 배치 검사가 성공한 출력만 덮어쓰게 한다. |
| CX-03 | 중 | C3, C9, T | `code/tools/wbmerge/sai_patch.py:552-581` | SAI가 “입력이 이미 쓰면 멈춘다”고 문서화한 에이전트 슬롯 1300~1308·팀 슬롯 100~228 검사가 전체 입력을 보지 않는다. `scripts.txt`와 `mission_templates.txt`만 검사하므로 단순 트리거·전역 트리거·화면·메뉴·대화에 있는 같은 슬롯은 통과한다. 전투 템플릿 파싱 오류도 빌드 실패가 아니라 해당 템플릿 전체 검사를 건너뛴다. 계산된 슬롯 번호도 검사하지 않는다. 현재 결과에 실제 충돌이 있다는 근거는 없지만, 다른 단위가 같은 슬롯을 추가해도 생성기가 약속대로 차단하지 못한다. | 슬롯 연산 표는 숫자 리터럴만 검사한다(`sai_patch.py:562-571`). 검사 대상 반복은 `S0.items()`의 스크립트와 `N['mst']`의 전투 템플릿뿐이다(`sai_patch.py:572-581`). 전투 템플릿을 읽다가 `StopIteration`, `IndexError`, `ValueError`가 나면 `continue`한다(`sai_patch.py:575-578`). 문서는 파일 종류나 리터럴 여부의 제한 없이 “입력이 이미 쓰면 멈춘다”고 설명한다(`context/tools_wbmerge_README.md:53`). | 입력 fixture의 `simple_triggers.txt` 또는 `presentations.txt`에 `agent_set_slot … 1300 …`과 `team_set_slot … 100 …`을 각각 넣고 빌드가 거부되는지 단정한다. 현재는 통과한다. 전투 템플릿 트리거를 파싱할 수 없게 만든 fixture도 빌드 실패를 기대해야 하지만 현재는 충돌 검사 없이 계속한다. 계산으로 1300 또는 100을 만드는 사례도 별도 단정한다. | 공통 연산 블록 열거기를 사용해 스크립트·전투 템플릿·단순 트리거·전역 트리거·화면·메뉴·대화를 모두 검사한다. 파싱 오류는 즉시 빌드 실패로 처리한다. 계산 슬롯은 구간 분석으로 증명하거나 명시적 허용 목록 없이는 거부한다. |

## 3. 이미 알려진 후보(work/G1A_OPEN.md)에 대한 의견

없음. 위 세 건은 `work/G1A_OPEN.md`에 적힌 RTC 스위치, DPL 꺼짐 규칙, SAI READY 조건 등의 기존 후보와 원인이 다르다.

## 4. 대조한 범위

끝까지 읽은 검토 대상:

- `camp_menu.py`, `chain.py`, `latefix.py`
- `dfes_hooks.py`, `dfes_patch.py`
- `dpl_data.py`, `dpl_dfes.py`, `dpl_patch.py`, `dpl_treaty.py`
- `nfr_logic.py`, `nfr_patch.py`
- `omcs_army.py`, `omcs_core.py`, `omcs_lord.py`, `omcs_patch.py`
- `oso_cheat.py`
- `sai_patch.py`

필요한 흐름과 상수·호출부를 일부 읽은 대상:

- `oso_ckstat.py`, `oso_const.py`, `oso_patch.py`
- `pf_hooks.py`, `port_features.py`, `ptw_tweaks.py`, `rtc_patch.py`
- `dpl_ui.py`, `dpl_ranges.py`, `omcs_growth.py`, `omcs_ranges.py`, `omcs_ai.py`
- `oso_eximp.py`, `oso_scripts.py`, `nfr_ui.py`
- `third_party/wreck/header_operations.py`

배경 자료는 `context/X_SUMMARY.md`, `work/G1A_OPEN.md`, `work/RULES2.md`를 끝까지 읽었고, `work/LEDGER.md`, `work/SCENARIOS.md`, `work/UX_FLOWS.md`, `context/HANDOFF.md`, `context/FEATURES.md`, `context/TROUBLESHOOTING.md`, `context/games_mount-blade-warband.md`, `context/tools_wbmerge_README.md`에서 해당 단위와 교차 지점을 대조했다.

## 5. 확인하지 못한 것

- 원본 모듈과 생성 결과 txt가 없어 최종 레코드 순서·실제 연산 블록·지문을 직접 비교하지 못했다.
- 이 검토 사본에는 문서가 가리키는 시험 파일과 배치·설정 JSON이 없어 기존 시험의 실제 단정과 현재 배치 파일 내용을 실행·검증하지 못했다.
- WSE2 게임 실행, 옛 세이브 불러오기, OMCS 영주 부대에 대한 실제 AI 주기와 DPL 전령 조작은 확인하지 못했다.
- 전투 화면 배치, 성능, 원본·생성 결과의 재빌드 바이트 동일성은 생성 결과와 게임 실행 환경이 없어 확인하지 못했다.
