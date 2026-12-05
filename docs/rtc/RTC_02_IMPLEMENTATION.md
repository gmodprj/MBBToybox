# 전장 지휘(RTC) — 기본 기능 구현 기록

Dec 05, 2026 · @claude

계획(`README.md`) 가운데 사용자가 고른 '기본 기능'을 빌드 19단계 생성기 `tools/wbmerge/rtc_patch.py`로 만들었다. 해당 기능은 자유 카메라, 지면 클릭 이동, 대형 고르기, 돌격·정지, 설정 화면이다. 전투 템플릿 9곳에 트리거 7개를 단다. 살아 있을 때 켜면 플레이어 몸(타던 말 포함)을 전장 구석 땅속에 숨긴다. 키는 WSE2 모드용 게임 키라 `설정 > 조작 설정`에서 바꾼다. 막을 수 없는 원본 명령 키(F1~F8·=·-)는 '그 자리에 정지'로 덮는다. 설치본 `build\fin23`으로 전투 안 켜기·끄기, 몸 숨기기와 되돌리기, 대형 고르기, 정지 덮기를 게임에서 확인했다(2026-12-05). 대역 병사(켜는 동안 AI가 대신 싸움)는 실험 스위치 `RTC_DECOY=1`로만 들어가며, 방식은 사용자 결정 대기다(5절).

## 1. 기준 정보

| 항목 | 내용 |
| --- | --- |
| 대상 | Warband 1.174 (Steam) + WSE2 x64 + PoP 3.9.5 Complete, 기준일 2026-12-05 |
| 빌드 | 19단계 `19_rtc`, 입력 18단계(DFES) 결과 `base18`. 설치본 `build\fin23`(2026-12-05, 대역 끔) |
| 설치 백업 | 빌드별 백업은 4-3절. `fin20`으로 되돌리려면 `backup\rtc_orderfix_2026-12-05\module`의 5개를 게임 모듈 폴더에 복사한다 |
| 범위 | 싱글 플레이 전투 전용. 멀티플레이 템플릿에는 넣지 않는다(`CLAUDE.md` 3-1) |

## 2. 사용자 결정 (2026-12-05)

| 물음 | 결정 |
| --- | --- |
| 이번 범위 | 기본 기능까지(자유 카메라 이동·회전·높이·지형/경계 제한, 지면 클릭 이동, 대형 선택, 돌격). 대기열·깃발 표시·후방 지휘는 뒤로 미룸 |
| 살아 있을 때 플레이어 몸 | 처음엔 '그 자리에 서 있음'으로 정했다. 게임에서 몸이 키에 그대로 움직여 다시 물었다 → **전장 밖 땅속에 숨김**(말 포함, 투명·무물리, 끄면 원래 자리로) |
| 키 | 처음엔 RTS식(Q/E 회전, R/F 높이, G 돌격, X 정지)이었다. 사용자가 G(무기 버리기)·Q(임무 창)가 겹친다고 알렸다 → **`설정 > 조작 설정`에 키를 더해 거기서 읽고, 안 되면 겹치지 않는 키로**. 조작 설정 방식이 돼서 그것으로 했다(3-1절) |
| 켜 있는 동안 원본 명령 키(F1~F8·=·-) | 처음엔 '막음'. `omit_key_once`로 막히지 않아 다시 물었다 → **누르면 바로 정지로 덮음**(3-2절) |
| 몸을 NPC처럼 싸우게 | 사용자가 '멀티용 조종 연산부터 시험'을 골랐다. `player_control_agent`가 싱글에서 듣지 않아 **대역 AI 병사로 싸움**을 골랐다. 대역을 만들어 보니 부작용이 있어 실험 스위치로 내렸다(5절, 결정 대기) |
| 시간 조절 | 넣지 않음(치트 모드를 건드리지 않음) |
| 켜기 | 설정 화면에서. 기본 켜짐 |
| 넣을 전투 | 모든 전투(아래 9곳) |
| 클릭 명령 | 그 자리로 가서 고수. 돌격은 따로 |

