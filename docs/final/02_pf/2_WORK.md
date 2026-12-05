# U2 pandol 고유 기능 이식(빌드 10·10b단계) 최종 검수 작업 문서

Dec 04, 2026 · @claude

pandol 기능 이식기(`port_features.py`·`pf_hooks.py`·`pf_settings.py`·`port_skin_hair.py`)와 기능 정의(`features.json`), 생성 결과(`build\ps3\10_features`·`10b_hair`), 관련 문서 5종을 서로 대조했다(기준일 2026-12-04, 읽기 전용, 시험·빌드·게임 미실행). 지적은 문서 정합성 11건, 코드 결함 14건, 시험 공백·게임 미확인 28건, 정리 후보 8건이다.

## 1. 검수 범위와 읽은 파일

| 구분 | 파일 | 읽은 범위 |
| --- | --- | --- |
| 문서 | `HANDOFF.md` | 1절 pandol 행(24·37·39행), 3절(57·59·79행), 5절(123행), 5-2(159~175), 5-2-1(177~207), 5-3 일부(248행), 6절(534~545) |
| 문서 | `reports\Mount & Blade Warband PoP pandol 고유 기능 추가 계획 정리 (기능 비교·이관 순서).md` | 전부(240줄) |
| 문서 | `reports\Mount & Blade Warband PoP pandol 미이식 기능 정리 (가능·불가 판정·적용 계획).md` | 전부(328줄) |
| 문서 | `tools\wbmerge\README.md` | 이식기 부분(25~28, 45, 77~81행) |
| 문서 | `games\mount-blade-warband.md` | pandol 부분(55, 81, 86, 87, 92, 93, 99, 142, 143, 146, 169행) |
| 코드 | `tools\wbmerge\port_features.py`(749줄), `pf_hooks.py`(509줄), `pf_settings.py`(167줄), `port_skin_hair.py`(98줄) | 전부 |
| 정의 | `tools\wbmerge\features.json`(5534줄), `features_selected.txt`(48줄), `features_layout.json` | 전부(features.json은 읽기 전용 파이썬으로 집계 + 해당 줄 읽기) |
| 시험 | `tools\wbmerge\test_port_features.py`, `runall.sh` | 무엇을 시험하는지만 |
| 빌드 | `tools\build_complete.ps1` 10·10b단계(177~187행), `tools\wbmerge\chain.py` 해당 줄 | 해당 부분 |
| 결과 | `build\ps3\09_pctf`, `10_features`(txt 15종·csv 6종), `10_features_log.json`, `10b_hair`, `11_tweaks`·`module`(변수·병종·메뉴 수 대조만) | 읽기 전용 파이썬으로 기호 해독 |
| 출발 | `Modules\pandol`의 `quick_strings.txt`·`languages\en\quick_strings.csv`·`scripts.txt` | PF-C01 확인용, 읽기만 |

## 2. 검수 항목과 결과

| 항목 | 결과 | 비고 |
| --- | --- | --- |
| (1) 문서의 기능 개수 대 실제 | 일부 불일치 | 선택 34·설정 31·설정 없음 3·병종 3114·대화 681줄·새 병종 124는 맞음. `기능 정의 46개`는 실제 47개(PF-D01), 병종 합산 설명 1 어긋남(PF-D04), 채움 칸 `64개`는 실제 67(PF-D05) |
| (2) 설정 화면 규칙·항목 수·기본 꺼짐 | 지적 없음(화면 자체) | `create_game_button_overlay`만 사용(`pf_settings.py:125`, `:152`), 버튼 크기 변경 없음, 31줄 모두 초기값 0, 토글 변수 31개가 모두 화면 밖 코드에서 참조됨, 버튼 위치 겹침 없음. 단 화면 밖에서 토글을 거치지 않는 경로 1건(PF-C03) |
| (3) 훅 `expect`·`range_null`·`subst` | 일부 지적 | `mode: all` 훅 6개 모두 `expect` 있음(강제는 아님, PF-C10). `range_null` 17건은 모두 문서에 적힌 군축·무기 2세트 범위. `subst` 중 auto_sell·weapon_sets 것은 현재 쓰이지 않음(PF-C07). 로그 `range_warnings`의 강화 대화 아이템 범위 4건은 문서에 없음(PF-C04) |
| (4) 이식 메뉴·대화 한국어·금지 기호 | 지적 있음 | 메뉴·대화 번역 누락 27건은 실제 표시 영향 없음(`{s1}`뿐인 줄·이름을 실행 중 바꾸는 병종). 설치본 번역 3줄에 금지 기호(PF-C02), 빠른 문자열 7개가 한 칸 밀린 글로 표시(PF-C01) |
| (5) 변수·트리거·병종 순서 고정, Tweaks 채움 칸 | 수치 일치 | 변수 1479→1627(148), 단순 트리거 179→190, 트리거 37→45, 병종 2990→3114, 부대 틀 168→173, 로그 `layout` == `features_layout.json`. Tweaks base 1694, 남은 채움 칸 59 맞음. 복구 절차 서술(PF-D03)과 일부 제거 때 자리 보존(PF-C06)은 지적 |
| (6) 문서의 '미확인' 수집 | 3-3절 | 문서 출처 22건 + 이번 검수에서 나온 확인거리 6건 |
| 화면 문구(설정 화면) | 지적 없음 | 이름의 `·`는 `pf_settings.py:53-55`에서 `, `로 바뀌고 `font_ok`(`:39-50`, `:93`)로 검사 |
| 뒤 단계와의 슬롯 충돌 | 지적 없음 | `SLOT_RESERVED`(`port_features.py:46`) 180~189, 재배정 결과(`slot_map`) 179·190~198·214·224·225가 11~18단계 상수 슬롯과 겹치지 않음 |
| 실패 조건 전파 | 지적 없음 | splice로 끼운 코드의 맨 바깥 조건이 원래 스크립트 흐름을 끊는 곳 없음 |
| 10b 머리 | 지적 없음(결과) | `pretty_woman` 20+38=58, 메시 182개, `module.ini`:525 리소스 줄. 줄 끝 가정은 PF-C14 |

