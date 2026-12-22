# A2 新題（批次 A2-b1）：熱、溫度與內能；傳導
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'concept': {'zh': '熱、溫度與內能', 'en': 'Heat, temperature and internal energy'},
          'cond': {'zh': '傳導', 'en': 'Conduction'}}
T = 'concept'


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


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
W = {'zh': {'water': '水', 'hotw': '熱水', 'soup': '湯', 'lid': '蓋', 'heater': '浸沒式電熱器', 'jm': '焦耳計',
            'supply': '接電源', 'ins': '隔熱物料', 'cu': '銅', 'al': '鋁', 'fe': '鐵', 'steel': '鋼', 'glass': '玻璃',
            'wood': '木', 'brass': '黃銅', 'paper': '紙', 'flame': '火焰', 'ice': '冰（以鐵絲網壓住）', 'tube': '試管',
            'tray_al': '鋁盤', 'tray_pl': '塑膠盤', 'icecube': '冰塊', 'fil': '鎢絲', 'X': 'X', 'Y': 'Y',
            'base': '銅底', 'body': '不銹鋼鍋身', 'handle': '電木手柄', 'knob': '電木蓋鈕', 'slid': '不銹鋼蓋',
            'tip': '銅烙鐵頭', 'shaft': '鋼管', 'grip': '塑膠手柄', 'clip': '萬字夾', 'wax': '蠟',
            'tank': '熱水槽', 'block_big': '大銅塊', 'block_small': '小銅塊', 'box': '隔熱盒',
            'sensor': '溫度感應器', 'probe_cu': '銅塊表面', 'probe_w': '木塊表面', 'hand': '手'},
     'en': {'water': 'water', 'hotw': 'hot water', 'soup': 'soup', 'lid': 'lid', 'heater': 'immersion heater', 'jm': 'joulemeter',
            'supply': 'to power supply', 'ins': 'insulation', 'cu': 'copper', 'al': 'aluminium', 'fe': 'iron', 'steel': 'steel',
            'glass': 'glass', 'wood': 'wood', 'brass': 'brass', 'paper': 'paper', 'flame': 'flame',
            'ice': 'ice (held down by wire gauze)', 'tube': 'test tube', 'tray_al': 'aluminium tray',
            'tray_pl': 'plastic tray', 'icecube': 'ice cube', 'fil': 'tungsten filament', 'X': 'X', 'Y': 'Y',
            'base': 'copper base', 'body': 'stainless steel pot', 'handle': 'Bakelite handle', 'knob': 'Bakelite knob',
            'slid': 'stainless steel lid', 'tip': 'copper tip', 'shaft': 'steel tube', 'grip': 'plastic handle',
            'clip': 'paper clip', 'wax': 'wax', 'tank': 'hot water tank', 'block_big': 'large copper block',
            'block_small': 'small copper block', 'box': 'insulated box', 'sensor': 'temperature sensor',
            'probe_cu': 'copper surface', 'probe_w': 'wood surface', 'hand': 'hand'}}


def beaker(x, y, w, h, lev, fill='gray!15'):
    s = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x, y, x + w, y + lev)
    s += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + h, x, y, x + w, y, x + w, y + h)
    s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + lev, x + w, y + lev)
    return s


def flame(x, y, h=0.9, w=0.28):
    """火焰：底部在 (x,y)。"""
    s = (r'\draw[line width=0.6pt,fill=gray!25] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) '
         r'.. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f);') % (
        x - w * 0.6, y, x - w * 1.1, y + h * 0.4, x - w * 0.2, y + h * 0.6, x, y + h,
        x + w * 0.2, y + h * 0.6, x + w * 1.1, y + h * 0.4, x + w * 0.6, y)
    s += r'\draw[line width=0.4pt,fill=white] (%.3f,%.3f) .. controls (%.3f,%.3f) .. (%.3f,%.3f) .. controls (%.3f,%.3f) .. (%.3f,%.3f);' % (
        x - w * 0.3, y, x - w * 0.4, y + h * 0.3, x, y + h * 0.5, x + w * 0.4, y + h * 0.3, x + w * 0.3, y)
    return s


def burner(x, y, h=0.9):
    """本生燈管（頂部在 (x,y)）加火焰。"""
    s = r'\draw[line width=0.7pt,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.15, y - h, x + 0.15, y)
    s += r'\draw[line width=0.7pt,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.45, y - h - 0.15, x + 0.45, y - h)
    return s + flame(x, y, 0.85, 0.26)


def table(rows, hw=2.4, cw=1.5, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node[text height=1.6ex,text depth=0.4ex] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[text height=1.6ex,text depth=0.4ex] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def graph(xmax, xmaj, ymax, ymaj, xlab, ylab, curves, u=1.0, minor=5, labels=(), grid=True, ymin=0, ticks=True):
    """方格線圖：兩軸每主刻度間距 u cm，每主格分 minor 小格（正方形）。"""
    nx, ny = round(xmax / xmaj), round((ymax - ymin) / ymaj)
    X = lambda v: v / xmaj * u
    Y = lambda v: (v - ymin) / ymaj * u
    b = PIC
    if grid:
        s = u / minor
        b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (s, nx * u, ny * u)
        b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (u, nx * u, ny * u)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * u + 0.5, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * u + 0.5, ylab)
    if ticks:
        for i in range(1, nx + 1):
            b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below] {%s};' % (i * u, g(i * xmaj))
        for j in range(1, ny + 1):
            b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left] {%s};' % (j * u, g(ymin + j * ymaj))
        b += r'\node[below left] at (0,0) {%s};' % (g(ymin) if ymin else '0')
    else:
        b += r'\node[below left] at (0,0) {0};'
    for pts, opt in curves:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y, t, pos in labels:
        b += r'\node[%s] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t)
    return b + END


def expc(T0, Tf, k, t1, n=40, t0=0):
    return [(t0 + (t1 - t0) * i / n, Tf + (T0 - Tf) * math.exp(-k * (t1 - t0) * i / n)) for i in range(n + 1)]


def fig_heater(L, therm=True, jm=True, lid=True):
    """燒杯內的水，浸沒式電熱器、溫度計，電熱器接焦耳計。"""
    b = PIC + r'\fill[gray!8] (-0.3,-0.3) rectangle (3.3,2.2); \draw[line width=0.5pt] (-0.3,-0.3) rectangle (3.3,2.2);'
    b += r'\fill[white] (0,0) rectangle (3,2.2);'
    b += beaker(0, 0, 3.0, 2.2, 1.7)
    if lid:
        b += r'\draw[line width=0.8pt,fill=gray!40] (-0.35,2.2) rectangle (3.35,2.38);'
    # 電熱器
    b += r'\draw[line width=0.8pt,fill=white] (0.75,0.35) rectangle (1.05,3.1);'
    b += r'\draw[line width=0.6pt] (0.82,3.1) -- (0.82,4.1) -- (3.9,4.1) (0.98,3.1) -- (0.98,3.9) -- (3.9,3.9);'
    if jm:
        b += r'\draw[line width=0.8pt,fill=white] (3.9,3.65) rectangle (5.9,4.35); \node at (4.9,4.0) {%s};' % W[L]['jm']
        b += r'\draw[line width=0.6pt] (5.9,4.1) -- (6.3,4.1) (5.9,3.9) -- (6.3,3.9); \node[right] at (6.3,4.0) {%s};' % W[L]['supply']
    b += r'\draw[gray] (0.75,2.7) -- (-0.6,3.2) node[left,black] {%s};' % W[L]['heater']
    if therm:
        b += thermometer(2.1, 0.45, 3.0, 0.4)
    b += r'\draw[gray] (2.6,1.5) -- (3.6,1.5) node[right,black] {%s};' % W[L]['water']
    b += r'\draw[gray] (3.2,0.2) -- (3.6,0.4) node[right,black] {%s};' % W[L]['ins']
    return b + END


def fig_two_blocks(L, la, lb, wa=1.6, wb=2.6):
    """隔熱盒內兩塊緊貼的物體。"""
    Wt = wa + wb
    b = PIC + r'\fill[gray!20] (-0.4,-0.4) rectangle (%.2f,1.8); \fill[white] (0,0) rectangle (%.2f,1.4);' % (Wt + 0.4, Wt)
    b += r'\draw (-0.4,-0.4) rectangle (%.2f,1.8);' % (Wt + 0.4)
    ha = 1.0 if wa < wb else 1.4
    b += r'\draw[line width=0.8pt,fill=gray!50] (0,0) rectangle (%.2f,%.2f);' % (wa, ha)
    b += r'\draw[line width=0.8pt,fill=gray!10] (%.2f,0) rectangle (%.2f,1.4);' % (wa, Wt)
    b += r'\node[align=center,font=\footnotesize] at (%.2f,%.2f) {%s};' % (wa / 2, ha / 2, la)
    b += r'\node[align=center,font=\footnotesize] at (%.2f,0.7) {%s};' % (wa + wb / 2, lb)
    b += r'\draw[gray] (%.2f,1.6) -- (%.2f,2.1) node[right,black] {%s};' % (Wt + 0.2, Wt + 0.7, W[L]['box'])
    return b + END


def fig_lattice(L):
    """兩個固體的分子排列：X 振幅小、Y 振幅大。"""
    b = PIC
    for k, (lab, amp) in enumerate((('X', 0.12), ('Y', 0.27))):
        x0 = k * 4.6
        b += r'\draw[line width=0.5pt] (%.2f,-0.25) rectangle (%.2f,3.5);' % (x0, x0 + 3.8)
        for i in range(4):
            for j in range(4):
                cx, cy = x0 + 0.55 + i * 0.9, 0.3 + j * 0.9
                ang = [0, 90, 45, 135][(i + 2 * j) % 4]
                c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
                b += r'\draw[{Stealth[length=1.1mm]}-{Stealth[length=1.1mm]},line width=0.45pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (
                    cx - (0.13 + amp) * c, cy - (0.13 + amp) * s_, cx + (0.13 + amp) * c, cy + (0.13 + amp) * s_)
                b += r'\draw[fill=gray!40] (%.3f,%.3f) circle (0.13);' % (cx, cy)
        b += r'\node[below] at (%.2f,-0.3) {%s};' % (x0 + 1.9, lab)
    return b + END


def fig_bulb_beaker(L, tf, tw):
    b = PIC + bulb(0.8, 1.6, 1.6, rays=True)
    b += r'\draw[gray] (0.8,1.68) -- (-0.5,2.6) node[above,black] {%s %s};' % (W[L]['fil'], tf)
    b += beaker(3.0, 0, 2.0, 1.9, 1.4) + thermometer(4.0, 0.4, 2.6, 0.75)
    b += r'\node[below] at (4.0,-0.05) {%s %s};' % (W[L]['water'], tw)
    return b + END


def fig_rods(L, mats, mode='wax', length=4.6):
    """側視：左邊熱水槽，數支棒穿過槽壁伸出。mode='wax'：棒塗上蠟；'clip'：棒末端以蠟黏住萬字夾。"""
    n = len(mats)
    H = 0.9 + 0.95 * n
    b = PIC + r'\fill[gray!20] (0,0) rectangle (1.6,%.2f);' % (H - 0.3)
    b += r'\draw[line width=0.9pt] (0,%.2f) -- (0,0) -- (1.6,0) -- (1.6,%.2f);' % (H, H)
    b += r'\draw[line width=0.4pt] (0,%.2f) -- (1.6,%.2f);' % (H - 0.3, H - 0.3)
    b += r'\node[align=center] at (0.8,%.2f) {%s};' % (0.4, W[L]['hotw'])
    b += r'\node[above] at (0.8,%.2f) {%s};' % (H, W[L]['tank'])
    for i, m in enumerate(mats):
        y = H - 0.75 - i * 0.95
        b += r'\draw[line width=0.6pt,fill=white] (0.9,%.3f) rectangle (%.3f,%.3f);' % (y - 0.07, 1.6 + length, y + 0.07)
        if mode == 'wax':
            b += r'\draw[line width=0.4pt,fill=gray!50] (1.6,%.3f) rectangle (%.3f,%.3f);' % (y - 0.14, 1.6 + length, y + 0.14)
        if mode == 'clip':
            xe = 1.6 + length - 0.25
            b += r'\fill[gray!60] (%.3f,%.3f) circle (0.09);' % (xe, y - 0.12)
            b += r'\draw[line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=180,end angle=360,radius=0.07] -- (%.3f,%.3f);' % (
                xe - 0.07, y - 0.15, xe - 0.07, y - 0.5, xe + 0.07, y - 0.2)
        b += r'\node[right] at (%.3f,%.3f) {%s};' % (1.7 + length, y, m)
    if mode == 'wax':
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[right,black] {%s};' % (2.6, H - 0.65, 2.9, H - 0.2, W[L]['wax'])
    else:
        xe = 1.6 + length - 0.25
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[left,black] {%s};' % (xe - 0.08, H - 0.75 - 0.4, xe - 1.0, H - 0.25, W[L]['clip'])
    return b + END


def fig_testtube(L):
    """傾斜試管（與水平成 35°）：冰在底部，火焰加熱試管上部的水。"""
    ad = 55
    ang = math.radians(ad)
    ux, uy = math.sin(ang), math.cos(ang)      # 沿管方向（向上）
    px, py = math.cos(ang), -math.sin(ang)     # 垂直管方向（向右下）
    r, Lt, lev = 0.28, 5.0, 4.3
    P = lambda s_, t: (s_ * ux + t * px, s_ * uy + t * py)
    def pt(s_, t):
        return '(%.3f,%.3f)' % P(s_, t)
    b = PIC + r'\fill[gray!15] %s -- %s arc[start angle=%.1f,end angle=%.1f,radius=%.3f] -- %s -- cycle;' % (
        pt(lev, -r), pt(0, -r), 180 - ad, 360 - ad, r, pt(lev, r))
    b += r'\fill[gray!45] %s -- %s -- %s -- %s -- cycle;' % (pt(0.05, -r * 0.8), pt(0.8, -r * 0.8), pt(0.8, r * 0.8), pt(0.05, r * 0.8))
    for k in range(5):
        b += r'\draw[line width=0.4pt] %s -- %s;' % (pt(0.9 + k * 0.08, -r), pt(0.9 + k * 0.08, r))
    b += r'\draw[line width=0.8pt] %s -- %s arc[start angle=%.1f,end angle=%.1f,radius=%.3f] -- %s;' % (
        pt(Lt, -r), pt(0, -r), 180 - ad, 360 - ad, r, pt(Lt, r))
    b += r'\draw[line width=0.4pt] %s -- %s;' % (pt(lev, -r), pt(lev, r))
    sx, sy = P(3.4, r)
    b += flame(sx, sy - 0.95, 0.9, 0.26)
    b += r'\draw[line width=0.7pt,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (sx - 0.15, sy - 1.9, sx + 0.15, sy - 0.95)
    ix, iy = P(0.4, -r)
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[left,black] {%s};' % (ix, iy, ix - 0.7, iy + 0.5, W[L]['ice'])
    wx, wy = P(2.6, -r)
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[left,black] {%s};' % (wx, wy, wx - 0.7, wy + 0.3, W[L]['water'])
    b += r'\node[right] at (%.3f,%.3f) {%s};' % (sx + 0.4, sy - 0.6, W[L]['flame'])
    tx, ty = P(Lt, r)
    b += r'\node[right] at (%.3f,%.3f) {%s};' % (tx + 0.05, ty, W[L]['tube'])
    return b + END


def fig_cyl(L):
    """一半黃銅一半木的圓柱，紙條緊包接合處，火焰在下面。"""
    b = PIC + r'\draw[line width=0.7pt,fill=gray!45] (0,0) rectangle (2.5,0.7);'
    for k in range(9):
        b += r'\draw[line width=0.3pt,gray] (%.2f,0.08) .. controls (%.2f,0.35) .. (%.2f,0.62);' % (2.6 + k * 0.27, 2.75 + k * 0.27, 2.62 + k * 0.27)
    b += r'\draw[line width=0.7pt] (2.5,0) rectangle (5.0,0.7);'
    b += r'\draw[line width=0.6pt,fill=white,fill opacity=0.85] (1.5,-0.05) rectangle (3.5,0.75);'
    for k in range(4):
        b += r'\draw[line width=0.3pt] (%.2f,-0.05) -- (%.2f,0.75);' % (1.75 + k * 0.5, 1.95 + k * 0.5)
    b += r'\node[above] at (0.8,0.75) {%s}; \node[above] at (4.3,0.75) {%s};' % (W[L]['brass'], W[L]['wood'])
    b += r'\draw[gray] (2.5,0.75) -- (2.5,1.25) node[above,black] {%s};' % W[L]['paper']
    b += flame(2.5, -1.15, 0.95, 0.3)
    b += r'\draw[line width=0.7pt,fill=white] (2.35,-2.05) rectangle (2.65,-1.15);'
    b += r'\node[right] at (2.85,-0.9) {%s};' % W[L]['flame']
    return b + END


def fig_trays(L, temp):
    b = PIC
    for k, key in enumerate(('tray_al', 'tray_pl')):
        x0 = k * 3.8
        b += r'\draw[line width=0.8pt,fill=%s] (%.2f,0) rectangle (%.2f,0.35);' % ('gray!45' if k == 0 else 'white', x0, x0 + 2.8)
        b += r'\draw[line width=0.6pt,fill=white] (%.2f,0.35) rectangle (%.2f,1.05);' % (x0 + 1.05, x0 + 1.75)
        b += r'\node[below] at (%.2f,-0.05) {%s};' % (x0 + 1.4, W[L][key])
    b += r'\draw[gray] (1.75,0.85) -- (2.6,1.4) node[right,black] {%s};' % W[L]['icecube']
    return b + END


def fig_pan(L):
    b = PIC + r'\fill[gray!60] (0,0) rectangle (3.4,0.18);'
    b += r'\draw[line width=0.8pt] (0,0) rectangle (3.4,0.18);'
    b += r'\draw[line width=1.1pt] (0,0.18) -- (0,1.8) (3.4,0.18) -- (3.4,1.8);'
    b += r'\fill[gray!15] (0.03,0.18) rectangle (3.37,1.3);'
    b += r'\draw[line width=0.8pt] (-0.1,1.85) -- (3.5,1.85); \draw[line width=0.8pt,fill=gray!80] (1.45,1.85) rectangle (1.95,2.15);'
    b += r'\draw[line width=0.8pt,fill=gray!80] (3.4,1.2) -- (5.6,1.35) -- (5.6,1.6) -- (3.4,1.55) -- cycle;'
    b += r'\node[below] at (1.7,-0.05) {%s};' % W[L]['base']
    b += r'\draw[gray] (0,1.0) -- (-0.4,1.0) node[left,black] {%s};' % W[L]['body']
    b += r'\draw[gray] (5.0,1.48) -- (5.4,2.1) node[above,black] {%s};' % W[L]['handle']
    b += r'\draw[gray] (1.7,2.15) -- (1.9,2.7) node[above,black] {%s};' % W[L]['knob']
    b += r'\draw[gray] (0.2,1.85) -- (-0.4,2.3) node[left,black] {%s};' % W[L]['slid']
    b += r'\node at (1.7,0.7) {%s};' % W[L]['soup']
    return b + END


def fig_iron(L):
    """電烙鐵：銅烙鐵頭、鋼管、塑膠手柄。"""
    b = PIC + r'\draw[line width=0.7pt,fill=gray!55] (0,0.15) -- (0.7,0.0) -- (1.6,0.0) -- (1.6,0.3) -- (0.7,0.3) -- cycle;'
    b += r'\draw[line width=0.7pt,fill=white] (1.6,-0.02) rectangle (4.6,0.32);'
    b += r'\draw[line width=0.7pt,fill=gray!85] (4.6,-0.15) rectangle (7.0,0.45);'
    b += r'\draw[line width=0.7pt] (7.0,0.15) .. controls (7.5,0.15) and (7.6,-0.3) .. (8.1,-0.3);'
    b += r'\node[below] at (0.8,-0.05) {%s}; \node[below] at (3.1,-0.05) {%s}; \node[below] at (5.8,-0.2) {%s};' % (
        W[L]['tip'], W[L]['shaft'], W[L]['grip'])
    return b + END


CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(2203)


def _pick():
    m = min(CNT.values())
    return _rnd.choice([k for k in 'ABCD' if CNT[k] == m])


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """correct / wrong 可以是字串或 (中, 英)。why 內 @1 @2 @3 換成三個錯誤選項的字母。"""
    letter = letter or _pick()
    CNT[letter] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    wl = [c for c in 'ABCD' if c != letter]
    for i, c in enumerate(wl):
        why_zh = why_zh.replace('@%d' % (i + 1), c)
        why_en = why_en.replace('@%d' % (i + 1), c)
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


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
_ORD = ['1', '2', '3', '12', '13', '23', '123']


def mcs(diff, zh, en, cor, wrong, why_zh, why_en, **kw):
    """判斷題：四個選項按 (1)…(1)(2)(3) 次序排列。"""
    keys = sorted([cor] + list(wrong), key=_ORD.index)
    letter = 'ABCD'[keys.index(cor)]
    CNT[letter] += 1
    opts = [ST[k] for k in keys]
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en,
         'opts_zh': [o[0] for o in opts], 'opts_en': [o[1] for o in opts]}
    CHECK.append((d['opts_zh'], ST[cor][0], letter))
    CHECK.append((d['opts_en'], ST[cor][1], letter))
    d.update(kw)
    return d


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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def kJ(x):
    return sf(x / 1000, 3)


Q = []
NUM = {}   # 數值自檢

# =====================================================================
# 課題 concept：熱、溫度與內能
# =====================================================================
T = 'concept'

# ---------- MC（33）：易 10、中 16、難 7 ----------
# C1 易：內能定義
Q.append(mc(1,
    r'物體的內能是指',
    r'The internal energy of an object is',
    ('物體內所有分子的動能與勢能的總和', 'the sum of the kinetic energy and potential energy of all the molecules in the object'),
    [('物體內分子的平均動能', 'the average kinetic energy of the molecules in the object'),
     ('因溫度差而由物體轉移到周圍的能量', 'the energy transferred from the object to the surroundings due to a temperature difference'),
     ('整個物體因移動而具有的動能', 'the kinetic energy of the object as a whole due to its motion')],
    r'內能是物體內所有分子的動能（無規運動）與勢能（分子之間的作用力）的總和。@1：分子的平均動能只與溫度有關；@2：這是「熱」的意思；@3：整個物體移動的動能不屬於內能。',
    r'Internal energy is the sum of the KE (random motion) and PE (due to intermolecular forces) of all the molecules. @1: the average KE of molecules is related to temperature only; @2: this describes heat; @3: the KE of the whole object in motion is not part of internal energy.'))

# C2 易：熱的定義
Q.append(mc(1,
    r'下列哪一項最能描述「熱」？',
    r'Which of the following best describes heat?',
    ('因兩物體之間有溫度差而轉移的能量', 'the energy transferred between two objects because of a temperature difference'),
    [('物體內所儲存的能量', 'the energy stored in an object'),
     ('量度物體有多冷或多熱的物理量', 'a quantity measuring how hot or cold an object is'),
     ('由內能較多的物體流向內能較少的物體的能量', 'the energy flowing from an object with more internal energy to one with less internal energy')],
    r'熱是因溫度差而轉移的能量，是「正在轉移」中的能量，物體不會「含有」熱。@1：物體內儲存的是內能；@2：這是溫度；@3：熱的方向由溫度決定，不是由內能多少決定。',
    r'Heat is the energy transferred because of a temperature difference; it is energy in transit and an object does not "contain" heat. @1: the energy stored is internal energy; @2: this is temperature; @3: the direction depends on temperature, not on the amount of internal energy.'))

# C3 易：單位
Q.append(mc(1,
    r'下列哪一個物理量\textbf{不是}以焦耳（J）作單位？',
    r'Which of the following quantities is \textbf{not} measured in joules (J)?',
    ('溫度', 'temperature'),
    [('內能', 'internal energy'), ('物體吸收的熱', 'heat absorbed by an object'), ('一個分子的動能', 'kinetic energy of a molecule')],
    r'溫度的單位是 °C 或 K。內能、熱和分子的動能都是能量，單位是 J。',
    r'Temperature is measured in °C or K. Internal energy, heat and the kinetic energy of a molecule are all forms of energy, measured in J.'))

# C4 易：氣體受熱，分子運動
Q.append(mc(1,
    r'一個密封膠瓶內的空氣在陽光下由 22 °C 升溫至 35 °C。下列哪一項描述瓶內空氣分子的改變？',
    r'The air in a sealed plastic bottle is warmed in sunlight from 22 °C to 35 °C. Which of the following describes the change in the air molecules in the bottle?',
    ('分子的平均速率增加', 'The average speed of the molecules increases.'),
    [('每個分子都變大了', 'Each molecule becomes larger.'),
     ('瓶內分子的數目增加', 'The number of molecules in the bottle increases.'),
     ('分子的平均動能減少', 'The average kinetic energy of the molecules decreases.')],
    r'溫度上升，分子無規運動的平均動能增加，即平均速率增加。分子大小和數目（密封）都不變。@3 與事實相反。',
    r'As the temperature rises, the average KE of the random motion of the molecules increases, so their average speed increases. The size and number of molecules (sealed bottle) do not change. @3 is the opposite.'))

# C5 易：熱平衡
Q.append(mc(1,
    r'兩個物體互相接觸一段時間後，它們之間不再有淨能量轉移。這兩個物體必定具有相同的',
    r'Two objects are in contact. After some time, there is no longer any net energy transfer between them. The two objects must have the same',
    ('溫度', 'temperature'),
    [('內能', 'internal energy'), ('質量', 'mass'), ('分子數目', 'number of molecules')],
    r'沒有淨能量轉移表示兩物體已達熱平衡，即溫度相同。它們的內能、質量和分子數目都可以不同。',
    r'No net energy transfer means the objects are in thermal equilibrium, i.e. at the same temperature. Their internal energy, mass and number of molecules can be different.'))

# C6 易：熱杯在房中
Q.append(mc(1,
    r'一隻盛有 65 °C 熱朱古力的杯放在 24 °C 的房間內。下列哪一項正確？',
    r'A mug of hot chocolate at 65 °C is put in a room at 24 °C. Which of the following is correct?',
    ('能量由熱朱古力轉移到周圍空氣，直至熱朱古力的溫度降至 24 °C', 'Energy is transferred from the hot chocolate to the surrounding air until its temperature falls to 24 °C.'),
    [('能量由熱朱古力轉移到空氣，直至兩者的內能相同', 'Energy is transferred from the hot chocolate to the air until their internal energies are equal.'),
     ('「冷」由空氣轉移到熱朱古力', '"Coldness" is transferred from the air to the hot chocolate.'),
     ('熱朱古力所含的熱用完後便停止冷卻', 'The hot chocolate stops cooling when the heat it contains is used up.')],
    r'能量由高溫處轉移到低溫處，直至溫度相同（24 °C）為止。@1：停止的條件是溫度相同，不是內能相同；@2：沒有「冷」轉移；@3：物體不含熱，而且熱朱古力降至室溫時仍有內能。',
    r'Energy flows from higher to lower temperature until the temperatures are equal (24 °C). @1: the condition is equal temperature, not equal internal energy; @2: there is no transfer of "coldness"; @3: objects do not contain heat, and the drink still has internal energy at room temperature.'))

# C7 易：選出正確句子
Q.append(mc(1,
    r'下列哪一句是正確的？',
    r'Which of the following statements is correct?',
    ('物體的溫度愈高，其分子的平均動能愈大。', 'The higher the temperature of an object, the greater the average kinetic energy of its molecules.'),
    [('溫度較高的物體一定有較多內能。', 'An object at a higher temperature must have more internal energy.'),
     ('溫度是物體內所有分子動能的總和。', 'Temperature is the total kinetic energy of all the molecules in an object.'),
     ('物體冷卻時，把「冷」傳給周圍。', 'When an object cools, it passes "coldness" to the surroundings.')],
    r'溫度與分子的平均動能有關。@1：內能還與分子數目（質量）有關，例如一大桶溫水的內能可以比一滴熱水多；@2：總動能是內能的一部分，不是溫度；@3：物體冷卻時是失去能量，沒有「冷」這種東西被轉移。',
    r'Temperature is related to the average KE of the molecules. @1: internal energy also depends on the number of molecules (mass), e.g. a large tub of warm water can have more internal energy than a drop of hot water; @2: the total KE is part of internal energy, not temperature; @3: a cooling object loses energy; no "coldness" is transferred.'))

# C8 易：溫泉與冰山（判斷）
Q.append(mcs(1,
    r'比較一小杯 60 °C 的溫泉水與一座 −5 °C 的巨大冰山。下列哪些敘述正確？\\(1) 溫泉水分子的平均動能較大。\\(2) 冰山的內能可以比溫泉水的大。\\(3) 冰山內的水分子沒有動能。',
    r'Compare a small cup of hot spring water at 60 °C with a huge iceberg at −5 °C. Which of the following statements are correct?\\(1) The average kinetic energy of the molecules of the hot spring water is greater.\\(2) The internal energy of the iceberg can be greater than that of the hot spring water.\\(3) The water molecules in the iceberg have no kinetic energy.',
    '12', ['1', '13', '123'],
    r'(1) 對：溫度較高，分子平均動能較大。(2) 對：冰山分子數目多得多，內能（所有分子能量的總和）可以較大。(3) 錯：冰內的分子仍在固定位置附近振動，有動能。',
    r'(1) Correct: higher temperature, greater average KE. (2) Correct: the iceberg has far more molecules, so its internal energy (total energy of all molecules) can be greater. (3) Wrong: molecules in ice still vibrate about fixed positions and have KE.'))

# C9 易：冰塊升溫（判斷）
Q.append(mcs(1,
    r'一塊 −18 °C 的冰塊從冰格取出，放在碟上，數分鐘後溫度升至 −4 °C（仍未開始熔化）。在這段時間內，冰塊的下列哪些量增加了？\\(1) 分子的平均動能\\(2) 內能\\(3) 分子數目',
    r'An ice cube at −18 °C is taken out of a freezer and put on a plate. A few minutes later its temperature has risen to −4 °C (it has not started to melt). During this time, which of the following quantities of the ice cube have increased?\\(1) average kinetic energy of the molecules\\(2) internal energy\\(3) number of molecules',
    '12', ['1', '2', '123'],
    r'冰塊從周圍吸收能量，溫度上升，所以分子的平均動能增加，內能也增加。冰塊沒有熔化或蒸發，分子數目不變，(3) 錯。',
    r'The ice absorbs energy from the surroundings and its temperature rises, so the average KE of the molecules and the internal energy both increase. No melting or evaporation occurs, so the number of molecules is unchanged; (3) is wrong.'))

# C10 易：溫度計讀數穩定
Q.append(mc(1,
    r'一名學生把一支室溫的溫度計放入一杯熱水中，溫度計的讀數上升，然後保持不變。讀數保持不變時，',
    r'A student puts a thermometer at room temperature into a cup of hot water. The reading rises and then stays constant. When the reading stays constant,',
    ('溫度計與熱水已達到熱平衡，兩者溫度相同', 'the thermometer and the hot water have reached thermal equilibrium and are at the same temperature'),
    [('溫度計與熱水的內能相同', 'the thermometer and the hot water have the same internal energy'),
     ('熱水已沒有內能可以轉移給溫度計', 'the hot water has no internal energy left to transfer to the thermometer'),
     ('溫度計內的液體已全部受熱膨脹至最大體積', 'the liquid in the thermometer has expanded to its maximum possible volume')],
    r'溫度計讀數穩定，表示溫度計與熱水之間不再有淨能量轉移，即兩者溫度相同（熱平衡）；溫度計就是利用熱平衡來量度溫度的。@1：兩者內能一般不同；@2：熱水仍有大量內能；@3：液柱只升至與水溫對應的位置。',
    r'A steady reading means there is no longer net energy transfer, i.e. the thermometer and the water are at the same temperature (thermal equilibrium); this is how a thermometer measures temperature. @1: their internal energies are generally different; @2: the water still has a lot of internal energy; @3: the liquid only rises to the level corresponding to the water temperature.',
    fig_zh=PIC + beaker(0, 0, 2.2, 1.9, 1.4) + thermometer(1.1, 0.4, 2.7, 0.75) + r'\node[right] at (2.3,0.7) {熱水};' + END,
    fig_en=PIC + beaker(0, 0, 2.2, 1.9, 1.4) + thermometer(1.1, 0.4, 2.7, 0.75) + r'\node[right] at (2.3,0.7) {hot water};' + END))

# C11 中：相同物體 80/20（判斷）
Q.append(mcs(2,
    r'兩塊相同（同物料、同質量）的鋁塊 X 和 Y 分別是 80 °C 和 20 °C。把它們緊貼放進一個隔熱盒內，如下圖所示。忽略盒吸收的能量。下列哪些敘述正確？\\(1) 最後兩塊鋁塊的溫度都是 50 °C。\\(2) X 失去的能量等於 Y 獲得的能量。\\(3) 最後 X 的內能等於 Y 的內能。',
    r'Two identical aluminium blocks X and Y (same material and mass) are at 80 °C and 20 °C respectively. They are put in contact in an insulated box, as shown. Neglect the energy absorbed by the box. Which of the following statements are correct?\\(1) Finally both blocks are at 50 °C.\\(2) The energy lost by X equals the energy gained by Y.\\(3) Finally the internal energy of X equals that of Y.',
    '123', ['1', '12', '23'],
    r'(2) 盒隔熱，X 失去的能量全部由 Y 獲得。(1) 兩塊相同，X 降溫多少 Y 便升溫多少，最後都是 $\dfrac{80+20}{2}=50$ °C。(3) 兩塊相同的鋁塊在相同溫度時，內能相同。',
    r'(2) The box is insulated, so all the energy lost by X is gained by Y. (1) The blocks are identical, so the fall in temperature of X equals the rise of Y; both end at $\dfrac{80+20}{2}=50$ °C. (3) Identical blocks at the same temperature have the same internal energy.',
    **figs(lambda L: fig_two_blocks(L, 'X\\\\80 °C', 'Y\\\\20 °C', 2.0, 2.0))))

# C12 中：打鐵淬火（判斷）
Q.append(mcs(2,
    r'鐵匠把一塊 450 °C 的燒紅鐵塊放入一大桶 25 °C 的水中。水的內能比鐵塊的大得多。下列哪些敘述正確？\\(1) 淨能量由鐵塊轉移到水。\\(2) 水的內能增加。\\(3) 當鐵塊的內能等於水的內能時，能量轉移便停止。',
    r'A blacksmith puts a red-hot iron block at 450 °C into a large tank of water at 25 °C. The internal energy of the water is much greater than that of the iron block. Which of the following statements are correct?\\(1) There is a net energy transfer from the iron block to the water.\\(2) The internal energy of the water increases.\\(3) The energy transfer stops when the internal energy of the iron block equals that of the water.',
    '12', ['13', '23', '123'],
    r'淨能量轉移的方向由溫度決定：鐵塊溫度較高，所以能量由鐵塊轉移到水，水的內能增加。(3) 錯：能量轉移在兩者溫度相同時才停止，與內能是否相等無關。',
    r'The direction of net energy transfer depends on temperature: the iron is hotter, so energy goes from the iron to the water and the internal energy of the water increases. (3) Wrong: the transfer stops when the temperatures are equal, not when the internal energies are equal.'))

# C13 中：線圖找熱平衡時刻
pts_P = expc(90, 42, 0.55, 8)
pts_Q = expc(10, 42, 0.55, 8)
Q.append(mc(2,
    r'一塊熱金屬塊 P 和一塊冷金屬塊 Q 在時間 $t=0$ 時緊貼放進一個隔熱盒內。下圖顯示兩者的溫度 $\theta$ 怎樣隨時間 $t$ 改變。在圖中所示的哪段時間內，P 與 Q 之間有淨能量轉移？',
    r'A hot metal block P and a cold metal block Q are put in contact in an insulated box at time $t=0$. The graph shows how their temperatures $\theta$ change with time $t$. During which of the times shown is there a net energy transfer between P and Q?',
    ('只在 $t=0$ 至 $t_2$ 期間', 'only from $t=0$ to $t_2$'),
    [('只在 $t=0$ 至 $t_1$ 期間', 'only from $t=0$ to $t_1$'),
     ('只在 $t_2$ 之後', 'only after $t_2$'),
     ('由 $t=0$ 至 $t_3$ 整段時間', 'during the whole time from $t=0$ to $t_3$')],
    r'只要兩者有溫度差，便有淨能量由 P 轉移到 Q。在 $t_2$ 時兩條線相遇（溫度相同，達熱平衡），之後再沒有淨能量轉移。@1：$t_1$ 至 $t_2$ 期間仍有溫度差；@2：$t_2$ 之後溫度相同；@3：漏看了 $t_2$ 後溫度已相同。',
    r'As long as there is a temperature difference, there is a net energy transfer from P to Q. At $t_2$ the two curves meet (same temperature, thermal equilibrium); after that there is no net energy transfer. @1: there is still a temperature difference between $t_1$ and $t_2$; @2: the temperatures are equal after $t_2$; @3: ignores that the temperatures are equal after $t_2$.',
    fig=PIC + r'\draw[-{Stealth[length=2mm]}] (0,0) -- (6.4,0) node[right] {$t$}; \draw[-{Stealth[length=2mm]}] (0,0) -- (0,3.6) node[above] {$\theta$};'
        + r'\draw[thick] (0,3.1) .. controls (1.2,2.0) and (2.4,1.75) .. (3.6,1.7) -- (6.0,1.7);'
        + r'\draw[thick] (0,0.35) .. controls (1.2,1.4) and (2.4,1.65) .. (3.6,1.7);'
        + r'\node[right] at (0.15,3.1) {P}; \node[right] at (0.15,0.35) {Q};'
        + r'\draw[dashed] (1.6,0) -- (1.6,2.15) (3.6,0) -- (3.6,1.7) (5.4,0) -- (5.4,1.7);'
        + r'\node[below] at (1.6,0) {$t_1$}; \node[below] at (3.6,0) {$t_2$}; \node[below] at (5.4,0) {$t_3$}; \node[below left] at (0,0) {0};' + END))

# C14 中：列車上的熱水瓶
Q.append(mc(2,
    r'一個密封保溫瓶內盛有 45 °C 的水，放在一列以 30 m s$^{-1}$ 勻速行駛的列車上。與列車靜止時比較（水溫相同），瓶內水的內能',
    r'A sealed vacuum flask contains water at 45 °C. It is placed on a train moving at a uniform speed of 30 m s$^{-1}$. Compared with when the train is at rest (same water temperature), the internal energy of the water in the flask',
    ('不變，因為整個瓶子移動的動能不屬於內能', 'is unchanged, because the kinetic energy of the flask moving as a whole is not part of internal energy'),
    [('較大，因為水分子跟隨列車移動得較快', 'is greater, because the water molecules move faster with the train'),
     ('較大，因為水的動能增加了', 'is greater, because the kinetic energy of the water has increased'),
     ('較小，因為部分內能轉為列車的動能', 'is smaller, because part of the internal energy is converted into the kinetic energy of the train')],
    r'內能只計分子的無規運動動能和分子之間的勢能。整個瓶子隨列車移動屬整體的動能，不影響分子的無規運動；水溫不變，內能不變。@1、@2：把整體運動誤當作分子的無規運動；@3：沒有這種能量轉換。',
    r'Internal energy only includes the KE of the random motion of molecules and the PE between molecules. The motion of the flask with the train is KE of the whole object and does not change the random motion; the temperature is unchanged, so the internal energy is unchanged. @1, @2: whole-body motion mistaken for random molecular motion; @3: no such energy conversion occurs.'))

