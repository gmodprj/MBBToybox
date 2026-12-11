# G1b 코드 검토 — DPL(외교와 세력 색, 20단계)·NFR(중립 국가 지위와 모집, 23단계)

## 1. 판정 요약

지적 8건: **상 4건, 중 3건, 하 1건**.

- 정상 DPL 빌드가 요구하는 `dpl_ranges.json`이 이 검토 사본에 없어 20단계 생성과 `test_dpl.py`가 시작 단계에서 실패한다.
- 사절 이동 중 영지 상태가 바뀌면, 상대가 조건을 수락했다는 알림과 강화·공물 처리는 이루어지면서 약속한 영지 이전만 조용히 빠질 수 있다.
- DPL이 추가한 이단자 영웅 모르테스는 NFR의 영주 보충과 야전 영웅 보충 양쪽에서 모두 빠진다.

## 2. 지적

| ID | 심각도(상/중/하) | 관점 | 대상 `파일:줄` | 문제(무엇이 어떻게 틀리는가, 사용자에게 보이는 결과) | 근거(읽은 코드의 흐름) | 실패를 보이는 방법(시험에 더할 단정, 해석기 입력, 게임 조작) | 고치는 안 |
|---|---|---|---|---|---|---|---|
| CB-01 | 상 | C9 생성기 품질 | `code/tools/wbmerge/dpl_ranges.py:14-15,129-135`; `code/tools/wbmerge/dpl_patch.py:52-56`; `code/tools/wbmerge/test_dpl.py:983-988`; `context/tools_wbmerge_README.md:51` | 이 사본에는 `code/tools/wbmerge/dpl_ranges.json`이 없다. 따라서 `--update-ranges`를 쓰지 않는 정상 DPL 빌드와 `test_dpl.py`가 `open(LIST)`에서 `FileNotFoundError`로 중단된다. | `dpl_patch.build()`는 항상 `DR.convert(..., update=False)`를 호출하고, `convert()`는 무조건 manifest를 연다. 시험도 `P.build(SRC, out)`을 갱신 옵션 없이 호출한다. 문서는 이 JSON을 사용처 대조용 커밋 파일로 명시한다. 폴더 전체 파일 검색과 `Test-Path`에서 파일이 없음을 확인했다. | 19단계 입력을 마련한 뒤 `P.build(src, out)` 또는 `test_dpl.py`를 실행한다. 현재 사본에서는 사용처 대조 전에 JSON 열기에서 실패한다. | 검증된 `dpl_ranges.json`을 생성기와 함께 포함한다. 누락 시에는 부분 출력 생성 전에 명시적인 `PortError`로 중단하도록 사전 검사한다. |
| CB-02 | 상 | C1 논리·C5 원본 훅 | `code/tools/wbmerge/dpl_ui.py:213-219`; `code/tools/wbmerge/dpl_treaty.py:108-124,131-140`; `code/tools/wbmerge/test_dpl.py:503-512,515-547` | 강화 사절이 이동하는 2~4일 동안 요구·양도 영지의 소유자나 포위 상태가 바뀌면, 상대는 옛 조건을 점수에 반영해 수락하지만 실제 적용 시 해당 영지 이전만 건너뛴다. 강화와 공물은 처리되고 “조건을 받아들였다”는 알림도 나와, 사용자는 일부 조건이 사라진 거래를 완료하게 된다. | `dpl_accept`는 영지 번호와 도시·성 구간만 점수화하고 현재 소유자·포위를 확인하지 않는다. `dpl_deal`은 먼저 강화와 공물을 처리한 뒤, 요구 영지는 여전히 상대 소유이고 포위 슬롯 54가 비었을 때만, 양도 영지는 여전히 플레이어 소유일 때만 이전한다. 실패 갈래나 조건 변경 알림은 없다. 기존 시험도 포위 중 영지가 이전되지 않아도 공물 수령을 성공으로 단정한다. | `dpl_send`로 영지를 포함한 강화안을 보낸 뒤 귀환 전에 그 영지의 소유자를 바꾸거나 포위 슬롯을 설정한다. 수락 난수를 고정하고 귀환시키며, “수락” 시 강화·돈·영지 모두가 원자적으로 적용되거나 명시적으로 취소되는지를 단정한다. 현재는 영지만 빠진다. | 귀환 직전 모든 조건의 소유권·활성·포위 상태를 다시 검사하고 그 상태로 수락 점수를 다시 계산한다. 하나라도 무효면 거래 전체를 적용하지 말고 조건 변경/재협상 알림을 낸다. |
| CB-03 | 상 | C1 논리·T 시험 공백 | `code/tools/wbmerge/dpl_data.py:8-13`; `code/tools/wbmerge/dpl_dfes.py:25-32`; `code/tools/wbmerge/dfes_data.py:49-50`; `code/tools/wbmerge/dfes_state.py:107-110`; `code/tools/wbmerge/nfr_data.py:136-139`; `code/tools/wbmerge/nfr_logic.py:48-61`; `code/tools/wbmerge/test_nfr.py:88-102,121-140,860-864`; `context/nfr/NFR_01_DESIGN.md:34-39` | DPL 신규 이단자 영웅 모르테스(`dpl_h_heretic_1`)는 NFR 영웅 보충을 받지 못한다. 이단자 국가에서 모르테스 부대만 일반 원본 구성으로 남는다. | DPL은 모르테스를 이단자의 세 번째 영웅으로 추가한다. 이단자는 `field=True`여서 건국 때 영주 임명이 아니라 지도 부대의 세력만 바꾸므로 `nfr_pick`의 영주 부대 슬롯 0=13 조건을 통과하지 못한다. 별도 `nfr_field`도 `D.NATIONS` 원본의 `pt_eyegrim`·`pt_three_seers`만 순회하고 DPL의 `pt_dpl_h_heretic_1`은 포함하지 않는다. 시험은 싱갈 신규 영웅 한 명과 원래 이단자 틀 두 개만 확인한다. | 활성 `pt_dpl_h_heretic_1` 부대를 원래 최소 인원 아래로 만들고 이단자 국가 상태에서 `nfr_field`를 실행한다. 그 부대에도 `pt_nfr_heretic_h*`가 한 번 붙는다고 단정하면 현재 실패한다. | 이단자 야전 틀 목록과 최소 인원을 DPL 확장 영웅 자료에서 만들거나, 모르테스 틀을 `FIELD_PT`에 명시적으로 포함한다. 이에 대응하는 보충 시험을 추가한다. |
| CB-04 | 상 | C1 경계·T 시험 공백 | `code/tools/wbmerge/nfr_data.py:120-124`; `code/tools/wbmerge/nfr_logic.py:12-14,170-174`; `code/tools/wbmerge/test_nfr.py:209-225`; `work/SCENARIOS.md:448-449` | 설정에서 `그 나라 영주 퀘스트 성공`을 0으로 두어도 완료율 75% 이상인 퀘스트는 지위 점수를 최소 1 올린다. 사용자가 점수원을 꺼도 저장 점수가 변한다. | `q_ok`의 허용 최솟값은 0이다. 그러나 성공 계산은 설정값에 완료율을 곱하고 나눈 뒤 무조건 `val_max :l5 1`을 실행한다. 시험은 기본값의 75·100%만 확인하며, 시나리오 문서도 0 설정 시험이 없음을 기록한다. | `nfr_d_q_ok=-10`으로 실효 설정을 0으로 만들고 국가 영주 퀘스트를 완료율 100으로 끝낸다. 점수 변화가 0이어야 한다고 단정하면 현재 +1이 된다. | 실효 `q_ok`가 0보다 클 때만 최소 1을 적용하고, 0이면 그대로 0을 `nfr_add`에 전달한다. 0·1 설정과 완료율 75 경계를 시험한다. |
| CB-05 | 중 | U 화면 배치·T 시험 공백 | `code/tools/wbmerge/dpl_ui.py:39,49,207,267`; `code/tools/wbmerge/test_dfes.py:1483-1513`; `work/RULES2.md:20-24` | 강화 조건 화면의 긴 안내문은 y=90에서 왼쪽 엔진 알림 구역까지 뻗고, 외교 규칙 화면의 `r_note`는 x=90, y=160으로 알림 구역 안에 직접 놓인다. 엔진 알림과 안내문이 겹칠 수 있다. | R5 금지 구역은 x 20~360, y 85~190이다. `t_hint`는 가운데 x=500, y=90인 긴 문장이고 `r_note`는 금지 구역 안에서 시작한다. 공용 `layout()`은 버튼·이미지·숫자·체크 상자만 `boxes`에 넣고, 글자는 화면 밖 여부만 검사하여 알림 구역 검사를 받지 않는다. | 화면 해석기에서 글자 폭으로 텍스트 상자를 계산해 R5 사각형과 교차하지 않는다고 단정한다. 현재 강화 안내와 규칙 안내가 실패한다. 게임에서는 해당 화면을 연 채 왼쪽 아래 알림을 발생시켜 겹침을 확인한다. | 안내문을 x=370 오른쪽이나 y=85 아래로 옮기고 필요하면 줄을 나눈다. `layout()`의 알림 구역 검사에 텍스트 상자도 포함한다. |
| CB-06 | 중 | T 시험 공백·D 문서 정합성 | `code/tools/wbmerge/dpl_colors.py:3-5`; `code/tools/wbmerge/test_dpl.py:933-949`; `work/LEDGER.md:106` | 색상 시험이 구현 명세보다 느슨하다. 명세의 최소 색차 18.5·L\* 54를 어긴 색도 색차 18 이상·L\* 50 이상이면 시험을 통과한다. | 색 자료와 원장은 18.5/54를 계약으로 명시하지만 시험은 `d >= 18`과 `L* < 50`만 실패시킨다. 따라서 18.0~18.5 또는 L\* 50~54 회귀를 잡지 못한다. | 팔레트 계산 결과를 색차 18.2 또는 L\* 52로 만드는 변이를 넣는다. 현재 단정은 통과하지만 명세 단정 `d >= 18.5`, `L* >= 54`는 실패해야 한다. | 시험 임곗값을 18.5와 54로 맞추고 두 경계 바로 아래의 변이 시험을 추가한다. |
| CB-07 | 중 | T 시험 공백·C9 생성기 품질 | `code/tools/wbmerge/dpl_patch.py:68-91`; `code/tools/wbmerge/test_dpl.py:952-969` | 기존 병종 보존 시험이 102번째 줄 이후의 손상을 놓친다. 생성기가 기존 병종 능력치·장비·얼굴을 잘못 바꿔도 시험이 통과할 수 있다. | 생성기 `troops()`는 기존 목록에 새 레코드만 덧붙인다. 그런데 시험은 기존 전체가 같다는 조건과 “첫 100줄만 같다”는 조건을 OR로 묶는다. 따라서 뒤쪽 기존 병종 한 줄을 변조하면 전체 비교는 실패해도 두 번째 조건이 참이다. | 생성 출력의 기존 병종 영역에서 102번째 이후 한 줄을 바꾼 뒤 `files()`를 실행한다. 현재 `기존 병종 그대로` 단정이 통과한다. | 명시된 기존 병종 수정이 없으므로 전체 기존 레코드를 비교한다. 끝 공백 차이가 필요하면 레코드 단위로 정규화하되 첫 100줄 대체 조건은 제거한다. |
| CB-08 | 하 | U 화면 규칙 | `code/tools/wbmerge/dpl_ui.py:71-72,268`; `code/tools/wbmerge/nfr_ui.py:59-60,199`; `work/RULES2.md:27-30` | DPL·NFR 설정 화면의 `기본값` 버튼이 일반 버튼과 같은 색이다. R10이 위험 버튼으로 명시한 초기화 동작이 시각적으로 구분되지 않는다. | 두 `btn()` 도우미는 버튼 생성·크기·위치만 정하며, `b_reset` 뒤에도 붉은 색 적용 연산이 없다. | 두 설정 화면을 해석기로 열어 `b_reset` 오버레이 색이 위험 색인지 단정한다. 현재 기본 색이다. | `b_reset` 생성 직후 버튼 글자를 `O.RED`로 지정하고 화면 시험에 색 단정을 추가한다. |

