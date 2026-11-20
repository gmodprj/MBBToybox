# l10n — Warband 모듈 한글화 범위 분석 도구

컴파일 txt에서 엔진이 쓰는 번역 키(`languages/<lang>/*.csv`의 키)와 영문 텍스트를 뽑아, 원본 PoP 3.9.5(B)와 통합 모듈 Complete(C)를 비교한다.
계획과 결과 해석은 `reports/Mount & Blade Warband PoP 한글화 정리 (자료 조사·번역 범위·작업 계획).md`.

실행: `py -I -X utf8 <스크립트>` (Python 3.14 확인). 출력 json은 게임 텍스트 전문을 담으므로 git 제외 경로(`build\l10n\`)에 둔다.

| 파일 | 역할 |
| --- | --- |
| `scan.py <B> <C> <out.json>` | 분류별 키·영문 추출, B 대비 같음·변경·신규·삭제 수와 영단어 수 |
| `classify.py <scan.json> <class.json>` | C의 키마다 B 번역 재사용 가능 여부: `same`(같은 키·같은 영문), `shift`(대화 `.n` 순번만 밀림), `text`(같은 분류의 다른 키에 같은 영문), `need`(새 번역), `stale`(키는 같고 영문이 달라짐 → 그대로 쓰면 오역) |
| `check_csv.py <scan.json> <lang 폴더>...` | 실제 CSV 키와 생성 키 대조(키 규칙 검증용) |
| `volume.py <scan.json> <모듈 languages\en>` | 번역 분량: 분류별 키·고유 문장·영단어, UI csv 줄·단어 |
| `logs/summary_2026-11-20.txt` | 원본 대비 재사용 분류 결과(2026-11-20) |
| `logs/volume_2026-11-20.txt` | 번역 분량(2026-11-20) |

## 키 규칙 (이 도구가 생성하는 키)

| 분류(CSV) | 원본 txt | 키 |
| --- | --- | --- |
| dialogs | `conversation.txt` | `dlga_<입력상태>:<출력상태>`, 같은 키 두 번째부터 `.1`, `.2` … (파일 순서) |
| game_strings / quick_strings | `strings.txt` / `quick_strings.txt` | `str_*` / `qstr_*` |
| game_menus | `menus.txt` | 메뉴 `menu_*`, 옵션 `mno_*` |
| troops / item_kinds | `troops.txt` / `item_kinds1.txt` | `trp_*`·`trp_*_pl`, `itm_*`·`itm_*_pl` |
| parties / party_templates / factions | 각 txt | `p_*` / `pt_*` / `fac_*` |
| quests / info_pages / skills | 각 txt | `qst_*`·`qst_*_text`, `ip_*`·`ip_*_text`, `skl_*`·`skl_*_desc` |

- `{!}`로 시작하는 텍스트는 번역 대상이 아니라 제외한다.
- 검증(2026-11-20): PoP 3.9.5 동봉 `ru`·`cns` CSV 키가 생성 키(B)에 거의 전부 포함(차이는 `game_menus`의 `*_door` 등 일부). `de`는 Native 기반 옛 번역이라 불일치가 많다.
- `ui.csv`·`uimain.csv`·`hints.csv`는 txt가 아니라 `languages/en`에서 직접 비교한다.
