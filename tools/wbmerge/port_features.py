"""pandol 고유 기능을 이름 기준으로 대상 모듈(Complete) 끝에 이식한다. (F1 이식 기반)

사용: py -I -X utf8 port_features.py <입력 모듈> <출력 폴더> [--src <pandol>] [--select <목록 파일|키,키|none>]
                                     [--catalog <features.json>] [--log <로그 json>]

- 기능 정의는 features.json(키, 이름, 단계, 시작점)이고, 고른 기능은 features_selected.txt(한 줄에 키 하나, # 주석)다.
- 고른 기능이 없으면 입력 txt를 그대로 복사한다(항등).
- 시작점(스크립트·화면·메뉴·변수)에서 참조를 따라가며 대상에 없는 스크립트·화면·메뉴·변수·문자열·
  빠른 문자열·파티클·사운드를 각 목록의 끝에만 추가한다. 기존 레코드는 바꾸지 않는다.
- 같은 이름이 대상에 있으면 대상 것을 쓴다(공용 레코드). 그 목록은 로그의 shared에 남긴다.
- 새 스크립트·변수 이름에는 pf_ 접두어를 붙인다. 화면·메뉴·문자열은 번역 키가 이름이라 그대로 둔다.
- 병종·부대·아이템 등 대상에 없으면 안 되는 ID는 오류로 중단한다. eq·neq 비교의 대상 없는 병종만 '없는 병종'으로 바꾼다.
- 슬롯: 이식 코드가 상수로 쓰는 슬롯 번호가 원본(B)에 없고 대상(C)이 이미 쓰면 비어 있는 가장 낮은 번호로 바꾼다.
  변수로 계산하는 슬롯은 바꾸지 못하므로 로그의 slot_dynamic에 남긴다.
- PCTF 데이터 구역은 데이터 병종 하나에만 있으므로 번호를 예약하지 않는다. 대신 이식 코드의 병종 반복 범위가
  PCTF 병종(trp_pctf_*)까지 닿으면 중단한다.
- 고른 기능이 있으면 pf_settings.py가 설정 화면(기능별 켜기·끄기, 기본 꺼짐)과 모드 옵션 화면의 진입 버튼을 붙인다.
- 기존 코드에 기능을 연결하는 훅은 pf_hooks.py가 features.json의 hooks대로 붙인다(메뉴 옵션·단순 트리거·미션 트리거·연산 끼워 넣기).
- 게임 Modules 아래로는 출력하지 않는다.
"""
import argparse
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wbfmt import read_lines, write_lines, parse_block, block_tokens, uniq, _PROTECT, TAG_SHIFT  # noqa: E402
from sigs import OPCODE_MASK  # noqa: E402
import port_items as pi  # noqa: E402

DEF_SRC = r'E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\pandol'
DEF_BASE = r'E:\SteamLibrary\steamapps\workshop\content\48700\875202420'
DEF_CATALOG = os.path.join(HERE, 'features.json')
ERR_SHOW = 40          # 이식 중단 때 보여 줄 오류 수
DEF_SELECT = os.path.join(HERE, 'features_selected.txt')
DEF_LAYOUT = os.path.join(HERE, 'features_layout.json')
PREFIX = 'pf_'
RENAMED = ('script', 'var')
SLOT_KINDS = ('trp', 'p', 'fac', 'scn', 'pt', 'agent', 'qst', 'itm', 'player', 'team', 'prop')
SLOT_BASES = (500, 520, 540, 560)
SLOT_MAX = 1000          # 재배정 번호 상한(슬롯 배열이 0번부터 저장되므로 낮을수록 좋다)
# 뒤 빌드 단계가 쓰는 구역(이 단계 입력에는 아직 없음): Pendor Tweaks ptw_tick 병종 슬롯 180~189(11단계, 2026-11-28 예약),
# 포인트 빚 906~908(11단계, 2026-12-04 예약. ptw_tweaks.SLOT_DEBT).
# 파티 슬롯 902(16단계, 2026-12-04 예약. oso_const.CKO_GEM_SLOT: 요새 파티에 지부 공사에 쓴 보석 수), 900·901은 OMCS 군대 파티(17단계),
# 903~905(20단계, dpl_data.ORDER_SLOT: 영주 전령 명령·대상 거점·끝 시각)
# 병종 슬롯 909(16단계, 2026-12-04 예약. oso_const.GS_SORT_SLOT: 주둔군 화면에서 마지막으로 누른 정렬 기준)
SLOT_RESERVED = {'trp': set(range(180, 190)) | {906, 907, 908, 909} | set(range(940, 985)), 'p': {900, 901, 902, 903, 904, 905}}      # 940~959: OSO_24 개인 기사단 강화 기록(oso_ckstat.APPLIED), 960~979: 지난번 목표(oso_ckstat.LAST), 980~984: 전장 지휘 저장 편성(19단계, 2026-12-14 예약. rtc_form.SL)


def slot_op(opc):
    """슬롯 연산이면 (대상 종류, 슬롯 인수 위치)를 돌려준다."""
    c = opc & OPCODE_MASK
    for b in SLOT_BASES:
        if b <= c <= b + 10:
            return SLOT_KINDS[c - b], (2 if b == 520 else 1)
    return None


def tokens(path):
    with open(path, 'rb') as f:
        b = f.read()
    if b.startswith(b'\xef\xbb\xbf'):
        b = b[3:]
    return b.decode('latin-1').translate(_PROTECT).split()


def raw_lines(path):
    """BOM·LF 파일(pandol scripts)도 줄로 읽는다."""
    with open(path, 'rb') as f:
        b = f.read()
    if b.startswith(b'\xef\xbb\xbf'):
        b = b[3:]
    return re.split(r'\r?\n', b.decode('latin-1').translate(_PROTECT))


def mesh_names(d):
    return uniq([x.split()[0] for x in read_lines(os.path.join(d, 'meshes.txt')) if x.startswith('mesh_')])


def icon_names(d):
    """map_icons.txt 이름 목록(icon_ 접두): 이름 깃발 메시 크기 소리 x y z 트리거수 + 트리거(간격 + 연산)."""
    t = tokens(os.path.join(d, 'map_icons.txt')); n = int(t[3]); i = 4; out = []
    for _ in range(n):
        out.append('icon_' + t[i]); nt = int(t[i + 8]); i += 9
        for _ in range(nt):
            _, i = parse_block(t, i + 1)
    return out


def presentation_table(d):
    """[(이름, 플래그, 메시 번호, [(간격, 연산)])]"""
    t = tokens(os.path.join(d, 'presentations.txt')); n = int(t[3]); i = 4; rows = []
    for _ in range(n):
        name, flags, mesh, nt = t[i], t[i + 1], int(t[i + 2]), int(t[i + 3]); i += 4; trig = []
        for _ in range(nt):
            iv = t[i]; ops, i = parse_block(t, i + 1); trig.append((iv, ops))
        rows.append((name, flags, mesh, trig))
    if i != len(t):
        raise pi.PortError(f'{d}: presentations.txt 끝 불일치')
    return rows


def menu_table(d):
    """[(이름, 플래그, 문구, 메시 이름, 조건 연산, [(옵션 이름, 조건, 문구, 결과, 문 문구)])]"""
    t = tokens(os.path.join(d, 'menus.txt')); n = int(t[3]); i = 4; rows = []
    for _ in range(n):
        name, flags, text, mesh = t[i:i + 4]; cond, i = parse_block(t, i + 4); no = int(t[i]); i += 1; opts = []
        for _ in range(no):
            oid = t[i]; c, i = parse_block(t, i + 1); otext = t[i]; cs, i = parse_block(t, i + 1); door = t[i]; i += 1
            opts.append((oid, c, otext, cs, door))
        rows.append((name, flags, text, mesh, cond, opts))
    if i != len(t):
        raise pi.PortError(f'{d}: menus.txt 끝 불일치')
    return rows


SLOT_RESERVED['trp'].update(range(927, 940))  # 기사단 화면의 칸과 쪽 이동, 적용
SLOT_RESERVED['trp'].update(range(985, 991))  # 지도 깃발 선택·일반 기 보관, 복귀와 미리보기
SLOT_RESERVED['p'].update({906, 907, 908})  # 기사단기 이전 표시 + 1, 생성 기사단과 왕국


