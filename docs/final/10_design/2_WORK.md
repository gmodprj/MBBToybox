# 전 화면 디자인 검수 작업 문서

Dec 04, 2026 · @claude

지금 설치본(`build\ps3\module`)의 모드 화면을 게임에서 97장 캡처해 Antigravity CLI(`gemini-4-neon-xhigh`)에 세 묶음으로 검수시킨 기록이다. 판정은 `3_PROGRESS.md`에 있다.

## 1. 캡처

| 항목 | 내용 |
| --- | --- |
| 때 | 2026-12-04 08:25~08:47 |
| 세이브 | `p23`(sg04)을 불러옴. 저장하지 않고 프로세스를 끝냄 |
| 방법 | 화면 조작으로 화면을 하나씩 열고, 마우스가 정해 둔 자리에 0.6초 서 있으면 `build\final\grab.ps1 -Watch`가 게임 창 내용(`PrintWindow`)을 한 장 저장 |
| 결과 | `build\final\auto3` 99장 → 메인 메뉴 1장과 검은 화면 1장(042)을 빼고 97장에 이름을 붙여 `build\final\screens`(1920 x 1009, 276MB, git 제외). 줄인 모아보기는 `sheets/sheet_01~05.jpg` |
| 화면을 열려고 한 조작 | 군대 편성 1개, 작전 그룹 1개, 영주 임명 1명(화면을 보려고 한 것. 저장하지 않아 세이브에 남지 않음) |
| 세이브·WSE | 게임 뒤 세이브 3개(`last_savegame_backup`·`sg02`·`sg04`)와 WSE 파일 43개의 SHA-256이 게임 전과 같음 |
| 스크립트 오류 | 캡처한 화면 97장 어디에도 붉은 스크립트 오류 줄이 없음 |

캡처를 세 번 돌렸다. 1차(화면 복사 방식)는 다른 창이 게임 창 위에 겹쳐 찍혀 버렸고, 2차는 감시 스크립트가 시작할 때의 마우스 자리를 기준으로 삼는 바람에 한 장도 저장되지 않았다. 3차에서 고정 좌표와 창 내용 캡처로 바꾸고 첫 장과 장수를 바로 확인했다.

## 2. 화면 목록

