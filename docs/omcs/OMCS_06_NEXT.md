# OMCS 06 — 현재 상태와 유지 보수 (새 세션 시작점)

Dec 01, 2026 · @claude

P22~P34와 2026-12-01 재검수(`docs/review/README.md`)가 끝난 상태를 모았다. **계획한 단계는 남지 않았다.** 다음 일은 사용자가 정한다(요청이나 실제 플레이에서 찾은 문제). 전체 요약은 `OMCS_15_FINAL.md`.

## 1. 시작 상태

| 항목 | 값 |
| --- | --- |
| 기준 | Warband 1.174 + WSE2 x64 1.1.5.6 + PoP 3.9.5 Complete, 2026-12-01 |
| 설치본 | (작성 당시 값. 지금 설치본은 `HANDOFF.md` 1절이 기준이고 2026-12-05 최종 빌드는 `build\fin6a`다) **`build\od2\module`의 txt 34개**(2026-12-02, `docs/archive/HANDOFF_2026-12-03.md` 5-12절. 당시 시험 기본 입력은 `fa4`) + `Resource\oso_ui.brf`·`ic_ui.brf`, `Textures\ic_ui.dds`(`build\rv9\res`), `module.ini`. 2026-12-01 재검수 때는 `rv11`(`docs/review/README.md`) |
| 입력 | 체인 출력의 `base15`(15단계 뒤) → `base16`(16단계 뒤) → `base17`(17단계 뒤) → `module`(18단계까지). 지금 기준은 `build\fin6a`(작성 당시에는 `build\fa4`). 재검수 전: `uisst_base_txt` → `oso_p26a` → `omcs_p34a` |
| 되돌리기 | `backup\review_2026-12-01`(재검수 전 txt·module.ini·세이브, `rv7_inst`는 아이콘 32개 판) |
| 백업 | `backup\omcs_p34_2026-12-01`(P34 설치 전 세이브 4개·WSE·txt·module.ini). 그 전: `omcs_p33_`, `omcs_p31_`, `omcs_p32_`, `omcs_p30_`(세이브 9개), `omcs_p27_`, `omcs_p29_`, `omcs_p28_`, `omcs_p26_`, `omcs_p25_`, `omcs_p24_`, `omcs_p23_`, `omcs_p22_`, `oso_rows_`, `oso_ui_2026-11-30` |
| 세이브 | P23 설치 뒤 저장한 세이브를 P23 이전 빌드로 여는 것은 지원하지 않는다. `군사 지휘 정리`를 한 세이브는 `omcs_p31b`에서 열렸다(OMCS가 없는 빌드에서는 열리지 않음). 정리하지 않은 세이브를 이전 OMCS 빌드로 여는 것은 시험하지 않았다 |
| git | 로컬 전용. `develop`에서 작업 브랜치를 만들어 `--no-ff`로 병합한다. P22~P34와 재검수(`feat/review-2026-12`)의 작업 브랜치는 모두 병합했고 2026-12-01에 지웠다 |

## 2. 만들기와 시험

8b~18단계를 한 번에 만드는 것이 기본이다(약 1분, `--compare`로 바뀐 txt 확인). 전체 시험은 `bash tools/wbmerge/runall.sh <로그 폴더> <chain 폴더>`(도는 동안 소스를 고치지 않는다) 하나로 돌린다. 2026-12-04 기준 54건이고 `test_omcs_preset.py`·`test_ui_icons.py`·OSO_19~23 시험·`test_latefix.py`·`test_dfes.py`가 들어 있다(2026-12-01에는 40건 + `test_ui_icons.py <module>`이었다). chain의 `module.ini`는 설치에 쓰지 않는다. `--compare`에는 견줄 기준 빌드의 `module`을 준다(아래 예는 2026-12-03 설치본 `build\ps3`).

```powershell
py -I -X utf8 tools/wbmerge/chain.py build\<새 폴더> --compare build\ps3\module
```

단계를 따로 돌릴 때는 아래를 쓴다. 새 출력 폴더를 쓴다(기존 폴더를 지우지 않는다).

