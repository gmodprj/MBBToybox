"""Approved DFES A and NFR A. Store screen-local indices only in overlay slots."""
from nation32 import *
import nfr_ui as U

def screen(m,n):
    j=next(i for i,s in enumerate(m.pr) if s.startswith(n+' '))
    return [m.decode(' '.join(x.split()[1:])) for x in m.pr[j+1:j+1+int(m.pr[j].split()[-1])]]

def paged(m,n):
    a,b,c=screen(m,n)
    cheat=n.endswith('cheat')
    df=n=='prsnt_dfes'
    st,slot,btn=(S,89,60) if df else (F,781 if cheat else 780,413)
    y=559 if df else 633 if cheat else 626
    tabs=[f'troop_get_slot :l70 {st} {slot}']
    branches=[]
    for i in range(3):
        x=[236,500,764][i] if not cheat else [120,255,390][i]
        w=220 if not cheat else 132
        q=f'qstr_tx32_{"short" if cheat else "group"}{i}'
        tabs += [f'create_game_button_overlay reg20 {q}',f'position_set_x 1 {w}','position_set_y 1 29','overlay_set_size reg20 1',
                 f'position_set_x 1 {x}',f'position_set_y 1 {y}','overlay_set_position reg20 1',f'troop_set_slot {st} {btn+i} reg20',
                 *iff(f'eq :l70 {13*i}','overlay_set_color reg20 11149824')]
        branches.append([f'troop_slot_eq {st} {btn+i} :l0',f'troop_set_slot {st} {slot} {13*i}',
                         *([f'troop_set_slot {F} 4 {13*i}'] if cheat else []),f'start_presentation {n}'])
    c[:]=[c[0],f'troop_get_slot :l70 {st} {slot}',*tri(*branches,c[1:])]
    if cheat:
        i=a.index('store_mul :l91 0 64')
        z=tabs
        for row in range(13):
            r=a[i+16*row:i+16*row+16]
            assert r[13]==f'eq :l61 {row}'
            r[0]='store_mul :l91 :l75 64'
            r[13]='eq :l61 :l75'
            r[6]='position_set_y 1 31'
            r[9]=f'position_set_y 1 {595-35*(row%7)}'
            r[8:10]=tri(['eq :l70 26',f'position_set_x 1 {150+210*(row//3)}',f'position_set_y 1 {595-35*(row%3)}'],r[8:10])
            z+=iff(f'store_add :l75 :l70 {row}','!ge :l75 32',*r)
            v=c.index(f'troop_set_slot {F} 4 {row}')
            c[v:v+1]=[f'store_add :l75 :l70 {row}',f'troop_set_slot {F} 4 :l75']
        a[i:i+16*13]=z
        a[a.index('val_clamp :l61 0 13')]='val_clamp :l61 0 32'
    else:
        if df:
            i=a.index('create_text_overlay reg20 qstr_dfes_list_l 0')
            a[i:i+14]=tabs+['assign :l76 7',*iff('eq :l70 26','assign :l76 3')]
            edits={'!ge :l0 7':'!ge :l75 :l76','assign :l18 :l0':'assign :l18 :l75',
                   'store_sub :l18 :l0 7':'store_sub :l18 :l75 :l76','store_add :l26 :l0 40':'store_add :l26 :l75 40'}
        else:
            insert(a,'try_for_range :l0 0 13',tabs)
            edits={'position_set_y 1 640':'position_set_y 1 595','store_mul :l4 :l0 33':'store_mul :l4 :l75 30',
                   'store_sub :l4 604 :l4':'store_sub :l4 561 :l4','position_set_y 1 28':'position_set_y 1 26',
                   'store_add :l89 :l0 400':'store_add :l89 :l75 400'}
        a[:]=[edits.get(x,x) for x in a]
        i=a.index('try_for_range :l0 0 13')
        a[i:i+1]=['try_for_range :l75 0 13','store_add :l0 :l75 :l70','!ge :l0 32']
        insert(c,f'troop_set_slot {st} {85 if df else 0} :l4',['val_add :l4 :l70','!ge :l4 32'])
    return [a,b,c] if df else list(map(address,[a,b,c]))

