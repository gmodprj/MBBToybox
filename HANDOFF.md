# HANDOFF — MBB Toybox 인계 문서

마지막 갱신: 2026-11-23 · @claude

이 저장소는 Mount & Blade: Warband용 Prophesy of Pendor(PoP) 통합 모듈을 **컴파일 txt 수준 병합**으로 만들고 기록한다. 작업 규칙은 `CLAUDE.md`, 게임별 사실은 `games/mount-blade-warband.md`, 한글화·이관의 단계별 기록은 `reports/Mount & Blade Warband PoP pandol 한글화·아이템 이관 정리 (반영·누락·스킬 계획).md`.

## 1. 현재 상태 (2026-11-23)

| 항목 | 내용 |
| --- | --- |
| 기준점 | Warband 1.174 (Steam) + PoP 3.9.5 (Workshop 875202420), **실행은 WSE2 x64** (`mb_warband_wse2_x64.exe --module "Prophesy of Pendor Complete" --no-intro`) |
| 게임에 설치된 모듈 | `Modules\Prophesy of Pendor Complete` 하나를 사용. `Modules\pandol`은 참고 원본 |
| 구성 | PoP 3.9.5 + PoP Optimized Textures 3.5 + Al-Aziz 1.5 + **Immersive Pendor 0.45b(우선)** ⊕ **Pendor Enhanced 1.0** + 위키 트윅 11개 + 후처리 FIX-1·2 + **pandol 한글화·아이템 오버레이** |
| 한글화 | CSV 19,481/20,113키(96.9%) + `item_modifiers`·`skins` + txt의 화면 문자열 207개. 사용자가 표시 확인 |
| 아이템 | 1,823개(M3 시점)에서 **2,834개**. pandol 전용 1,193개 중 누적 1,170개 이식, 23개는 pandol에도 모델이 없어 제외 |
| 전투 효과 | `pp_item_hit_effects`: 무기 23종, 전용 갑옷 35종. 싱글 미션 40개에 연결, 멀티플레이·튜토리얼 제외 |
| 설명·보너스 | 178개 아이템에 설명·`[효과]` 표시(사용자 확인), 18개 아이템의 소지 스킬 보너스 |
| 획득 | 일반 542개는 상점, 희귀 598개는 7일 재입고 때 상인별 30% 확률로 1개(3만 이상은 등장 1/3), 30개는 치트 메뉴만. 상점 표시는 사용자 확인 |
| 검증 | 정적 검증 오류 0. 2026-11-23 19:18~19:47 사다리 공성, 투기장 3회, 골목 전투, 저장, 정상 종료(exit 0) 로그 통과. 재빌드 결과가 현재 모듈과 파일 5,890개 바이트 일치 |
| 세이브 | 새 게임 권장. 기존 세이브도 로드·전투·저장 통과, 장기 진행은 미확인 |
| 공유 | **개인용**. Immersive(2026-11-19 README)와 pandol 모두 재배포 불가. 모듈·번역·오버레이를 git이나 외부에 올리지 않음 |
| git | **로컬 전용**(원격 없음). 작업 브랜치 → `develop` 병합까지, 푸시·PR 없음 |

## 2. 다시 만들기

