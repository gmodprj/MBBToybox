"""NFR 스크립트 본문(기호 줄, pf_hooks.assemble). 지역 변수 :l90~:l92는 칸 주소용으로 남긴다."""
import nfr_data as NF
import dfes_data as D
import dpl_data as DD
from dfes_dsl import iff, tri, loop, realm
from oso_ui import NOTE_NEWS, NOTE_BAD

S = NF.S
FIRST_PT = NF.PT[0][0]            # 부대 틀 번호 = FIRST_PT + KW * k + 종류(NF.PT_KIND 번호)
KW = len(NF.PT_KIND)
HERETIC = NF.KEY['heretic']


def cfg(key, r):
    """r = 설정 값(기본 + 차)."""
    return [f'store_add {r} nfr_d_{key} {NF.DEF[key]}']


def fslot(k, f):
    """:l90 = 세력 k의 칸 f 번호."""
    return [f'store_mul :l90 {k} {NF.FW}', f'val_add :l90 {NF.FB + f}']


def fget(x, k, f):
    return [*fslot(k, f), f'troop_get_slot {x} {S} :l90']


def fput(k, f, v):
    return [*fslot(k, f), f'troop_set_slot {S} :l90 {v}']


# 무료(조건 없이) 모집은 NFR 설정의 치트(nfr_cheat)가 켜졌을 때만(Q9·Q16, 2026-12-09 사용자 수정: 게임 치트 모드와 무관).
# 치트나 이 기능이 꺼져 있으면 무료 표시도 끈다
SYNC_FREE = ['try_begin', '!eq nfr_cheat 1', 'assign nfr_free 0', 'else_try_begin', '!eq nfr_off 0', 'assign nfr_free 0', 'end_try']


def scripts(field_min):
    """field_min: NF.FIELD_PT 순서의 원래 틀 최소 인원(이 아래로 줄면 야전 부대를 보충)."""
    B = {}
    # 병종 → reg0 1 영웅, 2 가신, 0 그 밖
    B['nfr_kind'] = ['store_script_param_1 :l0', 'assign :l1 0',
                     *[x for h in NF.HEROES for x in iff(f'eq :l0 {h}', 'assign :l1 1')],
                     *[x for a, b in NF.VASSAL_RANGES for x in iff(f'is_between :l0 {a} {b}', 'assign :l1 2')],
                     'assign reg0 :l1']
    # 세력 번호 k → reg0 영웅 보충 틀(상위·최상위·특수를 설정 비율로)
    B['nfr_hero_pt'] = ['store_script_param_1 :l0', 'store_random_in_range :l1 0 100', *cfg('h1', ':l2'), *cfg('h2', ':l3'), 'val_add :l3 :l2',
                        *tri(['!ge :l1 :l2', 'store_random_in_range :l5 0 3', *[x for i, kd in enumerate(NF.H1_KINDS) for x in iff(f'eq :l5 {i}', f'assign :l4 {kd}')]],
                             ['!ge :l1 :l3', 'assign :l4 1'], ['assign :l4 2']),
                        f'store_mul reg0 :l0 {KW}', 'val_add reg0 :l4', f'val_add reg0 {FIRST_PT}']
    # <부대> <선두 병종> <원래 틀> → reg0 붙일 틀. 국가 영웅·가신의 영주 부대만 바꾼다
    B['nfr_pick'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'assign :l9 :l2',
                     *iff('eq nfr_off 0', 'party_slot_eq :l0 0 13', 'gt :l1 0', 'store_faction_of_troop :l3 :l1', 'call_script dfes_of_fac :l3', 'assign :l4 reg0', 'ge :l4 0',
                          'call_script nfr_kind :l1', 'assign :l5 reg0',
                          *tri(['eq :l5 1', 'call_script nfr_hero_pt :l4', 'assign :l9 reg0'],
                               ['eq :l5 2', 'store_random_in_range :l6 0 100', *cfg('vassal', ':l7'), '!ge :l6 :l7', f'store_mul :l9 :l4 {KW}', f'val_add :l9 {NF.PT_KIND.index("v")}', f'val_add :l9 {FIRST_PT}'])),
                     'assign reg0 :l9']
    # 세력 번호 k: 이단자 국가의 야전 영웅 부대(영주 부대가 아님)가 원래 틀 최소 인원 아래면 하루 한 번 영웅 보충 틀
    B['nfr_field'] = ['store_script_param_1 :l0',
                      *iff('eq nfr_off 0', f'eq :l0 {HERETIC}', f'call_script dfes_of_fac {D.NATIONS[HERETIC]["fac"]}', 'eq reg0 :l0',
                           f'store_mul :l91 :l0 {D.W}', f'val_add :l91 {D.BASE + D.HEAL}', f'troop_get_slot :l5 {D.S} :l91', 'gt :l5 0',
                           'try_for_parties :l1', 'party_get_template_id :l2 :l1', 'assign :l4 -1',
                           *[x for p, m in zip(NF.FIELD_PT, field_min, strict=True) for x in iff(f'eq :l2 {p}', f'assign :l4 {m}')], 'ge :l4 0',
                           'party_is_active :l1', 'party_get_num_companions :l3 :l1', '!ge :l3 :l4',
                           'call_script nfr_hero_pt :l0', 'party_add_template :l1 reg0', 'end_try')]
    B.update(points())
    B.update(recruit())
    B.update(cheat())
    return B


