"""Offline QA only. Compile the approved 32-realm scenario against the candidate IDs."""
from pathlib import Path
import sys
import shutil

sys.path.insert(0, str(Path(__file__).resolve().parent))
from campaign_tx import ROOT, W
from nation32_base import DOC
import nation32_build as B
from complete_lineage import check, require, sha, read
from protect import GAME, LIVE, inventory

WORK = ROOT/'build/campaign'
BK = ROOT/'backup/campaign_2026-12-31'
CAND = WORK/'candidate'
QA = WORK/'runtime/Modules/Campaign_QA'
E = B.E
QA_KEYS = ['tx32_rows','tx32_more','tx32_probe']
PROBE = 'call_script tx32_probe'
CAPTION = ('Campaign QA   /   {reg69}'
           '^^Patrol {reg59}   /   Aim {reg55}   Hostile {reg56}   Clear {reg57}'
           '^Found {reg42}   Kings {reg43}   Lords {reg47}   Nations {reg48}'
           '^Rosters {reg46}   Paid {reg52}   Cost {reg53}   Cap {reg54}   Week {reg58}'
           '^Ranks {reg65}   Limits {reg66}   Reserves {reg67}'
           '^^Current   /   Kings {reg70}   Nations {reg71}   Lords {reg72}   Paid {reg73}')


def fixture():
    # roster() mutates the original NFR lists, so the expansion must be scoped.
    nf = B.NF
    restore = nf.KEYS, nf.TIERS, nf.KEY, nf.N
    nf.KEYS, nf.TIERS = nf.KEYS.copy(), nf.TIERS.copy()
    try:
        m = B.Build(B.BASE)
        m.N = W.load_names(CAND)
        m.added.clear()
        m.args.clear()
        B.fixture(m)
    finally:
        nf.KEYS, nf.TIERS, nf.KEY, nf.N = restore
    require(list(m.added) == QA_KEYS, 'probe functions')
    return m


