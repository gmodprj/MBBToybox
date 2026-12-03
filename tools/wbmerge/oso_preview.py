"""OSO 화면 근사 그림(정식 빌드에 넣지 않음, Antigravity 리뷰용). 16단계를 다시 만들어 해석기로 화면을 열고 dfes_preview.draw로 PNG를 그린다.
병종·세력 이름은 한국어 csv에서 찾아 넣는다(없으면 id). 글꼴·버튼 그림·아이콘은 근사라 최종 확인은 게임에서 한다.

사용: py -I -X utf8 tools/wbmerge/oso_preview.py <출력 폴더> [15단계 출력(기본 build\\od8\\base15)] [17단계 txt(한국어 이름, 기본 build\\od8\\module)]
"""
import json
import os
import re
import shutil
import sys
import tempfile
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
SRC = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', '..', 'build', 'od8', 'base15')
KO = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, '..', '..', 'build', 'od8', 'module')
sys.argv = sys.argv[:1] + [SRC]
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'pctf'))
import test_oso as TO  # noqa: E402
import test_oso_orders as TT  # noqa: E402
import test_oso_gmq as TG  # noqa: E402
import test_oso_pick as TPK  # noqa: E402
import oso_pick as PK  # noqa: E402
import oso_patch as O  # noqa: E402
import oso_gmq as GQ  # noqa: E402
import oso_orders as OD  # noqa: E402
import phase0_audit as pa  # noqa: E402
from dfes_preview import draw  # noqa: E402


def ko_names(d):
    m = {}
    for f in ('factions.csv', 'troops.csv', 'parties.csv', 'game_strings.csv'):
        p = os.path.join(d, 'languages', 'ko', f)
        if os.path.exists(p):
            for ln in open(p, encoding='utf-8', errors='replace'):
                k, _, v = ln.rstrip('\n').partition('|')
                if v and not k.endswith(('_pl',)):
                    m.setdefault(k, v)
    return m


class VMP(TG.VMQ):
    names = {}

    def text(self, q):
        if not (q >> TO.TAG_SHIFT) and q >= 128 and q < len(self.N['str']):      # 원본 문자열 번호(예: 계급 이름 str_order_rank_1 + n)
            return self.names.get(self.N['str'][q], self.N['str'][q])
        t = TO.VM.text(self, q).replace('{!}', '')
        return re.sub(r'\b(fac|trp|p)_\w+', lambda x: self.names.get(x.group(0), x.group(0)), t)


def main():
    os.makedirs(OUT, exist_ok=True)
    VMP.names = ko_names(KO)
    with open(O.DEF_CONFIG, encoding='utf-8') as f:
        cfg = json.load(f)
    tmp = tempfile.mkdtemp(prefix='oso_prev_')
    log = []
    try:
        out = os.path.join(tmp, 'out')
        O.build(os.path.abspath(SRC), out, cfg, O.load_json(O.DEF_LAYOUT))
        vm = VMP(out); T = vm.trp
        PR = {}
        for f, w, ops in pa.walk(out):
            if f == 'presentations':
                PR.setdefault(w, []).append(ops)
        S3 = T[GQ.S3]
        CHP = [('p_town_1', 'trp_player', 'trp_dragon_knight'), ('p_castle_1', 'trp_knight_1_1', 'trp_lion_knight')]

        def base():
            TT.world(vm, chapters=CHP, training=2, school=2, infirmary=1)
            vm.s('oso_funds', 2500000)

        def gq(stage, member='trp_dragon_knight', confirm=0, sel=0):
            TG.world(vm, member=member, stage=stage)
            f = vm.fac_of[T['trp_dragon_knight']]; vm.fslots[(f, 72)] = 6 if stage else 4; vm.fslots[(f, 71)] = 300 if stage else 120
            vm.relation[(f, vm.N['fac'].index('fac_player_supporters_faction'))] = 35
            q = vm.N['qst'].index(O.GM_QUEST)
            if stage:
                vm.qslots[(q, 6)] = T['trp_dragon_knight']; vm.qslots[(q, 12)] = vm.N['p'].index('p_town_3')
            if stage >= 3:
                vm.qslots[(q, 1)] = vm.N['p'].index('p_town_3')
            if stage == 6:
                vm.fslots[(f, 72)] = 7; vm.s(O.REBUILD_VAR, 42)
            vm.tslots[(S3, GQ.SEL)] = sel; vm.tslots[(S3, GQ.CONFIRM)] = confirm; vm.tslots[(S3, GQ.PAGE)] = sel // GQ.PER_PAGE

        def pk(purpose, own=0):
            T_, P_, pl, *_ = TPK.setup(vm); vm.tslots[(T_[PK.P], PK.PURPOSE)] = purpose; vm.tslots[(T_[PK.P], PK.OWN)] = own
            vm.tslots[(T_[PK.P], PK.SEL)] = pl('p_town_1' if purpose == 1 else 'p_town_2')

        cases = [('pick_anchor', PK.PRSNT, lambda: pk(1)), ('pick_anchor_all', PK.PRSNT, lambda: pk(1, 1)), ('pick_exp', PK.PRSNT, lambda: pk(2)),
                 ('gmq_stage0', GQ.PRSNT, lambda: gq(0)), ('gmq_stage0_other', GQ.PRSNT, lambda: gq(0, sel=12)),
                 ('gmq_nomember', GQ.PRSNT, lambda: gq(0, member=0)), ('gmq_stage3', GQ.PRSNT, lambda: gq(3)),
                 ('gmq_stage6', GQ.PRSNT, lambda: gq(6)), ('gmq_confirm_step', GQ.PRSNT, lambda: gq(2, confirm=GQ.CF_STEP)),
                 ('gmq_confirm_reset', GQ.PRSNT, lambda: gq(2, confirm=GQ.CF_RESET)), ('gmq_confirm_join', GQ.PRSNT, lambda: gq(0, sel=3, confirm=GQ.CF_JOIN))]
        def plain():            # 순찰대 화면은 지부 거점 파티(틀 없음)를 읽지 못한다
            TT.world(vm, training=2); vm.s('oso_funds', 2500000)
        cases += [(n[len('prsnt_oso_'):], n, plain if n == O.PATROL else base) for n in O.NEW_PRSNT if n != GQ.PRSNT]
        for name, prs, setup in cases:
            try:
                setup()
                vm.overlays.clear(); vm.ovpos.clear(); vm.ovsize.clear(); vm.ovflag.clear(); vm.ovcol.clear(); vm.next_ov = 0; vm.fpm = 1000
                vm.ops(PR[prs][0])
                for k, r in vm.ovrow.items():      # 목록 줄 버튼: draw가 크기 x 0.7·0.075로 그리므로 실제 몸통(너비 ROW_WIDTHS, 높이 ROW_H)에 맞춘다
                    if r and k in vm.overlays:
                        vm.ovsize[k] = (O.ROW_WIDTHS[r] / 0.7, O.ROW_H / 0.075)
                draw(vm, os.path.join(OUT, f'{name}.png'))
                ov = TO.overlaps(vm)
                log.append(f'{name}: 겹침 {len(ov)}' + (f' {ov[:6]}' if ov else ''))
            except Exception as e:      # 상태가 더 필요한 화면은 건너뛴다
                log.append(f'{name}: 그리지 못함 {type(e).__name__}: {e}')
                traceback.print_exc(limit=1)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    open(os.path.join(OUT, '_log.txt'), 'w', encoding='utf-8').write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main()
