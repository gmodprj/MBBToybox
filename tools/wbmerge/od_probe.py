"""OSO_19 게임 내 시험용 임시 선택지. 요새 메뉴(menu_stronghold) 맨 위에 붙인다(docs/oso/OSO_19_ORDERS.md 6절).

사용: py -I -X utf8 tools/wbmerge/od_probe.py <OSO_19가 들어간 모듈 txt 폴더> <출력 폴더(새 폴더)>
출력에는 menus.txt·quick_strings.txt만 쓴다. 시험할 때만 설치본에 덮고, 끝나면 정식 생성 결과로 되돌린다(세이브는 저장하지 않는다).
선택지: odset(내 첫 도시·성에 드래곤 지부, 없으면 p_town_1을 잠시 내 것으로 / 명예 40, 보석 2개, 훈련장 2, 귀족 주간 증가 1회, 명성 +3000, 자금 +100만, 재건 0)
        odfin(진행 중인 공사 완공 시각을 지금으로) odst(상태 알림: 고른 기사단, 귀족 인원, 지부 등급, 강화 단계(드래곤·소속·개인), 장비 교체 일수)
        odq(장비 견적 값: 병종·바뀐 장비·칸·현재 거점·확인 패널 값, oso_ck_quote 뒤 비용·일수)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402

src, out = sys.argv[1], sys.argv[2]
if os.sep + 'modules' + os.sep in os.path.abspath(out).lower() + os.sep:
    raise SystemExit('출력은 Modules 밖')
os.makedirs(out, exist_ok=False)
N = load_names(src)
assert 'oso_ord_pick' in N['script'], 'OSO_19가 들어간 모듈이 아니다'
msgs = [('set', '{!}OD측정 준비: 지부 거점 {s11}(원래 영주 {reg11}), 명예 {reg12}, 보석 {reg13}, 귀족 {reg14}, 명성 {reg15}'),
        ('st', '{!}OD측정 고른 {reg11}, 귀족 {reg12}, 지부 {reg13}, 강화 드래곤 {reg14} 소속 {reg15} 개인 {reg16}, 장비 기사 {reg17}일 하사관 {reg18}일'),
        ('fin', '{!}OD측정 공사 완공 시각을 지금으로'),
        ('q1', '{!}OD측정 견적 전: 병종 {reg11}, 바뀐 장비 {reg12}, 칸 {reg13}, 거점 {reg14}, 거점 슬롯293 {reg15}, 확인 {reg16}'),
        ('q2', '{!}OD측정 견적 뒤: 비용 {reg11}, 일수 {reg12}')]
Q = read_lines(os.path.join(src, 'quick_strings.txt')); qb, qt = split_tail(Q); qbase = int(qb[0])
qb[0] = qb[0].replace(qb[0].strip(), str(qbase + len(msgs)))
write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_od9_{k} {txt(v)}' for k, v in msgs] + [''] * max(qt, 1))
amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}
amod.N['qstr'] += [f'qstr_od9_{k}' for k, _ in msgs]
blk = lambda lines, w: ' '.join(block_tokens(assemble(lines, amod, w)))  # noqa: E731
setup = ['assign :l0 -1', 'try_for_range :l1 p_town_1 p_village_1', 'eq :l0 -1', 'party_slot_eq :l1 7 trp_player', 'assign :l0 :l1', 'end_try',
         'assign reg11 -1', 'try_begin', 'eq :l0 -1', 'assign :l0 p_town_1', 'party_get_slot reg11 :l0 7', 'party_set_slot :l0 7 trp_player', 'end_try',
         'party_set_slot :l0 289 trp_dragon_knight', 'str_store_party_name 11 :l0',
         'assign player_honor 40', 'troop_add_item trp_player itm_qualis 0', 'troop_add_item trp_player itm_qualis 0',
         'assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_lv_training 2', 'call_script oso_nb_week',
         'troop_get_slot :l2 trp_player 7', 'val_add :l2 3000', 'troop_set_slot trp_player 7 :l2', 'val_add oso_funds 1000000',
         'assign reg12 player_honor', 'call_script qgp_count', 'assign reg13 reg0', 'assign reg14 oso_nb_pool', 'troop_get_slot reg15 trp_player 7',
         'display_message qstr_od9_set', 'jump_to_menu menu_stronghold']
state = ['assign reg11 oso_ord_sel', 'assign reg12 oso_nb_pool', 'assign reg13 oso_lv_cko', 'troop_get_slot reg14 trp_dragon_knight 162',
         'troop_get_slot :l0 trp_player 162', 'troop_get_slot reg15 :l0 162', 'troop_get_slot reg16 trp_player_knight 162',
         'assign reg17 g_pop_upgrade_knight_days', 'assign reg18 g_pop_upgrade_squire_days', 'display_message qstr_od9_st']
fin = ['store_current_hours oso_build_done', 'display_message qstr_od9_fin', 'jump_to_menu menu_stronghold']
quote = ['assign reg11 g_pop_upgrade_troop', 'assign reg12 pop_item', 'assign reg13 pop_item_slot', 'assign reg14 current_town',
         'assign reg15 -99', 'try_begin', 'ge current_town 0', 'party_get_slot reg15 current_town 293', 'end_try', 'assign reg16 oso_confirm',
         'display_message qstr_od9_q1', 'call_script oso_ck_quote', 'assign reg11 temp', 'assign reg12 temp_2', 'display_message qstr_od9_q2']
options = [('odset', 'OD측정 1. 준비(지부·명예·보석·훈련장·명성·자금)', setup), ('odfin', 'OD측정 2. 공사 완공 시각을 지금으로', fin), ('odst', 'OD측정 3. 상태', state),
           ('odq', 'OD측정 4. 장비 견적 값', quote)]
M = read_lines(os.path.join(src, 'menus.txt'))
i = next(k for k, x in enumerate(M) if x.startswith('menu_stronghold '))
h = M[i].split(); n0 = int(h[-1])
M[i] = M[i][:M[i].rfind(h[-1])] + str(n0 + len(options))
M[i + 1] = ' ' + ''.join(f'mno_od9_{a} 0 {txt("{!}" + b)} {blk(c, a)} . ' for a, b, c in options) + M[i + 1].lstrip()
write_lines(os.path.join(out, 'menus.txt'), M)
print(f'메뉴 옵션 {n0}->{n0 + len(options)}, 빠른 문자열 {qbase}->{qbase + len(msgs)}')
