# Warband 작업 시작 정리 (문장·중립기·고도화)

Dec 28, 2026 · @claude

Steam Warband 1.174 · WSE2 1.1.5.9 x64(실측 정정) · PoP 3.9.5 Complete v19 ui8 + 천현열전 P6/32, 2026-12-28. 싱글 전용이다.

## 기준 정보

[계획](<Warband 작업 계획 정리 (문장·중립기·고도화).md>)을 기준으로 현 설치본과 2026-12-23 명세를 읽는다. 사용자에게 검증 후 백업과 실사용 반영 확인을 받았다.

## 착수 대상

추가 지시 반영 시점부터 A·C는 초안이다. 모드별 폴더 외 reports·research_notes·공통 검수·보관본·도구 설명과 부록까지 대상을 조사한다. 완료한 B의 설치와 별도로 추적한다.

| 작업 | 근거와 첫 확인 | 종료 조건 |
|---|---|---|
| A | [선택 로직](../../tools/wbmerge/order_banners.py)과 전장 a3에서 방패 제외 확인 | 실물 품목·호출 경로에 따른 적용 계획 |
| B | [출현](../../tools/wbmerge/tianxuan/world.py) 및 [32세력 보정](../../tools/wbmerge/tianxuan/nation32.py)의 왕조 공용 틀과 추가 지휘관 | 원본 배정 근거와 시안 선정, 격리 검사와 설치 대조 |
| C | [기능](../FEATURES.md)과 [인계](../../HANDOFF.md)에서 27단계 이후 수정과 AAFS 구분 | 모드별 실행안과 완료 시험 |

## 설치 시 참고

로컬 원본만 읽고 원본 모드, 번역, 파생 그림, 세이브, 로그는 공개 파일에서 제외한다. 실제 설치 경로 외 모듈은 교체하지 않는다.

## 저장소 확인 시작

develop 14c383d 기준 feat/tianxuan-banners-roadmap의 변경 목록과 작성자 이메일의 noreply 적용을 확인한다. 게임 원본과 생성 자산·사용자 백업은 로컬에서만 검증한다.

## 출처

- [문제 기록](../TROUBLESHOOTING.md) · [게임 기준](../../games/mount-blade-warband.md)
