# Mount & Blade Warband PoP PCTF Phase 1 Core 정리 (Pool·저장·검증)

Nov 23, 2026 · @claude

`Prophesy of Pendor Complete`에 커스텀 병종의 기반인 Pool 270개, 중앙 데이터 표, 검증, 로드 시 재적용을 설치했다. 새 게임에서 초기화부터 게임 재실행 후 복원까지 통과했고, **PCTF 도입 전 세이브에서의 동작만 남았다.**

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 빌드 | Warband 1.174 (Steam) |
| 로더·프레임워크 | WSE2 x64, 버전 미확인 |
| 대상 모듈 | `Prophesy of Pendor Complete` |
| 필요 런타임 | Python 3 (`py -I -X utf8`) |
| 기준일 | 2026-11-23 |

- 작업 유형: 설치·구성(유형 C). 싱글 플레이 전용이며, Complete 기반 결과물은 개인용이다.
- 패치: `tools/pctf/core_patch.py`, 논리 시험: `tools/pctf/test_core.py`
- 변경 파일: `troops.txt`, `scripts.txt`, `menus.txt`, `quick_strings.txt`

## 준비

- 입력은 PCTF가 적용되지 않은 모듈이어야 한다. 현재 기준본은 `backup\pctf_proto_2026-11-23\module`이다.
- 패치는 출력 폴더에만 쓰며, 이미 PCTF가 있는 입력은 거부한다.

```powershell
py -I -X utf8 tools\pctf\test_core.py
```

```powershell
py -I -X utf8 tools\pctf\core_patch.py "backup\pctf_proto_2026-11-23\module" "build\pctf_core"
```

## 설치 내용

| 항목 | 변경 |
| --- | --- |
| 병종 | 1,209개에서 1,750개 |
| 데이터 병종 | `trp_pctf_data_0` 1개 |
| Pool | 트리 8개 x 31노드(1-2-4-8-16) 248개 + 예비 22개 |
| 이름 보관 영웅 | Pool 병종마다 1개, 270개 |
| 스크립트 | 801개에서 810개(`pctf_*` 8개, `wse_savegame_loaded`) |
| 메뉴 | `menu_pctf_main` 추가, 캠프 행동 메뉴 옵션 11개에서 12개 |

## 구성

데이터 병종의 슬롯 표:

| 슬롯 | 내용 |
| --- | --- |
| 0~7 | 식별값, 버전, 사용 여부, 트리 수, Pool 수, 검증 상태, 오류 수, 로드 횟수 |
| 20~83 | 트리 8개, 트리당 8칸(상태, Root, 노드 수) |
| 100~4419 | Pool 270개, 병종당 16칸(편집 여부, 트리, 노드, 장비 10칸) |

- Pool 병종 자체에는 슬롯을 쓰지 않는다. 슬롯 배열이 0번부터 통째로 저장되어 높은 번호를 쓰면 병종마다 약 8KB가 늘기 때문이다.
- 장비는 품목 번호 + 1로 저장한다. 0은 빈 칸이다.
- 로드 순서: 초기화 확인 → 검증 → 오류가 있으면 PCTF만 비활성화 → 오류가 없으면 이름과 장비 재적용.
- 트리 모양은 컴파일 때 고정된다. 게임 안에서 승급 대상을 쓰는 연산이 없기 때문이다.

## 검증

| 시험 | 결과 | 근거 |
| --- | --- | --- |
| 논리 시험 | 통과 | `test_core.py` |
| 정적 검증 | 오류 0, 경고 0 | `validate.py` |
| TC-001 초기화 | 통과 | 새 게임 화면 |
| TC-002 Pool 접근 | 통과 | `트리 8 / Pool 270 / 오류 0` |
| TC-003 초기화·Reset | 통과 | `오류 0 / 편집 0` |
| TC-004 복원 | 통과 | 22:09 재실행, 22:12 `sg01` 로드, `공방 시험병 / 편집 1 / 사슬 버니 / 사슬 쇼스 / 로드 2` |
| TC-005 오류 데이터 | 통과 | `오류 1` |
| TC-006 PCTF 비활성 | 부분 통과 | `사용 0` 표시까지 확인. 끈 상태의 장기 진행은 미확인 |

미확인:

- PCTF 도입 전 세이브를 Core 설치 상태에서 불러오는 경우
- 편집한 Pool 병종의 전투 착용(시험 패치에서는 사용자 확인)
- 메모리 사용량, 장기 진행, 세이브 크기의 장기 변화

## 복구 방법

게임을 끈 뒤 `backup\pctf_proto_2026-11-23\module`의 `troops.txt`, `scripts.txt`, `menus.txt`, `quick_strings.txt`, `presentations.txt`를 Complete로 되돌린다. Core 상태에서 만든 세이브(`sg01`)는 복구 후 불러오지 않는다. 시험 전 세이브는 같은 백업의 `Savegames`에 있다.

## 출처

- 로컬: Complete 컴파일 txt, `WSE2 SDK\header_operations_addon.py`, `WSE2 SDK\module_scripts_addon.py`, `rgl_log.txt`
- [Vetrogor/wreck – GitHub](https://github.com/Vetrogor/wreck) (커밋 `027c968`의 연산·병종 헤더)
- [WSE2 Releases – GitHub](https://github.com/Ruslan-700/WSE2-Releases)
