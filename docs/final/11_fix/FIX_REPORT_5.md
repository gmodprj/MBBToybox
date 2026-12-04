# 수정 보고서 5 — 남긴 지적 재판정분

Dec 04, 2026 · @claude

수정 지시서 `FIX_ORDER_5.md`의 35건을 브랜치 `fix/final-audit-5`(`db1dd8b`에서 분기)에서 수행한 결과다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준 빌드 `build\ps3`, 앞 빌드 `build\fin1`, 기준일 2026-12-04. 검수 세션의 재확인에서 한 건(PF-N03)이 더해져 모두 36건이다. 결과는 수정 36건, `NEEDS_CONTEXT` 0건, 고치지 않음 0건이다(PF-C10은 `all` 쪽을 고쳤고 `replace` 쪽은 검수 세션이 수정 불필요로 닫았다. 8절의 3건은 지시대로 고치지 않았고 OSX-C13은 측정만 했다). 35건을 넣은 빌드는 `build\fin2`, PF-N03까지 넣은 마지막 빌드는 `build\fin2b`이고 시험 결과는 3절에 있다. 게임 안 확인은 하지 않았다(지시 범위 밖).

## 0. 검수 세션이 먼저 볼 것

지시서의 글과 다르게 했거나, 지시서의 전제가 코드와 맞지 않았던 곳이다.

| 항목 | 내용 |
| --- | --- |
| QGP-C02 | 지시서의 통과 조건 "주머니 0·꺼낸 몫 2·낱개 5에서 3개를 쓰면 … 합계 4"는 셈이 맞지 않는다(5 - 3 = 2). 시험은 주머니 0·꺼낸 몫 2·합계 2로 넣었다(낱개 5 가운데 꺼낸 몫이 아닌 3개가 주머니로 모였다가 그 3개가 빠진다) |
| OSX-C12 | 지시서는 "요새(공사 상태를 적는 그 대상)"의 빈 슬롯이라고 했는데, 공사 상태는 슬롯이 아니라 전역 변수(`oso_build_*`)에 있다. 글자대로 요새 파티 `p_snake_stronghold`의 파티 슬롯 902에 적었다. 지시서의 줄 밖인 `oso_screens.py`의 취소 확인 패널 문구(돌려받는 보석 수)도 같은 값으로 바꿨다 |
| OSO-C03 | 새 스크립트를 만들지 않고 `oso_cfg_load`·`oso_cfg_save` 안에 순서 맞춤 연산을 넣었다(16단계에 스크립트를 더하면 17·18단계 스크립트 번호가 밀려 세이브 호환이 깨진다). 설정을 바꾸는 길(설정 화면, 쪽·전체 기본값, 설정 묶음 가져오기)은 모두 바로 뒤에 `oso_cfg_save`를 부른다. 화면에서는 뒤 등급 줄의 숫자와 범위 글도 같이 고친다 |
| OSX-C10 | 글자 레지스터를 s7→s0, s8→s3, s6→s4로 옮겼다. 지시서의 줄(68~74) 밖인 `gq_where`(52줄, `{s6}`)도 통과 조건("`{s6}`~`{s8}` 없음") 때문에 같이 바꿨다 |
| OSX-C05 | 지시서의 네 곳만 `splice()`로 바꿨다. `extracted_hooks`의 무조건 덧붙이기 세 곳(연산 튜플에 붙인다)은 지시서 목록에 없어 그대로다 |
| OMCS-C07 | 연산 글자가 한 스크립트에 여러 번 나오는 것이 있어(`eq :l1 0` 5번, `val_min :l7 10` 14번 등) (스크립트, 연산 글자)만으로는 지금 순번이 가리키는 연산을 집을 수 없다. 그런 것은 (스크립트, 연산 글자, 몇 번째)로 적었다 |
| OMCS-C05 | 검사는 OMCS 쪽(`omcs_ui.py`)에만 넣었다. `oso_screens.py` 24~25줄의 제목 함수는 바꾸지 않았다(OSO 자기 화면은 시설 수를 넘는 쪽을 모두 `cfg_pgop` 제목으로 받는다) |
| DFES-C03 | `dfes_sweep`의 기존 지우기는 쇠퇴·멸망 상태에서만 돈다. 무너진 직후는 중립 상태라 틀 목록에 상단을 더하는 것만으로는 통과 조건이 서지 않는다. 그래서 따로 한 블록을 두었다: 국가가 아닌 상태(중립·쇠퇴·멸망)이면 그 세력의 상단 틀을 지운다. 조건은 `dfes_fall`의 것과 같다(전투 중이면 둔다. 거리·확률 조건은 없다) |
| DFES-C04 | 판정은 원본의 포로 칸(병종 슬롯 8)으로 하되, 그 칸의 부대가 살아 있고 실제로 그 병종을 포로로 데리고 있을 때만 포로로 본다(칸만 남은 경우는 고치기 전처럼 부대를 받는다) |
| BLD-C09 | `[Parameter(Mandatory)]` 대신 기본값을 없애고 빈 값이면 `throw`하게 했다(필수 매개변수 선언은 대화형 창에서 오류 대신 입력을 기다린다) |
| PF-C10 | `mode: replace` 훅 7개가 지금 정의에 `expect` 없이 있다. "지금 정의는 모두 통과"와 부딪혀 `replace` 쪽은 넣지 않았다. 재확인에서 검수 세션이 수정 불필요로 닫았다(`replace`는 anchor를 정확히 한 곳에서 찾아 그 길이만큼만 바꾸므로 anchor가 `expect` 구실을 한다) |

## 1. 항목별 결과

