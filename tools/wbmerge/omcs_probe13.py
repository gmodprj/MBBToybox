"""OMCS P34 게임 내 판정(17단계 출력에 임시 메뉴, 정식 빌드에 넣지 않음). 사용: py -I -X utf8 omcs_probe13.py <17단계 출력> <새 폴더>
야영 메뉴에 'OMCS 판정'. 세이브 p23(지휘관 4명). 결과는 omcsprobe13.json."""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens, parse_block  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402
import omcs_core as C  # noqa: E402
import oso_patch as O  # noqa: E402
import omcs_army as A  # noqa: E402
import omcs_growth as GW
import omcs_cmd as M_  # noqa: E402  # noqa: E402

ELSE, SH, S1, S2, S3, C0 = 'else_try_begin', C.SH, C.S1, C.S2, C.S3, C.C0
ab = lambda i: C.AB + C.AW * i  # noqa: E731
party = lambda i, r: [f'troop_get_slot {r} {S2} {ab(i)}']  # noqa: E731
T = []


def garrison_(reg, n, troop):
    return [f'party_get_num_companion_stacks :l40 {reg}', 'try_for_range_backwards :l41 0 :l40', f'party_stack_get_troop_id :l42 {reg} :l41', '!troop_is_hero :l42', f'party_stack_get_size :l43 {reg} :l41', f'party_remove_members {reg} :l42 :l43', 'end_try', f'party_add_members {reg} {troop} {n}']


def t(setup, conds):
    T.append((setup, conds))


pre = ['assign omcs_budget 5000000', 'assign omcs_remote 0', 'assign oso_lv_warhq 5', 'assign oso_suspended 0', *[x for i in range(4) for x in (f'call_script omcs_draft_new {i} {min(i, 2)}', f'call_script omcs_army_create {i}', f'troop_set_slot {S2} {ab(i) + 20} 0')]]
cb = lambda i: C.CB + C.CW * i  # noqa: E731
gb = lambda g, k: C.GB + C.GW * g + k  # noqa: E731
a_ = lambda i, k, r: [f'troop_get_slot {r} {S2} {ab(i) + k}']  # noqa: E731
cmds = lambda r, n=3: [x for i in range(n) for x in a_(i, C.A_CMD, f':l{r + i}')]  # noqa: E731
near = lambda cond, dst: ['assign :l2 -1', 'assign :l3 1000000', 'try_for_range :l4 p_town_1 p_village_1', *cond, f'store_distance_to_party_from_party :l7 :l4 {SH}', '!ge :l7 :l3', 'assign :l3 :l7', 'assign :l2 :l4', 'end_try', f'assign {dst} :l2']  # noqa: E731
OWN = ['store_faction_of_party :l5 :l4', f'eq :l5 {C.PSF}']
FOE = ['store_faction_of_party :l5 :l4', f'store_relation :l6 :l5 {C.PSF}', '!ge :l6 0', 'party_slot_eq :l4 54 -1']
call = lambda n, *x: f'call_script omcs_{n} ' + ' '.join(map(str, x))  # noqa: E731
c_ = lambda i, k, r: [f'troop_get_slot {r} {S1} {cb(i) + k}']  # noqa: E731
cs = lambda i, k, v: [f'troop_set_slot {S1} {cb(i) + k} {v}']  # noqa: E731
c0 = lambda i: f'trp_omcs_cmd_{i + 1:02d}'  # noqa: E731
ready = lambda i, s_: [x for (k, (_, _, v, _)) in zip((None, 11, 10, 8, 12), GW.CONDS) if k for x in cs(i, k, v[s_])] + ['store_current_day :l1', f'val_sub :l1 {GW.CONDS[0][2][s_]}', *cs(i, 13, ':l1')]  # noqa: E731
N = load_names(sys.argv[1]); Q = []
SKL = M_.skill_ids(sys.argv[1], ['skl_leadership'])['skl_leadership']


