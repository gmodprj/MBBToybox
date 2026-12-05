# 수정 작업 결과

Dec 05, 2026 · @claude

최종 검수의 지적을 여덟 벌의 지시서로 하위 작업자에게 넘기고 이 세션이 다시 확인한 결과다. 지시서 여덟 벌이 모두 재확인을 통과해 병합됐고, 최종 빌드 `build\fin7`이 전체 시험 54건을 통과했으며, 게임에 설치해 화면을 확인했다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드 `build\ps3`, 최종 빌드 `build\fin7`(앞 설치본 `build\fin6a`), 기준일 2026-12-05.

## 1. 최종 판정

판정: **통과**.

| 통과 조건 | 결과 |
| --- | --- |
| 지시서마다 커밋 범위·diff·빌드 비교·시험·인접 저장소 확인 | 여덟 벌 모두 통과(`3_PROGRESS.md` 3-1~3-6절, 3-8절, 3-10절) |
| 세이브 호환(기존 레코드의 순서·번호 유지) | 통과. 레코드 수가 달라진 것은 수정 5의 전역 변수 6개(채움 칸을 씀)와 수정 2에서 다시 만든 목록뿐이고, 이름 순서는 그대로다. `build\fin6a`와 `build\fin5`는 `presentations.txt`·`quick_strings.txt`만, `build\fin7`과 `build\fin6a`는 `presentations.txt`만 다르다 |
| 전체 시험 | `build\fin7`에서 54건 통과(한 번의 묶음 실행에서 실패 0건). `test_build_tools.py` 통과. 그 앞 `build\fin6a`에서도 54건 통과(53건은 묶음 실행, 아이콘 시험 1건은 기대값을 고친 뒤 다시 실행) |
| 설치본과 빌드 일치 | 설치 계획을 다시 돌려 차이 0 |
| 게임 확인에서 스크립트 오류 없음 | 세 번의 확인(`build\fin5`, `build\fin6a`, `build\fin7`) 모두 붉은 오류 줄 없음. 세이브 해시는 전후가 같다 |

## 2. 지시서별 결과

| 지시서 | 다룬 것 | 결과 | 되돌린 횟수 |
| --- | --- | --- | --- |
| 1 | 코드 결함 44건 | 44건 수정 | 0 |
| 5 | 남긴 코드 지적 재판정분 31건 + 재확인에서 나온 4건 + 1건 | 36건 수정 | 1(PF-N03) |
| 4 | PCTF·상점·보석 주머니·pandol 기능·Pendor Tweaks·DFES 화면 16건 | 16건 수정, 병종 기본 이름 1,081개 | 1(DSN-34 명세, 병종 기본 이름) |
| 3 | OSO·OMCS 화면 39건 | 38건 수정, 1건은 고칠 문구가 없어 보호 시험만. 추가 작업 6건 | 1(Task 3-A) |
| 2 | 문서 정정 99건 | 96건 수정, 3건은 지시서 6과 최종 문서로 | 0 |
| 6 | 남은 다섯 건 | 5건 수정 | 0 |
| 7 | 재검수의 새 지적 22항목 | 22항목 수정 + 추가 4건(DSN-53 (나)·60의 방법, DSN-64·65), 시험 기대값 1줄, 시험 기본 입력 13개 파일 | 3(Task 7-A·7-B·7-C) |
| 8 | 수정 7 뒤 화면 확인에서 나온 두 건(DSN-66·67) | 2건 수정 + 추가 작업 Task 8-C(시험 기본 입력 13개 파일) | 0 |

고치지 않고 둔 코드 지적은 세 건이다(`3_PROGRESS.md` 2절): DFES-C06, DFES-C07, OSX-C13. 까닭은 단위별 `4_RESULT.md` 4절에 있다.

## 3. 설치

