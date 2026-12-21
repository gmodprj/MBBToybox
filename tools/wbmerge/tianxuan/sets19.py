"""Find literal and indirect equipment lookups. No simulated set bonuses."""
from battle19 import *
from catalog import emit
import re
from collections import defaultdict
from port_items import OPC
def compare():
    seen=defaultdict(set)
    access=defaultdict(set)
    fields=defaultdict(set)
    sites=[]
    raw=defaultdict(set)
    query={OPC[x]:x for x in ['troop_has_item_equipped','agent_get_item_slot','troop_get_inventory_slot','agent_get_wielded_item','store_item_kind_count']}
    with zipfile.ZipFile(SOURCE,metadata_encoding='gb18030') as z:
        for f in ('scripts','mission_templates','triggers','simple_triggers','menus','conversation','presentations','item_kinds1'):
            owner=''
            for j,r in enumerate(records(z,f+'.txt'),1):
                if f=='scripts' and j>=3 and j%2:
                    owner=r.split()[0]
                    continue
                if r.strip().startswith(('mst_','prsnt_','dlga_','menu_','itm_')):owner=r.strip().split()[0]
                if not r.strip():continue
                loc=f+'#'+str(j)
                tags={int(v)-I for v in re.findall(r'(?<!\S)\d{18}(?!\S)',r) if I<=int(v)<I+1251}
                for k in tags:seen[k].add(loc)
                reads=[query[int(v)] for v in re.findall(r'(?<!\S)('+('|'.join(map(str,query)))+r') [23] ',r)]
                plain=set(map(int,re.findall(r'(?<!\S)(655|804|837)(?!\S)',r)))
                for k in plain:raw[k].add(loc)
                if not reads and not plain and not tags.intersection({655,804,837}):continue
                for k in tags:
                    if reads:access[k].add(loc)
                sites.append(dict(location=loc,owner=owner,lookup=sorted(set(reads)),items=sorted(tags),untagged=sorted(plain)))
    emit(RUN/'equipment-sites.csv',sites)
    emit(RUN/'equipment-refs.csv',[dict(item=k,target=k+3065,literal=sorted(seen[k]),lookup=sorted(access[k]),untyped=sorted(raw[k])) for k in range(1251)])
    print('sites',len(sites),'tagged',sum(bool(s) for s in seen.values()))
    for k in (655,804,837):print(k,len(seen[k]),sorted(access[k]),sorted(raw[k])[:10])
    print('multiple reads',Counter(r['owner'] for r in sites if 'agent_get_item_slot' in r['lookup']).most_common(12))
if __name__=='__main__':compare()