def slot_usage_text(d):
    """모듈 txt 전체에서 상수 슬롯 번호 사용을 모은다(보수적: 연산처럼 보이는 숫자열 전부)."""
    rx = re.compile(r'(?<![\d.-])(\d+) 3 (-?\d+) (-?\d+) (-?\d+)(?=\s|$)'); used = {k: set() for k in SLOT_KINDS}
    for f in ('scripts', 'menus', 'mission_templates', 'simple_triggers', 'triggers', 'presentations', 'conversation', 'item_kinds1'):
        p = os.path.join(d, f + '.txt')
        if not os.path.exists(p):
            continue
        for ln in raw_lines(p):
            for m in rx.finditer(ln):
                s = slot_op(int(m.group(1)))
                if s:
                    v = int(m.group(2 + s[1]))
                    if 0 <= v < 1 << 31:
                        used[s[0]].add(v)
    return used


RANGE_OPS = ('is_between', 'try_for_range', 'try_for_range_backwards')
OR = 0x40000000

# pandol 빠른 문자열 번호 밀림(최종 검수 PF-C01, 2026-12-04 조사).
# pandol의 컴파일 파일(scripts·conversation·triggers 등)이 적은 빠른 문자열 번호는 3555번부터 quick_strings.txt의 줄 번호보다 1 크다.
# 즉 컴파일 번호 c(>= 3555)가 뜻하는 문자열은 파일의 c-1번 줄이고, 3554번은 어디서도 참조되지 않는다. 3553번까지는 번호가 맞다. 근거:
# - 이름이 같은 다른 레코드: itm_eunomia_manifest가 3550(qstr_eunomia_manifest), psys_astraea_blessing 알림이 3553(qstr_Astraea_blessing)을 가리킨다(밀림 없음).
# - 설정 화면의 제목·설명 쌍(3555~3558)이 -1일 때만 짝이 맞는다(qstr_battle_at_noon / _1, qstr_no_center_lord_cant_be_marshal / _1).
# - bookseller_special_popg_3이 3581~3604를 차례로 참조한다: -1이면 정확히 qstr_popg_player_add_skill_1~24다.
# - game_get_item_extra_text에서 아이템 이름과 문자열 이름이 같은 쌍: 3555 이상 185쌍 가운데 그 번호로 맞는 것 0, 번호-1로 맞는 것 106.
# - 마지막 참조 4193은 -1이면 qstr_mjrqzcx(에레다 분신 알림)이고, 파일의 4193번 줄 qstr_over는 끝 표식이다.
# 그래서 pandol 이름표를 '컴파일 번호 순서'로 고쳐 쓴다(3554번 자리에 빈 이름을 끼움). 이름표가 아래 서명과 다르면(다른 모듈, 다른 판) 고치지 않는다.
QSTR_GAP_AT = 3554
QSTR_GAP = 'qstr_#pandol_gap'
QSTR_SIG = {3553: 'qstr_Astraea_blessing', 3554: 'qstr_battle_at_noon', 4192: 'qstr_mjrqzcx', 4193: 'qstr_over'}


def qstr_compiled(names):
    """빠른 문자열 이름표(파일 줄 순서)를 컴파일 파일이 쓰는 번호 순서로 바꾼다. pandol 서명이 맞는 이름표만 바뀐다."""
    if len(names) > max(QSTR_SIG) and QSTR_GAP not in names and all(names[i] == n for i, n in QSTR_SIG.items()):
        return names[:QSTR_GAP_AT] + [QSTR_GAP] + names[QSTR_GAP_AT:]
    return names


# 게임 글꼴(한글 완성형 2,350자 + ASCII)에 없는 글자의 치환표(최종 검수 PF-C02). pandol 번역 줄을 붙일 때 쓴다
GLYPH_FIX = ((' · ', ', '), ('·', ', '), ('—', '-'), ('–', '-'), ('【', '['), ('】', ']'), ('…', '...'), ('“', '"'), ('”', '"'), ('‘', "'"), ('’', "'"))


# pandol 번역 줄 가운데 자리표시자가 원문과 어긋난 것을 이 저장소가 내보낼 때만 고친다(수정 지시서 5 PF-N02). {키: (pandol 번역, 고친 번역)}.
# pandol 원본 csv는 건드리지 않고, pandol 번역이 적어 둔 글과 다르면(pandol이 고쳤으면) 그대로 둔다.
# qstr_popg_soldier_add: 원문은 '{reg0} {s1}'이고 이 알림을 띄우는 대화 결과는 모두 party_add_members(더한 인원을 reg0에 돌려준다) 뒤에
# str_store_troop_name 1(병종 이름을 s1에)을 한 다음 display_message를 한다. 그래서 reg0이 인원, s1이 병종 이름이다.
# qstr_popg_player_add_skill_24(PF-N03): 이 문자열을 쓰는 곳은 blood_inc(처치 시 체력 회복) 하나뿐이고, 그 스크립트는 강인함 레벨만큼 체력을 되돌린 뒤
# 그 양을 reg10에 담아 display_message를 한다. reg2는 채우지 않아 원문·pandol 번역의 {reg2}에는 남아 있던 값이 찍힌다. 그래서 reg10(회복한 체력)으로 적는다.
# 전투 진입 문구의 자리표시자가 원문과 뒤바뀐 번역 줄(2026-12-05 사용자 보고: 아군과 적군 병력 수가 거꾸로 나온다).
# menu_simple_encounter 원문 'You have {reg10} troops fit for battle against their {reg11}': reg10 = 아군, reg11 = 적군.
# menu_join_battle 원문 'You are helping the {s2} against the {s1}': 메뉴 머리가 s1 = g_enemy_party, s2 = g_ally_party 이름을 담는다.
ENCOUNTER_KO = {'game_menus.csv': {
    'menu_simple_encounter': ('{s2} 아군 {reg11}명이 적군 {reg10}명과 맞서 싸웁니다.^', '{s2} 아군 {reg10}명이 적군 {reg11}명과 맞서 싸웁니다.^'),
    'menu_join_battle': ('당신은 {s1}(을)를 도와 {s2}(와)과 맞서 싸우기로 결정했습니다. 아군 총합 {reg10}명의 병사가 참전하여 적군 {reg11}명에 맞서 싸웁니다.^',
                         '당신은 {s2}(을)를 도와 {s1}(와)과 맞서 싸우기로 결정했습니다. 아군 총합 {reg10}명의 병사가 참전하여 적군 {reg11}명에 맞서 싸웁니다.^')}}
KO_FIX = {'qstr_popg_soldier_add': ('{s1}명의 {reg0}이(가) 부대에 합류했습니다.', '{reg0}명의 {s1}이(가) 부대에 합류했습니다.'),
          'qstr_popg_player_add_skill_24': ('당신의 강인함이 {reg2}포인트 상승했습니다.', '강인함으로 체력을 {reg10} 회복했습니다.')}


def fix_glyphs(s, where):
    """번역 글의 글꼴 밖 글자를 치환표로 바꾼다. 치환표에 없는 글자가 남으면 중단한다."""
    import pf_settings
    if pf_settings.font_ok(s):
        return s
    for a, b in GLYPH_FIX:
        s = s.replace(a, b)
    bad = sorted({ch for ch in s if not pf_settings.font_ok(ch)})
    if bad:
        raise pi.PortError(f'{where}: 번역에 글꼴에 없는 글자 {bad} (port_features.GLYPH_FIX에 치환을 더하거나 features.json의 ko로 고칠 것)')
    return s


