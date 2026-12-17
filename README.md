# MBB Toybox

Dec 17, 2026 · @claude · Codex

Mount & Blade: Warband의 Prophesy of Pendor(PoP) 통합 모듈 `Prophesy of Pendor Complete`를 컴파일된 txt 수준에서 만들고, 그 위에 직접 만든 모드 13개를 얹는 생성기와 기록을 담은 저장소다. 기준점은 Warband 1.174(Steam) + WSE2 x64 + PoP 3.9.5다. 설치본과 그 날짜는 `HANDOFF.md` 1절에 있다.

바탕 모드(Immersive Pendor, pandol)가 재배포를 허락하지 않아 모듈·번역·오버레이 파일은 저장소에 없고, 생성기와 문서만 있다. 생성기는 각자 받은 바탕 모드 파일을 입력으로 읽어 결과를 만든다.

## 무엇이 들어 있나

| 빌드 단계 | 모드 | 한 줄 설명 |
| --- | --- | --- |
| 1~8 | 통합 모듈 | PoP 3.9.5 + Optimized Textures + Al-Aziz + Immersive Pendor + Pendor Enhanced + 위키 트윅 + pandol 한글화·아이템 오버레이 |
| 9 | 커스텀 병종 트리(PCTF) | 병종 트리를 직접 만들고 병종의 이름·장비·능력치를 편집해 모집·승급 |
| 10·10b | pandol 고유 기능 이식 | pandol에만 있던 기능 34개(설정 31개는 기본 꺼짐)와 스킨 머리 모양 |
| 11 | Pendor Tweaks | 게임 수치 45개를 게임 안에서 조정 |
| 12 | 전체 아이템 상점(UIS) | 한 화면에서 모든 아이템을 검색해 구매 |
| 14 | 후기 고정 수정 | 야전 물리 크래시 수정, 세이브 변수 자리 맞춤 |
| 15 | 쿠알리스 보석 주머니 | 보석을 소지품 한 칸에 모음 |
| 16 | 기사단 요새 통합 운영(OSO) | 기사단 요새를 모집·승급·주둔군·시설·재정·창고·순찰대 거점으로 확장, 개인 기사단 강화 |
| 17 | 기사단 군사 지휘(OMCS) | 지휘관을 고용해 군대를 편성하고 지도에서 지휘 |
| 18 | 중립 세력 국가화(DFES) | 중립 세력이 영토를 얻어 국가가 되고 쇠퇴하는 흐름(기본 꺼짐) |
| 19 | [전장 지휘(RTC)](docs/rtc/README.md) | F10 자유 카메라와 휠 감속, 최대 높이 병사 색원과 1~9번 위치 깃발, 부대 카드와 병종별 지휘, 이동·진형·사격·무장 버튼, 명령 대기열(Shift), 일제 사격, 전투 전 배치 |
| 20 | 외교(DPL) | 나라끼리의 조약·참전·강화 조건과 선물·전령, DFES 세력 규칙, 새 영웅 20·예비 영주 120 |
| 21 | 야영 행동 메뉴 정리(모드로 세지 않음) | 선택지가 늘어 잘리던 야영 `행동을 취하기` 메뉴를 하위 메뉴 둘로 나눔 |
| 22 | 병사 AI(SAI) | 원거리 무기 고정, 공성탑 밀기, 사기, 거리 유지, AI 일제 사격, 공성 궁병, AI 창벽과 방패벽, 근접 AI(양쪽 편, 기본 켜짐) |
| 23 | 중립 국가 지위와 모집(NFR) | DFES로 국가가 된 중립 세력의 상위~특수 병종 보충, 플레이어 지위 점수 7단계와 주간 한도 모집 |
| 24 | 메뉴 묶기(모드로 세지 않음) | 도시 메뉴의 자체 줄 셋과 야영 모드 기능 메뉴의 보기 기능 셋을 하위 메뉴로 묶음 |
| 25 | 공성전 맵 교체 | 도시 18곳과 성 40곳의 공성 장면 교체 |
| 26 | [기사단 지도 깃발](<docs/order_banners/Warband 기사단 깃발 작업 계획 정리 (순찰대·플레이어·요새).md>) | [야영지 기사단 현황과 깃발](<docs/order_banners/camp/Warband 야영지 기사단 작업 계획 정리 (현황·깃발·요새 설정).md>)에서 19종의 관계·계급·지부와 공통 퀘스트 조회. 요새 설정 바로가기 복원. 순찰대·해금 요새에 표시하고 야영지에서 가입 또는 우호도 80 이상인 기사단의 깃발 선택 |

