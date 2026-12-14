"""워밴드 장면 파일(.sco) 읽기 도구. 물체를 더하거나 이름을 바꾸는 edit()도 있다(바이트를 돌려줄 뿐 파일은 쓰지 않는다).

구조: 머리(매직 -717, 판, 물체 수) → 물체들 → AI 메시(바이트 길이 + 내용) → 지형 층.
물체는 소품을 번호가 아니라 이름(`spr_...`)으로 적는다.

사용: py -I -X utf8 tools/wbmerge/sco.py <파일 또는 폴더> [--props <모듈 폴더>]
"""
import collections
import os
import re
import struct
import sys

MAGIC = 0xFFFFFD33
PROP, ENTRY, ITEM, UNUSED, FLORA, PASSAGE = range(6)
KIND = {PROP: 'prop', ENTRY: 'entry', ITEM: 'item', UNUSED: 'unused', FLORA: 'flora', PASSAGE: 'passage'}

Obj = collections.namedtuple('Obj', 'kind id name pos var1 var2 scale start end')


class Scene:
    """objects, ai(vertices, edges, faces 수), terrain(층 자료 바이트 수), tail(해석 뒤 남은 바이트)"""

    def __init__(self, path):
        self.path = path
        with open(path, 'rb') as f:
            self.data = f.read()
        self.off = 0
        self.objects = []
        magic, self.version = self._u('<II')
        if magic != MAGIC:
            raise ValueError(f'{path}: 장면 파일이 아님(매직 {magic:#x})')
        count, = self._u('<I')
        for _ in range(count):
            start = self.off
            kind, oid, _garbage = self._u('<III')
            self._u('<9f')
            pos = self._u('<3f')
            n, = self._u('<I')
            if n > 256:
                raise ValueError(f'{path}: 이름 길이 {n} (오프셋 {self.off})')
            name = self.data[self.off:self.off + n].decode('latin-1')
            self.off += n
            v1, v2 = self._u('<ii')
            scale = self._u('<3f')
            self.objects.append(Obj(kind, oid, name, pos, v1, v2, scale, start, self.off))
        self.ai_bytes = 0
        self.ai = (0, 0, 0)
        if self.off + 4 <= len(self.data):
            self.ai_bytes, = self._u('<I')
            end = self.off + self.ai_bytes
            if end > len(self.data):
                raise ValueError(f'{path}: AI 메시 길이 {self.ai_bytes}가 파일을 넘음')
            if self.ai_bytes >= 4:
                nv, = struct.unpack_from('<I', self.data, self.off)
                p = self.off + 4 + nv * 12
                ne = struct.unpack_from('<I', self.data, p)[0] if p + 4 <= end else -1
                self.ai = (nv, ne, self._faces(p + 4, ne, end))
            self.off = end
        self.terrain = len(self.data) - self.off

    def _u(self, fmt):
        n = struct.calcsize(fmt)
        if self.off + n > len(self.data):
            raise ValueError(f'{self.path}: 파일이 중간에 끝남(오프셋 {self.off})')
        v = struct.unpack_from(fmt, self.data, self.off)
        self.off += n
        return v

    def _faces(self, p, ne, end):
        """모서리 묶음(정수 5개씩) 뒤의 면 수. 맞지 않으면 -1."""
        p += ne * 20
        return struct.unpack_from('<I', self.data, p)[0] if 0 <= ne and p + 4 <= end else -1

    def names(self, kind=PROP):
        return collections.Counter(o.name for o in self.objects if o.kind == kind)

    def entries(self):
        """진입점 번호 → 개수"""
        return collections.Counter(o.var1 for o in self.objects if o.kind == ENTRY)


def pack(kind, name, pos, oid=0, var1=0, var2=0, scale=(1.0, 1.0, 1.0)):
    """물체 하나의 바이트(회전 없음). 엔진은 소품을 번호가 아니라 이름으로 찾는다."""
    n = name.encode('latin-1')
    return (struct.pack('<III9f3fI', kind, oid, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, *pos, len(n)) + n
            + struct.pack('<ii3f', var1, var2, *scale))


def edit(scene, add=(), replace=None):
    """물체를 더하거나(add: pack 바이트들, 물체 목록 끝) 바꾼(replace: {물체 순번: pack 바이트, 지우려면 None}) 파일 바이트.
    손대지 않은 물체, AI 메시, 지형은 원본 바이트 그대로다."""
    replace = replace or {}
    if bad := [i for i, v in replace.items() if not 0 <= i < len(scene.objects) or v == b'']:
        raise ValueError(f'바꿀 물체 순번이나 바이트가 틀림 {bad[:5]}')
    body = b''.join(replace.get(i, scene.data[o.start:o.end]) or b'' for i, o in enumerate(scene.objects)); gone = sum(v is None for v in replace.values())
    first = scene.objects[0].start if scene.objects else 12
    last = scene.objects[-1].end if scene.objects else 12
    return (scene.data[:8] + struct.pack('<I', len(scene.objects) + len(add) - gone) + scene.data[12:first]
            + body + b''.join(add) + scene.data[last:])


