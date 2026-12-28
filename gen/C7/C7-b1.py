# C7 新題 批次 C7-b1：聲音的本質；聲速與回聲
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from figlib import thermometer, bulb  # noqa: F401  （本批次沒有用到溫度計及燈泡）

TOPICS = {'nature': {'zh': '聲音的本質', 'en': 'Nature of sound'},
          'echo': {'zh': '聲速與回聲', 'en': 'Speed of sound and echoes'}}

VA = 340.0      # 空氣
VW = 1500.0     # 水


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
    from decimal import Decimal, ROUND_HALF_UP
    if x == 0:
        return '0'
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if abs(v) >= Decimal(10) ** (e + 1):
        d -= 1
        v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (max(d, 0), v)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARR = r'-{Stealth[length=2.2mm]}'
DARR = r'{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}'


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (DARR, x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.3) (%.3f,%.3f) -- ++(0,0.3);' % (x1, y - 0.15, x2, y - 0.15))


def dimv(x, y1, y2, lab, pos='right'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (DARR, x, y1, x, y2, pos, lab)


def person(x, y, s=1.0):
    """站立的人形（腳在 (x,y)）。"""
    return (r'\draw[line width=0.8pt] (%.3f,%.3f) circle (%.3f);' % (x, y + 1.45 * s, 0.13 * s) +
            r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + 1.32 * s, x, y + 0.72 * s) +
            r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.2 * s, y, x, y + 0.72 * s, x + 0.2 * s, y) +
            r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.26 * s, y + 0.9 * s, x, y + 1.15 * s, x + 0.26 * s, y + 0.9 * s))


def wallv(x, y0, y1, side=1):
    """垂直牆（粗線）及斜線陰影；side=1 陰影在右，-1 在左。"""
    s = r'\draw[line width=1.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y0, x, y1)
    n = int((y1 - y0) / 0.25)
    for i in range(n):
        yy = y0 + 0.05 + i * 0.25
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, yy, x + side * 0.2, yy + 0.2)
    return s


def groundh(x0, x1, y, below=True):
    s = r'\draw[line width=1.0pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y, x1, y)
    n = int((x1 - x0) / 0.3)
    d = -1 if below else 1
    for i in range(n):
        xx = x0 + 0.05 + i * 0.3
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xx, y, xx + 0.2, y + d * 0.2)
    return s


def label(x0, y0, x1, y1, txt, pos):
    """引線標籤：由 (x0,y0) 拉線到 (x1,y1) 放字。"""
    return r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[%s,inner sep=2pt,text=black] {%s};' % (x0, y0, x1, y1, pos, txt)


def tab(rows, widths, rh=0.62, bold_first=True):
    """rows: [[cell,...],...]；widths: 每欄闊度。"""
    W = sum(widths)
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    x = 0
    for w in widths[:-1]:
        x += w
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, row in enumerate(rows):
        y = -(r + 0.5) * rh
        x = 0
        for c, v in enumerate(row):
            b += r'\node at (%.2f,%.2f) {%s};' % (x + widths[c] / 2, y, v)
            x += widths[c]
    return b + END


def belljar(L, dev='bell', mic=False):
    """鐘罩實驗。dev='bell' 電鈴（接電源）；'alarm' 會響及閃燈的警報器。"""
    t = {'zh': {'jar': '鐘罩', 'bell': '電鈴', 'alarm': '警報器（會響\\\\及閃燈）', 'pump': '真空泵', 'pw': '接電源',
                'rub': '橡皮圈', 'mic': '咪高峰', 'meter': '讀數器'},
         'en': {'jar': 'bell jar', 'bell': 'electric bell', 'alarm': 'alarm (sounds\\\\and flashes)', 'pump': 'vacuum\\\\pump',
                'pw': 'to power supply', 'rub': 'rubber band', 'mic': 'microphone', 'meter': 'meter'}}[L]
    b = PIC
    b += r'\fill[gray!25] (-1.9,0) rectangle (1.9,0.25); \draw (-1.9,0) rectangle (1.9,0.25);'
    b += r'\draw[line width=1.0pt] (-1.3,0.25) -- (-1.3,2.3) arc[start angle=180,end angle=0,radius=1.3] -- (1.3,0.25);'
    b += r'\draw[fill=gray!40] (-0.15,3.6) rectangle (0.15,3.8);'
    # 橡皮圈（鋸齒）
    zz = ' -- '.join('(%.3f,%.3f)' % ((0.07 if i % 2 else -0.07) if 0 < i < 8 else 0, 3.6 - i * 0.1) for i in range(9))
    b += r'\draw[line width=0.5pt] %s;' % zz
    if dev == 'bell':
        b += r'\draw[fill=white] (-0.35,2.0) rectangle (0.35,2.8);'
        b += r'\draw[line width=0.8pt,fill=gray!35] (-0.45,1.25) arc[start angle=180,end angle=0,radius=0.45] -- cycle;'
        b += r'\draw[line width=0.6pt] (0.2,2.0) -- (0.32,1.62); \fill (0.34,1.57) circle (0.07);'
        b += r'\draw[line width=0.4pt] (-0.1,2.0) -- (-0.1,1.7);'
        b += r'\draw[line width=0.5pt] (0.35,2.6) -- (0.85,2.6) -- (0.85,0.25) (0.35,2.4) -- (0.7,2.4) -- (0.7,0.25);'
        b += r'\draw[line width=0.5pt] (0.85,0) -- (0.85,-0.45) -- (2.4,-0.45) (0.7,0) -- (0.7,-0.6) -- (2.4,-0.6);'
        b += r'\node[right,inner sep=2pt] at (2.4,-0.52) {%s};' % t['pw']
        b += label(-0.35, 2.5, -2.2, 2.9, t['bell'], 'left')
    else:
        b += r'\draw[fill=white] (-0.45,1.6) rectangle (0.45,2.8);'
        b += r'\draw[fill=gray!20] (0,2.45) circle (0.17);'
        for a in (30, 90, 150):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (0.22 * c, 2.45 + 0.22 * s, 0.32 * c, 2.45 + 0.32 * s)
        b += r'\foreach \y in {1.8,1.95,2.1} {\draw[line width=0.4pt] (-0.25,\y) -- (0.25,\y);}'
        b += label(-0.45, 2.2, -2.2, 2.6, t['alarm'], 'left,align=center')
    b += label(0.04, 3.15, 1.0, 4.1, t['rub'], 'right')
    b += label(0.92, 3.2, 2.0, 3.5, t['jar'], 'right')
    # 真空泵（左方）
    b += r'\draw[line width=0.7pt] (-1.0,0) -- (-1.0,-0.5) -- (-2.6,-0.5) (-0.85,0) -- (-0.85,-0.65) -- (-2.6,-0.65);'
    b += r'\draw[thick,fill=white] (-4.0,-1.1) rectangle (-2.6,-0.05); \node[align=center] at (-3.3,-0.575) {%s};' % t['pump']
    if mic:
        b += r'\draw[line width=0.8pt] (2.6,0) -- (2.6,1.0); \draw[fill=gray!30] (2.6,1.18) circle (0.18);'
        b += r'\draw (2.3,0) -- (2.9,0);'
        b += r'\node[above,inner sep=2pt] at (2.6,1.36) {%s};' % t['mic']
        b += r'\draw[line width=0.5pt] (2.6,0.55) -- (3.2,0.55); \draw[thick,fill=white] (3.2,0.2) rectangle (4.4,0.9); \node at (3.8,0.55) {%s};' % t['meter']
    return b + END


def fork_ball(L):
    t = {'zh': ('乒乓球', '絲線', '音叉'), 'en': ('table-tennis ball', 'thread', 'tuning fork')}[L]
    b = PIC
    b += r'\draw[line width=1.2pt] (-1.2,0) -- (-1.2,3.2) -- (1.5,3.2); \fill[gray!40] (-1.7,-0.12) rectangle (-0.7,0); \draw (-1.7,-0.12) rectangle (-0.7,0);'
    b += r'\draw[line width=0.4pt] (1.5,3.2) -- (1.5,1.72); \draw[fill=white] (1.5,1.55) circle (0.17);'
    # 音叉：左臂 x=1.72，右臂 x=2.02
    b += r'\draw[line width=1.6pt] (1.72,2.1) -- (1.72,1.0) arc[start angle=180,end angle=360,radius=0.15] -- (2.02,2.1);'
    b += r'\draw[line width=1.6pt] (1.87,0.85) -- (1.87,0.15);'
    b += r'\draw[line width=0.4pt] (2.12,1.75) -- (2.22,1.85) (2.12,1.55) -- (2.27,1.6) (2.12,1.35) -- (2.22,1.3);'
    b += label(1.36, 1.6, 0.35, 1.0, t[0], 'below')
    b += label(1.5, 2.6, 0.9, 2.6, t[1], 'left')
    b += label(1.95, 0.5, 2.8, 0.5, t[2], 'right')
    return b + END


def drum(L):
    t = {'zh': ('米粒', '鼓皮', '鼓棒'), 'en': ('rice grains', 'drum skin', 'drumstick')}[L]
    b = PIC
    b += r'\draw[line width=0.9pt,fill=gray!15] (-1.3,0) -- (-1.3,1.2) arc[start angle=180,end angle=360,x radius=1.3,y radius=0.32] -- (1.3,0) arc[start angle=360,end angle=180,x radius=1.3,y radius=0.32] -- cycle;'
    b += r'\draw[line width=0.9pt,fill=white] (0,1.2) ellipse (1.3 and 0.32);'
    for (x, y) in [(-0.6, 1.25), (-0.25, 1.1), (0.15, 1.3), (0.5, 1.15), (-0.1, 1.38), (0.75, 1.3), (-0.8, 1.12), (0.3, 1.02)]:
        b += r'\fill (%.2f,%.2f) ellipse (0.05 and 0.028);' % (x, y)
    b += r'\draw[line width=2pt] (2.3,2.5) -- (1.0,1.45); \fill (1.0,1.45) circle (0.09);'
    b += label(0.15, 1.3, -0.4, 2.3, t[0], 'above')
    b += label(-1.05, 1.1, -2.0, 1.6, t[1], 'left')
    b += label(1.95, 2.22, 2.6, 1.8, t[2], 'right')
    return b + END


def spring(L, lam=3.2, nlam=2.5, A=0.27, step=0.2, labs=None, dim=None, hand=True):
    """彈簧上的縱波（側視）。密部中心在 x=λ/2+nλ，疏部中心在 x=nλ。labs: {x: 標籤}；dim=(x1,x2,文字)。"""
    k = 2 * math.pi / lam
    b = PIC
    n = int(nlam * lam / step)
    xs = []
    for i in range(n + 1):
        x0 = i * step
        xs.append(x0 + A * math.sin(k * x0))
    for x in xs:
        b += r'\draw[line width=0.6pt] (%.3f,0) ellipse (0.06 and 0.42);' % (x + 0.6)
    if hand:
        b += r'\draw[%s] (0.4,0) -- (-0.4,0); \draw[%s] (-0.4,0) -- (0.4,0);' % (ARR, ARR)
        t = {'zh': '來回推拉', 'en': 'push and pull'}[L]
        b += r'\node[left,inner sep=3pt] at (-0.4,0) {%s};' % t
    for x, s in (labs or {}).items():
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,-1.05) -- (%.3f,-0.5); \node[below,inner sep=1pt] at (%.3f,-1.05) {%s};' % (x + 0.6, x + 0.6, x + 0.6, s)
    if dim:
        x1, x2, s = dim
        b += r'\draw[gray] (%.3f,0.5) -- (%.3f,1.2) (%.3f,0.5) -- (%.3f,1.2);' % (x1 + 0.6, x1 + 0.6, x2 + 0.6, x2 + 0.6)
        b += r'\draw[%s] (%.3f,1.05) -- (%.3f,1.05) node[midway,above,inner sep=2pt] {%s};' % (DARR, x1 + 0.6, x2 + 0.6, s)
    return b + END


def dots(L, lam=1.6, nlam=3.2, A=0.16, step=0.1, rows=7, labs=None, dim=None, src=False):
    """空氣粒子分佈（某一刻）。密部中心在 x=λ/2+nλ，疏部中心在 x=nλ。"""
    k = 2 * math.pi / lam
    x0s = 0.9 if src else 0.0
    b = PIC
    if src:
        b += r'\draw[thick,fill=white] (-0.2,-0.5) rectangle (0.25,0.5); \draw[thick,fill=gray!20] (0.25,0.25) -- (0.65,0.7) -- (0.65,-0.7) -- (0.25,-0.25) -- cycle;'
    n = int(nlam * lam / step)
    for i in range(n + 1):
        xe = i * step
        x = xe + A * math.sin(k * xe) + x0s
        for j in range(rows):
            y = -0.6 + j * 1.2 / (rows - 1) + (0.03 if (i % 2) else -0.03)
            b += r'\fill (%.3f,%.3f) circle (0.022);' % (x, y)
    for x, s in (labs or {}).items():
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,-1.25) -- (%.3f,-0.72); \node[below,inner sep=1pt] at (%.3f,-1.25) {%s};' % (x + x0s, x + x0s, x + x0s, s)
    if dim:
        x1, x2, s = dim
        b += r'\draw[gray] (%.3f,0.7) -- (%.3f,1.25) (%.3f,0.7) -- (%.3f,1.25);' % (x1 + x0s, x1 + x0s, x2 + x0s, x2 + x0s)
        b += r'\draw[%s] (%.3f,1.1) -- (%.3f,1.1) node[midway,above,inner sep=2pt] {%s};' % (DARR, x1 + x0s, x2 + x0s, s)
    return b + END


def rail(L, Llab):
    t = {'zh': ('工人', '學生', '鋼軌', '（圖並非按比例繪畫）'), 'en': ('worker', 'student', 'steel rail', '(not to scale)')}[L]
    b = PIC
    b += r'\fill[gray!30] (0.6,0.0) rectangle (8.4,0.18); \draw (0.6,0.0) rectangle (8.4,0.18);'
    for i in range(14):
        x = 0.9 + i * 0.56
        b += r'\draw[fill=white] (%.2f,-0.14) rectangle (%.2f,0.0);' % (x - 0.12, x + 0.12)
    b += person(0.15, 0.0)
    b += r'\draw[line width=0.8pt] (0.41,0.9) -- (0.62,0.3); \draw[fill=gray!60] (0.5,0.2) rectangle (0.76,0.36);'
    b += r'\node[above,inner sep=2pt] at (0.15,1.6) {%s};' % t[0]
    # 學生跪下聽（簡化：人形在右端，頭靠近鋼軌）
    b += r'\draw[line width=0.8pt] (8.62,0.28) circle (0.13);'
    b += r'\draw[line width=0.8pt] (8.74,0.36) -- (9.35,0.8) -- (9.42,0.0) -- (9.95,0.0) (8.98,0.53) -- (8.85,0.0);'
    b += r'\node[above,inner sep=2pt] at (9.2,0.9) {%s};' % t[1]
    b += label(4.5, 0.18, 4.8, 0.8, t[2], 'right')
    b += dimh(0.6, 8.4, -0.55, Llab)
    b += r'\node[font=\footnotesize] at (4.5,-1.3) {%s};' % t[3]
    return b + END


def clapwall(L, dlab, who=None, wall='wall'):
    t = {'zh': {'wall': '牆', 'cliff': '峭壁', 'bld': '大廈', 'nts': '（圖並非按比例繪畫）'},
         'en': {'wall': 'wall', 'cliff': 'cliff', 'bld': 'building', 'nts': '(not to scale)'}}[L]
    b = PIC + groundh(-0.4, 7.4, 0)
    b += person(0.5, 0.0)
    if who:
        b += r'\node[above,inner sep=2pt] at (0.5,1.6) {%s};' % who
    b += wallv(7.0, 0.0, 2.6)
    b += r'\node[above,inner sep=2pt] at (7.0,2.6) {%s};' % t[wall]
    b += ray(1.0, 1.2, 6.8, 1.2) + ray(6.8, 0.8, 1.0, 0.8)
    b += dimh(0.5, 7.0, -0.65, dlab)
    b += r'\node[font=\footnotesize] at (3.75,-1.35) {%s};' % t['nts']
    return b + END


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def cliffs(L, xp=3.0, W=8.0, d1=None, d2=None, dall=None):
    t = {'zh': ('峭壁 X', '峭壁 Y', '（圖並非按比例繪畫）'), 'en': ('cliff X', 'cliff Y', '(not to scale)')}[L]
    b = PIC + groundh(0, W, 0)
    b += wallv(0, 0, 2.8, side=-1) + wallv(W, 0, 2.8, side=1)
    b += r'\node[above,inner sep=2pt] at (0,2.8) {%s}; \node[above,inner sep=2pt] at (%.2f,2.8) {%s};' % (t[0], W, t[1])
    b += person(xp, 0.0)
    b += r'\node[above,inner sep=2pt] at (%.2f,1.6) {P};' % xp
    y = -0.6
    if d1:
        b += dimh(0, xp, y, d1)
    if d2:
        b += dimh(xp, W, y, d2)
    if dall:
        b += dimh(0, W, -1.4 if (d1 or d2) else y, dall)
    b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (W / 2, -2.05 if (dall and (d1 or d2)) else -1.3, t[2])
    return b + END


def mics(L, dlab, src=True, tlab=None):
    t = {'zh': ('計時器', '咪高峰 A', '咪高峰 B', '聲源 S'), 'en': ('timer', 'microphone A', 'microphone B', 'source S')}[L]
    b = PIC + r'\draw[line width=0.8pt] (-1.4,0) -- (8.0,0);'
    for x, s in ((2.0, t[1]), (6.5, t[2])):
        b += r'\draw[line width=0.8pt] (%.2f,0) -- (%.2f,0.6); \draw[fill=gray!30] (%.2f,0.78) circle (0.18);' % (x, x, x)
        b += r'\node[below,inner sep=3pt] at (%.2f,0) {%s};' % (x, s)
    b += r'\draw[line width=0.5pt] (2.0,0.96) -- (2.0,1.6) -- (3.4,1.6) (6.5,0.96) -- (6.5,1.6) -- (5.1,1.6);'
    b += r'\draw[thick,fill=white] (3.4,1.2) rectangle (5.1,2.0); \node at (4.25,1.6) {%s};' % t[0]
    if src:
        b += r'\draw[fill=gray!50] (-0.85,0) rectangle (-0.35,0.25); \draw[fill=gray!50] (-0.8,0.32) rectangle (-0.4,0.55);'
        b += r'\node[below,inner sep=3pt] at (-0.6,0) {%s};' % t[3]
    b += dimh(2.0, 6.5, -0.85, dlab)
    return b + END


def rod(L, dlab):
    t = {'zh': ('鋼棒', '感應器 A', '感應器 B', '計時器', '敲擊'), 'en': ('steel rod', 'sensor A', 'sensor B', 'timer', 'strike')}[L]
    b = PIC + r'\fill[gray!20] (0,0) rectangle (8,0.32); \draw (0,0) rectangle (8,0.32);'
    b += r'\draw[%s,thick] (-1.0,0.16) -- (-0.08,0.16); \node[left,inner sep=2pt] at (-1.0,0.16) {%s};' % (ARR, t[4])
    for x, s in ((1.6, t[1]), (6.4, t[2])):
        b += r'\draw[fill=white] (%.2f,0.32) rectangle (%.2f,0.62);' % (x - 0.2, x + 0.2)
        b += r'\node[above,inner sep=2pt] at (%.2f,0.62) {%s};' % (x - 0.9 if x < 4 else x + 0.9, s)
    b += r'\draw[line width=0.5pt] (1.6,0.62) -- (1.6,1.6) -- (3.2,1.6) (6.4,0.62) -- (6.4,1.6) -- (4.8,1.6);'
    b += r'\draw[thick,fill=white] (3.2,1.25) rectangle (4.8,1.95); \node at (4.0,1.6) {%s};' % t[3]
    b += r'\node[below,inner sep=3pt] at (4.0,0) {%s};' % t[0]
    b += dimh(1.6, 6.4, -0.75, dlab)
    return b + END


