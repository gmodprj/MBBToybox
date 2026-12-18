# Warband F10 실사용 설치 정리 (지면·검증·복구)

Dec 18, 2026 · @claude, Codex

2026-12-18 · [Warband 1.174](https://store.steampowered.com/app/48700/) + [WSE2 1.1.5.8 x64](https://github.com/Ruslan-700/WSE2-Releases/releases/tag/v1.1.5.8) + [PoP 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) Complete v19, 한국어 오프라인 싱글, 셰이더 품질 2. B4에 지면 3번 방식 B안과 전장 전환 A안의 최종 후보 `repair/safe`를 설치했다.

## 기준 정보

- **결정** · 사용자가 격리판의 Enter 시작과 F10 종료·재진입을 확인한 뒤 실사용 설치와 병합을 지시했다. 앞선 설치 보류는 이 판에 한해 해제했다. [시험 문서](<Warband F10 지형 연속 표시 테스트 정리 (삼각형·셰이더).md>)의 미확인 조건과 성능 합격 기준은 그대로다.
- [c1 안정화](<../stability/Warband F10 진행 정리 (색원·방향·배치 유지).md>) → [B4 설정과 야영지](<../terrain/Warband 전장 지휘와 야영지 진행 정리 (지형·표식·설정·메뉴).md>) → [지면과 전장 버튼](<Warband F10 지면 추가 검증 정리 (얼굴·실측·전장 조작).md>). 지면 11행의 주 재질 11개와 혼합 3개를 별도 자원에 연결한다. 파일명의 snow는 초기 시험 이름이다.
- 대상은 Steam Warband의 `Modules/Prophesy of Pendor Complete` 하나다. 게임 루트·다른 모듈·공용 자원·세이브·키 설정은 설치 대상에서 제외했다. 격리판은 사용자 확인 종료 후 12:44:34 로그를 보관하고 B4로 되돌렸다. 5,937개 일치, 검사 오류·경고 0건.

## 준비

게임을 닫고 B4 실사용 모듈 5,937개와 프로필·설정 82개를 `backup/rtc_surface_safe_2026-12-18/`의 `module/`, `profile/`에 복사하고 SHA-256을 확인했다. `module.csv`, `profile.csv`, `reference.csv`, 설치 전 로그와 신규 파일 목록 `absent.txt`를 함께 보관했다. 같은 백업의 `safe/`는 재설치용 복제본이다.

## 설치

검증한 로컬 `build/rtc_surface/wse_b3/repair/safe/manifest.csv`의 SHA-256은 `f7ebcf57eabc3976fdc7ec53a6bd596ecabccfb4b053c8da4e48c7bf7212b0cb`다. [설치 도구](../../../tools/wbmerge/rtc_surface.py)는 B4 원본과 백업, 후보를 먼저 대조하고 상대 경로 8개만 적용한다. 명세 자체는 복사하지 않는다.

| 구분 | 파일 | 설치 후 SHA-256 앞 12자리 |
| --- | --- | --- |
| 교체 | Data/ground_specs.txt | 144c03f41a81 |
| 교체 | module.ini | 883ca93ae645 |
| 교체 | presentations.txt | 45b6a3996f33 |
| 교체 | quick_strings.txt | 63e5a881351f |
| 교체 | mission_templates.txt | 762662436d49 |
| 추가 | mb_wse2_3_0.fxo | ed726155294d |
| 추가 | Resource/rtc_snow_probe.brf | 71ebfbb97e0e |
| 추가 | wse2_shaders.ini | 2ff24be42efb |

## 구성

- 야영지 → 설정과 규칙 → 펜도르 설정 → 전장 지휘에서 병사 색원 시작 높이, 지형 시작 높이, 간격과 농도를 정한다. 색원은 기본 150 m, 지형은 기본 80 m부터다. 전장에서는 등고선과 높이색 두 버튼만 따로 전환한다. 전투 시작 버튼도 같은 양식이다. 설정 파일은 유지했다.
- [27단계](../../../tools/wbmerge/camp_layout.py)까지는 B4다. 지면판은 별도 단계다. 일반 빌드로 현 설치본을 덮으면 지면 자원과 화면이 서로 다른 판이 된다. 새 출력 폴더에서 빌드한다. 기존 설치 도구는 이 판의 module.ini와 신규 효과를 모두 비교하지 못한다.
- **재생성** · 저장소 루트에서 새 출력 경로를 쓴다. 아래는 이번에 검증한 로컬 중간 입력 `fx2`와 `face`를 사용하는 방법이다. 두 폴더, B4 원본, 게임·효과 파일, 컴파일러와 세이브는 공개 저장소에 포함하지 않는다. 공개 소스만 내려받아 전 과정을 자동 생성하는 단계는 남았다.

```powershell
$bk = 'backup/rtc_surface_safe_2026-12-18'
$dir = 'tools/wbmerge/surface'
$fx = 'build/rtc_surface/rebuild-fx'
$out = 'build/rtc_surface/rebuild-safe'
py -I -X utf8 "$dir/effect.py" "$bk/fx2" $fx
if ($LASTEXITCODE) { throw 'effect' }
$v='build/rtc_surface/wse_b1'
$compiler="$v/release/fxc.exe"; $dll="$v/release/D3Dcompiler_47.dll"
if((Get-FileHash $compiler).Hash -ne '519975ad930b9fc4f544a9b63454ea17e0cf399586e5d022aa0cf2c5303c44b0' -or (Get-FileHash $dll).Hash -ne '61dd8e1f6f0cc0c14e57371843c086674b3b7ca5db05381bb42e026c3fdd8686'){throw 'tool'}
& $compiler /D SHADER_MODEL_3 /T fx_2_0 /Fo "$fx/mb_wse2_3_0.fxo" "$fx/mbsrc.fx" *> "$fx/fxc.log"
if($LASTEXITCODE){throw 'fxc'}
py -I -X utf8 "$dir/package.py" "$bk/module" "$bk/face" "$fx/mb_wse2_3_0.fxo" $out
if ($LASTEXITCODE) { throw 'package' }
py -I -X utf8 "$dir/verify.py" "$bk/module" $out
if ($LASTEXITCODE) { throw 'verify' }
```

## 검증

| 항목 | 근거와 판정 |
| --- | --- |
| 설치 전후 | 복사본에서 설치 → 복구 → B4 재검사 통과. 실사용은 설치 직후와 게임 종료 후 각각 5,940개 일치. 엔진 5개, 세이브 포함 사용자 파일 82개 차이 0. 모듈 검사 오류·경고 0건. |
| 실사용 p23 | 12:53:19 모듈 전용 효과 선택, 연결표 47 승인·11 거부·사용 불가 0, 12:53:23 rtc_snow_probe 로드. 12:54:05 불러오기 후 월드맵 진입, 12:54:19 무저장 종료. 기존 실사용 로그 경고 1,238건과 비교해 1,235건 중 새 경고 0건. SCRIPT ERROR·invalid opcode·EXCEPTION 및 D3D9 오류 0건. 실사용 전투는 이번 확인 범위 밖이다. |
| 재생성 | Windows SDK FXC 10.1의 효과 해시는 bdf8580d7f85로 시작해 제외했다. 동봉 FXC 6.3.9600.16384와 해당 DLL로 재생성한 8개와 명세가 설치 후보와 일치했다. 원 후보와 재생성본의 버튼·명령·상태 초기화 검사 및 빌드 도구 시험을 통과했다. |
| 남은 검증 | 67건 전체 통과는 B4 기준이다. 최종판의 전체 회귀, 실키 10회, 실제 사망·관전, 공성 양측, 빠른 이동의 색원 정합, 다른 품질·조명의 광택과 피복, 미지원 환경, 프레임 시간 p95는 미판정이다. 항목별 기준은 [시험 잔여 목록](<Warband F10 지형 연속 표시 테스트 정리 (삼각형·셰이더).md>)에 유지했다. |

## 복구 방법

게임과 런처를 닫고 저장소 루트에서 실행한다. 아래 첫 명령은 설치판 해시가 일치할 때만 기존 5개를 B4로 복구하고 추가 3개를 백업 아래 새 `rtc-removed-*` 폴더로 옮긴다. 설치와 무관한 변경이 있으면 원인을 먼저 확인한다. 이전 `install-b4` 백업은 c1이므로 이 단계에서 쓰지 않는다.

```powershell
$bk = 'backup/rtc_surface_safe_2026-12-18'
$mod = 'E:/SteamLibrary/steamapps/common/MountBlade Warband/Modules/Prophesy of Pendor Complete'
py -I -X utf8 tools/wbmerge/rtc_surface.py restore $mod "$bk/safe" "$bk/module"
if ($LASTEXITCODE) { throw 'restore' }
py -I -X utf8 tools/wbmerge/rtc_surface.py check $mod "$bk/safe" "$bk/module"
if ($LASTEXITCODE) { throw 'check' }
```

복구 후 전체 파일 목록과 SHA-256을 `module.csv`와 비교한다. B4에서 다시 적용할 때만 같은 인수에 `install`을 사용한다. 설정·세이브는 일괄 복구하지 않는다. 클라우드 동기화가 개입하면 로컬 파일과 시각을 먼저 비교한다.

## 출처

- [지면 계획](<Warband F10 지형 연속 표시 작업 계획 정리 (삼각형·셰이더).md>) · [진행](<Warband F10 지형 연속 표시 진행 정리 (삼각형·셰이더).md>) · [공개 효과 v1.1.5.5](https://github.com/Ruslan-700/WSE2_Shader_Patch/tree/v1.1.5.5)
- [효과 보정](../../../tools/wbmerge/surface/effect.py) · [화면과 패키지](../../../tools/wbmerge/surface/package.py) · [검증](../../../tools/wbmerge/surface/verify.py)
- 로컬 `build/rtc_surface/wse_b3/repair/`의 `manual-user.log`, `manual-end.txt`, `release-b4.log`, `release-installed.log`, `release-final.log`, `release-validate.log`, `production.log`, `production-d3d9.log`, `release-warnings.log`, `release-tools.log`, `repack.log`. 격리 로그는 모듈 경로가 달라 경고 비교 기준을 실사용 직전 로그로 고정했다.
