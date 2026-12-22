# A2 新題（批次 A2-b4）：熱傳遞的應用、傳熱率與能量計算
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb

TOPICS = {
    'app': {'zh': '熱傳遞的應用', 'en': 'Applications of heat transfer'},
    'rate': {'zh': '傳熱率與能量計算', 'en': 'Rate of energy transfer'},
}
T = 'app'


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


def sci(x, n=3):
    """科學記數 a\\times10^{b}（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def pick(v, L):
    return v[L] if isinstance(v, dict) else v


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def lead(x, y, tx, ty, text, pos='right'):
    return r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f); \node[%s,inner sep=2pt,align=left] at (%.3f,%.3f) {%s};' % (x, y, tx, ty, pos, tx, ty, text)


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def wavy(x1, y1, x2, y2, amp=0.09, nwave=5, opt='line width=0.8pt'):
    """波浪箭咀（紅外輻射），箭咀在尾端。"""
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    nx, ny = -uy, ux
    pts = []
    N = 60
    for i in range(N + 1):
        t = i / N * (L - 0.15)
        a = amp * math.sin(2 * math.pi * nwave * t / (L - 0.15))
        pts.append((x1 + ux * t + nx * a, y1 + uy * t + ny * a))
    s = r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, ' '.join('(%.3f,%.3f)' % p for p in pts))
    s += r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, pts[-1][0], pts[-1][1], x2, y2)
    return s


def sun(x, y, r=0.35):
    s = r'\draw[line width=0.7pt] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        s += r'\draw[line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + (r + 0.08) * math.cos(a), y + (r + 0.08) * math.sin(a), x + (r + 0.25) * math.cos(a), y + (r + 0.25) * math.sin(a))
    return s


FL = {
    'zh': {'stop': '塑膠瓶塞', 'vac': '真空', 'silver': '鍍銀的\\\\玻璃壁', 'case': '塑膠外殼', 'pad': '軟墊', 'liq': '熱飲',
           'cold': '冰水', 'steel': '不銹鋼壁', 'lid': '填滿發泡膠\\\\的瓶蓋', 'polish': '拋光的表面', 'food': '熱湯'},
    'en': {'stop': 'plastic stopper', 'vac': 'vacuum', 'silver': 'silvered\\\\glass walls', 'case': 'plastic case', 'pad': 'soft pad', 'liq': 'hot drink',
           'cold': 'ice water', 'steel': 'stainless\\\\steel walls', 'lid': 'lid filled\\\\with foam', 'polish': 'polished surfaces', 'food': 'hot soup'},
}


def flask(L, labels=None, liquid='liq', steel=False):
    """真空瓶剖面（不按比例）。labels: dict 部分→字母（None 時寫名稱）。
    部分：stop, vac, silver, case, pad, liq。steel=True 時為不銹鋼真空杯（無外殼、無軟墊）。"""
    t = FL[L]
    b = PIC
    # 外殼
    if not steel:
        b += r'\draw[line width=1.0pt] (0.95,4.5) -- (0.1,4.5) -- (0.1,0) -- (3.3,0) -- (3.3,4.5) -- (2.45,4.5);'
        b += r'\fill[gray!45] (1.2,0.03) rectangle (2.2,0.5); \draw (1.2,0.03) rectangle (2.2,0.5);'
    # 液體
    b += r'\fill[gray!18] (0.65,0.75) -- (0.65,3.4) -- (2.75,3.4) -- (2.75,0.75) -- cycle;'
    # 雙層壁
    wopt = 'line width=1.5pt' if not steel else 'line width=1.8pt'
    b += r'\draw[%s] (1.0,4.95) -- (1.0,4.4) -- (0.4,4.0) -- (0.4,0.5) -- (3.0,0.5) -- (3.0,4.0) -- (2.4,4.4) -- (2.4,4.95);' % wopt
    b += r'\draw[%s] (1.2,4.95) -- (1.2,4.25) -- (0.65,3.85) -- (0.65,0.75) -- (2.75,0.75) -- (2.75,3.85) -- (2.2,4.25) -- (2.2,4.95);' % wopt
    b += r'\draw[%s] (1.0,4.95) -- (1.2,4.95) (2.2,4.95) -- (2.4,4.95);' % wopt
    # 瓶塞 / 瓶蓋
    if steel:
        b += r'\fill[gray!30] (0.85,4.95) rectangle (2.55,5.65); \draw[line width=0.9pt] (0.85,4.95) rectangle (2.55,5.65);'
        b += r'\fill[gray!60] (1.22,4.35) rectangle (2.18,4.95); \draw (1.22,4.35) rectangle (2.18,4.95);'
    else:
        b += r'\fill[gray!60] (1.22,4.3) rectangle (2.18,5.3); \draw[line width=0.8pt] (1.22,4.3) rectangle (2.18,5.3);'
    name = {'stop': t['lid'] if steel else t['stop'], 'vac': t['vac'], 'silver': t['polish'] if steel else t['silver'],
            'case': t['case'], 'pad': t['pad'], 'liq': t[liquid]}
    use = ['stop', 'vac', 'silver', 'liq'] + ([] if steel else ['case', 'pad'])
    if labels:
        use = [k for k in use if k in labels]
    T_ = lambda k: (labels[k] if labels else name[k])
    if 'stop' in use:
        b += lead(2.0, 5.15 if not steel else 5.4, 4.0, 5.15 if not steel else 5.4, T_('stop'))
    if 'case' in use:
        b += lead(3.3, 3.6, 4.0, 3.6, T_('case'))
    if 'liq' in use:
        b += lead(2.3, 2.0, 4.0, 2.0 if not steel else 2.2, T_('liq'))
    if 'pad' in use:
        b += lead(2.1, 0.27, 4.0, 0.6, T_('pad'))
    if 'vac' in use:
        b += lead(0.52, 2.6, -0.7, 2.6, T_('vac'), 'left')
    if 'silver' in use:
        b += lead(0.65, 1.3, -0.7, 1.3, T_('silver'), 'left')
        b += r'\draw[line width=0.4pt] (0.4,1.6) -- (-0.7,1.3);'
    return b + END


def greenhouse(L, vents=False):
    t = {'zh': {'s': '短波長輻射\\\\（可見光）', 'ir': '泥土發射的\\\\長波長紅外輻射', 'g': '玻璃', 'soil': '泥土', 'v': '通風窗'},
         'en': {'s': 'short-wavelength\\\\radiation (light)', 'ir': 'long-wavelength\\\\infrared from soil', 'g': 'glass', 'soil': 'soil', 'v': 'vent'}}[L]
    b = PIC + sun(0.3, 4.6)
    b += r'\fill[gray!35] (0.8,0) rectangle (6.6,-0.3); \draw (0.6,0) -- (6.8,0);'
    b += r'\node[below,inner sep=2pt] at (5.8,-0.3) {%s};' % t['soil']
    if vents:
        b += r'\draw[line width=1.3pt] (1.5,0) -- (1.5,2.0) -- (3.7,3.2) -- (4.4,2.818) (5.2,2.382) -- (5.9,2.0) -- (5.9,0);'
        b += r'\draw[line width=1.1pt] (4.4,2.818) -- (5.15,3.25);'
        b += lead(4.95, 3.13, 6.3, 3.6, t['v'])
    else:
        b += r'\draw[line width=1.3pt] (1.5,0) -- (1.5,2.0) -- (3.7,3.2) -- (5.9,2.0) -- (5.9,0);'
    b += ray(0.75, 4.25, 3.1, 0.0)
    b += r'\node[left,align=right,inner sep=2pt] at (1.05,2.9) {%s};' % t['s']
    b += wavy(3.9, 0.1, 4.75, 2.55)
    b += r'\draw[-{Stealth[length=2mm]},line width=0.7pt] (4.75,2.45) -- (5.1,1.4);'
    b += r'\node[right,align=left,inner sep=2pt] at (6.0,1.1) {%s};' % t['ir']
    b += r'\draw[line width=0.4pt] (4.35,1.3) -- (6.0,1.1);'
    b += lead(2.5, 2.44, 2.6, 3.6, t['g'], 'above')
    # 植物
    for x in (2.2, 5.2):
        b += r'\draw[line width=0.8pt] (%.2f,0) -- (%.2f,0.7); \draw[fill=gray!30] (%.2f,0.55) ellipse (0.2 and 0.1) (%.2f,0.45) ellipse (0.2 and 0.1);' % (x, x, x - 0.18, x + 0.18)
    return b + END


def earth(L):
    t = {'zh': {'in': '太陽的\\\\短波長輻射', 'out': '地面發射的\\\\長波長紅外輻射', 'atm': '大氣層（含溫室氣體）', 'gr': '地面', 'back': '部分紅外輻射\\\\被吸收後再發射回地面'},
         'en': {'in': 'short-wavelength\\\\radiation from the Sun', 'out': 'long-wavelength infrared\\\\from the ground', 'atm': 'atmosphere (with greenhouse gases)', 'gr': 'ground', 'back': 'part of the infrared is absorbed\\\\and re-emitted back to the ground'}}[L]
    b = PIC + sun(0.4, 4.2)
    b += r'\fill[gray!12] (0,1.6) rectangle (10.0,2.6); \draw[dashed] (0,2.6) -- (10.0,2.6);'
    b += r'\node[above left,inner sep=2pt,font=\footnotesize] at (8.6,2.6) {%s};' % t['atm']
    b += r'\fill[gray!40] (0,0) rectangle (10.0,0.3); \draw[line width=1pt] (0,0.3) -- (10.0,0.3); \node[below,inner sep=2pt] at (4.9,0) {%s};' % t['gr']
    b += ray(0.85, 3.85, 1.2, 0.3)
    b += r'\node[right,align=left,inner sep=3pt,font=\footnotesize] at (1.0,3.8) {%s};' % t['in']
    b += wavy(6.3, 0.35, 7.1, 2.05)
    b += wavy(7.25, 2.05, 8.0, 0.4)
    b += wavy(8.8, 0.35, 9.3, 3.4, amp=0.07, nwave=7)
    b += r'\node[above,inner sep=2pt,font=\footnotesize,align=center] at (9.3,3.4) {%s};' % t['out']
    b += r'\node[right,align=left,font=\footnotesize,inner sep=2pt] at (1.5,1.05) {%s};' % t['back']
    b += r'\draw[line width=0.4pt] (5.6,1.05) -- (7.55,1.25);'
    return b + END


def layers(L, lays, width=3.0, title=None, sides=None):
    """牆／衣物剖面。lays: [(厚度, fill, 標籤)] 由左至右；標籤用引線放下方。sides=(左, 右) 文字。"""
    b = PIC
    x = 0.0
    H = 2.6
    for i, (w, fill, lab) in enumerate(lays):
        b += r'\fill[%s] (%.3f,0) rectangle (%.3f,%.3f); \draw[line width=0.8pt] (%.3f,0) rectangle (%.3f,%.3f);' % (fill, x, x + w, H, x, x + w, H)
        if fill == 'dots':
            pass
        ly = -0.4 - 0.55 * (i % 2)
        b += r'\draw[line width=0.4pt] (%.3f,0.3) -- (%.3f,%.3f); \node[below,inner sep=1.5pt,align=center,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x + w / 2, x + w / 2, ly, x + w / 2, ly, pick(lab, L))
        x += w
    if sides:
        b += r'\node[left,align=right,inner sep=4pt] at (0,%.2f) {%s};' % (H / 2, pick(sides[0], L))
        b += r'\node[right,align=left,inner sep=4pt] at (%.3f,%.2f) {%s};' % (x, H / 2, pick(sides[1], L))
    return b + END


def graph(L, xr, yr, xlab, ylab, curves=(), u=0.3, notes=(), pts=(), dashed=(), lw=1.1):
    """xr=(x0,x1,每小格,標數間距)，yr 同。每小格 u cm × u cm（正方形）。curves=[[(x,y)...]]。"""
    x0, x1, xs, xl = xr
    y0, y1, ys, yl = yr
    X = lambda x: (x - x0) / xs * u
    Yc = lambda y: (y - y0) / ys * u
    W, H = X(x1), Yc(y1)
    b = PIC
    nx, ny = int(round((x1 - x0) / xs)), int(round((y1 - y0) / ys))
    kx, ky = int(round(xl / xs)), int(round(yl / ys))
    for i in range(nx + 1):
        b += r'\draw[%s] (%.3f,0) -- (%.3f,%.3f);' % ('gray!70,line width=0.4pt' if i % kx == 0 else 'gray!35,line width=0.2pt', i * u, i * u, H)
    for j in range(ny + 1):
        b += r'\draw[%s] (0,%.3f) -- (%.3f,%.3f);' % ('gray!70,line width=0.4pt' if j % ky == 0 else 'gray!35,line width=0.2pt', j * u, W, j * u)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.3f,0);' % (W + 0.45)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.3f);' % (H + 0.45)
    fmt = lambda v: ('%g' % round(v, 6))
    both0 = (x0 == 0 and y0 == 0)
    for i in range(kx if both0 else 0, nx + 1, kx):
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%s};' % (i * u, fmt(x0 + i * xs))
    for j in range(ky if both0 else 0, ny + 1, ky):
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (j * u, fmt(y0 + j * ys))
    if both0:
        b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    b += r'\node[right,inner sep=3pt] at (%.3f,0) {%s};' % (W + 0.45, pick(xlab, L))
    b += r'\node[above,inner sep=2pt] at (0,%.3f) {%s};' % (H + 0.45, pick(ylab, L))
    for c in curves:
        b += r'\draw[line width=%.1fpt] plot[smooth] coordinates {%s};' % (lw, ' '.join('(%.3f,%.3f)' % (X(x), Yc(y)) for x, y in c))
    for (xa, ya, xb, yb) in dashed:
        b += r'\draw[line width=0.7pt,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(xa), Yc(ya), X(xb), Yc(yb))
    for p in pts:
        b += r'\fill (%.3f,%.3f) circle (1.7pt);' % (X(p[0]), Yc(p[1]))
        if len(p) > 2:
            b += r'\node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (p[3], X(p[0]), Yc(p[1]), pick(p[2], L))
    for (x, y, tx, pos) in notes:
        b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (pos, X(x), Yc(y), pick(tx, L))
    return b + END


def table(L, rows, cw=1.5, hw=2.4, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node[align=center,font=\footnotesize] at (%.2f,%.2f) {%s};' % (hw / 2, y, pick(h, L))
        for c, v in enumerate(vals):
            b += r'\node[align=center,font=\footnotesize] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, pick(v, L))
    return b + END


def cooker(L):
    t = {'zh': {'sun': '太陽光', 'ref': '光亮的彎曲反射器', 'pot': '黑色的鍋'},
         'en': {'sun': 'sunlight', 'ref': 'shiny curved reflector', 'pot': 'black pot'}}[L]
    f = 1.6
    Y = lambda x: x * x / (4 * f)
    b = PIC
    pts = ' '.join('(%.3f,%.3f)' % (x / 10, Y(x / 10)) for x in range(-24, 25))
    b += r'\draw[line width=2pt] plot[smooth] coordinates {%s};' % pts
    for x in (-1.9, -1.1, 1.1, 1.9):
        b += ray(x, 3.4, x, Y(x), 'line width=0.7pt')
        b += ray(x, Y(x), 0.25 * (1 if x > 0 else -1) * 0.6, f - 0.05, 'line width=0.7pt')
    b += r'\fill[black] (-0.35,%.3f) rectangle (0.35,%.3f);' % (f - 0.05, f + 0.45)
    b += r'\draw[line width=0.8pt] (-0.45,%.3f) -- (0.45,%.3f);' % (f + 0.45, f + 0.45)
    b += r'\draw[line width=0.8pt] (0,%.3f) -- (0,0) (-0.5,-0.35) -- (0,0) -- (0.5,-0.35);' % (f - 0.05)
    b += r'\node[above,inner sep=2pt] at (0,3.4) {%s};' % t['sun']
    b += lead(2.3, Y(2.3), 3.0, 0.9, t['ref'])
    b += r'\node[above,inner sep=3pt] at (0,%.3f) {%s};' % (f + 0.45, t['pot'])
    return b + END


def fins(L):
    t = {'zh': {'f': '散熱片', 'c': '汽缸（燃料在內燃燒）', 'air': '空氣流過'},
         'en': {'f': 'cooling fins', 'c': 'cylinder (fuel burns inside)', 'air': 'air flows past'}}[L]
    b = PIC
    b += r'\fill[gray!35] (1.0,0) rectangle (2.2,3.2); \draw[line width=1pt] (1.0,0) rectangle (2.2,3.2);'
    for i in range(8):
        y = 0.2 + i * 0.4
        b += r'\fill[gray!15] (0,%.2f) rectangle (3.2,%.2f); \draw[line width=0.7pt] (0,%.2f) rectangle (3.2,%.2f);' % (y, y + 0.12, y, y + 0.12)
    b += r'\fill[gray!35] (1.0,0) rectangle (2.2,3.2); \draw[line width=1pt] (1.0,0) rectangle (2.2,3.2);'
    b += lead(3.2, 2.66, 4.0, 2.9, t['f']) + lead(2.2, 1.0, 4.0, 1.0, t['c'])
    for y in (0.6, 1.8):
        b += ray(-2.5, y + 0.06, -0.15, y + 0.06, 'line width=0.7pt')
    b += r'\node[above,inner sep=2pt] at (-1.35,2.0) {%s};' % t['air']
    return b + END


def pan(L):
    t = {'zh': {'P': 'P：銅底', 'Q': 'Q：不銹鋼鍋身', 'R': 'R：塑膠手柄', 'S': 'S：玻璃鍋蓋', 'st': '電爐'},
         'en': {'P': 'P: copper base', 'Q': 'Q: stainless steel body', 'R': 'R: plastic handle', 'S': 'S: glass lid', 'st': 'electric hob'}}[L]
    b = PIC
    b += r'\fill[gray!20] (0,0.2) rectangle (3.0,1.5);'
    b += r'\draw[line width=1.2pt] (0,1.8) -- (0,0.2) -- (3.0,0.2) -- (3.0,1.8);'
    b += r'\fill[gray!65] (0,0) rectangle (3.0,0.2); \draw (0,0) rectangle (3.0,0.2);'
    b += r'\fill[gray!55] (3.0,1.35) rectangle (4.6,1.6); \draw[line width=0.8pt] (3.0,1.35) rectangle (4.6,1.6);'
    b += r'\draw[line width=1pt] (-0.1,1.85) .. controls (0.8,2.2) and (2.2,2.2) .. (3.1,1.85); \draw[line width=1pt] (-0.1,1.85) -- (3.1,1.85);'
    b += r'\fill (1.5,2.13) rectangle (1.65,2.3); \fill (1.45,2.3) rectangle (1.7,2.38);'
    b += r'\fill[gray!80] (-0.2,-0.25) rectangle (3.2,-0.05); \node[below,inner sep=2pt] at (1.5,-0.25) {%s};' % t['st']
    b += lead(0.3, 0.1, -0.6, -0.4, t['P'], 'left')
    b += lead(0.0, 1.0, -0.6, 1.0, t['Q'], 'left')
    b += lead(4.3, 1.5, 4.6, 2.2, t['R'], 'above')
    b += lead(0.8, 2.05, 0.4, 2.8, t['S'], 'above')
    return b + END


def igloo(L):
    t = {'zh': {'w': '厚雪磚牆', 'e': '入口隧道（低於地台）', 'p': '睡覺的地台', 'out': '室外 $-30$ °C'},
         'en': {'w': 'thick walls of snow blocks', 'e': 'entrance tunnel (lower than the platform)', 'p': 'sleeping platform', 'out': 'outside $-30$ °C'}}[L]
    b = PIC
    b += r'\fill[gray!25] (0.3,0) arc[start angle=180,end angle=0,radius=2.8] -- (5.4,0) arc[start angle=0,end angle=180,radius=2.3] -- cycle;'
    b += r'\draw[line width=0.9pt] (0.3,0) arc[start angle=180,end angle=0,radius=2.8] (0.8,0) arc[start angle=180,end angle=0,radius=2.3];'
    b += r'\draw[line width=0.8pt] (-3.0,0) -- (-2.4,0) (-2.0,0) -- (1.0,0) (1.3,0) -- (5.4,0) (5.9,0) -- (7.0,0);'
    b += r'\draw[line width=0.9pt] (-2.0,0) -- (-2.0,-0.6) -- (1.0,-0.6) -- (1.0,0);'
    b += r'\draw[line width=0.9pt] (-2.4,0) -- (-2.4,-0.95) -- (1.3,-0.95) -- (1.3,0);'
    b += r'\fill[gray!50] (2.2,0) rectangle (4.8,0.9); \draw[line width=0.8pt] (2.2,0) rectangle (4.8,0.9);'
    b += lead(5.9, 1.8, 6.9, 2.5, t['w'])
    b += lead(-1.0, -0.78, -1.4, -1.5, t['e'], 'below')
    b += r'\node[above,inner sep=3pt] at (3.5,0.9) {%s};' % t['p']
    b += r'\node[above,inner sep=2pt] at (-1.6,0.2) {%s};' % t['out']
    return b + END


def wrapped(L, names, lid=True):
    """三個燒杯分別包上不同物料，各插一支溫度計。names: [標籤]。"""
    t = {'zh': {'lid': '紙板蓋', 'hw': '熱水'}, 'en': {'lid': 'card lid', 'hw': 'hot water'}}[L]
    b = PIC
    fills = ['gray!15', 'gray!40', 'gray!70']
    for i, nm in enumerate(names):
        x = i * 2.6
        b += r'\fill[%s] (%.2f,0) rectangle (%.2f,2.0) (%.2f,0) rectangle (%.2f,2.0);' % (fills[i], x - 0.18, x, x + 1.6, x + 1.78)
        b += r'\draw[line width=0.6pt] (%.2f,0) rectangle (%.2f,2.0) (%.2f,0) rectangle (%.2f,2.0);' % (x - 0.18, x, x + 1.6, x + 1.78)
        b += r'\fill[gray!12] (%.2f,0.02) rectangle (%.2f,1.5);' % (x + 0.02, x + 1.58)
        b += r'\draw[line width=0.9pt] (%.2f,2.1) -- (%.2f,0) -- (%.2f,0) -- (%.2f,2.1);' % (x, x, x + 1.6, x + 1.6)
        if lid:
            b += r'\fill[white] (%.2f,2.1) rectangle (%.2f,2.25); \draw (%.2f,2.1) rectangle (%.2f,2.25);' % (x - 0.25, x + 1.85, x - 0.25, x + 1.85)
        b += r'\fill[white] (%.2f,2.12) rectangle (%.2f,2.23);' % (x + 0.68, x + 0.92)
        b += thermometer(x + 0.8, 0.35, length=2.75, level=0.35)
        b += r'\node[below,inner sep=3pt] at (%.2f,0) {%s};' % (x + 0.8, pick(nm, L))
    b += lead(-0.2, 2.2, -0.7, 2.7, t['lid'], 'above')
    b += lead(0.3, 1.0, -0.7, 1.0, t['hw'], 'left')
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
_rng = random.Random(2404)
_LET = list('A' * 13 + 'B' * 12 + 'C' * 13 + 'D' * 12)
_rng.shuffle(_LET)
_li = [0]


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """wrong 依次為 @0、@1、@2；解說內 @C 為答案字母。"""
    if letter is None:
        letter = _LET[_li[0] % len(_LET)]
        _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    lets = [c for c in 'ABCD' if c != letter]
    for i in range(3):
        why_zh = why_zh.replace('@%d' % i, lets[i])
        why_en = why_en.replace('@%d' % i, lets[i])
    why_zh = why_zh.replace('@C', letter)
    why_en = why_en.replace('@C', letter)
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


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 課題 app：熱傳遞的應用 —— MC（33 題：易 10、中 17、難 6）
# =====================================================================
T = 'app'

# AM1 易：真空瓶 — 減少傳導及對流的部分
Q.append(mc(1,
    r'下圖顯示一個真空瓶的剖面。W、X、Y 和 Z 是真空瓶的四個部分。哪一部分主要減少熱經瓶身以傳導和對流方式傳遞？',
    r'The figure shows a cross-section of a vacuum flask. W, X, Y and Z are four parts of the flask. Which part mainly reduces energy transfer through the sides of the flask by conduction and convection?',
    'X', ['W', 'Y', 'Z'],
    r'X 是兩層玻璃壁之間的真空。傳導和對流都需要介質（粒子），真空中沒有粒子，所以兩者都大大減少。W（瓶塞）只減少經瓶口的熱傳遞；Y（鍍銀的玻璃壁）主要減少輻射；Z（外殼）主要用作保護。',
    r'X is the vacuum between the two glass walls. Both conduction and convection need a medium (particles); there are no particles in a vacuum, so both are greatly reduced. W (stopper) only reduces transfer through the mouth; Y (silvered walls) mainly reduces radiation; Z (case) is mainly for protection.',
    **figs(flask, labels={'stop': 'W', 'vac': 'X', 'silver': 'Y', 'case': 'Z'})))

# AM2 易：溫室玻璃
Q.append(mc(1,
    r'在晴朗的冬日，溫室內的空氣比室外溫暖得多。下列哪一項是主要原因？',
    r'On a sunny winter day, the air inside a greenhouse is much warmer than the air outside. Which of the following is the main reason?',
    ('玻璃讓太陽的短波長輻射進入，但阻擋溫室內物體發射的長波長紅外輻射離開', 'The glass lets short-wavelength radiation from the Sun in but blocks the long-wavelength infrared emitted by objects inside'),
    [('玻璃是良導體，把室外的熱傳導到室內', 'The glass is a good conductor and conducts heat from outside to inside'),
     ('玻璃把太陽的輻射全部反射到植物上', 'The glass reflects all the radiation from the Sun onto the plants'),
     ('溫室內的植物在日間產生大量的熱', 'The plants inside produce a large amount of heat during the day')],
    r'這是溫室效應：太陽溫度很高，發射的多是短波長輻射，可穿過玻璃；溫室內的泥土和植物溫度較低，發射長波長紅外輻射，大部分被玻璃吸收而不能直接離開。此外，玻璃也阻止暖空氣以對流方式散失。冬天室外較冷，@0 的方向錯誤；玻璃讓陽光透過而非全部反射（@1）；植物不是主要熱源（@2）。',
    r'This is the greenhouse effect: the very hot Sun emits mainly short-wavelength radiation, which passes through glass; the cooler soil and plants emit long-wavelength infrared, most of which is absorbed by the glass and cannot leave directly. The glass also stops warm air escaping by convection. Outside is colder in winter, so @0 has the wrong direction; glass transmits sunlight rather than reflecting it all (@1); the plants are not the main heat source (@2).'))

# AM3 易：屋頂玻璃纖維
Q.append(mc(1,
    r'屋頂的閣樓地面鋪了一層厚厚的玻璃纖維棉，可以減少屋內的熱經屋頂散失。玻璃纖維棉主要因為甚麼而成為良好的隔熱物料？',
    r'A thick layer of glass-fibre wool is laid on the loft floor under the roof to reduce energy loss from the house through the roof. Why is glass-fibre wool a good insulating material?',
    ('纖維之間困住大量空氣，空氣是熱的不良導體，而且被困住的空氣不能形成對流', 'It traps a lot of air between the fibres; air is a poor conductor and trapped air cannot form convection currents'),
    [('玻璃是熱的良導體，能把熱迅速帶走', 'Glass is a good conductor of heat and carries the heat away quickly'),
     ('纖維是白色的，能反射所有熱', 'The fibres are white and reflect all heat'),
     ('纖維之間是真空，熱不能通過', 'There is a vacuum between the fibres, so heat cannot pass through')],
    r'物料的隔熱能力主要來自被困住的空氣：空氣是不良導體，減少傳導；空氣被纖維分隔成小格，不能自由流動，減少對流。@0 與隔熱相反；@1 顏色只影響輻射，並非主要原因；@2 纖維之間是空氣而非真空。',
    r'The insulation comes mainly from the trapped air: air is a poor conductor, reducing conduction, and the air is divided into small pockets so it cannot circulate, reducing convection. @0 is the opposite of insulation; @1 colour only affects radiation and is not the main reason; @2 there is air, not a vacuum, between the fibres.'))

# AM4 易：散熱片
Q.append(mc(1,
    r'下圖顯示一台電單車引擎的汽缸，外面有很多金屬散熱片。散熱片的主要作用是甚麼？',
    r'The figure shows the cylinder of a motorcycle engine with many metal cooling fins on the outside. What is the main purpose of the fins?',
    ('增加與空氣接觸的表面面積，使引擎較快散熱', 'To increase the surface area in contact with the air so that the engine loses energy faster'),
    [('減少引擎與空氣接觸的表面面積', 'To reduce the surface area of the engine in contact with the air'),
     ('把空氣中的熱傳導到引擎', 'To conduct heat from the air to the engine'),
     ('阻止空氣流過引擎', 'To stop air from flowing past the engine')],
    r'散熱片令引擎外表面面積大增，經對流及輻射散熱的速率也增加。金屬是良導體，熱很快由汽缸傳導至散熱片。@0 與事實相反；@1 引擎比空氣熱，熱由引擎傳到空氣；@2 散熱需要空氣流過帶走熱。',
    r'The fins greatly increase the outer surface area, so the rate of energy loss by convection and radiation increases. Metal is a good conductor, so heat is conducted quickly from the cylinder to the fins. @0 is the opposite; @1 the engine is hotter than the air, so energy flows from the engine to the air; @2 air flowing past is needed to carry the energy away.',
    **figs(fins)))

# AM5 易：鍋具物料
Q.append(mc(1,
    r'一個煮食用的鍋有銅底和塑膠手柄。下列哪一項正確解釋這個設計？',
    r'A cooking pot has a copper base and a plastic handle. Which of the following correctly explains the design?',
    ('銅是良導體，熱能迅速傳到食物；塑膠是不良導體，手柄不會太燙', 'Copper is a good conductor so heat reaches the food quickly; plastic is a poor conductor so the handle does not get too hot'),
    [('銅是不良導體，可保存鍋底的熱；塑膠是良導體', 'Copper is a poor conductor and keeps the heat in the base; plastic is a good conductor'),
     ('銅能以對流把熱傳到食物；塑膠能阻止對流', 'Copper transfers heat to the food by convection; plastic stops convection'),
     ('銅能反射紅外輻射；塑膠能吸收紅外輻射', 'Copper reflects infrared radiation; plastic absorbs infrared radiation')],
    r'熱經鍋底以傳導方式由爐傳到食物，所以鍋底用良導體（銅）；手柄要減少傳導到手的熱，所以用不良導體（塑膠）。@0 把兩種物料的性質倒轉；@1 固體內不會有對流；@2 與鍋的設計目的無關。',
    r'Heat passes through the base to the food by conduction, so the base is a good conductor (copper); the handle should reduce conduction to the hand, so it is a poor conductor (plastic). @0 swaps the properties; @1 there is no convection in a solid; @2 is irrelevant to the design.'))

# AM6 易：發泡膠杯
Q.append(mc(1,
    r'外賣熱飲常用發泡膠（聚苯乙烯）杯盛載。發泡膠杯能使飲品保持溫熱，主要是因為',
    r'Hot takeaway drinks are often served in expanded polystyrene cups. A polystyrene cup keeps the drink hot mainly because',
    ('發泡膠內有很多困住空氣的小氣泡，是熱的不良導體', 'polystyrene contains many tiny bubbles of trapped air and is a poor conductor of heat'),
    [('發泡膠是白色的，能把飲品發射的輻射全部反射回去', 'polystyrene is white and reflects all the radiation from the drink back'),
     ('發泡膠會吸收飲品的熱並儲存起來', 'polystyrene absorbs and stores the heat from the drink'),
     ('發泡膠杯沒有對流，因為它是固體', 'there is no convection in the cup because it is a solid')],
    r'發泡膠的小氣泡困住空氣，空氣是不良導體，而且不能流動，所以經杯壁傳導（及杯外空氣的對流）的熱大減。@0 白色不能反射全部輻射，且不是主要原因；@1 隔熱物料是減慢熱傳遞，不是「儲熱」；@2 杯壁固體本身就沒有對流，這不能解釋保溫。',
    r'The bubbles trap air, which is a poor conductor and cannot circulate, so conduction through the wall (and hence convection outside) is greatly reduced. @0 white does not reflect all radiation and is not the main reason; @1 an insulator slows down energy transfer, it does not "store heat"; @2 a solid wall never has convection anyway, so this does not explain the insulation.'))

# AM7 易：防風膠條
Q.append(mc(1,
    r'冬天，屋主在門與門框之間的縫隙貼上防風膠條。這主要減少房間以哪一種方式散失熱？',
    r'In winter, a home owner fits draught strips to the gaps between a door and its frame. This mainly reduces energy loss from the room by which process?',
    ('對流', 'Convection'), [('傳導', 'Conduction'), ('輻射', 'Radiation'), ('蒸發', 'Evaporation')],
    r'縫隙讓房間的暖空氣流出、室外的冷空氣流入，熱隨空氣流動被帶走，這是對流。防風膠條封住縫隙，阻止空氣流動。@0 經固體門板的傳導不受膠條影響；@1 輻射不需要縫隙；@2 與縫隙無關。',
    r'Gaps let warm room air flow out and cold outside air flow in, carrying energy with the moving air: this is convection. Draught strips seal the gaps and stop the air flow. @0 conduction through the solid door is not affected; @1 radiation does not need gaps; @2 is unrelated to the gaps.'))

# AM8 易：企鵝擠在一起
Q.append(mc(1,
    r'在寒冷的南極，企鵝會緊緊擠在一起。從熱傳遞的角度看，這有甚麼好處？',
    r'In the cold Antarctic, penguins huddle closely together. From the point of view of heat transfer, what is the advantage?',
    ('每隻企鵝暴露在冷空氣中的表面面積減少，散失熱的速率降低', 'Each penguin has less surface area exposed to the cold air, so the rate of energy loss is reduced'),
    [('企鵝之間以傳導方式互相傳遞冷', 'The penguins transfer coldness to each other by conduction'),
     ('企鵝擠在一起可增加身體的表面面積', 'Huddling increases the surface area of their bodies'),
     ('企鵝的羽毛在擠壓下變成良導體', 'The feathers become good conductors when squeezed')],
    r'散熱速率與暴露的表面面積有關。擠在一起時，每隻企鵝只有一部分身體接觸冷空氣，經對流和輻射散失的熱都減少。@0「冷」不能傳遞；@1 是暴露的面積減少；@2 羽毛困住空氣，是不良導體。',
    r'The rate of energy loss depends on the exposed surface area. When huddled, only part of each body is exposed to the cold air, so losses by convection and radiation are reduced. @0 "coldness" cannot be transferred; @1 the exposed area decreases; @2 feathers trap air and are poor conductors.'))

# AM9 易：鋸屑藏冰
Q.append(mc(1,
    r'在沒有雪櫃的年代，人們把大塊的冰埋在厚厚的鋸木屑中，冰可以保存很多天。下列哪一項是最佳解釋？',
    r'Before refrigerators were available, large blocks of ice were buried in thick layers of sawdust and could be kept for many days. Which of the following is the best explanation?',
    ('鋸木屑和其間困住的空氣都是不良導體，減慢熱由外面傳到冰塊', 'Sawdust and the air trapped in it are poor conductors, which slows down energy transfer from the surroundings to the ice'),
    [('鋸木屑把冰的冷保存起來', 'The sawdust keeps the coldness of the ice in'),
     ('鋸木屑是良導體，把熱迅速帶離冰塊', 'Sawdust is a good conductor and carries heat away from the ice quickly'),
     ('鋸木屑會產生冷，令冰不會熔化', 'The sawdust produces coldness so the ice does not melt')],
    r'外面較暖，熱由外面流入冰塊。鋸木屑及其間的空氣是不良導體，而空氣被困住不能對流，所以流入冰塊的熱很慢，冰熔化得很慢。@0、@2 錯誤地把「冷」當作可以保存或產生的東西；@1 鋸木屑是不良導體。',
    r'The surroundings are warmer, so energy flows into the ice. Sawdust and the trapped air are poor conductors, and the trapped air cannot circulate, so energy flows in very slowly and the ice melts slowly. @0 and @2 wrongly treat "coldness" as something that can be kept or produced; @1 sawdust is a poor conductor.'))

# AM10 易：真空瓶外殼溫度
Q.append(mc(1,
    r'一個真空瓶盛有 90 °C 的熱湯，數小時後，真空瓶的塑膠外殼摸起來仍然和室溫差不多。這表示',
    r'A vacuum flask contains hot soup at 90 °C. After several hours, its plastic case still feels at about room temperature. This shows that',
    ('只有很少的熱由熱湯傳到外殼', 'very little energy is transferred from the soup to the case'),
    [('熱湯的溫度一直保持 90 °C', 'the soup stays at 90 °C all the time'),
     ('外殼是良導體，把熱迅速散失', 'the case is a good conductor and loses heat quickly'),
     ('熱湯沒有任何內能', 'the soup has no internal energy')],
    r'真空及鍍銀表面令經瓶壁傳出的熱很少，所以外殼的溫度幾乎不上升。@0 熱湯仍會慢慢冷卻（主要經瓶塞散熱）；@1 塑膠是不良導體，而且若外殼熱得快，摸起來會較暖；@2 任何物體都有內能。',
    r'The vacuum and silvered surfaces allow very little energy through the walls, so the case hardly warms up. @0 the soup still cools slowly (mainly through the stopper); @1 plastic is a poor conductor, and a case receiving a lot of energy would feel warm; @2 every object has internal energy.'))

# AM11 中：真空瓶盛冰水 — 鍍銀表面
Q.append(mc(2,
    r'夏天，一名學生用真空瓶盛冰水。下列哪一項正確描述真空瓶鍍銀表面的作用？',
    r'In summer, a student uses a vacuum flask to keep ice water cold. Which of the following correctly describes the role of the silvered surfaces of the flask?',
    ('把較暖的外壁發射的紅外輻射反射回外面，減少輻射進入冰水', 'They reflect infrared emitted by the warmer outer wall back outwards, reducing radiation reaching the ice water'),
    [('把冰水的冷反射回瓶內', 'They reflect the coldness of the ice water back into the flask'),
     ('吸收外面的紅外輻射並傳給冰水', 'They absorb infrared from outside and pass it to the ice water'),
     ('鍍銀表面只對熱飲有用，對冰水沒有作用', 'They only work for hot drinks and have no effect on ice water')],
    r'外面較暖，熱由外面流向冰水。外壁溫度較高，向內發射紅外輻射；鍍銀表面是良好的反射體和不良的吸收體，把輻射反射回外面，所以進入冰水的熱減少。@0「冷」不是能量；@1 光亮表面是不良吸收體；@2 鍍銀表面不論熱傳遞方向都能減少輻射。',
    r'The surroundings are warmer, so energy flows towards the ice water. The warmer outer wall emits infrared inwards; the silvered surfaces are good reflectors and poor absorbers, so they reflect it back outwards and less energy reaches the ice water. @0 "coldness" is not energy; @1 shiny surfaces are poor absorbers; @2 silvered surfaces reduce radiation whichever way the energy flows.'))

# AM12 中：真空瓶各部分配對
Q.append(mc(2,
    r'下圖顯示一個真空瓶的剖面。下列哪一項正確配對部分 P 和部分 Q 主要減少的熱傳遞方式？',
    r'The figure shows a cross-section of a vacuum flask. Which of the following correctly matches the main mode(s) of heat transfer reduced by part P and by part Q?',
    ('P：經瓶口的傳導和對流；Q：輻射', 'P: conduction and convection through the mouth; Q: radiation'),
    [('P：輻射；Q：傳導和對流', 'P: radiation; Q: conduction and convection'),
     ('P：只有傳導；Q：對流', 'P: conduction only; Q: convection'),
     ('P：經瓶口的傳導和對流；Q：傳導', 'P: conduction and convection through the mouth; Q: conduction')],
    r'P 是塑膠瓶塞：塑膠是不良導體，減少傳導；瓶塞封住瓶口，阻止熱空氣離開，減少對流。Q 是鍍銀的玻璃壁：光亮表面是不良的發射體和良好的反射體，減少輻射。@0 把兩者倒轉；@1 漏了瓶塞阻止對流，而鍍銀表面不是針對對流；@2 鍍銀表面針對的是輻射。',
    r'P is the plastic stopper: plastic is a poor conductor, reducing conduction, and it seals the mouth so warm air cannot escape, reducing convection. Q is the silvered glass wall: shiny surfaces are poor emitters and good reflectors, reducing radiation. @0 swaps them; @1 misses that the stopper stops convection, and the silvered surface does not target convection; @2 the silvered surface targets radiation.',
    **figs(flask, labels={'stop': 'P', 'silver': 'Q'})))

# AM13 中：不銹鋼真空杯 — 兩壁只在瓶口相連
Q.append(mc(2,
    r'不銹鋼真空杯的兩層鋼壁之間是真空，兩層鋼壁只在杯口處相連。從熱傳遞的角度看，為甚麼兩層鋼壁不在其他地方相連？',
    r'A stainless steel vacuum bottle has a vacuum between its two steel walls, and the walls are joined only at the mouth. From the point of view of heat transfer, why are the walls not joined anywhere else?',
    ('鋼是良導體，若在其他地方相連，熱會經連接處以傳導方式散失', 'Steel is a good conductor; any other joint would let energy escape through it by conduction'),
    [('相連的地方會產生對流', 'Any joint would produce convection'),
     ('相連的地方會吸收較多紅外輻射', 'Any joint would absorb more infrared radiation'),
     ('鋼壁相連會令真空消失', 'Joining the walls would remove the vacuum')],
    r'真空本身幾乎不讓熱以傳導或對流通過，但兩層鋼壁若直接相連，熱便可經金屬連接處以傳導方式由內壁傳到外壁。所以連接處愈少愈好，只留杯口一處。@0 固體內沒有對流；@1 與連接處無關；@2 只要密封，真空仍然存在。',
    r'The vacuum itself lets almost no energy through by conduction or convection, but a direct metal joint between the walls would conduct heat from the inner wall to the outer wall. So joints are kept to a minimum: only at the mouth. @0 there is no convection in a solid; @1 is unrelated to the joints; @2 the vacuum remains as long as it is sealed.',
    **figs(flask, steel=True)))

# AM14 中：太陽能熱水器判斷
Q.append(mc(2,
    r'天台上的太陽能熱水器有一塊集熱板：水在塗上啞黑色的金屬管中流動，集熱板上面蓋着一塊玻璃，下面有一層發泡膠。下列哪些敘述正確？\\(1) 啞黑色的金屬管是良好的輻射吸收體。\\(2) 玻璃蓋板令集熱板內出現與溫室相似的效應。\\(3) 發泡膠層減少集熱板底部以傳導散失的熱。',
    r'A solar water heater on a rooftop has a collector panel: water flows through metal pipes painted matt black, a sheet of glass covers the top of the panel, and there is a layer of expanded polystyrene underneath. Which of the following statements are correct?\\(1) The matt black metal pipes are good absorbers of radiation.\\(2) The glass cover produces an effect similar to that in a greenhouse inside the panel.\\(3) The polystyrene layer reduces energy lost from the bottom of the panel by conduction.',
    st('123'), [st('12'), st('13'), st('23')],
    r'(1) 啞黑色表面是良好的吸收體，金屬管又是良導體，把熱傳給水。(2) 玻璃讓太陽的短波長輻射進入，但阻擋板內較冷物體發射的長波長紅外輻射離開，亦阻止暖空氣對流散失。(3) 發泡膠困住空氣，是不良導體。三句都正確。',
    r'(1) A matt black surface is a good absorber, and metal is a good conductor that passes the energy to the water. (2) Glass lets short-wavelength solar radiation in but blocks long-wavelength infrared from the cooler objects inside, and also stops warm air escaping by convection. (3) Polystyrene traps air and is a poor conductor. All three are correct.'))

# AM15 中：太陽爐
Q.append(mc(2,
    r'下圖顯示一個太陽爐：彎曲的反射器把太陽光集中到鍋上。下列哪一項正確解釋反射器和鍋的設計？',
    r'The figure shows a solar cooker: a curved reflector concentrates sunlight onto a pot. Which of the following correctly explains the design of the reflector and the pot?',
    ('反射器光亮，是良好的反射體；鍋是黑色的，是良好的吸收體', 'The reflector is shiny so it is a good reflector; the pot is black so it is a good absorber'),
    [('反射器光亮，是良好的吸收體；鍋是黑色的，是良好的反射體', 'The reflector is shiny so it is a good absorber; the pot is black so it is a good reflector'),
     ('反射器光亮，以傳導把熱傳給鍋；鍋是黑色的，可減少對流', 'The reflector is shiny and conducts heat to the pot; the pot is black to reduce convection'),
     ('反射器光亮，是良好的發射體；鍋是黑色的，是不良的吸收體', 'The reflector is shiny so it is a good emitter; the pot is black so it is a poor absorber')],
    r'光亮表面是良好的反射體，能把大部分太陽輻射反射到鍋上；黑色表面是良好的吸收體，鍋吸收輻射後溫度上升。@0 把反射體和吸收體倒轉；@1 反射器與鍋並不接觸，能量經輻射傳遞；@2 光亮表面是不良的發射體，黑色表面是良好的吸收體。',
    r'A shiny surface is a good reflector, sending most of the solar radiation onto the pot; a black surface is a good absorber, so the pot heats up. @0 swaps reflector and absorber; @1 the reflector does not touch the pot, so the energy travels by radiation; @2 shiny surfaces are poor emitters and black surfaces are good absorbers.',
    **figs(cooker)))

# AM16 中：冰屋判斷
Q.append(mc(2,
    r'下圖顯示一間冰屋的剖面。冰屋內有人時，屋內溫度可比室外高很多。下列哪些敘述正確？\\(1) 雪內困住了很多空氣，所以雪牆是不良導體。\\(2) 入口隧道低於地台，屋內較暖的空氣不易經入口以對流方式流走。\\(3) 地台位置較高，因為冷空氣上升到屋頂。',
    r'The figure shows a cross-section of an igloo. When people are inside, it can be much warmer inside than outside. Which of the following statements are correct?\\(1) Snow contains a lot of trapped air, so the snow walls are poor conductors.\\(2) The entrance tunnel is lower than the platform, so the warmer air inside does not easily flow out through the entrance by convection.\\(3) The platform is high because cold air rises to the roof.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 正確：雪困住大量空氣，導熱很差。(2) 正確：暖空氣密度較小，留在屋內上方，不會向下經隧道流出；冷空氣也留在較低的隧道中。(3) 錯：是暖空氣上升、冷空氣下沉，地台高是因為上方的空氣較暖。',
    r'(1) Correct: snow traps a lot of air and conducts poorly. (2) Correct: warm air is less dense and stays high inside; it does not flow down and out through the tunnel, while cold air stays in the low tunnel. (3) Wrong: warm air rises and cold air sinks; the platform is high because the air higher up is warmer.',
    **figs(igloo)))

# AM17 中：地球溫室效應
Q.append(mc(2,
    r'下列哪些關於地球溫室效應的敘述正確？\\(1) 太陽發射的輻射大多是短波長輻射，可穿過大氣層到達地面。\\(2) 地面溫度比太陽低得多，發射的主要是長波長紅外輻射。\\(3) 二氧化碳等溫室氣體吸收地面發射的部分紅外輻射，再把部分能量發射回地面。',
    r'Which of the following statements about the greenhouse effect of the Earth are correct?\\(1) Most of the radiation from the Sun is of short wavelength and passes through the atmosphere to the ground.\\(2) The ground is much cooler than the Sun and emits mainly long-wavelength infrared.\\(3) Greenhouse gases such as carbon dioxide absorb part of the infrared emitted by the ground and re-emit part of the energy back to the ground.',
    st('123'), [st('13'), st('23'), st('3')],
    r'三句都正確。溫度越高的物體發射的輻射波長越短：太陽的輻射大多可穿過大氣層；地面發射長波長紅外輻射，部分被溫室氣體吸收後再發射回地面，使地面保持較暖。',
    r'All three are correct. Hotter objects emit shorter wavelengths: most solar radiation passes through the atmosphere; the ground emits long-wavelength infrared, part of which is absorbed by greenhouse gases and re-emitted back to the ground, keeping the ground warmer.',
    **figs(earth)))

# AM18 中：雙層玻璃空氣層不宜太闊
Q.append(mc(2,
    r'雙層玻璃窗的兩塊玻璃之間有一層密封的空氣。若把空氣層的厚度由 12 mm 增至 60 mm，隔熱效果反而變差。下列哪一項是最可能的原因？',
    r'A double-glazed window has a sealed layer of air between its two panes. If the thickness of the air layer is increased from 12 mm to 60 mm, the insulation becomes worse. Which of the following is the most likely reason?',
    ('空氣層太闊時，空氣可在兩塊玻璃之間形成對流，把熱由暖的玻璃帶到冷的玻璃', 'In a wide gap, convection currents can form between the panes and carry energy from the warm pane to the cold pane'),
    [('空氣層愈厚，空氣的導熱能力愈好', 'The thicker the air layer, the better air conducts'),
     ('空氣層愈厚，輻射愈不能穿過', 'The thicker the air layer, the less radiation can pass through'),
     ('空氣層太闊時，空氣變成真空', 'When the gap is wide, the air becomes a vacuum')],
    r'空氣層薄時，空氣幾乎不能流動，只能以傳導（很慢）傳熱。空氣層太闊時，靠近暖玻璃的空氣上升、靠近冷玻璃的空氣下沉，形成對流，把熱帶過去，所以散熱增加。@0 空氣的導熱能力不隨厚度改變；@1 若如此隔熱應更好，與題意不符；@2 沒有根據。',
    r'In a thin gap the air can hardly move and transfers energy only by (slow) conduction. In a wide gap, air near the warm pane rises and air near the cold pane sinks, forming convection currents that carry energy across, so the loss increases. @0 the conducting ability of air does not depend on thickness; @1 would make insulation better, contrary to the question; @2 has no basis.'))

# AM19 中：住宅散熱數據
rows = [('roof', 'Roof', '屋頂', 26), ('wall', 'Walls', '牆壁', 33), ('win', 'Windows', '窗', 18), ('floor', 'Floor', '地板', 9), ('dr', 'Draughts', '門窗縫隙', 14)]
assert sum(r[3] for r in rows) == 100
Q.append(mc(2,
    r'下表顯示冬天一間房屋經各部分散失的熱佔總散熱量的百分比。下列哪一項措施最能減少房屋散失的熱？（假設每項措施都能把該部分的散熱減少一半。）',
    r'The table shows the percentage of the total energy loss from a house in winter through each part. Which of the following measures would reduce the energy loss from the house the most? (Assume that each measure halves the loss through that part.)',
    ('在外牆的空心牆內注入發泡膠', 'Filling the cavity walls with foam'),
    [('在屋頂閣樓鋪上玻璃纖維棉', 'Laying glass-fibre wool in the loft'),
     ('把窗改為雙層玻璃窗', 'Replacing the windows with double glazing'),
     ('在門窗的縫隙貼上防風膠條', 'Fitting draught strips to gaps around doors and windows')],
    r'每項措施把該部分的散熱減半，所以減少的百分比是：牆 $33\div2=16.5$\%、屋頂 13\%、窗 9\%、縫隙 7\%。經牆散失的最多，所以處理牆的效果最大。',
    r'Each measure halves the loss through that part, so the reductions are: walls $33\div2=16.5$\%, roof 13\%, windows 9\%, gaps 7\%. The walls lose the most, so treating the walls has the greatest effect.',
    **figs(table, [({'zh': '部分', 'en': 'Part'}, [{'zh': r[2], 'en': r[1]} for r in rows]),
                   ({'zh': '佔總散熱量', 'en': r'\% of total loss'}, ['%d\\%%' % r[3] for r in rows])], cw=1.6, hw=2.0)))

# AM20 中：消防衣
Q.append(mc(2,
    r'消防員的防護衣外層是光亮的鍍鋁布料，內層是厚厚的隔熱纖維。下列哪一項正確描述兩層的主要作用？',
    r"A firefighter's protective suit has a shiny aluminised outer layer and a thick inner layer of insulating fibres. Which of the following correctly describes the main function of each layer?",
    ('外層反射火焰的紅外輻射；內層困住空氣，減少傳導', 'The outer layer reflects infrared from the fire; the inner layer traps air and reduces conduction'),
    [('外層吸收火焰的紅外輻射；內層把熱傳導給身體', 'The outer layer absorbs infrared from the fire; the inner layer conducts heat to the body'),
     ('外層減少對流；內層反射紅外輻射', 'The outer layer reduces convection; the inner layer reflects infrared'),
     ('外層把熱傳導走；內層發射紅外輻射', 'The outer layer conducts heat away; the inner layer emits infrared')],
    r'火場中大量熱以輻射傳遞，光亮的鍍鋁表面是良好的反射體、不良的吸收體；纖維之間困住空氣，是不良導體，並阻止對流，減慢熱傳到身體。@0 光亮表面是不良吸收體，內層要阻止熱傳到身體；@1 兩層的作用倒轉了；@2 與保護身體的目的不符。',
    r'Much of the energy in a fire is transferred by radiation; a shiny aluminised surface is a good reflector and poor absorber. The fibres trap air, a poor conductor that also cannot convect, slowing energy transfer to the body. @0 shiny surfaces are poor absorbers, and the inner layer must stop heat reaching the body; @1 swaps the functions; @2 does not protect the body.'))

# AM21 中：熱水爐保溫套
Q.append(mc(2,
    r'一個熱水爐的水缸外面包上一件厚厚的保溫套，保溫套的外表面是光亮的銀色。下列哪些敘述正確？\\(1) 保溫套內的物料困住空氣，減少以傳導散失的熱。\\(2) 光亮的外表面是不良的輻射發射體，減少以輻射散失的熱。\\(3) 包上保溫套後，水缸散熱的速率減少，所以熱水爐要用較少電能保持水溫。',
    r'The water tank of a water heater is wrapped in a thick insulating jacket whose outer surface is shiny silver. Which of the following statements are correct?\\(1) The material of the jacket traps air, reducing energy loss by conduction.\\(2) The shiny outer surface is a poor emitter of radiation, reducing energy loss by radiation.\\(3) With the jacket, the tank loses energy at a lower rate, so less electrical energy is needed to keep the water hot.',
    st('123'), [st('12'), st('1'), st('23')],
    r'(1) 困住的空氣是不良導體。(2) 光亮表面是不良的發射體。(3) 保持水溫時，熱水爐供應能量的速率要等於散熱的速率；散熱減少，用電也減少。三句都正確。',
    r'(1) Trapped air is a poor conductor. (2) Shiny surfaces are poor emitters. (3) To keep the water temperature steady, the heater must supply energy at the same rate as it is lost; less loss means less electrical energy. All three are correct.'))

# AM22 中：多層薄衣
Q.append(mc(2,
    r'在寒冷的天氣，穿三件薄衣服通常比只穿一件總厚度相同的厚衣服更保暖。下列哪一項是最佳解釋？',
    r'In cold weather, wearing three thin layers of clothing is usually warmer than wearing one thick garment of the same total thickness. Which of the following is the best explanation?',
    ('衣服之間多了幾層被困住的空氣，空氣是不良導體', 'There are extra layers of trapped air between the garments, and air is a poor conductor'),
    [('薄衣服的布料導熱能力較好', 'Thin fabric conducts heat better'),
     ('薄衣服能把身體的熱反射回去', 'Thin garments reflect body heat back'),
     ('三件衣服的表面面積較大，散熱較快', 'Three garments have a larger surface area, so they lose heat faster')],
    r'每兩層衣服之間都困住一層空氣，空氣是不良導體且不能自由流動，所以多層衣服的總隔熱效果較好。@0 若導熱好便不保暖；@1 一般布料不是良好的反射體；@2 散熱較快會令人較冷，與題意相反。',
    r'A layer of air is trapped between each pair of garments; air is a poor conductor and cannot move freely, so several layers insulate better overall. @0 better conduction would make it colder; @1 ordinary fabric is not a good reflector; @2 faster loss would make the person colder, contrary to the question.'))

# AM23 中：空心牆注入發泡膠
Q.append(mc(2,
    r'下圖顯示一幅空心牆的剖面：兩層磚牆之間原本是空氣，後來注入了發泡膠。注入發泡膠後，經牆散失的熱減少，主要是因為',
    r'The figure shows a cross-section of a cavity wall. The gap between the two brick walls originally contained air and was later filled with foam. After filling, less energy is lost through the wall mainly because',
    ('空氣被分隔在發泡膠的小氣泡內，不能形成對流', 'the air is divided into small bubbles in the foam and cannot form convection currents'),
    [('發泡膠是良導體，把熱傳回室內', 'foam is a good conductor and conducts heat back indoors'),
     ('發泡膠把牆內的空氣全部抽走，變成真空', 'the foam removes all the air from the wall, forming a vacuum'),
     ('發泡膠令磚塊變成不良導體', 'the foam makes the bricks poor conductors')],
    r'空心牆內的空氣雖然是不良導體，但空間較大，空氣可在暖的內牆和冷的外牆之間形成對流。注入發泡膠後，空氣被困在小氣泡中，不能對流，散熱減少。@0 發泡膠是不良導體；@1 發泡膠內仍有空氣；@2 磚的性質不變。',
    r'Although air is a poor conductor, the cavity is wide enough for convection currents between the warm inner wall and the cold outer wall. Foam traps the air in small bubbles so it cannot convect, reducing the loss. @0 foam is a poor conductor; @1 there is still air in the foam; @2 the bricks are unchanged.',
    **figs(layers, [(0.8, 'gray!50', {'zh': '磚', 'en': 'brick'}), (0.7, 'gray!10', {'zh': '發泡膠', 'en': 'foam'}), (0.8, 'gray!50', {'zh': '磚', 'en': 'brick'})],
           sides=({'zh': '室外', 'en': 'outside'}, {'zh': '室內', 'en': 'inside'}))))

# AM24 中：北極熊
Q.append(mc(2,
    r'北極熊的毛是中空的透明細管，毛下的皮膚是黑色的。下列哪些敘述正確？\\(1) 毛之間及中空毛內困住空氣，減少以傳導散失的熱。\\(2) 黑色的皮膚是良好的吸收體，可吸收透過毛的太陽輻射。\\(3) 黑色的皮膚是不良的發射體，可減少以輻射散失的熱。',
    r'The fur of a polar bear consists of hollow, transparent hairs, and the skin under the fur is black. Which of the following statements are correct?\\(1) Air trapped between and inside the hollow hairs reduces energy loss by conduction.\\(2) The black skin is a good absorber and absorbs solar radiation that passes through the fur.\\(3) The black skin is a poor emitter, which reduces energy loss by radiation.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1)、(2) 正確。(3) 錯：黑色表面是良好的吸收體，同時也是良好的發射體；北極熊減少散熱主要靠厚毛困住空氣。',
    r'(1) and (2) are correct. (3) is wrong: a black surface is a good absorber and also a good emitter; the polar bear reduces loss mainly through the air trapped in its thick fur.'))

# AM25 中：散熱器黑色
Q.append(mc(2,
    r'電腦處理器上裝有鋁製散熱器，散熱器有很多薄片並塗上啞黑色。下列哪一項正確解釋為何塗上啞黑色？',
    r'An aluminium heat sink with many thin fins is fitted on a computer processor and is painted matt black. Which of the following explains why it is painted matt black?',
    ('啞黑色表面是良好的輻射發射體，可增加以輻射散失的熱', 'A matt black surface is a good emitter of radiation, increasing energy loss by radiation'),
    [('啞黑色表面是良好的吸收體，可吸收處理器的熱', 'A matt black surface is a good absorber and absorbs heat from the processor'),
     ('啞黑色表面可減少對流', 'A matt black surface reduces convection'),
     ('啞黑色表面是良導體', 'A matt black surface is a good conductor')],
    r'散熱器要把熱盡快散到周圍，啞黑色表面是良好的發射體，令輻射散熱增加。熱由處理器到散熱器是靠傳導（@0 不對）；顏色不影響對流（@1）及傳導（@2）。',
    r'The heat sink must lose energy to the surroundings quickly; a matt black surface is a good emitter, increasing radiation. Energy reaches the heat sink from the processor by conduction (so @0 is wrong); colour does not affect convection (@1) or conduction (@2).'))

# AM26 中：鍋的部件判斷
Q.append(mc(2,
    r'下圖顯示一個放在電爐上的鍋。下列哪些敘述正確？\\(1) P 用銅造，因為銅是良導體。\\(2) R 用塑膠造，因為塑膠是不良導體。\\(3) 蓋上 S 可減少熱以對流方式隨熱空氣離開鍋。',
    r'The figure shows a pot on an electric hob. Which of the following statements are correct?\\(1) P is made of copper because copper is a good conductor.\\(2) R is made of plastic because plastic is a poor conductor.\\(3) Putting on S reduces energy carried away from the pot by convection of hot air.',
    st('123'), [st('12'), st('2'), st('13')],
    r'(1) 熱以傳導經鍋底傳到食物，銅是良導體。(2) 塑膠手柄減少熱傳到手。(3) 鍋蓋阻止熱空氣和水蒸氣上升離開，減少對流散熱。三句都正確。',
    r'(1) Energy reaches the food through the base by conduction; copper is a good conductor. (2) A plastic handle reduces conduction to the hand. (3) The lid stops hot air and vapour rising away, reducing convection losses. All three are correct.',
    **figs(pan)))

# AM27 中：沙漠白色寬鬆長袍
Q.append(mc(2,
    r'在炎熱的沙漠，當地人常穿寬鬆的白色長袍。下列哪些敘述正確？\\(1) 白色表面能反射大部分太陽輻射，減少吸收。\\(2) 長袍遮蓋皮膚，減少皮膚直接吸收太陽輻射。\\(3) 白色長袍是良導體，可把身體的熱傳導走。',
    r'In a hot desert, local people often wear loose white robes. Which of the following statements are correct?\\(1) A white surface reflects most of the solar radiation and absorbs less.\\(2) The robe covers the skin, reducing the solar radiation absorbed directly by the skin.\\(3) A white robe is a good conductor and conducts heat away from the body.',
    st('12'), [st('1'), st('123'), st('23')],
    r'(1)、(2) 正確。(3) 錯：布料困住空氣，是不良導體；顏色與導熱能力無關。',
    r'(1) and (2) are correct. (3) is wrong: fabric traps air and is a poor conductor; colour has nothing to do with conduction.'))

# AM28 難：溫室 — 波長判斷
Q.append(mc(3,
    r'一名學生說：「玻璃讓光通過，所以溫室內泥土發射的紅外輻射也會全部通過玻璃離開。」下列哪一項最能指出這句說話的錯誤？',
    r'A student says, "Glass lets light through, so the infrared emitted by the soil in a greenhouse will also pass out through the glass completely." Which of the following best identifies the mistake?',
    ('泥土溫度低，發射的是長波長紅外輻射，大部分被玻璃吸收，不能直接穿過', 'The soil is cool and emits long-wavelength infrared, most of which is absorbed by glass and cannot pass straight through'),
    [('泥土不會發射任何輻射', 'The soil does not emit any radiation'),
     ('紅外輻射需要介質才能傳播，所以不能通過玻璃', 'Infrared needs a medium to travel, so it cannot pass through glass'),
     ('玻璃把所有輻射反射，包括陽光', 'Glass reflects all radiation, including sunlight')],
    r'玻璃對不同波長的輻射有不同的透過程度：它讓太陽發出的短波長輻射通過，但吸收溫度較低物體發射的長波長紅外輻射。@0 任何物體都會發射輻射；@1 輻射不需要介質；@2 若玻璃反射陽光，溫室內便不會變暖。',
    r'Glass transmits different wavelengths differently: it lets the short-wavelength radiation from the Sun through but absorbs the long-wavelength infrared emitted by cooler objects. @0 every object emits radiation; @1 radiation needs no medium; @2 if glass reflected sunlight, the greenhouse would not warm up.',
    **figs(greenhouse)))

# AM29 難：真空瓶盛冰水的判斷
Q.append(mc(3,
    r'夏天，一個真空瓶盛有冰水，瓶外空氣溫度為 32 °C。下列哪些敘述正確？\\(1) 淨熱傳遞的方向是由外面進入冰水。\\(2) 真空瓶中的真空阻止冰水內部出現對流。\\(3) 大部分進入瓶內的熱是經瓶塞以傳導方式傳入的。',
    r'In summer, a vacuum flask contains ice water and the air outside is at 32 °C. Which of the following statements are correct?\\(1) The net energy transfer is from the outside into the ice water.\\(2) The vacuum in the flask stops convection within the ice water.\\(3) Most of the energy that enters the flask passes through the stopper by conduction.',
    st('13'), [st('12'), st('23'), st('123')],
    r'(1) 正確：熱由溫度高的地方流向溫度低的地方。(2) 錯：真空在兩層玻璃壁之間，阻止的是經瓶壁的傳導和對流，瓶內液體本身仍可有對流。(3) 正確：瓶壁經真空和鍍銀處理後傳熱很少，熱主要經瓶塞和瓶頸傳導。',
    r'(1) Correct: energy flows from higher to lower temperature. (2) Wrong: the vacuum is between the glass walls and stops conduction and convection through the walls; convection can still occur within the liquid. (3) Correct: with the vacuum and silvering, little passes through the walls, so most enters by conduction through the stopper and neck.'))

# AM30 難：保冰箱設計比較
cb = [('X', ('白色', 'white'), ('發泡膠', 'polystyrene'), ('有', 'yes')),
      ('Y', ('黑色', 'black'), ('發泡膠', 'polystyrene'), ('有', 'yes')),
      ('Z', ('白色', 'white'), ('薄鋁片', 'thin aluminium'), ('有', 'yes')),
      ('W', ('白色', 'white'), ('發泡膠', 'polystyrene'), ('沒有', 'no'))]
Q.append(mc(3,
    r'一名學生要選一個保冰箱在陽光下保存冰塊。下表列出四個保冰箱的設計，它們的大小相同。哪一個最能保存冰塊？',
    r'A student wants to choose a cool box to keep ice in the sunshine. The table lists the designs of four cool boxes of the same size. Which one keeps the ice best?',
    'X', ['Y', 'Z', 'W'],
    r'要減少熱流入：外表白色反射太陽輻射（Y 是黑色，吸收較多）；箱壁用發泡膠，困住空氣，是不良導體（Z 用鋁片，是良導體）；有蓋可阻止暖空氣進入、冷空氣流出（W 沒有蓋，對流嚴重）。只有 X 三方面都正確。',
    r'To reduce energy flowing in: a white outside reflects solar radiation (Y is black and absorbs more); polystyrene walls trap air and conduct poorly (Z has aluminium, a good conductor); a lid stops warm air coming in and cold air flowing out (W has no lid, so convection is large). Only X is right in all three respects.',
    **figs(table, [({'zh': '保冰箱', 'en': 'Cool box'}, [c[0] for c in cb]),
                   ({'zh': '外表顏色', 'en': 'Outer colour'}, [{'zh': c[1][0], 'en': c[1][1]} for c in cb]),
                   ({'zh': '箱壁物料', 'en': 'Wall material'}, [{'zh': c[2][0], 'en': c[2][1]} for c in cb]),
                   ({'zh': '有沒有蓋', 'en': 'Lid'}, [{'zh': c[3][0], 'en': c[3][1]} for c in cb])], cw=2.3, hw=2.6)))

# AM31 難：真空玻璃窗
Q.append(mc(3,
    r'真空玻璃窗的兩塊玻璃之間抽成真空，並用很多細小的支撐點把兩塊玻璃隔開。下列哪些敘述正確？\\(1) 真空層幾乎完全阻止兩塊玻璃之間的傳導和對流。\\(2) 熱仍可經支撐點及窗邊的密封物料以傳導方式通過。\\(3) 熱仍可以輻射方式穿過真空層。',
    r'In a vacuum-glazed window, the space between the two panes is evacuated, and many tiny pillars keep the panes apart. Which of the following statements are correct?\\(1) The vacuum layer almost completely stops conduction and convection between the panes.\\(2) Energy can still pass by conduction through the pillars and the edge seal.\\(3) Energy can still cross the vacuum layer by radiation.',
    st('123'), [st('12'), st('13'), st('1')],
    r'(1) 傳導和對流需要介質，真空中幾乎沒有。(2) 支撐點和窗邊的密封物料是固體，連接兩塊玻璃，熱可經它們傳導。(3) 輻射不需要介質，可穿過真空（所以有些真空玻璃會再加低輻射鍍膜）。三句都正確。',
    r'(1) Conduction and convection need a medium, which is almost absent. (2) The pillars and the edge seal are solids joining the panes, so energy can be conducted through them. (3) Radiation needs no medium and crosses the vacuum (which is why some vacuum glazing also has a low-emissivity coating). All three are correct.'))

# AM32 難：散熱器改為光亮 + 加風扇
Q.append(mc(3,
    r'一個啞黑色的鋁製散熱器裝在處理器上。若把散熱器改為光亮的銀色，同時在散熱器上加裝一把風扇，下列哪些敘述正確？\\(1) 改為光亮的銀色後，以輻射散失的熱減少。\\(2) 風扇令較冷的空氣不斷流過散熱片，以對流散失的熱增加。\\(3) 因為散熱器改為光亮，處理器的溫度一定會上升。',
    r'A matt black aluminium heat sink is fitted on a processor. The heat sink is changed to shiny silver, and at the same time a fan is fitted on it. Which of the following statements are correct?\\(1) After changing to shiny silver, the energy lost by radiation decreases.\\(2) The fan keeps cooler air flowing past the fins, increasing the energy lost by convection.\\(3) Because the heat sink is now shiny, the temperature of the processor must rise.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 光亮表面是不良的發射體，輻射散熱減少。(2) 風扇令空氣流動（強制對流），帶走更多熱。(3) 錯：散熱器在這溫度下以輻射散失的熱只佔一小部分，風扇增加的對流散熱通常更多，處理器溫度可能反而下降，所以不能說「一定」上升。',
    r'(1) A shiny surface is a poor emitter, so radiation loss decreases. (2) The fan moves air (forced convection), carrying away more energy. (3) Wrong: at this temperature radiation is only a small part of the loss, and the extra convection from the fan is usually larger, so the processor may even become cooler; it does not "must" rise.'))

# AM33 難：溫室通風窗
Q.append(mc(3,
    r'夏天中午，溫室內的溫度過高，農夫打開屋頂的通風窗（見下圖）。下列哪一項最能解釋為甚麼打開通風窗可以降低溫室內的溫度？',
    r'At noon in summer, the temperature inside a greenhouse is too high, so the farmer opens the vent in the roof (see the figure). Which of the following best explains why opening the vent lowers the temperature inside?',
    ('溫室內的熱空氣密度較小，上升並經通風窗離開，較冷的空氣從其他地方流入，形成對流', 'The hot air inside is less dense; it rises and leaves through the vent while cooler air flows in elsewhere, setting up convection'),
    [('通風窗讓泥土發射的紅外輻射全部離開', 'The vent lets all the infrared from the soil escape'),
     ('冷空氣從通風窗上升進入溫室', 'Cold air rises into the greenhouse through the vent'),
     ('通風窗減少陽光進入溫室', 'The vent reduces the sunlight entering the greenhouse')],
    r'通風窗在屋頂最高處，熱空氣上升到頂部後經通風窗離開，室外較冷的空氣補充進來，對流把大量熱帶走。@0 通風窗面積小，經它離開的紅外輻射只佔很少；@1 冷空氣密度較大，是下沉而非上升；@2 打開通風窗不會減少陽光。',
    r'The vent is at the top of the roof; hot air rises to the top and leaves through it, and cooler outside air replaces it, so convection carries away much energy. @0 the vent is small, so little infrared leaves through it; @1 cold air is denser and sinks rather than rises; @2 opening the vent does not reduce the sunlight.',
    **figs(greenhouse, vents=True)))

# =====================================================================
# 課題 app —— SQ（20 題：易 6、中 10、難 4）
# =====================================================================
T = 'app'

# AS1 中：不銹鋼真空杯逐部分解釋
Q.append(sq(2,
    r'下圖顯示一個不銹鋼真空杯的剖面。杯有兩層不銹鋼壁，兩壁之間是真空，鋼壁向着真空的表面經過拋光。杯蓋內填滿發泡膠。杯內盛有熱飲。',
    r'The figure shows a cross-section of a stainless steel vacuum bottle. It has two stainless steel walls with a vacuum between them, and the surfaces of the walls facing the vacuum are polished. The lid is filled with foam. The bottle contains a hot drink.',
    [P(2, 3, r'解釋真空如何減少熱經杯壁散失。', r'Explain how the vacuum reduces energy loss through the walls.',
       r'傳導和對流都需要介質（粒子）傳遞能量 \quad 1\\真空中沒有粒子，所以經杯壁的傳導和對流大大減少 \quad 1',
       r'Conduction and convection both need a medium (particles) to transfer energy \quad 1\\There are no particles in a vacuum, so conduction and convection through the walls are greatly reduced \quad 1', '1+1'),
     P(2, 3, r'為甚麼鋼壁向着真空的表面要經過拋光？', r'Why are the surfaces of the walls facing the vacuum polished?',
       r'光亮的表面是不良的輻射發射體（內壁發射的紅外輻射較少） \quad 1\\也是良好的反射體，把紅外輻射反射回熱飲，減少以輻射散失的熱 \quad 1',
       r'Shiny surfaces are poor emitters of radiation (the inner wall emits less infrared) \quad 1\\They are also good reflectors, reflecting infrared back towards the drink, reducing loss by radiation \quad 1', '1+1'),
     P(2, 3, r'有人說：「這個杯散失的熱大部分經杯蓋散失。」解釋這說法為何合理。', r'Someone says, "Most of the energy lost from this bottle escapes through the lid." Explain why this is reasonable.',
       r'杯壁有真空及拋光表面，經杯壁的傳導、對流和輻射都很少 \quad 1\\杯蓋是固體（發泡膠、塑膠），熱仍可經它和杯口以傳導散失，所以佔散熱的大部分 \quad 1',
       r'With the vacuum and polished surfaces, conduction, convection and radiation through the walls are all very small \quad 1\\The lid is solid (foam, plastic), so energy can still be conducted through it and the mouth; this becomes the main part of the loss \quad 1', '1+1')],
    **figs(flask, steel=True)))

# AS2 易：溫室
Q.append(sq(1,
    r'下圖顯示一間溫室。在晴朗的日子，溫室內的溫度比室外高。',
    r'The figure shows a greenhouse. On a sunny day, the temperature inside the greenhouse is higher than outside.',
    [P(1, 1, r'能量以甚麼方式由太陽傳到溫室？', r'By what process does energy travel from the Sun to the greenhouse?',
       r'輻射 \quad 1', r'Radiation \quad 1', '1'),
     P(3, 4, r'解釋為甚麼溫室內的溫度比室外高。', r'Explain why the temperature inside the greenhouse is higher than outside.',
       r'太陽的短波長輻射穿過玻璃，被泥土和植物吸收，它們的溫度上升 \quad 1\\泥土和植物發射長波長紅外輻射，大部分被玻璃吸收／不能穿過玻璃離開 \quad 1\\玻璃亦阻止暖空氣以對流方式離開，所以能量積聚在溫室內 \quad 1',
       r'Short-wavelength radiation from the Sun passes through the glass and is absorbed by the soil and plants, which warm up \quad 1\\The soil and plants emit long-wavelength infrared, most of which is absorbed by / cannot pass out through the glass \quad 1\\The glass also stops warm air escaping by convection, so energy builds up inside \quad 1', '1+1+1'),
     P(1, 2, r'為甚麼溫室的泥土多是深色的對植物生長有利？', r'Why is it helpful for plant growth that the soil in the greenhouse is dark?',
       r'深色表面是良好的吸收體，吸收較多太陽輻射，泥土較暖 \quad 1',
       r'A dark surface is a good absorber, so it absorbs more solar radiation and the soil is warmer \quad 1', '1')],
    **figs(greenhouse)))

# AS3 中：房屋散熱數據
rate_parts = [('屋頂', 'Roof', 1150), ('牆壁', 'Walls', 1500), ('窗', 'Windows', 800), ('地板', 'Floor', 450), ('門窗縫隙', 'Draughts', 600)]
tot = sum(r[2] for r in rate_parts)
loft_cut = 0.65
save_roof = rate_parts[0][2] * loft_cut
Q.append(sq(2,
    r'冬天，一間房屋保持在 20 °C，室外溫度為 5 °C。下表顯示房屋經各部分散失熱的速率。',
    r'In winter, a house is kept at 20 °C while the outside temperature is 5 °C. The table shows the rate of energy loss through each part of the house.',
    [P(1, 2, r'求房屋散失熱的總速率，以 kW 表示。', r'Find the total rate of energy loss from the house in kW.',
       r'$%d+%d+%d+%d+%d=%d$ W $=%s$ kW \quad 1A' % (tuple(r[2] for r in rate_parts) + (tot, sf(tot / 1000, 3))),
       r'$%d+%d+%d+%d+%d=%d$ W $=%s$ kW \quad 1A' % (tuple(r[2] for r in rate_parts) + (tot, sf(tot / 1000, 3))), '1A'),
     P(2, 3, r'屋主在閣樓地面鋪上厚玻璃纖維棉，使經屋頂散熱的速率減少 65\%。解釋玻璃纖維棉如何減少散熱。', r'The owner lays thick glass-fibre wool on the loft floor, which reduces the rate of loss through the roof by 65\%. Explain how the glass-fibre wool reduces the energy loss.',
       r'纖維之間困住大量空氣，空氣是不良導體，減少傳導 \quad 1\\空氣被困住不能流動，減少對流 \quad 1',
       r'The fibres trap a lot of air, a poor conductor, reducing conduction \quad 1\\The trapped air cannot move, reducing convection \quad 1', '1+1'),
     P(2, 2, r'求鋪上玻璃纖維棉後，房屋散熱的新總速率。', r'Find the new total rate of energy loss after the glass-fibre wool is laid.',
       r'減少 $=%d\times0.65=%s$ W \quad 1M\\新速率 $=%d-%s=%s$ W \quad 1A' % (rate_parts[0][2], sf(save_roof, 3), tot, sf(save_roof, 3), sf(tot - save_roof, 3)),
       r'Reduction $=%d\times0.65=%s$ W \quad 1M\\New rate $=%d-%s=%s$ W \quad 1A' % (rate_parts[0][2], sf(save_roof, 3), tot, sf(save_roof, 3), sf(tot - save_roof, 3)), '1M+1A'),
     P(2, 3, r'建議另一項可減少經地板散熱的方法，並解釋。', r'Suggest another measure to reduce the loss through the floor, and explain it.',
       r'在地板鋪上厚地氈（或在地板下加隔熱層） \quad 1\\地氈纖維困住空氣，是不良導體，減少經地板傳導的熱 \quad 1',
       r'Lay a thick carpet (or insulation under the floor) \quad 1\\The carpet fibres trap air, a poor conductor, reducing conduction through the floor \quad 1', '1+1')],
    **figs(table, [({'zh': '部分', 'en': 'Part'}, [{'zh': r[0], 'en': r[1]} for r in rate_parts]),
                   ({'zh': '散熱速率 / W', 'en': 'Rate of loss / W'}, [str(r[2]) for r in rate_parts])], cw=1.6, hw=2.4)))
assert tot == 4500

# AS4 中：太陽爐
Q.append(sq(2,
    r'下圖顯示一個太陽爐。光亮的彎曲反射器把太陽光集中到一個黑色的鍋上。',
    r'The figure shows a solar cooker. A shiny curved reflector concentrates sunlight onto a black pot.',
    [P(2, 3, r'解釋為甚麼反射器要光亮。', r'Explain why the reflector is shiny.',
       r'光亮表面是良好的反射體（不良吸收體） \quad 1\\可把大部分照到它的太陽輻射反射到鍋上 \quad 1',
       r'A shiny surface is a good reflector (poor absorber) \quad 1\\It reflects most of the solar radiation falling on it onto the pot \quad 1', '1+1'),
     P(2, 3, r'解釋為甚麼鍋要塗成黑色。', r'Explain why the pot is painted black.',
       r'黑色表面是良好的輻射吸收體 \quad 1\\鍋吸收較多輻射，溫度上升較快，食物較快煮熟 \quad 1',
       r'A black surface is a good absorber of radiation \quad 1\\The pot absorbs more radiation and heats up faster, so the food cooks faster \quad 1', '1+1'),
     P(2, 3, r'有人建議用一個透明的耐熱膠袋把鍋套住（袋內有空氣）。解釋這樣做可如何使鍋保持較高溫度。', r'It is suggested that the pot be enclosed in a transparent heat-resistant plastic bag (with air inside). Explain how this keeps the pot at a higher temperature.',
       r'膠袋阻止鍋旁的熱空氣上升離開，減少對流散熱 \quad 1\\太陽光可穿過膠袋，而熱鍋發射的長波長紅外輻射較難穿出，產生類似溫室的效應 \quad 1',
       r'The bag stops hot air around the pot rising away, reducing convection loss \quad 1\\Sunlight passes through the bag but the long-wavelength infrared from the hot pot passes out less easily, giving a greenhouse-like effect \quad 1', '1+1')],
    **figs(cooker)))

# AS5 易：電單車引擎散熱片
Q.append(sq(1,
    r'下圖顯示一台電單車引擎的汽缸，外面有很多薄的金屬散熱片。電單車行駛時，空氣流過散熱片。',
    r'The figure shows the cylinder of a motorcycle engine with many thin metal cooling fins. When the motorcycle moves, air flows past the fins.',
    [P(1, 2, r'熱主要以甚麼方式由汽缸傳到散熱片的末端？', r'By what process is energy mainly transferred from the cylinder to the ends of the fins?',
       r'傳導 \quad 1', r'Conduction \quad 1', '1'),
     P(2, 3, r'解釋為甚麼引擎有很多散熱片。', r'Explain why the engine has many fins.',
       r'散熱片增加引擎與空氣接觸的表面面積 \quad 1\\經對流（及輻射）散熱的速率增加，引擎不會過熱 \quad 1',
       r'The fins increase the surface area in contact with the air \quad 1\\The rate of energy loss by convection (and radiation) increases, so the engine does not overheat \quad 1', '1+1'),
     P(1, 2, r'為甚麼電單車停下來、引擎仍在運行時，引擎較易過熱？', r'Why is the engine more likely to overheat when the motorcycle stops with the engine still running?',
       r'沒有空氣快速流過散熱片，較少熱以對流方式被帶走 \quad 1',
       r'No fast-moving air flows past the fins, so less energy is carried away by convection \quad 1', '1')],
    **figs(fins)))

# AS6 易：鍋的部件
Q.append(sq(1,
    r'下圖顯示一個放在電爐上的鍋，P、Q、R 和 S 是鍋的四個部分。',
    r'The figure shows a pot on an electric hob. P, Q, R and S are four parts of the pot.',
    [P(2, 2, r'鍋底 P 用銅造。解釋原因。', r'The base P is made of copper. Explain why.',
       r'銅是良導體 \quad 1\\熱能迅速經鍋底由電爐傳到食物 \quad 1',
       r'Copper is a good conductor \quad 1\\Energy is transferred quickly through the base from the hob to the food \quad 1', '1+1'),
     P(2, 2, r'手柄 R 用塑膠造。解釋原因。', r'The handle R is made of plastic. Explain why.',
       r'塑膠是不良導體 \quad 1\\只有很少熱傳到手柄，拿起鍋時不會燙手 \quad 1',
       r'Plastic is a poor conductor \quad 1\\Little energy reaches the handle, so it does not burn the hand \quad 1', '1+1'),
     P(1, 2, r'煮食時蓋上鍋蓋 S 可節省能量。寫出鍋蓋主要減少哪一種熱傳遞方式。', r'Putting on the lid S while cooking saves energy. State the main mode of heat transfer reduced by the lid.',
       r'對流（阻止熱空氣／水蒸氣上升離開） \quad 1',
       r'Convection (it stops hot air / vapour rising away) \quad 1', '1')],
    **figs(pan)))

# AS7 中：冰屋
Q.append(sq(2,
    r'下圖顯示一間冰屋的剖面。冰屋以雪磚建成，入口隧道低於屋內的睡覺地台。室外溫度為 $-30$ °C，但有人在屋內時，屋內的溫度可升至約 5 °C。',
    r'The figure shows a cross-section of an igloo made of snow blocks. The entrance tunnel is lower than the sleeping platform inside. The outside temperature is $-30$ °C, but with people inside, the inside temperature can rise to about 5 °C.',
    [P(2, 3, r'雪由冰晶組成，冰晶之間有很多空隙。解釋為甚麼雪牆能使屋內保暖。', r'Snow consists of ice crystals with many spaces between them. Explain why the snow walls keep the inside warm.',
       r'雪的冰晶之間困住大量空氣 \quad 1\\空氣是不良導體，所以經雪牆傳導散失的熱很少 \quad 1',
       r'A lot of air is trapped between the ice crystals \quad 1\\Air is a poor conductor, so little energy is lost through the snow walls by conduction \quad 1', '1+1'),
     P(2, 3, r'解釋為甚麼入口隧道要低於睡覺地台。', r'Explain why the entrance tunnel is lower than the sleeping platform.',
       r'屋內的暖空氣密度較小，留在上方；冷空氣密度較大，留在低處的隧道 \quad 1\\暖空氣不會向下經入口流走，減少以對流散失的熱 \quad 1',
       r'Warm air inside is less dense and stays high; cold air is denser and stays in the low tunnel \quad 1\\The warm air does not flow down and out through the entrance, reducing loss by convection \quad 1', '1+1'),
     P(1, 2, r'屋內的熱主要來自哪裏？', r'Where does the energy inside the igloo mainly come from?',
       r'屋內的人體（及燈／爐） \quad 1', r'The people inside (and any lamp / stove) \quad 1', '1')],
    **figs(igloo)))

# AS8 中：潛水衣
Q.append(sq(2,
    r'濕式潛水衣以含有很多細小氣泡的橡膠物料製成，貼身穿着。潛水時，一層薄薄的水進入潛水衣與皮膚之間。這層水很快被體溫加熱，並一直留在原處。',
    r'A wetsuit is made of rubber material containing many tiny gas bubbles and fits closely to the body. During a dive, a thin layer of water enters between the suit and the skin. This water is soon warmed by the body and stays in place.',
    [P(2, 3, r'解釋含氣泡的橡膠物料如何減少身體散熱。', r'Explain how the rubber material with gas bubbles reduces energy loss from the body.',
       r'氣泡內的氣體是不良導體 \quad 1\\氣體被困住不能流動，經潛水衣傳導（及對流）的熱減少 \quad 1',
       r'The gas in the bubbles is a poor conductor \quad 1\\The gas is trapped and cannot move, so conduction (and convection) through the suit is reduced \quad 1', '1+1'),
     P(2, 3, r'為甚麼潛水衣要貼身？', r'Why should the wetsuit fit closely?',
       r'貼身時那層水不能流動／不能與外面的冷水交換 \quad 1\\減少以對流散失的熱（被加熱的水留在身旁） \quad 1',
       r'If it fits closely, the water layer cannot flow / be replaced by cold water from outside \quad 1\\This reduces energy loss by convection (the warmed water stays next to the body) \quad 1', '1+1'),
     P(1, 2, r'在水中，人體散熱比在同溫度的空氣中快得多。提出一個原因。', r'A body loses energy much faster in water than in air at the same temperature. Suggest a reason.',
       r'水是比空氣好的導體（水的導熱能力比空氣好） \quad 1',
       r'Water is a better conductor of heat than air \quad 1', '1')]))

# AS9 中：三層衣物
Q.append(sq(2,
    r'一名登山者在寒冷的山上穿三層衣物：最內層是貼身的保暖內衣，中層是厚抓毛絨衣，最外層是薄而不透風的外套。',
    r'A climber on a cold mountain wears three layers: a close-fitting thermal base layer, a thick fleece middle layer, and a thin windproof outer jacket.',
    [P(2, 3, r'解釋厚抓毛絨衣如何使登山者保暖。', r'Explain how the thick fleece keeps the climber warm.',
       r'抓毛絨的纖維之間困住大量空氣 \quad 1\\空氣是不良導體，被困住不能對流，減少身體散熱 \quad 1',
       r'The fleece fibres trap a lot of air \quad 1\\Air is a poor conductor and the trapped air cannot convect, reducing energy loss from the body \quad 1', '1+1'),
     P(2, 3, r'在大風的日子，若不穿不透風的外套，即使穿着抓毛絨衣也會感到很冷。解釋原因。', r'On a windy day, without the windproof jacket the climber feels very cold even with the fleece. Explain why.',
       r'風吹走（穿過）衣物內被困住的暖空氣，換上冷空氣 \quad 1\\以對流散失的熱大增 \quad 1',
       r'The wind blows away (through) the warm trapped air in the clothing and replaces it with cold air \quad 1\\Energy loss by convection increases greatly \quad 1', '1+1'),
     P(2, 3, r'若衣物被雨水弄濕，保暖效果會大減。解釋原因。', r'If the clothing gets wet in the rain, it keeps the climber much less warm. Explain why.',
       r'水取代了纖維之間的空氣 \quad 1\\水是比空氣好的導體，經衣物傳導散失的熱增加 \quad 1',
       r'Water replaces the air between the fibres \quad 1\\Water conducts heat better than air, so conduction through the clothing increases \quad 1', '1+1')]))

# AS10 難：地球溫室效應
Q.append(sq(3,
    r'下圖顯示地球大氣層的溫室效應（不按比例）。',
    r'The figure shows the greenhouse effect of the Earth\'s atmosphere (not to scale).'.replace("\\'", "'"),
    [P(3, 4, r'參考波長，解釋溫室氣體如何使地面保持溫暖。', r'With reference to wavelength, explain how greenhouse gases keep the ground warm.',
       r'太陽溫度很高，發射短波長輻射，大部分可穿過大氣層，被地面吸收 \quad 1\\地面溫度較低，發射長波長紅外輻射 \quad 1\\溫室氣體吸收部分紅外輻射，並把部分能量再發射回地面，減慢地面散失能量 \quad 1',
       r'The very hot Sun emits short-wavelength radiation, most of which passes through the atmosphere and is absorbed by the ground \quad 1\\The cooler ground emits long-wavelength infrared \quad 1\\Greenhouse gases absorb part of this infrared and re-emit part of the energy back to the ground, slowing the energy loss from the ground \quad 1', '1+1+1'),
     P(2, 3, r'若大氣中二氧化碳的含量增加，預測地面的平均溫度會怎樣改變，並解釋。', r'Predict how the average temperature of the ground would change if the amount of carbon dioxide in the atmosphere increased, and explain.',
       r'溫度上升 \quad 1\\更多地面發射的紅外輻射被吸收並發射回地面，地面散失能量的速率減少 \quad 1',
       r'It rises \quad 1\\More of the infrared from the ground is absorbed and re-emitted back, so the ground loses energy at a lower rate \quad 1', '1+1'),
     P(2, 3, r'玻璃溫室與地球的溫室效應有一點不同：玻璃溫室還阻止了另一種熱傳遞方式。寫出這種方式並解釋。', r'A glass greenhouse differs from the Earth\'s greenhouse effect in one respect: the glass also stops another mode of heat transfer. Name this mode and explain.'.replace("\\'", "'"),
       r'對流 \quad 1\\玻璃把溫室內的暖空氣困住，暖空氣不能上升離開而被冷空氣取代 \quad 1',
       r'Convection \quad 1\\The glass traps the warm air inside, so it cannot rise away and be replaced by cold air \quad 1', '1+1')],
    **figs(earth)))

# AS11 易：真空瓶盛冰水（熱流入）
Q.append(sq(1,
    r'下圖顯示一個真空瓶的剖面，P、Q、R 和 S 是真空瓶的四個部分。夏天，一名學生用這個真空瓶盛冰水，瓶外空氣溫度為 33 °C。',
    r'The figure shows a cross-section of a vacuum flask. P, Q, R and S are four parts of the flask. In summer, a student uses it to keep ice water; the air outside is at 33 °C.',
    [P(1, 1, r'寫出淨熱傳遞的方向。', r'State the direction of the net energy transfer.',
       r'由外面（空氣）傳入冰水 \quad 1', r'From the outside (air) into the ice water \quad 1', '1'),
     P(2, 3, r'R 是兩層玻璃壁之間的真空。解釋 R 如何使冰水保持冰凍。', r'R is the vacuum between the two glass walls. Explain how R keeps the water cold.',
       r'真空中沒有粒子，熱不能以傳導或對流通過 \quad 1\\所以由外面經瓶壁傳入冰水的熱很少 \quad 1',
       r'There are no particles in a vacuum, so energy cannot pass by conduction or convection \quad 1\\So very little energy enters the ice water through the walls \quad 1', '1+1'),
     P(2, 3, r'Q 是鍍銀的玻璃壁。解釋 Q 如何使冰水保持冰凍。', r'Q is the silvered glass wall. Explain how Q keeps the water cold.',
       r'外壁較暖，向內發射紅外輻射；鍍銀表面是良好的反射體（不良吸收體） \quad 1\\把紅外輻射反射回外面，減少以輻射進入冰水的熱 \quad 1',
       r'The warmer outer wall emits infrared inwards; the silvered surface is a good reflector (poor absorber) \quad 1\\It reflects the infrared back outwards, reducing energy entering the ice water by radiation \quad 1', '1+1'),
     P(1, 2, r'P 是塑膠瓶塞。寫出 P 主要減少的一種熱傳遞方式。', r'P is the plastic stopper. State one mode of heat transfer mainly reduced by P.',
       r'傳導（或對流） \quad 1', r'Conduction (or convection) \quad 1', '1')],
    **figs(flask, labels={'stop': 'P', 'silver': 'Q', 'vac': 'R', 'case': 'S'}, liquid='cold')))

# AS12 中：比較包裹物料
mats = [('X', ('棉布', 'cotton cloth')), ('Y', ('羊毛', 'wool')), ('Z', ('鋁箔', 'aluminium foil'))]
t0 = 80.0
t15 = {'X': 61.5, 'Y': 68.0, 'Z': 58.5}
Q.append(sq(2,
    r'一名學生比較三種物料的隔熱能力。她用物料 X、Y 和 Z 分別包裹三個相同的燒杯，在每個燒杯中倒入熱水，蓋上相同的紙板蓋，並插入溫度計（見下圖）。15 分鐘後讀取各溫度計的讀數，結果列於 (b) 的表中。',
    r'A student compares the insulating ability of three materials. She wraps three identical beakers with materials X, Y and Z respectively, pours hot water into each, covers each with an identical card lid and inserts a thermometer (see the figure). She reads the thermometers after 15 minutes. The results are shown in the table in (b).',
    [P(2, 3, r'寫出兩個在實驗中需要保持不變的因素，使比較公平。', r'State two factors that must be kept the same to make the comparison fair.',
       r'任何兩項：水的質量（體積）、水的初溫、物料的厚度、燒杯的大小、量度時間、周圍環境 \quad 1+1',
       r'Any two: mass (volume) of water, initial water temperature, thickness of the material, size of beaker, time of measurement, surroundings \quad 1+1', '1+1'),
     P(1, 2, r'哪一種物料的隔熱能力最好？', r'Which material is the best insulator?',
       r'Y（羊毛），水溫下降最少 \quad 1', r'Y (wool): the water temperature fell the least \quad 1', '1'),
     P(2, 3, r'解釋為甚麼這種物料隔熱能力最好。', r'Explain why this material is the best insulator.',
       r'羊毛纖維之間困住大量空氣 \quad 1\\空氣是不良導體且不能對流，經杯壁傳出的熱最少 \quad 1',
       r'Wool fibres trap a lot of air \quad 1\\Air is a poor conductor and cannot convect, so the least energy passes through the wall \quad 1', '1+1'),
     P(1, 2, r'為甚麼每個燒杯都要蓋上蓋？', r'Why is each beaker covered with a lid?',
       r'減少熱經水面以對流（及蒸發）散失，使結果主要反映物料的隔熱能力 \quad 1',
       r'To reduce energy loss from the water surface by convection (and evaporation), so the results mainly show the insulating ability of the materials \quad 1', '1')],
    **figs(wrapped, ['X', 'Y', 'Z'])))
Q[-1]['parts'][1]['fig_zh'] = table('zh', [('物料', ['X：棉布', 'Y：羊毛', 'Z：鋁箔']), ('初溫 / °C', [sf(t0, 2)] * 3), ('15 分鐘後溫度 / °C', [sf(t15[m[0]], 3) for m in mats])], cw=1.6, hw=3.4)
Q[-1]['parts'][1]['fig_en'] = table('en', [('Material', ['X: cotton', 'Y: wool', 'Z: foil']), ('Initial temp. / °C', [sf(t0, 2)] * 3), ('Temp. after 15 min / °C', [sf(t15[m[0]], 3) for m in mats])], cw=1.8, hw=3.8)
assert max(t15, key=t15.get) == 'Y'

# AS13 難：消防員防護衣
Q.append(sq(3,
    r'消防員的防護衣有三層：外層是光亮的鍍鋁布料；中層是厚的隔熱纖維；內層是一塊防水薄膜。',
    r"A firefighter's protective suit has three layers: a shiny aluminised outer layer, a thick middle layer of insulating fibres and a thin waterproof inner membrane.",
    [P(2, 3, r'火場中的熱主要以輻射傳到消防員。解釋外層如何保護消防員。', r'In a fire, energy reaches the firefighter mainly by radiation. Explain how the outer layer protects the firefighter.',
       r'光亮的鍍鋁表面是良好的反射體、不良的吸收體 \quad 1\\把大部分火焰的紅外輻射反射走，衣服吸收的熱較少 \quad 1',
       r'The shiny aluminised surface is a good reflector and poor absorber \quad 1\\It reflects most of the infrared from the fire, so the suit absorbs less energy \quad 1', '1+1'),
     P(2, 3, r'解釋中層如何減少熱傳到身體。', r'Explain how the middle layer reduces energy reaching the body.',
       r'纖維之間困住空氣，空氣是不良導體 \quad 1\\被困住的空氣不能流動，減少傳導和對流 \quad 1',
       r'The fibres trap air, which is a poor conductor \quad 1\\The trapped air cannot move, so conduction and convection are reduced \quad 1', '1+1'),
     P(2, 3, r'消防員仍不能在火場停留太久。用熱傳遞的概念解釋原因。', r'The firefighter still cannot stay in the fire for too long. Explain why, using ideas of heat transfer.',
       r'防護衣只能減慢熱傳遞，不能完全阻止；外層仍會吸收部分輻射，熱仍會經中層慢慢傳導到身體 \quad 1\\時間愈長，傳到身體的能量愈多，體溫會上升至危險水平 \quad 1',
       r'The suit only slows down energy transfer and cannot stop it; the outer layer still absorbs some radiation and energy is slowly conducted through the middle layer \quad 1\\The longer the time, the more energy reaches the body, and the body temperature rises to a dangerous level \quad 1', '1+1'),
     P(1, 2, r'若外層被煙灰弄黑，預測對消防員有甚麼影響。', r'Predict the effect on the firefighter if the outer layer is blackened by soot.',
       r'外層變成良好的吸收體，吸收更多輻射，消防員較快感到熱 \quad 1',
       r'The outer layer becomes a good absorber and absorbs more radiation, so the firefighter heats up faster \quad 1', '1')]))

# AS14 易：茶壺套
Q.append(sq(1,
    r'下圖顯示一個茶壺保暖套的布料剖面：外層是棉布，中層是厚的棉花墊，內層是光亮的鋁箔（向着茶壺）。',
    r'The figure shows a cross-section of the material of a tea cosy: an outer layer of cotton cloth, a thick middle layer of cotton wadding and a shiny aluminium foil inner layer (facing the teapot).',
    [P(2, 3, r'解釋棉花墊如何使茶保持溫熱。', r'Explain how the cotton wadding keeps the tea hot.',
       r'棉花纖維之間困住大量空氣 \quad 1\\空氣是不良導體（且不能對流），減少熱經保暖套傳導散失 \quad 1',
       r'The cotton fibres trap a lot of air \quad 1\\Air is a poor conductor (and cannot convect), reducing conduction through the cosy \quad 1', '1+1'),
     P(2, 3, r'解釋光亮鋁箔的作用。', r'Explain the function of the shiny aluminium foil.',
       r'光亮表面是良好的反射體 \quad 1\\把茶壺發射的紅外輻射反射回茶壺，減少以輻射散失的熱 \quad 1',
       r'A shiny surface is a good reflector \quad 1\\It reflects the infrared emitted by the teapot back to the teapot, reducing loss by radiation \quad 1', '1+1')],
    **figs(layers, [(0.6, 'gray!35', {'zh': '棉布', 'en': 'cloth'}), (1.5, 'gray!10', {'zh': '棉花墊', 'en': 'wadding'}), (0.18, 'gray!70', {'zh': '鋁箔', 'en': 'foil'})],
           sides=({'zh': '外面', 'en': 'outside'}, {'zh': '茶壺', 'en': 'teapot'}))))

# AS15 中：汽車在陽光下
Q.append(sq(2,
    r'夏天中午，一輛關上所有車窗的汽車停泊在陽光下。一小時後，車廂內的空氣溫度比室外高很多。',
    r'At noon in summer, a car with all windows closed is parked in the sunshine. After an hour, the air inside is much hotter than outside.',
    [P(3, 4, r'解釋為甚麼車廂內的溫度比室外高很多。', r'Explain why the inside of the car is much hotter than outside.',
       r'太陽的短波長輻射穿過車窗玻璃，被座椅等物件吸收，它們的溫度上升 \quad 1\\座椅等發射長波長紅外輻射，大部分不能穿過玻璃離開 \quad 1\\車窗關上，暖空氣不能以對流方式離開，所以能量積聚 \quad 1',
       r'Short-wavelength radiation from the Sun passes through the windows and is absorbed by the seats etc., which warm up \quad 1\\They emit long-wavelength infrared, most of which cannot pass out through the glass \quad 1\\With the windows closed, warm air cannot leave by convection, so energy builds up \quad 1', '1+1+1'),
     P(2, 3, r'司機上車後先把車窗打開一會兒，車廂便較快降溫。解釋原因。', r'The driver opens the windows for a while before driving, and the car cools down faster. Explain why.',
       r'車廂內的熱空氣上升並經車窗離開，室外較冷的空氣流入 \quad 1\\對流把大量熱帶走 \quad 1',
       r'Hot air inside rises and leaves through the windows while cooler outside air flows in \quad 1\\Convection carries away a lot of energy \quad 1', '1+1'),
     P(1, 2, r'白色的汽車比黑色的汽車在陽光下升溫較慢。解釋原因。', r'A white car heats up more slowly in sunshine than a black car. Explain why.',
       r'白色表面是不良吸收體（良好反射體），吸收較少太陽輻射 \quad 1',
       r'A white surface is a poor absorber (good reflector), so it absorbs less solar radiation \quad 1', '1')]))

# AS16 難：評估真空瓶的改動
Q.append(sq(3,
    r'一名學生建議把真空瓶作出以下三項改動，以「節省成本」。就每項改動，判斷它對真空瓶保溫效果的影響，並解釋。',
    r'A student suggests making the following three changes to a vacuum flask to "save cost". For each change, state its effect on how well the flask keeps a drink hot, and explain.',
    [P(2, 3, r'把兩層玻璃壁之間的真空改為空氣。', r'Replace the vacuum between the glass walls with air.',
       r'保溫效果變差 \quad 1\\空氣是介質，熱可經瓶壁以傳導和對流傳遞（對流尤其明顯） \quad 1',
       r'It keeps the drink hot less well \quad 1\\Air is a medium, so energy can pass through the walls by conduction and convection (especially convection) \quad 1', '1+1'),
     P(2, 3, r'不在玻璃壁鍍銀，改為把玻璃壁塗成黑色。', r'Instead of silvering the glass walls, paint them black.',
       r'保溫效果變差 \quad 1\\黑色表面是良好的發射體和吸收體，內壁發射更多紅外輻射，外壁亦吸收更多，以輻射散失的熱增加 \quad 1',
       r'It keeps the drink hot less well \quad 1\\Black surfaces are good emitters and absorbers; the inner wall emits more infrared and the outer wall absorbs more, so loss by radiation increases \quad 1', '1+1'),
     P(2, 3, r'把塑膠瓶塞改為金屬瓶塞。', r'Replace the plastic stopper with a metal stopper.',
       r'保溫效果變差 \quad 1\\金屬是良導體，熱經瓶塞以傳導散失大增（瓶塞本是主要散熱途徑） \quad 1',
       r'It keeps the drink hot less well \quad 1\\Metal is a good conductor, so conduction through the stopper increases greatly (the stopper is already the main path of loss) \quad 1', '1+1')],
    **figs(flask)))

# AS17 中：北極熊
Q.append(sq(2,
    r'北極熊生活在嚴寒的北極。牠的毛又厚又密，每根毛都是中空的；毛下的皮膚是黑色的；皮膚下有厚厚的脂肪層。',
    r'Polar bears live in the very cold Arctic. Their fur is thick and dense, and each hair is hollow; the skin under the fur is black; under the skin is a thick layer of fat.',
    [P(2, 3, r'解釋厚毛如何減少北極熊散熱。', r'Explain how the thick fur reduces energy loss from the polar bear.',
       r'毛之間及中空的毛內困住大量空氣 \quad 1\\空氣是不良導體且被困住不能對流，減少散熱 \quad 1',
       r'A lot of air is trapped between the hairs and inside the hollow hairs \quad 1\\Air is a poor conductor and the trapped air cannot convect, reducing energy loss \quad 1', '1+1'),
     P(1, 2, r'黑色的皮膚對北極熊有甚麼好處？', r'How does the black skin help the polar bear?',
       r'黑色是良好的吸收體，可吸收透過毛的太陽輻射 \quad 1',
       r'Black is a good absorber, so it absorbs solar radiation passing through the fur \quad 1', '1'),
     P(1, 2, r'脂肪層的作用與毛相似。寫出脂肪層主要減少的熱傳遞方式。', r'The fat layer acts like the fur. State the main mode of heat transfer reduced by the fat layer.',
       r'傳導（脂肪是不良導體） \quad 1', r'Conduction (fat is a poor conductor) \quad 1', '1'),
     P(2, 3, r'北極熊游泳後，毛濕透了，保暖效果大減。解釋原因。', r'After swimming, the fur of the polar bear is soaked and keeps it much less warm. Explain why.',
       r'水取代了毛之間的空氣 \quad 1\\水的導熱能力比空氣好，傳導散熱增加 \quad 1',
       r'Water replaces the air between the hairs \quad 1\\Water conducts heat better than air, so conduction loss increases \quad 1', '1+1')]))

# AS18 中：空心牆
Q.append(sq(2,
    r'下圖顯示一間房屋外牆的剖面。外牆由兩層磚牆組成，中間原本是一層空氣，後來注入了發泡膠。冬天，室內較室外暖。',
    r'The figure shows a cross-section of the outer wall of a house. It consists of two brick walls with a layer of air between them, which was later filled with foam. In winter, it is warmer inside than outside.',
    [P(1, 1, r'熱主要以甚麼方式經磚塊傳遞？', r'By what process is energy mainly transferred through the bricks?',
       r'傳導 \quad 1', r'Conduction \quad 1', '1'),
     P(2, 3, r'未注入發泡膠時，空氣層內會出現對流。描述空氣在空氣層內怎樣流動。', r'Before the foam is added, convection occurs in the air layer. Describe how the air moves in the layer.',
       r'靠近室內（較暖）一面的空氣受熱、密度變小而上升 \quad 1\\靠近室外（較冷）一面的空氣冷卻、密度變大而下沉，形成循環 \quad 1',
       r'Air next to the inner (warmer) wall is heated, becomes less dense and rises \quad 1\\Air next to the outer (colder) wall cools, becomes denser and sinks, forming a circulation \quad 1', '1+1'),
     P(2, 3, r'解釋注入發泡膠後，經牆散失的熱如何減少。', r'Explain how filling the cavity with foam reduces the energy lost through the wall.',
       r'空氣被困在發泡膠的小氣泡內，不能流動，對流停止 \quad 1\\發泡膠及被困住的空氣都是不良導體，傳導亦很少 \quad 1',
       r'The air is trapped in small bubbles in the foam and cannot move, so convection stops \quad 1\\Foam and the trapped air are poor conductors, so conduction is also small \quad 1', '1+1')],
    **figs(layers, [(0.8, 'gray!50', {'zh': '磚', 'en': 'brick'}), (0.7, 'gray!10', {'zh': '空心層\\\\（注入發泡膠）', 'en': 'cavity\\\\(filled with foam)'}), (0.8, 'gray!50', {'zh': '磚', 'en': 'brick'})],
           sides=({'zh': '室外\\\\5 °C', 'en': 'outside\\\\5 °C'}, {'zh': '室內\\\\20 °C', 'en': 'inside\\\\20 °C'}))))

# AS19 難：雙層玻璃空氣層厚度數據
gap = [4, 8, 12, 16, 20, 30]
uval = [3.3, 3.0, 2.8, 2.7, 2.8, 2.9]
Q.append(sq(3,
    r'一間公司測試不同空氣層厚度的雙層玻璃窗。每塊窗的面積相同，室內外溫差保持不變。下表顯示每塊窗散熱的速率。',
    r'A company tests double-glazed windows with air layers of different thicknesses. All windows have the same area and the same temperature difference between inside and outside. The table shows the rate of energy loss through each window.',
    [P(1, 2, r'根據數據，哪一個空氣層厚度的隔熱效果最好？', r'According to the data, which air-layer thickness gives the best insulation?',
       r'16 mm（散熱速率最低） \quad 1', r'16 mm (lowest rate of loss) \quad 1', '1'),
     P(2, 3, r'空氣層由 4 mm 增至 16 mm 時，散熱速率下降。解釋原因。', r'As the air layer increases from 4 mm to 16 mm, the rate of loss decreases. Explain why.',
       r'空氣是不良導體，空氣層愈厚，熱要經較厚的不良導體傳導 \quad 1\\此範圍內空氣層仍很薄，空氣幾乎不能流動，對流不明顯，所以散熱減少 \quad 1',
       r'Air is a poor conductor; a thicker air layer means energy must be conducted through more poor conductor \quad 1\\In this range the layer is still thin, so the air can hardly move and convection is insignificant; the loss decreases \quad 1', '1+1'),
     P(2, 3, r'空氣層厚於 16 mm 時，散熱速率反而增加。提出一個解釋。', r'When the air layer is thicker than 16 mm, the rate of loss increases. Suggest an explanation.',
       r'空氣層較闊時，空氣可在兩塊玻璃之間循環流動 \quad 1\\靠暖玻璃的空氣上升、靠冷玻璃的空氣下沉，形成對流，把熱帶過空氣層 \quad 1',
       r'In a wider layer, the air can circulate between the panes \quad 1\\Air near the warm pane rises and air near the cold pane sinks, forming convection currents that carry energy across \quad 1', '1+1'),
     P(1, 2, r'製造商把空氣層換成氬氣（導熱能力比空氣差）。預測 16 mm 那塊窗的散熱速率會怎樣改變。', r'The manufacturer replaces the air with argon (a poorer conductor than air). Predict how the rate of loss of the 16 mm window would change.',
       r'減少 \quad 1', r'It decreases \quad 1', '1')],
    **figs(table, [({'zh': '空氣層厚度 / mm', 'en': 'Air layer / mm'}, [str(g) for g in gap]),
                   ({'zh': '散熱速率 / W', 'en': 'Rate of loss / W'}, ['%d' % round(u * 50) for u in uval])], cw=1.2, hw=3.0)))
_r19 = [round(u * 50) for u in uval]
assert min(_r19) == _r19[3] and _r19[2] > _r19[3] < _r19[4]

# AS20 易：山上遇險保暖
Q.append(sq(1,
    r'兩名行山人士在寒冷的山上迷路，要等待救援。他們坐在背囊上，而不直接坐在冷的石頭上；兩人緊靠在一起，並一起包上一張一面光亮的急救毯。',
    r'Two hikers are lost on a cold mountain and must wait for rescue. They sit on their backpacks instead of directly on the cold rock; they huddle together and wrap themselves in an emergency blanket with one shiny side.',
    [P(2, 3, r'解釋為甚麼坐在背囊上比直接坐在石頭上好。', r'Explain why sitting on the backpacks is better than sitting directly on the rock.',
       r'石頭是比背囊好的導體／背囊內有衣物困住空氣，是不良導體 \quad 1\\身體經坐的地方以傳導散失的熱減少 \quad 1',
       r'Rock conducts heat better than the backpack / the backpack contains clothes that trap air, a poor conductor \quad 1\\Less energy is lost from the body by conduction where they sit \quad 1', '1+1'),
     P(1, 2, r'為甚麼兩人緊靠在一起可以減少散熱？', r'Why does huddling together reduce energy loss?',
       r'每人暴露在冷空氣中的表面面積減少 \quad 1', r'Each person has less surface area exposed to the cold air \quad 1', '1'),
     P(2, 3, r'急救毯應以光亮的一面向內還是向外？解釋你的答案。', r'Should the shiny side of the blanket face inwards or outwards? Explain your answer.',
       r'向內 \quad 1\\光亮面是良好的反射體，把身體發射的紅外輻射反射回身體 \quad 1',
       r'Inwards \quad 1\\The shiny side is a good reflector and reflects the infrared emitted by the body back to the body \quad 1', '1+1')]))


# =====================================================================
# 課題 app —— S（8 題：易 2、中 4、難 2）
# =====================================================================
# AQ1 易：太陽爐
I, A, tm = 750, 1.2, 20
Pw = I * A
E = Pw * tm * 60
Q.append(s(1, 2, 3,
    r'一個太陽爐的反射器面向太陽的面積為 1.2 m$^2$，每 1 m$^2$ 每秒接收 750 J 的太陽輻射。假設反射器把接收到的能量全部反射到鍋上，求 20 分鐘內鍋接收的能量。',
    r'The reflector of a solar cooker has an area of 1.2 m$^2$ facing the Sun, and each 1 m$^2$ receives 750 J of solar radiation per second. Assuming all the energy received is reflected onto the pot, find the energy received by the pot in 20 minutes.',
    r'功率 $=750\times1.2=%d$ W \quad 1M\\$E=Pt=%d\times(20\times60)=%s$ J \quad 1A' % (Pw, Pw, sci(E, 3)),
    r'Power $=750\times1.2=%d$ W \quad 1M\\$E=Pt=%d\times(20\times60)=%s$ J \quad 1A' % (Pw, Pw, sci(E, 3))))
assert Pw == 900

# AQ2 易：處理器
Pc, tm = 65, 10
E = Pc * tm * 60
Q.append(s(1, 2, 2,
    r'一部電腦的處理器以 65 W 的速率產生熱，散熱器把熱以相同速率散到空氣中。求 10 分鐘內散熱器散失的能量，以 kJ 表示。',
    r'A computer processor produces heat at a rate of 65 W, and its heat sink loses energy to the air at the same rate. Find the energy lost by the heat sink in 10 minutes, in kJ.',
    r'$E=Pt=65\times(10\times60)$ \quad 1M\\$=%d$ J $=%s$ kJ \quad 1A' % (E, sf(E / 1000, 3)),
    r'$E=Pt=65\times(10\times60)$ \quad 1M\\$=%d$ J $=%s$ kJ \quad 1A' % (E, sf(E / 1000, 3))))

# AQ3 中：雙層玻璃節省
P1, P2, h = 210, 95, 12
Es = (P1 - P2) * h * 3600
Q.append(s(2, 2, 3,
    r'冬天晚上，一塊單層玻璃窗散熱的速率為 210 W。換成雙層玻璃窗後，散熱的速率降至 95 W。求 12 小時內可減少散失的能量，以 MJ 表示。',
    r'On a winter night, a single-glazed window loses energy at a rate of 210 W. After it is replaced by a double-glazed window, the rate falls to 95 W. Find the energy saved in 12 hours, in MJ.',
    r'速率減少 $=210-95=115$ W \quad 1M\\$E=115\times(12\times3600)=%s$ J $=%s$ MJ \quad 1A' % (sci(Es, 3), sf(Es / 1e6, 3)),
    r'Reduction in rate $=210-95=115$ W \quad 1M\\$E=115\times(12\times3600)=%s$ J $=%s$ MJ \quad 1A' % (sci(Es, 3), sf(Es / 1e6, 3))))

# AQ4 中：閣樓隔熱
Pr, frac = 1.6e3, 0.70
Es = Pr * frac * 24 * 3600
Q.append(s(2, 3, 3,
    r'冬天，一間房屋經屋頂散熱的速率為 1.6 kW。在閣樓鋪上玻璃纖維棉後，經屋頂散熱的速率減少 70\%。求一天（24 小時）內可減少散失的能量，以 MJ 表示。',
    r'In winter, a house loses energy through its roof at a rate of 1.6 kW. After glass-fibre wool is laid in the loft, the rate of loss through the roof is reduced by 70\%. Find the energy saved in one day (24 hours), in MJ.',
    r'速率減少 $=1600\times0.70=%d$ W \quad 1M\\$E=%d\times(24\times3600)$ \quad 1M\\$=%s$ MJ \quad 1A' % (round(Pr * frac), round(Pr * frac), sf(Es / 1e6, 3)),
    r'Reduction in rate $=1600\times0.70=%d$ W \quad 1M\\$E=%d\times(24\times3600)$ \quad 1M\\$=%s$ MJ \quad 1A' % (round(Pr * frac), round(Pr * frac), sf(Es / 1e6, 3))))

# AQ5 難：真空瓶溫度下降
Pf, h, per = 3.5, 8, 2100
E = Pf * h * 3600
dT = E / per
Q.append(s(3, 3, 4,
    r'一個真空瓶內盛有熱湯。熱湯散熱的平均速率為 3.5 W。已知這些熱湯每散失 2100 J 的能量，溫度便下降 1 °C。求 8 小時後熱湯溫度下降了多少。',
    r'A vacuum flask contains hot soup, which loses energy at an average rate of 3.5 W. It is known that the temperature of this soup drops by 1 °C for every 2100 J of energy lost. Find the drop in temperature of the soup after 8 hours.',
    r'$E=Pt=3.5\times(8\times3600)$ \quad 1M\\$=%s$ J \quad 1A\\溫度下降 $=\dfrac{%s}{2100}=%s$ °C \quad 1A' % (sci(E, 3), sci(E, 3).replace(r'\times', r'\times'), sf(dT, 3)),
    r'$E=Pt=3.5\times(8\times3600)$ \quad 1M\\$=%s$ J \quad 1A\\Temperature drop $=\dfrac{%s}{2100}=%s$ °C \quad 1A' % (sci(E, 3), sci(E, 3), sf(dT, 3))))

# AQ6 中：溫室晚上加熱
Pg, h = 2.4e3, 10
E = Pg * h * 3600
Q.append(s(2, 2, 3,
    r'冬天晚上，一間溫室以 2.4 kW 的速率散熱。農夫用電暖爐使溫室的溫度保持不變。求電暖爐在 10 小時內須供應的能量，以 MJ 表示。',
    r'On a winter night, a greenhouse loses energy at a rate of 2.4 kW. The farmer uses an electric heater to keep the temperature constant. Find the energy the heater must supply in 10 hours, in MJ.',
    r'溫度不變時，供應能量的速率 = 散熱速率 = 2400 W \quad 1M\\$E=2400\times(10\times3600)=%s$ MJ \quad 1A' % sf(E / 1e6, 3),
    r'For a constant temperature, rate of supply = rate of loss = 2400 W \quad 1M\\$E=2400\times(10\times3600)=%s$ MJ \quad 1A' % sf(E / 1e6, 3)))

# AQ7 中：真空瓶 vs 普通水樽
Pv, Pb, h = 2.5, 18, 4
dE = (Pb - Pv) * h * 3600
Q.append(s(2, 2, 3,
    r'同樣溫度的熱水分別放進一個真空瓶和一個普通膠水樽。真空瓶散熱的平均速率為 2.5 W，普通水樽為 18 W。在 4 小時內，普通水樽比真空瓶多散失多少能量？',
    r'Hot water at the same temperature is put into a vacuum flask and into an ordinary plastic bottle. The average rate of energy loss is 2.5 W for the flask and 18 W for the bottle. How much more energy does the bottle lose than the flask in 4 hours?',
    r'$\Delta E=(18-2.5)\times(4\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % sci(dE, 3),
    r'$\Delta E=(18-2.5)\times(4\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % sci(dE, 3)))

# AQ8 難：衣物與體溫
Pg_, L1, L2 = 100, 150, 70
Q.append(s(3, 3, 4,
    r'一名站在寒風中的人，身體產生熱的速率為 100 W。他只穿薄衣服時，身體散熱的速率為 150 W；加穿一件厚羽絨外套後，散熱的速率降至 70 W。分別求兩種情況下身體內能改變的淨速率，並說明穿上外套後體溫會怎樣改變。',
    r'A person standing in a cold wind produces heat at a rate of 100 W. With thin clothing only, the body loses energy at 150 W; after putting on a thick down jacket, the rate of loss falls to 70 W. Find the net rate of change of internal energy of the body in each case, and state how the body temperature changes after putting on the jacket.',
    r'薄衣服：$100-150=-50$ W（內能每秒減少 50 J） \quad 1A\\穿外套：$100-70=+30$ W（內能每秒增加 30 J） \quad 1A\\穿外套後產生的熱多於散失的熱，體溫回升（不再下降） \quad 1',
    r'Thin clothing: $100-150=-50$ W (internal energy decreases by 50 J each second) \quad 1A\\With jacket: $100-70=+30$ W (internal energy increases by 30 J each second) \quad 1A\\With the jacket, more heat is produced than lost, so the body temperature rises back (stops falling) \quad 1'))

# =====================================================================
# 課題 rate：傳熱率與能量計算 —— MC（17 題：易 5、中 8、難 4）
# =====================================================================
T = 'rate'


def cool(th0, thr, k, t):
    return thr + (th0 - thr) * math.exp(-k * t)


TL = {'zh': '$t$ / min', 'en': '$t$ / min'}
TH = {'zh': r'$\theta$ / °C', 'en': r'$\theta$ / °C'}

# RM1 易：E = Pt
P_, tmin = 2.0e3, 45
E = P_ * tmin * 60
Q.append(mc(1,
    r'一個 %s kW 的電暖爐開動了 %d 分鐘。電暖爐在這段時間內放出多少能量？' % (sf(P_ / 1e3, 2), tmin),
    r'A %s kW electric heater is switched on for %d minutes. How much energy does it give out during this time?' % (sf(P_ / 1e3, 2), tmin),
    r'$%s$ J' % sci(E, 2), [r'$%s$ J' % sci(P_ * tmin, 2), r'$%s$ J' % sci(P_ / 1e3 * tmin * 60, 2), '%s J' % sf(P_ / tmin, 2)],
    r'$E=Pt=%d\times(%d\times60)=%s$ J。@0：分鐘沒有轉為秒；@1：kW 沒有轉為 W；@2：誤把功率除以時間。' % (P_, tmin, sci(E, 2)),
    r'$E=Pt=%d\times(%d\times60)=%s$ J. @0: minutes not converted to seconds; @1: kW not converted to W; @2: power wrongly divided by time.' % (P_, tmin, sci(E, 2))))

# RM2 易：W 的意義
Q.append(mc(1,
    r'一個物體以 1 W 的速率散熱。這表示',
    r'An object loses energy at a rate of 1 W. This means that',
    ('物體每秒散失 1 J 的能量', 'the object loses 1 J of energy every second'),
    [('物體每分鐘散失 1 J 的能量', 'the object loses 1 J of energy every minute'),
     ('物體的溫度每秒下降 1 °C', 'the temperature of the object falls by 1 °C every second'),
     ('物體總共散失 1 J 的能量', 'the object loses 1 J of energy in total')],
    r'1 W = 1 J s$^{-1}$，即每秒轉移 1 J 能量。@0 時間單位錯誤；@1 溫度下降多少還取決於物體本身，不等於能量；@2 瓦特是速率，不是總能量。',
    r'1 W = 1 J s$^{-1}$, i.e. 1 J transferred each second. @0 wrong time unit; @1 the temperature change depends on the object and is not the same as energy; @2 the watt is a rate, not a total amount.'))

# RM3 易：由能量及時間求速率
E3, t3 = 54e3, 15
P3 = E3 / (t3 * 60)
Q.append(mc(1,
    r'一杯熱飲在 15 分鐘內散失了 54 kJ 的能量。熱飲散熱的平均速率是多少？',
    r'A cup of hot drink loses 54 kJ of energy in 15 minutes. What is the average rate of energy loss of the drink?',
    '%s W' % sf(P3, 2), ['%s kW' % sf(E3 / t3 / 1000, 2), '%s W' % sf(54 / (t3 * 60), 2), '%s W' % sf(54 / t3, 2)],
    r'$P=\dfrac{E}{t}=\dfrac{54\times10^{3}}{15\times60}=%s$ W。@0：分鐘沒有轉為秒；@1：kJ 沒有轉為 J；@2：兩個單位都沒有轉換。' % sf(P3, 2),
    r'$P=\dfrac{E}{t}=\dfrac{54\times10^{3}}{15\times60}=%s$ W. @0: minutes not converted to seconds; @1: kJ not converted to J; @2: neither unit converted.' % sf(P3, 2)))
assert sf(P3, 2) == '60'

# RM4 易：冷卻曲線比較
tt = [i * 0.5 for i in range(61)]
cX = [(t, cool(80, 25, 0.09, t)) for t in tt]
cY = [(t, cool(80, 25, 0.03, t)) for t in tt]
Q.append(mc(1,
    r'相同質量、同樣是 80 °C 的熱水分別倒進杯 X 和杯 Y，兩杯放在同一房間內。下圖顯示兩杯水的溫度 $\theta$ 隨時間 $t$ 的變化。下列哪一項正確？',
    r'Equal masses of hot water at 80 °C are poured into cup X and cup Y, which are placed in the same room. The graph shows how the temperature $\theta$ of the water in each cup varies with time $t$. Which of the following is correct?',
    ('杯 Y 的保溫效果較好，因為水溫下降得較慢', 'Cup Y keeps the water warm better because the temperature falls more slowly'),
    [('杯 X 的保溫效果較好，因為水溫下降得較快', 'Cup X keeps the water warm better because the temperature falls faster'),
     ('兩杯的保溫效果相同，因為開始時水溫相同', 'Both cups are equally good because the initial temperatures are the same'),
     ('杯 X 的保溫效果較好，因為它的線較陡', 'Cup X keeps the water warm better because its graph is steeper')],
    r'線的斜率代表溫度下降的快慢。Y 的線較平，水溫下降較慢，即散熱較慢，保溫較好。@0、@2 把「下降快」誤當作保溫好；@1 開始溫度相同不代表散熱速率相同。',
    r'The slope of the graph shows how fast the temperature falls. Y\'s graph is less steep, so its water cools more slowly and the cup keeps it warm better. @0 and @2 mistake faster cooling for better insulation; @1 equal initial temperatures do not mean equal rates of loss.'.replace("\\'", "'"),
    **figs(graph, (0, 30, 1, 5), (0, 100, 5, 20), TL, TH, curves=[cX, cY], u=0.2,
           notes=[(12, cool(80, 25, 0.09, 12) - 4, 'X', 'below left'), (22, cool(80, 25, 0.03, 22) + 4, 'Y', 'above right')])))

# RM5 易：何時冷卻最快
c5 = [(t, cool(90, 22, 0.1, t)) for t in tt]
pts5 = [(2, cool(90, 22, 0.1, 2), 'P', 'above right'), (10, cool(90, 22, 0.1, 10), 'Q', 'above right'),
        (18, cool(90, 22, 0.1, 18), 'R', 'above right'), (26, cool(90, 22, 0.1, 26), 'S', 'above')]
Q.append(mc(1,
    r'下圖顯示一杯熱水的溫度 $\theta$ 隨時間 $t$ 的變化。在 P、Q、R 和 S 哪一點，熱水散熱的速率最大？',
    r'The graph shows how the temperature $\theta$ of a cup of hot water varies with time $t$. At which point, P, Q, R or S, is the rate of energy loss of the water greatest?',
    'P', ['Q', 'R', 'S'],
    r'線愈陡，溫度下降愈快，散熱速率愈大。P 點時水與周圍的溫差最大，線最陡。',
    r'The steeper the graph, the faster the temperature falls and the greater the rate of energy loss. At P the temperature difference from the surroundings is largest and the graph is steepest.',
    **figs(graph, (0, 30, 1, 5), (0, 100, 5, 20), TL, TH, curves=[c5], u=0.2, pts=pts5)))

# RM6 中：數據表求平均下降速率
d6 = {'A': (80, 71, 62), 'B': (80, 75, 70), 'C': (80, 66, 55), 'D': (80, 73, 66)}
best = min(d6, key=lambda k: d6[k][0] - d6[k][2])
r6 = (d6[best][0] - d6[best][2]) / 10
Q.append(mc(2,
    r'一名學生把相同質量的 80 °C 熱水分別倒進四個不同的容器 A、B、C 和 D，並記錄水溫，結果如下表。保溫效果最好的容器中，水溫在首 10 分鐘內下降的平均速率是多少？',
    r'A student pours equal masses of hot water at 80 °C into four different containers A, B, C and D and records the water temperature. The results are shown in the table. For the container that keeps the water warm best, what is the average rate of fall of temperature in the first 10 minutes?',
    '%s °C/min' % sf(r6, 2), ['%s °C/min' % sf((80 - 55) / 10, 2), '%s °C/min' % sf(70 / 10, 2), '%s °C/min' % sf((75 - 70) / 10, 2)],
    r'B 的水溫下降最少（80 °C 至 70 °C），保溫最好。平均速率 $=\dfrac{80-70}{10}=%s$ °C/min。@0：選了下降最多的 C；@1：把最後溫度除以時間；@2：只用了後 5 分鐘的下降卻除以 10 分鐘。' % sf(r6, 2),
    r'B falls the least (80 °C to 70 °C), so it is the best. Average rate $=\dfrac{80-70}{10}=%s$ °C/min. @0: chose C, which falls the most; @1: divided the final temperature by the time; @2: used the fall in the last 5 minutes only but divided by 10 minutes.' % sf(r6, 2),
    **figs(table, [({'zh': '容器', 'en': 'Container'}, list(d6)),
                   ({'zh': '$t=0$ 時 / °C', 'en': 'at $t=0$ / °C'}, [str(v[0]) for v in d6.values()]),
                   ({'zh': '$t=5$ min 時 / °C', 'en': 'at $t=5$ min / °C'}, [str(v[1]) for v in d6.values()]),
                   ({'zh': '$t=10$ min 時 / °C', 'en': 'at $t=10$ min / °C'}, [str(v[2]) for v in d6.values()])], cw=1.3, hw=3.0)))
assert best == 'B'

# RM7 中：初溫不同 — 公平測試
Q.append(mc(2,
    r'一名學生比較兩個杯 X 和 Y 的保溫能力。他把 90 °C 的熱水倒進 X，把 60 °C 的熱水倒進 Y（水的質量相同），10 分鐘後，X 的水溫下降了 20 °C，Y 的水溫下降了 12 °C。他的結論是「Y 保溫較好」。下列哪些敘述正確？\\(1) 這個結論並不可靠，因為兩杯水的初溫不同。\\(2) 在相同環境中，溫度較高的物體散熱的速率一般較大。\\(3) 要公平比較，兩杯水的初溫應相同。',
    r'A student compares how well two cups X and Y keep water warm. He pours water at 90 °C into X and water at 60 °C into Y (equal masses). After 10 minutes, the temperature in X has fallen by 20 °C and that in Y by 12 °C. He concludes that "Y keeps water warm better". Which of the following statements are correct?\\(1) The conclusion is not reliable because the initial temperatures are different.\\(2) In the same surroundings, a hotter object generally loses energy at a greater rate.\\(3) For a fair comparison, the initial temperatures should be the same.',
    st('123'), [st('13'), st('12'), st('3')],
    r'X 的水溫較高，與周圍溫差較大，本來就會散熱較快，所以下降較多不一定代表 X 的保溫較差。三句都正確。',
    r'The water in X is hotter and has a larger temperature difference from the surroundings, so it would lose energy faster anyway; a larger fall does not necessarily mean X is worse. All three are correct.'))

# RM8 中：雪櫃一天
P8 = 35
E8 = P8 * 24 * 3600
Q.append(mc(2,
    r'一個雪櫃關上門時，熱經櫃壁以平均 35 W 的速率流入雪櫃。一天內流入雪櫃的能量是多少？',
    r'When a refrigerator door is closed, energy flows into it through the walls at an average rate of 35 W. How much energy flows in during one day?',
    '%s MJ' % sf(E8 / 1e6, 2), ['%d J' % (P8 * 24), '%s kJ' % sf(P8 * 24 * 60 / 1e3, 3), '%s kJ' % sf(P8 * 3600 / 1e3, 3)],
    r'$E=Pt=35\times(24\times3600)=%s$ J $\approx%s$ MJ。@0：時間用了小時；@1：時間用了分鐘；@2：只計算了 1 小時。' % (sci(E8, 3), sf(E8 / 1e6, 2)),
    r'$E=Pt=35\times(24\times3600)=%s$ J $\approx%s$ MJ. @0: time in hours; @1: time in minutes; @2: only 1 hour calculated.' % (sci(E8, 3), sf(E8 / 1e6, 2))))

# RM9 中：速率與溫差成正比
P9 = 12 * (55 - 25) / (85 - 25)
Q.append(mc(2,
    r'一杯茶放在 25 °C 的房間內。已知茶散熱的速率與茶和房間的溫度差成正比。茶溫為 85 °C 時，散熱速率為 12 W。茶溫降至 55 °C 時，散熱速率是多少？',
    r'A cup of tea is in a room at 25 °C. The rate of energy loss of the tea is directly proportional to the temperature difference between the tea and the room. When the tea is at 85 °C, the rate of loss is 12 W. What is the rate of loss when the tea has cooled to 55 °C?',
    '%s W' % sf(P9, 2), ['%s W' % sf(12 * 55 / 85, 2), '12 W', '%s W' % sf(12 * 60 / 30, 2)],
    r'溫度差由 $85-25=60$ °C 變為 $55-25=30$ °C，減半，所以速率 $=12\times\dfrac{30}{60}=%s$ W。@0：用了茶的溫度而非溫度差；@1：以為速率不變；@2：比例倒轉。' % sf(P9, 2),
    r'The temperature difference changes from $85-25=60$ °C to $55-25=30$ °C (halved), so rate $=12\times\dfrac{30}{60}=%s$ W. @0: used the tea temperature instead of the difference; @1: assumed the rate is unchanged; @2: ratio inverted.' % sf(P9, 2)))

# RM10 中：讀圖求平均溫度下降速率
n10 = [(0, 90), (2, 79), (4, 70), (6, 63), (8, 56), (10, 50.5), (12, 46), (14, 42), (16, 39), (18, 36.5), (20, 34.5)]
r10 = (70 - 46) / (12 - 4)
Q.append(mc(2,
    r'下圖顯示一杯熱水的溫度 $\theta$ 隨時間 $t$ 的變化。由 $t=4$ min 至 $t=12$ min，水溫下降的平均速率是多少？',
    r'The graph shows how the temperature $\theta$ of a cup of hot water varies with time $t$. What is the average rate of fall of the water temperature from $t=4$ min to $t=12$ min?',
    '%s °C/min' % sf(r10, 2), ['%s °C/min' % sf(46 / 12, 2), '%s °C/min' % sf((70 - 46) / 12, 2), '%s °C/min' % sf(70 / 12, 2)],
    r'由圖讀得 $t=4$ min 時 $\theta=70$ °C，$t=12$ min 時 $\theta=46$ °C。平均速率 $=\dfrac{70-46}{12-4}=%s$ °C/min。@0：把 46 °C 除以 12 min；@1：除以 12 min 而非 8 min；@2：把 70 °C 除以 12 min。' % sf(r10, 2),
    r'From the graph, $\theta=70$ °C at $t=4$ min and $\theta=46$ °C at $t=12$ min. Average rate $=\dfrac{70-46}{12-4}=%s$ °C/min. @0: 46 °C divided by 12 min; @1: divided by 12 min instead of 8 min; @2: 70 °C divided by 12 min.' % sf(r10, 2),
    **figs(graph, (0, 20, 0.5, 2), (20, 100, 2, 10), TL, TH, curves=[n10], u=0.17,
           dashed=[(4, 20, 4, 70), (0, 70, 4, 70), (12, 20, 12, 46), (0, 46, 12, 46)])))

# RM11 中：比較每 m² 的散熱
A1_, P1_, A2_, P2_ = 1.5, 270, 2.0, 300
Q.append(mc(2,
    r'在相同的室內外溫差下，窗 A（面積 1.5 m$^2$）散熱的速率為 270 W，窗 B（面積 2.0 m$^2$）散熱的速率為 300 W。下列哪一項正確？',
    r'Under the same temperature difference between inside and outside, window A (area 1.5 m$^2$) loses energy at 270 W and window B (area 2.0 m$^2$) loses energy at 300 W. Which of the following is correct?',
    ('B 的隔熱效果較好，因為每 1 m$^2$ 散熱的速率較小', 'B insulates better because its rate of loss per 1 m$^2$ is smaller'),
    [('A 的隔熱效果較好，因為它散熱的總速率較小', 'A insulates better because its total rate of loss is smaller'),
     ('兩塊窗的隔熱效果相同', 'The two windows insulate equally well'),
     ('A 的隔熱效果較好，因為每 1 m$^2$ 散熱的速率較小', 'A insulates better because its rate of loss per 1 m$^2$ is smaller')],
    r'要比較隔熱效果須比較相同面積的散熱速率：A：$270\div1.5=%d$ W m$^{-2}$；B：$300\div2.0=%d$ W m$^{-2}$。B 較小，隔熱較好。@0 沒有考慮面積不同；@1、@2 計算或比較錯誤。' % (P1_ / A1_, P2_ / A2_),
    r'Compare the rate of loss per unit area: A: $270\div1.5=%d$ W m$^{-2}$; B: $300\div2.0=%d$ W m$^{-2}$. B is smaller, so B insulates better. @0 ignores the different areas; @1 and @2 are wrong calculations or comparisons.' % (P1_ / A1_, P2_ / A2_)))

# RM12 中：恆溫器
Ph, on = 2000, 18
Pav = Ph * on / 60
Q.append(mc(2,
    r'一間房間以一個 2.0 kW 的電暖爐保持在 22 °C。電暖爐由恆溫器控制，平均每小時開動 18 分鐘。房間散熱的平均速率是多少？',
    r'A room is kept at 22 °C by a 2.0 kW electric heater controlled by a thermostat. On average the heater is on for 18 minutes in every hour. What is the average rate of energy loss from the room?',
    '%d W' % Pav, ['%d W' % round(Ph * on / 42), '%d W' % Ph, '%d W' % (Ph * 42 / 60)],
    r'溫度不變時，平均每小時供應的能量 = 每小時散失的能量。$P_\text{平均}=\dfrac{2000\times(18\times60)}{60\times60}=%d$ W。@0：除以關掉的 42 分鐘；@1：以為散熱速率等於電暖爐功率；@2：用了關掉的時間。' % Pav,
    r'At a steady temperature, energy supplied per hour = energy lost per hour. $P_\text{av}=\dfrac{2000\times(18\times60)}{60\times60}=%d$ W. @0: divided by the 42 minutes when it is off; @1: assumed the loss equals the heater power; @2: used the off-time.' % Pav))

# RM13 中：冷卻曲線判斷
c13 = [(t, cool(85, 25, 0.08, t)) for t in [i * 0.5 for i in range(81)]]
Q.append(mc(2,
    r'把一杯 85 °C 的熱水放在 25 °C 的房間內，下圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。下列哪些敘述正確？\\(1) 水溫下降的速率隨時間減小。\\(2) 水溫最終會降至約 25 °C，然後不再改變。\\(3) 水散熱的速率保持不變。',
    r'A cup of hot water at 85 °C is placed in a room at 25 °C. The graph shows how the water temperature $\theta$ varies with time $t$. Which of the following statements are correct?\\(1) The rate of fall of temperature decreases with time.\\(2) The water temperature finally falls to about 25 °C and then stays constant.\\(3) The rate of energy loss of the water stays constant.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 線愈來愈平，下降速率減小。(2) 水最終與房間達至熱平衡，溫度約為 25 °C。(3) 錯：溫差減小，散熱速率亦減小（線的斜率減小）。',
    r'(1) The graph becomes less steep, so the rate of fall decreases. (2) The water finally reaches thermal equilibrium with the room at about 25 °C. (3) Wrong: as the temperature difference decreases, the rate of loss decreases (the slope decreases).',
    **figs(graph, (0, 40, 1, 10), (0, 100, 5, 20), TL, TH, curves=[c13], u=0.17, dashed=[(0, 25, 40, 25)])))

# RM14 難：真空瓶平均散熱速率
dT14, h14, per14 = 12, 6, 1680
E14 = dT14 * per14
P14 = E14 / (h14 * 3600)
Q.append(mc(3,
    r'一個真空瓶內盛有熱水。已知這些熱水每散失 1680 J 的能量，溫度便下降 1 °C。6 小時內水溫下降了 12 °C。熱水散熱的平均速率是多少？',
    r'A vacuum flask contains hot water. It is known that the temperature of this water drops by 1 °C for every 1680 J of energy lost. In 6 hours, the water temperature drops by 12 °C. What is the average rate of energy loss of the water?',
    '%s W' % sf(P14, 2), ['%s W' % sf(E14 / (h14 * 60), 2), '%s kW' % sf(E14 / h14 / 1000, 2), '%s W' % sf(per14 / (h14 * 3600) * 1, 2)],
    r'$E=12\times1680=%d$ J；$P=\dfrac{%d}{6\times3600}=%s$ W。@0：時間用了分鐘；@1：時間用了小時；@2：漏了乘以 12 °C。' % (E14, E14, sf(P14, 2)),
    r'$E=12\times1680=%d$ J; $P=\dfrac{%d}{6\times3600}=%s$ W. @0: time in minutes; @1: time in hours; @2: forgot to multiply by 12 °C.' % (E14, E14, sf(P14, 2))))

# RM15 難：穩定溫度
Pc15, k15, tr15 = 80, 1.6, 25
T15 = tr15 + Pc15 / k15
Q.append(mc(3,
    r'一塊處理器以 80 W 的速率產生熱。裝上散熱器後，散熱的速率 $P=k(T-25)$，其中 $T$ 是處理器的溫度（以 °C 計），$k=1.6$ W °C$^{-1}$，25 °C 是室溫。處理器最終會穩定在甚麼溫度？',
    r'A processor produces heat at a rate of 80 W. With a heat sink, the rate of energy loss is $P=k(T-25)$, where $T$ is the processor temperature in °C, $k=1.6$ W °C$^{-1}$ and 25 °C is the room temperature. At what temperature will the processor finally become steady?',
    '%d °C' % T15, ['%d °C' % (Pc15 / k15), '%d °C' % (Pc15 * k15), '%d °C' % (tr15 + Pc15 * k15)],
    r'溫度穩定時，產生熱的速率 = 散熱速率：$80=1.6(T-25)$，$T-25=50$，$T=%d$ °C。@0：漏了加室溫；@1、@2：把 $k$ 乘錯。' % T15,
    r'At a steady temperature, rate of heat production = rate of loss: $80=1.6(T-25)$, $T-25=50$, $T=%d$ °C. @0: forgot to add room temperature; @1, @2: multiplied by $k$ instead of dividing.' % T15))

# RM16 難：黑罐與光亮罐冷卻曲線
cB = [(t, cool(80, 24, 0.07, t)) for t in [i * 0.5 for i in range(81)]]
cS = [(t, cool(80, 24, 0.045, t)) for t in [i * 0.5 for i in range(81)]]
Q.append(mc(3,
    r'兩個相同的金屬罐，一個外表面塗上啞黑色，另一個是光亮的銀色。兩罐盛有相同質量的 80 °C 熱水，放在 24 °C 的房間內。下圖顯示兩罐水溫 $\theta$ 隨時間 $t$ 的變化。下列哪些敘述正確？\\(1) 線 M 代表啞黑色的罐。\\(2) 兩罐的水溫最終都接近 24 °C。\\(3) 光亮的罐最終的水溫會比啞黑色的罐低。',
    r'Two identical metal cans, one painted matt black and the other shiny silver, each contain the same mass of hot water at 80 °C and are placed in a room at 24 °C. The graph shows how the water temperature $\theta$ in each can varies with time $t$. Which of the following statements are correct?\\(1) Curve M represents the matt black can.\\(2) The water in both cans finally approaches 24 °C.\\(3) The water in the shiny can finally reaches a lower temperature than that in the matt black can.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 啞黑色表面是良好的發射體，散熱較快，線較陡，所以是 M。(2) 兩罐最終都與房間達至熱平衡。(3) 錯：兩罐最終溫度都是室溫，光亮的罐只是降溫較慢。',
    r'(1) A matt black surface is a good emitter, so it cools faster and its curve is steeper: M. (2) Both finally reach thermal equilibrium with the room. (3) Wrong: both end at room temperature; the shiny can just cools more slowly.',
    **figs(graph, (0, 40, 1, 10), (0, 100, 5, 20), TL, TH, curves=[cB, cS], u=0.17,
           notes=[(10, cool(80, 24, 0.07, 10) - 4, 'M', 'below left'), (22, cool(80, 24, 0.045, 22) + 4, 'N', 'above right')])))

# RM17 難：熱水爐保溫套節省電能
P17, f17, d17 = 240, 0.75, 7
E17 = P17 * f17 * d17 * 24 * 3600
Q.append(mc(3,
    r'一個熱水爐的水缸沒有保溫套時散熱的速率為 240 W。包上保溫套後，散熱的速率減少 75\%。熱水爐要保持水溫不變。包上保溫套後，熱水爐一星期可少用多少電能？',
    r'The tank of a water heater loses energy at 240 W without an insulating jacket. With the jacket, the rate of loss is reduced by 75\%. The heater keeps the water temperature constant. How much less electrical energy does the heater use in one week with the jacket?',
    '%s MJ' % sf(E17 / 1e6, 3), ['%s MJ' % sf(x / 1e6, 3) for x in (E17 / f17, E17 / 3, E17 / 7)],
    r'水溫不變時，熱水爐供應能量的速率等於散熱的速率，所以少用電能的速率 = 散熱減少的速率 $=240\times0.75=180$ W。一星期 $E=180\times(7\times24\times3600)=%s$ J $\approx%s$ MJ。@0：漏了 75\%%，用了 240 W；@1：用了 25\%%（60 W）；@2：只計算了一天。' % (sci(E17, 3), sf(E17 / 1e6, 3)),
    r'At a constant water temperature the heater supplies energy at the same rate as it is lost, so the saving rate = reduction in rate of loss $=240\times0.75=180$ W. In one week $E=180\times(7\times24\times3600)=%s$ J $\approx%s$ MJ. @0: forgot the 75\%%, used 240 W; @1: used 25\%% (60 W); @2: only one day.' % (sci(E17, 3), sf(E17 / 1e6, 3))))


# =====================================================================
# 課題 rate —— SQ（10 題：易 3、中 5、難 2）
# =====================================================================
# RS1 易：有蓋與無蓋
tt2 = [i * 0.5 for i in range(61)]
cA = [(t, cool(85, 25, 0.075, t)) for t in tt2]
cB2 = [(t, cool(85, 25, 0.04, t)) for t in tt2]
Q.append(sq(1,
    r'兩個相同的杯盛有相同質量的 85 °C 咖啡，放在同一房間內，其中一杯蓋上蓋。下圖顯示兩杯咖啡的溫度 $\theta$ 隨時間 $t$ 的變化。',
    r'Two identical cups contain equal masses of coffee at 85 °C and are placed in the same room. One of the cups is covered with a lid. The graph shows how the temperature $\theta$ of the coffee in each cup varies with time $t$.',
    [P(1, 1, r'哪一條線（A 或 B）代表有蓋的杯？', r'Which curve (A or B) represents the cup with a lid?',
       r'B \quad 1', r'B \quad 1', '1'),
     P(2, 3, r'解釋蓋如何減慢咖啡冷卻。', r'Explain how the lid slows down the cooling of the coffee.',
       r'蓋阻止咖啡面上的熱空氣（水蒸氣）上升離開 \quad 1\\減少以對流（及蒸發）散失的熱 \quad 1',
       r'The lid stops hot air (vapour) above the coffee rising away \quad 1\\This reduces energy loss by convection (and evaporation) \quad 1', '1+1'),
     P(1, 2, r'由圖估計房間的溫度，並說明理由。', r'Estimate the room temperature from the graph and give a reason.',
       r'約 25 °C；咖啡最終冷卻至室溫，兩條線都趨向這溫度 \quad 1',
       r'About 25 °C; the coffee finally cools to room temperature, and both curves level off towards it \quad 1', '1')],
    **figs(graph, (0, 30, 1, 5), (0, 100, 5, 20), TL, TH, curves=[cA, cB2], u=0.2,
           notes=[(12, cool(85, 25, 0.075, 12) - 4, 'A', 'below left'), (20, cool(85, 25, 0.04, 20) + 4, 'B', 'above right')])))

# RS2 易：油汀暖爐
setting = [('I', 500), ('II', 1000), ('III', 2000)]
E_a = 2000 * 25 * 60
t_c = 1.5e6 / 1000
Q.append(sq(1,
    r'一個油汀電暖爐有三個功率設定，如下表所示。',
    r'An oil-filled electric heater has three power settings, as shown in the table.',
    [P(2, 2, r'以設定 III 開動 25 分鐘，電暖爐放出多少能量？', r'How much energy does the heater give out in 25 minutes at setting III?',
       r'$E=Pt=2000\times(25\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E_a, 2),
       r'$E=Pt=2000\times(25\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E_a, 2), '1M+1A'),
     P(2, 2, r'以設定 II 放出 1.5 MJ 的能量需時多久？以分鐘表示。', r'How long does it take to give out 1.5 MJ at setting II? Give your answer in minutes.',
       r'$t=\dfrac{E}{P}=\dfrac{1.5\times10^{6}}{1000}=%d$ s \quad 1M\\$=%d$ min \quad 1A' % (t_c, t_c / 60),
       r'$t=\dfrac{E}{P}=\dfrac{1.5\times10^{6}}{1000}=%d$ s \quad 1M\\$=%d$ min \quad 1A' % (t_c, t_c / 60), '1M+1A'),
     P(2, 3, r'電暖爐開動一段時間後，即使它仍以相同功率運作，房間的溫度也不再上升。解釋原因。', r'After the heater has been on for some time, the room temperature stops rising even though the heater is still working at the same power. Explain why.',
       r'房間溫度愈高，與室外的溫差愈大，散熱的速率愈大 \quad 1\\當散熱的速率等於電暖爐供應能量的速率時，溫度便保持不變 \quad 1',
       r'The warmer the room, the larger the temperature difference with outside, and the greater the rate of energy loss \quad 1\\When the rate of loss equals the rate at which the heater supplies energy, the temperature stays constant \quad 1', '1+1')],
    **figs(table, [({'zh': '設定', 'en': 'Setting'}, [x[0] for x in setting]), ({'zh': '功率 / W', 'en': 'Power / W'}, [str(x[1]) for x in setting])], cw=1.5, hw=2.4)))

# RS3 易：午餐盒比較
lb = {'P': (75, 70, 66, 62), 'Q': (75, 66, 58, 51), 'R': (75, 72, 69, 66.5)}
bst = max(lb, key=lambda k: lb[k][-1])
rr = (lb[bst][0] - lb[bst][-1]) / 30
Q.append(sq(1,
    r'一名學生比較三個保溫午餐盒 P、Q 和 R。他在每個午餐盒內放入相同質量的 75 °C 熱湯，蓋好後每 10 分鐘量度湯的溫度一次，結果如下表。',
    r'A student compares three insulated lunch boxes P, Q and R. He puts the same mass of soup at 75 °C into each box, closes it and measures the soup temperature every 10 minutes. The results are shown in the table.',
    [P(1, 1, r'哪一個午餐盒保溫效果最好？', r'Which lunch box keeps the soup hot best?',
       r'R \quad 1', r'R \quad 1', '1'),
     P(2, 2, r'計算這個午餐盒中湯溫在 30 分鐘內下降的平均速率，以 °C/min 表示。', r'Calculate the average rate of fall of the soup temperature in this lunch box over the 30 minutes, in °C/min.',
       r'下降 $=75-66.5=8.5$ °C \quad 1M\\平均速率 $=\dfrac{8.5}{30}=%s$ °C/min \quad 1A' % sf(rr, 2),
       r'Fall $=75-66.5=8.5$ °C \quad 1M\\Average rate $=\dfrac{8.5}{30}=%s$ °C/min \quad 1A' % sf(rr, 2), '1M+1A'),
     P(2, 3, r'寫出兩個在實驗中須保持不變的因素。', r'State two factors that must be kept the same in the experiment.',
       r'任何兩項：湯的質量、湯的初溫、量度的時間、周圍溫度、溫度計的位置 \quad 1+1',
       r'Any two: mass of soup, initial temperature of soup, times of measurement, surrounding temperature, position of thermometer \quad 1+1', '1+1')],
    **figs(table, [({'zh': '$t$ / min', 'en': '$t$ / min'}, ['0', '10', '20', '30'])] +
           [({'zh': '%s 的湯溫 / °C' % k, 'en': 'Soup in %s / °C' % k}, [('%g' % x) for x in v]) for k, v in lb.items()], cw=1.3, hw=3.0)))
assert bst == 'R'

# RS4 中：讀冷卻曲線
n4 = [(0, 84), (2, 72), (4, 62), (6, 54), (8, 48), (10, 43), (12, 39), (14, 36), (16, 34), (18, 32), (20, 31)]
Q.append(sq(2,
    r'一杯熱水放在房間內冷卻，下圖顯示水溫 $\theta$ 隨時間 $t$ 的變化。',
    r'A cup of hot water cools in a room. The graph shows how the water temperature $\theta$ varies with time $t$.',
    [P(2, 2, r'由圖讀出水溫在首 4 分鐘內，以及在 $t=16$ min 至 $t=20$ min 內各下降了多少。', r'From the graph, find the fall in water temperature in the first 4 minutes, and from $t=16$ min to $t=20$ min.',
       r'首 4 分鐘：$84-62=22$ °C \quad 1\\16 至 20 分鐘：$34-31=3$ °C \quad 1',
       r'First 4 minutes: $84-62=22$ °C \quad 1\\From 16 to 20 minutes: $34-31=3$ °C \quad 1', '1+1'),
     P(2, 3, r'解釋為甚麼水溫下降的速率隨時間減小。', r'Explain why the rate of fall of temperature decreases with time.',
       r'水溫下降，水與房間的溫度差減小 \quad 1\\溫度差愈小，散熱的速率愈小 \quad 1',
       r'As the water cools, the temperature difference between the water and the room decreases \quad 1\\The smaller the temperature difference, the smaller the rate of energy loss \quad 1', '1+1'),
     P(1, 2, r'若改用一個外表面塗上啞黑色的杯重做實驗，其他條件不變，曲線會怎樣改變？', r'If the experiment is repeated with a cup painted matt black outside, with everything else unchanged, how would the curve change?',
       r'曲線較陡，水溫下降較快（最終仍趨向室溫） \quad 1',
       r'The curve would be steeper; the temperature falls faster (still approaching room temperature) \quad 1', '1')],
    **figs(graph, (0, 20, 0.5, 2), (20, 90, 2, 10), TL, TH, curves=[n4], u=0.17,
           pts=[(x, y) for x, y in n4 if x in (0, 4, 16, 20)])))

# RS5 中：水族箱
Pa, on1, on2 = 100, 0.40, 0.25
Q.append(sq(2,
    r'一個放在 18 °C 房間內的水族箱以一個 100 W 的加熱器保持水溫在 26 °C。加熱器由恆溫器控制，平均只有 40\% 的時間開動。',
    r'An aquarium in a room at 18 °C is kept at 26 °C by a 100 W heater controlled by a thermostat. On average the heater is on for only 40\% of the time.',
    [P(2, 3, r'求水族箱散熱的平均速率。', r'Find the average rate of energy loss from the aquarium.',
       r'水溫不變，平均供應能量的速率 = 平均散熱速率 \quad 1M\\$=100\times0.40=%d$ W \quad 1A' % (Pa * on1),
       r'At a constant temperature, average rate of supply = average rate of loss \quad 1M\\$=100\times0.40=%d$ W \quad 1A' % (Pa * on1), '1M+1A'),
     P(2, 3, r'在水族箱頂部加上蓋後，加熱器平均只有 25\% 的時間開動。求一天內可減少散失的能量。', r'After a lid is put on top of the aquarium, the heater is on for only 25\% of the time. Find the energy saved in one day.',
       r'散熱速率減少 $=100\times(0.40-0.25)=%d$ W \quad 1M\\$E=%d\times(24\times3600)=%s$ J \quad 1A' % (Pa * (on1 - on2), Pa * (on1 - on2), sci(Pa * (on1 - on2) * 86400, 3)),
       r'Reduction in rate $=100\times(0.40-0.25)=%d$ W \quad 1M\\$E=%d\times(24\times3600)=%s$ J \quad 1A' % (Pa * (on1 - on2), Pa * (on1 - on2), sci(Pa * (on1 - on2) * 86400, 3)), '1M+1A'),
     P(2, 3, r'解釋蓋如何減少水族箱散熱。', r'Explain how the lid reduces energy loss from the aquarium.',
       r'蓋阻止水面上的暖空氣上升離開，換上冷空氣 \quad 1\\減少以對流（及蒸發）散失的熱 \quad 1',
       r'The lid stops warm air above the water rising away and being replaced by cooler air \quad 1\\This reduces energy loss by convection (and evaporation) \quad 1', '1+1')]))

# RS6 中：羊毛襪包罐
sock = (82, 76.5)
bare = (82, 68.0)
per6 = 1260
P6 = (bare[0] - bare[1]) * per6 / 600
Q.append(sq(2,
    r'一名學生把相同質量的熱水分別倒進兩個相同的金屬罐，其中一個罐用羊毛襪包住。下表顯示開始時及 10 分鐘後的水溫。已知罐內的水每散失 1260 J 的能量，溫度便下降 1 °C。',
    r'A student pours equal masses of hot water into two identical metal cans; one can is covered with a woollen sock. The table shows the water temperatures at the start and after 10 minutes. It is known that the water in each can drops by 1 °C for every 1260 J of energy lost.',
    [P(1, 2, r'求每個罐的水溫在 10 分鐘內下降了多少。', r'Find the fall in water temperature of each can in the 10 minutes.',
       r'有襪：$%s$ °C；沒有襪：$%s$ °C \quad 1' % (sf(sock[0] - sock[1], 2), sf(bare[0] - bare[1], 2)),
       r'With sock: $%s$ °C; without sock: $%s$ °C \quad 1' % (sf(sock[0] - sock[1], 2), sf(bare[0] - bare[1], 2)), '1'),
     P(2, 3, r'求沒有包襪的罐散熱的平均速率。', r'Find the average rate of energy loss of the can without the sock.',
       r'$E=14\times1260=%d$ J \quad 1M\\$P=\dfrac{%d}{10\times60}=%s$ W \quad 1A' % ((bare[0] - bare[1]) * per6, (bare[0] - bare[1]) * per6, sf(P6, 3)),
       r'$E=14\times1260=%d$ J \quad 1M\\$P=\dfrac{%d}{10\times60}=%s$ W \quad 1A' % ((bare[0] - bare[1]) * per6, (bare[0] - bare[1]) * per6, sf(P6, 3)), '1M+1A'),
     P(2, 3, r'解釋為甚麼包了羊毛襪的罐水溫下降較少。', r'Explain why the temperature of the can covered with the sock falls less.',
       r'羊毛纖維之間困住空氣，空氣是不良導體 \quad 1\\減少熱以傳導（及對流）離開罐，散熱速率較小 \quad 1',
       r'Wool fibres trap air, which is a poor conductor \quad 1\\This reduces energy leaving the can by conduction (and convection), so the rate of loss is smaller \quad 1', '1+1')],
    **figs(table, [({'zh': '罐', 'en': 'Can'}, [{'zh': '包羊毛襪', 'en': 'with sock'}, {'zh': '沒有包', 'en': 'without sock'}]),
                   ({'zh': '開始時水溫 / °C', 'en': 'Initial temp. / °C'}, [str(sock[0]), str(bare[0])]),
                   ({'zh': '10 分鐘後水溫 / °C', 'en': 'Temp. after 10 min / °C'}, ['%.1f' % sock[1], '%.1f' % bare[1]])], cw=2.0, hw=3.6)))
assert bare[0] - bare[1] == 14

# RS7 中：兩個真空瓶
nA = [(0, 90), (2, 87), (4, 84), (6, 81), (8, 78), (10, 75), (12, 72)]
nB = [(0, 90), (2, 74), (4, 62), (6, 53), (8, 46), (10, 41), (12, 37)]
per7 = 2000
P7 = (90 - 72) * per7 / (12 * 3600)
Q.append(sq(2,
    r'兩個相同款式的真空瓶 A 和 B 盛有相同質量的 90 °C 熱水。其中一個真空瓶的真空層已漏氣（空氣進入了兩層玻璃壁之間）。下圖顯示兩瓶水溫 $\theta$ 隨時間 $t$ 的變化。已知瓶內的水每散失 2000 J 的能量，溫度便下降 1 °C。',
    r'Two vacuum flasks A and B of the same model contain equal masses of hot water at 90 °C. The vacuum of one flask has leaked (air has entered between the glass walls). The graph shows how the water temperature $\theta$ in each flask varies with time $t$. It is known that the water drops by 1 °C for every 2000 J of energy lost.',
    [P(1, 2, r'哪一個真空瓶已漏氣？說明理由。', r'Which flask has leaked? Give a reason.',
       r'B；它的水溫下降得快很多 \quad 1', r'B; its water temperature falls much faster \quad 1', '1'),
     P(2, 3, r'求 A 中的水在 12 小時內散熱的平均速率。', r'Find the average rate of energy loss of the water in A over the 12 hours.',
       r'$E=(90-72)\times2000=%d$ J \quad 1M\\$P=\dfrac{%d}{12\times3600}=%s$ W \quad 1A' % ((90 - 72) * per7, (90 - 72) * per7, sf(P7, 2)),
       r'$E=(90-72)\times2000=%d$ J \quad 1M\\$P=\dfrac{%d}{12\times3600}=%s$ W \quad 1A' % ((90 - 72) * per7, (90 - 72) * per7, sf(P7, 2)), '1M+1A'),
     P(2, 3, r'解釋為甚麼真空層漏氣後真空瓶的保溫效果大減。', r'Explain why the flask keeps water hot much less well after the vacuum has leaked.',
       r'兩層玻璃壁之間有了空氣（介質） \quad 1\\熱可以傳導和對流方式經瓶壁散失 \quad 1',
       r'There is now air (a medium) between the glass walls \quad 1\\Energy can be lost through the walls by conduction and convection \quad 1', '1+1')],
    **figs(graph, (0, 12, 0.5, 2), (20, 100, 2, 10), {'zh': '$t$ / h', 'en': '$t$ / h'}, TH, curves=[nA, nB], u=0.18,
           notes=[(8, 80.5, 'A', 'above'), (7, 44, 'B', 'below left')], pts=[(12, 72), (0, 90)])))
assert sf(P7, 2) == '0.83'

# RS8 中：太陽能集熱板
Ip, Ap, eff, hrs = 750, 3.2, 0.45, 4
Pin = Ip * Ap
Pw_ = Pin * eff
Ew = Pw_ * hrs * 3600
Q.append(sq(2,
    r'一幢村屋天台上裝有一塊面積為 %s m$^2$ 的太陽能集熱板。在晴天，每 1 m$^2$ 的集熱板每秒接收 %d J 的太陽輻射。集熱板把接收到的能量的 %d\%% 轉移給管內的水。' % (sf(Ap, 2), Ip, round(eff * 100)),
    r'A solar collector panel of area %s m$^2$ is installed on the roof of a village house. On a sunny day, each 1 m$^2$ of the panel receives %d J of solar radiation per second. The panel transfers %d\%% of the energy received to the water in its pipes.' % (sf(Ap, 2), Ip, round(eff * 100)),
    [P(2, 2, r'求能量轉移給水的速率。', r'Find the rate at which energy is transferred to the water.',
       r'接收的速率 $=%d\times%s=%s$ W \quad 1M\\轉移給水的速率 $=%s\times%s=%s$ W \quad 1A' % (Ip, sf(Ap, 2), sf(Pin, 4), sf(Pin, 4), sf(eff, 2), sf(Pw_, 4)),
       r'Rate received $=%d\times%s=%s$ W \quad 1M\\Rate to water $=%s\times%s=%s$ W \quad 1A' % (Ip, sf(Ap, 2), sf(Pin, 4), sf(Pin, 4), sf(eff, 2), sf(Pw_, 4)), '1M+1A'),
     P(2, 2, r'求 %d 小時內水獲得的能量，以 MJ 表示。' % hrs, r'Find the energy gained by the water in %d hours, in MJ.' % hrs,
       r'$E=%s\times(%d\times3600)$ \quad 1M\\$=%s$ MJ \quad 1A' % (sf(Pw_, 4), hrs, sf(Ew / 1e6, 3)),
       r'$E=%s\times(%d\times3600)$ \quad 1M\\$=%s$ MJ \quad 1A' % (sf(Pw_, 4), hrs, sf(Ew / 1e6, 3)), '1M+1A'),
     P(2, 3, r'集熱板接收的能量中有一部分沒有轉移給水。寫出兩個集熱板失去能量的途徑。', r'Part of the energy received by the panel is not transferred to the water. State two ways in which the panel loses energy.',
       r'任何兩項：部分太陽輻射被反射；集熱板發射紅外輻射；經集熱板外殼傳導；集熱板周圍空氣的對流 \quad 1+1',
       r'Any two: some solar radiation is reflected; the panel emits infrared; conduction through the casing; convection of air around the panel \quad 1+1', '1+1')]))
assert abs(Pin - 2400) < 1e-9 and abs(Pw_ - 1080) < 1e-9 and sf(Ew / 1e6, 3) == '15.6'

# RS9 難：處理器穩定溫度與功率
pw9 = [20, 40, 60, 80]
k9, tr9 = 1.25, 25
T9 = [tr9 + p / k9 for p in pw9]
T90 = tr9 + 90 / k9
Q.append(sq(3,
    r'一名學生量度一塊處理器在不同功率下運作時的穩定溫度 $T$（處理器裝有散熱器，室溫為 25 °C），結果如下表。',
    r'A student measures the steady temperature $T$ of a processor (fitted with a heat sink, room temperature 25 °C) when it runs at different powers. The results are shown in the table.',
    [P(2, 3, r'溫度穩定時，散熱器散熱的速率是多少？說明理由。', r'When the temperature is steady, what is the rate of energy loss from the heat sink? Explain.',
       r'等於處理器的功率（產生熱的速率） \quad 1\\因為內能不再改變，產生熱的速率 = 散熱的速率 \quad 1',
       r'It equals the power of the processor (rate of heat production) \quad 1\\Because the internal energy no longer changes, rate of heat production = rate of loss \quad 1', '1+1'),
     P(2, 3, r'利用表中數據，證明散熱的速率與處理器和室溫的溫度差成正比。', r'Using the data, show that the rate of energy loss is directly proportional to the temperature difference between the processor and the room.',
       r'溫度差：%s °C \quad 1\\功率 ÷ 溫度差 $=%s$ W °C$^{-1}$（常數），所以成正比 \quad 1' % ('、'.join('%g' % (t - tr9) for t in T9), sf(k9, 3)),
       r'Temperature differences: %s °C \quad 1\\Power $\div$ temperature difference $=%s$ W °C$^{-1}$ (constant), so they are directly proportional \quad 1' % (', '.join('%g' % (t - tr9) for t in T9), sf(k9, 3)), '1+1'),
     P(2, 3, r'預測處理器以 90 W 運作時的穩定溫度。', r'Predict the steady temperature when the processor runs at 90 W.',
       r'$90=%s(T-25)$ \quad 1M\\$T=%s$ °C \quad 1A' % (sf(k9, 3), sf(T90, 3)),
       r'$90=%s(T-25)$ \quad 1M\\$T=%s$ °C \quad 1A' % (sf(k9, 3), sf(T90, 3)), '1M+1A'),
     P(1, 2, r'在散熱器上加裝風扇後，處理器以 80 W 運作時的穩定溫度會怎樣改變？', r'If a fan is fitted on the heat sink, how would the steady temperature at 80 W change?',
       r'降低（風扇增加對流散熱，在較小的溫度差下已能以 80 W 散熱） \quad 1',
       r'It would be lower (the fan increases convection, so 80 W can be lost at a smaller temperature difference) \quad 1', '1')],
    **figs(table, [({'zh': '功率 / W', 'en': 'Power / W'}, [str(p) for p in pw9]), ({'zh': '$T$ / °C', 'en': '$T$ / °C'}, ['%g' % t for t in T9])], cw=1.3, hw=2.4)))
assert T9 == [41, 57, 73, 89]

# RS10 難：不同初溫的比較
dX = [(0, 90), (5, 80.5), (10, 72.5), (15, 65.5), (20, 59.5)]
dY = [(0, 65), (5, 60.5), (10, 56.5), (15, 53), (20, 50)]
gX = (65.5 - 59.5) / 5
gY = (65 - 60.5) / 5
Q.append(sq(3,
    r'一名學生比較兩個杯 X 和 Y 的保溫能力。X 盛有 90 °C 的熱水，Y 盛有 65 °C 的熱水（水的質量相同），兩杯放在同一房間內。下表顯示水溫隨時間的變化。',
    r'A student compares how well two cups X and Y keep water hot. X contains water at 90 °C and Y contains water at 65 °C (equal masses), in the same room. The table shows how the water temperatures change with time.',
    [P(1, 2, r'學生說：「20 分鐘內 X 的水溫下降較多，所以 X 保溫較差。」指出這個比較的問題。', r'The student says, "In 20 minutes the temperature in X falls more, so X is worse at keeping water hot." State the problem with this comparison.',
       r'兩杯的初溫不同；溫度較高的水與房間溫差較大，本來就散熱較快，比較不公平 \quad 1',
       r'The initial temperatures are different; the hotter water has a larger temperature difference with the room and loses energy faster anyway, so the comparison is unfair \quad 1', '1'),
     P(3, 4, r'在兩杯水溫都約為 65 °C 時比較：分別計算 X 由 $t=15$ min 至 $t=20$ min，以及 Y 由 $t=0$ 至 $t=5$ min 的平均溫度下降速率，並判斷哪個杯保溫較好。',
       r'Compare the cups when both are at about 65 °C: calculate the average rate of fall of temperature of X from $t=15$ min to $t=20$ min, and of Y from $t=0$ to $t=5$ min, and decide which cup keeps water hot better.',
       r'X：$\dfrac{65.5-59.5}{5}=%s$ °C/min \quad 1A\\Y：$\dfrac{65-60.5}{5}=%s$ °C/min \quad 1A\\在相若溫度下 Y 的水溫下降較慢，所以 Y 保溫較好 \quad 1' % (sf(gX, 2), sf(gY, 2)),
       r'X: $\dfrac{65.5-59.5}{5}=%s$ °C/min \quad 1A\\Y: $\dfrac{65-60.5}{5}=%s$ °C/min \quad 1A\\At similar temperatures Y cools more slowly, so Y keeps water hot better \quad 1' % (sf(gX, 2), sf(gY, 2)), '1A+1A+1'),
     P(1, 2, r'建議如何改良實驗，使比較更公平。', r'Suggest how to improve the experiment to make the comparison fairer.',
       r'兩杯都用相同初溫的熱水重做實驗 \quad 1', r'Repeat with water of the same initial temperature in both cups \quad 1', '1')],
    **figs(table, [({'zh': '$t$ / min', 'en': '$t$ / min'}, [str(x[0]) for x in dX]),
                   ({'zh': 'X 的水溫 / °C', 'en': 'Water in X / °C'}, ['%g' % x[1] for x in dX]),
                   ({'zh': 'Y 的水溫 / °C', 'en': 'Water in Y / °C'}, ['%g' % x[1] for x in dY])], cw=1.2, hw=3.0)))
assert gY < gX


# =====================================================================
# 課題 rate —— S（12 題：易 4、中 6、難 2）
# =====================================================================
# RQ1 易
E1 = 2000 * 3.5 * 60
Q.append(s(1, 2, 2,
    r'一個 2.0 kW 的電熱水壺開動了 3.5 分鐘。求水壺放出的能量。',
    r'A 2.0 kW electric kettle is switched on for 3.5 minutes. Find the energy given out by the kettle.',
    r'$E=Pt=2000\times(3.5\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E1, 2),
    r'$E=Pt=2000\times(3.5\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E1, 2)))

# RQ2 易
E2 = 250 * 2 * 3600
Q.append(s(1, 2, 2,
    r'餐廳的保溫燈以 250 W 的速率向食物發射紅外輻射。求保溫燈在 2 小時內發射的能量，以 MJ 表示。',
    r'A heat lamp in a restaurant emits infrared towards the food at a rate of 250 W. Find the energy it emits in 2 hours, in MJ.',
    r'$E=Pt=250\times(2\times3600)$ \quad 1M\\$=%s$ MJ \quad 1A' % sf(E2 / 1e6, 2),
    r'$E=Pt=250\times(2\times3600)$ \quad 1M\\$=%s$ MJ \quad 1A' % sf(E2 / 1e6, 2)))

# RQ3 易
P3_ = 90e3 / 300
Q.append(s(1, 2, 2,
    r'一塊熱鐵板在 5 分鐘內以輻射和對流共散失了 90 kJ 的能量。求鐵板散熱的平均速率。',
    r'A hot iron plate loses a total of 90 kJ of energy by radiation and convection in 5 minutes. Find the average rate of energy loss of the plate.',
    r'$P=\dfrac{E}{t}=\dfrac{90\times10^{3}}{5\times60}$ \quad 1M\\$=%d$ W \quad 1A' % P3_,
    r'$P=\dfrac{E}{t}=\dfrac{90\times10^{3}}{5\times60}$ \quad 1M\\$=%d$ W \quad 1A' % P3_))

# RQ4 易
t4 = 2.7e6 / 1800
Q.append(s(1, 2, 2,
    r'一個 1.8 kW 的電暖爐要放出 2.7 MJ 的能量，需時多久？以分鐘表示。',
    r'How long does a 1.8 kW electric heater take to give out 2.7 MJ of energy? Give your answer in minutes.',
    r'$t=\dfrac{E}{P}=\dfrac{2.7\times10^{6}}{1800}=%d$ s \quad 1M\\$=%d$ min \quad 1A' % (t4, t4 / 60),
    r'$t=\dfrac{E}{P}=\dfrac{2.7\times10^{6}}{1800}=%d$ s \quad 1M\\$=%d$ min \quad 1A' % (t4, t4 / 60)))

# RQ5 中
Pw5, Pn5, h5 = 1.2e3, 450, 6
E5 = (Pw5 + Pn5) * h5 * 3600
Q.append(s(2, 2, 3,
    r'冬天，一間房間經牆壁散熱的速率為 1.2 kW，經窗散熱的速率為 450 W。求 6 小時內房間散失的總能量，以 MJ 表示。',
    r'In winter, a room loses energy through its walls at 1.2 kW and through its windows at 450 W. Find the total energy lost by the room in 6 hours, in MJ.',
    r'總速率 $=1200+450=1650$ W \quad 1M\\$E=1650\times(6\times3600)=%s$ MJ \quad 1A' % sf(E5 / 1e6, 3),
    r'Total rate $=1200+450=1650$ W \quad 1M\\$E=1650\times(6\times3600)=%s$ MJ \quad 1A' % sf(E5 / 1e6, 3)))

# RQ6 中
th1, th2, tm6, per_ = 90, 60, 12, 900
dT6 = th1 - th2
rT = dT6 / tm6
E6_ = dT6 * per_
P6_ = E6_ / (tm6 * 60)
Q.append(s(2, 3, 3,
    r'一杯咖啡的溫度在 %d 分鐘內由 %d °C 降至 %d °C。已知這杯咖啡每散失 %d J 的能量，溫度便下降 1 °C。求 (i) 咖啡溫度下降的平均速率（°C/min）；(ii) 咖啡散熱的平均速率。' % (tm6, th1, th2, per_),
    r'The temperature of a cup of coffee falls from %d °C to %d °C in %d minutes. The coffee drops by 1 °C for every %d J of energy lost. Find (i) the average rate of fall of temperature (°C/min); (ii) the average rate of energy loss of the coffee.' % (th1, th2, tm6, per_),
    r'(i) $\dfrac{%d-%d}{%d}=%s$ °C/min \quad 1A\\(ii) $E=%d\times%d=%d$ J \quad 1M\\$P=\dfrac{%d}{%d\times60}=%s$ W \quad 1A' % (th1, th2, tm6, sf(rT, 2), dT6, per_, E6_, E6_, tm6, sf(P6_, 3)),
    r'(i) $\dfrac{%d-%d}{%d}=%s$ °C/min \quad 1A\\(ii) $E=%d\times%d=%d$ J \quad 1M\\$P=\dfrac{%d}{%d\times60}=%s$ W \quad 1A' % (th1, th2, tm6, sf(rT, 2), dT6, per_, E6_, E6_, tm6, sf(P6_, 3))))
assert sf(rT, 2) == '2.5' and E6_ == 27000 and sf(P6_, 3) == '37.5'

# RQ7 中
Pf7, door, nd = 28, 15e3, 20
E7 = Pf7 * 86400 + door * nd
Q.append(s(2, 3, 3,
    r'熱經櫃壁以 28 W 的速率流入一個雪櫃。此外，每次打開雪櫃門，約有 15 kJ 的能量隨暖空氣進入。某天雪櫃門被打開了 20 次。求這一天流入雪櫃的總能量，以 MJ 表示。',
    r'Energy flows into a refrigerator through its walls at 28 W. In addition, about 15 kJ of energy enters with warm air each time the door is opened. On one day the door is opened 20 times. Find the total energy entering the refrigerator that day, in MJ.',
    r'經櫃壁：$28\times(24\times3600)=%s$ J \quad 1M\\開門：$20\times15\times10^{3}=%s$ J \quad 1M\\總能量 $=%s$ MJ \quad 1A' % (sci(Pf7 * 86400, 3), sci(door * nd, 1), sf(E7 / 1e6, 3)),
    r'Through walls: $28\times(24\times3600)=%s$ J \quad 1M\\Door openings: $20\times15\times10^{3}=%s$ J \quad 1M\\Total $=%s$ MJ \quad 1A' % (sci(Pf7 * 86400, 3), sci(door * nd, 1), sf(E7 / 1e6, 3))))

# RQ8 中
Ph8, on8 = 1.5e3, 25
Pav8 = Ph8 * on8 / 60
Q.append(s(2, 2, 3,
    r'一間房間以一個 1.5 kW 的電暖爐保持在固定溫度。電暖爐由恆溫器控制，每小時平均開動 25 分鐘。求房間散熱的平均速率。',
    r'A room is kept at a constant temperature by a 1.5 kW heater controlled by a thermostat. The heater is on for 25 minutes in every hour on average. Find the average rate of energy loss from the room.',
    r'每小時供應的能量 $=1500\times(25\times60)$ \quad 1M\\平均速率 $=\dfrac{1500\times25\times60}{3600}=%d$ W \quad 1A' % Pav8,
    r'Energy supplied per hour $=1500\times(25\times60)$ \quad 1M\\Average rate $=\dfrac{1500\times25\times60}{3600}=%d$ W \quad 1A' % Pav8))

# RQ9 中
a9, b9, h9 = 180, 55, 3
pc9 = (a9 - b9) / a9 * 100
E9 = (a9 - b9) * h9 * 3600
Q.append(s(2, 3, 3,
    r'一條熱水喉管包上保溫物料後，散熱的速率由 180 W 降至 55 W。求 (i) 散熱速率減少的百分率；(ii) 3 小時內可減少散失的能量。',
    r'After a hot-water pipe is wrapped with insulation, its rate of energy loss falls from 180 W to 55 W. Find (i) the percentage reduction in the rate of loss; (ii) the energy saved in 3 hours.',
    r'(i) $\dfrac{180-55}{180}\times100\%%=%s\%%$ \quad 1A\\(ii) $E=125\times(3\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % (sf(pc9, 3), sci(E9, 3)),
    r'(i) $\dfrac{180-55}{180}\times100\%%=%s\%%$ \quad 1A\\(ii) $E=125\times(3\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % (sf(pc9, 3), sci(E9, 3))))

# RQ10 中
A10a, P10a, A10b, h10 = 1.5, 210, 2.4, 5
P10b = P10a * A10b / A10a
E10 = P10b * h10 * 3600
Q.append(s(2, 3, 3,
    r'同一款玻璃窗散熱的速率與窗的面積成正比。一塊 1.5 m$^2$ 的窗散熱的速率為 210 W。求一塊 2.4 m$^2$ 的同款窗散熱的速率，以及它在 5 小時內散失的能量。',
    r'For windows of the same type, the rate of energy loss is directly proportional to the area. A 1.5 m$^2$ window loses energy at 210 W. Find the rate of loss of a 2.4 m$^2$ window of the same type and the energy it loses in 5 hours.',
    r'$P=210\times\dfrac{2.4}{1.5}=%d$ W \quad 1A\\$E=%d\times(5\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % (P10b, P10b, sci(E10, 3)),
    r'$P=210\times\dfrac{2.4}{1.5}=%d$ W \quad 1A\\$E=%d\times(5\times3600)$ \quad 1M\\$=%s$ J \quad 1A' % (P10b, P10b, sci(E10, 3))))
assert abs(P10b - 336) < 1e-9

# RQ11 難：保溫箱穩定溫度
P11, k11, tr11 = 40, 2.5, 22
T11 = tr11 + P11 / k11
Q.append(s(3, 3, 3,
    r'一個嬰兒保溫箱內有一個 40 W 的加熱器。保溫箱散熱的速率等於 2.5 W 乘以箱內與室內的溫度差（以 °C 計）。室溫為 22 °C。求保溫箱內最終的穩定溫度。',
    r'A baby incubator has a 40 W heater inside. The rate of energy loss from the incubator equals 2.5 W multiplied by the temperature difference (in °C) between the inside and the room. The room temperature is 22 °C. Find the final steady temperature inside the incubator.',
    r'溫度穩定時，加熱的速率 = 散熱的速率 \quad 1M\\$40=2.5(T-22)$ \quad 1M\\$T=%d$ °C \quad 1A' % T11,
    r'At a steady temperature, rate of heating = rate of loss \quad 1M\\$40=2.5(T-22)$ \quad 1M\\$T=%d$ °C \quad 1A' % T11))

# RQ12 難：保冰袋能否維持
cap, Pin12, hrs12 = 2.4e5, 12, 5
Eneed = Pin12 * hrs12 * 3600
Pmax = cap / (6 * 3600)
Q.append(s(3, 3, 4,
    r'一個冰袋在溫度升至 0 °C 以上之前，最多可吸收 $2.4\times10^{5}$ J 的能量。冰袋放在一個保冷箱內，熱平均以 12 W 的速率流入箱內並全部被冰袋吸收。(i) 冰袋能否維持 0 °C 或以下 5 小時？(ii) 若要維持 6 小時，熱流入箱內的平均速率最多是多少？',
    r'An ice pack can absorb at most $2.4\times10^{5}$ J of energy before its temperature rises above 0 °C. It is placed in a cool box, and energy flows into the box at an average rate of 12 W and is all absorbed by the ice pack. (i) Can the ice pack stay at or below 0 °C for 5 hours? (ii) To last 6 hours, what is the maximum average rate at which energy may flow into the box?',
    r'(i) $E=12\times(5\times3600)=%s$ J，小於 $2.4\times10^{5}$ J，所以可以 \quad 1M+1\\(ii) $P=\dfrac{2.4\times10^{5}}{6\times3600}=%s$ W \quad 1A' % (sci(Eneed, 3), sf(Pmax, 3)),
    r'(i) $E=12\times(5\times3600)=%s$ J, which is less than $2.4\times10^{5}$ J, so yes \quad 1M+1\\(ii) $P=\dfrac{2.4\times10^{5}}{6\times3600}=%s$ W \quad 1A' % (sci(Eneed, 3), sf(Pmax, 3))))
assert Eneed < cap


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
            assert '@' not in q['why_zh'] and '@' not in q['why_en']
    from collections import Counter
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('app', 'MC'): 33, ('app', 'SQ'): 20, ('app', 'S'): 8,
                             ('rate', 'MC'): 17, ('rate', 'SQ'): 10, ('rate', 'S'): 12}), kinds
    dc = Counter(q['diff'] for q in Q)
    assert dc[1] == 30 and dc[2] == 50 and dc[3] == 20, dc
    ac = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ac.values()) - min(ac.values()) <= 2, ac
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3


_selfcheck()