## 3. 발견 사항

### 3-1. 문서 정합성

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| PF-D01 | 중 | `HANDOFF.md:57`, `:59` | "기능 정의 46개", "46개 전수"라고 적혀 있으나 실제 정의는 47개 | `features.json` 키 47개(47번째 `npc_companions_pilot`, `features.json:1606`). 보고서2 15·24행의 46은 작성 당시 기준 | 47로 고치거나 "기준일 46"으로 표기 | 확정 |
| PF-D02 | 중 | `HANDOFF.md:39` | 9·10단계가 바꾸는 파일 목록(txt 11·csv 2)에 실제로 바뀌는 파일이 빠져 있음 | `09_pctf` 대 `10_features` 비교에서 바뀐 txt 15종: 목록에 없는 `dialog_states`·`meshes`·`party_templates`·`triggers`. csv 6종: `dialogs`·`game_menus`·`troops`·`party_templates`가 빠짐. 10b의 `skins.txt`·`module.ini`도 없음 | 목록 갱신(오버레이 재저장·설치 비교의 기준이 됨) | 확정 |
| PF-D03 | 상 | `HANDOFF.md:175` | 복구 절차 "`features_selected.txt`를 비우고 다시 빌드 … 일부만 빼면 변수·트리거 자리는 그대로 지킨다"가 현재 구조에서는 세이브를 깨뜨림 | 선택이 없으면 입력을 그대로 내보냄(`port_features.py:606-607`), 병종은 고른 기능 것만 붙임(`:542-544`). 병종 124·부대 틀 5가 빠지면 뒤 단계 병종(`trp_oso_store_1`이 3114번부터)과 부대 틀 번호가 앞으로 밀림. 세이브는 병종을 위치 번호로 저장(`games\mount-blade-warband.md:87`). 일부 제거 때 단순 트리거 자리도 조건부(PF-C06) | 5-2 복구 행을 "기능을 끄는 것은 설정 화면으로만, 선택 목록에서 빼면 새 게임 필요"로 고치고 백업 복원 경로만 남김 | 확정(코드), 세이브 손상은 저장소가 적어 둔 전제에 따른 판단 |
| PF-D04 | 하 | `HANDOFF.md:537` | 병종 수 설명 "…NPC 이관 98 → 가문 지원 11"을 더하면 125, 실제 추가는 124 | `10_features_log.json` `added.trp` 124. 가문 지원이 새로 붙인 병종은 10(`trp_sarleon_rider`는 NPC 이관 98에 포함, `HANDOFF.md:199`의 3104→3114와 일치) | "가문 지원 10(11종 중 1종은 앞 단계에서 이식)"으로 | 확정 |
| PF-D05 | 하 | `HANDOFF.md:538`, `:248` | 채움 칸 총수를 "64개"로 적었으나 실제는 67 | 10단계 변수 1627, Tweaks base 1694(차 67). `11_tweaks` 변수 목록에 `ptw_pad_` 59개 + 쓰인 칸 8개. 남은 59는 맞음 | 67로 고침 | 확정 |
| PF-D06 | 하 | `HANDOFF.md:123`, `features.json:5509` | "보류 동료 7명 모두" 이관이라 했으나 실제 이관은 6명 | 시범 4명 뒤에 붙은 동료는 아즈라엘·헤르겐·말브랑·칼다사르·쿠로캄바키주아토·린 6명(`features_layout.json` `trp`). `HANDOFF.md:24`의 "동료 10명"이 맞는 수 | "6명(남은 1명은 미이식)"으로 | 확정 |
| PF-D07 | 하 | `HANDOFF.md:173` | '알려진 차이'에 로그가 알리는 차이 3종이 없음 | `10_features_log.json`: `range_warnings`의 `dlga_lord_talk:npc_Hazeldine3_1_Y` 아이템 범위 4건, `troop_items_dropped` 4건(멜리틴 신병·외인 기병·외인 궁기병 장비), `npc_gated` 6곳 | 5-2 또는 5-2-1 '알려진 차이'에 추가 | 확정 |
| PF-D08 | 하 | `HANDOFF.md:123`, `:189`, 보고서2 139행 | "기사단 지부 표시 미확인"이 그대로 남음 | `games\mount-blade-warband.md:169`에 2026-12-03 `모든 기사단 지부 건립` 선택 결과가 기록됨 | 세 곳을 "부분 확인(2026-12-03)"으로 | 확정(문서 대조) |
| PF-D09 | 하 | `features.json` `start_choice`의 `ko`(시작 옵션 주둔군 안내) | 안내 문구의 병종 이름 "용병 저격수·용병 하사관"이 게임 표기와 다름 | 설치본 `languages\en\troops.csv:125` `용병 석궁 명사수`, `:119` `용병 미늘창병` | 게임 표기로 맞춤 | 확정 |
| PF-D10 | 하 | `HANDOFF.md:37` | 빌드 단계 나열이 16단계까지만, 같은 문서 52행은 18단계까지 | 문서 대조 | 37행에 17·18단계 추가(이 단위 밖, 참고) | 확정 |
| PF-D11 | 하 | 보고서2 249·251·315행, 보고서1 머리말 | 보고서2는 `## 설치 시 참고` 뒤에 `### 6-2`~`6-4`가 붙어 절 순서가 어긋나고, "남은 단계(T2~T5)"·"남은 채움 칸 67개"가 낡음. 보고서1(24개 시점)에는 뒤 문서 안내가 없음 | 문서 대조. 현재 남은 칸 59 | 보고서2 절 순서 정리, 낡은 줄에 기준일 표기, 보고서1 상단에 보고서2 안내 한 줄 | 확정 |

