"""외교(DPL) 20단계: 조약 AI, 참전, 규칙 P1~P4, 사절, 선물, 영주 전령(docs/dpl/README.md 3·4-4·4-5절).

조약 값은 원본 휴전 칸(세력 슬롯 120 + 상대 - 14, DFES 세력은 + 2400)에 둔다: 1~20 불가침, 21~40 무역, 41~60 방위, 61~80 동맹.
원본 하루 트리거가 매일 1씩 줄여 단계가 내려간다. 종류 번호 1~4 = 불가침·무역·방위·동맹, 5 = 강화."""
import dfes_data as D
import dpl_data as DD
from dfes_dsl import tri, iff, loop, realm, PSF, P0, P1
from oso_ui import NOTE_NEWS, NOTE_BAD

S = DD.S
DSHAR = DD.DSHAR
SING = D.NATIONS[DD.SINGAL]['fac']
JOIN = 27                               # 보관 슬롯: 참전 처리 중(겹친 참전을 막는다)
KINDS = 5
BOX = 100                               # 알림 창 문장 칸. 창은 나중 프레임에 그려지고 그 사이 엔진 스크립트(game_get_date_text 등)가 s1~를 덮는다


def news(key, c=D.COLOR_NEWS):
    return f'display_log_message qstr_dpl_{key} {c}'


def news2(key, dark, c=D.COLOR_NEWS):
    """외교 화면(양피지)과 대화 두 곳에서 뜨는 알림: 화면 위에서는 어두운 색, 아니면 밝은 색(V035)."""
    return tri(['is_presentation_active prsnt_dpl', news(key, dark)], [news(key, c)])


def box(key, *plain):
    """알림 창: plain(링크 없는 이름 담기, 창은 <fac=..> 표식을 그리지 않는다) 뒤 문장을 s{BOX}에 지금 완성해 띄운다."""
    return [*plain, f'str_store_string {BOX} qstr_dpl_{key}', 'dialog_box qstr_dpl_box qstr_dpl_title']


def tslot(tgt, out):
    """out = 상대 tgt에 대한 휴전(조약) 칸 번호."""
    return [f'store_add {out} {tgt} 120', f'val_sub {out} {PSF}', *iff(f'ge {out} 131', f'val_add {out} 2400')]


def realms(var, tmp, *body):
    """활동 중인 왕국·DFES 국가마다."""
    return loop(var, PSF, 'fac_dragon_knights', *realm(var, tmp), f'eq {tmp} 1', f'faction_slot_eq {var} 21 0', *body)


def fac(k):
    return D.NATIONS[k]['fac']


def nation(f):
    return [f'faction_slot_eq {f} {D.FAC_ON} 1', f'faction_slot_eq {f} 21 0']


def war(a, b):
    """a가 b에 선전포고(휴전 칸을 비우고)."""
    return [*tslot(b, ':l60'), f'faction_set_slot {a} :l60 0', *tslot(a, ':l60'), f'faction_set_slot {b} :l60 0', f'call_script diplomacy_start_war_between_kingdoms {a} {b} 1']


def kind_name(kind_var, reg):
    """s{reg} = 종류 이름."""
    return tri(*[[f'eq {kind_var} {i}', f'str_store_string {reg} qstr_dpl_k{i}'] for i in range(1, KINDS)], [f'str_store_string {reg} qstr_dpl_k5'])


