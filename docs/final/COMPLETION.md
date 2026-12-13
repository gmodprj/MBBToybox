# MBB Toybox 최종 검수 완료 보고 (PCTF·OSO·OMCS·DFES)

Dec 05, 2026 · @claude

PCTF부터 직접 만든 모드 작업 전부(빌드 9~18단계)를 2026-12-04~05에 마지막으로 검수하고 수정·재확인·설치·게임 확인·문서 정리까지 끝낸 결과다. 코드 지적 82건 가운데 78건을 고쳤고(남김 3, 기각 1), 문서 지적 112건을 반영했으며, 화면 지적은 세 차례 검수와 마지막 수정으로 수정 항목 67개(DSN-01~67)를 고쳤다. 최종 빌드 `build\fin7`이 전체 시험 54건을 통과했고 게임에 설치돼 있다.

## 1. 결과

| 항목 | 내용 |
| --- | --- |
| 판정 | 통과. 검수 단위 9개와 화면 검수, 수정 지시서 여덟 벌이 모두 통과했다. 마지막 화면 확인에서 나온 작은 어긋남 2건은 사용자 결정("네, 고쳐 주세요")에 따라 지시서 8로 고쳤다 |
| 설치본 | `build\fin7\module`(게임 모듈 폴더와 해시 차이 0). 검수 전 설치본 `build\ps3`에서 14개 파일이 바뀌었다 |
| 세이브 | 기존 세이브 그대로 쓸 수 있다(기존 레코드의 순서·번호 유지, 새 전역 변수 6개는 채움 칸). 세이브 파일은 건드리지 않았다 |
| 문서 | 검수 문서 `docs/final/`, 기능 정의 `docs/FEATURES.md`, 루트 `README.md`, 새로 쓴 `HANDOFF.md`(옛 인계 기록은 `docs/archive/HANDOFF_2026-12-03.md`) |
| git | `docs/final-audit` → `develop` → `main` 병합(1차), 수정 8은 `docs/final-audit-2` → `develop` → `main`. 작업 브랜치 삭제. 원격이 없어 푸시·PR은 없다 |

## 2. 기준점

| 항목 | 값 |
| --- | --- |
| 게임 | Mount & Blade: Warband 1.174 (Steam), 실행은 WSE2 x64 |
| 모듈 | Prophesy of Pendor 3.9.5 기반 통합 모듈 `Prophesy of Pendor Complete` |
| 검수 시작 설치본 | `build\ps3`(2026-12-03) |
| 최종 빌드 | `build\fin7`(2026-12-05). 병종 3,242, 아이템 2,835, 전역 변수 2,716, 빠른 문자열 6,826, 스크립트 1,328, 화면 133, 메뉴 398 |
| 시험 세이브 | `p23`(`sg04.sav`). 불러오기만 하고 저장하지 않음 |
| 기준일 | 2026-12-05 |

## 3. 사용자 지시와 결과

| # | 지시 | 결과 |
| --- | --- | --- |
| 1 | 작업·인계 문서 확인 | 옛 `HANDOFF.md` 전문과 작업 메모를 읽고 시작 기준을 쟀다(`README.md` 2절) |
| 2 | 작업 내용과 문서 정합성 점검 | 문서 지적 112건. 문서 정정 지시서(99건)와 최종 문서 정리로 반영 |
| 3 | PCTF부터 모든 작업의 마지막 검수 | 검수 단위 9개(4절) |
| 4 | 작업마다 계획·작업·진행·결과 문서 | 단위 폴더 11개에 `1_PLAN`·`2_WORK`·`3_PROGRESS`·`4_RESULT` |
| 5 | 검토·문서·검수는 이 세션, 수정은 하위 세션 | 수정은 모두 하위 작업자가 했다. **하위 세션 시작 도구가 거부되어 하위 에이전트로 진행했다**(범위 고정 문구와 절대경로 규칙을 넣고, 병합은 이 세션이 재확인 뒤에 함) |
| 6 | 결과를 받아 재확인, 미통과면 원인 기록 뒤 재수정 | 지시서 여덟 벌 재확인. 되돌린 12건의 원인은 `11_fix/3_PROGRESS.md` 4절 |
| 7 | 모든 화면을 Antigravity CLI(가장 높은 사양)와 디자인 검수 | `agy` 1.5.23, 모델 `gemini-4-neon-xhigh`로 세 차례(5절) |
| 8 | 완료 문서, 기능 정의 문서, README 등 최종 문서 | 이 문서, `docs/FEATURES.md`, 루트 `README.md`, `HANDOFF.md` |
| 9 | 작업 문서 정리 → 인계 문서 정리 → develop → main → 브랜치 정리 | 12절 |