def ship(L, steps=None):
    """船在海面，海床；steps=[('X',深度標籤,x), ...]"""
    t = {'zh': ('海面', '海床', '（圖並非按比例繪畫）'), 'en': ('sea surface', 'seabed', '(not to scale)')}[L]
    b = PIC
    wv = ' '.join('(%.2f,%.3f)' % (x / 10, 0.05 * math.sin(x * 1.3)) for x in range(0, 91))
    b += r'\draw[line width=0.6pt] plot[smooth] coordinates {%s};' % wv
    b += r'\node[right,inner sep=2pt] at (9.0,0) {%s};' % t[0]
    b += r'\draw[thick,fill=gray!30] (1.0,0) -- (2.8,0) -- (3.1,0.45) -- (0.7,0.45) -- cycle; \draw[thick,fill=white] (1.4,0.45) rectangle (2.3,0.85); \node[above,inner sep=2pt] at (1.85,0.85) {X};'
    b += groundh(0, 9.0, -3.0)
    b += r'\node[right,inner sep=2pt] at (9.0,-3.0) {%s};' % t[1]
    b += ray(1.75, -0.05, 1.75, -2.95) + ray(2.05, -2.95, 2.05, -0.05)
    b += r'\node[font=\footnotesize] at (4.5,-3.7) {%s};' % t[2]
    return b + END


def car_wall(L, vlab, dlab=None, away=False):
    t = {'zh': ('峭壁', '（圖並非按比例繪畫）'), 'en': ('cliff', '(not to scale)')}[L]
    b = PIC + groundh(-0.4, 8.4, 0)
    b += r'\draw[thick,fill=gray!20] (0,0.25) -- (0,0.75) -- (0.5,0.75) -- (0.85,1.15) -- (1.75,1.15) -- (2.1,0.75) -- (2.5,0.75) -- (2.5,0.25) -- cycle;'
    b += r'\draw[thick,fill=white] (0.55,0.22) circle (0.22) (1.95,0.22) circle (0.22);'
    if away:
        b += r'\draw[thick,%s] (0.0,1.55) -- (-1.2,1.55) node[left] {%s};' % (ARR, vlab)
    else:
        b += r'\draw[thick,%s] (2.5,1.55) -- (3.7,1.55) node[right] {%s};' % (ARR, vlab)
    b += wallv(8.0, 0, 2.8)
    b += r'\node[above,inner sep=2pt] at (8.0,2.8) {%s};' % t[0]
    if dlab:
        b += dimh(2.5, 8.0, -0.6, dlab)
    b += r'\node[font=\footnotesize] at (4.0,%.2f) {%s};' % (-1.35 if dlab else -0.6, t[1])
    return b + END


def ceiling(L):
    t = {'zh': ('超聲波感應器', '天花板', '地面'), 'en': ('ultrasonic sensor', 'ceiling', 'floor')}[L]
    b = PIC + groundh(-1.0, 3.0, 3.0, below=False) + groundh(-1.0, 3.0, 0.0)
    b += r'\draw[thick,fill=gray!30] (-0.25,2.75) rectangle (0.25,3.0);'
    b += label(0.25, 2.88, 1.2, 2.5, t[0], 'right')
    b += r'\node[left,inner sep=3pt] at (-1.0,3.0) {%s}; \node[left,inner sep=3pt] at (-1.0,0) {%s};' % (t[1], t[2])
    b += person(0.0, 0.0, s=1.15)
    b += dimv(-0.75, 0.0, 2.75, r'2.50 m', pos='left')
    return b + END


def cups(L):
    t = {'zh': ('紙杯 A', '紙杯 B', '拉緊的線'), 'en': ('paper cup A', 'paper cup B', 'taut string')}[L]
    b = PIC
    b += r'\draw[thick,fill=gray!15] (0,0.45) -- (0.7,0.3) -- (0.7,-0.3) -- (0,-0.45) -- cycle;'
    b += r'\draw[thick,fill=gray!15] (7.0,0.45) -- (6.3,0.3) -- (6.3,-0.3) -- (7.0,-0.45) -- cycle;'
    b += r'\draw[line width=0.6pt] (0.7,0) -- (6.3,0);'
    b += r'\node[below,inner sep=4pt] at (0.35,-0.45) {%s}; \node[below,inner sep=4pt] at (6.65,-0.45) {%s};' % (t[0], t[1])
    b += r'\node[above,inner sep=3pt] at (3.5,0) {%s};' % t[2]
    return b + END


def speaker_candle(L):
    t = {'zh': ('揚聲器', '燭火'), 'en': ('loudspeaker', 'candle flame')}[L]
    b = PIC
    b += r'\draw[thick,fill=white] (-0.3,-0.55) rectangle (0.2,0.55); \draw[thick,fill=gray!20] (0.2,0.28) -- (0.7,0.8) -- (0.7,-0.8) -- (0.2,-0.28) -- cycle;'
    b += r'\node[below,inner sep=3pt] at (0.2,-0.85) {%s};' % t[0]
    b += r'\draw[thick,fill=white] (2.75,-1.4) rectangle (3.05,-0.1); \draw (2.9,-0.1) -- (2.9,0.02);'
    b += r'\draw[fill=gray!40] (2.9,0.02) .. controls (2.78,0.15) and (2.8,0.35) .. (2.9,0.55) .. controls (3.0,0.35) and (3.02,0.15) .. (2.9,0.02);'
    b += r'\draw[thick] (2.3,-1.4) -- (3.5,-1.4);'
    b += label(3.0, 0.35, 3.6, 0.7, t[1], 'right')
    return b + END


def speaker_dots(L):
    """揚聲器前方空氣粒子（NQ16）。"""
    t = {'zh': ('揚聲器的紙盆', 'P'), 'en': ('loudspeaker cone', 'P')}[L]
    lam, A, step = 1.8, 0.16, 0.1
    k = 2 * math.pi / lam
    b = PIC
    b += r'\draw[thick,fill=white] (-0.6,-0.55) rectangle (-0.1,0.55); \draw[thick,fill=gray!20] (-0.1,0.28) -- (0.4,0.8) -- (0.4,-0.8) -- (-0.1,-0.28) -- cycle;'
    b += label(0.3, 0.7, 0.9, 1.25, t[0], 'right')
    n = int(2.6 * lam / step)
    for i in range(1, n + 1):
        xe = i * step
        x = 0.4 + xe + A * math.sin(k * xe)
        for j in range(7):
            y = -0.6 + j * 0.2 + (0.03 if (i % 2) else -0.03)
            b += r'\fill (%.3f,%.3f) circle (0.022);' % (x, y)
    xp = 0.4 + 1.5 * lam
    b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,-1.25) -- (%.3f,-0.72); \node[below,inner sep=1pt] at (%.3f,-1.25) {P};' % (xp, xp, xp)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tabs(rz, re_, widths, rh=0.62):
    return {'fig_zh': tab(rz, widths, rh), 'fig_en': tab(re_, widths, rh)}