def scripts():
    B = {}
    # ---- 조약 맺기 <a> <b> <종류 1~4> → reg0 1 맺음, 0 전쟁 중이라 맺지 않음, 2 같거나 더 높은 조약이 있어 그대로 둠
    bonus = tri(*[[f'eq :l2 {i}', f'assign :l3 {DD.BONUS[i * 20][0]}', f'assign :l4 {DD.BONUS[i * 20][1]}'] for i in range(1, 5)])
    joins = [x for a, b in ((':l0', ':l1'), (':l1', ':l0')) for x in realms(':l10', ':l11', f'!eq :l10 {a}', f'!eq :l10 {b}', f'store_relation :l12 {b} :l10', '!ge :l12 0',
                                                                       f'store_relation :l12 {a} :l10', 'ge :l12 0', *tslot(':l10', ':l13'), f'faction_get_slot :l14 {a} :l13', '!ge :l14 1',
                                                                       f'call_script dpl_nopeace {a} :l10', 'eq reg0 0', *war(a, ':l10'))]
    made = [*bonus, 'store_relation :l5 :l0 :l1', 'store_add :l6 :l5 :l3', 'val_min :l6 :l4', 'val_max :l6 :l5',
            'set_relation :l0 :l1 :l6', 'store_mul :l7 :l2 20', *tslot(':l1', ':l8'), 'faction_set_slot :l0 :l8 :l7', *tslot(':l0', ':l8'), 'faction_set_slot :l1 :l8 :l7',
            *iff('eq :l2 4', *joins), 'call_script exchange_prisoners_between_factions :l0 :l1',
            'str_store_faction_name_link 1 :l0', 'str_store_faction_name_link 2 :l1', *kind_name(':l2', 3),
            *tri(['or:eq :l0 players_kingdom', 'eq :l1 players_kingdom', news('n_treaty_me', 0xFFEE66), *box('n_treaty_me', 'str_store_faction_name 1 :l0', 'str_store_faction_name 2 :l1')], [news('n_treaty')]),
            'call_script update_faction_notes :l0', 'call_script update_faction_notes :l1', 'assign g_recalculate_ais 1']
    B['dpl_treaty'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3',
                       *tri(['store_relation :l15 :l0 :l1', '!ge :l15 0', 'assign :l16 0'],
                            [*tslot(':l1', ':l15'), 'faction_get_slot :l15 :l0 :l15', 'store_mul :l16 :l2 20', 'ge :l15 :l16', 'assign :l16 2'],
                            [*made, 'assign :l16 1']), 'assign reg0 :l16']
    # ---- 참전 <공격> <방어> <알림>: diplomacy_start_war_between_kingdoms 끝
    B['dpl_join'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3',
                     *iff('eq :l2 1', 'eq dpl_on 1', f'troop_slot_eq {S} {JOIN} 0', f'troop_set_slot {S} {JOIN} 1',
                          *realms(':l3', ':l4', '!eq :l3 :l0', '!eq :l3 :l1', *tslot(':l1', ':l5'), 'faction_get_slot :l6 :l3 :l5', *tslot(':l0', ':l5'), 'faction_get_slot :l7 :l3 :l5',
                                  'store_relation :l8 :l3 :l0', 'store_relation :l9 :l3 :l1',
                                  *tri(['gt :l6 40', 'ge :l8 0', '!ge :l7 1', 'call_script dpl_nopeace :l3 :l0', 'eq reg0 0', 'str_store_faction_name_link 1 :l3', 'str_store_faction_name_link 2 :l1',
                                        'str_store_faction_name_link 3 :l0', news('n_join'), *war(':l3', ':l0')],
                                       ['gt :l7 60', 'ge :l9 0', '!ge :l6 1', 'call_script dpl_nopeace :l3 :l1', 'eq reg0 0', 'str_store_faction_name_link 1 :l3', 'str_store_faction_name_link 2 :l0',
                                        'str_store_faction_name_link 3 :l1', news('n_join'), *war(':l3', ':l1')])),
                          f'troop_set_slot {S} {JOIN} 0')]
    # ---- 규칙 P1~P4 (하루, 건국 직후). DFES가 켜져 있고 두 쪽이 모두 국가(P1·P3은 왕국 포함)일 때만
    p1 = iff('eq dpl_p1 1', *nation(SING), f'faction_slot_eq {DSHAR} 21 0', f'store_relation :l1 {SING} {DSHAR}',
             *iff('!ge :l1 0', f'call_script diplomacy_start_peace_between_kingdoms {SING} {DSHAR} 1'),
             f'store_relation :l1 {SING} {DSHAR}', 'val_max :l1 40', f'set_relation {SING} {DSHAR} :l1', *tslot(DSHAR, ':l2'), f'faction_set_slot {SING} :l2 80', *tslot(SING, ':l2'), f'faction_set_slot {DSHAR} :l2 80')
    p2 = iff('eq dpl_p2 1', *[x for c in DD.CRUSADERS for h in DD.CULTS for x in iff(*nation(fac(c)), *nation(fac(h)), f'store_relation :l1 {fac(c)} {fac(h)}', 'ge :l1 0', *war(fac(c), fac(h)))])
    p3 = iff('eq dpl_p3 1', *[x for h in DD.CULTS for x in iff(*nation(fac(h)), 'assign :l3 0',
                                                             *realms(':l1', ':l2', f'!eq :l1 {fac(h)}', f'store_relation :l4 {fac(h)} :l1', 'ge :l4 0', 'val_add :l3 1'),
                                                             'gt :l3 0', 'store_random_in_range :l5 0 :l3',
                                                             *realms(':l1', ':l2', f'!eq :l1 {fac(h)}', f'store_relation :l4 {fac(h)} :l1', 'ge :l4 0',
                                                                     *iff('eq :l5 0', *war(fac(h), ':l1')), 'val_sub :l5 1'))])
    p4 = iff('eq dpl_p4 1', *[x for e in DD.EXPED for k in range(D.N) if k != e
                              for x in iff(*nation(fac(e)), *nation(fac(k)), f'store_relation :l1 {fac(e)} {fac(k)}', 'gt :l1 -30', *war(fac(e), fac(k)))])
    B['dpl_rules'] = iff('eq dfes_on 1', *p1, *p2, *p3, *p4)
    # ---- 하루 <원본 인자>: randomly_start_war_peace_new 끝
    expire = realms(':l1', ':l2', *realms(':l3', ':l4', 'gt :l3 :l1', *tslot(':l3', ':l5'), 'faction_get_slot :l6 :l1 :l5',
                                         *[x for v, q in ((61, 'x_ally'), (41, 'x_def'), (21, 'x_trade')) for x in iff(f'eq :l6 {v}', 'str_store_faction_name_link 1 :l1', 'str_store_faction_name_link 2 :l3',
                                                                                                                       *tri(['or:eq :l1 players_kingdom', 'eq :l3 players_kingdom', news(q, 0xFFEE66)], [news(q)]))]))
    tier = ['assign :l9 0', *tri(['is_between :l6 20 50', 'ge :l7 30', 'assign :l9 4'], ['is_between :l6 0 30', 'ge :l7 20', 'assign :l9 3'],
                                 ['is_between :l6 0 10', 'ge :l7 10', 'assign :l9 2'], ['eq :l6 0', 'assign :l9 1'])]
    offer = ['assign :l10 -1', *iff('eq :l1 fac_player_supporters_faction', 'assign :l10 :l3'), *iff('eq :l3 fac_player_supporters_faction', 'assign :l10 :l1')]
    ai = realms(':l1', ':l2', *realms(':l3', ':l4', 'gt :l3 :l1', 'store_relation :l7 :l1 :l3', 'ge :l7 0', 'store_random_in_range :l8 0 130', 'eq :l8 0',
                                      'call_script dpl_nopeace :l1 :l3', 'eq reg0 0', *tslot(':l3', ':l5'), 'faction_get_slot :l6 :l1 :l5', *tier, 'gt :l9 0',
                                      'call_script npc_decision_checklist_peace_or_war :l1 :l3 -1', 'ge reg0 1', *offer,
                                      *tri(['ge :l10 0', 'faction_slot_eq fac_player_supporters_faction 11 trp_player', f'!troop_slot_ge {S} {DD.OFFER_FAC} 1',
                                            f'troop_set_slot {S} {DD.OFFER_FAC} :l10', f'troop_set_slot {S} {DD.OFFER_KIND} :l9', f'troop_set_slot {S} {DD.OFFER_STEP} 0',
                                            'store_current_day :l11', f'troop_set_slot {S} {DD.OFFER_DAY} :l11', 'call_script add_notification_menu menu_dpl_offer :l10 :l9'],
                                           ['eq :l10 -1', 'call_script dpl_treaty :l1 :l3 :l9'])))
    # 알림 메뉴가 뜨지 못한 제안은 3일 뒤 지운다(야영 대기 중이면 원본이 대기열에 넣지 않는다). 남으면 다음 제안이 막힌다
    stale = iff(f'troop_slot_ge {S} {DD.OFFER_FAC} 1', 'store_current_day :l11', f'troop_get_slot :l12 {S} {DD.OFFER_DAY}', 'val_sub :l11 :l12', 'ge :l11 3', f'troop_set_slot {S} {DD.OFFER_FAC} 0', f'troop_set_slot {S} {DD.OFFER_STEP} 0')
    B['dpl_daily'] = ['store_script_param_1 :l0', *iff('eq :l0 1', 'ge dpl_ver 1', *expire, 'call_script dpl_rules', *stale, *iff('eq dpl_on 1', *ai))]
    # ---- 플레이어 나라 → reg0 1: 플레이어가 국왕인 나라가 있다
    B['dpl_ruler'] = ['assign reg0 0', *iff('faction_slot_eq fac_player_supporters_faction 21 0', 'faction_slot_eq fac_player_supporters_faction 11 trp_player', 'assign reg0 1')]
    # ---- 상대의 생각 <세력> <종류 1~5> <공물(플레이어가 주면 +)> <요구 영지> <양도 영지> <먼저 청함 1> → reg0 점수(0 이상이면 수락), reg1 1 수락
    B['dpl_accept'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4', 'store_script_param :l4 5', 'store_script_param :l5 6',
                       f'store_relation :l6 :l0 {PSF}', 'faction_get_slot :l7 :l0 11', 'assign :l8 0', *iff('gt :l7 0', 'call_script troop_get_player_relation :l7', 'assign :l8 reg0'),
                       'assign :l9 -1000', f'call_script dpl_nopeace :l0 {PSF}', 'assign :l15 reg0', f'call_script dfes_nopeace :l0 {PSF}', 'val_max :l15 reg0',
                       *tri(['is_between :l1 1 5', 'ge :l6 0', 'eq :l15 0', 'store_div :l10 :l8 2', 'store_add :l9 :l6 :l10', 'store_sub :l11 :l1 1', 'val_mul :l11 10', 'val_sub :l9 :l11', 'store_random_in_range :l12 0 30', 'val_sub :l9 :l12', 'val_add :l9 15'],
                            ['eq :l1 5', '!ge :l6 0', 'eq :l15 0', f'call_script npc_decision_checklist_peace_or_war :l0 {PSF} -1', 'store_mul :l9 reg0 25', 'val_sub :l9 10',
                             *iff('eq :l5 1', 'val_add :l9 30'), 'store_div :l10 :l2 400', 'val_add :l9 :l10', 'store_div :l10 :l8 4', 'val_add :l9 :l10',
                             *iff('ge :l3 0', *iff(f'is_between :l3 {P0} p_castle_1', 'val_sub :l9 60'), *iff('is_between :l3 p_castle_1 p_village_1', 'val_sub :l9 40')),
                             *iff('ge :l4 0', *iff(f'is_between :l4 {P0} p_castle_1', 'val_add :l9 60'), *iff('is_between :l4 p_castle_1 p_village_1', 'val_add :l9 40')),
                             'store_random_in_range :l12 0 30', 'val_sub :l9 :l12']),
                       'assign reg1 0', *iff('ge :l9 0', 'assign reg1 1'), 'assign reg0 :l9']
    # ---- 결과 적용 <세력> <종류> <공물> <요구> <양도>
    B['dpl_deal'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4', 'store_script_param :l4 5',
                     *tri(['is_between :l1 1 5', f'call_script dpl_treaty {PSF} :l0 :l1'],
                          [f'call_script diplomacy_start_peace_between_kingdoms {PSF} :l0 1',
                           *iff('gt :l2 0', 'troop_remove_gold trp_player :l2'), *iff('!ge :l2 0', 'store_sub :l5 0 :l2', 'troop_add_gold trp_player :l5'),
                           # 요구 영지: 주인이 그대로 상대이고 포위(슬롯 54) 중이 아닐 때만. 양도 영지: 아직 우리 것일 때만. 못 옮기면 알린다
                           *iff('ge :l3 0', 'store_faction_of_party :l6 :l3', 'party_get_slot :l7 :l3 54',
                                *tri(['eq :l6 :l0', '!gt :l7 -1', f'call_script give_center_to_faction :l3 {PSF}'],
                                     ['eq :l6 :l0', 'str_store_party_name_link 1 :l3', news('n_fief_s', D.COLOR_BAD)],
                                     ['str_store_party_name_link 1 :l3', news('n_fief_x', D.COLOR_BAD)])),
                           *iff('ge :l4 0', 'store_faction_of_party :l6 :l4',
                                *tri([f'eq :l6 {PSF}', 'call_script give_center_to_faction :l4 :l0'],
                                     ['str_store_party_name_link 1 :l4', news('n_fief_x', D.COLOR_BAD)]))])]
    # ---- 사절 보내기 <세력> <종류> <공물> <요구> <양도>: 2~4일 뒤 답
    B['dpl_send'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l3 4', 'store_script_param :l4 5',
                     f'troop_set_slot {S} {DD.ENV_FAC} :l0', f'troop_set_slot {S} {DD.ENV_KIND} :l1', 'store_current_hours :l5', 'store_random_in_range :l6 48 97', 'val_add :l5 :l6',
                     f'troop_set_slot {S} {DD.ENV_DUE} :l5', f'troop_set_slot {S} {DD.ENV_GOLD} :l2', f'troop_set_slot {S} {DD.ENV_WANT} :l3', f'troop_set_slot {S} {DD.ENV_GIVE} :l4',
                     'str_store_faction_name_link 1 :l0', news('n_sent', NOTE_NEWS)]
    # ---- 시간: 사절이 돌아왔다. 조약은 보낸 뒤 전쟁이 났거나 같거나 더 높은 조약이 생겼으면 없던 일로 한다
    lost = ['str_store_faction_name_link 1 :l2', news('n_lost', D.COLOR_BAD), *box('n_lost', 'str_store_faction_name 1 :l2')]
    answer = ['str_store_faction_name_link 1 :l2', *kind_name(':l3', 2),
              'assign :l7 1', *iff('gt :l4 0', 'store_troop_gold :l8 trp_player', '!ge :l8 :l4', 'assign :l7 0'),
              *tri(['is_between :l3 1 5', f'store_relation :l9 {PSF} :l2', '!ge :l9 0', news('n_void', D.COLOR_BAD), *box('n_void', 'str_store_faction_name 1 :l2')],
                   ['is_between :l3 1 5', *tslot(':l2', ':l9'), f'faction_get_slot :l9 {PSF} :l9', 'store_mul :l10 :l3 20', 'ge :l9 :l10', news('n_keep', D.COLOR_BAD), *box('n_keep', 'str_store_faction_name 1 :l2')],
                   ['eq :l7 0', news('n_nogold', D.COLOR_BAD), *box('n_nogold', 'str_store_faction_name 1 :l2')],
                   # 조약은 dpl_treaty가 대화 상자를 띄운다. s1·s2는 dpl_deal이 덮으니 다시 담는다
                   ['call_script dpl_accept :l2 :l3 :l4 :l5 :l6 0', 'eq reg1 1', 'call_script dpl_deal :l2 :l3 :l4 :l5 :l6',
                    'str_store_faction_name_link 1 :l2', *kind_name(':l3', 2), news('n_yes', 0xFFEE66), *iff('eq :l3 5', *box('n_yes', 'str_store_faction_name 1 :l2'))],
                   # 거절: dpl_accept가 s1·s2를 덮었을 수 있어 다시 담는다
                   ['str_store_faction_name_link 1 :l2', *kind_name(':l3', 2), news('n_no', D.COLOR_BAD), *box('n_no', 'str_store_faction_name 1 :l2')])]
    B['dpl_envoy'] = [*iff(f'troop_slot_ge {S} {DD.ENV_FAC} 1', 'store_current_hours :l0', f'troop_get_slot :l1 {S} {DD.ENV_DUE}', 'ge :l0 :l1',
                           *[f'troop_get_slot :l{2 + i} {S} {s}' for i, s in enumerate((DD.ENV_FAC, DD.ENV_KIND, DD.ENV_GOLD, DD.ENV_WANT, DD.ENV_GIVE))], f'troop_set_slot {S} {DD.ENV_FAC} 0',
                           # 왕이 아니게 됐거나 상대 나라가 사라졌으면 제안은 없던 일이 된다(돈과 영지는 그대로)
                           'call_script dpl_ruler', *tri(['or:eq reg0 0', '!faction_slot_eq :l2 21 0', *lost], answer))]
    # ---- 선물 <대상 병종(군주·영주·귀부인)> <디나르> → reg0 1 줬다, 0 대기 중, 2 돈이 모자람, 3 관계가 상한(원 관계 = 병종 슬롯 22, 또는 보이는 관계 100)이라 보내지 않음. 7일에 한 번
    B['dpl_gift'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'assign reg0 0', 'store_current_day :l2', f'store_add :l3 :l0 {DD.GIFT_AT}', f'troop_get_slot :l4 {S} :l3',
                     'store_troop_gold :l5 trp_player',
                     *tri(['gt :l4 :l2', *news2('n_gift_wait', NOTE_BAD, D.COLOR_BAD)], ['!ge :l5 :l1', *news2('n_nogold2', NOTE_BAD, D.COLOR_BAD), 'assign reg0 2'],
                          ['call_script troop_get_player_relation :l0', 'troop_get_slot :l9 :l0 22', 'or:ge :l9 100', 'ge reg0 100', 'str_store_troop_name_link 1 :l0', *news2('n_gift_full', NOTE_BAD, D.COLOR_BAD), 'assign reg0 3'],
                          ['troop_remove_gold trp_player :l1', 'store_add :l6 :l2 7', f'troop_set_slot {S} :l3 :l6', 'store_div :l7 :l1 1000', 'val_max :l7 1', *iff('ge :l1 5000', 'val_add :l7 1'),
                           'call_script troop_get_player_relation :l0', 'assign :l8 reg0', 'call_script change_player_relation_with_troop :l0 :l7',
                           'call_script troop_get_player_relation :l0', 'store_sub reg1 reg0 :l8', 'str_store_troop_name_link 1 :l0', *news2('n_gift', NOTE_NEWS), 'assign reg0 1'])]
    # ---- 주민 기부 <거점>: 2천 디나르, 번영 +3, 관계 +2, 7일에 한 번
    B['dpl_donate'] = ['store_script_param_1 :l0', 'store_current_day :l2', f'store_add :l3 :l0 {DD.GIFT_AT * 2}', f'troop_get_slot :l4 {S} :l3', 'store_troop_gold :l5 trp_player',
                       *tri(['gt :l4 :l2', news('n_donate_wait', NOTE_BAD)], ['!ge :l5 2000', news('n_nogold2', NOTE_BAD)],
                            ['troop_remove_gold trp_player 2000', 'store_add :l6 :l2 7', f'troop_set_slot {S} :l3 :l6', 'call_script change_center_prosperity :l0 3',
                             'call_script change_player_relation_with_center :l0 2', 'str_store_party_name_link 1 :l0', news('n_donate', NOTE_NEWS)])]
    # ---- 영주 전령 <영주> <명령>: 72시간 동안 영주 AI 결정을 덮는다
    O = DD.ORDER_SLOT
    B['dpl_order'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'troop_get_slot :l2 :l0 10',
                      *iff('gt :l2 0', 'party_is_active :l2', f'party_set_slot :l2 {O} :l1', 'store_current_hours :l3', 'val_add :l3 72', f'party_set_slot :l2 {O + 2} :l3',
                           # 거점으로: 가장 가까운 자기 나라 거점
                           'assign :l4 -1', 'assign :l5 100000', 'store_faction_of_troop :l6 :l0',
                           *loop(':l7', P0, P1, 'store_faction_of_party :l8 :l7', 'eq :l8 :l6', 'store_distance_to_party_from_party :l9 :l7 :l2', '!ge :l9 :l5', 'assign :l5 :l9', 'assign :l4 :l7'),
                           f'party_set_slot :l2 {O + 1} :l4', 'call_script npc_decision_checklist_party_ai :l0', 'call_script party_set_ai_state :l2 reg0 reg1',
                           'str_store_troop_name_link 1 :l0', *tri(*[[f'eq :l1 {i}', news(f'n_ord{i}', NOTE_NEWS)] for i in range(4)]))]
    # npc_decision_checklist_party_ai 끝 <영주>: 명령이 살아 있으면 reg0·reg1을 바꾼다
    B['dpl_order_ai'] = ['store_script_param_1 :l0', 'assign :l1 reg0', 'assign :l2 reg1', 'troop_get_slot :l3 :l0 10',
                         *iff('gt :l3 0', 'party_is_active :l3', f'party_get_slot :l4 :l3 {O}', 'gt :l4 0', f'party_get_slot :l5 :l3 {O + 2}', 'store_current_hours :l6',
                              *tri(['ge :l6 :l5', f'party_set_slot :l3 {O} 0'],
                                   [f'eq :l4 {DD.ORD_FOLLOW}', 'assign :l1 11', 'assign :l2 p_main_party'],
                                   [f'party_get_slot :l7 :l3 {O + 1}', 'gt :l7 0', f'eq :l4 {DD.ORD_HOME}', 'assign :l1 7', 'assign :l2 :l7'],
                                   [f'party_get_slot :l7 :l3 {O + 1}', 'gt :l7 0', f'eq :l4 {DD.ORD_PATROL}', 'assign :l1 4', 'assign :l2 :l7'])),
                         'assign reg0 :l1', 'assign reg1 :l2']
    # ---- 화면 조회 <a> <b> → reg0 상태(0 평화, 1 불가침, 2 무역, 3 방위, 4 동맹, 5 전쟁), reg1 남은 일
    B['dpl_status'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_relation :l2 :l0 :l1', *tslot(':l1', ':l3'), 'faction_get_slot :l4 :l0 :l3', 'assign reg1 0',
                       *tri(['!ge :l2 0', 'assign reg0 5'], ['!ge :l4 1', 'assign reg0 0'],
                            ['store_add :l5 :l4 19', 'store_div reg0 :l5 20', 'val_min reg0 4', 'store_sub :l6 reg0 1', 'val_mul :l6 20', 'store_sub reg1 :l4 :l6'])]
    return B