# C15 中：搓手（判斷）
Q.append(mcs(2,
    r'在寒冷的天氣，一名學生用力搓手，雙手變暖。下列哪些敘述正確？\\(1) 雙手的內能增加。\\(2) 能量以熱的形式由周圍空氣轉移到雙手，令雙手變暖。\\(3) 雙手皮膚內分子的平均動能增加。',
    r'On a cold day, a student rubs his hands together hard and his hands become warm. Which of the following statements are correct?\\(1) The internal energy of the hands increases.\\(2) Energy is transferred as heat from the surrounding air to the hands, making them warm.\\(3) The average kinetic energy of the molecules in the skin of the hands increases.',
    '13', ['12', '23', '123'],
    r'搓手時對手作功，令手的內能增加，溫度上升，分子的平均動能增加，所以 (1)、(3) 對。(2) 錯：周圍空氣比手冷，能量不會以熱的形式由空氣流向手；手變暖是因為作功，不是因為受熱。',
    r'Rubbing does work on the hands, increasing their internal energy; the temperature rises, so the average KE of the molecules increases: (1) and (3) are correct. (2) Wrong: the air is colder than the hands, so heat does not flow from the air to the hands; the hands warm up because work is done, not because of heating.'))

# C16 中：蠟熔化（判斷）
Q.append(mcs(2,
    r'一塊固態蠟放在熱水浴中加熱。蠟在熔化期間溫度保持不變。在熔化期間，下列哪些敘述正確？\\(1) 蠟分子的平均動能不變。\\(2) 蠟分子的平均勢能增加。\\(3) 蠟的內能不變。',
    r'A block of solid wax is heated in a hot water bath. Its temperature stays constant while it melts. During melting, which of the following statements are correct?\\(1) The average kinetic energy of the wax molecules is unchanged.\\(2) The average potential energy of the wax molecules increases.\\(3) The internal energy of the wax is unchanged.',
    '12', ['13', '23', '123'],
    r'溫度不變，所以分子的平均動能不變。蠟吸收能量用來克服分子之間的作用力，分子的勢能增加。動能不變而勢能增加，所以內能增加，(3) 錯。',
    r'The temperature is constant, so the average KE is unchanged. The energy absorbed is used to overcome the intermolecular forces, so the PE of the molecules increases. KE unchanged and PE increased means the internal energy increases; (3) is wrong.'))

# C17 中：燈泡鎢絲與熱水（判斷）
Q.append(mcs(2,
    r'下圖中，一盞亮着的燈泡的鎢絲溫度為 2500 °C，旁邊燒杯內有 1.5 kg、60 °C 的水。下列哪些敘述正確？\\(1) 鎢絲粒子的平均動能比水分子的大。\\(2) 鎢絲的內能必定比燒杯內的水大。\\(3) 關掉燈泡後，淨能量由鎢絲轉移到周圍，直至鎢絲的溫度與周圍相同。',
    r'In the figure, the filament of a lit light bulb is at 2500 °C. Beside it, a beaker contains 1.5 kg of water at 60 °C. Which of the following statements are correct?\\(1) The average kinetic energy of the filament particles is greater than that of the water molecules.\\(2) The internal energy of the filament must be greater than that of the water in the beaker.\\(3) After the bulb is switched off, there is a net energy transfer from the filament to the surroundings until the filament is at the same temperature as the surroundings.',
    '13', ['1', '12', '23'],
    r'(1) 對：鎢絲溫度高得多。(2) 錯：鎢絲質量很小（粒子數目少），內能未必比 1.5 kg 的水大。(3) 對：關燈後鎢絲溫度高於周圍，能量轉移到周圍，直至溫度相同。',
    r'(1) Correct: the filament is much hotter. (2) Wrong: the filament has a very small mass (few particles), so its internal energy need not be greater than that of 1.5 kg of water. (3) Correct: after switching off, the filament is hotter than its surroundings and loses energy until the temperatures are equal.',
    **figs(fig_bulb_beaker, '2500 °C', '60 °C')))

# C18 中：E = Pt（800 W, 3 min）
P18, t18 = 800, 3 * 60
E18 = P18 * t18
Q.append(mc(2,
    r'把一個 800 W 的浸沒式電熱器放進一個隔熱容器的水中，開動 3.0 分鐘。假設沒有能量散失，水的內能增加了多少？',
    r'An 800 W immersion heater is placed in water in an insulated container and switched on for 3.0 minutes. Assuming no energy loss, by how much does the internal energy of the water increase?',
    kJ(E18) + ' kJ', [g(P18 * 3) + ' J', sf(P18 * 3 / 1000 * 60 / 1000, 3) + ' kJ', g(P18 / 1000 * 3 * 60) + ' J'],
    r'$E=Pt=800\times(3.0\times60)=%s$ J $=%s$ kJ，沒有能量散失，全部成為水的內能。@1：分鐘沒有轉換為秒；@2：數值錯誤換算（多除了 1000）；@3：功率用了 kW 而答案寫成 J。' % (g(E18), kJ(E18)),
    r'$E=Pt=800\times(3.0\times60)=%s$ J $=%s$ kJ; with no energy loss it all becomes internal energy of the water. @1: minutes not converted to seconds; @2: divided by 1000 one extra time; @3: power used in kW but the answer written in J.' % (g(E18), kJ(E18))))
NUM['C18'] = (E18, 144000)

# C19 中：電熱水壺 75%
P19, t19, eff = 2200, 2.5 * 60, 0.75
E19 = P19 * t19 * eff
Q.append(mc(2,
    r'一個 2.2 kW 的電熱水壺開動了 2.5 分鐘。電熱水壺供應的能量中，有 75% 成為壺內水的內能。水的內能增加了多少？',
    r'A 2.2 kW electric kettle is switched on for 2.5 minutes. 75% of the energy supplied by the kettle becomes internal energy of the water in it. By how much does the internal energy of the water increase?',
    kJ(E19) + ' kJ', [kJ(P19 * t19) + ' kJ', kJ(P19 * t19 * 0.25) + ' kJ', sf(P19 * 2.5 * 0.75 / 1000, 3) + ' kJ'],
    r'供應的能量 $E=Pt=2200\times150=%s$ J；水的內能增加 $=0.75\times%s=%s$ J $\approx%s$ kJ。@1：漏了 75%%；@2：用了散失的 25%%；@3：分鐘沒有轉換為秒。' % (g(P19 * t19), g(P19 * t19), g(E19), kJ(E19)),
    r'Energy supplied $E=Pt=2200\times150=%s$ J; increase in internal energy $=0.75\times%s=%s$ J $\approx%s$ kJ. @1: the 75%% is omitted; @2: the 25%% lost is used; @3: minutes not converted to seconds.' % (g(P19 * t19), g(P19 * t19), g(E19), kJ(E19))))
NUM['C19'] = (E19, 247500)

# C20 中：求功率
E20, t20 = 54e3, 1.5 * 60
P20 = E20 / t20
Q.append(mc(2,
    r'一個電熱器在 1.5 分鐘內供應了 54 kJ 能量。電熱器的功率是多少？',
    r'A heater supplies 54 kJ of energy in 1.5 minutes. What is the power of the heater?',
    g(P20) + ' W', [g(E20 / 1.5) + ' W', g(54 / 90) + ' W', g(54 * 90) + ' W'],
    r'$P=\dfrac{E}{t}=\dfrac{54\times10^{3}}{1.5\times60}=%s$ W。@1：分鐘沒有轉為秒；@2：kJ 沒有轉為 J；@3：把 $E$ 和 $t$ 相乘。' % g(P20),
    r'$P=\dfrac{E}{t}=\dfrac{54\times10^{3}}{1.5\times60}=%s$ W. @1: minutes not converted to seconds; @2: kJ not converted to J; @3: $E$ and $t$ multiplied.' % g(P20)))
NUM['C20'] = (P20, 600)

# C21 中：人體散失能量
P21 = 90
E21 = P21 * 3600
Q.append(mc(2,
    r'一名靜坐的學生以平均 90 W 的速率把能量散失到周圍。他在 1 小時內散失多少能量？',
    r'A student sitting still loses energy to the surroundings at an average rate of 90 W. How much energy does he lose in 1 hour?',
    kJ(E21) + ' kJ', [kJ(P21 * 60) + ' kJ', '90 J', sf(P21 / 60, 2) + ' J'],
    r'$E=Pt=90\times3600=%s$ J $=%s$ kJ。@1：把 1 小時當作 60 s；@2：以為 1 小時只散失 90 J；@3：把功率除以時間。' % (g(E21), kJ(E21)),
    r'$E=Pt=90\times3600=%s$ J $=%s$ kJ. @1: 1 hour taken as 60 s; @2: only 90 J assumed; @3: power divided by time.' % (g(E21), kJ(E21))))
NUM['C21'] = (E21, 324000)

# C22 中：哪些是「熱」（判斷）
Q.append(mcs(2,
    r'下列哪些例子中，能量是以「熱」的形式轉移到物體的？\\(1) 一名學生握住一塊暖石頭，手變暖。\\(2) 用鎚子不斷敲打一口鐵釘，鐵釘變熱。\\(3) 陽光照射一輛汽車，車身變熱。',
    r'In which of the following examples is energy transferred to an object as heat?\\(1) A student holds a warm stone and his hand becomes warm.\\(2) A nail becomes hot after being hit many times by a hammer.\\(3) A car body becomes hot under sunlight.',
    '13', ['1', '2', '123'],
    r'熱是因溫度差而轉移的能量。(1) 石頭比手熱，能量因溫度差而轉移到手；(3) 太陽溫度遠高於車身，能量以輻射方式因溫度差而轉移，也屬熱。(2) 鐵釘變熱是因為鎚子對它作功，不是因為溫度差。',
    r'Heat is energy transferred because of a temperature difference. (1) The stone is warmer than the hand, so energy flows to the hand; (3) the Sun is much hotter than the car, so energy is transferred (by radiation) because of a temperature difference — this is also heat. (2) The nail heats up because work is done on it by the hammer, not because of a temperature difference.'))

# C23 中：冰內的分子（判斷）
Q.append(mcs(2,
    r'一塊冰由 −5 °C 升溫至 0 °C（仍未熔化）。下列哪些敘述正確？\\(1) 在 −5 °C 時，冰內的水分子仍在振動。\\(2) 在 0 °C 時，冰沒有內能。\\(3) 冰升溫期間，水分子的平均動能增加。',
    r'A piece of ice warms from −5 °C to 0 °C (it has not melted). Which of the following statements are correct?\\(1) At −5 °C, the water molecules in the ice are still vibrating.\\(2) At 0 °C, the ice has no internal energy.\\(3) While the ice warms up, the average kinetic energy of the water molecules increases.',
    '13', ['1', '3', '123'],
    r'(1) 對：固體分子在固定位置附近不停振動。(2) 錯：0 °C 只是攝氏溫標的一點，冰的分子仍有動能和勢能，內能不是零。(3) 對：溫度上升，分子平均動能增加。',
    r'(1) Correct: molecules in a solid keep vibrating about fixed positions. (2) Wrong: 0 °C is just a point on the Celsius scale; the molecules still have KE and PE, so the internal energy is not zero. (3) Correct: temperature rises, so the average KE increases.'))

# C24 難：三個相同銅塊（判斷）
T24 = (80, 20, 20)
Tf24 = sum(T24) / 3
Q.append(mcs(3,
    r'三塊相同（同物料、同質量）的銅塊 X（%s °C）、Z（%s °C）和 Y（%s °C）緊貼排成一行放進一個隔熱盒內，Z 在 X 和 Y 之間。忽略盒吸收的能量。下列哪些敘述正確？\\(1) 最後三塊銅塊的溫度都是 %s °C。\\(2) X 失去的能量等於 Y 獲得的能量。\\(3) 三塊銅塊的內能總和保持不變。' % (g(T24[0]), g(T24[2]), g(T24[1]), g(Tf24)),
    r'Three identical copper blocks (same material and mass) X (%s °C), Z (%s °C) and Y (%s °C) are placed in a row in contact inside an insulated box, with Z between X and Y. Neglect the energy absorbed by the box. Which of the following statements are correct?\\(1) Finally all three blocks are at %s °C.\\(2) The energy lost by X equals the energy gained by Y.\\(3) The total internal energy of the three blocks remains constant.' % (g(T24[0]), g(T24[2]), g(T24[1]), g(Tf24)),
    '13', ['1', '12', '123'],
    r'(3) 對：盒隔熱，能量只在三塊銅塊之間轉移，總和不變。(1) 對：三塊銅塊相同，獲得或失去相同能量時溫度改變相同；X 失去的能量由 Y 和 Z 分享，最後溫度 $=\dfrac{%s+%s+%s}{3}=%s$ °C。(2) 錯：X 下降 %s °C，Y 和 Z 各上升 %s °C，X 失去的能量是 Y 獲得的兩倍（其餘由 Z 獲得）。' % (g(T24[0]), g(T24[1]), g(T24[2]), g(Tf24), g(T24[0] - Tf24), g(Tf24 - T24[1])),
    r'(3) Correct: the box is insulated, so energy is only exchanged among the blocks and the total is constant. (1) Correct: the blocks are identical, so equal energy gained or lost gives equal temperature change; the energy lost by X is shared by Y and Z, and the final temperature $=\dfrac{%s+%s+%s}{3}=%s$ °C. (2) Wrong: X falls by %s °C while Y and Z each rise by %s °C, so X loses twice the energy that Y gains (the rest goes to Z).' % (g(T24[0]), g(T24[1]), g(T24[2]), g(Tf24), g(T24[0] - Tf24), g(Tf24 - T24[1]))))
NUM['C24'] = (Tf24, 40)

# C25 中：由熱的方向推斷（判斷）
Q.append(mcs(2,
    r'物體 A 和物體 B 互相接觸時，淨能量由 A 轉移到 B。由此可以推斷下列哪些敘述必定正確？\\(1) A 的溫度比 B 的高。\\(2) A 的內能比 B 的多。\\(3) A 的分子平均動能比 B 的大。',
    r'When objects A and B are in contact, there is a net energy transfer from A to B. Which of the following statements can be deduced to be correct?\\(1) A is at a higher temperature than B.\\(2) A has more internal energy than B.\\(3) The average kinetic energy of the molecules of A is greater than that of B.',
    '13', ['1', '12', '123'],
    r'淨能量由高溫流向低溫，所以 A 的溫度較高，A 的分子平均動能較大，(1)、(3) 對。(2) 不能推斷：內能還取決於分子數目，B 可以是一個內能很多的大物體。',
    r'Net energy flows from higher to lower temperature, so A is hotter and its molecules have greater average KE: (1) and (3) are correct. (2) cannot be deduced: internal energy also depends on the number of molecules, and B could be a large object with a lot of internal energy.'))

# C26 難：求能量散失率
P26, t26, dU26 = 450, 120, 45e3
loss26 = (P26 * t26 - dU26) / t26
Q.append(mc(3,
    r'一個 450 W 的浸沒式電熱器在燒杯的水中開動了 2.0 分鐘，水的內能增加了 45 kJ。在這段時間內，能量散失到周圍的平均速率是多少？',
    r'A 450 W immersion heater is switched on in a beaker of water for 2.0 minutes. The internal energy of the water increases by 45 kJ. What is the average rate of energy loss to the surroundings during this time?',
    g(loss26) + ' W', [g(dU26 / t26) + ' W', g(P26 * t26 - dU26) + ' W', g((P26 * t26 - dU26) / 2) + ' W'],
    r'供應的能量 $=450\times120=%s$ J；散失 $=%s-45000=%s$ J；平均散失率 $=\dfrac{%s}{120}=%s$ W。@1：這是水吸收能量的速率；@2：這是散失的能量（J），不是速率；@3：散失的能量除以 2（分鐘），沒有轉為秒。' % (
        g(P26 * t26), g(P26 * t26), g(P26 * t26 - dU26), g(P26 * t26 - dU26), g(loss26)),
    r'Energy supplied $=450\times120=%s$ J; energy lost $=%s-45000=%s$ J; average rate of loss $=\dfrac{%s}{120}=%s$ W. @1: this is the rate at which the water gains energy; @2: this is the energy lost (J), not a rate; @3: energy lost divided by 2 (minutes) instead of seconds.' % (
        g(P26 * t26), g(P26 * t26), g(P26 * t26 - dU26), g(P26 * t26 - dU26), g(loss26))))
NUM['C26'] = (loss26, 75)

# C27 難：罐在冰箱內冷卻，內能改變
Q.append(mc(3,
    r'一個密封鋼罐內盛有 50 °C 的水，放進一個 5 °C 的冰箱內。下列哪一項最能描述罐內水的內能隨時間怎樣改變？',
    r'A sealed steel can containing water at 50 °C is put into a refrigerator at 5 °C. Which of the following best describes how the internal energy of the water changes with time?',
    ('起初減少得較快，然後減少得愈來愈慢，最後保持在一個不是零的數值', 'It decreases quickly at first, then more and more slowly, and finally stays at a non-zero value.'),
    [('以均勻的速率減少，直至變為零', 'It decreases at a uniform rate until it becomes zero.'),
     ('一直減少，直至與冰箱內空氣的內能相同', 'It keeps decreasing until it equals the internal energy of the air in the refrigerator.'),
     ('保持不變，因為罐是密封的', 'It stays constant because the can is sealed.')],
    r'溫度差愈大，能量轉移得愈快。水溫接近 5 °C 時溫度差變小，內能減少得愈來愈慢；達到 5 °C 後不再有淨能量轉移，內能保持不變，但分子仍有動能和勢能，內能不是零。@1：速率並不均勻，內能亦不會變為零；@2：停止條件是溫度相同而非內能相同；@3：密封只阻止物質進出，能量仍可經罐壁轉移。',
    r'The larger the temperature difference, the faster the energy transfer. As the water approaches 5 °C the difference shrinks, so the internal energy falls more and more slowly; at 5 °C there is no further net transfer and the internal energy stays constant, but the molecules still have KE and PE, so it is not zero. @1: the rate is not uniform and it never becomes zero; @2: it stops at equal temperature, not equal internal energy; @3: sealing only stops matter, energy still passes through the can wall.'))

# C28 難：咖啡倒入厚杯（判斷）
Q.append(mcs(3,
    r'把 80 °C 的咖啡倒進一隻 25 °C 的厚陶瓷杯內，杯放在 25 °C 的房間中。在最初的一分鐘內，下列哪些敘述正確？\\(1) 杯的溫度上升。\\(2) 咖啡溫度下降的度數必定等於杯溫度上升的度數。\\(3) 咖啡失去的能量多於杯獲得的能量。',
    r'Coffee at 80 °C is poured into a thick ceramic cup at 25 °C, in a room at 25 °C. During the first minute, which of the following statements are correct?\\(1) The temperature of the cup rises.\\(2) The fall in temperature of the coffee must equal the rise in temperature of the cup.\\(3) The energy lost by the coffee is greater than the energy gained by the cup.',
    '13', ['1', '12', '123'],
    r'(1) 對：咖啡較熱，能量轉移到杯。(3) 對：咖啡同時把能量散失到空氣，所以失去的能量多於杯所得。(2) 錯：溫度改變的度數取決於物體的質量和物料；能量轉移相等不代表溫度改變相等。',
    r'(1) Correct: the coffee is hotter, so energy flows into the cup. (3) Correct: the coffee also loses energy to the air, so it loses more than the cup gains. (2) Wrong: the temperature change depends on the mass and material of each object; equal energy transfer does not mean equal temperature change.'))

