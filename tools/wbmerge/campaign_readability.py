"""Keep both ends of long PCTF labels. Align PF's toggles and condition text."""
from pathlib import Path

import wbfmt as W
from pctf_guard_ui import clip, L, R, tagged
from supply_ptw import ROOT, require


def names(ops, q, extra):
    # Shorten only the visible string. Restore each register used by editing.
    prepared = []
    for code,a in ops:
        limits = extra.get(a[1],()) if code in (910,940) else ()
        for source,limit in limits:
            prepared.append([2320,[40+source,source]])
            prepared.extend([n,list(args)] for n,*args in clip(40+source,source,limit))
        prepared.append([code,a])
        for source,_ in limits:
            prepared.append([2320,[source,40+source]])
    ops = prepared
    result = []
    for i,(code,a) in enumerate(ops):
        if code != 4220:
            result.append([code,a])
            continue
        dest, source, start, limit = a
        old = clip(source,dest,limit)
        require(start==0 and limit>=9 and [(n,*args) for n,args in ops[i-4:i+5]]==old,
                'previous clipped label')
        # str_length in the parent guard has already checked length > limit.
        # Keep three suffix characters and budget two Korean positions for "...".
        result.extend([[4220,[56,source,0,limit-5]], [2121,[L(58),R(4),3]],
                       [4220,[57,source,L(58),3]], [2320,[dest,q]]])
    require(len(result)>len(ops),'no clipped labels')
    return result


def toggles(ops):
    count = [0,0,0]
    for i,(code,a) in enumerate(ops):
        if code!=729:
            continue
        if a==[0,451]:
            require(ops[i-4][0]==910 and ops[i-4][1][-1]==8,'PF name')
            ops[i-4][1][-1]=0
            a[1]=92
            count[0]+=1
        elif a==[0,481]:
            require(ops[i-1][0]==918,'PF checkbox')
            a[1]=382
            count[1]+=1
        elif a[1]==534:
            require(ops[i-3][1][-1]==ops[i-2][1][-1]==745,'PF condition')
            ops[i-3][1][-1]=ops[i-2][1][-1]=900
            a[1]=441
            count[2]+=1
    require(count==[31]*3, count)
    return ops


def apply(dst):
    d = Path(dst).absolute()
    paths = [d/'presentations.txt', d/'quick_strings.txt']
    require(d.is_relative_to(ROOT/'build/campaign') and d.name!='base'
            and 'modules' not in [s.lower() for s in d.parts]
            and all(p.resolve()==p and p.stat().st_nlink==1 for p in paths),d)
    pages,q = map(W.read_lines,paths)
    require(q[-1]=='' and int(q[0])==len(q)-2 and not any(
        s.startswith('qstr_pctf_abbr ') for s in q),'unexpected quick strings')
    index = tagged('qstr', int(q[0]))
    q[-1:] = ['qstr_pctf_abbr {!}{s56}...{s57}', '']
    q[0] = W.header_like(q[0],len(q)-2)
    labels = {'e_detail':[(1,11)],'p_info_used':[(5,12),(6,13)],
              'p_info_empty':[(5,12)],'t_page':[(6,9)]}
    columns = {tagged('qstr',i):labels[s.split()[0][10:]] for i,s in enumerate(q[1:-1])
               if s.split()[0] in {'qstr_pctf_'+n for n in labels}}
    require(len(columns)==4,'detail labels')
    for name in ('pctf_editor','pf_settings','pctf_main','pctf_check','pctf_settings','pctf_presets'):
        row, = [i+1 for i,s in enumerate(pages) if s.startswith('prsnt_'+name+' ')]
        tokens = pages[row].split()
        ops,end = W.parse_block(tokens,1)
        require(end==len(tokens) and float(tokens[0])==-60,name)
        result = toggles(ops) if name=='pf_settings' else names(ops,index,columns)
        pages[row] = tokens[0]+'  '+' '.join(W.block_tokens(result))+' '
    W.write_lines(paths[1],q)
    W.write_lines(paths[0],pages)
