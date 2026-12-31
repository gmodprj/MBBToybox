"""Final contrast pass on four dark OSO lists. Only the load triggers change."""
from collections import Counter
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import campaign_release as R
from campaign_release import W, BK, CAND, WORK, sha, check, require, files, read

OUT = WORK/'slots-d'
COPY = WORK/'runtime/Modules/RTC_Surface_B1'
KEY = 'presentations.txt'
PIN = '70cbb1acb4ad5b207e53bb847ada33a9da09ec86879e12308e3240ead24e58d8'
EMPTY = 0xDEEBEE
SEL = 0xFFF0C8
GOLD = 0xFFDC82
MUTED = 0x4E3D2C
MARK = (1 << 56) + 19
RULES = {
    'oso_orderpatrol': (dict(op_tile_empty=10, op_tile_locked=10), 10, False),
    'oso_eximp': (dict(ei_f_none=3), 12, True),
    'oso_sets': (dict(fs_row=10), 10, True),
    'oso_presets': (dict(ps_row_empty=10, ps_row_bad=10), 10, True),
}


def pointer(symbol, y):
    # A non-interactive text overlay on the parchment margin, outside the button.
    return [[910,[MARK,symbol,16]], [921,[MARK,0x4B321D]], [729,[1,31]], [730,[1,y]], [926,[MARK,1]]]


def render(source):
    rows = W.read_lines(source/KEY)
    q = W.load_names(source)['qstr']
    arrow = q.index('qstr_rtc_u_gt')
    require(W.read_lines(source/'quick_strings.txt')[arrow+1].split()==['qstr_rtc_u_gt','>'],'arrow')
    symbol = (22 << 56) + arrow
    for name,(wanted,total,show_pointer) in RULES.items():
        line, = [j+1 for j,s in enumerate(rows) if s.startswith('prsnt_'+name+' ')]
        t = rows[line].split()
        ops,end = W.parse_block(t,1)
        require(end==len(t) and float(t[0])==-60 and
                all(MARK not in a for c,a in ops),name)
        out, counts, marks = [], Counter(), 0
        key = None
        for j,(code,a) in enumerate(ops):
            if code==910:
                key = q[a[1] & W.IDX_MASK].removeprefix('qstr_oso_') if a[1]>>56==22 else None
                origin = j
            if code==921 and a[1]==MUTED and key in wanted and j-origin<=12:
                counts[key]+=1
                a = [a[0], EMPTY]
            out.append([code,a])
            if code==921 and a[1]==SEL:
                require(ops[j-1][0]==31 and ops[j+1][0]==3 and
                        [op for op,_ in ops[origin+1:origin+4]]==[729,730,926],name)
                out[-1] = [code, [a[0], GOLD]]
                if show_pointer:
                    x,y = (ops[origin+k][1][1] for k in (1,2))
                    require(x in (237,500) and 100 <= y <= 600, (x,y))
                    out.extend(pointer(symbol,y))
                marks+=1
        require(counts==wanted and marks==total, (name,counts,marks))
        rows[line] = t[0]+'  '+' '.join(W.block_tokens(out))+' '
    return rows


def stage():
    original = read(BK/'after.json')
    require(R.lineage.digest(original)==PIN,'original module')
    txt = {k:v for k,v in original.items() if k.endswith('.txt') and '/' not in k}
    check(files(CAND), txt)
    require(OUT.resolve()==OUT, OUT)
    if not OUT.exists():
        shutil.copytree(CAND,OUT)
        W.write_lines(OUT/KEY,render(CAND))
    require(W.read_lines(OUT/KEY)==render(CAND),'different candidate')
    patch = {KEY:sha(OUT/KEY)}
    check(files(OUT),txt|patch)
    require(sum(a!=b for a,b in zip(W.read_lines(CAND/KEY),W.read_lines(OUT/KEY),strict=True))==4,'scope')
    return original, patch