# C29 中：百分比散失
P29, t29, dU29 = 1200, 300, 288e3
pct29 = (P29 * t29 - dU29) / (P29 * t29) * 100
Q.append(mc(2,
    r'一個 1.2 kW 的電熱器開動 5.0 分鐘，令一鍋水的內能增加了 288 kJ。電熱器供應的能量中，有多少百分比散失到周圍？',
    r'A 1.2 kW heater is switched on for 5.0 minutes and the internal energy of a pot of water increases by 288 kJ. What percentage of the energy supplied by the heater is lost to the surroundings?',
    g(pct29) + '%', [g(100 - pct29) + '%', g((P29 * t29 - dU29) / dU29 * 100) + '%', sf((P29 * 5 - 288) / (P29 * 5) * 100, 3) + '%'],
    r'供應 $=1200\times300=%s$ J $=%s$ kJ；散失 $=%s-288=%s$ kJ；百分比 $=\dfrac{%s}{%s}\times100\%%=%s\%%$。@1：這是成為水內能的百分比；@2：散失的能量除以 288 kJ（應除以供應的能量）；@3：時間沒有轉為秒。' % (
        g(P29 * t29), kJ(P29 * t29), kJ(P29 * t29), kJ(P29 * t29 - dU29), kJ(P29 * t29 - dU29), kJ(P29 * t29), g(pct29)),
    r'Supplied $=1200\times300=%s$ J $=%s$ kJ; lost $=%s-288=%s$ kJ; percentage $=\dfrac{%s}{%s}\times100\%%=%s\%%$. @1: this is the percentage that becomes internal energy of the water; @2: energy lost divided by 288 kJ instead of the energy supplied; @3: time not converted to seconds.' % (
        g(P29 * t29), kJ(P29 * t29), kJ(P29 * t29), kJ(P29 * t29 - dU29), kJ(P29 * t29 - dU29), kJ(P29 * t29), g(pct29))))
NUM['C29'] = (pct29, 20)

# C30 難：0 °C 冰水中的電熱器
P30, t30 = 100, 120
E30 = P30 * t30
Q.append(mc(3,
    r'一個 100 W 的浸沒式電熱器放在隔熱杯內的冰水混合物中，開動 2.0 分鐘。在這段時間內，部分冰熔化，但溫度一直保持 0 °C。假設沒有能量散失，冰水混合物的內能增加了多少？',
    r'A 100 W immersion heater is placed in an ice-water mixture in an insulated cup and switched on for 2.0 minutes. Some ice melts, but the temperature stays at 0 °C throughout. Assuming no energy loss, by how much does the internal energy of the ice-water mixture increase?',
    kJ(E30) + ' kJ', ['0 J', g(P30 * 2) + ' J', sf(E30 / 1e6, 3) + ' J'],
    r'電熱器供應 $E=Pt=100\times120=%s$ J $=%s$ kJ，沒有散失，全部成為冰水混合物的內能（主要增加分子的勢能，令冰熔化）。@1：誤以為溫度不變內能便不變；@2：分鐘沒有轉為秒；@3：單位換算錯誤。' % (g(E30), kJ(E30)),
    r'The heater supplies $E=Pt=100\times120=%s$ J $=%s$ kJ; with no loss it all becomes internal energy of the mixture (mainly increasing the PE of molecules as the ice melts). @1: wrongly assumes constant temperature means constant internal energy; @2: minutes not converted to seconds; @3: unit conversion error.' % (g(E30), kJ(E30))))
NUM['C30'] = (E30, 12000)

# C31 難：內能多但吸熱
Q.append(mc(3,
    r'物體 P 的內能比物體 Q 的多。把 P 和 Q 互相接觸時，淨能量由 Q 轉移到 P。下列哪一項必定正確？',
    r'Object P has more internal energy than object Q. When P and Q are put in contact, there is a net energy transfer from Q to P. Which of the following must be correct?',
    ('Q 的溫度比 P 的高', 'Q is at a higher temperature than P.'),
    [('P 的溫度比 Q 的高', 'P is at a higher temperature than Q.'),
     ('P 的質量必定比 Q 的大', 'P must have a greater mass than Q.'),
     ('Q 所含的熱比 P 的多', 'Q contains more heat than P.')],
    r'淨能量由高溫物體轉移到低溫物體，所以 Q 的溫度較高。@1：與能量轉移方向矛盾；@2：P 內能較多可以是因為質量較大，也可以是物料不同，不能斷定；@3：物體不「含有」熱。',
    r'Net energy flows from the hotter object to the colder one, so Q is hotter. @1: contradicts the direction of transfer; @2: P may have more internal energy because of a larger mass or a different material, so this cannot be concluded; @3: objects do not "contain" heat.'))

# C32 難：湯冷卻至室溫後（判斷）
Q.append(mcs(3,
    r'一碗 90 °C 的湯放在 25 °C 的房間內，一段長時間後湯的溫度降至 25 °C，並保持不變。下列哪些敘述正確？\\(1) 湯的溫度到達 25 °C 後，湯與空氣之間再沒有任何能量交換。\\(2) 湯的溫度到達 25 °C 後，湯的內能保持不變。\\(3) 冷卻期間，湯溫度下降的速率愈來愈慢。',
    r'A bowl of soup at 90 °C is left in a room at 25 °C. After a long time, its temperature falls to 25 °C and then stays constant. Which of the following statements are correct?\\(1) After the soup reaches 25 °C, there is no energy exchange at all between the soup and the air.\\(2) After the soup reaches 25 °C, its internal energy stays constant.\\(3) During cooling, the soup cools more and more slowly.',
    '23', ['2', '3', '123'],
    r'(1) 錯：熱平衡時湯與空氣仍互相交換能量，只是兩個方向的速率相等，沒有「淨」能量轉移。(2) 對：沒有淨能量轉移，溫度不變，內能不變（忽略蒸發）。(3) 對：溫度差愈來愈小，能量散失得愈來愈慢。',
    r'(1) Wrong: at thermal equilibrium energy is still exchanged, but equally in both directions, so there is no net transfer. (2) Correct: no net transfer, constant temperature, constant internal energy (ignoring evaporation). (3) Correct: the temperature difference keeps shrinking, so energy is lost more and more slowly.'))

# C33 中：兩段功率
E33 = 2000 * 180 + 500 * 360
Q.append(mc(2,
    r'一個電暖爐先以 2.0 kW 開動 3.0 分鐘，再轉以 0.50 kW 開動 6.0 分鐘。電暖爐在這 9.0 分鐘內共供應多少能量？',
    r'A heater first runs at 2.0 kW for 3.0 minutes and then at 0.50 kW for 6.0 minutes. How much energy does it supply in total during these 9.0 minutes?',
    kJ(E33) + ' kJ', [kJ((2000 + 500) / 2 * 540) + ' kJ', kJ(2500 * 540) + ' kJ', g(2 * 3 + 0.5 * 6) + ' kJ'],
    r'$E=2000\times180+500\times360=%s+%s=%s$ J $=%s$ kJ。@1：用了兩個功率的平均值乘以總時間；@2：把兩個功率相加再乘以總時間；@3：用 kW 乘分鐘，沒有轉為秒。' % (g(2000 * 180), g(500 * 360), g(E33), kJ(E33)),
    r'$E=2000\times180+500\times360=%s+%s=%s$ J $=%s$ kJ. @1: the average of the two powers multiplied by the total time; @2: the two powers added and multiplied by the total time; @3: kW multiplied by minutes without converting to seconds.' % (g(2000 * 180), g(500 * 360), g(E33), kJ(E33))))
NUM['C33'] = (E33, 540000)

# ---------- SQ（20）：易 6、中 10、難 4 ----------
# CSQ1 易：一碗熱湯
Q.append(sq(1,
    r'一碗 85 °C 的湯放在 23 °C 的房間內的桌上，如下圖所示。',
    r'A bowl of soup at 85 °C is placed on a table in a room at 23 °C, as shown.',
    [P(1, 1, r'寫出湯與周圍空氣之間淨能量轉移的方向。', r'State the direction of the net energy transfer between the soup and the surrounding air.',
       r'由湯轉移到周圍空氣。', r'From the soup to the surrounding air.', '1A'),
     P(1, 1, r'淨能量轉移在甚麼時候停止？', r'When does the net energy transfer stop?',
       r'當湯的溫度降至與室溫相同（23 °C）時。', r'When the temperature of the soup has fallen to room temperature (23 °C).', '1A'),
     P(2, 2, r'以分子的角度描述湯在冷卻期間的改變。', r'Describe, in terms of molecules, the change in the soup as it cools.',
       r'湯內分子的平均動能減少（1）；所以湯的溫度下降，內能亦減少（1）。',
       r'The average kinetic energy of the molecules in the soup decreases (1); so the temperature and the internal energy of the soup decrease (1).', '1+1')],
    fig_zh=PIC + r'\draw[line width=0.8pt,fill=gray!15] (0,1.2) arc[start angle=180,end angle=360,radius=1.3] -- cycle; \draw[line width=0.8pt] (0.9,-0.1) -- (1.7,-0.1);'
           + thermometer(1.6, 0.3, 2.4, 0.8) + r'\node[right] at (2.7,0.9) {湯 85 °C}; \draw[line width=0.8pt] (-0.6,-0.12) -- (3.2,-0.12);' + END,
    fig_en=PIC + r'\draw[line width=0.8pt,fill=gray!15] (0,1.2) arc[start angle=180,end angle=360,radius=1.3] -- cycle; \draw[line width=0.8pt] (0.9,-0.1) -- (1.7,-0.1);'
           + thermometer(1.6, 0.3, 2.4, 0.8) + r'\node[right] at (2.7,0.9) {soup 85 °C}; \draw[line width=0.8pt] (-0.6,-0.12) -- (3.2,-0.12);' + END))

# CSQ2 易：定義及改正句子
Q.append(sq(1,
    r'回答下列有關熱、溫度和內能的問題。',
    r'Answer the following questions about heat, temperature and internal energy.',
    [P(2, 2, r'物體的內能是甚麼？', r'What is the internal energy of an object?',
       r'物體內所有分子的動能（1）與勢能的總和（1）。', r'The sum of the kinetic energy (1) and potential energy (1) of all the molecules in the object.', '1+1'),
     P(1, 1, r'物體的溫度與其分子的哪一個量有關？', r'The temperature of an object is related to which quantity of its molecules?',
       r'分子（無規運動）的平均動能。', r'The average kinetic energy of the (random motion of the) molecules.', '1A'),
     P(2, 2, r'一名學生說：「這壺沸水含有很多熱。」指出這句話的錯誤，並改正它。', r'A student says, "This kettle of boiling water contains a lot of heat." Point out the mistake in this statement and correct it.',
       r'熱是因溫度差而轉移的能量，物體不會「含有」熱（1）。應說：「這壺沸水有很多內能。」（1）',
       r'Heat is energy transferred due to a temperature difference; an object does not "contain" heat (1). It should be: "This kettle of boiling water has a lot of internal energy." (1)', '1+1')]))

# CSQ3 易：大小銅塊
Q.append(sq(1,
    r'一塊 2.0 kg 的大銅塊和一塊 0.10 kg 的小銅塊從同一個焗爐中取出，溫度都是 60 °C。',
    r'A large copper block of mass 2.0 kg and a small copper block of mass 0.10 kg are taken out of the same oven. Both are at 60 °C.',
    [P(1, 1, r'比較兩塊銅塊內分子的平均動能。', r'Compare the average kinetic energy of the molecules in the two blocks.',
       r'相同（因為溫度相同）。', r'The same (since they are at the same temperature).', '1A'),
     P(2, 2, r'哪一塊銅塊的內能較多？解釋你的答案。', r'Which block has more internal energy? Explain your answer.',
       r'大銅塊（1）。兩者溫度相同、物料相同，但大銅塊的分子數目多得多，所有分子的能量總和較大（1）。',
       r'The large block (1). Same temperature and material, but the large block has many more molecules, so the total energy of all its molecules is greater (1).', '1+1'),
     P(2, 2, r'把兩塊銅塊互相緊貼，兩者之間會否有淨能量轉移？解釋你的答案。', r'If the two blocks are put in contact, will there be any net energy transfer between them? Explain your answer.',
       r'不會（1）。兩者溫度相同，沒有溫度差（已達熱平衡）（1）。',
       r'No (1). They are at the same temperature, so there is no temperature difference (thermal equilibrium) (1).', '1+1')],
    **figs(lambda L: PIC + r'\draw[line width=0.8pt,fill=gray!40] (0,0) rectangle (2.4,1.6); \draw[line width=0.8pt,fill=gray!40] (4.0,0) rectangle (4.6,0.6);'
           + r'\node[below,align=center] at (1.2,-0.05) {%s\\2.0 kg, 60 °C}; \node[below,align=center] at (4.3,-0.05) {%s\\0.10 kg, 60 °C};' % (W[L]['block_big'], W[L]['block_small']) + END)))

# CSQ4 易：電熱器加熱水
P_4, t_4 = 500, 240
Q.append(sq(1,
    r'一名學生用一個 500 W 的浸沒式電熱器加熱隔熱燒杯內的水，如下圖所示。電熱器開動了 4.0 分鐘。',
    r'A student uses a 500 W immersion heater to heat some water in an insulated beaker, as shown. The heater is switched on for 4.0 minutes.',
    [P(2, 2, r'計算電熱器供應的能量。', r'Calculate the energy supplied by the heater.',
       r'$E=Pt=500\times(4.0\times60)$（1M）$=%s$ J（1A）' % g(P_4 * t_4), r'$E=Pt=500\times(4.0\times60)$ (1M) $=%s$ J (1A)' % g(P_4 * t_4), '1M+1A'),
     P(1, 1, r'假設沒有能量散失，水的內能增加了多少？', r'Assuming no energy loss, by how much does the internal energy of the water increase?',
       r'%s J（%s kJ）' % (g(P_4 * t_4), kJ(P_4 * t_4)), r'%s J (%s kJ)' % (g(P_4 * t_4), kJ(P_4 * t_4)), '1A'),
     P(1, 1, r'實際上水的內能增加得較少。提出一個原因。', r'In practice the internal energy of the water increases by less than this. Suggest one reason.',
       r'部分能量散失到周圍空氣／被燒杯和溫度計吸收。（任何一項）', r'Some energy is lost to the surrounding air / absorbed by the beaker and the thermometer. (any one)', '1A')],
    **figs(fig_heater)))
NUM['CSQ4'] = (P_4 * t_4, 120000)

# CSQ5 易：亮着的燈泡
Q.append(sq(1,
    r'一盞亮着的燈泡的鎢絲溫度約為 2500 °C，房間內空氣的溫度為 25 °C。鎢絲的質量只有約 0.02 g。',
    r'The filament of a lit light bulb is at about 2500 °C. The air in the room is at 25 °C. The mass of the filament is only about 0.02 g.',
    [P(1, 1, r'比較鎢絲粒子與房間空氣分子的平均動能。', r'Compare the average kinetic energy of the filament particles with that of the air molecules in the room.',
       r'鎢絲粒子的平均動能較大。', r'The filament particles have a greater average kinetic energy.', '1A'),
     P(2, 2, r'一名學生說：「鎢絲的溫度比空氣高得多，所以鎢絲的內能一定比房間內空氣的多。」你是否同意？解釋你的答案。', r'A student says, "The filament is much hotter than the air, so the filament must have more internal energy than the air in the room." Do you agree? Explain your answer.',
       r'不同意（1）。內能是所有分子能量的總和，鎢絲質量極小，粒子數目很少；房間內空氣的分子數目多得多，內能可以比鎢絲大得多（1）。',
       r'Disagree (1). Internal energy is the total energy of all the molecules; the filament has a tiny mass and few particles, while the room air has far more molecules, so its internal energy can be much greater (1).', '1+1'),
     P(1, 1, r'燈泡關掉後，描述鎢絲與周圍之間的能量轉移。', r'After the bulb is switched off, describe the energy transfer between the filament and its surroundings.',
       r'淨能量由鎢絲轉移到周圍，直至鎢絲溫度與周圍相同。', r'Net energy is transferred from the filament to the surroundings until the filament is at the same temperature as the surroundings.', '1A')],
    **figs(lambda L: PIC + bulb(0, 0, 1.8, rays=True) + r'\draw[gray] (0,0.08) -- (1.6,0.9) node[right,black] {%s 2500 °C};' % W[L]['fil'] + END)))

# CSQ6 易：熱茶冷卻數據表
tt6 = [0, 2, 4, 6, 8, 10, 12]
th6 = [25 + 55 * math.exp(-0.18 * t) for t in tt6]
row6 = [g(round(x)) for x in th6]
Q.append(sq(1,
    r'一杯熱茶放在房間內的桌上冷卻。下表記錄了茶的溫度 $\theta$ 隨時間 $t$ 的變化。房間的溫度為 25 °C。',
    r'A cup of hot tea is left to cool on a table in a room. The table records the temperature $\theta$ of the tea at different times $t$. The room temperature is 25 °C.',
    [P(1, 1, r'在哪兩分鐘內茶的溫度下降得最快？', r'During which two-minute interval does the temperature of the tea fall fastest?',
       r'$t=0$ 至 2 分鐘。', r'From $t=0$ to 2 min.', '1A'),
     P(1, 1, r'描述茶冷卻的速率怎樣隨時間改變，並說明原因。', r'Describe how the rate of cooling of the tea changes with time, and give the reason.',
       r'冷卻得愈來愈慢，因為茶與房間的溫度差愈來愈小。（兩項皆答對才得分）', r'It cools more and more slowly because the temperature difference between the tea and the room becomes smaller. (both needed)', '1A'),
     P(1, 1, r'在這 12 分鐘內，茶的內能怎樣改變？', r'How does the internal energy of the tea change during these 12 minutes?',
       r'減少。', r'It decreases.', '1A'),
     P(1, 1, r'很長時間後，茶的溫度會是多少？', r'What will the temperature of the tea be after a very long time?',
       r'25 °C（室溫）。', r'25 °C (room temperature).', '1A')],
    fig_zh=table([('$t$ / min', [g(x) for x in tt6]), (r'$\theta$ / °C', row6)], hw=1.6, cw=1.0),
    fig_en=table([('$t$ / min', [g(x) for x in tt6]), (r'$\theta$ / °C', row6)], hw=1.6, cw=1.0)))

# CSQ7 中：兩塊鋁塊的溫度–時間線圖
Q.append(sq(2,
    r'一塊 90 °C 的小鋁塊 X 和一塊 20 °C 的大鋁塊 Y 緊貼放進一個隔熱盒內。下圖顯示兩者的溫度 $\theta$ 隨時間 $t$ 的變化。最初 Y 的內能比 X 的多。',
    r'A small aluminium block X at 90 °C and a large aluminium block Y at 20 °C are put in contact in an insulated box. The graph shows how their temperatures $\theta$ change with time $t$. Initially Y has more internal energy than X.',
    [P(1, 1, r'圖中哪一條線（P 或 Q）代表 X？', r'Which curve (P or Q) in the graph represents X?',
       r'P', r'P', '1A'),
     P(2, 2, r'雖然 Y 的內能較多，能量卻由 X 轉移到 Y。解釋原因。', r'Although Y has more internal energy, energy is transferred from X to Y. Explain why.',
       r'淨能量轉移的方向由溫度決定（1）；X 的溫度比 Y 的高，所以能量由 X 流向 Y（1）。',
       r'The direction of net energy transfer depends on temperature (1); X is at a higher temperature than Y, so energy flows from X to Y (1).', '1+1'),
     P(1, 1, r'由圖讀出兩塊鋁塊最後的溫度。', r'Read from the graph the final temperature of the two blocks.',
       r'約 32 °C', r'about 32 °C', '1A'),
     P(1, 1, r'在整個過程中，X 和 Y 的內能總和怎樣改變？', r'How does the total internal energy of X and Y change during the whole process?',
       r'不變（盒隔熱，能量只在 X、Y 之間轉移）。', r'It is unchanged (the box is insulated; energy is only transferred between X and Y).', '1A')],
    fig=graph(10, 2, 100, 20, r'$t$ / min', r'$\theta$ / °C',
              [(expc(90, 32, 0.6, 10), 'thick'), (expc(20, 32, 0.6, 10), 'thick')],
              u=1.0, labels=[(0.5, 82, 'P', 'right'), (2.5, 27, 'Q', 'below')])))