```powershell
py -I -X utf8 tools/wbmerge/oso_patch.py build\fin6a\base15 build\<새 16단계>
```

```powershell
py -I -X utf8 tools/wbmerge/omcs_patch.py build\<새 16단계> build\<새 17단계>
```

```powershell
py -I -X utf8 tools/wbmerge/validate.py build\<새 17단계>
```

| 시험 | 대상 | 시간(어림) |
| --- | --- | --- |
| `test_oso.py` | 16단계 전체 | 약 2분 |
| `test_omcs.py` | 구간 변환(기능을 뺀 출력으로 비교) + 변이 8종 | 약 3분 |
| `test_omcs_core.py` | P24 기록·무결성·동결·본부 화면 + 변이 20종 | 약 1분 |
| `test_omcs_army.py` | P26 군대·정산·화면 + 변이 40종 | 약 2분 |
| `test_omcs_order.py` | P28 명령·깃발·화면 + 변이 35종 | 약 2분 |
| `test_omcs_ai.py` | P29 자율 작전·화면 + 변이 46종 | 약 3분 |
| `test_omcs_gear.py` | P27 장비·화면 + 변이 | 약 3분 |
| `test_omcs_siege.py` | P30 공성·화면 + 변이 | 약 3분 |
| `test_omcs_lord.py` | P32 영주·화면 + 변이 | 약 3분 |
| `test_omcs_group.py` | P31 작전 그룹·회의·화면 + 변이 | 나눠서 약 10분(`OMCS_13_GROUPS.md` 6절) |
| `test_omcs_growth.py` | P33 성장·전투 결과·화면 + 변이 | 12조각으로 나눠 약 10분(`OMCS_14_GROWTH.md` 6절) |
| `test_omcs_final.py` | P34 통합: 60명 60일 혼합, 기록 망가뜨리기, 시나리오 A·B(`SEED`·`DAYS`·`MUT`) | 한 번 약 8분. 12개까지 함께 돌려도 된다 |
| `test_omcs_cmd.py` | P25 지휘관·화면 + 변이 24종 | 약 4분 |

- `test_omcs*.py`의 기본 입력은 16단계 뒤 모듈(`build\fin6a\base16`), `test_oso.py`는 15단계 뒤 모듈(`build\fin6a\base15`)이다(2026-12-05. 그 전에는 `build\fa4`였고 문서와 코드가 어긋난 적이 있다). 다른 빌드를 볼 때는 폴더를 인자로 준다. 기준 빌드가 바뀌면 시험 파일의 기본 경로도 고친다.
- 변수는 `oso_layout.json`·`omcs_layout.json` 끝에만 더하고 `--update-layout`으로 저장한 뒤 커밋한다.
- 새 병종·단순 트리거는 더하지 않는다. 문구·스크립트·화면은 목록 끝에 둔다.
- 해석기에 없는 연산은 `omcs_vm.py`에 더한다.
- Git Bash의 긴 heredoc은 멈출 때가 있다. 긴 스크립트는 파일로 쓰고 실행한다.

## 3. 파일

