# PoP 3.9.5 모드 적용 기록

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
