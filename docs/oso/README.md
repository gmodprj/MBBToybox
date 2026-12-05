# OSO 문서 목차 — 기사단 요새 통합 운영

Nov 29, 2026 · @claude

사용자 명세 「PoP 3.9.5 Order Stronghold Overhaul v1.0」을 이 저장소 방식(컴파일 txt 생성기, 빌드 16단계)으로 구현하는 문서 묶음이다. **현재: P0~P21 완료·설치·게임 내 확인(2026-11-29). 2026-12-02 성채 내보내기/가져오기(`OSO_18`) 추가·설치·게임 확인, 같은 날 기사단 확장(`OSO_19`) 추가·설치·게임 확인(결함 2건 수정, 설치본 `od2`). 2026-12-03 재검수·치트·설정 파일(`OSO_20`, 설치본 `od8`), 같은 날 기사단 관계·기사단장 퀘스트 치트와 전체 화면 개선(`OSO_21`, 설치본 `gq6`, 새 게임 확인), 순찰대 거점 고르기(`OSO_22`, 설치본 `pk2`, 게임 확인), 순찰대 10개와 순찰대·군대 프리셋(`OSO_23`, 설치본 `ps3`, 게임 확인). 2026-12-04 최종 검수의 수정 지시서 1~8을 반영한 최종 빌드는 `build\fin7`다(2026-12-05). 2026-12-06 개인 기사단 강화(`OSO_24`, 설치본 `fin26`, 게임 확인). 괄호 안 설치본 이름은 그때의 것이고 지금 설치본은 `HANDOFF.md` 1절이 기준이다. 남은 일은 `OSO_16_NEXT.md`.**

## 1. 읽는 순서

이어서 작업할 때는 `OSO_16_NEXT.md`를 먼저 읽는다.

| 순서 | 문서 | 내용 | 상태 |
| --- | --- | --- | --- |
| 1 | `OSO_PLAN.md` | 단계(P0~P21)·공통 규칙·통과 조건·게임 내 시험표·위험 | 단계별 진행 표시 |
| 2 | `OSO_DECISIONS.md` | 사용자 결정 A1~A99, A120~A140(명세와 다른 점, 구현 중 질문. A100~A119는 OMCS가 써서 `docs/omcs/OMCS_DECISIONS.md`에 있다) | 누락 항목 없음 |
| 3 | `OSO_01_SYSTEM_ARCHITECTURE.md` | 결정 반영 설계(범위·식별·모집·승급·주둔군·시설·재정·UI·세이브·순찰대·밸런스) | 0절에 구현하며 바뀐 점 |
| 4 | 기능 문서 `OSO_02`~`OSO_09`·`OSO_14`·`OSO_15` | 구현된 규칙·화면·버튼 계약·확인 | 아래 표 |
| 5 | `OSO_13_IMPLEMENTATION_LOG.md` | 단계별 수정 파일·txt 변경·단위 시험·게임 내 시험·발견·미해결 | P1~P21 |

## 2. 문서별