| 파일 | 내용 |
| --- | --- |
| `ui_icons.py`, `icons/`, `oso_ui.py` | 화면 아이콘 64개(8b단계), OSO·OMCS 공용 장식·버튼 |
| `omcs_patch.py` | 17단계 조립(구간 변환, 병종, 변수, 훅) |
| `omcs_ranges.py`, `omcs_ranges.json` | 구간 변환기, 사용처 769건 |
| `omcs_core.py`, `omcs.json` | 기록 칸, 무결성, 국가 상태, 동결, 정리, 계급별 값 |
| `omcs_cmd.py`, `omcs_names.py` | 지휘관 모집·목록·퇴역·예산, 이름표 |
| `omcs_army.py` | 편성·생성·보충·해산·교환·정산·만남 메뉴 |
| `omcs_order.py`, `omcs_ui_order.py` | 직접 명령과 화면, 전투 참가 |
| `omcs_ai.py` | 자율 작전(적 표·목표·후퇴·분산)과 화면 |
| `omcs_manifest.py` | 결과물 목록(`OMCS_16_MANIFEST.md`)을 만든다 |
| `omcs_growth.py` | 성장(충성도·전투 정산·경험·승급·강등·자동 승급)과 화면 |
| `omcs_group.py` | 작전 그룹과 군사 회의(기록·임무·집결·제안·화면) |
| `omcs_lord.py` | 영주(임명·해임·영지·새 부대 잇기·원본 훅·화면) |
| `omcs_siege.py` | 공성(포위·강습·참여·자율)과 전투 상대 판정 |
| `omcs_gear.py` | 지휘관 장비와 화면 |
| `omcs_banner.py` | 기사단 부대 깃발, 기사단 순찰대 세력 |
| `omcs_ui.py`, `omcs_ui_cmd.py`, `omcs_ui_army.py` | 본부·설정, 목록·모집·상세·예산, 군대 목록·상세·편성 화면 |
| `omcs_preset.py` | 군대 프리셋의 17단계 쪽(`docs/oso/OSO_23_PRESETS.md` 7절): 프리셋 편성 계획·보충·저장. 목록·구성 화면은 16단계 `oso_preset.py`. 시험 `test_omcs_preset.py`(`runall.sh`에 들어 있다) |
| `omcs_probe_kit.py` | 판정 도구(`omcs_probe5`~`13`) 공용: 문구 목록, 출력 폴더 준비, 야영 메뉴. 정식 빌드에 넣지 않음 |
| `omcs_probe.py`·`omcs_probe2.py`·`omcs_probe3.py`·`omcs_probe4.py`·`omcs_probe5.py`·`omcs_probe6.py`·`omcs_probe7.py`·`omcs_probe8.py`·`omcs_probe9.py`·`omcs_probe10.py`·`omcs_probe11.py`·`omcs_probe12.py`·`omcs_probe13.py` | 게임 내 판정(P22~P34). 정식 빌드에 넣지 않음 |

화면 슬롯(`trp_oso_store_1`): 1000~ 본부, 1040 OSO 설정의 버튼, 1050~ 설정, 1100~ 목록, 1140~ 모집, 1180~ 상세, 1220~ 예산, 1260~ 군대 목록, 1300~ 군대 상세, 1340~1361 편성, 1400~1415 명령, 1430~1452 목표(1445~1452는 `OSO_22`가 더한 종류·소유 탭 8칸), 1460~1466 자율 작전, 1500~1589 장비, 1600~1676 영주, 1700~1837 작전 그룹, 1840~1844 계급 관리, 1870 충성도. 확인 패널 번호(`oso_confirm`): OMCS가 20~37을 쓴다. OSO 화면도 같은 변수에서 20~22(`oso_orders.py`), 30(`oso_preset.py`), 60~62(`oso_sets.py`)를 쓰는데, 화면마다 들어올 때 0으로 되돌리고 자기 번호만 보므로 번호는 화면별로 독립이다. 기록 종류: 51까지 사용(31~44가 OMCS, 45~51은 `OSO_18`~`OSO_23`, `oso_const.LOG_KINDS`). `trp_omcs_store_3`: 10~ 요약, 100~ 그룹, 299~ 지휘관 목록, 460~ 교환 화면, 500~ 편성 초안, 600~ 계산 결과, 700~ 후보, 799~ 군대 목록, 899~1029 목표 목록, 1035 목표 소유 필터(`OD_OWN`, `OSO_22`), 1199~1919 적 표, 2000~2240 자율 공성 표, 2300~2500 영지 목록, 2510~2570 영주 목록, 2600~2703 그룹 목록과 제안.

## 4. 고칠 때 알아야 할 것