def cheat():
    """시험·치트 화면(NFR 설정의 치트를 켰을 때)이 부르는 것."""
    B = {}
    # 세력 번호 k → reg0 지도에 있는 영웅 부대(-1)
    B['nfr_hero_party'] = ['store_script_param_1 :l0', 'assign :l1 -1',
                           *[x for k in range(NF.N) for x in iff(f'eq :l0 {k}', *[y for i in range(len(NF.HEROES_OF[k])) for y in iff(
                               '!ge :l1 0', f'call_script dfes_hero_party {k} {i}', 'gt reg0 0', 'party_is_active reg0', 'assign :l1 reg0')])],
                           'assign reg0 :l1']
    # 영웅 부대를 플레이어 곁으로 <k>. 지도에 없으면 중립일 때 첫 영웅의 부대를 DFES 출현과 같은 방식(틀 슬롯 7)으로 곁에 낸다(포로인 영웅은 내지 않음)
    # (dfes_raid의 출현 조건: 세력이 중립이고, 영구 이탈·쇠퇴·멸망이 아님. 야전 세력은 처치 기록을 넘긴 영웅을 내지 않음)
    def may(k, n):
        t, p = n['heroes'][0]
        if n.get('field'):
            return [f'troop_get_slot :l5 {D.S} {D.BASE + D.W * k + DD.KILL}', f'store_num_parties_destroyed_by_player :l6 {p}', '!gt :l6 :l5',
                    f'store_num_parties_of_template :l6 {p}', '!gt :l6 0']
        return [f'call_script unique_hero_can_spawn {t} {p}', 'eq reg34 1']
    spawn = [x for k, n in enumerate(D.NATIONS) for x in iff(
        f'eq :l0 {k}', f'troop_slot_eq {D.S} {D.BASE + D.W * k + D.STATE} {D.NEUTRAL}', f'!troop_slot_ge {n["heroes"][0][0]} 8 1', f'call_script dfes_cell {n["heroes"][0][0]}', '!ge reg0 0', *may(k, n),
        'set_spawn_radius 3', f'spawn_around_party p_main_party {n["heroes"][0][1]}', 'assign :l1 reg0', f'party_template_set_slot {n["heroes"][0][1]} 7 :l1')]
    B['nfr_cheat_move'] = ['store_script_param_1 :l0', 'call_script nfr_hero_party :l0', 'assign :l1 reg0', *fac_of(':l2', ':l0'),
                           # 거점에 들어가(붙어) 있는 부대는 떼어야 옮겨진다
                           *tri(['gt :l1 0', 'party_get_attached_to :l9 :l1', *iff('ge :l9 0', 'party_detach :l1'), 'party_relocate_near_party :l1 p_main_party 3', 'str_store_party_name 1 :l1', f'display_message qstr_nfr_c_moved {NOTE_NEWS}'],
                                ['call_script dfes_of_fac :l2', '!eq reg0 :l0', *spawn, 'gt :l1 0', 'str_store_party_name 1 :l1', f'display_message qstr_nfr_c_spawned {NOTE_NEWS}'],
                                [f'display_message qstr_nfr_c_nohero {NOTE_BAD}'])]
    # 즉시 건국 <k>: 플레이어에게 가장 가까운, 그 세력과 플레이어 쪽(플레이어 세력, 속한 왕국) 것이 아닌 도시·성을 영웅 부대가 DFES 함락 경로로 차지한다
    B['nfr_cheat_found'] = ['store_script_param_1 :l0', *fac_of(':l1', ':l0'), 'call_script nfr_hero_party :l0', 'assign :l2 reg0', 'call_script dfes_of_fac :l1',
                            *tri(['eq reg0 :l0', f'display_message qstr_nfr_c_already {NOTE_BAD}'], ['!gt :l2 0', f'display_message qstr_nfr_c_f_nohero {NOTE_BAD}'],
                                 ['assign :l3 -1', 'assign :l4 999999',
                                  *loop(':l5', 'p_town_1', 'p_village_1', 'store_faction_of_party :l6 :l5', '!eq :l6 :l1', '!eq :l6 fac_player_supporters_faction', '!eq :l6 players_kingdom',
                                        'store_distance_to_party_from_party :l7 p_main_party :l5',
                                        '!ge :l7 :l4', 'assign :l4 :l7', 'assign :l3 :l5'),
                                  '!ge :l3 0', f'display_message qstr_nfr_c_f_nocenter {NOTE_BAD}'],
                                 ['call_script dfes_capture :l2 :l3', 'call_script dfes_of_fac :l1',
                                  *tri(['eq reg0 :l0', 'call_script give_center_to_faction :l3 :l1', 'str_store_party_name 1 :l3', f'display_message qstr_nfr_c_founded {NOTE_NEWS}'],
                                       [f'display_message qstr_nfr_c_fail {NOTE_BAD}'])])]
    # 지위 점수 <k> <값> <1 더하기, 0 정하기>: 알림 없이 바꾸고 알린 지위도 맞춘다
    B['nfr_cheat_pts'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', *fget(':l3', ':l0', NF.PTS),
                          *tri(['eq :l2 1', 'val_add :l3 :l1'], ['assign :l3 :l1']), 'val_max :l3 0', *fput(':l0', NF.PTS, ':l3'),
                          'call_script nfr_rank :l0', *fput(':l0', NF.SHOWN, 'reg0')]
    return B


