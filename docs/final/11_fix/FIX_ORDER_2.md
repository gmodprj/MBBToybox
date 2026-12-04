# 수정 지시서 2 — 문서 정정

Dec 04, 2026 · @claude

최종 검수에서 확정한 문서 지적 가운데 설계·작업 문서(`docs/`, `tools/wbmerge/README.md`, `reports/` 등)에 해당하는 것을 고치는 지시서다. 인계 문서(`HANDOFF.md`)·규칙 문서(`CLAUDE.md`)·게임별 문서(`games/`)·루트 `README.md`·`docs/FEATURES.md`·`docs/final/`은 검수 세션이 직접 정리하므로 이 지시서의 범위가 아니다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 기준일 2026-12-04. 지금 설치본 이름과 시험 기본 입력은 위임 지시가 알려 준다(아래에서는 `<설치본>`으로 적는다).

## 0. 범위와 규칙

- 이 지시서(FIX_ORDER_2)의 항목만 수행한다. 끝나면 보고하고 정지한다. 다른 지시서나 다른 작업으로 넘어가지 않는다.
- 명세에 없는 내용을 추측해 쓰지 않는다. 근거(코드·빌드 산출물·로그)에서 확인할 수 없는 수치는 고치지 말고 `NEEDS_CONTEXT`로 보고한다(다른 항목은 계속한다).
- 모든 git·파일 명령은 절대경로 또는 `git -C "E:/Toybox's/MBB Toybox"`를 쓴다. `cd` 뒤 상대경로로 명령하지 않는다.
- 브랜치: 위임 지시가 알려 주는 커밋에서 `fix/final-audit-2`를 만들어 작업한다. `develop`·`main`·다른 작업 브랜치에 커밋하거나 병합하지 않는다. 푸시하지 않는다(원격 없음). 작업을 마치면 브랜치를 `fix/final-audit-2`에 둔 채로 끝낸다.
- `git add`는 자신이 바꾼 파일만 경로를 적어서 한다. `git add -A`·`git add .`·`git commit -a`·`git stash`·`git clean`·`git reset --hard`·`git checkout -- .`를 쓰지 않는다.
- 커밋은 단위(1~9절)마다 하나, 10절은 따로 하나. 메시지 끝에 `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`.
- 고치는 파일은 아래 표의 `위치`에 적힌 문서(와 주석을 고치라고 적힌 `tools/` 파일의 주석·문서 문자열)와 `docs/final/11_fix/FIX_REPORT_2.md`뿐이다. `HANDOFF.md`·`CLAUDE.md`·`games/`·`README.md`·`docs/FEATURES.md`·`docs/final/`의 다른 파일은 고치지 않는다. 한 지적의 위치에 이 파일들이 섞여 있으면 그 부분은 건너뛰고 보고서에 `검수 세션 몫`이라고 적는다.
- 코드의 동작은 바꾸지 않는다. `tools/` 파일은 주석·문서 문자열만 고칠 수 있고, 고친 뒤 그 파일이 든 시험을 돌려 통과를 확인한다.
- 건드리지 않는 것: 게임 폴더, 세이브·WSE 문서 폴더, `backup\`, `download\`, `build\`, 다른 저장소(`E:\Toybox's\MB2B Toybox`). 게임을 실행하지 않는다.
- 문서 규칙(`CLAUDE.md` 5절): Markdown, 한국어, 날짜는 `YYYY-MM-DD`, 변하는 수치에는 기준 빌드나 기준일을 붙인다. 모드 설명·패치 노트 원문을 길게 옮기지 않는다.
- 이력 문서를 고칠 때는 지난 기록을 지우지 않는다. 낡은 "지금"은 그 절의 날짜를 붙여 "당시"로 고치고, 지금 값은 한 곳(그 문서의 현재 상태 절)에만 적는다.
- 수치를 고칠 때는 적힌 근거를 그대로 믿지 말고 `<설치본>`의 산출물이나 코드에서 다시 세어 맞는지 확인한다. 수정 지시서 1·3으로 바뀐 것(문구, 버튼 이름, 화면 좌표, 시험 건수)은 `docs/final/11_fix/FIX_REPORT_1.md`·`FIX_REPORT_3.md`와 지금 코드를 기준으로 적는다.

## 1. 커스텀 병종 트리(PCTF)

