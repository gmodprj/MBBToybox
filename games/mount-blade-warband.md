# Mount & Blade: Warband — 게임별 기준 정보

> 사실만 적는다. 규칙은 `CLAUDE.md`에 둔다.

마지막 갱신: 2026-12-31

## 국가와 이관 · 2026-12-31

Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + P6/32 운영판에 [국가와 이관 후처리](<../docs/campaign/Warband 국가와 이관 종료 정리 (외교·모집·전투).md>)를 적용했다. 전체 화면 149개 중 18개를 수정했고 번호 추가는 없다. 설치 명세는 `backup/campaign_2026-12-31/contrast.json`이다. 7,325개 중 scripts.txt, presentations.txt, menus.txt, quick_strings.txt 네 개가 바뀌었다. 같은 WSE2에서 일반 배경 위로 상점의 물품 그림이 표시되는 현상이 있었다. 설치 경로의 실행 파일을 종료할 때 공용 전투 크기·최대화가 바뀐 기록이 있으며 두 값은 복원했다. 별도 실행 폴더에서는 공용 설정 지문이 유지됐다.

## 물자·성채·군대 · 2026-12-29

Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + P6/32와 공방 보호·교환판 위에 [운영 후처리](<../docs/supply/Warband 운영 종료 정리 (물자·성채·군대).md>)를 적용했다. 설치 명세는 `backup/supply_2026-12-29/after.json`이다. 전체 7,325개 중 scripts.txt, presentations.txt, quick_strings.txt 3개가 바뀌었다. OSO 이관 머리는 4,779개, 내부 상태용 병종의 시작 번호는 4,775다. 격리 WSE2가 문서 쓰기 차단을 만난 PC에서 설치된 WSE2와 별도 모듈로 실행하면 `WSE/Supply_QA/osopreset.json`이 생성됐다. 실사용 Complete의 사전과는 분리된다.

## 공방 파일 보호와 교환 · 2026-12-29

Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + P6/32 + 외교·중립기·장비와 승급 경로 위에 [공방 검사](<../docs/complete_checks/Warband 후속 검증 종료 정리 (빌드·공방).md>)를 적용했다. 파일 7,325개 중 scripts.txt, quick_strings.txt, presentations.txt가 바뀌었다. 스크립트 1685번 pctf_x_preflight와 문구 28개가 추가됐다. 보호 상태는 기존 X_DONE의 값 2다. 화면상 파일 2번의 내부 이름은 pctfshared1.json이다. 기존 파일과 저장 및 설치 전 모듈은 `backup/complete_checks_2026-12-29`에 있다.

## 기사단 장비와 PCTF · 2026-12-28

Warband 1.174 · WSE2 1.1.5.9 x64 · PoP 3.9.5 Complete v19 ui8 + P6/32 + 중립기 다음 [적용판](<../docs/order_ux/Warband 기사단 장비와 화면 종료 정리 (문장·승급).md>)은 7,325개다. 장비용 메시 960~978과 화면 148, 문구 79개가 추가됐다. 기존 트리 편집기 64, 병종 편집 61, 전용 승급 65, 미리보기 72에서 진입한다. WSE2 4220은 지정 길이가 실제 문자열보다 크면 오류를 낸다. 4207로 먼저 확인할 수 있다. 직전 7,324개와 보호 101개는 `backup/order_ux_2026-12-28`에 있다.

## 천현열전 중립 지도기 · 2026-12-28

Warband 1.174 · WSE2 1.1.5.9 x64(제품 버전과 실행 로그 1159) · PoP 3.9.5 Complete v19 ui8 + P6/32. 기존 329개 지도 아이콘 뒤 329~347에 [중립기 19종](<../docs/advance/Warband 작업 종료 정리 (문장·중립기·고도화).md>)을 추가했다. 직전 7,304개와 보호 파일 101개는 `backup/tx_flags_2026-12-28/`에 보존했다. 설치 후 모듈은 7,324개다. 실험용 시작 메뉴에서는 한국어 번역 키가 본문보다 우선했다. 실사용 p23(29일째) 지도 진입과 무저장 종료를 확인했다. 종료 뒤 모듈 7,324개와 보호 파일 101개의 지문 차이는 0개다.

## 천현열전 32세력 실사용 설치 · 2026-12-23

Warband 1.174 + WSE2 1.1.5.8 x64 + PoP 3.9.5 Complete v19 ui8의 P6 표 10개를 교체했다. [정식 시험](<../docs/tianxuan/Warband 천현열전 19세력 국가화 테스트 정리 (건국·관리).md>)에서 p23의 초기 국가화는 사용 정지, 중립 32였다. 창 최대화 상태가 공용 rgl_config.ini에 반영됐다. 무저장 종료 후 최종 모듈 7,304개와 보호 파일 103개의 지문이 각각 설치 명세와 원본에 일치했다.

## 천현열전 32세력 격리판 · 2026-12-23

P6 기반 [TX32_Test](<../docs/tianxuan/Warband 천현열전 19세력 국가화 테스트 정리 (건국·관리).md>)는 별도 WSE2 런타임에서 캐릭터 생성 전 무저장 검사를 실행했다. 이 PC에서는 격리 프로필 생성과 저장 쓰기를 Windows Defender가 차단했다(이벤트 1123). 기존 설치 경로는 그대로다.

## 천현열전 P6 실사용 설치 · 2026-12-22

