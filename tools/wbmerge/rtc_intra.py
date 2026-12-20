"""Post-process the verified battle a3 module. Squad IDs never become engine troop IDs."""
from pathlib import Path
import hashlib
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rtc_patch as R
from rtc_patch import KD as K, SP as S, UN as U
import pf_hooks as H
from wbfmt import load_names, parse_block, block_tokens
from rtc_battle import row_of
from port_items import PortError

iff, E, get, put = R.iff, 'else_try_begin', U.get, U.put
# Agent-local identity, independent of transient command assignment (1229).
ID, HOME = 1230, 1231
# Above terrain/marker storage. Each record has 16 command fields, 40 queue
# fields, an independent scratch row and space for selection order.
LIMIT, SERIAL, EDIT, SNAP, FLOOR, TO_N, CHOICE, EPOCH, REV, JOIN, RES, REF = range(18000,18012)
BASE, STEP, ROW, ORDER = 20000, 64, 56, 59
UNIT = 10000
TEXT = {
    'marker':'{s1} {reg8}조',
    'row':'{s5} {reg8}조', 'head':'{reg1} {s1}  {reg2}명  {reg3}종 / {reg9}줄',
    'single':'{reg4}번 / {s5} {reg2}명   개별 명령 {reg3}',
    'multi':'{reg4}번 / {reg1}묶음 / {reg2}명   개별 명령 {reg3}',
    'many':'{reg5}개 부대 / {reg1}묶음 / {reg2}명   개별 명령 {reg3}',
    'changed':'대상이 바뀌었습니다. 다시 확인하세요.',
    'invalid':'같은 부대, 같은 병종의 조를 둘 이상 고르세요.',
    'min':'조별 최소 인원', 'common':'모든 병종 공통', 'apply':'적용', 'prev':'이전', 'next':'다음',
    'config':'모든 저장에 적용 / 다음 전투부터 사용',
    'max':'200명 기준 최대 {reg2}개 조', 'unable':'200명 기준 분할 불가',
    'default':'squadmin', 'inside':'부대 안', 'dest':'보낼 곳',
    'balance':'{reg1}번 남음 {reg2}명 / {reg3}번 새 조 {reg4}명',
    'minimum':'최소 {reg5}명 / {reg6}명부터 분할 가능',
    'split':'{reg1}번 / {s5} {reg2}명 / 최소 {reg5}명',
    'confirm':'나누기', 'merge':'합치기', 'sum':'{reg1}개 조 / 합계 {reg2}명',
    'target':'{reg1}번 부대', 'release':'선택한 조의 개별 명령과 예약 해제',
    'warning':'해당 부대의 조와 예약 해제', 'flag':'{reg1}번 {reg8}조 / {reg2}',
    'wait':'원래 조의 예약 해제 / 증원 제외',
    'limit':'최소 인원에 맞게 조정하세요.', 'range':'1~9999 사이로 입력하세요.',
}
def q(k):
    return 'qstr_ri_'+k


def sub(ops, before, after, expected=1):
    """Replace complete, counted operation sequences only."""
    if isinstance(before,str):
        before=[before]
    hits=[i for i,x in enumerate(ops) if x==before[0] and ops[i:i+len(before)]==before]
    if len(hits)!=expected:
        raise PortError(f'expected {expected}, got {len(hits)}: {before[:2]}')
    for i in reversed(hits):
        ops[i:i+len(before)]=after


def rec(out, index, off=0):
    return U.base(out,index,BASE+off,STEP)


def loop(g,b,*body):
    return [*get(':l85',LIMIT),f'try_for_range {g} 0 :l85',*rec(b,g),*body,'end_try']


def token(a, out, d):
    return [f'agent_get_troop_id {out} {a}', f'agent_get_slot :l86 {a} {ID}',
            *iff('gt :l86 0',f'store_add :l87 {d} 1',f'agent_slot_eq {a} {HOME} :l87',
                 f'store_mod :l87 :l86 {UNIT}',f'eq :l87 {out}',f'assign {out} :l86')]


def name(code):
    return [f'store_mod :l86 {code} {UNIT}', 'str_store_troop_name 5 :l86',
            f'store_div reg8 {code} {UNIT}', *iff('gt reg8 0',f'str_store_string 5 {q("row")}')]


