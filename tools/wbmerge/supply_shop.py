"""Postprocess the Complete shop and Qualis pouch on a staged copy."""
from pathlib import Path
from types import SimpleNamespace
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wbfmt as W
import uis_patch as U
import qualis_stack as Q

WORDS = {
    'review': '구매 확인',
    'cash': '소지금에서 {reg6} 디나르 결제',
    'fund': '기사단 자금에서 {reg6} 디나르 결제',
    'normal': '할인 {reg5}%',
    'fixed': '고정가 500 디나르, 할인 {reg5}%',
    'price': '개당 {reg3} 디나르, 수량 {reg4}개',
    'after': '결제 후 잔액 {reg7} 디나르, 소지품 빈칸 {reg8}칸',
    'cancel': '취소하면 선택한 물품으로 돌아갑니다.',
    'confirm': '결제',
    'refresh': '조건이 바뀌었습니다. 다시 선택하세요.',
    'limit': '합계 한도 초과',
    'reduce': '수량을 줄이세요.',
    'gems': '총 {reg4}개, 주머니 {reg1}개, 낱개 {reg3}개',
    'max': '소지품 빈칸 {reg2}칸, 최대 {reg5}개',
    'keep': '꺼낸 보석은 자동으로 넣지 않습니다.',
    'first': '보석을 지불할 때는 주머니부터 씁니다.',
}
PREFIX = 'qstr_supply_shop_'
E = U.ELSE
get, put = U.slot_get, U.slot_set


def require(ok, why):
    if not ok:
        raise ValueError(why)


def ov(key, val):
    return f'troop_set_slot {U.T} {U.OV[key]} {val}'


def at(key, val):
    return f'troop_slot_eq {U.T} {U.SLOT[key]} {val}'


def placed(x, y):
    return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', 'overlay_set_position reg1 1']


def label(key, y, color=0, scale=1000):
    q = key if key.startswith('qstr_') else PREFIX + key
    return [f'create_text_overlay reg1 {q} 16', f'overlay_set_color reg1 {color}',
            f'position_set_x 2 {scale}', f'position_set_y 2 {scale}', 'overlay_set_size reg1 2',
            *placed(500, y)]


def button(q, x, key):
    return [f'create_game_button_overlay reg1 {q}', *placed(x, 24), ov(key, 'reg1')]


def total(unit, qty, dest):
    return [f'store_div :l19 {U.MUL_LIMIT} {qty}', f'assign {dest} 0',
            'try_begin', f'!gt {unit} :l19', f'store_mul {dest} {unit} {qty}', 'end_try']


def percent(mult):
    # floor(a*b/100), without the much larger intermediate a*b.
    return ['store_mod :l10 :l3 100', 'val_div :l3 100', f'val_mul :l3 {mult}',
            f'val_mul :l10 {mult}', 'val_div :l10 100', 'val_add :l3 :l10']


def signature():
    # During confirmation only, combine account (0/1), quantity (1..100)
    # and modifier (0..42) into one receipt field. Other fields hold item and total.
    return [get(':l16', 'pay'), 'val_mul :l16 1000', get(':l17', 'qty'), 'val_add :l16 :l17',
            'val_mul :l16 100', get(':l17', 'imod'), 'val_add :l16 :l17']