def quote_ops():
    # 견적과 결제는 같은 순서로 정원과 등급 한도를 적용한다.
    # 입력 l0 국가, 출력 l4 견적, l5 가능 수, l7 소지금, l18 요청 수, ROWC 줄별 가능 수.
    def rows(*body):
        return loop(':l1', 0, ':l2', *body)
    return [
        f'troop_get_slot :l2 {S} {NF.NROW}', *[x for t in range(4) for x in ('call_script nfr_left :l0 ' + str(t), f'troop_set_slot {S} {NF.LEFT + t} reg0')],
        'party_get_free_companions_capacity :l3 p_main_party', 'val_max :l3 0', 'assign :l17 :l3', 'assign :l18 0', 'assign :l4 0', 'assign :l5 0', 'assign :l6 0',
        # 고르지 않은 줄에 지난 값이 남지 않게 ROWC를 먼저 비운다
        *rows(f'store_add :l22 :l1 {NF.ROWC}', f'troop_set_slot {S} :l22 0', f'store_add :l10 :l1 {NF.ROWN}', f'troop_get_slot :l11 {S} :l10', 'gt :l11 0', 'val_add :l18 :l11', 'assign :l12 :l11',
              f'store_add :l13 :l1 {NF.ROWG}', f'troop_get_slot :l13 {S} :l13', f'val_add :l13 {NF.LEFT}', f'troop_get_slot :l14 {S} :l13',
              *iff('ge :l14 0', 'val_min :l11 :l14', 'val_sub :l14 :l11', f'troop_set_slot {S} :l13 :l14'),
              'val_min :l11 :l3', 'val_sub :l3 :l11', *iff('!eq :l11 :l12', 'assign :l6 1'), f'troop_set_slot {S} :l22 :l11',
              f'store_add :l15 :l1 {NF.ROWT}', f'troop_get_slot :l15 {S} :l15', 'call_script nfr_cost :l15', 'store_mul :l16 reg0 :l11', 'val_add :l4 :l16', 'val_add :l5 :l11'),
        'store_troop_gold :l7 trp_player'
    ]


