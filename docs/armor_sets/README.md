# Warband 기사단 장비 배포 정리 (제작·공방·복구)

Dec 18, 2026 · @claude, Codex

19개 기사단에 장갑·신발 228개를 추가하고 기존 불사조 2개의 외형을 갱신했다. PCTF 공용 파일 20개에서 1,627개 병종의 손과 발을 바꿨다. 기존 세이브와 자동 동기화 설정은 유지했다.

## 기준 정보

2026-12-18 한국어 오프라인 싱글. [Warband 1.174](https://store.steampowered.com/app/48700/) · [WSE2 x64 1.1.5.8](https://github.com/Ruslan-700/WSE2-Releases/releases/tag/v1.1.5.8) · [PoP 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) Complete v19 → a3 → c1 → B4 → F10 지면 safe → 불사조 b3 → 기사단 19세트.

| 문서 | 확인할 내용 |
| --- | --- |
| [최종 제작과 실사용 시험](<orders/Warband 기사단 재제작과 PCTF 시착 정리 (배정·검증·복구).md>) | 적용 범위, 착용 결과, 미확인 항목 |
| [승인 시안과 반사광](<orders/Warband 기사단별 전신 시안 정리 (재질·반사광·검토).md>) · [조합 194개](orders/order-pairs.csv) | 기사단별 추천안과 색상 근거 |
| [초기 조사](<Warband 갑옷 세트 작업 계획 정리 (장갑·그리브).md>) · [b3 진행](<Warband 갑옷 세트 진행 정리 (전수 조사·색상).md>) · [b3 시험](<Warband 갑옷 세트 테스트 정리 (장착·호환성).md>) | 최초 55개 세트 조사와 불사조 2835·2836 제작 이력 |
| [초기 23명 배정안](<pctf/Warband PCTF 불사조 군단 장비 정리 (배정·시착·복구).md>) | 현재의 등급별 배정으로 대체된 과거 계획 |

## 사전 준비

- 기준 백업은 `backup/orders_fit_2026-12-18/`이다. `module/`에 적용 전 b3 모듈 5,943개, `profile/WSE/Prophesy of Pendor Complete/`에 당시 공용 파일이 있어야 한다. `mod.json`과 `prof.json`은 당시 모듈과 프로필 해시다. b3 제작은 위 진행 문서를 따른다.
- 확인한 도구는 [Python 3.14](https://www.python.org/downloads/release/python-3143/), [Node.js 24.22.1](https://nodejs.org/en/download/archive/v24.22.1), [Playwright 1.62.1](https://www.npmjs.com/package/playwright/v/1.62.1)과 로컬 Chromium이다. Node가 `playwright`를 찾을 수 있어야 한다. 외부 위치의 설치본은 해당 `node_modules`를 `NODE_PATH`로 지정한다.
- 게임을 종료하고 현재 모듈과 사용자 폴더를 새 위치에 백업한다. 원본 모드 자산, 실사용 파일, 시안 그림과 시착 사진은 로컬에만 보관한다. `build/armor_sets/orders-live/index.html`은 이 PC에서 확인한 인게임 기록이다.

## 설치 순서

저장소 루트에서 새 출력 경로를 사용한다. 아래 명령은 실사용 경로에 쓰지 않는다. 기준 모듈이 다르거나 편성이 명세와 달라지면 원인을 대조한다. 검사를 생략하는 Python 최적화 옵션을 사용하지 않는다.

```powershell
$src = 'backup/orders_fit_2026-12-18'
$out = 'build/armor_sets/rebuild-orders'
py -I -B -X utf8 tools/wbmerge/order_armor/build.py $src $out
if ($LASTEXITCODE -ne 0) { throw '제작 실패' }
py -I -B -X utf8 tools/wbmerge/order_armor/verify.py $out
if ($LASTEXITCODE -ne 0) { throw '승인판 해시 또는 배정 불일치' }
```

1. 승인판과 같은 경우에만 진행한다. 출력 `module/`은 변경분 82개다. b3 사본에 경로를 유지해 합친 뒤 통합 검사와 요새 검사, 격리 시착을 진행한다. `check/`는 조립 중 텍스트 읽기용이므로 설치하지 않는다.
2. 실사용 대상이 백업과 같을 때만 모듈 변경분을 먼저 적용한다. 기존 8개가 바뀌고 74개가 추가된다. 다른 빌드의 모듈이나 세이브에 섞지 않는다.
3. 출력 `shared/`의 `pctfshared3.json`, `pctfshared4.json`, `pctfshared10.json`부터 `pctfshared27.json`까지 총 20개를 WSE의 해당 모듈 폴더에 적용한다. 목록과 비대상 파일은 유지한다. 자동 업데이트나 동기화 변경이 있으면 덮어쓰기 전에 다시 대조한다.
4. 실사용 파일을 `delta.json`, `shared.json`과 비교한다. 공방에서 불러오면 해당 세이브의 현재 트리·병종·프리셋·설정을 대체한다. 이번 p23 시험은 저장하지 않아 원래 편성이 남아 있다.

## 모드 구성

아이템은 3,065개다. 2834는 보석 주머니, 2835·2836은 기존 불사조 장비, 2837~3064는 19세트의 6등급별 손발이다. 공용 3번은 구형 불사조 31명, 4·10~27번은 파일마다 84명이다. 장비 수치와 접두사는 교체 전 병종 기준을 유지한다. 일반 빌드 및 기본 트리 생성기만 실행하면 이 추가 단계가 빠진다.

## 검증

- 두 번 재생성해 모듈 82개와 공용 20개가 실제 적용본과 각각 동일함을 SHA-256으로 검증했다. [재현 검사](../../tools/wbmerge/order_armor/verify.py)는 해시 외에 군단별 인원, 중복 Pool, 등급별 손발 쌍과 228개 전체 사용 여부를 확인한다.
- 실사용 모듈 6,017개, 프로필 83개가 예상 해시와 일치했다. 통합 검사 오류·경고 0건, 요새 통과. 격리 전신 20명, 추가 기마 4명과 보행·실내 시착, 실사용 불사조 군단 불러오기 및 공방 전체 검증 오류 0건을 확인했다.
- 구형 3번의 기존 요구치 경고 46건은 유지했다. 새 손발 요구 힘 부족은 0건이다. 전 병종 개별 전투와 신규 장비 저장·재로드는 미확인이다.

## 복구 방법

게임 종료 후 백업의 공용 20개부터 복구한다. 적용 뒤 사용자가 수정한 파일은 별도 보관한다. `delta.json` 중 `mod.json`에 없는 신규 74개는 격리하고 기존 8개는 b3 백업에서 복원한다. 모듈 5,943개와 프로필 83개를 대조한다. 새 장비를 저장한 세이브는 이전 모듈로 열지 않는다.

## 출처

- [인계](../../HANDOFF.md) · [문제 해결](../TROUBLESHOOTING.md) · [PCTF 명세](../../tools/pctf/trees/README.md)
- [제작기](../../tools/wbmerge/order_armor/build.py) · [배색](../../tools/wbmerge/order_armor/orders.json) · [재질 계산](../../tools/wbmerge/order_armor/paint.js) · [DDS 출력](../../tools/wbmerge/order_armor/bake.cjs)
