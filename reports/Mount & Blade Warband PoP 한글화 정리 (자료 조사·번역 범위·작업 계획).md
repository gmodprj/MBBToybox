# Mount & Blade Warband PoP 한글화 정리 (자료 조사·번역 범위·작업 계획)

Nov 20, 2026 · @claude

설치된 `Prophesy of Pendor Complete`(PoP 3.9.5 + Immersive Pendor 0.45b + Al-Aziz 1.5 + Pendor Enhanced 1.0 + 위키 트윅)에 쓸 한글화 자료를 국내외에서 조사했다. 쓸 수 있는 자료가 없어(네이버 카페 배포 글은 사용자 확인 결과 없음, 서브모드 한글화는 국내외 모두 없음) **영문 원문부터 직접 번역**하는 계획으로 정했다. 번역 대상은 키 2.0만 개(중복 제외 문장 1.7만, 영단어 23.8만)와 UI 파일 900줄(영단어 4.2천)이며, 한글 폰트도 이 PC에 설치된 Noto Sans KR로 직접 만든다.

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 빌드 | Mount & Blade: Warband 1.174 (Steam, 로컬 `rgl_log.txt`) |
| 대상 모듈 | `Modules\Prophesy of Pendor Complete` — 구성은 `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md` |
| 비교 기준 | [Prophesy of Pendor 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) 창작마당 원본 (`workshop\content\48700\875202420`) |
| 로더·프레임워크 | 없음. WSE2 미사용(WSE2에서 펜도르 한글이 깨진다는 커뮤니티 보고 있음) |
| 현재 언어 상태 | 게임 루트 `languages`·모듈 `languages`(11종) 모두 `ko` 없음. 모듈 폰트는 영문 폰트(`OPTIONAL_FONT_ENG`, DXT5 2048×1024) |
| 작업 도구 | 저장소 `tools/l10n/`(키 추출·분량 산정), Python 3.14 + Pillow 12.1.1(폰트 아틀라스·DXT3 DDS 저장 확인) |
| 폰트 원본 | `C:\Windows\Fonts\NotoSansKR-VF.ttf` (이 PC에 설치됨, SIL OFL — 개인 사용·변형 허용) |
| 기준일 | 2026-11-20 |

"키"는 엔진이 `languages\<언어>\*.csv`에서 찾는 번역 단위 하나(대사 한 줄, 병종 이름 하나 등)다. CSV에 없는 키는 txt의 영문이 그대로 표시되므로, 번역은 묶음 단위로 나눠 넣어도 게임이 깨지지 않는다.

## 한글화 자료 조사 결과

### 국내