def recruit():
    B = {}
    # 주 새로 시작 <k>: 168시간이 지났으면 시작 시각을 지금으로, 등급별 수 0
    B['nfr_week'] = ['store_script_param_1 :l0', 'store_current_hours :l1', *fget(':l2', ':l0', NF.WEEK), 'store_sub :l3 :l1 :l2',
                     *iff(f'ge :l3 {NF.WEEK_HOURS}', *fput(':l0', NF.WEEK, ':l1'), *[x for t in range(4) for x in fput(':l0', NF.CNT0 + t, 0)])]
    # 이번 주 남은 수 <k> <등급> → reg0(−1 무제한, 0 잠김·다 씀)
    B['nfr_left'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'call_script nfr_week :l0', 'assign :l9 0', *SYNC_FREE,
                     *tri(['eq nfr_free 1', 'assign :l9 -1'],
                          ['call_script nfr_can :l0', 'eq reg0 0', 'assign :l2 reg1', 'assign :l3 reg2',
                           *tri(['eq :l3 7', f'ge :l2 {NF.UNLIMITED_REL}', 'assign :l9 -1'],
                                ['assign :l4 -1', *[x for r in range(7) for x in iff(f'eq :l3 {r + 1}', f'assign :l4 {NF.OPEN[r]}')], 'ge :l4 :l1',
                                 *tri(['eq :l1 0', 'store_mul :l5 :l3 10'], ['eq :l1 1', 'store_sub :l5 :l3 2', 'val_mul :l5 6'], ['eq :l1 2', 'store_sub :l5 :l3 4', 'val_mul :l5 4'], ['assign :l5 3']),
                                 *tri(['ge :l2 60', 'val_mul :l5 2'], ['ge :l2 40', 'val_mul :l5 3', 'val_div :l5 2']),
                                 *fslot(':l0', NF.CNT0), 'val_add :l90 :l1', f'troop_get_slot :l7 {S} :l90', 'store_sub :l9 :l5 :l7', 'val_max :l9 0'])]),
                     'assign reg0 :l9']
    # 1명 값 <병종> → reg0(무료 모드 0)
    B['nfr_cost'] = ['store_script_param_1 :l0', *SYNC_FREE, *tri(['eq nfr_free 1', 'assign :l1 0'], ['call_script game_get_join_cost :l0', 'assign :l1 reg0']), 'assign reg0 :l1']
    # 모집 <k>: 화면 줄(ROWT 병종, ROWN 수, ROWG 등급, NROW 줄 수)을 한도·자리로 줄인 수(ROWC)로, 돈이 되면 더한다. reg0 = 모집한 수
    # 한 명도 모집하지 못하면 까닭 한 줄만 내고 수량 칸·돈·주간 수는 그대로다. 돈과 주간 수는 실제로 들어온 수(party_add_members의 reg0)로 뺀다
    rows = lambda *body: loop(':l1', 0, ':l2', *body)  # noqa: E731
    B['nfr_buy'] = ['store_script_param_1 :l0', *quote_ops(), 'assign :l9 0',
                    *tri(['eq :l5 0', 'eq :l18 0', f'display_message qstr_nfr_none {NOTE_BAD}'],
                         ['eq :l5 0', *tri(['eq :l17 0', f'display_message qstr_nfr_none_room {NOTE_BAD}'], [f'display_message qstr_nfr_none_week {NOTE_BAD}'])],
                         ['gt :l4 :l7', 'assign reg1 :l4', f'display_message qstr_nfr_nogold {NOTE_BAD}'],
                         ['assign :l20 0', 'assign :l21 0',      # 실제 든 돈, 실제 들어온 수
                          *rows(f'store_add :l22 :l1 {NF.ROWC}', f'troop_get_slot :l11 {S} :l22', 'gt :l11 0', f'store_add :l15 :l1 {NF.ROWT}', f'troop_get_slot :l15 {S} :l15',
                                'party_add_members p_main_party :l15 :l11', 'assign :l19 reg0', 'call_script nfr_cost :l15', 'store_mul :l16 reg0 :l19', 'val_add :l20 :l16', 'val_add :l21 :l19',
                                *iff('!eq :l19 :l11', 'assign :l6 1'),
                                *iff('eq nfr_free 0', f'store_add :l13 :l1 {NF.ROWG}', f'troop_get_slot :l13 {S} :l13', *fslot(':l0', NF.CNT0), 'val_add :l90 :l13',
                                     f'troop_get_slot :l14 {S} :l90', 'val_add :l14 :l19', f'troop_set_slot {S} :l90 :l14')),
                          *tri(['gt :l21 0', *rows(f'store_add :l10 :l1 {NF.ROWN}', f'troop_set_slot {S} :l10 0'), *iff('eq :l6 1', f'display_message qstr_nfr_cut {NOTE_BAD}'),
                                *iff('gt :l20 0', 'troop_remove_gold trp_player :l20'), 'assign reg1 :l21', 'assign reg2 :l20', f'display_message qstr_nfr_bought {NOTE_NEWS}', 'assign :l9 :l21'],
                               [f'display_message qstr_nfr_none_room {NOTE_BAD}'])]),
                    'assign reg0 :l9']
    return B


