# 조사에서 확인하지 못한 것과 결함 후보 (G1a)

Dec 11, 2026 · @claude

단위 조사(읽기 전용)가 확인하지 못한 것과, 조사하다가 결함으로 보인 것을 단위별로 적은 목록이다. 판정한 것이 아니다. G1b에서 줄마다 코드와 맞대 `FINDINGS.md`의 지적(인용·기각)으로 옮긴다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 대상은 커밋 `d04a656`(빌드 `fin7`, 2026-12-05) 뒤 `develop`까지의 변경, 설치본은 `er2`, 기준일 2026-12-11.

## 1. 단위별 목록

### RTC

- 게임에서 본 것은 없다(이번 조사는 읽기만). 1절의 게임 확인 상태는 문서에 적힌 것을 옮긴 것이다.
- 규율 세력이 어떤 세력인지(`g_disciplined_faction`을 1로 두는 원본 스크립트)를 찾지 않았다.
- `p23`·`fin2a`·`fin2n`이 어느 빌드로 저장됐는지, `p23`에서 전술(계획 수)이 얼마인지 확인하지 않았다.
- 사용자가 조작 설정에서 바꾼 전장 지휘 키가 어느 파일에 적히는지 확인하지 않았다(엔진 쪽).
- `pf_g_mini_map`의 기본값과 그 옵션을 끄는 화면의 정확한 줄을 확인하지 않았다.
- 계획 수(슬롯 203)를 정하는 `ip_deploy_tiers`의 조건(전술 값)을 읽지 않았다.
- 21단계 야영 메뉴 정리 뒤 `[펜도르의 예언] 모드 설정`으로 가는 길이 바뀌었는지 확인하지 않았다(`docs\FEATURES.md:30`의 길만 봄).
- NFR(23단계)의 전투 지위 점수가 대역의 처치·사상자 집계 고침에 기대는지 읽지 않았다.
- 2-1절 아래에 적은 13개 문서 커밋이 인계 문서의 전장 지휘 서술을 바꿨는지 커밋마다 확인하지 않았다.
- `test_rtc.py`는 `check` 문구와 일부 구간(1~60, 656~667, 1187~1226, 1281~1384, 1759~1786행)만 읽었다. 5-2절의 '없음'은 문구로 확인되는 시험이 없다는 뜻이다.
- TS 365행의 사다리 공성 `여기서 대기!`가 전장 지휘에서 나온 것인지는 문서에도 미해결로 적혀 있고, 이번에도 코드로 가려내지 못했다.

결함 후보(고치지 않음, 사실만):

1. 조작 설정 키 수가 문서와 다르다: 코드 `CUSTOM` 19개(`rtc:139-153`), 산출물 `ko\ui.csv` 19줄(784~802행)인데 `docs\FEATURES.md:243`은 18줄, RTC_02 3-1절·3-4절은 `gk_custom_1~18`·18줄로 적는다(3-6절은 '이미 19개').
2. RTC_02 3-4절의 수치가 옛 판이다: 스크립트 21개(코드 `NAMES` 29개, 산출물 `rtc_` 스크립트 29개), 트리거 11개(코드 `TRIGGERS` 14개), 변수 212개(산출물 `rtc_` 변수 281줄 = 채움 84 + 197). `rtc_patch.py` 머리말 8행 '트리거 10개', `HANDOFF.md:92` '트리거 끝에 7개', `test_rtc.py:3` '트리거 5개'도 지금 수와 다르다.
3. `games\mount-blade-warband.md:144`와 TS 166행은 `rtc_patch.ARM_MS`(앞 문서는 0.3초도)라고 적지만 코드는 `ARM_FRAMES = 3`(프레임 수, `rtc:236`)이다.
4. 변수 남은 칸: `HANDOFF.md:219`는 4, RTC_02 6절 6·TS 46행은 3. 산출물로는 `rtc_bh`가 2996번이라 3000 앞에 3칸이 남는다.
5. `RTC_DECOY=0` 빌드는 20단계가 입력에 `trp_rtc_decoy`를 요구해(`tools\wbmerge\dpl_patch.py:44`) 체인이 멈출 것으로 읽힌다. `HANDOFF.md:236`은 세이브 호환만 적는다. 실행해 보지는 않았다.
6. 쓰러진 뒤 끄기는 `deathcam_on`을 1로 두기만 하고 카메라 모드를 되돌리지 않는데(`rtc:418-421`), 산출물 `build\er2\module\mission_templates.txt`에서 `mst_bandit_lair`에는 `deathcam_on` 참조가 0건, 성 안 전투 2곳에는 1건씩뿐이고 시작 때 0으로 두는 대입은 들판·마을 2·공성 3의 6곳에만 있다. 은신처·성 안 전투에서 쓰러진 뒤 끄면 시점이 수동 상태로 남을 수 있는 것으로 읽힌다. 게임 확인 기록은 없다(RTC_02 4-2절 미확인 두 항목이 겹치는 곳).
7. 대역이 쓰러진 장면(RTC-L18)의 게임 확인 기록이 4-1절에도 4-2절의 미확인 목록에도 없다.
8. `test_rtc.py`의 일부 시험 문구가 옛 기본 키 글자를 쓴다(`t:1475` 'F', `t:1477` 'R', `t:1483` 'Q', `t:1533` 'G', `t:1535` 'X'). 지금 기본 키는 PgDn·PgUp·←·V·B다(`rtc:139-153`).
9. 전투 직전 메뉴에는 되돌아가는 선택지가 없다(산출물 선택지 9개). 원본도 공격을 고르면 바로 전투였으므로 동작이 줄어든 것은 아니나, 배치 질문에서 조우 메뉴로 돌아갈 길은 없다.

