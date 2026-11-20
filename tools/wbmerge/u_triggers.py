"""통합 결과에서 I에 없던(U에서 온) 트리거를 섹션별로 심볼 요약 출력."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wbfmt import read_lines, load_names, parse_block, TAG_NAMES, TAG_SHIFT, IDX_MASK

MERGED = sys.argv[1]
DI = r"E:\SteamLibrary\steamapps\common\MountBlade Warband\Modules\Prophesy of Pendor Immersive"
NM = load_names(MERGED)
OPN = {1: 'call_script', 2133: 'assign', 31: 'eq', 32: 'gt', 30: 'ge', 1107: 'mission_tpl_are_all_agents_spawned?', 12: 'try_for_agents', 4: 'try_begin',
       3: 'try_end', 1700: 'get_player_agent_no', 1702: 'agent_is_alive', 1704: 'agent_is_human', 71: 'key_clicked', 70: 'key_is_down', 2071: 'store_trigger_param_1',
       1730: 'agent_set_scripted_destination', 1750: 'agent_play_sound', 540: 'troop_slot_eq', 1106: 'display_message', 2370: 'party_get_slot?'}


def desc(line, nfloat):
    t = line.split(); fl = ' '.join(t[:nfloat]); p = nfloat; parts = []
    while p < len(t):
        ops, p = parse_block(t, p)
        s = []
        for opc, args in ops[:7]:
            a2 = []
            for a in args[:3]:
                tg = a >> TAG_SHIFT if a > 0 else 0
                if tg in TAG_NAMES and TAG_NAMES[tg] in NM and (a & IDX_MASK) < len(NM[TAG_NAMES[tg]]):
                    a2.append(NM[TAG_NAMES[tg]][a & IDX_MASK])
                elif tg == 17:
                    a2.append('L')
                else:
                    a2.append(str(a))
            s.append(f"{OPN.get(opc & 0xFFFFFFF, opc)}({','.join(a2)})")
        parts.append(f'[{len(ops)}] ' + ' '.join(s))
    return fl + ' :: ' + ' || '.join(parts)


def sections(d):
    L = read_lines(os.path.join(d, 'mission_templates.txt')); out = {}; i = 0
    while i < len(L):
        if L[i].startswith('mst_'):
            n = int(L[i + 3].split()[0])
            c, nt = (i + 3, int(L[i + 3].split()[1])) if n == 0 else (i + 3 + n, int(L[i + 3 + n].strip()))
            out[L[i].split()[0]] = [x.rstrip() for x in L[c + 1:c + 1 + nt]]; i = c + 1 + nt
        else:
            i += 1
    return out


SI, SM = sections(DI), sections(MERGED)
for name, trs in SM.items():
    iset = set(SI.get(name, []))
    new = [x for x in trs if x not in iset]
    if new:
        print(f'## {name}: I {len(SI.get(name, []))} -> 통합 {len(trs)} (U 유래 {len(new)})')
        for x in new:
            print('   ', desc(x, 3)[:260])
Si = [x.rstrip() for x in read_lines(os.path.join(DI, 'simple_triggers.txt'))]
Sm = [x.rstrip() for x in read_lines(os.path.join(MERGED, 'simple_triggers.txt'))]
print('## simple_triggers U 유래:')
for x in Sm[2:]:
    if x and x not in set(Si):
        print('   ', desc(x, 1)[:260])
