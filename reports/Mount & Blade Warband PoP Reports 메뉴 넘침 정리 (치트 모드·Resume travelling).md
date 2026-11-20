# Mount & Blade Warband PoP Reports 메뉴 넘침 정리 (치트 모드·Resume travelling)

Nov 20, 2026 · @claude

통합 모듈 `Prophesy of Pendor Complete`에서 치트 모드를 켜면 Reports 메뉴의 마지막 옵션 `Resume travelling`이 화면 밖으로 밀려 메뉴를 나갈 수 없던 문제를, 아래쪽 보고서 5개를 하위 메뉴 `More reports...`로 옮겨(표시 17 → 13개, 삭제된 항목 없음) 고쳤다. 머리글 빈 줄 제거(1차)만으로는 해결되지 않았다(게임 확인). 원인은 Immersive Pendor 0.45b 원본(병합과 무관).

## 환경

| 항목 | 내용 |
| --- | --- |
| 기준점 | Mount & Blade: Warband 1.174 (Steam) + Prophesy of Pendor 3.9.5 (Workshop 875202420), 로더 없음, 기준일 2026-11-20 |
| 모듈 | `Modules\Prophesy of Pendor Complete` (PoP 3.9.5 + Al-Aziz 1.5 + Immersive Pendor 0.45b + Pendor Enhanced 1.0 + 위키 트윅) |
| 설정 | 치트 모드 ON(`rgl_config.txt`의 `cheat_mode = 1`) |

## 증상

- 재현: 치트 모드 ON → 월드맵 → Reports. 옵션 목록 맨 아래 `Resume travelling`이 보이지 않아 메뉴를 빠져나갈 수 없음.
- 치트 모드 OFF에서는 `Resume travelling`이 보임.
- 오류 메시지 없음. `rgl_log.txt`(2026-11-20 16:22 종료분)에도 관련 오류 없음.

## 원인

| 버전 | Reports 옵션 수 | 치트 모드에서 표시 |
| --- | --- | --- |
| PoP 3.9.5 원본 | 16 | 16 |
| Immersive Pendor 0.45b | 17 (`View enterprise report` 추가) | 17 |
| 통합 모듈 | 17 (Immersive와 동일) | 17 |

- 옵션 2개(`Cheat: Faction orders`, `NPC status check`)는 치트 모드에서만 보인다.
- Warband 게임 메뉴는 머리글 텍스트 아래에 옵션을 그리며 스크롤이 없다. Reports 머리글은 10줄이고 그중 3줄이 빈 줄(`^_^`, `^^` 두 번)이라, 17개가 모두 보이면 마지막 옵션이 화면 밖으로 나간다.
- 메뉴 크기·간격은 엔진 고정값이다(`game_variables.txt`에 해당 항목 없음). 영어 언어 파일에 메뉴 텍스트 재정의(`game_menus.csv`)도 없어 `menus.txt`의 텍스트가 그대로 쓰인다.

## 조치

| 순서 | 대상 | 작업 | 위치 | 결과 |
| --- | --- | --- | --- | --- |
| 1 | `menus.txt` | 백업 | `backup\complete_postfix_2026-11-20\menus.txt` | 해시 일치 |
| 2 | `menu_reports` 머리글 | 빈 줄 3개 제거(`^_^`→`^`, `^^`→`^`) — 표시 정보·옵션 개수·순서 그대로 | 모듈 `menus.txt` | 10줄 → 7줄, 변경 줄 1개, 토큰 수 동일 |
| 3 | 정적 검증 | `validate.py` | 모듈 | 오류 0, 경고 0 |
| 4 | 빌드 반영 | `tools\wbmerge\postfix.py`(FIX-1)를 `tools\build_complete.ps1` 4b 단계로 추가 | 저장소 | 재빌드 시 자동 적용, 재실행해도 결과 같음 |
| 5 | 게임 확인(1차) | 치트 모드 ON에서 Reports | 게임 | **여전히 잘림** — 머리글 축소로는 부족(옵션 수 자체가 표시 한계 초과) |
| 6 | `menus.txt` | 백업(1차 수정 상태) | `backup\complete_postfix_2026-11-20\menus_after_fix1.txt` | 보관 |
| 7 | `menu_reports` 분할(FIX-2) | 세력 관계·동료 임무·영주 목록·구애 관계·Pendor 지도 5개를 새 메뉴 `menu_reports_more`(메뉴 목록 끝, #383)로 이동, 그 자리에 `More reports...`, 새 메뉴에 `Go back`. 옮긴 옵션 코드는 그대로 | 모듈 `menus.txt` | Reports 17 → 13개(치트 ON 기준), 하위 메뉴 6개. 정적 검증 오류 0 |
| 8 | 빌드 반영 | `postfix.py` FIX-2 추가(재실행 시 건너뜀) | 저장소 | 사본 검증본과 모듈 결과 해시 동일 |
| 9 | 게임 확인(2차) | 치트 ON에서 Reports 13개와 `Resume travelling`, `More reports...` → 5개 + `Go back` | 게임 | **OK** — 사용자 확인(2026-11-20): 치트 ON에서 전 항목 표시 |

복구: 원본은 `backup\complete_postfix_2026-11-20\menus.txt`, 1차 수정 상태는 `menus_after_fix1.txt`. 원하는 파일을 모듈 폴더에 `menus.txt`로 복사. 새 메뉴는 목록 끝에 추가돼 기존 메뉴 번호가 바뀌지 않는다(세이브 영향 없음으로 판단, 미확인).

## 재발 방지

- 같은 원인 후보: 캠프 메뉴(`menu_camp`) 옵션이 원본 13 → 통합 19개(대부분 조건부). 게임에서 넘침 여부 확인 필요(미확인).
- `games/mount-blade-warband.md` 알려진 문제에 반영.

## 출처

- [Immersive Pendor – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6794)
- [Prophesy of Pendor 3.9.5 – Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)
- 로컬: 모듈 `menus.txt`, 워크숍 원본 `menus.txt`, `build\I\menus.txt`, `rgl_log.txt`