### DPL·CMP

- 지시문의 `옛 세이브의 세력 이름 맞춤`은 DPL·CMP 코드와 모드 문서에서 찾지 못했다(DPL-L32). `dpl_*.py`·`camp_menu.py`에 `faction_set_name`이 없고, 문서의 같은 표현은 모두 OSO 개인 기사단(A142·A143)이다. 이 단위에 따로 뜻한 것이 있으면 `NEEDS_CONTEXT`다.
- 원본 스크립트의 속(읽지 않음): `randomly_start_war_peace_new`가 휴전 칸을 매일 줄이는지와 칸이 1 이상이면 전쟁을 걸지 않는지(문서 `README.md` 3절의 서술만 봄), `diplomacy_start_war_between_kingdoms`가 조약 칸을 비우고 명예를 깎는지(외교 화면의 선전포고는 칸을 비우지 않고 이 스크립트만 부른다), `give_center_to_faction`·`create_kingdom_hero_party`·`exchange_prisoners_between_factions`의 동작.
- 엔진 동작: `dialog_box`가 그려질 때 s100이 남아 있는지(`fin35`에서 한 곳만 확인됨), 질문 메뉴가 화면을 닫은 뒤 머리 연산을 다시 도는지, `troop_set_name`이 세이브에 남는지, 옛 세이브에 병종 141개가 늘 때의 슬롯 초깃값.
- 옮긴 원본 선택지 7개(이름·깃발·복장)의 조건 블록 내용과 조건별 줄 수는 읽지 않았다(원본 레코드). 모드 기능 11개가 한 화면에 다 드는지는 문서에 23단계 뒤의 확인 기록이 없다.
- 도시 메뉴(선택지 32개)에서 기부 선택지가 실제로 보이는 자리, 영주 대화에서 선물 2줄이 더해진 뒤 선택지가 넘치지 않는지는 게임 기록이 없다.
- 외교 화면을 21단계 뒤 경로(모드 기능 아래)로 열었다는 게임 기록은 찾지 못했다(`fin35`·`fin36` 확인 기록에 경로가 적혀 있지 않음).
- `dfes_again`의 예상 차이 22건이 지금 빌드에서도 22건인지는 시험을 돌리지 않아 확인하지 않았다.
- OMCS 관계 맞추기와 P4 관계 −30이 같은 세력 쌍을 서로 덮는지는 `omcs_banner.py`를 두 줄만 읽어 판단하지 못했다.
- T2 `fin2a`·T3 `fin2n`의 실제 상태(돈, 관계, 영주 수)는 보지 않았다. 5-1절의 선행 조건은 `p23`에 대한 문서 기록(`DPL_02_LOG.md` 5절)에서 가져왔다.

결함 후보(고치지 않음, 한 줄씩):

- 강화 조건 화면의 `이전` 버튼이 `다음`과 같은 방향으로 돈다: 요소 5·6과 7·8이 모두 같은 `cycle`(다음 거점)을 부른다(`dpl_ui.py:222-223`, `185-188`).
- P4의 관계 −30 맞춤에 DFES 켜짐 조건이 없어, DFES가 꺼진(기본) 세이브에서도 설치 다음 날부터 바클레이·멜리틴과 다른 중립 세력 12개의 관계가 바뀐다(`dpl_treaty.py:87-89`, `104`). 설계 문서에는 DFES 꺼짐일 때의 동작이 적혀 있지 않다.
- 외교 화면의 선전포고는 조약 칸을 비우지 않고 원본 전쟁 스크립트만 부른다. AI 쪽 `war()`는 칸을 먼저 비운다(`dpl_ui.py:178`, `dpl_treaty.py:44-46`). 원본이 비우지 않으면 전쟁 중에도 칸이 남아 강화 뒤 조약 상태가 되살아날 수 있다(확인 불가).
- 사절이 돌아왔을 때 플레이어가 국왕이 아니거나 상대 나라가 사라졌으면 알림 없이 사절만 지워진다(`dpl_treaty.py:131-133`).
- 영주·귀부인 선물 대화 줄에 조건이 없어 전쟁 상대 영주 등 모든 `lord_talk`·`lady_talk`에 나온다(`dpl_patch.py:214`). 기부 선택지는 관계 0 이상 조건이 있다.
- 영주 전령 화면은 24명까지만 그리고 넘김이 없다(`dpl_ui.py:236`).
- `AI 조약 제안` 메뉴의 `받아들인다`는 그 사이 상태 변화(전쟁, 규칙 금지)를 다시 보지 않고 조약을 맺는다(`dpl_patch.py:197`).
- 예비 영주의 부대 자리는 `그 나라 거점 가운데 번호가 가장 낮은 도시·성`인데 주석은 `가장 큰 거점`, 문서는 `수도 근처`다(`dpl_dfes.py:153-155`, `README.md` 4-3절).
- 문서 어긋남: `docs/dpl/README.md` 68행의 여는 곳이 21단계 전 경로(`야영 → 행동 → 외교`)다. `DPL_02_LOG.md` 3절 4항은 외교 화면 `줄 13개`인데 시험은 12개를 단정한다(`test_dpl.py:847`). `DPL_02_LOG.md` 1절의 채움 칸 수(72)는 지금 빌드(3개)와 다르다(작성 시점 값).
- 쓰이지 않는 상수: `dpl_data.CRUSADE_AT`(30, `세력별 30 + k`)은 어디서도 쓰지 않는데, 쓰게 되면 화면 슬롯 31·32(`GIFT_OK`·`DONE`)와 겹친다(`dpl_data.py:49`, `dpl_ui.py:17-18`).
- 시험이 보지 않는 곳(5-2절의 '없음'): 제안 메뉴의 두 선택지, 대화 흐름, 기부 선택지 조건, 공물 끝값, 확인 창 취소·Esc, 임명 뒤 다시 불러오기의 이름, DFES 현황 버튼 누름, 19단계 변수 초과 거부.