def edge():
    first, patch = stage()
    check(read(BK/'final.json'), first|patch)
    folder = WORK/'slots-h'
    require(folder.resolve()==folder,folder)
    rows = W.read_lines(OUT/KEY)
    for name,(wanted,marks,_) in RULES.items():
        line, = [j+1 for j,s in enumerate(rows) if s.startswith('prsnt_'+name+' ')]
        t = rows[line].split()
        ops,end = W.parse_block(t,1)
        counts = Counter()
        colors = {0x18120C:0xB99B75, EMPTY:0x2C1C10, GOLD:0x610D04}
        for j,(code,a) in enumerate(ops):
            if code==921 and a[1] in colors:
                if a[1]==0x18120C:
                    require(ops[j-1]==[911,[a[0],247]] and ops[j+1]==[922,[a[0],216]],name)
                    ops[j+1][1][1]=80
                counts[a[1]]+=1
                a[1]=colors[a[1]]
        require(counts=={0x18120C:1, EMPTY:sum(wanted.values()), GOLD:marks} and end==len(t),
                (name,counts))
        rows[line] = t[0]+'  '+' '.join(W.block_tokens(ops))+' '
    if not folder.exists():
        shutil.copytree(OUT,folder)
        W.write_lines(folder/KEY,rows)
    require(W.read_lines(folder/KEY)==rows,'contrast candidate')
    update = {KEY:sha(folder/KEY)}
    check(files(folder),files(OUT)|update)
    return folder,update


def verify(contrast=False):
    import test_campaign_release as tests
    original, patch = stage()
    check(R.reproduce(), read(BK/'patch.json'))
    R.protected()
    tests.scope()
    folder, patch = edge() if contrast else (OUT,patch)
    require(tests.suites(folder)==15, 'test count')
    require((edge()==(folder,patch) if contrast else stage()==(original,patch)), 'candidate drift')
    R.save(WORK/('contrast-passed.json' if contrast else 'slots-passed.json'),patch)
    print('PASS slots 15 suites',patch)


def record_views():
    from test_campaign_release import warnings
    _, update = edge()
    check(read(WORK/'contrast-passed.json'),update)
    log = R.LOG.read_bytes()
    require(all(k in log for k in (br'EFFECT file=Modules\Campaign_QA', b'Launching game...',
                                  b'Closing log file')) and not any(k in log.upper() for k in
                                  (b'SCRIPT ERROR', b'ERROR:', b'EXCEPTION_ACCESS')), 'QA log')
    require(warnings(R.LOG)==warnings(BK/'logs/rgl_log.txt') and sha(R.QA/KEY)==update[KEY],'QA')
    R.protected()
    (BK/'views-h.log').write_bytes(log)
    R.save(WORK/'contrast-qa.json',update|{'log':sha(BK/'views-h.log')})


def install(contrast=False):
    from test_campaign_release import warnings
    R.idle()
    before, patch = stage()
    folder, manifest, tag, backup = OUT, BK/'final.json', 'slots', BK/'before-slots'/KEY
    if contrast:
        before = before|patch
        folder, patch = edge()
        manifest, tag, backup = BK/'contrast.json', 'contrast', BK/'before-edge'/KEY
        check(read(WORK/'contrast-qa.json'),patch|{'log':sha(BK/'views-h.log')})
    require(not manifest.exists(), 'already applied')
    check(read(WORK/(tag+'-passed.json')),patch)
    require(sha(backup)==before[KEY], 'backup')
    log = R.LOG.read_bytes()
    require(all(k in log for k in (br'EFFECT file=Modules\RTC_Surface_B1', b'Launching game...',
                                  b'Closing log file')) and not any(k in log.upper() for k in
                                  (b'SCRIPT ERROR', b'ERROR:', b'EXCEPTION_ACCESS')), 'trial log')
    compare = Counter()
    for line,count in warnings(R.LOG).items():
        compare[line.replace(COPY.name,R.LIVE)] += count
    check(dict(compare),dict(warnings(BK/'logs/rgl_log.txt')))
    check(files(COPY),before|patch)
    check(files(R.TARGET),before)
    R.protected()
    dest = R.TARGET/KEY
    R.idle()
    require(sha(dest)==before[KEY] and sha(folder/KEY)==patch[KEY] and
            dest.resolve()==dest and dest.stat().st_nlink==1, 'file drift')
    (BK/(tag+'.log')).write_bytes(log)
    try:
        shutil.copyfile(folder/KEY,dest)
        check(files(R.TARGET),before|patch)
        R.protected()
        R.save(manifest,before|patch)
    except BaseException:
        shutil.copyfile(backup,dest)
        require(sha(dest)==before[KEY],'rollback')
        raise
    print('Applied four lists, protected files intact',R.lineage.digest(before|patch))


if __name__=='__main__':
    require(__debug__,'assertions required')
    commands = {'stage':stage, 'verify':verify, 'install':install,
                'check-contrast':lambda:verify(True), 'record-views':record_views, 'apply-contrast':lambda:install(True)}
    require(len(sys.argv)==2 and sys.argv[1] in commands, ' | '.join(commands))
    commands[sys.argv[1]]()
