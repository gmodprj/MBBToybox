"""Interpret 419 and 420 as compiled, with boundary RNG and synthetic squads."""
from battle19 import *
from port_items import OPC
from catalog import emit
from collections import defaultdict
rev={v:k for k,v in OPC.items()}

def simulate(seq,boss,roll,dead=False):
    # Allies 0..24. Enemies 25..36 include player 25. Horse 37, casualty 38.
    hp=[50]*39
    mx=[100]*39
    mx[0]=1000
    mx[1]=999
    team=[0]*25+[1]*14
    log=[]
    env=defaultdict(int)
    def walk(start,end):
        i=start
        while i<end:
            x,args=seq[i]
            i+=1
            n=x&0x3fffffff
            if n in (4,12):
                branches=[i]
                depth=1
                while depth:
                    t=seq[i][0]
                    depth+=(t in (4,12))-(t==3)
                    i+=1
                    if t==5 and depth==1:branches.append(i)
                if n==12:
                    for agent in range(39):
                        env[args[0]]=agent
                        walk(branches[0],i-1)
                else:
                    for a,b in zip(branches,branches[1:]+[i]):
                        if walk(a,b-1):break
                continue
            op=rev[n]
            v=[env[k] if k>>56==17 else k-T if k>>56==5 else k for k in args]
            d=args[0]
            a=v[0]
            ok=True
            if op=='eq':ok=a==v[1]
            elif op=='ge':ok=a>=v[1]
            elif op=='gt':ok=a>v[1]
            elif op=='is_between':ok=v[1]<=a<v[2]
            elif op=='assign':env[d]=v[1]
            elif op=='agent_is_alive':ok=a!=38 and not (dead and a==0)
            elif op=='agent_is_non_player':ok=a!=25
            elif op=='agent_is_human':ok=a!=37
            elif op=='agent_get_troop_id':env[d]=boss+3385 if v[1]==0 else 1
            elif op=='agent_get_team':env[d]=team[v[1]]
            elif op=='teams_are_enemies':ok=a!=v[1]
            elif op=='agent_get_horse':env[d]=37 if v[1]==1 else -1
            elif op=='agent_slot_ge':ok=mx[a]>=v[2]
            elif op=='store_random_in_range':env[d]=roll
            elif op=='store_agent_hit_points':env[d]=hp[v[1]] if v[2] else hp[v[1]]*100//mx[v[1]]
            elif op=='val_add':env[d]+=v[1]
            elif op=='val_mul':env[d]*=v[1]
            elif op=='val_div':env[d]//=v[1]
            elif op=='val_min':env[d]=min(a,v[1])
            elif op=='display_message':pass
            elif op.startswith('agent_'):
                log.append((op[6:],*v))
                if op=='agent_set_team':team[a]=v[1]
                if op=='agent_set_max_hit_points':mx[a]=v[1]
                if op=='agent_set_hit_points':hp[a]=v[1] if v[2] else mx[a]*v[1]//100
            else:raise ValueError(op)
            if ok==bool(x&NEG):return False
        return True
    walk(0,len(seq))
    return log

def main(root,out):
    a=rows(root,'mission_templates.txt')
    spells=[parts(a[i])[2] for i in (703,704)]
    cases={203:('set_hit_points',50),206:('set_damage_modifier',25),210:('deliver_damage_to_agent',6),
           213:('set_team',3),216:('set_speed_modifier',20),221:('refill_ammo',25),
           204:('set_speed_modifier',12),208:('set_horse_speed_factor',25),
           212:('set_ranged_damage_modifier',12),214:('set_accuracy_modifier',12),
           215:('set_max_hit_points',5),218:('set_max_hit_points',25),
           219:('set_reload_speed_modifier',25),222:('set_max_hit_points',1)}
    evidence=[]
    for boss in range(202,224):
        limit={210:10,213:4,221:30}.get(boss,100)
        def run(roll,dead=False):return [item for s in spells for item in simulate(s,boss,roll,dead)]
        got=run(limit-1)
        assert not run(0,True)
        if boss not in cases:
            assert not got
            continue
        if limit<100:assert not run(limit)
        k,count=cases[boss]
        assert sum(item[0]==k for item in got)==count,(boss,k,count,got[:2])
        if boss==204:assert [r[1:] for r in got if r[0]=='set_horse_speed_factor']==[(j,70) for j in range(25,37)]
        if boss==215:assert [r[1] for r in got if r[0]==k]==[1,2,3,4,5]
        if boss==222:assert ('set_max_hit_points',37,150,1) in got
        if boss==218:assert ('set_max_hit_points',2,120,1) in got and ('set_hit_points',2,50,0) in got
        if boss==213:assert sum(r[0]=='force_rethink' for r in got)==3
        evidence.append(dict(boss=boss,roll=limit-1,actions=got))
    assert len(evidence)==14
    emit(out/'spells.csv',evidence)
    print('14 field effects, dead/bystander controls and 3 RNG thresholds OK')
