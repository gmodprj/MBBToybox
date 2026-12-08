# 병사 AI 개선(SAI) — 구현 완결

Dec 08, 2026 · @claude

빌드 22단계 병사 AI(`tools/wbmerge/sai_patch.py`)를 게임에 설치하고 p23에서 저장 없이 들판 전투 1번과 사다리 공성 2번을 확인했다. 확인하며 찾은 화면 겹침 2곳과 사다리 막힘 1건을 고쳐 `build\sai3`로 다시 설치했다. 그 뒤 처음 설치 전 기준을 fin42가 아니라 fin38로 잘못 알아 PCTF 레벨 적용 수정(fin42)을 지운 것을 찾아, develop을 합쳐 만든 `build\sai4`로 바로잡았다. 해석기 시험 196건, 전체 시험 묶음 59건 통과(실패 0건, 요약 `build\sai4\logs\summary.txt`).

## 1. 기준점

Warband 1.174(Steam) + WSE2 x64 + Prophesy of Pendor 3.9.5, 기준일 2026-12-08. 설치본은 `build\sai4\module`(fin42와 `mission_templates`·`presentations`·`quick_strings`·`scripts`·`variables`.txt만 다름. fin42는 fin38과 `scripts.txt`만 다른 PCTF 레벨 적용 수정 판, `docs/pctf-phoenix12-tree-plan.md` 10절).

## 2. 설치와 백업

| 빌드 | 설치한 파일 | 설치 전 백업 |
| --- | --- | --- |
| `build\sai1` | 5개(`mission_templates`·`presentations`·`quick_strings`·`scripts`·`variables`.txt) | `backup\sai_2026-12-08\module`(설치되어 있던 fin42의 5개) |
| `build\sai3` | 3개(`mission_templates`·`presentations`·`scripts`.txt, 나머지 둘은 sai1과 같음) | `backup\sai3_2026-12-08\module`(sai1의 3개) |
| `build\sai4` | 1개(`scripts.txt`, 나머지 넷은 sai3와 같음) | `backup\sai4_2026-12-08\module`(sai3의 1개) |

- fin42로 되돌리려면 `backup\sai_2026-12-08\module`의 5개를 모듈 폴더에 복사한다. 새 변수는 목록 끝(base 3100 뒤)에만 있어, 병사 AI를 넣은 뒤 저장한 세이브를 fin42로 불러오면 그 변수만 버려진다(확인하지 않음).
- `module.ini`는 빌드 쪽과 설치본의 `load_mod_resource` 두 줄 순서만 달라 바꾸지 않았다(sai1 때도 같음).
- 세이브 확인: 시험 전후 `sg02.sav`(사용자 게임)·`sg04.sav`(p23)의 SHA-256이 같다. 시험 세이브 사본 `backup\sai_save_2026-12-08\sg04.sav`.

## 3. 게임 확인

게임은 `mb_warband_wse2_x64.exe --module "Prophesy of Pendor Complete" --no-intro`로 바로 띄웠다. 전투 상대와 공성은 사용자가 치트 메뉴로 만들었다(`games/mount-blade-warband.md` 5절).

| 항목 | 빌드 | 결과 |
| --- | --- | --- |
| 모드 옵션 → `병사 AI` 버튼 | sai1 | 열림. 그러나 버튼이 아래 줄 오른쪽의 `Pendor Tweaks` 버튼(800, 24)과 같은 자리에 겹쳤다 → 4절 |
| 설정 화면 표시·체크·숫자·기본값·완료 | sai1 | 값이 맞게 나오고 체크 해제·숫자 바꾸기·기본값·완료 모두 동작. 카드 제목(`기능 (체크하면 켭니다)`, `수치`)과 아이콘이 첫 줄과 겹치고 첫 체크 상자가 방패 아이콘 밑에 깔렸다 → 4절 |
| 들판 전투(`mst_lead_charge`, 밤, 634 대 농민 반란군 1,004) | sai1 | 몇 분 동안 오류 없이 진행. 화면·`rgl_log.txt` 모두 SCRIPT ERROR 0건. 밤이라 병사 하나하나의 동작은 가려내지 못함 |
| 사다리 공성(`castle_27_exterior`, 발톱 성) | sai1 | 끝까지 진행해 이김, SCRIPT ERROR 0건. 사용자가 사다리를 제대로 못 탄다고 지적 → 4절 |
| 버튼 자리(위 줄 290, 680) | sai3 | `전장 지휘` 옆에 따로 서고 다른 버튼과 겹치지 않음 |
| 설정 화면 줄 간격 | sai3 | 카드 제목·아이콘과 첫 줄이 떨어지고 체크 상자 8개·숫자 칸 3개가 가려지지 않음 |
| 사다리 공성(`town_3_walls`, 에토스) | sai3 | 두 사다리에 병사가 위까지 줄지어 오르고, 밑의 줄이 1분 반쯤에 크게 줄며 성벽 위로 올라섬. SCRIPT ERROR 0건 |
| p23 불러오기, 모드 옵션 버튼, 병사 AI 설정 화면 | sai4 | 정상. SCRIPT ERROR 0건(PCTF 수정은 22단계 전 출력이 fin42와 파일 단위로 같음을 확인, fin42 자체의 게임 확인은 `docs/pctf-phoenix12-tree-plan.md` 10절) |

## 4. 찾아서 고친 것