1. `download\`에 입력 압축(파일명·출처는 설치 정리 문서)과 `build\pandol_overlay`가 있는지 확인한다.
2. 기존 모듈을 백업·제거한 뒤 `pwsh -File tools\build_complete.ps1`를 실행한다. 압축 해제 → I·U 조립 → txt 병합 → 후처리 → 검증 → 모듈 조립 → 최종 검증 → **8단계 오버레이 적용** 순서이고, 실패하면 그 단계에서 멈춘다.
3. 기본 통합 모듈만 만들려면 `-NoOverlay`를 붙인다. 기본 빌드의 txt 해시 기준은 `tools\wbmerge\logs\complete_txt_sha256.txt`다.
4. **게임 모듈을 고친 뒤에는 오버레이를 다시 저장한다.** 별도 폴더에 `-NoOverlay -Dst <폴더>`로 빌드하고 `py -I -X utf8 tools\wbmerge\overlay.py capture <폴더> <Complete> build\pandol_overlay`를 실행한다.

## 3. 핵심 파일

| 경로 | 내용 |
| --- | --- |
| `tools/build_complete.ps1` | 전체 빌드와 오버레이 적용 |
| `tools/port.ps1`, `tools/wikicode.ps1` | 위키 트윅 11개 이식(위키 원문은 git 제외 `build\wiki\sec`) |
| `tools/wbmerge/` | 병합기·검증·테스트·후처리·이식·오버레이. 사용법 `tools/wbmerge/README.md` |
| `tools/wbmerge/third_party/wreck/` | 연산 시그니처 근거 헤더(Vetrogor/wreck `027c968`, MIT) |
| `tools/l10n/` | 번역 키 추출·원본 대비 재사용 분류 |
| `tools/pctf/phase0_audit.py` | 커스텀 병종 Phase 0 감사 |
| `reports/` | 리서치·설치·문제 해결 정리 문서, `archive/INSTALL_LOG.md`(이전 기록) |
| `research_notes/` | 리서치 원자료 노트 4개 |
| `build/pandol_overlay/`(git 제외) | 재빌드에 필요한 한글화·이관 변경분 약 1.16GB. **이 PC에만 있음** |
| `build/pandol_audit/`(git 제외) | 단계별 조립 스크립트(`l*_build.py`, `m*_build.py`)와 측정 결과 |
| `backup/`(git 제외) | 단계별 변경 전 파일과 세이브. 최신은 `pandol_m5c_2026-11-23`, 전체 목록과 복구 절차는 이관 정리 문서 |

## 4. 결정 기록

- 빌드 방식: PoP 소스 비공개·디컴파일 왕복 미입증 → 원본(B) 기준 이름 기반 3-way 병합.
- 충돌 시 Immersive 채택. 같은 기능 중복(경호원·둔기 명령)은 Immersive 구현만. Enhanced 미로드 원격 영지개선 진입 대화 제외.
- 위키 트윅 9g·2t는 Enhanced 구조와 상호 배타라 제외.
- 무태그 ID: 연산 시그니처로 판정, 문자열(str)은 레지스터와 구분 불가라 제외.
- VC 장비: 정책상 VC 바이너리는 비VC 모드 사용 금지(원문 미확인) → **보류**. NW는 다루지 않음.
- pandol 아이템은 **전량 이관**, NPC 전용 스킬은 **플레이어에게 개방**(사용자 결정). 범위 공격은 살아 있는 적 사람만 맞게 보호.
- pandol의 영웅 강화·사기·전역 피해 공식은 Immersive 전투를 바꾸므로 옮기지 않고, **아이템에 묶인 효과만** 통합. 여기에 의존하는 10개 아이템 효과와 Alt·X 단축키 스킬은 제외.
- 나머지 품목은 **희귀 재고로 판매**(사용자 결정). 가격 하한 3,000 / 효과 보유 30,000 / `Cloaked_Blade` 200,000.
- 재빌드는 단계 재생 대신 깨끗한 빌드 대비 **오버레이**로 통합.

## 5. 남은 일 · 알려진 문제

| 항목 | 상태 |
| --- | --- |
| 무기·갑옷 효과의 게임 내 발동과 밸런스 | 미확인. 시뮬레이션·정적 검증과 전투 무오류까지만 확인 |
| 새 게임 시작, 토너먼트 | 미확인. M6 실행은 기존 세이브로 추정되고 토너먼트와 일반 투기장은 로그로 구분 불가 |
| 상점 구매, 품목 비율 변화 | 미확인 |
| 이관 후 메모리 사용량 | 수치 미측정. 메모리 부족 오류는 없음 |
| 미이식 효과 | 영웅 강화 의존 10개 아이템 효과, 단축키 스킬, AI 무기 교환. `flat_sword`는 Complete 원본 아이템이라 pandol 스킬 없음 |
| 캠프 메뉴(옵션 13→19, 대부분 조건부) 넘침 여부 | 미확인 — 잘리면 FIX-2 방식으로 분할 |
| 나무·바위 충돌 누락(`bo_tree_*`, `bo_rock_g`) | 미해결 — Enhanced 나무 교체 유래 |
| `flying_bullet`, `ACOK_other` 텍스처 6개 경고 | 미해결 — 이식과 무관한 기존 문제(외형) |
| PCTF(커스텀 병종·승급 트리) | Phase 0 Audit까지 진행, 게임 폴더 변경 없음. 세이브 유지는 프로토타입 필요. 문서 `reports/Mount & Blade Warband PoP PCTF Phase 0 Audit 정리 (병종 ID·슬롯·승급·메뉴).md` |
| VC 장비 층(`vc_plan.py`·`vc_import.py`) | 보류. 재개 시 `envmap_shader_Instanced` 대체 셰이더 처리 필요 |
| 게임 본체 변경 | `TexturesHD` → `TexturesHD_backup`, 본체 `Textures`에 Native 최적화 텍스처(원본은 `backup\native_optimized_textures`) |

## 6. 주의

- 새 모듈 폴더를 만들지 말 것 — 사용자 지시: 단일 모듈만 유지(중간 조립은 `build\`).
- 새 레코드는 각 목록 끝에만 추가한다. ID가 위치 기반이라 중간 삽입은 참조를 깨뜨린다.
- 게임 파일을 바꾸기 전 게임이 꺼져 있는지 확인한다. `rgl_log.txt`는 게임 **종료 시** 기록된다.
- 인벤토리 추가 설명은 칸 하나가 한 줄 높이다. 여러 줄 문자열은 마지막 칸(7번)에 둔다.
- pandol 폰트는 한글 2,350자 + ASCII만 지원한다. `…“”‘’『』—` 등은 쓰지 않는다.
- PowerShell 변수·함수 이름은 대소문자 구분이 없다(`$A`/`$a` 충돌, 함수 `Py`가 `py` 명령을 가림).
- 파일 다운로드·게임 폴더 변경은 사용자 확인 후(`CLAUDE.md` 3-3).