def q(s):
    if s not in Q:
        Q.append(s)
    return f'qstr_omcsq_{Q.index(s)}'


def rec(**kv):
    return ['dict_create :l120', f'dict_load_file_json :l120 {q("omcsprobe13")} 2', *[f'dict_set_int :l120 {q(k)} {v}' for k, v in kv.items()], f'dict_save_json :l120 {q("omcsprobe13")}', 'dict_free :l120']


say = lambda s: f'display_message {q("OMCS판정 " + s)}'  # noqa: E731
LOGS = 3300      # store_3: 켜짐, 시간 수, 처리 시간 합·최대(ms), 무결성 합, 부대 수, 군대 수
t_ = lambda k: f'{LOGS + k}'  # noqa: E731
logon = [f'troop_set_slot {S3} {LOGS + k} 0' for k in range(1, 20)] + [f'troop_set_slot {S3} {LOGS} 1', 'store_application_time :l1', f'troop_set_slot {S3} {LOGS + 8} :l1']
stock = [*garrison_(SH, 12000, 'trp_mercenary_swordsman'), f'party_add_members {SH} trp_dragon_knight 4000', f'party_add_members {SH} trp_phoenix_knight 4000', 'assign omcs_budget 50000000', 'assign oso_funds 20000000', 'assign omcs_remote 0', 'assign oso_lv_warhq 5', 'assign oso_suspended 0', 'assign omcs_off 0']


def hire(n):
    """빈 자리를 실제 모집 스크립트로 채우고 실제 편성 스크립트로 군대를 만든다(계급은 돌아가며)."""
    return [*stock, f'try_for_range :l60 0 {n}', f'store_mul :l61 :l60 {C.CW}', f'val_add :l61 {C.CB}', f'troop_get_slot :l62 {S1} :l61', 'try_begin', 'eq :l62 0', 'store_mod omcs_rc_rank :l60 5', 'call_script omcs_rc_open', 'assign omcs_rc_slot :l60', 'call_script omcs_rc_roll 3', 'call_script omcs_rc_equip omcs_rc_slot omcs_rc_rank', 'call_script omcs_recruit', 'end_try',
            f'store_mul :l63 :l60 {C.AW}', f'val_add :l63 {C.AB}', f'troop_get_slot :l64 {S2} :l63', 'try_begin', 'eq :l64 0', 'val_add :l61 2', f'troop_get_slot :l65 {S1} :l61', 'call_script omcs_draft_new :l60 :l65', f'troop_set_slot {S3} 500 150', 'call_script omcs_draft_clamp', 'call_script omcs_army_create :l60', 'end_try', 'end_try']


stance = lambda n: [f'try_for_range :l60 0 {n}', f'store_mul :l63 :l60 {C.AW}', f'val_add :l63 {C.AB + 20}', 'store_mod :l64 :l60 4', 'val_add :l64 1', f'troop_set_slot {S2} :l63 :l64', 'end_try']  # noqa: E731
town = [*near(OWN, ':l50'), 'try_begin', 'eq :l50 -1', *near([], ':l50'), f'call_script give_center_to_faction :l50 {C.PSF}', 'end_try', f'troop_set_slot {S3} 3290 :l50', 'assign g_player_court -1']
# 1 60명: 작전 그룹 12개(5명씩), 자율 작전, 영주 3명, 시간 재기
big = [*hire(60), *stance(60), *town, *[x for i in (3, 8, 13) for x in (call('ld_appoint', i),)], call('ld_give', 3, ':l50'), *[x for g in range(6) for x in (call('gr_make', 20 + g * 5), 'assign :l70 reg1', *[y for j in range(1, 3) for y in (call('gr_add', ':l70', 20 + g * 5 + j),)], call('gr_order', ':l70', 3 if g % 2 else 4, ':l50', 10))], call('validate'), 'assign :l71 reg0', *rec(big_val=':l71'), *logon, say('60명')]
# 2 저장 준비: 12명, 그룹 2개, 영주 2명과 영지, 직접 명령, 자율, 승급 조건, 장비는 모집 때
save = [*hire(12), *stance(12), *town, call('ld_appoint', 3), call('ld_appoint', 8), call('ld_give', 3, ':l50'), call('order_set', 0, 3, ':l50', 12), call('order_set', 1, 1, 0, 0), call('order_set', 8, 4, ':l50', 8), *[x for a in (4, 9) for x in (call('gr_make', a), 'assign :l70 reg1', call('gr_add', ':l70', a + 1), call('gr_order', ':l70', 4, ':l50', 10), call('gr_rally', ':l70', ':l50'))], *[call('loyal', i, 0) for i in range(5)], *cs(2, 10, 777), *cs(2, GW.C_AUTO, 1), call('validate'), 'assign :l71 reg0', *rec(save_val=':l71'), say('저장 준비')]


