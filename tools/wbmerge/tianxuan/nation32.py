"""P6 post-linker for neutral nations. Always read immutable P6 and write only under W."""
from nation32_base import *
from nation32_data import roster, NF, D, csv
from wbfmt import read_lines, write_lines,load_names,parse_block,block_tokens
from port_items import KINDS
from pf_hooks import sym,assemble
from dfes_dsl import iff,tri,loop
from types import SimpleNamespace
import re
S='trp_dfes_store'
E='trp_tx32_ext'
R='trp_tx32_rel'
F='trp_nfr_store'
def insert(a,x,ops):
    i=a.index(x)
    a[i:i]=ops
def flatten(rows):return [v for row in rows for v in row]
def until(a,i):
    depth=0
    for j in range(i,len(a)):
        x=a[j].split()[0]
        if x.startswith('try_'): depth+=1
        elif x=='end_try':
            depth-=1
            if depth==0:return j+1
    raise ValueError(a[i])
class Names(list):
    def __init__(self,x):
        super().__init__(x)
        self.ids={v:i for i,v in enumerate(x)}
    def __contains__(self,x):return x in self.ids
    def index(self,x):return self.ids[x]
class Build:
    def __init__(self,src):
        self.src=src
        self.kinds=KINDS
        self.N=load_names(src)
        self.out={}
        self.z,self.out['troops'],self.out['party_templates']=roster(src,self.N)
        self.s=read_lines(src/'scripts.txt')
        self.pr=read_lines(src/'presentations.txt')
        self.qs=read_lines(src/'quick_strings.txt')
        self.args={}
        self.b={}
        self.added={}
        self.mesh={x.split()[0]:i for i,x in enumerate(x for x in read_lines(src/'meshes.txt') if x.startswith('mesh_'))}
        for i,n in enumerate(self.N['script']):
            if n.startswith(('dfes_','dpl_','nfr_','tx_patrol_','tx_cycle')):
                self.b[n]=self.decode(self.s[3+i*2])
    def decode(self,x):
        t=x.split();o,j=parse_block(t,0);assert len(t)==j
        a=[]
        for op in o:
            k=sym(op,self.N,KINDS)
            self.args[k]=op
            a.append(k)
        return a
    def q(self,key,value):
        key='qstr_'+key
        if key in self.N['qstr']:
            i=self.N['qstr'].index(key)
            assert self.qs[i+1].split()[0]==key
        else:
            i=len(self.N['qstr'])
            self.N['qstr'].append(key)
            self.qs.insert(i+1,'')
        self.qs[i+1]=key+' '+value.replace(' ','_').encode().decode('latin1')
        return key
    def script(self,n,a):
        assert n not in self.N['script']
        self.N['script'].append(n)
        self.added[n]=a
    def encode(self,a,n):
        for line in dict.fromkeys(a):
            if line not in self.args:self.args[line]=assemble([line],self,n)[0]
        return ' '.join(block_tokens([self.args[x] for x in a]))
    def finish(self,dest,ui):
        assert dest.resolve().is_relative_to(W.resolve())
        self.N={k:Names(v) for k,v in self.N.items()}
        for n,a in self.b.items():
            self.s[3+self.N['script'].index(n)*2]=' '+self.encode(a,n)+' '
        j=2+2*(len(self.N['script'])-len(self.added))
        self.s[j:]=flatten([[n+' -1',' '+self.encode(a,n)+' '] for n,a in self.added.items()])+['']
        self.s[1]=str(len(self.N['script']))
        self.qs[0]=str(len(self.N['qstr']))
        for n,trig in ui.items():
            j=next(i for i,v in enumerate(self.pr) if v.startswith(n+' '))
            assert int(self.pr[j].split()[-1])==len(trig)
            for i,a in enumerate(trig,j+1):
                self.pr[i]=self.pr[i].split()[0]+'  '+self.encode(a,n)+' '
        self.out.update(scripts=self.s,quick_strings=self.qs,presentations=self.pr)
        dest.mkdir(exist_ok=True)
        for n,a in self.out.items():
            file=dest/(n+'.txt')
            assert not file.is_symlink() and (not file.exists() or file.stat().st_nlink==1)
            write_lines(file,a)
        save(dest.parent/(dest.name+'.json'),{n:sha(dest/(n+'.txt')) for n in self.out})
