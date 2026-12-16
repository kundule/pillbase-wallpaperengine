#!/usr/bin/env python3
"""usage: colorcount.py <png>  — counts the red (cover A) and blue (cover B) test-cover pixels"""
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB'); w, h = im.size; px = im.load()
def count(pred):
    xs = []; ys = []
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            if pred(px[x, y]): xs.append(x); ys.append(y)
    return len(xs), (min(xs), min(ys), max(xs), max(ys)) if xs else None
print('red ', *count(lambda p: p[0] > 200 and p[1] < 50 and p[2] < 50))
print('blue', *count(lambda p: p[2] > 200 and p[0] < 50 and p[1] < 70))
