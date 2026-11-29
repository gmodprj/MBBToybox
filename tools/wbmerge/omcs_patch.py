"""기사단 군사 지휘(OMCS) 생성기(빌드 17단계, docs/omcs/). 16단계(OSO) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 omcs_patch.py <입력 모듈> <출력 폴더> [--update-ranges] [--update-layout]

P23: 지휘관 병종 60 + 보관 3 + 임시 2(목록 끝 3124~3188), 파티 틀 pt_omcs_army, 변수 base 2400, 영주 구간 확장(omcs_ranges.py), 초기화 omcs_init.
새 단순 트리거는 더하지 않는다(P22 D8: 트리거 수가 달라지면 이전 빌드에서 세이브가 열리지 않는다).
병종 번호는 세이브에 들어가므로 P23부터 앞 단계가 병종을 더하면 멈춘다."""
import argparse
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, load_names, parse_block, block_tokens  # noqa: E402
from port_items import split_tail, PortError, KINDS  # noqa: E402
from pf_settings import txt, font_ok  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import omcs_ranges as RG  # noqa: E402

DEF_LAYOUT = os.path.join(HERE, 'omcs_layout.json')
BASE, VERSION = 2400, 1
N_CMD, C0 = RG.N_CMD, 3124
CMDS = [f'trp_omcs_cmd_{i:02d}' for i in range(1, N_CMD + 1)]
STORES = [f'trp_omcs_store_{i}' for i in (1, 2, 3)]
TMPS = ['trp_omcs_tmp_1', 'trp_omcs_tmp_2']
PT = 'pt_omcs_army'
VARS = ['omcs_version']                  # 변수 순서 = 세이브 번호. 뒤에만 더한다
SCRIPTS = ['omcs_init']
# 원본 game_start가 영주 구간에 넣는 초깃값(슬롯 → -1). 생성기가 원본과 같은지 확인한다
INIT_SLOTS = [31, 32, 33, 30, 34, 8, 38, 154]
INIT_EXTRA = [10, 13]                    # 부대 없음, 깃발 없음


def init_ops():
    return ['try_begin', '!ge omcs_version 1',
            f'try_for_range :l0 {CMDS[0]} {STORES[0]}', *[f'troop_set_slot :l0 {s} -1' for s in INIT_SLOTS + INIT_EXTRA], 'troop_set_slot :l0 2 0',
            'store_random_in_range :l1 0 10000', 'troop_set_slot :l0 48 :l1', 'troop_set_slot :l0 49 :l1', 'end_try',
            f'assign omcs_version {VERSION}', 'end_try']


