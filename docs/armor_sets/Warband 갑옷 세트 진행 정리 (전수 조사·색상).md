# Warband 갑옷 세트 진행 정리 (전수 조사·색상)

Dec 18, 2026 · @claude, Codex

**B안 두 품목을 실사용 모듈에 설치하고 구매·착용을 확인했다.** 설치 전 2835개 레코드에서 불사조 몸통 7개·투구 16개를 찾았다. 실사용 원본의 불사조 전용 손·발은 각 0개이며 기사와 종자에게는 기존 공용 장비가 배정되어 있다.

> 불사조 b3까지의 당시 기록이다. 현재 설치본의 적용·복구 기준은 [기사단 19세트와 PCTF 공용 20개](README.md)다. 초기 비교 화면과 그림은 로컬에만 보관한다.

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 빌드 | [Warband 1.174](https://store.steampowered.com/app/48700/) · Steam · [Prophesy of Pendor 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) Complete v19 → a3 → c1 → B4 → [F10 지면 safe](<../rtc/surface/Warband F10 실사용 설치 정리 (지면·검증·복구).md>) |
| 로더·프레임워크 | [WSE2 1.1.5.8 x64](https://github.com/Ruslan-700/WSE2-Releases/releases/tag/v1.1.5.8) · 릴리스 페이지 12월 10일 · 셰이더 품질 2 |
| 필요 런타임 | 현재 설치 환경 유지. 조사에는 [Python 3.14.3](https://www.python.org/downloads/release/python-3143/)과 [저장소 도구](../../tools/wbmerge/README.md) 사용 |
| 호환 모드 수 | 외부 추가 0개. 자체 장비 2개를 실사용 모듈에 적용했다. p23 무저장 검증 통과 |
| 기준일 | 2026-12-18 · 한국어 오프라인 싱글 전용 · 승인 문서 1판 · B안 b3 · G4 실사용 설치 유지 |

버전은 설치본 기준이다. 직접 분류한 개인용 검토안으로 다운로드 집계 대상이 없다.

| 모드 | 버전 | 다운로드 | 내용 |
| --- | --- | --- | --- |
| [Complete 방어구 보완안](sets.csv) | 2026-12-18 B안 | 해당 없음 | [계획](<Warband 갑옷 세트 작업 계획 정리 (장갑·그리브).md>) · [진행](<Warband 갑옷 세트 진행 정리 (전수 조사·색상).md>) · [테스트](<Warband 갑옷 세트 테스트 정리 (장착·호환성).md>) |

## 진행 기록과 승인

| 단계 | 허용 작업과 근거 | 상태 | 증거 또는 남은 조건 |
| --- | --- | --- | --- |
| G0 조사 | 문서 대조, 설치본 읽기, 세트·색상·동급 장비 비교, 시안과 검토 문서 | 완료 | [조합 55행](sets.csv) · [색상 25행](phoenix-colors.csv) · A (`preview/A-steel.png`) / B (`preview/B-oxblood.png`) / C (`preview/C-bronze.png`) |
| G1 결정 | 세 문서 1판과 부속 표, 시안 하나, 제작 범위 확인 | 승인 | 2026-12-18 사용자 답변 ‘승인’. B안 암적색, 1번 불사조 기사 장갑·그리브 두 품목에 한해 격리 제작·검증. 실사용 적용과 저장 제외 |
| G2 제작 | G1에 기록된 품목만 생성기·자동 시험·격리 출력으로 작성 | 완료 | b3의 2835·2836. 변경 6개와 신규 3개의 해시는 아래 모드 구성 참조 |
| G3 검증 | 격리본에서 시험표 순서대로 수행 | 부분 확인 | b3의 T01~07 통과. T08~14에서 저장·전체 시착 등 미확인 항목이 남음 |
| G4 적용 | 결과 검토와 실사용 설치 승인 뒤 새 백업 및 승인 파일만 적용 | 승인 · 검증 통과 · 설치 유지 | 2026-12-18 사용자 선택 ‘실사용 모듈에 적용하고 검증 성공 시 유지’. G3 부분 확인 7개를 명시한 상태에서 B안 b3만 승인. p23 저장 제외 |

매 단계에서 문서판, 시안, 빌드 경로, 수정 파일, 이전·이후 해시, 시험 ID와 남은 문제를 같은 행에 연결한다. 승인 문서에서 빠진 작업은 변경 근거와 재승인을 먼저 기록한다.

## 원본과 범위

- 시안 비교 페이지 (`compare.html`)에서 1440·960·390·320픽셀 너비마다 세 안을 전환했다. 12회 모두 해당 그림과 설명이 함께 표시되고 가로 넘침이 없었다. 페이지는 로컬 검토용이다.

- `develop` 기준 `4045533`에서 문서 브랜치 `docs/armor-set-review`를 만들었다. [인계](../../HANDOFF.md)의 현재 설치·재빌드·시험·복구 지침, [작업 절차](../task-workflow.md), [게임별 기록](../../games/mount-blade-warband.md), UI·상점·장비·빌드 관련 문서와 생성기를 대조했다.
- [트러블슈팅](../TROUBLESHOOTING.md)은 1~105, 106~200, 201~295, 296~387, 388~470, 471~568, 569~651, 652~725행을 연속으로 전부 읽었다. 제목·표·미해결·재발 방지·출처 포함 SHA-256은 `f5a30f246322de2be6bfc2686e42e8019b6dcac78d8149da5cc1fc763be2bd2c`이다.
- 설치 폴더 `Modules/Prophesy of Pendor Complete`의 WSE2 실행 환경은 게임 루트 실행 파일 버전 1.1.5.8과 일치한다. safe 명세 SHA-256 `f7ebcf57eabc3976fdc7ec53a6bd596ecabccfb4b053c8da4e48c7bf7212b0cb`를 확인했고 등록 파일 8개 모두 일치했다. 과거 a3·r1b의 설치 설명과 UIS 2775개 기록은 당시 상태다. 현재 기준은 safe 및 직접 계산한 2770개다.
- G0 조사 시점에는 변경을 생략했다. 모드 조사 유형 B의 0·1·2·3·7·8단계를 적용했다. 승인 후 4~6단계는 격리본에 한해 수행했다. 기존 설치본의 데이터와 그 판에서 나온 자체 분류를 구분한다.

| 설치본 1차 자료 | SHA-256 |
| --- | --- |
| `item_kinds1.txt` | `6bfe7805c3caf5f7d9dca3e6c857abb2de78615368a918df04fd011000031ef7` |
| `languages/{ko,en}/item_kinds.csv` 각각 | `a1f7da89e66bb21c7dde3106979ad4c72f3eee4929df3a6799ddcd690a06b40d` |
| `troops.txt` | `6e0f2c7c5bdd22c1fcdf14f8251c0fc0c9a8699496dc8429b0f9cafe6ff6e9eb` |
| `scripts.txt` | `9588f0d30d881cfdf0e28e5cbbc9413274dcadbbb31df950aa5b2e9dcbff4d7d` |
| `presentations.txt` | `45b6a3996f33e3fe1a772503515597ace04581f7d8473fc582b32374efe3a294` |
| `module.ini` | `883ca93ae645fc022a394d7d22816551ec2f3d079739859f1c7b6a0a59b15c48` |

## 세트를 찾은 방법

1. `itemsfile version 3` 헤더와 `itm_` 행을 대조했다. 번호는 0부터 센다. 네 번째 토큰의 메시 수만큼 이름·옵션 쌍을 건너뛰고 플래그 하위 8비트로 분류했다. 머리 12번 599개, 몸통 13번 817개, 발 14번 120개, 손 15번 79개다. 내부품과 악기 144·145도 있어 이 수가 판매 수와 같지는 않다.
2. ID·원문·한글 키와 단어를 전체 검색하고 기사단 병종의 `troops.txt` 소지품을 교차 확인했다. `itm_helmet_knight_helm_black`은 중복되므로 번호를 유지했다. `phoenix`·`pheonix`·불사조·피닉스를 대소문자 무시로 찾고 메시만 유사한 903·904·2633 불멸자 투구는 뺐다.
3. [비교표](sets.csv)는 대표 몸통과 머리 55조합을 직접 골라 각 행에 손·발 비교품과 가칭을 붙인 자료다. **전체 항목을 검색했지만 게임에 공식 세트 연결표가 없어 모든 조합을 확정할 수 없다.** 공통 색 이름·국가명·소재만 같은 경우를 자동으로 묶지 않았다. 손·발 비교 열은 기존품 수치이며 병종 배정이 확인된 경우만 명시한다.
4. 교차 점검에서 그림자 늑대 704·785, 흑단 724·780, 황금 근위대 2135·2134, 키메라 1848·1849, 셀베리아 2524·2525는 양쪽이 있어 제외했다. 백조의 경우 장갑 2170의 ID는 `swanhandL`인데 한글 표기가 레이븐스턴이므로 중복 제작을 보류했다.

| 불사조 묶음 | 설치 번호 | 근거 |
| --- | --- | --- |
| 가죽·사슬 | 669 + 1090 | `trp_phoenix_squire`의 710·775. 손 몸통 7, 발 다리 37 |
| 중장 판금 | 670 + 1091·1092 | `trp_phoenix_knight`의 725·776. 손 몸통 9, 발 다리 38 |
| 망토·단장 | 2586, 2587·2588, 2589·2590 | 2587과 2589의 표시명이 같고 주 재질이 다름. 2591은 재에서 부활한 바르부테 |
| 샬레르 | 1932~1943 | 장식과 개방 여부 네 묶음에 각각 목보호대·일반·간이 3종. 몸통 1개당 12쌍을 만들 근거는 없음 |

## 텍스트와 색상 실측

`item_kinds1.txt`의 670은 `itm_phoenix_plate` → `ashen_phoe_armor1`, 플래그 16781325, 값 12016, 방어 1/60/18, 힘 21이다. 1092는 `itm_phoenix_helmet_a` → `ashen_phoe_helmet_2_a`, 플래그 65548, 값 2307, 방어 55/2/0, 힘 12다. 이 숫자들에 표면 RGB가 직접 들어 있지 않다.

| 번호 | BRF 재질 → 기본색 DDS 이름 | 대표색 일부 |
| --- | --- | --- |
| 670·2586 | phoenix_armour → ashen_phoenix_armour | `#33130E` 261/1562, `#471711` 142/1562, `#4D4E4D` 282/1562 |
| 1092 | pa_pop_weapon_14 → pa_pop_weapon_14 | `#341211` 174/474, `#5C5B58` 22/474, `#421616` 14/474 |
| 2587·2588 / 2589·2590 | phoenix_armoura / phoenix_armourb → ashen_phoenix_armoura / ashen_phoenix_armourb | `#30120D` 공통. 어두운 색 구간은 각각 `#0D0605` 319개, `#0E0909` 442개 |
| 725 / 776 | pa_pop_gauntlets_01_1 / narf_steel_greaves_5 → pa_pop_gauntlets_01_ir / narf_steel_greaves_5 | `#52514D` 25/138, `#4D4E4D` 164/544 |

- `module.ini` 자원 경로 207개에서 첫 메시의 재질과 기본색 맵을 연결했다. 670과 1092에 쓰인 셰이더는 `specular_shader_noskin_bump_high`다. 재질 실수 4개는 두 경우 모두 20/8/8/8이고 776은 16/9/9/9다. 이 값을 색상 코드로 간주하지 않는다.
- BRF에서 정점·면 수와 블록 끝을 일치시켜 주 메시 삼각형별 UV 세 꼭짓점의 평균을 냈다. 처음에는 V를 그대로 써서 상하가 뒤집혔다. [저장소의 좌표 변환](../../tools/wbmerge/ui_icons.py)과 손가락·발끝의 실측 위치를 대조해 U와 1−V의 소수 부분에 DDS 너비·높이를 곱해 내림한 좌표로 정정했다. 55행과 25행 전부 다시 계산했다. 채널별 32단위로 묶어 빈도순으로 각 묶음의 평균을 반올림했다. [색상표](phoenix-colors.csv)는 상위 6개, 조합표는 4개다. 수는 삼각형 표본 수다.
- 이 방법은 공유 텍스처의 다른 장비 영역을 줄인다. 삼각형 크기, 보조 메시·망토, 꼭짓점 색, 조명과 반사 차이가 남는다. 실착 전에는 표면 점유율이나 최종 화면색을 확정하지 않는다. 시안 그림 픽셀은 측정에 쓰지 않았다.

## 설치 시 참고

설치본의 두 파일에서 경계값을 담은 **10개 레코드 11곳**을 확인했다. 각 행의 이름과 연산을 기준으로 처리한다. 입력이나 횟수가 달라지면 중지한다.

| 기능 | 현재 레코드 | 1쌍 추가 시 확인할 동작 |
| --- | --- | --- |
| 공방 | `pctf_validate`, `pctf_eq_fill`, `pctf_q_count`, `prsnt_pctf_equip` | 2834 → 2837. 검증값은 아이템 번호+1이라 주머니의 인코딩 값 2835를 별도 거부한다. 세 순회에서도 2834 제외 |
| 전체 상점 | `uis_count`, `prsnt_uis_main` | 두 순회 모두 끝 2834 → 2837. 2834를 건너뛰고 검색·쪽 수·결제 대상 일치 |
| 요새 | `prepare_dummy_and_wardrobe_for_upgrade` | 끝 2835 → 2837. 실제 가격 분할과 90개 초과 여부 확인 |
| 요새 내보내기·가져오기 | `oso_ei_head`, `oso_ei_export`, `oso_ei_import` 2곳 | 개수 지문과 허용 범위 2835 → 2837. 구판 인식과 역방향 거부 확인 |

## 사전 준비

2026-12-18 · G1 승인 범위는 B안 1쌍이다. `develop`의 기준 커밋에서 `feat/phoenix-armor-b`로 분리했다. 오프라인 시험은 기존 [Python 3.14.3](https://www.python.org/downloads/release/python-3143/), [Node.js 24.22.1](https://nodejs.org/dist/v24.22.1/), [Pillow 12.1.1](https://pypi.org/project/pillow/12.1.1/)과 저장소의 BRF·연산 해석기를 사용했다. 외부 모드를 받거나 배포하지 않았다.

- 시험용 백업 `backup/armor_trial_2026-12-18/`에 모듈 5,940개, 실사용 프로필·공용 사전 등 사용자 파일 83개와 실행 로그 2개를 보존했다. `module.csv`·`profile.csv`가 SHA-256 목록이다. 기존 시험 전용 프로필의 p23 사본과 설정 2개는 `trial-profile/`에 따로 보관했다.
- 아래 상대 경로의 기준은 `build/armor_sets/`다. `trial/runtime/`는 기존 격리 실행 환경을 복제한 경로다. 실사용과 실행 파일을 대조하고 별도 `trial/profile/rgl_config.ini`를 사용했다. 보호 폴더에서 새 프로필을 만들 수 없어 기존 시험 전용 이름 `RTC_Surface_B1`을 사용했다. 이 이름은 이번 장비 제작 차수를 뜻하지 않는다.

## 설치 순서

1. [생성기](../../tools/wbmerge/phoenix_armor.py)가 백업 전체를 고정 명세와 비교한다. 기존 2835개를 유지하고 두 레코드를 덧붙인다. [재색상 도구](../../tools/wbmerge/phoenix_material.cjs)가 기존 256×256 BC1 두 장에서 지정 영역을 계산한다. 새 BRF의 좌우·거리별 메시 15개는 원본과 뼈대·형상이 같다.
2. 초기 b1을 격리 모듈에 조립했다. 수정한 b3와 repeat3의 9개 파일을 대조했다. b1과 비교해 달라진 DDS 두 개만 게임 종료 중 격리본에서 교체했다. 시작 전과 종료 후 각각 5,943개 전체를 대조했다. b2는 게임에 넣지 않았다.
3. 활성 경로는 `trial/runtime/Modules/RTC_Surface_B1/`이며 WSE2에 `--module RTC_Surface_B1 --config-path`와 격리 설정 절대 경로, `--no-intro`를 전달했다. 한국어·품질 2에서 p23 사본으로만 실행했다. 14시 21분 저장 없이 정상 종료했다.
4. 저장소 루트에서 아래 순서로 재생성할 수 있다. 예시의 `candidate`·`check`·`isolated`는 존재하지 않는 새 경로만 허용한다. 게임 설치 명령은 포함하지 않는다.

```powershell
$src = 'backup/armor_trial_2026-12-18/module'
$out = 'build/armor_sets'
py -I -B -X utf8 tools/wbmerge/phoenix_armor.py $src "$out/candidate" --assemble "$out/isolated"
py -I -B -X utf8 tools/wbmerge/phoenix_armor.py $src "$out/check"
py -I -B -X utf8 tools/wbmerge/test_phoenix_armor.py $src "$out/isolated" "$out/candidate" "$out/check"
```

## 모드 구성

기존 B4 → 지면 safe → 불사조 B 순서다. 기존 자원을 모두 로드한 다음 `module.ini` 끝의 한 줄로 `mbb_phoenix_b`를 읽는다. 최종 차이 목록은 `b3/changes.csv`이며 SHA-256은 `892d63726ef0bf7d1b97de6bd900c38bceb162bca11c719484660c5d4b315f10`이다. 아래는 변경 후 해시의 앞 12자리다.

| 변화 | 파일 | 식별값 |
| --- | --- | --- |
| 수정 | `item_kinds1.txt` | `ed294619981a` |
| 수정 | `languages/ko/item_kinds.csv`, `languages/en/item_kinds.csv` | 각각 `0d8c3a0fe600` |
| 수정 | `module.ini` | `934704f95c8c` |
| 수정 | `presentations.txt`, `scripts.txt` | `f6dac750af79`, `c0985ea275c1` |
| 추가 | `Resource/mbb_phoenix_b.brf` | `6133959550e2` |
| 추가 | `Textures/mbb_phoenix_gauntlets.dds`, `Textures/mbb_phoenix_greaves.dds` | `2d838fd98b04`, `bda1954e5345` |

## 검증

[전용 검사](../../tools/wbmerge/test_phoenix_armor.py)와 [시험별 결과](<Warband 갑옷 세트 테스트 정리 (장착·호환성).md>)를 함께 확인한다. 신규품은 전체 아이템 상점에서 각각 1개씩 늘었고, 기존 불사조 기사에게 지급된 공용품은 유지됐다. 격리 단계에서는 실사용 저장과 설치를 제외했다. 이후 G4의 실사용 검증은 아래에 기록했다.

## 자주 나오는 문제

| 증상 | 원인과 해결 |
| --- | --- |
| 시안 근거 색과 장비 표면이 어긋남 | DDS 세로축을 1−V로 정정하고 대표색 전부를 다시 측정했다. B안 목표와 허용차는 유지했다. |
| b1에서 정강이 앞쪽이 은색으로 남음 | 뒷면에 배색이 들어갔다. 앞쪽 정점의 UV를 따라 무릎에서 발목으로 중심을 이동했다. b3 상점·착용 화면을 재확인했다. |
| b2에서 투명 블록 경고로 생성 중지 | 아주 작은 밉의 미사용 인덱스가 감지됐다. 2×2·1×1 원본 블록을 보존하고 나머지 밉의 도색 영역에서는 알파 검사를 유지했다. |
| 시험용 프로필 생성 실패 | 쓰기 제한은 유지했다. 실사용 폴더와 구분된 기존 전용 프로필의 사본과 설정을 먼저 백업하고 시험 후 재대조했다. |

## 복구 방법

시험용 `restore-check/`에서 새 파일 3개를 분리 보관하고 6개를 이번 백업에서 되돌렸다. 손대지 않은 파일 해시와 합쳐 5,940개 및 safe 8개와 일치했다. 이 연습은 별도 폴더에서 수행했다. 실행했던 격리 모듈에는 b3를 유지한다. 이 연습은 G4 실사용 적용 전의 기록이다. 업데이트로 원본이 바뀌면 이번 생성기를 그대로 적용하지 않는다.

## 실사용 검증 기록

2026-12-18 · G4 사전 점검. 기존 실사용 모듈 5,940개와 사용자 파일 83개가 격리 시험 기준과 일치했다. 실사용 설정은 창 모드와 셰이더 품질 2다. 새 백업 `backup/armor_live_2026-12-18/`에 모듈과 프로필을 복사하고 SHA-256을 대조했다. 로그 2개, 실행 환경 파일 34개 해시, 변경 명세와 신규 경로 3개, 로드 순서를 보관했다. p23 원본과 공용 파일은 복구 대상 변경이 생긴 경우에만 별도로 대조한다. 클라우드 동기화나 게임 업데이트로 차이가 생기면 자동 덮어쓰기를 중단한다.

### 적용과 판정

1. 게임 종료 중 `Modules/Prophesy of Pendor Complete`에 위 구성표의 9개 파일만 적용했다. 교체할 6개는 백업과 현재 파일이 명세의 변경 전 해시와 같고 신규 3개는 기존에 없음을 확인했다. 각 파일을 복사한 직후 변경 후 해시를 대조했다. 전체 모듈의 예상 목록은 이번 백업 `module.csv`에 `changes.csv`의 after 열을 덮어쓴 5,943개다.
2. 실사용 경로에서 전용·통합·요새 후속 검사를 통과했다. WSE2 x64로 Complete를 열고 p23에서 구매·착용 후 저장 없이 종료했다. [실사용 결과](<Warband 갑옷 세트 테스트 정리 (장착·호환성).md#실사용-검증>)와 같이 신규 경고와 오류가 없고 사용자 파일을 모두 보존해 설치를 유지한다. 새 품목은 야영지 → 장비와 물자 → 전체 아이템 상점 → 손과 발 6/6쪽 마지막 두 칸이다. 시험 구매는 남아 있지 않다.
3. 설치 전 모듈을 다시 만들 때는 `backup/armor_live_2026-12-18/module`이 기준이다. 현재 설치본은 장비가 이미 들어 있어 생성기에 다시 넣지 않는다. 새 빌드는 B4 → 지면 safe → 장비 b3 순서로 적용하고 매번 기준 해시를 확인한다.

### 실사용 복구 순서

게임·런처 종료 후 `backup/armor_live_2026-12-18/changes.csv`의 전체 해시와 모듈의 9개 after 해시를 먼저 대조한다. 일치할 때만 백업의 `module/`에서 기존 6개를 상대 경로 그대로 복원하고 `absent.txt`에 있는 신규 BRF 1개와 DDS 2개만 별도 폴더로 분리한다. 모듈 전체를 `module.csv` 5,940개 및 지면 safe 8개와 대조한다. 장비만 되돌리는 경우 여기서 끝낸다. 추가 장비가 기록된 세이브는 구판으로 열지 않는다. 변경 전 p23으로 로드를 확인한다. 게임 업데이트 및 OneDrive 동기화와 충돌하면 수동 대조 전까지 덮어쓰지 않는다.

## 출처

- [Warband – Steam](https://store.steampowered.com/app/48700/) · [WSE2 1.1.5.8](https://github.com/Ruslan-700/WSE2-Releases/releases/tag/v1.1.5.8) · [PoP 3.9.5 – Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)
- [게임별 기준](../../games/mount-blade-warband.md) · [인계](../../HANDOFF.md) · [작업 절차](../task-workflow.md) · [트러블슈팅](../TROUBLESHOOTING.md)
- [설치본 비교표](sets.csv) · [불사조 색상 표본](phoenix-colors.csv) · [아이템 상점](../uis-design.md) · [장비 편집](../../tools/pctf/pctf_scripts.py) · [요새 장비](../../tools/wbmerge/oso_orders.py)
- [BRF 재질](../../tools/wbmerge/brf.py) · [메시 경계](../../tools/wbmerge/brfmesh.py) · [Pillow 12.1.1](https://pypi.org/project/pillow/12.1.1/) · [공방 화면](../../tools/pctf/pctf_screens.py) · [요새 저장 형식](../../tools/wbmerge/oso_eximp.py) · [상점 순회](../../tools/wbmerge/uis_patch.py)
