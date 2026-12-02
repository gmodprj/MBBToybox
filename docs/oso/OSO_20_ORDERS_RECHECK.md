# OSO 20 — 기사단 확장 재검수(검수·리팩토링·화면 개선·치트 설정)

Dec 03, 2026 · @claude

OSO_19 기사단 확장(`build\od2`)을 다시 검수하고 리팩토링·화면 개선을 한 뒤, 요새 설정에 OSO·OMCS 치트성 기능을 더하는 작업의 진행 기록이다. 진행 중인 항목은 상태 열로 표시한다.

## 0. 진행 상태

| 번호 | 항목 | 상태 | 기록 |
| --- | --- | --- | --- |
| 1 | 작업·인계 문서 확인 | 완료 | HANDOFF 5-12절, `OSO_19_ORDERS.md` |
| 2 | 기사단 확장 코드 검수 | 진행 중 | 2절 |
| 2-1 | 리팩토링 | 대기 | 3절 |
| 2-2 | Antigravity UI/UX 리뷰·개선(버튼·화면·입력칸·아이콘) | 진행 중 | 4절, 리뷰 전문 `docs/review/antigravity/review_od_ui.md` |
| 3 | 게임 내 시험과 추가 수정 | 대기 | 6절 |
| 4 | 문서 | 진행 중 | 이 문서 |
| 5 | 요새 설정 치트성 기능(OSO·OMCS) 검토·추가 | 조사 중 | 5절 |

## 1. 기준

| 항목 | 값 |
| --- | --- |
| 기준점 | Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 2026-12-03 |
| 입력 | 현재 설치본 `build\od2` |
| 브랜치 | `feat/oso-orders-recheck`(`develop`에서) |

## 2. 코드 검수

(진행 중)

## 3. 리팩토링

(대기)

## 4. 화면 개선

Antigravity CLI(`agy`)에 격리 사본 `build\od_review`(소스 6개·규칙 문서 2개·해석기 근사 그림 12장·기존 화면 게임 캡처 4장)로 리뷰를 맡겼다. 근사 그림은 `od_preview`(해석기 + `dfes_preview.draw`)로 만들었다.

## 5. 요새 설정 치트성 기능

(조사 중)

## 6. 게임 내 시험

(대기)

## 출처

- `docs/oso/OSO_19_ORDERS.md`, `docs/oso/OSO_14_SETTINGS.md`, `docs/oso/OSO_10_UI_UX.md`
