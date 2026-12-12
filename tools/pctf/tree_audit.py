"""PCTF 트리의 병종별 장비·능력치 부합 점검(2026-12-07).

공용 파일(pctfshared<자리>.json) 또는 명세(tools/pctf/trees/*.json, 'stats'·'equip' 키)를 읽어,
병종이 든 장비와 능력치·스킬·숙련이 맞지 않는 곳을 분류 코드로 알린다. 무엇도 고치지 않는다(읽기 전용).

사용(py -I -X utf8 tools/pctf/tree_audit.py ...):
  <공용 파일.json | 명세.json> [--md <출력.md>] [--detail <출력.txt>] [--intent C10,...]
  --intent: 의도로 둔 코드. 따로 세고 '지적 있는 병종'과 md 표에서 뺀다(12트리는 C10: 대기병 보조 양손 무기, 창벽·기병의 양손 창 + 전환용 방패)

분류 코드(심각도 상: 장비를 못 쓸 수 있음, 중: 성능 손실, 하: 낭비·일관성):
  C1 상  기병(말 있음)인데 말 위에서 못 쓰는 무기(itp_cant_use_on_horseback)
  C2 상  말 요구 승마 > 승마
  C3 상  활 요구 강궁 > 강궁
  C4 중  방패를 들었는데 방패 스킬 0 또는 방패 요구치 미달
  C5 중  투척 무기를 들었는데 강투 0 또는 투척 요구치 미달
  C6 중  무기·방어구 요구 힘 > 힘
  C7 중  든 무기(근접 전환 포함)의 숙련이 낮다(근접은 근접 최고 숙련의 70% 미만, 투척은 주 숙련의 50% 미만)
  C8 하  기마 궁술이 있는데 말 + 원거리 무기 조합이 아니다
  C9 하  해당 장비가 없는데 방패·강궁·강투·승마 스킬이 있다
  C10 하 양손잡이 무기와 방패를 함께 든다(전환용 보조 무기면 의도일 수 있음)
  C11 하 말이 있는데 운동 0(말을 잃으면 느림)
  C12 중 든 원거리 무기(활·석궁·권총·머스킷)의 숙련이 그 병종 최고 숙련의 50% 미만

요구치는 아이템 기본 요구치 + 강화 접두사 가산(걸작 +4, 튼튼한 +2, 명마 +2, 고집 센 +1, imods.py STATS)이다(2026-12-10).
명세는 컴파일 → 추출해 게임이 받는 접두사(@티어·@최고를 푼 것)로 본다.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'wbmerge'))
import tree_cfg as TC  # noqa: E402
from wbfmt import read_lines  # noqa: E402

TYPES = {1: '말', 2: '한손', 3: '양손', 4: '폴암', 5: '화살', 6: '볼트', 7: '방패', 8: '활', 9: '석궁', 10: '투척',
         12: '머리', 13: '몸통', 14: '발', 15: '손', 16: '권총', 17: '머스킷', 18: '탄환'}
WEAPON_T = (2, 3, 4, 7, 8, 9, 10, 16, 17)
TWO, NOHORSE, NEXTMELEE = 0x200000, 0x10000000, 0x20000000
PROF_OF = {'한손': '한손 무기', '양손': '양손 무기', '폴암': '폴암', '활': '활', '석궁': '석궁', '투척': '투척',
           '권총': '화기', '머스킷': '화기'}
SEV = {'C1': '상', 'C2': '상', 'C3': '상', 'C4': '중', 'C5': '중', 'C6': '중', 'C7': '중', 'C8': '하', 'C9': '하',
       'C10': '하', 'C11': '하', 'C12': '중'}
IMOD_REQ = {'masterwork': 4, 'strong': 2, 'champion': 2, 'stubborn': 1}     # 요구치 가산(imods.py STATS의 '요구 +n')
SLOTS = ('무기1', '무기2', '무기3', '무기4', '머리', '몸통', '발', '손', '말')


def item_detail(m):
    out = []
    for ln in read_lines(os.path.join(m.dir, 'item_kinds1.txt')):
        t = ln.split()
        if t and t[0].startswith('itm_'):
            k = 4 + 2 * int(t[3])
            out.append((int(t[k]), int(t[k + 9])))     # 플래그, 요구치
    return out


def load_trees(path, m):
    d = json.load(open(path, encoding='utf-8'))
    if 'trees' in d:      # 명세: 게임이 받는 그대로(접두사 풀림) 보려고 컴파일 후 추출한다. 트리 이름은 명세 것
        names = [t['name'] for t in d['trees']]
        trees = TC.extract(TC.compile_spec(d, m)[0], m)['trees']
        for t, n in zip(trees, names):
            t['name'] = n
        return trees
    return TC.extract(d, m)['trees']


def audit_node(nd, m, det):
    s = nd['stats']
    gear = []
    for slot in SLOTS:
        v = nd.get('equip', {}).get(slot)
        if not v:
            continue
        iid, _, imod = (v if isinstance(v, str) else v['item']).partition('@')
        i = m.index[iid]
        flags, diff = det[i]
        diff += IMOD_REQ.get(imod, 0)
        ty = flags & 0xff
        alt = None
        if flags & NEXTMELEE and ty in WEAPON_T:
            alt = TYPES.get(det[i + 1][0] & 0xff)
        gear.append(dict(slot=slot, imod=imod, ko=m.ko.get(iid, iid), type=TYPES.get(ty, str(ty)), diff=diff,
                         two=bool(flags & TWO), nohorse=bool(flags & NOHORSE), alt=alt))
    ws = [g for g in gear if g['slot'].startswith('무기')]
    types = {g['type'] for g in ws}
    horse = next((g for g in gear if g['slot'] == '말'), None)
    melee = {k: s.get(PROF_OF[k], 0) for k in ('한손', '양손', '폴암')}
    top_m = max(melee.values()) or 1
    top_all = max(s.get(p, 0) for p in set(PROF_OF.values())) or 1
    main = max((s.get(PROF_OF[g['type']], 0) for g in ws if g['type'] in PROF_OF), default=top_m)
    iss = []
    for g in ws:
        t = g['type']
        if horse and g['nohorse']:
            iss.append(('C1', f"{g['ko']}({t}) 말 위 사용 불가"))
        if t == '활' and s.get('강궁', 0) < g['diff']:
            iss.append(('C3', f"{g['ko']} 요구 강궁 {g['diff']} > {s.get('강궁', 0)}"))
        if t == '방패' and (s.get('방패', 0) == 0 or s.get('방패', 0) < g['diff']):
            iss.append(('C4', f"{g['ko']} 요구 방패 {g['diff']}, 방패 스킬 {s.get('방패', 0)}"))
        if t == '투척':
            if s.get('강투', 0) == 0 or s.get('강투', 0) < g['diff']:
                iss.append(('C5', f"{g['ko']} 요구 강투 {g['diff']}, 강투 {s.get('강투', 0)}"))
            if s.get('투척', 0) < 0.5 * main:
                iss.append(('C7', f"{g['ko']} 투척 숙련 {s.get('투척', 0)} < 주 숙련 {main}의 50%"))
        if t in ('한손', '양손', '폴암', '석궁') and s.get('힘', 0) < g['diff']:
            iss.append(('C6', f"{g['ko']} 요구 힘 {g['diff']} > {s.get('힘', 0)}"))
        for mt in [x for x in (t if t in melee else None, g['alt']) if x in melee]:
            if melee[mt] < 0.7 * top_m:
                iss.append(('C7', f"{g['ko']}({mt}{' 전환' if mt == g['alt'] else ''}) 숙련 {melee[mt]} < 근접 최고 {top_m}의 70%"))
        if t in ('활', '석궁', '권총', '머스킷') and s.get(PROF_OF[t], 0) < 0.5 * top_all:
            iss.append(('C12', f"{g['ko']}({t}) 숙련 {s.get(PROF_OF[t], 0)} < 최고 숙련 {top_all}의 50%"))
        if (t == '양손' or (t == '폴암' and g['two'])) and '방패' in types:
            iss.append(('C10', f"양손잡이 {g['ko']} + 방패"))
    for g in gear:
        if g['slot'] in ('머리', '몸통', '발', '손') and s.get('힘', 0) < g['diff']:
            iss.append(('C6', f"{g['ko']} 요구 힘 {g['diff']} > {s.get('힘', 0)}"))
    if horse and s.get('승마', 0) < horse['diff']:
        iss.append(('C2', f"{horse['ko']} 요구 승마 {horse['diff']} > {s.get('승마', 0)}"))
    ranged = types & {'활', '석궁', '투척', '권총', '머스킷'}
    if s.get('기마 궁술', 0) > 0 and not (horse and ranged):
        iss.append(('C8', f"기마 궁술 {s['기마 궁술']}"))
    for sk, need in (('방패', '방패'), ('강궁', '활'), ('강투', '투척')):
        if s.get(sk, 0) > 0 and need not in types:
            iss.append(('C9', f"{sk} {s[sk]}({need} 없음)"))
    if not horse and s.get('승마', 0) > 0:
        iss.append(('C9', f"승마 {s['승마']}(말 없음)"))
    if horse and s.get('운동', 0) == 0:
        iss.append(('C11', '운동 0'))
    return gear, iss


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    path = argv[0]
    md = argv[argv.index('--md') + 1] if '--md' in argv else None
    detail = argv[argv.index('--detail') + 1] if '--detail' in argv else None
    intent = set(argv[argv.index('--intent') + 1].split(',')) if '--intent' in argv else set()
    m = TC.Module()
    det = item_detail(m)
    trees = load_trees(path, m)
    rows, lines, total = [], [], {}
    for tr in trees:
        lines.append(f"\n## {tr['name']}")
        for nd in tr['nodes']:
            gear, iss = audit_node(nd, m, det)
            allc = sorted({c for c, _ in iss}, key=lambda c: int(c[1:]))
            for c in allc:
                total[c] = total.get(c, 0) + 1
            codes = [c for c in allc if c not in intent]
            rows.append((tr['name'], nd.get('name', nd['key']), nd.get('level'), codes, [x for x in iss if x[0] not in intent]))
            s = nd['stats']
            lines.append(f"- {nd.get('name', nd['key'])} Lv{nd.get('level')} " + ' '.join(f'{k}{v}' for k, v in s.items()))
            for g in gear:
                lines.append(f"    {g['slot']} {g['ko']}{'@' + g['imod'] if g['imod'] else ''} {g['type']} 요구{g['diff']}"
                             + (' 양손잡이' if g['two'] else '') + (' 말위불가' if g['nohorse'] else '')
                             + (f" 근접전환={g['alt']}" if g['alt'] else ''))
            for c, msg in iss:
                lines.append(f'    ! {c} {msg}')
    print(f"병종 {len(rows)}개, 지적 있는 병종 {sum(1 for r in rows if r[3])}개")
    for c in sorted(total, key=lambda c: int(c[1:])):
        print(f"  {c}({SEV[c]}) {total[c]}개 병종" + (' (의도)' if c in intent else ''))
    if detail:
        open(detail, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    if md:
        out = ['| 트리 | 병종 | 레벨 | 코드 | 내용 |', '| --- | --- | ---: | --- | --- |']
        for t, n, lv, codes, iss in rows:
            if codes:
                out.append(f"| {t} | {n} | {lv} | {' '.join(codes)} | {'; '.join(msg for _, msg in iss)} |")
        open(md, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
