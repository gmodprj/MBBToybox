"""PCTF 생성기: 스크립트 생성. 조립과 실행은 core_patch.py(모두 거기서 다시 내보낸다)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pctf_const import *  # noqa: E402,F401,F403
from pctf_ui import *  # noqa: E402,F401,F403


def build_scripts(o, c):
    """c: data, pool, holders, item_count, sample_items, main_party, q, sid, ek_body, ek_foot"""
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']
    lt = NEG | o['ge']
    le = NEG | o['gt']

    op = ops_of(o)

    def param(dest, n):
        return op('store_script_param', dest, n)

    def profile_base(dest, p):
        return [op('store_mul', dest, p, PROFILE_STRIDE), op('val_add', dest, PROFILE_BASE)]

    def get_field(dest, base, field, tmp):
        return [op('store_add', tmp, base, field), op('troop_get_slot', dest, D, tmp)]

    def set_field(base, field, value, tmp):
        return [op('store_add', tmp, base, field), op('troop_set_slot', D, tmp, value)]

    def expected_position(p, tree, node):
        """p번 Pool 병종의 1부터 시작하는 트리·노드 번호. 예비 병종은 호출하지 않는다."""
        return [op('store_div', tree, p, NODES), op('val_add', tree, 1),
                op('store_mod', node, p, NODES), op('val_add', node, 1)]

    reset = [
        op('try_for_range', L(0), 0, POOL),     # 편집된 병종의 이름·장비를 먼저 되돌린다.
        *profile_base(L(1), L(0)),
        *get_field(L(2), L(1), F_EDITED, L(3)),
        *get_field(L(4), L(1), F_EQUIP_SET, L(3)),
        op('val_add', L(2), L(4)),
        op('gt', L(2), 0),
        op('call_script', sid['pctf_reset_troop'], L(0)),
        op('try_end'),
        op('troop_set_slot', D, UI_TREE, 0), op('troop_set_slot', D, UI_NODE, 0),
        *[op('troop_set_slot', D, k, 0) for k in range(WS_POOL, WS_PAGE + 1)], op('troop_set_slot', D, T_FILTER, 0),
        op('troop_set_slot', D, UI_CLONE, 0),
        op('troop_set_slot', D, S_MAGIC, MAGIC), op('troop_set_slot', D, S_VERSION, VERSION),
        op('troop_set_slot', D, S_ENABLED, 1), op('troop_set_slot', D, S_TREES, TREES),
        op('troop_set_slot', D, S_POOL, POOL), op('troop_set_slot', D, S_STATE, 0),
        op('troop_set_slot', D, S_ERRORS, 0),
        op('try_for_range', L(0), 0, TREES),
        op('store_mul', L(1), L(0), TREE_STRIDE), op('val_add', L(1), TREE_BASE),
        op('store_mul', L(2), L(0), NODES), op('val_add', L(2), c['pool']),
        *set_field(L(1), T_STATUS, 1, L(3)), *set_field(L(1), T_ROOT, L(2), L(3)),
        *set_field(L(1), T_NODES, NODES, L(3)),
        op('try_end'),
        op('try_for_range', L(0), 0, POOL),
        *profile_base(L(1), L(0)),
        op('try_for_range', L(2), 0, PROFILE_STRIDE),
        *set_field(L(1), L(2), 0, L(3)),
        op('try_end'),
        op('try_begin'), (lt, L(0), WIRED),
        *expected_position(L(0), L(4), L(5)),
        *set_field(L(1), F_TREE, L(4), L(3)), *set_field(L(1), F_NODE, L(5), L(3)),
        op('try_end'),
        op('try_end'),
    ]

    validate = [
        op('assign', L(0), 0),
        op('troop_get_slot', L(1), D, S_MAGIC),
        op('try_begin'), (neq, L(1), MAGIC), op('val_add', L(0), 1), op('try_end'),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), (neq, L(1), VERSION), op('val_add', L(0), 1), op('try_end'),
        op('try_for_range', L(2), 0, TREES),
        op('store_mul', L(3), L(2), TREE_STRIDE), op('val_add', L(3), TREE_BASE),
        *get_field(L(4), L(3), T_ROOT, L(5)),
        op('store_mul', L(6), L(2), NODES), op('val_add', L(6), c['pool']),
        op('try_begin'), (neq, L(4), L(6)), op('val_add', L(0), 1), op('try_end'),
        *get_field(L(4), L(3), T_NODES, L(5)),
        op('try_begin'), (neq, L(4), NODES), op('val_add', L(0), 1), op('try_end'),
        op('try_end'),
        op('try_for_range', L(2), 0, POOL),
        *profile_base(L(3), L(2)),
        *get_field(L(4), L(3), F_TREE, L(5)),
        *get_field(L(6), L(3), F_NODE, L(5)),
        op('assign', L(7), 0), op('assign', L(8), 0),
        op('try_begin'), (lt, L(2), WIRED), *expected_position(L(2), L(7), L(8)), op('try_end'),
        op('try_begin'), (neq, L(4), L(7)), op('val_add', L(0), 1),
        op('else_try'), (neq, L(6), L(8)), op('val_add', L(0), 1), op('try_end'),
        *get_field(L(15), L(3), F_EDITED, L(5)),
        op('try_begin'), op('gt', L(15), 1), op('val_add', L(0), 1),
        op('else_try'), (lt, L(15), 0), op('val_add', L(0), 1), op('try_end'),
        *get_field(L(20), L(3), F_TYPE, L(5)),
        op('try_begin'), op('ge', L(20), len(TYPE_NAMES)), op('val_add', L(0), 1),
        op('else_try'), (lt, L(20), 0), op('val_add', L(0), 1), op('try_end'),
        *get_field(L(19), L(3), F_EQUIP_SET, L(5)),
        op('try_begin'), op('eq', L(19), 1),
        op('try_for_range', L(16), 0, EQUIP_SLOTS),
        op('store_add', L(17), L(16), F_EQUIP),
        *get_field(L(24), L(3), L(17), L(5)),
        op('store_mod', L(18), L(24), IMOD_MUL), op('store_div', L(25), L(24), IMOD_MUL),     # 아이템+1, 접두사
        op('try_begin'), op('gt', L(18), c['item_count']), op('val_add', L(0), 1),
        op('else_try'), (lt, L(24), 0), op('val_add', L(0), 1),
        op('else_try'), op('ge', L(25), IM.N_IMODS), op('val_add', L(0), 1),
        op('else_try'), op('eq', L(18), 0), op('gt', L(25), 0), op('val_add', L(0), 1),
        op('else_try'), op('gt', L(18), 0),     # 아이템 유형이 착용 칸과 맞는지 검사한다.
        op('store_sub', L(21), L(18), 1),
        op('item_get_type', L(22), L(21)),
        op('call_script', sid['pctf_slot_accepts'], L(16), L(22)),
        op('try_begin'), op('eq', reg(0), 0), op('val_add', L(0), 1), op('try_end'),
        op('try_end'),
        op('try_end'),
        op('else_try'), (neq, L(19), 0), op('val_add', L(0), 1),
        op('try_end'),
        op('try_end'),
        op('try_for_range', L(23), 0, MAX_TREES),
        op('call_script', sid['pctf_g_check'], L(23)), op('val_add', L(0), reg(0)),
        op('try_end'),
        op('troop_set_slot', D, S_ERRORS, L(0)),
        op('assign', L(1), STATE_VALID),
        op('try_begin'), op('gt', L(0), 0), op('assign', L(1), STATE_INVALID), op('try_end'),
        op('troop_set_slot', D, S_STATE, L(1)),
        op('assign', reg(0), L(0)),
    ]

    restore = [
        param(L(0), 1),
        *profile_base(L(1), L(0)),
        *get_field(L(2), L(1), F_EDITED, L(3)),
        op('try_begin'), op('eq', L(2), 1),
        op('store_add', L(4), L(0), c['pool']),
        op('store_add', L(5), L(0), c['holders']),
        op('str_store_troop_name', 1, L(5)), op('troop_set_name', L(4), 1),
        op('str_store_troop_name_plural', 1, L(5)), op('troop_set_plural_name', L(4), 1),
        op('try_end'),
        *get_field(L(6), L(1), F_EQUIP_SET, L(3)),
        op('try_begin'), op('eq', L(6), 1),
        op('call_script', sid['pctf_apply_equipment'], L(0)),
        op('try_end'),
        op('call_script', sid['pctf_lv_apply'], L(0)),
        op('call_script', sid['pctf_cls_apply'], L(0)),
    ]

    apply_equipment = [
        param(L(0), 1),
        *profile_base(L(1), L(0)),
        op('store_add', L(2), L(0), c['pool']),
        *get_field(L(3), L(1), F_EQUIP_SET, L(4)),
        # troop_clear_inventory는 착용 칸(0~9)을 비우지 않고, troop_equip_items는 이미 찬 칸을 더 나은 아이템으로만 바꾼다.
        # 착용 칸을 직접 비우고 저장한 칸에 그대로 넣어야 복사 뒤 낮은 등급으로 바꾼 장비도 반영된다.
        op('troop_clear_inventory', L(2)),
        *[op('troop_set_inventory_slot', L(2), ek, -1) for ek in range(EQUIP_SLOTS)],
        op('try_begin'), op('eq', L(3), 1),
        op('try_for_range', L(5), 0, EQUIP_SLOTS),
        op('store_add', L(6), L(5), F_EQUIP),
        *get_field(L(8), L(1), L(6), L(4)),
        op('store_mod', L(7), L(8), IMOD_MUL), op('store_div', L(9), L(8), IMOD_MUL),
        op('gt', L(7), 0), op('val_sub', L(7), 1),
        op('troop_set_inventory_slot', L(2), L(5), L(7)),
        op('troop_set_inventory_slot_modifier', L(2), L(5), L(9)),
        op('try_end'),
        op('else_try'),
        *[op('troop_add_item', L(2), item, 0) for item in c['starter']],
        op('troop_equip_items', L(2)),
        op('try_end'),
    ]

    default_name = [    # 컴파일된 기본 이름을 s1에 만든다.
        param(L(0), 1),
        op('try_begin'), (lt, L(0), WIRED),
        *expected_position(L(0), reg(0), reg(1)),
        op('try_begin'), (lt, reg(1), 10), op('str_store_string', 1, q['dflt_lo']),
        op('else_try'), op('str_store_string', 1, q['dflt_hi']), op('try_end'),
        op('else_try'),
        op('store_sub', reg(1), L(0), WIRED), op('val_add', reg(1), 1),
        op('try_begin'), (lt, reg(1), 10), op('str_store_string', 1, q['dflt_res_lo']),
        op('else_try'), op('str_store_string', 1, q['dflt_res_hi']), op('try_end'),
        op('try_end'),
    ]

    def write_names(p, troop, holder):
        return [op('store_add', troop, p, c['pool']), op('store_add', holder, p, c['holders']),
                op('troop_set_name', troop, 1), op('troop_set_plural_name', troop, 1),
                op('troop_set_name', holder, 1), op('troop_set_plural_name', holder, 1)]

    set_name = [    # s1의 이름을 병종과 보관 영웅에 쓴다.
        param(L(0), 1),
        *write_names(L(0), L(1), L(2)),
        *profile_base(L(3), L(0)),
        *set_field(L(3), F_EDITED, 1, L(4)),
    ]

    reset_troop = [
        param(L(0), 1),
        *profile_base(L(1), L(0)),
        *set_field(L(1), F_EDITED, 0, L(2)),
        *set_field(L(1), F_TYPE, 0, L(2)),
        *set_field(L(1), F_EQUIP_SET, 0, L(2)),
        op('try_for_range', L(3), 0, EQUIP_SLOTS),
        op('store_add', L(4), L(3), F_EQUIP),
        *set_field(L(1), L(4), 0, L(2)),
        op('try_end'),
        op('call_script', sid['pctf_default_name'], L(0)),
        *write_names(L(0), L(5), L(6)),
        op('call_script', sid['pctf_apply_equipment'], L(0)),
        op('store_mul', L(7), L(0), UW_STRIDE), op('val_add', L(7), UW_BASE),     # 승급 비용·주급도 기본으로
        op('troop_set_slot', D, L(7), 0), op('val_add', L(7), 1), op('troop_set_slot', D, L(7), 0),
        op('store_add', L(7), L(0), LV_BASE), op('troop_set_slot', D, L(7), 0),     # 목표 레벨(이미 오른 레벨은 엔진이 못 내림)
        op('store_add', L(7), L(0), UXP_BASE), op('troop_set_slot', D, L(7), 0),    # 승급 경험치
        op('store_add', L(7), L(0), CLS_BASE), op('troop_set_slot', D, L(7), 0),    # 병과는 유형(신병)을 따른다
        op('call_script', sid['pctf_cls_apply'], L(0)),
    ]

    clone = [
        param(L(0), 1), param(L(1), 2),
        *profile_base(L(2), L(0)),
        *profile_base(L(3), L(1)),
        op('store_add', L(4), L(0), c['pool']),
        op('str_store_troop_name', 1, L(4)),
        op('call_script', sid['pctf_set_name'], L(1)),
        *get_field(L(5), L(2), F_TYPE, L(6)),
        *set_field(L(3), F_TYPE, L(5), L(6)),
        *get_field(L(5), L(2), F_EQUIP_SET, L(6)),
        *set_field(L(3), F_EQUIP_SET, L(5), L(6)),
        op('try_for_range', L(7), 0, EQUIP_SLOTS),
        op('store_add', L(8), L(7), F_EQUIP),
        *get_field(L(5), L(2), L(8), L(6)),
        *set_field(L(3), L(8), L(5), L(6)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(1)),
        op('try_for_range', L(7), 0, UW_STRIDE),       # 승급 비용·주급
        op('store_mul', L(8), L(0), UW_STRIDE), op('val_add', L(8), UW_BASE), op('val_add', L(8), L(7)), op('troop_get_slot', L(5), D, L(8)),
        op('store_mul', L(8), L(1), UW_STRIDE), op('val_add', L(8), UW_BASE), op('val_add', L(8), L(7)), op('troop_set_slot', D, L(8), L(5)),
        op('try_end'),
        op('store_add', L(8), L(0), LV_BASE), op('troop_get_slot', L(5), D, L(8)),     # 목표 레벨: 원본의 지금 레벨까지
        op('store_add', L(9), L(0), c['pool']), op('store_character_level', L(6), L(9)), op('val_max', L(5), L(6)),
        op('store_add', L(8), L(1), LV_BASE), op('troop_set_slot', D, L(8), L(5)),
        op('call_script', sid['pctf_lv_apply'], L(1)),
        op('store_add', L(8), L(0), UXP_BASE), op('troop_get_slot', L(5), D, L(8)),     # 승급 경험치
        op('store_add', L(8), L(1), UXP_BASE), op('troop_set_slot', D, L(8), L(5)),
        op('store_add', L(8), L(0), CLS_BASE), op('troop_get_slot', L(5), D, L(8)),     # 병과
        op('store_add', L(8), L(1), CLS_BASE), op('troop_set_slot', D, L(8), L(5)),
        op('call_script', sid['pctf_cls_apply'], L(1)),
        op('store_add', L(10), L(0), c['pool']), op('store_add', L(11), L(1), c['pool']),
    ]
    # 능력치(속성·숙련·스킬, 편집 화면의 STAT_ALL)를 레벨 적용 뒤에 복사한다. 2026-12-02 사용자 지적: 공방
    # 복제·붙여넣기에서 장비만 복사되고 능력치는 트리 복제(pctf_t_clone)에서만 따로 복사되고 있었다.
    for kind, idx, *_ in STAT_ALL:
        if kind == 2:
            clone.append(op('store_skill_level', L(12), idx, L(10)))
        else:
            clone.append(op({0: 'store_attribute_level', 1: 'store_proficiency_level'}[kind], L(12), L(10), idx))
        clone.append(op({0: 'troop_set_attribute', 1: 'troop_set_proficiency', 2: 'troop_set_skill'}[kind], L(11), idx, L(12)))

    selected = [    # 화면에서 선택한 Pool 번호를 reg0에 돌려준다. 공방 목록 선택(WS_POOL)이 우선이다.
        op('troop_get_slot', L(0), D, UI_TREE),
        op('troop_get_slot', L(1), D, UI_NODE),
        op('troop_get_slot', L(2), D, WS_POOL),
        op('try_begin'), op('gt', L(2), 0), op('store_sub', reg(0), L(2), 1),
        op('else_try'), (lt, L(0), TREES),
        op('store_mul', reg(0), L(0), NODES), op('val_add', reg(0), L(1)),
        op('else_try'),
        op('store_add', reg(0), WIRED, L(1)),
        op('try_end'),
    ]

    initialize = [
        op('troop_get_slot', L(0), D, S_MAGIC),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), (neq, L(0), MAGIC), op('call_script', sid['pctf_reset']),
        op('else_try'), op('eq', L(1), 1),      # v1은 편집 표시 하나로 이름과 장비를 함께 나타냈다.
        op('try_for_range', L(2), 0, POOL),
        *profile_base(L(3), L(2)),
        *get_field(L(4), L(3), F_EDITED, L(5)),
        op('eq', L(4), 1),
        *set_field(L(3), F_EQUIP_SET, 1, L(5)),
        op('try_end'),
        op('troop_set_slot', D, S_VERSION, 2),
        op('try_end'),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), op('eq', L(1), 2),     # v2는 장비를 앞 칸부터 저장했다. 착용 칸으로 다시 배치한다.
        op('try_for_range', L(2), 0, POOL),
        *profile_base(L(3), L(2)),
        *get_field(L(4), L(3), F_EQUIP_SET, L(5)),
        op('eq', L(4), 1),
        op('try_for_range', L(6), 0, EQUIP_SLOTS),
        op('store_add', L(7), L(6), F_EQUIP),
        *get_field(L(8), L(3), L(7), L(5)),
        op('store_add', L(9), L(6), UI_SCRATCH),
        op('troop_set_slot', D, L(9), L(8)),
        *set_field(L(3), L(7), 0, L(5)),
        op('try_end'),
        op('try_for_range', L(6), 0, EQUIP_SLOTS),
        op('store_add', L(9), L(6), UI_SCRATCH),
        op('troop_get_slot', L(8), D, L(9)),
        op('gt', L(8), 0), op('val_sub', L(8), 1),
        op('call_script', sid['pctf_place_item'], L(2), L(8)),
        op('try_end'),
        op('try_end'),
        op('troop_set_slot', D, S_VERSION, 3),
        op('try_end'),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), op('eq', L(1), 3),     # v3의 고정 트리를 Graph로 옮긴다.
        op('call_script', sid['pctf_g_seed']),
        op('troop_set_slot', D, S_VERSION, 4),
        op('try_end'),
        op('troop_get_slot', L(1), D, S_VERSION),
        op('try_begin'), op('eq', L(1), 4),     # v4의 모집 설정을 20개용 구역으로 옮기고 늘어난 Root 칸을 비운다.
        op('try_for_range', L(2), 0, TREES * R_STRIDE),
        op('store_add', L(3), OLD_R_BASE, L(2)), op('troop_get_slot', L(4), D, L(3)), op('troop_set_slot', D, L(3), 0),
        op('store_add', L(3), R_BASE, L(2)), op('troop_set_slot', D, L(3), L(4)),
        op('try_end'),
        op('try_for_range', L(2), TREES * R_STRIDE, MAX_TREES * R_STRIDE),
        op('store_add', L(3), R_BASE, L(2)), op('troop_set_slot', D, L(3), 0),
        op('try_end'),
        op('try_for_range', L(2), TREES, MAX_TREES),
        op('store_add', L(3), G_TREE_BASE, L(2)), op('troop_set_slot', D, L(3), 0),
        op('try_end'),
        op('troop_set_slot', D, S_TREES, TREES), op('troop_set_slot', D, UI_T_PAGE, 0),
        op('try_for_range', L(2), 0, TREES),
        op('store_add', L(3), c.get('old_tree_names', 0), L(2)), op('str_store_troop_name', 7, L(3)),
        op('store_add', L(3), c.get('tree_names', 0), L(2)),
        op('troop_set_name', L(3), 7), op('troop_set_plural_name', L(3), 7),
        op('try_end'),
        op('troop_set_slot', D, S_VERSION, VERSION),
        op('try_end'),
        op('troop_get_slot', L(9), D, SEARCH_READY),    # 로드 뒤 처음 한 번만 비운다(장비 편집에서 돌아와도 검색어 유지).
        op('try_begin'), op('eq', L(9), 0), op('troop_set_slot', D, SEARCH_READY, 1),
        op('str_store_string', 6, q['blank']),      # 검색어 보관 영웅의 기본 이름(PCTF_Search)이 검색어로 쓰이지 않게 비운다.
        *[op('troop_set_name', c.get(k, 0), 6) for k in ('search_holder', 'search_trees', 'search_ws', 'status_holder', 'ws_name_buf',
                                                          'x_name_buf')],
        *[op('troop_set_slot', D, k, 0) for k in (WS_EDIT_POOL, WS_TYPE_BUF, WS_NAME_SET, WS_DIALOG)],     # 보관 이름과 함께 공방 입력 상태도 푼다
        op('try_end'),
        op('troop_get_slot', L(9), D, X_DONE),      # 로드(새 게임)마다 처음 한 번 공용 파일을 적용한다.
        op('try_begin'), op('eq', L(9), 0), op('troop_set_slot', D, X_DONE, 1),
        op('troop_get_slot', L(9), D, X_OFF), op('eq', L(9), 0),
        op('troop_get_slot', L(9), D, X_FILE), op('call_script', sid['pctf_x_import'], L(9)), op('eq', reg(0), 1),
        op('display_message', q['x_auto_loaded']),
        op('try_end'),
        # Pool 전부의 병과를 기대 병과로(직접 고른 병과가 있으면 그것, 없으면 유형). 새 게임에서는 로드 때의 pctf_restore_troop이
        # 돌지 않아 엔진 기본 병과(궁수)가 남는다. reg0은 건드리지 않는다(로드 훅 wse_savegame_loaded가 아래 pctf_validate의 reg0을 읽는다).
        op('try_for_range', L(2), 0, POOL), op('call_script', sid['pctf_cls_apply'], L(2)), op('try_end'),
        op('call_script', sid['pctf_validate']),
    ]

    def in_type(value, types):
        """value가 types 중 하나이면 L(9)를 1로 만든다."""
        out = []
        for t in types:
            out += [op('try_begin'), op('eq', value, t), op('assign', L(9), 1), op('try_end')]
        return out

    slot_accepts = [    # (착용 칸, 아이템 유형) -> reg0 1/0
        param(L(0), 1), param(L(1), 2),
        op('assign', L(9), 0),
        op('try_begin'), (lt, L(0), 4), *in_type(L(1), WEAPON_TYPES), op('try_end'),
    ]
    for ek, t in ARMOR_SLOT_TYPE.items():
        slot_accepts += [op('try_begin'), op('eq', L(0), ek), op('eq', L(1), t), op('assign', L(9), 1), op('try_end')]
    slot_accepts.append(op('assign', reg(0), L(9)))

    item_allowed = [    # (아이템, 유형) -> reg0 1/0. 튜토리얼·연습용 아이템은 목록에서 뺀다(고유 아이템은 넣는다).
        param(L(0), 1), param(L(1), 2),
        op('assign', reg(0), 0),
        op('assign', L(3), 0),
    ]
    for lo, hi in c['excluded']:
        item_allowed += [op('try_begin'), op('ge', L(0), lo), (lt, L(0), hi), op('assign', L(3), 1), op('try_end')]
    item_allowed += [
        op('try_begin'), op('eq', L(3), 0),
        op('item_get_type', L(2), L(0)), op('eq', L(2), L(1)),
        op('assign', reg(0), 1),
        op('try_end'),
    ]

    place_item = [      # (Pool 번호, 아이템): 유형에 맞는 첫 빈 칸에 넣는다.
        param(L(0), 1), param(L(1), 2),
        *profile_base(L(2), L(0)),
        op('item_get_type', L(3), L(1)),
        op('assign', L(4), -1),
        op('try_for_range', L(5), 0, len(SLOT_NAMES)),
        op('eq', L(4), -1),
        op('call_script', sid['pctf_slot_accepts'], L(5), L(3)),
        op('eq', reg(0), 1),
        op('store_add', L(6), L(5), F_EQUIP),
        *get_field(L(7), L(2), L(6), L(8)),
        op('eq', L(7), 0),
        op('assign', L(4), L(6)),
        op('try_end'),
        op('try_begin'), op('ge', L(4), 0),
        op('store_add', L(9), L(1), 1),
        *set_field(L(2), L(4), L(9), L(8)),
        op('try_end'),
    ]

    default_equipment = [
        param(L(0), 1),
        *profile_base(L(1), L(0)),
        *set_field(L(1), F_EQUIP_SET, 0, L(2)),
        op('try_for_range', L(3), 0, EQUIP_SLOTS),
        op('store_add', L(4), L(3), F_EQUIP),
        *set_field(L(1), L(4), 0, L(2)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(0)),
    ]

    T0, H0 = c['pool'], c['holders']
    b0 = PROFILE_BASE
    sample = [
        op('str_store_string', 1, q['sample_name']),
        op('troop_set_name', tagged('trp', T0), 1), op('troop_set_plural_name', tagged('trp', T0), 1),
        op('troop_set_name', tagged('trp', H0), 1), op('troop_set_plural_name', tagged('trp', H0), 1),
        op('troop_clear_inventory', tagged('trp', T0)),
        *[op('troop_set_inventory_slot', tagged('trp', T0), ek, -1) for ek in range(EQUIP_SLOTS)],
    ]
    for ek, item in zip(SAMPLE_SLOTS, c['sample_items']):
        sample += [op('troop_add_item', tagged('trp', T0), item, 0),
                   op('troop_set_slot', D, b0 + F_EQUIP + ek, item + 1)]
    sample += [
        op('troop_equip_items', tagged('trp', T0)),
        op('troop_set_slot', D, b0 + F_EDITED, 1),
        op('troop_set_slot', D, b0 + F_EQUIP_SET, 1),
        op('party_add_members', tagged('party', c['main_party']), tagged('trp', T0), 3),
        op('display_message', q['sample_done']),
    ]

    W, DUMMY = c['wardrobe'], c['dummy']
    in_group = []
    for g, (_, types) in enumerate(EQ_GROUPS):
        for t in types:
            in_group += [op('try_begin'), op('eq', L(0), g), op('eq', L(5), t), op('assign', L(6), 1), op('try_end')]

    ench_auto = []
    for im in IM.AUTO_ORDER:
        ench_auto += [op('try_begin'), op('eq', L(11), 0), op('item_has_modifier', L(7), im), op('assign', L(11), im), op('try_end')]
    eq_fill = [         # 현재 분류·쪽의 아이템을 보관 영웅의 인벤토리에 넣는다(고른 강화 등급을 붙여서).
        op('troop_get_slot', L(10), D, UI_EQ_IMOD),
        op('troop_get_slot', L(0), D, UI_EQ_GROUP),
        op('troop_get_slot', L(1), D, UI_EQ_PAGE),
        op('troop_get_inventory_capacity', L(2), W),
        op('val_sub', L(2), EQ_RESERVED), op('val_max', L(2), 1),
        op('store_mul', L(3), L(1), L(2)),
        op('store_add', L(4), L(3), L(2)),
        op('assign', L(8), 0),
        op('set_show_messages', 0),
        op('troop_clear_inventory', W),
        *[op('troop_set_inventory_slot', W, ek, -1) for ek in range(EQUIP_SLOTS)],
        op('try_for_range', L(7), 1, c['item_count']),
        op('item_get_type', L(5), L(7)),
        op('assign', L(6), 0),
        *in_group,
        op('eq', L(6), 1),
        op('call_script', sid['pctf_item_allowed'], L(7), L(5)),
        op('eq', reg(0), 1),
        op('try_begin'), op('ge', L(8), L(3)), (lt, L(8), L(4)),
        op('assign', L(11), 0),
        op('try_begin'), op('eq', L(10), -1),       # 최고 등급: 허용 접두사 중 가격 배율이 가장 높은 것
        *ench_auto,
        op('else_try'), op('gt', L(10), 0), op('item_has_modifier', L(7), L(10)), op('assign', L(11), L(10)),
        op('try_end'),
        op('troop_add_item', W, L(7), L(11)), op('try_end'),
        op('val_add', L(8), 1),
        op('try_end'),
        op('troop_sort_inventory', W),
        op('set_show_messages', 1),
        op('troop_set_slot', D, UI_EQ_TOTAL, L(8)),
        op('troop_set_slot', D, UI_EQ_PER, L(2)),
    ]

    eq_open = [         # (분류 또는 -1): 대역 병종을 꾸며 게임 기본 장비 화면을 연다.
        param(L(0), 1),
        op('try_begin'), op('ge', L(0), 0),
        op('troop_set_slot', D, UI_EQ_GROUP, L(0)), op('troop_set_slot', D, UI_EQ_PAGE, 0),
        op('try_end'),
        op('call_script', sid['pctf_eq_fill']),
        op('call_script', sid['pctf_selected']), op('assign', L(1), reg(0)),
        *profile_base(L(2), L(1)),
        op('store_add', L(3), L(1), c['pool']),
        op('str_store_troop_name', 1, L(3)),
        # 장비 화면의 플레이어 캐릭터창은 보관 영웅을 표시하므로 양쪽 모두 선택한 병종으로 맞춘다.
        op('troop_set_name', DUMMY, 1), op('troop_set_plural_name', DUMMY, 1),
        op('troop_set_name', W, 1), op('troop_set_plural_name', W, 1),
        op('troop_get_type', L(4), L(3)), op('troop_set_type', DUMMY, L(4)), op('troop_set_type', W, L(4)),
        op('str_store_troop_face_keys', 4, L(3), 0),
        op('troop_set_face_keys', DUMMY, 4, 0), op('troop_set_face_keys', DUMMY, 4, 1),
        op('troop_set_face_keys', W, 4, 0), op('troop_set_face_keys', W, 4, 1),
        op('set_show_messages', 0),
        op('troop_clear_inventory', DUMMY),
        *[op('troop_set_inventory_slot', DUMMY, ek, -1) for ek in range(EQUIP_SLOTS)],
        *get_field(L(5), L(2), F_EQUIP_SET, L(6)),
        op('try_begin'), op('eq', L(5), 1),
        op('try_for_range', L(7), 0, EQUIP_SLOTS),
        op('store_add', L(8), L(7), F_EQUIP),
        *get_field(L(10), L(2), L(8), L(6)),
        op('store_mod', L(9), L(10), IMOD_MUL), op('store_div', L(11), L(10), IMOD_MUL),
        op('gt', L(9), 0), op('val_sub', L(9), 1),
        op('troop_set_inventory_slot', DUMMY, L(7), L(9)),
        op('troop_set_inventory_slot_modifier', DUMMY, L(7), L(11)),
        op('try_end'),
        op('else_try'),
        *[op('troop_add_item', DUMMY, item, 0) for item in c['starter']],
        op('troop_equip_items', DUMMY),
        op('try_end'),
        op('set_show_messages', 1),
        op('troop_set_slot', D, UI_EQ_STATE, 1),
        op('set_player_troop', W),
        op('change_screen_equip_other', DUMMY),
    ]

    eq_collect = [      # 장비 화면에서 돌아오면 플레이어를 복구하고 대역의 장비를 병종에 적용한다.
        op('troop_get_slot', L(0), D, UI_EQ_STATE),
        op('try_begin'), op('eq', L(0), 1),
        op('troop_set_slot', D, UI_EQ_STATE, 0),
        op('set_player_troop', c['player']),
        op('call_script', sid['pctf_selected']), op('assign', L(1), reg(0)),
        *profile_base(L(2), L(1)),
        *set_field(L(2), F_EQUIP_SET, 1, L(3)),
        op('try_for_range', L(4), 0, EQUIP_SLOTS),
        op('store_add', L(5), L(4), F_EQUIP),
        op('assign', L(6), -1),
        op('assign', L(7), 0),
        op('try_begin'), (lt, L(4), len(SLOT_NAMES)),
        op('troop_get_inventory_slot', L(6), DUMMY, L(4)),
        op('try_begin'), op('ge', L(6), 0), op('troop_get_inventory_slot_modifier', L(7), DUMMY, L(4)), op('try_end'),
        op('try_end'),
        op('val_add', L(6), 1), op('val_max', L(6), 0),
        op('try_begin'), op('gt', L(6), 0), op('val_mul', L(7), IMOD_MUL), op('val_add', L(6), L(7)), op('try_end'),
        *set_field(L(2), L(5), L(6), L(3)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(1)),
        op('try_end'),
    ]

    # 메뉴에서 dialog_box는 즉시 표시되지 않는다. 마지막 검사 결과를 본문에 표시하고
    # 사용자가 다시 검사를 고른 경우에만 메뉴에서 pctf_validate를 호출한다.
    report = [op('troop_get_slot', reg(4), D, S_ERRORS),
              op('troop_get_slot', reg(0), D, S_VERSION), op('troop_get_slot', L(0), D, S_ENABLED),
              op('try_begin'), op('eq', L(0), 1), op('str_store_string', 1, q['st_on']),
              op('else_try'), op('str_store_string', 1, q['st_off']), op('try_end'),
              op('troop_get_slot', reg(2), D, S_TREES), op('troop_get_slot', reg(3), D, S_POOL),
              op('str_store_string', 116, q['status'])]

    inject = [op('troop_set_slot', D, b0 + F_NODE, 99), op('display_message', q['injected'])]
    toggle = [
        op('troop_get_slot', reg(0), D, S_ENABLED),
        op('store_sub', reg(0), 1, reg(0)),
        op('troop_set_slot', D, S_ENABLED, reg(0)),
        op('display_message', q['toggled'], NOTE_NEWS),
    ]
    loaded = [
        op('troop_get_slot', L(9), D, UI_EQ_STATE),     # 장비 화면 도중의 상태가 남아 있으면 복구한다.
        op('try_begin'), op('eq', L(9), 1),
        op('troop_set_slot', D, UI_EQ_STATE, 0),
        op('set_player_troop', c['player']),
        op('try_end'),
        op('call_script', sid['pctf_eq_cancel']),
        op('troop_get_slot', L(9), D, UI_E_DIRTY),      # 적용하지 않은 편집은 세이브에 남기지 않는다.
        op('try_begin'), op('eq', L(9), 1),
        op('call_script', sid['pctf_e_restore']), op('troop_set_slot', D, UI_E_DIRTY, 0),
        op('try_end'),
        op('troop_set_slot', D, SEARCH_READY, 0),      # 세이브에는 이름이 남지 않으므로 다시 비우게 한다.
        op('troop_set_slot', D, X_DONE, 0),            # 세이브에 남은 표시와 무관하게 이번 로드에서 공용 파일을 다시 적용한다.
        op('call_script', sid['pctf_initialize']),
        op('assign', L(0), reg(0)),
        op('troop_get_slot', L(1), D, S_LOADS), op('val_add', L(1), 1), op('troop_set_slot', D, S_LOADS, L(1)),
        op('try_begin'), op('gt', L(0), 0),
        op('troop_set_slot', D, S_ENABLED, 0),
        op('display_message', q['not_ready']),
        op('else_try'),
        op('troop_get_slot', L(2), D, S_ENABLED), op('eq', L(2), 1),
        op('try_for_range', L(3), 0, POOL),
        op('call_script', sid['pctf_restore_troop'], L(3)),
        op('try_end'),
        op('try_end'),
        op('call_script', sid['pctf_up_names']),
    ]
    def node(dest, p):
        return [op('store_mul', dest, p, G_NODE_STRIDE), op('val_add', dest, G_NODE_BASE)]

    def out_of_range(flag, value, limit):
        return [op('try_begin'), (lt, value, 0), op('assign', flag, 1),
                op('else_try'), op('ge', value, limit), op('assign', flag, 1), op('try_end')]

    g_seed = [      # 기존 1-2-4-8-16 고정 트리를 Graph로 만든다.
        op('try_for_range', L(0), 0, POOL), *node(L(1), L(0)),
        op('try_for_range', L(2), 0, G_NODE_STRIDE),
        op('store_add', L(3), L(1), L(2)), op('troop_set_slot', D, L(3), 0),
        op('try_end'), op('try_end'),
        op('try_for_range', L(0), 0, MAX_TREES), op('store_add', L(1), G_TREE_BASE, L(0)),
        op('troop_set_slot', D, L(1), 0), op('try_end'),
        op('try_for_range', L(0), 0, TREES),
        op('store_add', L(1), G_TREE_BASE, L(0)), op('store_mul', L(2), L(0), NODES), op('val_add', L(2), 1),
        op('troop_set_slot', D, L(1), L(2)),
        op('try_end'),
        op('try_for_range', L(0), 0, WIRED), *node(L(1), L(0)),
        op('store_div', L(2), L(0), NODES), op('store_mod', L(3), L(0), NODES), op('val_add', L(3), 1),
        op('store_add', L(4), L(2), 1), *set_field(L(1), N_OWNER, L(4), L(5)),
        op('try_begin'), op('gt', L(3), 1), *set_field(L(1), N_PARENTS, 1, L(5)), op('try_end'),
        op('try_begin'), (le, L(3), BRANCH_NODES),
        op('store_mul', L(6), L(2), NODES), op('store_mul', L(7), L(3), 2), op('val_add', L(6), L(7)),
        *set_field(L(1), N_CHILD, L(6), L(5)),
        op('store_add', L(8), L(6), 1), *set_field(L(1), N_CHILD + 1, L(8), L(5)),
        op('try_end'),
        op('try_end'),
    ]

    g_reach = [     # (시작, 대상) -> reg0 1/0. 방문 표시는 G_WORK에 남는다.
        param(L(0), 1), param(L(1), 2),
        op('try_for_range', L(2), 0, POOL),
        op('store_add', L(3), G_WORK, L(2)), op('troop_set_slot', D, L(3), 0),
        op('try_end'),
        op('store_add', L(3), G_WORK, L(0)), op('troop_set_slot', D, L(3), 1),
        op('troop_set_slot', D, G_WORK + POOL, L(0)),
        op('assign', L(4), 1),
        op('try_for_range', L(5), 0, POOL),     # 노드는 한 번만 들어가므로 POOL칸이면 충분하다.
        op('gt', L(4), L(5)),
        op('store_add', L(6), G_WORK + POOL, L(5)), op('troop_get_slot', L(7), D, L(6)),
        *node(L(8), L(7)),
        op('try_for_range', L(9), 0, G_MAX_CHILDREN),
        op('store_add', L(10), L(8), N_CHILD), op('val_add', L(10), L(9)),
        op('troop_get_slot', L(11), D, L(10)),
        op('gt', L(11), 0), (le, L(11), POOL), op('val_sub', L(11), 1),
        op('store_add', L(12), G_WORK, L(11)), op('troop_get_slot', L(13), D, L(12)),
        op('eq', L(13), 0),
        op('troop_set_slot', D, L(12), 1),
        op('store_add', L(14), G_WORK + POOL, L(4)), op('troop_set_slot', D, L(14), L(11)),
        op('val_add', L(4), 1),
        op('try_end'),
        op('try_end'),
        op('store_add', L(3), G_WORK, L(1)), op('troop_get_slot', reg(0), D, L(3)),
    ]

    g_check = [     # (트리) -> reg0 손상 수, reg1 Root 없음 1/0, reg2 Root에서 닿지 않는 노드 수
        param(L(0), 1),
        op('assign', L(1), 0), op('assign', L(2), 0), op('assign', L(12), 0),
        op('store_add', L(4), L(0), 1),
        op('store_add', L(5), G_TREE_BASE, L(0)), op('troop_get_slot', L(6), D, L(5)),
        op('try_begin'), op('eq', L(6), 0), op('assign', L(2), 1),
        op('else_try'), op('gt', L(6), POOL), op('val_add', L(1), 1),
        op('else_try'), (lt, L(6), 0), op('val_add', L(1), 1),
        op('else_try'),
        op('store_sub', L(7), L(6), 1), *node(L(8), L(7)),
        *get_field(L(9), L(8), N_OWNER, L(10)), *get_field(L(11), L(8), N_PARENTS, L(10)),
        op('try_begin'), (neq, L(9), L(4)), op('val_add', L(1), 1),
        op('else_try'), op('gt', L(11), 0), op('val_add', L(1), 1),
        op('else_try'), op('call_script', sid['pctf_g_reach'], L(7), L(7)), op('assign', L(12), 1),
        op('try_end'),
        op('try_end'),
        op('assign', L(3), 0),
        op('try_for_range', L(13), 0, POOL), *node(L(14), L(13)),
        *get_field(L(15), L(14), N_OWNER, L(10)),
        op('eq', L(15), L(4)),
        op('try_begin'), op('eq', L(12), 1),
        op('store_add', L(16), G_WORK, L(13)), op('troop_get_slot', L(17), D, L(16)),
        op('eq', L(17), 0), op('val_add', L(3), 1),
        op('try_end'),
        op('try_for_range', L(18), 0, G_MAX_CHILDREN),
        op('store_add', L(19), L(14), N_CHILD), op('val_add', L(19), L(18)),
        op('troop_get_slot', L(20), D, L(19)),
        op('try_begin'), (lt, L(20), 0), op('val_add', L(1), 1),
        op('else_try'), op('gt', L(20), POOL), op('val_add', L(1), 1),
        op('else_try'), op('gt', L(20), 0),
        op('store_sub', L(21), L(20), 1), *node(L(22), L(21)),
        *get_field(L(23), L(22), N_OWNER, L(10)),
        op('try_begin'), (neq, L(23), L(4)), op('val_add', L(1), 1), op('try_end'),
        op('try_end'),
        op('try_end'),
        op('try_end'),
        op('assign', reg(0), L(1)), op('assign', reg(1), L(2)), op('assign', reg(2), L(3)),
    ]

    g_add = [       # (트리, Pool) -> reg0 오류 코드
        param(L(0), 1), param(L(1), 2), op('assign', L(2), 0),
        op('troop_get_slot', L(15), D, S_TREES), *out_of_range(L(2), L(0), L(15)), *out_of_range(L(2), L(1), POOL),
        op('try_begin'), op('eq', L(2), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'), *node(L(3), L(1)), *get_field(L(4), L(3), N_OWNER, L(5)),
        op('try_begin'), op('gt', L(4), 0), op('assign', reg(0), G_E_OWNED),
        op('else_try'), op('store_add', L(6), L(0), 1), *set_field(L(3), N_OWNER, L(6), L(5)),
        *set_field(L(3), N_PARENTS, 0, L(5)), op('assign', reg(0), G_OK),
        op('try_end'),
        op('try_end'),
    ]

    g_remove = [    # (Pool) -> reg0. 노드와 연결만 지우고 병종 프로필은 유지한다.
        param(L(0), 1), op('assign', L(1), 0), *out_of_range(L(1), L(0), POOL),
        op('try_begin'), op('eq', L(1), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'), *node(L(2), L(0)), *get_field(L(3), L(2), N_OWNER, L(4)),
        op('try_begin'), op('eq', L(3), 0), op('assign', reg(0), G_E_TREE),
        op('else_try'),
        op('try_for_range', L(5), 0, G_MAX_CHILDREN),      # 나가는 연결
        op('store_add', L(6), L(2), N_CHILD), op('val_add', L(6), L(5)),
        op('troop_get_slot', L(7), D, L(6)), op('gt', L(7), 0),
        op('troop_set_slot', D, L(6), 0), op('val_sub', L(7), 1), *node(L(8), L(7)),
        *get_field(L(9), L(8), N_PARENTS, L(4)), op('val_sub', L(9), 1), op('val_max', L(9), 0),
        *set_field(L(8), N_PARENTS, L(9), L(4)),
        op('try_end'),
        op('store_add', L(10), L(0), 1),
        op('try_for_range', L(11), 0, POOL), *node(L(12), L(11)),                 # 들어오는 연결
        op('try_for_range', L(13), 0, G_MAX_CHILDREN),
        op('store_add', L(14), L(12), N_CHILD), op('val_add', L(14), L(13)),
        op('troop_get_slot', L(15), D, L(14)), op('eq', L(15), L(10)),
        op('troop_set_slot', D, L(14), 0),
        op('try_end'),
        op('try_end'),
        op('store_sub', L(16), L(3), 1), op('val_add', L(16), G_TREE_BASE),
        op('try_begin'), op('troop_get_slot', L(17), D, L(16)), op('eq', L(17), L(10)),
        op('troop_set_slot', D, L(16), 0), op('try_end'),
        *set_field(L(2), N_OWNER, 0, L(4)), *set_field(L(2), N_PARENTS, 0, L(4)),
        op('assign', reg(0), G_OK),
        op('try_end'),
        op('try_end'),
    ]

    g_connect = [   # (Source, Target) -> reg0 오류 코드
        param(L(0), 1), param(L(1), 2), op('assign', L(20), 0),
        *out_of_range(L(20), L(0), POOL), *out_of_range(L(20), L(1), POOL),
        op('try_begin'), op('eq', L(20), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'),
        *node(L(2), L(0)), *node(L(3), L(1)),
        *get_field(L(4), L(2), N_OWNER, L(16)), *get_field(L(5), L(3), N_OWNER, L(16)),
        op('store_sub', L(6), L(4), 1), op('val_add', L(6), G_TREE_BASE), op('troop_get_slot', L(8), D, L(6)),
        op('store_add', L(14), L(1), 1),
        op('assign', L(9), 0), op('assign', L(10), -1),
        op('try_for_range', L(11), 0, G_MAX_CHILDREN),
        op('store_add', L(12), L(2), N_CHILD), op('val_add', L(12), L(11)),
        op('troop_get_slot', L(13), D, L(12)),
        op('try_begin'), op('eq', L(13), 0),
        op('try_begin'), op('eq', L(10), -1), op('assign', L(10), L(12)), op('try_end'),
        op('else_try'), op('eq', L(13), L(14)), op('assign', L(9), 1),
        op('try_end'),
        op('try_end'),
        op('call_script', sid['pctf_g_reach'], L(1), L(0)), op('assign', L(15), reg(0)),
        op('try_begin'), op('eq', L(4), 0), op('assign', L(21), G_E_TREE),
        op('else_try'), (neq, L(4), L(5)), op('assign', L(21), G_E_TREE),
        op('else_try'), op('eq', L(0), L(1)), op('assign', L(21), G_E_SELF),
        op('else_try'), op('eq', L(9), 1), op('assign', L(21), G_E_DUP),
        op('else_try'), op('eq', L(8), L(14)), op('assign', L(21), G_E_ROOT),
        op('else_try'), op('eq', L(10), -1), op('assign', L(21), G_E_FULL),
        op('else_try'), op('eq', L(15), 1), op('assign', L(21), G_E_CYCLE),
        op('else_try'),
        op('troop_set_slot', D, L(10), L(14)),
        *get_field(L(17), L(3), N_PARENTS, L(16)), op('val_add', L(17), 1), *set_field(L(3), N_PARENTS, L(17), L(16)),
        op('assign', L(21), G_OK),
        op('try_end'),
        op('assign', reg(0), L(21)),
        op('try_end'),
    ]

    g_disconnect = [    # (Source, Target) -> reg0. 두 노드는 유지한다.
        param(L(0), 1), param(L(1), 2), op('assign', L(2), 0),
        *out_of_range(L(2), L(0), POOL), *out_of_range(L(2), L(1), POOL),
        op('try_begin'), op('eq', L(2), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'),
        *node(L(3), L(0)), *node(L(4), L(1)), op('store_add', L(5), L(1), 1), op('assign', L(6), G_E_NO_EDGE),
        op('try_for_range', L(7), 0, G_MAX_CHILDREN),
        op('store_add', L(8), L(3), N_CHILD), op('val_add', L(8), L(7)),
        op('troop_get_slot', L(9), D, L(8)), op('eq', L(9), L(5)),
        op('troop_set_slot', D, L(8), 0), op('assign', L(6), G_OK),
        op('try_end'),
        op('try_begin'), op('eq', L(6), G_OK),
        *get_field(L(10), L(4), N_PARENTS, L(11)), op('val_sub', L(10), 1), op('val_max', L(10), 0),
        *set_field(L(4), N_PARENTS, L(10), L(11)),
        op('try_end'),
        op('assign', reg(0), L(6)),
        op('try_end'),
    ]

    g_set_root = [  # (트리, Pool) -> reg0
        param(L(0), 1), param(L(1), 2), op('assign', L(2), 0),
        op('troop_get_slot', L(15), D, S_TREES), *out_of_range(L(2), L(0), L(15)), *out_of_range(L(2), L(1), POOL),
        op('try_begin'), op('eq', L(2), 1), op('assign', reg(0), G_E_RANGE),
        op('else_try'),
        *node(L(3), L(1)), *get_field(L(4), L(3), N_OWNER, L(5)), *get_field(L(6), L(3), N_PARENTS, L(5)),
        op('store_add', L(7), L(0), 1),
        op('try_begin'), (neq, L(4), L(7)), op('assign', reg(0), G_E_TREE),
        op('else_try'), op('gt', L(6), 0), op('assign', reg(0), G_E_ROOT),
        op('else_try'), op('store_add', L(8), G_TREE_BASE, L(0)), op('store_add', L(9), L(1), 1),
        op('troop_set_slot', D, L(8), L(9)), op('assign', reg(0), G_OK),
        op('try_end'),
        op('try_end'),
    ]
    def copy_graph(to_snapshot):
        src_root, dst_root = (G_TREE_BASE, G_SNAP) if to_snapshot else (G_SNAP, G_TREE_BASE)
        src_node, dst_node = (G_NODE_BASE, G_SNAP + MAX_TREES) if to_snapshot else (G_SNAP + MAX_TREES, G_NODE_BASE)
        return [
            op('try_for_range', L(0), 0, MAX_TREES),
            op('store_add', L(1), src_root, L(0)), op('store_add', L(2), dst_root, L(0)),
            op('troop_get_slot', L(3), D, L(1)), op('troop_set_slot', D, L(2), L(3)),
            op('try_end'),
            op('try_for_range', L(0), 0, POOL * G_NODE_STRIDE),
            op('store_add', L(1), src_node, L(0)), op('store_add', L(2), dst_node, L(0)),
            op('troop_get_slot', L(3), D, L(1)), op('troop_set_slot', D, L(2), L(3)),
            op('try_end'),
        ]

    e_snapshot = copy_graph(True)
    e_restore = copy_graph(False)
    e_open = [      # (트리) 편집 시작: 현재 Graph를 보관하고 Root를 선택한다.
        param(L(0), 1),
        op('troop_get_slot', L(3), D, UI_E_DIRTY),      # 적용 없이 닫힌 편집이 기준값이 되지 않게 되돌린다.
        op('try_begin'), op('eq', L(3), 1), op('call_script', sid['pctf_e_restore']), op('try_end'),
        op('call_script', sid['pctf_e_snapshot']),
        op('troop_set_slot', D, UI_S10_TREE, L(0)),
        op('store_add', L(1), G_TREE_BASE, L(0)), op('troop_get_slot', L(2), D, L(1)),
        op('troop_set_slot', D, UI_E_NODE, L(2)),
        op('troop_set_slot', D, UI_E_MODE, E_NORMAL), op('troop_set_slot', D, UI_E_PAGE, 0),
        op('troop_set_slot', D, UI_E_DIRTY, 0), op('troop_set_slot', D, UI_E_LEAVE, 0),
        op('troop_set_slot', D, UI_E_FILTER, 0),
        op('str_store_string', 7, q['blank']), op('troop_set_name', c.get('search_holder', 0), 7),
        op('call_script', sid['pctf_e_focus']),
    ]
    e_focus = [     # 목록 쪽을 선택 노드가 보이는 쪽으로 맞춘다.
        op('troop_get_slot', L(0), D, UI_S10_TREE), op('troop_get_slot', L(1), D, UI_E_NODE),
        op('store_add', L(2), L(0), 1), op('assign', L(3), 0),
        op('try_begin'), op('gt', L(1), 0),
        op('store_sub', L(4), L(1), 1),
        op('try_for_range', L(5), 0, L(4)),
        *node(L(6), L(5)), op('troop_get_slot', L(7), D, L(6)), op('eq', L(7), L(2)),
        op('val_add', L(3), 1),
        op('try_end'),
        op('store_div', L(8), L(3), E_ROWS), op('troop_set_slot', D, UI_E_PAGE, L(8)),
        op('else_try'), op('troop_set_slot', D, UI_E_PAGE, 0),
        op('try_end'),
        op('troop_get_slot', L(9), D, UI_E_FILTER),     # 필터 중에는 순서가 달라지므로 첫 쪽부터 보인다.
        op('try_begin'), op('gt', L(9), 0), op('troop_set_slot', D, UI_E_PAGE, 0), op('try_end'),
    ]
    e_ancestors = [ # (Pool) 자신과 조상을 G_WORK에 1로 표시한다. 이들을 대상으로 연결하면 순환이 된다.
        param(L(0), 1),
        op('try_for_range', L(1), 0, POOL),
        op('store_add', L(2), G_WORK, L(1)), op('troop_set_slot', D, L(2), 0),
        op('try_end'),
        op('store_add', L(2), G_WORK, L(0)), op('troop_set_slot', D, L(2), 1),
        op('assign', L(3), 1),
        op('try_for_range', L(4), 0, POOL),
        op('eq', L(3), 1), op('assign', L(3), 0),
        op('try_for_range', L(5), 0, POOL),
        op('store_add', L(6), G_WORK, L(5)), op('troop_get_slot', L(7), D, L(6)), op('eq', L(7), 0),
        *node(L(8), L(5)),
        op('try_for_range', L(9), 0, G_MAX_CHILDREN),
        op('store_add', L(10), L(8), N_CHILD), op('val_add', L(10), L(9)),
        op('troop_get_slot', L(11), D, L(10)), op('gt', L(11), 0), (le, L(11), POOL),
        op('val_sub', L(11), 1), op('val_add', L(11), G_WORK),
        op('troop_get_slot', L(12), D, L(11)), op('eq', L(12), 1),
        op('troop_set_slot', D, L(6), 1), op('assign', L(3), 1),
        op('try_end'),
        op('try_end'),
        op('try_end'),
    ]
    party = tagged('party', c['main_party'])
    u_find = [      # (Pool) -> reg0 스택 또는 -1, reg1 인원, reg2 부상, reg3 승급 가능
        param(L(0), 1), op('store_add', L(1), L(0), c['pool']),
        op('assign', reg(0), -1), op('assign', reg(1), 0), op('assign', reg(2), 0), op('assign', reg(3), 0),
        op('party_get_num_companion_stacks', L(2), party),
        op('try_for_range', L(3), 0, L(2)),
        op('party_stack_get_troop_id', L(4), party, L(3)), op('eq', L(4), L(1)),
        op('assign', reg(0), L(3)),
        op('party_stack_get_size', reg(1), party, L(3)),
        op('party_stack_get_num_wounded', reg(2), party, L(3)),
        op('party_stack_get_num_upgradeable', reg(3), party, L(3)),
        op('try_end'),
    ]
    u_cost = [      # (Pool) -> reg0 1명당 비용. game_get_upgrade_cost의 원래 구간과 같다.
        param(L(0), 1), op('store_add', L(1), L(0), c['pool']), op('store_character_level', L(2), L(1)),
        op('assign', reg(0), 200), op('assign', L(9), 0),
    ]
    for limit, cost in ((5, 10), (10, 20), (15, 40), (20, 80), (25, 120), (30, 160)):
        u_cost += [op('try_begin'), (le, L(2), limit), (lt, L(9), 1), op('assign', reg(0), cost), op('assign', L(9), 1), op('try_end')]
    u_cost += [     # 병종별로 정한 승급 비용(0은 위의 기본값)
        op('store_mul', L(5), L(0), UW_STRIDE), op('val_add', L(5), UW_BASE + UW_COST), op('troop_get_slot', L(6), D, L(5)),
        op('try_begin'), op('gt', L(6), 0), op('assign', reg(0), L(6)), op('try_end'),
    ]
    u_max = [       # (Pool) -> reg0 지금 승급할 수 있는 최대 인원
        param(L(0), 1), op('assign', L(1), 0),
        op('call_script', sid['pctf_u_find'], L(0)),
        op('try_begin'), op('ge', reg(0), 0),
        op('store_sub', L(1), reg(1), reg(2)),
        op('try_begin'), op('gt', L(1), reg(3)), op('assign', L(1), reg(3)), op('try_end'),
        op('call_script', sid['pctf_u_cost'], L(0)), op('assign', L(2), reg(0)),
        op('store_troop_gold', L(3), c['player']), op('store_div', L(4), L(3), L(2)),
        op('try_begin'), op('gt', L(1), L(4)), op('assign', L(1), L(4)), op('try_end'),
        op('val_max', L(1), 0),
        op('try_end'),
        op('assign', reg(0), L(1)),
    ]
    u_do = [        # (원본, 대상, 수량) -> reg0 오류 코드. 검사를 모두 통과한 뒤에만 변경한다.
        param(L(0), 1), param(L(1), 2), param(L(2), 3),
        op('call_script', sid['pctf_u_find'], L(0)), op('assign', L(3), reg(0)), op('assign', L(4), reg(3)),
        *node(L(5), L(0)), op('store_add', L(6), L(1), 1), op('assign', L(7), 0),
        op('try_for_range', L(8), 0, G_MAX_CHILDREN),
        op('store_add', L(9), L(5), N_CHILD), op('val_add', L(9), L(8)),
        op('troop_get_slot', L(9), D, L(9)), op('eq', L(9), L(6)), op('assign', L(7), 1),
        op('try_end'),
        op('call_script', sid['pctf_u_max'], L(0)), op('assign', L(10), reg(0)),
        op('try_begin'), (lt, L(3), 0), op('assign', L(11), U_E_STACK),
        op('else_try'), op('eq', L(7), 0), op('assign', L(11), U_E_EDGE),
        op('else_try'), (lt, L(2), 1), op('assign', L(11), U_E_QTY),
        op('else_try'), op('gt', L(2), L(10)),
        op('call_script', sid['pctf_u_find'], L(0)), op('store_sub', L(16), reg(1), reg(2)), op('assign', L(17), reg(3)),
        op('call_script', sid['pctf_u_cost'], L(0)), op('store_mul', L(18), reg(0), L(2)),
        op('store_troop_gold', L(19), c['player']),
        op('try_begin'), op('gt', L(2), L(17)), op('assign', L(11), U_E_UPG),
        op('else_try'), op('gt', L(2), L(16)), op('assign', L(11), U_E_HEALTHY),
        op('else_try'), op('gt', L(18), L(19)), op('assign', L(11), U_E_GOLD),
        op('else_try'), op('assign', L(11), U_E_QTY), op('try_end'),
        op('else_try'),
        op('call_script', sid['pctf_u_cost'], L(0)), op('store_mul', L(12), reg(0), L(2)),
        op('troop_remove_gold', c['player'], L(12)),
        op('store_add', L(13), L(0), c['pool']), op('store_add', L(14), L(1), c['pool']),
        op('party_remove_members', party, L(13), L(2)),
        op('party_add_members', party, L(14), L(2)),
        op('call_script', sid['pctf_u_find'], L(0)),
        op('try_begin'), op('ge', reg(0), 0),
        op('store_sub', L(15), L(4), L(2)), op('val_max', L(15), 0),
        op('party_stack_set_num_upgradeable', party, reg(0), L(15)),
        op('try_end'),
        op('assign', L(11), U_OK),
        op('try_end'),
        op('assign', reg(0), L(11)),
    ]
    s_open = [      # (Pool) 편집 버퍼에 병종의 현재 능력치를 읽는다.
        param(L(0), 1), op('store_add', L(1), L(0), c['pool']),
        op('store_add', L(2), L(0), 1), op('troop_set_slot', D, UI_S_TROOP, L(2)),
        op('troop_set_slot', D, UI_S_DIRTY, 0), op('troop_set_slot', D, UI_S_MODE, 0),
    ]
    for g, (kind, idx, _, _, _, _) in enumerate(STAT_ALL):
        if kind == 2:
            s_open.append(op('store_skill_level', L(3), idx, L(1)))
        else:
            s_open.append(op({0: 'store_attribute_level', 1: 'store_proficiency_level'}[kind], L(3), L(1), idx))
        s_open.append(op('troop_set_slot', D, S_BUF + g, L(3)))
    s_apply = [     # 버퍼를 병종에 쓴다. 대상이 없으면 아무것도 하지 않는다.
        op('troop_get_slot', L(0), D, UI_S_TROOP), op('try_begin'), op('gt', L(0), 0),
        op('val_sub', L(0), 1), op('store_add', L(1), L(0), c['pool']),
    ]
    for g, (kind, idx, _, _, _, _) in enumerate(STAT_ALL):
        setter = {0: 'troop_set_attribute', 1: 'troop_set_proficiency', 2: 'troop_set_skill'}[kind]
        s_apply += [op('troop_get_slot', L(2), D, S_BUF + g), op(setter, L(1), idx, L(2))]
    s_apply += [op('troop_set_slot', D, UI_S_DIRTY, 0), op('try_end')]
    r_cost = [      # (트리) -> reg0 1명당 비용. 0은 기본값
        param(L(0), 1), op('store_mul', L(1), L(0), R_STRIDE), op('val_add', L(1), R_BASE + 1),
        op('troop_get_slot', reg(0), D, L(1)),
        op('try_begin'), op('eq', reg(0), 0), op('troop_get_slot', reg(0), D, SET_COST),
        op('try_begin'), op('eq', reg(0), 0), op('assign', reg(0), R_DEFAULT_COST), op('try_end'),
        op('try_end'),
        op('try_begin'), (lt, reg(0), 0), op('assign', reg(0), 0), op('try_end'),
    ]
    r_do = [        # (트리, 수량) -> reg0 오류 코드. 모든 검사를 통과한 뒤에만 골드와 병력을 바꾼다.
        param(L(0), 1), param(L(1), 2),
        op('store_mul', L(2), L(0), R_STRIDE), op('val_add', L(2), R_BASE), op('troop_get_slot', L(3), D, L(2)),
        op('store_add', L(4), G_TREE_BASE, L(0)), op('troop_get_slot', L(5), D, L(4)),
        op('call_script', sid['pctf_r_cost'], L(0)), op('store_mul', L(6), reg(0), L(1)),
        op('party_get_free_companions_capacity', L(7), party),
        op('store_troop_gold', L(8), c['player']),
        op('try_begin'), (neq, L(3), 1), op('assign', L(9), R_E_OFF),
        op('else_try'), op('eq', L(5), 0), op('assign', L(9), R_E_ROOT),
        op('else_try'), (lt, L(1), 1), op('assign', L(9), R_E_QTY),
        op('else_try'), op('gt', L(1), L(7)), op('assign', L(9), R_E_QTY),
        op('else_try'), op('gt', L(6), L(8)), op('assign', L(9), R_E_GOLD),
        op('else_try'),
        op('troop_remove_gold', c['player'], L(6)),
        op('store_sub', L(10), L(5), 1), op('val_add', L(10), c['pool']),
        op('party_add_members', party, L(10), L(1)),
        op('assign', L(9), R_OK),
        op('try_end'),
        op('assign', reg(0), L(9)),
    ]
    tree_names = c.get('tree_names', 0)
    eq_begin = [    # (Pool) 장비 편집 시작 시 현재 장비를 보관한다.
        param(L(0), 1), *profile_base(L(1), L(0)),
        op('troop_set_slot', D, EQ_SNAP, 1), op('store_add', L(2), L(0), 1), op('troop_set_slot', D, EQ_SNAP + 1, L(2)),
        *get_field(L(3), L(1), F_EQUIP_SET, L(4)), op('troop_set_slot', D, EQ_SNAP + 2, L(3)),
        op('try_for_range', L(5), 0, EQUIP_SLOTS),
        op('store_add', L(6), L(5), F_EQUIP), *get_field(L(7), L(1), L(6), L(4)),
        op('store_add', L(8), L(5), EQ_SNAP + 3), op('troop_set_slot', D, L(8), L(7)),
        op('try_end'),
    ]
    eq_end = [op('troop_set_slot', D, EQ_SNAP, 0)]
    eq_cancel = [   # 보관한 장비로 되돌린다. 보관본이 없으면 아무것도 하지 않는다(호출한 쪽으로 실패를 전파하지 않는다).
        op('troop_get_slot', L(0), D, EQ_SNAP), op('try_begin'), op('eq', L(0), 1),
        op('troop_get_slot', L(1), D, EQ_SNAP + 1), op('gt', L(1), 0), op('val_sub', L(1), 1),
        *profile_base(L(2), L(1)),
        op('troop_get_slot', L(3), D, EQ_SNAP + 2), *set_field(L(2), F_EQUIP_SET, L(3), L(4)),
        op('try_for_range', L(5), 0, EQUIP_SLOTS),
        op('store_add', L(6), L(5), EQ_SNAP + 3), op('troop_get_slot', L(7), D, L(6)),
        op('store_add', L(8), L(5), F_EQUIP), *set_field(L(2), L(8), L(7), L(4)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(1)),
        op('troop_set_slot', D, EQ_SNAP, 0),
        op('try_end'),
    ]

    def owned_by(p, owner, tmp):
        return [*node(tmp, p), op('troop_get_slot', tmp, D, tmp), op('eq', tmp, owner)]

    t_clear = [     # (트리) 모든 노드를 트리에서 빼고 모집을 끈다. 프로필은 유지한다.
        param(L(0), 1), op('store_add', L(1), L(0), 1),
        op('try_for_range', L(2), 0, POOL), *owned_by(L(2), L(1), L(3)),
        op('call_script', sid['pctf_g_remove'], L(2)),
        op('try_end'),
        op('store_add', L(4), G_TREE_BASE, L(0)), op('troop_set_slot', D, L(4), 0),
        op('store_mul', L(5), L(0), R_STRIDE), op('val_add', L(5), R_BASE), op('troop_set_slot', D, L(5), 0),
    ]
    t_clone = [     # (원본 트리, 대상 트리) -> reg0. 구조, 프로필(이름·유형·장비), 능력치를 복사한다.
        param(L(0), 1), param(L(1), 2), op('store_add', L(2), L(0), 1), op('store_add', L(3), L(1), 1),
        op('assign', L(4), 0), op('assign', L(5), 0), op('assign', L(6), 0),
        op('try_for_range', L(7), 0, POOL), *node(L(8), L(7)), op('troop_get_slot', L(8), D, L(8)),
        op('try_begin'), op('eq', L(8), L(2)), op('val_add', L(4), 1),
        op('else_try'), op('eq', L(8), L(3)), op('val_add', L(5), 1),
        op('else_try'), op('eq', L(8), 0), op('val_add', L(6), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), op('eq', L(0), L(1)), op('assign', L(20), T_E_SAME),
        op('else_try'), op('gt', L(5), 0), op('assign', L(20), T_E_NOT_EMPTY),
        op('else_try'), op('gt', L(4), L(6)), op('assign', L(20), T_E_POOL),
        op('else_try'),
        op('try_for_range', L(7), 0, POOL), op('store_add', L(8), CLONE_MAP, L(7)), op('troop_set_slot', D, L(8), 0), op('try_end'),
        op('assign', L(9), 0),
        op('try_for_range', L(7), 0, POOL), *owned_by(L(7), L(2), L(8)),
        op('assign', L(10), -1),
        op('try_for_range', L(11), L(9), POOL), op('eq', L(10), -1),
        *node(L(12), L(11)), op('troop_get_slot', L(12), D, L(12)), op('eq', L(12), 0),
        op('assign', L(10), L(11)),
        op('try_end'),
        op('call_script', sid['pctf_g_add'], L(1), L(10)),
        op('call_script', sid['pctf_clone'], L(7), L(10)),      # 능력치까지 복사한다
    ]
    t_clone += [
        op('store_add', L(16), CLONE_MAP, L(7)), op('store_add', L(17), L(10), 1), op('troop_set_slot', D, L(16), L(17)),
        op('store_add', L(9), L(10), 1),
        op('try_end'),
        op('try_for_range', L(7), 0, POOL), *owned_by(L(7), L(2), L(8)),
        op('store_add', L(16), CLONE_MAP, L(7)), op('troop_get_slot', L(17), D, L(16)), op('val_sub', L(17), 1),
        *node(L(12), L(7)),
        op('try_for_range', L(11), 0, G_MAX_CHILDREN),
        op('store_add', L(18), L(12), N_CHILD), op('val_add', L(18), L(11)), op('troop_get_slot', L(18), D, L(18)),
        op('gt', L(18), 0), op('val_sub', L(18), 1),
        op('store_add', L(19), CLONE_MAP, L(18)), op('troop_get_slot', L(19), D, L(19)), op('val_sub', L(19), 1),
        op('call_script', sid['pctf_g_connect'], L(17), L(19)),
        op('try_end'),
        op('try_end'),
        op('store_add', L(16), G_TREE_BASE, L(0)), op('troop_get_slot', L(17), D, L(16)),
        op('try_begin'), op('gt', L(17), 0), op('val_sub', L(17), 1),
        op('store_add', L(16), CLONE_MAP, L(17)), op('troop_get_slot', L(18), D, L(16)), op('val_sub', L(18), 1),
        op('call_script', sid['pctf_g_set_root'], L(1), L(18)),
        op('try_end'),
        op('assign', L(20), T_OK),
        op('try_end'),
        op('assign', reg(0), L(20)),
    ]
    preset_names, preset_titles = c.get('preset_names', 0), c.get('preset_titles', 0)

    def ps_base(dest, k):
        return [op('store_mul', dest, k, PS_STRIDE), op('val_add', dest, PS_BASE)]

    p_save = [      # (트리, 슬롯) -> reg0. 구조, 이름, 유형, 장비, 능력치를 슬롯에 저장한다.
        param(L(0), 1), param(L(1), 2), op('store_add', L(2), L(0), 1),
        op('assign', L(3), 0),
        op('try_for_range', L(4), 0, POOL), *owned_by(L(4), L(2), L(5)), op('val_add', L(3), 1), op('try_end'),
        op('try_begin'), op('eq', L(3), 0), op('assign', L(30), P_E_EMPTY_TREE),
        op('else_try'), op('gt', L(3), PRESET_NODES), op('assign', L(30), P_E_TOO_MANY),
        op('else_try'),
        *ps_base(L(6), L(1)),
        op('try_for_range', L(4), 0, POOL), op('store_add', L(5), CLONE_MAP, L(4)), op('troop_set_slot', D, L(5), 0), op('try_end'),
        op('assign', L(7), 0),
        op('try_for_range', L(4), 0, POOL), *owned_by(L(4), L(2), L(5)),
        op('val_add', L(7), 1), op('store_add', L(5), CLONE_MAP, L(4)), op('troop_set_slot', D, L(5), L(7)),
        op('try_end'),
        op('assign', L(7), 0),
        op('try_for_range', L(4), 0, POOL), *owned_by(L(4), L(2), L(5)),
        op('store_mul', L(8), L(7), PN_STRIDE), op('val_add', L(8), L(6)), op('val_add', L(8), PS_META),
        *node(L(9), L(4)),
        op('try_for_range', L(10), 0, G_MAX_CHILDREN),
        op('store_add', L(11), L(9), N_CHILD), op('val_add', L(11), L(10)), op('troop_get_slot', L(11), D, L(11)),
        op('try_begin'), op('gt', L(11), 0), op('val_sub', L(11), 1), op('val_add', L(11), CLONE_MAP),
        op('troop_get_slot', L(11), D, L(11)), op('try_end'),
        op('store_add', L(12), L(8), PN_CHILD), op('val_add', L(12), L(10)), op('troop_set_slot', D, L(12), L(11)),
        op('try_end'),
        *profile_base(L(13), L(4)),
        *get_field(L(14), L(13), F_TYPE, L(15)), op('store_add', L(12), L(8), PN_TYPE), op('troop_set_slot', D, L(12), L(14)),
        *get_field(L(14), L(13), F_EQUIP_SET, L(15)), op('store_add', L(12), L(8), PN_EQSET), op('troop_set_slot', D, L(12), L(14)),
        op('try_for_range', L(10), 0, EQUIP_SLOTS),
        op('store_add', L(16), L(10), F_EQUIP), *get_field(L(14), L(13), L(16), L(15)),
        op('store_add', L(12), L(8), PN_EQUIP), op('val_add', L(12), L(10)), op('troop_set_slot', D, L(12), L(14)),
        op('try_end'),
        op('store_add', L(17), L(4), c['pool']),
    ]
    for g, (kind, idx, _, _, _, _) in enumerate(STAT_ROWS):
        if kind == 2:
            p_save.append(op('store_skill_level', L(14), idx, L(17)))
        else:
            p_save.append(op({0: 'store_attribute_level', 1: 'store_proficiency_level'}[kind], L(14), L(17), idx))
        p_save += [op('store_add', L(12), L(8), PN_STATS + g), op('troop_set_slot', D, L(12), L(14))]
    for kind, idx, *_ in STAT_EXTRA:      # 덧붙인 숙련: 프리셋 슬롯 x 노드 수 + 노드
        p_save += [op('store_proficiency_level', L(14), L(17), idx), op('store_mul', L(12), L(1), PRESET_NODES), op('val_add', L(12), L(7)),
                   op('val_add', L(12), PSF_BASE), op('troop_set_slot', D, L(12), L(14))]
    p_save += [
        op('str_store_troop_name', 1, L(17)),
        op('store_mul', L(18), L(1), PRESET_NODES), op('val_add', L(18), L(7)), op('val_add', L(18), preset_names),
        op('troop_set_name', L(18), 1),
        op('val_add', L(7), 1),
        op('try_end'),
        op('troop_set_slot', D, L(6), 1), op('store_add', L(12), L(6), 1), op('troop_set_slot', D, L(12), L(3)),
        op('store_add', L(19), G_TREE_BASE, L(0)), op('troop_get_slot', L(19), D, L(19)),
        op('try_begin'), op('gt', L(19), 0), op('val_sub', L(19), 1), op('val_add', L(19), CLONE_MAP),
        op('troop_get_slot', L(19), D, L(19)), op('try_end'),
        op('store_add', L(12), L(6), 2), op('troop_set_slot', D, L(12), L(19)),
        op('store_add', L(20), tree_names, L(0)), op('str_store_troop_name', 1, L(20)),
        op('store_add', L(20), preset_titles, L(1)), op('troop_set_name', L(20), 1),
        op('assign', L(30), P_OK),
        op('try_end'),
        op('assign', reg(0), L(30)),
    ]
    p_load = [      # (슬롯, 트리) -> reg0. 빈 트리에 프리셋을 새 노드로 만든다.
        param(L(0), 1), param(L(1), 2), op('store_add', L(2), L(1), 1),
        *ps_base(L(6), L(0)), op('troop_get_slot', L(3), D, L(6)),
        op('store_add', L(4), L(6), 1), op('troop_get_slot', L(4), D, L(4)),
        op('assign', L(5), 0), op('assign', L(7), 0),
        op('try_for_range', L(8), 0, POOL), *node(L(9), L(8)), op('troop_get_slot', L(9), D, L(9)),
        op('try_begin'), op('eq', L(9), L(2)), op('val_add', L(5), 1),
        op('else_try'), op('eq', L(9), 0), op('val_add', L(7), 1),
        op('try_end'),
        op('try_end'),
        op('try_begin'), (neq, L(3), 1), op('assign', L(30), P_E_EMPTY_SLOT),
        op('else_try'), op('gt', L(5), 0), op('assign', L(30), P_E_NOT_EMPTY),
        op('else_try'), op('gt', L(4), L(7)), op('assign', L(30), P_E_POOL),
        op('else_try'),
        op('assign', L(10), 0),
        op('try_for_range', L(11), 0, L(4)),
        op('assign', L(12), -1),
        op('try_for_range', L(13), L(10), POOL), op('eq', L(12), -1),
        *node(L(14), L(13)), op('troop_get_slot', L(14), D, L(14)), op('eq', L(14), 0), op('assign', L(12), L(13)),
        op('try_end'),
        op('call_script', sid['pctf_g_add'], L(1), L(12)),
        op('store_add', L(15), CLONE_MAP, L(11)), op('store_add', L(16), L(12), 1), op('troop_set_slot', D, L(15), L(16)),
        op('store_add', L(10), L(12), 1),
        op('store_mul', L(17), L(11), PN_STRIDE), op('val_add', L(17), L(6)), op('val_add', L(17), PS_META),
        *profile_base(L(18), L(12)),
        op('store_add', L(19), L(17), PN_TYPE), op('troop_get_slot', L(19), D, L(19)), *set_field(L(18), F_TYPE, L(19), L(20)),
        op('store_add', L(19), L(17), PN_EQSET), op('troop_get_slot', L(19), D, L(19)), *set_field(L(18), F_EQUIP_SET, L(19), L(20)),
        op('try_for_range', L(21), 0, EQUIP_SLOTS),
        op('store_add', L(19), L(17), PN_EQUIP), op('val_add', L(19), L(21)), op('troop_get_slot', L(19), D, L(19)),
        op('store_add', L(22), L(21), F_EQUIP), *set_field(L(18), L(22), L(19), L(20)),
        op('try_end'),
        op('call_script', sid['pctf_apply_equipment'], L(12)),
        op('call_script', sid['pctf_cls_apply'], L(12)),      # 불러온 유형의 병과로(안 하면 그 Pool 자리의 옛 병과가 '직접 고른 병과'로 기록된다)
        op('store_add', L(23), L(12), c['pool']),
    ]
    for g, (kind, idx, _, _, _, _) in enumerate(STAT_ROWS):
        setter = {0: 'troop_set_attribute', 1: 'troop_set_proficiency', 2: 'troop_set_skill'}[kind]
        p_load += [op('store_add', L(19), L(17), PN_STATS + g), op('troop_get_slot', L(19), D, L(19)), op(setter, L(23), idx, L(19))]
    for kind, idx, *_ in STAT_EXTRA:
        p_load += [op('store_mul', L(19), L(0), PRESET_NODES), op('val_add', L(19), L(11)), op('val_add', L(19), PSF_BASE),
                   op('troop_get_slot', L(19), D, L(19)), op('troop_set_proficiency', L(23), idx, L(19))]
    p_load += [
        op('store_mul', L(24), L(0), PRESET_NODES), op('val_add', L(24), L(11)), op('val_add', L(24), preset_names),
        op('str_store_troop_name', 1, L(24)),
        op('call_script', sid['pctf_set_name'], L(12)),
        op('try_end'),
        op('try_for_range', L(11), 0, L(4)),
        op('store_add', L(15), CLONE_MAP, L(11)), op('troop_get_slot', L(16), D, L(15)), op('val_sub', L(16), 1),
        op('store_mul', L(17), L(11), PN_STRIDE), op('val_add', L(17), L(6)), op('val_add', L(17), PS_META),
        op('try_for_range', L(21), 0, G_MAX_CHILDREN),
        op('store_add', L(19), L(17), PN_CHILD), op('val_add', L(19), L(21)), op('troop_get_slot', L(19), D, L(19)),
        op('gt', L(19), 0), op('val_sub', L(19), 1), op('val_add', L(19), CLONE_MAP), op('troop_get_slot', L(19), D, L(19)),
        op('val_sub', L(19), 1),
        op('call_script', sid['pctf_g_connect'], L(16), L(19)),
        op('try_end'),
        op('try_end'),
        op('store_add', L(19), L(6), 2), op('troop_get_slot', L(19), D, L(19)),
        op('try_begin'), op('gt', L(19), 0), op('val_sub', L(19), 1), op('val_add', L(19), CLONE_MAP),
        op('troop_get_slot', L(19), D, L(19)), op('val_sub', L(19), 1),
        op('call_script', sid['pctf_g_set_root'], L(1), L(19)),
        op('try_end'),
        op('assign', L(30), P_OK),
        op('try_end'),
        op('assign', reg(0), L(30)),
    ]
    p_delete = [param(L(0), 1), *ps_base(L(1), L(0)), op('troop_set_slot', D, L(1), 0)]
    t_count = [     # (+1 또는 -1) -> reg0 0 성공, 1 범위 밖, 2 마지막 트리가 비어 있지 않음. reg1 새 트리 수
        param(L(0), 1), op('troop_get_slot', L(1), D, S_TREES), op('store_add', L(2), L(1), L(0)),
        op('assign', reg(1), L(1)),
        op('try_begin'), (lt, L(2), MIN_TREES), op('assign', reg(0), 1),
        op('else_try'), op('gt', L(2), MAX_TREES), op('assign', reg(0), 1),
        op('else_try'), (lt, L(0), 0),
        op('assign', L(3), 0),
        op('try_for_range', L(4), 0, POOL), *owned_by(L(4), L(1), L(5)), op('val_add', L(3), 1), op('try_end'),
        op('try_begin'), op('gt', L(3), 0), op('assign', reg(0), 2),
        op('else_try'),
        op('troop_set_slot', D, S_TREES, L(2)), op('assign', reg(1), L(2)), op('assign', reg(0), 0),
        op('store_sub', L(6), L(1), 1),
        op('store_mul', L(7), L(6), R_STRIDE), op('val_add', L(7), R_BASE), op('troop_set_slot', D, L(7), 0),
        op('val_add', L(7), 1), op('troop_set_slot', D, L(7), 0),      # 트리별 모집 비용
        op('store_add', L(8), G_TREE_BASE, L(6)), op('troop_set_slot', D, L(8), 0),
        op('store_add', reg(1), L(6), 1), op('str_store_string', 7, q['ws_tree']),     # 트리 이름을 기본값으로
        op('store_add', L(8), c.get('tree_names', 0), L(6)), op('troop_set_name', L(8), 7), op('troop_set_plural_name', L(8), 7),
        op('assign', reg(1), L(2)),
        op('troop_get_slot', L(9), D, WS_FTREE),
        op('try_begin'), op('gt', L(9), L(2)), op('troop_set_slot', D, WS_FTREE, 0), op('try_end'),
        *[x for slot in ('UI_S10_TREE', 'UI_R_TREE', 'UI_P_TREE') for x in (
            op('troop_get_slot', L(9), D, {'UI_S10_TREE': UI_S10_TREE, 'UI_R_TREE': UI_R_TREE, 'UI_P_TREE': UI_P_TREE}[slot]),
            op('try_begin'), op('ge', L(9), L(2)),
            op('troop_set_slot', D, {'UI_S10_TREE': UI_S10_TREE, 'UI_R_TREE': UI_R_TREE, 'UI_P_TREE': UI_P_TREE}[slot], 0),
            op('try_end'))],
        op('troop_get_slot', L(9), D, ACTIVE_TREE),
        op('try_begin'), op('gt', L(9), L(2)), op('troop_set_slot', D, ACTIVE_TREE, 0), op('try_end'),
        op('troop_set_slot', D, UI_T_PAGE, 0),
        op('try_end'),
        op('else_try'),
        op('troop_set_slot', D, S_TREES, L(2)), op('assign', reg(1), L(2)), op('assign', reg(0), 0),
        op('try_end'),
    ]
    reset.append(op('call_script', sid['pctf_g_seed']))
    reset += [op('try_for_range', L(0), UW_BASE, CLS_BASE + POOL), op('troop_set_slot', D, L(0), 0), op('try_end')]
    reset.append(op('troop_set_slot', D, UI_E_DIRTY, 0))
    reset += [op('troop_set_slot', D, R_BASE + k, 0) for k in range(MAX_TREES * R_STRIDE)]
    reset += [op('troop_set_slot', D, ACTIVE_TREE, 0), op('troop_set_slot', D, UI_T_PAGE, 0)]
    # 유형·직접 고른 병과가 0이 됐으니 Pool 전부의 병과를 다시 정한다(위의 pctf_reset_troop은 이름·장비를 편집한 병종에만 돈다).
    reset += [op('try_for_range', L(0), 0, POOL), op('call_script', sid['pctf_cls_apply'], L(0)), op('try_end')]
    x_export, x_import, x_files = build_shared(o, c)
    q_scripts = build_equip_scripts(o, c, ench_auto)
    q_scripts.update(build_link_scripts(o, c))
    return dict(q_scripts, **dict(zip(SCRIPTS, (reset, validate, restore, initialize, sample, report, inject, toggle, loaded,
                              default_name, set_name, apply_equipment, reset_troop, clone, selected,
                              slot_accepts, item_allowed, place_item, default_equipment, eq_fill, eq_open, eq_collect,
                              g_seed, g_reach, g_check, g_add, g_remove, g_connect, g_disconnect, g_set_root,
                              e_snapshot, e_restore, e_open, e_focus, e_ancestors, u_find, u_cost, u_max, u_do,
                              s_open, s_apply, r_cost, r_do, eq_begin, eq_end, eq_cancel, t_clear, t_clone,
                              p_save, p_load, p_delete, t_count, x_export, x_import))), **x_files)


def build_shared(o, c):
    """공용 파일 내보내기·불러오기. reg0: 1 성공, 0 실패(파일 없음·버전 불일치·데이터 오류).

    정수 키 i<슬롯>(0은 쓰지 않고 불러올 때 0으로 채운다), 능력치 a<Pool*행수+행>, 이름 n<Pool>(보관 영웅),
    t<트리>(트리 이름), pt<슬롯>(프리셋 제목), pn<슬롯*노드수+노드>(프리셋 노드 이름).
    """
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    neq = NEG | o['eq']
    rows = len(STAT_ROWS)

    op = ops_of(o)

    def key(label, value):
        return [op('assign', reg(1), value), op('str_store_string', X_KEY, q[label])]

    names = (('xk_n', c['holders'], POOL), ('xk_t', c.get('tree_names', 0), MAX_TREES),
             ('xk_pt', c.get('preset_titles', 0), PRESETS), ('xk_pn', c.get('preset_names', 0), PRESETS * PRESET_NODES))

    X_FN, X_NEW = 22, 23        # 파일 이름, 새 표시 이름 문자열 레지스터

    def index_open(dest):
        return [op('dict_create', dest), op('dict_load_file_json', dest, q['xk_index'])]

    export = [
        op('store_script_param', L(8), 1),
        op('call_script', sid['pctf_x_fname'], L(8)),
        op('assign', L(9), 0),
        op('try_begin'),
        op('troop_get_slot', L(1), D, S_MAGIC), op('eq', L(1), MAGIC),
        op('troop_get_slot', L(1), D, S_VERSION), op('eq', L(1), VERSION),
        op('call_script', sid['pctf_validate']), op('eq', reg(0), 0),
        op('troop_get_slot', L(1), D, UI_E_DIRTY), op('eq', L(1), 0),     # 적용하지 않은 트리 편집은 내보내지 않는다.
        op('dict_create', L(0)),
        op('dict_set_int', L(0), q['xk_magic'], MAGIC), op('dict_set_int', L(0), q['xk_version'], VERSION),
        op('dict_set_int', L(0), q['xk_pool'], POOL),
    ]
    for lo, hi in SHARED_RANGES:
        export += [op('try_for_range', L(1), lo, hi), op('troop_get_slot', L(2), D, L(1)), (neq, L(2), 0),
                   *key('xk_i', L(1)), op('dict_set_int', L(0), X_KEY, L(2)), op('try_end')]
    export += [op('try_for_range', L(1), 0, POOL), op('store_add', L(3), L(1), c['pool']),
               op('store_mul', L(4), L(1), rows)]
    for g, (kind, idx, *_) in enumerate(STAT_ROWS):
        if kind == 2:
            export.append(op('store_skill_level', L(2), idx, L(3)))
        else:
            export.append(op({0: 'store_attribute_level', 1: 'store_proficiency_level'}[kind], L(2), L(3), idx))
        export += [op('store_add', L(5), L(4), g), *key('xk_a', L(5)), op('dict_set_int', L(0), X_KEY, L(2))]
    for kind, idx, *_ in STAT_EXTRA:      # 덧붙인 숙련은 키 f<Pool>(옛 파일의 a 키 번호를 바꾸지 않는다)
        export += [op('store_proficiency_level', L(2), L(3), idx), *key('xk_f', L(1)), op('dict_set_int', L(0), X_KEY, L(2))]
    export.append(op('try_end'))
    for label, first, count in names:
        export += [op('try_for_range', L(1), 0, count), op('store_add', L(3), L(1), first),
                   op('str_store_troop_name', X_VAL, L(3)), *key(label, L(1)),
                   op('dict_set_str', L(0), X_KEY, X_VAL), op('try_end')]
    export += [op('dict_save_json', L(0), X_FN), op('dict_free', L(0)), op('assign', L(9), 1),
               op('call_script', sid['pctf_x_reg'], L(8), 0),     # 목록에 없으면 기본 이름으로 올린다
               op('try_end'), op('assign', reg(0), L(9))]

    imp = [
        op('store_script_param', L(8), 1),
        op('call_script', sid['pctf_x_fname'], L(8)),
        op('assign', L(9), 0),
        op('dict_create', L(0)),
        op('dict_load_file_json', L(0), X_FN),
        op('try_begin'),
        op('dict_get_int', L(1), L(0), q['xk_magic'], 0), op('eq', L(1), MAGIC),
        op('dict_get_int', L(1), L(0), q['xk_version'], 0), op('eq', L(1), VERSION),
        op('dict_get_int', L(1), L(0), q['xk_pool'], 0), op('eq', L(1), POOL),
    ]
    for lo, hi in SHARED_RANGES:
        imp += [op('try_for_range', L(1), lo, hi), *key('xk_i', L(1)),
                op('dict_get_int', L(2), L(0), X_KEY, 0), op('troop_set_slot', D, L(1), L(2)), op('try_end')]
    imp += [op('try_for_range', L(1), 0, POOL), op('store_add', L(3), L(1), c['pool']),
            op('store_mul', L(4), L(1), rows)]
    for g, (kind, idx, *_) in enumerate(STAT_ROWS):
        setter = {0: 'troop_set_attribute', 1: 'troop_set_proficiency', 2: 'troop_set_skill'}[kind]
        imp += [op('store_add', L(5), L(4), g), *key('xk_a', L(5)),
                op('try_begin'), op('dict_has_key', L(0), X_KEY),
                op('dict_get_int', L(2), L(0), X_KEY, 0), op(setter, L(3), idx, L(2)), op('try_end')]
    for kind, idx, *_ in STAT_EXTRA:      # 키가 없는 옛 파일이면 지금 값을 둔다
        imp += [*key('xk_f', L(1)), op('try_begin'), op('dict_has_key', L(0), X_KEY),
                op('dict_get_int', L(2), L(0), X_KEY, 0), op('troop_set_proficiency', L(3), idx, L(2)), op('try_end')]
    imp.append(op('try_end'))
    for label, first, count in names:
        imp += [op('try_for_range', L(1), 0, count), *key(label, L(1)),
                op('dict_has_key', L(0), X_KEY), op('dict_get_str', X_VAL, L(0), X_KEY),
                op('store_add', L(3), L(1), first),
                op('troop_set_name', L(3), X_VAL), op('troop_set_plural_name', L(3), X_VAL), op('try_end')]
    imp += [    # 병종 이름·장비를 프로필대로 다시 쓴다(편집하지 않은 병종은 기본 이름).
        op('try_for_range', L(1), 0, POOL),
        op('store_mul', L(2), L(1), PROFILE_STRIDE), op('val_add', L(2), PROFILE_BASE + F_EDITED),
        op('troop_get_slot', L(2), D, L(2)), op('store_add', L(3), L(1), c['pool']),
        op('try_begin'), op('eq', L(2), 1),
        op('store_add', L(4), L(1), c['holders']), op('str_store_troop_name', 1, L(4)),
        op('else_try'),
        op('call_script', sid['pctf_default_name'], L(1)),
        op('try_end'),
        op('troop_set_name', L(3), 1), op('troop_set_plural_name', L(3), 1),
        op('call_script', sid['pctf_apply_equipment'], L(1)),
        op('call_script', sid['pctf_cls_apply'], L(1)),
        op('call_script', sid['pctf_lv_apply'], L(1)),     # 목표 레벨도 바로(2026-11-27: 전에는 다음 로드 때만 올라감)
        op('try_end'),
        *[op('troop_set_slot', D, k, 0) for k in (UI_TREE, UI_NODE, UI_CLONE, T_FILTER, UI_T_PAGE, UI_E_DIRTY,
                                                  UI_S10_TREE, UI_R_TREE, UI_P_TREE, UI_E_NODE, UI_S_TROOP, UI_U_TROOP,
                                                  *range(WS_POOL, WS_DIALOG + 1))],
        op('call_script', sid['pctf_validate']),
        op('assign', L(9), 1),
        op('try_end'),
        op('dict_free', L(0)),
        op('assign', reg(0), L(9)),
    ]

    # 파일 자리 -> 파일 이름(s22). 자리 0은 예전 단일 파일(pctfshared)을 그대로 쓴다.
    fname = [op('store_script_param', L(0), 1),
             op('try_begin'), op('eq', L(0), 0), op('str_store_string', X_FN, q['xk_file']),
             op('else_try'), op('assign', reg(1), L(0)), op('str_store_string', X_FN, q['xk_filen']), op('try_end')]
    # 자리의 표시 이름(s3). reg0: 1 목록에 있음, 0 없음.
    name = [op('store_script_param', L(0), 1), op('assign', L(9), 0), *index_open(L(1)),
            *key('xk_f', L(0)),
            op('try_begin'), op('dict_has_key', L(1), X_KEY), op('dict_get_str', 3, L(1), X_KEY), op('assign', L(9), 1),
            op('else_try'), op('str_store_string', 3, q['blank']), op('try_end'),
            op('dict_free', L(1)), op('assign', reg(0), L(9))]
    # 목록에 자리를 올린다. 둘째 인자 1이면 s23의 이름으로 바꾸고, 0이면 없을 때만 기본 이름을 붙인다.
    register = [op('store_script_param', L(0), 1), op('store_script_param', L(2), 2), *index_open(L(1)),
                *key('xk_f', L(0)),
                op('try_begin'), op('eq', L(2), 1), op('dict_set_str', L(1), X_KEY, X_NEW),
                op('dict_save_json', L(1), q['xk_index']),
                op('else_try'), (NEG | o['dict_has_key'], L(1), X_KEY),
                op('try_begin'), op('eq', L(0), 0), op('str_store_string', X_VAL, q['x_dname0']),
                op('else_try'), op('store_add', reg(2), L(0), 1), op('str_store_string', X_VAL, q['x_dname']), op('try_end'),
                *key('xk_f', L(0)), op('dict_set_str', L(1), X_KEY, X_VAL), op('dict_save_json', L(1), q['xk_index']),
                op('try_end'),
                op('dict_free', L(1))]
    # 새 이름으로 저장. 이름은 x_name_buf에서 읽는다. 같은 이름이 있으면 쓰지 않고 -4와 그 자리(reg1)를 돌려준다.
    # reg0: 자리(0 이상), -1 자리 없음, -2 이름 없음, -3 데이터 오류로 저장 안 함, -4 같은 이름이 있음.
    new = [op('call_script', sid['pctf_x_legacy']),            # 설정을 연 뒤에 생긴 파일까지 목록에 올려 그 자리를 빈 자리로 보지 않는다
           op('str_store_troop_name', X_NEW, c.get('x_name_buf', 0)),
           op('assign', L(5), -2),
           op('assign', L(4), -1),                             # 같은 이름 자리(reg1로 돌려준다)
           op('try_begin'), (NEG | o['str_is_empty'], X_NEW),
           *index_open(L(1)),
           op('assign', L(2), -1), op('assign', L(3), -1),     # 같은 이름 자리, 첫 빈 자리
           op('try_for_range', L(0), 0, X_FILES), *key('xk_f', L(0)),
           op('try_begin'), op('dict_has_key', L(1), X_KEY),
           op('dict_get_str', X_VAL, L(1), X_KEY),
           op('try_begin'), (NEG | o['ge'], L(2), 0), op('str_equals', X_VAL, X_NEW), op('assign', L(2), L(0)), op('try_end'),
           op('else_try'), (NEG | o['ge'], L(3), 0), op('assign', L(3), L(0)),
           op('try_end'),
           op('try_end'),
           op('dict_free', L(1)),
           op('assign', L(4), L(2)),
           op('try_begin'), op('ge', L(4), 0), op('assign', L(5), -4),
           op('else_try'), op('assign', L(2), L(3)),
           op('assign', L(5), -1),
           op('ge', L(2), 0),
           op('call_script', sid['pctf_x_export'], L(2)), op('assign', L(5), -3),
           op('eq', reg(0), 1),
           op('call_script', sid['pctf_x_reg'], L(2), 1), op('assign', L(5), L(2)),
           op('try_end'),
           op('try_end'),
           op('assign', reg(1), L(4)),                         # 반복 안의 key()가 reg1을 쓰므로 끝에서 정한다
           op('assign', reg(0), L(5))]
    # 파일과 목록 항목을 지운다. 이 세이브의 동기화 대상이면 동기화를 끈다. reg0: 1 동기화를 껐음.
    delete = [op('store_script_param', L(0), 1), op('call_script', sid['pctf_x_fname'], L(0)),
              op('dict_delete_file_json', X_FN),
              *index_open(L(1)), *key('xk_f', L(0)), op('dict_erase', L(1), X_KEY),
              op('dict_save_json', L(1), q['xk_index']), op('dict_free', L(1)),
              op('assign', L(9), 0),
              op('try_begin'), op('troop_get_slot', L(2), D, X_OFF), op('eq', L(2), 0),
              op('troop_get_slot', L(2), D, X_FILE), op('eq', L(2), L(0)),
              op('troop_set_slot', D, X_OFF, 1), op('assign', L(9), 1), op('try_end'),
              op('assign', reg(0), L(9))]
    # 목록에 없는 공용 파일(예전 단일 파일 포함)을 기본 이름으로 올린다. pctf_x_reg가 목록 파일을 다시 쓰므로 목록은 자리마다 새로 연다.
    legacy = [op('try_for_range', L(0), 0, X_FILES),
              *index_open(L(1)), *key('xk_f', L(0)),
              op('try_begin'), (NEG | o['dict_has_key'], L(1), X_KEY),
              op('call_script', sid['pctf_x_fname'], L(0)),
              op('dict_create', L(2)), op('dict_load_file_json', L(2), X_FN),
              op('dict_get_int', L(3), L(2), q['xk_magic'], 0), op('dict_free', L(2)),
              op('eq', L(3), MAGIC),
              op('call_script', sid['pctf_x_reg'], L(0), 0),
              op('try_end'),
              op('dict_free', L(1)),
              op('try_end')]
    files = dict(pctf_x_fname=fname, pctf_x_name=name, pctf_x_reg=register, pctf_x_new=new,
                 pctf_x_delete=delete, pctf_x_legacy=legacy)
    return export, imp, files


def build_link_scripts(o, c):
    """파티 화면 승급 연결.
    pctf_up_target(Pool, 경로 0/1) -> reg0: 그 경로가 가리킬 Pool 번호(경로 1은 둘째 자식, 없으면 첫째), 자식이 없으면 -1
    pctf_up_names: 연결 병종 이름을 대상 병종 이름으로(대상이 없으면 안내 문구). 창이 열릴 때·로드 때 부른다.
    pctf_up_convert(파티): 파티의 연결 병종 스택을 실제 대상 Pool 병종으로 바꾼다(대상이 사라졌으면 원래 병종으로).
    """
    D, q, sid = c['data'], c['q'], c['sid']
    L = local
    lt = NEG | o['ge']
    first = c.get('up_first', 0)
    neq = NEG | o['eq']

    op = ops_of(o)

    target = [
        op('store_script_param', L(0), 1), op('store_script_param', L(1), 2),
        op('store_mul', L(2), L(0), G_NODE_STRIDE), op('val_add', L(2), G_NODE_BASE + N_CHILD),
        op('assign', reg(0), -1), op('assign', L(3), 0),
        op('try_for_range', L(4), 0, G_MAX_CHILDREN),
        op('store_add', L(5), L(2), L(4)), op('troop_get_slot', L(5), D, L(5)), op('gt', L(5), 0), op('val_sub', L(5), 1),
        op('try_begin'), op('eq', L(3), 0), op('assign', reg(0), L(5)),
        op('else_try'), op('eq', L(3), 1), op('eq', L(1), 1), op('assign', reg(0), L(5)),
        op('try_end'),
        op('val_add', L(3), 1),
        op('try_end'),
    ]
    names = [
        op('try_for_range', L(0), 0, POOL),
        op('try_for_range', L(1), 0, 2),
        op('call_script', sid['pctf_up_target'], L(0), L(1)),
        op('store_mul', L(2), L(0), 2), op('val_add', L(2), L(1)), op('val_add', L(2), first),
        op('try_begin'), op('ge', reg(0), 0), op('store_add', L(3), reg(0), c['pool']),
        op('str_store_troop_name', 1, L(3)), op('str_store_troop_name_plural', 2, L(3)),
        op('else_try'), op('str_store_string', 1, q['up_none']), op('str_store_string', 2, q['up_none']),
        op('try_end'),
        op('troop_set_name', L(2), 1), op('troop_set_plural_name', L(2), 2),
        op('try_end'),
        op('try_end'),
    ]
    convert = [     # 뒤 스택부터 본다(바꾸는 동안 스택 번호가 당겨져도 안전).
        op('store_script_param', L(0), 1),
        op('party_get_num_companion_stacks', L(1), L(0)),
        op('try_for_range', L(10), 0, L(1)),
        op('store_sub', L(2), L(1), L(10)), op('val_sub', L(2), 1),
        op('party_stack_get_troop_id', L(3), L(0), L(2)),
        op('ge', L(3), first), (lt, L(3), first + 2 * POOL),
        op('store_sub', L(4), L(3), first), op('store_div', L(5), L(4), 2), op('store_mod', L(6), L(4), 2),
        op('party_stack_get_size', L(7), L(0), L(2)),
        op('call_script', sid['pctf_up_target'], L(5), L(6)), op('assign', L(8), reg(0)),
        op('try_begin'), (lt, L(8), 0), op('assign', L(8), L(5)), op('try_end'),
        op('party_remove_members', L(0), L(3), L(7)),
        op('store_add', L(9), L(8), c['pool']), op('party_add_members', L(0), L(9), L(7)),
        op('try_end'),
    ]
    def lv_step(step, lv):
        # 레벨 lv에서 한 번에 넣을 경험치(XP_STEP: 엔진 표로 정해 다음 레벨 간격보다 작고, 엔진 상한 30000을 넘지 않는다)
        out = [op('store_mul', step, lv, 100)]
        for lvl, amount in sorted(XP_STEP.items()):
            out += [op('try_begin'), op('eq', lv, lvl), op('assign', step, amount), op('try_end')]
        return out

    def lv_loop(troop, target, i, lv, step, prev):
        # troop에 경험치를 넣어 레벨을 target까지 올린다(넘지 않음). 엔진에 레벨을 정하는 연산이 없다. 레벨이 바뀔 때마다
        # 그 레벨의 XP_STEP만큼씩, 최대 LV_LOOP_MAX번 넣는다. 엔진이 한 번에 30000까지만 넣어(XP_ADD_MAX) 경험치 0에서 레벨 62는
        # 2만 1천여 번이 든다. 옛 한도 2만 번으로는 목표 62가 59(늘 레벨 x 100) 또는 61(단계를 키운 판)에서 멈췄다(2026-12-08 실측).
        return [op('store_character_level', prev, troop)] + lv_step(step, prev) + [
            op('set_show_messages', 0),
            op('try_for_range', i, 0, LV_LOOP_MAX),
            op('store_character_level', lv, troop),
            op('try_begin'), op('ge', lv, target), op('break_loop'), op('try_end'),
            op('try_begin'), op('gt', lv, prev), op('assign', prev, lv),
        ] + lv_step(step, lv) + [
            op('try_end'),
            op('add_xp_to_troop', step, troop),
            op('try_end'),
            op('set_show_messages', 1),
        ]

    lv_apply = [    # (Pool) 목표 레벨까지 경험치를 넣는다(lv_loop).
        op('store_script_param', L(0), 1), op('store_add', L(1), L(0), c['pool']),
        op('store_add', L(2), L(0), LV_BASE), op('troop_get_slot', L(3), D, L(2)),
        op('val_min', L(3), LV_MAX),        # 옛 세이브·공용 파일의 63 이상: 목표 칸은 그대로 두고 적용만 자른다(고쳐 쓰면 동기화가 공용 파일까지 바꾼다)
        op('try_begin'), op('gt', L(3), 0),
    ] + lv_loop(L(1), L(3), L(4), L(5), L(6), L(7)) + [
        op('try_end'),
    ]
    # (파티) 승급 대상이 없는 Pool 병종 스택의 승급 가능 수를 0으로(WSE2). 승급 가능 수는 경험치를 얻을 때 쌓이는 값이라
    # game_get_upgrade_xp를 바꿔도 이미 쌓인 수가 남아 파티 화면에 승급 버튼이 그려진다(2026-11-26 실측).
    hide = [
        op('store_script_param', L(0), 1),
        op('party_get_num_companion_stacks', L(1), L(0)),
        op('try_for_range', L(2), 0, L(1)),
        op('party_stack_get_troop_id', L(3), L(0), L(2)),
        op('ge', L(3), c['pool']), (lt, L(3), c['pool'] + POOL),
        op('store_sub', L(4), L(3), c['pool']),
        op('call_script', sid['pctf_up_target'], L(4), 0),
        (lt, reg(0), 0),
        op('party_stack_set_num_upgradeable', L(0), L(2), 0),
        op('try_end'),
    ]
    # 승급 대상 없는 Pool 병종을 파티 화면에서 승급 버튼 없이 보이게 한다(2026-11-26 사용자 지시).
    # 엔진에 병종의 승급 대상을 바꾸는 연산이 없어, 승급 대상이 비어 있는 쌍둥이 병종(trp_pctf_leaf_###)에 이름·장비·
    # 능력치·병과·레벨을 복사하고 내 부대 보기 창이 열릴 때 스택을 잠시 바꾼다. 지도 프레임마다 원래 병종으로 되돌린다.
    # 스택 위치(party_switch_stacks로 제자리), 부상병, 스택 경험치를 그대로 옮긴다.
    leaf = c.get('leaf_first', 0)
    one = leaf + POOL
    sync = [        # (Pool, 쌍둥이 병종) Pool 병종 -> 쌍둥이
        op('store_script_param', L(0), 1), op('store_add', L(1), L(0), c['pool']), op('store_script_param', L(2), 2),
        op('str_store_troop_name', 1, L(1)), op('str_store_troop_name_plural', 2, L(1)),
        op('troop_set_name', L(2), 1), op('troop_set_plural_name', L(2), 2),
        op('troop_get_class', L(3), L(1)), op('troop_set_class', L(2), L(3)),
        op('try_for_range', L(4), 0, 4), op('store_attribute_level', L(5), L(1), L(4)), op('troop_set_attribute', L(2), L(4), L(5)), op('try_end'),
        op('try_for_range', L(4), 0, 7), op('store_proficiency_level', L(5), L(1), L(4)), op('troop_set_proficiency', L(2), L(4), L(5)), op('try_end'),
        op('try_for_range', L(4), 0, c.get('skills', LEAF_SKILLS)), op('store_skill_level', L(5), L(4), L(1)),
        op('troop_set_skill', L(2), L(4), L(5)), op('try_end'),
        op('troop_get_inventory_capacity', L(6), L(1)),
        op('try_for_range', L(4), 0, L(6)),
        op('troop_get_inventory_slot', L(5), L(1), L(4)), op('troop_set_inventory_slot', L(2), L(4), L(5)),
        op('try_begin'), op('ge', L(5), 0), op('troop_get_inventory_slot_modifier', L(7), L(1), L(4)),
        op('troop_set_inventory_slot_modifier', L(2), L(4), L(7)), op('try_end'),
        op('try_end'),
        op('store_character_level', L(8), L(1)),
        op('val_min', L(8), LV_MAX),        # 원래 병종이 62를 넘었어도(1979) 쌍둥이는 62까지
    ] + lv_loop(L(2), L(8), L(4), L(9), L(10), L(11))

    def swap(to_twin):
        # (파티) 켜기: 자식 0개 Pool 스택 -> leaf, 1개 -> one. 끄기: 두 쌍둥이 구간 -> Pool.
        # 뒤 스택부터 본다: 바꾼 스택은 제자리로 옮기고, 같은 병종 스택에 합쳐지면(스택 수 감소) 뒤쪽만 당겨지므로 안전하다.
        body = [
            op('store_script_param', L(0), 1),
            op('party_get_num_companion_stacks', L(1), L(0)),
            op('try_for_range_backwards', L(2), 0, L(1)),
            op('party_stack_get_troop_id', L(3), L(0), L(2)),
        ]
        if to_twin:
            body += [op('ge', L(3), c['pool']), (lt, L(3), c['pool'] + POOL), op('store_sub', L(4), L(3), c['pool']),
                     op('call_script', sid['pctf_up_target'], L(4), 0), op('assign', L(12), reg(0)), op('assign', L(13), -1),
                     op('try_begin'), (lt, L(12), 0), op('assign', L(13), leaf),
                     op('else_try'), op('call_script', sid['pctf_up_target'], L(4), 1), op('eq', reg(0), L(12)),
                     op('assign', L(13), one),
                     op('try_end'),
                     op('ge', L(13), 0), op('store_add', L(8), L(4), L(13)),
                     op('call_script', sid['pctf_leaf_sync'], L(4), L(8))]
        else:
            body += [op('ge', L(3), leaf), (lt, L(3), leaf + 2 * POOL), op('store_sub', L(4), L(3), leaf),
                     op('val_mod', L(4), POOL), op('store_add', L(8), L(4), c['pool']),
                     # 파티 화면에서 쌍둥이의 병과를 바꿨으면 원래 병종에 옮기고 직접 고른 병과로 기억한다.
                     op('troop_get_class', L(16), L(3)), op('troop_get_class', L(17), L(8)),
                     op('try_begin'), (neq, L(16), L(17)), op('troop_set_class', L(8), L(16)),
                     op('store_add', L(17), L(4), CLS_BASE), op('store_add', L(18), L(16), 1),
                     op('troop_set_slot', D, L(17), L(18)), op('try_end')]
        body += [
            op('party_stack_get_size', L(5), L(0), L(2)), op('party_stack_get_num_wounded', L(6), L(0), L(2)),
            op('party_stack_get_experience', L(7), L(0), L(2)), op('party_stack_get_num_upgradeable', L(14), L(0), L(2)),
            op('party_get_num_companion_stacks', L(15), L(0)),
            op('party_remove_members', L(0), L(3), L(5)), op('party_add_members', L(0), L(8), L(5)),
            op('try_begin'), op('gt', L(6), 0), op('party_wound_members', L(0), L(8), L(6)), op('try_end'),
            op('party_get_num_companion_stacks', L(9), L(0)),
            op('try_begin'), op('eq', L(9), L(15)),         # 새 스택(맨 뒤)이면 제자리로, 경험치·승급 가능 수 복원
            op('val_sub', L(9), 1),
            op('try_for_range_backwards', L(10), L(2), L(9)), op('store_add', L(11), L(10), 1),
            op('party_switch_stacks', L(0), L(10), L(11)), op('try_end'),
            op('try_begin'), op('gt', L(7), 0), op('set_show_messages', 0),
            op('party_add_xp_to_stack', L(0), L(2), L(7)), op('set_show_messages', 1), op('try_end'),
            # 엔진이 경험치를 더하며 다시 센 승급 가능 수 대신 원래 값을 그대로 둔다(2026-11-26 실측: 다시 세면 0이 됨)
            op('party_stack_set_num_upgradeable', L(0), L(2), L(14)),
            op('else_try'),         # 같은 병종 스택에 합쳐졌으면 그 스택에 더한다. 승급 가능 수는 경험치를 더하기 전에 읽고 크기를 넘기지 않는다
            op('assign', L(30), -1),
            op('try_for_range', L(31), 0, L(9)),
            op('party_stack_get_troop_id', L(32), L(0), L(31)), op('eq', L(32), L(8)),
            op('assign', L(30), L(31)), op('break_loop'),
            op('try_end'),
            op('ge', L(30), 0),
            op('party_stack_get_num_upgradeable', L(32), L(0), L(30)),
            op('try_begin'), op('gt', L(7), 0), op('set_show_messages', 0),
            op('party_add_xp_to_stack', L(0), L(30), L(7)), op('set_show_messages', 1), op('try_end'),
            op('val_add', L(32), L(14)),
            op('party_stack_get_size', L(31), L(0), L(30)), op('val_min', L(32), L(31)),
            op('party_stack_set_num_upgradeable', L(0), L(30), L(32)),
            op('try_end'),
            op('try_end'),
        ]
        return body

    def cls_expected(p, out, t1, t2):
        """Pool 번호 p의 병과 -> out: 직접 고른 병과(CLS 칸 - 1), 없으면 PCTF 유형에 따른 병과"""
        body = [op('store_add', t1, p, CLS_BASE), op('troop_get_slot', out, D, t1),
                op('try_begin'), op('gt', out, 0), (NEG | o['gt'], out, CLS_MAX), op('val_sub', out, 1),
                op('else_try'),
                op('store_mul', t1, p, PROFILE_STRIDE), op('val_add', t1, PROFILE_BASE + F_TYPE),
                op('troop_get_slot', t2, D, t1), op('assign', out, 0)]
        for t, k in enumerate(TYPE_CLASS):
            if k:
                body += [op('try_begin'), op('eq', t2, t), op('assign', out, k), op('try_end')]
        return body + [op('try_end')]

    cls_apply = [   # (Pool) 병과를 정한다.
        op('store_script_param', L(0), 1), op('store_add', L(1), L(0), c['pool']),
        *cls_expected(L(0), L(3), L(4), L(5)), op('troop_set_class', L(1), L(3)),
    ]
    # 내 부대 보기 창을 닫은 뒤 한 번: 파티 화면에서 Pool 병종(쌍둥이 아닌 것)의 병과를 바꿨으면 직접 고른 병과로 기억한다.
    cls_record = [
        op('try_begin'), op('troop_get_slot', L(20), D, LEAF_VIEW), op('ge', L(20), LEAF_ON_VIEW),
        op('try_for_range', L(21), 0, POOL), op('store_add', L(22), L(21), c['pool']),
        *cls_expected(L(21), L(23), L(24), L(25)), op('troop_get_class', L(26), L(22)),
        (neq, L(26), L(23)), op('store_add', L(24), L(21), CLS_BASE), op('store_add', L(25), L(26), 1),
        op('troop_set_slot', D, L(24), L(25)),
        op('try_end'),
        op('try_end'),
    ]

    # 교환 창(LEAF_VIEW 2)이 열렸던 뒤 한 번: 쌍둥이 스택은 상대 부대(주둔군·군대·순찰대 임시 파티)로 넘어갈 수 있고
    # 창 닫힘 콜백이 없어 상대를 알 수 없으므로, 모든 부대를 훑어 연결 병종과 쌍둥이를 원래 병종으로 되돌린다.
    # 표시를 먼저 0으로 바꿔 안쪽 호출이 다시 훑지 않게 한다(병과 기록 cls_record는 위에서 이미 했다).
    sweep = [
        op('try_begin'), op('troop_get_slot', L(27), D, LEAF_VIEW), op('eq', L(27), LEAF_ON_EXCHANGE),
        op('troop_set_slot', D, LEAF_VIEW, 0),
        op('try_for_parties', L(28)), (neq, L(28), L(0)),
        op('call_script', sid['pctf_up_convert'], L(28)), op('call_script', sid['pctf_leaf_off'], L(28)),
        op('try_end'),
        op('try_end'),
    ]

    return {'pctf_up_target': target, 'pctf_up_names': names, 'pctf_up_convert': convert, 'pctf_lv_apply': lv_apply,
            'pctf_up_hide': hide, 'pctf_leaf_sync': sync,
            'pctf_leaf_on': swap(True), 'pctf_leaf_off': swap(False) + cls_record + sweep, 'pctf_cls_apply': cls_apply}


def build_equip_scripts(o, c, ench_auto):
    """한 화면 장비 편집기 스크립트.
    pctf_q_match(아이템, 검색 여부) -> reg0: 선택한 착용 칸(무기 칸은 무기 분류)에 맞고 목록 제외가 아니며 검색어(s9)를 포함
    pctf_q_count -> reg0: 후보 수(X_TOTAL에도), 쪽 범위 보정
    pctf_q_pick(아이템) -> reg0: 강화 등급(UI_EQ_IMOD)에 따른 접두사(지원 안 하면 0)
    pctf_q_real(Pool): 기본 장비 상태(F_EQUIP_SET 0)면 지금 입은 장비를 장비 값으로 옮겨 편집할 수 있게 한다."""
    D, sid = c['data'], c['sid']
    L = local
    lt = NEG | o['ge']

    op = ops_of(o)

    match = [op('store_script_param', L(0), 1), op('store_script_param', L(5), 2), op('assign', reg(0), 0),
             op('try_begin'),
             op('item_get_type', L(2), L(0)), op('troop_get_slot', L(1), D, X_SLOT), op('assign', L(3), 0),
             op('try_begin'), (lt, L(1), 4), op('troop_get_slot', L(4), D, X_WGRP)]
    for g in range(WEAPON_GROUPS):
        for t in EQ_GROUPS[g][1]:
            match += [op('try_begin'), op('eq', L(4), g), op('eq', L(2), t), op('assign', L(3), 1), op('try_end')]
    match += [op('else_try')]
    for ek, t in ARMOR_SLOT_TYPE.items():
        match += [op('try_begin'), op('eq', L(1), ek), op('eq', L(2), t), op('assign', L(3), 1), op('try_end')]
    match += [op('try_end'), op('eq', L(3), 1),
              op('call_script', c['sid']['pctf_item_allowed'], L(0), L(2)), op('assign', L(6), reg(0)), op('assign', reg(0), 0),
              op('eq', L(6), 1),
              op('try_begin'), op('eq', L(5), 1), op('str_store_item_name', 8, L(0)), (NEG | o['str_contains'], 8, 9, 1),
              op('assign', L(3), 0), op('try_end'),
              op('eq', L(3), 1), op('assign', reg(0), 1),
              op('try_end')]
    load_query = [op('assign', L(9), 0), op('try_begin'), op('troop_slot_eq', D, X_HASQ, 1), (NEG | o['str_is_empty'], QX),
                  op('str_store_string', 9, QX), op('assign', L(9), 1), op('try_end')]
    count = load_query + [
        op('assign', L(0), 0),
        op('try_for_range', L(2), 1, c['item_count']),
        op('call_script', sid['pctf_q_match'], L(2), L(9)),
        op('try_begin'), op('eq', reg(0), 1), op('val_add', L(0), 1), op('try_end'),
        op('try_end'),
        op('troop_set_slot', D, X_TOTAL, L(0)),
        op('store_add', L(1), L(0), X_PER - 1), op('val_div', L(1), X_PER), op('val_sub', L(1), 1), op('val_max', L(1), 0),
        op('troop_get_slot', L(3), D, X_PAGE), op('val_min', L(3), L(1)), op('val_max', L(3), 0), op('troop_set_slot', D, X_PAGE, L(3)),
        op('assign', reg(0), L(0))]
    pick = [op('store_script_param', L(7), 1), op('troop_get_slot', L(10), D, UI_EQ_IMOD), op('assign', L(11), 0),
            op('try_begin'), op('eq', L(10), -1), *ench_auto,
            op('else_try'), op('gt', L(10), 0), op('item_has_modifier', L(7), L(10)), op('assign', L(11), L(10)),
            op('try_end'), op('assign', reg(0), L(11))]
    real = [op('store_script_param', L(0), 1),
            op('store_mul', L(1), L(0), PROFILE_STRIDE), op('val_add', L(1), PROFILE_BASE),
            op('store_add', L(3), L(1), F_EQUIP_SET), op('troop_get_slot', L(2), D, L(3)),
            op('try_begin'), op('eq', L(2), 0),
            op('store_add', L(4), L(0), c['pool']),
            op('try_for_range', L(5), 0, len(SLOT_NAMES)),
            op('troop_get_inventory_slot', L(6), L(4), L(5)), op('assign', L(7), 0),
            op('try_begin'), op('ge', L(6), 0), op('troop_get_inventory_slot_modifier', L(8), L(4), L(5)),
            op('store_add', L(7), L(6), 1), op('val_mul', L(8), IMOD_MUL), op('val_add', L(7), L(8)), op('try_end'),
            op('store_add', L(9), L(5), F_EQUIP), op('val_add', L(9), L(1)), op('troop_set_slot', D, L(9), L(7)),
            op('try_end'),
            op('store_add', L(3), L(1), F_EQUIP_SET), op('troop_set_slot', D, L(3), 1),
            op('try_end')]
    return {'pctf_q_match': match, 'pctf_q_count': count, 'pctf_q_pick': pick, 'pctf_q_real': real}
