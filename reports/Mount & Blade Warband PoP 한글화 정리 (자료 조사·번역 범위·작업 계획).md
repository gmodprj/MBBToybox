# Mount & Blade Warband PoP 한글화 정리 (한글패치·누락 분석·작업 계획)

Nov 20, 2026 · @claude

> 2026-11-23 이후 실제 한글화는 로컬 `pandol` 번역을 재사용하는 방식으로 대체됐다. 현재 상태는 `reports/Mount & Blade Warband PoP pandol 한글화·아이템 이관 정리 (반영·누락·스킬 계획).md`를 따른다.

설치된 `Prophesy of Pendor Complete`(PoP 3.9.5 + Immersive Pendor 0.45b + Al-Aziz 1.5 + Pendor Enhanced 1.0 + 위키 트윅)에 쓸 한글화 자료를 국내외에서 조사하고, 번역 키 2.0만 개를 원본 PoP와 대조해 반영·누락 범위와 작업 계획을 정리했다. 쓸 수 있는 한글화는 네이버 M&B 공식 카페의 본체·PoP 3.9.5 한글패치와 한글 폰트뿐이며(서브모드 한글화는 국내외 모두 없음), 그 패치가 원본 키를 전부 번역했다고 해도 Complete에서 **1.1천 키(영단어 1.2만)가 새로 번역해야 할 몫**으로 남는다.

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 빌드 | Mount & Blade: Warband 1.174 (Steam, 로컬 `rgl_log.txt`) |
| 대상 모듈 | `Modules\Prophesy of Pendor Complete` — 구성은 `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md` |
| 비교 기준(B) | [Prophesy of Pendor 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) 창작마당 원본 (`workshop\content\48700\875202420`) |
| 로더·프레임워크 | 없음. WSE2 미사용(WSE2에서 펜도르 한글이 깨진다는 커뮤니티 보고 있음) |
| 현재 언어 상태 | 게임 루트 `languages`에 `ko` 없음, 모듈 `languages` 11종(cns·cnt·cz·de·en·es·fr·hu·pl·ru·tr)에 `ko` 없음, 모듈 폰트는 영문 폰트(`OPTIONAL_FONT_ENG`) |
| 분석 도구 | 저장소 `tools/l10n/`(이번에 추가). 결과 `tools/l10n/logs/summary_2026-11-20.txt` |
| 기준일 | 2026-11-20 |

표의 "키"는 엔진이 `languages/<언어>/*.csv`에서 찾는 번역 키 하나(대사 한 줄, 병종 이름 하나 등)를 뜻한다. 버전·게시일은 각 게시글 기준이며, 네이버 카페 원문은 이번 작업에서 열람하지 못했다(아래 "확인하지 못한 것").

## 한글화 자료 — 국내

출처 등급: 네이버 카페 배포본은 A(배포처)이지만 본문을 직접 확인하지 못해 내용은 DC 갤러리·나무위키(C)를 통한 간접 확인이다.

