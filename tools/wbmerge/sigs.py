"""연산 시그니처 표: 연산 코드별 각 매개변수가 어떤 ID 종류인지.

근거: third_party/wreck/header_operations.py (Vetrogor/wreck, MIT) 주석의 `<매개변수>` 이름.
컴파일러는 일부 ID를 태그 없이(& 0xffffffff, 또는 ID_*.py 상수) 기록하므로,
태그가 없을 때는 이 표로 해당 위치의 종류를 판정한다.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
HEADER = os.path.join(HERE, 'third_party', 'wreck', 'header_operations.py')
OPCODE_MASK = 0x3FFFFFFF        # neg(0x80000000), this_or_next(0x40000000) 제거

# 매개변수 이름 → ID 종류 (wbfmt 종류명). 레지스터·변수·값·슬롯·위치 등은 None
PARAM_KIND = {
    'troop_id': 'trp', 'troop_no': 'trp',
    'item_id': 'itm', 'item_kind_no': 'itm', 'item_kind_id': 'itm', 'item_no': 'itm',
    'faction_id': 'fac', 'faction_no': 'fac',
    'quest_id': 'qst', 'quest_no': 'qst',
    'party_template_id': 'pt', 'party_template_no': 'pt',
    'party_id': 'p', 'party_no': 'p',
    'scene_id': 'scn', 'scene_no': 'scn',
    'mission_template_id': 'mst',
    'menu_id': 'menu', 'menu_no': 'menu',
    'script_id': 'script', 'script_no': 'script',
    'particle_system_id': 'psys',
    'scene_prop_id': 'spr',
    'sound_id': 'snd',
    'presentation_id': 'prsnt',
    'string_id': 'str', 'string_no': 'str',
    'tableau_material_id': 'tab',
}


def load_signatures(path=HEADER):
    text = open(path, encoding='utf-8').read()
    sig = {}
    for m in re.finditer(r'(?m)^(\w+)\s*=\s*(\d+)\s*#\s*\((\w+)\s*,?([^\n]*)', text):
        name, num, name2, rest = m.groups()
        if name != name2:
            continue
        body = rest.split(')')[0]
        params = re.findall(r'<([^>]+)>', body)
        sig[int(num)] = (name, [PARAM_KIND.get(p.strip()) for p in params], params)
    return sig


SIG = load_signatures()

# 헤더 주석 형식이 달라 자동 추출이 안 된 연산(이름은 헤더 정의, 매개변수는 주석 내용으로 보정)
SIG_OVERRIDE = {
    1100: ('spawn_around_party', ['p', 'pt'], ['party_id', 'party_template_id']),
    1752: ('agent_stop_running_away', [None], ['agent_id']),
    1981: ('cur_item_set_tableau_material', ['tab', None], ['tableau_material_id', 'instance_code']),
    451: ('team_set_bot_kill_count', [None, None], ['team_id', 'value']),
    453: ('team_set_bot_death_count', [None, None], ['team_id', 'value']),
    3045: ('show_hud', [None], ['value']),      # WSE2 SDK header_operations_addon.py(전장 지휘가 전투 정보를 숨길 때 쓴다)
}
SIG.update(SIG_OVERRIDE)

# 태그 없이 나타났을 때 재번호하는 종류. 'str'은 제외:
# 헤더가 문자열 레지스터(s0~s67)에도 <string_id>/<string_no> 이름을 쓰고, 실제 str_ ID는 항상 태그가 붙음
# (원본 PoP scripts.txt 실측: 태그 없는 'str' 73건 전부 overlay_set_text·*_from_sreg·talk_info_set_line 등의 레지스터)
UNTAGGED_KINDS = {'trp', 'itm', 'fac', 'qst', 'pt', 'p', 'scn', 'mst', 'menu', 'script', 'psys', 'spr', 'snd', 'prsnt', 'tab'}


def param_kinds(opcode):
    s = SIG.get(opcode & OPCODE_MASK)
    return s[1] if s else None


if __name__ == '__main__':
    typed = sum(1 for _, k, _ in SIG.values() if any(k))
    print(f'연산 {len(SIG)}개, ID 매개변수를 가진 연산 {typed}개')
    for code in (1, 1530, 2133, 1650):
        print(code, SIG.get(code))