def init(m):
    load=[];fresh=[];culture=[];roles=[];newlords=[]
    for z in m.z:
        k=z.k;b=100+k*64
        vals=[z.f,3,*[h for h,p in z.heroes],*[p for h,p in z.heroes],z.vas[0]]
        load.extend(f'troop_set_slot {S} {b+i} {v}' for i,v in enumerate(vals))
        load.append(f'troop_set_slot {E} {760+k} pt_dfes_tx{k}_a')
        fresh+= [f'troop_set_slot {S} {b+41} dfes_heal']
        for h,p in z.heroes:
            roles+=iff(f'eq :l0 {h}','assign :l1 1')
        for t in z.vas+z.pool:
            roles+=iff(f'eq :l0 {t}','assign :l1 2')
        lords=[h for h,p in z.heroes]+z.vas+z.pool
        newlords+=lords
        for t in lords:load+=[f'troop_set_slot {E} {500+len(newlords)-len(lords)+lords.index(t)} {t}']
        t=[x[0] for x in z.tiers]
        culture+=iff(f'eq :l0 {k}',*[f'faction_set_slot :l4 {s} {t[i]}' for s,i in zip([41,42,43,44,45,48,49,51,52],[0,1,1,2,3,0,2,1,1])],
                     *[f'faction_set_slot :l4 {77+i} pt_dfes_tx{k}_{c}' for i,c in enumerate('abc')])
    m.script('tx32_culture',['store_script_param :l0 1','store_script_param :l4 2',*culture])
    insert(m.b['dfes_found'],'faction_set_slot :l4 98 :l8',['call_script tx32_culture :l0 :l4'])
    # Reserved relationship matrix on a separate store, read the P6 initial values.
    fac=read_lines(m.src/'factions.txt')
    ids=[m.N['fac'].index(n['fac']) for n in D.NATIONS]+[z.f for z in m.z]
    for i,f in enumerate(ids):
        values=fac[3+2*f].split()
        rel=[f'troop_set_slot {R} {32*i+j} {D.KIN[i][j] if max(i,j)<13 else round(float(values[g])*100)}' for j,g in enumerate(ids)]
        load+=rel
    m.script('tx32_init',load+iff(f'!troop_slot_eq {E} 300 1',*fresh,*loop(':l0',500,717,f'troop_get_slot :l1 {E} :l0',
            *[f'troop_set_slot :l1 {s} -1' for s in (8,10,12,30,31,32,33,34,38,154)],'troop_set_slot :l1 2 0'),
            f'troop_set_slot {E} 300 1'))
    m.b['dfes_load'].append('call_script tx32_init')
    a=m.b['dfes_fall'];i=a.index('store_add :l90 :l3 42')
    a[i:i+3]=['store_mul :l90 :l0 32','val_add :l90 :l5',f'troop_get_slot :l8 {R} :l90']
    insert(m.b['nfr_kind'],'assign reg0 :l1',roles)
    for n,a in m.b.items():
        if n in ['dpl_appear_new','dfes_appear_one']:continue
        a[:]=[re.sub(r'^(try_for_range :l\d+ 0 )13$',r'\g<1>32',x).replace('fac_dragon_knights','fac_tx_0035') for x in a]

    for n in ['dfes_mend','dfes_marshal','dpl_pool_day','dfes_army']:
        a=m.b[n]
        for i in reversed([i for i,x in enumerate(a) if x.endswith(' trp_dpl_h_singal_1 trp_dpl_store') and x.startswith('try_for_range')]):
            x=a[i].split()[1];j=until(a,i)
            a[j:j]=[f'try_for_range :l89 500 717',f'troop_get_slot {x} {E} :l89',*a[i+1:j]]
    m.lords=newlords