줄 번호는 그 절을 커밋한 시점의 것이다. "전/후" 열은 재현 시험이 고치기 전에 실패하고 고친 뒤 통과하는 것을 실제로 돌려 확인했는지다. 고치기 전 실행은 생성기 파일만 고치기 전 판으로 되돌린 임시 사본에서 했다(`git stash`를 쓰지 않았다).

### 1-1. pandol 기능 이식 (커밋 `dce0fde`, PF-N03은 `bc08620`)

시험은 모두 `test_port_features.py`의 `audit5_tests`(`bc08620` 기준 487~643줄, `--audit5`로 이것만 돌릴 수 있다)에 있다. PF-C06·C08·C09·C10·C11·C14는 생성기 네 파일을 `db1dd8b` 판으로 되돌린 임시 사본에서 `--audit5`를 돌려 실패 9건을 확인했다. PF-C07·N01·N02의 시험은 번역 csv 입력(`build\pandol_overlay`)을 저장소 기준 경로로 찾아서 임시 사본에서는 돌지 않았다. 이 셋의 고치기 전 상태는 `build\fin1`의 시험 기록(남은 범위 경고 5건, `FIX_REPORT_1.md` 3-2절)과 `build\fin1\module\languages\en\quick_strings.csv`의 번역 줄로 확인했다.

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| PF-C06 | 수정 | `pf_hooks.py` 377~380, 416~418, 487~490 | `PF-C06: 편집 0개일 때 … 자리표`, `PF-C06: … 단순 트리거·트리거 수 … 전체 선택` | 확인 |
| PF-C08 | 수정. 고치기 전 빌드에서 배치 경고는 0건이었다 | `port_features.py` 840~857 | `PF-C08: 지금 배치로 …`, `PF-C08: 어긋난 배치로도 성공 종료`, `PF-C08: --update-layout 없이 배치 파일이 바뀜` | 확인 |
| PF-C09 | 수정 | `pf_hooks.py` 311~316, 326, 346, `port_features.py` 802~805 | `PF-C09: 선택지 조건 …, 설정 화면 변수 …` | 확인 |
| PF-C10 | `all`은 수정, `replace`는 수정 불필요(검수 세션 판정) | `pf_hooks.py` 56~59, `features.json` 453~455, 775~777(`expect` 보탬) | `PF-C10: expect 없는 mode all 훅 …` | 확인 |
| PF-C11 | 수정 | `port_features.py` 326~328 | `PF-C11: 장면 칸에 값이 있는 병종이 통과함` | 확인 |
| PF-C14 | 수정 | `port_skin_hair.py` 19, 43~54, 74 | `PF-C14: 줄 끝 … 입력의 결과가 다름`, `PF-C14: 리소스 줄이 없는 입력이 통과함` | 확인 |
| PF-C07(남은 부분) | 수정 | `port_features.py` 161~167, 187, 442~480 | `PF-C07: 동료 대화의 범위 경고가 남음` 등 5개 | 전: fin1의 범위 경고 1건. 후: 통과 |
| PF-N01 | 수정(목록 비교로 바꿈) | `port_features.py` 위와 같은 자리, `test_port_features.py` 202~203 | `PF-N01: lance_broke 범위 경고가 남음` 등 2개, `남은 범위 경고` | 전: fin1의 범위 경고 4건. 후: 통과 |
| PF-N02 | 수정 | `port_features.py` 464~480 부근의 번역 처리 | `PF-N02: 병사 합류 알림 … 채우지 않는 곳`, `PF-N02: 병사 합류 번역 줄`, `PF-N02: 다른 번역 줄이 pandol 번역과 다름` | 전: fin1의 번역 줄. 후: 통과 |
| PF-N03(재확인에서 더함) | 수정 | `port_features.py` 167~170(`KO_FIX`에 한 줄과 근거 주석), `test_port_features.py` 628, 630~641 | `PF-N03: pf_blood_inc의 알림 …`, `PF-N03: 체력 회복 알림 문자열을 쓰는 스크립트 …`, `PF-N03: 체력 회복 알림 번역 줄`, `PF-N03: 고친 번역 줄` | 확인(전: `--audit5` 실패 2건, 후: 통과) |

- PF-C07: 동료 대화 `dlga_member_talk:member_toggle_weapons`의 부정 범위가 원소별 `neq` 10개로 바뀌었다. pandol 범위 안의 이름 가운데 Complete에 없는 것은 `trp_npc_pending_11` 하나라 뺐다. 양 끝이 모두 Complete에 없는 부정 병종 범위는 다루지 않았다(지금 정의에는 없다).
- PF-N01: `lance_broke`의 부정 아이템 범위 4개는 양 끝 사이의 원소가 pandol 5·3·5·17개인데 Complete에서는 388·661·663·685개라 경고가 옳았다. 원소별 `neq` 30개로 바꿨고 경고 4건이 사라졌다(생성 스크립트 `pf_lance_broke`가 달라진다).
- PF-N02: `qstr_popg_soldier_add`를 채우는 61곳 모두 `reg0`이 더한 인원, `s1`이 병종 이름이다. 번역을 `{reg0}명의 {s1}이(가) 부대에 합류했습니다.`로 바로잡았다. 같은 묶음의 `qstr_popg_player_add_skill_24`는 처음에는 그대로 두었고 재확인 뒤 PF-N03으로 고쳤다(아래).
- PF-N03: `qstr_popg_player_add_skill_24`(원문 `skill_has_increased_by_{reg2}.`, pandol 번역 `당신의 강인함이 {reg2}포인트 상승했습니다.`)를 쓰는 곳은 `pf_blood_inc`(처치 시 체력 회복) 하나뿐이다. 그 스크립트는 강인함 레벨만큼 체력을 되돌리고 그 양을 `reg10`에 담은 뒤 알림을 띄우며 `reg2`는 채우지 않는다(근거는 검수 세션이 pandol 원본에서 확인했고, 시험이 이식된 스크립트에서 다시 본다). 내보내는 번역 줄을 `강인함으로 체력을 {reg10} 회복했습니다.`로 바꿨다. PF-N02와 같은 방식이라 pandol 원본 csv와 `quick_strings.txt`의 원문은 그대로다. 고친 글은 글꼴 검사(`pf_settings.font_ok`)를 통과한다(시험에 넣음). 고치기 전 실패 2건은 번역 줄과 고친 줄 목록의 것이고, 스크립트 쪽 두 검사(`reg10` 대입, 사용처 하나뿐)는 고치기 전에도 통과하는 지킴 검사다. 시험은 `port()`가 쓰는 `languages\en\quick_strings.csv`를 본다(`ko` 폴더는 체인의 뒤 단계가 만든다. `ko` 쪽은 2-3절의 빌드 대조로 확인했다).
- PF-C14: `port_resources.build`는 여전히 `\r\n`을 가정한다(지시서의 위치 밖).

