# G1b 판정 문서(work/FINDINGS.md)를 만든다.
# 입력: build/final2/g1b/all_findings.json(g1b_tool.py parse가 단위 보고서 9개의 지적 표를 모은 것), 아래의 판정 표, cross_g1b.json(교차 검토 지적과 판정)
# 사용: py -I -X utf8 mk_findings.py <저장소> <출력 md>
import sys, os, json, collections
R, OUT = sys.argv[1], sys.argv[2]
G = os.path.join(R, 'build', 'final2', 'g1b')
F = json.load(open(os.path.join(G, 'all_findings.json'), encoding='utf-8'))
X = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cross_g1b.json'), encoding='utf-8'))

# 판정: OK 확정·수정 / GAME 코드로 확정, 보이는 결과는 G2에서 봄·수정 / GJ 게임에서 봐야 결함 여부가 정해짐 / USER 사용자 결정(G3) / NOTE 결함 아님(기록) / =<ID> 그 지적에 합침
V = {
    'X-C01': 'GAME', 'X-C02': 'GAME', 'DPL-C01': '=X-C01·X-C02', 'X-C03': 'USER', 'DPL-C03': '=X-C03', 'X-C04': 'GAME', 'X-C05': 'GAME',
    'X-C07': '=BLD-C09', 'RTC-C07': '=BLD-C09',
    'RTC-C01': 'GAME', 'RTC-C02': 'GAME', 'RTC-C03': 'USER', 'RTC-C06': 'GAME', 'RTC-U01': 'GAME',
    'SAI-C01': 'GJ', 'SAI-C02': 'USER', 'SAI-C03': 'GAME', 'SAI-C04': 'GAME', 'SAI-C06': 'USER', 'SAI-C08': 'GJ',
    'NFR-C01': 'GAME', 'NFR-C03': 'USER', 'NFR-X04': 'USER', 'NFR-D01': '=BLD-D06', 'NFR-X02': '=BLD-T03',
    'OSO2-C01': 'GAME', 'OSO2-C03': 'GAME', 'OSO2-C04': 'USER', 'OSO2-T06': 'USER', 'OSO2-U01': 'GJ', 'OSO2-U02': 'GJ', 'OSO2-U03': 'USER',
    'PCTF2-D01': '=BLD-D02', 'PCTF2-D02': '=BLD-D10', 'BLD-X02': 'USER', 'CMP-T03': '=BLD-T03', 'SAI-T06': '=BLD-T03',
    'MISC-C02': 'GJ', 'MISC-U01': 'GJ', 'MISC-C04': 'GAME', 'CMP-U01': 'GAME',
    'DPL-X01': 'NOTE', 'DPL-X02': 'NOTE', 'DPL-U01': 'GAME', 'DPL-U02': 'GAME', 'DPL-U03': 'GJ', 'DPL-U04': 'GJ',
}
# 이 세션이 인용 코드를 직접 읽은 하 등급 표본
SAMPLE = {'OSO2-C05', 'OSO2-C06', 'RTC-C04', 'RTC-C06', 'SAI-C10', 'X-C04', 'X-C05', 'NFR-C08', 'DPL-C12', 'PCTF2-C05', 'BLD-C08', 'BLD-D06', 'NFR-C05'}
# 기준 빌드 끝 모듈을 해독해 다시 본 것(스크립트 이름)
DECODE = {'X-C01': 'q8.py', 'DPL-C01': 'q8.py', 'OSO2-C01': 'q8.py·q9.py', 'RTC-C01': 'q8.py', 'RTC-C03': 'q6.py', 'NFR-C01': 'q7.py', 'NFR-C02': 'q7.py'}
NOTE = {
    'X-C01': '끝 모듈 `dpl_order_ai` @7~13: 부대 슬롯 900이 0보다 크고 902(전령을 준 적 없으면 0)가 지금 시각 이하면 900을 0으로. `calculate_troop_ai`·`decide_faction_ai`가 `npc_decision_checklist_party_ai`를 부르고 그 끝이 `dpl_order_ai`. `omcs_ld_appoint`가 `calculate_troop_ai`를 부름. `omcs_army_ok`는 부대 슬롯 900이 기록과 같아야 1',
    'OSO2-C01': '끝 모듈: `copy_complete_troop` @3~6이 이름·복수 이름을 복사. `wse_savegame_loaded` @1587에서 `oso_ck_bonus`, 원본 복원 `detect_load_restore_custom_troops`(_save → 병종)는 단순 트리거·도시·마을 메뉴 머리에서 그 뒤에 돈다. 불러온 직후 병종 이름은 기본값이므로 차이가 있으면 기본 이름이 `_save`에 덮인다',
    'RTC-C01': '끝 모듈: 전장 지휘가 붙은 9곳 가운데 `mst_bandit_lair`는 `deathcam_on`을 읽는 원본 트리거 0, 성 안 2곳은 읽기 1·쓰기 0(들판·성벽 6곳은 읽기 3~4·쓰기 2)',
    'RTC-C03': '`trp_player` 슬롯 206: 쓰는 곳 2, 읽는 곳 25. 19단계 입력(`base18`)과 옛 빌드에도 같은 원본(Immersive Pendor) 동작이다. 전장 지휘의 계획 메뉴가 이 슬롯을 쓰게 되면서 드러남',
    'NFR-C01': '끝 모듈 호출 수: 스크립트 `finish_quest` 3(대화 3곳), `succeed_quest` 67, `end_quest` 94, `fail_quest` 37, `abort_quest` 31, 연산 `fail_quest` 4',
    'X-C03': '`dpl_treaty.py:87~89`·`104`: P4에 `dfes_on`·국가 여부 조건 없음. 끈 상태의 뜻(사용자 결정)',
    'RTC-C02': '코드에서 `deathcam_total_rotx`를 맞추지 않는 것은 확인. 기울어 보이는 정도는 게임',
    'SAI-C01': '`sai_patch.py:218`의 세 번째 인자 1 확인. 인자의 실제 뜻(지형 높이인지 발밑 바닥인지)은 엔진',
    'SAI-C02': '기병 제외가 없는 것은 확인. 랜스와 원거리 무기를 함께 든 기병을 어떻게 다룰지는 설계 결정',
    'SAI-C06': '주기마다 다시 굴리는 것은 확인. 설정의 확률을 공격 한 번 기준으로 볼지 주기 기준으로 볼지는 설계 결정(체감 난이도가 바뀜)',
    'NFR-C03': '관계 음수만 보는 것은 확인(`nfr_logic.py:182`). 설계 문서는 전쟁 중인 세력',
    'OSO2-C04': '`oso_ck_bonus`에 `oso_off` 조건이 없는 것은 확인',
    'BLD-X02': '추적 여부 확인: `tools/wbmerge/logs/module.ini.merged`, `tools/wbmerge/var_baseline.txt`(14단계 빌드 입력), `tools/wbmerge/logs/merge_log.json`',
    'OSO2-U03': 'R22(치트 칸 방식 통일)의 기준을 어느 쪽에 맞출지. NFR-X04와 한 결정',
    'NFR-X04': 'OSO2-U03과 한 결정',
    'OSO2-T06': '앞선 검수에서 넘어온 사용자 결정 대기(OSX-D02)',
    'PCTF2-U01': '`pctf_screens.py:200·205·210`에 상자 크기 지정 없음 확인. `HANDOFF.md`가 남은 것으로 적어 둔 항목',
    'DPL-C02': '`dpl_ui.py:222~223`: 요소 5·6이 같은 `cycle`, 7·8이 같은 `cycle`',
    'BLD-C01': 'G1a 전체 빌드에서 재현(체인 출력에는 있고 전체 빌드 모듈에는 없음)',
    'MISC-T01': 'G1a에서 실행해 실패 재현',
}
LABEL = {'OK': '확정', 'GAME': '확정(게임에서 결과 확인)', 'GJ': '게임에서 판정', 'USER': '사용자 결정', 'NOTE': '결함 아님(기록)'}
ACT = {'OK': '수정(G4 지시서)', 'GAME': 'G2에서 보고 수정(G4)', 'GJ': 'G2 결과로 판정', 'USER': 'G3에서 묻고 따름', 'NOTE': '수정 없음'}
sev = lambda d: next(v for k, v in d.items() if k.startswith('심각도'))[:1]
prob = lambda d: next(v for k, v in d.items() if k.startswith('문제'))
tgt = lambda d: next((v for k, v in d.items() if k.startswith('대상') or k.startswith('근거')), '')
def how(d):
    i = d['ID']
    if i in DECODE: return f'코드 읽음 + 끝 모듈 해독({DECODE[i]})'
    if sev(d) in '상중' or i in SAMPLE: return '코드 읽음'
    return '인용 줄 대조'
