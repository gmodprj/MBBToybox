"""Check the two builds, P6 prefix, physical IDs, triggers, the disposable module and original profiles."""
from nation32_build import *
from wbfmt import TAG_SHIFT,IDX_MASK
import omcs_ranges as rg

def verify_registry(dst,cand):
    # Read back assembled records. Compare to the P6 faction table, not source offsets.
    s=read_lines(dst/'scripts.txt')
    def ops(n):
        return [sym(o,cand,KINDS) for o in parse_block(s[3+2*cand['script'].index(n)].split(),0)[0]]
    cells={}
    for line in ops('tx32_init'):
        if not line.startswith(('troop_set_slot trp_tx32_state ','troop_set_slot trp_tx32_rel ','troop_set_slot trp_tx32_ext ')):continue
        _,store,key,v=line.split()
        if key.isdecimal():cells[store,int(key)]=v
    ids=[cand['fac'].index(x['fac']) for x in D.NATIONS]+list(range(83,96))+list(range(105,111))
    assert len(set(ids))==32
    fac=read_lines(BASE/'factions.txt')
    troops=[]
    for k,f in enumerate(ids):
        if k>=13:
            base=100+64*k
            assert int(cells['trp_tx32_state',base])==f
            troops.extend(cells['trp_tx32_state',base+i] for i in (2,3,4))
            assert cells[E,760+k]==f'pt_dfes_tx{k}_a'
            for j,kind in enumerate(NF.PT_KIND):
                assert cand['pt'][539+(k-13)*6+j]==f'pt_nfr_tx{k}_{kind}'
        values=fac[3+2*f].split()
        for j,g in enumerate(ids):
            expected=D.KIN[k][j] if max(k,j)<13 else round(float(values[g])*100)
            assert int(cells[R,32*k+j])==expected,(k,j)
    assert len(set(troops))==57
    assert len({cells[E,i] for i in range(500,717)})==217
    assert 'assign :l14 -1' in ops('dpl_pool_day')
    assert 'call_script tx32_next_notice' in ops('nfr_tell')
    print('Registered factions 32, roles 217, initial relations 1024, reinforcement templates 114')

def verify():
    dst=W/'candidate'
    files=read(W/'candidate.json')
    assert files==read(W/'candidate-first.json')
    cand=load_names(dst)
    for k,ids in load_names(BASE).items():
        assert cand[k][:len(ids)]==ids,k
    assert len(cand['pt'])==653 and len(cand['trp'])==4779
    assert 'tx32_probe' not in cand['script']
    assert 'tx32_rows' not in cand['script'] and 'tx32_more' not in cand['script']
    verify_registry(dst,cand)
    assert 'tx32_probe' in load_names(MOD32)['script']
    for n in files:
        assert sha(dst/(n+'.txt'))==files[n],n
        if n not in ('menus','scripts'):assert sha(MOD32/(n+'.txt'))==files[n],n
    a=read_lines(dst/'scripts.txt');b=read_lines(MOD32/'scripts.txt')
    assert a[2:2+2*int(a[1])]==b[2:2+2*int(a[1])]
    cache={};blocks=0
    for f,j,n,k,opt in rg.lines_of(dst):
        if f not in files:continue
        if f not in cache:cache[f]=read_lines(dst/(f+'.txt'))
        line=cache[f][j].split()
        for l,r in rg.spans(k,line,opt):
            ins,e=parse_block(line,l);assert e==r
            blocks+=1
            for code,args in ins:
                for t in args:
                    typ={5:'trp',6:'fac',8:'pt',13:'script',21:'prsnt',22:'qstr'}.get(t>>TAG_SHIFT)
                    if typ:assert (t&IDX_MASK)<len(cand[typ]),(f,n,typ,t&IDX_MASK)
    print('P6 prefixes, clean candidate, repeat, engine fixture and references:',blocks)
    check(snapshot(),read(B/'profile.json'))
    print('protected files unchanged')
if __name__=='__main__':verify()