계획 문서 5-4절의 결정 항목 가운데 병사 조종(빙의)은 이번 범위 밖이라 정하지 않았다.

## 3. 넣은 것

### 3-1. 조작

키는 WSE2 모드용 게임 키(`gk_custom_1`~`12`)다. `설정 > 조작 설정` 목록 아래에 `전장 지휘: …` 12줄로 보이고 사용자가 바꿀 수 있다. 화면의 힌트와 설정 화면은 지금 배정된 키 이름을 읽어 보인다(`game_key_get_mapped_key_name`). 기본 키는 원본 전투 키 가운데 해로운 것(Q 임무 창, G 무기 버리기, C·I·P·L 창, H 방패 버리기, R 시점 전환, X 무기 모드)을 피했다.

| 기본 키 | 동작 |
| --- | --- |
| F10 | 자유 카메라 켜기·끄기(켠 뒤 3프레임 안의 F10은 무시) |
| W A S D | 카메라 이동. 속도는 지면 위 높이에 비례(초당 8 m + 높이의 1.5배), Shift(왼쪽·오른쪽)면 세 배. 마우스를 화면 가장자리에 대도 이동 |
| ← → | 좌우로 돌기(초당 90도). 오른쪽 버튼을 누른 채 끌면 시점 회전·고개 들기 |
| 휠, PgUp PgDn | 높이. 지면 위 1.5 m~150 m, 장면 경계 안 |
| 1~9, 0 | 대형 고르기(Ctrl을 누르면 더하기), 0은 전체(고정 키) |
| 왼쪽 클릭 | 고른 대형이 클릭한 지면으로 가서 고수(고정) |
| V, B | 돌격, 그 자리에 정지 |
| Backspace | 원본 명령 지도. 닫으면 자유 카메라가 그 자리에서 이어진다 |

화면 아래에 조작 힌트 두 줄과 '고른 대형' 줄을 흰 글자·검은 외곽선으로 보인다. 고른 대형이 넷 이상이면 이름 대신 번호, 아홉이면 `전체`로 줄인다(셋째 줄이 오른쪽 아래 체력 막대에 닿지 않게). 살아 있을 때는 `(몸은 숨겨 두었습니다)`를 덧붙인다.

### 3-2. 구현 방식