기능별 정의와 확인 상태는 [docs/FEATURES.md](docs/FEATURES.md)에 있다.

## 처음 읽을 문서

| 문서 | 내용 |
| --- | --- |
| [HANDOFF.md](HANDOFF.md) | 인계 문서: 현재 상태, 다시 만들기와 설치, 시험, 세이브·백업·복구, 결정 기록, 남은 일, 주의, 문서 지도 |
| [docs/FEATURES.md](docs/FEATURES.md) | 자체 모드 13개의 기능 정의, 알려진 제한, 확인 상태(8b 화면 아이콘, 21단계 야영 메뉴 정리, 24단계 메뉴 묶기는 모드로 세지 않는다) |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | 겪은 문제의 증상·원인·조치와 풀리지 않은 것 |
| [CLAUDE.md](CLAUDE.md) | 작업 규칙(금지 사항, 절차, 산출물 규칙, git 브랜치) |
| [games/mount-blade-warband.md](games/mount-blade-warband.md) | 게임별 사실(빌드, 경로, 모드 방식, 알려진 문제) |

## 폴더

| 경로 | 내용 |
| --- | --- |
| `docs/` | 절차 문서, 기능 정의, 문제 해결, 모드별 설계·결정·구현 기록 |
| `docs/oso/`, `docs/omcs/`, `docs/dfes/`, `docs/rtc/`, `docs/dpl/`, `docs/sai/`, `docs/nfr/`, `docs/ui/` | 모드별 기록. 각 폴더의 `README.md`부터(`docs/sai/`는 `SAI_00_START.md`부터, `docs/ui/`는 `00-ui-principles.md`부터) |
| `docs/final/`, `docs/review/` | 2026-12-04~05 최종 검수, 2026-12 전체 재검수 |
| `docs/archive/`, `docs/bannerlord/` | 2026-12-03까지의 인계 기록, 배너로드 이식 원본 보관 |
| `reports/`, `research_notes/` | 조사·설치 정리 문서와 조사 메모 |
| `tools/build_complete.ps1` | 전체 빌드(1~26단계) |
| `tools/install_plan.ps1`, `tools/install_apply.ps1` | 설치: 빌드와 게임 모듈 폴더를 해시로 견줘 바뀔 파일 나열(읽기 전용), 백업 뒤 복사와 해시 확인 |
| `tools/wbmerge/` | txt 병합 도구와 10~26단계 생성기·시험. 구성은 [tools/wbmerge/README.md](tools/wbmerge/README.md) |
| `tools/pctf/` | 9단계 PCTF 생성기·시험, 트리 명세 도구([tools/pctf/trees/README.md](tools/pctf/trees/README.md)) |
| `tools/l10n/` | 번역 키 추출·분류, 게임 본체 UI 한국어 문구 |
| `build/`, `download/`, `backup/` | 빌드 산출물, 입력 압축, 백업(모두 git 제외) |

## 만들기와 시험

실행 환경은 Windows 11, PowerShell 7, Python 3.14(`py -I -X utf8`)다.

