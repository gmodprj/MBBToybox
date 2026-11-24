"""port_items.py 결과 검증.

사용: py -I -X utf8 test_port_items.py <출발> <대상> <이식 결과> <id 목록 csv>
T1 빈 목록 이식은 대상 txt와 바이트까지 같다.
T2 이식 결과의 기존 레코드는 대상과 같고, 다른 txt는 바이트까지 같다.
T3 이식한 아이템·스크립트·파티클·사운드·문자열이 출발 모듈과 이름 기준으로 같다.
"""
import csv
import filecmp
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, parse_block, TAG_SHIFT, IDX_MASK
from sigs import param_kinds, UNTAGGED_KINDS
import port_items as pi

SRC, DST, OUT, LIST = sys.argv[1:5]
fails = []
DST_TROOPS = set(pi.names_of(DST)['trp'])
CHANGED = {'item_kinds1.txt', 'variables.txt', 'strings.txt', 'quick_strings.txt', 'particle_systems.txt', 'sounds.txt', 'scripts.txt'}


def check(name, ok, detail=''):
    print(f'{"통과" if ok else "실패"}  {name} {detail}')
    if not ok:
        fails.append(name)


def sym_ops(ops, N):
    out = []
    for opc, args in ops:
        kinds = param_kinds(opc) or []; r = []
        for p, a in enumerate(args):
            tag = a >> TAG_SHIFT if a > 0 else 0
            if a == pi.NO_TROOP:
                r.append(('trp', '#없음'))
            elif tag == 5 and N['trp'][a & IDX_MASK] not in DST_TROOPS:
                r.append(('trp', 'trp_player' if LOG['unlock'] else '#없음'))
            elif tag == 22:     # 같은 이름의 빠른 문자열이 있어 이름 대신 글자로 비교
                r.append(('qstr', N['#qstr_text'][a & IDX_MASK]))
            elif tag in pi.KINDS and pi.KINDS[tag] in N:
                k = pi.KINDS[tag]; r.append((k, N[k][a & IDX_MASK]))
            elif tag == 0 and a >= 0 and p < len(kinds) and kinds[p] in UNTAGGED_KINDS and kinds[p] in N and a < len(N[kinds[p]]):
                r.append(('#u', kinds[p], N[kinds[p]][a]))
            else:
                r.append(a)
        out.append((opc, tuple(r)))
    return tuple(out)


def scripts(d):
    return {n: x[2] for n, x in zip(pi.names_of(d)['script'], pi.script_table(d))}


def psys(d):
    L, _ = pi.split_tail(read_lines(os.path.join(d, 'particle_systems.txt')))
    st = [i for i, x in enumerate(L) if x.startswith('psys_')] + [len(L)]
    return [[x.split() for x in L[a:b]] for a, b in zip(st, st[1:])]


def sounds(d):
    _, _, sam, _, snd = pi.sound_tables(d); out = {}
    for x, n in zip(snd, pi.names_of(d)['snd']):
        t = x.split(); out[n] = (t[1], tuple((sam[int(t[3 + 2 * k])].split()[0], t[4 + 2 * k]) for k in range(int(t[2]))))
    return out


with open(LIST, encoding='utf-8-sig', newline='') as f:
    listed = [r['item_id'] for r in csv.DictReader(f)]
LOG = json.load(open(os.path.join(OUT, 'port_log.json'), encoding='utf-8'))
ids = LOG['added']['itm']
check('T0 목록 전부 이식', set(listed) <= set(ids) and set(ids) - set(listed) == set(LOG['auto_added']), f'{len(listed)}+{len(LOG["auto_added"])}')
check('T0 범위 경고 없음', not LOG['range_warnings'], str(len(LOG['range_warnings'])))
# T1
with tempfile.TemporaryDirectory() as t:
    pi.Porter(SRC, DST, []).run(t)
    fs = [x for x in os.listdir(DST) if x.endswith('.txt')]
    _, bad, err = filecmp.cmpfiles(DST, t, fs, shallow=False)
    check('T1 빈 목록 항등', not bad and not err, f'{len(fs)}파일')
# T2
fs = [x for x in os.listdir(DST) if x.endswith('.txt')]
same = [x for x in fs if x not in CHANGED]
_, bad, err = filecmp.cmpfiles(DST, OUT, same, shallow=False)
check('T2 변경 대상 밖 txt 동일', not bad and not err, f'{len(same)}파일 {bad[:3]}')
DN, ON, SN = pi.names_of(DST), pi.names_of(OUT), pi.names_of(SRC)
for d_, n_ in ((OUT, ON), (SRC, SN)):
    n_['#qstr_text'] = [x.split()[1] for x in read_lines(os.path.join(d_, 'quick_strings.txt')) if x.startswith('qstr_')]
for k in DN:
    check(f'T2 {k} 앞부분 이름 동일', ON[k][:len(DN[k])] == DN[k], f'{len(DN[k])}->{len(ON[k])}') if len(ON[k]) != len(DN[k]) or ON[k] != DN[k] else None