| ID | 심각도 | 위치 | 내용 | 근거 | 조치 |
| --- | --- | --- | --- | --- | --- |
| PCTF-D03 | 중 | `HANDOFF.md:311`, `docs/pctf-unsupported-features-plan.md:29` | 새 데이터를 둘 `빈 슬롯(16350~)`. 16350은 2026-12-01에 `E_FROM`(편집기를 연 곳)으로 쓰기 시작했다 | `tools/pctf/pctf_const.py:69`(`E_FROM = UXP_BASE + 2 * POOL` = 16350), `:629`(`e_from` 구역), 커밋 `8d3a17b`(2026-12-01). 계획 문서 마지막 커밋은 2026-11-27 | `16351~`로 고친다(빌드 때 `check_slot_ranges()`가 겹침을 잡기는 한다) (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| PCTF-D05 | 중 | `docs/ui/02-screen-inventory.md:50` 등 문서 전체, `docs/ui/00-ui-principles.md:12` | 화면 목록이 2026-11-24 상태다(저장 데이터 v3, 대부분 화면 `없음`, 시험 메뉴 포함). 00은 `화면 25개`라고 가리킨다 | 지금은 v5(`pctf_const.py`의 `VERSION`), Presentation 13개, 시험 메뉴 제거(`docs/ui/08-implementation-tracking.md:23`) | 02를 지금 13개 화면 기준으로 고치거나 머리말에 '2026-11-24 분석 시점, 현재 상태는 08'을 적는다 |
| PCTF-D09 | 하 | `docs/ui/08-implementation-tracking.md:31`, `:55` | 9.6단계에 `build\uifiles_full`(현재 설치본)이라 적음(같은 문서 5줄은 '지금 설치본은 HANDOFF 1장'). 단계 표에 쌍둥이(11-26)·병과(11-27)·화기와 복제(12-02)가 없고, 55줄은 '모든 화면을 2026-11-24 게임 내 조작으로 확인'이라 적음 | `HANDOFF.md:143`, `docs/review/FIREARM_2026-12-02.md:12-13`, `docs/review/README.md:76-79` | '(현재 설치본)'을 지우고 9.7 이후 단계를 덧붙인다 |
| PCTF-D10 | 하 | `docs/ui/03-layout-spec.md:66`, `docs/ui/05-ui-state-model.md:39`, `reports/…PCTF MVP 정리….md:47` | 숙련 `6개`·`숙련 6` | 2026-12-02부터 7종(`pctf_const.py`의 `STAT_EXTRA`, `docs/review/FIREARM_2026-12-02.md:35`) | 7로 고친다(보고서는 작성일 기준이라 주석만 달아도 됨) |
| PCTF-D11 | 하 | `docs/ui/06-engine-limitations.md:27`, `docs/ui/07-ui-test-cases.md:21-32` | `Esc 처리 미확인`, 시험 항목 결과가 전부 `미시험`·`미구현` | 전 화면 Esc 구현·게임 확인(`docs/review/README.md:33, 76`), 화면별 게임 확인(`docs/ui/08-implementation-tracking.md:14-31`) | 결과 칸을 갱신하거나 '2026-11-24 계획 시점' 표기를 단다 |
| PCTF-D12 | 하 | `tools/pctf/trees/README.md:52` | 명세의 `stats` 키 목록에 `화기`가 없다 | `tools/pctf/tree_cfg.py:35`(`STAT_OF`가 `STAT_ALL`에서 만들어져 `화기` 사용 가능), `docs/review/FIREARM_2026-12-02.md:24` | 숙련 목록에 `화기`를 넣는다 |
| PCTF-D13 | 하 | `reports/…PCTF MVP 정리….md:116`, `:97`, `:99` | `레벨은 직접 지정 연산이 없어 표시만 한다`(같은 문서 46줄은 '레벨 올리기'), 승급 대상 없는 버튼이 `(2000000000d)`로 보인다, 게임 버튼은 `기본 크기만 쓴다` | `tools/pctf/pctf_scripts.py:1461-1470`(`pctf_lv_apply`), `tools/pctf/core_patch.py:253`(`NO_UPGRADE_XP`로 버튼 숨김), `pctf_ui.py:61-63` | 보고서에 뒤 변경을 한 줄씩 덧붙이거나 그대로 두고 HANDOFF를 기준으로 삼는다 |
| PCTF-D15 | 하 | `docs/review/README.md:43` | `PCTF 안 쓰는 메뉴 3개`. 도달할 수 없는 메뉴는 2개다 | `build\ps3\module\menus.txt`에서 `menu_pctf_equip`·`menu_pctf_enchant`는 서로만 참조. `menu_pctf_reset_confirm`은 `mno_pctf_repair`가 연다(`tools/pctf/core_patch.py:365`) | 2개로 고치고 메뉴 이름을 적는다 |

## 2. pandol 고유 기능 이식

| ID | 심각도 | 위치 | 내용 | 근거 | 조치 |
| --- | --- | --- | --- | --- | --- |
| PF-D06 | 하 | `HANDOFF.md:123`, `features.json:5509` | "보류 동료 7명 모두" 이관이라 했으나 실제 이관은 6명 | 시범 4명 뒤에 붙은 동료는 아즈라엘·헤르겐·말브랑·칼다사르·쿠로캄바키주아토·린 6명(`features_layout.json` `trp`). `HANDOFF.md:24`의 "동료 10명"이 맞는 수 | "6명(남은 1명은 미이식)"으로 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| PF-D08 | 하 | `HANDOFF.md:123`, `:189`, 보고서2 139행 | "기사단 지부 표시 미확인"이 그대로 남음 | `games\mount-blade-warband.md:169`에 2026-12-03 `모든 기사단 지부 건립` 선택 결과가 기록됨 | 세 곳을 "부분 확인(2026-12-03)"으로 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| PF-D09 | 하 | `features.json` `start_choice`의 `ko`(시작 옵션 주둔군 안내) | 안내 문구의 병종 이름 "용병 저격수·용병 하사관"이 게임 표기와 다름 | 설치본 `languages\en\troops.csv:125` `용병 석궁 명사수`, `:119` `용병 미늘창병` | 게임 표기로 맞춤 |
| PF-D11 | 하 | 보고서2 249·251·315행, 보고서1 머리말 | 보고서2는 `## 설치 시 참고` 뒤에 `### 6-2`~`6-4`가 붙어 절 순서가 어긋나고, "남은 단계(T2~T5)"·"남은 채움 칸 67개"가 낡음. 보고서1(24개 시점)에는 뒤 문서 안내가 없음 | 문서 대조. 현재 남은 칸 59 | 보고서2 절 순서 정리, 낡은 줄에 기준일 표기, 보고서1 상단에 보고서2 안내 한 줄 |

## 3. Pendor Tweaks

| ID | 심각도 | 위치 | 내용 | 근거 | 조치 |
| --- | --- | --- | --- | --- | --- |
| PTW-D04 | 중 | `HANDOFF.md:243`, `docs/pendor-tweaks-design.md:150`, `tools/wbmerge/README.md:29`, `tools/build_complete.ps1:205~206` | '기능만 빼려면 `tweaks_selected.txt`를 비우고 다시 빌드'(`-NoTweaks`도 같음)라고 적혀 있으나 FIX-4 뒤로는 그렇게 되지 않는다. 14단계가 기준선의 `ptw_` 변수 80개를 최종 목록에서 찾지 못해 `FIX-4: 기준선 변수가 최종 목록에 없음`으로 멈춘다. 멈추지 않더라도 표식(1774번)과 15~18단계 변수 번호가 모두 당겨져 기존 세이브와 맞지 않는다. 또 선택이 비면 `build` 설정(스킬 최대 15)도 적용되지 않는다(`apply_build` 앞에서 돌아감) | `latefix.py:110~113`, `var_baseline.txt:1603~1682`, `ptw_tweaks.py:245~246`·`252` | 복구 행을 '백업 txt 34개로 되돌린다'만 남기고, 선택 비움·`-NoTweaks`는 지금 세이브와 함께 쓸 수 없다고 적는다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| PTW-D05 | 중 | `HANDOFF.md:124`, `HANDOFF.md:241`, `docs/pendor-tweaks-design.md:298`·`365`·`458` | '미확인' 목록이 다섯 곳에 흩어져 서로 다르다. 5-3절 241행에는 2026-11-26분(감액 2개, 전리품·몸값·번영도·식량)과 2026-11-29분(화면 저장·재로드, 요새 재건 줄, 도시·성 건설)이 없고, 5절 124행에는 포로 매각 가격, 100% 미만 경험치, WSE2 없이 실행, 요새 재건 줄이 없다 | 해당 줄 대조 | 5-3절 '미확인' 행 하나로 모으고 5절은 그 행을 가리킨다(목록은 3-3절 PTW-T01~T20) (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| PTW-D07 | 중 | `HANDOFF.md:225~255`, `docs/pendor-tweaks-design.md` 전체 | 숫자 상자가 네 자리까지만 보여 1만을 넘는 Pendor Tweaks 값이 잘린다는 사실이 OSO 문서에만 있고 Pendor Tweaks 문서(5-3절 주의, 설계서)에는 없다 | `docs/oso/OSO_13_IMPLEMENTATION_LOG.md:760`, `docs/oso/OSO_10_UI_UX.md:25`·`46` | 5-3절 주의에 한 줄 더하고 PTW-C01과 함께 처리 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| PTW-D09 | 하 | `HANDOFF.md:75`, `tools/wbmerge/README.md:29~30` | 설계서 설명이 '연결표 15절(22개)·15-2절(7개)·15-1절'에서 멈춰 16절(9개)·17절(4개)이 없다. README의 훅 목록은 'result·param·before·tick·simple'로 after·custom·메뉴·화면 대상이 빠졌고, 시험 설명에 5~7단계(보정 해석·직접 쓴 블록·건설·재건)가 없다 | `tweaks.json` `about`, `test_ptw_tweaks.py:297~400` | 두 줄을 지금 내용으로 고친다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| PTW-D10 | 하 | `docs/pendor-tweaks-design.md:217~230` | 13절 '남은 확인 항목' 표가 첫 줄만 해소 표시이고 나머지는 2026-11-24 그대로다. 새 게임 초기화(HANDOFF 240행에서 확인), 콜백 반환 위치(구현으로 해소), 대화의 경험치 직접 호출(시간 추적으로 대체), 포로 탈출 경로·CKO 유지비·동료 수 제한(15절에서 해소), 레벨업 콜백(시간 추적으로 대체), 전투 규모·증원(만들지 않기로 함)이 모두 열린 항목처럼 보인다 | `docs/pendor-tweaks-design.md:243~298`, `HANDOFF.md:240` | 표에 해소 표시를 하거나 '15~17절이 대체'라고 적는다 |
| PTW-D11 | 하 | `docs/pendor-tweaks-design.md:260`, `HANDOFF.md:225~255` | 관계 변화 %가 '목표값에 맞추는' 원본 스크립트에도 곱해진다는 사실과 그 보완이 18단계 DFES(`set_player_relation_with_faction` 동안 배율 끔)에 있다는 것이 Pendor Tweaks 문서에 없다 | `docs/dfes/DFES_03_LOG.md:95`, `dfes_sites.py:32`, `build\ps3\module\scripts.txt:559~560` | 5-3절 주의와 설계 15절 관계 줄에 적는다(PTW-C06과 함께) (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |

## 4. 전체 아이템 상점, 후기 고정 수정, 쿠알리스 보석 주머니

| ID | 심각도 | 위치 | 내용 | 근거 | 조치 |
| --- | --- | --- | --- | --- | --- |
| UIS-D02 | 중 | `HANDOFF.md:325`, `tools/wbmerge/uis_patch.py:19`, `docs/uis-design.md:316` | 상태 저장을 '슬롯 200~334'로 적었으나 실제는 200~386이다(228 강화, 229 고정, 336 최근 강화, 337 할인, 338 콤보, 340~382 콤보 순번, 383~386 지불·상한). 설계서 316행은 범위가 겹치게 적혀 있고(200~219와 210~226) 뒤 절(10-7-1·10-10·10-11)에 흩어져 있다. 다음 작업이 335~386을 빈 칸으로 보고 쓸 수 있다 | `uis_patch.py:43~59`(`SLOT_END = 387`), 설치본 `uis_*`·`prsnt_uis_main` 해석 결과 | 인계 문서와 생성기 머리말을 '200~386(204·205·335·339 빈 칸)'으로, 설계서 10-5에 전체 표 한 개 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| UIS-D03 | 중 | `HANDOFF.md:336`, `docs/uis-design.md:423` | '12~15단계만 다시 만들기'가 `build\tweaks_build`·`build\ptw42_tweaks`·`build\ptw42_base_txt`(모두 2026-11-29)를 입력으로 가리킨다. 지금 흐름은 `chain.py` → `build\ps3`이고, `build\ptw42_tweaks`는 `build\ps3\11_tweaks`와 txt 7개(`conversation`·`meshes`·`presentations`·`quick_strings`·`scripts`·`simple_triggers`·`triggers`)가 다르다. 적힌 대로 하면 그 뒤 8b~11단계 변경이 빠진 결과가 나온다 | 폴더 바이트 비교(이번 검수), `tools/wbmerge/chain.py:16~17`·`55~63` | 두 곳을 '`chain.py <새 폴더>`로 9~18단계를 다시 만든다, 12단계 입력은 `build\ps3\11_tweaks`'로 바꾼다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| UIS-D04 | 하 | `docs/uis-design.md:314`, `docs/uis-design.md:318` | '스크립트 6개, 빠른 문자열 61개', '`INIT_VERSION`(2)'. 지금은 스크립트 8개(`uis_balance`·`uis_pay` 추가), 빠른 문자열 161개, `INIT_VERSION` 3 | `uis_patch.py:61`·`84`·`89~113`, `quick_strings.txt` 4,047 → 4,208, 설치본 `uis_init`의 `!troop_slot_eq … 206 3` | 수치 갱신 |
| UIS-D05 | 하 | `docs/uis-design.md:300`, `HANDOFF.md:323`, `tools/wbmerge/uis_patch.py:15` | 구매를 '`troop_add_items` + `troop_remove_gold`'로 적었다. 지금은 `uis_pay`가 성공한 뒤 `troop_add_item`(접두사)를 수량만큼 반복한다 | `uis_patch.py:291~298`, 설치본 `uis_buy` | 문구 갱신 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| UIS-D06 | 하 | `HANDOFF.md:128`, `docs/uis-design.md:385` | 남은 확인에 '저장·재로드'가 그대로 있다. 구매품의 저장·불러오기는 2026-11-29에 확인됐다(`uis8`에 저장 → 불러온 뒤 강화 세 개 유지) | `docs/uis-design.md:372`, `games/mount-blade-warband.md:106` | '저장·재로드'를 지우거나 '화면 상태(쪽·선택·검색어) 재로드'로 좁힌다(UIS-T03) (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| UIS-D07 | 하 | `docs/uis-design.md:43` | `trp_find_item_cheat`를 'troops.txt 30번'으로 적었다. 병종 번호는 4이고(파일 31번째 줄), 같은 이름이 1198번에도 있어 도구는 첫 번째를 쓴다 | `build\ps3\module\troops.txt`, `games/mount-blade-warband.md:99`('4번') | '4번'으로 |
| UIS-D08 | 하 | `reports/…아이템 접두사 정리 (상태·강화·가격 배율).md:41`, `:47`, `:109`, `:118` | 상점 행이 '그 아이템이 허용하는 접두사만'(2026-11-29 뒤 유형 단계 전부), 우수한·정교한 능력치가 '미확인'으로 남아 있다. 같은 문서 114행과 설계서는 실측(우수한 피해 +1, 정교한 변화 없음)을 적었다 | `docs/uis-design.md:372`, `imods.py:49~58` | 109행 문구와 표·미확인 목록을 실측에 맞춘다 |
| QGP-D01 | 하 | `docs/qualis-stack-design.md:76`, `:78` | `qgp_take`·`qgp_take_out`이 'reg0 = 뺀(꺼낸) 개수'를 돌려준다고 적었다. 코드는 reg0을 쓰지 않는다(같은 문서 205행 '`qgp_count`만 reg0을 씀'과도 어긋남) | `qualis_stack.py:89~103`, 설치본 `qgp_take`(16연산)에 reg0 대입 없음 | 5절 표에서 reg0 문구 삭제 |
| QGP-D02 | 하 | `docs/qualis-stack-design.md:110`, `:117`, `:119`, `:121`, `:184` | 설계 절(4~8절)이 결과와 다르다: 정리 호출 '메뉴 머리 끝'(실제 맨 앞), '새 스크립트 7개'(10개), '1시간 트리거 1개 끝에'(기존 #2 맨 앞, 새 트리거 없음), '새 변수 3개'(7개). 184행 '0 데나르'는 게임 표기 '디나르' | `qualis_stack.py:44`·`72~73`·`384`·`392`, `docs/qualis-stack-design.md:203~206`(결과 절은 맞음) | 4~8절 머리에 '설계 기록, 결과는 13절' 한 줄(UIS 문서 9~10행과 같은 방식), 오기 수정 |
| LFX-D01 | 하 | `HANDOFF.md:37`, `tools/wbmerge/latefix.py:22`, `tools/build_complete.ps1:17` | 2절이 14단계를 'FIX-3'만으로 적고 단계 나열이 16단계에서 끝난다(17·18단계 없음, 빌드 문서 단위와 겹침). '표식이 변수 목록 끝'이라는 표현은 14단계 시점 기준이고 지금은 표식 뒤에 941개가 더 있다 | `HANDOFF.md:53`(FIX-4 설명은 있음), `build\ps3\module\variables.txt`(2,716줄, 표식 1775번째) | 2절에 FIX-4와 17·18단계를 더하고, '끝'을 '14단계 시점의 끝(1774번 고정)'으로 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |

## 5. 기사단 요새 통합 운영 본편

| ID | 심각도 | 위치 | 내용 | 근거 | 조치 |
| --- | --- | --- | --- | --- | --- |
| OSO-D05 | 중 | `HANDOFF.md:73`, `HANDOFF.md:351`, `docs/oso/README.md:55`, `tools/wbmerge/test_oso.py:3`, `tools/wbmerge/test_oso.py:35` | 인자 없이 돌릴 때의 시험 기본 입력이 `build\fa4\base15`로 적혀 있고 코드도 그렇다. 지금 15단계 출력 `build\ps3\base15`와 `meshes.txt`·`presentations.txt` 두 파일이 다르다. `test_oso.py` 머리말은 `build\qst_full2`라고 적어 코드와도 다르다 | `test_oso.py:35`의 기본 경로, `runall.sh:2·6`은 `$2/base15`를 넘기므로 묶음 시험은 영향 없음 | 문서의 실행 예에 입력 폴더를 적거나 기본값을 지금 빌드로 바꾼다. 머리말은 코드와 맞춘다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| OSO-D06 | 중 | `docs/oso/OSO_16_NEXT.md:7`, `docs/oso/OSO_16_NEXT.md:33` | "지금 설치본(`pk2`)은 5-15절", "다음 결정 번호는 A132", "A132부터" | 설치본은 `ps3`(5-16절), A132~A139는 `OSO_23`이 썼다(`OSO_DECISIONS.md:120~127`) | `ps3`·5-16절·다음 결정 A140으로 고친다. 이 문서가 '남은 일'의 기준이라 다음 작업이 결정 번호를 겹쳐 쓸 수 있다 |
| OSO-D07 | 중 | `docs/oso/README.md:5`, `:14`, `:28`, `:42~44`, 3절 | 현재 상태가 `OSO_22`·`pk2`에서 멈춤, "결정 A1~A99", "시설 10종", 문서 표에 `OSO_23_PRESETS.md` 없음, 구현 파일 표에 `oso_meshes.py`·OSO_18~23 생성기·`od_probe.py`·`oso_preview.py` 없음 | `docs/oso/OSO_23_PRESETS.md`와 위 파일들이 저장소에 있다 | 문서 색인을 지금 파일 목록과 맞춘다 |
| OSO-D08 | 중 | `docs/oso/OSO_10_UI_UX.md:79`, `:93`, `:69`, `:80`, `:41` | 슬롯 표가 순찰대 기록 `500~559`(20칸 x 3)·기본 인원 `700~849`(50칸 x 3)를 `trp_oso_store_1`에 둔다. 시설 줄 "9 + 10번째", 주둔군 "줄 10(360~369)", "작은 버튼 높이 34", 줄 너비 "355·900" | 기록은 `trp_oso_store_5` 0~199·200~699(`oso_const.py:125`, `oso_scripts.py:46~63`), 시설 13줄, 주둔군 `GS_ROWS` 6(`oso_const.py:201`), `ROW_WIDTHS` 3종(`oso_meshes.py:15`) | 슬롯 표를 병종별로 다시 쓰고 옛 구간은 '비움(다시 쓰지 않음)'으로 적는다 |
| OSO-D09 | 중 | `docs/oso/OSO_11_SAVE_COMPATIBILITY.md:18`, `:75`, `:85`, `:91` | 세이브 호환 문서가 변수 174개, 버전 분기 3까지, 순찰대 기록 store_1 500~559·700~849로 끝난다. 마지막 절이 `OSO_18`(123줄)이고 그 뒤 OSO_19~23에서 늘어난 변수(지금 226개), 버전 4 분기, store_3~10 슬롯 사용이 없다 | `oso_layout.json` 226개, `oso_const.py:20` `VERSION = 4` | OSO_19~23 절을 더한다. 슬롯 배치의 기준 문서라서 빠진 채로는 store_5~10을 빈 것으로 읽을 수 있다 |
| OSO-D10 | 중 | `docs/oso/OSO_15_ORDER_PATROL.md:9`, `:16`, `:17` | "전체 최대 3개", 기록 "`trp_oso_store_1` 슬롯 500 + 20 x 번호", 기본 인원 "슬롯 700 + 50 x 번호" | A132(`OSO_DECISIONS.md:120`): 3·6·10개, `OP_MAX` 10, 기록은 store_5 | 1·2절에 A132를 반영하거나 `OSO_23` 3절을 가리킨다 |
| OSO-D11 | 하 | `docs/oso/OSO_14_SETTINGS.md:14`, `:38`, `docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md:25` | 쪽 "2~11 시설 10종", "123개" | 15쪽(시설 13쪽), 156개 | 수치를 고친다 |
| OSO-D12 | 하 | `docs/oso/OSO_PLAN.md:5`, `docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md:5` | "P0~P17 완료", "P9 남음" | P21까지 끝났다(`HANDOFF.md:340`) | 상태 문장을 고치거나 `README.md`를 가리킨다 |
| OSO-D13 | 하 | `docs/oso/OSO_05_FACILITIES.md:46` | 시설 화면 왼쪽을 "시설 10줄 … (글자 버튼, 선택은 붉은 글씨)"로 적는다 | 지금은 13줄, 줄 버튼(`row_button`, A122)이고 글자 버튼은 규칙상 쓰지 않는다 | 화면 절을 지금 구성으로 고친다 |
| OSO-D14 | 중 | `docs/oso/OSO_23_PRESETS.md:144`, `HANDOFF.md:516` | 프리셋 순찰대의 '귀환·재보충'을 "해석기 시험만"으로 적었는데 해석기 시험이 없다 | `test_oso_preset.py`에 `oso_op_home` 호출이 없고(Grep 0건), `test_oso.py`의 복귀 시험(2057~2218줄)은 프리셋 표시를 쓰지 않는다 | '시험 없음'으로 고치고 OSO-C01과 함께 시험을 더한다(U6 문서, 본편 스크립트 접점) (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |

## 6. OSO 확장(OSO_18~23)

| ID | 심각도 | 위치 | 내용 | 근거 | 조치 |
| --- | --- | --- | --- | --- | --- |
| OSX-D01 | 중 | `docs/oso/OSO_23_PRESETS.md:118`, `HANDOFF.md:513` | OSO_23이 더한 전역 변수 5개의 번호가 어느 문서에도 없다. `oso_c_command_n1~n3` = 2221~2223, `oso_c_ps_mul` = 2224, `oso_ch_preset` = 2225. 문서는 "OSO 변수 배치 끝"이라고만 적었고, OSO 변수가 221 → 226개가 됐지만 총수 2716은 그대로(예비 칸 5개 소비)라는 것, `oso_c_command_per`(2136)가 자리만 남은 미사용 변수라는 것도 없다. OSO_18~22는 번호를 적어 왔다(2197, 2198~2213, 2214~2220) | `tools/wbmerge/oso_layout.json` 끝 5개, `build/ps3/module/variables.txt` 2221~2225번, `oso_const.py:582`. `pk2`는 2221번이 `omcs_pad_0`, `ps3`는 2226번 | OSO_23 8절 또는 새 절에 변수 번호 표를 더하고 HANDOFF 5-16 '코드' 줄에 한 줄 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| OSX-D02 | 중 | `docs/oso/OSO_18_EXPORT_IMPORT.md:28,133,172` | 문서는 시설 12개, 키 `b1~b12`, 등급 보관 슬롯 170~181이라고 적었다. OSO_19가 13번째 시설 `cko`(개인 기사단 지부)를 더해 지금은 `b1~b13`, 슬롯 170~182다. 가져오면 개인 기사단 지부가 명예·보석 조건 없이 생기는데(건물 '높은 쪽' 규칙) 이 동작이 OSO_18·OSO_19 어디에도 없다 | `oso_const.py:21-22`(FACILITIES 13개), `oso_eximp.py:22,195,248,251-253` | OSO_18 3·9-1·9-4절 수치 고침, OSO_19에 '가져오기로 지부가 생김' 한 줄. 의도가 아니면 사용자 결정 필요 |
| OSX-D04 | 중 | `docs/oso/OSO_23_PRESETS.md:61`, `HANDOFF.md:513` | OSO_23 3절은 "`pk2`로 되돌리면 순찰대 기록을 잃는다 … 문서와 HANDOFF에 적는다"고 했지만 HANDOFF 5-16의 되돌리기 설명은 "그 백업을 모듈 폴더에 다시 복사"뿐이다. `ps3`에서 저장한 세이브는 기록이 `trp_oso_store_5`로 옮겨진 뒤라는 경고가 없다 | `oso_scripts.py:46-63`(옛 칸을 0으로 지움) | HANDOFF 5-16 설치본 줄에 경고 한 줄 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| OSX-D05 | 중 | `docs/oso/OSO_20_ORDERS_RECHECK.md:136,148` | "지휘관 상태 고정(… 해석기 시험만)", "모두 해석기 시험으로 확인했다"고 적었지만 저장소에는 `oso_ch_rank`·`oso_ch_state`를 켜는 시험이 없고, `oso_ch_mfree`도 프리셋 경로 한 군데뿐이다. 같은 문서 84줄은 "OMCS 훅은 표식 개수 검사 + 꺼짐 동작"이라고 해 문서 안에서도 서로 다르다 | `tools/` 전체 Grep: `oso_ch_rank`·`oso_ch_state`는 `oso_cheat.py`·`oso_layout.json`에만, `oso_ch_mfree`는 `test_omcs_preset.py:34,87,195` | 문서를 '켬 동작 시험 없음'으로 고치거나 시험을 더한다(OSX-T07·T08·T21) |
| OSX-D06 | 하 | `HANDOFF.md:514`, `docs/oso/OSO_23_PRESETS.md:126`, `HANDOFF.md:465` | `ps3`의 시험 기록이 다른 설치본과 달리 총 건수가 없고, 전체 40건의 로그가 `build\ps1\logs`(실패 2건이 그대로 남은 `summary.txt`)다. HANDOFF는 프리셋·치트·설정 파일·화면·DFES만 열거하고 OSO_23은 "OSO_19~22 시험"을 포함한다고 적어 범위가 다르다. `od8`도 총 건수(46)가 없다 | `build\ps1\logs\summary.txt`, `build\ps3`에 로그 폴더 없음 | 컨트롤러의 오늘 전체 실행 결과로 HANDOFF 5-16을 "50건(40 + 8 + 아이콘 + DFES)"처럼 고친다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| OSX-D07 | 하 | `tools/wbmerge/oso_sets.py:4`, `docs/oso/OSO_20_ORDERS_RECHECK.md:93` | 설정 파일이 담는 치트를 "7개"라고 적었다. OSO_23 뒤로 8개(`oso_ch_preset`). OSO_20 5절 치트 표에도 `프리셋 제한 없음`이 없다(OSO_23 8절에만) | `oso_cheat.py:24,44-46` | 7 → 8, OSO_20 5절에 OSO_23 참조 한 줄 |
| OSX-D08 | 하 | `HANDOFF.md:410`, `docs/oso/OSO_19_ORDERS.md:12`, `docs/oso/OSO_16_NEXT.md:7,33` | 낡은 '지금' 표기: 5-10절 "지금은 `fa4`", OSO_19 "`build\od2`(현재 설치본)", OSO_16_NEXT "지금 설치본(`pk2`) … 다음 결정 번호는 A132". 지금 설치본은 `ps3`, 결정은 A139까지 썼다 | `HANDOFF.md:13`, `OSO_DECISIONS.md:127` | '당시'로 바꾸거나 `ps3`·A140으로 고친다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| OSX-D09 | 하 | `docs/oso/OSO_10_UI_UX.md:27` | 알림 구역 범위가 문서마다 다르다. 규칙 문서는 x 20~360, Antigravity 리뷰·변경표와 코드 주석은 x 0~380 | `docs/review/antigravity/review_pick.md:3`, `changes_gq_fix.md:7`, `oso_gmq.py:213`, `oso_orders.py:344`(20~360) | 한 값으로 통일(넓은 쪽 0~380 권장) |
| OSX-D10 | 하 | `docs/oso/OSO_18_EXPORT_IMPORT.md:107`(7절) | '들지 않는 것'에 OSO_19~23 상태가 없다. 귀족 신병 인원, 전투력 강화 단계, 개인 기사단 장비·성별, 치트, 순찰대 기록은 내보내지 않는데 개인 기사단 지부 등급만 간다(OSX-D02) | `oso_eximp.py:195`(건물)·창고·주둔군·자금 갈래만 씀 | 7절에 한 줄 |

## 7. 기사단 군사 지휘(OMCS)

| ID | 심각도 | 위치 | 내용 | 근거 | 조치 |
| --- | --- | --- | --- | --- | --- |
| OMCS-D01 | 중 | `docs/omcs/OMCS_16_MANIFEST.md`(전체, 생성 2026-12-01·커밋 acf1f77) | 목록이 지금 빌드와 다르다. 스크립트 193개(1030~1222) → 197개(1086~1282, `omcs_ch_budget`·`omcs_ps_plan`·`omcs_ps_fill`·`omcs_ps_set` 없음), 화면 번호 98~121 → 106~129, 문자열 1257개(4928~6184) → 1282개(5395~6676), 바뀐 원본 블록 193 → 199(`prsnt_oso_cheat`, `oso_ei_ext`, `oso_ps_ext`, `oso_set_ext_r`, `oso_set_ext_w` 없음). 소스 목록에 `omcs_preset.py`·`omcs_probe_kit.py`·`test_omcs_preset.py`가 없다. 변수 176·병종 65·부대 템플릿 1·메뉴 1은 맞다 | `build\ps3\16_oso`와 `17_omcs`의 레코드 수 비교, `omcs_patch.py`의 `SCRIPTS` 구성. `OMCS_06_NEXT.md:97`(K11)은 스크립트가 바뀌면 목록을 다시 만들라고 한다 | `omcs_manifest.py`로 `build\ps3` 기준 목록을 다시 만든다 |
| OMCS-D02 | 중 | `docs/omcs/OMCS_06_NEXT.md:12,21,24,30`, `docs/omcs/README.md:5`, `HANDOFF.md:360` | 설치본과 시험 입력을 옛 이름(`build\od2\module`, `build\fa4`, `build\fa4\base15`, `--compare build\od2\module`)으로 적었다. 지금 설치본은 `build\ps3\module`, 시험 입력은 `build\ps3\base15`~`base17` | 검수 공통 배경(컨트롤러가 오늘 바이트 일치 확인), `build\ps3` 폴더 구성 | 세 문서의 설치본·입력 경로를 `ps3`로 고치거나 "작성 당시" 표시를 붙인다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| OMCS-D03 | 중 | `tools/wbmerge/test_omcs.py:19`, `tools/wbmerge/test_omcs_core.py:13` ↔ `docs/omcs/OMCS_06_NEXT.md:57` | 문서는 "16단계를 다시 만들면 시험 파일의 기본 경로도 고친다"고 하는데 기본 경로가 아직 `build\fa4\base16`이다(스크립트 1037개, 지금 `base16`은 1086개). 인자 없이 돌리면 옛 16단계에 대고 시험한다. `runall.sh`는 폴더를 인자로 주므로 전체 시험에는 영향이 없다 | 두 파일의 `SRC` 줄, `build\fa4\base16`과 `build\ps3\base16`의 스크립트 수 | 기본 경로를 `build\ps3\base16`으로 바꾸거나 인자 없으면 멈추게 한다 |
| OMCS-D05 | 하 | `docs/omcs/OMCS_06_NEXT.md:85` | 슬롯 지도가 낡았다. 목표 화면 1430~1446 → 1430~1452(`omcs_ui_order.py:10-12`, 탭 8칸 추가), 기록 종류 "44까지" → 51, `trp_omcs_store_3`의 1035(`OD_OWN`, `omcs_order.py:17`) 없음. "확인 패널 번호 20~37"은 이제 OSO도 같은 `oso_confirm`에서 20~22(`oso_orders.py`), 30(`oso_preset.py`), 60~62(`oso_sets.py`)를 쓴다(화면마다 들어올 때 0으로 되돌려 실제 충돌은 없다) | 해당 소스의 상수 | 슬롯 지도를 고치고 확인 패널 번호가 화면별로 독립이라는 점을 적는다 |
| OMCS-D06 | 하 | `docs/omcs/OMCS_06_NEXT.md` 2·3절, `tools/wbmerge/runall.sh` | 파일 목록에 `omcs_preset.py`·`omcs_probe_kit.py`·`test_omcs_preset.py`가 없고, 전체 시험 40건에 `test_omcs_preset.py`가 들어 있지 않다(U6·U9 접점) | `runall.sh`의 작업 목록, `OMCS_06_NEXT.md:21` | 목록에 넣고 `runall.sh`에 프리셋 시험을 더할지 정한다 |
| OMCS-D07 | 하 | `docs/omcs/OMCS_DECISIONS.md:56-57`, `docs/omcs/OMCS_PLAN.md:26` | B1 "17단계가 마지막이어야 함"과 B2 "OSO 2000 + 174"는 18단계(DFES)와 OSO 변수 226개 이전 서술이다. PLAN:26은 `triggers`·`languages`를 바뀌는 txt로 적었지만 17단계에서 실제로 달라지는 것은 conversation, menus, mission_templates, party_templates, presentations, quick_strings, scripts, simple_triggers, troops, variables다 | `build\ps3\16_oso`와 `17_omcs` 파일 비교, `variables.txt` 배치 | 뒤 단계가 영주 구간을 쓰지 않아야 한다는 조건과 지금 배치(여유 174칸)를 주석으로 붙인다 |
| OMCS-D08 | 하 | `HANDOFF.md:3` ↔ `HANDOFF.md:500`, `docs/oso/OSO_22_PATROL_BASE_PICK.md:13,124` | 첫머리 요약이 "군사 명령 목표 고르기에도 소유 탭. 설치본 `build\pk2`, p23에서 게임 확인"으로 이어져 목표 고르기 화면까지 게임에서 본 것처럼 읽힌다. 뒤 절은 p23에 군대가 없어 이 화면을 게임에서 보지 못했다고 적는다 | 세 곳 비교 | 요약에 "목표 고르기 화면은 해석기만"을 덧붙인다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |

## 8. 중립 세력 국가화(DFES)

| ID | 심각도 | 위치 | 내용 | 근거 | 조치 |
| --- | --- | --- | --- | --- | --- |
| DFES-D01 | 중 | `HANDOFF.md:393`, `docs/dfes/DFES_05_RECHECK.md:5` | '지금 설치본은 fa4'라고 적혀 있다. 지금 설치본은 `build\ps3\module`이다 | `HANDOFF.md:13`, `build\ps3\18_dfes`와 `module`의 txt 7개·`module.ini` 동일 | 두 곳의 설치본 이름을 `ps3`로 고치거나 '1절 참조'로 바꾼다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| DFES-D02 | 중 | `docs/dfes/DFES_05_RECHECK.md:104` | 되돌리기 순서가 `backup\firearm_2026-12-02` → `ei_2026-12-02`까지만 있다. 그 뒤 설치가 더 쌓여(`backup\orders_2026-12-02`, `recheck_2026-12-03`, `gq_2026-12-03`, `ps_2026-12-03` 등) 적힌 순서로는 DFES 재검수 전으로 돌아갈 수 없다 | `backup\` 폴더 목록 | 8절을 '지금은 단독으로 되돌릴 수 없음, 전체 되돌리기는 HANDOFF 참조'로 바꾼다 |
| DFES-D03 | 하 | `docs/dfes/DFES_01_DESIGN.md:69` | '예비 칸(2709~2715)'이라고 적혀 있다. 실제로 쓴 변수 7개는 2708~2714이고 2715는 남은 `dfes_pad_v7`이다 | `build\ps3\18_dfes\variables.txt` 끝 | 번호를 고친다 |
| DFES-D04 | 중 | `HANDOFF.md:399`, `docs/dfes/DFES_05_RECHECK.md:78`, `docs/dfes/DFES_03_LOG.md:116` | '변이 793개 중 39개를 못 잡음'은 시험 보강(커밋 0abf988) 직전에 잰 값이고 그 뒤 화면 변경(커밋 af15a96)까지 다시 재지 않았다. 39개가 무엇인지 적은 문서가 없다(`DFES_03_LOG.md:116`은 옛 28개를 '하나씩 판정하지는 않음'). 유일한 기록은 git 제외 폴더 `build\dfes_review\mut\0~9.log`인데 `HANDOFF.md:402`가 그 폴더를 지울 후보로 적었다 | 로그 집계: `dfes_marshal` 6, `dfes_fall` 5, `dfes_keep` 5, `dfes_wars` 4, `dfes_found` 4, `dfes_census` 3, `dfes_hero_party` 3, `dfes_step` 2, `dfes_of_party`·`dfes_mend`·`dfes_villages`·`dfes_fate`·`dfes_dismiss`·`dfes_dead`·`dfes_appoint` 각 1. 유효성 가드와 다시 정해지는 대입이 많지만, 화면 조회(`wars`·`census`·`fate` 8개), 감옥 판정(`dfes_mend`), 72시간 칸 초기화(`dfes_keep`), `fac_player_knights` 관계(`dfes_fall`)처럼 '방어용 중복'이 아닌 것도 있다. `test_dfes.py:1648-1649`의 대상에서 `dfes_load`·`dfes_of_hero`·`dfes_tick`·`dfes_reset`과 화면 3개가 빠져 있고, 못 잡은 변이는 종료 코드에 반영되지 않는다(`test_dfes.py:1708`) | 전수를 한 번 다시 돌려 수를 갱신하고, 남은 것을 스크립트별로 한 줄씩 문서에 적은 뒤에 로그 폴더를 지운다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| DFES-D06 | 하 | `docs/dfes/DFES_03_LOG.md:14,27` | 바뀐 txt 11개(지금 12개, `meshes.txt` 포함), 스크립트 40개(지금 45개) | 2절 레코드 수. 문서 머리에 '2026-12-01까지의 기록' 주석은 있다 | 주석에 '지금 수는 DFES_05'를 덧붙인다 |
| DFES-D07 | 하 | `tools/wbmerge/test_dfes.py:13`, `HANDOFF.md` 5-9절 시험 행 | 시험의 기본 입력이 옛 17단계인 `build\rv11\module`이다. 문서에는 입력이 적혀 있지 않다. 지금 기준 입력은 `build\ps3\base17`이다 | `test_dfes.py:13` | 문서의 시험 줄에 입력 폴더를 적는다(기본값 변경은 사용자 판단) (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |
| DFES-D08 | 하 | `docs/review/antigravity/review_dfes_code.md`, `review_dfes_ui.md` | 본문 링크가 `file:///E:/.../build/dfes_review/...`(git 제외, 지울 후보)를 가리킨다 | 두 문서의 링크 | 폴더를 지우면 끊긴다는 주석을 문서 머리에 단다 |
| DFES-D09 | 하 | `docs/dfes/DFES_05_RECHECK.md:49-58` | Antigravity 지적 가운데 판정이 적히지 않은 것이 있다: 코드 15(b), 18(죽은 연산), ?3, ?4, ?6, ?7, ?8, ?9, ?10, 화면 P3(울프보드 한글 이름) | 이번에 본 결과: ?3·?7·?9는 아님(맨 바깥 조건 없음, 업적 가드는 자기 try 안), ?8은 맞음(DFES-C03), P3은 `languages/ko/troops.csv:615`의 이름이 그대로라 DFES 화면과 건국 알림에 보인다(번역 자료 쪽 일). ?4·?6·?10은 판정하지 못했다(5절) | '고치지 않은 지적' 표에 줄을 더한다 |
| DFES-D10 | 하 | `HANDOFF.md:484`, `docs/dfes/DFES_05_RECHECK.md:60-71,94-100` | DFES 화면의 목록 바탕을 `list_well`로 바꾼 일(`dfes_ui.py:243,247`, 커밋 af15a96)과 '못 본 것: DFES 화면의 목록 바탕'이 OSO_21 쪽 절에만 있고 DFES 문서에는 없다 | 두 문서 | `DFES_05` 4절과 7절에 한 줄씩 더한다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |

## 9. 빌드 체인, 공통 도구, 문서 전반

| ID | 심각도 | 위치 | 내용 | 근거 | 조치 |
| --- | --- | --- | --- | --- | --- |
| DOC-D13 | 중 | `tools/wbmerge/README.md:32`, `:33`, `:38`, `:59`, `:86` | chain 설명이 "9~17단계 … base15·base16"(18단계·base17 빠짐), "아이콘 64개", `oso_patch.py` 행이 "P1~P20, 변수 174개, 기본 입력 `build\ptw42_base_txt`", 시험 결과 기준이 2026-11-20이다. '제3자 파일' 절 아래에 이력 항목이 잘못 붙었고 보완 이력의 날짜 순서가 섞였다. `oso_cheat`·`oso_sets`·`oso_gmq`·`oso_pick`·`oso_preset`·`omcs_preset`·`oso_meshes`·`dfes_*`·`latefix`와 새 시험 파일의 행이 없다 | `tools/wbmerge/chain.py:16-17`·`:62-63`, `tools/wbmerge/ui_icons.py:20-21`·`:96-99`, `tools/wbmerge/oso_layout.json` | 파일 표를 현재 파일 목록으로 다시 만들고 낡은 수치를 뺀다 |
| DOC-D14 | 중 | `docs/oso/README.md:5`, `:14`, `:55` | 머리말이 OSO_22(`pk2`)까지이고 2절 표에 `OSO_23_PRESETS.md` 행이 없다(파일은 있음). 결정 범위 "A1~A99", 시험 기본 입력 `fa4/base15`, 3절에 `oso_orders`·`oso_cheat`·`oso_sets`·`oso_gmq`·`oso_pick`·`oso_preset`·`oso_eximp`·`oso_meshes`가 없다 | `docs/oso/OSO_23_PRESETS.md` 존재, `OSO_DECISIONS.md`는 A139까지 | 목차에 OSO_23과 새 생성기를 넣고 범위를 고친다 |
| DOC-D15 | 하 | `docs/oso/OSO_16_NEXT.md:7`, `:14`, `docs/omcs/README.md:5`, `docs/omcs/OMCS_06_NEXT.md:12` | 설치본을 `pk2`·`omcs_p25c`·`fa4`·`od2`로 적었다 | 현재 설치본은 `build\ps3\module`(`HANDOFF.md:13`) | "작성 당시 설치본"으로 표시하거나 `HANDOFF.md` 1장을 가리킨다 |
| DOC-D16 | 하 | `docs/review/README.md:27`, `:123-128` | "8b~18단계와 시험 입력(base15·base16)"에 base17이 없고, 후속 작업 목록에 OSO_19·OSO_23이 없다 | `tools/wbmerge/chain.py:62-63` | base17과 빠진 후속 작업을 넣는다 |
| DOC-D17 | 하 | `docs/dfes/README.md` | `## 출처` 절이 없고 설치 상태 언급이 없다 | `CLAUDE.md` 5-2(꼬리말 `## 출처`). 목차 문서라 적용 여부는 판단 대상 | 목차 문서 예외를 `CLAUDE.md`에 적거나 출처 절을 넣는다 |
| DOC-D20 | 하 | `docs/backup-rollback.md`(백업 이름 규칙) ↔ `HANDOFF.md:40` | 규칙은 `<game-slug>_backup_YYYYMMDD_HHMM`, 실제는 `backup\<작업>_<YYYY-MM-DD>` | `backup\` 폴더 이름 전부가 뒤 형식 | 규칙 문서를 실제 형식에 맞추거나 게임 문서에 예외를 적는다 (`HANDOFF.md`·`CLAUDE.md`·`games/` 부분은 검수 세션 몫) |

## 10. 남김으로 판정한 코드 지적을 한계로 적기

코드 검수에서 고치지 않기로 한 것 가운데 사용자가 알아야 하는 한계다. 적을 문서의 "알려진 한계"(없으면 문서 끝 쪽에 그 이름의 절을 만든다)에 한두 문장으로 적는다. 근거는 단위별 `docs/final/<단위>/2_WORK.md`의 같은 ID다.

| ID | 적을 문서 | 적을 내용 |
| --- | --- | --- |
| PTW-C05 | `docs/pendor-tweaks-design.md` | 배율 설정은 정수 버림으로 계산해 작은 값에서는 배율이 덜 걸린다(예: 1의 150%는 1). 구조적 한계이고 고칠지는 사용자 결정 |
| PTW-C06 | `docs/pendor-tweaks-design.md` | 원본 스크립트가 차이값을 넘기는 경로는 훅 한 곳에서 가려낼 수 없다(PTW-D11과 함께) |
| PTW-C07 | `docs/pendor-tweaks-design.md` | 40000% 같은 극단값에서 엔진 정수 폭을 넘는지는 재지 않았다(미확인) |
| PTW-C10 | `docs/pendor-tweaks-design.md` | 음수 가감에서 포인트를 바로 다 썼을 때 작은 차이가 난다 |
| OSO-C03 | `docs/oso/OSO_10_UI_UX.md` 또는 수치 설정을 설명하는 OSO 문서 | 수치 설정은 값마다 범위로만 자른다. 값 사이의 제약(작은 쪽이 큰 쪽을 넘는 조합)은 화면이 막지 않는다 |
| DFES-C03 | `docs/dfes/`의 해당 설계 문서 | 국가화 때 전투 중이던 상단과 구간 밖 틀의 부대는 남는다 |
| DFES-C07 | `docs/dfes/`의 해당 설계 문서 | 국가가 된 뒤에도 적대인 세력의 부대는 순찰대가 친다(의도한 동작) |
| BLD-C02 | `tools/wbmerge/README.md`, `docs/pendor-tweaks-design.md` | `-NoOverlay`·`-NoTweaks` 빌드는 지원하지 않는다(PTW-D04, DOC-D02와 함께) |
| OMCS-C03 | `docs/omcs/`의 지휘관 이름 설명 | 한 기사단에서 지휘관이 56명을 넘거나 한 성별로 몰리면 같은 이름이 나올 수 있다 |
| QGP-C02 | `docs/qualis-stack-design.md` | 낱개와 꺼내 둔 몫이 섞였을 때 환불 계산에 작은 차이가 날 수 있다(보석은 사라지지 않고 주머니로 들어간다) |

## 11. 보고

`docs/final/11_fix/FIX_REPORT_2.md`에 한국어로 적는다.

- 항목마다: ID, 결과(`수정`·`NEEDS_CONTEXT`·`검수 세션 몫`·`고치지 않음(사유)`), 바꾼 파일과 줄, 수치를 다시 센 방법.
- 근거와 지금 코드·산출물이 달라 지적대로 고치지 않은 것과 그 까닭.
- 커밋 목록.

마지막 답은 30줄 이내로: 항목 수(수정·NEEDS_CONTEXT·검수 세션 몫·안 고침), 커밋 수, 검수 세션이 다시 볼 곳.

## 출처

- 지적과 근거: `docs/final/01_pctf`~`09_build_docs`의 `2_WORK.md` 3절, 판정은 같은 폴더의 `3_PROGRESS.md` 2-2절
- 문서 규칙: `CLAUDE.md` 5절