def dump(name):
    f = q(name); L = ['dict_create :l120', f'dict_set_int :l120 {q("x")} 1']
    for nm, st, n in (('s1', S1, C.CB + C.CW * C.N_CMD), ('s2', S2, C.AB + C.AW * C.N_CMD), ('s3', S3, C.GB + C.GW * C.N_GRP)):
        L += [f'try_for_range :l0 0 {n}', f'troop_get_slot :l1 {st} :l0', 'assign reg12 :l0', f'str_store_string 1 {q(nm + "_{reg12}")}', 'dict_set_int :l120 1 :l1', 'end_try']
    L += [f'try_for_range :l0 0 {C.N_CMD}', f'store_add :l2 {C0} :l0', 'assign reg12 :l0']
    put_ = lambda nm, v: [f'str_store_string 1 {q(nm + "{reg12}")}', f'dict_set_int :l120 1 {v}']  # noqa: E731
    for k in (2, 7, 8, 10, 11, 13, 14, 28, 31, 154):
        L += [f'troop_get_slot :l1 :l2 {k}', *put_(f't{k}_', ':l1')]
    L += ['store_faction_of_troop :l1 :l2', *put_('fac_', ':l1'), 'store_character_level :l1 :l2', *put_('lv_', ':l1'), f'store_skill_level :l1 {SKL} :l2', *put_('lead_', ':l1'), 'troop_get_type :l1 :l2', *put_('sex_', ':l1'), 'assign :l5 0', 'try_for_range :l3 0 9', 'troop_get_inventory_slot :l4 :l2 :l3', 'val_mul :l5 7', 'val_add :l5 :l4', 'troop_get_inventory_slot_modifier :l4 :l2 :l3', 'val_mul :l4 10007', 'val_add :l5 :l4', 'end_try', *put_('item_', ':l5'),
          f'store_mul :l6 :l0 {C.AW}', f'val_add :l6 {C.AB}', f'troop_get_slot :l7 {S2} :l6', 'try_begin', 'gt :l7 0', 'party_is_active :l7', 'party_get_num_companions :l8 :l7', *put_('pn_', ':l8'), 'store_faction_of_party :l8 :l7', *put_('pf_', ':l8'), *[x for k in (0, 4, 5, 7, 900) for x in (f'party_get_slot :l8 :l7 {k}', *put_(f'ps{k}_', ':l8'))], 'get_party_ai_behavior :l8 :l7', *put_('pb_', ':l8'), 'get_party_ai_object :l8 :l7', *put_('po_', ':l8'), 'party_get_attached_to :l8 :l7', *put_('pa_', ':l8'), 'party_stack_get_troop_id :l8 :l7 0', *put_('pl_', ':l8'), 'end_try', 'end_try']
    L += ['try_for_range :l0 p_town_1 p_salt_mine', 'assign reg12 :l0', 'party_get_slot :l1 :l0 7', *put_('own_', ':l1'), 'store_faction_of_party :l1 :l0', *put_('cf_', ':l1'), 'end_try', f'party_get_num_companions :l1 {SH}', f'dict_set_int :l120 {q("garrison")} :l1']
    for v in N['var'][2000:]:
        if v.startswith(('oso_', 'omcs_')) and '_pad_' not in v and not v.startswith(('omcs_c_', 'oso_c_')):
            L.append(f'dict_set_int :l120 {q("v_" + v)} {v}')
    return L + [f'dict_save_json :l120 {f}', 'dict_free :l120', say('기록 ' + name)]