## 4. 검수 단위별 판정

모든 단위가 통과다. 수치는 각 단위 `4_RESULT.md`의 것이다.

| 단위 | 대상(빌드 단계) | 코드 지적 | 문서 지적 | 결과 문서 |
| --- | --- | --- | --- | --- |
| `01_pctf` | 병종 공방(9) | 7건 수정 | 15건 반영 | `01_pctf/4_RESULT.md` |
| `02_pf` | pandol 고유 기능 이식(10·10b) | 14건: 수정 13, 기각 1 | 11건 반영 | `02_pf/4_RESULT.md` |
| `03_ptw` | Pendor Tweaks(11) | 11건 수정 | 11건 반영 | `03_ptw/4_RESULT.md` |
| `04_uis_qgp` | 전체 아이템 상점, 후기 고정 수정, 보석 주머니(12·14·15) | 9건 수정 | 11건 반영 | `04_uis_qgp/4_RESULT.md` |
| `05_oso_core` | 기사단 요새 통합 운영 본편(16) | 5건 수정 | 14건 반영 | `05_oso_core/4_RESULT.md` |
| `06_oso_ext` | OSO 확장(16·17) | 13건: 수정 12, 남김 1 | 10건 반영 | `06_oso_ext/4_RESULT.md` |
| `07_omcs` | 기사단 군사 지휘(17) | 7건 수정 | 8건 반영 | `07_omcs/4_RESULT.md` |
| `08_dfes` | 중립 세력 국가화(18) | 7건: 수정 5, 남김 2 | 10건 반영 | `08_dfes/4_RESULT.md` |
| `09_build_docs` | 빌드 체인·공통 도구·인계 문서 | 9건 수정 | 22건 반영 | `09_build_docs/4_RESULT.md` |
| 합계 | | 82건: 수정 78, 남김 3, 기각 1 | 112건 반영 | |

## 5. 화면(디자인) 검수

| 차례 | 대상 | 결과 |
| --- | --- | --- |
| 처음(2026-12-04) | `build\ps3` 화면 97장, 묶음 셋 | 지적 201건: 확정 185, 기각 16. 수정 항목 DSN-01~41 |
| 재검수(2026-12-05) | `build\fin5` 화면 125장 | 앞 지적 185건: 고쳐짐 168, 일부 12, 안 고쳐짐 1, 확인 불가 4. 새 지적 47건: 인용 43, 기각 4. 수정 항목 DSN-42~63(뒤에 64·65 추가) |
| 수정 7 뒤(2026-12-05) | `build\fin6a`에서 바뀐 화면 32장 | 게임에서 항목별로 직접 확인해 모두 통과. Antigravity에 한 번 보인 결과: 항목 19묶음 가운데 고쳐짐 17, 일부 2(캡처에 없는 `잠김` 칸, 091 소제목은 측정으로 기각), 새 지적 3건(기각 1, 작은 어긋남 2건 인용 → 수정 8) |
| 수정 8 뒤(2026-12-05) | `build\fin7`의 두 화면(기사단 순찰대, PCTF 장비 편집) | DSN-66·67을 게임에서 직접 확인해 통과. Antigravity는 다시 돌리지 않았다 |

판정은 Antigravity의 보고를 그대로 받지 않고 이 세션이 캡처와 코드로 다시 확인해 내렸다. 화면 규칙은 `10_design/RULES.md`, 결과 요약은 `10_design/4_RESULT.md`다.

## 6. 수정과 재확인