def review():
    return [
        put('cells', 0), ov('bigicon', -1), ov('buy', -1),
        *label('review', 690, scale=1200),
        get(':l0', 'sel'), put('res_qty', ':l0'), 'val_sub :l0 1',
        get(':l1', 'qty'), get(':l2', 'imod'), get(':l3', 'pay'),
        *signature(), put('res_imod', ':l16'),
        'str_store_item_name 1 :l0', *U.prefix(':l2'), *label('qstr_uis_name', 575, U.SEL_COLOR),
        get('reg5', 'disc'), 'try_begin', 'eq :l0 itm_baggage_train', *label('fixed', 512),
        E, *label('normal', 512), 'end_try',
        'call_script uis_price :l0 :l2', 'assign reg3 reg0', 'assign reg4 :l1',
        *label('price', 456), *total('reg3', ':l1', ':l4'), put('res_total', ':l4'),
        'call_script uis_balance :l3', 'store_sub reg7 reg0 :l4',
        'store_free_inventory_capacity :l5 trp_player', 'store_sub reg8 :l5 :l1',
        'assign reg6 :l4',
        'try_begin', 'eq :l4 0', *label('limit', 390, U.ERR_COLOR), *label('reduce', 332),
        E, 'try_begin', 'eq :l3 1', *label('fund', 390, U.SEL_COLOR),
        E, *label('cash', 390, U.SEL_COLOR), 'end_try',
        'try_begin', '!ge reg7 0', 'eq :l3 1', *label('qstr_uis_no_funds', 332, U.ERR_COLOR),
        E, '!ge reg7 0', *label('qstr_uis_no_gold', 332, U.ERR_COLOR),
        E, '!ge reg8 0', *label('qstr_uis_no_space', 332, U.ERR_COLOR),
        E, *label('after', 332), *button(PREFIX+'confirm', 400, 'buy'),
        'end_try', 'end_try', *label('cancel', 230, scale=900),
        *button('qstr_qgp_cancel', 600, 'close'),
    ]


def buy_guard(n, marker):
    # Preserve the existing P6 guards and reuse the *live* filter, including
    # unique items, locks, price cap, category, and translated search.
    valid = [get(':l12', 'res'), put('res', 5), put('sel', 0),
             f'is_between :l0 1 {n}', f'!eq :l0 {marker}', get(':l1', 'qty'),
             'is_between :l1 1 101', get(':l5', 'imod'), get(':l7', 'pay'),
             'is_between :l7 0 2', 'try_begin', 'eq :l7 1', '!' + at('funds', 1),
             'assign :l7 -1', 'end_try', 'ge :l7 0',
             'assign :l9 0', 'try_begin', at('hasq', 1), '!str_is_empty 70',
             'str_store_string 9 70', 'assign :l9 1', 'end_try',
             'call_script uis_match :l0 :l9', 'eq reg0 1',
             'item_get_type :l13 :l0', 'assign :l14 0']
    for i in U.IM.SHOP_ORDER:
        valid += ['try_begin', f'eq :l5 {i}', *U.stage_ops(i, ':l0', ':l13', ':l15'),
                  'assign :l14 1', 'end_try']
    return valid + ['eq :l14 1', 'store_add :l11 :l0 1']