def valid(a,team):
    return [*R.friend(a,team),f'!eq {a} :l9',f'!eq {a} rtc_dec',
            f'agent_slot_eq {a} {R.SLOT_ROUT} 0', *S.not_pushing(a)]


def kd_ops(n, ops):
    """Replace the old 16-bit mask with selector 1 (current) or index+2 (one).
    Never feed an expanded bit mask to a 32-bit Warband operation.
    """
    if n=='rtc_kd_find':
        sub(ops,'ge :l11 0', [*iff('eq :l11 -1', *get(':l11',LIMIT),
            'store_add :l84 :l11 1', *put(LIMIT,':l84'))])
    if n=='rtc_kd_tidy':
        sub(ops,'eq :l13 0',['eq :l13 0',*K.rd(':l14',':l11',K.K_TRP),f'!ge :l14 {UNIT}'])
    if n=='rtc_kd_find':
        sub(ops,'eq :l18 0',['eq :l18 0',*K.rd(':l19',':l13',K.K_TRP),f'!ge :l19 {UNIT}'])
    if n=='rtc_kd_sel':
        sub(ops,'team_set_order_listener :l0 -1', [
            *get(':l81',CHOICE),'val_add :l81 1',*put(CHOICE,':l81'),
            *K.wr(':l5',ORDER,':l81'),'team_set_order_listener :l0 -1'])
    if n=='rtc_kd_watch':
        sub(ops,'assign :l2 0',['assign :l2 0',*[o for i in range(9) for o in put(18100+i,0)]])
        sub(ops,'val_add :l21 :l14',[
            'store_add :l74 :l97 18100',f'store_div :l73 :l13 {UNIT}',
            *iff('gt :l21 0','assign :l73 0'),'agent_set_slot :l9 :l74 :l73','val_add :l21 :l14'])
        i=ops.index('assign :l14 0')
        j=ops.index(f'val_add :l15 {U.H_PICK}',i)
        ops[i:j]=[*U.base(':l15',':l97',U.HD,U.HW),*K.rd(':l14',':l11',60)]
    if n=='rtc_kd_names':
        sub(ops,'str_store_troop_name 5 :l13',name(':l13'))
        for s in ['single','multi','many']:
            sub(ops, f'str_store_string 1 qstr_rtc_k_{s}',[f'str_store_string 1 {q(s)}'])
    if n=='rtc_tip':
        sub(ops,'str_store_troop_name 5 :l40',name(':l40'))
        i=ops.index('assign :l45 0')
        ops[i:i]=['call_script rtc_ri_rows :l30','assign :l37 reg0','assign :l75 reg1']
        sub(ops,['store_mul :l41 :l39 2','val_add :l41 :l38'],rec(':l41',':l39',ROW),2)
        sub(ops,'str_store_string 2 qstr_rtc_k_head',
            ['assign reg9 :l47','assign reg3 :l75','try_begin','eq reg3 reg9',
             'str_store_string 2 qstr_rtc_k_head',E,f'str_store_string 2 {q("head")}','end_try'])
    if n=='rtc_kd_tick':
        sub(ops,'agent_get_troop_id :l4 :l8', [*S.not_pushing(':l8'),*token(':l8',':l4',':l3')])
        i=ops.index('agent_get_division :l3 :l8')+1
        ops[i:i]=[*token(':l8',':l4',':l3'),*K.rd(':l84',':l11',K.K_TRP)]
    if n in ('rtc_kd_place','rtc_kd_charge','rtc_kd_stand','rtc_kd_form'):
        sub(ops,'agent_get_troop_id :l4 :l8', [*S.not_pushing(':l8'),*token(':l8',':l4',':l3')],
            2 if n=='rtc_kd_place' else 1)
    if n=='rtc_kd_ui':
        sub(ops,'call_script rtc_kd_sel :l0 :l3 :l5 :l2',[
            'call_script rtc_ri_count :l0 :l3 :l5','gt reg0 0','call_script rtc_kd_sel :l0 :l3 :l5 :l2'])
    if n=='rtc_kd_tick':
        sub(ops,'!or:eq :l3 :l12',['!or:eq :l84 :l4','!or:eq :l3 :l12'])
    for dst in (':l4',':l40',':l21'):
        seq=K.picked(dst)
        if seq[0] in ops and any(ops[i:i+len(seq)]==seq for i in range(len(ops)) if ops[i]==seq[0]):
            sub(ops,seq,[f'assign {dst} 1'])
    out=[]
    i=0
    while i<len(ops):
        op=ops[i]
        a=op.split()
        if op.startswith('try_for_range ') and op.endswith(' 0 16'):
            g=a[1]
            out.extend([*get(':l85',LIMIT),f'try_for_range {g} 0 :l85'])
            if ops[i+1]=='try_begin' and ops[i+2].startswith('eq ') and ops[i+5].startswith('val_mul '):
                bit=ops[i+2].split()[1]
                i+=6
                out.append(f'store_add {bit} {g} 2')
                if ops[i+1].startswith('store_and :l12 '):
                    mask=ops[i+1].split()[2]
                    out.extend([*rec(':l83',g,K.K_SEL),'agent_get_slot :l82 :l9 :l83',
                                *iff(f'!eq {mask} 1','assign :l82 0',*iff(f'eq {mask} {bit}','assign :l82 1')),
                                'eq :l82 1'])
                    i+=2
        elif op.startswith('val_add ') and a[-1]=='4150':
            assert out[-1].startswith('store_mul '+a[1]+' ') and out[-1].endswith(' 16')
            out[-1]=out[-1][:-2]+str(STEP)
            out.append(f'val_add {a[1]} {BASE}')
        elif op.startswith('val_add ') and a[-1]=='1740':
            index=out[-1].split()[1]
            out.extend(rec(a[1],index,16-9*STEP))
        else:
            out.append(op)
        i+=1
    return out

