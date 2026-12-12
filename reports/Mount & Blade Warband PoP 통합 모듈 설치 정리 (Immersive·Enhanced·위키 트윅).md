# Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅)

Nov 20, 2026 · @claude

Prophesy of Pendor 3.9.5에 Immersive Pendor 0.45b(+Al-Aziz)와 Pendor Enhanced 1.0, 비공식 패치의 위키 트윅 11개를 이름 기반 3-way 병합으로 합친 단일 모듈 `Prophesy of Pendor Complete`의 설치·구성 기록이다. 정적 검증 오류 0, 의미 보존 테스트 통과(스크립트 737·대화 4.1천 레코드), 게임 실행 검증은 사용자 확인 대기.

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 빌드 | Mount & Blade: Warband 1.174 (Steam, 로컬 `rgl_log.txt`) |
| 기반 모드 | [Prophesy of Pendor 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) (Workshop 875202420, 2020-03-12) |
| 로더·프레임워크 | 없음(엔진 기본 모듈 방식). WSE2 미사용 |
| 빌드 도구 | 저장소 `tools/build_complete.ps1` + `tools/wbmerge/` (Python 3.14, `py -I -X utf8`) |
| 결과 모듈 | `E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete` (파일 4.4천 개, 1.2천 MB) |
| 기준일 | 2026-11-20 |

## 사전 준비