### SAI

- 게임을 띄우지 않았으므로 1절의 '문서에 적힌 게임 확인 상태'는 문서 기록을 옮긴 것이고 직접 본 것이 아니다.
- `여기서 대기!` 출처 후보(읽은 사실만): `build\er2\module\mission_templates.txt`의 `mst_castle_attack_walls_ladder` 20번 트리거(한 번 트리거)와 `mst_castle_attack_walls_belfry` 20번 트리거가, 플레이어 팀이 공격측일 때 `set_show_messages 0`과 `1` 사이에서 플레이어 팀 전체(대형 9)에 명령 0(고수)을, 궁병(대형 1)에 명령 8(산개)을 준다. 같은 트리거가 `build\er2\base21`(22단계 전)과 체인 입력 `build\txt`에도 그대로 있으므로 병사 AI·전장 지휘가 넣은 것이 아니다. 같은 템플릿 32번 트리거는 플레이어가 쓰러지면 전체에 돌격(2)을 준다. 연산 번호는 `tools/wbmerge/third_party/wreck/header_operations.py`의 `team_give_order` 1790, `set_show_messages` 1107로 읽었다. SAI-S06이 본 '모든 대형의 `여기서 대기!`'가 이 트리거인지는 게임에서 확인하지 못했다(시나리오 SAI-G10·SAI-G11).
- 전장 지휘 쪽 후보: 정지 덮기는 고수(0)가 아니라 제자리 정지(11)를 주고(`rtc_patch.py:955`), 고수(0)를 주는 것은 지면 클릭·끌기·배치다(`rtc_patch.py:718`, FEATURES 15절 249행). SAI-S06의 공성에서 자유 카메라나 클릭이 있었는지는 기록에 없다.
- 공성탑 장면인 성·도시의 이름, 치트로 포위를 여는 정확한 조작(문서에 없음).
- 야영 메뉴에서 모드 옵션 화면을 여는 선택지의 레코드 이름은 확인하지 않았다(문구는 FEATURES 293행에서 옮김).
- 주기 0.3~3초 트리거가 전투 첫 프레임들(배치 진입 전 `rtc_dep` 1의 3프레임)에 실제로 도는지(엔진의 주기 트리거 첫 실행 시점).
- 플레이어가 쓰러진 뒤 `get_player_agent_no`가 돌려주는 값과 그때의 `sai_pteam`.
- ① 잠금과 pandol `창기병·방패 AI`의 무기 바꾸기가 한 병사에 겹칠 때의 동작(문서·시험에 없음).
- 원본 PoP 적 전술(5초·1초마다 명령)과 ⑤·⑦의 팀 명령이 같은 적 대형에서 번갈아 걸릴 때의 동작(문서·시험에 없음).
- 안내 줄(한 줄, 글자 크기 850, x 66)과 오른쪽 열 기능 이름이 화면 너비 안에 드는지는 시험이 보지 않는다(SAI-S06 3절의 `sai3` 확인은 '줄 간격'과 '가려지지 않음'까지 적혀 있다).
- 성능 측정값(프레임·연산 수)은 어느 문서에도 없다.
- `TROUBLESHOOTING.md` '풀리지 않은 것' 표에 병사 AI 행이 없는 것이 뜻한 것인지 빠진 것인지.

결함 후보(고치지 않음, 확인 필요):

