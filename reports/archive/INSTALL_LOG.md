# PoP 3.9.5 모드 적용 기록

> **2026-11-20 현재 이 문서의 모듈(Custom·Immersive·Enhanced·Unified·Complete)은 모두 삭제됨.**
> 현재 구성은 `reports/Mount & Blade Warband PoP 통합 모듈 설치 정리 (Immersive·Enhanced·위키 트윅).md`와 루트 `HANDOFF.md` 참고
> (`tools/build_complete.ps1`로 단일 모듈 재생성, 병합 도구 보완판). 아래는 이전 작업 기록이며,
> 이전 Complete 빌드에는 중복 이름 레코드 덮어쓰기·무태그 ID 미처리 결함이 있었다.

적용일: 2026-11-20 · Warband 1.174 (Steam)

## 실행 모듈
- `Modules\Prophesy of Pendor Custom` — 워크숍 PoP(875202420) 사본. 런처에서 이 폴더를 선택한다.
- 워크숍 원본은 손대지 않음(Steam 업데이트/검증 영향 없음).

## 적용 내용
| 순서 | 항목 | 대상 | 결과 |
|---|---|---|---|
| 1 | OPTIONAL_FONT_ENG (PoP 동봉) | 사본 `Data\font_data.xml`, `Textures\font.dds` | 신규 추가(순정 PoP에는 해당 파일 없음 — 삭제하면 원복) |
| 2 | TexturesHD 비활성화 (PoP 알려진 버그 대응) | 본체 `TexturesHD` → `TexturesHD_backup` 이름 변경 | 삭제 없음 |
| 3 | Unofficial Patch v2.2 (Nexus 6693, 압축 내부 폴더명은 v2.1) | 사본 모듈 | 교체 18, 신규 1(`Sounds\horse_whistle.ogg`) |
| 4 | PoP Optimized Textures v3.5 (Nexus 6208) | 사본 `Textures` | 교체 1447 |
| 5 | M&B Warband Optimized Textures v1.0 (Nexus 6207, 저해상도 팩) | 본체 `Textures` — **모든 모듈에 영향** | 교체 259 |

모든 복사본은 SHA-256 해시로 원본과 일치함을 확인함.

## B안 — `Modules\Prophesy of Pendor Immersive` (시스템·외교 중심)
워크숍 원본에서 새로 복사(파일 4219개). 적용 순서는 Immersive README 지정 순서.

| 순서 | 항목 | 결과 |
|---|---|---|
| 1 | OPTIONAL_FONT_ENG | 신규 2 |
| 2 | PoP Optimized Textures v3.5 (Nexus 6208) | 교체 1447 |
| 3 | The Complete Arsenal of Al-Aziz v1.5 (Nexus 6315) — 필수 기반 | 교체 5, 신규 20 |
| 4 | Immersive Pendor 0.45b (Nexus 6794, 베타) — 항상 마지막 | 교체 25, 신규 29 |

- 외교(교역 협정·전쟁/강화 청원·영지 반환·왕 몸값 강화), 동료 퀘스트, 월드맵 이벤트 30종, Freelancer, QoL.
- 비공식 패치(A안)는 포함하지 않음 — 스크립트 파일이 충돌.

## C안 — `Modules\Prophesy of Pendor Enhanced` (장비·병종·트윅 중심)
워크숍 원본에서 새로 복사(파일 4219개).

| 순서 | 항목 | 결과 |
|---|---|---|
| 1 | OPTIONAL_FONT_ENG | 신규 2 |
| 2 | PoP Optimized Textures v3.5 | 교체 1447 |
| 3 | Pendor Enhanced v1.0 (GitHub SlyCrackz/Pendor-Enhanced 릴리스 `Pendor-Enhanced-Tweaks.7z`, Nexus 6594와 동일) | 교체 99, 신규 109 |
| 4 | Improved troop trees v1.1 (Nexus 6654) | 교체 9 |

- Al-Aziz 장비·KO 개편·위키 트윅·HD 스카이박스·셰이더 포함. module.ini에서 웅크리기/고급 대형 활성화.
- 병종 트리: 보병 강화, 궁수 약화(`missile_damage_speed_power` 1.2 → 1.8).