| 번호 | 파일 | 모드 | 화면 |
| --- | --- | --- | --- |
| 002 | `002_menu_fort.png` | OSO | 기사단 요새 메뉴(게임 메뉴, 참고용) |
| 003 | `003_oso_hq_troops.png` | OSO | 기사단 본부 - 병력 분류 |
| 004 | `004_oso_recruit.png` | OSO | 모집소 |
| 005 | `005_oso_promote.png` | OSO | 승급소 |
| 006 | `006_oso_garrison.png` | OSO | 주둔군 |
| 007 | `007_oso_training.png` | OSO | 훈련 |
| 008 | `008_oso_orders_power.png` | OSO | 기사단 - 전투력 강화 탭 |
| 009 | `009_oso_orders_private.png` | OSO | 기사단 - 개인 기사단 탭 |
| 010 | `010_oso_facility.png` | OSO | 시설 |
| 011 | `011_oso_hq_finance.png` | OSO | 기사단 본부 - 재정 분류 |
| 012 | `012_oso_finance.png` | OSO | 재정(입금·인출) |
| 013 | `013_oso_report.png` | OSO | 보고서 |
| 014 | `014_oso_eximp.png` | OSO | 상태 내보내기/가져오기 |
| 015 | `015_oso_hq_supply.png` | OSO | 기사단 본부 - 군수 분류 |
| 016 | `016_oso_storage.png` | OSO | 창고 |
| 017 | `017_oso_stock.png` | OSO | 창고 재고 |
| 018 | `018_oso_hq_supply_locked.png` | OSO | 기사단 본부 - 군수 분류, 잠긴 기능 안내 문구 |
| 019 | `019_oso_hq_patrol.png` | OSO | 기사단 본부 - 순찰 분류 |
| 020 | `020_oso_patrol.png` | OSO | 관리인 순찰대 |
| 021 | `021_oso_orderpatrol_0.png` | OSO | 기사단 순찰대 - 처음 |
| 022 | `022_oso_orderpatrol_slot1.png` | OSO | 기사단 순찰대 - 칸 1 선택(편성된 순찰대) |
| 023 | `023_oso_orderpatrol_slot2.png` | OSO | 기사단 순찰대 - 칸 2 선택 |
| 024 | `024_oso_orderpatrol_slot3_empty.png` | OSO | 기사단 순찰대 - 빈 칸 선택 |
| 025 | `025_oso_pick.png` | OSO | 기준 거점 고르기 |
| 026 | `026_oso_presets_pick.png` | OSO | 기사단 순찰대 프리셋 - 고르기 모드 |
| 027 | `027_oso_presets_pick_selected.png` | OSO | 기사단 순찰대 프리셋 - 고르기 모드, 줄 선택 |
| 028 | `028_oso_preset_edit.png` | OSO | 기사단 순찰대 프리셋 구성 |
| 029 | `029_oso_presets_manage.png` | OSO | 기사단 순찰대 프리셋 - 관리 모드 |
| 030 | `030_omcs_hq_noarmy.png` | OMCS | 군사 지휘 본부 - 군대 없음 |
| 031 | `031_omcs_list.png` | OMCS | 지휘관 관리(목록) |
| 032 | `032_omcs_recruit.png` | OMCS | 지휘관 모집 |
| 033 | `033_omcs_detail.png` | OMCS | 지휘관 상세 정보 |
| 034 | `034_omcs_rank.png` | OMCS | 계급 관리 |
| 035 | `035_omcs_gear.png` | OMCS | 지휘관 장비 |
| 036 | `036_omcs_loyal.png` | OMCS | 충성도 정보 |
| 037 | `037_omcs_lord_noarmy.png` | OMCS | 지휘관의 영주 신분 - 군대 없음 |
| 038 | `038_omcs_compose.png` | OMCS | 병력 편성 |
| 039 | `039_omcs_army_presets_pick.png` | OMCS | 군대 프리셋 - 고르기 모드 |
| 040 | `040_omcs_compose_confirm.png` | OMCS | 병력 편성 - 확인 패널 |
| 041 | `041_omcs_army.png` | OMCS | 군대 상세(왼쪽 아래 파란 글자는 게임 엔진 알림) |
| 043 | `043_omcs_target.png` | OMCS | 목표 고르기 |
| 044 | `044_omcs_ai.png` | OMCS | 자율 작전 |
| 045 | `045_omcs_groups_empty.png` | OMCS | 작전 관리 - 그룹 없음 |
| 046 | `046_omcs_gpick.png` | OMCS | 그룹에 넣을 군대 |
| 047 | `047_omcs_group.png` | OMCS | 작전 그룹 상세 |
| 048 | `048_omcs_gorder.png` | OMCS | 그룹 명령 |
| 049 | `049_omcs_groups_one.png` | OMCS | 작전 관리 - 그룹 1개 |
| 050 | `050_omcs_council.png` | OMCS | 군사 회의 |
| 051 | `051_omcs_armies.png` | OMCS | 군대 관리(목록) |
| 052 | `052_omcs_lords.png` | OMCS | 영주 관리(목록) |
| 053 | `053_omcs_lord_army.png` | OMCS | 지휘관의 영주 신분 - 군대 있음 |
| 054 | `054_omcs_lord_confirm.png` | OMCS | 영주 임명 - 확인 패널 |
| 055 | `055_omcs_lord_appointed.png` | OMCS | 지휘관의 영주 신분 - 임명 뒤(왼쪽 아래 파란 글자는 게임 엔진 알림) |
| 056 | `056_omcs_fief.png` | OMCS | 영지 배정 |
| 057 | `057_omcs_budget.png` | OMCS | 군사 예산 |
| 058 | `058_omcs_hq_army.png` | OMCS | 군사 지휘 본부 - 군대 있음 |
| 059 | `059_omcs_army_presets_manage.png` | OMCS | 군대 프리셋 - 관리 모드 |
| 060 | `060_omcs_army_presets_manage_selected.png` | OMCS | 군대 프리셋 - 관리 모드, 줄 선택 |
| 061 | `061_omcs_army_preset_edit.png` | OMCS | 군대 프리셋 구성 |
| 062 | `062_menu_camp.png` | ETC | 야영 메뉴(게임 메뉴, 참고용) |
| 063 | `063_menu_camp_action_top.png` | ETC | 행동 메뉴 위쪽(게임 메뉴, 참고용) |
| 064 | `064_qgp_take_out.png` | QGP | 쿠알리스 보석 꺼내기 |
| 065 | `065_menu_pctf.png` | PCTF | 병종 공방 메뉴(게임 메뉴, 참고용) |
| 066 | `066_pctf_main.png` | PCTF | 병종 공방 메인 |
| 067 | `067_pctf_trees.png` | PCTF | 트리 관리 |
| 068 | `068_pctf_editor.png` | PCTF | 트리 편집기 |
| 069 | `069_pctf_workshop.png` | PCTF | 병종 공방(병종 편집) |
| 070 | `070_pctf_equip.png` | PCTF | 장비 편집 |
| 071 | `071_pctf_stats_attr.png` | PCTF | 능력치 편집 - 속성 탭 |
| 072 | `072_pctf_stats_prof.png` | PCTF | 능력치 편집 - 숙련 탭 |
| 073 | `073_pctf_stats_combat.png` | PCTF | 능력치 편집 - 전투 스킬 탭 |
| 074 | `074_pctf_stats_move.png` | PCTF | 능력치 편집 - 기동 스킬 탭 |
| 075 | `075_pctf_preview.png` | PCTF | 미리보기 |
| 076 | `076_pctf_upgrade.png` | PCTF | 전용 승급 |
| 077 | `077_pctf_upgrade_selected.png` | PCTF | 전용 승급 - 병종 선택 |
| 078 | `078_pctf_recruit.png` | PCTF | 모집 |
| 079 | `079_pctf_check.png` | PCTF | 검증 센터 |
| 080 | `080_pctf_presets.png` | PCTF | 프리셋 |
| 081 | `081_pctf_settings.png` | PCTF | 설정 |
| 082 | `082_pctf_help.png` | PCTF | 도움말 |
| 083 | `083_menu_camp_action_bottom.png` | ETC | 행동 메뉴 아래쪽(게임 메뉴, 참고용) |
| 084 | `084_uis_main.png` | UIS | 전체 아이템 상점 |
| 085 | `085_dfes_main.png` | DFES | 중립 세력 국가화 - 목록 |
| 086 | `086_dfes_detail.png` | DFES | 중립 세력 국가화 - 세력 상세 |
| 087 | `087_dfes_settings.png` | DFES | 중립 세력 국가화 - 규칙 설정 |
| 088 | `088_omcs_hq_camp.png` | OMCS | 군사 지휘 본부 - 야영지에서 보기 |
| 089 | `089_mod_options.png` | ETC | 펜도르의 예언 설정(원본 화면, 오른쪽 위와 아래 버튼만 모드가 추가) |
| 090 | `090_pf_settings.png` | PF | pandol 기능 설정 |
| 091 | `091_ptw_settings.png` | PTW | Pendor Tweaks 설정 |
| 092 | `092_oso_settings.png` | OSO | 기사단 요새 설정 |
| 093 | `093_oso_config.png` | OSO | 기사단 요새 수치 설정 |
| 094 | `094_omcs_settings.png` | OMCS | 군사 지휘 설정 |
| 095 | `095_omcs_config.png` | OMCS | 군사 지휘 수치 설정 |
| 096 | `096_oso_sets.png` | OSO | 설정 파일 |
| 097 | `097_oso_cheat.png` | OSO | 치트 |
| 098 | `098_oso_gmq.png` | OSO | 기사단 관계와 기사단장 퀘스트 |
| 099 | `099_pf_lord_title.png` | PF | 봉신 작위 설정(pandol 원본 화면을 이식, 글자 버튼) |