1. 병사 AI 주기 트리거의 배치 조건은 `!eq rtc_dep 2` 하나다(`sai_patch.py:456`). 19단계가 원본 전술 트리거에 붙인 조건은 첫 프레임의 `rtc_dreq 2`와 `rtc_dep` 1·2를 모두 막는다(`rtc_patch.py:258`). 배치를 고른 전투의 진입 전 프레임에 ⑤·⑦이 적 팀에 명령을 주거나 ④가 지정 목적지를 줄 수 있는지 확인 필요.
2. 성벽 공격 전투에서 뺀 것은 ④뿐이다(`sai_patch.py:469-471`). ⑤ 교대 사격(장전 중 1.5 m 뒤로, `sai_patch.py:241-244`)과 ⑦은 사다리·공성탑 템플릿에도 붙어 있어, AI 팀이 공격측일 때 ④와 같은 종류의 사다리 막힘이 나는지 확인 필요.
3. ① 무기 고정에 말 탄 병사 제외 조건이 없다(`sai_patch.py:183-194`). 활·쇠뇌와 창을 함께 가진 기병은 적이 6 m 밖이면 원거리 무기를 다시 들고 전환이 잠긴다. FEATURES 285행의 정의와는 맞지만 기병 창 돌격이 사라지는지 확인 필요.
4. 설정 화면은 물러나기 시작 거리를 근접 전환 거리 + 2 m보다 작게 받아 그대로 보여 주는데 전투에서는 올려 쓴다(`sai_patch.py:164`). 화면 안내 줄과 FEATURES 293행에 이 규칙이 없다.
5. `test_sai.py`의 기본 입력 경로가 옛 빌드 `build\sai1\base21`이다(`test_sai.py:28`). 전체 묶음은 인자로 `base21`을 주므로 영향은 인자 없이 돌릴 때뿐이다.

### NFR

- 원본 `cf_reinforce_party` 본문에서 `:l3`이 부대 선두 병종이고 `:l8`이 고른 증원 틀인지: 컴파일된 txt를 풀어 보지 않았다(명령 제한). `test_nfr.hooks`는 갈고리 자리와 나머지가 그대로인 것만 단정하고, `reinforce`는 `nfr_pick`을 직접 부른다. 원본 스크립트 전체를 돌려 틀이 실제로 바뀌는지 단정하는 시험은 찾지 못했다.
- T1 `p23`·T2 `fin2a`·T3 `fin2n`의 내용(DFES 켬 여부, 국가 유무, 어느 빌드에서 저장했는지): 세이브를 열어 보지 않았다.
- `talk_context` 값의 뜻(0 도시 걷기, 1 궁정, 2 지도 만남, 3 성문, 14 주점, 16 정원)은 `nfr_patch.py:212~216`의 주석과 `games/mount-blade-warband.md` 211행에 적힌 대로만 옮겼다. 0·16으로 여는 대화는 시험에도 게임 기록에도 없다.
- 성 안 장면 대화 뒤 돌아갈 메뉴가 `menu_castle_outside`인데(`nfr_patch.py:218`), 그 메뉴가 성 안 메뉴로 다시 넘겨 주는지는 원본 메뉴 머리를 풀어 보지 않아 확인 불가.
- 숫자 상자(`create_number_box_overlay`)의 상한 인자가 그 값을 포함하는지: 코드가 `남은 수 + 1`·`최대 + 1`을 주는 것만 봤다(`nfr_ui.py:163~164`, `197`).
- 항상 죽는 표식의 자료 대조: `build\er2\module\troops.txt`와 `build\er2\base22\troops.txt`에서 등급표 150종의 병종 줄 다섯째 칸(플래그)을 0x80(`tools/wbmerge/third_party/wreck/header_troops.py:28`)과 맞춰 보니 17종만 표식이 있고 `TROUBLESHOOTING.md` 380행의 목록과 같았다(뱀 교단 9, 이단 8). 같은 두 나라의 표식 없는 병종은 `trp_snake_follower`·`trp_snake_armsman`·`trp_cobra_warrior`·`trp_snake_lair_leader`, `trp_heretic_minion`·`trp_seer_initiate`·`trp_heretic_lair_leader`·`trp_heretic_worshipper`·`trp_seer_favorite`·`trp_heretic_magnus`·`trp_knight_eastern`·`trp_heretic_invoker`·`trp_doomguide`·`trp_Heretic_Death`. `build\txt\troops.txt`(병종 1209)에는 150종 가운데 24종이 없어 그 파일로는 다 대조하지 못한다. 표식 17종 가운데 `trp_anaconda_juggernaught`·`trp_anaconda_tyrant`는 `build\txt`와 `build\er2\09_pctf`에 없고 `build\er2\10_features`부터 있다(문서는 'PoP 원본 병종'이라 적음. 어느 원본에서 온 값인지는 확인 불가). 표식을 읽거나 화면에 알리는 NFR 코드·시험은 없다.
- 사용자 게임 시험(표식 병종이 모두 죽음, 2026-12-09)이 어느 설치본에서였는지 문서에 없다.
- `NFR_03` 5절은 지적 12건(important 1·minor 6·nit 5)이라 적지만 표는 11줄이고 마지막 줄이 'nit 3'이다. 12건과 표 줄의 대응을 문서만으로 맞추지 못했다.
- `ae48453`·`52ac410`·`b4ac7e6`·`5d83824`·`d125108`의 diff 가운데 `NFR`·`nfr_`가 든 줄(각 2~6줄)의 내용을 열어 보지 않았다.
- `HANDOFF.md` 7절 153행의 NFR 게임 미확인 7가지가 `TROUBLESHOOTING.md` '풀리지 않은 것' 표에는 없다(사실 기록. 어느 쪽이 맞는지 판단하지 않음).
- 현황 화면을 닫은 뒤 모드 기능 메뉴로 돌아오는지, `menu_nfr_open` 메뉴가 화면에 보이는 순간이 있는지: 문서의 게임 기록에 없다.

결함 후보(고치지 않음, 코드·문서에서 본 사실만):