def extend_dpl_lords(a,v,count):
    # These three DPL loops use numeric bounds, so the tagged troop pass misses them.
    starts=[i for i,x in enumerate(a) if x==f'try_for_range {v} 1 3383']
    assert len(starts)==count and all(':l87' not in x.split() for x in a)
    for i in reversed(starts):
        assert a[i+1]==f'troop_slot_eq {v} 2 2'
        # Append only registered roles (slots 500..716), preserving native order.
        a[i:i+1]=['try_for_range :l87 1 3600',f'assign {v} :l87',
                  *iff('ge :l87 3383',f'store_sub {v} :l87 2883',f'troop_get_slot {v} {E} {v}')]

def screens(m):
    for i,(full,short) in enumerate(zip(['펜도르 13','천현열전 군세 13','천현열전 왕조 6'],['펜도르','군세','왕조'])):
        m.q('tx32_group'+str(i),full);m.q('tx32_short'+str(i),short)
    for i,x in enumerate(m.qs):
        if x.startswith(('qstr_dfes_sum_tot ','qstr_dfes_r_heal ','qstr_dfes_pop_heal ')):m.qs[i]=x.replace('13','32')
        if x.startswith('qstr_dfes_pop_reset '):m.qs[i]=x[::-1].replace('31','23',1)[::-1]
    ui={n:paged(m,n) for n in ('prsnt_dfes','prsnt_nfr','prsnt_nfr_cheat')}
    ui['prsnt_nfr_recruit']=list(map(address,U.recruit(m.mesh)))
    for n in ('prsnt_dfes_detail','prsnt_dfes_settings','prsnt_dpl','prsnt_dpl_rules','prsnt_dpl_terms','prsnt_dpl_lords'):
        u=screen(m,n)
        if n=='prsnt_dpl':extend_dpl_lords(u[0],':l22',1)
        if n=='prsnt_dpl_lords':extend_dpl_lords(u[0],':l1',2)
        for a in u:
            a[:]=[x.replace('fac_dragon_knights','fac_tx_0035').replace('val_mod :l3 13','val_mod :l3 32').replace('val_add :l3 12','val_add :l3 31')
                  .replace('val_min :l3 12','val_min :l3 31').replace('val_min :l0 12','val_min :l0 31') if n.endswith('detail')
                  else re.sub(r'^(try_for_range :l\d+ 0 )13$',r'\g<1>32',x.replace('fac_dragon_knights','fac_tx_0035')) for x in a]
            for i in reversed([i for i,x in enumerate(a) if x==f'troop_set_slot {S} 85 :l3']):
                a[i:i]=['store_div :l75 :l3 13','val_mul :l75 13',f'troop_set_slot {S} 89 :l75']
        ui[n]=u
    return layout(m,ui)