class FeaturePorter(pi.Porter):
    def __init__(self, src, dst, slot_map=None, layout_vars=(), subst=None, menu_over=None, meshes=(), holders=None, troops=(), dialogs=None, pts=(), qstrs=None, range_lists=()):
        super().__init__(src, dst, [])
        # 최종 검수 PF-C01: pandol 빠른 문자열 이름표를 컴파일 번호 순서로(QSTR_SIG 주석). 원문 줄 목록(_src_raw)도 같은 자리에 빈 줄을 끼운다
        q0 = self.SN['qstr']; self.SN['qstr'] = qstr_compiled(q0); self.qstr_shift = self.SN['qstr'] is not q0
        # 최종 검수 PF-C04·C07: 범위 비교를 이름 목록 비교로 바꿀 레코드(remap의 where 문자열)
        self.range_lists = set(range_lists); self.range_listed = []; self.range_grow = {}
        # T0(2026-11-28): 기능별 ID 대체표 {종류: {pandol 이름: 대상 이름}}, 메뉴 덮어쓰기, 대상 리소스에 있는 메시 추가 허용 목록
        self.subst = subst or {}; self.menu_over = menu_over or {}; self.mesh_allow = set(meshes)
        self.holders = holders or {}       # T4: 보관 병종 {pandol 이름: 한국어 이름}. 병종 목록 맨 끝(PCTF 쌍둥이 뒤)에 붙인다
        self.troops_full = set(troops)    # NPC 시범(2026-11-28): 장비·세력까지 옮기는 병종(이름은 pandol 그대로, 번역은 troops.csv)
        self.pts_full = list(pts)          # 2026-11-28: 옮기는 부대 틀(병종·세력·지도 아이콘은 이름으로 다시 잇는다)
        # 새 빠른 문자열 {이름: 한국어}: pandol이 Complete와 같은 이름의 문자열을 번역만 바꿔 쓴 경우 등. 출발 모듈 이름표 끝에 붙여 기호 연산에서 쓴다
        for qn in (qstrs or {}):
            if not qn.startswith('qstr_pf_') or qn in self.SN['qstr'] or qn in self.DN['qstr']:
                raise pi.PortError(f'새 빠른 문자열 이름은 qstr_pf_로 시작하고 두 모듈에 없어야 함: {qn}')
            self.SN['qstr'].append(qn); self._src_raw('qstr').append(f'{qn} {{!}}{qn[5:]}')
        self.dlg_specs = [d for d in (dialogs if isinstance(dialogs, list) else [dialogs] if dialogs else []) if d]; self.dlg_lines = []; self.dlg_states_new = []; self.dlg_skipped = []; self.added['dlg'] = []; self.troop_dropped = []
        self.subst_used = set(); self.range_null = []; self._src_mod = None
        for k, m in self.subst.items():
            bad = [b for b in m.values() if b not in self.dst_ix.get(k, {})]
            if bad:
                raise pi.PortError(f'대체 대상이 대상 모듈에 없음 {k}: {bad}')
        for k, f in (('mesh', mesh_names), ('icon', icon_names)):
            self.SN[k], self.DN[k] = f(src), f(dst); self.dst_ix[k] = {n: i for i, n in enumerate(self.DN[k])}
        self.kinds = dict(pi.KINDS); self.kinds[20] = 'mesh'
        for k in ('prsnt', 'menu', 'mesh', 'trp', 'pt'):
            self.added[k] = []
        self.slot_map = slot_map or {}
        self.slot_used = {k: set() for k in SLOT_KINDS}; self.slot_dynamic = set(); self.shared = set()
        self.keep_names = set()      # 엔진 콜백처럼 이름을 바꾸면 안 되는 스크립트
        self.pctf_first = next((i for i, n in enumerate(self.DN['trp']) if n.startswith('trp_pctf_')), None)
        clash = [PREFIX + n for k in RENAMED for n in self.SN[k] if PREFIX + n in self.dst_ix[k]]
        if clash:
            raise pi.PortError(f'이미 pf_ 이름이 있는 입력이다(이식 적용본?): {clash[:5]}')
        # 변수는 세이브에 번호로 저장되므로 배치 고정 목록(features_layout.json) 순서대로 먼저 자리를 잡는다
        for v in layout_vars:
            base = v[len(PREFIX):]
            if base not in self.dst_ix['var']:
                self._append_name('var', base)

    # 대상 이름
    def out_name(self, kind, n):
        n = n.split('#')[0]
        if kind == 'script' and n in self.keep_names:
            return n
        if kind in RENAMED:
            return PREFIX + n
        return n

    def src_module(self):
        if self._src_mod is None:
            import pf_hooks
            self._src_mod = pf_hooks.Module(self.src, self.SN)
        return self._src_mod

    def _src_raw(self, kind):
        fresh = kind not in self.raw
        r = super()._src_raw(kind)
        if kind == 'qstr' and fresh and self.qstr_shift:
            r.insert(QSTR_GAP_AT, QSTR_GAP + ' -')      # 이름표와 같은 자리(쓰이지 않는 번호)
        return r

    def resolve(self, kind, i, where):
        names = self.SN.get(kind)
        if kind == 'qstr' and names is not None and 0 <= i < len(names) and names[i] == QSTR_GAP:
            self.errors.append(f'{where}: pandol 빠른 문자열 {i}번은 어떤 문자열도 가리키지 않는 번호(번호 밀림 보정 확인)'); return i
        ported = kind == 'trp' and names is not None and 0 <= i < len(names) and (names[i] in self.holders or names[i] in self.troops_full)
        if names is not None and 0 <= i < len(names) and names[i] in self.subst.get(kind, {}) and not ported:   # 직접 이식하는 병종은 대체하지 않는다
            n = names[i]; self.subst_used.add((kind, n))
            return self.dst_ix[kind][self.subst[kind][n]]
        if kind == 'trp' and names is not None and 0 <= i < len(names) and names[i] not in self.dst_ix['trp'] and (names[i] in self.holders or names[i] in self.troops_full):
            return self._append_name('trp', names[i])
        if kind == 'pt' and names is not None and 0 <= i < len(names) and names[i] not in self.dst_ix['pt'] and names[i] in self.pts_full:
            return self._append_pt(names[i])
        if kind == 'mesh' and names is not None and 0 <= i < len(names) and names[i] not in self.dst_ix['mesh'] and names[i] in self.mesh_allow:
            return self._append_name('mesh', names[i])
        if names is not None and 0 <= i < len(names) and names[i] in self.dst_ix.get(kind, {}) and names[i] not in self.added.get(kind, ()):
            self.shared.add((kind, names[i]))
        if kind in ('prsnt', 'menu') and names is not None and 0 <= i < len(names) and names[i] not in self.dst_ix[kind]:
            n = names[i]; j = self._append_name(kind, n)
            if kind == 'prsnt':
                name, flags, mesh, trig = self._table('prsnt')[n]
                m = self.resolve('mesh', mesh, f'prsnt {n}') if mesh >= 0 else mesh
                self.lines.setdefault('prsnt', []).append((j, name, flags, m, [(iv, self.remap(o, f'prsnt {n}')) for iv, o in trig]))
            else:
                name, flags, text, mesh, cond, opts = self._table('menu')[n]
                opts = self._override_menu(n, opts)
                ro = [(oid, self.remap(c, f'menu {n}.{oid}'), ot, self.remap(cs, f'menu {n}.{oid}'), door) for oid, c, ot, cs, door in opts]
                self.lines.setdefault('menu', []).append((j, name, flags, text, mesh, self.remap(cond, f'menu {n}'), ro))
            return j
        return super().resolve(kind, i, where)

    def _append_pt(self, n):
        """부대 틀 한 줄: id 이름 깃발(하위 8비트 지도 아이콘) 메뉴 세력 성향 + 부대 6칸(병종 최소 최대 깃발).
        번호를 먼저 잡은 뒤 병종·세력·아이콘을 이름으로 바꾼다(병종은 그 자리에서 이식될 수 있다)."""
        j = self._append_name('pt', n)
        t = next(x for x in raw_lines(os.path.join(self.src, 'party_templates.txt')) if x.split()[:1] == [n]).split()
        w = f'pt {n}'
        flags = int(t[2]); icon = flags & 0xFF
        if icon:
            inm = self.SN['icon'][icon]
            inm = self.subst.get('icon', {}).get(inm, inm)
            if inm not in self.dst_ix['icon']:
                self.errors.append(f'{w}: 대상에 없는 icon {inm}')
            else:
                flags = (flags & ~0xFF) | self.dst_ix['icon'][inm]
        fac = self.SN['fac'][int(t[4])]; fac = self.subst.get('fac', {}).get(fac, fac)
        if fac not in self.dst_ix['fac']:
            self.errors.append(f'{w}: 대상에 없는 fac {fac}')
        st = t[6:]
        for k in range(0, len(st) - 3, 4):
            if st[k] != '-1':
                st[k] = str(self.resolve('trp', int(st[k]), w))
        self.lines.setdefault('pt', []).append((j, [t[0], t[1], str(flags), t[3], str(self.dst_ix['fac'].get(fac, 0)), t[5]] + st))
        return j

    def _override_menu(self, n, opts):
        """features.json의 menus[n]: options(남길 선택지와 순서), cons(선택지 결과를 pandol 이름 기호로 다시 씀).
        변환 전에 바꾸므로 빠진 결과가 가리키던 메뉴·병종은 끌려오지 않는다."""
        ov = self.menu_over.get(n)
        if not ov:
            return opts
        import pf_hooks
        by = {o[0]: o for o in opts}
        order = ov.get('options', [o[0] for o in opts])
        miss = [x for x in order + list(ov.get('cons', {})) if x not in by]
        if miss:
            raise pi.PortError(f'menu {n}: 덮어쓸 선택지가 원본에 없음 {miss}')
        out = []
        for oid in order:
            _, c, ot, cs, door = by[oid]
            if oid in ov.get('cons', {}):
                cs = pf_hooks.assemble(ov['cons'][oid], self.src_module(), f'menu {n}.{oid} 덮어쓰기')
            out.append((oid, c, ot, cs, door))
        return out

    def _write_holders(self, out):
        """보관 병종: pandol 레코드를 옮기되 이름은 한국어(txt에 직접, csv 번역 없음: 실행 중 이름 바꾸기가 보이게),
        세력은 이름으로 다시 잇는다. 장비·승급 대상이 있는 병종은 보관 병종이 아니므로 거부한다."""
        L = raw_lines(os.path.join(self.src, 'troops.txt'))
        at = {ln.split()[0]: k for k, ln in enumerate(L) if ln.startswith('trp_')}
        new = []
        for n in self.added['trp']:
            k = at[n]; head = L[k].split(); rec = [L[k + j] for j in range(1, 6)]
            if head[5] != '0':
                # 장면 칸(장면 번호 + 입장 지점)은 번호로 적혀 있고 두 모듈의 장면 목록이 다르다. 이름 변환이 없으므로 값이 있으면 멈춘다(PF-C11)
                raise pi.PortError(f'병종 {n}의 장면 칸이 0이 아님({head[5]}): 장면 번호는 옮기지 못함')
            inv = rec[0].split()
            fac = self.SN['fac'][int(head[7])]
            fac = self.subst.get('fac', {}).get(fac, fac)      # 대상에 없는 pandol 세력은 대체표로
            if fac not in self.dst_ix['fac']:
                raise pi.PortError(f'병종 {n}의 세력 {fac}가 대상에 없음')
            head[7] = str(self.dst_ix['fac'][fac])
            if n in self.holders:
                if any(x != '-1' for x in inv[0::2]) or head[8:10] != ['0', '0']:
                    raise pi.PortError(f'보관 병종이 아님(장비·승급 있음): {n}')
                ko = self.holders[n].replace(' ', '_').encode('utf-8').decode('latin-1').translate(pi._PROTECT)
                head[1:3] = [ko, ko]
            else:
                # 전체 이식: 장비는 이름으로(이관 아이템), 승급 대상도 이름으로 다시 잇는다
                for j in range(0, len(inv) - 1, 2):
                    v = int(inv[j])
                    if v >= 0:
                        nm = self.SN['itm'][v]
                        nm = self.subst.get('itm', {}).get(nm, nm)
                        if nm not in self.dst_ix['itm']:
                            # 대상에 없는 소지품(모델 없는 pandol 아이템 등)은 빼고 기록한다
                            self.troop_dropped.append(f'{n}:{nm}'); inv[j], inv[j + 1] = '-1', '0'; continue
                        inv[j] = str(self.dst_ix['itm'][nm])
                lead = rec[0][:len(rec[0]) - len(rec[0].lstrip())]
                rec[0] = lead + ' '.join(inv) + (' ' if rec[0].endswith(' ') else '')
                for j in (8, 9):
                    v = int(head[j])
                    if v:
                        nm = self.SN['trp'][v]
                        if nm not in self.dst_ix['trp']:
                            raise pi.PortError(f'병종 {n}의 승급 대상 {nm}가 대상에 없음')
                        head[j] = str(self.dst_ix['trp'][nm])
            new += [''] + [' '.join(head)] + rec
        T = read_lines(os.path.join(out if os.path.exists(os.path.join(out, 'troops.txt')) else self.dst, 'troops.txt'))
        body, tail = pi.split_tail(T)
        body[1] = body[1].replace(body[1].strip(), str(len(self.DN['trp'])))
        write_lines(os.path.join(out, 'troops.txt'), body + new + [''] * tail)

    # ---------------------------------------------------------- 대화(NPC 시범, 2026-11-28)
    def port_dialogs(self):
        """dialogs 사양({troops, vars, exclude, only})의 대화 줄을 고른다: 그 병종·변수를 쓰는 줄에서 시작해
        pandol 번호 상태(dialog_states 목록 밖 숫자)로 앞뒤로 이어진 줄을 모두. 대상에 같은 id가 있는 줄(pandol이 고친 공용 줄)은 건너뛴다.
        사양은 기능마다 따로 고른 뒤 합친다(한 기능의 only·exclude가 다른 기능의 줄을 빼지 않게)."""
        if not self.dlg_specs:
            return
        mod = self.src_module()
        L = raw_lines(os.path.join(self.src, 'conversation.txt')); rows = []
        for k in range(2, len(L)):
            t = L[k].split()
            if len(t) < 4 or not t[0].startswith('dlga_'):
                continue
            c, i = parse_block(t, 3); cs, j = parse_block(t, i + 2)
            rows.append(dict(toks=t, cond=c, text_at=i, cons=cs, rest_at=j))
        rd = lambda d: [x.split()[0] for x in raw_lines(os.path.join(d, 'dialog_states.txt')) if x.strip()]
        SS, DS = rd(self.src), rd(self.dst)
        dst_ids = {x.split()[0] for x in raw_lines(os.path.join(self.dst, 'conversation.txt')) if x.startswith('dlga_')}
        st = lambda r: int(r['toks'][2]); en = lambda r: int(r['toks'][r['text_at'] + 1])
        words = lambda r: {w for s in mod.sym(r['cond']) + mod.sym(r['cons']) for w in s.split()}
        chosen = set()
        for spec in self.dlg_specs:
            want = set(spec.get('troops', [])) | set(spec.get('vars', [])); excl = set(spec.get('exclude', []))
            sel = {k for k, r in enumerate(rows) if words(r) & want and r['toks'][0] not in excl}
            while True:
                ends = {en(rows[k]) for k in sel if en(rows[k]) >= len(SS)}
                starts = {st(rows[k]) for k in sel if st(rows[k]) >= len(SS)}
                more = {k for k, r in enumerate(rows) if k not in sel and r['toks'][0] not in excl and (st(r) in ends or en(r) in starts)}
                if not more:
                    break
                sel |= more
            only = set(spec.get('only', []))      # 지정하면 고른 줄 중 이 id만 남긴다
            chosen |= {k for k in sel if not only or rows[k]['toks'][0] in only}

        def state(v, where):
            # pandol은 목록 밖 숫자 상태를 쓴다. 대상에서는 dialog_states 끝에 pf_dlg_<번호>로 등록해 정식 번호로 바꾼다
            nm = SS[v] if v < len(SS) else f'pf_dlg_{v}'
            if nm in DS:
                return DS.index(nm)
            if nm not in self.dlg_states_new:
                self.dlg_states_new.append(nm)
            return len(DS) + self.dlg_states_new.index(nm)
        for k in sorted(chosen):
            r = rows[k]; t = r['toks']; did = t[0]
            if did in dst_ids:
                self.dlg_skipped.append(did); continue
            w = f'dlg {did}'
            partner = int(t[1])
            if partner & 0xfff != 0xfff:
                nm = self.SN['trp'][partner & 0xfff]
                if nm not in self.dst_ix['trp']:
                    self.errors.append(f'{w}: 대화 상대 {nm}가 대상에 없음')
                else:
                    partner = (partner & ~0xfff) | self.dst_ix['trp'][nm]
            line = ' '.join([did, str(partner), str(state(st(r), w))] + block_tokens(self.remap(r['cond'], w)) +
                            [t[r['text_at']], str(state(en(r), w))] + block_tokens(self.remap(r['cons'], w)) + t[r['rest_at']:]) + ' '
            self.dlg_lines.append(line); self.added['dlg'].append(did)

    def _write_dialogs(self, out):
        if self.dlg_lines:
            Cv = read_lines(os.path.join(self.dst, 'conversation.txt')); body, tail = pi.split_tail(Cv)
            body[1] = body[1].replace(body[1].strip(), str(int(body[1]) + len(self.dlg_lines)))
            write_lines(os.path.join(out, 'conversation.txt'), body + self.dlg_lines + [''] * tail)
        if self.dlg_states_new:
            S = read_lines(os.path.join(self.dst, 'dialog_states.txt')); body, tail = pi.split_tail(S)
            write_lines(os.path.join(out, 'dialog_states.txt'), body + self.dlg_states_new + [''] * tail)

    def _table(self, kind):
        if kind not in self.raw:
            rows = presentation_table(self.src) if kind == 'prsnt' else menu_table(self.src)
            self.raw[kind] = {n: r for n, r in zip(self.SN[kind], rows)}
        return self.raw[kind]

    def _ranges_to_lists(self, ops, where):
        """range_lists에 든 레코드의 is_between 가운데 양끝 사이 이름 집합이 두 모듈에서 다른 것(아이템·병종)을
        pandol에서 그 범위에 들던 이름의 eq 목록으로 바꾼다. 대상에 없는(이식하지도 않는) 이름은 뺀다. (최종 검수 PF-C04·C07)
        or 사슬 안이면 모두 or:eq, 사슬의 끝이나 단독 조건이면 마지막만 eq.
        부정(!) 범위는 원소마다 neq를 나란히 놓는다(모두 참이면 범위 밖. 수정 지시서 5 PF-C07·PF-N01). or 사슬 안의 부정 범위는 다루지 않는다."""
        if where not in self.range_lists:
            return ops
        out = []; grow = self.range_grow[where] = []      # 원래 연산마다 바뀐 뒤의 연산 수(원본 위치로 찾는 훅이 자리를 옮겨 계산한다)
        for opc, args in ops:
            grow.append(len(out))
            a, b = (args[1], args[2]) if pi.op_name(opc) == 'is_between' and len(args) >= 3 else (0, 0)
            ta, tb = (a >> TAG_SHIFT if a > 0 else 0), (b >> TAG_SHIFT if b > 0 else 0)
            k = self.kinds.get(ta)
            if ta != tb or k not in ('itm', 'trp'):
                out.append([opc, args]); continue
            S, D, ix = self.SN[k], self.DN[k], self.dst_ix[k]; x, y = a & pi.IDX_MASK, b & pi.IDX_MASK
            if x < len(S) and y < len(S) and S[x] in ix and S[y] in ix and set(S[x:y]) == set(D[ix[S[x]]:ix[S[y]]]):
                out.append([opc, args]); continue          # 두 모듈에서 같은 범위
            if opc & pi.NEG and k == 'trp' and all(self._gone_troop(v) for v in args[1:3]):
                out.append([opc, args]); continue          # 양끝이 모두 대상에 없는 부정 병종 범위는 전과 같이 범위 무력화(_remap_ids, range_null)에 맡긴다
            if opc & pi.NEG and opc & OR:
                self.errors.append(f'{where}: or 사슬 안의 부정 범위 비교는 목록으로 바꾸지 않음({S[x]}~)'); out.append([opc, args]); continue
            will = (lambda n: n in self.troops_full or n in self.holders) if k == 'trp' else (lambda n: False)
            keep = [i for i in range(x, min(y, len(S))) if S[i] in ix or S[i] in self.subst.get(k, {}) or will(S[i])]
            self.range_listed.append(dict(where=where, kind=k, first=S[x], end=S[y] if y < len(S) else 'end', src=y - x, listed=len(keep),
                                          dropped=[S[i] for i in range(x, min(y, len(S))) if i not in keep], **({'neg': True} if opc & pi.NEG else {})))
            if opc & pi.NEG:
                # 부정 범위: 남는 이름마다 neq 하나씩(모두 참이어야 통과). 남는 이름이 없으면 조건이 늘 참이라 연산을 두지 않는다
                out += [[pi.OPC['eq'] | pi.NEG, [args[0], (ta << TAG_SHIFT) | i]] for i in keep]; continue
            if not keep:
                out.append([(opc & ~OPCODE_MASK) | pi.OPC['eq'], [0, 1]]); continue      # 남는 이름이 없으면 '항상 거짓'
            for i in keep:
                last = i == keep[-1]
                out.append([pi.OPC['eq'] | (OR if (opc & OR or not last) else 0), [args[0], (ta << TAG_SHIFT) | i]])
        grow.append(len(out))
        return out

    def out_pos(self, where, i):
        """원본 레코드의 연산 위치 i가 범위 -> 목록 바꾸기 뒤에 놓이는 위치(바꾸지 않은 레코드는 그대로)."""
        g = self.range_grow.get(where)
        return g[i] if g else i

    def remap(self, ops, where):
        out = []
        ops = self._ranges_to_lists(ops, where)
        for (opc0, args), (opc, new) in zip(ops, self._remap_ids(ops, where)):
            if opc != opc0:          # 범위 무력화로 연산이 바뀐 경우(원래 인수는 대상에 없는 병종)
                out.append([opc, new]); continue
            self._check_pctf_range(opc, args, new, where)
            s = slot_op(opc)
            if s and len(args) > s[1]:
                a = args[s[1]]; tag = a >> TAG_SHIFT if a > 0 else 0
                if tag == 0 and a >= 0:
                    self.slot_used[s[0]].add(a); new = list(new); new[s[1]] = self.slot_map.get((s[0], a), a)
                else:
                    self.slot_dynamic.add((s[0], where))
            out.append([opc, new])
        return out

    def _check_pctf_range(self, opc, src_args, args, where):
        """병종 번호 구간을 쓰는 연산의 끝이 PCTF 병종을 넘으면 오류. 대상에 없는 병종은 따로 오류가 나므로 건너뛴다."""
        if self.pctf_first is None or pi.op_name(opc) not in ('try_for_range', 'try_for_range_backwards', 'is_between', 'store_random_in_range') or len(args) < 3:
            return
        if all(x > 0 and x >> TAG_SHIFT == 5 for x in args[1:3]) and (args[1] & pi.IDX_MASK) >= (args[2] & pi.IDX_MASK):
            return          # 끝이 시작 이하인 빈 구간(이식으로 시작 병종이 목록 끝에 붙은 경우)은 어떤 병종도 포함하지 않는다
        if all(x > 0 and x >> TAG_SHIFT == 5 for x in list(src_args[1:3]) + list(args[1:3])):
            a, b = src_args[1] & pi.IDX_MASK, src_args[2] & pi.IDX_MASK; c, d = args[1] & pi.IDX_MASK, args[2] & pi.IDX_MASK
            if b <= len(self.SN['trp']) and d <= len(self.DN['trp']) and self.SN['trp'][a:b] == self.DN['trp'][c:d]:
                return      # 이식한 병종 묶음 안의 구간: 이름 순서가 출발 모듈과 같으면 PCTF 병종을 건드리지 않는다
        for s, a in zip(src_args[1:3], args[1:3]):
            if not (s > 0 and s >> TAG_SHIFT == 5):
                continue
            i = s & pi.IDX_MASK
            if i < len(self.SN['trp']) and self.SN['trp'][i] not in self.dst_ix['trp']:
                continue
            if (a & pi.IDX_MASK) > self.pctf_first:
                self.errors.append(f'{where}: 병종 구간이 PCTF 병종까지 닿음')

    def _gone_troop(self, a):
        return self._missing_troop(a) and self.SN['trp'][a & pi.IDX_MASK] not in self.subst.get('trp', {})

    def _remap_ids(self, ops, where):
        """port_items.Porter.remap과 같되 메시(20) 태그를 처리한다."""
        # 대상에 없는 부대 템플릿과의 eq·neq 비교는 병종과 같이 '어떤 것과도 같지 않은 값'으로 바꾼다
        fixed = []
        for opc, args in ops:
            nm = pi.op_name(opc)
            if nm in RANGE_OPS and len(args) >= 3 and all(self._gone_troop(a) for a in args[1:3]):
                # 양끝이 모두 대상에 없는 병종 범위(pandol 전용 동료·하인 등): 범위에 든 병종이 대상에 없으므로
                # 비교는 '항상 거짓', 반복은 빈 반복으로 바꾼다(T0, 2026-11-28)
                self.range_null.append((where, nm, self.SN['trp'][args[1] & pi.IDX_MASK], self.SN['trp'][args[2] & pi.IDX_MASK]))
                if nm == 'is_between':
                    opc, args = (opc & ~OPCODE_MASK) | pi.OPC['eq'], [0, 1]
                else:
                    args = [args[0], 0, 0]
                fixed.append([opc, args]); continue
            if pi.op_name(opc) in ('eq', 'neq'):
                na = []
                for a in args:
                    if a > 0 and a >> TAG_SHIFT == 8 and (a & pi.IDX_MASK) < len(self.SN['pt']) and self.SN['pt'][a & pi.IDX_MASK] not in self.dst_ix['pt']:
                        self.gated.setdefault(where, set()).add(self.SN['pt'][a & pi.IDX_MASK]); a = pi.NO_TROOP
                    na.append(a)
                args = na
            fixed.append([opc, args])
        ops = fixed
        saved = pi.KINDS
        pi.KINDS = self.kinds
        try:
            return pi.Porter.remap(self, ops, where)
        finally:
            pi.KINDS = saved

    # 시작점
    def seed(self, spec):
        kind, n = spec.split(':', 1)
        if n not in self.SN.get(kind, ()):
            self.errors.append(f'시작점 없음: {spec}'); return
        i = self.SN[kind].index(n)
        if kind == 'var' and n not in self.dst_ix['var']:
            self._append_name('var', n)
        elif kind in ('script', 'prsnt', 'menu'):
            self.resolve(kind, i, f'seed {spec}')

    # 쓰기
    def write(self, out):
        if self.errors:
            raise pi.PortError('\n'.join(sorted(set(self.errors))[:ERR_SHOW]))
        self._write_named(out, 'str'); self._write_named(out, 'qstr')
        self._write_psys(out); self._write_sounds(out)
        if self.added.get('trp'):
            self._write_holders(out)
        if self.added.get('pt'):
            L = read_lines(os.path.join(self.dst, 'party_templates.txt')); body, tail = pi.split_tail(L)
            body[1] = body[1].replace(body[1].strip(), str(len(self.DN['pt'])))
            body += [' '.join(t) + ' ' for _, t in sorted(self.lines['pt'])]
            write_lines(os.path.join(out, 'party_templates.txt'), body + [''] * tail)
        self._write_dialogs(out)
        if self.added.get('mesh'):
            # 리소스가 대상(본체 CommonRes 등)에 이미 있는 메시만 허용 목록으로 받으므로 pandol 줄을 그대로 끝에 붙인다
            src_lines = {x.split()[0]: x for x in read_lines(os.path.join(self.src, 'meshes.txt')) if x.startswith('mesh_')}
            L = read_lines(os.path.join(self.dst, 'meshes.txt')); body, tail = pi.split_tail(L)
            body[0] = body[0].replace(body[0].strip(), str(len(self.DN['mesh'])))
            body += [src_lines[n] for n in self.added['mesh']]
            write_lines(os.path.join(out, 'meshes.txt'), body + [''] * tail)
        if self.added['var']:
            L = read_lines(os.path.join(self.dst, 'variables.txt')); body, tail = pi.split_tail(L)
            write_lines(os.path.join(out, 'variables.txt'), body + [self.out_name('var', n) for n in self.added['var']] + [''] * tail)
        new = sorted(self.lines.get('script', []), key=lambda x: x[0])
        if new:
            L = read_lines(os.path.join(self.dst, 'scripts.txt')); body, tail = pi.split_tail(L)
            body[1] = body[1].replace(body[1].strip(), str(len(self.DN['script'])))
            for j, head, ops in new:
                name, flag = head.split()
                body += [f'{self.out_name("script", self.DN["script"][j])} {flag}', ' ' + ' '.join(block_tokens(ops)) + ' ']
            write_lines(os.path.join(out, 'scripts.txt'), body + [''] * tail)
        new = sorted(self.lines.get('prsnt', []), key=lambda x: x[0])
        if new:
            L = read_lines(os.path.join(self.dst, 'presentations.txt')); body, tail = pi.split_tail(L)
            body[1] = body[1].replace(body[1].strip(), str(len(self.DN['prsnt'])))
            for _, name, flags, mesh, trig in new:
                body.append(f'{name} {flags} {mesh} {len(trig)}')
                body += [f'{iv}  ' + ' '.join(block_tokens(o)) + ' ' for iv, o in trig]
                body.append('')
            body, _ = pi.split_tail(body)
            write_lines(os.path.join(out, 'presentations.txt'), body + [''] * max(tail, 1))
        new = sorted(self.lines.get('menu', []), key=lambda x: x[0])
        if new:
            L = read_lines(os.path.join(self.dst, 'menus.txt')); body, tail = pi.split_tail(L)
            body[1] = body[1].replace(body[1].strip(), str(len(self.DN['menu'])))
            for _, name, flags, text, mesh, cond, opts in new:
                body.append(f'{name} {flags} {text} {mesh} {" ".join(block_tokens(cond))} {len(opts)}')
                body.append(' ' + ' '.join(f'{oid} {" ".join(block_tokens(c))} {ot} {" ".join(block_tokens(cs))} {door} ' for oid, c, ot, cs, door in opts))
            write_lines(os.path.join(out, 'menus.txt'), body + [''] * max(tail, 1))

    def report(self):
        return dict(added={k: [self.out_name(k, n) for n in v] for k, v in self.added.items() if v},
                    shared=sorted(f'{k}:{n}' for k, n in self.shared if k in ('script', 'prsnt', 'menu', 'var')),
                    npc_gated={k: sorted(v) for k, v in self.gated.items()}, range_warnings=[list(map(str, x)) for x in self.range_warn],
                    slot_used={k: sorted(v) for k, v in self.slot_used.items() if v},
                    slot_map={f'{k}:{a}': b for (k, a), b in sorted(self.slot_map.items())},
                    slot_dynamic=sorted(f'{k} @ {w}' for k, w in self.slot_dynamic),
                    subst_used=sorted(f'{k}:{n}->{self.subst[k][n]}' for k, n in self.subst_used),
                    dialogs=dict(added=len(self.dlg_lines), skipped=sorted(set(self.dlg_skipped)), new_states=self.dlg_states_new),
                    troop_items_dropped=self.troop_dropped,
                    range_null=[list(x) for x in self.range_null], range_listed=self.range_listed, qstr_shift=self.qstr_shift)