# 시나리오 A: 다른 왕국의 봉신. 국왕이 있는 첫 왕국
vassal = [*hire(5), 'assign :l1 -1', 'try_for_range :l2 fac_kingdom_1 fac_kingdoms_end', 'eq :l1 -1', 'faction_slot_eq :l2 21 0', 'assign :l1 :l2', 'end_try', f'faction_set_slot {C.PSF} 21 2', 'call_script player_join_faction :l1', 'assign player_has_homage 1', *[call('order_stop', i) for i in range(5)], 'call_script omcs_tick', 'call_script omcs_mode', 'assign :l3 reg0', 'assign :l4 reg1', *rec(va_kingdom=':l1', va_mode=':l3', va_fac=':l4'), *[x for i in range(5) for x in (*party(i, ':l10'), 'store_faction_of_party :l11 :l10', *rec(**{f'va_f{i}': ':l11'}))], say('봉신')]
# 전쟁: 가장 가까운 다른 왕국. 0은 그 왕국 부대 공격, 1은 참여(포위 중인 거점이 있을 때), 2~4는 자율
war = ['assign :l1 players_kingdom', 'assign :l8 -1', 'assign :l3 1000000', 'try_for_range :l4 p_town_1 p_village_1', 'store_faction_of_party :l5 :l4', '!eq :l5 :l1', 'is_between :l5 fac_kingdom_1 fac_kingdoms_end', f'store_distance_to_party_from_party :l7 :l4 {SH}', '!ge :l7 :l3', 'assign :l3 :l7', 'assign :l8 :l5', 'assign :l50 :l4', 'end_try', f'troop_set_slot {S3} 3291 :l8', 'call_script diplomacy_start_war_between_kingdoms :l1 :l8 0', 'store_relation :l9 :l1 :l8', *rec(w_foe=':l8', w_rel=':l9'),
       'set_spawn_radius 2', f'spawn_around_party {SH} pt_looters', 'assign :l53 reg0', 'party_clear :l53', 'party_add_members :l53 trp_mercenary_swordsman 60', 'party_set_faction :l53 :l8', 'party_set_ai_behavior :l53 0', f'troop_set_slot {S3} 3292 :l53', f'spawn_around_party {SH} pt_looters', 'assign :l54 reg0', 'party_clear :l54', 'party_add_members :l54 trp_mercenary_swordsman 400', 'party_set_faction :l54 :l8', 'party_set_ai_behavior :l54 0', f'party_relocate_near_party :l54 {SH} 60',
       call('order_set', 0, 5, ':l53', 0), 'assign :l10 reg0', call('order_set', 1, 5, ':l54', 0), 'assign :l11 reg0', *[x for i in (2, 3, 4) for x in (f'troop_set_slot {S2} {ab(i) + 20} 1',)], call('order_set', 2, 6, ':l50', 0), 'assign :l12 reg0', *rec(w_o0=':l10', w_o1=':l11', w_o2=':l12'), say('전쟁')]
