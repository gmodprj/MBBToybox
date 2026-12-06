# Mount & Blade Warband PoP 장비 모드 추가 후보 정리 (넥서스·OSP·이식 방안)

Dec 06, 2026 · @claude

넥서스 모드 Warband 게임판의 Models and Textures(376개)·Modders Resources(21개) 분류와 `OSP`·`armor`·`weapons`·`pendor` 검색 결과를 추천 수 순으로 훑었습니다. 그중 장비 관련 모드 36개를 페이지에서 직접 확인했고, 후보 30개(표)와 제외 6개로 나눴습니다. 가장 넣기 쉬운 후보는 PoP 3.7용 아이템 정의가 함께 들어 있는 OhagiArmorsPack(아이템 300개 이상)과 `item_kinds1.txt`를 동봉한 Adonnay 무기 팩 2종입니다. 다만 PoP 원본이 이미 여러 OSP 팩(Spak, Adonnay, Baraban, xenoargh(Mackie), Fred, narf, SSH)을 자기 BRF에 합쳐 두었기 때문에, 어느 팩이든 먼저 이름 중복을 검사해야 합니다.

## 기준 정보

| 항목 | 내용 |
| --- | --- |
| 게임 | Mount & Blade: Warband 1.174 (Steam) |
| 실행기 | WSE2 x64 (싱글 전용) |
| 기반 모듈 | Prophesy of Pendor 3.9.5 (`module_version = 3950`) + 통합 모듈 `Prophesy of Pendor Complete`(Al-Aziz 1.5, Immersive Pendor 0.45b, Pendor Enhanced Tweaks, pandol 아이템 이관 약 2,835개) |
| 기준일 | 2026-12-06 (내려받기·추천 수, 갱신일은 이날 넥서스 페이지에서 본 값) |
| 범위 | 넥서스 `mbwarband` 게임판의 장비(무기·방어구·말·장비 텍스처) 모드. 얼굴·머리·누드·지도·장면·UI 모드는 뺐습니다. TaleWorlds 포럼 OSP 목록과 ModDB는 이번에 열지 않았습니다(미확인) |
| 선정 기준 | (1) 중세·판타지 분위기, (2) 재사용 허락이 분명한지(OSP 표기, Permissions 항목), (3) 이 저장소의 빌드 방식(컴파일 txt 수준 이식)으로 넣을 수 있는지, (4) 추천 수 |
| 수집 방법 | 사용자 웨일 브라우저(로그인 상태)로 각 모드 페이지의 설명·Permissions·Files 탭을 읽기만 했습니다. 파일은 내려받지 않았습니다. "Preview file contents"는 "Content could not be loaded"로 열리지 않아 압축 안의 파일 목록은 확인하지 못했습니다 |

표 읽는 법은 아래와 같습니다.

- **다운로드**: 모드 페이지의 Total DLs / 추천(Endorsements)입니다.
- **형식**은 설명에서 확인한 것만 적었습니다.
  - `자원`: BRF와 텍스처만 있고 아이템 정의는 없습니다.
  - `자원+txt`: 컴파일된 `item_kinds1.txt` 또는 그 줄이 함께 들어 있습니다.
  - `교체`: Native 자원을 같은 이름으로 덮어씁니다.
- **허락**: 설명에 작성자가 쓴 문구와 넥서스 Permissions 칸을 따로 적었습니다.
  - 2010~2013년에 옮겨 온 옛 모드는 Permissions 칸이 기본값("허락 필요")인데 설명에는 "OSP, 자유 사용"이라고 적힌 경우가 많습니다. 이런 경우는 두 값을 모두 적었습니다.
  - 넥서스 칸 약어: `업로드 금지`, `자산=허락 필요`, `자산=자유`, `칸 없음`(Permissions 항목이 비어 있음).
- **판정**:
  - `추천`: 바로 이식을 검토할 만합니다.
  - `조건부`: 중복 검사나 허락 확인이 먼저 필요합니다.
  - `보류`: 가치가 낮거나 위험합니다.
  - `이미 있음`: PoP·통합 모듈에 일부가 이미 들어 있을 가능성이 높습니다.

PoP 원본에 이미 들어 있을 가능성은 로컬 파일로 확인했습니다. 통합 모듈의 `module.ini`에 `#load_mod_resource = Baraban_osp_PoP3`, `Adonnay_osp_PoP3`, `fred_OSP_PoP3`, `xenoargh_osp_PoP3`, `spak_PoP3`, `narf_osp_PoP3`, `SSH_huscarl_armour`, `spak_items`가 **주석 처리된 채** 남아 있습니다(389~500행). 그런데 이 이름의 BRF는 모듈 `Resource`에도 `CommonRes`에도 없습니다. 반면 `Textures`에는 `pino_*`, `spak_*` 텍스처가 있습니다. 그래서 PoP 개발진이 이 OSP 팩들을 `pop_*.brf`로 합쳤다고 봅니다. 어느 메시가 들어갔는지는 확인하지 못했습니다(미확인).