| 문서 | 다루는 것 | 단계 |
| --- | --- | --- |
| `OSO_00_SOURCE_AUDIT.md` | 원본 조사(요새·기사단 병종·작전실 변환·순찰대·유지비·슬롯), P1 실측 결과 | P0·P1 |
| `OSO_00B_SPEC_VS_CURRENT.md` | 명세 PART 1~22 항목별 대조(일치·차이·신규·결정) | P0 |
| `OSO_02_RECRUITMENT.md` | 모집소(주급 x 배수, 부대·주둔군, 기사단별 주급 표), 자동 보충 | P2·P15 |
| `OSO_03_PROMOTION.md` | 승급소(변환: 보석·명성, 원본 계열 승급, 부상자 보존), 하사관 → 기사 | P3·P15 |
| `OSO_04_GARRISON.md` | 병영 한도·초과 반환, 주둔군 화면, 요새 임금 안내(A36), 정렬(A37·A70), 해산(A67) | P4·P13 |
| `OSO_05_FACILITIES.md` | 시설 13종(처음 10종 + 군사 본부·지휘관 숙소(OMCS P24) + 개인 기사단 지부(`OSO_19`))·건설·취소·완공·매일 처리·시설 화면 | P5·P17 |
| `OSO_06_FINANCE.md` | 기사단 자금·입출금·장부(1부), 주간 정산·효과 정지·장부 넘김(2부) | P2·P6 |
| `OSO_07_TRAINING.md` | 훈련 대상·최소 레벨, 훈련비, 자동 승급, 훈련 담당자, 훈련 화면 | P7·P13·P16 |
| `OSO_08_ARMORY_LOGISTICS.md` | 창고(전리품 화면), 마구간·보급창고·무기고(UIS 진입 인자), 재고 | P7·P16·P17 |
| `OSO_09_PATROL.md` | 순찰대 목록·귀환·해산 | P8 |
| `OSO_00C_PLAN_DOC_GAPS.md` | 사용자 계획서 대비 누락 점검(G1~G16, 모두 정리됨) | — |
| `OSO_14_SETTINGS.md` | 수치 설정(공용 파일) | P10~P17 |
| `OSO_15_ORDER_PATROL.md` | 지휘부·기사단 순찰대(인원 선택·보충·정비·회피·대피·원정) | P11·P12·P14~P20 |
| `OSO_12_TEST_PLAN.md` | 통합 검증 결과, 뒤 단계의 게임 내 시험 요약 | P9~P21 |
| `OSO_16_NEXT.md` | 남은 일·다음 작업 후보·못 본 것·주의 | — |
| `OSO_10_UI_UX.md` | 화면 좌표·조작·확인 패널·슬롯 배치·글자 폭 | P1~P20 |
| `OSO_17_REVIEW.md` | P0~P18 전체 재검증 R1~R39, 수정·재검증 결과, R32~R37 결정(A92~A99, P20 구현) | P19 |
| `OSO_18_EXPORT_IMPORT.md` | 성채 내보내기·가져오기: 검토(1~8절)와 구현(9절, D1~D5 권장안) | OSO_18 |
| `OSO_19_ORDERS.md` | 기사단 확장: 다른 기사단 모집·승급, 귀족 신병, 개인 기사단 지부, 전투력 강화(A125~A128) | OSO_19 |
| `OSO_20_ORDERS_RECHECK.md` | 기사단 확장 재검수, 화면 개선(Antigravity), 요새 설정 치트(A129), OSO·OMCS 설정 파일 저장·불러오기 | OSO_20 |
| `OSO_21_ORDER_QUEST_CHEAT.md` | 기사단 관계·기사단장 퀘스트 치트(A130), 원본 퀘스트 구조·동시 진행 판정, 전체 화면 리뷰·개선, 새 게임 시험 | OSO_21 |
| `OSO_22_PATROL_BASE_PICK.md` | 순찰대 기준 거점·원정 대상 고르기 화면(A131), 종류·소유 필터, 군사 명령 목표 소유 필터 | OSO_22 |
| `OSO_23_PRESETS.md` | 기사단 순찰대 10개(A132), 순찰대·군대 프리셋(A133~A139): 공용 파일, 목록·구성 화면, 순찰대·군대 적용, 치트 `프리셋 제한 없음` | OSO_23 |
| `OSO_24_CK_STATS.md` | 개인 기사단 강화(A146~A149): 강화 단계별 추가 수치(설정 4쪽, 소급), 능력치 수정 화면(기사단 자금), 치트 능력치·장비 | OSO_24 |
| `OSO_11_SAVE_COMPATIBILITY.md` | 변수·병종·슬롯·단순 트리거·파티 틀 배치, 초기화 | P1~P20, OSO_18~24 |
| `OSO_13_IMPLEMENTATION_LOG.md` | 구현 기록 | P1~P21 |

## 3. 코드와 빌드

