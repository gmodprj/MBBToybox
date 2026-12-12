"""기사단 군사 지휘(OMCS) 생성기(빌드 17단계, docs/omcs/). 16단계(OSO) 뒤 모듈의 txt에 붙인다.

사용: py -I -X utf8 omcs_patch.py <입력 모듈> <출력 폴더> [--update-ranges] [--update-layout]

P24: 기록 구조·무결성·국가 상태·동결(omcs_core.py), 본부·설정 화면(omcs_ui.py), 야영 선택지, 16단계 oso_open_omcs 교체.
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
from pf_hooks import assemble, sym  # noqa: E402
import omcs_ranges as RG  # noqa: E402
import omcs_core as OC  # noqa: E402
import omcs_cmd as OM  # noqa: E402
import omcs_army as OA  # noqa: E402
import omcs_order as OD  # noqa: E402
import omcs_banner as OB  # noqa: E402
import omcs_ai as OI  # noqa: E402
import omcs_gear as OG  # noqa: E402
import omcs_siege as OS  # noqa: E402
import omcs_lord as OL  # noqa: E402
import omcs_group as OW  # noqa: E402
import omcs_growth as OX  # noqa: E402
import omcs_ui as OU  # noqa: E402
import omcs_preset as PSO  # noqa: E402
import oso_patch as OSO  # noqa: E402
import oso_cheat as CH  # noqa: E402
import oso_sets as SE  # noqa: E402

DEF_LAYOUT = os.path.join(HERE, 'omcs_layout.json')
DEF_CONFIG = os.path.join(HERE, 'omcs.json')
BASE, VERSION = 2400, 1
N_CMD, C0 = RG.N_CMD, 3124
CMDS = [f'trp_omcs_cmd_{i:02d}' for i in range(1, N_CMD + 1)]
STORES = [f'trp_omcs_store_{i}' for i in (1, 2, 3)]
TMPS = ['trp_omcs_tmp_1', 'trp_omcs_tmp_2']
PT = 'pt_omcs_army'
P_ = OC.params(OSO.load_json(DEF_CONFIG))
PX_ = OA.params()      # P26 설정(번호는 P25 변수 뒤)
VARS = ['omcs_version'] + OC.VARS + [f'omcs_c_{k}' for k, *_ in P_] + OM.VARS + [f'omcs_c_{k}' for k, *_ in PX_] + OA.VARS + OD.VARS + [f'omcs_c_{k}' for k, *_ in OI.params() if f'omcs_c_{k}' not in OI.VARS] + OI.VARS + OG.VARS + OS.VARS + OL.VARS + OW.VARS + OX.VARS      # 변수 순서 = 세이브 번호. 뒤에만 더한다
P_ = P_ + PX_ + OI.params() + OS.params() + OW.params() + OX.params()
BODIES = {**OC.scripts(), **OU.cfg_scripts(P_)}
SCRIPTS = ['omcs_init'] + [k for k in BODIES if k.startswith('omcs_')] + OM.NAMES + OA.NAMES + OD.NAMES + OB.NAMES + OI.NAMES + OG.NAMES + OS.NAMES[:-1] + ['omcs_od_siege'] + OS.NAMES[-1:] + OL.NAMES + OW.NAMES + OX.NAMES + ['omcs_ch_budget'] + PSO.NAMES   # oso_open_omcs는 16단계 스크립트를 바꾼다
CAMP_MENU, CAMP_BEFORE, CAMP_OPT = 'menu_camp_action', 'mno_action_retire', 'mno_omcs_camp'
# 원본 game_start가 영주 구간에 넣는 초깃값(슬롯 → -1). 생성기가 원본과 같은지 확인한다
INIT_SLOTS = [31, 32, 33, 30, 34, 8, 38, 154]
INIT_EXTRA = [10, 13]                    # 부대 없음, 깃발 없음


def init_ops():
    return ['try_begin', '!ge omcs_version 1',
            f'try_for_range :l0 {CMDS[0]} {STORES[0]}', *[f'troop_set_slot :l0 {s} -1' for s in INIT_SLOTS + INIT_EXTRA], 'troop_set_slot :l0 2 0',
            'store_random_in_range :l1 0 10000', 'troop_set_slot :l0 48 :l1', 'troop_set_slot :l0 49 :l1', 'end_try',
            f'assign omcs_version {VERSION}', 'end_try']


def build(src, out, layout=None, update_ranges=False, features=True):
    """features=False: 구간 변환·병종·변수·omcs_init만(시험이 변환만 따로 원본과 비교할 때)."""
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
    if 'oso_open_omcs' not in N['script']:
        raise PortError('OSO(16단계)가 없는 입력이다')
    if len(N['trp']) != C0:
        raise PortError(f'입력 병종 {len(N["trp"])}개(기대 {C0}). 앞 단계가 병종을 더하면 지휘관 번호가 밀려 세이브가 깨진다')
    ix = N['trp'].index
    for k in OM.NEEDS:
        if k not in N['trp'] + N['tab']:
            raise PortError(f'입력에 {k}이 없다')
    for k in range(1, 6):      # 얼굴을 빌리는 영주·귀족 여성이 왕국마다 20명씩 이어져 있다
        if ix(f'trp_knight_{k}_1') != ix('trp_knight_1_1') + 20 * (k - 1) or ix(f'trp_kingdom_{k}_lady_1') != ix('trp_kingdom_1_lady_1') + 20 * (k - 1):
            raise PortError('영주·귀족 여성 배열')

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
    nvars = VARS if features else VARS[:1]
    if len(N['var']) > lay['base'] or lay['vars'] != VARS[:len(lay['vars'])]:
        raise PortError('변수 배치가 생성기와 다르다(세이브 호환)')
    pads = [f'omcs_pad_{i}' for i in range(lay['base'] - len(N['var']))]
    L = read_lines(os.path.join(out, 'variables.txt')); vb, vt = split_tail(L); write_lines(os.path.join(out, 'variables.txt'), vb + pads + nvars + [''] * max(vt, 1))

    # ---- 스크립트: omcs_init, game_start·wse_savegame_loaded 끝에서 부른다
    amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}
    amod.N['trp'] += CMDS + STORES + TMPS; amod.N['pt'] = list(N['pt']) + [PT]; amod.N['var'] = list(N['var']) + pads + nvars; amod.N['script'] = list(N['script']) + (SCRIPTS if features else SCRIPTS[:1])
    texts = OU.all_texts(P_) + CH.OMCS_TEXTS + OU.TEXTS_F2       # OSO_20 치트 예산 버튼, 2차 최종 검수
    if len({k for k, _ in texts}) != len(texts):
        raise PortError('문구 이름이 겹친다: %s' % sorted({k for k, _ in texts if [x for x, _ in texts].count(k) > 1}))
    amod.N['qstr'] = list(N['qstr']) + [f'qstr_omcs_{k}' for k, _ in texts]; amod.N['prsnt'] = list(N['prsnt']) + OU.NEW_PRSNT; amod.N['menu'] = list(N['menu']) + [OA.MENU]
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
        sb[i + 1] = ' ' + ' '.join(block_tokens(o + asm(['call_script omcs_load' if features else 'call_script omcs_init'], n))) + ' '
    sb += ['omcs_init -1', ' ' + ' '.join(block_tokens(asm(init_ops(), 'omcs_init'))) + ' ']
    if features:
        bodies = {**BODIES, **OM.scripts(src, amod.N), **OA.scripts(src, N), **OD.scripts(), **OB.scripts(), **OI.scripts(OM.skill_ids(src, ['skl_tactics'])['skl_tactics']), **OG.scripts(src, amod.N), **OS.scripts(), **OL.scripts(), **OW.scripts(*(OM.skill_ids(src, ['skl_tactics', 'skl_leadership'])[k] for k in ('skl_tactics', 'skl_leadership'))), **OX.scripts(src, OM.skill_ids(src, [s for s, _, _ in OM.SKILLS + OM.SKILLS2]))}
        PSO.hook(bodies, OU.KA.COMPOSE, OU.HQ)       # OSO_23 군대 프리셋
        CH.omcs_hooks(bodies)       # OSO_20 치트
        bodies.update(SE.omcs_ext(P_))       # OSO_20 설정 파일: OMCS 수치 설정도 파일에
        at = lambda n: next(k for k, x in enumerate(sb) if x.split() == [n, '-1']) + 1  # noqa: E731
        i = at('oso_daily'); o, _ = parse_block(sb[i].split(), 0); sb[i] = ' ' + ' '.join(block_tokens(o + asm(['call_script omcs_daily'], 'oso_daily'))) + ' '
        i = at('oso_settle'); o, _ = parse_block(sb[i].split(), 0); sb[i] = ' ' + ' '.join(block_tokens(o + asm(['call_script omcs_settle'], 'oso_settle'))) + ' '
        i = at(OB.MESH_SCRIPT); o, _ = parse_block(sb[i].split(), 0); sb[i] = ' ' + ' '.join(block_tokens(OB.mesh_hook(o, lambda x: sym(x, N, amod.kinds), asm))) + ' '
        i = at(OD.JOIN_SCRIPT); o, _ = parse_block(sb[i].split(), 0); sb[i] = ' ' + ' '.join(block_tokens(OD.join_hook(o, lambda x: sym(x, N, amod.kinds), asm))) + ' '
        i = at(OX.SIM); o, _ = parse_block(sb[i].split(), 0); sb[i] = ' ' + ' '.join(block_tokens(OX.sim_hook(o, lambda x: sym(x, N, amod.kinds), asm))) + ' '
        i = at(OX.INIT); o, _ = parse_block(sb[i].split(), 0); sb[i] = ' ' + ' '.join(block_tokens(o + asm(['call_script omcs_pb_start'], OX.INIT))) + ' '
        i = at(OD.JOIN_SCRIPT); o, _ = parse_block(sb[i].split(), 0); sb[i] = ' ' + ' '.join(block_tokens(OX.join_hook(o, lambda x: sym(x, amod.N, amod.kinds), asm))) + ' '
        for h in OL.HOOKS:
            i = at(h); o, _ = parse_block(sb[i].split(), 0); sb[i] = ' ' + ' '.join(block_tokens(OL.hook(h, o, asm))) + ' '
        # 우리 군대를 만나면(전투 중이 아니고 적대가 아니면) 만남 메뉴로
        i = at('game_event_party_encounter'); o, _ = parse_block(sb[i].split(), 0)
        meet = ['try_begin', '!ge g_encountered_party_2 0', f'eq g_encountered_party_template {PT}', 'ge g_encountered_party_relation 0', f'jump_to_menu {OA.MENU}', 'end_try']
        sb[i] = ' ' + ' '.join(block_tokens(o + asm(meet, 'encounter'))) + ' '
        for n, body in sorted(bodies.items(), key=lambda x: amod.N['script'].index(x[0])):      # 이름표 순서 = 번호
            ln = ' ' + ' '.join(block_tokens(asm(body, n))) + ' '
            if n in N['script']:
                sb[at(n)] = ln
            else:
                sb += [f'{n} -1', ln]
        add_features(src, out, N, asm, texts)
    sb[1] = sb[1].replace(sb[1].strip(), str(len(N['script']) + (len(SCRIPTS) if features else 1))); write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(stl, 1))
    if not font_ok('기사단 지휘관'):
        raise PortError('글꼴')
    return dict(rows=rows, changed=changed, troops=total, layout=dict(base=lay['base'], vars=nvars), first=ix(RG.NPC))


def add_features(src, out, N, asm, texts):
    """문구, 화면 3개, 야영 선택지, OSO 설정 화면의 버튼, 1시간 트리거(새 트리거 없이 OSO 것에 이어 붙임)."""
    bad = [t for _, t in texts if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')

    def blk(L, w):
        return ' '.join(block_tokens(asm(L, w)))

    def edit(f, fn):
        L, n = split_tail(read_lines(os.path.join(out, f))); L = fn(L); write_lines(os.path.join(out, f), L + [''] * max(n, 1))

    def qs(L):
        if int(L[0]) != len(N['qstr']):
            raise PortError('quick_strings.txt 개수')
        L[0] = L[0].replace(L[0].strip(), str(len(N['qstr']) + len(texts)))
        return L + [f'qstr_omcs_{k} {txt(v)}' for k, v in texts]

    def trig(L):
        want = asm(['call_script oso_op_tick'], 'tick'); hit = [i for i in range(2, len(L)) if L[i].strip() and parse_block(L[i].split(), 1)[0] == want]
        if len(hit) != 1 or float(L[hit[0]].split()[0]) != OSO.OP_TICK_HOURS:
            raise PortError(f'OSO 1시간 트리거 {len(hit)}개')
        L[hit[0]] = L[hit[0]].split()[0] + '  ' + blk(['call_script oso_op_tick', 'call_script omcs_tick'], 'tick') + ' '
        return L

    def menus(L):
        i = next(k for k, x in enumerate(L) if x.split()[:1] == [CAMP_MENU]); n = L[i].split()[-1]; s = ' ' + L[i + 1] + ' '
        if s.count(f' {CAMP_BEFORE} ') != 1:
            raise PortError(f'{CAMP_MENU}에 {CAMP_BEFORE}가 하나가 아니다')
        L[i] = L[i][:L[i].rindex(n)] + str(int(n) + 1)
        cond = blk(['call_script omcs_avail', 'eq reg0 0'], 'camp'); cons = blk(['assign omcs_remote 1', 'assign oso_confirm 0', f'start_presentation {OU.HQ}'], 'camp')
        p = s.index(f' {CAMP_BEFORE} ') + 1
        L[i + 1] = (s[:p] + f'{CAMP_OPT} {cond} {txt(dict(texts)["camp"])} {cons} . ' + s[p:])[1:-1]
        i = next(k for k, x in enumerate(L) if x.split()[:1] == [OSO.MENU]); t = L[i].split(); head, j = parse_block(t, 4)
        if j != len(t) - 1 or int(L[1]) != len(N['menu']):
            raise PortError('menus.txt 구조')
        L[i] = ' '.join(t[:4] + block_tokens(head + asm(['call_script omcs_sh_head'], 'stronghold head')) + [t[-1]])
        for m, w in OX.MENUS.items():      # 플레이어 전투의 끝(P33)
            i = next(k for k, x in enumerate(L) if x.split()[:1] == [m]); t = L[i].split(); head, j = parse_block(t, 4)
            if j != len(t) - 1:
                raise PortError(f'{m} 구조')
            L[i] = ' '.join(t[:4] + block_tokens(asm([f'call_script omcs_pb_end {w}'], m) + head) + [t[-1]])
        L[1] = L[1].replace(L[1].strip(), str(len(N['menu']) + 1))
        return L + OA.menu_lines(blk, txt)

    def pres(L):
        if int(L[1]) != len(N['prsnt']):
            raise PortError('presentations.txt 개수')
        mesh = {n: k for k, n in enumerate(x.split()[0] for x in read_lines(os.path.join(src, 'meshes.txt')) if x.startswith('mesh_'))}
        scr, e_ld, e_ev = OU.presentations(P_, mesh, OM.skill_ids(src, [s for s, _, _ in OM.SKILLS]))
        L[1] = L[1].replace(L[1].strip(), str(len(N['prsnt']) + len(OU.NEW_PRSNT)))
        i = next(k for k, x in enumerate(L) if x.split()[:1] == [OSO.SETTINGS])
        for k, iv, add in ((i + 1, '-60.000000', e_ld), (i + 3, '-62.000000', e_ev)):
            t = L[k].split(); ops, end = parse_block(t, 1)
            if t[0] != iv or end != len(t):
                raise PortError(f'{OSO.SETTINGS} 트리거 구조')
            L[k] = f'{iv}  ' + ' '.join(block_tokens(ops + asm(add, 'oso settings'))) + ' '
        i = next(k for k, x in enumerate(L) if x.split()[:1] == [CH.PRSNT]); c_ld, c_ev = CH.omcs_entry(mesh)       # OSO_20 치트 화면의 예산 버튼
        for k, iv, add in ((i + 1, '-60.000000', c_ld), (i + 3, '-62.000000', c_ev)):
            t = L[k].split(); ops, end = parse_block(t, 1)
            if t[0] != iv or end != len(t):
                raise PortError(f'{CH.PRSNT} 트리거 구조')
            L[k] = f'{iv}  ' + ' '.join(block_tokens(ops + asm(add, 'oso cheat'))) + ' '
        for n in OU.NEW_PRSNT:
            L += ['', f'{n} 0 {mesh["mesh_load_window"]} {len(scr[n])}', *[f'{iv}  {blk(o, n)} ' for iv, o in zip(('-60.000000', '-61.000000', '-62.000000', '-63.000000'), scr[n])]]
        return L
    edit('quick_strings.txt', qs); edit('simple_triggers.txt', trig); edit('menus.txt', menus); edit('presentations.txt', pres)


def main():
    a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out'); a.add_argument('--update-ranges', action='store_true')
    a.add_argument('--layout', default=DEF_LAYOUT); a.add_argument('--update-layout', action='store_true')
    o = a.parse_args(); lay = None
    if os.path.exists(o.layout):
        with open(o.layout, encoding='utf-8') as f:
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
        grown = lay is None or (r['layout']['base'] == lay['base'] and r['layout']['vars'][:len(lay['vars'])] == lay['vars'])
        if o.update_layout and grown:
            with open(o.layout, 'w', encoding='utf-8') as f:
                json.dump(r['layout'], f, ensure_ascii=False, indent=1); f.write('\n')
            print('  배치 고정 목록 갱신:', o.layout)
        else:
            # 저장하지 않은 채 성공으로 끝나면 새 변수의 순서가 고정 목록에 남지 않는다: 실패 종료(port_features의 PF-C08과 같은 규칙, 2차 BLD-C02)
            raise SystemExit(f'중단: 결과가 배치 고정 목록({o.layout})과 다름. 새 변수가 끝에 더해진 것이면 이 생성기를 --update-layout으로 한 번 돌려 저장하고 목록을 커밋할 것')


if __name__ == '__main__':
    main()