### 1-2. Pendor Tweaks (커밋 `fd9193d`)

시험은 `test_ptw_tweaks.py`의 `audit5`(351~588줄)와 `audit`(201~213줄)에 있다. 고치기 전 판으로 돌렸을 때 실패 80건, 고친 뒤 통과.

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| PTW-C05 | 수정 | `ptw_tweaks.py` 82~99, 120~193(누적), `tweaks.json` 16, 21~22, 42 | `PTW-C05 {키} 보정 블록`, `PTW-C05 … 누적 변수를 건드림`, `PTW-C05 숙련도 {pct}%에서 +1을 10번` | 확인 |
| PTW-C06 | 수정 | `ptw_tweaks.py` 456~479(감싸는 훅 `guard`), `tweaks.json` | `PTW-C06: … 호출 뒤 배율 …`, `PTW-C06: … set_player_relation_with_faction 25 …`(DFES 훅을 겹친 경우 포함) | 확인 |
| PTW-C07 | 수정 | `ptw_tweaks.py` 54~55, 67~80, 91~99 | `PTW-C07 {키} …`, `PTW-C07 플레이어 경험치 40000%에 100000`, `PTW-C07 보통 값 …` | 확인 |
| PTW-C10 | 수정 | `ptw_tweaks.py` 113~114, 132~145 | `PTW-C10 {이름} 포인트가 0에 머물지 않음` 등 | 확인 |
| PTW-C11 | 수정 | `ptw_tweaks.py` 109~113, 180~193 | `audit5`의 PTW-C11 묶음 | 확인 |
| PTW-N01 | 수정 | `ptw_tweaks.py` 54 | `PTW-C01·N01 {k}가 글자 상자(너비 100, 높이 1000)가 아님` | 확인 |

- PTW-C06: 11단계의 감싸는 훅은 원본의 가장 큰 지역 변수 + 1을 쓴다(`set_player_relation_with_faction`에서는 `:l4`). 18단계 DFES의 훅(`:l90`)은 그대로 있고, 최종 빌드에서 두 훅이 겹쳐도 바깥 훅이 원래 값을 되돌린다(`build\fin2\module`의 그 스크립트 0~10번 연산으로 확인).
- 사용자 정의 훅 블록(설정 정의가 연산을 직접 적는 것)에는 곱 한계 자르기를 넣지 않았다.

### 1-3. 후기 고정 수정, 상점, 보석 주머니 (커밋 `db2a8ae`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| LFX-C01 | 수정 | `latefix.py` 123~127, 134 | `test_latefix.py` 63~74, 98~117 | 확인(전 실패 2건) |
| UIS-C02 | 수정 | `uis_patch.py` 49, 82~85, 388~393, 478~482 | `test_uis.py` 545~559 `UIS-C02 …` | 확인(전 실패 6건 가운데) |
| UIS-C03 | 수정 | `uis_patch.py` 296~303 | `test_uis.py` 561~578 `UIS-C03 단가 … x …` | 확인(위 6건 가운데) |
| UIS-C04 | 수정 | `uis_patch.py` 307 | `test_uis.py` 582 `UIS-C04 지불 실패 뒤 결과` | 확인(위 6건 가운데) |
| QGP-C02 | 수정(통과 조건의 합계는 0절 참고) | `qualis_stack.py` 90~92 | `test_qualis_stack.py` 386~399 `QGP-C02 …` | 확인(전 실패 3건) |

### 1-4. OSO 본편과 확장 (커밋 `312afbf`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| OSO-C03 | 수정 | `oso_scripts.py` 10~18(`cfg_fix`), 20~22, 27~28, `oso_screens.py` 51, 55~62, 65 | `test_oso.py` 1742~1751, 1797~1805(파일 읽기, 저장, 화면 입력과 뒤 등급 줄 갱신) | 확인(전 실패 6건) |
| OSX-C04 | 수정 | `oso_preset.py` 9~11, 35, 38, 88~106(`slot_ranges`, `check_slot_ranges`) | `test_oso_preset.py` 140~173(구역 검사 양쪽, 병종 1,540종 후보) | 확인(전 실패 4건 가운데 2건) |
| OSX-C05 | 수정 | `oso_cheat.py` 57~65(`splice`의 `end`), 73~78, 88~90, 115~118, `oso_patch.py` 203 | `test_oso_cheat.py` 100~123 `end_hook_tests`, `test_omcs_preset.py` 183~205 `end_hook_tests` | 확인(전 실패 6건 + 6건) |
| OSX-C07 | 수정 | `oso_preset.py` 176~178 | `test_oso_preset.py` 37~60, 211~244 | 확인(전 실패 4건 가운데 2건) |
| OSX-C09 | 수정 | `oso_gmq.py` 188~191 | `test_oso_gmq.py` 144~152 | 확인(전 실패 3건 가운데 2건) |
| OSX-C10 | 수정 | `oso_gmq.py` 52, 68, 70~72, 74, 131~138, 266, 271 | `test_oso_gmq.py` 238~266 | 확인(전 실패 3건 가운데 1건) |
| OSX-C12 | 수정 | `oso_const.py` 236~247(`CKO_GEM_SLOT`, `cko_refund`), `oso_patch.py` 503~512, `oso_screens.py` 583~585, `port_features.py` 46~48(예약) | `test_oso_orders.py` 142~153, 259~264 | 확인(전 실패 4건) |

