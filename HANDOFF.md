# HANDOFF — MBB Toybox 인계 문서

마지막 갱신: 2026-11-24 · @claude

이 저장소는 Mount & Blade: Warband용 Prophesy of Pendor(PoP) 통합 모듈을 **컴파일 txt 수준 병합**으로 만들고 기록한다. 작업 규칙은 `CLAUDE.md`, 게임별 사실은 `games/mount-blade-warband.md`, 한글화·이관의 단계별 기록은 `reports/Mount & Blade Warband PoP pandol 한글화·아이템 이관 정리 (반영·누락·스킬 계획).md`.

## 1. 현재 상태 (2026-11-24)

| 항목 | 내용 |
| --- | --- |
| 기준점 | Warband 1.174 (Steam) + PoP 3.9.5 (Workshop 875202420), **실행은 WSE2 x64** (`mb_warband_wse2_x64.exe --module "Prophesy of Pendor Complete" --no-intro`) |
| 게임에 설치된 모듈 | `Modules\Prophesy of Pendor Complete` 하나를 사용. `Modules\pandol`은 참고 원본 |
| 구성 | PoP 3.9.5 + PoP Optimized Textures 3.5 + Al-Aziz 1.5 + **Immersive Pendor 0.45b(우선)** ⊕ **Pendor Enhanced 1.0** + 위키 트윅 11개 + 후처리 FIX-1·2 + **pandol 한글화·아이템 오버레이** |
| 한글화 | CSV 19,481/20,113키(96.9%) + `item_modifiers`·`skins` + txt의 화면 문자열 207개. 사용자가 표시 확인. 2026-11-24 설치본 전체 키 대조: 화면에 영어로 남던 키는 이식 메뉴 5개(세력 복벽·마을 지원)뿐이었고 `features.json`의 `ko`로 보충함. 나머지 미등록 키는 변수·숫자만 있거나 표시되지 않는 키(예약 스킬, PCTF 보관 병종, 의도적으로 뺀 `trp_player`) |
| 아이템 | 1,823개(M3 시점)에서 **2,834개**. pandol 전용 1,193개 중 누적 1,170개 이식, 23개는 pandol에도 모델이 없어 제외 |
| 전투 효과 | `pp_item_hit_effects`: 무기 23종, 전용 갑옷 35종. 싱글 미션 40개에 연결, 멀티플레이·튜토리얼 제외 |
| 설명·보너스 | 178개 아이템에 설명·`[효과]` 표시(사용자 확인), 18개 아이템의 소지 스킬 보너스 |
| 획득 | 일반 542개는 상점, 희귀 598개는 7일 재입고 때 상인별 30% 확률로 1개(3만 이상은 등장 1/3), 30개는 치트 메뉴만. 상점 표시는 사용자 확인 |
| 검증 | 정적 검증 오류 0. 2026-11-23 19:18~19:47 사다리 공성, 투기장 3회, 골목 전투, 저장, 정상 종료(exit 0) 로그 통과. **2026-11-24 19:07 재빌드(10단계까지) 결과가 설치된 Complete와 파일 5,890개 바이트 일치** |
| 세이브 | 새 게임 권장. 기존 세이브도 로드·전투·저장 통과, 장기 진행은 미확인 |
| PCTF | 커스텀 병종 트리 모드를 Complete에 설치함. 상세는 5-1절 |
| pandol 고유 기능 | 24개 설치(모두 기본 꺼짐, 캠프 → 모드 설정 → `pandol 기능`). 게임 내 동작 확인은 인벤토리 정렬·신규 마을 모병, 나머지는 설치·로드·정상 종료까지. 상세는 5-2절 |
| Pendor Tweaks | **설정 29개 설치**(빌드 11단계, 캠프 → 모드 설정 → `Pendor Tweaks`) + 최대값 빌드 설정(스킬 최대 15). 경제·부대·사기·모병·스킬 상한은 게임 내 확인, 성장(경험치·숙련도·포인트) 배율은 미확인. 상세는 5-3절 |
| 공유 | **개인용**. Immersive(2026-11-19 README)와 pandol 모두 재배포 불가. 모듈·번역·오버레이를 git이나 외부에 올리지 않음 |
| git | **로컬 전용**(원격 없음). 작업 브랜치 → `develop` 병합까지, 푸시·PR 없음 |