### 3-2. 코드 결함

| ID | 심각도 | 위치(파일:줄) | 내용 | 근거 | 제안 조치 | 확신 |
| --- | --- | --- | --- | --- | --- | --- |
| PF-C01 | 중 | `build\ps3\10_features\languages\en\quick_strings.csv:3060`, `:3085`, `:3086`, `:3087`, `:3099`, `:3100` / `features.json:330`(blood_inc), `:1606`(npc_companions_pilot) | pandol의 빠른 문자열 번호가 3570번 근처부터 한 칸 밀려 있는데 10단계 이식기는 번호를 그대로 옮겨, 이식 코드 7곳의 문자열이 엉뚱한 글로 표시됨. 동료 합류 대화 24곳이 `힘이 {reg2} 상승했습니다.`(바른 글: `{s1}이(가) 부대에 합류했습니다.`), 병사 고용·승급 대화 수십 곳이 "빈사 상태의 {s1}을(를) 발견…" 문구, 강인함 체력 회복(`pf_blood_inc` 10번째 연산)이 "꿩 떼가…", 바클레이 문화 해금이 "그레고리: 포효하라…", 술집 용병 영웅의 영주 부대 합류(`pf_tavern_hero_party_loop` 102번째 연산)가 "웬디르: 사우 비기…" | pandol 원본에서도 `game_get_item_extra_text`의 화승 권총 설명이 `qstr_pistol`(4158) 대신 4159를 가리킴. 밀린 문자열 7개는 모두 바로 앞 번호가 문맥에 맞음(3570 `popg_soldier_add`, 3573, 3575 `popg_npc_add`, 3603, 4100 `barclay_culture_unlock`, 4159, 4160). 3549번 이하 이식 문자열은 정상. 같은 밀림을 아이템 이식에서는 번호-1로 고쳤음(`games\mount-blade-warband.md:86`) | 기능 정의에 빠른 문자열 대체(번호-1)를 넣고, 이식 문자열 중 pandol 번호 3550 이상인 것을 전수 대조. 게임에서 동료 합류 문구 1회 확인 | 표시되는 글은 확정(생성 결과 해독), 밀림 시작 위치와 바른 글은 추정 |
| PF-C02 | 중 | `build\ps3\10_features\languages\en\dialogs.csv:4498`, `:4656`, `quick_strings.csv:3099` / `port_features.py:666-705` | 설치본 번역에 글꼴에 없는 기호가 들어감: 4498행 `【】`와 `·`, 4656행 `—` 8개, 3099행 `·`. `build\ps3\module\languages\ko`의 같은 줄도 같음 | `port_translations`가 pandol csv 줄을 글꼴 검사 없이 붙임. `font_ok`는 설정 화면 문구에만 쓰임(`pf_settings.py:93`) | 번역 붙일 때 `font_ok` 검사 + `ko` 덮어쓰기로 3줄 수정, 시험에 번역 글꼴 검사 추가 | 확정 |
| PF-C03 | 중 | `build\ps3\10_features\conversation.txt`의 `dlga_member_talk:member_toggle_weapons` / `features.json` weapon_sets | 무기 2세트 동료 대화 선택지에 켜기 조건이 없음. 설정에서 꺼 두어도 동료 대화에 선택지가 나오고 동작함 | `pf_on_weapon_sets`는 `menus.txt` 5곳에서만 참조되고 `conversation.txt` 참조 0. "모두 기본 꺼짐"(`HANDOFF.md:168`)과 어긋남 | 대화 조건에 토글 비교를 끼우는 훅 추가 | 확정 |
| PF-C04 | 중 | `build\ps3\10_features_log.json` `range_warnings` / `conversation.txt`의 `dlga_lord_talk:npc_Hazeldine3_1_Y` | 장비 강화 대화의 아이템 범위 4개가 pandol과 다른 아이템 집합을 가리킴(13↔6, 3↔0, 78↔237, 54↔46개). 강화 가능 대상이 달라지고, 결과 블록은 금액 차감·아이템 제거 뒤 접두사 붙인 아이템을 지급함 | 로그의 범위 경고 4건 + 대화 결과 해독. 문서에 없음(PF-D07) | 범위를 아이템 목록으로 바꾸거나 해당 대화를 `only`에서 제외, 문서에 기록 | 확정(범위 차이), 게임 영향은 미확인 |
| PF-C05 | 중 | `build\ps3\module\menus.txt`의 `menu_camp_action` | 캠프 → 행동 선택지가 19개(pandol 3개 `mno_pf_sort_inventory`·`mno_pf_faction_relations`·`mno_pf_sort_party` 포함)라 표시 한계를 넘을 수 있음. 맨 끝 `mno_camp_action_4a`(돌아가기)가 가려질 수 있음 | `games\mount-blade-warband.md:81`: 15개까지 표시 확인, 17개에서 잘림. 조건부 선택지가 많아 동시에 몇 개 보이는지는 세이브에 따라 다름 | 모든 토글을 켠 세이브에서 표시 수 확인, 넘으면 하위 메뉴로 옮김 | 추정 |
| PF-C06 | 중 | `tools\wbmerge\pf_hooks.py:401`, `:470`, `:482` | 일부 기능만 뺄 때 단순 트리거 자리가 보존되지 않을 수 있음. 편집이 0개면 일찍 돌아가고(`:401`), 단순 트리거 자리표는 `add and simple_layout`일 때만(`:470`), 트리거는 `add or trigger_layout`(`:482`)로 조건이 다름 | 코드 대조. 현재 선택 34개에서는 발현하지 않음 | 두 조건을 `or`로 통일하고 `:401` 앞에서 자리표 처리 | 확정(코드), 발현은 잠재 |
| PF-C07 | 하 | `build\ps3\10_features\scripts.txt`의 `pf_auto_sell_all`(연산 15~24) / `features.json` auto_sell·weapon_sets의 `subst` | pandol 동료 범위 `trp_npc_azrael..trp_quick_battle_troops_end`가 빈 범위가 되어 이식 동료 10명이 자동 판매 대상에서 빠짐. 두 기능의 `subst`(`trp_npc_azrael→trp_quick_battle_troops_end`)는 `trp_npc_azrael`이 이식된 뒤로 쓰이지 않음 | 로그 `range_warnings` 2건(11→0), `subst_used` 8건에 해당 대체 없음. 동료 수·주급·무기 세트는 목록 비교로 보강돼 있음 | 자동 판매에도 이식 동료 목록 보강, 안 쓰는 `subst` 삭제 | 확정 |
| PF-C08 | 하 | `tools\wbmerge\port_features.py:728-735` | 배치(`features_layout.json`)와 결과가 달라지거나 줄어도 경고만 내고 성공 종료 | 코드 | `--update-layout` 없이 불일치면 실패 종료 | 확정 |
| PF-C09 | 하 | `tools\wbmerge\pf_hooks.py:329-332` | `menu_option` 훅의 조건 변수가 항상 `pf_on_<키>`. `toggles`가 있는 기능에 쓰면 설정 화면이 바꾸는 변수와 달라 선택지가 영영 안 보임 | 설정 화면은 `toggles` 우선(`pf_settings.py`). 현재 해당 조합 없음 | 같은 규칙을 한 함수로 | 확정(코드), 발현은 잠재 |
| PF-C10 | 하 | `tools\wbmerge\pf_hooks.py:364` | `mode: all` splice에 `expect`가 없어도 통과 | `if 'expect' in h and …` | `all`·`replace`에는 `expect` 필수로 | 확정 |
| PF-C11 | 하 | `tools\wbmerge\port_features.py:263-299` | 이식 병종의 장면 칸(레코드 다섯째 값)을 번호 그대로 옮김. pandol 장면 491개 대 Complete 489개라 값이 있으면 다른 장면을 가리킴 | 코드. 현재 이식 병종 124개의 값은 모두 0 | 0이 아니면 이름으로 변환하거나 실패 | 확정(코드), 발현은 잠재 |
| PF-C12 | 하 | `features.json` npc_companions_pilot 여덟째 훅 `"interval": 24` | 간격이 숫자 `24`로 `simple_triggers.txt`에 기록됨(다른 줄은 `24.000000` 형식, `pf_hooks.py:476`이 그대로 출력) | 생성 결과 대조. 엔진이 읽는 데 지장은 미확인 | 출력 때 소수 6자리로 통일 | 확정(형식 차이) |
| PF-C13 | 하 | `tools\wbmerge\pf_settings.py:53-55`, `:90` / `dialogs.csv:4498` | 죽은 문구 2건: 안내 문구의 "(미연결)"은 붙을 기능이 현재 없음. `dlga_lord_talk:npc_lin4_2` 대사는 제외한 고유 능력(월영 검무) 효과를 안내함 | 설정 31줄 모두 훅 있음. 고유 능력 제외는 `HANDOFF.md:193` | 문구 정리, 해당 대사는 `ko`로 능력 안내를 뺀 글로 | 확정 |
| PF-C14 | 하 | `tools\wbmerge\port_skin_hair.py:61` | `module.ini` 줄 끝을 `\r\n`으로 가정해 리소스 줄을 찾음. 줄 끝이 `\n`이면 삽입 위치를 못 찾음 | 코드. 현재 결과(`module.ini`:525)는 정상 | 줄 끝 무관하게 찾기, 못 찾으면 실패 | 확정(코드), 발현은 잠재 |

