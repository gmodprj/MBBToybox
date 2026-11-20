# PoP 3.9.5 모드 적용 기록

적용일: 2026-11-20 · Warband 1.174 (Steam)

## 실행 모듈
- `Modules\Prophesy of Pendor Custom` — 워크숍 PoP(875202420) 사본. 런처에서 이 폴더를 선택한다.
- 워크숍 원본은 손대지 않음(Steam 업데이트/검증 영향 없음).

## 적용 내용
| 순서 | 항목 | 대상 | 결과 |
|---|---|---|---|
| 1 | OPTIONAL_FONT_ENG (PoP 동봉) | 사본 `Data\font_data.xml`, `Textures\font.dds` | 원본은 `*.orig`로 보관 |
| 2 | TexturesHD 비활성화 (PoP 알려진 버그 대응) | 본체 `TexturesHD` → `TexturesHD_backup` 이름 변경 | 삭제 없음 |
| 3 | Unofficial Patch v2.2 (Nexus 6693, 압축 내부 폴더명은 v2.1) | 사본 모듈 | 교체 18, 신규 1(`Sounds\horse_whistle.ogg`) |
| 4 | PoP Optimized Textures v3.5 (Nexus 6208) | 사본 `Textures` | 교체 1447 |
| 5 | M&B Warband Optimized Textures v1.0 (Nexus 6207, 저해상도 팩) | 본체 `Textures` — **모든 모듈에 영향** | 교체 259 |

모든 복사본은 SHA-256 해시로 원본과 일치함을 확인함.

## 백업 / 복원
- 덮어쓴 원본 파일: `backup\<항목>\` (상대 경로 유지, 약 868MB)
- 새로 추가된 파일 목록: `backup\*_added_files.txt`
- 복원: 해당 `backup\<항목>\` 내용을 원래 위치로 다시 복사하고, `_added_files.txt`에 적힌 파일을 삭제.
- TexturesHD 복원: 본체 `TexturesHD_backup` → `TexturesHD`로 이름 변경.
- 사본 모듈 전체 원복: `Prophesy of Pendor Custom` 폴더 삭제(워크숍 원본은 그대로).

## 주의
- Unofficial Patch는 스크립트 파일을 교체하므로 **새 게임 시작 권장**.
- TrueLoot, `OPTIONAL_ARCHERS_SIEGE_DEFENCE_BEHAVIOUR`는 같은 스크립트 파일을 덮어써서 함께 쓸 수 없음(궁수 분산은 패치에 이미 포함).
- Steam "게임 파일 무결성 검사" 시 본체 `Textures`·`TexturesHD`가 원래대로 돌아올 수 있음.
