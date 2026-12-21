"""Execute the compiled Xingtian field branches with simulated agents and distances."""
from spells19 import *

def scenario(mt,distances,gate,attack,power):
    slots={201:-1,202:-1,203:0,204:3,205:88}
    hits=[]
    def execute(seq):
        env=defaultdict(int)
        def loop(start,end):
            i=start
            while i<end:
                n,a=seq[i]
                i+=1
                if n in (12,4):
                    starts=[i]
                    depth=1
                    while depth:
                        x=seq[i][0]
                        i+=1
                        depth+=(x in (12,4))-(x==3)
                        if x==5 and depth==1:starts.append(i)
                    if n==12:
                        for j,distance in enumerate([0,*distances]):
                            if len(a)>1 and distance>a[2]:continue
                            env[a[0]]=j
                            loop(starts[0],i-1)
                    else:
                        for x,y in zip(starts,starts[1:]+[i]):
                            if loop(x,y-1):break
                    continue
                v=[env[k] if k>>56==17 else k-T if k>>56==5 else k for k in a]
                d=a[0]
                op=rev[n&0x3fffffff]
                ok=True
                if op=='eq':ok=v[0]==v[1]
                elif op=='ge':ok=v[0]>=v[1]
                elif op=='gt':ok=v[0]>v[1]
                elif op=='assign':env[d]=v[1]
                elif op=='agent_get_troop_id':env[d]=3590 if v[1]==0 else 45
                elif op=='agent_get_team':env[d]=int(v[1]>0)
                elif op=='agent_get_horse':env[d]=50 if v[1]==1 else -1
                elif op=='troop_get_type':env[d]=0
                elif op=='troop_set_slot':slots[v[1]]=v[2]
                elif op=='troop_get_slot':env[d]=slots[v[2]]
                elif op=='teams_are_enemies':ok=v[0]!=v[1]
                elif op=='val_add':env[d]+=v[1]
                elif op=='store_mul':env[d]=v[1]*v[2]
                elif op=='position_is_behind_position':ok=False
                elif op=='store_random_in_range':
                    env[d]=power if v[1] else gate if v[2]==200 else attack
                    assert v[1]<=env[d]<v[2]
                elif op=='agent_deliver_damage_to_agent':hits.append(tuple(v))
                elif op=='prop_instance_get_position':assert v[1]==88
                elif op=='prop_instance_animate_to_position':assert v[0]==88
                else:assert op in ('agent_is_non_player','agent_is_alive','agent_is_human','agent_get_position',
                    'agent_start_running_away','agent_stop_running_away','agent_set_animation','position_move_y',
                    'copy_position','agent_play_sound','play_sound_at_position','particle_system_burst','set_fixed_point_multiplier'),op
                if ok==bool(n&NEG):return False
            return True
        return loop(0,len(seq))
    for i in (701,702,702,702,702):
        _,c,r=parts(mt[i])
        if execute(c):execute(r)
    return hits,slots[203],slots[204]

def test(root):
    mt=rows(root,'mission_templates.txt')
    for dist,gate in [([],0),([5001],0),([4999],41)]:
        assert scenario(mt,dist,gate,30,40)==([],0,3)
    for damage in (40,199):
        assert scenario(mt,[4999],40,30,damage)==([(0,1,damage),(0,50,damage)],2,3)
    for damage in (70,349):
        assert scenario(mt,[3499,3501,100],60,29,damage)==([(0,1,damage),(0,50,damage),(0,3,damage)]*3,0,3)
    print('Xingtian no target, activation 40/41, 29/30, radius, horse, 3 waves and stop OK')
