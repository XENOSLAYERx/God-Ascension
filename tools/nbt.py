"""Minimal little-endian NBT reader/writer (level.dat, .mcstructure)."""
import struct
class Byte(int): pass
class Short(int): pass
class Long(int): pass
class Double(float): pass
class TList(list):
    """List with an explicit element type id (needed for empty / non-int lists)."""
    def __init__(self, items=(), t=None): super().__init__(items); self.t = t
def _tid(v):
    if isinstance(v, Byte) or isinstance(v, bool): return 1
    if isinstance(v, Short): return 2
    if isinstance(v, Long): return 4
    if isinstance(v, int): return 3
    if isinstance(v, Double): return 6
    if isinstance(v, float): return 5
    if isinstance(v, str): return 8
    if isinstance(v, list): return 9
    if isinstance(v, dict): return 10
    raise TypeError(type(v))
def _s(s): b = s.encode(); return struct.pack('<H', len(b)) + b
def _p(v, t):
    if t == 1: return struct.pack('<b', int(v))
    if t == 2: return struct.pack('<h', v)
    if t == 3: return struct.pack('<i', v)
    if t == 4: return struct.pack('<q', v)
    if t == 5: return struct.pack('<f', v)
    if t == 6: return struct.pack('<d', v)
    if t == 8: return _s(v)
    if t == 9:
        et = getattr(v, 't', None) or (_tid(v[0]) if v else 0)
        if et == 3: return struct.pack('<bi', 3, len(v)) + struct.pack(f'<{len(v)}i', *v)
        return struct.pack('<bi', et, len(v)) + b''.join(_p(x, et) for x in v)
    if t == 10:
        return b''.join(bytes([_tid(x)]) + _s(k) + _p(x, _tid(x)) for k, x in v.items()) + b'\0'
def dump(root, name=''): return b'\x0a' + _s(name) + _p(root, 10)
def load(b, off=0):
    pos = [off]
    def u(f):
        n = struct.calcsize('<'+f); r = struct.unpack_from('<'+f, b, pos[0])[0]; pos[0] += n; return r
    def s():
        n = u('H'); r = b[pos[0]:pos[0]+n].decode('utf8', 'replace'); pos[0] += n; return r
    def p(t):
        if t == 1: return Byte(u('b'))
        if t == 2: return Short(u('h'))
        if t == 3: return u('i')
        if t == 4: return Long(u('q'))
        if t == 5: return u('f')
        if t == 6: return Double(u('d'))
        if t == 7: return TList([Byte(u('b')) for _ in range(u('i'))], 1)
        if t == 8: return s()
        if t == 9:
            et = u('b'); n = u('i'); return TList([p(et) for _ in range(n)], et)
        if t == 10:
            d = {}
            while True:
                t2 = u('b')
                if t2 == 0: return d
                k = s(); d[k] = p(t2)
        if t == 11: return TList([u('i') for _ in range(u('i'))], 3)
        raise ValueError(t)
    assert u('b') == 10; n = s(); return n, p(10)