| # | 내용 |
| --- | --- |
| K1 | 대기 군대는 요새에 붙어 있다. 움직이기 전에 `omcs_release` |
| K2 | 엔진은 플레이어가 만난 부대·들어간 거점의 부대에 전투 상대 0(플레이어)을 돌려준다. 전투 검사는 `gt 상대 0` |
| K3 | `A_FLAG`는 1 유지비 부족 + 2 동결. 명령 검사는 `omcs_order_check` |
| K4 | 1시간 처리는 `omcs_army_tick`(영주·전투·동결 제외)에 이어 붙인다 |
| K5 | 자율 작전은 명령이 없을 때(`A_CMD` 0)만 움직인다(`omcs_ai_step`, 목표 종류는 군대 칸 28). 수치 설정 공용 쪽은 14줄로 꽉 찼다. 공성은 7쪽, 새 값은 그 쪽이나 새 쪽에. 성장과 승급 조건은 8~10쪽(P33) |
| K12 | 엔진은 부대 밖 영웅의 체력을 되돌리지 않는다. 군대 없는 지휘관의 회복은 `omcs_heal`(하루 처리의 맨 앞) |
| K11 | 스크립트를 더하거나 빼면 `py -I -X utf8 tools/wbmerge/omcs_manifest.py <16단계 출력> <17단계 출력>`으로 목록을 다시 만든다 |
| K10 | 충성도는 `omcs_loyal <지휘관> <원인>`으로만 바꾼다(원인별 누계가 맞아야 한다). 전투 정산은 `omcs_bt_settle`이 군대 칸 39로 한 번만. 플레이어 전투 뒤 엔진이 한쪽이 전멸한 자동 전투를 한 번 더 부른다 |
| K9 | 명령을 새로 내리거나 거두는 코드는 `omcs_order_set`·`omcs_order_clear`를 거친다(군대 칸 35~37을 맞춘다). 그룹 명령을 마친 것으로 적지 않으려면 거두기 전에 35를 0으로. 문구·변수·스크립트 이름은 모두 하나여야 한다(`gr_`는 장비가 먼저 씀) |
| K8 | 영주의 부대는 `pt_kingdom_hero_party`일 수 있다(`omcs_army_ok`가 둘 다 인정). 부대 틀만 보고 우리 군대를 가리지 않는다. 시간은 ctrl+space가 빠르고(30초에 2.5일), 야외보다 요새 휴식이 안전하다 |
| K7 | 전투 중인지는 `omcs_sg_battle`로 본다(함락된 성을 엔진이 전투 상대로 돌려준다). 공성 명령 중의 명령 변경은 `omcs_sg_check` |
| K6 | 계급을 바꾸면(P33) 값 상한이 따라 오른다. 계급 장비는 `omcs_gear_auto`. `p23`의 창고 3쪽은 시험 장비로 가득 차 있다 |

## 5. 아직 확인하지 못한 것

| 항목 | 지금까지 확인한 정도 |
| --- | --- |
| 용병·무소속·반란에서의 본부 표시 | 해석기(봉신의 명령·자율·평화는 P34에서 게임으로 확인, 봉신의 본부 화면은 보지 않음) |
| 군사 본부 2~4등급 건설 | 해석기(1등급은 게임) |
| 글자 상자에 한글 직접 입력 | 영문 입력, 한글 이름 저장·검색 |
| 불사조 외 18개 기사단의 외형·장비 | 해석기 |
| 원본 빌드와 하루 시간 직접 비교 | 이론값 대비 +2.3% |
| 병종 수만 줄었을 때의 로드 | 재지 않음 |
| P34까지 남은 것 | `OMCS_15_FINAL.md` 6절 |
| 그룹의 48시간 한도, 유지비 부족·동결, 영주 구성원, 추종·공격·참여·복귀 임무 | 해석기(`OMCS_13_GROUPS.md` 7절) |
| 영주의 OMCS 공략·참여 명령, 원수, 도시 영지 | 해석기(`OMCS_12_LORDS.md` 7절) |
| 퇴역한 자리를 다시 쓰면 보고서의 옛 기록에 새 이름이 보임 | 알려진 한계 |
| 방어·합류·긴급 후퇴의 끝까지, 만남 메뉴의 추종·명령 버튼 | 자동 판정·해석기(`OMCS_08_ORDERS.md` 5절) |
| 거점 안에서 기다리는 후퇴, 한계 거리에서 놓아주는 순간, 자율 작전의 자동 보충 | 해석기(`OMCS_09_AI.md` 6절) |
| 불사조 외 기사단의 계급 장비 외형 | 해석기(`OMCS_10_GEAR.md` 5절) |
| 영주·플레이어가 이끄는 공성전 참여, 봉신의 참여, 도시 함락, 정상 수비대 | 해석기(`OMCS_11_SIEGE.md` 6절) |
| 만남 메뉴에서 `살펴본다`를 눌렀을 때 지도로 나온 일(한 번) | 세 번 다시 해도 나오지 않음 |