## 카테고리별 후보

### 무기

| 모드 | 버전 | 다운로드 | 내용 | 형식 | 허락 | 판정 |
| --- | --- | --- | --- | --- | --- | --- |
| [Mackie's OSP Weapons Pack](https://www.nexusmods.com/mbwarband/mods/2835) | 2.0 (2011-12-07) | 6.1천 / 332 | 역사 고증형부터 판타지형까지 무기 42개(Mackie 모델링, xenoargh 편집·도색) | 자원(아이템 정의 미확인) | 설명: OSP, Mackie 크레딧 요청 / 넥서스: 업로드 금지, 자산=허락 필요 | **이미 있음**(PoP `xenoargh_osp_PoP3` 주석). 중복을 뺀 나머지만 조건부 |
| [Adonnays Classical Weaponry](https://www.nexusmods.com/mbwarband/mods/3271) | 표기 없음 (2011-09-27) | 1.9천 / 95 | Adonnay의 고전풍 도검. 업로더가 원작자 허락을 받아 게시 | **자원+txt**(`item_kinds1.txt`, `item_kinds1_native_1143.txt`) | 설명: 원작자 허락으로 게시(재사용 조건은 안 적음) / 넥서스: 업로드 금지, 자산=허락 필요 | **이미 있음**(PoP `Adonnay_osp_PoP3` 주석). 조건부 |
| [Adonnays Elven Weaponry](https://www.nexusmods.com/mbwarband/mods/2568) | 표기 없음 (2011-03-15) | 754 / 62 | 엘프풍 무기. Native에 `item_kinds1.txt`와 `module.ini`를 덮어쓰는 설치 방식 | **자원+txt** | Classical과 같음 | **추천**(Noldor 등 엘프풍 세력에 맞음, 중복 검사 필요) |
| [Dark Ages OSP](https://www.nexusmods.com/mbwarband/mods/3955) | .160 (2018-02-17) | 1.7천 / 92 | 5~11세기 무기류 | 미확인 | 설명: 제목에 OSP / 넥서스: 칸 없음 | 조건부(Fierdsvain 등 노르드풍 세력용) |
| [Life Eriksons Native Weapons Replacement](https://www.nexusmods.com/mbwarband/mods/3706) | 1.0 (2012-06-21) | 1.3천 / 62 | 서유럽 도검 고화질 교체(Native 호환) | 교체 | 설명: 크레딧만 달면 자기 모드에 통합해도 됨 / 넥서스: 업로드 금지, 자산=자유 | 보류(PoP가 고친 `wb_weapons`를 덮어쓸 위험) |
| [Retex Weapons](https://www.nexusmods.com/mbwarband/mods/5816) | 1.0 (2013-07-30) | 3.8천 / 202 | 판타지풍 무기 텍스처 교체 | 교체(미확인) | 넥서스: 칸 없음, 설명에 조건 없음(미확인) | 보류 |

### 방어구

| 모드 | 버전 | 다운로드 | 내용 | 형식 | 허락 | 판정 |
| --- | --- | --- | --- | --- | --- | --- |
| [OhagiArmorsPack](https://www.nexusmods.com/mbwarband/mods/6103) | 1.04 (2016-10-25) | 1.7천 / 73 | 아이템 300개 이상(주로 몸 갑옷, 칼집 포함). 본 파일 303.4MB, 별도 "PoP Adaptation files for Prophesy of Pendor 3.7063" 194.2MB. 텍스처 2048 확대·범프·스펙큘러·LOD 추가 | **자원+txt**(PoP 3.7063용 적응 파일. 내용 미확인) | 넥서스: 칸 없음. 원 모티프는 maw's Armor Pack이라고 밝힘(그 팩의 허락은 미확인) | **추천**(가장 큰 PoP 전용 장비 팩. 라이선스·용량은 조건) |
| [15th Century 'Englyshe' Plate Armour Pack](https://www.nexusmods.com/mbwarband/mods/5977) | 1.02 (2015-01-28) | 3.5천 / 205 | 15세기 잉글랜드식 판금, 하운스컬 바시넷, 샐릿(잉글랜드·이탈리아판), 케틀햇, 마상시합 투구. 문장 갑옷 추가 방법 포함 | 자원(+지침) | 설명: A2K·Narf의 OSP 기반, 크레딧 조건. A2K는 **PoP 전용 작업은 넣지 않는 조건**으로 허락 / 넥서스: 칸 없음 | **이미 있음**(PoP `Baraban_osp_PoP3` 주석, 작성자 Baraban). 조건부 |
| [Men_at_Arms v2.0](https://www.nexusmods.com/mbwarband/mods/6129) | 2.1 (2016-09-22) | 4.8천 / 219 | 14~15세기 보병·궁병용 브리건딘, 아케톤, 사슬 갑옷, 팔·다리 부품. 조합식 메시, 폴리곤이 많다는 경고 | 자원 | 설명: OSP 아이템 팩 / 넥서스: 칸 없음 | 조건부(Ravenstern·Sarleon 보병용) |
| [Late Medieval Helmets V2](https://www.nexusmods.com/mbwarband/mods/3839) | 2.0 (2013-01-15) | 3.3천 / 123 | 1300~1500년 서유럽 투구(V2에서 변형 10개 추가) | 자원(아이템 줄은 직접 작성하라는 안내) | 설명: 조건 없음 / 넥서스: 업로드 금지, 자산=허락 필요 | 조건부(허락 확인) |
| [Historic Lords Project Vol 1 and 2](https://www.nexusmods.com/mbwarband/mods/3932) | Vol2 (2013-03-28) | 5.5천 / 175 | 실존 중세 영주(사자왕 리처드, 윌리엄 마셜 등)의 갑옷·무기 재현 | 미확인 | 설명: OSP로 낼 계획이라고 적음 / 넥서스: 업로드 금지, 자산=허락 필요 | 보류(실존 문장이 Pendor 세계관과 안 맞음) |
| [Pino's Armors Pack](https://www.nexusmods.com/mbwarband/mods/2834) | 1.2 (2011-05-02) | 1.8천 / 101 | 11~12세기 가죽·패딩·링메일·호버크·비늘 갑옷. BRF 5개 | **자원+txt**(itemkinds1 데이터 동봉, 작성자도 검증 안 함) | 설명: OSP, 허락 불필요, 크레딧 선택. 일부 텍스처는 Nertea 허락 대기·Europe1200 자원 사용 / 넥서스: 업로드 금지, 자산=허락 필요 | **이미 있음**(PoP `Textures`에 `pino_*` 존재). 중복을 뺀 나머지만 조건부 |
| [Pino Armors Pack - Volume 2](https://www.nexusmods.com/mbwarband/mods/2864) | 1.4 (2011-05-13) | 793 / 60 | 농민·거친 갑옷·띠가죽 세트(텍스처 중심), BRF 1개 | 자원+txt(ItemKinds 제공) | Vol 1과 같은 계열(설명 앞부분만 확인) | 조건부 |
| [SacredStoneHead's Nordic Armor Set](https://www.nexusmods.com/mbwarband/mods/5916) | 1.00 (2014-07-16) | 2.6천 / 169 | 노르드풍 코트 오브 플레이트(모피 유무), 투구, 정강이 받이 | 자원(미확인) | 넥서스: 칸 없음, 설명에 조건 없음(미확인) | 조건부(Fierdsvain용. PoP에는 같은 작성자의 `SSH_huscarl_armour`가 이미 있음) |
| [Eastern armor OSP](https://www.nexusmods.com/mbwarband/mods/2058) | 1.5 (2011-06-01) | 1.3천 / 87 | 동방풍 황동 갑옷·투구·장화·장갑·방패, 장식 원형 방패, 동방 말, 낙타. 추가 방법 동봉 | 자원(+지침) | 설명: **허락 없이 써도 됨**, 크레딧 권장 / 넥서스: 업로드 금지, 자산=허락 필요 | **추천**(D'Shar 등 동방 세력용) |
| [Fred's Combined Armours](https://www.nexusmods.com/mbwarband/mods/6293) | 1.01 (2019-06-23) | 2.0천 / 71 | Native 텍스처만 다시 쓰는 조합 갑옷 OSP. 기본 메시 포함 | 자원(새 텍스처 없음) | 설명: OSP, 모더용 자원 / 넥서스: 업로드 금지, 자산=자유 | 추천(용량 부담 거의 없음). PoP `fred_OSP_PoP3`와 같은 팩인지는 미확인 |
| [Red Serf's Open Source Armors](https://www.nexusmods.com/mbwarband/mods/6783) | 1.1 (2026-06-15) | 247 / 3 | Native 메시와 UV 조정만으로 만든 갑옷 170개. `module_items` 항목은 아직 없음 | 자원(새 텍스처 거의 없음) | 설명: 원작 부분은 작성자가 허락함. Fred OSP에서 파생된 부분은 그 OSP 조건을 따름 / 넥서스: 업로드 금지, 수정=크레딧, 자산=자유 | **추천**(아이템 정의를 직접 써야 함) |
| [topfhelm_itempack](https://www.nexusmods.com/mbwarband/mods/5853) | 1.4 (2013-12-21) | 1.6천 / 91 | 투구 14개, 서코트 5개 | 미확인 | 넥서스: 칸 없음(미확인) | 조건부(허락 확인) |
| [heraldic_armors_zagibu](https://www.nexusmods.com/mbwarband/mods/3711) | 1.0 (2012-06-25) | 910 / 52 | 문장 갑옷(문장은 앞면에만 표시) | 미확인 | 넥서스: 업로드 금지, 자산=허락 필요 | 보류(PoP에 문장 갑옷이 이미 많음) |
| [Bram Knol's Despair Armors](https://www.nexusmods.com/mbwarband/mods/5914) | 1.0 (2014-06-29) | 4.6천 / 330 | 단편 판타지 영화 DESPAIR의 제국 장군 갑옷 1세트(수작업 모델·텍스처) | 자원 | 설명: **허락 없이 다른 모드에 쓰지 말 것** | 보류(개인 사용만 가능, 통합 빌드에 넣으려면 작성자 허락 필요) |
| [fantasy_armor_set](https://www.nexusmods.com/mbwarband/mods/5927) | 0 (2014-08-19) | 1.5천 / 85 | 판타지 갑옷 세트 + 검·창·방패·양날 도끼 | 자원 | 넥서스: 칸 없음(미확인) | 조건부(허락 확인) |

### 말·마구

| 모드 | 버전 | 다운로드 | 내용 | 형식 | 허락 | 판정 |
| --- | --- | --- | --- | --- | --- | --- |
| [28 OSP war horses](https://www.nexusmods.com/mbwarband/mods/3854) | 1 (2012-11-20) | 1.5천 / 82 | 군마 28종. BRF `ak_salami`와 `item_kinds1.txt`에 붙일 아이템 줄 제공 | **자원+txt**(아이템 줄) | 설명: 제목에 OSP, 조건 문구 없음 / 넥서스: 칸 없음 | **추천** |
| [New horses pack 2](https://www.nexusmods.com/mbwarband/mods/5807) | 1.1 (2013-07-29) | 1.8천 / 90 | 설명은 제목뿐이고 내용은 미확인 | 미확인 | 넥서스: 칸 없음 | 보류(정보 부족) |
| [Storm-sister PoP horse](https://www.nexusmods.com/mbwarband/mods/6216) | 0.1 (2018-03-20) | 1.8천 / 68 | PoP용 말 1종(파일명 "Kraken horse", 417KB). 설명은 한 줄뿐 | 미확인 | 넥서스: 업로드 금지, 자산=허락 필요 | 보류(정보 부족) |

[Eastern armor OSP](https://www.nexusmods.com/mbwarband/mods/2058)(동방 말·낙타)와 [OSP Itempack](https://www.nexusmods.com/mbwarband/mods/3850)(말 포함)에도 말이 들어 있습니다.

### 종합 장비 팩

| 모드 | 버전 | 다운로드 | 내용 | 형식 | 허락 | 판정 |
| --- | --- | --- | --- | --- | --- | --- |
| [OSP Spak_Items](https://www.nexusmods.com/mbwarband/mods/1783) | 22.12.2018 (2018-12-22) | 1.2만 / 665 | 갑옷·활·화살·방패·말·무기·건물. 최신 파일(93.2MB)은 마을 집 교체, 물레방아, 탑, 해골 등 장면 소품 위주 | 자원(미확인) | 넥서스: 업로드·수정=크레딧, 자산=자유 | **이미 있음**(PoP `spak_PoP3`·`spak_items` 주석, `spak_*` 텍스처 존재). 중복을 뺀 나머지만 조건부 |
| [OSP Itempack](https://www.nexusmods.com/mbwarband/mods/3850) | 1 (2012-11-16) | 1.1만 / 535 | 새 갑옷·말·투구·무기(26.3MB). Pino·Wanderer OSP 텍스처 일부 사용. 말 노멀맵 없음 | 자원(미확인) | 설명: **OSP, 자유 사용, 허락·크레딧 불필요** / 넥서스: 칸 없음 | 추천(차순위) |
| [OSP Mix items](https://www.nexusmods.com/mbwarband/mods/5818) | 1.0 (2013-08-12) | 5.1천 / 292 | 서코트·무기·기타, 대체 UI·얼굴(39.7MB). 같은 작성자(akosmo) | 자원(미확인) | 설명: 제목에 OSP / 넥서스: 칸 없음 | 조건부(장비 부분만) |
| [OSP Warband Item Variants](https://www.nexusmods.com/mbwarband/mods/1876) | 1.6 (2010-07-09) | 1.4천 / 80 | Native 갑옷·투구·장갑·옷의 색 변형 529개와 메시 일부 수정 | 자원 | 설명: **허락 없이 자유 사용**, 크레딧 요청 / 넥서스: 업로드 금지, 자산=허락 필요 | 조건부(Native 기반이라 PoP 분위기 차이는 적지만 새로움도 적음) |

### 텍스처·외형

| 모드 | 버전 | 다운로드 | 내용 | 형식 | 허락 | 판정 |
| --- | --- | --- | --- | --- | --- | --- |
| [Reworked Textures](https://www.nexusmods.com/mbwarband/mods/6399) | 3.7.8-Beta (2022-05-13) | 3.7천 / 138 | Native의 UI·피부·갑옷·방패·옷·말·집·지면·벽·입자 텍스처 교체(300.4MB) | 교체 | 넥서스: 업로드 금지, 자산=허락 필요 | 보류(PoP Optimized Textures 3.5와 같은 `wb_*` 텍스처를 덮어쓸 수 있음. 개인 적용만) |
| [Retexture Pack](https://www.nexusmods.com/mbwarband/mods/6297) | 0.1.3 (2019-08-02) | 1.8천 / 82 | Native 재텍스처. 다른 모드 자원과 "인터넷에서 가져온 텍스처" 포함 | 교체 | 넥서스: 크레딧, 자산=자유. 다만 원 출처가 불분명함 | 보류(라이선스 위험) |

### 제외(조사했지만 넣지 않음)

| 모드 | 버전 | 다운로드 | 내용 | 형식 | 허락 | 판정 |
| --- | --- | --- | --- | --- | --- | --- |
| [Witcher 2 Style Heavy Plate](https://www.nexusmods.com/mbwarband/mods/6135) | 1.00 (2016-10-15) | 2.2천 / 99 | 스카이림으로 옮긴 위처 2 판금 갑옷을 다시 Warband로 옮긴 것 | 자원 | 다른 게임 IP의 파생물 | 제외(3-2 저작권 위험) |
| [9999 man items](https://www.nexusmods.com/mbwarband/mods/6259) | 1 (2019-08-05) | 3.9천 / 137 | 능력치 9999 아이템(재미용) | txt 교체 | 넥서스: 업로드 금지, 자산=허락 필요 | 제외(치트성이라 PoP 분위기와 안 맞음) |
| [More Arrows, Bolts and Thrown](https://www.nexusmods.com/mbwarband/mods/1782) | 1.0 (2010-04-11) | 3.1천 / 76 | Native 화살·볼트·투척 수량만 바꾼 `item_kinds1.txt` | txt 교체 | 넥서스: 업로드 금지 | 제외(새 자원 없음, 수치 트윅) |
| [16th century plate armor](https://www.nexusmods.com/mbwarband/mods/2205) | 1.0 (2010-08-23) | 1.4천 / 61 | 16세기 판금 갑옷·투구. 작성자가 어깨 리깅 오류를 밝힘 | 자원 | 넥서스: 업로드 금지, 자산=허락 필요 | 제외(알려진 오류) |

이 밖에 Gold and Steel(여성 투구 2개), Valyrian Weapons(A World of Ice and Fire 전용 수치 수정)도 봤지만 장비 자원 가치가 낮아 표에서 뺐습니다.

## 이식 방안 검토

### 공통 — 이 저장소 도구로 되는 범위

| 형식 | 이식 방법 | 손이 가는 정도 |
| --- | --- | --- |
| 자원+txt(컴파일 `item_kinds1.txt` 있음) | 팩의 txt를 출발 모듈로 삼아 `port_items.py --src <팩 폴더> --list <아이템 id csv>` → `port_resources.py --suffix 3`으로 쓰는 메시·재질·텍스처만 새 BRF로 추출 | 낮음. 출발 폴더에 `module.ini`(리소스 목록)와 다른 txt가 필요한지 먼저 확인해야 함. Native 1.143 형식 txt라면 PoP 형식과 필드 수가 맞는지 확인 |
| 자원(BRF+텍스처만) | 아이템 정의를 직접 씀. 비슷한 PoP 아이템 줄을 복사하고 메시 이름·값·수치만 바꾸는 작은 생성기를 두고, 그 결과로 임시 출발 모듈을 만든 뒤 위 흐름을 탐 | 중간. 수치 균형은 Al-Aziz·PoP 분포에 맞춰야 함 |
| 교체(같은 이름 덮어쓰기) | 이식 대상이 아님. 덮어쓰기로만 적용됨 | 통합 빌드에는 맞지 않음 |
| 모듈 시스템 `.py`만 있음 | 이번 후보 중에는 없음. 있다면 `module_items.py` 항목을 손으로 txt 줄로 바꿔야 함 | 높음 |

`port_resources.py`는 출력 BRF 이름이 `pandol_port_mat`·`pandol_port_meshes`로 고정되어 있고, 추가 이식용 `--suffix` 옵션이 있습니다. 통합 모듈에는 이미 `pandol_port_mat.brf`, `pandol_port_mat2.brf`, `pandol_port_meshes.brf`, `pandol_port_meshes2.brf`가 있으므로, 새 이식은 `--suffix 3`처럼 겹치지 않는 값을 줘야 기존 파일을 덮어쓰지 않습니다.

### 추천 상위 5개

| 순위 | 모드 | 넣는 방법 | 아이템 수 | 노출 제안 | 위험 |
| --- | --- | --- | --- | --- | --- |
| 1 | [OhagiArmorsPack](https://www.nexusmods.com/mbwarband/mods/6103) | "PoP Adaptation files"(PoP 3.7063용)의 `item_kinds1.txt`를 출발 모듈로 `port_items.py`에 넣고, 통합 모듈에 없는 이름만 목록으로 뽑아 이식. 자원은 `port_resources.py --suffix 3` | 300개 이상(페이지 표기). 이 중 새 아이템 수는 미확인 | `--keep-merchandise`로 상점 판매 유지, 기사단·영주 상점 위주. 병종 배치는 Immersive 병종 우선 정책 때문에 별도 작업 | 텍스처가 크고(본 파일 303.4MB + 적응 파일 194.2MB), 2048 텍스처라 불러오는 시간과 VRAM 부담이 있음. PoP 3.7 기준 아이템이라 3.9.5 이름과 겹칠 수 있음. 원 모티프(maw's Armor Pack)의 허락이 미확인 |
| 2 | [Adonnays Elven Weaponry](https://www.nexusmods.com/mbwarband/mods/2568) (+[Classical Weaponry](https://www.nexusmods.com/mbwarband/mods/3271)) | 동봉한 `item_kinds1.txt`를 출발 모듈로 `port_items.py` 실행 | 미확인(파일 미열람) | 엘프풍은 Noldor 관련 상점·전리품, 고전풍은 Empire 상점 | PoP가 `Adonnay_osp_PoP3`를 이미 합쳤을 가능성이 있어 메시 이름 중복 검사가 필수. Native 1.143 형식 txt라 필드를 확인해야 함. 넥서스 칸은 "자산=허락 필요" |
| 3 | [Eastern armor OSP](https://www.nexusmods.com/mbwarband/mods/2058) | BRF+텍스처를 임시 출발 모듈에 넣고, 동봉 지침의 아이템 줄(또는 생성기로 쓴 줄)로 `port_items.py` → `port_resources.py` | 미확인 | D'Shar 등 동방 세력 도시 상점, 동방 말·낙타는 말 상인 | 작성자 설명은 자유 사용이지만 넥서스 칸은 기본값(허락 필요). 낙타 원본 메시는 xenoargh 작업이라 크레딧이 필요함 |
| 4 | [28 OSP war horses](https://www.nexusmods.com/mbwarband/mods/3854) | 동봉 아이템 줄을 PoP `item_kinds1.txt` 형식으로 맞춰 임시 출발 모듈 → `port_items.py` → `port_resources.py`(`ak_salami` BRF에서 필요한 메시만 추출) | 28 | 도시 말 상인, 기사단 말(Charger 계열) 대체 후보 | 말 능력치를 PoP 말 분포(Al-Aziz 포함)에 맞춰야 함. 허락 문구가 제목의 "OSP"뿐임 |
| 5 | [Red Serf's Open Source Armors](https://www.nexusmods.com/mbwarband/mods/6783) (+[Fred's Combined Armours](https://www.nexusmods.com/mbwarband/mods/6293)) | `module_items` 항목이 없으므로 아이템 정의를 생성기로 씀 → 임시 출발 모듈 → 두 도구 | 170(Red Serf) + 미확인(Fred) | 하급·중급 병사 갑옷 다양화. 우선 상점·전리품에만 노출 | Native 메시를 쓰므로 PoP의 `wb_armors`(PoP가 고친 판)와 메시 이름이 겹치면 PoP 쪽 메시가 보일 수 있음. 아이템 수치는 전부 새로 정해야 함 |

차순위는 [OSP Itempack](https://www.nexusmods.com/mbwarband/mods/3850)(허락이 가장 분명함: 자유 사용, 크레딧 불필요)과 [Men_at_Arms v2.0](https://www.nexusmods.com/mbwarband/mods/6129)(14~15세기 보병 갑옷)입니다. 둘 다 아이템 정의를 직접 써야 합니다.

### 위험과 대응

- **BRF 이름 충돌**
  - 엔진과 OpenBRF는 메시·재질·텍스처 이름을 대소문자 구분 없이 전역 이름공간으로 봅니다. PoP가 이미 Spak·Adonnay·Baraban·xenoargh·Fred·narf·SSH·Pino의 OSP를 합쳐 두었으므로, 같은 팩을 다시 넣으면 Duplicate가 생깁니다.
  - `port_resources.py`는 이름이 같아도 내용이 다른 재질·텍스처를 `pp_` 접두어로 새로 만들어 피합니다. 하지만 **같은 아이템이 두 번 생기는 것**은 막지 못합니다. 이식 목록을 만들기 전에 OpenBRF 모듈 스캔이나 대상 메시 이름 목록과 대조해 중복 메시를 쓰는 아이템을 빼야 합니다.
- **텍스처 용량**
  - Ohagi(약 500MB), Reworked Textures(300MB), Spak(93MB)처럼 큰 팩이 있습니다. WSE2 x64는 32비트의 4GB 주소 공간 제약을 덜어 주지만, 불러오는 시간과 VRAM은 늘어납니다.
  - 통합 모듈의 `Textures`는 이미 1.6GB입니다. 쓰는 텍스처만 추출되는 `port_resources.py` 방식을 지키고, 필요하면 DDS를 1024로 줄인 사본을 씁니다.
- **셰이더**
  - 옛 OSP 재질은 대부분 Native 셰이더를 씁니다. 대상에 없는 셰이더는 `port_resources.py`의 `SHADER_FALLBACK` 표가 바꿔 줍니다. 표에 없는 셰이더가 나오면 도구가 멈추므로, 그때 표에 추가합니다.
- **라이선스**
  - 이 저장소는 공개 GitHub(`gmodprj/MBBToybox`)입니다. 어떤 후보든 BRF·텍스처·txt는 커밋하지 않고 `download\`와 빌드 산출물에만 둡니다(CLAUDE.md 3-2).
  - 넥서스 칸이 "자산=허락 필요"이거나 설명에 금지 문구가 있는 팩(Despair, Late Medieval Helmets, Historic Lords, heraldic_armors_zagibu, Reworked Textures, Storm-sister)은 개인 빌드에서만 씁니다. 통합 모듈을 공개 배포하려면 작성자 허락을 받아야 합니다.
  - 설명에 "OSP, 자유 사용"이 분명한 팩(OSP Itempack, Eastern armor OSP, Pino, OSP Warband Item Variants, Fred's, Red Serf's)도 크레딧은 남깁니다.
- **세이브**
  - 아이템을 끝에 추가하는 방식이라 기존 아이템 번호는 바뀌지 않습니다. 하지만 이 프로젝트는 새 게임 전용으로 운영하므로 세이브 호환은 기대하지 않습니다.

## 설치 시 참고

- 파일은 **사용자가 직접** 넥서스에서 받아 `E:\Toybox's\MBB Toybox\download\`에 넣어야 합니다. 에이전트는 이번 조사에서 아무것도 내려받지 않았습니다.
  - Ohagi는 본 파일과 "PoP Adaptation files" 두 개가 모두 필요합니다.
  - Adonnay 팩은 압축 안의 `item_kinds1.txt`를 그대로 두고 받아야 합니다.
- 모드 제작자의 파일(BRF, 텍스처, txt)은 재배포하지 않습니다. 저장소에는 이식 목록(csv)과 도구 수정분만 커밋하고, 출처는 링크로 남깁니다.
- 이식은 언제나 `build\` 아래 사본에서 하고, 게임 `Modules` 폴더의 통합 모듈은 백업한 뒤에 바꿉니다(`docs/backup-rollback.md`).

## 출처

넥서스 모드 페이지(2026-12-06 열람, A등급)

- [Models and Textures 분류 목록](https://www.nexusmods.com/games/mbwarband/mods?categoryName=Models+and+Textures&sort=endorsements) (1~4쪽)
- [Modders Resources and Tutorials 분류 목록](https://www.nexusmods.com/games/mbwarband/mods?categoryName=Modders+Resources+and+Tutorials&sort=endorsements)
- [검색: OSP](https://www.nexusmods.com/games/mbwarband/mods?keyword=OSP&sort=endorsements), [검색: armor](https://www.nexusmods.com/games/mbwarband/mods?keyword=armor&sort=endorsements), [검색: weapons](https://www.nexusmods.com/games/mbwarband/mods?keyword=weapons&sort=endorsements), [검색: pendor](https://www.nexusmods.com/games/mbwarband/mods?keyword=pendor&sort=endorsements)
- [Mackie's OSP Weapons Pack](https://www.nexusmods.com/mbwarband/mods/2835)
- [Adonnays Classical Weaponry](https://www.nexusmods.com/mbwarband/mods/3271)
- [Adonnays Elven Weaponry](https://www.nexusmods.com/mbwarband/mods/2568)
- [Dark Ages OSP](https://www.nexusmods.com/mbwarband/mods/3955)
- [Life Eriksons Native Weapons Replacement](https://www.nexusmods.com/mbwarband/mods/3706)
- [Retex Weapons](https://www.nexusmods.com/mbwarband/mods/5816)
- [OhagiArmorsPack](https://www.nexusmods.com/mbwarband/mods/6103)
- [15th Century 'Englyshe' Plate Armour Pack](https://www.nexusmods.com/mbwarband/mods/5977)
- [Men_at_Arms v2.0](https://www.nexusmods.com/mbwarband/mods/6129)
- [Late Medieval Helmets V2](https://www.nexusmods.com/mbwarband/mods/3839)
- [Historic Lords Project Vol 1 and 2](https://www.nexusmods.com/mbwarband/mods/3932)
- [Pino's Armors Pack](https://www.nexusmods.com/mbwarband/mods/2834)
- [Pino Armors Pack - Volume 2](https://www.nexusmods.com/mbwarband/mods/2864)
- [SacredStoneHead's Nordic Armor Set](https://www.nexusmods.com/mbwarband/mods/5916)
- [Eastern armor OSP](https://www.nexusmods.com/mbwarband/mods/2058)
- [Fred's Combined Armours](https://www.nexusmods.com/mbwarband/mods/6293)
- [Red Serf's Open Source Armors](https://www.nexusmods.com/mbwarband/mods/6783)
- [topfhelm_itempack](https://www.nexusmods.com/mbwarband/mods/5853)
- [heraldic_armors_zagibu](https://www.nexusmods.com/mbwarband/mods/3711)
- [Bram Knol's Despair Armors](https://www.nexusmods.com/mbwarband/mods/5914)
- [fantasy_armor_set](https://www.nexusmods.com/mbwarband/mods/5927)
- [28 OSP war horses](https://www.nexusmods.com/mbwarband/mods/3854)
- [New horses pack 2](https://www.nexusmods.com/mbwarband/mods/5807)
- [Storm-sister PoP horse](https://www.nexusmods.com/mbwarband/mods/6216)
- [OSP Spak_Items](https://www.nexusmods.com/mbwarband/mods/1783)
- [OSP Itempack](https://www.nexusmods.com/mbwarband/mods/3850)
- [OSP Mix items](https://www.nexusmods.com/mbwarband/mods/5818)
- [OSP Warband Item Variants](https://www.nexusmods.com/mbwarband/mods/1876)
- [Reworked Textures](https://www.nexusmods.com/mbwarband/mods/6399)
- [Retexture Pack](https://www.nexusmods.com/mbwarband/mods/6297)
- [Witcher 2 Style Heavy Plate](https://www.nexusmods.com/mbwarband/mods/6135)
- [9999 man items](https://www.nexusmods.com/mbwarband/mods/6259)
- [More Arrows, Bolts and Thrown](https://www.nexusmods.com/mbwarband/mods/1782)
- [16th century plate armor](https://www.nexusmods.com/mbwarband/mods/2205)
- [Gold and Steel](https://www.nexusmods.com/mbwarband/mods/6312)
- [Valyrian Weapons](https://www.nexusmods.com/mbwarband/mods/6841)

로컬 파일(A등급)

- `E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Complete\module.ini` (389~500행 주석 처리된 OSP 리소스), `Resource\`(`pandol_port_*` BRF 4개), `Textures\`(1.6GB)
- `E:\SteamLibrary\steamapps\workshop\content\48700\875202420\Resource\`, `Textures\` (`pino_*`, `spak_*` 텍스처)
- `E:\Toybox's\MBB Toybox\tools\wbmerge\port_items.py`, `port_resources.py` (사용법, `--keep-merchandise`, `--suffix`, `SHADER_FALLBACK`)
- `E:\Toybox's\MBB Toybox\reports\Mount & Blade Warband 모드 통합 빌드 방식 정리 (PoP 서브모드·VC 장비).md` (VC 장비·BRF 이름공간·라이선스 검토. 이번 문서는 VC를 다루지 않음)