LINK = 1232
def assign_group(a,code,div,index):
    return [f'agent_set_slot {a} {ID} {code}', f'store_add :l78 {div} 1',
            f'agent_set_slot {a} {HOME} :l78',f'store_add :l78 {index} 1',f'agent_set_slot {a} {LINK} :l78']


def forget(a):
    return [f'agent_set_slot {a} {k} 0' for k in (ID,HOME,LINK)]


def census():
    # Cache stable membership on each agent. Unassigned reinforcements
    # use the lowest surviving squad of this troop in their final division.
    inc = [*K.rd(':l74',':l71',60),'val_add :l74 1',*K.wr(':l71',60,':l74')]
    return ['store_script_param_1 :l0', *iff(*S.ME,*get(':l70',LIMIT),'gt :l70 0',
        *loop(':l72',':l71',*K.wr(':l71',60,0)),
        'try_for_agents :l8', *valid(':l8',':l0'),*token(':l8',':l4',':l3'),
        f'agent_get_slot :l72 :l8 {LINK}','val_sub :l72 1','assign :l73 0','store_add :l75 :l3 1',
        *iff('is_between :l72 0 :l70',*rec(':l71',':l72'), 'agent_slot_eq :l9 :l71 :l75',
             *K.rd(':l76',':l71',1),'eq :l76 :l4','assign :l73 1',*inc),
        'eq :l73 0', *forget(':l8'), 'end_try',
        'try_for_agents :l8',f'agent_slot_eq :l8 {LINK} 0',*valid(':l8',':l0'),
        'agent_get_troop_id :l4 :l8','store_add :l75 :l3 1','assign :l73 -1',
        *loop(':l72',':l71','agent_slot_eq :l9 :l71 :l75',*K.rd(':l76',':l71',1),
              f'store_mod :l77 :l76 {UNIT}','eq :l77 :l4',
              *K.rd(':l74',':l71',60),'or:eq :l76 :l4','gt :l74 0',
              'or:eq :l73 -1','gt :l79 :l76','assign :l73 :l72','assign :l79 :l76'),
        'ge :l73 0',*rec(':l71',':l73'),*inc,*assign_group(':l8',':l79',':l3',':l73'),'end_try',
        'assign :l80 0',*loop(':l72',':l71','!agent_slot_eq :l9 :l71 0',
            'try_begin',*K.rd(':l74',':l71',60),'eq :l74 0','agent_set_slot :l9 :l71 0',
            *K.wr(':l71',16,0),*K.wr(':l71',2,0),*K.wr(':l71',3,0),*put(U.S_DIRTY,1),
            E,'store_add :l80 :l72 1','end_try'), *put(LIMIT,':l80'), 'call_script rtc_kd_tidy')]


