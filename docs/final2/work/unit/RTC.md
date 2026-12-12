# RTC 검수 (G1b)

기준: 저장소 `docs/final2-review` 브랜치(2026-12-11), 기준 빌드 `build\final2\base`(`base18` 입력, `19_rtc` 출력, `module` 최종). 단위 시험 `test_rtc.py`를 `base18`로 한 번 돌렸고 `ok` 800줄, 실패 0건으로 기준 로그 `build\final2\base_log\rtc.log`와 같다(출력 `build\final2\g1b\scratch\RTC\test_rtc_run.log`). 아래에서 `rtc:` = `tools\wbmerge\rtc_patch.py`, `t:` = `tools\wbmerge\test_rtc.py`, `S\` = `build\final2\g1b\scratch\RTC\`.

## 1. 판정 요약

| 심각도 | 수 | ID |
| --- | --- | --- |
| 상 | 0 | — |
| 중 | 4 | RTC-C01, RTC-C02, RTC-C03, RTC-T01 |
| 하 | 15 | RTC-C04, RTC-C05, RTC-C06, RTC-C07, RTC-U01, RTC-T02, RTC-T03, RTC-T04, RTC-T05, RTC-T06, RTC-D01, RTC-D02, RTC-D03, RTC-D04, RTC-X01 |

가장 중요한 것 세 개:

1. **RTC-C01**: 쓰러진 뒤 자유 카메라를 끄는 갈래가 카메라 모드를 되돌리지 않는다. PoP 사망 카메라 트리거가 없는 템플릿 3곳(성 안 전투 2, 은신처)에서는 수동 카메라를 움직일 트리거가 없어 화면이 마지막 자리에 멈춘다.
2. **RTC-C03**: 전투 직전 메뉴에서 계획 I~III를 고르면(배치 여부와 무관) `trp_player` 슬롯 206이 전투 끝까지 0이 아니어서, 그 슬롯이 0일 때만 도는 `mst_lead_charge` 원본 트리거 24개(적 전술 4개, 쓰러졌을 때 돌격, PoP 대형 키)가 전투 내내 돌지 않는다. 이 메뉴는 19단계가 처음 이었다.
3. **RTC-C02**: 사망 카메라에 넘길 때 `deathcam_total_rotx`를 자유 카메라의 고개 각도에 맞추지 않아, 넘겨받은 PoP 사망 카메라를 좌우로 돌리면 화면이 기운다(흉내 계산으로 최대 35도).

## 2. 지적

| ID | 심각도 | 관점 | 원장 줄 | 문제 | 근거 `파일:줄` | 실패를 보이는 방법 | 고치는 안 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RTC-C01 | 중 | C1, C5, D | RTC-L16, RTC-L18, RTC-L38 | `rtc_cam_off`의 쓰러짐 갈래는 `deathcam_on 1`만 두고 `mission_cam_set_mode 0`을 부르지 않는다. PoP 사망 카메라 트리거(`eq deathcam_on 1`로 카메라를 옮기는 것)가 있는 템플릿은 6곳뿐이고, `mst_besiege_inner_battle_castle`·`mst_besiege_inner_battle_town_center`·`mst_bandit_lair`에는 없다. 그 3곳에서 쓰러진 뒤 끄면(F10 또는 대역이 쓰러져 자동으로) 카메라가 수동 모드로 남고 옮길 트리거가 없다. `docs\FEATURES.md:245`는 템플릿 구분 없이 'PoP 사망 카메라가 이어받는다'고 적는다 | `tools\wbmerge\rtc_patch.py:418-422`. 기준 빌드 해독 `S\dec_base18.txt:87-108`(성 안 2곳: `deathcam` 참조는 Tab 트리거 1건뿐), `:190-206`(은신처 0건), `S\dec3_module.txt`(최종 모듈에서 세 템플릿 `dc0` 0, 은신처 `dc참조` 0). `docs\FEATURES.md:245` | `py -I -X utf8 S\dec3.py tools\wbmerge build\final2\base\module` 출력에서 세 템플릿의 `dc참조`·`dc0`. 게임: 4절(RTC-G22). 시험은 `t:1594`가 `cam_mode == 1`을 기대값으로 단정해 못 잡는다 | 쓰러짐 갈래에서, 이 템플릿에 PoP 사망 카메라 트리거가 없으면 `mission_cam_set_mode 0`과 `deathcam_on rtc_dc`로 되돌린다. 템플릿별 유무는 빌드 때 정해 전역 변수 하나(시작 트리거에서 대입)로 넘기거나, 넘기는 대신 늘 모드를 되돌리고 PoP 시작 조건(`main_hero_fallen`, `deathcam_on 0`)에 맡긴다. 문서도 맞춘다 |
| RTC-C02 | 중 | C1, C5 | RTC-L16 | 사망 카메라에 넘길 때 Home 위치(`deathcam_death_pos_*`)만 두고 `deathcam_total_rotx`는 그대로 둔다. PoP 사망 카메라의 회전식은 `deathcam_total_rotx`만큼 고개를 되돌린 뒤 좌우로 돌리므로, 카메라의 실제 고개 각도(자유 카메라 `rtc_pitch`, 켤 때 -35도)와 다르면 좌우로 돌릴 때마다 화면이 기운다. 이미 쓰러진 뒤 켰다가 끄는 경우(`rtc_dc` 1)도 같다 | `tools\wbmerge\rtc_patch.py:419-421`, `:228`(`PITCH0 = -3500`). PoP 회전식 `S\dec_base18.txt:18`(`mst_lead_charge` 26번), 초기화 `:9`(23번: `deathcam_total_rotx 0`) | `py -I -X utf8 S\sim_deathcam.py tools\wbmerge` 출력: PoP가 스스로 시작하면 기울기 0, 넘겨받으면 좌우 15도씩 6번에 `[8.5, 16.7, 23.9, 29.8, 33.6, 35.0]`도, `total_rotx`를 맞추면 0. 엔진의 회전 연산을 시험의 `Pos`로 흉내 낸 값이라 게임 확인은 4절 | 넘길 때 `deathcam_total_rotx`를 `rtc_pitch`(고정 소수 100)를 PoP 단위(고정 소수 10000)로 바꿔 둔다. 시험에 PoP 회전식 뒤의 기울기 단정을 더한다 |
| RTC-C03 | 중 | C1, C5, X | RTC-L23, RTC-L40 | `mst_lead_charge` 1번 트리거(전투 시작 전)는 슬롯 206에 슬롯 202(고른 계획 번호)를 넣고, 슬롯 206을 쓰는 곳은 그것과 `ip_deploy_apply`(슬롯 202가 0보다 클 때 같은 값)뿐이다. 0으로 되돌리는 곳이 없다. `troop_slot_eq trp_player 206 0`을 조건에 둔 트리거가 24개(적 전술 38·41·69·71번, 쓰러지면 돌격 36번, PoP 대형 키들)라, 계획 I~III를 고른 전투는 끝까지 그 트리거들이 돌지 않는다. 19단계 전에는 이 메뉴로 가는 곳이 없었다(`rtc:363` 주석). 조건 자체는 19단계가 넣은 것이 아니고(입력 `base18`에 이미 있음), 의도인지는 문서에서 찾지 못했다. 배치 뒤 풀어 주는 `!is_between rtc_dep 1 3`이 통과해도 슬롯 206 조건에서 막힌다 | `S\d2_base18.txt:9`(1번 트리거), `:113`·`:119`·`:128`·`:143`~`:218`(조건 24줄), `S\dec_base18.txt:222-223`(`ip_deploy_apply`), `:228-229`(`ip_deploy_release`는 206을 쓰지 않음). 최종 모듈에서 쓰는 곳 2건: `grep -o "troop_set_slot trp_player 206 [^|]*" S\d2_module.txt S\dec_module.txt`. `tools\wbmerge\rtc_patch.py:363`, `:365-366`(`ENCOUNTER`) | 위 grep(쓰는 곳 2건, 둘 다 슬롯 202 값)과 `grep -c "troop_slot_eq trp_player 206 0" S\d2_module.txt` = 24. 게임: 4절(RTC-G07) | 사용자 결정이 필요하다. 안 1: 계획 적용이 끝나면(원본 2번 트리거가 슬롯 202를 0으로 둘 때, 배치를 끝낼 때) 슬롯 206도 0으로. 안 2: 의도라면 `docs\rtc`·`docs\FEATURES.md`에 '계획을 고른 전투는 적 전술·PoP 대형 키가 꺼진다'고 적는다. Immersive 쪽 단위와 함께 판정 |
| RTC-C04 | 하 | C1, U | RTC-L08, RTC-L25, RTC-L28 | 고른 대형이 없을 때 지면을 클릭·끌어도 `rtc_click`이 늘 성공 알림을 띄운다(`rtc_dep_place`가 돌려주는 옮긴 수 `reg0`을 보지 않는다). 일제 사격 키는 같은 경우 '고른 대형이 없습니다'를 띄운다 | `tools\wbmerge\rtc_patch.py:759-770`, 문구 `:320`·`:353`·`:357`, 견줄 것 `:345` | `py -I -X utf8 S\mut1.py tools\wbmerge build\final2\base\base18 click` 출력: 고른 대형 없음에서 알림 `moved`·`moved_dir`·`dep_moved`, 명령 `[]`, 옮긴 수 0 | 고른 대형 묶음이 0이면(또는 `reg0`이 0이면) `v_none` 같은 알림으로 바꾼다. 시험에 그 단정을 더한다 |
| RTC-C05 | 하 | C9, T, D, X | RTC-L35 | `RTC_DECOY=0`으로 만든 19단계 출력은 20단계가 받지 않는다(`trp_rtc_decoy`가 있고 병종 수가 정해진 값이어야 함). 그래서 이 환경 변수로는 전체 빌드가 끝나지 않는다. `HANDOFF.md:236`은 '병종 1개가 줄어 세이브 호환이 달라짐'만 적는다. 시험은 19단계만 `RTC_DECOY=0`으로 다시 돌린다 | `tools\wbmerge\dpl_patch.py:44-45`, `tools\wbmerge\rtc_patch.py:42`, `tools\wbmerge\test_rtc.py:1776-1778`, `HANDOFF.md:236` | 코드 읽기로 확인(체인 실행은 이 검수에서 금지라 돌리지 않았다). 고친 뒤 확인: `RTC_DECOY=0` 출력에 `dpl_patch.py`를 돌려 멈춤 문구 `19단계 출력이 아니다` | 문서에 '대역 없는 빌드는 19단계 실험용이고 20단계부터는 멈춘다'고 적거나, 20단계가 대역 없는 출력도 받게 한다(사용자 결정) |
| RTC-C06 | 하 | C1 | RTC-L14, RTC-L17 | 끌 때 대역을 지우는 연산은 대역이 그 순간 타고 있는 말만 지운다. 대역이 말에서 떨어지거나 내린 뒤 끄면 대역이 타던 말(플레이어 말의 복사)은 전장에 남고, 플레이어는 숨겨 둔 자기 말에 탄 채 돌아온다 | `tools\wbmerge\rtc_patch.py:434-438`(`decoy_gone`: `agent_get_horse :l3 rtc_dec`), `:497-498` | 코드 읽기. 게임: 4절 | 대역을 만들 때 말 에이전트 번호를 변수에 두고(남은 칸 3), 끌 때 그 말을 지운다. 대역의 말이 죽었으면 어떻게 할지는 사용자 결정 |
| RTC-C07 | 하 | C9, D | RTC-L13 | 체인이 설치본의 `module_controls_template.ini`를 입력에 덮으므로 19단계는 '자기가 전에 설치한 것'과 똑같을 때만 받는다. 견주는 판은 키 수(19·12·18)만 다르고 **지금** `CUSTOM`의 기본 키로 다시 만든 것이다. `CUSTOM` 앞 키의 기본 키를 하나라도 바꾸면 지금 설치본을 입력으로 받는 다음 빌드가 멈춘다. `ui.csv` 끝 줄도 같은 방식이다(이름을 바꾸면 `ui_custom_key_가 이미 있다`). `HANDOFF.md:235`는 손으로 바꾼 경우만 적는다 | `tools\wbmerge\rtc_patch.py:1201`, `:1210-1215`, `:1326-1329`, `HANDOFF.md:235` | `py -I -X utf8 S\mut2.py tools\wbmerge build\final2\base\base18` 출력: 그대로 → 빌드됨, 돌격 기본 키 V→C → `PortError 입력에 module_controls_template.ini가 이미 있다`. (`ui.csv` 쪽은 `base18`에 그 줄이 없어 같은 방법으로 보이지 못했다) | 기본 키·이름을 바꿀 때는 옛 표를 `OLD_KEYS`처럼 남겨 받아들이게 하거나, 그 제약을 `HANDOFF.md`와 `CUSTOM` 주석에 적는다 |
| RTC-U01 | 하 | U | RTC-L24, RTC-L27 | 배치 안내 줄과 `전투 시작` 버튼은 자유 카메라 화면 안에서만 만든다. 배치 중 F10으로 카메라를 끄면 병사는 계속 붙잡혀 있고 Enter는 듣지만, 화면에는 배치 중이라는 표시도 시작 방법도 없다 | `tools\wbmerge\rtc_patch.py:990-994`(화면 load 안), `:1161-1163`(카메라 밖 Enter) | 코드 읽기. 게임: 배치 중 F10 → 화면에 안내가 없는 것(4절) | 카메라 밖에서도 보이는 한 줄(알림 또는 작은 화면)을 두거나, 배치 중에는 F10 끄기를 막고 알린다(사용자 결정) |
| RTC-T01 | 중 | T, U | RTC-L41 | 시험 해석기는 `create_text_overlay`의 플래그 인자를 저장하지 않는다. 힌트 글자의 검은 외곽선(`TF_OUTLINE`, 규칙 R16)을 빼도 시험이 통과한다. 색은 힌트 네 줄(`t:1446`)과 표식(`t:730`)만 단정하고 배치 안내 줄 `rtc_dtx`의 색·외곽선 단정은 없다 | `tools\wbmerge\test_rtc.py:444`(오버레이 종류·글만 저장), `:1444-1446`, `tools\wbmerge\rtc_patch.py:963-965`, `:992-993` | `py -I -X utf8 S\mut1.py tools\wbmerge build\final2\base\base18 outline` 출력: `TF_OUTLINE`을 0으로 바꾼 생성기로 `끝 코드 0, ok 줄 800, FAIL 줄 []` | 해석기가 플래그를 저장하게 하고, 힌트 네 줄·표식·배치 안내 줄에 `TF_OUTLINE` 단정을 더한다 |
| RTC-T02 | 하 | T | RTC-L16, RTC-L38 | 동작 시험은 들판 템플릿의 트리거만 돌린다. 템플릿마다 다른 것(사망 카메라 트리거 유무, 처음에 `deathcam_on`을 0으로 두는지)을 보는 단정이 없고, 쓰러진 뒤 끄기 시험은 PoP 트리거 없이 `cam_mode == 1`만 본다 | `tools\wbmerge\test_rtc.py:1592-1595`, `:1347`·`:1372`(나머지 8곳은 구조만) | RTC-C01이 시험을 통과한다(기준 로그 실패 0건) | 템플릿별 사망 카메라 트리거 유무를 구조 시험으로 읽어, 없는 템플릿에서 끈 뒤 카메라 모드가 0인지 단정한다 |
| RTC-T03 | 하 | T, C2 | RTC-L11, RTC-L18, RTC-L31 | 해석기가 엔진과 다르게 흉내 내는 두 곳. ① `call_script`: 불린 스크립트가 맨 위 조건에서 실패해도 부른 쪽이 계속 간다(엔진은 부른 쪽도 실패). `rtc_volley_keys`·`rtc_volley_tick`·`rtc_line_watch`는 맨 위에 `ge <플레이어 에이전트> 0`이 있다. ② `agent_deliver_damage_to_agent`: 부르는 즉시 쓰러진 것으로 둔다. 대역이 쓰러진 프레임에 `main_hero_fallen`이 참인지에 따라 끄기 갈래가 갈리는데 시험은 한쪽만 본다 | `tools\wbmerge\test_rtc.py:310`, `:397`, `:627-635`. `tools\wbmerge\rtc_patch.py:612`·`:634`·`:731`, `:504`·`:418` | 코드 읽기(시험 실행으로는 드러나지 않는다) | ①은 해석기가 실패를 전파하게 하거나, 그 스크립트의 맨 위 조건을 `try_begin` 안으로 옮긴다. ②는 '같은 프레임에 아직 쓰러지지 않음' 갈래의 시험을 더한다 |
| RTC-T04 | 하 | T, X | RTC-L02, RTC-L09 | 시험 문구가 옛 기본 키 글자를 적는다(지금 기본 키는 ←·→·PgUp·V·B). 단정 내용은 맞고 문구만 다르다 | `tools\wbmerge\test_rtc.py:1475`·`1477`·`1483`·`1533`·`1535`, 지금 표 `tools\wbmerge\rtc_patch.py:139-153` | 시험 출력의 그 줄 문구를 `CUSTOM`과 견준다(`S\test_rtc_run.log`) | 문구를 지금 키로 고친다 |
| RTC-T05 | 하 | T | RTC-L37 | 생성기의 멈춤 조건(`raise PortError` 52곳) 가운데 시험이 실제로 일으켜 보지 않는 것이 있다. 확인한 것: '18단계(DFES) 출력이 아니다', 변수 끝이 `VAR_END`를 넘을 때(시험은 지금 수가 3000 이하인 것만 본다) | `tools\wbmerge\rtc_patch.py:1331-1332`, `:1340-1341`, `tools\wbmerge\test_rtc.py:1289`, `:1667-1757` | `grep -n "18단계\|겹친다" tools\wbmerge\test_rtc.py` → 머리말과 `t:1289`뿐 | 두 조건의 거부 시험을 더한다(18단계 표식 병종을 뺀 입력, `VARS`를 늘린 생성기) |
| RTC-T06 | 하 | T, U | RTC-L12, RTC-L30, RTC-L41 | 힌트 줄 폭 단정은 '글자 800에서 폭 760'이라는 한 번의 게임 측정값을 상수로 넣은 산술이고 넷째 줄(위)만 본다. 배치 안내 줄(글자 850, 같은 가운데 x)과 아래 둘째 줄(가장 긴 줄), 키를 긴 이름으로 바꿨을 때의 폭은 단정이 없다 | `tools\wbmerge\test_rtc.py:991-993`, `tools\wbmerge\rtc_patch.py:314-315`·`:334`·`:347`, `:992-993` | 어림 계산 `py -I -X utf8 S\width.py`(한글 18·빈칸 8·나머지 9 어림): 배치 안내 줄은 작은 지도가 있을 때 x 78~742 안으로 나오고, 아래 둘째 줄은 x 106~894로 나온다(어림이라 판정은 4절) | 글자 폭 어림 함수(`test_dfes.py:1483`의 것)를 써서 줄마다 문구 길이로 폭을 단정한다 |
| RTC-D01 | 하 | D | RTC-L12 | 조작 설정 키 수가 문서마다 다르다. 코드와 산출물은 19개(`ui_custom_key_1`~`19`) | 코드 `tools\wbmerge\rtc_patch.py:139-153`, 산출물 `build\final2\base\19_rtc\languages\ko\ui.csv:784-802`. 문서 `docs\FEATURES.md:243`(18줄), `docs\rtc\RTC_02_IMPLEMENTATION.md:42`(`gk_custom_1`~`18`, 18줄), `:82`(`ui_custom_key_1`~`18`, 받아들이는 옛 판 12키만), `:121`(이미 19개) | 위 줄을 나란히 읽는다 | 문서를 19개와 `OLD_KEYS = (12, 18)`에 맞춘다 |
| RTC-D02 | 하 | D, X | RTC-L37, RTC-L38 | 더한 것의 수가 문서와 머리말에 옛 값으로 남아 있다. 코드는 트리거 14개(`TRIGGERS`), 스크립트 29개(`NAMES`), 변수 197개 + 채움 84 | `tools\wbmerge\rtc_patch.py:376-382`·`:1136-1175`, 산출물 `build\final2\base\19_rtc\variables.txt`(2801행 `rtc_on` ~ 2997행 `rtc_bh`). 옛 값: `docs\rtc\RTC_02_IMPLEMENTATION.md:158`(변수 212 = 84 + 128), `:159`(스크립트 21), `:164`(트리거 11), `HANDOFF.md:92`(트리거 7), `tools\wbmerge\README.md:50`(트리거 7·스크립트 21, 'fin30 기준'), `tools\wbmerge\rtc_patch.py:8`(트리거 10), `tools\wbmerge\test_rtc.py:3`(트리거 5) | 위 줄을 나란히 읽는다 | 수를 지금 값으로 고치거나, 수를 적지 않고 코드의 목록 이름만 가리킨다 |
| RTC-D03 | 하 | D | RTC-L01 | 문서가 없는 이름 `rtc_patch.ARM_MS`(0.3초)를 가리킨다. 코드는 `ARM_FRAMES = 3`(프레임 수) | `tools\wbmerge\rtc_patch.py:236`·`:1067`, `games\mount-blade-warband.md:144`, `docs\TROUBLESHOOTING.md:166` | `grep -n "ARM_MS" tools\wbmerge\rtc_patch.py` → 0건 | 두 문서를 '켠 뒤 3프레임(`ARM_FRAMES`)'으로 고친다 |
| RTC-D04 | 하 | D, C3 | RTC-L36 | 변수 남은 칸이 문서마다 다르다. 산출물로는 3(끝 변수 2996번, 외교 3000번부터) | 산출물 `build\final2\base\19_rtc\variables.txt` 2997행이 끝. `HANDOFF.md:219`(남은 칸은 4), `tools\wbmerge\README.md:50`(2996번까지, 남은 칸 4). 맞는 곳: `docs\rtc\RTC_02_IMPLEMENTATION.md:140`·`:295`, `docs\TROUBLESHOOTING.md:46`(3) | `wc -l build\final2\base\19_rtc\variables.txt` = 2997 | 두 곳을 3으로 고친다 |
| RTC-X01 | 하 | C9 | RTC-L37 | `main()`의 `--update-layout`은 받기만 하고 하는 일이 없는 인자다(도움말에 그렇게 적혀 있음) | `tools\wbmerge\rtc_patch.py:1600` | 코드 읽기 | `build_complete.ps1`이 이 인자를 19단계에 넘기는지 본 뒤(이 검수에서는 `tools\build_complete.ps1:281-286`만 읽었다) 쓰지 않으면 지운다 |

## 3. 원장 줄 대조

'코드를 끝까지 읽었는가'는 `rtc_patch.py` 1~1612행 전체를 읽은 것을 뜻한다. 시험 칸은 원장의 `t:` 줄을 `test_rtc.py` 전체(1~1786행)에서 읽어 판정했다.

| 원장 줄 | 코드를 끝까지 읽었는가 | 시험이 이 줄을 단정하는가 | 지적 ID |
| --- | --- | --- | --- |
| RTC-L01 | 예 | 예 | RTC-D03 |
| RTC-L02 | 예 | 예(문구만 옛 키) | RTC-T04 |
| RTC-L03 | 예 | 예 | — |
| RTC-L04 | 예 | 예 | — |
| RTC-L05 | 예 | 예 | — |
| RTC-L06 | 예 | 예 | — |
| RTC-L07 | 예 | 예 | — |
| RTC-L08 | 예 | 일부: 고른 대형이 없을 때의 알림이 빠짐 | RTC-C04 |
| RTC-L09 | 예 | 예(문구만 옛 키) | RTC-T04 |
| RTC-L10 | 예 | 일부: 표식 글자의 외곽선이 빠짐(색은 단정) | RTC-T01 |
| RTC-L11 | 예 | 일부: 플레이어 에이전트가 없을 때 맨 위 조건 실패가 부른 쪽에 미치는 것이 빠짐 | RTC-T03 |
| RTC-L12 | 예 | 일부: 키 이름이 길 때 힌트 줄 폭이 빠짐 | RTC-D01, RTC-T06 |
| RTC-L13 | 예 | 일부: 키 수만 다른 옛 판(12·18)만 봄. 기본 키·이름이 바뀐 판이 빠짐 | RTC-C07 |
| RTC-L14 | 예 | 예 | RTC-C06 |
| RTC-L15 | 예 | 예 | — |
| RTC-L16 | 예 | 일부: 들판 템플릿에서 모드 1과 Home 위치만. 템플릿별 차이와 넘긴 뒤 PoP 회전이 빠짐 | RTC-C01, RTC-C02, RTC-T02 |
| RTC-L17 | 예 | 일부: 말에서 내린 대역의 말이 빠짐 | RTC-C06 |
| RTC-L18 | 예 | 일부: 피해를 준 그 프레임에 쓰러진 것으로 가정 | RTC-C01, RTC-T03 |
| RTC-L19 | 예 | 예 | — |
| RTC-L20 | 예 | 일부: 구조 시험(둘째 순회에 건너뛰기 줄이 있는지)만 | — |
| RTC-L21 | 예 | 일부: 구조 시험만. 여러 번 켜고 끈 뒤의 합산은 엔진 판정(4절) | — |
| RTC-L22 | 예 | 예 | — |
| RTC-L23 | 예 | 예 | RTC-C03 |
| RTC-L24 | 예 | 일부: 배치 중 카메라를 끈 화면 상태가 빠짐 | RTC-U01 |
| RTC-L25 | 예 | 일부: 고른 대형이 없을 때의 알림이 빠짐 | RTC-C04 |
| RTC-L26 | 예 | 예(파일 없음·키 없음·범위 밖 값 묶기. 코드는 10~1000이고 문서도 10~1000이다) | — |
| RTC-L27 | 예 | 예 | RTC-U01 |
| RTC-L28 | 예 | 일부: 고른 대형이 없을 때의 알림이 빠짐 | RTC-C04 |
| RTC-L29 | 예 | 예 | — |
| RTC-L30 | 예 | 일부: 줄 폭은 상수 산술 | RTC-T06 |
| RTC-L31 | 예 | 일부: 슬롯 없는 증원 병사, 맨 위 조건 실패가 빠짐 | RTC-T03 |
| RTC-L32 | 예 | 예 | — |
| RTC-L33 | 예 | 일부: 번호와 조건 두 줄의 구조 시험만. 규율 세력 갈래의 동작과 배치 뒤 다시 도는 것이 빠짐. 출격 55·57번은 생성기 함수를 같이 써서 본다(독립 단정 아님). 배치는 지금 `mst_lead_charge`로만 들어가므로 출격 쪽 조건은 닿지 않는 길이다(`rtc:365-366`) | RTC-C03 |
| RTC-L34 | 예 | 예(모드 옵션 버튼은 x 140, 병사 AI 버튼 290으로 간격 150: `S\d2_module.txt`의 `prsnt_mod_options`) | — |
| RTC-L35 | 예 | 일부: 19단계만. 20단계가 받지 않는 것이 빠짐 | RTC-C05 |
| RTC-L36 | 예 | 예(번호와 끝. 세이브는 게임) | RTC-D04 |
| RTC-L37 | 예 | 일부: 멈춤 조건 가운데 '18단계 출력이 아니다'·`VAR_END` 초과가 빠짐 | RTC-T05, RTC-D02, RTC-X01 |
| RTC-L38 | 예 | 일부: 8곳은 구조만, 동작은 들판만 | RTC-C01, RTC-T02, RTC-D02 |
| RTC-L39 | 예 | 아니오 | — |
| RTC-L40 | 예 | 일부: 슬롯 202·230대의 흐름만. 슬롯 206이 남는 것이 빠짐 | RTC-C03 |
| RTC-L41 | 예 | 일부: 힌트 네 줄과 표식의 색만. 외곽선과 배치 안내 줄이 빠짐 | RTC-T01, RTC-T06 |

다른 단위와 맞물리는 곳의 RTC 쪽 계약(관점 X, 지적 아님):

| 맞물리는 곳 | RTC 쪽 계약 | 근거 |
| --- | --- | --- |
| SAI의 `!eq rtc_dep 2` 조건 | `rtc_dep`은 배치에 들어갈 때 2, 끝낼 때 3이 되고, 전투 템플릿 9곳의 시작 트리거가 매 전투 첫 프레임에 0으로 둔다. 배치 중 Tab으로 나가면 2로 남지만 `rtc_dep`을 읽는 템플릿은 그 9곳뿐이고(SAI의 `TARGETS`도 같은 9곳) 시작 트리거가 SAI 트리거보다 앞 번호다. 첫 3프레임(`rtc_dep` 1)에는 SAI가 돈다 | `S\dec3_module.txt`, `S\d2_module.txt:262-264`·`:308-323`, `tools\wbmerge\sai_patch.py:49-51` |
| DPL의 대역 병종 제외 | `trp_rtc_decoy`는 19단계에서 병종 목록 끝(3,243번째), 영웅 플래그(16)다. `RTC_DECOY=0`이면 없다(RTC-C05) | `build\final2\base\19_rtc\troops.txt:22697`, `tools\wbmerge\dpl_patch.py:44` |
| `prsnt_mod_options` | 버튼 `rtc_ui_open`을 (140, 680)에 더하고 이벤트에서 `prsnt_rtc_settings`를 연다. 다른 줄은 건드리지 않는다 | `tools\wbmerge\rtc_patch.py:119`, `S\d2_module.txt`의 `prsnt_mod_options` |
| 처치 수·사상자·SAI 사기 | 대역 병종을 읽는 다른 스크립트는 `count_mission_casualties_from_agents`·`print_kill_count_to_s0`·`pf_print_kill_count_to_s0_new`·`sai_morale_tick` 넷이다 | `S\dec3_module.txt` |

## 4. 게임에서 봐야 판정되는 것

| 원장 줄 | 볼 것 | 까닭 | 이미 있는 시나리오 번호 또는 '새로 필요' |
| --- | --- | --- | --- |
| RTC-L16, RTC-L38 | 성 안 전투·은신처에서 자유 카메라를 켠 채 쓰러지거나, 쓰러진 뒤 켰다가 끈 뒤 화면이 멈추는지, 다시 F10으로 켤 수 있는지 | RTC-C01. 수동 카메라가 남는 것은 코드로 확정이나 화면이 어떻게 보이는지는 엔진 | RTC-G22 |
| RTC-L16 | 들판 전투에서 쓰러진 뒤 자유 카메라를 켰다가 끄고 마우스로 좌우를 돌릴 때 화면이 기우는지 | RTC-C02. 흉내 계산이 엔진의 회전 연산과 같은지 | RTC-G16 |
| RTC-L18 | 대역이 쓰러진 프레임: 몸이 실제로 기절하는지(피해 1000이 갑옷·다른 모드의 피격 트리거에 줄어드는지), 그 프레임에 `main_hero_fallen`이 참인지(끄기 갈래가 갈린다), 처치 알림·처치 수에 '자기가 자기를' 잡은 것으로 남는지 | `agent_deliver_damage_to_agent`의 엔진 동작. 게임 확인 기록이 없다(G1a 후보 7) | RTC-G17 |
| RTC-L23, RTC-L40 | 계획 I을 고른 들판 전투에서 적이 전술(대형·기다림)을 쓰는지, PoP 대형 키(J·K·L 등)가 듣는지, 쓰러진 뒤 병사가 돌격하는지를 '그냥 돌격' 전투와 견준다 | RTC-C03. 트리거가 돌지 않는 것은 확정이나 체감 차이와 의도 여부 | RTC-G07 |
| RTC-L21 | 한 전투에서 F10을 여러 번 켜고 끈 뒤 결과 화면의 플레이어 처치 수가 대역들의 처치를 모두 더한 값인지 | `agent_fade_out`으로 지운 옛 대역을 `try_for_agents`가 도는지 | RTC-G19 |
| RTC-L17 | 대역이 싸워 얻은 경험치가 플레이어에게 가는지(대역은 영웅 병종이다) | 엔진이 처치 경험치를 에이전트의 병종에 준다면 플레이어가 잃는다. 문서에 적힌 것은 처치 수 합산뿐 | 새로 필요 |
| RTC-L14, RTC-L17 | 대역이 말에서 떨어진 뒤 끄면 말이 남는지, 대역의 말이 죽은 뒤 끄면 플레이어가 말을 탄 채 돌아오는지 | RTC-C06 | RTC-G18에 더하거나 새로 필요 |
| RTC-L27, RTC-L31 | 배치를 끝낼 때 줄 자리를 `agent_get_scripted_destination`으로 읽는데, 그 순간 지정 목적지가 없는 병사(막 합류·다른 트리거가 지움)가 지도 원점으로 걸어가지 않는지 | 지정 목적지가 없을 때 이 연산이 주는 값은 엔진 | 새로 필요(원장 5절 '붙잡은 줄에 증원 합류'와 함께) |
| RTC-L31 | 붙잡은 대형에 증원 병사(슬롯 1210 없음)가 합류할 때 제자리 정지 명령으로 생성 자리에 서 있는지 | 원장 3절의 열린 항목 그대로 | 새로 필요(원장 5절) |
| RTC-L12, RTC-L41 | 아래 둘째 힌트 줄(가장 긴 줄)의 오른쪽 끝이 화면 오른쪽 아래 요소와 겹치지 않는지, 키를 긴 이름으로 바꿨을 때, 배치 안내 줄이 작은 지도와 겹치지 않는지. 밤·실내에서 배치 안내 줄(초록)이 읽히는지 | RTC-T06. 글자 폭은 어림뿐 | RTC-G34, RTC-G15 |
| RTC-L24 | 배치 중 F10으로 카메라를 끈 화면 | RTC-U01 | RTC-G31에 더한다 |
| RTC-L39 | F10을 끌 때 처치 수·병력 비율 HUD의 아군 수가 대역 몫으로 줄어드는지(알려진 동작 ①과 같은 원인인지) | 원본 전투 트리거의 집계 | RTC-G24 |

## 5. G1a 결함 후보의 판정

| 후보 | 판정(확정 → 지적 ID / 아님) | 근거 |
| --- | --- | --- |
| 1. 조작 설정 키 수 문서 불일치(18·19) | 확정 → RTC-D01 | `rtc:139-153` 19개, `docs\FEATURES.md:243`, `RTC_02:42`·`82`·`121` |
| 2. RTC_02 3-4절과 머리말의 옛 수치 | 확정 → RTC-D02 | `rtc:376-382`·`1136-1175`, `RTC_02:158`·`159`·`164`, `HANDOFF.md:92`, `rtc:8`, `t:3` |
| 3. `ARM_MS`(0.3초)와 `ARM_FRAMES = 3` | 확정 → RTC-D03 | `rtc:236`, `games\mount-blade-warband.md:144`, `docs\TROUBLESHOOTING.md:166` |
| 4. 변수 남은 칸 3·4 | 확정 → RTC-D04 | 산출물 끝 2996번. `HANDOFF.md:219`와 `tools\wbmerge\README.md:50`이 4. (`RTC_02` 6절은 지금 3으로 적혀 있다: `:295`) |
| 5. `RTC_DECOY=0` 빌드는 20단계가 멈춤 | 확정 → RTC-C05 | `tools\wbmerge\dpl_patch.py:44-45`. 실제 실행은 하지 않았다 |
| 6. 쓰러진 뒤 끄기가 카메라 모드를 되돌리지 않음 | 확정 → RTC-C01(사망 카메라 트리거가 없는 3곳), 넘겨받는 6곳은 RTC-C02 | `rtc:418-422`, `S\dec_base18.txt:87-108`·`190-206`, `S\dec3_module.txt` |
| 7. 대역이 쓰러진 장면의 게임 확인 기록 없음 | 아님(결함이 아니라 확인 공백). 4절에 올림 | 코드 `rtc:504`·`1151`, 시험 `t:627-635`는 즉시 쓰러짐 가정(RTC-T03) |
| 8. 시험 문구의 옛 기본 키 글자 | 확정 → RTC-T04 | `t:1475`·`1477`·`1483`·`1533`·`1535` |
| 9. 전투 직전 메뉴에 되돌아가는 선택지 없음 | 아님 | 이 메뉴에 올 때는 원본 선택지의 연산(전투 상태 두기, 장면 정하기 등)이 이미 돈 뒤다(`S\d2_module.txt:360`). 원본도 그 선택지를 누르면 바로 전투로 간다. 되돌리기를 넣으려면 그 연산을 되돌려야 하므로 새 기능 결정에 가깝다 |

## 6. 확인하지 못한 것

- 20단계를 `RTC_DECOY=0` 출력으로 실제 돌려 보지 않았다(체인·다른 단위 실행 금지). RTC-C05는 `dpl_patch.py:44-45`를 읽은 것이 근거다.
- 엔진 의미에 달린 것은 모두 확인 불가로 4절에 올렸다: `agent_deliver_damage_to_agent` 뒤 같은 프레임의 `main_hero_fallen`, 지운 에이전트를 `try_for_agents`가 도는지, 지정 목적지가 없을 때 `agent_get_scripted_destination`의 값, 영웅 병종 대역의 경험치, 땅속 50 m에 둔 몸을 엔진이 그대로 두는지.
- RTC-C02의 기울기는 시험의 `Pos` 회전을 쓴 계산이다. 엔진 연산과 같은 순서라는 가정이 들어 있다.
- RTC-C03의 슬롯 206 조건을 어느 단계가 넣었는지, 의도인지는 찾지 못했다(`docs\rtc`와 원장·시나리오에서 슬롯 206을 다룬 줄이 없다). 이 조건이 다른 전투 템플릿에도 있는지는 보지 않았다(`mst_lead_charge`만 셈).
- RTC-C07의 `ui.csv` 쪽은 `base18`의 `ui.csv`에 `ui_custom_key_` 줄이 없어 실행으로 보이지 못했다(코드 읽기만).
- 문서는 전장 지휘 줄을 검색해 대조했다. `docs\rtc\README.md`(231행)와 `docs\rtc\RTC_02_IMPLEMENTATION.md`(303행)를 처음부터 끝까지 읽지는 않았고, `docs\TROUBLESHOOTING.md` 9-8절과 `HANDOFF.md`의 전장 지휘 줄도 G1a 후보가 가리킨 줄 위주로만 봤다. `SCREENS.md` RTC(25~53행)와 설정 화면의 글자 폭·겹침은 좌표 상수만 읽었고 화면별 대조는 하지 않았다.
- 3절의 '예' 판정 가운데 이번에 다시 실행·변이로 확인한 것은 RTC-L08·L25·L28(클릭 알림), RTC-L13(다시 빌드), RTC-L41(외곽선)뿐이고, 나머지는 시험 코드를 읽은 판정이다.
- 힌트 줄 폭(`S\width.py`)은 `test_dfes.py:1483`의 어림 계수를 쓴 값이다.
- `rtcconfig.json`의 0 값·없는 키는 코드(`rtc:903-905`)와 시험(`t:1397`~`1409`)으로만 봤다. 실제 파일을 고쳐 게임에서 읽는 것은 보지 않았다(시나리오 RTC-G30).