def plan_slots(used, base_used, dst_used):
    """이식 코드의 상수 슬롯 중 충돌하는 번호를 비어 있는 낮은 번호로 바꾸는 표."""
    m = {}
    for k in SLOT_KINDS:
        taken = set(dst_used[k]) | set(used[k]) | SLOT_RESERVED.get(k, set())
        for a in sorted(used[k]):
            if a in base_used[k]:
                continue                     # 원본 PoP 슬롯: 같은 뜻으로 공유
            if a not in dst_used[k]:
                continue                     # 대상이 쓰지 않는 번호
            b = next((x for x in range(SLOT_MAX) if x not in taken), None)
            if b is None:
                raise pi.PortError(f'{k} 슬롯 재배정 번호 없음')
            m[(k, a)] = b; taken.add(b)
    return m


def add_holders(p, order=(), pt_order=()):
    """보관 병종은 번호 계산(store_add 시작 + 등급)으로 쓰여 참조가 안 보이는 것도 있으므로 모두 붙인다.
    병종 번호는 세이브에 저장되므로 배치 고정 목록(order, features_layout.json 'trp') 순서를 먼저, 목록에 없는 새 병종은 그 뒤에 출발 모듈 순서로."""
    want = set(p.holders) | p.troops_full
    for n in [x for x in order if x in want] + sorted(want - set(order), key=p.SN['trp'].index):
        p.resolve('trp', p.SN['trp'].index(n), f'holder {n}')
    for n in [x for x in pt_order if x in p.pts_full] + [x for x in p.pts_full if x not in pt_order]:
        if n not in p.SN['pt']:
            raise pi.PortError(f'부대 틀 {n}가 출발 모듈에 없음')
        p.resolve('pt', p.SN['pt'].index(n), f'pt {n}')