## 3. 찍지 못한 화면

| 화면 | 까닭 | 대신 |
| --- | --- | --- |
| OMCS 군사 명령(`omcs_orders`) | 캡처가 검은 화면으로 저장됨(042). 화면 전환 중에 찍힌 것으로 본다 | 같은 틀의 그룹 명령(048)을 봄. 최종 게임 확인 때 다시 찍는다 |
| OSO 마구간·보급·무기고 | 시험 세이브에 그 시설이 없어 버튼이 안내 문구만 띄움 | 안내 문구 상태(018) |
| pandol 세력 관계 화면 4종 | 설정이 꺼져 있어 행동 메뉴에 선택지가 없음(설정을 켜면 세이브 상태가 바뀜) | 없음. pandol 원본 화면을 그대로 옮긴 것 |
| 전장 미니맵 | 전투 중에만 뜸 | 없음. pandol 원본 화면 |
| PCTF 확인 창 일부(초기화·삭제) | 누르면 데이터가 바뀌는 버튼이라 누르지 않음 | 병력 편성 확인 패널(040), 영주 임명 확인 패널(054)과 같은 부품이라고 보았으나 **잘못된 가정이었다**. PCTF의 확인은 패널이 아니라 화면 상태다(2026-12-05 게임 확인에서 `069b`를 찍어 확인, `3_PROGRESS.md` 8-3절) |