## 통합 — `Modules\Prophesy of Pendor Unified` (C안 + A안 전용 기능)
C안(`Enhanced` 모듈, 파일 4330개)을 복사한 뒤, A안 비공식 패치에만 있던 기능을 PoP 위키 Tweaks(3.9.5.1 기준 txt 지침)로 이식.

비교 근거: A안이 바꾼 스크립트 13개 중 11개는 C안에도 있고 9개는 코드 동일(둘 다 같은 위키 트윅 사용).

| 트윅 | 내용 | 결과 |
|---|---|---|
| 1j | 스폰 목격 보고 비용 500 → 200 (A안 값) | 적용 |
| 2d | 병참관 Kailin 말 훈련 | 적용 (변수 5·퀵스트링 4·대화상태 10·대화 19줄) |
| 2q | 기사단 승급 보상 누락 수정 | 적용 |
| 8d | H키 말 부르기 | 적용 (`Sounds\horse_whistle.ogg`는 A안에서 복사) |
| 8j | 마을 습격 시 농민·도적 생성 위치 교체 | 적용 |
| 8k | 영주와 싸울 때 마을 장면 비활성화 | 적용 |
| 15p | 성 안 민간인 복장 (캠프 → 행동 → Set civilian outfit) | 적용 (메뉴·스크립트·트리거·퀵스트링 2) |
| 16l | 장면 내 경호원 동료 (통솔 3당 1명, 최대 4 — A안 값) | 적용 |
| 21b | 행운 감소 제거 | 적용 |
| 21h | 말 탄 상대와 말 위에서 대화 | 적용 |
| 21m | 아레나·선술집 효과음 지속 버그 수정 | 적용 |
| 9g | 공성 방어 원거리병 분산 | **제외** — Enhanced가 같은 스크립트에 재배치 로직을 넣어 둠(위키: 해당 스크립트를 건드리는 다른 트윅과 상호 배타) |
| 2t | 기사단 하사관 훈련 | **제외** — Enhanced의 KO 업그레이드 개편이 같은 대화 줄을 다른 구조로 교체(대상 줄 일부 없음) |

번호 재매핑(Unified 기준 목록 끝에 추가): 변수 1452–1457, 퀵스트링 3141–3146, 스크립트 `set_civilian_items` 758, 대화상태 1886–1895, 메뉴 319, 사운드 639.

