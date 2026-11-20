import sys, json, os, glob
j = json.load(open(sys.argv[1], encoding='utf-8'))
for lang_dir in sys.argv[2:]:
    print('==', lang_dir)
    for cat, keys in j['B'].items():
        p = os.path.join(lang_dir, cat + '.csv')
        if not os.path.exists(p):
            print(f'{cat:16} (no csv)'); continue
        ck = {}
        for ln in open(p, encoding='utf-8-sig', errors='replace'):
            if '|' in ln and not ln.startswith('lockitver'):
                k, v = ln.rstrip('\n').split('|', 1); ck[k] = v
        bk = set(keys); cs = set(ck)
        cc = set(j['C'][cat])
        print(f"{cat:16} csv={len(cs):6} csv∩B={len(cs & bk):6} csv-B={len(cs - bk):5} B-csv={len(bk - cs):5} | C-csv={len(cc - cs):5}  ex(csv-B)={sorted(cs-bk)[:3]}")
