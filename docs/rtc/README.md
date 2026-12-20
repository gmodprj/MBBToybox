# 전장 지휘(RTC) 작업 기록

2026-12-21 · 현재 설치본은 지면 safe·기사단 장비판에 전장 a3와 ui8을 차례로 적용했다. AAFS는 격리 야전에서만 시험했다. [실사용 설치와 복구](<surface/Warband F10 실사용 설치 정리 (지면·검증·복구).md>) · [인계 문서](../../HANDOFF.md).

| 찾는 내용 | 문서 | 확인 범위 |
| --- | --- | --- |
| 지점 곡사 AAFS | [실증과 남은 시험](<../aafs/Warband 궁병 곡사 실증 정리 (P3·야전).md>) · [진행](<../aafs/Warband 궁병 곡사 진행 정리 (AAFS·전장 지휘).md>) | P3 보류·실사용 미설치 |
| 같은 병종 분할 ui8 | [진행과 복구](<intra/Warband 전장 진행 정리 (같은 병종 분할·안개).md>) | 설치 완료, 짙은 안개 미재현 |
| 전장 a3 | [진행과 복구](<battle-review/Warband 전장 진행 정리 (기사단 표식·지형 버튼·대형 양끝).md>) | 본대 머리표·지형 버튼·정지 후 재편성 적용 |
| 지면 3번 B안 · 버튼 A안 | [실사용 설치와 복구](<surface/Warband F10 실사용 설치 정리 (지면·검증·복구).md>) · [작업 계획](<surface/Warband F10 지형 연속 표시 작업 계획 정리 (삼각형·셰이더).md>) · [진행](<surface/Warband F10 지형 연속 표시 진행 정리 (삼각형·셰이더).md>) · [테스트](<surface/Warband F10 지형 연속 표시 테스트 정리 (삼각형·셰이더).md>) | 등고선·높이색 전환, 호환 효과, p23 확인과 잔여 항목 |
| 전장 지휘·야영지 B4 | [작업 계획](<terrain/Warband 전장 지휘와 야영지 작업 계획 정리 (지형·표식·설정·메뉴).md>) · [진행](<terrain/Warband 전장 지휘와 야영지 진행 정리 (지형·표식·설정·메뉴).md>) · [테스트](<terrain/Warband 전장 지휘와 야영지 테스트 정리 (지형·표식·설정·메뉴).md>) | 설정 6쪽, 색원 시작 높이, 야영지 재분류. 지면 표시는 이후 safe로 교체했다. |
| 안정화 C안 | [작업 계획](<stability/Warband F10 작업 계획 정리 (색원·방향·배치 유지).md>) · [진행](<stability/Warband F10 진행 정리 (색원·방향·배치 유지).md>) · [테스트](<stability/Warband F10 테스트 정리 (색원·방향·배치 유지).md>) | WASD 이동 중 색원 유지, 끌기 윤곽, 전투 전 배치 유지 |
| F10 병사 색원과 1~9번 깃발 · B안 | [작업 계획](<markers/Warband F10 전장 표식 작업 계획 정리 (병사 색원·부대 깃발).md>) · [진행](<markers/Warband F10 전장 표식 진행 정리 (병사 색원·부대 깃발).md>) · [테스트](<markers/Warband F10 전장 표식 테스트 정리 (병사 색원·부대 깃발).md>) | 지상고 150 m의 색원과 야전의 9개 깃발을 확인했다. |
| F10 휠 줌 · B안 | [작업 계획](<zoom/Warband F10 휠 줌 작업 계획 정리 (카메라·부드러운 전환).md>) · [진행](<zoom/Warband F10 휠 줌 진행 정리 (카메라·부드러운 전환).md>) · [테스트](<zoom/Warband F10 휠 줌 테스트 정리 (카메라·부드러운 전환).md>) | 180 ms 감속 전환. 야전과 월드맵의 중간 위치 확인. 공성 F10과 성능은 미확인이다. |
| orders2 당시 조작과 복구 | [하단 명령과 휠](RTC_08_ORDERS.md) · [부대 카드와 병종 선택](RTC_07_HUD.md) | 야전 배치와 명령, 공성 중 선택 인원 갱신과 휠 입력 |
| 수정 전 결함 | [12월 14일 변경 검토](RTC_04_UI_UX_REVIEW.md) · [해석기 재현](RTC_04_REPRO.md) · [실게임 재현](RTC_05_INGAME.md) | `psos7`과 그 이전의 동작 |
| 설계 이력 | [카드 시안](RTC_06_HUD.html) · [명령 시안](RTC_08_ORDERS.html) | 브라우저용 시안이다. 실제 조작과 배치는 위의 설치본 문서를 따른다. |
| 구현 배경 | [기본 구현과 시험](RTC_02_IMPLEMENTATION.md) · [편성 설계](RTC_03_UNITS_PLAN.md) | 19단계 생성기, 저장 편성, 병종별 명령 |

## 최초 이식 계획과 진행 이력

Dec 05, 2026 · @claude

Bannerlord 모드 RTS Camera와 RTS Camera Command System(v5.5.5)의 기능을 코드·동봉 문서로 확인하고, 이 저장소의 Warband 모듈 `Prophesy of Pendor Complete`에 새 자체 모드 **전장 지휘(RTC, RTS-style Command)**로 넣는 계획이다. 기능 40개를 Warband·WSE2 연산으로 옮길 수 있는지 판정해 가능 20, 실측 뒤 판정 12, 불가·대체·넣지 않음 7, 해당 없음 1로 나눴고, 실측 10건(R0)부터 시작해 6묶음으로 진행한다.

