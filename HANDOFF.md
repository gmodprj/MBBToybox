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
3. 결과 txt 해시 기준: `tools\wbmerge\logs\complete_txt_sha256.txt`(FIX-1·2 반영 상태, 오버레이 적용 전).
4. `build\pandol_overlay`가 있으면 빌드 8단계에서 한글화·pandol 이관을 적용한다. 기본 통합 모듈만 만들려면 `-NoOverlay`.

## 3. 핵심 파일

| 경로 | 내용 |
| --- | --- |
| `tools/build_complete.ps1` | 전체 빌드 |
| `tools/port.ps1`, `tools/wikicode.ps1` | 위키 트윅 11개 이식(위키 원문은 git 제외 `build\wiki\sec`) |
| `tools/wbmerge/` | 병합기·검증·테스트·후처리. 사용법 `tools/wbmerge/README.md` |
| `tools/wbmerge/port_items.py` | pandol 아이템·아이템 트리거 이름 기반 이식(`test_port_items.py`로 검증) |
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
| 한글화·pandol 이관 | 계획 단계(2026-11-23) — `Modules\pandol\languages\en`이 한국어 번역본으로 확인되어 기존 "원문 전량 번역" 계획을 대체. Complete 키 94.4% 재사용, 새 번역 1.1천 키. 아이템은 P 전용 1.2천 개 중 스킬 계열 150개 우선. L0 파일 적용 완료(2026-11-23, 백업 `backup\pandol_port_2026-11-23`), WSE2 x64에서 캐릭터 생성 메뉴 한글 정상 확인. 종료 로그 통과(치명 오류 없음, 저장 성공). L1 적용 완료(2026-11-23, 2.0만 키 중 1.8만 키, 백업 `backup\pandol_l1_2026-11-23`, 조립 `build\pandol_audit\l1_build.py`). L1 로드·정상 종료 확인(10:44~10:45 로그, 치명 오류 없음, 경고 수 L0와 동일). 캠페인 미진입으로 보여 마을·대화·인벤토리·전투·설정 표시는 미확인. L2 적용 완료(2026-11-23, 18,331키·91.1%, 백업 `backup\pandol_l2_2026-11-23`, 조립 `build\pandol_audit\l2_build.py`), L2 후 세이브 불러오기·저장·정상 종료 로그 통과(11:02~11:08, 치명 오류 없음). 마을·대화·인벤토리·전투·설정의 한글 표시는 로그로 판별 불가해 미확인. pandol 번역은 원문이 같아도 다른 내용이 붙은 키가 있어 재사용 시 숫자·길이 검사 필요. L3~L5 일괄 번역 적용(2026-11-23, 새 번역 1,184키, 12개 분류 19,481/20,113키, 장비 접두어·얼굴 항목 추가, 백업 `backup\pandol_l3_2026-11-23`, 조립 `build\pandol_audit\l3_build.py`). 적용 후 게임 표시는 미확인. txt의 `{!}` 문자열 중 화면 표시 207개를 txt 7개에 직접 번역(ID 구조 유지, 백업 `backup\pandol_l4_2026-11-23`, 조립 `build\pandol_audit\l4_build.py`). 디버그·내부 문자열은 영어 유지. 적용 후 기존 세이브 불러오기·11분 플레이·저장·정상 종료 로그 통과(11:39~11:50, 치명 오류 없음). txt 한글의 화면 표시는 로그로 판별 불가해 미확인. 재빌드하면 이 변경이 사라짐(L6 통합 필요). 사용자가 표시 문제없음을 확인(2026-11-23). M0 완료: 이관 대상 158개(`build\pandol_audit\m0_scope.csv`), 공유 피격 트리거에 75개 묶임, 게임 폴더 변경 없음. M1 완료: `tools/wbmerge/port_items.py`로 159개 시험 이식(`build\m1_port`), 이식·항등 테스트와 `validate.py` 통과, 게임 폴더 변경 없음. 사용자 결정으로 NPC 전용 스킬 33개 아이템을 플레이어에게 개방(`--unlock-npc-skills`), 범위 공격 16종은 살아 있는 적 사람만 맞도록 보호. 게임 내 동작·밸런스 미검증. M2 적용: 메시 499·재질 110·텍스처 261(약 217MB)과 `module.ini` 2줄 추가(백업 `backup\pandol_m2_2026-11-23`, `tools/wbmerge/port_resources.py`), 누락·충돌 0. 아이템 txt는 미적용. 리소스 추가 후 세이브 로드·저장·정상 종료 로그 통과(12:56~13:03, 치명 오류 없음). 새 경고 `Duplicate mesh prtcl_dust_a` 1건은 M3 때 추출본에서 제거, 로드 시간 22초→46초는 다음 실행에서 재측정. M3 적용: 아이템 159개·파티클 8·메시지 24, 한글 이름 318키, 치트 아이템 찾기 범위 확장, 중복 메시 제거(백업 `backup\pandol_m3_2026-11-23`, 세이브 사본 포함, `build\pandol_audit\m3_build.py`). 게임 로드·외형·스킬 발동 미확인. M3 범위가 스킬 아이템뿐이라 P 전용 1,034개가 빠져 있음을 사용자가 지적. 사용자 지시로 1,011개·약 921.5MB 전량 적용(2026-11-23, Complete 아이템 2,834개, 백업 `backup\pandol_m3b_2026-11-23`, `build\pandol_audit\m3b_build.py`), 23개는 pandol에도 모델이 없어 제외. 적용 후 실행·전투 진입·저장·정상 종료 로그 통과(16:41~17:00, exit 0, 이식 BRF 중복 0, 시작~게임 생성 34초). 발견 결함 2건 수정 적용(2026-11-23, 백업 `backup\pandol_m3c_2026-11-23`, `build\pandol_audit\m3c_build.py`): 장갑 33개의 오른손 메시 27종(LOD 포함 62개) 추가, `pandol_port_mat2`의 대문자 `.DDS` 레코드 1개를 소문자로 수정. `port_resources.py`도 같은 누락이 재발하지 않게 고침. 수정 후 정적 검증 오류 0. 수정본 실행·저장·정상 종료 로그 통과(17:25~17:27, exit 0, 치명 오류 없음), `pp_cwe_bandits_horse_d_normalmap` 경고 사라짐. 이 실행은 약 1분 45초이고 전투·장면 진입이 없어 장갑 양손 표시는 미확인. `ACOK_other`의 텍스처 6개 열기 실패는 이식 파일과 무관. 외형·메모리 사용량은 로그로 미확인. 장갑 양손 표시는 사용자가 정상 확인. M4 적용(2026-11-23, 백업 `backup\pandol_m4_2026-11-23`, `build\pandol_audit\m4_build.py`): 아이템에 묶인 피격 효과만 새 스크립트 `pp_item_hit_effects`로 통합(무기 23종, 전용 갑옷 35종, 파티클 10개), 기존 피격 트리거 9개에 호출 삽입, 싱글 미션 31개에 새 피격 트리거 추가, 멀티플레이·튜토리얼 제외. pandol의 영웅 강화·사기·전역 피해 공식과 이에 의존하는 10개 아이템 효과(`P_0_278`), AI 무기 교환, NPC 전용 트리거는 옮기지 않음. 시뮬레이션 18건·정적 검증 통과. 적용 후 실행·야전(`lead_charge`) 약 2분 45초·저장·정상 종료 로그 통과(17:40~17:49, exit 0, 스크립트 오류 없음). 효과 발동은 로그에 남지 않아 사용자 확인 필요. M5 일부 적용(2026-11-23, 백업 `backup\pandol_m5_2026-11-23`, `build\pandol_audit\m5_build.py`): 이식 아이템 178개에 설명·`[효과]` 줄 추가(설명 97, 효과 142), 이식 아이템 18개의 소지 스킬 보너스 이식. pandol 설명은 문자열 번호가 한 칸 밀려 있어 번호-1로 복원했고, 미이식 특기·단축키 문장은 제거. 정적 검증 통과. 사용자 스크린샷에서 여러 줄 설명(id 0)과 효과(id 1)가 겹침을 확인. 효과를 칸마다 한 줄(id 0~4), 설명을 id 7로 옮긴 수정본 적용(2026-11-23, 백업 `backup\pandol_m5b_2026-11-23`, `m5_build.py`), 적용 후 정적 검증 오류 0. M5 첫 적용본의 18:33~18:46 실행은 치명 오류 없이 종료. 수정본의 인벤토리 표시는 사용자가 정상 확인(2026-11-23). M5 획득 경로 적용(2026-11-23, 백업 `backup\pandol_m5c_2026-11-23`, `build\pandol_audit\m5c_build.py`): pandol 일반 품목 542개의 상점 표시 복원, 나머지 598개는 7일 재입고 때 도시 방어구·무기·말 상인이 각각 30% 확률로 1개씩 희귀 재고로 입고(가격 3만 이상은 등장 확률 1/3). 희귀 품목 가격 하한 3,000 / 효과 보유 30,000 / `Cloaked_Blade` 200,000. 형태 전환·책·효과 없는 물품 30개는 판매 제외. 정적 검증 통과. 적용 후 세이브 로드·도시 진입·저장·정상 종료 로그 통과(19:04~19:08, exit 0, 치명 오류 없음). 상점의 이식 아이템 표시는 사용자가 확인(2026-11-23), 구매·밸런스는 미확인. L6 완료: 깨끗한 빌드와 현재 모듈의 차이(변경 18, 추가 1,530, 약 1.16GB)를 git 제외 `build\pandol_overlay`에 저장하고 `build_complete.ps1` 8단계에서 적용(`tools/wbmerge/overlay.py`). 재빌드 결과가 현재 모듈과 파일 5,890개 모두 바이트 일치. 이후 게임 모듈을 고치면 `-NoOverlay`로 깨끗한 빌드를 만들어 `overlay.py capture`로 다시 저장해야 함. M6 실행 로그 통과(19:18~19:47, exit 0, 치명·스크립트 오류 0): 사다리 공성 약 11분, 투기장 전투 3회, 골목 전투, 성·도시 방문, 저장. 세이브가 이어서 커진 점으로 보아 기존 세이브 진행으로 추정되며 새 게임 시작은 로그로 미확인. 토너먼트와 일반 투기장은 같은 미션이라 구분 불가. 메모리 부족 오류는 없으나 사용량 수치는 로그에 없음. 효과 발동·밸런스·구매도 로그로 미확인. 상세 `reports/Mount & Blade Warband PoP pandol 한글화·아이템 이관 정리 (반영·누락·스킬 계획).md`, 측정 결과 `build\pandol_audit\` |
| PCTF(커스텀 병종·승급 트리) | Phase 0 Audit 진행(2026-11-23, 기준 모듈 Complete, 게임 폴더 변경 없음). ID·승급·모집·UI·패치 경로 확정, 세이브 유지만 프로토타입 필요. 도구 `tools/pctf/phase0_audit.py`, 결과 `build\pctf_audit\`, 문서 `reports/Mount & Blade Warband PoP PCTF Phase 0 Audit 정리 (병종 ID·슬롯·승급·메뉴).md` |
| VC 장비 층(`vc_plan.py`·`vc_import.py`) | 보류. 재개 시 `envmap_shader_Instanced` 대체 셰이더 처리 필요, 대상은 Complete 제자리 수정 + 백업 |
| 게임 본체 변경 | `TexturesHD` → `TexturesHD_backup`, 본체 `Textures`에 Native 최적화 텍스처(원본은 `backup\native_optimized_textures`) |

## 6. 주의

- 새 모듈 폴더를 만들지 말 것 — 사용자 지시: 단일 모듈만 유지(중간 조립은 `build\`).
- `rgl_log.txt`는 게임 **종료 시** 기록된다.
- PowerShell 변수·함수 이름은 대소문자 구분이 없다(`$A`/`$a` 충돌, 함수 `Py`가 `py` 명령을 가림).
- 파일 다운로드·게임 폴더 변경은 사용자 확인 후(`CLAUDE.md` 3-3).
