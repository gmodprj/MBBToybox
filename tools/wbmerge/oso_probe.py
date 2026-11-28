"""OSO 게임 내 시험용 임시 선택지(docs/oso/OSO_13_IMPLEMENTATION_LOG.md). 요새 메뉴(menu_stronghold) 맨 위에 붙인다.

사용: py -I -X utf8 tools/wbmerge/oso_probe.py <OSO가 들어간 모듈 txt 폴더> <출력 폴더(새 폴더)> [선택지 키,키,...]
출력에는 menus.txt·quick_strings.txt만 쓴다. 시험할 때만 설치본에 덮고, 끝나면 정식 생성 결과로 되돌린다(정식 빌드에 넣지 않음).
선택지 키: wound(요새 기사 30명 부상) wstate(부상 인원) stack(스택 한도) inv(창고 칸·전리품 화면) invclr(창고 비우기)
  rebuild(재건 0일, 본부 열기) restore(재건 일수 되돌리기) cnt(기사·하사관 인원) addsrc(변환 원본 추가) addline(원본 계열 병종 추가)
  cv(변환 확인) finish(공사 완공 시각을 지금으로) day(날짜·자금·정지) funds0(자금 0) settle(지금 주간 정산, P6) p7(P7 준비) ap(지금 자동 승급) train(지금 하루 훈련) pspawn(시험 순찰대) ppris(요새 포로 수, P8) p11(지휘부 3·자금) enemy(산적) tick(지금 순찰대 판단) op(순찰대1 상태). 키를 주지 않으면 전부(선택지가 많으면 요새 메뉴 아래쪽이 화면 밖으로 밀린다).
인원 확인(cnt·cv)의 party_count_members_of_type은 같은 병종 포로까지 센 것으로 보인다(2026-11-28 P3 시험).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens, parse_block  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402

src, out = sys.argv[1], sys.argv[2]
if os.sep + 'modules' + os.sep in os.path.abspath(out).lower() + os.sep:
    raise SystemExit('출력은 Modules 밖')
os.makedirs(out, exist_ok=False)
N = load_names(src)
assert 'oso_validate' in N['script'], 'OSO가 설치된 모듈이 아니다'
Q = read_lines(os.path.join(src, 'quick_strings.txt')); qb, qt = split_tail(Q); qbase = int(qb[0])
msgs = [('wound', '{!}OSO측정 요새 부상 {reg11}명 / 주둔 {reg12}명, 시각 {reg13}시'),
        ('stack', '{!}OSO측정 임시 파티: 시도 {reg11}종, 스택 {reg12}개, 인원 {reg13}명'),
        ('inv', '{!}OSO측정 창고1 칸 {reg11}, 넣은 뒤 빈 칸 {reg12}, 넣은 개수 {reg13}'),
        ('days', '{!}OSO측정 재건 일수 {reg11} (원래 값 {reg12})'),
        ('cnt', '{!}OSO측정 {s11}: 부대 {reg11}명, 주둔군 {reg12}명 / {s12}: 부대 {reg13}명, 주둔군 {reg14}명, 소지금 {reg15}'),
        ('cv', '{!}OSO측정 {s11} {reg11}명(부상 {reg12}) -> {s12} {reg13}명 / {s13} {reg14}명 / 명성 {reg15} 사용 누적 {reg16}'),
        ('day', '{!}OSO측정 {reg11}일(7로 나눈 나머지 {reg12}), 자금 {reg13}, 정지 {reg14}, 마지막 처리일 {reg15}'),
        ('pris', '{!}OSO측정 요새 포로 {reg11}명, 주둔 {reg12}명'),
        ('xchg', '{!}OSO측정 교환 결과: 왼쪽 {reg11}명, 오른쪽 {reg12}명, 실제 부대 {reg13}명, 실제 주둔 {reg14}명, 주 부대 {reg15}'),
        ('op', '{!}OSO측정 순찰대1 파티 {reg11}, 상태 {reg12}, 목표 {reg13}, 요새 거리 {reg14}, 병력 {reg15}')]
qb[0] = str(qbase + len(msgs))
write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_oso5_{k} {txt(v)}' for k, v in msgs] + [''] * max(qt, 1))
amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}
amod.N['qstr'] += [f'qstr_oso5_{k}' for k, _ in msgs]
blk = lambda lines, w: ' '.join(block_tokens(assemble(lines, amod, w)))  # noqa: E731
wound_state = ['assign reg11 0', 'party_get_num_companion_stacks :l0 p_snake_stronghold',
               'try_for_range :l1 0 :l0', 'party_stack_get_num_wounded :l2 p_snake_stronghold :l1', 'val_add reg11 :l2', 'end_try',
               'party_get_num_companions reg12 p_snake_stronghold', 'store_current_hours reg13', 'display_message qstr_oso5_wound']
day_state = ['store_current_day reg11', 'store_mod reg12 reg11 7', 'assign reg13 oso_funds', 'assign reg14 oso_suspended',
             'assign reg15 oso_last_day', 'display_message qstr_oso5_day']
op_state = ['troop_get_slot reg11 trp_oso_store_1 500', 'troop_get_slot reg12 trp_oso_store_1 508', 'troop_get_slot reg13 trp_oso_store_1 509',
            'assign reg14 -1', 'assign reg15 0', 'try_begin', 'gt reg11 0', 'party_is_active reg11',
            'store_distance_to_party_from_party reg14 reg11 p_snake_stronghold', 'party_get_num_companions reg15 reg11', 'end_try', 'display_message qstr_oso5_op']
options = [
    ('wound', 'OSO측정 1. 요새 기사 30명 부상시키기',
     ['call_script oso_validate 0', 'party_wound_members p_snake_stronghold reg1 30'] + wound_state),
    ('wstate', 'OSO측정 2. 요새 부상 인원 보기', wound_state),
    ('stack', 'OSO측정 3. 임시 파티에 병종 40종 넣기(스택 한도)',
     ['party_clear p_temp_party', 'assign reg11 0',
      'try_for_range :l0 trp_dragon_knight trp_custom_knight_1', '!ge reg11 40', '!troop_is_hero :l0',
      'party_add_members p_temp_party :l0 1', 'val_add reg11 1', 'end_try',
      'party_get_num_companion_stacks reg12 p_temp_party', 'party_get_num_companions reg13 p_temp_party',
      'display_message qstr_oso5_stack', 'party_clear p_temp_party']),
    ('inv', 'OSO측정 4. 창고1에 빵 150개 넣고 전리품 화면',
     ['troop_clear_inventory trp_oso_store_1', 'troop_get_inventory_capacity reg11 trp_oso_store_1', 'assign reg13 0',
      'try_for_range :l0 0 150', 'troop_add_item trp_oso_store_1 itm_bread 0', 'end_try',
      'store_free_inventory_capacity reg12 trp_oso_store_1', 'store_item_kind_count reg13 itm_bread trp_oso_store_1',
      'display_message qstr_oso5_inv', 'change_screen_loot trp_oso_store_1']),
    ('invclr', 'OSO측정 5. 창고1 비우기', ['troop_clear_inventory trp_oso_store_1']),
    ('rebuild', 'OSO측정 6. 재건 0일로(본부 열기)',
     ['troop_get_slot :l0 trp_oso_store_1 99', 'try_begin', 'eq :l0 0', 'store_add :l1 order_stronghold_upgrade_days 1',
      'troop_set_slot trp_oso_store_1 99 :l1', 'end_try', 'assign order_stronghold_upgrade_days 0',
      'troop_get_slot reg12 trp_oso_store_1 99', 'val_sub reg12 1', 'assign reg11 order_stronghold_upgrade_days',
      'display_message qstr_oso5_days', 'jump_to_menu menu_stronghold']),
    ('restore', 'OSO측정 7. 재건 일수 되돌리기',
     ['troop_get_slot :l0 trp_oso_store_1 99', 'try_begin', 'gt :l0 0', 'store_sub order_stronghold_upgrade_days :l0 1',
      'troop_set_slot trp_oso_store_1 99 0', 'end_try', 'assign reg11 order_stronghold_upgrade_days', 'assign reg12 reg11',
      'display_message qstr_oso5_days', 'jump_to_menu menu_stronghold']),
    ('cnt', 'OSO측정 8. 기사·하사관 인원 보기',
     ['call_script oso_validate 0', 'assign :l0 reg1', 'assign :l1 reg2', 'str_store_troop_name 11 :l0', 'str_store_troop_name 12 :l1',
      'party_count_members_of_type reg11 p_main_party :l0', 'party_count_members_of_type reg12 p_snake_stronghold :l0',
      'party_count_members_of_type reg13 p_main_party :l1', 'party_count_members_of_type reg14 p_snake_stronghold :l1',
      'store_troop_gold reg15 trp_player', 'display_message qstr_oso5_cnt']),
    ('addsrc', 'OSO측정 9. 변환 원본 각 10명 추가(기사 원본 2명 부상)',
     ['call_script oso_validate 1', 'party_add_members p_main_party reg4 10', 'party_add_members p_main_party reg5 10',
      'party_wound_members p_main_party reg4 2']),
    ('addline', 'OSO측정 10. 원본 계열 맨 아래 병종 10명 추가',
     ['call_script oso_validate 1', 'call_script oso_lines reg1', 'troop_get_slot :l0 trp_oso_store_1 260', 'val_sub :l0 1', 'val_mul :l0 2',
      'val_add :l0 261', 'troop_get_slot :l1 trp_oso_store_1 :l0', 'party_add_members p_main_party :l1 10', 'str_store_troop_name 13 :l1',
      'party_count_members_of_type reg14 p_main_party :l1', 'assign reg11 0', 'display_message qstr_oso5_cv']),
    ('cv', 'OSO측정 11. 변환 확인',
     ['call_script oso_validate 1', 'assign :l0 reg4', 'assign :l1 reg1', 'str_store_troop_name 11 :l0', 'str_store_troop_name 12 :l1',
      'party_count_members_of_type reg11 p_main_party :l0', 'call_script oso_wounded p_main_party :l0', 'assign reg12 reg0',
      'party_count_members_of_type reg13 p_main_party :l1', 'str_store_troop_name 13 reg5', 'party_count_members_of_type reg14 p_main_party reg5',
      'troop_get_slot reg15 trp_player 7', 'troop_get_slot reg16 trp_player 156', 'display_message qstr_oso5_cv']),
    ('finish', 'OSO측정 12. 공사 완공 시각을 지금으로', ['store_current_hours :l0', 'assign oso_build_done :l0']),
    ('day', 'OSO측정 13. 날짜·자금·정지 보기', day_state),
    ('funds0', 'OSO측정 14. 기사단 자금 0으로', ['assign oso_funds 0'] + day_state),
    ('settle', 'OSO측정 15. 지금 주간 정산', ['call_script oso_settle'] + day_state),
    ('p7', 'OSO측정 16. P7 준비(훈련장 2·학교 3·창고 2·마구간 2·보급 1, 자금 100만, 주둔군에 계열 맨 아래 병종 20명)',
     ['assign oso_lv_training 2', 'assign oso_lv_school 3', 'assign oso_lv_storage 2', 'assign oso_lv_stable 2', 'assign oso_lv_supply 1',
      'assign oso_funds 1000000', 'assign oso_suspended 0',
      'call_script oso_validate 1', 'call_script oso_lines reg1', 'troop_get_slot :l0 trp_oso_store_1 260', 'val_sub :l0 1', 'val_mul :l0 2',
      'val_add :l0 261', 'troop_get_slot :l1 trp_oso_store_1 :l0', 'party_add_members p_snake_stronghold :l1 20', 'str_store_troop_name 13 :l1',
      'party_count_members_of_type reg14 p_snake_stronghold :l1', 'assign reg11 0', 'display_message qstr_oso5_cv']),
    ('ap', 'OSO측정 17. 지금 자동 승급', ['call_script oso_auto_promote'] + day_state),
    ('train', 'OSO측정 18. 지금 하루 훈련', ['call_script oso_train'] + day_state),
    ('pspawn', 'OSO측정 19. 시험 순찰대 만들기(기사 10, 포로 4, 가장 가까운 도시 순찰)',
     ['call_script oso_validate 0', 'assign :l9 reg1', 'assign :l0 -1', 'assign :l1 100000',
      'try_for_range :l2 p_town_1 p_village_1', 'store_distance_to_party_from_party :l3 :l2 p_snake_stronghold', '!ge :l3 :l1',
      'assign :l1 :l3', 'assign :l0 :l2', 'end_try',
      'spawn_around_party p_snake_stronghold pt_stronghold_patrol', 'assign :l4 reg0',
      'party_add_members :l4 :l9 10', 'party_add_prisoners :l4 trp_looter 4',
      'store_faction_of_party :l5 p_snake_stronghold', 'party_set_faction :l4 :l5',
      'party_set_slot :l4 123 :l0', 'party_set_ai_behavior :l4 3', 'party_set_ai_object :l4 :l0', 'party_set_ai_patrol_radius :l4 3',
      'party_get_num_companions reg14 :l4', 'str_store_party_name 13 :l0', 'assign reg11 0', 'display_message qstr_oso5_cv']),
    ('ppris', 'OSO측정 20. 요새 포로 수 보기', ['party_get_num_prisoners reg11 p_snake_stronghold', 'party_get_num_companions reg12 p_snake_stronghold',
                                       'display_message qstr_oso5_pris']),
    ('p11', 'OSO측정 21. P11 준비(지휘부 3, 자금 100만)', ['assign oso_lv_command 3', 'assign oso_funds 1000000', 'assign oso_suspended 0']),
    ('enemy', 'OSO측정 22. 요새 옆에 산적 5명', ['spawn_around_party p_snake_stronghold pt_looters', 'party_set_faction reg0 fac_outlaws']),
    ('tick', 'OSO측정 23. 지금 순찰대 판단', ['call_script oso_op_tick'] + op_state),
    ('op', 'OSO측정 24. 순찰대1 상태', op_state),
    # 교환 화면 실측: 두 정적 임시 파티에 사본만 넣고 주 부대를 잠시 오른쪽 파티로 바꾼다(실제 병력은 건드리지 않음)
    ('xchg', 'OSO측정 25. 주둔군-순찰대 교환 화면',
     ['party_clear p_temp_casualties_2', 'party_clear p_temp_casualties_3', 'call_script oso_validate 0',
      'party_add_members p_temp_casualties_2 reg1 10',
      'party_get_num_companion_stacks :l0 p_snake_stronghold', 'try_for_range :l1 0 :l0',
      'party_stack_get_troop_id :l2 p_snake_stronghold :l1', '!troop_is_hero :l2', 'party_stack_get_size :l3 p_snake_stronghold :l1',
      'party_add_members p_temp_casualties_3 :l2 :l3', 'end_try',
      'troop_set_slot trp_oso_store_1 98 1', 'set_main_party p_temp_casualties_2',
      'change_screen_exchange_members 1 p_temp_casualties_3']),
]
if len(sys.argv) > 3:
    options = [o for o in options if o[0] in sys.argv[3].split(',')]
M = read_lines(os.path.join(src, 'menus.txt'))
i = next(k for k, x in enumerate(M) if x.startswith('menu_stronghold '))
h = M[i].split(); n0 = int(h[-1])
M[i] = M[i][:M[i].rfind(h[-1])] + str(n0 + len(options))
if any(o[0] == 'xchg' for o in options):
    _t = M[i].split(); _ops, _ = parse_block(_t, 4)
    _ops = assemble(['try_begin', 'troop_slot_eq trp_oso_store_1 98 1', 'troop_set_slot trp_oso_store_1 98 0', 'set_main_party p_main_party',
                     'party_get_num_companions reg11 p_temp_casualties_3', 'party_get_num_companions reg12 p_temp_casualties_2',
                     'party_get_num_companions reg13 p_main_party', 'party_get_num_companions reg14 p_snake_stronghold', 'get_main_party reg15',
                     'display_message qstr_oso5_xchg', 'end_try'], amod, 'xchg head') + _ops
    M[i] = ' '.join(_t[:4] + block_tokens(_ops) + [_t[-1]])
line = ''.join(f'mno_oso5_{a} 0 {txt("{!}" + b)} {blk(c, a)} . ' for a, b, c in options)
M[i + 1] = ' ' + line + M[i + 1].lstrip()
# 야영 메뉴 맨 위: 요새 옆으로 이동(시험 세이브가 요새에서 멀 때)
i = next(k for k, x in enumerate(M) if x.startswith('menu_camp '))
h = M[i].split(); M[i] = M[i][:M[i].rfind(h[-1])] + str(int(h[-1]) + 1)
M[i + 1] = ' ' + f'mno_oso5_go 0 {txt("{!}OSO측정 0. 요새 옆으로 이동")} ' + blk(['party_relocate_near_party p_main_party p_snake_stronghold 1', 'start_encounter p_snake_stronghold',
    'change_screen_map'], 'go') + ' . ' + M[i + 1].lstrip()
write_lines(os.path.join(out, 'menus.txt'), M)
print(f'메뉴 옵션 {n0}->{n0 + len(options)}, 빠른 문자열 {qbase}->{qbase + len(msgs)}')
