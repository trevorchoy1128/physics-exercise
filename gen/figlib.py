# 新題共用圖件（TikZ 片段），各章 gen/<章>/*.py 都可以 import。
# 用法：import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from figlib import *


def thermometer(x, y, length=2.2, level=0.55, black_bulb=True, label=None, label_side='above'):
    """直立玻璃液體溫度計。(x, y) 是玻璃泡中心；level：液柱高度佔刻度部分的比例。"""
    import math
    r, w = 0.15, 0.075
    top = y + length
    a = math.degrees(math.acos(w / r))
    jy = y + r * math.sin(math.radians(a))
    s = (r'\draw[line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=0,end angle=180,radius=%.3f] -- (%.3f,%.3f) '
         r'arc[start angle=%.2f,end angle=%.2f,radius=%.3f] -- cycle;') % (x + w, jy, x + w, top - w, w, x - w, jy, 180 - a, 360 + a, r)
    s += r'\fill (%.3f,%.3f) circle (%.3f);' % (x, y, r - 0.035)
    y0 = y + r * 0.5
    y1 = jy + 0.2 + level * (top - jy - 0.45)
    s += r'\fill (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.028, y0, x + 0.028, y1)
    n = 10
    for i in range(n + 1):
        yy = jy + 0.2 + i * (top - jy - 0.45) / n
        s += r'\draw[line width=0.3pt] (%.3f,%.3f) -- ++(%.3f,0);' % (x + w, yy, 0.1 if i % 5 == 0 else 0.055)
    if label:
        if label_side == 'above':
            s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, top, label)
        else:
            s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (label_side, x - w if label_side == 'left' else x + w + 0.1, (jy + top) / 2, label)
    return s


def bulb(x, y, scale=1.0, rays=False):
    """鎢絲燈泡（圖像，不是電路符號）。(x, y) 是玻璃泡中心，燈頭向下。rays=True 時加幾條短光線。"""
    import math
    k = scale
    R = 0.42 * k
    P = lambda a: (R * math.cos(math.radians(a)), R * math.sin(math.radians(a)))
    L, Rr = P(215), P(-35)
    s = r'\begin{scope}[shift={(%.3f,%.3f)}]' % (x, y)
    s += (r'\draw[line width=0.7pt] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) '
          r'arc[start angle=215,end angle=-35,radius=%.3f] .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f);') % (
        -0.15 * k, -0.62 * k, -0.15 * k, -0.48 * k, L[0] + 0.05 * k, L[1] - 0.12 * k, L[0], L[1],
        R, Rr[0] - 0.05 * k, Rr[1] - 0.12 * k, 0.15 * k, -0.48 * k, 0.15 * k, -0.62 * k)
    s += r'\draw[line width=0.6pt] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (-0.17 * k, -0.62 * k, 0.17 * k, -0.9 * k)
    for i in range(3):
        yy = -0.66 * k - i * 0.075 * k
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (-0.17 * k, yy, 0.17 * k, yy - 0.05 * k)
    s += r'\fill (%.3f,%.3f) rectangle (%.3f,%.3f);' % (-0.07 * k, -0.9 * k, 0.07 * k, -0.97 * k)
    s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        -0.06 * k, -0.62 * k, -0.16 * k, 0.0, 0.06 * k, -0.62 * k, 0.16 * k, 0.0)
    zz = ' -- '.join('(%.3f,%.3f)' % (-0.16 * k + i * 0.04 * k, (0.07 * k if i % 2 else 0.0)) for i in range(9))
    s += r'\draw[line width=0.5pt] %s;' % zz
    if rays:
        for ang in (-20, 10, 40, 70, 110, 140, 170, 200):
            c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            s += r'\draw[line width=0.5pt] (%.3f,%.3f) -- (%.3f,%.3f);' % ((R + 0.1 * k) * c, (R + 0.1 * k) * sn, (R + 0.3 * k) * c, (R + 0.3 * k) * sn)
    return s + r'\end{scope}'