# CSQ8 中：電熱水壺散失
P_8, t_8, dU_8 = 1500, 180, 230e3
E_8 = P_8 * t_8
Q.append(sq(2,
    r'一個 1.5 kW 的電熱水壺把一壺水加熱 3.0 分鐘，水的內能增加了 230 kJ。',
    r'A 1.5 kW electric kettle heats a kettle of water for 3.0 minutes. The internal energy of the water increases by 230 kJ.',
    [P(2, 2, r'計算電熱水壺在這段時間內供應的能量。', r'Calculate the energy supplied by the kettle during this time.',
       r'$E=Pt=1500\times180$（1M）$=%s$ J $=%s$ kJ（1A）' % (g(E_8), kJ(E_8)), r'$E=Pt=1500\times180$ (1M) $=%s$ J $=%s$ kJ (1A)' % (g(E_8), kJ(E_8)), '1M+1A'),
     P(1, 1, r'有多少能量沒有成為水的內能？', r'How much energy does not become internal energy of the water?',
       r'$%s-230=%s$ kJ' % (kJ(E_8), g((E_8 - dU_8) / 1000)), r'$%s-230=%s$ kJ' % (kJ(E_8), g((E_8 - dU_8) / 1000)), '1A'),
     P(2, 2, r'供應的能量中有多少百分比成為水的內能？', r'What percentage of the energy supplied becomes internal energy of the water?',
       r'$\dfrac{230}{%s}\times100\%%$（1M）$=%s\%%$（1A）' % (kJ(E_8), sf(dU_8 / E_8 * 100, 3)), r'$\dfrac{230}{%s}\times100\%%$ (1M) $=%s\%%$ (1A)' % (kJ(E_8), sf(dU_8 / E_8 * 100, 3)), '1M+1A')]))
NUM['CSQ8'] = (dU_8 / E_8 * 100, 85.185)

# CSQ9 中：兩個電熱水壺
P9x, t9x, P9y = 1800, 240, 2400
E9 = P9x * t9x
t9y = E9 / P9y
Q.append(sq(2,
    r'下表列出兩個電熱水壺 X 和 Y 的功率。用 X 把一壺水煮沸需時 4.0 分鐘。假設兩個水壺供應的能量全部成為水的內能。',
    r'The table shows the power of two electric kettles X and Y. Kettle X takes 4.0 minutes to bring a kettle of water to the boil. Assume all the energy supplied by each kettle becomes internal energy of the water.',
    [P(2, 2, r'計算 X 在 4.0 分鐘內供應的能量。', r'Calculate the energy supplied by X in 4.0 minutes.',
       r'$E=1800\times240$（1M）$=%s$ J（1A）' % g(E9), r'$E=1800\times240$ (1M) $=%s$ J (1A)' % g(E9), '1M+1A'),
     P(2, 2, r'若用 Y 把同一壺水（相同初溫）煮沸，需時多少分鐘？', r'How many minutes would Y take to bring the same kettle of water (same initial temperature) to the boil?',
       r'$t=\dfrac{%s}{2400}$（1M）$=%s$ s $=%s$ min（1A）' % (g(E9), g(t9y), sf(t9y / 60, 2)), r'$t=\dfrac{%s}{2400}$ (1M) $=%s$ s $=%s$ min (1A)' % (g(E9), g(t9y), sf(t9y / 60, 2)), '1M+1A')],
    fig_zh=table([('電熱水壺', ['X', 'Y']), ('功率', ['1.8 kW', '2.4 kW'])], hw=2.0, cw=1.6),
    fig_en=table([('kettle', ['X', 'Y']), ('power', ['1.8 kW', '2.4 kW'])], hw=2.0, cw=1.6)))
NUM['CSQ9'] = (t9y, 180)

# CSQ10 中：鑽孔
Q.append(sq(2,
    r'一名技工用電鑽在一塊鋼板上鑽孔。鑽了一會兒，鑽頭變得很熱。',
    r'A technician drills a hole in a steel plate with an electric drill. After drilling for a while, the drill bit becomes very hot.',
    [P(2, 2, r'鑽頭的內能增加了。這是否因為能量以熱的形式轉移到鑽頭？解釋你的答案。', r'The internal energy of the drill bit has increased. Is this because energy is transferred to the drill bit as heat? Explain your answer.',
       r'不是（1）。鑽頭與鋼板之間的摩擦對鑽頭作功，令其內能增加；最初並沒有溫度較高的物體把能量傳給它（1）。',
       r'No (1). Work is done on the drill bit by friction with the steel plate, increasing its internal energy; initially there is no hotter object transferring energy to it (1).', '1+1'),
     P(1, 1, r'停止鑽孔後，鑽頭在空氣中慢慢冷卻。這時能量是否以熱的形式轉移？', r'After drilling stops, the drill bit cools slowly in air. Is energy now transferred as heat?',
       r'是，因為鑽頭與空氣之間有溫度差。', r'Yes, because there is a temperature difference between the drill bit and the air.', '1A'),
     P(2, 2, r'以分子的角度描述鑽頭冷卻時的改變。', r'Describe, in terms of molecules, the change in the drill bit as it cools.',
       r'鑽頭粒子（在固定位置附近）振動的平均動能減少（1），所以溫度下降，內能減少（1）。',
       r'The average kinetic energy of the vibrating particles (about fixed positions) decreases (1), so the temperature falls and the internal energy decreases (1).', '1+1')]))

# CSQ11 中：溫度計讀數線圖
Q.append(sq(2,
    r'一名學生把一支 20 °C 的溫度計放入一小杯 50 °C 的熱水中，並每隔一段時間記錄讀數。下圖顯示溫度計讀數 $\theta$ 隨時間 $t$ 的變化。',
    r'A student puts a thermometer at 20 °C into a small cup of hot water at 50 °C and takes readings at intervals. The graph shows how the thermometer reading $\theta$ changes with time $t$.',
    [P(1, 1, r'為何讀數最初會上升？', r'Why does the reading rise at first?',
       r'熱水溫度較高，能量由熱水轉移到溫度計。', r'The hot water is hotter, so energy is transferred from the water to the thermometer.', '1A'),
     P(1, 1, r'為何讀數最後保持不變？', r'Why does the reading finally stay constant?',
       r'溫度計與水已達熱平衡（溫度相同），不再有淨能量轉移。', r'The thermometer and the water have reached thermal equilibrium (same temperature); there is no more net energy transfer.', '1A'),
     P(2, 2, r'最後讀數比 50 °C 略低。解釋原因。', r'The final reading is slightly lower than 50 °C. Explain why.',
       r'溫度計從水吸收了能量（1）；水量少，失去能量後水溫明顯下降（亦有能量散失到空氣），所以最後的共同溫度低於 50 °C（1）。',
       r'The thermometer absorbs energy from the water (1); with only a small amount of water, the water temperature drops noticeably (energy is also lost to the air), so the final common temperature is below 50 °C (1).', '1+1')],
    fig=graph(60, 10, 50, 10, r'$t$ / s', r'$\theta$ / °C', [(expc(20, 47, 0.09, 60), 'thick')], u=0.8)))

# CSQ12 中：分子排列圖
Q.append(sq(2,
    r'下圖顯示同一塊固體在兩個不同溫度時分子的排列和振動情況，箭咀的長度表示分子振動的幅度。',
    r'The figure shows the arrangement and vibration of the molecules of the same solid at two different temperatures. The length of each arrow shows how far the molecule vibrates.',
    [P(1, 1, r'固體在 X 和 Y 哪一種情況時溫度較高？', r'Is the solid at a higher temperature in situation X or Y?',
       r'Y', r'Y', '1A'),
     P(2, 2, r'固體的內能包括哪兩種能量？', r'What two forms of energy make up the internal energy of the solid?',
       r'分子的動能（1）；分子之間的勢能（1）。', r'Kinetic energy of the molecules (1); potential energy between the molecules (1).', '1+1'),
     P(1, 1, r'固體在熔點熔化時溫度不變。熔化期間，這兩種能量中哪一種增加？', r'The solid melts at its melting point with no change in temperature. During melting, which of these two forms of energy increases?',
       r'勢能。', r'Potential energy.', '1A')],
    **figs(fig_lattice)))

# CSQ13 中：人體能量平衡
Pg13, Pl13, t13 = 100, 130, 600
dE13 = (Pg13 - Pl13) * t13
Q.append(sq(2,
    r'一名行山人士在寒冷的山頂休息。他的身體以 100 W 的速率產生能量，但以 130 W 的速率把能量散失到周圍。',
    r'A hiker rests on a cold mountain top. His body produces energy at a rate of 100 W but loses energy to the surroundings at a rate of 130 W.',
    [P(2, 2, r'計算在 10 分鐘內他身體內能的淨改變。', r'Calculate the net change in the internal energy of his body in 10 minutes.',
       r'$(100-130)\times600$（1M）$=%s$ J，即減少 %s kJ（1A）' % (g(dE13).replace('-', '−'), kJ(-dE13)), r'$(100-130)\times600$ (1M) $=%s$ J, i.e. a decrease of %s kJ (1A)' % (g(dE13).replace('-', '−'), kJ(-dE13)), '1M+1A'),
     P(1, 1, r'若情況持續，他的體溫會怎樣改變？', r'If this continues, how will his body temperature change?',
       r'下降。', r'It will fall.', '1A'),
     P(1, 1, r'他穿上一件厚外套。說明這對他身體散失能量的速率有甚麼影響。', r'He puts on a thick jacket. State the effect on the rate at which his body loses energy.',
       r'散失能量的速率減少。', r'The rate of energy loss decreases.', '1A')]))
NUM['CSQ13'] = (dE13, -18000)

# CSQ14 中：評論三句
Q.append(sq(2,
    r'三名學生對熱、溫度和內能作出以下評論。判斷每句是否正確，並解釋。',
    r'Three students make the following comments about heat, temperature and internal energy. State whether each is correct and explain.',
    [P(2, 2, r'學生甲：「0 °C 的冰沒有內能。」', r'Student A: "Ice at 0 °C has no internal energy."',
       r'不正確（1）。冰的分子仍在振動，有動能，分子之間亦有勢能，所以有內能（1）。',
       r'Incorrect (1). The molecules in ice still vibrate (have KE) and have PE between them, so the ice has internal energy (1).', '1+1'),
     P(2, 2, r'學生乙：「兩杯溫度相同的水互相接觸時，不會有淨能量轉移，即使兩杯水的份量不同。」', r'Student B: "When two cups of water at the same temperature are in contact, there is no net energy transfer, even if the amounts of water are different."',
       r'正確（1）。熱只會因溫度差而轉移；兩者溫度相同，不會有淨能量轉移（1）。',
       r'Correct (1). Heat is transferred only because of a temperature difference; they are at the same temperature, so there is no net transfer (1).', '1+1'),
     P(2, 2, r'學生丙：「一杯水的溫度愈高，水分子的總動能就愈大，所以溫度就是分子的總動能。」', r'Student C: "The higher the temperature of a cup of water, the greater the total kinetic energy of the water molecules, so temperature is the total kinetic energy of the molecules."',
       r'不正確（1）。溫度與分子的平均動能有關，而非總動能；總動能還取決於分子數目（1）。',
       r'Incorrect (1). Temperature is related to the average KE of the molecules, not the total KE; the total KE also depends on the number of molecules (1).', '1+1')]))

# CSQ15 中：焦耳計讀數表
tt15 = [0, 60, 120, 180, 240]
P15 = 35
ee15 = [P15 * t / 1000 for t in tt15]
Q.append(sq(2,
    r'一名學生用一個電熱器加熱一塊金屬塊，並以焦耳計量度電熱器供應的能量。下表記錄了焦耳計讀數 $E$ 隨時間 $t$ 的變化。',
    r'A student heats a metal block with a heater and measures the energy supplied by the heater with a joulemeter. The table shows the joulemeter reading $E$ at different times $t$.',
    [P(2, 2, r'計算電熱器的功率。', r'Calculate the power of the heater.',
       r'$P=\dfrac{E}{t}=\dfrac{%s\times10^{3}}{240}$（1M）$=%s$ W（1A）' % (sf(ee15[-1], 3), g(P15)), r'$P=\dfrac{E}{t}=\dfrac{%s\times10^{3}}{240}$ (1M) $=%s$ W (1A)' % (sf(ee15[-1], 3), g(P15)), '1M+1A'),
     P(1, 1, r'估計 $t=10$ 分鐘時焦耳計的讀數。', r'Estimate the joulemeter reading at $t=10$ minutes.',
       r'$35\times600=%s$ J $=%s$ kJ' % (g(P15 * 600), sf(P15 * 0.6, 3)), r'$35\times600=%s$ J $=%s$ kJ' % (g(P15 * 600), sf(P15 * 0.6, 3)), '1A'),
     P(1, 1, r'金屬塊內能的增加比焦耳計的讀數少。提出一個原因。', r'The increase in internal energy of the block is less than the joulemeter reading. Suggest one reason.',
       r'部分能量散失到周圍空氣（或被電熱器本身吸收）。', r'Some energy is lost to the surrounding air (or absorbed by the heater itself).', '1A')],
    fig=table([('$t$ / s', [g(x) for x in tt15]), ('$E$ / kJ', [sf(x, 2) if x else '0' for x in ee15])], hw=1.6, cw=1.2)))
NUM['CSQ15'] = (ee15[-1] * 1000 / 240, 35)

# CSQ16 中：熱水袋
Q.append(sq(2,
    r'冬天晚上，一名學生把一個盛有 70 °C 熱水的橡膠熱水袋放進被窩內暖腳，被窩起初的溫度為 18 °C。',
    r'On a winter night, a student puts a rubber hot-water bottle containing water at 70 °C under the quilt to warm his feet. The space under the quilt is initially at 18 °C.',
    [P(1, 1, r'寫出最初淨能量轉移的方向。', r'State the direction of the initial net energy transfer.',
       r'由熱水袋轉移到被窩內的空氣、被和腳。', r'From the hot-water bottle to the air, quilt and feet under the quilt.', '1A'),
     P(2, 2, r'第二天早上，熱水袋變冷。他說：「熱水袋的熱用完了。」以「內能」改寫這句話，並說明熱水袋為何不再暖。', r'The next morning the bottle has become cold. He says, "The heat in the bottle has run out." Rewrite this using "internal energy", and state why the bottle is no longer warm.',
       r'熱水的內能減少了（因能量轉移到周圍）（1）；熱水袋的溫度降至與周圍相同，不再有淨能量轉移（1）。',
       r'The internal energy of the water has decreased (energy transferred to the surroundings) (1); the bottle has cooled to the same temperature as its surroundings, so there is no more net energy transfer (1).', '1+1'),
     P(1, 1, r'第二天早上，熱水袋內的水是否仍有內能？', r'Does the water in the bottle still have internal energy the next morning?',
       r'有（分子仍有動能和勢能）。', r'Yes (its molecules still have KE and PE).', '1A')]))

# CSQ17 難：電熱器加熱至穩定溫度
P17 = 200
E17 = P17 * 600
Q.append(sq(3,
    r'一個 200 W 的電熱器嵌在一塊沒有隔熱的金屬塊內。開動電熱器後，金屬塊的溫度 $\theta$ 隨時間 $t$ 的變化如下圖所示。約 20 分鐘後，金屬塊的溫度保持在 70 °C。',
    r'A 200 W heater is fitted inside an uninsulated metal block. After the heater is switched on, the temperature $\theta$ of the block changes with time $t$ as shown. After about 20 minutes, the temperature of the block stays at 70 °C.',
    [P(2, 2, r'計算電熱器在首 10 分鐘內供應的能量。', r'Calculate the energy supplied by the heater in the first 10 minutes.',
       r'$E=200\times600$（1M）$=%s$ J（1A）' % g(E17), r'$E=200\times600$ (1M) $=%s$ J (1A)' % g(E17), '1M+1A'),
     P(2, 2, r'溫度保持在 70 °C 時，金屬塊把能量散失到周圍的速率是多少？解釋你的答案。', r'When the temperature stays at 70 °C, what is the rate at which the block loses energy to the surroundings? Explain your answer.',
       r'200 W（1）。溫度不變，金屬塊的內能不變，所以散失能量的速率等於電熱器供應能量的速率（1）。',
       r'200 W (1). The temperature is constant, so the internal energy of the block is constant; the rate of energy loss equals the rate of energy supply (1).', '1+1'),
     P(2, 2, r'解釋為何溫度上升得愈來愈慢。', r'Explain why the temperature rises more and more slowly.',
       r'金屬塊溫度愈高，與周圍的溫度差愈大，散失能量的速率愈高（1）；用來增加內能的能量速率（= 200 W − 散失率）愈來愈小（1）。',
       r'The hotter the block, the larger the temperature difference with the surroundings and the faster it loses energy (1); so the rate at which its internal energy increases (200 W − rate of loss) becomes smaller (1).', '1+1')],
    fig=graph(30, 5, 80, 10, r'$t$ / min', r'$\theta$ / °C', [(expc(25, 70, 0.2, 30), 'thick')], u=0.7, minor=5)))
NUM['CSQ17'] = (E17, 120000)

# CSQ18 難：房間能量平衡
P18r, h18 = 2000, 8
E18r = P18r * h18 * 3600
Q.append(sq(3,
    r'冬天晚上，一個 2.0 kW 的電暖爐令一個房間的溫度保持在 21 °C，而室外溫度為 8 °C。',
    r'On a winter night, a 2.0 kW heater keeps a room at a steady 21 °C while the temperature outside is 8 °C.',
    [P(1, 1, r'房間把能量散失到室外的速率是多少？', r'What is the rate at which the room loses energy to the outside?',
       r'2.0 kW', r'2.0 kW', '1A'),
     P(2, 2, r'計算電暖爐在 8 小時內供應的能量，答案以 MJ 表示。', r'Calculate the energy supplied by the heater in 8 hours, in MJ.',
       r'$E=2000\times(8\times3600)$（1M）$=%s$ MJ（1A）' % sf(E18r / 1e6, 3), r'$E=2000\times(8\times3600)$ (1M) $=%s$ MJ (1A)' % sf(E18r / 1e6, 3), '1M+1A'),
     P(2, 2, r'電暖爐不斷供應能量，但房間內空氣的內能保持不變。解釋原因。', r'The heater keeps supplying energy, yet the internal energy of the air in the room stays constant. Explain why.',
       r'房間溫度保持不變（1），因為能量經牆和窗散失到室外的速率等於電暖爐供應能量的速率（1）。',
       r'The room temperature stays constant (1) because energy is lost through the walls and windows to the outside at the same rate as the heater supplies it (1).', '1+1')]))
NUM['CSQ18'] = (E18r, 57.6e6)

