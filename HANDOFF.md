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
| PCTF(커스텀 병종·승급 트리) | **시험 패치가 Complete에 적용됨**(`tools/pctf/proto_patch.py`, 파일 5개: troops·scripts·menus·presentations·quick_strings). 2026-11-23 20:58 실행에서 기존 세이브 로드·시험·저장·정상 종료. 세이브 파일에 슬롯·능력치·숙련도·스킬은 기록. 21:05 재로드에서 슬롯·STR 유지, **이름·일반 병종 장비는 초기화**되지만, `wse_savegame_loaded` 재적용으로 **재로드 복원과 한글 입력 통과**(21:24 게임 내 확인). 이름은 세이브에 남는 영웅 데이터 병종 이름 방식 권장. 재적용 패치 전 시험 세이브는 `backup\pctf_proto_2026-11-23\Savegames_test1`. 두 갈래 승급과 승급 병종의 전투 참가 확인(21:32). 런타임 편집 장비는 21:35 파티 화면에 반영되지 않아, `troop_equip_items`를 넣은 패치를 설치해 21:46 착용 칸과 파티 화면 외형 반영을 확인함. 전투 착용과 재로드 복원은 사용자 확인으로 **Phase 0 종료**. **Phase 1 Core**는 `tools/pctf/core_patch.py`(병종 1,209→1,750, 트리 8개×31노드+예비 22, 이름 보관 영웅 270)로 빌드해 **Complete에 설치함**(`presentations.txt`는 원본 복귀), 논리 시험(`test_core.py`)·정적 검증 통과. 22:00 새 게임에서 병종 1,750개 로딩, 초기화, 시험 편집, 오류 탐지, 초기화, 끄기 확인. 22:12 게임 재실행 후 `sg01` 복원 통과. **PCTF 도입 전 세이브의 로드는 미확인**(사용자가 건너뜀). 문서 `reports/Mount & Blade Warband PoP PCTF Phase 1 Core 정리 (Pool·저장·검증).md`. **Phase 2 Workshop**(선택·이름·유형·복제·개별 초기화, 데이터 v2)을 **Complete에 설치함**(빌드 `build\pctf_workshop`), 논리 시험·정적 검증 통과. 22:22 화면 배치는 정상이나 닫기 외 버튼도 화면을 닫는 문제 발견. Presentation 플래그 2로 일반 버튼은 해결됐으나 콤보 화살표가 계속 화면을 닫았고, 다음 프레임 재시작도 실패함. 캠프 메뉴의 기존 화면처럼 `presentation_set_duration 0` 없이 `start_presentation`만 호출하는 `build\pctf_workshop4`의 `presentations.txt`를 **설치함**. 사용자가 이어서 다음 단계를 지시했으나 화살표 결과는 명시되지 않았고, 22:42 실행은 저장 없이 끝나 Workshop의 저장·복원은 미확인. 설치 전 파일과 세이브는 `backup\pctf_workshop4_2026-11-23`. **Phase 3 장비 편집기**(칸 9개, 무기 분류 12종, 12개씩 쪽 넘김, 고유·튜토리얼·연습용 제외, 데이터 v3, Pool 보장 플래그 전체)를 설치했으나 글자 버튼 UI를 사용자가 거부함(2026-11-24). 자체 아이콘 화면도 버튼이 동작하지 않아 폐기. 사용자 지시로 **게임 기본 인벤토리 화면 방식**으로 교체: PoP 기사단 장비 화면(`menu_upgrade_screen`)처럼 보관 영웅 `trp_pctf_wardrobe`를 잠시 플레이어로 두고 대역 `trp_pctf_dummy`를 `change_screen_equip_other`로 연 뒤, 돌아오면 플레이어를 복구하고 대역 장비를 병종에 적용. 메뉴 `menu_pctf_equip`(분류 11종, 쪽 넘김). `build\pctf_equipment3`을 Complete에 설치함(설치 직전 파일 5개와 세이브는 `backup\pctf_equipment3_2026-11-24`). 사용자 보고: 플레이어 캐릭터창의 이름이 바뀌지 않음. 보관 영웅에도 선택 병종의 이름·외형을 복사하는 수정을 `build\pctf_equipment4`의 `scripts.txt`로 **설치함(게임 내 미확인)**. 설치 전 파일과 세이브는 `backup\pctf_equipment4_2026-11-24`. 프리셋·무작위 구성·기존 병종 장비 복사·이름 필터는 미구현. 말 갑옷은 Warband에 별도 칸이 없어 제외. `sg01`은 22:09 저장본 그대로라 v1→v2 이전의 저장·재로드도 미확인. 설치 직전 Core 상태의 파일 5개와 세이브는 `backup\pctf_workshop_2026-11-23`. `sg00`은 시험 패치 세이브라 불러오지 말 것, 시험은 `sg01`로. 설치 직전 세이브는 `backup\pctf_proto_2026-11-23\Savegames_test3`. 게임 종료 시 저장이 실행될 수 있음(21:56 로그). Core는 시험 패치와 병종 번호가 겹치므로 PCTF 미적용 원본(`backup\pctf_proto_2026-11-23\module`)에서 빌드하고, 시험 세이브가 아닌 원본 세이브나 새 게임으로 시험할 것. 설치 직전 세이브는 `backup\pctf_proto_2026-11-23\Savegames_test2`. **현재 `sg00.sav`는 시험 데이터가 든 세이브**이고 시험 전 원본은 `backup\pctf_proto_2026-11-23\Savegames\sg00.sav`. 메뉴: 캠프 → 행동 → `PCTF 저장 시험`. 모듈 복구: `backup\pctf_proto_2026-11-23\module`의 같은 파일 5개를 되돌림. 문서 `reports/Mount & Blade Warband PoP PCTF Phase 0 Audit 정리 (병종 ID·슬롯·승급·메뉴).md` |
| 플레이어 이름 초기화 | 캐릭터창에서 이름을 바꿔도 닫으면 `플레이어`로 돌아옴. 원인은 한글화 `languages\en\troops.csv`의 `trp_player`·`trp_player_pl` 항목(PoP 원본에 없음). 두 줄을 뺀 파일을 Complete와 `build\pandol_overlay\files\languages\en\troops.csv`에 **설치함. 2026-11-24 게임 내에서 이름 유지 확인(해결)**. 이전 파일은 `backup\player_name_fix_2026-11-24\troops.csv` |
| PCTF UI/UX 명세 v1.0 | `D:\Download\PCTF_PoP395_UI_UX_Interaction_Spec_v1.md`의 1단계 분석 문서 9종을 `docs/ui/`에 작성(2026-11-24). UI 코드는 아직 작성 안 함. 승급 대상 쓰기 연산이 없어 사용자 결정으로 **전용 승급 화면** 채택(D1). 상세 계획 `docs/ui/09-core-screens-plan.md`. 사전 시험 메뉴 `tools/pctf/upgrade_probe.py`를 `build\pctf_upgrade_probe`에 빌드함(입력 `build\pctf_equipment4`, 변경 파일 `menus.txt`·`quick_strings.txt`, 2026-11-24 Complete에 설치함. 설치 전 파일과 세이브는 `backup\pctf_upgrade_probe_2026-11-24`). **1차 결과: 승급 대상이 없는 병종은 경험치를 넣어도 승급 가능 0**, 대상이 있는 병종은 200/200. 병력 제거는 건강한 병력부터. 숨은 대상과 승급 가능 수 회수를 재는 2차 메뉴 `build\pctf_upgrade_probe2`를 Complete에 **설치함**. 09:25 게임 내에서 승급 가능 수를 0으로 만들면 기본 승급 버튼이 비활성됨을 확인. 0 이후 경험치·전투 재누적은 사용자가 시험을 건너뛰어 미확인(S33 시험에서 확인). 설치 전 파일과 세이브는 `backup\pctf_upgrade_probe2_2026-11-24`. UI 프로토타입(S01 메인, S10 트리 관리, 초기화 확인창)을 `core_patch.py`에 추가해 `build\pctf_ui_proto`로 빌드함(입력 `backup\pctf_proto_2026-11-23\module`, 변경 `menus`·`presentations`·`quick_strings`, 시험 메뉴 제거, 논리 시험 통과). 2026-11-24 Complete에 설치, **게임 내 통과**(메인, 트리 선택, 확인창 취소·실행, 공방 이동, 캠프 복귀). 설치 전 파일과 세이브는 `backup\pctf_ui_proto_2026-11-24`. 다음 단계 v4 Graph 데이터(슬롯 4600~6939, 분기 최대 4, 합류 허용, v3 자동 이전)를 `core_patch.py`에 구현해 `build\pctf_graph_v4`로 빌드함(논리 시험 통과, Pool 기본 승급 연결은 유지). 이어서 S11 트리 편집기(`prsnt_pctf_editor`)와 S10의 Graph 기준 계산을 구현해 `build\pctf_s11`로 빌드함(입력 `backup\pctf_proto_2026-11-23\module`, 변경 `scripts`·`presentations`·`quick_strings`, 논리 시험 통과). 2026-11-24 Complete에 **설치함(게임 내 미확인)**. 설치 전 파일과 세이브는 `backup\pctf_s11_2026-11-24`. `sg01`은 09:48에 다시 저장되어 승급 시험 병력이 들어 있을 수 있음(08:53 저장본은 `backup\pctf_upgrade_probe2_2026-11-24\Savegames`). 편집 결과는 전용 승급 화면 S33 전까지 실제 승급에 반영되지 않음. 10:45 캡처에서 승급 대상 이름 겹침 확인, 사용자 지시로 편집기의 모든 조작을 게임 기본 버튼으로 교체하고 부모·대상을 가운데 정렬한 `build\pctf_s11b` 빌드(설치본 대비 `presentations.txt`만 변경, 논리 시험 통과). Complete에 **설치함(게임 내 미확인)**. 설치 전 파일과 세이브는 `backup\pctf_s11b_2026-11-24`. 11:22 `build\pctf_s11b`는 게임 버튼에 overlay_set_size 720을 줘 버튼이 화면만큼 커지고 뒤집힘(원인: PoP의 800은 버튼이 아니라 다음 글자의 크기, 버튼 크기는 비율이 아닌 화면 단위). 크기 조절을 없애고 기본 크기 기준으로 목록 8행·66 간격으로 재배치한 `build\pctf_s11c` 빌드(`presentations.txt`만 변경, 논리 시험 통과). Complete에 설치. **11:36 캡처로 버튼 모양·이름 표시·겹침 없음 확인**. 11:37~11:40 캡처로 쪽 넘김, 선택 이동, 추가·연결·분리 목록, 제거·Root 확인창 표시를 확인. 발견한 문제(말단 분리의 빈 화면, 부모 있는 노드의 Root 확인창, 연결 목록의 Root·조상, 취소 시 쪽 초기화, `다음` 버튼 높이)를 고친 `build\pctf_s11d` 빌드(`scripts`·`presentations`·`quick_strings` 변경, 논리 시험 통과). Complete에 설치, 설치 전 파일과 세이브는 `backup\pctf_s11d_2026-11-24`. **2026-11-24 12:02 에이전트가 게임을 직접 조작해 트리 2에서 확인: 노드 추가, 연결 후보 제외, 연결, 말단 분리·부모 있는 노드의 Root 지정 차단, 머무르기, 변경 버리기, 적용 유지, 노드 제거 통과. 시험 노드는 제거해 31노드로 복구하고 저장 없이 종료**. 게임 창 조작은 클릭을 누름·뗌으로 나눠야 인식됨. 12:15 측정 메뉴(`build\pctf_s33_probe`, 현재 Complete에 설치됨, 설치 전 파일과 세이브는 `backup\pctf_s33_probe_2026-11-24`)로 승급 가능 수가 0 이후 경험치로 다시 쌓임을 직접 확인, 실제 전투 누적은 미확인. **S33 전용 승급**을 `core_patch.py`에 구현해 `build\pctf_s33`로 빌드(Pool 승급 대상을 안내 병종으로 변경, `game_get_upgrade_cost`로 기본 승급 차단, 병종 1,753개, 논리 시험 통과). Complete에 설치, 설치 전 파일과 세이브는 `backup\pctf_s33_2026-11-24`. **2026-11-24 12:24~12:26 에이전트가 게임을 직접 조작해 확인: 병종 1,753개에서 `sg01` 로드, 파티 화면 기본 승급 차단(`Can't upgrade: not enough money`, 인원 유지), S33 목록·대상·수량, 3명 승급(10->7, 2->5, 60디나르), 승급 가능 0일 때 거부, 편집기에서 새로 연결한 `Reserve 01`로 승급, 전원 승급 시 스택 제거와 선택 해제 통과. 저장 없이 종료**. **실제 전투 뒤 승급 가능 수 증가는 사용자 지시로 검증 제외**. 이어서 S22 능력치·S30~S32 모집·S50 검증 센터를 구현해 `build\pctf_mvp2`를 Complete에 설치, 게임 내 전 항목 통과(정리 문서 `reports/Mount & Blade Warband PoP PCTF MVP 정리 (트리 편집·전용 승급·모집·능력치·장비).md`). 저장 검증으로 `sg01`이 저장된 상태로 남음(검증 전 상태는 `backup\pctf_mvp_2026-11-24\Savegames\sg01.sav`, 에이전트는 세이브 폴더 쓰기가 `Permission denied`로 막혀 복원 못 함). develop 병합 후 `feat/pctf-remaining`에서 장비 편집 취소, 트리 이름 변경·비우기·복제, 도움말을 구현해 `build\pctf_rest`를 설치, 게임 내 통과(설치 전 파일과 세이브 `backup\pctf_rest_2026-11-24`). 이어서 `feat/pctf-presets`에서 프리셋(세이브 안 슬롯 3개)·설정·미리보기를 구현해 `build\pctf_presets2`를 설치, 게임 내 통과(설치 전 파일과 세이브 `backup\pctf_presets_2026-11-24`). 이어서 `feat/pctf-active-filter`에서 활성 트리 지정과 편집기 보기 필터를 구현해 `build\pctf_active`를 설치, 게임 내 통과(설치 전 파일과 세이브 `backup\pctf_active_2026-11-24`). 이어서 `feat/pctf-tree-count`에서 트리 수 1~20(설정 화면), 트리 목록 쪽 넘김, 편집기 이름 검색을 구현해 `build\pctf_treecount`를 설치, 게임 내 통과(설치 전 파일과 세이브 `backup\pctf_treecount_2026-11-24`). 이어서 독립 검증(Fable 5.2 세션) 지적을 `feat/pctf-verify-fixes`에서 반영해 `build\pctf_fixes`를 설치, 게임 내 통과(설치 전 파일과 세이브 `backup\pctf_fixes_2026-11-24`). 남은 명세 차이는 `docs/ui/08-implementation-tracking.md`의 `현재 설치본의 명세 미달`에 있다. 이어서 UI 개선 15건을 `feat/pctf-ux`에서 반영해 `build\pctf_ux` 설치, 게임 내 통과(설치 전 파일과 세이브 `backup\pctf_ux_2026-11-24`). 설치 전 파일과 세이브는 `backup\pctf_s11c_2026-11-24`. 기본 장비 화면 게임 내 확인도 남음 |
| pandol 고유 기능 추가 | **검토만 완료, 미구현**(2026-11-24). 62개 분류: 권장 27, 개별 결정 19, 중복 보류 7, 제외 7, 확인 필요 2. 문서 `reports/Mount & Blade Warband PoP pandol 고유 기능 추가 계획 정리 (기능 비교·이관 순서).md`. **현재 `build\pandol_overlay`는 PCTF 이전 상태라 `build_complete.ps1` 재빌드 시 PCTF가 사라짐.** 구현 전에 PCTF와 기능 패치를 단일 빌드로 통합할 것 |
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
