"""Complete용 요새 공용 설정의 중복 확인과 프리셋 대상 표시."""
from pathlib import Path

import oso_preset as ps
import oso_sets as se
import wbfmt as W
from pf_hooks import Module, assemble


def overflow(reg):
    # 전체 후보는 인원 표시가 없어 3000~3600의 모집 영역 뒤에 이어 쓸 수 있다.
    return ['try_begin', f'ge {reg} {ps.P_OK}', f'val_add {reg} {ps.CCNT-ps.P_OK}', 'end_try']


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def apply(dst):
    dst = Path(dst).resolve()
    require('modules' not in (x.lower() for x in dst.parts), 'work copy only')
    q, p, s = (dst/(key+'.txt') for key in ('quick_strings', 'presentations', 'scripts'))
    for path in (q, p, s):
        require(path.resolve() == path and path.stat().st_nlink == 1, path)
    m = Module(dst, W.load_names(dst))
    troops = m.N['trp']
    count = len(troops)
    stop = troops.index('trp_tx32_rel')
    require(troops[stop:] == ['trp_tx32_'+k for k in ('rel', 'ext', 'state', 'dpl')], 'TX32 boundary')
    cap = ps.P_OK - ps.CAND + ps.CMAX
    nonheroes = sum(not int(row.split()[4]) & 16 for row in W.read_lines(dst/'troops.txt')
                    if row.startswith('trp_'))
    require(nonheroes < cap, 'review candidate capacity')
    qs = W.read_lines(q)
    require(qs.pop() == '', 'strings terminator')
    require(int(qs[0]) == len(qs)-1 == len(m.N['qstr']), 'strings')
    require(not any(x.startswith('qstr_sfort_') for x in m.N['qstr']), 'already applied')
    data = {
        'load': '공용 설정 {reg1}번 · {s3} 파일의 설정을 불러옵니다.^치트는 사용 중일 때만 바뀝니다.',
        'save': '공용 설정 {reg1}번 · {s3}^현재 설정으로 덮어씁니다. 저장할 이름은 {s23}입니다.',
        'del': '공용 설정 {reg1}번 · {s3}^삭제하면 모든 세이브에서 이 파일을 쓸 수 없습니다.',
        'empty': '이 자리에 만들려면 구성을 누르세요.',
        'patrol': '순찰대 {reg1}번 · {s1}',
        'army': '군대 {reg1}번 · {s1}',
        'shared': '삭제하면 모든 세이브에서 이 프리셋을 쓸 수 없습니다.',
        'et1': '순찰대 프리셋 구성 · 공용 {reg1}번',
        'et2': '군대 프리셋 구성 · 공용 {reg1}번',
    }
    for key, text in data.items():
        name = 'qstr_sfort_'+key
        m.N['qstr'].append(name)
        qs.append(name+' '+text.replace(' ', '_').encode('utf8').decode('latin1'))
    qs[0] = W.header_like(qs[0], len(qs)-1)
    qs.append('')

    def replace(ops, old, new):
        target = assemble(old, m, 'fort')
        hits = [i for i in range(len(ops)) if ops[i:i+len(target)] == target]
        require(len(hits) == 1, (old, hits))
        i = hits[0]
        ops[i:i+len(target)] = assemble(new, m, 'fort')

    def patch(rows, index, start, transform):
        tokens = rows[index].split()
        ops, end = W.parse_block(tokens, start)
        require(end == len(tokens), rows[index][:60])
        transform(ops)
        rows[index] = ' '.join(tokens[:start] + W.block_tokens(ops))

    def duplicate(ops):
        # reg0은 예전처럼 일치한 자리. reg1=1이면 파일은 아직 쓰지 않았다.
        old = ['try_begin', '!ge :l2 0', 'assign :l2 :l3', 'end_try', 'assign :l5 -1',
               'ge :l2 0', 'call_script oso_set_write :l2', 'call_script oso_set_reg :l2', 'assign :l5 :l2']
        replace(ops, old, ['try_begin', 'ge :l2 0', 'assign reg1 1', 'assign :l5 :l2',
                           'else_try_begin', 'assign :l2 :l3', *old[4:], 'assign reg1 0', 'end_try'])

    def event(ops):
        action = ['call_script oso_set_new', 'try_begin']
        replace(ops, action, [*action, 'ge reg0 0', 'eq reg1 1',
                               f'troop_set_slot {se.S3} {se.SEL_SLOT} reg0',
                               f'assign oso_confirm {se.CF_SAVE}', 'else_try_begin'])

    def label(key, flag=16):
        return f'create_text_overlay reg20 qstr_{key} {flag}'

    def settings(ops):
        for key in ('load', 'save', 'del'):
            name = [f'str_store_troop_name_plural 23 {se.S3}'] if key == 'save' else []
            replace(ops, [label('oso_fs_cf_'+key)],
                    ['store_add reg1 :l30 1', *name, label('sfort_'+key)])

    def presets(ops):
        replace(ops, [label('oso_ps_sel_empty')], [label('sfort_empty')])
        replace(ops, [label('oso_ps_cf_del')], ['store_add reg1 :l33 1', 'try_begin', 'eq :l30 2',
                label('sfort_army'), 'else_try_begin', label('sfort_patrol'), 'end_try'])
        replace(ops, [label('oso_ps_cf_del2')], [label('sfort_shared')])

    def editor(ops):
        for key in ('et1', 'et2'):
            replace(ops, [label('oso_ps_'+key, 65552)],
                    [f'troop_get_slot reg1 {ps.E} {ps.EIDX}', 'val_add reg1 1', label('sfort_'+key, 65552)])
        block = [f'store_add :l42 :l41 {ps.CAND}', f'troop_get_slot :l43 {ps.E} :l42',
                 f'store_add :l42 :l41 {ps.CCNT}', f'troop_get_slot reg2 {ps.E} :l42']
        for r in range(ps.ROWS):
            prefix = [f'store_add :l41 :l40 {r}', 'gt :l33 :l41']
            replace(ops, prefix + block, [*prefix, block[0], *overflow(':l42'), block[1],
                    'try_begin', '!eq oso_ch_preset 1', *block[2:], 'end_try'])

    def click(ops):
        for r in range(ps.ROWS):
            old = [f'val_add :l3 {ps.CAND+r}', f'troop_get_slot :l4 {ps.E} :l3']
            replace(ops, old, [old[0], *overflow(':l3'), old[1]])

    def candidates(ops):
        replace(ops, ['try_for_range :l1 1 3124', f'!ge :l0 {ps.CMAX}'],
                [f'try_for_range :l1 1 {stop}', f'!ge :l0 {cap}'])
        old = [f'store_add :l4 :l0 {ps.CAND}', f'troop_set_slot {ps.E} :l4 :l1',
               f'store_add :l4 :l0 {ps.CCNT}', f'troop_set_slot {ps.E} :l4 0']
        replace(ops, old, [old[0], *overflow(':l4'), old[1]])

    def bounds(ops, changes):
        for prefix, limit in changes:
            replace(ops, [prefix+' 3124'], [f'{prefix} {limit}'])

    scr = W.read_lines(s)
    patch(scr, scr.index('oso_set_new -1')+1, 0, duplicate)
    patch(scr, scr.index('oso_ps_cands -1')+1, 0, candidates)
    for name, changes in {
        'oso_ei_head': [('gt :l8', count)],
        'oso_ei_export': [('dict_set_int :l3 20', count)],
        'oso_ei_import': [('gt :l10', count), ('!is_between :l21 1', stop)],
        'oso_ps_load': [('!ge :l10', stop)],
    }.items():
        patch(scr, scr.index(name+' -1')+1, 0, lambda ops: bounds(ops, changes))
    pre = W.read_lines(p)
    for screen, trig, fn in [(se.PRSNT, 60, settings), (se.PRSNT, 62, event),
                             (ps.PRESETS, 60, presets), (ps.PEDIT, 60, editor), (ps.PEDIT, 62, click)]:
        i, = [j for j, row in enumerate(pre) if row.startswith(screen+' ')]
        j, = [j for j in range(i+1, i+4) if pre[j].startswith(f'-{trig}.')]
        patch(pre, j, 1, fn)
    for path, rows in [(q, qs), (p, pre), (s, scr)]:
        W.write_lines(path, rows)
    return {'screens': 3, 'scripts': 6, 'strings': len(data)}
