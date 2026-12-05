# MBB Toybox

Dec 05, 2026 · @claude

Mount & Blade: Warband의 Prophesy of Pendor(PoP) 통합 모듈 `Prophesy of Pendor Complete`를 컴파일된 txt 수준에서 만들고, 그 위에 직접 만든 모드 9개를 얹는 생성기와 기록을 담은 저장소다. 기준점은 Warband 1.174(Steam) + WSE2 x64 + PoP 3.9.5, 기준일 2026-12-05.

개인용이다. 바탕 모드(Immersive Pendor, pandol)가 재배포를 허락하지 않아 모듈·번역·오버레이 파일은 저장소에 없고, 생성기와 문서만 있다. 원격 저장소 없이 로컬 git으로만 관리한다.

## 무엇이 들어 있나

| 빌드 단계 | 모드 | 한 줄 설명 |
| --- | --- | --- |
| 1~8 | 통합 모듈 | PoP 3.9.5 + Optimized Textures + Al-Aziz + Immersive Pendor + Pendor Enhanced + 위키 트윅 + pandol 한글화·아이템 오버레이 |
| 9 | 커스텀 병종 트리(PCTF) | 병종 트리를 직접 만들고 병종의 이름·장비·능력치를 편집해 모집·승급 |
| 10·10b | pandol 고유 기능 이식 | pandol에만 있던 기능 34개(설정 31개는 기본 꺼짐)와 스킨 머리 모양 |
| 11 | Pendor Tweaks | 게임 수치 42개를 게임 안에서 조정 |
| 12 | 전체 아이템 상점(UIS) | 한 화면에서 모든 아이템을 검색해 구매 |
| 14 | 후기 고정 수정 | 야전 물리 크래시 수정, 세이브 변수 자리 맞춤 |
| 15 | 쿠알리스 보석 주머니 | 보석을 소지품 한 칸에 모음 |
| 16 | 기사단 요새 통합 운영(OSO) | 기사단 요새를 모집·승급·주둔군·시설·재정·창고·순찰대 거점으로 확장 |
| 17 | 기사단 군사 지휘(OMCS) | 지휘관을 고용해 군대를 편성하고 지도에서 지휘 |
| 18 | 중립 세력 국가화(DFES) | 중립 세력이 영토를 얻어 국가가 되고 쇠퇴하는 흐름(기본 꺼짐) |

기능별 정의는 [docs/FEATURES.md](docs/FEATURES.md)에 있다.

## 폴더

| 경로 | 내용 |
| --- | --- |
| `CLAUDE.md` | 작업 규칙(금지 사항, 절차, 산출물 규칙, git 브랜치) |
| `HANDOFF.md` | 인계 문서: 현재 상태, 다시 만들기와 설치, 시험, 세이브·백업·복구, 결정 기록, 남은 일, 주의. 2026-12-03까지의 단계별 기록은 `docs/archive/HANDOFF_2026-12-03.md` |
| `games/mount-blade-warband.md` | 게임별 사실(빌드, 경로, 모드 방식, 알려진 문제) |
| `docs/` | 절차 문서, 모드별 설계·결정·구현 기록(`oso/`, `omcs/`, `dfes/`, `ui/`), 기능 정의(`FEATURES.md`), 최종 검수(`final/`) |
| `reports/` | 조사·설치 정리 문서 |
| `tools/build_complete.ps1` | 전체 빌드(1~18단계) |
| `tools/install_plan.ps1`, `tools/install_apply.ps1` | 설치: 빌드와 게임 모듈 폴더를 해시로 견줘 바뀔 파일 나열(읽기 전용), 백업 뒤 복사와 해시 확인 |
| `tools/wbmerge/` | txt 병합 도구와 10~18단계 생성기·시험. 구성은 `tools/wbmerge/README.md` |
| `tools/pctf/` | 9단계 PCTF 생성기·시험, 트리 명세 도구 |
| `build/`, `download/`, `backup/` | 빌드 산출물, 입력 압축, 백업(모두 git 제외) |

## 만들기와 시험

실행 환경은 Windows 11, PowerShell 7, Python 3.14(`py -I -X utf8`)다.

전체 빌드(입력 압축이 `download\`에 있어야 한다. 파일 이름과 출처는 `reports/`의 설치 정리 문서):

```powershell
pwsh -File tools\build_complete.ps1 -Dst build\<새 폴더>
```

8~18단계만 다시 만들기(입력은 `build\txt`와 `build\pandol_overlay`, 게임 모듈 폴더의 `module.ini`·`languages`·`Data`·`Resource`·`Textures`는 읽기만 한다. `build_complete.ps1`은 `-Dst`를 빼면 게임 모듈 폴더에 바로 만드니 꼭 준다):

```powershell
py -I -X utf8 tools\wbmerge\chain.py "<절대 경로의 새 폴더>" --compare "<비교할 모듈 txt 폴더>"
```

전체 시험(체인이 만든 폴더를 입력으로):

```bash
bash tools/wbmerge/runall.sh <로그 폴더> <체인 폴더>
```

묶음 밖 시험과 건수, 마지막 결과는 [docs/final/COMPLETION.md](docs/final/COMPLETION.md)에 있다.

## 설치와 복구

- 설치는 빌드 결과와 게임 모듈 폴더를 비교해 바뀐 파일만 복사한다(`tools\install_plan.ps1`로 목록을 보고 `tools\install_apply.ps1`로 백업·복사·해시 확인). 복사 전에 바뀔 파일의 지금 판을 `backup\<작업>_<날짜>`에 둔다. 체인이 만든 `module.ini`는 설치하지 않는다. 절차는 `HANDOFF.md` 2절, 백업·복구는 `docs/backup-rollback.md`.
- 뒤 단계를 설치한 뒤 저장한 세이브는 앞 빌드로 되돌릴 수 없다. 되돌릴 때는 설치 전 백업의 모듈 파일과 세이브를 함께 돌려놓는다.
- 게임 실행: `mb_warband_wse2_x64.exe --module "Prophesy of Pendor Complete" --no-intro`.

## 범위와 제한

- 싱글 플레이 전용이다. 멀티플레이에는 어떤 기능도 걸지 않았고, 치트 성격 기능은 싱글 플레이에서만 쓴다.
- 모드 파일을 재배포하지 않는다. 바탕 모드는 각 배포처에서 받는다.
- 알려진 한계와 미확인 항목은 `docs/FEATURES.md`와 `docs/final/COMPLETION.md`에 적었다.

## git

`main`은 릴리스 때 `develop`에서만 병합한다. 작업은 `develop`에서 `feat/*`·`fix/*`·`docs/*`·`chore/*` 브랜치를 만들어 하고 시험이 통과하면 `--no-ff`로 병합한다. 원격이 없어 푸시와 PR은 없다.

## 출처

- Prophesy of Pendor 3.9.5 (Steam Workshop): https://steamcommunity.com/sharedfiles/filedetails/?id=875202420
- 바탕 모드의 출처·버전과 설치 기록: `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md`
- 병합 방식: `reports/Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md`