## 4. Antigravity 실행

| 묶음 | 폴더 | 화면 수 | 내용 |
| --- | --- | --- | --- |
| A | `build\final\agy\A` | 33 | 기사단 요새 통합 운영(OSO) |
| B | `build\final\agy\B` | 34 | 기사단 군사 지휘(OMCS) |
| C | `build\final\agy\C` | 30 | 병종 공방(PCTF), 보석 주머니, 전체 아이템 상점, 중립 세력 국가화, pandol, Pendor Tweaks, 게임 메뉴 |

- 명령: 각 폴더에서 `agy -p "<프롬프트>" --model gemini-4-neon-xhigh --add-dir "<그 폴더>" --mode accept-edits`. 권한 검사를 끄는 옵션은 쓰지 않았다.
- 프롬프트는 `AGY_PROMPT.txt`, 검수 기준은 `RULES.md`(같은 폴더에 사본). 폴더 밖 읽기와 터미널 명령을 금지했고 산출물은 `REVIEW.md` 하나다.
- 보고서 원문은 `agy/REVIEW_A.md`·`REVIEW_B.md`·`REVIEW_C.md`로 옮겨 둔다.

## 5. 이 세션이 캡처하며 적어 둔 것

Antigravity 보고서와 따로, 캡처를 원본 크기로 보며 확인한 것이다.

| ID | 화면 | 내용 | 판정 |
| --- | --- | --- | --- |
| DSN-S01 | 026~029, 039, 059~061 프리셋 목록·구성 | 왼쪽 목록의 쪽 문구와 `다음` 버튼, 구성 화면의 `총 60/500명`이 왼쪽 아래 알림 구역 안에 있다(OSX-C02와 같은 것) | 확정 |
| DSN-S02 | 091 Pendor Tweaks 설정 | 설정 42개가 모두 네 자리 숫자 상자인데 최댓값이 20000·40000인 설정이 31개다(PTW-C01, 수정 지시서 1) | 확정 |
| DSN-S03 | 041, 055 | 엔진 알림(파란 글자)은 하단 버튼 줄 위에 떠서 `해산`·`영주 해임` 버튼과 겹치지 않는다 | 문제 없음 |
| DSN-S04 | 043, 047, 048, 056 제목 | 제목의 쌍점이 외곽선 글꼴 때문에 굵게 보일 뿐 쌍점으로 읽힌다 | 문제 없음 |
| DSN-S05 | 099 봉신 작위 설정, 090 pandol 기능 설정 | pandol 원본 화면을 옮긴 것이라 글자 버튼과 원본 배치를 쓴다. 090은 이 저장소가 만든 화면 | 3_PROGRESS에서 판정 |

