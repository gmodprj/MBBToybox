"""B안 지면 표본과 점선. 전투 중 플레이어 에이전트의 임시 슬롯만 쓴다."""
import rtc_options as O

# 6800~6826 설정, 6830~6859 화면 상태, 6860~7284 지면. 병사 원은 7300부터.
INIT, ORIGIN, PROGRESS, COLOR, LINE, LEGEND, VISIBLE, LAST, NUM = 6830,6831,6832,6833,6834,6835,6836,6837,6844
SEGMENTS = 6845
LEVEL_X, LEVEL_Y = 6846, 6849  # 높이 표본 3개의 현재 투영 위치. 투영 불가 시 x=-1.
BASE, NX, NY, MAX_LINE = 6860,24,16,560
SIZE = (NX+1)*(NY+1)
INK = (0x446DA3,0x66999E,0x929E76,0xC39D54,0xD77830)
ELSE = 'else_try_begin'
S = O.SLOT


def init():
    # 전장에 유효한 본체가 나온 첫 틱. 대역으로 전환하기 전에 기준을 확정한다.
    return ['get_player_agent_no :l95','try_begin','ge :l95 0',f'agent_slot_eq :l95 {INIT} 0',
            'agent_is_alive :l95','set_fixed_point_multiplier 100','agent_get_position 54 :l95',
            'position_set_z_to_ground_level 54','position_get_z :l96 54',
            f'agent_set_slot :l95 {ORIGIN} :l96', f'agent_set_slot :l95 {INIT} 1',
            'dict_create :l97','try_begin','dict_load_file_json :l97 qstr_rtc_cfg','end_try',
            *O.read('volley',':l98',':l97'),'store_sub :l98 1 :l98',f'agent_set_slot :l95 {S["volley"]} :l98',
            'dict_free :l97','end_try']


def enabled(a):
    return [f'or:agent_slot_eq {a} {S["lines"]} 1', f'agent_slot_eq {a} {S["tint"]} 1']


def load(R, mesh):
    def pool(key,count,slot,shape,*style):
        return R.iff(f'agent_slot_eq :l91 {S[key]} 1', f'try_for_range :l93 0 {count}',
                     f'create_mesh_overlay :l94 {mesh[shape]}',*R.iff('eq :l93 0',f'agent_set_slot :l91 {slot} :l94'),
                     'overlay_set_display :l94 0',*style,'end_try')
    def put(x,y):
        return [f'position_set_x 1 {x}',f'position_set_y 1 {y}','overlay_set_position :l94 1']
    chips = [op for j,ink in enumerate(INK) for op in (
        f'create_mesh_overlay :l94 {mesh["mesh_white_plane"]}', f'overlay_set_color :l94 {ink}',
        'position_set_x 1 2050', 'position_set_y 1 210','overlay_set_size :l94 1',
        *put(129+j*62,609),'overlay_set_display :l94 0')]
    return ['try_begin','ge :l91 0', *enabled(':l91'), 'set_fixed_point_multiplier 1000',
            f'agent_set_slot :l91 {SEGMENTS} 0',f'agent_set_slot :l91 {VISIBLE} 0',f'agent_set_slot :l91 {PROGRESS} 0',
            f'agent_get_slot :l95 :l91 {S["opacity"]}','val_mul :l95 255','val_div :l95 100',
            *pool('tint',NX*NY,COLOR,'mesh_white_plane','overlay_set_alpha :l94 :l95'),
            *pool('lines',MAX_LINE,LINE,'mesh_white_dot','position_set_x 1 185','position_set_y 1 245',
                  'overlay_set_size :l94 1','overlay_set_color :l94 16439729','overlay_set_alpha :l94 230'),
            'try_begin', *O.on('legend',':l91'),
            f'agent_get_slot reg7 :l91 {S["step"]}',
            f'create_text_overlay :l94 qstr_rtc_linekey {R.TF_OUTLINE}',f'agent_set_slot :l91 {LEGEND} :l94',
            *R.U.color(R.HINT_INK,':l94'), *R.U.size(670,':l94'), *put(16,633),'overlay_set_display :l94 0',
            f'create_text_overlay :l94 qstr_rtc_landkey {R.TF_OUTLINE}', *R.U.color(R.HINT_INK,':l94'), *R.U.size(670,':l94'),
            *put(16,614),'overlay_set_display :l94 0',*chips,
            'try_for_range :l93 0 3', f'create_text_overlay :l94 qstr_rtc_level {R.TF_OUTLINE}',
            *R.iff('eq :l93 0',f'agent_set_slot :l91 {NUM} :l94'),
            *R.U.color(R.HINT_INK,':l94'), *R.U.size(720,':l94'), 'overlay_set_display :l94 0','end_try','end_try','end_try']


