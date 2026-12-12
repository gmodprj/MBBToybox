# 2차 최종 검수 시작 문서 (fin7 이후 변경 전부와 맞물린 곳)

Dec 11, 2026 · @claude

2026-12-04~05 최종 검수(`docs/final/`, 최종 빌드 `build\fin7`) 뒤에 더하거나 바꾼 작업 전부를 다시 검수하기 위한 시작 기록이다. 확인한 문서, 시작 기준, 이후 작업 정리, 지난 검수 뒤 재수정이 생긴 원인, 사용자 결정을 담는다. 기준점은 Warband 1.174 + WSE2 x64 + PoP 3.9.5 Complete, 시작 설치본 `build\er2`, 기준일 2026-12-11. 계획은 `01_PLAN.md`, 진행은 `02_PROGRESS.md`, 종료는 `03_COMPLETE.md`다.

## 1. 사용자 지시와 대응

| # | 지시 | 대응 | 문서 |
| --- | --- | --- | --- |
| 1 | 인계·작업·트러블슈팅 문서 확인 | `HANDOFF.md` 전문, `docs/task-workflow.md`, `docs/TROUBLESHOOTING.md`, `docs/final/README.md`·`COMPLETION.md`·`11_fix/4_RESULT.md`·`10_design/RULES.md`, 작업 방식 메모 확인 | 이 문서 3절 |
| 2 | 지난 최종 검수 이후 작업 내용 정리 | 날짜·설치본·모드별 정리와 규모 측정 | 이 문서 4절·5절 |
| 3 | 이후 작업의 전체 검수 진행 계획 검토 | 범위 원장, 검수 단위 10개, 관문 G0~G7b | `01_PLAN.md` 2절·5절·10절 |
| 4 | 검수 뒤 재수정이 없도록 코드·기능·UI·UX 검토 계획 구성 | 재수정 원인 분석과 원인별 장치, 네 갈래 검토 계획 | 이 문서 6절, `01_PLAN.md` 3~6절 |
| 5 | UI·UX는 코덱스·안티그라비티와 교차 검토 | 같은 캡처·규칙을 두 도구에 따로 주고 이 세션이 판정 | `01_PLAN.md` 6절·7절 |
| 6 | 시작·진행·종료 문서를 먼저 쓰고 교차 검토·개선한 뒤 작업 | 문서 다섯 개를 먼저 쓰고 두 도구의 검토를 반영(관문 G0). 채운 종료 문서는 G7a에서 한 번 더 | `02_PROGRESS.md` 3절, `cross/` |
| 7 | 실제 수정은 별도 세션(Opus 5.5 High), 결과를 받아 교차 검증 뒤 마무리 | 수정 지시서(두 도구가 미리 검토) → 별도 세션 → 통합 커밋 빌드로 재확인 → 두 도구 교차 검증 | `01_PLAN.md` 8절 |
| 8 | 그 밖의 질문은 묻고 답을 받은 뒤 진행 | 시작 질문 4건(7절). 검수 중 결정이 필요한 것은 관문 G3에서 모아 묻고, 그 뒤에도 결정이 필요해지면 멈추고 묻는다 | 이 문서 7절 |

## 2. 기준점과 시작 기준 (2026-12-11 측정)

