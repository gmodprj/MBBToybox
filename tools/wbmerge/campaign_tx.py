"""Patch just the existing shop/folio triggers after the supply release."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE/'tianxuan')]
import wbfmt as W
import supply_shop as S
from ime25 import Mixed, LateMixed, FOLIO, SHOP
from ime22_test import modify
from protect import ROOT


def frame_pair():
    # In-memory replay of the two IME compilers. Do not write their old output paths.
    frames = {}
    for variant in (Mixed, LateMixed):
        v = variant('campaign_in_memory')
        v.compose = v.composer()
        v.keyboard_fn = v.keyboard()
        for head in (FOLIO, SHOP):
            v.patch(head, v.presentations)
            frames[variant, head] = modify(v.p, v.p.index(head)+2, True)
    return frames


def popup(ops, patch):
    """Reuse the same query, price, page and item positions as the main grid.
    Only receipt buttons take input. Keep the selected column visible on either side.
    """
    asm = patch.asm
    S.require(ops[41:390] == asm(*S.review()) and ops[391:392] == asm('call_script uis_count')
              and ops[756][0] == 913 and ops[873:874] == asm('create_text_overlay reg1 qstr_uis_page 16')
              and ops[23:41] == ops[400:418], 'unexpected UIS layout')
    # WSE2 draws 3-D inventory icons *after* flat meshes. Reuse just the visible
    # part of the frozen page instead of placing an opaque mask over all 35.
    S.require(ops[819][0]==944 and ops[831][0]==500 and ops[852][0]==926,'item layout')
    troop = S.U.T
    grid = asm(S.get(':l15','sel'), S.get(':l55','cells'),
               'val_min :l55 35', 'assign :l51 706', 'assign :l56 0',
               'store_sub :l57 :l15 1', 'try_for_range :l12 0 :l55',
               'store_mod :l14 :l12 7', 'ge :l14 5',
               f'store_add :l19 :l12 {S.U.ITM}',f'troop_slot_eq {troop} :l19 :l57',
               'assign :l51 294','assign :l56 2','end_try',
               'try_for_range :l12 0 :l55','store_mod :l14 :l12 7',
               'val_sub :l14 :l56', 'is_between :l14 0 5',
               f'store_add :l19 :l12 {S.U.ITM}',f'troop_get_slot :l2 {troop} :l19',
               'store_div :l13 :l12 7', 'store_mul :l16 :l14 84',
               'try_begin','eq :l56 0','val_add :l16 15',
               S.E,'val_add :l16 565','end_try')
    plane = ops[23][1][1]

    def panel(x, y, w, h, color, alpha=255):
        return [f'create_mesh_overlay reg1 {plane}', f'overlay_set_color reg1 {color}',
                f'overlay_set_alpha reg1 {alpha}', f'position_set_x 2 {w*50}',
                f'position_set_y 2 {h*50}', 'overlay_set_size reg1 2',
                *S.placed(x, y)]

    # Inventory icons can be nearly black in the engine. Keep the price on a
    # dark strip, lighten just the icon well and keep the native hit target.
    plate = asm('store_add :l58 :l16 2','store_add :l59 :l17 17',
                *panel(':l58',':l59',80,59,0xA58B61,180))
    S.require([x[1][-1] for x in ops[840:842]]==[600,600],'price glyphs')
    for i in (840,841):
        ops[i][1][-1] = 745
    grid += ops[753:756] + [[911, ops[756][1][:2]]] + ops[757:763] + plate + ops[765:828]
    grid += ops[832:853] + asm('end_try')
    backdrop = ops[391:498] + grid + ops[870:880]
    ops[765:765] = plate
    # l51..l59 are local to the load trigger. No persistent state added.
    backdrop += asm('store_sub :l52 :l51 267', 'store_sub :l53 :l51 103',
                    'store_add :l54 :l51 103',
                    *panel(0, 0, 1000, 750, 0x1c140b, 94),
                    *panel(':l52', 145, 534, 468, 0x462b19), 'val_add :l52 4',
                    *panel(':l52', 149, 526, 460, 0xf0e2be),
                    *panel(':l52', 530, 526, 2, 0x8d683e, 165))
    # Keep the receipt, action guards and account signature from supply_shop.
    ys = {690:551, 575:487, 512:442, 456:406, 390:352, 332:309, 230:246, 24:186}
    xs = {'500':':l51', '400':':l53', '600':':l54'}
    review = []
    for line in S.review():
        if line.startswith('position_set_x 1 '):
            line = 'position_set_x 1 '+xs[line.split()[-1]]
        elif line.startswith('position_set_y 1 '):
            line = 'position_set_y 1 '+str(ys[int(line.split()[-1])])
        elif line in ('position_set_x 2 1000', 'position_set_y 2 1000'):
            line = line.replace('1000','825')
        review.append(line)
    # All active slot IDs are cleared in review() before creating the two buttons.
    ops[23:390] = backdrop + asm(*review)


def apply(dst):
    folder = Path(dst).resolve()
    path = folder/'presentations.txt'
    S.require(folder.is_relative_to(ROOT/'build/campaign') and folder.name != 'base'
              and 'modules' not in (p.lower() for p in folder.parts)
              and path == path.resolve() and path.stat().st_nlink == 1, 'isolated tables only')
    table = W.read_lines(path)
    frames = frame_pair()
    for head in (FOLIO, SHOP):
        row = table.index(head)
        ops = modify(table, row+2, True)
        old = frames[Mixed, head]
        pos, = [i for i in range(len(ops)) if ops[i:i+len(old)] == old]
        ops[pos:pos+len(old)] = frames[LateMixed, head]
        table[row+2] = table[row+2].split()[0]+'  '+' '.join(W.block_tokens(ops))+' '
        if head == SHOP:
            body = modify(table, row+1, True)
            popup(body, S.Patch(W.load_names(folder)))
            table[row+1] = table[row+1].split()[0]+'  '+' '.join(W.block_tokens(body))+' '
    W.write_lines(path, table)