def fit_heights(R):
    """카메라가 멈춰도 움직이는 부대명·명령 번호를 먼저 보장한다. 화면 좌표만 비교한다."""
    return ['try_begin', *enabled(':l60'), *O.on('legend',':l60'), f'agent_slot_eq :l60 {VISIBLE} 1',
            f'agent_get_slot :l70 :l60 {NUM}', f'agent_get_slot :l71 :l60 {R.MK.COUNT}',
            'try_for_range :l72 0 3', f'store_add :l73 :l72 {LEVEL_X}', 'agent_get_slot :l74 :l60 :l73',
            'ge :l74 0', f'store_add :l73 :l72 {LEVEL_Y}', 'agent_get_slot :l75 :l60 :l73',
            'assign :l76 1', 'try_for_range :l77 0 :l71',
            'store_mul :l78 :l77 3', f'val_add :l78 {R.MK.RECTS}', 'agent_get_slot :l79 :l60 :l78',
            'val_add :l78 1', 'agent_get_slot :l80 :l60 :l78', 'val_sub :l80 :l75', 'val_abs :l80',
            f'!ge :l80 {R.LABEL_DY}', 'val_add :l78 1', 'agent_get_slot :l81 :l60 :l78',
            'val_sub :l79 :l74', 'val_abs :l79', 'val_add :l81 42', '!gt :l79 :l81',
            'assign :l76 0', 'end_try',
            'store_add :l73 :l70 :l72', 'overlay_set_display :l73 :l76', 'end_try', 'end_try']


