"""전장 지휘 B안. 공용 설정 키와 화면 배치를 한 목록으로 관리한다."""
PAGES = ('기본', '카메라', '병력 표시', '지형', '명령', '조작 안내')
# 불리언은 1=켜짐. off, nomark, nocard만 기존 파일의 반전 규약을 유지한다.
ROWS = (
    ('nocard', '부대 카드', 'deploy', '전투 전 배치', 'deprange', '배치 거리 (m)', 'help', '전장 조작 안내'),
    ('speed', '기본 이동 속도 (%)', 'wheel', '휠 이동량 (%)', 'ease', '줌 전환 시간 (ms)', 'edge', '가장자리 이동', 'pan', '가운데 끌기 이동'),
    ('nomark', '화면 표식', 'dots', '병사 색원', 'dot_m', '색원 시작 높이 (m)', 'names', '대형 이름표',
     'targets', '목표와 대기열 표시', 'outline', '끌기 윤곽'),
    ('lines', '등고선', 'tint', '고저차 색상', 'land_m', '지형 시작 높이 (m)', 'step', '등고 간격 (m)',
     'opacity', '색상 농도 (%)', 'legend', '고도 범례'),
    ('flags', '미니맵 번호 깃발', 'pick', '가운데 클릭 선택', 'queue', 'Shift 명령 대기열',
     'volley', '일제 사격 단축키', 'drag', '끌기 방향 지정'))
FIELDS = [('off', '전장 지휘 사용')] + [(k,t) for row in ROWS for k,t in zip(row[::2],row[1::2])]
KEYS = [k for k,_ in FIELDS]
INVERT = ('off','nomark','nocard')
NUM = {'deprange': (50,10,1000,1), 'speed': (100,25,400,1), 'wheel': (100,50,200,25),
       'ease': (180,0,300,60), 'dot_m': (150,10,150,10), 'land_m': (80,10,150,10),
       'step': (10,5,20,5), 'opacity': (30,10,50,10)}
START = 6800
SLOT = {key: START+i for i,key in enumerate(KEYS)}
BLOCK = {'deprange': ('deploy',), 'dots': ('nomark',), 'dot_m': ('nomark','dots'),
         'names': ('nomark',), 'targets': ('nomark',), 'outline': ('drag',),
         'step': ('lines',), 'opacity': ('tint',)}
NOTE = ['배치 거리 10~1000 m. 설정은 모든 저장에 적용됩니다.',
        'Home은 기본 이동 속도 복원. 전환 0 ms는 즉시 이동.',
        '10~150 m. 지형을 따라 이동할 때는 표시 상태를 유지합니다.',
        '시작 지면 기준. 등고 간격 5, 10, 20 m. 농도 10~50%.',
        '번호 깃발은 펜도르의 작은 지도를 켜야 보입니다.']
TEXTS = ([('tab'+str(i),t) for i,t in enumerate(PAGES)] +
         [('note'+str(i),t) for i,t in enumerate(NOTE)] +
         [('opt_'+k,t) for k,t in FIELDS] +
         [('key_'+k,'{!}'+k) for k in KEYS if k not in INVERT and k!='deprange'] +
         [('inactive','조작 칸이 없으면 상위 기능이 꺼져 있습니다.'),('cfgerr','전장 지휘 설정 파일을 확인할 수 없습니다.'),
          ('landkey','시작점 기준 (m)   -10 미만     -10~0       0~10      10~20      20 이상'),
          ('linekey','시작점 기준    등고 간격 {reg7} m'), ('level','{reg7} m'), ('positive','+{reg7} m')])
ELSE = 'else_try_begin'


def key(k):
    return 'qstr_rtc_'+('k_' if k in INVERT or k=='deprange' else 'key_')+k


def default(k):
    return NUM[k][0] if k in NUM else int(k not in (*INVERT,'lines','tint'))


def bound(k,t):
    if k not in NUM:
        return [f'val_clamp {t} 0 2']
    _,lo,hi,unit = NUM[k]
    a = [f'val_clamp {t} {lo} {hi+1}']
    if unit > 1:
        a += [f'val_div {t} {unit}', f'val_mul {t} {unit}']
    if k=='step':
        a += ['try_begin', f'eq {t} 15', f'assign {t} 10', 'end_try']
    return a


def read(k,t,d=':l90'):
    return [f'dict_get_int {t} {d} {key(k)} {default(k)}',*bound(k,t),
            *([f'store_sub {t} 1 {t}'] if k in INVERT else [])]


def cache():
    # 에이전트 저장소가 생긴 뒤 화면을 열 때 한 번만 읽는다.
    ops = ['get_player_agent_no :l91','try_begin','ge :l91 0','dict_create :l90',
           'try_begin','dict_load_file_json :l90 qstr_rtc_cfg','end_try']
    for k in KEYS:
        ops += read(k,':l92')
        if k not in NUM and k not in ('lines','tint'):
            ops += ['store_sub :l92 1 :l92']
        ops += [f'agent_set_slot :l91 {SLOT[k]} :l92']
    return ops+['dict_free :l90','end_try']


def on(k,a=':l16'):
    # 기본 켬 항목은 1이 명시적인 끔이다. 플레이어가 없으면 입력을 받지 않는다.
    return [f'ge {a} 0',f'!agent_slot_eq {a} {SLOT[k]} 1']


