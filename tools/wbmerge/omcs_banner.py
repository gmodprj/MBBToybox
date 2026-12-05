"""기사단 부대의 깃발을 플레이어와 같게(사용자 지시 2026-11-30): 지도 깃발과 전투의 문장(방패·갑옷·말 장식)."""
import omcs_core as C
import omcs_army as A
import omcs_order as D
import oso_patch as O

MESH_SCRIPT = 'agent_troop_get_banner_mesh'
KINDS = D.OWN      # 지휘관 군대, 기사단 순찰대, 관리인 순찰대
NAMES = ['omcs_banner', 'omcs_banner_all']


def scripts():
    B = {}
    # <파티>: 지도 깃발을 플레이어 부대와 같게(깃발을 바꾸거나 직접 그린 깃발이어도 따라간다)
    B['omcs_banner'] = ['store_script_param_1 :l0', 'party_get_banner_icon :l1 p_main_party', 'party_get_banner_icon :l2 :l0', 'try_begin', '!eq :l1 :l2', 'party_set_banner_icon :l0 :l1', 'end_try']
    B['omcs_banner_all'] = ['assign :l11 0', 'try_for_parties :l0', 'gt :l0 p_parties_end', 'party_is_active :l0', 'party_get_template_id :l1 :l0', 'assign :l2 0', *[x for k in KINDS for x in ('try_begin', f'eq :l1 {k}', 'assign :l2 1', 'end_try')], 'eq :l2 1', 'assign :l11 1', 'call_script omcs_banner :l0',
                            # 기사단 순찰대는 만들 때만 세력을 정하므로 국가 상태가 바뀌면 우리 왕국의 적으로 남는다(P29에서 발견). 여기서 맞춘다
                            'try_begin', f'eq :l1 {O.OP_PT}', 'call_script oso_op_faction', 'assign :l3 reg0', 'store_faction_of_party :l4 :l0', '!eq :l3 :l4', 'party_get_battle_opponent :l5 :l0', '!gt :l5 0', 'party_set_faction :l0 :l3', 'end_try', 'end_try',
                            *rel_sync(':l11')]
    return B


# 왕국이 아닌 세력 가운데 관계를 맞추지 않는 것: 기사단 세력(플레이어 세력과 함께 원본이 맞춘다), 놀도르 성(원본 관계 변경도 건너뛴다),
# pandol 이식 동료 세력 7개(불러올 때 관계를 따로 정한다)
REL_SKIP = ['fac_player_knights', 'fac_noldor_castle', *[f'fac_custom_knights_{k}' for k in range(1, 8)]]
REL_FIRST, REL_LAST = 'fac_militia', 'fac_noble_refugees'      # 왕국 끝 다음부터 마지막 세력까지
DFES_ON = 300                                                   # 세력 슬롯: 1 = DFES가 국가로 만든 세력(제 외교가 있어 건드리지 않는다)


def rel_sync(found):
    """중립 세력과의 관계를 플레이어와 같게(2026-12-05 사용자 요청·결정). 기사단 부대(found = 1)가 있을 때만.
    군대·순찰대 세력(oso_op_faction: 플레이어 왕국 세력, 용병·봉신이면 소속 왕국)과 왕국이 아닌 세력 사이의 관계를
    플레이어 세력(fac_player_faction)의 관계로 맞춘다. 원본은 플레이어 관계를 플레이어 왕국 세력에도 함께 쓰지만
    소속 왕국은 제 관계를 가져, 플레이어가 놀도르와 우호여도 군대·순찰대가 놀도르와 싸웠다. 소속 왕국의 관계를 바꾸므로 그 왕국 영주들도 따른다."""
    return ['try_begin', f'eq {found} 1', 'call_script oso_op_faction', 'assign :l6 reg0', f'store_add :l10 {REL_LAST} 1',
            f'try_for_range :l7 {REL_FIRST} :l10', '!eq :l7 :l6', *[f'!eq :l7 {f}' for f in REL_SKIP], f'!faction_slot_eq :l7 {DFES_ON} 1',
            'store_relation :l8 fac_player_faction :l7', 'store_relation :l9 :l6 :l7', '!eq :l8 :l9', 'set_relation :l6 :l7 :l8', 'end_try', 'end_try']


def mesh_hook(ops, sym_of, asm):
    """전투 문장: 기사단 부대의 병사(말 포함)와 지휘관 초상은 플레이어의 문장을 쓴다. 뒤의 원본 연산이 :l2의 문장을 찾는다."""
    S = [sym_of(o) for o in ops]
    if S.count('ge :l2 0') != 1 or S[S.index('ge :l2 0') - 1] != 'try_begin':
        raise A.PortError(f'{MESH_SCRIPT} 구조')
    i = S.index('ge :l2 0') - 1
    add = ['try_begin', '!eq g_is_quick_battle 1', '!game_in_multiplayer_mode', 'assign :l90 0',
           'try_begin', 'ge :l0 0', 'agent_get_party_id :l91 :l0', 'gt :l91 p_parties_end', 'party_is_active :l91', 'party_get_template_id :l92 :l91', *[x for k in KINDS for x in ('try_begin', f'eq :l92 {k}', 'assign :l90 1', 'end_try')],
           'else_try_begin', '!ge :l0 0', f'is_between :l1 {C.C0} {C.S1}', 'assign :l90 1', 'end_try',
           'eq :l90 1', 'assign :l2 trp_player', 'end_try']
    return ops[:i] + asm(add, MESH_SCRIPT) + ops[i:]
