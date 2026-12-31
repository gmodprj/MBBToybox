# HANDOFF — MBB Toybox 인계 문서

마지막 갱신: 2026-12-31 · @claude, Codex

**2026-12-31 현재 설치본 · Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + P6/32 운영판 + 국가·외교·모집·이관 및 이전 화면 보완**

- [계획](<docs/campaign/Warband 국가와 이관 계획 정리 (외교·모집·전투).md>) · [시작](<docs/campaign/Warband 국가와 이관 시작 정리 (외교·모집·전투).md>) · [진행](<docs/campaign/Warband 국가와 이관 진행 정리 (외교·모집·전투).md>) · [종료](<docs/campaign/Warband 국가와 이관 종료 정리 (외교·모집·전투).md>) · [전체 화면 대조](docs/campaign/screens.csv) · [재현](tools/wbmerge/README.md)
- 현재 기준은 `backup/campaign_2026-12-31/contrast.json` 7,325개다. [설치](tools/wbmerge/campaign_release.py) 전 통합 15개 시험군과 WSE2 격리 조작을 확인했다. 복구할 때 게임을 종료하고 같은 백업의 module에서 scripts.txt, presentations.txt, menus.txt, quick_strings.txt 네 파일만 복원한 뒤 module.json과 대조한다. 이후의 세이브·공용 파일은 보존한다.
- 이전 고도화 51개 화면을 재검수했다. 이번 변경 18개는 전부 기존 화면이다. 모두 격리 게임에서 열고 명령 시험과 구분해 기록했다. 공방의 경유지와 쪽 보존, Pendor 설정과 기준 비교, 상점 확인창, 요새 동명 취소, 중립국 이름 선택을 먼저 확인한다. 단순 확인과 선택은 현재 화면에서 처리한다. 실게임과 명령 시험은 구분한다. 격리 새 게임에서 61일이 경과했고 자연 건국은 0개였다. 강제 건국 19개와 고정 조건 60일 모사는 별개다.

**2026-12-29 당시 설치본 · Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + 천현열전 P6/32 및 외교 보정 + 중립 지도기 19종 + 장비 문장과 승급 경로 + 공방 보호와 OMCS 교환 + 물자·성채·군대 정산**

- [계획](<docs/supply/Warband 운영 계획 정리 (물자·성채·군대).md>) · [시작](<docs/supply/Warband 운영 시작 정리 (물자·성채·군대).md>) · [진행](<docs/supply/Warband 운영 진행 정리 (물자·성채·군대).md>) · [종료](<docs/supply/Warband 운영 종료 정리 (물자·성채·군대).md>) · [재현](tools/wbmerge/README.md) · [설정과 주급](docs/supply/ptw.md) · [상점과 보석](docs/supply/shop.md) · [군대](docs/supply/army.md)
- 당시 기준은 `backup/supply_2026-12-29/after.json` 7,325개다. 직전 공방판 위에 [운영 조립](tools/wbmerge/supply_release.py)을 적용했다. scripts.txt, presentations.txt, quick_strings.txt만 변경했다. 복구는 게임을 끄고 같은 백업의 module에서 이 세 파일만 되돌린 뒤 module.json으로 대조한다. 이후 저장·사용자 공용 파일을 과거 사본으로 덮지 않는다.
- 격리 WSE2의 O06 재시작과 F09 명령·목표를 확인했다. 실사용 p23에서 구매 취소·보석·계산 예시와 기능 선택을 확인하고 저장 없이 종료했다. 설치 명세와 보호 파일 101개가 동일하다. 새 OSO 이관 파일은 3,124개 한도의 구판에서 읽을 수 없다. Supply_QA는 회수한 시험 모듈이다. 이어서 [고도화 순서 3절](<docs/advance/Warband 모드별 고도화 계획 정리 (PCTF·천현열전).md>)을 진행했다.

**2026-12-29 직전 설치본 · Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + 천현열전 P6/32 및 외교 보정 + 중립 지도기 19종 + 장비 문장과 승급 경로 + 공방 보호와 OMCS 교환**

- [계획](<docs/complete_checks/Warband 후속 검증 계획 정리 (빌드·공방).md>) · [시작](<docs/complete_checks/Warband 후속 검증 시작 정리 (빌드·공방).md>) · [진행](<docs/complete_checks/Warband 후속 검증 진행 정리 (빌드·공방).md>) · [종료](<docs/complete_checks/Warband 후속 검증 종료 정리 (빌드·공방).md>) · [재현](tools/wbmerge/README.md) · [파일 검사](docs/complete_checks/guard.md) · [화면](docs/complete_checks/guard_ui.md) · [교환](docs/complete_checks/transfer.md)
- 당시 기준은 `backup/complete_checks_2026-12-29/after.json` 7,325개다. 직전판에서 scripts.txt, presentations.txt, quick_strings.txt 3개만 바뀌었다. 자동 읽기 실패 시 원본을 보호한다. 기존 두 번째 공용 파일의 미연결 3개는 원본을 유지하고 별도 복구 사본만 작성했다. 사용자가 만든 공용 파일을 과거 자료로 덮지 않는다.
- [일관성 검사](tools/wbmerge/complete_lineage.py) 출력은 위 3개 교체 **직전판**이다. 재현 후 [공방 조립](tools/wbmerge/pctf_checks_release.py)을 이어서 적용한다. 설치기 재실행과 격리 시험용 PCTF_Checks 복사를 금한다.

**2026-12-28 설치 이력 · Warband 1.174 · WSE2 1.1.5.9 x64 · Complete v19 ui8 + 천현열전 P6/32 및 외교 보정 + 중립 지도기 19종 + 장비 문장과 승급 경로**

- [계획](<docs/order_ux/Warband 기사단 장비와 화면 계획 정리 (문장·승급).md>) · [시작](<docs/order_ux/Warband 기사단 장비와 화면 시작 정리 (문장·승급).md>) · [진행](<docs/order_ux/Warband 기사단 장비와 화면 진행 정리 (문장·승급).md>) · [종료](<docs/order_ux/Warband 기사단 장비와 화면 종료 정리 (문장·승급).md>) · [장비 검사](docs/order_ux/verification.md) · [PCTF 경로](docs/order_ux/PCTF.md) · [자체 화면 88개](docs/order_ux/screens.csv)
- 기사단 선택에 따라 본인·본대의 문장 방패 48개와 몸통 17개가 다음 착용·전투부터 바뀐다. 공방 네 화면에서 승급 경로를 연다. 34개 화면의 확인 버튼 55개에 행동을 명시했다. 격리에서 대표 장비·복귀와 분기형 트리, 실사용 p23에서 불사조 보병대 7단계를 확인했다. 실사용 저장은 건드리지 않았다.
- [조립·검사](tools/wbmerge/order_ux_release.py)는 아래 중립기판을 입력으로 6개를 교체하고 BRF 하나를 추가한다. 당시 기준은 `backup/order_ux_2026-12-28/after.json` 7,325개다. 무저장 종료 후 재생성과 전체 지문, 보호 파일 101개가 일치했다. 구판이나 격리 시험 모듈로 덮지 않는다.

**같은 날 직전판 · 천현열전 중립 지도기**

- [계획](<docs/advance/Warband 작업 계획 정리 (문장·중립기·고도화).md>) · [시작](<docs/advance/Warband 작업 시작 정리 (문장·중립기·고도화).md>) · [시안과 진행](<docs/advance/Warband 작업 진행 정리 (문장·중립기·고도화).md>) · [종료·복구](<docs/advance/Warband 작업 종료 정리 (문장·중립기·고도화).md>)
- [기사단 장비 문장 65개 계획](<docs/advance/Warband 기사단 문장 적용 계획 정리 (방패·갑옷).md>) · [전체 32개 고도화 과제](<docs/advance/Warband 모드별 고도화 계획 정리 (PCTF·천현열전).md>). [검토 대장](docs/advance/reading.csv) 497건 완독 후 계획을 확정했다. 중립기 설치 당시 계획한 장비와 공방 개선은 위 회차에서 적용했다.
- [생성기](tools/wbmerge/tianxuan/neutral_flags.py)가 직전 설치에 3개 교체와 20개 추가를 적용한다. 직전 기준은 `backup/tx_flags_2026-12-28/after.json` 7,324개다. 이전 7,304개와 보호 파일 101개는 같은 백업의 module과 profile이다. 기존 설치나 일반 체인으로 덮지 않는다. 시험용 TX_Flags를 설치하지 않는다.
- 격리 WSE2에서 순찰 49/49, 지휘관 57/57, 기 재배정 49/49, 형천 부대의 보라색 기를 확인했다. 지난 1.1.5.8 버전과 보호 파일 103개는 12월 23일 시점의 이력이다.
- 실사용 p23(29일째) 지도 진입과 무저장 종료를 확인했다. 종료 뒤 모듈 7,324개와 보호 파일 101개의 지문 차이는 0개다.

**2026-12-23 직전 설치본 · Complete v19 ui8 + 천현열전 P6 기반 32세력**　[국가화 A](<docs/tianxuan/Warband 천현열전 19세력 국가화 테스트 정리 (건국·관리).md>) · [지위와 모집 NFR-A](<docs/tianxuan/Warband 천현열전 19세력 지위와 모집 테스트 정리 (병영·보충).md>) · [생성기](tools/wbmerge/tianxuan/nation32_build.py)

- **설치**　Warband 1.174 · WSE2 1.1.5.8 x64 · PoP 3.9.5. 정식 Complete에 후보 10개 표를 적용했다. 첫 실행에서 주 건국 직후 외교 영주가 0명으로 표시돼 상세 집계와 전령 두 순회를 고쳤다. presentations.txt만 다시 교체했다.
- **실게임**　시험 저장 p23으로 두 차례 무저장 종료했다. 국가화는 저장에서 꺼져 있어 검증 중에만 켰다. 13·13·6 탭, 주 즉시 건국과 무료 2명 모집, 일반 한도 보존, 수정 후 희발과 영주 7명을 확인했다. 최종 파일 7,304개와 보호 파일 103개 일치. 스크립트 오류 0건.
- **복구**　`backup/tianxuan_32_install_2026-12-23/`에 설치 명세·근거 화면·로그를 보관했다. 게임 종료 후 `after.json`과 현 상태를 비교하고, P6 복구에는 해당 폴더의 `module` 10개만 되돌려 `before.json`과 대조한다. 저장을 덮어쓰지 않는다.
- **이전 격리 시험**　별도 후보는 `build/tianxuan/01/nation32/candidate`, 계측본은 같은 회차의 `runtime/Modules/TX32_Test`다. 기준 백업은 `backup/tianxuan_dfes32_01`이다. 일곱 번째 실행에서 원정 취소·강제 건국·일반 결제 각 19곳, 6왕조 첫 증원, 지위 경계 114건·한도 76건을 확인했다. Defender 1123으로 격리 저장과 장기 캠페인 확인은 남았다. 계측 시작 메뉴는 설치 대상에서 제외한다.

| 구분 | 작업 계획 | 진행 | 테스트 | 승인 시안 |
| --- | --- | --- | --- | --- |
| 3.0 국가화 | [작업 계획](<docs/tianxuan/Warband 천현열전 19세력 국가화 작업 계획 정리 (건국·관리).md>) | [진행](<docs/tianxuan/Warband 천현열전 19세력 국가화 진행 정리 (건국·관리).md>) | [테스트](<docs/tianxuan/Warband 천현열전 19세력 국가화 테스트 정리 (건국·관리).md>) | [A](docs/tianxuan/dfes32-A.html) |
| 3.1 지위·모집 | [작업 계획](<docs/tianxuan/Warband 천현열전 19세력 지위와 모집 작업 계획 정리 (병영·보충).md>) | [진행](<docs/tianxuan/Warband 천현열전 19세력 지위와 모집 진행 정리 (병영·보충).md>) | [테스트](<docs/tianxuan/Warband 천현열전 19세력 지위와 모집 테스트 정리 (병영·보충).md>) | [NFR-A](docs/tianxuan/nfr32-A.html) |

