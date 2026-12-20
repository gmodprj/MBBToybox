"""A layout inside the existing RTC camera and settings presentations."""
from rtc_intra import (R, U, S, K, E, iff, q, sub, get, put, loop, name, EDIT, SNAP,
                       FLOOR, TO_N, JOIN, RES, REV, REF, UNIT, TEXT)

PANEL, SOURCE, TARGET, BUTTONS, LOCK, CARD, CT, CARD_MASK, ORIG = range(18012,18021)
TEXT.update({'pct':'{reg3}%', 'num':'{reg4}명', 'title':'{reg1}번 {s5}',
             'summary':'{reg1}번 / {s5} / {reg2}명', 'mininfo':'최소 {reg5}명 / 증원 제외',
             'cardmerge':'부대 합치기', 'cardsplit':'부대 나누기', 'required':'양쪽에 최소 {reg5}명씩 필요합니다.',
             'into':'{reg1}번 부대로', 'groups':'{reg1}개 부대 / {reg2}명', 'chosen':'선택한 조 합치기',
             'assigned':'{reg1}명 / {reg2}명 이상 필요'})
# 390..750, 84..260 (same bounds as the existing panel).
BT=[(461,201,88,'inside'),(554,201,52,'prev'),(683,201,55,'next'),
    (402,169,58,'u_mpct'),(464,169,49,'u_m10'),(517,169,44,'u_m1'),
    (640,169,45,'u_p1'),(689,169,49,'u_p10'),
    (402,92,164,'cancel'),(572,92,166,'confirm')]
LABELS=[(570,235),(429,206),(645,206),(600,174),(570,145),(570,122)]
END=1+2*len(BT)+len(LABELS)


def ov(i):
    return [*get(':l40',PANEL), f'val_add :l40 {i}']


def label(i,key):
    return [*ov(i),f'str_store_string 7 {key}','overlay_set_text :l40 7']


def txt(i,key):
    return label(1+2*len(BT)+i,key)


