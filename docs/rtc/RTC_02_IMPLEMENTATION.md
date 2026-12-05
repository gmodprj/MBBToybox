# 전장 지휘(RTC) — 기본 기능 구현 기록

Dec 05, 2026 · @claude

계획(`README.md`) 가운데 사용자가 고른 '기본 기능'을 빌드 19단계 생성기 `tools/wbmerge/rtc_patch.py`로 만들었다. 해당 기능은 자유 카메라, 지면 클릭 이동, 대형 고르기, 돌격·정지, 설정 화면이다. 전투 템플릿 9곳에 트리거 4개를 달았다. 해석기 시험은 실패 0건이다. 게임 안에서는 설정 화면만 확인했다. 전투 안에서는 F10 버그를 찾아 고쳤지만, 고친 빌드(`build\fin14`)는 아직 게임에서 보지 않았다.

## 1. 기준 정보

| 항목 | 내용 |
| --- | --- |
| 대상 | Warband 1.174 (Steam) + WSE2 x64 + PoP 3.9.5 Complete, 기준일 2026-12-05 |
| 빌드 | 19단계 `19_rtc`, 입력 18단계(DFES) 결과 `base18`. 설치본 `build\fin14`(2026-12-05) |
| 설치 백업 | `backup\rtc_2026-12-05`(fin13 설치 전 5개 파일), `backup\rtc_2026-12-05b`(fin14 설치 전 2개 파일) |
| 범위 | 싱글 플레이 전투 전용. 멀티플레이 템플릿에는 넣지 않는다(`CLAUDE.md` 3-1) |

## 2. 사용자 결정 (2026-12-05)

| 물음 | 결정 |
| --- | --- |
| 이번 범위 | 기본 기능까지(자유 카메라 이동·회전·높이·지형/경계 제한, 지면 클릭 이동, 대형 선택, 돌격). 대기열·깃발 표시·후방 지휘는 뒤로 미룸 |
| 살아 있을 때 플레이어 몸 | 살아 있어도 허용. 몸은 그 자리에 서 있고 경고 문구를 보인다 |
| 키 | RTS식: F10 켜기/끄기, WASD 이동, Q/E 회전, 휠·R/F 높이, 오른쪽 끌기 시점, Shift 빠르게, 숫자 키 대형, 왼쪽 클릭 이동 |
| 시간 조절 | 넣지 않음(치트 모드를 건드리지 않음) |
| 켜기 | 설정 화면에서. 기본 켜짐 |
| 넣을 전투 | 모든 전투(아래 9곳) |
| 클릭 명령 | 그 자리로 가서 고수. 돌격은 따로(G) |

계획 문서 5-4절의 결정 항목 가운데 병사 조종(빙의)은 이번 범위 밖이라 정하지 않았다.

## 3. 넣은 것

### 3-1. 조작

| 키 | 동작 |
| --- | --- |
| F10 | 자유 카메라 켜기·끄기(켠 뒤 0.3초 안의 F10은 무시) |
| W A S D | 카메라 이동. 속도는 지면 위 높이에 비례(초당 8 m + 높이의 1.5배, 높이 10 m면 초당 23 m), Shift면 세 배. 마우스를 화면 가장자리에 대도 이동 |
| Q E | 좌우로 돌기(초당 90도). 오른쪽 버튼을 누른 채 끌면 시점 회전·고개 들기 |
| 휠, R F | 높이. 지면 위 1.5 m~150 m, 장면 경계 안 |
| 1~9, 0 | 대형 고르기(Ctrl을 누르면 더하기), 0은 전체 |
| 왼쪽 클릭 | 고른 대형이 클릭한 지면으로 가서 고수 |
| G, X | 돌격, 그 자리에 정지 |
| Backspace | 원본 명령 지도. 닫으면 자유 카메라가 그 자리에서 이어진다 |

화면 아래에 조작 힌트 두 줄과 '고른 대형' 줄을 보인다. 살아 있을 때는 '(몸은 그 자리에 서 있습니다)'를 덧붙인다.