def prepare():
    require(__debug__ and QA == QA.resolve() and CAND == CAND.resolve(), QA)
    prof = read(BK/'profile.json')
    check(inventory(DOC,[LIVE,'WSE/'+LIVE,*prof]),prof)
    require(not (GAME/'Modules'/QA.name).exists(), 'test module still open')
    for f in [p.name for p in CAND.glob('*.txt')]+['languages/ko/game_menus.csv']:
        dest = QA/f
        require(dest.resolve()==dest and dest.stat().st_nlink==1, dest)
        shutil.copyfile((CAND if '/' not in f else BK/'module')/f,dest)
    m = fixture()
    scripts = W.read_lines(QA/'scripts.txt')
    require(scripts[-2]=='pctf_x_preflight -1' and int(scripts[1])+3==len(m.N['script']), 'input')
    scripts.append('')
    scripts[1] = str(len(m.N['script']))
    for name,ops in m.added.items():
        scripts[-1:] = [name+' -1',' '+m.encode(B.separate(ops),name)+' ','']
    W.write_lines(QA/'scripts.txt',scripts)
    menu = W.read_lines(QA/'menus.txt')
    row, = [i for i,s in enumerate(menu) if s.startswith('menu_start_game_0 ')]
    camp, = [i for i,s in enumerate(menu) if s.startswith('menu_camp ')]
    source = menu[row].split()
    _,end = W.parse_block(source,4)
    require(len(source)==end+1,'original new game')
    stats = [f'troop_get_slot reg{i} {E} {i}' for i in (*range(40,60),65,66,67)]
    stats += ['store_current_day reg69', 'assign reg70 0', 'assign reg72 0', 'assign reg73 0']
    for z in m.z:
        stats += B.iff(f'faction_get_slot :l88 {z.f} 11','gt :l88 0',
                       f'store_faction_of_troop :l89 :l88',f'eq :l89 {z.f}','val_add reg70 1')
        stats += B.iff(f'troop_slot_ge trp_nfr_store {814+(z.k-13)*16} 1','val_add reg73 1')
    stats += B.loop(':l89',500,717,f'troop_get_slot :l88 {E} :l89',
                    'troop_slot_eq :l88 2 2','val_add reg72 1')
    stats += ['call_script dfes_census','assign reg71 reg1']
    shop = ['call_script uis_init',*[f'troop_set_slot trp_find_item_cheat {i} 0'
            for i in [200,201,203,207,208,216,228,229,337,383,384,385]],
            'str_clear 70','start_presentation prsnt_uis_main']
    choices = dict(NFR=['start_presentation prsnt_nfr'],
                   Recruit=['troop_set_slot trp_nfr_store 0 26','troop_set_slot trp_nfr_store 1 2',
                            'troop_set_slot trp_nfr_store 9 1','start_presentation prsnt_nfr_recruit'],
                   Shop=shop, DPL=['troop_set_slot trp_dpl_store 21 0','troop_set_slot trp_dpl_store 33 0',
                                   'start_presentation prsnt_dpl'], Map=['change_screen_map'])
    def options(items):
        return ' '+ ' '.join(f'mno_campaign_{name} 0 {{!}}{name} '+m.encode(code,'menu')+' .'
                               for name,code in items.items())+' '
    # Provide an ordinary, unforced route as well. No probe is attached to the save callback.
    for idx in (row,camp):
        tokens=menu[idx].split()
        body=stats
        if idx==row:
            body=B.iff(f'troop_slot_eq {E} 49 0',*m.decode(' '.join(tokens[4:-1])))+stats
        buttons=choices.copy()
        if idx==row:
            buttons = {'Create_trial_realms':[*B.iff(f'troop_slot_eq {E} 49 0',
                f'troop_set_slot {E} 49 1',PROBE),'jump_to_menu menu_start_game_0'],**buttons}
        else:
            buttons = dict(Pendor=['start_presentation prsnt_pf_settings'],
                           Tweaks=['start_presentation prsnt_ptw_settings'],
                           Workshop=['call_script pctf_initialize','call_script pctf_report',
                                     'start_presentation prsnt_pctf_main'],
                           Pouch=['assign qgp_pouch 55','start_presentation prsnt_qgp_take_out'],
                           Shop=shop,
                           Map=['change_screen_map'])
        menu[idx]=' '.join(tokens[:4]+[m.encode(body,'campaign'),str(len(buttons))])
        menu[idx+1]=options(buttons)
    W.write_lines(QA/'menus.txt',menu)
    path=QA/'languages/ko/game_menus.csv'
    csv=path.read_bytes().decode('utf-8-sig').splitlines()
    for key in ('menu_start_game_0','menu_camp'):
        matches=[j for j,s in enumerate(csv) if s.startswith(key+'|')]
        for i in matches:
            csv[i]=key+'|'+CAPTION
        if not matches:
            csv.append(key+'|'+CAPTION)
    path.write_bytes(('\r\n'.join(csv)+'\r\n').encode('utf-8-sig'))
    print('Campaign_QA scenario',len(m.z),len(m.added[QA_KEYS[-1]]))


def long_rest():
    """For a fresh independent session only. The first Map option bypasses the forced scenario."""
    path = QA/'menus.txt'
    require(path.resolve()==path and path.stat().st_nlink==1, path)
    m = fixture()
    menu = W.read_lines(path)
    old = 'mno_campaign_Map 0 {!}Map '+m.encode(['change_screen_map'],'menu')+' .'
    wait = ['assign g_last_rest_center -1', 'assign g_last_rest_payment_until -1',
            'store_current_hours :l1', 'store_sub :l2 1464 :l1', 'try_begin', 'gt :l2 0',
            'rest_for_hours :l2 225 0', 'end_try', 'change_screen_map']
    row, = (i+1 for i,s in enumerate(menu) if s.startswith('menu_start_game_0 '))
    require(menu[row].count(old)==1 and 'mno_campaign_Create_trial_realms' in menu[row], 'QA start')
    camp, = (i+1 for i,s in enumerate(menu) if s.startswith('menu_camp '))
    require(menu[camp].count(old)==1,'QA camp')
    for pos, instructions in [(row, ['assign dfes_on 1', *wait]), (camp, wait)]:
        menu[pos] = menu[pos].replace(old, 'mno_campaign_Map 0 {!}Map '+m.encode(instructions,'menu')+' .')
    W.write_lines(path,menu)