peace = [f'troop_get_slot :l8 {S3} 3291', 'call_script diplomacy_start_peace_between_kingdoms players_kingdom :l8 0', 'store_relation :l9 players_kingdom :l8', *rec(p_rel=':l9'), *[x for i in range(5) for x in (*a_(i, C.A_CMD, ':l10'), *rec(**{f'p_before{i}': ':l10'}))], say('평화')]
# 플레이어 패배: 군대 0이 싸우는 강한 적. 가세해서 진다
lose = [*hire(4), f'troop_get_slot :l52 {S2} {ab(0)}', call('order_stop', 0), call('release', ':l52'), f'troop_set_slot {S2} {ab(0) + GW.A_OPEN} 0', *cs(0, 10, 0), *cs(0, 11, 0), *cs(0, GW.C_SUM + 9, 0), 'party_relocate_near_party :l52 p_main_party 2', 'set_spawn_radius 1', 'spawn_around_party p_main_party pt_looters', 'assign :l53 reg0', 'party_clear :l53', 'party_add_members :l53 trp_dragon_knight 4000', 'party_set_faction :l53 fac_outlaws', 'party_set_ai_behavior :l53 4', 'party_set_ai_object :l53 :l52', 'party_relocate_near_party :l53 :l52 0',
        'try_for_range_backwards :l41 1 60', 'party_get_num_companion_stacks :l40 p_main_party', '!ge :l41 :l40', 'val_add :l41 0', ELSE, 'party_stack_get_troop_id :l42 p_main_party :l41', '!troop_is_hero :l42', 'party_stack_get_size :l43 p_main_party :l41', 'party_remove_members p_main_party :l42 :l43', 'end_try', f'troop_set_slot {S3} 3200 0', f'troop_get_slot :l54 {S2} {ab(2)}', 'party_clear :l54', 'remove_party :l54', f'troop_set_health {c0(2)} 0', 'troop_set_health trp_player 10', 'call_script omcs_validate', *c_(2, 0, ':l55'), *rec(hurt0=':l55'), say('질 전투')]