def feature_options(keys, catalog):
    """고른 기능의 subst(종류별 이름 대체), menus(메뉴 덮어쓰기), meshes(추가 허용 메시)를 합친다. 서로 다르게 정하면 오류."""
    subst, menus, meshes, holders, troops, dialogs, pts, qstrs, rlists = {}, {}, [], {}, [], [], [], {}, []
    for k in keys:
        f = catalog[k]
        for kind, m in f.get('subst', {}).items():
            for a, b in m.items():
                if subst.setdefault(kind, {}).setdefault(a, b) != b:
                    raise pi.PortError(f'{k}: 대체표 충돌 {a}')
        for n, ov in f.get('menus', {}).items():
            if n in menus and menus[n] != ov:
                raise pi.PortError(f'{k}: 메뉴 덮어쓰기 충돌 {n}')
            menus[n] = ov
        meshes += f.get('meshes', [])
        holders.update(f.get('holders', {}))
        troops += f.get('troops', []); pts += [x for x in f.get('party_templates', []) if x not in pts]; qstrs.update(f.get('qstrs', {}))
        rlists += [x for x in f.get('range_lists', []) if x not in rlists]      # 범위 비교를 이름 목록으로 바꿀 레코드(PF-C04·C07)
        if f.get('dialogs'):
            dialogs.extend(f['dialogs'] if isinstance(f['dialogs'], list) else [f['dialogs']])    # 사양 목록(port_dialogs가 따로 고른 뒤 합친다)
    return dict(subst=subst, menu_over=menus, meshes=meshes, holders=holders, troops=troops, dialogs=dialogs, pts=pts, qstrs=qstrs, range_lists=rlists)