### 3-3. 시험 공백·게임 미확인

| ID | 항목 | 출처 문서 | 지금도 유효한가 | 확인 방법 제안 |
| --- | --- | --- | --- | --- |
| PF-T01 | 전투가 필요한 기능: 자동 포로 구출·획득, 처치 수 통계, 전장 미니맵, 말 이탈, 강인함 회복, 말 감속, 낙마 피해, 창 파손, AI 3종(사수·기창 방패·무기 교체) | `HANDOFF.md:170`, 보고서1 129·130·158·159·162·175행 | 유효 | 쫓아오는 적과 야전 1회(토글 모두 켬), 전투 뒤 메뉴와 로그 확인 |
| PF-T02 | 시간 경과·AI 행동이 필요한 세계 시스템(영주 포로 전환·주둔군 교환·포로 판매·세력 복벽·적 영토 감속·포로 탈출), 군사 동향·식량 보고, 순찰 알림 축소 | `HANDOFF.md:170`, 보고서1 131·160·161행 | 유효 | 토글 켜고 30일 이상 대기, 메시지·오류 로그 확인 |
| PF-T03 | 마을 메뉴의 `마을 지원` 표시 | `HANDOFF.md:170` | 유효 | 토글 켜고 자기 영지 마을 진입 |
| PF-T04 | 무게 페널티(시험 캐릭터 힘 435라 0) | `HANDOFF.md:170` | 유효 | 힘 낮은 캐릭터 또는 새 게임 |
| PF-T05 | 대규모 전투 부하, AI 기능 부하 비교 | `HANDOFF.md:170`, 보고서1 130행 | 유효 | 큰 전투에서 켬·끔 비교 |
| PF-T06 | 이식 메뉴 번역의 게임 내 표시(세력 복벽 본문, 마을 지원 선택지 2개) | `HANDOFF.md:172` | 유효(시작 옵션 메뉴는 `HANDOFF.md:189`에서 확인됨) | PF-T02·T03과 함께 |
| PF-T07 | 월드맵 전투력 표시가 지도에 안 보이는 원인 | `HANDOFF.md:171`, 보고서1 163행, 보고서2 58·100행 | 유효(기능은 선택에서 빠짐, 자리 변수 4개만 남음) | 보고서2 100행의 조사 순서 |
| PF-T08 | 기사단 지부의 실제 표시(선술집 등) | `HANDOFF.md:123`·`:189`, 보고서2 139행 | 부분 해소(`games\mount-blade-warband.md:169`, 2026-12-03) | 남은 부분만 재확인 후 문서 갱신 |
| PF-T09 | 동료가 있는 세이브의 실제 자동 판매 | `HANDOFF.md:191` | 유효(PF-C07과 함께) | 동료 있는 세이브의 시장 |
| PF-T10 | 신규 군축의 민병대 인원 변화 | `HANDOFF.md:191`, 보고서2 162행 | 유효 | 60명 넘는 민병대 부대를 두고 7일 대기 |
| PF-T11 | 실제 왕국에서 봉신 이름에 칭호가 붙는지(영지 하사·교환 시점) | `HANDOFF.md:192`·`:123`, 보고서2 177행 | 유효 | 왕 세이브에서 영지 하사 |
| PF-T12 | 동료 실제 합류 경로(몸값 중개인·훈련관·도시 6 연쇄, 접견실의 경유 인물 3D 대화, 말브랑 150일, 해밀턴 경유 2명), 엘리스·바크르 개인 대화, 전투에서의 동료 | `HANDOFF.md:194`·`:123`, 보고서2 247·285행 | 유효 | 접견실 진입 대화, PF-C01 문구도 함께 |
| PF-T13 | 가문 지원 효과(168시간·10%), 멜리틴·베카비아·메텐하임 분기는 문화 변수가 늘 0이라 미실행 | `HANDOFF.md:196`·`:199`·`:123`, 보고서2 190·322행 | 유효(분기 미실행은 알려진 제한) | 아내 있는 세이브, 장기 대기 |
| PF-T14 | 전투 직전 메뉴 5곳의 무기 세트 선택지 | `HANDOFF.md:196`·`:123` | 유효 | 토글 켜고 야전·공성 직전 메뉴 |
| PF-T15 | 술집 용병 영웅 고용(3D), 린 합류(120일·조건), 용병 영웅 개인 퀘스트 연쇄, 영주의 용병단 고용 | `HANDOFF.md:198`·`:123`, 보고서2 318행 | 유효 | 술집 진입, 120일 이후 세이브 |
| PF-T16 | 전역 변수·트리거 추가 뒤 기존 세이브 장기 진행 | 보고서1 226행 | 유효(짧은 로드·7일 대기만 확인됨) | 기존 세이브 30일 이상 진행 |
| PF-T17 | 설정 화면에서 체크박스를 아주 빠르게 누르면 모드 옵션 화면으로 돌아간 사례 1회 | 보고서1 171행 | 유효(재현 안 됨으로 남음) | 31줄 상태에서 재시도 |
| PF-T18 | 머리 54번 `woman_hair_t_new`가 대머리처럼 보임(pandol 원본과 직접 비교 못 함) | `HANDOFF.md:195` | 유효 | 뷰어로 메시 확인 |
| PF-T19 | 능력치 재분배·장비 강화의 호출 경로("확인 필요") | 보고서1 119행 | 장비 강화는 NPC 대화로 이식됨(PF-C04), 능력치 재분배는 유효 | 정적 분석 재시도 |
| PF-T20 | 시작 단계 2의 제국(야노스) 선택지가 시험 배경에서 안 보임(조건에 따른 것으로 추정) | 보고서2 144행 | 유효(추정으로 남음) | 제국 관계 0 이상 배경으로 시작 |
| PF-T21 | pandol 전용 세력을 새로 만들 때의 세이브 호환 | `HANDOFF.md:541` | 유효(빈 세력 대체로 회피 중) | 필요해질 때만 |
| PF-T22 | 얼굴·스킨 대응과 동료 영입 경로 | 보고서2 219행 | 낡음(뒤 작업에서 이식, PF-T12로 흡수) | 문서 줄 정리 |
| PF-T23 | 이식 빠른 문자열 표시(동료 합류·병사 고용·강인함 회복·용병 영웅 합류 알림) | 이번 검수(PF-C01) | 새 항목 | 임시 메뉴 없이 동료 합류 1회, 야전 60초 |
| PF-T24 | 캠프 → 행동 메뉴에 동시에 보이는 선택지 수 | 이번 검수(PF-C05) | 새 항목 | 토글 모두 켠 왕 세이브 |
| PF-T25 | `test_port_features.py`가 `runall.sh`에 없음. 기본 입력 `build\pctf_build`(2026-11-29)가 현재 `build\ps3\09_pctf`와 다름(`test_port_features.py:12`, `:30`) | 이번 검수 | 새 항목 | 전체 시험 목록에 넣고 입력을 `ps3\09_pctf`로 |
| PF-T26 | 배치 시험이 변수·단순 트리거·병종만 보고 부대 틀·트리거 순서는 안 봄(`test_port_features.py:392-396`) | 이번 검수 | 새 항목 | `pt`·`trigger` 비교 추가 |
| PF-T27 | 번역 글꼴 검사, 빠른 문자열 밀림 검사, `port_skin_hair.py` 시험이 없음 | 이번 검수(PF-C01·C02·C14) | 새 항목 | 시험 추가 |
| PF-T28 | 설정 화면이 31줄이 된 뒤의 스크롤·끝줄 표시 재확인 기록이 없음(확인 기록은 24줄 이하 시점) | `HANDOFF.md:169`, 보고서1 175행 | 유효 | 설정 화면 맨 아래까지 스크롤 |