| 항목 | 결과 |
| --- | --- |
| 기준점 | Warband 1.174 (Steam) + WSE2 x64 + PoP 3.9.5 (Workshop 875202420) 통합 모듈 `Prophesy of Pendor Complete`, 기준일 2026-12-11 |
| git | `develop` 깨끗함(`e950082`), 원격 `origin/develop`과 같음, 열린 PR 없음. 이 작업 브랜치 `docs/final2-review` |
| 설치본 | `pwsh -File tools\install_plan.ps1 -Build "<저장소 절대 경로>\build\er2"` 결과 바뀔 파일 0개, 새 파일 0개(설치 스크립트 대상 파일이 `build\er2\module`과 같음. `module.ini`·`Resource\`는 이 스크립트가 보지 않는다) |
| 게임 | 실행 중 아님 |
| 전체 시험 | 마지막 기록은 `build\er2_log\summary.txt`(2026-12-11, 60건 통과). 이번 검수에서 관문 G1a 시작 때 한 번 다시 돌려 기준으로 삼는다 |
| 인접 저장소 | `E:\Toybox's\MB2B Toybox`: HEAD `d41941a`(브랜치 `feat/m4e-hq-screen`), 로컬 브랜치 `develop` `d41941a`·`feat/m4e-hq-screen` `d41941a`·`main` `a0dda55`·`spike/m1` `2dd19c1`, 작업 트리에 커밋하지 않은 변경 13줄(다른 세션의 작업으로 보임). 수정 세션 직전·직후에 다시 재서 그 사이의 변화만 본다 |
| 세이브 | `sg00.sav`(2026-12-11 08:35)·`sg02.sav`(사용자 것), `sg04.sav`(`p23`), `last_savegame_backup.sav`. 문서 폴더는 OneDrive 아래라 `[Environment]::GetFolderPath('MyDocuments')`로 찾는다 |
| 교차 검토 도구 | `codex-cli` 0.154.0(설정 모델 `gpt-5.6-sol`, 추론 `xhigh`), `agy` 1.5.24(`gemini-4-neon-xhigh`, Gemini 주간 한도 100% 남음) |

## 3. 확인한 문서와 거기서 가져온 것

| 문서 | 가져온 것 |
| --- | --- |
| `HANDOFF.md`(1~9절 전문) | 설치본 이력(`fin12` → `er2`), 빌드·설치·시험 절차, 세이브·백업 규칙, 결정 기록, 남은 일과 게임 미확인 목록(7절), 주의(8절) |
| `docs/task-workflow.md`, `CLAUDE.md` | 작업 유형은 **문제 해결**(자체 모드의 결함을 찾아 고치는 검수, 유형 D): 0·1·3·4·5·6·7·8단계. 생략: 2단계(외부 후보 조사) - 새 모드·외부 파일을 들이지 않고 원인 조사는 저장소의 설계·결정 문서와 코드 대조로 한다 |
| `docs/TROUBLESHOOTING.md` | 12절 검수·위임 절차의 실패 9가지, 풀리지 않은 것 18행, 재발 방지 장치 10행 |
| `docs/final/README.md`, `COMPLETION.md` | 지난 검수의 단위·절차·통과 조건, 확인하지 못한 것(8절), 진행에서 틀렸던 것(11절) |
| `docs/final/11_fix/4_RESULT.md` | 되돌림 12건의 원인(지시서 오류 여섯 갈래) |
| `docs/FEATURES.md`, `games/mount-blade-warband.md` | 시작 때는 목차와 15~18절의 자리만 확인했다. 전문 대조는 관문 G1a의 범위 원장 작성에서 한다 |
| `docs/final/10_design/RULES.md`, `HANDOFF.md` 6절 | 화면 규칙 11개와 2026-12-05 화면 결정 |
| 작업 방식 메모 | 게임 확인은 직접, 마지막에 한 번, 시각 품질까지, 완료 보고는 확인 뒤, 검수 지적은 남기지 말고 수정, 결정은 먼저 묻기, 안티그라비티 실행 조건 |

## 4. 최종 검수 이후 작업 정리

최종 검수 병합(`d04a656`, 2026-12-05) 뒤 `develop`까지 커밋 104개(병합 커밋 빼고 65개), 설치는 약 50차례다(2026-12-05 뒤 날짜의 설치 백업 폴더 52개, 최종 검수의 `final_*` 3개 제외). 빌드 이름은 `HANDOFF.md` 1절, 게임 확인 기록은 7절이 근거다. 작업별 게임 확인·미확인 상태는 이 표에 적지 않고 범위 원장(`work/LEDGER.md`)의 줄로 옮긴다.

| 날짜 | 빌드(설치하지 않은 중간 판 포함) | 작업 | 빌드 단계 | 근거 문서 |
| --- | --- | --- | --- | --- |
| 12-05 | `fin8`~`fin12` | PCTF 교환 창 승급 버튼 중복 수정, OSO 개인 기사단 이름 바꾸기와 옛 세이브의 세력 이름 맞춤(A142·A143), 장비 개선 상점의 사용 가능 판정 빼기(A141), 보급 마차 500 디나르 | 9·12·16 | `docs/final/11_fix/FIX_NOTE_9.md`, `docs/oso/OSO_19_ORDERS.md`, `OSO_DECISIONS.md` |
| 12-05 | `fin13`~`fin23` | 전장 지휘 기본(자유 카메라·클릭 명령·조작 설정 키·몸 숨기기·원본 명령 덮기), OMCS 관계 맞추기(B69), 전투 진입 문구, 치트 화면 여백(이상 `fin15`), 장비 개선 상점 범위와 갈래 나눔(A144·A145, `fin16`) | 19·17·10·16 | `docs/rtc/RTC_02_IMPLEMENTATION.md`, `OMCS_DECISIONS.md` |
| 12-06 | `fin24`~`fin26` | 개인 기사단 강화(OSO_24, A146~A149), 전장 지휘 대역 전용 병종, 사상자·처치 집계 고침 | 16·19 | `docs/oso/OSO_24_CK_STATS.md`, `RTC_02` 5-1절 |
| 12-06 | `fin27` | 전장 지휘 보강 1~4위(가운데 클릭 고르기, 화면 표식, 일제 사격, 카메라 속도·끌기) | 19 | `docs/rtc/README.md` 2-2절 |
| 12-06 | `fin28`~`fin30` | 전장 지휘 배치 단계(Immersive 전투 계획 연결), 배치 거리 설정 | 19 | `RTC_02` 3-5절 |
| 12-06 | `fin31`~`fin32` | 외교(조약·참전·강화 조건·선물·전령), DFES 세력 규칙, 새 영웅 20, 예비 영주 120 | 20 | `docs/dpl/README.md`, `DPL_02_LOG.md` |
| 12-07 | `fin33`~`fin34` | 전장 지휘 배치 방향·대형 버튼·작은 지도·숨긴 몸을 대역 아래로 옮김(지도 구석의 몸 점과 적이 몰려가던 것), Pendor Tweaks 배율 3개(전투·전투 외 경험치, 식량), 야영 행동 메뉴 정리 | 19·11·21 | `RTC_02` 3-6절, `docs/pendor-tweaks-design.md` 20절 |
| 12-07 | `fin35`·`fin36` | 외교 알림 창 고침, 나라가 될 수 있는 세력 19개의 색 | 20 | `DPL_02_LOG.md` 7절 |
| 12-07 | `fin37`~`fin38` | 전장 지휘 줄 붙잡기, 대역을 장비대로 대형에 넣기 | 19 | `RTC_02` 3-7절 |
| 12-08 | `fin39`~`fin42` | PCTF 불사조 군단 12트리 장비 부합 규칙·총사대 확장, 레벨 적용이 목표 62에 닿게 | 9(+트리 도구) | `docs/pctf-phoenix12-tree-plan.md` |
| 12-08 | `sai1`~`sai4` | 병사 AI 8기능과 설정 화면 | 22 | `docs/sai/SAI_04`~`SAI_06` |
| 12-08 | `sai5` | 배치 중 PoP 적 AI 전술 트리거 멈춤 | 19 | `RTC_02` 3-8절 |
| 12-09 | `nfr1`~`nfr5` | 중립 국가 지위와 모집(화면 4, 메뉴 1, 대화), 최종 검토 지적 12건, 치트를 설정 칸으로 | 23 | `docs/nfr/NFR_03_COMPLETE.md` |
| 12-10 | `cke1`·`ol1` | 치트 장비 고르기를 요새 밖에서도, PCTF 기사단 군단 18개와 공용 파일 자리 30개 | 16·9(+트리 도구) | `OSO_24` 5절, `docs/pctf-order-legions-plan.md` |
| 12-10 | `nb1` | 요새 승급소·모집소 귀족을 기사단별 한 병종으로(A150) | 16 | `OSO_DECISIONS.md` |
| 12-11 | `er1`·`er2` | 창고 0등급 가져오기 결함 수정, `가져오기 횟수 제한 없음` 설정(A151) | 16 | `docs/oso/OSO_18_EXPORT_IMPORT.md` 10절 |

문서 작업: `docs/TROUBLESHOOTING.md` 새로 씀, `docs/FEATURES.md`에 15~18절(RTC·DPL·SAI·NFR), 새 모드 문서 폴더 `docs/rtc`·`docs/dpl`·`docs/sai`·`docs/nfr`, `games/mount-blade-warband.md` 갱신, GitHub 공개(2026-12-06)에 맞춘 README.

## 5. 규모 (최종 검수 빌드 `fin7` → 시작 설치본 `er2`)

| 항목 | `fin7` | `er2` | 차이 |
| --- | --- | --- | --- |
| 병종 | 3,242 | 3,385 | +143 |
| 아이템 | 2,835 | 2,835 | 0 |
| 전역 변수 | 2,716 | 3,215 | +499(단계별 채움 칸 포함) |
| 빠른 문자열 | 6,826 | 7,459 | +633 |
| 스크립트 | 1,328 | 1,420 | +92(`rtc` 29, `dpl` 26, `nfr` 18, `oso` 9, `sai` 9, `cf` 1) |
| 화면 | 133 | 145 | +12 |
| 메뉴 | 398 | 402 | +4 |
| 부대 틀 | 214 | 312 | +98 |
| 시험 | 54건 | 60건 | +6(`test_rtc`·`test_dpl`·`test_camp_menu`·`test_sai`·`test_nfr`·`test_oso_ckstat`) |

- 새 화면 12개: `prsnt_oso_ckstat`, `prsnt_rtc_cam`, `prsnt_rtc_settings`, `prsnt_dpl`, `prsnt_dpl_terms`, `prsnt_dpl_lords`, `prsnt_dpl_rules`, `prsnt_sai_settings`, `prsnt_nfr`, `prsnt_nfr_recruit`, `prsnt_nfr_settings`, `prsnt_nfr_cheat`.
- 새 메뉴 4개: `menu_dpl_offer`, `menu_camp_names`, `menu_camp_mods`, `menu_nfr_open`.
- 바뀐 txt 13개(`conversation`·`dialog_states`·`factions`·`item_kinds1`·`menus`·`mission_templates`·`party_templates`·`presentations`·`quick_strings`·`scripts`·`simple_triggers`·`troops`·`variables`)와 새 파일 `module_controls_template.ini`. `languages\en`·`ko`에서는 csv 4종(`factions`·`game_menus`·`troops`·`ui`)이 두 언어 모두 바뀌었다(8개 파일).
- 도구 코드: 83개 파일, +93,479줄(이 가운데 약 8만 줄은 기사단 군단 json 18개). 새 생성기 `rtc_patch.py`(1,612줄), `dpl_*.py` 7개, `camp_menu.py`, `sai_patch.py`(732줄), `nfr_*.py` 4개, `oso_ckstat.py`. 기존 생성기에서 바뀐 것: `oso_orders.py`(+224), `oso_patch.py`, `oso_eximp.py`, `oso_cheat.py`, `oso_const.py`, `omcs_banner.py`, `ptw_tweaks.py`, `uis_patch.py`, `port_features.py`, `pctf_scripts.py`, `pctf_const.py`, `core_patch.py`, `tree_cfg.py`, `build_phoenix12.py`, `chain.py`, `runall.sh`, `build_complete.ps1`.
- 화면 블록 61개와 기존 스크립트 345개는 `fin7`과 글자가 다르다. 대부분은 레코드가 늘어 참조 번호가 밀린 차이로 보이나 아직 가려내지 않았다(추정). 실제로 뜻이 바뀐 것을 가려내는 것이 회귀 단위의 첫 일이다(`01_PLAN.md` 2절 X).

## 6. 지난 검수 뒤 재수정이 생긴 원인

지난 검수는 통과로 끝났지만 그 뒤에도 고치는 일이 이어졌다. 기록에서 원인을 다섯 갈래로 나눴다. 갈래마다의 장치는 `01_PLAN.md` 3절에 있다.

| 갈래 | 실제 사례 | 근거 |
| --- | --- | --- |
| A. 지시서 오류 | 되돌림 12건: 통과 조건이 고치기 전부터 참(DSN-34·11·31), 만족할 수 없는 수치(DSN-53나·60), 방법·상태를 담을 곳 누락(DSN-02·20·35), 미치는 곳 누락(DSN-40·41·01·32), 틀린 사실(PF-C10·QGP-C02·DSN-25 등), 게임에 나가는 글을 문서 지적에 넣음(PF-D09) | `docs/final/11_fix/4_RESULT.md` 4절 |
| B. 게임에서 봐야 드러나는 화면·엔진 결함 | 병사 AI 버튼이 `Pendor Tweaks` 버튼과 겹침, 설정 카드 제목이 첫 줄과 겹침, 외교 목록 글자 가림, 전장 지휘 힌트 줄 잘림, 가져오기 머리 문구 잘림, NFR 치트 지위 버튼 숫자 폭, PCTF 승급 경험치 칸의 5자리 잘림(아직 남음), 배치 중 궁병 사격·적 이동, 사다리 공성에서 거리 유지가 사다리를 막음 | `HANDOFF.md` 7절, `RTC_02` 4-1절, `SAI_06`, `DPL_02_LOG.md` 4절 |
| C. 시험 세이브로 볼 수 없는 상태에서 난 결함 | 새 게임 재건 직후 창고 0등급 가져오기(사용자 보고), 새벽 기사단 하사관 변환 원본(사용자 보고), 목표 레벨 62 멈춤(불러온 세이브의 경험치 0), DFES 출현 간격 0일 때 새 영웅이 안 나옴 | `HANDOFF.md` 7절, `OSO_18` 10절 |
| D. 수정·병합이 만든 결함 | `sai1`·`sai3`가 PCTF 레벨 적용 수정을 지움(합치기 전 코드로 빌드), 값 0 아이템 제외가 보급 마차를 없앰(회귀), 번역 키를 뺀 영향으로 세력 이름이 `New Order!` | `SAI_06` 4절, `HANDOFF.md` 7절 |
| E. 확인하지 못한 채 닫은 항목 | 모드마다 `게임 미확인` 목록이 남아 있다(외교 6가지, 병사 AI 병사별 동작, NFR 7가지, 전장 지휘 공성·마을·은신처 등). 지금까지는 '해석기 시험만'으로 닫았다 | `HANDOFF.md` 7절, `docs/TROUBLESHOOTING.md` 풀리지 않은 것 |

요약하면, 지난 검수는 **코드와 화면의 정적 검토는 촘촘했지만 상태의 폭(세이브 하나)과 수정 지시의 정확도가 약했다.** 이번 계획은 이 둘을 먼저 메운다.

## 7. 사용자 결정 (2026-12-11, 시작 질문)

| # | 질문 | 결정 |
| --- | --- | --- |
| 1 | 검수 범위 | **이후 작업 + 맞물린 곳 회귀.** 이후에 더하거나 바꾼 코드·화면 전부와, 그것이 건드린 기존 스크립트·메뉴·화면의 회귀까지. 지난 검수에서 통과한 화면은 바뀐 것만 다시 본다 |
| 2 | 시험 세이브 | **시험 세이브 칸 추가 허락.** 빈 칸에 시험 세이브를 게임 안에서 저장해 쓴다. `sg00`~`sg02`와 `p23` 원본은 건드리지 않고, 끝나면 지울지 다시 묻는다 |
| 3 | 마무리 범위 | **설치 + `develop` 병합까지.** 교차 검증을 통과한 수정본을 백업 뒤 설치해 게임에서 확인하고 작업 브랜치를 `develop`에 PR로 병합한다. `main` 릴리스는 끝난 뒤 따로 묻는다 |
| 4 | 교차 검토 사양 | **둘 다 최고 사양.** 코덱스는 설정된 최고 모델·추론 단계, 안티그라비티는 `gemini-4-neon-xhigh` |

## 8. 가정

- 범위 밖: 1~8단계(병합·오버레이·한글화), 지난 검수에서 통과하고 그 뒤 바뀌지 않은 화면·코드, 배너로드 저장소, 새 기능 추가. 검수 중 새 기능 제안이 나오면 지적이 아니라 `03_COMPLETE.md`의 '다음 제안'으로만 적는다.
- `HANDOFF.md` 7절의 '사용자 결정이 필요한 것' 가운데 이번 범위와 겹치는 것은 검수 대상에 넣는다: 전장 지휘 배치에서 본 고치지 않은 것 넷, 병사 AI·외교의 게임 확인 남은 것, OSO 가져오기와 개인 기사단 지부(OSX-D02, 가져오기를 이후에 고쳤으므로 OSO2에서 보고 G3에 올림), `osoconfig.json` 사용자 값 보존(이후에 설정 키가 늘었으므로 OSO2). 겹치지 않는 것(PCTF 미지원 기능 검토안, 전장 지휘 다음 범위, 정리 후보 삭제)은 수정 범위에 넣지 않고 `03_COMPLETE.md` 12절의 다음 제안으로만 적는다.
- 지난 검수에서 통과한 화면이라도 이후 작업에서 결함이 드러난 것은 범위에 넣는다(PCTF 승급 경험치 숫자 칸의 5자리 잘림).
- 싱글 플레이 전용이다. 치트 화면은 싱글 플레이 시험·편의 기능으로만 다룬다(`CLAUDE.md` 3-1).
- 교차 검토 도구에는 저장소의 문서·생성기 코드·게임 캡처만 준다. 모드 제작자의 파일(모듈 txt·번역·텍스처)과 세이브, 개인 정보는 주지 않는다(저장소가 공개인 것과 같은 기준, `CLAUDE.md` 3-2·9장).

## 출처

- 인계·절차: `HANDOFF.md`, `CLAUDE.md`, `docs/task-workflow.md`, `docs/TROUBLESHOOTING.md`
- 지난 검수: `docs/final/README.md`, `docs/final/COMPLETION.md`, `docs/final/11_fix/4_RESULT.md`, `docs/final/10_design/RULES.md`
- 이후 작업 기록: `docs/rtc/`, `docs/dpl/`, `docs/sai/`, `docs/nfr/`, `docs/oso/OSO_24_CK_STATS.md`, `docs/oso/OSO_18_EXPORT_IMPORT.md`, `docs/oso/OSO_DECISIONS.md`, `docs/pctf-phoenix12-tree-plan.md`, `docs/pctf-order-legions-plan.md`, `docs/pendor-tweaks-design.md`
- 측정: `git log d04a656..develop`, `git diff --numstat d04a656..develop -- tools`, `build\fin7\module`과 `build\er2\module`의 레코드 수·블록 비교(2026-12-11, git 제외 폴더), `tools\install_plan.ps1`, `build\er2_log\summary.txt`
- 기준 버전: [Prophesy of Pendor 3.9.5 (Steam Workshop 875202420)](https://steamcommunity.com/sharedfiles/filedetails/?id=875202420), [WSE2](https://wse2.org/)
