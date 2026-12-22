# A2 新題（批次 A2-b6）：對流、輻射、熱傳遞的應用（生活情境綜合題為主）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'convn': {'zh': '對流', 'en': 'Convection'},
          'rad': {'zh': '輻射', 'en': 'Radiation'},
          'app': {'zh': '熱傳遞的應用', 'en': 'Applications of heat transfer'}}
T = 'convn'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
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


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'


def ray(x1, y1, x2, y2, opt='thick'):
    """箭咀在線中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def lead(x1, y1, x2, y2, txt, pos):
    """引線標籤：由 (x1,y1) 指向物件 (x2,y2)。"""
    return r'\draw[gray!70!black,thin] (%.3f,%.3f) -- (%.3f,%.3f); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x1, y1, x2, y2, pos, x1, y1, txt)


def table(rows, hw=2.6, cw=1.4, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    cws = list(cw) if isinstance(cw, (list, tuple)) else [cw] * (ncol - 1)
    xs = [hw]
    for w in cws:
        xs.append(xs[-1] + w)
    W = xs[-1]
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol - 1):
        x = xs[c]
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % ((xs[c] + xs[c + 1]) / 2, y, v)
    return b + END


def tfig(rows_zh, rows_en, **k):
    return {'fig_zh': table(rows_zh, **k), 'fig_en': table(rows_en, **k)}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


W = {'zh': {'land': '陸地', 'sea': '海', 'seab': '海風', 'night': '晚上', 'day': '晴朗的下午',
            'ac': '冷氣機', 'heater': '暖爐', 'ceil': '天花板', 'floor': '地面', 'water': '水',
            'paper': '紙螺旋', 'thread': '線', 'bulb': '鎢絲燈泡', 'cold': '冷水', 'purple': '紫色熱水',
            'warm': '暖房間（25 °C）', 'corr': '走廊（12 °C）', 'door': '門口', 'ice': '冰（以金屬網包着）',
            'burner': '本生燈', 'tv': '發熱的電子元件', 'ventA': '通風孔 A', 'ventB': '通風孔 B', 'table': '桌面',
            'heaterw': '加熱器', 'time': '時間 $t$ / min', 'temp': '溫度 $\\theta$ / °C',
            'blk': '玻璃泡塗黑', 'pump': '接真空泵', 'jar': '玻璃鐘罩', 'shade': '光亮的燈罩', 'chick': '小雞',
            'lamp': '發熱燈', 'glass': '玻璃', 'air': '空氣層', 'in': '室內', 'out': '室外',
            'refl': '光亮的反射板', 'pot': '啞黑色的鍋', 'ins': '隔熱物料', 'lid': '玻璃蓋', 'sun': '陽光',
            'fan': '風扇', 'fins': '鋁製散熱片', 'cpu': 'CPU', 'board': '電路板',
            'case': '塑膠外殼', 'ipot': '鋁製內鍋', 'plate': '加熱板', 'gap': '空氣層', 'clid': '蓋'},
     'en': {'land': 'land', 'sea': 'sea', 'seab': 'sea breeze', 'night': 'at night', 'day': 'sunny afternoon',
            'ac': 'air conditioner', 'heater': 'heater', 'ceil': 'ceiling', 'floor': 'floor', 'water': 'water',
            'paper': 'paper spiral', 'thread': 'thread', 'bulb': 'filament lamp', 'cold': 'cold water',
            'purple': 'hot purple water', 'warm': 'warm room (25 °C)', 'corr': 'corridor (12 °C)', 'door': 'doorway',
            'ice': 'ice (wrapped in metal gauze)', 'burner': 'Bunsen burner', 'tv': 'hot electronic parts',
            'ventA': 'vents A', 'ventB': 'vents B', 'table': 'table', 'heaterw': 'heater',
            'time': 'time $t$ / min', 'temp': 'temperature $\\theta$ / °C', 'blk': 'bulb painted black',
            'pump': 'to vacuum pump', 'jar': 'bell jar', 'shade': 'shiny lampshade', 'chick': 'chicks',
            'lamp': 'heat lamp', 'glass': 'glass', 'air': 'air gap', 'in': 'indoors', 'out': 'outdoors',
            'refl': 'shiny reflector', 'pot': 'matt black pot', 'ins': 'insulating material', 'lid': 'glass lid',
            'sun': 'sunlight', 'fan': 'fan', 'fins': 'aluminium fins', 'cpu': 'CPU', 'board': 'circuit board',
            'case': 'plastic casing', 'ipot': 'aluminium inner pot', 'plate': 'heating plate', 'gap': 'air gap',
            'clid': 'lid'}}


def coast(L, night=False, arrow=False, P=False):
    t = W[L]
    b = PIC
    b += r'\fill[gray!12] (4.1125,0.75) -- (8,0.75) -- (8,0.2) -- (4.8,0.2) -- cycle;'
    b += r'\draw (4.1125,0.75) -- (8,0.75);'
    b += r'\fill[gray!45] (0,0) -- (0,1.0) -- (3.8,1.0) -- (4.8,0.2) -- (8,0.2) -- (8,0) -- cycle;'
    b += r'\draw[thick] (0,1.0) -- (3.8,1.0) -- (4.8,0.2) -- (8,0.2);'
    b += r'\node at (1.8,0.5) {%s}; \node at (6.4,0.47) {%s};' % (t['land'], t['sea'])
    if night:
        b += r'\fill (1.2,3.3) circle (0.32); \fill[white] (1.34,3.4) circle (0.29);'
    else:
        b += r'\draw[fill=white,thick] (1.2,3.3) circle (0.3);'
        for i in range(8):
            a = math.radians(i * 45)
            b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (1.2 + 0.42 * math.cos(a), 3.3 + 0.42 * math.sin(a), 1.2 + 0.6 * math.cos(a), 3.3 + 0.6 * math.sin(a))
    b += r'\node[right] at (5.6,3.4) {%s};' % (t['night'] if night else t['day'])
    if arrow:
        b += ray(6.9, 1.35, 2.6, 1.55)
        b += r'\node[above] at (4.75,1.5) {%s};' % t['seab']
    if P:
        b += r'\fill (4.4,3.0) circle (1.8pt); \node[right,inner sep=3pt] at (4.4,3.0) {P};'
    return b + END


def room(L, ac=False, pts=None, XY=False):
    t = W[L]
    b = PIC + r'\draw[thick] (0,0) rectangle (7,3.6); \draw[line width=1.6pt] (0,0) -- (7,0);'
    if ac:
        b += r'\draw[thick,fill=gray!25] (6.15,2.85) rectangle (7,3.3); \node[left] at (6.1,3.08) {%s};' % t['ac']
        b += r'\draw[%s] (6.55,2.8) -- (6.4,2.35);' % AR
    if XY:
        b += r'\draw[dashed,thick] (6.25,2.85) rectangle (7,3.3); \node[left] at (6.2,3.08) {X};'
        b += r'\draw[dashed,thick] (6.25,0.25) rectangle (7,0.7); \node[left] at (6.2,0.48) {Y};'
    b += r'\node[below] at (3.5,0) {%s}; \node[above] at (3.5,3.6) {%s};' % (t['floor'], t['ceil'])
    for lab, (x, y) in (pts or {}).items():
        b += r'\fill (%.2f,%.2f) circle (1.8pt); \node[right,inner sep=3pt] at (%.2f,%.2f) {%s};' % (x, y, x, y, lab)
    return b + END


def tanks3(L):
    b = PIC
    hs = [0.35, 1.25, 2.05]
    for i, (lab, h) in enumerate(zip('XYZ', hs)):
        x = i * 2.9
        b += r'\fill[gray!12] (%.2f,0) rectangle (%.2f,2.35);' % (x, x + 2.2)
        b += r'\draw[thick] (%.2f,2.7) -- (%.2f,0) -- (%.2f,0) -- (%.2f,2.7);' % (x, x, x + 2.2, x + 2.2)
        b += r'\draw (%.2f,2.35) -- (%.2f,2.35);' % (x, x + 2.2)
        b += r'\draw[fill=black!75,rounded corners=1pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x + 0.55, h, x + 1.45, h + 0.2)
        b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,3.1);' % (x + 1.45, h + 0.1, x + 1.65, )
        b += r'\node[below] at (%.2f,-0.05) {%s};' % (x + 1.1, lab)
    b += lead(7.6, 3.0, 7.05, hs[2] + 0.1, W[L]['heaterw'], 'right')
    return b + END


def spiral(L):
    t = W[L]
    b = PIC + r'\draw[line width=1.2pt] (-1.4,4.4) -- (1.4,4.4); \draw (0,4.4) -- (0,3.7);'
    pts = []
    n = 120
    for i in range(n + 1):
        th = i / n * 3 * 2 * math.pi
        r = 0.12 + 0.22 * th / (2 * math.pi)
        pts.append('(%.3f,%.3f)' % (r * math.sin(th), 3.7 - 0.3 * th / (2 * math.pi) - 0.22 * r * math.cos(th)))
    b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join(pts)
    b += bulb(0, 0.9, 1.0)
    b += r'\draw[thick] (-0.25,-0.07) rectangle (0.25,0.0); \draw[thick,fill=gray!30] (-0.8,-0.3) rectangle (0.8,-0.07);'
    b += lead(1.5, 3.4, 0.75, 3.05, t['paper'], 'right')
    b += lead(1.3, 0.9, 0.45, 0.95, t['bulb'], 'right')
    b += lead(-1.0, 4.0, 0, 4.0, t['thread'], 'left')
    return b + END


def bottle(L):
    t = W[L]
    b = PIC + r'\fill[gray!10] (0,0) rectangle (5.4,2.8); \draw (0,2.8) -- (5.4,2.8);'
    b += r'\draw[thick] (0,3.1) -- (0,0) -- (5.4,0) -- (5.4,3.1);'
    b += r'\fill[gray!60] (2.25,0) rectangle (3.15,0.85) (2.5,0.85) rectangle (2.9,1.15);'
    b += r'\draw[thick] (2.5,1.15) -- (2.5,0.85) -- (2.25,0.85) -- (2.25,0) -- (3.15,0) -- (3.15,0.85) -- (2.9,0.85) -- (2.9,1.15);'
    b += lead(3.9, 1.5, 3.1, 0.6, t['purple'], 'above')
    b += r'\node at (1.0,2.2) {%s};' % t['cold']
    return b + END


def candle(x, y):
    return (r'\draw[thick,fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x - 0.11, y, x + 0.11, y + 0.42) +
            r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y + 0.42, x, y + 0.5) +
            r'\draw[fill=gray!40] (%.2f,%.2f) ellipse (0.09 and 0.17);' % (x, y + 0.65))


def doorway(L):
    t = W[L]
    b = PIC + r'\draw[thick] (0,0) -- (9,0) (0,3.2) -- (9,3.2) (0,0) -- (0,3.2) (9,0) -- (9,3.2);'
    b += r'\fill[gray!35] (4.2,2.45) rectangle (4.8,3.2); \draw[thick] (4.2,3.2) -- (4.2,2.45) -- (4.8,2.45) -- (4.8,3.2);'
    b += r'\draw[dashed] (4.2,0) -- (4.2,2.45) (4.8,0) -- (4.8,2.45);'
    b += r'\draw[thick] (4.5,0) -- (4.5,1.5); \draw[thick,fill=gray!30] (4.28,1.5) rectangle (4.72,1.58);'
    b += r'\draw[thick,fill=gray!30] (4.28,0) rectangle (4.72,0.08);'
    b += candle(4.5, 1.58) + candle(4.5, 0.08)
    b += r'\node[right] at (4.85,1.95) {X}; \node[right] at (4.85,0.45) {Y};'
    b += r'\draw[thick,fill=gray!25] (0.4,0) rectangle (1.3,0.8); \node[above] at (0.85,0.8) {%s};' % t['heater']
    b += r'\node at (2.3,1.8) {%s}; \node at (6.9,1.8) {%s};' % (t['warm'], t['corr'])
    b += r'\node[below] at (4.5,0) {%s};' % t['door']
    return b + END


def testtube(L):
    t = W[L]
    ang = 35
    b = PIC + r'\begin{scope}[rotate=-%d]' % ang
    b += r'\fill[gray!12] (-0.3,0) -- (-0.3,3.6) -- (0.3,3.6) -- (0.3,0) arc[start angle=0,end angle=-180,radius=0.3];'
    b += r'\draw[thick] (-0.3,4.3) -- (-0.3,0) arc[start angle=180,end angle=360,radius=0.3] -- (0.3,4.3);'
    b += r'\draw (-0.3,3.6) -- (0.3,3.6);'
    b += r'\draw[fill=white] (-0.2,-0.15) rectangle (0.2,0.35);'
    for i in range(5):
        b += r'\draw[gray] (%.2f,-0.15) -- (%.2f,0.35);' % (-0.2 + i * 0.1, -0.2 + i * 0.1)
        b += r'\draw[gray] (-0.2,%.2f) -- (0.2,%.2f);' % (-0.15 + i * 0.125, -0.15 + i * 0.125)
    b += r'\end{scope}'
    s, c = math.sin(math.radians(ang)), math.cos(math.radians(ang))
    d = 3.0
    fx, fy = d * s + 0.3 * c + 0.05, d * c - 0.3 * s - 0.05
    b += r'\draw[fill=gray!35] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f);' % (
        fx - 0.18, fy - 0.75, fx - 0.25, fy - 0.3, fx - 0.05, fy - 0.15, fx, fy, fx + 0.05, fy - 0.15, fx + 0.25, fy - 0.3, fx + 0.18, fy - 0.75)
    b += r'\draw[thick,fill=white] (%.3f,0) rectangle (%.3f,%.3f);' % (fx - 0.18, fx + 0.18, fy - 0.75)
    b += r'\draw[thick,fill=gray!30] (%.3f,-0.15) rectangle (%.3f,0);' % (fx - 0.6, fx + 0.6)
    b += lead(fx + 0.8, 0.6, fx + 0.18, 0.6, t['burner'], 'right')
    b += lead(-0.6, -0.4, -0.05, 0.05, t['ice'], 'left')
    wx, wy = 2.0 * s - 0.3 * c, 2.0 * c + 0.3 * s
    b += lead(wx - 0.6, wy + 0.1, wx + 0.05, wy, t['water'], 'left')
    return b + END


def tvbox(L):
    t = W[L]
    b = PIC + r'\draw[line width=1.2pt] (-0.5,0) -- (6,0);'
    b += r'\draw[thick,fill=black] (0.3,0) rectangle (0.6,0.3) (4.9,0) rectangle (5.2,0.3);'
    b += r'\draw[thick] (0,0.3) -- (0,1.9) (5.5,0.3) -- (5.5,1.9);'
    xs = [1.6 + i * 0.4 for i in range(6)]
    top = r'\draw[thick] (0,1.9)'
    bot = r'\draw[thick] (0,0.3)'
    for x in xs:
        top += r' -- (%.2f,1.9) (%.2f,1.9)' % (x - 0.1, x + 0.1)
        bot += r' -- (%.2f,0.3) (%.2f,0.3)' % (x - 0.1, x + 0.1)
    b += top + r' -- (5.5,1.9);' + bot + r' -- (5.5,0.3);'
    b += r'\draw[thick,fill=gray!40] (1.8,0.75) rectangle (3.6,1.25); \node[above] at (2.7,1.25) {\footnotesize %s};' % t['tv']
    b += lead(4.5, 2.4, 3.7, 1.95, t['ventA'], 'right')
    b += lead(4.5, -0.5, 3.7, 0.25, t['ventB'], 'right')
    b += r'\node[below left] at (-0.5,0) {%s};' % t['table']
    return b + END


def lampside(L, mode):
    """mode='xy'：兩旁溫度計 X（玻璃泡塗黑）、Y；mode='pq'：P 在上、Q 在旁；mode='hand'：只有兩點 P、Q。"""
    t = W[L]
    b = PIC + bulb(0, 0.9, 1.0)
    b += r'\draw[thick] (-0.25,-0.07) rectangle (0.25,0.0); \draw[thick,fill=gray!30] (-0.8,-0.3) rectangle (0.8,-0.07);'
    if mode == 'xy':
        b += thermometer(-1.8, 0.9, 2.2) + r'\fill (-1.8,0.9) circle (0.2);'
        b += thermometer(1.8, 0.9, 2.2)
        b += r'\node[above] at (-1.8,3.1) {X}; \node[above] at (1.8,3.1) {Y};'
        b += lead(-2.9, 0.3, -1.95, 0.8, t['blk'], 'below')
    elif mode == 'pq':
        b += thermometer(0, 2.5, 1.9) + r'\node[above] at (0,4.4) {P};'
        b += thermometer(1.6, 0.9, 2.2) + r'\node[above] at (1.6,3.1) {Q};'
    else:
        b += r'\fill (1.5,0.9) circle (1.8pt) node[right,inner sep=3pt] {P};'
        b += r'\fill (0,2.5) circle (1.8pt) node[right,inner sep=3pt] {Q};'
        b += r'\draw[gray,dashed] (0,0.9) -- (1.5,0.9) (0,1.35) -- (0,2.5);'
    return b + END


def belljar(L):
    t = W[L]
    b = PIC + r'\draw[thick,fill=gray!30] (-2,-0.15) rectangle (2,0);'
    b += r'\draw[thick] (-1.5,0) -- (-1.5,2.3) arc[start angle=180,end angle=0,radius=1.5] -- (1.5,0);'
    b += r'\draw[thick,fill=gray!30] (-0.15,3.8) rectangle (0.15,4.05);'
    b += r'\draw[thick] (2,-0.04) -- (3.1,-0.04) (2,-0.11) -- (3.1,-0.11); \node[right] at (3.1,-0.07) {%s};' % t['pump']
    b += bulb(-0.6, 1.25, 0.9)
    b += r'\draw[thick] (-0.75,0) rectangle (-0.45,%.3f);' % (1.25 - 0.873)
    b += thermometer(0.75, 0.5, 2.0)
    b += lead(-2.4, 2.9, -1.2, 2.6, t['jar'], 'left')
    return b + END


def heatlamp(L):
    t = W[L]
    k = 0.7
    b = PIC + r'\draw[thick] (0,3.8) -- (0,3.0);'
    b += r'\draw[thick,fill=gray!20] (-0.3,3.0) -- (0.3,3.0) -- (1.2,2.0) -- (-1.2,2.0) -- cycle;'
    b += r'\fill[white] (-0.27,2.97) -- (0.27,2.97) -- (1.1,2.05) -- (-1.1,2.05) -- cycle;'
    b += r'\begin{scope}[shift={(0,2.3)},rotate=180]' + bulb(0, 0, k) + r'\end{scope}'
    for x1, x2 in ((-0.55, -1.5), (0, 0), (0.55, 1.5)):
        b += ray(x1, 1.85, x2, 0.75)
    b += r'\draw[line width=1.2pt] (-2.6,0) -- (2.6,0);'
    for x in (-1.6, -0.5, 0.6, 1.7):
        b += r'\draw[fill=gray!15] (%.2f,0.22) ellipse (0.25 and 0.18); \draw[fill=gray!15] (%.2f,0.46) circle (0.11);' % (x, x + 0.18)
    b += lead(-2.4, 1.0, -1.85, 0.3, t['chick'], 'above')
    b += lead(2.0, 2.9, 0.85, 2.4, t['shade'], 'right')
    return b + END


def graph(L, curves, xmax, xstep, ymin, ymax, ystep, u=0.4, xlabel_every=2, ylabel_every=2):
    """方格圖：每格 u cm（正方形），x 每格 xstep、y 每格 ystep。curves: [(標籤, [(t,θ)...])]"""
    t = W[L]
    nx, ny = int(round(xmax / xstep)), int(round((ymax - ymin) / ystep))
    X = lambda v: v / xstep * u
    Y = lambda v: (v - ymin) / ystep * u
    b = PIC + r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.2f] (%.2f,%.2f);' % (u, nx * u, ny * u)
    b += r'\draw[%s] (0,0) -- (%.2f,0); \draw[%s] (0,0) -- (0,%.2f);' % (AR, nx * u + 0.4, AR, ny * u + 0.4)
    for i in range(0, nx + 1, xlabel_every):
        b += r'\node[below,font=\footnotesize] at (%.2f,0) {%s};' % (i * u, g(i * xstep))
    for j in range(0, ny + 1, ylabel_every):
        b += r'\node[left,font=\footnotesize] at (0,%.2f) {%s};' % (j * u, g(ymin + j * ystep))
    b += r'\node[below] at (%.2f,-0.45) {%s};' % (nx * u / 2, t['time'])
    b += r'\node[above right] at (0,%.2f) {%s};' % (ny * u + 0.4, t['temp'])
    for lab, pts in curves:
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (X(a), Y(c)) for a, c in pts)
        a, c = pts[-1]
        b += r'\node[right] at (%.3f,%.3f) {%s};' % (X(a), Y(c), lab)
    return b + END


def window(L):
    t = W[L]
    b = PIC + r'\fill[gray!30] (0.6,0) rectangle (2.4,0.25) (0.6,3.25) rectangle (2.4,3.5);'
    b += r'\draw[thick] (0.6,0) rectangle (2.4,0.25) (0.6,3.25) rectangle (2.4,3.5);'
    b += r'\draw[thick,fill=gray!10] (0.75,0.25) rectangle (0.9,3.25) (2.1,0.25) rectangle (2.25,3.25);'
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.9,1.2) -- (2.1,1.2);'
    b += r'\node[above] at (1.5,1.2) {\footnotesize 12 mm};'
    b += lead(1.5, 4.0, 1.5, 2.6, t['air'], 'above')
    b += lead(3.0, 2.8, 2.25, 2.8, t['glass'], 'right')
    b += r'\node at (-0.4,1.5) {%s}; \node at (3.4,1.2) {%s};' % (t['out'], t['in'])
    return b + END


def cooker(L):
    t = W[L]
    b = PIC + r'\draw[thick,fill=gray!30] (0,0) rectangle (3.4,1.5); \draw[thick,fill=white] (0.3,0.3) rectangle (3.1,1.5);'
    b += r'\draw[thick,fill=gray!10] (-0.05,1.5) rectangle (3.45,1.58);'
    b += r'\fill[black] (1.1,0.3) rectangle (2.3,1.0); \draw[line width=1.5pt] (0.95,0.9) -- (1.1,0.9) (2.3,0.9) -- (2.45,0.9);'
    b += r'\draw[line width=1.6pt] (-0.05,1.58) -- (-1.1,2.9) (3.45,1.58) -- (4.5,2.9);'
    b += ray(1.4, 3.5, 1.4, 1.65) + ray(2.0, 3.5, 2.0, 1.65)
    b += ray(4.05, 3.7, 4.05, 2.34) + ray(4.05, 2.34, 2.7, 1.65)
    b += r'\node[above] at (1.7,3.5) {%s};' % t['sun']
    b += lead(-1.0, 3.3, -0.75, 2.45, t['refl'], 'above')
    b += lead(-0.7, 0.75, 1.15, 0.65, t['pot'], 'left')
    b += lead(4.1, 0.2, 3.25, 0.4, t['ins'], 'right')
    b += lead(4.5, 1.4, 3.45, 1.54, t['lid'], 'right')
    return b + END


def heatsink(L):
    t = W[L]
    b = PIC + r'\draw[thick,fill=gray!30] (0,-0.2) rectangle (5,0);'
    b += r'\draw[thick,fill=gray!60] (1.6,0) rectangle (3.4,0.3); \node[white] at (2.5,0.15) {\footnotesize %s};' % t['cpu']
    b += r'\draw[thick,fill=gray!15] (1.2,0.3) rectangle (3.8,0.55);'
    for i in range(11):
        x = 1.25 + i * 0.25
        b += r'\draw[fill=gray!15] (%.3f,0.55) rectangle (%.3f,1.9);' % (x, x + 0.08)
    b += r'\draw[thick,fill=white] (1.2,2.0) rectangle (3.8,2.4); \node at (2.5,2.2) {\footnotesize %s};' % t['fan']
    b += lead(4.4, 1.3, 3.75, 1.3, t['fins'], 'right')
    b += lead(5.4, -0.1, 4.9, -0.1, t['board'], 'right')
    return b + END


def ricecooker(L):
    t = W[L]
    b = PIC + r'\draw[thick,fill=gray!25,rounded corners=6pt] (0,0) rectangle (4.2,2.6);'
    b += r'\fill[white,rounded corners=3pt] (0.25,0.25) rectangle (3.95,2.6);'
    b += r'\draw[thick,fill=black!75] (0.75,0.3) rectangle (3.45,0.48);'
    b += r'\fill[gray!12] (0.6,0.52) rectangle (3.6,2.1);'
    b += r'\draw[thick] (0.6,2.55) -- (0.6,0.5) -- (3.6,0.5) -- (3.6,2.55);'
    b += r'\draw[thick,fill=gray!40] (-0.1,2.6) .. controls (0.3,3.25) and (3.9,3.25) .. (4.3,2.6) -- cycle;'
    b += lead(-0.6, 3.1, 0.3, 2.85, t['clid'], 'left')
    b += lead(5.0, 1.7, 3.6, 1.7, t['ipot'], 'right')
    b += lead(5.0, 0.95, 3.8, 1.2, t['gap'], 'right')
    b += lead(5.0, 0.3, 3.4, 0.39, t['plate'], 'right')
    b += lead(-0.6, 0.9, 0.12, 1.0, t['case'], 'left')
    b += r'\node at (2.1,1.4) {%s};' % t['water']
    return b + END


# ---------------- helpers ----------------
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        CHECK.append((d['opts_zh'], correct[0] if isinstance(correct, tuple) else correct, letter))
        CHECK.append((d['opts_en'], correct[1] if isinstance(correct, tuple) else correct, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []
C = r'\quad '

# =====================================================================
# 對流 convn
# =====================================================================
T = 'convn'

Q.append(mc(1,
    r'晴天時，滑翔機常在一片受陽光照射的深色農田上空盤旋，不用引擎也可以升高。下列哪一項最能解釋這現象？',
    r'On a sunny day, a glider often circles above a dark field heated by the Sun and gains height without an engine. Which of the following best explains this?',
    ('農田上方的空氣受熱膨脹，密度變小而上升，形成上升氣流', 'The air above the field is heated and expands; its density decreases and it rises, forming a rising air current'),
    [('熱會向上升，把滑翔機推高', 'Heat rises and pushes the glider up'),
     ('太陽的輻射直接把滑翔機向上推', 'Radiation from the Sun pushes the glider up directly'),
     ('農田上方的空氣受熱後收縮，密度變大', 'The air above the field contracts when heated and its density increases')], 'A',
    r'深色農田吸收陽光後把上方的空氣加熱，空氣膨脹、密度變小，被四周較冷、密度較大的空氣推向上（對流）。B：「熱上升」是錯誤說法，上升的是熱空氣；C：輻射不會把滑翔機推高；D：空氣受熱是膨脹而不是收縮。',
    r'The dark field absorbs sunlight and heats the air above it. The air expands, its density decreases and it is pushed up by the cooler, denser air around it (convection). B: "heat rises" is wrong; it is the hot air that rises. C: radiation does not push the glider up. D: air expands, not contracts, when heated.'))

Q.append(mc(1,
    r'壁爐內的柴燃燒時，煙和熱氣體沿煙囪向上排出，同時房間內的空氣從壁爐底部流入火中。這主要是由於',
    r'When wood burns in a fireplace, smoke and hot gases go up the chimney, while air in the room flows into the fire at the bottom of the fireplace. This is mainly because',
    ('熱氣體的密度較小而上升，較冷的空氣流入補充它們的位置', 'the hot gases are less dense and rise, and cooler air flows in to take their place'),
    [('煙囪內的熱氣體密度比室外空氣大', 'the hot gases in the chimney are denser than the air outside'),
     ('煙囪的磚把熱向上傳導至屋頂', 'the bricks of the chimney conduct heat up to the roof'),
     ('火焰以輻射把煙向上推', 'the flames push the smoke up by radiation')], 'B',
    r'熱氣體膨脹、密度較小，在煙囪內上升；房間內較冷、密度較大的空氣從底部流入補充，形成對流。A：熱氣體密度較小而不是較大；C：磚的傳導不能令氣體流動；D：輻射不會推動煙。',
    r'The hot gases expand and are less dense, so they rise up the chimney; cooler, denser air from the room flows in at the bottom to replace them, forming a convection current. A: the hot gases are less dense, not denser. C: conduction in bricks does not make the gases flow. D: radiation does not push the smoke.'))

Q.append(mc(1,
    r'對流可以在下列哪些物質中發生？\\(1) 熔化了的蠟\\(2) 二氧化碳氣體\\(3) 一塊冰',
    r'In which of the following can convection take place?\\(1) molten wax\\(2) carbon dioxide gas\\(3) a block of ice',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'對流要靠流體本身流動，只會在液體和氣體中發生，所以 (1) 和 (2) 可以。冰是固體，粒子只在固定位置附近振動，不能流動，所以 (3) 不會有對流。',
    r'Convection needs the substance itself to flow, so it happens only in liquids and gases: (1) and (2). Ice is a solid; its particles only vibrate about fixed positions and cannot flow, so there is no convection in (3).'))

Q.append(mc(1,
    r'多士爐工作時，可以看見它上方的空氣微微晃動，把手放在多士爐正上方會感到很熱。下列哪一項正確解釋為何多士爐上方的空氣向上流動？',
    r'When a toaster is working, the air above it is seen to shimmer, and a hand held directly above the toaster feels very hot. Which of the following correctly explains why the air above the toaster flows upwards?',
    ('受熱的空氣膨脹，密度減小，被四周較冷的空氣推向上', 'The heated air expands and becomes less dense, and is pushed up by the cooler air around it'),
    [('空氣分子受熱後變輕', 'The air molecules become lighter when heated'),
     ('熱是一種物質，會自己向上升', 'Heat is a substance that rises by itself'),
     ('受熱的空氣收縮，分子之間的距離減小', 'The heated air contracts and its molecules move closer together')], 'D',
    r'空氣受熱後分子運動加快，空氣膨脹，密度減小，被四周較冷、密度較大的空氣推向上。A：分子本身的質量不變；B：熱是因溫度差而轉移的能量，不是物質；C：空氣受熱膨脹而不是收縮。',
    r'When air is heated its molecules move faster and the air expands, so its density decreases and it is pushed up by the cooler, denser air around it. A: the mass of each molecule does not change. B: heat is energy transferred because of a temperature difference, not a substance. C: heated air expands, not contracts.'))

Q.append(mc(1,
    r'如圖所示，一個紙螺旋以線吊在一盞亮着的鎢絲燈泡正上方。不久，紙螺旋開始轉動。紙螺旋轉動主要是由於',
    r'As shown in the figure, a paper spiral hangs on a thread directly above a lit filament lamp. Soon the paper spiral starts to turn. This is mainly because',
    ('燈泡上方的空氣受熱上升，形成向上的氣流', 'the air above the lamp is heated and rises, forming an upward air current'),
    [('燈泡發出的光推動紙螺旋', 'the light from the lamp pushes the paper spiral'),
     ('熱經線由天花板傳導到紙螺旋', 'heat is conducted from the ceiling to the spiral through the thread'),
     ('紙螺旋吸收紅外輻射後膨脹', 'the paper spiral expands after absorbing infrared radiation')], 'A',
    r'燈泡把附近的空氣加熱，熱空氣密度較小而上升，向上的氣流推動紙螺旋轉動（對流）。B：光的推力極小，不能令紙轉動；C：熱由燈泡向上傳，不是由天花板傳來；D：紙膨脹不會令它轉動。',
    r'The lamp heats the air near it; the hot air is less dense and rises, and the upward air current turns the spiral (convection). B: the push of light is far too small to turn the paper. C: the energy comes from the lamp, not from the ceiling. D: expansion of the paper would not make it turn.',
    **figs(spiral)))

Q.append(mc(2,
    r'廚房的抽油煙機安裝在爐頭正上方，而不是安裝在爐頭旁邊的低處。下列哪一項是最主要的原因？',
    r'A cooker hood in a kitchen is fixed directly above the stove instead of low down beside it. Which of the following is the main reason?',
    ('煮食時產生的熱空氣和油煙密度較小，會向上升', 'The hot air and cooking fumes produced are less dense and rise'),
    [('油煙以輻射方式向上傳播', 'The fumes travel upwards by radiation'),
     ('冷空氣會上升到天花板，把油煙帶到高處', 'Cold air rises to the ceiling and carries the fumes up'),
     ('爐頭的熱經牆壁向上傳導，把油煙帶上去', 'Heat from the stove is conducted up the wall and carries the fumes up')], 'C',
    r'爐頭把附近的空氣加熱，熱空氣連同油煙膨脹、密度較小而上升，所以抽油煙機要裝在正上方才可收集它們。A：油煙是隨氣流移動，不是輻射；B：冷空氣密度較大，會下沉；D：牆壁的傳導不會令氣體流動。',
    r'The stove heats the air near it; the hot air and fumes expand, become less dense and rise, so the hood must be directly above to collect them. A: fumes move with the air current, not by radiation. B: cold air is denser and sinks. D: conduction in the wall does not make the gas flow.'))

Q.append(mc(2,
    r'用一個大鍋在爐上煮麵，火焰在鍋底中央。可以看見麵條在鍋中央向上升，到水面後向兩邊移開，再在鍋邊附近下沉。下列哪一項正確解釋麵條的移動？',
    r'Noodles are cooked in a large pot on a stove, with the flame at the centre of the base. The noodles are seen to rise in the middle of the pot, move outwards at the surface and sink near the sides. Which of the following correctly explains the motion of the noodles?',
    ('鍋中央的水受熱膨脹，密度減小而上升；鍋邊較冷的水密度較大而下沉，麵條隨水流動', 'Water at the centre is heated, expands and becomes less dense so it rises; cooler, denser water near the sides sinks, and the noodles move with the water'),
    [('鍋邊的水溫度最高，所以向下流', 'Water near the sides is the hottest, so it flows down'),
     ('熱以傳導經水由鍋底傳到水面，推動麵條', 'Heat is conducted through the water from the base to the surface, pushing the noodles'),
     ('麵條吸收熱後密度變小而上升，水本身沒有流動', 'The noodles absorb heat, become less dense and rise; the water itself does not move')], 'D',
    r'火焰在中央，中央的水受熱最多，膨脹而密度減小，上升；水面附近的水向兩邊流，冷卻後密度增大，在鍋邊下沉，形成對流，麵條隨水流動。A：鍋邊的水較冷；B：傳導不會令物體移動，而且水是不良導體；C：是水在流動，麵條只是隨水移動。',
    r'The flame is at the centre, so the water there is heated most; it expands, becomes less dense and rises. At the surface the water moves outwards, cools, becomes denser and sinks near the sides: a convection current which carries the noodles. A: water near the sides is cooler. B: conduction does not move things, and water is a poor conductor. C: it is the water that flows; the noodles are carried along.'))

Q.append(mc(2,
    r'一個房間把分體式冷氣機錯誤地安裝在牆上近地面的位置。開機一段時間後，下列哪一項最有可能出現？',
    r'In a room, a split-type air conditioner is wrongly installed low on a wall near the floor. After it has been on for some time, which of the following is most likely?',
    ('冷空氣留在房間下部，房間上部的空氣仍然溫暖', 'The cold air stays in the lower part of the room, while the air in the upper part stays warm'),
    [('整個房間很快均勻地變涼', 'The whole room quickly becomes uniformly cool'),
     ('冷空氣上升到天花板，令房間上部最涼', 'The cold air rises to the ceiling, so the upper part of the room is coolest'),
     ('冷空氣以傳導把整個房間冷卻', 'The cold air cools the whole room by conduction')], 'B',
    r'冷空氣密度較大，從低處吹出後留在地面附近，不能下沉形成對流；上部的暖空氣不會流到冷氣機被冷卻，所以上部仍然溫暖。A：沒有有效的對流，房間不會均勻變涼；C：冷空氣會下沉，不會上升；D：空氣是不良導體。',
    r'Cold air is denser, so when it comes out low down it stays near the floor and cannot sink to set up a convection current. The warm air above does not reach the air conditioner to be cooled, so the upper part stays warm. A: without convection the room does not cool evenly. C: cold air sinks, it does not rise. D: air is a poor conductor.'))

Q.append(mc(2,
    r'冬天，一間房間的電暖爐裝在牆上近天花板的位置。開機一段時間後，坐在房間內的人仍覺得腳很冷。最主要的原因是',
    r'In winter, the electric heater in a room is fixed high on a wall near the ceiling. After it has been on for some time, people sitting in the room still feel that their feet are cold. The main reason is that',
    ('暖空氣停留在房間上部，不能形成把暖空氣帶到下部的對流', 'the warm air stays in the upper part of the room and no convection current is set up to bring it down'),
    [('暖空氣密度較大，所以流不到地面', 'the warm air is denser, so it cannot reach the floor'),
     ('地面的冷空氣上升，把暖空氣擠出房間', 'the cold air near the floor rises and pushes the warm air out of the room'),
     ('暖爐只以傳導把熱傳給空氣', 'the heater transfers energy to the air by conduction only')], 'C',
    r'暖空氣密度較小，從高處的暖爐出來後就留在天花板附近，不會下沉；下部的冷空氣也不會上升到暖爐，所以沒有對流把整個房間加熱。A：暖空氣密度較小；B：冷空氣密度較大，會留在下部；D：與腳冷無關，而且暖爐也會以輻射傳熱。',
    r'Warm air is less dense, so air from a high heater stays near the ceiling and does not sink, and the cold air below does not rise to the heater; no convection current heats the whole room. A: warm air is less dense. B: cold air is denser and stays low. D: irrelevant, and the heater also transfers energy by radiation.'))

Q.append(mc(2,
    r'夏天，一輛汽車停在陽光下，車廂內的空氣非常熱。司機想最快把熱空氣排出車廂，開啟下列哪一組窗口最有效？',
    r'In summer, a car is parked in the sun and the air inside is very hot. The driver wants to get the hot air out as quickly as possible. Opening which of the following would be most effective?',
    ('天窗及車窗的低處', 'the sunroof and the lower parts of the side windows'),
    [('只打開兩邊車窗的下半部', 'only the lower halves of the side windows'),
     ('只打開天窗', 'only the sunroof'),
     ('不開窗，只開動車內的風扇向車頂吹', 'no windows; only the fan inside, blowing towards the roof')], 'C',
    r'熱空氣密度較小，聚集在車廂上部，由天窗排出；車外較冷、密度較大的空氣由低處窗口流入補充，形成對流。A：上部的熱空氣難以排出；B：沒有入口讓冷空氣流入；D：熱空氣不能離開車廂。',
    r'Hot air is less dense and collects at the top of the car, so it escapes through the sunroof, while cooler, denser outside air enters through the low openings to replace it, setting up a convection current. A: hot air at the top cannot get out easily. B: there is no inlet for cool air. D: the hot air cannot leave the car.'))

Q.append(mc(2,
    r'把幾粒冰塊放進一杯室溫的檸檬茶中，冰塊浮在茶的表面。雖然冰塊只在頂部，但不久整杯茶都變涼。下列哪一項最能解釋？',
    r'A few ice cubes are put into a glass of lemon tea at room temperature. The ice floats at the top. Although the ice is only at the top, the whole glass of tea soon becomes cool. Which of the following best explains this?',
    ('冰塊附近的茶被冷卻，密度增大而下沉，較暖的茶上升到頂部再被冷卻', 'Tea near the ice is cooled, becomes denser and sinks; warmer tea rises to the top and is cooled in turn'),
    [('「冷」從冰塊經茶向下傳導', '"Coldness" is conducted down from the ice through the tea'),
     ('冰塊以輻射把整杯茶冷卻', 'The ice cools the whole glass of tea by radiation'),
     ('被冷卻的茶密度減小，留在頂部', 'The cooled tea becomes less dense and stays at the top')], 'C',
    r'冰塊附近的茶冷卻後收縮、密度增大而下沉，杯底較暖的茶被推上頂部，再被冰冷卻，形成對流，所以整杯都變涼。A：「冷」不是能量，是熱由茶傳給冰，而且茶是不良導體；B：輻射不是主要的方式；D：冷卻後密度增大而不是減小。',
    r'Tea near the ice cools, contracts, becomes denser and sinks; warmer tea from the bottom is pushed up and is cooled by the ice in turn, a convection current which cools the whole glass. A: "coldness" is not energy; energy flows from the tea to the ice, and tea is a poor conductor. B: radiation is not the main process. D: cooled tea becomes denser, not less dense.'))

Q.append(mc(2,
    r'三個相同的魚缸 X、Y 和 Z 盛有相同質量的冷水，每個缸內有一個相同的加熱器，放在不同的高度，如圖所示。開動加熱器 10 分鐘後，哪一個缸內的水溫度最均勻（頂部與底部的溫度最接近）？',
    r'Three identical fish tanks X, Y and Z contain the same mass of cold water. Each has an identical heater placed at a different height, as shown in the figure. After the heaters have been on for 10 minutes, in which tank is the water temperature most uniform (top and bottom temperatures closest)?',
    'X', ['Y', 'Z', ('三個缸的水溫一樣均勻', 'The three tanks are equally uniform')], 'A',
    r'加熱器在底部時，受熱的水上升，上部較冷的水下沉到加熱器處補充，對流令整缸水不斷循環混合。加熱器愈高，加熱器以下的水愈難參與對流（熱水不會下沉），而水是不良導體，所以 Y 和 Z 的底部仍然較冷。',
    r'With the heater at the bottom, heated water rises and cooler water from above sinks to the heater, so convection keeps the whole tank circulating and mixing. The higher the heater, the less the water below it takes part in convection (hot water does not sink), and water is a poor conductor, so the bottoms of Y and Z stay cooler.',
    **figs(tanks3)))

Q.append(mc(2,
    r'一名學生先在浴缸注入冷水，再在浴缸一端加入大量熱水，沒有攪拌。不久他把腳伸入浴缸，發現表面的水很熱，但底部的水仍然很冷。下列哪一項正確解釋？',
    r'A student first fills a bath with cold water and then adds a lot of hot water at one end without stirring. Soon he puts his foot in and finds that the water at the surface is very hot but the water at the bottom is still cold. Which of the following is the correct explanation?',
    ('熱水密度較小，浮在冷水上面；水是熱的不良導體，所以很少熱向下傳', 'Hot water is less dense and floats on the cold water; water is a poor conductor of heat, so little energy is conducted down'),
    [('熱水密度較大，所以留在表面', 'Hot water is denser, so it stays at the surface'),
     ('冷水吸收了熱水的熱後上升', 'The cold water absorbs energy from the hot water and rises'),
     ('熱水以對流向下流動，但流得很慢', 'Hot water flows down by convection, but very slowly')], 'C',
    r'熱水膨脹、密度較小，會留在上層，不會下沉到冷水中，所以沒有把熱帶到底部的對流；水是不良導體，經傳導向下傳的熱很少。A：熱水密度較小而不是較大；B：底部的冷水溫度沒有上升，不會上升；D：熱水不會以對流向下流。',
    r'Hot water expands and is less dense, so it stays on top and does not sink into the cold water: there is no convection to carry energy downwards. Water is a poor conductor, so very little energy is conducted down. A: hot water is less dense, not denser. B: the cold water at the bottom is not heated, so it does not rise. D: hot water does not flow downwards by convection.'))

Q.append(mc(2,
    r'下圖顯示一個房間的剖面，冷氣機裝在右牆近天花板的位置。冷氣機開動一段時間後，P、Q、R 和 S 四點中哪一點的空氣溫度最高？',
    r'The figure shows a cross-section of a room with an air conditioner fixed high on the right wall near the ceiling. After the air conditioner has been on for some time, at which of the points P, Q, R and S is the air temperature highest?',
    'S', ['P', 'Q', 'R'], 'D',
    r'冷空氣密度較大，從冷氣機出口下沉到右邊地面，再沿地面向左散開；較暖的空氣上升，聚集在房間上部，再流向冷氣機被冷卻。S 位於房間上部而且離冷氣機最遠，溫度最高。P 在冷氣機下方近地面，溫度最低。',
    r'Cold air is denser, so it sinks from the air conditioner to the floor on the right and spreads to the left along the floor; warmer air rises to the upper part of the room and then flows to the air conditioner to be cooled. S is high up and farthest from the air conditioner, so it is warmest. P, low down below the unit, is coolest.',
    **figs(room, ac=True, pts={'P': (6.3, 0.35), 'Q': (3.5, 0.35), 'R': (3.5, 1.8), 'S': (0.6, 3.15)})))

Q.append(mc(2,
    r'晴朗的下午，海灘吹海風（地面附近的風由海吹向陸地），如圖所示。P 是海岸上空高處的一點。在 P 的空氣大致向哪個方向流動？',
    r'On a sunny afternoon, a sea breeze blows at a beach (near the ground the wind blows from the sea to the land), as shown in the figure. P is a point high above the coast. In which direction does the air at P roughly flow?',
    ('由陸地上空流向海的上空', 'from above the land towards above the sea'),
    [('由海的上空流向陸地上空', 'from above the sea towards above the land'),
     ('垂直向下', 'vertically downwards'),
     ('不流動', 'it does not flow')], 'A',
    r'陸地升溫較快，陸地上方的熱空氣上升，在高空流向海的上空，冷卻後在海上方下沉，再沿地面由海吹向陸地，形成一個對流循環。所以高空的氣流方向與地面的海風相反。',
    r'The land warms up faster; hot air above the land rises, flows out over the sea at high level, cools and sinks over the sea, and then blows from the sea to the land near the ground, completing a convection loop. So the high-level flow is opposite to the sea breeze at the ground.',
    **figs(coast, night=False, arrow=True, P=True)))

Q.append(mc(3,
    r'兩個相同的杯 X 和 Y 盛有相同質量、相同溫度的暖水，並放入相同的冰塊：X 的冰塊浮在水面；Y 的冰塊用金屬網壓在杯底。下列哪些敘述正確？\\(1) X 的水較快整杯變涼。\\(2) 在 Y 中，杯底被冷卻的水會上升到水面。\\(3) 在 Y 中，上層的水主要靠傳導變涼，所以冷卻得很慢。',
    r'Two identical cups X and Y contain the same mass of warm water at the same temperature, and identical ice cubes are added: in X the ice floats at the surface; in Y the ice is held at the bottom by a metal gauze. Which of the following statements are correct?\\(1) The water in X becomes cool throughout more quickly.\\(2) In Y, the water cooled at the bottom rises to the surface.\\(3) In Y, the upper water is cooled mainly by conduction, so it cools very slowly.',
    st('13'), [st('12'), st('23'), st('123')], 'B',
    r'(1) 對：X 中冰塊附近的冷水下沉，暖水上升被冷卻，對流令整杯水冷卻。(2) 錯：被冷卻的水密度較大，留在杯底，不會上升。(3) 對：Y 中沒有對流，上層的水只能靠傳導把熱傳到底部的冰，而水是不良導體，所以很慢。',
    r'(1) Correct: in X, cold water near the ice sinks and warm water rises to be cooled, so convection cools the whole cup. (2) Wrong: cooled water is denser and stays at the bottom. (3) Correct: in Y there is no convection; the upper water loses energy to the ice only by conduction, and water is a poor conductor, so this is slow.'))

Q.append(mc(3,
    r'下列有關海風和陸風的敘述，哪些正確？\\(1) 日間陸地上方的空氣較暖而上升，海上方較冷的空氣流向陸地補充。\\(2) 晚上海面上方的空氣較暖而上升，所以地面附近的風由陸地吹向海。\\(3) 在地面附近，風由溫度較低的地方吹向溫度較高的地方。',
    r'Which of the following statements about sea breezes and land breezes are correct?\\(1) In the daytime the air above the land is warmer and rises, and cooler air above the sea flows towards the land to replace it.\\(2) At night the air above the sea is warmer and rises, so near the ground the wind blows from the land to the sea.\\(3) Near the ground, the wind blows from the cooler region to the warmer region.',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'(1) 對：日間陸地升溫較快，陸地上方的暖空氣密度較小而上升，海上方較冷、密度較大的空氣流向陸地補充，形成海風。(2) 對：晚上陸地降溫較快，海面較暖，海上方的暖空氣上升，陸地上方較冷、密度較大的空氣流向海補充，形成陸風。(3) 對：無論日夜，地面附近的冷空氣都流向暖空氣上升的地方。',
    r'(1) Correct: in the daytime the land warms up faster; the warm air above it is less dense and rises, and cooler, denser air from above the sea flows in to replace it, a sea breeze. (2) Correct: at night the land cools faster, the sea is warmer; warm air above the sea rises and cooler, denser air from the land flows out to replace it, a land breeze. (3) Correct: day or night, cool air near the ground flows towards where warm air is rising.'))

# ---------- convn SQ ----------
Q.append(sq(1,
    r'下圖顯示一個海岸在晴朗晚上的剖面。日落後，陸地比海降溫快得多，所以晚上陸地比海面冷。',
    r'The figure shows a cross-section of a coast on a clear night. After sunset the land cools much faster than the sea, so at night the land is colder than the sea surface.',
    [P(1, 2, r'晚上，陸地上方的空氣和海上方的空氣，哪一處的密度較大？', r'At night, is the air above the land or the air above the sea denser?',
       r'陸地上方的空氣（較冷） \quad 1', r'The air above the land (it is colder) \quad 1', '1'),
     P(2, 2, r'在地面附近，風會向哪個方向吹？這種風叫甚麼？', r'Near the ground, in which direction does the wind blow? What is this wind called?',
       r'由陸地吹向海 \quad 1\\陸風 \quad 1', r'From the land to the sea \quad 1\\A land breeze \quad 1', '1+1'),
     P(2, 3, r'解釋這種風是怎樣形成的。', r'Explain how this wind is formed.',
       r'海上方較暖的空氣密度較小而上升 \quad 1\\陸地上方較冷、密度較大的空氣流向海，補充上升空氣的位置 \quad 1',
       r'The warmer air above the sea is less dense and rises \quad 1\\Cooler, denser air above the land flows towards the sea to take its place \quad 1', '1+1')],
    **figs(coast, night=True)))

Q.append(sq(2,
    r'學校要在一個課室安裝冷氣機，可以裝在牆上的位置 X（近天花板）或位置 Y（近地面），如圖所示。',
    r'A school is going to install an air conditioner in a classroom. It can be fixed on the wall at position X (near the ceiling) or position Y (near the floor), as shown in the figure.',
    [P(1, 1, r'冷氣機應裝在 X 還是 Y？', r'Should the air conditioner be fixed at X or Y?', r'X \quad 1', r'X \quad 1', '1'),
     P(3, 4, r'解釋你在 (a) 的答案，並描述房間內空氣怎樣流動。', r'Explain your answer to (a) and describe how the air in the room moves.',
       r'冷氣機吹出的冷空氣密度較大，向下沉 \quad 1\\房間下部較暖的空氣被推向上，流向冷氣機被冷卻 \quad 1\\形成對流，令整個房間的空氣都被冷卻 \quad 1',
       r'The cold air from the unit is denser and sinks \quad 1\\Warmer air in the lower part is pushed up and flows to the unit to be cooled \quad 1\\A convection current is set up, so all the air in the room is cooled \quad 1', '1+1+1'),
     P(2, 3, r'冬天，同一課室用一部放在地面的暖爐取暖。解釋為何暖爐應放在地面，而不是掛在高處。', r'In winter, the same classroom is heated by a heater placed on the floor. Explain why the heater should be on the floor rather than high up.',
       r'暖爐附近的空氣受熱，密度減小而上升；較冷的空氣下沉到暖爐補充，形成對流 \quad 1\\若暖爐在高處，暖空氣只會留在房間上部，下部仍然冷 \quad 1',
       r'Air near the heater is warmed, becomes less dense and rises; cooler air sinks to the heater to replace it, forming a convection current \quad 1\\If the heater were high up, the warm air would stay in the upper part and the lower part would stay cold \quad 1', '1+1')],
    **figs(room, XY=True)))

Q.append(sq(2,
    r'一名學生把一個盛有熱水的小玻璃瓶放在一個大水缸的底部，水缸內盛滿冷水。瓶內的熱水預先加了紫色顏料，瓶口沒有蓋，如圖所示。',
    r'A student places a small glass bottle of hot water at the bottom of a large tank full of cold water. The hot water in the bottle has been coloured with purple dye, and the bottle is open, as shown in the figure.',
    [P(2, 2, r'描述學生會看到的現象。', r'Describe what the student would see.',
       r'紫色的熱水從瓶口向上升 \quad 1\\到達水面後向兩旁散開 \quad 1', r'The purple hot water rises out of the bottle \quad 1\\It spreads out sideways when it reaches the surface \quad 1', '1+1'),
     P(2, 2, r'解釋 (a) 的現象。', r'Explain the observation in (a).',
       r'熱水的密度比冷水小 \quad 1\\所以熱水被四周密度較大的冷水推向上 \quad 1', r'Hot water is less dense than cold water \quad 1\\so it is pushed up by the denser cold water around it \quad 1', '1+1'),
     P(2, 3, r'學生改把盛有紫色熱水的小瓶放在水面附近（瓶口向上），其餘不變。預測紫色的水會怎樣移動，並解釋。', r'The student now places the bottle of purple hot water just below the surface (open end up), with everything else unchanged. Predict how the purple water moves and explain.',
       r'紫色的水留在水面附近，不會向下流 \quad 1\\熱水密度較小，不會下沉到下面較冷、密度較大的水中 \quad 1',
       r'The purple water stays near the surface and does not move down \quad 1\\The hot water is less dense, so it does not sink into the cooler, denser water below \quad 1', '1+1')],
    **figs(bottle)))

Q.append(sq(1,
    r'天燈是一個用薄紙造的大紙袋，開口向下，開口處燒着一塊燃料。點燃燃料一段時間後，天燈升上天空。',
    r'A sky lantern is a large bag made of thin paper with its opening facing down. A piece of fuel burns at the opening. Some time after the fuel is lit, the lantern rises into the sky.',
    [P(2, 2, r'燃料燃燒時，袋內空氣的密度怎樣改變？解釋。', r'How does the density of the air in the bag change while the fuel burns? Explain.',
       r'密度減小 \quad 1\\空氣受熱膨脹，部分空氣由開口被排出 \quad 1', r'The density decreases \quad 1\\The air is heated and expands, and some of it is pushed out through the opening \quad 1', '1+1'),
     P(1, 2, r'為何天燈會上升？', r'Why does the lantern rise?',
       r'袋內熱空氣比四周的冷空氣密度小，整個天燈被四周密度較大的空氣推向上 \quad 1', r'The hot air in the bag is less dense than the cold air outside, so the whole lantern is pushed up by the denser surrounding air \quad 1', '1'),
     P(2, 2, r'燃料燒完後，天燈會慢慢下降。解釋。', r'After the fuel has burnt out, the lantern slowly comes down. Explain.',
       r'袋內空氣冷卻，密度增大（冷空氣流入袋內） \quad 1\\天燈連袋內空氣的平均密度大於四周空氣，所以下降 \quad 1',
       r'The air in the bag cools and its density increases (cold air enters the bag) \quad 1\\The average density of the lantern and its air becomes greater than that of the surrounding air, so it comes down \quad 1', '1+1')]))

Q.append(sq(3,
    r'冬天，一間有暖爐的暖房間（25 °C）與一條冷走廊（12 °C）之間的門打開了。一名學生在門口頂部和底部各放一支點着的蠟燭 X 和 Y，如圖所示（側視圖）。',
    r'In winter, the door between a warm room with a heater (25 °C) and a cold corridor (12 °C) is open. A student places lit candles X and Y at the top and the bottom of the doorway, as shown in the figure (side view).',
    [P(1, 1, r'蠟燭 X 的火焰會向哪一方傾斜？', r'Towards which side does the flame of candle X lean?',
       r'向走廊（冷的一方） \quad 1', r'Towards the corridor (the cold side) \quad 1', '1'),
     P(1, 1, r'蠟燭 Y 的火焰會向哪一方傾斜？', r'Towards which side does the flame of candle Y lean?',
       r'向暖房間 \quad 1', r'Towards the warm room \quad 1', '1'),
     P(3, 4, r'解釋你在 (a) 和 (b) 的答案。', r'Explain your answers to (a) and (b).',
       r'暖房間的空氣密度較小，在門口上部流出走廊 \quad 1\\走廊較冷、密度較大的空氣在門口下部流入暖房間 \quad 1\\火焰隨氣流方向傾斜 \quad 1',
       r'Air in the warm room is less dense and flows out into the corridor through the upper part of the doorway \quad 1\\Colder, denser air from the corridor flows into the warm room through the lower part \quad 1\\Each flame leans in the direction of the air flow \quad 1', '1+1+1'),
     P(1, 2, r'在門口中間某一高度，蠟燭的火焰幾乎不傾斜。解釋。', r'At a certain height in the middle of the doorway, a candle flame hardly leans at all. Explain.',
       r'該處是向外流的上層氣流與向內流的下層氣流之間的分界，水平方向幾乎沒有氣流 \quad 1',
       r'It is the boundary between the outward flow above and the inward flow below, so there is almost no horizontal air flow there \quad 1', '1')],
    **figs(doorway)))

hts = [0.2, 0.8, 1.4, 2.0, 2.6]
tmp = [16, 18, 21, 24, 27]
Q.append(sq(2,
    r'冬天，一個房間的暖爐放在地面。暖爐開動一段時間後，一名學生用溫度計量度房間中央不同高度的空氣溫度，結果如下表。',
    r'In winter, the heater in a room is placed on the floor. After it has been on for some time, a student uses a thermometer to measure the air temperature at different heights in the middle of the room. The results are shown in the table.',
    [P(3, 4, r'描述空氣溫度怎樣隨高度改變，並以對流解釋。', r'Describe how the air temperature changes with height and explain this in terms of convection.',
       r'愈高的位置，溫度愈高 \quad 1\\暖空氣密度較小，上升並聚集在房間上部 \quad 1\\較冷、密度較大的空氣留在下部 \quad 1',
       r'The higher the position, the higher the temperature \quad 1\\Warm air is less dense, so it rises and collects in the upper part of the room \quad 1\\Cooler, denser air stays in the lower part \quad 1', '1+1+1'),
     P(1, 1, r'求 2.6 m 高處與 0.2 m 高處的溫度差。', r'Find the temperature difference between the heights 2.6 m and 0.2 m.',
       r'$%d-%d=%d$ °C \quad 1' % (tmp[-1], tmp[0], tmp[-1] - tmp[0]), r'$%d-%d=%d$ °C \quad 1' % (tmp[-1], tmp[0], tmp[-1] - tmp[0]), '1'),
     P(2, 3, r'有人建議開動天花板的吊扇，把空氣向下吹。解釋這樣做如何令坐着的人感到較暖。', r'It is suggested that a ceiling fan be switched on to blow air downwards. Explain how this makes people sitting in the room feel warmer.',
       r'吊扇把聚集在上部的暖空氣推向下 \quad 1\\令房間下部（人所在的高度）的空氣溫度上升 \quad 1',
       r'The fan pushes the warm air collected near the ceiling downwards \quad 1\\so the air temperature in the lower part of the room (where people are) rises \quad 1', '1+1')],
    **tfig([('離地高度 / m', ['%.1f' % h for h in hts]), ('溫度 / °C', [str(x) for x in tmp])],
           [('height / m', ['%.1f' % h for h in hts]), ('temperature / °C', [str(x) for x in tmp])], hw=2.8, cw=1.2)))

Q.append(sq(2,
    r'一名學生把一小塊冰用金屬網包着，沉在一支盛有水的試管底部。他把試管斜放，用本生燈在試管上部加熱，如圖所示。不久，試管上部的水沸騰，但底部的冰仍未熔化。',
    r'A student wraps a small piece of ice in metal gauze and sinks it to the bottom of a test tube of water. He holds the tube at an angle and heats the upper part with a Bunsen burner, as shown in the figure. Soon the water in the upper part boils, but the ice at the bottom has still not melted.',
    [P(1, 1, r'為何要用金屬網包着冰？', r'Why is the ice wrapped in metal gauze?',
       r'冰的密度比水小，會浮起；金屬網令冰沉在試管底部 \quad 1', r'Ice is less dense than water and would float; the gauze keeps it at the bottom \quad 1', '1'),
     P(2, 2, r'為何試管上部的熱水不會流到底部？', r'Why does the hot water in the upper part not move to the bottom?',
       r'熱水密度較小 \quad 1\\所以留在上部，不會下沉，沒有對流把熱帶到底部 \quad 1', r'Hot water is less dense \quad 1\\so it stays at the top and does not sink; there is no convection to carry energy to the bottom \quad 1', '1+1'),
     P(2, 2, r'這個實驗顯示水是熱的良導體還是不良導體？解釋。', r'Does this experiment show that water is a good or a poor conductor of heat? Explain.',
       r'不良導體 \quad 1\\熱只能以傳導經水向下傳，但冰沒有熔化，表示經水傳導的熱很少 \quad 1',
       r'A poor conductor \quad 1\\Energy can reach the ice only by conduction through the water, and the ice does not melt, so very little is conducted \quad 1', '1+1'),
     P(2, 2, r'若改為在試管底部（冰的位置）加熱，預測冰熔化得較快還是較慢，並解釋。', r'If the tube is heated at the bottom (where the ice is) instead, predict whether the ice melts faster or slower, and explain.',
       r'較快 \quad 1\\熱經玻璃直接傳到冰附近的水；受熱的水上升，較冷的水下沉補充，對流令整支試管的水變熱 \quad 1',
       r'Faster \quad 1\\Energy passes straight through the glass to the water near the ice; heated water rises and cooler water sinks, so convection warms all the water \quad 1', '1+1')],
    **figs(testtube)))

Q.append(sq(2,
    r'晴天時，一片深色的乾泥地旁邊有一個湖。正午時，泥地表面的溫度比湖水表面高得多。',
    r'On a sunny day there is a lake next to an area of dark dry soil. At noon the surface of the soil is much hotter than the surface of the lake.',
    [P(2, 2, r'為何泥地上方的空氣會上升？', r'Why does the air above the soil rise?',
       r'熱的泥地把上方的空氣加熱 \quad 1\\空氣膨脹，密度變小而上升 \quad 1', r'The hot soil heats the air above it \quad 1\\The air expands, becomes less dense and rises \quad 1', '1+1'),
     P(1, 1, r'一隻鷹想不拍翼而升高，牠應在泥地還是湖的上空盤旋？', r'An eagle wants to gain height without flapping its wings. Should it circle above the soil or above the lake?',
       r'泥地上空 \quad 1', r'Above the soil \quad 1', '1'),
     P(2, 3, r'描述近地面處空氣的流動方向，並解釋。', r'Describe the direction of the air flow near the ground and explain it.',
       r'由湖吹向泥地 \quad 1\\湖上方較冷、密度較大的空氣流去補充泥地上方上升的空氣 \quad 1',
       r'From the lake towards the soil \quad 1\\Cooler, denser air above the lake flows in to replace the air rising above the soil \quad 1', '1+1')]))

tt = [0, 2, 4, 6, 8]
At, Ab = [20, 24, 28, 32, 36], [20, 23, 27, 31, 35]
Bt, Bb = [20, 26, 32, 38, 44], [20, 20, 20, 21, 21]
Pw, tm = 500, 8 * 60
E9 = Pw * tm
Q.append(sq(3,
    r'一名學生把一個 500 W 的浸沒式加熱器分別放在一個高水缸的底部（安排 A）及近水面處（安排 B）。每次缸內都盛有 2.0 kg、20 °C 的水，並用兩支溫度計量度頂部及底部的水溫，結果如下表。',
    r'A student places a 500 W immersion heater at the bottom of a tall tank (arrangement A) and then near the water surface (arrangement B). Each time the tank contains 2.0 kg of water at 20 °C, and two thermometers measure the temperatures at the top and the bottom. The results are shown in the table.',
    [P(2, 3, r'在安排 B 中，底部的水溫幾乎不變。解釋。', r'In arrangement B, the temperature at the bottom hardly changes. Explain.',
       r'加熱器附近的熱水密度較小，留在上部，不會下沉，加熱器以下的水沒有對流 \quad 1\\水是不良導體，經傳導向下傳的熱很少 \quad 1',
       r'Hot water near the heater is less dense and stays at the top; it does not sink, so there is no convection below the heater \quad 1\\Water is a poor conductor, so very little energy is conducted down \quad 1', '1+1'),
     P(2, 3, r'在安排 A 中，頂部和底部的水溫差不多一起上升。解釋。', r'In arrangement A, the temperatures at the top and the bottom rise almost together. Explain.',
       r'底部受熱的水上升，較冷的水下沉到加熱器 \quad 1\\形成對流，整缸水不斷混合 \quad 1', r'Heated water at the bottom rises and cooler water sinks to the heater \quad 1\\A convection current is set up and the whole tank keeps mixing \quad 1', '1+1'),
     P(2, 2, r'求加熱器在 8 分鐘內供給的能量。', r'Find the energy supplied by the heater in 8 minutes.',
       r'$E=Pt=500\times(8\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E9, 2), r'$E=Pt=500\times(8\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E9, 2), '1M+1A'),
     P(1, 1, r'家居熱水爐的加熱器應裝在缸內甚麼位置？', r'Where in the tank should the heater of a domestic water heater be fitted?',
       r'近底部 \quad 1', r'Near the bottom \quad 1', '1')],
    **tfig([('時間 / min', [str(x) for x in tt]), ('A 頂部 / °C', [str(x) for x in At]), ('A 底部 / °C', [str(x) for x in Ab]),
            ('B 頂部 / °C', [str(x) for x in Bt]), ('B 底部 / °C', [str(x) for x in Bb])],
           [('time / min', [str(x) for x in tt]), ('A top / °C', [str(x) for x in At]), ('A bottom / °C', [str(x) for x in Ab]),
            ('B top / °C', [str(x) for x in Bt]), ('B bottom / °C', [str(x) for x in Bb])], hw=2.8, cw=1.1)))

Q.append(sq(2,
    r'圖中顯示一部機頂盒的側視圖。盒內的電子元件工作時會發熱。盒頂有一組通風孔 A，盒底有一組通風孔 B，盒以短腳放在桌面上。',
    r'The figure shows a side view of a set-top box. The electronic parts inside become hot when working. There are vents A on the top and vents B on the base, and the box stands on short feet on a table.',
    [P(2, 2, r'空氣經哪一組通風孔流入盒內？經哪一組流出？', r'Through which vents does air enter the box, and through which does it leave?',
       r'經 B 流入 \quad 1\\經 A 流出 \quad 1', r'It enters through B \quad 1\\It leaves through A \quad 1', '1+1'),
     P(2, 3, r'解釋空氣為何會這樣流動。', r'Explain why the air flows in this way.',
       r'元件把附近的空氣加熱，熱空氣密度較小而上升，由 A 排出 \quad 1\\盒外較冷、密度較大的空氣由 B 流入補充 \quad 1',
       r'The parts heat the air near them; the hot air is less dense, rises and leaves through A \quad 1\\Cooler, denser air from outside enters through B to replace it \quad 1', '1+1'),
     P(2, 2, r'有人把一本書放在盒頂，蓋住通風孔 A。解釋為何盒內的元件會變得過熱。', r'Someone puts a book on the box, covering vents A. Explain why the parts inside may overheat.',
       r'熱空氣不能由頂部排出，對流停止（或大大減弱） \quad 1\\元件的熱不能被空氣帶走，溫度持續上升 \quad 1',
       r'Hot air cannot escape from the top, so convection stops (or is much reduced) \quad 1\\Energy from the parts is not carried away, so their temperature keeps rising \quad 1', '1+1')],
    **figs(tvbox)))

# ---------- convn S ----------
P1, t1 = 2.0e3, 45 * 60
E1 = P1 * t1
Q.append(s(1, 2, 3,
    r'一部 2.0 kW 的對流式暖爐開動了 45 分鐘。求暖爐在這段時間內放出的能量，以 MJ 表示。',
    r'A 2.0 kW convector heater is switched on for 45 minutes. Find the energy given out by the heater in this time, in MJ.',
    r'$E=Pt=(2.0\times10^{3})(45\times60)$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (sci(E1, 2), sf(E1 / 1e6, 2)),
    r'$E=Pt=(2.0\times10^{3})(45\times60)$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (sci(E1, 2), sf(E1 / 1e6, 2))))

k2, dT2, Ph2 = 7.2e4, 20 - 12, 2.0e3
E2 = k2 * dT2
t2s = E2 / Ph2
Q.append(s(2, 3, 4,
    r'一個房間內的空氣，溫度每上升 1 °C 需要 $7.2\times10^{4}$ J 能量。房間的暖爐放在地面，功率為 2.0 kW。不計熱散失，求把房間內的空氣由 12 °C 加熱至 20 °C 所需的能量，以及暖爐所需的時間。',
    r'The air in a room needs $7.2\times10^{4}$ J of energy for each 1 °C rise in temperature. The heater of the room stands on the floor and has a power of 2.0 kW. Ignoring energy losses, find the energy needed to heat the air in the room from 12 °C to 20 °C, and the time the heater takes.',
    r'$E=7.2\times10^{4}\times(20-12)$ \quad 1M\\$=%s$ J \quad 1A\\$t=\dfrac{E}{P}=\dfrac{%s}{2.0\times10^{3}}=%s$ s（$=%s$ min） \quad 1A' % (sci(E2, 3), sci(E2, 3), g(t2s), sf(t2s / 60, 2)),
    r'$E=7.2\times10^{4}\times(20-12)$ \quad 1M\\$=%s$ J \quad 1A\\$t=\dfrac{E}{P}=\dfrac{%s}{2.0\times10^{3}}=%s$ s ($=%s$ min) \quad 1A' % (sci(E2, 3), sci(E2, 3), g(t2s), sf(t2s / 60, 2))))

V3, r3a, r3b = 2800, 1.20, 0.95
dm3 = V3 * (r3a - r3b)
Q.append(s(2, 2, 3,
    r'一個熱氣球的氣囊容積為 %d m$^3$。燃燒器開動後，氣囊內空氣的密度由 %s kg m$^{-3}$ 減至 %s kg m$^{-3}$。求有多少質量的空氣被排出氣囊外，以 kg 表示。' % (V3, sf(r3a, 3), sf(r3b, 2)),
    r'The envelope of a hot-air balloon has a volume of %d m$^3$. When the burner is turned on, the density of the air in the envelope falls from %s kg m$^{-3}$ to %s kg m$^{-3}$. Find the mass of air pushed out of the envelope, in kg.' % (V3, sf(r3a, 3), sf(r3b, 2)),
    r'$\Delta m=V(\rho_1-\rho_2)=%d\times(%s-%s)$ \quad 1M\\$=%s$ kg \quad 1A' % (V3, sf(r3a, 3), sf(r3b, 2), sf(dm3, 2)),
    r'$\Delta m=V(\rho_1-\rho_2)=%d\times(%s-%s)$ \quad 1M\\$=%s$ kg \quad 1A' % (V3, sf(r3a, 3), sf(r3b, 2), sf(dm3, 2))))

k4, dT4, A4, I4 = 63, 43 - 25, 2.4, 750
P4 = k4 * dT4
Pin4 = A4 * I4
Q.append(s(3, 3, 4,
    r'一個太陽能熱水器沒有水泵，水靠對流在吸熱板與儲水缸之間循環。每秒流過吸熱板的水，溫度每上升 1 °C 需要 63 J 能量；水流過吸熱板後，溫度由 25 °C 升至 43 °C。吸熱板的面積為 2.4 m$^2$，每 1 m$^2$ 接收的太陽輻射功率為 750 W。求 (i) 水吸收能量的速率；(ii) 吸熱板接收的太陽能中，有多少百分比被水吸收。',
    r'A solar water heater has no pump; the water circulates between the collector panel and the storage tank by convection. The water flowing through the panel each second needs 63 J of energy for each 1 °C rise in temperature, and its temperature rises from 25 °C to 43 °C as it passes through the panel. The panel has an area of 2.4 m$^2$ and each 1 m$^2$ receives solar radiation at 750 W. Find (i) the rate at which the water absorbs energy; (ii) the percentage of the solar power received by the panel that is absorbed by the water.',
    r'(i) 每秒吸收 $63\times(43-25)$ \quad 1M\\$=%s$ W \quad 1A\\(ii) $\dfrac{%s}{2.4\times750}\times100\%%=%s\%%$ \quad 1A' % (g(P4), g(P4), sf(P4 / Pin4 * 100, 2)),
    r'(i) Energy absorbed per second $=63\times(43-25)$ \quad 1M\\$=%s$ W \quad 1A\\(ii) $\dfrac{%s}{2.4\times750}\times100\%%=%s\%%$ \quad 1A' % (g(P4), g(P4), sf(P4 / Pin4 * 100, 2))))

# =====================================================================
# 輻射 rad
# =====================================================================
T = 'rad'

Q.append(mc(1,
    r'冬天，一名學生坐在一部輻射式電暖爐前面，臉部感到溫暖。朋友把一塊紙板放在暖爐與他的臉之間，他立即感到臉部沒有那麼暖。這顯示',
    r'In winter, a student sits in front of a radiant electric heater and his face feels warm. When a friend holds a piece of cardboard between the heater and his face, his face immediately feels less warm. This shows that',
    ('暖爐發出的紅外輻射沿直線傳播，可以被紙板擋住', 'the infrared radiation from the heater travels in straight lines and can be blocked by the cardboard'),
    [('暖爐主要以對流把能量傳給他的臉', 'the heater transfers energy to his face mainly by convection'),
     ('紙板是熱的良導體', 'cardboard is a good conductor of heat'),
     ('紅外輻射需要介質才可以傳播', 'infrared radiation needs a medium to travel')], 'B',
    r'紅外輻射以光速沿直線傳播，紙板擋住了它，臉部便立即接收少了能量。A：對流的熱空氣主要向上升，而且不會「立即」被擋住；C：與紙板是否導體無關（紙板其實是不良導體）；D：輻射不需要介質。',
    r'Infrared radiation travels in straight lines at the speed of light; the cardboard blocks it, so the face immediately receives less energy. A: convected hot air rises, and blocking it would not have an immediate effect. C: this has nothing to do with conduction (cardboard is in fact a poor conductor). D: radiation needs no medium.'))

Q.append(mc(1,
    r'四個相同的金屬罐盛有相同溫度的熱水，罐的外表面分別如下。哪一個罐以輻射散失熱的速率最高？',
    r'Four identical metal cans contain hot water at the same temperature. Their outer surfaces are as listed below. Which can loses energy by radiation at the highest rate?',
    ('啞黑色', 'matt black'),
    [('光亮的銀色', 'shiny silver'), ('光亮的白色', 'shiny white'), ('光亮的黑色', 'shiny black')], 'C',
    r'暗黑、粗糙（啞）的表面是最佳的輻射發射體；光亮的表面發射輻射較差，光亮的銀色最差。',
    r'Dark, rough (matt) surfaces are the best emitters of radiation; shiny surfaces are poorer emitters, and shiny silver is the poorest.'))

Q.append(mc(1,
    r'在輻射傳熱中（例如由電暖爐傳到人），能量主要以下列哪一種電磁波傳遞？',
    r'In heat transfer by radiation (for example from an electric heater to a person), energy is transferred mainly as which type of electromagnetic wave?',
    ('紅外線', 'infrared'), [('紫外線', 'ultraviolet'), ('微波', 'microwaves'), ('X 射線', 'X-rays')], 'D',
    r'物體因為有溫度而發射的熱輻射主要是紅外線。紫外線、微波和 X 射線都不是一般溫熱物體發射的主要輻射。',
    r'The thermal radiation that objects emit because of their temperature is mainly infrared. Ultraviolet, microwaves and X-rays are not the main radiation emitted by warm objects.'))

Q.append(mc(1,
    r'晴天時，坐在樹蔭下比坐在陽光下涼快，雖然兩處的空氣溫度差不多。主要原因是',
    r'On a sunny day, sitting in the shade of a tree feels cooler than sitting in the sunshine, although the air temperatures at the two places are about the same. The main reason is that',
    ('樹蔭擋住了直射到人身上的太陽輻射', 'the shade blocks the solar radiation that would fall directly on the person'),
    [('樹葉以對流把冷空氣吹向人', 'the leaves blow cold air towards the person by convection'),
     ('樹蔭下的空氣是熱的良導體', 'the air in the shade is a good conductor of heat'),
     ('樹木以傳導吸走人的熱', 'the tree draws energy away from the person by conduction')], 'A',
    r'空氣溫度差不多，分別在於陽光下的人還直接吸收太陽的輻射；樹蔭擋住了這些輻射。B：題目已說兩處空氣溫度差不多；C：空氣是不良導體；D：人沒有接觸樹木。',
    r'The air temperatures are similar; the difference is that a person in the sunshine also absorbs solar radiation directly, and the shade blocks it. B: the air temperatures are stated to be similar. C: air is a poor conductor. D: the person is not touching the tree.'))

Q.append(mc(1,
    r'露營時，一個表面被煙燻黑的金屬水壺和一個表面光亮的相同水壺盛有等量的冷水，放在營火旁邊相同距離處。下列哪一項正確？',
    r'At a campsite, a metal kettle blackened by smoke and an identical shiny kettle contain equal amounts of cold water. They are placed at the same distance beside a campfire. Which of the following is correct?',
    ('燻黑的水壺的水較快變熱，因為暗黑表面是較佳的輻射吸收體', 'The water in the blackened kettle heats up faster, because dark surfaces are better absorbers of radiation'),
    [('光亮的水壺的水較快變熱，因為光亮表面吸收較多輻射', 'The water in the shiny kettle heats up faster, because shiny surfaces absorb more radiation'),
     ('兩個水壺的水同時變熱，因為它們與火的距離相同', 'The water in both kettles heats up at the same rate, because they are the same distance from the fire'),
     ('燻黑的水壺的水較快變熱，因為黑色表面是熱的良導體', 'The water in the blackened kettle heats up faster, because black surfaces are good conductors of heat')], 'B',
    r'暗黑表面吸收營火的紅外輻射較快，所以燻黑的水壺較快變熱。A：光亮表面會反射大部分輻射；C：距離相同，但表面吸收輻射的能力不同；D：答案對但原因錯，顏色與導熱能力無關。',
    r'The dark surface absorbs infrared radiation from the fire faster, so the blackened kettle heats up faster. A: shiny surfaces reflect most of the radiation. C: the distances are equal but the surfaces absorb differently. D: right result, wrong reason; colour has nothing to do with conduction.'))

Q.append(mc(2,
    r'下列哪些物體會發射紅外輻射？\\(1) 一塊 −5 °C 的冰\\(2) 一個體溫 37 °C 的人\\(3) 一個關掉後已冷卻至室溫的電熨斗',
    r'Which of the following objects emit infrared radiation?\\(1) a block of ice at −5 °C\\(2) a person with a body temperature of 37 °C\\(3) an electric iron that has been switched off and has cooled to room temperature',
    st('123'), [st('2'), st('12'), st('23')], 'D',
    r'所有物體都會發射紅外輻射，溫度愈高發射得愈快。冰和室溫的物體也會發射，只是發射的速率較低。',
    r'All objects emit infrared radiation; the higher the temperature, the faster they emit. Ice and objects at room temperature also emit, only at a lower rate.'))

Q.append(mc(2,
    r'消防員用紅外線熱像儀在濃煙中尋找被困的人。熱像儀能在漆黑中「看到」人，主要是因為',
    r'Firefighters use an infrared thermal camera to look for trapped people in thick smoke. The camera can "see" people in darkness mainly because',
    ('人體的溫度比四周的物件高，發射紅外輻射的速率較高', 'the human body is hotter than the objects around it and emits infrared radiation at a higher rate'),
    [('人體反射了熱像儀發出的可見光', 'the human body reflects visible light sent out by the camera'),
     ('只有人體才會發射紅外輻射', 'only human bodies emit infrared radiation'),
     ('紅外輻射需要煙中的粒子作介質才可以傳播', 'infrared radiation needs the particles in the smoke as a medium to travel')], 'C',
    r'熱像儀探測物體發射的紅外輻射；人體比四周物件熱，發射較多紅外輻射，在熱像中較突出。A：熱像儀接收而不是發出可見光；B：所有物體都發射紅外輻射；D：輻射不需要介質。',
    r'The camera detects infrared radiation emitted by objects; a body is hotter than its surroundings and emits more, so it stands out in the image. A: the camera receives radiation; it does not send out visible light. B: all objects emit infrared. D: radiation needs no medium.'))

Q.append(mc(3,
    r'一條黑色的瀝青路旁邊有一條淺灰色的混凝土行人路，兩者在陽光下曬了一整天。下列哪些敘述正確？\\(1) 日間，瀝青路吸收太陽輻射的速率較高。\\(2) 日落後，在溫度相同時，瀝青路以輻射散失熱的速率較高。\\(3) 瀝青路的溫度較高，主要是因為它以傳導從空氣吸收較多熱。',
    r'A black asphalt road runs beside a light grey concrete pavement. Both have been in the sun all day. Which of the following statements are correct?\\(1) In the daytime, the asphalt road absorbs solar radiation at a higher rate.\\(2) After sunset, at the same temperature, the asphalt road loses energy by radiation at a higher rate.\\(3) The asphalt road is hotter mainly because it gains more energy from the air by conduction.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 對：暗黑表面是較佳的輻射吸收體。(2) 對：良好的吸收體也是良好的發射體，所以晚上瀝青路以輻射散熱也較快。(3) 錯：瀝青路主要靠吸收太陽輻射變熱，空氣是不良導體。',
    r'(1) Correct: dark surfaces are better absorbers of radiation. (2) Correct: good absorbers are also good emitters, so at night the asphalt also loses energy by radiation faster. (3) Wrong: the road is heated mainly by absorbing solar radiation; air is a poor conductor.'))

Q.append(mc(2,
    r'冬天，有人在暖氣片（散熱器）與外牆之間貼上一塊光亮的鋁箔，光亮的一面向着暖氣片。這樣做主要的目的是',
    r'In winter, a sheet of shiny aluminium foil is fixed on the outside wall behind a radiator, with the shiny side facing the radiator. The main purpose is to',
    ('把暖氣片向牆壁發射的紅外輻射反射回房間', 'reflect the infrared radiation emitted by the radiator towards the wall back into the room'),
    [('增加暖氣片發射紅外輻射的速率', 'increase the rate at which the radiator emits infrared radiation'),
     ('利用鋁是良導體，把牆的熱傳到房間', 'use aluminium as a good conductor to conduct energy from the wall into the room'),
     ('阻止房間內的空氣形成對流', 'stop convection currents in the room')], 'D',
    r'光亮表面反射大部分紅外輻射，把原本射向外牆（會經牆散失到室外）的輻射反射回房間。A：鋁箔不會改變暖氣片本身的發射率；B：外牆比房間冷，熱不會由牆傳入房間；C：鋁箔不會阻止對流，房間仍需對流把暖空氣散開。',
    r'A shiny surface reflects most infrared radiation, sending back into the room the radiation that would otherwise go into the outside wall and be lost. A: the foil does not change how fast the radiator itself emits. B: the outside wall is colder than the room, so energy does not flow from it into the room. C: the foil does not stop convection, which is still needed to spread the warm air.'))

Q.append(mc(2,
    r'一名學生把手放在一盞亮着的鎢絲燈泡旁邊的 P 處，感到溫暖；把手放在燈泡正上方的 Q 處，感到更熱，如圖所示。下列哪一項正確？',
    r'A student holds her hand at P beside a lit filament lamp and feels warm; when she holds it at Q directly above the lamp, it feels even hotter, as shown in the figure. Which of the following is correct?',
    ('在 P 主要經輻射變暖；在 Q 同時經輻射及對流變暖', 'At P the hand is warmed mainly by radiation; at Q by both radiation and convection'),
    [('在 P 主要經對流變暖；在 Q 只經輻射變暖', 'At P the hand is warmed mainly by convection; at Q by radiation only'),
     ('兩個位置都主要經傳導變暖', 'At both positions the hand is warmed mainly by conduction'),
     ('兩個位置都只經輻射變暖，Q 較熱是因為光向上射', 'At both positions the hand is warmed by radiation only; Q is hotter because light goes upwards')], 'A',
    r'燈泡向四方發射紅外輻射，P 和 Q 都接收到；燈泡加熱的空氣密度變小而上升，所以 Q 還得到熱空氣的能量（對流）。B：熱空氣不會橫向流到 P；C：手沒有接觸燈泡，空氣是不良導體；D：輻射向四方發射，Q 較熱是因為多了對流。',
    r'The lamp emits infrared radiation in all directions, reaching both P and Q. Air heated by the lamp becomes less dense and rises, so Q also gains energy from the hot air (convection). B: hot air does not flow sideways to P. C: the hand does not touch the lamp, and air is a poor conductor. D: radiation goes out in all directions; Q is hotter because of the extra convection.',
    **figs(lampside, 'hand')))

Q.append(mc(2,
    r'兩塊相同的啞黑色金屬板 X 和 Y 放在同一房間內，X 的溫度是 80 °C，Y 的溫度是 40 °C，室溫是 25 °C。下列哪些敘述正確？\\(1) X 發射紅外輻射的速率比 Y 高。\\(2) Y 不會發射紅外輻射，因為它的溫度不高。\\(3) X 和 Y 都會吸收房間內其他物件發射的紅外輻射。',
    r'Two identical matt black metal plates X and Y are in the same room. X is at 80 °C, Y is at 40 °C and the room is at 25 °C. Which of the following statements are correct?\\(1) X emits infrared radiation at a higher rate than Y.\\(2) Y does not emit infrared radiation because its temperature is not high.\\(3) Both X and Y absorb infrared radiation emitted by other objects in the room.',
    st('13'), [st('1'), st('23'), st('123')], 'B',
    r'(1) 對：表面相同時，溫度愈高，發射輻射的速率愈高。(2) 錯：所有物體都發射紅外輻射。(3) 對：所有物體同時發射和吸收輻射；兩塊板比房間熱，所以發射多於吸收，淨散失能量。',
    r'(1) Correct: for the same surface, the hotter it is, the faster it emits. (2) Wrong: all objects emit infrared radiation. (3) Correct: all objects both emit and absorb radiation; the plates are hotter than the room, so they emit more than they absorb and lose energy overall.'))

Q.append(mc(2,
    r'戶外餐廳的燃氣暖爐在燃燒器上方裝有一個光亮的金屬傘形蓋。這個光亮的傘形蓋主要的作用是',
    r'An outdoor patio heater at a restaurant has a shiny metal umbrella-shaped hood above the burner. The main purpose of the shiny hood is to',
    ('把向上射的紅外輻射反射向下，射到客人身上', 'reflect infrared radiation going upwards back down onto the customers'),
    [('吸收燃燒器發出的紅外輻射，再傳導給客人', 'absorb infrared radiation from the burner and conduct it to the customers'),
     ('阻止熱空氣上升，令熱空氣向下流到客人身上', 'stop the hot air rising so that it flows down onto the customers'),
     ('增加燃燒器以輻射傳熱的速率', 'increase the rate at which the burner emits radiation')], 'C',
    r'光亮表面是良好的反射體，把原本向上射走的紅外輻射反射向下到客人身上。A：光亮表面吸收輻射很少，而且客人沒有接觸傘蓋；B：熱空氣仍會從傘蓋邊緣上升，不會向下流；D：傘蓋不改變燃燒器發射輻射的速率。',
    r'A shiny surface is a good reflector, so infrared radiation that would go upwards is reflected down onto the customers. A: a shiny surface absorbs little radiation, and the customers do not touch the hood. B: hot air still rises around the edge of the hood; it does not flow down. D: the hood does not change how fast the burner emits.'))

Lr = [('P', '4.1'), ('Q', '0.6'), ('R', '7.8'), ('S', '4.6')]
Q.append(mc(2,
    r'萊斯利立方體四個豎直的面 P、Q、R 和 S 的顏色和光滑程度各不相同。立方體盛滿熱水，紅外線探測器每次放在離每個面相同距離處，讀數如下表。根據這些讀數，下列哪一項推論最合理？',
    r"The four vertical faces P, Q, R and S of a Leslie cube differ in colour and shininess. The cube is filled with hot water, and an infrared detector is placed at the same distance from each face in turn. The readings are shown in the table. Based on these readings, which of the following deductions is the most reasonable?",
    ('若把立方體放在陽光下，R 面吸收輻射的速率最快。', 'If the cube were placed in sunlight, face R would absorb radiation at the highest rate.'),
    [('Q 面的溫度最低，所以讀數最小。', 'Face Q has the lowest temperature, so its reading is the smallest.'),
     ('R 面最光亮，所以發射的紅外輻射最多。', 'Face R is the shiniest, so it emits the most infrared radiation.'),
     ('若把立方體放在陽光下，Q 面吸收輻射的速率最快。', 'If the cube were placed in sunlight, face Q would absorb radiation at the highest rate.')], 'A',
    r'四個面接觸同一缸熱水，溫度相同，所以讀數不同只因表面不同。R 的讀數最大，是最佳的發射體；良好的發射體也是良好的吸收體，所以 R 吸收輻射也最快。B：四個面溫度相同；C：光亮的表面是較差的發射體，R 較可能是啞黑色；D：Q 讀數最小，是最差的發射體，也是最差的吸收體。',
    r'All four faces are in contact with the same hot water, so they are at the same temperature and the readings differ only because of the surfaces. R gives the largest reading, so it is the best emitter; a good emitter is also a good absorber, so R absorbs radiation fastest too. B: all faces are at the same temperature. C: shiny surfaces are poor emitters, so R is likely matt black. D: Q gives the smallest reading, so it is the poorest emitter and also the poorest absorber.',
    **tfig([('面', [a for a, b in Lr]), ('讀數 / mV', [b for a, b in Lr])], [('face', [a for a, b in Lr]), ('reading / mV', [b for a, b in Lr])], hw=2.4, cw=1.2)))

cX = [(0, 24), (5, 31), (10, 36.5), (15, 40.5), (20, 43.5), (30, 46.5), (40, 47.6), (50, 48), (60, 48)]
cY = [(0, 24), (5, 26.8), (10, 29), (15, 30.6), (20, 31.8), (30, 33.2), (40, 33.8), (50, 34), (60, 34)]
Q.append(mc(3,
    r'兩個相同的金屬罐 X 和 Y 盛有相同質量的水，一個外表面是啞黑色，另一個是光亮的銀色。兩罐放在陽光下，水溫隨時間的變化如圖所示。下列哪些敘述正確？\\(1) X 是啞黑色的罐。\\(2) 約 50 分鐘後 X 的溫度不再上升，因為它不再吸收太陽輻射。\\(3) 溫度不變時，X 吸收能量的速率等於它散失能量的速率。',
    r'Two identical metal cans X and Y contain equal masses of water. One has a matt black outer surface and the other is shiny silver. Both are placed in sunlight and the graph shows how the water temperatures change with time. Which of the following statements are correct?\\(1) X is the matt black can.\\(2) After about 50 minutes the temperature of X stops rising because X no longer absorbs solar radiation.\\(3) When its temperature is steady, X absorbs energy at the same rate as it loses energy.',
    st('13'), [st('1'), st('23'), st('123')], 'B',
    r'(1) 對：X 升溫較快、最高溫度較高，表示它吸收輻射較快，是啞黑色。(2) 錯：X 仍不斷吸收太陽輻射；溫度愈高散熱愈快，最後散熱速率等於吸收速率，溫度便不變。(3) 對：理由同上。',
    r'(1) Correct: X warms faster and reaches a higher temperature, so it absorbs radiation faster: it is matt black. (2) Wrong: X keeps absorbing solar radiation; as it gets hotter it loses energy faster, until the loss rate equals the absorption rate and the temperature stays steady. (3) Correct, for the same reason.',
    **figs(graph, [('X', cX), ('Y', cY)], 60, 5, 20, 52, 2, u=0.4, xlabel_every=2, ylabel_every=2)))

Q.append(mc(2,
    r'兩支相同的溫度計 X 和 Y 放在一盞亮着的燈泡兩旁相同距離處，X 的玻璃泡塗上黑色，Y 的沒有，如圖所示。開始時兩支溫度計的讀數相同。下列哪一項正確？',
    r'Two identical thermometers X and Y are placed at the same distance on either side of a lit lamp. The bulb of X is painted black and that of Y is not, as shown in the figure. At the start both thermometers give the same reading. Which of the following is correct?',
    ('X 的讀數上升得較快，因為黑色表面是較佳的輻射吸收體', 'The reading of X rises faster, because a black surface is a better absorber of radiation'),
    [('Y 的讀數上升得較快，因為紅外輻射較易穿過沒有塗黑的玻璃', 'The reading of Y rises faster, because infrared radiation passes more easily through unpainted glass'),
     ('兩支溫度計的讀數上升得一樣快，因為它們與燈泡的距離相同', 'Both readings rise at the same rate, because they are at the same distance from the lamp'),
     ('X 的讀數上升得較快，因為黑色表面是較佳的輻射發射體', 'The reading of X rises faster, because a black surface is a better emitter of radiation')], 'A',
    r'兩支溫度計接收的輻射一樣多，但黑色表面吸收得較多，所以 X 升溫較快。B：玻璃會反射部分輻射，沒有塗黑時吸收較少；C：距離相同，但吸收能力不同；D：黑色表面確是較佳發射體，但發射多只會令它散熱較快，不是讀數上升較快的原因。',
    r'Both thermometers receive the same radiation, but the black surface absorbs more, so X warms faster. B: the glass reflects some radiation, so the unpainted bulb absorbs less. C: same distance, but different absorbing ability. D: black is indeed a better emitter, but emitting more would make it lose energy faster; that is not why its reading rises faster.',
    **figs(lampside, 'xy')))

Q.append(mc(2,
    r'一個暖氣片原本是光亮的銀色平板。下列哪些改變會令它以輻射把能量傳給房間的速率增加（暖氣片的溫度保持不變）？\\(1) 把表面漆成啞黑色\\(2) 加裝金屬散熱片，增加表面面積\\(3) 把表面打磨得更光亮',
    r'A radiator is originally a flat shiny silver panel. Which of the following changes would increase the rate at which it transfers energy to the room by radiation (the radiator temperature is kept unchanged)?\\(1) painting the surface matt black\\(2) adding metal fins to increase the surface area\\(3) polishing the surface to make it shinier',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 對：啞黑色表面是較佳的發射體。(2) 對：表面面積愈大，發射輻射的速率愈高。(3) 錯：表面愈光亮，發射輻射愈差。',
    r'(1) Correct: a matt black surface is a better emitter. (2) Correct: a larger surface area emits radiation at a higher rate. (3) Wrong: a shinier surface is a poorer emitter.'))

Q.append(mc(3,
    r'太空人在太空站外工作。太空衣向着太陽的一面可以變得很熱，背着太陽的一面卻可以變得很冷。下列哪一項是最佳的解釋？',
    r'An astronaut works outside a space station. The side of the spacesuit facing the Sun can become very hot, while the side facing away can become very cold. Which of the following is the best explanation?',
    ('太空中沒有空氣，太空衣不能以傳導或對流與四周交換熱，只能以輻射吸收和散失能量；向陽面吸收大量太陽輻射，背陽面只向太空發射輻射', 'There is no air in space, so the suit cannot exchange energy with its surroundings by conduction or convection, only by radiation; the sunlit side absorbs a lot of solar radiation, while the other side only emits radiation into space'),
    [('太空的溫度很低，所以熱只會由太空傳入太空衣', 'Space is very cold, so energy only flows from space into the suit'),
     ('太陽輻射在太空中要靠對流傳播，所以只到達向陽面', 'Solar radiation needs convection to travel in space, so it only reaches the sunlit side'),
     ('太空衣背陽的一面反射了所有紅外輻射', 'The side of the suit facing away from the Sun reflects all infrared radiation')], 'D',
    r'真空中沒有介質，沒有傳導和對流令溫度變得平均；能量只靠輻射進出。向陽面吸收太陽輻射而升溫，背陽面沒有輻射照射，只不斷向太空發射而降溫。A：熱由高溫流向低溫，不會由冷的太空流入；B：輻射不需要介質；C：反射輻射不會令該面變冷。',
    r'In a vacuum there is no medium, so no conduction or convection evens out the temperatures; energy enters and leaves only by radiation. The sunlit side absorbs solar radiation and heats up, while the shaded side receives almost none and keeps emitting into space, so it cools. A: energy flows from hot to cold, not from cold space. B: radiation needs no medium. C: reflecting radiation would not make that side cold.'))

# ---------- rad SQ ----------
kX = math.log(65 / 35.4) / 20
kY = math.log(65 / 51.6) / 20
tc = [0, 5, 10, 15, 20]
vX = ['%.1f' % (25 + 65 * math.exp(-kX * t)) for t in tc]
vY = ['%.1f' % (25 + 65 * math.exp(-kY * t)) for t in tc]
dX, dY = float(vX[0]) - float(vX[-1]), float(vY[0]) - float(vY[-1])
Q.append(sq(2,
    r'兩個相同的金屬罐 X 和 Y，X 的外表面是啞黑色，Y 的是光亮的銀色。兩罐各盛 200 g、90 °C 的熱水，蓋上相同的蓋，並排放在同一房間（25 °C）的木板上。每 5 分鐘記錄一次水溫，結果如下表。',
    r'Two identical metal cans X and Y: X has a matt black outer surface and Y is shiny silver. Each contains 200 g of hot water at 90 °C, has an identical lid, and they stand side by side on a wooden board in the same room (25 °C). The water temperatures are recorded every 5 minutes, as shown in the table.',
    [P(2, 2, r'求兩罐在首 20 分鐘內的溫度下降。', r'Find the temperature drop of each can in the first 20 minutes.',
       r'X：$%s-%s=%s$ °C \quad 1\\Y：$%s-%s=%s$ °C \quad 1' % (vX[0], vX[-1], '%.1f' % dX, vY[0], vY[-1], '%.1f' % dY),
       r'X: $%s-%s=%s$ °C \quad 1\\Y: $%s-%s=%s$ °C \quad 1' % (vX[0], vX[-1], '%.1f' % dX, vY[0], vY[-1], '%.1f' % dY), '1+1'),
     P(2, 2, r'哪一個罐以輻射散失熱較快？解釋。', r'Which can loses energy by radiation faster? Explain.',
       r'X \quad 1\\啞黑色表面是較佳的輻射發射體 \quad 1', r'X \quad 1\\A matt black surface is a better emitter of radiation \quad 1', '1+1'),
     P(2, 2, r'寫出兩個要保持相同的因素，使比較公平。', r'State two factors that must be kept the same to make the comparison fair.',
       r'任何兩項：水的質量、水的初溫、罐的大小和物料、蓋、放置位置 \quad 1+1', r'Any two: mass of water, initial water temperature, size and material of the cans, lids, position \quad 1+1', '1+1'),
     P(1, 2, r'為何兩罐的溫度都下降得愈來愈慢？', r'Why do the temperatures of both cans fall more and more slowly?',
       r'水與房間的溫度差減小，散失熱的速率減小 \quad 1', r'The temperature difference between the water and the room decreases, so the rate of energy loss decreases \quad 1', '1')],
    **tfig([('時間 / min', [str(x) for x in tc]), ('X 的水溫 / °C', vX), ('Y 的水溫 / °C', vY)],
           [('time / min', [str(x) for x in tc]), ('X / °C', vX), ('Y / °C', vY)], hw=2.8, cw=1.2)))

Q.append(sq(1,
    r'晚上露營時，一名學生坐在營火旁邊，面向營火。',
    r'At a campsite at night, a student sits beside a campfire, facing it.',
    [P(1, 1, r'能量主要以哪種方式由營火到達他的臉？', r'By which process does energy mainly reach his face from the fire?',
       r'輻射 \quad 1', r'Radiation \quad 1', '1'),
     P(2, 2, r'他感到臉很暖，但背部很冷。解釋。', r'His face feels warm but his back feels cold. Explain.',
       r'輻射沿直線傳播，只到達面向營火的一面 \quad 1\\背部被身體擋住，接收不到營火的輻射，並不斷向寒冷的四周散熱 \quad 1',
       r'Radiation travels in straight lines and only reaches the side facing the fire \quad 1\\His back is shielded by his body, receives no radiation from the fire and keeps losing energy to the cold surroundings \quad 1', '1+1'),
     P(2, 2, r'他把手伸到營火正上方，比放在營火旁邊相同距離處熱得多。解釋。', r'When he holds his hand directly above the fire, it feels much hotter than at the same distance beside the fire. Explain.',
       r'正上方除了接收輻射外，還有受熱上升的熱空氣（對流） \quad 1\\手同時經兩種方式得到能量 \quad 1',
       r'Above the fire the hand receives radiation and also the rising hot air (convection) \quad 1\\so it gains energy in two ways \quad 1', '1+1')]))

LS = [('啞黑色', 'matt black', '8.4'), ('光亮的黑色', 'shiny black', '6.9'), ('啞白色', 'matt white', '6.1'), ('光亮的銀色', 'shiny silver', '1.2')]
Q.append(sq(2,
    r'一名學生用萊斯利立方體比較不同表面發射紅外輻射的能力。立方體四個豎直的面分別是啞黑色、光亮的黑色、啞白色和光亮的銀色，內盛熱水。他把紅外線探測器放在離每個面 5.0 cm 處，記錄讀數如下表。讀數愈大，表示探測器接收紅外輻射愈快。',
    r"A student uses a Leslie cube to compare how well different surfaces emit infrared radiation. Its four vertical faces are matt black, shiny black, matt white and shiny silver, and it is filled with hot water. He places an infrared detector 5.0 cm from each face in turn and records the readings in the table. A larger reading means the detector receives infrared radiation faster.",
    [P(2, 2, r'哪一個表面是最佳的輻射發射體？哪一個最差？', r'Which surface is the best emitter of radiation? Which is the poorest?',
       r'最佳：啞黑色 \quad 1\\最差：光亮的銀色 \quad 1', r'Best: matt black \quad 1\\Poorest: shiny silver \quad 1', '1+1'),
     P(1, 2, r'為何每次都要把探測器放在離面相同的距離？', r'Why must the detector be placed at the same distance from each face?',
       r'距離會影響探測器接收的輻射（距離愈近讀數愈大），保持距離相同才是公平比較 \quad 1', r'Distance affects how much radiation the detector receives (closer gives a larger reading), so it must be kept the same for a fair test \quad 1', '1'),
     P(1, 1, r'為何可以肯定四個面的溫度相同？', r'Why can we be sure that the four faces are at the same temperature?',
       r'四個面都由立方體內同一份熱水加熱 \quad 1', r'All four faces are heated by the same hot water inside the cube \quad 1', '1'),
     P(2, 2, r'學生把熱水換成溫度更高的水，再量度啞黑色面。預測讀數的改變，並解釋。', r'The student replaces the hot water with hotter water and measures the matt black face again. Predict the change in the reading and explain.',
       r'讀數增大 \quad 1\\表面溫度愈高，發射紅外輻射的速率愈高 \quad 1', r'The reading increases \quad 1\\The hotter the surface, the faster it emits infrared radiation \quad 1', '1+1')],
    **tfig([('表面', [a for a, b, c in LS]), ('讀數 / mV', [c for a, b, c in LS])],
           [('surface', [b for a, b, c in LS]), ('reading / mV', [c for a, b, c in LS])], hw=2.4, cw=2.1)))

Q.append(sq(2,
    r'兩間相同的模型屋放在陽光下，屋 A 的屋頂漆成白色，屋 B 的屋頂漆成黑色。一名學生在中午及午夜量度屋內的空氣溫度，結果如下表。',
    r'Two identical model houses are placed in the sun. House A has a white roof and house B has a black roof. A student measures the air temperature inside each house at noon and at midnight. The results are shown in the table.',
    [P(2, 2, r'解釋為何中午時屋 B 較熱。', r'Explain why house B is hotter at noon.',
       r'黑色屋頂是較佳的輻射吸收體，吸收太陽輻射較快 \quad 1\\白色屋頂反射大部分太陽輻射 \quad 1',
       r'The black roof is a better absorber and absorbs solar radiation faster \quad 1\\The white roof reflects most of the solar radiation \quad 1', '1+1'),
     P(2, 2, r'由中午至午夜，哪一間屋的溫度下降得較多？以輻射解釋。', r'From noon to midnight, which house has the larger temperature drop? Explain in terms of radiation.',
       r'屋 B（下降 16 °C，屋 A 只下降 7 °C） \quad 1\\黑色表面也是較佳的輻射發射體，晚上散熱較快 \quad 1',
       r'House B (a drop of 16 °C, compared with 7 °C for A) \quad 1\\A black surface is also a better emitter, so it loses energy faster at night \quad 1', '1+1'),
     P(1, 2, r'香港夏天炎熱。建議屋頂應漆成甚麼顏色，並說明原因。', r'Summers in Hong Kong are hot. Suggest a colour for roofs and give a reason.',
       r'白色（或淺色），以反射太陽輻射，減少日間吸收的能量 \quad 1', r'White (or a light colour), to reflect solar radiation and absorb less energy in the daytime \quad 1', '1')],
    **tfig([('', ['屋 A（白色）', '屋 B（黑色）']), ('中午 / °C', ['31', '39']), ('午夜 / °C', ['24', '23'])],
           [('', ['A (white)', 'B (black)']), ('noon / °C', ['31', '39']), ('midnight / °C', ['24', '23'])], hw=2.2, cw=2.4)))

gX = [(0, 22), (4, 30), (8, 36), (12, 40.5), (16, 44), (20, 46.5), (28, 49), (40, 50)]
gY = [(0, 22), (4, 25.5), (8, 28.5), (12, 30.8), (16, 32.5), (20, 33.7), (28, 35.2), (40, 36)]
rate5 = (36 - 22) / 8
Q.append(sq(3,
    r'兩個相同的金屬罐 X 和 Y 盛有相同質量的水，一個外表面是啞黑色，另一個是光亮的銀色。一盞燈放在兩罐之間，與兩罐的距離相同。下圖顯示兩罐的水溫隨時間的變化。',
    r'Two identical metal cans X and Y contain equal masses of water. One has a matt black outer surface and the other is shiny silver. A lamp is placed midway between them. The graph shows how the water temperatures change with time.',
    [P(2, 2, r'哪一條曲線屬於啞黑色的罐？解釋。', r'Which curve is for the matt black can? Explain.',
       r'X \quad 1\\啞黑色表面吸收輻射較快，所以升溫較快 \quad 1', r'X \quad 1\\A matt black surface absorbs radiation faster, so it warms up faster \quad 1', '1+1'),
     P(2, 2, r'利用線圖，求罐 X 的水在首 8 分鐘內的平均升溫率。', r'Using the graph, find the average rate of temperature rise of the water in X in the first 8 minutes.',
       r'$\dfrac{36-22}{8}$ \quad 1M\\$=%s$ °C min$^{-1}$ \quad 1A' % sf(rate5, 3), r'$\dfrac{36-22}{8}$ \quad 1M\\$=%s$ °C min$^{-1}$ \quad 1A' % sf(rate5, 3), '1M+1A'),
     P(2, 3, r'解釋為何兩罐的溫度最終都保持不變。', r'Explain why the temperatures of both cans finally stay constant.',
       r'罐的溫度上升，散失熱的速率增加 \quad 1\\當散失能量的速率等於吸收能量的速率時，溫度不變 \quad 1',
       r'As a can warms up, it loses energy at a greater rate \quad 1\\When the rate of energy loss equals the rate of energy absorbed, the temperature stays constant \quad 1', '1+1'),
     P(1, 1, r'若把燈移近兩罐，預測 X 的最終溫度怎樣改變。', r'If the lamp is moved closer to the cans, predict how the final temperature of X changes.',
       r'較高 \quad 1', r'It becomes higher \quad 1', '1')],
    **figs(graph, [('X', gX), ('Y', gY)], 40, 2, 20, 52, 2, u=0.4, xlabel_every=2, ylabel_every=2)))

Q.append(sq(2,
    r'兩支相同的溫度計 P 和 Q 放在一盞亮着的鎢絲燈泡附近：P 在燈泡正上方，Q 在燈泡旁邊，如圖所示。兩者的玻璃泡與燈泡的距離相同。',
    r'Two identical thermometers P and Q are placed near a lit filament lamp: P directly above the lamp and Q beside it, as shown in the figure. Their bulbs are at the same distance from the lamp.',
    [P(1, 1, r'哪一支溫度計的讀數上升得較快？', r'Which thermometer reading rises faster?', r'P \quad 1', r'P \quad 1', '1'),
     P(2, 2, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'兩支溫度計都接收到燈泡的輻射 \quad 1\\P 還受到燈泡上方上升的熱空氣加熱（對流） \quad 1',
       r'Both thermometers receive radiation from the lamp \quad 1\\P is also heated by the hot air rising above the lamp (convection) \quad 1', '1+1'),
     P(1, 1, r'能量主要以哪種方式到達 Q？', r'By which process does energy mainly reach Q?', r'輻射 \quad 1', r'Radiation \quad 1', '1'),
     P(1, 2, r'把燈泡換成一盞亮度相同的 LED 燈後，Q 的讀數上升得慢得多。這顯示 LED 燈與鎢絲燈泡有甚麼分別？', r'When the lamp is replaced by an LED lamp of the same brightness, the reading of Q rises much more slowly. What does this show about the LED lamp compared with the filament lamp?',
       r'LED 燈發射的紅外輻射少得多 \quad 1', r'The LED lamp emits much less infrared radiation \quad 1', '1')],
    **figs(lampside, 'pq')))

Q.append(sq(1,
    r'一盞小燈泡和一支溫度計放在一個玻璃鐘罩內，鐘罩連接真空泵，如圖所示。把鐘罩內的空氣抽走，然後亮起燈泡。',
    r'A small lamp and a thermometer are placed inside a glass bell jar connected to a vacuum pump, as shown in the figure. The air is pumped out of the jar and then the lamp is switched on.',
    [P(1, 1, r'溫度計的讀數會不會上升？', r'Will the thermometer reading rise?', r'會 \quad 1', r'Yes \quad 1', '1'),
     P(2, 2, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'輻射不需要介質 \quad 1\\燈泡發射的紅外輻射可穿過真空到達溫度計 \quad 1', r'Radiation does not need a medium \quad 1\\Infrared radiation from the lamp travels through the vacuum to the thermometer \quad 1', '1+1'),
     P(2, 2, r'鐘罩抽成真空後，哪兩種熱傳遞方式不能把能量由燈泡傳到溫度計？', r'With the jar evacuated, which two processes of heat transfer cannot carry energy from the lamp to the thermometer?',
       r'傳導 \quad 1\\對流 \quad 1', r'Conduction \quad 1\\Convection \quad 1', '1+1')],
    **figs(belljar)))

Q.append(sq(3,
    r'太空站上的儀器和太空人不斷產生熱。太空站裝有大型散熱板，把多餘的能量排到太空。',
    r'The equipment and astronauts on a space station keep producing heat. The station has large radiator panels to get rid of the extra energy into space.',
    [P(2, 2, r'為何太空站只能以輻射把能量排到太空？', r'Why can the space station get rid of energy into space only by radiation?',
       r'太空是真空，沒有介質 \quad 1\\傳導和對流都需要介質 \quad 1', r'Space is a vacuum with no medium \quad 1\\Conduction and convection both need a medium \quad 1', '1+1'),
     P(2, 2, r'散熱板向着太空的表面應是啞黑色還是光亮的？解釋。', r'Should the surface of the panels facing space be matt black or shiny? Explain.',
       r'啞黑色 \quad 1\\啞黑色表面是較佳的輻射發射體 \quad 1', r'Matt black \quad 1\\A matt black surface is a better emitter of radiation \quad 1', '1+1'),
     P(1, 1, r'為何散熱板的面積要很大？', r'Why must the panels have a large area?',
       r'表面面積愈大，發射輻射的速率愈高 \quad 1', r'The larger the surface area, the higher the rate of emission of radiation \quad 1', '1'),
     P(1, 2, r'散熱板應盡量避免受陽光直射。解釋。', r'The panels should avoid direct sunlight as far as possible. Explain.',
       r'暗黑表面也會吸收大量太陽輻射，令散熱板升溫，不能有效排走能量 \quad 1', r'A dark surface would also absorb a lot of solar radiation, heating the panels so that they cannot get rid of energy effectively \quad 1', '1')]))

Q.append(sq(1,
    r'一名學生把兩塊相同的冰分別放在兩隻相同的金屬碟上，碟 A 塗上啞黑色，碟 B 是光亮的銀色。兩隻碟並排放在陽光下。',
    r'A student puts two identical pieces of ice on two identical metal dishes. Dish A is painted matt black and dish B is shiny silver. The dishes are placed side by side in sunlight.',
    [P(1, 1, r'哪一塊冰會較快熔化？', r'Which piece of ice melts faster?', r'碟 A 上的冰 \quad 1', r'The ice on dish A \quad 1', '1'),
     P(2, 2, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'啞黑色表面吸收太陽輻射較快 \quad 1\\碟 A 較快變熱，以傳導把較多熱傳給冰 \quad 1', r'The matt black surface absorbs solar radiation faster \quad 1\\Dish A warms up faster and conducts more energy to the ice \quad 1', '1+1'),
     P(1, 1, r'寫出一個使實驗公平的做法。', r'State one way to make the experiment fair.',
       r'兩碟同時放在同一處陽光下（或冰塊的質量和初溫相同） \quad 1', r'Put both dishes in the same sunny place at the same time (or use ice of the same mass and initial temperature) \quad 1', '1')]))

Q.append(sq(2,
    r'養雞場用一盞發熱燈（主要發射紅外線）吊在小雞上方，燈罩的內面是光亮的金屬，如圖所示。',
    r'On a chicken farm, a heat lamp (which mainly emits infrared) hangs above some chicks. The inside of the lampshade is shiny metal, as shown in the figure.',
    [P(1, 1, r'能量主要以哪種方式由燈傳到小雞？', r'By which process is energy mainly transferred from the lamp to the chicks?', r'輻射 \quad 1', r'Radiation \quad 1', '1'),
     P(2, 2, r'為何燈罩的內面是光亮的？', r'Why is the inside of the lampshade shiny?',
       r'光亮表面反射紅外輻射 \quad 1\\把向上和向旁射的輻射反射向下到小雞 \quad 1', r'A shiny surface reflects infrared radiation \quad 1\\so radiation going upwards and sideways is reflected down to the chicks \quad 1', '1+1'),
     P(2, 2, r'燈附近的空氣也會變熱。這些熱空氣能否有效地幫助小雞取暖？解釋。', r'The air near the lamp is also heated. Can this hot air help to keep the chicks warm effectively? Explain.',
       r'不能 \quad 1\\熱空氣密度較小，向上升，離開下方的小雞 \quad 1', r'No \quad 1\\The hot air is less dense and rises, away from the chicks below \quad 1', '1+1'),
     P(1, 2, r'小雞離燈愈遠，感到愈不暖。解釋。', r'The farther a chick is from the lamp, the less warm it feels. Explain.',
       r'輻射向外散開，距離愈遠，小雞接收輻射的速率愈低 \quad 1', r'The radiation spreads out, so the farther away, the lower the rate at which a chick receives it \quad 1', '1')],
    **figs(heatlamp)))

# ---------- rad S ----------
A1_, I1_, h1_ = 2.2, 650, 3.0
t1_ = h1_ * 3600
P1_ = A1_ * I1_
E1_ = P1_ * t1_
Q.append(s(1, 2, 3,
    r'一間學校的天台上有一塊面積為 %s m$^2$ 的太陽能吸熱板，每 1 m$^2$ 接收的太陽輻射功率為 %d W。求吸熱板在 %s 小時內接收的太陽能。' % (sf(A1_, 2), I1_, sf(h1_, 2)),
    r'A solar collector panel of area %s m$^2$ is on the roof of a school, and each 1 m$^2$ receives solar radiation at %d W. Find the solar energy received by the panel in %s hours.' % (sf(A1_, 2), I1_, sf(h1_, 2)),
    r'$P=%s\times%d=%s$ W \quad 1M\\$E=Pt=%s\times(%s\times3600)=%s$ J \quad 1A' % (sf(A1_, 2), I1_, g(P1_), g(P1_), sf(h1_, 2), sci(E1_, 3)),
    r'$P=%s\times%d=%s$ W \quad 1M\\$E=Pt=%s\times(%s\times3600)=%s$ J \quad 1A' % (sf(A1_, 2), I1_, g(P1_), g(P1_), sf(h1_, 2), sci(E1_, 3))))

E2_ = 250 * 15 * 60
Q.append(s(1, 2, 3,
    r'餐廳一盞 250 W 的紅外線保溫燈開了 15 分鐘，燈發出的能量中有 40\% 到達燈下的食物。求到達食物的能量，以 kJ 表示。',
    r'A 250 W infrared warming lamp in a restaurant is switched on for 15 minutes, and 40\% of the energy it gives out reaches the food below it. Find the energy reaching the food, in kJ.',
    r'$E=Pt=250\times(15\times60)=%s$ J \quad 1M\\到達食物：$0.40\times%s=%s$ J $=%s$ kJ \quad 1A' % (g(E2_), g(E2_), g(0.4 * E2_), g(0.4 * E2_ / 1000)),
    r'$E=Pt=250\times(15\times60)=%s$ J \quad 1M\\Reaching the food: $0.40\times%s=%s$ J $=%s$ kJ \quad 1A' % (g(E2_), g(E2_), g(0.4 * E2_), g(0.4 * E2_ / 1000))))

rb, rs, Pb = 6.0, 0.75, 0.60
Ps = Pb * rs / rb
Q.append(s(1, 2, 3,
    r'用萊斯利立方體實驗時，紅外線探測器的讀數與它接收紅外輻射的速率成正比。探測器在啞黑色面前的讀數是 6.0 mV，在光亮的銀色面前（距離相同）的讀數是 0.75 mV。若探測器每秒從啞黑色面接收 0.60 J 的能量，它每秒從光亮的銀色面接收多少能量？',
    r'In a Leslie cube experiment, the reading of an infrared detector is directly proportional to the rate at which it receives infrared radiation. The reading is 6.0 mV in front of the matt black face and 0.75 mV in front of the shiny silver face (at the same distance). If the detector receives 0.60 J per second from the matt black face, how much energy per second does it receive from the shiny silver face?',
    r'$\dfrac{P_s}{0.60}=\dfrac{0.75}{6.0}$ \quad 1M\\$P_s=%s$ J s$^{-1}$（W） \quad 1A' % sf(Ps, 2),
    r'$\dfrac{P_s}{0.60}=\dfrac{0.75}{6.0}$ \quad 1M\\$P_s=%s$ J s$^{-1}$ (W) \quad 1A' % sf(Ps, 2)))

m4_, dT4_, t4_ = 0.30, 6.0, 10 * 60
k4_ = m4_ * 4200
P4_ = k4_ * dT4_ / t4_
Q.append(s(2, 2, 3,
    r'一個啞黑色的罐盛有水，罐內的水溫度每上升 1 °C 需要 1260 J 能量。罐放在陽光下 10 分鐘後，水溫上升了 6.0 °C。不計熱散失，並假設只有水吸收能量，求水吸收太陽輻射的平均功率。',
    r'A matt black can contains some water, which needs 1260 J of energy for each 1 °C rise in temperature. After 10 minutes in sunlight, the water temperature has risen by 6.0 °C. Ignoring energy losses and assuming that only the water absorbs the energy, find the average rate at which the water absorbs solar radiation.',
    r'$E=1260\times6.0=%s$ J \quad 1M\\$P=\dfrac{E}{t}=\dfrac{%s}{600}=%s$ W \quad 1A' % (g(k4_ * dT4_), g(k4_ * dT4_), sf(P4_, 3)),
    r'$E=1260\times6.0=%s$ J \quad 1M\\$P=\dfrac{E}{t}=\dfrac{%s}{600}=%s$ W \quad 1A' % (g(k4_ * dT4_), g(k4_ * dT4_), sf(P4_, 3))))

Pin5, f5 = 650, 0.85
Pr5 = Pin5 * f5
E5_ = Pr5 * 30 * 60
Q.append(s(2, 2, 3,
    r'一塊光亮的遮陽板放在汽車擋風玻璃後面，照射到遮陽板的太陽輻射功率為 650 W，其中 85\% 被反射。求遮陽板在 30 分鐘內反射的能量。',
    r'A shiny sunshade is placed behind the windscreen of a car. Solar radiation falls on the sunshade at 650 W, and 85\% of it is reflected. Find the energy reflected by the sunshade in 30 minutes.',
    r'反射的功率 $=0.85\times650=%s$ W \quad 1M\\$E=%s\times(30\times60)=%s$ J \quad 1A' % (sf(Pr5, 4), sf(Pr5, 4), sci(E5_, 3)),
    r'Power reflected $=0.85\times650=%s$ W \quad 1M\\$E=%s\times(30\times60)=%s$ J \quad 1A' % (sf(Pr5, 4), sf(Pr5, 4), sci(E5_, 3))))

A6_, e6, a6 = 1.8, 500, 450
Pn6 = A6_ * (e6 - a6)
E6_ = Pn6 * 3600
Q.append(s(2, 3, 4,
    r'一個人的皮膚表面面積為 1.8 m$^2$。在某房間內，每 1 m$^2$ 皮膚以 500 W 的功率發射紅外輻射，同時以 450 W 的功率吸收四周物件發射的紅外輻射。求此人以輻射淨散失能量的功率，以及在 1 小時內以輻射淨散失的能量。',
    r'The skin surface area of a person is 1.8 m$^2$. In a certain room, each 1 m$^2$ of skin emits infrared radiation at 500 W and at the same time absorbs infrared radiation from the surroundings at 450 W. Find the net rate at which the person loses energy by radiation, and the net energy lost by radiation in 1 hour.',
    r'淨功率 $=1.8\times(500-450)$ \quad 1M\\$=%s$ W \quad 1A\\$E=%s\times3600=%s$ J \quad 1A' % (g(Pn6), g(Pn6), sci(E6_, 3)),
    r'Net power $=1.8\times(500-450)$ \quad 1M\\$=%s$ W \quad 1A\\$E=%s\times3600=%s$ J \quad 1A' % (g(Pn6), g(Pn6), sci(E6_, 3))))

I7, A7, f7, m7, t7 = 1000, 0.50, 0.90, 2.0, 15 * 60
P7 = I7 * A7 * f7
k7 = m7 * 4200
assert k7 == 8400
dT7 = P7 * t7 / k7
Q.append(s(3, 3, 4,
    r'一塊面積 0.50 m$^2$ 的啞黑色吸熱板吸收照射到它的太陽輻射的 90\%，太陽輻射的強度為每 1 m$^2$ 1000 W。吸熱板吸收的能量全部用來加熱一些水，這些水溫度每上升 1 °C 需要 8400 J 能量。不計熱散失，求 15 分鐘內水溫的上升。',
    r'A matt black collector plate of area 0.50 m$^2$ absorbs 90\% of the solar radiation falling on it. The solar radiation is 1000 W per 1 m$^2$. All the energy absorbed is used to heat some water, which needs 8400 J of energy for each 1 °C rise in temperature. Ignoring energy losses, find the rise in water temperature in 15 minutes.',
    r'$P=0.90\times1000\times0.50=%s$ W \quad 1M\\$E=Pt=%s\times900=%s$ J \quad 1M\\溫度上升 $=\dfrac{%s}{8400}=%s$ °C \quad 1A' % (g(P7), g(P7), sci(P7 * t7, 3), sci(P7 * t7, 3), sf(dT7, 3)),
    r'$P=0.90\times1000\times0.50=%s$ W \quad 1M\\$E=Pt=%s\times900=%s$ J \quad 1M\\Temperature rise $=\dfrac{%s}{8400}=%s$ °C \quad 1A' % (g(P7), g(P7), sci(P7 * t7, 3), sci(P7 * t7, 3), sf(dT7, 3))))

k8 = 1050
rB = 15 * 60 / k8
rS = 6.0 * 60 / k8
Q.append(s(3, 3, 4,
    r'兩個相同的罐各盛相同質量、80 °C 的水，每罐水的溫度每下降 1 °C 便放出 1050 J 能量。一個外表面是啞黑色，另一個是光亮的銀色。開始時，啞黑色的罐散失熱的速率為 15 W，光亮的罐為 6.0 W。求兩罐開始時的降溫率，以 °C min$^{-1}$ 表示。',
    r'Two identical cans each contain the same mass of water at 80 °C; the water in each can releases 1050 J of energy for every 1 °C fall in temperature. One has a matt black outer surface and the other is shiny silver. At the start, the matt black can loses energy at 15 W and the shiny can at 6.0 W. Find the initial rate of fall of temperature of each can, in °C min$^{-1}$.',
    r'啞黑色的罐每分鐘散失 $15\times60=900$ J \quad 1M\\啞黑色：$\dfrac{900}{1050}=%s$ °C min$^{-1}$ \quad 1A\\光亮：$\dfrac{6.0\times60}{1050}=%s$ °C min$^{-1}$ \quad 1A' % (sf(rB, 3), sf(rS, 3)),
    r'Energy lost per minute by the matt black can $=15\times60=900$ J \quad 1M\\Matt black: $\dfrac{900}{1050}=%s$ °C min$^{-1}$ \quad 1A\\Shiny: $\dfrac{6.0\times60}{1050}=%s$ °C min$^{-1}$ \quad 1A' % (sf(rB, 3), sf(rS, 3))))

# =====================================================================
# 應用 app
# =====================================================================
T = 'app'

Q.append(mc(1,
    r'電腦的中央處理器（CPU）上裝有一個鋁製的散熱器，散熱器上有很多薄片（散熱片）。下列哪一項正確解釋這個設計？',
    r"An aluminium heat sink with many thin fins is fitted on a computer's central processing unit (CPU). Which of the following correctly explains this design?",
    ('鋁是良導體，把熱由 CPU 傳走；散熱片增加表面面積，令熱較快傳到空氣中', 'Aluminium is a good conductor that carries energy away from the CPU; the fins increase the surface area so that energy passes to the air faster'),
    [('鋁是不良導體，防止熱傳到電腦外殼', 'Aluminium is a poor conductor that stops energy reaching the computer case'),
     ('散熱片減少與空氣接觸的面積，減少對流', 'The fins reduce the area in contact with air, reducing convection'),
     ('散熱片把 CPU 發出的熱反射回 CPU', 'The fins reflect the energy from the CPU back to it')], 'A',
    r'散熱器要把熱盡快帶走：鋁是良導體，熱迅速由 CPU 傳到散熱片；散熱片令表面面積大增，經對流和輻射散熱較快。B：鋁是良導體；C：散熱片是增加而不是減少表面面積；D：反射回 CPU 會令它更熱。',
    r'A heat sink must remove energy quickly: aluminium is a good conductor, so energy flows quickly from the CPU to the fins, and the fins greatly increase the surface area for losing energy by convection and radiation. B: aluminium is a good conductor. C: the fins increase, not reduce, the surface area. D: reflecting energy back would make the CPU hotter.'))

Q.append(mc(1,
    r'北極的因紐特人用雪磚建造冰屋，屋內可以比屋外暖得多。雪能夠保暖，主要是因為',
    r'Inuit people in the Arctic build igloos from blocks of snow, and it can be much warmer inside than outside. Snow keeps the igloo warm mainly because',
    ('雪中困住了大量空氣，空氣是熱的不良導體', 'snow traps a lot of air, and air is a poor conductor of heat'),
    [('雪是白色的，能吸收大量太陽輻射', 'snow is white and absorbs a lot of solar radiation'),
     ('雪的溫度比屋外的空氣高', 'snow is warmer than the air outside'),
     ('雪以對流把熱傳入屋內', 'snow transfers energy into the igloo by convection')], 'B',
    r'雪由很多冰晶組成，冰晶之間困住了大量不能流動的空氣，空氣是不良導體，所以雪牆大大減少屋內的熱以傳導散失。A：白色表面反射大部分太陽輻射；C：與溫度無關，是雪牆傳熱很慢；D：雪是固體，不會有對流。',
    r'Snow is made of ice crystals with a lot of trapped, still air between them. Air is a poor conductor, so the snow walls greatly reduce energy loss by conduction. A: white surfaces reflect most solar radiation. C: the point is that the walls conduct slowly, not their temperature. D: snow is a solid, so there is no convection in it.'))

Q.append(mc(2,
    r'冬天，玻璃溫室內的溫度比室外高。下列哪些是原因？\\(1) 陽光可以穿過玻璃，被泥土和植物吸收。\\(2) 泥土和植物發射的紅外輻射大部分被玻璃阻擋，不能直接離開溫室。\\(3) 溫室是封閉的，受熱的空氣不能以對流離開溫室。',
    r'In winter, the temperature inside a glass greenhouse is higher than outside. Which of the following are reasons?\\(1) Sunlight passes through the glass and is absorbed by the soil and plants.\\(2) Most of the infrared radiation emitted by the soil and plants is blocked by the glass and cannot leave the greenhouse directly.\\(3) The greenhouse is closed, so heated air cannot leave it by convection.',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'(1) 陽光（主要是可見光）可穿過玻璃，被泥土和植物吸收而升溫。(2) 溫度較低的泥土和植物主要發射紅外輻射，大部分被玻璃吸收而不能直接穿出。(3) 封閉的溫室令受熱的空氣不能流走。三項都是原因。',
    r'(1) Sunlight (mainly visible light) passes through the glass and is absorbed by the soil and plants, which warm up. (2) The cooler soil and plants emit mainly infrared, most of which is absorbed by the glass and cannot pass straight out. (3) Being closed, the greenhouse stops the warm air flowing away. All three are reasons.'))

Q.append(mc(2,
    r'夏天，一輛關上車窗的汽車停在陽光下，車廂內的溫度可以比車外高很多。下列哪一項是最佳的解釋？',
    r'In summer, a car with its windows closed is parked in the sun, and the temperature inside can become much higher than outside. Which of the following is the best explanation?',
    ('陽光穿過車窗被車內物件吸收；物件發射的紅外輻射大部分不能穿過玻璃，而且熱空氣被困在車內，不能以對流散失', 'Sunlight passes through the windows and is absorbed by objects inside; most of the infrared they emit cannot pass through the glass, and the hot air is trapped and cannot escape by convection'),
    [('車身金屬以傳導把熱傳入車廂，而車內空氣是良導體', 'The metal body conducts energy into the car, and the air inside is a good conductor'),
     ('陽光只把車內的空氣加熱，車內物件不受影響', 'Sunlight heats only the air inside; the objects inside are not affected'),
     ('車窗玻璃把車外的熱空氣以對流吸入車內', 'The window glass draws hot air from outside into the car by convection')], 'D',
    r'這是溫室效應：陽光穿過玻璃，被座椅等吸收；溫度較低的物件發射紅外輻射，大部分被玻璃阻擋；關窗令熱空氣不能流走。A：空氣是不良導體；B：主要是物件吸收陽光，再加熱空氣；C：關窗時車外空氣不能流入。',
    r'This is the greenhouse effect: sunlight passes through the glass and is absorbed by the seats and other objects; the cooler objects emit infrared, most of which the glass blocks; closed windows stop the hot air escaping. A: air is a poor conductor. B: mainly the objects absorb sunlight and then heat the air. C: with the windows closed, outside air cannot get in.'))

Q.append(mc(3,
    r'雙層玻璃窗兩塊玻璃之間的空氣層通常只有約 1–2 cm 厚。若空氣層太厚（例如 10 cm），隔熱效果反而會變差。主要原因是',
    r'The air gap between the two panes of a double-glazed window is usually only about 1–2 cm thick. If the gap is too wide (say 10 cm), the insulation actually becomes poorer. The main reason is that',
    ('空氣層太厚時，空氣可以在空氣層內形成對流，把熱由暖的玻璃帶到冷的玻璃', 'in a wide gap, convection currents can form in the air, carrying energy from the warm pane to the cold pane'),
    [('空氣層愈厚，空氣愈能傳導熱', 'the thicker the air layer, the better it conducts heat'),
     ('空氣層太厚時，玻璃反射的紅外輻射較少', 'with a wide gap, the glass reflects less infrared radiation'),
     ('空氣層愈厚，穿過窗戶的陽光愈少', 'the wider the gap, the less sunlight passes through the window')], 'A',
    r'空氣是不良導體，但空氣可以流動。空氣層薄時，空氣難以流動；空氣層太厚時，靠近暖玻璃的空氣上升、靠近冷玻璃的空氣下沉，形成對流，把熱帶過空氣層。B：空氣層愈厚，傳導愈少；C：玻璃的反射與空氣層厚度無關；D：與熱散失無關。',
    r'Air is a poor conductor but it can flow. In a thin gap the air can hardly move; in a wide gap air near the warm pane rises and air near the cold pane sinks, so a convection current carries energy across the gap. B: a thicker air layer conducts less. C: reflection by the glass does not depend on the gap. D: this has nothing to do with energy loss.'))

Q.append(mc(2,
    r'寒冷的天氣，穿幾件薄衣服通常比只穿一件同樣總厚度的厚衣服更保暖。主要原因是',
    r'In cold weather, wearing several thin layers of clothing is usually warmer than wearing one thick garment of the same total thickness. The main reason is that',
    ('衣服之間困住了多層空氣，空氣是不良導體，而且被困住的空氣不能形成對流', 'layers of air are trapped between the garments; air is a poor conductor and the trapped air cannot form convection currents'),
    [('薄衣服是熱的良導體', 'thin clothes are good conductors of heat'),
     ('多件衣服反射較多紅外輻射', 'several garments reflect more infrared radiation'),
     ('多件衣服令身體產生較多熱', 'several garments make the body produce more heat')], 'B',
    r'每兩件衣服之間都困住一層不能流動的空氣，空氣是不良導體，減少以傳導和對流散失的熱。A：良導體會令人散熱更快；C：衣服一般不是光亮的反射體；D：衣服不會令身體產生更多熱。',
    r'Between each pair of garments a layer of still air is trapped. Air is a poor conductor, so energy loss by conduction and convection is reduced. A: good conductors would make you lose energy faster. C: clothes are not usually shiny reflectors. D: clothes do not make the body produce more heat.'))

Q.append(mc(2,
    r'電單車引擎外殼有很多金屬散熱片，散熱片通常漆成啞黑色。下列哪些敘述正確？\\(1) 金屬是良導體，把熱由引擎傳到散熱片。\\(2) 散熱片增加表面面積，令經對流和輻射散熱的速率增加。\\(3) 啞黑色的散熱片吸收較多太陽輻射，有助引擎降溫。',
    r'A motorcycle engine has many metal cooling fins, which are usually painted matt black. Which of the following statements are correct?\\(1) Metal is a good conductor, carrying energy from the engine to the fins.\\(2) The fins increase the surface area, increasing the rate of energy loss by convection and radiation.\\(3) Matt black fins absorb more solar radiation, which helps to cool the engine.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 對。(2) 對。(3) 錯：吸收更多太陽輻射只會令引擎更熱；漆成啞黑色是因為啞黑色表面是較佳的輻射發射體。',
    r'(1) Correct. (2) Correct. (3) Wrong: absorbing more solar radiation would make the engine hotter; matt black is used because it is a better emitter of radiation.'))

Q.append(mc(2,
    r'有些房屋的外牆由兩層磚砌成，中間有一個空腔。在空腔內注入發泡膠，可以進一步減少熱散失。主要原因是',
    r'Some houses have outer walls made of two layers of bricks with a cavity between them. Filling the cavity with foam reduces energy loss further. The main reason is that',
    ('發泡膠阻止空腔內的空氣形成對流，而發泡膠本身也是不良導體', 'the foam stops convection currents in the air of the cavity, and foam itself is a poor conductor'),
    [('發泡膠是良導體，把熱傳回室內', 'foam is a good conductor and conducts energy back into the house'),
     ('發泡膠表面光亮，可以反射紅外輻射', 'foam has a shiny surface that reflects infrared radiation'),
     ('發泡膠令牆的溫度升高', 'foam raises the temperature of the wall')], 'D',
    r'空腔中的空氣雖然是不良導體，但可以流動，暖磚旁的空氣上升、冷磚旁的空氣下沉，形成對流。發泡膠把空氣困在細小的氣泡內，阻止對流，而且本身是不良導體。A：發泡膠是不良導體；B：發泡膠不是光亮表面；C：不是令牆升溫的原因。',
    r'The air in the cavity is a poor conductor but can flow: air near the warm bricks rises and air near the cold bricks sinks, forming convection currents. Foam traps the air in tiny bubbles so it cannot flow, and foam itself is a poor conductor. A: foam is a poor conductor. B: foam is not shiny. C: that is not the reason.'))

Q.append(mc(2,
    r'在炎熱的地方，有些房屋在屋頂的瓦片下面鋪上一層光亮的鋁箔。這層鋁箔主要減少',
    r'In hot places, some houses have a layer of shiny aluminium foil laid under the roof tiles. This foil mainly reduces',
    ('由熱的屋頂瓦片以輻射傳入屋內的熱', 'energy transferred into the house by radiation from the hot roof tiles'),
    [('屋內空氣的對流', 'convection of the air inside the house'),
     ('由地面傳入屋內的熱', 'energy conducted into the house from the ground'),
     ('屋內電器產生的熱', 'energy produced by electrical appliances in the house')], 'A',
    r'陽光把屋頂瓦片曬熱，熱的瓦片向下發射紅外輻射；光亮的鋁箔把大部分輻射反射回去，減少傳入屋內的熱。B、C、D 都與屋頂下的鋁箔無關。',
    r'Sunlight makes the roof tiles hot, and the hot tiles emit infrared downwards; the shiny foil reflects most of it back, reducing the energy entering the house. B, C and D have nothing to do with foil under the roof.'))

Q.append(mc(1,
    r'冬天晚上把厚窗簾拉上，可減少房間經窗戶散失的熱。主要原因是',
    r'On winter nights, drawing thick curtains reduces energy loss from a room through the windows. The main reason is that',
    ('窗簾與玻璃之間困住一層空氣，減少熱以傳導和對流由房間傳到冷的玻璃', 'a layer of air is trapped between the curtains and the glass, reducing energy transfer from the room to the cold glass by conduction and convection'),
    [('窗簾把冷空氣擋在房間內', 'the curtains keep cold air inside the room'),
     ('窗簾令窗玻璃變暖，玻璃便會吸收更多熱', 'the curtains make the glass warmer, so the glass absorbs more energy'),
     ('窗簾是熱的良導體', 'curtains are good conductors of heat')], 'B',
    r'厚窗簾本身是不良導體，與玻璃之間也困住一層較靜止的空氣，令房間的暖空氣不能直接接觸冷玻璃，減少傳導和對流散熱。A：窗簾是擋住暖空氣流到窗邊；C：玻璃吸收更多熱即散失更多；D：厚窗簾是不良導體。',
    r'Thick curtains are poor conductors and trap a layer of fairly still air against the glass, so warm room air cannot reach the cold glass directly; losses by conduction and convection are reduced. A: the curtains stop warm air reaching the window, not keep cold air in. C: glass absorbing more energy would mean more loss. D: thick curtains are poor conductors.'))

Q.append(mc(2,
    r'太陽能熱水器的吸熱板塗上啞黑色，上面蓋有一塊玻璃，背面有一層隔熱物料。下列哪一項正確配對各部分的主要作用？',
    r'The collector panel of a solar water heater is painted matt black, is covered with a sheet of glass on top and has a layer of insulating material at the back. Which of the following correctly matches each part with its main function?',
    ('啞黑色：吸收太陽輻射；玻璃：減少熱以對流散失；隔熱物料：減少熱以傳導散失', 'matt black: absorbs solar radiation; glass: reduces loss by convection; insulation: reduces loss by conduction'),
    [('啞黑色：反射太陽輻射；玻璃：減少熱以對流散失；隔熱物料：減少熱以傳導散失', 'matt black: reflects solar radiation; glass: reduces loss by convection; insulation: reduces loss by conduction'),
     ('啞黑色：吸收太陽輻射；玻璃：增加熱以傳導傳入；隔熱物料：減少熱以輻射散失', 'matt black: absorbs solar radiation; glass: increases energy gained by conduction; insulation: reduces loss by radiation'),
     ('啞黑色：減少熱以輻射散失；玻璃：吸收太陽輻射；隔熱物料：減少熱以對流散失', 'matt black: reduces loss by radiation; glass: absorbs solar radiation; insulation: reduces loss by convection')], 'D',
    r'啞黑色表面是良好的吸收體；玻璃蓋讓陽光進入，困住吸熱板上方的暖空氣，減少對流散熱（也阻擋部分紅外輻射）；背面的隔熱物料是不良導體，減少傳導散熱。A：黑色表面吸收而非反射；B：玻璃不是用來傳導熱；C：黑色表面發射較強，不會減少輻射散失。',
    r'A matt black surface is a good absorber; the glass lets sunlight in and traps the warm air above the panel, reducing convection losses (and also blocks some infrared); the insulation at the back is a poor conductor, reducing conduction losses. A: black absorbs, not reflects. B: the glass is not there to conduct energy in. C: black is a strong emitter, so it does not reduce radiation losses.'))

Q.append(mc(3,
    r'香港夏天，一個家庭想令住所較涼快。下列哪些做法有效？\\(1) 把天台的地面漆成白色。\\(2) 在受陽光照射的窗戶貼上光亮的反光隔熱膜。\\(3) 把冷氣機裝在牆上近地面的位置。',
    r'In a Hong Kong summer, a family wants to keep their home cooler. Which of the following would be effective?\\(1) painting the rooftop floor white\\(2) sticking shiny reflective film on the windows that face the sun\\(3) installing the air conditioner low on a wall near the floor',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 對：白色表面反射大部分太陽輻射。(2) 對：光亮的薄膜把陽光反射，減少射入屋內的輻射。(3) 錯：冷空氣密度較大，從低處吹出會留在地面附近，不能形成對流，上部仍然熱；冷氣機應裝在高處。',
    r'(1) Correct: a white surface reflects most solar radiation. (2) Correct: the shiny film reflects sunlight, reducing radiation entering the home. (3) Wrong: cold air is denser, so from a low unit it stays near the floor and no convection current forms; the upper part stays hot. Air conditioners should be fixed high up.'))

LB = [('P', '單層光亮鋼', '—', '密封'), ('Q', '雙層光亮鋼', '真空', '密封'), ('R', '雙層光亮鋼', '真空', '有通氣孔'), ('S', '雙層啞黑膠', '空氣', '密封')]
LBe = [('P', 'single shiny steel', '—', 'sealed'), ('Q', 'double shiny steel', 'vacuum', 'sealed'), ('R', 'double shiny steel', 'vacuum', 'with air hole'), ('S', 'double matt black plastic', 'air', 'sealed')]
Q.append(mc(3,
    r'下表列出四個午餐壺 P、Q、R 和 S 的設計。哪一個最能令熱食保持溫熱？',
    r'The table shows the designs of four lunch jars P, Q, R and S. Which one would keep hot food warm for the longest time?',
    'Q', ['P', 'R', 'S'], 'B',
    r'Q 的雙層壁之間是真空，減少傳導和對流；光亮的壁減少輻射；密封蓋防止熱空氣和水汽流走（減少對流和蒸發）。P 沒有真空層，熱經單層鋼壁迅速傳導；R 的蓋有通氣孔，熱可經對流散失；S 的空氣層會傳導和對流，啞黑色表面發射輻射也較快。',
    r'Q has a vacuum between its double walls, reducing conduction and convection; shiny walls reduce radiation; the sealed lid stops hot air and vapour escaping (reducing convection and evaporation). P has no vacuum, so energy is conducted quickly through the single steel wall; R loses energy by convection through the air hole; S has an air gap that conducts and convects, and its matt black surface emits radiation faster.',
    fig_zh=table([('午餐壺', ['壁', '兩壁之間', '蓋'])] + [(r[0], list(r[1:])) for r in LB], hw=1.6, cw=[2.6, 2.2, 2.0]),
    fig_en=table([('lunch jar', ['walls', 'between walls', 'lid'])] + [(r[0], list(r[1:])) for r in LBe], hw=1.9, cw=[4.7, 2.7, 2.4])))

Q.append(mc(1,
    r'熱飲常用發泡膠杯盛載，手拿着杯也不覺得燙。這是因為發泡膠',
    r'Hot drinks are often served in expanded polystyrene (foam) cups, which do not feel hot to hold. This is because foam',
    ('含有很多被困住的空氣，是熱的不良導體', 'contains a lot of trapped air and is a poor conductor of heat'),
    [('是良導體，把熱迅速傳走', 'is a good conductor that carries energy away quickly'),
     ('表面光亮，反射紅外輻射', 'has a shiny surface that reflects infrared radiation'),
     ('的溫度總是比熱飲高', 'is always hotter than the drink')], 'A',
    r'發泡膠內有大量被困住的空氣，是不良導體，熱飲的熱很難經杯壁傳到手。B：良導體會令手感到很燙；C：發泡膠表面不光亮；D：熱由熱飲傳到杯，杯不會比熱飲熱。',
    r'Foam contains a lot of trapped air and is a poor conductor, so very little energy from the drink is conducted through the wall to the hand. B: a good conductor would feel very hot. C: foam is not shiny. D: energy flows from the drink to the cup, so the cup is not hotter than the drink.'))

Q.append(mc(1,
    r'太陽能爐用一個塗上啞黑色的鍋盛食物。鍋塗成啞黑色是為了',
    r'A solar cooker uses a pot painted matt black to hold the food. The pot is painted matt black so that it',
    ('較快吸收太陽輻射', 'absorbs solar radiation faster'),
    [('反射陽光', 'reflects sunlight'), ('減少對流', 'reduces convection'), ('較快以輻射散熱', 'loses energy faster by radiation')], 'C',
    r'啞黑色表面是良好的輻射吸收體，能較快吸收射到鍋上的陽光。A：反射陽光的是光亮表面；B：顏色不影響對流；D：雖然啞黑色也是較佳的發射體，但這是它的缺點，不是塗黑的目的。',
    r'A matt black surface is a good absorber, so it absorbs the sunlight falling on the pot faster. A: shiny surfaces reflect sunlight. B: colour does not affect convection. D: matt black is also a good emitter, but that is a drawback, not the purpose.'))

Q.append(mc(2,
    r'下列有關地球的溫室效應的敘述，哪些正確？\\(1) 大部分陽光可以穿過大氣層到達地面。\\(2) 地面發射的紅外輻射部分被大氣中的溫室氣體（例如二氧化碳）吸收。\\(3) 大氣中的溫室氣體增加，會令較多能量留在地球附近，令全球平均溫度上升。',
    r"Which of the following statements about the Earth's greenhouse effect are correct?\\(1) Most sunlight passes through the atmosphere and reaches the ground.\\(2) Some of the infrared radiation emitted by the ground is absorbed by greenhouse gases (e.g. carbon dioxide) in the atmosphere.\\(3) An increase in greenhouse gases keeps more energy near the Earth, raising the global average temperature.",
    st('123'), [st('1'), st('12'), st('23')], 'D',
    r'(1) 對：陽光主要是可見光，大部分可穿過大氣層。(2) 對：地面溫度較低，主要發射紅外輻射，部分被溫室氣體吸收，再向四方（包括向地面）發射。(3) 對：溫室氣體愈多，留在地球附近的能量愈多，全球平均溫度上升。',
    r'(1) Correct: sunlight is mainly visible light and most of it passes through the atmosphere. (2) Correct: the cooler ground emits mainly infrared, some of which is absorbed by greenhouse gases and re-emitted in all directions (including back to the ground). (3) Correct: more greenhouse gases keep more energy near the Earth, so the global average temperature rises.'))

# ---------- app SQ ----------
kV = math.log(55 / 44) / 4
kP = math.log(55 / 7) / 4
th = [0, 1, 2, 3, 4]
vV = ['%.1f' % (25 + 55 * math.exp(-kV * t)) for t in th]
vP = ['%.1f' % (25 + 55 * math.exp(-kP * t)) for t in th]
d2V, d2P = float(vV[0]) - float(vV[2]), float(vP[0]) - float(vP[2])
Q.append(sq(2,
    r'一名學生比較一個真空食物壺和一個普通膠食物盒。他把相同質量、80 °C 的熱湯分別倒入兩者，蓋好後放在 25 °C 的房間內，每小時記錄湯的溫度，結果如下表。',
    r'A student compares a vacuum food jar with an ordinary plastic food box. He pours equal masses of soup at 80 °C into each, closes them and leaves them in a room at 25 °C, recording the soup temperatures every hour. The results are shown in the table.',
    [P(2, 2, r'求兩者在首 2 小時內湯的溫度下降。', r'Find the temperature drop of the soup in each in the first 2 hours.',
       r'真空食物壺：$%s-%s=%s$ °C \quad 1\\膠盒：$%s-%s=%s$ °C \quad 1' % (vV[0], vV[2], '%.1f' % d2V, vP[0], vP[2], '%.1f' % d2P),
       r'Vacuum jar: $%s-%s=%s$ °C \quad 1\\Plastic box: $%s-%s=%s$ °C \quad 1' % (vV[0], vV[2], '%.1f' % d2V, vP[0], vP[2], '%.1f' % d2P), '1+1'),
     P(3, 4, r'真空食物壺有雙層不銹鋼壁，兩壁之間是真空，內壁光亮。解釋這些設計如何減少熱散失。', r'The vacuum jar has double stainless steel walls with a vacuum between them, and its inner wall is shiny. Explain how these features reduce energy loss.',
       r'真空沒有介質 \quad 1\\所以減少熱以傳導和對流穿過兩壁之間 \quad 1\\光亮的壁是較差的輻射發射體，並把輻射反射回湯，減少輻射散失 \quad 1',
       r'A vacuum has no medium \quad 1\\so energy loss by conduction and convection across the gap is reduced \quad 1\\The shiny wall is a poor emitter and reflects radiation back to the soup, reducing loss by radiation \quad 1', '1+1+1'),
     P(1, 2, r'為何膠盒內湯的溫度在第 1 小時內下降得最快？', r'Why does the temperature of the soup in the plastic box fall fastest during the first hour?',
       r'湯與房間的溫度差最大，散失熱的速率最高 \quad 1', r'The temperature difference between the soup and the room is largest, so energy is lost at the highest rate \quad 1', '1')],
    **tfig([('時間 / h', [str(x) for x in th]), ('真空食物壺 / °C', vV), ('膠盒 / °C', vP)],
           [('time / h', [str(x) for x in th]), ('vacuum jar / °C', vV), ('plastic box / °C', vP)], hw=3.0, cw=1.2)))

Q.append(sq(2,
    r'圖中顯示一扇雙層玻璃窗的剖面。兩塊玻璃之間有一層 12 mm 厚的空氣，四周密封。冬天時室內比室外暖。',
    r'The figure shows a cross-section of a double-glazed window. There is a sealed 12 mm layer of air between the two panes of glass. In winter it is warmer indoors than outdoors.',
    [P(1, 1, r'解釋空氣層如何減少經窗戶以傳導散失的熱。', r'Explain how the air gap reduces energy loss through the window by conduction.',
       r'空氣是熱的不良導體 \quad 1', r'Air is a poor conductor of heat \quad 1', '1'),
     P(2, 2, r'為何空氣層要薄，而且要密封？', r'Why must the air gap be thin and sealed?',
       r'薄：空氣難以在空氣層內形成對流 \quad 1\\密封：空氣不能流出流入，暖空氣不會帶走熱 \quad 1', r'Thin: convection currents can hardly form in the gap \quad 1\\Sealed: air cannot flow in or out, so no energy is carried away \quad 1', '1+1'),
     P(2, 2, r'有製造商把兩塊玻璃之間抽成真空。解釋為何這比空氣層更能減少熱散失。', r'A manufacturer makes windows with a vacuum between the panes. Explain why this reduces energy loss more than an air gap.',
       r'真空沒有介質 \quad 1\\傳導和對流都不能在真空中進行 \quad 1', r'A vacuum has no medium \quad 1\\Neither conduction nor convection can take place in a vacuum \quad 1', '1+1'),
     P(1, 1, r'在其中一塊玻璃上鍍一層很薄的金屬膜，可以再減少熱散失。這主要減少哪一種熱傳遞？', r'Coating one pane with a very thin metal film reduces energy loss further. Which process of heat transfer does this mainly reduce?',
       r'輻射 \quad 1', r'Radiation \quad 1', '1')],
    **figs(window)))

Q.append(sq(2,
    r'圖中顯示一個簡單的太陽能爐：一個啞黑色的鍋放在一個四周和底部填有隔熱物料的盒內，盒頂蓋上一塊玻璃，盒旁裝有光亮的反射板。',
    r'The figure shows a simple solar cooker: a matt black pot sits in a box with insulating material around its sides and base, the box is covered with a glass lid, and shiny reflectors are fitted beside it.',
    [P(1, 1, r'為何鍋是啞黑色的？', r'Why is the pot matt black?', r'啞黑色表面是良好的輻射吸收體，吸收陽光較快 \quad 1', r'A matt black surface is a good absorber and absorbs sunlight faster \quad 1', '1'),
     P(1, 1, r'光亮的反射板有甚麼作用？', r'What is the purpose of the shiny reflectors?', r'把更多陽光反射進盒內，射到鍋上 \quad 1', r'To reflect more sunlight into the box onto the pot \quad 1', '1'),
     P(2, 2, r'寫出玻璃蓋的兩個作用。', r'State two functions of the glass lid.',
       r'讓陽光進入，但阻擋盒內物件發射的大部分紅外輻射 \quad 1\\困住盒內的熱空氣，減少以對流散失的熱 \quad 1', r'It lets sunlight in but blocks most of the infrared emitted by the objects inside \quad 1\\It traps the hot air in the box, reducing loss by convection \quad 1', '1+1'),
     P(1, 1, r'盒的隔熱物料主要減少哪一種熱傳遞？', r'Which process of heat transfer does the insulating material mainly reduce?', r'傳導 \quad 1', r'Conduction \quad 1', '1')],
    **figs(cooker)))

Q.append(sq(1,
    r'圖中顯示一部電腦內的 CPU，以及安裝在 CPU 上的鋁製散熱器，散熱器上方有一把風扇。',
    r'The figure shows a CPU in a computer with an aluminium heat sink fitted on it and a fan above the heat sink.',
    [P(1, 1, r'為何散熱器用鋁製造？', r'Why is the heat sink made of aluminium?', r'鋁是熱的良導體，能把熱迅速由 CPU 傳走 \quad 1', r'Aluminium is a good conductor of heat and carries energy away from the CPU quickly \quad 1', '1'),
     P(1, 1, r'為何散熱器有很多薄片？', r'Why does the heat sink have many thin fins?', r'增加表面面積，加快把熱傳給空氣 \quad 1', r'To increase the surface area so that energy passes to the air faster \quad 1', '1'),
     P(2, 2, r'風扇有甚麼作用？', r'What is the purpose of the fan?',
       r'把散熱片附近的熱空氣吹走 \quad 1\\令較冷的空氣不斷流過散熱片，加快散熱 \quad 1', r'It blows away the hot air near the fins \quad 1\\so that cooler air keeps flowing past the fins and energy is removed faster \quad 1', '1+1')],
    **figs(heatsink)))

Q.append(sq(2,
    r'夏天，一輛關上車窗的汽車停在陽光下一段時間後，車廂內的溫度比車外高很多。',
    r'In summer, a car with its windows closed is parked in the sun. After some time, the temperature inside the car is much higher than outside.',
    [P(3, 4, r'解釋為何車廂內的溫度比車外高。', r'Explain why the temperature inside the car is higher than outside.',
       r'陽光穿過玻璃，被座椅等物件吸收 \quad 1\\物件溫度較低，發射的紅外輻射大部分不能穿過玻璃 \quad 1\\車內的熱空氣被困住，不能以對流散失 \quad 1',
       r'Sunlight passes through the glass and is absorbed by the seats and other objects \quad 1\\These cooler objects emit infrared, most of which cannot pass through the glass \quad 1\\The hot air inside is trapped and cannot escape by convection \quad 1', '1+1+1'),
     P(2, 2, r'停車時把車窗打開一條小縫，可以令車廂較涼。解釋。', r'Leaving the windows open slightly while parked keeps the car cooler. Explain.',
       r'熱空氣密度較小，上升並由窗縫排出 \quad 1\\車外較冷的空氣流入補充，形成對流 \quad 1', r'Hot air is less dense, rises and escapes through the gaps \quad 1\\Cooler outside air flows in to replace it, setting up convection \quad 1', '1+1'),
     P(2, 2, r'一輛深色和一輛淺色的同款汽車停在一起。哪一輛的車廂較熱？解釋。', r'A dark-coloured car and a light-coloured car of the same model are parked together. Which one is hotter inside? Explain.',
       r'深色汽車 \quad 1\\深色車身吸收太陽輻射較快 \quad 1', r'The dark-coloured car \quad 1\\The dark body absorbs solar radiation faster \quad 1', '1+1')]))

Q.append(sq(1,
    r'冬天露營時，一名學生睡在填滿纖維的睡袋內，睡袋下墊着一張發泡膠墊。',
    r'Camping in winter, a student sleeps in a sleeping bag filled with fibres, with a foam mat under the sleeping bag.',
    [P(2, 2, r'睡袋內的纖維如何幫助保暖？', r'How do the fibres in the sleeping bag help to keep him warm?',
       r'纖維之間困住大量空氣 \quad 1\\空氣是不良導體，被困住的空氣不能形成對流 \quad 1', r'The fibres trap a lot of air \quad 1\\Air is a poor conductor, and trapped air cannot form convection currents \quad 1', '1+1'),
     P(2, 2, r'為何要在睡袋下墊發泡膠墊？', r'Why is a foam mat placed under the sleeping bag?',
       r'睡袋底部被身體壓扁，困住的空氣少，熱容易以傳導傳到冷的地面 \quad 1\\發泡膠是不良導體，減少以傳導散失的熱 \quad 1', r'The bottom of the bag is squashed by his body, so little air is trapped and energy is easily conducted to the cold ground \quad 1\\Foam is a poor conductor, reducing loss by conduction \quad 1', '1+1'),
     P(1, 1, r'有些睡袋的內層有一層光亮的薄膜。它主要減少哪一種熱傳遞？', r'Some sleeping bags have a shiny inner lining. Which process of heat transfer does it mainly reduce?',
       r'輻射 \quad 1', r'Radiation \quad 1', '1')]))

Q.append(sq(3,
    r'一名學生比較三個大小相同的保冷箱 P、Q 和 R。他把相同質量的冰放入每個箱，蓋好後並排放在陽光下，記錄冰完全熔化所需的時間，結果如下表。',
    r'A student compares three cool boxes P, Q and R of the same size. He puts equal masses of ice into each, closes them and places them side by side in sunlight, recording the time taken for the ice to melt completely. The results are shown in the table.',
    [P(1, 1, r'哪一個保冷箱保冷效果最好？', r'Which cool box keeps things cold best?', r'P \quad 1', r'P \quad 1', '1'),
     P(2, 2, r'比較 P 和 Q，說明牆壁物料的影響，並加以解釋。', r'Compare P and Q. State the effect of the wall material and explain it.',
       r'用發泡膠時冰熔化得慢得多 \quad 1\\發泡膠困住空氣，是不良導體，減少以傳導傳入箱內的熱 \quad 1', r'With foam walls the ice melts much more slowly \quad 1\\Foam traps air and is a poor conductor, reducing the energy conducted into the box \quad 1', '1+1'),
     P(2, 2, r'比較 P 和 R，說明外表面顏色的影響，並加以解釋。', r'Compare P and R. State the effect of the colour of the outer surface and explain it.',
       r'白色外表面令冰熔化得較慢 \quad 1\\白色表面反射較多太陽輻射，吸收較少 \quad 1', r'A white outer surface makes the ice melt more slowly \quad 1\\A white surface reflects more solar radiation and absorbs less \quad 1', '1+1'),
     P(1, 2, r'學生說：「保冷箱內的冰把冷傳給飲品。」指出這句話的錯誤。', r'The student says, "The ice in the cool box gives coldness to the drinks." Point out the mistake in this statement.',
       r'「冷」不是能量；實際上是熱由較暖的飲品傳給冰 \quad 1', r'"Coldness" is not energy; in fact energy flows from the warmer drinks to the ice \quad 1', '1')],
    **tfig([('保冷箱', ['P', 'Q', 'R']), ('外表面', ['白色', '白色', '黑色']), ('牆壁物料', ['發泡膠', '薄膠片', '發泡膠']), ('熔化時間 / h', ['9.5', '3.0', '6.5'])],
           [('cool box', ['P', 'Q', 'R']), ('outer surface', ['white', 'white', 'black']), ('wall material', ['foam', 'thin plastic', 'foam']), ('melting time / h', ['9.5', '3.0', '6.5'])],
           hw=3.2, cw=2.0)))

pct = [('屋頂', 'roof', 25), ('牆壁', 'walls', 35), ('窗戶', 'windows', 10), ('地面', 'floor', 15), ('門窗縫隙', 'draughts', 15)]
assert sum(p[2] for p in pct) == 100
Ptot = 4.0
Q.append(sq(2,
    r'一間沒有隔熱設施的房屋在冬天散失熱。下表顯示經房屋各部分散失的熱所佔的百分比。',
    r'A house with no insulation loses energy in winter. The table shows the percentage of the energy lost through each part of the house.',
    [P(1, 1, r'經哪一部分散失的熱最多？', r'Through which part is the most energy lost?', r'牆壁 \quad 1', r'The walls \quad 1', '1'),
     P(2, 2, r'在天花板上鋪一層厚的玻璃纖維棉，可減少經屋頂散失的熱。解釋。', r'Laying a thick layer of glass wool on the ceiling reduces the energy lost through the roof. Explain.',
       r'玻璃纖維之間困住大量空氣 \quad 1\\空氣是不良導體而且不能流動，減少以傳導及對流散失的熱 \quad 1', r'Glass wool traps a lot of air \quad 1\\Air is a poor conductor and cannot flow, so losses by conduction and convection are reduced \quad 1', '1+1'),
     P(2, 2, r'經門窗縫隙散失的熱主要是以哪種方式散失？建議一個改善方法。', r'By which process is energy mainly lost through the draughts? Suggest one way to reduce this loss.',
       r'對流（暖空氣經縫隙流出，冷空氣流入） \quad 1\\在門窗邊貼上防風膠條（或其他合理方法） \quad 1', r'Convection (warm air flows out and cold air flows in through the gaps) \quad 1\\Fit draught-excluder strips around doors and windows (or another sensible method) \quad 1', '1+1'),
     P(1, 1, r'若房屋散失熱的總功率為 4.0 kW，經屋頂散失熱的功率是多少？', r'If the total rate of energy loss from the house is 4.0 kW, what is the rate of energy loss through the roof?',
       r'$0.25\times4.0=%s$ kW \quad 1' % sf(0.25 * Ptot, 2), r'$0.25\times4.0=%s$ kW \quad 1' % sf(0.25 * Ptot, 2), '1')],
    **tfig([('部分', [p[0] for p in pct]), ('百分比', ['%d\\%%' % p[2] for p in pct])],
           [('part', [p[1] for p in pct]), ('percentage', ['%d\\%%' % p[2] for p in pct])], hw=2.0, cw=1.75)))

L9, pu, pl, h9 = 8.0, 30, 6.0, 5.0
Ps9 = (pu - pl) * L9
Es9 = Ps9 * h9 * 3600
Q.append(sq(3,
    r'由熱水爐通往浴室的熱水喉通常包上一層發泡膠保溫套，保溫套的外層是光亮的鋁箔。未包保溫套時，每米喉管以 30 W 的速率散失熱；包上後減至 6.0 W。',
    r'Hot-water pipes from a water heater to a bathroom are often covered with foam lagging whose outer layer is shiny aluminium foil. Without lagging, each metre of pipe loses energy at 30 W; with lagging this falls to 6.0 W.',
    [P(2, 2, r'解釋發泡膠如何減少熱散失。', r'Explain how the foam reduces energy loss.',
       r'發泡膠困住大量空氣，是不良導體，減少傳導 \quad 1\\被困住的空氣不能流動，減少對流 \quad 1', r'Foam traps a lot of air and is a poor conductor, reducing conduction \quad 1\\The trapped air cannot flow, reducing convection \quad 1', '1+1'),
     P(1, 1, r'解釋外層光亮鋁箔的作用。', r'Explain the purpose of the shiny aluminium foil outer layer.',
       r'光亮表面是較差的輻射發射體，減少以輻射散失的熱 \quad 1', r'A shiny surface is a poor emitter of radiation, reducing energy loss by radiation \quad 1', '1'),
     P(3, 4, r'一條 8.0 m 長的熱水喉每天有熱水流過 5.0 小時。求包上保溫套後每天節省的能量，以 MJ 表示。', r'An 8.0 m hot-water pipe carries hot water for 5.0 hours each day. Find the energy saved each day by the lagging, in MJ.',
       r'節省的功率 $=(30-6.0)\times8.0=%s$ W \quad 1M\\$E=Pt=%s\times(5.0\times3600)$ \quad 1M\\$=%s$ J $\approx %s$ MJ \quad 1A' % (g(Ps9), g(Ps9), sci(Es9, 3), sf(Es9 / 1e6, 3)),
       r'Power saved $=(30-6.0)\times8.0=%s$ W \quad 1M\\$E=Pt=%s\times(5.0\times3600)$ \quad 1M\\$=%s$ J $\approx %s$ MJ \quad 1A' % (g(Ps9), g(Ps9), sci(Es9, 3), sf(Es9 / 1e6, 3)), '1M+1M+1A')]))

Q.append(sq(1,
    r'圖中顯示一個電飯煲的剖面。加熱板在鋁製內鍋的底部，內鍋與塑膠外殼之間有一層空氣，煲頂有蓋。',
    r'The figure shows a cross-section of a rice cooker. The heating plate is under the aluminium inner pot, there is an air gap between the inner pot and the plastic casing, and there is a lid on top.',
    [P(1, 1, r'為何內鍋用鋁製造？', r'Why is the inner pot made of aluminium?', r'鋁是良導體，能把加熱板的熱迅速傳到水和米 \quad 1', r'Aluminium is a good conductor, so energy passes quickly from the heating plate to the water and rice \quad 1', '1'),
     P(1, 1, r'為何外殼用塑膠製造，而且與內鍋之間有空氣層？', r'Why is the casing made of plastic with an air gap between it and the inner pot?',
       r'塑膠和空氣都是不良導體，減少熱散失，外殼也不會燙手 \quad 1', r'Plastic and air are both poor conductors, so energy loss is reduced and the casing is not too hot to touch \quad 1', '1'),
     P(1, 1, r'內鍋的水主要以哪種方式由底部到頂部變熱？', r'By which process is the water in the pot mainly heated from the bottom to the top?', r'對流 \quad 1', r'Convection \quad 1', '1'),
     P(1, 2, r'煮飯時要蓋上蓋。從熱傳遞的角度解釋。', r'The lid is kept on while cooking. Explain in terms of heat transfer.',
       r'蓋困住熱空氣和水汽，減少以對流（及蒸發）散失的熱 \quad 1', r'The lid traps the hot air and steam, reducing energy loss by convection (and evaporation) \quad 1', '1')],
    **figs(ricecooker)))

# ---------- app S ----------
Pw1, Pw2, hw1 = 620, 250, 6.0
Es1 = (Pw1 - Pw2) * hw1 * 3600
Q.append(s(1, 2, 3,
    r'冬天晚上，一間客廳的大玻璃窗以 %d W 的速率散失熱；拉上厚窗簾後，散失熱的速率減至 %d W。求在 %s 小時內節省的能量，以 MJ 表示。' % (Pw1, Pw2, sf(hw1, 2)),
    r'On a winter night, the large glass window of a living room loses energy at %d W. After thick curtains are drawn, the rate falls to %d W. Find the energy saved in %s hours, in MJ.' % (Pw1, Pw2, sf(hw1, 2)),
    r'節省的功率 $=%d-%d=%d$ W \quad 1M\\$E=%d\times(%s\times3600)=%s$ J $\approx %s$ MJ \quad 1A' % (Pw1, Pw2, Pw1 - Pw2, Pw1 - Pw2, sf(hw1, 2), sci(Es1, 3), sf(Es1 / 1e6, 3)),
    r'Power saved $=%d-%d=%d$ W \quad 1M\\$E=%d\times(%s\times3600)=%s$ J $\approx %s$ MJ \quad 1A' % (Pw1, Pw2, Pw1 - Pw2, Pw1 - Pw2, sf(hw1, 2), sci(Es1, 3), sf(Es1 / 1e6, 3))))

Es2 = 1.2e3 * 10 * 3600
Q.append(s(1, 2, 3,
    r'一個溫室在寒冷的晚上用一部 1.2 kW 的暖爐保暖，暖爐開了 10 小時。求暖爐放出的能量，以 MJ 表示。',
    r'On a cold night a greenhouse is kept warm by a 1.2 kW heater, which is on for 10 hours. Find the energy given out by the heater, in MJ.',
    r'$E=Pt=(1.2\times10^{3})(10\times3600)$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (sci(Es2, 3), sf(Es2 / 1e6, 3)),
    r'$E=Pt=(1.2\times10^{3})(10\times3600)$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (sci(Es2, 3), sf(Es2 / 1e6, 3))))

Es3 = 2.5 * 3.0 * 3600
Q.append(s(1, 2, 3,
    r'一個保溫午餐盒在 3.0 小時內平均以 2.5 W 的速率散失熱。求午餐盒在這段時間內散失的能量，以 kJ 表示。',
    r'An insulated lunch box loses energy at an average rate of 2.5 W over 3.0 hours. Find the energy lost by the lunch box in this time, in kJ.',
    r'$E=Pt=2.5\times(3.0\times3600)$ \quad 1M\\$=%s$ J $=%s$ kJ \quad 1A' % (g(Es3), g(Es3 / 1000)),
    r'$E=Pt=2.5\times(3.0\times3600)$ \quad 1M\\$=%s$ J $=%s$ kJ \quad 1A' % (g(Es3), g(Es3 / 1000))))

Es4 = 65 * 30 * 60
Q.append(s(2, 2, 3,
    r'一個 CPU 以 65 W 的功率產生熱，散熱器必須把這些熱全部帶走，CPU 的溫度才不會上升。(i) 求散熱器在 30 分鐘內要帶走的能量。(ii) 若風扇故障，散熱器每秒只能帶走 40 J，求 CPU 每秒積聚的能量。',
    r'A CPU produces heat at 65 W, and its heat sink must remove all of it for the CPU temperature not to rise. (i) Find the energy the heat sink must remove in 30 minutes. (ii) If the fan fails and the heat sink can remove only 40 J each second, find the energy building up in the CPU each second.',
    r'(i) $E=65\times(30\times60)=%s$ J \quad 1A\\(ii) $65-40=%s$ J \quad 1A' % (sci(Es4, 3), g(65 - 40)),
    r'(i) $E=65\times(30\times60)=%s$ J \quad 1A\\(ii) $65-40=%s$ J \quad 1A' % (sci(Es4, 3), g(65 - 40))))

Es5 = 1680 * (85 - 70)
Ps5 = Es5 / (6.0 * 3600)
Q.append(s(2, 3, 4,
    r'一個真空瓶內的熱茶，溫度每下降 1 °C 便放出 1680 J 能量。茶的溫度在 6.0 小時內由 85 °C 降至 70 °C。求茶在這段時間內散失的能量，以及平均散失熱的速率。',
    r'The hot tea in a vacuum flask releases 1680 J of energy for every 1 °C fall in temperature. Its temperature falls from 85 °C to 70 °C in 6.0 hours. Find the energy lost by the tea in this time and the average rate of energy loss.',
    r'$E=1680\times(85-70)$ \quad 1M\\$=%s$ J \quad 1A\\$P=\dfrac{%s}{6.0\times3600}=%s$ W \quad 1A' % (g(Es5), g(Es5), sf(Ps5, 3)),
    r'$E=1680\times(85-70)$ \quad 1M\\$=%s$ J \quad 1A\\$P=\dfrac{%s}{6.0\times3600}=%s$ W \quad 1A' % (g(Es5), g(Es5), sf(Ps5, 3))))

Es6 = (120 - 25) * 24 * 3600
Q.append(s(2, 3, 4,
    r'一個沒有保溫外套的熱水爐以 120 W 的速率散失熱；包上保溫外套後，散失熱的速率減至 25 W。求包上保溫外套後每天（24 小時）可節省多少能量，以 MJ 表示。',
    r'A hot-water tank without a lagging jacket loses energy at 120 W; with the jacket the rate falls to 25 W. Find the energy saved each day (24 hours) by fitting the jacket, in MJ.',
    r'節省的功率 $=120-25=95$ W \quad 1M\\$E=95\times(24\times3600)$ \quad 1M\\$=%s$ J $\approx %s$ MJ \quad 1A' % (sci(Es6, 3), sf(Es6 / 1e6, 3)),
    r'Power saved $=120-25=95$ W \quad 1M\\$E=95\times(24\times3600)$ \quad 1M\\$=%s$ J $\approx %s$ MJ \quad 1A' % (sci(Es6, 3), sf(Es6 / 1e6, 3))))

Es7 = 5700 * (10 - 4)
t7s = Es7 / 8.0
Q.append(s(3, 3, 4,
    r'一個保冷箱內的飲品初溫為 4 °C，飲品溫度每上升 1 °C 需要 5700 J 能量。保冷箱平均以 8.0 W 的速率從外面吸收熱。假設吸收的熱全部令飲品升溫，求飲品升溫至 10 °C 所需的時間，以分鐘表示。',
    r'A cool box contains drinks initially at 4 °C; the drinks need 5700 J of energy for each 1 °C rise in temperature. The box gains energy from outside at an average rate of 8.0 W. Assuming all the energy gained warms the drinks, find the time taken for the drinks to warm up to 10 °C, in minutes.',
    r'$E=5700\times(10-4)=%s$ J \quad 1M\\$t=\dfrac{E}{P}=\dfrac{%s}{8.0}=%s$ s \quad 1M\\$\approx %s$ min \quad 1A' % (g(Es7), g(Es7), g(t7s), sf(t7s / 60, 2)),
    r'$E=5700\times(10-4)=%s$ J \quad 1M\\$t=\dfrac{E}{P}=\dfrac{%s}{8.0}=%s$ s \quad 1M\\$\approx %s$ min \quad 1A' % (g(Es7), g(Es7), g(t7s), sf(t7s / 60, 2))))

A8, I8, f8, c8, T8a, T8b = 1.2, 850, 0.55, 3600, 20, 100
P8 = A8 * I8 * f8
E8 = c8 * (T8b - T8a)
t8 = E8 / P8
Q.append(s(3, 3, 4,
    r'一個露營用的太陽能爐以拋物面反射罩收集 %s m$^2$ 範圍的陽光，陽光的強度為每 1 m$^2$ %d W，收集到的能量有 %d\%% 被鍋內的湯吸收。鍋內的湯溫度每上升 1 °C 需要 %d J 能量。求把湯由 %d °C 加熱至 %d °C 所需的時間，以分鐘表示。' % (sf(A8, 2), I8, round(f8 * 100), c8, T8a, T8b),
    r'A camping solar cooker uses a parabolic reflector to collect sunlight over %s m$^2$. The sunlight is %d W per 1 m$^2$, and %d\%% of the energy collected is absorbed by the soup in the pot. The soup needs %d J of energy for each 1 °C rise in temperature. Find the time needed to heat the soup from %d °C to %d °C, in minutes.' % (sf(A8, 2), I8, round(f8 * 100), c8, T8a, T8b),
    r'$P=%s\times%s\times%d=%s$ W \quad 1M\\$E=%d\times(%d-%d)=%s$ J \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s $\approx %s$ min \quad 1A' % (sf(f8, 2), sf(A8, 2), I8, g(P8), c8, T8b, T8a, g(E8), g(E8), g(P8), sf(t8, 3), sf(t8 / 60, 3)),
    r'$P=%s\times%s\times%d=%s$ W \quad 1M\\$E=%d\times(%d-%d)=%s$ J \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s $\approx %s$ min \quad 1A' % (sf(f8, 2), sf(A8, 2), I8, g(P8), c8, T8b, T8a, g(E8), g(E8), g(P8), sf(t8, 3), sf(t8 / 60, 3))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    want = {'convn': (17, 10, 4), 'rad': (17, 10, 8), 'app': (16, 10, 8)}
    for tp, (a, b, c) in want.items():
        n = [sum(1 for q in Q if q['topic'] == tp and q['kind'] == k) for k in ('MC', 'SQ', 'S')]
        assert n == [a, b, c], (tp, n)
    # 數值檢查
    assert abs(E1 - 5.4e6) < 1 and abs(E2 - 576000) < 1 and abs(t2s - 288) < 1e-9 and abs(dm3 - 700) < 1e-9 and abs(P4 - 1134) < 1e-6
    assert abs(E1_ - 1.5444e7) < 1 and abs(Ps - 0.075) < 1e-12 and abs(P4_ - 12.6) < 1e-9
    assert abs(dT7 - 48.214) < 0.01 and abs(Es9 - 3456000) < 1 and abs(t8 - 288000 / 561) < 0.01 and abs(Es1 - 7.992e6) < 1
    assert sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh'))) >= 15


_selfcheck()

if __name__ == '__main__':
    from collections import Counter
    print(len(Q), Counter(q['diff'] for q in Q), Counter(q['answer'] for q in Q if q['kind'] == 'MC'))
    print('有圖', sum(1 for q in Q if q.get('fig') or q.get('fig_zh')))