### 3-4. 정리 후보

| ID | 대상 | 이유 |
| --- | --- | --- |
| PF-X01 | 보고서2의 249행 뒤 절 순서, 251·315행 | `## 설치 시 참고` 뒤에 본문 절이 이어지고 낡은 수치가 남음(PF-D11) |
| PF-X02 | 보고서1의 '보류 13개' 서술 | 그 뒤 대부분 이식됨. 상단에 보고서2 안내 필요 |
| PF-X03 | `tools\build_complete.ps1:177` 주석 | `tools\wbmergeeatures_layout.json`으로 보임(`\f`가 폼피드로 들어간 오타) |
| PF-X04 | `tools\wbmerge\features_selected.txt:44` 주석 "릴레아하" | 다른 문서의 "릴리아"와 표기가 다름 |
| PF-X05 | `features.json` auto_sell·weapon_sets의 `subst` | 현재 쓰이지 않음(PF-C07) |
| PF-X06 | 선택 안 된 `party_strength`의 자리 변수 4개(`pf_g_party_strength`·`pf_g_party_strength_modula`·`pf_g_strong_wall`·`pf_ui_cb_party_strength`) | 세이브 자리 유지용이라 지우면 안 됨. `features_layout.json` 옆에 그 사실을 적어 둘 것 |
| PF-X07 | `build\pctf_build`, `build\features_build` 등 옛 빌드 폴더 | 현재 사슬(`build\ps3`)과 내용이 달라 시험 기본 입력으로 쓰이면 혼동(PF-T25) |
| PF-X08 | `pf_settings.py`의 "(미연결)" 문구 | 붙을 기능이 없음(PF-C13) |

