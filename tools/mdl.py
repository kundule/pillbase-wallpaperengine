#!/usr/bin/env python3
"""Parse a WE puppet .mdl (MDLV0019 / MDLS0002 / MDLA0005) and print a summary: mdl.py <file> [-v]"""
import struct, sys
b = open(sys.argv[1], 'rb').read(); V = '-v' in sys.argv
o = 0
def u32():
    global o; v = struct.unpack_from('<I', b, o)[0]; o += 4; return v
def i32():
    global o; v = struct.unpack_from('<i', b, o)[0]; o += 4; return v
def u16():
    global o; v = struct.unpack_from('<H', b, o)[0]; o += 2; return v
def f32(n=1):
    global o; v = struct.unpack_from('<%df' % n, b, o); o += 4 * n; return v
def s():
    global o; e = b.index(b'\0', o); v = b[o:e].decode('latin1'); o = e + 1; return v
tag = s(); ver = int(tag[4:]); print('tag', tag)
flag = u32(); skins = u32(); meshes = u32(); print('flag %x skins %d meshes %d' % (flag, skins, meshes))
for m in range(meshes):
    mats = [s() for _ in range(skins)]
    fa = u32(); extra = u32() if fa & 2 else None
    aabb = f32(6) if ver >= 17 else None
    vflag = u32() if ver > 14 else flag
    stride = 12 + (12 if vflag & 2 else 0) + (16 if vflag & 4 else 0) + (4 if vflag & 0x10000 else 0) \
        + (16 if vflag & 0x800000 else 0) + (16 if vflag & 0x1000000 else 0) + (8 if vflag & 0x28 else 0) + (8 if vflag & 0x20 else 0)
    vbytes = u32(); nv = vbytes / stride
    print('mesh', m, mats, 'flagA %x extra %s aabb %s vflag %x stride %d vbytes %d nverts %s' % (fa, extra, aabb, vflag, stride, vbytes, nv))
    vstart = o; o += vbytes
    ibytes = u32(); print('  ibytes', ibytes, 'tris', ibytes / 6); o += ibytes
    if V:
        for k in range(min(4, int(nv))):
            print('  v', struct.unpack_from('<3f4I4f2f', b, vstart + k * stride) if stride == 52 else b[vstart+k*stride:vstart+(k+1)*stride].hex())
print('after meshes at', o, 'next', b[o:o+9])
while o < len(b) - 1:
    t = b[o:o+8].decode('latin1')
    if t.startswith('MDLS'):
        s(); end = u32(); nb = u16(); pad = u16(); print(t, 'end', end, 'bones', nb, 'pad', pad)
        for k in range(nb):
            name = s(); sim = i32(); par = u32(); msz = u32(); mat = f32(16); js = s()
            print('  bone', k, repr(name), 'sim', sim, 'parent', par if par != 0xffffffff else -1, 'msz', msz, 'M', [round(x, 3) for x in mat], 'json', js[:60])
        print('  extras at', o, 'bytes to end', end - o, b[o:end].hex()[:200]); o = end
    elif t.startswith('MDLA'):
        s(); end = u32(); na = u32(); print(t, 'end', end, 'anims', na)
        av = int(t[4:])
        for k in range(na):
            aid = i32(); unk = u32(); name = s()
            if name == '': name = s()
            mode = s(); fps = f32()[0]; ln = i32(); fl = u32(); nt = u32()
            print('  anim id', aid, 'unk', unk, repr(name), mode, 'fps', fps, 'len', ln, 'flags', fl, 'tracks', nt)
            for tr in range(nt):
                tu = i32(); sz = u32(); nfr = sz / 36
                fr = [f32(9) for _ in range(int(sz // 36))]
                import math
                rng = [round(max(f[c] for f in fr) - min(f[c] for f in fr), 3) for c in range(9)]
                if any(rng): print('    track', tr, 'RANGE', rng)
                if V: print('    track', tr, 'unk', tu, 'size', sz, 'frames', nfr, 'f0', [round(x, 3) for x in fr[0]], 'fN', [round(x, 3) for x in fr[-1]])
            if av >= 3:
                a0 = u32(); cnt = u32(); recs = []
                for r in range(cnt):
                    flag8 = b[o]; o += 1; sz = u32(); vals = f32(sz // 4); recs.append((flag8, sz, vals[:3], vals[-2:]))
                tail = b[o:o + 26 + 3 * cnt]; o += 26 + 3 * cnt
                print('    trans u32', a0, 'count', cnt, recs, 'tail nonzero' if any(tail) else 'tail zero')
        print('  rest to end', end - o); o = end
    else:
        print('unknown at', o, b[o:o+16]); break
print('final', o, len(b), b[o:])
