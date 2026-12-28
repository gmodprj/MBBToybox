"""Single player only. Candidate and disposable instrumented WSE2 module are disjoint."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from nation32 import *
from nation32_ui import screens
import nfr_ui as U
MOD32=W/'runtime/Modules/TX32_Test'
def extra(m):
    # Resolve duplicated P6 map colours on the new side only.
    for fac,rgb in {90:0x208DAC,93:0x94577A,94:0x5C72B0,95:0xC57036}.items():
        m.added['tx32_init'].append(f'faction_set_color {fac} {rgb}')
    # Player defeat counts on dedicated commander parties are individual. Never
    # infer two deaths from a shared patrol, nor a death from imprisonment.
    for z in m.z:
        for seat,(h,pt) in enumerate(z.heroes):
            cell=64+3*(z.k-13)+seat
            m.b['dpl_hero_check']+=iff(f'party_template_slot_eq {pt} 6 0',
                f'store_num_parties_destroyed_by_player :l1 {pt}',f'troop_get_slot :l2 trp_tx32_dpl {cell}',
                'gt :l1 :l2',f'troop_set_slot trp_tx32_dpl {cell} :l1','eq dfes_on 1',
                f'call_script dfes_cell {h}','!ge reg0 0',f'call_script tx_free_leader {h}','eq reg0 1',
                f'call_script dfes_dead {h}',f'str_store_troop_name_link 1 {h}',
                'display_log_message qstr_dpl_n_hero_gone 16737877')
    a=m.b['dfes_aim']
    insert(a,'try_for_range :l7 0 :l5',['assign :l28 0',*iff('ge :l0 13','store_random_in_range :l28 0 100')])
    i=a.index('store_random_in_range :l9 0 100')
    a[i:i+1]=tri(['ge :l0 13','assign :l9 :l28'],[a[i]])
    a[a.index('gt dfes_heal 0'):a.index('gt dfes_heal 0')+1]=['store_add :l35 :l3 41',f'troop_slot_ge {S} :l35 1']
    # Targets already reserved by either roster are unavailable until released.
    m.script('tx32_available',['store_script_param_1 :l0','assign :l1 1',
        *loop(':l2',0,32,'store_mul :l3 :l2 64','val_add :l3 120',*loop(':l4',0,3,
          'store_add :l5 :l3 :l4',f'troop_get_slot :l6 {S} :l5','eq :l6 :l0','assign :l1 0')),'assign reg0 :l1'])
    insert(a,'call_script dfes_spare :l16',['call_script tx32_available :l15','eq reg0 1'])
    insert(a,'call_script dpl_prio :l12 :l16',[
        'assign :l49 1',*iff('ge :l0 13','call_script tx32_available :l15','assign :l49 reg0'),
        'eq :l49 1','!or:ge :l0 13','!ge :l18 80'])
    insert(a,'assign :l13 -1',['store_add :l48 :l0 320','!or:ge :l0 13',f'troop_slot_eq {E} :l48 0'])
    insert(a,'assign :l19 0',iff('ge :l0 13','party_get_attached_to :l44 :l10','ge :l44 0','assign :l10 -1')+['gt :l10 0'])
    # Test the reserve only on eligible candidates; repeated appraisals do not add unlimited troops.
    insert(a,'party_add_template :l10 :l33',['store_current_hours :l46','store_add :l47 :l0 720',f'troop_get_slot :l45 {E} :l47','ge :l46 :l45','val_add :l46 6',f'troop_set_slot {E} :l47 :l46'])
    insert(a,'set_relation :l12 :l30 -1',['store_add :l36 :l0 386',f'troop_set_slot {E} :l36 :l13','val_add :l36 32',f'troop_set_slot {E} :l36 :l6'])
    a=m.b['dfes_drive']
    insert(a,'party_get_slot :l16 :l8 54',iff('ge :l0 13','store_add :l40 :l0 320',f'troop_get_slot :l41 {E} :l40','gt :l41 0',
            'store_sub :l42 :l41 fac_player_supporters_faction','val_add :l42 120',*iff('or:eq :l14 players_kingdom','!or:eq :l14 :l41','faction_slot_ge :l13 :l42 1','assign :l15 0'))+['!ge :l15 0'])
    insert(m.b['dfes_found'],'store_add :l90 :l3 11',['val_max :l7 0'])
    # Release a temporary hostility before founding against a different owner.
    a=m.b['dfes_found']
    insert(a,'store_add :l90 :l3 9',iff('ge :l0 13','store_add :l45 :l0 320',f'troop_get_slot :l46 {E} :l45','gt :l46 0','!eq :l46 :l5',
         'store_relation :l47 :l4 :l46',*iff('eq :l47 -1','set_relation :l4 :l46 0'),f'troop_set_slot {E} :l45 0'))
    a=m.b['dpl_pool_day']
    i=a.index('assign :l11 -1')
    a[i:-1]=['assign :l26 -1',*iff('ge :l0 26','store_sub :l23 :l0 26','val_mul :l23 20','val_add :l23 trp_tx_0310','store_add :l24 :l23 14',
        *loop(':l25',':l23',':l24','eq :l26 -1','!troop_slot_eq :l25 2 2','!troop_slot_ge :l25 8 1','call_script tx_free_leader :l25','eq reg0 1','assign :l26 :l25'),
        'gt :l26 0','call_script dfes_appoint :l26 :l0 -1','assign :l2 :l26',
        *m.b['dpl_appoint'][m.b['dpl_appoint'].index('assign :l14 -1'):]),
        *iff('eq :l26 -1',*a[i:-1])]
    # Rotate the first requester for the shared reserve whenever requests coincide.
    d=m.b['dpl_tick']
    i=d.index('try_for_range :l0 0 32')
    d[i:i+3]=[f'troop_get_slot :l6 {E} 450',
        *loop(':l5',0,32,'store_add :l0 :l5 :l6','val_mod :l0 32','call_script dpl_pool_day :l0'),
        'val_add :l6 1','val_mod :l6 32',f'troop_set_slot {E} 450 :l6']
    m.b['dpl_release']+=iff('ge :l0 26','store_sub :l23 :l0 26','val_mul :l23 20','val_add :l23 trp_tx_0310','store_add :l24 :l23 14',*loop(':l25',':l23',':l24','troop_slot_eq :l25 2 2','call_script dfes_dismiss :l25 1','troop_set_faction :l25 :l8'))
    for name,slot,base in [('dpl_pool_day',':l7',250),('dpl_appoint',':l5',270),('dpl_found',':l2',250)]:
        a=m.b[name]
        i=a.index(f'val_add {slot} 600')
        a[i:i+1]=[f'val_sub {slot} {263 if base==250 else 251}','assign :l95 trp_tx32_dpl','else_try_begin','assign :l95 trp_dpl_store']
        a[:]=[s.replace('trp_dpl_store '+slot,':l95 '+slot) for s in a]
    # Only initialize unbound roles. Lookup of current prisoners is authoritative.
    a=m.added['tx32_init']
    i=a.index('troop_set_slot :l1 8 -1')
    a[i:i+1]=['call_script dfes_cell :l1','troop_set_slot :l1 8 reg0']
    assert len(set(m.lords))==217
    # A supplemental patrol still has to be a leader of the correct faction.
    a=m.b['dfes_hero_party']
    insert(a,'assign :l5 :l9',iff('ge :l0 13','store_faction_of_party :l13 :l9',f'troop_get_slot :l14 {S} :l2','!eq :l13 :l14','assign :l12 -1')+['!or:ge :l0 13','eq :l12 :l3'])

def separate(a):
    # DFES dynamic addresses are legacy b=100+64*k. Keep the added pages on a different troop.
    out=[]
    for x in a:
        if S+' ' in x:
            slot=x.split(S+' ')[1].split()[0]
            if slot.isdigit() and int(slot)>=932:x=x.replace(S,'trp_tx32_state')
            elif slot.startswith(':') and x.startswith(('troop_get_slot ','troop_set_slot ','troop_slot_eq ','troop_slot_ge ')):
                out+=tri([f'ge {slot} 932','assign :l97 trp_tx32_state'],[f'assign :l97 {S}'])
                x=x.replace(S,':l97')
        out.append(x)
    return out

def fixture(m):
    # Only in the disposable test module, before character creation. No saved game changes.
    body=['assign dfes_on 1','assign nfr_free 1','assign nfr_cheat 1','assign nfr_off 0',*[f'assign :l{i} 0' for i in range(40,49)]]
    body+=['assign :l55 0','assign :l56 0','assign :l57 0','assign :l59 0','assign dfes_day -2','assign dfes_chance 100','assign dfes_ratio 30']
    for j in range(49):
        body+=[f'call_script tx_patrol_{j}',*iff('eq reg0 1','val_add :l59 1')]
    for z in m.z:
        k=z.k
        body+=[f'call_script nfr_hero_party {k}','assign :l5 reg0',
               *iff('gt :l5 0','party_relocate_near_party :l5 p_town_1 4'),
               *loop(':l62',0,64,f'troop_slot_eq {E} {320+k} 0',f'troop_set_slot {E} {720+k} -999','call_script dfes_aim '+str(k)),
               f'troop_get_slot :l60 {E} {320+k}',*iff('gt :l60 0','val_add :l55 1',
                   f'store_relation :l58 {z.f} :l60','eq :l58 -1','val_add :l56 1'),
               'assign dfes_on 0',f'call_script dfes_drive {k}','assign dfes_on 1',
               *iff('gt :l60 0',f'store_relation :l58 {z.f} :l60','eq :l58 0','val_add :l57 1')]
    # Keep all five kingdoms intact until every expedition has had the same conditions.
    for z in m.z:
        k=z.k
        body+=[f'call_script nfr_hero_party {k}','assign :l5 reg0',
               *iff('gt :l5 0','val_add :l40 1','call_script dfes_of_party :l5',f'eq reg0 {k}','val_add :l41 1',
                    f'store_add :l7 p_town_1 {k-13}','call_script dfes_capture :l5 :l7',f'call_script dfes_of_fac {z.f}',f'eq reg0 {k}',
                    'val_add :l42 1',f'call_script give_center_to_faction :l7 {z.f}',f'faction_get_slot :l8 {z.f} 11','gt :l8 0','val_add :l43 1'),
               f'call_script nfr_cheat_pts {k} 300 0',f'call_script nfr_rank {k}',*iff('eq reg0 7','val_add :l44 1'),
               f'call_script nfr_hero_pt {k}',*iff(f'is_between reg0 {539+6*(k-13)} {545+6*(k-13)}','val_add :l45 1'),
               f'assign :l61 {k}','call_script tx32_rows',*iff(f'troop_slot_eq {F} {NF.NROW} {sum(map(len,z.tiers))}','val_add :l46 1')]
    body+=loop(':l4',500,717,f'troop_get_slot :l5 {E} :l4','troop_slot_eq :l5 2 2','val_add :l47 1')
    body+=['call_script dfes_census','assign :l48 reg1',*[f'troop_set_slot {E} {i} :l{i}' for i in range(40,49)]]
    m.script('tx32_rows',['store_script_param_1 :l61',*U.rows_of()])
    body[:]=[x.replace('call_script tx32_rows','call_script tx32_rows :l61') for x in body]
    # One ordinary paid recruit per faction at the unlock threshold. Keep test state out of the candidate.
    body+=['assign nfr_free 0','troop_add_gold trp_player 100000 0','assign :l50 0','assign :l51 0','assign :l52 0','assign :l53 0','assign :l54 0']
    for z in m.z:
        k=z.k
        t=z.tiers[0][0]
        body+=[f'set_relation {z.f} fac_player_faction 19',f'call_script nfr_can {k}',*iff('eq reg0 3','val_add :l50 1'),
               f'set_relation {z.f} fac_player_faction 20',f'call_script nfr_can {k}',*iff('eq reg0 0','eq reg2 7','val_add :l51 1'),
               f'call_script tx32_rows {k}',f'troop_set_slot {F} 560 1',f'call_script nfr_cost {t}','assign :l35 reg0',
               'store_troop_gold :l30 trp_player',f'party_count_members_of_type :l31 p_main_party {t}',f'call_script nfr_buy {k}',
               *iff('eq reg0 1',f'party_count_members_of_type :l32 p_main_party {t}','val_sub :l32 :l31','eq :l32 1','val_add :l52 1',
                    'store_troop_gold :l33 trp_player','val_sub :l30 :l33','eq :l30 :l35','gt :l30 0','val_add :l53 1',
                    f'troop_slot_eq {F} {803+(k-13)*16} 1','val_add :l54 1')]
    body+=['assign :l58 0','store_current_hours :l60']
    for z in m.z:
        wk=802+16*(z.k-13)
        body+=['store_sub :l61 :l60 167',f'troop_set_slot {F} {wk} :l61',f'call_script nfr_week {z.k}',
               *iff(f'troop_slot_eq {F} {wk+1} 1','val_sub :l61 1',f'troop_set_slot {F} {wk} :l61',
                   f'call_script nfr_week {z.k}',f'troop_slot_eq {F} {wk+1} 0','val_add :l58 1')]
    body+=['assign nfr_free 1',*[f'troop_set_slot {E} {i} :l{i}' for i in range(50,60)]]
    body+=['assign dfes_day 60','assign dfes_ratio 120','assign dfes_chance 15']
    # Exercise ordinary limits in-engine. Reuse a loop to stay below script size limits.
    checks=['assign nfr_free 0','assign nfr_cheat 0','assign :l65 0','assign :l66 0','assign :l67 0']
    trial=['store_mul :l3 :l0 64','val_add :l3 100',f'troop_get_slot :l4 {S} :l3']
    for rank,pts in enumerate([30,60,100,150,220,300],2):
        trial+=iff(f'call_script nfr_cheat_pts :l0 {pts-1} 0','call_script nfr_rank :l0',f'eq reg0 {rank-1}',
                   f'call_script nfr_cheat_pts :l0 {pts} 0','call_script nfr_rank :l0',f'eq reg0 {rank}','val_add :l65 1')
    for pts,rel,left in [(60,35,[30,6,0,0]),(150,65,[100,36,8,0]),(300,79,[140,60,24,6]),(300,80,[-1]*4)]:
        trial+=iff(f'call_script nfr_cheat_pts :l0 {pts} 0',f'set_relation :l4 fac_player_faction {rel}',
            *flatten([f'call_script nfr_left :l0 {j}',f'eq reg0 {v}'] for j,v in enumerate(left)),'val_add :l66 1')
    checks+=loop(':l0',13,32,*trial)
    N_TOWN=m.N['p'].index('p_town_1')
    for z in m.z:
        pts=[0,30,60,100,150,220,300][(z.k-13)%7]
        checks+=[f'call_script nfr_cheat_pts {z.k} {pts} 0',f'set_relation {z.f} fac_player_faction {20+((z.k-13)%7)*10}']
        if z.k>=26:
            p=z.pool[0]
            checks+=[f'call_script give_center_to_faction {19+(z.k-26)*2+N_TOWN} {z.f}',
                     f'call_script give_center_to_faction {20+(z.k-26)*2+N_TOWN} {z.f}',
                     f'troop_set_slot trp_tx32_dpl {z.k-13} -100','assign dpl_pool 1',f'call_script dpl_pool_day {z.k}',
                     *iff(f'troop_slot_eq {p} 2 2',f'troop_get_slot :l11 {p} 10','gt :l11 0','party_is_active :l11',
                          'party_stack_get_troop_id :l12 :l11 0',f'eq :l12 {p}','val_add :l67 1')]
    m.script('tx32_more',checks+[f'troop_set_slot {E} {i} :l{i}' for i in (65,66,67)])
    m.script('tx32_probe',body+['call_script tx32_more'])
    a=read_lines(BASE/'menus.txt')
    j=next(i for i,x in enumerate(a) if x.startswith('menu_start_game_0 '))
    t=a[j].split()
    s=m.decode(' '.join(t[4:-1]))
    s+=iff(f'troop_slot_eq {E} 49 0',f'troop_set_slot {E} 49 1','call_script tx32_probe')
    s+=[f'troop_get_slot reg{i} {E} {i}' for i in range(40,60)]
    s+=[f'troop_get_slot reg{i} {E} {i}' for i in (65,66,67)]
    a[j]=' '.join([t[0],t[1],'{!}TX32_TEST^^Spawn_{reg40}_Map_{reg41}_Found_{reg42}_King_{reg43}^^Rank_{reg44}_Template_{reg45}_Roster_{reg46}^^Lords_{reg47}_Nations_{reg48}',t[3],m.encode(s,'test'),str(int(t[-1])+2)])
    a[j+1]=' '.join(f'mno_tx32_{n} 0 {{!}}{n} '+m.encode(['start_presentation prsnt_'+n],'test')+' .' for n in ('dfes','nfr'))+' '+a[j+1]
    a[j+1]=a[j+1].replace('{!}dfes','{!}DFES_{reg59}__{reg40}_{reg41}_{reg42}_{reg43}_{reg47}_{reg48}__{reg55}_{reg56}_{reg57}')
    a[j+1]=a[j+1].replace('{!}nfr','{!}NFR__{reg44}_{reg45}_{reg46}__{reg50}_{reg51}_{reg52}_{reg53}_{reg54}_{reg58}__{reg65}_{reg66}_{reg67}')
    m.out['menus']=a

def build(test, *, src=BASE, output=None):
    if test and (src != BASE or output is not None):
        raise ValueError('Use the original fixture module')
    # roster() extends the 13 Pendor factions in place. Keep that view local
    # to one run, even if generation fails halfway through the new roster.
    original = NF.KEYS, NF.TIERS, NF.KEY, NF.N
    NF.KEYS, NF.TIERS = NF.KEYS.copy(), NF.TIERS.copy()
    try:
        _build(test, src, output)
    finally:
        NF.KEYS, NF.TIERS, NF.KEY, NF.N = original


def _build(test, src, output):
    m=Build(src);init(m);recruit(m);patrols(m);extra(m)
    from nation32_ranges import codex,convert
    codex(m);convert(m)
    u=screens(m)
    if test:fixture(m)
    for d in [m.b,m.added]:
        for n,a in d.items():d[n]=separate(a)
    for n,t in u.items():u[n]=list(map(separate,t))
    m.finish(MOD32 if test else (output or W/'candidate'),u)
    print('fixture' if test else 'candidate',len(m.lords),len(m.N['pt']),len(m.N['trp']))
if __name__=='__main__':build(sys.argv[1:]==['test'])
