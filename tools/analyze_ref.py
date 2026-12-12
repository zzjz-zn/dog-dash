#!/usr/bin/env python3
"""把参考图拆成结构：是否灰度、横线/竖线位置、大的空白与实心块。"""

import sys
from PIL import Image

path = sys.argv[1]
im = Image.open(path).convert("RGB")
w, h = im.size
px = im.load()

# 1) 是否近似灰度
maxdiff = 0
for y in range(0, h, 7):
    for x in range(0, w, 7):
        r, g, b = px[x, y]
        maxdiff = max(maxdiff, abs(r - g), abs(g - b), abs(r - b))
print("尺寸 %dx%d  最大通道差 %d  %s" % (w, h, maxdiff, "≈灰度" if maxdiff < 22 else "有颜色"))

g = im.convert("L")
gp = g.load()
mean = sum(gp[x, y] for y in range(0, h, 4) for x in range(0, w, 4)) / ((w // 4) * (h // 4))
print("平均亮度 %.1f（0=黑 255=白）" % mean)

# 2) 行墨迹：每行暗像素数
rows = []
for y in range(h):
    n = sum(1 for x in range(0, w, 2) if gp[x, y] < 128)
    rows.append(n * 2)
cols = []
for x in range(w):
    n = sum(1 for y in range(0, h, 2) if gp[x, y] < 128)
    cols.append(n * 2)

print("\n=== 近似整宽横线（行长 > 60%% 宽） ===")
for y in range(h):
    if rows[y] > w * 0.6:
        print("  y=%4d  (%d px 宽)" % (y, rows[y]))

print("\n=== 近似整高竖线（行高 > 35%% 高） ===")
for x in range(w):
    if cols[x] > h * 0.35:
        print("  x=%4d  (%d px 高)" % (x, cols[x]))

# 3) 内容带：连续有墨迹的行区间
print("\n=== 水平内容带（每带的首末行、起始高度） ===")
bands, start = [], None
for y in range(h):
    on = rows[y] > 3
    if on and start is None:
        start = y
    elif not on and start is not None:
        if y - start >= 6:
            bands.append((start, y - 1))
        start = None
if start is not None:
    bands.append((start, h - 1))
for i, (a, b) in enumerate(bands):
    print("  #%02d  y %4d-%4d  高 %3d" % (i, a, b, b - a + 1))
