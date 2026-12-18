"""Rebuild the checked F10 package from a local B4, face stage and compiled effect."""
from pathlib import Path
import csv
import hashlib
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rtc_surface
import test_rtc as t

if not __debug__:
    raise RuntimeError("Run without -O")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(path):
    return sha(path.read_bytes())


from wbfmt import parse_block, block_tokens
import rtc_terrain as land

base, c, effect, dest = map(Path, sys.argv[1:])
assert check(c/'manifest.csv') == '76d86a714b208ca5df6190f6895174eaf651082dc8f9beb34a1936923d3d0985'
assert check(effect) == 'ed726155294d2c60aa738592263c47fadae2c46f9e50277b20ea952caa7ec9c2'
for name, digest in rtc_surface.BASE.items():
    rtc_surface.verify(base.absolute() / name, digest)

R=t.R
names=t.load_names(str(base))
names['qstr'].append('qstr_rtc_probe')
m=t.H.Module(str(base),names)
_,cam=t.prsnt_ops(m,str(c),R.CAM)
run=cam[-61.]
ini=cam[-60.]


data={r['file']:(c/r['file']).read_bytes() for r in csv.DictReader((c/'manifest.csv').open())}
assert len(data)==8 and all(sha(data[r['file']])==r['hash'] for r in csv.DictReader((c/'manifest.csv').open()))
q='quick_strings.txt'
qs=data[q].splitlines()
for i,label in enumerate(['등고선','높이색']):
 for j,word in enumerate(['끔','켬']):
  key=f'qstr_rtc_area{i}_{j}'
  assert key not in names['qstr']
  names['qstr'].append(key)
  qs.append(f'{key} {{!}}{label}__{word}'.encode())
qs[0]=str(len(qs)-1).encode()
assert len(qs)-1==len(names['qstr'])
data[q]=b'\r\n'.join(qs)+b'\r\n'
m=t.H.Module(str(base),names)
def asm(ops):return t.H.assemble(ops,m,'toggle')
def loc(x,y,k=':l94',mode='position'):
 return [f'position_set_x 1 {x}',f'position_set_y 1 {y}',f'overlay_set_{mode} {k} 1']
def size(x,y):return loc(x,y,mode='size')
def style(i,player):
 return [f'agent_get_slot :l94 {player} {6853+i}','try_begin',f'agent_slot_eq {player} {6816+i} 1',
 'overlay_set_color :l94 200979',f'str_store_string 8 qstr_rtc_area{i}_1','else_try_begin',
 'overlay_set_color :l94 66567',f'str_store_string 8 qstr_rtc_area{i}_0','end_try',
 'val_add :l94 1','overlay_set_text :l94 8']
# Only mission-local player state. The F10 presentation is reconstructed on each entry.
assert len(ini)==1631 and len(run)==2525
assert not any(re.search(r'\b685[2-4]\b',s) for s in run+ini)
assert ini[131].endswith('qstr_rtc_key_lines 0') and ini[137].endswith('qstr_rtc_key_land_m 80')
start=['try_begin','agent_slot_eq :l91 6852 0']+ini[131:137]+['agent_set_slot :l91 6852 1','end_try']
# Preserve the approved legend and height labels. No B4 tile or contour point pools.
legend=[x.replace('position_set_x 1 16','position_set_x 1 394').replace(' 1 670',' 1 615') for x in ini[221:244]]
legend=[{'position_set_y 1 633':'position_set_y 1 588','position_set_y 1 614':'position_set_y 1 569'}.get(x,x) for x in legend]
for j in range(40):
 k=j//10; f=(j%10)/10
 col=sum(round(((land.INK[k]>>s)&255)*(1-f)+((land.INK[k+1]>>s)&255)*f)<<s for s in [0,8,16])
 legend+=['create_mesh_overlay :l94 247',f'overlay_set_color :l94 {col}',*size(310,210),*loc(498+round(j*5.5),564),'overlay_set_display :l94 0']
legend+=ini[289:302]
buttons=['try_begin','get_player_agent_no :l91','ge :l91 0','set_fixed_point_multiplier 1000']
event=cam[-62.]+['try_begin','get_player_agent_no :l91','ge :l91 0','agent_slot_eq :l91 6830 1','eq rtc_cam 1']
# Keep three controls in the strip between combat notifications and minimap.
assert run[44]=='assign :l32 reg0'
zones=['try_begin','eq :l32 1','assign :l32 0','end_try',
       'try_begin','eq rtc_dep 2','is_between :l2 630 749','is_between :l3 606 641','assign :l32 1','end_try']
