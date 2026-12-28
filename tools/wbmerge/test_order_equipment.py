"""격리 모듈에서 아이템 초기화 → 소유자·문장 조회 → 합성표의 실제 연산을 검사한다."""
from collections import Counter
from pathlib import Path
from struct import unpack_from
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brf
import brfmesh
from omcs_vm import extra as omcs_extra
from port_items import OPC, item_records, parse_item_trigger
from test_oso import ORDERS, VM
from wbfmt import IDX_MASK, TAG_SHIFT, parse_block, read_lines

LOOKUP = 'agent_troop_get_banner_mesh'
EQUIP = 'shield_item_set_banner'
SHARED = 'setup_heraldry'
KEYS = ('dragon lion immortal windriders valkyrie griffon falcon raven radiant clarion dawn '
        'ebony shadow silvermist eventide phoenix shadowwolves scorpion_assassin kraken').split()
FIRST = 960
# 선정 시안의 천 색을 독립 보관한다. 생성기 상수·정렬 오류가 기대값에 전파되지 않게 한다.
COLORS = [int('ff' + rgb, 16) for rgb in (
    '082b53 e5d2b8 440513 dbb168 083521 431c0f d39b24 7e92a5 13151a 393d14 '
    'efdcc1 80786a 1e0921 0c2b2c 151119 4f0102 111a25 2e1614 012f2e').split()]
DIRECT = {'tab_heraldic_armor_' + x for x in 'abcd'} | {
    'tab_early_transitional_heraldic', 'tab_plate_harness_heraldic', 'tab_platemail_harness_heraldic'}
INDIRECT = {'tab_heraldic_' + x for x in (
    'cuir_bouilli_a', 'brigandine_b', 'brig_plate_black', 'mail_long_surcoat', 'corrazina')}


def tables(folder):
    rows = read_lines(folder / 'tableau_materials.txt')
    out = {}
    for row in rows[1:]:
        if not row.strip():
            continue
        t = row.split()
        ops, end = parse_block(t, 9)
        assert end == len(t), t[0]
        out[t[0]] = t[:9], ops
    assert len(out) == int(rows[0])
    return out


def targets(folder, names):
    """번호를 미리 고정하지 않고 아이템 초기화 블록에서 표와 연결을 추출한다."""
    items = item_records(folder)
    assert len(items) == len(names['itm']) == 4316
    links, kinds = {}, Counter()
    for i, rec in enumerate(items):
        head = rec['head'].split()
        for line in rec['trig']:
            time, ops = parse_item_trigger(line)
            for op, a in ops:
                if op != OPC['call_script'] or a[0] != (13 << TAG_SHIFT) + 416:
                    continue
                assert i not in links and float(time) == -50 and a[1] >> TAG_SHIFT == 24
                tab = names['tab'][a[1] & IDX_MASK]
                kind = int(head[4 + 2 * int(head[3])]) & 255
                assert kind == (13 if tab in DIRECT | INDIRECT else 7), (head[0], tab)
                kinds[kind, head[0].startswith('itm_tx_')] += 1
                links[i] = tab, ops
    assert kinds == {(7, False): 24, (7, True): 24, (13, False): 12, (13, True): 5}, kinds
    used = {tab for tab, _ in links.values()}
    assert len(used) == 28 and DIRECT | INDIRECT <= used
    return links


class Slots(dict):
    """일반 색상 배열에 장비 ID로 접근한 뒤 색을 덮어쓰는 회귀도 검출한다."""
    def __init__(self, array):
        super().__init__()
        self.array, self.reads = array, []

    def get(self, key, default=0):
        if key[0] == self.array:
            self.reads.append(key[1])
        return super().get(key, default)