| 부분 | 방식 |
| --- | --- |
| 입력 받기 | 입력을 받는 화면(플래그 0, 배경 없음) `prsnt_rtc_cam`을 띄워 매 프레임 트리거에서 키·마우스를 읽는다 |
| 카메라 | `mission_cam_set_mode 1`. 카메라 위치는 변수(`rtc_px`·`py`·`pz`, cm)에 두고 매 프레임 `rtc_cam_apply`가 장면 경계·지면 높이로 자른 뒤 방향(rtc_yaw)·고개(rtc_pitch)를 돌려 놓는다. 엔진 카메라 위치를 다시 읽지 않는다. 켤 때는 몸 위치 + 눈높이 1.7 m에서 10 m 올리고 35도 내려다본다. 시간은 `store_application_time`(실제 ms), 0으로 읽히면 16 ms로 친다 |
| 몸 숨기기 | 켤 때 살아 있으면 몸(타던 말 포함)의 자리·방향·체력을 변수에 두고, 투명(`agent_set_visibility 0`)·무물리(`agent_set_no_dynamics 1`)로 장면 경계 왼쪽 아래 구석에서 2 m 안쪽, 지면 50 m 아래로 옮긴다. 켜 있는 동안 매 프레임 그 자리와 체력을 다시 맞춘다(원본 명령 지도가 화면을 닫은 동안에도). 끄면 원래 자리·방향으로 돌리고 물리·보이기를 되살린다. 쓰러진 뒤 켜면 건드리지 않는다 |
| 지면 찾기 | `mouse_get_world_projection`의 광선을 2 m씩 최대 1 km 따라가며 `position_set_z_to_ground_level`과 견주고, 넘은 구간을 8번 반으로 나눈다(지형만, 소품 무시) |
| 이동 명령 | 원본 `prsnt_battle`의 지도 클릭 처리 연산(대형 9개 + PoP 대형 블록, 94줄)을 빌드 때 뽑아 스크립트 `rtc_move`로 옮긴다. 원본 지도 클릭과 똑같이 고수 명령과 위치를 주고, PoP 대형이 켜져 있으면 motomataru 대형 스크립트를 부른다 |
| 대형 고르기 | `team_set_order_listener`. 명령 전에 `rtc_sel_sync`가 `class_is_listening_order`로 `g_formation_groupK_selected`를 맞춘다 |
| 돌격·정지 | `team_give_order_from_order_panel`(원본 명령 패널 스크립트, 대형 스크립트까지 부름) |
| 원본 키 막기 | 화면 run 끝에서 매 프레임 `omit_key_once`: 숫자·0, F1~F8·=·-, 마우스 버튼, 휠, 그리고 전장 지휘 게임 키에 지금 배정된 키(`game_key_get_key`, 둘째 키 포함). 숫자 키의 원본 반응은 막혔다. F1~F8·=·-, G·Q 같은 몸 동작·창 키는 막히지 않았다(4-1절) |
| 정지 덮기 | 켜 있는 동안 F1~F8·=·-가 눌리면 8프레임을 세며 1·6프레임째에 고른 대형에 `team_give_order_from_order_panel … 11`(그 자리에 정지)을 다시 내리고, 첫 번째에 `전장 지휘: 원본 명령 키 대신 고른 대형을 그 자리에 세웠습니다.`를 보인다. 원본 하위 메뉴의 둘째 키가 늦게 와도 덮게 두 번 내린다 |
| 전투 HUD | PoP 전투 HUD(처치 수, 병력 막대, 작은 지도)를 여는 원본 트리거 블록을 빌드 때 찾아 `!eq rtc_cam 1`로 감싼다(처치 수 9곳, 작은 지도 4곳). 끄는 트리거 끝에 템플릿마다 원본 처치 수 HUD 여는 블록을 붙여 다시 연다 |
| 사망 카메라 | 켜 있는 동안 PoP `deathcam_on`을 2로 두어 사망 카메라 트리거를 멈춘다. 끌 때 쓰러져 있으면 `deathcam_on 1`과 지금 카메라 위치를 사망 카메라에 넘기고, 아니면 원래 값과 `mission_cam_set_mode 0`으로 돌린다 |
| 설정 | 세이브 밖 `문서\Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete\rtcconfig.json`, 키 `off`(없거나 0이면 켜짐). WSE2 dict 연산 |
| 설정 화면 | 야영 → `[펜도르의 예언] 모드 설정` → 왼쪽 위 `전장 지휘` 버튼(140, 680) → `prsnt_rtc_settings`(공통 틀, 체크 상자, 지금 키로 쓴 조작 안내, 빨간 경고, 완료) |
| 기본 키 파일 | 모듈 폴더의 `module_controls_template.ini`(ASCII, CRLF, `Custom1`~`20`). 조작 설정의 이름은 모듈 `languages\en`·`ko\ui.csv` 끝에 더한 `ui_custom_key_1`~`12` 줄 |

### 3-3. 모듈에 더한 것