## 3. 이미 알려진 후보(work/G1A_OPEN.md)에 대한 의견

- 더 넓은 범위가 있는 후보 1건: `work/G1A_OPEN.md:52`의 “국왕 상실·상대 소멸 시 사절이 알림 없이 지워짐” 외에도, CB-02처럼 사절이 정상적으로 돌아와 수락 갈래까지 진행한 경우조차 영지 상태 변화로 거래 일부가 조용히 사라진다. 즉 문제 범위가 사절 전체 소멸뿐 아니라 대기 중 조건의 비원자적 적용까지 넓다.
- 틀렸다고 판단한 후보는 없음.

## 4. 대조한 범위

끝까지 읽음:

- `chain.py`
- `dpl_colors.py`, `dpl_data.py`, `dpl_dfes.py`, `dpl_patch.py`, `dpl_ranges.py`, `dpl_treaty.py`, `dpl_ui.py`
- `nfr_data.py`, `nfr_logic.py`, `nfr_patch.py`, `nfr_ui.py`
- `palette_check.py`, `test_dpl.py`, `test_nfr.py`
- `work/G1A_OPEN.md`, `work/RULES2.md`

필요한 흐름과 훅 주변을 일부 대조:

- `dfes_data.py`, `dfes_dsl.py`, `dfes_ranges.py`, `dfes_power.py`, `dfes_state.py`, `dfes_patch.py`
- `test_dfes.py`, `test_oso.py`, `omcs_vm.py`, `oso_patch.py`
- `work/LEDGER.md`, `work/SCENARIOS.md`, `work/UX_FLOWS.md`, `work/X_DIFF.md`
- `context/dpl/README.md`, `context/nfr/README.md`, `context/nfr/NFR_00_RESEARCH.md`, `context/nfr/NFR_01_DESIGN.md`, `context/tools_wbmerge_README.md`

## 5. 확인하지 못한 것

- 원본 모듈과 생성 결과 txt가 없어 실제 레코드 번호, 원본 훅 지문, `dpl_ranges.json`의 272개 사용처 내용 및 생성 전후 바이트를 대조하지 못했다.
- 시험은 임시 폴더와 생성 결과를 쓰므로 읽기 전용 제약에 따라 실행하지 않고 정적으로 검토했다.
- 실제 게임에서의 세이브 불러오기, 사절 귀환, 영지 이전, 화면 글꼴 폭과 엔진 알림 겹침은 실행 확인하지 못했다.
- 참고 의존 모듈 가운데 위 4절에 일부 대조로 적지 않은 파일은 세부 구현까지 검토하지 않았다.
