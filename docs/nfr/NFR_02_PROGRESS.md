# NFR 02 — 구현 진행

Dec 09, 2026 · @claude

중립 국가 지위·모집(NFR)의 구현 진행 기록이다. 계획은 `NFR_PLAN.md`(9개 Task, 뒤에 검토 수정·사용자 수정 2개), 설계는 `NFR_01_DESIGN.md`, 결정은 `README.md` 4절이다. 2026-12-08 사용자가 계획을 검토하고 '직접 구현'을 골랐다.

## 1. 기준 정보

| 항목 | 값 |
| --- | --- |
| 게임 | Mount & Blade: Warband 1.174 + WSE2 x64 |
| 모듈 | Prophesy of Pendor 3.9.5 Complete + 자체 모드 12개 |
| 입력 | 빌드 22단계(병사 AI) 출력 `build\sai5\module`(설치본과 같은 빌드) |
| 브랜치 | `feat/nfr-neutral-recruit`(develop `bf2b5f7`에서) |
| 시작 | 2026-12-09 |

## 2. Task 상태

| Task | 내용 | 상태 |
| --- | --- | --- |
| 1 | 자료 `nfr_data.py`(등급표·지위·슬롯·설정) | 끝 |
| 2 | 생성기 뼈대(보관 병종·부대 틀 52·변수) | 끝 |
| 3 | 영웅·가신 보충 | 끝 |
| 4 | 점수와 지위 | 끝 |
| 5 | 모집 계산 | 끝 |
| 6 | 화면 4개 | 끝 |
| 7 | 여는 곳 | 끝 |
| 8 | 빌드 체인·전체 시험 | 끝 |
| 9 | 설치·게임 확인·문서·PR | 끝 |
| 10 | 최종 검토 지적 수정(12건)·다시 설치·게임 확인 | 끝 |
| 11 | 사용자 수정: NFR 설정의 치트 칸·다시 설치·게임 확인 | 끝 |

## 3. 기록