def settings(R,mesh,place,text):
    Q,U=R.Q,R.U
    def button(var,q,x,y):
        return [f'create_game_button_overlay {var} {Q[q]}',*place(x,y,var)]
    def check(var,x,y):
        return [f'create_check_box_overlay {var} {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}',*place(x,y,var)]
    first='rtc_ui_cb'
    main=['try_begin','!is_between rtc_ui_dr 0 6','assign rtc_ui_dr 0','end_try',
          'dict_create :l90','try_begin','dict_load_file_json :l90 qstr_rtc_cfg','end_try',
          *U.card(mesh,place,55,590,890,66),*check(first,87,609),*read('off',':l82'),
          f'overlay_set_val {first} :l82',*text('opt_off',128,611),
          *text('on_note',381,612,sz=710,c=U.MUTED)]
    # 탭 여섯 개를 연속 생성. 본문의 조작 칸은 탭 뒤에 한 줄당 하나를 만든다.
    for i in range(6):
        var='rtc_ui_cb2' if not i else ':l72'
        main += button(var,'tab'+str(i),170,510-60*i)
        main += R.iff(f'eq rtc_ui_dr {i}',*U.color(0x007051,var))
    main+=['try_begin','eq rtc_ui_dr 5',
           *[x for j,(q,_) in enumerate(R.KEY_LINES+R.KEY_LINES2+R.KEY_LINES3+R.KEY_LINES4)
             for x in text(q,290,548-31*j,sz=710)], *text('warn',290,202,sz=730,c=U.RED)]
    for page,row in enumerate(ROWS):
        main += [ELSE, f'eq rtc_ui_dr {page}']
        for j,k in enumerate(row[::2]):
            y=523-57*j
            main+=read(k,':l70')
            if k in NUM and NUM[k][3]==1:
                main += [f'create_number_box_overlay :l72 {NUM[k][1]} {NUM[k][2]+1}', *place(771,y-5,':l72'),
                         'overlay_set_val :l72 :l70']
            elif k in NUM:
                main += ['assign reg7 :l70',*button(':l72','level' if k in ('dot_m','land_m','step') else 'value',819,y-10)]
            else:
                main += [*check(':l72',803,y),'overlay_set_val :l72 :l70']
            main += [*text('opt_'+k,324,y,sz=930),'try_begin','eq :l82 1']
            for dep in BLOCK.get(k,()):
                main += [*read(dep,':l73'),'eq :l73 1']
            if k in ('land_m','legend'):
                main += [*read('lines',':l73'),*read('tint',':l74'),'or:eq :l73 1','eq :l74 1']
            main += [ELSE,'overlay_set_display :l72 0',*U.color(U.MUTED),'end_try']
        main += [*text('note'+str(page),315,161,sz=710,c=U.MUTED), *text('inactive',315,130,sz=680,c=U.MUTED)]
    main+=['end_try','dict_free :l90']
    return main


def change(R):
    # 설정 화면 자체의 ID는 기존 변수만 쓴다. 행마다 조작 칸과 설명을 1개씩 만든다.
    ops=['store_sub :l4 :l0 rtc_ui_cb2','try_begin','is_between :l4 0 6','assign rtc_ui_dr :l4',
         f'start_presentation {R.SET}',ELSE,'dict_create :l90','try_begin',
         'dict_load_file_json :l90 qstr_rtc_cfg','assign :l5 -1','try_begin','eq :l0 rtc_ui_cb','assign :l5 0']
    for page,row in enumerate(ROWS):
        ops += [ELSE,f'eq rtc_ui_dr {page}',*read('off',':l6'),'eq :l6 1']
        for j,k in enumerate(row[::2]):
            guard = [x for dep in BLOCK.get(k,()) for x in (*read(dep,':l7'), 'eq :l7 1')]
            if k in ('land_m','legend'):
                guard += [*read('lines',':l7'),*read('tint',':l8'),'or:eq :l7 1','eq :l8 1']
            ops += R.iff(f'eq :l4 {6+2*j}',*guard,f'assign :l5 {KEYS.index(k)}')
    ops += ['end_try','ge :l5 0','try_begin']
    for i,k in enumerate(KEYS):
        ops += ([ELSE] if i else [])+[f'eq :l5 {i}']
        if k in NUM and NUM[k][3]>1:
            _,lo,hi,unit=NUM[k]
            ops += [*read(k,':l1'),f'val_add :l1 {unit}']
            if k=='step':
                ops += R.iff('eq :l1 15','assign :l1 20')
            ops += R.iff(f'gt :l1 {hi}',f'assign :l1 {lo}')
        if k in INVERT:
            ops+=['store_sub :l1 1 :l1']
        ops += [*bound(k,':l1'),f'dict_set_int :l90 {key(k)} :l1']
    return ops+['end_try','dict_save_json :l90 qstr_rtc_cfg',
                'dict_create :l91','try_begin','dict_load_file_json :l91 qstr_rtc_cfg',
                'try_begin',*[x for i,k in enumerate(KEYS) for x in (([ELSE] if i else [])+[f'eq :l5 {i}',f'dict_get_int :l8 :l91 {key(k)} -1'])],
                'end_try','eq :l8 :l1',ELSE,'display_message qstr_rtc_cfgerr','end_try','dict_free :l91',
                f'start_presentation {R.SET}',ELSE,'display_message qstr_rtc_cfgerr','end_try','dict_free :l90','end_try']


def reset(R):
    return ['dict_create :l90','try_begin','dict_load_file_json :l90 qstr_rtc_cfg',
            *[f'dict_set_int :l90 {key(k)} {default(k)}' for k in KEYS],
            'dict_save_json :l90 qstr_rtc_cfg','dict_create :l91', 'try_begin','dict_load_file_json :l91 qstr_rtc_cfg',
            *[x for k in KEYS for x in (f'dict_get_int :l7 :l91 {key(k)} -1', f'eq :l7 {default(k)}')],
            ELSE,'display_message qstr_rtc_cfgerr','end_try','dict_free :l91',ELSE,'display_message qstr_rtc_cfgerr','end_try','dict_free :l90']


TEXTS.append(('value','{reg7}'))