# ---------------- 題目 helper ----------------
def mc(diff, topic, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        d['_chk'] = correct[0] if isinstance(correct, tuple) else correct
        d['_chk_en'] = correct[1] if isinstance(correct, tuple) else correct
    else:
        d['opts'] = opts
        d['_chk'] = correct
    d.update(kw)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def SQ(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(diff, topic, marks, lines, zh, en, az, ae):
    return {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}


U = r'm s$^{-1}$'
GIV = r'（空氣中聲速 $=340$ m s$^{-1}$）'
GIVE = r'(Speed of sound in air $=340$ m s$^{-1}$)'

Q = []

# ======================================================================
#  nature — MC（33 題）
# ======================================================================
T = 'nature'
Q += [
 mc(1, T, r'聲音是由以下哪一項產生的？', r'Sound is produced by',
    ('物體振動', 'the vibration of an object'),
    [('空氣由聲源流向耳朵', 'air flowing from the source to the ear'), ('物體的溫度升高', 'a rise in the temperature of an object'),
     ('物體發光', 'an object giving out light')], 'A',
    r'聲音由振動的物體產生。空氣粒子只在平衡位置附近來回振動，並不會由聲源流到耳朵，所以 B 錯。',
    r'Sound is produced by vibrating objects. Air particles only vibrate about their equilibrium positions; they do not flow from the source to the ear, so B is wrong.'),
 mc(1, T, r'聲音在空氣中以哪一種波的形式傳播？', r'Sound travels through air as',
    ('需要介質的縱波', 'a longitudinal wave that needs a medium'),
    [('需要介質的橫波', 'a transverse wave that needs a medium'), ('不需要介質的縱波', 'a longitudinal wave that does not need a medium'),
     ('不需要介質的橫波', 'a transverse wave that does not need a medium')], 'B',
    r'聲波中空氣粒子沿波的傳播方向振動，是縱波；聲波是機械波，必須有介質才可傳播，不能在真空中傳播。',
    r'In a sound wave the air particles vibrate along the direction of propagation, so it is longitudinal. Sound is a mechanical wave and needs a medium; it cannot travel through a vacuum.'),
 mc(1, T, r'聲音在以下哪一種物質中傳播得最快？', r'In which of the following does sound travel fastest?',
    ('鋼', 'steel'), [('空氣', 'air'), ('水', 'water'), ('二氧化碳', 'carbon dioxide')], 'C',
    r'聲速一般是固體 $>$ 液體 $>$ 氣體。鋼是固體，聲速約 5000 m s$^{-1}$，比水（約 1500 m s$^{-1}$）及氣體快得多。',
    r'In general the speed of sound is greatest in solids, then liquids, then gases. Steel is a solid (about 5000 m s$^{-1}$), much faster than water (about 1500 m s$^{-1}$) and gases.'),
 mc(2, T, r'在以下哪一種情況中，聲音不能由聲源傳到聽者？', r'In which of the following situations can sound NOT travel from the source to the listener?',
    ('在太空中相距 1 km 的兩艘太空船之間（太空船外是真空）', 'between two spacecraft 1 km apart in space (vacuum outside the spacecraft)'),
    [('隔着一道關上的木門', 'through a closed wooden door'), ('在泳池水中潛水的兩名泳客之間', 'between two swimmers diving in the water of a pool'),
     ('把耳朵貼在鐵軌上聽遠處駛來的火車', 'listening to a distant train with an ear pressed against the rail')], 'D',
    r'聲音可以在固體（木門、鐵軌）及液體（水）中傳播，但不能在真空中傳播。兩艘太空船之間沒有介質，聲音傳不過去。',
    r'Sound can travel through solids (the door, the rail) and liquids (water) but not through a vacuum. There is no medium between the two spacecraft, so the sound cannot get across.'),
 mc(2, T, r'以下哪些關於聲波和光波的描述是正確的？\\(1) 聲波是縱波，光波是橫波。\\(2) 在空氣中，光的速率比聲音的大得多。\\(3) 聲波和光波都需要介質才可傳播。',
    r'Which of the following statements about sound waves and light waves are correct?\\(1) Sound waves are longitudinal while light waves are transverse.\\(2) In air, light travels much faster than sound.\\(3) Both sound waves and light waves need a medium to travel.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'(1) 正確。(2) 正確：空氣中光速約 $3\times10^{8}$ m s$^{-1}$，聲速只約 340 m s$^{-1}$。(3) 錯誤：光是電磁波，可以在真空中傳播。',
    r'(1) Correct. (2) Correct: in air light travels at about $3\times10^{8}$ m s$^{-1}$ but sound only at about 340 m s$^{-1}$. (3) Wrong: light is an electromagnetic wave and can travel through a vacuum.'),
 mc(1, T, r'一個同時會響及閃燈的警報器懸掛在鐘罩內，如圖所示。用真空泵把鐘罩內的空氣抽走後，在鐘罩外會觀察到甚麼？',
    r'An alarm that both sounds and flashes is hung inside a bell jar as shown. After the air inside the jar is pumped out, what is observed outside the jar?',
    ('聽不到聲音，但仍看見燈光閃動', 'The sound cannot be heard but the flashing light can still be seen.'),
    [('聽不到聲音，也看不見燈光', 'Neither the sound can be heard nor the light seen.'),
     ('仍聽到聲音，但看不見燈光', 'The sound can still be heard but the light cannot be seen.'),
     ('仍聽到聲音，也看見燈光', 'Both the sound can be heard and the light seen.')], 'B',
    r'聲音需要介質傳播，空氣抽走後聲音傳不出鐘罩；光不需要介質，可以穿過真空，所以仍看見燈光。',
    r'Sound needs a medium, so once the air is removed the sound cannot get out of the jar. Light does not need a medium and passes through a vacuum, so the flashing can still be seen.',
    **figs(belljar, dev='alarm')),
 mc(2, T, r'進行鐘罩實驗時，即使長時間抽氣，仍隱約聽到微弱的鈴聲。以下哪些做法可以令聽到的鈴聲更弱？\\(1) 用柔軟的橡皮圈懸掛電鈴，使電鈴不接觸鐘罩及底座\\(2) 改用抽氣能力較強的真空泵\\(3) 增大通過電鈴的電流',
    r'In a bell-jar experiment, a faint ringing can still be heard even after pumping for a long time. Which of the following would make the ringing heard even fainter?\\(1) Hanging the bell with soft rubber bands so that it does not touch the jar or the base\\(2) Using a more powerful vacuum pump\\(3) Increasing the current through the bell',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 減少振動經固體（懸掛物、底座）傳出。(2) 抽走更多空氣，剩下的介質更少。(3) 增大電流令鈴聲更響，只會令聲音更易聽到，不合要求。',
    r'(1) reduces the vibrations passing out through solids (the support and the base). (2) removes more of the air, leaving less medium. (3) makes the bell ring more strongly, so the sound would be easier to hear; it does not help.'),
 mc(1, T, r'如圖所示，把一個正在發聲的音叉輕輕觸碰一個用絲線懸掛着的乒乓球，乒乓球被反覆彈開。這個實驗顯示',
    r'As shown, a sounding tuning fork is brought gently into contact with a table-tennis ball hung on a thread. The ball is repeatedly knocked away. This experiment shows that',
    ('發聲的音叉正在振動', 'a sounding tuning fork is vibrating'),
    [('聲音可以在真空中傳播', 'sound can travel through a vacuum'), ('聲音是橫波', 'sound is a transverse wave'),
     ('音叉把空氣推向乒乓球，空氣隨聲音流走', 'the fork pushes air towards the ball and the air flows away with the sound')], 'D',
    r'乒乓球被彈開，說明發聲的音叉臂在快速振動，即聲音由振動產生。實驗與真空無關，也不顯示聲音是橫波；空氣粒子不會隨聲音流走。',
    r'The ball is knocked away because the prongs of the sounding fork are vibrating rapidly, i.e. sound is produced by vibrations. The experiment says nothing about a vacuum or transverse waves, and air does not flow away with the sound.',
    **figs(fork_ball)),
 mc(1, T, r'一列聲波在空氣中由左向右傳播。空氣粒子怎樣運動？', r'A sound wave travels from left to right in air. How do the air particles move?',
    ('在各自的平衡位置附近左右來回振動', 'They vibrate left and right about their own equilibrium positions.'),
    [('隨聲波一起向右移動', 'They move to the right together with the wave.'), ('在各自的平衡位置附近上下振動', 'They vibrate up and down about their equilibrium positions.'),
     ('向右移動，到達聽者後才停下', 'They move to the right and stop when they reach the listener.')], 'A',
    r'聲波是縱波，空氣粒子沿傳播方向（左右）在平衡位置附近振動，只傳遞能量，粒子本身不會隨波移走。上下振動是橫波的特徵。',
    r'Sound is a longitudinal wave: the air particles vibrate along the direction of travel (left and right) about their equilibrium positions. Energy is carried along but the particles do not travel with the wave. Up-and-down vibration describes a transverse wave.'),
]
# N10 彈簧
f10, d10 = 4.0, 0.25
lam10 = 2 * d10; v10 = f10 * lam10
Q += [
 mc(2, T, r'一名學生每秒把一條長軟彈簧的一端來回推拉 4.0 次，一列縱波沿彈簧傳播。彈簧上一個密部的中心與相鄰疏部的中心相距 0.25 m。這列波的速率是多少？',
    r'A student pushes and pulls one end of a long slinky spring back and forth 4.0 times per second, so that a longitudinal wave travels along the spring. The centre of a compression is 0.25 m from the centre of the adjacent rarefaction. What is the speed of the wave?',
    '%s %s' % (sf(v10, 2), U), ['%s %s' % (sf(f10 * d10, 2), U), '%s %s' % (sf(f10 * 4 * d10, 2), U), '%s %s' % (sf(lam10 / f10, 3), U)], 'B',
    r'密部中心至相鄰疏部中心相距半個波長，$\lambda=2\times0.25=0.50$ m；$v=f\lambda=4.0\times0.50=%s$ m s$^{-1}$。A：把 0.25 m 當作波長。C：把波長當作 1.0 m。D：誤用 $v=\lambda/f$。' % sf(v10, 2),
    r'A compression centre to the adjacent rarefaction centre is half a wavelength, so $\lambda=2\times0.25=0.50$ m and $v=f\lambda=4.0\times0.50=%s$ m s$^{-1}$. A takes 0.25 m as the wavelength; C takes the wavelength as 1.0 m; D wrongly uses $v=\lambda/f$.' % sf(v10, 2)),
 mc(2, T, r'敲擊一條鋼棒，聲音由鋼棒進入周圍的空氣。聲音進入空氣後，它的速率、頻率和波長有何變化？',
    r'A steel rod is struck and the sound passes from the rod into the surrounding air. On entering the air, how do the speed, frequency and wavelength of the sound change?',
    ('速率減少，頻率不變，波長減少', 'speed decreases, frequency unchanged, wavelength decreases'),
    [('速率減少，頻率減少，波長不變', 'speed decreases, frequency decreases, wavelength unchanged'),
     ('速率不變，頻率不變，波長減少', 'speed unchanged, frequency unchanged, wavelength decreases'),
     ('速率增加，頻率不變，波長增加', 'speed increases, frequency unchanged, wavelength increases')], 'C',
    r'頻率由聲源決定，進入另一介質時不變。空氣中聲速比鋼中小，由 $\lambda=v/f$，波長也減少。',
    r'The frequency is fixed by the source and does not change on entering another medium. Sound is slower in air than in steel, so by $\lambda=v/f$ the wavelength also decreases.'),
]
f12 = 850.0; l12 = VW / f12
Q += [
 mc(2, T, r'一個水底揚聲器發出頻率 850 Hz 的聲音。聲音在水中的波長是多少？（聲音在水中的速率 $=1500$ m s$^{-1}$）',
    r'An underwater loudspeaker emits sound of frequency 850 Hz. What is the wavelength of the sound in water? (Speed of sound in water $=1500$ m s$^{-1}$)',
    '%s m' % sf(l12), ['%s m' % sf(VA / f12), '%s m' % sf(f12 / VW), '%s m' % sf(2 * VW / f12)], 'D',
    r'$\lambda=\dfrac{v}{f}=\dfrac{1500}{850}=%s$ m。A：誤用空氣中聲速 340 m s$^{-1}$。B：把 $f/v$ 當作波長。C：多乘了 2。' % sf(l12),
    r'$\lambda=\dfrac{v}{f}=\dfrac{1500}{850}=%s$ m. A wrongly uses the speed in air (340 m s$^{-1}$); B calculates $f/v$; C has an extra factor of 2.' % sf(l12)),
]
L13, vs13 = 1530.0, 5100.0
ta13, ts13 = L13 / VA, L13 / vs13
Q += [
 mc(2, T, r'如圖所示，一名工人在一條長 1530 m 的筆直鋼軌一端敲擊一下。在另一端，一名學生把耳朵貼近鋼軌，先後聽到兩下聲音，分別經鋼軌和經空氣傳來。兩下聲音相隔多久？（聲音在鋼中的速率 $=5100$ m s$^{-1}$；空氣中聲速 $=340$ m s$^{-1}$）',
    r'As shown, a worker strikes one end of a straight steel rail 1530 m long. At the other end a student, with an ear close to the rail, hears two sounds, one through the rail and one through the air. What is the time interval between the two sounds? (Speed of sound in steel $=5100$ m s$^{-1}$; speed of sound in air $=340$ m s$^{-1}$)',
    '%s s' % sf(ta13 - ts13, 2), ['%s s' % sf(ta13 + ts13, 2), '%s s' % sf(ta13, 2), '%s s' % sf(ts13, 2)], 'A',
    r'經空氣：$t_1=\dfrac{1530}{340}=%s$ s；經鋼：$t_2=\dfrac{1530}{5100}=%s$ s；相隔 $%s-%s=%s$ s。B：把兩個時間相加。C、D：只計其中一個時間。' % (sf(ta13, 2), sf(ts13, 2), sf(ta13, 2), sf(ts13, 2), sf(ta13 - ts13, 2)),
    r'Through air: $t_1=\dfrac{1530}{340}=%s$ s; through steel: $t_2=\dfrac{1530}{5100}=%s$ s; interval $=%s-%s=%s$ s. B adds the two times; C and D give only one of the times.' % (sf(ta13, 2), sf(ts13, 2), sf(ta13, 2), sf(ts13, 2), sf(ta13 - ts13, 2)),
    **figs(rail, r'1530 m')),
]
la14 = 0.50; f14 = VA / la14; lw14 = VW / f14
Q += [
 mc(2, T, r'某聲音在空氣中的波長是 0.50 m。這聲音進入水中後，波長是多少？（空氣中聲速 $=340$ m s$^{-1}$；水中聲速 $=1500$ m s$^{-1}$）',
    r'A sound has a wavelength of 0.50 m in air. What is its wavelength after it enters water? (Speed of sound in air $=340$ m s$^{-1}$; in water $=1500$ m s$^{-1}$)',
    '%s m' % sf(lw14), ['%s m' % sf(la14 * VA / VW), '%s m' % sf(la14), '%s m' % sf(lw14 / 2)], 'B',
    r'頻率不變：$f=\dfrac{340}{0.50}=%s$ Hz；水中 $\lambda=\dfrac{1500}{%s}=%s$ m。A：把速率比例倒轉。C：以為波長不變。D：多除了 2。' % (sf(f14), sf(f14), sf(lw14)),
    r'The frequency is unchanged: $f=\dfrac{340}{0.50}=%s$ Hz; in water $\lambda=\dfrac{1500}{%s}=%s$ m. A inverts the speed ratio; C assumes the wavelength is unchanged; D has an extra factor of 1/2.' % (sf(f14), sf(f14), sf(lw14))),
 mc(1, T, r'一名觀眾坐在離舞台 85 m 處，看着鼓手擊鼓。他看見鼓棒擊中鼓面後，要多久才聽到鼓聲？' + GIV + r'（光傳播所需的時間可略去不計）',
    r'A member of the audience sits 85 m from a stage watching a drummer. How long after seeing the stick hit the drum does he hear the beat? ' + GIVE + r' (The time taken by light can be neglected.)',
    '%s s' % sf(85 / VA, 2), ['0 s', '%s s' % sf(2 * 85 / VA, 2), '%s s' % sf(VA / 85, 2)], 'C',
    r'$t=\dfrac{85}{340}=%s$ s。A 錯在以為兩者同時到達；B 把距離加倍（這不是回聲）；D 把式子倒轉。' % sf(85 / VA, 2),
    r'$t=\dfrac{85}{340}=%s$ s. A wrongly assumes they arrive together; B doubles the distance (this is not an echo); D inverts the formula.' % sf(85 / VA, 2)),
 mc(1, T, r'雷暴時，人總是先看見閃電，後聽到雷聲。這是因為', r'During a thunderstorm, people always see the lightning before they hear the thunder. This is because',
    ('光在空氣中的速率比聲音的大得多', 'light travels much faster than sound in air'),
    [('閃電比雷聲先發生', 'the lightning happens before the thunder'), ('聲音在空氣中傳播時頻率減少', 'the frequency of sound decreases as it travels through air'),
     ('光是縱波而聲音是橫波', 'light is a longitudinal wave while sound is a transverse wave')], 'D',
    r'閃電和雷聲同時產生，但光速（約 $3\times10^{8}$ m s$^{-1}$）遠大於聲速（約 340 m s$^{-1}$），所以光先到達。聲音傳播時頻率不變；聲音是縱波，光是橫波。',
    r'The lightning and thunder are produced at the same time, but light (about $3\times10^{8}$ m s$^{-1}$) travels much faster than sound (about 340 m s$^{-1}$), so the light arrives first. The frequency of sound does not change as it travels; sound is longitudinal and light is transverse.'),
 mc(2, T, r'空氣中的聲速取決於以下哪些因素？\\(1) 空氣的溫度\\(2) 聲音的頻率\\(3) 聲音的響度',
    r'Which of the following affect the speed of sound in air?\\(1) the temperature of the air\\(2) the frequency of the sound\\(3) the loudness of the sound',
    st('1'), [st('12'), st('13'), st('123')], 'A',
    r'聲速由介質決定：空氣溫度越高，聲速越大。在同一空氣中，不同頻率、不同響度的聲音速率相同（否則遠處聽音樂時高音和低音會先後到達）。',
    r'The speed of sound depends on the medium: the higher the air temperature, the greater the speed. In the same air, sounds of different frequency and loudness travel at the same speed (otherwise high and low notes of distant music would arrive at different times).'),
 mc(1, T, r'聲音由空氣進入水中時，以下哪一個物理量不變？', r'When sound passes from air into water, which of the following quantities stays the same?',
    ('頻率', 'frequency'), [('速率', 'speed'), ('波長', 'wavelength'), ('傳播 1 m 所需的時間', 'the time taken to travel 1 m')], 'B',
    r'頻率由聲源決定，不隨介質改變。水中聲速較大，所以波長較長，傳播 1 m 所需的時間較短。',
    r'The frequency is set by the source and does not depend on the medium. Sound is faster in water, so the wavelength is longer and the time to travel 1 m is shorter.'),
]
f19 = 425.0; l19 = VA / f19
Q += [
 mc(3, T, r'一個揚聲器發出頻率 425 Hz 的聲音。下圖顯示某一刻揚聲器前方空氣粒子的分佈，X 是一個密部的中心，Y 是一個疏部的中心。X 與 Y 相距多遠？' + GIV,
    r'A loudspeaker emits sound of frequency 425 Hz. The figure shows the distribution of the air particles in front of it at a certain instant. X is the centre of a compression and Y is the centre of a rarefaction. How far apart are X and Y? ' + GIVE,
    '%s m' % sf(2.5 * l19, 2), ['%s m' % sf(2 * l19, 2), '%s m' % sf(3 * l19, 2), '%s m' % sf(1.25 * l19, 2)], 'C',
    r'$\lambda=\dfrac{340}{425}=%s$ m。由圖，X 至 Y 共有 2.5 個波長（數密部：X 後再經過兩個密部，然後到 Y 這個疏部），$XY=2.5\times%s=%s$ m。A、B：數錯波長數目。D：誤把 XY 當作 2.5 個半波長。' % (sf(l19, 2), sf(l19, 2), sf(2.5 * l19, 2)),
    r'$\lambda=\dfrac{340}{425}=%s$ m. From the figure, XY contains 2.5 wavelengths (after X there are two more compressions before the rarefaction Y), so $XY=2.5\times%s=%s$ m. A and B miscount the wavelengths; D wrongly takes XY as 2.5 half-wavelengths.' % (sf(l19, 2), sf(l19, 2), sf(2.5 * l19, 2)),
    **figs(dots, lam=1.6, nlam=3.3, labs={0.8: 'X', 4.8: 'Y'}, src=True)),
 mc(1, T, r'聲波中的「密部」是指', r'A "compression" in a sound wave is a region where',
    ('空氣粒子較密集、氣壓較高的區域', 'the air particles are closer together and the pressure is higher'),
    [('空氣粒子較疏散、氣壓較低的區域', 'the air particles are further apart and the pressure is lower'),
     ('空氣粒子位移最大的區域', 'the displacement of the air particles is the greatest'),
     ('聲音最響的位置', 'the sound is loudest')], 'D',
    r'密部是粒子擠在一起、氣壓高於正常的區域；疏部則粒子疏散、氣壓較低。',
    r'A compression is where the particles are crowded together and the pressure is above normal; a rarefaction is where they are spread out and the pressure is lower.'),
 mc(2, T, r'兩名學生用兩個紙杯及一條線製成「電話」，如圖所示。以下哪些描述是正確的？\\(1) 線要拉緊，聲音才能清楚傳到另一個紙杯。\\(2) 聲音沿線以縱波的形式傳播。\\(3) 若第三名學生用手指捏住線的中間，聲音仍能清楚傳到另一個紙杯。',
    r'Two students make a "telephone" from two paper cups and a piece of string, as shown. Which of the following statements are correct?\\(1) The string must be kept taut for the sound to reach the other cup clearly.\\(2) The sound travels along the string as a longitudinal wave.\\(3) If a third student pinches the middle of the string, the sound can still reach the other cup clearly.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'紙杯底的振動經拉緊的線來回傳播（縱波）。線鬆弛時振動傳不過去；捏住線會阻止線振動，聲音便傳不過去，所以 (3) 錯。',
    r'The vibration of the bottom of the cup passes along the taut string as a longitudinal wave. A slack string cannot pass on the vibrations, and pinching the string stops it vibrating, so the sound does not get through; (3) is wrong.',
    **figs(cups)),
 mc(2, T, r'一名學生把耳朵貼在長木桌的一端，同學在另一端輕敲桌面。學生聽到的敲擊聲比耳朵離開桌面時清楚。最合理的解釋是',
    r'A student presses an ear against one end of a long wooden table while a classmate taps gently on the other end. The tapping sounds clearer than when the ear is away from the table. The best explanation is that',
    ('聲音經木桌傳播時損失的能量比經空氣傳播時少', 'less energy is lost when the sound travels through the table than through the air'),
    [('聲音在木中傳播時頻率較高', 'the frequency of the sound is higher in wood'), ('木桌把聲音由縱波變為橫波', 'the table changes the sound from a longitudinal wave into a transverse wave'),
     ('木桌把聲音反射回敲擊者', 'the table reflects the sound back to the classmate')], 'C',
    r'固體傳聲效果好，聲音沿木桌傳播時能量損失較少，到達耳朵時較響。頻率不會因介質而改變；聲波仍是縱波。',
    r'Solids are good transmitters of sound: less energy is lost along the table, so the sound reaching the ear is louder. The frequency does not change with the medium, and the wave remains longitudinal.'),
 mc(2, T, r'一名學生把一條長軟彈簧的一端以較高的頻率來回推拉，彈簧的張力不變。與之前比較，以下哪些描述是正確的？\\(1) 波長變短\\(2) 波速增加\\(3) 彈簧每一圈仍只沿彈簧的長度方向來回振動',
    r'A student now pushes and pulls one end of a long slinky spring at a higher frequency, the tension in the spring being unchanged. Compared with before, which of the following statements are correct?\\(1) The wavelength is shorter.\\(2) The wave speed increases.\\(3) Each coil still vibrates only back and forth along the length of the spring.',
    st('13'), [st('1'), st('2'), st('12')], 'D',
    r'波速由彈簧（介質）決定，不變；由 $\lambda=v/f$，頻率增加則波長變短。波仍是縱波，每圈沿彈簧方向振動。',
    r'The wave speed depends on the spring (the medium) and is unchanged. By $\lambda=v/f$, a higher frequency gives a shorter wavelength. The wave is still longitudinal, so each coil vibrates along the spring.'),
]
f24 = 6 / 3.0; v24 = f24 * 0.35; t24 = 2.1 / v24
Q += [
 mc(3, T, r'一名學生在 3.0 s 內把一條長軟彈簧的一端來回推拉了 6 次，相鄰兩個密部的中心相距 0.35 m。一個密部沿彈簧前進 2.1 m 需時多少？',
    r'A student pushes and pulls one end of a long slinky spring back and forth 6 times in 3.0 s. The centres of adjacent compressions are 0.35 m apart. How long does a compression take to travel 2.1 m along the spring?',
    '%s s' % sf(t24, 2), ['%s s' % sf(2.1 / (f24 * 0.175), 2), '%s s' % sf(2.1 / (f24 * 0.70), 2), '%s s' % sf(2.1 / (0.5 * 0.35), 2)], 'A',
    r'$f=\dfrac{6}{3.0}=2.0$ Hz，$\lambda=0.35$ m，$v=f\lambda=0.70$ m s$^{-1}$，$t=\dfrac{2.1}{0.70}=%s$ s。B：把 0.35 m 當作兩個波長。C：把 0.35 m 當作半個波長。D：把頻率算成 $3.0/6=0.5$ Hz。' % sf(t24, 2),
    r'$f=\dfrac{6}{3.0}=2.0$ Hz, $\lambda=0.35$ m, $v=f\lambda=0.70$ m s$^{-1}$, $t=\dfrac{2.1}{0.70}=%s$ s. B treats 0.35 m as two wavelengths; C treats it as half a wavelength; D takes the frequency as $3.0/6=0.5$ Hz.' % sf(t24, 2)),
 mc(2, T, r'聲音在以下哪一種情況中傳播得最慢？', r'In which of the following does sound travel most slowly?',
    ('0 °C 的空氣', 'air at 0 °C'), [('30 °C 的空氣', 'air at 30 °C'), ('20 °C 的水', 'water at 20 °C'), ('鋼', 'steel')], 'B',
    r'聲音在氣體中最慢；同一氣體中，溫度越低聲速越小，所以 0 °C 的空氣中聲速最小。',
    r'Sound is slowest in gases, and in a given gas the speed is smaller at a lower temperature, so it is slowest in air at 0 °C.'),
]
f26 = 440.0; v26 = 331 + 0.6 * 35
Q += [
 mc(2, T, r'空氣中的聲速 $v$（單位 m s$^{-1}$）與氣溫 $\theta$（單位 °C）的關係可寫成 $v=331+0.6\theta$。在氣溫為 35 °C 的日子，一個音叉在空氣中發出頻率 440 Hz 的聲音。這聲音在空氣中的波長是多少？',
    r'The speed of sound in air $v$ (in m s$^{-1}$) is related to the air temperature $\theta$ (in °C) by $v=331+0.6\theta$. On a day when the air temperature is 35 °C, a tuning fork emits sound of frequency 440 Hz in air. What is the wavelength of this sound in air?',
    '%s m' % sf(v26 / f26), ['%s m' % sf(331 / f26), '%s m' % sf(VA / f26), '%s m' % sf(f26 / v26)], 'C',
    r'$v=331+0.6\times35=%s$ m s$^{-1}$；$\lambda=\dfrac{v}{f}=\dfrac{%s}{440}=%s$ m。A：用了 0 °C 時的聲速 331 m s$^{-1}$。B：沒有考慮氣溫，用了 340 m s$^{-1}$。D：把式子倒轉，計算了 $f/v$。' % (sf(v26), sf(v26), sf(v26 / f26)),
    r'$v=331+0.6\times35=%s$ m s$^{-1}$; $\lambda=\dfrac{v}{f}=\dfrac{%s}{440}=%s$ m. A uses the speed at 0 °C, 331 m s$^{-1}$; B ignores the temperature and uses 340 m s$^{-1}$; D inverts the formula and calculates $f/v$.' % (sf(v26), sf(v26), sf(v26 / f26))),
 mc(2, T, r'一個正在響鬧的電鈴懸掛在鐘罩內，如圖所示。以下哪些描述是正確的？\\(1) 抽氣時，在鐘罩外聽到的鈴聲逐漸變弱。\\(2) 抽氣時，鈴錘振動的頻率逐漸減少。\\(3) 停止抽氣並讓空氣流回鐘罩後，鈴聲再次變響。',
    r'A ringing electric bell hangs inside a bell jar as shown. Which of the following statements are correct?\\(1) While the air is pumped out, the ringing heard outside becomes fainter.\\(2) While the air is pumped out, the frequency of vibration of the hammer decreases.\\(3) When pumping stops and air is let back into the jar, the ringing becomes louder again.',
    st('13'), [st('1'), st('12'), st('23')], 'D',
    r'(1) 傳聲的介質減少，鈴聲變弱。(2) 錯：鈴錘振動不受空氣多少影響，頻率不變（仍看見它振動）。(3) 空氣回到鐘罩，聲音又可以傳出。',
    r'(1) There is less medium to carry the sound, so it becomes fainter. (2) Wrong: the hammer keeps vibrating at the same frequency (it can still be seen vibrating). (3) With air back in the jar, the sound can be transmitted again.',
    **figs(belljar, dev='bell')),
 mc(2, T, r'某聲音在物質 X、Y 和 Z 中各傳播 1.0 km，所需時間分別為 0.20 s、0.67 s 和 2.94 s。X、Y 和 Z 最可能分別是',
    r'A sound takes 0.20 s, 0.67 s and 2.94 s respectively to travel 1.0 km through materials X, Y and Z. X, Y and Z are most likely',
    ('鋼、水、空氣', 'steel, water, air'), [('水、鋼、空氣', 'water, steel, air'), ('空氣、水、鋼', 'air, water, steel'), ('鋼、空氣、水', 'steel, air, water')], 'A',
    r'速率 $=1000/t$：X $=5000$ m s$^{-1}$（固體，鋼），Y $\approx1500$ m s$^{-1}$（水），Z $\approx340$ m s$^{-1}$（空氣）。所需時間越短，聲速越大。',
    r'Speed $=1000/t$: X $=5000$ m s$^{-1}$ (a solid, steel), Y $\approx1500$ m s$^{-1}$ (water), Z $\approx340$ m s$^{-1}$ (air). The shorter the time, the faster the sound.'),
 mc(1, T, r'以下哪一種波不需要介質也可以傳播？', r'Which of the following waves can travel without a medium?',
    ('光波', 'light waves'), [('聲波', 'sound waves'), ('水波', 'water waves'), ('沿軟彈簧傳播的縱波', 'longitudinal waves along a slinky spring')], 'C',
    r'光是電磁波，可在真空中傳播。聲波、水波及彈簧上的波都是機械波，需要介質。',
    r'Light is an electromagnetic wave and can travel through a vacuum. Sound waves, water waves and waves on a spring are mechanical waves and need a medium.'),
]
L30, dt30 = 153.0, 0.426
ta30 = L30 / VA; tal30 = ta30 - dt30; v30 = L30 / tal30
Q += [
 mc(3, T, r'一名學生把耳朵貼在一條長 153 m 的鋁欄杆一端，同學在另一端敲擊一下。學生先後聽到兩下聲音，分別經鋁欄杆和經空氣傳來，兩者相隔 0.426 s。聲音在鋁中的速率是多少？' + GIV,
    r'A student presses an ear against one end of an aluminium railing 153 m long while a classmate strikes the other end once. The student hears two sounds, through the railing and through the air, 0.426 s apart. What is the speed of sound in aluminium? ' + GIVE,
    '%s %s' % (sf(v30, 2), U), ['%s %s' % (sf(L30 / dt30), U), '%s %s' % (sf(L30 / (ta30 + dt30)), U), '%s %s' % (sf(VA * 2, 2), U)], 'D',
    r'經空氣：$\dfrac{153}{340}=%s$ s；經鋁：$%s-0.426=%s$ s；$v=\dfrac{153}{%s}=%s$ m s$^{-1}$。A：把 0.426 s 當作經鋁欄杆所需的時間。B：把兩個時間相加。C：只把空氣中聲速乘 2。' % (sf(ta30), sf(ta30), sf(tal30, 2), sf(tal30, 2), sf(v30, 2)),
    r'Through air: $\dfrac{153}{340}=%s$ s; through aluminium: $%s-0.426=%s$ s; $v=\dfrac{153}{%s}=%s$ m s$^{-1}$. A takes 0.426 s as the time through the railing; B adds the times; C just doubles the speed in air.' % (sf(ta30), sf(ta30), sf(tal30, 2), sf(tal30, 2), sf(v30, 2))),
 mc(2, T, r'從前有人會把耳朵貼在路軌上，以便較早知道遠處有火車駛來。這是因為', r'In the past, people pressed an ear to a railway track to find out earlier that a distant train was coming. This is because',
    ('聲音在鋼中傳播得比在空氣中快', 'sound travels faster in steel than in air'),
    [('鋼軌把聲音的頻率提高', 'the rail raises the frequency of the sound'), ('聲音在空氣中傳播得比在鋼中快', 'sound travels faster in air than in steel'),
     ('鋼軌把聲音由縱波變為橫波', 'the rail changes sound from a longitudinal into a transverse wave')], 'B',
    r'聲音在固體（鋼）中的速率遠大於在空氣中的速率，所以經路軌傳來的聲音先到達。',
    r'Sound travels much faster in a solid (steel) than in air, so the sound coming along the rail arrives first.'),
 mc(1, T, r'一個音叉發出頻率 256 Hz 的聲音。這聲音在空氣中的波長是多少？' + GIV,
    r'A tuning fork emits sound of frequency 256 Hz. What is the wavelength of this sound in air? ' + GIVE,
    '%s m' % sf(VA / 256), ['%s m' % sf(256 / VA), '%s m' % sf(2 * VA / 256), '%s m' % sf(VA / 256 / 2)], 'A',
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{256}=%s$ m。B 把式子倒轉；C、D 多乘或多除了 2。' % sf(VA / 256),
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{256}=%s$ m. B inverts the formula; C and D have an extra factor of 2 or 1/2.' % sf(VA / 256)),
 mc(3, T, r'以下哪些描述是正確的？\\(1) 聲音在氣體中的速率一般比在固體中的慢。\\(2) 在同一介質中，若聲音的頻率加倍，它的波長便減半。\\(3) 聲音由空氣進入水中時，頻率增加。',
    r'Which of the following statements are correct?\\(1) Sound generally travels more slowly in gases than in solids.\\(2) In the same medium, if the frequency of a sound is doubled, its wavelength is halved.\\(3) When sound passes from air into water, its frequency increases.',
    st('12'), [st('2'), st('13'), st('123')], 'C',
    r'(1) 正確。(2) 同一介質中聲速不變，$\lambda=v/f$，頻率加倍則波長減半。(3) 錯：頻率由聲源決定，不變；改變的是速率和波長。',
    r'(1) Correct. (2) In the same medium the speed is constant, so by $\lambda=v/f$ doubling $f$ halves $\lambda$. (3) Wrong: the frequency is fixed by the source; the speed and wavelength change instead.'),
]

# ======================================================================
#  echo — MC（17 題）
# ======================================================================
T = 'echo'
t1 = 2 * 255 / VA
d2 = VA * 0.80 / 2
d3 = VW * 0.84 / 2
# E4 連續拍手
T4 = 12.0 / 40; v4 = 100 / T4; v4w = 100 / (12.0 / 41)
v5 = 1.50 / 4.4e-3
Q += [
 mc(1, T, r'一名學生站在一幅大牆前 255 m 處拍手一下。他拍手後多久聽到回聲？' + GIV,
    r'A student stands 255 m from a large wall and claps once. How long after clapping does he hear the echo? ' + GIVE,
    '%s s' % sf(t1, 2), ['%s s' % sf(t1 / 2, 2), '%s s' % sf(t1 * 2, 2), '%s s' % sf(VA / 255, 3)], 'C',
    r'聲音來回走 $2\times255=510$ m，$t=\dfrac{510}{340}=%s$ s。A：忘記來回。B：多乘了 2。D：把式子倒轉。' % sf(t1, 2),
    r'The sound travels there and back, $2\times255=510$ m, so $t=\dfrac{510}{340}=%s$ s. A forgets the return trip; B doubles twice; D inverts the formula.' % sf(t1, 2)),
 mc(1, T, r'一名遠足人士面向一幅峭壁大叫，0.80 s 後聽到回聲。他與峭壁相距多遠？' + GIV,
    r'A hiker shouts towards a cliff and hears the echo 0.80 s later. How far is he from the cliff? ' + GIVE,
    '%s m' % sf(d2), ['%s m' % sf(2 * d2), '%s m' % sf(d2 / 2, 2), '%s m' % sf(VA / 0.80)], 'D',
    r'$d=\dfrac{vt}{2}=\dfrac{340\times0.80}{2}=%s$ m。A：忘記除以 2。B：多除了 2。C：把式子倒轉。' % sf(d2),
    r'$d=\dfrac{vt}{2}=\dfrac{340\times0.80}{2}=%s$ m. A forgets to divide by 2; B divides by 2 twice; C inverts the formula.' % sf(d2)),
 mc(1, T, r'一艘船向海床垂直發出聲納脈衝，0.84 s 後收到回聲。海水有多深？（聲音在海水中的速率 $=1500$ m s$^{-1}$）',
    r'A ship sends a sonar pulse vertically down to the seabed and receives the echo 0.84 s later. How deep is the sea? (Speed of sound in sea water $=1500$ m s$^{-1}$)',
    '%s m' % sf(d3), ['%s m' % sf(2 * d3), '%s m' % sf(VA * 0.84 / 2), '%s m' % sf(d3 / 2)], 'A',
    r'$d=\dfrac{1500\times0.84}{2}=%s$ m。B：忘記來回。C：誤用空氣中聲速。D：多除了 2。' % sf(d3),
    r'$d=\dfrac{1500\times0.84}{2}=%s$ m. B forgets the return trip; C wrongly uses the speed in air; D divides by 2 twice.' % sf(d3)),
 mc(3, T, r'一名學生站在一幅大牆前 50 m 處連續拍手，並調整節奏，使每下拍手剛好與上一下拍手的回聲同時發生。同學由第 1 下拍手開始計時，至第 41 下拍手停止，秒錶讀數為 12.0 s。由此求得的聲速是多少？',
    r'A student stands 50 m from a large wall and claps repeatedly, adjusting the rhythm so that each clap coincides with the echo of the previous clap. A classmate starts a stopwatch at the 1st clap and stops it at the 41st clap. The reading is 12.0 s. What value of the speed of sound is obtained?',
    '%s %s' % (sf(v4), U), ['%s %s' % (sf(v4w), U), '%s %s' % (sf(50 / T4), U), '%s %s' % (sf(50 / (12.0 / 41)), U)], 'B',
    r'第 1 至第 41 下共有 40 個間隔，每個間隔 $=\dfrac{12.0}{40}=0.300$ s，即聲音來回 $2\times50=100$ m 所需時間；$v=\dfrac{100}{0.300}=%s$ m s$^{-1}$。A：把間隔數目當作 41。C：忘記來回。D：兩個錯誤都犯。' % sf(v4),
    r'From the 1st to the 41st clap there are 40 intervals, each $\dfrac{12.0}{40}=0.300$ s, which is the time for the sound to travel $2\times50=100$ m; $v=\dfrac{100}{0.300}=%s$ m s$^{-1}$. A counts 41 intervals; C forgets the return trip; D makes both mistakes.' % sf(v4)),
 mc(2, T, r'學生用兩個相距 1.50 m 的咪高峰及一個計時器量度聲速。聲音到達第一個咪高峰時計時器開始計時，到達第二個時停止，讀數為 4.4 ms。所得的聲速是多少？',
    r'A student measures the speed of sound using two microphones 1.50 m apart and a timer. The timer starts when the sound reaches the first microphone and stops when it reaches the second. The reading is 4.4 ms. What is the speed of sound obtained?',
    '%s %s' % (sf(v5), U), ['%s %s' % (sf(1.50 / 4.4, 3), U), '%s %s' % (sf(v5 / 2), U), '%s %s' % (sf(v5 * 2), U)], 'C',
    r'$v=\dfrac{1.50}{4.4\times10^{-3}}=%s$ m s$^{-1}$。聲音只由一個咪高峰傳到另一個，不是回聲，不用乘或除 2。A：忘記把 ms 化為 s。B、D：誤把它當作回聲問題。' % sf(v5),
    r'$v=\dfrac{1.50}{4.4\times10^{-3}}=%s$ m s$^{-1}$. The sound travels only from one microphone to the other; this is not an echo, so there is no factor of 2. A forgets to convert ms to s; B and D wrongly treat it as an echo problem.' % sf(v5)),
 mc(2, T, r'學生用圖示的裝置量度空氣中的聲速。以下哪些是正確的？\\(1) 聲源應放在兩個咪高峰的連線上，並在兩者之外。\\(2) 增大兩個咪高峰的距離，可減少量度時間的百分誤差。\\(3) 所用的聲音應短促而響亮。',
    r'A student measures the speed of sound in air with the set-up shown. Which of the following are correct?\\(1) The sound source should be on the line through the two microphones, outside the gap between them.\\(2) Increasing the separation of the microphones reduces the percentage error in the time measured.\\(3) The sound used should be short and loud.',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'(1) 這樣聲音由 A 到 B 走過的路程才等於兩者的距離。(2) 時間較長，同樣的量度誤差所佔的百分比較小。(3) 短促的聲音令計時器準確地開始和停止，響亮的聲音才能觸發咪高峰。',
    r'(1) Only then is the distance travelled by the sound from A to B equal to their separation. (2) The time is longer, so the same absolute error is a smaller percentage. (3) A short sound makes the timer start and stop sharply, and a loud one is needed to trigger the microphones.',
    **figs(mics, r'$d$')),
 mc(2, T, r'一名學生站在一幅牆前 34 m 處拍手一下，同學用手按秒錶量度由拍手至聽到回聲的時間，以求聲速。結果很不準確，主要原因是',
    r'A student stands 34 m from a wall and claps once. A classmate uses a hand-operated stopwatch to time the interval between the clap and the echo, in order to find the speed of sound. The result is very inaccurate. The main reason is that',
    ('所量度的時間（約 0.2 s）與人的反應時間相若', 'the time measured (about 0.2 s) is comparable to human reaction time'),
    [('回聲傳播得比原來的聲音慢', 'the echo travels more slowly than the original sound'), ('拍手聲的頻率太高', 'the frequency of the clap is too high'),
     ('光速太大，影響了量度', 'the speed of light is too large and affects the measurement')], 'A',
    r'聲音來回 68 m 只需約 $68/340=0.2$ s，與人按秒錶的反應時間（約 0.2 s）相若，百分誤差很大。回聲與原聲速率相同；頻率與準確度無關。',
    r'The sound takes only about $68/340=0.2$ s to travel the 68 m there and back, comparable to the reaction time in operating a stopwatch (about 0.2 s), so the percentage error is very large. The echo travels at the same speed as the original sound, and the frequency is irrelevant.'),
]
d8 = VA * (0.50 + 1.30) / 2
Q += [
 mc(3, T, r'如圖所示，一名遠足人士 P 站在兩幅互相平行的垂直峭壁 X 和 Y 之間。他拍手一下，0.50 s 後聽到由 X 反射的回聲，1.30 s 後聽到由 Y 反射的回聲。兩幅峭壁相距多遠？' + GIV,
    r'As shown, a hiker P stands between two parallel vertical cliffs X and Y. He claps once and hears the echo from X 0.50 s later and the echo from Y 1.30 s later. How far apart are the cliffs? ' + GIVE,
    '%s m' % sf(d8), ['%s m' % sf(2 * d8), '%s m' % sf(VA * 0.80 / 2), '%s m' % sf(VA * 0.80)], 'B',
    r'P 至 X：$\dfrac{340\times0.50}{2}=85$ m；P 至 Y：$\dfrac{340\times1.30}{2}=221$ m；相距 $85+221=%s$ m。A：忘記除以 2。C、D：誤用兩個時間的差。' % sf(d8),
    r'P to X: $\dfrac{340\times0.50}{2}=85$ m; P to Y: $\dfrac{340\times1.30}{2}=221$ m; separation $=85+221=%s$ m. A forgets to divide by 2; C and D wrongly use the difference of the times.' % sf(d8),
    **figs(cliffs)),
]
d9 = (VA - 20) * 2.5 / 2
Q += [
 mc(3, T, r'一輛汽車以 20 m s$^{-1}$ 的速率沿直路駛離一幅垂直峭壁，如圖所示。司機在汽車與峭壁相距 $d$ 時鳴響號角，2.5 s 後聽到回聲。$d$ 是多少？' + GIV,
    r'A car moves at 20 m s$^{-1}$ along a straight road away from a vertical cliff as shown. The driver sounds the horn when the car is a distance $d$ from the cliff and hears the echo 2.5 s later. What is $d$? ' + GIVE,
    '%s m' % sf(d9), ['%s m' % sf(VA * 2.5 / 2), '%s m' % sf((VA + 20) * 2.5 / 2), '%s m' % sf(VA * 2.5)], 'C',
    r'聲音走過 $d+(d+20\times2.5)=340\times2.5$，即 $2d+50=850$，$d=%s$ m。A：沒有考慮汽車移動。B：把汽車當作駛近峭壁。D：忘記來回。' % sf(d9),
    r'The sound travels $d+(d+20\times2.5)=340\times2.5$, i.e. $2d+50=850$, so $d=%s$ m. A ignores the motion of the car; B treats the car as moving towards the cliff; D forgets the return trip.' % sf(d9),
    **figs(car_wall, r'20 m s$^{-1}$', r'$d$', away=True)),
 mc(1, T, r'以下哪一種表面最能反射聲音，產生清晰的回聲？', r'Which of the following surfaces reflects sound best and gives the clearest echo?',
    ('平滑的混凝土牆', 'a smooth concrete wall'), [('厚窗簾', 'thick curtains'), ('地氈', 'a carpet'), ('多孔的海綿板', 'a porous foam board')], 'D',
    r'堅硬平滑的表面反射聲音的能力強；柔軟或多孔的物料（窗簾、地氈、海綿）會吸收聲音。',
    r'Hard, smooth surfaces reflect sound well; soft or porous materials (curtains, carpets, foam) absorb sound.'),
 mc(2, T, r'人耳要分辨原來的聲音和它的回聲，兩者最少要相隔 0.10 s。要聽到清晰的回聲，人與反射面最少要相距多遠？' + GIV,
    r'To distinguish a sound from its echo, the human ear needs them to be at least 0.10 s apart. What is the minimum distance between a person and a reflecting surface for a distinct echo to be heard? ' + GIVE,
    '%s m' % sf(VA * 0.10 / 2, 2), ['%s m' % sf(VA * 0.10, 2), '%s m' % sf(VA * 0.10 / 4, 2), '%s m' % sf(VA / 0.10 / 2, 2)], 'A',
    r'$d=\dfrac{340\times0.10}{2}=%s$ m。B：忘記來回。C：多除了 2。D：誤用 $d=\dfrac{v}{2t}$。' % sf(VA * 0.10 / 2, 2),
    r'$d=\dfrac{340\times0.10}{2}=%s$ m. B forgets the return trip; C divides by 2 twice; D wrongly uses $d=\dfrac{v}{2t}$.' % sf(VA * 0.10 / 2, 2)),
]
d12 = VA * 8.0e-3 / 2
d13 = VW * (0.120 - 0.040) / 2
d14 = 5900 * 4.0e-6 / 2
Q += [
 mc(1, T, r'一支為視障人士設計的手杖裝有超聲波感應器。感應器向前方一根柱發出超聲波脈衝，8.0 ms 後收到回聲。感應器與柱相距多遠？' + GIV,
    r'A walking stick for the visually impaired carries an ultrasonic sensor. The sensor sends a pulse towards a pillar in front and receives the echo 8.0 ms later. How far is the sensor from the pillar? ' + GIVE,
    '%s m' % sf(d12), ['%s m' % sf(2 * d12), '%s m' % sf(d12 / 2, 2), '%s m' % sf(d12 * 1000)], 'B',
    r'$d=\dfrac{340\times8.0\times10^{-3}}{2}=%s$ m。A：忘記來回。C：多除了 2。D：忘記把 ms 化為 s。' % sf(d12),
    r'$d=\dfrac{340\times8.0\times10^{-3}}{2}=%s$ m. A forgets the return trip; C divides by 2 twice; D forgets to convert ms to s.' % sf(d12)),
 mc(2, T, r'一艘漁船用聲納探測魚群。船底向下發出的超聲波脈衝，在發出後 0.040 s 收到由魚群反射的回聲，0.120 s 後收到由海床反射的回聲。魚群在海床之上多高？（聲音在海水中的速率 $=1500$ m s$^{-1}$）',
    r'A fishing boat uses sonar to locate a shoal of fish. A pulse sent downwards from the boat returns from the fish 0.040 s after emission and from the seabed 0.120 s after emission. How high above the seabed is the shoal? (Speed of sound in sea water $=1500$ m s$^{-1}$)',
    '%s m' % sf(d13, 2), ['%s m' % sf(2 * d13), '%s m' % sf(d13 / 2, 2), '%s m' % sf(VW * 0.120 / 2, 2)], 'C',
    r'海床深 $\dfrac{1500\times0.120}{2}=90$ m，魚群深 $\dfrac{1500\times0.040}{2}=30$ m，相距 $%s$ m。A：忘記除以 2。B：多除了 2。D：那是海床的深度。' % sf(d13, 2),
    r'Seabed depth $=\dfrac{1500\times0.120}{2}=90$ m; fish depth $=\dfrac{1500\times0.040}{2}=30$ m; difference $=%s$ m. A forgets to divide by 2; B divides by 2 twice; D is the depth of the seabed.' % sf(d13, 2)),
 mc(2, T, r'工程人員用超聲波測厚儀量度一條鋼管的管壁厚度。探頭貼在管的外壁發出超聲波脈衝，4.0 $\mu$s 後收到由內壁反射的回聲。管壁有多厚？（聲音在鋼中的速率 $=5900$ m s$^{-1}$）',
    r'An engineer measures the wall thickness of a steel pipe with an ultrasonic thickness gauge. The probe on the outer surface sends a pulse and receives the echo from the inner surface 4.0 $\mu$s later. How thick is the pipe wall? (Speed of sound in steel $=5900$ m s$^{-1}$)',
    '%s mm' % sf(d14 * 1000), ['%s mm' % sf(2 * d14 * 1000), '%s mm' % sf(d14 * 100), '%s mm' % sf(d14 * 10000)], 'D',
    r'$d=\dfrac{5900\times4.0\times10^{-6}}{2}=1.18\times10^{-2}$ m $=%s$ mm。A：忘記來回。B、C：單位換算錯誤。' % sf(d14 * 1000),
    r'$d=\dfrac{5900\times4.0\times10^{-6}}{2}=1.18\times10^{-2}$ m $=%s$ mm. A forgets the return trip; B and C make errors in unit conversion.' % sf(d14 * 1000)),
 mc(2, T, r'一名學生在同一位置面向同一幅牆拍手。與寒冷的日子比較，在炎熱的日子他由拍手至聽到回聲所需的時間',
    r'A student claps at the same position facing the same wall. Compared with a cold day, on a hot day the time between his clap and the echo is',
    ('較短，因為聲速較大', 'shorter, because sound travels faster'),
    [('較長，因為聲速較小', 'longer, because sound travels more slowly'), ('相同，因為距離不變', 'the same, because the distance is unchanged'),
     ('較短，因為聲音的頻率較高', 'shorter, because the frequency of the sound is higher')], 'A',
    r'空氣溫度越高，聲速越大；距離不變，所需時間 $t=2d/v$ 較短。溫度不會改變聲音的頻率。',
    r'The higher the air temperature, the faster sound travels. The distance is unchanged, so $t=2d/v$ is shorter. Temperature does not change the frequency of the sound.'),
 mc(2, T, r'以下哪些關於回聲的描述是正確的？\\(1) 若人與牆的距離加倍，由發聲至聽到回聲所需的時間也加倍。\\(2) 回聲的傳播速率比原來的聲音慢。\\(3) 回聲一般比原來的聲音弱。',
    r'Which of the following statements about echoes are correct?\\(1) If the distance between a person and a wall is doubled, the time between making a sound and hearing its echo is also doubled.\\(2) An echo travels more slowly than the original sound.\\(3) An echo is usually weaker than the original sound.',
    st('13'), [st('1'), st('12'), st('123')], 'B',
    r'(1) $t=2d/v$，$t$ 與 $d$ 成正比。(2) 錯：在同一空氣中速率相同。(3) 聲音傳播時能量散開，部分被反射面吸收，所以回聲較弱。',
    r'(1) $t=2d/v$, so $t$ is proportional to $d$. (2) Wrong: in the same air the speed is the same. (3) The energy spreads out as the sound travels and some is absorbed at the surface, so the echo is weaker.'),
]
k17 = 5.9e-3; v17 = 2 / k17
Q += [
 mc(3, T, r'一名學生在離牆不同距離 $d$ 處，用電子計時器量度由發聲至收到回聲的時間 $t$。她以 $t$ 為縱軸、$d$ 為橫軸作圖，得一條通過原點的直線，斜率為 $5.9\times10^{-3}$ s m$^{-1}$。由此求得的聲速是多少？',
    r'A student measures the time $t$ between making a sound and receiving its echo at different distances $d$ from a wall, using an electronic timer. She plots $t$ (vertical axis) against $d$ (horizontal axis) and obtains a straight line through the origin with a slope of $5.9\times10^{-3}$ s m$^{-1}$. What is the speed of sound obtained?',
    '%s %s' % (sf(v17), U), ['%s %s' % (sf(1 / k17), U), '%s %s' % (sf(0.5 / k17), U), '%s %s' % (sf(4 / k17), U)], 'D',
    r'$t=\dfrac{2d}{v}$，所以斜率 $=\dfrac{2}{v}$，$v=\dfrac{2}{5.9\times10^{-3}}=%s$ m s$^{-1}$。A：以為斜率 $=1/v$。B：誤用 $v=1/(2\times$斜率$)$。C：多乘了 2。' % sf(v17),
    r'$t=\dfrac{2d}{v}$, so the slope $=\dfrac{2}{v}$ and $v=\dfrac{2}{5.9\times10^{-3}}=%s$ m s$^{-1}$. A assumes slope $=1/v$; B wrongly uses $v=1/(2\times\text{slope})$; C has an extra factor of 2.' % sf(v17)),
]

# ======================================================================
#  nature — SQ（20 題）
# ======================================================================
T = 'nature'
C1 = {'cap_zh': '圖 1', 'cap_en': 'Figure 1'}


def F(fn, *a, **k):
    d = figs(fn, *a, **k)
    d.update(C1)
    return d


# NQ1 表
_t1z = [['鐘罩內氣壓 / kPa', '100', '70', '40', '10', '2'], ['讀數（任意單位）', '50', '38', '24', '9', '3']]
_t1e = [['pressure in jar / kPa', '100', '70', '40', '10', '2'], ['reading (arbitrary units)', '50', '38', '24', '9', '3']]
# NQ3
v_q3 = 5 * 0.60
# NQ4
l_q4 = VA / 500
# NQ5
_t5z = [['物質', '空氣', '海水', '混凝土', '鋼'], ['聲速 / m s$^{-1}$', '340', '1500', '3400', '5000']]
_t5e = [['material', 'air', 'sea water', 'concrete', 'steel'], ['speed of sound / m s$^{-1}$', '340', '1500', '3400', '5000']]
# NQ6
vs6 = 5100.0
L_q6 = 2.0 / (1 / VA - 1 / vs6)
# NQ8
d_q8 = VA * 2.4
# NQ12
d_q12 = 3.0 / (1 / VA - 1 / VW)
tl_q12 = d_q12 / 3e8
# NQ13
_t13z = [['溫度 / °C', '0', '10', '20', '30', '40'], ['聲速 / m s$^{-1}$', '331', '337', '343', '349', '355']]
_t13e = [['temperature / °C', '0', '10', '20', '30', '40'], ['speed of sound / m s$^{-1}$', '331', '337', '343', '349', '355']]
dt_q13 = 340 / 331 - 340 / 355
# NQ15
tw15, ta15 = 1.6 / 4000, 1.6 / VA
# NQ17
_t17z = [['氣體', '二氧化碳', '空氣', '氦'], ['聲速 / m s$^{-1}$', '265', '340', '1000']]
_t17e = [['gas', 'carbon dioxide', 'air', 'helium'], ['speed of sound / m s$^{-1}$', '265', '340', '1000']]
t_q17 = 0.30 / 1000
# NQ19
v_q19 = 1.20 / 0.24e-3
ta_q19 = 1.20 / VA
# NQ20
v_q20 = 600 / 0.12
ta_q20 = 600 / VA

Q += [
 SQ(2, T, r'一個同時會響及閃燈的警報器懸掛在鐘罩內，鐘罩外放了一個咪高峰，咪高峰接到一個顯示聲音強弱的讀數器（圖 1）。用真空泵逐步抽走鐘罩內的空氣，並記錄讀數器的讀數。',
    r'An alarm that both sounds and flashes is hung inside a bell jar. A microphone outside the jar is connected to a meter that shows how strong the sound is (Figure 1). The air in the jar is gradually pumped out and the meter readings are recorded.',
    [P(2, 3, r'表 1 列出結果。描述讀數怎樣隨鐘罩內的氣壓改變，並解釋。', r'Table 1 shows the results. Describe how the reading changes with the pressure in the jar, and explain.',
       r'氣壓越低，讀數越小。 \quad 1\\ 鐘罩內傳聲的介質（空氣）越少，傳出的聲音越弱。 \quad 1',
       r'The lower the pressure, the smaller the reading. \quad 1\\ There is less medium (air) in the jar to carry the sound, so less sound gets out. \quad 1', '1+1',
       fig_zh=tab(_t1z, [3.6] + [1.0] * 5), fig_en=tab(_t1e, [4.2] + [1.0] * 5), cap_zh='表 1', cap_en='Table 1'),
     P(1, 2, r'抽氣期間仍一直看見警報器的燈閃動。這顯示光和聲音的傳播有甚麼分別？', r'Throughout the pumping, the flashing light of the alarm can still be seen. What does this show about the difference between light and sound?',
       r'光可以在真空中傳播（不需介質），聲音則需要介質。 \quad 1', r'Light can travel through a vacuum (needs no medium) but sound needs a medium. \quad 1', '1'),
     P(2, 3, r'當氣壓降至 2 kPa 時，讀數仍不是零。提出兩個可能的原因。', r'When the pressure has fallen to 2 kPa, the reading is still not zero. Suggest two possible reasons.',
       r'鐘罩內仍有少量空氣，可傳出微弱的聲音。 \quad 1\\ 振動經懸掛物／鐘罩及底座（固體）傳出。 \quad 1',
       r'A little air remains in the jar and can carry a faint sound. \quad 1\\ Vibrations pass out through the support / the jar and base (solids). \quad 1', '1+1')],
    **F(belljar, dev='alarm', mic=True)),
 SQ(1, T, r'敲擊一個音叉後，把它的一臂輕輕觸碰一個用絲線懸掛着的乒乓球（圖 1）。',
    r'A tuning fork is struck and one of its prongs is brought gently into contact with a table-tennis ball hung on a thread (Figure 1).',
    [P(1, 2, r'描述乒乓球的運動。', r'Describe the motion of the ball.',
       r'乒乓球被反覆彈開（來回擺動）。 \quad 1', r'The ball is repeatedly knocked away (swings back and forth). \quad 1', '1'),
     P(1, 2, r'這個觀察顯示聲音是怎樣產生的？', r'What does this observation show about how sound is produced?',
       r'聲音由物體（音叉臂）的振動產生。 \quad 1', r'Sound is produced by the vibration of an object (the prongs). \quad 1', '1'),
     P(1, 2, r'一段時間後，音叉的聲音變得很微弱。這時乒乓球的運動有甚麼不同？解釋。', r'After some time the sound of the fork becomes very faint. How is the motion of the ball different now? Explain.',
       r'乒乓球被彈開的幅度很小，因為音叉臂振動的振幅已減小。 \quad 1', r'The ball is hardly knocked away, because the amplitude of vibration of the prongs has decreased. \quad 1', '1')],
    **F(fork_ball)),
 SQ(2, T, r'一名學生把一條長軟彈簧的一端每秒來回推拉 5 次。圖 1 顯示某一刻彈簧的情況，C$_1$ 和 C$_2$ 是兩個相鄰密部的中心，R 是它們之間的疏部的中心。',
    r'A student pushes and pulls one end of a long slinky spring back and forth 5 times per second. Figure 1 shows the spring at a certain instant. C$_1$ and C$_2$ are the centres of two adjacent compressions and R is the centre of the rarefaction between them.',
    [P(2, 3, r'沿彈簧傳播的是縱波還是橫波？解釋。', r'Is the wave travelling along the spring longitudinal or transverse? Explain.',
       r'縱波。 \quad 1\\ 彈簧各圈的振動方向與波的傳播方向平行。 \quad 1', r'Longitudinal. \quad 1\\ The coils vibrate parallel to the direction in which the wave travels. \quad 1', '1+1'),
     P(2, 3, r'求這列波的速率。', r'Find the speed of the wave.',
       r'$\lambda=0.60$ m，$v=f\lambda=5\times0.60$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_q3, 2),
       r'$\lambda=0.60$ m, $v=f\lambda=5\times0.60$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_q3, 2), '1M+1A'),
     P(1, 2, r'該學生改為每秒推拉 10 次，彈簧不變。R 與 C$_2$ 的距離變為多少？', r'The student now pushes and pulls 10 times per second with the same spring. What does the distance between R and C$_2$ become?',
       r'波速不變，波長減半為 0.30 m，R 至 C$_2$ 為半個波長 $=0.15$ m。 \quad 1', r'The speed is unchanged, so the wavelength halves to 0.30 m; R to C$_2$ is half a wavelength $=0.15$ m. \quad 1', '1')],
    **F(spring, lam=3.2, nlam=2.5, labs={1.6: 'C$_1$', 3.2: 'R', 4.8: 'C$_2$'}, dim=(1.6, 4.8, '0.60 m'))),
 SQ(2, T, r'一個揚聲器發出頻率 500 Hz 的聲音。圖 1 顯示某一刻揚聲器前方空氣粒子的分佈，P、Q 和 R 是空氣中三個位置。' + GIV,
    r'A loudspeaker emits sound of frequency 500 Hz. Figure 1 shows the distribution of air particles in front of it at a certain instant. P, Q and R are three positions in the air. ' + GIVE,
    [P(1, 1, r'P、Q 和 R 中，哪些是密部的中心？', r'Which of P, Q and R are centres of compressions?',
       r'P 和 R \quad 1', r'P and R \quad 1', '1'),
     P(2, 3, r'描述聲波經過時，空氣粒子怎樣運動。', r'Describe how the air particles move as the sound wave passes.',
       r'空氣粒子在各自的平衡位置附近來回振動， \quad 1\\ 振動方向與聲波的傳播方向平行。 \quad 1',
       r'Each air particle vibrates back and forth about its equilibrium position, \quad 1\\ parallel to the direction of travel of the wave. \quad 1', '1+1'),
     P(2, 3, r'求 P 與 R 的距離。', r'Find the distance between P and R.',
       r'$\lambda=\dfrac{340}{500}=%s$ m \quad 1M\\ PR $=2\lambda=%s$ m \quad 1A' % (sf(l_q4, 2), sf(2 * l_q4)),
       r'$\lambda=\dfrac{340}{500}=%s$ m \quad 1M\\ PR $=2\lambda=%s$ m \quad 1A' % (sf(l_q4, 2), sf(2 * l_q4)), '1M+1A')],
    **F(dots, lam=1.6, nlam=3.2, labs={0.8: 'P', 3.2: 'Q', 4.0: 'R'}, src=True)),
 SQ(1, T, r'圖 1 列出聲音在四種物質中的速率。', r'Figure 1 lists the speed of sound in four materials.',
    [P(1, 2, r'根據圖 1，比較聲音在氣體、液體和固體中的速率。', r'Using Figure 1, compare the speed of sound in gases, liquids and solids.',
       r'固體中最快，液體其次，氣體中最慢。 \quad 1', r'Fastest in solids, then liquids, slowest in gases. \quad 1', '1'),
     P(2, 3, r'一頭鯨魚在海中發出叫聲，30 km 外的水底咪高峰收到叫聲。叫聲傳到咪高峰需時多少？', r'A whale calls in the sea and the call is picked up by an underwater microphone 30 km away. How long does the call take to reach the microphone?',
       r'$t=\dfrac{30\times10^{3}}{1500}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(30e3 / VW, 2), r'$t=\dfrac{30\times10^{3}}{1500}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(30e3 / VW, 2), '1M+1A'),
     P(1, 2, r'一名學生把耳朵貼在一幅長 17 m 的混凝土牆的一端，同學在另一端敲擊牆壁。求聲音經牆傳到學生所需的時間。', r'A student presses an ear against one end of a concrete wall 17 m long while a classmate knocks on the other end. Find the time taken for the sound to reach the student through the wall.',
       r'$t=\dfrac{17}{3400}=%s$ s \quad 1A' % sf(17 / 3400, 2), r'$t=\dfrac{17}{3400}=%s$ s \quad 1A' % sf(17 / 3400, 2), '1A')],
    fig_zh=tab(_t5z, [3.0] + [1.5] * 4), fig_en=tab(_t5e, [4.0] + [1.6] * 4), **C1),
 SQ(3, T, r'一名工人在一條長 $L$ 的筆直鋼軌一端敲擊一下。在另一端，一名學生把耳朵貼近鋼軌，先後聽到兩下聲音，相隔 2.0 s（圖 1）。（聲音在鋼中的速率 $=5100$ m s$^{-1}$；空氣中聲速 $=340$ m s$^{-1}$）',
    r'A worker strikes one end of a straight steel rail of length $L$. At the other end a student, with an ear close to the rail, hears two sounds 2.0 s apart (Figure 1). (Speed of sound in steel $=5100$ m s$^{-1}$; speed of sound in air $=340$ m s$^{-1}$)',
    [P(1, 2, r'解釋為甚麼學生聽到兩下聲音。', r'Explain why the student hears two sounds.',
       r'聲音分別經鋼軌和空氣傳來，兩者速率不同，所以先後到達。 \quad 1', r'The sound travels through the rail and through the air at different speeds, so the two arrive at different times. \quad 1', '1'),
     P(1, 1, r'哪一下聲音先到達？', r'Which sound arrives first?',
       r'經鋼軌傳來的聲音。 \quad 1', r'The sound through the rail. \quad 1', '1'),
     P(3, 4, r'求 $L$。', r'Find $L$.',
       r'$\dfrac{L}{340}-\dfrac{L}{5100}=2.0$ \quad 1M\\ $L\left(\dfrac{1}{340}-\dfrac{1}{5100}\right)=2.0$ \quad 1M\\ $L=%s$ m \quad 1A' % sf(L_q6),
       r'$\dfrac{L}{340}-\dfrac{L}{5100}=2.0$ \quad 1M\\ $L\left(\dfrac{1}{340}-\dfrac{1}{5100}\right)=2.0$ \quad 1M\\ $L=%s$ m \quad 1A' % sf(L_q6), '1M+1M+1A'),
     P(1, 2, r'若在較熱的日子重做實驗（鋼中聲速不變），兩下聲音相隔的時間會較長還是較短？解釋。', r'If the experiment is repeated on a hotter day (the speed in steel being unchanged), will the interval between the two sounds be longer or shorter? Explain.',
       r'較短：空氣溫度較高，空氣中聲速較大，經空氣傳來的聲音所需時間較短。 \quad 1', r'Shorter: the air is warmer so sound travels faster in it, and the sound through the air takes less time. \quad 1', '1')],
    **F(rail, r'$L$')),
 SQ(2, T, r'太空站內充滿空氣，站外是真空。', r'A space station is filled with air, and outside it is a vacuum.',
    [P(1, 2, r'站內的太空人可以聽到風扇的聲音。解釋。', r'The astronauts inside the station can hear the noise of a fan. Explain.',
       r'站內有空氣作介質，風扇的振動經空氣傳到耳朵。 \quad 1', r'There is air inside to act as the medium; the vibrations of the fan travel through the air to the ears. \quad 1', '1'),
     P(2, 3, r'一名太空人在站外進行太空漫步，站內另一名太空人敲擊太空站的牆。站外的太空人把頭盔緊貼太空站的外殼。他能否聽到敲擊聲？解釋。', r'One astronaut is on a spacewalk outside the station while another, inside, knocks on the wall. The astronaut outside presses his helmet firmly against the outer hull. Can he hear the knocking? Explain.',
       r'能。 \quad 1\\ 振動經太空站外殼及頭盔（固體）傳到頭盔內的空氣，再到耳朵，途中不用經過真空。 \quad 1',
       r'Yes. \quad 1\\ The vibrations pass through the hull and the helmet (solids) into the air inside the helmet and then to his ears, without crossing a vacuum. \quad 1', '1+1'),
     P(2, 3, r'太空漫步期間，太空人之間要用無線電通訊，不能直接對話。解釋原因。', r'During spacewalks, astronauts communicate by radio instead of simply talking to each other. Explain why.',
       r'太空中是真空，聲音不能傳播。 \quad 1\\ 無線電波是電磁波，可以在真空中傳播。 \quad 1', r'Space is a vacuum, so sound cannot travel through it. \quad 1\\ Radio waves are electromagnetic waves and can travel through a vacuum. \quad 1', '1+1')]),
 SQ(2, T, r'在一個工地進行爆破時，一名站在遠處山坡上的觀察員看見爆破的閃光，2.4 s 後才聽到爆炸聲。' + GIV,
    r'During blasting at a construction site, an observer standing on a distant hillside sees the flash of the blast and hears the explosion 2.4 s later. ' + GIVE,
    [P(1, 2, r'為甚麼觀察員先看見閃光，後聽到爆炸聲？', r'Why does the observer see the flash before hearing the explosion?',
       r'光在空氣中的速率比聲音的大得多。 \quad 1', r'Light travels much faster than sound in air. \quad 1', '1'),
     P(2, 3, r'求觀察員與爆破位置的距離。（光傳播所需的時間可略去不計）', r'Find the distance between the observer and the blast. (The time taken by the light may be neglected.)',
       r'$d=vt=340\times2.4$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d_q8), r'$d=vt=340\times2.4$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d_q8), '1M+1A'),
     P(2, 3, r'在一個較冷的日子進行同樣的爆破，觀察員站在相同位置。看見閃光與聽到爆炸聲相隔的時間會較長還是較短？解釋。', r'The same blast is carried out on a colder day with the observer at the same place. Will the time between seeing the flash and hearing the explosion be longer or shorter? Explain.',
       r'較長。 \quad 1\\ 氣溫較低，空氣中聲速較小，聲音走同一距離需時較長。 \quad 1', r'Longer. \quad 1\\ At a lower temperature sound travels more slowly in air, so it takes longer to cover the same distance. \quad 1', '1+1')]),
 SQ(2, T, r'泳池邊一個揚聲器發出頻率 1000 Hz 的聲音，部分聲音進入池水，被水中的泳客聽到。（空氣中聲速 $=340$ m s$^{-1}$；水中聲速 $=1500$ m s$^{-1}$）',
    r'A loudspeaker beside a swimming pool emits sound of frequency 1000 Hz. Some of the sound enters the water and is heard by a swimmer under water. (Speed of sound in air $=340$ m s$^{-1}$; in water $=1500$ m s$^{-1}$)',
    [P(1, 1, r'聲音在水中的頻率是多少？', r'What is the frequency of the sound in the water?',
       r'1000 Hz \quad 1', r'1000 Hz \quad 1', '1'),
     P(2, 3, r'求聲音在空氣中和在水中的波長。', r'Find the wavelength of the sound in air and in water.',
       r'空氣：$\lambda=\dfrac{340}{1000}=%s$ m \quad 1A\\ 水：$\lambda=\dfrac{1500}{1000}=%s$ m \quad 1A' % (sf(0.34, 2), sf(1.5, 2)),
       r'Air: $\lambda=\dfrac{340}{1000}=%s$ m \quad 1A\\ Water: $\lambda=\dfrac{1500}{1000}=%s$ m \quad 1A' % (sf(0.34, 2), sf(1.5, 2)), '1A+1A'),
     P(1, 2, r'解釋為甚麼聲音進入水中後頻率不變。', r'Explain why the frequency does not change when the sound enters the water.',
       r'頻率由聲源（揚聲器）決定，與介質無關。 \quad 1', r'The frequency is determined by the source (the loudspeaker), not by the medium. \quad 1', '1')]),
 SQ(2, T, r'兩名學生用兩個紙杯及一條線製成「電話」（圖 1）。學生甲對着紙杯 A 說話，學生乙把紙杯 B 放在耳邊。',
    r'Two students make a "telephone" from two paper cups and a piece of string (Figure 1). Student X speaks into cup A and student Y holds cup B to his ear.',
    [P(2, 3, r'解釋聲音怎樣由學生甲傳到學生乙的耳中。', r'Explain how the sound travels from X to the ear of Y.',
       r'聲音令紙杯 A 的杯底振動， \quad 1\\ 振動沿拉緊的線傳到紙杯 B 的杯底，杯底振動使杯內空氣振動，傳到耳朵。 \quad 1',
       r'The sound makes the base of cup A vibrate; \quad 1\\ the vibration passes along the taut string to the base of cup B, which vibrates and makes the air in it vibrate, reaching the ear. \quad 1', '1+1'),
     P(1, 2, r'為甚麼線必須拉緊？', r'Why must the string be kept taut?',
       r'鬆弛的線不能有效地把振動傳下去。 \quad 1', r'A slack string cannot pass the vibrations along effectively. \quad 1', '1'),
     P(1, 2, r'第三名學生用手指捏住線的中間。學生乙會聽到甚麼？解釋。', r'A third student pinches the middle of the string. What will Y hear? Explain.',
       r'聽不到（或很微弱），因為被捏住的位置不能振動，振動傳不過去。 \quad 1', r'Nothing (or very little), because the pinched part cannot vibrate, so the vibrations cannot pass. \quad 1', '1'),
     P(1, 1, r'沿線傳播的波是縱波還是橫波？', r'Is the wave travelling along the string longitudinal or transverse?',
       r'縱波 \quad 1', r'Longitudinal \quad 1', '1')],
    **F(cups)),
 SQ(1, T, r'圖 1 比較聲波和光波。', r'Figure 1 compares sound waves and light waves.',
    [P(3, 3, r'寫出圖 1 中 (i) 至 (v) 的內容。', r'Fill in (i) to (v) in Figure 1.',
       r'(i) 不能；(ii) 能 \quad 1\\ (iii) 縱波；(iv) 橫波 \quad 1\\ (v) $3\times10^{8}$ m s$^{-1}$ \quad 1',
       r'(i) no; (ii) yes \quad 1\\ (iii) longitudinal; (iv) transverse \quad 1\\ (v) $3\times10^{8}$ m s$^{-1}$ \quad 1', '1+1+1'),
     P(1, 2, r'舉出一個日常例子，顯示光在空氣中比聲音傳播得快。', r'Give one everyday example showing that light travels faster than sound in air.',
       r'例如：先看見閃電，後聽到雷聲／先看見遠處的煙花，後聽到爆炸聲。 \quad 1', r'e.g. lightning is seen before thunder is heard / distant fireworks are seen before the bang is heard. \quad 1', '1')],
    fig_zh=tab([['', '聲波', '光波'], ['能否在真空中傳播', '(i)', '(ii)'], ['縱波或橫波', '(iii)', '(iv)'], ['在空氣中的速率', '340 m s$^{-1}$', '(v)']], [3.6, 2.4, 2.4]),
    fig_en=tab([['', 'sound waves', 'light waves'], ['travel through a vacuum?', '(i)', '(ii)'], ['longitudinal or transverse', '(iii)', '(iv)'], ['speed in air', '340 m s$^{-1}$', '(v)']], [4.6, 2.6, 2.6]), **C1),
 SQ(3, T, r'海上進行一次水底爆破測試。在岸邊的監測站，一個水底咪高峰和一個在空氣中的咪高峰先後收到爆炸聲，兩者相隔 3.0 s。假設聲音經水及經空氣到達監測站所走的距離相同。（空氣中聲速 $=340$ m s$^{-1}$；水中聲速 $=1500$ m s$^{-1}$）',
    r'An underwater blast test is carried out at sea. At a monitoring station on the shore, an underwater microphone and a microphone in the air pick up the explosion 3.0 s apart. Assume the sound travels the same distance to the station through water and through air. (Speed of sound in air $=340$ m s$^{-1}$; in water $=1500$ m s$^{-1}$)',
    [P(1, 2, r'哪一個咪高峰先收到爆炸聲？解釋。', r'Which microphone picks up the explosion first? Explain.',
       r'水底咪高峰，因為聲音在水中傳播得比在空氣中快。 \quad 1', r'The underwater microphone, because sound travels faster in water than in air. \quad 1', '1'),
     P(3, 4, r'求爆炸位置與監測站的距離。', r'Find the distance between the explosion and the station.',
       r'$\dfrac{d}{340}-\dfrac{d}{1500}=3.0$ \quad 1M\\ $d\left(\dfrac{1}{340}-\dfrac{1}{1500}\right)=3.0$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(d_q12),
       r'$\dfrac{d}{340}-\dfrac{d}{1500}=3.0$ \quad 1M\\ $d\left(\dfrac{1}{340}-\dfrac{1}{1500}\right)=3.0$ \quad 1M\\ $d=%s$ m \quad 1A' % sf(d_q12), '1M+1M+1A'),
     P(1, 2, r'監測站人員同時看見爆炸產生的水柱。解釋為甚麼計算時可略去光傳到監測站所需的時間。', r'The staff at the station also see the column of water thrown up. Explain why the time taken by the light to reach the station can be neglected in the calculation.',
       r'光速（$3\times10^{8}$ m s$^{-1}$）遠大於聲速，光走這段距離只需約 $%s\times10^{-6}$ s，與 3.0 s 比較可略去。 \quad 1' % sf(tl_q12 * 1e6, 2),
       r'Light ($3\times10^{8}$ m s$^{-1}$) is far faster than sound; it covers the distance in only about $%s\times10^{-6}$ s, negligible compared with 3.0 s. \quad 1' % sf(tl_q12 * 1e6, 2), '1')]),
 SQ(3, T, r'圖 1 顯示空氣中的聲速在不同溫度下的數值。', r'Figure 1 shows the speed of sound in air at different temperatures.',
    [P(1, 2, r'描述聲速與溫度的關係。', r'Describe the relationship between the speed of sound and the temperature.',
       r'溫度越高，聲速越大（溫度每升高 10 °C，聲速增加約 6 m s$^{-1}$）。 \quad 1', r'The higher the temperature, the greater the speed (it increases by about 6 m s$^{-1}$ for every 10 °C rise). \quad 1', '1'),
     P(1, 1, r'估計 25 °C 時空氣中的聲速。', r'Estimate the speed of sound in air at 25 °C.',
       r'346 m s$^{-1}$ \quad 1', r'346 m s$^{-1}$ \quad 1', '1'),
     P(2, 3, r'一名學生站在一幅牆前 170 m 處拍手。分別在 0 °C 和 40 °C 時，他由拍手至聽到回聲所需的時間相差多少？', r'A student claps 170 m in front of a wall. By how much does the time between the clap and the echo differ at 0 °C and at 40 °C?',
       r'$t=\dfrac{340}{331}-\dfrac{340}{355}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(dt_q13, 2), r'$t=\dfrac{340}{331}-\dfrac{340}{355}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(dt_q13, 2), '1M+1A'),
     P(2, 3, r'一個音叉發出頻率 512 Hz 的聲音。求這聲音在 0 °C 和 40 °C 的空氣中的波長。', r'A tuning fork emits sound of frequency 512 Hz. Find its wavelength in air at 0 °C and at 40 °C.',
       r'0 °C：$\lambda=\dfrac{331}{512}=%s$ m \quad 1A\\ 40 °C：$\lambda=\dfrac{355}{512}=%s$ m \quad 1A' % (sf(331 / 512), sf(355 / 512)),
       r'0 °C: $\lambda=\dfrac{331}{512}=%s$ m \quad 1A\\ 40 °C: $\lambda=\dfrac{355}{512}=%s$ m \quad 1A' % (sf(331 / 512), sf(355 / 512)), '1A+1A')],
    fig_zh=tab(_t13z, [3.4] + [1.0] * 5), fig_en=tab(_t13e, [4.4] + [1.0] * 5), **C1),
 SQ(1, T, r'一名學生在鼓皮上放了一些米粒（圖 1）。', r'A student puts some grains of rice on the skin of a drum (Figure 1).',
    [P(1, 2, r'用鼓棒敲擊鼓皮。描述米粒的情況。', r'The drum skin is struck with a drumstick. Describe what happens to the rice.',
       r'米粒在鼓皮上跳動。 \quad 1', r'The rice grains jump up and down on the skin. \quad 1', '1'),
     P(1, 2, r'由此解釋鼓聲是怎樣產生的。', r'Hence explain how the sound of the drum is produced.',
       r'鼓皮振動，令周圍的空氣振動，產生聲音。 \quad 1', r'The drum skin vibrates and makes the surrounding air vibrate, producing sound. \quad 1', '1'),
     P(1, 2, r'用手按住鼓皮後，鼓聲立即停止。解釋。', r'When a hand is pressed on the skin, the sound stops at once. Explain.',
       r'鼓皮停止振動，不再產生聲音。 \quad 1', r'The skin stops vibrating, so no more sound is produced. \quad 1', '1')],
    **F(drum)),
 SQ(2, T, r'學生甲在一張長 1.6 m 的木桌一端輕敲桌面，學生乙在桌的另一端。（聲音在木中的速率 $=4000$ m s$^{-1}$；空氣中聲速 $=340$ m s$^{-1}$）',
    r'Student X taps gently on one end of a wooden table 1.6 m long while student Y is at the other end. (Speed of sound in wood $=4000$ m s$^{-1}$; speed of sound in air $=340$ m s$^{-1}$)',
    [P(2, 3, r'與耳朵離開桌面時比較，學生乙把耳朵貼在桌面時聽到的敲擊聲較響還是較弱？解釋。', r'Compared with keeping the ear away from the table, does Y hear the tapping louder or fainter with an ear pressed on the table? Explain.',
       r'較響。 \quad 1\\ 木（固體）傳聲時損失的能量較少。 \quad 1', r'Louder. \quad 1\\ Less energy is lost when sound travels through the wood (a solid). \quad 1', '1+1'),
     P(2, 3, r'求聲音經木桌及經空氣傳到學生乙所需的時間。', r'Find the times taken for the sound to reach Y through the table and through the air.',
       r'木：$t=\dfrac{1.6}{4000}=%s\times10^{-4}$ s \quad 1A\\ 空氣：$t=\dfrac{1.6}{340}=%s\times10^{-3}$ s \quad 1A' % (sf(tw15 * 1e4, 2), sf(ta15 * 1e3, 2)),
       r'Wood: $t=\dfrac{1.6}{4000}=%s\times10^{-4}$ s \quad 1A\\ Air: $t=\dfrac{1.6}{340}=%s\times10^{-3}$ s \quad 1A' % (sf(tw15 * 1e4, 2), sf(ta15 * 1e3, 2)), '1A+1A'),
     P(1, 2, r'人耳要分辨兩下聲音，兩者最少要相隔 0.10 s。學生乙能否分辨出經木桌和經空氣傳來的兩下聲音？解釋。', r'To distinguish two sounds, the human ear needs them to be at least 0.10 s apart. Can Y distinguish the sound through the table from that through the air? Explain.',
       r'不能，兩者只相隔約 $%s$ s，遠少於 0.10 s。 \quad 1' % sf(ta15 - tw15, 2), r'No. They are only about $%s$ s apart, far less than 0.10 s. \quad 1' % sf(ta15 - tw15, 2), '1')]),
 SQ(2, T, r'一個揚聲器發出頻率 680 Hz 的聲音。圖 1 顯示某一刻揚聲器前方空氣粒子的分佈。' + GIV,
    r'A loudspeaker emits sound of frequency 680 Hz. Figure 1 shows the distribution of air particles in front of it at a certain instant. ' + GIVE,
    [P(1, 1, r'P 是密部還是疏部的中心？', r'Is P the centre of a compression or of a rarefaction?',
       r'密部 \quad 1', r'A compression \quad 1', '1'),
     P(2, 3, r'解釋揚聲器的紙盆怎樣在前方的空氣中產生密部和疏部。', r'Explain how the cone of the loudspeaker produces compressions and rarefactions in the air in front of it.',
       r'紙盆向前推時，把前方的空氣壓縮，形成密部。 \quad 1\\ 紙盆向後退時，前方的空氣變得疏散，形成疏部。 \quad 1',
       r'When the cone moves forward it squeezes the air in front, forming a compression. \quad 1\\ When it moves back the air in front spreads out, forming a rarefaction. \quad 1', '1+1'),
     P(2, 3, r'求這聲音的波長。', r'Find the wavelength of the sound.',
       r'$\lambda=\dfrac{340}{680}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(VA / 680, 2), r'$\lambda=\dfrac{340}{680}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(VA / 680, 2), '1M+1A'),
     P(1, 2, r'緊貼紙盆的空氣粒子會否到達遠處的聽者？解釋。', r'Do the air particles next to the cone reach a distant listener? Explain.',
       r'不會，空氣粒子只在平衡位置附近振動，聲波傳遞的是能量。 \quad 1', r'No. The particles only vibrate about their equilibrium positions; the wave carries energy, not air. \quad 1', '1')],
    **F(speaker_dots)),
 SQ(2, T, r'圖 1 列出在相同溫度下，聲音在三種氣體中的速率。', r'Figure 1 lists the speed of sound in three gases at the same temperature.',
    [P(2, 3, r'一個音叉發出頻率 500 Hz 的聲音。求這聲音在二氧化碳和在氦中的波長。', r'A tuning fork emits sound of frequency 500 Hz. Find its wavelength in carbon dioxide and in helium.',
       r'二氧化碳：$\lambda=\dfrac{265}{500}=%s$ m \quad 1A\\ 氦：$\lambda=\dfrac{1000}{500}=%s$ m \quad 1A' % (sf(265 / 500), sf(1000 / 500)),
       r'Carbon dioxide: $\lambda=\dfrac{265}{500}=%s$ m \quad 1A\\ Helium: $\lambda=\dfrac{1000}{500}=%s$ m \quad 1A' % (sf(265 / 500), sf(1000 / 500)), '1A+1A'),
     P(1, 1, r'這聲音由空氣進入一個充滿氦的氣球時，頻率有沒有改變？', r'Does the frequency of the sound change when it passes from the air into a balloon filled with helium?',
       r'沒有改變（仍是 500 Hz）。 \quad 1', r'No (it is still 500 Hz). \quad 1', '1'),
     P(2, 3, r'求這聲音穿過直徑 0.30 m 的氦氣球所需的時間。', r'Find the time taken for the sound to cross a helium balloon of diameter 0.30 m.',
       r'$t=\dfrac{0.30}{1000}$ \quad 1M\\ $=%s\times10^{-4}$ s \quad 1A' % sf(t_q17 * 1e4, 2), r'$t=\dfrac{0.30}{1000}$ \quad 1M\\ $=%s\times10^{-4}$ s \quad 1A' % sf(t_q17 * 1e4, 2), '1M+1A')],
    fig_zh=tab(_t17z, [3.0, 2.0, 1.6, 1.6]), fig_en=tab(_t17e, [4.0, 2.6, 1.6, 1.6]), **C1),
 SQ(2, T, r'一個揚聲器發出頻率很低的聲音，一枝點着的蠟燭放在揚聲器前方（圖 1）。',
    r'A loudspeaker emits a sound of very low frequency, and a lighted candle is placed in front of it (Figure 1).',
    [P(1, 2, r'描述燭火的情況。', r'Describe what happens to the flame.',
       r'燭火向着及背着揚聲器來回擺動。 \quad 1', r'The flame flickers back and forth, towards and away from the loudspeaker. \quad 1', '1'),
     P(2, 3, r'一名學生說：「聲音是由揚聲器流向燭火的空氣。」用 (a) 的觀察解釋這說法為何錯誤。', r'A student says, "Sound is air flowing from the loudspeaker to the flame." Use the observation in (a) to explain why this is wrong.',
       r'燭火只在原來位置附近來回擺動，並沒有被持續吹向遠離揚聲器的一方。 \quad 1\\ 這表示空氣粒子只在平衡位置附近振動，聲波傳遞的是能量而不是空氣。 \quad 1',
       r'The flame only moves back and forth about its original position; it is not blown steadily away from the speaker. \quad 1\\ So the air particles just vibrate about their equilibrium positions; the wave carries energy, not air. \quad 1', '1+1'),
     P(1, 2, r'若聲音的頻率增加，而響度不變，燭火的擺動有何改變？', r'If the frequency of the sound is increased with the loudness unchanged, how does the motion of the flame change?',
       r'燭火擺動得較快（每秒來回擺動的次數較多）。 \quad 1', r'The flame flickers faster (more back-and-forth movements per second). \quad 1', '1')],
    **F(speaker_candle)),
 SQ(2, T, r'圖 1 的裝置用來量度聲音在鋼中的速率。在鋼棒左端敲擊一下，聲音到達感應器 A 時計時器開始計時，到達感應器 B 時停止計時。A 與 B 相距 1.20 m，計時器的讀數為 0.24 ms。',
    r'The set-up in Figure 1 is used to measure the speed of sound in steel. The left end of the rod is struck once. The timer starts when the sound reaches sensor A and stops when it reaches sensor B. A and B are 1.20 m apart and the timer reads 0.24 ms.',
    [P(2, 3, r'求聲音在鋼中的速率。', r'Find the speed of sound in steel.',
       r'$v=\dfrac{1.20}{0.24\times10^{-3}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_q19, 2), r'$v=\dfrac{1.20}{0.24\times10^{-3}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_q19, 2), '1M+1A'),
     P(2, 3, r'若改用兩個在空氣中相距 1.20 m 的咪高峰量度空氣中的聲速，估計計時器的讀數。' + GIV, r'If two microphones 1.20 m apart in air are used instead to measure the speed of sound in air, estimate the timer reading. ' + GIVE,
       r'$t=\dfrac{1.20}{340}$ \quad 1M\\ $=%s\times10^{-3}$ s（約 %s ms） \quad 1A' % (sf(ta_q19 * 1e3), sf(ta_q19 * 1e3)),
       r'$t=\dfrac{1.20}{340}$ \quad 1M\\ $=%s\times10^{-3}$ s (about %s ms) \quad 1A' % (sf(ta_q19 * 1e3), sf(ta_q19 * 1e3)), '1M+1A'),
     P(1, 2, r'解釋為甚麼量度鋼中的聲速時，A 與 B 應相距較遠。', r'Explain why A and B should be placed far apart when measuring the speed of sound in steel.',
       r'聲音在鋼中很快，所量的時間很短；距離較遠可令時間較長，百分誤差較小。 \quad 1', r'Sound is very fast in steel so the time is very short; a larger separation gives a longer time and a smaller percentage error. \quad 1', '1')],
    **F(rod, '1.20 m')),
 SQ(3, T, r'一名地質學家用錘敲擊一塊大岩石的表面。一個埋在同一塊岩石內的感應器，以及一個在空氣中的咪高峰，與敲擊點都相距 600 m。感應器在敲擊後 0.12 s 收到聲音。' + GIV,
    r'A geologist strikes the surface of a large rock with a hammer. A sensor buried in the same rock and a microphone in the air are both 600 m from the point struck. The sensor picks up the sound 0.12 s after the strike. ' + GIVE,
    [P(2, 3, r'求聲音在這岩石中的速率。', r'Find the speed of sound in this rock.',
       r'$v=\dfrac{600}{0.12}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_q20, 2), r'$v=\dfrac{600}{0.12}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_q20, 2), '1M+1A'),
     P(1, 2, r'求聲音經空氣傳到咪高峰所需的時間。', r'Find the time taken for the sound to reach the microphone through the air.',
       r'$t=\dfrac{600}{340}=%s$ s \quad 1A' % sf(ta_q20), r'$t=\dfrac{600}{340}=%s$ s \quad 1A' % sf(ta_q20), '1A'),
     P(1, 1, r'感應器和咪高峰收到聲音的時間相差多少？', r'What is the difference between the times at which the sensor and the microphone pick up the sound?',
       r'$%s-0.12=%s$ s \quad 1A' % (sf(ta_q20), sf(ta_q20 - 0.12)), r'$%s-0.12=%s$ s \quad 1A' % (sf(ta_q20), sf(ta_q20 - 0.12)), '1A'),
     P(1, 2, r'參考物質中粒子的排列，解釋為甚麼聲音在岩石中傳播得比在空氣中快。', r'With reference to the arrangement of particles, explain why sound travels faster in rock than in air.',
       r'岩石（固體）中的粒子緊密排列並互相緊扣，振動能迅速傳給鄰近粒子；空氣中的粒子相距很遠。 \quad 1',
       r'In rock (a solid) the particles are closely packed and strongly bound, so vibrations are passed on quickly to neighbours; in air the particles are far apart. \quad 1', '1')]),
]

# ======================================================================
#  echo — SQ（10 題）
# ======================================================================
T = 'echo'
t_e1 = 2 * 119 / VA
_m2 = (8.9 + 8.8 + 9.0) / 3; T_e2 = _m2 / 20; v_e2 = 150 / T_e2
v_e3 = (2.00 - 0.50) / ((5.90 - 1.48) * 1e-3)
_t3z = [['$d$ / m', '0.50', '1.00', '1.50', '2.00'], ['計時器讀數 / ms', '1.48', '2.95', '4.40', '5.90']]
_t3e = [['$d$ / m', '0.50', '1.00', '1.50', '2.00'], ['timer reading / ms', '1.48', '2.95', '4.40', '5.90']]
dX4 = VW * 0.60 / 2; tY4 = 2 * (dX4 + 150) / VW
dn5 = VA * 1.2 / 2; t5b = 2 * (510 - dn5) / VA
dc6 = 25 * 1.6; ds6 = VA * 1.6; d6 = (ds6 + dc6) / 2
d7 = VA * 0.25 / 2; t7b = 2 * 8 / VA
v8 = 100 / 0.35
tf9 = 2 * 2.50 / VA; dh9 = VA * 4.41e-3 / 2; h9 = 2.50 - dh9
d10 = VA * 0.30 / 2

Q += [
 SQ(1, T, r'一名學生站在一幅大牆前 119 m 處拍手一下（圖 1）。' + GIV, r'A student stands 119 m in front of a large wall and claps once (Figure 1). ' + GIVE,
    [P(1, 2, r'甚麼是回聲？', r'What is an echo?',
       r'聲音遇到障礙物（例如牆）後反射回來的聲音。 \quad 1', r'Sound that is reflected back from an obstacle (e.g. a wall). \quad 1', '1'),
     P(2, 3, r'求學生拍手後多久聽到回聲。', r'Find how long after clapping the student hears the echo.',
       r'$t=\dfrac{2\times119}{340}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(t_e1, 2), r'$t=\dfrac{2\times119}{340}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(t_e1, 2), '1M+1A'),
     P(1, 1, r'學生後退至離牆 238 m 處再拍手。他要多久才聽到回聲？', r'The student moves back to 238 m from the wall and claps again. How long does the echo take now?',
       r'%s s \quad 1' % sf(2 * t_e1, 2), r'%s s \quad 1' % sf(2 * t_e1, 2), '1')],
    **F(clapwall, '119 m')),
 SQ(2, T, r'一名學生站在一幅大牆前 75 m 處連續拍手，並調整節奏，使每下拍手剛好與上一下拍手的回聲同時發生。同學用秒錶量度 20 個拍手間隔所需的時間，重複三次，結果如圖 1 所示。',
    r'A student stands 75 m in front of a large wall and claps repeatedly, adjusting the rhythm so that each clap coincides with the echo of the previous clap. A classmate uses a stopwatch to time 20 intervals between claps, three times. The results are shown in Figure 1.',
    [P(1, 2, r'為甚麼量度 20 個拍手間隔的時間，而不是只量度 1 個？', r'Why are 20 intervals timed instead of just one?',
       r'時間較長，可減少反應時間引起的百分誤差。 \quad 1', r'The time is longer, so the percentage error due to reaction time is smaller. \quad 1', '1'),
     P(3, 4, r'求空氣中的聲速。', r'Find the speed of sound in air.',
       r'平均時間 $=\dfrac{8.9+8.8+9.0}{3}=8.9$ s \quad 1M\\ 每個間隔 $=\dfrac{8.9}{20}=0.445$ s \quad 1M\\ $v=\dfrac{2\times75}{0.445}=%s$ m s$^{-1}$ \quad 1A' % sf(v_e2),
       r'Mean time $=\dfrac{8.9+8.8+9.0}{3}=8.9$ s \quad 1M\\ Each interval $=\dfrac{8.9}{20}=0.445$ s \quad 1M\\ $v=\dfrac{2\times75}{0.445}=%s$ m s$^{-1}$ \quad 1A' % sf(v_e2), '1M+1M+1A'),
     P(1, 2, r'寫出一項進行這個實驗時應注意的事項。', r'State one precaution to take in this experiment.',
       r'例如：在空曠的地方進行，附近不應有其他反射聲音的物體／拍手聲要短促而響亮。 \quad 1', r'e.g. Do it in an open space with no other reflecting surfaces nearby / the claps should be short and loud. \quad 1', '1')],
    fig_zh=tab([['試次', '1', '2', '3'], ['20 個間隔的時間 / s', '8.9', '8.8', '9.0']], [3.6, 1.2, 1.2, 1.2]),
    fig_en=tab([['trial', '1', '2', '3'], ['time for 20 intervals / s', '8.9', '8.8', '9.0']], [4.2, 1.2, 1.2, 1.2]), **C1),
 SQ(3, T, r'學生用圖 1 的裝置量度空氣中的聲速。聲音到達咪高峰 A 時計時器開始計時，到達 B 時停止計時。學生在聲源 S 把兩塊木塊互相敲擊，並改變 A 與 B 的距離 $d$。',
    r'A student uses the set-up in Figure 1 to measure the speed of sound in air. The timer starts when the sound reaches microphone A and stops when it reaches B. The student knocks two wooden blocks together at the source S and varies the separation $d$ of A and B.',
    [P(1, 2, r'聲源 S 應放在甚麼位置？', r'Where should the source S be placed?',
       r'在 A 和 B 的連線上，並在兩個咪高峰之外（A 的外側）。 \quad 1', r'On the line through A and B, outside the gap between them (beyond A). \quad 1', '1'),
     P(2, 3, r'表 1 列出結果。用第一組及最後一組數據求聲速。', r'Table 1 shows the results. Use the first and the last sets of data to find the speed of sound.',
       r'$v=\dfrac{2.00-0.50}{(5.90-1.48)\times10^{-3}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_e3),
       r'$v=\dfrac{2.00-0.50}{(5.90-1.48)\times10^{-3}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v_e3), '1M+1A',
       fig_zh=tab(_t3z, [3.2] + [1.1] * 4), fig_en=tab(_t3e, [3.6] + [1.1] * 4), cap_zh='表 1', cap_en='Table 1'),
     P(1, 2, r'為甚麼用兩組數據的差計算，比只用 $d=0.50$ m 一組數據計算較準確？', r'Why is using the difference between two sets of data more accurate than using the single set at $d=0.50$ m?',
       r'計時器每次啟動及停止的固定延誤會互相抵消，而且距離及時間的差較大，百分誤差較小。 \quad 1',
       r'Any fixed delay in starting and stopping the timer cancels out, and the differences in distance and time are larger, so the percentage error is smaller. \quad 1', '1'),
     P(1, 2, r'若 $d$ 只有 0.10 m，為甚麼結果會較不準確？', r'Why would the result be less accurate if $d$ were only 0.10 m?',
       r'所量的時間很短（約 0.3 ms），百分誤差很大。 \quad 1', r'The time would be very short (about 0.3 ms), so the percentage error would be large. \quad 1', '1')],
    **F(mics, r'$d$')),
 SQ(2, T, r'一艘測量船位於 X 處時，向海床垂直發出一個超聲波脈衝，0.60 s 後收到回聲（圖 1）。（聲音在海水中的速率 $=1500$ m s$^{-1}$）',
    r'A survey ship at position X sends an ultrasonic pulse vertically down to the seabed and receives the echo 0.60 s later (Figure 1). (Speed of sound in sea water $=1500$ m s$^{-1}$)',
    [P(2, 3, r'求 X 處海水的深度。', r'Find the depth of the sea at X.',
       r'$d=\dfrac{1500\times0.60}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(dX4), r'$d=\dfrac{1500\times0.60}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(dX4), '1M+1A'),
     P(2, 3, r'船駛到 Y 處，那裏的海水比 X 處深 150 m。求在 Y 處由發出脈衝至收到回聲所需的時間。', r'The ship moves to Y, where the sea is 150 m deeper than at X. Find the time between sending a pulse and receiving its echo at Y.',
       r'$t=\dfrac{2\times(450+150)}{1500}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(tY4, 2), r'$t=\dfrac{2\times(450+150)}{1500}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(tY4, 2), '1M+1A'),
     P(1, 2, r'為甚麼要發出短促的脈衝，而不是連續的聲音？', r'Why are short pulses used instead of a continuous sound?',
       r'使回聲與發出的脈衝清楚分開，才能量度兩者相隔的時間。 \quad 1', r'So that the echo can be clearly separated from the outgoing pulse and the time between them measured. \quad 1', '1')],
    **F(ship)),
 SQ(2, T, r'一名遠足人士 P 站在兩幅相距 510 m 的平行垂直峭壁 X 和 Y 之間（圖 1）。他拍手一下，1.2 s 後聽到第一個回聲。' + GIV,
    r'A hiker P stands between two parallel vertical cliffs X and Y that are 510 m apart (Figure 1). He claps once and hears the first echo 1.2 s later. ' + GIVE,
    [P(2, 3, r'求 P 與較近的峭壁的距離。', r'Find the distance between P and the nearer cliff.',
       r'$d=\dfrac{340\times1.2}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(dn5), r'$d=\dfrac{340\times1.2}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(dn5), '1M+1A'),
     P(2, 3, r'他在拍手後多久聽到第二個回聲？', r'How long after the clap does he hear the second echo?',
       r'與另一峭壁相距 $510-%s=%s$ m \quad 1M\\ $t=\dfrac{2\times%s}{340}=%s$ s \quad 1A' % (sf(dn5), sf(510 - dn5), sf(510 - dn5), sf(t5b, 2)),
       r'Distance to the other cliff $=510-%s=%s$ m \quad 1M\\ $t=\dfrac{2\times%s}{340}=%s$ s \quad 1A' % (sf(dn5), sf(510 - dn5), sf(510 - dn5), sf(t5b, 2)), '1M+1A'),
     P(1, 2, r'其後他還聽到一些較弱的回聲。解釋。', r'Afterwards he hears some fainter echoes. Explain.',
       r'聲音在兩幅峭壁之間來回多次反射。 \quad 1', r'The sound is reflected back and forth several times between the two cliffs. \quad 1', '1')],
    **F(cliffs, xp=3.2, dall='510 m')),
 SQ(3, T, r'一輛汽車以 25 m s$^{-1}$ 的速率沿直路駛向一幅垂直峭壁（圖 1）。司機在汽車與峭壁相距 $d$ 時短暫鳴響號角，1.6 s 後聽到回聲。' + GIV,
    r'A car travels at 25 m s$^{-1}$ along a straight road towards a vertical cliff (Figure 1). The driver sounds the horn briefly when the car is a distance $d$ from the cliff, and hears the echo 1.6 s later. ' + GIVE,
    [P(1, 1, r'在這 1.6 s 內，汽車行駛了多遠？', r'How far does the car travel in these 1.6 s?',
       r'$25\times1.6=%s$ m \quad 1' % sf(dc6, 2), r'$25\times1.6=%s$ m \quad 1' % sf(dc6, 2), '1'),
     P(1, 1, r'在這 1.6 s 內，聲音走過的總路程是多少？', r'What total distance does the sound travel in these 1.6 s?',
       r'$340\times1.6=%s$ m \quad 1' % sf(ds6), r'$340\times1.6=%s$ m \quad 1' % sf(ds6), '1'),
     P(2, 3, r'求 $d$。', r'Find $d$.',
       r'$d+(d-%s)=%s$ \quad 1M\\ $d=%s$ m \quad 1A' % (sf(dc6, 2), sf(ds6), sf(d6)), r'$d+(d-%s)=%s$ \quad 1M\\ $d=%s$ m \quad 1A' % (sf(dc6, 2), sf(ds6), sf(d6)), '1M+1A')],
    **F(car_wall, r'25 m s$^{-1}$', r'$d$')),
 SQ(2, T, r'一名探險者在山洞內大叫，0.25 s 後聽到由洞壁反射的回聲。' + GIV, r'An explorer shouts in a cave and hears the echo from the cave wall 0.25 s later. ' + GIVE,
    [P(2, 3, r'求探險者與洞壁的距離。', r'Find the distance between the explorer and the cave wall.',
       r'$d=\dfrac{340\times0.25}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d7), r'$d=\dfrac{340\times0.25}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d7), '1M+1A'),
     P(2, 3, r'人耳要分辨原來的聲音和回聲，兩者最少要相隔 0.10 s。解釋為甚麼在一間長 8 m 的課室內拍手，聽不到清晰的回聲。', r'To distinguish a sound from its echo, the human ear needs them to be at least 0.10 s apart. Explain why no distinct echo is heard when clapping in a classroom 8 m long.',
       r'回聲在 $\dfrac{2\times8}{340}\approx%s$ s 後已經到達， \quad 1\\ 少於 0.10 s，與原來的聲音混在一起，不能分辨。 \quad 1' % sf(t7b, 2),
       r'The echo arrives after only $\dfrac{2\times8}{340}\approx%s$ s, \quad 1\\ less than 0.10 s, so it merges with the original sound and cannot be distinguished. \quad 1' % sf(t7b, 2), '1+1')]),
 SQ(2, T, r'一名學生站在一幅牆前 50 m 處拍手一下。同學看見他拍手時按動秒錶，聽到回聲時停止秒錶，讀數為 0.35 s。',
    r'A student stands 50 m in front of a wall and claps once. A classmate starts a stopwatch on seeing the clap and stops it on hearing the echo. The reading is 0.35 s.',
    [P(2, 3, r'由這些數據求空氣中的聲速。', r'Use these data to find the speed of sound in air.',
       r'$v=\dfrac{2\times50}{0.35}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v8), r'$v=\dfrac{2\times50}{0.35}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v8), '1M+1A'),
     P(1, 2, r'實際的聲速約為 340 m s$^{-1}$。解釋為甚麼所得結果誤差這麼大。', r'The actual speed is about 340 m s$^{-1}$. Explain why the result has such a large error.',
       r'所量的時間（約 0.3 s）很短，與按秒錶的反應時間相若。 \quad 1', r'The time measured (about 0.3 s) is very short, comparable to the reaction time in operating the stopwatch. \quad 1', '1'),
     P(2, 3, r'提出兩項改善這個實驗的方法。', r'Suggest two ways to improve this experiment.',
       r'任何兩項：站在離牆較遠的位置／連續拍手，使每下拍手與回聲同時發生，量度多個間隔的總時間／用咪高峰及電子計時器代替秒錶／重複量度取平均值。 \quad 1+1',
       r'Any two: stand further from the wall / clap repeatedly so that each clap coincides with the echo and time many intervals / use microphones and an electronic timer instead of a stopwatch / repeat and take the average. \quad 1+1', '1+1')]),
 SQ(3, T, r'一個超聲波感應器裝在天花板上，感應器與地面相距 2.50 m。感應器向下發出脈衝，用來量度站在下方的人的身高（圖 1）。感應器取空氣中的聲速為 340 m s$^{-1}$ 計算距離。',
    r'An ultrasonic sensor is fixed to the ceiling, 2.50 m above the floor. It sends pulses downwards to measure the height of a person standing below it (Figure 1). The sensor takes the speed of sound in air as 340 m s$^{-1}$ when calculating distances.',
    [P(2, 3, r'下方沒有人時，脈衝由地面反射。求發出脈衝後多久收到回聲。', r'With nobody below, the pulse is reflected by the floor. Find how long after emission the echo is received.',
       r'$t=\dfrac{2\times2.50}{340}$ \quad 1M\\ $=%s\times10^{-2}$ s（%s ms） \quad 1A' % (sf(tf9 * 1e2), sf(tf9 * 1e3)), r'$t=\dfrac{2\times2.50}{340}$ \quad 1M\\ $=%s\times10^{-2}$ s (%s ms) \quad 1A' % (sf(tf9 * 1e2), sf(tf9 * 1e3)), '1M+1A'),
     P(2, 3, r'一人站在感應器下方，回聲在發出脈衝後 4.41 ms 收到。求此人的身高。', r'A person stands below the sensor and the echo is received 4.41 ms after emission. Find the height of the person.',
       r'感應器至頭頂 $=\dfrac{340\times4.41\times10^{-3}}{2}=%s$ m \quad 1M\\ 身高 $=2.50-%s=%s$ m \quad 1A' % (sf(dh9), sf(dh9), sf(h9)),
       r'Sensor to top of head $=\dfrac{340\times4.41\times10^{-3}}{2}=%s$ m \quad 1M\\ Height $=2.50-%s=%s$ m \quad 1A' % (sf(dh9), sf(dh9), sf(h9)), '1M+1A'),
     P(2, 3, r'某天氣溫較高，實際聲速大於 340 m s$^{-1}$，但感應器仍以 340 m s$^{-1}$ 計算。感應器顯示的身高會偏高還是偏低？解釋。', r'On a hotter day the actual speed of sound is greater than 340 m s$^{-1}$, but the sensor still uses 340 m s$^{-1}$. Will the height shown be too high or too low? Explain.',
       r'實際聲速較大，回聲較早收到，計算出感應器至頭頂的距離偏小， \quad 1\\ 所以顯示的身高偏高。 \quad 1',
       r'The sound is actually faster, so the echo returns sooner and the calculated distance from the sensor to the head is too small, \quad 1\\ so the height shown is too high. \quad 1', '1+1')],
    **F(ceiling)),
 SQ(1, T, r'一名學生在一個空置的禮堂內大叫，0.30 s 後聽到由對面牆壁反射的回聲。' + GIV, r'A student shouts in an empty hall and hears the echo from the opposite wall 0.30 s later. ' + GIVE,
    [P(2, 3, r'求學生與對面牆壁的距離。', r'Find the distance between the student and the opposite wall.',
       r'$d=\dfrac{340\times0.30}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d10, 2), r'$d=\dfrac{340\times0.30}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(d10, 2), '1M+1A'),
     P(1, 2, r'禮堂掛上厚窗簾後，回聲變得很弱。解釋。', r'After thick curtains are hung in the hall, the echo becomes very weak. Explain.',
       r'厚窗簾柔軟，會吸收聲音，反射的聲音較少。 \quad 1', r'The soft curtains absorb sound, so less sound is reflected. \quad 1', '1')]),
]