def rows():
    add=[*rec(':l21',':l20',ROW),'agent_set_slot :l9 :l21 :l17','val_add :l21 1',
         'agent_set_slot :l9 :l21 :l18','val_add :l20 1']
    return ['store_script_param_1 :l0','assign :l20 0','assign :l22 0', *iff(*S.ME,
        *U.base(':l10',':l0',U.HD,U.HW),'agent_get_slot :l11 :l9 :l10',
        *U.base(':l12',':l0',U.LS,2*U.TMAX),'store_add :l23 :l0 1',
        'try_for_range :l13 0 :l11','agent_get_slot :l14 :l9 :l12','val_add :l12 1',
        'agent_get_slot :l15 :l9 :l12','val_add :l12 1','gt :l15 0','val_add :l22 1',
        'assign :l16 :l20',
        *loop(':l24',':l25','agent_slot_eq :l9 :l25 :l23',*K.rd(':l17',':l25',1),
              f'ge :l17 {UNIT}',f'store_mod :l19 :l17 {UNIT}','eq :l19 :l14',
              *K.rd(':l18',':l25',60),'gt :l18 0',*add),
        'eq :l16 :l20','assign :l17 :l14','assign :l18 :l15',*add,'end_try'),
        'assign reg0 :l20','assign reg1 :l22']


def count():
    return ['store_script_param_1 :l0','store_script_param_2 :l1','store_script_param :l5 3',
            'assign reg0 0',*iff(*S.ME,'try_for_agents :l8',*valid(':l8',':l0'),'eq :l3 :l1',
                         *token(':l8',':l4',':l3'),'eq :l4 :l5','val_add reg0 1','end_try')]


def selected():
    # reg0 selected rows, reg1 division, reg2 first identity, reg3 count, reg4 troop, reg5 revision.
    return ['assign reg0 0','assign reg1 -1','assign reg2 0','assign reg3 0','assign reg4 -1','assign reg5 0',
        *iff(*S.ME,'assign :l22 0','assign :l23 0',
          *loop(':l10',':l11',*K.rd(':l12',':l11',0),'gt :l12 0','val_sub :l12 1',
            *K.rd(':l13',':l11',2),'eq :l13 1',*K.rd(':l14',':l11',1),
            f'store_mod :l15 :l14 {UNIT}',*K.rd(':l16',':l11',ORDER),
            *iff('gt reg0 0','!or:eq :l12 reg1','!eq :l15 reg4','assign :l23 1'),
            *iff('or:eq reg0 0','gt :l22 :l16','assign reg1 :l12','assign reg2 :l14',
                 'assign reg4 :l15','assign :l22 :l16'),
            'val_add reg0 1', *K.rd(':l17',':l11',60),'val_add reg3 :l17','val_add reg5 :l16'),
          *iff('eq :l23 1','assign reg0 -1'))]


def new_group():
    # Source of ID allocation is per troop, not the number of command records.
    return ['store_script_param_1 :l0','store_script_param_2 :l1',*iff(*S.ME,
        'assign :l12 0',*loop(':l10',':l11','!agent_slot_eq :l9 :l11 0',
              *K.rd(':l13',':l11',1),f'store_mod :l14 :l13 {UNIT}','eq :l14 :l1',
              f'val_div :l13 {UNIT}','val_max :l12 :l13'),
        'val_add :l12 1',f'val_mul :l12 {UNIT}','val_add :l12 :l1',
        'call_script rtc_kd_find :l0 :l12 1','assign reg1 :l12')]