BOX_K = 103                         # 나라 k의 지위 알림 창 문장 = 문자열 103 + k(엔진은 창을 그릴 때 문장을 채우므로 나라마다 칸을 나눈다). 100은 외교 창
S_FAC, S_RANK = 101, 102            # 알림 문구의 세력·지위 이름. 원본 메뉴가 퀘스트 갈고리 앞뒤로 쓰는 문자열 1·2를 건드리지 않는다
# 갈고리(nfr_quest·nfr_gift·nfr_battle)는 원본 스크립트 한가운데서 불린다: 호출자의 reg0~2를 담아 두었다 되돌린다
SAVE = [f'assign :l8{i} reg{i}' for i in range(3)]
LOAD = [f'assign reg{i} :l8{i}' for i in range(3)]
GOOD, BAD = D.COLOR_NEWS, D.COLOR_BAD      # 지도·대화·전투에 뜨는 지위 점수·지위 알림. 양피지 위(메뉴, 외교 화면)와 모집·치트 화면의 알림은 NOTE_NEWS·NOTE_BAD(V035, W1)
PF = 'fac_player_faction'


def note(key, light, dark, d=':l10'):
    """알림 한 줄: d가 1이면(양피지 위) 어두운 색. d가 None이면 늘 밝은 색."""
    if d is None:
        return [f'display_message qstr_nfr_{key} {light}']
    return tri([f'eq {d} 1', f'display_message qstr_nfr_{key} {dark}'], [f'display_message qstr_nfr_{key} {light}'])


def fac_of(x, k):
    """x = 세력 번호 k의 세력(DFES 세력 칸 FAC)."""
    return [f'store_mul :l91 {k} {D.W}', f'val_add :l91 {D.BASE + D.FAC}', f'troop_get_slot {x} {D.S} :l91']