def _unpack(d, p, n):
    """0이 이어지는 수와 값이 이어지는 수를 번갈아 적은 자료를 n바이트로 푼다. (바이트들, 다음 자리)"""
    out = bytearray()
    while len(out) < n:
        z, = struct.unpack_from('<I', d, p); p += 4
        if z > n - len(out):
            raise ValueError(f'지형 층 길이 {len(out) + z}(기대 {n})')
        out += bytes(z)
        if len(out) < n:
            c, = struct.unpack_from('<I', d, p); p += 4
            if not 0 < c <= min(n - len(out), len(d) - p):
                raise ValueError(f'지형 층 값 묶음 {c}칸(남은 칸 {n - len(out)})')
            out += d[p:p + c]; p += c
    return out, p


def _pack(a):
    out, i, n = bytearray(), 0, len(a)
    while i < n:
        for zero in (True, False):
            j = i
            while j < n and (a[j] == 0) == zero:
                j += 1
            out += struct.pack('<I', j - i) + (b'' if zero else bytes(a[i:j])); i = j
            if i == n:
                break
    return bytes(out)


def ground(data, terrain):
    """파일 끝 지형 덩이의 (가로, 세로, [(번호, 이름, 원본 바이트, 칠한 세기 또는 None)]). 번호가 음수인 높이 층은 풀지 않는다(세기 None)."""
    p = len(data) - terrain; magic, size, n, w, h = struct.unpack_from('<5I', data, p); layers = []
    if magic != 0xFF4AD1A6 or size != terrain - 8:
        raise ValueError(f'지형 덩이 머리 {magic:#x} {size}')
    p += 20
    for _ in range(n):
        at = p; num, k = struct.unpack_from('<iI', data, p); name = data[p + 8:p + 8 + k].decode('latin-1'); p += 8 + k
        on, = struct.unpack_from('<I', data, p); p += 4; a = None
        if num >= 0:
            a = bytearray(w * h)
            if on:
                a, p = _unpack(data, p, w * h)
        elif on:
            left = w * h
            while left > 0:
                z, = struct.unpack_from('<I', data, p); p += 4
                if z > left:
                    raise ValueError(f'높이 층 {name}: 0 묶음 {z}칸(남은 칸 {left})')
                left -= z
                if left > 0:
                    c, = struct.unpack_from('<I', data, p); p += 4 + 4 * c
                    if not 0 < c <= left or p > len(data):
                        raise ValueError(f'높이 층 {name}: 값 묶음 {c}칸(남은 칸 {left})')
                    left -= c
        layers.append((num, name, data[at:p], a))
    if p != len(data):
        raise ValueError(f'지형 덩이 뒤에 {len(data) - p}바이트가 남음')
    return w, h, layers


def paint(data, terrain, move, to, fill=False):
    """move에 든 칠을 모두 to로 옮긴(겹치면 더하고 255에서 자름) 파일 바이트. fill이면 덜 칠한 칸도 to로 마저 칠한다.
    높이 층과 다른 칠은 원본 바이트 그대로다."""
    w, h, layers = ground(data, terrain); got = {name: a for num, name, _, a in layers if num >= 0}
    if to not in got or not set(move) <= set(got) or to in move:
        raise ValueError(f'칠 층 {sorted(got)}에 {move} → {to}')
    dst = [min(255, sum(v)) for v in zip(got[to], *(got[m] for m in move))]
    if fill:
        rest = [a for name, a in got.items() if name != to and name not in move]
        dst = [max(d, 255 - max(v)) if rest else 255 for d, *v in zip(dst, *rest)]
    out = b''
    for num, name, raw, _ in layers:
        if num >= 0 and (name == to or name in move):
            n = name.encode('latin-1'); a = bytearray(dst) if name == to else bytearray(); on = any(a)
            raw = struct.pack('<iI', num, len(n)) + n + struct.pack('<I', int(on)) + (_pack(a) if on else b'')
        out += raw
    p = len(data) - terrain
    return data[:p + 4] + struct.pack('<I', len(out) + 12) + data[p + 8:p + 20] + out


def module_names(d):
    """모듈의 (소품 이름 집합, 식물 이름 집합)"""
    def grab(path, rx):
        if not os.path.exists(path):
            return set()
        with open(path, encoding='latin-1') as f:
            return set(re.findall(rx, f.read(), re.M))
    return (grab(os.path.join(d, 'scene_props.txt'), r'^\s*(spr_\S+)'),
            grab(os.path.join(d, 'Data', 'flora_kinds.txt'), r'^(\S+) \d+ \d+ *$'))


def files(path):
    if os.path.isfile(path):
        return [path]
    return sorted(os.path.join(r, f) for r, _, fs in os.walk(path) for f in fs if f.lower().endswith('.sco'))


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    props = None
    if '--props' in argv:
        i = argv.index('--props')
        props = module_names(argv[i + 1])[0]
        del argv[i:i + 2]
    for f in (x for a in argv for x in files(a)):
        try:
            s = Scene(f)
        except ValueError as e:
            print('오류', e)
            continue
        ent = s.entries()
        line = (f'{os.path.basename(f)}\t물체 {len(s.objects)}\t소품 {sum(s.names().values())}'
                f'\t진입점 {len(ent)}\tAI면 {s.ai[2]}\t지형 {s.terrain}')
        if props is not None:
            miss = {n: c for n, c in s.names().items() if n not in props}
            line += f'\t없는 소품 {len(miss)}종 {sum(miss.values())}개'
        print(line)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
