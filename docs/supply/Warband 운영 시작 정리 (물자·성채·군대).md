# Warband 운영 시작 정리 (물자·성채·군대)

Dec 29, 2026 · @claude

2026-12-29 develop 214a12a에서 feat/supply-settlement로 분기했다.

## 기준 정보

2026-12-29 · [Warband 1.174](https://store.steampowered.com/app/48700/) · [WSE2 x64 1.1.5.9](https://github.com/Ruslan-700/WSE2-Releases/releases) · [PoP 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) Complete v19 ui8 + P6/32 + 외교 보정 + 중립기 + 기사단 장비·승급 경로 + 공방 보호·교환. Steam, 오프라인 싱글 전용.

## 착수

직전 종료의 지문과 WSE2 실행 파일, 저장·공용 파일 등 보호 대상 101개를 확인했다. 이전판의 34개 txt를 현재 명세와 대조한 작업 입력으로 쓴다. 세 담당자는 pandol·PTW, UIS·QGP, OMCS를 각각 맡고 OSO·통합·실행은 주 담당이 맡는다. 게임 자체의 검증은 실제 사용자 파일을 조작하지 않는 격리 표본으로 시작한다.

[이전 인계](../oso/OSO_16_NEXT.md)의 과거 pk2·fin7 입력은 당시 기록이다. 이번에는 최신 after.json을 사용한다. 과거 순찰대가 열 칸으로 옮겨진 저장과 1차 공방 개선을 유지한다. 시험용 이름은 Supply_QA다.

## 출처

[고도화 순서](<../advance/Warband 모드별 고도화 계획 정리 (PCTF·천현열전).md>) · [완독 대장](../advance/reading.csv) · [직전 적용판](<../complete_checks/Warband 후속 검증 종료 정리 (빌드·공방).md>) · [인계](../../HANDOFF.md) · [문제 기록](../TROUBLESHOOTING.md)