- Task 1: 연구 문서 6절 표의 한국어 이름·레벨을 `languages/ko/troops.csv`와 `troops.txt`로 병종 id에 맞췄다. 표에서 세력 이름을 줄여 쓴 칸(멜리틴 '궁병' 등)은 그 세력 병종 가운데 이름이 끝나는 것으로 찾았다. 애매한 것(보안관 = `trp_slaver_chief`, 추적자 = `trp_militia_ranger`, 멜리틴 친위대 = `trp_melitine_shock_infantry2` 등)은 이름표로 다시 대조했다. 한 등급 최대 줄 수는 모험가단 상위 13개.
- Task 6: 화면 4개(`nfr_ui.py`: 현황 `prsnt_nfr`, 모집 `prsnt_nfr_recruit`, 설정 `prsnt_nfr_settings`, 시험·치트 `prsnt_nfr_cheat`)와 치트 스크립트 4개(`nfr_hero_party`, `nfr_cheat_move`, `nfr_cheat_found`, `nfr_cheat_pts`). 만드는 중에 보관 병종 칸 겹침을 찾아 고쳤다: 세력 칸 간격 32(100~515)가 화면 요소 구역(400~499)과 겹쳐, 화면을 열 때 마지막 세 나라(이단심문단·이단자들 등)의 점수가 지워질 뻔했다. 간격을 16(100~307)으로 줄이고 `nfr_data`에 구역 겹침 검사(assert)를 넣었다. 게임 글꼴에 가운뎃점(·)이 없어 화면 문구는 '와'·쉼표로 썼다. 즉시 건국은 원본 함락 순서(`dfes_capture` → 국가면 `give_center_to_faction`)를 따른다. 해석기 시험은 원본의 큰 스크립트 두 가지(거점 넘기기·관계 바꾸기)를 결과만 흉내 낸다(게임 내 확인 대상).
- Task 7: 여는 곳 넷. 야영 모드 기능 메뉴(`mno_dfes_camp` 바로 다음 → 현황), 도시(`mno_town_leave` 앞)·성 바깥(`mno_castle_leave` 앞) 메뉴의 `{s1} 병영`(그 나라가 국가이고 점수 조건을 채웠거나 무료 모드일 때만), 영주 대화 `{s1} 병영에서 병력을 청하러 왔습니다.`(국가 영주 + 점수 조건). 대화는 PoP 전쟁실 방식대로 새 메뉴 `menu_nfr_open`으로 넘긴 뒤 장면 안이면 `finish_mission`. 그 메뉴는 모집 화면을 열고, 돌아오면 도시·성 메뉴로(장면 안에서 연 경우), 지도 만남이었으면 만남을 떠난다. 장면 안인지는 `get_player_agent_no`가 0 이상인지로 본다(지도 대화에는 플레이어 에이전트가 없다). **틀린 가정이었다**: 게임에서 지도 만남에도 0 이상이 나와, Task 9에서 `talk_context`로 바꿨다.
- Task 8: 체인(`chain.py`)·전체 묶음(`runall.sh`)·전체 빌드(`build_complete.ps1 -NoNfr`)에 23단계. `build\nfr1` 체인 약 100초, 전체 묶음 60건 실패 0건(`build\nfr1_log\summary.txt`), `validate.py` 오류·경고 0건. 체인 출력 폴더는 Windows 절대 경로로 줘야 한다(`build/nfr1`처럼 슬래시 상대 경로면 `mklink /J`가 거부). 묶음이 도는 동안 치트 수정(영웅 부르기)을 넣어 `build\nfr2`로 다시 빌드: `nfr1`과 `quick_strings.txt`·`scripts.txt`만 다르고, NFR 시험·검증·아이콘 검사를 새로 돌려 통과.
- Task 9: develop이 `bf2b5f7` 그대로라(합칠 것 없음) 설치본 sai5 = 22단계 입력. 사용자 확인 뒤 `build\nfr2`를 설치(백업 `backup\nfr_2026-12-09`, 9개)하고 새 게임(저장 없음, 치트 모드)에서 확인했다. 확인 중 결함 2건(지도 만남 대화 뒤 엉뚱한 도시 메뉴, 치트 화면 지위 버튼 폭 40의 숫자가 안 보임)을 찾아 시험부터 고쳐(고치기 전 코드에서 각각 2건·7건 실패) `build\nfr3`로 다시 빌드했다. nfr2와 `conversation`·`presentations`·`quick_strings`.txt만 다르다. 결과와 확인하지 못한 것은 `NFR_03_COMPLETE.md`.
- Task 10: PR(gmodprj/MBBToybox#23)을 연 뒤 새 검토자(브랜치 전체)가 important 1·minor 6·nit 5건을 냈다. 모두 고쳤다(`NFR_03_COMPLETE.md` 5절): 가신 정예 틀에 최상위가 빠진 4세력(틀 6칸 자름) → 최상위 먼저 넣고 상위는 세 묶음(부대 틀 52 → 78), 이단자 야전 부대 보충 상한 60 → 원래 틀 최소 인원, 처음 점수 변화의 엉뚱한 지위 알림 창, 치트 모드를 꺼도 남던 무료 모집, 기능을 끄면 모든 세력이 `국가`로 보이던 상태 글자, 모집 줄의 병과, 퀘스트 75% 미만 점수, 즉시 건국 기준(플레이어에게 가장 가까운 곳), 등급별 화면 줄 수 검사, 성문 대화의 돌아가기, 문서 수치(슬롯 16, 적 사상자, 선물 범위). `test_nfr.py` 256 → 271건. `build\nfr4`로 다시 설치하고 게임에서 확인했다.
- Task 11: 사용자가 치트는 콘솔 치트 모드가 아니라 OSO·OMCS처럼 NFR 설정 화면에서 켜고 끄며, 켰을 때만 현황 화면에 치트 버튼과 따로 된 치트 화면을 두라고 고쳤다. 예비 변수 `nfr_pad_1` 자리를 `nfr_cheat`로 써서 변수 번호를 그대로 두고, 설정 화면에 `치트 사용` 칸, 현황 화면 `치트` 버튼, 치트 화면 열림·버튼, 무료 모집(`SYNC_FREE`)을 모두 `nfr_cheat`로 바꿨다. NFR 코드에 `cheat_mode`는 남지 않았다. 치트를 끄거나 `기본값`이면 무료 모집도 끈다. `test_nfr.py` 271 → 281건, 전체 묶음 60건(`build\nfr5_log`). `build\nfr5`를 설치(백업 `backup\nfr5_2026-12-09`, 4개)하고 새 게임에서 콘솔 `cheatmenu`·`nocheatmenu`와 무관함까지 확인했다(`NFR_03_COMPLETE.md` 3-4절·6절).