# ======================================================================
#  S（短計算）：nature 13 題、echo 7 題
# ======================================================================
T = 'nature'
s1 = VA / 440
s2 = VA * 3.5
s3v = 500 * 0.692; s3 = (s3v - 331) / 0.6
s4v = 2000 * 0.74; s4l = VA / 2000
s5 = 3.0 * 0.40
s6v = 2.4 / 1.5; s6l = 2 * 0.20; s6f = s6v / s6l
s7v = 331 + 0.6 * 25; s7d = s7v * 2.40
s8f = VA / 0.68; s8l = 5100 / s8f
s9 = 102 / VA
s10 = 10.50 + 100 / VA
s11 = 0.50 / (1 / VA - 1 / 5000)
s12 = VA / 0.85
s13l = 3.6 / 4.5; s13v = 2.5 * s13l; s13t = 3.6 / s13v
Q += [
 S(1, T, 2, 3, r'求頻率為 440 Hz 的聲音在空氣中的波長。' + GIV, r'Find the wavelength in air of a sound of frequency 440 Hz. ' + GIVE,
   r'$\lambda=\dfrac{v}{f}=\dfrac{340}{440}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(s1), r'$\lambda=\dfrac{v}{f}=\dfrac{340}{440}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(s1)),
 S(1, T, 2, 3, r'一名學生看見閃電後 3.5 s 聽到雷聲。求閃電與學生的距離。' + GIV + r'（光傳播所需的時間可略去不計）',
   r'A student hears thunder 3.5 s after seeing a flash of lightning. Find the distance between the lightning and the student. ' + GIVE + r' (The time taken by light may be neglected.)',
   r'$d=vt=340\times3.5$ \quad 1M\\ $=%s$ m \quad 1A' % sf(s2), r'$d=vt=340\times3.5$ \quad 1M\\ $=%s$ m \quad 1A' % sf(s2)),
 S(2, T, 2, 3, r'空氣中的聲速 $v$（單位 m s$^{-1}$）與氣溫 $\theta$（單位 °C）的關係可寫成 $v=331+0.6\theta$。某日，一個頻率為 500 Hz 的音叉在空氣中發出的聲音波長為 0.692 m。求當時的氣溫。',
   r'The speed of sound in air $v$ (in m s$^{-1}$) is related to the air temperature $\theta$ (in °C) by $v=331+0.6\theta$. On a certain day, the sound from a 500 Hz tuning fork has a wavelength of 0.692 m in air. Find the air temperature at that time.',
   r'$v=f\lambda=500\times0.692=%s$ m s$^{-1}$ \quad 1M\\ $\theta=\dfrac{%s-331}{0.6}=%s$ °C \quad 1A' % (sf(s3v), sf(s3v), sf(s3, 2)),
   r'$v=f\lambda=500\times0.692=%s$ m s$^{-1}$ \quad 1M\\ $\theta=\dfrac{%s-331}{0.6}=%s$ °C \quad 1A' % (sf(s3v), sf(s3v), sf(s3, 2))),
 S(2, T, 3, 4, r'一個頻率為 2.0 kHz 的聲音在水中的波長是 0.74 m。求聲音在水中的速率，以及這聲音在空氣中的波長。' + GIV,
   r'A sound of frequency 2.0 kHz has a wavelength of 0.74 m in water. Find the speed of sound in water, and the wavelength of this sound in air. ' + GIVE,
   r'$v=f\lambda=2000\times0.74$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A\\ 空氣中 $\lambda=\dfrac{340}{2000}=%s$ m \quad 1A' % (sf(s4v), sf(s4l, 2)),
   r'$v=f\lambda=2000\times0.74$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A\\ In air $\lambda=\dfrac{340}{2000}=%s$ m \quad 1A' % (sf(s4v), sf(s4l, 2))),
 S(1, T, 2, 3, r'一名學生以 3.0 Hz 的頻率來回推拉一條長軟彈簧的一端，相鄰兩個密部的中心相距 0.40 m。求這列縱波的速率。',
   r'A student pushes and pulls one end of a long slinky spring at a frequency of 3.0 Hz. The centres of adjacent compressions are 0.40 m apart. Find the speed of the longitudinal wave.',
   r'$v=f\lambda=3.0\times0.40$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(s5, 2), r'$v=f\lambda=3.0\times0.40$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(s5, 2)),
 S(2, T, 3, 4, r'一列縱波沿一條長軟彈簧傳播。一個密部在 1.5 s 內前進了 2.4 m，而一個密部的中心與相鄰疏部的中心相距 0.20 m。求這列波的頻率。',
   r'A longitudinal wave travels along a long slinky spring. A compression moves 2.4 m in 1.5 s, and the centre of a compression is 0.20 m from the centre of the adjacent rarefaction. Find the frequency of the wave.',
   r'$v=\dfrac{2.4}{1.5}=%s$ m s$^{-1}$ \quad 1M\\ $\lambda=2\times0.20=0.40$ m \quad 1M\\ $f=\dfrac{%s}{0.40}=%s$ Hz \quad 1A' % (sf(s6v, 2), sf(s6v, 2), sf(s6f, 2)),
   r'$v=\dfrac{2.4}{1.5}=%s$ m s$^{-1}$ \quad 1M\\ $\lambda=2\times0.20=0.40$ m \quad 1M\\ $f=\dfrac{%s}{0.40}=%s$ Hz \quad 1A' % (sf(s6v, 2), sf(s6v, 2), sf(s6f, 2))),
 S(2, T, 3, 4, r'空氣中的聲速 $v$（單位 m s$^{-1}$）與氣溫 $\theta$（單位 °C）的關係可寫成 $v=331+0.6\theta$。某晚氣溫為 25 °C，一名觀眾看見煙花爆開後 2.40 s 才聽到爆炸聲。求煙花爆開的位置與觀眾的距離。（光傳播所需的時間可略去不計）',
   r'The speed of sound in air $v$ (in m s$^{-1}$) is related to the air temperature $\theta$ (in °C) by $v=331+0.6\theta$. One evening the temperature is 25 °C and a spectator hears a firework explode 2.40 s after seeing it burst. Find the distance between the firework and the spectator. (The time taken by light may be neglected.)',
   r'$v=331+0.6\times25=%s$ m s$^{-1}$ \quad 1M\\ $d=%s\times2.40$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(s7v), sf(s7v), sf(s7d)),
   r'$v=331+0.6\times25=%s$ m s$^{-1}$ \quad 1M\\ $d=%s\times2.40$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(s7v), sf(s7v), sf(s7d))),
 S(2, T, 2, 3, r'某聲音在空氣中的波長是 0.68 m。這聲音進入一條鋼棒後，波長是多少？（空氣中聲速 $=340$ m s$^{-1}$；鋼中聲速 $=5100$ m s$^{-1}$）',
   r'A sound has a wavelength of 0.68 m in air. What is its wavelength after it enters a steel rod? (Speed of sound in air $=340$ m s$^{-1}$; in steel $=5100$ m s$^{-1}$)',
   r'$f=\dfrac{340}{0.68}=%s$ Hz（不變） \quad 1M\\ $\lambda=\dfrac{5100}{%s}=%s$ m \quad 1A' % (sf(s8f), sf(s8f), sf(s8l)),
   r'$f=\dfrac{340}{0.68}=%s$ Hz (unchanged) \quad 1M\\ $\lambda=\dfrac{5100}{%s}=%s$ m \quad 1A' % (sf(s8f), sf(s8f), sf(s8l))),
 S(1, T, 2, 3, r'一個足球場長 102 m。在球場一端吹哨，哨子聲要多久才傳到另一端？' + GIV, r'A football pitch is 102 m long. How long does the sound of a whistle blown at one end take to reach the other end? ' + GIVE,
   r'$t=\dfrac{102}{340}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(s9, 2), r'$t=\dfrac{102}{340}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(s9, 2)),
 S(2, T, 2, 3, r'在 100 m 賽跑中，站在終點的計時員錯誤地在聽到起點的槍聲時才開始計時，量得某選手的時間為 10.50 s。求該選手實際所用的時間。' + GIV,
   r'In a 100 m race, a timekeeper at the finish line wrongly starts the stopwatch on hearing the starting gun at the start line, and records 10.50 s for a runner. Find the runner’s actual time. ' + GIVE,
   r'槍聲傳到終點需時 $\dfrac{100}{340}=%s$ s \quad 1M\\ 實際時間 $=10.50+%s=%s$ s \quad 1A' % (sf(100 / VA), sf(100 / VA), sf(s10, 4)),
   r'The sound takes $\dfrac{100}{340}=%s$ s to reach the finish \quad 1M\\ Actual time $=10.50+%s=%s$ s \quad 1A' % (sf(100 / VA), sf(100 / VA), sf(s10, 4))),
 S(3, T, 3, 4, r'工人在一條長鋼管的一端敲擊一下，另一端的人先後聽到經鋼管和經空氣傳來的兩下聲音，相隔 0.50 s。求鋼管的長度。（鋼中聲速 $=5000$ m s$^{-1}$；空氣中聲速 $=340$ m s$^{-1}$）',
   r'A worker strikes one end of a long steel pipe. A person at the other end hears two sounds, through the pipe and through the air, 0.50 s apart. Find the length of the pipe. (Speed of sound in steel $=5000$ m s$^{-1}$; in air $=340$ m s$^{-1}$)',
   r'$\dfrac{L}{340}-\dfrac{L}{5000}=0.50$ \quad 1M\\ $L\left(\dfrac{1}{340}-\dfrac{1}{5000}\right)=0.50$ \quad 1M\\ $L=%s$ m \quad 1A' % sf(s11),
   r'$\dfrac{L}{340}-\dfrac{L}{5000}=0.50$ \quad 1M\\ $L\left(\dfrac{1}{340}-\dfrac{1}{5000}\right)=0.50$ \quad 1M\\ $L=%s$ m \quad 1A' % sf(s11)),
 S(1, T, 2, 3, r'一個揚聲器在空氣中發出聲音，相鄰兩個密部的中心相距 0.85 m。求這聲音的頻率。' + GIV,
   r'A loudspeaker emits sound in air. The centres of adjacent compressions are 0.85 m apart. Find the frequency of the sound. ' + GIVE,
   r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.85}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sf(s12), r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.85}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sf(s12)),
 S(3, T, 3, 4, r'一個振動器以 2.5 Hz 的頻率推拉一條長軟彈簧的一端。某一刻，長 3.6 m 的一段彈簧上剛好有 4.5 個波長。一個密部要多少時間才走過這段彈簧？',
   r'A vibrator pushes and pulls one end of a long slinky spring at 2.5 Hz. At a certain instant, a 3.6 m section of the spring contains exactly 4.5 wavelengths. How long does a compression take to travel along this section?',
   r'$\lambda=\dfrac{3.6}{4.5}=%s$ m \quad 1M\\ $v=2.5\times%s=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{3.6}{%s}=%s$ s \quad 1A' % (sf(s13l, 2), sf(s13l, 2), sf(s13v, 2), sf(s13v, 2), sf(s13t, 2)),
   r'$\lambda=\dfrac{3.6}{4.5}=%s$ m \quad 1M\\ $v=2.5\times%s=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{3.6}{%s}=%s$ s \quad 1A' % (sf(s13l, 2), sf(s13l, 2), sf(s13v, 2), sf(s13v, 2), sf(s13t, 2))),
]
T = 'echo'
e1 = 2 * 68 / VA
e2 = VW * 1.6 / 2
e3 = 2.00 / 5.85e-3
e4t = 2 * 4.25 / VA; e4 = 346 * e4t / 2
e5 = 2 * 120 / 0.72
e6 = (2 * 300 - 2 * 200) / VA
e7d = (VA + 10) * 1.2 / 2; e7 = e7d - 10 * 1.2
Q += [
 S(1, T, 2, 3, r'一名學生站在一幅牆前 68 m 處拍手。求他拍手後多久聽到回聲。' + GIV, r'A student claps 68 m in front of a wall. Find how long after the clap he hears the echo. ' + GIVE,
   r'$t=\dfrac{2\times68}{340}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(e1, 2), r'$t=\dfrac{2\times68}{340}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(e1, 2)),
 S(1, T, 2, 3, r'一艘船向海床垂直發出聲納脈衝，1.6 s 後收到回聲。求海水的深度。（海水中聲速 $=1500$ m s$^{-1}$）',
   r'A ship sends a sonar pulse vertically down to the seabed and receives the echo 1.6 s later. Find the depth of the sea. (Speed of sound in sea water $=1500$ m s$^{-1}$)',
   r'$d=\dfrac{1500\times1.6}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(e2), r'$d=\dfrac{1500\times1.6}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(e2)),
 S(2, T, 2, 3, r'兩個咪高峰相距 2.00 m，並與聲源在同一直線上。聲音由第一個咪高峰傳到第二個咪高峰需時 5.85 ms。求空氣中的聲速。',
   r'Two microphones 2.00 m apart are in line with a sound source. The sound takes 5.85 ms to travel from the first microphone to the second. Find the speed of sound in air.',
   r'$v=\dfrac{2.00}{5.85\times10^{-3}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(e3), r'$v=\dfrac{2.00}{5.85\times10^{-3}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(e3)),
 S(3, T, 3, 4, r'一部超聲波測距儀取空氣中聲速為 340 m s$^{-1}$ 計算距離，它量得與一幅牆的距離為 4.25 m。當時實際的聲速是 346 m s$^{-1}$。求測距儀與牆的實際距離。',
   r'An ultrasonic range-finder calculates distances using a speed of sound of 340 m s$^{-1}$. It shows a distance of 4.25 m to a wall. The actual speed of sound at that time is 346 m s$^{-1}$. Find the actual distance to the wall.',
   r'回聲時間 $t=\dfrac{2\times4.25}{340}=%s$ s \quad 1M\\ 實際距離 $=\dfrac{346\times%s}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(e4t, 2), sf(e4t, 2), sf(e4)),
   r'Echo time $t=\dfrac{2\times4.25}{340}=%s$ s \quad 1M\\ Actual distance $=\dfrac{346\times%s}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(e4t, 2), sf(e4t, 2), sf(e4))),
 S(1, T, 2, 3, r'一名學生站在大廈前 120 m 處拍手，用電子計時器量得由拍手至聽到回聲相隔 0.72 s。求空氣中的聲速。',
   r'A student claps 120 m in front of a building. An electronic timer shows that the echo arrives 0.72 s after the clap. Find the speed of sound in air.',
   r'$v=\dfrac{2\times120}{0.72}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(e5), r'$v=\dfrac{2\times120}{0.72}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(e5)),
 S(2, T, 3, 4, r'兩幅平行的垂直峭壁相距 500 m。一名遠足人士站在兩者之間，與較近的峭壁相距 200 m，他拍手一下。求他聽到兩個回聲相隔的時間。' + GIV,
   r'Two parallel vertical cliffs are 500 m apart. A hiker standing between them, 200 m from the nearer cliff, claps once. Find the time between the two echoes he hears. ' + GIVE,
   r'$t_1=\dfrac{2\times200}{340}=%s$ s \quad 1M\\ $t_2=\dfrac{2\times300}{340}=%s$ s \quad 1M\\ 相隔 $%s$ s \quad 1A' % (sf(400 / VA, 4), sf(600 / VA, 4), sf(e6, 2)),
   r'$t_1=\dfrac{2\times200}{340}=%s$ s \quad 1M\\ $t_2=\dfrac{2\times300}{340}=%s$ s \quad 1M\\ Interval $=%s$ s \quad 1A' % (sf(400 / VA, 4), sf(600 / VA, 4), sf(e6, 2))),
 S(3, T, 3, 4, r'一輛汽車以 10 m s$^{-1}$ 的速率駛向一幅大牆，司機短暫鳴響號角，1.2 s 後聽到回聲。司機聽到回聲時，汽車與牆相距多遠？' + GIV,
   r'A car moves at 10 m s$^{-1}$ towards a large wall. The driver sounds the horn briefly and hears the echo 1.2 s later. How far is the car from the wall when the driver hears the echo? ' + GIVE,
   r'鳴號時距離 $d$：$2d-10\times1.2=340\times1.2$ \quad 1M\\ $d=%s$ m \quad 1M\\ 聽到回聲時 $=%s-12=%s$ m \quad 1A' % (sf(e7d), sf(e7d), sf(e7)),
   r'Distance $d$ when the horn sounds: $2d-10\times1.2=340\times1.2$ \quad 1M\\ $d=%s$ m \quad 1M\\ When the echo is heard: $%s-12=%s$ m \quad 1A' % (sf(e7d), sf(e7d), sf(e7))),
]


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('nature', 'MC'): 33, ('nature', 'SQ'): 20, ('nature', 'S'): 13,
                           ('echo', 'MC'): 17, ('echo', 'SQ'): 10, ('echo', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        for L in ('zh', 'en'):
            assert '上題' not in q[L] and 'previous question' not in q[L].lower()
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            o = q.get('opts_zh') or q['opts']
            assert o[idx] == q['_chk'], (i, o[idx], q['_chk'])
            if 'opts_en' in q:
                assert q['opts_en'][idx] == q['_chk_en'], (i, q['opts_en'][idx])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    # 數值重算
    assert sf(L_q6) == '729' and sf(d_q12) == '1320' and sf(s11) == '182' and sf(e4) == '4.33'
    assert sf(v4) == '333' and sf(v4w) == '342' and sf(d9) == '400' and sf(d8) == '306'
    assert sf(ta13 - ts13, 2) == '4.2' and sf(v30, 2) == '6400' and sf(v17) == '339' and sf(e7) == '198'
    assert sf(t24, 2) == '3.0' and sf(2.5 * l19, 2) == '2.0' and sf(h9) == '1.75' and sf(d6) == '292'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig_zh') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig_zh') or any(p.get('fig_zh') for p in q['parts'])))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