class Patch:
    def __init__(self, names):
        self.m = SimpleNamespace(kinds=dict(U.KINDS), N=names)

    def asm(self, *lines):
        return U.assemble(lines, self.m, 'supply_shop')

    def replace(self, ops, old, new):
        src = self.asm(*old)
        hits = [i for i in range(len(ops)) if ops[i:i+len(src)] == src]
        require(len(hits) == 1, f'expected one {old}, found {hits}')
        i, = hits
        ops[i:i+len(src)] = self.asm(*new)

    def script(self, name, ops):
        if name == 'uis_price':
            for m in (':l4', ':l2', ':l6'):
                self.replace(ops, [f'val_mul :l3 {m}', 'val_div :l3 100'], percent(m))
        elif name == 'uis_totals':
            self.replace(ops, ['store_mul :l2 reg0 :l1'], total('reg0', ':l1', ':l2'))
            for slot, word in [('sum','limit'), ('after','reduce')]:
                read = f'troop_get_slot :l6 {U.T} {U.OV[slot]}'
                self.replace(ops, [read], ['try_begin', 'eq :l2 0', f'str_store_string 1 {PREFIX}{word}', 'end_try', read])
        elif name == 'uis_buy':
            items = self.m.N['itm']
            self.replace(ops, ['val_sub :l0 1'], ['val_sub :l0 1', *buy_guard(len(items), items.index(Q.POUCH))])
            before = 'call_script uis_balance :l7'
            self.replace(ops, [before], [
                'assign :l10 1', 'try_begin', 'eq :l12 4', 'assign :l10 0',
                *signature(), at('res_imod', ':l16'), at('res_qty', ':l11'), at('res_total', ':l2'),
                'assign :l10 1', 'end_try', 'eq :l10 1', put('sel', ':l11'), before])
        else:
            body = Q.script_bodies()[name]
            require(ops == self.asm(*body), f'unexpected {name} definition')
            count = f'store_item_kind_count :l8 {Q.GEM} trp_player'
            extra = []
            if name == 'qgp_take':
                extra = [count, 'val_add :l8 qgp_pouch', 'ge :l8 :l0']
            if name == 'qgp_take_out':
                i = body.index('try_for_range :l2 0 :l0')
                body[i:i] = ['gt :l0 0', count]
                i = body.index('val_sub qgp_pouch :l0')
                body[i:i] = [count.replace(':l8', ':l9'), 'store_sub :l0 :l9 :l8', 'gt :l0 0']
            ops[:] = self.asm(body[0], 'try_begin', 'gt :l0 0', *extra, *body[1:], 'end_try')

    def shop(self, stamp, ops):
        armed = at('res', 4)
        refresh = ['close_item_details', 'start_presentation prsnt_uis_main']
        disarm = [ov('buy', -1), ov('close', -1)]
        back = [*disarm, put('res', 0), *refresh]
        if stamp == -60:
            require(ops[3:5] == self.asm('call_script uis_init', 'call_script uis_count')
                    and ops[29:31] == self.asm('position_set_y 1 14','overlay_set_position reg1 1'),
                    'shop frame changed')
            # A new load may follow a save or a rejected selection.
            n = len(self.m.N['itm'])
            validate = [get(':l0', 'sel'), 'try_begin', f'!is_between :l0 0 {n+1}',
                        put('sel', 0), put('res', 5), 'end_try',
                        'try_begin', armed, '!gt :l0 1', put('sel', 0), put('res', 5), 'end_try',
                        get(':l1', 'qty'), 'val_min :l1 100', 'val_max :l1 1', put('qty', ':l1')]
            self.replace(ops, ['call_script uis_price :l2 0'], [
                'assign :l50 0', 'try_begin', 'eq :l18 :l15', get(':l50', 'imod'),
                'end_try', 'call_script uis_price :l2 :l50'])
            self.replace(ops, ['create_game_button_overlay reg1 qstr_uis_buy'],
                         [f'create_game_button_overlay reg1 {PREFIX}review'])
            bad = ['try_begin', at('res', 5), *label('refresh', 100, U.ERR_COLOR, 800), 'end_try']
            ops[:] = (ops[:4] + self.asm(*validate, 'try_begin', armed, 'gt :l0 1')
                      + ops[13:31] + self.asm(*review(), E) + ops[4:] + self.asm(*bad, 'end_try'))
        elif stamp == -61:
            ops[:] = (self.asm('try_begin', armed, 'try_begin', 'key_clicked 1', *back, 'end_try', E)
                      + ops + self.asm('end_try'))
        elif stamp == -62:
            self.replace(ops, ['call_script uis_buy'], [
                ov('buy', -1), get(':l3', 'sel'), 'gt :l3 1', put('res', 4)])
            # Preserve tx_ime22 composition, focus, and existing Find handlers.
            # If the visible search changed, route actions to Find before a
            # pending result can leave this page or turn into a purchase.
            pending = [
                'try_begin', 'assign :l20 0',
                *[x for key in ('buy','next','prev','imodbox','pay','qtybox') for x in (
                    'try_begin', f'troop_slot_eq {U.T} {U.OV[key]} :l0', 'assign :l20 1', 'end_try')],
                get(':l21', 'cells'), 'try_for_range :l22 0 :l21',
                f'store_add :l23 :l22 {U.OVC}', f'troop_slot_eq {U.T} :l23 :l0',
                'assign :l20 1', 'end_try', 'eq :l20 1',
                f'troop_get_slot :l24 {U.T} {U.OV["box"]}', 'ge :l24 0',
                'str_store_overlay_text 1 :l24', 'str_store_trim 2 1',
                'try_begin', at('lock', 0), 'troop_slot_eq trp_tx_0917 127 1',
                'str_store_trim 2 37', 'end_try',
                'str_compare :l25 2 70 0', '!eq :l25 0',
                f'troop_get_slot :l0 {U.T} {U.OV["find"]}', 'end_try']
            accept = [f'troop_slot_eq {U.T} {U.OV["buy"]} :l0', *disarm, 'call_script uis_buy', *refresh]
            cancel = [f'troop_slot_eq {U.T} {U.OV["close"]} :l0', *back]
            ops[:] = (ops[:2] + self.asm('try_begin', 'ge :l0 0', 'try_begin', armed, 'try_begin',
                      *accept, E, *cancel, 'end_try', E, *pending) + ops[2:] + self.asm('end_try', 'end_try'))

        elif stamp == -63:
            old = ['call_script uis_price :l7 0', 'show_item_details :l7 0 reg1']
            self.replace(ops, old, [
                'store_add :l10 :l7 1', 'try_begin', at('sel', ':l10'),
                get(':l11', 'imod'), 'gt :l11 0', 'call_script uis_price :l7 :l11',
                'show_item_details_with_modifier :l7 :l11 0 reg1', E, *old, 'end_try'])

    def pouch(self, stamp, ops):
        stop = ['assign qgp_ov_ok -1', 'assign qgp_ov_cancel -1', 'assign qgp_ov_box -1']
        if stamp == -60:
            self.replace(ops, ['create_text_overlay reg1 qstr_qgp_have 16', *placed(500,500)], [
                f'store_item_kind_count reg3 {Q.GEM} trp_player', 'store_add reg4 reg1 reg3',
                'assign reg5 reg1', 'val_min reg5 reg2', 'val_max reg5 0',
                *label('gems', 565, U.SEL_COLOR), *label('max', 505),
                *label('keep', 333, scale=900), *label('first', 300, scale=900)])
        elif stamp == -61:
            self.replace(ops, ['key_clicked 1'], ['key_clicked 1', *stop])
        elif stamp == -62:
            for key in ('ok', 'cancel'):
                op = 'eq :l0 qgp_ov_' + key
                self.replace(ops, [op], [op, *stop])
            self.replace(ops, ['val_max qgp_take_n 1'], [])
            ops[:] = ops[:2] + self.asm('try_begin', 'ge :l0 0') + ops[2:] + self.asm('end_try')


