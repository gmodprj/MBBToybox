# Warband 국가와 이관 시작 정리 (외교·모집·전투)

Dec 31, 2026 · @claude

직전 적용을 기준으로 세 담당과 통합 담당이 업무를 나눴다. 원문 검토와 실행 전 상태를 구별한다.

## 기준 정보

2026-12-31 · [Warband 1.174](https://store.steampowered.com/app/48700/) · [WSE2 x64 1.1.5.9](https://github.com/Ruslan-700/WSE2-Releases/releases) · [PoP 3.9.5](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420) Complete v19 ui8 + P6/32 + 외교·중립기·기사단 장비·승급·공방 보호·교환·운영 정산. Steam 오프라인 싱글 전용.

## 사전 준비

실행 로그의 1.174 1159와 실행 파일 지문이 직전판과 일치한다. 게임 종료 상태이고 기존 보호 대상 101개가 모두 같다. 별도 Campaign_QA 모듈과 세이브 경로가 없음을 확인했다. 변경 전 전체 모듈을 다시 대조하고 백업한다.

## 설치 순서

저장소 [계획](<Warband 국가와 이관 계획 정리 (외교·모집·전투).md>)에 따라 build/campaign/base의 표 34개를 공통 입력으로 사용한다. dfes, dpl, nfr 사본은 분리한다. 주 담당은 이관·입력·상점 확인과 합본을 맡는다. 파일 배포와 게임 조작은 주 담당만 한다.

## 출처

[고도화 순서 3절](<../advance/Warband 모드별 고도화 계획 정리 (PCTF·천현열전).md>) · [전수 대장](../advance/reading.csv) · [이관 원문 범위](../advance/reading-60.md) · [직전 설치](<../supply/Warband 운영 종료 정리 (물자·성채·군대).md>) · [인계](../../HANDOFF.md) · [문제 해결](../TROUBLESHOOTING.md) · [WSE2 명령](https://github.com/Ruslan-700/WSE2-Releases/blob/master/Warband/WSE2%20SDK/header_operations_addon.py)
