# HANDOFF — MBB Toybox 인계 문서

마지막 갱신: 2026-11-24 · @claude

이 저장소는 Mount & Blade: Warband용 Prophesy of Pendor(PoP) 통합 모듈을 **컴파일 txt 수준 병합**으로 만들고 기록한다. 작업 규칙은 `CLAUDE.md`, 게임별 사실은 `games/mount-blade-warband.md`, 한글화·이관의 단계별 기록은 `reports/Mount & Blade Warband PoP pandol 한글화·아이템 이관 정리 (반영·누락·스킬 계획).md`.

## 1. 현재 상태 (2026-11-24)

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
| PCTF | 커스텀 병종 트리 모드를 Complete에 설치함(`build\pctf_ux2`). 상세는 아래 5-1절 |
| 공유 | **개인용**. Immersive(2026-11-19 README)와 pandol 모두 재배포 불가. 모듈·번역·오버레이를 git이나 외부에 올리지 않음 |
| git | **로컬 전용**(원격 없음). 작업 브랜치 → `develop` 병합까지, 푸시·PR 없음 |

## 2. 다시 만들기

1. `download\`에 입력 압축(파일명·출처는 설치 정리 문서)과 `build\pandol_overlay`가 있는지 확인한다.
2. 기존 모듈을 백업·제거한 뒤 PowerShell에서 `pwsh -File tools\build_complete.ps1`를 실행한다(Git Bash에서 실행하면 GNU tar가 잡혀 1단계에서 실패). 압축 해제 → I·U 조립 → txt 병합 → 후처리 → 검증 → 모듈 조립 → 최종 검증 → **8단계 오버레이 적용 → 9단계 PCTF 생성기 적용 → 10단계 pandol 기능 이식** 순서이고, 실패하면 그 단계에서 멈춘다. 먼저 `-Dst build\<폴더>`로 시험 빌드해 `overlay.py compare`로 확인하는 것을 권장한다.
3. 기본 통합 모듈만 만들려면 `-NoOverlay`(8·9단계 생략), PCTF 미적용 모듈은 `-NoPctf`(9단계 생략)를 붙인다. 기본 빌드의 txt 해시 기준은 `tools\wbmerge\logs\complete_txt_sha256.txt`다.
4. **오버레이는 PCTF 미적용 상태 기준이다.** PCTF가 바꾸는 `troops`·`scripts`·`menus`·`presentations`·`quick_strings` txt는 Complete에서 직접 고치지 말고 생성기(`tools\pctf\core_patch.py`, 이후 pandol 기능 패치)를 고친다. 그 밖의 파일을 고쳐 오버레이를 다시 저장할 때는 `-NoOverlay -Dst <A>` 빌드와, Complete 사본에서 위 5개 txt를 `-NoPctf -Dst <B>` 빌드의 것으로 바꾼 폴더를 `overlay.py capture <A> <그 폴더> build\pandol_overlay`로 비교한다.
5. 2026-11-24 F0 확인: 9단계까지 시험 빌드한 결과가 현재 Complete와 파일 5,890개 바이트 일치(`overlay.py compare` 변경 0). 이때 오버레이의 `languages/en/troops.csv` 기록 해시가 이름 초기화 수정 전 값이라 갱신했다(이전 매니페스트 `backup\f0_overlay_manifest_2026-11-24`).

## 3. 핵심 파일

| 경로 | 내용 |
| --- | --- |
| `tools/build_complete.ps1` | 전체 빌드와 오버레이 적용 |
| `tools/port.ps1`, `tools/wikicode.ps1` | 위키 트윅 11개 이식(위키 원문은 git 제외 `build\wiki\sec`) |
| `tools/wbmerge/` | 병합기·검증·테스트·후처리·이식·오버레이. 사용법 `tools/wbmerge/README.md` |
| `tools/wbmerge/port_features.py`, `features.json`, `features_selected.txt` | pandol 고유 기능 이식기, 기능 정의 27개, 빌드에 넣을 기능 목록(비면 항등) |
| `tools/wbmerge/third_party/wreck/` | 연산 시그니처 근거 헤더(Vetrogor/wreck `027c968`, MIT) |
| `tools/l10n/` | 번역 키 추출·원본 대비 재사용 분류 |
| `tools/pctf/phase0_audit.py` | 커스텀 병종 Phase 0 감사 |
| `tools/pctf/core_patch.py`, `tools/pctf/test_core.py` | PCTF 생성기(원본 모듈 txt → 패치된 txt)와 논리 시험(연산 해석기, 실제 빌드 확인 포함) |
| `docs/ui/` | PCTF UI/UX 명세 분석(`00`~`07`), 계획(`09`), 구현 추적(`08`) |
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
| PCTF(커스텀 병종·승급 트리) | 완료·설치됨. 현재 상태·재빌드·주의는 5-1절 |
| 플레이어 이름 초기화 | 캐릭터창에서 이름을 바꿔도 닫으면 `플레이어`로 돌아옴. 원인은 한글화 `languages\en\troops.csv`의 `trp_player`·`trp_player_pl` 항목(PoP 원본에 없음). 두 줄을 뺀 파일을 Complete와 `build\pandol_overlay\files\languages\en\troops.csv`에 **설치함. 2026-11-24 게임 내에서 이름 유지 확인(해결)**. 이전 파일은 `backup\player_name_fix_2026-11-24\troops.csv` |
| PCTF 남은 일 | 실제 전투 뒤 승급 가능 수 누적(사용자 지시로 검증 제외), 명세 미달 5건(`docs/ui/08-implementation-tracking.md`), `sg01` 복구(아래 5-1) |
| pandol 고유 기능 추가 | **검토만 완료, 미구현**(2026-11-24). 62개 분류: 권장 27, 개별 결정 19, 중복 보류 7, 제외 7, 확인 필요 2. 문서 `reports/Mount & Blade Warband PoP pandol 고유 기능 추가 계획 정리 (기능 비교·이관 순서).md`. **대화 훅(2026-11-24)**: 신규 마을 모병 추가(촌장 대화 3줄·모병 메뉴·트리거·관계 스크립트), 게임 내 가격 변화·모집 확인. 계약 용병단은 전용 템플릿·병종 필요로 보류 확정. 이전 파일·세이브 `backup\pf_f7_2026-11-24`. **F6(2026-11-24)**: 세계 시스템 7개(영주 포로 등용·주둔군 관리·포로 매각·세력 복벽·적 영토 감속·포로 탈출·마을 지원) 추가 설치, 장기 진행 미확인. 진영 개혁(전용 병종)·마을 모병·계약 용병단(대화 훅 필요)은 보류. 이전 파일·세이브 `backup\pf_f6_2026-11-24`. 빠른 시험 `test_port_features.py --quick`. **F5(2026-11-24)**: AI·장비 5개(사격 AI·창기병/방패 AI·무기 교체·무게 페널티·주둔군 정렬) 추가 설치, 전투·부하 미확인. 이전 파일·세이브 `backup\pf_f5_2026-11-24`. **F4(2026-11-24)**: 전투 옵션 5개(말 이탈·강인함 회복·말 감속·낙마 피해·창 파손) 추가 설치, 전투 미확인. 이전 파일·세이브 `backup\pf_f4_2026-11-24`. **F0~F2 완료, F3 부분 완료**: 9단계가 PCTF를, 10단계가 `tools\wbmerge\features_selected.txt`의 기능을 `port_features.py`로 이식하고 `pf_hooks.py`가 기존 흐름에 연결, `pf_settings.py`가 설정 화면을 붙인다. **설치됨(2026-11-24)**: 1단계 6개(인벤토리 정렬·자동 포로·처치 수·군사 동향·순찰 알림·전장 미니맵) + 설정 화면(캠프 → 모드 설정 → `pandol 기능`, 기본 꺼짐). 게임 내 확인은 설정 화면과 인벤토리 정렬까지, 전투·시간 경과가 필요한 5개는 미확인. 월드맵 전투력 표시는 문구가 안 보여 제외(원인 미확인). **변수 순서는 `tools\wbmerge\features_layout.json`이 고정**(세이브 호환, 변경 시 커밋). 이전 파일·세이브 `backup\pf_f3_2026-11-24`. 시험 `py -I -X utf8 tools\wbmerge\test_port_features.py`(입력 `build\pctf_build`) |
| VC 장비 층(`vc_plan.py`·`vc_import.py`) | 보류. 재개 시 `envmap_shader_Instanced` 대체 셰이더 처리 필요 |
| 게임 본체 변경 | `TexturesHD` → `TexturesHD_backup`, 본체 `Textures`에 Native 최적화 텍스처(원본은 `backup\native_optimized_textures`) |

## 5-1. PCTF 현재 상태 (2026-11-24)

| 항목 | 내용 |
| --- | --- |
| 무엇 | 미리 등록한 Pool 병종 270개로 트리(1~20개)를 짜고, 전용 화면으로 승급·모집·능력치·장비·이름·유형을 편집하는 싱글 전용 모드 |
| 설치본 | `build\pctf_ux2` → Complete의 `troops`·`scripts`·`menus`·`presentations`·`quick_strings`. 병종 1,909개, 스크립트 853개, 메뉴 3개, Presentation 12개, 세이브 데이터 v5. 2026-11-24 장비 적용 수정은 설치된 `scripts.txt`의 `pctf_apply_equipment`·`pctf_sample_edit` 두 줄만 교체(설치 모듈에는 pandol 기능 이식분도 있어 생성기 출력 파일을 통째로 복사하면 안 됨) |
| 진입 | 캠프 → 행동 → `병종 공방 (PCTF)` → `PCTF 열기` |
| 재빌드 | 전체 빌드의 9단계가 자동 적용(2절). 생성기만 따로 돌릴 때는 `py -I -X utf8 tools\pctf\core_patch.py <PCTF 미적용 모듈> build\<새 폴더>` 후 바뀐 txt만 복사. 입력은 반드시 PCTF 미적용 상태(`-NoPctf` 빌드 또는 `backup\pctf_proto_2026-11-23\module`). 이미 적용된 입력은 생성기가 거부한다 |
| 시험 | `py -I -X utf8 tools\pctf\test_core.py` (실제 빌드로 12개 화면의 최근 결과 줄도 확인) |
| 결과 문서 | `reports/Mount & Blade Warband PoP PCTF MVP 정리 (트리 편집·전용 승급·모집·능력치·장비).md` |
| 진행 기록 | `docs/ui/08-implementation-tracking.md`(단계 3~8.9, 화면별 상태, 명세 미달) |
| 검증 | 단계마다 에이전트가 게임을 직접 조작해 확인. 독립 검증 세션(Fable 5.2) 2회, 지적은 모두 반영. 실제 전투는 사용자 지시로 제외 |
| 복구 | 설치마다 직전 파일과 세이브를 `backup\pctf_*_2026-11-24`에 둠(최신 모듈 `pctf_eqfix`, 최신 세이브 `pctf_eqbug`). PCTF 전체 제거는 `backup\pctf_proto_2026-11-23\module`의 파일 5개로 되돌림 |
| 세이브 | 시험은 `sg01`(Ester1)로만, 저장하지 않고 강제 종료 후 해시 비교. `sg00`은 실제 진행 세이브라 시험에 쓰지 않음. `sg01`은 저장 검증 때 바뀐 상태로, 검증 전 상태는 `backup\pctf_mvp_2026-11-24\Savegames\sg01.sav`(에이전트는 세이브 폴더 쓰기 `Permission denied`라 사용자가 복사해야 함) |
| 재빌드 | 해결(2026-11-24 F0). 오버레이는 PCTF 미적용 기준으로 두고 9단계에서 생성기로 PCTF를 붙인다 |

PCTF 작업 시 주의:

- 새 병종·스크립트·메뉴는 목록 끝에만 붙인다. 병종을 중간에 넣으면 기존 세이브의 영웅 이름이 밀린다.
- 데이터 슬롯은 `check_slot_ranges()`가 빌드 때 겹침을 검사한다. 새 구역은 여기에 등록한다.
- 호출한 스크립트의 실패 조건은 호출자로 전파된다. 스크립트 맨 바깥에 조건 연산을 두지 않는다.
- 게임 버튼(`create_game_button_overlay`)만 쓰고 크기(`overlay_set_size`)를 바꾸지 않는다. 글자 버튼은 쓰지 않는다(사용자 지시).
- 게임 글꼴에 `↓`·`▶` 같은 기호가 없다. 화면 문구는 한글과 ASCII만 쓴다.
- 게임 조작 자동화는 클릭을 누름·뗌으로 나누고(0.2초), 글자는 한 자씩 입력한다. 메뉴 스크롤은 클릭 뒤 처음으로 돌아간다.
- git 브랜치를 바꾸면 파일이 CRLF로 바뀔 수 있다. 패치 스크립트는 줄바꿈을 정규화해 비교한다.

## 6. 주의

- 새 모듈 폴더를 만들지 말 것 — 사용자 지시: 단일 모듈만 유지(중간 조립은 `build\`).
- 새 레코드는 각 목록 끝에만 추가한다. ID가 위치 기반이라 중간 삽입은 참조를 깨뜨린다.
- 게임 파일을 바꾸기 전 게임이 꺼져 있는지 확인한다. `rgl_log.txt`는 게임 **종료 시** 기록된다.
- 인벤토리 추가 설명은 칸 하나가 한 줄 높이다. 여러 줄 문자열은 마지막 칸(7번)에 둔다.
- pandol 폰트는 한글 2,350자 + ASCII만 지원한다. `…“”‘’『』—` 등은 쓰지 않는다.
- PowerShell 변수·함수 이름은 대소문자 구분이 없다(`$A`/`$a` 충돌, 함수 `Py`가 `py` 명령을 가림).
- 파일 다운로드·게임 폴더 변경은 사용자 확인 후(`CLAUDE.md` 3-3).