# 영주가 원본 AI로 함락: 영주 3의 부대가 가장 가까운 적 성을 강습(원본 begin_assault_on_center)
lordcap = [*hire(4), *town, call('ld_appoint', 3), 'assign :l71 reg0', f'troop_get_slot :l52 {S2} {ab(3)}', 'assign :l8 -1', 'assign :l3 1000000', 'try_for_range :l4 p_town_1 p_village_1', 'store_faction_of_party :l5 :l4', f'!eq :l5 {C.PSF}', 'party_slot_eq :l4 54 -1', f'store_distance_to_party_from_party :l7 :l4 {SH}', '!ge :l7 :l3', 'assign :l3 :l7', 'assign :l8 :l4', 'end_try', 'store_faction_of_party :l9 :l8', f'call_script diplomacy_start_war_between_kingdoms {C.PSF} :l9 0', *garrison_(':l8', 30, 'trp_looter'), call('release', ':l52'), 'party_relocate_near_party :l52 :l8 0', 'party_set_slot :l52 4 1', 'party_set_slot :l52 5 :l8', 'party_set_slot :l52 8 0', 'party_set_slot :l8 54 :l52', *cs(3, 11, 0), *cs(3, 12, 0), f'troop_set_slot {S3} 3293 :l8', 'call_script begin_assault_on_center :l8', *rec(lc_ap=':l71', lc_c=':l8'), say('영주 함락')]
clean = ['call_script omcs_cleanup', 'assign :l1 reg0', 'call_script omcs_validate', 'assign :l2 reg0', 'assign :l3 0', 'try_for_parties :l4', 'party_is_active :l4', 'party_get_template_id :l5 :l4', f'eq :l5 {C.PT}', 'val_add :l3 1', 'end_try', 'assign :l6 0', f'try_for_range :l7 0 {C.N_CMD}', f'store_mul :l8 :l7 {C.CW}', f'val_add :l8 {C.CB}', f'troop_get_slot :l9 {S1} :l8', 'gt :l9 0', 'val_add :l6 1', 'end_try', *rec(cl_left=':l1', cl_val=':l2', cl_party=':l3', cl_cmd=':l6', cl_off='omcs_off'), say('정리')]
count = ['assign :l20 0', 'assign :l21 0', 'try_for_parties :l4', 'party_is_active :l4', 'val_add :l20 1', 'party_get_template_id :l5 :l4', 'try_begin', f'eq :l5 {C.PT}', 'val_add :l21 1', 'end_try', 'end_try']
stat = ['call_script omcs_validate', 'assign :l22 reg0', 'store_current_hours :l7', 'store_current_day :l8', 'call_script omcs_mode', 'assign :l9 reg0', *count, 'store_application_time :l1', *[x for k in range(1, 14) for x in (f'troop_get_slot :l30 {S3} {LOGS + k}', *rec(**{f'lg{k}': ':l30'}))], *rec(val=':l22', hour=':l7', day=':l8', mode=':l9', parties=':l20', armies=':l21', budget='omcs_budget', app=':l1'), f'troop_get_slot :l8 {S3} 3293', 'try_begin', 'gt :l8 0', 'store_faction_of_party :l9 :l8', *rec(lc_fac=':l9'), 'end_try',
        *[x for i in range(5) for x in (*[y for nm, k in (('st', 0), ('rank', 2), ('lord', 3), ('loyal', 8), ('exp', 10), ('win', 11), ('siege', 12), ('idle', GW.C_SUM + 10), ('fail', GW.C_SUM + 9)) for y in (*c_(i, k, ':l31'), *rec(**{f'{nm}{i}': ':l31'}))], *a_(i, C.A_CMD, ':l31'), *a_(i, C.A_STATE, ':l32'), *a_(i, 28, ':l33'), *rec(**{f'cmd{i}': ':l31', f'state{i}': ':l32', f'goal{i}': ':l33'}))],
        *[f'assign :l{60 + k} 0' for k in range(9)], f'try_for_range :l0 0 {C.N_CMD}', f'store_mul :l1 :l0 {C.CW}', f'val_add :l1 {C.CB}', f'troop_get_slot :l2 {S1} :l1', *[x for k in range(5) for x in ('try_begin', f'eq :l2 {k}', f'val_add :l{60 + k} 1', 'end_try')], 'val_add :l1 3', f'troop_get_slot :l2 {S1} :l1', 'val_add :l65 :l2', 'val_add :l1 8', f'troop_get_slot :l2 {S1} :l1', 'val_add :l66 :l2', f'val_add :l1 {GW.C_SUM + 10 - 11}', f'troop_get_slot :l2 {S1} :l1', 'val_add :l67 :l2', 'end_try', *rec(**{n: f':l{60 + k}' for k, n in enumerate(('n_none', 'n_wait', 'n_army', 'n_pris', 'n_wound', 'n_lord', 'sum_win', 'sum_idle'))}), say('기록')]
# 매시간: omcs_tick 앞뒤 시각(ms)
ADD = [f'troop_get_slot :l110 {S3} {LOGS}', 'try_begin', 'eq :l110 1', 'store_application_time :l111', f'troop_set_slot {S3} {LOGS + 9} :l111', f'troop_get_slot :l112 {S3} {LOGS + 8}', f'troop_set_slot {S3} {LOGS + 8} :l111', 'store_sub :l113 :l111 :l112', f'troop_get_slot :l114 {S3} {LOGS + 7}', 'try_begin', '!ge :l113 1500', 'val_add :l114 :l113', f'troop_set_slot {S3} {LOGS + 7} :l114', f'troop_get_slot :l115 {S3} {LOGS + 10}', 'val_add :l115 1', f'troop_set_slot {S3} {LOGS + 10} :l115', 'end_try', 'end_try']
END = [f'troop_get_slot :l110 {S3} {LOGS}', 'try_begin', 'eq :l110 1', 'store_application_time :l111', f'troop_get_slot :l112 {S3} {LOGS + 9}', 'val_sub :l111 :l112', f'troop_get_slot :l113 {S3} {LOGS + 1}', 'val_add :l113 1', f'troop_set_slot {S3} {LOGS + 1} :l113', f'troop_get_slot :l114 {S3} {LOGS + 2}', 'val_add :l114 :l111', f'troop_set_slot {S3} {LOGS + 2} :l114', f'troop_get_slot :l115 {S3} {LOGS + 3}', 'val_max :l115 :l111', f'troop_set_slot {S3} {LOGS + 3} :l115',
       'call_script omcs_validate', 'assign :l116 reg0', f'troop_get_slot :l117 {S3} {LOGS + 4}', 'val_add :l117 :l116', f'troop_set_slot {S3} {LOGS + 4} :l117', 'call_script omcs_validate', f'troop_get_slot :l117 {S3} {LOGS + 5}', 'val_add :l117 reg0', f'troop_set_slot {S3} {LOGS + 5} :l117', 'end_try']
