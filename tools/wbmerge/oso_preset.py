"""OSO_23: 기사단 순찰대 10개와 순찰대·군대 프리셋(docs/oso/OSO_23_PRESETS.md, 결정 A132~A138).

이 파일은 OSO(16단계) 쪽: 순찰대 칸 문구, 프리셋 저장소(WSE 사전 osopreset), 목록·구성 화면, 순찰대 적용·모집.
군대(OMCS, 17단계) 쪽 적용은 omcs_preset.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oso_const import *  # noqa: E402,F401,F403

# 순찰대 칸(5 x 2, 3절): 짧은 상태
TEXTS_PS = [('op_tile', '{reg1}. {s2} {reg4}/{reg3}'), ('op_tile_rest', '{reg1}. 정비 중'), ('op_tile_small', '{reg1}. 인원 부족'),
            ('op_tile_wait', '{reg1}. 재편성 대기'), ('op_tile_unpaid', '{reg1}. 운영비 대기'), ('op_tile_base', '{reg1}. 편성 전 {reg3}'),
            ('op_tile_empty', '{reg1}. 비어 있음'), ('op_tile_locked', '{reg1}. 잠김'),
            ('op_ts1', '임무'), ('op_ts2', '보충 복귀'), ('op_ts3', '해산 복귀'), ('op_ts6', '복귀'), ('op_ts7', '후퇴')]
TEXT_OF.update(TEXTS_PS)
