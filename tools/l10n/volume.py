r"""번역 분량 산정: scan.json의 C(대상 모듈) 기준 분류별 키·고유 문장·영단어, UI csv 분량.
사용: py -I -X utf8 volume.py <scan.json> <모듈 languages\en 폴더>
"""
import json, re, sys, os

w = lambda t: len(re.findall(r"[A-Za-z']+", re.sub(r'\{[^}]*\}', ' ', t)))


def main():
    C = json.load(open(sys.argv[1], encoding='utf-8'))['C']
    en = sys.argv[2]
    allu = set(); tot = [0, 0, 0]
    print(f"{'cat':16}{'keys':>7}{'uniq':>7}{'words':>8}{'uwords':>8}{'chars':>8}")
    for cat, d in C.items():
        vals = [v for v in d.values() if v.strip()]
        u = set(vals); allu |= u
        ww = sum(w(v) for v in vals); uw = sum(w(v) for v in u)
        tot[0] += len(vals); tot[1] += ww
        print(f"{cat:16}{len(vals):>7}{len(u):>7}{ww:>8}{uw:>8}{sum(len(v) for v in vals):>8}")
    print(f"{'TOTAL':16}{tot[0]:>7}{len(allu):>7}{tot[1]:>8}{sum(w(v) for v in allu):>8}")
    for f in ['ui.csv', 'uimain.csv', 'hints.csv']:
        p = os.path.join(en, f)
        L = [l.rstrip('\n').split('|', 1)[1] for l in open(p, encoding='utf-8-sig', errors='replace') if '|' in l]
        print(f"{f:16}{len(L):>7}{'':>7}{sum(w(x) for x in L):>8}")


if __name__ == '__main__':
    main()