def load_catalog(p):
    with open(p, encoding='utf-8') as f:
        cat = json.load(f)
    return {x['key']: x for x in cat['features']}


def read_select(spec, catalog):
    if spec == 'none':
        keys = []
    elif os.path.exists(spec):
        with open(spec, encoding='utf-8-sig') as f:
            keys = [ln.split('#', 1)[0].strip() for ln in f]
    else:
        keys = spec.split(',')
    keys = [k for k in keys if k]
    bad = [k for k in keys if k not in catalog]
    if bad:
        raise SystemExit(f'목록에 없는 기능 키: {bad}')
    return keys


def load_layout(p):
    if p and os.path.exists(p):
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    return dict(vars=[], simple=[], trp=[], pt=[], trigger=[])


def port(src, dst, out, keys, catalog, base=DEF_BASE, layout=None):
    """keys 기능을 이식해 out에 txt 전체를 쓴다. 로그 dict를 돌려준다(새 배치 목록은 log['layout'])."""
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(dst):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(dst, f), os.path.join(out, f))
    if not keys:
        return dict(features=[], identity=True)
    lay = dict(dict(vars=[], simple=[], trp=[], pt=[], trigger=[]), **(layout or {}))
    seeds = [s for k in keys for s in catalog[k]['seeds']]
    import pf_hooks
    import pf_settings
    opt = feature_options(keys, catalog)
    probe = FeaturePorter(src, dst, layout_vars=lay['vars'], **opt)          # 1차: 슬롯 사용만 모은다(훅 코드 포함)
    add_holders(probe, lay['trp'], lay['pt'])        # 병종 번호는 세이브에 저장되므로 시드보다 먼저, 배치 목록 순서로
    for s in seeds:
        probe.seed(s)
    probe.port_dialogs()
    pf_hooks.collect(probe, keys, catalog)
    if probe.errors:
        raise pi.PortError('\n'.join(sorted(set(probe.errors))[:ERR_SHOW]))
    smap = plan_slots(probe.slot_used, slot_usage_text(base), slot_usage_text(dst))
    p = FeaturePorter(src, dst, smap, layout_vars=lay['vars'], **opt)
    add_holders(p, lay['trp'], lay['pt'])        # 병종 번호는 세이브에 저장되므로 시드보다 먼저, 배치 목록 순서로
    for s in seeds:
        p.seed(s)
    p.port_dialogs()
    edits = pf_hooks.collect(p, keys, catalog)
    skeys = [k for k in keys if not catalog[k].get('no_setting')]     # 시작 옵션처럼 켜고 끌 것이 없는 기능은 설정 화면에서 뺀다
    for v in (pf_settings.var_names(skeys, catalog) if skeys else []):      # 설정 화면 변수도 같은 배치 규칙
        if v[len(PREFIX):] not in p.dst_ix['var']:
            p._append_name('var', v[len(PREFIX):])
    p.write(out)
    simple = list(lay['simple']) + [e['slot'] for e in edits if e['kind'] == 'simple_append' and e['slot'] not in lay['simple']]
    trig = list(lay['trigger']) + [e['slot'] for e in edits if e['kind'] == 'trigger_append' and e['slot'] not in lay['trigger']]
    hooks = pf_hooks.apply(out, edits, simple, trig)
    ko = {k: v for key in keys for k, v in catalog[key].get('ko', {}).items()}
    ko.update({k: v for key in keys for k, v in catalog[key].get('qstrs', {}).items()})
    tr_added = dict(p.added); tr_added['trp'] = [x for n in p.added.get('trp', []) if n not in p.holders for x in (n, n + '_pl')]
    csv_log = port_translations(src, dst, out, tr_added, ko)
    new_layout = dict(vars=[p.out_name('var', n) for n in p.added['var']], simple=simple, trp=[n for n in p.added['trp'] if n in p.holders or n in p.troops_full],
                      pt=list(p.added['pt']), trigger=trig)
    res = dict(features=keys, identity=False, **p.report(), hooks=hooks, translations=csv_log, layout=new_layout,
               **(pf_settings.add(out, skeys, catalog) if skeys else dict(settings=None)))
    if pf_settings.VASSAL_FEATURE in keys:      # 최종 검수 DSN-25: 이 기능이 여는 봉신 칭호 설정 화면(PoP 원본)을 공통 틀로, 문구는 번역 줄 고침으로
        res['vassal_title'] = pf_settings.restyle_vassal_title(out)
        res['ko_terms'] = fix_ko_terms(dst, out, pf_settings.VASSAL_KO, 'pf_settings.VASSAL_KO')
    res['ko_encounter'] = fix_ko_terms(dst, out, ENCOUNTER_KO, 'port_features.ENCOUNTER_KO')
    return res