| 증상 | 원인 | 조치 |
| --- | --- | --- |
| 모드 옵션의 `병사 AI` 버튼이 `Pendor Tweaks` 버튼과 겹침 | 아래 줄 오른쪽(800, 24)이 이미 Pendor Tweaks 자리였다. 시험은 같은 화면에서 `position_set` 연산으로 놓은 버튼끼리만 비교해 다른 방식으로 놓는 Pendor Tweaks 버튼을 보지 못했다 | 위 줄 `전장 지휘`(140, 680) 옆 (290, 680)으로. 시험에 기사단 요새·전장 지휘·pandol 기능·완료·Pendor Tweaks 자리와 같은 줄이면 x 150 이상 떨어지는지 확인을 더함 |
| 설정 화면 카드 제목·아이콘이 첫 줄과 겹침 | 첫 줄 y(612·404)가 제목 아이콘(626·424)과 붙어 있었다 | 기능 줄 590·558·526·494, 수치 줄 392·360·328, 카드 높이와 안내 줄 y를 맞춤. 시험에 제목과 첫 줄 사이 24 이상 확인을 더함 |
| 사다리 공성에서 병사들이 사다리를 제대로 못 탐(사용자 지적) | ④ 거리 유지가 가장 가까운 적과의 거리를 3차원으로 잰다. 사다리 밑·사다리 위의 궁병은 성벽 위 수비병과 4~8 m 안에 들어 땅 높이 쪽으로 4 m 물러났다가 2초 뒤 다시 붙기를 되풀이해 사다리를 막을 수 있었다. 같은 공성에서 모든 대형에 `여기서 대기!`(전장 지휘가 고른 대형을 그 자리로 보냄)도 걸렸는데 어디서 왔는지는 모른다. 두 원인 가운데 어느 쪽이 얼마나 막았는지는 가려내지 못했다 | ④를 성벽 공격 전투(`mst_castle_attack_walls_ladder`·`_belfry`)에는 붙이지 않음(`agent_triggers`). 다른 전투에서도 높낮이 차가 1.5 m(`KEEP_DZ`)를 넘는 적은 보지 않고, 물러날 자리는 땅 높이가 아니라 병사 자신의 높이로 둔다. 고친 뒤 사다리 공성에서 막힘이 다시 나오지 않음(3절) |
| (사용자 보고 아님) 설치한 sai1·sai3에 fin42의 PCTF 레벨 적용 수정이 빠져, 게임의 PCTF 레벨 적용이 fin38 때로 돌아가 있었다(병합하려던 PR이 develop과 충돌해 찾음) | 같은 날 다른 작업이 fin42(`scripts.txt`)를 설치하고 PR #17로 develop에 넣었는데, 이 작업은 그 전 develop에서 분기한 코드로 빌드하고 설치 기준을 fin38로 알았다. 설치 전 백업의 `scripts.txt`가 fin42와 같은 것으로 확인 | develop을 합친 코드로 `build\sai4`를 만들어(22단계 전 출력 5개가 fin42와 같음을 확인) `scripts.txt`를 설치. 설치 전에는 설치본과 비교하고, 작업 중 develop에 들어온 PR을 합친 뒤 빌드한다 |
| (작업 절차) 충돌로 병합이 실패한 PR이 닫혔다 | 병합·브랜치 지우기를 한 명령줄에 이어 붙여, 병합 실패 뒤에도 로컬·원격 작업 브랜치가 지워졌다(원격 브랜치가 지워지면 PR이 닫힌다) | 커밋(901210d)에서 브랜치를 되살리고 develop을 합쳐 PR을 다시 열었다. 병합 결과를 확인한 뒤에 브랜치를 지운다 |

빌드 중 일: `chain.py`에 상대 경로(`build/sai2`)를 주면 `mklink /J`가 실패해 멈춘다. Windows 절대 경로를 준다(`HANDOFF.md`의 다시 만들기 사용법대로). 실패한 `build\sai2`는 연결 폴더가 없는 것을 확인하고 지운 뒤 다시 만들었고, sai2는 ④를 고치기 전 판이라 설치하지 않았다.

## 5. 시험

- 해석기 시험 `test_sai.py`(입력 `build\sai4\base21`, sai3에서도 같음): 196건 통과. 이번에 더한 5건은 ④가 성벽 공격에만 빠짐, 3 m 위 적에게 물러나지 않음, 1 m 위 적에게는 물러나되 자리 높이는 병사 높이, 모드 옵션 버튼이 다른 모드 버튼과 떨어짐, 설정 카드 제목과 첫 줄이 떨어짐.
- 전체 시험 묶음 `bash tools/wbmerge/runall.sh build/sai4/logs build/sai4`: 59건 통과(실패 0건, 요약 `build\sai4\logs\summary.txt`). sai3에서도 59건 통과(실패 0건).

## 6. 확인하지 못한 것

- ② 공성탑 배정: 두 번 모두 사다리 성이어서 공성탑 장면을 보지 못했다. 해석기 시험만 통과(게임 미확인).
- ⑥ 공성 궁병, ① 무기 고정, ⑤ 일제·교대 사격, ⑦ 창벽·방패벽, ⑧ 막기·방향 바꾸기·발차기, ③ 사기: 오류 없이 돈 것만 확인했고 병사 하나하나의 동작은 화면으로 가려내지 못했다(밤 들판, 멀리서 본 공성).
- `SAI_04_IMPL_START.md` 6절의 엔진 동작(잠금이 스크립트 무기 들기도 막는지, 공격·막기 방향 번호, `agent_kick`이 AI에게 발차기를 시키는지, 공격 허용 지정 목적지로 물러나며 쏘는지)도 아직 보지 못했다.
- 사다리 공성에서 걸린 `여기서 대기!` 명령의 출처.

## 출처

- `docs/sai/SAI_04_IMPL_START.md`·`SAI_05_IMPL_PROGRESS.md`, `tools/wbmerge/sai_patch.py`, `tools/wbmerge/test_sai.py`
- 게임 로그 `E:\SteamLibrary\steamapps\common\MountBlade Warband\rgl_log.txt`(2026-12-08)