### 3-2. 구현 방식

| 부분 | 방식 |
| --- | --- |
| 입력 받기 | 입력을 받는 화면(플래그 0, 배경 없음) `prsnt_rtc_cam`을 띄워 매 프레임 트리거에서 키·마우스를 읽는다. 이 화면이 떠 있는 동안 플레이어 몸은 움직이지 않는다(예상, 게임 미확인) |
| 카메라 | `mission_cam_set_mode 1`, 매 프레임 `rtc_cam_apply`가 장면 경계·지면 높이로 자른 뒤 방향(rtc_yaw)·고개(rtc_pitch)를 돌려 놓는다. 시간은 `store_application_time`(실제 ms) |
| 지면 찾기 | `mouse_get_world_projection`의 광선을 2 m씩 최대 1 km 따라가며 `position_set_z_to_ground_level`과 견주고, 넘은 구간을 8번 반으로 나눈다(지형만, 소품 무시) |
| 이동 명령 | 원본 `prsnt_battle`의 지도 클릭 처리 연산(대형 9개 + PoP 대형 블록, 94줄)을 빌드 때 뽑아 스크립트 `rtc_move`로 옮긴다. 원본 지도 클릭과 똑같이 고수 명령과 위치를 주고, PoP 대형이 켜져 있으면 motomataru 대형 스크립트를 부른다 |
| 대형 고르기 | `team_set_order_listener`. 명령 전에 `rtc_sel_sync`가 `class_is_listening_order`로 `g_formation_groupK_selected`를 맞춘다 |
| 돌격·정지 | `team_give_order_from_order_panel`(원본 명령 패널 스크립트, 대형 스크립트까지 부름) |
| 사망 카메라 | 켜 있는 동안 PoP `deathcam_on`을 2로 두어 사망 카메라 트리거를 멈춘다. 끌 때 쓰러져 있으면 `deathcam_on 1`과 지금 카메라 위치를 사망 카메라에 넘기고, 아니면 원래 값과 `mission_cam_set_mode 0`으로 돌린다 |
| 설정 | 세이브 밖 `문서\Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete\rtcconfig.json`, 키 `off`(없거나 0이면 켜짐). WSE2 dict 연산 |
| 설정 화면 | 야영 → `[펜도르의 예언] 모드 설정` → 왼쪽 위 `전장 지휘` 버튼(140, 680) → `prsnt_rtc_settings`(공통 틀, 체크 상자, 조작 안내, 빨간 경고, 완료) |

### 3-3. 모듈에 더한 것

| 파일 | 더한 것 |
| --- | --- |
| `variables.txt` | 98개(base 2800까지 채움 칸 `rtc_gap_*` 84 + `rtc_*` 14) |
| `scripts.txt` | 8개: `rtc_cfg_load`, `rtc_cfg_save`, `rtc_cam_apply`, `rtc_cam_off`, `rtc_ground`, `rtc_sel_sync`, `rtc_move`, `rtc_hint_update` |
| `presentations.txt` | 화면 2개 `prsnt_rtc_cam`·`prsnt_rtc_settings`, `prsnt_mod_options` 불러오기 끝에 버튼, 이벤트 앞에 분기 |
| `quick_strings.txt` | 26개 |
| `mission_templates.txt` | 아래 9곳의 트리거 목록 끝에 4개: 시작 때 설정 읽기, F10 켜기, 원본 지도가 닫힌 뒤 이어 가기, 끈 뒤 F10을 떼면 다시 켤 수 있게 |

전투 템플릿 9곳: `lead_charge`, `village_attack_bandits`, `village_raid`, `besiege_inner_battle_castle`, `besiege_inner_battle_town_center`, `castle_attack_walls_defenders_sally`, `castle_attack_walls_belfry`, `castle_attack_walls_ladder`, `bandit_lair`.

