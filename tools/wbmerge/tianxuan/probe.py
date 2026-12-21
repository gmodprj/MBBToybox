"""T01-T03: preflight the target counts with inert records, no donor code."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from protect import BASE, MOD, WORK, sha, read, save

B = BASE/'module'


def lines(file):
    return (B/file).read_bytes().decode('utf-8-sig').splitlines()


def factions(add):
    base=lines('factions.txt')
    n=int(base[1])
    assert n==76 and base[-1].strip()=='0'
    out=[base[0],str(n+len(add))]
    for i in range(n):
        header,row=base[2+2*i:4+2*i]
        assert len(row.split())==n
        out.extend((header,row+' 0.000000'*len(add)))
    for key,name,color,rels in add:
        assert len(rels)==len(add)
        out.extend((f'0 {key} {name} 0 {color} ',' 0.000000'*n+' '+' '.join(rels)))
    return out+['0 ']


def write(path, rows):
    path.write_bytes(('\r\n'.join(rows)+'\r\n').encode('utf8'))


def probe():
    out=WORK/'p1'
    out.mkdir()
    write(out/'factions.txt',factions([(f'fac_tx_test{i}',f'시험세력{i}',11184810,['0.000000']*49) for i in range(49)]))
    t=lines('troops.txt')
    tail=t[-6:]
    assert tail[0].startswith('trp_nfr_store ')
    t[1]='4695'
    for i in range(1310):
        t.extend(['',f'trp_tx_test{i} 시험병{i} 시험병{i} 0 0 0 0 {76+i%49} 0 0',*tail[1:]])
    write(out/'troops.txt',t)
    a=lines('item_kinds1.txt')
    a[1]='4316'
    for i in range(1251):
        a.extend(['',f' itm_tx_test{i} 시험품{i} 시험품{i} '+' '.join(a[2].split()[3:]),' 0','0'])
    write(out/'item_kinds1.txt',a)
    pts=lines('party_templates.txt')
    pts[1]='425'
    for i in range(113):
        pts.append(f'pt_tx_test{i} 시험대{i} 2 0 {76+i%49} 7 {3385+i} 1 1 0 -1 -1 -1 -1 -1 ')
    write(out/'party_templates.txt',pts)
    current=read(BASE/'module.json')
    changes={}
    for p in out.glob('*.txt'):
        assert sha(MOD/p.name)==current[p.name]
        changes[p.name]=sha(p)
    save(out/'manifest.json',changes)
    for name in changes:
        (MOD/name).write_bytes((out/name).read_bytes())
        assert sha(MOD/name)==changes[name]
    cfg=WORK/'trial.ini'
    cfg.write_bytes(cfg.read_bytes().replace(b'bMaximized=true',b'bMaximized=false'))
    print(changes)


if __name__=='__main__':
    probe()