class EquipmentVM(VM):
    def __init__(self, folder):
        super().__init__(folder)
        self.tables = tables(folder)
        assert list(self.tables) == self.N['tab']
        assert self.N['script'][415:417] == [LOOKUP, EQUIP]
        assert self.N['script'][730] == SHARED
        self.pl = self.N['fac'].index('fac_player_faction')
        self.start = self.N['fac'].index('fac_dragon_knights')
        assert self.N['fac'][self.start:self.start+19] == ['fac_'+k+'_knights' for k in KEYS]
        assert self.trp['trp_player'] == self.N['p'].index('p_main_party') == 0
        self.knights = [self.trp[k] for k, *_ in ORDERS]
        assert [self.fac_of[k] for k in self.knights] == list(range(self.start, self.start+19))
        self.tslots = Slots(self.trp['trp_banner_background_color_array'])
        self.tslots[0, 13] = self.N['spr'].index('spr_banner_a') + 3
        self.tslots[0, 986] = 139
        self.members[0] = {0: 1}
        self.parties[0] = dict(pt=self.N['pt'].index('pt_none'), slots={}, banner=139)
        self.ordinary = self.meshn.index('arms_a01')
        self.s('g_quick_battle_team_0_banner', self.ordinary + 8)
        self.s('g_quick_battle_team_1_banner', self.ordinary + 9)
        self.fslots[self.pl, 15] = self.ordinary + 10

    def run(self, name, *args):
        super().run(name, *args)
        if name == LOOKUP:
            self.original.append((args, self.regs[0]))

    def extra_cond(self, n, a, v):
        if n == 'game_in_multiplayer_mode':
            return self.multi
        if n == 'main_party_has_troop':
            return v(0) in self.members[0]
        if n == 'player_is_active':
            return False
        if n.startswith('agent_is_'):
            assert v(0) == self.agent and self.agent >= 0
            return self.agent_state[n]
        return None

    def extra(self, n, a, v, loc):
        if n == 'cur_item_set_tableau_material':
            self.applied.append((v(0), v(1)))
        elif n == 'store_cur_mission_template_no':
            self.put(a[0], self.mission, loc)
        elif n.startswith('agent_get_'):
            assert v(1) == self.agent and self.agent >= 0
            value = {'agent_get_troop_id': self.wearer, 'agent_get_party_id': self.party,
                     'agent_get_team': 0, 'agent_get_group': -1, 'agent_get_player_id': -1,
                     'agent_get_rider': -1}[n]
            self.put(a[0], value, loc)
        elif n == 'team_get_faction':
            self.put(a[0], self.pl, loc)
        elif n == 'init_position':
            for axis in 'xyz':
                self.posreg[v(0), axis] = 0
        elif n == 'position_set_z':
            self.posreg[v(0), 'z'] = v(1)
        elif n.startswith('cur_tableau_'):
            xyz = ()
            if n.startswith('cur_tableau_add_mesh'):
                xyz = tuple(self.posreg[v(1), axis] for axis in 'xyz')
            self.layers.append((n, tuple(v(i) for i in range(len(a))), xyz, self.fpm))
        else:
            return omcs_extra(self, n, a, v, loc)
        return True

    def wear(self, link, *, wearer='trp_looter', agent=28, party=0, ally=True,
             active=True, human=True, alive=True, multi=False, quick=False,
             personal=False, mission='mst_lead_charge'):
        tab, trigger = link
        self.mission = self.N['mst'].index(mission)
        self.multi, self.party, self.agent = multi, party, agent
        self.agent_state = dict(agent_is_active=active, agent_is_human=human,
                                agent_is_alive=alive, agent_is_ally=ally)
        self.wearer = self.trp[wearer] if wearer is not None else -1
        if self.wearer > 0:
            self.tslots[self.wearer, 13] = self.tslots[0, 13] + 1 if personal else 0
        self.s('g_is_quick_battle', int(quick))
        self.original, self.applied = [], []
        self.calls.clear()
        self.regs[0] = -999
        before = self.tslots.copy(), self.vars.copy(), self.fslots.copy()
        self.ops(trigger, agent, self.wearer)
        assert self.calls == [EQUIP, LOOKUP], self.calls
        assert self.original == [((agent, self.wearer), self.regs[0])], self.original
        assert before == (self.tslots, self.vars, self.fslots), '장비 판정이 저장 값을 바꿈'
        assert len(self.applied) == 1 and self.applied[0][0] == self.N['tab'].index(tab)
        return self.regs[0], self.applied[0][1]

    def render(self, tab, mesh, color, *, order=False):
        index = mesh - self.ordinary
        self.tslots[self.tslots.array, index] = 0xBADBAD if order else color
        self.tslots.reads.clear()
        self.layers = []
        self.calls.clear()
        ops = self.tables[tab][1]
        before = self.tslots.copy(), self.vars.copy(), self.fslots.copy(), self.regs.copy()
        self.block(ops, 0, len(ops), {}, [mesh])
        assert before == (self.tslots, self.vars, self.fslots, self.regs), (tab, '합성 중 값 변경')
        assert self.calls == ([SHARED] if tab in INDIRECT else []), tab
        assert self.tslots.reads == ([index] if not order and tab in DIRECT | INDIRECT else []), tab
        return self.layers


