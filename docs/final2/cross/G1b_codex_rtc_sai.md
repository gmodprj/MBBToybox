# G1b 코드 검토 — RTC(전장 지휘, 19단계)·SAI(병사 AI, 22단계)

## 1. 판정 요약

상 3건, 중 3건, 하 0건이다.

- `CA-01`: `rtcconfig.json`이 없으면 기본 배치 거리 `reg2`가 대입되지 않아 50 m 기본값이 깨지고, 대응 시험도 첫 단정에서 중단된다.
- `CA-02`: 자유 카메라 대역과 숨긴 플레이어 몸을 SAI가 별개 병력으로 세며, 지휘관 거리에는 지하의 몸을 사용해 사기·공성 전력 판정을 바꾼다.
- `CA-04`: RTC·SAI의 핵심 원본 훅 개수 검증이 생성기가 아니라 정상 입력 시험에만 있어, 원본 구조가 달라지면 일부 훅이 빠진 출력을 성공으로 만든다.

## 2. 지적

| ID | 심각도(상/중/하) | 관점 | 대상 `파일:줄` | 문제(무엇이 어떻게 틀리는가, 사용자에게 보이는 결과) | 근거(읽은 코드의 흐름) | 실패를 보이는 방법(시험에 더할 단정, 해석기 입력, 게임 조작) | 고치는 안 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CA-01 | 상 | C1·C2·C6·T | `code/tools/wbmerge/rtc_patch.py:900-910`, `code/tools/wbmerge/rtc_patch.py:1137`, `code/tools/wbmerge/test_rtc.py:87-96`, `code/tools/wbmerge/test_rtc.py:265-269`, `code/tools/wbmerge/test_rtc.py:1395-1397`, `code/tools/wbmerge/third_party/wreck/header_operations.py:3555-3573` | `rtcconfig.json`이 없거나 읽기에 실패하면 배치 거리 기본값 50 m가 설정되지 않는다. 전투 시작은 남아 있던 `reg2` 값 또는 0을 `rtc_dr`로 사용하므로 배치 가능 범위가 0 m 또는 무관한 값이 된다. 만든 사전도 해제되지 않는다. | `rtc_cfg_load`는 `reg0`·`reg1`만 조건 밖에서 초기화한다. `dict_get_int reg2 ... 50`, 범위 제한, `dict_free`는 모두 `dict_load_file_json`이 성공한 `iff` 안에 있다. 실패하면 세 연산이 전부 건너뛰어지는데 시작 트리거는 곧바로 `store_mul rtc_dr reg2 100`을 실행한다. 시험 VM도 없는 파일을 조건 실패로 구현하고 `reset()`에서 레지스터를 비운다. 따라서 `test_rtc.py:1397`의 `vm.regs[2]`는 기대값 비교가 아니라 `KeyError`가 된다. | `vm.files={}`에서 `rtc_cfg_load`를 호출하고 `(reg0, reg1, reg2)==(1,1,50)` 및 `vm.dicts=={}`를 함께 단정한다. 현재는 `reg2` 접근에서 중단되고 사전 핸들이 남는다. 게임에서는 `rtcconfig.json`을 치운 뒤 설정 화면 값과 첫 배치의 범위를 확인한다. | `reg2` 기본값을 파일 읽기 조건보다 먼저 대입한다. `dict_free`는 성공 여부와 무관하게 실행되는 위치로 옮기고, 시험은 기본값뿐 아니라 사전 해제도 단정한다. |
| CA-02 | 상 | C1·C2·D·T | `code/tools/wbmerge/rtc_patch.py:425-431`, `code/tools/wbmerge/rtc_patch.py:460-469`, `code/tools/wbmerge/rtc_patch.py:480-494`, `code/tools/wbmerge/sai_patch.py:353-368`, `code/tools/wbmerge/sai_patch.py:425-443`, `code/tools/wbmerge/test_sai.py:442-459`, `work/LEDGER.md:621`, `work/LEDGER.md:670` | 자유 카메라를 켜면 SAI 사기 계산에서 한 명인 플레이어가 숨긴 몸과 대역 두 명으로 집계된다. 동시에 지휘관 보너스 거리는 지면 50 m 아래의 플레이어 몸으로 재므로, 대역 곁의 병사도 20 m 지휘관 보너스를 잃는다. 공성 궁병의 수비 강도 계산도 플레이어와 대역을 모두 센다. F10 켜기만으로 사기 변화량과 공성 엄호 여부가 달라질 수 있다. | RTC는 대역을 살아 있는 같은 팀 에이전트로 만들고, 원래 플레이어도 죽이지 않은 채 대역 아래 지면 50 m 밑으로 옮긴다. `s_morale`의 첫 순회는 모든 살아 있는 사람을 세어 대역을 제외하지 않는다. 대역 제외는 둘째 순회의 용기 변경 대상에만 있다. 지휘관 거리는 `team_get_leader`가 돌려준 원래 플레이어 에이전트의 위치로 잰다. `s_sarch`의 인원 순회도 모든 살아 있는 사람을 수비/공격 중 한쪽에 더한다. 시험은 오히려 `플레이어 + 3 + 대역 = 5`를 기대해 중복 집계를 고정하고, 대역의 용기 슬롯만 불변인지 본다. 원장은 대역을 사기 계산에서 뺀다고 적어 코드·시험과 모순된다. | 플레이어 몸을 `(0,0,-50 m)`, 대역과 아군 병사를 지면 가까이에 두고 양편 실제 인원을 같게 만든 뒤 `sai_morale_tick`을 실행한다. 대역을 병력 수에서 빼고, 대역 위치를 플레이어 지휘관의 대표 위치로 써 `MORALE_LEAD`가 붙는지 단정한다. 공성에서는 대역 하나 때문에 `defenders×100 ≥ attackers×40` 경계가 바뀌지 않는 입력을 추가한다. | 대역 병종을 사기와 공성 인원 집계에서 제외한다. 지휘관이 숨긴 플레이어 몸이고 살아 있는 대역이 있으면 거리 계산에 대역 위치를 사용한다. RTC를 실제로 켠 상태를 SAI 해석기 시험으로 구성한다. |
| CA-03 | 중 | C1·T | `code/tools/wbmerge/sai_patch.py:301-317`, `code/tools/wbmerge/test_sai.py:367-405` | 같은 적 배치에서도 이전 상태가 방패벽이면 긴급 창벽 조건을 무시한다. 방패와 창을 모두 갖춘 대형이 원거리 적 때문에 방패벽인 동안 기병이 30 m 안으로 들어와도 고수·창 버티기로 바뀌지 않는다. | `l22`는 창벽, `l23`은 방패벽 조건이다. 벽 상태 0에서는 `l22`를 먼저 검사해 창벽을 우선한다. 그러나 상태 2에서는 `l23`만 검사해 참이면 방패벽 시간을 계속 갱신하고 `l22`는 전혀 보지 않는다. 따라서 `l22=l23=1`인 동일 상태가 초기 상태에서는 창벽, 기존 방패벽에서는 방패벽이 된다. 현재 시험은 창벽과 방패벽에 처음 진입하는 경우만 따로 검사한다. | 창과 방패를 함께 가진 AI 보병 6명을 원거리 적 3명으로 먼저 방패벽에 넣은 다음, 25 m에 적 기병을 추가한다. 다음 `sai_wall_tick`에서 `wst==1`이고 `O_HOLD`·`O_CLOSER`가 나오는지 단정한다. 현재는 `wst==2`로 남는다. | 상태 2 처리에서도 `l22`를 먼저 확인해 창벽으로 전환한다. 상태별 분기보다 원하는 최종 상태의 우선순위를 먼저 결정하고 전이를 처리하도록 정리한다. |
| CA-04 | 상 | C5·C9·T | `code/tools/wbmerge/rtc_patch.py:1457-1492`, `code/tools/wbmerge/rtc_patch.py:1591-1608`, `code/tools/wbmerge/sai_patch.py:678-706`, `code/tools/wbmerge/sai_patch.py:709-728`, `code/tools/wbmerge/test_rtc.py:1293-1305`, `code/tools/wbmerge/test_rtc.py:1765`, `code/tools/wbmerge/test_sai.py:232-235`, `code/tools/wbmerge/test_sai.py:647-684`, `code/tools/wbmerge/chain.py:30-34`, `code/tools/wbmerge/chain.py:84` | 원본 훅을 일부 못 찾은 생성 결과를 성공으로 낼 수 있다. SAI에서는 pandol 사격 AI 차단이나 무기 교체 건너뛰기가 빠져 두 AI가 동시에 병사를 조작할 수 있다. RTC에서는 생성 트리거 가드가 빠져 대역 생성 시 부대 ID 오류가 재발하거나, 전술 가드가 빠져 배치 중 적 AI가 움직일 수 있다. | SAI는 찾은 `shooter`·`exchange` 목록을 기록만 하고, 최종 검증은 `belfry` 한 곳에만 한다. RTC도 `spawn_guarded`·`tactic_guarded`를 기록해 반환할 뿐 기대 집합과 비교하지 않으며 CLI 요약에도 출력하지 않는다. 기대하는 SAI 5곳·7곳과 RTC 생성 2곳·전술 4곳은 정상 입력을 대상으로 한 시험의 `check`에만 있다. 거부 시험은 이 미션 훅을 변이하지 않는다. 체인은 하위 생성기의 종료 코드만 보고 stdout은 버리므로, SAI가 “4곳/6곳”을 출력해도 빌드는 성공한다. | SAI 입력 사본에서 shooter 조건 한 곳 또는 exchange 훅 한 곳의 모양을 바꾸고 `S.build()`가 `PortError`를 내는지 단정한다. 현재는 짧아진 로그를 반환하며 성공한다. RTC도 알려진 생성/전술 훅 하나를 바꾼 입력에서 기대 훅 집합 불일치로 중단해야 한다. | 각 생성기 안에서 기대 대상 이름·개수·필요하면 트리거 지문을 대조하고 하나라도 다르면 출력 완료 전에 중단한다. 시험에는 정상 결과 개수뿐 아니라 각 훅을 하나씩 훼손한 거부 사례를 넣는다. |
| CA-05 | 중 | C3·C9·T | `code/tools/wbmerge/sai_patch.py:17`, `code/tools/wbmerge/sai_patch.py:562-581`, `code/tools/wbmerge/test_sai.py:670-679` | “입력에서 슬롯을 이미 쓰면 멈춘다”는 보장이 스크립트와 미션 템플릿에만 적용된다. 화면·단순 트리거·일반 트리거·메뉴·대화에서 에이전트 슬롯 1300~1308 또는 팀 슬롯 100~228을 쓰면 충돌을 놓치고 성공한다. 전투 화면이나 주기 트리거가 같은 슬롯을 쓰면 SAI 상태·인원·벽 상태가 서로 덮인다. | `clash()` 호출 범위는 `mod0.scripts()`와 `mod0.mission_triggers()`뿐이다. 그 밖의 연산 블록 파일은 읽지 않는다. 거부 시험도 `game_start` 스크립트에 슬롯 연산을 넣는 두 경우만 검사한다. | 기존 presentation 이벤트나 `simple_triggers.txt` 블록에 `team_set_slot 0 150 1`을 넣은 입력을 만들고 빌드 중단을 기대한다. 현재 검사에는 그 파일을 읽는 경로가 없어 성공한다. | 슬롯 연산이 올 수 있는 모든 컴파일 파일의 연산 블록을 순회해 검사한다. 최소한 presentations·simple triggers·triggers·menus·conversation을 포함하고 파일 종류별 변이 시험을 둔다. |
| CA-06 | 중 | C9·T | `code/tools/wbmerge/chain.py:1-3`, `code/tools/wbmerge/chain.py:99-101` | `--compare`의 바이트 비교가 비대칭이다. 비교 대상 폴더에만 있는 `.txt`는 전혀 검사하지 않아 출력에서 파일 하나가 빠졌어도 `다른 txt 0 []`라고 보고할 수 있다. | 비교 목록은 출력 폴더 `M`의 파일만 순회한다. `a.compare` 쪽 파일 목록과의 차집합을 만들지 않는다. 반대로 비교 폴더에 출력 파일이 없으면 차이로 보고하지 않고 파일 열기 예외로 끝난다. | 공통 파일은 같은 두 폴더를 만들고 비교 폴더에만 `extra.txt`를 둔다. 누락 파일 한 건을 기대해야 하지만 현재 결과는 다른 파일 0건이다. | 두 폴더의 `.txt` 이름 합집합을 기준으로 누락·추가·내용 차이를 각각 보고하고, 차이가 있으면 비정상 종료하도록 한다. |

