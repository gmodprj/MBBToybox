# Mount & Blade: Warband — 게임별 기준 정보

> 사실만 적는다. 규칙은 `CLAUDE.md`에 둔다.

마지막 갱신: 2026-11-20

## 1. 기본

| 항목 | 내용 | 확인일 |
| --- | --- | --- |
| 정식 명칭 / 원제 | Mount & Blade: Warband | 2026-11-20 |
| slug | mount-blade-warband | — |
| 개발 / 배급 | TaleWorlds Entertainment | 2026-11-20 |
| 플랫폼·스토어 | Steam AppID 48700 | 2026-11-20 |
| 현재 빌드 | 1.174 (`rgl_log.txt`의 `Version: 1.174`) | 2026-11-20 |
| 한국어 지원 | 공식 없음(게임 루트 `languages`에 `ko` 없음). 커뮤니티 한글패치(본체·PoP 3.9.5)·한글 폰트는 과거 네이버 M&B 공식 카페에서만 배포됐고 현재 게시글 없음(사용자 확인). PoP 3.9.5 동봉 `languages` 11종에도 `ko` 없음 | 2026-11-20 |
| 플레이 형태 | 싱글(이 작업 범위) | — |
| 안티치트 | 없음(싱글) | — |

## 2. 모드 방식

| 항목 | 내용 | 확인일 |
| --- | --- | --- |
| 방식 | 엔진 기본 모듈 방식: `Modules\<모듈>` 폴더 + `module.ini`, 런처에서 모듈 선택. Steam 창작마당 모듈은 `workshop\content\48700\<id>` | 2026-11-20 |
| 로더·프레임워크 | 없음. 선택: WSE2(별도 exe `mb_warband_wse2.exe`, 자체 셰이더 형식 — 모듈 동봉 fxo와 충돌 가능) | 2026-11-20 |
| 필요 런타임 | 게임: 없음. 병합 도구: Python 3(`py -I -X utf8`). WSE2: x86 VC++ 2013(커뮤니티 안내) | 2026-11-20 |
| 주요 모드 저장소 | Nexus Mods `mbwarband`, Steam 창작마당, ModDB | 2026-11-20 |
| 모드 관리자 | 없음(수동 복사). Vortex 지원 미확인 | 2026-11-20 |
| 멀티 모드 지원 | 해당 없음(이 작업 범위) | — |

모듈 구조 요점(상세는 `reports/Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md`):
- 컴파일 txt의 교차 참조는 `(tag << 56) | index` 위치 기반. 목록 중간 삽입·삭제는 이후 참조를 모두 어긋나게 함. 일부 파라미터는 태그 없이 기록됨.
- `mb_warband.exe`(1.174)는 32비트, Large Address Aware 이미 설정됨(4GB 패치 불필요).
- Prophesy of Pendor 3.9.5 소스(Module System)는 비공개. 모든 서브모드가 컴파일 txt 직접 수정 방식.

## 3. 경로

| 항목 | 경로 |
| --- | --- |
| 게임 설치 폴더 | `E:\SteamLibrary\steamapps\common\MountBlade Warband` |
| 모드 폴더 | `<설치 폴더>\Modules`, 창작마당 `E:\SteamLibrary\steamapps\workshop\content\48700\<id>` (PoP 3.9.5 = `875202420`) |
| 세이브 / 프로필 | `%USERPROFILE%\OneDrive\문서\Mount&Blade Warband\Savegames\<모듈>` (OneDrive 문서 폴더 리디렉션 상태) |
| 설정 파일 | `%USERPROFILE%\OneDrive\문서\Mount&Blade Warband\rgl_config.txt`, 레지스트리 `HKCU\Software\MountAndBladeWarbandKeys`(`last_module_warband`) |
| 로그 파일 | `<설치 폴더>\rgl_log.txt` — 실행마다 새로 씀, **게임 종료 시 기록됨**(실행 중에는 갱신 안 됨, 이 PC에서 관찰) |
| 클라우드 동기화 | 문서 폴더가 OneDrive 아래에 있음 |

## 4. 설치 메모

언어 파일(한글화 상세는 `reports/Mount & Blade Warband PoP 한글화 정리 (자료 조사·번역 범위·작업 계획).md`):
- 번역은 `languages\<언어>\*.csv`(`키|번역`, 첫 줄 `lockitver|DO NOT DELETE THIS LINE! <번호>`, PoP 동봉본은 UTF-8 BOM). 키가 없으면 txt의 영문이 표시된다.
- 대사 키는 `dlga_<입력상태>:<출력상태>`이고 같은 키 두 번째부터 `.1`·`.2` 순번이 붙는다 → 서브모드가 대사를 중간에 끼우면 순번이 밀려 기존 번역이 다른 문장에 붙는다.
- 폰트 형식: `font_data.xml`(헤더 width·height·padding·font_size·font_scale·line_spacing, 글자별 code·page·u·v·w·h·preshift·yadjust·postshift — w·h는 끝 좌표로 보임) + `font.dds`(루트 영문 DXT3 2048×1024, cns DXT3 2048×3660 글자 6,991개, PoP 영문 폰트 DXT5 2048×1024). Pillow 12.1.1이 DXT3 DDS 저장 가능(확인).
- 언어별 폰트: 게임 루트에 `Data\languages\cns\font_data.xml` + `Textures\languages\cns\font.dds`(cnt도 같음) 구조가 있음. 모듈 수준 언어별 폰트 인식은 미확인.
- 키 추출·비교 도구: `tools/l10n/`.