## 6. 재검수 실행 (2026-12-05)

| 항목 | 내용 |
| --- | --- |
| 대상 | `build\fin5` 설치 뒤 게임에서 다시 찍은 캡처 125장(`build\final\screens2`, 대응표 `_map.txt`). 앞 검수의 97장에 상태 캡처(번호 뒤 b~h) 26장, 042(군사 명령), 100(새 게임 시작 메뉴)을 더했다. 021과 036은 없다(021은 찍지 않음, 036은 검게 저장됨) |
| 묶음 | A 기사단 요새 통합 운영 53장, B 기사단 군사 지휘 39장, C 그 밖 33장 |
| 도구 | Antigravity CLI `agy` 1.5.23, 모델 `gemini-4-neon-xhigh`(고를 수 있는 가장 높은 사양), `agy -p`로 묶음마다 한 번 |
| 격리 | 묶음마다 `build\final\agy2\A`·`B`·`C` 폴더에 캡처 사본, `SCREENS.md`, `RULES.md`(끝에 재검수에서 더 알아 둘 것 3줄), `PREV_REVIEW.md`(앞 보고서), `PREV_DECISIONS.md`(앞 지적의 판정)만 두고 `--add-dir`로 그 폴더만 열었다. 프롬프트(`AGY_PROMPT_2.txt`)에 폴더 밖 읽기·터미널 명령·웹 검색 금지, 쓰는 파일은 `REVIEW2.md` 하나라고 적었다 |
| 걸린 시간 | 세 묶음을 함께 돌려 약 17분(05:53~06:10) |
| 산출물 | `agy/REVIEW2_A.md`(앞 지적 58건 확인, 새 지적 22건), `REVIEW2_B.md`(60건, 15건), `REVIEW2_C.md`(67건, 10건) |
| 판정 | `3_PROGRESS.md` 8절 |

## 7. 수정 7 뒤 실행 (2026-12-05)

| 항목 | 내용 |
| --- | --- |
| 대상 | `build\fin6a` 설치 뒤 게임에서 수정 7로 바뀐 화면을 다시 본 캡처 32장(`build\final\agy3\screens`, 목록 `SCREENS.md`, 바꾼 항목 `CHANGES.md`). 바뀐 화면만 보였고 전 화면을 다시 돌리지 않았다 |
| 캡처 | 자동 캡처(`build\final\auto6`, 46장)는 화면 오른쪽 위에 다른 창이 겹쳐 찍혀 쓰지 않았다. 화면을 확인할 때 받은 스크린샷(1456 x 819 또는 1019 x 573 JPG)에 번호와 이름을 붙여 썼다. 067b의 오른쪽 아래 검은 사각형은 다른 프로그램의 알림을 가린 것이다 |
| 도구 | Antigravity CLI `agy` 1.5.23, 모델 `gemini-4-neon-xhigh`, `agy -p` 한 번 |
| 격리 | `build\final\agy3` 폴더에 캡처, `SCREENS.md`, `RULES.md`, `CHANGES.md`만 두고 `--add-dir`로 그 폴더만 열었다. 프롬프트(`AGY_PROMPT_3.txt`)에 폴더 밖 읽기·터미널 명령 금지, 쓰는 파일은 `REVIEW3.md` 하나, 바꾼 곳과 그 둘레만 본다고 적었다 |
| 걸린 시간 | 약 8분(09:13~09:21) |
| 산출물 | `agy/REVIEW3.md`(항목 19묶음: 고쳐짐 17, 일부 2. 새 지적 3건) |
| 판정 | `3_PROGRESS.md` 9절 |

수정 8(DSN-66·67) 뒤에는 Antigravity를 돌리지 않았다. `build\fin7`을 설치하고 게임에서 두 화면(022b, 070)만 직접 봤다(`3_PROGRESS.md` 10절, 캡처 `build\final\fin7_screens`).