def address(a):
    out=[]
    for x in a:
        out.append(x)
        if x.startswith('store_mul :l90 ') and x.endswith(' 16'):
            # 100+16k becomes 800+16(k-13).
            out+=iff('ge :l90 208','val_add :l90 492')
    return out
def recruit(m):
    for n,a in m.b.items():
        if n.startswith('nfr_'):a[:]=address(a)
    for n,x,k in [('nfr_hero_pt','reg0',':l0'),('nfr_pick',':l9',':l4')]:
        a=m.b[n];i=a.index(f'val_add {x} pt_nfr_singal_h1')
        a[i:i+1]=tri([f'ge {k} 13',f'val_sub {x} 78',f'val_add {x} pt_nfr_tx13_h1'],[f'val_add {x} pt_nfr_singal_h1'])
    a=m.b['nfr_hero_party']
    insert(a,'assign reg0 :l1',iff('ge :l0 13',*loop(':l30',0,3,'eq :l1 -1','call_script dfes_hero_party :l0 :l30','gt reg0 0','assign :l1 reg0')))
    a=m.b['nfr_cheat_move']
    i=a.index('eq :l0 0')-1
    a[i:i]=iff('ge :l0 13','call_script tx32_call :l0','assign :l1 reg0')
    # Dialog text is resolved when drawn. Store immutable event values, not registers.
    # Reuse s103 only on a later map hour without a Singalian announcement.
    m.script('tx32_enqueue',[
        f'troop_get_slot :l0 {E} 801','val_add :l0 1',f'troop_set_slot {E} 801 :l0',
        'val_mul :l0 3','val_add :l0 800',
        *flatten([f'store_script_param :l1 {i}',f'troop_set_slot {E} :l0 :l1','val_add :l0 1'] for i in (1,2,3))])
    m.script('tx32_next_notice',[
        f'troop_get_slot :l0 {E} 800',f'troop_get_slot :l1 {E} 801',
        *iff('gt :l1 :l0','val_add :l0 1',f'troop_set_slot {E} 800 :l0',
             *iff('eq :l0 :l1',f'troop_set_slot {E} 800 0',f'troop_set_slot {E} 801 0'),
             'val_mul :l0 3','val_add :l0 800',
             f'troop_get_slot :l3 {E} :l0','val_add :l0 1',
             f'troop_get_slot :l4 {E} :l0','val_add :l0 1',
             f'troop_get_slot reg2 {E} :l0','str_store_faction_name 101 :l3',
             *flatten(iff(f'eq :l4 {r}',f'str_store_string 102 qstr_nfr_rkto{r}') for r in range(1,8)),
             'str_store_string 103 qstr_nfr_rank_new','dialog_box qstr_nfr_box0 qstr_nfr_title')])
    for n in ['nfr_add','nfr_tell']:
        a=m.b[n]
        i=a.index('dialog_box qstr_nfr_box12 qstr_nfr_title')
        a[i+1:i+1]=['else_try_begin','ge :l0 13','call_script tx32_enqueue :l7 :l8 :l5']
    insert(m.b['nfr_tell'],'try_for_range :l0 0 32',
           iff('eq nfr_off 0',f'troop_slot_eq {F} 107 0','call_script tx32_next_notice'))
    for n in ['dpl_appoint','dpl_found','dpl_pool_day']:
        a=m.b[n]
        for i in reversed(range(len(a))):
            if a[i].startswith('store_add ') and a[i].endswith((' 270',' 250')):
                _,x,k,base=a[i].split()
                a[i+1:i+1]=iff(f'ge {k} 13',f'val_add {x} 600')
    a=m.b['dpl_appoint']
    i=a.index('assign :l9 -1')+1
    a[i:i]=flatten(iff(f'eq :l1 {z.k}',f'assign :l9 {z.tiers[2][0]}') for z in m.z)
    a=m.b['dpl_name']
    i=a.index('store_mod :l8 :l5 5')+1
    a[i:i]=iff('ge :l4 13','store_mul :l9 :l4 64','val_add :l9 100',f'troop_get_slot :l9 {S} :l9','str_store_faction_name 2 :l9','assign reg17 :l5','val_add reg17 1','str_store_string 3 qstr_tx32_retainer')
    m.q('tx32_retainer','영주 {reg17}')

