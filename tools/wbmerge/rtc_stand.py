"""R안. 정지한 병사의 개별 위치를 기존 줄 유지·해제 경로에 넘긴다."""
import rtc_patch as R
from port_items import PortError

# 기존 기대 명령 슬롯의 규약은 명령 번호 + 1이다. 보통 줄세움은 0을 쓴다.
PIN = R.ORD_STAND + 1


def pin_new():
    """현재 위치를 저장한다. 이동 중인 줄의 재지정이나 병종별 별도 명령에는 쓰지 않는다."""
    return [
        *R.SP.not_pushing(':l8'), f'agent_slot_eq :l8 {R.SLOT_ROUT} 0',
        f'agent_slot_eq :l8 {R.KD.SLOT_KG} 0',
        f'agent_get_position {R.P_R1} :l8',
        'agent_clear_scripted_mode :l8', f'agent_set_scripted_destination :l8 {R.P_R1} 1',
        *R.keep_slots(':l8', ':l71', R.P_R1, ':l72'),
        # 불규칙한 현재 자리이므로 기존 전열 뒤에 증원을 보내지 않는다.
        f'agent_set_slot :l8 {R.SLOT_TP} 0', f'agent_set_slot :l8 {R.SLOT_TN} 0',
    ]


def pin_group():
    # :l0 팀, :l5 대형, :l6 비트, :l9 플레이어. 지휘관의 실제 몸은 제외한다.
    return [
        'assign :l73 0', 'assign :l74 0', 'assign :l75 0', 'store_add :l71 :l5 1',
        'try_for_agents :l8', *R.friend(':l8', ':l0'), '!eq :l8 :l9', 'eq :l3 :l5',
        *pin_new(), 'val_add :l73 1', f'position_get_x :l72 {R.P_R1}', 'val_add :l74 :l72',
        f'position_get_y :l72 {R.P_R1}', 'val_add :l75 :l72', 'end_try',
        *R.iff('gt :l73 0', 'val_div :l74 :l73', 'val_div :l75 :l73',
               *R.SP.chain(':l5', range(9), lambda k: [
                   f'assign rtc_cx{k} :l74', f'assign rtc_cy{k} :l75',
                   *R.iff(f'!eq rtc_pk{k} 1', f'assign rtc_cw{k} rtc_yaw'),
                   f'assign rtc_pk{k} 1']),
               f'store_add :l70 :l5 {R.KD.S_BO}', f'agent_set_slot :l9 :l70 {PIN}',
               'val_or rtc_bh :l6')
    ]


def settle(ops, text, asm):
    target = f'team_give_order :l0 :l5 {R.ORD_STAND}'
    if text.count(target) != 1 or text[-6:-3] != [target,'call_script rtc_un_fix','set_show_messages 1']:
        raise PortError('재편성 정지 경로 변경')
    return ops[:-3]+asm(pin_group())+ops[-3:]


def watch(ops, text, asm):
    # 기존 명령 해제 후 B 키·제자리 사수에만 등록. 매 프레임 호출(인자 0)은 건드리지 않는다.
    if text[0]!='store_script_param_1 :l20' or text.count('eq :l20 1')!=18:
        raise PortError('줄 해제 경로 변경')
    extra = R.iff('eq :l20 1', 'eq rtc_cam 1', '!eq rtc_dep 2', *R.SP.ME,
                  'agent_get_team :l0 :l9', 'set_fixed_point_multiplier 100',
                  *R.per_div(':l5', ':l6', 'class_is_listening_order :l0 :l5',
                             'team_get_movement_order :l70 :l0 :l5',f'eq :l70 {R.ORD_STAND}',
                             *pin_group()))
    return ops+asm(extra)


def cards(ops, text, asm):
    key = 'str_store_string 3 qstr_rtc_o_line'
    if text.count(key)!=1:
        raise PortError('부대 카드 명령 분기 변경')
    i = text.index(key)
    # 정지 표기는 그대로 두되 개인 목표는 계속 지킨다.
    guard = [f'store_add :l70 :l30 {R.KD.S_BO}', f'!agent_slot_eq :l9 :l70 {PIN}']
    return ops[:i]+asm(guard)+ops[i:]


def join(ops, text, asm):
    # 정지 중인 대형에 들어온 증원만 한 번 등록한다. 0.5초 주기 순회를 재사용한다.
    result = list(ops)
    for k in reversed(range(9)):
        token = f'agent_slot_eq :l8 {R.SLOT_TK} {k+1}'
        if text.count(token)!=1:
            raise PortError('증원 경로 변경')
        i = text.index(token)
        # 현재 위치를 등록해도 TP=0이라 원래의 줄 뒤 배치는 건너뛴다.
        code = R.iff(f'agent_slot_eq :l9 {R.KD.S_BO+k} {PIN}',
                     f'agent_slot_eq :l8 {R.SLOT_TK} 0', *R.friend(':l8', ':l0'),
                     f'eq :l3 {k}', '!eq :l8 :l9', '!eq :l8 rtc_dec',
                     f'assign :l71 {k+1}', *pin_new())
        result[i:i] = asm(code)
    return result


PATCHES = {'rtc_un_settle':settle, 'rtc_line_watch':watch, 'rtc_cards':cards, 'rtc_line_join':join}