def promote():
    # Give all previously ungrouped men of this troop a first ID before appending a squad.
    return ['store_script_param_1 :l0','store_script_param_2 :l1','store_script_param :l5 3',
        'assign :l10 -1','assign :l11 :l5',*iff(*S.ME,
          'try_for_agents :l8',*valid(':l8',':l0'),'eq :l3 :l1',*token(':l8',':l4',':l3'),
          'eq :l4 :l5',
          *iff('eq :l10 -1','call_script rtc_kd_find :l1 :l5 0','assign :l12 reg0',
             'call_script rtc_ri_new :l1 :l5','assign :l10 reg0','assign :l11 reg1',
             *iff('ge :l12 0',*rec(':l13',':l12'),*K.wr(':l13',1,':l11'),
                  *rec(':l14',':l10'),'agent_set_slot :l9 :l14 0','assign :l10 :l12')),
          *assign_group(':l8',':l11',':l1',':l10'),'end_try'),
        'assign reg0 :l10','assign reg1 :l11']


def pin():
    # Preserve the deployment target when changing membership. In combat, stand at the current point.
    stand=K.stand(R)
    a=stand.index('agent_clear_scripted_mode :l8')
    b=stand.index('end_try',a)
    stand[a:b]=['try_begin','eq rtc_dep 2', *R.dep_target(':l8'),
        f'agent_set_slot :l8 {R.DEP_SET} 1',
        f'agent_set_scripted_destination_no_attack :l8 {R.P_PK} 1',
        *R.keep_slots(':l8',':l27',R.P_PK,':l26'),f'agent_set_slot :l8 {K.SLOT_KG} :l28',
        f'agent_set_slot :l8 {R.SLOT_TN} :l22',E,*stand[a:b],'end_try']
    return kd_ops('rtc_kd_stand',stand)

def split():
    # Reuse the a3 camera-space ranking and tie break, after narrowing its source.
    src=S.un_split(R)
    start=src.index('set_fixed_point_multiplier 100')
    end=src.index('try_begin',start)
    rank=src[start:end]+['eq :l3 :l1',*valid(':l8',':l0'),*token(':l8',':l4',':l3'),'eq :l4 :l22']
    # :l3 has already been filled by friend().
    rank+=src[src.index(f'agent_get_position {R.P_PK} :l8',end):src.index('eq :l27 0')-1]
    rank+=['assign :l40 :l24',*src[src.index('assign :l28 0'):src.index('assign :l35 1')]]
    take=src[src.index('try_for_agents :l8',src.index('call_script rtc_un_clear :l0 :l35')+1):src.index('call_script rtc_un_put :l8 :l25 1')]
    return ['store_script_param_1 :l0','store_script_param_2 :l1','store_script_param :l22 3',
        'store_script_param :l24 4','store_script_param :l25 5','store_script_param :l60 6',
        'assign :l50 0', *iff(*S.ME,'is_between :l1 0 9','is_between :l25 0 9',
        f'store_mod :l61 :l22 {UNIT}','!troop_is_hero :l61','gt :l60 0',*rank,
        'ge :l24 :l60','store_sub :l62 :l26 :l24','ge :l62 :l60',
        'try_begin',f'!ge :l22 {UNIT}','call_script rtc_ri_promote :l0 :l1 :l61',
        'assign :l63 reg0','assign :l22 reg1',E,'call_script rtc_kd_find :l1 :l22 0','assign :l63 reg0','end_try',
        'ge :l63 0',*iff('!eq :l25 :l1','call_script rtc_ri_promote :l0 :l25 :l61'),
        'call_script rtc_ri_new :l25 :l61','assign :l64 reg0','assign :l65 reg1',
        *take,*iff('!eq :l1 :l25','call_script rtc_un_put :l8 :l25 1'),
        *assign_group(':l8',':l65',':l25',':l64'),'end_try',
        'store_add :l63 :l63 2','store_add :l64 :l64 2',
        'call_script rtc_ri_pin :l0 :l63','call_script rtc_ri_pin :l0 :l64',
        'call_script rtc_kd_sel :l0 :l25 :l65 0','assign :l50 :l24',
        'call_script rtc_ri_done :l0 :l25'), 'assign reg0 :l50']


def done():
    return ['store_script_param_1 :l0','store_script_param_2 :l1',*iff(*S.ME,
        *put(S.S_W,0),*put(EDIT,0),*put(S.S_ANY,1),*put(U.S_DIRTY,1),
        'store_add :l6 :l1 1',*put(U.S_TIP,':l6'),'assign rtc_mkf -1','call_script rtc_count :l0',
        'call_script rtc_ri_rows :l1','assign :l10 reg0','call_script rtc_ri_selected',
        'try_for_range :l11 0 :l10',*rec(':l12',':l11',ROW),'agent_slot_eq :l9 :l12 reg2',
        *put(U.S_LTOP,':l11'),'end_try','assign rtc_mkf -1')]