기존 레코드는 개수 줄과 모드 옵션 두 곳만 바뀐다. 병종·메뉴·단순 트리거는 건드리지 않는다. 생성기는 이미 적용된 입력, DFES가 없는 입력, 변수 수가 base를 넘는 입력, 필요한 PoP 변수·스크립트가 없는 입력은 거부한다. 지도 클릭 처리를 찾지 못한 입력도 거부한다.

## 4. 시험

| 시험 | 결과 |
| --- | --- |
| `test_rtc.py`(해석기, 약 60항목: 범위, validate, 카메라 이동·회전·높이·경계, 지면 찾기, 대형 고르기, 클릭 이동, PoP 대형, 돌격·정지, 힌트, 끄기·사망 카메라 넘기기, 이어 가기, 켠 그 프레임의 F10, 설정 화면, 거부 조건) | 실패 0건(`build\fin14\base18`) |
| `runall.sh`(전체 55건) | `build\fin14`로 55건 통과, 실패 0건(약 21분) |
| 체인 비교 | fin14는 fin13과 `presentations.txt`·`variables.txt` 두 파일만 다름(F10 수정분) |

### 4-1. 게임 내 확인 (2026-12-05, p23 불러오기만, 저장 안 함)

| 항목 | 결과 |
| --- | --- |
| 모드 설정 화면의 `전장 지휘` 버튼(왼쪽 위), 설정 화면 모양 | 확인 |
| 체크 끄기·켜기 → `rtcconfig.json`에 `"off" : "1"`/`"0"` 저장, 다시 열면 그 값을 읽음, Esc·완료 → 모드 설정 화면 | 확인 |
| 들판 전투가 `lead_charge`로 열림(`rgl_log.txt`), Backspace·F1이 게임에 들어감 | 확인 |
| fin13: 전투 중 F10 | **아무 일도 없음.** 원인: 전투 트리거가 F10으로 화면을 연 그 프레임에 화면의 매 프레임 트리거도 돌아, 같은 F10 눌림을 보고 바로 닫았다. 수정: 켠 뒤 0.3초(`ARM_MS`) 안의 F10은 무시(`rtc_t0`) → fin14 |
| 세이브 | 시험 뒤 `sg04`·`sg02`·`last_savegame_backup` 해시가 시험 전과 같음 |

### 4-2. 아직 게임에서 보지 않은 것 (fin14로 다음에 볼 것)

- F10으로 켜지고 끄이는지, 끈 뒤 원래 시점
- 입력을 받는 화면이 떠 있는 동안 플레이어 몸이 멈추는지, 왼쪽 클릭이 공격으로 새지 않는지
- `key_is_down`·마우스 버튼·휠이 화면 안에서 듣는지, `mouse_get_world_projection`이 맞는 지면을 주는지
- 클릭 이동(PoP 대형 켜짐·꺼짐), 대형 고르기, G·X
- 힌트 줄 위치·글꼴, `str_store_class_name`의 대형 이름 표시
- Backspace 뒤 이어 가기, 쓰러진 뒤 사망 카메라 넘기기
- 공성·마을 습격·은신처 템플릿

## 5. 남은 일

1. 4-2절을 fin14로 게임에서 확인하고, 나온 문제를 고친다.
2. 미룬 기능: 명령 대기열(Shift), 깃발·경로 표시, 후방에서 지휘(전투 직전 메뉴), 병사 따라가기. 시간 조절은 사용자 결정으로 넣지 않는다.

## 출처

- 계획과 참고 모드: `docs/rtc/README.md`
- 생성기·시험: `tools/wbmerge/rtc_patch.py`, `tools/wbmerge/test_rtc.py`, `tools/wbmerge/chain.py`(`19_rtc`), `tools/build_complete.ps1`(`-NoRtc`)
- Warband 연산: `tools/wbmerge/third_party/wreck/header_operations.py`, `E:\SteamLibrary\steamapps\common\MountBlade Warband\WSE2 SDK\header_operations_addon.py`
