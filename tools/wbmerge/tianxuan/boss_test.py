"""Static 1.8 cross-check. Source files are parsed as data, never executed."""
from pathlib import Path
import sys,zipfile,csv
sys.path.insert(0,str(Path(__file__).resolve().parent))
from catalog import SOURCE,DIGEST,WORK,records,emit,sha
from folio import ph
from protect import BASE,MOD

def audit(z):
    def proof(k):
        with (WORK/'proof'/(k+'.csv')).open(encoding='utf-8-sig') as f:
            return {int(r['source']):r for r in csv.DictReader(f)}
    def parse(text):
        words=text.split()
        a,i=ph.parse_block(words,3)
        b,i=ph.parse_block(words,i)
        assert i==len(words)
        return a+b
    mt=records(z,'mission_templates.txt')
    tr=records(z,'triggers.txt')
    items,troops,pt=map(proof,['items','troops','party_templates'])
    for k in ['mission_templates.txt','triggers.txt']:
        assert sha(MOD/k)==sha(BASE/'module'/k)
    assert mt[371].startswith('mst_lead_charge ') and int(mt[378])==82
    hits={}
    H=5<<56
    F=4<<56
    X=2<<56
    for i in range(380,462):
        for x,a in parse(mt[i-1]):
            for v in a:
                if H+202<=v<=H+223:
                    hits.setdefault(v-H,set()).add(i)
    assert set.union(*hits.values())=={405,406,407,419,420,426}
    assert troops[204]['ko']=='한발' and 420 in hits[204]
    assert parse(mt[419])[20:22]==[[2093,[(17<<56)+3,70]],[1734,[(17<<56)+3,70]]]
    assert parse(mt[425])[0]==[31,[X+1260,701]]
    # The three references share tooltip lines. They are alternatives for one ID.
    scripts=records(z,'scripts.txt')
    assert scripts[264].strip()=='game_get_item_extra_text -1'
    text,_=ph.parse_block(scripts[265].split(),0)
    armor=[655,804,837]
    assert text[241:244]==[[31 | ((i<2)<<30),[17<<56,F+k]] for i,k in enumerate(armor)]
    assert text[246][0]==60 and text[250][0]==60
    for k in armor:
        assert items[k]['triggers']=='[]'
        assert not any(F+k in a for line in range(380,462) for _,a in parse(mt[line-1]))
    body=parse(mt[425])
    assert [a[-1] for x,a in body if x==1804]==[4,5,4,4,4,5]
    grants=[]
    for i in range(51,71):
        ops=parse(tr[i-1])
        if i<70:
            assert ops[0]==[2302,[(1<<56)+20,(8<<56)+i+8]]
            assert ops[2]==[(1<<31)+540,[H,i+121,(1<<56)+20]]
            start=ops.index([540,[H,i+121,1]])+1
            end=ops.index([2105,[X+1211,1]])
            assert start<end
            name=pt[i+8]['ko']
        else:
            assert ops[0]==[31,[X+1211,19]]
            name='19종 첫 격파'
            start,end=1,len(ops)
        for x,a in ops[start:end]:
            if x!=1530:continue
            assert a[0]==H and a[1]>>56==4
            r=items[a[1]-F]
            grants.append(dict(line=i,group=name,item=r['source'],target=r['target'],ko=r['ko'],modifier=a[2],p5e='지급 미연결'))
    print(len(grants),len({r['item'] for r in grants}))
    assert len(grants)==55 and sum(g['line']==70 for g in grants)==11
    assert len({g['item'] for g in grants})==52
    emit(WORK/'boss18-grants.csv',grants)
    emit(WORK/'boss18-references.csv',[dict(troop=i,ko=troops[i]['ko'],target=troops[i]['target'],lines=sorted(hits.get(i,[]))) for i in range(202,224)])
if __name__=='__main__':
    assert sha(SOURCE)==DIGEST
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:audit(z)
