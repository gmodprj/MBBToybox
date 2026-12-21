"""Recheck books and direct shot branches against the assembled overlay."""
from battle19 import *
import shot,books,rules_test
from catalog import Catalog

def verify(root,out):
    c=Catalog()
    shot.WORK=out
    helpers,shots=shot.source(c)
    scripts=rows(root,'scripts.txt')
    items=rows(root,'item_kinds1.txt')
    mapping={x:(13<<56)+(scripts.index('tx_speed_'+str(x&shot.MASK)+' -1')-2)//2 for x in helpers}
    def remap(ops):return [op(n,*[mapping.get(v,v) for v in a]) for n,a in ops]
    for x,ops in helpers.items():
        assert modify(scripts,3+(mapping[x]&shot.MASK)*2)==remap(ops)
    for i,ops in shots.items():
        j=next(k for k,r in enumerate(items) if r.strip().startswith('itm_tx_%04d '%i))
        row=items[j+3+int(bool(c.blocks[i][0]))].split()
        assert float(row[0])==-51 and parse_block(row,1)==(remap(ops),len(row))
    shot.verify(c,helpers,shots)
    init=modify(scripts,scripts.index('initialize_item_info -1')+1)
    skill=modify(scripts,scripts.index('game_get_skill_modifier_for_troop -1')+1)
    readbook=parse_block(rows(root,'simple_triggers.txt')[89].split(),1)[0]
    menus=rows(root,'menus.txt')
    choices=books.camp_menu.parse_opts(menus[next(i for i,r in enumerate(menus) if r.startswith('menu_camp_action_read_book '))+1])
    for n,level in enumerate(books.INT):
        item=I+3146+n
        effect=books.REWARDS[n]
        assert op(507,item,4,level) in init
        if n<7:
            _,cond,_,action,_=choices[n]
            for ops in [cond,action]:
                j=ops.index(op(150,item))
                assert ops[j+1:j+3]==[op(547,item,3,0),setv(L,item)]
            j=readbook.index(op((1<<30)|31,G+289,item))
            assert readbook[j+1:j+3]==[eq(G+289,I+77+n),op(1521,T,effect,1) if n!=3 else op(1520,T,2,1)]
        else:
            j=skill.index(op(1,(13<<56)+454,L,item))
            assert skill[j-1]==eq(L+1,effect)
            assert skill[j+1:j+3]==[op(32,REG,0),op(2105,L+2,1)]
    print('7 reading choices and rewards, 3 reference inventory checks OK')
    rules_test.WORK=out
    rules_test.events(source=root)