- OSX-C04: 후보 목록의 시작 `CCNT`를 2601에서 3601로 옮겼다(3601~5100). 검사는 프리셋이 쓰는 구역끼리, 그리고 OMCS 구역(400~999)과 겹치면 멈춘다.
- OSX-C05: 끝 표식이 다른 가짜 본문에서 `PortError`로 멈추는 것과 지금 본문에서 멈추지 않는 것을 둘 다 넣었다. 바뀐 훅 넷의 생성 결과는 `build\fin1`과 같다(2-2절의 달라진 스크립트 목록에 없다).
- OSX-C07: 줄 판정과 저장하는 값 슬롯은 그대로고, 카드에 보이는 비용 합만 치트(`비용 무료`는 모집, `비용, 유지비 면제`는 유지)에 따라 0이 된다.
- OSX-C12: 시작할 때 쓴 보석 수 + 1을 적고(0이면 옛 세이브 = 설정값), 완료와 취소에서 0으로 지운다.

### 1-5. OMCS (커밋 `1d6f2c7`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| OMCS-C03 | 수정 | `omcs_cmd.py` 102~106, 114 | `test_omcs_cmd.py` 118~130 `OMCS-C03 …` 4개 | 확인(전 실패 3건) |
| OMCS-C05 | 수정 | `omcs_ui.py` 52~64(`CFG_TITLES`, `check_cfg_pages`), 67, 69, 87~88 | `test_omcs_core.py` 291~306 `cfg_page_tests` | 확인(전 실패 3건) |
| OMCS-C06 | 수정 | `omcs_lord.py` 6, 74~75, `dfes_sites.py` 6, 21~22, 33, 35, 46, 48(함수는 `pf_hooks.wrap_locals`, 커밋 `fd9193d`의 133~144줄) | `test_omcs_lord.py` 224~239 `wrap_tests`, `test_dfes.py` `wrap_guard` | 확인(전 실패 4건 + 4건) |
| OMCS-C07 | 수정 | `test_omcs_growth.py` 295~310, 321, 330, `test_omcs_group.py` 396~399, 426~428 | 시험 자체. 3-1절의 변이 수 비교 | 3-1절 |

- OMCS-C03: 40번 뽑기 뒤에만 연산이 붙어, 처음 뽑기가 성공할 때의 이름과 난수 소비는 그대로다(이름 하나에 난수 한 번, 여성은 두 번임을 시험이 본다). 자기 성별 표, 다른 성별 표 순으로 훑고 둘 다 쓰였을 때만 겹치는 이름이 남는다. 한 기사단 60명 모집에서 앞 56명의 이름이 모두 다르다.
- OMCS-C06: 같은 함수를 부르는 곳은 OMCS 영주 훅 4개, DFES의 `:l90`~을 쓰는 훅 4개(`add_notification_menu`, `set_player_relation_with_faction`, `npc_decision_checklist_evaluate_enemy_center_for_attack`, `npc_decision_checklist_peace_or_war`), Pendor Tweaks의 감싸는 훅이다. DFES 시험은 네 스크립트마다 `:l90`을 쓰는 가짜 입력으로 빌드가 멈추는 것을 본다.
- OMCS-C07: 새 목록이 가리키는 순번이 고치기 전 목록과 같은 것을 따로 대조했다(성장 39개 모두 같음, 그룹 `omcs_gr_make` 17·19·21·29·33 같음).

### 1-6. DFES (커밋 `2eacc8a`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| DFES-C03 | 수정 | `dfes_state.py` 140~143 | `test_dfes.py` 879~889 `DFES-C03 …` 5개 | 확인(전 실패 4건 가운데 2건) |
| DFES-C04 | 수정 | `dfes_state.py` 47~48, 54~55 | `test_dfes.py` 890~900 `DFES-C04 …` 5개 | 확인(전 실패 4건 가운데 2건) |

- DFES-C04: 원본의 포로 칸은 코드로 확인했다. `game_event_simulate_battle`이 `party_add_prisoners` 바로 뒤에 `troop_set_slot <병종> 8 <잡은 부대>`를 하고, `remove_troop_from_prison`이 `troop_set_slot <병종> 8 -1`을 한다.
- DFES-C03에서 적어 달라고 한 것(그 세력 소속으로 생길 수 있는데 정리 구간 밖인 틀). 정리 구간은 틀 번호 14(`pt_sea_raider_army`)~89에서 용병 구간 44~58을 뺀 것과 `pt_kingdom_hero_party`다. `build\fin1\module`의 `party_templates.txt`와 `scripts.txt`의 `spawn_around_party`를 읽어 찾은 것:

| 틀 | 번호 | 근거 |
| --- | --- | --- |
| `pt_enemy` | 2 | 틀의 세력이 `fac_snake_cult`(스크립트에서 만드는 곳은 찾지 못함) |
| `pt_snake_bandits` | 12 | 틀의 세력이 `fac_snake_cult`, `spawn_bandits`가 만든다 |
| `pt_player_merc_veccavian`·`_barclay`·`_melitine`·`_singalians`·`_jatu`·`_generic` | 46~48, 54~56 | 틀의 세력이 국가 세력. 정리에서 일부러 뺀 용병 구간 |
| `pt_village_farmers` | 97 | `create_village_farmer_party`가 만들고 마을의 세력을 준다 |
| `pt_scout_party` | 104 | `pop3_heartbeat_resolve`가 만들고 `fac_snake_cult`·`fac_rebel_peasants`를 준다 |
| `pt_kingdom_caravan_party` | 109 | 이번에 정리 대상이 됐다 |

`simple_triggers.txt`·`triggers.txt`·메뉴·대화에서 만드는 부대는 훑지 않았다.

### 1-7. 빌드 도구 (커밋 `11be514`)

| ID | 결과 | 바꾼 파일과 줄 | 넣은 시험 | 전/후 |
| --- | --- | --- | --- | --- |
| BLD-C02 | 수정 | `tools/build_complete.ps1` 7(사용법 주석), 23~24 | `tools/wbmerge/test_build_tools.py` [1]·[2] | 전: 막는 줄이 없음을 글자 검사로 확인(실패 1건). 후: 실제 호출 통과 |
| BLD-C09 | 수정 | `tools/port.ps1` 1, 5~6 | `test_build_tools.py` [3] | 전: 기본값이 있음을 글자 검사로 확인(실패 1건). 후: 실제 호출 통과 |

- 고치기 전 판은 스위치와 함께 부르면 실제 빌드가 시작되므로 부르지 않았다. 시험은 막는 줄이 첫 작업 줄 앞에 있는 것을 글자로 먼저 확인한 뒤에만 `pwsh -File`로 부른다.
- 고친 뒤: `pwsh -File tools\build_complete.ps1 -Dst <없는 폴더> -NoTweaks`(와 `-NoOverlay`)가 "이 스위치는 14단계(후기 고정 수정)의 기준선 때문에 지원하지 않는다" 오류로 끝나고, 빌드 단계 출력이 없고, 대상 폴더가 생기지 않는다. `param(...)` 줄과 `port.ps1` 호출 줄은 그대로다. 두 스크립트의 구문 검사 통과. 스위치 없는 전체 빌드는 돌리지 않았다.
- `port.ps1`을 인자 없이, 또는 `-OutDir`만 주고 부르면 `-SrcDir`를 적으라는 오류로 끝난다.

### 1-8. 고치지 않은 것 (지시서 8절)

| ID | 결과 |
| --- | --- |
| DFES-C06 | 고치지 않음(지시서대로) |
| DFES-C07 | 고치지 않음(지시서대로) |
| OSX-C13 | 측정만 했다(아래 1-9) |

### 1-9. OSX-C13 측정값

`test_oso_preset.py`의 `measure`(211~244줄 부근, 시험 출력의 `[5]`)가 시험 해석기에서 `oso_op_avail` 한 번이 실행한 연산 수를 센다(부르는 스크립트 안의 연산 포함). 입력은 `build\fin1\base15`, 순찰대 10개(`OP_MAX`)에 같은 편성을 넣었다. 해석기의 연산 수이고 게임 안 시간은 재지 않았다.

| 상태 | 병종 수 | 한 번 | 순찰대 10개 합 |
| --- | --- | --- | --- |
| (가) 기본: 치트 꺼짐, 프리셋 아님, 기본 인원 없음 | 0 | 31 | 310 |
| (가) 기본: 치트 꺼짐, 프리셋 아님, 손으로 고른 기본 인원 | 2 | 77 | 770 |
| (가) 위와 같음 | 20 | 419 | 4,190 |
| (참고) 프리셋 순찰대 10개, 치트 꺼짐 | 2 | 3,602 | 36,020 |
| (참고) 위와 같음 | 20 | 6,448 | 64,480 |
| (나) 프리셋 순찰대 10개 + 치트 `모든 기사단 모집` | 2 | 6,830 | 68,300 |
| (나) 위와 같음 | 20 | 22,518 | 225,180 |

## 2. 새 변수, 새 슬롯, 달라진 생성 결과

### 2-1. 새 변수와 새 슬롯

슬롯은 저장소의 슬롯 도구(`port_features.slot_usage_text`)로 `build\fin1`의 모든 단계 출력(09_pctf~18_dfes, base14~17, module)을 훑어 그 번호를 상수로 쓰는 연산이 없는 것을 확인한 뒤 골랐고, `build\fin2`에서 그 번호가 새로 쓰는 단계부터만 나오는 것을 다시 확인했다. 이 도구는 슬롯 번호를 상수로 적은 연산만 본다(변수로 번호를 계산하는 접근은 보지 못한다).

| 종류 | 이름 | 번호 | 확인 |
| --- | --- | --- | --- |
| 전역 변수 | `ptw_tick_n`, `ptw_acc_prosperity_pct`, `ptw_acc_relation_pct`, `ptw_acc_honor_pct`, `ptw_acc_prof_pct`, `ptw_lim` | 1680~1685 | `build\fin1`에서 `ptw_pad_53`~`ptw_pad_58`이던 채움 칸이다. 변수 수와 다른 변수의 번호는 그대로(`variables.txt` 대조) |
| 병종 슬롯 | 포인트 빚(속성·스킬·무기, `ptw_tweaks.SLOT_DEBT`) | 906, 907, 908 | fin1 모든 단계에서 안 씀. fin2에서는 11단계부터 |
| 병종 슬롯 | 병사 병종의 마지막 추적 번호(`ptw_tweaks.SLOT_SEEN`) | 181 | Pendor Tweaks가 이미 쓰는 180~189 가운데 하나. 영웅만 레벨 기준으로 쓰던 칸을 병사 병종에서 쓴다(지시서가 정한 번호) |
| 파티 슬롯 | 지부 공사에 쓴 보석 수 + 1(`oso_const.CKO_GEM_SLOT`, 요새 파티 `p_snake_stronghold`) | 902 | fin1 모든 단계에서 안 씀(400 이상에서 쓰는 번호는 429, 661, 790~792, 900, 901, 2320). fin2에서는 16단계부터 |

