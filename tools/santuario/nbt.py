# Escritor mínimo de NBT (formato de estrutura do Minecraft), gzip.
import struct, gzip
class Byte(int): pass
class Short(int): pass
class Float(float): pass
class IntArray(list): pass
def _tag(v):
    if isinstance(v, bool) or isinstance(v, Byte): return 1
    if isinstance(v, Short): return 2
    if isinstance(v, int): return 3
    if isinstance(v, Float): return 5
    if isinstance(v, float): return 6
    if isinstance(v, str): return 8
    if isinstance(v, IntArray): return 11
    if isinstance(v, list): return 9
    if isinstance(v, dict): return 10
    raise TypeError(type(v))
def _str(s): b = s.encode('utf-8'); return struct.pack('>H', len(b)) + b
def _payload(v):
    t = _tag(v)
    if t == 1: return struct.pack('>b', int(v))
    if t == 2: return struct.pack('>h', v)
    if t == 3: return struct.pack('>i', v)
    if t == 5: return struct.pack('>f', v)
    if t == 6: return struct.pack('>d', v)
    if t == 8: return _str(v)
    if t == 11: return struct.pack('>i', len(v)) + b''.join(struct.pack('>i', x) for x in v)
    if t == 9:
        et = _tag(v[0]) if v else 0
        return struct.pack('>bi', et, len(v)) + b''.join(_payload(x) for x in v)
    if t == 10:
        out = b''
        for k, x in v.items(): out += struct.pack('>b', _tag(x)) + _str(k) + _payload(x)
        return out + b'\x00'
def write(path, root):
    data = struct.pack('>b', 10) + _str('') + _payload(root)
    with gzip.open(path, 'wb') as f: f.write(data)