def merge():
    return ['store_script_param_1 :l0',*iff(*S.ME,'call_script rtc_ri_selected','ge reg0 2',
        'assign :l10 reg1','assign :l11 reg2','assign :l12 reg4','store_add :l13 :l10 1',
        'call_script rtc_kd_find :l10 :l11 0','assign :l14 reg0','ge :l14 0','assign :l15 0',
        *loop(':l16',':l17','agent_slot_eq :l9 :l17 :l13',*K.rd(':l18',':l17',1),
             f'store_mod :l18 :l18 {UNIT}','eq :l18 :l12',*K.rd(':l19',':l17',2),'eq :l19 0','val_add :l15 1'),
        *iff('eq :l15 0','assign :l11 :l12'),
        'try_for_agents :l8',*valid(':l8',':l0'),'eq :l3 :l10',f'agent_get_slot :l16 :l8 {LINK}',
        'gt :l16 0','val_sub :l16 1',*rec(':l17',':l16',2),'agent_slot_eq :l9 :l17 1',
        *assign_group(':l8',':l11',':l10',':l14'),'end_try',
        *loop(':l16',':l17',*K.rd(':l18',':l17',2),'eq :l18 1','!eq :l16 :l14',
              'agent_set_slot :l9 :l17 0',*K.wr(':l17',16,0),*K.wr(':l17',2,0),*K.wr(':l17',3,0)),
        *rec(':l17',':l14'),*K.wr(':l17',1,':l11'),'val_add :l14 2',
        'call_script rtc_ri_pin :l0 :l14','call_script rtc_ri_done :l0 :l10')]


def clear():
    return ['store_script_param_1 :l0','store_script_param_2 :l1',*iff(*S.ME,
        'try_for_agents :l8',f'!agent_slot_eq :l8 {ID} 0', 'agent_get_team :l2 :l8','eq :l2 :l0',
        f'agent_get_slot :l3 :l8 {HOME}','val_sub :l3 1','is_between :l3 0 9',
        *S.bit(':l5',':l3',':l6'),'store_and :l5 :l5 :l1','gt :l5 0',*forget(':l8'),'end_try',
        'call_script rtc_kd_free :l1',
        *loop(':l10',':l11','agent_get_slot :l12 :l9 :l11','gt :l12 0','val_sub :l12 1',
          *S.bit(':l5',':l12',':l6'),'store_and :l5 :l5 :l1','gt :l5 0',
          'agent_set_slot :l9 :l11 0',*K.wr(':l11',16,0)),
        'call_script rtc_kd_tidy',*put(U.S_DIRTY,1),'assign rtc_mkf -1')]


def floor():
    return ['assign reg0 1','dict_create :l90',
            *iff('dict_load_file_json :l90 qstr_rtc_cfg',
                 f'dict_get_int :l1 :l90 {q("default")} 1',
                 'is_between :l1 1 10000','assign reg0 :l1'),'dict_free :l90']


def config_save():
    return ['store_script_param_1 :l1','assign reg0 0',
        *iff('is_between :l1 1 10000','dict_create :l90','dict_create :l91',
        *iff('dict_load_file_json :l90 qstr_rtc_cfg',
            f'dict_set_int :l90 {q("default")} :l1','dict_save_json :l90 qstr_rtc_cfg',
            'dict_load_file_json :l91 qstr_rtc_cfg',f'dict_get_int :l2 :l91 {q("default")} -1',
            'eq :l2 :l1','assign reg0 1'),'dict_free :l91','dict_free :l90')]


def main_scripts():
    return {'rtc_ri_census':census(),'rtc_ri_rows':rows(),'rtc_ri_count':count(),'rtc_ri_selected':selected(),
        'rtc_ri_new':new_group(),'rtc_ri_promote':promote(),'rtc_ri_pin':pin(),'rtc_ri_split':split(),
        'rtc_ri_merge':merge(),'rtc_ri_clear':clear(),'rtc_ri_done':done(),'rtc_ri_floor':floor(),'rtc_ri_save':config_save()}