[2026-12-22 격리 시험](<../docs/tianxuan/Warband 천현열전 이관 테스트 정리 (장비·중립세력).md#txpost6>)에서 기본 919 입력칸은 도감·상점 모두 영문 gn을 입력하고 왼쪽을 누른 뒤 d를 넣어도 gnd로 끝났다. 별도 입력 처리로 문자열을 중간에 넣을 수 있지만 표시 커서는 끝에 남았다.

Warband 1.174 · WSE2 1.1.5.8 x64 · PoP 3.9.5 Complete v19 ui8에 [천현열전 P6](<../docs/tianxuan/Warband 천현열전 이관 진행 정리 (장비·중립세력).md#txp6>)를 적용했다. 기존 단일 모듈 7304개 파일과 보호 파일 103개가 예상 지문과 일치했다. 직전 ui8 백업은 `backup/tianxuan_p6_2026-12-22/`다. 격리 p23 사본에서 공방 전체 검사 오류 0개, 후예 검색 도감 12건·상점 9개였다. 중간 편집 시 화면 커서가 끝에 남는다.

## 천현열전 격리 시험 · 2026-12-21

Warband 1.174와 WSE2 1.1.5.8 x64, PoP 3.9.5 Complete v19 ui8에서 [도감 2A](../docs/tianxuan/codex.html)의 세력 선택 항목은 등록과 반대 순서로 표시됐다. 대기 속도 70에서는 지도 169시간에 시간 처리 146회가 기록됐다. 속도 5에서 중립 후보 19개 집단의 출현 49경로를 확인했다. [시험 기록](<../docs/tianxuan/Warband 천현열전 이관 테스트 정리 (장비·중립세력).md>) · [문제별 조치](../docs/TROUBLESHOOTING.md). 당시 실사용은 ui8이었다.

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
| 로더·프레임워크 | WSE2 설치됨. 2026-11-23 Complete를 `mb_warband_wse2_x64.exe --module "Prophesy of Pendor Complete" --no-intro`로 실행 중인 것을 확인(`wse2_launcher.exe` 있음). 자체 셰이더 형식 — 모듈 동봉 fxo와 충돌 가능 | 2026-11-23 |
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
| 세이브 / 프로필 | 기본 실행: `%USERPROFILE%\OneDrive\문서\Mount&Blade Warband\Savegames\<모듈>`. **WSE2 실행(현재)**: `%USERPROFILE%\OneDrive\문서\Mount&Blade Warband WSE2\<모듈>\Savegames` (OneDrive 문서 폴더 리디렉션 상태). WSE2 사전 파일(`dict_save`·`dict_save_json`)은 `...\Mount&Blade Warband WSE2\WSE\<모듈>\`에 생긴다(Phase 0의 `pctfproto.wsedict` 확인, 2026-11-25) |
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
- 로컬 `Modules\pandol`의 `languages\en`은 영어가 아니라 한국어 CSV이고(2026-11-23 확인), 모듈 폰트 `Data\font_data.xml`·`Textures\font.dds`에 한글 2,350자가 있다. `cns`·`cnt`는 서로 같은 중국어 파일이다. Complete 키 대비 재사용 94.4%이고, 2026-11-23 품질 수정과 누락 번역까지 거친 1.9만 키(96.9%)와 `item_modifiers`·`skins`를 Complete `languages\en`에 적용했다(사용자가 게임 표시 문제없음을 확인). pandol CSV에는 txt 원문이 같아도 다른 내용이 붙은 키가 있다(숫자만 있는 `qstr_*`, 안내 페이지 등). 상세는 `reports/Mount & Blade Warband PoP pandol 한글화·아이템 이관 정리 (반영·누락·스킬 계획).md`.
- txt의 `{!}` 접두 문자열은 CSV 번역 대상이 아니다. 2026-11-23 Complete의 화면 표시 문자열 207개는 `{!}`를 유지한 채 txt 글자를 UTF-8 한국어로 교체했다(WSE2 x64에서 로드·세이브·정상 종료 확인, 사용자가 화면 표시 문제없음을 확인).
- 세이브 파일의 병종 기록(WSE2 x64, 2026-11-23 바이트 비교): 슬롯, 능력치, 숙련도, 스킬은 기록된다. 이름 문자열과 일반 병종의 편집 장비는 기록되지 않았고, 재로드하면 이름은 `troops.txt` 기본값으로 돌아가고 인벤토리 첫 칸이 빈다(게임 화면 확인). 슬롯과 STR은 재로드 뒤 유지된다. 영웅 병종의 이름은 세이브에 기록되어 재로드 뒤 유지된다. WSE2의 `wse_savegame_loaded`는 로드마다 호출되고, 여기서 일반 병종 이름·인벤토리를 재적용할 수 있다. Presentation 텍스트 상자의 한글 입력도 동작한다. 일반 병종도 `troop_add_item` 뒤 `troop_equip_items`를 호출해야 착용 칸과 파티 화면 외형이 바뀐다(2026-11-23 게임 내 확인, 전투 착용은 사용자 확인). 슬롯 배열은 0번부터 통째로 저장되어 높은 번호의 슬롯 하나가 병종당 약 8KB를 차지한다. 병종 1,750개(541개 추가)로 새 게임 시작과 저장·재로드가 동작한다. 기존 세이브는 병종 4개가 추가된 모듈에서 로드·저장됐다.
- 무기 숙련은 엔진에 7종(0 한손·1 양손·2 폴암·3 활·4 석궁·5 투척·6 화기)이고 `troops.txt`의 숙련 줄도 값 7개다. 통합 모듈(Complete)에는 pandol 이관으로 권총 6·머스킷 9·탄환 2종이 있다. 일반 병종에 `troop_set_proficiency`로 화기 999를 넣으면 그대로 저장된다(2026-12-02 게임 내 확인, PCTF 미리보기).
- `Modules\pandol`의 일부 txt(`scripts`·`factions` 등)는 UTF-8 BOM + LF이고 Complete는 CRLF다. `wbfmt.read_lines`로 직접 읽으면 해당 파일의 레코드가 0개로 잡히므로 BOM 제거와 LF 분할이 필요하다(2026-11-24 확인).
- 트리거 값: `ti_on_agent_hit` -28, `ti_on_init_item` -50, `ti_on_weapon_attack` -51, `ti_on_missile_hit` -52, `ti_on_shield_hit` -80 (wreck `integrated/header_triggers.py`).

- 창작마당 모듈 폴더를 직접 수정하면 Steam 업데이트·검증 시 되돌아감 → `Modules`로 복사해 작업.
- Steam "게임 파일 무결성 검사"는 본체 `Textures`·`TexturesHD`를 원래대로 복원할 수 있음.
- 같은 txt를 교체하는 서브모드끼리는 덮어쓰기로 공존 불가(마지막 복사본이 이김).

## 5. 알려진 문제

- 2026-12-19 · [AAFS 조사 R3~R6](<../docs/aafs/Warband 궁병 곡사 리서치 정리 (AAFS·전장 지휘).md>)에서 Complete ui8 설치본의 활 71종·화살 50종을 확인했다. 활 18종의 아이템 트리거에 `add_missile`이 24곳 있다. 1121과 1664는 요구 강궁·속도 등급·탄속 입력이 같지만 1664만 추가 발사 연산이 있다. 사다리·공성탑 미션에는 수비측 비플레이어 60초, 플레이어 180초 주기의 보급 경로가 있다. [격리 야전 시험](<../docs/aafs/Warband 궁병 곡사 테스트 정리 (AAFS·전장 지휘).md>)에서 1111·1138 한 통의 1829 생성은 -101을 발생시키고 자동 차감은 없었다. 120 m의 낮은 능선 뒤 단발을 확인했고, 이미 활을 당긴 상태에서는 검으로 전환되지 않는 경우가 있었다. 실사용판에는 적용하지 않았다.
- 2026-12-19 · [AAFS 1.2 야전 기록](<../docs/aafs/Warband 궁병 곡사 진행 정리 (AAFS·전장 지휘).md>)에서 격리 시험 사수의 자연 기절을 두 차례 관찰했다. 같은 야전에서 적군의 PoP 패주 슬롯 15가 1인데 WSE2 agent_is_routed(1699)가 거짓인 사례가 있었다. 이 관찰만으로 두 신호가 일치하는 시점이나 시험 사수의 패주 시 동작은 확인할 수 없다.
- 2026-12-20 · [AAFS 1.3 야전 시험](<../docs/aafs/Warband 궁병 곡사 테스트 정리 (AAFS·전장 지휘).md>)에서 도주 명령 1751과 실제 이탈 1699의 시점이 달랐다. lead_charge에서 1907 단독 호출 시 이전 사상자 정보가 나타났고, 원본의 447 집계 후 종료한 20회에서는 재발하지 않았다.
- 2026-12-20 · [AAFS 1.4 격리 야전](<../docs/aafs/Warband 궁병 곡사 진행 정리 (AAFS·전장 지휘).md>)에서 1972로 추가한 병사의 파티 ID가 −1일 때 mst_lead_charge 생성 트리거 18의 1671 사기 조회가 실패했다. 격리 시험본에서 파티 없는 병사만 조회를 건너뛰면 재발하지 않았다. 실사용 ui8 파일은 그대로다.
- 2026-12-20 · [AAFS R2 실증](<../docs/aafs/Warband 궁병 곡사 테스트 정리 (AAFS·전장 지휘).md>)에서 68·75·120 m 지면에 58발이 모두 수평 오차 0.67 m 이내로 착탄했다. 300명 미리보기의 p95 증가율 중앙값은 10.53%였다. 75 m의 아군 위험 상태에서 발사 차단을 확인했다. 모두 격리 시험이다.
- 2026-12-20 · [AAFS 1.5 지점 곡사](<../docs/aafs/arc/Warband 궁병 곡사 경로 정리 (A1·대표 화살표).md>)에서 초속 107 m/s·85.27°로 발사한 단일 표본은 10.058초에 공중에서 무효가 됐다. 약 56.31°로 지점 곡사만 초속을 조정한 격리 시험에서 40·75·80·120 m 지면 목표에 80발이 반경 3 m 안에 닿았다. 후면 시점에서는 상승선과 하강선이 겹친다. 실사용판에는 적용하지 않았다.
- 2026-12-21 · [AAFS 1.6 격리 실증](<../docs/aafs/Warband 궁병 곡사 실증 정리 (P3·야전).md>)에서 경계 X 216 m의 첫 충돌 거리가 0으로 기록됐다. 지정 시 좌표를 215.95 m로 제한한 뒤 107.97·147.37 m 광선의 지형점 오차 0 cm를 확인했다. field27 야전 300명 p95 증가율 중앙값 5.26%, 미리보기 갱신 최대 5.741초였다. field31은 3.85%, 최대 7.912초였다. field32에서 300명 중 가림 4명을 제외한 296명의 화살이 각각 지면에 한 번 닿았다.
- 2026-12-21 · [AAFS 1.7 마감](<../docs/aafs/Warband 궁병 곡사 실증 정리 (P3·야전).md>). field33은 전투 전 종료했다. 격리 사본의 변경 8개를 복구했고 실사용 모듈 6,017개와 프로필·세이브 86개는 최초 보호 명세와 일치했다. 실사용 Complete ui8에는 지점 곡사가 없다.

- 2026-12-19 · [같은 병종 분할 ui8](<../docs/rtc/intra/Warband 전장 진행 정리 (같은 병종 분할·안개).md>)을 전장 a3에 추가했다. scripts.txt, presentations.txt, quick_strings.txt 세 파일만 교체했다. 설치 직전 백업은 `backup/rtc_intra_live_2026-12-19`다. 공통 최소 인원은 모듈별 WSE 설정 `rtcconfig.json`의 `squadmin`이고 키가 없으면 1명이다. 실제 p23에서 설정 화면 진입과 무저장 종료를 확인했다.

- 2026-12-19 · [전장 a3](<../docs/rtc/battle-review/Warband 전장 진행 정리 (기사단 표식·지형 버튼·대형 양끝).md>)를 기사단 장비판에 적용했다. 본대 기사단 머리표, F10 배치 종료 후 지형 버튼과 범례, 정지 후 재편성 시 개인 위치 유지를 변경했다. 설치 직전 백업은 `backup/rtc_battle_live_2026-12-19`다. p23 지도 진입과 무저장 종료를 확인했다. 대형 양끝의 뭉침과 적 추격 거리는 실측되지 않았다.

- 2026-12-18 · [기사단 장비 제작·시착·복구](<../docs/armor_sets/orders/Warband 기사단 재제작과 PCTF 시착 정리 (배정·검증·복구).md>)를 마쳤다. 최종 모듈 파일은 6,017개, 아이템은 3,065개다. 2837~3064번을 추가하고 2835·2836의 외형을 바꿨다. PCTF 3·4·10~27번 공용 파일의 1,627개 병종 손발을 교체했다. 자동 동기화가 꺼진 p23의 기존 12트리 84명은 공용 4번을 불러올 때 총사대 포함 13트리 96명이 된다. 무저장 종료 후 기존 세이브가 유지됐다.
- 2026-12-18 · Complete 지면 safe에 불사조 B안 b3를 설치했다. 2835번 건틀릿과 2836번 그리브를 추가해 총 2837개다. p23 구매·착용 후 무저장 종료와 창 최대화 복원 후 모듈 5,943개, 사용자 파일 83개 일치. 직전 백업은 `backup/armor_live_2026-12-18/`이다. [실사용 검증](<../docs/armor_sets/Warband 갑옷 세트 테스트 정리 (장착·호환성).md#실사용-검증>)
- 2026-12-18 · 장비 설치 전 Complete 지면 safe의 아이템 2835개 중 마지막 2834번은 쿠알리스 보석 주머니다. 공방과 전체 아이템 상점은 2834 직전까지, 요새 장비 개선은 2835 직전까지 순회한다. 불사조 이름의 몸통 7개와 투구 16개가 있고 전용 손·발은 없다. 기사 병종의 공용 장갑·그리브는 725·776, 종자는 710·775다. [설치본 조사와 번호 대조](<../docs/armor_sets/Warband 갑옷 세트 진행 정리 (전수 조사·색상).md>)
- 2026-12-18 · Complete B4 위에 지면 safe 8개를 적용했다. WSE2 1.1.5.8 x64 품질 2에서 모듈 전용 효과와 연결표 47/11/0을 선택했다. p23 무저장 종료 후 모듈 5,940개와 사용자 파일 82개 대조 차이 0. 직전 B4 백업은 `backup/rtc_surface_safe_2026-12-18/`이다. [실사용 설치 기록](<../docs/rtc/surface/Warband F10 실사용 설치 정리 (지면·검증·복구).md>)

- 2026-12-18 · WSE2 1.1.5.8 품질 2의 Complete B4 격리 시험에서 모듈 전용 `wse2_shaders.ini`로 얼굴 반사광 연결 거부 2종을 해소했다. 일반 고급 기법으로 연결한 결과이며 다른 품질은 미확인이다. 동일 p23 전신 화면에서 갑옷 반사는 유사했지만 얼굴 확대에서 초기 후보의 흉갑·어깨 광택이 B4보다 약했다. 후속 격리 후보에서 점광원 반사를 보정해 넓은 광택이 돌아왔지만 어깨의 작은 반사점은 약했다. 상단 버튼을 알림 영역 밖으로 옮겨 634 대 176 야전에서 분리를 확인했다. 5 m 등고선은 15 m 경사에서 3줄로 관찰됐다. 후속 격리 진단판에서 초지·숲·스텝 혼합 재질 3종의 자연 선택을 확인했다. 당시 실사용은 B4였다. [추가 검증](<../docs/rtc/surface/Warband F10 지면 추가 검증 정리 (얼굴·실측·전장 조작).md>)

- (2026-12-18, WSE2 1.1.5.8 · Complete B4 격리 시험) 지면 사양 11행은 주 재질 11개와 하부 혼합 재질 3개를 사용한다. 14개를 분리한 공개판 기반 후보로 초지와 설원에서 F10 확대·축소에 따른 색과 선 전환을 확인했다. 얼굴 경고 1종과 실제 화면 종료 확인이 남았다. 격리본은 mb_2a.fxo로 복귀했다. [14종 시험과 복구](<../docs/rtc/surface/Warband F10 지면 14종 격리 시험 정리 (재질 분리·상태 해제).md>)

- (2026-12-18, WSE2 1.1.5.8 · Complete B4 격리 시험) 공개 셰이더 v1.1.5.5를 동봉 FXC로 빌드한 모듈 mb_wse2_3_0.fxo가 mb_2a.fxo보다 먼저 선택됐다. 품질 2에서 faceshader_high_specular 대응 경고가 한 종류 늘었다. 전용 snow 지면의 F10 색·선 전환은 설원에서 작동했다. 당시 실사용은 B4였다. [격리 검증](<../docs/rtc/surface/Warband F10 격리 검증 정리 (공개 셰이더·지면 분리).md>)

| 날짜 | 증상 | 원인 | 해결 |
| --- | --- | --- | --- |
| 2026-11-20 | PoP에서 물 위에 소 텍스처 | 본체 `TexturesHD` (PoP 공식 알려진 문제) | 본체 `TexturesHD` 비활성화(현재 `TexturesHD_backup`으로 이름 변경됨) |
| 2026-11-20 | 펜도르 한글패치 후 메인 화면·설정 메뉴가 영어 | 본체 한글패치(루트 `languages\ko`) 없이 PoP 패치만 넣음(커뮤니티 보고) | 본체 한국어 패치도 함께 설치 |
| 2026-11-20 | WSE2에서 펜도르 한글이 이상하게 표시 | 미확인(커뮤니티 보고) | 2026-11-23 이 PC의 WSE2 x64 + Complete + pandol 폰트에서 캐릭터 생성 메뉴 한글 정상 확인. 다른 화면은 미확인 |
| 2026-11-20 | `UNABLE TO MAP SOUND/PRESENTATION/GAME SCRIPT CODE` 경고 10줄 | PoP가 엔진 선택 훅을 정의하지 않음(원본 PoP에서도 동일) | 무시 가능 |
| 2026-11-27 | 큰 야전 7분째 `EXCEPTION_ACCESS_VIOLATION`, 호출 스택이 WSE2 Bullet 물리(`btConvexHullShape::localGetSupportingVertex`) | Immersive Pendor 참수 연출(캠프 '전투 잔혹 연출: 참수')이 참수마다 동적 물리 머리 소품 `spr_ip_head`(0x50000)를 만들고 지우지 않음(추정) | 2026-11-28 빌드 14단계 `latefix.py` FIX-3로 물리 없는 소품·지면 배치. 임시로는 캠프 메뉴에서 참수를 끔 |
| 2026-11-27 | 문서 폴더(WSE·세이브)에 PowerShell·Python 쓰기가 'Access denied'·'Could not find file' | Windows 보안 랜섬웨어 방지(제어된 폴더 액세스, `EnableControlledFolderAccess=1`)가 `pwsh.exe`·`python.exe`를 차단(Defender 이벤트 1123). 게임·탐색기는 허용 | 탐색기로 복사하거나 Windows 보안에서 두 실행 파일을 허용(관리자 권한) |
| 2026-11-20 | `get_object failed for body: bo_tree_*`, `bo_rock_g` | Pendor Enhanced가 원본 나무 리소스를 끄고 자체 메시로 교체, 충돌체가 꺼진 원본 brf에만 있음 → 나무·바위 충돌 판정 누락 | 미해결(충돌체 추출 brf 추가 또는 원본 나무 리소스 복귀) |
| 2026-11-20 | `get_object failed for texture: flying_bullet` | Immersive Pendor `firearm_pack.brf`가 참조하는 텍스처 미동봉 | 미해결(외형 문제) |
| 2026-11-20 | Pendor Enhanced `conversation.txt` 헤더(4303)보다 줄이 5개 많음 | 배포본 문제 — 끝의 원격 영지 개선 대화 미로드, 1줄은 대화상태 번호 오류 | 통합 시 진입 줄 제외 |
| 2026-11-20 | 같은 이름의 레코드 중복: str 26개, trp 3개(`trp_find_item_cheat` 등), itm `itm_helmet_knight_helm_black`, spr 1, snd 1 | PoP 3.9.5 원본 컴파일 결과(엔진은 위치로 참조하므로 게임엔 문제 없음) | 이름 기반 도구는 등장 순번으로 고유화해야 함(`wbfmt.uniq`) |
| 2026-11-20 | 태그 없이 기록된 ID: 원본 PoP 연산에 fac 2·trp 10·itm 1건, 문자열 레지스터 다수 | 컴파일러가 일부 매개변수를 태그 없이 기록 | 병합 시 연산 시그니처로 판정(`tools/wbmerge/sigs.py`) |
| 2026-11-20 | 치트 모드에서 Reports 메뉴의 `Resume travelling`이 화면 밖으로 밀려 메뉴를 못 나감 | Immersive가 옵션 1개 추가(17개) + 머리글 10줄 중 빈 줄 3줄. 게임 메뉴는 스크롤 없음 | 머리글 빈 줄 제거(FIX-1)만으로는 여전히 잘림 → 보고서 5개를 하위 메뉴 `menu_reports_more`로 분리(FIX-2, `tools/wbmerge/postfix.py`). 게임에서 해결 확인(2026-11-20). 메뉴 옵션은 머리글 길이와 별개로 표시 개수 한계가 있는 것으로 보임(치트 OFF 15개는 표시됨) |
| 2026-11-20 | 사운드 파일 8개 없음(`man_pain_cwe_*`, `woman_grunt_*`, `empty.wav`, `town_loop_4.ogg`) | PoP 3.9.5 원본에서도 동일 | 무시 가능 |
| 2026-11-23 | 이식한 장갑의 `Unable to find LOD mesh *_r` | 아이템에는 `_L` 메시만 적혀 있고 엔진이 `_R`을 따로 찾음 | 장갑 이식 시 `_r` 메시와 LOD를 함께 옮김(`port_resources.py`) |
| 2026-11-23 | 재질이 텍스처를 찾지 못함(`Unable to find texture pp_*`) | BRF 텍스처 레코드의 확장자가 대문자 `.DDS` | 레코드를 소문자 `.dds`로 기록 |
| 2026-11-23 | 인벤토리 추가 설명이 서로 겹침 | `game_get_item_extra_text`의 칸 하나가 한 줄 높이로 잡혀 여러 줄 문자열이 다음 칸을 덮음 | 한 줄 항목을 앞 칸에, 여러 줄 설명을 마지막 7번 칸에 배치. 게임에서 해결 확인 |
| 2026-11-23 | pandol 아이템 설명이 다음 아이템의 글로 표시됨 | 설명 스크립트의 문자열 번호가 일부 구간에서 한 칸 밀린 것으로 판단 | Complete 이식 시 번호-1로 복원, 확정 불가 항목은 제외 |
| 2026-11-24 | (예방) 모드 병종을 중간에 끼워 넣으면 기존 세이브의 영웅 이름이 엉뚱한 병종으로 감 | 세이브는 병종을 위치 번호로 저장하는 것으로 판단 | 새 병종은 항상 맨 뒤에 붙임. 맨 뒤 추가 세이브 로드는 여러 차례 게임에서 정상 확인 |
| 2026-11-24 | Presentation 글자에 `↓`·`▶`가 표시되지 않음 | Complete의 한글 글꼴에 해당 글리프 없음 | ASCII(`v`, `>`)로 대체 |
| 2026-11-24 | 월드맵에서 제자리에 멈춰 있으면 스페이스를 눌러도 시간이 흐르지 않음 | 이동 중에만 시간 진행 | 시간을 보내려면 지도에서 목적지를 찍어 이동 |
| 2026-11-24 | WSE2 `str_contains`(대소문자 무시 인수 1)가 Presentation 안에서 동작 | — | PCTF 편집기 이름 검색에서 게임 내 확인 |
| 2026-11-24 | 일반 병종에 `troop_clear_inventory`는 착용 칸(0~9)을 비우지 않고, `troop_equip_items`는 이미 찬 칸을 유지(더 좋은 방어구만 교체) | 장비를 다시 쓸 때 이전 착용이 남거나 낮은 등급으로 바꾼 장비가 반영 안 됨 | 착용 칸을 `troop_set_inventory_slot -1`로 비운 뒤 칸에 직접 넣는다. PCTF 장비 복사 뒤 변경 버그에서 게임 내 확인 |
| 2026-11-24 | 추가 전역 변수의 순서를 바꾸자 기존 세이브의 값이 다른 변수로 읽힘(설정이 저절로 켜진 것처럼 보임) | 전역 변수도 세이브에 위치 번호로 저장됨 | 추가 변수 순서를 `tools\wbmerge\features_layout.json`으로 고정, 끝에만 추가 |
| 2026-11-24 | pandol `월드맵 전투력 표시`를 이식하면 `party_set_extra_text`가 호출되는데도(디버그로 확인) 지도에 문구가 안 보임 | 미확인 | 기능 제외. 같은 연산을 쓰는 원본 `village_set_state`(약탈 표시)는 이번에 확인하지 않음 |
| 2026-11-24 | 추가한 단순 트리거가 기존 세이브에서도 실행됨 | — | 디버그 메시지로 게임 내 확인 |
| 2026-11-24 | Presentation 숫자 상자(`create_number_box_overlay`)의 화살표·직접 입력이 WSE2 x64에서 동작, 최댓값 인수는 미포함(상한+1을 넘김) | — | Pendor Tweaks P0 화면에서 게임 내 확인 |
| 2026-11-24 | PoP 원본 모드 설정 화면(`prsnt_mod_options`)에 전장 크기·일반/공성 증원 횟수·기마 궁수 AI·궁수 재배정·패주·진형, 개인 기사단 훈련 확률·장비 비용·장비 지급 시간 설정이 이미 있음 | — | 같은 설정을 새로 만들지 않음 |
| 2026-11-24 | 스킬 레벨은 15가 엔진 상한. `skills.txt` 최대값을 15로 올리면 캐릭터 화면에서 11~15로 올릴 수 있고, WSE2 `troop_set_skill`로 100을 넣어도 화면·`store_skill_level`·세이브 모두 15 | 병종 스킬을 4비트씩 저장(`troops.txt` 정수 6개에 8개씩) | 스킬 최대는 15까지만 설정 |
| 2026-11-24 | 게임 메뉴(Esc)의 `Save As`로 빈 칸에 저장하면 시험 세이브(`sg01`)를 바꾸지 않고 저장·재로드를 시험할 수 있음 | — | P0 시험에서 `sg02`(PTWtest) 생성 |
| 2026-11-25 | 치트 `Find an item`은 병종 `trp_find_item_cheat`(4번)에 아이템 96개를 넣고 `change_screen_trade`로 엔진 거래 화면을 여는 것뿐(실제 구매). 이 병종의 슬롯 0~19는 pandol 인벤토리 정렬, 인벤토리는 캠프 자동 전리품 메뉴도 씀 | — | UIS가 같은 방식을 씀(`docs/uis-design.md`) |
| 2026-11-25 | 번역 이름(`languages` csv)이 있는 병종은 `troop_set_name`·`troop_set_plural_name`으로 바꿔도 `str_store_troop_name(_plural)`이 번역 이름을 돌려줌. 빈 이름도 기본 이름으로 돌아감 | 엔진이 번역 키를 우선하는 것으로 판단 | 런타임 문자열 보관에는 번역 키 없는 병종(PCTF 보관 병종)이나 문자열 레지스터를 씀. UIS 검색어는 s70 |
| 2026-11-25 | 거래 화면에서 Ctrl+클릭(자동 조작)은 아이템을 집기만 하고, 내 인벤토리에 놓으면 가운데에 `You must pay N`이 뜨며 `Return`을 누를 때 정산됨 | 엔진 거래 방식 | UIS 구매 시험에서 확인(169디나르 정확히 차감) |
| 2026-11-25 | `game_get_item_buy_price_factor`는 `$g_encountered_party`가 마을이면 무역품에 그 마을 시세를 쓰고, `game_event_buy_item`이 그 파티 슬롯 301~334를 올림. 캠프에서는 마지막으로 만난 파티가 남아 있음 | PoP 원본 구조 | UIS는 거래 동안 `p_temp_party`로 바꿨다가 되돌림(시험 해석기로만 확인) |
| 2026-11-25 | Presentation에서 `create_mesh_overlay_with_item_id`(아이템 아이콘, 가운데 기준 배치, 크기 1.0 ≈ 폭 82단위), `show_item_details <item> <pos> <가격 계수%>`(게임 기본 아이템 정보창), 트리거 -63(마우스 올림/떠남, 인수2 0/1)·-64(마우스 누름)가 WSE2 x64에서 동작 | — | UIS 상점 화면에서 게임 내 확인 |
| 2026-11-25 | `mesh_mp_inventory_slot_empty`·`_equip`(PoP 멀티플레이 장비 선택 칸)은 싱글 게임 화면에서 보이지 않음. `mesh_inv_slot`은 어두운 인벤토리 칸으로 보임(크기 1.0 ≈ 95 x 90단위). 이미지 버튼에 `overlay_set_color`는 효과 없음 | 미확인(멀티플레이 리소스·재질 문제로 추정) | 칸은 `mesh_inv_slot`, 강조는 `mesh_white_plane`(크기 1.0 = 20단위, 원본 통계 화면과 같은 사용법) |
| 2026-11-25 | `item_has_modifier`(아이템별 허용 접두사), `show_item_details_with_modifier`(접두사 능력치 정보창, 가격 계수 반영), `troop_add_item <병종> <아이템> <접두사>`, 일반 병종의 `troop_set_inventory_slot_modifier`가 WSE2 x64에서 동작. 장비 화면에서 '위엄 있는 …'과 방어 +6이 보임. 접두사 가격 = 값 x 배율(`Data/item_modifiers.txt`) x 계수로 정보창과 일치 | — | 상점·PCTF 강화에서 게임 내 확인. 일반 병종의 전투 내 적용은 미확인 |
| 2026-11-29 | 아이템 정의의 허용 비트에 없는 접두사도 `troop_add_item`으로 붙고, 정보창·착용 방어 합계·저장 후 불러오기에서 유지됨 | — | 상점 강화 단계에서 게임 내 확인(방패·투구·한손 검). 전투는 미확인 |
| 2026-11-25 | 게임 메뉴 옵션이 17개 이상이어도 WSE2 x64에서는 스크롤 막대가 생겨 잘리지 않음(PCTF 장비 편집 메뉴) | — | 이전 기록(17개에서 잘림)은 치트 모드 Reports 메뉴 기준 |
| 2026-11-27 | 병과를 `troop_set_class`로 정하지 않은 병종은 원거리 보장 플래그가 있으면 말 보장이 있어도 `Archers`로 나옴(PCTF Pool 병종). PoP 병과 목록: Infantry, Archers, Cavalry, Cav. Archers, Companions, Fodder, Unnamed 1~3. 파티 화면 병과 선택은 그 병종(번호)에 저장됨 | 병과가 모두 궁수 | PCTF는 로드 때 유형대로 `troop_set_class`. 게임 내 확인 |
| 2026-11-25 | Presentation 트리거 -63(마우스 올림)은 실제로 커서가 겹침에 들어갈 때만 옴. 커서 아래에서 화면을 다시 그려도 새 겹침에 대한 올림 이벤트는 오지 않음. `mesh_inv_slot` x0.85 칸은 화면에서 약 84x84단위 | — | PCTF 장비 편집기에서 게임 내 확인(선택 테두리를 84x84로 맞춤) |
| 2026-11-25 | WSE2 `wse_window_opened`가 지도 바의 Party 창을 열 때 불림. 파티 창 승급 버튼은 `Upgrade to <대상 이름> (<비용>d)`로, 대상 병종의 런타임 이름(`troop_set_name`, 번역 키 없는 병종)과 `game_get_upgrade_cost`(원본 병종 1개만 인수) 값을 씀. 버튼 한 번에 1명 승급 | — | PCTF 파티 화면 승급 연결에서 게임 내 확인 |
| 2026-11-25 | 일반 병종에 `add_xp_to_troop`을 쓰면 레벨이 오르고(엔진이 "has advanced to level" 메시지), 그 레벨은 세이브에 남아 재로드 뒤에도 유지됨. 세이브마다 따로이며 레벨을 내리는 연산은 없음. 레벨이 오르면 `game_get_upgrade_cost`·주급 계산도 바로 바뀜 | — | PCTF 레벨 실측·공방 레벨 편집에서 게임 내 확인 |
| 2026-12-08 | `add_xp_to_troop`은 한 번에 경험치를 최대 30,000만 더한다(그보다 큰 값도 30,000). 레벨별 누적 경험치 표는 `mb_warband_wse2_x64.exe` 안의 int32 표로, 레벨 59~63이 83,871,183 / 160,204,600 / 320,304,600 / 644,046,000 / 2,050,460,000이다. 세이브를 불러오면 일반 병종은 레벨만 남고 경험치는 0이다 | 엔진 동작(게임 실측과 모의 계산 일치) | PCTF 레벨 적용 단계·반복 한도(`pctf_const.py` `XP_STEP`·`LV_LOOP_MAX`) |
| 2026-11-25 | 세이브 폴더(OneDrive 문서)는 외부 프로그램의 이동·삭제도 거부됨(PowerShell `Move-Item`·`Remove-Item` 접근 거부). 게임의 불러오기 화면 `Delete`로는 지울 수 있음 | 폴더 보호 설정으로 추정 | 시험 세이브 정리 때 확인 |
| 2026-11-25 | WSE2 `wse_window_opened`의 트리거 결과는 "원래 창 대신 열 화면 번호". 콜백 안에서 `party_add_xp_to_stack` 등으로 엔진이 `game_get_upgrade_xp`를 부르면 그 `set_trigger_result` 값이 콜백 결과로 남아 엉뚱한 화면이 열림(결과 1 -> 깃발 선택 화면). 콜백 끝에 `set_trigger_result -1`로 막음 | 엔진 트리거 결과 공유 | PCTF 승급 경험치 시험에서 게임 내 확인 |
| 2026-11-25 | `game_get_upgrade_xp`(원본 병종 1개 인수, 트리거 결과)가 파티 스택의 승급 가능 수 계산에 바로 쓰임. 경험치가 늘 때 다시 계산됨 | — | PCTF 병종별 승급 경험치에서 확인 |
| 2026-11-25 | `game_get_troop_wage` 결과가 파티 창의 `Weekly wage`와 주간 비용에 바로 반영됨 | — | PCTF 병종별 주급에서 확인 |
| 2026-11-26 | 게임 언어가 `en`이면(`%APPDATA%\Mount&Blade Warband WSE2\language.txt`) 엔진은 `ui.csv`·`uimain.csv` 키(시작 메뉴·옵션·지도 버튼)에 내장 영어를 쓴다. 본체 `languages\en\ui.csv`를 한국어로 바꿔도, 모듈 `languages\en\ui.csv`가 한국어여도 화면은 영어. WSE2 `wse2.csv`만 `en`에서도 파일을 읽는다. 로그의 'Duplicate language string ui_*' 경고는 본체·모듈 파일을 둘 다 읽는다는 뜻일 뿐 반영 여부와 무관 | 언어 `en`의 엔진 내장 문자열 | 언어를 `ko`로 두고 본체 `languages\ko`(ui·uimain·wse2·hints)와 모듈 `languages\ko`(모듈 en csv 복사)를 둠. 언어 이름 `ko`는 엔진이 그대로 받음. 시작 메뉴·옵션·지도 버튼·모듈 메뉴 한국어 게임 내 확인 |
| 2026-11-26 | 파티 창 승급 버튼: 엔진은 병종 파일(`troops.txt`)의 승급 대상 수만큼 버튼을 그린다(대상 0개면 버튼 없음, 1개면 1개). 승급 가능 수는 경험치를 얻을 때 스택에 쌓이는 값이라 `game_get_upgrade_xp`를 바꿔도 이미 쌓인 수는 남는다(WSE2 `party_stack_set_num_upgradeable`로 설정 가능). 스택을 지웠다 다시 넣고 `party_add_xp_to_stack`으로 경험치를 넣으면 승급 가능 수가 0으로 다시 세어진다. `game_get_upgrade_cost`는 파티 창이 열린 동안 버튼을 그릴 때(승급 직후 포함) 불려, 그 안에서 스택을 바꿔도 화면이 바로 반영되고 멈추지 않는다 | 엔진 | 병종 승급 대상을 바꾸는 연산은 Native·WSE2 SDK·WSE2 Lua에 없음. PCTF는 승급 대상이 다른 쌍둥이 병종으로 스택을 바꿔 해결 |
| 2026-11-26 | WSE2 런처(`wse2_launcher.exe`)는 게임 언어 폴더의 `uimain.csv` 전체, `ui.csv`의 `ui_options`·`ui_exit`·`ui_save`·`ui_cancel`, `wse2.csv`의 소리 필터 3개를 쓰고, 글꼴에 한글이 없어 한글 한 글자가 '.'로 나온다. 'Language'·'Disable sound' 등은 런처 내장 영어 | 런처 글꼴 | 이 키들은 `ko`에서도 영어로 둔다(`tools\l10n\root_ui.py`) |
| 2026-11-26 | WSE2 x64 실행에서 게임 옵션 Battle 탭에 전투 규모 숫자 칸이 따로 있고, 슬라이더 끝이 9100. `module.ini` `battle_size_max`(원본 530)를 1000으로 바꿔도 9100까지 가므로 이 키는 WSE2에서 상한으로 쓰이지 않음 | — | Pendor Tweaks 전투 규모 검토에서 확인(실제 대규모 전투 성능은 미확인) |
| 2026-12-02 | PoP 원본 `get_item_upgrade_cost_and_time`은 `set_fixed_point_multiplier 100`을 하고 되돌리지 않는다. 화면(presentation)에서 부른 뒤 위치를 잡으려면 배율을 다시 정해야 한다. `select_cko_gender`는 여성을 종류 값 2로 넣는다(`troop_get_type`이 2) | — | 실측(OSO·OMCS 작업 중) |
| 2026-12-02 | 요새 `잠시 휴식`은 짧은 클릭으로 끊기지 않고 마우스를 1초 넘게 눌렀다 떼야 메뉴로 돌아온다(원격 조작 실측) | — | 실측(OSO·OMCS 작업 중) |
| 2026-12-02 | WSE2 `wse_initial_window_start`(시작 메뉴 훅)는 `bMainMenuScene=true`일 때만 불린다(SDK `module_scripts_addon.py` 주석, 실측: PoP Complete에서 훅을 넣어도 실행되지 않음). WSE2에는 세이브를 불러오는 연산이 없고, 헤드리스 캠페인 서버 콘솔에도 세이브를 고르는 명령이 없다. 화면 입력 없이 게임 안 확인은 어렵다 | — | 실측(OSO·OMCS 작업 중) |
| 2026-12-02 | WSE2 `dict_save_json`은 정수 값도 JSON 문자열(`"26121"`)로 쓰고, `dict_get_int`는 그 값을 숫자로 읽는다. 없는 파일을 `dict_load_file_json`해도 경고가 나오지 않는다(OSO_18 내보내기 파일) | — | 실측(OSO·OMCS 작업 중) |
| 2026-12-03 | 모듈 목록 줄 버튼(OSO `mesh_oso_row_*`)은 설치본 `module.ini`의 `load_mod_resource = oso_ui`로 읽는 자원이다. 이 줄이 빠지면 메시가 엉뚱한 그림(왼쪽에 쌓인 하얀 톱니)으로 그려지고 눌리지 않는다. 2026-12-03에는 체인 출력의 `module.ini`에 이 줄이 없었다. 2026-12-05 최종 검수에서 체인에 `oso_meshes.py` 단계(16b)를 넣어 지금은 체인 출력에도 있다(`ic_ui`·`ic_od` 줄의 자리만 설치본과 다르다) | 설치본 `module.ini`에 새 자원 줄만 더한다 | OSO_20 게임 확인 |
| 2026-12-03 | 빌드가 새 메시(예: OSO `oso_row_c`)를 `meshes.txt`에 넣으면 그 메시의 BRF(`Resource\oso_ui.brf`, `tools\wbmerge\oso_meshes.py`로 생성)도 같이 설치해야 한다. txt만 설치하면 메시가 자원에 없어 그려지지 않는다 | — | OSO_23 설치 |
| 2026-12-03 | OSO 프리셋 공용 파일은 `문서\Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete\osopreset.json`(세이브 밖, 모든 세이브 공용). 지우면 프리셋 목록이 빈다 | — | OSO_23 게임 확인 |
| 2026-12-03 | WSE2 `dict_save_json`으로 빈 사전을 쓰면 파일 내용이 `null`이 되고, 다시 읽으면 빈 사전으로 읽힌다(설정 파일 목록을 모두 지운 뒤) | — | OSO_20 설정 파일 |
| 2026-11-25 | WSE2 `dict_save_json`·`dict_load_file_json`·`dict_delete_file_json`의 파일 인수에 문자열 레지스터(런타임에 만든 이름)를 넘겨도 동작. 사전 값에 한글 문자열(`dict_set_str`)이 그대로 저장·로드됨. 간이 입력칸(`create_simple_text_box_overlay`)에 한글 입력 가능 | — | PCTF 공용 파일 여러 개(`pctfshared<번호>.json`, 목록 `pctfindex.json`)에서 게임 내 확인 |
| 2026-11-28 | 비식량 물품(`itm_qualis`)에 최대 수량(items.txt max_ammo 자리)을 주면 칸 수량은 저장되고 `troop_inventory_slot_get/set_item_amount`·`get_item_max_amount`가 동작한다. 그러나 인벤토리·거래·전리품 화면과 정보창에 `n/최대`가 표시되지 않고(식량은 `(50 / 50)` 표시), 거래 가격·정보창 무게는 수량과 무관(수량 99·37·5 모두 판매가 같음), 화면에서 칸을 옮겨도 합쳐지지 않는다. `troop_add_item`·`troop_add_items`는 칸마다 가득 찬 수량으로 새 칸을 만들고, `troop_remove_item`은 수량과 무관하게 칸 하나를 지운다. `store_item_kind_count`는 칸 수를 센다. 최대 수량이 0이던 세이브의 칸 수량 0은 최대 수량을 준 뒤 '가득'(99)으로 읽힌다 | 엔진 | 쿠알리스 보석 겹치기 QST W1 실측(Velkaressia 세이브, 다른 세션 대행). 설계 재검토 필요 |
| 2026-11-28 | 게임 메뉴 `Save As`로 다른 이름으로 저장하자 세이브 폴더의 `last_savegame_backup.sav`가 사라졌다(원인 미확인, 엔진 동작으로 추정). 다른 세이브는 변화 없음 | 미확인 | QST W1 시험 중 해시 비교로 발견 |
| 2026-11-28 | 새 화면(presentation)의 불러오기 트리거(-60)에서 `presentation_set_duration 999999`를 주지 않으면 `start_presentation` 직후 화면이 닫혀 보이지 않는다(메뉴 결과는 실행됨) | 엔진 | 쿠알리스 보석 꺼내기 화면 W5에서 발견·수정 |
| 2026-11-28 | 거래·전리품 화면(`change_screen_trade`·`change_screen_loot`)을 닫으면 그 화면을 연 메뉴로 돌아와 메뉴 머리 연산이 다시 실행된다 | 엔진 | 보석 주머니 정리 호출을 메뉴 머리에 둔 근거(W1b·W5 확인) |
| 2026-11-28 | 플레이어 인벤토리에서 `troop_remove_item`으로 아이템을 빼면 엔진이 `손실 물품: <이름>` 메시지를, `troop_add_item`으로 넣으면 `아이템 획득: <이름>` 메시지를 띄운다 | 엔진 | 보석 주머니 흡수 때 보임 |
| 2026-11-28 | 거래 화면에서 상인 소지금보다 비싼 물건을 팔면 화면을 닫을 때 '낼 수 있는 만큼만 받을지' 확인 창이 뜬다. 값 0 아이템은 소지금 변화 없이 넘어간다 | 엔진 | W1b·W5 |
| 2026-11-28 | 저장 이름 입력 칸에 한 번에 여러 글자를 보내면(원격 입력) 마지막 글자만 남는다. 한 글자씩 간격을 두고 누르면 들어간다 | 입력 처리 | 시험 세이브 `qgp5` 저장 때 |
| 2026-11-28 | 캠프 → 행동 메뉴(`menu_camp_action`)에 선택지를 7개 더 넣으면 마지막 '캠프 메뉴로' 항목이 화면 밖으로 잘린다 | 메뉴 화면 높이 | 시험 선택지는 개수를 줄이거나 위쪽에 넣는다 |
| 2026-11-25 | 첫 메시가 `null`인 아이템 5개(토너먼트 갑옷 등)는 아이콘이 없음 | 모델 없는 내부 아이템 | UIS 목록에서 제외 |
| 2026-12-04 | 화면 왼쪽 아래에 엔진이 알림 문구(획득·경험치·경고)를 찍는다. 화면(presentation)이 떠 있어도 그 위에 겹쳐 나온다 | 엔진 동작. 화면 좌표(1000 x 750)로 x 20~360, y 85~190 범위(1920 x 1080 캡처에서 왼쪽 38~690px, 위에서 750~900px) | 모드 화면은 이 구역에 글자·버튼·상자를 두지 않는다(시험이 화면마다 검사) |
| 2026-12-04 | 게임 버튼(`create_game_button_overlay`)의 글자는 버튼 안쪽 폭을 넘으면 엔진이 줄여 그린다. 한글은 안쪽 폭을 거의 채우면 양 끝 글자가 테두리에 닿아 보인다 | 엔진 동작(캡처 실측) | 버튼 폭을 글자 수에 맞춰 정한다. 화면별 판정은 `docs/final/10_design/3_PROGRESS.md` |
| 2026-12-04 | 메뉴 선택지 문구가 `{!}`로 시작하면 번역 csv를 거치지 않고 txt의 글이 그대로 보인다. pandol 이식 기능·PCTF·전체 아이템 상점의 메뉴 선택지는 이 방식이라 `languages` csv에서 찾으면 나오지 않는다 | 엔진 동작 | 문구를 찾을 때 `menus.txt`를 본다 |
| 2026-12-05 | 이 PC의 설치 전 백업은 2026-11-20부터 `backup\<작업>_<YYYY-MM-DD>` 꼴로 쌓였다. 그보다 앞선 모드 설치 백업은 `B_…`·`C_…`·`U_…`처럼 모드 이름을 쓴 폴더다 | — | 새 백업은 `<작업>_<YYYY-MM-DD>`(`docs/backup-rollback.md`) |
| 2026-12-05 | 수치 설정 화면에서 값을 하나라도 바꾸면 WSE 문서 폴더의 `osoconfig.json`이 통째로 다시 쓰이고, 파일에 없던 키가 기본값으로 더해진다(152 → 156키: `command n1`·`n2`·`n3`, `ps mul`) | 모드 동작. 저장할 때 지금 판의 키 전부를 쓴다. 있던 값은 그대로다 | 문제 아님. 게임 전후 해시 비교에서 이 파일만 달라지는 것은 정상이다 |
| 2026-12-05 | 전투 트리거가 `key_clicked`로 입력을 받는 화면을 열면, 그 프레임에 그 화면의 매 프레임 트리거(-61)도 돌아 같은 키 눌림을 본다. 같은 키로 닫게 만든 화면(전장 지휘 F10)은 열리자마자 닫혀 아무 일도 없는 것처럼 보였다 | 엔진 동작(게임 실측, `build\fin13`) | 연 뒤 잠시(3프레임) 그 키를 무시한다(`rtc_patch.ARM_FRAMES`, `build\fin14`) |
| 2026-12-05 | WSE2 실행 파일은 키 입력을 DirectInput(`DINPUT8.dll`)으로 읽는다. 들판 전투 장면은 `rgl_log.txt`에 `Starting map random_scene_plain_small in mode lead_charge`로 남아 어느 전투 템플릿인지 알 수 있다 | 실행 파일 문자열, 로그 | 전투 템플릿에 넣은 기능을 볼 때 로그로 템플릿을 확인한다 |
| 2026-12-05 | 게임 창을 캡처하면 가끔 검은 그림이 저장된다(화면을 연 직후, 125장 가운데 2장) | 화면 전환 중에 찍힌 것으로 본다(미확인) | 찍은 뒤 파일 크기나 모아보기로 확인하고 검은 것은 다시 찍는다 |
| 2026-12-05 | PoP의 새 게임은 시작 선택지 메뉴를 차례로 거친다. pandol 이식의 시작 주둔군 안내 메뉴(`menu_start_game_open_ammo_decrease_or_not`)도 그 사이에 뜨며, `돌아가기`로 나오면 세이브 칸이 만들어지지 않는다 | — | 새 게임 흐름의 문구 확인은 세이브를 만들지 않고 할 수 있다 |
| 2026-12-05 | PoP 원본 화면 `prsnt_set_vassal_title`(봉신 칭호 설정)의 이벤트 트리거는 입력칸 2개와 버튼 2개를 전역 변수에 담은 첫 오버레이 번호 + 만든 순서로 가린다. 원본 문구 레코드에 `qstr_Close`(`닫기`)·`qstr_Done`(`완료`)·`qstr_Back.`(`뒤로.`)가 있다 | — | 원본 화면에 버튼을 더할 때 새 문구 레코드 없이 이 레코드를 쓸 수 있다 |
| 2026-12-05 | PoP 원본 `troop_can_use_item`의 무기·방어구 종류 검사가 `eq` 여러 개로 이어져(AND) 늘 거짓이라 비교값이 0이 된다. 장비 개선 상점(`prepare_dummy_and_wardrobe_for_upgrade`)에서 요구 힘 1 이상인 무기·방어구가 모두 빠지고, 방패는 병종의 방패 숙련(개인 기사단 기사 2, 하사관 1)으로 걸러진다 | 원본 스크립트 결함 | OSO 단계가 그 상점의 사용 가능 판정 거르기를 뺀다(`oso_orders.wardrobe_fix`). 남는 조건: 종류, 아이템 슬롯 65(맞춤 병종용), 성별, 가격대 |
| 2026-12-05 | 보급 마차(`itm_baggage_train`)는 값 0이고 음식 표식(0x80000)이 있다. 원본은 작전실 관리인이 500 디나르(14일에 한 번), 선술집 주인이 전리품 2개로 준다. 게임 정보창(`show_item_details`)의 구매가는 엔진이 아이템 값 x 넷째 인수(%)로 계산해 값 0이면 무엇을 넘겨도 0이다(게임 내 확인) | — | 전체 상점은 값 0 아이템을 빼되 보급 마차만 500 디나르 고정 값으로 판다(`uis_patch.SPECIAL_PRICE`). `item_kinds1.txt`의 값도 500으로 쓰고 정보창 계수를 100으로 둔다. 상인 판매 표식(0x10000)이 없고 무역품이 아니어서 판매 계수가 100 미만이라 되팔기 이득은 없다(Pendor Tweaks 판매 배율을 올리면 예외). 아이템 값이 500이 되어 기사단 요새 창고의 재고 판매 대상에 든다(판매가는 값의 `sell_pct`%, 기본 20% = 100 디나르). 원본 상인에게 되팔 때 정보창 판매가는 100(2026-12-11 게임 확인) |
| 2026-12-05 | 번역 키(`languages` csv)가 있는 세력·병종은 실행 중에 이름을 바꿔도 화면에 번역 이름이 나온다(2026-11-25 병종 기록과 같은 동작으로 판단). 세력 이름은 세이브에 저장된다: `sg04.sav`에 `New Order!`가 있고, 키를 뺀 뒤 그 세이브를 불러오면 영어 이름이 보였다. 일반 병종 이름(`New Order Knight` 등)은 세이브에서 찾지 못했다(병종 이름 변경이 저장되는지는 미확인). 원본 PoP도 작전실에서 기사단을 세운 뒤 `players_order_name_set`이 0이면 이름 짓기(`menu_auto_name_order`, `prsnt_name_order`)로 보낸다 | 번역 키 삭제의 부작용 | 개인 기사단 이름 바꾸기는 `fac_player_knights`·`trp_player_knight(_save)`·`trp_player_sergeant(_save)`의 키를 en·ko csv에서 빼고 같은 한국어를 txt 이름에 쓴다. `game_start`·`wse_savegame_loaded` 끝에서 `players_order_name_set`이 0이면 세력 이름을 `신 기사단!`으로 맞춘다(변수는 그대로, `oso_orders.DEFAULT_NAME_OPS`). 게임 내 확인 |
| 2026-12-05 | 게임의 한국어 옵션 이름은 `전투 규모`다(게임 폴더 `languages\ko\ui.csv`의 `ui_battle_size`) | — | 화면 문구에서 게임 옵션을 가리킬 때 이 이름을 쓴다 |
| 2026-12-06 | 개인 기사단 병종(`trp_player_knight`·`trp_player_sergeant`)의 능력치·장비를 바꿔도 세이브를 다시 불러오면 되돌아갈 수 있다 | PoP 원본이 불러올 때 `detect_load_restore_custom_troops`로 `_save` 사본 → 병종을 복사하고, 매일 병종 → 사본을 복사하며, 장비 개선 완료도 사본에 먼저 쓴 뒤 병종으로 복사한다(스크립트 확인. 2026-12-06 fin24에서 고친 값이 `_save`에도 들어가는 것을 게임에서 확인) | 병종을 고칠 때마다 `copy_complete_troop <병종> <병종>_save 0`으로 사본도 맞춘다(`oso_ckstat.py`) |

- 지도에서 도시 위에 마우스를 올리면 도시 이름·총원과 **수비대 병종별 인원** 정보창이 나온다(2026-11-28, 시작 주둔군 확인에 씀).
- 관계 막대·진행 막대 UI 리소스(`talk_relation_bar`·`talk_reln_pointer`·`progressbar`·`progressbar_handle`)는 게임 본체 `CommonRes\core_ui_meshes.brf`에 있다. 모듈 `meshes.txt`에 메시 줄만 넣으면 쓸 수 있다(2026-11-28).

- 스킨 머리 모양 번호는 `skins.txt`의 스킨별 머리 목록 순서다. 목록 중간에 넣으면 기존 캐릭터 얼굴 키의 머리가 바뀌므로 끝에만 붙인다. 2026-11-28 `pretty_woman` 20 -> 58(빌드 10b단계).
- Complete 접견실(`enter_court`)은 그 도시·성에 붙은 부대와 주둔군의 영웅을 모두 세운다(`get_heroes_attached_to_center`, pandol도 같음). 처음 보는 영웅과의 대화는 조건 없는 `start:companion_comment`("항복하든지 죽든지")에 걸린다(2026-11-28 확인).
- 메뉴에서 `change_screen_map_conversation`만 부르면(장면 준비 없이) WSE2가 `mbMission::start` 접근 위반으로 죽는다. 성 면회처럼 `scn_conversation_scene` 방문자를 정한 뒤 연다(2026-11-28).
- 세이브는 전역 변수 값을 번호로 저장한다. 목록 중간에 변수를 끼우면 뒤 변수 값이 밀린다(2026-11-28, Tweaks base 변경 때 FIX-4로 처리). 목록 끝에 붙인 병종·부대 틀·지도 트리거는 기존 세이브에서 문제없이 불러와졌다.
- WSE2 실행 파일에 `--module pandol`을 줘도 Complete가 열렸다(2026-11-28). 다른 모듈 비교는 이 방법으로 안 된다.
- (2026-11-28, OSO P1 실측) 정지 거점(기사단 요새) 주둔군의 부상자도 엔진이 회복시킨다(30명 → 약 134시간 뒤 2명). 파티 하나에 병종 40종을 넣으면 스택 40개로 모두 들어간다(그 이상은 미확인). 영웅 보관 병종의 인벤토리 용량은 106(장비 10 + 96)이고 `change_screen_loot`에서 96칸이 스크롤로 보인다. 이 빌드의 AI 거점 반복 범위는 파티 22~169(도시 22~39·성 40~79·마을 80~169)라 기사단 요새(177)는 AI 공성 대상이 아니다. 성 주둔군 교환 화면 확장(올리기·내리기)은 `trp_quick_battle_6_player` 슬롯 406 = 12를 넣고 `change_screen_exchange_members 1`을 부르면 붙는다.
- (2026-11-28, OSO P2) 화면에서 글자 버튼(`create_button_overlay`)은 나중에 만든 `mesh_white_plane` 판(불투명이라도) 위에 그려진다. 글자 오버레이(`create_text_overlay`)는 판 아래로 가려졌다(게임 버튼은 판 아래에 둔 적이 없어 미확인). 겹침 패널을 띄울 때는 아래 글자 버튼을 만들지 않아야 한다. `mesh_white_plane`은 `overlay_set_size` 값 = 너비 x 50(1000 기준 좌표)으로 원하는 크기가 된다. `troop_remove_gold`·`troop_add_gold`는 엔진이 소지금 변화 메시지를 띄운다. 원본 `game_get_troop_wage`는 `initialize_exchange_screen_extensions`(Ctrl 키 조합으로 병력·포로를 옮기는 처리)를 부르고 교환 화면 슬롯을 쓰므로 화면 스크립트에서 직접 부르지 않는다.
- (2026-11-28, OSO P3) `mesh_white_plane`에 `overlay_set_color`로 준 어두운 색은 게임에서 지정값보다 밝게 보인다(0x3A2816이 중간 갈색으로, 0x140C06이 어두운 갈색으로 보임). 이 빌드의 `game_get_upgrade_cost`는 PCTF가 켜져 있으면 `pctf_up_convert p_main_party`를 부르므로(부대 병종 변환) 화면에서 직접 부르지 않는다. 시험용 확인 선택지에서 `party_count_members_of_type p_main_party <병종>`이 교환 화면 스택 인원보다 2 많게 나왔다(같은 병종 포로 2명을 함께 센 것으로 추정, 미확인). 메뉴 선택지가 30개 가까이 되면 아래쪽 선택지가 스크롤로도 보이지 않았다(요새 메뉴 + 임시 선택지 11개).
- (2026-11-28, OSO P4) 화면(presentation) 이벤트에서 `change_screen_exchange_members 1`을 화면 닫기(`presentation_set_duration 0`) 바로 뒤에 부르면 엔진 교환 화면이 열리지 않고 메뉴로 돌아왔다. `jump_to_menu`로 메뉴에 다시 들어가 메뉴 머리에서 부르면 열린다. 교환 화면의 `주기` 버튼은 고른 병종을 한 명씩 옮기고, 병종 줄을 끌어 놓으면 선택만 된다. 원본 예산(`prsnt_budget_report`)은 기사단 요새 주둔군이 추대 직후 구성(330명: 기사 50·하사관 80·`trp_mercenary_armcrossbow` 100·`trp_mercenary_swordsman` 100)과 같으면 임금을 받지 않고, 다르면 전체 주급 합 x 3/4 + 500을 받는다. 원본 `pop_sort_garrison`은 도시·성(파티 `p_town_1`~`p_village_1`)만 정렬한다.
- (2026-11-28, OSO P8) 원본 8시간 트리거 #60은 순찰대(`pt_stronghold_patrol`)의 이동 목표를 '집'으로 보고, 그곳에 들어가면 포로를 넘긴 뒤 슬롯 123 대상 주변 순찰로 되돌린다(슬롯 123이 0이면 건너뜀). 거점에서 '잠시 휴식' 뒤 지도 대기는 왼쪽 버튼을 1초쯤 누르고 있으면 끝난다. Esc는 저장 버튼이 있는 일시정지 메뉴를 연다(2026-11-29). 게임을 띄우고 세이브가 불러와진 26초 뒤 엔진 로그에 'Saving game…'과 함께 `sg02.sav`가 저장되었다(에이전트 조작 전, 원인 미확인). 문서 폴더 세이브 쓰기는 PowerShell에서 거부됐다(cmd는 권한 검사에 막혀 시도되지 않음).
- (2026-11-28, OSO P7) 메뉴 머리에서 `change_screen_loot <병종>`을 부르면 그 병종 인벤토리가 왼쪽에 나오는 전리품 화면이 열린다(화면 이벤트에서 메뉴로 돌아가 여는 방식). 끌어 놓기는 물건을 커서에 든 상태로 남을 때가 있어, 칸을 한 번 더 눌러 내려놓았다. `troop_get_inventory_capacity`는 장비 칸 10개를 포함한 106을 준다. `itm_baggage_train`(보급 마차)은 음식 표식이 있는 무역품인데 값이 0이다. 이 세이브의 피닉스 기사단 원본 계열 맨 아래는 '제국 시민', 자동 승급 1명 비용 10 데나르.
- (2026-11-28, OSO P5) 원본은 플레이어 소유 거점 주둔군 훈련을 단순 트리거 #31의 `party_upgrade_with_xp <거점> <경험치> 0`으로 한다(경험치와 승급을 엔진이 처리). 쉬는 동안에도 24시간 단순 트리거가 돌아 OSO 매일 처리(완공)가 하루 휴식 안에 실행되었다. 화면 글자 오버레이는 줄바꿈 없이 화면 오른쪽 밖으로 잘린다. 가운뎃점(·)은 이 빌드의 글꼴 검사(`font_ok`)에 걸린다.
- (2026-11-29, OSO P12) 교환 화면은 항상 주 부대와 상대 파티 사이지만, WSE2 `set_main_party`(3030)로 주 부대를 잠시 정적 파티로 바꾸면 임의의 두 파티 사이에서 열 수 있다. 닫힌 뒤 메뉴 머리에서 되돌린다. 동적 파티를 주 부대로 하면 세이브가 손상된다(WSE2 문서). 교환 화면에서 Shift+클릭은 10명씩 옮긴다.
- (2026-11-29, OSO P15) `party_set_ai_behavior` 이동(1)으로 우호 도시·성을 목표로 주면 부대가 스스로 그 안에 들어가고(`party_is_in_any_town`), 옆에 강한 적이 있어도 30시간 동안 공격받지 않았다. `party_attach_to_party`는 필요 없었다.
- (2026-11-29, OSO P16) 대화 줄을 목록 끝에 붙이면 선택지도 맨 아래에 나오고 기존 세이브에서 그대로 동작했다. 같은 인물이라도 시작 대사는 `talk_context`에 따라 다르다(회관 = 1. 0이나 2로 열면 순찰·영주용 대사가 먼저 걸린다). 대화에서 `jump_to_menu` + `finish_mission` 뒤 메뉴 머리에서 `start_presentation`을 부르면 화면이 열린다.
- (2026-11-29, Pendor Tweaks) 변수 목록 중간의 쓰지 않던 채움 칸 이름을 새 변수로 바꾸면 기존 세이브에서 0으로 읽히고 다른 값은 그대로다(게임 내 확인). 영지 건물 번호는 파티 슬롯 250~292, 진행 중인 건물은 슬롯 124, 끝나는 시각은 125.
- (2026-11-29, OSO P21) 영주 부대를 적 성 옆에 두고 `party_set_ai_state <부대> 1 <성>`을 부르면 한 시간 안에 원본 트리거가 그 성의 슬롯 54에 포위 부대를 넣는다(실제 포위를 만드는 시험 방법). 게임 창 크기를 실행 중에 줄이면 화면은 따라 줄지만 클릭 위치는 맞지 않는다.
- (2026-11-29, OMCS 조사) 원본 영주는 병종 번호 연속 구간(505~634)으로만 식별되고 빈 자리가 없다. 구간 경계는 404개 레코드에서 쓰인다. `npc_decision_checklist_party_ai`는 지역 변수를 127번까지 쓴다(한도 128로 보이며 미확인). 관계는 슬롯 번호 = 상대 병종 번호로 저장된다. 상세 `docs/omcs/OMCS_00_AUDIT.md`
- (2026-11-30, OSO UI) 화면 위젯 실측: `create_game_button_overlay`의 `overlay_set_size`는 화면 단위 너비·높이(예 80, 30)이고 글자도 함께 줄며, `overlay_set_color`로 글자색이 바뀐다. 숫자 상자는 크기를 바꿀 수 없다. 단순 글자 상자의 크기는 (화면 단위 너비, 높이 배율)이고 이벤트는 Enter·바깥 클릭 때 글자를 `s0`으로 준다. 엔진의 예/아니오 팝업 판은 메시 `message_window`, 긴 버튼은 `longer_button`이며 `meshes.txt` 끝에 등록하면 화면에서 쓸 수 있다.
- (2026-11-30, OSO A122) 파티 화면 부대 목록의 줄은 `pop_ui.brf`의 `party_member_button`·`_pressed`(재질 `ui_new`)다. 화면에서 통째로 늘이면 양 끝 문양이 찌그러지므로, 세 조각으로 나눈 메시를 새 BRF로 만들어 쓴다. 메시 정점 레코드는 41바이트(번호 4, 색 4, 법선 12, 접선 12 + 1, UV 8).
- (2026-11-30, OMCS P22) 엔진 실측: 세이브의 단순 트리거 수가 모듈보다 많으면 로드가 `Number of simple triggers in file … exceeds …`로 종료된다. `try_for_range` 안에서 순회 변수를 바꿔도 회차는 그대로(끝 값 변수를 바꾸면 길이가 바뀜). 영웅 병종의 이름·성별·얼굴 열쇠·능력치·장비는 세이브에 남는다. 부대 60개·45,000명을 더해도 지도 속도 변화 없음. 슬롯 2가 2가 아닌 포로 영웅은 원본 탈출 처리에서 빠진다. 새 영주 부대는 파티 슬롯 68~71에 지금 시각을 넣어야 원본 AI가 정상으로 고른다. WSE2 `dict_save_json`으로 게임 안 값을 파일로 내보내면 화면을 읽지 않고 판정할 수 있다.
- (2026-11-30, OMCS P23) 설치본에 지휘관 병종 60개(3124~3183)와 영주 구간 확장이 들어 있다(`docs/omcs/OMCS_03_RANGES.md`). 목록 끝에 둔 영웅도 순회·판정 연산을 바꾸면 원본 영주 AI가 다룬다. 슬롯 2를 일괄로 2로 되돌리는 원본 트리거(simple 130)에는 새 영웅을 넣지 않아야 한다.
- (2026-11-30, OMCS P25) WSE2 `troop_set_attribute`·`troop_set_skill`·`troop_set_proficiency`로 영웅 능력치를 내리는 것도 된다(레벨은 못 내림). `tab_troop_note_mesh`로 화면에 병종 초상을 넣으면 얼굴·장비가 바뀔 때 바로 다시 그려진다(크기 1000 = 약 265 x 257, 왼쪽 여백 약 60). `str_length`는 한글도 글자 수로 센다.
- (2026-12-01, OMCS P33·P34) 엔진은 부대에 들어 있지 않은 영웅의 체력을 회복시키지 않는다(60일 실측, `troop_is_wounded`가 풀리지 않음). 플레이어가 도운 전투가 끝나면 같은 시각에 한쪽이 0명인 `game_event_simulate_battle`이 한 번 더 불린다. 세이브의 파티 틀 수가 모듈보다 많으면 `Number of party_templates in file … exceeds …`로 종료된다. 군대 60개에서 1시간 처리 평균 3.4ms.
- (2026-11-29, OSO P19) 요새 메뉴에서 연 본부나 상점(UIS) 화면을 Esc나 `닫기`로 닫으면 메뉴 머리가 정확히 1회 다시 돈다(화면을 여는 동안과 쪽을 넘기는 동안은 돌지 않음). 엔진은 방금 없앤 파티 번호를 바로 다시 주지 않았다(시험 한 번).
- (2026-11-29, OSO P18) 지도 부대에 `ai_bhvr_travel_to_party`로 도시를 지정해도 강한 적이 가까우면 엔진의 자동 회피가 이동을 덮어써 도시 앞(거리 0)에서 달아나고 들어가지 않는다. `party_set_ai_initiative` 0이면 들어가고(`party_is_in_any_town` 참), 들어간 부대는 쫓아온 적이 거리 1에 있어도 공격받지 않았다.
- (2026-11-29, OSO P17) `troop_set_inventory_slot`·`_modifier`·`troop_inventory_slot_set_item_amount`로 소지품을 창고 병종으로 옮길 수 있다(게임 내: 말·식량 이동과 남은 양 바꾸기. 접두사 보존은 단위 시험). `party_upgrade_with_xp`는 같은 조건에서도 결과가 조금씩 달라 비교할 때는 여러 번 합쳐야 한다. 요새 메뉴는 선택지가 28개쯤 되면 맨 아래 것이 화면에 나오지 않는다. 휴식 중에 저장한 세이브는 불러오자마자 휴식이 이어진다.
- (2026-12-03, OSO_21) 기사단장 퀘스트 `qst_order_grandmaster`는 게임 전체에 하나다(슬롯 11 단계 0~6, 6 맡긴 기사, 12 시작 거점, 1 요새 근처). 시작은 소속 기사단 지부(거점 슬롯 289)가 있는 도시·성에서 `성으로 간다`/영주 회관을 누를 때(세력 슬롯 72 = 6, 71 >= 300, 단계 0) 습격 미션이 열리고, 이기든 지든 퀘스트가 시작된다(새 게임에서 확인). 소속(`trp_player` 슬롯 162)도 하나뿐이라 여러 기사단의 기사단장 퀘스트를 동시에 진행할 수 없다. 요새 주인은 4 -> 5 점령 때의 소속, 기사단장(계급 7)은 5 -> 6의 맡긴 기사단이다. 기사단 관계는 세 세력(`fac_player_faction`·`_supporters_faction`·`fac_player_knights`)에 같은 값이고, 계급 점수 획득 배율 (관계+100)%, 0 미만이면 소속 기사단 기사와 대화할 때 제명된다. 새 게임 시작 옵션 `모든 기사단 지부 건립`을 고르면 용 기사단 지부 3곳(레이븐스턴 포함), 그리폰·광휘의 십자가 관계 20으로 시작했다. 지도에서 마우스 휠·키보드 확대가 원격 조작으로는 먹지 않았다.
- (2026-12-03, OSO_21) 파티 창 목록 줄 `party_member_button`은 재질 `ui_new`(텍스처 `interface.dds` 1024x1024, UV 약 0.017~0.446 x 0.954~0.996)이고, 그림에 아래·오른쪽 5픽셀 반투명 그림자(알파 153 -> 17)와 둥근 끝 검은 테가 들어 있어 밝은 바탕 위에서는 잘려 보인다. 뒤에 어두운 판(흑갈색 85%)을 깔면 원본처럼 보인다(게임 확인). 화면 판 메시를 숨겼다(크기 0·투명도 0) 다른 단계에서 되살리는 방식은 게임에서 보이지 않았다.
- (2026-12-03, OSO_22) `try_begin` 블록 안의 조건 연산이 실패하면 그 블록만 빠져나오고, 바깥 `try_for_range`의 남은 연산은 계속 돈다(반복을 건너뛰지 않음). 목록 필터는 통과 표시 변수를 두고 반복 수준에서 그 값을 확인해야 한다. 거점 영주 슬롯(파티 슬롯 7)의 빈 값은 -1이고, `trp_player`가 병종 0이라 0은 플레이어 소유다.
- (2026-12-05, WSE2 SDK 헤더) `wse_window_opened`의 인수는 창 번호, 창 인수 1, 창 인수 2다. 부대 창(창 번호 8)의 창 인수 1은 모드: 0 `pwm_view`(내 부대 보기), 1 `pwm_exchange_members`, 2 `pwm_trade_prisoners`, 3 `pwm_buy_mercenaries`, 4 `pwm_battle_result`, 5 `pwm_battle_view`, 6 `pwm_exchange_leader`, 7 `pwm_give_members`(`WSE2 SDK\header_common_addon.py`). 창 인수 2의 뜻은 SDK에 없고, 창 닫힘 콜백도 없다. PCTF의 승급 버튼 정리는 처음에 모드 0에서만 켜져 교환 화면에서는 승급 대상이 하나여도 버튼이 두 개였고, 같은 날 교환 계열 모드(1·6·7)까지 넓혔다(`1c5c26d`, `docs/final/11_fix/FIX_NOTE_9.md` 7절).
- (2026-12-05, RTC 게임 확인) 입력을 받는 화면(플래그 0)이 떠 있어도 플레이어 몸은 이동 키(WASD 등)로 움직인다. 읽기 전용 HUD 화면(플래그 1, PoP의 처치 수·병력 막대·작은 지도)을 다른 트리거가 다시 열면 떠 있던 입력 화면이 닫힌다. PoP 작은 지도 트리거는 매 프레임 돈다(`lead_charge`, `castle_attack_walls_belfry`, `castle_attack_walls_ladder`, `bandit_lair`). 전투 화면 가운데의 `내리기`, 아군 이름 표시는 원본 것이다.
- (2026-12-05, RTC 게임 확인) `omit_key_once`는 숫자 키의 원본 반응(대형 '주목')은 막지만 원본 명령 키 F1~F8·=·-와 G(무기 버리기)·Q(임무 창)는 막지 못한다. 화면 run에서도, 매 프레임 미션 트리거에서도 같다. 키를 다시 배정하는 연산도 없다.
- (2026-12-05, RTC 게임 확인) WSE2 모드용 게임 키 `gk_custom_1`~`20`(75~94)은 `설정 > 조작 설정` 목록 아래에 보인다. 기본 키는 모듈 폴더의 `module_controls_template.ini`(ASCII, CRLF, `CustomN[0]=키 번호`)에서 읽고 `module_controls.ini`는 읽지 않는다. 이름은 모듈 `languages\<언어>\ui.csv`의 `ui_custom_key_N`(1부터)이다. 읽기는 `game_key_is_down`·`game_key_clicked`(73), 배정된 키는 `game_key_get_key`(3100), 키 이름은 `game_key_get_mapped_key_name`(65). `game_key_clicked`는 원격 조작의 길이 0인 누름을 놓친다(0.3초쯤 누르면 잡힘, 원시 `key_clicked`는 잡음).
- (2026-12-05, RTC 게임 확인) 멀티용 `player_control_agent`는 싱글 전투에서 쓸 수 없다. `multiplayer_get_my_player`가 -1이고 연산이 `SCRIPT ERROR … Invalid Player ID`를 낸다. 싱글에서 플레이어 몸을 AI에 넘기는 연산은 없다.
- (2026-12-05, RTC 대역 시험) `spawn_agent`로 만든 에이전트는 소속 부대가 -1이다. PoP 에이전트 생성 트리거(`ti_on_agent_spawn`) 가운데 부대를 조회하는 것(`lead_charge` 18번의 `agent_reassign_team`·`party_get_morale`, `castle_attack_walls_defenders_sally` 9번)이 `Invalid Party ID: -1`을 낸다. 생성 트리거는 `spawn_agent` 안에서 바로 돈다(앞뒤로 둔 변수로 건너뛸 수 있었다). `trp_player`로 둘째 에이전트를 만들면 `team_set_order_listener` 대형 고르기가 듣지 않고, 그 에이전트를 `agent_fade_out`으로 지우면 전투 결과에 플레이어가 '1 사망'으로 잡히며 사망 카메라가 켜진다(살아 있는 채 퇴각하면 사상자 없음). 부대 안 영웅으로 만들어 지우면 그 영웅이 사망으로 잡혀 부대 인원이 준다. 일반 병종은 지워도 정상이다. `remove_agent`는 죽이거나 다치게 해 부대 인원이 준다.
- (2026-12-06, RTC 대역 게임 확인) 전투가 끝날 때 PoP `count_mission_casualties_from_agents`는 `try_for_agents`로 모든 에이전트를 돌며 살아 있지 않은 것을 사상자로 센다(플레이어 부대 → `p_player_casualties`, 그 밖의 아군 → `p_ally_casualties`, 적 → `p_enemy_casualties`). 플레이어 부대가 아닌 아군이 하나라도 있으면 `any_allies_at_the_last_battle` = 1. `agent_fade_out`으로 지운 에이전트도 '살아 있지 않음'으로 남아 여기에 걸린다. 결과 화면(`menu_battle_debrief`)의 `아군 사상자:` 둘째 줄이 `p_ally_casualties`다.
- (2026-12-06, RTC 대역 게임 확인) 결과 화면의 `[처치 수]`는 PoP `pf_print_kill_count_to_s0_new`가 만든다. 같은 편 영웅 에이전트마다 `이름: n`(플레이어·동료), `이름(아군): n`(부대 밖 영웅), 그 뒤 본대 병종마다 `이름 수(본대): …`를 적고, 영웅의 처치·기절 수를 병종 슬롯 199·179(누적)와 401·402에 더한다. 원본 `print_kill_count_to_s0`도 같은 일을 한다(슬롯 440~443에 정렬용 값).
- (2026-12-06, 원격 조작) 메인 메뉴의 `게임 불러오기`는 마우스를 뗄 때 눌리고, 누른 채 벗어나면 취소된다. 지도 화면에서 마우스가 화면 가장자리에 있으면 지도가 그쪽으로 굴러간다. 전투 결과 화면(`menu_battle_debrief`)에서는 창 닫기(X)가 반응하지 않았다.
- (2026-12-06, RTC 배치 단계 조사, 같은 날 정정) 통합 모듈의 Immersive Pendor `전투 계획`(`menu_ip_prebattle`·`menu_ip_deploy`, 스크립트 `ip_deploy_tiers`·`ip_deploy_apply`·`ip_deploy_release`, 플레이어 병종 슬롯 202·206·210~253, 에이전트 슬롯 990·991)은 메뉴로 가는 연결만 없다. Immersive 조립본 `build\I`에서도 같다. 스크립트는 `mst_lead_charge`의 원본 트리거가 부른다: 슬롯 202가 1 이상이고 205가 6 미만이면 0.5초마다 `ip_deploy_apply`(6번), 병사가 생길 때 `ip_deploy_apply`, 명령을 내리면(슬롯 206이 1 이상) `ip_deploy_release`. `ip_deploy_apply`는 플레이어의 지금 자리를 기준으로 대형 0~3을 줄 세우고 `agent_set_scripted_destination … 1 0`(공격 허용)으로 붙잡는다. 처음에는 부르는 곳이 없다고 적었으나 틀렸다. 전장 지휘 fin29부터 들판 전투 메뉴에서 이 메뉴로 잇는다(`docs/rtc/RTC_02_IMPLEMENTATION.md` 3-5절).
- (2026-12-06, RTC 배치 시험) 치트 메뉴로 전투 상대 부르기: 콘솔(Ctrl+`)에 `cheatmenu` → 야영 메뉴를 아래로 → `VADER 병종 테스트 메뉴`(영주 소환 화면) → `시험 메뉴로 돌아가기`(`menu_camp_vader2`) → `군소 세력을 소환한다...`(`menu_camp_minor`) → `이단심문 군대 소환` 등. 플레이어 둘레에 생기고 지도에서 눌러 조우한다. `무작위 군소 기사단을 생성해 시험한다`는 적이 아니라 플레이어 부대에 기사 100명을 넣는다. 지도에서 적이 먼저 덤벼 온 전투(농민 반란군 출현 사건 등)는 일반 조우 메뉴를 거치지 않는다. 들판 장면에 따라 적은 시작 자리에서 500 m 넘게 떨어져 생길 수 있다. 밤 지도에서 부른 부대가 안 보이면 스페이스로 시간을 흘리면 다가와 대화가 열린다(이단심문단은 중립, `항복해라, 아니면 죽는다!` → 일반 조우 메뉴).
- (2026-12-06, RTC 일제 사격 키 조사) PoP 전투 템플릿은 J·K·L·;·U를 대형 단축키로, H를 방패 버리기로 `key_clicked`에서 읽는다(컴파일된 `mission_templates.txt`를 키 번호로 훑어 확인). 새 전투 키를 정할 때 이 키들을 피한다. 원격 조작 도구의 `middle_click`은 길이 0인 누름이라 게임이 놓친다. user32 `mouse_event`로 누름과 뗌 사이를 150 ms 두면 듣는다(`docs/TROUBLESHOOTING.md` 10절).
- (2026-12-07, RTC 게임 확인) 전장 구석 땅속에 숨긴 플레이어 몸도 명령 지도(Backspace)에 점으로 그려지고, 다시 생각한 적 AI가 그 몸을 목표로 달려간다. 화면은 한 번에 하나만 떠 있어, 입력을 받는 화면이 떠 있는 동안 PoP 작은 지도 화면(`prsnt_mini_map`)은 뜨지 못한다(그 화면의 지도 부분을 다른 화면 안에 만들면 같은 스크립트로 다시 그릴 수 있다). 원본 명령은 미션 트리거 `ti_on_order_issued`(-71)로 받을 수 있고 인자 1이 명령 번호다(`mordr_stand_closer` 7, `mordr_spread_out` 8, `mordr_form_1_row`~`5_row` 22~26). WSE2 모드용 게임 키는 `gk_custom_1`~`20`뿐이라 전장 지휘가 19개를 쓴 지금 1개만 남았다. 게임은 창이 최소화된 채로 뜰 수 있다(user32 `ShowWindow` 3으로 최대화).
- (2026-12-07, RTC 줄 붙잡기 조사) PoP는 대형을 스스로 다시 움직인다. ① `mst_lead_charge`의 1초 트리거가 5번째마다 대형 0·1·2를 `infantry`·`archer`·`cavalry_formation_type`이 0이 아니면 적 평균 위치 쪽으로 다시 세운다(전투 시작 전 1·1·4, PoP 돌격이 0으로 둠). ② `pf_shooter_ai`(0.3초마다, `pf_g_shooter_ai`가 켜져 있을 때)는 이동 명령이 고수(0)·돌격(2)인 대형의 말 없는 사수(슬롯 15 = 0, 사격 중지 아님)를 보고, 고수면 원거리 무기를 든 병사의 지정 목적지를 `agent_clear_scripted_mode`로 지운다. 제자리 정지(11)인 대형은 보지 않는다. ③ PoP는 에이전트 슬롯 46을 병사의 대형으로 보고 1초마다 그 대형으로 되돌리므로 `agent_set_division`과 같이 둬야 한다. 에이전트 슬롯 1210~1212는 통합 모듈의 어느 단계도 쓰지 않아 전장 지휘가 쓴다. 원격 조작에서 대형 숫자 키는 0.2초 누르지 않으면 고르기가 `전체`로 남는다
- (2026-12-13, RTC 명령 대기열 조사) PoP 대형이 켜진 대형에 이동 명령을 내면 원본이 명령 위치를 클릭한 곳에서 옆으로 옮겨 둔다. 그 뒤 `mst_lead_charge` 67번 트리거는 5초마다 대형의 방향만 바꾸고 명령 위치는 옮기지 않는다. 원본 명령 패널의 돌격은 PoP 대형을 '지금 고른' 대형(`g_formation_group*_selected`)에서 풀므로, 고르지 않은 대형에 돌격을 낼 때는 `formation_end`를 따로 부른다. 에이전트 슬롯은 `q1` 앞 모듈 전체에서 1311까지만 상수로 쓰였다(컴파일된 txt를 훑어 확인).
- (2026-12-13, 병과 조사) WSE2 엔진은 팀마다 병과 자료를 9개만 만든다. `agent_set_division`은 병과 번호를 검사하지 않아 9 이상을 주면 자료 바깥 메모리에 쓰고, `team_give_order`는 0~8이 아닌 병과를 전체로 처리한다. 플레이어 팀에 명령을 낼 때, 지금 병과에 살아 있는 지휘자가 없는 병사는 병종의 병과로 되돌아간다(설정 `[BattleAi] bDisableDivisionReset`이 끔, 기본 0). 실행 파일과 PDB로 확인, 세부는 `docs/rtc/RTC_03_UNITS_PLAN.md` 3-1절.
- (2026-12-07, 야영 메뉴) 자체 모드가 선택지를 더해 `menu_camp_action`이 20개가 되자 아래쪽 선택지가 화면에서 잘렸다(사용자 보고). 21단계가 하위 메뉴 둘로 나눈다.
- (2026-12-12, 메뉴 줄 수) 메뉴는 한 화면에 9줄이고 10줄부터 스크롤이 생긴다. 24단계가 도시 메뉴의 자체 줄 셋을 한 줄로 묶지만, 자기 소유 도시는 원본 줄이 9개라 10줄이 되어 휠을 한 칸 내려야 `떠난다`가 보인다(사용자 결정으로 받아들임). 다른 도시는 9줄 이하다. 야영 모드 기능 메뉴는 조건부 줄이 다 켜져도 9줄이다.
- (2026-12-06, OSO_24 게임 확인) PoP 장비 개선 화면(`menu_upgrade_screen`)의 왼쪽 칸이 바꿀 병종의 더미(`g_pop_upgrade_troop_dummy`), 가운데가 플레이어 소지품(`trp_wardrobe`), 오른쪽이 상점이다. 능력치(예: 승마술)가 모자란 장비는 엔진이 `이 아이템을 사용할 수 없습니다`로 장착을 거부한다.
- (2026-12-05, OMCS 관계) PoP `change_player_relation_with_faction`은 플레이어 관계를 `fac_player_faction`, `fac_player_supporters_faction`, `fac_player_knights`에 쓴다. 플레이어가 다른 왕국의 용병·봉신이면 그 왕국 세력은 제 관계를 그대로 가진다. `set_relation`은 양쪽에 같이 쓴다.
- (2026-12-05, 한글화) pandol 한글 번역의 `menu_simple_encounter`(원문 `{reg10}` = 아군, `{reg11}` = 적군)와 `menu_join_battle`(원문 `{s1}` = 적, `{s2}` = 아군 부대)이 자리표시자를 바꿔 써서 병력 수와 편이 거꾸로 나왔다. 10단계가 고친다.
- (2026-12-05, OSO 장비 상점) PoP 장비 개선 상점(`prepare_dummy_and_wardrobe_for_upgrade`)은 아이템 번호 1572(`itm_strange_rune_dagger`) 앞까지만 돌고 아이템 슬롯 65(맞춤 병종용 표시, `kt_init_item_slots`가 1414개에 0·1을 넣음)가 0이 아닌 것만 받는다. 상점 병종 `trp_wardrobe`는 인벤토리 관리 15라 빈칸이 96개가 최대이고, 넘치면 비싼 것만 남는다. 컴파일된 txt의 아이템 상수는 태그 4<<56이 붙지만(예: 288230376151713316 = 1572) 엔진은 아래 비트만 읽어 순회 끝에 그냥 정수를 써도 된다.
- (2026-12-07, 세력 색) 월드맵 라벨 색은 거점·부대를 가진 세력의 색(`factions.txt`의 색 칸)이다. 세력 색은 세이브에 들어가므로 `factions.txt`만 바꾸면 새 게임에만 적용되고, 옛 세이브는 불러올 때 `faction_set_color`로 맞춰야 한다. PoP에서 세력 색을 바꾸는 원본 코드는 플레이어 왕국 색 고르기 대화와 소기사단 무작위 색(`generate_minor_order_knight`)뿐이다. 이 저장소는 나라가 될 수 있는 세력 19개의 색을 바꿨다(`docs/dpl/DPL_02_LOG.md` 7절)
- (2026-12-07, 병사 AI 조사) 설치본의 화기는 권총 6·머스킷 9·탄환 2(아이템 2,835개 가운데)이고, 처음부터 총을 든 병종은 3,384개 가운데 6개(`barclay_sapper_adv`, `barclay_Skirmishers`, `Holy_Sword_Knight`, NPC 3)다. 파비스 아이템은 5개(`itm_tab_shield_pavise_a`~`d`, `itm_spak_pavise_1`). 사기 스크립트는 `apply_effect_of_other_people_on_courage_scores`·`apply_death_effect_on_courage_scores`·`decide_run_away_or_not`(PoP는 `formation_decide_run_away_or_not`과 `orig_decide_run_away_or_not`도 있음), 공성 AI는 `siege_init_ai_and_belfry`·`cf_siege_assign_men_to_belfry`·`siege_move_archers_to_archer_positions`다. PoP 3.9.5 초판에는 '둔기 선호' 명령이 끝까지 남아 원거리 병사가 3초 뒤 근접 무기로 바꾸던 결함이 있었고 핫픽스로 고쳤다고 한다(스팀 토론, 설치본이 핫픽스 판인지는 미확인). WSE2 연산 헤더에 AI 무기 바꾸기를 막는 `agent_ai_set_can_weapon_switch`(3343) 등이 있다(게임 미확인). 정리는 `reports/`의 병사 AI 개선 정리 문서
- (2026-12-08, 병사 AI 게임 확인) 게임은 런처 없이 `mb_warband_wse2_x64.exe --module "Prophesy of Pendor Complete" --no-intro`로 바로 띄울 수 있다(작업 폴더를 게임 폴더로). 원격 조작 권한은 게임이 떠 있어야 `mb_warband_wse2_x64.exe`로 받을 수 있다. 치트로 공성까지: 포위 메뉴의 `병사들을 이끌고 공격한다.`로 들어가면 `castle_27_exterior`(발톱 성)는 `castle_attack_walls_ladder`(사다리)였다. 모드 옵션 화면의 버튼은 위 줄 왼쪽 140(전장 지휘)·오른쪽 860(기사단 요새), 아래 줄 200(pandol 기능)·500(완료)·800(Pendor Tweaks)에 있고 y는 680과 24다. 사다리 공성에서 성벽 위 수비병은 사다리 밑 공격병과 3차원 거리로 몇 m 안에 들어오므로, 거리로 반응하는 AI는 높낮이 차를 따로 봐야 한다(병사 AI ④가 사다리를 막은 것으로 보고 고침, `docs/sai/SAI_06_IMPL_COMPLETE.md`)
- (2026-12-08, 전장 지휘 배치) PoP 들판 전투(`mst_lead_charge`)의 적 AI 전술은 트리거 넷이 맡는다: 시작 2초 뒤 `select_battle_tactic`·`battle_tactic_init` 한 번, 5초마다 `battle_tactic_apply`(PoP 대형 옵션이 꺼졌거나 상대가 규율 세력이 아닐 때), 규율 세력이면 0.5초 뒤 `field_tactics 1` 한 번과 1초마다 `field_tactics`. 모두 플레이어 슬롯 206이 0일 때만 돌고, 적 병사의 지정 목적지를 주거나 지운다. 그래서 병사를 지정 목적지로 붙잡아 둘 때는 이 트리거를 멈춰야 한다(`docs/rtc/RTC_02_IMPLEMENTATION.md` 3-8절). 원격 조작에서 게임 창이 초점을 잃으면 게임이 멈추는 것으로 보인다(미확인)
- (2026-12-09, NFR 게임 확인) 지도에서 만난 부대와의 대화에서도 `get_player_agent_no`가 0 이상을 돌려주고, `current_town`은 마지막으로 들른 도시로 남는다. 대화가 장면 안인지는 `talk_context`로 가린다(지도 만남 = 2, 디버그 줄 `Talk context: 2`). 게임 버튼은 폭이 좁으면(40) 글자 한 자도 알아볼 수 없을 만큼 줄여 그린다(폭 90에서는 `지위 1` 네 자가 제 크기). 새 게임 시작은 배경 질문 → 깃발 → 저장 방식 → 능력치 화면(점수를 다 쓰기 전에는 `완료`가 듣지 않음) → 얼굴 → 시작 도시 고르기 순이고, 레이븐스턴 상단을 고르면 레이븐스턴 옆에서 시작한다. 치트 모드는 콘솔(Ctrl+`)에서 `cheatmenu`로 켜고, 켜지면 야영 메뉴 아래에 `--- 테스트 메뉴 ---`가 생긴다. DFES(중립 세력 국가화)는 새 게임에서 꺼져 있어 `규칙 설정`에서 켜야 건국이 돈다(`docs/nfr/NFR_03_COMPLETE.md`)
- (2026-12-10, 기사단 변환 원본) PoP 3.9.5 `get_knighthood_order_info`의 변환 원본(기사 reg21 / 하사관 reg22, `trp_` 생략): dragon_knight rav_knight / rav_kierguard, lion_knight sarleon_knight / sarleon_manatarms, empire_immortal empire_knight / empire_legionnaire, dshar_windrider dshar_noble_cavalry / dshar_dune_rider, lady_valkyrie valkyrie / fierd_hunter, griffon_knight pendor_knight / pendor_mtdmanatarms, falcon_knight maiden_adventurer / maiden_adventurer, raven_spear_knight rav_knight / mercenary_cavalry, radiant_cross_knight pendor_knight / mercenary_sharp, clarion_ranger sarleon_knight / sarleon_arm_longbowman, dawn_knight pendor_knight / vanskerry_warrior(반스케리 헤르시르), ebony_gauntlet pendor_foot_knight / pendor_manatarms, shadow_centurion empire_knight / empire_armored_pikeman, silvermist_ranger pendor_gray_archer / pendor_heavy_spearman, eventide_knight pendor_knight / singalian_horseman, phoenix_knight empire_knight / empire_horseman, shadowwolves_knight empire_knight / empire_arm_crossbowman, scorpion_assassin_knight dshar_noble_cavalry / dshar_ghazi_spearman, kraken_knight valkyrie / fierd_warrior. 개인 기사단(player_knight)은 왕국 문화(faction 슬롯 10). 귀족 병종 6종(sarleon_nobleman, rav_nobleman, dshar_nobleman, fierd_noblewoman, empire_nobleman, pendor_nobleman)은 계열 맨 아래로 승급해 오는 병종이 없다. maiden_adventurer는 fac_commoners 계열(maiden_cavalry에서 승급)이라 귀족 계열이 없다
- (2026-12-09, NFR 게임 확인) 콘솔(Ctrl+`)의 `cheatmenu`는 게임 치트 모드를 켜기만 하고, 끄는 것은 `nocheatmenu`다. 켜져 있으면 야영 메뉴 아래에 `-아래 치트는 개발자 전용입니다-`와 `--- 테스트 메뉴 ---`가 보인다.
- (2026-12-14, 공성 장면 조사, 파일 대조) 장면 파일(`SceneObj\*.sco`)은 소품과 식물을 번호가 아니라 이름으로 적어 모듈의 소품 번호가 달라도 맞는다. 다만 `scene_props.txt`의 트리거는 소리·입자 번호를 쓰므로 Native 정의를 그대로 옮기면 다른 효과를 가리킨다. 땅은 `scenes.txt`의 지형 코드로 만들어지므로 `.sco`만 바꾸면 안 된다. 거점의 장면 번호와 공성탑 여부는 세이브에 남고, 공성탑 거점은 도시 13·16과 성 1·2·4·7·8·9·11·13·21·34·35·38이다. 열리는 상자 소품은 종류 비트가 5인 것(`spr_chest_a`·`spr_container_*`·`spr_player_chest`·`spr_inventory`)이고 `scenes.txt`의 상자 병종 목록과 이어진다. 바깥 지형 `outer_terrain_desert_b`는 게임 본체 자원에만 있고 Complete가 불러오지 않는다. 시작 스크립트는 거점을 세력에 준 뒤 영주에게 다시 주므로 최종 세력은 영주 쪽이다(도시 6은 살레온 왕국). 자세한 것은 `docs/psos/PSOS_01_SCOPE.md`
- (2026-12-14, 파일 대조) 장면 파일(`SceneObj\*.sco`) 끝에는 지형 덩이(크기, 높이 층, 칠 층 11개)가 있다. 칠 층은 0이 이어지는 수와 값 묶음을 번갈아 적은 1바이트 세기라, 풀밭 칠을 눈이나 초원으로 옮기면 지형 코드를 바꾸지 않고 땅 겉모습을 바꿀 수 있다(`tools/wbmerge/sco.py`의 `paint`. 게임 화면 확인은 아직). 지형 코드의 땅 종류 자리는 48자리 코드의 아홉째다.
- (2026-12-14, 파일 대조) `Data\flora_kinds.txt`에서 나무(깃발 `0x400000`)는 모양마다 두 줄(메시·충돌체, 다른 나무 이름 두 개)이고 나머지는 한 줄이다. 줄 수가 어긋나면 뒤의 식물을 잘못 읽을 수 있다(추정). 거리 장면의 9~12번은 상인 자리(12는 말 상인)이고, 받은 맵 가운데 이 번호나 행인 번호(32~39)가 빠진 것이 있다. 문짝 소품 `castle_g_gate_house_door_b`는 열린 모양, `_a`는 닫힌 모양이다.

- (2026-12-15, [psos7 실게임 검증](../docs/rtc/RTC_05_INGAME.md)) `p23` 불러오기 성공. 일곱 십자가 성채 안뜰에 진입할 때 `Ground paint is smaller than terrain for site castle_26_exterior` 경고가 남았다. 시작 지점에서 눈에 띄는 파손은 없었다. 부대 편성에서 쪽을 넘긴 직후 이전 쪽 병종이 남던 현상은 [후속 수정](../docs/rtc/RTC_07_HUD.md)으로 해결했다.

- (2026-12-17, Complete a3) p23의 야영지 모드 기능은 일반 창 1024×788과 최대화 1920×1009 모두 9줄이 먼저 보인다. 요새 설정은 7번째, 아래로 스크롤하면 현황과 깃발이 10번째, 복귀가 11번째다. [K11~13](<../docs/order_banners/camp/Warband 야영지 기사단 테스트 정리 (현황·깃발·요새 설정).md>)
- (2026-12-17, Complete b1·b180) F10 최대 높이는 지상고 150 m다. p23 야전에서 9개 번호 깃발을 확인했다. 월드맵과 F10의 기본 줌아웃 방향은 각각 휠 아래와 위다. 사바도르 성 공성 진입 뒤 F10 자동 입력은 전환을 확인하지 못했다. [표식](<../docs/rtc/markers/Warband F10 전장 표식 테스트 정리 (병사 색원·부대 깃발).md>) · [휠 줌](<../docs/rtc/zoom/Warband F10 휠 줌 테스트 정리 (카메라·부드러운 전환).md>)
- (2026-12-17, Complete 기사단 깃발 r1b) WSE2 1.1.5.8에서 기사단 선택판 배경과 깃발을 겹쳐 그리면 일부 그림이 선택 상태에 따라 사라졌다. 배경 메시에서 그림 자리를 비운 뒤 창과 최대화에서 두 쪽 19종이 모두 보였다. 당시 p23의 모드 기능 메뉴는 아래로 스크롤하면 10번째 복귀 항목이 보인다. [게임 검증](<../docs/order_banners/Warband 기사단 깃발 테스트 정리 (자격·표시·복구).md>)

## 6. 관련 정리 문서

- `reports/Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md` — Nov 20, 2026
- `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md` — Nov 20, 2026 (현재 구성: `Modules\Prophesy of Pendor Complete` 단일 모듈, `tools/build_complete.ps1`로 재생성)
- `reports/Mount & Blade Warband PoP Reports 메뉴 넘침 정리 (치트 모드·Resume travelling).md` — Nov 20, 2026
- `reports/Mount & Blade Warband PoP 한글화 정리 (자료 조사·번역 범위·작업 계획).md` — Nov 20, 2026 (초기 조사. 실제 한글화는 아래 pandol 문서로 대체됨)
- `reports/Mount & Blade Warband PoP pandol 한글화·아이템 이관 정리 (반영·누락·스킬 계획).md` — Nov 23, 2026 (pandol 한국어 재사용, 아이템 1,170개·효과·설명·획득 경로 이관, 재빌드 오버레이)
- `reports/Mount & Blade Warband PoP PCTF 사전 조사 정리 (엔진 제약·승급 구조·설계 수정점).md` — Nov 23, 2026 (커스텀 병종 시스템 사전 조사. 승급 대상·병종 플래그를 쓰는 연산은 Native 헤더와 WSE2 SDK에 없음, 승급 대상은 병종당 최대 2개)
- `reports/Mount & Blade Warband PoP PCTF MVP 정리 (트리 편집·전용 승급·모집·능력치·장비).md` — Nov 24, 2026 (PCTF MVP 게임 내 검증. 승급 대상 쓰기 연산이 없어 안내 병종 + `game_get_upgrade_cost` 차단 + 전용 승급 화면으로 구현, 게임 버튼에 `overlay_set_size` 금지, 게임 창 클릭은 누름·뗌 분리 필요, 세이브 폴더는 외부 프로그램 쓰기 거부)
- `reports/Mount & Blade Warband PoP PCTF Phase 0 Audit 정리 (병종 ID·슬롯·승급·메뉴).md` — Nov 23, 2026 (Complete 기준 병종 ID·슬롯·승급·메뉴 Audit. Complete는 WSE2 전용 연산을 쓰지 않음, 재현 도구 `tools/pctf/phase0_audit.py`)
- `reports/Mount & Blade Warband PoP pandol 고유 기능 추가 계획 정리 (기능 비교·이관 순서).md` — Nov 24, 2026 (pandol 전용 기능 62개 분류, 24개 이식·설치(기본 꺼짐, 설정 화면). C·P는 병종 슬롯 16개와 부대 슬롯 2개를 서로 다른 뜻으로 사용, 엔진 콜백 `game_get_party_speed_multiplier`는 Complete에 없었음)
- `reports/Mount & Blade Warband PoP PCTF 불사조 군단 트리 정리 (설계서 호환성·장비·능력치).md` — Nov 27, 2026 (설계서 → 공용 파일 `불사조 군단` 35병종, `tools/pctf/tree_cfg.py` 명세 컴파일·검사, 게임 안 불러오기 검증)
- `reports/Mount & Blade Warband PoP PCTF 불사조 군단 12트리 정리 (설계서 호환성·장비 등급·모집비).md` — Nov 27, 2026 (12개 독립 트리 84병종, 공용 파일 자리 4, PoP 모집 공식 `((레벨+5)^2+40)/5`·말 탄 병종 2배)
- `reports/Mount & Blade Warband PoP PCTF Phase 1 Core 정리 (Pool·저장·검증).md` — PCTF Pool·저장·검증 구현 기록
- `reports/Mount & Blade Warband PoP pandol 미이식 기능 정리 (가능·불가 판정·적용 계획).md` — pandol 기능 가운데 옮기지 않은 것의 판정(기절 후 병사 조종 보류 포함)
- `reports/Mount & Blade Warband PoP 아이템 접두사 정리 (상태·강화·가격 배율).md`와 `... 상점 강화 단계 누락 장비 목록.csv` — 접두사 표와 상점 강화 누락 목록
- `reports/Mount & Blade Warband PoP 병사 AI 개선 정리 (화기·공성·사기·근접 AI).md` — Dec 07, 2026 (AI 모드·OSP 20여 개 비교, 반영 후보 8개와 사용자 결정. 시작·진행·완결은 `docs/sai/`)
- `reports/Mount & Blade Warband PoP 공성전 맵 교체 정리 (도시·성·호환성).md` — Dec 14, 2026 (맵 묶음 9종 비교, 도시 12곳·성 17곳 1차 후보. 배정표와 근거는 `docs/psos/`)
- `reports/Mount & Blade Warband 조작과 기능 정리 (WSE2·PoP Complete·싱글 치트).md` — 2026-12-15. 지도 콘솔, 전투 조작, F10 하단 명령과 시험 후 해제 절차.
- `reports/archive/INSTALL_LOG.md` — 이전 빌드 기록(해당 모듈들은 삭제됨, 참고용)
- `HANDOFF.md` — 인계 문서(현재 상태·다시 만들기와 설치·시험·세이브와 백업·결정·남은 일). 2026-12-03까지의 단계별 기록은 `docs/archive/HANDOFF_2026-12-03.md`
- `docs/FEATURES.md` — 자체 모드 9개의 기능 정의, `docs/final/COMPLETION.md` — 2026-12-05 최종 검수 완료 보고

## 중립 세력과 왕국 구간 (실측 2026-12-01)

- 원본의 168시간 단순 트리거(17번)는 플레이어와 중립 세력 7개의 관계에 상한을 건다(이단 -15, 뱀 교단 -5, 자투 2, 나머지 10). `party_get_battle_opponent`·포위 칸(거점 슬롯 54)에서 0은 플레이어 부대이고 없음은 음수다. 중립 영웅의 포로 칸(병종 슬롯 8) 처음 값은 0이다.
- 왕국 순회·판정은 세력 14·15~20, 외교 배열은 세력 슬롯 120·130·140 + (세력-14). 그 밖의 세력을 왕국처럼 쓰려면 구간과 배열 자리를 함께 넓혀야 한다(`tools/wbmerge/dfes_ranges.py`).
- 원본 세력 AI는 공성 때 공격측을 3/4, 수비를 성 1.3배·도시 1.5배로 보고 성격에 따라 140%·185%를 요구한다(실제 전력 약 2.4~3.7배). 원수 성격은 병종 슬롯 52(1~3 공격적, 4~7 신중). 포위군은 그 비율이 175보다 작으면 물러날 수 있고 250 근처부터 돌격한다(단순 트리거 42번).
- 영주 부대는 `party_get_ideal_size`의 1.5배를 넘으면 `hire_men_to_kingdom_hero_party`가 줄인다(큰 영웅 부대를 영주로 만들면 줄어든다).
- 숫자 상자 오버레이는 높이 약 25, 화살표까지 27이라 줄 간격이 27보다 좁으면 겹친다(2026-12-01 실측).
- 중립 영웅은 병종 300~318. 처형·은퇴는 파티 틀 슬롯 6 = 1로 남고, 아이그림(350)·여예언자(327)는 영웅이 아니라 이 표시가 없다.
- 왕국 밖 세력의 공성은 단순 트리거 126이 만들고 이기면 약탈로 끝난다.
- 모듈 txt를 글로 푸는 도구: `tools/wbmerge/decompile.py`.
- 원본 외교: 휴전 칸은 세력 슬롯 120 + (상대 - 14)이고 매일 1씩 준다. `randomly_start_war_peace_new`의 전쟁 분기는 이 칸이 0 이하일 때만 돈다. Diplomacy 4.3은 이 칸 하나를 1~20 불가침, 21~40 무역, 41~60 방위, 61~80 동맹으로 나눠 쓴다(2026-12-06 역컴파일로 확인, `docs/dpl/README.md` 3절). 외교 단계(20단계)는 DFES 세력 칸을 + 2400 자리에 둔다.
- 바클레이 첫 영웅(루피오)의 부대 틀만 세력이 `fac_outlaws`다(`dfes_state.TEMPLATE_FAC`). 그 틀을 복사해 새 부대 틀을 만들면 세력을 고쳐야 한다(2026-12-06).