10단계의 슬롯 재배정이 이 번호들을 고르지 않게 `port_features.SLOT_RESERVED`에 넣었다(병종 906~908, 파티 900~902). 10단계 출력에서 이 때문에 달라진 것은 없다.

옛 세이브에서의 동작: 새 변수와 새 슬롯은 0으로 읽힌다. 누적 변수 0은 나머지 없음, `ptw_tick_n` 0과 슬롯 181 0은 기준 없음(고치기 전과 같은 계산), 빚 슬롯 0은 빚 없음, 슬롯 902의 0은 설정값만큼 환불(고치기 전과 같음)이다.

### 2-2. `build\fin1`과 달라진 것

레코드 수와 순서는 모든 단계에서 그대로다(스크립트·화면·메뉴·대화·빠른 문자열·변수 수 같음, 새 레코드 없음). `simple_triggers.txt`, `triggers.txt`, `troops.txt`, `party_templates.txt`, `item_kinds1.txt`, `strings.txt`는 바이트까지 같다.

달라진 파일(최종 `module` 기준): `scripts.txt`, `presentations.txt`, `menus.txt`, `conversation.txt`, `quick_strings.txt`, `variables.txt`, `languages\en\quick_strings.csv`, `languages\ko\quick_strings.csv`. 단계별로는 08_icons·09_pctf·10b_hair·16b_oso_meshes가 같고, 10_features에서 3개(`conversation.txt`, `scripts.txt`, `languages\en\quick_strings.csv`), 11_tweaks부터 6개(위 txt 6개)가 다르다.

기본 설정에서 생성 결과가 달라진 레코드와 까닭:

| 단계 | 레코드 | 까닭 | 기본 설정에서의 동작 |
| --- | --- | --- | --- |
| 10 | 스크립트 `pf_lance_broke` | PF-N01: 부정 아이템 범위 4개를 원소별 `neq`로 | pandol과 같은 아이템 집합을 가리키게 됨(달라지는 것이 목적) |
| 10 | 대화 `dlga_member_talk:member_toggle_weapons` | PF-C07: 부정 병종 범위를 원소별 `neq`로 | 위와 같음 |
| 10 | 번역 `qstr_popg_soldier_add` | PF-N02: 자리표시자 순서 | 알림 문구가 바로잡힘 |
| 10 | 번역 `qstr_popg_player_add_skill_24`(`build\fin2b`부터) | PF-N03: 스크립트가 채우는 `reg10`으로 | 알림 문구가 바로잡힘(설정에서 처치 시 체력 회복을 켰을 때만 보이는 글) |
| 11 | 스크립트 `game_get_item_buy_price_factor`, `game_get_item_sell_price_factor`, `game_get_troop_wage`, `game_get_total_wage`, `game_get_join_cost`, `game_get_prisoner_price`, `party_calculate_loot`, `change_troop_renown`, `get_player_party_morale_values`, `finish_quest`, `finish_quest_simple`, `randomly_make_prisoner_heroes_escape_from_party`, `process_player_enterprise`, 메뉴 `menu_recruit_volunteers`, 화면 `prsnt_budget_report` | PTW-C07: 배율을 곱하기 전에 한계로 자르는 연산(`ptw_lim`)이 보정 블록에 들어감 | 배율 100%에서는 블록 전체를 건너뛴다. 불변 |
| 11 | 스크립트 `change_player_honor`, `change_player_relation_with_troop`, `change_player_relation_with_center`, `change_player_relation_with_faction`, `change_center_prosperity` | PTW-C05(나머지 누적)와 PTW-C07 | 위와 같음. 누적 변수도 건드리지 않는다 |
| 11 | 스크립트 `set_player_relation_with_faction`, `player_leave_faction` | PTW-C06: 관계 배율을 지역 변수에 담아 0으로 했다가 되돌림 | 100%에서는 보정이 없어 결과 불변 |
| 11 | 스크립트 `ptw_tick` | PTW-C05(숙련도), PTW-C07, PTW-C10(빚), PTW-C11(추적 번호) | 100%·가감 0·빚 0에서 불변 |
| 11 | 화면 `prsnt_ptw_settings`, 빠른 문자열 `qstr_ptw_prosperity_pct` | PTW-N01(글자 상자 높이 1000), PTW-C05(설정 이름의 "버림" 안내를 "쌓아서 반영"으로) | 모양과 문구만 |
| 11 | 변수 6개 | 2-1절 | |
| 12 | 스크립트 `uis_buy`, 화면 `prsnt_uis_main` | UIS-C03·C04(곱 넘침, 지불 실패 결과), UIS-C02(무기고 분류 콤보) | 보통 값의 구매는 불변. 무기고의 분류 목록에서 세 분류가 빠짐(달라지는 것이 목적) |
| 15 | 스크립트 `qgp_take` | QGP-C02: 빼기 전에 `qgp_sync` | 흡수되지 않은 낱개가 없으면 불변 |
| 16 | 스크립트 `oso_cfg_load`, `oso_cfg_save`, 화면 `prsnt_oso_config` | OSO-C03 | 기본값은 등급 순서가 맞아 불변 |
| 16 | 스크립트 `oso_build_start`, `oso_build_cancel`, `oso_build_check`, 화면 `prsnt_oso_facility` | OSX-C12 | 시작 뒤 설정값을 바꾸지 않으면 환불 수 같음 |
| 16 | 스크립트 `oso_ps_check`, `oso_ps_cands`, 화면 `prsnt_oso_preset_edit` | OSX-C07(치트일 때 카드 비용), OSX-C04(후보 슬롯 3601~) | 치트가 꺼져 있으면 불변. 후보 목록은 화면을 열 때마다 새로 만드는 임시 값 |
| 16 | 스크립트 `oso_gq_step`, 화면 `prsnt_oso_gmq`, 빠른 문자열 `qstr_oso_gq_where`·`_top_mem`·`_target_same`·`_target_diff`·`_next_st`·`_next_s4_same`·`_next_s4_diff`·`_cf_step_mem`·`_cf_step_diff` | OSX-C09(지역 변수), OSX-C10(글자 레지스터) | 보이는 글은 같음(시험이 글 내용을 대조) |
| 17 | 스크립트 `omcs_rc_roll` | OMCS-C03 | 처음 뽑기가 성공하면 불변 |
| 18 | 스크립트 `dfes_appoint`, `dfes_sweep` | DFES-C04, DFES-C03 | 포로가 아닌 가신, 남은 상단이 없는 세력에서는 불변 |