def announce(d=':l10'):
    """점수 알림과 지위 비교: :l0 세력 번호, :l5 지금 점수, :l6 점수 변화(0이면 점수 줄 없음), d 색(note). nfr_add와 nfr_tell이 함께 쓴다."""
    return [*fac_of(':l7', ':l0'), f'str_store_faction_name {S_FAC} :l7', 'assign reg2 :l5',
            *tri(['gt :l6 0', 'assign reg1 :l6', *note('pts_up', GOOD, NOTE_NEWS, d)],
                 ['!ge :l6 0', 'store_sub reg1 0 :l6', *note('pts_down', BAD, NOTE_BAD, d)]),
            'call_script nfr_rank :l0', 'assign :l8 reg0', *fget(':l9', ':l0', NF.SHOWN),
            *iff('!eq :l8 :l9', *fput(':l0', NF.SHOWN, ':l8'),
                 *iff('gt :l9 0', *fac_of(':l7', ':l0'), f'str_store_faction_name {S_FAC} :l7',
                      *rank_name(':l8', S_RANK, 'rkto'), 'assign reg2 :l5',
                      *tri(['gt :l6 0', *note('rank_new', GOOD, NOTE_NEWS, d)], note('rank_new', BAD, NOTE_BAD, d)),
                      *[x for k in range(NF.N) for x in iff(f'eq :l0 {k}', f'str_store_string {BOX_K + k} qstr_nfr_rank_new', f'dialog_box qstr_nfr_box{k} qstr_nfr_title')]))]