def layout(m,ui):
    import dfes_ui as V, oso_ui as O
    mesh=m.mesh
    K=V._make_kit(mesh)
    place,ic,dyn=K['place'],K['ic'],K['dyn']
    def replace(a,seq,new):
        i=next(i for i,v in enumerate(a) if v==seq[0] and a[i:i+len(seq)]==seq)
        a[i:i+len(seq)]=new
    def label(name,x,y,sz=850,c=O.INK):
        return [f'create_text_overlay reg20 qstr_tx32_{name} 0',*place(x,y),*O.size(sz),*O.color(c)]
    for i,name in enumerate(['펜도르','천현열전 군세','천현열전 왕조']):
        m.q(f'tx32_heading{i}',name)
        for j in range(2):
            first=i*13+1+(3 if i==2 else 7)*j
            last=first+(2 if i==2 else 6-j)
            m.q(f'tx32_range{i}_{j}',f'세력 목록 ({first}~{last})')
    m.q('tx32_clock','천현열전 출현 {reg1}일 뒤')
    m.q('tx32_pause','천현열전 출현 중지')
    m.q('tx32_spawn','영웅 {reg1}일 / 천현열전 {reg2}일 {reg3}부대')
    m.q('dfes_sum_app','펜도르 영웅 출현 {reg1}일 뒤')
    m.q('dfes_sum_app0','펜도르 영웅 출현 임박')
    m.q('dfes_sum_appx','펜도르 영웅 출현 중지')
    a=ui['prsnt_dfes'][0]
    i=next(i for i,x in enumerate(a) if x=='position_set_y 1 240' and a[i-1]=='position_set_x 1 50')-7
    end=a.index('position_set_y 1 31')-6
    assert a[i].startswith('create_mesh') and end>i
    deco=[f'troop_get_slot :l70 {S} 89',*O.rule(mesh,place,50,542,900)]
    for col,x in enumerate((50,510)):
        deco+=[*O.card(mesh,place,x,483,440,60),*O.rule(mesh,place,x,512,440),
               *ic('map',x+9,519,20,O.INK),
               *tri(*[[f'eq :l70 {13*g}',*label(f'heading{g}',x+34,519,880),*label(f'range{g}_{col}',x+305,519,800,O.MUTED)] for g in range(3)])]
        def well(count):
            return O.list_well(mesh,place,None,453,count,36,x=x+8,w=424,dy=-6,pad=(6,6,3,4),row_h=32)
        deco+=tri(['eq :l70 26',*well(3)],well(7-col))
    deco+=[*O.card(mesh,place,380,80,570,119),*O.rule(mesh,place,390,168,550),*ic('settings',394,173,22,O.INK)]
    a[i:end]=deco
    i=a.index('create_text_overlay reg20 qstr_dfes_sum_hint 0')
    a[i:i+8]=['call_script tx_config','troop_get_slot :l58 trp_tx_0918 1','troop_get_slot :l59 trp_tx_0918 2','troop_get_slot :l60 trp_tx_0918 3',
              *tri(['eq dfes_on 1','gt dfes_appear 0','gt :l58 0','gt :l59 0','val_div :l60 24','store_sub reg1 :l58 :l60',*label('clock',684,602)],
                  label('pause',684,602,850,O.MUTED))]
    i=a.index('create_text_overlay reg20 qstr_dfes_r_hint 16')
    del a[i:i+8]
    i=a.index('create_text_overlay reg20 qstr_dfes_rule_6 0')
    a[i:i+1]=['assign reg2 :l58','assign reg3 :l59','create_text_overlay reg20 qstr_tx32_spawn 0']
    edits={'store_mul :l1 :l18 40':'store_mul :l1 :l18 36','store_sub :l2 500 :l1':'store_sub :l2 453 :l1'}
    for old,new in [(539,490),(204,175),(170,146),(140,120),(110,94)]:
        edits[f'position_set_y 1 {old}']=f'position_set_y 1 {new}'
    a[:]=[edits.get(x,x) for x in a]
    replace(a,['position_set_x 1 1194','position_set_y 1 1000'],['position_set_x 1 1194','position_set_y 1 925'])
    for key in ('prsnt_dfes','prsnt_nfr'):
        a=ui[key][0]
        df=key=='prsnt_dfes'
        for n in range(3):
            i=a.index(f'create_game_button_overlay reg20 qstr_tx32_group{n}')
            a[i+1]='position_set_x 1 208'
            a[i+2]='position_set_y 1 36'
            a[i+4:i+6]=place(500+(n-1)*220,551 if df else 623)[:2]
        if not df:
            replace(a,O.rule(mesh,place,58,632,884),O.rule(mesh,place,50,589,900))
            replace(a,O.card(mesh,place,50,200,900,466),O.card(mesh,place,50,194,900,420))
            a[a.index('store_sub :l4 561 :l4')]='store_sub :l4 567 :l4'
            a[a.index('store_sub :l7 :l4 6')]='store_sub :l7 :l4 4'
    a=ui['prsnt_dfes_detail'][0]
    i=a.index('call_script dfes_census')+1
    a[i:i]=iff('ge :l0 13','assign reg7 -1','eq dfes_on 1','gt dfes_appear 0','troop_slot_ge trp_tx_0918 2 1','troop_get_slot :l58 trp_tx_0918 1','gt :l58 0','troop_get_slot :l59 trp_tx_0918 3','val_div :l59 24','store_sub reg7 :l58 :l59')
    return ui