| 때 | 빌드 | 바뀐 파일 | 백업 |
| --- | --- | --- | --- |
| 2026-12-05 04:38 | `build\fin5` | 14개(`conversation`·`menus`·`presentations`·`quick_strings`·`scripts`·`simple_triggers`·`troops`·`variables`.txt, `languages\en`·`ko`의 `dialogs.csv`·`game_menus.csv`·`quick_strings.csv`) | `backup\final_2026-12-05\module` + `manifest.json` |
| 2026-12-05 | `build\fin6a` | 2개(`presentations.txt`, `quick_strings.txt`) | `backup\final_2026-12-05_2\module` + `manifest.json` |
| 2026-12-05 10:12 | `build\fin7` | 1개(`presentations.txt`) | `backup\final_2026-12-05_3\module` + `manifest.json` |

세 번 모두 사용자 확인 뒤에 했다. `module.ini`와 `Resource\`는 건드리지 않았다. 복구는 해당 백업 폴더의 파일을 게임 모듈 폴더(`E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete`)에 되돌려 복사한다. 검수 전 상태(`build\ps3`)로 가려면 첫 폴더의 14개를, 수정 7 전(`build\fin5`)으로 가려면 둘째 폴더의 2개를, 수정 8 전(`build\fin6a`)으로 가려면 셋째 폴더의 1개를 쓴다. 세이브는 건드리지 않았다.

## 4. 미통과와 지시서 오류

세이브 호환 위반이나 범위 위반으로 미통과 판정한 결과는 없다. 같은 작업자에게 되돌린 것은 12건이고 원인은 `3_PROGRESS.md` 4절의 표에 있다. 그 가운데 지시서 쪽 잘못(이 세션이 쓴 글의 오류)은 다음과 같다.

- 통과 조건이 고치기 전부터 참이었던 것: DSN-34, DSN-11, DSN-31의 005·014.
- 적은 수치로는 통과 조건을 만족할 수 없었던 것: DSN-53 (나), DSN-60.
- 방법이나 상태를 담을 곳을 정하지 않은 것: DSN-02, DSN-20, DSN-35의 032.
- 미치는 곳을 빠뜨린 것: DSN-40의 병종 기본 이름, DSN-41의 메뉴 선택지 훅 글, DSN-01의 R061-4, DSN-32의 014·순찰대 칸, 지시서 7 시험 목록의 `test_ui_icons.py`.
- 사실이 틀린 것: PF-C10의 `mode: replace` 쪽, QGP-C02의 셈, DSN-25의 전제(099는 PoP 원본 화면), DOC-N01b의 절 번호, DOC-D20의 근거, DSN-21b(켜기/끄기 항목에 `자동`).
- 갈래를 섞은 것: PF-D09(게임에 나가는 글)를 문서 지적에 넣음.

이 세션의 진행 실수: 전체 시험을 두 벌 겹쳐 돌려 세 건이 거짓 실패로 찍혔다(버리고 한 벌로 다시 돌림, `3_PROGRESS.md` 3-8절). 처음 화면 검수에서 PCTF 확인 창을 OSO의 확인 패널과 같은 부품으로 가정해 찍지 않았고, 036 대신 037을 다시 찍었다. 수정 8의 병합 때는 표준 입력을 읽는 빈 `py` 호출을 명령에 잘못 붙여 대화형 Python이 떴다(병합은 끝나 있었고 프로세스를 멈춤, `3_PROGRESS.md` 3-10절).

## 5. 확인하지 못한 것

- pandol 이식 시험(`test_port_features.py`)은 이 세션이 `build\fin6a`와 `build\fin7`로는 끝까지 돌리지 않았다. 작업자가 `build\fin6`에서 통과시켰고 `fin6` → `fin6a` → `fin7`의 차이(화면 다섯 개)는 그 시험이 보는 단계와 무관하다.
- 묶음 밖 시험 4건(`test_identity`·`test_semantic`·`test_port_items`·`test_port_resources`)은 1~8단계 입력이 있어야 돌아 범위 밖이다.
- 게임에서 보지 못한 화면·상태는 `../COMPLETION.md` 8절.

## 출처

- 재확인 판정과 근거: 이 폴더의 `3_PROGRESS.md`
- 지시서·보고서: `2_WORK.md`의 목록
- 시험 기록: `build\fin7\logs\summary.txt`(앞 빌드 `build\fin6a\logs\summary.txt`), 해시 기록 `build\final\fin5_*_hash.txt`·`fin6a_*_hash.txt`·`fin7_*_hash.txt`(git 제외)