- 런타임: 게임은 추가 런타임 없음. 빌드 도구는 Python 3, PowerShell 7, Windows 기본 `tar`.
- 입력 파일(사용자가 직접 받아 `download\`에 둔 것, 재배포하지 않음):

| 모드 | 버전 | 다운로드 | 내용 |
| --- | --- | --- | --- |
| [The Complete Arsenal of Al-Aziz](https://www.nexusmods.com/mbwarband/mods/6315) | 1.5 | 미확인 | 룬 장비 78종. Immersive 필수 기반 |
| [Immersive Pendor](https://www.nexusmods.com/mbwarband/mods/6794) | 0.45b (2026-10-17) | 미확인 | 외교 확장·동료 퀘스트·이벤트·Freelancer·병종 재조정 |
| [Pendor Enhanced](https://github.com/SlyCrackz/Pendor-Enhanced/releases) | 1.0 (2024-03-16) | 미확인 | 위키 트윅 묶음 + 지형·스카이박스·셰이더 |
| [Prophesy of Pendor Unofficial Patch](https://www.nexusmods.com/mbwarband/mods/6693) | 2.2 | 미확인 | 휘파람 소리 파일만 사용(트윅은 위키 지침으로 이식) |
| [PoP Optimized Textures](https://www.nexusmods.com/mbwarband/mods/6208) | 3.5 | 미확인 | PoP 텍스처 최적화 |

- 백업: 이번 빌드는 새 폴더 하나만 만들고 기존 파일을 덮어쓰지 않는다. 게임 본체의 이전 변경 2건은 아래 "복구 방법"에 있다.

## 설치 순서

1. `download\`에 위 압축 파일 5개를 둔다(파일명은 Nexus·GitHub 받은 이름 그대로).
2. 저장소 루트에서 `pwsh -File tools\build_complete.ps1` 실행. 단계별로 자동 진행하며 검증 실패 시 멈춘다.
   1. 압축 해제 → `build\src\`
   2. I 조립(`build\I`): 원본 → 영문 폰트(`_README_POP\OPTIONAL_FONT_ENG`) → 최적화 텍스처 → Al-Aziz → Immersive(공식 순서)
   3. U 조립(`build\U`): 원본 → 폰트 → 최적화 텍스처 → Enhanced → 위키 트윅 11개(`tools\port.ps1`) → 휘파람 소리
   4. txt 3-way 병합(`merge.py`): 원본(B) 기준, I 우선
   5. 정적 검증(`validate.py`) + 의미 보존 테스트(`test_semantic.py`)
   6. 모듈 조립(`assets.py`): I 자산 + U 자산 3-way + 병합 txt + `module.ini` 3-way
   7. 최종 검증 + `module.ini` 리소스 참조 확인
3. 런처에서 **Prophesy of Pendor Complete** 선택 → **새 게임**.

## 모드 구성

구성 원칙: 병종 밸런스는 Immersive(사용자 선택), 양쪽이 같은 레코드를 다르게 바꾸면 Immersive, 같은 기능을 양쪽이 따로 구현했으면 Immersive 구현만 사용.

| 출처 | 포함 내용 | 제외·변경 |
| --- | --- | --- |
| Immersive Pendor + Al-Aziz | 전체(외교, 퀘스트, 이벤트, Freelancer, 병종 1.2천, 아이템 1.7천, 경호원, 둔기 명령 개편 등) | — |
| Pendor Enhanced | 기사단 개편, 원격 영지 개선, 영주 장비 열람, 동적 재배치·재무장, 웅크리기·창 버티기, WFAS 고급 대형, 공성 수비대 돌격 금지, 지형·스카이박스·셰이더(신규 자산 90, 변경 77) | 둔기 명령 개편(Immersive와 중복), 경호원 트리거(중복), 미로드 원격 영지개선 진입 대화, `troops.txt`의 가축 속도 2줄(병종 파일은 Immersive) |
| 위키 트윅(비공식 패치 대응) | 1j, 2d(Kailin 말 훈련), 2q, 8d(H 휘파람), 8j, 8k, 15p(민간인 복장), 16l(경호원 — 최종은 Immersive 것), 21b, 21h, 21m | 9g·2t(Enhanced 구조와 상호 배타) |
| Improved troop trees | 제외(Immersive 병종 선택) | — |

진짜 충돌 8건(I 채택): 포로 수용량 공식, 식량 저장 한도, 공성 궁수 배치, 전리품 포로 처리, 영지 개선 기간, 마상시합 보상 2건, 세력표 한 칸(표기 차이). 상세는 `tools\wbmerge\logs\merge_log.json`(2026-12-12부터 git 추적 제외, 로컬에만 있음).

`module.ini`: Immersive 설정 기준 + Enhanced의 `can_crouch = 1`, `use_advanced_formation = 1`, 나무·풀 메시 모듈판. `missile_damage_speed_power = 1.2`(원본 값 유지).

작업 기록:

| 순서 | 대상 | 버전 | 작업 | 위치 | 결과 |
| --- | --- | --- | --- | --- | --- |
| 1 | 입력 압축 5개 | 위 표 | 해제 | `build\src` | OK |
| 2 | I 조립 | 0.45b + Al-Aziz 1.5 | 조립 | `build\I` | OK |
| 3 | U 조립 + 트윅 11 | Enhanced 1.0 | 조립·이식 | `build\U` | 위치 검사 전부 통과 |
| 4 | txt 병합 | — | 3-way | `build\txt` | 충돌 8(I), 중복·제외 24 |
| 5 | 정적·의미 검증 | — | 검사 | `build\txt` | 오류 0, 경고 0, 의미 불일치 0 |
| 6 | 모듈 조립 | — | 생성 | `Modules\Prophesy of Pendor Complete` | 리소스 누락 0 |
| 7 | 게임 실행 | — | 실행·로그 | `rgl_log.txt` | **사용자 확인 대기** |

## 검증

| 항목 | 방법 | 결과 |
| --- | --- | --- |
| 정적 구조 | `validate.py`: 헤더 수, 태그·무태그 ID 범위, `call_script`, 화자 필드, 대화 상태 도달성 | 오류 0, 경고 0 |
| 의미 보존 | `test_semantic.py`: 한쪽만 바꾼 레코드가 결과에서 그 입력과 같은 의미인지 | 스크립트 U 15·I 31·무변경 691, 대화 U 21·I 112·무변경 4.0천 전부 일치 |
| 병합기 회귀 | `test_identity.py`: B·B·B=B, I·B·B=I, I·I·B=I | 34파일 불일치 0 |
| 리소스 | `module.ini`의 `load_resource`/`load_mod_resource` 대상 brf 존재 | 누락 0 |
| 게임 실행 | 새 게임 → 전투·마을·외교 대화 → 종료 후 `rgl_log.txt` | 미확인(사용자 실행 필요) |
| 핵심 기능 | H 휘파람, 캠프 → "Set civilian outfit", 병참관 Kailin 말 훈련, 재상 외교 메뉴 | 미확인 |
| 세이브 | 새 게임 전용(기존 세이브 비호환) | 해당 없음 |

## 자주 나오는 문제

| 증상 | 원인과 해결 |
| --- | --- |
| `rgl_log.txt`에 전투 기록이 없음 | 로그는 게임을 **종료할 때** 기록됨. 종료 후 확인 |
| `get_object failed for body: bo_tree_*`, `bo_rock_g` | Enhanced의 나무 교체로 충돌체 누락 → 일부 나무·바위 통과. 미해결(게임 진행엔 지장 없음) |
| `get_object failed for texture: flying_bullet` | Immersive 화기 리소스의 텍스처 미동봉(외형 문제). 미해결 |
| `UNABLE TO MAP ... CODE` 10줄 | 원본 PoP와 동일, 무시 |
| 물 위에 소 텍스처 | 본체 `TexturesHD` — 현재 `TexturesHD_backup`으로 비활성화됨. Steam 무결성 검사 시 복원될 수 있음 |
| 빌드 재실행 시 "대상 모듈 폴더가 이미 있음" | 의도된 보호. 기존 모듈을 지운 뒤 재실행 |

## 복구 방법

- 이번 빌드 되돌리기: `Modules\Prophesy of Pendor Complete` 폴더 삭제(다른 파일은 바꾸지 않음). 워크숍 원본은 그대로.
- 다시 만들기: `pwsh -File tools\build_complete.ps1`(같은 입력이면 같은 txt — 해시 목록 `tools\wbmerge\logs\complete_txt_sha256.txt`).
- 게임 본체의 이전 변경(이번 빌드와 무관, 2026-11-20 이전 작업):
  - `TexturesHD` → `TexturesHD_backup` 이름 변경: 원래 이름으로 바꾸면 복구.
  - 본체 `Textures`에 Native 최적화 텍스처 적용: 원본 259개가 `backup\native_optimized_textures\`에 있음. 그 내용을 `Textures\`로 다시 복사하면 복구.
- 자동 업데이트: 워크숍 PoP가 갱신되면 입력이 바뀌므로 빌드를 다시 돌려야 한다. Steam 무결성 검사는 본체 `Textures`·`TexturesHD`를 되돌릴 수 있다.
- 공유 금지: Immersive README(2026-11-19)는 허락 없는 재사용·재업로드를 금지 — 이 모듈은 개인용이다.

## 출처

- [Prophesy of Pendor 3.9.5 – Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420)
- [The Complete Arsenal of Al-Aziz – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6315)
- [Immersive Pendor – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6794)
- [Immersive-Pendor-Beta README – GitHub](https://github.com/aroktherevenger/Immersive-Pendor-Beta)
- [SlyCrackz/Pendor-Enhanced – GitHub](https://github.com/SlyCrackz/Pendor-Enhanced)
- [Prophesy of Pendor Unofficial Patch – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6693)
- [Prophesy of Pendor – Optimized Textures – Nexus Mods](https://www.nexusmods.com/mbwarband/mods/6208)
- [Tweaks – Prophesy of Pendor Wiki](https://pop3.fandom.com/wiki/Tweaks)
- [Vetrogor/wreck – GitHub](https://github.com/Vetrogor/wreck) (연산 시그니처 근거, MIT)
- 로컬: `reports/Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md`, `tools/wbmerge/logs/`