def patrols(m):
    # Record existing patrol leaders even though the original templates may be shared.
    a=m.b['dfes_hero_party']
    i=a.index('eq :l10 :l4')
    a[i:i+1]=['or:ge :l0 13','eq :l10 :l4']
    i=a.index('assign :l5 :l9')
    a[i:i]=['party_stack_get_troop_id :l12 :l9 0','!or:ge :l0 13','eq :l12 :l3']
    a=m.b['dfes_dead']
    insert(a,'call_script dfes_step :l1',iff('ge :l1 13','call_script dfes_of_hero :l0','store_mul :l3 :l1 64','val_add :l3 105','val_add :l3 reg1',f'troop_get_slot :l4 {S} :l3','party_template_set_slot :l4 6 1'))
    a=m.b['dfes_of_party']
    insert(a,'assign :l1 :l5',iff('ge :l5 13','store_faction_of_party :l14 :l0','store_add :l90 :l6 0',f'troop_get_slot :l15 {S} :l90','try_begin','!eq :l14 :l15','assign :l14 -1','end_try')+['!or:ge :l5 13','ge :l14 0'])
    # Secondary seat rotation consumes a normal patrol opportunity.
    m.script('tx32_call',['store_script_param_1 :l0','call_script tx32_spawn :l0 p_main_party'])
    m.script('tx32_spawn',['store_script_param :l0 1','store_script_param :l1 2','assign :l8 -1','store_mul :l2 :l0 64','val_add :l2 100','store_add :l3 :l2 9',
        *iff('eq dfes_on 1',f'troop_slot_eq {S} :l3 0',
        *loop(':l9',0,3,'eq :l8 -1','store_add :l4 :l2 :l9','val_add :l4 2',f'troop_get_slot :l5 {S} :l4','val_add :l4 3',f'troop_get_slot :l6 {S} :l4','party_template_slot_eq :l6 6 0','!troop_slot_ge :l5 8 1','call_script tx_free_leader :l5','eq reg0 1','set_spawn_radius 3','spawn_around_party :l1 :l6','assign :l8 reg0','gt :l8 0','party_template_set_slot :l6 7 :l8','str_store_troop_name 8 :l5','party_set_name :l8 qstr_tx32_band')),'assign reg0 :l8'])
    m.q('tx32_band','{s8}의 부대')
    routes=list(csv.DictReader((WORK/'patrols.csv').open(encoding='utf-8-sig')))
    for r in routes:
        j=int(r['index']);z=next(x for x in m.z if x.f==76+int(r['faction']))
        a=m.b['tx_patrol_'+str(j)]
        checkstate=f'troop_slot_eq {S} {109+64*z.k} 0'
        if j==12:
            # Keep P6's live infantry and its prisoners. Add its captain at a safe opportunity.
            i=a.index('assign reg0 0',4)
            a[i:i]=['try_begin','gt :l4 0','assign :l0 :l4','end_try',
                      *iff('gt :l0 0','party_is_active :l0','party_get_template_id :l1 :l0','eq :l1 pt_tx_0057',
                           'store_faction_of_party :l2 :l0','eq :l2 95','party_get_battle_opponent :l3 :l0','!ge :l3 0',
                           'party_template_slot_eq pt_tx25_chief0 6 0','call_script tx_free_leader trp_tx25_chief0','eq reg0 1',
                           'party_add_leader :l0 trp_tx25_chief0','party_template_set_slot pt_tx25_chief0 7 :l0','assign :l4 :l0')]
            a[:]=['assign reg0 0',*iff(checkstate,'party_template_slot_eq pt_tx25_chief0 6 0',*a),
                  *iff('eq reg0 0',checkstate,'call_script tx32_spawn 25 p_town_13','assign :l4 reg0','assign reg0 0',*iff('gt :l4 0','assign reg0 1'))]
        else:
            guards=[]
            for h,p in z.heroes:
                if f'call_script tx_free_leader {h}' in a:guards+=[f'party_template_slot_eq {p} 6 0']
            i=a.index('else_try_begin')+1
            a[i:i]=guards
            if j<19:
                # On an occupied or ineligible primary route dispatch the next free leader.
                a+=iff('eq :l4 0',f'call_script tx32_spawn {z.k} '+a[a.index('map_get_land_position_around_position 41 40 5')-1].split()[-1],'assign :l4 reg0','assign reg0 0',*iff('gt :l4 0','assign reg0 1'))
            a[:]=['assign reg0 0',*iff(checkstate,*a)]
    # Restore only the transient expedition relation, when no attack is pending.
    a=m.b['dfes_aim']
    insert(a,'gt :l13 0',iff('ge :l0 13','eq :l13 -1','store_add :l31 :l0 320',f'troop_slot_eq {E} :l31 0',
        *loop(':l15','p_town_1','p_village_1','party_slot_eq :l15 54 -1','store_faction_of_party :l16 :l15','is_between :l16 fac_kingdom_1 fac_kingdoms_end','!eq :l16 players_kingdom','store_relation :l17 :l12 :l16','eq :l17 0','store_sub :l32 :l16 fac_player_supporters_faction','val_add :l32 120','!faction_slot_ge :l12 :l32 1','store_distance_to_party_from_party :l18 :l15 :l10','!ge :l18 :l14','call_script dfes_spare :l16','eq reg0 0','call_script dfes_safe :l15','eq reg0 0','call_script dfes_strong :l10 :l15','eq reg0 1','assign :l14 :l18','assign :l13 :l15','assign :l30 :l16'),
        *tri(['gt :l13 0','set_relation :l12 :l30 -1',f'troop_set_slot {E} :l31 :l30','val_add :l31 32',f'troop_set_slot {E} :l31 :l10'],
             ['gt dfes_heal 0','party_get_num_companions :l32 :l10','!ge :l32 1200','store_add :l33 :l0 760',f'troop_get_slot :l33 {E} :l33','party_add_template :l10 :l33'])))
    m.b['dfes_drive']+=iff('ge :l0 13','store_add :l31 :l0 320',f'troop_get_slot :l30 {E} :l31','gt :l30 0',
        'assign :l32 0',*loop(':l33',0,3,'store_add :l34 :l3 20','val_add :l34 :l33',f'troop_slot_ge {S} :l34 1','assign :l32 1'),
        'eq :l32 0','store_add :l35 :l31 32',f'troop_get_slot :l36 {E} :l35',
        *iff('gt :l36 0','party_is_active :l36','party_get_battle_opponent :l37 :l36','ge :l37 0','assign :l32 1'),
        'eq :l32 0',f'troop_get_slot :l38 {S} :l3','store_relation :l39 :l38 :l30',*iff('eq :l39 -1','set_relation :l38 :l30 0'),f'troop_set_slot {E} :l31 0')
    a=m.b['dfes_found']
    i=a.index('store_relation :l12 :l4 :l11')+1
    a[i:i]=iff('ge :l0 13','store_add :l31 :l0 320',f'troop_slot_eq {E} :l31 :l11','eq :l12 -1','assign :l12 0',f'troop_set_slot {E} :l31 0')