NAMES = ['dpl_treaty', 'dpl_join', 'dpl_rules', 'dpl_daily', 'dpl_ruler', 'dpl_accept', 'dpl_deal', 'dpl_send', 'dpl_envoy', 'dpl_gift', 'dpl_donate', 'dpl_order', 'dpl_order_ai', 'dpl_status']
TEXTS = [('title', '외교'), ('k1', '불가침 조약'), ('k2', '무역 협정'), ('k3', '방위 조약'), ('k4', '동맹'), ('k5', '강화'),
         ('n_treaty', '{s1}와(과) {s2}이(가) {s3}을 맺었습니다.'), ('n_treaty_me', '{s1}와(과) {s2}이(가) {s3}을 맺었습니다.'),
         ('n_join', '{s1}이(가) {s2}와(과)의 조약에 따라 {s3}에 선전포고했습니다.'),
         ('x_ally', '{s1}와(과) {s2}의 동맹 기한이 끝나 방위 조약으로 낮아집니다.'), ('x_def', '{s1}와(과) {s2}의 방위 조약 기한이 끝나 무역 협정으로 낮아집니다.'),
         ('x_trade', '{s1}와(과) {s2}의 무역 협정 기한이 끝나 불가침 조약으로 낮아집니다.'),
         ('n_sent', '{s1}에 사절을 보냈습니다. 2~4일 뒤 답을 가져옵니다.'), ('n_yes', '{s1}이(가) {s2} 제안을 받아들였습니다.'), ('n_no', '{s1}이(가) {s2} 제안을 거절했습니다.'),
         ('n_nogold', '공물로 줄 돈이 모자라 사절이 {s1}과(와)의 협상을 그만두었습니다.'), ('n_nogold2', '돈이 모자랍니다.'),
         ('n_gift_wait', '선물은 7일에 한 번만 보낼 수 있습니다.'), ('n_gift', '{s1}이(가) 선물을 받았습니다. (관계 +{reg1})'), ('n_donate', '{s1} 주민에게 기부했습니다. 번영과 주민 관계가 오릅니다.'),
         ('n_ord0', '{s1}에게 자유롭게 움직이라고 전했습니다.'), ('n_ord1', '{s1}에게 내 부대를 따르라고 전했습니다.'), ('n_ord2', '{s1}에게 가까운 거점으로 가라고 전했습니다.'),
         ('n_ord3', '{s1}에게 가까운 거점 주변을 순찰하라고 전했습니다.'), ('box', '{s100}')]