## 3. 이미 알려진 후보(work/G1A_OPEN.md)에 대한 의견

없음. 위 지적은 기존 후보의 단순 반복이 아니라 설정 파일 실패 경로, RTC 대역과 SAI 집계의 교차 결함, 상태 전이 및 생성기 중단 조건에서 새로 확인한 사항이다.

## 4. 대조한 범위

끝까지 읽은 파일:

- `code/tools/wbmerge/chain.py`
- `code/tools/wbmerge/rtc_patch.py`
- `code/tools/wbmerge/sai_patch.py`
- `code/tools/wbmerge/test_rtc.py`
- `code/tools/wbmerge/test_sai.py`
- `work/G1A_OPEN.md`

일부만 읽고 대조한 파일:

- 의존 모듈은 호출되는 파서·조립기·화면 보조·상수와 관련 연산 정의 중심으로 확인했다: `pf_hooks.py`, `wbfmt.py`, `port_items.py`, `port_features.py`, `pf_settings.py`, `oso_ui.py`, `oso_const.py`, `third_party/wreck/header_operations.py`. 나머지 참고 의존 파일은 import 관계와 대상 식별자만 확인했으며 전체 본문 검수는 하지 않았다.
- `work/LEDGER.md`의 RTC·SAI 단위 줄과 단위 간 결합 표, `work/SCENARIOS.md`의 RTC·SAI 논리 경계 및 시험 대응표, `work/RULES2.md`의 화면 규칙, `work/X_DIFF.md`의 19·22단계 변경 레코드와 중복 수정 목록을 대조했다.
- `context/TROUBLESHOOTING.md` 7~9절, `context/HANDOFF.md` 8절, `context/games_mount-blade-warband.md` 5절의 RTC·SAI 및 엔진 제약 관련 부분을 대조했다.

## 5. 확인하지 못한 것

- 원본 모듈과 생성 결과 txt가 없어 실제 18·21단계 입력의 훅 위치·슬롯 사용·레코드 번호를 다시 산출해 확인하지 못했다.
- 제약에 따라 파일을 쓰는 시험은 실행하지 않았다. 또한 시험 기본 입력인 `base18`·`base21` 생성 결과가 이 작업 폴더에 없어 `test_rtc.py`·`test_sai.py`·`validate.py`를 실행하지 못했다.
- 실제 게임에서 대역 사망·사상자 합산, 사망 카메라가 없는 전투 템플릿, 공성 사다리·공성탑 AI, `agent_kick`·무기 잠금의 엔진 동작은 확인하지 못했다.
- 수백~천 명 전투의 프레임 부하와 화면의 실제 글자 폭·야간 대비·잘림은 코드만으로 확정하지 못했다.
- `chain.py`의 설치본 경로와 연결 폴더는 작업 폴더 밖이므로 전체 체인 실행 및 비교 결과를 확인하지 않았다.