| 파일 | 역할 |
| --- | --- |
| `tools/wbmerge/oso_patch.py` | 빌드 16단계 생성기(`build_complete.ps1`, `-NoOso`로 생략) |
| `tools/wbmerge/oso.json` | 밸런스 기본값(`OSO_01` 15절, A18·A33). 게임 안 설정의 기본값이기도 함(`OSO_14`) |
| `tools/wbmerge/oso_layout.json` | 변수 배치 고정(base 2000, 세이브 호환. 끝에만 더함) |
| `tools/wbmerge/test_oso.py` | 단위 시험(항등·validate·해석기·오류 경우). 입력은 15단계 출력(`chain.py`가 만드는 `base15`)이고, 인자를 주지 않으면 `build\fin7\base15`를 쓴다. 다른 빌드를 볼 때는 `py -I -X utf8 tools/wbmerge/test_oso.py <체인 출력>\base15`처럼 폴더를 적는다 |
| `tools/wbmerge/oso_const.py`·`oso_ui.py`·`oso_scripts.py`·`oso_screens.py` | 나눈 생성기(2026-12-01). 조립은 `oso_patch.py` |
| `tools/wbmerge/oso_eximp.py` | 성채 내보내기·가져오기(`OSO_18`). 시험 `test_oso_eximp.py` |
| `tools/wbmerge/oso_orders.py` | 기사단 확장: 다른 기사단, 귀족 신병, 개인 기사단 지부, 전투력 강화(`OSO_19`). 시험 `test_oso_orders.py` |
| `tools/wbmerge/oso_cheat.py` | 치트 설정 화면과 치트 변수(`OSO_20` 5절, `OSO_23` 8절). 시험 `test_oso_cheat.py` |
| `tools/wbmerge/oso_sets.py` | OSO·OMCS 설정 파일 저장·불러오기(`OSO_20` 6절). 시험 `test_oso_sets.py` |
| `tools/wbmerge/oso_gmq.py` | 기사단 관계·기사단장 퀘스트 치트 화면(`OSO_21`). 시험 `test_oso_gmq.py` |
| `tools/wbmerge/oso_pick.py` | 순찰대 기준 거점·원정 대상 고르기 화면(`OSO_22`). 시험 `test_oso_pick.py` |
| `tools/wbmerge/oso_preset.py` | 순찰대 10개와 프리셋의 16단계 쪽(`OSO_23`). 군대 쪽 적용은 17단계의 `omcs_preset.py`. 시험 `test_oso_preset.py`·`test_omcs_preset.py` |
| `tools/wbmerge/oso_ckstat.py` | 개인 기사단 강화: 단계별 추가 수치와 능력치 수정 화면(`OSO_24`). 시험 `test_oso_ckstat.py` |
| `tools/wbmerge/oso_meshes.py` | 빌드 16b단계: 목록 줄 버튼 메시(`Resource\oso_ui.brf`)와 `module.ini`의 자원 줄(A122) |
| `tools/wbmerge/oso_preview.py` | 화면 근사 그림(PNG, 리뷰용). 정식 빌드에 넣지 않음 |
| `tools/wbmerge/od_probe.py` | `OSO_19` 게임 내 시험용 임시 선택지. 정식 빌드에 넣지 않음 |
| `tools/wbmerge/oso_build_probe.py` | 시설 단계별 건설 시험용 임시 선택지 |
| `tools/wbmerge/oso_probe.py` | 게임 내 시험용 임시 선택지(설치본에 잠시 덮고 끝나면 되돌림) |

## 4. 단계 하나를 진행하는 순서 (P1~P20에서 쓴 방식)

> 2026-12-01부터는 입력·출력을 `chain.py`로 만들고 시험은 `runall.sh`로 돌린다(`docs/omcs/OMCS_06_NEXT.md` 2절). 아래의 폴더 이름은 당시 기록이다.

1. `develop`에서 `feat/oso-p<N>-<이름>` 브랜치. 설계·결정에 없는 선택은 `OSO_DECISIONS.md`에 적고 사용자에게 묻는다.
2. `oso_patch.py` 수정 → `test_oso.py` 통과 → `py -I -X utf8 tools/wbmerge/oso_patch.py build\ptw42_base_txt build\oso_p<N>_txt --update-layout`(16단계만. 입력이 15단계 출력과 같아 전체 빌드와 결과가 같다) → `validate.py` 오류 0.
3. 설치본과 바뀐 txt를 `backup\oso_p<N>_<날짜>`에 백업(세이브 해시 포함) → 설치 → `oso_probe.py`로 임시 선택지를 덮어 게임 내 시험(저장하지 않음. 시험 세이브 `oso12` 우선, 그다음 `qgp5`. 자동 판정 t9a·t9b·t13·t15·t17·t16·t18·t20·t19 순으로 먼저 돌린다. `sg02`는 사용자 진행분이라 요새 안 확인이 꼭 필요할 때만) → `저장하지 않고 종료` → `나가기`로 정상 종료(강제 종료하면 로그가 끝까지 남지 않을 수 있음) → 정식 생성 결과로 되돌려 설치본과 같음·세이브 해시 같음·SCRIPT ERROR 0 확인. 시험 전 세이브 사본을 뜬다.
4. 기능 문서·`OSO_13`·`OSO_10`·`OSO_11`·`OSO_PLAN`·`OSO_16`·`HANDOFF.md`·`tools/wbmerge/README.md` 갱신 → 구현·문서 커밋 → `develop` 병합 → 브랜치 삭제.

## 출처

- 사용자 명세 v1.0(2026-11-28 대화로 제공), 이 폴더의 문서들