def build(src, out, layout=None, update_ranges=False):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    N = load_names(src)
    if CMDS[0] in N['trp'] or any(v.startswith('omcs_') for v in N['var']):
        raise PortError('이미 OMCS가 적용된 입력이다')
    if 'oso_validate' not in N['script']:
        raise PortError('OSO(16단계)가 없는 입력이다')
    if len(N['trp']) != C0:
        raise PortError(f'입력 병종 {len(N["trp"])}개(기대 {C0}). 앞 단계가 병종을 더하면 지휘관 번호가 밀려 세이브가 깨진다')
    ix = N['trp'].index

    # ---- 구간 확장(파일에 병종을 더하기 전 입력의 연산을 바꾼다)
    rows, changed = RG.convert(src, out, C0, update_ranges)

    # ---- 병종(목록 끝)
    L = read_lines(os.path.join(out, 'troops.txt')); tb, tt = split_tail(L)
    find = lambda n: next(i for i, x in enumerate(tb) if x.split()[:1] == [n])  # noqa: E731
    kn, st = find('trp_knight_1_1'), find('trp_temp_troop')
    if int(tb[1]) != len(N['trp']):
        raise PortError('troops.txt 개수가 이름표와 다르다')
    for i, c in enumerate(CMDS):
        h = tb[kn].split(); h[0] = c; h[1] = h[2] = txt(f'기사단 지휘관 {i + 1:02d}'); h[7] = '0'
        inv = ' '.join(['-1 0'] * (len(tb[kn + 1].split()) // 2))
        # 능력치는 낮게 시작해 모집할 때 계급에 맞춰 올린다(낮추는 연산이 없다, P25). 얼굴은 영주 틀
        tb += ['', ' '.join(h), '  ' + inv, '  12 12 9 9 10', ' 80 80 80 80 80 80 0', '0 0 0 0 0 0 ', tb[kn + 5]]
    for n in STORES + TMPS:
        h = tb[st].split(); h[0] = n; h[1] = h[2] = 'OMCS_' + n[9:]; tb += ['', ' '.join(h)] + tb[st + 1:st + 6]
    total = len(N['trp']) + len(CMDS) + len(STORES) + len(TMPS)
    tb[1] = tb[1].replace(tb[1].strip(), str(total)); write_lines(os.path.join(out, 'troops.txt'), tb + [''] * max(tt, 1))

    # ---- 파티 틀(목록 끝)
    L = read_lines(os.path.join(out, 'party_templates.txt')); pb, pt = split_tail(L)
    h = next(x for x in pb if x.startswith('pt_oso_patrol ')).split(); h[0] = PT; h[1] = 'OMCS_Army'
    pb.append(' '.join(h) + ' '); pb[1] = pb[1].replace(pb[1].strip(), str(len(N['pt']) + 1)); write_lines(os.path.join(out, 'party_templates.txt'), pb + [''] * max(pt, 1))

    # ---- 변수(배치 고정)
    lay = layout or dict(base=BASE, vars=[])
    if len(N['var']) > lay['base'] or lay['vars'] != VARS[:len(lay['vars'])]:
        raise PortError('변수 배치가 생성기와 다르다(세이브 호환)')
    pads = [f'omcs_pad_{i}' for i in range(lay['base'] - len(N['var']))]
    L = read_lines(os.path.join(out, 'variables.txt')); vb, vt = split_tail(L); write_lines(os.path.join(out, 'variables.txt'), vb + pads + VARS + [''] * max(vt, 1))

    # ---- 스크립트: omcs_init, game_start·wse_savegame_loaded 끝에서 부른다
    amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}
    amod.N['trp'] += CMDS + STORES + TMPS; amod.N['pt'] = list(N['pt']) + [PT]; amod.N['var'] = list(N['var']) + pads + VARS; amod.N['script'] = list(N['script']) + SCRIPTS
    asm = lambda L_, w: assemble(L_, amod, w)  # noqa: E731
    L = read_lines(os.path.join(out, 'scripts.txt')); sb, stl = split_tail(L)
    if int(sb[1]) != len(N['script']):
        raise PortError('scripts.txt 개수가 이름표와 다르다')
    gs = next(i for i, x in enumerate(sb) if x.split() == ['game_start', '-1']); ops, _ = parse_block(sb[gs + 1].split(), 0)
    sets = [a for o, a in ops[40:60] if o == RG.OPC['troop_set_slot'] and a[2] == -1]
    if [a[1] for a in sets[:len(INIT_SLOTS)]] != INIT_SLOTS:
        raise PortError(f'game_start의 영주 초깃값이 바뀌었다: {[a[1] for a in sets]}')
    for n in ('game_start', 'wse_savegame_loaded'):
        i = next(k for k, x in enumerate(sb) if x.split() == [n, '-1']); o, _ = parse_block(sb[i + 1].split(), 0)
        sb[i + 1] = ' ' + ' '.join(block_tokens(o + asm(['call_script omcs_init'], n))) + ' '
    sb += ['omcs_init -1', ' ' + ' '.join(block_tokens(asm(init_ops(), 'omcs_init'))) + ' ']
    sb[1] = sb[1].replace(sb[1].strip(), str(len(N['script']) + len(SCRIPTS))); write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(stl, 1))
    if not font_ok('기사단 지휘관'):
        raise PortError('글꼴')
    return dict(rows=rows, changed=changed, troops=total, layout=dict(base=lay['base'], vars=VARS), first=ix(RG.NPC))


def main():
    a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out'); a.add_argument('--update-ranges', action='store_true'); a.add_argument('--update-layout', action='store_true')
    o = a.parse_args(); lay = None
    if os.path.exists(DEF_LAYOUT):
        with open(DEF_LAYOUT, encoding='utf-8') as f:
            lay = json.load(f)
    try:
        r = build(o.src, o.out, lay, o.update_ranges)
    except PortError as e:
        print('중단:', e); sys.exit(1)
    act = {}
    for _, _, k, _ in r['rows']:
        act[k] = act.get(k, 0) + 1
    print(f'  OMCS: 지휘관 {N_CMD}명({C0}~), 병종 {r["troops"]}개, 구간 사용처 {len(r["rows"])}건 {act}, 바뀐 레코드 {sum(len(v) for v in r["changed"].values())}개')
    if r['layout'] != lay:
        if o.update_layout:
            with open(DEF_LAYOUT, 'w', encoding='utf-8') as f:
                json.dump(r['layout'], f, ensure_ascii=False, indent=1); f.write('\n')
        print('  변수 배치 파일', '갱신' if o.update_layout else '과 다름(--update-layout으로 저장)')


if __name__ == '__main__':
    main()