전체 빌드(입력 압축이 `download\`에 있어야 한다. 파일 이름과 출처는 `reports/`의 설치 정리 문서):

```powershell
pwsh -File tools\build_complete.ps1 -Dst build\<새 폴더>
```

25단계 공성 맵과 26단계 깃발 원본은 저장소에 포함되지 않는다. `download/scenes/`와 `build/order_banners/png/`에 각각 로컬 입력이 필요하다. [깃발 19종 원본 대응표](<docs/order_banners/Warband 기사단 깃발 작업 계획 정리 (순찰대·플레이어·요새).md>)의 키와 파일 해시를 확인한다.

8·8b~26단계만 다시 만들기(입력은 `build\txt`와 `build\pandol_overlay`, 게임 모듈 폴더의 `module.ini`·`languages`·`Data`·`Resource`·`Textures`는 읽기만 한다. `build_complete.ps1`은 `-Dst`를 빼면 게임 모듈 폴더에 바로 만드니 꼭 준다):

```powershell
py -I -X utf8 tools\wbmerge\chain.py "<절대 경로의 새 폴더>" --compare "<비교할 모듈 txt 폴더>"
```

전체 시험(건수는 `tools/wbmerge/runall.sh`의 `EXPECT`. 체인이 만든 폴더를 입력으로):

```bash
bash tools/wbmerge/runall.sh <로그 폴더> <체인 폴더>
```

마지막 결과와 묶음 밖 시험은 `HANDOFF.md` 3절에 있다.

## 설치와 복구

- 설치는 빌드 결과와 게임 모듈 폴더를 비교해 바뀐 파일만 복사한다(`tools\install_plan.ps1`로 목록을 보고 `tools\install_apply.ps1`로 백업·복사·해시 확인). 복사 전에 바뀔 파일의 지금 판을 `backup\<작업>_<날짜>`에 둔다. 설치본 `module.ini`는 유지하고 기사단 자원 등록이 빠진 경우에만 해당 줄을 추가한다. 설치 도구는 체인 출력 폴더(`<빌드>\module`이 든 폴더)를 `-Build`로 받는다. `build_complete.ps1`로 만든 폴더는 그 꼴이 아니다. 절차는 `HANDOFF.md` 2절, 백업·복구는 [docs/backup-rollback.md](docs/backup-rollback.md).
- 뒤 단계를 설치한 뒤 저장한 세이브는 앞 빌드로 되돌릴 수 없다. 되돌릴 때는 설치 전 백업의 모듈 파일과 세이브를 함께 돌려놓는다.
- 게임 실행: `mb_warband_wse2_x64.exe --module "Prophesy of Pendor Complete" --no-intro`.

## 범위와 제한

- 싱글 플레이 전용이다. 멀티플레이에는 어떤 기능도 걸지 않았고, 치트 성격 기능은 싱글 플레이에서만 쓴다.
- 모드 파일을 재배포하지 않는다. 바탕 모드는 각 배포처에서 받는다.
- 알려진 한계와 미확인 항목은 `docs/FEATURES.md`, `HANDOFF.md` 7절, `docs/TROUBLESHOOTING.md`의 '풀리지 않은 것'에 적었다.

## git

원격은 GitHub `gmodprj/MBBToybox`다. `main`은 릴리스 때 `develop`에서만 병합한다. 작업은 `develop`에서 `feat/*`·`fix/*`·`docs/*`·`chore/*` 브랜치를 만들어 하고, 시험이 통과하면 `develop`으로 PR을 올려 병합한다(merge commit). `main`·`develop`에 직접 푸시하지 않는다.

## 출처

- Prophesy of Pendor 3.9.5 (Steam Workshop): https://steamcommunity.com/sharedfiles/filedetails/?id=875202420
- 바탕 모드의 출처·버전과 설치 기록: `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md`
- 병합 방식: `reports/Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md`
- 컴파일러 헤더 일부: W.R.E.C.K.(MIT, `tools/wbmerge/third_party/wreck/LICENSE`)
