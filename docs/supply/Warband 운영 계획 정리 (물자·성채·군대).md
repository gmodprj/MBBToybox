# Warband 운영 계획 정리 (물자·성채·군대)

Dec 29, 2026 · @claude

고도화 계획 2절의 여섯 모드에서 안내한 값과 실제 정산, 선택한 항목과 실행 대상이 일치하는지 확인하고 문제가 있는 경로를 수정한다.

## 기준 정보

2026-12-29 · [Warband 1.174](https://store.steampowered.com/app/48700/) · [WSE2 x64 1.1.5.9](https://github.com/Ruslan-700/WSE2-Releases/releases) · [PoP 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) Complete v19 ui8 + P6/32 + 외교 보정 + 중립기 + 기사단 장비·승급 경로 + 공방 보호·교환. Steam, 오프라인 싱글 전용.

## 사전 준비

[기존 497건의 완독 범위](../advance/reading.csv)와 [OSO·OMCS 결정 및 검수](../advance/reading-60.md), [pandol·PTW·UIS·QGP](../advance/reading-199.md), [공통 의존](../advance/reading-362.md)을 사용한다. 원문 전수 확인 이후 491건은 같은 지문이다. 달라진 15·473·475·476·491·496번은 이전 회차에서 읽은 원문 끝에 이번 변경 전부를 이어 대조했다. 회차별 계획·시작·진행·종료와 직전 교환 보존을 함께 따른다. 이번 입력은 공방 보호와 교환까지 적용한 판이다.

## 설치 순서

1. 대장 199~206·267~270·429와 207~210·343~348에 따라 pandol·PTW와 UIS·QGP의 주급·설정·가격·계정·보석 정산을 검증한다.
2. 대장 60~89·432의 [결정](../oso/OSO_DECISIONS.md)과 [프리셋](../oso/OSO_23_PRESETS.md)에 따라 OSO의 설정 10자리, 이관 3개, 순찰·군대 각 20개를 분리한다. O06은 격리용 2번을 삭제하고 1번 보존을 다시 읽는다. [창고 A151](../oso/OSO_18_EXPORT_IMPORT.md) 및 [개인 기사단 강화](../oso/OSO_24_CK_STATS.md)의 인원·저장 경계도 확인한다.
3. 대장 96~107·219~222의 OMCS 지휘관·군대·작전·회의를 확인한다. 각 담당은 [화면 대장](../order_ux/screens.csv)을 바탕으로 바꿀 화면마다 복수 시안을 작성해 선정한 뒤 구현한다. 수치와 과금 규칙은 사용자 결정에 맞춘다.
4. 격리 사본에서는 단계마다 번호 보존과 명령 모사, 화면과 실제 WSE2 실행, 공방·교환 회귀를 확인한다. 승인된 범위에서 검증 후에만 실사용에 적용한다. 사용자 공용 파일·저장·설정을 편집하지 않는다.

## 복구 방법

변경 전 모듈과 저장·설정·로그를 backup/supply_2026-12-29에 보관한다. 게임을 종료하고 변경분만 돌려 7,325개 시작 명세와 대조한다. 사용자 진행분과 공용 파일은 유지한다.

## 출처

[고도화 순서](<../advance/Warband 모드별 고도화 계획 정리 (PCTF·천현열전).md>) · [완독 대장](../advance/reading.csv) · [직전 적용판](<../complete_checks/Warband 후속 검증 종료 정리 (빌드·공방).md>) · [인계](../../HANDOFF.md) · [문제 기록](../TROUBLESHOOTING.md)