> **2026-12-14 기록(설치본 `final2\t5`)**: 명령 대기열, 부대 카드, 나누기·합치기·편성대로, 저장 편성, 병종별 고르기와 명령까지 넣었다([`RTC_02_IMPLEMENTATION.md`](RTC_02_IMPLEMENTATION.md) 3-9~3-14절, 설계는 [`RTC_03_UNITS_PLAN.md`](RTC_03_UNITS_PLAN.md)).
>
> **2026-12-06(설치본 `fin30`)**: 기본 기능에 더해 대역 전용 병종(`trp_rtc_decoy`, 몸 대신 싸움), 넥서스 비교 1~4위(가운데 클릭 대형 고르기, 화면 표식, 일제 사격, 카메라 속도·가운데 끌기), 전투 전 배치 단계(2-2절, 배치 거리는 설정 화면)를 넣었다. 아래 2026-12-05 문단은 그때의 기록이다.
>
> **2026-12-05**: 사용자가 고른 기본 기능(자유 카메라, 지면 클릭 이동, 대형 고르기, 돌격·정지, 설정 화면)을 빌드 19단계 `tools/wbmerge/rtc_patch.py`로 구현했다. 결정·구현·시험·남은 확인은 [`RTC_02_IMPLEMENTATION.md`](RTC_02_IMPLEMENTATION.md)에 있다. 시간 조절은 넣지 않기로 했다. 자유 카메라 중 플레이어 몸은 살아 있으면 전장 구석 땅속에 숨긴다(처음 '멈춰 둠'에서 바꿈). 키는 WSE2 모드용 게임 키라 `설정 > 조작 설정`에서 바꾸고, 높이 기본 키는 휠과 PgUp/PgDn이다. 몸 대신 싸울 대역 병사는 실험 스위치로만 있고 방식은 사용자 결정 대기다(`RTC_02` 5절). 5-4절의 1번(빙의)은 정하지 않았다. 멀티용 `player_control_agent`는 싱글에서 듣지 않았다. 아래 R0 실측은 따로 하지 않고 구현 빌드의 게임 확인으로 대신한다. 아래 3~5절은 처음 계획 그대로 둔다.

## 1. 기준 정보