| 자료 | 버전 | 다운로드 | 내용 |
| --- | --- | --- | --- |
| 펜도르의 예언 3.9.5 한국어 패치 (네이버 M&B 공식 카페) | 3.9.5용 | 없음 | 2020년 DC 정리 글에 카페 주소가 있었으나 열리지 않고, 카페 안 검색에서도 게시글 없음(사용자 확인, 2026-11-20) |
| 네이티브 100% 한국어 패치 (같은 카페) | 미확인 | 없음 | 위와 같음 |
| 한글 폰트 <모든 시리즈 호환> (같은 카페) | 미확인 | 없음 | 위와 같음. 커뮤니티 안내로는 결과물이 `font_data.xml` + `font.dds` 한 쌍([적용 방법 – DC](https://gall.dcinside.com/mandb/14502)) |

- 2023~2026년 DC 질문글의 답은 모두 "네이버 카페에서만 구할 수 있다"였고, 2022-09에 이미 "카페에서도 안 된다"는 댓글이 있었다(커뮤니티 의견).
- 커뮤니티가 남긴 참고 정보: 옛 PoP 한글패치도 소문·동료 회화·정보 페이지 일부가 미번역이었고, 국내 표기 관례가 있다(예: Fierdsvain → "파이어즈베인", Noldor → "놀도르"; [나무위키](https://namu.wiki/w/%EB%A7%88%EC%9A%B4%ED%8A%B8%20%EC%95%A4%20%EB%B8%94%EB%A0%88%EC%9D%B4%EB%93%9C/MOD/%ED%8E%9C%EB%8F%84%EB%A5%B4%EC%9D%98%20%EC%98%88%EC%96%B8)). 이 표기 관례는 용어집에 반영한다.

### 해외·서브모드

| 대상 | 결과 |
| --- | --- |
| Immersive Pendor 0.45b | 한글화 없음([GitHub README](https://github.com/aroktherevenger/Immersive-Pendor-Beta) 포함 확인). 다른 언어 번역도 찾지 못함 |
| The Complete Arsenal of Al-Aziz 1.5 | 한글화 없음 |
| Pendor Enhanced 1.0 | 한글화 없음 |
| Nexus Mods `mbwarband` "korean" 검색 | 5건 모두 한국 갑옷·무기 모델, 번역 아님 (2026-11-20) |
| [Warband Mod Localizer](https://www.nexusmods.com/mbwarband/mods/6168) | 0.6 (2017-06-14), 다운로드 554 (2026-11-20). txt → CSV 추출 도구. 같은 일을 자체 도구(`tools/l10n/`)로 하므로 쓰지 않음 |

## 번역 범위

`tools/l10n/scan.py`(키·영문 추출)와 `volume.py`(분량)로 Complete를 측정했다(`tools/l10n/logs/volume_2026-11-20.txt`). 키 생성 규칙은 PoP 동봉 `ru`·`cns` CSV와 대조해 확인했다.

| 분류 | 키 | 고유 문장 | 영단어(고유) | 내용 |
| --- | --- | --- | --- | --- |
| 문자열 (game_strings) | 4.7천 | 4.7천 | 11.1만 | 시스템 메시지, 소문, 영주·동료 소개, 기사단·세계관 설명 |
| 대사 (dialogs) | 4.4천 | 3.7천 | 6.4만 | 영주·동료·상인·퀘스트 대화 |
| 빠른 문자열 (quick_strings) | 3.0천 | 3.0천 | 3.3만 | 화면 표시 문구(설정·보고서·이벤트 안내) |
| 메뉴 (game_menus) | 1.7천 | 1.5천 | 1.1만 | 마을·성·캠프·이벤트 메뉴와 선택지 |
| 정보 페이지 (info_pages) | 24 | 24 | 9.0천 | 펜도르 역사·기사단·건물 참고서(긴 글) |
| 아이템 (item_kinds) | 3.3천 | 1.6천 | 4.9천 | 장비 이름(단수·복수) |
| 병종 (troops) | 2.3천 | 1.7천 | 3.4천 | 병종·인물 이름(단수·복수) |
| 파티·파티 템플릿·세력 | 441 | 425 | 897 | 도시·성·마을, 부대 종류, 세력 이름 |
| 스킬·퀘스트 | 172 | 151 | 782 | 스킬 이름·설명, 퀘스트 이름·설명 |
| **CSV 합계** | **2.0만** | **1.7만** | **23.8만** | |
| UI (`ui.csv`·`uimain.csv`·`hints.csv`) | 899줄 | — | 4.2천 | 설정·파티 화면·캐릭터 창·로딩 힌트. 모듈판 `ui.csv`(780줄)는 PoP·Immersive 항목 포함 |

- 영단어 수는 `{s1}` 같은 변수를 뺀 수다. 대사·문자열은 20단어 미만이 다수(대사 3.5천, 문자열 2.5천)이고, 긴 글은 정보 페이지(최대 1.7천 단어/키)와 세계관 문자열에 몰려 있다.
- 키 수와 고유 문장 수의 차이는 같은 문장의 반복(복수형이 단수형과 같은 이름 등)이다. 같은 영문은 한 번 번역해 모든 키에 쓴다.

## 적용 계획

원칙: 게임 txt는 건드리지 않고 **언어 파일과 폰트만 추가**한다. 번역은 묶음마다 설치해 게임에서 확인하며 넓혀 간다.

| 단계 | 할 일 | 결과물 | 확인 |
| --- | --- | --- | --- |
| K0 표시 기반 검증 | ① 폰트 제작: Noto Sans KR로 ASCII + 한국어 문장부호 + KS X 1001 한글 2,350자 아틀라스를 그려 DXT3 DDS(`font.dds`)와 글자 좌표(`font_data.xml`) 생성. 형식은 게임 루트 `Data\languages\cns\font_data.xml`(2048×3660, font_size 36, 글자별 u·v·w·h·preshift·yadjust·postshift)을 따른다. ② 루트 `languages\ko\`(ui·uimain·hints)와 모듈 `languages\ko\`에 시험 번역 몇 줄. ③ 폰트 위치 세 가지 시험: 모듈 `Data\languages\ko\`·`Textures\languages\ko\` → 루트 같은 경로 → 모듈 `Data\font_data.xml`·`Textures\font.dds` 교체 | `tools/l10n/fontgen.py`, `build\ko\` | 게임 옵션에서 언어 선택 가능, 한글이 깨지지 않음, 영문 폰트 영향 없음, 선택 언어 저장 위치 확인 |
| K1 번역 파이프라인 | 분류별로 번역 작업 파일 생성(키·영문·문맥: 분류, 대화 상태·화자, 메뉴 ID) → 번역 → 자동 검사 → CSV 조립(`lockitver` 첫 줄 포함) | `tools/l10n/extract.py`·`check.py`·`assemble.py` | 검사 통과한 묶음만 CSV에 들어감 |
| K2 설치 | 모듈 `languages\ko\*.csv`, 루트 `languages\ko\` UI, K0에서 정한 폰트 위치. 기존 파일은 바꾸지 않음(폰트 교체 방식이면 원본을 `backup\ko_font_<날짜>\`에 먼저 복사) | 작업 기록 | 파일 목록·해시 |
| K3 빌드 통합 | `tools\build_complete.ps1`에 한국어 단계(선택)를 넣어 재빌드 후에도 그대로 적용 | 스크립트 | 재빌드 결과 동일 |
| K4 게임 확인 | 묶음마다 해당 화면 확인, 종료 후 `rgl_log.txt` | 검증 기록 | 사용자 실행 |

복구: 추가한 `languages\ko\` 폴더(모듈·루트)와 `ko` 폰트 폴더를 지우고 게임 옵션 언어를 English로 바꾸면 원래대로다. 폰트를 교체했다면 백업본을 다시 복사한다.

## 번역 작업 계획

### 순서 (화면에 자주 보이고 짧은 것부터)

| 묶음 | 대상 | 영단어(고유) | 비고 |
| --- | --- | --- | --- |
| T1 UI | 루트·모듈 `ui.csv`, `uimain.csv`, `hints.csv` | 4.2천 | 메인 화면·설정·파티·캐릭터 창. 칸이 좁아 짧게 |
| T2 용어집 + 이름류 | 병종, 아이템, 파티, 파티 템플릿, 세력, 스킬, 퀘스트 | 9.9천 | 고유명사 표기를 여기서 확정 → 이후 모든 묶음에 강제 적용 |
| T3 메뉴·화면 문구 | game_menus, quick_strings | 4.4만 | 메뉴는 스크롤이 없어 선택지가 넘치면 잘림(이전 Reports 메뉴 문제) → 선택지는 짧게 |
| T4 대사 | dialogs | 6.4만 | 화자별 말투 일관(아래 문체 기준) |
| T5 문자열 | game_strings — 20단어 미만 시스템 메시지 먼저, 소문·인물 소개·세계관 설명 나중 | 11.1만 | 가장 큼. 둘로 나눠 진행 |
| T6 정보 페이지 | info_pages | 9.0천 | 긴 참고서. 마지막 |

T1~T3까지 하면 메뉴·이름·UI가 한글이 되어 게임 진행은 한국어로 가능하고, 대사·소문·세계관 글은 그때까지 영문으로 보인다.

### 용어집 (T2)

1. 이름류(병종·인물·세력·지명·기사단·종족·아이템 재질)에서 고유명사 후보를 자동 추출한다.
2. 국내 관례 표기(나무위키·옛 카페 번역에서 굳은 것: 파이어즈베인, 놀도르 등)를 먼저 쓰고, 없으면 영어 발음 기준 음역, 의미가 분명한 칭호·병과는 번역(예: Knight → 기사, Archer → 궁수).
3. 표기 목록을 사용자가 한 번 검토·확정한다(용어집 파일 `tools/l10n/glossary.tsv`).

### 문체 기준 (T2 확정 시 함께 검토)

| 대상 | 기준 |
| --- | --- |
| 영주·기사·왕족 대사(고어체 thee/thy) | 하오체("~하오", "~하시오") |
| 평민·상인·동료 대사 | 해요체, 동료 사이 친근한 대사는 반말 허용 |
| 플레이어 선택지 | 상대에 맞춘 말투, 짧게 |
| 시스템 메시지·메뉴·UI | 간결한 평서체·명사형("~했습니다", "돌아가기") |

### 번역 규칙 (자동 검사 대상)

- 변수 유지: `{s1}`, `{reg0}`, `{playername}` 등은 그대로. 조건식 `{reg6?A:B}`는 구조를 유지하고 A·B 안의 문장만 번역. 성별 선택 `{sir/madam}`·`{he/she}`는 괄호 안을 번역(`{경/부인}`).
- 변수 뒤 조사: 받침을 알 수 없으므로 "을(를)", "이(가)", "은(는)"으로 쓰거나 조사가 필요 없게 문장을 바꾼다.
- 줄바꿈 `^`, 서식 `%s`·`%d`·`%%` 개수 유지. 구분자 `|`와 실제 줄바꿈 금지.
- 메뉴 선택지·UI는 원문보다 길지 않게(글자 수 기준 경고).
- 폰트에 없는 글자(KS X 1001 밖 한글·기호)가 나오면 경고 → 폰트에 추가하거나 바꿔 쓴다.

### 진행 방식

- 번역은 AI가 묶음(약 2천 영단어) 단위로 초벌 번역하고, 각 묶음은 용어집·문체 기준·문맥(대화 앞뒤 상태, 화자)을 함께 받는다. 전체 약 120묶음(추정).
- 자동 검사(`check.py`)를 통과한 묶음만 CSV에 넣고, 묶음별 키 수·검사 결과를 `tools/l10n/logs/`에 기록한다.
- 여러 묶음을 동시에 돌리려면 다중 에이전트 실행이 필요하다. 토큰 사용량이 커서 그 방식은 사용자 승인 후에만 쓴다(기본은 이 세션에서 순차 진행).
- 사람 확인: 용어집 확정(T2), 묶음마다 게임 화면 표본 확인(K4). 이상한 번역은 키를 알려 주면 수정한다.

## 설치 시 참고

- **개인용**: 번역 대상은 PoP·Immersive·Al-Aziz·Enhanced 제작자의 글이다. Immersive README는 허락 없는 재사용·재업로드를 금지한다. 번역 결과와 폰트를 포함한 한국어 파일은 배포하지 않는다.
- **txt 수정 금지**: 번역은 CSV로만 넣는다. txt를 고치면 통합 빌드(`build_complete.ps1`)의 해시·검증과 어긋난다.
- **Steam·빌드 갱신**: Complete를 다시 빌드하면 키가 바뀔 수 있다. `scan.py`로 새로 뽑아 기존 번역과 영문 기준으로 다시 맞추고, 바뀐 문장만 재번역한다(대사 키는 같은 상태쌍 안에서 `.1`·`.2` 순번이 붙어, 대사가 중간에 끼면 순번이 밀린다).
- **WSE2와 함께 쓰지 않음**: 한글 표시 문제 보고가 있다(커뮤니티 의견).
- **세이브**: 언어 파일은 표시만 바꾸므로 세이브와 무관한 것으로 보인다(미확인 — K4에서 기존 세이브로 언어 전환 확인).
- **다른 모듈**: 루트 `languages\ko` UI는 Native 등 다른 모듈에도 적용된다(UI만 한글, 내용은 영어).

### 참고: 다른 번역을 나중에 구하게 될 경우

원본 PoP 3.9.5용 번역 CSV를 구하면 `classify.py`로 재사용할 수 있다. 2026-11-20 분석 결과, 원본 키 대비 Complete 키는 그대로 재사용 1.9만(94.5%), 순번 밀림 등 영문 기준 재매칭 46, 새 번역 1.1천이다. 새 번역 1.1천 중 133키는 키가 같아도 영문이 바뀌어(예: Immersive가 이름을 바꾼 병종 104) 그대로 덮으면 오역이 된다. 새 번역분 출처는 Immersive 732키, Al-Aziz 룬 장비 259키, Enhanced·위키 트윅 75키, 통합 후처리 3키다(`tools/l10n/logs/summary_2026-11-20.txt`).

## 확인하지 못한 것

| 항목 | 상태 |
| --- | --- |
| 게임이 `languages\ko` 폴더를 언어 목록에 띄우는지 | 미확인 — K0에서 확인 |
| 모듈 폴더의 언어별 폰트(`Data\languages\ko`) 인식 | 미확인 — 게임 루트에는 `cns`·`cnt` 언어별 폰트 구조가 실제로 있음(로컬 확인). K0에서 세 위치 시험 |
| `font_data.xml`의 preshift·yadjust·postshift 정확한 의미 | 미확인 — 영문 폰트 값과 글꼴 측정값을 비교해 K0에서 정함 |
| 선택 언어 저장 위치 | 미확인 — 문서 폴더(`OneDrive\문서\Mount&Blade Warband`)에 현재 `language.txt` 없음 |
| 네이버 카페 원문 | 확인 불가 — 이 환경에서 `cafe.naver.com` 차단(브라우저 창·웹 가져오기·curl 실측), 사용자 확인 결과 게시글 없음 |

## 출처

- [Prophesy of Pendor 3.9.5 – Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)
- [Immersive-Pendor-Beta README – GitHub](https://github.com/aroktherevenger/Immersive-Pendor-Beta)
- [Warband Mod Localizer – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6168)
- [Mount & Blade: Warband "korean" 검색 – Nexus Mods](https://www.nexusmods.com/games/mbwarband/mods?keyword=korean)
- [M&B 정보 총정리 글 <구작> – DC 마운트 앤 블레이드 마이너 갤러리](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=14322)
- [한글 폰트 적용 방법 – DC 마운트 앤 블레이드 마이너 갤러리](https://gall.dcinside.com/mandb/14502)
- [펜도르 3.9.5 한글패치 질문드립니다 – DC 마운트 앤 블레이드 마이너 갤러리](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=105844)
- [워밴드 펜도르의 예언 3.9.5 한글패치 하는법좀 알려줘 – DC 마운트 앤 블레이드 마이너 갤러리](https://gall.dcinside.com/mgallery/board/view/?id=mandb&no=149215)
- [마운트 앤 블레이드/MOD/펜도르의 예언 – 나무위키](https://namu.wiki/w/%EB%A7%88%EC%9A%B4%ED%8A%B8%20%EC%95%A4%20%EB%B8%94%EB%A0%88%EC%9D%B4%EB%93%9C/MOD/%ED%8E%9C%EB%8F%84%EB%A5%B4%EC%9D%98%20%EC%98%88%EC%96%B8)
- 로컬: `tools/l10n/logs/volume_2026-11-20.txt`, `tools/l10n/logs/summary_2026-11-20.txt`, 게임 루트 `Data\languages\cns\font_data.xml`·`Textures\languages\cns\font.dds`, `C:\Windows\Fonts\NotoSansKR-VF.ttf`
