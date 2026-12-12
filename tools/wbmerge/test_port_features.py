"""port_features.py 시험(F1 완료 조건).

1. 고른 기능이 없으면 모든 txt가 바이트 단위로 같다(항등).
2. 기능마다(그리고 이식 가능한 기능 전부를 한 번에) 이식했을 때
   - 기존 레코드(스크립트·화면·메뉴·변수·문자열·빠른 문자열·파티클·사운드)가 그대로다.
   - validate.py 오류·경고 0.
   - 추가된 스크립트·화면·메뉴가 pandol 원본과 기호 단위로 같다(이름 변환, pf_ 접두어, 슬롯 재배정, 없는 병종 비교만 다름).
3. 막힌 기능은 막힌 까닭(대상에 없는 병종·메시 등)을 출력한다. 막힘 자체는 실패가 아니다(F3에서 기능별로 판단).
4. 설정 화면(F2): 모드 옵션 화면은 버튼 연산만 더해지고, 기능 수만큼 체크박스와 토글 변수가 있다.
   빌드 선택 목록(features_selected.txt)의 기능은 모두 이식 가능해야 한다.

실행: py -I -X utf8 tools/wbmerge/test_port_features.py <pandol 기능 미적용 모듈(체인 출력의 09_pctf)>
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import port_features as pf  # noqa: E402
import port_items as pi  # noqa: E402
from wbfmt import read_lines, TAG_SHIFT, IDX_MASK  # noqa: E402
from sigs import param_kinds, UNTAGGED_KINDS  # noqa: E402

# 입력: 빌드 9단계(PCTF) 결과 txt(체인 출력의 09_pctf). 10단계 이전 상태라 pandol 기능이 아직 없다.
ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
QUICK = '--quick' in sys.argv   # 기능별·전체 이식(2·3번)을 건너뛴다. 빌드 선택 목록 이식과 감사·디자인 시험은 돈다(묶음은 이 판을 돌린다)
DST = ARGS[0] if ARGS else None
if DST is None:
    raise SystemExit('사용: py -I -X utf8 tools/wbmerge/test_port_features.py <체인 출력의 09_pctf>')
if not os.path.exists(os.path.join(DST, 'scripts.txt')):
    raise SystemExit(f'입력 없음: {DST} (tools/build_complete.ps1을 -Dst build/<폴더>로 한 번 실행)')
fails = []


def check(ok, msg):
    if not ok:
        fails.append(msg); print('  실패:', msg)


def names(d):
    n = pi.names_of(d); n['mesh'] = pf.mesh_names(d)
    n['qstr'] = pf.qstr_compiled(n['qstr'])      # pandol 이름표만 컴파일 번호 순서로 바뀐다(PF-C01)
    return n


KINDS = dict(pi.KINDS); KINDS[20] = 'mesh'


def sym_ops(ops, N, slot_map=None, rename=None, gated=False):
    """번호와 무관한 기호 형태. P 쪽은 slot_map·rename을 적용해 기대값을 만든다."""
    out = []
    for opc, args in ops:
        kinds = param_kinds(opc) or []; s = pf.slot_op(opc); res = []
        for j, a in enumerate(args):
            tag = a >> TAG_SHIFT if a > 0 else 0
            if s and j == s[1] and tag == 0 and a >= 0:
                res.append(('slot', s[0], (slot_map or {}).get((s[0], a), a)))
            elif tag in KINDS and KINDS[tag] in N:
                k = KINDS[tag]; i = a & IDX_MASK; nm = N[k][i] if i < len(N[k]) else f'#end{i - len(N[k])}'
                if gated and k == 'trp' and pi.op_name(opc) in ('eq', 'neq') and nm in gated:
                    res.append('NO_TROOP'); continue
                res.append((k, rename(k, nm) if rename else nm))
            elif a == pi.NO_TROOP and pi.op_name(opc) in ('eq', 'neq'):
                res.append('NO_TROOP')
            elif tag == 0 and 0 <= a and j < len(kinds) and kinds[j] in UNTAGGED_KINDS and kinds[j] in N and a < len(N[kinds[j]]):
                nm = N[kinds[j]][a]; res.append(('u', kinds[j], rename(kinds[j], nm) if rename else nm))
            else:
                res.append(a)
        out.append((opc, tuple(res)))
    return tuple(out)


def check_hooks(keys, out, log):
    """훅으로 바뀐 기존 레코드가 편집 지점 밖에서는 원본과 같은지 확인한다."""
    import pf_hooks
    A, B = pf_hooks.Module(out, names(out)), pf_hooks.Module(DST, names(DST))
    hooks = log['hooks']
    groups = {}
    for e in hooks:
        if e['kind'] == 'splice':
            groups.setdefault((e['target'], e['part']), []).append(e)
    for (tgt, part), es in groups.items():
        new, old = A.part(tgt, part), B.part(tgt, part)
        rebuilt, i, j = [], 0, 0       # 원본 위치 기준 오름차순으로 되돌린다
        for e in sorted(es, key=lambda x: x['at']):
            rebuilt += new[j:j + (e['at'] - i)]; j += e['at'] - i
            rebuilt += old[e['at']:e['at'] + e['cut']]; j += e['n_ops']; i = e['at'] + e['cut']
        rebuilt += new[j:]
        check(rebuilt == old, f'{keys}: {tgt} 편집 지점 밖이 바뀜')
        check(len(new) == len(old) + sum(e['n_ops'] - e['cut'] for e in es), f'{keys}: {tgt} 길이 불일치')
    for m in {e['menu'] for e in hooks if e['kind'] == 'menu_option'}:
        # 같은 메뉴에 여러 기능이 선택지를 더할 수 있으므로 더한 선택지를 모두 빼고 원본과 비교한다
        ids = {e['id'] for e in hooks if e['kind'] == 'menu_option' and e['menu'] == m}
        n, o = A.menus()[m], B.menus()[m]
        # splice로 결과·조건을 바꾼 선택지는 위의 편집 지점 검사가 따로 확인하므로 여기서는 id만 비교한다
        spliced = {t[1].split(':')[1] for t in groups if t[0] == f'menu:{m}' and t[1].startswith('option:')}
        rest = [x for x in n[5] if x[0] not in ids]
        same = len(rest) == len(o[5]) and all(x[0] == y[0] and (x[0] in spliced or x == y) for x, y in zip(rest, o[5]))
        check(n[:5] == o[:5] and same and len(n[5]) == len(o[5]) + len(ids), f'{keys}: 메뉴 {m} 옵션 추가 외 변경')
    # 대화: 편집한 줄 외에는 바이트까지 그대로
    ed = {t[4:] for t, _ in groups if t.startswith('dlg:')}
    la = read_lines(os.path.join(out, 'conversation.txt')); lb = read_lines(os.path.join(DST, 'conversation.txt'))
    added = set(log.get('added', {}).get('dlg', []))      # NPC 시범: 끝에 붙인 대화 줄
    keep = lambda L: [x for x in L if x.split()[:1] and x.split()[0] not in ed and x.split()[0] not in added and not x.strip().isdigit()]
    check(len(la) == len(lb) + len(added) and keep(la) == keep(lb), f'{keys}: 편집하지 않은 대화 줄이 바뀜')
    sa, sb = A.simple(), B.simple(); edited = {int(t.split(':')[1]) for t, _ in groups if t.startswith('simple:')}
    n_add = sum(1 for e in hooks if e['kind'] == 'simple_append')
    check(len(sa) == len(sb) + n_add and all(x == y for k, (x, y) in enumerate(zip(sa, sb)) if k not in edited), f'{keys}: 단순 트리거 바뀜')
    per = {}
    for e in hooks:
        if e['kind'] == 'mst_append':
            per[e['mst']] = per.get(e['mst'], 0) + 1
    for m, n in per.items():
        ta, tb = A.mission_triggers(m), B.mission_triggers(m)
        check(len(ta) == len(tb) + n and ta[:len(tb)] == tb, f'{keys}: 미션 {m} 기존 트리거 바뀜')


def tables(d):
    return dict(script=pi.script_table(d), prsnt=pf.presentation_table(d), menu=pf.menu_table(d))


def screen(ops, N):
    """불러오기 트리거를 따라가 만든 겹침 목록을 돌려준다: [dict(i(연산 번호), op, dest, args(기호), x, y, size, area, color, inside(스크롤 영역 안))]."""
    import pf_hooks
    pos, out, by, inside = {}, [], {}, False
    for i, o in enumerate(ops):
        s = pf_hooks.sym(o, N, KINDS).split(); n, a = s[0], s[1:]
        if n.startswith('create_'):
            by[a[0]] = dict(i=i, op=n, dest=a[0], args=a[1:], x=None, y=None, size=None, area=None, color=None, inside=inside); out.append(by[a[0]])
        elif n in ('position_set_x', 'position_set_y'):
            pos.setdefault(a[0], [0, 0])[n[-1] == 'y'] = int(a[1]) if a[1].lstrip('-').isdigit() else None
        elif n == 'overlay_set_position':
            by[a[0]]['x'], by[a[0]]['y'] = pos[a[1]]
        elif n == 'overlay_set_size':
            by[a[0]]['size'] = tuple(pos[a[1]])
        elif n == 'overlay_set_area_size':
            by[a[0]]['area'] = tuple(pos[a[1]])
        elif n == 'overlay_set_color':
            by[a[0]]['color'] = int(a[1])
        elif n == 'set_container_overlay':
            inside = a[0] != '-1'
    return out


ZONE = (20, 360, 85, 190)      # 왼쪽 아래 알림 구역 x 20~360, y 85~190
zone_hit = lambda b: not (b[0] >= ZONE[1] or b[2] >= ZONE[3] or b[3] <= ZONE[2])      # noqa: E731  상자 (x0, x1, y0, y1)


def vassal_checks(keys, a, b, NO):
    """최종 검수 DSN-25(099 봉신 칭호 설정): 다시 쓴 불러오기 트리거가 원본(b)의 동작을 지키고 공통 틀을 따르는지."""
    import pf_hooks
    import pf_settings as ps
    sy = lambda ops: [pf_hooks.sym(o, NO, KINDS) for o in ops]      # noqa: E731
    new, old = sy(a[3][0][1]), sy(b[3][0][1])
    is_layout = lambda s: s.split()[0] in ('position_set_x', 'position_set_y', 'overlay_set_position', 'overlay_set_size', 'overlay_set_color', 'overlay_set_alpha')      # noqa: E731
    logic = lambda L: [s for s in L if not is_layout(s) and not s.startswith(('create_text_overlay', 'create_button_overlay', 'create_game_button_overlay', 'create_mesh_overlay', 'assign reg'))]      # noqa: E731
    check(logic(new) == logic(old), f'{keys}: 봉신 칭호 화면의 입력칸·칭호 읽기 연산이 원본과 다름')
    sc = screen(a[3][0][1], NO); so = screen(b[3][0][1], NO)
    # 이벤트 트리거는 입력칸 2개와 버튼을 만든 순서(연속한 겹침 번호)로 가린다: 남성 입력칸(전역 변수에 보관) -> 여성 입력칸 -> 버튼 1 -> 버튼 2 -> 닫기(수정 지시서 7 DSN-62)
    tail = lambda S: [(o['op'].replace('create_game_button_overlay', 'create_button_overlay'), o['dest'], o['args'][:1]) for o in S]      # noqa: E731
    check(tail(sc[-5:-1]) == tail(so[-4:]) and [o['op'] for o in sc[-5:]] == ['create_simple_text_box_overlay'] * 2 + ['create_game_button_overlay'] * 3
          and sc[-5]['dest'] == 'g_presentation_obj_name_kingdom_1', f'{keys}: 입력칸 2개·버튼 3개를 만드는 순서와 문구가 원본과 다름 {tail(sc[-5:])}')
    check(not [o for o in sc if o['op'] == 'create_button_overlay'], f'{keys}: 봉신 칭호 화면에 글자 버튼이 남음')
    b1, b2, b3 = sc[-3], sc[-2], sc[-1]; B = ps.VASSAL_BTN
    box = lambda o: (o['x'] - o['size'][0] / 2, o['x'] + o['size'][0] / 2, o['y'], o['y'] + o['size'][1]) if o['size'] else (o['x'], o['x'] + 200, o['y'], o['y'] + 25)      # noqa: E731  크기를 정한 게임 버튼(크기가 없으면 입력칸)
    # DSN-62: 게임 버튼 3개가 맨 아래 줄(하단 바 x 36~964 안)에 x 500 기준으로 고르게, 닫기가 맨 오른쪽
    check(b1['size'] == b2['size'] == b3['size'] == (B['w'], B['h']) and b1['y'] == b2['y'] == b3['y'] == 24 and b2['x'] == 500 and b1['x'] + b3['x'] == 1000
          and 36 <= box(b1)[0] and box(b1)[1] < box(b2)[0] and box(b2)[1] < box(b3)[0] and box(b3)[1] <= 964,
          f'{keys}: DSN-62 버튼 3개는 맨 아래 줄에 x 500 기준으로 고르게 {box(b1)} {box(b2)} {box(b3)}')
    check(b1['args'][:1] == [ps.VASSAL_Q[2]] and b1['color'] is None and b2['args'][:1] == [ps.VASSAL_Q[3]] and b2['color'] == 0xAA2200 and b3['args'][:1] == ['qstr_Close'] and b3['color'] is None,
          f'{keys}: 되돌리는 버튼만 붉은 글자, 셋째는 닫기(qstr_Close) {b1["color"]} {b2["color"]} {b3["args"][:1]} {b3["color"]}')
    for t_, o in (('지정한 칭호 사용', b1), ('문화권 기본 칭호 사용', b2), ('닫기', b3)):      # 글자 폭(높이 38에서 한글 17, 빈칸 12)이 버튼 안쪽 폭(0.78배) 안, 여백 각 12 이상(DSN-62. 앞 10)
        m = (0.78 * (o['size'] or (0, 0))[0] - sum(17 if ord(c) > 127 else 12 for c in t_) * (o['size'] or (0, 0))[1] / 38) / 2
        check(m >= 12, f'{keys}: 버튼 {t_} 여백 {m:.1f}')
    # DSN-62 이벤트 트리거: 앞 60개 연산(입력칸 2개, 버튼 1·2의 분기)은 원본 그대로, 그 뒤에 닫기 분기(버튼 2의 다음 번호, 값을 바꾸는 연산 없이 화면만 닫는다) 하나
    ne, oe = sy(a[3][1][1]), sy(b[3][1][1])
    check(a[3][1][0] == b[3][1][0] and float(a[3][1][0]) == -62.0 and len(oe) == 61 and ne[:60] == oe[:60] and ne[64:] == oe[60:] == ['end_try']
          and ne[60:64] == ['else_try_begin', 'val_add :l1 1', 'eq :l0 :l1', 'presentation_set_duration 0'] and ne[60:63] == oe[42:45] and ne[63] == oe[59] == oe[41],
          f'{keys}: DSN-62 이벤트 트리거의 닫기 분기 {ne[58:]}')
    check([s for s in ne if s.startswith('val_add :l1 ')] == ['val_add :l1 1'] * 3 and ne.count('store_add :l1 g_presentation_obj_name_kingdom_1 1') == 1,
          f'{keys}: DSN-62 닫기는 남성 입력칸에서 넷째 뒤 겹침(버튼 2의 다음 번호)')
    texts = [o for o in sc if o['op'] == 'create_text_overlay']
    check([(o['args'][0], o['x'], o['y'], o['args'][1]) for o in texts] == [(ps.VASSAL_Q[1], 500, 690, '16'), (ps.VASSAL_Q[0], 500, ps.VASSAL_Y['m_prompt'], '16'),
                                                                          (ps.VASSAL_Q[0], 500, ps.VASSAL_Y['f_prompt'], '16')], f'{keys}: 제목·물음 글자 {[(o["args"][0], o["x"], o["y"]) for o in texts]}')
    regs = [new[o['i'] - 1] for o in texts[1:]]
    check(regs == [f'assign reg{ps.VASSAL_REG} 0', f'assign reg{ps.VASSAL_REG} 1'], f'{keys}: 물음 문구의 남성·여성 값 {regs}')
    plates = sorted((o['x'], o['y'], o['size'][0] // 50, o['size'][1] // 50) for o in sc if o['op'] == 'create_mesh_overlay' and o['args'][0] == 'mesh_white_plane')
    check(plates == [(36, 14, 928, 60), (50, 678, 900, 2)], f'{keys}: 틀(하단 바, 제목 아래 선) {plates}')
    icon = [(o['args'][0], o['x'], o['y']) for o in sc if o['op'] == 'create_mesh_overlay' and o['args'][0].startswith('mesh_ic_')]
    check(icon == ([('mesh_ic_' + ps.VASSAL_ICON, 54, 682)] if 'mesh_ic_barracks' in NO['mesh'] else []), f'{keys}: 제목 왼쪽 아이콘 {icon}')
    # 상자: 글자(가운데 정렬, 넉넉한 폭), 입력칸 200 x 25, 버튼. 알림 구역 밖이고 서로 겹치지 않는다
    wide = {ps.VASSAL_Q[1]: ps.text_w('봉신 칭호 설정'), ps.VASSAL_Q[0]: ps.text_w('여성 봉신의 칭호를 무엇으로 하시겠습니까?')}
    bx = [(o['args'][0], (o['x'] - wide[o['args'][0]] / 2, o['x'] + wide[o['args'][0]] / 2, o['y'] + 6, o['y'] + 19)) for o in texts]
    bx += [('box', (o['x'], o['x'] + 200, o['y'], o['y'] + 25)) for o in sc if o['op'] == 'create_simple_text_box_overlay'] + [('b1', box(b1)), ('b2', box(b2)), ('b3', box(b3))]
    check(not [n for n, v in bx if zone_hit(v)] and not [n for n, v in bx if v[0] < 0 or v[1] > 1000 or v[2] < 0 or v[3] > 750], f'{keys}: 봉신 칭호 화면의 알림 구역 침범·화면 밖 {[(n, v) for n, v in bx if zone_hit(v)]}')
    clash = [(p[0], q[0]) for i, p in enumerate(bx) for q in bx[i + 1:] if not (p[1][0] >= q[1][1] or q[1][0] >= p[1][1] or p[1][2] >= q[1][3] or q[1][2] >= p[1][3])]
    check(not clash and all(abs((v[0] + v[1]) / 2 - 500) < 1 for n, v in bx if n not in ('b1', 'b2', 'b3')), f'{keys}: 겹침 {clash}, 입력칸·물음은 가운데')


def design_tests(cat, selected):
    """최종 검수 디자인 수정(DSN-25·27·41): 빌드 선택 목록을 번역 csv가 있는 입력에 이식해 090·099 화면과 문구를 본다."""
    import pf_settings as ps
    print('9. 화면 배치와 문구(최종 검수 DSN-25·27·41)')
    check(cat['inventory_sort']['name'] == '소지품 정렬' and cat['lord_title']['name'] == '칭호·봉신', '기능 이름(소지품 정렬, 칭호·봉신)')
    shown = [ps.label(cat[k]) for k in selected if not cat[k].get('no_setting')]
    check(not [t for t in shown if any(w in t for w in ('인벤토리', '파티', '캠프', '작위', '호칭'))], f"090에 보이는 기능 이름의 낱말 {[t for t in shown if any(w in t for w in ('인벤토리', '파티', '캠프', '작위', '호칭'))]}")
    # 수정 지시서 6(DSN-41b·PF-D09): 번역 csv를 거치지 않는 훅 글의 낱말, 시작 주둔군 안내의 병종 이름(게임 표기는 languages\ko\troops.csv)
    left = [(k, h['text']) for k in selected for h in cat[k].get('hooks', []) if 'text' in h and any(w in h['text'] for w in ('인벤토리', '파티', '캠프'))]
    check(not left, f'선택된 기능의 훅 글에 남은 낱말 {left}')
    ko = cat['start_choice'].get('ko', {}); garrison = ko.get('menu_start_game_open_ammo_decrease_or_not', '')
    check(not [k for k, v in ko.items() if '용병 저격수' in v or '용병 하사관' in v] and '용병 석궁 명사수' in garrison and '용병 미늘창병' in garrison,
          f'start_choice 시작 주둔군 안내의 병종 이름 {garrison[:110]}')
    if not os.path.isdir(LANG_BASE):
        check(False, f'번역 csv 입력 없음: {LANG_BASE}'); return
    tmp = tempfile.mkdtemp(prefix='pf_test_'); dst = os.path.join(tmp, 'in'); out = os.path.join(tmp, 'out')
    try:
        os.makedirs(dst)
        for f in os.listdir(DST):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(DST, f), os.path.join(dst, f))
        shutil.copytree(LANG_BASE, os.path.join(dst, 'languages', 'en'))
        try:
            log = pf.port(pf.DEF_SRC, dst, out, selected, cat, layout=pf.load_layout(pf.DEF_LAYOUT))
        except pi.PortError as e:
            check(False, f'디자인 시험 이식 실패 {str(e)[:300]}'); return
        NO = names(out); NB = names(dst); P = {r[0]: r for r in pf.presentation_table(out)}; PB = {r[0]: r for r in pf.presentation_table(dst)}
        # ---- 야영 행동 메뉴의 소지품 정렬 선택지(DSN-41b): 090의 기능 이름과 같은 글
        back = {v: k for k, v in pf._PROTECT.items()}      # menu_table은 latin-1로 읽는다. 한글로 되돌려 견준다
        sort_opt = [o[2].translate(back).encode('latin-1').decode('utf-8') for m in pf.menu_table(out) for o in m[5] if o[0] == 'mno_pf_sort_inventory']
        check(sort_opt == ['{!}소지품_정렬'], f'야영 행동 메뉴의 소지품 정렬 선택지 글 {sort_opt}')
        # ---- 090 Pendor 기능 설정(DSN-27 가·나·다)
        with open(os.path.join(out, 'quick_strings.txt'), encoding='utf-8', errors='replace') as fh:
            qs = {x.split(' ', 1)[0]: x.split(' ', 1)[1].strip().replace('_', ' ').replace('{!}', '') for x in fh if x.startswith('qstr_pf_')}
        check((qs['qstr_pf_open'], qs['qstr_pf_title']) == ('Pendor 기능', 'Pendor 기능 설정'), f'두 문구가 Pendor 기능·Pendor 기능 설정: {qs["qstr_pf_open"]}, {qs["qstr_pf_title"]}')      # 2차 U15
        sc = screen(P[ps.PRSNT][3][0][1], NO)
        area = [o for o in sc if o['area']]; ax, ay, aw, ah = ps.AREA
        check(len(area) == 1 and (area[0]['x'], area[0]['y']) + area[0]['area'] == ps.AREA, f'090 스크롤 영역 {[(o["x"], o["y"], o["area"]) for o in area]}')
        check(ah % ps.ROW_H == 0 and ah // ps.ROW_H == ps.VIEW_ROWS and ay >= 190 and ay + ah <= 650, f'090 영역 높이 {ah} = 줄 간격 {ps.ROW_H} x 정수, 아래 끝 {ay}')
        rows = [o for o in sc if o['inside'] and o['op'] == 'create_text_overlay']; cbs = [o for o in sc if o['op'] == 'create_check_box_overlay']
        check(len(rows) == len(cbs) == len(shown) and {p['y'] - q['y'] for p, q in zip(rows, rows[1:])} == {ps.ROW_H} and all(c['y'] == r['y'] + 4 for r, c in zip(rows, cbs)), '090 줄 간격')
        # 처음 위치: 영역 위 끝 = 맨 위 줄 체크 상자의 위 끝(y + 4 + 22). 그 아래로 줄 간격마다 한 줄이라 영역 아래 끝에 걸치는 줄이 없다
        top = max(c['y'] + 22 for c in cbs)
        cut = [r['args'][0] for r, c in zip(rows, cbs) if top - (c['y'] + 22) < ah < top - min(r['y'] + 5, c['y'])]
        check(not cut, f'090 처음 위치에서 영역 아래 끝에 걸쳐 잘리는 줄 {cut}')
        lx = {r['x'] for r in rows}; cx = {c['x'] for c in cbs}; wmax = ps.TEXT_REAL * max(ps.text_w(t, 900) for t in shown)
        mid = ax + (min(lx) - wmax + min(cx) + ps.CHECK_W) / 2 if len(lx) == len(cx) == 1 else None
        check(mid is not None and abs(mid - 500) <= 1 and cx == {min(lx) + ps.CHECK_GAP}, f'090 체크 목록 묶음의 가운데 x {mid}(500이어야 한다), 라벨 끝 {lx}, 체크 상자 {cx}')
        outer = [o for o in sc if not o['inside']]
        title = [(o['x'], o['y'], o['args'][1]) for o in outer if o['args'][:1] == ['qstr_pf_title']]
        plates = sorted((o['x'], o['y'], o['size'][0] // 50, o['size'][1] // 50) for o in outer if o['op'] == 'create_mesh_overlay' and o['args'][0] == 'mesh_white_plane')
        icon = [(o['args'][0], o['x'], o['y'], o['size']) for o in outer if o['op'] == 'create_mesh_overlay' and o['args'][0].startswith('mesh_ic_')]
        check(title == [(500, 690, '16')] and plates == [(36, 14, 928, 60), (50, 678, 900, 2)], f'090 제목 {title}, 틀 {plates}')
        check(icon == ([('mesh_ic_checklist', 54, 682, (380, 380))] if 'mesh_ic_barracks' in NO['mesh'] else []) and 54 + 27 <= 500 - ps.text_w('Pendor 기능 설정') / 2, f'090 제목 왼쪽 아이콘 {icon}')
        done = [o for o in outer if o['op'] == 'create_game_button_overlay']
        check(len(done) == 1 and (done[0]['x'], done[0]['y']) == (500, 24) and not zone_hit((431, 569, 22, 63)) and ay >= ZONE[3], '090 알림 구역 침범 없음')
        # ---- 099 봉신 칭호 설정(DSN-25): 화면 구조는 vassal_checks, 여기서는 문구(번역 줄)와 다른 레코드 불변
        vassal_checks('선택 목록', P[ps.VASSAL_PRSNT], PB[ps.VASSAL_PRSNT], NO)
        check(log.get('vassal_title', {}).get('prsnt') == ps.VASSAL_PRSNT and sorted(log['ko_terms']['fixed']) == sorted(k for rows_ in ps.VASSAL_KO.values() for k in rows_), f"099 로그 {log.get('ko_terms')}")
        check(sorted(log['ko_encounter']['fixed']) == ['menu_join_battle', 'menu_simple_encounter'], f"전투 진입 문구 로그 {log.get('ko_encounter')}")
        check([r[0] for r in pf.presentation_table(out)][:len(PB)] == [r[0] for r in pf.presentation_table(dst)] and NO['qstr'][:len(NB['qstr'])] == NB['qstr'], '099 화면·문자열 레코드의 수와 순서가 그대로')
        ko_rows = {}      # 문구 고침 표 둘을 파일별로 합친다(game_menus.csv에는 두 표의 키가 함께 있다)
        for table in (ps.VASSAL_KO, pf.ENCOUNTER_KO):
            for f, rows_ in table.items():
                ko_rows.setdefault(f, {}).update(rows_)
        for f, rows_ in ko_rows.items():
            got = dict(ln.rstrip('\r').split('|', 1) for ln in open(os.path.join(out, 'languages', 'en', f), encoding='utf-8-sig', newline='').read().split('\n') if '|' in ln)
            old = dict(ln.rstrip('\r').split('|', 1) for ln in open(os.path.join(dst, 'languages', 'en', f), encoding='utf-8-sig', newline='').read().split('\n') if '|' in ln)
            check(all(got.get(k) == v[1] and ps.font_ok(v[1]) for k, v in rows_.items()), f'099 번역 줄 {f}: {[(k, got.get(k)) for k in rows_ if got.get(k) != rows_[k][1]]}')
            other = [k for k in old if k not in rows_ and got.get(k) != old[k]]
            check(not other and all(old.get(k) == v[0] for k, v in rows_.items()), f'099 {f}: 표에 없는 줄이 바뀜 {other[:3]}')
            if f == 'game_menus.csv':      # 전투 진입 문구의 자리: reg10 = 아군, reg11 = 적군, s2 = 돕는 쪽, s1 = 맞서는 쪽
                enc, join = got.get('menu_simple_encounter', ''), got.get('menu_join_battle', '')
                check('아군 {reg10}명이 적군 {reg11}명' in enc, f'전투 진입 문구의 아군·적군 수 자리 {enc}')
                check(0 <= join.find('{s2}') < join.find('{s1}'), f'합류 문구의 돕는 쪽·맞서는 쪽 자리 {join}')
        got = dict(ln.rstrip('\r').split('|', 1) for ln in open(os.path.join(out, 'languages', 'en', 'quick_strings.csv'), encoding='utf-8-sig', newline='').read().split('\n') if '|' in ln)
        check(got.get('qstr_Close') == '닫기' and NO['qstr'].count('qstr_Close') == 1, f"099 DSN-62 닫기 버튼의 문구는 원본 레코드 qstr_Close(번역 닫기) {got.get('qstr_Close')}")
        words = [v[1] for rows_ in ps.VASSAL_KO.values() for v in rows_.values()]
        check(words == ['{reg10?여성:남성} 봉신의 칭호를 무엇으로 하시겠습니까?', '봉신 칭호 설정', '지정한 칭호 사용', '문화권 기본 칭호 사용', '귀족 봉신들의 칭호를 설정한다.']
              and not [w for w in words if '작위' in w or '호칭' in w], f'099 문구 {words}')
        # 번역 줄이 예상과 다르면 중단한다(다시 쓴 화면이 그 문구에 기댄다)
        bad_in = os.path.join(tmp, 'bad'); shutil.copytree(dst, bad_in); p_ = os.path.join(bad_in, 'languages', 'en', 'quick_strings.csv')
        raw = open(p_, 'rb').read(); open(p_, 'wb').write(raw.replace('여성 봉신의 호칭을'.encode('utf-8'), '여성 봉신의 이름을'.encode('utf-8')))
        try:
            pf.port(pf.DEF_SRC, bad_in, os.path.join(tmp, 'bad_out'), selected, cat, layout=pf.load_layout(pf.DEF_LAYOUT)); check(False, '099: 번역 줄이 달라도 중단하지 않음')
        except pi.PortError as e:
            check('번역 줄이 예상과 다르다' in str(e), f'099: 중단 사유 {str(e)[:120]}')
        # 전투 진입 문구가 제3의 문구면 멈추고, 사유는 그 문구의 표를 가리킨다(MISC-X01)
        bad_in = os.path.join(tmp, 'bad2'); shutil.copytree(dst, bad_in); p_ = os.path.join(bad_in, 'languages', 'en', 'game_menus.csv')
        raw = open(p_, 'rb').read(); a_, b_ = pf.ENCOUNTER_KO['game_menus.csv']['menu_simple_encounter'][0].encode('utf-8'), '{s2} 싸울 수 있는 병사는 {reg10}명입니다.^'.encode('utf-8')
        check(raw.count(b'menu_simple_encounter|' + a_) == 1, '전투 진입 문구: 만든 입력에 지금 문구가 없다')
        open(p_, 'wb').write(raw.replace(b'menu_simple_encounter|' + a_, b'menu_simple_encounter|' + b_))
        try:
            pf.port(pf.DEF_SRC, bad_in, os.path.join(tmp, 'bad2_out'), selected, cat, layout=pf.load_layout(pf.DEF_LAYOUT)); check(False, '전투 진입 문구가 달라도 중단하지 않음')
        except pi.PortError as e:
            check('번역 줄이 예상과 다르다' in str(e) and 'port_features.ENCOUNTER_KO' in str(e), f'전투 진입 문구: 중단 사유 {str(e)[:200]}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check_port(keys, cat, src_tab, NP, base_tab, NB):
    out = tempfile.mkdtemp(prefix='pf_test_')
    try:
        try:
            log = pf.port(pf.DEF_SRC, DST, out, keys, cat)
        except pi.PortError as e:
            return str(e).splitlines()
        NO = names(out); out_tab = tables(out)
        # 기존 레코드 불변
        edited = {e['target'] for e in log['hooks'] if e['kind'] == 'splice'} | {'menu:' + e['menu'] for e in log['hooks'] if e['kind'] == 'menu_option'}
        for k in ('script', 'menu'):
            a, b = out_tab[k][:len(base_tab[k])], base_tab[k]
            check(len(a) == len(b) and all(x == y for x, y in zip(a, b) if f'{k}:{y[0]}' not in edited), f'{keys}: 기존 {k} 바뀜')
        check_hooks(keys, out, log)
        # 화면: 모드 옵션 화면만 버튼 연산이 더해지고 나머지는 그대로
        import pf_settings
        skeys = [k for k in keys if not cat[k].get('no_setting')]
        for a, b in zip(out_tab['prsnt'][:len(base_tab['prsnt'])], base_tab['prsnt']):
            if b[0] == pf_settings.VASSAL_PRSNT and pf_settings.VASSAL_FEATURE in keys:
                # 선언된 예외(최종 검수 DSN-25): 봉신 칭호 설정 화면은 불러오기 트리거의 배치만 다시 쓴다. 머리는 그대로.
                # 이벤트 트리거는 원본 연산 60개 뒤, 마지막 end_try 앞에 닫기 분기 4개만 더한다(수정 지시서 7 DSN-62. 그 전에는 이벤트 트리거가 원본 그대로였다)
                ea, eb = a[3][1], b[3][1]
                check(a[:3] == b[:3] and len(a[3]) == len(b[3]) == 2 and ea[0] == eb[0] and len(ea[1]) == len(eb[1]) + 4 and ea[1][:60] == eb[1][:60] and ea[1][64:] == eb[1][60:]
                      and a[3][0][0] == b[3][0][0] and a[3][0][1] != b[3][0][1], f'{keys}: {b[0]}이 불러오기 트리거와 이벤트 트리거의 닫기 분기 말고도 바뀜')
                vassal_checks(keys, a, b, NO); continue
            if b[0] != pf_settings.HOOK_PRSNT or not skeys:     # 설정 없는 기능만이면 모드 옵션 화면도 그대로
                check(a == b, f'{keys}: 기존 화면 {b[0]} 바뀜'); continue
            trig = []
            for iv, o in a[3]:
                if float(iv) == -60.0:
                    o = o[:-4]
                elif float(iv) == -62.0:
                    o = o[:2] + o[6:]
                trig.append((iv, o))
            check((a[0], a[1], a[2], trig) == b, f'{keys}: 모드 옵션 화면이 버튼 외에도 바뀜')
        st = log['settings']; sp_ = next((r for r in out_tab['prsnt'] if r[0] == pf_settings.PRSNT), None)
        boxes = sum(1 for o, _ in sp_[3][0][1] if o == pi.OPC['create_check_box_overlay']) if st else 0
        check(boxes == len(skeys) and len(st['rows'] if st else []) == len(skeys), f'{keys}: 설정 화면 줄 {boxes}/{len(skeys)}')
        check(all(v in NO['var'] for r in (st['rows'] if st else []) for v in r['vars']), f'{keys}: 토글 변수 없음')
        check(len(out_tab['menu'][0:len(base_tab['menu'])]) == len(base_tab['menu']), f'{keys}: 메뉴 수 바뀜')
        for k in ('var', 'str', 'qstr', 'psys', 'snd', 'trp', 'itm', 'mesh'):
            check(NO[k][:len(NB[k])] == NB[k], f'{keys}: 기존 {k} 이름 목록 바뀜')
        for f, pre in (('strings.txt', 'str_'), ('quick_strings.txt', 'qstr_')):
            a = [x for x in read_lines(os.path.join(DST, f)) if x.startswith(pre)]
            b = [x for x in read_lines(os.path.join(out, f)) if x.startswith(pre)]
            check(b[:len(a)] == a, f'{keys}: 기존 {f} 줄 바뀜')
        # 검증기
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'validate.py'), out], capture_output=True, text=True, encoding='utf-8')
        check('오류 0건' in r.stdout and '경고 0건' in r.stdout, f'{keys}: validate {r.stdout[:300]}')
        # 의미 동일
        smap = {tuple(k.split(':')): v for k, v in log['slot_map'].items()}
        smap = {(k, int(a)): v for (k, a), v in smap.items()}
        added = {k: set(v) for k, v in log['added'].items()}
        gated = {t for v in log['npc_gated'].values() for t in v}

        opt = pf.feature_options(keys, cat); subst = opt['subst']

        def rename(k, nm):
            if nm in subst.get(k, {}) and not (k == 'trp' and (nm in opt['troops'] or nm in opt['holders'])):   # T0 대체표(직접 이식하는 병종은 대체 안 함)
                return subst[k][nm]
            return pf.PREFIX + nm.split('#')[0] if k in pf.RENAMED and pf.PREFIX + nm.split('#')[0] in added.get(k, ()) else nm

        def nulled(ops):
            """기대값에도 T0 범위 무력화를 적용한다(양끝이 대상에 없는 병종인 범위)."""
            res = []
            for opc, args in ops:
                nm = pi.op_name(opc)
                gone = lambda a: a > 0 and a >> TAG_SHIFT == 5 and (a & IDX_MASK) < len(NP['trp']) and NP['trp'][a & IDX_MASK] not in NB['trp'] and NP['trp'][a & IDX_MASK] not in subst.get('trp', {}) and NP['trp'][a & IDX_MASK] not in opt['troops']
                if nm in pf.RANGE_OPS and len(args) >= 3 and gone(args[1]) and gone(args[2]):
                    res.append([(opc & ~0x3FFFFFFF) | pi.OPC['eq'], [0, 1]] if nm == 'is_between' else [opc, [args[0], 0, 0]])
                else:
                    res.append([opc, args])
            return res
        def listed(ops, where):
            """기대값에도 범위 비교 -> 이름 목록 바꾸기를 적용한다(PF-C04·C07, range_lists에 든 레코드)."""
            if where not in opt['range_lists']:
                return ops
            res = []
            for opc, args in ops:
                tg_ = [a >> TAG_SHIFT if a > 0 else 0 for a in args[1:3]]
                if pi.op_name(opc) != 'is_between' or tg_ not in ([4, 4], [5, 5]):
                    res.append([opc, args]); continue
                k = 'itm' if tg_[0] == 4 else 'trp'; x, y = args[1] & IDX_MASK, args[2] & IDX_MASK; S, D = NP[k], NO[k]
                if S[x] in D and S[y] in D and set(S[x:y]) == set(D[D.index(S[x]):D.index(S[y])]):
                    res.append([opc, args]); continue
                keep = [i for i in range(x, y) if S[i] in D]
                if opc & 0x80000000:      # 부정 범위는 원소별 neq(수정 지시서 5 PF-C07·PF-N01)
                    res += [[pi.OPC['eq'] | 0x80000000, [args[0], (tg_[0] << TAG_SHIFT) | i]] for i in keep]; continue
                res += [[pi.OPC['eq'] | (0x40000000 if (opc & 0x40000000 or i != keep[-1]) else 0), [args[0], (tg_[0] << TAG_SHIFT) | i]] for i in keep]
                if not keep:
                    res.append([(opc & ~0x3FFFFFFF) | pi.OPC['eq'], [0, 1]])
            return res
        sp = {n: r for n, r in zip(NP['script'], src_tab['script'])}
        import pf_hooks
        drops = {h['script']: set(h['drop']) for k in keys for h in cat[k].get('hooks', []) if h['type'] == 'script_drop'}
        psym = pf_hooks.Module(pf.DEF_SRC, NP)
        for name, flag, ops in out_tab['script'][len(base_tab['script']):]:
            if not name.startswith(pf.PREFIX):
                continue        # 엔진 콜백을 원래 이름으로 추가한 것(add_script). 다시 쓴 판일 수 있어 기호 비교 제외, validate로 확인
            orig = name[len(pf.PREFIX):]
            check(orig in sp, f'{keys}: 원본 없는 스크립트 {name}')
            if orig in sp:
                src_ops = sp[orig][2]
                if orig in drops:      # script_drop 훅으로 뺀 연산은 기대값에서도 뺀다
                    src_ops = [o for o, s in zip(src_ops, psym.sym(src_ops)) if s not in drops[orig]]
                for k2 in keys:      # script_insert 훅으로 끼운 연산은 기대값에도 끼운다
                    for h in cat[k2].get('hooks', []):
                        if h['type'] == 'script_insert' and h['script'] == orig:
                            at = pf_hooks.find(src_ops, h['anchor'], psym.N, psym.kinds, 'test')
                            src_ops = src_ops[:at] + pf_hooks.assemble(h['ops'], psym, 'test') + src_ops[at:]
                a_, b_ = sym_ops(ops, NO), sym_ops(nulled(listed(src_ops, f'script {orig}')), NP, smap, rename, gated)
                if a_ != b_ and os.environ.get('PF_TEST_DEBUG'):
                    dd = [(i, x, y) for i, (x, y) in enumerate(zip(a_, b_)) if x != y][:6]
                    print('   DEBUG', name, len(a_), len(b_), dd)
                check(a_ == b_ and flag == sp[orig][1], f'{keys}: 스크립트 {name} 의미 다름')
        pp = {r[0]: r for r in src_tab['prsnt']}
        for name, flags, mesh, trig in out_tab['prsnt'][len(base_tab['prsnt']):]:
            if name == pf_settings.PRSNT:
                continue
            o = pp[name]
            check(flags == o[1] and NO['mesh'][mesh] == NP['mesh'][o[2]] and len(trig) == len(o[3]), f'{keys}: 화면 {name} 머리 다름')
            for (iv, a), (iv2, b) in zip(trig, o[3]):
                check(iv == iv2 and sym_ops(a, NO) == sym_ops(nulled(b), NP, smap, rename, gated), f'{keys}: 화면 {name} 트리거 다름')
        mp = {r[0]: r for r in src_tab['menu']}
        for name, flags, text, mesh, cond, opts in out_tab['menu'][len(base_tab['menu']):]:
            o = mp[name]
            ov = opt['menu_over'].get(name)
            if ov:          # T0 메뉴 덮어쓰기: 남길 선택지 순서와 다시 쓴 결과를 기대값에 적용
                by = {y[0]: y for y in o[5]}
                eo = [(oid, by[oid][1], by[oid][2], pf_hooks.assemble(ov['cons'][oid], psym, 'test') if oid in ov.get('cons', {}) else by[oid][3], by[oid][4])
                      for oid in ov.get('options', list(by))]
                o = o[:5] + (eo,)
            check((flags, text, mesh, len(opts)) == o[1:4] + (len(o[5]),) and sym_ops(cond, NO) == sym_ops(nulled(o[4]), NP, smap, rename, gated), f'{keys}: 메뉴 {name} 머리 다름')
            for x, y in zip(opts, o[5]):
                check(x[0] == y[0] and x[2] == y[2] and x[4] == y[4] and sym_ops(x[1], NO) == sym_ops(nulled(y[1]), NP, smap, rename, gated)
                      and sym_ops(x[3], NO) == sym_ops(nulled(y[3]), NP, smap, rename, gated), f'{keys}: 메뉴 {name}.{x[0]} 다름')
        n = {k: len(v) for k, v in log['added'].items()}
        print(f'  통과 {",".join(keys)}: 추가 {n}, 슬롯 재배정 {log["slot_map"]}, 계산 슬롯 {len(log["slot_dynamic"])}, 병종 비교 차단 {len(gated)}')
        return None
    finally:
        shutil.rmtree(out, ignore_errors=True)


def t0_tests(cat, src_tab, NP, base_tab, NB):
    """T0(2026-11-28) 이식기 확장: 범위 무력화, 메시 추가, 대체표, 메뉴 덮어쓰기."""
    import copy
    print('6. T0 이식기 확장')
    c = copy.deepcopy(cat)
    # 범위 무력화: 신규 군축은 pandol 동료 범위 양끝(trp_RK_npc1~trp_GDnewnpc_end)만 막던 기능
    out = tempfile.mkdtemp(prefix='pf_test_')
    try:
        log = pf.port(pf.DEF_SRC, DST, out, ['disarmament'], c)
        check(len(log['range_null']) >= 1 and all(x[2:] == ['trp_RK_npc1', 'trp_GDnewnpc_end'] for x in log['range_null']), f'범위 무력화 기록 {log["range_null"]}')
    except pi.PortError as e:
        check(False, f'범위 무력화 이식 실패 {str(e)[:200]}')
    finally:
        shutil.rmtree(out, ignore_errors=True)
    check(check_port(['disarmament'], c, src_tab, NP, base_tab, NB) is None, '범위 무력화 기능 의미 비교 실패')
    # 메시 추가: 리소스가 본체 core_ui_meshes.brf에 있는 관계 막대 4개
    c['faction_relations']['meshes'] = ['mesh_relation_bar', 'mesh_reln_pointer', 'mesh_relation_bar_vertical', 'mesh_reln_pointer_vertical']
    out = tempfile.mkdtemp(prefix='pf_test_')
    try:
        log = pf.port(pf.DEF_SRC, DST, out, ['faction_relations'], c)
        a, b = read_lines(os.path.join(DST, 'meshes.txt')), read_lines(os.path.join(out, 'meshes.txt'))
        pa, _ = pi.split_tail(a); pb, _ = pi.split_tail(b)
        check(int(pb[0]) == int(pa[0]) + 4 and pb[1:len(pa)] == pa[1:] and [x.split()[0] for x in pb[len(pa):]] == c['faction_relations']['meshes'], '메시 추가 결과 다름')
    except pi.PortError as e:
        check(False, f'메시 추가 이식 실패 {str(e)[:200]}')
    finally:
        shutil.rmtree(out, ignore_errors=True)
    # 허용 목록 없이는 여전히 막힘
    try:
        c2 = copy.deepcopy(cat); c2['faction_relations'].pop('meshes', None)
        out = tempfile.mkdtemp(prefix='pf_test_'); pf.port(pf.DEF_SRC, DST, out, ['faction_relations'], c2); check(False, '허용 목록 없는 메시가 통과함')
    except pi.PortError:
        pass
    finally:
        shutil.rmtree(out, ignore_errors=True)
    # 대체표의 대상이 없으면 오류
    c['start_as_lord']['subst'] = {'pt': {'pt_kingdom_2_new_reinforcements_a': 'pt_no_such'}}
    try:
        out = tempfile.mkdtemp(prefix='pf_test_'); pf.port(pf.DEF_SRC, DST, out, ['start_as_lord'], c); check(False, '없는 대체 대상이 통과함')
    except pi.PortError:
        pass
    finally:
        shutil.rmtree(out, ignore_errors=True)
    # 시작 선택지: 진영 개혁·기사단 모드 메뉴가 끌려오지 않는다
    out = tempfile.mkdtemp(prefix='pf_test_')
    try:
        log = pf.port(pf.DEF_SRC, DST, out, ['start_choice'], cat)
        check(sorted(log['added']['menu']) == sorted(['menu_start_game_choice', 'menu_start_game_open_ammo_decrease_or_not', 'menu_start_game_build_all_knighthoods_or_not']), f'시작 선택지 메뉴 {log["added"]["menu"]}')
        check(log['settings'] is None and not log['added'].get('var'), '시작 선택지가 설정·변수를 추가함')
    finally:
        shutil.rmtree(out, ignore_errors=True)
    # 보관 병종(T4): 다섯 개 모두 병종 목록 맨 끝에, 기존 병종 줄은 그대로, 이름은 한국어
    out = tempfile.mkdtemp(prefix='pf_test_')
    try:
        log = pf.port(pf.DEF_SRC, DST, out, ['lord_title'], cat)
        hs = cat['lord_title']['holders']
        check(log['added'].get('trp') == list(hs), f'보관 병종 {log["added"].get("trp")}')
        a, b = read_lines(os.path.join(DST, 'troops.txt')), read_lines(os.path.join(out, 'troops.txt'))
        pa, _ = pi.split_tail(a)
        check(int(b[1]) == int(a[1]) + len(hs) and b[2:len(pa)] == pa[2:], '보관 병종 추가 외에 병종 파일이 바뀜')
        heads = [x.split() for x in b if x.split()[:1] and x.split()[0] in hs]
        check([h[1].translate(pf._PROTECT) == h[1] and h[1].encode('latin-1').decode('utf-8') == hs[h[0]] for h in heads] == [True] * len(hs), '보관 병종 이름')
    except pi.PortError as e:
        check(False, f'보관 병종 이식 실패 {str(e)[:200]}')
    finally:
        shutil.rmtree(out, ignore_errors=True)
    # NPC 시범: 동료 병종 장비가 이름 기준으로 같고(빠진 소지품 제외), 대화 상태가 모두 목록 안
    out = tempfile.mkdtemp(prefix='pf_test_')
    try:
        log = pf.port(pf.DEF_SRC, DST, out, ['npc_companions_pilot'], cat)
        NPn, NOn = pi.names_of(pf.DEF_SRC), pi.names_of(out)
        inv = lambda d, N, n: [N['itm'][int(x)] for x in next(L[k + 1] for k, L in [(k, pf.raw_lines(os.path.join(d, 'troops.txt'))) for k in [None]] for k in [next(i for i, y in enumerate(L) if y.split()[:1] == [n])]).split()[0::2] if int(x) >= 0]
        dropped = {x.split(':')[1] for x in log['troop_items_dropped']}
        isub = cat['npc_companions_pilot'].get('subst', {}).get('itm', {})
        for n in cat['npc_companions_pilot']['troops']:
            a = [isub.get(x, x) for x in inv(pf.DEF_SRC, NPn, n) if x not in dropped]
            check(a == inv(out, NOn, n), f'동료 {n} 장비 다름')
        ns = sum(1 for x in pf.raw_lines(os.path.join(out, 'dialog_states.txt')) if x.strip())
        bad = [x.split()[0] for x in pf.raw_lines(os.path.join(out, 'conversation.txt')) if x.startswith('dlga_') and x.split()[0] in log['added']['dlg']
               and not (int(x.split()[2]) < ns)]
        check(not bad and log['dialogs']['added'] == len(log['added']['dlg']), f'대화 상태 범위 밖 {bad[:3]}')
    except pi.PortError as e:
        check(False, f'NPC 시범 이식 실패 {str(e)[:200]}')
    finally:
        shutil.rmtree(out, ignore_errors=True)
    # 대화 사양은 기능별로 고른다: 무기 2세트의 only가 동료 대화를 빼면 안 되고(2026-11-28 회귀), 경유 인물 배치 트리거가 붙어야 한다
    out = tempfile.mkdtemp(prefix='pf_test_')
    try:
        log = pf.port(pf.DEF_SRC, DST, out, ['npc_companions_pilot', 'weapon_sets'], cat)
        ids = {x.split()[0] for x in pf.raw_lines(os.path.join(out, 'conversation.txt')) if x.startswith('dlga_')}
        need = ['dlga_lord_talk:npc_Elris', 'dlga_lord_talk:npc_Chia3_2_Y', 'dlga_lord_talk:npc_Agrael6_1_Y', 'dlga_member_talk:member_toggle_weapons']
        check(all(n in ids for n in need), f'동료·무기 세트 대화 빠짐 {[n for n in need if n not in ids]}')
        bad_ids = ('dlga_free:view_char_requested_answer_Jack', 'dlga_lord_talk:npc_Revens7', 'dlga_village_elder_talk:village_elder_Ezreal_1')
        check(not any(i.startswith(bad_ids) for i in log['added']['dlg']), '다른 체계 영웅 대화가 들어옴(only 밖)')
        check('dlga_lord_talk:npc_Agrael2' in log['added']['dlg'] and 'dlga_free:view_popg_tavern_party_npc_employ_p1' in log['added']['dlg'], '용병 영웅·그리폰 대화 빠짐')
        check(log['added'].get('pt') == ['pt_forest_Griffon', 'pt_forest_Griffon2', 'pt_merc_Valinor', 'pt_merc_Valinor2', 'pt_Kaldasar'], '부대 틀 이식 순서')
        nt = lambda d: int(pf.raw_lines(os.path.join(d, 'triggers.txt'))[1])
        ntrig = sum(1 for h in cat['npc_companions_pilot']['hooks'] if h['type'] == 'trigger')
        check(nt(out) == nt(DST) + ntrig, f'지도 트리거 추가 수 {nt(out) - nt(DST)}/{ntrig}')
        NOn = pi.names_of(out)
        check(all(n in NOn['trp'] for n in cat['npc_companions_pilot']['troops']) and 'trp:trp_npc_azrael->trp_quick_battle_troops_end' not in log['subst_used'],
              '이식 병종이 대체표로 바뀜')
        T = pf.raw_lines(os.path.join(out, 'simple_triggers.txt'))
        check(int(T[1]) == int(pf.raw_lines(os.path.join(DST, 'simple_triggers.txt'))[1]) + 1, '경유 인물 배치 트리거 없음')
    except pi.PortError as e:
        check(False, f'동료+무기 세트 이식 실패 {str(e)[:200]}')
    finally:
        shutil.rmtree(out, ignore_errors=True)
    print('  T0', '통과' if not fails else '실패')


# 최종 검수 PF-C01: pandol 컴파일 파일이 한 칸 밀린 번호로 가리키던 문자열(앞)과 문맥에 맞는 문자열(뒤). 이식 코드에 닿는 7개
QSTR_PAIRS = (('qstr_popg_A_dying_knight_1', 'qstr_popg_soldier_add'), ('qstr_popg_npc_leave_player_party', 'qstr_popg_npc_leave_c'),
              ('qstr_popg_player_add_strength', 'qstr_popg_npc_add'), ('qstr_popg_give_chicken', 'qstr_popg_player_add_skill_24'),
              ('qstr_Gregory', 'qstr_barclay_culture_unlock'), ('qstr_mercenary_broadcast2_{s1}_{s2}', 'qstr_mercenary_broadcast_{s1}_{s2}'),
              ('qstr_Wendeere2', 'qstr_mercenary_broadcast2_{s1}_{s2}'))
LANG_BASE = os.path.join(HERE, '..', '..', 'build', 'pandol_overlay', 'files', 'languages', 'en')     # 8단계 상태의 번역 csv(10단계 입력)


def audit_tests(cat, selected):
    """최종 검수(2026-12-04) PF-C01·C02·C03·C04·C07·C12·C13: 빌드 선택 목록을 번역 csv가 있는 입력에 이식해 생성 결과를 본다."""
    import re
    import pf_hooks
    import pf_settings
    print('7. 최종 검수 결함(PF-C01~C13)')
    # PF-C01 이름표: pandol은 3555번부터 컴파일 번호가 파일 줄 번호보다 1 크다. Complete 이름표는 그대로
    fn = getattr(pf, 'qstr_compiled', None)
    check(fn is not None, 'PF-C01: 번호 밀림 보정 함수 없음')
    if fn:
        raw = pi.names_of(pf.DEF_SRC)['qstr']; c = fn(raw)
        check(len(c) == len(raw) + 1 and c[3553] == raw[3553] and c[3555] == raw[3554] and c[len(raw)] == raw[-1] and c[3554] not in raw, 'PF-C01: pandol 이름표 보정이 다름')
        base = pi.names_of(DST)['qstr']
        check(fn(base) == base, 'PF-C01: 대상 모듈 이름표가 바뀜')
    # PF-C02 치환표
    fx = getattr(pf, 'fix_glyphs', None)
    check(fx is not None, 'PF-C02: 글꼴 치환 함수 없음')
    if fx:
        check(fx('가 · 나【다】——라', 't') == '가, 나[다]--라', f"PF-C02: 치환 결과 {fx('가 · 나【다】——라', 't')}")
        try:
            fx('가★나', 't'); check(False, 'PF-C02: 치환표에 없는 글자가 통과함')
        except pi.PortError:
            pass
    # PF-C13 문구
    check('미연결' not in pf_settings.label(dict(name='시험', key='x')), 'PF-C13: 훅 없는 기능 이름에 (미연결)')
    if not os.path.isdir(LANG_BASE):
        check(False, f'번역 csv 입력 없음: {LANG_BASE}'); return
    tmp = tempfile.mkdtemp(prefix='pf_test_'); dst = os.path.join(tmp, 'in'); out = os.path.join(tmp, 'out')
    try:
        os.makedirs(dst)
        for f in os.listdir(DST):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(DST, f), os.path.join(dst, f))
        shutil.copytree(LANG_BASE, os.path.join(dst, 'languages', 'en'))
        try:
            log = pf.port(pf.DEF_SRC, dst, out, selected, cat, layout=pf.load_layout(pf.DEF_LAYOUT))
        except pi.PortError as e:
            check(False, f'검수 시험 이식 실패 {str(e)[:300]}'); return
        NO = names(out); M = pf_hooks.Module(out, NO); NP = names(pf.DEF_SRC); MP = pf_hooks.Module(pf.DEF_SRC, NP)
        added_dlg = set(log['added'].get('dlg', []))
        dsym = {did: [M.sym(h['cond']), M.sym(h['cons'])] for did, hits in M.dialogs().items() for h in hits if did in added_dlg}
        refs = lambda q: sum(s.split().count(q) for a, b in dsym.values() for s in a + b)
        ssym = {n: M.sym(r[2]) for n, r in M.scripts().items() if n.startswith(pf.PREFIX)}
        uses = lambda n, q: any(q in s.split() for s in ssym.get(n, []))
        # PF-C01: 동료 합류 24곳·병사 합류 61곳이 문맥에 맞는 문자열을 가리키고, 밀린 이름은 그 자리에 남지 않는다
        check(refs('qstr_popg_npc_add') == 24 and refs('qstr_popg_player_add_strength') == 0, f"PF-C01: 동료 합류 문구 참조 {refs('qstr_popg_npc_add')}/24, 밀린 참조 {refs('qstr_popg_player_add_strength')}")
        check(refs('qstr_popg_soldier_add') == 61 and refs('qstr_popg_A_dying_knight_1') == 0, f"PF-C01: 병사 합류 문구 참조 {refs('qstr_popg_soldier_add')}/61, 밀린 참조 {refs('qstr_popg_A_dying_knight_1')}")
        check(refs('qstr_barclay_culture_unlock') == 1 and refs('qstr_Gregory') == 0, 'PF-C01: 바클레이 문화 해금 문구')
        check(uses('pf_blood_inc', 'qstr_popg_player_add_skill_24') and not uses('pf_blood_inc', 'qstr_popg_give_chicken'), 'PF-C01: 강인함 체력 회복 문구')
        loop = 'pf_tavern_hero_party_loop'
        check(uses(loop, 'qstr_popg_npc_leave_c') and uses(loop, 'qstr_mercenary_broadcast_{s1}_{s2}') and uses(loop, 'qstr_mercenary_broadcast2_{s1}_{s2}')
              and not uses(loop, 'qstr_popg_npc_leave_player_party') and not uses(loop, 'qstr_Wendeere2'), 'PF-C01: 용병 영웅 알림 문구')
        aq = log['added'].get('qstr', [])
        new_only = [b for a, b in QSTR_PAIRS if b not in aq]; old_left = [a for a, b in QSTR_PAIRS if a in aq and a not in [y for _, y in QSTR_PAIRS]]
        check(not new_only and not old_left, f'PF-C01: 추가 문자열 목록에 없는 새 이름 {new_only}, 남은 밀린 이름 {old_left}')
        # PF-C02: 붙인 번역 줄 전부가 글꼴 검사를 통과한다
        for f in pf.CSV_FILES.values():
            op_ = os.path.join(out, 'languages', 'en', f)
            if not os.path.exists(op_):
                continue
            have = {ln.split('|', 1)[0] for ln in open(os.path.join(dst, 'languages', 'en', f), encoding='utf-8-sig').read().split('\n') if '|' in ln}
            new = [ln for ln in open(op_, encoding='utf-8-sig').read().split('\n') if '|' in ln and ln.split('|', 1)[0] not in have]
            bad = [ln[:60] for ln in new if not pf_settings.font_ok(ln.split('|', 1)[1])]
            check(new and not bad, f'PF-C02: {f} 이식 줄 {len(new)}개 중 글꼴 밖 글자 {len(bad)}줄 {bad[:3]}')
        # PF-C03: 무기 2세트 동료 대화는 설정에서 켰을 때만
        tw = dsym.get('dlga_member_talk:member_toggle_weapons')
        check(bool(tw) and tw[0][:1] == ['!eq pf_on_weapon_sets 0'], f'PF-C03: 동료 대화 조건 첫 연산 {tw[0][:1] if tw else None}')
        # PF-C04: 장비 강화 대화의 제외 아이템 집합이 pandol과 같다(대상에 없는 아이템 제외). 범위 경고 없음
        hz = 'dlga_lord_talk:npc_Hazeldine3_1_Y'
        isub = {k: v for key in selected for k, v in cat[key].get('subst', {}).get('itm', {}).items()}

        def excluded(ops, N):
            """조건 첫 try 블록(연산 6~70)의 or 사슬이 가리키는 아이템 이름 집합."""
            k0 = next(i for i, (o, _) in enumerate(ops) if pi.op_name(o) == 'try_begin'); got = set()
            for o, a in ops[k0 + 1:]:
                nm = pi.op_name(o)
                if nm == 'is_between':
                    got |= set(N['itm'][a[1] & IDX_MASK:a[2] & IDX_MASK])
                elif nm == 'eq':
                    got.add(N['itm'][a[1] & IDX_MASK])
                else:
                    break
            return got
        want = {isub.get(n, n) for n in excluded(MP.dialog(hz)['cond'], NP)}; gone = sorted(n for n in want if n not in NO['itm'])
        got = excluded(M.dialog(hz)['cond'], NO)
        check(got == want - set(gone), f'PF-C04: 강화 제외 아이템 집합 다름(빠짐 {len(want - set(gone) - got)}, 더 들어감 {len(got - want)})')
        check(gone == ['itm_Demon_food'], f'PF-C04: 대상에 없어 뺀 아이템 {gone}')
        rw = [x for x in log['range_warnings'] if x[0] == f'dlg {hz}']
        check(not rw, f'PF-C04: 범위 경고 {len(rw)}건')
        # PF-C07: 자동 판매가 이식 동료를 목록으로 비교한다. 범위 경고 없음, 쓰지 않는 대체표 없음
        comp = [n for n in NP['trp'][NP['trp'].index('trp_npc_azrael'):NP['trp'].index('trp_quick_battle_troops_end')] if n in NO['trp']]
        sell = ssym.get('pf_auto_sell_all', [])
        check(len(comp) == 10 and all(f'or:eq :l9 {n}' in sell for n in comp), f'PF-C07: 자동 판매의 동료 목록 비교 {sum(1 for n in comp if f"or:eq :l9 {n}" in sell)}/{len(comp)}')
        check(not [x for x in log['range_warnings'] if x[0] == 'script auto_sell_all'], 'PF-C07: 자동 판매 범위 경고가 남음')
        check('subst' not in cat['auto_sell'], 'PF-C07: auto_sell의 쓰지 않는 대체표가 남음')
        print('   남은 범위 경고:', [x[0] for x in log['range_warnings']])
        # PF-C12: 단순 트리거 간격 형식
        T = pf.raw_lines(os.path.join(out, 'simple_triggers.txt')); n = int(T[1])
        bad = [x.split()[0] for x in T[2:2 + n] if not re.fullmatch(r'-?\d+\.\d{6}', x.split()[0])]
        check(not bad, f'PF-C12: 간격 형식이 다른 단순 트리거 {bad}')
        # PF-C13: 설정 화면 안내
        with open(os.path.join(out, 'quick_strings.txt'), 'rb') as fh:
            note = next(x for x in fh.read().decode('utf-8', 'replace').split('\n') if x.startswith('qstr_pf_note '))
        check('미연결' not in note, 'PF-C13: 설정 화면 안내에 (미연결)')
        check(not any('미연결' in r['label'] for r in log['settings']['rows']), 'PF-C13: 설정 줄 이름에 (미연결)')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def audit5_tests(cat, selected):
    """수정 지시서 5(2026-12-04): PF-C06·C08·C09·C10·C11·C14, PF-C07의 부정 범위, PF-N01, PF-N02, 재확인에서 더한 PF-N03."""
    import copy
    import json
    import pf_hooks
    import pf_settings
    import port_skin_hair as psh
    print('8. 수정 지시서 5(PF-C06~C14, PF-N01~N03)')
    lay = pf.load_layout(pf.DEF_LAYOUT)
    count = lambda d, f: int(pf.raw_lines(os.path.join(d, f))[1])
    tmp = tempfile.mkdtemp(prefix='pf_test_')
    try:
        # PF-C06 (가) 편집이 0개여도 배치의 자리표가 붙는다
        d0 = os.path.join(tmp, 'apply'); os.makedirs(d0)
        for f in os.listdir(DST):
            if f.endswith('.txt'):
                shutil.copyfile(os.path.join(DST, f), os.path.join(d0, f))
        pf_hooks.apply(d0, [], ['x#0', 'x#1'], ['y#0'])
        check(count(d0, 'simple_triggers.txt') == count(DST, 'simple_triggers.txt') + 2, 'PF-C06: 편집 0개일 때 단순 트리거 자리표가 붙지 않음')
        check(count(d0, 'triggers.txt') == count(DST, 'triggers.txt') + 1, 'PF-C06: 편집 0개일 때 트리거 자리표가 붙지 않음')
        last = pf.raw_lines(os.path.join(d0, 'simple_triggers.txt'))[1 + count(d0, 'simple_triggers.txt')].split()
        check(last == [pf_hooks.PLACEHOLDER_INTERVAL, '0'], f'PF-C06: 단순 트리거 자리표 모양 {last}')
        # PF-C06 (나) 기능을 뺀 선택에서도 단순 트리거·트리거 수(= 뒤 단계가 붙이는 레코드의 번호)가 전체 선택과 같다
        full = os.path.join(tmp, 'full'); log = pf.port(pf.DEF_SRC, DST, full, selected, cat, layout=lay)
        want = (count(full, 'simple_triggers.txt'), count(full, 'triggers.txt'))
        owners = [k for k in selected if any(h['type'] in ('simple_trigger', 'trigger') for h in cat[k].get('hooks', []))]
        for tag, sel in (('하나 뺌', [k for k in selected if k != owners[0]]), ('트리거 기능 모두 뺌', [k for k in selected if k not in owners])):
            o = os.path.join(tmp, 'less_' + str(len(sel)))
            try:
                pf.port(pf.DEF_SRC, DST, o, sel, cat, layout=lay)
                got = (count(o, 'simple_triggers.txt'), count(o, 'triggers.txt'))
                check(got == want, f'PF-C06: {tag}({len(sel)}개) 단순 트리거·트리거 수 {got} != 전체 선택 {want}')
            except pi.PortError as e:
                check(False, f'PF-C06: {tag} 이식 실패 {str(e)[:200]}')
        # PF-C08: 배치와 결과가 다르면 --update-layout 없이는 실패 종료. 지금 배치로는 성공 종료
        run = lambda o, layout: subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'port_features.py'), DST, o, '--layout', layout, '--log', o + '_log.json'],
                                               capture_output=True, text=True, encoding='utf-8')
        r = run(os.path.join(tmp, 'c08_ok'), pf.DEF_LAYOUT)
        check(r.returncode == 0 and '배치 고정 목록과 다름' not in r.stdout + r.stderr, f'PF-C08: 지금 배치로 실패하거나 경고 {r.returncode} {(r.stdout + r.stderr)[-200:]}')
        bad = dict(lay); bad['vars'] = lay['vars'][:-1]; bp = os.path.join(tmp, 'bad_layout.json')
        with open(bp, 'w', encoding='utf-8') as fh:
            json.dump(bad, fh, ensure_ascii=False)
        r = run(os.path.join(tmp, 'c08_bad'), bp)
        check(r.returncode != 0, 'PF-C08: 어긋난 배치로도 성공 종료')
        with open(bp, encoding='utf-8') as fh:
            check(json.load(fh) == bad, 'PF-C08: --update-layout 없이 배치 파일이 바뀜')
        # PF-C09: toggles가 있는 기능의 menu_option 조건 변수 = 설정 화면이 바꾸는 변수
        c = copy.deepcopy(cat); f = c['inventory_sort']; f['toggles'] = ['g_blood_inc']; f['seeds'] = f['seeds'] + ['var:g_blood_inc']
        o = os.path.join(tmp, 'c09')
        try:
            log9 = pf.port(pf.DEF_SRC, DST, o, ['inventory_sort'], c)
            h = next(h for h in f['hooks'] if h['type'] == 'menu_option'); M = pf_hooks.Module(o, names(o))
            opt = next(x for x in M.menus()[h['menu']][5] if x[0] == h['id']); first = M.sym(opt[1][:1])
            sv = log9['settings']['rows'][0]['vars'][0]
            check(first == [f'!eq {sv} 0'] and sv == 'pf_g_blood_inc', f'PF-C09: 선택지 조건 {first}, 설정 화면 변수 {sv}')
        except pi.PortError as e:
            check(False, f'PF-C09: 이식 실패 {str(e)[:200]}')
        # PF-C10: mode all인 splice 훅에 expect가 없으면 멈춘다
        key, hk = next((k, i) for k in selected for i, h in enumerate(cat[k].get('hooks', [])) if h['type'] == 'splice' and h['mode'] == 'all')
        c = copy.deepcopy(cat); del c[key]['hooks'][hk]['expect']
        try:
            pf.port(pf.DEF_SRC, DST, os.path.join(tmp, 'c10'), [key], c); check(False, f'PF-C10: expect 없는 mode all 훅({key})이 통과함')
        except pi.PortError as e:
            check('expect' in str(e), f'PF-C10: 다른 까닭으로 멈춤 {str(e)[:120]}')
        # PF-C11: 이식 병종의 장면 칸이 0이 아니면 멈춘다(지금 124개는 위의 전체 이식이 통과)
        victim = cat['npc_companions_pilot']['troops'][0]; real = pf.raw_lines

        def fake(path):
            L = real(path)
            if os.path.basename(path) == 'troops.txt' and os.path.dirname(os.path.abspath(path)) == os.path.abspath(pf.DEF_SRC):
                k = next(i for i, x in enumerate(L) if x.split()[:1] == [victim]); t = L[k].split(); t[5] = '589921'; L[k] = ' '.join(t)
            return L
        pf.raw_lines = fake
        try:
            pf.port(pf.DEF_SRC, DST, os.path.join(tmp, 'c11'), ['npc_companions_pilot'], cat); check(False, 'PF-C11: 장면 칸에 값이 있는 병종이 통과함')
        except pi.PortError as e:
            check(victim in str(e) and '장면' in str(e), f'PF-C11: 다른 까닭으로 멈춤 {str(e)[:120]}')
        finally:
            pf.raw_lines = real
        # PF-C14: module.ini의 리소스 줄 빼기는 줄 끝에 기대지 않는다
        drop = getattr(psh, 'drop_resource_line', None)
        check(drop is not None, 'PF-C14: 리소스 줄을 찾는 함수 없음')
        if drop:
            body = ['# c', 'load_mod_resource = a', 'load_mod_resource = pandol_port_mat_hair', 'load_mod_resource = pandol_port_meshes_hair', 'scan_module_textures = 1', '']
            for nl in ('\r\n', '\n'):
                b = nl.join(body).encode('latin-1'); old = b.replace(b'load_mod_resource = pandol_port_mat_hair\r\n', b'')
                got = drop(b, 'pandol_port_mat_hair'); wantb = nl.join(body[:2] + body[3:]).encode('latin-1')
                check(got == wantb and (nl != '\r\n' or got == old), f'PF-C14: 줄 끝 {nl!r} 입력의 결과가 다름')
            try:
                drop('\r\n'.join(body[:2] + body[3:]).encode('latin-1'), 'pandol_port_mat_hair'); check(False, 'PF-C14: 리소스 줄이 없는 입력이 통과함')
            except pi.PortError:
                pass
        # 아래는 번역 csv가 있는 입력에 빌드 선택 목록을 이식해 본다
        if not os.path.isdir(LANG_BASE):
            check(False, f'번역 csv 입력 없음: {LANG_BASE}'); return
        dst = os.path.join(tmp, 'in'); out = os.path.join(tmp, 'out'); os.makedirs(dst)
        for f_ in os.listdir(DST):
            if f_.endswith('.txt'):
                shutil.copyfile(os.path.join(DST, f_), os.path.join(dst, f_))
        shutil.copytree(LANG_BASE, os.path.join(dst, 'languages', 'en'))
        try:
            log = pf.port(pf.DEF_SRC, dst, out, selected, cat, layout=lay)
        except pi.PortError as e:
            check(False, f'지시서 5 시험 이식 실패 {str(e)[:300]}'); return
        NO = names(out); M = pf_hooks.Module(out, NO); NP = names(pf.DEF_SRC); MP = pf_hooks.Module(pf.DEF_SRC, NP)
        # PF-C07(남은 부분): 동료 대화의 부정 범위가 원소별 neq 목록이 된다. pandol 범위 안의 병종은 거짓, 밖은 참
        tw = 'dlga_member_talk:member_toggle_weapons'; cond = M.sym(M.dialog(tw)['cond'])
        rng = NP['trp'][NP['trp'].index('trp_npc_azrael'):NP['trp'].index('trp_quick_battle_troops_end')]
        inside = [n for n in rng if n in NO['trp']]; neq = {s.split()[2] for s in cond if s.startswith('!eq g_talk_troop trp_')}
        holds = lambda n: n not in neq          # 나란히 놓인 neq가 모두 참인가(이 병종이 목록에 없을 때만)
        check(not [x for x in log['range_warnings'] if x[0] == f'dlg {tw}'], 'PF-C07: 동료 대화의 범위 경고가 남음')
        check(not any('is_between' in s and 'trp_npc_azrael' in s for s in cond), 'PF-C07: 동료 대화에 pandol 동료 범위 비교가 남음')
        check(len(inside) == 10 and not any(holds(n) for n in inside), f'PF-C07: 범위 안 병종에서 조건이 참 {[n for n in inside if holds(n)]}')
        check(all(holds(n) for n in NO['trp'] if n not in rng), 'PF-C07: 범위 밖 병종에서 조건이 거짓')
        check(sorted(n for n in rng if n not in NO['trp']) == ['trp_npc_pending_11'], f"PF-C07: 대상에 없어 뺀 병종 {sorted(n for n in rng if n not in NO['trp'])}")
        # PF-N01: lance_broke의 부정 아이템 범위 4개(pandol 5·3·5·17개가 Complete에서는 388·661·663·685개)가 원소별 neq가 된다
        lb = M.sym(M.scripts()['pf_lance_broke'][2])
        ends = (('itm_Excalibur', 'itm_Falcon_Lance'), ('itm_Fightingpriest_Sword', 'itm_Nizza_Throwing_Knives'), ('itm_Zangetsu', 'itm_crown1'), ('itm_Gladiator_Champion_Longsword', 'itm_monvtou_2'))
        wantn = [n for a, b in ends for n in NP['itm'][NP['itm'].index(a):NP['itm'].index(b)]]
        check(not [x for x in log['range_warnings'] if x[0] == 'script lance_broke'], 'PF-N01: lance_broke 범위 경고가 남음')
        check(len(wantn) == 30 and all(f'!eq :l14 {n}' in lb for n in wantn) and not any(f'!is_between :l14 {a} {b}' in lb for a, b in ends),
              f"PF-N01: lance_broke 목록 비교 {sum(1 for n in wantn if f'!eq :l14 {n}' in lb)}/{len(wantn)}")
        check(not log['range_warnings'], f"남은 범위 경고 {[x[0] for x in log['range_warnings']]}")
        # PF-N02: 병사 합류 알림은 reg0(더한 인원: party_add_members가 채운다)과 s1(병종 이름)을 쓴다. 번역 줄이 그 순서와 맞는다
        qn = 'qstr_popg_soldier_add'; uses = bad_use = 0
        for did, hits in M.dialogs().items():
            for h in hits:
                cs = M.sym(h['cons'])
                for i, s in enumerate(cs):
                    if s == f'display_message {qn}':
                        uses += 1; prev = cs[:i]
                        a = max((k for k, x in enumerate(prev) if x.startswith('party_add_members ')), default=-1)
                        b = max((k for k, x in enumerate(prev) if x.startswith('str_store_troop_name 1 ')), default=-1)
                        if a < 0 or b < 0 or any(x.split()[:2] in (['assign', 'reg0'], ['str_store_string', '1']) for x in prev[a + 1:]):
                            bad_use += 1
        check(uses == 61 and bad_use == 0, f'PF-N02: 병사 합류 알림 {uses}곳 가운데 reg0·s1을 채우지 않는 곳 {bad_use}')
        csvp = os.path.join(out, 'languages', 'en', 'quick_strings.csv')
        rows = dict(ln.split('|', 1) for ln in open(csvp, encoding='utf-8-sig').read().split('\n') if '|' in ln)
        check(rows.get(qn) == '{reg0}명의 {s1}이(가) 부대에 합류했습니다.', f'PF-N02: 병사 합류 번역 줄 {rows.get(qn)!r}')
        prow = dict(ln.rstrip('\n').split('|', 1) for ln in open(os.path.join(pf.DEF_SRC, 'languages', 'en', 'quick_strings.csv'), encoding='utf-8-sig') if '|' in ln)
        ko = {k: v for key in selected for k, v in list(cat[key].get('ko', {}).items()) + list(cat[key].get('qstrs', {}).items())}
        other = [n for n in log['translations']['added'] if n.startswith('qstr_') and n not in pf.KO_FIX and n not in ko and rows.get(n) != pf.fix_glyphs(prow[n], n)]
        check(not other, f'PF-N02: 다른 번역 줄이 pandol 번역과 다름 {other[:3]}')
        # PF-N03: 처치 시 체력 회복 알림(pf_blood_inc)은 강인함 레벨만큼 되돌린 체력을 reg10에 담아 띄우고 reg2는 채우지 않는다. 번역 줄이 reg10을 쓴다
        q3 = 'qstr_popg_player_add_skill_24'; bi = M.sym(M.scripts()['pf_blood_inc'][2])
        at = [i for i, s in enumerate(bi) if s.split()[:2] == ['display_message', q3]]
        check(len(at) == 1 and any(s.split()[:2] == ['assign', 'reg10'] for s in bi[:at[0]]) and not any('reg2' in s.split() for s in bi),
              f"PF-N03: pf_blood_inc의 알림 {len(at)}곳, 그 앞의 reg10 대입 {[s for s in bi if s.startswith('assign reg10')]}, reg2를 쓰는 연산 {[s for s in bi if 'reg2' in s.split()]}")
        # 이 문자열을 쓰는 레코드는 pf_blood_inc 하나뿐이다. 다른 곳이 쓰기 시작하면 고친 번역이 그 문맥과 맞지 않으므로 여기서 멈춘다
        tok = (next(k for k, v in pi.KINDS.items() if v == 'qstr') << TAG_SHIFT) | NO['qstr'].index(q3)
        users = sorted(n for n, r in M.scripts().items() if any(tok in a for _, a in r[2]))
        cnt = {f_: open(os.path.join(out, f_), encoding='utf-8', errors='replace').read().split().count(str(tok)) for f_ in sorted(os.listdir(out)) if f_.endswith('.txt')}
        check(users == ['pf_blood_inc'] and {k: v for k, v in cnt.items() if v} == {'scripts.txt': 1}, f'PF-N03: 체력 회복 알림 문자열을 쓰는 스크립트 {users}, 파일별 참조 수 { {k: v for k, v in cnt.items() if v} }')
        check(rows.get(q3) == '강인함으로 체력을 {reg10} 회복했습니다.' and pf_settings.font_ok(rows.get(q3, '')), f'PF-N03: 체력 회복 알림 번역 줄 {rows.get(q3)!r}')
        check(sorted(log['translations'].get('ko_fixed', [])) == sorted(pf.KO_FIX) == [q3, qn], f"PF-N03: 고친 번역 줄 {log['translations'].get('ko_fixed')} (KO_FIX {sorted(pf.KO_FIX)})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    cat = pf.load_catalog(pf.DEF_CATALOG)
    if '--audit5' in sys.argv:     # 수정 지시서 5 시험만
        audit5_tests(cat, pf.read_select(pf.DEF_SELECT, cat))
        print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
        sys.exit(1 if fails else 0)
    if '--design' in sys.argv:     # 디자인 수정 시험만
        design_tests(cat, pf.read_select(pf.DEF_SELECT, cat))
        print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
        sys.exit(1 if fails else 0)
    if '--audit' in sys.argv:      # 최종 검수 시험만
        audit_tests(cat, pf.read_select(pf.DEF_SELECT, cat))
        print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
        sys.exit(1 if fails else 0)
    print('1. 항등')
    out = tempfile.mkdtemp(prefix='pf_test_')
    try:
        log = pf.port(pf.DEF_SRC, DST, out, [], cat)
        same = all(open(os.path.join(DST, f), 'rb').read() == open(os.path.join(out, f), 'rb').read() for f in os.listdir(DST) if f.endswith('.txt'))
        check(log['identity'] and same and sorted(os.listdir(out)) == sorted(f for f in os.listdir(DST) if f.endswith('.txt')), '항등 아님')
        print('  항등', '통과' if same else '실패')
    finally:
        shutil.rmtree(out, ignore_errors=True)
    selected = pf.read_select(pf.DEF_SELECT, cat)

    NP, NB = names(pf.DEF_SRC), names(DST); src_tab, base_tab = tables(pf.DEF_SRC), tables(DST)
    ok, blocked = [], {}
    if QUICK:
        print('2·3. 기능별·전체 이식: 건너뜀(--quick)')
        ok = list(selected)
    for k in ([] if QUICK else cat):
        why = check_port([k], cat, src_tab, NP, base_tab, NB)
        if why is None:
            ok.append(k)
        else:
            blocked[k] = why
    if not QUICK:
        print('3. 이식 가능한 기능 전부를 한 번에')
        why = check_port(ok, cat, src_tab, NP, base_tab, NB)
        check(why is None, f'전체 이식 막힘: {why}')
    print(f'\n막힌 기능 {len(blocked)}개(대상에 없는 레코드):')
    for k, w in blocked.items():
        kinds = sorted({x.split('대상에 없는 ')[1].split()[0] for x in w if '대상에 없는 ' in x} | {'icon' for x in w if 'icon' in x} | {'슬롯' for x in w if '슬롯' in x} | {'PCTF 구간' for x in w if 'PCTF' in x})
        print(f'  {k}: {", ".join(kinds)} — {w[0][:90]}')
    print(f'\n이식 가능 {len(ok)}개: {", ".join(ok)}')
    bad = [k for k in selected if k not in ok]
    check(not bad, f'빌드 선택 목록에 이식 불가 기능: {bad}')
    if selected:
        print('4. 빌드 선택 목록:', ', '.join(selected))
        check(check_port(selected, cat, src_tab, NP, base_tab, NB) is None, '빌드 선택 목록 이식 실패')
        # 배치 고정 목록: 고정된 변수·단순 트리거가 같은 순서로 맨 앞에 와야 한다(세이브 호환)
        lay = pf.load_layout(pf.DEF_LAYOUT); out = tempfile.mkdtemp(prefix='pf_test_')
        try:
            log = pf.port(pf.DEF_SRC, DST, out, selected, cat, layout=lay)
            NO = names(out); base_n = len(NB['var'])
            check(NO['var'][base_n:base_n + len(lay['vars'])] == lay['vars'], '배치 고정 목록과 변수 순서가 다름')
            check(log['layout']['simple'][:len(lay['simple'])] == lay['simple'], '배치 고정 목록과 단순 트리거 순서가 다름')
            lt = lay.get('trp', []); base_t = len(NB['trp'])
            check([n for n in NO['trp'][base_t:] if n in set(lt)] == lt and NO['trp'][base_t:base_t + len(lt)] == lt, '배치 고정 목록과 병종 순서가 다름')
            print(f'5. 배치 고정: 변수 {len(lay["vars"])}개·단순 트리거 {len(lay["simple"])}개·병종 {len(lt)}개 순서 유지')
        finally:
            shutil.rmtree(out, ignore_errors=True)
    t0_tests(cat, src_tab, NP, base_tab, NB)
    audit_tests(cat, selected)
    audit5_tests(cat, selected)
    design_tests(cat, selected)
    print('결과:', '통과' if not fails else f'실패 {len(fails)}건')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
