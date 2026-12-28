# Warband 후속 검증 시작 정리 (빌드·공방)

Dec 29, 2026 · @claude

develop afacbd5에서 feat/complete-build-checks로 분기했다.

## 기준 정보

2026-12-29 · [Warband 1.174](https://store.steampowered.com/app/48700/) · [WSE2 x64 1.1.5.9](https://github.com/Ruslan-700/WSE2-Releases/releases) · [PoP 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) Complete v19 ui8 + P6/32 + 외교 보정 + 중립기 + 기사단 장비·승급 경로. Steam, 오프라인 싱글 전용.

## 착수

직전 설치 후 명세는 backup/order_ux_2026-12-28/after.json이다. 로더 실행 파일과 직전 보호 대상 101개의 지문이 같고 게임이 닫혀 있다. 이전 497건 중 지문이 달라진 #473 인계, #475 기능, #476 문제 기록, #491 게임 정보, #496 빌드 문서의 변경을 이전 완독분에 이어 대조했다. 장비 65개와 신설 148 화면을 이번 기준에 포함한다. 이전 고도화 계획 당시 148개였던 화면은 149개다.

공통 빌드 검증부터 시작한다. 설치 스크립트를 재실행하거나 이전 일반 체인으로 실사용을 덮지 않는다. 분담 사본과 최종 후보, 게임 시험용은 서로 경로를 나눈다.

## 출처

[고도화 순서](<../advance/Warband 모드별 고도화 계획 정리 (PCTF·천현열전).md>) · [완독 대장](../advance/reading.csv) · [직전 적용판](<../order_ux/Warband 기사단 장비와 화면 종료 정리 (문장·승급).md>) · [인계](../../HANDOFF.md) · [문제 기록](../TROUBLESHOOTING.md)
