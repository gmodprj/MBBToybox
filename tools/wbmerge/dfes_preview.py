"""DFES 화면 배치 미리보기(정식 빌드에 넣지 않음). 해석기로 화면을 열어 PNG로 그린다. 글꼴·버튼 그림은 근사라 최종 확인은 게임에서 한다.

사용: py -I -X utf8 tools/wbmerge/dfes_preview.py <출력 폴더> <17단계 출력(체인 출력의 base17)>"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv = sys.argv; sys.argv = sys.argv[:1]      # test_dfes가 가져올 때 인자를 읽지 않게 잠깐 비운다
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import test_dfes as T  # noqa: E402
sys.argv = _argv
from wbfmt import read_lines, parse_block  # noqa: E402

KX, KY, H = 1.456, 1.019, 764


def draw(vm, path):
    im = Image.new('RGB', (1456, 764), (196, 184, 150))
    d = ImageDraw.Draw(im, 'RGBA')
    X, Y = lambda x: x * KX, lambda y: H - y * KY      # noqa: E731
    for ov, (kind, s, val) in sorted(vm.overlays.items()):
        if ov not in vm.ovpos:
            continue
        x, y = vm.ovpos[ov]
        sx, sy = vm.ovsize.get(ov, (1000, 1000))
        c = vm.ovcol.get(ov, 0)
        rgb = (c >> 16 & 255, c >> 8 & 255, c & 255)
        box = lambda w, h, **k: d.rectangle([X(x), Y(y + h), X(x + w), Y(y)], **k)      # noqa: E731
        if kind == 'create_text_overlay':
            f = ImageFont.truetype('malgunbd.ttf', max(8, round(19 * sy / 1000)))
            for i, line in enumerate(reversed((s or '').split('^'))):
                w = d.textlength(line, font=f) * 1.15
                fl = vm.ovflag.get(ov) or 0
                px = X(x) - (w / 2 if fl & 0x10 else w if fl & 0x8 else 0)
                t = Image.new('L', (max(1, int(w / 1.15) + 4), 34))
                ImageDraw.Draw(t).text((0, 0), line, font=f, fill=255)
                t = t.resize((max(1, int(t.width * 1.15)), t.height))
                im.paste(Image.new('RGB', t.size, rgb), (int(px), int(Y(y) - 27 - i * 26 * sy / 1000)), t)
        elif kind == 'create_mesh_overlay':
            if sx == sy and sx <= 600:
                box(sx * .07, sy * .1, outline=rgb, fill=(90, 70, 45, 120))
            else:
                box(sx / 50, sy / 50, fill=(*rgb, 40 if sy > 400 and sx > 400 else 160))
        elif kind == 'create_game_button_overlay':
            w, h = (sx, sy) if ov in vm.ovsize else (190, 42)
            x0 = x - w / 2
            d.rounded_rectangle([X(x0), Y(y + h), X(x0 + w), Y(y)], 14, fill=(214, 190, 130), outline=(60, 40, 20), width=5)
            f = ImageFont.truetype('malgunbd.ttf', 20)
            d.text((X(x), (Y(y) + Y(y + h)) / 2), s or '', font=f, fill=rgb, anchor='mm')
        elif kind == 'create_image_button_overlay':
            w, h = (424, 34) if sx == 1194 else (sx * .7, sy * .075)
            d.rectangle([X(x), Y(y + h), X(x + w), Y(y)], fill=(205, 180, 125), outline=(70, 50, 25), width=3)
        elif kind == 'create_number_box_overlay':
            box(46, 28, fill=(0, 0, 0))
            d.rectangle([X(x + 47), Y(y + 28), X(x + 58), Y(y)], fill=(150, 130, 90))
            d.text((X(x + 3), Y(y + 26)), str(val), font=ImageFont.truetype('malgun.ttf', 18), fill='white')
        elif kind == 'create_simple_text_box_overlay':
            box(sx, 26, fill=(0, 0, 0))
            d.text((X(x + 3), Y(y + 25)), str(s or ''), font=ImageFont.truetype('malgun.ttf', 18), fill='white')
        elif kind == 'create_check_box_overlay':
            box(16, 20, fill=(190, 30, 20) if val else (90, 80, 60), outline=(0, 0, 0))
        else:
            box(60, 24, outline=(0, 0, 200))
            d.text((X(x), Y(y + 22)), kind, fill='blue')
    im.save(path)


def main():
    if len(sys.argv) < 3:
        raise SystemExit('사용: py -I -X utf8 tools/wbmerge/dfes_preview.py <출력 폴더> <17단계 출력(체인 출력의 base17)>')
    OUT, SRC = sys.argv[1:3]
    tmp = tempfile.mkdtemp(prefix='dfes_')
    os.makedirs(OUT, exist_ok=True)
    try:
        o = os.path.join(tmp, 'o')
        T.P.build(SRC, o)
        vm = T.VM(o)
        L = read_lines(os.path.join(o, 'presentations.txt'))
        for nm in getattr(T.U, 'SCREENS', [T.U.SCREEN]):
            i = next(k for k, x in enumerate(L) if x.startswith(nm + ' '))
            ld = parse_block(L[i + 1].split(), 1)[0]
            for st in ('neutral', 'mixed'):
                g = T.G(vm)
                if st == 'mixed':
                    for k in range(8):
                        g.take(k, g.party(k, 0), g.t0 + 3 * k)
                    for k, s in ((1, 2), (9, 3), (10, 4)):
                        g.put(k, T.D.STATE, s)
                vm.ops(ld)
                draw(vm, os.path.join(OUT, f'{nm}_{st}.png'))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