UNITS = ['RTC', 'DPL', 'CMP_MISC', 'SAI', 'NFR', 'OSO2', 'PCTF2', 'BLD', 'X']
UN = {'CMP_MISC': 'CMP·MISC'}
cnt = collections.Counter(); vc = collections.Counter()
for d in F:
    v = V.get(d['ID'], 'OK'); cnt[(d['_unit'], sev(d))] += 1; vc['합침' if v.startswith('=') else LABEL[v]] += 1
o = ['# 2차 최종 검수 — G1b 지적과 판정', '', 'Dec 11, 2026 · @claude', '',
     f'단위 검수 9개가 낸 지적 {len(F)}건과 교차 검토(코덱스 5묶음, 안티그라비티 2묶음)가 낸 지적 {len(X["rows"])}건을 이 세션이 코드와 기준 빌드에서 다시 확인해 판정한 표다. 기준은 `docs/final2-review` 브랜치와 기준 빌드 `build\\final2\\base`(2026-12-11)다.', '',
     '## 1. 판정 방법', '',
     '- 단위 검수 보고와 두 도구의 보고는 단서다. 이 표의 판정은 이 세션이 인용된 코드를 직접 읽거나 기준 빌드 끝 모듈을 해독해 다시 본 것이다.',
     '- 상·중 지적은 모두 인용된 코드를 읽었다. 하 지적은 인용한 `파일:줄` 796곳이 실제 파일 범위 안인지 기계로 대조하고(범위 밖 0) 13건을 표본으로 읽었다.',
     '- `확정(게임에서 결과 확인)`은 코드로 결함이 정해졌고 화면에 어떻게 보이는지만 G2에서 본다. `게임에서 판정`은 엔진 동작·화면 그리기에 달려 G2 결과로 결함 여부를 정한다.',
     '- 확정된 지적은 등급과 상관없이 모두 G4 수정 지시서에 넣는다. `사용자 결정`은 G3에서 묻는다.',
     '- 단위별 전체 보고(근거, 실패를 보이는 방법, 고치는 안, 대조표)는 `work/unit/<단위>.md`에 있다.', '',
     '## 2. 수치', '', '| 단위 | 상 | 중 | 하 | 합 |', '| --- | --- | --- | --- | --- |']