| 지시서 | 다룬 것 | 병합 |
| --- | --- | --- |
| 1 | 코드 결함 44건 | `f7a8847` |
| 5 | 남겼다가 수정으로 재판정한 코드 지적 31건 + 재확인에서 나온 5건 | `3f1f118` |
| 4 | 화면 16건(PCTF, 상점, 보석 주머니, pandol 기능, Pendor Tweaks, DFES), 병종 기본 이름 1,081개 | `df7b305` |
| 3 | 화면 39건(OSO, OMCS) + 추가 작업 6건 | `5300ea4` |
| 2 | 문서 정정 99건 | `ba0d904` |
| 6 | 재확인 뒤에 남은 5건 | `13efef4` |
| 7 | 재검수의 새 지적 22항목 + 추가 작업 | `33756ac`, `a918f9f` |
| 8 | 마지막 화면 확인의 두 건(DSN-66·67) + 시험 기본 입력 | `90fd295`, `3a70a96` |

재확인마다 커밋 범위, diff, 빌드 비교(바뀐 파일과 레코드 수), 전체 시험, 인접 저장소(`E:\Toybox's\MB2B Toybox`)를 직접 봤다. 범위 위반이나 세이브 호환 위반으로 받지 않은 결과는 없다. 자세한 것은 `11_fix/4_RESULT.md`.

## 7. 설치, 시험, 게임 확인

설치(세 번 모두 사용자 확인 뒤, 게임이 꺼진 상태).

| 때 | 빌드 | 바뀐 파일 | 백업 |
| --- | --- | --- | --- |
| 2026-12-05 04:38 | `build\fin5` | 14개: `conversation`·`menus`·`presentations`·`quick_strings`·`scripts`·`simple_triggers`·`troops`·`variables`.txt, `languages\en`·`ko`의 `dialogs.csv`·`game_menus.csv`·`quick_strings.csv` | `backup\final_2026-12-05\module` |
| 2026-12-05 | `build\fin6a` | 2개: `presentations.txt`, `quick_strings.txt` | `backup\final_2026-12-05_2\module` |
| 2026-12-05 10:12 | `build\fin7` | 1개: `presentations.txt` | `backup\final_2026-12-05_3\module` |