# CSQ19 難：相同罐的熱平衡
Q.append(sq(3,
    r'兩個相同的密封鋁罐 A 和 B 盛有相同質量的水。A 內的水為 80 °C，B 內的水為 20 °C。把兩罐緊貼放進一個隔熱盒內，如下圖所示。忽略盒和罐吸收的能量。',
    r'Two identical sealed aluminium cans A and B contain equal masses of water. The water in A is at 80 °C and that in B is at 20 °C. The two cans are put in contact in an insulated box, as shown. Neglect the energy absorbed by the box and the cans.',
    [P(2, 2, r'兩罐水最後的溫度是多少？解釋你的答案。', r'What is the final temperature of the water in the two cans? Explain your answer.',
       r'50 °C（1）。A 失去的能量全部由 B 獲得，兩罐水相同，所以 A 下降的溫度等於 B 上升的溫度（1）。',
       r'50 °C (1). All the energy lost by A is gained by B; the cans of water are identical, so the fall in temperature of A equals the rise of B (1).', '1+1'),
     P(1, 1, r'比較兩罐水最後的內能。', r'Compare the final internal energies of the water in the two cans.',
       r'相同。', r'They are the same.', '1A'),
     P(2, 2, r'一名學生說：「達到熱平衡後，兩罐之間完全沒有能量轉移。」評論這句話。', r'A student says, "After thermal equilibrium is reached, there is no energy transfer at all between the cans." Comment on this statement.',
       r'不正確（1）。兩罐之間仍有能量互相轉移，但兩個方向的速率相等，所以沒有淨能量轉移（1）。',
       r'Incorrect (1). Energy is still transferred both ways, but at equal rates, so there is no net energy transfer (1).', '1+1')],
    **figs(lambda L: fig_two_blocks(L, 'A\\\\80 °C', 'B\\\\20 °C', 2.0, 2.0))))

# CSQ20 難：沸水持續加熱
P20b, t20b = 1000, 180
Q.append(sq(3,
    r'一個 1.0 kW 的電熱器放在一鍋沸水中，開動了 3.0 分鐘。在這段時間內水一直沸騰，溫度保持 100 °C，部分水變成水蒸氣。',
    r'A 1.0 kW heater is placed in a pot of boiling water and switched on for 3.0 minutes. The water keeps boiling at 100 °C during this time and some water turns into steam.',
    [P(2, 2, r'計算電熱器在 3.0 分鐘內供應的能量。', r'Calculate the energy supplied by the heater in 3.0 minutes.',
       r'$E=1000\times180$（1M）$=%s$ J（1A）' % g(P20b * t20b), r'$E=1000\times180$ (1M) $=%s$ J (1A)' % g(P20b * t20b), '1M+1A'),
     P(2, 2, r'溫度沒有改變。以分子的角度解釋電熱器供應的能量用在甚麼地方。', r'The temperature does not change. Explain, in terms of molecules, where the energy supplied by the heater goes.',
       r'分子的平均動能不變（溫度不變）（1）；能量用來克服分子之間的作用力，把分子分開，增加分子的勢能（令水變成水蒸氣）（1）。',
       r'The average KE of the molecules is unchanged (constant temperature) (1); the energy is used to overcome the intermolecular forces and separate the molecules, increasing their PE (turning water into steam) (1).', '1+1'),
     P(2, 2, r'一名學生說：「水的溫度不變，所以水和水蒸氣的內能總和不變。」評論這句話。', r'A student says, "The temperature of the water does not change, so the total internal energy of the water and steam does not change." Comment on this statement.',
       r'不正確（1）。分子的勢能增加，所以內能總和增加，雖然溫度（平均動能）不變（1）。',
       r'Incorrect (1). The PE of the molecules increases, so the total internal energy increases even though the temperature (average KE) is constant (1).', '1+1')]))

# ---------- S 短計算（16）：易 5、中 8、難 3 ----------
def ept(diff, marks, zh, en, az, ae, lines=3):
    Q.append(s(diff, marks, lines, zh, en, az, ae))

# S1 易
E = 1200 * 300
ept(1, 2, r'一個 1200 W 的風筒開動了 5.0 分鐘。計算它消耗的能量。', r'A 1200 W hair dryer is switched on for 5.0 minutes. Calculate the energy it uses.',
    r'$E=Pt=1200\times(5.0\times60)$（1M）$=%s$ J（$%s$ kJ）（1A）' % (g(E), kJ(E)), r'$E=Pt=1200\times(5.0\times60)$ (1M) $=%s$ J ($%s$ kJ) (1A)' % (g(E), kJ(E)))
NUM['S1'] = (E, 360000)
# S2 易
t = 90e3 / 750
ept(1, 2, r'一個 750 W 的電熱器要供應 90 kJ 能量，需時多久？', r'How long does a 750 W heater take to supply 90 kJ of energy?',
    r'$t=\dfrac{E}{P}=\dfrac{90\times10^{3}}{750}$（1M）$=%s$ s（%s 分鐘）（1A）' % (g(t), g(t / 60)), r'$t=\dfrac{E}{P}=\dfrac{90\times10^{3}}{750}$ (1M) $=%s$ s (%s min) (1A)' % (g(t), g(t / 60)))
NUM['S2'] = (t, 120)
# S3 易
Pw = 4500 / 30
ept(1, 2, r'一塊電熱板在 30 s 內供應 4.5 kJ 能量。計算電熱板的功率。', r'A hot plate supplies 4.5 kJ of energy in 30 s. Calculate the power of the hot plate.',
    r'$P=\dfrac{E}{t}=\dfrac{4500}{30}$（1M）$=%s$ W（1A）' % g(Pw), r'$P=\dfrac{E}{t}=\dfrac{4500}{30}$ (1M) $=%s$ W (1A)' % g(Pw))
NUM['S3'] = (Pw, 150)
# S4 易
E = 2000 * 1.5 * 3600
ept(1, 2, r'一部 2.0 kW 的乾衣機開動了 1.5 小時。計算它消耗的能量，答案以 MJ 表示。', r'A 2.0 kW clothes dryer runs for 1.5 hours. Calculate the energy it uses, in MJ.',
    r'$E=2000\times(1.5\times3600)$（1M）$=%s$ MJ（1A）' % sf(E / 1e6, 3), r'$E=2000\times(1.5\times3600)$ (1M) $=%s$ MJ (1A)' % sf(E / 1e6, 3))
NUM['S4'] = (E, 10.8e6)
# S5 易
E = 50 * 480
ept(1, 2, r'一個 50 W 的浸沒式電熱器在隔熱杯的水中開動了 8.0 分鐘。假設沒有能量散失，水的內能增加了多少？', r'A 50 W immersion heater is switched on in water in an insulated cup for 8.0 minutes. Assuming no energy loss, by how much does the internal energy of the water increase?',
    r'$\Delta U=Pt=50\times480$（1M）$=%s$ J（1A）' % g(E), r'$\Delta U=Pt=50\times480$ (1M) $=%s$ J (1A)' % g(E))
NUM['S5'] = (E, 24000)
# S6 中
E = 300 * 360
ept(2, 2, r'一個 300 W 的電熱器在燒杯的水中開動了 6.0 分鐘，水的內能增加了 90 kJ。有多少能量散失到周圍？', r'A 300 W heater is switched on in a beaker of water for 6.0 minutes and the internal energy of the water increases by 90 kJ. How much energy is lost to the surroundings?',
    r'供應 $=300\times360=%s$ J（1M）；散失 $=%s-90000=%s$ J（1A）' % (g(E), g(E), g(E - 90000)), r'Supplied $=300\times360=%s$ J (1M); lost $=%s-90000=%s$ J (1A)' % (g(E), g(E), g(E - 90000)))
NUM['S6'] = (E - 90000, 18000)
# S7 中
E = 2000 * 150
pct = (E - 255e3) / E * 100
ept(2, 3, r'一個 2.0 kW 的電熱水壺開動 2.5 分鐘後，壺內水的內能增加了 255 kJ。計算散失到周圍的能量佔供應能量的百分比。', r'A 2.0 kW kettle is switched on for 2.5 minutes and the internal energy of the water increases by 255 kJ. Calculate the energy lost to the surroundings as a percentage of the energy supplied.',
    r'供應 $=2000\times150=%s$ J（1M）；散失 $=%s-255000=%s$ J（1M）；百分比 $=\dfrac{%s}{%s}\times100\%%=%s\%%$（1A）' % (g(E), g(E), g(E - 255e3), g(E - 255e3), g(E), g(pct)),
    r'Supplied $=2000\times150=%s$ J (1M); lost $=%s-255000=%s$ J (1M); percentage $=\dfrac{%s}{%s}\times100\%%=%s\%%$ (1A)' % (g(E), g(E), g(E - 255e3), g(E - 255e3), g(E), g(pct)), lines=4)
NUM['S7'] = (pct, 15)
# S8 中
r8 = 36e3 / 1200
ept(2, 2, r'一塊熱金屬塊在 20 分鐘內內能減少了 36 kJ。計算它散失能量的平均速率。', r'The internal energy of a hot metal block decreases by 36 kJ in 20 minutes. Calculate its average rate of energy loss.',
    r'速率 $=\dfrac{36\times10^{3}}{20\times60}$（1M）$=%s$ W（1A）' % g(r8), r'Rate $=\dfrac{36\times10^{3}}{20\times60}$ (1M) $=%s$ W (1A)' % g(r8))
NUM['S8'] = (r8, 30)
# S9 中
E = 85 * 24 * 3600
ept(2, 2, r'一名睡覺中的人平均以 85 W 的速率產生能量。計算他在一整天（24 小時）內產生的能量，答案以 MJ 表示。', r'A sleeping person produces energy at an average rate of 85 W. Calculate the energy produced in one whole day (24 hours), in MJ.',
    r'$E=85\times(24\times3600)$（1M）$=%s$ MJ（1A）' % sf(E / 1e6, 3), r'$E=85\times(24\times3600)$ (1M) $=%s$ MJ (1A)' % sf(E / 1e6, 3))
NUM['S9'] = (E, 7344000)
# S10 中
E = 40 * 450
ept(2, 2, r'一個 40 W 的電熱器放在漏斗內的碎冰中，開動了 7.5 分鐘。這段時間內碎冰一直是 0 °C。假設沒有能量散失，冰的內能增加了多少？', r'A 40 W heater is placed in crushed ice in a funnel and switched on for 7.5 minutes. The ice stays at 0 °C during this time. Assuming no energy loss, by how much does the internal energy of the ice increase?',
    r'$\Delta U=Pt=40\times(7.5\times60)$（1M）$=%s$ J（溫度不變，但內能仍增加）（1A）' % g(E), r'$\Delta U=Pt=40\times(7.5\times60)$ (1M) $=%s$ J (temperature is constant, but internal energy still increases) (1A)' % g(E))
NUM['S10'] = (E, 18000)
# S11 中
E = (400 + 600) * 180
ept(2, 2, r'一個 400 W 的電熱器和一個 600 W 的電熱器同時放在一大缸水中開動 3.0 分鐘。假設沒有能量散失，水的內能共增加了多少？', r'A 400 W heater and a 600 W heater are both switched on in a large tank of water for 3.0 minutes. Assuming no energy loss, by how much does the internal energy of the water increase in total?',
    r'$\Delta U=(400+600)\times180$（1M）$=%s$ J（%s kJ）（1A）' % (g(E), kJ(E)), r'$\Delta U=(400+600)\times180$ (1M) $=%s$ J (%s kJ) (1A)' % (g(E), kJ(E)))
NUM['S11'] = (E, 180000)
# S12 中
Pj = (1340.0 - 1250.0) * 1000 / 150
ept(2, 2, r'一個電熱器接上焦耳計。開動前焦耳計的讀數為 1250.0 kJ，開動 2.5 分鐘後讀數為 1340.0 kJ。計算電熱器的功率。', r'A heater is connected to a joulemeter. The reading is 1250.0 kJ before the heater is switched on and 1340.0 kJ after 2.5 minutes. Calculate the power of the heater.',
    r'$E=1340.0-1250.0=90.0$ kJ；$P=\dfrac{90.0\times10^{3}}{150}$（1M）$=%s$ W（1A）' % g(Pj), r'$E=1340.0-1250.0=90.0$ kJ; $P=\dfrac{90.0\times10^{3}}{150}$ (1M) $=%s$ W (1A)' % g(Pj))
NUM['S12'] = (Pj, 600)
# S13 中
E = 800 * 90 * 0.70
ept(2, 2, r'一部 800 W 的微波爐加熱一碗飯 90 s，微波爐供應的能量中有 70% 成為飯的內能。飯的內能增加了多少？', r'An 800 W microwave oven heats a bowl of rice for 90 s. 70% of the energy supplied by the oven becomes internal energy of the rice. By how much does the internal energy of the rice increase?',
    r'$\Delta U=0.70\times800\times90$（1M）$=%s$ J（%s kJ）（1A）' % (g(E), kJ(E)), r'$\Delta U=0.70\times800\times90$ (1M) $=%s$ J (%s kJ) (1A)' % (g(E), kJ(E)))
NUM['S13'] = (E, 50400)
# S14 難
E = (1500 - 1200) * 600
ept(3, 3, r'一個 1.5 kW 的電暖爐在一個房間內開動，房間以 1.2 kW 的速率把能量散失到室外。計算 10 分鐘內房間內空氣的內能增加了多少。', r'A 1.5 kW heater is switched on in a room. The room loses energy to the outside at a rate of 1.2 kW. Calculate the increase in internal energy of the air in the room in 10 minutes.',
    r'淨增加速率 $=1500-1200=300$ W（1M）；$\Delta U=300\times600$（1M）$=%s$ J（%s kJ）（1A）' % (g(E), kJ(E)), r'Net rate of increase $=1500-1200=300$ W (1M); $\Delta U=300\times600$ (1M) $=%s$ J (%s kJ) (1A)' % (g(E), kJ(E)), lines=4)
NUM['S14'] = (E, 180000)
# S15 難
loss = 60 - 27e3 / 600
ept(3, 3, r'一個 60 W 的電熱器加熱一塊金屬塊 10 分鐘，金屬塊的內能增加了 27 kJ。計算金屬塊在這段時間內散失能量的平均速率。', r'A 60 W heater heats a metal block for 10 minutes and the internal energy of the block increases by 27 kJ. Calculate the average rate of energy loss from the block during this time.',
    r'供應 $=60\times600=36000$ J（1M）；散失 $=36000-27000=9000$ J（1M）；速率 $=\dfrac{9000}{600}=%s$ W（1A）' % g(loss), r'Supplied $=60\times600=36000$ J (1M); lost $=36000-27000=9000$ J (1M); rate $=\dfrac{9000}{600}=%s$ W (1A)' % g(loss), lines=4)
NUM['S15'] = (loss, 15)
# S16 難
tt = 180e3 / (800 * 0.75)
ept(3, 3, r'一個 800 W 的電熱器所供應的能量中有 25% 散失到周圍。要令一缸水的內能增加 180 kJ，電熱器要開動多少分鐘？', r'25% of the energy supplied by an 800 W heater is lost to the surroundings. For how many minutes must the heater be switched on to increase the internal energy of a tank of water by 180 kJ?',
    r'有用功率 $=0.75\times800=600$ W（1M）；$t=\dfrac{180\times10^{3}}{600}=%s$ s（1M）$=%s$ 分鐘（1A）' % (g(tt), sf(tt / 60, 2)), r'Useful power $=0.75\times800=600$ W (1M); $t=\dfrac{180\times10^{3}}{600}=%s$ s (1M) $=%s$ min (1A)' % (g(tt), sf(tt / 60, 2)), lines=4)
NUM['S16'] = (tt, 300)

# =====================================================================
# 課題 cond：傳導
# =====================================================================
T = 'cond'

# ---------- MC（17）：易 5、中 9、難 3 ----------
# K1 易：金屬導熱好
Q.append(mc(1,
    r'金屬是熱的良導體，主要原因是',
    r'Metals are good conductors of heat mainly because',
    ('金屬內有自由電子，它們可以快速移動，把能量由熱的部分帶到冷的部分', 'metals contain free electrons, which move quickly and carry energy from the hot part to the cold part'),
    [('金屬的粒子會由熱的一端流到冷的一端', 'the particles of a metal flow from the hot end to the cold end'),
     ('金屬內有較多空氣，空氣可以傳熱', 'metals contain more air, and air conducts heat'),
     ('金屬的表面光亮', 'metals have shiny surfaces')],
    r'金屬除了靠粒子振動把能量傳給鄰近粒子外，還有自由電子在金屬內快速移動，把能量迅速帶到冷的部分。@1：固體的粒子只在固定位置附近振動，不會流動；@2：空氣是不良導體；@3：表面光亮與輻射有關，與傳導無關。',
    r'Besides particle vibrations passing energy to neighbours, metals have free electrons that move rapidly through the metal and carry energy quickly to the cold part. @1: particles in a solid only vibrate about fixed positions and do not flow; @2: air is a poor conductor; @3: a shiny surface concerns radiation, not conduction.'))

# K2 易：最差導體
Q.append(mc(1,
    r'下列哪一種物質是最差的熱導體？',
    r'Which of the following is the poorest conductor of heat?',
    ('不流動的空氣', 'still air'),
    [('水', 'water'), ('玻璃', 'glass'), ('鋁', 'aluminium')],
    r'氣體粒子之間距離很大，很少互相碰撞，所以不流動的空氣是極差的熱導體（保溫物料就是利用困住的空氣）。水和玻璃也是不良導體，但比空氣好；鋁是良導體。',
    r'Gas particles are far apart and collide rarely, so still air is a very poor conductor (insulating materials use trapped air). Water and glass are also poor conductors but better than air; aluminium is a good conductor.'))

# K3 易：石櫈木櫈
Q.append(mc(1,
    r'冬天，公園內的石櫈和木櫈都放在戶外很久，溫度都是 12 °C。一名學生坐在石櫈上時覺得比坐在木櫈上冷得多。主要原因是',
    r'In winter, a stone bench and a wooden bench in a park have been outdoors for a long time and are both at 12 °C. A student feels much colder sitting on the stone bench than on the wooden bench. The main reason is that',
    ('石是比木好的熱導體，能量由身體傳走得較快', 'stone is a better conductor of heat than wood, so energy is conducted away from the body faster'),
    [('石櫈的溫度比木櫈的低', 'the stone bench is at a lower temperature than the wooden bench'),
     ('石櫈的內能比木櫈的少', 'the stone bench has less internal energy than the wooden bench'),
     ('木櫈會把熱傳給身體', 'the wooden bench gives heat to the body')],
    r'兩張櫈溫度相同，都比身體冷。石的導熱能力較好，把能量從身體傳走的速率較高，所以感覺較冷。@1：兩者溫度相同；@2：感覺冷熱與內能多少無關；@3：木櫈比身體冷，不會把能量傳給身體。',
    r'Both benches are at the same temperature, colder than the body. Stone conducts better and removes energy from the body faster, so it feels colder. @1: they are at the same temperature; @2: feeling hot or cold is not about the amount of internal energy; @3: the wooden bench is colder than the body and does not give energy to it.'))

# K4 易：傳導可在哪些物質出現（判斷）
Q.append(mcs(1,
    r'傳導可以在下列哪些物質中發生？\\(1) 固體\\(2) 液體\\(3) 氣體',
    r'In which of the following can conduction take place?\\(1) solids\\(2) liquids\\(3) gases',
    '123', ['1', '12', '13'],
    r'傳導靠粒子之間的碰撞或振動把能量傳給鄰近的粒子，固體、液體和氣體都有粒子，所以都可以發生傳導，只是液體和氣體傳導得很差。傳導不能在真空中發生。',
    r'Conduction passes energy between neighbouring particles by collisions or vibrations. Solids, liquids and gases all have particles, so conduction can occur in all of them, though liquids and gases are poor conductors. Conduction cannot occur in a vacuum.'))