for u in UNITS:
    o.append(f"| {UN.get(u, u)} | {cnt[(u, '상')]} | {cnt[(u, '중')]} | {cnt[(u, '하')]} | {sum(cnt[(u, s)] for s in '상중하')} |")
o += [f"| 합 | {sum(cnt[(u, '상')] for u in UNITS)} | {sum(cnt[(u, '중')] for u in UNITS)} | {sum(cnt[(u, '하')] for u in UNITS)} | {len(F)} |", '',
      '판정별: ' + ', '.join(f'{k} {v}' for k, v in sorted(vc.items(), key=lambda x: -x[1])) + '.', '']
o += ['## 3. 단위별 지적', '']
for u in UNITS:
    o += [f'### {UN.get(u, u)}', '', '| ID | 등급 | 판정 | 확인 | 처리 | 문제 | 대상 |', '| --- | --- | --- | --- | --- | --- | --- |']
    for d in F:
        if d['_unit'] != u: continue
        v = V.get(d['ID'], 'OK')
        if v.startswith('='): lab, act = f'`{v[1:]}`에 합침', '그 지적과 함께'
        else: lab, act = LABEL[v], ACT[v]
        p = prob(d).replace('|', '/'); p = p if len(p) <= 260 else p[:257].rstrip() + '…'
        n = NOTE.get(d['ID']); p = p + (f' **확인:** {n}' if n else '')
        t = tgt(d).replace('|', '/'); t = t if len(t) <= 110 else t[:107].rstrip() + '…'
        o.append(f"| {d['ID']} | {sev(d)} | {lab} | {how(d)} | {act} | {p} | {t} |")
    o.append('')