- **2026-12-25 재검사**　실사용 모듈 7,304개와 보호 파일 103개가 12월 23일 최종 명세와 일치했다. 후보의 명령 블록 19,818개와 실사용 외교 집계 1곳·전령 순회 2곳을 다시 검사했다. [설치와 복구](<docs/tianxuan/Warband 천현열전 19세력 국가화 진행 정리 (건국·관리).md#tx32-restore>) · [영주 집계와 설정 지문 문제](docs/TROUBLESHOOTING.md#tx32-issues)
- **검사 방법**　저장소 루트에서 `python -B -X utf8 tools/wbmerge/tianxuan/nation32_verify.py`로 후보·계측본과 두 빌드 명세를 대조한다. 로컬 백업과 산출물이 필요하다. 현재 설치는 이번 `after.json`과 비교한다. `nation32_base.py verify`는 교체 전 P6만 대상으로 한다.
- **생성 범위**　`nation32_build.py`는 P6 사본을 읽어 후보의 10개 표를 갱신한다. `test` 인수는 별도 런타임의 계측판에만 사용했다. 공개 저장소에는 원본, 생성 표, 실게임 캡처, 저장과 백업을 포함하지 않는다. 시안 PNG와 게임 검증 기록은 구분한다.
- **남은 검증**　격리판에서는 원정 보강 대기를 줄이고 함락 처리를 직접 호출했다. 정식판에서는 주 왕조만 내장 즉시 건국으로 확인했다. 자연 원정·포위, 몰락·재건, 조약 만료·전령 발송과 영주 반환, 기존 저장 변환·재로드와 장기 성능은 미검증이다. 격리 시험의 보호 지문 86개와 정식 설치의 103개는 대상 범위가 다르다.

**2026-12-22 당시 설치본 · Complete v19 ui8 + 천현열전 P6**　[설치와 복구](<docs/tianxuan/Warband 천현열전 이관 진행 정리 (장비·중립세력).md#txp6>) · [실측 결과](<docs/tianxuan/Warband 천현열전 이관 테스트 정리 (장비·중립세력).md#txp6>)

- 기존 모듈에 25개를 교체하고 1287개를 추가했다. 실사용 7304개와 보호 파일 103개 대조 완료. 시작·종료는 정식 경로, p23은 동일 구성의 격리 사본에서 확인했다. 신규 저장과 공용 쓰기는 미검증이다.
- 기준은 `backup/tianxuan_p6_2026-12-22/`의 installed.json이다. module은 직전 ui8이며 sources.json은 r19 기준 상대 경로다. p5k 위에 remaining/resume04/a의 mission_templates.txt와 ime22/mix25sa의 3개를 적용했다. 이전 격리판의 실사용 6017개 검사와 이전 설치 절차는 ui8 시점에만 맞는다. 일반 체인이나 ui8만으로 현 설치를 덮지 않는다.
- [후속 격리 시험](<docs/tianxuan/Warband 천현열전 이관 테스트 정리 (장비·중립세력).md#txpost6>)에서 발톱벼랑 성 점령·칼렌다인 성 방어와 소유권을 확인했다. 새 입력 후보는 ime25.build_pair('mix25fast', ime25.LateMixed)로 만든 a·b다. 기존 출력 폴더를 덮지 않는다. 실사용 mix25sa와 구분한다. 다음 시험의 복원 기준은 r19/remaining/resume08/initial이다.
- P5 잔여 전투·귀속·대화 및 표시 커서 불일치는 계속 구분한다. 곡사는 제외했다. 아래는 이전 회차의 이력이다.

**2026-12-21 천현열전 · P5 부분 통과, 실사용 ui8 유지**　[계획](<docs/tianxuan/Warband 천현열전 이관 작업 계획 정리 (장비·중립세력).md>) · [진행](<docs/tianxuan/Warband 천현열전 이관 진행 정리 (장비·중립세력).md>) · [시험](<docs/tianxuan/Warband 천현열전 이관 테스트 정리 (장비·중립세력).md>) · [도감 2A와 대안](docs/tianxuan/codex.html) · [문제별 조치](docs/TROUBLESHOOTING.md)

- **범위**　Warband 1.174 · WSE2 1.1.5.8 x64 · PoP 3.9.5 Complete v19 ui8 한국어 오프라인. 세력 49개, 인물 993명, 병종 317개, 아이템 1,251개다. 중립 후보 19개 집단의 출현 경로 49개를 시험했다. 기존 13세력은 유지했다. 새 국가를 설치하지 않았다.
- **당시 재개 위치**　로컬 `build/tianxuan/01/r19/` 아래 p5k와 p5l이 동일하다. p5k 위에 ui20c의 `scripts.txt`, `presentations.txt`, `quick_strings.txt`를 적용한 조합이 최신 격리 후보다. ui20d와 일치한다. [생성기](tools/wbmerge/tianxuan/codex20.py)와 [검사](tools/wbmerge/tianxuan/codex20_test.py)를 참고한다. folio21은 검색값을 넣은 시험본이다.
- **로컬 전제**　전체 생성에는 `download/Biographies_of_Tianxuan__.zip`과 `tools/wbmerge/tianxuan/`의 `factions.ko`, `items.ko`, `party_templates.ko`, `troops.ko`가 필요하다. UTF-8 공백 구분으로 각 49·1,251·113·1,310개이며 이름 안의 공백은 밑줄로 쓴다. 원본과 번역표, 빌드, 백업, 사용자 파일은 공개 저장소에서 제외한다.
- **확인 범위**　야영지 → 외교와 세력 → 천현열전 도감에서 목록 12행과 상세를 함께 표시한다. 주점 76명의 등장·착의와 지도 49경로를 확인했다. 대화 분기 시험에는 상대를 지정했다. t19의 저장 3회·재로드 2회는 이전 후보 기록이다. 시험 모듈은 회수했고 원본 설정과 실사용 파일이 일치한다.
- **남은 일**　실제 대화·전투 후 귀속, 보스별 승패와 세트 효과, 공성·성능, 2A 한글 직접 조합·Esc가 남았다. 새 저장 시험, 설정 복구, P6 실사용 설치는 각각 직전 확인을 받는다. 곡사는 계속 보류한다. 기준 백업은 `backup/tianxuan_01_2026-12-21`이다.
- **실행 사본**　chronicle·folio20·folio21·normalClock에서 cleanK와 일치하는 중복 15.24 GiB를 정리했다. 네 폴더에는 변경분과 기록만 남아 있다. 다음 시험에서는 격리 실행 경로를 고정하고 공통 파일을 재사용한다.

**2026-12-21 마감 · AAFS 1.7은 격리 시험판**　당시 실사용은 아래 ui8이었다. [계획](<docs/aafs/Warband 궁병 곡사 작업 계획 정리 (AAFS·전장 지휘).md>) · [진행](<docs/aafs/Warband 궁병 곡사 진행 정리 (AAFS·전장 지휘).md>) · [시험](<docs/aafs/Warband 궁병 곡사 테스트 정리 (AAFS·전장 지휘).md>) · [실증과 남은 조건](<docs/aafs/Warband 궁병 곡사 실증 정리 (P3·야전).md>) · [R2](docs/aafs/arc/ribbon/R2.html).

- **판정**　P1 관측과 P2 1.4 단발 통과. P3은 통과 보류다. field31의 300명 미리보기 p95 증가율 중앙값은 3.85%, 최대 갱신 시간은 7.912초다. field32의 300명 중 가림 4명을 제외한 296발이 모두 착탄했다. 최대 수평 오차는 0.6486 m다.
- **종료·복구**　field33은 전투 전 정상 종료했다. 격리 사본 8개를 `build/aafs/03/field33/before`와 `fixture.json`으로 복구했다. 최초 백업은 `backup/aafs_01_2026-12-19`다. 모듈 6,017개와 프로필·세이브 86개의 차이는 0건이다. 게임 업데이트 후에는 해시가 달라질 수 있으니 기존 백업으로 덮어쓰지 않는다.
- **재개 지점**　새 회차에서 실제 배치 잠금과 당김 중·첫 발 이후 아군 진입부터 확인한다. 일반 AI 피해·실제 입력·자연 교전·대역 제외판 검증이 남았다. P4 공성 미착수, P5 미설치, P6 설계 한정이다. [격리 생성기](tools/wbmerge/aafs_patch.py)의 화살 생성 확인용 `item_kinds1.txt`는 설치 허용 목록 밖이다. 일반 빌드나 설치에 넣지 않는다. 로컬 시험 로그·사진·백업은 Git에서 제외한다.

**2026-12-19 당시 설치본은 Complete v19 기사단 장비판 + 전장 a3 + 같은 병종 분할 ui8이다.** Warband 1.174 + WSE2 1.1.5.8 x64 + PoP 3.9.5, 한국어 오프라인 싱글. [P5 설치와 복구](<docs/rtc/intra/Warband 전장 진행 정리 (같은 병종 분할·안개).md>) · [T17 확인](<docs/rtc/intra/Warband 전장 테스트 정리 (같은 병종 분할·안개).md>)

- [ui8 생성기](tools/wbmerge/rtc_intra.py)는 전장 a3 사본에 마지막으로 적용한다. 일반 체인만으로 현 설치를 덮지 않는다. 설치 후보는 `build/rtc_intra/01/ui8/module`이다. F10에서 같은 병종을 같은 부대와 다른 부대로 계속 나눈다. 최소 인원은 모든 병종 공통이며 기본 1명이다. 안개는 미재현으로 지면 safe를 유지했다.
- **복구 순서**　게임 종료 후 `backup/rtc_intra_live_2026-12-19/manifest.json`의 after와 설치본, before와 백업을 대조한다. 이 백업의 `module`에서 scripts.txt, presentations.txt, quick_strings.txt만 먼저 복원하면 전장 a3다. 설정·세이브는 덮지 않는다. 다른 업데이트가 있으면 먼저 차이를 보존한다.

**직전 전장 a3** · [당시 설치와 복구](<docs/rtc/battle-review/Warband 전장 진행 정리 (기사단 표식·지형 버튼·대형 양끝).md>) · [당시 시험 결과](<docs/rtc/battle-review/Warband 전장 테스트 정리 (기사단 표식·지형 버튼·대형 양끝).md>)

- 기사단 본대 머리표·지형 버튼과 범례 A안·정지 후 재편성 R안을 설치했다. 전장 a3는 `build/rtc_battle/a3/module` 4개 파일이며 야영지 a3와 구분한다. 실사용 p23 지도 로드와 무저장 종료를 확인했다. 긴 대형 양끝 뭉침은 미재현이다. 장비판으로 되돌릴 때는 게임 종료 후 `backup/rtc_battle_live_2026-12-19/manifest.json`을 대조하고 같은 백업의 `module`에서 해당 네 파일만 먼저 복구한다.

**2026-12-18 당시 설치본은 Complete v19 → a3 → c1 → B4 → F10 지면 safe → 불사조 장비 B안 b3 → 기사단 장비 19세트와 PCTF 공용 20개다.** Warband 1.174 + WSE2 1.1.5.8 x64 + PoP 3.9.5, 한국어 오프라인 싱글, 셰이더 품질 2. [설치와 복구](<docs/rtc/surface/Warband F10 실사용 설치 정리 (지면·검증·복구).md>) · [전장 작업 색인](docs/rtc/README.md) · [문제별 안내](docs/TROUBLESHOOTING.md#f10-safe).

- [기사단 장비 제작·시착·복구](<docs/armor_sets/orders/Warband 기사단 재제작과 PCTF 시착 정리 (배정·검증·복구).md>) · 총 3,065개, 추가 장비 2837~3064. b3 전용 쌍 2835·2836의 외형도 갱신했다. 공용 3·4·10~27번 병종 1,627개에 배정했다. p23 공방 불사조 불러오기, 전체 검증 0건, 무저장 종료 후 모듈 6,017개와 사용자 파일 83개 일치. 기존 세이브는 자동 갱신되지 않는다. 직전 백업은 `backup/orders_fit_2026-12-18`이다. 아래 b3 복구보다 먼저 공용 파일과 기사단 장비를 복원한다.
- b3 당시 [불사조 설치와 복구](<docs/armor_sets/Warband 갑옷 세트 진행 정리 (전수 조사·색상).md#실사용-복구-순서>) · 야영지 → 장비와 물자 → 전체 아이템 상점 → 손과 발 6쪽에 2835 불사조 기사 건틀릿과 2836 그리브를 추가했다. p23 구매·착용 후 무저장 종료. 모듈 5,943개와 사용자 파일 83개 일치. 신규품 저장·재로드 미확인.
- 지면 safe 설치 당시 실사용 p23 월드맵 진입과 무저장 종료 후 모듈 5,940개, 엔진 5개, 사용자 파일 82개가 예상 해시와 일치했다. 격리판 Enter 시작과 F10 종료·재진입은 사용자가 확인했다. 실제 사망, 공성 F10, 빠른 이동의 색원 오차, 다른 품질의 외관과 프레임 시간 p95는 미확인이다.
- 야영지 → 기사단에서 현황과 깃발·요새 설정으로 이동한다. 전장 지휘는 야영지 → 설정과 규칙 → 펜도르 설정에 있다. 전장에서는 등고선과 높이색만 전환한다.

**2026-12-17 당시 설치본은 Complete v19 기반 야영지 기사단 a3다.** Warband 1.174 + WSE2 1.1.5.8 x64 + PoP 3.9.5, 한국어 오프라인 싱글. `build/order_camp/a3/module`에 r1b → b1 → b180 → a3 순으로 적용한 기능이 모두 있다.

| 적용 순서 | 변경 및 실게임 확인 | 작업 문서 |
| --- | --- | --- |
| b1 · F10 표식 B안 | 최대 높이에서 병사별 색원, 미니맵에 1~9번 고수·유지 대형의 번호 깃발. 야전에서 9개 표시와 4번 돌격 후 8개를 확인했다. | [작업 계획](<docs/rtc/markers/Warband F10 전장 표식 작업 계획 정리 (병사 색원·부대 깃발).md>) · [진행](<docs/rtc/markers/Warband F10 전장 표식 진행 정리 (병사 색원·부대 깃발).md>) · [테스트](<docs/rtc/markers/Warband F10 전장 표식 테스트 정리 (병사 색원·부대 깃발).md>) |
| b180 · 휠 줌 B안 | 180 ms 감속 전환. 한 칸 거리와 방향을 유지했다. 월드맵·야전에서 중간 위치와 정지 후 반전을 확인했다. | [작업 계획](<docs/rtc/zoom/Warband F10 휠 줌 작업 계획 정리 (카메라·부드러운 전환).md>) · [진행](<docs/rtc/zoom/Warband F10 휠 줌 진행 정리 (카메라·부드러운 전환).md>) · [테스트](<docs/rtc/zoom/Warband F10 휠 줌 테스트 정리 (카메라·부드러운 전환).md>) |
| a3 · 기사단 A안 | 야영 → 행동을 취하기 → 모드 기능을 연다. 군사 지휘 아래에 ‘기사단 요새 설정’이 있다. 아래로 스크롤하면 ‘기사단 현황과 깃발’과 복귀가 보인다. 조회는 편집 없이 19종을 다루고 본대 기만 변경한다. | [작업 계획](<docs/order_banners/camp/Warband 야영지 기사단 작업 계획 정리 (현황·깃발·요새 설정).md>) · [진행](<docs/order_banners/camp/Warband 야영지 기사단 진행 정리 (현황·깃발·요새 설정).md>) · [테스트](<docs/order_banners/camp/Warband 야영지 기사단 테스트 정리 (현황·깃발·요새 설정).md>) |

- a3에서 요새 설정은 모드 옵션·현장·야영지의 세 출발점으로 각각 돌아간다. 일반 창과 최대화에서 p23의 11번째 복귀, 본대 불사조 기 적용·원복을 확인했다. 저장 없이 종료 후 사용자 파일 82개와 설치 비교 차이 0건, 새 경고와 SCRIPT ERROR 0건이다.
- [트러블슈팅](docs/TROUBLESHOOTING.md#complete-b1b180a3)에 확인 한계와 원인을 정리했다. 공성 진입과 공성 F10은 구분한다. 이번 테스트에서 키와 치트 설정은 바꾸지 않았다.

**2026-12-17 이전 설치 기록 · 기사단 깃발 r1b** [작업 계획](<docs/order_banners/Warband 기사단 깃발 작업 계획 정리 (순찰대·플레이어·요새).md>) · [진행 및 복구](<docs/order_banners/Warband 기사단 깃발 진행 정리 (기준선·추가 검토).md>) · [시험 결과](<docs/order_banners/Warband 기사단 깃발 테스트 정리 (자격·표시·복구).md>).

- 26단계에서 불사조 포함 19종을 처리한다. 원본은 로컬 `build/order_banners/png/`에 있다. r1b 당시 B안은 야영 → 행동을 취하기 → 모드 기능을 연다 → 기사단 깃발 변경으로 열었다. p23 저장 없이 불사조 순찰대·요새·본대와 일반 기 복귀를 봤다. Esc 수신은 미확인이다.
- r1b 모듈은 `build/order_banners/r1b/module/`이다. 작업 직전 b2로 돌아가려면 게임 종료 후 `backup/order_banners_r1_2026-12-17/install/module/`의 9개를 같은 경로에 복원한다. 해시는 `build/order_banners/r1b/installed.csv`에 있다. 설치본 ini를 유지한다.

**기반판 Complete v19 기록** [종료 기록](docs/final3/r06/02_COMPLETE.md) · [검수표와 게임 동작](docs/final3/r06/STATES.csv) · [남은 조건](docs/final3/r06/REMAINING.csv) · [복구 해시](docs/final3/r06/FILES.csv) · [트러블슈팅](docs/TROUBLESHOOTING.md#complete-v19).

- 11개 작업 14개 상태에서 일반 확인 9개, 시험 조건 확인 1개, 부분 확인 3개, 해당 없음 1개. 이름만 입력하고 나갈 때 경고 누락을 고쳤다.
- 재개 시 D03 자연 교체, O06 격리된 삭제 확정, G06 실제 Esc 수신, F09 중간 제안 없이 0건에서 1건 복귀만 분리한다. F09는 군대가 없을 때 회의를 먼저 연 후 목표 병력을 처음부터 1명으로 편성해 그룹을 만든다. 원본 공용 프리셋에 삭제 시험을 하지 않는다.
- 임시 시험 코드는 제거했다. 설치 txt 34개 일치, 실행 로그와 최대화 값 외 보호 대상 82개 동일. v14로 복구할 때는 게임을 닫고 `backup/final3_r06_2026-12-16/module`의 8개를 함께 사용한다. 이전 단일 파일 복구법은 적용하지 않는다.

**이전 설치본 v14** · [정리한 11개 작업의 결과](docs/final3/r05/02_COMPLETE.md) · [남은 5개 상태](docs/final3/r05/REMAINING.csv) · [최대화 사진](docs/final3/r05/GAME.html) · [설치 및 복구](docs/final3/r04/02_COMPLETE.md). F05 이름 입력 후 즉시 이탈 경고 누락 1개, 실게임 미검증 4개. F10은 할인 제외 품목이 없다. 기존 194행과 11개 입력표는 이력으로 보존한다.

**이전 설치본 v11** · [개선 결과와 미검증 조건](docs/final3/r03/02_COMPLETE.md) · [최대화 사진](docs/final3/r03/GAME.html) · [남은 검증](docs/final3/r03/REMAINING.csv). `build/final3/r03/v11/module`의 변경 파일 5개를 적용했다. 기존 orders2로 복구할 때는 게임 종료 후 `backup/final3_r03_2026-12-16/module`의 [해당 5개 파일](docs/final3/r03/FILES.csv)을 함께 사용한다. 아래 보관된 과거 단일 파일 복구 절차는 v11에 적용하지 않는다.

이 저장소는 Mount & Blade: Warband용 Prophesy of Pendor(PoP) 통합 모듈을 **컴파일 txt 수준 병합**으로 만들고 기록한다. 2026-12-04~05 최종 검수(`docs/final/`)를 마친 뒤 이 문서를 다시 썼고, 2026-12-11~12 2차 최종 검수(`docs/final2/`) 결과를 반영했다. 2026-12-03까지의 단계별 인계 기록(설치본 이력, 모드별 '당시' 상태, 게임 확인 기록)은 `docs/archive/HANDOFF_2026-12-03.md`에 그대로 있다. 작업 규칙은 `CLAUDE.md`, 게임별 사실은 `games/mount-blade-warband.md`, 기능 정의는 `docs/FEATURES.md`다.

## 1. 설치 기준과 이전 이력 (2026-12-29 기준)

| 항목 | 내용 |
| --- | --- |
| 기준점 | Warband 1.174 (Steam) + PoP 3.9.5 (Workshop 875202420), 실행은 WSE2 x64(`mb_warband_wse2_x64.exe --module "Prophesy of Pendor Complete" --no-intro`) |
| 게임에 설치된 모듈 | `Modules\Prophesy of Pendor Complete` 하나. `Modules\pandol`은 참고 원본 |
| 현재 설치본 | WSE2 1.1.5.9 x64 · ui8 → 천현열전 P6 → 32세력과 외교 수정 → 중립 지도기 19종 → 장비 문장과 승급 경로 → 공방 보호와 교환. [검증·복구](<docs/complete_checks/Warband 후속 검증 종료 정리 (빌드·공방).md>) |
| 12월 19일 설치본 | 전장 a3 → [같은 병종 분할 ui8](<docs/rtc/intra/Warband 전장 진행 정리 (같은 병종 분할·안개).md>). scripts.txt·presentations.txt·quick_strings.txt 3개. AAFS 미설치. |
| 직전 전장 a3 | 아래 기사단 장비판 → [전장 a3](<docs/rtc/battle-review/Warband 전장 진행 정리 (기사단 표식·지형 버튼·대형 양끝).md>)의 메시·BRF·화면·스크립트 4개. 생성기는 `tools/wbmerge/rtc_battle.py`이며 설치 전 장비판을 입력으로 쓴다. |
| 이전 기사단 장비판 | B4 → build/rtc_surface/wse_b3/repair/safe 8개 → build/armor_sets/b3/module 9개 → [기사단 최종판](docs/armor_sets/README.md) 모듈 82개와 공방 20개. [불사조 설치와 복구](<docs/armor_sets/Warband 갑옷 세트 진행 정리 (전수 조사·색상).md#실사용-복구-순서>). 지면판은 [설치와 복구](<docs/rtc/surface/Warband F10 실사용 설치 정리 (지면·검증·복구).md>)에서 재생성 입력과 검증 명세 확인. |
| 이전 기준 a3 | `build/order_camp/a3/module` · 2026-12-17. WSE2 1.1.5.8 x64. `tools/install_plan.ps1 -Build build/order_camp/a3`로 대조한다. |
| 이전 기준 r1b | `build/order_banners/r1b/module` · 2026-12-17. WSE2 1.1.5.8 x64. [기사단 깃발 검증](<docs/order_banners/Warband 기사단 깃발 테스트 정리 (자격·표시·복구).md>) |
| 기반판 v19 | `build/final3/r06/v19/module` · 2026-12-16 설치, 12월 17일 해시 재확인. [변경 내역](docs/final3/r06/BLOCKS.csv) |
| 이전 기준 orders2 | `build\final2\orders2\module` (2026-12-15). F10 부대 카드·병종 선택과 하단 [이동·진형·사격·무장 및 휠 줌](docs/rtc/RTC_08_ORDERS.md)을 적용했다. 설치 계획에서 변경 0개. `module.ini`는 비교 대상에서 제외한다. |
| orders2 당시 복구 | 게임을 종료한 뒤 모듈 루트에 복사한다. 휠 변경만 되돌리려면 `backup\rtc_orders2_2026-12-15\module`의 `presentations.txt` 하나로 `orders1`을 복원한다. 하단 명령까지 되돌리려면 `backup\rtc_orders1_2026-12-15\module`의 6개로 `hud6`을 복원한다. |
| 카드 수정본 | `build\final2\hud6\module` (2026-12-15). psos7에 전장 지휘 카드, 병종 선택·나누기, 야영 편성 수정을 적용했다. 안개산 군대 야전과 일곱 십자가 성채 공성전에서 확인했다. [검증과 복구](docs/rtc/RTC_07_HUD.md) 참고. psos7 복구용 파일 5개는 `backup\rtc_hud4_2026-12-15\module`에 있다. |
| 이전 설치 이력 | `build\final2\psos7\module`(2026-12-15 설치, 공성전 맵 교체에 남은 도시 4곳을 더해 도시 18곳·성 40곳. 야노스의 거리만 전과 같음. 장면 7개와 `scenes.txt`·`Data\flora_kinds.txt`만 psos4와 다름. 켈레단 성 공성과 일곱 십자가 성채 지휘 화면을 확인했다. 남은 확인은 `docs/psos/PSOS_06_IMPL_COMPLETE.md` 4절. 백업: `backup\psos_towns_2026-12-15`, psos4로 되돌리려면 그 안의 `module\`을 복사). 그 앞 `build\final2\psos4\module`(2026-12-14 설치, 공성전 맵 교체에 남은 성 23곳을 더해 도시 14곳·성 40곳 전부. 장면 23개와 `scenes.txt`만 psos2와 다름. 게임에서 공성을 본 곳은 켈레단 성뿐이고 남은 확인은 `docs/psos/PSOS_06_IMPL_COMPLETE.md` 4절. 백업: `backup\psos_castles_2026-12-14`, psos2로 되돌리려면 그 안의 `module\`을 복사). 그 앞 `build\final2\psos2\module`(2026-12-14 설치, 공성전 맵 교체 도시 14곳·성 17곳 전부. 장면 39개와 `scenes.txt`만 psos1과 다름. 게임에서 공성을 본 곳은 켈레단 성뿐이고 남은 확인은 `docs/psos/PSOS_06_IMPL_COMPLETE.md` 4절. 백업: `backup\psos_rest_2026-12-14`, psos1로 되돌리려면 그 안의 `module\`을 복사). 그 앞 `build\final2\psos1\module`(2026-12-14 설치, 공성전 맵 시험 교체 6곳. 설치본 `module.ini`에 `load_resource` 두 줄을 더함. 게임 확인은 켈레단 성 공성만 끝남, 남은 확인은 `docs/psos/PSOS_05_IMPL_PROGRESS.md` 5절. 백업: `backup\psos_trial_2026-12-14\game`). 그 앞 설치본은 `build\final2\t5\module`(2026-12-14 설치, 전장 지휘 병종별 고르기와 화면 자리 옮기기, `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-14절. 저장소의 생성기와 같다. 게임에서 확인했다(`RTC_02` 4-1절). 백업: `backup\t5_install_2026-12-14`(t4 때 2개), `backup\t4_install_2026-12-14`(t3 때 6개). t3으로 되돌리려면 `module\`을 t5 → t4 차례로 복사). 그 전 `build\final2\t3\module`(2026-12-14 설치, 전장 지휘 저장 편성, `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-13절. 게임에서 확인했다(`RTC_02` 4-1절). 백업: `backup\t3_install_2026-12-14`(t2 때 4개), `backup\t2_install_2026-12-14`(s5 때 6개). s5로 되돌리려면 `module\`을 t3 → t2 차례로 복사). 그 전 `build\final2\s5\module`(2026-12-14 설치, 전장 지휘 나누기·합치기·편성대로, `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-12절. 게임에서 확인했다(`RTC_02` 4-1절). 백업: `backup\s5_install_2026-12-14`(s4 때 5개), `backup\s4_install_2026-12-14`(s2 때 3개), `backup\s2_install_2026-12-14`(r6 때 6개). r6으로 되돌리려면 `module\`을 s5 → s4 → s2 차례로 복사). 그 전 `build\final2\r6\module`(2026-12-14 설치, 전장 지휘 화면 새 배치와 부대 카드, `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-10·3-11절. r3과 6개 파일이 다름: `conversation`·`menus`·`mission_templates`·`presentations`·`quick_strings`·`scripts`.txt. 게임에서 확인했다(`RTC_02` 4-1절). 먼저 설치한 `r5`와는 `presentations`·`scripts`.txt만 다르다. r3으로 되돌리려면 `backup\r5_install_2026-12-14`의 `module\` 6개를 복사. `r5` 때 2개는 `backup\r6_install_2026-12-14`). 그 전 `build\final2\r3\module`(2026-12-14 설치, 부대 카드. q1과 txt 7개(위 6개와 `meshes`)·`module.ini` 한 줄·새 파일 `Resource\ic_rtc.brf`·`Textures\ic_rtc.dds`가 다름. 게임에서 확인했다, `RTC_02` 4-1절. 백업 `backup\r3_install_2026-12-14`. q1로 되돌리려면 그 안의 `module\` 8개를 복사하고 새 파일 2개를 지운다). 그 전 `build\final2\q1\module`(2026-12-13 설치, 전장 지휘 명령 대기열, `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-9절. fx6과 6개 파일이 다름: `conversation`·`menus`·`mission_templates`·`presentations`·`quick_strings`·`scripts`.txt. 변수 목록은 그대로다. **명령 대기열이 전투에서 동작하는 것은 사용자가 2026-12-13에 확인했다(세부는 `RTC_02` 4-2절).** 설치 전 백업 `backup\q1_install_2026-12-13`. fx6으로 되돌리려면 그 안의 `module\` 6개를 복사). 그 전 `build\final2\fx6\module`(2026-12-13 설치, 결함 3건 수정, `docs/final2/fix/FIX_REPORT_8.md`. fx5와 4개 파일이 다름: `presentations`·`scripts`.txt, `languages\en`·`languages\ko`의 `quick_strings.csv`. 세이브에 남는 번호는 그대로다. **고친 화면(주간 예산의 부대 임금, 영주의 첫 인사)은 게임에서 아직 보지 않았다.** 설치 전 백업 `backup\fx6_install_2026-12-13`. fx5로 되돌리려면 그 안의 `module\` 4개를 복사). 그 전 `build\final2\fx5\module`(2026-12-13 설치, 지시서 7의 결함 11건 수정, `docs/final2/fix/FIX_ORDER_7.md`. 고친 화면은 같은 날 게임에서 확인했다, `docs/final2/work/G6_OBS.md` 끝 절. fx4와 17개 파일이 다름: `menus`·`presentations`·`quick_strings`·`scripts`·`strings`.txt와 `languages\en`·`ko`의 `dialogs`·`game_menus`·`game_strings`·`quick_strings`·`troops`·`ui`.csv. 세이브에 남는 번호는 그대로다(스크립트 끝에 `nfr_tell` 하나만 늘었다). 설치 전 백업 `backup\final2_2026-12-12c`(fx4 때 17개). fx4로 되돌리려면 이 17개를 복사). 그 전 `build\final2\fx4\module`(2026-12-12, 2차 최종 검수 수정 빌드. 지적과 수정은 `docs/final2/03_COMPLETE.md`. 설치 전 백업 `backup\final2_2026-12-12`(er2 때 파일)와 `backup\final2_2026-12-12b`(게임 확인에 쓴 `fx2` 때 4개: `menus`·`presentations`·`quick_strings`·`scripts`.txt). er2로 되돌리는 방법은 `03_COMPLETE.md` 6절). 그 전 `build\er2\module`(2026-12-11, 기사단 요새 가져오기: 창고 시설 0등급에 창고를 가져오면 물품을 다 버리고도 가져온 것으로 표시하던 결함 수정, 설정 화면 체크박스 `가져오기 횟수 제한 없음`(A151, `docs/oso/OSO_18_EXPORT_IMPORT.md` 10절). nb1과 `menus`·`mission_templates`·`presentations`·`quick_strings`·`scripts`·`variables`.txt만 다름. 설치 전 백업 `backup\oso_eximp_2026-12-11`(nb1 때 6개), `backup\oso_eximp_2026-12-11b`(er1 때 `quick_strings.txt` 1개, 머리 문구 줄임). nb1로 되돌리려면 첫 백업의 6개를 복사(새 변수 `oso_c_ei_repeat`는 OMCS 앞 빈칸이라 변수 수는 그대로)). 그 전 `build\nb1\module`(2026-12-10, 요새 승급소·모집소의 귀족을 기사단별 귀족 한 병종으로(A150, `docs/oso/OSO_DECISIONS.md`): 기사·하사관 변환 원본과 귀족 신병이 모두 그 기사단 문화의 귀족. ol1과 `quick_strings`·`scripts`.txt만 다름. 설치 전 백업 `backup\oso_noble_2026-12-10`(ol1 때 2개)). 그 전 `build\ol1\module`(2026-12-10, 치트 `장비 고르기`를 요새 밖에서도(`docs/oso/OSO_24_CK_STATS.md` 5절)와 PCTF 공용 파일 자리 30개(`docs/pctf-order-legions-plan.md`). nfr5와 `menus`·`presentations`·`quick_strings`·`scripts`.txt만 다름. 설치 전 백업 `backup\order_legions_2026-12-10`(nfr5 때 4개). 기사단 군단 공용 파일 18개(`pctfshared10~27.json`)와 `pctfindex.json`은 WSE 문서 폴더에 사용자가 복사). 그 전 `build\nfr5\module`(2026-12-09, NFR 치트를 게임 치트 모드가 아닌 NFR 설정의 `치트 사용` 칸으로 켜고 끄게 한 사용자 수정, `docs/nfr/NFR_03_COMPLETE.md` 6절. nfr4와 `presentations`·`quick_strings`·`scripts`·`variables`.txt만 다름. 설치 전 백업 `backup\nfr5_2026-12-09`(nfr4 때 4개)). 그 전 `build\nfr4\module`(2026-12-09, NFR 최종 검토 지적 12건 수정, `NFR_03` 5절. nfr3과 `conversation`·`party_templates`·`presentations`·`quick_strings`·`scripts`.txt만 다름. 설치 전 백업 `backup\nfr4_2026-12-09`(nfr3 때 5개)). 그 전 `build\nfr3\module`(2026-12-09, 23단계 중립 국가 지위와 모집(NFR). 게임 확인에서 찾은 두 결함(지도 만남 대화 뒤 엉뚱한 도시 메뉴, 치트 화면 지위 버튼 숫자)을 고친 판, `docs/nfr/NFR_03_COMPLETE.md`. nfr2와 `conversation`·`presentations`·`quick_strings`.txt만 다름. 설치 전 백업 `backup\nfr3_2026-12-09`(nfr2 때 3개)). 그 전 `build\nfr2\module`(2026-12-09, NFR 첫 설치. sai5와 `conversation`·`dialog_states`·`menus`·`party_templates`·`presentations`·`quick_strings`·`scripts`·`troops`·`variables`.txt만 다름. 설치 전 백업 `backup\nfr_2026-12-09`(sai5 때 9개). sai5로 되돌리려면 이 9개를 복사(새 병종·부대 틀·변수는 끝에만 있어 NFR 뒤에 저장한 세이브를 sai5로 불러오면 그 기록만 버려진다, 확인하지 않음)). 그 전 `build\sai5\module`(2026-12-08, 배치 중 PoP 적 AI 전술 트리거 멈춤: 들판 전투 배치 중 적이 움직이던 것, `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-8절. sai4와 `mission_templates.txt`만 다름. 설치 전 백업 `backup\rtcdep_2026-12-08`(sai4 때 1개), sai4로 되돌리려면 그 파일을 복사). 그 전 `build\sai4\module`(2026-12-08, 22단계 병사 AI(SAI) 8기능, `docs/sai/SAI_06_IMPL_COMPLETE.md`. fin42와 `mission_templates`·`presentations`·`quick_strings`·`scripts`·`variables`.txt만 다름. 설치 전 백업 `backup\sai_2026-12-08`(fin42 때 5개), `sai3_2026-12-08`(sai1 때 3개), `sai4_2026-12-08`(sai3 때 `scripts.txt` 1개). fin42로 되돌리려면 `sai_2026-12-08`의 5개를 복사(새 변수는 끝에만 있어 병사 AI 뒤에 저장한 세이브를 fin42로 불러오면 그 변수만 버려진다, 확인하지 않음). 앞서 설치한 sai1·sai3는 PCTF 레벨 적용 수정(PR #17)이 들어오기 전 코드로 만들어 fin42의 `scripts.txt` 수정이 빠져 있었다(sai4에서 바로잡음, `SAI_06` 4절)). 그 전 `build\fin42\module`(2026-12-08, PCTF 레벨 적용이 목표 레벨 62에 닿게: 한 번에 넣는 경험치를 엔진 상한 30,000 안으로, 반복 한도 8만 번, `docs/pctf-phoenix12-tree-plan.md` 10절. fin38과 `scripts`.txt만 다름. 같은 날 fin39~fin41dbg를 거쳤고 설치 전 백업은 차례로 `backup\pctf_level_2026-12-08`(fin38 때), `…08b`(fin39), `…08c`(fin40), `pctf_level_dbg_2026-12-08`(fin41), `…08d`(fin41dbg). fin38로 되돌리려면 첫 백업의 `scripts.txt`를 복사). 그 전 `build\fin38\module`(2026-12-07, 전장 지휘 줄 붙잡기: 배치한 줄·전투 중 끌어 세운 줄을 다음 이동 명령까지 그대로, 대역이 장비대로 보병·궁병·기병 대형의 한 명으로, `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-7절. fin36과 `mission_templates`·`presentations`·`scripts`·`variables`.txt만 다름. 설치 전 백업 `backup\rtc_line_2026-12-07`(fin36 때 4개)). 그 전 `build\fin36\module`(2026-12-07, 세력 색: 나라가 될 수 있는 세력 19개의 색을 서로 확실히 갈리게 바꾸고 불러올 때 맞춤, `docs/dpl/DPL_02_LOG.md` 7절. fin35와 `factions`·`scripts`.txt만 다름. 설치 전 백업 `backup\faction_colors_2026-12-07`(fin35 때 2개)). 그 전 `build\fin35\module`(2026-12-07, 외교 알림 창 고침: 창이 그려질 때 s1이 날짜로 덮이고 링크 표식이 그대로 보이던 것. fin34와 `presentations`·`quick_strings`·`scripts`.txt만 다름. 설치 전 백업 `backup\dpl_box_2026-12-07`(fin34 때 3개)). 그 전 `build\fin34\module`(2026-12-07, 전장 지휘 배치 방향·대형 버튼·작은 지도·숨긴 몸 자리, Pendor Tweaks 경험치·식량 배율 3개, 21단계 야영 메뉴 정리. 설치 전 백업 `backup\rtc_formation_2026-12-07b`(fin33 때 2개: presentations·quick_strings.txt), 그 앞 fin33 설치 전 백업 `backup\rtc_formation_2026-12-07`(fin32 때 8개: conversation·menus·mission_templates·presentations·quick_strings·scripts·simple_triggers·variables.txt). fin32로 되돌리려면 b → 앞 폴더 순으로 복사(새 변수는 Tweaks 채움 칸과 전장 지휘 끝 칸이라 변수 수는 그대로지만, fin33 뒤에 저장한 세이브를 fin32로 불러오는 것은 확인하지 않았다)). 그 전 `build\fin32\module`(2026-12-06, 20단계 외교(DPL). 설치 전 백업 `backup\dpl_fix_2026-12-06`(fin31 때 5개: conversation·menus·presentations·quick_strings·scripts.txt), 그 앞 fin31 설치 전 백업 `backup\dpl_2026-12-06`(fin30 때 11개). fin30으로 되돌리려면 `dpl_2026-12-06`의 11개를 복사(병종 목록 끝에 외교 병종 141개가 생기므로, 외교를 넣은 뒤 저장한 세이브를 fin30으로 불러오는 것은 확인하지 않았다)). 그 전 `build\fin30\module`(2026-12-06, 전장 지휘 배치 단계 + 배치 거리 설정. 설치 전 백업 `backup\rtc_deprange_2026-12-06`(fin29 때 5개), 그 앞 fin28 설치 전 백업 `backup\rtc_deploy_2026-12-06`(fin27 때 9개). fin27로 되돌리려면 둘을 새것부터 거꾸로 복사, `RTC_02_IMPLEMENTATION.md` 4-3절). 그 전 `build\fin27\module`(2026-12-06, 전장 지휘 넥서스 비교 1~4위: 가운데 클릭 대형 고르기, 화면 표식, 일제 사격, 카메라 속도·가운데 끌기. 설치 전 백업 `backup\rtc_pick_2026-12-06`, fin26 때 8개). 그 전 `build\fin26\module`(전장 지휘 대역 전용 병종 + 개인 기사단 강화 OSO_24). `fin23` 뒤 설치는 `fin24`(대역 전용 병종, OSO_24. 설치 전 백업 `backup\ck_boost_2026-12-06`, fin23 때 8개), `fin25`(사상자 집계가 대역을 건너뜀, OSO_24 알림 3건. `backup\rtc_casualty_2026-12-06`, fin24 때 5개), `fin26`(대역 처치를 플레이어 처치로 합침. `backup\rtc_kills_2026-12-06`, fin25 때 `scripts.txt` 1개)이다(`RTC_02_IMPLEMENTATION.md` 4-3절). 그 전 `build\fin23\module`(2026-12-05, 전장 지휘 대역 끔). `fin14` 뒤 `fin15`~`fin23`의 설치와 백업은 `docs/rtc/RTC_02_IMPLEMENTATION.md` 4-3절에 있다(`fin15`에 OMCS 관계 맞추기·전투 진입 문구·치트 화면 여백, `fin16`에 개인 기사단 장비 상점이 함께 들어갔다). `fin19`부터 모듈 폴더에 `module_controls_template.ini`가 새로 있고 `languages\en`·`ko\ui.csv` 끝에 12줄이 붙는다. 그 전 `build\fin14`는 `build\fin12`에서 `fin13` 설치 때 5개(`mission_templates`·`presentations`·`quick_strings`·`scripts`·`variables`.txt), `fin14` 설치 때 2개(`presentations`·`variables`.txt, F10 수정)가 바뀌었다. 그 전 `build\fin12\module`(최종 검수 뒤 수정 빌드)은 최종 검수 빌드 `build\fin7`에서 11개 파일(`factions`·`item_kinds1`·`menus`·`presentations`·`quick_strings`·`scripts`·`troops`.txt와 `languages\en`·`ko`의 `factions.csv`·`troops.csv`)이 바뀌었다. 바뀐 내용은 7절 첫 항목. 최종 검수 빌드 `build\fin7\module`의 검수 전 설치본 `build\ps3\module`(2026-12-03)에서 14개 파일(`conversation`·`menus`·`presentations`·`quick_strings`·`scripts`·`simple_triggers`·`troops`·`variables`.txt와 `languages\en`·`ko`의 `dialogs.csv`·`game_menus.csv`·`quick_strings.csv`)이 바뀌었다. `module.ini`와 `Resource\`는 `ps3` 때 그대로다. 그 전 이력은 보관 문서 1절 |
| 구성 | PoP 3.9.5 + PoP Optimized Textures 3.5 + Al-Aziz 1.5 + Immersive Pendor 0.45b(우선) ⊕ Pendor Enhanced 1.0 + 위키 트윅 11개 + 후처리 FIX-1·2 + pandol 한글화·아이템 오버레이 + 아래 자체 모드 |
| 규모(설치본 `orders2` 기준, 2026-12-15) | 병종 3,385, 아이템 2,835, 전역 변수 3,215, 빠른 문자열 7,746, 스크립트 1,478, 화면 146, 메뉴 404 |
| 게임 언어 | `ko`(`%APPDATA%\Mount&Blade Warband WSE2\language.txt`). 본체 `languages\ko`와 모듈 `languages\ko`(빌드 13단계가 `en`을 복사)를 쓴다. 런처 문구는 글꼴 때문에 영어로 둠 |
| 공유 | 개인용. Immersive와 pandol 모두 재배포 불가. 저장소는 공개라 모듈 txt·번역·오버레이·텍스처(모드 제작자의 파일)를 커밋하거나 외부에 올리지 않는다 |
| git | 원격 GitHub `gmodprj/MBBToybox`(공개, 2026-12-06부터). 작성자 이메일은 GitHub noreply. `develop`에서 작업 브랜치(`feat/*`·`fix/*`·`docs/*`·`chore/*`)를 따고 시험이 통과하면 `develop`으로 PR(merge commit), 릴리스는 `develop` → `main` PR로만. `main`·`develop`에 직접 커밋·푸시하지 않는다. 마지막 릴리스는 2026-12-13 저녁 `develop` → `main`(설치본 `q1`: 결함 3건 수정 gmodprj/MBBToybox#46, 전장 지휘 명령 대기열 gmodprj/MBBToybox#47, 설치 기록 gmodprj/MBBToybox#48, 인계·트러블슈팅 정리). 그 전 릴리스는 같은 날 낮 gmodprj/MBBToybox#44(지시서 7의 결함 11건과 문서 정리, 빌드 `fx5`. 게임에는 릴리스 뒤 같은 날 설치). 그 전 릴리스는 2026-12-12 gmodprj/MBBToybox#41(설치본 `fx4`: 2차 최종 검수의 수정 329항목, gmodprj/MBBToybox#39). 그 전 릴리스는 2026-12-11 PR #36(설치본 `er2`: 기사단 요새 창고 가져오기 수정과 가져오기 횟수 설정(A151, PR #35))과 그 뒤 인계·트러블슈팅 정리 릴리스. 그 전 릴리스는 2026-12-10 PR #34(설치본 `nb1`: 요새 승급소·모집소 귀족을 기사단별 한 병종으로(A150, PR #32)와 인계·트러블슈팅 정리). 그 앞 릴리스는 같은 날 PR #31(설치본 `ol1`: 치트 장비 고르기 어디서든, PCTF 기사단 군단 18개). 그 앞 릴리스는 `gh pr list --repo gmodprj/MBBToybox --base main --state merged`로 본다(2026-12-09 #24·#26 NFR, 2026-12-08 #20·#22 병사 AI·배치 중 적 움직임, 2026-12-07 #15 등). 작업 브랜치는 병합 뒤 로컬·원격에서 지운다 |

자체 모드(빌드 단계 순). 기능 설명은 `docs/FEATURES.md`, 설계와 기록은 '문서' 칸.

| 단계 | 모드 | 여는 곳 | 문서 |
| --- | --- | --- | --- |
| 8b | UI 아이콘 | (다른 모드의 화면이 씀) | `docs/review/README.md` |
| 9 | 병종 공방(PCTF, 커스텀 병종·승급 트리) | 야영지 → 부대 관리 → 병종 공방 | `docs/ui/`, `reports/`의 PCTF 정리 문서 |
| 10·10b | pandol 고유 기능 이식(정의 47개 가운데 34개 선택, 설정 화면 31개는 기본 꺼짐) | 야영지 → 설정과 규칙 → 펜도르 설정 → `Pendor 기능` | `reports/`의 pandol 기능 정리 문서 2개 |
| 11 | Pendor Tweaks(설정 45개 + 스킬 최대 15. 2026-12-07 전투·전투 외 경험치 %, 식량 소모 % 더함) | 야영지 → 설정과 규칙 → 펜도르 설정 → `Pendor Tweaks` | `docs/pendor-tweaks-design.md` |
| 12 | 전체 아이템 상점(UIS, 대상 2,770개) | 야영지 → 장비와 물자 → 전체 아이템 상점 | `docs/uis-design.md` |
| 14 | 후기 고정 수정(FIX-3 참수 머리 소품, FIX-4 변수 배치 이전) | (자동) | `tools/wbmerge/README.md` |
| 15 | 쿠알리스 보석 주머니 | 야영지 → 장비와 물자 → 쿠알리스 보석 꺼내기, 도시 메뉴 → 모드 기능 | `docs/qualis-stack-design.md` |
| 16 | 기사단 요새 통합 운영(OSO, 시설 13종, 수치 설정 157개(2026-12-11 가져오기 횟수 1개 더함) + 개인 기사단 강화 43개(2026-12-06)) | 기사단 요새 메뉴 → `기사단 본부` | `docs/oso/README.md` |
| 17 | 기사단 군사 지휘(OMCS) | 기사단 본부 → 군사 지휘, 야영지 → 기사단 → 기사단 군사 지휘 | `docs/omcs/README.md` |
| 18 | 중립 세력 국가화(DFES, 기본 꺼짐) | 야영지 → 외교와 세력 → 중립 세력 국가화 | `docs/dfes/README.md` |
| 19 | 전장 지휘(RTC, 자유 카메라·클릭 명령, 기본 켜짐) | 전투 중 F10(키는 `설정 > 조작 설정`), 설정은 야영지 → 설정과 규칙 → 펜도르 설정 → `전장 지휘` | `docs/rtc/RTC_02_IMPLEMENTATION.md` |
| 20 | 외교(DPL, Diplomacy 4.3의 조약·참전·강화 조건·선물·전령 이관과 DFES 세력 규칙·새 영웅 20·예비 영주 120) | 야영지 → 외교와 세력 → `외교`, 규칙은 외교 화면·DFES 현황의 `외교 규칙`, 영주·귀부인 대화의 선물, 기부(도시 메뉴 → `모드 기능을 연다.`, 마을 메뉴) | `docs/dpl/README.md`, `docs/dpl/DPL_02_LOG.md` |
| 21 | 야영 `행동을 취하기` 메뉴 정리(2026-12-07, 선택지가 늘어 잘리던 메뉴를 하위 메뉴 둘로) | 27단계 전의 분류. 현재 이름과 외형은 야영지 → 야영 활동에서 연다. | `tools/wbmerge/README.md`(`camp_menu.py`) |
| 22 | 병사 AI(SAI, 원거리 무기 고정·공성탑 밀기·사기·거리 유지·AI 일제 사격·공성 궁병·AI 창벽과 방패벽·근접 AI, 양쪽 편, 기본 켜짐) | 전투 중 자동, 설정은 야영지 → 설정과 규칙 → 펜도르 설정 → `병사 AI` | `docs/sai/SAI_04_IMPL_START.md`~`SAI_06_IMPL_COMPLETE.md` |
| 23 | 중립 국가 지위와 모집(NFR, DFES로 국가가 된 중립 세력의 영웅 상위~특수 보충·가신 정예 보충, 플레이어 지위 점수 7단계, 지위·관계에 따른 주간 한도 모집, NFR 설정에서 켜는 치트(시험) 화면, 기본 켜짐) | 현황은 야영지 → 외교와 세력 → `중립 국가 지위와 모집`, 모집은 그 나라 도시 메뉴 → `모드 기능을 연다.` → `<나라> 병영`, 성 바깥 메뉴 `<나라> 병영`과 그 나라 영주 대화 | `docs/nfr/README.md`~`NFR_03_COMPLETE.md` |
| 24 | 메뉴 묶기(2026-12-12, 도시 메뉴와 야영 모드 기능 메뉴의 자체 줄을 하위 메뉴로) | 도시 메뉴 → 모드 기능. 야영지의 정렬은 부대 관리와 장비와 물자, 세력 관계는 외교와 세력에서 연다. | `tools/wbmerge/README.md`(`menu_group.py`) |
| 25 | 공성전 맵 교체 | 도시 18곳과 성 40곳 | [적용 기록](docs/psos/PSOS_06_IMPL_COMPLETE.md) |
| 26 | 기사단 지도 깃발 19종 | 야영지 → 기사단 → 기사단 현황과 깃발 | [계획과 원본 대응표](<docs/order_banners/Warband 기사단 깃발 작업 계획 정리 (순찰대·플레이어·요새).md>) |
| 27 | 야영지 기능별 정렬 | 야영지 → 부대 관리·장비와 물자·기사단·외교와 세력·야영 활동·설정과 규칙 | [B4 진행](<docs/rtc/terrain/Warband 전장 지휘와 야영지 진행 정리 (지형·표식·설정·메뉴).md>) |

## 2. 다시 만들기와 설치

**safe는 별도 적용한다.** 불사조 장비는 safe 적용 뒤 별도 [생성기](tools/wbmerge/phoenix_armor.py)로 만든다. 이어서 [기사단 제작기](tools/wbmerge/order_armor/build.py)로 b3에서 최종판을 만들고 [재현 검사](tools/wbmerge/order_armor/verify.py)를 통과한 장비와 공용 파일을 함께 적용한다. 27단계까지의 기본 빌드는 B4다. chain.py는 26단계까지 수행한다. 27단계까지 필요하면 py -I -X utf8 tools/wbmerge/camp_layout.py --chain 뒤에 새 출력 경로를 지정한다. 아래 일반 설치 절차로 현재 모듈에 덮어쓰지 않는다. 지면판의 전용 module.ini와 효과·BRF·연결표는 [설치와 복구](<docs/rtc/surface/Warband F10 실사용 설치 정리 (지면·검증·복구).md>)의 8개 묶음으로만 취급한다. 공개 저장소 외에 로컬 중간 입력도 필요하다.

25단계에는 `download/scenes/`, 26단계에는 `build/order_banners/png/<키>.png` 원본 19개가 필요하다. 저장소에는 이미지가 없다. [원본 대응표](<docs/order_banners/Warband 기사단 깃발 작업 계획 정리 (순찰대·플레이어·요새).md>)와 [생성기 해시](tools/wbmerge/order_banner_assets.py)를 대조한다. 26단계는 OSO와 OMCS를 사용한다.

1. 전체 빌드(1~27단계): PowerShell에서 `pwsh -File tools\build_complete.ps1 -Dst build\<폴더>`. `-Dst`를 빼면 기본값인 게임 모듈 폴더에 만들려고 한다. 지면판 BRF가 있으면 시작 전에 중단한다. Git Bash에서 돌리면 GNU tar가 잡혀 1단계에서 실패한다. `download\`의 입력 압축과 `build\pandol_overlay`(약 1.16GB, 이 PC에만 있음)가 있어야 한다. 단계 구성과 스위치는 `tools/wbmerge/README.md`. `-NoOverlay`·`-NoTweaks`는 지금 세이브와 함께 쓸 수 없고 시작할 때 오류로 멈춘다. 전체 빌드는 공용 중간 폴더(`build\src`·`I`·`U`·`txt`·`*_build`)를 `-Dst`와 무관하게 다시 쓰므로 두 벌을 겹쳐 돌리지 않는다.
2. 8·8b~26단계만 다시 만들기(보통의 작업): `py -I -X utf8 tools\wbmerge\chain.py "<Windows 절대 경로의 새 폴더>" --compare "<비교할 모듈 폴더>"`. 8단계는 오버레이를 덮기만 하고 생성기는 8b단계부터 돈다. 입력은 `build\txt`(4b단계 txt), `build\pandol_overlay`, 게임 모듈 폴더의 `module.ini`·`languages`·`Data`·`Resource`·`Textures`(읽기만)다. 출력은 `<폴더>\module`과 단계 폴더(`09_pctf`, `10_features`, `11_tweaks`, `12_uis`, `base14`~`base18`, `16_oso`, `16b_oso_meshes`, `18_dfes`, `19_rtc`, `base19`, `20_dpl`, `base20`, `21_menu`, `base21`, `22_sai`, `base22`, `23_nfr`, `base23`, `24_group`, `base24`, `25_psos`, `26_banners` 등)이고, 끝에 기준 빌드와 다른 파일을 알린다.
3. 설치(게임이 꺼져 있을 때, 사용자 확인 뒤): `pwsh -File tools\install_plan.ps1 -Build "<빌드의 절대 경로>"`로 게임 모듈 폴더와 해시가 다른 파일을 나열한다(읽기 전용) → `pwsh -File tools\install_apply.ps1 -Build "<빌드의 절대 경로>" -Backup "<저장소>\backup\<작업>_<날짜>"`가 그 파일의 지금 판을 백업하고 복사한 뒤 해시를 확인한다 → 설치 계획을 다시 돌려 차이 0 확인. `languages\en`과 `languages\ko`는 같은 내용이라 함께 복사한다.
4. **체인의 `module.ini` 전체를 설치하지 않는다.** 설치 도구는 `module` 안의 공성전 자료와 기사단 BRF·DDS를 포함해 비교한다. `Resource/order_banners.brf`가 있고 설치본에 등록이 빠졌을 때만 `load_mod_resource = order_banners` 한 줄을 보충한다. 기존 b2 → r1b에서는 ini가 그대로였다. `oso_ui.brf`처럼 단계 폴더에만 있는 자원은 자동 복사 범위 밖이다.
5. 오버레이(8단계)는 PCTF·pandol 기능 미적용 상태가 기준이다. 9단계 뒤가 바꾸는 파일은 Complete에서 직접 고치지 말고 생성기를 고쳐 다시 빌드한다. 오버레이를 다시 저장하는 절차는 보관 문서 2절 4항.

## 3. 시험

| 시험 | 명령 | 최근 결과와 기준 빌드 |
| --- | --- | --- |
| a3 야영지 통합 | `py -I -X utf8 tools/wbmerge/test_order_banners.py build/order_camp/a3/module build/rtc_zoom/b180/module` | a2 전체 66건 통과. a3는 중간 입력 15개 폴더 해시 일치, 최종 모듈 경고 문구 한 줄 수정 후 관련 4건 재통과. `build/order_camp/a3/input_diff.log`, `logs/module.txt`, `postcheck.log` 참조. |
| 기사단 깃발 r1b 당시 | `py -I -X utf8 tools/wbmerge/test_order_banners.py build/order_banners/r1b/module build/order_banners/b2/module` | b2와 v19 각각 통과. r1b는 최종 모듈만 있고 전체 묶음의 단계별 입력은 r1a에 있다. |
| 전체 묶음 r1a | `bash tools/wbmerge/runall.sh <새 로그 폴더> <체인 폴더>` | 65/66 최초 통과, 전장 지휘 기대값 정정 후 같은 base18에서 해당 묶음 통과. r1b는 BRF 1개만 바뀌어 전용 시험과 검증기를 다시 실행했다. [결과](<docs/order_banners/Warband 기사단 깃발 테스트 정리 (자격·표시·복구).md>) |
| 전장 지휘와 관련 단계 | `py -I -X utf8 tools/wbmerge/test_rtc.py build/final2/hud6/base18` | `orders2` 생성기 시험은 동일한 18단계 입력으로 기본·실험·대역 제외 모두 실패 0건. `orders2` 통합 빌드 검증과 빌드 도구·야영 메뉴·메뉴 묶기·병사 AI·공성 맵 시험도 통과했다.  |
| 이전 전체 묶음 | `bash tools/wbmerge/runall.sh <빌드>/logs <빌드>` | 65건 통과(`build\final2\psos7`, 공성전 맵 교체 4단계, 실패 0건, 로그 `build\final2\psos7\logs`, 2026-12-15). 그 전 64건 통과(`build\final2\t5`, 전장 지휘 병종별 고르기, 실패 0건, 로그 `build\final2\t5\logs`, 2026-12-14. 앞선 `t4`는 시험 코드의 기대값 1건을 고침). 그 전 64건 통과(`build\final2\t3`, 전장 지휘 저장 편성, 실패 0건, 로그 `build\final2\t3\logs`, 2026-12-14. 앞선 `t2`도 실패 0건, `t1`은 메뉴 묶기 1건 실패로 고침). 그 전 64건 통과(`build\final2\s5`, 전장 지휘 나누기, 실패 0건, 로그 `build\final2\s5\logs`, 2026-12-14. 앞선 `s2`·`s4`도 실패 0건). 그 전 64건 통과(`build\final2\r6`, 전장 지휘 화면 새 배치, 실패 0건, 로그 `build\final2\r6\logs`, 2026-12-14. 앞선 `r5`도 실패 0건). 그 전 64건 통과(`build\final2\r3`, 부대 카드 오른쪽 세로 줄, 실패 0건, 로그 `build\final2\r3\logs`, 2026-12-13. 그 전 `r1`도 실패 0건. `test_rtc.py`가 실험판 `RTC_PROBE=2`로도 자신을 한 번 더 돌린다). 그 전 `build\final2\q1`(명령 대기열) 64건 가운데 63건 통과, `test_rtc.py`는 시험 코드의 기대 인원(대역)을 고쳐 따로 다시 돌려 실패 0건(`build\final2\q1\logs`의 `summary.txt`·`rtc_2.log`, 2026-12-13). 그 전 64건 통과(`build\final2\fx6`, 실패 0건, 요약 `build\final2\fx6\logs\summary.txt`, 2026-12-13). 그 전 64건 통과(`build\final2\fx5`, 실패 0건, 로그 `build\final2\logs\runall_fx5`, 2026-12-12). 그 전 64건 통과(`build\final2\fx4`, 실패 0건, 요약 `build\final2\fx4log\summary.txt`, 2026-12-12). 그 전 60건 통과(`build\er2`, 실패 0건, 요약 `build\er2_log\summary.txt`, 2026-12-11. 앞 판 `build\er1`의 묶음 실행은 59건 통과, 개인 기사단 강화 시험의 변수 배치 끝 확인을 배치가 늘어도 되게 고친 `test_oso_ckstat.py`는 같은 빌드로 다시 돌려 통과). 그 전 60건 통과(`build\nb1`, 요약 `build\nb1_log\summary.txt`, 2026-12-10. 묶음 실행에서 58건 통과, 귀족 시험 기대를 고친 `test_oso_orders.py`·`test_oso_preset.py` 2건은 같은 빌드로 다시 돌려 통과). 그 전 60건 통과(`build\ol1`, 실패 0건, 요약 `build\ol1_log\summary.txt`, 2026-12-10. 같은 날 `test_tree_cfg.py`가 기사단 군단 18개와 장비·능력치 부합 대조를 더해 147건). 그 전 60건 통과(`build\nfr5`, 실패 0건, 요약 `build\nfr5_log\summary.txt`, 2026-12-09, `test_nfr.py` 281건). 그 전 60건 통과(`build\nfr3`, 실패 0건, 요약 `build\nfr3_log\summary.txt`, 2026-12-09). 같은 날 중립 국가 지위·모집 시험 `test_nfr.py`(입력 `base22`)를 더했다. 그 전 59건 통과(`build\sai5`, 실패 0건, 요약 `build\sai5\logs\summary.txt`, 2026-12-08). 그 전 59건 통과(`build\sai4`, 실패 0건, 요약 `build\sai4\logs\summary.txt`, 2026-12-08). 같은 날 병사 AI 시험 `test_sai.py`(입력 `base21`)를 더했다. 그 전 58건 통과(`build\fin42`, 실패 0건, 요약 `build\fin42\logs\summary.txt`, 2026-12-08). 그 전 58건 통과(`build\fin38`, 실패 0건, 요약 `build\fin38\logs\summary.txt`, 2026-12-07). 그 전 58건 통과(`build\fin36`, 실패 0건, 결과 `build\fin36\runall.out`, 2026-12-07). 그 전 58건 통과(`build\fin35`, 결과 `build\fin35\runall.out`). 그 전 58건 통과(`build\fin33`, 실패 0건, 요약 `build\test33\summary.txt`, 2026-12-07). 같은 날 야영 메뉴 시험 `test_camp_menu.py`(입력 `base20`)를 더했다. fin34는 fin33과 `presentations`·`quick_strings`.txt만 달라 전장 지휘·외교·야영 메뉴 시험만 다시 돌려 통과(`build\test34`). 그 전 57건 통과(`build\fin32`, 실패 0건, 로그 `build\fin32\logs`, 결과 `build\fin32\runall.out`. `build\fin31`도 57건 통과). 2026-12-06에 외교 시험 `test_dpl.py`(입력 `base19`)를 더했다. 그 전 56건 통과(`build\fin30`, 한 번의 묶음 실행에서 실패 0건. 로그 `build\fin30\logs`. 그 전 `build\fin29`, `build\fin27`(결과 `build\fin27\runall.out`)도 56건 통과. 그 전 `build\fin26`도 56건 통과, 약 21분). 요약 `<로그 폴더>\summary.txt`. 2026-12-06에 개인 기사단 강화 시험 `test_oso_ckstat.py`를 더했다. 전장 지휘 시험 `test_rtc.py`(입력 `base18`)는 대역 켬(기본)으로 돈 뒤 `RTC_DECOY=0`으로 자신을 한 번 더 돌린다 |
| pandol 이식 | `py -I -X utf8 tools/wbmerge/test_port_features.py "<빌드>\09_pctf"` | `build\final2\base\09_pctf`(`build\er2\09_pctf`와 같은 txt) 입력으로 통과(2026-12-12, 5분 36초) |
| 빌드 도구 | `py -I -X utf8 tools/wbmerge/test_build_tools.py` | 통과 |
| 묶음 밖 4건 | `test_identity`·`test_semantic`·`test_port_items`·`test_port_resources` | 체인 출력이 아닌 1~8단계 입력이 있어야 돈다. 준비 절차는 `tools/wbmerge/README.md`. 2026-12-11 2차 검수에서 넷 다 통과 |

- 시험이 도는 동안 소스를 고치거나 브랜치를 바꾸지 않는다(묶음이 단계마다 생성기를 새로 불러온다).
- 전체 묶음을 두 벌 겹쳐 돌리지 않는다(같은 임시 폴더와 `summary.txt`를 써서 거짓 실패가 난다). 백그라운드 실행이 중단으로 표시돼도 시험 프로세스는 남으므로, 다시 돌리기 전에 명령줄에 빌드 폴더 이름이 든 `bash`·`timeout`·`py`·`python` 프로세스가 없는지 본다.
- 시험은 입력 폴더를 인자로 꼭 받는다(직접 인자 없이 돌리면 사용법을 찍고 끝난다). 어느 폴더를 주는지는 `tools/wbmerge/runall.sh`의 줄이 기준이다.
- 변이 시험(OMCS 성장·부대 묶음, DFES)의 '같은 결과 변이' 목록은 (스크립트, 연산 글자, 몇 번째)로 적는다. DFES 변이 가운데 못 잡은 것은 종료 코드에 들어가지 않는다(`docs/dfes/`의 시험 문서).
- 전장 지휘 시험은 대역이 있는 기본 판으로 확인한다. `RTC_DECOY=0`으로 빨리 돌린 판이 통과해도 기본 판은 실패할 수 있다(대역이 보병 대형의 한 명으로 세어진다, 2026-12-13).
- 시험은 화면을 해석기로 그려 요소의 상자를 구한다. 글자 폭은 추정이라 화면 배치를 바꾸면 게임에서 다시 본다.

## 4. 세이브·백업·복구

**2026-12-29 공방과 교환 복구** · 게임 종료 후 현재 모듈과 저장·설정을 별도 보존한다. [이번 복구 방법](<docs/complete_checks/Warband 후속 검증 종료 정리 (빌드·공방).md>)에 따라 최신 after.json과 대조하고 `backup/complete_checks_2026-12-29/module/`에서 scripts.txt·presentations.txt·quick_strings.txt만 복원한다. module.json 7,325개와 일치하면 아래 장비·승급 경로판이다. 두 판은 개수가 같다.

**2026-12-28 장비와 화면 복구** · [종료 보고서](<docs/order_ux/Warband 기사단 장비와 화면 종료 정리 (문장·승급).md>) 순서대로 게임 종료와 현재 파일 보존 후 `backup/order_ux_2026-12-28/after.json`을 대조한다. module에서 module.ini, scripts.txt, meshes.txt, tableau_materials.txt, presentations.txt, quick_strings.txt 여섯 개만 복구한다. 지문이 일치하는 Resource/order_equipment.brf를 모듈 밖으로 옮긴다. before.json 7,324개와 일치하면 중립기판이다. 저장·설정은 유지한다.

**2026-12-28 중립기도 복구할 때** · 게임을 종료하고 모듈과 저장을 따로 보존한다. [종료 보고서 복구 방법](<docs/advance/Warband 작업 종료 정리 (문장·중립기·고도화).md#복구-방법>)에 따라 backup/tx_flags_2026-12-28/after.json과 대조한다. module에서 module.ini·map_icons.txt·scripts.txt 세 파일을 복원하고 patch.json에서 이번에 추가한 20개 중 지문이 일치하는 것만 분리한다. before.json 7,304개와 일치하면 12월 23일 외교 수정판이다. 새 지도기 번호가 저장된 세이브는 구판에서 열지 않는다.

**더 이전으로 복구할 때** · 위 단계 이후에만 [32세력 → P6](<docs/tianxuan/Warband 천현열전 19세력 국가화 진행 정리 (건국·관리).md#tx32-restore>) → [P6 → ui8](<docs/tianxuan/Warband 천현열전 이관 진행 정리 (장비·중립세력).md#txp6>) → [ui8 → 전장 a3](<docs/rtc/intra/Warband 전장 진행 정리 (같은 병종 분할·안개).md>) → [전장 a3 → 기사단 장비판](<docs/rtc/battle-review/Warband 전장 진행 정리 (기사단 표식·지형 버튼·대형 양끝).md>) 순으로 필요한 지점까지만 복원하고 각 회차의 명세와 대조한다.

**12월 18일 기사단 장비판에서 더 이전으로 복구** · 게임 종료 후 [기사단판 복구](docs/armor_sets/README.md#복구-방법)부터 진행한다. 공용 20개 복원 → 기존 모듈 8개 복원 및 신규 74개 격리 → b3 모듈 5,943개와 프로필 83개 대조 순서다. b3까지 제거하는 경우에만 [불사조 설치와 복구](<docs/armor_sets/Warband 갑옷 세트 진행 정리 (전수 조사·색상).md#실사용-복구-순서>) 순서대로 `backup/armor_live_2026-12-18/`에서 6개 복원 및 신규 자원 3개 분리 후 5,940개를 대조한다. 지면판까지 되돌릴 때만 게임 종료 후 [설치와 복구](<docs/rtc/surface/Warband F10 실사용 설치 정리 (지면·검증·복구).md>)의 restore로 backup/rtc_surface_safe_2026-12-18/module/에서 B4 파일 5개를 복원하고 추가 3개를 분리한다. B4 전체 5,937개를 대조한다. 그보다 이전 판이 필요할 때만 B4 → c1은 backup/rtc_terrain_b1_2026-12-17/install-b4/module/의 7개, c1 → a3는 backup/rtc_stability_c1_2026-12-17/install/module/의 presentations.txt와 scripts.txt를 순서대로 쓴다.

**a3부터의 이전 복구 기록** · 게임 종료 후 한 단계씩 복원하고 매번 해당 기준으로 설치 차이 0건과 백업의 `install/manifest.json` 해시를 확인한다. 세 변경이 모두 presentations.txt를 쓰므로 중간 단계를 건너뛰면 다른 화면의 코드와 맞지 않는다. 사용자 설정과 세이브는 그대로 둔다.

| 출발 → 복구 목표 | 백업 아래 원본 위치 | 복원 파일 | install_plan.ps1 -Build 인수 |
| --- | --- | --- | --- |
| a3 → b180 | `backup/order_camp_a3_2026-12-17/install/module/` | menus.txt, presentations.txt, quick_strings.txt | `build/rtc_zoom/b180` |
| b180 → b1 | `backup/rtc_zoom_b180_2026-12-17/install/module/` | presentations.txt | `build/rtc_markers/b1` |
| b1 → r1b | `backup/rtc_markers_b1_2026-12-17/install/module/` | scripts.txt, presentations.txt | `build/order_banners/r1b` |

기사단 깃발 r1b에서 직전 b2로 돌아갈 때는 게임 종료 후 `backup/order_banners_r1_2026-12-17/install/module/`의 9개를 같은 상대 경로로 덮는다. `build/order_banners/r1b/installed.csv`의 `final`과 복구 전 해시, `original`과 복구 후 해시를 비교한다. `r1b/module/`이라는 이름의 추가 백업에는 중간판 BRF만 있다. p23은 저장하지 않았으며 복원할 필요가 없다.

| 항목 | 내용 |
| --- | --- |
| 세이브 폴더 | `문서\Mount&Blade Warband WSE2\Prophesy of Pendor Complete\Savegames`. 2026-12-12 기준 파일은 `sg00.sav`·`sg02.sav`(사용자 것), `sg04.sav`(`p23`), `sg05.sav`(`fin2a`)·`sg06.sav`(`fx4p`)(2차 검수의 시험 세이브, 지울지는 사용자 결정), `last_savegame_backup.sav`(게임이 자동으로 다시 쓴다) |
| 시험 세이브 | `p23`(`sg04.sav`) 하나만 쓴다. 불러오기만 하고 저장하지 않는다. `sg00`~`sg02`는 사용자 것이라 불러오지도 덮어쓰지도 않는다. 빈 칸을 시험 세이브로 채우지 않는다 |
| WSE 문서 폴더 | `문서\Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete`. 공용 설정·파일(`osoconfig.json`, `rtcconfig.json`(전장 지휘 켜기, 키 `off`), `ososetindex.json`과 `ososet<n>.json`(병종 세트), PCTF 공용 파일, 프리셋 파일)이 있다. 랜섬웨어 방지 때문에 에이전트의 스크립트는 이 폴더와 세이브 폴더에 쓰지 못한다(게임은 쓴다) |
| 최종 검수 백업 | `backup\final_2026-12-05\module`(`ps3` 때의 14개), `backup\final_2026-12-05_2\module`(`fin5` 때의 2개: `presentations.txt`·`quick_strings.txt`), `backup\final_2026-12-05_3\module`(`fin6a` 때의 1개: `presentations.txt`). 검수 뒤 수정 백업(2026-12-05): `backup\cko_rename_2026-12-05\module`(`fin7` 때의 10개: 이름 바꾸기·교환 창 승급 버튼 설치 전), `backup\shop_fix_2026-12-05\module`(`fin9` 때의 `scripts.txt`), `backup\name_value_fix_2026-12-05\module`(`fin10` 때의 5개: `item_kinds1`·`menus`·`presentations`·`quick_strings`·`scripts`.txt). 최종 검수 빌드(`fin7`)로 되돌리려면 이 세 폴더를 새것부터 거꾸로(name_value_fix → shop_fix → cko_rename) 게임 모듈 폴더에 복사한다. 각 폴더의 `manifest.json`에 파일별 해시가 있다. 전장 지휘 백업: `backup\rtc_2026-12-05\module`(`fin12` 때의 5개, `fin13` 설치 전), `backup\rtc_2026-12-05b\module`(`fin13` 때의 2개, `fin14` 설치 전). `fin12`로 되돌리려면 둘째 폴더(b) → 첫 폴더 순으로 복사한다. 그 뒤 `fin15`~`fin23`의 설치 백업 13개(`rtc_fix`, `oso_shop`, `rtc_hud`, `rtc_keys`, `rtc_controls`, `rtc_probe`·`b`, `rtc_decoy`·`b`, `rtc_probe_decoy`·`b`, `rtc_orderfix`, 모두 `_2026-12-05`)는 `RTC_02_IMPLEMENTATION.md` 4-3절 표에 순서와 뜻이 있다. 설치본 `fin23`에서 직전 설치본 `fin20`으로는 `backup\rtc_orderfix_2026-12-05\module`의 5개만 복사하면 된다. 2026-12-06 설치 백업은 `ck_boost`(fin23 때 8개), `rtc_casualty`(fin24 때 5개), `rtc_kills`(fin25 때 1개), `rtc_pick`(fin26 때 8개: 5개 txt, `module_controls_template.ini`, `languages\en`·`ko\ui.csv`, 모두 `_2026-12-06`)다. `fin26`으로 되돌리려면 `rtc_pick`의 8개를 복사한다. `fin23`으로 되돌리려면 새것부터 거꾸로(rtc_pick → rtc_kills → rtc_casualty → ck_boost) 복사한다. `fin24`부터 병종 목록 끝에 `trp_rtc_decoy`가 있어, 그 뒤에 저장한 세이브를 `fin23` 이전 빌드로 불러오는 것은 확인하지 않았다. 더 앞으로는 그 표의 백업을 새것부터 거꾸로 복사하고, `fin19` 전으로 가면 새로 생긴 `module_controls_template.ini`를 게임 모듈 폴더에서 빼고 `ui.csv` 두 개를 `rtc_controls`의 것으로 되돌린다. 설정 파일 `rtcconfig.json`은 WSE 문서 폴더에 있고 지워도 기본(켜짐)으로 돌아간다. 검수 전(`ps3`)으로 되돌리려면 첫 폴더의 14개를, 수정 7 전(`fin5`)으로 되돌리려면 둘째 폴더의 2개를, 수정 8 전(`fin6a`)으로 되돌리려면 셋째 폴더의 1개를 게임 모듈 폴더에 되돌려 복사한다 |
| 세이브 호환 | 기존 레코드의 순서·번호는 고정, 새 레코드는 목록 끝에만. `ps3` 이후에 저장한 세이브는 `pk2` 이전 빌드로 되돌릴 수 없다(순찰대 기록이 `trp_oso_store_5`로 옮겨진다). OMCS P23 이후 세이브는 P23 이전 빌드로 못 돌린다 |
| 기능 빼기 | `features_selected.txt`·`tweaks_selected.txt`에서 항목을 빼면 병종·부대 틀·변수 번호가 당겨져 지금 세이브가 깨진다. 기능을 끄는 것은 게임 안 설정 화면으로만 한다 |
| 옛 백업 | `backup\`(git 제외)에 단계별 변경 전 파일과 세이브(2026-12-05 저녁 기준 폴더 179개 + 파일 6개, `final_*` 3개 포함). 이름은 `<작업>_<YYYY-MM-DD>`. 목록과 뜻은 보관 문서 3절 끝 행 |

## 5. 핵심 파일

| 경로 | 내용 |
| --- | --- |
| `tools/build_complete.ps1` | 전체 빌드 1~26단계(`-NoRtc`로 19단계, `-NoDpl`로 20단계, `-NoSai`로 22단계, `-NoNfr`로 23단계 빼기). 생성기가 쓴 txt·`languages`·`module.ini`와 루트의 다른 ini(`module_controls_template.ini`)를 복사 |
| `tools/wbmerge/chain.py`, `runall.sh` | 8·8b~26단계 재생성, 전체 시험 66개 |
| `tools/wbmerge/order_banners.py`, `order_banner_ui.py`, `order_banner_assets.py`, `order_textures.ps1` | 기사단 부대·요새·플레이어의 깃발과 선택 화면, 전용 BRF·DDS 생성 |
| `tools/install_plan.ps1`, `install_apply.ps1`, `order_banner_ini.ps1` | 설치 계획, 백업과 복사, 기사단 전용 등록 줄 보충, 해시 확인 |
| `tools/pctf/` | 9단계 생성기(`core_patch.py`가 조립, `pctf_const.py`·`pctf_ui.py`·`pctf_screens.py`. 화면 공통 틀은 `Kit.frame`·`Kit.bar`), 논리 시험 `test_core.py`, 트리 명세 도구 `tree_cfg.py`와 `trees/`. `phase0_audit.py`는 OSO·OMCS·보석 주머니의 시험과 생성기도 불러 쓰는 공용 읽기 모듈이다(지우지 않는다) |
| `tools/wbmerge/port_features.py`, `pf_hooks.py`, `pf_settings.py`, `features.json`, `features_selected.txt`, `features_layout.json` | 10단계 pandol 기능 이식기, 훅, 설정 화면, 기능 정의 47개, 선택 34개, 추가 변수·트리거·병종 순서 고정. 정의 형식은 `tools/wbmerge/README.md` |
| `tools/wbmerge/port_skin_hair.py` | 10b단계(스킨 머리 모양) |
| `tools/wbmerge/ptw_tweaks.py`, `tweaks.json`, `tweaks_selected.txt`, `tweaks_layout.json` | 11단계. 설정 45개, 변수 배치 고정(`base` 1694, `vars` 80, 채움 칸을 뒤에서부터 쓰는 `pad_vars` 22, 남은 채움 칸 45) |
| `tools/wbmerge/uis_patch.py`, `imods.py` | 12단계 상점과 접두사 표. 상태 슬롯 200~386 |
| `tools/wbmerge/latefix.py`, `var_baseline.txt` | 14단계. FIX-4는 기준선 변수 목록으로 기존 세이브 값을 옮긴다(표식 `pf_var_layout_v2`) |
| `tools/wbmerge/qualis_stack.py`, `qualis_layout.json` | 15단계 |
| `tools/wbmerge/oso_*.py`, `oso.json`, `oso_layout.json` | 16단계. 변수 2000~2270(271개), 병종 `trp_oso_store_1~10`. 화면 도구 `oso_ui.py`(공통 틀 `frame`) |
| `tools/wbmerge/omcs_*.py`, `omcs.json`, `omcs_ranges.json`, `omcs_layout.json` | 17단계. 파일별 역할은 `docs/omcs/OMCS_06_NEXT.md` 3절 |
| `tools/wbmerge/dfes_*.py` | 18단계 |
| `tools/wbmerge/rtc_patch.py`, `test_rtc.py` | 19단계 전장 지휘 생성기와 해석기 시험. 변수 base 2800(채움 칸 `rtc_gap_*`), 전투 템플릿 9곳 트리거 끝에 `rtc_patch.TRIGGERS`의 트리거들과 원본 HUD 블록 감싸기, 원본 `prsnt_battle`의 지도 클릭 연산을 빌드 때 뽑아 씀. 키는 WSE2 게임 키(`CUSTOM`)라 `module_controls_template.ini`와 `ui.csv` 줄도 만든다. 대역 병사(전용 병종 `trp_rtc_decoy`)는 기본으로 넣고 `RTC_DECOY=0`이면 뺀다. 대역이 있으면 원본 사상자 집계(`count_mission_casualties_from_agents`)와 처치 수 스크립트 2개도 고친다 |
| `tools/wbmerge/rtc_orders.py` | F10 하단 분류·명령 배치와 대상 판정. 카드·목록은 `rtc_units.py`, 병종은 `rtc_kinds.py`, 나누기는 `rtc_split.py`, 야영 편성은 `rtc_form.py`, 휠과 키 처리는 `rtc_patch.py`를 본다. |
| `tools/wbmerge/dpl_patch.py`(`dpl_*.py`), `test_dpl.py` | 20단계 외교 생성기와 해석기 시험(입력 `base19`). 병종 141개를 3243부터, 부대 틀 20, 변수 base 3000(채움 칸 `dpl_gap_*`), DFES가 넓힌 영주 순회·판정에 새 영웅·예비 영주 구간을 더하고(사용처 `dpl_ranges.json`) DFES 스크립트를 세력마다 영웅 3명 자료로 다시 만든다. 시험은 DFES 시나리오를 이 출력에서 다시 돌려 예상 차이 36건만 허용한다 |
| `tools/wbmerge/camp_menu.py`, `test_camp_menu.py` | 21단계 야영 `행동을 취하기` 메뉴 정리와 시험(입력 `base20`). 이름·깃발·복장 선택지 7개는 `menu_camp_names`로, 모드 기능 선택지 9개는 `menu_camp_mods`로 옮기고 두 메뉴는 메뉴 목록 끝에 더한다. 옮긴 선택지가 여는 메뉴(민간 복장 안내·봉신 칭호·병종 공방)의 복귀도 그 하위 메뉴로 바꾼다. 모드 기능 선택지는 2026-12-14에 부대 편성이 더해져 10개. 보기 기능 셋(소지품 정렬·세력 관계 보기·부대 정렬)과 보석 꺼내기는 24단계가 `menu_camp_view`로 다시 묶어 끝 모듈의 모드 기능 메뉴는 조건부 줄이 다 켜져도 9줄이다 |
| `tools/wbmerge/sai_patch.py`, `test_sai.py` | 22단계 병사 AI 생성기와 해석기 시험(입력 `base21`). 스크립트 10, 화면 1(`prsnt_sai_settings`, 모드 옵션 위 줄 290, 680의 버튼), 변수 base 3100(채움 칸 `sai_gap_*`), 전투 템플릿 9곳 끝에 트리거(성벽 공격 둘에는 ④와 ⑤의 교대 이동을 빼고 ⑥ 더함). pandol 사격 AI 트리거 조건 5곳, 무기 교체 7곳, 공성탑 배정 트리거 조건 1곳을 바꾼다. 에이전트 슬롯 1300~1311·팀 슬롯 100~248은 전투 동안만 쓴다 |
| `tools/wbmerge/nfr_patch.py`(`nfr_data`·`nfr_logic`·`nfr_ui`), `test_nfr.py` | 23단계 NFR 생성기와 해석기 시험(입력 `base22`). 보관 병종 `trp_nfr_store` 1(세력 k의 슬롯 100 + 16k, 화면 요소 400~499), 부대 틀 78(세력마다 영웅 상위 3묶음·최상위·특수, 가신 정예 1), 변수 base 3200(채움 칸 `nfr_gap_*`), 화면 4(`nfr`·`nfr_recruit`·`nfr_settings`·`nfr_cheat`), 메뉴 1(`menu_nfr_open`), 대화 2줄·상태 1. 원본 `cf_reinforce_party`·`dfes_mend`·`finish_quest`·`finish_quest_simple`·`end_quest`·`fail_quest`·`abort_quest`·`dpl_gift`·`dpl_donate`와 전체 승리·패배 메뉴 머리에 갈고리 |
| `tools/wbmerge/menu_group.py`, `test_menu_group.py` | 24단계 메뉴 묶기와 시험(입력 `base23`). 도시 메뉴의 자체 줄 셋을 `menu_town_mods`로, 야영 모드 기능 메뉴의 보기 기능 셋과 보석 꺼내기를 `menu_camp_view`로 옮기고 두 메뉴는 메뉴 목록 끝에 더한다. 묶음 줄의 조건은 옮기는 줄의 조건을 입력에서 읽어 이어 붙인다. 새 메뉴를 만드는 단계는 이 단계 앞에 두지 않는다(메뉴 번호가 세이브에 남는다) |
| `tools/wbmerge/ui_icons.py`, `oso_meshes.py` | 아이콘과 목록 줄 메시(리소스 파일을 만든다. 체인의 8b·16b단계) |
| `tools/l10n/` | 번역 키 추출, 본체 `languages\ko` UI 문구 조립 |
| `docs/final2/` | 2026-12-11~12 2차 최종 검수: 시작·계획·진행·종료 문서, 수정 지시서와 보고서(`fix/`), 범위 원장·화면 목록·시나리오·게임 관찰(`work/`), 교차 검토 보고(`cross/`) |
| `docs/final/` | 2026-12-04~05 최종 검수: 단위별 계획·작업·진행·결과(`01_pctf`~`09_build_docs`), 디자인 검수(`10_design`), 수정 지시서·보고서·재확인(`11_fix`), 완료 보고 `COMPLETION.md` |
| `build\`(git 제외) | 보존 대상은 `order_camp\a3`(설치본)·`order_camp\a2`(회귀 시험)·`rtc_zoom\b180`·`rtc_markers\b1`·`order_banners\r1b`·`order_banners\png`(로컬 원본), `txt`(체인 입력), `final2\orders2`(이전 판)·`final2\orders1`·`final2\hud6`, `orders2.log`·`ord_final.log`·`ord_focus.log`·`orders2_test_*.log`, `rtc_orders_evidence`·`rtc_hud6_evidence`(로컬 확인 화면), `final2\psos7`(공성 맵 교체본, 시험 로그 `final2\psos7\logs`)·`final2\psos4`·`final2\psos2`·`final2\psos1`(그 앞 설치본. `final2\psos3`·`final2\psos5`·`final2\psos6`은 중간 판이라 지워도 된다), `final2\t5`(맵 교체 앞 설치본, 시험 로그 `final2\t5\logs`)·`final2\t4`(게임 확인 중 고친 중간 판, 되돌리기용 백업과 짝)·`final2\t3`(그 앞 설치본, 시험 로그 `final2\t3\logs`)·`final2\s5`(그 앞 설치본, 시험 로그 `final2\s5\logs`)·`final2\r6`(나누기 앞 설치본, 시험 로그 `final2\r6\logs`)·`final2\r3`(그 앞 설치본)·`final2\r1p`(실험판, 재기 끝남). `final2\r1`·`final2\r2`·`final2\r4`·`final2\r5`·`final2\s1`~`final2\s4`·`final2\t1`·`final2\t2`는 중간 판이라 지워도 된다, `final2\q1`(그 앞 설치본, 시험 로그 `final2\q1\logs`), `final2\fx6`(그 앞 설치본, 시험 로그 `final2\fx6\logs`), `final2\fx5`(그 앞 설치본, 시험 로그 `final2\logs\runall_fx5`), `final2\fx4`(그 앞 설치본, 시험 로그 `final2\fx4log`), `er2`(2차 검수 전 설치본, 시험 로그 `er2_log`), `er1`(머리 문구를 줄이기 전 판, 시험 로그 `er1_log`), `nb1`(그 앞 설치본, 시험 로그 `nb1_log`·`nb1_quick`), `ol1`(그 앞 설치본, 시험 로그 `ol1_log`), `cke1`(치트 장비 수정만 넣은 판), `pctf_tree\install`(기사단 군단 공용 파일 준비본, 옛 `pctfshared4.json`은 `old_install_pctfshared4.json`으로 옮김), `nfr5`(그 앞 설치본, `base22`는 `test_nfr` 입력, 시험 로그 `nfr5_log`), `nfr4`(그 앞 설치본, 시험 로그 `nfr4_log`), `nfr3`(그 앞 설치본, 시험 로그 `nfr3_log`), `nfr2`·`nfr1`(NFR 앞 판), `sai5`(그 앞 설치본, `base21`은 `test_sai` 입력), `sai4`(그 앞 설치본), `sai3`·`sai1`(병사 AI 앞 설치본, PCTF 수정 빠짐), `fin42`(그 앞 설치본), `fin41dbg`·`fin41`·`fin40`·`fin39`(레벨 적용 수정 중간 판), `fin38`(그 앞 설치본), `fin37`(줄 붙잡기 첫 판, `base18`은 `test_rtc` 줄 붙잡기 판 입력), `fin36`(그 앞 설치본, `presentations.txt`는 `rtc_line_2026-12-07` 백업과 같음), `fin35`·`fin34`(그 앞 설치본), `fin33`(그 앞 설치본, 전체 묶음 58건 입력), `fin32`(외교 설치본, `base19`는 `test_dpl` 입력), `fin31`(그 앞 설치본), `fin30`·`fin29`·`fin28`(그 앞 설치본, `fin28\base18`은 `test_rtc` 배치 단계 판 입력), `fin27`·`fin26`·`fin25`·`fin24`(그 앞 설치본), `fin23`(대역 끔 마지막 설치본), `fin20`(`fin23` 직전 설치본), `fin18`(`test_rtc` 옛 기본 입력 `base18`), `fin14`·`fin13`(전장 지휘 초기), `fin12`(전장 지휘 전 설치본), `fin7`(최종 검수 빌드, 옛 시험 기본 입력), `fin6a`(수정 8 전 설치본), `fin5`(수정 7 전 설치본), `ps3`(검수 전 설치본), `ps2\res`(`oso_ui.brf`), `pandol_overlay`, `pandol_audit`, `wiki`, `pctf_tree`, 옛 시험 기본 입력(`tweaks_build`·`features_build`·`qst_pre15`·`pctf_build`), `final`(검수 캡처와 스크립트). 그 밖의 옛 빌드 596개는 2026-12-13에 사용자 확인을 받아 지웠다(`docs/final/COMPLETION.md` 9절). 도구 폴더(`I`·`U`·`src`·`*_build`)와 `fin1`·`fin4b`는 체인과 도구가 쓰므로 남긴다. 앞으로 지울 때도 junction이 있는지 먼저 보고 연결부터 푼다(재귀 삭제하면 `pandol_overlay` 원본이 지워진다) |

## 6. 결정 기록

- 빌드 방식, 충돌 처리, pandol 아이템·기능 이관 범위, Pendor Tweaks·PCTF 공용 파일·OSO의 기본 결정은 보관 문서 4절에 있고 지금도 유효하다.
- 모드별 결정: `docs/oso/OSO_DECISIONS.md`(A1~A151), `docs/omcs/OMCS_DECISIONS.md`(B1~B69), `docs/dfes/DFES_DECISIONS.md`.
- 2026-12-04~05 최종 검수의 결정(`docs/final/11_fix/3_PROGRESS.md` 2절, 화면 규칙 `docs/final/10_design/RULES.md`):
  - 왼쪽 아래 알림 구역(x 20~360, y 85~190)에 모드의 글자·버튼·상자를 두지 않는다.
  - 화면의 공통 틀: 왼쪽 위 아이콘(54, 682), 제목 위쪽 가운데, 제목 아래 선, 하단 바, 실행 버튼은 맨 아래 줄.
  - 용어: 모드 이름 `병종 공방`(화면 `병종 편집`), `부대`·`야영`·`소지품`·`빈칸`, 쪽 넘김 `이전`·`다음`, 문장 끝 `-십시오`, 돈 `n 디나르`, `칭호`(5등급제의 등급은 `작위`).
  - 복귀 버튼 이름: 목적지가 본부·목록이면 그 이름, 설정 화면은 `완료`, 그 밖은 `뒤로`.
  - 붉은 글자는 고른 것과 위험 버튼에만(위험 버튼 옆 아이콘도 붉은색). 쓸 수 없는 프리셋은 흐린 색 + `사용 불가`(A140). 빈 자리·잠긴 칸·처음 안내는 흐린 색, 눌러서 뜬 사유는 검정.
  - 하단 바의 순서: 되돌리는 버튼(`이 쪽 기본값`·`모두 기본값`)이 왼쪽, `완료`·`닫기`·`취소`가 맨 오른쪽. 장비 편집은 `적용` 다음 `취소`.
  - 확인 상태에서는 하단 바의 띠를 그리지 않는다(OSO·OMCS는 양피지 패널, PCTF는 같은 화면의 상태).
  - 게임 옵션을 가리킬 때는 게임의 한국어 이름을 쓴다(`전투 규모`). 켜고 끄는 값은 `켬`·`끔`.
  - Pendor Tweaks 배율: 숙련도·명예·관계·번영도는 나머지를 쌓아 반영한다(100%에서는 불변).
  - 고치지 않고 둔 것: DFES-C06(안 쓰는 아이콘 2개), DFES-C07(국가가 된 적대 세력을 순찰대가 치는 동작), OSX-C13(치트를 켠 상태의 판정 연산 수).
- 최종 검수 뒤 수정(2026-12-05, 사용자 보고·요청. `docs/oso/OSO_DECISIONS.md` A141~A143, `games/mount-blade-warband.md` 5절):
  - 장비 개선 상점은 원본의 사용 가능 판정(`troop_can_use_item`, 결함으로 늘 거짓)을 빼고 나머지 조건만으로 거른다(A141).
  - 개인 기사단 이름은 번역 키를 빼고 txt 이름에 한국어를 쓴다. 기존 세이브의 세력 이름은 불러올 때 기본 이름으로 맞추되 원본 변수 `players_order_name_set`은 건드리지 않는다(A142·A143).
  - 보급 마차는 전체 상점에서 500 디나르 고정으로 팔고, 게임 정보창도 같은 값을 보이도록 아이템 값을 500으로 둔다(`uis_patch.SPECIAL_PRICE`).
  - 장비 개선 상점은 연습·튜토리얼·투기장 아이템과 값 0만 빼고 고유 아이템까지 모두 넣는다(사용자 결정 '고유 아이템까지', A144). 90개가 넘는 갈래는 가격대로 나눈다(사용자 결정 '갈래를 자동으로 나눔', A145).
  - OMCS 군대·순찰대의 중립 세력 관계를 플레이어 관계로 맞춘다. 용병·봉신이면 소속 왕국의 관계를 바꾼다(사용자 결정 '왕국 관계도 맞춤', B69).
  - 전투 진입 문구는 한글 번역 줄의 자리표시자를 원문 순서로 고친다(10단계 `ENCOUNTER_KO`). 치트 화면 두 판의 안쪽 여백을 같게 했다(`oso_cheat.py`).
- 전장 지휘(2026-12-05, 사용자 결정. `docs/rtc/RTC_02_IMPLEMENTATION.md` 2절): 이번 범위는 기본 기능(자유 카메라, 지면 클릭 이동, 대형 고르기, 돌격·정지)이다. 대기열·깃발 표시·후방 지휘는 뒤로 미뤘다. 시간 조절은 넣지 않는다. 살아 있을 때 켜면 몸(말 포함)을 전장 밖 땅속에 숨기고 끄면 되돌린다(처음 '멈춰 둠'에서 바꿈). 키는 `설정 > 조작 설정`에서 바꾸는 WSE2 게임 키다(기본 F10, WASD, ←/→, 휠·PgUp/PgDn, Shift, V, B. 숫자·왼쪽 클릭은 고정). 막을 수 없는 원본 명령 키(F1~F8·=·-)는 누르면 고른 대형을 그 자리에 다시 세워 덮는다. 몸을 NPC처럼 싸우게 하는 것은 멀티용 조종 연산이 듣지 않아 '대역 AI 병사'를 골랐으나, 부작용이 있어 실험 스위치로 내렸다(2026-12-06에 대역 전용 병종으로 다시 넣음, 아래). 설정 화면에서 켜며 기본은 켜짐이다. 모든 전투(템플릿 9곳)에 넣었다. 클릭하면 그 자리로 가서 고수한다.
- 2026-12-06(사용자 결정): 전장 지휘 대역은 **대역 전용 병종**(`trp_rtc_decoy`, 병종 목록 끝)으로 만들고 켤 때마다 플레이어를 복사한다(`RTC_02` 5-1절). 개인 기사단 강화는 **B 강화 단계별 추가 수치(소급) + A 기사단 화면에서 직접 수정(기사단 자금)**, 치트는 능력치 무료 수정과 **원본 장비 화면으로 즉시·무료 장비 고르기**(A146~A149, `docs/oso/OSO_24_CK_STATS.md`). 대역이 죽인 적은 **플레이어 처치로 합친다**(결과 화면에 대역 줄을 따로 두지 않고 플레이어 누적 처치 기록에 넣음, `RTC_02` 5-1절).
- 2026-12-06(사용자 결정, `docs/dpl/README.md` 2절): 외교는 Diplomacy 4.3의 **외교 기능 전부**(AI 조약 사다리, 플레이어 조약 제안, 강화 조건, 선물, 영주 전령)를 새로 써서 넣는다. DFES 세력 규칙(싱갈–드'샤르 동맹, 이단심문단·모험가단의 성전, 이교의 전면 침공, 원정대의 중립 우선 공격)은 **고정 + 규칙마다 끄는 설정 화면**. 영웅이 적은 세력은 **세력마다 최소 3명**(새 영웅 20명, 중립 때도 활동). 건국 뒤 영주는 **13세력 공용 예비 영주 120명**으로 영지 x 3(국가당 최대 30)까지 며칠마다 한 명, 영지를 잃어도 남고 나라가 무너지면 예비로 돌아간다.
- 2026-12-06(사용자 결정, `RTC_02` 3-5절): 전장 지휘 배치 단계는 **둘 다**(그냥 배치와 Immersive 계획 I~III로 세운 뒤 배치), **전투 전에 묻기**(전투 직전 메뉴에 선택지), **적도 붙잡기**(배치 중 양쪽 모두 제자리·사격 중지·피해 0), 배치 거리는 **설정 화면에서**(10~1000 m, 기본 50 m, 모든 세이브 공용 `rtcconfig.json`).
- 2026-12-13(사용자 결정, `RTC_02` 3-9절): 전장 지휘 명령 대기열은 **이동·줄 세우기·돌격**을 Shift로 쌓고, **대형마다 따로** 넘어가고, 이동 중 교전해도 **대기열대로 계속**하며, **고른 대형의 깃발과 경로**를 보인다. 대형마다 8개까지, Shift 없이 명령하면 지운다. 같은 날 정리 후보(옛 빌드·시험용 게임 쪽 파일)는 **전부 삭제**로 정했다(`docs/final/COMPLETION.md` 9절).
- 2026-12-07(사용자 결정): 전장 지휘 배치 방향은 **왼쪽 끌기**(누른 곳 = 가운데, 끈 쪽 = 앞, 그냥 클릭은 카메라가 보는 쪽, 끄는 동안 화살표). 줄 수(1~5열)·밀집·산개는 **화면 버튼 + 게임 키**였으나, WSE2 모드용 게임 키가 20개뿐이고 19개를 써서 새 키 대신 원본 대형 명령(F2 하위 메뉴와 그 키)을 자유 카메라 안에서 받게 했다(`RTC_02` 3-6절). Pendor Tweaks 경험치는 **전투와 전투 외(훈련 등)를 나눈 두 설정** + 식량 소모 %(`docs/pendor-tweaks-design.md` 20절). 잘리던 야영 행동 메뉴는 **둘 다**(이름·깃발·복장 하위 메뉴와 모드 기능 하위 메뉴)로 나눴다.
- 2026-12-07(사용자 결정, `docs/sai/SAI_01_PROGRESS.md` 3절): 병사 AI 개선은 반영 후보 **8개 모두**를 **아군·적군 양쪽**에, 기능마다 끌 수 있되 **기본 켬**으로, pandol `보병 사격 AI`·`AI 무기 교체`와 겹치면 **새 AI 우선**으로 구현한다. 2026-12-08(사용자 결정, `SAI_04_IMPL_START.md` 4절): 대형 명령 기능(⑤ 일제 사격, ⑦ 창벽·방패벽, ⑥ 공성 궁병)은 **AI 팀만**, ③ 사기는 **들판 전투만**, ⑤는 **총과 쇠뇌**, 설정 화면은 **켜기 8개 + 수치 3개**. 구현은 `build\sai4`.
- 2026-12-08(사용자 결정, `docs/nfr/README.md` 4절 Q1~Q20): 중립 국가 지위와 모집은 기사단 요새와 별개로, 병종 등급은 세력마다 손으로(파티 틀 밖 고유 병종 25개는 특수), 영웅 보충 상위 50·최상위 35·특수 15%, 가신 정예 10%, 점수는 그 나라가 국가이고 봉신이거나 관계 20 이상일 때, 지위 7단계, 모집은 그 나라 영주 대화와 도시·성 메뉴(야영 메뉴의 모집은 치트에서 켰을 때만, 조건·비용 없이), 비용은 원본 용병 고용비, 주간 한도는 등급별 인원(지위 7 + 관계 80 이상이면 무제한), 시험용 기능은 치트 모드일 때만 남김.
- 2026-12-09(사용자 수정): NFR 치트는 콘솔 치트 모드(`cheatmenu`)에 묶지 않는다. OSO·OMCS 치트처럼 NFR 설정 화면의 `치트 사용` 칸(`nfr_cheat`, 세이브마다, 기본 끔)으로 켜고, 켰을 때만 현황 화면에 `치트` 버튼과 따로 된 치트 화면이 있다. 치트를 끄거나 `기본값`이면 조건 없이 모집도 꺼진다(`docs/nfr/NFR_03_COMPLETE.md` 6절).
- 2026-12-10(사용자 결정, `docs/pctf-order-legions-plan.md` 1절): 치트의 개인 기사단 `장비 고르기`는 치트이므로 요새 밖에서도 연다. PCTF 기사단 군단은 불사조 군단 12트리를 틀로 나머지 18개 기사단 모두, 총사대 포함 13트리 96병종, 모자란 갑옷은 그 기사단·문화권 장비, 이름은 기사단마다 새로. 공용 파일 자리를 30개로 늘려 10~27에 둔다. 병종이 든 장비에 맞지 않는 스탯·스킬·숙련을 갖지 않게 접두사 요구치·원거리 숙련까지 검사한다(사용자 지시).
- 2026-12-14(사용자 결정, `docs/rtc/RTC_03_UNITS_PLAN.md` 4-4절): 전장 지휘 부대는 **9개를 유지**하고(18개로 늘리지 않음), 카드의 `<<`로 **병종을 골라 부대와 따로 명령**한다. 사격 명령은 부대 전체에, 부대 전체에 명령하면 병종도 함께 움직이고, 카드의 설명 칸은 없앤다. 나누기·합치기·편성대로는 작은 지도 아래, 카드 위에 두고, 배치 단계와 전투 지휘 동안 플레이어 정보를 숨긴다.
- 2026-12-14(사용자 결정, `docs/psos/PSOS_00_START.md` 4절): 공성전 맵 교체는 **시험 교체 6곳부터** 하고, 드'샤르의 사막 맵은 성 무카다스 파니와 도시 이슈코만·토르바까지 **맞는 만큼 넣는다**. 교차 검수는 Antigravity 한도 소진으로 Codex만으로 마무리했다.
- 2026-12-14(사용자 결정, `docs/psos/PSOS_00_START.md` Q5): 남은 도시 4곳은 넥서스 공개 맵 5개를 받아 바꾼다. 수정에 허가가 필요한 맵은 **받은 그대로만** 쓴다(배정표의 `keep`). 그래서 에토스·야노스·싱갈·세즈의 성벽에는 플레이어 짐 상자가 없다.

## 7. 남은 일·알려진 문제

사용자 결정이 필요한 것(`docs/final/COMPLETION.md` 9절).

| 항목 | 내용 |
| --- | --- |
| b1·b180 | 공성 F10, 야간 설원, 전환 중 빠른 연타·반전·명령, 월드맵과의 체감 일치 및 동일 조건 성능은 미확인이다. [T17~18](<docs/rtc/markers/Warband F10 전장 표식 테스트 정리 (병사 색원·부대 깃발).md>) · [Z14~15](<docs/rtc/zoom/Warband F10 휠 줌 테스트 정리 (카메라·부드러운 전환).md>) |
| a3 | 통합 화면과 요새 설정의 실제 Esc 수신, 치트가 켜진 편집 경로는 p23에서 미확인이다. [K12](<docs/order_banners/camp/Warband 야영지 기사단 테스트 정리 (현황·깃발·요새 설정).md>) |
| 기사단 깃발 r1b | p23에서 불사조를 확인했다. 나머지 18종의 지도 실물, 해금·재건 전환, Esc 수신, 새 저장 후 재로드는 [미확인](<docs/order_banners/Warband 기사단 깃발 테스트 정리 (자격·표시·복구).md>)이다. |
| OSO 가져오기와 개인 기사단 지부 | 정해서 고쳤다(2026-12-12 사용자 결정 U9): 지부가 없는 게임에서 지부 등급이 든 파일을 가져올 때 건설 조건(명예·보석)을 보고, 모자라면 지부만 그대로 둔다. 미리보기와 상태 줄에 까닭이 나온다 |
| 외교(DPL) 게임 확인 남은 것 | 2차 검수에서 마을 기부, 영주 대화 선물, 사절의 수락·거절, AI 조약, 예비 영주 보충, 새 영웅 출현을 게임에서 봤다. 자기 나라 영주가 있을 때의 전령 화면과 강화 조건을 거절당한 뒤의 메뉴도 `fx4`에서 봤다(2026-12-12). 돈이 모자란 선물의 답(`R2-WB12`)은 `fx5`에서 봤다. 남은 것은 귀부인 대화 선물, 새 가신 영주의 장비(`DPL-C20`)와 시험으로만 판정하는 네 가지다. 항목별 상태는 `docs/final2/work/G6_STATUS.md` |
| 정리 후보 삭제 | 2026-12-13에 처리했다(`docs/final/COMPLETION.md` 9절). 남은 것은 에이전트가 쓰지 못하는 문서 폴더의 시험 잔재뿐이다: WSE 문서 폴더의 `dfesprobe*`·`dfesq*`·`omcsprobe*`·`omcsp34*`·`pctfproto.wsedict`와 `oso_wprobe`(탐색기로), 시험 세이브 `sg05`(`fin2a`)·`sg06`(`fx4p`)과 병종 공방 `G2T01`~`G2T07`(게임 안 삭제 버튼이나 탐색기로) |
| PCTF 미지원 기능 | 불사조 군단 설계서에서 빼 둔 기능의 검토안 `docs/pctf-unsupported-features-plan.md`(2026-11-27). 구현하지 않았고 그 문서의 사용자 결정이 필요하다 |
| 공성전 맵 교체(PSOS) 게임 확인 | 2026-12-14~15에 빌드 25단계(`tools/wbmerge/psos_patch.py`, 배정표 `psos.json`)로 도시 18곳(야노스는 성벽만)·성 40곳을 바꿔 설치했다. 켈레단 성 공성과 일곱 십자가 성채의 방문·공성 지휘 화면을 봤다. 성채 우회로와 증원은 미확인이다. 볼 순서는 `docs/psos/PSOS_06_IMPL_COMPLETE.md` 4절. 문제가 있는 곳은 배정표에서 그 장면만 빼거나 예비 맵으로 바꾼다. 게임 폴더를 새로 만들 때는 설치본 `module.ini`에 두 줄을 손으로 더한다(`PSOS_05` 3절) |
| 전장 지휘(RTC) 남은 확인 | 부대 9개와 병종별 명령을 유지한다. 다음 시험은 14종을 넘는 목록에서 휠 3줄 이동, 예약 이동 깃발, 증원 후 편성·선택 유지, 명령별 병사 반응이다. 성 안·은신처와 배치 관련 제한은 [구현 기록](docs/rtc/RTC_02_IMPLEMENTATION.md) 4-2절을 본다. 병사 따라가기·빙의와 [조사](docs/rtc/README.md) 2-2절의 5위 이하 후보는 미정이다. |
| 병사 AI(SAI) 게임 확인 남은 것 | 설정 화면, 들판 전투(오류 없음), 사다리 공성, ② 공성탑(켬 8명·끔 6명이 밀고 탑이 닿은 뒤 풀림)까지 봤다. `fx4`에서 들판 전투 5번과 성 공성 2번을 더 해 `SAI-C03`·`C06`·`C16`을 봤다. 2026-12-13에 `fx5`로 랜스 기병의 돌격(`SAI-C02`), 공성탑 밀기와 닿은 뒤 풀림(`SAI-C05`·`C15`)을 더 봤다. 무기 바꾸기(`SAI-C14`)는 오류가 없는 것까지다. ⑦ 창벽·방패벽(`SAI-C11`·`C17`), 시가전(`SAI-C01`), AI가 공격하는 공성(`SAI-N01`)은 보지 못했다(`docs/final2/work/G6_STATUS.md`) |
| `osoconfig.json`의 사용자 값 | 옛 인계 문서의 "사용자가 바꾼 값 16개"는 지금 파일과 다시 대조하지 않았다(DOC-D22). 파일은 200키다(수치 설정 157 + 개인 기사단 강화 43, 2026-12-11 `ei repeat` 더함) |

남은 일과 알려진 문제.

- **2026-12-15 전장 지휘 `hud6` → `orders1` → `orders2`.** [카드와 선택 처리](docs/rtc/RTC_07_HUD.md)에서 다중 병종 나누기와 16묶음 교체를 고쳤다. [하단 명령과 휠](docs/rtc/RTC_08_ORDERS.md)은 야전에서 배치·진형·위치 지정·무장·지시 사격을, 일곱 십자가 성채에서는 휠 방향과 목록 위 시점 고정, 선택 병종과 소속 부대 인원 갱신을 확인했다. `p23`에서 `nocheatmenu`로 해제하고 저장 없이 종료했다. 세이브 6개와 JSON 71개가 그대로다. 스크립트 오류는 없었고 지면 채색 경고는 남았다.

- **2026-12-15 공성전 맵 교체 4단계(설치본 `psos7`, 시작 화면까지 확인, 세이브는 열지 않음).** 에토스·싱갈·세즈는 거리와 성벽, 야노스는 성벽만 바꿔 도시 18곳·성 40곳, 장면 75개가 됐다. 기록은 `docs/psos/PSOS_04`~`06`.
  - 야노스의 거리(`scn_town_5_center`)는 일부러 두었다. 받은 맵은 병사가 걷는 AI 길이 네 덩어리로 끊겨 시가전 수비병이 공격측에 닿지 못한다.
  - 짐 상자가 없는 네 성벽에서는 공성 중에 플레이어 짐을 열 수 없다. 맵을 고치지 않고 풀려면 전투가 시작될 때 스크립트로 상자를 놓는 방법이 있다(검토만, 하지 않음).
  - 맵을 더하거나 바꿀 때는 `test_psos.py`만으로 부족하다. 진입점이 0번과 같은 AI 길 덩어리에 있는지는 시험이 보지 않으므로 따로 계산한다(`PSOS_05` 7·8절).

- **2026-12-14 전장 지휘 나누기·합치기·편성대로(빌드 `final2\s5`, 설치·게임 확인).** 생성기 `tools/wbmerge/rtc_split.py`(19단계가 부름). 엔진이 명령을 낼 때 고르지 않은 대형의 나눈 병사를 원래 대형으로 되돌리므로, 전장 지휘에 명령을 더할 때는 `rtc_split.hold_after`를 거쳐야 한다(`docs/rtc/RTC_02_IMPLEMENTATION.md` 3-12절). 같은 판에서 고른 대형 줄의 대역 안내 문구를 사용자 지시로 지웠다.
- **2026-12-14 전장 지휘 병종별 고르기와 명령, 화면 자리 옮기기(빌드 `final2\t5`, 설치·게임 확인).** 생성기 `tools/wbmerge/rtc_kinds.py`(19단계가 부름). 병종 묶음은 플레이어 에이전트 슬롯 3500~4139·4150~4492와 병사 슬롯 1229를 쓰고 세이브에 남지 않는다. 원본 `pf_shooter_ai`에 조건 한 줄을 더했다. 전투 정보는 `show_hud`를 트리거에서 0, 같은 프레임의 화면에서 1로 두어 숨기므로 자유 카메라 화면의 run 맨 앞 줄을 옮기면 안 된다. 이후 Ctrl+클릭과 공성 목록은 확인했다. 병종 대기열의 깃발, 증원, 성 안·도적 소굴은 미확인이다(`docs/rtc/RTC_02_IMPLEMENTATION.md` 3-14절).
- **2026-12-14 전장 지휘 저장 편성(빌드 `final2\t3`, 설치·게임 확인함).** 시험 세이브 `sg05`(`t2form`)에 규칙이 저장돼 있다. 생성기 `tools/wbmerge/rtc_form.py`(19단계가 부름). 병종 슬롯 980~984를 쓰고 세이브에 남는다. 야영 모드 기능 메뉴는 조건부 줄이 다 켜졌을 때 9줄로 꽉 찼으므로, 다음에 줄을 더하면 `menu_group.VIEW_OPTS`처럼 묶어야 한다.
- **2026-12-14 전장 지휘 화면 새 배치(빌드 `final2\r6`, 설치·게임 확인).** 사용자 결정: 조작 안내는 화면 위로, `1열`~`산개` 버튼은 부대 카드와 같은 모양으로 화면 아래 가로 줄로, 부대 카드는 폭을 줄여(196에서 144) 오른쪽 끝에. 내용과 근거는 `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-11절.
- **2026-12-13 전장 지휘 부대 카드(빌드 `final2\r3`, 2026-12-14 설치·게임 확인).** 자유 카메라 화면 오른쪽 세로 줄에 대형 9개의 카드를 띄우고 눌러서 고른다. Ctrl은 더하고 빼기. 구현은 `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-10절, 게임에서 볼 것은 4-2절.
  - q1과 다른 파일: `conversation`·`menus`·`meshes`·`mission_templates`·`presentations`·`quick_strings`·`scripts`.txt, `module.ini`(`load_mod_resource = ic_rtc` 한 줄), 새 파일 `Resource\ic_rtc.brf`·`Textures\ic_rtc.dds`(체인 폴더에서는 `19_rtc` 아래). 변수·병종 목록은 그대로라 세이브 번호는 바뀌지 않는다.
  - 실험판 `final2\r1p`(`RTC_PROBE=2`)을 사용자 승낙을 받아 게임에 넣어 X1~X3을 재고 `q1`로 되돌렸다(설치본 txt·`module.ini`가 `q1` 설치 때와 같음, 세이브·설정 78개 해시 그대로). 결과는 `docs/rtc/RTC_03_UNITS_PLAN.md` 6-1절: 나눈 병사가 남고(X1), 한 병과 안에서 이동·사격을 따로 할 수 있고(X2, 사격은 싸움 막기로), 프레임 시간은 2.5% 늘었다(X3).
  - 그때 `r1`의 카드는 화면 아래 가로 줄이었다. 전투 알림이 왼쪽 카드를 덮어 사용자 결정으로 오른쪽 세로 줄로 옮겼고, 함께 찾은 겹침·읽기 어려운 글 넷도 고쳤다(`r3`). 옮긴 자리는 2026-12-14에 게임에서 봤다(`RTC_02` 4-1절).
  - WSE2 문서 폴더에 실험 기록 `rtcprobe.json.json`이 남아 있다. 지워도 되지만 문서 폴더라 사용자가 직접 지워야 한다.
- **2026-12-13 전장 지휘 명령 대기열(빌드 `q1`, 같은 날 설치).** Shift를 누른 채 이동·줄 세우기·돌격을 내면 대형마다 차례로 쌓는다. 결정과 구현은 `docs/rtc/RTC_02_IMPLEMENTATION.md` 3-9절, 게임에서 볼 것은 4-2절. fx6과 `conversation`·`menus`·`mission_templates`·`presentations`·`quick_strings`·`scripts`.txt만 다르다(앞 둘은 문구 번호가 밀린 것뿐, 변수 목록은 같음). 시험 결과는 3절 시험 표.
- **2026-12-13 설치본 `fx5` 2차 게임 확인과 결함 3건 수정(빌드 `fx6`, 같은 날 설치).** 기록은 `docs/final2/work/G6_OBS.md` 끝 절, `docs/final2/fix/FIX_REPORT_8.md`.
  - 본 것: 못 봤던 항목 35개 가운데 14개를 마저 봐 150개가 봄 129, 일부 봄 5, 안 봄 16이 됐다. 남은 16개는 조건이 드물거나(해임 뒤 다시 임명된 예비 영주 등) 장면에서 가려내기 어려워 자동 시험으로 판정한다. `SCRIPT ERROR` 0건, 저장하지 않음, 세이브·설정 해시 그대로.
  - 고친 것: `부대 주급 합계 %`가 실제 지출에 걸리지 않던 것(`Z1`), 영주의 첫 인사 번역(`Z2`), AI 전투에서 국가 영주가 된 중립 영웅이 포로와 점령 거점을 받지 못하던 것(`Z3`).
  - 전체 시험 64건 실패 0건. 사용자 확인을 받고 `fx6`을 설치했다(4개 파일). 사용자가 설치만 하기로 해 게임은 켜지 않았다.
  - 다음에 게임을 켤 때 볼 것: 주간 예산의 부대 임금에 배율이 걸리는지, 영주의 첫 인사 문장, 명령 대기열의 세부(`RTC_02` 4-2절). 시험 세이브 `p23`으로 저장하지 않고 본다.
- **2026-12-12~13 설치본 `fx4` 게임 확인과 지시서 7(빌드 `fx5`, 2026-12-13 설치).** 기록은 `docs/final2/02_PROGRESS.md` 11절, `docs/final2/work/G6_OBS.md` 끝 절.
  - 본 것: `p23` 불러오기, `fx4`로 저장 → 게임 다시 시작 → 불러오기, 들판·공성 전투, 외교·중립 국가·군사 지휘. `SCRIPT ERROR` 0건. 확인 항목 150개는 봄 114, 일부 봄 7, 실패 1(`V012`), 안 봄 28(`fx5` 확인 뒤 봄 115, 일부 봄 8, 안 봄 27).
  - 고친 것: 결함 11건(`V012`, `X1`~`X10`). 전체 시험 64건 실패 0건, 코덱스 검토 지적 없음. 2026-12-13에 `fx5`를 설치하고 고친 화면 11건을 게임에서 확인했다(`SCRIPT ERROR` 0건). 못 본 자리는 X2의 지휘관 능력 상승 알림, X5의 주점 소문·대화, X7의 훈련장 안내뿐이다.
  - 시험으로 21로 바꿨던 개인 기사단 한손 값은 게임의 기사단 요새 수치 설정(16/19쪽)에서 20으로 되돌렸다(`osoconfig.json`의 `ckb k p0` 한 줄만 바뀜).
  - 사용자가 정할 것: 시험 세이브 `sg05`(`fin2a`)·`sg06`(`fx4p`. 앞의 `fin2n`을 덮어씀) 삭제, 병종 공방의 시험 파일 `G2T01`~`G2T07` 삭제(공유 파일 목록 30자리가 다 찼다). `last_savegame_backup.sav`의 원래 파일은 `backup\final2_saves_2026-12-11`에 있다.
- **2026-12-11~12 2차 최종 검수(설치본 `fx4`).** 지난 최종 검수 뒤의 변경 전체를 코드·시험·문서·화면·UX로 검수하고 고쳤다. 시작·계획·진행·종료 문서는 `docs/final2/`(`00_START.md`~`03_COMPLETE.md`)다.
  - 고친 것: 지시서 여섯 벌 329항목(`docs/final2/fix/`). 기존 세이브는 `er2`에서 저장한 것이 그대로 열린다.
  - 병합 전 게임 확인은 `fx2`로 했다(그 뒤 `fx4`로 한 확인은 위 항목). 그때는 확인 항목 150개 가운데 봄 86, 일부 봄 2, 안 봄 62(`docs/final2/work/G6_STATUS.md`). 그 확인에서 나온 여덟 항목(알림 색 셋, 지위 변경 알림 하나, 기사단 이름 둘, 기술 이름 둘)과 마지막 화면 검토에서 나온 한 항목(전장 지휘 기본값 확인 창의 문장)을 고친 것이 `fx4`이고, 고친 아홉 항목 가운데 일곱은 그날 저녁 `fx4`에서 봤다. 안 본 것은 메뉴에서 끝나는 퀘스트의 알림(W6)과 전장 지휘 기본값 확인 창(Y1)이다. 병합 때 못 본 것은 2026-12-12에 사용자가 수용했고 gmodprj/MBBToybox#39로 `develop`에 병합했다(`4fe71f4`). `main` 릴리스는 gmodprj/MBBToybox#41이다.
  - 군단 파일(끝남, 2026-12-12 사용자가 복사): 다시 만든 병종 공방 군단 파일 19개(`build\final2\legion\copy`의 `pctfshared4.json`, `pctfshared10~27.json`)를 탐색기로 WSE 문서 폴더(`Mount&Blade Warband WSE2\WSE\Prophesy of Pendor Complete`)에 덮어 복사했다. `fx4`의 공방에서 `불사조 군단 12트리`를 불러와 오류 0개를 봤다.
  - 알려진 제한: 기사단 요새 기능을 끈 세이브에서도 강화 추가 수치는 계속 반영된다(U4). 계획 I~III 전투에서는 원본 전투 트리거 24개가 돌지 않는다(U5). 자기 소유 도시의 메뉴는 10줄이라 휠을 한 칸 내려야 `떠난다`가 보인다(U21). 막기 보정을 200%로 두면 모든 병사가 굴릴 때마다 막는다(U22). 전체 아이템 상점은 값 1인 내부·퀘스트 아이템을 뺀다(U19). 공성탑이 닿을 때 붙잡은 줄의 지정 목적지가 한 번 지워졌다가 곧 다시 주어진다.
  - 범위 밖으로 둔 것: `game_event_simulate_battle`의 활동 영주 판정 2곳(AI 전투의 포로와 점령 거점 배정)에 국가 영주가 된 중립 영웅이 빠져 있다(2026-12-01부터). 2026-12-13에 고쳤다(`FIX_REPORT_8.md` Z3).
- **2026-12-11 기사단 요새 창고 가져오기와 가져오기 횟수 설정(설치본 `er2`, `p23` 저장 없이 게임 확인, 세이브 해시 그대로).** 사용자 보고: 새 게임에서 요새 재건 직후 다른 시설 없이 내보낸 파일을 가져오면 시설·주둔군·자금은 들어오는데 창고 물품이 0개. 파일은 정상(288개)이었고, 창고 시설이 0등급이면 창고 쪽 수가 0이라 모두 버려지는데도 창고 갈래를 가져온 것으로 표시해 다시 가져올 수 없던 결함이었다. 창고는 넣은 물품이 있을 때만 표시하고, 미리보기에 `빈 칸이 없어 … 다시 가져올 수 있음` 줄을 보인다. 사용자 요청으로 설정 화면에 `가져오기 횟수 제한 없음` 체크박스를 더했다(기본 끔 = 갈래마다 한 번, 켜면 매번 더함, `osoconfig.json` `ei repeat`)(A151). 게임에서 사용자 파일로 미리보기 두 문구, 창고를 비운 뒤 287개 가져오기, 체크박스와 화면 문구를 봤고, 잘리던 머리 문구를 줄여 `er2`로 다시 설치해 확인했다. 시험용으로 `p23`의 창고 물품을 팔았지만 저장하지 않았다. 게임 미확인: 새 게임 재건 직후의 흐름 자체, 횟수 제한 없음으로 두 번 더해지는 장면(`OSO_18` 10-4절).
- **2026-12-10 요새 귀족 한 병종(설치본 `nb1`, `p23` 저장 없이 게임 확인, 세이브 해시 그대로, `SCRIPT ERROR` 0건).** 사용자 보고: 새벽 기사단 하사관 변환 원본이 반스케리 헤르시르. 원본 PoP 3.9.5 `get_knighthood_order_info`의 값 그대로였고(19개 기사단 표는 `games/mount-blade-warband.md` 5절), 사용자 결정으로 요새 승급소·모집소만 기사단별 귀족 한 병종으로 바꿨다(A150, 매 기사단은 파이어즈베인 귀족, 원본 계열 승급 탭·변환 값·원래 작전실 대화는 그대로). 게임에서 불사조 기사단 본부의 `변환 원본(승급소): 기사, 하사관 <- 제국 귀족 군단 신병`, 모집소 귀족 신병 병종과 변환 경로, 승급소 두 변환 줄을 봤다. 게임 미확인: 귀족이 있는 상태의 실제 변환(주둔군·부대 모두 귀족 0명, 변환은 시험으로 확인), 다른 기사단 요새. 프리셋은 원본 계열에 든 귀족(불사조의 제국 귀족 군단 신병처럼)을 원본 계열 값(주급 x 20, 인원 제한 없음)으로 산다(판정 순서 그대로, `OSO_23` A134 줄). 옛 문화 귀족을 넣어 둔 프리셋은 그 병종이 이제 귀족 신병이 아니어서 사용 불가로 보일 수 있다.
- **2026-12-10 치트 장비 고르기 어디서든·PCTF 기사단 군단 18개(설치본 `ol1`, `p23` 저장 없이 게임 확인, 세이브 그대로).** 요새 밖 장비 고르기와 복귀, 공용 파일 목록 23개 표시, `용 기사단 군단` 불러오기(13트리 96병종, 전체 검증 오류 0)를 봤다. 게임 미확인: 나머지 17개 파일 불러오기, 기사단 군단 병종의 모집·승급·전투(`docs/pctf-order-legions-plan.md` 6절). 바람기수 기병 최상급 몸통은 드'샤르 장비 한계로 기준보다 16 약하다(같은 문서 3절).
- **2026-12-09 중립 국가 지위와 모집(NFR)(설치본 `nfr5`, 새 게임 저장 없이 게임 확인, 세이브 해시 그대로).** 빌드 23단계 `nfr_patch.py`(`docs/nfr/`). 게임에서 네 화면, 치트의 영웅 부르기·즉시 건국·관계·지위, 도시 병영과 지도 영주 대화의 모집, 잠김·돈 부족, 조건 없이 모집, 설정을 봤다. 확인 중 결함 2건을 고쳐 다시 설치했다(`NFR_03` 4절). PR 뒤 최종 검토 지적 12건을 고쳐 `nfr4`(`NFR_03` 5절), 사용자 수정으로 치트를 NFR 설정의 `치트 사용` 칸으로 바꿔 `nfr5`(`NFR_03` 6절)를 설치하고 둘 다 게임에서 확인했다(콘솔 `cheatmenu`·`nocheatmenu`가 NFR 치트에 영향 없음). 게임 미확인: 병력을 잃은 영웅·가신이 상위~특수 틀로 채워지는 것, 점수원(퀘스트·전투·선물), 주 초기화·지위 알림 창, 성 바깥 메뉴의 병영, 장면 안 영주 대화에서 연 모집 화면의 돌아가기, 봉신일 때의 점수 조건, 성문 대화로 연 모집 화면의 돌아가기(`NFR_03` 8절). DFES가 새 게임에서 꺼져 있으므로 국가가 생기려면 DFES를 켜야 한다.
- **2026-12-08 배치 중 적이 움직임(설치본 `sai5`, `p23` 저장 없이 게임 확인, 세이브 해시 그대로).** 사용자 보고. PoP 적 AI 전술 트리거 4개가 배치 중에도 돌아 적이 0.25초 다시 붙잡기 사이마다 걸어 나갔다. 19단계가 그 트리거를 배치 중 멈추게 했다(`RTC_02` 3-8절). 게임에서 배치 중 50초 동안 적이 그대로, 시작 뒤 바로 움직임. 규율 세력 갈래는 게임에서 따로 보지 않음.
- **2026-12-08 병사 AI(SAI)(설치본 `sai4`, `p23` 저장 없이 게임 확인, 세이브 해시 그대로).**
  - 빌드 22단계 `sai_patch.py`로 8기능을 넣었다(`docs/sai/SAI_04`~`06`). 해석기 시험 196건, 전체 묶음 59건 통과.
  - 게임 확인에서 찾아 고친 것: 모드 옵션의 `병사 AI` 버튼이 `Pendor Tweaks`(800, 24)와 겹쳐 위 줄 (290, 680)으로, 설정 화면 카드 제목·아이콘이 첫 줄과 겹쳐 줄을 내림, 사다리 공성에서 ④ 거리 유지가 성벽 위 적을 3차원 거리로 보고 궁병을 물러나게 해 사다리를 막을 수 있어 성벽 공격에서는 ④를 빼고 높낮이 차 1.5 m 넘는 적은 보지 않게 함. 고친 뒤 사다리 공성에서 막힘이 다시 나오지 않음.
  - 처음 설치한 sai1·sai3는 PCTF 수정(PR #17) 전 코드로 만들어 fin42의 레벨 적용 수정을 지웠다. develop을 합친 뒤 sai4로 다시 만들어 설치했다(`SAI_06` 4절).
  - 아직 못 본 것은 7절 표의 병사 AI 줄.
- **2026-12-08 PCTF 불사조 군단 12트리 개선·레벨 적용(설치본 `fin42`, `p23` 저장 없이 게임 확인, 세이브·WSE json 해시 그대로).**
  - 12트리 96병종의 능력치·스킬·숙련을 장비에 맞추는 규칙(`tools/pctf/trees/build_phoenix12.py` `fit()`, 점검 `tree_audit.py`)과 성전 불사조 총사대 엽병·저격 갈래 3단계(54·58·62)를 더했다. 계획과 결과는 `docs/pctf-phoenix12-tree-plan.md`. 트리 파일은 WSE 폴더 쓰기 차단 때문에 사용자가 탐색기로 복사했다.
  - 목표 레벨 62가 59·61에서 멈추던 것: 엔진이 한 번에 경험치를 30,000까지만 더하고 불러온 세이브의 Pool 병종 경험치가 0이라 반복 한도 2만 번에 걸렸다. 단계 상한 30,000과 한도 8만 번으로 고쳤다(fin42). 게임에서 자리 93·96이 62, 91·94 54, 92·95 58.
  - 남은 것: 전투 확인 V1·V3·V4와 V2(계획 7절). 승급 비용·주급·승급 경험치 칸은 글자 상자다(다섯 자리 이상, 2026-12-12). 목표 레벨은 62까지다(63은 엔진이 1979로 만든다, 2026-12-11 게임 확인).
- **2026-12-07 전장 지휘 줄 붙잡기·대역의 대형(설치본 `fin38`, `p23` 저장 없이 게임 확인, 세이브·WSE 설정 json 해시 그대로).**
  - 배치한 줄과 전투 중 끌어 세운 줄이 서 있지 않던 것: PoP가 5초마다 대형 0~2를 적 쪽으로 다시 세우고, PoP 사수 AI(`pf_shooter_ai`)가 고수 명령인 도보 사수의 지정 목적지를 0.3초마다 지워 보병·궁병이 엔진 기본 횡대로 돌아갔다. 붙잡은 대형은 PoP 대형을 끄고 제자리 정지 명령을 내며, 병사마다 줄 자리를 슬롯 1210~1212에 두어 0.5초마다 다시 준다. 다음 이동 명령(클릭·돌격·B·원본 명령)이 오면 그 대형만 푼다(3-7절).
  - 대역이 혼자 뛰쳐나가던 것: 줄 세우기에서 대역을 빼서 대역만 PoP 명령 자리로 달려갔다. 이제 장비로 대형을 정해(말 → 기병, 원거리 무기 → 궁병, 그 밖 보병) 그 대형의 한 명으로 줄 서고 붙잡힌다.
  - 게임 확인(fin38): 세 줄 30초 넘게 그대로, 전투 중 끌기도 그대로, B·V·클릭으로 그 대형만 풀림, F10 끄면 몸이 기병 무리 안에. SCRIPT ERROR 0건. 아직 못 본 것은 `RTC_02_IMPLEMENTATION.md` 4-2절.
- **2026-12-07 전장 지휘 배치 보강·Tweaks 배율·야영 메뉴(설치본 `fin34`, `p23` 저장 없이 게임 확인, 세이브·`rtcconfig.json` 해시 그대로).**
  - 전장 지휘: 숨긴 몸을 대역 아래 땅속으로 옮겨 명령 지도 구석의 몸 점과 적이 그 몸으로 달려가던 것을 없앴다. 왼쪽 끌기 배치 방향(화살표), 오른쪽 대형 버튼 7개(1~5열·밀집·산개)와 원본 대형 명령 받기, 배치 화면의 PoP 작은 지도를 더했다(`RTC_02_IMPLEMENTATION.md` 3-6절). fin33 게임 확인에서 위 힌트 줄 왼쪽 잘림과 설정 문구 모호함을 찾아 fin34에서 고쳤다(4-1절).
  - Pendor Tweaks: 전투 경험치 %, 전투 외 경험치 %, 식량 소모 %(기본 100, 화면에 100으로 나오는 것 확인). 배율을 바꾼 뒤의 실제 경험치·식량 변화는 해석기 시험만(`docs/pendor-tweaks-design.md` 20절).
  - 21단계 야영 메뉴: `행동을 취하기`가 `이름, 깃발, 복장을 바꾼다.`·`모드 기능을 연다.` 두 하위 메뉴로 나뉘어 잘리지 않음을 게임에서 확인.
  - 아직 못 본 것: 공성·마을 습격 템플릿의 대형 버튼·끌기·작은 지도, PoP 작은 지도 옵션을 끈 상태의 안내 줄 자리(해석기 시험만). F2만 누르고 기다리면 정지 덮기 안내가 나오던 것은 2026-12-12 고쳤고 게임에서 봤다(F2 → F2에서 줄이 풀리지 않음).
- **2026-12-06 외교(DPL)(설치본 `fin32`, `p23` 저장 없이 게임 확인, 세이브·WSE 설정 해시 그대로).**
  - Diplomacy 4.3의 외교 기능과 DFES 세력 규칙·새 영웅 20·예비 영주 120을 20단계로 넣었다(`docs/dpl/`). fin31 게임 확인에서 목록 글자 가림, 선물 알림 수치, 우리 나라 군주 `없음`, DFES 출현 간격 0일 때 새 영웅이 안 나오는 것을 찾아 fin32에서 고쳤다(`DPL_02_LOG.md` 4절).
  - fin32 확인: 외교·강화 조건·규칙·전령 화면, 사절, 군주 선물(배율 반영 알림), 전쟁 상대 마을의 기부 숨김, DFES 영웅 3/3, SCRIPT ERROR 0건. 평화 관계 마을의 기부, 영주 대화 선물, 사절의 답, AI 조약, 예비 영주 보충은 게임에서 보지 못했다(해석기 시험만, `DPL_02_LOG.md` 5절).
- **2026-12-06 전장 지휘 배치 단계(설치본 `fin30`, `p23` 저장 없이 게임 확인, 세이브 해시 그대로).**
  - 들판 전투를 열 때 Immersive 전투 직전 메뉴를 묻고, 배치(그냥·계획 I~III로 세운 뒤)·계획 고치기 선택지를 더했다. 배치 중 모든 병사를 붙잡고 사격 중지·피해 0, 대형을 골라 지면 클릭으로 옮기고 `전투 시작 (Enter)`로 푼다. 사용자 결정: 둘 다, 전투 전에 묻기, 적도 붙잡기, 배치 거리는 설정에서(`RTC_02_IMPLEMENTATION.md` 3-5절).
  - fin28에서 배치 중 궁병이 쏴 시작 전에 전투가 끝났다(사용자 보고). 원본 Immersive 트리거가 숨긴 몸 기준으로 공격 허용 목적지를 다시 걸었다 → fin29에서 막음. 적 바로 옆에서 40초 넘게 사상자 0, 시작 15초 안에 적 44명 사망으로 확인. 앞서 'Immersive 스크립트를 부르는 곳이 없다'고 적은 것은 틀려 `docs/rtc/README.md` 2-2절과 games 문서를 정정했다.
  - fin30: 설정 화면에 배치 거리 숫자 칸(10~1000 m, 기본 50 m, `rtcconfig.json` 키 `deprange`). 게임에서 숫자 칸 50 표시, 52로 바꿔 다시 켜도 유지, 배치 안내 줄·범위 밖 알림에 52 m를 보고 50으로 되돌렸다. `rgl_log.txt` SCRIPT ERROR 0건.
  - 시험판 `build\fin28_full`, `build\fin29_r200`, `build\fin29_r1000`은 사용자 확인 뒤 지웠다(2026-12-06, 연결 폴더 없음 확인, 약 3.1 GB).
- **2026-12-06 전장 지휘 넥서스 비교 1~4위(설치본 `fin27`, `p23` 저장 없이 게임 확인, 세이브·설정 해시 그대로).**
  - 가운데 클릭 대형 고르기(Ctrl 더하기), 화면 표식(`번호 이름 인원` 이름표, 고수 명령 자리 `[번호]`, 고른 대형 초록, 설정에서 끄기), 일제 사격(N 수동·M 발사·쉼표 자동), 카메라 속도(↑·↓, Home)와 가운데 끌기 이동. 조작 설정 키가 12개에서 18개로 늘었다.
  - 일제 사격 기본 키는 원판의 H·J·K 대신 N·M·쉼표다(H 방패 버리기, J·K·L·;·U는 PoP 대형 단축키).
  - 게임 확인은 `RTC_02_IMPLEMENTATION.md` 4-1절 fin27 줄. 아직 못 본 것: 자유 카메라를 끈 채 일제 사격 키(해석기 시험만). 설정 화면의 둘째 체크 상자와 늘어난 안내 배치는 2026-12-06 fin30 확인 때 화면에서 겹침 없이 봤다(체크 동작 자체는 해석기 시험만).
- **2026-12-06 작업(설치본 `fin24`~`fin26`, `p23` 저장 없이 게임 확인, 세이브 해시 그대로).**
  - 개인 기사단 강화(OSO_24): `fin24`에서 수치 설정 4쪽·비용, 단계별 소급, 기사단 화면 `능력치 수정`(비용·확인·자금 차감·하사관 전환·되돌리기), 치트 능력치·장비 고르기를 확인했다. 알림 3건을 고친 `fin25`에서 문구를 다시 확인했다(`OSO_24_CK_STATS.md` 7절).
  - 전장 지휘 대역: `fin24`에서 숫자 키 대형 고르기·돌격·말 탄 채 끄기 정상, 결과 화면에 대역이 동맹 사상자로 잡힘 → `fin25`에서 고쳐 확인. `fin25`에서 처치 수에 대역이 플레이어 이름의 아군 줄로 찍힘 → `fin26`에서 플레이어 처치로 합침. `fin26` 확인: 처치 수에 대역 줄이 없고 플레이어 줄만 있음, 동맹 사상자 없음, SCRIPT ERROR 0건(대역이 죽인 수가 플레이어 줄에 더해지는 장면은 가려 보지 못함)(`RTC_02_IMPLEMENTATION.md` 4-1·5-1절).
  - 아직 못 본 것: 대역의 얼굴·장비(수백 명 사이에서 가려내지 못함, 복사는 해석기 시험으로 확인).
- **전장 지휘(2026-12-05, 설치본 `build\fin23`, `p23` 저장 없이 게임 확인).** 빌드별로 찾고 고친 것과 확인은 `RTC_02_IMPLEMENTATION.md` 4-1절.
  - `fin23` 들판 전투: F10(0.3초 누름) → 몸이 숨고 `(몸은 숨겨 두었습니다)`, 1 → `고른 대형: Infantry`, F1 두 번 → 덮기 안내 두 번과 'Infantry, 여기서 대기!', F10 → 원래 자리·시점과 처치 수 HUD, 사망 카메라 없음, Tab 퇴각 → 아군 사상자 없음. `rgl_log.txt` SCRIPT ERROR 0건, 세이브 해시 그대로.
  - 그 전 빌드에서 본 것: 카메라 이동·회전·높이·휠·Shift, 오른쪽 끌기, 클릭 이동(고수), V 돌격, B 정지, Backspace 뒤 이어 가기, 조작 설정의 `전장 지휘: …` 12줄과 기본 키, 힌트의 키 이름과 폭.
  - 아직 못 본 것: 마을·은신처·성 안 전투·공성탑 템플릿(해석기 시험만. 사다리 공성 두 판과 들판에서 쓰러진 뒤 끄기는 2026-12-11~12에 봄), `fin23` 설정 화면의 경고 문구 폭(같은 문구를 `fin15`~`fin20`에서 봄).
  - 대역 병사 실험(`fin21`·`fin22`·`probe_decoy`)의 결과는 `RTC_02` 5절. 2026-12-06 대역 전용 병종으로 결정해 넣었다(위).
- **같은 날 함께 고친 것(설치본 `fin15`·`fin16`, `p23` 저장 없이 게임 확인).**
  - 전투 진입 문구: '아군 634명이 적군 22명과 맞서 싸웁니다.'로 바르게 나옴.
  - 치트 화면: `기사단 요새`·`군사 지휘` 제목이 판 안에서 같은 높이.
  - 개인 기사단 장비 상점: 머스킷 9·권총 6·탄환 2(전에는 0), 고유 Claudius 장착 견적(6.6M, 모자란 금액 표시), 탄환 주문(4.98M → 4.62M, 2일), 42갈래(`최상급 몸통 방어구 1/4` 목록 끝 빈칸). 원본 작전실 대화로 여는 상점은 나누지 않은 25갈래라 넘치는 갈래는 비싼 96개만 보인다.
  - OMCS 관계 맞추기: 해석기 시험만. `p23`이 용병·봉신 상태가 아니라 게임 장면은 보지 못했다.
- **최종 검수 뒤 수정(2026-12-05, 설치본 `build\fin12`, `p23` 저장 없이 게임 확인).**
  - 교환 화면의 승급 버튼 중복(FIX_NOTE_9): 교환 계열 모드(1·6·7)에서도 쌍둥이 병종으로 바꾸고, 상대 부대로 넘어간 쌍둥이는 다음 지도 프레임에 모든 부대를 훑어 되돌린다(`1c5c26d`). 게임: 요새 주둔군 교환에서 승급 대상이 하나인 `불사조 약탈자`의 버튼 하나, 승급과 1명 넘기기 뒤 다시 열어도 정상.
  - 개인 기사단 이름 바꾸기(OSO 기사단 관리 → 개인 기사단 → `이름 바꾸기`, 지부 완공 뒤): 기사단·기사·하사관 이름, 이름마다 1~20자. 게임: `Rose Order`·`Rose Knight`로 바꾸자 목록과 장비 개선 줄에 바로 나옴. OMCS에는 개인 기사단을 다루는 화면이 없어 OSO에만 있다.
  - 장비 개선 상점에서 방패·양손 무기·요구 능력치가 있는 장비가 빠지던 문제: 원본 판정 결함(`games` 문서 5절). 게임: 정제된 방패(요구 방패술 5까지), 한손반 및 양손 무기, 최상급 몸통 방어구(요구 근력 30까지)가 나옴.
  - 보급창고(전체 상점 식량 고정)에서 보급 마차가 사라졌던 문제: 2026-11-28 값 0 아이템 제외의 회귀. 500 디나르 고정 값으로 되돌리고 정보창 구매가도 500. 게임: 구매하면 소지금 500 차감, 빈칸 1 감소.
  - 기존 세이브에서 개인 기사단 세력 이름이 `New Order!`로 보이던 문제: 번역 키를 뺀 영향(세력 이름은 세이브에 저장된다). 이름을 정한 적 없는 세이브는 불러올 때 `신 기사단!`으로 맞춘다. 게임: 불러온 직후 기사단 관리 목록에 `신 기사단!`.
  - 확인하지 못한 것: 바꾼 이름이 저장 뒤 다시 불러와도 남는지(병종 이름이 세이브에 저장되는지 미확인. `p23`에 저장하지 않고 빈 칸을 시험 세이브로 채우지 않으므로 보지 못했다), OMCS 군대 병력 넘기기·순찰대 인원 선택 교환 화면의 승급 버튼, 원본 이름 짓기로 이미 이름을 정한 세이브(`players_order_name_set` = 1)의 동작(시험으로만 봄).
- 게임에서 보지 못한 화면·상태는 완료 보고 8절에 있다(마구간·보급창고·무기고가 열린 화면, pandol 세력 관계 4종과 전장 미니맵, 자금 부족 상태, 수치 설정의 뒤쪽 등).
- 시험이 보지 않는 곳 세 가지는 `docs/FEATURES.md` 14절에 있다(DFES 변이 가운데 못 잡는 29개, 프리셋 순찰대의 `oso_ps_opfill`, 치트 `oso_ch_rank`·`oso_ch_state` 일부).
- 묶음 밖 시험 4건(`test_identity`·`test_semantic`·`test_port_items`·`test_port_resources`)은 1~8단계 입력이 있어야 돈다. 2026-12-11 2차 검수에서 넷 다 통과했다(준비 절차는 `tools/wbmerge/README.md`).
- 고치지 않고 둔 세 건은 6절 끝 항목.
- 설치 계획에서 기사단 자원 및 `module.ini` 변경이 나오면 2절 4항과 대조한다. 다른 자원의 등록 누락을 이 절차가 처리하지는 않는다.
- `main`에 들어간 뒤에도 `develop` 직접 커밋 2건(`77febea`, `beb9288`. 모두 문서)은 기록으로 남아 있다(DOC-D19).
- 모드별 옛 남은 일은 보관 문서 5절에 있다. 최종 검수가 다시 판정한 항목은 `docs/final/<단위>/4_RESULT.md`가 우선한다.

## 8. 주의

- 파일 다운로드·게임 폴더 변경은 사용자 확인 뒤에 한다(`CLAUDE.md` 3-3). 게임 파일을 바꾸기 전 게임이 꺼져 있는지 확인한다. `rgl_log.txt`는 게임을 끝낼 때 기록된다. `Stop-Process`로 끝내면 기록되지 않으므로 오류 기록을 볼 때는 `Esc` → `저장하지 않고 종료` → `나가기`로 끝낸다.
- 새 모듈 폴더를 만들지 않는다(사용자 지시: 단일 모듈만. 중간 조립은 `build\`).
- 새 레코드는 각 목록 끝에만 더한다. ID가 위치 기반이라 중간 삽입은 참조와 세이브를 깨뜨린다. 16단계에 레코드를 더하면 17·18단계의 번호가 밀리므로, 문구가 더 필요하면 안 쓰는 레코드를 다시 쓰거나 조건 치환(`{reg?가:나}`)으로 푼다.
- 병종 목록 끝 순서는 `features_layout.json`의 `trp`로 고정이다(2차 검수 수정 빌드 3,385개, 2026-12-12). 부대 틀·지도 트리거도 같은 파일. 새 전역 변수는 Pendor Tweaks 채움 칸(`tweaks_layout.json`의 `pad_vars` 끝)에 둔다(채움 67칸 가운데 남은 것 45, 2026-12-07). 다 쓰면 `base`를 세이브 호환을 따져 다시 정하고 14단계 FIX-4의 기준선과 표식 판 번호를 올린다. 18~20단계는 따로 변수 목록 끝을 채움 칸으로 정해진 번호(DFES 2700, 전장 지휘 2800, 외교 3000, 병사 AI 3100)까지 채운 뒤 더한다. 외교 변수가 3100을 넘으면 22단계가 멈춘다(`sai_patch.BASE`). 병사 AI 변수가 3200을 넘으면 23단계가 멈춘다(`nfr_data.BASE`). NFR 보관 병종·부대 틀은 외교 뒤 목록 끝에 있다. 그래서 전장 지휘·외교 변수를 늘릴 때는 `rtc_patch.VARS`·`dpl_data.VARS` 끝에만 더한다. 전장 지휘 변수는 외교가 시작하는 3000번 앞(`rtc_patch.VAR_END`)까지만 더할 수 있고 2026-12-12 기준 2998번까지 써서 남은 칸은 1이다(넘으면 19단계가 멈춘다. 오버레이 번호는 첫 번호 하나만 변수로 둔다). 외교는 병종 목록 끝(3243~3383)에 새 영웅·예비 영주·보관 병종을 더하므로, 그 뒤 순서를 바꾸면 세이브가 깨진다.
- 쓰이는 슬롯: 병종 슬롯 180~189(Pendor Tweaks)·299·906~909(909는 OSO 정렬), 파티 슬롯 790~792(DFES 거점)·900(OMCS 군대를 만든 시각)·901(OMCS 전투 합류 시각 + 1)·902(OSO 지부 공사에 쓴 보석 수 + 1)·903~905(외교 전령의 명령·대상 거점·끝 시각), UIS 200~386, PCTF 16390까지([구역표](tools/pctf/pctf_const.py)가 기준. 16350은 E_FROM, 16360~16389는 X_MAP, 16390은 동명 확인용 X_PENDING이다. 새 구역은 check_slot_ranges로 재검사한다. 화면 상태 줄의 겹침 번호는 14341 `UI_STATUS_OV`). 전투 동안만 쓰는 슬롯: 에이전트 1210~1215(전장 지휘. 1213 줄 자리 번호 + 1, 1214 그 줄의 한 줄 인원, 1215 대역이 처음 탄 말의 에이전트 번호 + 1), 1300~1311(병사 AI), 1400~1760(전장 지휘 명령 대기열, 플레이어 에이전트만), 1216·1217(부대 카드: 병사의 병종 목록 자리·무장), 1800~3079(부대 카드의 집계, 플레이어 에이전트만), 3099~3104(하단 명령 상태, 플레이어 에이전트만). 실험판(`RTC_PROBE=2`)만 1218~1222와 4200~4400, 팀 100~248(병사 AI). 새 슬롯은 `port_features.slot_usage_text`로 안 쓰는 번호인지 확인하고 `SLOT_RESERVED`에 넣는다.
- 화면에서 원본 스크립트를 부를 때 그 스크립트가 `set_fixed_point_multiplier`를 바꾸는지 본다(PoP `get_item_upgrade_cost_and_time`은 100으로 바꾸고 되돌리지 않는다).
- 화면의 오버레이를 만드는 순서나 개수를 바꿀 때는 이벤트 트리거가 오버레이를 번호 상수로 견주는지 먼저 확인한다.
- PCTF 화면의 버튼 크기는 종류별 단위로 정한다(게임 버튼 50~300 x 30~48, 숫자 상자는 크기를 바꾸지 않는다. `tools/pctf/pctf_ui.py`, `docs/ui/00-ui-principles.md`).
- 게임 글꼴은 한글 완성형 2,350자 + ASCII만 지원한다. `…“”‘’『』—` 등을 쓰지 않는다(`pf_settings.font_ok`).
- 엔진 UI 번역은 언어 `ko`(본체·모듈 `languages\ko`)로 나온다. 언어가 `en`이면 UI 번역 파일은 무시된다. 언어가 `ko`인 동안 한글 글꼴이 없는 다른 모듈을 켜면 UI가 깨지므로 그때는 `language.txt`를 `en`으로 한다.
- 빌드·설치 전에 `git fetch`로 develop에 그 사이 들어온 PR(다른 세션의 작업)을 합치고, 설치 전에 지금 설치본과 빌드를 파일별로 비교한다. 2026-12-08 병사 AI의 sai1·sai3가 PCTF fin42의 `scripts.txt` 수정을 지웠다(`docs/sai/SAI_06_IMPL_COMPLETE.md` 4절). PR 병합과 브랜치 지우기는 한 줄에 잇지 않고 병합 결과(MERGED)를 본 뒤에 지운다(원격 브랜치를 지우면 PR이 닫힌다).
- `chain.py`의 출력 폴더는 Windows 절대 경로로 준다(`/`가 든 상대 경로는 `mklink /J`가 실패한다).
- Bash heredoc 안의 Python으로 Windows 경로를 쓰면 `\f`·`\b`·`\t`가 제어 문자로 저장된다. 백슬래시가 든 글은 파일로 써서 돌린다.
- Git Bash에서 `python - <<EOF`는 Windows 스토어 스텁이 떠서 아무 일도 하지 않고 종료 코드 0으로 끝난다. `py -I -X utf8 - <<EOF`도 표준 입력을 읽지 못하고 대화형 Python이 떠서 시간 초과로 남는다. 스크립트는 파일로 써서 `py -I -X utf8 <파일>`로 돌리고 출력이 찍혔는지 본다. `git merge … -F -`는 `could not read file '-'`로 실패하므로 병합 메시지는 파일로 준다(`git commit -F -`는 된다). 메시지 파일을 Bash `printf`·`echo`로 만들면 `\f` 등이 제어 문자로 바뀌므로 파일 쓰기 도구로 만든다.
- PowerShell 변수·함수 이름은 대소문자 구분이 없다(`$A`/`$a` 충돌, 함수 `Py`가 `py` 명령을 가림).
- 수치 설정 화면의 `기본값` 확인을 누르면 모든 세이브 공용 `osoconfig.json`이 다시 쓰인다. 시험 중에는 누르지 않는다. 값을 하나만 바꿔도 파일이 통째로 다시 쓰이고 파일에 없던 키가 기본값으로 더해진다(2026-12-05에 152 → 156키. 있던 값은 그대로). 게임 전후 해시 비교에서 이 파일만 달라지는 것은 정상이다.
- PoP 원본 화면 `prsnt_set_vassal_title`은 이벤트 트리거가 오버레이를 만든 순서로 가린다. 버튼을 더할 때는 원본 버튼 뒤에 만들고 이벤트 분기도 뒤에 더한다(`pf_settings.restyle_vassal_title`).
- 게임은 실행 파일로 직접 띄워도 창이 뜨기까지 1분 가까이 걸린다. 창이 없다고 바로 꺼졌다거나 Steam이 꺼져 있다고 판정하지 않는다. 화면 조작 허락은 한 세션에서 한 번만 청하고, 청하기 전에 볼 것을 다 모은다.
- 원격 게임 확인: 게임은 런처 없이 1절 기준점의 실행 파일 명령으로 바로 띄우고, 뜬 뒤 게임 창(`mb_warband_wse2_x64.exe`)만 조작 허락을 받는다(런처를 거치면 런처와 게임 창을 따로 허락받아야 한다). 요새 `잠시 휴식`은 마우스를 1초 넘게 눌렀다 떼야 끊긴다. 스페이스는 시간을 빨리 돌린다. 다른 앱이 앞에 오면 클릭이 막힌다. 3D 장면은 원격 조작으로 인물 찾기가 어렵다. 게임을 끄면 화면 조작도 끝낸다. 게임 창의 조작 허락 이름은 `mb_warband_wse2_x64.exe`이고 허락 뒤 `Mb_warband_wse2_x64`로 연다. 클릭이 '바탕 화면이 앞'이라며 막히면 창 제목 줄을 한 번 눌러 앞으로 가져온다. 메뉴는 버튼을 누를 때 넘어가므로 마우스를 떼기 전에 다음 화면의 같은 자리에 무엇이 있는지 본다. `게임 불러오기`를 누른 뒤 같은 자리에서 떼자 그 자리의 세이브 칸이 바로 불러와진 일이 있다(2026-12-05). 누른 뒤 빈 곳으로 옮기고 뗀다. 전투 중 화면에 키를 줄 때는 `hold_key`로 0.3초쯤 누른다(게임 키 확인 `game_key_clicked`는 길이 0인 누름을 놓친다). 전투 전 대화의 '계속'은 마우스를 0.3초 눌렀다 뗀다(그냥 클릭은 안 먹었다). 관리자 권한 창(작업 관리자)은 화면 조작 때 숨겨지지 않아 게임 화면 가운데를 가린다. 사용자 창이라 닫지 않고, 가려진 곳은 게임 창을 줄여 확대 캡처로 본 뒤 조작은 다시 최대화해서 한다(줄인 창에서는 클릭 위치가 맞지 않는다). 2026-12-06: 메인 메뉴의 `게임 불러오기`는 뗄 때 눌려서, 누른 채 벗어나면 취소된다. 그냥 클릭하고 불러오기 화면이 뜨면 마우스를 빈 곳으로 옮긴다. 지도에서는 마우스가 화면 가장자리에 있으면 지도가 계속 굴러가고, 도시 위를 누르면 들어간다(Tab으로 나와 `떠난다`). 전투 결과 화면에서는 창 닫기가 듣지 않아, 저장하지 않는 확인용 실행은 프로세스를 끝내고 세이브 해시로 저장되지 않았음을 확인한다. 전투는 내 부대 곁의 적대 부대에 붙으면 시작된다(말레온 근처에서 살레온 군대가 먼저 공격해 왔다).
- 전투 트리거가 `key_clicked`로 화면을 열면 그 프레임에 그 화면의 매 프레임 트리거(-61)도 돌아 같은 키 눌림을 본다. 같은 키로 닫는 화면은 연 뒤 잠시 그 키를 무시한다(`rtc_patch.ARM_FRAMES`, 3프레임).
- `chain.py`는 게임 모듈 폴더의 `module.ini`·`languages`를 첫 상태로 받는다(en은 오버레이가 덮고 ko는 13단계가 다시 만든다). `module_controls*.ini`는 받지 않고 19단계가 새로 쓴다. 전체 빌드가 아닌 길로 설치본 폴더를 19단계 입력으로 줄 때만 `rtc_patch`가 앞서 설치한 자기 출력(`module_controls_template.ini`·`ui.csv` 끝 줄)을 받아들인다. 그런 파일을 손으로 바꾸면 그 입력으로는 거부한다.
- 전장 지휘의 대역 병사는 2026-12-06부터 기본으로 들어간다. 환경 변수 `RTC_DECOY=0`을 둔 셸에서 체인을 돌리면 빠지므로(병종 1개가 줄어 20단계가 '19단계 출력이 아니다'로 멈춘다. 대역 없는 출력은 19단계와 그 시험만 따로 볼 때 쓴다) 평소 빌드에서는 그 변수가 없는지 본다.
- pandol 이식의 주의(대화 상태 `pf_dlg_<번호>`, 같은 이름 빠른 문자열, 전용 세력 대체, 처음 보는 영웅의 대화, 시험용 임시 메뉴, 새 영웅의 소지품)는 보관 문서 6절의 마지막 여섯 항목과 `tools/wbmerge/README.md`에 있다.
- 배너로드 이식은 별도 저장소 `E:\Toybox's\MB2B Toybox`에서 한다. `docs/bannerlord/`는 원본 보관이다.

## 9. 문서 지도

| 찾는 것 | 문서 |
| --- | --- |
| 규칙, 작업 절차 | `CLAUDE.md`, `docs/task-workflow.md` 등 `docs/`의 절차 문서 |
| 게임의 사실(빌드, 경로, 모드 방식, 알려진 문제) | `games/mount-blade-warband.md` |
| 기능 정의(무엇이 있고 어떻게 쓰는지) | `docs/FEATURES.md` |
| 최종 검수의 지적·수정·재확인·완료 보고 | `docs/final/README.md`, `docs/final/COMPLETION.md`, 화면 규칙 `docs/final/10_design/RULES.md` |
| 2차 최종 검수(2026-12-11~12) | `docs/final2/03_COMPLETE.md`(결과), `02_PROGRESS.md`(기록), `fix/`(지시서·보고서), `work/RULES2.md`(화면 규칙 R1~R23), `work/G6_STATUS.md`(게임에서 본 것과 안 본 것) |
| 모드별 설계와 구현 기록 | 1절 표의 '문서' 칸 |
| 2026-12 전체 재검수 | `docs/review/README.md` |
| 2026-12-03까지의 인계 기록 | `docs/archive/HANDOFF_2026-12-03.md` |
| 겪은 문제를 증상으로 찾기(빌드·설치·시험·세이브·엔진·화면·모드별·작업 환경) | `docs/TROUBLESHOOTING.md` |
| 조사·설치·문제 해결 정리 문서 | `reports/` |
| 외교와 DFES 세력 규칙·새 영웅·예비 영주 | `docs/dpl/README.md`(결정과 설계), `docs/dpl/DPL_02_LOG.md`(구현·시험·게임 확인) |
| 전장 지휘 | [작업 문서 목록](docs/rtc/README.md) · [기본 구현](docs/rtc/RTC_02_IMPLEMENTATION.md) · [부대 편성 설계](docs/rtc/RTC_03_UNITS_PLAN.md) · [수정 전 실게임](docs/rtc/RTC_05_INGAME.md) · [카드와 선택](docs/rtc/RTC_07_HUD.md) · [하단 명령·휠·복구](docs/rtc/RTC_08_ORDERS.md) |
| 계획만 있고 구현하지 않은 것 | `docs/pctf-unsupported-features-plan.md`(PCTF 미지원 기능 검토안) |
| PCTF 기사단 군단 18개 | `docs/pctf-order-legions-plan.md`(생성기·결과·파일 자리 30개·시험·게임 확인) |
| 병사 AI 개선 | `docs/sai/`(조사·결정 `SAI_00`~`03`, 구현 `SAI_04`~`06`) |
| 중립 국가 지위와 모집 | `docs/nfr/`(시작·결정 `README.md`, 병종 조사 `NFR_00`, 설계 `NFR_01`, 계획 `NFR_PLAN.md`, 진행 `NFR_02`, 완결 `NFR_03`) |
| 공성전 맵 교체 | `docs/psos/`(시작·결정 `PSOS_00`, 적용 범위·배정표 `PSOS_01`, 진행 `PSOS_02`, 종료·다음 단계 `PSOS_03`, 구현 시작·진행·종료 `PSOS_04`~`PSOS_06`, 근거 `evidence/`) |
| 기사단 깃발 | [계획](<docs/order_banners/Warband 기사단 깃발 작업 계획 정리 (순찰대·플레이어·요새).md>) · [진행과 복구](<docs/order_banners/Warband 기사단 깃발 진행 정리 (기준선·추가 검토).md>) · [시험](<docs/order_banners/Warband 기사단 깃발 테스트 정리 (자격·표시·복구).md>) · [시안](docs/order_banners/preview/index.html) |
| 끝난 작업 계획 | `docs/ptw-build-time-plan.md`(Pendor Tweaks 건설 시간, 2026-11-29 완료) |
| 배너로드 이식 원본 보관 | `docs/bannerlord/`(작업은 `E:\Toybox's\MB2B Toybox`) |