def points():
    B = {}
    # 점수 → 지위 <k> → reg0 1~7
    B['nfr_rank'] = ['store_script_param_1 :l0', *fget(':l1', ':l0', NF.PTS), 'assign :l2 1', *[x for t in NF.RANKS[1:] for x in iff(f'ge :l1 {t}', 'val_add :l2 1')], 'assign reg0 :l2']
    # 점수 조건 <k> → reg0 0 가능·1 꺼짐·2 국가 아님·3 조건 미달, reg1 관계, reg2 지위(가능할 때만, 아니면 0)
    B['nfr_can'] = ['store_script_param_1 :l0', *SYNC_FREE, *fac_of(':l1', ':l0'), f'store_relation :l2 :l1 {PF}', 'assign :l5 0',
                    *tri(['!eq nfr_off 0', 'assign :l3 1'], ['call_script dfes_of_fac :l1', '!eq reg0 :l0', 'assign :l3 2'],
                         ['!eq players_kingdom :l1', *cfg('rel', ':l4'), '!ge :l2 :l4', 'assign :l3 3'], ['assign :l3 0', 'call_script nfr_rank :l0', 'assign :l5 reg0']),
                    'assign reg0 :l3', 'assign reg1 :l2', 'assign reg2 :l5']
    # 점수 더하기 <k> <변화> <강제 1: 조건 없이(나라가 국가이기만 하면)> <메뉴 1: 게임 메뉴에서 불림, 2: 알림을 지도로 미룸>. 0 아래로 내리지 않는다. 지위가 바뀌면 알림 창과 같은 문장의 기록 줄
    # (메뉴 선택지 안에서 띄운 창은 보이지 않을 수 있다. 그 나라에서 처음 점수가 움직일 때는 알린 지위가 비어 있어(0) 알림 없이 맞추기만 한다)
    # 매개변수는 늘 넷을 준다(빠뜨리면 앞 호출의 값이 남는다). :l10 = 양피지 위(메뉴나 외교 화면)
    # 2(전투): 승리 메뉴는 곧바로 대화 화면(어두운 나무판)으로 넘어가는 일이 많아 한 색으로는 읽히지 않는다. 점수만 반영하고 바뀐 값을 HOLD에 모은다(nfr_tell이 알림)
    B['nfr_add'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l2 3', 'store_script_param :l10 4',
                    *iff('eq :l10 0', 'is_presentation_active prsnt_dpl', 'assign :l10 1'), 'call_script nfr_can :l0', 'assign :l3 reg0',
                    *iff('eq nfr_off 0', 'or:eq :l3 0', 'eq :l2 1', '!eq :l3 2', '!eq :l1 0',
                         *fget(':l4', ':l0', NF.PTS), 'store_add :l5 :l4 :l1', 'val_max :l5 0', *fput(':l0', NF.PTS, ':l5'), 'store_sub :l6 :l5 :l4',
                         *tri(['eq :l10 2', *fget(':l9', ':l0', NF.HOLD), 'val_add :l9 :l6', *fput(':l0', NF.HOLD, ':l9')], announce()))]
    # 미뤄 둔 전투 알림(dfes_tick 끝, 지도에서 한 시간마다): 세력마다 HOLD를 비우고, 기능이 켜져 있으면 지금 점수를 합계로 밝은 색 알림과 지위 비교
    B['nfr_tell'] = [*SAVE, *loop(':l0', 0, NF.N, *fget(':l6', ':l0', NF.HOLD), '!eq :l6 0', *fput(':l0', NF.HOLD, 0), 'eq nfr_off 0', *fget(':l5', ':l0', NF.PTS), *announce(None)), *LOAD]
    # 퀘스트 끝 <퀘스트> <완료율, -1 = 실패>: 의뢰한 사람이 국가의 영주면. 메뉴가 끝낸 것이면(QMENU 1) 어두운 색. 완료율 75% 미만은 점수 없음(원본은 이때 관계를 깎는다)
    B['nfr_quest'] = ['store_script_param :l0 1', 'store_script_param :l1 2',
                      *iff('eq nfr_off 0', *SAVE, 'quest_get_slot :l2 :l0 6',
                           *iff('gt :l2 0', 'troop_slot_eq :l2 2 2', 'store_faction_of_troop :l3 :l2', 'call_script dfes_of_fac :l3', 'assign :l4 reg0', 'ge :l4 0',
                                *tri(['ge :l1 75', *cfg('q_ok', ':l5'), 'assign :l6 :l5', 'val_mul :l5 :l1', 'val_div :l5 100', *iff('gt :l6 0', 'val_max :l5 1')], ['ge :l1 0', 'assign :l5 0'], [*cfg('q_fail', ':l5'), 'val_mul :l5 -1']),
                                f'troop_get_slot :l7 {S} {NF.QMENU}', 'call_script nfr_add :l4 :l5 0 :l7'),
                           *LOAD)]
    # 완료율로 끝낸 퀘스트 <퀘스트> <완료율>(finish_quest·finish_quest_simple 머리). 이어지는 end_quest가 다시 세지 않게 표시를 남긴다
    B['nfr_quest_fin'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_add :l2 :l0 1', f'troop_set_slot {S} {NF.QDONE} :l2', 'call_script nfr_quest :l0 :l1']
    # 퀘스트가 끝남 <퀘스트>(end_quest 머리): 완료율 없이 성공 표시로 끝났으면 100%로 센다(실패·포기는 이미 세었고, 표시 없음은 점수 없음)
    B['nfr_quest_end'] = ['store_script_param :l0 1', f'troop_get_slot :l1 {S} {NF.QDONE}', f'troop_set_slot {S} {NF.QDONE} 0', 'store_add :l2 :l0 1',
                          *iff('!eq :l1 :l2', 'check_quest_succeeded :l0', '!check_quest_failed :l0', 'call_script nfr_quest :l0 100')]
    # 전투 끝 <이김 1/0>(승리·패배 메뉴 머리에서만 불린다): 같은 결과(시각·승패·적 부대)는 한 번만. 적은 전쟁 중인 왕국이나 국가의 부대만(산적·국가 아닌 세력은 없음)
    B['nfr_battle'] = ['store_script_param_1 :l0', 'store_current_hours :l1', 'val_mul :l1 2', 'val_add :l1 :l0', f'troop_get_slot :l2 {S} {NF.BT_HOUR}', f'troop_get_slot :l3 {S} {NF.BT_PARTY}', 'assign :l4 1',
                       *iff('eq :l1 :l2', 'eq :l3 g_enemy_party', 'assign :l4 0'),
                       *iff('eq :l4 1', 'eq nfr_off 0', 'ge g_enemy_party 0', *SAVE, f'troop_set_slot {S} {NF.BT_HOUR} :l1', f'troop_set_slot {S} {NF.BT_PARTY} g_enemy_party',
                            'store_faction_of_party :l5 g_enemy_party', *realm(':l5', ':l12'), 'party_get_num_companions :l6 p_total_enemy_casualties',
                            *loop(':l7', 0, NF.N, *fac_of(':l8', ':l7'), 'call_script dfes_of_fac :l8', 'eq reg0 :l7',
                                  *tri(['eq :l5 :l8', *cfg('attack', ':l9'), 'val_mul :l9 -1', 'call_script nfr_add :l7 :l9 1 2'],
                                       ['eq :l12 1', 'store_relation :l10 :l5 :l8', '!ge :l10 0',
                                        *tri(['eq :l0 1', 'store_div :l9 :l6 30', 'val_add :l9 1', *cfg('win', ':l11'), 'val_min :l9 :l11'], [*cfg('loss', ':l9'), 'val_mul :l9 -1']),
                                        'call_script nfr_add :l7 :l9 0 2'])),
                            *LOAD)]
    # 선물·기부 <세력> <금액> <메뉴 1>: 1천 디나르마다 1, 한 번 최대 gift
    B['nfr_gift'] = ['store_script_param :l0 1', 'store_script_param :l1 2', 'store_script_param :l5 3',
                     *iff('eq nfr_off 0', *SAVE, 'call_script dfes_of_fac :l0', 'assign :l2 reg0',
                          *iff('ge :l2 0', 'store_div :l3 :l1 1000', *cfg('gift', ':l4'), 'val_min :l3 :l4', 'gt :l3 0', 'call_script nfr_add :l2 :l3 0 :l5'),
                          *LOAD)]
    return B


def rank_name(r, s, q='rk'):
    """s{s} = 지위 r(1~7)의 이름(q='rkto'면 조사 '로·으로'를 붙인 이름)."""
    return [x for i in range(7) for x in iff(f'eq {r} {i + 1}', f'str_store_string {s} qstr_nfr_{q}{i + 1}')]


def ro(nm):
    """이름 + 조사: 끝 글자에 받침이 없거나 ㄹ이면 '로', 아니면 '으로'."""
    return nm + ('로' if (ord(nm[-1]) - 0xAC00) % 28 in (0, 8) else '으로')


# 문구의 {s101}·{s102} = S_FAC·S_RANK
TEXTS = [('pts_up', '{s101} 지위 점수 +{reg1} (합계 {reg2})'), ('pts_down', '{s101} 지위 점수 -{reg1} (합계 {reg2})'),
         ('box', '{s100}'), ('title', '중립 국가 지위'), ('rank_new', '{s101}에서 당신의 지위가 {s102} 바뀌었습니다. (지위 점수 {reg2})'),
         *[(f'rk{i + 1}', nm) for i, nm in enumerate(NF.RANK_NAMES)], ('rk0', '없음'),
         ('cut', '부대 자리나 이번 주 한도가 모자라 일부만 모집합니다.'), ('none', '모집할 병력을 고르십시오.'),
         ('nogold', '돈이 모자랍니다. ({reg1} 디나르 필요)'), ('bought', '{reg1}명을 모집했습니다. ({reg2} 디나르)')]
# 나중에 더한 문구. 빠른 문자열 번호가 밀리지 않게 화면 문구(nfr_ui.TEXTS) 뒤에 붙이고 새 문구는 끝에만 더한다
TEXTS2 = [*[(f'box{k}', f'{{s{BOX_K + k}}}') for k in range(NF.N)],
          ('none_room', '부대에 남은 자리가 없어 모집하지 못했습니다.'), ('none_week', '이번 주 한도가 남지 않아 모집하지 못했습니다.'),
          *[(f'rkto{i + 1}', ro(nm)) for i, nm in enumerate(NF.RANK_NAMES)]]
NAMES = ['nfr_kind', 'nfr_hero_pt', 'nfr_pick', 'nfr_field', 'nfr_rank', 'nfr_can', 'nfr_add', 'nfr_quest', 'nfr_battle', 'nfr_gift',
         'nfr_week', 'nfr_left', 'nfr_cost', 'nfr_buy', 'nfr_hero_party', 'nfr_cheat_move', 'nfr_cheat_found', 'nfr_cheat_pts',
         'nfr_quest_fin', 'nfr_quest_end', 'nfr_tell']      # 새 스크립트는 끝에만