def views():
    """Offline new-game preview only. Keep the production presentations intact."""
    from dpl_data import P1
    from campaign_slots import OUT, KEY, stage
    _, patch = stage()
    require(read(BK/'final.json')[KEY]==patch[KEY], 'preview release')
    m = fixture()
    menu = W.read_lines(QA/'menus.txt')
    row, = (i+1 for i,s in enumerate(menu) if s.startswith('menu_start_game_0 '))
    require(menu[row-1].endswith(' 6') and 'mno_campaign_Create_trial_realms' in menu[row],'menu')
    # Reuse the exact initialization commands from the campaign's ordinary folio entry.
    original, = (s for s in menu if ' mno_tx_folio ' in s)
    folio = original.split(' mno_tx_folio ',1)[1].split(' .',1)[0].split()[2:]
    ops,end = W.parse_block(folio,0)
    require(len(ops)==8 and end==len(folio) and ops[-1]==[900,[(21<<56)+147]], 'folio')
    fort = ['assign oso_off 0', 'quest_set_slot qst_order_grandmaster 11 6',
            'troop_set_slot trp_player 162 trp_dragon_knight',
            'store_faction_of_troop :l4 trp_dragon_knight', 'party_set_faction p_snake_stronghold :l4',
            'faction_set_slot :l4 72 7', 'assign order_stronghold_upgrade_days 0',
            'call_script oso_init', 'assign oso_confirm 0']
    cases = {
        'Lords':['faction_set_slot fac_player_supporters_faction 11 trp_player',
                 'faction_set_slot fac_player_supporters_faction 21 0', 'assign :l3 0', f'try_for_range :l1 1 {P1}', '!ge :l3 26',
                 'troop_slot_eq :l1 2 2', 'troop_get_slot :l2 :l1 10', 'gt :l2 0',
                 'party_is_active :l2', '!troop_slot_ge :l1 8 1',
                 'party_get_num_companion_stacks :l4 :l2', 'gt :l4 0',
                 'party_stack_get_troop_id :l4 :l2 0', 'eq :l4 :l1',
                 'troop_set_faction :l1 fac_player_supporters_faction',
                 'party_set_faction :l2 fac_player_supporters_faction',
                 'val_add :l3 1','end_try', 'troop_set_slot trp_dpl_store 28 -1',
                 'troop_set_slot trp_dpl_store 34 0', 'start_presentation prsnt_dpl_lords'],
        'Patrol':[*fort,'troop_set_slot trp_oso_store_1 468 0',
                  'start_presentation prsnt_oso_orderpatrol'],
        'Files':[*fort,'start_presentation prsnt_oso_eximp'],
        'Presets':['call_script oso_ps_open 1 0 0'],
    }
    first=menu[row].split(' mno_campaign_NFR ',1)[0]
    menu[row]=first+' '+ ' '.join(f'mno_campaign_{k} 0 {{!}}{k} '+m.encode(v,'menu')+' .'
                                  for k,v in cases.items())+' mno_campaign_Folio 0 {!}Folio '+ \
        ' '.join(folio)+' . '
    require(menu[row].count('mno_campaign_')==6, 'preview choices')
    W.write_lines(QA/'menus.txt',menu)
    from campaign_slots import edge
    shutil.copyfile(edge()[0]/KEY,QA/KEY)


if __name__=='__main__':
    require(sys.argv[1:] in ([], ['rest'], ['views']), 'campaign_trial.py [rest|views]')
    prepare()
    if sys.argv[1:]==['rest']:
        long_rest()
    elif sys.argv[1:]==['views']:
        views()