## 2. 다시 만들기

1. `download\`에 입력 압축(파일명·출처는 설치 정리 문서)과 `build\pandol_overlay`가 있는지 확인한다.
2. 기존 모듈을 백업·제거한 뒤 PowerShell에서 `pwsh -File tools\build_complete.ps1`를 실행한다(Git Bash에서 실행하면 GNU tar가 잡혀 1단계에서 실패). 압축 해제 → I·U 조립 → txt 병합 → 후처리 → 검증 → 모듈 조립 → 최종 검증 → **8단계 오버레이 적용 → 9단계 PCTF 생성기 적용 → 10단계 pandol 기능 이식** → **11단계 Pendor Tweaks** 순서이고, 실패하면 그 단계에서 멈춘다. `-NoTweaks`는 11단계만 건너뛴다. 먼저 `-Dst build\<폴더>`로 시험 빌드해 `overlay.py compare`로 확인하는 것을 권장한다.
3. 기본 통합 모듈만 만들려면 `-NoOverlay`(8·9단계 생략), PCTF 미적용 모듈은 `-NoPctf`(9단계 생략)를 붙인다. 기본 빌드의 txt 해시 기준은 `tools\wbmerge\logs\complete_txt_sha256.txt`다.
4. **오버레이는 PCTF·pandol 기능 미적용 상태 기준이다.** 9·10단계가 바꾸는 txt(`troops`·`scripts`·`menus`·`presentations`·`quick_strings`·`variables`·`strings`·`simple_triggers`·`mission_templates`·`conversation`·`particle_systems`)와 `languages\en\quick_strings.csv`·`game_strings.csv`는 Complete에서 직접 고치지 말고 생성기(`tools\pctf\core_patch.py`, `tools\wbmerge\port_features.py`와 `features.json`)를 고친 뒤 다시 빌드한다. 그 밖의 파일을 고쳐 오버레이를 다시 저장할 때는 `-NoOverlay -Dst <A>` 빌드와, Complete 사본에서 위 파일들을 `-NoPctf -Dst <B>`(10단계도 끄려면 `features_selected.txt`를 비운 빌드)의 것으로 바꾼 폴더를 `overlay.py capture <A> <그 폴더> build\pandol_overlay`로 비교한다.
5. 설치 절차(게임 종료 확인 후): `-Dst build\<폴더>`로 빌드 → `overlay.py compare <Complete> build\<폴더>`로 바뀐 파일 확인 → 바뀐 파일과 세이브를 `backup\<이름>_<날짜>`에 복사 → 바뀐 파일만 Complete에 복사 → 다시 compare해 변경 0 확인. 10단계가 `features_layout.json`을 갱신하면 커밋한다.
6. 2026-11-24 F0: 오버레이의 `languages/en/troops.csv` 기록 해시가 이름 초기화 수정 전 값이라 갱신했다(이전 매니페스트 `backup\f0_overlay_manifest_2026-11-24`).

## 3. 핵심 파일

| 경로 | 내용 |
| --- | --- |
| `tools/build_complete.ps1` | 전체 빌드(1~7단계), 오버레이(8), PCTF 생성기(9), pandol 기능 이식(10), Pendor Tweaks(11, `-NoTweaks`로 생략). 생성기가 쓴 txt·`languages`·`module.ini`만 복사 |
| `tools/port.ps1`, `tools/wikicode.ps1` | 위키 트윅 11개 이식(위키 원문은 git 제외 `build\wiki\sec`) |
| `tools/wbmerge/` | 병합기·검증·테스트·후처리·이식·오버레이. 사용법 `tools/wbmerge/README.md` |
| `tools/wbmerge/port_features.py`, `pf_hooks.py`, `pf_settings.py` | pandol 고유 기능 이식기, 기존 흐름 연결(훅), 설정 화면 생성 |
| `tools/wbmerge/features.json`, `features_selected.txt`, `features_layout.json` | 기능 정의 46개(시작점·훅·토글·메모), 빌드에 넣을 기능 목록, 추가 변수·트리거 순서 고정(세이브 호환) |
| `tools/wbmerge/test_port_features.py` | 이식 시험. `--quick`은 빌드 선택 목록만(약 16초), 기본은 46개 전수(수십 분) |
| `tools/wbmerge/third_party/wreck/` | 연산 시그니처 근거 헤더(Vetrogor/wreck `027c968`, MIT) |
| `tools/l10n/` | 번역 키 추출·원본 대비 재사용 분류 |
| `tools/pctf/phase0_audit.py` | 커스텀 병종 Phase 0 감사 |
| `tools/pctf/core_patch.py`, `tools/pctf/test_core.py` | PCTF 생성기(원본 모듈 txt → 패치된 txt)와 논리 시험(연산 해석기, 실제 빌드 확인 포함) |
| `docs/ui/` | PCTF UI/UX 명세 분석(`00`~`07`), 계획(`09`), 구현 추적(`08`) |
| `docs/pendor-tweaks-design.md` | Pendor Tweaks(인게임 수치 조정) 설계·결과. 연결표 15절(22개)·15-2절(부대·사기 7개)·15-1절(최대값 빌드 설정), 기능별 실측 연결 지점과 겹침 4절 |
| `tools/wbmerge/ptw_tweaks.py`, `test_ptw_tweaks.py` | Pendor Tweaks 생성기(11단계, 훅 result·param·before·after·tick·custom, 대상 스크립트·메뉴, build 설정)와 시험(항등·보정 블록 제거 시 원본 복원·배치·검증·보정 해석, 약 5초). 시험 기본 입력 `build\features_build`(10단계 출력) |
| `tools/wbmerge/tweaks.json`, `tweaks_selected.txt`, `tweaks_layout.json` | 설정 정의 29개(키·종류 pct/add/val·기본·범위·적용 시점·훅)와 `build`(skill_max 15, attribute_required_per_skill_level 3), 빌드에 넣을 설정, 변수 배치 고정(`base` 1602 = 입력 1,538 + 채움 64, 뒤에 `ptw_` 62개) |
| `reports/` | 리서치·설치·문제 해결 정리 문서, `archive/INSTALL_LOG.md`(이전 기록) |
| `research_notes/` | 리서치 원자료 노트 4개 |
| `build/pandol_overlay/`(git 제외) | 재빌드에 필요한 한글화·이관 변경분 약 1.16GB. **이 PC에만 있음** |
| `build/pandol_audit/`(git 제외) | 단계별 조립 스크립트(`l*_build.py`, `m*_build.py`)와 측정 결과 |
| `backup/`(git 제외) | 단계별 변경 전 파일과 세이브. 이관은 `pandol_m5c_2026-11-23`, PCTF는 `pctf_*`, 메뉴 번역·PCTF 고유 아이템 수정 전은 `l10n_pctfuniq_2026-11-24`(`scripts.txt`·`game_menus.csv`·세이브), pandol 기능은 `pf_f2`~`pf_f7_2026-11-24`(최신 `pf_f7`), Pendor Tweaks는 `ptw_*_2026-11-24`(5-3절) |

## 4. 결정 기록

- 빌드 방식: PoP 소스 비공개·디컴파일 왕복 미입증 → 원본(B) 기준 이름 기반 3-way 병합.
- 충돌 시 Immersive 채택. 같은 기능 중복(경호원·둔기 명령)은 Immersive 구현만. Enhanced 미로드 원격 영지개선 진입 대화 제외.
- 위키 트윅 9g·2t는 Enhanced 구조와 상호 배타라 제외.
- 무태그 ID: 연산 시그니처로 판정, 문자열(str)은 레지스터와 구분 불가라 제외.
- VC 장비: 정책상 VC 바이너리는 비VC 모드 사용 금지(원문 미확인) → **보류**. NW는 다루지 않음.
- pandol 아이템은 **전량 이관**, NPC 전용 스킬은 **플레이어에게 개방**(사용자 결정). 범위 공격은 살아 있는 적 사람만 맞게 보호.
- pandol의 영웅 강화·사기·전역 피해 공식은 Immersive 전투를 바꾸므로 옮기지 않고, **아이템에 묶인 효과만** 통합. 여기에 의존하는 10개 아이템 효과와 Alt·X 단축키 스킬은 제외.
- 나머지 품목은 **희귀 재고로 판매**(사용자 결정). 가격 하한 3,000 / 효과 보유 30,000 / `Cloaked_Blade` 200,000.
- 재빌드는 단계 재생 대신 깨끗한 빌드 대비 **오버레이**로 통합. PCTF와 pandol 기능은 오버레이에 넣지 않고 빌드 9·10단계의 생성기로 붙인다(2026-11-24 F0).
- pandol 고유 기능: 62개 분류 후 권장 27개와 사용자가 고른 세계 시스템 10개가 대상. **모두 기본 꺼짐**, 설정 화면에서 켠다. pandol 전용 병종·메시·템플릿이 필요한 기능은 옮기지 않는다. 사기 시스템에 의존하는 전투 나팔은 2026-11-23 결정에 따라 제외.
- 추가 전역 변수와 단순 트리거의 순서는 `features_layout.json`으로 고정한다. 전역 변수가 세이브에 번호로 저장되어, 순서가 바뀌면 기존 세이브 값이 다른 변수로 읽힌다(2026-11-24 실측).
- Pendor Tweaks(2026-11-24): 외부 초안을 저장소 기준으로 개정해 빌드 11단계 생성기로 구현. 캠프 메뉴는 건드리지 않고 모드 설정 화면에 버튼. 변수 접두사 `ptw_`(`pt_`는 party template과 겹침). 저장 0 = 기본값(원본 동작).
- Pendor Tweaks 범위는 사용자 지시로 초안의 ×100. '게임 안에서 못 바꾼다'고 처음 판단한 경험치·숙련도·레벨당 포인트는 매시간 변화량 추적(`ptw_tick`)으로, CKO 유지비는 개인 기사단 병종 주급 보정으로 구현(사용자 지시: 방법을 끝까지 찾을 것).
- PoP 원본 모드 설정에 이미 있는 전장 크기·증원 횟수·AI·기사단 장비 비용 등은 새로 만들지 않는다. 스킬 최대는 엔진 저장 한계 15(실측), `skills.txt`·`module.ini` 값은 로드 때만 읽혀 빌드 설정으로 둔다.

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
| pandol 고유 기능 | 설치됨. 미확인 항목·보류 목록·작업 방법은 5-2절 |
| Pendor Tweaks | 설정 29개 설치(5-3절). 남은 확인: 경험치를 실제로 얻는 전투 승리 뒤 성장 배율(경험치·숙련도·포인트), 평판·퀘스트·사업·기사단 주급·포로 탈출의 게임 내 수치, 무기 숙련 15에서 숙련도 상한 660 |
| VC 장비 층(`vc_plan.py`·`vc_import.py`) | 보류. 재개 시 `envmap_shader_Instanced` 대체 셰이더 처리 필요 |
| 게임 본체 변경 | `TexturesHD` → `TexturesHD_backup`, 본체 `Textures`에 Native 최적화 텍스처(원본은 `backup\native_optimized_textures`) |

## 5-1. PCTF 현재 상태 (2026-11-24)

| 항목 | 내용 |
| --- | --- |
| 무엇 | 미리 등록한 Pool 병종 270개로 트리(1~20개)를 짜고, 전용 화면으로 승급·모집·능력치·장비·이름·유형을 편집하는 싱글 전용 모드 |
| 설치본 | 전체 빌드 9단계 출력(병종 1,909개, PCTF 스크립트 52개, 메뉴 3개, Presentation 12개, 세이브 데이터 v5). 2026-11-24 장비 적용 수정(`8f76015`)은 생성기에 반영되어 있고, 19:07 설치본의 `pctf_apply_equipment`·`pctf_sample_edit`가 수정판과 같음을 확인 |
| 진입 | 캠프 → 행동 → `병종 공방 (PCTF)` → `PCTF 열기` |
| 장비 후보 | 장비 편집 분류 목록은 튜토리얼·연습용 44개만 빼고 전 아이템. 2026-11-24 사용자 지시로 `itp_unique`(전리품 미발생) 제외를 없애 고유 장비 407개(PoP 영주·국왕 장비 243, pandol 이관 164)를 넣음. 시험 `test_core.py` 통과, 게임 내 목록 표시는 미확인(화면 조작 권한 거부) |
| 재빌드 | 전체 빌드의 9단계가 자동 적용(2절). **설치된 Complete의 txt를 생성기 출력으로 통째로 바꾸지 말 것**(10단계 pandol 기능분이 사라짐). 생성기만 따로 돌릴 때는 `py -I -X utf8 tools\pctf\core_patch.py <PCTF 미적용 모듈> build\<새 폴더>` 후 바뀐 txt만 복사. 입력은 반드시 PCTF 미적용 상태(`-NoPctf` 빌드 또는 `backup\pctf_proto_2026-11-23\module`). 이미 적용된 입력은 생성기가 거부한다 |
| 시험 | `py -I -X utf8 tools\pctf\test_core.py` (실제 빌드로 12개 화면의 최근 결과 줄도 확인) |
| 결과 문서 | `reports/Mount & Blade Warband PoP PCTF MVP 정리 (트리 편집·전용 승급·모집·능력치·장비).md` |
| 진행 기록 | `docs/ui/08-implementation-tracking.md`(단계 3~8.9, 화면별 상태, 명세 미달) |
| 검증 | 단계마다 에이전트가 게임을 직접 조작해 확인. 독립 검증 세션(Fable 5.2) 2회, 지적은 모두 반영. 실제 전투는 사용자 지시로 제외 |
| 복구 | 설치마다 직전 파일과 세이브를 `backup\pctf_*_2026-11-24`에 둠(PCTF 마지막 설치 전 모듈 `pctf_eqfix`, 세이브 `pctf_eqbug`. 그 뒤 pandol 기능 설치 전 상태는 `pf_f2`~`pf_f7`). PCTF 전체 제거는 `backup\pctf_proto_2026-11-23\module`의 파일 5개로 되돌림 |
| 세이브 | 시험은 `sg01`(Ester1)로만, 저장하지 않고 강제 종료 후 해시 비교. `sg00`은 실제 진행 세이브라 시험에 쓰지 않음. `sg01`은 저장 검증 때 바뀐 상태로, 검증 전 상태는 `backup\pctf_mvp_2026-11-24\Savegames\sg01.sav`(에이전트는 세이브 폴더 쓰기 `Permission denied`라 사용자가 복사해야 함) |

## 5-2. pandol 고유 기능 현재 상태 (2026-11-24)

결과 문서: `reports/Mount & Blade Warband PoP pandol 고유 기능 추가 계획 정리 (기능 비교·이관 순서).md`(62개 분류, F0~F6·대화 훅 결과).

| 항목 | 내용 |
| --- | --- |
| 설치 24개 | 1단계 6(인벤토리 정렬·자동 포로·처치 수·군사 동향/식량 보고·순찰 알림 축소·전장 미니맵), 2단계 5(말 이탈·강인함 회복·말 부상 감속·낙마 피해·기병창 파손), 3단계 5(사격 AI·창기병/방패 AI·AI 무기 교체·무게 페널티·주둔군 정렬), 세계 8(영주 포로 등용·주둔군 관리·포로 매각·세력 복벽·적 영토 감속·포로 탈출·마을 지원·신규 마을 모병) |
| 진입 | 캠프 → `[펜도르의 예언] 모드 설정` → 아래 `pandol 기능` 버튼 → 기능별 체크박스(기본 꺼짐, 세이브에 저장) |
| 게임 내 확인 | 설정 화면(켜기·끄기·저장·재로드·Esc·스크롤), 인벤토리 정렬(캠프 → 행동), 신규 마을 모병(꺼짐 3명 60데나르 → 켜짐 45데나르, 모집), 속도 콜백 인식(rgl_log), 설치마다 로드·정상 종료·스크립트 오류 0 |
| 미확인 | 전투가 필요한 기능(자동 포로·처치 수·미니맵·말 이탈·강인함 회복·말 감속·낙마 피해·창 파손·AI 3종), 시간 경과·AI 행동이 필요한 세계 시스템과 군사 동향·순찰 알림, 마을 메뉴의 `마을 지원` 표시, 무게 페널티(시험 세이브 캐릭터가 힘 435라 0), 대규모 전투 부하 |
| 보류·제외 | 월드맵 전투력 표시(트리거·문구 설정은 되나 지도에 안 보임, 원인 미확인), 부대 정렬(플레이어용 훅 없음), 전투 나팔(사기 의존), 진영 개혁·계약 용병단·기절 후 병사 조종·NPC 무기 2세트·전리품 자동 판매 등(pandol 전용 병종·메시·템플릿 필요) |
| 번역 | 이식 메뉴의 csv 줄은 10단계가 `game_menus.csv`에도 붙인다. pandol 한국어에 없거나 틀린 키는 `features.json`의 `ko`로 고친다(세력 복벽 본문은 pandol 번역이 통치권 주체를 뒤바꿔 수정, 마을 지원 선택지 2개는 pandol에 없어 보충). 게임 내 표시는 미확인 |
| 알려진 차이 | 기병창 파손의 아이템 구간 4개가 pandol과 담는 아이템 수가 다름(주 조건은 돌격창 속성). 낙마 피해·처치 수는 Complete에 없는 NPC 비교 분기가 꺼짐. 강인함 회복은 아스트라이아 조건을 빼고 60초마다 강철 피부만큼 회복. 적 영토 감속은 pandol 전용 부대 범위를 빼고 다시 씀 |
| 기능 추가 방법 | `features.json`에 시작점·`hooks` 작성 → `features_selected.txt`에 키 추가 → `test_port_features.py --quick` → 2절 설치 절차. 훅 종류는 `pf_hooks.py` 머리말과 `tools/wbmerge/README.md` |
| 복구 | 설치마다 직전 파일·세이브를 `backup\pf_f2`~`pf_f7_2026-11-24`에 둠. 기능 전체를 빼려면 `features_selected.txt`를 비우고 다시 빌드(추가 변수·트리거가 모두 빠지고 세이브의 해당 값은 무시됨). 일부만 빼면 변수·트리거 자리는 `features_layout.json`이 그대로 지킨다 |

pandol 기능 작업 시 주의:

- 훅 위치는 pandol 원본에서 이식 코드를 부르는 지점을 실측해 정한다. 시작점만 옮기는 측정은 훅 쪽 의존을 놓친다(진영 개혁이 그 예).
- 기존 레코드를 통째로 바꾸는 훅에는 `expect`로 Complete 현재 내용을 적어 원본이 바뀌면 멈추게 한다.
- 엔진 콜백(`game_*`)은 `pf_` 접두어를 붙이면 엔진이 못 찾는다. `add_script`로 원래 이름으로 넣는다.
- 지도 조작 자동화: 제자리에서는 시간이 흐르지 않는다. 마을·성은 깃발이 아니라 건물을 눌러야 들어간다. 체크박스는 한 번씩 누르고 1초 기다린다.

PCTF 작업 시 주의:

- 새 병종·스크립트·메뉴는 목록 끝에만 붙인다. 병종을 중간에 넣으면 기존 세이브의 영웅 이름이 밀린다.
- 데이터 슬롯은 `check_slot_ranges()`가 빌드 때 겹침을 검사한다. 새 구역은 여기에 등록한다.
- 호출한 스크립트의 실패 조건은 호출자로 전파된다. 스크립트 맨 바깥에 조건 연산을 두지 않는다.
- 게임 버튼(`create_game_button_overlay`)만 쓰고 크기(`overlay_set_size`)를 바꾸지 않는다. 글자 버튼은 쓰지 않는다(사용자 지시).
- 게임 글꼴에 `↓`·`▶` 같은 기호가 없다. 화면 문구는 한글과 ASCII만 쓴다.
- 게임 조작 자동화는 클릭을 누름·뗌으로 나누고(0.2초), 글자는 한 자씩 입력한다. 메뉴 스크롤은 클릭 뒤 처음으로 돌아간다.
- git 브랜치를 바꾸면 파일이 CRLF로 바뀔 수 있다. 패치 스크립트는 줄바꿈을 정규화해 비교한다.

## 5-3. Pendor Tweaks 현재 상태 (2026-11-24)

설계·연결표: `docs/pendor-tweaks-design.md`(15절·15-1절·15-2절).

| 항목 | 내용 |
| --- | --- |
| 구성 | 설정 29개: 부대 5(규모 가감·기본·통솔당·카리스마당·명성당), 포로 3(수용·매각 가격·영주 탈출 확률), 경제 5(모집 비용·주급 합계·구매·판매·사업 순이익), 성장 7(플레이어·동료·병사 경험치, 숙련도, 레벨당 속성·스킬·무기 포인트), 평판 3(명성·명예·관계), 퀘스트 2(경험치·금화), 기사단 1(개인 기사단 주급), 사기 3(가감·인원 감소·통솔 보너스). 최대값 빌드 설정: 스킬 최대 15, 스킬당 필요 속성 3 |
| 진입 | 캠프 → `[펜도르의 예언] 모드 설정` → 오른쪽 아래 `Pendor Tweaks` → 묶음별 숫자 상자(스크롤), 맨 아래 '최대값(빌드 설정)' 안내, `기본값으로`·`완료`·Esc |
| 범위 | 사용자 지시로 초안의 ×100. 배율 1~40000(구매·판매 1~20000), 가감 -5000~20000, 레벨당 포인트 -1~100(무기 -15~1500), 사기 가감 -100~100 |
| 바꾼 기존 레코드 | `game_start`·`wse_savegame_loaded` 끝에 `call_script ptw_validate`, 단순 트리거 #2(매시간) 맨 앞에 `call_script ptw_tick`, `prsnt_mod_options` 버튼 연산, 스크립트 19개·메뉴 1개에 보정 블록(try로 감쌈), `skills.txt` 최대 레벨(24개). 새 스크립트 `ptw_validate`·`ptw_reset`·`ptw_tick`, 화면 `prsnt_ptw_settings`. 단순 트리거 수 불변 |
| 값 | 저장 0 = 기본값. `ptw_validate`가 0을 기본값으로 바꾸고 범위로 자름(로드마다·새 게임·`완료`) |
| 게임 내 확인 | 설정 화면(입력·스크롤·저장·재로드·초기화·새 게임 기본값), 부대 규모 가감(918→928)·기본 100(915→1000), 포로 수용(35→55), 주급(232→155), 구매(139→279)·판매(38→76) 200%, 마을 모병 50%(120→60, 표시·차감), 사기(인원 200%·통솔 10%·가감 -20 → 목표 99→21), 스킬 10→11, 스킬 100 강제 → 화면·계산·세이브 모두 15, 약 1주일 시간 경과 중 `ptw_tick` 오류 0. 모든 시험에서 스크립트 오류 0, `sg00`·`sg01` 불변 |
| 미확인 | 성장 배율(경험치를 얻는 전투 승리 필요, 100% 미만은 엔진의 음수 경험치 처리도 미확인), 명성·명예·관계·퀘스트·사업·기사단 주급·포로 탈출·포로 가격의 게임 내 수치(정적·해석기 시험만), 무기 숙련 15에서 숙련도 상한 660, WSE2 없이 실행(시간 추적·포인트 연산은 WSE2 전용) |
| 세이브 | `sg02`(SKILLT, 스킬 15 강제 시험)는 시험이 만든 세이브. 지워도 됨 |
| 복구 | 설치마다 직전 파일과 세이브: `backup\ptw_p0`(P0 전), `ptw_p1`(P1 전), `ptw_range`(범위 확대 전), `ptw_all`(22개 전), `ptw_menu`(마을 모병 보정 전), `ptw_party_morale`(부대·사기·최대값 전), `ptw_skilltest`(스킬 강제 시험 전 정상 `scripts.txt`), 모두 `_2026-11-24`. 기능만 빼려면 `tweaks_selected.txt`를 비우고 다시 빌드(채움·`ptw_` 변수도 빠지고 세이브 값은 무시됨) |
| 설정 추가 방법 | `tweaks.json`에 키·훅 추가 → `tweaks_selected.txt` → `test_ptw_tweaks.py` → 2절 설치 절차. 빌드가 `tweaks_layout.json`을 갱신하면 커밋. 훅 종류는 `ptw_tweaks.py`와 `tweaks.json`의 `about` |

Pendor Tweaks 작업 시 주의:

- 변수 배치: 입력 변수가 `base`(1602)를 넘으면 11단계가 멈춘다. pandol 기능 변수가 64개 넘게 늘 때만 해당하며, 그때는 기존 세이브 호환을 따져 `base`를 새로 정한다.
- PoP 원본 모드 설정 화면에 이미 전장 크기·일반/공성 증원 횟수·기마 궁수 AI·궁수 재배정·패주·진형, 개인 기사단의 훈련 상승 확률·장비 비용·장비 지급 시간이 있다. 같은 설정을 새로 만들지 않는다(설계 4절).
- 게임 내 저장 시험은 `Save As`로 빈 칸에 저장하면 `sg01`을 바꾸지 않는다.
- 시간 추적(`ptw_tick`)은 병종 슬롯 180~189를 쓴다(상수 사용처 없음 확인). 새 기능이 이 구역을 쓰지 않게 한다.
- 스킬 엔진 상한 15 실측(2026-11-24): `troop_set_skill`로 100을 넣어도 화면·스크립트 값·세이브 모두 15. `build.skill_max`는 15를 넘길 수 없다.
- 사기 보고서의 '지도력' 줄은 표시용 전역 변수라 통솔 보너스 %가 반영되지 않은 값으로 보인다(합계는 반영).
- 숫자 상자에는 '-'를 직접 입력할 수 없다. 음수는 0에서 아래 화살표로 넣는다.
- 동료 수 제한은 별도로 없다. 동료 영입 대화가 `hero_can_join`만 검사하고, 이것이 부대 인원 한도(`game_get_party_companion_limit`)를 본다 → `부대 규모 가감`이 함께 조정한다.

## 6. 주의

- 새 모듈 폴더를 만들지 말 것 — 사용자 지시: 단일 모듈만 유지(중간 조립은 `build\`).
- 새 레코드는 각 목록 끝에만 추가한다. ID가 위치 기반이라 중간 삽입은 참조를 깨뜨린다.
- 게임 파일을 바꾸기 전 게임이 꺼져 있는지 확인한다. `rgl_log.txt`는 게임 **종료 시** 기록된다.
- 인벤토리 추가 설명은 칸 하나가 한 줄 높이다. 여러 줄 문자열은 마지막 칸(7번)에 둔다.
- pandol 폰트는 한글 2,350자 + ASCII만 지원한다. `…“”‘’『』—` 등은 쓰지 않는다.
- PowerShell 변수·함수 이름은 대소문자 구분이 없다(`$A`/`$a` 충돌, 함수 `Py`가 `py` 명령을 가림).
- 파일 다운로드·게임 폴더 변경은 사용자 확인 후(`CLAUDE.md` 3-3).