| 파일 | 더한 것 |
| --- | --- |
| `variables.txt` | 112개(base 2800까지 채움 칸 `rtc_gap_*` 84 + `rtc_*` 28, 새 변수는 목록 끝에만) |
| `scripts.txt` | 12개: `rtc_cfg_load`, `rtc_cfg_save`, `rtc_cam_apply`, `rtc_cam_off`, `rtc_ground`, `rtc_sel_sync`, `rtc_move`, `rtc_hint_update`, `rtc_body_hide`, `rtc_body_keep`, `rtc_body_back`, `rtc_key_names` |
| `presentations.txt` | 화면 2개 `prsnt_rtc_cam`·`prsnt_rtc_settings`, `prsnt_mod_options` 불러오기 끝에 버튼, 이벤트 앞에 분기 |
| `quick_strings.txt` | 47개 |
| `mission_templates.txt` | 아래 9곳의 트리거 목록 끝에 7개: 시작 때 설정 읽기, F10 켜기, 원본 지도가 닫힌 뒤 이어 가기, 끈 뒤 F10을 떼면 다시 켤 수 있게(+ 처치 수 HUD 다시 열기), 숨긴 몸 지키기, 대역이 쓰러지면 끄기(대역 끔이면 쓰이지 않음), 정지 덮기. 기존 트리거는 HUD 여는 블록만 감싼다 |
| `languages\en`·`ko\ui.csv` | 끝에 `ui_custom_key_1`~`12` 12줄 |
| `module_controls_template.ini` | 새 파일 |

전투 템플릿 9곳: `lead_charge`, `village_attack_bandits`, `village_raid`, `besiege_inner_battle_castle`, `besiege_inner_battle_town_center`, `castle_attack_walls_defenders_sally`, `castle_attack_walls_belfry`, `castle_attack_walls_ladder`, `bandit_lair`.

병종·메뉴·단순 트리거는 건드리지 않는다. 생성기는 이미 적용된 입력, DFES가 없는 입력, 변수 수가 base를 넘는 입력, 필요한 PoP 변수·스크립트가 없는 입력, 지도 클릭 처리를 찾지 못한 입력, 조건에서 HUD를 여는 트리거, 다른 모드가 쓰는 `module_controls*.ini`·`ui_custom_key_` 줄이 있는 입력은 거부한다. 체인이 게임 모듈 폴더의 ini·languages를 입력에 덮으므로, 앞서 설치한 이 단계의 출력(같은 내용의 template, 끝의 12줄)은 받아들인다.

## 4. 시험

| 시험 | 결과 |
| --- | --- |
| `test_rtc.py`(해석기: 범위, validate, 카메라 이동·회전·높이·경계, 지면 찾기, 대형 고르기, 클릭 이동, PoP 대형, 돌격·정지, 힌트, 몸 숨기기·지키기·되돌리기(말 포함), 끄기·사망 카메라 넘기기, 이어 가기, F10 무시 프레임, HUD 감싸기, 게임 키·키 이름·막을 키, 정지 덮기, 설정 화면, 기본 키 파일·ui.csv, 다시 빌드, 거부 조건). 기본(대역 끔)으로 돈 뒤 `RTC_DECOY=1`로 한 번 더 돌린다 | 두 판 모두 실패 0건(`build\fin23\base18`) |
| `runall.sh`(전체 55건) | `build\fin23`, 결과는 HANDOFF 3절 |
| 체인 비교 | fin23은 fin20과 `mission_templates`·`presentations`·`quick_strings`·`scripts`·`variables`.txt 5개만 다름 |

### 4-1. 게임 내 확인 (2026-12-05, p23 불러오기만, 저장 안 함)

