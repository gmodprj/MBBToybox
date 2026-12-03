"""OSO 게임 내 시험용 임시 선택지(docs/oso/OSO_13_IMPLEMENTATION_LOG.md). 요새 메뉴(menu_stronghold) 맨 위에 붙인다.

사용: py -I -X utf8 tools/wbmerge/oso_probe.py <OSO가 들어간 모듈 txt 폴더> <출력 폴더(새 폴더)> [선택지 키,키,...]
출력에는 menus.txt·quick_strings.txt만 쓴다. 시험할 때만 설치본에 덮고, 끝나면 정식 생성 결과로 되돌린다(정식 빌드에 넣지 않음).
선택지 키: wound(요새 기사 30명 부상) wstate(부상 인원) stack(스택 한도) inv(창고 칸·전리품 화면) invclr(창고 비우기)
  rebuild(재건 0일, 본부 열기) restore(재건 일수 되돌리기) cnt(기사·하사관 인원) addsrc(변환 원본 추가) addline(원본 계열 병종 추가)
  cv(변환 확인) finish(공사 완공 시각을 지금으로) day(날짜·자금·정지) funds0(자금 0) settle(지금 주간 정산, P6) p7(P7 준비) ap(지금 자동 승급) train(지금 하루 훈련) pspawn(시험 순찰대) ppris(요새 포로 수, P8) p11(지휘부 3·자금) enemy(산적) tick(지금 순찰대 판단) op(순찰대1 상태) t9a·t9b(P9 자동 판정) t15(P15 자동 판정) ref(순찰대1을 우호 도시 옆 복귀 중 + 강한 적) refclr(그 적 없애기) ar(자동 보충 켜기) t16(P16 자동 판정) t17(P17 자동 판정) sset·sget(저장·재로드 확인: 값 넣기·판정) trn(담당자 보너스 실측) stk(재고 시험 준비) xp(원정 순찰대 준비) dlg(관리인 대화 열기) lv(시설 등급·자금 준비) wipe·hurt(순찰대1 전멸·부상) gadd(주둔군 +120) t18(P18 자동 판정) x30·x30st(30일 준비·상태) rest(30일 쉬기) bat·batst(실제 전투) refch·refpa(쫓기는 대피) step(1시간 쉬기) many(둘째 쪽) susp(정지 중 한도) cko·phx(소속 바꾸기)
  retch(순찰대1 임무 중 쫓아오는 강한 적, 상태 7 확인) t19(P19 자동 판정. 끝나면 기사단 순찰대 화면이 열린다, 실패 비트의 뜻은 T19 주석)
  t20(P20 자동 판정, 실패 비트의 뜻은 T20 주석) b20(훈련장 공사를 완공 시각이 된 상태로. 본부나 시설 화면을 열면 완공, A96)
  w93(정지 중 걸어서 돌아오는 순찰대, 이어서 step·op) x7(기본 기간 원정, 이어서 day1·xpst) day1(1일 쉬기) found(임금 무료 구성) retgo(쫓던 적을 보냄) fast(더 빠른 적) bes(실제 포위된 거점)
  t42(건설 시간 자동 판정) bvill(내 마을 건설 1%) reb1·reb60·rebst(요새 재건 기간): Pendor Tweaks 설정이 들어간 빌드에서만
  head(선택지가 아님: 요새 메뉴 머리 맨 앞에서 '메뉴 머리 실행 n회'를 왼쪽 아래 알림으로. 상점을 닫은 뒤 n이 늘면 머리가 다시 돈 것, R19)
  키를 주지 않으면 전부. 선택지가 11개를 넘으면 요새 메뉴 아래쪽이 화면 밖으로 밀리므로 쓸 것만 고른다(head는 세지 않는다).
인원 확인(cnt·cv)의 party_count_members_of_type은 같은 병종 포로까지 센 것으로 보인다(2026-11-28 P3 시험).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import load_names, read_lines, write_lines, block_tokens, parse_block  # noqa: E402
from port_items import split_tail, KINDS, OPC  # noqa: E402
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
        ('t9', '{!}OSO측정 P9 판정: 통과 {reg11} / {reg12}, 실패 비트 {reg13} (값 {reg14}, {reg15})'),
        ('op', '{!}OSO측정 순찰대1 파티 {reg11}, 상태 {reg12}, 목표 {reg13}, 요새 거리 {reg14}, 병력 {reg15}'),
        ('trn', '{!}OSO측정 훈련 실측: 보너스 없음 승급 {reg11}명, 담당자 +{reg13}% 승급 {reg12}명'),
        ('xp', '{!}OSO측정 원정: 상태 {reg11}, 임무 {reg12}, 목표 {s11}, 목표 거리 {reg13}, 남은 시간 {reg14}, 병력 {reg15}'),
        ('x30', '{!}OSO측정 {reg11}일 자금 {reg12} 무기고 {reg13} 주둔 {reg14} 이번 주 {reg15} 지난주 {reg16} 훈련비 {reg17} 유지비 {reg18} 마지막 {reg19} 정지 {reg20}'),
        ('bat', '{!}OSO측정 순찰대{reg11} 상태 {reg12} 임무 {reg17} 병력 {reg13} 포로 {reg14} 구출 {reg15} 적 남음 {reg16} 거리 {reg18}'),
        ('head', '{!}OSO측정 메뉴 머리 실행 {reg11}회'),
        ('bes', '{!}OSO측정 포위된 거점 {reg11}개, 시험한 거점 {reg12}, 대피처 {reg13}(포위 그대로) {reg14}(포위 표시를 지우면)'),
        ('ref', '{!}OSO측정 순찰대1 대피 거점 {reg11} {s11}, 거점 안 {reg12}, 거점 거리 {reg13}, 적 거리 {reg14}, 상태 {reg15}')]
qb[0] = str(qbase + len(msgs))
write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_oso5_{k} {txt(v)}' for k, v in msgs] + [''] * max(qt, 1))
amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k: list(v) for k, v in N.items()}
amod.N['qstr'] += [f'qstr_oso5_{k}' for k, _ in msgs]
# 기호 줄 사이에 src에서 떼어 온 연산([연산, 인수])을 그대로 섞을 수 있다
blk = lambda lines, w: ' '.join(block_tokens([o for x in lines for o in (assemble([x], amod, w) if isinstance(x, str) else [x])]))  # noqa: E731
wound_state = ['assign reg11 0', 'party_get_num_companion_stacks :l0 p_snake_stronghold',
               'try_for_range :l1 0 :l0', 'party_stack_get_num_wounded :l2 p_snake_stronghold :l1', 'val_add reg11 :l2', 'end_try',
               'party_get_num_companions reg12 p_snake_stronghold', 'store_current_hours reg13', 'display_message qstr_oso5_wound']
day_state = ['store_current_day reg11', 'store_mod reg12 reg11 7', 'assign reg13 oso_funds', 'assign reg14 oso_suspended',
             'assign reg15 oso_last_day', 'display_message qstr_oso5_day']
op_state = ['troop_get_slot reg11 trp_oso_store_5 0', 'troop_get_slot reg12 trp_oso_store_5 8', 'troop_get_slot reg13 trp_oso_store_5 9',
            'assign reg14 -1', 'assign reg15 0', 'try_begin', 'gt reg11 0', 'party_is_active reg11',
            'store_distance_to_party_from_party reg14 reg11 p_snake_stronghold', 'party_get_num_companions reg15 reg11', 'end_try', 'display_message qstr_oso5_op']
SH, ST = 'p_snake_stronghold', 'trp_oso_store_1'
PST = 'trp_oso_store_5'      # OSO_23: 순찰대 기록(0 + 20 x 번호)·기본 인원(200 + 50 x 번호)
# 순찰대1의 대피 상태. 시험용 적 = 보관 병종 슬롯 98, 바꾼 도시 = 97, 원래 세력 = 96
ref_state = [f'troop_get_slot :l20 {PST} 0', f'troop_get_slot reg11 {PST} 13', f'troop_get_slot reg15 {PST} 8', f'troop_get_slot :l21 {ST} 98', 'assign reg12 0', 'assign reg13 -1',
             'assign reg14 -1', 'str_clear 11', 'try_begin', 'gt :l20 0', 'party_is_active :l20', 'try_begin', 'party_is_in_any_town :l20', 'assign reg12 1', 'end_try',
             'try_begin', 'gt reg11 0', 'str_store_party_name 11 reg11', 'store_distance_to_party_from_party reg13 :l20 reg11', 'end_try',
             'try_begin', 'gt :l21 0', 'party_is_active :l21', 'store_distance_to_party_from_party reg14 :l20 :l21', 'end_try', 'end_try', 'display_message qstr_oso5_ref']
ref_prep = ['call_script oso_validate 0', 'assign :l1 reg1', 'assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_funds 1000000', 'assign oso_lv_command 3',
            'call_script oso_op_clear 0', f'party_add_members {SH} :l1 30', 'call_script oso_op_defaults 0', f'troop_set_slot {PST} 200 1', f'troop_set_slot {PST} 201 :l1', f'troop_set_slot {PST} 202 10',
            f'troop_set_slot {PST} 1 10', 'call_script oso_op_form 0', f'troop_get_slot :l2 {PST} 0',
            'assign :l3 0', 'assign :l4 100000', 'try_for_range :l5 p_town_1 p_castle_1', 'party_slot_eq :l5 54 -1', f'store_distance_to_party_from_party :l6 :l5 {SH}', '!ge :l6 :l4',
            'assign :l4 :l6', 'assign :l3 :l5', 'end_try',
            f'troop_set_slot {ST} 97 :l3', 'store_faction_of_party :l7 :l3', f'troop_set_slot {ST} 96 :l7', 'call_script oso_op_faction', 'party_set_faction :l3 reg0',
            'spawn_around_party :l3 pt_looters', 'assign :l8 reg0', f'troop_set_slot {ST} 98 :l8', 'party_set_faction :l8 fac_outlaws', 'party_add_members :l8 :l1 150',
            'party_set_ai_behavior :l8 0', 'assign :l10 0', 'try_for_range :l9 0 200', 'eq :l10 0', 'party_relocate_near_party :l2 :l3 3', 'party_relocate_near_party :l8 :l2 6',
            'store_distance_to_party_from_party :l11 :l2 :l3', 'store_distance_to_party_from_party :l12 :l8 :l3', 'store_distance_to_party_from_party :l13 :l8 :l2',
            'ge :l11 1', 'gt :l12 :l11', 'is_between :l13 3 8', 'assign :l10 1', 'end_try',
            f'troop_set_slot {PST} 8 2', 'call_script oso_op_tick']
ref_clear = [f'troop_get_slot :l21 {ST} 98', 'try_begin', 'gt :l21 0', 'party_is_active :l21', 'remove_party :l21', 'end_try', f'troop_set_slot {ST} 98 0',
             f'troop_get_slot :l22 {ST} 97', f'troop_get_slot :l23 {ST} 96', 'party_set_faction :l22 :l23']
T9A = [   # (준비 연산, 판정 조건)
    # 1 기사단 19개: 식별·병종·모집가
    (['troop_get_slot :l40 trp_player 162', f'store_faction_of_party :l41 {SH}', 'assign :l42 0', 'assign order_stronghold_upgrade_days 0',
      'try_for_range :l43 trp_dragon_knight trp_player_knight', 'troop_set_slot trp_player 162 :l43', 'store_faction_of_troop :l44 :l43',
      f'party_set_faction {SH} :l44', 'faction_get_slot :l45 :l44 72', 'faction_set_slot :l44 72 7', 'call_script oso_validate 1',
      'try_begin', 'eq reg0 0', 'eq reg1 :l43', 'gt reg2 0', 'gt reg4 0', 'gt reg5 0', 'val_add :l42 1', 'end_try',
      'faction_set_slot :l44 72 :l45', 'end_try', 'troop_set_slot trp_player 162 :l40', f'party_set_faction {SH} :l41', 'assign reg14 :l42'], ['eq :l42 19']),
    # 2~5 제외 조건: CKO 3, 꺼짐 1, 재건 중 6, 원래대로 0
    (['troop_set_slot trp_player 162 trp_player_knight', 'call_script oso_validate 0', 'troop_set_slot trp_player 162 :l40'], ['eq reg0 3']),
    (['assign oso_off 1', 'call_script oso_validate 0', 'assign oso_off 0'], ['eq reg0 1']),
    (['assign order_stronghold_upgrade_days 5', 'call_script oso_validate 0', 'assign order_stronghold_upgrade_days 0'], ['eq reg0 6']),
    (['call_script oso_validate 0', 'assign :l46 reg1', 'assign :l47 reg2'], ['eq reg0 0']),
    # 6 주둔군 모집 3명 정확, 7 자금 0이면 무변경, 8 한도를 넘는 수량이면 무변경
    (['assign oso_funds 1000000', 'assign oso_suspended 0', 'assign oso_rc_troop 0', 'assign oso_rc_dest 1', 'assign oso_rc_qty 3',
      f'party_get_num_companions :l48 {SH}', 'call_script oso_recruit_do', f'party_get_num_companions :l49 {SH}', 'val_sub :l49 :l48'], ['eq :l49 3']),
    (['assign oso_funds 0', 'call_script oso_recruit_do', f'party_get_num_companions :l49 {SH}', 'val_sub :l49 :l48'], ['eq :l49 3', 'eq oso_funds 0']),
    (['assign oso_funds 100000000', 'call_script oso_garrison_limit', 'assign oso_rc_qty reg0', 'call_script oso_recruit_do', f'party_get_num_companions :l49 {SH}',
      'val_sub :l49 :l48', 'assign oso_rc_qty 1'], ['eq :l49 3', 'eq oso_funds 100000000']),
    # 9 변환(명성만) 원본 10명 중 2명 부상 → 건강 5명만, 명성 누적 정확
    (['call_script oso_validate 1', 'assign :l50 reg4', f'party_add_members {SH} :l50 10', f'party_wound_members {SH} :l50 2', 'troop_get_slot :l51 trp_player 156',
      'troop_set_slot trp_player 156 0', 'troop_get_slot :l60 trp_player 7', 'troop_set_slot trp_player 7 100000',
      'assign oso_pm_party 1', 'assign oso_pm_row 0', 'assign oso_pm_mode 1', 'assign oso_pm_qty 5', 'call_script oso_convert_plan', 'store_mul :l52 reg33 5',
      f'call_script oso_healthy {SH} :l46', 'assign :l53 reg0', 'call_script oso_convert_do', f'call_script oso_healthy {SH} :l46', 'store_sub :l54 reg0 :l53',
      f'call_script oso_wounded {SH} :l50', 'assign :l55 reg0', 'troop_get_slot :l56 trp_player 156', 'troop_set_slot trp_player 156 :l51', 'troop_set_slot trp_player 7 :l60'],
     ['eq :l54 5', 'eq :l55 2', 'eq :l56 :l52']),
    # 10 건설 → 취소 절반, 11 건설 → 완공 한 번
    (['assign oso_build_fac 0', 'assign oso_lv_training 0', 'assign oso_funds 100000', 'call_script oso_build_start 2', 'store_sub :l57 100000 oso_funds',
      'call_script oso_build_cancel', 'store_sub :l58 100000 oso_funds', 'val_mul :l58 2'], ['gt :l57 0', 'eq :l57 :l58', 'eq oso_build_fac 0']),
    (['assign oso_funds 100000', 'call_script oso_build_start 2', 'store_current_hours oso_build_done', 'call_script oso_build_check', 'call_script oso_build_check'],
     ['eq oso_lv_training 1', 'eq oso_build_fac 0']),
    # 12 유지비 부족 → 차감 없이 정지, 13 다음 정산에서 내고 해제
    (['assign oso_funds 10', 'call_script oso_settle'], ['eq oso_funds 10', 'eq oso_suspended 1']),
    (['assign oso_funds 1000000', 'call_script oso_upkeep', 'assign :l59 reg0', 'call_script oso_op_cost', 'val_add :l59 reg0', 'call_script oso_settle', 'store_sub :l59 1000000 :l59', 'assign reg14 oso_funds', 'assign reg15 :l59'],
     ['eq oso_funds :l59', 'eq oso_suspended 0']),
]
setr = [f'troop_set_slot {PST} 200 1', f'troop_set_slot {PST} 201 :l46', f'troop_set_slot {PST} 202 10', f'troop_set_slot {PST} 1 10']
T9B = [
    # 1 관리인 순찰대 귀환·도착 해산: 포로만 요새로
    (['call_script oso_validate 0', 'assign :l46 reg1', 'assign oso_suspended 0', 'assign oso_funds 1000000', 'assign oso_lv_barracks 5', 'assign oso_lv_command 3', 'assign :l63 oso_c_op_rest', 'assign oso_c_op_rest 0', 'assign :l64 oso_c_op_avoid', 'assign oso_c_op_avoid 0',
      f'spawn_around_party {SH} pt_stronghold_patrol', 'assign :l40 reg0', 'party_add_members :l40 :l46 5', 'party_add_prisoners :l40 trp_looter 4',
      'party_set_slot :l40 123 p_town_1', f'party_get_num_prisoners :l41 {SH}', f'party_get_num_companions :l42 {SH}',
      'call_script oso_patrol_return :l40', 'call_script oso_patrol_disband :l40', f'party_get_num_prisoners :l43 {SH}', 'val_sub :l43 :l41',
      f'party_get_num_companions :l44 {SH}', 'assign :l45 0', 'try_begin', 'party_is_active :l40', 'assign :l45 1', 'end_try'],
     ['eq :l43 4', 'eq :l44 :l42', 'eq :l45 0']),
    # 2 편성(기본 인원 기사 10), 합계 보존
    (['call_script oso_op_clear 0', f'party_add_members {SH} :l46 30', f'party_get_num_companions :l47 {SH}', 'call_script oso_op_defaults 0', *setr, 'call_script oso_op_form 0',
      f'troop_get_slot :l48 {PST} 0', 'party_get_num_companions :l49 :l48', f'party_get_num_companions :l50 {SH}', 'val_add :l50 :l49'], ['gt :l48 0', 'eq :l49 10', 'eq :l50 :l47']),
    # 3 요새 옆: 부상 4명 교대, 합계·부상 보존
    (['party_wound_members :l48 :l46 4', f'call_script oso_wounded {SH} :l46', 'assign :l51 reg0', f'party_relocate_near_party :l48 {SH} 1', 'call_script oso_op_near 0',
      'call_script oso_wounded :l48 :l46', 'assign :l52 reg0', f'call_script oso_wounded {SH} :l46', 'store_sub :l53 reg0 :l51',
      'party_get_num_companions :l49 :l48', f'party_get_num_companions :l50 {SH}', 'val_add :l50 :l49', 'assign reg14 :l52', 'assign reg15 :l53'],
     ['eq :l52 0', 'eq :l53 4', 'eq :l49 10', 'eq :l50 :l47']),
    # 4 기본 인원을 6으로: 넘는 4명 반납, 5 다시 10: 보충
    ([f'troop_set_slot {PST} 202 6', f'troop_set_slot {PST} 1 6', 'call_script oso_op_near 0', 'party_get_num_companions :l49 :l48', f'party_get_num_companions :l50 {SH}', 'val_add :l50 :l49'],
     ['eq :l49 6', 'eq :l50 :l47']),
    ([*setr, 'call_script oso_op_near 0', 'party_get_num_companions :l49 :l48'], ['eq :l49 10']),
    # 6 전멸 → 재편성 대기(구성 유지), 7 자동 출동
    (['remove_party :l48', 'call_script oso_op_tick', f'troop_get_slot :l54 {PST} 8', f'troop_get_slot :l55 {PST} 202', f'troop_get_slot :l48 {PST} 0'], ['eq :l54 4', 'eq :l55 10', 'eq :l48 0']),
    (['call_script oso_op_tick', f'troop_get_slot :l48 {PST} 0', f'troop_get_slot :l54 {PST} 8', 'party_get_num_companions :l49 :l48'], ['gt :l48 0', 'eq :l54 1', 'eq :l49 10']),
    # 8 운영비 부족 → 부름, 도착 → 운영비 대기, 9 다음 정산에서 풀림 → 출동
    (['call_script oso_upkeep', 'assign oso_funds reg0', 'call_script oso_settle', f'troop_get_slot :l54 {PST} 8', 'assign :l56 oso_funds', 'call_script oso_op_home 0',
      f'troop_get_slot :l55 {PST} 8', f'troop_get_slot :l57 {PST} 202', 'assign reg14 :l54', 'assign reg15 :l56'], ['eq :l54 6', 'eq :l55 5', 'eq :l56 0', 'eq :l57 10']),
    (['assign oso_funds 1000000', 'call_script oso_settle', f'troop_get_slot :l54 {PST} 8', 'call_script oso_op_tick', f'troop_get_slot :l55 {PST} 8'], ['eq :l54 4', 'eq :l55 1']),
    # 10 세력 추적·약탈군 목표: 요새 옆 적
    ([f'troop_get_slot :l48 {PST} 0', f'spawn_around_party {SH} pt_looters', 'assign :l58 reg0', 'party_set_faction :l58 fac_outlaws', f'troop_set_slot {PST} 3 3',
      f'troop_set_slot {PST} 5 30', 'call_script oso_op_find 0', 'assign :l59 reg0', f'troop_set_slot {PST} 3 1', f'troop_set_slot {PST} 6 fac_outlaws',
      'call_script oso_op_find 0', 'assign :l60 reg0', 'remove_party :l58', f'troop_set_slot {PST} 3 0', 'assign reg14 :l59', 'assign reg15 :l60'], ['gt :l59 0', 'gt :l60 0']),
    # 11 완전 해산: 파티·구성 지움, 합계 보존
    ([f'troop_set_slot {PST} 8 3', 'call_script oso_op_home 0', f'troop_get_slot :l54 {PST} 0', f'troop_get_slot :l55 {PST} 200', f'troop_get_slot :l56 {PST} 1', f'party_get_num_companions :l57 {SH}',
      'val_sub :l57 :l47', 'assign reg14 :l57'], ['eq :l54 0', 'eq :l55 0', 'eq :l56 0']),
    # 12 정비: 전멸하면 3일 뒤로, 13 후퇴: 옆에 강한 적 → 상태 7, 14 대피 → 재편성 대기, 병력 합계 보존, 15 적이 사라지면 출동
    ([*setr, 'assign oso_c_op_rest 3', 'call_script oso_op_form 0', f'troop_get_slot :l48 {PST} 0', 'remove_party :l48', 'call_script oso_op_tick', f'troop_get_slot :l54 {PST} 10',
      'store_current_hours :l55', 'val_sub :l54 :l55', f'troop_get_slot :l56 {PST} 0', 'call_script oso_op_tick', f'troop_get_slot :l57 {PST} 0', 'assign reg14 :l54'], ['eq :l54 72', 'eq :l56 0', 'eq :l57 0']),
    (['assign oso_c_op_avoid 150', 'call_script oso_op_form 0', f'troop_get_slot :l48 {PST} 0', f'spawn_around_party {SH} pt_looters', 'assign :l58 reg0', 'party_set_faction :l58 fac_outlaws',
      'party_add_members :l58 :l46 100', f'party_get_num_companions :l47 {SH}', 'val_add :l47 10', 'call_script oso_op_tick', f'troop_get_slot :l54 {PST} 8', 'assign reg14 :l54'], ['gt :l48 0', 'eq :l54 7']),
    ([f'party_relocate_near_party :l48 {SH} 1', 'call_script oso_op_tick', f'troop_get_slot :l54 {PST} 8', f'troop_get_slot :l55 {PST} 0', f'party_get_num_companions :l56 {SH}', 'assign reg14 :l54', 'assign reg15 :l56'],
     ['eq :l54 4', 'eq :l55 0', 'eq :l56 :l47']),
    (['call_script oso_op_tick', f'troop_get_slot :l55 {PST} 0', 'remove_party :l58', 'call_script oso_op_tick', f'troop_get_slot :l54 {PST} 8', f'troop_set_slot {PST} 8 3', 'call_script oso_op_home 0',
      'assign reg14 :l55', 'assign reg15 :l54'], ['eq :l55 0', 'eq :l54 1']),
    # 16 군세: 순찰대 10명 옆에 9명 부대 하나면 맞섬, 같은 자리에 하나 더면 무리 전투력이 두 배라 후퇴. 17 뒷정리
    ([*setr, 'assign oso_c_op_avoid 100', 'call_script oso_op_form 0', f'troop_get_slot :l48 {PST} 0', 'call_script oso_op_power :l48', 'assign :l59 reg0',
      f'spawn_around_party {SH} pt_looters', 'assign :l58 reg0', 'party_set_faction :l58 fac_outlaws', 'party_clear :l58', 'party_add_members :l58 :l46 9',
      'call_script oso_op_group :l58', 'assign :l60 reg0', 'call_script oso_op_threat :l48 :l59', 'assign :l54 reg0',
      f'spawn_around_party :l58 pt_looters', 'assign :l65 reg0', 'party_set_faction :l65 fac_outlaws', 'party_clear :l65', 'party_add_members :l65 :l46 9',
      'call_script oso_op_group :l58', 'store_mul :l66 :l60 2', 'val_sub :l66 reg0', 'call_script oso_op_threat :l48 :l59', 'assign :l55 reg0',
      'assign reg14 :l66', 'store_mul reg15 :l54 10', 'val_add reg15 :l55'], ['eq :l66 0', 'eq :l54 0', 'eq :l55 1']),
    (['remove_party :l58', 'remove_party :l65', f'troop_set_slot {PST} 8 3', 'call_script oso_op_home 0', f'troop_get_slot :l54 {PST} 0',
      'assign oso_c_op_rest :l63', 'assign oso_c_op_avoid :l64'], ['eq :l54 0']),
]

GM, MAXL = 'trp_mercenary_swordsman', 'trp_mercenary_armcrossbow'
T13 = [
    # 1 부상 5명 중 3명 해산 → 부상 2명 남음, 2 전부 해산
    (['assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_funds 100000', 'call_script oso_validate 1', 'assign :l40 reg4',
      f'call_script oso_dismiss :l40 -1', f'party_add_members {SH} :l40 20', f'party_wound_members {SH} :l40 5', f'party_get_num_companions :l41 {SH}',
      'call_script oso_dismiss :l40 3', f'call_script oso_wounded {SH} :l40', 'assign :l42 reg0', f'call_script oso_healthy {SH} :l40', 'assign :l43 reg0',
      f'party_get_num_companions :l44 {SH}', 'val_sub :l41 :l44'], ['eq :l42 2', 'eq :l43 15', 'eq :l41 3', 'eq oso_funds 100000']),
    (['call_script oso_dismiss :l40 -1', f'call_script oso_healthy {SH} :l40', 'assign :l43 reg0', f'call_script oso_wounded {SH} :l40', 'val_add :l43 reg0'], ['eq :l43 0']),
    # 3·4 인원순·병과순: 합계 보존, 첫 스택과 끝 스택 비교
    ([f'party_get_num_companions :l41 {SH}', 'call_script oso_sort_garrison 1', f'party_get_num_companion_stacks :l45 {SH}', 'val_sub :l45 1',
      f'party_stack_get_size :l46 {SH} 0', f'party_stack_get_size :l47 {SH} :l45', f'party_get_num_companions :l44 {SH}'], ['ge :l46 :l47', 'eq :l41 :l44']),
    (['call_script oso_sort_garrison 2', f'party_stack_get_troop_id :l48 {SH} 0', 'troop_get_class :l49 :l48', f'party_stack_get_troop_id :l50 {SH} :l45', 'troop_get_class :l51 :l50',
      f'party_get_num_companions :l44 {SH}', 'assign reg14 :l49', 'assign reg15 :l51'], ['eq :l49 2', 'eq :l51 1', 'eq :l41 :l44']),
    # 5 훈련비: 궁병 대상 = 건강한 석궁병 수, 100명당 20 → 올림
    (['assign oso_train_target 3', 'assign oso_train_minlv 0', 'assign :l52 oso_c_training_fee', 'assign oso_c_training_fee 20', 'call_script oso_train_cost', 'assign :l53 reg0', 'assign :l54 reg1',
      f'call_script oso_healthy {SH} {MAXL}', 'assign :l55 reg0', 'store_mul :l56 :l55 20', 'val_add :l56 99', 'val_div :l56 100', 'assign reg14 :l54', 'assign reg15 :l53'],
     ['eq :l54 :l55', 'eq :l53 :l56', 'gt :l53 0']),
    # 6 훈련: 차감, 인원 보존  7 자금 부족: 차감 없음
    (['assign oso_lv_training 1', 'assign oso_funds 1000', 'call_script oso_train', 'store_sub :l57 1000 oso_funds', f'party_get_num_companions :l44 {SH}'], ['eq :l57 :l53', 'eq :l41 :l44']),
    (['assign oso_funds 1', 'call_script oso_train'], ['eq oso_funds 1']),
    # 8 최소 레벨 63: 대상 0명, 비용 0, 훈련해도 병력 그대로(스택을 뺐다 넣음)
    (['assign oso_train_target 0', 'assign oso_train_minlv 63', 'call_script oso_train_cost', 'assign :l54 reg1', 'call_script oso_train', f'party_get_num_companions :l44 {SH}',
      f'call_script oso_healthy {SH} {GM}', 'assign reg14 reg0', 'assign oso_train_minlv 0', 'assign oso_c_training_fee :l52', 'assign oso_funds 1000000'],
     ['eq :l54 0', 'eq :l41 :l44']),
]

T15 = [
    # 1 하사관 10명(부상 3) 중 4명 승급: 하사관 건강 -4, 부상 그대로, 기사 +4, 비용 차액 x 4, 합계 보존
    (['assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'call_script oso_validate 0', 'assign :l40 reg1', 'assign :l41 reg2', f'party_add_members {SH} :l41 10',
      f'party_wound_members {SH} :l41 3', 'assign oso_pm_party 1', 'assign oso_funds 10000000', f'call_script oso_wounded {SH} :l41', 'assign :l42 reg0', f'call_script oso_healthy {SH} :l41', 'assign :l43 reg0',
      f'call_script oso_healthy {SH} :l40', 'assign :l44 reg0', f'party_get_num_companions :l45 {SH}', 'call_script oso_squire_plan', 'store_mul :l46 reg33 4', 'call_script oso_squire_do 4',
      f'call_script oso_wounded {SH} :l41', 'val_sub :l42 reg0', f'call_script oso_healthy {SH} :l41', 'val_sub :l43 reg0', f'call_script oso_healthy {SH} :l40', 'store_sub :l44 reg0 :l44',
      f'party_get_num_companions :l47 {SH}', 'store_sub :l48 10000000 oso_funds', 'assign reg14 :l42', 'assign reg15 :l48'], ['eq :l42 0', 'eq :l43 4', 'eq :l44 4', 'eq :l45 :l47', 'eq :l46 :l48', 'gt :l48 4']),
    # 2 자금 부족이면 무변경
    (['assign oso_funds 0', 'call_script oso_squire_do 4', f'party_get_num_companions :l47 {SH}', f'call_script oso_healthy {SH} :l41'], ['eq oso_funds 0', 'eq :l45 :l47']),
    # 3 자동 보충: 목표까지 5명, 비용 정확  4 하루 최대  5 남겨 둘 자금  6 꺼짐
    (['assign oso_lv_barracks 5', 'assign oso_ar_on 1', 'store_add oso_ar_target :l45 5', 'assign oso_ar_day 20', 'assign oso_ar_min 1000', 'assign oso_funds 10000000', 'call_script oso_troop_wage :l41',
      'store_mul :l49 reg0 oso_c_rc_sergeant', 'call_script oso_auto_recruit', f'party_get_num_companions :l50 {SH}', 'val_sub :l50 :l45', 'store_sub :l51 10000000 oso_funds', 'store_mul :l52 :l49 5',
      'assign reg14 :l50', 'assign reg15 :l51'], ['eq :l50 5', 'eq :l51 :l52']),
    (['assign oso_ar_target 9999', 'assign oso_ar_day 3', 'call_script oso_auto_recruit', f'party_get_num_companions :l50 {SH}', 'val_sub :l50 :l45'], ['eq :l50 8']),
    (['assign oso_ar_day 50', 'store_mul oso_funds :l49 2', 'val_add oso_funds 1000', 'call_script oso_auto_recruit', f'party_get_num_companions :l50 {SH}', 'val_sub :l50 :l45', 'assign reg14 oso_funds'],
     ['eq :l50 10', 'eq oso_funds 1000']),
    (['assign oso_ar_on 0', 'assign oso_funds 10000000', 'call_script oso_auto_recruit', f'party_get_num_companions :l50 {SH}', 'val_sub :l50 :l45'], ['eq :l50 10']),
    # 7 복귀 중 강한 적: 가까운 우호 도시로  8 적이 사라지면 다시 요새로  9 위협 거리 1이면 피하지 않음
    ([*ref_prep, f'troop_get_slot :l53 {PST} 13', f'troop_get_slot :l54 {ST} 97', f'troop_get_slot :l55 {PST} 8', 'assign reg14 :l53', 'assign reg15 :l54'], ['gt :l53 0', 'eq :l53 :l54', 'eq :l55 2']),
    ([*ref_clear, f'troop_get_slot :l55 {PST} 0', 'call_script oso_op_tick', f'troop_get_slot :l53 {PST} 13', 'assign reg14 :l53'], ['eq :l53 0', 'party_is_active :l55']),
    ([f'call_script oso_op_clear 0', 'remove_party :l55', 'assign :l56 oso_c_op_threat', 'assign oso_c_op_threat 1', *ref_prep, f'troop_get_slot :l53 {PST} 13', 'assign oso_c_op_threat :l56', *ref_clear, 'remove_party :l2',
      'call_script oso_op_clear 0', 'assign reg14 :l53', 'assign reg15 :l10'], ['eq :l53 0']),
]

UT = 'trp_find_item_cheat'   # UIS 슬롯: sel 208, qty 209, res 216, imod 228, lock 229, disc 337, funds 383, pay 384, cap 385
uset = lambda **k: [f'troop_set_slot {UT} {dict(sel=208, qty=209, res=216, imod=228, lock=229, disc=337, funds=383, pay=384, cap=385, cat=200, uniq=203, hasq=207)[n]} {v}' for n, v in k.items()]  # noqa: E731
T16 = [
    # 1 기사단 자금으로 빵 2개: 소지금 그대로, 자금·장부 차감  2 자금 부족이면 무변경  3 소지금으로
    (['assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_funds 100000', 'store_add :l40 itm_bread 1', *uset(sel=':l40', qty=2, imod=0, disc=0, pay=1, lock=2),
      'store_troop_gold :l41 trp_player', 'assign :l42 oso_wk_out', 'call_script uis_price itm_bread 0', 'store_mul :l43 reg0 2', 'store_item_kind_count :l44 itm_bread trp_player', 'call_script uis_buy',
      'store_item_kind_count :l45 itm_bread trp_player', 'val_sub :l45 :l44', 'store_troop_gold :l46 trp_player', 'store_sub :l47 100000 oso_funds', 'store_sub :l48 oso_wk_out :l42', 'assign reg14 :l47', 'assign reg15 :l45'],
     ['eq :l45 2', 'eq :l46 :l41', 'eq :l47 :l43', 'eq :l48 :l43']),
    (['assign oso_funds 0', 'call_script uis_buy', f'troop_get_slot :l49 {UT} 216', 'store_troop_gold :l46 trp_player'], ['eq oso_funds 0', 'eq :l46 :l41', 'eq :l49 2']),
    (['assign oso_funds 777', *uset(pay=0), 'call_script uis_buy', 'store_troop_gold :l46 trp_player', 'store_sub :l46 :l41 :l46'], ['eq oso_funds 777', 'eq :l46 :l43']),
    # 4 말 값 상한: 3000이면 일부, 0이면 전부
    ([*uset(lock=1, cap=0, cat=0, uniq=0, hasq=0), 'call_script uis_count', 'assign :l50 reg0', *uset(cap=3000), 'call_script uis_count', 'assign :l51 reg0', *uset(lock=0, cap=0, sel=0, res=0),
      'assign reg14 :l50', 'assign reg15 :l51'], ['gt :l51 0', 'gt :l50 :l51']),
    # 5 담당자: 첫 동료의 훈련 스킬 x 5  6 없음이면 0
    (['party_get_num_companion_stacks :l52 p_main_party', 'assign :l53 0', 'try_for_range :l54 0 :l52', 'party_stack_get_troop_id :l55 p_main_party :l54', 'eq :l53 0', 'troop_is_hero :l55',
      '!eq :l55 trp_player', 'troop_slot_eq :l55 2 5', 'assign :l53 :l55', 'end_try', 'assign oso_tr_npc :l53', 'call_script oso_trainer', 'store_mul :l56 reg1 5', 'assign :l57 reg0', 'assign :l58 reg2',
      'assign reg14 :l57', 'assign reg15 :l53'], ['gt :l53 0', 'eq :l56 :l57', 'eq :l58 1']),
    (['assign oso_tr_npc 0', 'call_script oso_trainer', 'assign :l57 reg0'], ['eq :l57 0']),
    # 7 병과 가중치
    (['call_script oso_op_weight trp_phoenix_knight 100', 'assign :l57 reg0', 'troop_get_class :l58 trp_phoenix_knight', 'assign :l59 100', 'try_begin', 'eq :l58 2', 'assign :l59 130', 'end_try',
      'call_script oso_op_weight trp_mercenary_armcrossbow 100', 'assign :l60 reg0', 'assign reg14 :l57', 'assign reg15 :l60'], ['eq :l57 :l59', 'eq :l60 110']),
    # 8 구출 병력 30명, 남은 자리 5명: 주둔군은 한도까지, 나머지는 순찰대에, 합계 보존  9 뒷정리
    (['call_script oso_validate 0', 'assign :l40 reg1', 'assign oso_lv_barracks 1', 'assign oso_lv_command 3', 'assign oso_funds 1000000', 'call_script oso_op_clear 0', f'party_add_members {SH} :l40 30',
      'call_script oso_op_defaults 0', f'troop_set_slot {PST} 200 1', f'troop_set_slot {PST} 201 :l40', f'troop_set_slot {PST} 202 10', f'troop_set_slot {PST} 1 10', 'call_script oso_op_form 0',
      f'troop_get_slot :l41 {PST} 0', 'party_add_members :l41 trp_rav_recruit 30', 'party_wound_members :l41 trp_rav_recruit 8', f'party_get_num_companions :l42 {SH}', 'assign :l43 oso_c_barracks_limit1',
      'store_add oso_c_barracks_limit1 :l42 5', f'troop_set_slot {PST} 8 2', 'call_script oso_op_home 0', f'party_get_num_companions :l44 {SH}', 'party_get_num_companions :l45 :l41', 'val_sub :l44 :l42',
      'call_script oso_wounded :l41 trp_rav_recruit', 'assign :l46 reg0', 'assign reg14 :l44', 'assign reg15 :l45'], ['eq :l44 5', 'eq :l45 35', 'eq :l46 3']),
    (['assign oso_c_barracks_limit1 100000', f'troop_set_slot {PST} 8 2', 'call_script oso_op_home 0', 'party_get_num_companions :l45 :l41', 'assign oso_c_barracks_limit1 :l43', f'troop_set_slot {PST} 8 3',
      'call_script oso_op_home 0', f'troop_get_slot :l46 {PST} 0', 'assign reg14 :l45'], ['eq :l45 10', 'eq :l46 0']),
]

XSTATE = [f'troop_get_slot reg11 {PST} 8', f'troop_get_slot reg12 {PST} 3', f'troop_get_slot :l20 {PST} 16', f'troop_get_slot :l21 {PST} 0', 'assign reg13 -1', 'assign reg15 0', 'str_clear 11',
          'try_begin', 'gt :l20 0', 'str_store_party_name 11 :l20', 'try_begin', 'gt :l21 0', 'party_is_active :l21', 'store_distance_to_party_from_party reg13 :l21 :l20', 'end_try', 'end_try',
          'try_begin', 'gt :l21 0', 'party_is_active :l21', 'party_get_num_companions reg15 :l21', 'end_try', f'troop_get_slot reg14 {PST} 15', 'store_current_hours :l22', 'val_sub reg14 :l22', 'display_message qstr_oso5_xp']
OPREP = ['call_script oso_op_faction', 'assign :l39 reg0', 'set_relation :l39 fac_kingdom_1 -40', 'set_relation :l39 fac_kingdom_2 -40', 'call_script oso_validate 0', 'assign :l40 reg1', 'assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_funds 1000000', 'assign oso_lv_barracks 5', 'assign oso_lv_command 3',
         'call_script oso_op_clear 0', f'party_add_members {SH} :l40 60', 'call_script oso_op_defaults 0', f'troop_set_slot {PST} 200 1', f'troop_set_slot {PST} 201 :l40', f'troop_set_slot {PST} 202 60', f'troop_set_slot {PST} 1 60',
         f'troop_set_slot {PST} 16 0', f'troop_set_slot {PST} 14 0', 'call_script oso_op_form 0']
T17 = [
    # 1 무기고 목록: 상한별로 늘어남
    (['assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', *uset(lock=3, cap=2000, cat=0, uniq=0, hasq=0), 'call_script uis_count', 'assign :l40 reg0', *uset(cap=8000), 'call_script uis_count',
      'assign :l41 reg0', *uset(cap=0), 'call_script uis_count', 'assign :l42 reg0', *uset(lock=0, sel=0, res=0), 'assign reg14 :l40', 'assign reg15 :l42'], ['gt :l40 0', 'gt :l41 :l40', 'gt :l42 :l41']),
    # 2 재고: 창고1을 비우고 칼 2·말 1. 집계  3 무기 팔기: 값 x 20%  4 말은 남음
    ([f'troop_clear_inventory {ST}', 'assign oso_lv_storage 1', f'troop_add_item {ST} itm_sword_medieval_a 0', f'troop_add_item {ST} itm_sword_medieval_a 0', f'troop_add_item {ST} itm_sumpter_horse 0',
      'call_script oso_stock_count', f'troop_get_slot :l43 {ST} 890', f'troop_get_slot :l44 {ST} 896', 'assign reg14 :l43', 'assign reg15 :l44'], ['eq :l43 2', 'eq :l44 1']),
    (['assign oso_funds 100', 'store_item_value :l45 itm_sword_medieval_a', 'val_mul :l45 20', 'val_div :l45 100', 'val_mul :l45 2', 'call_script oso_stock_sell 0', 'assign :l46 reg0', 'store_sub :l47 oso_funds 100',
      'assign reg14 :l47', 'assign reg15 :l45'], ['eq :l46 2', 'eq :l47 :l45', 'gt :l47 0']),
    (['call_script oso_stock_count', f'troop_get_slot :l43 {ST} 890', f'troop_get_slot :l44 {ST} 896'], ['eq :l43 0', 'eq :l44 1']),
    # 5 넣기: 소지품의 말 전부(장비 칸 제외)가 창고로, 개수 보존
    (['troop_add_item trp_player itm_sumpter_horse 0', 'call_script oso_stock_put 2', 'assign :l48 reg0', 'assign :l49 reg1', 'call_script oso_stock_count', f'troop_get_slot :l44 {ST} 896', 'store_add :l50 :l48 1',
      'assign reg14 :l48', 'assign reg15 :l49'], ['gt :l48 0', 'eq :l44 :l50']),
    # 6 남은 양: 반쯤 먹은 빵의 판매가가 줄어듦
    ([f'troop_clear_inventory {ST}', f'troop_add_item {ST} itm_bread 0', 'assign :l51 -1', 'try_for_range :l52 10 106', f'troop_get_inventory_slot :l53 {ST} :l52', 'eq :l53 itm_bread', 'assign :l51 :l52', 'end_try',
      f'call_script oso_stock_price {ST} :l51', 'assign :l54 reg0', f'troop_inventory_slot_get_item_max_amount :l55 {ST} :l51', 'val_div :l55 2', f'troop_inventory_slot_set_item_amount {ST} :l51 :l55',
      f'call_script oso_stock_price {ST} :l51', 'assign :l56 reg0', 'assign reg14 :l54', 'assign reg15 :l56', f'troop_clear_inventory {ST}'], ['gt :l51 0', 'gt :l54 :l56', 'gt :l56 0']),
    # 7 원정: 적 도시·성을 잡고 그 주변으로  8 다음 목표는 다른 곳  9 기간이 지나면 복귀, 임무는 순찰로
    ([*OPREP, 'call_script oso_op_xset 0 0', 'assign :l57 reg0', 'call_script oso_op_set_ai 0', f'troop_get_slot :l58 {PST} 16', f'troop_get_slot :l59 {PST} 0', 'call_script oso_op_xover 0', 'assign :l60 reg0',
      'get_party_ai_object :l63 :l59', 'assign reg14 :l58', 'assign reg15 :l63'], ['eq :l57 1', 'is_between :l58 p_town_1 p_village_1', 'eq :l63 :l58', 'eq :l60 0']),
    (['call_script oso_op_xset 0 1', f'troop_get_slot :l63 {PST} 16', 'assign reg14 :l63'], ['!eq :l63 :l58', 'is_between :l63 p_town_1 p_village_1']),
    (['store_current_hours :l64', f'troop_set_slot {PST} 15 :l64', f'party_relocate_near_party :l59 {SH} 8', 'call_script oso_op_tick', f'troop_get_slot :l63 {PST} 8', f'troop_get_slot :l65 {PST} 3',
      f'troop_set_slot {PST} 8 3', 'call_script oso_op_home 0', 'assign reg14 :l63', 'assign reg15 :l65'], ['eq :l63 2', 'eq :l65 0']),
    # 10 부대 하사관 → 기사 3명
    (['call_script oso_validate 0', 'assign :l40 reg1', 'assign :l41 reg2', 'party_add_members p_main_party :l41 5', 'assign oso_pm_party 0', 'assign oso_funds 1000000', 'call_script oso_healthy p_main_party :l41', 'assign :l42 reg0',
      'call_script oso_healthy p_main_party :l40', 'assign :l43 reg0', 'call_script oso_squire_plan', 'store_mul :l44 reg33 3', 'call_script oso_squire_do 3', 'call_script oso_healthy p_main_party :l41', 'val_sub :l42 reg0',
      'call_script oso_healthy p_main_party :l40', 'store_sub :l43 reg0 :l43', 'store_sub :l45 1000000 oso_funds'], ['eq :l42 3', 'eq :l43 3', 'eq :l45 :l44']),
]
# 저장·재로드: P13~P17 값. 슬롯은 순찰대 3 기록(PST 40~56)
SV = dict(oso_train_minlv=7, oso_ar_on=1, oso_ar_target=444, oso_ar_day=3, oso_ar_min=1234, oso_lv_armory=2, oso_funds=54321, oso_train_target=2, oso_lv_storage=2)
SVS = {50: 3333, 51: 2222, 52: 2, 53: 0, 54: 11, 55: 4444, 56: 45, 53 + 0: 45}
sset = [*[f'assign {k} {v}' for k, v in SV.items()], *[f'troop_set_slot {PST} {k} {v}' for k, v in SVS.items()], f'troop_set_slot {ST} 466 3', 'assign oso_tr_npc 0',
        'party_get_num_companion_stacks :l0 p_main_party', 'try_for_range :l1 0 :l0', 'party_stack_get_troop_id :l2 p_main_party :l1', 'troop_slot_eq :l2 2 5', 'assign oso_tr_npc :l2', 'end_try',
        f'troop_set_slot {ST} 99 oso_tr_npc', f'troop_clear_inventory {ST}', f'troop_add_item {ST} itm_sword_medieval_a 0', f'troop_add_item {ST} itm_sumpter_horse 0'] + day_state
sget = [([], [f'eq {k} {v}']) for k, v in SV.items()] + [([], [f'troop_slot_eq {PST} {k} {v}']) for k, v in SVS.items()] + [([], [f'troop_slot_eq {ST} 466 3'])] + \
       [([], ['gt oso_tr_npc 0', f'troop_slot_eq {ST} 99 oso_tr_npc']), (['call_script oso_stock_count'], [f'troop_slot_eq {ST} 890 1', f'troop_slot_eq {ST} 896 1']),
        ([], ['eq oso_version 4', 'eq oso_c_op_xdays 7', 'eq oso_c_armory_cap1 2000', 'eq oso_c_storage_sell 20', 'eq oso_c_op_cav 130', 'eq oso_c_stable_cap 3000'])]
# 담당자 보너스 실측: 주둔군을 비우고 신병 200명에 하루 훈련을 20번씩, 승급 인원 합계를 비교
def trn_sum(reg):
    return [f'assign {reg} 0', 'try_for_range :l8 0 20', f'party_clear {SH}', f'party_add_members {SH} trp_rav_recruit 200', 'call_script oso_train', f'call_script oso_healthy {SH} trp_rav_recruit',
            f'store_sub :l9 200 reg0', f'val_add {reg} :l9', 'end_try']


trn = ['assign oso_lv_training 5', 'assign oso_suspended 0', 'assign oso_train_target 0', 'assign oso_train_minlv 0', 'assign oso_tr_npc 0', 'assign :l0 oso_c_training_xp', 'assign oso_c_training_xp 600', *trn_sum(':l1'),
       'party_get_num_companion_stacks :l2 p_main_party', 'assign :l3 0', 'try_for_range :l4 0 :l2', 'party_stack_get_troop_id :l5 p_main_party :l4', 'troop_slot_eq :l5 2 5',
       'assign :l10 oso_tr_npc', 'assign oso_tr_npc :l5', 'call_script oso_trainer', 'try_begin', 'gt reg1 :l3', 'assign :l3 reg1', 'else_try_begin', 'assign oso_tr_npc :l10', 'end_try', 'end_try', *trn_sum(':l7'),
       'assign oso_c_training_xp :l0', 'call_script oso_trainer', 'assign reg13 reg0', 'assign reg11 :l1', 'assign reg12 :l7', 'display_message qstr_oso5_trn']

# ---- P18: 단위 시험만 있던 항목의 엔진 안 판정. 주둔군을 비우는 항목이 있어 다른 판정보다 마지막에, 저장하지 않는 세션에서
R2 = 'p_temp_casualties_2'
one = [f'troop_set_slot {PST} 200 1', f'troop_set_slot {PST} 201 :l40', f'troop_set_slot {PST} 202 10', f'troop_set_slot {PST} 1 10']
wiped = ['call_script oso_op_form 0', f'troop_get_slot :l42 {PST} 0', 'assign :l45 0', 'try_begin', 'gt :l42 0', 'assign :l45 1', 'remove_party :l42', 'end_try', 'call_script oso_op_tick',
         f'troop_get_slot :l43 {PST} 10', 'store_current_hours :l44', 'val_sub :l43 :l44', f'troop_get_slot :l46 {PST} 0', 'assign reg14 :l43', 'assign reg15 :l45']
ref_castle = [x.replace('p_town_1 p_castle_1', 'p_castle_1 p_village_1') for x in ref_prep]


def fill(n):
    return [f'party_clear {SH}', f'party_add_members {SH} :l40 {n}']


def tr_class(t, c):
    """훈련 대상 t(병과 c): 승급할 수 있는 보병·궁병·기병 100명씩 가운데 c만 줄어야 한다."""
    k, o = f':l{50 + c}', [f':l{50 + x}' for x in range(3) if x != c]
    return ([f'party_clear {SH}', 'assign :l50 -1', 'assign :l51 -1', 'assign :l52 -1', 'try_for_range :l53 trp_rav_recruit trp_dshar_tribesman', '!troop_is_hero :l53',
             'troop_get_upgrade_troop :l54 :l53 0', 'gt :l54 0', 'troop_get_class :l55 :l53',
             *[x for j in range(3) for x in ('try_begin', f'eq :l55 {j}', f'assign :l{50 + j} :l53', 'end_try')], 'end_try',
             *[f'party_add_members {SH} :l{50 + j} 100' for j in range(3)],
             'assign :l56 oso_c_training_xp', 'assign oso_c_training_xp 1500', 'assign oso_lv_training 5', f'assign oso_train_target {t}', 'assign oso_train_minlv 0', 'assign oso_tr_npc 0', 'call_script oso_train',
             'assign oso_c_training_xp :l56', 'assign oso_train_target 0', f'call_script oso_healthy {SH} {k}', 'assign :l57 reg0', f'call_script oso_healthy {SH} {o[0]}', 'assign :l58 reg0',
             f'call_script oso_healthy {SH} {o[1]}', 'assign :l59 reg0', f'party_get_num_companions :l60 {SH}', 'assign reg14 :l57', 'store_add reg15 :l58 :l59'],
            ['!ge :l57 100', 'eq :l58 100', 'eq :l59 100', 'eq :l60 300'])


T18 = [
    # 1 기본 인원 25개 병종 → 20개까지, 2 600명 → 500명까지
    (['assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_funds 1000000', 'assign oso_lv_barracks 5', 'assign oso_lv_command 3', 'assign oso_c_op_rest 3', 'assign oso_c_op_avoid 150', 'assign oso_c_training_fee 0',
      'call_script oso_validate 0', 'assign :l40 reg1', 'assign :l41 reg2', 'call_script oso_op_clear 0', f'party_clear {R2}', 'assign :l42 0',
      'try_for_range :l43 trp_rav_recruit trp_dshar_djaha', '!ge :l42 25', '!troop_is_hero :l43', f'party_add_members {R2} :l43 10', 'val_add :l42 1', 'end_try',
      f'call_script oso_op_save 0 {R2}', 'assign reg14 reg0', 'assign reg15 :l42'], ['eq :l42 25', 'eq reg14 200', 'eq reg1 1', f'troop_slot_eq {PST} 200 20', f'troop_slot_eq {PST} 1 200']),
    ([f'party_clear {R2}', f'party_add_members {R2} :l40 600', f'call_script oso_op_save 0 {R2}', f'party_clear {R2}', 'assign reg14 reg0'], ['eq reg14 500', 'eq reg1 1', f'troop_slot_eq {PST} 200 1', f'troop_slot_eq {PST} 202 500']),
    # 3 P11 세이브: 파티만 있고 기본 인원이 없으면 지금 병력이 기본 인원
    (['call_script oso_op_clear 0', f'spawn_around_party {SH} pt_oso_patrol', 'assign :l42 reg0', 'party_add_members :l42 :l40 7', f'troop_set_slot {PST} 0 :l42', f'troop_set_slot {PST} 8 1', 'call_script oso_op_defaults 0'],
     [f'troop_slot_eq {PST} 200 1', f'troop_slot_eq {PST} 201 :l40', f'troop_slot_eq {PST} 202 7', f'troop_slot_eq {PST} 1 7']),
    # 4~7 연속 전멸: 3일, 6일, 12일, 12일
    (['remove_party :l42', 'call_script oso_op_clear 0', f'party_add_members {SH} :l40 60', 'call_script oso_op_defaults 0', *one, *wiped], ['eq :l45 1', 'eq :l43 72', 'eq :l46 0']),
    (wiped, ['eq :l45 1', 'eq :l43 144', 'eq :l46 0']), (wiped, ['eq :l45 1', 'eq :l43 288', 'eq :l46 0']), (wiped, ['eq :l45 1', 'eq :l43 288', 'eq :l46 0']),
    # 8 성으로 대피, 9 그 성이 포위되면 고르지 않음, 10 포위가 풀리면 다시
    (['call_script oso_op_clear 0', *ref_castle, f'troop_get_slot :l42 {PST} 13', f'troop_get_slot :l43 {ST} 97', 'assign reg14 :l42', 'assign reg15 :l43'], ['gt :l43 0', 'eq :l42 :l43']),
    (['party_set_slot :l43 54 p_main_party', 'call_script oso_op_tick', f'troop_get_slot :l42 {PST} 13', 'party_set_slot :l43 54 -1', 'assign reg14 :l42'], ['!eq :l42 :l43']),
    (['call_script oso_op_tick', f'troop_get_slot :l42 {PST} 13', 'assign reg14 :l42'], ['eq :l42 :l43']),
    # 11 정지 중 자동 보충 없음
    ([*ref_clear, f'troop_get_slot :l42 {PST} 0', 'try_begin', 'gt :l42 0', 'remove_party :l42', 'end_try', 'call_script oso_op_clear 0', 'assign oso_suspended 1', 'assign oso_ar_on 1', 'assign oso_ar_target 9999', 'assign oso_ar_day 20',
      'assign oso_ar_min 0', 'assign oso_funds 1000000', f'party_get_num_companions :l42 {SH}', 'call_script oso_auto_recruit', f'party_get_num_companions :l43 {SH}', 'assign oso_ar_on 0', 'assign oso_suspended 0'],
     ['eq :l42 :l43', 'eq oso_funds 1000000']),
    # 12 주둔군 하사관 변환(명성만) 4명, 13 주둔군 기사 변환(보석 1개)
    (['call_script oso_validate 1', 'assign :l38 reg4', 'assign :l39 reg5', f'party_add_members {SH} :l39 10', 'troop_get_slot :l42 trp_player 156', 'troop_set_slot trp_player 156 0', 'troop_get_slot :l43 trp_player 7',
      'troop_set_slot trp_player 7 100000', 'assign oso_pm_party 1', 'assign oso_pm_row 1', 'assign oso_pm_mode 1', 'assign oso_pm_qty 4', 'call_script oso_convert_plan', 'store_mul :l44 reg33 4',
      f'call_script oso_healthy {SH} :l41', 'assign :l45 reg0', f'call_script oso_healthy {SH} :l39', 'assign :l46 reg0', 'call_script oso_convert_do', f'call_script oso_healthy {SH} :l41', 'store_sub :l45 reg0 :l45',
      f'call_script oso_healthy {SH} :l39', 'val_sub :l46 reg0', 'troop_get_slot :l47 trp_player 156', 'assign reg14 :l45', 'assign reg15 :l47'], ['eq :l45 4', 'eq :l46 4', 'eq :l47 :l44', 'gt :l44 0']),
    (['troop_set_slot trp_player 156 0', 'call_script qgp_give 3', f'party_add_members {SH} :l38 20', 'assign oso_lv_school 0', 'assign oso_pm_row 0', 'assign oso_pm_mode 0', 'assign oso_pm_qty 1', 'call_script oso_convert_plan',
      'assign :l44 reg34', 'assign oso_pm_qty :l44', 'call_script qgp_count', 'assign :l48 reg0', f'call_script oso_healthy {SH} :l40', 'assign :l45 reg0', 'call_script oso_convert_do', f'call_script oso_healthy {SH} :l40',
      'store_sub :l45 reg0 :l45', 'call_script qgp_count', 'val_sub :l48 reg0', 'troop_get_slot :l47 trp_player 156', 'troop_set_slot trp_player 156 :l42', 'troop_set_slot trp_player 7 :l43', 'assign reg14 :l45', 'assign reg15 :l48'],
     ['eq :l45 :l44', 'eq :l48 1', 'eq :l47 0', 'gt :l44 1']),
    # 14 주둔군 원본 계열 승급 4명
    (['call_script oso_validate 1', 'call_script oso_lines reg1', f'troop_get_slot :l42 {ST} 261', f'troop_get_slot :l43 {ST} 262', f'party_add_members {SH} :l42 10', 'call_script oso_upgrade_cost :l42', 'store_mul :l44 reg0 4',
      'assign oso_funds 1000000', f'call_script oso_healthy {SH} :l42', 'assign :l45 reg0', f'call_script oso_healthy {SH} :l43', 'assign :l46 reg0', 'call_script oso_line_do 0 4', f'call_script oso_healthy {SH} :l42', 'val_sub :l45 reg0',
      f'call_script oso_healthy {SH} :l43', 'store_sub :l46 reg0 :l46', 'store_sub :l47 1000000 oso_funds', 'assign reg14 :l45', 'assign reg15 :l47'], ['eq :l45 4', 'eq :l46 4', 'eq :l47 :l44']),
    # 15~17 훈련 대상 보병·기병·궁병
    tr_class(1, 0), tr_class(2, 2), tr_class(3, 1),
    # 18 의무실 3등급: 부상 110명 중 30% 회복(매일 처리)
    ([*fill(200), f'party_wound_members {SH} :l40 110', 'assign oso_lv_infirmary 3', 'assign oso_lv_training 0', 'assign oso_ap_on 0', 'assign oso_ar_on 0', 'store_current_day :l42', 'store_sub oso_last_day :l42 1', 'call_script oso_daily',
      f'call_script oso_wounded {SH} :l40', 'assign :l43 reg0', 'store_mul :l44 oso_c_infirmary_heal 3', 'val_mul :l44 110', 'val_div :l44 100', 'store_sub :l45 110 :l43', 'assign oso_lv_infirmary 0', 'assign reg14 :l45', 'assign reg15 :l44'],
     ['eq :l45 :l44', 'gt :l45 0', 'eq oso_last_day :l42']),
    # 19 정지 중 교환 화면 한도: 연 때 420명, 450명이 되면 30명은 부대로  20 부대 자리가 없으면 요새에 남김
    (['party_get_num_companion_stacks :l42 p_main_party', 'assign :l43 0', 'try_for_range :l44 0 :l42', 'party_stack_get_troop_id :l45 p_main_party :l44', '!troop_is_hero :l45', 'eq :l43 0', 'party_stack_get_size :l46 p_main_party :l44', 'ge :l46 50',
      'assign :l43 :l45', 'end_try', 'try_begin', 'gt :l43 0', 'party_remove_members p_main_party :l43 50', 'end_try', 'party_get_free_companions_capacity :l47 p_main_party', 'val_clamp :l47 0 31',
      *fill(450), 'assign oso_suspended 1', f'troop_set_slot {ST} 281 421', 'call_script oso_enforce_limit', f'party_get_num_companions :l48 {SH}', 'store_sub :l49 450 :l48', 'assign reg14 :l49', 'assign reg15 :l47'],
     ['eq :l49 :l47', 'gt :l49 0', f'troop_slot_eq {ST} 281 0']),
    (['party_get_free_companions_capacity :l47 p_main_party', 'val_max :l47 0', 'try_begin', 'gt :l47 0', 'party_add_members p_main_party :l40 :l47', 'end_try', *fill(450), f'troop_set_slot {ST} 281 421', 'call_script oso_enforce_limit',
      f'party_get_num_companions :l48 {SH}', 'try_begin', 'gt :l47 0', 'party_remove_members p_main_party :l40 :l47', 'end_try', 'assign oso_suspended 0', 'assign reg14 :l48', 'assign reg15 :l47'], ['eq :l48 450']),
    # 21 병과 가중치: 보병 무리(전투력 = 순찰대의 140%)를 기병 순찰대는 맞서고, 가중치가 없으면 피한다(순찰대가 기병일 때)
    ([f'party_clear {R2}', f'party_add_members {R2} trp_mercenary_swordsman 10', f'call_script oso_op_power {R2}', 'assign :l42 reg0', f'party_clear {R2}', f'spawn_around_party {SH} pt_oso_patrol', 'assign :l43 reg0', 'party_add_members :l43 :l40 50',
      'call_script oso_op_power :l43', 'assign :l44 reg0', f'spawn_around_party {SH} pt_looters', 'assign :l45 reg0', 'party_set_faction :l45 fac_outlaws', 'party_clear :l45', 'store_mul :l46 :l44 14', 'val_div :l46 :l42',
      'party_add_members :l45 trp_mercenary_swordsman :l46', 'call_script oso_op_threat :l43 :l44', 'assign :l47 reg0', 'assign :l48 oso_c_op_cav', 'assign oso_c_op_cav 100', 'call_script oso_op_power :l43', 'call_script oso_op_threat :l43 reg0',
      'assign :l49 reg0', 'assign oso_c_op_cav :l48', 'remove_party :l43', 'remove_party :l45', 'troop_get_class :l50 :l40', 'store_mul reg14 :l47 10', 'val_add reg14 :l49', 'assign reg15 :l50'], ['eq :l47 0', 'eq :l49 1', 'eq :l50 2']),
    # 22 재편성 대기 중 원정 기간이 지나면 순찰 임무로(A90)
    (['call_script oso_op_clear 0', 'call_script oso_op_faction', 'assign :l39 reg0', 'set_relation :l39 fac_kingdom_1 -40', 'set_relation :l39 fac_kingdom_2 -40', f'troop_set_slot {PST} 14 0', f'troop_set_slot {PST} 16 0', 'call_script oso_op_xset 0 0',
      'assign :l42 reg0', 'store_current_hours :l43', f'troop_set_slot {PST} 15 :l43', f'troop_set_slot {PST} 8 4', 'call_script oso_op_tick', f'troop_get_slot :l44 {PST} 3', f'troop_get_slot :l45 {PST} 15', 'call_script oso_op_clear 0',
      'assign reg14 :l44', 'assign reg15 :l45'], ['eq :l42 1', 'eq :l44 0', 'eq :l45 0']),
]
# 30일 휴식 준비: 무기고 실제 건설(7일), 훈련비(100명당 20) 훈련장 1, 원정 순찰대 300명(7일)
X30 = ['call_script oso_op_faction', 'assign :l39 reg0', 'set_relation :l39 fac_kingdom_1 -40', 'call_script oso_validate 0', 'assign :l40 reg1', 'assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_lv_barracks 5',
       'assign oso_lv_command 1', 'assign oso_lv_training 1', 'assign oso_c_training_fee 20', 'assign oso_train_target 0', 'assign oso_train_minlv 0', 'assign oso_ap_on 0', 'assign oso_ar_on 0', 'assign oso_lv_armory 0', 'assign oso_build_fac 0',
       'assign oso_funds 10000000', 'call_script oso_build_start 10', 'call_script oso_op_clear 0', f'party_add_members {SH} :l40 340', 'call_script oso_op_defaults 0', f'troop_set_slot {PST} 200 1', f'troop_set_slot {PST} 201 :l40',
       f'troop_set_slot {PST} 202 300', f'troop_set_slot {PST} 1 300', f'troop_set_slot {PST} 14 0', f'troop_set_slot {PST} 16 0', 'call_script oso_op_xset 0 0', 'call_script oso_op_form 0', 'troop_add_gold trp_player 1000000']
X30ST = ['store_current_day reg11', 'assign reg12 oso_funds', 'assign reg13 oso_lv_armory', f'party_get_num_companions reg14 {SH}', 'assign reg15 oso_wk_out', 'assign reg16 oso_lw_out', 'call_script oso_train_cost', 'assign reg17 reg0',
         'call_script oso_upkeep', 'assign reg18 reg0', 'assign reg19 oso_last_day', 'assign reg20 oso_suspended', 'display_message qstr_oso5_x30'] + XSTATE
REST30 = ['assign auto_enter_town current_town', 'assign g_last_rest_center current_town', 'assign g_last_rest_payment_until -1', 'rest_for_hours_interactive 720 20 0', 'change_screen_return']


def bat(k, mission, setup, where, fac, troop):
    """실제 전투: 순찰대 k(60명) 옆에 제자리 적 25명(포로 20명 = 구출 대상)."""
    b, r = 20 * k, 200 + 50 * k      # OSO_23: PST
    return [f'call_script oso_op_clear {k}', f'troop_set_slot {PST} {b + 14} 2', f'troop_set_slot {PST} {b + 16} 0', f'call_script oso_op_defaults {k}', f'troop_set_slot {PST} {b + 3} {mission}', f'troop_set_slot {PST} {b + 5} 10',
            f'troop_set_slot {PST} {r} 1', f'troop_set_slot {PST} {r + 1} :l40', f'troop_set_slot {PST} {r + 2} 60', f'troop_set_slot {PST} {b + 1} 60', *setup, f'call_script oso_op_form {k}',
            f'troop_get_slot :l42 {PST} {b}', *where(b), 'party_relocate_near_party :l42 :l43 3', 'spawn_around_party :l42 pt_looters', 'assign :l45 reg0', f'party_set_faction :l45 {fac}', 'party_clear :l45', f'party_add_members :l45 {troop} 25',
            'party_add_prisoners :l45 trp_rav_militia 20', 'party_set_ai_behavior :l45 0', 'party_relocate_near_party :l45 :l42 3', f'troop_set_slot {ST} {950 + k} :l45']


BAT = ['call_script oso_op_faction', 'assign :l39 reg0', 'set_relation :l39 fac_kingdom_1 -40', 'call_script oso_validate 0', 'assign :l40 reg1', 'assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_funds 1000000',
       'assign oso_lv_barracks 5', 'assign oso_lv_command 3', f'party_add_members {SH} :l40 260',
       *bat(0, 1, [f'troop_set_slot {PST} 6 fac_outlaws'], lambda b: [f'troop_get_slot :l43 {PST} {b + 4}'], 'fac_outlaws', 'trp_looter'),
       *bat(1, 2, [], lambda b: [f'troop_get_slot :l43 {PST} {b + 4}', 'party_set_faction :l43 :l39'], 'fac_kingdom_1', 'trp_rav_recruit'),
       *bat(2, 4, ['call_script oso_op_xset 2 0'], lambda b: [f'troop_get_slot :l43 {PST} {b + 16}', 'store_faction_of_party :l46 :l43'], ':l46', 'trp_rav_recruit'),
       'call_script oso_op_tick']
BATST = [x for k in range(3) for x in (
    f'assign reg11 {k + 1}', f'troop_get_slot :l20 {PST} {20 * k}', f'troop_get_slot reg12 {PST} {8 + 20 * k}', f'troop_get_slot reg17 {PST} {3 + 20 * k}', 'assign reg13 0', 'assign reg14 0', 'assign reg15 0', 'assign reg16 0',
    'assign reg18 -1', f'troop_get_slot :l21 {ST} {950 + k}', 'try_begin', 'gt :l20 0', 'party_is_active :l20', 'party_get_num_companions reg13 :l20', 'party_get_num_prisoners reg14 :l20',
    'party_count_companions_of_type reg15 :l20 trp_rav_militia', 'end_try', 'try_begin', 'gt :l21 0', 'party_is_active :l21', 'assign reg16 1', 'end_try',
    'try_begin', 'eq reg16 1', 'gt :l20 0', 'store_distance_to_party_from_party reg18 :l20 :l21', 'end_try', 'display_message qstr_oso5_bat')]


# ---- P19: 고친 것의 엔진 안 판정(OSO_17 R1·R2·R3·R5·R6·R9·R19·R20·R21). 시작할 때 주둔군·OSO 변수(설정 포함)·슬롯 100~949·창고1·플레이어 위치를 치워 두고 끝에서 되돌린다.
# 치워 두는 곳: 주둔군 = p_temp_killed, 값 = trp_oso_store_2의 슬롯(순찰대 기록 PST 0~699는 3000~. OSO는 이 병종의 슬롯을 쓰지 않는다). 되돌린 뒤 지운다
GT, ST2, TMP, CAP = 'p_temp_killed', 'trp_oso_store_2', 'p_temp_party', 1000000000
SV19 = [v for v in N['var'] if v.startswith('oso_') and not v.startswith('oso_pad_') and v != 'oso_ui_open'] + ['order_stronghold_upgrade_days']
GEAR = 10      # 인벤토리의 장비 칸 수. 창고 칸 k의 (아이템, 접두사, 남은 양) = store_2 슬롯 1000 + 3k
inv19 = lambda body: ['troop_get_inventory_capacity :l34 ' + ST, f'try_for_range :l33 {GEAR} :l34', 'store_mul :l35 :l33 3', 'val_add :l35 1000', *body, 'end_try']  # noqa: E731
wipe19 = ['try_for_range :l33 0 700', f'troop_set_slot {PST} :l33 0', 'end_try']
empty19 = [f'call_script oso_xfer_all {SH} {TMP}', f'party_clear {TMP}']
save19 = ['party_get_position 50 p_main_party', f'party_get_num_companions :l66 {SH}', f'party_get_num_prisoners :l67 {SH}', f'troop_get_slot :l68 {PST} 0', f'troop_get_slot :l69 {ST} 100', 'assign :l70 oso_funds',
          'store_troop_gold :l71 trp_player', 'assign :l72 0', *inv19([f'troop_get_inventory_slot :l36 {ST} :l33', f'troop_get_inventory_slot_modifier :l37 {ST} :l33', f'troop_inventory_slot_get_item_amount :l38 {ST} :l33',
          f'troop_set_slot {ST2} :l35 :l36', 'val_add :l35 1', f'troop_set_slot {ST2} :l35 :l37', 'val_add :l35 1', f'troop_set_slot {ST2} :l35 :l38', 'try_begin', 'gt :l36 0', 'val_add :l72 1', 'end_try']),
          'try_for_range :l33 100 950', f'troop_get_slot :l34 {ST} :l33', f'troop_set_slot {ST2} :l33 :l34', 'end_try', *[f'troop_set_slot {ST2} {2000 + i} {v}' for i, v in enumerate(SV19)],
          'try_for_range :l33 0 700', f'troop_get_slot :l34 {PST} :l33', 'val_add :l33 3000', f'troop_set_slot {ST2} :l33 :l34', 'val_sub :l33 3000', 'end_try',
          f'party_clear {GT}', f'call_script oso_xfer_all {SH} {GT}', *wipe19, f'troop_set_slot {ST} 283 0', f'troop_set_slot {ST} 284 0', f'troop_set_slot {ST} 286 0']
load19 = ['set_main_party p_main_party', 'party_set_position p_main_party 50', *empty19, f'call_script oso_xfer_all {GT} {SH}', f'party_clear {GT}', f'troop_clear_inventory {ST}',
          *inv19([f'troop_get_slot :l36 {ST2} :l35', 'try_begin', 'gt :l36 0', f'troop_set_inventory_slot {ST} :l33 :l36', 'val_add :l35 1', f'troop_get_slot :l37 {ST2} :l35',
                  f'troop_set_inventory_slot_modifier {ST} :l33 :l37', f'troop_inventory_slot_get_item_max_amount :l36 {ST} :l33', 'try_begin', 'gt :l36 1', 'val_add :l35 1', f'troop_get_slot :l38 {ST2} :l35',
                  f'troop_inventory_slot_set_item_amount {ST} :l33 :l38', 'end_try', 'end_try']),
          'try_for_range :l33 100 950', f'troop_get_slot :l34 {ST2} :l33', f'troop_set_slot {ST} :l33 :l34', 'end_try', *[f'troop_get_slot {v} {ST2} {2000 + i}' for i, v in enumerate(SV19)],
          'try_for_range :l33 0 700', 'store_add :l35 :l33 3000', f'troop_get_slot :l34 {ST2} :l35', f'troop_set_slot {PST} :l33 :l34', 'end_try',
          'try_for_range :l33 100 3700', f'troop_set_slot {ST2} :l33 0', 'end_try']


def src_block(f, head, at):
    """src의 f에서 head로 시작하는 줄 다음 줄의 연산 블록(토큰 at부터)."""
    L = read_lines(os.path.join(src, f)); k = next(j for j, x in enumerate(L) if x.split()[:1] == [head])
    return parse_block(L[k + 1].split(), at)[0]


def cut(ops, first, until):
    """스크립트 first를 부르는 연산부터 연산 until 앞(없으면 끝)까지."""
    i = ops.index(assemble([f'call_script {first}'], amod, 'cut')[0])
    j = next((k for k in range(i, len(ops)) if until and ops[k][0] == OPC[until]), len(ops))
    return ops[i:j]


# 빌드된 연산 그대로: 기사단 순찰대 화면의 허용 수·머리 줄 값(reg1 등급, reg2 최대 개수, :l32 허용 수), 세이브 로드 처리의 OSO 부분
R9_OPS = cut(src_block('presentations.txt', 'prsnt_oso_orderpatrol', 1), 'oso_op_allowed', 'create_text_overlay')
LOAD_OPS = cut(src_block('scripts.txt', 'wse_savegame_loaded', 0), 'oso_cfg_load', None)
ref19 = ref_prep[:-2]      # ref_prep에서 상태 2로 두고 판단하는 끝 두 줄을 뺀 것(:l2 순찰대, :l3 우호 도시, :l8 적, :l10 자리를 잡음)
assert ref_prep[-2:] == [f'troop_set_slot {PST} 8 2', 'call_script oso_op_tick']
chase = ['party_set_ai_behavior :l8 4', 'party_set_ai_object :l8 :l2']
rost = lambda k, trp, n: [f'troop_set_slot {PST} {200 + 50 * k} 1', f'troop_set_slot {PST} {201 + 50 * k} {trp}', f'troop_set_slot {PST} {202 + 50 * k} {n}', f'troop_set_slot {PST} {1 + 20 * k} {n}']  # noqa: E731
get19 = [f'troop_get_slot :l20 {PST} 8', f'troop_get_slot :l21 {PST} 0', f'troop_get_slot :l22 {PST} 13', f'troop_get_slot :l23 {ST} 100']      # 상태, 파티, 대피 거점, 기록 수
T19 = [   # (준비, 판정). 실패 비트 = 1 << 순서
    # 비트 1 R1: 임무 중 후퇴가 이어져도(판단 두 번) 대피 거점 0, 기록 없음, 목적지 요새
    ([*save19, *empty19, 'assign oso_lv_barracks 5', 'assign oso_c_op_avoid 150', 'assign oso_c_op_threat 8', 'assign oso_c_op_rest 0', 'assign oso_c_op_min 10', *ref19, f'troop_set_slot {PST} 8 1', f'troop_set_slot {PST} 13 0', *chase,
      f'troop_get_slot :l24 {ST} 100', 'call_script oso_op_tick', f'troop_get_slot :l25 {PST} 8', 'call_script oso_op_tick', *get19, 'get_party_ai_object :l26 :l2'],
     ['eq :l10 1', 'eq :l25 7', 'eq :l20 7', 'eq :l22 0', 'eq :l23 :l24', f'eq :l26 {SH}']),
    # 비트 2 R1: 위협이 없어지면 임무 재개, 남아 있던 대피 거점·목표도 지움(위협 판정을 끄고 판단)
    (['assign oso_c_op_avoid 0', f'troop_set_slot {PST} 13 :l3', f'troop_set_slot {PST} 9 :l8', 'call_script oso_op_tick', *get19, f'troop_get_slot :l26 {PST} 9'], ['eq :l20 1', 'eq :l22 0', 'eq :l26 0', 'eq :l23 :l24']),
    # 비트 4 R2: 요새 옆에서 맞추다 비면 재편성 대기만(플레이어 부대를 강한 적 옆·우호 도시 근처에 두어도 대피 기록 없음)
    (['assign oso_c_op_avoid 1', 'call_script oso_validate 0', 'assign :l27 reg1', 'assign :l28 reg2', *empty19, *rost(0, ':l28', 10), 'party_get_position 51 :l2', 'party_set_position p_main_party 51',
      'assign :l29 0', 'try_for_range :l33 0 200', 'eq :l29 0', f'party_relocate_near_party :l2 {SH} 1', f'store_distance_to_party_from_party :l30 :l2 {SH}', '!ge :l30 2', 'assign :l29 1', 'end_try',
      f'troop_set_slot {PST} 8 1', f'troop_set_slot {PST} 9 0', f'party_get_num_companions :l31 {SH}', f'troop_get_slot :l24 {ST} 100', 'call_script oso_op_tick', *get19, 'party_set_position p_main_party 50',
      f'party_get_num_companions :l30 {SH}', 'val_sub :l30 :l31', 'assign :l26 0', 'try_begin', 'party_is_active :l2', 'assign :l26 1', 'end_try'],
     ['eq :l29 1', 'eq :l20 4', 'eq :l21 0', 'eq :l22 0', 'eq :l23 :l24', 'eq :l30 10', 'eq :l26 0']),
    # 비트 8 R3: 순찰대 3의 (방금 없앤) 파티 번호를 순찰대 1이 받으면 3은 전멸. 엔진이 번호를 바로 다시 쓰지 않으면 볼 수 없어 통과로 두고, 마지막 값 1이 본 것·0이 못 본 것
    ([*ref_clear, 'try_begin', 'party_is_active :l2', 'remove_party :l2', 'end_try', *wipe19, 'assign oso_c_op_rest 3', *empty19, f'party_get_num_companions :l74 {SH}', f'party_add_members {SH} :l27 30', 'call_script oso_op_defaults 0', 'call_script oso_op_defaults 2',
      *rost(0, ':l27', 10), *rost(2, ':l27', 10), f'spawn_around_party {SH} pt_oso_patrol', 'assign :l40 reg0', 'remove_party :l40', f'troop_set_slot {PST} 40 :l40', f'troop_set_slot {PST} 48 1', 'store_current_hours :l41',
      f'troop_set_slot {PST} 51 :l41', f'troop_get_slot :l24 {ST} 100', 'call_script oso_op_form 0', *get19, f'troop_get_slot :l42 {PST} 40', f'troop_get_slot :l43 {PST} 48', f'troop_get_slot :l44 {PST} 52', f'troop_get_slot :l45 {PST} 50',
      'val_sub :l45 :l41', 'val_sub :l23 :l24', 'assign :l46 0', 'try_begin', 'gt :l21 0', 'party_get_num_companions :l46 :l21', 'end_try', 'assign :l73 0', 'assign :l48 1',
      'try_begin', 'eq :l21 :l40', 'assign :l73 1', 'assign :l48 0', 'try_begin', 'eq :l42 0', 'eq :l43 4', 'eq :l44 1', 'eq :l45 72', 'eq :l23 2', 'assign :l48 1', 'end_try', 'end_try', f'party_get_num_companions :l49 {SH}', 'val_sub :l49 :l74',
      'try_begin', 'gt :l21 0', 'remove_party :l21', 'end_try'],
     ['gt :l21 0', 'eq :l20 1', 'eq :l46 10', 'eq :l49 20', 'eq :l48 1']),
    # 비트 16 R5: 건설비 0이면 무료로 시작, 최대 등급은 건설비 0이어도 거부
    (['assign oso_build_fac 0', 'assign oso_lv_training 0', 'assign oso_c_training_cost1 0', 'assign oso_c_training_cost5 0', 'assign oso_funds 1000', 'assign oso_wk_out 0', 'call_script oso_build_start 2', 'assign :l20 reg0', 'assign :l21 oso_build_fac',
      'call_script oso_build_cancel', 'assign oso_lv_training 5', 'call_script oso_build_start 2', 'assign :l22 reg0'], ['eq :l20 1', 'eq :l21 2', 'eq :l22 0', 'eq oso_build_fac 0', 'eq oso_funds 1000', 'eq oso_wk_out 0']),
    # 비트 32 R6: 자금 상한이면 팔지 않음(물건·자금 그대로), 자리가 나면 팔림
    ([f'troop_clear_inventory {ST}', 'assign oso_lv_storage 1', f'troop_add_item {ST} itm_sword_medieval_a 0', f'assign oso_funds {CAP}', 'assign oso_wk_in 0', 'call_script oso_stock_sell 0', 'assign :l20 reg0', 'assign :l21 oso_funds',
      f'store_item_kind_count :l22 itm_sword_medieval_a {ST}', 'assign oso_funds 0', 'call_script oso_stock_sell 0', 'assign :l23 reg0', 'assign :l24 reg1', f'store_item_kind_count :l25 itm_sword_medieval_a {ST}'],
     ['eq :l20 0', f'eq :l21 {CAP}', 'eq :l22 1', 'eq :l23 1', 'gt :l24 0', 'eq oso_funds :l24', 'eq oso_wk_in :l24', 'eq :l25 0']),
    # 비트 64 R6: 취소 환불은 자금 상한까지
    (['assign oso_build_fac 2', 'assign oso_build_lv 1', 'assign oso_build_paid 10000', f'assign oso_funds {CAP - 100}', 'call_script oso_build_cancel', 'assign :l20 reg0'], ['eq :l20 1', f'eq oso_funds {CAP}', 'eq oso_build_fac 0']),
    # 비트 128 R9: 정지 중 화면 머리 줄의 최대 개수는 등급별 설정 기준(OSO_23: 등급 3 = 9, 2 = 5, 1 = 2로 둠), 허용 수는 0
    (['assign oso_suspended 1', 'assign oso_c_command_n1 2', 'assign oso_c_command_n2 5', 'assign oso_c_command_n3 9', 'assign oso_lv_command 3', *R9_OPS, 'assign :l20 reg1', 'assign :l21 reg2', 'assign :l22 :l32', 'assign oso_lv_command 2', *R9_OPS, 'assign :l23 reg2',
      'assign oso_lv_command 1', *R9_OPS, 'assign :l24 reg2', 'assign oso_suspended 0', *R9_OPS, 'assign :l25 :l32'], ['eq :l20 3', 'eq :l21 9', 'eq :l22 0', 'eq :l23 5', 'eq :l24 2', 'eq :l25 2']),
    # 비트 256 R20: 소지품에 없는 분류(없으면 있을 수 없는 분류 5)를 넣으면 0개, 창고 빈칸·자금·소지금 불변
    (['assign oso_funds 1000', f'troop_clear_inventory {ST}', 'assign :l20 5', 'troop_get_inventory_capacity :l21 trp_player', 'try_for_range :l22 0 4', 'assign :l23 0', f'try_for_range :l24 {GEAR} :l21', 'troop_get_inventory_slot :l25 trp_player :l24',
      'gt :l25 0', 'call_script oso_stock_class :l25', 'eq reg0 :l22', 'val_add :l23 1', 'end_try', 'eq :l23 0', 'assign :l20 :l22', 'end_try', f'store_free_inventory_capacity :l26 {ST}', 'store_free_inventory_capacity :l27 trp_player',
      'assign reg0 7', 'assign reg1 7', 'call_script oso_stock_put :l20', 'assign :l28 reg0', 'assign :l29 reg1', f'store_free_inventory_capacity :l30 {ST}', 'store_free_inventory_capacity :l31 trp_player', 'store_troop_gold :l40 trp_player'],
     ['eq :l28 0', 'eq :l29 0', 'eq :l30 :l26', 'eq :l31 :l27', 'eq oso_funds 1000', 'eq :l40 :l71']),
    # 비트 512 R21 재정: 자금 0의 인출, 자금 상한의 입금은 패널을 띄우지 않고 금액도 그대로
    (['assign oso_confirm 0', 'assign oso_fin_amt -1', 'assign oso_funds 0', 'call_script oso_fin_plan 3', 'assign :l20 oso_confirm', f'assign oso_funds {CAP}', 'call_script oso_fin_plan 2', 'assign :l21 oso_confirm', 'store_troop_gold :l40 trp_player',
      'assign :l22 oso_funds', 'assign oso_funds 1000', 'call_script oso_fin_plan 3', 'assign :l23 oso_confirm', 'assign oso_confirm 0'], ['eq :l20 0', 'eq :l21 0', 'eq :l40 :l71', f'eq :l22 {CAP}', 'eq :l23 3', 'eq oso_funds 1000']),
    # 비트 1024 R21 승급소: 빈 주둔군이면 변환·원본 계열·하사관·가능한 모두가 패널을 띄우지 않고 인원·자금 그대로. 하사관이 있으면 패널
    ([*empty19, 'call_script oso_validate 0', 'assign :l28 reg2', f'party_get_num_companions :l20 {SH}', 'assign oso_funds 10000000', 'assign oso_pm_party 1', 'assign oso_pm_row 0', 'assign oso_pm_mode 1', 'assign oso_pm_qty 5', 'assign oso_pm_tab 1',
      'assign oso_confirm 0', 'call_script oso_validate 1', 'call_script oso_lines reg1', 'call_script oso_pm_plan 4', 'call_script oso_pm_plan 5', 'call_script oso_pm_plan 6', 'call_script oso_pm_plan 12', 'assign :l21 oso_confirm',
      f'party_get_num_companions :l22 {SH}', f'party_add_members {SH} :l28 5', 'call_script oso_pm_plan 12', 'assign :l23 oso_confirm', 'assign oso_confirm 0'], ['eq :l21 0', 'eq :l22 :l20', 'eq :l23 12', 'eq oso_funds 10000000']),
    # 비트 2048 R19: 세이브 로드 처리(빌드된 연산 그대로)가 돌아갈 표시를 지움
    ([f'troop_set_slot {ST} 286 2', *LOAD_OPS], [f'troop_slot_eq {ST} 286 0']),
    # 비트 4096 R19: 인원 선택을 닫는 처리가 돌아갈 표시를 지우고(순찰대 화면만 연다) 고른 구성을 저장
    ([*wipe19, 'call_script oso_validate 0', 'assign :l27 reg1', 'call_script oso_op_defaults 0', 'party_clear p_temp_casualties_2', 'party_add_members p_temp_casualties_2 :l27 12', f'troop_set_slot {ST} 284 1', f'troop_set_slot {ST} 286 1',
      'call_script oso_op_close'], [f'troop_slot_eq {ST} 286 0', f'troop_slot_eq {ST} 284 0', f'troop_slot_eq {PST} 202 12', f'troop_slot_eq {PST} 1 12']),
    # 비트 8192 되돌림: 주둔군·포로·순찰대 기록·기록 수·자금·소지금·창고 물건 수가 시작과 같음
    ([*load19, f'party_get_num_companions :l20 {SH}', f'party_get_num_prisoners :l21 {SH}', f'troop_get_slot :l22 {PST} 0', f'troop_get_slot :l23 {ST} 100', 'store_troop_gold :l24 trp_player', 'assign :l25 0',
      *inv19([f'troop_get_inventory_slot :l36 {ST} :l33', 'gt :l36 0', 'val_add :l25 1']), 'assign reg14 :l73', 'assign reg15 :l20'],
     ['eq :l20 :l66', 'eq :l21 :l67', 'eq :l22 :l68', 'eq :l23 :l69', 'eq oso_funds :l70', 'eq :l24 :l71', 'eq :l25 :l72']),
]

# P20 자동 판정(A92·A93·A96·A98). 준비·되돌림은 T19와 같다. 실패 비트 = 1 << 순서
ready20 = [*empty19, f'party_add_members {SH} :l27 40', 'call_script oso_op_clear 0', 'call_script oso_op_defaults 0', *rost(0, ':l27', 10), 'assign oso_suspended 0', 'assign oso_lv_command 3', 'assign order_stronghold_upgrade_days 0',
           f'troop_set_slot {PST} 8 4', 'call_script oso_op_form 0', f'troop_get_slot :l2 {PST} 0', 'party_add_members :l2 :l28 3', f'troop_set_slot {PST} 8 2']
left20 = [f'party_get_num_companions :l30 {SH}', f'troop_get_slot :l20 {PST} 8', f'troop_get_slot :l21 {PST} 0']
held20 = lambda how: ([*ready20, how, 'call_script oso_op_home 0', *left20], ['eq :l20 4', 'eq :l21 0', 'eq :l30 :l29'])  # noqa: E731
T20 = [
    # 비트 1~4 A93: 정지·재건·지휘부 0등급이면 전부 넘기고 재편성 대기
    ([*save19, *empty19, 'call_script oso_validate 0', 'assign :l27 reg1', 'assign :l28 reg2', 'assign oso_funds 1000000', 'assign oso_lv_barracks 5', 'assign oso_c_op_rest 0', 'assign oso_c_op_min 10', 'assign oso_c_op_avoid 0',
      *ready20, f'party_get_num_companions :l29 {SH}', 'val_add :l29 13', 'assign oso_suspended 1', 'call_script oso_op_home 0', *left20], ['gt :l2 0', 'eq :l20 4', 'eq :l21 0', 'eq :l30 :l29']),
    held20('assign order_stronghold_upgrade_days 5'), held20('assign oso_lv_command 0'),
    # 비트 8 A93: 조건이 풀리면 다음 판단에 출동
    (['assign oso_lv_command 3', 'assign order_stronghold_upgrade_days 0', 'call_script oso_op_tick', *left20], ['eq :l20 1', 'gt :l21 0']),
    # 비트 16 A93: 조건이 맞으면 전처럼 다시 편성(같은 파티)
    (['assign :l2 :l21', f'troop_set_slot {PST} 8 2', 'call_script oso_op_home 0', *left20], ['eq :l20 1', 'eq :l21 :l2']),
    # 비트 32 A92: 순찰대 2가 나가 있고 운영비가 모자라면 재편성 대기 1은 운영비 대기
    ([*empty19, 'call_script oso_op_clear 1', 'call_script oso_op_defaults 1', f'party_add_members {SH} :l27 40', *rost(1, ':l27', 10), f'troop_set_slot {PST} 28 4', 'call_script oso_op_form 1',
      f'troop_get_slot :l21 {PST} 0', 'remove_party :l21', f'troop_set_slot {PST} 0 0', f'troop_set_slot {PST} 8 4', 'call_script oso_upkeep', 'assign oso_funds reg0', 'call_script oso_settle',
      f'troop_get_slot :l20 {PST} 8', f'troop_get_slot :l22 {PST} 28', f'troop_get_slot :l23 {PST} 20'], ['eq :l20 5', 'eq :l22 6', 'gt :l23 0', 'eq oso_funds 0']),
    # 비트 64 A92: 자금을 채워도 다음 정산 전에는 그대로
    (['assign oso_funds 1000000', 'call_script oso_op_tick', *left20], ['eq :l20 5']),
    # 비트 128 A92: 다음 정산에서 풀림
    (['call_script oso_settle', *left20], ['eq :l20 4']),
    # 비트 256 A98: 환불은 이번 주 입금에, 지출은 그대로
    (['assign oso_build_fac 0', 'assign oso_lv_training 0', 'assign oso_wk_in 10', 'assign oso_wk_out 20', 'assign :l24 oso_funds', 'call_script oso_build_start 2', 'assign :l25 oso_wk_out', 'call_script oso_build_cancel',
      'store_sub :l26 :l24 oso_funds', 'store_sub :l31 :l25 20', 'store_sub :l32 oso_wk_in 10', 'val_sub :l31 :l32'], ['gt :l26 0', 'eq :l31 :l26', 'gt :l32 0', 'eq oso_wk_out :l25']),
    # 비트 512 되돌림
    T19[-1],
]


def t9(steps):
    o = ['assign :l61 0', 'assign :l62 0', 'assign reg14 0', 'assign reg15 0']
    for k, (prep, cond) in enumerate(steps):
        o += prep + ['try_begin', *cond, 'val_add :l61 1', 'else_try_begin', f'val_add :l62 {1 << k}', 'end_try']
    return o + ['assign reg11 :l61', f'assign reg12 {len(steps)}', 'assign reg13 :l62', 'display_message qstr_oso5_t9 4474111']


# Pendor Tweaks 영지 건설 시간·요새 재건(docs/pendor-tweaks-design.md 17절) 자동 판정: 빌드된 건설 메뉴 머리의 연산을 그대로 돌려 일수(reg6)와 비용(reg5)을 100%일 때와 비교
PTW42 = []
if 'ptw_build_time_town_pct' in N['var']:
    _ln = next(x for x in read_lines(os.path.join(src, 'menus.txt')) if x.startswith('menu_center_improve ')).split(); _ops = parse_block(_ln, 4)[0]
    BHEAD = [o for o in _ops if o[0] != OPC['set_background_mesh']]
    all_pct = lambda v: [f'assign ptw_build_time_{k}_pct {v}' for k in ('town', 'castle', 'village')]  # noqa: E731
    for kind, slot0 in (('town', 3), ('castle', 2), ('village', 4)):
        pick = ['assign :l40 0', 'try_for_range :l41 p_town_1 p_salt_mine', 'eq :l40 0', f'party_slot_eq :l41 0 {slot0}', 'assign :l42 0', 'try_for_range :l43 250 293', 'eq :l42 0', 'call_script get_improvement_details :l43 :l41',
                'gt reg10 5000', 'party_slot_eq :l41 :l43 0', 'assign :l42 :l43', 'end_try', 'gt :l42 0', 'assign :l40 :l41', 'end_try', 'assign g_encountered_party :l40', 'assign g_improvement_type :l42', *all_pct(100), 'try_begin', *BHEAD, 'end_try',
                'assign :l44 reg6', 'assign :l45 reg5']
        first = [f'assign :l5{j} ptw_build_time_{k}_pct' for j, k in enumerate(('town', 'castle', 'village'))] + ['assign :l53 g_encountered_party', 'assign :l54 g_improvement_type'] if kind == 'town' else []
        PTW42.append(([*first, *pick], ['gt :l40 0', 'gt :l44 1', 'gt :l45 0']))
        for pct in (50, 1, 200):
            PTW42.append(([*all_pct(777), f'assign ptw_build_time_{kind}_pct {pct}', 'try_begin', *BHEAD, 'end_try', f'store_mul :l46 :l44 {pct}', 'val_add :l46 99', 'val_div :l46 100', 'val_max :l46 1', 'assign reg14 reg6', 'assign reg15 :l44'],
                          ['eq reg6 :l46', 'eq reg5 :l45']))
    PTW42.append(([*[f'assign ptw_build_time_{k}_pct :l5{j}' for j, k in enumerate(('town', 'castle', 'village'))], 'assign g_encountered_party :l53', 'assign g_improvement_type :l54'], ['eq g_encountered_party :l53']))
T42 = t9(PTW42) if PTW42 else []
PTW_OPTS = [] if not PTW42 else [
    ('t42', 'OSO측정 90. 건설 시간 자동 판정', T42),
    ('bvill', 'OSO측정 91. 내 마을 건설 1%(건설 메뉴로)', ['assign :l40 0', 'try_for_range :l41 p_village_1 p_salt_mine', 'eq :l40 0', 'party_slot_eq :l41 7 trp_player', 'party_slot_eq :l41 124 0', 'assign :l42 0', 'try_for_range :l43 250 293', 'eq :l42 0',
      'call_script get_improvement_details :l43 :l41', 'gt reg10 5000', 'party_slot_eq :l41 :l43 0', 'assign :l42 :l43', 'end_try', 'gt :l42 0', 'assign :l40 :l41', 'end_try', 'try_begin', 'gt :l40 0', 'assign g_encountered_party :l40',
      'assign current_town :l40', 'assign g_improvement_type :l42', 'assign ptw_build_time_village_pct 1', 'troop_add_gold trp_player 100000', 'jump_to_menu menu_center_improve', 'end_try']),
    ('reb1', 'OSO측정 92. 재건 60일·설정 1일', ['assign order_stronghold_upgrade_days 60', 'assign ptw_stronghold_rebuild_days 1', 'assign reg11 order_stronghold_upgrade_days', 'assign reg12 ptw_stronghold_rebuild_days', 'display_message qstr_oso5_days']),
    ('reb60', 'OSO측정 93. 재건 60일·설정 60일', ['assign order_stronghold_upgrade_days 60', 'assign ptw_stronghold_rebuild_days 60', 'assign reg11 order_stronghold_upgrade_days', 'assign reg12 ptw_stronghold_rebuild_days', 'display_message qstr_oso5_days']),
    ('rebst', 'OSO측정 94. 재건 남은 일수', ['assign reg11 order_stronghold_upgrade_days', 'assign reg12 ptw_stronghold_rebuild_days', 'display_message qstr_oso5_days']),
]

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
    # P9 엔진 안 자동 판정: 통과 수와 실패 비트(1 = 첫 항목). 값을 바꾸므로 저장하지 않는 세션에서만
    ('t9a', 'OSO측정 26. P9 자동 판정(식별·모집·변환·시설·정산)', t9(T9A)),
    ('t9b', 'OSO측정 27. P9 자동 판정(관리인 순찰대·기사단 순찰대)', t9(T9B)),
    ('wipe', 'OSO측정 28. 순찰대1 없애기(전멸)', ['troop_get_slot :l0 trp_oso_store_5 0', 'try_begin', 'gt :l0 0', 'remove_party :l0', 'end_try'] + op_state),
    ('hurt', 'OSO측정 29. 순찰대1 부상 5명·요새 옆으로', ['troop_get_slot :l0 trp_oso_store_5 0', 'try_begin', 'gt :l0 0',
      'party_stack_get_troop_id :l1 :l0 0', 'party_wound_members :l0 :l1 5', 'party_relocate_near_party :l0 p_snake_stronghold 1', 'end_try'] + op_state),
    ('gadd', 'OSO측정 30. 주둔군에 계열 맨 아래 병종 120명', ['call_script oso_validate 1', 'call_script oso_lines reg1', 'troop_get_slot :l0 trp_oso_store_1 260',
      'val_sub :l0 1', 'val_mul :l0 2', 'val_add :l0 261', 'troop_get_slot :l1 trp_oso_store_1 :l0', 'party_add_members p_snake_stronghold :l1 120']),
    # P13 엔진 안 자동 판정: 해산(부상병부터)·정렬·훈련 대상·훈련비
    ('t13', 'OSO측정 33. P13 자동 판정', t9(T13)),
    ('t15', 'OSO측정 34. P15 자동 판정', t9(T15)),
    ('ref', 'OSO측정 35. 순찰대1 복귀 중 강한 적(우호 도시 옆)', ref_prep + ref_state),
    ('refst', 'OSO측정 36. 순찰대1 대피 상태', ref_state),
    ('refclr', 'OSO측정 37. 강한 적 없애기', ref_clear + ref_state),
    ('ar', 'OSO측정 38. 자동 보충 켜기(목표 450, 하루 7), 자금 100만', ['assign oso_lv_barracks 2', 'assign oso_ar_on 1', 'assign oso_ar_target 450', 'assign oso_ar_day 7', 'assign oso_funds 1000000'] + day_state),
    ('t16', 'OSO측정 39. P16 자동 판정', t9(T16)),
    ('lv', 'OSO측정 40. 마구간 1·보급 1·훈련장 2, 자금 10만', ['assign oso_lv_stable 1', 'assign oso_lv_supply 1', 'assign oso_lv_training 2', 'assign oso_funds 100000', 'assign oso_suspended 0',
      'assign order_stronghold_upgrade_days 0'] + day_state),
    ('dlg', 'OSO측정 41. 관리인 대화 열기', ['call_script enter_court current_town', 'change_screen_map_conversation trp_order_constable']),
    ('t17', 'OSO측정 42. P17 자동 판정', t9(T17)),
    ('sset', 'OSO측정 43. 저장 시험 값 넣기', sset),
    ('sget', 'OSO측정 44. 저장 시험 판정', t9(sget)),
    ('trn', 'OSO측정 45. 담당자 보너스 실측', trn),
    ('stk', 'OSO측정 46. 창고 2·무기고 1, 창고에 칼 2·말 1, 자금 10만', ['assign oso_lv_storage 2', 'assign oso_lv_armory 1', 'assign oso_funds 100000', 'assign oso_suspended 0', f'troop_clear_inventory {ST}',
      f'troop_add_item {ST} itm_sword_medieval_a 0', f'troop_add_item {ST} itm_sword_medieval_a 0', f'troop_add_item {ST} itm_sumpter_horse 0'] + day_state),
    ('xp', 'OSO측정 47. 원정 순찰대 60명', OPREP + ['call_script oso_op_xset 0 0', 'call_script oso_op_set_ai 0'] + XSTATE),
    ('xpst', 'OSO측정 48. 원정 상태', XSTATE),
    ('t18', 'OSO측정 50. P18 자동 판정', t9(T18)),
    ('x30', 'OSO측정 51. 30일 준비(무기고 건설·훈련비·원정 300명)', X30 + X30ST),
    ('x30st', 'OSO측정 52. 30일 상태', X30ST),
    ('rest', 'OSO측정 53. 쉬기(30일, 빠르게)', REST30),
    ('bat', 'OSO측정 54. 실제 전투 3개 준비', BAT + BATST),
    ('batst', 'OSO측정 55. 실제 전투 상태', BATST),
    ('refch', 'OSO측정 56. 순찰대1 복귀 중 쫓아오는 강한 적', ref_prep + [f'troop_get_slot :l21 {ST} 98', f'troop_get_slot :l20 {PST} 0', 'party_set_ai_behavior :l21 4', 'party_set_ai_object :l21 :l20'] + ref_state),
    ('refpa', 'OSO측정 59. 같은 상황, 적이 거점 주변을 돌며 스스로 쫓음', ref_prep + [f'troop_get_slot :l21 {ST} 98', f'troop_get_slot :l20 {ST} 97', 'party_set_ai_behavior :l21 3', 'party_set_ai_object :l21 :l20',
      'party_set_ai_patrol_radius :l21 4', 'party_set_ai_initiative :l21 100', 'party_set_aggressiveness :l21 15', 'party_set_courage :l21 15'] + ref_state),
    ('refini', 'OSO측정 61. 순찰대1 자동 판단 0으로(측정)', [f'troop_get_slot :l20 {PST} 0', 'party_set_ai_initiative :l20 0'] + ref_state),
    # 임무 중인 순찰대를 쫓는 강한 적: 판단 한 번(상태 7), 그 뒤 step으로 시간을 흘려 본다
    ('retch', 'OSO측정 70. 순찰대1 임무 중 쫓아오는 강한 적(상태 7 확인)', ref19 + [f'troop_set_slot {PST} 8 1', f'troop_set_slot {PST} 13 0', *chase, 'call_script oso_op_tick'] + ref_state),
    ('t19', 'OSO측정 71. P19 자동 판정', t9(T19)),
    # P20 뒤 게임 내 확인(OSO_16 4절)
    ('w93', 'OSO측정 80. 정지 중 걸어서 돌아오는 순찰대1(A93)', [*OPREP, 'assign oso_c_op_avoid 0', f'troop_get_slot :l21 {PST} 0', 'assign :l22 0', 'try_for_range :l23 0 200', 'eq :l22 0', f'party_relocate_near_party :l21 {SH} 15',
      f'store_distance_to_party_from_party :l24 :l21 {SH}', 'gt :l24 9', 'assign :l22 1', 'end_try', f'troop_set_slot {PST} 8 2', 'assign oso_suspended 1', 'call_script oso_op_set_ai 0'] + op_state),
    ('x7', 'OSO측정 81. 기본 기간 원정 300명', [*[x.replace('60', '300') if x in (f'party_add_members {SH} :l40 60', f'troop_set_slot {PST} 202 60', f'troop_set_slot {PST} 1 60') else x for x in OPREP],
      'assign oso_c_op_avoid 0', 'assign oso_c_op_pris 100000', 'assign oso_funds 100000000', f'troop_set_slot {PST} 7 1', 'call_script oso_op_xset 0 0', 'call_script oso_op_set_ai 0'] + XSTATE),
    ('day1', 'OSO측정 82. 1일 쉬기', ['assign auto_enter_town current_town', 'assign g_town_visit_after_rest 0', 'assign g_last_rest_center current_town', 'assign g_last_rest_payment_until -1', 'rest_for_hours_interactive 24 20 0', 'change_screen_return']),
    ('found', 'OSO측정 83. 주둔군을 추대 직후 구성으로(임금 무료, R12)', ['call_script oso_validate 0', 'assign :l1 reg1', 'assign :l2 reg2', *empty19, f'party_add_members {SH} :l1 50', f'party_add_members {SH} :l2 80', f'party_add_members {SH} trp_mercenary_armcrossbow 100',
      f'party_add_members {SH} trp_mercenary_swordsman 100', 'assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_funds 1000000', 'assign oso_lv_barracks 5', 'jump_to_menu menu_stronghold']),
    ('retgo', 'OSO측정 84. 쫓던 적을 먼 도시로 보냄(임무 재개, R1)', [f'troop_get_slot :l21 {ST} 98', 'assign :l22 0', 'assign :l23 0', 'try_for_range :l24 p_town_1 p_castle_1', 'store_distance_to_party_from_party :l25 :l21 :l24', 'gt :l25 :l23',
      'assign :l23 :l25', 'assign :l22 :l24', 'end_try', 'party_set_ai_initiative :l21 0', 'party_set_ai_behavior :l21 1', 'party_set_ai_object :l21 :l22'] + ref_state),
    ('fast', 'OSO측정 85. 임무 중인 보병 순찰대를 쫓는 빠른 기병(R35)', [x.replace(':l1 30', 'trp_mercenary_swordsman 30') if x == f'party_add_members {SH} :l1 30' else f'troop_set_slot {PST} 201 trp_mercenary_swordsman' if x == f'troop_set_slot {PST} 201 :l1'
      else 'party_add_members :l8 :l1 30' if x == 'party_add_members :l8 :l1 150' else x for x in ref19] + [f'troop_set_slot {PST} 8 1', f'troop_set_slot {PST} 13 0', *chase, 'party_set_ai_initiative :l8 0', 'call_script oso_op_tick'] + ref_state),
    ('bes', 'OSO측정 86. 실제로 포위된 거점의 대피 제외', [*OPREP, 'assign :l20 0', 'assign :l21 0', 'try_for_range :l22 p_town_1 p_village_1', 'party_get_slot :l23 :l22 54', 'gt :l23 0', 'party_is_active :l23', 'val_add :l20 1', 'assign :l21 :l22', 'end_try',
      'assign reg13 -1', 'assign reg14 -1', 'try_begin', 'gt :l21 0', 'store_faction_of_party :l24 :l21', 'call_script oso_op_faction', 'party_set_faction :l21 reg0', f'troop_get_slot :l25 {PST} 0', 'party_relocate_near_party :l25 :l21 1',
      'call_script oso_op_refuge 0 p_main_party', 'assign :l26 reg0', 'party_get_slot :l23 :l21 54', 'party_set_slot :l21 54 -1', 'call_script oso_op_refuge 0 p_main_party', 'assign :l27 reg0', 'party_set_slot :l21 54 :l23', 'party_set_faction :l21 :l24',
      'assign reg13 :l26', 'assign reg14 :l27', 'end_try', 'assign reg11 :l20', 'assign reg12 :l21', 'assign reg15 0', 'call_script oso_op_clear 0', 'display_message qstr_oso5_bes']),
    ('sie', 'OSO측정 87. 영주 부대에 성 포위를 명령', ['assign :l20 0', 'try_for_parties :l21', 'eq :l20 0', 'party_is_active :l21', 'party_slot_eq :l21 0 13', '!party_is_in_any_town :l21', 'party_get_battle_opponent :l27 :l21', '!ge :l27 0', 'store_faction_of_party :l22 :l21',
      'try_for_range :l23 p_castle_1 p_village_1', 'eq :l20 0', 'store_faction_of_party :l24 :l23', 'store_relation :l25 :l22 :l24', '!ge :l25 0', 'party_slot_eq :l23 54 -1', 'party_add_members :l21 trp_dshar_djaha 300', 'party_relocate_near_party :l21 :l23 1',
      'call_script party_set_ai_state :l21 1 :l23', 'assign :l20 :l21', 'assign :l26 :l23', 'end_try', 'end_try', 'assign reg11 :l20', 'assign reg12 :l26', 'assign reg13 0', 'assign reg14 0', 'display_message qstr_oso5_bes']),
    *PTW_OPTS,
    ('t20', 'OSO측정 72. P20 자동 판정', t9(T20)),
    ('b20', 'OSO측정 73. 훈련장 공사를 완공 직전(0시간)으로', ['call_script oso_validate 0', 'assign order_stronghold_upgrade_days 0', 'assign oso_funds 100000', 'assign oso_build_fac 0', 'assign oso_lv_training 0', 'call_script oso_build_start 2',
      'store_current_hours oso_build_done', 'jump_to_menu menu_stronghold']),
    ('step', 'OSO측정 60. 1시간 쉬기', ['assign auto_enter_town current_town', 'assign g_town_visit_after_rest 0', 'assign g_last_rest_center current_town', 'assign g_last_rest_payment_until -1', 'rest_for_hours_interactive 1 5 0', 'change_screen_return']),
    ('many', 'OSO측정 57. 주둔군에 병종 14개 3명씩', ['assign order_stronghold_upgrade_days 0', 'assign oso_suspended 0', 'assign oso_lv_barracks 5', 'assign :l0 0', 'try_for_range :l1 trp_rav_recruit trp_dshar_djaha',
      '!ge :l0 14', '!troop_is_hero :l1', f'party_add_members {SH} :l1 3', 'val_add :l0 1', 'end_try']),
    ('susp', 'OSO측정 58. 병영 2·정지, 주둔군 420명으로', ['call_script oso_validate 0', 'assign :l1 reg1', 'assign oso_lv_barracks 2', 'assign oso_suspended 1', 'assign order_stronghold_upgrade_days 0',
      f'party_get_num_companions :l0 {SH}', 'store_sub :l0 420 :l0', 'try_begin', 'gt :l0 0', f'party_add_members {SH} :l1 :l0', 'end_try', 'jump_to_menu menu_stronghold']),
    ('cko', 'OSO측정 31. CKO 소속으로', ['troop_set_slot trp_player 162 trp_player_knight', 'jump_to_menu menu_stronghold']),
    ('phx', 'OSO측정 32. 불사조 소속으로', ['troop_set_slot trp_player 162 trp_phoenix_knight', 'jump_to_menu menu_stronghold']),
]
keys = sys.argv[3].split(',') if len(sys.argv) > 3 else [*[o[0] for o in options], 'head']
options = [o for o in options if o[0] in keys]
M = read_lines(os.path.join(src, 'menus.txt'))
i = next(k for k, x in enumerate(M) if x.startswith('menu_stronghold '))
h = M[i].split(); n0 = int(h[-1])
if 'head' in keys:
    # 메뉴 머리 실행 횟수: 빈 시험 슬롯 960. 머리가 쓰는 값은 건드리지 않는다(reg11은 되돌린다)
    ops, j = parse_block(h, 4); assert j == len(h) - 1
    cnt = [f'troop_get_slot :l99 {ST} 960', 'val_add :l99 1', f'troop_set_slot {ST} 960 :l99', 'assign :l98 reg11', 'assign reg11 :l99', 'display_message qstr_oso5_head', 'assign reg11 :l98']
    M[i] = ' '.join(h[:4] + block_tokens(assemble(cnt, amod, 'head') + ops) + [str(n0)])
M[i] = M[i][:M[i].rfind(h[-1])] + str(n0 + len(options))
line = ''.join(f'mno_oso5_{a} 0 {txt("{!}" + b)} {blk(c, a)} . ' for a, b, c in options)
M[i + 1] = ' ' + line + M[i + 1].lstrip()
# 야영 메뉴 맨 위: 요새 옆으로 이동(시험 세이브가 요새에서 멀 때)
i = next(k for k, x in enumerate(M) if x.startswith('menu_camp '))
h = M[i].split(); M[i] = M[i][:M[i].rfind(h[-1])] + str(int(h[-1]) + 1)
M[i + 1] = ' ' + f'mno_oso5_go 0 {txt("{!}OSO측정 0. 요새 옆으로 이동")} ' + blk(['party_relocate_near_party p_main_party p_snake_stronghold 1', 'start_encounter p_snake_stronghold',
    'change_screen_map'], 'go') + ' . ' + M[i + 1].lstrip()
write_lines(os.path.join(out, 'menus.txt'), M)
print(f'메뉴 옵션 {n0}->{n0 + len(options)}, 빠른 문자열 {qbase}->{qbase + len(msgs)}')