복구: 백업 폴더의 파일을 게임 모듈 폴더(`E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete`)에 되돌려 복사한다. 검수 전(`build\ps3`)으로 가려면 첫 폴더의 14개, 수정 7 전(`build\fin5`)으로 가려면 둘째 폴더의 2개, 수정 8 전(`build\fin6a`)으로 가려면 셋째 폴더의 1개다. 각 폴더의 `manifest.json`에 파일별 해시가 있다. `module.ini`와 `Resource\`는 바꾸지 않았다.

자동 업데이트: 설치 대상은 직접 만든 모듈 폴더 `Modules\Prophesy of Pendor Complete`이고 Workshop 원본(`workshop\content\48700`)은 건드리지 않았다. Steam의 게임 파일 무결성 검사는 본체의 일부 파일을 원래대로 되돌릴 수 있다(`games/mount-blade-warband.md` 알려진 문제).

시험.

| 시험 | 결과 |
| --- | --- |
| 전체 묶음(`runall.sh`, `build\fin7`) | 54건 통과(한 번의 묶음 실행에서 실패 0건). 앞 빌드 `build\fin6a`에서도 54건 통과(아이콘 시험 1건은 시험의 기대값 한 줄을 고친 뒤 다시 돌림) |
| 빌드 도구(`test_build_tools.py`) | 통과 |
| pandol 이식(`test_port_features.py`) | 작업자가 `build\fin6`에서 통과. `build\fin6a`와 `build\fin7`로는 다시 돌리지 않았다(8절) |

게임 확인(세 번, `p23`을 불러와 저장하지 않음).

| 때 | 빌드 | 본 것 | 결과 |
| --- | --- | --- | --- |
| 2026-12-05 | `build\fin5` | 화면 002~100과 코드 수정의 동작(`11_fix/3_PROGRESS.md` 3-7절) | 붉은 오류 줄 없음. 세이브 해시 동일. WSE 문서 폴더는 `osoconfig.json`만 달라짐(수치 설정 화면을 열어 키 4개가 기본값으로 더해져 152 → 156키. 있던 값은 그대로) |
| 2026-12-05 | `build\fin6a` | 수정 7의 화면(DSN-42~64)과 앞에서 못 찍은 021·036(3-9절) | 모두 지시서대로 보임. 붉은 오류 줄 없음. 세이브 3개와 WSE 43개의 해시가 전후 동일 |
| 2026-12-05 | `build\fin7` | 수정 8의 두 화면: 기사단 순찰대(임무 다섯 가지), PCTF 장비 편집의 하단 바(`11_fix/3_PROGRESS.md` 3-11절) | 둘 다 지시서대로 보임. 붉은 오류 줄 없음. 세이브 3개와 WSE 43개의 해시가 전후 동일 |

화면을 보려고 게임 안에서 한 조작(용병 해산, 공사 시작과 취소, 순찰대 임무 변경, 군대 편성 등)은 저장하지 않아 세이브에 남지 않았다.

## 8. 확인하지 못한 것

게임에서 보지 못한 화면과 상태.

| 모드 | 보지 못한 것 |
| --- | --- |
| 병종 공방 | 상한 값 입력(PCTF-C06), 초기화·삭제 확인의 실행(데이터가 바뀌어 누르지 않음), 초기화 말고 다른 확인 상태 |
| pandol 기능 | 세력 관계 화면 4종(설정이 꺼져 있음), 전장 미니맵(전투 중에만 뜸), PF-N02·PF-N03의 알림 문구, 설정 화면 090의 스크롤 중간 구간 |
| Pendor Tweaks | 설정 42개의 실제 효과(값을 바꿔 게임을 진행해야 보임. 시험으로 확인), 091의 스크롤 중간 구간 |
| 전체 아이템 상점, 보석 주머니 | 무기고의 분류 콤보(`p23`에 무기고 없음), 구매의 실제 결과, 마우스 올림 설명, 검색 결과 0건 상태 |
| OSO | 마구간·보급창고·무기고 화면(시설 없음), 시설의 자금 부족 상태, 승급소의 원본 계열 승급 탭, 014의 긴 기사단 이름, 기사단 순찰대의 `잠김` 칸(`p23`은 10칸이 모두 열림), 내보내기/가져오기·순찰대 해산·귀환·프리셋 삭제·설정 파일 삭제의 확인 패널, 수치 설정 3~15쪽, 098의 2쪽, 빈 목록 상태, 순찰대의 지도 위 동작 |
| OMCS | 자율 작전의 다른 값 상태, 병력 보충·병력 넘기기·군대별 예산·대기 지휘관·이름 바꾸기 화면, 퇴역·강등·해산·해임·회수·삭제의 확인 패널, 목록이 2쪽 이상일 때, 수치 설정 2~10쪽, 군대의 지도 위 동작과 전투 |
| DFES | 국가화 기능의 게임 안 동작 전부(기본 꺼짐. 화면 085·086의 꺼진 상태만 봄) |
| 공통 | 엔진 알림이 여러 줄일 때의 알림 구역 |

시험과 빌드.

- pandol 이식 시험은 `build\fin6a`와 `build\fin7`로 다시 돌리지 않았다. `build\fin6` → `build\fin6a` → `build\fin7`의 차이는 이 시험이 보는 10단계와 무관한 화면 쪽이다(화면 네 개: `prsnt_pctf_equip`·`ptw_settings`·`oso_orderpatrol`·`omcs_orders`. 2026-12-05 문서 정합성 점검에서 "다섯 개"를 바로잡음).
- 묶음 밖 시험 4건(`test_identity`·`test_semantic`·`test_port_items`·`test_port_resources`)은 1~8단계 입력이 있어야 돌아 돌리지 않았다.
- 전체 빌드(1~18단계, `build_complete.ps1`)는 다시 돌리지 않았다(8b~18단계 체인만).
- 시험이 보지 않는 곳 세 가지는 `docs/FEATURES.md` 14절에 있다: DFES 변이 810개 가운데 못 잡는 29개, 프리셋 순찰대의 `oso_ps_opfill`, 치트 `oso_ch_rank`·`oso_ch_state` 일부.
- 자동 캡처(`build\final\auto6`)에는 다른 창이 겹쳐 찍혀 쓰지 않았다. `build\fin6a`의 화면 기록은 확인할 때 받은 스크린샷 32장(`build\final\agy3\screens`)이다. `build\fin7`의 두 화면은 `build\final\fin7_screens`(5장)에 있다.

## 9. 사용자 결정이 필요한 것

| # | 항목 | 내용 |
| --- | --- | --- |
| 1 | OSO 가져오기와 개인 기사단 지부(OSX-D02) | 내보낸 파일의 시설 등급을 가져오면 개인 기사단 지부가 명예·보석 조건 없이 그 등급이 된다. 지금은 `docs/FEATURES.md`의 알려진 제한으로만 적었다. 막을지 둘지 정해야 한다 |
| 2 | 정리 후보 삭제 | 2026-12-13에 처리했다(아래) |
| 3 | `osoconfig.json`의 사용자 값(DOC-D22) | 옛 인계 문서의 "사용자가 바꾼 값 16개"를 지금 파일(156키)과 다시 대조하지 않았다 |

마지막 화면 확인에서 나온 작은 어긋남 2건(기사단 순찰대의 구분선, PCTF 장비 편집 하단 바의 X 아이콘)은 처음에 이 표의 4번이었다. 사용자가 고치기로 정해 수정 8에서 고쳤다(5절·6절).

정리 후보(검수에서는 읽기만 하고 지우지 않았다). **2026-12-13에 사용자가 전부 삭제로 정해 처리했다.**

- 지움: `build\`의 옛 빌드와 그 앞 판 596개(연결 폴더 12개는 연결만 풀었고 `pandol_overlay`·게임 폴더는 그대로인 것을 확인), 저장소 안 `docs`·`tools`·`reports`의 `.omc`·`__pycache__` 13개, 게임 모듈 폴더의 `.omc` 2곳과 `languages\en\ui.csv.bak`. E 드라이브 여유가 약 490 GB에서 649 GB로 늘었다.
- 남김: 체인이 다시 쓰는 도구 폴더(`I`·`U`·`src`·`*_build`), 도구가 이름을 적은 `fin1`·`fin4b`, `HANDOFF.md` 5절의 남길 것, 저장소 루트의 `.omc`, `final2`의 나머지.
- 못 지움(문서 폴더는 에이전트가 쓰지 못해 탐색기로만 된다): `BLD-X07`의 시험 잔재, `BLD-X08`. 시험 세이브 `sg05`·`sg06`과 병종 공방 `G2T01`~`G2T07`(`pctfshared5`~`9`·`28`·`29.json`)은 게임 안의 삭제 버튼으로도 지울 수 있다.

| ID | 대상 | 주의 |
| --- | --- | --- |
| BLD-X03, PCTF-X06 | 도구 상태 폴더 `.omc` 6곳(저장소 루트, `docs/oso`, `reports`, `tools/pctf`, `tools/wbmerge`, `tools/wbmerge/third_party/wreck`)과 `__pycache__` | git에 추적되지 않는다 |
| BLD-X04 | `build\`의 옛 정리 후보: `rv0_*`~`rv10`, `rv11_bp*`, `rv_old`, `rv_probe`, `full_iso*`, `ui_work*`, `dfes_1`~`dfes_14`, 판정 빌드, `fa1`~`fa3`, `rv12`, `rv12h` | `full_iso*`에는 junction이 있다. 재귀 삭제하면 `pandol_overlay` 원본이 지워지므로 연결부터 `rmdir`로 푼다 |
| BLD-X05, OSX-X03, OSX-X04 | OSO_19~23 작업 폴더: `od1`~`od8`, `od1_probe`, `od1_tests`, `od_impl`, `od_logs`, `od_review`, `gq1`~`gq6`, `gq*_runall`, `gq_fix`, `gq_impl`, `gq_review`, `pk1`, `pk2`, `pk2_runall`, `pk_impl`, `ps1`, `ps_base`, `ch_lay`, `rw_impl`, `rw_review`, `ei1`, 파일 `build\omcs_s5.py` | Antigravity 격리 사본의 리뷰는 `docs/review/antigravity/`에 남아 있다 |
| PF-X07, PTW-X06, UIS-X03 | 옛 빌드: `ptw42_tweaks`·`ptw42_base_txt`·`ptw42_txt`·`ptwfief_full2`·`uis_build`·`qualis_build`·`uisst_txt`·`uisst_base_txt`·`p16_base_txt`·`qst_full`·`qst_full2` | `pctf_build`·`features_build`·`tweaks_build`·`qst_pre15`는 시험 네 개의 기본 입력이라 남긴다 |
| OMCS-X01, DFES-X03 | `build\omcs_p22a`~`omcs_p25b` 등 단계별 빌드, `build\omcs_p*_result.json`, `omcsprobe*.json`, `build\dfes_test.log`·`dfes_test2.log` | |
| 이번 검수의 산출물 | 중간 빌드 `build\fin0`·`fin0_s4`·`fin1`·`fin2`·`fin2b`·`fin3`·`fin3b`·`fin4`·`fin4b`~`fin4d`·`fin6`·`finv1`~`finv5pre`, `build\final`의 캡처·스크립트 | `fin5`·`fin6a`·`fin7`·`ps3`·`ps2\res`·`txt`는 남긴다(`HANDOFF.md` 5절) |
| BLD-X06 | 게임 모듈 폴더의 `.omc\state`(파일 4개)와 `languages\en\ui.csv.bak` | 게임 폴더라 사용자 확인이 필요하다 |
| BLD-X07 | WSE 문서 폴더의 시험 잔재: `dfesprobe1`~`6.json`, `dfesq1`~`9.json`, `omcsprobe.json`·`omcsprobe2`~`13.json`, `omcsp34a.json`·`omcsp34b.json`, `pctfproto.wsedict`, `pctfshared1.json`·`pctfshared2.json`과 `pctfindex.json`의 해당 항목 | 문서 폴더는 에이전트가 쓰지 못해 탐색기로 지워야 한다. `ososet0.json`·`osoexport1.json`·`osopreset.json`의 시험 프리셋은 사용자 것인지 먼저 확인한다 |
| BLD-X08 | WSE2 문서 루트의 `oso_wprobe` 폴더(`module_config.ini`와 빈 `Savegames`) | 문서 폴더 |

## 10. 고치지 않고 둔 것과 기각

| ID | 내용 | 까닭 |
| --- | --- | --- |
| DFES-C06 | 안 쓰는 아이콘 2개 | 지우면 레코드 번호가 바뀐다 |
| DFES-C07 | 국가가 된 적대 세력을 순찰대가 치는 동작 | 원본 동작과 같고, 바꾸려면 설계 결정이 필요하다 |
| OSX-C13 | 치트를 켠 상태에서 순찰대 판정의 연산 수가 큼 | 기본·프리셋 상태에서는 부담이 없고(측정값은 `06_oso_ext/4_RESULT.md` 4절), 고치려면 새 상태가 필요하다 |
| PF-C05(기각) | 야영 행동 메뉴의 선택지가 화면을 넘는다는 지적 | WSE2는 선택지가 넘치면 스크롤 막대를 그린다(게임 캡처로 확인) |
| 화면 지적 기각 | 처음 검수 16건, 재검수 4건 | `10_design/3_PROGRESS.md` 4절·8-2절. 모드의 고유 이름 `pandol`·`Pendor Tweaks`를 원문으로 두는 것 등 |

병종 이름을 한글 12자 이상으로 지으면 목록 버튼을 넘는 것 등 알려진 제한은 `docs/FEATURES.md` 13절에 있다.

검수를 마친 뒤 사용자가 알린 한 건(2026-12-05): 승급 대상이 하나인 PCTF 병종이 주둔군 교환 화면에서 같은 승급 버튼 두 개로 나온다. 2026-11-26의 버튼 정리가 내 부대 보기 창에만 걸려 있어서이고 이번 검수의 수정과는 무관하다. 사용자가 고치라고 한 뒤 조사 중에 마무리를 지시해 고치지 않았다. 조사 기록은 `11_fix/FIX_NOTE_9.md`, 남은 일은 `HANDOFF.md` 7절에 있다.

그 뒤 같은 날 고친 것(설치본이 `build\fin7`에서 `build\fin12`로 바뀜): 교환 화면의 승급 버튼(`FIX_NOTE_9.md` 7절), OSO 개인 기사단 이름 바꾸기(새 기능), 장비 개선 상점에서 빠지던 장비, 보급창고에서 사라졌던 보급 마차, 기존 세이브의 개인 기사단 세력 이름. 내용과 게임 확인은 `HANDOFF.md` 7절 첫 항목. `build\fin12`로 전체 묶음 54건과 pandol 이식 시험이 통과했다. 이 문서의 1~9절 수치는 `fin7` 기준 그대로다.

## 11. 진행에서 틀렸던 것

이 세션이 쓴 지시서의 오류가 12건의 되돌림 가운데 대부분의 원인이었다. 목록은 `11_fix/4_RESULT.md` 4절에 있다(고치기 전부터 참이던 통과 조건, 만족할 수 없는 수치, 미치는 곳 누락, 틀린 전제). 그 밖에 전체 시험을 두 벌 겹쳐 돌려 거짓 실패 세 건을 냈고(버리고 다시 돌림), 처음 화면 검수에서 PCTF 확인 창과 036을 찍지 않아 재검수에서야 지적이 나왔다. 재발을 막는 주의는 `HANDOFF.md` 3절과 8절에 넣었다.

기록으로 남는 것: `develop`에 직접 올라간 문서 커밋 2건(`77febea`, `beb9288`. 이 검수 전의 것, DOC-D19).

## 12. 문서와 git

| 문서 | 내용 |
| --- | --- |
| `docs/final/README.md` | 검수의 계획과 진행 상태 |
| `docs/final/01_pctf`~`09_build_docs` | 단위별 계획·작업·진행·결과 |
| `docs/final/10_design` | 화면 검수: 규칙, 캡처 목록, Antigravity 보고서 원문(`agy/`), 판정, 결과 |
| `docs/final/11_fix` | 수정 지시서·보고서 여덟 벌, 게임 확인 목록, 재확인 기록, 결과, 검수 뒤 보고 한 건의 조사 기록(`FIX_NOTE_9.md`) |
| `docs/FEATURES.md` | 자체 모드의 기능 정의, 알려진 제한, 확인 상태 |
| `README.md`(루트) | 저장소 소개와 문서 안내 |
| `HANDOFF.md` | 지금 상태 기준으로 새로 쓴 인계 문서 |
| `docs/archive/HANDOFF_2026-12-03.md` | 2026-12-03까지의 인계 기록(그때 값 그대로) |
| `games/mount-blade-warband.md` | 게임별 사실(경로, 모드 방식, 알려진 문제. 설치본 이름은 `HANDOFF.md` 1절) |

git: 작업 브랜치 `docs/final-audit`에 수정 브랜치 `fix/final-audit-1`~`8`을 `--no-ff`로 모으고, `docs/final-audit` → `develop` → `main` 순서로 `--no-ff` 병합한 뒤 작업 브랜치를 지웠다. 수정 8은 `docs/final-audit-2`에 `fix/final-audit-9`·`10`을 모아 같은 순서로 병합하고 브랜치를 지웠다. 원격이 없어 푸시와 PR은 없다.

## 출처

- 검수 문서: 이 폴더의 `README.md`, 단위별 `4_RESULT.md`, `10_design/4_RESULT.md`, `11_fix/4_RESULT.md`
- 시험 기록: `build\fin7\logs\summary.txt`, 앞 빌드 `build\fin6a\logs\summary.txt`(git 제외)
- 설치 백업: `backup\final_2026-12-05\manifest.json`, `backup\final_2026-12-05_2\manifest.json`, `backup\final_2026-12-05_3\manifest.json`(git 제외)
- 게임 전후 해시: `build\final\fin5_*_hash.txt`, `build\final\fin6a_*_hash.txt`, `build\final\fin7_*_hash.txt`(git 제외)
- 기준 버전: [Prophesy of Pendor 3.9.5 (Steam Workshop 875202420)](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420), [WSE2](https://wse2.org/)
