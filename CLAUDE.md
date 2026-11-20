# MBB Toybox

Mount & Blade: Warband 모드 구성 작업 기록 저장소.

- 게임: `E:\SteamLibrary\steamapps\common\MountBlade Warband` (1.174, Steam)
- 실행 모듈: `Modules\Prophesy of Pendor Custom` (워크숍 PoP 3.9.5 사본, 875202420)
- 적용 내역·복원 방법: `INSTALL_LOG.md`
- `download/`(받은 압축 파일), `backup/`(덮어쓴 원본)은 git 추적 제외.

## Git 브랜치 전략
- `main` 보호: 직접 커밋·푸시 금지. 릴리스 시 `develop` → `main` PR로만 반영.
- 작업 브랜치(`feat/*`, `fix/*`, `chore/*`, `docs/*`)는 `develop`에서 분기 → `develop`으로 PR.
- 머지는 기본 merge commit.
