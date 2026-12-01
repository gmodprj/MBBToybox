"""OSO 시설 단계별 건설 시험용 임시 선택지. 요새 메뉴 맨 위에 붙인다. 정식 빌드에 넣지 않는다.

사용: py -I -X utf8 oso_build_probe.py <17단계 출력 모듈> <출력(새 폴더)> [osoconfig.json]
출력은 menus.txt·quick_strings.txt. 시험할 때만 설치본에 덮고 끝나면 정식 파일로 되돌린다. 시험한 세이브는 저장하지 않는다.
  1 처음으로: 시설 12종을 시작 등급으로, 진행 공사 없음, 자금 5,000,000, 정지 해제
  2 한 단계 건설: 시설마다 정식 oso_build_start → 완공 시각을 지금으로 → 정식 oso_build_check. 등급 +1, 자금 = 비용만큼 감소,
    공사 기간(일 x 24시간), 진행 공사 0, 유지비를 판정한다. 선행 조건이 모자라면 시작이 거부되는 것이 정답이다
  3 공사 완공: 시설 화면에서 시작한 공사의 완공 시각을 지금으로(본부나 시설 화면을 열면 완공, A96)
  4 하루 처리: 요새 주둔군 첫 기사 10명 부상 → 정식 oso_daily 한 번. 부상·자금·주둔 앞뒤를 보여 준다
  5 정지 켬/끔: 유지비 부족 정지 상태를 바꿔 본다
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import load_names, read_lines, write_lines, block_tokens  # noqa: E402
from port_items import split_tail, KINDS  # noqa: E402
from pf_settings import txt  # noqa: E402
from pf_hooks import assemble  # noqa: E402
from oso_const import FACILITIES  # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
if os.sep + 'modules' + os.sep in os.path.abspath(OUT).lower() + os.sep:
    raise SystemExit('출력은 Modules 밖')
FAC = json.load(open(os.path.join(HERE, 'oso.json'), encoding='utf8'))['facilities']
if len(sys.argv) > 3:
    # 사용자가 수치 설정에서 바꾼 값(osoconfig.json, 읽기만)을 기대값에 반영한다
    U = json.load(open(sys.argv[3], encoding='utf8'))
    for _f, _d in FAC.items():
        for _k in ('cost', 'days'):
            for _l in _d[_k]:
                _d[_k][_l] = int(U.get(f'{_f} {_k}{_l}', _d[_k][_l]))
        _d['upkeep_per_level'] = int(U.get(f'{_f} upkeep', _d['upkeep_per_level']))
        for _r in _d.get('requires', {}):
            _d['requires'][_r] = int(U.get(f'{_f} req', _d['requires'][_r]))
    FAC['admin']['upkeep_cut_pct'] = int(U.get('admin cut', FAC['admin']['upkeep_cut_pct']))
SH = 'p_snake_stronghold'
os.makedirs(OUT, exist_ok=False)
N = load_names(SRC)
Q = read_lines(os.path.join(SRC, 'quick_strings.txt')); qb, qt = split_tail(Q); qbase = int(qb[0])
L1 = ' '.join(f'{{reg{11 + i}}}' for i in range(len(FACILITIES)))
MSG = [('bp_lv', '{!}건설시험 등급 ' + L1),
       ('bp_res', '{!}건설시험 지음 {reg11} 거부 {reg12} 최대 {reg13} / 판정 {reg14} 실패 {reg15} 실패비트 {reg16} / 자금 {reg17} 유지비 {reg18}(기대 {reg19})'),
       ('bp_day', '{!}건설시험 하루: 부상 {reg11} -> {reg12}, 주둔 {reg13} -> {reg14}, 자금 {reg15} -> {reg16}')]
qb[0] = str(qbase + len(MSG))
write_lines(os.path.join(OUT, 'quick_strings.txt'), qb + [f'qstr_{k} {txt(v)}' for k, v in MSG] + [''] * max(qt, 1))
mod = type('M', (), {})(); mod.kinds = dict(KINDS); mod.N = {k: list(v) for k, v in N.items()}; mod.N['qstr'] += [f'qstr_{k}' for k, _ in MSG]


def blk(lines, w):
    return ' '.join(block_tokens([o for x in lines for o in assemble([x], mod, w)]))


show = [*[f'assign reg{11 + i} oso_lv_{f}' for i, f in enumerate(FACILITIES)], 'display_message qstr_bp_lv']
reset = [*[f'assign oso_lv_{f} {FAC[f]["start"]}' for f in FACILITIES], 'assign oso_build_fac 0', 'assign oso_build_lv 0', 'assign oso_build_paid 0',
         'assign oso_build_done 0', 'assign oso_funds 5000000', 'assign oso_suspended 0', *show]


def chk(cond, bit):
    """cond(조건 줄)이 참이면 통과, 아니면 실패 비트를 더한다. 판정 수 :l60, 실패 :l61, 비트 :l62"""
    return ['val_add :l60 1', 'assign :l63 0', 'try_begin', *cond, 'assign :l63 1', 'end_try', 'try_begin', 'eq :l63 0', 'val_add :l61 1', f'val_or :l62 {bit}', 'end_try']


step = ['assign :l50 0', 'assign :l51 0', 'assign :l52 0', 'assign :l60 0', 'assign :l61 0', 'assign :l62 0']
for i, f in enumerate(FACILITIES, 1):
    d = FAC[f]
    cost = [x for lv in range(d['start'] + 1, d['max'] + 1) for x in ('try_begin', f'eq :l10 {lv - 1}', f'assign :l12 {d["cost"][str(lv)]}', f'assign :l13 {d["days"][str(lv)] * 24}', 'end_try')]
    req = [x for r, n in d.get('requires', {}).items() for x in ('try_begin', f'!ge oso_lv_{r} {n}', 'assign :l14 0', 'end_try')]
    # 기대값은 oso.json에서 바로 만든다(oso_fac_info를 믿지 않고 대조)
    step += [f'assign :l10 oso_lv_{f}', 'assign :l12 0', 'assign :l13 0', 'assign :l14 1', *cost, *req, 'assign :l15 oso_funds', 'store_current_hours :l16',
             f'call_script oso_build_start {i}', 'assign :l17 reg0',
             'try_begin', f'ge :l10 {d["max"]}', 'val_add :l52 1', *chk(['eq :l17 0', 'eq oso_funds :l15', 'eq oso_build_fac 0'], 1),
             'else_try_begin', 'eq :l14 0', 'val_add :l51 1', *chk(['eq :l17 0', 'eq oso_funds :l15', 'eq oso_build_fac 0', f'eq oso_lv_{f} :l10'], 2),
             'else_try_begin', 'val_add :l50 1', *chk(['eq :l17 1', f'eq oso_build_fac {i}'], 4),
             'store_sub :l18 :l15 oso_funds', *chk(['eq :l18 :l12'], 8),
             'store_sub :l19 oso_build_done :l16', *chk(['eq :l19 :l13'], 16),
             'call_script oso_build_check', *chk([f'eq oso_lv_{f} :l10'], 32),                       # 아직 완공 시각 전: 등급이 오르면 안 된다
             'store_current_hours oso_build_done', 'call_script oso_build_check', 'val_add :l10 1',
             *chk([f'eq oso_lv_{f} :l10', 'eq oso_build_fac 0'], 64), 'end_try']
step += ['assign :l20 0', *[x for f in FACILITIES for x in (f'store_mul :l21 oso_lv_{f} {FAC[f]["upkeep_per_level"]}', 'val_add :l20 :l21')],
         f'store_mul :l22 oso_lv_admin {FAC["admin"]["upkeep_cut_pct"]}', 'store_sub :l23 100 :l22', 'val_max :l23 0', 'val_mul :l20 :l23', 'val_div :l20 100',
         'call_script oso_upkeep', 'assign :l24 reg0', *chk(['eq :l24 :l20'], 128),
         'assign reg11 :l50', 'assign reg12 :l51', 'assign reg13 :l52', 'assign reg14 :l60', 'assign reg15 :l61', 'assign reg16 :l62', 'assign reg17 oso_funds',
         'assign reg18 :l24', 'assign reg19 :l20', 'display_message qstr_bp_res', *show]
wnd = lambda v: [f'assign {v} 0', f'party_get_num_companion_stacks :l30 {SH}', 'try_for_range :l31 0 :l30', f'party_stack_get_num_wounded :l32 {SH} :l31', f'val_add {v} :l32', 'end_try']  # noqa: E731
day = ['call_script oso_validate 0', 'assign :l1 reg1', f'party_wound_members {SH} :l1 10', *wnd(':l40'), f'party_get_num_companions :l41 {SH}', 'assign :l42 oso_funds',
       'store_current_day :l43', 'val_sub :l43 1', 'assign oso_last_day :l43', 'call_script oso_daily', *wnd(':l44'), f'party_get_num_companions :l45 {SH}',
       'assign reg11 :l40', 'assign reg12 :l44', 'assign reg13 :l41', 'assign reg14 :l45', 'assign reg15 :l42', 'assign reg16 oso_funds', 'display_message qstr_bp_day']
OPT = [('bp1', '건설시험 1. 모든 시설을 시작 등급으로', reset), ('bp2', '건설시험 2. 모든 시설 한 단계 건설', step),
       ('bp3', '건설시험 3. 진행 공사를 지금 완공', ['store_current_hours oso_build_done', *show]),
       ('bp4', '건설시험 4. 부상 10명 + 하루 처리', day),
       ('bp5', '건설시험 5. 유지비 정지 켬/끔', ['store_sub oso_suspended 1 oso_suspended', *show])]
M = read_lines(os.path.join(SRC, 'menus.txt'))
i = next(k for k, x in enumerate(M) if x.startswith('menu_stronghold '))
h = M[i].split(); M[i] = M[i][:M[i].rfind(h[-1])] + str(int(h[-1]) + len(OPT))
M[i + 1] = ' ' + ''.join(f'mno_{a} 0 {txt("{!}" + b)} {blk(c, a)} . ' for a, b, c in OPT) + M[i + 1].lstrip()
write_lines(os.path.join(OUT, 'menus.txt'), M)
print('선택지', len(OPT), '빠른 문자열', len(MSG))