OPTS = [('big', '1. 60명', big), ('save', '2. 저장 준비', save), ('da', '3. 기록 A', dump('omcsp34a')), ('db', '4. 기록 B', dump('omcsp34b')), ('stat', '5. 기록', stat), ('next', '다음 쪽', ['jump_to_menu menu_omcsq2'])]
OPTS2 = [('vas', '1. 봉신', vassal), ('war', '2. 전쟁', war), ('pea', '3. 평화', peace), ('lose', '4. 질 전투', lose), ('lc', '5. 영주 함락', lordcap), ('clean', '6. 정리', clean)]
src, out = sys.argv[1], sys.argv[2]
assert os.sep + 'modules' + os.sep not in os.path.abspath(out).lower() + os.sep
os.makedirs(out)
for f in os.listdir(src):
    if f.endswith('.txt'):
        shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}; amod.N['menu'] += ['menu_omcsq', 'menu_omcsq2']; amod.N['qstr'] += [f'qstr_omcsq_{i}' for i in range(len(Q))]
blk = lambda L, w: ' '.join(block_tokens(assemble(L, amod, w)))  # noqa: E731


def edit(f, fn):
    L, n = split_tail(read_lines(os.path.join(out, f))); write_lines(os.path.join(out, f), fn(L) + [''] * max(n, 1))


def menus(L):
    L[1] = L[1].replace(L[1].strip(), str(int(L[1]) + 2)); i = next(k for k, x in enumerate(L) if x.startswith('menu_camp ')); h = L[i].split()
    o = lambda a, b, c: f'mno_omcsq_{a} 0 {txt("{!}OMCS판정 " + b)} {blk(c, a)} . '  # noqa: E731
    L += [f'menu_omcsq {h[1]} {txt("{!}OMCS 판정")} {h[3]} 0 {len(OPTS) + 1}', ' ' + ''.join(o(*x) for x in OPTS) + o('out', '지도로', ['change_screen_map'])]
    L += [f'menu_omcsq2 {h[1]} {txt("{!}OMCS 판정 2")} {h[3]} 0 {len(OPTS2) + 1}', ' ' + ''.join(o(*x) for x in OPTS2) + o('out', '지도로', ['change_screen_map'])]
    L[i] = L[i][:L[i].rfind(h[-1])] + str(int(h[-1]) + 1); L[i + 1] = ' ' + o('go', '메뉴', ['jump_to_menu menu_omcsq']) + L[i + 1].lstrip(); return L


def scripts(L):      # omcs_tick 앞에
    i = next(k for k, x in enumerate(L) if x.split() == ['omcs_tick', '-1']) + 1; ops, _ = parse_block(L[i].split(), 0)
    L[i] = ' ' + ' '.join(block_tokens(assemble(ADD, amod, 'tick') + ops + assemble(END, amod, 'tick'))) + ' '
    return L


def strings(L):
    L[0] = L[0].replace(L[0].strip(), str(int(L[0]) + len(Q))); return L + [f'qstr_omcsq_{i} {txt(s)}' for i, s in enumerate(Q)]


edit('scripts.txt', scripts); edit('menus.txt', menus); edit('quick_strings.txt', strings)
print('선택지', len(OPTS) + len(OPTS2))