검증:
- 모든 대상 위치가 정확히 1곳(또는 지침 개수)일 때만 적용하는 엔진(`tools\port.ps1`)으로 적용.
- 새 항목의 실제 인덱스 ↔ 코드 내 ID 사용 횟수가 위키 명시 개수와 일치.
- A안의 같은 트윅 코드와 ID 정규화 후 구조 비교: 차이 0.
- 원본: `backup\U_unofficial_port\` (교체 전 txt 9개), 신규 파일 목록 `added_files.txt`.

알려진 상위 문제(손대지 않음): Pendor Enhanced 배포본 `conversation.txt`가 헤더(4303)보다 5줄 많음 — 끝의 "원격 영지 개선" 대화 5줄은 원래부터 로드되지 않으며, 그중 1줄은 대화상태 번호가 잘못됨. 이식 후에도 같은 상태 유지(헤더 4322).

`tools\*.ps1`은 기록용이며, 위키 덤프·임시 폴더 경로를 참조하므로 그대로 재실행되지는 않음.

## 최종 통합 — `Modules\Prophesy of Pendor Complete` (Immersive + Unified, 병종은 Immersive)
기존 4개 모듈은 그대로 두고 새로 조립. 도구: `tools\wbmerge\` (Python 3, `py -I -X utf8`).

입력
- **I(우선)**: `Prophesy of Pendor Immersive` (원본 + 폰트 + 최적화 텍스처 + Al-Aziz + Immersive 0.45b)
- **U**: 원본 + **순수 Pendor Enhanced** + A안 트윅 11개(`tools\port.ps1`). Improved troop trees는 제외 —
  병종 외에도 아이템 238·재상 대화 7·파티템플릿·`game_start` 등 자기 병종 설계용 변경을 함께 해서, Immersive 병종과 엇갈림.

방식 (`merge.py`)
- 모든 레코드의 ID 피연산자를 **이름 기반 심볼**로 바꿔 원본 대비 3-way 병합 → 통합 번호로 재인코딩.
- I 레코드는 변경이 없으면 원문 그대로 보존. U 전용 신규 항목은 목록 끝에 추가(변수 5, 퀵스트링 7, 스크립트 1, 메뉴 1, 사운드 1, 대화상태 11).
- 트리거 목록은 원본 트리거와 유사도로 짝지은 뒤 트리거 단위 병합(위치 이동으로 인한 중복 방지).
- 진짜 충돌 8건은 I 채택: 포로 수용량 공식, 식량 저장 한도, 공성 궁수 배치(I는 위키 9g 적용본), 전리품 포로 처리, 영지 개선 기간, 마상시합 보상 2건, 세력표 한 칸(표기 차이).
- 중복 기능 제거(I 채택): 경호원 트리거(I에 자체 구현 존재, 6개 섹션), 단순 트리거 1개.
- 제외: Enhanced '둔기만 사용' 명령 개편 일체(Immersive가 같은 명령을 자체 개편) — `weapon_order`/`switch_weapon`/`blunt_weapons_order`와 이를 쓰는 트리거·전투 UI 변경. Enhanced 미로드 '원격 영지개선' 대화 진입 줄.
- 자산(`assets.py`): I 모듈 복사 후 Enhanced 쪽 신규 90·변경 77 반영, 양쪽 변경 3개(main.bmp, ui.csv, ACOK_other.brf)는 I.
- module.ini: 원본/I/순수 Enhanced 3-way. 웅크리기·고급 대형 ON, 나무·풀 메시 모듈판, `missile_damage_speed_power` 1.2 유지.

들어간 것 요약
- Immersive 전부: 외교 확장, 동료 퀘스트, 월드맵 이벤트, Freelancer, QoL, 신규 병종 6·아이템 13(화기·크라켄 갑옷 등), Immersive 병종 밸런스.
- Enhanced: 기사단 개편, 원격 영지 개선 건설, 영주 장비 열람, 동적 재배치·재무장, 웅크리기·창 버티기, WFAS 고급 대형, 공성 수비대 돌격 금지, HD 스카이박스·지형·셰이더 등.
- A안 트윅: Kailin 말 훈련, H 휘파람, 민간인 복장, 효과음 버그 수정, 기사단 승급 보상, 말 위 대화, 행운 감소 제거, 마을 습격 위치, 영주전 마을 장면 끄기 등(경호원은 Immersive 것 사용).

검증
- `validate.py`: 헤더 수, 모든 ID 피연산자 범위, `call_script` 대상, 대화상태 범위·막다른 상태 → 오류 0.
- module.ini 리소스 참조 누락 0. 사운드 파일 누락 8개는 원본 PoP와 동일(기존 문제).
- 로그: `tools\wbmerge\logs\` (merge_log.json, assets_log.json, module.ini.merged).
- 게임 실행 테스트는 아직 안 함. **새 게임 전용.**

## 공통 검증
- 모든 복사본 SHA-256 일치.
- 세 모듈 모두 module.ini의 `load_mod_resource`/`load_resource`가 가리키는 `.brf` 누락 0.
- B·C안은 **새 게임 전용**(세이브 비호환).

## 백업 / 복원
- 덮어쓴 원본 파일: `backup\<항목>\` (상대 경로 유지, 약 868MB)
- 새로 추가된 파일 목록: `backup\*_added_files.txt`
- 복원: 해당 `backup\<항목>\` 내용을 원래 위치로 다시 복사하고, `_added_files.txt`에 적힌 파일을 삭제.
- TexturesHD 복원: 본체 `TexturesHD_backup` → `TexturesHD`로 이름 변경.
- 사본 모듈 전체 원복: 해당 모듈 폴더(`Custom`/`Immersive`/`Enhanced`) 삭제(워크숍 원본은 그대로). B·C안 백업은 `backup\B_*`, `backup\C_*`.

## 주의
- Unofficial Patch는 스크립트 파일을 교체하므로 **새 게임 시작 권장**.
- TrueLoot, `OPTIONAL_ARCHERS_SIEGE_DEFENCE_BEHAVIOUR`는 같은 스크립트 파일을 덮어써서 함께 쓸 수 없음(궁수 분산은 패치에 이미 포함).
- Steam "게임 파일 무결성 검사" 시 본체 `Textures`·`TexturesHD`가 원래대로 돌아올 수 있음.
