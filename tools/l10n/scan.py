"""Warband 컴파일 txt에서 번역 키(CSV 키)·영문 텍스트를 뽑아 두 모듈을 비교한다.
사용: py -I -X utf8 l10n_scan.py <B 모듈> <C 모듈> <출력 json>
"""
import sys, os, json, re
from collections import OrderedDict, Counter


def rl(p):
    with open(p, encoding='utf-8', errors='replace') as f:
        return f.read()


def dec(t):
    return t.replace('_', ' ')


def block(tok, i):
    n = int(tok[i]); i += 1
    for _ in range(n):
        na = int(tok[i + 1]); i += 2 + na
    return i


def add(d, k, t):
    if t.startswith('{!}'):
        return
    d[k] = dec(t)


def dialogs(m):
    d = OrderedDict(); seen = Counter()
    lines = rl(os.path.join(m, 'conversation.txt')).splitlines()[2:]
    for ln in lines:
        tok = ln.split()
        if not tok or not tok[0].startswith('dlga_'):
            continue
        i = block(tok, 3)
        text = tok[i]
        k = tok[0]
        c = seen[k]; seen[k] += 1
        if c:
            k = f'{k}.{c}'
        add(d, k, text)
    return d


def simple(m, fn, rx, plural=False, skip=1):
    d = OrderedDict()
    for ln in rl(os.path.join(m, fn)).splitlines()[skip:]:
        mm = re.match(rx, ln)
        if not mm:
            continue
        tok = ln[mm.start(1):].split()
        add(d, tok[0], tok[1])
        if plural:
            add(d, tok[0] + '_pl', tok[2])
    return d


def menus(m):
    d = OrderedDict()
    tok = rl(os.path.join(m, 'menus.txt')).split()
    n = int(tok[3])  # 'menusfile version 1' 다음 개수
    i = 4
    for _ in range(n):
        mid = tok[i]; text = tok[i + 2]; i += 4
        add(d, mid, text)
        i = block(tok, i)
        nopt = int(tok[i]); i += 1
        for _ in range(nopt):
            oid = tok[i]; i += 1
            i = block(tok, i)
            otext = tok[i]; i += 1
            i = block(tok, i)
            i += 1  # door text
            add(d, oid, otext)
    return d


def quests(m):
    d = OrderedDict()
    for ln in rl(os.path.join(m, 'quests.txt')).splitlines()[2:]:
        tok = ln.split()
        if tok and tok[0].startswith('qst_'):
            add(d, tok[0], tok[1])
            add(d, tok[0] + '_text', tok[3])
    return d


def info_pages(m):
    d = OrderedDict()
    for ln in rl(os.path.join(m, 'info_pages.txt')).splitlines()[2:]:
        tok = ln.split()
        if tok and tok[0].startswith('ip_'):
            add(d, tok[0], tok[1]); add(d, tok[0] + '_text', tok[2])
    return d


def skills(m):
    d = OrderedDict()
    for ln in rl(os.path.join(m, 'skills.txt')).splitlines()[1:]:
        tok = ln.split()
        if tok and tok[0].startswith('skl_'):
            add(d, tok[0], tok[1]); add(d, tok[0] + '_desc', tok[4])
    return d


def scan(m):
    return OrderedDict([
        ('dialogs', dialogs(m)),
        ('game_strings', simple(m, 'strings.txt', r'^(str_\S+)', skip=2)),
        ('quick_strings', simple(m, 'quick_strings.txt', r'^(qstr_\S+)')),
        ('game_menus', menus(m)),
        ('troops', simple(m, 'troops.txt', r'^(trp_\S+)', plural=True, skip=2)),
        ('item_kinds', simple(m, 'item_kinds1.txt', r'^ (itm_\S+)', plural=True, skip=2)),
        ('parties', simple(m, 'parties.txt', r'^\s*\d+ \d+ \d+ (p_\S+)', skip=2)),
        ('party_templates', simple(m, 'party_templates.txt', r'^(pt_\S+)', skip=2)),
        ('factions', simple(m, 'factions.txt', r'^(?:\d+ )?(fac_\S+)', skip=2)),
        ('quests', quests(m)),
        ('info_pages', info_pages(m)),
        ('skills', skills(m)),
    ])


def words(t):
    return len(re.findall(r"[A-Za-z']+", re.sub(r'\{[^}]*\}', ' ', t)))


def main():
    b, c, out = sys.argv[1:4]
    B, C = scan(b), scan(c)
    rep = OrderedDict(); detail = OrderedDict()
    for cat in C:
        bb, cc = B[cat], C[cat]
        new = [k for k in cc if k not in bb]
        chg = [k for k in cc if k in bb and bb[k] != cc[k]]
        same = [k for k in cc if k in bb and bb[k] == cc[k]]
        gone = [k for k in bb if k not in cc]
        rep[cat] = dict(B=len(bb), C=len(cc), same=len(same), changed=len(chg), new=len(new), removed=len(gone),
                        words_C=sum(words(v) for v in cc.values()),
                        words_new=sum(words(cc[k]) for k in new),
                        words_changed=sum(words(cc[k]) for k in chg))
        detail[cat] = dict(new=new, changed=chg, removed=gone)
    json.dump(dict(summary=rep, detail=detail, C=C, B=B), open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    tot = Counter()
    print(f"{'cat':16}{'B':>7}{'C':>7}{'same':>7}{'chg':>7}{'new':>7}{'rm':>6}{'wC':>8}{'wNew':>8}{'wChg':>8}")
    for cat, r in rep.items():
        print(f"{cat:16}{r['B']:>7}{r['C']:>7}{r['same']:>7}{r['changed']:>7}{r['new']:>7}{r['removed']:>6}{r['words_C']:>8}{r['words_new']:>8}{r['words_changed']:>8}")
        tot.update(r)
    print(f"{'TOTAL':16}{tot['B']:>7}{tot['C']:>7}{tot['same']:>7}{tot['changed']:>7}{tot['new']:>7}{tot['removed']:>6}{tot['words_C']:>8}{tot['words_new']:>8}{tot['words_changed']:>8}")


if __name__ == '__main__':
    main()