def plane(data, record):
    """양면 모두 3×3칸. 가장자리의 UV를 늘려 문장을 타일처럼 반복하지 않는다."""
    p = brfmesh.head_at(data, record['start'])[3]
    assert record['flags'] == 196608 and unpack_from('<I', data, p-196) == (16,)
    points = [unpack_from('<3f', data, p-192+12*i) for i in range(16)]
    assert unpack_from('<3I', data, p) == (0, 0, 32)
    p += 12
    vertices = [unpack_from('<II6fB2f', data, p+41*i) for i in range(32)]
    for i, vert in enumerate(vertices):
        assert vert[0] == i % 16 and vert[2:5] == (0, -1 if i < 16 else 1, 0)
        assert vert[-2:] == vertices[i % 16][-2:]
        assert all(0 < x < 1 for x in vert[-2:])
    for i, (x, y, z) in enumerate(points):
        assert y == 0 and x == points[i % 4][0] and z == points[i//4*4][2]
        if i % 4:
            assert points[i-1][0] < x and vertices[i-1][-2] <= vertices[i][-2]
        if i >= 4:
            assert points[i-4][2] > z and vertices[i-4][-1] >= vertices[i][-1]
    assert vertices[0][-2] == vertices[1][-2] < vertices[2][-2] == vertices[3][-2]
    assert vertices[0][-1] == vertices[4][-1] > vertices[8][-1] == vertices[12][-1]
    p += 41*32
    assert unpack_from('<I', data, p) == (36,) and p+4+36*12 == record['end']
    faces = [unpack_from('<3I', data, p+4+12*i) for i in range(36)]
    assert {j for face in faces for j in face} == set(range(32))
    assert {t[::-1] for t in faces[:18]} == {tuple(j-16 for j in t) for t in faces[18:]}
    for face in faces:
        a, b, c = [points[i % 16] for i in face]
        ny = (b[2]-a[2])*(c[0]-a[0]) - (b[0]-a[0])*(c[2]-a[2])
        assert all(ny * vertices[i][3] > 0 for i in face), (record['name'], '면·정점 법선', face)


def resources(base, dst):
    for rel in ('item_kinds1.txt', 'troops.txt', 'map_icons.txt', 'factions.txt', 'variables.txt',
                'Resource/order_banners.brf', 'Resource/tx_neutral_flags.brf'):
        assert (base/rel).read_bytes() == (dst/rel).read_bytes(), rel
    old, new = [(p/'meshes.txt').read_bytes().splitlines() for p in (base, dst)]
    assert int(old[0]) == len(old)-1 == FIRST
    assert int(new[0]) == len(new)-1 >= FIRST+19 and new[1:FIRST+1] == old[1:]
    ini = (dst/'module.ini').read_bytes().splitlines()
    line = b'load_mod_resource = order_equipment'
    assert ini.count(line) == 1 and ini.index(b'load_mod_resource = order_banners') < ini.index(line)
    data = (dst/'Resource/order_equipment.brf').read_bytes()
    sec = brfmesh.sections(data)
    assert set(sec) == {'mesh'}
    records, end = brfmesh.read_meshes(data, sec['mesh'])
    assert len(records) == 19 and data[end:] == brf.wlp('end')
    for key, row, rec in zip(KEYS, new[FIRST+1:FIRST+20], records, strict=True):
        name = f'ob_{key}_gear'
        tokens = row.decode('ascii').split()
        assert tokens[:3] == ['mesh_'+name, '0', name]
        assert list(map(float, tokens[3:])) == [0, 0, 0, -90, 0, 0, 1, 1, 1]
        assert rec['name'] == name and rec['material'] == f'ob_{key}_ui'
        tex = f'Textures/ob_{key}.dds'
        assert (base/tex).read_bytes() == (dst/tex).read_bytes(), tex
        plane(data, rec)


def check_tables(old, new, links):
    for key in ('var', 'trp', 'itm', 'fac', 'script', 'tab', 'mst', 'p', 'pt'):
        assert new.N[key][:len(old.N[key])] == old.N[key], key
    assert old.tables.keys() == new.tables.keys()
    rounds = {tab for tab, _ in links.values() if 'round_shield_' in tab}
    assert len(rounds) == 8
    assert {n for n, t in old.tables.items() if t != new.tables[n]} == DIRECT | rounds
    for tab, (head, _) in old.tables.items():
        assert head == new.tables[tab][0], tab
    for name in (LOOKUP, 'troop_agent_set_banner', 'tx_neutral_flag', 'ob_player'):
        assert old.scripts[name] == new.scripts[name], name
    assert new.scripts[EQUIP][:4] == old.scripts[EQUIP][:4]
    assert new.scripts[EQUIP][-1] == [OPC['cur_item_set_tableau_material'], [17 << TAG_SHIFT, (17 << TAG_SHIFT)+3]]
    for tab in {tab for tab, _ in links.values()}:
        # 일반 문장 범위 양끝, 새로 추가한 범위의 바로 앞과 직후
        for mesh in (old.ordinary, old.meshn.index('arms_f21'), FIRST-1, FIRST+19):
            color = 0xff990000 + mesh
            assert old.render(tab, mesh, color) == new.render(tab, mesh, color), (tab, mesh)


def combinations(old, new, links):
    for i, color in enumerate(COLORS):
        fac = new.start + i
        new.tslots[0, 985] = fac
        new.tslots[0, 162] = 0
        new.relation[new.pl, fac] = 80
        for item, link in links.items():
            tab, _ = link
            original, selected = new.wear(link)
            assert original == new.ordinary+3 and selected == FIRST+i, (item, KEYS[i], original, selected)
            # 원본과 같은 입력 메시·색을 원본 표에 공급해 전체 레이어, 순서, 배율, 좌표를 대조한다.
            expected = old.render(tab, selected, color)
            if 'round_shield_' in tab:
                op, args, (x, y, z), fpm = expected[0]
                assert op == 'cur_tableau_add_mesh' and args[0] == selected
                expected[0] = op, args, (x, y-12, z), fpm
            actual = new.render(tab, selected, color, order=True)
            assert actual == expected, (item, KEYS[i], expected, actual)
            assert sum(n == 'cur_tableau_add_mesh' and a[0] == selected for n, a, *_ in actual) == 1
            if tab in DIRECT | INDIRECT:
                assert actual[0][:2] == ('cur_tableau_set_background_color', (color,))
    print('기사단 19 × 방패 48·갑옷 17 = 1,235조합, 직접 7표·공용 5표와 일반색 보존 통과')


def boundaries(old, new, links):
    other_party = new.N['p'].index('p_parties_end')+1
    for vm in (old, new):
        vm.parties[other_party] = dict(pt=vm.N['pt'].index('pt_kingdom_hero_party'), slots={})
        vm.parties[other_party+1] = dict(pt=vm.N['pt'].index('pt_omcs_army'), slots={})
    arena = ('arena_melee_fight', 'arena_challenge_fight', 'arena_heroic_challenge_fight',
             'training_ground_trainer_talk', 'training_ground_trainer_training', 'training_ground_training')
    excluded = [
        dict(party=-1), dict(wearer='trp_npc_adonja', personal=True), dict(wearer='trp_rtc_decoy'),
        dict(agent=-1), dict(agent=-1, wearer='trp_player'), dict(agent=-1, wearer=None),
        dict(human=False), dict(ally=False),
        dict(party=other_party, ally=False), dict(party=other_party), dict(party=other_party+1),
        dict(active=False), dict(alive=False), dict(multi=True), dict(quick=True),
        *(dict(mission='mst_'+m) for m in arena)]
    allowed = [dict(wearer='trp_player', ally=False), dict(wearer='trp_npc_adonja'),
               dict(mission='mst_castle_attack_walls_belfry'), dict(mission='mst_castle_attack_walls_ladder')]
    for item in ('itm_tab_shield_small_round_a', 'itm_hera_brigandine_b', 'itm_tx_0290'):
        link = links[new.N['itm'].index(item)]
        for i, knight in enumerate(new.knights):
            fac, gear = new.start+i, FIRST+i
            new.tslots[0, 985], new.tslots[0, 986] = fac, 139
            new.tslots[0, 162] = 0
            new.relation[new.N['fac'].index('fac_player_supporters_faction'), fac] = 100
            new.relation[new.pl, fac] = 79
            assert new.wear(link) == old.wear(link)
            new.tslots[0, 162] = new.knights[(i+1) % 19]
            assert new.wear(link) == old.wear(link)
            new.tslots[0, 162] = knight
            assert new.wear(link)[1] == gear
            new.tslots[0, 162] = 0
            assert new.wear(link) == old.wear(link)
            new.relation[new.pl, fac] = 80
            for case in allowed:
                assert new.wear(link, **case)[1] == gear, (i, case)
            for case in excluded:
                assert new.wear(link, **case) == old.wear(link, **case), (i, case)
            # 같은 물건을 버린 뒤 상대가 습득하고 다시 본대가 들어도 직전 소유자가 남지 않는다.
            assert new.wear(link)[1] == gear
            for case in (dict(agent=-1, wearer=None), dict(agent=29, party=other_party, ally=False)):
                assert new.wear(link, **case) == old.wear(link, **case), (i, case)
            assert new.wear(link, agent=30)[1] == gear
            # 저장된 선택 재검사와 자격 상실 후 원래 지도기로 복귀한다.
            new.run('ob_player', -1)
            assert new.wear(link)[1] == gear
            new.relation[new.pl, fac] = 79
            new.run('ob_player', -1)
            assert (new.tslots[0, 985], new.tslots[0, 986], new.parties[0]['banner']) == (0, 0, 139)
            assert new.wear(link) == old.wear(link)
            new.relation[new.pl, fac] = 80
            new.run('ob_player', fac)
            assert new.wear(link)[1] == gear
            new.run('ob_player', 0)
            assert new.wear(link) == old.wear(link)
        for fac in (0, -1, new.start-1, new.start+19):
            new.tslots[0, 985] = fac
            new.relation[new.pl, fac] = 100
            assert new.wear(link) == old.wear(link)
    print('79·80, 가입·탈퇴, 선택 복구, 본인·본대, 대역·타 부대·경기·미리보기 제외와 reg0 보존 통과')


def verify(base: Path, dst: Path):
    if not __debug__:
        raise RuntimeError('단정문을 활성화하여 실행하십시오.')
    old, new = EquipmentVM(base), EquipmentVM(dst)
    links = targets(dst, new.N)
    check_tables(old, new, links)
    combinations(old, new, links)
    boundaries(old, new, links)
    resources(base, dst)
    print('기존 아이템·병종·세력·지도기·변수·중립기·머리표, 장비 메시 19개와 재질 통과')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('사용: test_order_equipment.py <중립기 적용 모듈> <장비 적용 모듈>')
    verify(*map(Path, sys.argv[1:]))