## 6. 게임 안 시험

- 시험 세이브: `p23`(sg04, 지휘관 4명·본부 5등급·예산 100만) 하나. 2026-11-30 사용자 지시로 `omcsk`·`p28`·`oso12`·`oso17`·`uis8`을 게임의 불러오기 화면에서 지웠다(사본은 `backup\omcs_p30_2026-11-30\Savegames\Savegames`의 sg03·sg05·sg06·sg07·sg08). 빈 칸 5개. 9칸이 모두 차면 새 게임을 할 수 없으니 **시험 세이브로 빈 칸을 채우지 않는다**. `sg02`는 사용자 진행분이라 쓰지 않는다. 새 칸 저장과 덮어쓰기는 매번 사용자 확인을 받는다.
- 판정 빌드를 설치해 야영 메뉴의 `OMCS 판정`으로 돌리고 결과는 `omcsprobeN.json`에서 읽는다. 끝나면 정식 빌드로 되돌려 txt 해시와 세이브 해시를 대조한다.
- 저장하면 게임이 `last_savegame_backup.sav`를 새로 쓰거나 지운다. 사본은 백업 폴더에 남긴다.
- 쉬는 동안 주간 예산과 지도 이벤트에서 멈춘다. 화면을 보며 넘긴다.
- 게임을 끄면 원격 조작도 바로 끝낸다.

## 7. 정리 후보 (지울지는 사용자가 정한다)

`build\omcs_p22a~e·k`, `omcs_p23a_probe`, `omcs_p24a`, `omcs_p24b_probe`·`_probe2`, `omcs_p25a`·`omcs_p25a_probe`, `omcs_p25b`·`_probe`, `omcs_r1`, `oso_p24a`(약 210MB). `omcs_p26a~d`, `omcs_p26b_probe`·`_probe2`, `omcs_p26c_probe`도 같다. `omcs_p28a~c`와 `omcs_p28b_probe`·`_probe2`·`omcs_p28c_probe`·`omcs_p28d_probe`도 같다. `omcs_p29a~c`와 `omcs_p29b_probe`·`omcs_p29c_probe`·`_probe2`·`omcs_p29d_probe`·`_probe2`도 같다. `omcs_p27a~d`·`omcs_p27t`와 `omcs_p27c_probe`·`_probe2`·`omcs_p27d_probe`·`_probe2`·`omcs_p27e_probe`·`_probe2`도 같다. `omcs_p30a`·`omcs_p30b`와 `omcs_p30b_probe`·`_probe2`·`omcs_p30c_probe`·`_probe2`·`_probe3`도 같다. `omcs_p32a~c`와 `omcs_p32a_probe`·`_probe2`·`omcs_p32b_probe`·`omcs_p32c_probe`·`omcs_p32d_probe`도 같다. `omcs_p31a`·`omcs_p31a_probe`·`omcs_p31b_probe`도 같다. `omcs_p33a`·`omcs_p33b`와 `omcs_p33a_probe`·`omcs_p33b_probe`·`_probe2`·`omcs_p33c_probe`도 같다. `omcs_p34_probe`·`_probe2`·`omcs_p34a_probe`·`_probe2`도 같다. 전체 빌드 시험 `p34_full`은 2026-12-01 사용자 승인으로 지웠다. 설치본 `omcs_p34a`, 그 입력 `oso_p26a`·`uisst_base_txt`, 되돌리기용 `omcs_p33c`·`omcs_p31b`·`omcs_p32d`·`omcs_p30c`·`omcs_p27e`·`omcs_p29d`·`omcs_p28d`·`omcs_p26e`·`omcs_p25c`·`oso_p25a`·`omcs_p23a`·`omcs_p24b`·`oso_ui5`·`oso_p24b`는 남긴다. 게임 문서 폴더의 `omcsprobe*.json` 13개와 `omcsp34a.json`·`omcsp34b.json`도 시험 기록이라 없어도 된다.