## 4. 화면 목록

| 화면(presentation·메뉴 이름) | 진입 경로 | 생성기 파일 | 문서상 게임 확인 여부 |
| --- | --- | --- | --- |
| `prsnt_pf_settings` | 캠프 → 모드 설정 → `pandol 기능` | `pf_settings.py` | 확인(켜기·끄기·저장·재로드·Esc·스크롤, `HANDOFF.md:169`). 31줄 상태 재확인 기록 없음(PF-T28) |
| `prsnt_relations_with_factions`, `prsnt_relations_with_lords_by_faction`, `prsnt_relations_with_factions_by_faction`, `prsnt_faction_relations_report` | 캠프 → 행동 → `세력 관계 보기 (막대 그래프)`(`mno_pf_faction_relations`, 켰을 때만) | `port_features.py`(pandol 화면 그대로) | 확인(화면 3종 오가기·뒤로, `HANDOFF.md:190`) |
| `prsnt_mini_map` | 전투 중(전장 미니맵 켬) | `port_features.py` + 미션 트리거 훅 | 미확인(PF-T01) |
| `prsnt_set_lord_title` | `menu_lord_new_title_module`에서 칭호 고르기 | `port_features.py` | 임시 메뉴로 확인(`HANDOFF.md:192`), 실제 왕국 미확인(PF-T11) |
| `menu_start_game_choice`, `menu_start_game_open_ammo_decrease_or_not`, `menu_start_game_build_all_knighthoods_or_not` | 새 게임 시작 메뉴 → 계속 | `port_features.py`(`menus`·`ko`) | 확인(`HANDOFF.md:189`), 지부 표시는 부분 확인(PF-T08) |
| `menu_start_as_a_lord`, `menu_start_as_a_lord_2` | 시작 단계 2 `mno_pf_start_as_a_lord` | `port_features.py` + `menu_option` 훅 | 확인(`HANDOFF.md:189`), 제국 선택지 미표시 사례(PF-T20) |
| `menu_village_assistance` | 마을 메뉴 `mno_pf_village_assistance` | `port_features.py` + `menu_option` 훅 | 미확인(PF-T03) |
| `menu_kingdom_rebellion` | 세력 복벽 발생 때 | `port_features.py` | 미확인(PF-T02·T06) |
| `menu_NPC_auto_sell` | 시장 `mno_pf_npc_auto_sell` | `port_features.py` + `menu_option` 훅 | 동료 없는 세이브로 선택지·메시지 확인(`HANDOFF.md:191`), 실제 판매 미확인(PF-T09) |
| `menu_lord_new_title_module` | 캠프 → 행동 `귀족 봉신들의 작위를 설정한다`(왕, 켰을 때) | `port_features.py` + splice 훅 | 임시 메뉴로 확인(`HANDOFF.md:192`) |
| 캠프 → 행동 선택지 `mno_pf_sort_inventory`, `mno_pf_sort_party` | 캠프 → 행동 | `pf_hooks.py`(`menu_option`) | 확인(`HANDOFF.md:169`, `:191`). 선택지 수 한계는 PF-C05 |
| 전투 직전 메뉴 5곳의 `mno_pf_member_toggle_weapons` | 야전·공성 직전 메뉴 | `pf_hooks.py`(`menu_option`) | 미확인(PF-T14) |
| 동료 대화 `dlga_member_talk:member_toggle_weapons` | 동료와 대화 | `port_features.py`(`dialogs`) | 확인(엘리스 세트 전환, `HANDOFF.md:196`). 토글 조건 없음(PF-C03) |
| 이식 대화 681줄(영주·술집 주인·몸값 중개인·훈련관·상인·동료) | 해당 인물과 대화 | `port_features.py`(`dialogs`) | 일부만 임시 메뉴로 확인(`HANDOFF.md:194`, `:197`, `:198`), 실제 경로 미확인(PF-T12·T15) |
| 얼굴 편집 '미녀' 머리 58칸 | 새 게임 캐릭터 생성 | `port_skin_hair.py` | 확인(58칸 모두, `HANDOFF.md:195`). 54번 모양은 PF-T18 |