di, oi = pi.item_records(DST), pi.item_records(OUT)
check('T2 기존 아이템 레코드 동일', oi[:len(di)] == di, f'{len(di)}개')
check('T2 아이템 수', len(oi) == len(di) + len(ids) == len(ON['itm']), str(len(oi)))
ds, os_ = scripts(DST), scripts(OUT)
check('T2 기존 스크립트 동일', all(os_[k] == v for k, v in ds.items()), f'{len(ds)}개')
dp, op = psys(DST), psys(OUT)
check('T2 기존 파티클 동일', op[:len(dp)] == dp, f'{len(dp)}개')
for f, kind, pre in (('strings.txt', 'str', 'str_'), ('quick_strings.txt', 'qstr', 'qstr_')):
    a = [x for x in read_lines(os.path.join(DST, f)) if x.startswith(pre)]; b = [x for x in read_lines(os.path.join(OUT, f)) if x.startswith(pre)]
    check(f'T2 기존 {kind} 동일', b[:len(a)] == a and len(b) == len(ON[kind]), f'{len(a)}->{len(b)}')
ds_, os2 = sounds(DST), sounds(OUT)
check('T2 기존 사운드 동일', all(os2[k] == v for k, v in ds_.items()), f'{len(ds_)}개')
# T3
si = {n: r for n, r in zip(SN['itm'], pi.item_records(SRC))}; ot = {n: r for n, r in zip(ON['itm'], oi)}
bad = []; guards = 0
for n in ids:
    a, b = si[n], ot[n]; ta, tb = a['head'].split(), b['head'].split(); fi = 4 + 2 * int(ta[3])
    ha = list(ta); hb = list(tb); ha[fi] = str(int(ha[fi]) & ~pi.ITP_MERCHANDISE); hb[fi] = str(int(hb[fi]) & ~pi.ITP_MERCHANDISE)
    if ha != hb or int(tb[fi]) & pi.ITP_MERCHANDISE:
        bad.append((n, 'head')); continue
    fa = [SN['fac'][int(x)] for x in a['fac'][1].split()] if len(a['fac']) > 1 else []
    fb = [ON['fac'][int(x)] for x in b['fac'][1].split()] if len(b['fac']) > 1 else []
    if fa != fb:
        bad.append((n, 'fac')); continue
    exp = []; seen_u = set()
    for x in a['trig']:
        e, o = pi.parse_item_trigger(x); s = (e, sym_ops(o, SN))
        touched = any(pi.op_name(c) in ('eq', 'neq') and any(v > 0 and v >> TAG_SHIFT == 5 and SN['trp'][v & IDX_MASK] not in DST_TROOPS for v in g) for c, g in o)
        if LOG['unlock'] and touched:
            if s in seen_u:
                continue
            seen_u.add(s)
        exp.append(s)
    got = []
    for e, o in map(pi.parse_item_trigger, b['trig']):
        clean = []; k = 0
        while k < len(o):
            if LOG['unlock'] and k + 3 < len(o) and pi.op_name(o[k + 3][0]) == 'agent_deliver_damage_to_agent' and o[k:k + 3] == pi.aoe_guard(o[k + 3][1][1]):
                guards += 1; k += 3; continue
            clean.append(o[k]); k += 1
        got.append((e, sym_ops(clean, ON)))
    if exp != got:
        bad.append((n, 'trigger'))
check('T3 이식 아이템 의미 동일', not bad, f'{len(ids)}개 {bad[:3]}')
expected_guards = sum(v.get('aoe_guards', 0) for v in LOG.get('unlocked', {}).values())
check('T3 범위 공격 보호 조건 수', guards == expected_guards, f'{guards}/{expected_guards}')
ss = scripts(SRC); new = [k for k in os_ if k not in ds]
check('T3 추가 스크립트 의미 동일', all(sym_ops(ss[k], SN) == sym_ops(os_[k], ON) for k in new), f'{len(new)}개')
pp = psys(SRC); ix = {n: i for i, n in enumerate(SN['psys'])}
newp = ON['psys'][len(DN['psys']):]
check('T3 추가 파티클 동일', all(op[len(dp) + i] == pp[ix[n]] for i, n in enumerate(newp)), f'{len(newp)}개')
ps = sounds(SRC); news = [k for k in os2 if k not in ds_]
check('T3 추가 사운드 동일', all(ps[k] == os2[k] for k in news), f'{len(news)}개')
for f, kind, pre in (('strings.txt', 'str', 'str_'), ('quick_strings.txt', 'qstr', 'qstr_')):
    a = dict(zip(SN[kind], [x for x in read_lines(os.path.join(SRC, f)) if x.startswith(pre)]))
    b = [x for x in read_lines(os.path.join(OUT, f)) if x.startswith(pre)][len(DN[kind]):]
    nw = LOG['added'][kind]
    check(f'T3 추가 {kind} 동일', len(nw) == len(b) and all(a[k].split() == y.split() for k, y in zip(nw, b)), f'{len(nw)}개')
print('이식 테스트', '통과' if not fails else f'실패 {len(fails)}: {fails[:6]}')
sys.exit(1 if fails else 0)