- `tools/wbmerge/README.md` 54행이 NFR 부대 틀을 `52(13세력 x 상위·최상위·특수·가신 정예)`로 적고 있다. 코드와 `HANDOFF.md` 96행·`NFR_01` 2절은 78(세력마다 6)이다.
- 전투 점수의 '그 나라의 적' 판정이 적 부대 세력과 그 나라의 관계가 음수인지뿐이라(`nfr_logic.py:182`), 왕국이 아닌 적대 세력의 부대를 이겨도 조건을 채운 모든 국가의 점수가 오를 수 있다. 설계 문구는 '그 나라와 전쟁 중인 세력의 부대'(`NFR_01` 5-2절). 게임 미확인.
- 부대 남은 자리가 0일 때 모집을 누르면 `…일부만 모집합니다.` 뒤에 `모집할 병력을 고르십시오.`가 나온다(`nfr_logic.py:124~128`: 줄인 뒤 합이 0이면 '고른 것 없음' 갈래). 시험 없음.
- 설정의 영웅 상위·최상위 비율은 각각 0~100으로만 자르고 합이 100을 넘는지 보지 않는다(`nfr_ui.py:205`, `nfr_logic.py:44~46`). 합이 100을 넘으면 특수는 0이 되고 최상위 몫이 줄어든다. 화면 안내는 '나머지'만 적는다.
- 치트 `즉시 건국`이 고르는 거점 조건은 '그 세력 것이 아님'뿐이라(`nfr_logic.py:88`) 플레이어 소유 도시·성도 넘어갈 수 있고 확인 절차가 없다. 플레이어가 국왕인 T1·T2에서 누를 때 주의.

### OSO2

- `build\er2` 생성 결과물(설치본 txt)은 직접 보지 않았다. 생성기와 시험 코드만 읽었다. 시험 통과(60건)는 `HANDOFF.md` 52행의 기록이며 돌려 보지 않았다.
- 기사·하사관 기술 9칸과 하사관 속성의 기본값 숫자는 `oso.json`에서 다시 옮기지 않았다(4-4절에 파일만 가리킴).
- `osoconfig.json`의 실제 파일(사용자 문서 폴더)은 보지 않았다. 키 수 200과 "사용자가 바꾼 값 16개"는 문서 기록이다.
- 치트 화면 여백(OSO2-L16)의 fin15·fin16 게임 확인은 인계 기록으로만 알고, 해당 문서 줄을 이번에 다시 짚지 못했다.
- 이름 바꾸기의 앞뒤 공백 제거, 비용 설정 0, 속성 60·숙련 1000 상한 잘림, 옛 문화 귀족 프리셋의 사용 불가 표시를 단정하는 시험 줄은 찾지 못했다(있을 수 있음).
- `docs/omcs/`에서 이 기간에 바뀐 것은 `OMCS_DECISIONS.md`뿐이다(diff --stat). OMCS의 다른 문서는 다시 읽지 않았다.
- 기사단 화면 개인 기사단 탭의 지부 없음·건설 중 갈래(OSO2-S01a·OSO2-S01b)는 문구 줄(562·564·566행)만 짚었다. 그 갈래의 하단 버튼 줄은 다시 짚지 않았다.
- 요새 메뉴에서 야영(모드 설정)으로 가는 길이 요새 안에서 열리는지(OSO2-G17의 진입 경로)는 코드에서 확인하지 못했다. 설정 화면의 `완료`는 원본 모드 설정 화면으로 돌아간다(`W/oso_patch.py` 454행 `back`).
- PCTF 군단 병종을 요새 모집·승급에 넣었을 때의 코드 경로는 `PCTF_RANGES` 검사와 가져오기 서명만 확인했다.

결함 후보(고치지 않음):

- 결함 후보: `docs/FEATURES.md` 141행 '수치 설정'이 "값 157개 가운데 153개를 15쪽"이라 적는데, 시험은 19쪽(`test_oso.py` 1831행)이고 `HANDOFF.md` 146행은 "157 + 43"이다(개인 기사단 강화 4쪽·43키가 빠짐).
- 결함 후보: `HANDOFF.md` 89행이 16단계를 "변수 2000~2225(226개)"로 적는다. `oso_layout.json`은 270개(2269까지)다.
- 결함 후보: `docs/oso/OSO_DECISIONS.md` 137행(A149)에 "`장비 고르기`는 요새에서만"이 남아 있다(2026-12-10에 어디서든으로 바뀜, `OSO_24` 5절은 갱신됨).
- 결함 후보: `docs/oso/OSO_DECISIONS.md` 129행(A141)의 "슬롯 65"가 남는다는 설명은 A144(132행) 뒤에는 옛 설명이다.
- 결함 후보: 요새와 거리 1 이하인 지도 위에서 연 치트 장비 고르기가 돌아올 때 요새에 들어가지 않은 채 요새 메뉴로 뛴다(`W/oso_ckstat.py` 223~224행). 의도인지 문서에 없다.
- 결함 후보: 치트 장비 복귀로 요새 메뉴에 왔는데 머리 조건(`oso_validate 0` ≠ 0 등)에 걸리면 표시만 지워지고 화면이 열리지 않아 요새 메뉴에 남는다(`W/oso_patch.py` 301~308행). 기능 끔·재건 중에 치트 화면을 열 수 있는지에 달렸다(확인 불가).
- 결함 후보: OSO2-L15(진행 중 교체를 바로 끝냄), OSO2-L28(운영 기록 52번 줄), OSO2-L08(저장 뒤 다시 불러오기)의 게임 확인 기록이 문서에 없다.
- 결함 후보: OSX-D02(OSO2-L22)를 지키는 시험이 없다. 결정이 '막는다'로 나면 코드와 시험이 함께 필요하다.

