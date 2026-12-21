"""R03. Reproduce two isolated candidates and instrument only a third, disposable copy."""
import shutil
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import inn19
from battle19 import I, T, G, DATA, L, NEG, op, eq, parts, trigger
from candidate19 import RUN, BASE, TEST, fast, read, save, sha
from catalog import Catalog

FILE = 'mission_templates.txt'
PREVIOUS = '9e3b7b97d3dfa534d7d43312d460704d40c7e0ed37db60f7b7af15e0ee2bcec3'
STAGE = RUN/'innNext'


def revision(src,apron=True):
    raw = (src/FILE).read_bytes().splitlines(keepends=True)
    time, cond, guard = parts(raw[69].decode())
    assert time == ['-25','0','0'] and not cond
    assert guard == [op(2071,L),op(1704,L),op(1707,L),op(1718,L+1,L),eq(L+1,T+4095),
                     op(540,DATA,40,L+1),op(540,DATA,41,G+271),op(1804,L+2,L,5),op(NEG|30,L+2,0),
                     op(4),op(2165,L+3,I+3764,L+1),op(32,L+3,0),op(1779,L,I+3764),
                     op(5),op(2165,L+3,I+3765,L+1),op(32,L+3,0),op(1779,L,I+3765),op(3)]
    def encode():
        return (trigger(time,cond,guard)+'\r\n').encode()
    assert raw[69] == encode()
    guard[4] = op(33,L+1,T+4095,T+4117)
    if not apron:
        raw[69] = encode()
        return b''.join(raw)
    # Salt mine merchant has his own apron. Keep the ordinary merchants' options separate.
    guard[4] = op(33,L+1,T+4095,T+4118)
    guard[9:] = [op(4),eq(L+1,T+4117),op(4),op(2165,L+3,I+3306,L+1),
                 op(32,L+3,0),op(1779,L,I+3306),op(3),op(5),*guard[9:],op(3)]
    raw[69] = encode()
    return b''.join(raw)


def coverage():
    c = Catalog()
    visitors = {int(x['등록 번호']) for x in inn19.table(RUN/'reach/routes.csv')
                if x['격리 출현 경로']=='주점'}
    assert len(visitors)==76
    for i in range(22):
        t = c.map['troops'][710+i]
        assert 4095+i in visitors and t['key']==f'trp_town_{i+1}_merchant'
        assert [3065+x for x in t['items'] if c.map['items'][x]['kind']==13]==[3764,3765]
    assert c.map['troops'][732]['key']=='trp_salt_mine_merchant'
    assert [3065+x for x in c.map['troops'][732]['items'] if c.map['items'][x]['kind']==13]==[3306]


def verify(build=False):
    assert not sys.flags.optimize
    coverage()
    for first,second in [('p5g','p5i'),('p5h','p5j'),('p5g','p5k'),('p5h','p5l')]:
        src, dest = RUN/'final'/first, RUN/second
        assert sha(src/'manifest.json')==PREVIOUS
        orig = read(src/'manifest.json')
        assert fast(src)=={**orig,'manifest.json':PREVIOUS}
        new = revision(src,second in ('p5k','p5l'))
        if build and not dest.exists():
            assert dest.resolve()==dest and not dest.exists()
            shutil.copytree(src,dest,symlinks=True)
            (dest/FILE).write_bytes(new)
            save(dest/'manifest.json',{**orig,FILE:sha(dest/FILE)})
        assert (dest/FILE).read_bytes()==new
        data = read(dest/'manifest.json')
        assert data=={**orig,FILE:sha(dest/FILE)} and data!=orig
        assert fast(dest)=={**data,'manifest.json':sha(dest/'manifest.json')}
        print(second,len(data),data[FILE],flush=True)
    for a,b in [('p5i','p5j'),('p5k','p5l')]:
        assert sha(RUN/a/'manifest.json')==sha(RUN/b/'manifest.json')


def stage():
    assert not sys.flags.optimize
    mod = STAGE/'engine/Modules'/TEST
    assert not (STAGE/'probe.json').exists() and mod.resolve()==mod
    assert fast(mod)=={**read(BASE/'module.json'),**read(RUN/'final/p5g/manifest.json')}
    inn19.SRC = RUN/'p5k'
    inn19.STAGE = STAGE
    assert (inn19.SRC/FILE).read_bytes()==revision(RUN/'final/p5g')
    shutil.copyfile(inn19.SRC/FILE,mod/FILE)
    inn19.main(observe=True)


if __name__=='__main__':
    assert sys.argv[1:] in ([],['--build'],['--stage'])
    verify('--build' in sys.argv)
    if '--stage' in sys.argv:
        stage()