| 자료 | 버전 | 다운로드 | 내용 |
| --- | --- | --- | --- |
| [펜도르의 예언 3.9.5 한국어 패치](https://cafe.naver.com/warband/243351) (M&B 공식 카페) | 3.9.5용(게시일 미확인, 2020-08 이전) | 미확인 | PoP 3.9.5 CSV 번역으로 추정. 간편 설치기(.exe) 형태. 설치기 옵션 "중립영웅 지도 표시"는 버전이 다르면 오류를 내므로 끄고 설치하라는 보고 다수. 소문·동료 회화·알림판(기사단 역사·캐릭터 정보)·사교도 은거지 등 일부는 영어로 남는다는 보고 다수. 카페 가입 필요 |
| [네이티브 100% 한국어 패치](https://cafe.naver.com/warband/243344) (M&B 공식 카페) | 미확인 | 미확인 | 본체(루트 `languages\ko`) 한글화. PoP 한글패치만 넣으면 메인 화면·설정 메뉴가 영어로 남는다는 보고 → 함께 필요한 것으로 보임 |
| [한글 폰트 <모든 시리즈 호환>](https://cafe.naver.com/warband/222155) (M&B 공식 카페) | 미확인 | 미확인 | 폰트 설치기. 결과물은 `Data\font_data.xml` + `Textures\font.dds` 한 쌍(나눔고딕EB 추천). 루트와 각 모듈 폴더에 넣거나, `Data\languages\ko`·`Textures\languages\ko`에 넣는 방식 안내([적용 방법 – DC](https://gall.dcinside.com/mandb/14502)) |
| [펜도르의 예언 3.9.5 중립 세력 표시](https://cafe.naver.com/warband/244928) (M&B 공식 카페) | 3.9.5용 | 미확인 | 지도에 중립 세력 표시. **txt 교체형으로 보여 Complete에는 쓰지 않는다**(아래 "적용 계획") |
| [한글화 총정리](https://cafe.naver.com/warband/232976) (M&B 공식 카페) | — | — | 카페의 한글화 목록 글 |

- 위 링크 모음의 출처: [M&B 정보 총정리 글 <구작> – DC 마운트 앤 블레이드 마이너 갤러리](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=14322) (2020-03-16).
- **주의: 위 카페 게시글 주소는 2020년 DC 글에 적힌 옛 주소다. 2026-11-20 사용자 확인 결과 열리지 않는다(삭제·이동 또는 주소 변경으로 추정, 원인 미확인).** 현재 게시글은 카페 안에서 제목("펜도르의 예언 3.9.5 한국어 패치", "네이티브 100% 한국어 패치", "한글 폰트")으로 다시 찾아야 한다. 나무위키 현재판에도 대체 주소는 없다.
- 2023~2026년 DC 질문글의 답은 모두 "네이버 카페에서만 구할 수 있다"이며, 2022-09에는 "카페에서도 안 된다"는 댓글도 있다(커뮤니티 의견, 현재 다운로드 가능 여부 미확인).
- 나무위키: 한글패치는 번역팀 없이 몇몇 유저가 진행해 미번역·오역이 있고 점차 개선 중이라고 적혀 있음. 공식 카페 번역 관례(예: Fierdsvain → "파이어즈베인")가 국내 표기로 굳어 있음.

## 한글화 자료 — 해외·서브모드

| 대상 | 결과 |
| --- | --- |
| Immersive Pendor 0.45b | 한글화 없음(국내 검색·[GitHub README](https://github.com/aroktherevenger/Immersive-Pendor-Beta) 확인). 다른 언어 번역도 찾지 못함 |
| The Complete Arsenal of Al-Aziz 1.5 | 한글화 없음 |
| Pendor Enhanced 1.0 | 한글화 없음 |
| Nexus Mods `mbwarband` "korean" 검색 | 5건 모두 한국 갑옷·무기 모델, 번역 아님 (2026-11-20) |
| [Warband Mod Localizer](https://www.nexusmods.com/mbwarband/mods/6168) | 0.6 (2017-06-14), 다운로드 554 (2026-11-20). txt → CSV 추출, 번역된 CSV를 템플릿으로 다른 CSV 재작성. 이번 계획에서는 같은 일을 하는 자체 도구(`tools/l10n/`)를 써서 필요 없음 |

## 반영·누락 분석

방법: `tools/l10n/scan.py`로 B·C의 컴파일 txt에서 번역 키와 영문을 뽑고, `classify.py`로 C의 키마다 B 번역을 그대로 쓸 수 있는지 분류했다. 키 생성 규칙은 PoP 동봉 `ru`·`cns` CSV와 대조해 확인했다(생성 키에 거의 전부 포함).

### 분류별 결과 (C 기준, 2026-11-20)

| 분류 | C 키 | 그대로 반영 | 재매칭으로 반영 | 새 번역 필요 | 그중 영문 변경(오역 위험) | 새 번역 영단어 |
| --- | --- | --- | --- | --- | --- | --- |
| 대사 (dialogs) | 4.4천 | 4.0천 | 33 | 368 | 21 | 5.8천 |
| 문자열 (game_strings) | 4.7천 | 4.7천 | 0 | 64 | 1 | 948 |
| 빠른 문자열 (quick_strings) | 3.0천 | 2.9천 | 0 | 58 | 1 | 889 |
| 메뉴 (game_menus) | 1.7천 | 1.4천 | 5 | 268 | 3 | 3.2천 |
| 병종 (troops) | 2.3천 | 2.2천 | 8 | 114 | 104 | 254 |
| 아이템 (item_kinds) | 3.3천 | 3.1천 | 0 | 182 | 0 | 660 |
| 퀘스트 (quests) | 88 | 74 | 0 | 14 | 3 | 51 |
| 파티 템플릿 | 158 | 157 | 0 | 1 | 0 | 2 |
| 파티·세력·정보·스킬 | 391 | 391 | 0 | 0 | 0 | 0 |
| **합계** | **2.0만** | **1.9만 (94.5%)** | **46** | **1.1천 (5.3%)** | **133** | **1.2만** |

- "그대로 반영": 키와 영문이 원본과 같다 → 원본용 한글패치의 번역이 그대로 맞는다. **단, 한글패치가 그 키를 실제로 번역했을 때만**이다. 패치 자체가 일부 미번역(소문·동료 회화·정보 페이지 등)이므로 실제 반영률은 이보다 낮다. 패치 파일을 받으면 같은 도구로 실측한다.
- "재매칭으로 반영": 같은 영문이 다른 키에 있다. 대사 키는 같은 상태쌍 안에서 `.1`·`.2` 순번이 붙는데, Immersive가 대사를 중간에 끼워 넣어 순번이 밀린 경우(11)와 같은 문장이 다른 키에 있는 경우(35)다. 번역을 키가 아니라 **영문 기준으로 다시 붙여야** 한다.
- "영문 변경(오역 위험)": 키는 그대로인데 내용이 바뀌었다. 한글패치를 그대로 덮으면 **틀린 한국어가 나온다**. 예: 병종 104개는 Immersive 병종 재조정으로 이름이 바뀜(`Mercenary Warrior` → `Mercenary Heavy Infantry`), 대사 `dlga_village_elder_talk:close_window`는 원본 "Leave."였던 키가 이제 물품 배달 대사를 가리킴, 동료 외교 결과의 휴전 기간(40일 → 20일). 이 키들은 패치 번역을 버리고 새로 번역해야 한다.
- 원본에서 사라진 키 8개(대사 3, 메뉴 4, 빠른 문자열 1)는 써도 무해하다(엔진이 찾지 않음).

### 새 번역이 필요한 내용 (출처 모드별 직접 분류)

출처 판정: 새 번역 키의 영문이 I 조립본(`build\I`: 원본+Al-Aziz+Immersive)과 U 조립본(`build\U`: 원본+Enhanced+위키 트윅) 중 어디에 같은 값으로 있는지로 나눴다(`tools/l10n/scan.py`를 각 조립본에 실행).

| 출처 | 키 | 영단어 | 대상 | 예 |
| --- | --- | --- | --- | --- |
| Immersive Pendor (I에만) | 732 | 9.5천 | 동료 퀘스트 대사·퀘스트명(Leslie·Rayne·Ansen·Diev·Alyssa·Roland 등), 이벤트·무작위 이벤트 메뉴(`evt_` 138, `random_` 45), Freelancer(`fl_` 26), 설정 메뉴(`ip_` 27), 외교 문자열(`diplo_`), 영지 사업 보고서, 마을 물품 배달 퀘스트, 신규 병종 이름(Noldor·어부·대장장이·사냥꾼·보안관), 바뀐 병종 이름 104, 화기(`itm_matchlock*`·`itm_blunderbuss*`) | `qst_ansen_falcon_arc` "The Falcon's First Squire" |
| Al-Aziz (I·U 양쪽 — Enhanced도 같은 룬 장비를 동봉) | 259 | 1.6천 | 룬 장비 아이템 이름 156(Strange/Ruby/Emerald/Sapphire/Ebony… Rune 계열), 룬 각인 등 공통 대사 99, 문자열 4 | `itm_sapphire_rune_dagger` |
| Pendor Enhanced·위키 트윅 (U에만) | 75 | 668 | 기사단 개편·원격 영지 개선·영주 장비 열람 등 대사 66(`pop_`·`order_`·`member_`), 메뉴 2, 빠른 문자열 7 | — |
| 통합 후처리 (어느 쪽에도 없음) | 3 | 24 | Reports 하위 메뉴 분할(FIX-2)로 생긴 메뉴 문구 | `mno_more_reports` "More reports..." |
| UI | 1 | 2 | 모듈 `languages\en\ui.csv`의 추가 1줄 `ui_troop_upgrades`(Troop Tree) | — |

CSV 키 합계는 732 + 259 + 75 + 3 = 1,069로 위 "새 번역 필요"와 같다(UI 1줄은 CSV 밖이라 별도).

## 적용 계획

원칙: 게임 txt는 건드리지 않고 **언어 파일만 추가**한다. 한국어 CSV가 없는 키는 엔진이 txt의 영문을 보여 주므로, 확실히 맞는 번역만 넣고 나머지는 비워 두면 "영어로 남을 뿐 틀리지는 않는" 상태가 된다.

| 단계 | 할 일 | 주체 | 결과물 |
| --- | --- | --- | --- |
| P0 자료 확보 | 네이버 카페(가입 필요)에서 위 3개(본체 한국어 패치, PoP 3.9.5 한국어 패치, 한글 폰트)를 카페 내 검색으로 찾아(옛 주소는 열리지 않음) 받아 저장소 `download\ko\`에 둔다. 설치기(.exe)라면 게임 폴더가 아니라 빈 폴더(`download\ko\<자료명>\`)를 설치 위치로 지정하고, "중립영웅 지도 표시" 옵션은 끈다 | 사용자(카페 로그인은 사용자 계정) | `download\ko\` |
| P1 패치 분석 | 패치 구성 확인: `languages\ko\*.csv`, txt 교체 여부, 폰트 위치, 인코딩(BOM)·`lockitver` 헤더. B 키 대비 패치의 실제 번역률 실측(`check_csv.py`) | AI | 분석 결과(이 문서 갱신) |
| P2 한국어 CSV 조립 | `classify.py` 결과로 C용 `ko` CSV 생성: same → 패치 번역, shift/text → 영문 일치 번역 재매칭, stale·need → 비움(영문 표시). `ui.csv`는 본체 패치 것 + `ui_troop_upgrades` | AI | `build\ko\languages\ko\` |
| P3 폰트 | 영문 폰트를 유지하려고 언어별 폰트 경로 사용: 모듈 `Data\languages\ko\font_data.xml` + `Textures\languages\ko\font.dds`. 모듈 수준 언어별 폰트를 엔진이 읽는지는 미확인 → 안 되면 모듈 `Data\font_data.xml`·`Textures\font.dds`를 한글 폰트로 교체(영문 폰트 원본은 `build\I`에 있음) | AI(파일 변경은 사용자 확인 후) | 모듈 폰트 |
| P4 설치 | 백업 후 `Modules\Prophesy of Pendor Complete\languages\ko\` 추가, 게임 루트 `languages\ko\` 추가(본체 패치). txt·기존 언어 폴더는 바꾸지 않음 | AI(사용자 확인 후) | 작업 기록 |
| P5 빌드 통합 | `tools\build_complete.ps1`에 한국어 단계(선택)를 넣어 재빌드 때도 같은 결과가 나오게 함 | AI | 스크립트 |
| P6 검증 | 게임 설정에서 언어 Korean 선택 → 메인 화면·캐릭터 생성·마을·영주 대화·Reports 메뉴·Immersive 동료 퀘스트(영문 표시 기대)·바뀐 병종 이름(영문 표시 기대) 확인, 종료 후 `rgl_log.txt` | 사용자 실행 + AI 로그 확인 | 검증 결과 |

백업·복구(P4): 추가만 하므로 `languages\ko\` 폴더와 폰트 파일을 지우면 원래대로 돌아간다. 폰트를 교체하는 경우 기존 `font_data.xml`·`font.dds`를 `backup\ko_font_<날짜>\`에 먼저 복사한다. 언어 설정은 게임 옵션에서 English로 되돌린다.

## 한글화 작업 계획 (누락분 번역)

대상: P2에서 비어 있는 키 = 새 번역 1.1천 키(영단어 1.2만, 영문 6.5만 자) + 한글패치 자체의 미번역 키(P1에서 실측). 우선순위는 화면에 자주 보이고 짧은 것부터.

| 묶음 | 대상 | 규모 | 비고 |
| --- | --- | --- | --- |
| T1 이름류 | 병종 114(바뀐 이름 104 포함), 아이템 182, 퀘스트 14, 파티 템플릿 1 | 311키, 영단어 967 | 용어집이 품질을 좌우 — 원본 패치에서 고유명사(세력·지명·기사단·종족) 영↔한 대응을 먼저 추출 |
| T2 시스템 문자열 | game_strings 64, quick_strings 58, ui 1 | 123키, 영단어 1.8천 | `{s1}`·`{reg0}`·`{he/she}`·`^`(줄바꿈)·`%s` 자리표시자 보존 |
| T3 메뉴 | 이벤트·무작위 이벤트·Freelancer·설정 메뉴 268 | 영단어 3.2천 | 메뉴는 스크롤이 없어 넘치면 옵션이 잘림(이전 Reports 메뉴 문제) → 옵션 문구는 원문 길이 이하로 |
| T4 대사 | Immersive 동료 퀘스트·Al-Aziz 룬 각인·외교 대사 368 | 영단어 5.8천 | PoP 고어체(thee/thy)는 한국어 존대·하대 체계로 화자별 일관 |
| T5 패치 미번역분 | 소문·동료 회화·정보 페이지 등 | 미확인(P1 실측) | 분량이 크면 사용자와 범위 재협의 |

작업 방식:
1. 용어집: 원본 패치 CSV와 원본 영문을 같은 키로 맞춰 고유명사 대응표를 자동 추출하고, 국내 관례 표기(나무위키·카페)와 어긋나는 것만 사람이 정한다.
2. 번역: 묶음 단위로 AI 초벌 번역 → `build\ko\work\<묶음>.csv`(키|영문|한국어). 원본 패치 번역이 있는 비슷한 문장은 참고 예시로 함께 둔다.
3. 자동 검사: 자리표시자 집합 일치, `|` 문자·줄바꿈 없음, 빈 번역 없음, 메뉴 옵션 길이, UTF-8 인코딩.
4. 반영: 검사를 통과한 묶음만 P2 CSV에 합치고 재설치 → 게임에서 해당 장면 확인(사용자).
5. 기록: 묶음별 키 수·검사 결과를 `tools/l10n/logs/`에 남긴다.

## 설치 시 참고

- **공유 금지**: 한글패치는 카페 번역자들의 작업물이고, Immersive README는 허락 없는 재사용·재업로드를 금지한다. 조립한 한국어 파일과 번역 결과는 개인용으로만 쓰고 배포하지 않는다.
- **txt 교체형 옵션 금지**: "중립영웅 지도 표시"·"중립 세력 표시"처럼 txt를 덮는 옵션은 Complete의 병합 txt를 원본 기준으로 되돌려 Immersive·Enhanced 기능을 깨뜨린다. 언어 CSV와 폰트만 쓴다.
- **3.9.4 패치 주의**: 3.9.4용 한글패치를 3.9.5에 쓰는 사례가 있으나 오류 보고가 있다. 3.9.5용인지 파일에서 확인한다(`lockitver` 번호 등).
- **WSE2와 함께 쓰지 않음**: WSE2에서 펜도르 한글이 이상하게 나온다는 보고(커뮤니티 의견). 현재 구성은 WSE2를 쓰지 않는다.
- **세이브**: 언어 파일은 표시만 바꾸므로 세이브와 무관한 것으로 보인다(미확인 — 기존 세이브로 언어 전환 확인 필요).
- **Steam 업데이트**: 창작마당 PoP가 갱신돼 Complete를 다시 빌드하면 키가 바뀔 수 있다 → `scan.py`·`classify.py`를 다시 돌려 차이를 확인한다.

## 확인하지 못한 것

| 항목 | 상태와 사유 |
| --- | --- |
| 네이버 카페 게시글 본문(버전·게시일·파일 구성·재배포 조건·현재 다운로드 가능 여부) | 미확인 — 옛 주소(243344·243351·222155)는 사용자 확인 결과 열리지 않음(2026-11-20). 이 작업 환경에서 `cafe.naver.com`이 브라우저 창·웹 가져오기·curl 모두 차단됨(2026-11-20 실측). 카페 가입·로그인도 필요 |
| 한글패치의 실제 번역률 | 미확인 — 파일 확보 후 `check_csv.py`로 실측 |
| 모듈 폴더의 언어별 폰트(`Data\languages\ko`) 인식 | 미확인 — 게임 루트에는 `Data\languages\cns`·`cnt` + `Textures\languages\cns`·`cnt` 구조가 실제로 있음(로컬 확인). 모듈 수준은 DC 안내(C등급)뿐 |
| 선택 언어 저장 위치 | 미확인 — 문서 폴더(`OneDrive\문서\Mount&Blade Warband`)에 현재 `language.txt` 없음(영어 기본). 언어 변경 후 확인 |

## 출처

- [Prophesy of Pendor 3.9.5 – Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)
- [Immersive-Pendor-Beta README – GitHub](https://github.com/aroktherevenger/Immersive-Pendor-Beta)
- [Warband Mod Localizer – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6168)
- [Mount & Blade: Warband "korean" 검색 – Nexus Mods](https://www.nexusmods.com/games/mbwarband/mods?keyword=korean)
- [펜도르의 예언 3.9.5 한국어 패치 – 네이버 M&B 공식 카페](https://cafe.naver.com/warband/243351) (본문 미열람)
- [네이티브 100% 한국어 패치 – 네이버 M&B 공식 카페](https://cafe.naver.com/warband/243344) (본문 미열람)
- [한글 폰트 <모든 시리즈 호환> – 네이버 M&B 공식 카페](https://cafe.naver.com/warband/222155) (본문 미열람)
- [M&B 정보 총정리 글 <구작> – DC 마운트 앤 블레이드 마이너 갤러리](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=14322)
- [한글 폰트 적용 방법 – DC 마운트 앤 블레이드 마이너 갤러리](https://gall.dcinside.com/mandb/14502)
- [펜도르 3.9.5 한글패치 질문드립니다 – DC 마운트 앤 블레이드 마이너 갤러리](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=105844)
- [워밴드 펜도르의 예언 3.9.5 한글패치 하는법좀 알려줘 – DC 마운트 앤 블레이드 마이너 갤러리](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=149215)
- DC 마운트 앤 블레이드 마이너 갤러리 "펜도르 한글"·"펜도르 한패" 검색 결과 질문글(2018~2026, 예: [#13608](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=13608), [#3325](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=3325), [#165482](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=165482), [#167056](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=167056), [#107363](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=107363))
- [마운트 앤 블레이드/MOD/펜도르의 예언 – 나무위키](https://namu.wiki/w/%EB%A7%88%EC%9A%B4%ED%8A%B8%20%EC%95%A4%20%EB%B8%94%EB%A0%88%EC%9D%B4%EB%93%9C/MOD/%ED%8E%9C%EB%8F%84%EB%A5%B4%EC%9D%98%20%EC%98%88%EC%96%B8)
- 로컬: `tools/l10n/logs/summary_2026-11-20.txt`, 게임 루트 `Data\languages`·`Textures\languages`, 모듈 `languages\`