| 빌드 | 항목 | 결과 |
| --- | --- | --- |
| fin13 | 모드 설정 화면의 `전장 지휘` 버튼, 설정 화면, `rtcconfig.json` 저장·읽기 | 확인 |
| fin13 | 전투 중 F10 | 아무 일도 없음. 화면을 연 그 프레임에 화면의 run도 같은 F10을 보고 닫았다 → 켠 뒤 잠깐 F10 무시(fin14, 지금은 3프레임) |
| fin14 | F10 | 시점만 뜨고 몸이 W 등에 그대로 움직였다(사용자 확인) → 몸 숨기기(fin15) |
| fin16 | F10 뒤 W를 누르는 동안 | 처치 수·작은 지도 HUD가 돌아오며 자유 카메라가 풀렸다. PoP HUD 트리거(작은 지도는 매 프레임)가 읽기 전용 HUD를 다시 열어 입력 화면이 닫혔다 → HUD 감싸기(fin17). 밤 장면에서 검은 힌트가 안 보였다 → 흰 글자(fin17) |
| fin17 | 대형을 여럿 고르면 셋째 줄이 체력 막대에 닿음 | 넷 이상은 번호로(fin18) |
| fin18 | 사용자가 직접 눌러 봄 | G가 무기를 버리고 Q가 임무 창을 열었다. 화면 run의 `omit_key_once`는 숫자 키만 막았다 → 게임 키(fin19) |
| fin19 | 조작 설정 | `module_controls.ini`만 두면 '키가 지정되지 않음'. `module_controls_template.ini` 이름이면 기본 키가 나왔다. 이름 `ui_custom_key_N`은 1부터 |
| fin19·20 | 켜기·끄기, HUD 숨김·되살림, 회전·높이·휠·Shift, 숫자 고르기, V 돌격, B 정지, 클릭 이동, 힌트 키 이름·폭 | 확인 |
| fin19·20 | F1 두 번 | 'Infantry, 여기서 대기!'가 나갔다. 화면 run과 미션 트리거의 `omit_key_once` 모두 F1~F8을 못 막았다 → 정지 덮기 |
| probe_pca | `player_control_agent`(멀티용 조종) | `multiplayer_get_my_player`가 -1, `SCRIPT ERROR … Invalid Player ID` → 싱글에서 몸을 AI에 넘길 수 없다 |
| fin21·22, probe_decoy | 대역 병사 | 5절 |
| **fin23** | F10 켜기 → `(몸은 숨겨 두었습니다)`, 1 → `고른 대형: Infantry`, F1 두 번 → 덮기 안내 두 번 + 'Infantry, 여기서 대기!', F10 끄기 → 원래 자리·시점, 처치 수 HUD 돌아옴, 사망 카메라 없음, Tab 퇴각 → 아군 사상자 없음 | 확인. `rgl_log.txt`의 SCRIPT ERROR 0건 |
| 모두 | 세이브 | 시험 뒤 `sg04`·`sg02`·`last_savegame_backup` 해시가 시험 전과 같음 |

### 4-2. 아직 게임에서 보지 않은 것

- 공성·마을 습격·은신처 템플릿(해석기 시험만)
- 말을 탄 채 켜고 끄기(해석기 시험만)
- 쓰러진 뒤 끌 때 사망 카메라 넘기기
- fin23의 설정 화면 경고 문구 폭(같은 문구를 fin15~fin20에서 봤다)

### 4-3. 빌드와 설치 백업