## 8. 2026-12-04 최종 검수에서 바뀐 화면과 문구 (수정 지시서 3·5)

근거는 `docs/final/11_fix/FIX_REPORT_3.md`·`FIX_REPORT_5.md`와 코드(`tools/wbmerge/omcs_ui*.py`, `omcs_gear.py`, `omcs_lord.py`, `omcs_group.py`, `omcs_growth.py`, `omcs_ai.py`, `omcs_cmd.py`)다. 해석기 배치 시험까지 봤고 게임 화면 대조는 하지 않았다. 공통 규칙(알림 구역, 복귀 버튼 이름, 쪽 넘김, 확인 패널의 하단 바, 붉은 글자)과 공통 도구의 변화는 `docs/oso/OSO_10_UI_UX.md` 1-1절·2절·6절에 있다. 새 문구·화면·스크립트 레코드, 새 변수, 새 슬롯은 없다.

| 항목 | 지금 |
| --- | --- |
| 상태·안내 줄 | 알림 구역 높이(y 190 아래)에 놓는 안내는 x 370(`oso_ui.NOTE_X`)에서 왼쪽 정렬로 시작한다: 충성도 정보 (370, 120), 그룹에 넣을 군대 (370, 88), 그룹 상세 (370, 130), 군대 관리 (370, 104, 두 줄), 군사 예산 (370, 130). 본부의 상태 줄은 (664, 203), 자율 작전 안내는 (500, 198), 그룹 명령은 집결 줄 y 250·안내 y 204 |
| 본부 | 버튼 묶음 카드 (50, 178, 900 x 194), 버튼 y 312 - 60 x 줄, `군대 프리셋` 버튼 y 192 |
| 목록 줄 간격 | 작전 관리 41, 지휘관·영주 목록과 그룹에 넣을 군대 38 |
| 하단 바 | 버튼 수에 맞춰 x 500 기준 대칭: 1개면 500, 2개면 340·660, 4개면 164·388·612·836(영주 신분의 `영주 해임`·`영지 회수`·`영지 배정`·`뒤로`) |
| 위험 버튼 | `퇴역`·`강등`·`벗기기`·`비율 초기화`·`해산`·`임무 취소`·`그룹 해산`·`영주 해임`·`영지 회수`·`군사 지휘 정리`의 왼쪽 아이콘이 붉은색이다(`O.RED`로 그린다. 아이콘은 지정값보다 밝게 나와 실제 색 값은 `0x600000`) |
| 지휘관 모집 | 계급 목록의 바탕이 아래 설명 상자와 같은 폭(x 50~484), 줄 5개는 그 가운데(x 89~444). `성별` 줄의 `바꾸기`는 x 710(오른쪽 끝이 이름 입력칸과 같다) |
| 지휘관 상세 | 버튼 묶음이 x 362부터 간격 200·폭 160, 아이콘 왼쪽 끝에서 버튼 왼쪽 끝까지 27(2026-12-05 수정 지시서 7 DSN-51. 그 전에는 x 372·간격 193·31이어서 2·3열의 아이콘이 앞 열 버튼에 더 가까웠다. 상자로 잰 틈은 자기 버튼 3.2, 앞 열 버튼 13) |
| 지휘관 장비 | 격자 맨 윗줄 y 482, `바꾸기` 줄 y 570, 쪽 줄 y 224. 처음 상태의 안내 `후보에서 장비를 고르십시오.`는 흐린 색(`MUTED`), 버튼을 눌러 뜬 사유는 글자의 기본색(검정)이다(2026-12-05 수정 지시서 7 DSN-52. 문구 레코드는 그대로) |
| 늘 보이는 버튼 | 지휘관 장비의 구매·지급, 목표 고르기의 `명령`, 영지 배정의 `배정`은 조건과 상관없이 늘 보인다. 할 수 없을 때 누르면 사유 문구만 띄우고 아무것도 바꾸지 않는다(목표를 고르지 않고 `명령`을 누르면 `목표를 고르십시오.`). 그 전에는 할 수 있을 때만 버튼이 나타났다 |
| 확인 패널 | 영주 신분·영지 배정 화면은 확인 패널이 떠 있을 때도 제목을 그린다. 하단 바 띠는 숨긴다 |
| 건수 표시 | 그룹에 넣을 군대 (934, 638), 영지 배정 (934, 632), 목표 고르기 (934, 631, 필터 상자 안)에 오른쪽 정렬 |
| 문구 | 상태 `대기`(`s_idle`), 계급 관리의 `현재 계급: …`·`(현재 n등급)`, 자동 후퇴 `켬`·`끔`(2026-12-05 수정 지시서 7 DSN-54. 2026-12-04에는 `자동`·`끔`, 그 앞은 `사용`·`미사용`. 저장 값은 그대로), 군사 명령 화면의 버튼 `자율 작전`(2026-12-05 수정 지시서 7 DSN-53. 앞 `AI 자율 작전`), 충성도 정보의 소제목 `증가 요인`·`감소 요인`, 지휘관 상세의 버튼 `지휘관 장비`·`영주 신분`, 군대 상세의 `요새로 복귀`(앞 `요새로 귀환`), 군대 프리셋 관리의 복귀 버튼 `지휘 본부로`, 줄 문구의 `병력 n`, 군사 회의의 `(강습에 필요한 전투력 n)`, 안내문 끝 `-십시오` |
| 내용을 바꿔 다시 쓴 문구 레코드 | `am_order`(`증가 요인`), `ot_kind`(`감소 요인`), `soon`(작전 관리에서 그룹이 0개일 때의 안내. 앞에 `soon`을 쓰던 곳은 `dt_soon`으로 돌렸다). 이름은 옛 뜻 그대로다. 까닭(16단계에 문구를 더하면 17·18단계 문구 번호가 밀린다)과 OSO 쪽 2개는 `docs/oso/OSO_10_UI_UX.md` 6-4절 |
| 지휘관 이름(수정 지시서 5 OMCS-C03) | 모집 후보의 이름은 40번 무작위로 뽑아 안 쓰인 이름을 찾고, 못 찾으면 그 문화의 이름표를 처음부터 차례로 훑는다(자기 성별 다음에 다른 성별, `omcs_rc_roll`). 그래서 두 이름표가 모두 쓰였을 때만 이름이 겹친다. 그 전에는 40번 안에 못 찾으면 쓰인 이름이 그대로 나왔다 |
| 수치 설정의 쪽 수(수정 지시서 5 OMCS-C05) | OMCS 수치 설정은 OSO 설정 화면 생성기를 빌려 쓰고 쪽 제목만 `omcs_ui.CFG_TITLES`(계급 5쪽, 공용, 공성, 성장, 승급 조건 2쪽 = 10쪽)로 바꾼다. 쪽이 이 표를 넘으면 OSO 시설 이름이 제목으로 나오므로 빌드 때 `check_cfg_pages`가 쪽 수를 검사해 넘으면 멈춘다. 쪽을 더하려면 `CFG_TITLES`에 제목을 먼저 더한다 |

## 출처

- `OMCS_PLAN.md`, `OMCS_03_RANGES.md`, `OMCS_04_BASE.md`, `OMCS_05_COMMANDERS.md`, `OMCS_07_ARMIES.md`, `OMCS_08_ORDERS.md`, `OMCS_09_AI.md`, `OMCS_10_GEAR.md`, `OMCS_11_SIEGE.md`, `OMCS_12_LORDS.md`, `OMCS_13_GROUPS.md`, `OMCS_14_GROWTH.md`, `OMCS_15_FINAL.md`, `OMCS_16_MANIFEST.md`
