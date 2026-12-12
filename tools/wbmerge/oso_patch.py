"""기사단 요새 통합 운영(OSO) 생성기(빌드 16단계, docs/oso/OSO_01_SYSTEM_ARCHITECTURE.md). 15단계(보석 주머니) 뒤 모듈의 txt에 붙인다.

16단계인 이유: 새 전역 변수를 붙이므로 14단계 FIX-4 표식(pf_var_layout_v2, 변수 목록 끝)보다 뒤여야 하고,
15단계 보석 주머니의 변수 배치(qualis_layout.json base 1900) 뒤에 둔다(docs/qualis-stack-design.md 8절과 같은 이유).

사용: py -I -X utf8 oso_patch.py <입력 모듈> <출력 폴더> [--config <oso.json>] [--layout <oso_layout.json>] [--update-layout] [--log <로그 json>]

P1(기반) 범위:
- 사용 조건 검사 oso_validate <모드>: reg0 = 0(사용 가능) 또는 사유(1 꺼짐, 2 기사단장 아님, 3 일반 기사단 아님(CKO 포함),
  4 요새 세력 불일치, 5 기사단장 계급 아님, 6 재건 중). 사유 0·6이면 reg1 기사, reg2 하사관, reg3 세력.
  모드 1이면 reg4·reg5 = 변환 원본 병종. 2026-12-10(A150)부터 둘 다 그 기사단의 귀족 한 종(oso_orders의 oso_nb_troop. 원본 작전실 표는 쓰지 않음).
- 요새 메뉴(menu_stronghold): '떠나기'(mno_town_leave) 앞에 선택지 3개(본부, 주둔군, 설정).
  '기사단 본부'(사유 0) → prsnt_oso_hq, '주둔군 관리 (현재/한도)'(사유 0·6) → 엔진 교환 화면(성 주둔군과 같은 확장 표식).
  머리 끝: 재건 중이면 설명 문구 끝에 남은 일수.
- 화면: prsnt_oso_hq(요약 + 대분류 5개와 기능 버튼 13개 + 요새 메뉴로), prsnt_oso_settings(켜기 체크박스, 모드 옵션에서 진입).
  모드 옵션 화면(prsnt_mod_options)에 '기사단 요새' 버튼.
- 초기화 oso_init(game_start·wse_savegame_loaded 끝): oso_version < 1이면 기본값(병영 1, 나머지 0, 자금 0, 정지 0, oso_last_day = 오늘).
  oso_off는 건드리지 않는다(0 = 켬. 기존 세이브의 새 변수는 0이라 켜진 상태로 시작, A14).
- 보관 병종 trp_oso_store_1~10(병종 목록 끝, trp_temp_troop을 본뜸. 4~10은 P10에서 더함): 슬롯 = 화면·기록·캐시, 인벤토리 = 창고 쪽(P5).
- 새 변수는 배치 고정 파일(oso_layout.json)의 base 뒤(세이브 호환). 이미 적용된 입력은 거부, 게임 Modules 아래로는 출력하지 않는다.

P2~P5는 docs/oso/OSO_02~OSO_05. P6(주간 정산, OSO_06 2부): 매일 처리가 게임 날짜 7의 배수마다 oso_settle(A38) — 유지비(행정청 할인 포함,
A40)를 내면 정지 해제, 못 내면 차감 없이 oso_suspended = 1(A13·A41), 장부 넘김. 정지 중에는 훈련장·의무실·학교 효과 0, 쓰는 주둔 한도는
1등급(oso_garrison_limit). 한도 초과 반환은 실제 등급 한도(oso_barracks_limit) 기준이고, 정지 중에는 교환 화면을 연 때 인원까지만 허용(A39).
P7(OSO_07·OSO_08): 하루 훈련 oso_train(대상 아닌 병종을 p_temp_party로 뺐다가 되돌림, A42), 자동 승급 oso_auto_promote(학교 3등급, 낮은 레벨부터,
하루 한 단계, A45), 창고 화면(메뉴 머리가 change_screen_loot), 마구간·보급창고 oso_open_shop(UIS 진입 인자: 분류 고정·할인, A43).
입력의 UIS가 진입 인자 이전 버전이면 멈춘다(12단계부터 다시 빌드).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403
from oso_ui import *  # noqa: E402,F401,F403
from oso_scripts import *  # noqa: E402,F401,F403
from oso_screens import *  # noqa: E402,F401,F403
import oso_eximp as EI  # noqa: E402
import oso_orders as OD  # noqa: E402
import oso_cheat as CH  # noqa: E402
import oso_gmq as GQ  # noqa: E402
import oso_pick as PK  # noqa: E402
import oso_sets as SE  # noqa: E402
import oso_preset as PS  # noqa: E402
import oso_ckstat as CKS  # noqa: E402


def build(src, out, cfg, layout=None):
    so, oo = os.path.normcase(os.path.abspath(src)), os.path.normcase(os.path.abspath(out))
    if oo == so or oo.startswith(so + os.sep) or os.sep + 'modules' + os.sep in oo + os.sep:
        raise PortError(f'출력 폴더가 입력 안이거나 게임 Modules 아래다: {out}')
    limits = check_config(cfg)             # 병영 한도(숫자, 로그용)
    fac_max = {f: cfg['facilities'][f]['max'] for f in FACILITIES}     # OSO_18 가져오기 등급 상한
    P, cfg = make_params(cfg)              # 이후 cfg = 숫자 자리에 변수 이름(oso_c_<키>)을 넣은 사본(P10)
    b_ = cfg['facilities']['barracks']; lim = [b_['limit'][str(lv)] for lv in range(1, b_['max'] + 1)]
    texts = TEXTS + cfg_texts(P) + TEXTS_END + EI.TEXTS_EI + OD.TEXTS_OD
    # 세이브 번호: P1~P7 변수 → P10 설정 변수 → P11 변수(지휘부 등급·지휘부와 순찰대 설정). 뒤에만 더한다
    late14 = ['op_rest', 'op_avoid', 'op_min']      # P14
    late15 = ['ar_target', 'ar_day', 'ar_min', 'op_threat']      # P15
    late16 = ['stable_cap', 'training_npc', 'op_cav', 'op_arc']  # P16
    late17 = [k for k, *_ in P if k.startswith('armory_')] + ['storage_sell', 'op_xdays']  # P17
    late24 = [k for k, *_ in P if k.startswith(('warhq_', 'quarters_'))]      # P24
    late19 = [k for k, *_ in P if k.startswith(OD.LATE_KEYS)]                  # OSO_19
    late23 = [k for k, *_ in P if k.startswith('command_n')] + ['ps_mul']      # OSO_23(A132·A134)
    late = [k for k, *_ in P if k.startswith(('command_', 'op_')) and k not in late14 + late15 + late16 + late17 + late24 + late23]
    late13 = ['training_fee']              # P13
    late25 = [k for k, *_ in P if k.startswith(CKS.LATE_KEYS)]                # OSO_24
    late26 = ['ei_repeat']                                                     # A151 가져오기 횟수
    allv = (VARS + [f'oso_c_{k}' for k, *_ in P if k not in late + late13 + late14 + late15 + late16 + late17 + late24 + late19 + late23 + late25 + late26] + ['oso_lv_command'] + [f'oso_c_{k}' for k in late]
            + ['oso_train_minlv'] + [f'oso_c_{k}' for k in late13 + late14]
            + ['oso_ar_on', 'oso_ar_target', 'oso_ar_day', 'oso_ar_min'] + [f'oso_c_{k}' for k in late15]
            + ['oso_tr_npc'] + [f'oso_c_{k}' for k in late16]
            + ['oso_lv_armory'] + [f'oso_c_{k}' for k in late17]
            + ['oso_lv_warhq', 'oso_lv_quarters'] + [f'oso_c_{k}' for k in late24]
            + ['oso_ei_done']       # OSO_18 가져온 갈래(비트)
            + OD.VARS_OD + [f'oso_c_{k}' for k in late19]      # OSO_19
            + CH.VARS_CH      # OSO_20 치트(세이브별, 0 = 꺼짐). OSO_23 oso_ch_preset은 이 목록 끝
            + [f'oso_c_{k}' for k in late23] + ['oso_ch_preset']      # OSO_23 (oso_ch_preset = 치트 프리셋 제한 없음)
            + [f'oso_c_{k}' for k in late25]      # OSO_24 개인 기사단 강화 설정
            + [f'oso_c_{k}' for k in late26]      # A151 가져오기 횟수
            + ['oso_cheat'])      # 2차 최종 검수 OSO2-U03: 치트 사용 칸(세이브별, 0 = 꺼짐. 설정 파일에 넣지 않는다)
    if NEW_SCRIPTS[-len(CKS.SCRIPTS):] != CKS.SCRIPTS or NEW_PRSNT[-1] != CKS.PRSNT:
        raise PortError('oso_const의 새 스크립트·화면 목록 끝이 oso_ckstat와 다르다')
    sk = [x.split()[0] for x in read_lines(os.path.join(src, 'skills.txt')) if x.startswith('skl_')]
    if sk.count(TRAINER_SKILL) != 1:
        raise PortError(f'skills.txt에 {TRAINER_SKILL}가 하나가 아니다')
    cfg['_trainer'] = (19 << 56) | sk.index(TRAINER_SKILL)      # 종류 표시 19 = 스킬
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(src):
        if f.endswith('.txt'):
            shutil.copyfile(os.path.join(src, f), os.path.join(out, f))
    N = load_names(out)
    cats = OD.categories(out, N, dict(KINDS))          # OSO_19 장비 갈래(문구는 빠른 문자열을 쓰기 전에)
    texts += OD.cat_texts(OD.cat_labels(src, cats))
    texts += CH.TEXTS_CH + SE.TEXTS_SETS + GQ.TEXTS_GQ + PK.TEXTS_PK + PS.TEXTS_PS + CH.TEXTS_CH23 + SE.TEXTS_SETS23 + CKS.TEXTS_CK + TEXTS_F2       # OSO_24 개인 기사단 강화, OSO_20 치트, 설정 파일, OSO_21 관계·퀘스트, OSO_22 거점 고르기, OSO_23 프리셋
    if any(x in N['script'] for x in NEW_SCRIPTS) or any(x in N['trp'] for x in STORES) or any(v.startswith('oso_') for v in N['var']):
        raise PortError('이미 OSO가 적용된 입력이다')
    need = [('menu', MENU), ('script', 'game_start'), ('script', 'wse_savegame_loaded'), ('script', 'get_knighthood_order_info'),
            ('prsnt', HOOK_PRSNT), ('p', SH), ('qst', GM_QUEST), ('var', REBUILD_VAR), ('trp', 'trp_player'), ('trp', 'trp_temp_troop'),
            ('trp', 'trp_dragon_knight'), ('trp', 'trp_kraken_knight'), ('trp', 'trp_player_knight'), ('trp', 'trp_dragon_drake'),
            ('trp', EXCHANGE_FLAG[0]), ('pt', 'pt_stronghold_patrol'), ('script', WAGE_SRC), ('p', 'p_main_party'),
            ('script', UPC_SRC), ('script', 'qgp_count'), ('script', 'qgp_take'), ('trp', 'trp_player_knight_save'), ('trp', 'trp_player_sergeant_save'), ('script', 'copy_complete_troop'), ('var', 'g_pop_upgrade_troop_dummy'), ('var', 'player_honor'), ('p', TEMP_PARTY), ('itm', GEM), ('itm', POUCH), ('p', RS_RIGHT), ('p', RS_LEFT),
            ('p', CENTERS[0]), ('p', CENTERS[1]), ('p', VILLAGE_FROM), ('var', 'players_kingdom'), ('fac', 'fac_player_supporters_faction'), ('fac', 'fac_noble_refugees'), *[('fac', f_) for f_ in RAIDER_FACS]]
    for kind, name in need:
        if name not in N[kind]:
            raise PortError(f'입력에 {name}이 없다')
    # P7 마구간·보급창고는 UIS(12단계) 진입 인자를 쓴다. UIS가 없으면(-NoUis) 본부에서 '상점 없음' 안내, 옛 UIS면 멈춘다
    has_uis = UIS.PRSNT in N['prsnt']
    if has_uis and ('qstr_uis_lock1' not in N['qstr'] or 'uis_pay' not in N['script'] or 'qstr_uis_title3' not in N['qstr']):
        raise PortError('입력의 UIS가 진입 인자(분류 고정·할인·지불·무기고) 이전 버전이다. 12단계부터 다시 빌드할 것')
    T = N['trp']
    if T.index('trp_player_knight') != T.index('trp_kraken_knight') + 1 or T.index('trp_kraken_knight') - T.index('trp_dragon_knight') != 18:
        raise PortError('기사단 기사 병종 배열(19개 + CKO)이 예상과 다르다')
    dup = sorted({k for k, _ in texts if [x for x, _ in texts].count(k) > 1})
    if dup:
        raise PortError(f'문구 이름이 겹친다: {dup}')
    bad = [t for _, t in texts if not font_ok(t)]
    if bad:
        raise PortError(f'글꼴에 없는 문자: {bad}')
    mesh = {n: i for i, n in enumerate(x.split()[0] for x in read_lines(os.path.join(out, 'meshes.txt')) if x.startswith('mesh_'))}
    for m in ('mesh_load_window', 'mesh_checkbox_off', 'mesh_checkbox_on', 'mesh_white_plane'):
        if m not in mesh:
            raise PortError(f'입력에 {m}이 없다')

    ML = read_lines(os.path.join(out, 'meshes.txt')); mb_, mt_ = split_tail(ML)
    if int(mb_[0]) != len(mb_) - 1 or len(mesh) != len(mb_) - 1 or any(m in mesh for m, _ in MESHES):
        raise PortError('meshes.txt 개수가 다르거나 OSO 메시가 이미 있다')
    for m, res in MESHES:
        mesh[m] = len(mb_) - 1; mb_.append(f'{m} 0 {res} ' + ' '.join(['0.000000'] * 6 + ['1.000000'] * 3))
    mb_[0] = str(len(mb_) - 1); write_lines(os.path.join(out, 'meshes.txt'), mb_ + [''] * max(mt_, 1))

    # ---- 변수(배치 고정)
    n_in = len(N['var'])
    lay = layout or dict(base=BASE_DEFAULT, vars=[])
    if n_in > lay['base']:
        raise PortError(f'입력 변수 {n_in}개가 배치 base {lay["base"]}를 넘는다 — 앞 단계 변수가 늘었다. 배치를 새로 정하기 전 확인')
    if lay['vars'] != allv[:len(lay['vars'])]:
        raise PortError('배치 파일의 변수 순서가 생성기와 다르다(세이브 호환)')
    order = list(lay['vars']) + [v for v in allv if v not in lay['vars']]
    pads = [f'oso_pad_{i}' for i in range(lay['base'] - n_in)]
    VL = read_lines(os.path.join(out, 'variables.txt')); vb, vt = split_tail(VL)
    write_lines(os.path.join(out, 'variables.txt'), vb + pads + order + [''] * max(vt, 1))

    # ---- 보관 병종(목록 끝): trp_temp_troop 레코드를 본떠 이름만 바꿈
    TL = read_lines(os.path.join(out, 'troops.txt')); tb, tt = split_tail(TL)
    if int(tb[1].strip()) != len(T):
        raise PortError('troops.txt 개수가 이름표와 다르다')
    k = [i for i, x in enumerate(tb) if x.split()[:1] == ['trp_temp_troop']]
    if len(k) != 1:
        raise PortError('trp_temp_troop 위치가 하나가 아니다')
    rec = tb[k[0]:k[0] + 6]
    if rec[1].split()[0::2].count('-1') != len(rec[1].split()[0::2]) or rec[0].split()[8:10] != ['0', '0']:
        raise PortError('trp_temp_troop이 빈 보관 병종이 아니다(장비·승급 있음)')
    for j, name in enumerate(STORES, 1):
        h = rec[0].split(); h[0] = name; h[1] = h[2] = f'OSO_Store_{j}'
        tb += [''] + [' '.join(h)] + rec[1:]
    tb[1] = tb[1].replace(tb[1].strip(), str(len(T) + len(STORES)))
    write_lines(os.path.join(out, 'troops.txt'), tb + [''] * max(tt, 1))
    order_names = OD.order_names(src, out)      # 개인 기사단 이름 바꾸기: 번역 키를 빼고 한국어를 txt 이름에(2026-12-05)

    # ---- 파티 틀(목록 끝): 기사단 순찰대(P11). 관리인 순찰대 틀(병력 없음)을 본떠 이름만 바꿈
    PTL = read_lines(os.path.join(out, 'party_templates.txt')); ptb, ptt = split_tail(PTL)
    if int(ptb[1].strip()) != len(N['pt']):
        raise PortError('party_templates.txt 개수가 이름표와 다르다')
    k_ = [i for i, x in enumerate(ptb) if x.split()[:1] == ['pt_stronghold_patrol']]
    if len(k_) != 1 or any(x != '-1' for x in ptb[k_[0]].split()[6:]):
        raise PortError('pt_stronghold_patrol이 하나가 아니거나 병력이 있다')
    h_ = ptb[k_[0]].split(); h_[0] = OP_PT; h_[1] = 'Order_Patrol'
    ptb += [' '.join(h_) + ' ']; ptb[1] = ptb[1].replace(ptb[1].strip(), str(len(N['pt']) + 1))
    write_lines(os.path.join(out, 'party_templates.txt'), ptb + [''] * max(ptt, 1))

    # ---- 조립기
    amod = type('M', (), {})(); amod.kinds = dict(KINDS); amod.N = {k2: list(v) for k2, v in N.items()}
    amod.N['pt'] = list(N['pt']) + [OP_PT]
    amod.N['var'] = list(N['var']) + pads + order
    amod.N['trp'] = list(T) + STORES
    amod.N['qstr'] = list(N['qstr']) + [f'qstr_oso_{k2}' for k2, _ in texts]
    amod.N['script'] = list(N['script']) + NEW_SCRIPTS
    amod.N['prsnt'] = list(N['prsnt']) + NEW_PRSNT
    asm = lambda lines, where: assemble(lines, amod, where)  # noqa: E731
    line = lambda lines, where: ' ' + ' '.join(block_tokens(asm(lines, where))) + ' '  # noqa: E731

    # ---- 빠른 문자열
    QL = read_lines(os.path.join(out, 'quick_strings.txt')); qb, qt = split_tail(QL)
    if int(qb[0].strip()) != len(N['qstr']):
        raise PortError('quick_strings.txt 개수가 이름표와 다르다')
    qb[0] = qb[0].replace(qb[0].strip(), str(len(N['qstr']) + len(texts)))
    write_lines(os.path.join(out, 'quick_strings.txt'), qb + [f'qstr_oso_{k2} {txt(v)}' for k2, v in texts] + [''] * max(qt, 1))

    # ---- 스크립트
    SL = read_lines(os.path.join(out, 'scripts.txt')); sb, st = split_tail(SL)
    if int(sb[1].strip()) != len(N['script']):
        raise PortError('scripts.txt 개수가 이름표와 다르다')
    for name in ('game_start', 'wse_savegame_loaded'):
        h = [i for i, x in enumerate(sb) if x.split()[:1] == [name] and len(x.split()) == 2]
        if len(h) != 1:
            raise PortError(f'스크립트 {name} 위치 {len(h)}개(1개여야 함)')
        t = sb[h[0] + 1].split(); ops, end = parse_block(t, 0)
        if end != len(t):
            raise PortError(f'{name}: 연산 줄 구조가 예상과 다르다')
        sb[h[0] + 1] = ' ' + ' '.join(block_tokens(ops + asm(['call_script oso_cfg_load', 'call_script oso_init', 'call_script oso_op_restore', 'call_script oso_ck_bonus', *CH.OLD_SAVE, f'troop_set_slot {STORE} {RET_SLOT} 0',
                                                                *OD.DEFAULT_NAME_OPS], name))) + ' '     # 개인 기사단 기본 세력 이름(2026-12-05)
    bodies = script_bodies(cfg, lim)
    bodies.update(p3_scripts(cfg))
    bodies.update(p4_scripts(cfg))
    bodies.update(p5_scripts(cfg, lim))
    bodies.update(p7_scripts(cfg))
    bodies.update(p8_scripts(cfg))
    bodies.update(cfg_scripts(P))
    bodies.update(p11_scripts(cfg))
    bodies.update(p17_scripts(cfg))
    bodies.update(OD.scripts(cfg, cats))
    od_hooks(bodies, cfg)
    CH.oso_hooks(bodies, lim)       # OSO_20 치트(od_hooks 뒤)
    if any(f'skl_{s}' not in sk for s, _ in CKS.SKILLS):
        raise PortError('skills.txt에 개인 기사단 강화 기술이 없다')
    bodies.update(CKS.scripts({s: sk.index(f'skl_{s}') for s, _ in CKS.SKILLS}))      # OSO_24 개인 기사단 강화
    CKS.hooks(bodies)
    bodies.update(SE.scripts(P))       # OSO_20 설정 파일
    bodies.update(GQ.scripts())        # OSO_21 기사단 관계와 기사단장 퀘스트
    bodies.update(PK.scripts())        # OSO_22 순찰대 거점 고르기
    bodies.update(PS.scripts(cfg, len(T) + len(STORES)))      # OSO_23 프리셋
    bodies['oso_open_omcs'] = ['str_store_string 0 qstr_oso_no_omcs', 'assign reg0 1']      # reg0 0 열림, 1 못 엶(사유 s0)
    # 상점 열기: UIS 진입 인자(분류 고정·할인)를 넣고 상점 화면. UIS가 없으면 이 분기가 실패해 reg0 = 3(상점 없음)
    sh_ = bodies['oso_open_shop']; k_ = sh_.index('@UIS_OPEN')
    U_T, U_S = UIS.T, UIS.SLOT
    sh_[k_:k_ + 1] = ([f'troop_set_slot {U_T} {U_S["lock"]} :l2', f'troop_set_slot {U_T} {U_S["disc"]} :l3', f'troop_set_slot {U_T} {U_S["cap"]} :l4',
                       f'troop_set_slot {U_T} {U_S["funds"]} 1', f'troop_set_slot {U_T} {U_S["pay"]} 0',
                       *[f'troop_set_slot {U_T} {U_S[k]} 0' for k in ('page', 'sel', 'res', 'imod', 'hasq')],
                       'try_begin', f'eq :l2 {SHOP_LOCK["armory"]}', f'troop_set_slot {U_T} {U_S["cat"]} 0', 'end_try',
                       f'troop_set_slot {U_T} {U_S["qty"]} 1', f'str_clear {UIS.QREG}', f'troop_set_slot {STORE} {RET_SLOT} {RET_HQ}', f'start_presentation {UIS.PRSNT}']
                      if has_uis else ['eq 0 1'])
    conv, upc, src, lines, tinfo = p3_extract(out, sb, N, amod.kinds, cfg)
    # OSO_18 내보내기·가져오기: 빌드 지문(아이템·병종 수), PCTF 배치
    bodies.update(EI.ei_scripts(len(N['itm']), len(T) + len(STORES), fac_max, EI.pctf_info(N)))
    pct = cfg['convert']['school_renown_pct']
    school = ['assign :l6 oso_lv_school', 'try_begin', '!eq oso_suspended 0', 'assign :l6 0', 'end_try',   # 효과 정지 중이면 0(P6)
              'val_mul :l6 %s' % pct, 'store_sub :l6 100 :l6', 'val_max :l6 0',
              'val_mul reg2 :l6', 'val_div reg2 100', 'val_max reg2 1', 'val_mul reg3 :l6', 'val_div reg3 100', 'val_max reg3 1']
    lines_ops = ['store_script_param_1 :l0', f'troop_set_slot {STORE} {LINE_SLOT} 0']
    for k, edges in lines.items():
        lines_ops += ['try_begin', f'eq :l0 {N["trp"][k]}', f'troop_set_slot {STORE} {LINE_SLOT} {len(edges)}']
        for j, (f_, t_) in enumerate(edges):
            lines_ops += [f'troop_set_slot {STORE} {LINE_SLOT + 1 + 2 * j} {N["trp"][f_]}', f'troop_set_slot {STORE} {LINE_SLOT + 2 + 2 * j} {N["trp"][t_]}']
        lines_ops += ['end_try']
    extracted = dict(
        oso_troop_wage=asm(['store_script_param_1 :l0'], 'oso_troop_wage') + wage_ops(sb, N, amod.kinds),
        oso_convert_cost=asm(['store_script_param_1 :l2'], 'oso_convert_cost') + conv + asm(school, 'oso_convert_cost'),
        oso_upgrade_cost=asm(['store_script_param_1 :l0'], 'oso_upgrade_cost') + upc,
        oso_lines=asm(lines_ops + cko_lines_ops(out, N, amod.kinds, tinfo), 'oso_lines'))
    extracted.update(OD.extract(out, N, amod.kinds, asm))
    CH.extracted_hooks(extracted, asm)
    extracted['oso_imp_do'] = extracted['oso_imp_do'] + asm(['call_script oso_ck_bonus', 'assign reg0 :l20'], 'oso_imp_do')      # OSO_24: 강화 단계가 바뀌면 B 반영(반환값은 그대로)
    # P16(A80): UIS 잔액 조회·지불을 기사단 자금까지
    if has_uis:
        for name, ops in (('uis_balance', ['store_script_param_1 :l0', 'store_troop_gold reg0 trp_player', 'try_begin', 'eq :l0 1', 'assign reg0 oso_funds', 'end_try']),
                          ('uis_pay', ['store_script_param_1 :l0', 'store_script_param_2 :l1', 'assign :l2 0',
                                       'try_begin', 'eq :l0 1',
                                       'try_begin', 'ge oso_funds :l1', 'val_sub oso_funds :l1', 'val_add oso_wk_out :l1', f'troop_get_slot :l3 {UIS.T} {UIS.SLOT["lock"]}',
                                       f'call_script oso_log {LOG_KINDS["shop"]} 0 :l3 :l1', 'assign :l2 1', 'end_try',
                                       ELSE, 'troop_remove_gold trp_player :l1', 'assign :l2 1', 'end_try', 'assign reg0 :l2'])):
            h = [i for i, x in enumerate(sb) if x.split()[:1] == [name] and len(x.split()) == 2]
            if len(h) != 1:
                raise PortError(f'{name} 위치 {len(h)}개')
            sb[h[0] + 1] = line(ops, name)
    OD.wardrobe_fix(sb, N, amod.kinds, asm, OD.shop_items(out))      # 개인 기사단 장비 상점: 사용 가능 판정·범위 끝·해금 표시 거르기를 고친다(2026-12-05)
    for n in NEW_SCRIPTS:
        sb += [f'{n} -1', ' ' + ' '.join(block_tokens(extracted[n])) + ' ' if n in EXTRACTED else line(bodies[n], n)]
    sb[1] = sb[1].replace(sb[1].strip(), str(len(N['script']) + len(NEW_SCRIPTS)))
    write_lines(os.path.join(out, 'scripts.txt'), sb + [''] * max(st, 1))

    # ---- P16 관리인 대화 줄(목록 끝, A82): 같은 상태의 기존 선택지와 같은 화자·상태
    CL = read_lines(os.path.join(out, 'conversation.txt')); cb, ct = split_tail(CL)
    k_ = [x for x in cb if x.split()[:1] == [DLG_FROM]]
    if len(k_) != 1 or int(cb[1].strip()) != len(cb) - 2:
        raise PortError(f'conversation.txt 구조 또는 {DLG_FROM} 줄 {len(k_)}개')
    h_ = k_[0].split()
    blk0 = lambda lines, w: ' '.join(block_tokens(asm(lines, w)))  # noqa: E731
    cb.append(f'{DLG_ID} {h_[1]} {h_[2]}  {blk0(["call_script oso_validate 0", "eq reg0 0"], "dlg cond")} {txt(dict(TEXTS)["dlg_hq"])}  6  '
              f'{blk0([f"troop_set_slot {STORE} {HQ_REQ} 1", f"jump_to_menu {MENU}", "finish_mission"], "dlg cons")} NO_VOICEOVER ')
    cb[1] = cb[1].replace(cb[1].strip(), str(len(cb) - 2))
    write_lines(os.path.join(out, 'conversation.txt'), cb + [''] * max(ct, 1))

    # ---- 매일 처리: 24시간 단순 트리거를 목록 끝에(기존 트리거 번호 불변, 끝에 붙인 지도 트리거는 기존 세이브에서 정상)
    TL2 = read_lines(os.path.join(out, 'simple_triggers.txt')); tb2, tt2 = split_tail(TL2)
    if not tb2[0].startswith('simple_triggers_file') or int(tb2[1].strip()) != len(tb2) - 2:
        raise PortError('simple_triggers.txt 구조가 예상과 다르다')
    tb2[1] = tb2[1].replace(tb2[1].strip(), str(int(tb2[1].strip()) + 2))
    tb2.append(f'{DAILY_HOURS:.6f}  ' + ' '.join(block_tokens(asm(['call_script oso_daily'], 'daily trigger'))) + ' ')
    tb2.append(f'{OP_TICK_HOURS:.6f}  ' + ' '.join(block_tokens(asm(['call_script oso_op_tick'], 'order patrol trigger'))) + ' ')   # P11
    write_lines(os.path.join(out, 'simple_triggers.txt'), tb2 + [''] * max(tt2, 1))

    # ---- 요새 메뉴: 머리 끝 재건 문구, 떠나기 앞 선택지 3개
    ML = read_lines(os.path.join(out, 'menus.txt')); mb, mt = split_tail(ML)
    i = [j for j, x in enumerate(mb) if x.split()[:1] == [MENU]]
    if len(i) != 1:
        raise PortError(f'{MENU} 위치 {len(i)}개')
    i = i[0]; t = mb[i].split(); head, j = parse_block(t, 4); n_opt = int(t[-1])
    if j != len(t) - 1 or n_opt != MENU_OPTIONS_EXPECT:
        raise PortError(f'{MENU} 구조가 예상과 다르다(선택지 {n_opt}개, 예상 {MENU_OPTIONS_EXPECT})')
    pre_exchange = [f'party_get_num_companions :l0 {SH}', 'val_add :l0 1', f'troop_set_slot {STORE} {PRE_EXCHANGE_SLOT} :l0']   # A39
    # P19(R19) 엔진 화면이나 상점이 닫힌 뒤: 한도 반환 다음에 표시를 읽고 바로 지운다. 이번 차례에 인원 선택이 닫혔거나(reg0) 다른 요청이 있거나 쓸 수 없으면(재건 포함) 열지 않는다
    ret = [f'troop_get_slot :l8 {STORE} {RET_SLOT}', f'troop_set_slot {STORE} {RET_SLOT} 0',
           'try_begin', 'gt :l8 0', *[f'troop_slot_eq {STORE} {s_} 0' for s_ in (EXCHANGE_REQ_SLOT, RS_REQ, HQ_REQ, LOOT_REQ_SLOT)],
           # OSO_24: 치트 장비 고르기에서 돌아옴. 치트 화면은 기능을 끈 채로도 열리므로 자격을 보지 않는다(OSO2-C03)
           'try_begin', f'eq :l8 {CKS.RET_CKSTAT}', f'start_presentation {CKS.PRSNT}',
           ELSE, 'call_script oso_validate 0', 'eq reg0 0',
           'try_begin', f'eq :l8 {RET_GARRISON}', 'assign oso_confirm 0', f'troop_set_slot {STORE} {GS_SORT_SLOT} 0', f'start_presentation {GARRISON}',      # DSN-20: 교환 화면에서 돌아오면 정렬 표시를 지운다
           ELSE, f'eq :l8 {RET_STORAGE}', 'assign oso_confirm 0', f'start_presentation {STORAGE}',
           ELSE, f'eq :l8 {RET_HQ}', 'assign oso_confirm 0', f'start_presentation {HQ}',
           ELSE, f'eq :l8 {OD.RET_ORDERS}', f'start_presentation {OD.PRSNT}', 'end_try',      # OSO_19: 확인 패널을 띄운 채로
           'end_try', 'end_try']
    head = asm(['call_script oso_op_close'], 'menu head first') + head + asm(['call_script oso_validate 0',
                 'try_begin', 'eq reg0 6', f'assign reg1 {REBUILD_VAR}', 'str_store_string 4 qstr_oso_rebuild', 'end_try',
                 'call_script oso_enforce_limit', *ret,
                 'try_begin', f'troop_slot_eq {STORE} {EXCHANGE_REQ_SLOT} 1', f'troop_set_slot {STORE} {EXCHANGE_REQ_SLOT} 0', f'troop_set_slot {STORE} {RET_SLOT} {RET_GARRISON}',
                 *pre_exchange, f'troop_set_slot {EXCHANGE_FLAG[0]} {EXCHANGE_FLAG[1]} {EXCHANGE_FLAG[2]}', 'change_screen_exchange_members 1', 'end_try',
                 'call_script oso_op_open',          # P12 인원 선택 요청
                 'try_begin', f'troop_slot_eq {STORE} {HQ_REQ} 1', f'troop_set_slot {STORE} {HQ_REQ} 0', f'start_presentation {HQ}', 'end_try',   # P16
                 # P7 창고 화면 요청: 창고 쪽 k를 엔진 전리품 화면으로
                 *[x for k, t in enumerate(STORES, 1) for x in ('try_begin', f'troop_slot_eq {STORE} {LOOT_REQ_SLOT} {k}',
                                                              f'troop_set_slot {STORE} {LOOT_REQ_SLOT} 0', f'troop_set_slot {STORE} {RET_SLOT} {RET_STORAGE}', f'change_screen_loot {t}', 'end_try')]],
                'menu head')
    mb[i] = ' '.join(t[:4] + block_tokens(head) + [str(n_opt + 3)])
    if mb[i + 1].split().count(ANCHOR) != 1:
        raise PortError(f'{MENU}에 {ANCHOR}가 하나가 아니다')
    blk = lambda lines, w: ' '.join(block_tokens(asm(lines, w)))  # noqa: E731
    hq_cond = blk(['call_script oso_validate 0', 'eq reg0 0'], 'hq cond')
    hq_cons = blk([f'start_presentation {HQ}'], 'hq cons')
    g_cond = blk(['call_script oso_validate 0', 'assign :l0 reg0', 'try_begin', 'eq :l0 6', 'assign :l0 0', 'end_try', 'eq :l0 0',
                  f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1'], 'garrison cond')
    # DSN-20: 교환 화면에서 순서를 바꿀 수 있으므로 주둔군 화면의 정렬 표시(GS_SORT_SLOT)를 지운다
    g_cons = blk([f'troop_set_slot {STORE} {RET_SLOT} 0', f'troop_set_slot {STORE} {GS_SORT_SLOT} 0', *pre_exchange, f'troop_set_slot {EXCHANGE_FLAG[0]} {EXCHANGE_FLAG[1]} {EXCHANGE_FLAG[2]}', 'change_screen_exchange_members 1'],
                 'garrison cons')
    # U14: 기능을 꺼도 자격이 있는 요새면 보인다(그 자리에서 다시 켤 수 있게)
    s_cond = blk(['call_script oso_validate 2', 'assign :l0 reg0', 'try_begin', 'eq :l0 6', 'assign :l0 0', 'end_try', 'eq :l0 0'], 'settings cond')
    s_cons = blk([f'troop_set_slot {STORE} {SET_FROM} 1', f'start_presentation {SETTINGS}'], 'settings cons')
    opts = (f'mno_oso_hq {hq_cond} {txt(TEXTS[0][1])} {hq_cons} . '
            f'mno_oso_garrison {g_cond} {txt(TEXTS[1][1])} {g_cons} . '
            f'mno_oso_settings {s_cond} {txt(dict(TEXTS)["set_title"])} {s_cons} . ')
    s = ' ' + mb[i + 1] + ' '; pos = s.index(f' {ANCHOR} ') + 1
    mb[i + 1] = (s[:pos] + opts + s[pos:])[1:-1]
    upgrade_menu_hook(mb, N, amod.kinds, asm)
    camp_menu_hook(mb, asm)
    write_lines(os.path.join(out, 'menus.txt'), mb + [''] * max(mt, 1))

    # ---- 화면
    def place(x, y, ov='reg20'):
        return [f'position_set_x 1 {x}', f'position_set_y 1 {y}', f'overlay_set_position {ov} 1']

    def text(q, x, y, flags=TF_LEFT):
        return [f'create_text_overlay reg20 qstr_oso_{q} {flags}', *place(x, y)]

    def keep(slot):
        return [f'troop_set_slot {STORE} {UI_SLOT + slot} reg20']

    trig = lambda iv, lines, w: f'{iv}  ' + ' '.join(block_tokens(asm(lines, w))) + ' '  # noqa: E731
    _, _, _, gbutton, _, _, _ = ui_kit(mesh, text, place, keep)
    # 본부: 머리(기사단·자금·주둔), 요약, 대분류 5개와 고른 분류의 기능 버튼(모두 13개), 상태 줄, 요새 메뉴로
    fidx = {k: n for n, (k, _) in enumerate(FEATURES)}
    if sorted(x for _, _, ks in CATS for x in ks) != sorted(fidx):
        raise PortError('본부 대분류가 기능 목록과 다르다')
    cat_x = [128, 277, 426, 574, 723, 872]
    cat_ic = {'force': 'force', 'build': 'workshop', 'money': 'finance', 'supplies': 'storage', 'scout': 'patrol', 'war': 'cmd'}
    feat_ic = {'recruit': 'recruit', 'promote': 'promote', 'garrison': 'army', 'training': 'training', 'facility': 'workshop',
               'finance': 'finance', 'report': 'report', 'storage': 'storage', 'stable': 'stable', 'supply': 'supply',
               'armory': 'armory', 'patrol': 'patrol', 'opatrol': 'command', 'eximp': 'export_castle', 'orders': 'order', 'presets': 'preset'}
    # 기능 버튼의 (간격, 폭). DSN-12: 문구가 긴 재정(내보내기/가져오기)·순찰(기사단 순찰대 프리셋) 줄은 같은 줄 버튼을 함께 넓힌다(글자가 줄지 않는 폭)
    FWIDE = {'money': (264, 244), 'scout': (300, 290)}
    fsw = lambda ck_, n_: FWIDE.get(ck_) or ((224, 204) if n_ <= 3 else (216, 194) if n_ == 4 else (178, 168))  # noqa: E731  OSO_19: 병력 분류는 버튼 5개
    fx = lambda ck_, n_, j_: 500 - fsw(ck_, n_)[0] * (n_ - 1) // 2 + fsw(ck_, n_)[0] * j_  # noqa: E731
    hq = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000', *DONE_CHECK,
          'call_script oso_validate 1', 'assign :l10 reg1', 'assign :l11 reg2', 'assign :l12 reg3', 'assign :l13 reg4', 'assign :l14 reg5',
          *[f'troop_set_slot {STORE} {UI_SLOT + n} -1' for n in range(len(FEATURES))],
          f'troop_get_slot :l4 {STORE} {HQ_CAT_SLOT}', f'val_clamp :l4 0 {len(CATS)}',
          # 장식 메시·아이콘(글자·버튼보다 먼저)
          *frame(mesh, place, 'barracks', foot=True),
          *card(mesh, place, 50, 594, 900, 74),
          *card(mesh, place, 50, 476, 900, 108),
          *card(mesh, place, 50, 218, 900, 152),      # DSN-06: 상태 줄(y 192)을 알림 구역 위에 두려고 기능 묶음을 올렸다
          *[x for c, (ck, _, _) in enumerate(CATS) for x in (
              'try_begin', f'eq :l4 {c}', *icon(mesh, place, cat_ic[ck], cat_x[c] - 12, 428, 34, RED),
              ELSE, *icon(mesh, place, cat_ic[ck], cat_x[c] - 12, 428, 34), 'end_try')],
          *icon(mesh, place, cat_ic['war'], cat_x[len(CATS)] - 12, 428, 34),
          *[x for c, (ck, _, ks) in enumerate(CATS) for x in (
              'try_begin', f'eq :l4 {c}',
              *[y_ for j, key in enumerate(ks) for y_ in icon(mesh, place, feat_ic[key], fx(ck, len(ks), j) - 17, 278, 48)],
              'end_try')],
          # 머리·요약 글자
          *text('hq_title', 500, 690, TF_CENTER | TF_OUTLINE),
          'str_store_faction_name 1 :l12', *text('hq_head', 70, 638),
          'assign reg1 oso_funds', *text('hq_funds', 70, 604),
          f'party_get_num_companions :l1 {SH}', 'call_script oso_garrison_limit', 'assign reg2 reg0', 'assign reg1 :l1',
          *text('hq_garrison', 560, 604),
          'str_store_troop_name 2 :l10', 'str_store_troop_name 3 :l11', *text('hq_troops', 70, 552), *size(920),
          'str_store_troop_name 4 :l13', 'str_store_troop_name 5 :l14', *text('hq_convert', 70, 520), *size(920),
          'try_begin', 'gt oso_build_fac 0',
          *[x for i, f in enumerate(FACILITIES, 1) for x in ('try_begin', f'eq oso_build_fac {i}', f'str_store_string 1 qstr_oso_fn_{f}', 'end_try')],
          'assign reg1 oso_build_lv', 'store_current_hours :l3', 'store_sub reg2 oso_build_done :l3', 'val_max reg2 0', *text('hq_build', 70, 488),
          ELSE, *text('hq_build_none', 70, 488), 'end_try',
          'store_num_parties_of_template :l2 pt_stronghold_patrol', 'assign reg1 :l2', f'assign reg2 {cfg["patrol_max"]}',
          *text('hq_patrol', 560, 552),
          'try_begin', 'eq oso_suspended 0', *text('hq_ok', 560, 488), ELSE, *text('hq_suspended', 560, 488), *color(RED), 'end_try']
    # P15 대분류 5개(A79) + 군사 지휘 + 고른 분류의 기능 버튼
    hqb = lambda q_, c_, s_: gbutton(q_, cat_x[c_], 382, s_, 136, 40)  # noqa: E731
    hq += hqb('cat_war', len(CATS), WAR_UI)
    for c, (ck, _, ks) in enumerate(CATS):
        hq += [*hqb(f'cat_{ck}', c, HQ_CAT_UI + c),
               'try_begin', f'eq :l4 {c}', *color(RED), 'end_try',
               'try_begin', f'eq :l4 {c}', f'str_store_string 0 qstr_oso_cat_{ck}', *text('hq_cat', 70, 340), *color(MUTED)]
        for j, key in enumerate(ks):
            hq += gbutton(f'f_{key}', fx(ck, len(ks), j), 226, fidx[key], fsw(ck, len(ks))[1], 44)
            if key in SHOP_LOCK:      # DSN-32: 시설이 없어 잠긴 상점 버튼(누르면 shop_need 안내)은 글자를 흐리게. 누르는 동작은 그대로
                hq += ['try_begin', f'eq oso_lv_{key} 0', *color(MUTED), 'end_try']
        hq += ['end_try']
    hq += [*text('hq_status', 500, 192, TF_CENTER), *keep(20), *color(MUTED),
           *gbutton('hq_back', 500, 24, 21, 190, 42)]
    hq_run = ['try_begin', 'key_clicked 1', 'presentation_set_duration 0', 'end_try']
    go = lambda key: (['assign oso_confirm 0', 'assign oso_rc_qty 1', 'assign oso_pm_qty 1', f'troop_set_slot {STORE} {REP_PAGE} 0',  # noqa: E731
                       *([f'troop_set_slot {STORE} {GS_SEL} 0', f'troop_set_slot {STORE} {GS_UNIT} 0', f'troop_set_slot {STORE} {GS_SORT_SLOT} 0'] if key == 'garrison' else []),      # P19(R22), DSN-20(정렬 표시)
                       *([f'troop_set_slot {EI.S2} {EI.EI_FILE} 1', f'troop_set_slot {EI.S2} {EI.EI_MASK} 15', f'troop_set_slot {EI.S2} {EI.EI_MSG} 0'] if key == 'eximp' else []),   # OSO_18
                       *(['assign oso_od_tab 0', 'assign oso_od_row 0'] if key == 'orders' else []),   # OSO_19
                       *(['call_script oso_ps_open 1 0 0'] if key == 'presets' else [f'start_presentation {OPENS[key]}'])])
    hq_ev = ['store_trigger_param_1 :l0',
             *[x for c, (_, _, ks) in enumerate(CATS) for x in (
                 f'troop_get_slot :l6 {STORE} {UI_SLOT + HQ_CAT_UI + c}', 'try_begin', 'eq :l0 :l6',
                 *(go(ks[0]) if len(ks) == 1 else [f'troop_set_slot {STORE} {HQ_CAT_SLOT} {c}', f'start_presentation {HQ}']), 'end_try')],
             f'troop_get_slot :l1 {STORE} {UI_SLOT + 21}', f'troop_get_slot :l2 {STORE} {UI_SLOT + 20}',
             'try_begin', 'eq :l0 :l1', 'presentation_set_duration 0', 'end_try',
             f'troop_get_slot :l5 {STORE} {UI_SLOT + WAR_UI}', 'try_begin', 'eq :l0 :l5', 'call_script oso_open_omcs', 'gt reg0 0', 'overlay_set_text :l2 0', 'end_try',
             # 버튼마다 분기(빠른 문자열 번호를 계산해 쓰지 않는다: 계산값의 종류 표시 처리가 실측되지 않음)
             *[x for n, (key, _) in enumerate(FEATURES) for x in (
                 f'troop_get_slot :l5 {STORE} {UI_SLOT + n}', 'try_begin', 'eq :l0 :l5',
                 *(go(key) if key in OPENS else
                   [f'call_script oso_open_shop {FACILITIES.index(key) + 1}',
                    'try_begin', 'eq reg0 1', 'str_store_string 0 qstr_oso_shop_need', ELSE, 'eq reg0 2', 'str_store_string 0 qstr_oso_shop_closed',
                    ELSE, 'eq reg0 3', 'str_store_string 0 qstr_oso_shop_no_uis', 'end_try',
                    'try_begin', 'gt reg0 0', 'overlay_set_text :l2 0', 'end_try'] if key in SHOP_LOCK else
                   [f'str_store_string 0 qstr_oso_f_{key}', 'str_store_string 0 qstr_oso_hq_soon', 'overlay_set_text :l2 0']),
                 'end_try')]]
    # 설정: 켜기 체크박스, 설명, 완료(모드 옵션으로)
    st_load = ['presentation_set_duration 999999', 'set_fixed_point_multiplier 1000',
               *frame(mesh, place, 'settings', foot=True),
               *card(mesh, place, 50, 170, 900, 450),       # OSO_20: 아래쪽 설정 파일·치트 버튼까지
               *rule(mesh, place, 70, 462, 860),
               *icon(mesh, place, 'check', 100, 558, 36),
               *icon(mesh, place, 'stats', 357, 395, 36),
               *text('set_title', 500, 690, TF_CENTER | TF_OUTLINE),
               f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(144, 566), *keep(30),
               'store_sub :l0 1 oso_off', 'val_clamp :l0 0 2', 'overlay_set_val reg20 :l0',
               *text('set_on', 180, 562),
               f'create_check_box_overlay reg20 {mesh["mesh_checkbox_off"]} {mesh["mesh_checkbox_on"]}', *place(524, 566), *keep(35),
               'overlay_set_val reg20 oso_c_ei_repeat', *text('set_ei_rep', 560, 562),      # A151 가져오기 횟수 제한 없음
               *text('set_note', 100, 520), *size(900), *color(MUTED),
               *text('set_note2', 100, 484), *size(900), *color(MUTED),      # P20(A94)
               *gbutton('set_cfg', 500, 392, 32, 220, 42),      # 설정 버튼 4개 62 간격: 392·330(군사 지휘, 17단계)·268·206
               *text('set_cfg_desc', 632, 401), *size(860), *color(MUTED),
               *gbutton('set_done', 500, 24, 31, 190, 42)]
    ch_ld, ch_ev = CH.settings_button(mesh, place, gbutton, text)       # OSO_20 치트 버튼
    se_ld, se_ev = SE.settings_button(mesh, place, gbutton, text)       # OSO_20 설정 파일 버튼
    st_load += ch_ld + se_ld
    # 연 곳으로 돌아간다(U14). 요새 메뉴는 머리와 줄 조건이 다시 돌도록 jump_to_menu로
    back = ['try_begin', f'troop_slot_eq {STORE} {SET_FROM} 1', f'jump_to_menu {MENU}', 'presentation_set_duration 0', ELSE, f'start_presentation {HOOK_PRSNT}', 'end_try']
    st_run = ['try_begin', 'key_clicked 1', *back, 'end_try']
    st_ev = ['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1',
             f'troop_get_slot :l2 {STORE} {UI_SLOT + 30}', f'troop_get_slot :l3 {STORE} {UI_SLOT + 31}',
             f'troop_get_slot :l4 {STORE} {UI_SLOT + 32}', f'troop_get_slot :l6 {STORE} {UI_SLOT + 35}',
             'try_begin', 'eq :l0 :l2', 'store_sub oso_off 1 :l1', 'val_clamp oso_off 0 2',
             ELSE, 'eq :l0 :l6', 'assign oso_c_ei_repeat :l1', 'val_clamp oso_c_ei_repeat 0 2', 'call_script oso_cfg_save',
             ELSE, 'eq :l0 :l3', *back, ELSE, 'eq :l0 :l4', f'troop_set_slot {STORE} {CFG_PAGE_SLOT} 0', 'assign oso_confirm 0', f'start_presentation {CONFIG}', 'end_try', *ch_ev, *se_ev]
    PL = read_lines(os.path.join(out, 'presentations.txt')); pb, pt = split_tail(PL)
    if int(pb[1].strip()) != len(N['prsnt']):
        raise PortError('presentations.txt 개수가 이름표와 다르다')
    pb[1] = pb[1].replace(pb[1].strip(), str(len(N['prsnt']) + len(NEW_PRSNT)))
    rc, fn = p2_presentations(cfg, mesh, text, place, keep)
    pm = p3_presentation(cfg, mesh, text, place, keep)
    gs = p4_presentation(cfg, mesh, text, place, keep)
    fc = p5_presentation(cfg, mesh, text, place, keep)
    trn, sto = p7_presentations(cfg, mesh, text, place, keep)
    ptr = p8_presentation(cfg, mesh, text, place, keep)
    cfgp = cfg_presentation(P, mesh, text, place, keep, skip=5)
    opp = p11_presentation(cfg, mesh, text, place, keep)
    rep = p9_presentation(cfg, mesh, text, place, keep)
    stk = p17_presentation(cfg, mesh, text, place, keep)
    eip = EI.ei_presentation(mesh, text, place)
    odp = OD.presentation(cfg, mesh, text, place, len(cats))
    chp = CH.presentation(mesh, text, place, keep)
    sep = SE.presentation(mesh, text, place, keep)
    gqp = GQ.presentation(mesh, text, place)
    pkp = PK.presentation(mesh, text, place)
    psp = PS.presentations(mesh, text, place)
    ckp = CKS.presentation(mesh, text, place, len(cats))
    for name, (ld, rn, ev) in ((HQ, (hq, hq_run, hq_ev)), (SETTINGS, (st_load, st_run, st_ev)), (RECRUIT, rc), (FINANCE, fn), (PROMOTE, pm),
                               (GARRISON, gs), (FACILITY, fc), (TRAINING, trn), (STORAGE, sto), (PATROL, ptr), (CONFIG, cfgp), (OPATROL, opp), (REPORT, rep), (STOCK, stk), (EIMP, eip), (ORDERS, odp), (CHEAT, chp), (SETS, sep), (GMQ, gqp), (PICK, pkp), (PRESETS, psp[PRESETS]), (PEDIT, psp[PEDIT]), (CKSTAT, ckp)):
        pb += ['', f'{name} 0 {mesh["mesh_load_window"]} 3', trig('-60.000000', ld, f'{name} load'),
               trig('-61.000000', rn, f'{name} run'), trig('-62.000000', ev, f'{name} event')]
    pb, _ = split_tail(pb)
    # 모드 옵션 화면에 버튼(Pendor Tweaks·Pendor 기능과 같은 방식: 불러오기 끝에 버튼, 이벤트 앞에 분기)
    h = [k2 for k2, x in enumerate(pb) if x.split()[:1] == [HOOK_PRSNT]]
    if len(h) != 1:
        raise PortError(f'{HOOK_PRSNT} 위치 {len(h)}개')
    h = h[0]; nt = int(pb[h].split()[3]); nh = 0
    for k2 in range(h + 1, h + 1 + nt):
        t = pb[k2].split(); iv = t[0]; ops, end = parse_block(t, 1)
        if end != len(t):
            raise PortError(f'{HOOK_PRSNT} 트리거 구조가 예상과 다르다')
        if float(iv) == -60.0:
            ops += asm(['create_game_button_overlay oso_ui_open qstr_oso_open', 'position_set_x 1 %d' % OPEN_BUTTON[0],
                        'position_set_y 1 %d' % OPEN_BUTTON[1], 'overlay_set_position oso_ui_open 1'], 'mod options load')
        elif float(iv) == -62.0:
            first = asm(['store_trigger_param_1 :l0', 'store_trigger_param_2 :l1'], 'mod options event')
            if ops[:2] != first:
                raise PortError(f'{HOOK_PRSNT} 이벤트 트리거 시작이 예상과 다르다')
            ops = ops[:2] + asm(['try_begin', 'eq :l0 oso_ui_open', f'troop_set_slot {STORE} {SET_FROM} 0', f'start_presentation {SETTINGS}', 'end_try'], 'mod options event') + ops[2:]
        else:
            continue
        pb[k2] = f'{iv}  ' + ' '.join(block_tokens(ops)) + ' '; nh += 1
    if nh != 2:
        raise PortError(f'{HOOK_PRSNT} 훅 위치 {nh}/2')
    write_lines(os.path.join(out, 'presentations.txt'), pb + [''] * max(pt, 1))

    return dict(version=VERSION, vars=dict(base=lay['base'], order=order, pads=len(pads)), troops=STORES, scripts=NEW_SCRIPTS,
                presentations=NEW_PRSNT, menu=dict(menu=MENU, before=ANCHOR, options=['mno_oso_hq', 'mno_oso_garrison', 'mno_oso_settings']),
                barracks_limit=limits, layout=dict(base=lay['base'], vars=order), order_names=order_names)


def od_hooks(B, cfg):
    """OSO_19: 기존 스크립트에 덧붙임. 귀족 신병 주간 증가(정산 끝), 개인 기사단 지부의 건설 조건·보석·효과 문구."""
    ix = FACILITIES.index('cko') + 1; od = cfg['orders']
    B['oso_settle'] = B['oso_settle'] + ['call_script oso_nb_week']
    B['oso_fac_info'] = B['oso_fac_info'] + [
        'try_begin', f'eq :l0 {ix}', 'eq reg0 0', 'assign :l5 reg0', 'assign :l6 reg1', 'assign :l7 reg2', 'assign :l8 reg3',
        'try_begin', f'!ge player_honor {od["cko_honor"]}', 'assign reg4 0', 'end_try',
        'call_script qgp_count', 'try_begin', f'!ge reg0 {od["cko_gems"]}', 'assign reg4 0', 'end_try',
        'assign reg0 :l5', 'assign reg1 :l6', 'assign reg2 :l7', 'assign reg3 :l8', 'end_try']
    st = B['oso_build_start']; k = st.index('assign oso_build_fac :l0')
    # 쓴 보석 수 + 1을 요새 파티 슬롯에 적어 둔다(최종 검수 OSX-C12): 취소 때 그때의 설정값이 아니라 시작할 때 실제로 쓴 수를 돌려준다
    st[k + 1:k + 1] = ['try_begin', f'eq :l0 {ix}', f'store_add :l6 {od["cko_gems"]} 1', f'party_set_slot {SH} {CKO_GEM_SLOT} :l6',
                       'try_begin', f'gt {od["cko_gems"]} 0', f'call_script qgp_take {od["cko_gems"]}', 'end_try', 'end_try']
    ca = B['oso_build_cancel']; k = ca.index('assign oso_build_fac 0')
    # 환불은 보석 주머니로 바로(최종 검수 QGP-C01): 인벤토리에 넣으면 빈칸이 없을 때 보석이 사라진다.
    # 돌려주는 수는 시작 때 적어 둔 수, 적어 둔 것이 없으면(슬롯 0 = 옛 세이브의 진행 중 공사) 지금 설정값(OSX-C12)
    ca[k:k] = ['try_begin', f'eq oso_build_fac {ix}', *cko_refund(':l2', od["cko_gems"]), 'try_begin', 'gt :l2 0', 'call_script qgp_give :l2', 'end_try',
               f'party_set_slot {SH} {CKO_GEM_SLOT} 0', 'end_try']
    ck = B['oso_build_check']; k = ck.index('assign oso_build_fac 0')
    ck[k:k] = [f'party_set_slot {SH} {CKO_GEM_SLOT} 0']       # 공사가 끝나면 비운다
    B['oso_fac_effect'] = B['oso_fac_effect'] + ['try_begin', f'eq :l0 {ix}', 'gt :l1 0', f'assign reg1 {od["cko_honor"]}', f'assign reg2 {od["cko_gems"]}',
                                                 'str_store_string 4 qstr_oso_fx_cko', 'end_try']


def cko_lines_ops(out, N, kinds, info):
    """oso_lines의 개인 기사단 분기: 왕국 문화(get_knighthood_order_info와 같은 읽기)로 원본 계열을 고른다."""
    src = OD.cko_sources(out, N, kinds); T = N['trp']
    lines = OD.cko_lines(src, info, troop_parents(info), T)
    ops = ['try_begin', 'eq :l0 trp_player_knight', 'faction_get_slot :l1 players_kingdom 10', 'assign :l2 0']
    for c in [c for c in src if c] + [None]:
        edges = lines[c]
        ops += ['try_begin', 'eq :l2 0', *([f'eq :l1 {c}'] if c else []), f'troop_set_slot {STORE} {LINE_SLOT} {len(edges)}']
        for j, (f_, t_) in enumerate(edges):
            ops += [f'troop_set_slot {STORE} {LINE_SLOT + 1 + 2 * j} {T[f_]}', f'troop_set_slot {STORE} {LINE_SLOT + 2 + 2 * j} {T[t_]}']
        ops += ['assign :l2 1', 'end_try']
    return ops + ['end_try']


def upgrade_menu_hook(mb, N, kinds, asm):
    """원본 장비 화면 메뉴(menu_upgrade_screen): 플레이어를 되돌린 직후, 기사단 화면에서 왔으면(oso_ck_eq) 도시 관리인 대신 oso_ck_back으로."""
    from pf_hooks import sym
    k2 = dict(kinds); k2[20] = 'mesh'
    i = [j for j, x in enumerate(mb) if x.split()[:1] == [OD.UPG_MENU]]
    if len(i) != 1:
        raise PortError(f'{OD.UPG_MENU} 위치 {len(i)}개')
    t = mb[i[0]].split(); ops, j = parse_block(t, 4); S = [sym(o, N, k2) for o in ops]
    want = ['eq menu_control 1', 'set_player_troop trp_player', 'assign pop_teleport_player_to_pos59 1', 'assign town_entered 1',
            'call_script enter_court current_town', 'assign menu_control 2', 'else_try_begin']
    at = [k for k in range(len(S)) if S[k:k + len(want)] == want]
    if len(at) != 1 or j != len(t) - 1:
        raise PortError(f'{OD.UPG_MENU}의 복귀 구간이 예상과 다르다({len(at)}곳)')
    a = at[0] + 2; b = at[0] + 6
    # oso_ck_eq 1 = 기사단 화면에서 연 장비 교체, 2 = 치트 장비 고르기(OSO_24). 둘 다 oso_ck_back이 받는다
    ops = ops[:a] + asm(['try_begin', 'ge oso_ck_eq 1', 'call_script oso_ck_back', ELSE], 'upgrade menu') + ops[a:b] + asm(['end_try'], 'upgrade menu') + ops[b:]
    mb[i[0]] = ' '.join(t[:4] + block_tokens(ops) + [t[-1]])


def screen_ops(ops):
    """화면을 바꾸거나 다른 메뉴로 뛰는 연산의 이름(jump_to_menu, start_presentation, change_screen_*)."""
    from pf_hooks import opname
    return [n for n in (opname(c) for c, _ in ops) if n in ('jump_to_menu', 'start_presentation') or n.startswith('change_screen_')]


def camp_menu_hook(mb, asm):
    """야영 메뉴(menu_camp) 머리 끝: 요새 밖에서 연 치트 장비 고르기에서 돌아오면(RET_SLOT = RET_CKSTAT_CAMP) 능력치 수정 화면을 다시 연다(2026-12-10)."""
    i = [j for j, x in enumerate(mb) if x.split()[:1] == [CKS.CAMP_MENU]]
    if len(i) != 1:
        raise PortError(f'{CKS.CAMP_MENU} 위치 {len(i)}개')
    t = mb[i[0]].split(); head, j = parse_block(t, 4)
    if screen_ops(head):      # 앞에서 화면이 바뀌면 복귀 훅과 부딪친다(OSO2-X02). 끝 모듈에서는 test_oso_late.py가 같은 것을 본다
        raise PortError(f'{CKS.CAMP_MENU} 머리에 화면을 바꾸는 연산이 있다: {screen_ops(head)}')
    head = head + asm([f'troop_get_slot :l8 {STORE} {RET_SLOT}', 'try_begin', f'eq :l8 {CKS.RET_CKSTAT_CAMP}', f'troop_set_slot {STORE} {RET_SLOT} 0',
                       f'start_presentation {CKS.PRSNT}', 'end_try'], 'camp head')
    mb[i[0]] = ' '.join(t[:4] + block_tokens(head) + t[j:])


def main():
    a = argparse.ArgumentParser()
    a.add_argument('src'); a.add_argument('out')
    a.add_argument('--config', default=DEF_CONFIG); a.add_argument('--layout', default=DEF_LAYOUT)
    a.add_argument('--update-layout', action='store_true'); a.add_argument('--log')
    o = a.parse_args()
    cfg = load_json(o.config)
    if cfg is None:
        print('중단: 설정 파일 없음', o.config); sys.exit(1)
    lay = load_json(o.layout)
    try:
        log = build(o.src, o.out, cfg, lay)
    except PortError as e:
        print('중단:', e); sys.exit(1)
    print(f'  OSO: 변수 base {log["vars"]["base"]}(채움 {log["vars"]["pads"]}) + {len(log["vars"]["order"])}개, 병종 +{len(log["troops"])}, '
          f'스크립트 {len(log["scripts"])}개, 화면 {len(log["presentations"])}개, 요새 메뉴 선택지 +3, 병영 한도 {log["barracks_limit"]}')
    if log['layout'] != lay:
        grown = lay is None or (log['layout']['base'] == lay['base'] and log['layout']['vars'][:len(lay['vars'])] == lay['vars'])
        if o.update_layout and grown:
            with open(o.layout, 'w', encoding='utf-8') as f:
                json.dump(log['layout'], f, ensure_ascii=False, indent=1); f.write('\n')
            print('  배치 고정 목록 갱신:', o.layout)
        else:
            # 저장하지 않은 채 성공으로 끝나면 새 변수의 순서가 고정 목록에 남지 않는다: 실패 종료(port_features의 PF-C08과 같은 규칙, 2차 BLD-C02)
            raise SystemExit(f'중단: 결과가 배치 고정 목록({o.layout})과 다름. 새 변수가 끝에 더해진 것이면 이 생성기를 --update-layout으로 한 번 돌려 저장하고 목록을 커밋할 것')
    if o.log:
        with open(o.log, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