14단계(후기 고정 수정)가 붙이는 것은 달라지지 않았다(`base14`의 차이는 앞 단계에서 온 위 목록뿐이다).

### 2-3. `build\fin2`와 `build\fin2b`의 차이 (PF-N03)

두 빌드의 모든 파일을 바이트로 대조했다(`logs` 폴더 제외, 공통 파일 1,363개).

- txt 444개(모든 단계)는 모두 바이트까지 같다.
- 최종 `module`에서 달라진 파일은 `languages\en\quick_strings.csv`와 `languages\ko\quick_strings.csv` 두 개뿐이고, 각각 3,108줄 가운데 한 줄(3060번째 줄 `qstr_popg_player_add_skill_24`)만 다르다.
- 중간 단계에서는 같은 줄이 `10_features\languages\en\quick_strings.csv`와 `base14`~`base17`의 `languages\en`·`languages\ko`(8개)에서 한 줄씩 다르다. 그 밖의 번역 csv는 같다.
- 기록 파일 `10_features_log.json`은 `translations.ko_fixed`에 이 이름이 하나 더해진 것만 다르다(키 순서를 빼고 대조). 이 파일의 `added` 아래 키 순서는 실행마다 달라진다(생성 결과와는 무관).
- `build\fin2b\module`에서 이 문자열을 가리키는 값은 `scripts.txt`에 한 번, `pf_blood_inc` 안에만 있다(txt 34개를 훑음).

## 3. 시험

아래는 모두 PF-N03까지 들어간 `bc08620`의 소스와 `build\fin2b`에서 돌린 결과다(2026-12-04). 같은 시험을 PF-N03 앞의 `11be514`와 `build\fin2`에서 돌린 결과도 같았다(54건 실패 0건, `test_port_features.py` 통과, 기록 `build\fin2\logs\summary.txt`). 절마다 고치면서 돌린 시험의 고치기 전·후 결과는 1절의 표에 있다.

### 3-1. `runall.sh`

`bash tools/wbmerge/runall.sh build/fin2b/logs build/fin2b` → 시험 54건, 실패 0건, 종료 코드 0(요약 `build\fin2b\logs\summary.txt`, 약 19분).

| 묶음 | 건수 | 시험 | 결과 |
| --- | --- | --- | --- |
| 1차 | 16 | tree, qst, ptw, omcs, pctf, oso, omcs_core, omcs_order, omcs_army, omcs_siege, omcs_lord, omcs_final, omcs_ai, uis, omcs_cmd, omcs_gear | 모두 exit 0 |
| 2차 | 10 | ui_icons, latefix, oso_sets, oso_gmq, oso_cheat, oso_pick, oso_orders, oso_eximp, oso_preset, omcs_preset | 모두 exit 0 |
| DFES | 4 | dfes0~dfes3 | 모두 exit 0 |
| 성장 변이 | 12 | growth0~growth11 | 모두 exit 0 |
| 부대 묶음 변이 | 12 | group0~group11 | 모두 exit 0 |

변이 수는 `build\fin1`의 기록과 같다(OMCS-C07의 통과 조건).

| 시험 | `build\fin1` | `build\fin2`, `build\fin2b`(둘이 같음) |
| --- | --- | --- |
| `test_omcs_growth.py` 12조각 | 조각마다 변이 46개, 모두 통과 | 조각마다 변이 46개, 모두 통과 |
| `test_omcs_group.py` 12조각 | 변이 33개 7조각 + 32개 5조각, 모두 통과 | 변이 33개 7조각 + 32개 5조각, 모두 통과 |
| `test_dfes.py` 4조각의 변이 | 133개 가운데 못 잡은 것 4개 | 134개(33 + 34 + 34 + 33) 가운데 못 잡은 것 4개 |

`test_dfes.py`가 못 잡은 변이 4개는 앞 빌드와 같은 것이다(`dfes_hero_party` 13, `dfes_found` 337, `dfes_villages` 32, `dfes_marshal` 48). 이번에 바꾼 `dfes_appoint`·`dfes_sweep`의 것은 아니고, 변이 결과는 종료 코드에 들어가지 않는다. 변이 표본이 133개에서 134개로 하나 는 까닭은 따로 확인하지 않았다(DFES-C03·C04로 두 스크립트의 연산 수가 늘었다).