def initial(white):
    def at(x,y,w,h):
        return [f'position_set_x 1 {w}',f'position_set_y 1 {h}','overlay_set_size :l26 1',
                f'position_set_x 1 {x}',f'position_set_y 1 {y}','overlay_set_position :l26 1',
                'overlay_set_display :l26 0']
    def plate(x,y,w,h,ink):
        return [f'create_mesh_overlay :l26 {white}',f'overlay_set_color :l26 {ink}',
                'overlay_set_alpha :l26 245',*at(x,y,w*50,h*50)]
    def text(x,y,k,size=730):
        return [f'create_text_overlay :l26 {k} {R.TF_CENTER | R.TF_OUTLINE}',
                f'overlay_set_color :l26 {R.HINT_INK}',*at(x,y,size,size)]
    return iff(*S.ME,*S.on(':l29'),'set_fixed_point_multiplier 1000',*put(EDIT,0),
        *plate(390,84,360,176,0x010505),*put(PANEL,':l26'),
        *[o for x,y,w,k in BT for o in (*plate(x,y,w,27,0x091719),
             *text(x+w//2,y+5,q(k) if k in TEXT else R.Q[k]))],
        *[o for x,y in LABELS for o in text(x,y,q('dest'))])


def zone(ops):
    return [*ops,*iff(*S.ME,*get(':l10',EDIT),'gt :l10 0','assign reg0 40',
        *[o for i,(x,y,w,_) in enumerate(BT) for o in iff(*(['eq :l10 1'] if i<8 else []),
           f'is_between :l0 {x} {x+w}',f'is_between :l1 {y} {y+27}',f'assign reg0 {41+i}')])]


def amount():
    return [*get(':l20',SNAP),*get(':l21',S.S_MODE),*get(':l22',S.S_PCT),
            *get(':l23',S.S_NUM),*get(':l24',FLOOR),*get(':l25',S.S_DST),
            *iff('eq :l21 0',*S.part(':l23',':l20',':l22')),
            'store_sub :l26 :l20 :l23','assign :l27 0',
            *iff('ge :l26 :l24','ge :l23 :l24','assign :l27 1')]


def show():
    return ['store_script_param_1 :l0','store_script_param_2 :l1',*iff(*S.ME,
        *get(':l7',EDIT),'set_fixed_point_multiplier 1000',*get(':l10',SOURCE),
        *get(':l11',TARGET),*amount(),'assign :l32 1',*iff('!eq :l7 1','assign :l32 0'),
        f'try_for_range :l41 0 {END}',*ov(':l41'),'assign :l42 1',
        *iff('eq :l32 0','or:is_between :l41 1 17','is_between :l41 22 25','assign :l42 0'),
        'overlay_set_display :l40 :l42','end_try',
        *[o for i in range(len(BT)) for o in (*ov(1+i*2),f'assign :l43 {0x023025 if i==9 else 0x091719}',
            *iff(f'eq :l1 {41+i}',f'assign :l43 {U.HOVER_INK}'), 'overlay_set_color :l40 :l43')],
        *label(20,q('confirm')),'try_begin','eq :l7 1',
        *name(':l11'),'store_add reg1 :l10 1','assign reg2 :l20','assign reg5 :l24',
        f'str_store_string 4 {R.Q["c_ga"]}',*ov(21),*S.fit(5,':l40',338,220),
        *txt(0,q('split')),*txt(1,q('dest')),'assign reg1 :l25',*txt(2,q('target')),
        'assign reg3 :l22','assign reg4 :l23','try_begin','eq :l21 0',
        *txt(3,q('pct')),*label(8,R.Q['u_mpct']),E,*txt(3,q('num')),*label(8,R.Q['u_mnum']),'end_try',
        'store_add reg1 :l10 1','assign reg2 :l26','assign reg3 :l25',*txt(4,q('balance')),
        'try_begin','eq :l27 0','store_mul reg6 :l24 2',
        'try_begin','gt reg6 :l20',*txt(5,q('minimum')),E,*txt(5,q('required')),'end_try',
        *ov(19),'overlay_set_color :l40 1315860',
        E,*txt(5,q('wait')),'end_try',
        E,'eq :l7 2',*name(':l11'),'store_add reg1 :l10 1',*txt(0,q('title')),
        *get('reg1',JOIN),'assign reg2 :l20',*txt(4,q('sum')),*txt(5,q('release')),*label(20,q('merge')),
        E,'eq :l7 3',*txt(0,q('cardmerge')),*get('reg1',JOIN),'assign reg2 :l20',
        *txt(4,q('groups')),*txt(5,q('warning')),*label(20,q('merge')),
        E,*txt(0,q('cardsplit')),'assign reg1 :l25',*txt(4,q('into')),*txt(5,q('warning')),'end_try')]


def close():
    return [*put(EDIT,0),*put(S.S_W,0),*put(S.S_DIRTY,1),*put(U.S_DIRTY,1),
            f'try_for_range :l41 0 {END}',*ov(':l41'),'overlay_set_display :l40 0','end_try']


def open_win(mode):
    return [*put(EDIT,mode),*put(U.S_TIP,0),*put(S.S_W,1),*put(S.S_VIS,0),
            f'try_for_range :l41 {S.O_WIN} {S.O_END}',*S.ov(R,':l41'),'overlay_set_display :l40 0','end_try',
            *S.ov(R,0),'overlay_set_display :l40 0','assign rtc_ldn 0']


def selection():
    return ['assign rtc_mkf -1','call_script rtc_count :l0',
            'call_script rtc_ri_selected','assign :l10 reg1','assign :l11 reg2','assign :l12 reg3',
            'assign :l13 reg4','assign :l14 reg5','assign :l15 reg0']


def snapshot():
    return [*put(SOURCE,':l10'),*put(TARGET,':l11'),*put(SNAP,':l12'),*put(REV,':l14'),*put(JOIN,':l15')]


def card_info():
    return [*R.sel_mask(':l0',':l47'),'assign :l48 0','assign :l49 0','assign :l50 0',
        *[o for k in range(9) for o in iff(f'store_and :l51 :l47 {1<<k}','gt :l51 0',
            f'gt rtc_fn{k} 0','val_add :l48 1', f'val_add :l49 rtc_fn{k}')],
        *loop(':l51',':l52','agent_get_slot :l53 :l9 :l52','gt :l53 0','val_sub :l53 1',
             *K.rd(':l54',':l52',1),f'ge :l54 {UNIT}',*S.bit(':l55',':l53',':l56'),
             'store_and :l55 :l55 :l47','gt :l55 0','assign :l50 1')]


def destination():
    return ['store_sub :l33 :l25 1',*S.bit(':l34',':l33',':l35'),*get(':l36',S.S_RSV),
            'store_and :l34 :l34 :l36',*S.men(':l37',':l33',':l38'),
            'assign :l39 0',*iff('or:eq :l33 :l10','or:eq :l34 0','gt :l37 0','assign :l39 1')]


def click():
    # Z41 internal, 42/43 destination, 44 unit, 45..48 amount, 49 cancel, 50 commit.
    begin=[*selection(),'try_begin','eq :l1 30','eq :l15 1','!troop_is_hero :l13',
          *snapshot(),'call_script rtc_ri_floor',*put(FLOOR,'reg0'),
          'store_add :l25 :l10 1',*put(S.S_DST,':l25'),*put(S.S_MODE,0),*put(S.S_PCT,50),
          *put(S.S_NUM,1),*destination(),*put(TO_N,':l37'),*get(':l46',S.S_RSV),*put(RES,':l46'),*open_win(1),
          E,'eq :l1 31','ge :l15 2',*snapshot(),*open_win(2),
          E,'eq :l1 31','eq :l15 0',*card_info(),'ge :l48 2','eq :l50 1',
          *put(JOIN,':l48'),*put(SNAP,':l49'),*put(CARD_MASK,':l47'),*open_win(3),
          E,'eq :l1 31','!eq :l15 0',f'display_message {q("invalid")}',
          E,'eq :l1 30','!eq :l15 0',f'display_message {R.Q["u_single"]}',
          E,'call_script rtc_ri_legacy :l0 :l1','end_try']
    adjust=['try_begin','eq :l1 41','store_add :l25 :l10 1',
         E,'is_between :l1 42 44','assign :l30 1',*iff('eq :l1 42','assign :l30 8'),
         'assign :l31 0','try_for_range :l32 0 9','eq :l31 0','val_add :l25 :l30',
         *iff('gt :l25 9','val_sub :l25 9'),*destination(),'eq :l39 1','assign :l31 1','end_try',
         E,'eq :l1 44','store_sub :l21 1 :l21',*put(S.S_MODE,':l21'),
         E,'is_between :l1 45 49',*S.chain(':l1',range(45,49),lambda k:[f'assign :l31 {S.STEP[k-45]}']),
         'try_begin','eq :l21 0','val_add :l22 :l31','val_clamp :l22 1 100',*put(S.S_PCT,':l22'),
         E,'val_add :l23 :l31','val_min :l23 :l20','val_max :l23 1','end_try','end_try',
         *put(S.S_NUM,':l23'),*put(S.S_DST,':l25'),*destination(),*put(TO_N,':l37')]
    commit=[*selection(),'assign :l19 0',
        'try_begin','is_between :l7 1 3',f'agent_slot_eq :l9 {SOURCE} :l10',
        f'agent_slot_eq :l9 {TARGET} :l11', f'agent_slot_eq :l9 {SNAP} :l12',
        f'agent_slot_eq :l9 {JOIN} :l15',f'agent_slot_eq :l9 {REV} :l14',
        'try_begin','eq :l7 1',*destination(),'eq :l39 1',f'agent_slot_eq :l9 {TO_N} :l37',
        f'agent_slot_eq :l9 {RES} :l36','call_script rtc_ri_floor','eq reg0 :l24',
        'call_script rtc_ri_split :l0 :l10 :l11 :l23 :l33 :l24','gt reg0 0','assign :l19 1',
        E,'eq :l7 2','call_script rtc_ri_merge :l0','assign :l19 1','end_try',
        E,'ge :l7 3',*card_info(),f'agent_slot_eq :l9 {CARD_MASK} :l47',
        f'agent_slot_eq :l9 {SNAP} :l49','assign :l19 1',
        'try_begin','eq :l7 3','call_script rtc_un_merge :l0 :l47',
        E,*get(':l46',ORIG),*put(S.S_W,':l46'),*put(LOCK,1),'call_script rtc_ri_legacy :l0 50',*put(LOCK,0),'end_try',
        'end_try',*iff('eq :l19 0',f'display_message {q("changed")}'),*close()]
    return ['store_script_param_1 :l0','store_script_param_2 :l1',*iff(*S.ME,*get(':l7',EDIT),
        'try_begin','eq :l7 0',*begin,E,'eq :l1 49',*close(),
        E,*amount(),*get(':l10',SOURCE),
        'try_begin','eq :l1 50','try_begin','eq :l7 1','eq :l27 0',f'display_message {q("limit")}',
        E,*commit,'end_try',E,'eq :l7 1',*adjust,'end_try','end_try')]


def ui(mod,new):
    def orig(n):
        return mod.sym(mod.scripts()[n][2])
    legacy=orig('rtc_un_click')
    draw=orig('rtc_un_draw')
    for seq in (legacy,draw):
        sub(seq,S.split_scope(R),['assign :l80 0',*iff('eq :l18 1','call_script rtc_ri_selected',
             'assign :l80 -1',*iff('eq reg0 1','assign :l80 reg4',*iff('troop_is_hero :l80','assign :l80 -2')))])
    call='call_script rtc_un_split :l0 :l21 :l22 :l35 :l36 :l39'
    sub(legacy,call,[*card_info(),'try_begin','eq :l50 1',f'agent_slot_eq :l9 {LOCK} 0',
         *put(CARD_MASK,':l47'),*put(SNAP,':l49'),*get(':l46',S.S_W),*put(ORIG,':l46'),
         *open_win(4),'assign reg0 0',E,call,'end_try'])
    sub(legacy,'display_message qstr_rtc_u_none',[*iff(f'agent_slot_eq :l9 {EDIT} 0','display_message qstr_rtc_u_none')])
    sub(draw,'ge :l22 1',['or:gt :l80 0','ge :l22 1'])
    sub(draw,['ge :l20 2','eq :l18 0','assign :l5 16777215'],
        ['try_begin','eq :l18 1','call_script rtc_ri_selected','ge reg0 2','assign :l5 16777215',
         E,'eq :l18 0','ge :l20 2','assign :l5 16777215','end_try'])
    new.update(rtc_ri_legacy=legacy,rtc_ri_base_draw=draw,rtc_ri_panel=show())
    draw=['store_script_param_1 :l0','store_script_param_2 :l1',*iff(*S.ME,
          'try_begin',f'agent_slot_eq :l9 {EDIT} 0','call_script rtc_ri_base_draw :l0 :l1',
          E,'call_script rtc_ri_panel :l0 :l1','end_try')]
    def run(ops):
        i=ops.index('call_script rtc_ui_zone :l2 :l3')
        ops[i:i]=iff(*S.ME,'key_clicked 1',f'!agent_slot_eq :l9 {EDIT} 0',*close())
        return ops
    from pathlib import Path
    meshes=[x.split()[0] for x in (Path(mod.d)/'meshes.txt').read_bytes().splitlines() if x.startswith(b'mesh_')]
    screens={(R.CAM,-60):lambda ops:ops+initial(meshes.index(b'mesh_white_plane')),(R.CAM,-61):run}
    screens.update(settings(new))
    return dict(rtc_un_click=click(),rtc_un_draw=draw,rtc_ui_zone=zone(orig('rtc_ui_zone'))),screens

# Reuse the formation editor's temporary decoy slots only while that editor
# is closed.  Nothing is written to the actual troop's saved formation.
TMP=R.DECOY_TRP
VAL,HEAD,INPUT,PREVIEW=range(1504,1508)


def read(v,k):
    return f'troop_get_slot {v} {TMP} {k}'


def save(k,v):
    return f'troop_set_slot {TMP} {k} {v}'


def cfg_preview():
    return [read(':l60',VAL),read(':l61',PREVIEW),
        'try_begin','is_between :l60 1 10000','store_div reg2 200 :l60',
        'try_begin','ge reg2 2',f'str_store_string 6 {q("max")}',
        E,f'str_store_string 6 {q("unable")}','end_try',E,f'str_store_string 6 {q("range")}','end_try',
        'overlay_set_text :l61 6']


def settings(new):
    def place(x,y):
        return [f'position_set_x 1 {x}',f'position_set_y 1 {y}','overlay_set_position reg20 1']
    def text(k,x,y,sz=850):
        return [f'create_text_overlay reg20 {q(k)} {R.TF_CENTER}',*R.U.size(sz),*place(x,y)]
    def btn(k,x,y,w):
        return [f'create_game_button_overlay reg20 {q(k) if k in TEXT else R.Q[k]}',
            f'position_set_x 1 {w}','position_set_y 1 38','overlay_set_size reg20 1',*place(x,y)]
    panel=[*text('min',500,565,1100),*text('common',500,486,950),
        *text('max',500,315),save(PREVIEW,'reg20'),*text('config',500,260),
        *btn('u_m10',250,390,85),save(HEAD,'reg20'),*btn('u_m1',349,390,85),
        *btn('u_p1',651,390,85),*btn('u_p10',750,390,85),
        *btn('cancel',388,155,150),*btn('apply',612,155,150),
        'create_number_box_overlay reg20 1 10000',save(INPUT,'reg20'),*place(460,391),
        read(':l7',VAL),'overlay_set_val reg20 :l7',*cfg_preview()]
    def load(ops):
        i=ops.index('store_and :l88 rtc_fl 8')
        return [*ops[:i],'try_begin','eq rtc_ui_dr 6','party_is_active p_main_party',*panel,E,*ops[i:],
            *iff('eq rtc_ui_dr 4','eq :l88 0','party_is_active p_main_party',
                 *btn('min',560,225,260),save(HEAD,'reg20')),'end_try']
    leave=['assign rtc_ui_dr 4',f'start_presentation {R.SET}']
    def run(ops):
        return ['try_begin','eq rtc_ui_dr 6',*iff('key_clicked 1',*leave),E,*ops,'end_try']
    def event(ops):
        i=ops.index('dict_save_json :l90 qstr_rtc_cfg')
        ops[i:i]=[f'dict_set_int :l90 {q("default")} 1']
        j=ops.index('dict_load_file_json :l91 qstr_rtc_cfg',i)+1
        ops[j:j]=[f'dict_get_int :l55 :l91 {q("default")} -1','eq :l55 1']
        return [*ops[:2],read(':l20',HEAD),'store_sub :l21 :l0 :l20','try_begin',
            'eq rtc_ui_dr 4','eq :l21 0','party_is_active p_main_party','store_and :l22 rtc_fl 8','eq :l22 0',
            'call_script rtc_ri_floor',save(VAL,'reg0'),'assign rtc_ui_dr 6',f'start_presentation {R.SET}',
            E,'eq rtc_ui_dr 6',read(':l22',VAL),read(':l23',INPUT),
            'try_begin','eq :l0 :l23',save(VAL,':l1'),*cfg_preview(),
            E,'is_between :l21 0 4',*S.chain(':l21',range(4),lambda k:[f'val_add :l22 {S.STEP[k]}']),
            'val_clamp :l22 1 10000',save(VAL,':l22'),'overlay_set_val :l23 :l22',*cfg_preview(),
            E,'eq :l21 4',*leave,
            E,'eq :l21 5','is_between :l22 1 10000',
            'call_script rtc_ri_save :l22','try_begin','eq reg0 1',*leave,
            E,'display_message qstr_rtc_cfgerr','end_try','end_try',
            E,*ops[2:],'end_try']
    return {(R.SET,-60):load,(R.SET,-61):run,(R.SET,-62):event}