- 창작마당 모듈 폴더를 직접 수정하면 Steam 업데이트·검증 시 되돌아감 → `Modules`로 복사해 작업.
- Steam "게임 파일 무결성 검사"는 본체 `Textures`·`TexturesHD`를 원래대로 복원할 수 있음.
- 같은 txt를 교체하는 서브모드끼리는 덮어쓰기로 공존 불가(마지막 복사본이 이김).

## 5. 알려진 문제

| 날짜 | 증상 | 원인 | 해결 |
| --- | --- | --- | --- |
| 2026-11-20 | PoP에서 물 위에 소 텍스처 | 본체 `TexturesHD` (PoP 공식 알려진 문제) | 본체 `TexturesHD` 비활성화(현재 `TexturesHD_backup`으로 이름 변경됨) |
| 2026-11-20 | 펜도르 한글패치 후 메인 화면·설정 메뉴가 영어 | 본체 한글패치(루트 `languages\ko`) 없이 PoP 패치만 넣음(커뮤니티 보고) | 본체 한국어 패치도 함께 설치 |
| 2026-11-20 | WSE2에서 펜도르 한글이 이상하게 표시 | 미확인(커뮤니티 보고) | WSE2와 한글패치 동시 사용 피함 |
| 2026-11-20 | `UNABLE TO MAP SOUND/PRESENTATION/GAME SCRIPT CODE` 경고 10줄 | PoP가 엔진 선택 훅을 정의하지 않음(원본 PoP에서도 동일) | 무시 가능 |
| 2026-11-20 | `get_object failed for body: bo_tree_*`, `bo_rock_g` | Pendor Enhanced가 원본 나무 리소스를 끄고 자체 메시로 교체, 충돌체가 꺼진 원본 brf에만 있음 → 나무·바위 충돌 판정 누락 | 미해결(충돌체 추출 brf 추가 또는 원본 나무 리소스 복귀) |
| 2026-11-20 | `get_object failed for texture: flying_bullet` | Immersive Pendor `firearm_pack.brf`가 참조하는 텍스처 미동봉 | 미해결(외형 문제) |
| 2026-11-20 | Pendor Enhanced `conversation.txt` 헤더(4303)보다 줄이 5개 많음 | 배포본 문제 — 끝의 원격 영지 개선 대화 미로드, 1줄은 대화상태 번호 오류 | 통합 시 진입 줄 제외 |
| 2026-11-20 | 같은 이름의 레코드 중복: str 26개, trp 3개(`trp_find_item_cheat` 등), itm `itm_helmet_knight_helm_black`, spr 1, snd 1 | PoP 3.9.5 원본 컴파일 결과(엔진은 위치로 참조하므로 게임엔 문제 없음) | 이름 기반 도구는 등장 순번으로 고유화해야 함(`wbfmt.uniq`) |
| 2026-11-20 | 태그 없이 기록된 ID: 원본 PoP 연산에 fac 2·trp 10·itm 1건, 문자열 레지스터 다수 | 컴파일러가 일부 매개변수를 태그 없이 기록 | 병합 시 연산 시그니처로 판정(`tools/wbmerge/sigs.py`) |
| 2026-11-20 | 치트 모드에서 Reports 메뉴의 `Resume travelling`이 화면 밖으로 밀려 메뉴를 못 나감 | Immersive가 옵션 1개 추가(17개) + 머리글 10줄 중 빈 줄 3줄. 게임 메뉴는 스크롤 없음 | 머리글 빈 줄 제거(FIX-1)만으로는 여전히 잘림 → 보고서 5개를 하위 메뉴 `menu_reports_more`로 분리(FIX-2, `tools/wbmerge/postfix.py`). 게임에서 해결 확인(2026-11-20). 메뉴 옵션은 머리글 길이와 별개로 표시 개수 한계가 있는 것으로 보임(치트 OFF 15개는 표시됨) |
| 2026-11-20 | 사운드 파일 8개 없음(`man_pain_cwe_*`, `woman_grunt_*`, `empty.wav`, `town_loop_4.ogg`) | PoP 3.9.5 원본에서도 동일 | 무시 가능 |

## 6. 관련 정리 문서

- `reports/Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md` — Nov 20, 2026
- `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md` — Nov 20, 2026 (현재 구성: `Modules\Prophesy of Pendor Complete` 단일 모듈, `tools/build_complete.ps1`로 재생성)
- `reports/Mount & Blade Warband PoP Reports 메뉴 넘침 정리 (치트 모드·Resume travelling).md` — Nov 20, 2026
- `reports/Mount & Blade Warband PoP 한글화 정리 (자료 조사·번역 범위·작업 계획).md` — Nov 20, 2026 (한글화 자료 조사 — 사용 가능한 자료 없음, Complete 번역 범위, 폰트 제작·원문 번역 계획)
- `reports/archive/INSTALL_LOG.md` — 이전 빌드 기록(해당 모듈들은 삭제됨, 참고용)
- `HANDOFF.md` — 인계 문서(현재 상태·재생성 방법·남은 일)