### 3-2. 묶음 밖 시험

- `py -I -X utf8 tools/wbmerge/test_port_features.py "E:/Toybox's/MBB Toybox/build/fin2b/09_pctf"` → 통과, 종료 코드 0(약 300초). 8번 묶음 `수정 지시서 5(PF-C06~C14, PF-N01~N03)`까지 돌았다. 남은 범위 경고는 `[]`이다(앞 빌드의 5건 가운데 `script lance_broke` 4건은 PF-N01, `dlg dlga_member_talk:member_toggle_weapons` 1건은 PF-C07의 원소별 `neq`로 없어졌다).
- `py -I -X utf8 tools/wbmerge/test_build_tools.py` → 통과, 종료 코드 0(`bc08620`에서 다시 돌림. 구문, `build_complete.ps1 -NoOverlay`·`-NoTweaks`, `port.ps1 -SrcDir`). 이 시험은 `pwsh`를 부르므로 `runall.sh`에 넣지 않았다.
- `test_identity.py`, `test_semantic.py`, `test_port_items.py`, `test_port_resources.py`는 돌리지 않았다(5절).

## 4. 커밋 목록

`git -C "E:/Toybox's/MBB Toybox" log --oneline db1dd8b..fix/final-audit-5` (이 보고서를 고친 커밋은 그 위에 하나 더 있다):

```
bc08620 fix: 처치 시 체력 회복 알림 번역(PF-N03): 채우지 않는 reg2 대신 회복량 reg10을 쓰는 글로 바꿈 + 사용처·번역 줄 시험
f7b3aee docs: 수정 보고서 5(남긴 지적 재판정분 35건의 결과, 빌드 fin2, 시험 기록)
11be514 fix: 빌드 도구의 남긴 지적 2건(-NoOverlay·-NoTweaks는 빌드 전에 오류로 끝냄, port.ps1의 -SrcDir 기본값 제거) + 매개변수 시험
2eacc8a fix: DFES의 남긴 지적 2건(무너진 뒤 남은 상단을 하루 정리에서 지움, AI 부대의 포로인 가신은 건국 때 새 부대를 받지 않음)
1d6f2c7 fix: OMCS의 남긴 지적 4건(이름표 훑기, 설정 쪽 제목 표 검사, 감싸는 훅의 지역 변수 검사, 변이 동치 목록을 연산 글자로)
312afbf fix: OSO 본편과 확장의 남긴 지적 7건(막사 한도 순서, 후보 슬롯 구역, 끝 훅 표식, 카드 비용 치트 반영, 임무 단계 지역 변수, 글자 레지스터, 지부 공사 보석 환불) + OSX-C13 측정 시험
db2a8ae fix: 후기 고정 수정, 상점, 보석 주머니의 남긴 지적 5건(옮긴 자리 비우기, 무기고 분류 목록, 값 곱 넘침, 지불 실패 결과, 낱개 먼저 모으기)
fd9193d fix: Pendor Tweaks의 남긴 지적 6건(나머지 누적, 관계 목표값 보호, 곱 넘침, 포인트 빚, 병사 경험치 기준, 글자 상자 높이)
dce0fde fix: pandol 기능 이식의 남긴 지적 9건(자리표 조건, 배치 불일치 실패, 토글 변수 규칙, expect 필수, 장면 칸, 리소스 줄 찾기, 부정 범위 목록, 병사 합류 번역)
```

`develop`·`main`·`docs/final-audit`에는 커밋·병합하지 않았다. 푸시하지 않았다(원격 없음).

## 5. 하지 못한 것과 까닭

| 항목 | 까닭 |
| --- | --- |
| PF-C10의 `mode: replace` | 수정 불필요(anchor가 expect 구실을 한다, 검수 세션 판정). `replace`는 `find()`가 anchor를 정확히 한 곳에서 찾고 그 anchor 길이만큼만 잘라 바꾼다. 코드는 바꾸지 않았다 |
| `qstr_popg_player_add_skill_24`의 `{reg2}` | 재확인 뒤 PF-N03으로 고쳤다(1-1절). 남은 것 없음. `quick_strings.txt`의 원문(`skill_has_increased_by_{reg2}.`)은 지시대로 그대로다(번역 csv가 있으면 게임은 번역 줄을 쓴다) |
| 게임 안 확인 | 지시 범위 밖. 화면 모양(PTW 글자 상자 높이, 무기고 분류 콤보, OSO 설정 화면의 뒤 등급 줄 갱신, 임무 화면 글)은 시험 해석기로만 봤다 |
| `build_complete.ps1`의 전체 빌드 | 지시서대로 돌리지 않았다(구문 검사와 스위치 분기만) |
| 고치기 전 `build_complete.ps1 -NoTweaks`의 실제 실행 | 실제 빌드가 시작되어 `build\`와 대상 폴더에 쓰므로 하지 않았다 |
| OSX-C13의 게임 안 시간 | 시험 해석기의 연산 수만 쟀다 |
| `test_identity.py`, `test_semantic.py`, `test_port_items.py`, `test_port_resources.py` | 체인 출력이 아닌 다른 입력(병합 단계 산출물)을 받는 시험이라 돌리지 않았다. 이번에 바꾼 파일을 쓰지 않는다 |

## 출처

- 수정 지시서: `docs/final/11_fix/FIX_ORDER_5.md`
- 앞 보고서: `docs/final/11_fix/FIX_REPORT_1.md`
- 빌드와 시험 기록: `build\fin2b`, `build\fin2b\logs\summary.txt`, PF-N03 앞 빌드 `build\fin2`, 그 앞 빌드 `build\fin1`