# K5 易：塗蠟棒
Q.append(mc(1,
    r'下圖中，長度和粗幼相同的銅棒、鐵棒和玻璃棒塗上同樣厚的蠟，一端伸進熱水槽內。數分鐘後，哪一支棒上的蠟熔化的長度最長？',
    r'In the figure, a copper rod, an iron rod and a glass rod of the same length and thickness are coated with the same thickness of wax, with one end of each in a hot water tank. After a few minutes, on which rod has the wax melted over the longest length?',
    ('銅棒', 'the copper rod'),
    [('鐵棒', 'the iron rod'), ('玻璃棒', 'the glass rod'), ('三支棒上熔化的長度相同', 'the same length on all three rods')],
    r'銅是三者中最好的熱導體，能量沿銅棒傳得最快，所以蠟熔化的長度最長。玻璃是不良導體，蠟熔化得最少。',
    r'Copper is the best conductor of the three, so energy travels fastest along it and the wax melts over the longest length. Glass is a poor conductor, so least wax melts on it.',
    **figs(lambda L: fig_rods(L, [W[L]['cu'], W[L]['fe'], W[L]['glass']], 'wax'))))

# K6 中：冰塊在鋁盤和塑膠盤（判斷）
Q.append(mcs(2,
    r'下圖中，兩塊相同的冰塊分別放在一個鋁盤和一個塑膠盤上，兩個盤放在 25 °C 的房間內已很久。冰塊在鋁盤上熔化得較快。下列哪些敘述正確？\\(1) 放冰塊前，兩個盤的溫度相同。\\(2) 鋁盤把能量傳給冰塊的速率較高。\\(3) 用手觸摸時，鋁盤比塑膠盤感覺較冷。',
    r'In the figure, two identical ice cubes are placed on an aluminium tray and a plastic tray. Both trays have been in a room at 25 °C for a long time. The ice cube on the aluminium tray melts faster. Which of the following statements are correct?\\(1) Before the ice cubes are placed, the two trays are at the same temperature.\\(2) The aluminium tray conducts energy to the ice cube at a higher rate.\\(3) When touched by hand, the aluminium tray feels colder than the plastic tray.',
    '123', ['1', '12', '23'],
    r'(1) 對：兩盤都在室溫。(2) 對：鋁是良導體，能把盤內和周圍的能量迅速傳給冰塊，所以冰熔化得較快。(3) 對：25 °C 低於體溫，鋁把手的能量傳走得較快，感覺較冷。',
    r'(1) Correct: both are at room temperature. (2) Correct: aluminium is a good conductor and conducts energy to the ice quickly, so the ice melts faster. (3) Correct: 25 °C is below body temperature; aluminium conducts energy away from the hand faster, so it feels colder.',
    **figs(fig_trays, '25 °C')))

# K7 中：安全帶扣
Q.append(mc(2,
    r'夏天中午，一輛停在陽光下的汽車內，金屬安全帶扣和布座椅的溫度都是 60 °C。一名學生觸摸兩者時，覺得安全帶扣燙得多。這是因為',
    r'At noon in summer, in a car parked in the sun, the metal seat-belt buckle and the fabric seat are both at 60 °C. A student touches both and finds the buckle much hotter. This is because',
    ('金屬是良導體，把能量傳到手的速率較高', 'metal is a good conductor and conducts energy to the hand at a higher rate'),
    [('安全帶扣的溫度比座椅高', 'the buckle is at a higher temperature than the seat'),
     ('安全帶扣含有較多的熱', 'the buckle contains more heat'),
     ('布座椅把能量反射走', 'the fabric seat reflects energy away')],
    r'兩者溫度相同，都比手熱。金屬導熱較好，能量由金屬傳到手的速率較高，所以感覺較燙。@1：兩者溫度相同；@2：物體不含熱；@3：與反射無關，問題在於接觸時的傳導。',
    r'Both are at the same temperature, hotter than the hand. Metal conducts better, so energy flows into the hand faster and it feels hotter. @1: they are at the same temperature; @2: objects do not contain heat; @3: reflection is irrelevant; the contact involves conduction.'))

# K8 中：手提電腦外殼（判斷）
Q.append(mcs(2,
    r'一部手提電腦使用了一段時間，它的鋁外殼和塑膠鍵盤的溫度都是 34 °C（手的溫度約為 37 °C）。下列哪些敘述正確？\\(1) 觸摸時，鋁外殼感覺比塑膠鍵盤稍冷。\\(2) 鋁外殼的溫度比塑膠鍵盤低。\\(3) 若兩者的溫度都升至 45 °C，觸摸時鋁外殼會感覺比塑膠鍵盤熱。',
    r'A laptop has been used for some time. Its aluminium case and plastic keyboard are both at 34 °C (the hand is at about 37 °C). Which of the following statements are correct?\\(1) When touched, the aluminium case feels slightly colder than the plastic keyboard.\\(2) The aluminium case is at a lower temperature than the plastic keyboard.\\(3) If both rise to 45 °C, the aluminium case will feel hotter than the plastic keyboard when touched.',
    '13', ['1', '3', '12'],
    r'(1) 對：34 °C 低於手溫，鋁導熱較好，把手的能量傳走得較快，所以感覺稍冷。(2) 錯：兩者溫度相同。(3) 對：45 °C 高於手溫，鋁把能量傳到手的速率較高，所以感覺較熱。',
    r'(1) Correct: 34 °C is below hand temperature and aluminium conducts better, removing energy from the hand faster, so it feels slightly colder. (2) Wrong: they are at the same temperature. (3) Correct: 45 °C is above hand temperature; aluminium conducts energy into the hand faster, so it feels hotter.'))

# K9 中：試管冰水實驗
Q.append(mc(2,
    r'下圖中，一塊冰以鐵絲網壓在試管底部，然後用火焰加熱試管上部的水。上部的水沸騰了，但底部的冰仍未熔化。這個實驗顯示',
    r'In the figure, a piece of ice is held at the bottom of a test tube by wire gauze, and the water near the top of the tube is heated by a flame. The water at the top boils, but the ice at the bottom has not melted. This experiment shows that',
    ('水是熱的不良導體', 'water is a poor conductor of heat'),
    [('水是熱的良導體', 'water is a good conductor of heat'),
     ('冰的溫度比 0 °C 高', 'the ice is at a temperature above 0 °C'),
     ('試管玻璃把能量迅速傳到冰', 'the glass of the tube conducts energy quickly to the ice')],
    r'熱水在上部，不會因對流而下沉；能量只能靠傳導經水向下傳，而冰仍未熔化，表示水傳導得很差。@1：與觀察相反；@2：冰未熔化，溫度不高於 0 °C；@3：玻璃也是不良導體，否則冰會熔化。',
    r'The hot water is at the top and does not sink by convection, so energy can only travel down by conduction; the ice does not melt, showing that water conducts very poorly. @1: contradicts the observation; @2: the ice has not melted, so it is not above 0 °C; @3: glass is also a poor conductor, otherwise the ice would melt.',
    **figs(fig_testtube)))

# K10 中：紙包黃銅木圓柱
Q.append(mc(2,
    r'下圖中，一條紙條緊緊包住一條一半黃銅、一半木造的圓柱的接合處，然後在接合處下面短暫地用火焰加熱。包着木的紙燒焦了，但包着黃銅的紙沒有燒焦。下列哪一項是最佳解釋？',
    r'In the figure, a strip of paper is wrapped tightly around the joint of a cylinder that is half brass and half wood. The joint is heated briefly by a flame from below. The paper over the wood is scorched, but the paper over the brass is not. Which of the following is the best explanation?',
    ('黃銅是良導體，把紙的能量迅速傳走，令紙的溫度保持在着火點以下', 'brass is a good conductor and conducts energy away from the paper quickly, keeping the paper below its ignition temperature'),
    [('黃銅表面反射了火焰的能量', 'the brass surface reflects the energy of the flame'),
     ('木是良導體，把能量集中在紙上', 'wood is a good conductor and concentrates energy on the paper'),
     ('火焰加熱黃銅的時間較短', 'the flame heats the brass for a shorter time')],
    r'黃銅導熱好，能量經黃銅迅速傳走，包住黃銅的紙升溫很慢；木是不良導體，能量積聚在紙上，紙很快到達着火點而燒焦。@1：紙包住黃銅，與反射無關；@2：木是不良導體；@3：兩邊加熱時間相同。',
    r'Brass conducts well, so energy is carried away through the brass and the paper over it warms slowly. Wood is a poor conductor, so energy builds up in the paper, which soon reaches its ignition temperature and scorches. @1: the paper covers the brass, so reflection is irrelevant; @2: wood is a poor conductor; @3: both sides are heated for the same time.',
    **figs(fig_cyl)))

# K11 中：傳導機制（判斷）
Q.append(mcs(2,
    r'下列哪些有關固體中傳導的敘述正確？\\(1) 在非金屬中，受熱的粒子振動得更劇烈，把能量傳給鄰近的粒子。\\(2) 在金屬中，自由電子也把能量由熱的部分帶到冷的部分。\\(3) 傳導時，固體的粒子由熱的一端移到冷的一端。',
    r'Which of the following statements about conduction in solids are correct?\\(1) In a non-metal, heated particles vibrate more vigorously and pass energy to neighbouring particles.\\(2) In a metal, free electrons also carry energy from the hot part to the cold part.\\(3) During conduction, the particles of the solid move from the hot end to the cold end.',
    '12', ['1', '2', '123'],
    r'(1)、(2) 正確描述傳導的兩種機制。(3) 錯：固體粒子只在固定位置附近振動，不會由一端移到另一端；能量被傳遞，粒子本身不移動（在金屬中移動的是自由電子）。',
    r'(1) and (2) correctly describe the two mechanisms of conduction. (3) Wrong: particles in a solid only vibrate about fixed positions and do not travel; the energy is passed on, not the particles (in metals it is the free electrons that move).'))

# K12 中：雪屋
Q.append(mc(2,
    r'用鬆軟的雪砌成的雪屋，屋內可以保持比屋外暖得多。這主要是因為',
    r'The inside of an igloo built from loose snow can be kept much warmer than the outside. This is mainly because',
    ('鬆軟的雪內困住大量空氣，空氣是熱的不良導體', 'loose snow traps a lot of air, which is a poor conductor of heat'),
    [('雪的溫度比屋外空氣高', 'snow is at a higher temperature than the outside air'),
     ('雪是熱的良導體，把屋外的能量傳入屋內', 'snow is a good conductor and conducts energy from outside into the igloo'),
     ('雪是白色的，會吸收輻射', 'snow is white and absorbs radiation')],
    r'鬆軟的雪有很多細小空隙困住空氣，空氣是極差的熱導體，而且被困住不能形成對流，所以經雪牆傳出的能量很少。@1：雪的溫度不高於 0 °C；@2：雪是不良導體，且屋外比屋內冷；@3：白色表面是不良吸收體。',
    r'Loose snow has many tiny spaces trapping air, a very poor conductor that cannot form convection currents, so little energy is conducted out through the walls. @1: snow is not above 0 °C; @2: snow is a poor conductor, and the outside is colder anyway; @3: white surfaces are poor absorbers.'))

# K13 中：公平測試（判斷）
Q.append(mcs(2,
    r'一名學生用下圖的裝置比較銅棒、鋁棒和鋼棒的導熱能力：每支棒的末端用蠟黏住一個萬字夾，把棒的另一端伸進熱水槽，記錄萬字夾掉下的時間。為了公平比較，下列哪些因素必須保持相同？\\(1) 三支棒的長度和粗幼\\(2) 黏住萬字夾的蠟的份量\\(3) 三支棒的質量',
    r'A student uses the set-up shown to compare how well copper, aluminium and steel rods conduct heat: a paper clip is stuck with wax to the far end of each rod, the other end is put in a hot water tank, and the time for each clip to drop is recorded. For a fair comparison, which of the following must be kept the same?\\(1) the length and thickness of the rods\\(2) the amount of wax holding each clip\\(3) the mass of the rods',
    '12', ['1', '13', '23'],
    r'(1)、(2) 會影響萬字夾掉下所需的時間，必須相同。(3) 不必也不可能相同：三種物料密度不同，長度和粗幼相同時質量必然不同。',
    r'(1) and (2) affect the time for the clip to drop, so they must be the same. (3) need not (and cannot) be the same: the materials have different densities, so rods of equal length and thickness must have different masses.',
    **figs(lambda L: fig_rods(L, [W[L]['cu'], W[L]['al'], W[L]['steel']], 'clip'))))

# K14 中：數據表
Q.append(mc(2,
    r'一名學生用長度和粗幼相同的四支棒做實驗，每支棒的末端用蠟黏住一個萬字夾，另一端伸進熱水中。下表記錄了萬字夾掉下的時間。哪一種物料是第二好的熱導體？',
    r'A student uses four rods of the same length and thickness. A paper clip is stuck with wax to the far end of each rod and the other end is put in hot water. The table records the time for each clip to drop. Which material is the second best conductor of heat?',
    ('鋁', 'aluminium'), [('銅', 'copper'), ('鋼', 'steel'), ('玻璃', 'glass')],
    r'萬字夾掉下得愈快，表示能量沿棒傳得愈快，導熱能力愈好。由快至慢：銅（42 s）、鋁（68 s）、鋼（230 s）、玻璃（10 分鐘內未掉下）。所以第二好的是鋁。@1 是最好的導體；@2、@3 是較差的導體。',
    r'The faster the clip drops, the faster energy travels along the rod and the better the conductor. From fastest: copper (42 s), aluminium (68 s), steel (230 s), glass (not dropped in 10 min). So aluminium is second. @1 is the best conductor; @2 and @3 are poorer conductors.',
    fig_zh=table([('物料', ['銅', '鋁', '鋼', '玻璃']), ('時間', ['42 s', '68 s', '230 s', r'$>$ 600 s'])], hw=1.6, cw=1.4),
    fig_en=table([('material', ['copper', 'aluminium', 'steel', 'glass']), ('time', ['42 s', '68 s', '230 s', r'$>$ 600 s'])], hw=1.8, cw=2.0)))

# K15 難：手握冰凍鐵棒和木棒（判斷）
Q.append(mcs(3,
    r'一名學生一隻手握住一支從冰格取出的 −10 °C 鐵棒，另一隻手握住同樣溫度、大小相同的木棒。下列哪些敘述正確？\\(1) 鐵棒感覺較冷。\\(2) 握住木棒後，木棒與手接觸的表面很快升溫至接近手的溫度。\\(3) 手把能量傳給兩支棒的速率相同，因為兩者溫度相同。',
    r'A student holds an iron rod at −10 °C, just taken out of a freezer, in one hand and a wooden rod of the same size and temperature in the other. Which of the following statements are correct?\\(1) The iron rod feels colder.\\(2) After the wooden rod is held, its surface in contact with the hand quickly warms to near hand temperature.\\(3) The hand loses energy to the two rods at the same rate, since they are at the same temperature.',
    '12', ['1', '2', '123'],
    r'(2) 對：木是不良導體，手傳給木表面的能量不能迅速傳入木內，表面很快變暖，之後手散失能量的速率很低。(1) 對：鐵導熱好，把表面的能量迅速傳入棒內，表面一直保持低溫，手散失能量的速率高，所以感覺較冷。(3) 錯：速率取決於物料的導熱能力，不只取決於溫度。',
    r'(2) Correct: wood conducts poorly, so energy from the hand cannot spread into the wood quickly; the surface soon warms and the hand then loses energy slowly. (1) Correct: iron conducts energy from its surface into the rod quickly, so the surface stays cold and the hand loses energy fast, so it feels colder. (3) Wrong: the rate depends on how well the material conducts, not only on temperature.'))

# K16 難：金屬在冷時覺冷、熱時覺熱
Q.append(mc(3,
    r'一塊金屬和一塊木在 15 °C 時，金屬感覺較冷；兩者都在 60 °C 時，金屬感覺較熱。下列哪一項能同時解釋這兩個觀察？',
    r'When a piece of metal and a piece of wood are both at 15 °C, the metal feels colder; when both are at 60 °C, the metal feels hotter. Which of the following explains both observations?',
    ('在兩種情況下，金屬與手之間的能量轉移速率都比木的高', 'In both cases, the rate of energy transfer between the metal and the hand is higher than that between the wood and the hand.'),
    [('在 15 °C 時金屬的溫度較低，在 60 °C 時金屬的溫度較高', 'At 15 °C the metal is at a lower temperature, and at 60 °C it is at a higher temperature.'),
     ('金屬的內能一定比木的多', 'The metal must have more internal energy than the wood.'),
     ('在 15 °C 時金屬把「冷」傳給手，在 60 °C 時把熱傳給手', 'At 15 °C the metal passes "coldness" to the hand, and at 60 °C it passes heat to the hand.')],
    r'手感覺的是能量轉移的速率。15 °C 時能量由手流向物體，金屬導熱好，手散失能量較快，覺得較冷；60 °C 時能量由物體流向手，金屬把能量傳到手較快，覺得較熱。@1：每次兩者溫度都相同；@2：內能多少與感覺無關；@3：沒有「冷」被轉移。',
    r'The hand senses the rate of energy transfer. At 15 °C energy flows from the hand to the objects; metal conducts better, so the hand loses energy faster and the metal feels colder. At 60 °C energy flows into the hand; metal delivers it faster and feels hotter. @1: the two are at the same temperature each time; @2: internal energy is irrelevant to the feeling; @3: no "coldness" is transferred.'))

# K17 難：不公平實驗
Q.append(mc(3,
    r'一名學生想比較物料 X 和 Y 的導熱能力。她把一支 10 cm 長的 X 棒和一支 25 cm 長的 Y 棒的一端同時放入沸水中，末端都用蠟黏住一個萬字夾。X 棒上的萬字夾較早掉下，她因此斷定 X 是較好的導體。下列哪一項是對這結論最恰當的評論？',
    r'A student wants to compare how well materials X and Y conduct heat. She puts one end of a 10 cm rod of X and a 25 cm rod of Y into boiling water at the same time; a paper clip is stuck with wax to the far end of each. The clip on X drops first, so she concludes that X is the better conductor. Which of the following is the most appropriate comment on this conclusion?',
    ('結論不可靠，因為兩支棒的長度不同，能量要沿 Y 傳得較遠', 'The conclusion is not reliable because the rods have different lengths, so energy has to travel farther along Y.'),
    [('結論可靠，因為兩支棒同時放入沸水中', 'The conclusion is reliable because both rods were put into the boiling water at the same time.'),
     ('結論不可靠，因為應該用冷水代替沸水', 'The conclusion is not reliable because cold water should be used instead of boiling water.'),
     ('結論可靠，因為較短的棒一定是較好的導體', 'The conclusion is reliable because a shorter rod must be a better conductor.')],
    r'這不是公平測試：Y 棒長得多，即使 Y 導熱較好，能量也要較長時間才傳到末端，所以不能斷定 X 較好。應使用長度和粗幼相同的棒。@1：同時放入不能補償長度不同；@2：沸水不是問題所在；@3：導熱能力是物料的性質，與棒長短無關。',
    r'This is not a fair test: Y is much longer, so even if Y conducts better, energy takes longer to reach its end; the conclusion cannot be drawn. Rods of the same length and thickness should be used. @1: starting together does not compensate for the length difference; @2: boiling water is not the problem; @3: how well heat is conducted is a property of the material, not of the rod length.'))

# ---------- SQ（10）：易 3、中 5、難 2 ----------
# KSQ1 易：雲石與木棋子
Q.append(sq(1,
    r'一套雲石棋子和一套木棋子放在 18 °C 的房間內已很久。一名學生拿起兩種棋子，覺得雲石棋子較冷。',
    r'A set of marble chess pieces and a set of wooden chess pieces have been in a room at 18 °C for a long time. A student picks up both and finds the marble pieces colder.',
    [P(1, 1, r'比較兩種棋子的溫度。', r'Compare the temperatures of the two kinds of pieces.',
       r'相同（都是 18 °C）。', r'The same (both at 18 °C).', '1A'),
     P(2, 2, r'解釋為何雲石棋子感覺較冷。', r'Explain why the marble pieces feel colder.',
       r'手的溫度比棋子高，能量由手轉移到棋子（1）；雲石是比木好的熱導體，把能量從手傳走的速率較高，所以感覺較冷（1）。',
       r'The hand is hotter than the pieces, so energy flows from the hand to the pieces (1); marble is a better conductor than wood and removes energy from the hand at a higher rate, so it feels colder (1).', '1+1')]))

