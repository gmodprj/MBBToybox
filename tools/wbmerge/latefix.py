"""모든 빌드 단계(오버레이·생성기) 뒤의 고정 수정. 완성 모듈 폴더의 txt를 제자리에서 고친다.

사용: py -I -X utf8 latefix.py <모듈 폴더>
각 수정은 적용 전 조건을 확인하고, 이미 적용된 상태면 건너뛴다(여러 번 실행해도 결과 같음).
앞쪽 후처리(postfix.py, 4b단계)에 두지 않는 이유: 8단계 오버레이가 scripts.txt를 통째로 바꾼다.

FIX-3 참수 머리 소품이 WSE2 물리 엔진 크래시를 일으킴 (2026-11-28)
  증상: 큰 야전 7분째 EXCEPTION_ACCESS_VIOLATION. 호출 스택이 WSE2 Bullet 물리의 병렬 충돌 처리
        (btConvexHullShape::localGetSupportingVertex ← btConvexConcaveCollisionAlgorithm) 안
        (rgl_log_27.11.2026_22.01.17_crash.txt).
  원인(추정): 싱글 전투에서 장면 소품을 새로 만드는 코드는 Immersive Pendor의 ip_decap_effects 하나뿐이고,
        참수마다 '움직임 + 동적 물리'(0x50000) 머리 소품 spr_ip_head를 머리 높이에 만들어 물리로 떨어뜨린다.
        지우는 코드가 없어 큰 전투에서 물리 물체가 계속 쌓인다.
  수정: spr_ip_head를 물리 없는 소품으로(플래그 0, 충돌체 없음) 바꾸고, ip_decap_effects는 머리를 공중이 아니라
        지면 높이(+10cm)에 놓는다. 피·소리·메시지·투구 떨어뜨리기는 그대로.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import block_tokens, load_names, parse_block, read_lines, write_lines  # noqa: E402

OP = dict(position_move_z=722, position_set_z_to_ground_level=791, set_spawn_position=1970, spawn_scene_prop=1974)
SPR_TAG = 15
POS = 4                     # 스크립트가 쓰는 위치 레지스터
HEAD_LIFT = 10              # 지면 위 높이(cm). 충돌체 기준 머리 반높이 약 11cm
OLD_FLAGS = '327680'        # sokf_moveable(0x10000) | sokf_dynamic_physics(0x40000)
OLD_BODY = 'bo_cut_off_head_dynamic'


def fix_head_prop(d, results):
    p = os.path.join(d, 'scene_props.txt')
    L = read_lines(p)
    idx = [i for i, x in enumerate(L) if x.startswith('spr_ip_head ')]
    if len(idx) != 1:
        raise SystemExit(f'FIX-3: spr_ip_head {len(idx)}개')
    t = L[idx[0]].split(' ')
    if t[1] == '0' and t[4] == '0':
        results.append('FIX-3 소품 이미 적용됨')
        return
    if (t[1], t[4]) != (OLD_FLAGS, OLD_BODY):
        raise SystemExit(f'FIX-3: spr_ip_head 예상과 다름 {L[idx[0]]}')
    t[1], t[4] = '0', '0'
    L[idx[0]] = ' '.join(t)
    write_lines(p, L)
    results.append('FIX-3 적용: spr_ip_head 플래그 327680 → 0(물리 없음), 충돌체 → 없음')


def fix_decap_script(d, results):
    spr = load_names(d)['spr'].index('spr_ip_head')
    head = (SPR_TAG << 56) | spr
    p = os.path.join(d, 'scripts.txt')
    L = read_lines(p)
    idx = [i for i, x in enumerate(L) if x == 'ip_decap_effects -1']
    if len(idx) != 1:
        raise SystemExit(f'FIX-3: ip_decap_effects {len(idx)}개')
    k = idx[0] + 1
    tok = L[k].split()
    ops, end = parse_block(tok, 0)
    if end != len(tok):
        raise SystemExit('FIX-3: ip_decap_effects 블록 길이 이상')
    old = [[OP['position_move_z'], [POS, 20]], [OP['set_spawn_position'], [POS]], [OP['spawn_scene_prop'], [head]]]
    new = [[OP['position_set_z_to_ground_level'], [POS]], [OP['position_move_z'], [POS, HEAD_LIFT]],
           [OP['set_spawn_position'], [POS]], [OP['spawn_scene_prop'], [head]]]
    at = [i for i in range(len(ops)) if ops[i:i + len(new)] == new]
    if at:
        results.append('FIX-3 스크립트 이미 적용됨')
        return
    at = [i for i in range(len(ops)) if ops[i:i + len(old)] == old]
    if len(at) != 1:
        raise SystemExit(f'FIX-3: ip_decap_effects에서 머리 생성 구간을 찾지 못함({len(at)}곳)')
    i = at[0]
    ops = ops[:i] + new + ops[i + len(old):]
    lead = L[k][:len(L[k]) - len(L[k].lstrip())]
    L[k] = lead + ' '.join(block_tokens(ops)) + (' ' if L[k].endswith(' ') else '')
    write_lines(p, L)
    results.append('FIX-3 적용: ip_decap_effects 머리를 지면 높이(+10cm)에 생성')


def main(d):
    results = []
    fix_head_prop(d, results)
    fix_decap_script(d, results)
    for r in results:
        print(' ', r)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1])