| 빌드 | 바뀐 것 | 설치 전 백업(`backup\…\module`) |
| --- | --- | --- |
| fin13 | 첫 설치 | `rtc_2026-12-05`(fin12 때 5개) |
| fin14 | F10 켜자마자 닫힘 수정 | `rtc_2026-12-05b`(2개) |
| fin15 | 몸 숨기기, 카메라 위치 변수, 프레임 무시. 같은 빌드에 OMCS 관계 맞추기·전투 진입 문구·치트 화면 여백 | `rtc_fix_2026-12-05`(7개) |
| fin16 | 개인 기사단 장비 상점(OSO) | `oso_shop_2026-12-05`(4개) |
| fin17 | HUD 감싸기, 흰 힌트 | `rtc_hud_2026-12-05`(2개) |
| fin18 | 셋째 줄 줄이기, 막을 키 | `rtc_keys_2026-12-05`(3개) |
| fin19 | 게임 키, 기본 키 파일, ui.csv | `rtc_controls_2026-12-05`(6개 + `removed\`에 그때의 ini 2개) |
| probe_pca → fin20 | 조종 연산 시험판, 그 뒤 fin20(F1~F8을 막으려던 트리거, 효과 없음) | `rtc_probe_2026-12-05`, `rtc_probe_2026-12-05b` |
| fin21, fin22 | 대역(생성 오류), 대역 + 생성 트리거 조건 | `rtc_decoy_2026-12-05`, `rtc_decoy_2026-12-05b` |
| probe_decoy → fin20 | 일반 병종 대역 시험판, 그 뒤 fin20으로 되돌림 | `rtc_probe_decoy_2026-12-05`, `rtc_probe_decoy_2026-12-05b` |
| **fin23**(설치본) | 대역 끔(실험 스위치), 정지 덮기, 효과 없던 트리거 뺌 | `rtc_orderfix_2026-12-05`(fin20 때 5개) |

시험판 빌드(`probe_*`)의 생성 스크립트는 저장소에 넣지 않았다.

## 5. 대역 병사 실험 (2026-12-05, 결정 대기)

켤 때 몸 자리에 같은 병종·팀·체력의 AI 대역을 `spawn_agent`로 만들어 싸우게 하고, 끌 때 몸을 대역 자리로 옮기고 대역의 체력을 받은 뒤 대역을 지우는 방식이다. 대역이 쓰러지면 전장 지휘를 끄고 몸은 그 자리에서 기절한다. `rtc_patch.py`의 `DECOY`(환경 변수 `RTC_DECOY=1`)일 때만 넣는다. 기본 빌드에는 들어가지 않는다.

| 시험판 | 대역 | 게임에서 본 것 |
| --- | --- | --- |
| fin21 | `trp_player` | 켤 때 SCRIPT ERROR 4건 `Invalid Party ID: -1`. 만든 에이전트는 소속 부대가 없는데 원본 생성 트리거(`lead_charge` 18번, `castle_attack_walls_defenders_sally` 9번)가 부대를 조회했다 |
| fin22 | `trp_player` + 그 생성 트리거에 `!eq rtc_spawn 1` 조건, 건너뛴 슬롯 16은 플레이어 값을 옮김 | 오류 0건. 그러나 숫자 키 대형 고르기가 듣지 않았다('고른 대형: 없음'). 끌 때 대역을 `agent_fade_out`으로 지우자 전투 결과에 플레이어가 '1 사망'으로 잡히고 사망 카메라가 켜졌다. 대역이 살아 있는 채 Tab으로 퇴각하면 사상자는 없었다 |
| probe_decoy | 부대의 첫 일반 병종 | 대형 고르기·끄기 정상. 부대 안 영웅(동료)으로 만들면 지울 때 그 영웅이 '사망'으로 잡혀 부대 인원이 줄었다 |

결론: `trp_player`의 둘째 에이전트가 문제다. 남은 방식은 대역 전용 병종을 새로 더하기, 대역 없이 지금처럼 몸만 숨기기, 일반 병종으로 대역 만들기(장비·능력치가 플레이어와 다름) 가운데 사용자가 고른다. 실험판을 다시 빌드하려면 `RTC_DECOY=1`을 두고 체인을 돌린다.

## 6. 남은 일

1. 5절 대역 방식 결정과 그에 따른 구현.
2. 4-2절 게임 확인.
3. 미룬 기능: 명령 대기열(Shift), 깃발·경로 표시, 후방에서 지휘(전투 직전 메뉴), 병사 따라가기. 시간 조절은 사용자 결정으로 넣지 않는다.

## 출처

- 계획과 참고 모드: `docs/rtc/README.md`
- 생성기·시험: `tools/wbmerge/rtc_patch.py`, `tools/wbmerge/test_rtc.py`, `tools/wbmerge/chain.py`(`19_rtc`), `tools/build_complete.ps1`(`-NoRtc`)
- Warband 연산: `tools/wbmerge/third_party/wreck/header_operations.py`, `E:\SteamLibrary\steamapps\common\MountBlade Warband\WSE2 SDK\header_operations_addon.py`, `header_triggers_addon.py`(`gk_custom_1` = 75)
- 게임 관찰: `E:\SteamLibrary\steamapps\common\MountBlade Warband\rgl_log.txt`(시험할 때마다 덮임)
