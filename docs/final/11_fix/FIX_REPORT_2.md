# 수정 보고서 2 — 문서 정정

Dec 04, 2026 · @claude

수정 지시서 `FIX_ORDER_2.md`의 1~13절(99건)을 브랜치 `fix/final-audit-2`(`docs/final-audit`의 `a82ac99`에서 분기)에서 수행한 결과다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드 `build\ps3`, 수치를 센 빌드 `build\fin4c`(문서에는 최종 빌드 `build\fin5`로 적음), 기준일 2026-12-04. 결과는 수정 96건, `NEEDS_CONTEXT` 1건(13절 안의 두 줄은 따로), 전부가 검수 세션 몫인 것 2건, 고치지 않음 0건이다. 코드 동작은 바꾸지 않았고(12절의 시험 기본 입력만 예외) 체인 출력은 고치기 전과 같다.

## 0. 검수 세션이 먼저 볼 것

지시서의 글과 다르게 했거나, 지시서의 근거가 지금 코드·산출물과 달랐던 곳이다.

| 항목 | 내용 |
| --- | --- |
| 수치의 기준 빌드 | `build\fin5`가 아직 없어 모든 수치를 `build\fin4c`에서 세고 문서에는 `build\fin5` 기준으로 적었다(변수 총수 2,716, 채움 칸 53, 상점 빠른 문자열 161, 전체 시험 54건, DFES 스크립트 45·아이콘 메시 16, DFES 변이 810개 중 29개, `OMCS_16_MANIFEST.md` 전체). `build\fin5`가 `build\fin4c`와 다르면 이 수치와 `OMCS_16_MANIFEST.md`(`omcs_manifest.py`로 다시 만든다)를 다시 봐야 한다 |
| PF-D09 | `NEEDS_CONTEXT`. 고칠 글(`features.json`의 한국어 문구)이 게임에 나가는 글이라 고치면 체인 출력이 달라진다. 0절의 '코드 동작 불변·체인 출력 같음'과 부딪혀 고치지 않았다(2절) |
| OSO-D14 | 지적은 '시험 없음'이지만 지적 뒤 수정 1(OSO-C01)이 `test_oso_preset.py`에 보충 복귀 재편성 시험을 더했다. '당시 없었고 수정 1에서 더함'으로 적었다. 구할 수 없게 된 병종의 출동 뒤 보충 쪽은 지금도 시험이 없다(6절의 시험 공백) |
| OSX-D09 | 권장은 `x 0~380`으로 통일이었지만, 수정 3 뒤 시험 4개가 모두 x 20~360을 검사한다. 20~360으로 통일했다. `tools/wbmerge/oso_gmq.py` 217행 주석의 `x 0~380`은 위치 표에 없는 `tools/` 주석이라 그대로 두었다 |
| OSX-D05 | `oso_ch_mfree`는 지적 뒤 시험이 생겼다(`test_omcs_army.py`·`test_omcs_preset.py`·`test_oso_preset.py`). 켠 동작의 시험이 없는 것은 `oso_ch_rank`·`oso_ch_state` 둘뿐이라고 적었다 |
| OMCS-D06 | `runall.sh`에 `test_omcs_preset.py`가 이미 들어 있다(지적 뒤 더해짐). 파일 표와 시험 건수(54건)만 고쳤다 |
| PTW-D07 | 지적 뒤 수정 1(PTW-C01)·수정 5(PTW-N01)로 설정 31개가 글자 상자가 됐다. 지적 문구가 아니라 지금 동작으로 적었다 |
| DFES-D04 | 전수를 다시 돌려 수를 갱신하고 스크립트별로 적었다. '로그 폴더를 지운다'는 하지 않았다(`build\`는 읽기 전용). 지워도 기록이 남게 됐다는 것만 문서에 적었다. 지울지는 사용자·검수 세션 몫이다 |
| 11절 `num` 높이 배율 | 900 → 1000은 수정 3이 아니라 2026-12-01 커밋 `f2a68c8`에서 바뀐 값이다. 날짜를 그렇게 적었다 |
| 11절 위험 버튼 아이콘 색 | 코드의 `O.RED`는 `0xAA2200`이고 아이콘은 지정값보다 밝게 나와 실제로 그리는 색 값은 `0x600000`이다. 문서에 둘을 나눠 적었다 |
| 11절 커밋 둘 | 11절은 `f8b546b` 하나로 끝내지 못하고 마지막 줄(화면 용어)의 PCTF 화면 명세 두 파일을 `1e03349`로 따로 더했다. `docs/ui/03-layout-spec.md`·`04-interaction-contracts.md`는 머리 주석과 `캠프로` 한 곳씩만 고쳤고, 나머지 설계 때 라벨은 그대로다(지금 이름은 `08-implementation-tracking.md`의 최종 검수 절) |
| 11절 표본 변이 | 표본 4개의 성격은 DFES-D04와 같은 절(`DFES_05_RECHECK.md` 5-1절)에 적는 것이 맞아 8절 커밋(`5d1bde6`)에 넣었다 |
| 13절의 절 대응 | 옛 4절(결정) → 새 6절, 옛 5절 표의 '남은 일' → 새 7절로 주제를 맞춰 고쳤다. 새 판의 6·7절에 그 내용이 남아 있어야 한다. 문서를 쓸 당시의 근거로 든 곳(캠프 메뉴 넘침 미확인 등)은 옛 판(`docs/archive/HANDOFF_2026-12-03.md`)의 절로 돌렸다. 가릴 수 없던 두 줄은 `NEEDS_CONTEXT`(1-13절) |
| DOC-D20 | 근거 '`backup\` 폴더 이름 전부가 뒤 형식'은 맞지 않다. 2026-11-20 뒤의 설치 전 백업은 `<작업>_<YYYY-MM-DD>`이고, 그보다 앞선 모드 설치 백업(`B_…`·`C_…`·`U_…` 등)은 모드 이름을 쓴 폴더다. 그렇게 적었다 |

## 1. 항목별 결과

줄 번호는 그 절을 커밋한 시점의 것이다. 'HANDOFF'로 적은 것은 그 지적의 위치 가운데 `HANDOFF.md`·`CLAUDE.md`·`games/` 부분이 검수 세션 몫이라는 뜻이다(3절에 모음).

### 1-1. PCTF (커밋 `88b1b10`)

| ID | 결과 | 바꾼 파일과 줄 | 다시 센 방법·비고 |
| --- | --- | --- | --- |
| PCTF-D03 | 수정, HANDOFF | `docs/pctf-unsupported-features-plan.md` 29행(16350~ → 16351~) | `tools/pctf/pctf_const.py`를 불러 `E_FROM` = 16350 확인 |
| PCTF-D05 | 수정 | `docs/ui/02-screen-inventory.md` 5~7행·표 머리·시험 메뉴 절·데이터 자원 절, `docs/ui/00-ui-principles.md` 12행 | `build\fin4c\module\presentations.txt`의 `prsnt_pctf_` 13개, `VERSION` = 5 |
| PCTF-D09 | 수정 | `docs/ui/08-implementation-tracking.md` 31행·9.7~11단계 5줄·55행 | 옛 인계 문서 5-1절·5-4-1절, `docs/review/README.md` 6절, `FIREARM_2026-12-02.md` |
| PCTF-D10 | 수정 | `docs/ui/03-layout-spec.md` 66행, `docs/ui/05-ui-state-model.md` 39행, MVP 보고서 47행 | 주석으로 당시 값 표시 |
| PCTF-D11 | 수정 | `docs/ui/06-engine-limitations.md` 27행, `docs/ui/07-ui-test-cases.md` 시험 항목 머리말·표 머리·P-06 | |
| PCTF-D12 | 수정 | `tools/pctf/trees/README.md` 52행 | |
| PCTF-D13 | 수정 | MVP 보고서 97·99·116행 | `NO_UPGRADE_XP` 도입 커밋 `8ed1f44`(2026-11-26) |
| PCTF-D15 | 수정 | `docs/review/README.md` 43행 | `core_patch.py`에서 `mno_pctf_repair`가 여는 메뉴 확인 |

### 1-2. pandol 기능 이식 (커밋 `c340e7c`)

| ID | 결과 | 바꾼 파일과 줄 | 다시 센 방법·비고 |
| --- | --- | --- | --- |
| PF-D06 | 수정, HANDOFF | `tools/wbmerge/features.json`의 `note` 한 곳(5520행) | 지금 파일에는 '7명 모두' 문구가 없었다. `note`에 '같은 날 뒤 작업에서 이관, 7명 중 6명 이관·1명 미이식'을 덧붙였다. `note`는 코드가 읽지 않는다(검색). 고친 전후 JSON이 `note`만 다른 것 확인 |
| PF-D08 | 수정, HANDOFF | pandol 미이식 보고서 139행 | |
| PF-D09 | `NEEDS_CONTEXT` | 없음 | `features.json` 874행의 한국어 문구는 게임 메뉴에 나가는 글(`languages\ko\game_menus.csv`)이라 고치면 체인 출력이 달라진다. 바꿀 값은 확인했다: `용병 저격수` → `용병 석궁 명사수`, `용병 하사관` → `용병 미늘창병`(`build\fin4c\module\languages\ko\troops.csv` 125·119행). 게임 문구를 고쳐도 되는지 정해 주면 한 줄이다 |
| PF-D11 | 수정 | pandol 미이식 보고서: `## 설치 시 참고`를 출처 앞으로, T2~T5 줄 시점 표기, 채움 칸 67 → 당시 값 + 지금 53. 앞 보고서 머리말 한 줄 | `build\fin4c\module\variables.txt`의 `^ptw_pad_` 53개(지시서의 59는 `ps3` 기준), `tweaks_layout.json`의 `pad_vars` 14개 |

### 1-3. Pendor Tweaks (커밋 `2f6829c`)

| ID | 결과 | 바꾼 파일과 줄 | 다시 센 방법·비고 |
| --- | --- | --- | --- |
| PTW-D04 | 수정, HANDOFF | `docs/pendor-tweaks-design.md` 6절 4번(150행), `tools/wbmerge/README.md` 29행, `tools/build_complete.ps1` 11~12행(주석) | `var_baseline.txt`의 `^ptw_` 111줄 가운데 채움 칸 31 → 80, `latefix.py` 120행의 메시지 |
| PTW-D05 | 수정, HANDOFF | 설계서 15절·16-6절·17-7절의 세 목록에 '당시' 표시, 새 18절 '미확인 모음'(17줄) | 새 인계 문서는 설계서 18절을 가리키면 된다 |
| PTW-D07 | 수정, HANDOFF | 설계서 15절 머리의 '입력 칸' 문단 | 0절 참조 |
| PTW-D09 | 수정, HANDOFF | `tools/wbmerge/README.md` 29~30행 | 훅 종류·대상, 16·17절, 시험 1~10단계 |
| PTW-D10 | 수정 | 설계서 13절 표 8줄(해소·대체·닫음 표시) | |
| PTW-D11 | 수정, HANDOFF | 설계서 15절 관계 줄(260행) | `set_player_relation_with_faction`, DFES 훅, 11단계 `guard` |

### 1-4. 전체 아이템 상점·보석 주머니·후처리 (커밋 `98f2b8d`)

| ID | 결과 | 바꾼 파일과 줄 | 다시 센 방법·비고 |
| --- | --- | --- | --- |
| UIS-D02 | 수정, HANDOFF | `docs/uis-design.md` 10-5절 상태 행, 새 10-5-1절(슬롯 표), `tools/wbmerge/uis_patch.py` 머리말 | 슬롯 200~386, 빈 칸 204·205·335·339(코드) |
| UIS-D03 | 수정, HANDOFF | `docs/uis-design.md` 10-8절 | |
| UIS-D04 | 수정 | `docs/uis-design.md` 10-5절, `uis_patch.py` 머리말 | 스크립트 8개, 빠른 문자열 161개(`build\fin4c`의 `11_tweaks` 4,047 → `12_uis` 4,208), `INIT_VERSION` 3 |
| UIS-D05 | 수정, HANDOFF | `docs/uis-design.md` 10-3절, `uis_patch.py` 머리말 | |
| UIS-D06 | 수정, HANDOFF | `docs/uis-design.md` 10-12절 | `chain.py`, `build\fin5\11_tweaks` |
| UIS-D07 | 수정 | `docs/uis-design.md` 43행 | `troops.txt`에서 병종 번호와 같은 이름의 뒤 번호 확인 |
| UIS-D08 | 수정 | 접두사 보고서 41·47·109·118행 | |
| QGP-D01 | 수정 | `docs/qualis-stack-design.md` 5절 표 | |
| QGP-D02 | 수정 | `docs/qualis-stack-design.md` 4절 머리, 110·117·119·121·184행 | |
| LFX-D01 | 수정, HANDOFF | `tools/wbmerge/latefix.py` 23행(주석), `tools/build_complete.ps1` 19행(주석) | |

### 1-5. 기사단 요새 본편 (커밋 `47cd35d`)

| ID | 결과 | 바꾼 파일과 줄 | 다시 센 방법·비고 |
| --- | --- | --- | --- |
| OSO-D05 | 수정, HANDOFF | `docs/oso/README.md` 3절 `test_oso.py` 행 | 코드의 기본 입력은 12절에서 `fin5`로 |
| OSO-D06 | 수정 | `docs/oso/OSO_16_NEXT.md` 7·14·33행 | 다음 결정 A141 |
| OSO-D07 | 수정 | `docs/oso/README.md` 5·14·28행, 2절 OSO_23 행, 3절 생성기 10행 | |
| OSO-D08 | 수정 | `docs/oso/OSO_10_UI_UX.md` 2절·3절 표, 새 3-1절 | `oso_const.py`(`TB_H`, `GS_ROWS`, `OPS`, `RS_BASE`), `oso_screens.py`, `oso_meshes.py` 15행, 확장 생성기의 상수 |
| OSO-D09 | 수정 | `docs/oso/OSO_11_SAVE_COMPATIBILITY.md` 2~4절, 새 절 'OSO_19~OSO_23과 최종 검수' | `oso_layout.json` 226개(스크립트로 셈), `variables.txt` 2,716줄, `omcs_pad` 174개(2226~2399) |
| OSO-D10 | 수정 | `docs/oso/OSO_15_ORDER_PATROL.md` 1·2절 | `oso.json`의 `patrols`, `OP_MAX` |
| OSO-D11 | 수정 | `docs/oso/OSO_14_SETTINGS.md` 표·38행, `OSO_01_SYSTEM_ARCHITECTURE.md` 25행 | `make_params`(쪽 0 일반, 1~13 시설, 14 순찰대), `oso_c_*` 156개 |
| OSO-D12 | 수정 | `docs/oso/OSO_PLAN.md` 5행, `OSO_01_SYSTEM_ARCHITECTURE.md` 5행 | |
| OSO-D13 | 수정 | `docs/oso/OSO_05_FACILITIES.md` 화면 표 | 11절의 시설 화면 줄도 여기서 함께 반영 |
| OSO-D14 | 수정(지적과 다르게), HANDOFF | `docs/oso/OSO_23_PRESETS.md` '못 본 것' 문단 | 0절 참조. `test_oso_preset.py` 201~208행 |

### 1-6. 기사단 요새 확장 (커밋 `81f9b16`)

| ID | 결과 | 바꾼 파일과 줄 | 다시 센 방법·비고 |
| --- | --- | --- | --- |
| OSX-D01 | 수정, HANDOFF | `docs/oso/OSO_23_PRESETS.md` 새 8-1절 | `oso_layout.json`의 순번, `build\pk2`·`ps3`·`fin4c`의 `variables.txt` 2222·2227행 |
| OSX-D02 | 수정 | `docs/oso/OSO_18_EXPORT_IMPORT.md` 3절·9-1절·9-4절, `OSO_19_ORDERS.md` 3-2절 | `oso_eximp.py`의 가져오기 반복문. 가져오면 조건 없이 지부가 생기는 것이 의도인지는 사용자 결정이 필요하다(6절) |
| OSX-D04 | 검수 세션 몫 | 없음 | 위치가 `HANDOFF.md`뿐이다. 참고로 `OSO_11`의 새 절에 되돌리기 경고를 적었다 |
| OSX-D05 | 수정 | `docs/oso/OSO_20_ORDERS_RECHECK.md` 5절·7-2절·7-3절 | 0절 참조. `oso_ch_rank`·`oso_ch_state`는 시험 파일 검색 0건 |
| OSX-D06 | 수정, HANDOFF | `docs/oso/OSO_23_PRESETS.md` 9절 | 54건 = `build\fin4c\logs\summary.txt`의 `exit=` 줄 수 |
| OSX-D07 | 수정 | `tools/wbmerge/oso_sets.py` 머리말(문서 문자열 7 → 8), `OSO_20_ORDERS_RECHECK.md` 5·6절 | `oso_cheat.VARS_FILE` |
| OSX-D08 | 수정, HANDOFF | `docs/oso/OSO_19_ORDERS.md` 12행 | |
| OSX-D09 | 수정(지적과 다르게) | `docs/oso/OSO_10_UI_UX.md` 1-1절의 알림 구역 줄(x 20~360으로 통일, 다른 표기가 남은 곳을 적음) | 0절 참조. 시험의 구역 상수(`test_oso.ZONE` 등)가 x 20~360인 것 확인 |
| OSX-D10 | 수정 | `docs/oso/OSO_18_EXPORT_IMPORT.md` 7절 | |

### 1-7. 기사단 군사 지휘 (커밋 `32b696b`)

| ID | 결과 | 바꾼 파일과 줄 | 다시 센 방법·비고 |
| --- | --- | --- | --- |
| OMCS-D01 | 수정 | `docs/omcs/OMCS_16_MANIFEST.md` 전체(80줄) | `py -I -X utf8 tools/wbmerge/omcs_manifest.py build/fin4c/16_oso build/fin4c/17_omcs`로 다시 만듦: 스크립트 197, 변수 176(2400~2575), 병종 65, 화면 24, 빠른 문자열 1,282 |
| OMCS-D02 | 수정, HANDOFF | `docs/omcs/OMCS_06_NEXT.md` 1·2절, `docs/omcs/README.md` 5행 | |
| OMCS-D03 | 수정 | `docs/omcs/OMCS_06_NEXT.md` 57행 | 코드의 기본 입력은 12절에서 `fin5`로 |
| OMCS-D05 | 수정 | `docs/omcs/OMCS_06_NEXT.md` 3절 슬롯 지도 | `omcs_ui_order.py` 10~12행, `omcs_order.py` 17행, `oso_const.LOG_KINDS` |
| OMCS-D06 | 수정 | `docs/omcs/OMCS_06_NEXT.md` 3절 파일 표·2절 | 0절 참조 |
| OMCS-D07 | 수정 | `docs/omcs/OMCS_DECISIONS.md` B1·B2 주석, `OMCS_PLAN.md` 26행 | 다시 만든 MANIFEST 1절 |
| OMCS-D08 | 검수 세션 몫 | 없음 | 위치가 `HANDOFF.md`뿐이다. `OSO_22`의 두 줄은 이미 '해석기 시험, 게임 미확인'이다 |

### 1-8. 중립 세력 국가화 (커밋 `5d1bde6`)

| ID | 결과 | 바꾼 파일과 줄 | 다시 센 방법·비고 |
| --- | --- | --- | --- |
| DFES-D01 | 수정, HANDOFF | `docs/dfes/DFES_05_RECHECK.md` 5행 | '지금 설치본은 `HANDOFF.md` 1절 참조, 최종 빌드 `build\fin5`' |
| DFES-D02 | 수정 | `DFES_05_RECHECK.md` 8절 인용문(156행) | `backup\`의 폴더 이름을 읽어 확인(2026-12-02 뒤 `ei`·`firearm`·`orders`·`recheck`·`gq`·`ps`·`final`). 당시 절차는 '2026-12-02 당시'로 남겼다 |
| DFES-D03 | 수정 | `docs/dfes/DFES_01_DESIGN.md` 69행 | `build\fin4c\module\variables.txt` 끝: `dfes_appear`~`dfes_heal` 2708~2714, `dfes_pad_v7` 2715 |
| DFES-D04 | 수정(폴더 삭제는 안 함), HANDOFF | `DFES_05_RECHECK.md` 5절 변이 행(100행), 새 5-1절(106~134행), 알려진 한계(161~163행), `DFES_03_LOG.md` 116행 | 아래 '변이 전수' 참조 |
| DFES-D06 | 수정 | `DFES_03_LOG.md` 5행, `DFES_05_RECHECK.md` 새 2-1절(29~40행) | `build\fin4c`의 `base17`과 `module`을 견줘 바뀐 txt 12개, `scripts.txt`의 `dfes_` 이름 45개, 화면 3개, `meshes.txt` 897 → 913 |
| DFES-D07 | 수정, HANDOFF | `DFES_05_RECHECK.md` 5절 `test_dfes.py` 행(99행) | 기본값은 12절에서 `build\fin5\base17`로 |
| DFES-D08 | 수정 | `docs/review/antigravity/review_dfes_code.md` 1~2행, `review_dfes_ui.md` 3~4행 | 링크 47곳·26곳이 `build/dfes_review`를 가리킴 |
| DFES-D09 | 수정 | `DFES_05_RECHECK.md` '고치지 않은 지적' 표에 8줄(71~78행) | 근거 칸의 판정대로. 코드 15(b)·18은 지금 코드에서 다시 봤고(`dfes_keep`의 안 쓰는 덧셈만 다시 확인하지 않음), ?4·?6·?10은 '판정하지 못함'으로 적었다 |
| DFES-D10 | 수정, HANDOFF | `DFES_05_RECHECK.md` 4절(92행)·7절(151행) | `dfes_ui.py` 244·248행, 커밋 `af15a96` |

변이 전수(DFES-D04): `FULL=1 PART=10,0`~`10,9`의 10조각을 한꺼번에 돌렸다(입력 `build\fin4c\base17`, 조각마다 81개, 874~927초, 모두 exit 0). 810개 중 29개를 못 잡았다(조각별 4·3·2·3·1·5·2·4·5·0). 29개는 `module`의 `scripts.txt`를 풀어 연산 순번으로 하나씩 읽고 `DFES_05_RECHECK.md` 5-1절에 스크립트별로 적었다: `dfes_marshal` 6, `dfes_fall` 5, `dfes_found` 4, `dfes_keep` 4, `dfes_hero_party` 3, `dfes_step` 2, `dfes_of_party`·`dfes_appoint`·`dfes_dismiss`·`dfes_dead`·`dfes_villages` 각 1. 2026-12-02의 39개(옛 로그 `build\dfes_review\mut\0~9.log`를 다시 집계)와 견주면 `dfes_wars` 4, `dfes_census` 3, `dfes_fate` 1, `dfes_mend` 1, `dfes_keep` 1이 줄었다.

### 1-9. 빌드 체인·공통 도구·문서 전반 (커밋 `6867c72`, DOC-D14·D15는 `47cd35d`·`32b696b`)

| ID | 결과 | 바꾼 파일과 줄 | 다시 센 방법·비고 |
| --- | --- | --- | --- |
| DOC-D13 | 수정 | `tools/wbmerge/README.md` 32~35행(chain·아이콘·runall·oso_const), 38~48행(새 행 8개, `oso_patch`·`omcs_patch`·`dfes_patch`), 55~59행(postfix·latefix·port_skin_hair·test_build_tools·decompile), 75행(시험 결과 안내), 보완 이력(날짜 순, 잘못 붙은 항목 옮김) | 낡은 수치(아이콘 64개, 변수 174개, P1~P20)는 빼고 기준 파일을 가리켰다. 행에 적은 파일 41개가 모두 있는지 확인. 시험 건수는 `build\fin4c\logs\summary.txt` 54건 |
| DOC-D14 | 수정 | `docs/oso/README.md`(1-5절 OSO-D07과 같은 줄) | 5절 커밋에서 처리 |
| DOC-D15 | 수정 | `docs/oso/OSO_16_NEXT.md` 7·14행, `docs/omcs/README.md` 5행, `OMCS_06_NEXT.md` 12행 | 5절·7절 커밋에서 처리 |
| DOC-D16 | 수정 | `docs/review/README.md` 27·126·130행 | `chain.py`의 `base14`~`base17` |
| DOC-D17 | 수정 | `docs/dfes/README.md` 16~23행(설치 상태 문단, `## 출처`) | 출처 절을 넣는 쪽으로 했다(`CLAUDE.md` 예외는 필요 없음) |
| DOC-D20 | 수정, HANDOFF | `docs/backup-rollback.md` 27행 | 0절 참조. `backup\` 폴더 이름을 읽어 확인 |

### 1-10. 남김으로 판정한 코드 지적 (커밋 `417997a`)

| ID | 결과 | 바꾼 파일과 줄 |
| --- | --- | --- |
| DFES-C07 | 수정 | `docs/dfes/DFES_01_DESIGN.md` 71~73행(새 `## 알려진 한계`). `oso_const.RAIDER_FACS` 15개 가운데 DFES 세력 6개 |
| DFES-C06 | 수정 | `docs/dfes/DFES_05_RECHECK.md` 164행 |
| BLD-C02·BLD-C09 | 수정 | `docs/pendor-tweaks-design.md` 526~529행(새 `## 알려진 한계`), `tools/wbmerge/README.md` 29행·85~88행 |
| OSX-C13 | 수정 | `docs/oso/OSO_23_PRESETS.md` 192~194행, `OSO_15_ORDER_PATROL.md` 76~78행(측정표는 11절에서 `OSO_23` 6-1절에) |
| PF-C14(남은 것) | 수정 | `tools/wbmerge/README.md` 89행 |

### 1-11. 수정 지시서 3~5로 바뀐 결정과 동작 (커밋 `f8b546b`, 보충 `1e03349`, 표본 변이는 `5d1bde6`)

지시서 표의 23줄을 순서대로 적는다. 모두 `수정`이다. 값은 `FIX_REPORT_3.md`·`FIX_REPORT_4.md`·`FIX_REPORT_5.md`와 지금 코드에서 확인했다.

| 줄 | 바꾼 파일과 줄 |
| --- | --- |
| 1 결정 A140 | `docs/oso/OSO_DECISIONS.md` 128행, `OSO_23_PRESETS.md` 41·81행·5-3절, `docs/oso/README.md` 14행(A120~A140), `OSO_10_UI_UX.md` 2절 '붉은 글자' |
| 2 `num` 높이 배율 | `OSO_10_UI_UX.md` 48행(0절 참조) |
| 3 알림 구역·복귀 버튼·쪽 넘김·확인 패널·수치 설정 배치 | `OSO_10_UI_UX.md` 32~33행(1-1절), 54~57행(2절) |
| 4 PCTF 화면 이름·격자·버튼 | `docs/ui/08-implementation-tracking.md` 37·45·49·51행, 새 절 `2026-12-04 최종 검수`(85~96행) |
| 5 PCTF 수정 4의 나머지 | 같은 절, 새 `## 알려진 한계` |
| 6 `봉신 칭호 설정` | pandol 미이식 보고서 새 7-1절(317행~) |
| 7 Pendor Tweaks 화면 | `docs/pendor-tweaks-design.md` 새 19-1절(489행~) |
| 8 DFES 복귀 버튼·모래시계 색 | `docs/dfes/DFES_05_RECHECK.md` 4절(72행) |
| 9 pandol 수정 5의 동작 | pandol 미이식 보고서 새 7-2절·7-3절 |
| 10 DFES 변이 표본 4개 | `DFES_05_RECHECK.md` 5-1절 끝의 표와 `## 알려진 한계`(커밋 `5d1bde6`). 4개 모두 전수 29개 안에 있다: `dfes_hero_party` 13·`dfes_found` 337·`dfes_marshal` 48은 시험이 안 보는 곳, `dfes_villages` 32는 동작이 같은 변이 |
| 11 Pendor Tweaks 배율 계산 | `docs/pendor-tweaks-design.md` 새 19-2절(변수 1680~1685, 병종 슬롯 906~908·181) |
| 12 전체 아이템 상점 | `docs/uis-design.md` 10-2절 표(288·291행), 새 10-13절(454행~) |
| 13 보석 주머니 | `docs/qualis-stack-design.md` 78·114·259행 |
| 14 OSO 수치 설정·치트·프리셋 | `OSO_14_SETTINGS.md` 27행(OSO-C03), `OSO_19_ORDERS.md` 53행(OSX-C12), `OSO_23_PRESETS.md` 5-3절(OSX-C07)·새 6-1절(OSX-C13), `OSO_20_ORDERS_RECHECK.md` 86행 |
| 15 OMCS 지휘관 이름·쪽 수 | `docs/omcs/OMCS_06_NEXT.md` 새 8절의 두 줄, `OMCS_05_COMMANDERS.md` 20행 |
| 16 DFES 상태 전환 | `docs/dfes/DFES_01_DESIGN.md` 4절 표 34·37행 |
| 17 공통 도구 | `OSO_10_UI_UX.md` 새 6-1절 |
| 18 시설 화면 | `OSO_10_UI_UX.md` 6-2절 시설 줄, `OSO_05_FACILITIES.md`(커밋 `47cd35d`) |
| 19 주둔군 정렬 표시 | `OSO_04_GARRISON.md` 73행, `OSO_10_UI_UX.md` 3-1절(슬롯 909)·6-2절 |
| 20 OSO 화면 변화 | `OSO_10_UI_UX.md` 6-2절, `OSO_01_SYSTEM_ARCHITECTURE.md` 222행, `OSO_14_SETTINGS.md` 17행, `OSO_15_ORDER_PATROL.md` 69행, `OSO_18_EXPORT_IMPORT.md` 134행, `OSO_23_PRESETS.md` 83행·5-3절·146·150행 |
| 21 OMCS 화면 변화 | `OMCS_06_NEXT.md` 새 8절(138행~), `OMCS_04_BASE.md` 26행, `OMCS_09_AI.md` 24행, `OMCS_11_SIEGE.md` 40행 |
| 22 다시 쓴 문구 레코드 5개 | `OSO_10_UI_UX.md` 새 6-4절, `OMCS_06_NEXT.md` 8절 |
| 23 화면 용어 | `OSO_10_UI_UX.md` 6-3절, `qualis-stack-design.md` 259행, `uis-design.md` 10-13절, `docs/ui/08`의 최종 검수 절, `docs/ui/03-layout-spec.md` 9·40행과 `04-interaction-contracts.md` 7·23행(커밋 `1e03349`) |

### 1-12. 시험 기본 입력 (커밋은 4절)

결과: 수정. 2절에 파일·줄·명령·결과를 적었다.

### 1-13. 인계 문서의 절 번호 (커밋 `b11badf`)

결과: 수정(안에 `NEEDS_CONTEXT` 두 줄, 검수 세션 몫 한 파일). `docs/`(`docs/final/`·`docs/archive/` 제외)·`reports/`·`tools/`를 `HANDOFF`로 찾아 한 줄씩 가렸다.

| 가름 | 바꾼 곳 |
| --- | --- |
| 작업 기록 → `docs/archive/HANDOFF_2026-12-03.md`의 같은 절 | `docs/dfes/DFES_00_REVIEW.md` 13행, `docs/oso/OSO_20_ORDERS_RECHECK.md` 11·16행, `OSO_21_ORDER_QUEST_CHEAT.md` 18·25·27행, `OSO_22_PATROL_BASE_PICK.md` 15·22행, `OSO_23_PRESETS.md` 18·25행, `docs/ptw-build-time-plan.md` 44·76행 |
| 지금 상태 → 새 판의 절 | `docs/oso/OSO_16_NEXT.md` 36행(7절), `docs/ui/08-implementation-tracking.md` 5행(1절), `docs/pendor-tweaks-design.md` 14행(6절)·41행(4절)·56·195행(2절), `docs/uis-design.md` 16·18행(6절)·242행(4절) |
| 문서를 쓸 당시의 근거 → 옛 판의 절 | `docs/pendor-tweaks-design.md` 15행, `docs/uis-design.md` 20·21행 |
| 그대로 둠(새 판에서도 번호가 같다) | `docs/oso/OSO_00_SOURCE_AUDIT.md` 14행(2절), `OSO_PLAN.md` 93행(2절), `pendor-tweaks-design.md` 27~29행(1절), `uis-design.md` 222행(2절), pandol 미이식 보고서 두 곳(2절), `tools/build_complete.ps1` 228행(2절) |
| `NEEDS_CONTEXT` | `docs/oso/OSO_PLAN.md` 27행과 `docs/ptw-build-time-plan.md` 54행의 "HANDOFF 6절 방식". 옛 6절('주의')에는 그 방식(설치본 `menus.txt`에 임시 선택지를 넣었다 되돌리고 compare 0을 확인)이 없고, 그 글은 옛 판 5-2-1절 끝에 있다. 시험 방법(새 3절)인지 주의(새 8절)인지 기록(옛 판)인지 가릴 수 없었다 |
| 검수 세션 몫 | `docs/FEATURES.md` 21·22행("`HANDOFF.md` PCTF 절"·"pandol 절") |

1~9절에서 이미 고친 줄(`DFES_05_RECHECK.md` 5행 등)은 다시 고치지 않았다.

## 2. 12절: 시험 기본 입력

`tools/` 전체를 `ps3`으로 찾아 기본 입력을 가리키는 18곳(시험 13개)을 `fin5`로 바꿨다. 바꾼 뒤 `tools/` 아래에 `ps3`은 남지 않았다(`--compare`의 기준 빌드는 `tools/`의 파일에 적혀 있지 않다).

| 파일(`tools/wbmerge/`) | 줄 | 바꾼 것 |
| --- | --- | --- |
| `test_dfes.py` | 13 | 기본 입력 `build/fin5/base17` |
| `test_latefix.py` | 7, 23 | 머리말, 기본 입력 `build/fin5/12_uis` |
| `test_omcs.py` | 19 | 기본 입력 `build/fin5/base16` |
| `test_omcs_core.py` | 14 | 같음 |
| `test_oso.py` | 3, 35 | 머리말, 기본 입력 `build/fin5/base15` |
| `test_oso_eximp.py` | 3, 26 | 같음 |
| `test_oso_orders.py` | 3, 28 | 같음 |
| `test_oso_cheat.py`, `test_oso_gmq.py`, `test_oso_pick.py`, `test_oso_preset.py`, `test_oso_sets.py` | 3 | 머리말의 기본 입력 표기 |
| `test_ui_icons.py` | 2, 12 | 머리말, 기본 입력 `build/fin5/module` |

고친 시험은 하나씩 차례로 돌렸다(도는 동안 `tools/`를 고치지 않음). 명령은 `NOMUT=1 py -I -X utf8 tools/wbmerge/<시험> build/fin4c/<폴더>`다.

| 시험 | 입력(`build\fin4c\`) | 결과 |
| --- | --- | --- |
| `test_latefix.py` | `12_uis` | exit 0, 통과 |
| `test_ui_icons.py` | `module` | exit 0, 통과 |
| `test_oso_sets.py` | `base15` | exit 0, 통과 |
| `test_oso_cheat.py` | `base15` | exit 0, 통과 |
| `test_oso_eximp.py` | `base15` | exit 0, 통과 |
| `test_oso_gmq.py` | `base15` | exit 0, 통과 |
| `test_oso_pick.py` | `base15` | exit 0, 통과 |
| `test_oso_preset.py` | `base15` | exit 0, 통과 |
| `test_oso_orders.py` | `base15` | exit 0, 통과 |
| `test_omcs_core.py` | `base16` | exit 0, 통과 |
| `test_dfes.py` | `base17` | exit 0, 기능 시험 통과(변이 단계는 `NOMUT=1`로 건너뜀) |
| `test_omcs.py` | `base16` | exit 0, 통과 |
| `test_oso.py` | `base15` | exit 0, 통과 |

인자 없는 실행은 `build\fin5`가 없어 돌리지 않았다. 검수 세션이 `build\fin5`를 만든 뒤 확인한다.

1~9절에서 주석·문서 문자열을 고친 `tools/` 파일과 돌린 시험:

| 파일 | 바꾼 것 | 시험과 결과 |
| --- | --- | --- |
| `tools/wbmerge/features.json` | `note` 한 곳 | `test_port_features.py build/fin4c/09_pctf --quick` 통과 |
| `tools/wbmerge/uis_patch.py` | 머리말 | `test_uis.py build/fin4c/11_tweaks`(`NOMUT=1`) exit 0, 통과(299초) |
| `tools/wbmerge/latefix.py` | 23행 주석 | `test_latefix.py build/fin4c/12_uis` exit 0, 통과 |
| `tools/wbmerge/oso_sets.py` | 문서 문자열 | `test_oso_sets.py build/fin4c/base15` exit 0, 통과 |
| `tools/build_complete.ps1` | 11~12·19행 주석 | `test_build_tools.py` exit 0 |
| `tools/pctf/trees/README.md`, `tools/wbmerge/README.md` | 문서 | 해당 없음 |

체인 출력의 동일성: 생성기 쪽 파일을 고친 뒤 `py -I -X utf8 tools/wbmerge/chain.py <임시 폴더> --compare build\fin4c\module`을 돌렸다. exit 0, 102초, `다른 txt 0`. 단계 폴더까지 전체 1,363개 파일 가운데 1,362개가 `build\fin4c`와 바이트까지 같고, `10_features_log.json` 하나는 바이트가 다르지만 JSON 내용은 같고 키 순서만 다르다(`build\fin4`·`fin4b`·`fin3b`의 같은 파일과도 내용이 같다). 임시 폴더에 연결 폴더는 남지 않았다. 출력은 `build\` 밖 임시 폴더에 만들었다.

바꾼 파일 전체의 제어 문자와 줄 끝(CRLF·LF 섞임)을 검사했다: 0건.

## 3. 검수 세션 몫

`HANDOFF.md`·`CLAUDE.md`·`games/`·`docs/FEATURES.md`는 고치지 않았다. 새 인계 문서를 쓸 때 반영할 지적이다.

| 지적 | 반영할 것 |
| --- | --- |
| PCTF-D03 | 편집 가능 장비 번호 16351~ |
| PF-D06, PF-D08 | 동료 이관 7명 중 6명·1명 미이식, 부분 확인 표기 |
| PTW-D04, PTW-D05, PTW-D07, PTW-D09, PTW-D11 | `-NoTweaks` 불가, 미확인 목록은 설계서 18절, 입력 칸, 훅 종류, 관계 보호 |
| UIS-D02, UIS-D03, UIS-D05, UIS-D06 | 슬롯 범위, 저장·재로드 문장, 구매 방식, 다시 만들기 |
| LFX-D01 | 14단계 설명 |
| OSO-D05, OSO-D14 | 시험 기본 입력, 프리셋 순찰대의 시험 상태 |
| OSX-D01, OSX-D04, OSX-D06, OSX-D08 | 변수 번호, 되돌리기 경고, 시험 건수 54, 당시 설치본 |
| OMCS-D02, OMCS-D08 | 설치본·입력, 게임 미확인 표기 |
| DFES-D01, DFES-D04, DFES-D07, DFES-D10 | 설치본, 변이 810개 중 29개(`DFES_05` 5-1절), 시험 입력, 목록 바탕 미확인 |
| DOC-D20 | 백업 이름 형식(`games/` 쪽) |
| 13절 | `docs/FEATURES.md` 21·22행의 절 이름. 새 판 6절(결정)·7절(남은 일)에 13절이 가리킨 내용이 있어야 한다 |

## 4. 커밋 목록

| 커밋 | 내용 |
| --- | --- |
| `88b1b10` | 1절 PCTF |
| `c340e7c` | 2절 pandol 기능 |
| `2f6829c` | 3절 Pendor Tweaks |
| `98f2b8d` | 4절 상점·보석 주머니·후처리 |
| `47cd35d` | 5절 기사단 요새 본편(DOC-D14, DOC-D15의 OSO 쪽 포함) |
| `81f9b16` | 6절 기사단 요새 확장 |
| `32b696b` | 7절 기사단 군사 지휘(DOC-D15의 OMCS 쪽 포함) |
| `f8b546b` | 11절 |
| `b11badf` | 13절 |
| `1e03349` | 11절 보충(PCTF 화면 명세의 버튼 이름) |
| `5d1bde6` | 8절 중립 세력 국가화(11절의 표본 변이 포함) |
| `6867c72` | 9절 빌드 체인·공통 도구 |
| `417997a` | 10절 알려진 한계 |
| `7661590` | 12절 시험 기본 입력 |
| (이 파일의 커밋) | 보고서 |

푸시·병합은 하지 않았다. 추적되지 않는 `docs/final/11_fix/FIX_ORDER_6.md`는 건드리지 않았다.

## 5. 하지 못한 것과 까닭

| 항목 | 까닭 |
| --- | --- |
| PF-D09 | 게임 문구라 체인 출력이 달라진다(`NEEDS_CONTEXT`) |
| 13절의 두 줄 | 어느 절을 가리키는지 가릴 수 없다(`NEEDS_CONTEXT`) |
| DFES-D04의 로그 폴더 삭제 | `build\`는 읽기 전용이다 |
| 인자 없는 시험 실행, `build\fin5` 수치 대조 | `build\fin5`가 아직 없다 |
| 게임 확인 | 게임을 실행하지 않는 작업이다. 문서에 '게임에서 보지 않음'으로 적은 곳은 그대로다 |

## 6. 검수 세션이 다시 볼 곳

| 곳 | 볼 것 |
| --- | --- |
| 시험 공백(시험 보강은 이 지시서 범위 밖) | (1) DFES 못 잡은 변이 29개 가운데 '시험이 안 보는 곳'(표본에서는 `dfes_hero_party` 13, `dfes_found` 337, `dfes_marshal` 48). (2) 프리셋 순찰대가 출동한 뒤 구할 수 없게 된 병종의 보충(`oso_ps_opfill`)을 건너뛰는지. (3) 치트 `oso_ch_rank`·`oso_ch_state`를 켠 동작 |
| 사용자 결정 | OSX-D02: 가져오기로 조건 없이 개인 기사단 지부가 생기는 것이 의도인지. DFES-D04: `build\dfes_review`를 지울지. PF-D09: 게임 문구를 고칠지 |
| A140과 프리셋 카드 | 목록 줄은 흐린 색 + `사용 불가`이고, 고른 프리셋 카드의 병종별 판정 표시는 `OSO_23_PRESETS.md` 5-3절에 적은 대로다. 결정 문구와 화면이 맞는지 한 번 더 본다 |
| `docs/oso/OSO_19_ORDERS.md` 51행 | "수치 설정 13쪽(개인 기사단 지부)"은 지금 쪽 구성(일반 1 + 시설 13 + 순찰대 1)으로는 14쪽으로 보인다. 지적 표에 없어 고치지 않았다 |
| `tools/wbmerge/oso_gmq.py` 217행 | 주석의 `x 0~380`(OSX-D09) |
| `docs/ui/03`·`04` | 머리 주석과 `캠프로`만 고쳤다. 설계 때 라벨을 더 고칠지 |
| `docs/backup-rollback.md` 27행 | 범용 절차 문서의 이름 규칙을 이 저장소의 실제 형식으로 바꿨다. 게임별 예외로 두는 편이 낫다면 `games/` 쪽으로 옮긴다 |
| 게임 미확인으로 적은 것 | DFES 목록 바탕(`list_well`), Pendor Tweaks 소제목·버튼 폭, DFES-C07의 장면 |

## 출처

- 지시서: `docs/final/11_fix/FIX_ORDER_2.md`
- 바뀐 값의 근거: `docs/final/11_fix/FIX_REPORT_1.md`·`FIX_REPORT_3.md`·`FIX_REPORT_4.md`·`FIX_REPORT_5.md`, 단위별 `docs/final/01_pctf`~`09_build_docs`의 `2_WORK.md`
- 산출물: `build\fin4c`의 단계 폴더·`base14`~`base17`·`module`·`logs\summary.txt`, 옛 변이 로그 `build\dfes_review\mut\0.log`~`9.log`(읽기만 함)
- 코드: `tools/wbmerge/`, `tools/pctf/`
