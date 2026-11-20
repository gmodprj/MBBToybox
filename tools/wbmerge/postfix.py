"""병합 후 고정 수정(원본 서브모드 문제 보정). 대상 폴더의 txt를 제자리에서 고친다.

사용: py -I -X utf8 postfix.py <모듈 또는 txt 폴더>
각 수정은 적용 전 조건을 확인하고, 이미 적용된 상태면 건너뛴다(여러 번 실행해도 결과 같음).

FIX-1 Reports 메뉴(menu_reports) 옵션 넘침
  원인: Immersive Pendor가 옵션을 1개 추가해 17개 → 치트 모드에서 17개 모두 표시되어 화면 하단의
        'Resume travelling'이 잘림(Warband 게임 메뉴는 스크롤 없음). 머리글 10줄 중 3줄이 빈 줄.
  수정: 머리글의 빈 줄 3개 제거(`^_^`→`^`, `^^`→`^`). 표시 정보·옵션 개수·순서는 그대로.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, write_lines

D = sys.argv[1]
results = []


def fix_reports_header(d):
    p = os.path.join(d, 'menus.txt'); L = read_lines(p)
    idx = [k for k, x in enumerate(L) if x.startswith('menu_reports ')]
    if len(idx) != 1:
        raise SystemExit(f'FIX-1: menu_reports {len(idx)}개')
    t = L[idx[0]].split(' ')
    text = t[2]
    placeholders = ['{reg5}', '{reg6}', '{reg9}', '{reg10}', '{reg8}', '{reg7}', '{s60}']
    if any(ph not in text for ph in placeholders):
        raise SystemExit(f'FIX-1: 예상과 다른 머리글: {text}')
    new = text.replace('^_^', '^')
    while '^^' in new:
        new = new.replace('^^', '^')
    if new == text:
        results.append('FIX-1 이미 적용됨'); return
    if any(ph not in new for ph in placeholders) or new.count('^') != text.count('^') - 3:
        raise SystemExit(f'FIX-1: 변환 결과 이상 {new}')
    t[2] = new; L[idx[0]] = ' '.join(t)
    write_lines(p, L)
    results.append(f'FIX-1 적용: 머리글 {text.count("^") + 1}줄 → {new.count("^") + 1}줄')


MOVE_TO_MORE = ['mno_view_faction_relations_report', 'mno_view_npc_mission_report', 'mno_lord_relations',
                'mno_courtship_relations', 'mno_action_view_world_map']
JUMP_TO_MENU = 2060
MENU_TAG = 12 << 56


def split_options(tokens, n):
    """옵션 n개를 (id, 원문 토큰 목록)으로 분리: id, 조건 블록, 텍스트, 결과 블록, 문 텍스트."""
    from wbfmt import parse_block
    out = []; p = 0
    for _ in range(n):
        s = p; oid = tokens[p]; _, p = parse_block(tokens, p + 1); p += 1; _, p = parse_block(tokens, p); p += 1
        out.append((oid, tokens[s:p]))
    if p != len(tokens):
        raise SystemExit(f'옵션 토큰 남음 {len(tokens) - p}')
    return out


def opt_line(opts):
    return ''.join(' ' + ' '.join(toks) + ' ' for _, toks in opts)


def fix_reports_split(d):
    """FIX-2 Reports 메뉴 분할: 치트 모드에서 17개가 표시돼 'Resume travelling'이 잘림(FIX-1만으로는 부족, 게임 확인).
    아래쪽 보고서 5개를 새 하위 메뉴 menu_reports_more 로 옮기고 그 자리에 'More reports...'를 둔다.
    새 메뉴는 메뉴 목록 맨 끝에 추가(기존 메뉴 번호 불변). 옮긴 옵션의 코드는 그대로 복사."""
    from wbfmt import parse_block
    p = os.path.join(d, 'menus.txt'); L = read_lines(p)
    names = [x.split()[0] for x in L if x.startswith('menu_')]
    if 'menu_reports_more' in names:
        results.append('FIX-2 이미 적용됨'); return
    k = [i for i, x in enumerate(L) if x.startswith('menu_reports ')]
    if len(k) != 1:
        raise SystemExit('FIX-2: menu_reports 없음/중복')
    k = k[0]; t = L[k].split(); _, j = parse_block(t, 4); n = int(t[j])
    opts = split_options(L[k + 1].split(), n)
    ids = [o for o, _ in opts]
    if any(m not in ids for m in MOVE_TO_MORE) or 'mno_resume_travelling' not in ids:
        raise SystemExit(f'FIX-2: 예상 옵션 없음 {ids}')
    reports_idx = names.index('menu_reports'); new_idx = len(names)
    moved = [o for o in opts if o[0] in MOVE_TO_MORE]
    first = ids.index(MOVE_TO_MORE[0])
    more = ('mno_more_reports', ['mno_more_reports', '0', 'More_reports...', '1', str(JUMP_TO_MENU), '1', str(MENU_TAG | new_idx), '.'])
    keep = [o for o in opts if o[0] not in MOVE_TO_MORE]
    keep.insert(first, more)
    back = ('mno_reports_more_back', ['mno_reports_more_back', '0', 'Go_back.', '1', str(JUMP_TO_MENU), '1', str(MENU_TAG | reports_idx), '.'])
    t[j] = str(len(keep)); L[k] = ' '.join(t); L[k + 1] = opt_line(keep)
    # 새 메뉴: 원본 Reports와 같은 플래그·메시, 연산 없음
    head = f'menu_reports_more {t[1]} More_reports: {t[3]} 0 {len(moved) + 1}'
    while L and not L[-1].strip():
        L.pop()
    L += [head, opt_line(moved + [back]), '']
    L[1] = L[1].replace(L[1].strip(), str(len(names) + 1))
    write_lines(p, L)
    results.append(f'FIX-2 적용: Reports 옵션 {n} → {len(keep)}개, 새 메뉴 menu_reports_more(#{new_idx}) 옵션 {len(moved) + 1}개')


fix_reports_header(D)
fix_reports_split(D)
print('\n'.join(results))