for i,x in enumerate([398,514]):
 buttons+=['create_image_button_overlay :l94 247 247',f'agent_set_slot :l91 {6853+i} :l94',*size(5500,1750),*loc(x,606),
 'overlay_set_alpha :l94 238',f'create_text_overlay :l94 qstr_rtc_area{i}_0 65552',*size(800,800),*loc(x+55,613),
 'overlay_set_color :l94 16777215',*style(i,':l91')]
 # An engine button event toggles once. The run trigger only shields input over the buttons.
 event+=['try_begin',f'agent_slot_eq :l91 {6853+i} :l0',f'agent_get_slot :l95 :l91 {6816+i}','store_sub :l95 1 :l95',f'agent_set_slot :l91 {6816+i} :l95',*style(i,':l91'),'end_try']
 zones+=['try_begin',f'is_between :l2 {x-2} {x+112}','is_between :l3 604 643','assign :l32 4','end_try']
buttons+=['end_try'];event+=['end_try']
# Keep original operations byte-for-byte when changing ranges, including encoded mesh IDs.
prs=data['presentations.txt'].splitlines(True)
idx=next(i for i,x in enumerate(prs) if x.startswith(b'prsnt_rtc_cam '))+1
def read(i):
 row=prs[idx+i].decode().split();o,k=parse_block(row,1);assert k==len(row)
 return o
def emit(i,ops):
 head=prs[idx+i].split()[0];prs[idx+i]=head+b'  '+' '.join(block_tokens(ops)).encode()+b' \r\n'
load=read(0);tick=read(1)
assert m.sym(load)==ini and m.sym(tick)==run
# qstr creation by name is safe. Keep mesh numerics as the compiled presentation uses them.
# Same palette and type as the toggles. Move the GO_RECT guard and preserve the key name.
assert ini[532]=='create_game_button_overlay rtc_ui_go qstr_rtc_go'
go=['create_image_button_overlay rtc_ui_go 247 247','overlay_set_color rtc_ui_go 200979','overlay_set_alpha rtc_ui_go 238',
 *loc(5950,1750,'rtc_ui_go','size'),*loc(630,606,'rtc_ui_go'),
 'create_text_overlay :l94 qstr_rtc_go 65552','overlay_set_color :l94 16777215',*size(800,800),*loc(690,613)]
hidego=['try_begin','!eq rtc_dep 2','ge rtc_ui_go 0','store_add :l94 rtc_ui_go 1','overlay_set_display :l94 0','end_try']
emit(0,load[:131]+asm(start)+load[137:184]+load[186:189]+asm(legend)+load[302:532]+asm(go)+load[536:]+asm(buttons))
emit(2,asm(event))
show=['set_fixed_point_multiplier 100','assign :l31 0','assign :l32 0',*run[942:948],
 'agent_get_slot :l31 :l16 6816','agent_get_slot :l32 :l16 6817','store_mul :l44 :l32 2','val_add :l44 :l31','gt :l44 0',
 'val_mul :l44 100','agent_get_slot :l45 :l16 6819','val_mul :l45 100','agent_get_slot :l47 :l16 6820',
 'set_shader_param_float4 qstr_rtc_probe :l44 :l46 :l45 :l47','else_try_begin',run[950],'end_try']
show+=['try_begin','ge :l16 0','!agent_slot_eq :l16 6821 1','agent_get_slot :l49 :l16 6835',
 'overlay_set_display :l49 :l31','val_add :l49 1','try_for_range :l50 0 41','overlay_set_display :l49 :l32','val_add :l49 1','end_try',
 'agent_set_slot :l16 6836 0','try_begin','or:eq :l31 1','eq :l32 1','agent_set_slot :l16 6836 1',*run[963:973],
 'try_for_range :l75 0 3','store_add :l51 :l75 1','store_mul :l53 :l51 :l42','val_div :l53 4','val_add :l53 :l40',
 'store_div :l54 :l43 2','val_add :l54 :l41',*run[1452:1461],'position_set_z_to_ground_level 54','position_get_z :l62 54',*run[1462:1472],'or:gt 354 :l60','or:ge :l60 781','gt 544 :l61',*run[1472:1492],
 'else_try_begin',*run[1523:1529],'end_try','end_try','set_fixed_point_multiplier 1000']
assert run[1472]=='call_script rtc_zone_hit :l60 :l61 16'
assert run[1452].startswith('agent_get_slot :l76') and run[1528]=='end_try'
emit(1,asm(hidego)+tick[:45]+asm(zones)+tick[45:942]+asm(show)+tick[1547:])
data['presentations.txt']=b''.join(prs)
print('compiled UI',len(read(0)),len(read(1)),len(read(2)))


fx='mb_wse2_3_0.fxo'
data[fx] = effect.read_bytes()
dest.mkdir()
with (dest/'manifest.csv').open('x',newline='') as h:
 writer=csv.writer(h);writer.writerow(['file','hash'])
 for f,b in data.items():
  path=dest/f;path.parent.mkdir(exist_ok=True)
  path.write_bytes(b);writer.writerow([f,sha(b)])
assert check(dest/'manifest.csv') == rtc_surface.MANIFEST
print("Rebuilt safe", check(dest/'manifest.csv'))