o += ['## 4. 교차 검토 지적의 판정', '', X['intro'], '', '| 묶음 | 도구 | 지적 | 인용 | 일부 인용 | 기각 | 이미 있음 |', '| --- | --- | --- | --- | --- | --- | --- |']
rc = collections.Counter((r['bundle'], r['verdict']) for r in X['rows'])
for b in X['bundles']:
    n = [rc[(b['id'], k)] for k in ('인용', '일부 인용', '기각', '이미 있음')]
    o.append(f"| {b['name']} | {b['tool']} | {sum(n)} | {n[0]} | {n[1]} | {n[2]} | {n[3]} |" if not b.get('fail') else f"| {b['name']} | {b['tool']} | - | - | - | - | - |")
tot = [sum(1 for r in X['rows'] if r['verdict'] == k) for k in ('인용', '일부 인용', '기각', '이미 있음')]
o += [f"| 합 | | {sum(tot)} | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} |", ''] + [f"- {b['name']}: {b['fail']}" for b in X['bundles'] if b.get('fail')] + ['',
      '| ID | 등급 | 판정 | 지적 | 이 세션의 확인과 처리 |', '| --- | --- | --- | --- | --- |']
for r in X['rows']:
    o.append(f"| {r['id']} | {r['sev']} | {r['verdict']} | {r['text']} | {r['note']} |")
LAB2 = {'OK': '확정', 'GAME': '확정(게임에서 결과 확인)', 'GJ': '게임에서 판정'}
nc = collections.Counter(LAB2[n[2]] for n in X['new'])
o += ['', '### 4-1. 교차 검토에서 새로 받은 지적', '', f"교차 검토 지적을 확인하다 새로 받은 지적은 {len(X['new'])}건이다(" + ', '.join(f'{k} {v}' for k, v in nc.most_common()) + '). 단위 지적과 같은 방식으로 G4 수정 지시서에 넣는다. `처리` 칸은 3절과 같은 때에 채운다.', '',
      '| ID | 등급 | 판정 | 처리 | 문제 | 나온 곳 | 게임 시나리오 |', '| --- | --- | --- | --- | --- | --- | --- |']
o += [f"| {a} | {b} | {LAB2[c]} | | {d} | {e} | {g or '-'} |" for a, b, c, d, e, g in X['new']]
o += ['', '## 5. 사용자 결정(G3에서 묻는다)', '', '| 번호 | 지적 | 물을 것 | 이 세션의 권고 |', '| --- | --- | --- | --- |'] + [f"| U{i + 1} | {a} | {b} | {c} |" for i, (a, b, c) in enumerate(X['user'])]
o += ['', '## 6. 게임에서 볼 것', '', 'G2에서 볼 것은 `work/SCENARIOS.md` 3-1절(G1b에서 더한 시나리오)과 각 단위 보고의 4절에 있다. 판정이 `확정(게임에서 결과 확인)`·`게임에서 판정`인 지적은 모두 시나리오에 이어져 있다.', '',
      '## 출처', '', '- 단위 검수 보고: `docs/final2/work/unit/`', '- 교차 검토 보고 원문: `docs/final2/cross/G1b_*.md`', '- 확인 스크립트: `docs/final2/work/x1/q6.py`~`q10.py`, `g1b_tool.py`, `mk_cross.py`(교차 검토 판정 자료), `mk_findings.py`(이 문서를 만든다)', '- 기준 빌드와 시험 기록: `docs/final2/02_PROGRESS.md` 4절', '']
open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(o))
print('지적', len(F), dict(vc), '교차', len(X['rows']), tot, '새 지적', len(X['new']), dict(nc))
