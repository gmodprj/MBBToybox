# HANDOFF — MBB Toybox 인계 문서

마지막 갱신: 2026-11-20 · @claude

이 저장소는 Mount & Blade: Warband용 Prophesy of Pendor(PoP) 통합 모듈을 **컴파일 txt 수준 병합**으로 만들고 기록한다. 작업 규칙은 `CLAUDE.md`, 게임별 사실은 `games/mount-blade-warband.md`.

## 1. 현재 상태 (2026-11-20)

| 항목 | 내용 |
| --- | --- |
| 기준점 | Warband 1.174 (Steam) + PoP 3.9.5 (Workshop 875202420), 로더 없음 |
| 게임에 설치된 모듈 | `Modules\Prophesy of Pendor Complete` **하나**(+ 기본 Native·Napoleonic Wars·Viking Conquest). 이전 중간 모듈(Custom·Immersive·Enhanced·Unified)은 사용자가 삭제 |
| 구성 | PoP 3.9.5 + 영문 폰트 + PoP Optimized Textures 3.5 + Al-Aziz 1.5 + **Immersive Pendor 0.45b(우선)** ⊕ **Pendor Enhanced 1.0** + 위키 트윅 11개 + 후처리 FIX-1·2 |
| 병종 | Immersive 병종(사용자 선택). Improved troop trees 제외 |
| 검증 | 정적 검증 오류 0, 의미 보존 테스트 통과, 게임 실행·종료 로그 오류 없음, Reports 메뉴 넘침 해결 확인(사용자) |
| 세이브 | 새 게임 전용. 기존 세이브는 비호환 |
| 공유 | **개인용**. Immersive README(2026-11-19)가 허락 없는 재사용·재업로드 금지 |

## 2. 다시 만들기

1. `download\`에 입력 압축 7개(현재 있음 — 파일명·출처는 설치 정리 문서) 확인.
2. 기존 모듈 삭제 후 `pwsh -File tools\build_complete.ps1` — 압축 해제 → I·U 조립(`build\`) → txt 병합 → 후처리 → 검증 → 모듈 조립 → 최종 검증. 실패 시 단계에서 멈춤.
3. 결과 txt 해시 기준: `tools\wbmerge\logs\complete_txt_sha256.txt`(FIX-1·2 반영 상태).

## 3. 핵심 파일

| 경로 | 내용 |
| --- | --- |
| `tools/build_complete.ps1` | 전체 빌드 |
| `tools/port.ps1`, `tools/wikicode.ps1` | 위키 트윅 11개 이식(위키 원문은 git 제외 `build\wiki\sec`) |
| `tools/wbmerge/` | 병합기·검증·테스트·후처리. 사용법 `tools/wbmerge/README.md` |
| `tools/wbmerge/postfix.py` | FIX-1(Reports 머리글 빈 줄 제거), FIX-2(Reports 하위 메뉴 분할) |
| `tools/wbmerge/third_party/wreck/` | 연산 시그니처 근거 헤더(Vetrogor/wreck `027c968`, MIT) |
| `tools/l10n/` | 번역 키 추출·원본 대비 재사용 분류(한글화 범위 분석) |
| `reports/` | 리서치·설치·문제 해결 정리 문서, `archive/INSTALL_LOG.md`(이전 기록) |
| `research_notes/` | 리서치 원자료 노트 4개 |
| `backup/`(git 제외) | 덮어쓴 원본: `native_optimized_textures`(본체 Textures 원본), `complete_postfix_2026-11-20`(menus.txt 수정 전·1차) 등 |

## 4. 결정 기록

- 빌드 방식: PoP 소스 비공개·디컴파일 왕복 미입증 → 원본(B) 기준 이름 기반 3-way 병합(리서치 보고서).
- 충돌 시 Immersive 채택. 같은 기능 중복(경호원·둔기 명령)은 Immersive 구현만. Enhanced 미로드 원격 영지개선 진입 대화 제외.
- 위키 트윅 9g·2t는 Enhanced 구조와 상호 배타라 제외.
- 무태그 ID: 연산 시그니처로 판정, 문자열(str)은 레지스터와 구분 불가라 제외.
- VC 장비: 정책상 VC 바이너리는 비VC 모드 사용 금지(원문 미확인) → **보류**. NW는 다루지 않음.

## 5. 남은 일 · 알려진 문제

| 항목 | 상태 |
| --- | --- |
| 캠프 메뉴(옵션 13→19, 대부분 조건부) 넘침 여부 | 미확인 — 잘리면 FIX-2 방식으로 분할 |
| 나무·바위 충돌 누락(`bo_tree_*`, `bo_rock_g`) | 미해결 — Enhanced 나무 교체 유래. 충돌체 추출 brf 또는 원본 나무 복귀 |
| `flying_bullet` 텍스처 누락 | 미해결 — Immersive 화기 리소스 유래(외형) |
| 기존 세이브 + 새 메뉴(#383) 호환 | 미확인(새 게임 전용 운영) |
| 한글화 | 계획 단계 — 쓸 수 있는 한글패치 없음(카페 게시글 없음, 사용자 확인) → 영문 원문부터 번역. 범위: 키 2.0만(고유 영단어 23.8만) + UI 899줄. 다음: K0 표시 기반 검증(Noto Sans KR로 폰트 제작 → `languages\ko` 시험) → T1 UI 번역. 상세 `reports/Mount & Blade Warband PoP 한글화 정리 (자료 조사·번역 범위·작업 계획).md`, 도구 `tools/l10n/` |
| VC 장비 층(`vc_plan.py`·`vc_import.py`) | 보류. 재개 시 `envmap_shader_Instanced` 대체 셰이더 처리 필요, 대상은 Complete 제자리 수정 + 백업 |
| 게임 본체 변경 | `TexturesHD` → `TexturesHD_backup`, 본체 `Textures`에 Native 최적화 텍스처(원본은 `backup\native_optimized_textures`) |

## 6. 주의

- 새 모듈 폴더를 만들지 말 것 — 사용자 지시: 단일 모듈만 유지(중간 조립은 `build\`).
- `rgl_log.txt`는 게임 **종료 시** 기록된다.
- PowerShell 변수·함수 이름은 대소문자 구분이 없다(`$A`/`$a` 충돌, 함수 `Py`가 `py` 명령을 가림).
- 파일 다운로드·게임 폴더 변경은 사용자 확인 후(`CLAUDE.md` 3-3).