### PCTF2·MISC·BLD

- 교환 창의 되돌림이 '다음 창 열림' 말고 어느 트리거(지도 프레임 등)에서 도는지. `core_patch.py:271` 주석만 보았고 `pctf_leaf_off`의 다른 호출 자리는 찾지 않았다.
- `pctf_leaf_on`(`swap(True)`)이 승급 대상이 둘인 병종을 건드리지 않는다는 코드 줄(PCTF2-S02의 근거는 문서뿐).
- FIX_NOTE_9가 적은 여는 곳 네 줄(`oso_patch.py:297`·`:313`, `omcs_army.py:304`, `oso_scripts.py:727`)을 이번에 다시 열어 지금 줄 번호와 맞는지 보지 않았다.
- `docs/pctf-phoenix12-tree-plan.md` 7절 V1~V4의 낱낱 내용은 이번 결과에 옮기지 않았다(부록 280~331행도 읽지 않음). 게임 시나리오 PCTF2-G12는 그 절을 직접 보고 해야 한다.
- WSE 폴더(저장소 밖)의 지금 파일과 `build\pctf_tree\install`(지금 `pctfindex.json` + `pctfshared10`~`27` 19개)이 같은지. 준비본에 자리 4(불사조 12트리) 파일은 없다. 그 파일이 WSE 폴더에 있는지는 확인 불가.
- `test_core.py`·`test_tree_cfg.py`·`test_ptw_tweaks.py`·`test_uis.py`는 변경분(diff)과 검색으로만 보았다. '없음'으로 적은 시험은 '찾지 못함'의 뜻이다.
- Tweaks 설정 화면에서 새 세 줄이 몇 쪽 어느 자리에 놓이는지, 글자 상자 줄의 모양(잘림·겹침).
- `menu_join_battle` 문구의 게임 확인 기록.
- 전체 상점 보급창고의 진입 할인 조건과 닫는 길(`docs/uis-design.md`는 이 기간에 바뀌지 않아 읽지 않았다).
- `SRC =` 줄이 없는 시험 파일들(`test_oso_cheat`·`gmq`·`pick`·`preset`·`sets`·`ckstat`, `test_omcs_army`·`group`·`preset` 등)은 다른 시험 모듈의 `SRC`를 가져다 쓰는 것으로 보인다(`test_oso_ckstat.py:3` '기본 test_oso_orders.SRC', `test_omcs_army.py:359` `TC.SRC`). 파일마다 끝까지 따라가 보지는 않았다.
- `build\er2\module`을 전체 빌드로 만들었는지 체인으로 만들었는지. `HANDOFF.md` 15행의 규모 수치(`fin34` 기준)를 `build\er2`와 대조하지 않았다.
- 전체 시험 묶음의 지금 결과(돌리지 않음). 60건은 `runall.sh`의 줄을 센 것이다.
- 공개 저장소 위생은 `git ls-files`(485개)의 확장자와 경로, 파일 머리 세 줄만 보았다. 내용 전체가 모드 제작자 원문인지는 판정하지 않았다.

#### 결함 후보