CSV_FILES = {'str': 'game_strings.csv', 'qstr': 'quick_strings.csv', 'menu': 'game_menus.csv', 'trp': 'troops.csv', 'dlg': 'dialogs.csv', 'pt': 'party_templates.csv'}


def menu_csv_keys(d, names):
    """추가한 메뉴의 csv 키(메뉴 본문 menu_*, 선택지 mno_*)를 menus.txt에서 모은다."""
    want = {n if n.startswith('menu_') else 'menu_' + n for n in names}
    keys, cur = [], None
    for ln in raw_lines(os.path.join(d, 'menus.txt')):
        t = ln.split()
        if not t:
            continue
        if t[0].startswith('menu_'):
            cur = t[0] if t[0] in want else None
            if cur:
                keys.append(cur)
        elif cur:      # 선택지는 한 줄에 이어서 기록된다
            keys += [x for x in t if x.startswith('mno_')]
    return keys


def port_translations(src, dst, out, added, ko=None):
    """추가한 문자열·빠른 문자열·메뉴의 pandol 한국어(languages/en) 줄을 대상 csv 끝에 붙여 out/languages/en에 쓴다.
    기능 정의의 ko(키 -> 문구)가 있으면 그것을 먼저 쓴다(pandol에 없는 키·오역). 입력에 languages 폴더가 없으면(txt만 있는 시험 입력) 건너뛴다."""
    if not os.path.isdir(os.path.join(dst, 'languages', 'en')):
        return dict(skipped='입력에 languages/en 없음')
    ko = ko or {}
    res = dict(added=[], missing=[], ko=[])
    for kind, f in CSV_FILES.items():
        if kind == 'menu':
            menus = added.get('menu', [])
            names = menu_csv_keys(out if os.path.exists(os.path.join(out, 'menus.txt')) else dst, menus) if menus else []
        else:
            names = [n.split('#')[0] for n in added.get(kind, [])]
        if not names:
            continue
        sp = os.path.join(src, 'languages', 'en', f)
        pmap = {}
        if os.path.exists(sp):
            with open(sp, encoding='utf-8-sig') as fh:
                pmap = {ln.split('|', 1)[0]: ln.rstrip('\n') for ln in fh if '|' in ln}
        with open(os.path.join(dst, 'languages', 'en', f), 'rb') as fh:
            data = fh.read()
        have = {ln.split(b'|', 1)[0].decode('utf-8', 'replace').lstrip('﻿') for ln in data.split(b'\n') if b'|' in ln}
        new = []
        for n in names:
            if n in have:
                continue
            # 붙이는 줄은 게임 글꼴에 있는 글자만(최종 검수 PF-C02): 치환표로 바꾸고, 남으면 중단
            if n in ko:        # 기능 정의의 ko가 pandol 번역보다 우선(빠진 키 보충·오역 수정)
                new.append(f'{n}|' + fix_glyphs(ko[n], f'{f} {n}')); res['ko'].append(n)
            elif n in pmap:
                v = pmap[n].split('|', 1)[1]
                if n in KO_FIX and v == KO_FIX[n][0]:      # 자리표시자가 어긋난 pandol 번역(PF-N02)
                    v = KO_FIX[n][1]; res.setdefault('ko_fixed', []).append(n)
                w = fix_glyphs(v, f'{f} {n}')
                if w != v:
                    res.setdefault('glyph_fixed', []).append(n)
                new.append(f'{n}|{w}'); res['added'].append(n)
            else:
                res['missing'].append(n)
        if new:
            os.makedirs(os.path.join(out, 'languages', 'en'), exist_ok=True)
            if not data.endswith(b'\n'):
                data += b'\n'
            with open(os.path.join(out, 'languages', 'en', f), 'wb') as fh:
                fh.write(data + ('\n'.join(new) + '\n').encode('utf-8'))
    return res