TARGETS = ('uis_buy', 'uis_price', 'uis_totals', 'qgp_take', 'qgp_give', 'qgp_take_out')


def apply(dst):
    dst = Path(dst).resolve()
    build = Path(__file__).resolve().parents[2]/'build'
    require('modules' not in {x.lower() for x in dst.parts} and dst not in {
        (build/sub).resolve() for sub in ('supply/base','tx_flags/module','order_ux/module','complete_checks/candidate')
    }, 'use a staged copy')
    paths = [dst/(s+'.txt') for s in ('scripts', 'presentations', 'quick_strings')]
    for file in paths:
        require(not file.is_symlink() and file.stat().st_nlink == 1, 'linked output')
    scripts, screens, quick = map(W.read_lines, paths)
    names = W.load_names(dst)
    require(names['prsnt'][82:84] == [U.PRSNT, Q.PRSNT]
            and int(quick[0]) == len(names['qstr']) and quick[-1] == '', 'wrong input')
    require(not any(n.startswith(PREFIX) for n in names['qstr']), 'already patched')
    for k, v in WORDS.items():
        require(U.font_ok('{!}'+v), 'font: '+v)
        names['qstr'].append(PREFIX+k)
    quick[0] = quick[0].replace(quick[0].strip(), str(len(names['qstr'])))
    quick[-1:] = [PREFIX+k+' '+U.txt('{!}'+v) for k,v in WORDS.items()] + ['']
    patch = Patch(names)
    for name in TARGETS:
        row, = [i+1 for i,s in enumerate(scripts) if s.strip() == name+' -1']
        tok = scripts[row].split()
        ops, end = W.parse_block(tok,0)
        require(end == len(tok), name)
        patch.script(name,ops)
        scripts[row] = ' '+' '.join(W.block_tokens(ops))+' '
    for name, upgrade in ((U.PRSNT,patch.shop),(Q.PRSNT,patch.pouch)):
        row, = [i for i,s in enumerate(screens) if s.startswith(name+' ')]
        for j in range(1, 5 if name == U.PRSNT else 4):
            tok = screens[row+j].split()
            ops, end = W.parse_block(tok,1)
            require(end == len(tok) and float(tok[0]) == -59-j, name)
            upgrade(-59-j,ops)
            screens[row+j] = tok[0]+'  '+' '.join(W.block_tokens(ops))+' '
    for path, lines in zip(paths,(scripts,screens,quick)):
        W.write_lines(path,lines)