# KSQ2 易：電烙鐵
Q.append(sq(1,
    r'下圖顯示一支電烙鐵。烙鐵頭以銅製造，手柄以塑膠製造。',
    r'The figure shows a soldering iron. The tip is made of copper and the handle is made of plastic.',
    [P(2, 2, r'寫出能量在金屬中以傳導方式轉移的兩種機制。', r'State the two mechanisms by which energy is transferred by conduction in a metal.',
       r'粒子振動，把能量傳給鄰近粒子（1）；自由電子移動，把能量帶到較冷的部分（1）。',
       r'Vibrating particles passing energy to neighbouring particles (1); free electrons moving and carrying energy to colder parts (1).', '1+1'),
     P(1, 1, r'為何烙鐵頭用銅製造？', r'Why is the tip made of copper?',
       r'銅是熱的良導體，能把能量迅速傳到要焊接的位置。', r'Copper is a good conductor of heat and transfers energy quickly to the joint being soldered.', '1A'),
     P(1, 1, r'為何手柄用塑膠製造？', r'Why is the handle made of plastic?',
       r'塑膠是熱的不良導體，減少能量傳到手，避免燙傷。', r'Plastic is a poor conductor of heat, reducing energy conducted to the hand and preventing burns.', '1A')],
    **figs(fig_iron)))

# KSQ3 易：萬字夾實驗數據
Q.append(sq(1,
    r'一名學生用下圖的裝置比較銅、鋁和鋼的導熱能力。三支棒的長度和粗幼相同，每支棒的末端用蠟黏住一個萬字夾。她把熱水倒進熱水槽，並記錄每個萬字夾掉下所需的時間，結果如下表。',
    r'A student uses the set-up shown to compare how well copper, aluminium and steel conduct heat. The three rods have the same length and thickness, and a paper clip is stuck with wax to the far end of each. She pours hot water into the tank and records the time for each clip to drop. The results are shown in the table.',
    [P(1, 1, r'哪一種物料是最好的熱導體？', r'Which material is the best conductor of heat?',
       r'銅', r'Copper', '1A') | {'fig_zh': table([('物料', ['銅', '鋁', '鋼']), ('時間 / s', ['35', '57', '190'])], hw=1.8, cw=1.3),
                                  'fig_en': table([('material', ['copper', 'aluminium', 'steel']), ('time / s', ['35', '57', '190'])], hw=1.8, cw=2.0)},
     P(2, 2, r'除了棒的長度和粗幼外，寫出兩個為了公平比較而必須保持相同的因素。', r'Apart from the length and thickness of the rods, state two factors that must be kept the same for a fair comparison.',
       r'任何兩項：黏住萬字夾的蠟的份量；萬字夾相同；棒伸入熱水的長度；棒的初始溫度（1+1）。',
       r'Any two: amount of wax holding each clip; identical clips; length of rod inside the hot water; initial temperature of the rods (1+1).', '1+1'),
     P(1, 1, r'若加入一支相同大小的玻璃棒，預測結果。', r'Predict the result if a glass rod of the same size is added.',
       r'玻璃棒上的萬字夾需時最長才掉下（或不會掉下），因為玻璃是不良導體。', r'The clip on the glass rod takes the longest time to drop (or does not drop), because glass is a poor conductor.', '1A')],
    fig_zh=fig_rods('zh', ['銅', '鋁', '鋼'], 'clip'),
    fig_en=fig_rods('en', ['copper', 'aluminium', 'steel'], 'clip')))

# KSQ4 中：試管冰水
Q.append(sq(2,
    r'下圖中，一塊冰以鐵絲網壓在盛水試管的底部，然後用火焰加熱試管上部。',
    r'In the figure, a piece of ice is held by wire gauze at the bottom of a test tube of water. The upper part of the tube is then heated by a flame.',
    [P(1, 1, r'描述預期的觀察。', r'Describe the expected observation.',
       r'上部的水沸騰，但底部的冰沒有熔化（或只熔化少許）。', r'The water at the top boils, but the ice at the bottom does not melt (or only melts a little).', '1A'),
     P(1, 1, r'這個實驗顯示水的甚麼性質？', r'What property of water does this experiment show?',
       r'水是熱的不良導體。', r'Water is a poor conductor of heat.', '1A'),
     P(1, 1, r'為何要用鐵絲網把冰壓在底部？', r'Why is the ice held down by wire gauze?',
       r'冰的密度比水小，不壓住便會浮上熱水處熔化。', r'Ice is less dense than water; otherwise it would float up to the hot water and melt.', '1A'),
     P(2, 2, r'若改為在試管底部加熱，冰很快便熔化。解釋原因。', r'If the bottom of the tube is heated instead, the ice melts quickly. Explain why.',
       r'底部的水受熱，膨脹而密度下降，向上升，形成對流（1）；冰受熱水直接加熱（加上底部玻璃的傳導），能量很快傳到冰（1）。',
       r'Water near the bottom is heated, expands, becomes less dense and rises, setting up convection (1); the ice is heated directly by the hot water/glass at the bottom, so energy reaches it quickly (1).', '1+1')],
    **figs(fig_testtube)))

# KSQ5 中：紙包黃銅木圓柱
Q.append(sq(2,
    r'下圖中，一條紙條緊緊包住一條一半黃銅、一半木造的圓柱的接合處。在接合處下面用火焰加熱約 10 s。',
    r'In the figure, a strip of paper is wrapped tightly around the joint of a cylinder that is half brass and half wood. The joint is heated from below by a flame for about 10 s.',
    [P(2, 2, r'描述紙條在黃銅部分和木部分的情況。', r'Describe what happens to the paper over the brass part and over the wood part.',
       r'包住木的部分燒焦（變黑）（1）；包住黃銅的部分沒有燒焦（1）。', r'The paper over the wood is scorched (turns black) (1); the paper over the brass is not scorched (1).', '1+1'),
     P(2, 2, r'解釋 (a) 的觀察。', r'Explain the observation in (a).',
       r'黃銅是良導體，把紙上的能量迅速傳走，紙的溫度保持在着火點以下（1）；木是不良導體，能量積聚在紙上，紙的溫度很快升至着火點（1）。',
       r'Brass is a good conductor and conducts energy away from the paper quickly, keeping it below its ignition temperature (1); wood is a poor conductor, so energy builds up in the paper and it soon reaches its ignition temperature (1).', '1+1')],
    **figs(fig_cyl)))

# KSQ6 中：溫度感應器量度接觸面溫度
cu_s = [(0, 20)] + [(t, 20 + 2.5 * (1 - math.exp(-t / 3))) for t in range(1, 31)]
wd_s = [(0, 20)] + [(t, 20 + 12 * (1 - math.exp(-t / 4))) for t in range(1, 31)]
Q.append(sq(2,
    r'一塊銅塊和一塊木塊放在 20 °C 的房間內很久。一名學生把手指同時按在兩塊物體上，並用很薄的溫度感應器量度手指與物體表面接觸處的溫度。下圖顯示兩處溫度 $\theta$ 隨時間 $t$ 的變化。',
    r'A copper block and a wooden block have been in a room at 20 °C for a long time. A student presses a finger on each block at the same time, and very thin temperature sensors measure the temperature where each finger touches the surface. The graph shows how the two temperatures $\theta$ change with time $t$.',
    [P(1, 1, r'哪一條線（P 或 Q）代表木塊？', r'Which curve (P or Q) represents the wooden block?',
       r'P', r'P', '1A'),
     P(2, 2, r'解釋為何銅塊表面的溫度只上升很少。', r'Explain why the temperature of the copper surface rises only a little.',
       r'銅是良導體（1），手傳給銅表面的能量迅速傳入銅塊內部，所以表面一直保持接近 20 °C（1）。',
       r'Copper is a good conductor (1); the energy from the finger is quickly conducted into the bulk of the block, so the surface stays near 20 °C (1).', '1+1'),
     P(2, 2, r'利用圖中的結果，解釋為何銅塊感覺較冷。', r'Using the results in the graph, explain why the copper block feels colder.',
       r'手指與銅表面的溫度差一直較大（1），所以手指散失能量的速率較高，感覺較冷（1）。',
       r'The temperature difference between the finger and the copper surface remains larger (1), so the finger loses energy at a higher rate and feels colder (1).', '1+1')],
    fig=graph(30, 5, 35, 5, r'$t$ / s', r'$\theta$ / °C', [(wd_s, 'thick'), (cu_s, 'thick')], u=0.8, ymin=15,
              labels=[(25, 32.3, 'P', 'above'), (25, 22.6, 'Q', 'above')])))

# KSQ7 中：雪與冰
Q.append(sq(2,
    r'在寒冷地區，人們用鬆軟的雪塊砌成雪屋，而不是用堅硬的冰塊。',
    r'In cold regions, people build igloos from blocks of loose snow rather than from blocks of solid ice.',
    [P(2, 2, r'解釋為何鬆軟的雪是良好的隔熱物料。', r'Explain why loose snow is a good insulator.',
       r'雪內困住大量空氣（1）；空氣是熱的不良導體，而且被困住不能形成對流（1）。',
       r'Loose snow traps a lot of air (1); air is a poor conductor of heat, and trapped air cannot form convection currents (1).', '1+1'),
     P(1, 1, r'為何用堅硬的冰塊砌成的牆隔熱效果較差？', r'Why would walls of solid ice be a poorer insulator?',
       r'冰內困住的空氣很少，冰的導熱能力比困住空氣的雪好。', r'Solid ice traps very little air and conducts heat better than snow with trapped air.', '1A'),
     P(1, 1, r'雪屋內的溫度可以比屋外高。說明雪屋內的能量主要從何而來。', r'The inside of an igloo can be warmer than outside. State where the energy inside mainly comes from.',
       r'屋內的人體（及燈、爐等）。', r'The people inside (and any lamps or stoves).', '1A')]))

# KSQ8 中：煮食鍋
Q.append(sq(2,
    r'下圖顯示一個煮湯用的鍋。鍋底以銅製造，鍋身和鍋蓋以不銹鋼製造，手柄和蓋鈕以電木（一種塑膠）製造。',
    r'The figure shows a pot for cooking soup. The base is made of copper, the pot and lid are made of stainless steel, and the handle and lid knob are made of Bakelite (a kind of plastic).',
    [P(1, 1, r'為何鍋底用銅製造？', r'Why is the base made of copper?',
       r'銅是良導體，能把爐的能量迅速而均勻地傳到湯。', r'Copper is a good conductor and transfers energy from the stove to the soup quickly and evenly.', '1A'),
     P(1, 1, r'為何手柄用電木製造？', r'Why is the handle made of Bakelite?',
       r'電木是熱的不良導體，手柄不會很燙，避免燙傷。', r'Bakelite is a poor conductor of heat, so the handle does not become very hot and burns are avoided.', '1A'),
     P(2, 2, r'湯煮滾一段時間後，不銹鋼蓋和電木蓋鈕的溫度都約為 90 °C。一名學生觸摸兩者，哪一個感覺較燙？解釋你的答案。', r'After the soup has boiled for a while, the stainless steel lid and the Bakelite knob are both at about 90 °C. A student touches both. Which feels hotter? Explain your answer.',
       r'不銹鋼蓋（1）。兩者溫度相同，但鋼導熱較好，把能量傳到手的速率較高（1）。',
       r'The steel lid (1). They are at the same temperature, but steel conducts better and transfers energy to the hand at a higher rate (1).', '1+1')],
    **figs(fig_pan)))

# KSQ9 難：棒末端溫度數據
Q.append(sq(3,
    r'一名學生要比較銅、鋁、鋼和玻璃的導熱能力。他有四支長度和粗幼相同的棒、一個熱水槽及四個溫度感應器。',
    r'A student wants to compare how well copper, aluminium, steel and glass conduct heat. He has four rods of the same length and thickness, a hot water tank and four temperature sensors.',
    [P(3, 3, r'描述他應如何進行實驗。', r'Describe how he should carry out the experiment.',
       r'把四支棒的一端同時伸入熱水槽（伸入長度相同）（1）；把溫度感應器固定在每支棒的另一端（距離熱水相同處）（1）；記錄一段相同時間後（例如 5 分鐘）各感應器的讀數（或讀數上升一定度數所需的時間）（1）。',
       r'Put one end of each rod into the hot water at the same time (same length immersed) (1); fix a temperature sensor at the other end of each rod (same distance from the water) (1); record the readings after the same time (e.g. 5 min) (or the time for each reading to rise by a fixed amount) (1).', '1+1+1'),
     P(1, 1, r'結果如下表。寫出四種物料由最好至最差導體的次序。', r'The results are shown in the table. List the four materials from the best to the poorest conductor.',
       r'銅、鋁、鋼、玻璃', r'copper, aluminium, steel, glass', '1A'),
     P(2, 2, r'以粒子的角度解釋為何玻璃棒末端的溫度幾乎沒有上升。', r'Explain, in terms of particles, why the temperature at the end of the glass rod hardly rises.',
       r'玻璃沒有自由電子（1），只能靠粒子振動把能量逐一傳給鄰近粒子，傳遞得很慢（1）。',
       r'Glass has no free electrons (1); energy can only be passed on slowly by vibrating particles to their neighbours (1).', '1+1')],
    fig_zh=table([('物料', ['銅', '鋁', '鋼', '玻璃']), ('5 分鐘後末端溫度', ['46 °C', '39 °C', '28 °C', '23 °C'])], hw=3.4, cw=1.4),
    fig_en=table([('material', ['copper', 'aluminium', 'steel', 'glass']), ('end temperature after 5 min', ['46 °C', '39 °C', '28 °C', '23 °C'])], hw=4.6, cw=2.0)))

# KSQ10 難：濕手黏在冰凍金屬上
Q.append(sq(3,
    r'在嚴寒的天氣，戶外的金屬扶手和木扶手的溫度都是 −8 °C。一名學生用濕手握住金屬扶手時，手被黏住；但用濕手握住木扶手時卻沒有被黏住。',
    r'In very cold weather, an outdoor metal handrail and a wooden handrail are both at −8 °C. When a student grips the metal handrail with a wet hand, the hand sticks to it; but this does not happen with the wooden handrail.',
    [P(3, 3, r'解釋為何濕手會黏在金屬扶手上。', r'Explain why the wet hand sticks to the metal handrail.',
       r'金屬是良導體，把手上水分的能量迅速傳走（1）；金屬表面一直保持很低溫度（1）；水的溫度降至 0 °C 並結冰，把手和扶手黏在一起（1）。',
       r'Metal is a good conductor and conducts energy away from the water on the hand rapidly (1); the metal surface stays very cold (1); the water cools to 0 °C and freezes, sticking the hand to the rail (1).', '1+1+1'),
     P(1, 1, r'為何濕手不會黏在木扶手上？', r'Why does the wet hand not stick to the wooden handrail?',
       r'木是不良導體，表面很快被手暖和，水不會結冰。', r'Wood is a poor conductor; its surface is quickly warmed by the hand, so the water does not freeze.', '1A'),
     P(2, 2, r'戴上羊毛手套可避免黏手。解釋原因。', r'Wearing woollen gloves prevents sticking. Explain why.',
       r'羊毛困住空氣，空氣是不良導體（1），減少手經手套傳到金屬的能量，手保持溫暖／手上的水不會接觸金屬而結冰（1）。',
       r'Wool traps air, which is a poor conductor (1), reducing the energy conducted from the hand to the metal, so the hand stays warm / the moisture on the hand does not touch the metal and freeze (1).', '1+1')]))

# ---------- S（4）：易 1、中 2、難 1 ----------
E = 250 * 1800
Q.append(s(1, 2, 3, r'能量以 250 W 的速率經一扇窗傳導到室外。計算 30 分鐘內經窗傳導的能量。', r'Energy is conducted through a window to the outside at a rate of 250 W. Calculate the energy conducted through the window in 30 minutes.',
    r'$E=Pt=250\times(30\times60)$（1M）$=%s$ J（%s kJ）（1A）' % (g(E), kJ(E)), r'$E=Pt=250\times(30\times60)$ (1M) $=%s$ J (%s kJ) (1A)' % (g(E), kJ(E))))
NUM['KS1'] = (E, 450000)
tk = 270e3 / 1200
Q.append(s(2, 2, 3, r'能量以 1.2 kW 的速率經一個銅鍋底傳導到鍋內的湯。要傳導 270 kJ 能量需時多少分鐘？', r'Energy is conducted through the copper base of a pot to the soup at a rate of 1.2 kW. How many minutes does it take to conduct 270 kJ of energy?',
    r'$t=\dfrac{270\times10^{3}}{1200}$（1M）$=%s$ s $=%s$ 分鐘（1A）' % (g(tk), sf(tk / 60, 3)), r'$t=\dfrac{270\times10^{3}}{1200}$ (1M) $=%s$ s $=%s$ min (1A)' % (g(tk), sf(tk / 60, 3))))
NUM['KS2'] = (tk, 225)
rk = 6.48e6 / (3 * 3600)
Q.append(s(2, 2, 3, r'在 3.0 小時內，有 6.48 MJ 能量經一幅牆傳導到室外。計算能量經牆傳導的平均速率。', r'In 3.0 hours, 6.48 MJ of energy is conducted through a wall to the outside. Calculate the average rate at which energy is conducted through the wall.',
    r'$P=\dfrac{6.48\times10^{6}}{3.0\times3600}$（1M）$=%s$ W（1A）' % g(rk), r'$P=\dfrac{6.48\times10^{6}}{3.0\times3600}$ (1M) $=%s$ W (1A)' % g(rk)))
NUM['KS3'] = (rk, 600)
Es = 0.60 * 300 * 8 * 3600
Q.append(s(3, 3, 4, r'一扇單層玻璃窗以 300 W 的速率把能量傳導到室外。換上雙層玻璃窗（兩塊玻璃之間有一層空氣）後，傳導速率減少了 60%。計算換窗後每晚 8 小時可節省多少能量，答案以 MJ 表示。', r'A single-glazed window conducts energy to the outside at 300 W. After it is replaced by a double-glazed window (a layer of air between two panes), the rate is reduced by 60%. Calculate the energy saved in 8 hours each night, in MJ.',
    r'減少的速率 $=0.60\times300=180$ W（1M）；$E=180\times(8\times3600)$（1M）$=%s$ MJ（1A）' % sf(Es / 1e6, 3), r'Reduction in rate $=0.60\times300=180$ W (1M); $E=180\times(8\times3600)$ (1M) $=%s$ MJ (1A)' % sf(Es / 1e6, 3)))
NUM['KS4'] = (Es, 5184000)


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, (i, q[k])
            assert '@' not in q['why_zh'] + q['why_en'], i
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, i
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, i
    for k, (v, ref) in NUM.items():
        assert abs(v - ref) <= 1e-3 * abs(ref) + 1e-9, (k, v, ref)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('concept', 'MC'): 33, ('concept', 'SQ'): 20, ('concept', 'S'): 16,
                           ('cond', 'MC'): 17, ('cond', 'SQ'): 10, ('cond', 'S'): 4}), cnt
    assert len(Q) == 100
    dd = Counter(q['diff'] for q in Q)
    assert 27 <= dd[1] <= 33 and 46 <= dd[2] <= 54 and 17 <= dd[3] <= 23, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 4, ans
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(dd.items())), ans=dict(sorted(ans.items())), figs=nf, sq_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