- 결함 후보: PCTF 병종 편집 화면의 승급 경험치 숫자 칸이 5자리 값의 앞자리를 잘라 보인다(12,000 → `2000`). `tools/pctf/pctf_screens.py:210`, `tools/pctf/pctf_const.py:99`. 미리 만든 군단의 12,000·15,000이 해당. 기록은 `HANDOFF.md` 7절 163행과 `docs/pctf-phoenix12-tree-plan.md` 10절. 고쳐지지 않았다.
- 결함 후보: 같은 숫자 상자를 쓰는 승급 비용(상한 100,000, `pctf_screens.py:200`)과 주급(상한 10,000, `:205`)도 다섯 자리 값에서 같은 잘림이 날 수 있다. 게임에서 본 기록 없음.
- 결함 후보: `docs/TROUBLESHOOTING.md` 9-1절(195~214행)에 승급 경험치 칸 잘림 행이 없다(일반 원인은 176행, Tweaks 사례는 243행).
- 결함 후보: `tools/build_complete.ps1:146~165`의 복사 목록(`*.txt`·`module.ini`·`languages\`)에 19단계가 쓰는 `module_controls_template.ini`(`tools/wbmerge/rtc_patch.py:160`·`:1567`)가 없다. 체인(`tools/wbmerge/chain.py:37~47`)은 `.ini`를 옮긴다. 전체 빌드를 돌려 확인하지는 않았다.
- 결함 후보: `tools/wbmerge/test_build_tools.py`가 `-NoRtc`·`-NoDpl`·`-NoSai`·`-NoNfr`와 19~23단계 조건을 보지 않는다. 21단계는 스위치 없이 늘 돈다(`build_complete.ps1:295~297`) — 앞 단계를 뺀 빌드에서 `camp_menu.py`가 어떻게 되는지 시험 없음.
- 결함 후보: 인자 없는 시험의 기본 입력이 옛 빌드 `fin7`이다 — `tools/wbmerge/test_dfes.py:13`(`fin7/base17`), `test_latefix.py:7`·`:23`(`fin7/12_uis`), `test_omcs.py:19`(`fin7/base16`), `test_omcs_core.py:14`, `test_oso.py:3`·`:36`(`fin7/base15`), `test_oso_cheat.py:3`, `test_oso_eximp.py:3`·`:26`, `test_oso_gmq.py:3`, `test_oso_orders.py:3`·`:28`, `test_oso_pick.py:3`, `test_oso_preset.py:3`, `test_oso_sets.py:3`, `test_ui_icons.py:2`·`:12`(`fin7/module`).
- 결함 후보: 기본 입력이 그 밖의 옛 빌드인 시험 — `test_camp_menu.py:22`(`fin32/module`), `test_dpl.py:15`(`fin31/base19`), `test_nfr.py:15`(`sai5/module`), `test_rtc.py:31`(`fin18/base18`), `test_sai.py:28`(`sai1/base21`), `test_port_features.py:30`(`pctf_build`), `test_ptw_tweaks.py:32`(`features_build`), `test_qualis_stack.py:34`(`qst_pre15`), `test_uis.py:33`(`tweaks_build`). `HANDOFF.md` 3절 59행은 `fin7`과 예외 4개만 적고 `fin32`·`fin31`·`sai5`·`sai1`은 적지 않는다(`fin18`은 5절 100행에 있음). 조사 시점에 이 폴더들은 모두 `build\` 아래에 있다.
- 결함 후보: `tools/wbmerge/test_rtc.py:1`의 설명은 기본 입력을 `build\fin12\module`로 적고 `:31`의 코드는 `fin18/base18`이다.
- 결함 후보: `README.md`가 옛 상태다 — 모드 10개, 기준 설치본 `build\fin30`, 단계 표 19단계까지, Tweaks 수치 42개, '전체 빌드(1~19단계)'·'8~19단계만 다시 만들기'·'10~19단계 생성기', 전체 시험 56건(`:5`·`:16`·`:32`·`:46`·`:48`·`:63`·`:69`·`:75`). 지금은 23단계·60건·45개·`build\er2`.
- 결함 후보: 자체 모드 수가 문서마다 다르다 — `CLAUDE.md` 0절 '12개', `docs/FEATURES.md` 5행 '13번째 모드 NFR', `README.md` '10개'.
- 결함 후보: 전체 묶음 건수 — `docs/FEATURES.md` 14절 232행 '54건(2026-12-06 기준 56건)', `tools/wbmerge/README.md` 테스트 절 '9~19단계 … `build\fin23` 기준 55건'과 같은 파일의 `runall.sh` 행 '60건', `HANDOFF.md` 3절 60건.
- 결함 후보: NFR 부대 틀 수 — `HANDOFF.md` 5절 96행과 `tools/wbmerge/nfr_patch.py:7`·`:94`는 78, `tools/wbmerge/README.md`와 `tools/build_complete.ps1:308` 주석은 52.
- 결함 후보: 체인 소요 시간이 세 곳에서 다르다 — `tools/wbmerge/chain.py:1` '약 1분', `tools/wbmerge/README.md` '약 2분', `HANDOFF.md` 2절 '약 80초'. `chain.py` 머리는 '8b~23단계', `tools/wbmerge/README.md`는 '9~23단계'.
- 결함 후보: `HANDOFF.md` 머리 '마지막 갱신: 2026-12-08'과 1절 제목 '(2026-12-10)'이 본문의 설치본 `build\er2`(2026-12-11)보다 옛 날짜다. 3절 표 머리의 기준은 `fin12`·`fin33`, 15행 규모는 `fin34` 기준.
- 결함 후보: `HANDOFF.md` 8절 220행 'PCTF 16350(`E_FROM`)까지(빈 슬롯은 16351부터)'가 `tools/pctf/pctf_const.py:200`(`X_MAP = 16360`, 16360~16389 사용)과 어긋난다.
- 결함 후보: `tools/build_complete.ps1` 머리 주석과 `tools/wbmerge/README.md`의 `latefix.py` 행이 '15~19단계가 그 뒤에 변수를 붙인다'로 적혀 있다(지금은 23단계까지).
- 결함 후보: FIX_NOTE_9 7절·`HANDOFF.md`·`games/mount-blade-warband.md`가 교환 창 수정 커밋을 `39c29cd`로 적는데 `develop`의 해당 커밋은 `1c5c26d`다. `39c29cd`는 같은 제목의 커밋 객체로 남아 있으나 그것을 담은 브랜치가 없다(`git branch -a --contains` 결과 없음).
- 결함 후보: 전투 진입 문구 수정(`tools/wbmerge/port_features.py:173~176`·`:765`)에 자동 시험이 없다.
- 결함 후보: Tweaks 두 경험치 배율이 모두 100일 때 tick 결과가 넣기 전과 같다는 것을 직접 단정하는 시험 줄을 찾지 못했다(설계 20절의 '둘 다 100이면 계산은 전과 같다').
- 결함 후보: 공용 파일을 새 이름으로 저장할 때 같은 이름이 있으면 확인 없이 그 자리에 덮어쓴다(`tools/pctf/pctf_scripts.py:1366~1386`, `tools/pctf/pctf_screens.py:2055~2059`). 미리 만든 군단과 같은 이름을 넣으면 그 파일이 덮인다. 이 기간의 변경은 아니나 자리 30개·군단 18개로 걸릴 자리가 늘었다.
- 결함 후보: 게임 저장·`야영으로` 때의 공용 파일 쓰기에 알림이 없다(`tools/pctf/core_patch.py:286~288`, `tools/pctf/pctf_screens.py:463~464`). 동기화 대상을 미리 만든 군단 파일로 두면 조용히 덮인다(문서에는 주의로 적혀 있음).
- 결함 후보(공개 저장소 위생, 의심 경로): `tools/wbmerge/logs/module.ini.merged`(520줄, 통합 모듈의 `module.ini` 병합본. 모드 제작자의 설정 파일 내용일 수 있음), `tools/wbmerge/var_baseline.txt`(1,682줄, 모듈의 전역 변수 이름 목록), `tools/l10n/wse2_ko.csv`(172줄, 번역 줄. 누가 쓴 번역인지 확인 불가), `reports/Mount & Blade Warband PoP 상점 강화 단계 누락 장비 목록.csv`(2,245줄, 아이템 ID와 한국어 이름 목록), `tools/wbmerge/logs/build_output.txt`(내려받은 모드 압축 파일 이름 목록). 모두 `d04a656` 전부터 추적된 파일이다. 텍스처(`.dds`)·모델(`.brf`)·세이브(`.sav`)·모듈 txt 원본은 추적 파일에 없다.
- 결함 후보(공개 저장소 위생, 개인 경로): 사용자 계정 이름이 든 로컬 경로가 추적 파일 세 곳에 있다 — `docs/final/03_ptw/2_WORK.md:23`, `docs/final/09_build_docs/2_WORK.md:21`, `tools/verify_port.ps1:1`. 셋 다 `d04a656` 뒤에는 바뀌지 않았다.

## 컨트롤러가 G1a에서 확정한 것 (2026-12-11)

단위 조사가 아니라 기준 빌드·시험을 직접 돌려 나온 것이다. G1b에서 지적으로 옮긴다.

- 결함(MISC, 시험): 묶음 밖 시험 `tools/wbmerge/test_port_features.py`가 실패한다 — `099 game_menus.csv: 표에 없는 줄이 바뀜 ['menu_simple_encounter', 'menu_join_battle']`. 커밋 `6d8e1fe`가 `port_features.py`에 전투 진입 문구 정정(`ENCOUNTER_KO`, 173행·765행)을 넣었는데 시험의 허용 표(`VASSAL_KO`만 봄, 258~263행)를 고치지 않았다. 위 PCTF2·MISC·BLD의 '전투 진입 문구 수정에 자동 시험이 없다'와 한 묶음으로 고친다(허용 표에 넣고 바뀐 두 줄의 내용을 단정). 입력 `build\final2\base\09_pctf`, 로그 `build\final2\extra_log\port_features.log`.
- 결함(BLD): 전체 빌드(`build_complete.ps1`) 산출물에 `module_controls_template.ini`가 없다. `Invoke-TxtPatch`(141~169행)가 `*.txt`·`module.ini`·`languages`만 옮긴다. 체인 출력에는 있다. 전체 빌드로 만든 모듈을 설치하면 전장 지휘 키 19줄의 기본 배정이 빠진다(`LEDGER.md` 7절 `BLD-L04`).
- 관찰(BLD, 시험 입력): `test_port_items.py`·`test_port_resources.py`는 문서에 적힌 옛 산출물(`build\m1_port`·`m2_res`)로는 지금 돌릴 수 없다(그때의 대상 모듈이 남아 있지 않음, 리소스 시험은 대상이 `<게임>\Modules\<모듈>` 꼴이어야 함). 6단계 조립으로 8단계 앞 모듈을 새로 만들어 이식 도구를 다시 돌리면 둘 다 통과한다. 문서(`tools/wbmerge/README.md`·`HANDOFF.md`)의 실행 방법이 이 조건을 적는지 G1b에서 본다.
- 확인(X-Q3): 번호가 밀린 빠른 문자열·스크립트·화면의 번호를 전역 변수·슬롯에 담는 곳은 없다(`X_DIFF.md` 4절).
- 확인(닿기 어려운 상태): 규율 세력, 배치 계획 수의 전술 문턱(2·5·10), 공성탑 거점 14곳, `p23`이 전장 지휘 이전 세이브임(`LEDGER.md` 5절).

## 출처

- 단위 조사 원자료: `build\final2\g1a\`(`RTC.md`, `DPL_CMP.md`, `SAI.md`, `NFR.md`, `OSO2.md`, `PCTF2_MISC_BLD.md`. git 제외). 조립과 검증은 같은 폴더의 `assemble.py`·`mk_work.py`
- 조사 지시: `build\final2\g1a\BRIEF.md`
- 계획: `../01_PLAN.md` 2절·3절·5절·6절