def audit(mod,src):
    # Scan every literal battle slot in the signed source, including
    # non-RTC scripts, presentations, and all mission templates.
    from wbfmt import read_lines
    def scan(ops):
        for line in mod.sym(ops):
            op,*a=line.split()
            op=op.replace('or:','').lstrip('!')
            if op not in ('agent_get_slot','agent_set_slot','agent_slot_eq','agent_slot_ge'):continue
            slot=a[2 if op=='agent_get_slot' else 1]
            if slot.isdigit() and (int(slot) in (ID,HOME,LINK) or int(slot)>=LIMIT):
                raise PortError('overlapping agent storage '+line)
    for _,_,ops in mod.scripts().values():
        scan(ops)
    for f in ('mission_templates.txt','presentations.txt'):
        rows=read_lines(str(src/f))
        for i,r in enumerate(rows):
            if r.startswith('prsnt_'):
                c,n,j=i,int(r.split()[3]),1
            elif r.startswith('mst_'):
                amount=int(rows[i+3].split()[0])
                c=i+3+amount
                n=int(rows[c].split()[int(not amount)])
                j=3
            else:continue
            for line in rows[c+1:c+n+1]:
                tokens=line.split()
                p=j
                while p<len(tokens):
                    ops,p=parse_block(tokens,p)
                    scan(ops)


def queue_labels(ops):
    # Keep a3's clipping and pool limits, adding selected squad routes only.
    i=ops.index('try_for_range :l30 0 9')
    j=ops.index('try_for_range :l46 0 :l37',i)
    base=ops[i+1:j]
    ops[i:j]=[f'agent_get_slot :l67 :l0 {LIMIT}','val_add :l67 9',
        'try_for_range :l66 0 :l67','assign :l30 :l66','assign :l69 0','assign :l43 0',
        'try_begin','!ge :l66 9',*base,E,'ge :l66 9','store_sub :l68 :l66 9',
        *rec(':l70',':l68'), 'agent_get_slot :l30 :l0 :l70','gt :l30 0','val_sub :l30 1',
        'store_add :l71 :l70 2','agent_slot_eq :l0 :l71 1','store_add :l36 :l70 16',
        'agent_get_slot :l37 :l0 :l36','ge :l37 2','store_add :l71 :l70 1',
        'agent_get_slot :l69 :l0 :l71',f'val_div :l69 {UNIT}',
        'store_add :l71 :l70 4','agent_get_slot :l44 :l0 :l71','val_add :l71 1',
        'agent_get_slot :l45 :l0 :l71','assign :l43 1','end_try','gt :l43 0']
    sub(ops,'overlay_set_text :l50 1',[
        *iff('gt :l69 0','assign reg8 :l69',f'str_store_string 1 {q("flag")}'),
        'overlay_set_text :l50 1'])
    return ops


def markers(ops):
    # Cache the squad suffix once per division during the selection scan.
    for k in range(9):
        old=f'agent_get_slot reg3 :l8 {U.HD+k*U.HW+U.H_PICK}'
        sub(ops,old,[old,f'agent_get_slot reg8 :l8 {18100+k}',*iff('gt reg8 0',
            f'str_store_string 1 {q("marker")}')])
    return ops