## 5. 검수하지 못한 것과 이유

- 시험·빌드·생성기·게임 실행: 규칙상 금지. 따라서 `test_port_features.py`의 현재 통과 여부와 모든 게임 내 표시는 확인하지 못했다.
- 기능 정의 47개 전수 이식 결과: 선택된 34개의 생성 결과만 봤다. 선택되지 않은 13개는 정의만 읽었다.
- 이식 대화 681줄, 미션 트리거, 세력 관계 화면(연산 1,355개)의 뜻 전수 대조: 금지 기호·빠른 문자열 참조·토글 조건·범위 경고 위주로만 봤다.
- PF-C01의 밀림이 시작되는 정확한 번호(3550~3570 사이)와 pandol 원본 파일 자체의 문제인지 설치된 pandol 사본의 문제인지: 비교할 다른 pandol 사본을 찾지 않았다.
- `port_resources.py` 내부(10b가 부르는 BRF 추출)와 `port_items.py`의 `Porter` 본체: 이 단위 범위 밖이라 호출 계약만 봤다.
- UIS(12단계)가 계산해서 쓰는 `trp_find_item_cheat` 슬롯과 pandol 재배정 슬롯의 겹침: 상수 슬롯만 대조했다.
- 캠프 → 행동 메뉴에서 실제로 동시에 보이는 선택지 수(PF-C05): 조건이 세이브 상태에 달려 있어 정적 분석으로 확정하지 못했다.