def fix_ko_terms(dst, out, table, name):
    """이미 있는 번역 줄의 문구 고침(최종 검수 DSN-25). table = {csv: {키: (지금 문구, 바꿀 문구)}}, name = 표의 이름(멈출 때 봐야 할 곳).
    정해 둔 키의 줄만 바꿔 out/languages/en에 쓴다(입력 폴더와 설치된 번역 파일은 그대로. KO_FIX와 같은 원칙).
    줄이 없거나 지금 문구가 표와 다르면 중단한다(다시 쓴 화면이 이 문구에 기대므로). 입력에 languages 폴더가 없으면 건너뛴다."""
    if not os.path.isdir(os.path.join(dst, 'languages', 'en')):
        return dict(skipped='입력에 languages/en 없음')
    res = dict(fixed=[])
    for f, rows in table.items():
        po = os.path.join(out, 'languages', 'en', f)
        with open(po if os.path.exists(po) else os.path.join(dst, 'languages', 'en', f), 'rb') as fh:
            lines = fh.read().split(b'\n')
        seen = set()
        for i, ln in enumerate(lines):
            if b'|' not in ln:
                continue
            k, v = ln.split(b'|', 1); key = k.decode('utf-8', 'replace').lstrip('\ufeff')
            if key not in rows:
                continue
            cr = v.endswith(b'\r'); cur = v.rstrip(b'\r').decode('utf-8', 'replace'); old, new = rows[key]
            if cur not in (old, new):
                raise pi.PortError(f'{f} {key}: 번역 줄이 예상과 다르다({cur!r}). {name} 확인')
            lines[i] = k + b'|' + fix_glyphs(new, f'{f} {key}').encode('utf-8') + (b'\r' if cr else b''); seen.add(key)
            if cur == old:
                res['fixed'].append(key)
        if seen != set(rows):
            raise pi.PortError(f'{name} {f}: 번역 줄이 없다 {sorted(set(rows) - seen)}')
        os.makedirs(os.path.join(out, 'languages', 'en'), exist_ok=True)
        with open(po, 'wb') as fh:
            fh.write(b'\n'.join(lines))
    return res


def main():
    a = argparse.ArgumentParser()
    a.add_argument('dst'); a.add_argument('out')
    a.add_argument('--src', default=DEF_SRC); a.add_argument('--base', default=DEF_BASE)
    a.add_argument('--catalog', default=DEF_CATALOG); a.add_argument('--select', default=DEF_SELECT)
    a.add_argument('--log'); a.add_argument('--layout', default=DEF_LAYOUT)
    a.add_argument('--update-layout', action='store_true', help='새 변수·단순 트리거를 배치 고정 목록 끝에 더해 저장한다')
    o = a.parse_args()
    out = os.path.abspath(o.out)
    if os.sep + 'modules' + os.sep in out.lower() + os.sep:
        raise SystemExit('출력 폴더는 Modules 밖이어야 한다.')
    if os.path.exists(out):
        raise SystemExit(f'출력 폴더가 이미 있다: {out}')
    cat = load_catalog(o.catalog); keys = read_select(o.select, cat)
    try:
        lay = load_layout(o.layout)
        log = port(o.src, o.dst, out, keys, cat, o.base, lay)
    except pi.PortError as e:
        shutil.rmtree(out, ignore_errors=True)
        raise SystemExit(f'이식 중단:\n{e}')
    layout_bad = []
    if not log['identity'] and log['layout'] != lay:
        grown = all(log['layout'][k][:len(lay.get(k, []))] == lay.get(k, []) for k in ('vars', 'simple', 'trp', 'pt', 'trigger'))
        if o.update_layout and grown:
            with open(o.layout, 'w', encoding='utf-8') as f:
                json.dump(log['layout'], f, ensure_ascii=False, indent=1); f.write('\n')
            print('  배치 고정 목록 갱신:', o.layout)
        else:
            # 배치와 결과가 다른데 저장하지 않았다(--update-layout이 없거나, 목록이 줄거나 순서가 바뀌어 저장할 수 없다): 실패 종료(PF-C08)
            layout_bad = [k for k in ('vars', 'simple', 'trp', 'pt', 'trigger') if log['layout'][k] != lay.get(k, [])]
    lp = o.log or os.path.join(os.path.dirname(out), os.path.basename(out) + '_log.json')
    with open(lp, 'w', encoding='utf-8') as f:
        json.dump(log, f, ensure_ascii=False, indent=1)
    if layout_bad:
        print('  로그', lp)
        raise SystemExit(f'이식 중단: 결과가 배치 고정 목록({o.layout})과 다름 {layout_bad}. '
                         + ('목록이 줄거나 순서가 바뀌어 저장할 수 없다(세이브의 변수·트리거·병종 번호가 달라진다).' if o.update_layout
                            else '새 변수·트리거·병종이 끝에 더해진 것이면 --update-layout으로 저장하고 목록을 커밋할 것.'))
    if log['identity']:
        print('pandol 기능: 고른 기능 없음, 입력 그대로')
    else:
        print('pandol 기능:', ', '.join(keys))
        print('  추가', {k: len(v) for k, v in log['added'].items()}, '공용 참조', len(log['shared']),
              '슬롯 재배정', len(log['slot_map']), '계산 슬롯', len(log['slot_dynamic']), '병종 비교 차단', len(log['npc_gated']))
        if not log.get('qstr_shift'):
            print('  주의: 출발 모듈의 빠른 문자열 이름표가 pandol 서명(QSTR_SIG)과 달라 번호 밀림 보정을 하지 않음')
        for k in ('ko_terms', 'ko_encounter'):
            if 'skipped' in log.get(k, {}):
                print(f'  문구 고침 건너뜀({k}): {log[k]["skipped"]}')
    print('  로그', lp)


if __name__ == '__main__':
    main()
