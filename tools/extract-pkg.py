#!/usr/bin/env python3
"""Extract a Wallpaper Engine scene.pkg (PKGV) into a directory: extract-pkg.py <scene.pkg> <outdir>"""
import os
import struct
import sys

data = open(sys.argv[1], 'rb').read()
offset = 0
n = struct.unpack_from('<I', data, offset)[0]; offset += 4 + n
count = struct.unpack_from('<I', data, offset)[0]; offset += 4
entries = []
for _ in range(count):
    n = struct.unpack_from('<I', data, offset)[0]; offset += 4
    name = data[offset:offset + n].decode(); offset += n
    start, length = struct.unpack_from('<II', data, offset); offset += 8
    entries.append((name, start, length))
out = os.path.realpath(sys.argv[2])
for name, start, length in entries:
    path = os.path.realpath(os.path.join(out, name))
    if not path.startswith(out + os.sep):
        continue
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data[offset + start:offset + start + length])
print(len(entries), 'files')