| 항목 | 내용 |
| --- | --- |
| 대상 | Warband 1.174 (Steam) + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드 `build\fin8`(2026-12-05), 기준일 2026-12-05 |
| 참고 모드 | RTS Camera v5.5.5, RTS Camera Command System v5.5.5 (Bannerlord v1.5.7용, 2026-11-23). MIT, Copyright (c) 2020 Li Zhenhuan. 설치본 `E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules\RTSCamera*` |
| 참고 소스 | [lzh-mb-mod/RTSCamera](https://github.com/lzh-mb-mod/RTSCamera) 태그 `release-v5.5.5-for-bannerlord-v1.5.7`(커밋 `bb795fb`), 공용 틀 [lzh-mb-mod/MissionLibrary](https://github.com/lzh-mb-mod/MissionLibrary)(MIT). 기준일 별 30개, 릴리스 ZIP 다운로드 186회 |
| 넥서스 | 두 모드가 한 페이지 [mods/355](https://www.nexusmods.com/mountandblade2bannerlord/mods/355)(제목 `RTS Camera (War Sails Compatible)`)에 한 압축으로 있다. 2026-12-06 기준 추천 1.1만, 고유 다운로드 32.9만, 전체 다운로드 92.3만, 조회 220.3만, 최신 v5.5.5(2026-11-23, Bannerlord v1.5.7용), 첫 등록 2020-04-09. 처음엔 자동 조회가 HTTP 403이라 못 열었고 2026-12-06 웨일의 Claude 확장으로 읽었다(2-2절) |
| 코드 사용 | 엔진이 달라(C#/Harmony ↔ Warband 모듈 txt) 코드를 옮기지 않는다. 기능과 동작 규칙만 참고해 이 저장소의 Python 생성기로 새로 쓴다. 라이선스가 MIT라 동작을 참고하는 데 제한은 없다 |
| 범위 | 싱글 플레이 전용(`CLAUDE.md` 3-1). 멀티플레이 템플릿에는 넣지 않는다 |

## 2. 참고 모드 요약

| 묶음 | RTS Camera | Command System |
| --- | --- | --- |
| 카메라 | 자유 카메라 전환(F10), WASD·가장자리·휠 이동, 높이에 비례한 속도, 지형·경계 제한, 대형 고정 시점, 명령 UI를 열면 들어 올린 카메라 | — |
| 제어 | 자유 카메라 중 플레이어 몸은 AI가 조종, 병사 따라가기·조종(E), 사망 뒤 아군으로 넘어가기, 부상 상태로 전투 지휘(캠페인 메뉴) | — |
| 시간 | 일시정지, 감속(배율 0~2), 빨리 감기(2~10), 은신처 자동 빨리 감기 | — |
| 명령 | — | 명령 대기열(Shift), 깃발·화살표·대형 틀로 경로 표시, 여러 대형 상대 위치 고정, 속도 맞추기, 가운데 클릭으로 대형 선택·특정 적 대형 집중 공격, 일제 사격(H·J·K), 수비 고수, 투척병 거리 유지, 원·사각 대형 보정 |
| UI | 모드 메뉴(L), 단축키 설정·힌트, HUD 끄기 | 병사 강조(외곽선·바닥 표시) |

설정은 `문서\Mount and Blade II Bannerlord\Configs\RTSCamera\`의 XML에 바로 저장되고 세이브는 건드리지 않는다. 세부 표는 6절 출처의 소스 경로.

### 2-1. 원판 동작 추가 조사 (2026-12-05)

사용자 요청으로 원판이 실제로 어떻게 움직이는지 저장소 문서·변경 기록·검색 결과로 더 봤다. 넥서스(HTTP 403), Steam 댓글(429), Reddit은 자동 조회로 열지 못해 커뮤니티 평은 미확인이다.

| 항목 | 원판 동작 | 이 모드에서 |
| --- | --- | --- |
| 자유 카메라 중 플레이어 몸 | 옵션 `Player Controller in Free Camera`(AI / None / Player), 기본은 AI가 조종. 숨기거나 무적으로 만들지 않는다 | Warband에는 몸을 AI에 넘기는 싱글 연산이 없어 몸을 숨긴다 |
| F10 | 자유 카메라와 함께 명령 UI가 열린다. 커서가 보이는 상태에서 오른쪽 끌기로 회전, 화면 가장자리로 이동 | 같은 방식 |
| 카메라 | 켤 때 10 m 올림, 높이는 지면 위 0.5~80 m | 10 m 올림, 1.5~150 m |
| 명령 | Command System의 Shift 대기열, 깃발·화살표, 가운데 클릭 선택 | 넣음(가운데 클릭 2026-12-06, 대기열·깃발 2026-12-13) |
| 사망 뒤 | E로 아군을 따라가거나 조종 | PoP 사망 카메라에 넘김 |
| 원판이 고친 문제 | 플레이어 캐릭터가 혼자 돌격하던 문제(e3.6.0에서 고침), F·G 키 입력 충돌 | 키 충돌은 게임 키로 피함 |

Warband용으로는 WSE2 모드 TrueRTS(F10)가 있으나 몸 처리 방식은 확인하지 못했다.

### 2-2. 넥서스 페이지 확인과 보강 후보 (2026-12-06)

넥서스 mods/355의 설명·파일·버그 탭을 사용자의 웨일(로그인 상태, Claude 확장)로 읽고, 지금 구현(설치본 `fin26`, `RTC_02_IMPLEMENTATION.md`)과 견줬다. 설명 탭은 소스에서 본 기능 목록과 대체로 같고, 아래 조작 세부는 페이지에서 새로 확인했다. 버그 탭(25쪽)은 Bannerlord 새 판에서의 충돌과 소리·슬로모션 문의가 대부분이라 이식에 쓸 내용이 없다. 파일 탭은 Bannerlord 판(1.2.12·1.3·1.4·1.5)별 압축과 옛 판 이력뿐이다.

페이지에서 새로 확인한 조작(원판, 요약):

- 카메라: Space·Z로 높이, Ctrl+↑/↓로 이동 속도 조절, Ctrl+가운데 클릭으로 속도 초기화, Ctrl+가운데 끌기로 카메라를 끌어 옮김. 명령을 내릴 때 카메라를 들어 올림(끌 수 있음). 옵션 `Switch Camera on Ordering`을 켜면 명령은 늘 자유 카메라에서.
- 따라가기: 명령 UI가 열린 자유 카메라에서 E는 고른 대형에 카메라 붙이기. `;` 뒤 병사를 누르고 E면 그 병사 따라가기, 따라가는 중 왼쪽·오른쪽 버튼으로 다음·이전 병사. 메뉴의 `Watch Another Hero`로 영웅 고르기.
- 명령: 가운데 클릭으로 아군 병사를 누르면 그 대형 고르기, 적 병사를 누르면 고른 대형이 그 적 대형에 돌격. Alt를 누르고 고르면 이동 명령을 유지한 채 대상만 정함(궁병이 자리를 지키며 그 대형을 쏨). 적 대형이 없어진 뒤 머물기·돌격은 옵션. 적 대형 표식 위에서 `적 바라보기`면 그 대형만 바라봄.
- 표시(자유 카메라에서 명령 UI를 열었을 때): 고른 아군 초록, 고른 대형이 공격 중인 적 대형 빨강, 적이 노리는 아군 대형 짙은 파랑. 명령 위치 표식을 크게, 병종 카드 아래에 이동 명령 표시. 대기열의 이동 목표는 깃발, 경로는 화살표.
- 일제 사격: H 자동(대부분 준비되면 쏨), J 수동(조준하고 기다림), K 발사.
- 사망 뒤: `When To Control Ally After Death`를 `Always`로 두면 쓰러지는 즉시 아군 조종(같은 대형 먼저, 영웅·내 부대만 옵션). 지도에서 부상 상태로 만나면 `Command the battle`로 조종 없이 지휘만.

지금 구현과 견준 보강 후보. '방법'의 연산은 `header_operations.py`(WSE2 포함)에서 있는 것만 확인했고 게임에서는 아직 보지 않았다.

| 순위 | 후보 | 지금 | 방법(추정) | 크기 |
| --- | --- | --- | --- | --- |
| 1 | 가운데 클릭으로 아군 대형 고르기 | 숫자 키로만 | `mouse_get_world_projection` 광선으로 WSE2 `cast_ray_agents`(3620) → `agent_get_division` → `team_set_order_listener`. 지금의 `rtc_ground`와 같은 광선을 쓴다 | 작음 |
| 2 | 대형 표식(번호·이름)과 명령 위치 표식 | 원본 명령 지도(Backspace)에서만 위치를 봄 | 대형별 평균 위치와 `team_get_order_position`을 `position_get_screen_projection`(750)으로 화면 좌표로 바꿔 입력 화면 `prsnt_rtc_cam`에 글자·작은 메시로 그림. 고른 대형은 다른 색(원판의 초록·빨강 강조 대체. 병사 외곽선 연산은 없다) | 중간 |
| 3 | 일제 사격(수동·발사, 자동은 근사) | 없음 | 원본 명령 `mordr_hold_fire`(12)·`mordr_fire_at_will`(13)을 고른 대형에. 수동은 사격 중지 → 발사 키에 잠깐 자유 사격 → 다시 중지. 자동은 일정 간격 반복으로 근사(원판의 '대부분 준비되면'은 조준 상태를 읽을 연산이 없어 미확인) | 작음~중간 |
| 4 | 카메라 이동 속도 조절·초기화, 가운데 끌기 이동 | 속도 고정(Shift 세 배) | 배율 변수 하나와 게임 키 두 개(조작 설정 칸은 `CUSTOM_MAX` 20 가운데 12를 씀). 끌기는 지금 오른쪽 끌기 회전과 같은 마우스 차이 계산 | 작음 |
| 5 | 고른 대형에 카메라 붙이기, 병사 따라가기 | 없음(계획 4-1·4-2에 '가능', 미룸) | 매 프레임 대형 평균 위치를 카메라 목표로 보간. 병사는 `cast_ray_agents`로 고른 뒤 그 뒤쪽 위에 카메라 | 중간 |
| 6 | 적 병사 가운데 클릭 → 그 적 대형 집중 공격 | 돌격(V)은 가장 가까운 적 | 고른 대형 병사에 `agent_set_scripted_destination`을 적 대형 평균 위치로 몇 초마다 갱신, 붙으면 풀기(계획 4-4). Alt 변형(이동 유지, 궁병만 그 대형을 쏨)은 사격 대상을 정하는 연산이 없어 불가로 본다 | 큼 |
| 7 | 명령 대기열(Shift)과 깃발 | **넣음(2026-12-13, `RTC_02` 3-9절)** | 계획 4-4대로. 깃발은 2번의 화면 표식으로 대신하면 장면 소품이 필요 없다(fin27에 고수 명령 자리 표식이 있다) | 큼 |
| 8 | 부상 상태로 지휘(전투 직전 메뉴) | 없음(미룸) | 계획 4-2대로 | 중간 |
| 9 | 정찰·전술로 카메라 거리 제한, 경험치 | 없음 | 계획 4-1·4-5대로. 원판도 기본 꺼짐 옵션 | 작음 |
| 추가 | 전투 전 배치 단계(병력 자리 잡기 → `전투 시작`) | 없음. 전투가 열리면 바로 움직인다 | 아래 '배치 단계'. **2026-12-06 구현(fin29·fin30)** | 중간~큼 |

배치 단계(2026-12-06 사용자 질문으로 확인):

- 원판: 전투에 들어가면 병력을 배치한 채 멈춰 두고, 명령을 내리면 대형이 그 자리로 순간 이동하며, `Ready`(전투 시작)를 누르면 전투가 시작되는 배치 단계는 **Bannerlord 본편 기능**이다(`DeploymentMissionController`, 대형·지휘관을 정하는 `Order of Battle` 화면). RTS Camera는 그 위에 배치 중 자동 자유 카메라, 배치 경계 안 카메라 제한, 배치 때 플레이어를 넣을 대형 옵션(`Auto Set Player Formation`), 배치 중 병사 강조·몸 순간 이동을 더한다(소스 `docs/Mission initialization, Deployment and player formation.md`, 설치본 `CHANGELOG.html`). 그래서 1차 비교(소스 기능 목록)에 따로 오르지 않았다.
- Warband 원본에는 배치 단계가 없다. 통합 모듈에는 Immersive Pendor 0.45b의 `전투 계획`이 들어 있다. `menu_ip_prebattle`("어떻게 진을 칠까": 그냥 돌격 / 준비한 진형 I~III)과 `menu_ip_deploy`(보병·궁병·기병·동료를 플레이어 앞·오른쪽·뒤·왼쪽 12~13 m에 두는 계획, 계획 수는 전술 스킬 2·5·10에 1·2·3개), 전투 시작 때 그 자리로 병사를 `agent_set_position`으로 옮기고 정지시키는 `ip_deploy_apply`, 명령을 바꾸면 풀어 주는 `ip_deploy_release`가 있다. Immersive 조립본(`build\I`)에서도 통합본에서도 **이 메뉴로 가는 연결이 없어** 게임에 나오지 않는다. (정정 2026-12-06: 처음에는 두 스크립트를 부르는 곳도 없다고 적었으나 틀렸다. `mst_lead_charge`의 원본 트리거가 슬롯 202가 1 이상이면 0.5초마다 6번·병사 생성 때 `ip_deploy_apply`를, 명령을 내리면 `ip_deploy_release`를 부른다. 처음 찾을 때 스크립트 번호를 잘못 맞춰 놓쳤다. 메뉴만 이으면 계획이 움직인다.)
- 구현(2026-12-06, 사용자 결정 '둘 다·전투 전에 묻기·적도 붙잡기'): 들판 전투를 열 때 Immersive 전투 직전 메뉴를 띄우고, 거기에 배치 선택지(그냥 배치, 계획 I~III로 세운 뒤 배치)와 계획 고치기를 더했다. 배치 중에는 모든 병사를 공격하지 않는 지정 목적지로 붙잡고(0.25초마다 다시), 네 팀 사격 중지·피해 0, 대형을 골라 지면을 클릭하면 그 자리에 줄 세워 옮긴다. 배치 거리는 설정 화면에서 고른다(10~1000 m, 기본 50 m). `전투 시작 (Enter)`로 풀고 사격을 되돌린다. 자세한 것은 `RTC_02_IMPLEMENTATION.md` 3-5절.
- 처음 세운 방법(추정, 구현 전 기록): 전투가 열리면(`ti_after_mission_start`) 전장 지휘 배치 상태로 들어가 자유 카메라를 켜고, 양쪽 병사를 `agent_set_scripted_destination`(제자리, 다시 생각하지 않음)·`agent_set_speed_limit`으로 붙잡는다. 대형을 고르고 지면을 클릭하면 그 대형을 `agent_set_position`으로 그 자리에 옮긴다(Immersive `ip_deploy_apply`처럼 줄 세우기, 말 포함). 클릭 범위는 플레이어 시작 자리 둘레로 제한한다. 화면의 `전투 시작` 버튼(또는 키)을 누르면 붙잡은 것을 풀고 고수 명령을 남긴다. 시간을 멈추지는 않는다(시간 조절은 넣지 않는다는 결정). 정할 것: 배치 단계를 늘 켤지 물어볼지, 넣을 전투(들판만, 공성 제외 등), 배치 범위, 적을 숨길지, Immersive의 상대 위치 계획(I~III)을 함께 살릴지.

1~4위는 2026-12-06 사용자 결정으로 넣었다(fin27, `RTC_02_IMPLEMENTATION.md` 3-3절, 게임 확인 4-1절). 위 표의 '방법(추정)'과 달라진 점:

- 1위: `cast_ray_agents`는 광선 방향 규약을 확인하지 못해 쓰지 않고, 아군 병사 가슴을 화면 좌표로 바꿔 마우스와 가장 가까운 것을 고른다. 적 병사를 누르는 동작(6위)은 아직 없다.
- 2위: 작은 메시 없이 외곽선 글자만 쓴다. 이름표 `번호 이름 인원`, 고수 명령 자리에 `[번호]`. 설정 화면에서 끌 수 있다.
- 3위: 기본 키는 N(수동)·M(발사)·쉼표(자동). 원판의 H·J·K는 Warband에서 H 방패 버리기, J·K가 PoP 대형 단축키라 피했다. 자동은 2.5초 사격·4초 중지 되풀이로 근사.
- 4위: ↑·↓로 ×5/4·×4/5(25~400%), Home으로 처음 속도. 원판의 Ctrl+가운데 클릭 초기화 대신 Ctrl+가운데 클릭은 대형 더하기(숫자 키와 같게), 가운데 끌기는 Ctrl 없이.

넣지 않거나 할 수 없는 것: 시간 조절·슬로모션(사용자 결정으로 넣지 않음), 사망 뒤 아군 조종·빙의(싱글 조종 연산 없음, `RTC_02` 4-1절 `probe_pca`), 명령 줄 때 카메라 들어 올리기(Warband의 명령은 2D 명령 지도라 해당 없음), 원·사각 대형 보정과 대형 폭 고정 끌기(엔진 대형 배치 연산 없음, PoP motomataru 대형이 대신), 함선(War Sails) 기능, 공성 무기 사용 중지.

## 3. Warband에서 쓸 수 있는 것 (연산 확인)

연산 이름은 `tools/wbmerge/third_party/wreck/header_operations.py`와 `WSE2 SDK\header_operations_addon.py`로 확인했다. 게임 안 동작은 아직 보지 않았다(R0에서 본다).

| 용도 | 연산 | 메모 |
| --- | --- | --- |
| 카메라 | `mission_cam_set_mode`(2001), `mission_cam_set_position`(2011), `mission_cam_animate_to_position`(2012), `mission_cam_get_position`, `mission_cam_set_aperture`, `mission_cam_set_target_agent`, WSE2 `get_camera_position` | PoP 원본도 장면 시작 연출에 2001을 11곳, 2011을 27곳 쓴다(`build\fin7\module`) |
| 입력 | `key_is_down`, `key_clicked`, WSE2 `key_released`, `game_key_is_down`, `mouse_get_position`(화면 좌표) | 마우스 이동량은 프레임 사이 좌표 차로 구한다 |
| 지면 좌표 | `cast_ray`(1900), `position_set_z_to_ground_level` | 화면 좌표 → 광선은 카메라 위치·회전·화각으로 계산해야 한다 |
| 시간 | `mission_set_time_speed`(2003), `mission_time_speed_move_to_value`(2004), WSE2 `agent_set_time_speed_multiplier` | 치트 모드가 아닐 때 듣는지 미확인 |
| 명령 | `team_give_order`, `team_set_order_position`, `team_get_order_position`, `team_set_order_listener`, `class_is_listening_order`, 트리거 `ti_on_order_issued` | PoP에는 motomataru 대형 스크립트(`player_order_formations`, `formation_*`)가 있어 충돌을 본다 |
| 병사 제어 | `agent_set_scripted_destination`(+`_no_attack`), `agent_force_rethink`, WSE2 `agent_ai_set_can_aim`·`agent_ai_set_can_fight`·`agent_ai_set_simple_behavior`·`agent_ai_get_move_target_position`·`agent_set_division` | 일제 사격·집중 공격·속도 맞추기의 재료 |
| 표시 | 장면 소품 생성·이동(`set_spawn_position`, `spawn_scene_prop`, `prop_instance_set_position`), 화면(presentation) 겹침 | 바닥 외곽선·병사 외곽선 연산은 없다 |
| 트리거 | 전투 템플릿에 공통 트리거를 덧붙이거나, WSE2 Lua의 `add_mst_trig`로 템플릿 목록에 트리거를 단다(`WSE2 SDK\luaGuide.html`) | Lua 쪽은 모듈 txt를 덜 바꾸지만 이 저장소에 아직 쓴 적이 없다 |

없는 것: 플레이어가 다른 병사를 조종하게 바꾸는 연산(Native·WSE2 헤더에 없음), 플레이어 몸을 AI에 넘기는 연산, 병사 외곽선. pandol의 `perform_a_soilder`는 `set_player_troop`로 병종을 바꾸는 방식이라 병종 템플릿의 말을 지우는 부작용 때문에 2026-11-28에 보류했다(`reports/`의 pandol 미이식 기능 정리 문서).

## 4. 기능별 판정

판정: **가능**(연산이 있고 방법이 정해짐), **실측**(R0 실측 결과에 달림), **대체**(그대로는 안 되고 비슷하게), **불가**.

### 4-1. 카메라

| 기능 | 판정 | Warband 방법 |
| --- | --- | --- |
| 자유 카메라 전환 키 | 실측 | 전투 템플릿 프레임 트리거에서 키를 받아 `mission_cam_set_mode 1` + 매 프레임 `mission_cam_set_position`. 플레이어 몸이 같은 키(WASD)로 움직이지 않게 막는 방법이 핵심(R0-1) |
| WASD·Space·앉기 키로 이동, 높이 비례 속도 | 가능 | 위치 레지스터 계산. 속도 = 기본 x (1 + 높이/기준), Shift 가속 |
| 휠로 높이 | 실측 | 휠은 무기 바꾸기 키와 겹친다. 휠 대신 PageUp/PageDown 또는 Ctrl+W/S로 둘 수도 있다(R0-8) |
| 마우스 회전 | 실측 | 커서를 숨긴 상태의 이동량을 얻을 수 있는지(R0-1) |
| 화면 가장자리 이동 | 가능 | `mouse_get_position`이 가장자리면 이동 |
| 지형·경계 제한 | 가능 | `position_set_z_to_ground_level` + 최소·최대 높이, 장면 경계(`get_scene_boundaries`) |
| 대형 고정 시점 | 가능 | 대형 평균 위치(PoP `formation_current_position`)를 바라보며 보간 |
| 명령 UI를 열 때 들어 올린 카메라 | 실측 | 명령 패널(Backspace) 열림을 알 수 있는지. 못 알면 별도 키 |
| 시야각 | 가능 | `mission_cam_set_aperture` |
| 캠페인 거리 제한(전술·정찰 스킬) | 가능 | 플레이어 전술·관찰 스킬로 최대 거리 |

### 4-2. 제어

| 기능 | 판정 | Warband 방법 |
| --- | --- | --- |
| 자유 카메라 중 플레이어 몸을 AI가 조종 | 불가·대체 | 넘기는 연산이 없다. 대체: 자유 카메라 동안 플레이어를 멈추게 하거나(입력 차단 방법은 R0-1), 플레이어가 죽거나 기절한 뒤에만 자유 카메라 |
| 병사 따라가기 | 가능 | `mission_cam_set_target_agent`로 선택 병사 시점 |
| 병사 조종(빙의) | 실측 | 연산 없음. pandol 방식은 보류 상태. WSE2 Lua로 할 수 있는지만 R0-7에서 본다. 안 되면 '따라가기'까지만 |
| 사망 뒤 처리 | 가능 | 플레이어가 쓰러지면 자유 카메라로 넘어가 지휘를 이어 간다(명령은 스크립트 `team_give_order`라 플레이어 생존과 무관한지 R0-6) |
| 부상 상태로 전투 지휘 | 실측 | 전투 직전 메뉴에 `후방에서 지휘한다` 선택지. 플레이어를 뒤쪽에 불사(`agent_set_no_death_knock_down_only`)로 두고 자유 카메라. PoP 전투 메뉴와 OMCS·pandol 전투 메뉴 훅의 순서를 본다 |

### 4-3. 시간

| 기능 | 판정 | Warband 방법 |
| --- | --- | --- |
| 일시정지 | 실측 | `mission_set_time_speed 0`이 비치트 상태에서 듣는지(R0-2). 안 되면 매우 느린 값(0.05) |
| 감속(0~2배) | 실측 | 같은 연산 |
| 빨리 감기 | 실측 | 같은 연산으로 1 초과 값. 엔진 상한 확인 |
| 자유 카메라에서 자동 감속 | 가능 | 위 연산이 들으면 |
| 은신처 자동 빨리 감기 | 대체 | PoP 은신처 템플릿에서 플레이어가 죽은 뒤만 |

### 4-4. 명령

| 기능 | 판정 | Warband 방법 |
| --- | --- | --- |
| 클릭한 지면으로 이동 명령 | 실측 | 마우스 화면 좌표 → 카메라 광선 → `cast_ray`로 지면 → `team_set_order_position` + `mordr_hold`(R0-3) |
| 대형 선택(숫자 키·클릭) | 가능 | 원본 숫자 키 선택을 그대로 쓰고, 클릭 선택은 가장 가까운 대형(평균 위치) |
| 명령 대기열(Shift) | 가능 | 대형별 대기 명령을 슬롯에 두고, 프레임 트리거가 도착(평균 위치와 목표 거리)을 판정해 다음 명령 |
| 경로·도착 위치 표시 | 실측 | 깃발 소품을 목표에 놓고 매 프레임 옮긴다. 소품 수·성능(R0-5). 화살표·대형 틀은 소품 여러 개로 근사 |
| 여러 대형 상대 위치 유지 | 가능 | 고른 대형들의 평균 위치에서의 오프셋을 유지해 각각 위치를 준다 |
| 대형 속도 맞추기 | 가능 | 가장 느린 대형 기준으로 `agent_set_speed_limit` |
| 특정 적 대형 집중 공격 | 가능 | 대상 대형 평균 위치로 `agent_set_scripted_destination`을 주기적으로 갱신(사거리 안이면 해제) |
| 일제 사격(H 자동·J 대기·K 발사) | 가능 | WSE2 `agent_ai_set_can_aim`/`can_fight`로 사격을 막았다 푼다 |
| 수비 고수(방패벽) | 대체 | 원본 `방패 들기`(PoP·pandol 방패 AI)와 겹친다. 넣지 않거나 pandol 방패 AI 설정과 묶는다 |
| 투척병 거리 유지 | 가능 | 투척 무기 병사의 목표 위치를 적과 일정 거리로 |
| 원·사각 대형 보정 | 불가 | Warband 엔진 대형 배치를 바꾸는 연산이 없다. PoP motomataru 대형이 대신 |
| 공성 무기 사용 중지 | 불가 | Warband 공성 무기 구조가 다르다 |
| 병사 강조(외곽선·바닥 표시) | 대체 | 외곽선 연산이 없다. 선택 대형 위에 작은 깃발·입자를 띄우는 정도 |

### 4-5. UI·기타

| 기능 | 판정 | Warband 방법 |
| --- | --- | --- |
| 설정 화면 | 가능 | 이 저장소의 공통 틀 화면 하나(야영 → 모드 설정 → `전장 지휘`). 값은 세이브 밖 `rtcconfig.json`(OSO `osoconfig.json`과 같은 방식) |
| 단축키 설정 | 가능 | 설정 화면에서 키 값 선택(키 이름표는 생성기가 만든다) |
| 단축키 힌트 | 가능 | 전투 중 읽기 전용 화면 한 줄(왼쪽 아래 알림 구역 x 20~360, y 85~190은 피한다) |
| HUD 끄기 | 실측 | 엔진 HUD를 끄는 연산이 있는지 R0에서 본다 |
| 정찰·전술 경험치 | 가능 | 자유 카메라 시간·명령 횟수로 전투 뒤 경험치 |
| 전원 불사·팀 바꾸기(치트) | 넣지 않음 | 영상용 기능이라 목적과 맞지 않는다 |
| 해전·TOR 보정 | 해당 없음 | — |

판정 집계(40개): 가능 20(카메라 6·제어 2·시간 1·명령 7·UI 4), 실측 12(카메라 4·제어 2·시간 3·명령 2·UI 1), 불가·대체·넣지 않음 7(제어 1·시간 1·명령 4·UI 1), 해당 없음 1.

## 5. 진행 계획

### 5-1. 묶음

| 묶음 | 내용 | 통과 조건 |
| --- | --- | --- |
| R0 실측 | 아래 10건을 임시 빌드로 게임에서 본다. 시험 세이브 `p23`(`sg04`), 저장하지 않음 | 각 건의 결과와 채택한 방법을 `docs/rtc/RTC_01_SPIKES.md`에 적는다. R0-1·R0-2·R0-3 결과로 4절 판정을 고친다 |
| R1 자유 카메라 | 전환 키, 이동·회전·높이, 지형·경계 제한, 플레이어 사망 뒤 자동 전환, 병사 따라가기 | 들판 전투·공성·마을 습격에서 카메라가 땅 밑·경계 밖으로 가지 않고, 끄면 원래 시점 |
| R2 시간 | 일시정지·감속·빨리 감기, 자유 카메라 자동 감속 | 시간 배율이 전투 결과 화면 뒤에 남지 않는다 |
| R3 클릭 명령 | 지면 클릭 이동, 대형 선택, 여러 대형 상대 위치, 집중 공격, 일제 사격 | 원본 명령(F1~F3, Backspace 패널)과 PoP 대형 명령이 그대로 동작 |
| R4 대기열·표시 | Shift 대기열, 깃발 표시, 속도 맞추기 | 대기열이 끝까지 실행되고 표시 소품이 전투 뒤 남지 않는다 |
| R5 지휘 흐름 | 후방에서 지휘(전투 직전 메뉴), 설정 화면, 단축키 힌트, 경험치 | 설정 기본값은 모두 꺼짐 또는 원본과 같은 동작 |
| R6 검수 | 전체 시험 묶음, 디자인 규칙(`docs/final/10_design/RULES.md`) 대조, 게임 확인 | `docs/review-checklist.md` 통과 |

### 5-2. R0 실측 목록

| 번호 | 물음 | 볼 것 |
| --- | --- | --- |
| R0-1 | 수동 카메라 동안 플레이어 몸이 WASD·마우스에 움직이지 않게 할 수 있나 | 읽기 전용이 아닌 화면을 띄운 상태의 입력, `agent_set_speed_limit 0`, 말 위·걷기 |
| R0-2 | 비치트 상태에서 `mission_set_time_speed`가 듣나, 0이 가능한가, 1 초과 상한 | 값 0·0.2·1·3 |
| R0-3 | 마우스 화면 좌표로 지면 위치를 구할 수 있나 | 카메라 위치·회전·화각으로 광선, `cast_ray` 결과와 실제 클릭 위치 차이 |
| R0-4 | `ti_on_order_issued`로 원본 명령을 알 수 있나, 스크립트 명령이 원본 명령 패널과 섞이나 | F1 이동 뒤 스크립트 `team_give_order` |
| R0-5 | 표시용 소품 몇 개까지 매 프레임 옮겨도 되나 | 깃발 10·50·100개 FPS |
| R0-6 | 플레이어가 쓰러진 뒤 카메라·명령 연산이 듣나 | 기절 직후, 전투 끝까지 |
| R0-7 | 플레이어를 다른 병사로 넘길 길이 WSE2 Lua에 있나 | `luaGuide.html`, 실험 1회 |
| R0-8 | 키 충돌 | 원본(F1~F12, Backspace, 휠), PoP 대형 키, pandol 전장 미니맵·전투 키, OMCS. 쓸 키 목록 확정 |
| R0-9 | 넣을 전투 템플릿 | `mission_templates.txt`의 전투 템플릿 목록(들판, 공성 3종, 마을 습격, 은신처, `lead_charge` 등)과 공통 트리거를 덧붙이는 방법(txt 직접 vs WSE2 Lua) |
| R0-10 | 화면 좌표·글꼴 | 힌트 줄의 위치와 한글 표시 |

### 5-3. 구조 원칙

- 새 빌드 단계 19(`tools/wbmerge/rtc_*.py`, DFES 다음). 레코드는 각 목록 끝에만 더한다(스크립트·화면·빠른 문자열·전역 변수). 세이브에 남는 상태는 최소로 하고, 설정은 `rtcconfig.json`에 둔다. 새 전역 변수가 필요하면 Pendor Tweaks 채움 칸(남은 53)에서 쓴다(`HANDOFF.md` 8절).
- 전투 템플릿에 트리거를 더해도 세이브에는 영향이 없다(임무 템플릿은 세이브되지 않음). 단 트리거 순서가 원본 트리거의 `ti_*` 처리와 겹치지 않는지 R0-9에서 본다.
- 기본은 꺼짐. 설정 화면에서 켠다. 꺼져 있으면 원본 전투와 연산이 같도록(프레임 트리거 첫 줄에서 바로 빠져나감) 만든다.
- 시험: 해석기 시험(`test_rtc.py`)으로 카메라 위치 계산·대기열·설정 읽기를 보고 `runall.sh`에 넣는다. 화면과 전투 동작은 게임에서 본다.
- OMCS와의 관계: OMCS는 지도 위 군대 지휘라 겹치지 않는다. 다만 전투에 OMCS 군대가 합류했을 때 그 병사들의 팀·대형이 플레이어 명령을 받는지는 R3에서 본다.

### 5-4. 사용자 결정이 필요한 것

1. 병사 조종(빙의): R0-7에서 길이 없으면 '따라가기'까지만 할지, pandol 방식(병종 바꾸기)을 병종 템플릿을 건드리지 않게 다시 쓸지.
2. 자유 카메라 중 플레이어 몸: 멈춰 두기(위험)와 '쓰러진 뒤에만 자유 카메라' 가운데 기본값.
3. 휠 대신 쓸 높이 조절 키.

## 6. 출처

- RTS Camera 소스: https://github.com/lzh-mb-mod/RTSCamera (태그 `release-v5.5.5-for-bannerlord-v1.5.7`, `source/RTSCamera/src/`, `source/RTSCamera.CommandSystem/src/`)
- MissionLibrary: https://github.com/lzh-mb-mod/MissionLibrary
- 넥서스(2026-12-06 웨일로 확인, 설명·파일·버그 탭): https://www.nexusmods.com/mountandblade2bannerlord/mods/355
- 설치본 문서: `E:\SteamLibrary\steamapps\common\Mount & Blade II Bannerlord\Modules\RTSCamera\README.html`, `CHANGELOG.html`, `ModuleData\Languages\std_RTSCamera.xml`, `RTSCamera.CommandSystem\ModuleData\Languages\std_RTSCamera.CommandSystem.xml`
- Warband 연산: `tools/wbmerge/third_party/wreck/header_operations.py`, `E:\SteamLibrary\steamapps\common\MountBlade Warband\WSE2 SDK\header_operations_addon.py`, `luaGuide.html`
- pandol 병사 조종 보류 기록: `reports/Mount & Blade Warband PoP pandol 미이식 기능 정리 (가능·불가 판정·적용 계획).md`, `tools/wbmerge/features.json`의 `perform_soldier`