def draw(R):
    # :l16 플레이어, :l40~44 경계·진행, :l46~49 기준·간격·오버레이, :l50~68 표본, :l69~79 선
    def read(dst,slot):
        return f'agent_get_slot :l{dst} :l16 {slot}'
    def grid(i):
        return [f'store_mod :l51 {i} 25',f'store_div :l52 {i} 25',
                'store_mul :l53 :l51 :l42','val_div :l53 24','val_add :l53 :l40',
                'store_mul :l54 :l52 :l43','val_div :l54 16','val_add :l54 :l41']
    def project(x,y,z):
        return ['set_fixed_point_multiplier 100','init_position 54',f'position_set_x 54 {x}',
                f'position_set_y 54 {y}',f'position_set_z 54 {z}','position_move_z 54 35 1',
                'position_transform_position_to_local 61 51 54','position_get_y :l59 61','gt :l59 100',
                'set_fixed_point_multiplier 1000','position_get_screen_projection 53 54',
                'position_get_x :l60 53','position_get_y :l61 53',
                'is_between :l60 22 978','is_between :l61 95 605',
                'call_script rtc_zone_hit :l60 :l61 16','eq reg0 0']
    def hide(slot,n):
        return [read(49,slot),'ge :l49 0',f'try_for_range :l50 0 {n}',
                'overlay_set_display :l49 0','val_add :l49 1','end_try']
    def toggle_legend():
        return ['try_begin',*O.on('legend'),read(49,LEGEND),
                'overlay_set_display :l49 :l31','val_add :l49 1',
                'try_for_range :l50 0 6','overlay_set_display :l49 :l32','val_add :l49 1','end_try','end_try']
    def sample(j):
        return [f'store_add :l56 :l55 {j}',f'agent_get_slot :l{62+j%25+2*(j//25)} :l16 :l56']
    # 표본을 끝까지 채운 다음 같은 카메라에서는 다시 그리지 않는다.
    camera=['rtc_px','rtc_py','rtc_pz','rtc_yaw','rtc_pitch','rtc_dep','rtc_fl']
    invalidate=[op for i,k in enumerate(camera) for op in
                R.iff(f'!agent_slot_eq :l16 {LAST+i} {k}',f'agent_set_slot :l16 {LAST+i} {k}','assign :l36 1')]
    colors=[x for i,limit in enumerate((-1000,0,1000,2000)) for x in
            ([ELSE] if i else [])+[f'!ge :l66 {limit}',f'assign :l67 {INK[i]}']]
    paint=['try_begin','eq :l32 1','store_div :l67 :l42 48','val_add :l67 :l53',
           'store_div :l68 :l43 32','val_add :l68 :l54',*project(':l67',':l68',':l95'),
           'store_sub :l66 :l95 :l46','try_begin',*colors,ELSE,f'assign :l67 {INK[-1]}','end_try',
           'overlay_set_color :l48 :l67',
           # 원근 거리에 비례한 작은 면. 글자와 카드 위에 넓은 띠를 남기지 않는다.
           'store_mul :l67 :l42 20','val_div :l67 :l59','val_clamp :l67 3 26',
           'store_mul :l68 :l43 28','val_div :l68 :l59','val_clamp :l68 3 26',
           'store_mul :l69 :l67 50','position_set_x 1 :l69','store_mul :l69 :l68 50','position_set_y 1 :l69',
           'overlay_set_size :l48 1','val_div :l67 2','val_div :l68 2','val_sub :l60 :l67','val_sub :l61 :l68',
           'position_set_x 1 :l60','position_set_y 1 :l61','overlay_set_position :l48 1','overlay_set_display :l48 1',
           ELSE,'eq :l32 1','overlay_set_display :l48 0','end_try','val_add :l48 1']
    # 한 셀의 네 모서리를 반시계 방향으로 돈다. 같은 높이의 두 교점을 한 선분으로 묶고
    # 교점이 네 개면 중심이 남서 꼭짓점과 같은 쪽인지로 연결할 쌍을 결정한다.
    # 최초 한 번 각 셀의 높이 구간 수를 합산해, 먼 구역까지 같은 비율로 점을 배분한다.
    limits=['assign :l69 :l62','assign :l70 :l62',
            *[op for j in (63,64,65) for op in (f'val_min :l69 :l{j}',f'val_max :l70 :l{j}')],
            *[op for j in (69,70) for op in (f'val_sub :l{j} :l46','try_begin',f'gt 0 :l{j}',
                f'val_sub :l{j} :l47',f'val_add :l{j} 1','end_try',f'val_div :l{j} :l47')]]
    cells=['try_for_range :l50 0 400',*grid(':l50'),'!eq :l51 24',f'store_add :l55 :l50 {BASE}',
           *sample(0),*sample(1),*sample(25),*sample(26)]
    budget=['try_begin','eq :l31 1',read(90,SEGMENTS),
            *R.iff('eq :l90 0',*cells,*limits,'val_add :l90 :l70','val_sub :l90 :l69','end_try',
                   'val_max :l90 1',f'agent_set_slot :l16 {SEGMENTS} :l90'),
            'assign :l91 0','assign :l92 0','end_try']
    def crossing(a,b,fixed,vertical):
        # 세로 모서리는 남→북, 가로 모서리는 서→동으로 보간한다. 낮은 쪽을 열어 중복을 막는다.
        return ['try_begin',f'store_sub :l75 :l{a} :l74',f'store_sub :l76 :l{b} :l74',
                'or:gt 0 :l75','gt 0 :l76','or:ge :l75 0','ge :l76 0',
                'val_sub :l75 :l76',f'store_sub :l76 :l{a} :l74',
                'val_mul :l76 '+(':l72' if vertical else ':l71'),'val_div :l76 :l75',
                'assign :l75 '+fixed, 'try_begin',
                *[op for n in range(4) for op in (([ELSE] if n else [])+
                    [f'eq :l77 {n}',f'assign :l{80+n*2} '+(':l75' if vertical else ':l76'),
                     f'assign :l{81+n*2} '+(':l76' if vertical else ':l75')])],
                'end_try','val_add :l77 1','end_try']
    edge=['try_begin','eq :l31 1',*limits,'gt :l70 :l69',
          'store_add :l71 :l51 1','val_mul :l71 :l42','val_div :l71 24','val_add :l71 :l40','val_sub :l71 :l53',
          'store_add :l72 :l52 1','val_mul :l72 :l43','val_div :l72 16','val_add :l72 :l41','val_sub :l72 :l54',
          'try_for_range :l73 :l69 :l70','store_add :l74 :l73 1','val_mul :l74 :l47','val_add :l74 :l46',
          'assign :l77 0',*crossing(62,63,'0',False),*crossing(63,65,':l71',True),
          *crossing(64,65,':l72',False),*crossing(62,64,'0',True),
          'ge :l77 2','val_div :l77 2',
          'try_begin','eq :l77 2','assign :l75 0','assign :l76 0',
          *R.iff('ge :l62 :l74','assign :l75 1'),*R.iff('ge :l95 :l74','assign :l76 1'),
          '!eq :l75 :l76','assign :l75 :l82','assign :l76 :l83','assign :l82 :l86','assign :l83 :l87',
          'assign :l86 :l75','assign :l87 :l76','end_try',
          'val_add :l91 1',f'store_mul :l93 :l91 {MAX_LINE}','val_div :l93 :l90',
          'store_sub :l94 :l93 :l92','assign :l92 :l93','val_min :l94 8',
          'try_for_range :l79 0 :l94','store_mod :l96 :l79 :l77',
          *R.iff('eq :l96 1','assign :l88 :l84','assign :l89 :l85','assign :l97 :l86','assign :l98 :l87'),
          *R.iff('eq :l96 0','assign :l88 :l80','assign :l89 :l81','assign :l97 :l82','assign :l98 :l83'),
          'store_mul :l75 :l79 2','val_add :l75 1','store_mul :l76 :l94 2',
          *[op for j in (0,1) for op in (f'val_sub :l{97+j} :l{88+j}',f'val_mul :l{97+j} :l75',
              f'val_div :l{97+j} :l76',f'val_add :l{97+j} :l{88+j}',f'val_add :l{97+j} :l{53+j}')],
          *project(':l97',':l98',':l74'),'!ge :l49 :l78',
          'overlay_set_position :l49 53','overlay_set_display :l49 1','val_add :l49 1','end_try','end_try','end_try']
    heights=['try_begin', *O.on('legend'), 'or:eq :l51 6','or:eq :l51 12','eq :l51 18',
             'eq :l52 8','store_div :l75 :l51 6','val_sub :l75 1',read(76,NUM),'val_add :l76 :l75',
             'overlay_set_display :l76 0', f'store_add :l77 :l75 {LEVEL_X}', 'agent_set_slot :l16 :l77 -1',
             *project(':l53',':l54',':l62'),
             'agent_set_slot :l16 :l77 :l60', f'store_add :l77 :l75 {LEVEL_Y}', 'agent_set_slot :l16 :l77 :l61',
             'store_sub reg7 :l62 :l46',*R.iff('gt 0 reg7','val_sub reg7 99'),'val_div reg7 100','try_begin','gt reg7 0',
             'str_store_string 8 qstr_rtc_positive',ELSE,'str_store_string 8 qstr_rtc_level','end_try',
             'overlay_set_text :l76 8','overlay_set_position :l76 53','end_try']
    return ['try_begin','ge :l16 0', *enabled(':l16'), f'agent_slot_eq :l16 {INIT} 1',
            read(31,S['lines']),read(32,S['tint']),read(33,VISIBLE),
            'try_begin',f'agent_slot_eq :l16 {R.MK.LAND} 2','set_fixed_point_multiplier 100',
            'get_scene_boundaries 55 56','position_get_x :l40 55','position_get_y :l41 55',
            'position_get_x :l42 56','position_get_y :l43 56','val_sub :l42 :l40','val_sub :l43 :l41',
            'gt :l42 0','gt :l43 0',read(44,PROGRESS),f'store_add :l45 :l44 64',f'val_min :l45 {SIZE}',
            'try_for_range :l50 :l44 :l45',*grid(':l50'),'init_position 54',
            'position_set_x 54 :l53','position_set_y 54 :l54','position_set_z_to_ground_level 54',
            'position_get_z :l56 54',f'store_add :l55 :l50 {BASE}','agent_set_slot :l16 :l55 :l56','end_try',
            f'agent_set_slot :l16 {PROGRESS} :l45', f'eq :l45 {SIZE}',
            'assign :l36 0',*invalidate,'or:eq :l33 0','eq :l36 1',
            f'agent_set_slot :l16 {VISIBLE} 1',*toggle_legend(),
            read(46,ORIGIN),read(47,S['step']),'val_mul :l47 100','store_div :l45 :l47 2',
            read(48,COLOR),read(49,LINE),f'store_add :l78 :l49 {MAX_LINE}',
            *budget,*cells,
            'store_add :l95 :l65 :l62','val_add :l95 :l63','val_add :l95 :l64',
            *R.iff('gt 0 :l95','val_sub :l95 3'),'val_div :l95 4',
            *paint,*edge,*heights,'end_try',
            *R.iff('eq :l31 1','try_for_range :l50 :l49 :l78','overlay_set_display :l50 0','end_try'),
            ELSE, f'!agent_slot_eq :l16 {R.MK.LAND} 2','eq :l33 1',
            *R.iff('eq :l31 1',*hide(LINE,MAX_LINE)),*R.iff('eq :l32 1',*hide(COLOR,NX*NY)),
            *R.iff(*O.on('legend'),*hide(NUM,3)),'assign :l31 0','assign :l32 0',*toggle_legend(),
            f'agent_set_slot :l16 {VISIBLE} 0','end_try','end_try','set_fixed_point_multiplier 1000']