BASE_HASH={
 'scripts.txt':'05e1e809705c89cef2cd1822e23111e4ad874abb9fdfa58cb8d739383b0822d1',
 'presentations.txt':'30a8dbb94e55034bec9d3a43e74216475ad85b2f752b494097c7ba0b32545eb3',
 'quick_strings.txt':'63e5a881351f0e208a9f70066cd18dba5899aff1537a9378683b54e854ea3624',
 'mission_templates.txt':'762662436d499c585ddd578ada3782e75669fd1c10d672fb75e7632f752d7e91',
}
def build(src,dest):
    src,dest=src.resolve(),dest.resolve()
    if not __debug__ or dest.exists() or src in dest.parents or 'modules' in [v.lower() for v in dest.parts]:
        raise PortError('Expected new staging folder')
    files={}
    for f,h in BASE_HASH.items():
        data=(src/f).read_bytes()
        if hashlib.sha256(data).hexdigest()!=h:
            raise PortError('Unexpected a3 input: '+f)
        files[f]=data.splitlines(True)
    names=load_names(str(src))
    assert len(names['trp'])<UNIT
    mod=H.Module(str(src),names)
    audit(mod,src)
    script_table=mod.scripts()
    new=main_scripts()
    from rtc_intra_ui import ui
    updates,screen=ui(mod,new)
    qrows=files['quick_strings.txt']
    from pf_settings import font_ok
    for key,value in TEXT.items():
        assert font_ok(value),key
        assert q(key) not in names['qstr']
        names['qstr'].append(q(key))
        qrows.append((q(key)+' {!}'+value.replace(' ','_')+'\r\n').encode('utf8'))
    qrows[0]=f'{len(names["qstr"])}\r\n'.encode()
    for key in new:
        assert key not in names['script']
        names['script'].append(key)
    def encode(lines,tag):
        ops=H.assemble(lines,mod,tag)
        assert mod.sym(ops)==lines,tag
        depth=0
        for op in lines:
            if op.startswith('try_'):depth+=1
            if op=='end_try':depth-=1
            if depth<0:raise PortError(tag)
        if depth:raise PortError(f'{tag} nesting {depth}')
        return (' '+' '.join(block_tokens(ops))+' \r\n').encode()
    scripts=files['scripts.txt']
    edits=[]
    for n,(_,_,ops) in script_table.items():
        if not n.startswith('rtc_'):continue
        orig=mod.sym(ops)
        seq=updates.get(n,orig.copy())
        if n.startswith('rtc_kd_') or n in ('rtc_cards','rtc_btns','rtc_tip','rtc_dep_end','rtc_drag_draw','rtc_q_push','rtc_q_set'):
            seq=kd_ops(n,seq)
        if n=='rtc_q_draw':
            seq=queue_labels(seq)
        if n=='rtc_marks':
            seq=markers(seq)
        if n=='rtc_un_new':
            seq.extend(iff(*S.ME,'agent_get_team :l0 :l9','call_script rtc_ri_census :l0'))
        if n=='rtc_count':
            seq.insert(len(seq)-1,'call_script rtc_ri_census :l0')
        if n=='rtc_un_clear':
            seq[2:2]=['call_script rtc_ri_clear :l0 :l1']
        if n=='rtc_un_reset':
            # Include divisions with only local splits in a3's reset mask.
            # This runs the normal cleanup, settlement and feedback once.
            sub(seq,'assign :l23 9',['assign :l23 9',
                *loop(':l70',':l71','agent_get_slot :l72 :l9 :l71',
                      'is_between :l72 1 10',*K.rd(':l73',':l71',K.K_TRP),
                      f'ge :l73 {UNIT}','val_sub :l72 1',*S.bit(':l74',':l72',':l75'),
                      'val_or :l22 :l74','val_min :l23 :l72')])
        if seq==orig:continue
        edits.append(n)
        scripts[row_of(scripts,n)+1]=encode(seq,n)
    for n,seq in new.items():
        scripts.extend([(n+' -1\r\n').encode(),encode(seq,n)])
    scripts[1]=f'{len(names["script"])}\r\n'.encode()
    prs=files['presentations.txt']
    for (n,event),change in screen.items():
        j=row_of(prs,n)+1+(-60-event)
        a=prs[j].decode().split()
        assert float(a[0])==event
        block,end=parse_block(a,1)
        assert end==len(a)
        prs[j]=a[0].encode()+b' '+encode(change(mod.sym(block)),n)
    manifest={}
    output=dest/'module'
    output.mkdir(parents=True)
    for f,rows_ in files.items():
        data=b''.join(rows_)
        digest=hashlib.sha256(data).hexdigest()
        if digest!=BASE_HASH[f]:
            manifest[f]=dict(before=BASE_HASH[f],after=digest)
            (output/f).write_bytes(data)
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2),'utf8')
    print('a3 delta',list(manifest),len(edits),'changed scripts,',len(new),'added')


if __name__=='__main__':
    sys.modules['rtc_intra']=sys.modules[__name__]
    if len(sys.argv)!=3:
        sys.exit('사용: rtc_intra.py <전장 a3 사본> <새 출력 폴더>')
    build(*map(Path,sys.argv[1:]))
