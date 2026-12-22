# A4 新題 批次 A4-b6：蒸發與沸騰（evap）＋ 物態改變的應用（app）
# 焦點：以蒸發與沸騰、蒸發致冷的解釋為主，配合生活情境。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'evap': {'zh': '蒸發與沸騰', 'en': 'Evaporation and boiling'},
    'app': {'zh': '物態改變的應用', 'en': 'Applications of change of state'},
}
T = 'evap'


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
    """科學記數（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = float(sf(x / 10 ** e, n))
    if m >= 10:
        e += 1
        m = float(sf(x / 10 ** e, n))
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def E(x, n=3):
    """數值：|x|>=1e4 或 <1e-2 用科學記數，否則用一般寫法（含 $）。"""
    if abs(x) >= 1e4 or abs(x) < 1e-2:
        return '$' + sci(x, n) + '$'
    return sf(x, n)


C_W = 4200
LF = 3.34e5
LV = 2.26e6      # 100 °C
LVR = 2.4e6      # 室溫／體溫

GV_Z = r'水在 100 °C 時的汽化比潛熱 $=2.26\times10^{6}$ J kg$^{-1}$'
GV_E = r'specific latent heat of vaporization of water at 100 °C $=2.26\times10^{6}$ J kg$^{-1}$'
GR_Z = r'水在室溫下的汽化比潛熱 $=2.4\times10^{6}$ J kg$^{-1}$'
GR_E = r'specific latent heat of vaporization of water at room temperature $=2.4\times10^{6}$ J kg$^{-1}$'
GB_Z = r'汗水在體溫下的汽化比潛熱 $=2.4\times10^{6}$ J kg$^{-1}$'
GB_E = r'specific latent heat of vaporization of sweat at body temperature $=2.4\times10^{6}$ J kg$^{-1}$'
GC_Z = r'水的比熱容量 $=4200$ J kg$^{-1}$ °C$^{-1}$'
GC_E = r'specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$'
GF_Z = r'冰的熔解比潛熱 $=3.34\times10^{5}$ J kg$^{-1}$'
GF_E = r'specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$'


def given(*ks):
    z = '已知：' + '；'.join(k[0] for k in ks) + '。'
    e = 'Given: ' + '; '.join(k[1] for k in ks) + '.'
    return z, e


GV = (GV_Z, GV_E)
GR = (GR_Z, GR_E)
GB = (GB_Z, GB_E)
GC = (GC_Z, GC_E)
GF = (GF_Z, GF_E)

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARW = r'-{Stealth[length=1.8mm]}'


def wavy_up(x, y, h=0.6):
    """向上的波浪箭咀（表示蒸氣離開）。"""
    return (r'\draw[%s,decorate,decoration={snake,amplitude=0.6mm,segment length=2.2mm,post length=1.5mm}] (%.3f,%.3f) -- (%.3f,%.3f);'
            % (ARW, x, y, x, y + h))


def table(rows, cw=1.3, hw=2.8, rh=0.6):
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r_ in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r_ * rh, W, -r_ * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def graph(xlab, ylab, x0, x1, nx, xt, y0, y1, ny, yt, curves=(), cell=0.5, extra=''):
    """方格紙線圖（正方形格）。curves：[(點列, 樣式)]。extra 用 X()/Y() 前已換算的坐標。"""
    X = lambda v: (v - x0) / (x1 - x0) * nx * cell
    Y = lambda v: (v - y0) / (y1 - y0) * ny * cell
    W, H = nx * cell, ny * cell
    b = PIC + r'\draw[gray!45,very thin,step=%.3f] (0,0) grid (%.3f,%.3f);' % (cell, W, H)
    b += r'\draw[->] (0,0) -- (%.3f,0); \draw[->] (0,0) -- (0,%.3f);' % (W + 0.4, H + 0.4)
    for v, t in xt:
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,font=\footnotesize] {%s};' % (X(v), t)
    for v, t in yt:
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,font=\footnotesize] {%s};' % (Y(v), t)
    b += r'\node[below] at (%.3f,-0.45) {%s};' % (W / 2, xlab)
    b += r'\node[above right] at (0,%.3f) {%s};' % (H + 0.4, ylab)
    for p, sty in curves:
        b += r'\draw[%s] ' % sty + ' -- '.join('(%.3f,%.3f)' % (X(u), Y(v)) for u, v in p) + ';'
    b += extra
    return b + END, X, Y


def fig_wetdry(L, readings=None):
    """兩支溫度計 X（乾）及 Y（玻璃泡包着濕布，布下端浸在水中）。"""
    t = {'zh': ('濕布', '水'), 'en': ('wet cloth', 'water')}[L]
    b = PIC
    b += r'\draw[thick] (0.2,4.75) -- (3.4,4.75);'
    b += r'\draw (0.8,4.75) -- (0.8,4.35) (2.6,4.75) -- (2.6,4.35);'
    b += thermometer(0.8, 1.2, length=3.1, level=0.62)
    b += thermometer(2.6, 1.2, length=3.1, level=0.42)
    b += r'\node[left] at (0.68,3.6) {X}; \node[left] at (2.48,3.6) {Y};'
    b += r'\fill[gray!40] (2.6,1.2) ellipse (0.26 and 0.36); \draw (2.6,1.2) ellipse (0.26 and 0.36);'
    b += r'\draw[line width=2.2pt,gray!55] (2.6,0.86) .. controls (2.6,0.6) and (2.55,0.45) .. (2.55,-0.1);'
    b += r'\draw[thick] (2.15,0.3) -- (2.15,-0.55) -- (3.05,-0.55) -- (3.05,0.3);'
    b += r'\fill[gray!15] (2.17,-0.53) rectangle (3.03,0.0); \draw (2.17,0.0) -- (3.03,0.0);'
    b += r'\draw (2.86,1.25) -- (3.5,1.6) node[right] {%s};' % t[0]
    b += r'\draw (2.95,-0.3) -- (3.5,-0.3) node[right] {%s};' % t[1]
    if readings:
        b += r'\node[below] at (0.8,0.95) {%s}; ' % readings[0]
    return b + END


def fig_boil(L):
    """P：電熱板上沸騰中的水（有氣泡、溫度計）；Q：室溫下放在桌上的水。"""
    t = {'zh': ('電熱板', '桌面'), 'en': ('hot plate', 'bench')}[L]
    b = PIC
    b += r'\draw[thick] (0,2.4) -- (0,0) -- (2.2,0) -- (2.2,2.4);'
    b += r'\fill[gray!15] (0.03,0.03) rectangle (2.17,1.8); \draw (0.03,1.8) -- (2.17,1.8);'
    for (x, y, r) in [(0.4, 0.3, 0.07), (0.55, 0.8, 0.09), (0.35, 1.35, 0.11), (0.9, 0.5, 0.08), (1.0, 1.1, 0.1),
                      (1.25, 0.25, 0.06), (1.85, 0.4, 0.08), (1.95, 1.0, 0.1), (1.85, 1.5, 0.12)]:
        b += r'\draw[fill=white] (%.2f,%.2f) circle (%.2f);' % (x, y, r)
    b += thermometer(1.45, 0.45, length=2.75, level=0.7)
    b += r'\draw[thick] (-0.3,0) rectangle (2.5,-0.35); \node[below] at (1.1,-0.35) {%s};' % t[0]
    b += r'\node[above] at (0.55,2.4) {P};'
    b += r'\draw[thick] (3.6,2.4) -- (3.6,0) -- (5.8,0) -- (5.8,2.4);'
    b += r'\fill[gray!15] (3.63,0.03) rectangle (5.77,1.6); \draw (3.63,1.6) -- (5.77,1.6);'
    b += r'\draw[thick] (3.2,0) -- (6.2,0); \node[below] at (4.7,-0.05) {%s};' % t[1]
    b += r'\node[above] at (4.7,2.4) {Q};'
    for x in (4.1, 4.7, 5.3):
        b += wavy_up(x, 1.68, 0.6)
    return b + END


def fig_pot(L):
    t = {'zh': ('瓦缸（缸壁有微細小孔）', '滲到外壁的水', '水蒸氣', '食水'),
         'en': ('clay pot (tiny pores in the wall)', 'water seeping to the outside', 'water vapour', 'drinking water')}[L]
    b = PIC
    b += (r'\draw[thick] (0.9,0) -- (2.5,0) .. controls (3.5,0.5) and (3.6,2.2) .. (2.4,2.7) -- (2.4,3.0) '
          r'(0.9,0) .. controls (-0.1,0.5) and (-0.2,2.2) .. (1.0,2.7) -- (1.0,3.0);')
    b += r'\fill[gray!12] (0.95,0.06) -- (2.45,0.06) .. controls (3.35,0.55) and (3.45,1.7) .. (3.1,2.0) -- (0.3,2.0) .. controls (-0.05,1.7) and (0.05,0.55) .. (0.95,0.06);'
    b += r'\draw (0.3,2.0) -- (3.1,2.0);'
    b += r'\node at (1.7,1.0) {%s};' % t[3]
    for (x, y) in [(3.25, 0.6), (3.38, 1.1), (3.4, 1.6), (3.3, 2.05), (0.15, 0.6), (0.02, 1.1), (0.0, 1.6), (0.1, 2.05)]:
        b += r'\fill (%.2f,%.2f) circle (0.045);' % (x, y)
    b += wavy_up(3.55, 1.3, 0.55) + wavy_up(-0.15, 1.3, 0.55)
    b += r'\node[left] at (-0.3,1.6) {%s};' % t[2]
    b += r'\draw (3.38,1.1) -- (4.1,0.7) node[right] {%s};' % t[1]
    b += r'\draw (2.4,2.85) -- (3.0,3.3) node[right] {%s};' % t[0]
    return b + END


def fig_ether(L):
    t = {'zh': ('吹入空氣', '乙醚', '薄薄一層水', '木塊'),
         'en': ('air blown in', 'ether', 'thin layer of water', 'wooden block')}[L]
    b = PIC
    b += r'\fill[gray!30] (0,0) rectangle (3.6,0.6); \draw (0,0) rectangle (3.6,0.6);'
    b += r'\node at (1.8,0.28) {%s};' % t[3]
    b += r'\fill[gray!70] (1.05,0.6) rectangle (2.55,0.68);'
    b += r'\draw[thick] (1.1,2.3) -- (1.1,0.68) -- (2.5,0.68) -- (2.5,2.3);'
    b += r'\fill[gray!10] (1.13,0.71) rectangle (2.47,1.7); \draw (1.13,1.7) -- (2.47,1.7);'
    b += r'\draw[thick] (-0.6,2.9) -- (1.5,2.9) -- (1.5,0.85); \draw[thick] (-0.6,2.75) -- (1.38,2.75) -- (1.38,0.85);'
    b += r'\draw[%s] (-1.4,2.82) -- (-0.7,2.82);' % ARW
    b += r'\node[above] at (-0.6,2.95) {%s};' % t[0]
    for (x, y) in [(1.55, 0.95), (1.7, 1.2), (1.6, 1.45), (1.8, 1.05)]:
        b += r'\draw (%.2f,%.2f) circle (0.05);' % (x, y)
    b += r'\draw (2.3,1.3) -- (3.2,1.6) node[right] {%s};' % t[1]
    b += r'\draw (2.4,0.64) -- (3.2,1.0) node[right] {%s};' % t[2]
    return b + END


def fig_syringe(L):
    t = {'zh': ('拉出活塞', '約 60 °C 的水', '針嘴已封閉'), 'en': ('pull the plunger', 'water at about 60 °C', 'nozzle sealed')}[L]
    b = PIC
    b += r'\draw[thick] (0,0) rectangle (4.2,0.9);'
    b += r'\draw[thick] (4.2,0.3) -- (4.7,0.35) -- (4.7,0.55) -- (4.2,0.6);'
    b += r'\fill (4.7,0.3) rectangle (4.85,0.6);'
    b += r'\fill[gray!15] (2.2,0.03) rectangle (4.17,0.87);'
    for (x, y, r) in [(2.6, 0.3, 0.08), (3.0, 0.6, 0.1), (3.5, 0.35, 0.07), (3.9, 0.62, 0.09), (2.45, 0.68, 0.06)]:
        b += r'\draw[fill=white] (%.2f,%.2f) circle (%.2f);' % (x, y, r)
    b += r'\fill (1.0,0.03) rectangle (1.18,0.87);'
    b += r'\draw[thick] (1.0,0.45) -- (-0.8,0.45); \draw[thick] (-0.8,0.05) -- (-0.8,0.85);'
    b += r'\draw[%s] (-1.0,1.25) -- (-2.0,1.25) node[left] {%s};' % (ARW, t[0])
    b += r'\draw (3.2,0.87) -- (3.4,1.4) node[above] {%s};' % t[1]
    b += r'\draw (4.78,0.3) -- (5.1,-0.2) node[below] {%s};' % t[2]
    return b + END


def fig_can(L):
    t = {'zh': ('5 °C 的汽水', '小水點'), 'en': ('soft drink at 5 °C', 'droplets')}[L]
    b = PIC
    b += r'\draw[thick] (0,0.15) -- (0,2.85); \draw[thick] (1.6,0.15) -- (1.6,2.85);'
    b += r'\draw[thick] (0,2.85) arc[start angle=180,end angle=0,x radius=0.8,y radius=0.15];'
    b += r'\draw[thick] (0,2.85) arc[start angle=180,end angle=360,x radius=0.8,y radius=0.15];'
    b += r'\draw[thick] (0,0.15) arc[start angle=180,end angle=360,x radius=0.8,y radius=0.15];'
    b += r'\draw (0.55,2.88) rectangle (1.05,2.98);'
    for (x, y) in [(0.25, 2.3), (0.7, 2.05), (1.3, 2.4), (0.4, 1.6), (1.1, 1.75), (0.8, 1.2), (0.25, 0.9),
                   (1.35, 1.05), (0.6, 0.55), (1.15, 0.45), (0.95, 2.6), (0.45, 2.65)]:
        b += r'\draw[fill=gray!25] (%.2f,%.2f) circle (0.06);' % (x, y)
    b += r'\draw (1.35,1.05) -- (2.3,1.6) node[right] {%s};' % t[1]
    b += r'\node[below] at (0.8,-0.05) {%s};' % t[0]
    return b + END


def fig_cooker(L):
    t = {'zh': ('壓力閥', '密封膠圈', '食物', '水', '鍋蓋'),
         'en': ('pressure valve', 'rubber seal', 'food', 'water', 'lid')}[L]
    b = PIC
    b += r'\draw[thick] (0,2.2) -- (0,0) -- (3.6,0) -- (3.6,2.2);'
    b += r'\fill[gray!30] (-0.1,2.25) rectangle (3.7,2.5); \draw (-0.1,2.25) rectangle (3.7,2.5);'
    b += r'\fill (-0.1,2.2) rectangle (0.1,2.25) (3.5,2.2) rectangle (3.7,2.25);'
    b += r'\draw[thick] (3.7,2.38) -- (4.6,2.38) (3.6,1.8) -- (4.4,1.8);'
    b += r'\draw (1.65,2.5) rectangle (1.95,2.75); \fill[gray!60] (1.5,2.75) rectangle (2.1,3.0); \draw (1.5,2.75) rectangle (2.1,3.0);'
    b += r'\fill[gray!15] (0.03,0.03) rectangle (3.57,0.8); \draw (0.03,0.8) -- (3.57,0.8);'
    b += r'\draw (0.6,0.8) -- (0.6,1.0) (3.0,0.8) -- (3.0,1.0); \draw[thick] (0.4,1.0) -- (3.2,1.0);'
    b += r'\draw (0.9,1.0) rectangle (2.7,1.6); \node at (1.8,1.3) {%s};' % t[2]
    b += r'\node at (2.6,0.4) {%s};' % t[3]
    b += r'\draw (2.1,2.88) -- (2.8,3.3) node[right] {%s};' % t[0]
    b += r'\draw (0.0,2.22) -- (-0.6,1.7) node[left] {%s};' % t[1]
    b += r'\draw (0.6,2.45) -- (0.2,3.1) node[above] {%s};' % t[4]
    return b + END


def fig_fridge(L):
    t = {'zh': ('冷凍格', '壓縮機'), 'en': ('freezer', 'compressor')}[L]
    b = PIC
    b += r'\draw[thick] (0,0) rectangle (2.6,4.4); \draw (0,3.05) -- (2.6,3.05);'
    b += r'\node[font=\footnotesize] at (1.3,4.2) {%s};' % t[0]
    zz = ' -- '.join('(%.2f,%.2f)' % ((2.25 if i % 2 == 0 else 0.35), 3.95 - 0.175 * i) for i in range(5))
    b += r'\draw[line width=1.1pt] %s;' % zz
    b += r'\draw[line width=1.1pt] (2.25,3.95) -- (3.15,3.95) -- (3.15,3.85);'
    b += r'\draw[line width=1.1pt] (2.25,3.25) -- (2.45,3.25) -- (2.45,0.35) -- (2.8,0.35);'
    zq = ' -- '.join('(%.2f,%.2f)' % ((3.15 if i in (0, 9) else (2.92 if i % 2 else 3.38)), 3.85 - i * (2.9 / 9)) for i in range(10))
    b += r'\draw[line width=1.1pt] %s -- (3.15,0.6);' % zq
    b += r'\draw[thick,fill=gray!30] (2.8,0.05) rectangle (3.6,0.6);'
    b += r'\draw (-0.35,3.6) -- (0.33,3.6); \node[left] at (-0.35,3.6) {P};'
    b += r'\node[right] at (3.45,2.4) {Q}; \node[below] at (3.2,0.05) {R};'
    b += r'\draw (3.6,0.3) -- (4.0,0.0) node[right] {%s};' % t[1]
    return b + END


def fig_cooler(L):
    t = {'zh': ('熱而乾的\\\\空氣', '較涼的\\\\空氣', '濕墊', '風扇', '水箱', '水泵'),
         'en': ('hot dry\\\\air', 'cooler\\\\air', 'wet pad', 'fan', 'water tank', 'pump')}[L]
    b = PIC
    b += r'\draw[thick] (0,0) rectangle (4.4,2.4);'
    b += r'\fill[gray!35] (0.25,0.55) rectangle (0.7,2.05); \draw (0.25,0.55) rectangle (0.7,2.05);'
    for i in range(6):
        y = 0.65 + i * 0.25
        b += r'\draw[white,thick] (0.3,%.2f) -- (0.65,%.2f);' % (y, y + 0.12)
    b += r'\fill[gray!12] (0.05,0.05) rectangle (4.35,0.4); \draw (0.05,0.4) -- (4.35,0.4);'
    b += r'\draw (1.0,0.25) rectangle (1.3,0.55); \draw (1.15,0.55) -- (1.15,2.2) -- (0.48,2.2) -- (0.48,2.05);'
    b += r'\draw (3.2,1.3) circle (0.6); \fill (3.2,1.3) circle (0.06);'
    for a in (90, 210, 330):
        b += r'\draw[fill=gray!50] (3.2,1.3) -- ++(%d:0.5) arc[start angle=%d,end angle=%d,radius=0.5] -- cycle;' % (a, a, a + 40)
    b += r'\draw[%s,thick] (-1.8,1.3) -- (0.1,1.3);' % ARW
    b += r'\draw[%s,thick] (4.4,1.3) -- (6.2,1.3);' % ARW
    b += r'\node[above,align=center] at (-0.95,1.35) {%s};' % t[0]
    b += r'\node[above,align=center] at (5.3,1.35) {%s};' % t[1]
    b += r'\draw (0.48,1.6) -- (1.6,1.95) node[right] {%s};' % t[2]
    b += r'\node[above,inner sep=1pt] at (3.2,1.9) {%s};' % t[3]
    b += r'\draw (3.8,0.2) -- (4.7,-0.3) node[right] {%s};' % t[4]
    b += r'\draw (1.3,0.4) -- (1.9,0.8) node[right] {%s};' % t[5]
    return b + END


def fig_dishcup(L):
    t = {'zh': ('闊而淺的碟', '窄而深的杯'), 'en': ('wide shallow dish', 'narrow deep cup')}[L]
    b = PIC
    b += r'\draw[thick] (0,0.6) -- (0,0) -- (3.2,0) -- (3.2,0.6);'
    b += r'\fill[gray!15] (0.03,0.03) rectangle (3.17,0.35); \draw (0.03,0.35) -- (3.17,0.35);'
    b += r'\node[below] at (1.6,-0.05) {X：%s};' % t[0]
    b += r'\draw[thick] (4.4,2.6) -- (4.4,0) -- (5.2,0) -- (5.2,2.6);'
    b += r'\fill[gray!15] (4.43,0.03) rectangle (5.17,1.9); \draw (4.43,1.9) -- (5.17,1.9);'
    b += r'\node[below] at (4.8,-0.05) {Y：%s};' % t[1]
    b += r'\draw[thick] (-0.4,0) -- (5.8,0);'
    return b + END


def fig_bottles(L):
    t = {'zh': ('沒有蓋', '蓋上瓶蓋'), 'en': ('uncovered', 'capped')}[L]
    b = PIC

    def bottle(x0, cap):
        s = (r'\draw[thick] (%.2f,2.8) -- (%.2f,2.4) -- (%.2f,2.0) -- (%.2f,0) -- (%.2f,0) -- (%.2f,2.0) -- (%.2f,2.4) -- (%.2f,2.8);'
             % (x0 + 0.4, x0 + 0.4, x0, x0, x0 + 1.2, x0 + 1.2, x0 + 0.8, x0 + 0.8))
        s += r'\fill[gray!15] (%.2f,0.03) rectangle (%.2f,1.2); \draw (%.2f,1.2) -- (%.2f,1.2);' % (x0 + 0.03, x0 + 1.17, x0 + 0.03, x0 + 1.17)
        if cap:
            s += r'\fill (%.2f,2.8) rectangle (%.2f,3.05);' % (x0 + 0.33, x0 + 0.87)
        return s
    b += bottle(0, False) + bottle(3.2, True)
    b += r'\node[below] at (0.6,-0.05) {P（%s）};' % t[0] if L == 'zh' else r'\node[below] at (0.6,-0.05) {P (%s)};' % t[0]
    b += r'\node[below] at (3.8,-0.05) {Q（%s）};' % t[1] if L == 'zh' else r'\node[below] at (3.8,-0.05) {Q (%s)};' % t[1]
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# 酒精溫度計線圖
def alc_curve(tmin, th0=25.0, t_min=40, tau=18, T1=160):
    pts = []
    for i in range(0, T1 + 1, 4):
        if i <= t_min:
            f = (1 - math.exp(-i / 12)) / (1 - math.exp(-t_min / 12))
            v = th0 - (th0 - tmin) * f
        else:
            v = th0 - (th0 - tmin) * math.exp(-(i - t_min) / tau)
        pts.append((i, v))
    return pts


def fig_alc(L, tmin, extra_curve=None):
    xl = {'zh': '時間 $t$ / s', 'en': 'time $t$ / s'}[L]
    yl = {'zh': '讀數 $\\theta$ / °C', 'en': 'reading $\\theta$ / °C'}[L]
    cur = [(alc_curve(tmin), 'thick')]
    if extra_curve:
        cur.append(extra_curve)
    g, _, _ = graph(xl, yl, 0, 160, 16, [(i * 20, str(i * 20)) for i in range(9)], 0, 30, 12,
                    [(i * 5, str(i * 5)) for i in range(7)], curves=cur, cell=0.4)
    return g


# ---------------- 題目 helper ----------------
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
# 蒸發與沸騰（evap）MC 33
# =====================================================================
T = 'evap'

# E1 易
Q.append(mc(1,
    r'一杯水放在室溫的桌上，水慢慢蒸發。蒸發在水的哪個部分發生？',
    r'A cup of water is left on a table at room temperature and the water slowly evaporates. In which part of the water does evaporation take place?',
    ('只在水面', 'only at the water surface'),
    [('在整杯水之內', 'throughout the whole cup of water'), ('只在杯底', 'only at the bottom of the cup'),
     ('只在水接觸杯壁的地方', 'only where the water touches the wall of the cup')], 'B',
    r'蒸發是液面附近動能較大的分子逃離液面的過程，只在液面發生。在液體內部形成蒸氣（氣泡）的是沸騰。',
    r'Evaporation is the escape of the more energetic molecules near the surface, so it occurs only at the surface. Vapour forming inside the liquid (as bubbles) is boiling.'))

# E2 易
Q.append(mc(1,
    r'一名學生要在室內晾乾一件濕恤衫。下列哪一種做法最能令恤衫較快乾？',
    r'A student wants to dry a wet T-shirt indoors. Which of the following is the best way to make it dry faster?',
    ('把恤衫攤開，掛在開了風扇的地方', 'Spread the T-shirt out and hang it where a fan is blowing'),
    [('把恤衫摺好放在桌上', 'Fold the T-shirt and put it on a table'),
     ('把恤衫掛在剛洗完澡、很潮濕的浴室內', 'Hang the T-shirt in a very humid bathroom just after a shower'),
     ('把恤衫捲成一團，放在窗邊', 'Roll the T-shirt up into a ball and put it by the window')], 'D',
    r'攤開可增加水的表面面積，風扇可把衣服附近的水蒸氣吹走，兩者都令蒸發加快。摺起或捲起會減少外露面積；潮濕的空氣令蒸發減慢。',
    r'Spreading it out increases the exposed surface area and the fan carries away the water vapour near the shirt; both speed up evaporation. Folding or rolling reduces the exposed area; humid air slows evaporation down.'))

# E3 易
Q.append(mc(1,
    r'一鍋水在爐上沸騰。下列哪一項是沸騰才有、而蒸發沒有的特徵？',
    r'A pot of water is boiling on a stove. Which of the following is a feature of boiling but NOT of evaporation?',
    ('水的內部形成氣泡，氣泡升上水面', 'Bubbles form inside the water and rise to the surface'),
    [('水分子由水面逃逸', 'Water molecules escape from the water surface'),
     ('水由液態變成氣態', 'Water changes from liquid to gas'),
     ('過程中水要吸收能量', 'The water absorbs energy during the process')], 'A',
    r'沸騰時整個液體內部都形成蒸氣泡。B、C、D 在蒸發時也會發生：分子由液面逃逸、液態變成氣態、要吸收潛熱。',
    r'During boiling, bubbles of vapour form throughout the liquid. B, C and D also happen in evaporation: molecules escape from the surface, liquid becomes gas and latent heat is absorbed.'))

# E4 易
Q.append(mc(1,
    r'根據分子運動論，一碟水蒸發時，哪些水分子最有可能離開水面？',
    r'According to the kinetic theory, when a dish of water evaporates, which water molecules are most likely to leave the water surface?',
    ('在水面附近、動能較大而且向上運動的分子', 'molecules near the surface that have larger kinetic energies and are moving upwards'),
    [('在碟底附近、動能較小的分子', 'molecules near the bottom of the dish that have smaller kinetic energies'),
     ('在水中央、動能最大的分子', 'the most energetic molecules in the middle of the water'),
     ('所有在水面的分子，不論動能大小', 'all molecules at the surface, whatever their kinetic energies')], 'C',
    r'分子要克服其他分子的吸引力才能離開液面，所以只有在液面附近、動能足夠大並向外運動的分子才能逃逸。在水中央的分子即使動能大，也會被周圍分子撞回。',
    r'A molecule must overcome the attraction of the other molecules to leave, so only molecules near the surface with enough kinetic energy and moving outwards can escape. Molecules in the middle of the water are knocked back by neighbours even if they are energetic.'))

# E5 中 statements
Q.append(mc(2,
    r'一碟酒精放在一個隔熱容器內蒸發，酒精沒有從外界吸收熱量。下列哪些敘述正確？\par (1) 留在碟中的酒精分子的平均動能減少。\par (2) 碟中酒精的溫度下降。\par (3) 留在碟中的酒精分子的平均間距增大。',
    r'A dish of alcohol evaporates inside a heat-insulated container, so the alcohol gains no heat from outside. Which of the following statements are correct?\par (1) The average kinetic energy of the alcohol molecules left in the dish decreases.\par (2) The temperature of the alcohol in the dish falls.\par (3) The average separation of the alcohol molecules left in the dish increases.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'動能較大的分子離開，餘下分子的平均動能減少 (1)，所以溫度下降 (2)。留下的仍是液體，分子平均間距基本不變，(3) 錯。',
    r'The more energetic molecules leave, so the average kinetic energy of those left decreases (1) and the temperature falls (2). What remains is still a liquid, so the average separation is practically unchanged; (3) is wrong.'))

# E6 易
Q.append(mc(1,
    r'在一個有風的日子，一名學生洗手後沒有把手抹乾，覺得雙手很冷。主要原因是',
    r'On a windy day a student washes his hands and does not dry them. His hands feel very cold. This is mainly because',
    ('手上的水蒸發時，從手吸收能量', 'the water on his hands absorbs energy from his hands as it evaporates'),
    [('風令手上的水結冰', 'the wind makes the water on his hands freeze'),
     ('手上的水凝結時放出能量', 'the water on his hands gives out energy as it condenses'),
     ('手上的水的比熱容量很小', 'the water on his hands has a very small specific heat capacity')], 'A',
    r'水蒸發時要吸收汽化潛熱，能量來自雙手，所以手變冷；風把水蒸氣吹走，令蒸發加快。水不會在室溫結冰；凝結是放熱，與「冷」無關；水的比熱容量其實很大。',
    r'Evaporating water needs latent heat of vaporization, taken from the hands, so they become cold; the wind removes the water vapour and speeds up evaporation. Water does not freeze at room temperature; condensation gives out heat; water actually has a large specific heat capacity.'))

# E7 中 fig
Q.append(mc(2,
    r'兩支相同的溫度計 X 和 Y 掛在同一房間內。Y 的玻璃泡包着一塊濕布，濕布的下端浸在一小杯水中，如圖所示。過了一段時間後，下列哪一項正確？',
    r'Two identical thermometers X and Y hang in the same room. The bulb of Y is wrapped in a wet cloth whose lower end dips into a small cup of water, as shown. After some time, which of the following is correct?',
    ('Y 的讀數低於 X，因為濕布上的水蒸發，從 Y 的玻璃泡吸收能量', 'Y reads lower than X because the water on the cloth evaporates and absorbs energy from the bulb of Y'),
    [('兩者讀數相同，因為兩者都在同一房間', 'Both read the same because they are in the same room'),
     ('Y 的讀數高於 X，因為水的比熱容量大', 'Y reads higher than X because water has a large specific heat capacity'),
     ('Y 的讀數低於 X，因為布是熱的不良導體', 'Y reads lower than X because cloth is a poor conductor of heat')], 'D',
    r'濕布上的水不斷蒸發，從玻璃泡吸收汽化潛熱，所以 Y 的讀數低於室溫（X 的讀數）。布是不良導體只會令讀數改變得較慢，不會令最終讀數較低；比熱容量不影響最終讀數。',
    r'Water on the cloth keeps evaporating and takes latent heat from the bulb, so Y reads below room temperature (the reading of X). A poor conductor only slows down the change, it does not make the final reading lower; specific heat capacity does not affect the final reading.',
    **figs(fig_wetdry)))

# E8 中
Q.append(mc(2,
    r'一支乾溫度計和一支玻璃泡包着濕布的「濕溫度計」並排放在室外。在下列哪一種情況下，兩支溫度計的讀數相差最小？',
    r'A dry thermometer and a "wet thermometer" (its bulb wrapped in a wet cloth) are placed side by side outdoors. In which of the following situations is the difference between their readings smallest?',
    ('空氣十分潮濕而且沒有風', 'The air is very humid and there is no wind'),
    [('空氣十分乾燥而且有風', 'The air is very dry and it is windy'),
     ('空氣十分乾燥但沒有風', 'The air is very dry but there is no wind'),
     ('空氣十分潮濕但有風', 'The air is very humid but it is windy')], 'C',
    r'兩者讀數之差來自濕布上的水蒸發致冷。空氣潮濕而無風時蒸發最慢，致冷效果最小，讀數相差最小。乾燥或有風都會令蒸發加快，相差增大。',
    r'The difference is due to cooling by evaporation from the wet cloth. Evaporation is slowest when the air is humid and still, so the cooling and the difference are smallest. Dry air or wind speeds up evaporation and increases the difference.'))

# E9 中
Q.append(mc(2,
    r'護士在病人手臂上塗上一些酒精消毒。酒精與手臂上的水溫度相同，但病人覺得酒精比水冷得多。最主要的原因是',
    r'A nurse rubs some alcohol on a patient\'s arm to disinfect it. The alcohol is at the same temperature as some water on the arm, but the patient feels that the alcohol is much colder. The main reason is that',
    ('酒精蒸發得比水快得多，在短時間內從皮膚吸收較多能量', 'alcohol evaporates much faster than water, so it absorbs more energy from the skin in a short time'),
    [('酒精的汽化比潛熱比水大', 'alcohol has a larger specific latent heat of vaporization than water'),
     ('酒精的比熱容量比水大', 'alcohol has a larger specific heat capacity than water'),
     ('酒精的沸點比水高', 'alcohol has a higher boiling point than water')], 'A',
    r'酒精分子間的吸引力較弱，在室溫下蒸發得很快，每秒從皮膚吸收的潛熱較多，所以感覺較冷。其實酒精的汽化比潛熱比水小（B 錯）；比熱容量不是原因；酒精的沸點（約 78 °C）比水低（D 錯）。',
    r'The attraction between alcohol molecules is weaker, so it evaporates quickly at room temperature and absorbs more latent heat from the skin per second. In fact its specific latent heat of vaporization is smaller than that of water (B wrong); specific heat capacity is not the reason; its boiling point (about 78 °C) is lower than that of water (D wrong).'))
Q[-1]['en'] = Q[-1]['en'].replace("\\'", "'")

# E10 中
Q.append(mc(2,
    r'一名學生在鍋中加熱一些水。水溫只有 60 °C 時，他已看見水面有白霧升起。白霧是水蒸氣離開水面後遇冷凝結成的小水點。下列哪一項正確描述水溫 60 °C 時水面發生的過程？',
    r'A student heats some water in a pot. When the water is only at 60 °C, he already sees white mist rising from the surface. The mist consists of tiny droplets formed when water vapour leaving the surface condenses in the cooler air. Which of the following correctly describes the process at the water surface at 60 °C?',
    ('這是蒸發：水在低於沸點的溫度也可在水面變成水蒸氣', 'It is evaporation: water can change into water vapour at its surface below the boiling point'),
    [('這是沸騰：水已開始變成水蒸氣', 'It is boiling: the water has started to change into water vapour'),
     ('這是凝固：水面的水變成固態', 'It is freezing: the water at the surface becomes solid'),
     ('這是昇華：水直接由固態變成氣態', 'It is sublimation: water changes directly from solid to gas')], 'B',
    r'在 60 °C 時水面的水分子已可逃逸，這是蒸發；沸騰要到沸點（標準大氣壓下 100 °C）才在整個液體內發生。白霧則是水蒸氣凝結的結果。',
    r'At 60 °C molecules can already escape from the surface; this is evaporation. Boiling happens throughout the liquid only at the boiling point (100 °C at standard atmospheric pressure). The mist is the result of condensation of the vapour.'))

# E11 難
Q.append(mc(3,
    r'把一燒杯乙醚放在 25 °C 的房間內。乙醚的溫度下降至低於室溫，降至某一溫度後便保持不變，而乙醚仍在蒸發。為甚麼乙醚的溫度最後保持不變？',
    r'A beaker of ether is left in a room at 25 °C. The temperature of the ether falls below room temperature and then stays constant at a certain value while the ether is still evaporating. Why does the temperature of the ether finally stay constant?',
    ('乙醚從周圍吸收熱量的速率，等於它因蒸發而失去能量的速率', 'The rate at which the ether gains heat from the surroundings equals the rate at which it loses energy by evaporation'),
    [('乙醚已停止蒸發', 'The ether has stopped evaporating'),
     ('乙醚的溫度已降至它的熔點', 'The temperature of the ether has fallen to its melting point'),
     ('乙醚的溫度已降至它的沸點', 'The temperature of the ether has fallen to its boiling point')], 'C',
    r'乙醚溫度低於室溫後，熱量由房間流入乙醚；溫度愈低，流入得愈快。當流入速率等於蒸發帶走能量的速率時，溫度保持不變。題目指出乙醚仍在蒸發（A 錯）；溫度不變並非因為到達熔點或沸點（乙醚的沸點高於這個溫度）。',
    r'Once the ether is below room temperature, heat flows in from the room, and the colder it is the faster the heat flows in. When this rate equals the rate of energy loss by evaporation, the temperature stays constant. The ether is still evaporating (A wrong); it has not reached its melting point or boiling point (its boiling point is higher than this temperature).'))

# E12 中 graph
fz = fig_alc('zh', 16)
fe = fig_alc('en', 16)
Q.append(mc(2,
    r'一名學生把一支溫度計的玻璃泡浸入 25 °C 的酒精中，在 $t=0$ 時取出並放在 25 °C 的空氣中。線圖顯示溫度計讀數 $\theta$ 隨時間 $t$ 的變化。在 $t=40$ s 之後讀數回升至 25 °C，最主要的原因是',
    r'A student dips the bulb of a thermometer into alcohol at 25 °C. At $t=0$ he takes it out into the air at 25 °C. The graph shows how the reading $\theta$ of the thermometer varies with time $t$. After $t=40$ s the reading rises back to 25 °C. The main reason is that',
    ('玻璃泡上的酒精已全部蒸發，玻璃泡從空氣吸收熱量', 'all the alcohol on the bulb has evaporated, and the bulb gains heat from the air'),
    [('玻璃泡上的酒精開始凝結，放出能量', 'the alcohol on the bulb starts to condense and gives out energy'),
     ('酒精的蒸發速率增加', 'the rate of evaporation of the alcohol increases'),
     ('房間的溫度上升了', 'the temperature of the room has risen')], 'D',
    r'$t<40$ s 時酒精蒸發，從玻璃泡吸收潛熱，讀數下降。酒精蒸發完後不再有蒸發致冷，玻璃泡低於室溫，便從空氣吸收熱量，讀數回升至 25 °C。酒精不會在玻璃泡上凝結；蒸發速率增加只會令讀數更低；室溫保持 25 °C。',
    r'For $t<40$ s the alcohol evaporates and takes latent heat from the bulb, so the reading falls. When all the alcohol has evaporated there is no more cooling; the bulb is below room temperature, so it gains heat from the air and the reading returns to 25 °C. Alcohol does not condense on the bulb; faster evaporation would lower the reading further; the room stays at 25 °C.',
    fig_zh=fz, fig_en=fe))

# E13 易
Q.append(mc(1,
    r'下列哪一項敘述對蒸發和沸騰都正確？',
    r'Which of the following statements is true for BOTH evaporation and boiling?',
    ('液體都要吸收能量才能變成氣體', 'The liquid must absorb energy to change into gas'),
    [('都只在液面發生', 'Both take place only at the surface'),
     ('都只在沸點發生', 'Both take place only at the boiling point'),
     ('都會在液體內部形成氣泡', 'Both form bubbles inside the liquid')], 'A',
    r'兩者都是液態變成氣態，都要吸收汽化潛熱。蒸發只在液面、在任何溫度發生；沸騰在整個液體內、只在沸點發生，並形成氣泡。',
    r'Both change liquid into gas and both need latent heat of vaporization. Evaporation occurs only at the surface and at any temperature; boiling occurs throughout the liquid only at the boiling point, forming bubbles.'))

# E14 中 graph
xl = {'zh': '時間 $t$ / min', 'en': 'time $t$ / min'}
yl = {'zh': '質量的減少 $\\Delta m$ / g', 'en': 'decrease in mass $\\Delta m$ / g'}


def fig_dm(L, lines, ymax=30, ny=6, tmax=60, nx=12, cell=0.5, labs=None):
    cur = [(p, 'thick') for p, _ in lines]
    g, X, Y = graph(xl[L], yl[L], 0, tmax, nx, [(i * tmax // 6, str(i * tmax // 6)) for i in range(7)], 0, ymax, ny,
                    [(i * ymax // ny, str(i * ymax // ny)) for i in range(ny + 1)], curves=cur, cell=cell)
    ex = ''
    for p, lab in lines:
        u, v = p[-1]
        ex += r'\node[right] at (%.3f,%.3f) {%s};' % (X(u), Y(v), lab)
    return g.replace(END, ex + END)


fz = fig_dm('zh', [([(0, 0), (60, 27)], 'P'), ([(0, 0), (60, 10)], 'Q')])
fe = fig_dm('en', [([(0, 0), (60, 27)], 'P'), ([(0, 0), (60, 10)], 'Q')])
Q.append(mc(2,
    r'兩個相同的碟各盛有質量相同、溫度相同的水，放在同一房間的兩個電子秤上。線圖顯示兩碟水 P 和 Q 的質量減少 $\Delta m$ 隨時間 $t$ 的變化。下列哪一項改變最可能令 P 蒸發得比 Q 快？',
    r'Two identical dishes contain equal masses of water at the same temperature. They are placed on two electronic balances in the same room. The graph shows how the decrease in mass $\Delta m$ of the water in dishes P and Q varies with time $t$. Which of the following changes is most likely to have made P evaporate faster than Q?',
    ('用風扇吹向 P 的水面', 'A fan blows across the water surface of P'),
    [('P 的水溫較 Q 低', 'The water in P is cooler than that in Q'),
     ('P 放在一個濕度較高的位置', 'P is placed at a more humid position'),
     ('P 的水上蓋了一塊有小孔的膠片', 'P is covered with a plastic sheet with small holes')], 'B',
    r'P 的線較斜，蒸發較快。風把水面附近的水蒸氣吹走，令蒸發加快。水溫較低、濕度較高或蓋上膠片（減少外露面積及令水蒸氣積聚）都會令蒸發減慢。',
    r'The line for P is steeper, so P evaporates faster. Wind carries away the water vapour near the surface and speeds up evaporation. A lower temperature, higher humidity or a cover (less exposed area, vapour builds up) would all slow evaporation down.',
    fig_zh=fz, fig_en=fe))

# E15 中 fig
Q.append(mc(2,
    r'容器 X 和 Y 盛有質量相同、溫度相同的水，放在同一房間內，如圖所示。下列哪一項正確？',
    r'Containers X and Y hold equal masses of water at the same temperature and are placed in the same room, as shown. Which of the following is correct?',
    ('X 的水較快蒸發完，因為水面面積較大，每秒有較多分子從水面逃逸', 'The water in X evaporates completely first, because its surface area is larger and more molecules escape from the surface per second'),
    [('Y 的水較快蒸發完，因為水較深', 'The water in Y evaporates completely first, because it is deeper'),
     ('兩者同時蒸發完，因為水的質量相同', 'Both evaporate completely at the same time, because the masses are equal'),
     ('X 的水較快蒸發完，因為碟中的水溫一定較高', 'The water in X evaporates completely first, because the water in the dish must be warmer')], 'C',
    r'蒸發只在液面發生，水面面積愈大，每秒逃逸的分子愈多，所以 X 較快乾。水深不會加快蒸發；兩者溫度相同，D 的理由錯。',
    r'Evaporation occurs only at the surface; the larger the surface area, the more molecules escape per second, so X dries first. Depth does not speed up evaporation; both are at the same temperature, so the reason in D is wrong.',
    **figs(fig_dishcup)))

# E16 難 calc
M, m = 0.25, 3.0e-3
dT = m * LVR / (M * C_W)
gz, ge = given(GR, GC)
Q.append(mc(3,
    r'一個沒有蓋的隔熱杯盛有 0.25 kg、40 °C 的水。一段時間內有 3.0 g 水蒸發。假設蒸發所需的能量全部來自杯中的水，並略去杯中水質量的改變。杯中水的溫度約下降了多少？' + '\\par ' + gz,
    r'An uncovered heat-insulated cup contains 0.25 kg of water at 40 °C. During a certain time, 3.0 g of water evaporates. Assume that all the energy needed for evaporation comes from the water in the cup, and neglect the change in mass of the water. By about how much does the temperature of the water fall?' + '\\par ' + ge,
    '%s °C' % sf(dT), ['%s °C' % sf(m * LV / (M * C_W)), '%s °C' % sf(40 - dT), '%s °C' % sf(m * LVR / (250 * C_W))], 'D',
    r'$Q=ml=0.0030\times2.4\times10^{6}=7200$ J；$\Delta T=\dfrac{Q}{Mc}=\dfrac{7200}{0.25\times4200}=%s$ °C。A：用了 100 °C 的汽化比潛熱；B：那是末溫，不是溫度下降；C：0.25 kg 誤作 250。' % sf(dT),
    r'$Q=ml=0.0030\times2.4\times10^{6}=7200$ J; $\Delta T=\dfrac{Q}{Mc}=\dfrac{7200}{0.25\times4200}=%s$ °C. A: latent heat at 100 °C used; B: that is the final temperature, not the fall; C: 0.25 kg taken as 250.' % sf(dT)))

# E17 中 calc
m, t = 0.18, 40 * 60
Pw = m * LVR / t
gz, ge = given(GB)
Q.append(mc(2,
    r'一名單車手在 40 分鐘內有 0.18 kg 汗水從皮膚蒸發。汗水蒸發從身體帶走能量的平均速率是多少？' + '\\par ' + gz,
    r'In 40 minutes, 0.18 kg of sweat evaporates from the skin of a cyclist. What is the average rate at which the evaporating sweat removes energy from the body?' + '\\par ' + ge,
    '%s W' % sf(Pw), ['%s W' % sf(m * LVR / 40), '%s W' % sf(m * LV / t), r'$%s$ W' % sci(m * LVR)], 'A',
    r'$P=\dfrac{ml}{t}=\dfrac{0.18\times2.4\times10^{6}}{40\times60}=%s$ W。B：時間用了分鐘；C：用了 100 °C 的汽化比潛熱；D：只計了能量，沒有除以時間。' % sf(Pw),
    r'$P=\dfrac{ml}{t}=\dfrac{0.18\times2.4\times10^{6}}{40\times60}=%s$ W. B: time in minutes; C: latent heat at 100 °C used; D: energy only, not divided by time.' % sf(Pw)))

# E18 易
Q.append(mc(1,
    r'一碟水放在 10 °C 的房間內。下列哪一項正確？',
    r'A dish of water is left in a room at 10 °C. Which of the following is correct?',
    ('水會蒸發，但比在 30 °C 時慢', 'The water evaporates, but more slowly than at 30 °C'),
    [('水不會蒸發，因為溫度遠低於沸點', 'The water does not evaporate because the temperature is far below the boiling point'),
     ('水會沸騰', 'The water boils'),
     ('水會蒸發，而且比在 30 °C 時快', 'The water evaporates, and faster than at 30 °C')], 'C',
    r'蒸發在任何溫度都會發生；溫度較低時，動能足夠大能逃逸的分子較少，所以蒸發較慢。水在 10 °C 不會沸騰。',
    r'Evaporation occurs at any temperature; at a lower temperature fewer molecules have enough kinetic energy to escape, so it is slower. Water does not boil at 10 °C.'))

# E19 中
Q.append(mc(2,
    r'水在 100 °C 沸騰時，在水中形成並升上水面的氣泡主要含有甚麼？',
    r'When water boils at 100 °C, what do the bubbles that form in the water and rise to the surface mainly contain?',
    ('水蒸氣', 'water vapour'),
    [('空氣', 'air'), ('氫氣和氧氣', 'hydrogen and oxygen'), ('熱空氣和小水點', 'hot air and tiny water droplets')], 'B',
    r'沸騰時水在內部汽化，氣泡內是水蒸氣。水中溶解的空氣在剛加熱時會形成少量小氣泡，但沸騰時的大氣泡主要是水蒸氣。水沒有分解成氫氣和氧氣（那是化學變化）。',
    r'In boiling, water vaporizes inside the liquid, so the bubbles contain water vapour. Dissolved air forms a few small bubbles at the start of heating, but the large bubbles during boiling are mainly water vapour. Water is not split into hydrogen and oxygen (that would be a chemical change).'))

# E20 中 statements
Q.append(mc(2,
    r'下列哪些因素會影響一碟水蒸發的快慢？\par (1) 水的溫度\par (2) 水面的面積\par (3) 碟中水的深度（水面面積不變）',
    r'Which of the following factors affect how fast a dish of water evaporates?\par (1) the temperature of the water\par (2) the surface area of the water\par (3) the depth of the water in the dish (with the same surface area)',
    st('12'), [st('2'), st('23'), st('123')], 'D',
    r'溫度愈高，動能足夠逃逸的分子愈多 (1)；面積愈大，液面的分子愈多 (2)。蒸發只在液面發生，水面面積不變時，水的深度不影響每秒逃逸的分子數目 (3) 錯（深的水只是需要較長時間才蒸發完）。',
    r'At a higher temperature more molecules have enough energy to escape (1); a larger area has more molecules at the surface (2). Evaporation occurs only at the surface, so with the same area the depth does not affect the number escaping per second; (3) is wrong (deeper water just takes longer to dry up).'))

# E21 難
Q.append(mc(3,
    r'一瓶水用瓶蓋密封，放在室溫下。數日後，瓶內的水量沒有明顯減少。下列哪一項是最佳解釋？',
    r'A bottle of water is sealed with a cap and left at room temperature. After several days the amount of water in the bottle has not decreased noticeably. Which of the following is the best explanation?',
    ('水仍然蒸發，但瓶內空氣的水蒸氣增多後，每秒返回水面的水分子與離開水面的一樣多', 'The water still evaporates, but once the air in the bottle contains more vapour, as many molecules return to the water per second as leave it'),
    [('密封後水分子不能再離開水面', 'After sealing, water molecules can no longer leave the surface'),
     ('瓶內氣壓增加令水的沸點上升，所以水不再蒸發', 'The pressure in the bottle rises so the boiling point rises and the water stops evaporating'),
     ('瓶蓋令瓶內溫度上升，所以水不會減少', 'The cap makes the temperature inside rise, so the water does not decrease')], 'A',
    r'水分子仍不斷離開水面，但瓶內水蒸氣增多後，有愈來愈多水蒸氣分子撞回水面。當兩者速率相等時，水量不再減少。蒸發與沸點無關（C 錯）；瓶蓋不會令溫度上升。',
    r'Molecules still leave the surface, but as the vapour in the bottle increases, more and more vapour molecules hit the surface and return. When the two rates are equal, the amount of water stops decreasing. Evaporation does not depend on the boiling point (C wrong); the cap does not raise the temperature.'))

# E22 中
Q.append(mc(2,
    r'一支溫度計的玻璃泡包着一團濕棉花，讀數穩定在 21 °C（室溫 27 °C）。若用風扇把室溫的空氣吹向玻璃泡，讀數會怎樣改變？',
    r'The bulb of a thermometer is wrapped in wet cotton wool and the reading is steady at 21 °C (room temperature 27 °C). If a fan blows room-temperature air onto the bulb, how will the reading change?',
    ('下降，因為風把棉花附近的水蒸氣吹走，令蒸發加快', 'It falls, because the wind removes the water vapour near the cotton wool and speeds up evaporation'),
    [('上升，因為風把室溫的空氣帶到玻璃泡', 'It rises, because the wind brings room-temperature air to the bulb'),
     ('不變，因為風的溫度與室溫相同', 'It stays the same, because the wind is at room temperature'),
     ('下降，因為風本身的溫度低於 21 °C', 'It falls, because the wind itself is below 21 °C')], 'B',
    r'風把棉花附近含大量水蒸氣的空氣吹走，令水蒸發得更快，從玻璃泡吸收能量的速率增加，讀數進一步下降。風的溫度是 27 °C，並不低於 21 °C；風的作用主要是加快蒸發。',
    r'The wind removes the vapour-rich air near the cotton wool, so water evaporates faster and takes energy from the bulb at a higher rate; the reading falls further. The wind is at 27 °C, not below 21 °C; its main effect is to speed up evaporation.'))

# E23 易
Q.append(mc(1,
    r'下雨後，地上的積水在晴天比在陰天乾得快。主要原因是',
    r'After rain, puddles on the ground dry faster on a sunny day than on a cloudy day. This is mainly because',
    ('晴天時水溫較高，較多水分子有足夠動能逃離水面', 'the water is warmer on a sunny day, so more water molecules have enough kinetic energy to escape'),
    [('晴天時積水會沸騰', 'the puddles boil on a sunny day'),
     ('陰天時水的沸點較低', 'the boiling point of water is lower on a cloudy day'),
     ('晴天時水的汽化比潛熱較大', 'the specific latent heat of vaporization of water is larger on a sunny day')], 'C',
    r'陽光令水溫上升，分子平均動能增加，較多分子能逃離水面，蒸發加快。積水不會沸騰；沸點與蒸發快慢無直接關係；汽化比潛熱較大反而不利蒸發。',
    r'Sunlight raises the water temperature, so the average kinetic energy increases and more molecules can escape; evaporation is faster. Puddles do not boil; the boiling point is not directly related; a larger latent heat would not help evaporation.'))

# E24 中
Q.append(mc(2,
    r'以前有人用沒有上釉的瓦缸盛食水。缸壁有很多微細小孔，水會慢慢滲到缸的外壁。在乾爽的天氣下，缸內的水會比室溫低。主要原因是',
    r'In the past, people kept drinking water in unglazed clay pots. The wall of the pot has many tiny pores, so water slowly seeps to the outside surface. In dry weather the water in the pot is cooler than the room. This is mainly because',
    ('滲到外壁的水蒸發，從瓦缸及缸內的水吸收能量', 'the water on the outside surface evaporates and absorbs energy from the pot and the water inside'),
    [('瓦是熱的不良導體，阻止熱量進入缸內', 'clay is a poor conductor of heat and stops heat entering the pot'),
     ('瓦缸的顏色可反射所有熱輻射', 'the colour of the pot reflects all heat radiation'),
     ('缸內的水不斷凝結，放出能量', 'the water inside keeps condensing and giving out energy')], 'C',
    r'外壁的水不斷蒸發，所需的潛熱來自瓦缸和缸內的水，所以缸內水溫低於室溫。不良導體只能減慢熱量流入，不會令水溫低於室溫；凝結是放熱，會令水變暖。',
    r'The water on the outside keeps evaporating, and the latent heat comes from the pot and the water inside, so the water becomes cooler than the room. A poor conductor only slows heat flow and cannot make the water cooler than the room; condensation gives out heat and would warm the water.'))

# E25 難 statements
Q.append(mc(3,
    r'一名學生把一滴水和一滴乙醇（兩者都是室溫）分別滴在兩支相同溫度計的玻璃泡上。乙醇令讀數下降得較多。已知室溫下水的汽化比潛熱為 $2.4\times10^{6}$ J kg$^{-1}$，乙醇的為 $8.5\times10^{5}$ J kg$^{-1}$。下列哪些敘述正確？\par (1) 乙醇分子之間的吸引力較弱，分子較易逃離液面。\par (2) 每千克乙醇蒸發時吸收的能量比每千克水多。\par (3) 在相同時間內，從乙醇蒸發的質量比從水蒸發的大得多。',
    r'A student puts a drop of water and a drop of ethanol (both at room temperature) on the bulbs of two identical thermometers. The ethanol makes the reading fall more. At room temperature the specific latent heat of vaporization of water is $2.4\times10^{6}$ J kg$^{-1}$ and that of ethanol is $8.5\times10^{5}$ J kg$^{-1}$. Which of the following statements are correct?\par (1) The attraction between ethanol molecules is weaker, so they escape from the surface more easily.\par (2) Each kilogram of ethanol absorbs more energy than each kilogram of water when it evaporates.\par (3) In the same time, the mass of ethanol that evaporates is much greater than that of water.',
    st('13'), [st('12'), st('23'), st('123')], 'D',
    r'乙醇分子間吸引力較弱，較易逃逸 (1)，所以蒸發得快得多 (3)。雖然每千克乙醇吸收的能量較少（$8.5\times10^{5}<2.4\times10^{6}$，(2) 錯），但蒸發速率大得多，每秒吸收的能量較多，讀數下降較多。',
    r'Ethanol molecules attract each other less and escape more easily (1), so ethanol evaporates much faster (3). Although each kilogram absorbs less energy ($8.5\times10^{5}<2.4\times10^{6}$, (2) wrong), the much faster evaporation takes more energy per second, so the reading falls more.'))

# E26 中
Q.append(mc(2,
    r'液體 X 在大氣壓下的沸點是 35 °C。把一燒杯 X 放在 25 °C 的房間內。下列哪一項正確？',
    r'Liquid X has a boiling point of 35 °C at atmospheric pressure. A beaker of X is left in a room at 25 °C. Which of the following is correct?',
    ('X 會蒸發，但不會沸騰', 'X evaporates but does not boil'),
    [('X 會沸騰，因為它的沸點很低', 'X boils because its boiling point is very low'),
     ('X 不會蒸發，也不會沸騰', 'X neither evaporates nor boils'),
     ('X 會蒸發，而它的溫度會升至 35 °C', 'X evaporates and its temperature rises to 35 °C')], 'A',
    r'沸騰只在沸點（35 °C）發生，X 的溫度只有約 25 °C 或更低，所以不會沸騰；但蒸發在任何溫度都會發生。蒸發致冷令 X 的溫度降至低於室溫，不會升至 35 °C。',
    r'Boiling happens only at the boiling point (35 °C); X is at about 25 °C or lower, so it does not boil. Evaporation happens at any temperature. Cooling by evaporation makes X cooler than the room, not 35 °C.'))

# E27 中 calc
M, dT = 0.40, 12
m = M * C_W * dT / LVR
gz, ge = given(GR, GC)
Q.append(mc(2,
    r'一杯 0.40 kg 的熱茶放在桌上。假設熱茶只靠水的蒸發散熱，茶的比熱容量與水相同，並略去茶的質量改變。要令茶的溫度下降 12 °C，約要有多少水蒸發？' + '\\par ' + gz,
    r'A cup containing 0.40 kg of hot tea is left on a table. Assume that the tea loses heat only by evaporation of water, that tea has the same specific heat capacity as water, and neglect the change in mass of the tea. About what mass of water must evaporate for the temperature of the tea to fall by 12 °C?' + '\\par ' + ge,
    '%s g' % sf(m * 1000, 2), ['%s g' % sf(M * C_W * dT / LV * 1000, 3), '%s g' % sf(M * C_W / LVR * 1000, 2), '%s kg' % sf(m * 1000, 2)], 'B',
    r'$m l = Mc\Delta T$，$m=\dfrac{0.40\times4200\times12}{2.4\times10^{6}}=%s$ kg $=%s$ g。A：用了 100 °C 的汽化比潛熱；C：漏了 $\Delta T$；D：單位錯。' % (sf(m, 2), sf(m * 1000, 2)),
    r'$ml = Mc\Delta T$, $m=\dfrac{0.40\times4200\times12}{2.4\times10^{6}}=%s$ kg $=%s$ g. A: latent heat at 100 °C used; C: $\Delta T$ omitted; D: wrong unit.' % (sf(m, 2), sf(m * 1000, 2))))

# E28 中 statements
Q.append(mc(2,
    r'洗手間的乾手機吹出熱風，令濕手很快乾。下列哪些是熱風令手較快乾的原因？\par (1) 熱風令手上的水溫度上升，較多水分子有足夠動能逃逸。\par (2) 流動的空氣把手附近的水蒸氣帶走。\par (3) 熱風令水的汽化比潛熱增大。',
    r'A hand dryer in a toilet blows hot air so that wet hands dry quickly. Which of the following are reasons why the hot air makes the hands dry faster?\par (1) The hot air raises the temperature of the water on the hands, so more molecules have enough kinetic energy to escape.\par (2) The moving air carries away the water vapour near the hands.\par (3) The hot air increases the specific latent heat of vaporization of the water.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'溫度上升 (1) 及空氣流動 (2) 都令蒸發加快。汽化比潛熱是物質的性質，不會因熱風而增大；即使增大，也只會令蒸發較難，(3) 錯。',
    r'A higher temperature (1) and moving air (2) both speed up evaporation. The specific latent heat is a property of the substance and is not increased by hot air; even if it were larger, evaporation would be harder; (3) is wrong.'))

# E29 難 calc
M, dT, lv = 0.20, 30, 2.45e6
m = M * C_W * dT / lv
Q.append(mc(3,
    r'把 0.20 kg、30 °C 的水放在真空室內，然後把空氣抽走。水在很低的氣壓下沸騰，溫度不斷下降。假設水汽化所需的能量全部來自水本身，並略去水質量的改變。當水溫降至 0 °C 時，約有多少水已變成水蒸氣？\par 已知：水在 0 °C 至 30 °C 之間的汽化比潛熱約為 $2.45\times10^{6}$ J kg$^{-1}$；水的比熱容量 $=4200$ J kg$^{-1}$ °C$^{-1}$；冰的熔解比潛熱 $=3.34\times10^{5}$ J kg$^{-1}$。',
    r'0.20 kg of water at 30 °C is placed in a vacuum chamber and the air is pumped out. The water boils at the very low pressure and its temperature keeps falling. Assume that all the energy for vaporization comes from the water itself, and neglect the change in mass of the water. When the water has cooled to 0 °C, about what mass of water has turned into vapour?\par Given: specific latent heat of vaporization of water between 0 °C and 30 °C $\approx2.45\times10^{6}$ J kg$^{-1}$; specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$; specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$.',
    '%s g' % sf(m * 1000), ['%s g' % sf(M * C_W * dT / LV * 1000), '%s g' % sf(M * C_W / lv * 1000), '%s g' % sf(M * C_W * dT / LF * 1000)], 'D',
    r'水放出的能量 $=Mc\Delta T=0.20\times4200\times30=25200$ J $=m l_v$，$m=\dfrac{25200}{2.45\times10^{6}}=%s$ kg $=%s$ g。A：用了 100 °C 的汽化比潛熱；B：漏了 $\Delta T$；C：誤用了熔解比潛熱（水仍未結冰）。' % (sf(m), sf(m * 1000)),
    r'Energy given out by the water $=Mc\Delta T=0.20\times4200\times30=25200$ J $=ml_v$, so $m=\dfrac{25200}{2.45\times10^{6}}=%s$ kg $=%s$ g. A: latent heat at 100 °C used; B: $\Delta T$ omitted; C: latent heat of fusion used wrongly (the water has not frozen).' % (sf(m), sf(m * 1000))))

# E30 難 fig
Q.append(mc(3,
    r'一支注射器內有一些約 60 °C 的水，針嘴已封閉。一名學生迅速把活塞拉出，水立即沸騰，如圖所示。下列哪一項正確？',
    r'A syringe contains some water at about 60 °C and its nozzle is sealed. A student pulls the plunger out quickly and the water boils at once, as shown. Which of the following is correct?',
    ('注射器內的氣壓減小，令水的沸點降至低於 60 °C', 'The pressure in the syringe decreases, so the boiling point of the water falls below 60 °C'),
    [('拉活塞時對水作功，令水溫升至 100 °C', 'Work is done on the water when the plunger is pulled, so the water reaches 100 °C'),
     ('氣泡只是水中的空氣膨脹而成，水並沒有沸騰', 'The bubbles are only expanding air from the water; the water does not boil'),
     ('注射器內的氣壓減小，令水的沸點升高', 'The pressure in the syringe decreases, so the boiling point of the water rises')], 'A',
    r'液體的沸點隨外面的氣壓減小而下降。拉出活塞令水面上的氣壓大減，沸點降至低於 60 °C，所以水在 60 °C 便沸騰（過程中水溫還會下降）。拉活塞並沒有令水溫升至 100 °C；氣壓減小會令沸點下降而不是升高。',
    r'The boiling point of a liquid falls when the pressure above it decreases. Pulling the plunger greatly reduces the pressure, so the boiling point falls below 60 °C and the water boils at 60 °C (its temperature then falls). The water is not heated to 100 °C; lower pressure lowers, not raises, the boiling point.',
    **figs(fig_syringe)))

# E31 易
Q.append(mc(1,
    r'晚上把一杯水放在桌上，第二天早上發現杯中的水少了，但水從沒有被加熱。水減少主要是因為',
    r'A glass of water is left on a table at night. The next morning there is less water in the glass, although the water was never heated. The water decreased mainly because of',
    ('蒸發', 'evaporation'),
    [('沸騰', 'boiling'), ('凝結', 'condensation'), ('昇華', 'sublimation')], 'B',
    r'水在室溫下從水面慢慢變成水蒸氣，這是蒸發。水沒有達到沸點，不是沸騰；凝結是氣態變液態；昇華是固態直接變氣態。',
    r'At room temperature water slowly changes into vapour at the surface: evaporation. It never reached its boiling point, so it is not boiling; condensation is gas to liquid; sublimation is solid directly to gas.'))

# E32 易
Q.append(mc(1,
    r'在下列哪一種情況下，一碟水蒸發得最快？',
    r'In which of the following situations does a dish of water evaporate fastest?',
    ('水溫 30 °C、有風、用闊碟', 'water at 30 °C, windy, in a wide dish'),
    [('水溫 30 °C、沒有風、用窄杯', 'water at 30 °C, no wind, in a narrow cup'),
     ('水溫 15 °C、有風、用窄杯', 'water at 15 °C, windy, in a narrow cup'),
     ('水溫 15 °C、沒有風、用闊碟', 'water at 15 °C, no wind, in a wide dish')], 'D',
    r'溫度較高、有風（把水蒸氣吹走）、表面面積較大，三者都令蒸發加快，所以 30 °C、有風、闊碟最快。',
    r'A higher temperature, wind (removing vapour) and a larger surface area all speed up evaporation, so 30 °C, windy and a wide dish is fastest.'))

# E33 難 table
tz = table([('日子', ['P', 'Q', 'R']), ('乾溫度計讀數 / °C', ['31', '31', '26']), ('濕溫度計讀數 / °C', ['30', '24', '21'])], cw=1.2, hw=3.4)
te = table([('Day', ['P', 'Q', 'R']), ('dry thermometer / °C', ['31', '31', '26']), ('wet thermometer / °C', ['30', '24', '21'])], cw=1.2, hw=3.8)
Q.append(mc(3,
    r'一名學生在三日 P、Q、R 用一支乾溫度計及一支玻璃泡包着濕布的濕溫度計量度戶外溫度，結果如下表。下列哪些敘述正確？\par (1) 在 P 日空氣最潮濕。\par (2) 在 Q 日，皮膚上的汗水蒸發得比在 P 日快。\par (3) 在 P 日，濕布上的水沒有蒸發。',
    r'On three days P, Q and R, a student measures the outdoor temperature with a dry thermometer and a wet thermometer whose bulb is wrapped in a wet cloth. The results are shown in the table. Which of the following statements are correct?\par (1) The air is most humid on day P.\par (2) On day Q, sweat on the skin evaporates faster than on day P.\par (3) On day P, the water on the wet cloth does not evaporate.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'讀數相差愈小，蒸發愈慢，空氣愈潮濕。P 日只差 1 °C，最潮濕 (1)；Q 日與 P 日氣溫相同但相差 7 °C，空氣較乾，汗水蒸發較快 (2)。P 日濕溫度計仍比乾溫度計低 1 °C，表示水仍有蒸發，(3) 錯。',
    r'The smaller the difference, the slower the evaporation and the more humid the air. Day P differs by only 1 °C, so it is most humid (1). Day Q has the same air temperature as P but a 7 °C difference, so the air is drier and sweat evaporates faster (2). On day P the wet thermometer is still 1 °C lower, so water is still evaporating; (3) is wrong.',
    fig_zh=tz, fig_en=te))

# =====================================================================
# 物態改變的應用（app）MC 17
# =====================================================================
T = 'app'

# A1 易
Q.append(mc(1,
    r'用壓力鍋煮食比用普通鍋快，主要原因是',
    r'Food cooks faster in a pressure cooker than in an ordinary pot. This is mainly because',
    ('鍋內氣壓較高，水的沸點高於 100 °C', 'the pressure inside is higher, so water boils above 100 °C'),
    [('鍋內氣壓較高，水的沸點低於 100 °C', 'the pressure inside is higher, so water boils below 100 °C'),
     ('壓力鍋令水的比熱容量減少', 'the pressure cooker reduces the specific heat capacity of water'),
     ('壓力鍋令水的汽化比潛熱增加', 'the pressure cooker increases the specific latent heat of vaporization of water')], 'C',
    r'密封的鍋內氣壓高於大氣壓，水的沸點上升（例如約 120 °C），食物在較高溫度下較快煮熟。氣壓增加令沸點上升而非下降；比熱容量及比潛熱不是原因。',
    r'In the sealed cooker the pressure is above atmospheric, so the boiling point rises (e.g. to about 120 °C) and food cooks faster at the higher temperature. Higher pressure raises, not lowers, the boiling point; specific heat capacity and latent heat are not the reason.',
    **figs(fig_cooker)))

# A2 易 fig
Q.append(mc(1,
    r'圖中所示為雪櫃的簡化示意圖。致冷劑在管道內循環流動。致冷劑在哪一處由氣態凝結成液態，並放出熱量？',
    r'The figure shows a simplified diagram of a refrigerator. A refrigerant circulates in the pipes. Where does the refrigerant condense from gas to liquid and give out heat?',
    ('Q（雪櫃背面的散熱管）', 'Q (the pipes at the back)'),
    [('P（冷凍格內的管道）', 'P (the pipes in the freezer)'), ('R（壓縮機）', 'R (the compressor)'),
     ('致冷劑在任何地方都不會凝結', 'The refrigerant does not condense anywhere')], 'B',
    r'致冷劑在 P 汽化，從雪櫃內吸收熱量；被壓縮機 R 壓縮後，在雪櫃背面的散熱管 Q 凝結，把熱量放到房間，所以雪櫃背面是暖的。',
    r'The refrigerant vaporizes at P, absorbing heat from inside; after being compressed by R, it condenses in the pipes Q at the back, giving out heat to the room. That is why the back of a refrigerator is warm.',
    **figs(fig_fridge)))

# A3 中 ratio
dT = 100 - 60
r_ = (LV + C_W * dT) / (C_W * dT)
gz, ge = given(GV, GC)
Q.append(mc(2,
    r'咖啡師用蒸汽棒把 100 °C 的蒸汽通入冷牛奶中，蒸汽凝結成水，並與牛奶一起升溫至 60 °C。若改為倒入 100 °C 的熱水（熱水冷卻至 60 °C）來給牛奶相同的熱量，所需熱水的質量約為蒸汽質量的多少倍？' + '\\par ' + gz,
    r'A barista uses a steam wand to pass steam at 100 °C into cold milk. The steam condenses into water, which ends up at 60 °C together with the milk. If hot water at 100 °C (cooling to 60 °C) were poured in instead to give the milk the same amount of heat, about how many times the mass of steam would the mass of hot water need to be?' + '\\par ' + ge,
    sf(r_), [sf(LV / (C_W * dT)), sf((LV + C_W * 100) / (C_W * 100)), '1.00'], 'D',
    r'每 kg：蒸汽放出 $l_v+c\Delta T=2.26\times10^{6}+4200\times40=%s$ J，熱水放出 $c\Delta T=4200\times40=168000$ J。所需熱水質量為蒸汽的 $%s$ 倍。A：漏了蒸汽凝結後的水亦會降溫；B：誤用了 $\Delta T=100$ °C；C：以為溫度相同便放出相同熱量。' % (sci(LV + C_W * dT), sf(r_)),
    r'Per kg: steam gives out $l_v+c\Delta T=2.26\times10^{6}+4200\times40=%s$ J, hot water gives out $c\Delta T=4200\times40=168000$ J. The hot water needed is $%s$ times the mass of steam. A: forgot that the condensed water also cools; B: $\Delta T=100$ °C wrongly used; C: assumed the same temperature means the same heat given out.' % (sci(LV + C_W * dT), sf(r_))))

# A4 易
Q.append(mc(1,
    r'街市的魚檔把鮮魚放在 0 °C 的碎冰上，而不用 0 °C 的冰水。碎冰能較長時間令魚保持低溫，主要因為',
    r'A fish stall in a market keeps fresh fish on crushed ice at 0 °C rather than in iced water at 0 °C. The crushed ice keeps the fish cold for longer mainly because',
    ('冰熔解時吸收大量熔解潛熱，而溫度保持在 0 °C', 'ice absorbs a large amount of latent heat of fusion while melting, and stays at 0 °C'),
    [('冰的比熱容量比水大', 'ice has a larger specific heat capacity than water'),
     ('碎冰的溫度比 0 °C 的冰水低', 'crushed ice is colder than iced water at 0 °C'),
     ('冰是熱的良導體', 'ice is a good conductor of heat')], 'A',
    r'每 kg 冰熔解要吸收 $3.34\times10^{5}$ J 而溫度不變，比 0 °C 的水升溫幾度吸收的能量多得多。冰的比熱容量（2100）比水小；兩者都是 0 °C。',
    r'Each kg of ice absorbs $3.34\times10^{5}$ J while melting without a change in temperature, far more than water at 0 °C absorbs when warming by a few degrees. Ice has a smaller specific heat capacity (2100) than water; both are at 0 °C.'))

# A5 中 calc
m, t = 1.5, 8.0 * 3600
Pw = m * LF / t
gz, ge = given(GF)
Q.append(mc(2,
    r'一個保冷箱內有 1.5 kg、0 °C 的冰。8.0 小時後，冰剛好全部熔化成 0 °C 的水。熱量流入保冷箱的平均速率是多少？' + '\\par ' + gz,
    r'A cool box contains 1.5 kg of ice at 0 °C. After 8.0 hours the ice has just completely melted into water at 0 °C. What is the average rate at which heat flows into the cool box?' + '\\par ' + ge,
    '%s W' % sf(Pw), ['%s W' % sf(m * LV / t), '%s W' % sf(m * LF / (8 * 60), 3), '%s W' % sf(m * LF / 8)], 'B',
    r'$P=\dfrac{ml_f}{t}=\dfrac{1.5\times3.34\times10^{5}}{8.0\times3600}=%s$ W。A：用了汽化比潛熱；C：時間用了分鐘；D：時間用了小時。' % sf(Pw),
    r'$P=\dfrac{ml_f}{t}=\dfrac{1.5\times3.34\times10^{5}}{8.0\times3600}=%s$ W. A: latent heat of vaporization used; C: time in minutes; D: time in hours.' % sf(Pw)))

# A6 中 statements
Q.append(mc(2,
    r'下列有關壓力鍋的敘述，哪些正確？\par (1) 鍋內的水要在高於 100 °C 時才沸騰。\par (2) 食物在較高溫度下較快煮熟。\par (3) 打開鍋蓋前要先讓鍋內氣壓下降，否則鍋內高於 100 °C 的水會猛烈沸騰並噴出蒸汽。',
    r'Which of the following statements about a pressure cooker are correct?\par (1) The water inside boils only above 100 °C.\par (2) Food cooks faster at the higher temperature.\par (3) The pressure inside must be lowered before opening the lid; otherwise the water above 100 °C will boil violently and spray out steam.',
    st('123'), [st('12'), st('13'), st('2')], 'D',
    r'鍋內氣壓較高，沸點高於 100 °C (1)，食物較快煮熟 (2)。若突然打開鍋蓋，氣壓驟降至大氣壓，高於 100 °C 的水立即猛烈沸騰，噴出蒸汽及沸水，十分危險 (3)。',
    r'The pressure inside is higher, so the boiling point is above 100 °C (1) and food cooks faster (2). If the lid is opened suddenly, the pressure drops to atmospheric and the water above 100 °C boils violently at once, spraying steam and hot water (3).'))

# A7 中
Q.append(mc(2,
    r'運動員扭傷後，隊醫向傷處噴「冷凍噴霧」。噴霧中的液體在大氣壓下的沸點遠低於 0 °C。傷處感到很冷，主要是因為',
    r'After an athlete is injured, the team doctor sprays a "cold spray" onto the injury. The liquid in the spray has a boiling point far below 0 °C at atmospheric pressure. The injured part feels very cold mainly because',
    ('液體在皮膚上迅速汽化，從皮膚吸收大量潛熱', 'the liquid vaporizes rapidly on the skin and absorbs a lot of latent heat from the skin'),
    [('液體在皮膚上凝固，放出熱量', 'the liquid freezes on the skin and gives out heat'),
     ('噴出的氣流撞擊皮膚', 'the gas stream hits the skin'),
     ('液體的比熱容量很大', 'the liquid has a very large specific heat capacity')], 'A',
    r'沸點很低的液體接觸溫暖的皮膚即迅速汽化，所需的汽化潛熱來自皮膚，皮膚溫度大降。凝固是放熱，不會令皮膚變冷；氣流撞擊及比熱容量不是主要原因。',
    r'A liquid with a very low boiling point vaporizes rapidly on the warm skin; the latent heat of vaporization comes from the skin, so the skin cools a lot. Freezing gives out heat and would not cool the skin; the gas stream and specific heat capacity are not the main reason.'))

# A8 中
Q.append(mc(2,
    r'香港夏天濕度高時，即使氣溫只有 30 °C，人仍感到很悶熱。主要原因是',
    r'On humid summer days in Hong Kong, people feel hot and stuffy even when the air temperature is only 30 °C. This is mainly because',
    ('空氣中的水蒸氣多，汗水蒸發得慢，身體難以散熱', 'there is a lot of water vapour in the air, so sweat evaporates slowly and the body cannot lose heat easily'),
    [('濕度高令汗水的汽化比潛熱減少', 'high humidity reduces the specific latent heat of vaporization of sweat'),
     ('濕度高令身體產生更多熱量', 'high humidity makes the body produce more heat'),
     ('空氣中的水蒸氣在皮膚上沸騰', 'the water vapour in the air boils on the skin')], 'B',
    r'空氣潮濕時，返回皮膚的水分子多，汗水淨蒸發速率小，從身體帶走潛熱的速率減小，所以感到悶熱。汽化比潛熱不受濕度影響；濕度不會令身體多產熱；水蒸氣不會「沸騰」。',
    r'In humid air many water molecules return to the skin, so the net rate of evaporation of sweat is small and less latent heat is removed from the body per second, so we feel hot. The latent heat is not affected by humidity; humidity does not make the body produce more heat; vapour does not "boil".'))

# A9 難 statements
Q.append(mc(3,
    r'下列有關雪櫃的敘述，哪些正確？\par (1) 致冷劑在雪櫃內的管道中汽化，從雪櫃內部吸收熱量。\par (2) 致冷劑在雪櫃背面的管道中凝結，把熱量放到房間。\par (3) 在炎熱的日子打開雪櫃門，可令整個密閉房間降溫。',
    r'Which of the following statements about a refrigerator are correct?\par (1) The refrigerant vaporizes in the pipes inside the refrigerator and absorbs heat from the inside.\par (2) The refrigerant condenses in the pipes at the back of the refrigerator and gives out heat to the room.\par (3) On a hot day, opening the refrigerator door can cool down a whole closed room.',
    st('12'), [st('1'), st('23'), st('123')], 'C',
    r'(1)、(2) 正確：致冷劑在內部汽化吸熱，在背面凝結放熱。(3) 錯：打開門時，雪櫃從房間吸收的熱量會在背面放回同一房間，加上壓縮機消耗的電能亦變成熱，房間整體反而變暖。',
    r'(1) and (2) are correct: the refrigerant absorbs heat when it vaporizes inside and gives out heat when it condenses at the back. (3) is wrong: with the door open, the heat taken from the room is given back to the same room at the back, and the electrical energy used by the compressor also becomes heat, so the room becomes warmer overall.'))

# A10 中
Q.append(mc(2,
    r'用蒸籠蒸點心時，100 °C 的蒸汽包圍着較冷的點心。點心受熱主要是因為',
    r'When dim sum is steamed in a steamer, steam at 100 °C surrounds the cooler dim sum. The dim sum is heated mainly because',
    ('蒸汽在較冷的點心表面凝結，放出潛熱', 'the steam condenses on the cooler surface of the dim sum and gives out latent heat'),
    [('蒸汽的溫度遠高於 100 °C', 'the steam is far hotter than 100 °C'),
     ('點心內的水蒸發，放出熱量', 'the water in the dim sum evaporates and gives out heat'),
     ('蒸汽的比熱容量比水大', 'steam has a larger specific heat capacity than water')], 'A',
    r'蒸汽接觸較冷的點心便凝結，每 kg 放出 $2.26\times10^{6}$ J 潛熱，令點心迅速受熱。蒸籠內的蒸汽約為 100 °C；蒸發是吸熱而非放熱；比熱容量不是主要原因。',
    r'Steam condenses on contact with the cooler dim sum, giving out $2.26\times10^{6}$ J of latent heat per kg, which heats the dim sum quickly. The steam in a steamer is at about 100 °C; evaporation absorbs heat; specific heat capacity is not the main reason.'))

# A11 中 calc
m, dT = 8.0e-3, 100 - 75
Qs = m * (LV + C_W * dT)
gz, ge = given(GV, GC)
Q.append(mc(2,
    r'蒸焗爐把 100 °C 的蒸汽噴到較冷的魚上。若 8.0 g 蒸汽在魚的表面凝結，凝結成的水再冷卻至 75 °C，蒸汽共放出多少能量給魚？' + '\\par ' + gz,
    r'A steam oven sprays steam at 100 °C onto a cooler fish. If 8.0 g of steam condenses on the surface of the fish and the condensed water then cools to 75 °C, how much energy does the steam give to the fish in total?' + '\\par ' + ge,
    r'$%s$ J' % sci(Qs), [r'$%s$ J' % sci(m * LV), r'$%s$ J' % sci(m * C_W * dT), r'$%s$ J' % sci(8.0 * (LV + C_W * dT))], 'D',
    r'$Q=ml_v+mc\Delta T=0.0080\times2.26\times10^{6}+0.0080\times4200\times25=%s$ J。A：只計凝結；B：只計冷卻；C：質量沒有由 g 轉為 kg。' % sci(Qs),
    r'$Q=ml_v+mc\Delta T=0.0080\times2.26\times10^{6}+0.0080\times4200\times25=%s$ J. A: condensation only; B: cooling only; C: mass not converted from g to kg.' % sci(Qs)))

# A12 易
Q.append(mc(1,
    r'下列哪一項利用了蒸發致冷？',
    r'Which of the following makes use of cooling by evaporation?',
    ('人體出汗散熱', 'sweating to cool the body'),
    [('用壓力鍋煮食', 'cooking with a pressure cooker'), ('用冰袋敷在傷處', 'putting an ice pack on an injury'),
     ('用蒸汽熨斗燙衣服', 'ironing clothes with a steam iron')], 'B',
    r'汗水蒸發時從皮膚吸收潛熱，令身體降溫。壓力鍋利用氣壓提高沸點；冰袋利用熔解吸熱；蒸汽熨斗利用蒸汽凝結放熱。',
    r'Sweat absorbs latent heat from the skin as it evaporates, cooling the body. A pressure cooker uses higher pressure to raise the boiling point; an ice pack uses heat absorbed in melting; a steam iron uses heat given out by condensing steam.'))

# A13 難 calc
M, dT = 0.80, 120 - 100
m = M * C_W * dT / LV
gz, ge = given(GV, GC, GF)
Q.append(mc(3,
    r'一個壓力鍋內有 0.80 kg、120 °C 的水。若在沒有減壓的情況下突然打開鍋蓋，水會猛烈沸騰直至水溫降至 100 °C。假設水放出的能量全部用來把部分水變成蒸汽，並略去水質量的改變。約有多少水變成蒸汽？' + '\\par ' + gz,
    r'A pressure cooker contains 0.80 kg of water at 120 °C. If the lid is opened suddenly without first releasing the pressure, the water boils violently until its temperature falls to 100 °C. Assume that all the energy given out by the water is used to turn part of the water into steam, and neglect the change in mass of the water. About what mass of water turns into steam?' + '\\par ' + ge,
    '%s g' % sf(m * 1000), ['%s g' % sf(M * C_W * 120 / LV * 1000), '%s g' % sf(M * C_W * dT / LF * 1000), r'$%s$ g' % sci(m)], 'C',
    r'水由 120 °C 降至 100 °C 放出 $Mc\Delta T=0.80\times4200\times20=67200$ J $=ml_v$，$m=\dfrac{67200}{2.26\times10^{6}}=%s$ kg $=%s$ g。A：用了 $\Delta T=120$ °C；B：誤用熔解比潛熱；D：答案是 kg 卻寫成 g。' % (sf(m), sf(m * 1000)),
    r'Cooling from 120 °C to 100 °C gives out $Mc\Delta T=0.80\times4200\times20=67200$ J $=ml_v$, so $m=\dfrac{67200}{2.26\times10^{6}}=%s$ kg $=%s$ g. A: used $\Delta T=120$ °C; B: latent heat of fusion used; D: the value in kg written as g.' % (sf(m), sf(m * 1000))))

# A14 易
Q.append(mc(1,
    r'在炎熱的日子，運動員把一條浸濕的毛巾披在頸上。即使毛巾上的水與氣溫相同，運動員仍感到涼快。原因是',
    r'On a hot day, an athlete puts a wet towel around her neck. Even though the water in the towel is at the same temperature as the air, she feels cooler. This is because',
    ('毛巾上的水蒸發，從頸部吸收能量', 'the water in the towel evaporates and absorbs energy from her neck'),
    [('毛巾上的水凝固，吸收熱量', 'the water in the towel freezes and absorbs heat'),
     ('毛巾上的水凝結，放出熱量', 'the water in the towel condenses and gives out heat'),
     ('水的溫度比氣溫低很多', 'the water is much colder than the air')], 'A',
    r'水蒸發時要吸收潛熱，部分能量來自頸部皮膚，所以感到涼快。水不會在這溫度凝固；凝結是放熱；題目指出水與氣溫相同。',
    r'Evaporating water needs latent heat, partly taken from the skin of her neck, so she feels cooler. Water does not freeze at this temperature; condensation gives out heat; the water is at the same temperature as the air.'))

# A15 中 statements
Q.append(mc(2,
    r'運送冰鮮食物時，有時會用乾冰（固態二氧化碳）代替冰。乾冰在大氣壓下於 $-78.5$ °C 由固態直接變成氣態。下列哪些是用乾冰的好處？\par (1) 乾冰昇華時從食物吸收潛熱。\par (2) 乾冰直接變成氣體，不會留下液體弄濕食物。\par (3) 乾冰的溫度比冰低得多，可令食物保持在較低溫度。',
    r'When chilled food is transported, dry ice (solid carbon dioxide) is sometimes used instead of ice. At atmospheric pressure dry ice changes directly from solid to gas at $-78.5$ °C. Which of the following are advantages of using dry ice?\par (1) Dry ice absorbs latent heat from the food when it sublimes.\par (2) Dry ice turns directly into gas and leaves no liquid to wet the food.\par (3) Dry ice is much colder than ice, so it can keep the food at a lower temperature.',
    st('123'), [st('12'), st('13'), st('1')], 'D',
    r'昇華要吸收潛熱 (1)；乾冰直接變成氣體，不會像冰熔化後留下水 (2)；$-78.5$ °C 遠低於 0 °C，可令食物更冷 (3)。三項都正確。',
    r'Sublimation absorbs latent heat (1); dry ice becomes gas directly, leaving no water as melting ice does (2); $-78.5$ °C is far below 0 °C, so the food can be kept colder (3). All three are correct.'))

# A16 中
Q.append(mc(2,
    r'冷氣機開動時，常有水從排水管滴出。這些水主要來自',
    r'When an air conditioner is running, water often drips from its drain pipe. This water mainly comes from',
    ('室內空氣中的水蒸氣在冷的管道上凝結', 'water vapour in the room air condensing on the cold pipes'),
    [('致冷劑凝結成水', 'the refrigerant condensing into water'),
     ('冷氣機內水箱漏出的水', 'water leaking from a water tank inside the air conditioner'),
     ('冷管上的冰昇華', 'ice on the cold pipes subliming')], 'B',
    r'冷氣機內的管道很冷，室內空氣經過時，空氣中的水蒸氣在管道上凝結成水滴，經排水管流走。致冷劑在密封管道內循環，不是水；昇華是固態直接變氣態，不會產生液態水。',
    r'The pipes inside are very cold; when room air passes over them, water vapour in the air condenses into droplets, which drain away. The refrigerant circulates in sealed pipes and is not water; sublimation turns solid directly into gas and produces no liquid water.'))

# A17 難 two-step
m_min, lr, mw = 6.0e-3, 1.8e5, 0.50
Pw = m_min * lr / 60
tmin = mw * LF / Pw / 60
gz, ge = given(GF)
Q.append(mc(3,
    r'雪櫃冷凍格內的管道中，每分鐘有 6.0 g 致冷劑汽化，致冷劑的汽化比潛熱為 $1.8\times10^{5}$ J kg$^{-1}$。把一盤 0.50 kg、0 °C 的水放入冷凍格。假設致冷劑吸收的熱量全部來自這盤水，要多少時間才能令水全部凝固成 0 °C 的冰？' + '\\par ' + gz,
    r'In the pipes of a freezer, 6.0 g of refrigerant vaporizes every minute. The specific latent heat of vaporization of the refrigerant is $1.8\times10^{5}$ J kg$^{-1}$. A tray of 0.50 kg of water at 0 °C is put into the freezer. Assuming that all the heat absorbed by the refrigerant comes from this water, how long does it take for all the water to freeze into ice at 0 °C?' + '\\par ' + ge,
    '%s min' % sf(tmin), ['%s min' % sf(tmin * 60), '%s min' % sf(mw * LV / Pw / 60), '%s min' % sf(tmin / 60)], 'A',
    r'吸熱速率 $P=\dfrac{0.0060\times1.8\times10^{5}}{60}=%s$ W；$t=\dfrac{ml_f}{P}=\dfrac{0.50\times3.34\times10^{5}}{%s}=%s$ s $=%s$ min。B：求得的秒數沒有換算成分鐘；C：用了水的汽化比潛熱；D：秒轉分鐘時多除了一次 60。' % (sf(Pw), sf(Pw), sf(tmin * 60), sf(tmin)),
    r'Rate of heat absorption $P=\dfrac{0.0060\times1.8\times10^{5}}{60}=%s$ W; $t=\dfrac{ml_f}{P}=\dfrac{0.50\times3.34\times10^{5}}{%s}=%s$ s $=%s$ min. B: the time in seconds not converted to minutes; C: latent heat of vaporization of water used; D: divided by 60 once too often.' % (sf(Pw), sf(Pw), sf(tmin * 60), sf(tmin))))

# =====================================================================
# 蒸發與沸騰（evap）SQ 20
# =====================================================================
T = 'evap'

# ES1 易 fig wet/dry
Q.append(sq(1,
    r'兩支相同的溫度計 X 和 Y 掛在課室內。Y 的玻璃泡包着一塊濕布，濕布的下端浸在一小杯水中，如圖 1 所示。課室的溫度是 28 °C。',
    r'Two identical thermometers X and Y hang in a classroom. The bulb of Y is wrapped in a wet cloth whose lower end dips into a small cup of water, as shown in Figure 1. The classroom is at 28 °C.',
    [P(1, 1, r'哪一支溫度計的讀數較低？', r'Which thermometer has the lower reading?',
       r'Y', r'Y', '1'),
     P(2, 3, r'以分子運動解釋 (a) 的答案。', r'Explain your answer to (a) in terms of the motion of molecules.',
       r'濕布上動能較大的水分子逃離水面（蒸發）(1)；餘下的水分子平均動能減少，溫度下降，水從玻璃泡吸收能量，所以 Y 的讀數較低 (1)。',
       r'The more energetic water molecules on the cloth escape from the surface (evaporation) (1); the average kinetic energy of the remaining molecules decreases, so the water cools and takes energy from the bulb, giving Y a lower reading (1).', '1+1'),
     P(1, 2, r'若課室的空氣變得較潮濕（溫度不變），兩支溫度計讀數的相差會增大、減小還是不變？', r'If the air in the classroom becomes more humid (at the same temperature), will the difference between the two readings increase, decrease or stay the same?',
       r'減小（蒸發較慢）。', r'Decrease (evaporation is slower).', '1'),
     P(1, 2, r'若開動風扇吹向兩支溫度計，X 的讀數會怎樣？', r'If a fan blows air onto both thermometers, what happens to the reading of X?',
       r'不變（X 是乾的，沒有蒸發，仍讀室溫 28 °C）。', r'It stays the same (X is dry, no evaporation, still reads the room temperature 28 °C).', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_wetdry)))

# ES2 中 table: fan vs still air
t_ = [0, 5, 10, 15, 20]
ma = [250.0 - 0.24 * x for x in t_]
mb = [250.0 - 0.60 * x for x in t_]
ra, rb = 0.24, 0.60
Pb = rb * 1e-3 * LVR / 60
tz = table([('時間 / min', [str(x) for x in t_]), ('甲：靜止空氣 / g', ['%.1f' % v for v in ma]), ('乙：用風扇吹 / g', ['%.1f' % v for v in mb])], cw=1.1, hw=3.4)
te = table([('time / min', [str(x) for x in t_]), ('A: still air / g', ['%.1f' % v for v in ma]), ('B: with fan / g', ['%.1f' % v for v in mb])], cw=1.1, hw=3.4)
gz, ge = given(GR)
Q.append(sq(2,
    r'一名學生把兩個相同的碟各盛 250.0 g、相同溫度的水，分別放在兩個電子秤上。碟甲放在靜止的空氣中，碟乙用風扇吹向水面。表 1 顯示兩個電子秤的讀數（已扣除碟的質量）。' + gz,
    r'A student puts 250.0 g of water at the same temperature into each of two identical dishes and places them on two electronic balances. Dish A is in still air and a fan blows across the surface of dish B. Table 1 shows the readings of the balances (with the mass of the dish subtracted). ' + ge,
    [P(2, 2, r'求兩碟水的蒸發速率（以 g min$^{-1}$ 表示）。', r'Find the rate of evaporation of the water in each dish (in g min$^{-1}$).',
       r'甲：$\dfrac{250.0-245.2}{20}=0.24$ g min$^{-1}$ (1)；乙：$\dfrac{250.0-238.0}{20}=0.60$ g min$^{-1}$ (1)',
       r'A: $\dfrac{250.0-245.2}{20}=0.24$ g min$^{-1}$ (1); B: $\dfrac{250.0-238.0}{20}=0.60$ g min$^{-1}$ (1)', '1+1'),
     P(2, 3, r'求碟乙的水因蒸發而失去能量的速率。', r'Find the rate at which the water in dish B loses energy by evaporation.',
       r'$P=\dfrac{ml}{t}=\dfrac{0.60\times10^{-3}\times2.4\times10^{6}}{60}$ (1M) $=%s$ W (1A)' % sf(Pb),
       r'$P=\dfrac{ml}{t}=\dfrac{0.60\times10^{-3}\times2.4\times10^{6}}{60}$ (1M) $=%s$ W (1A)' % sf(Pb), '1M+1A'),
     P(2, 3, r'解釋為何風扇令水蒸發得較快。', r'Explain why the fan makes the water evaporate faster.',
       r'風把水面附近的水蒸氣吹走 (1)，返回水面的水分子減少，淨蒸發速率增加 (1)。',
       r'The wind carries away the water vapour near the surface (1), so fewer molecules return to the water and the net rate of evaporation increases (1).', '1+1')],
    cap_zh='表 1', cap_en='Table 1', fig_zh=tz, fig_en=te))

# ES3 易 fig boil vs evap
Q.append(sq(1,
    r'圖 1 中，燒杯 P 內的水放在電熱板上加熱，水內不斷形成氣泡；燒杯 Q 內的水放在室溫的桌上，水量慢慢減少。',
    r'In Figure 1, the water in beaker P is heated on a hot plate and bubbles keep forming in the water; the water in beaker Q is left on a bench at room temperature and its amount slowly decreases.',
    [P(2, 2, r'寫出 P 和 Q 中水由液態變成氣態的過程名稱。', r'Name the process by which water changes from liquid to gas in P and in Q.',
       r'P：沸騰 (1)；Q：蒸發 (1)', r'P: boiling (1); Q: evaporation (1)', '1+1'),
     P(2, 2, r'分別說明兩個過程在水的哪一部分發生。', r'State where in the water each process takes place.',
       r'沸騰：在整個液體內（包括內部）(1)；蒸發：只在水面 (1)。', r'Boiling: throughout the liquid (including inside) (1); evaporation: only at the surface (1).', '1+1'),
     P(1, 2, r'P 中溫度計的讀數是 100 °C。若電熱板的功率加大，讀數會否上升？', r'The thermometer in P reads 100 °C. If the power of the hot plate is increased, will the reading rise?',
       r'不會；水沸騰時溫度保持在沸點，額外的能量只令水較快汽化。', r'No; during boiling the temperature stays at the boiling point; the extra energy only makes the water vaporize faster.', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_boil)))

# ES4 中 covered / uncovered cooling graph
def _cool(tau):
    return [(i * 0.5, 25 + 55 * math.exp(-i * 0.5 / tau)) for i in range(41)]


def fig_lid(L):
    xl = {'zh': '時間 $t$ / min', 'en': 'time $t$ / min'}[L]
    yl = {'zh': '水溫 $\\theta$ / °C', 'en': 'water temperature $\\theta$ / °C'}[L]
    g, X, Y = graph(xl, yl, 0, 20, 20, [(i * 4, str(i * 4)) for i in range(6)], 40, 80, 20,
                    [(40 + i * 10, str(40 + i * 10)) for i in range(5)], curves=[(_cool(40), 'thick'), (_cool(25), 'thick')], cell=0.3)
    ex = r'\node[right] at (%.3f,%.3f) {P};' % (X(20), Y(25 + 55 * math.exp(-20 / 40)))
    ex += r'\node[right] at (%.3f,%.3f) {Q};' % (X(20), Y(25 + 55 * math.exp(-20 / 25)))
    return g.replace(END, ex + END)


thX = 25 + 55 * math.exp(-10 / 40)
thY = 25 + 55 * math.exp(-10 / 25)
dth = thX - thY
Qe4 = 2.0e-3 * 2.3e6
Q.append(sq(2,
    r'兩個相同的燒杯 X 和 Y 各盛 0.20 kg、80 °C 的水，放在 25 °C 的房間內。X 蓋上緊密的蓋，Y 沒有蓋。圖 1 顯示兩杯水的溫度 $\theta$ 隨時間 $t$ 的變化。已知：水在 60–80 °C 時的汽化比潛熱約為 $2.3\times10^{6}$ J kg$^{-1}$。',
    r'Two identical beakers X and Y each contain 0.20 kg of water at 80 °C and are placed in a room at 25 °C. X is covered with a tight lid and Y is uncovered. Figure 1 shows how the temperature $\theta$ of the water in each beaker varies with time $t$. Given: specific latent heat of vaporization of water at 60–80 °C is about $2.3\times10^{6}$ J kg$^{-1}$.',
    [P(2, 3, r'哪一條曲線（P 或 Q）代表燒杯 Y？解釋你的答案。', r'Which curve (P or Q) represents beaker Y? Explain your answer.',
       r'Q (1)；Y 的水面外露，水蒸發時從水帶走（汽化）潛熱，所以冷卻得較快 (1)。',
       r'Q (1); the water surface of Y is exposed, and evaporation removes (latent) heat of vaporization from the water, so it cools faster (1).', '1+1'),
     P(1, 1, r'由圖 1 讀出 $t=10$ min 時兩杯水的溫度差。', r'From Figure 1, read the difference in temperature of the two beakers of water at $t=10$ min.',
       r'約 %s °C（%d–%d °C）' % (sf(dth, 1), round(dth) - 1, round(dth) + 1), r'About %s °C (%d–%d °C)' % (sf(dth, 1), round(dth) - 1, round(dth) + 1), '1'),
     P(2, 3, r'在首 10 分鐘內，Y 的水的質量比 X 多減少了 2.0 g。估算這些水蒸發時從 Y 的水帶走的能量。', r'In the first 10 minutes, the mass of water in Y decreases by 2.0 g more than that in X. Estimate the energy removed from the water in Y by the evaporation of this water.',
       r'$Q=ml=0.0020\times2.3\times10^{6}$ (1M) $=%s$ J (1A)' % sf(Qe4), r'$Q=ml=0.0020\times2.3\times10^{6}$ (1M) $=%s$ J (1A)' % sf(Qe4), '1M+1A'),
     P(1, 2, r'若用風扇吹向 Y 的水面重做實驗，Y 的曲線會有甚麼改變？', r'If the experiment is repeated with a fan blowing across the water surface of Y, how will the curve for Y change?',
       r'曲線較陡（溫度下降得較快），因為風令蒸發加快。', r'The curve is steeper (the temperature falls faster) because the wind speeds up evaporation.', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_lid)))

# ES5 難 insulated cup
M, m = 0.30, 4.5e-3
Qe = m * LVR
dT = Qe / (M * C_W)
gz, ge = given(GR, GC)
Q.append(sq(3,
    r'一個沒有蓋的隔熱杯盛有 0.30 kg、50 °C 的水，放在 25 °C 的房間內。20 分鐘後，杯中的水的質量減少了 4.5 g。' + gz,
    r'An uncovered heat-insulated cup contains 0.30 kg of water at 50 °C in a room at 25 °C. After 20 minutes the mass of water in the cup has decreased by 4.5 g. ' + ge,
    [P(2, 2, r'求這 4.5 g 水蒸發所吸收的能量。', r'Find the energy absorbed by the 4.5 g of water as it evaporates.',
       r'$Q=ml=4.5\times10^{-3}\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sf(Qe), r'$Q=ml=4.5\times10^{-3}\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sf(Qe), '1M+1A'),
     P(2, 3, r'假設蒸發所需的能量全部來自杯中的水，並略去水質量的改變，估計水溫下降多少。', r'Assuming that all the energy for evaporation comes from the water in the cup, and neglecting the change in mass, estimate the fall in temperature of the water.',
       r'$\Delta T=\dfrac{Q}{Mc}=\dfrac{%s}{0.30\times4200}$ (1M) $=%s$ °C (1A)' % (sf(Qe), sf(dT)), r'$\Delta T=\dfrac{Q}{Mc}=\dfrac{%s}{0.30\times4200}$ (1M) $=%s$ °C (1A)' % (sf(Qe), sf(dT)), '1M+1A'),
     P(1, 2, r'實際量得水溫下降比 (b) 的估計值大。提出一個原因。', r'The measured fall in temperature is larger than the estimate in (b). Suggest one reason.',
       r'水溫高於室溫，水亦透過傳導／對流／輻射（例如由水面）把熱量散失到房間。', r'The water is hotter than the room, so it also loses heat to the room by conduction/convection/radiation (e.g. from the surface).', '1'),
     P(2, 3, r'以分子運動解釋為何蒸發會令杯中的水溫下降。', r'Explain in terms of molecular motion why evaporation lowers the temperature of the water.',
       r'只有動能較大的分子能逃離水面 (1)；餘下分子的平均動能減少，而溫度與分子平均動能有關，所以水溫下降 (1)。',
       r'Only molecules with larger kinetic energies can escape from the surface (1); the average kinetic energy of the remaining molecules decreases, and temperature is related to the average kinetic energy, so the temperature falls (1).', '1+1')]))

# ES6 易 design surface area
Q.append(sq(1,
    r'一名學生想探究水面面積對水的蒸發速率的影響。她有三個不同闊度的碟、一個電子秤、量筒及秒錶。',
    r'A student wants to investigate how the surface area of water affects its rate of evaporation. She has three dishes of different widths, an electronic balance, a measuring cylinder and a stopwatch.',
    [P(2, 2, r'寫出兩個需要保持不變的因素。', r'State two factors that should be kept constant.',
       r'任何兩項：水的起始質量／水溫／放置地點（相同空氣流動、濕度）／量度時間 (1+1)', r'Any two: initial mass of water / water temperature / location (same air movement and humidity) / time of measurement (1+1)', '1+1'),
     P(2, 3, r'描述她應如何量度每碟水的蒸發速率。', r'Describe how she should measure the rate of evaporation of the water in each dish.',
       r'把盛水的碟放在電子秤上，記錄起始讀數 (1)；經過一段相同時間（例如 30 分鐘）後再記錄讀數，質量減少除以時間即為蒸發速率 (1)。',
       r'Put each dish of water on the balance and record the initial reading (1); after the same time interval (e.g. 30 minutes) record the reading again; the decrease in mass divided by the time gives the rate (1).', '1+1'),
     P(1, 1, r'預測實驗結果。', r'Predict the result of the experiment.',
       r'水面面積愈大，蒸發速率愈大。', r'The larger the surface area, the higher the rate of evaporation.', '1')]))

# ES7 中 hiker sweat
m, t = 0.75, 1.5 * 3600
Qh = m * LVR
Ph = Qh / t
gz, ge = given(GB)
Q.append(sq(2,
    r'一名行山人士在一個乾爽的日子行山 1.5 小時，期間有 0.75 kg 汗水從皮膚蒸發。' + gz,
    r'A hiker walks for 1.5 hours on a dry day, and 0.75 kg of sweat evaporates from his skin. ' + ge,
    [P(2, 2, r'求汗水蒸發從身體帶走的能量。', r'Find the energy removed from his body by the evaporating sweat.',
       r'$Q=ml=0.75\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sci(Qh), r'$Q=ml=0.75\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sci(Qh), '1M+1A'),
     P(1, 2, r'求汗水帶走能量的平均速率。', r'Find the average rate at which the sweat removes energy.',
       r'$P=\dfrac{%s}{1.5\times3600}=%s$ W' % (sci(Qh), sf(Ph)), r'$P=\dfrac{%s}{1.5\times3600}=%s$ W' % (sci(Qh), sf(Ph)), '1A'),
     P(2, 3, r'在一個潮濕的日子，他以相同速度行同一條路線，雖然流的汗較多，但很多汗水從皮膚滴下。解釋為何他會感到較熱。',
       r'On a humid day he walks the same route at the same speed. Although he sweats more, much of the sweat drips off his skin. Explain why he feels hotter.',
       r'空氣潮濕，汗水蒸發得較慢 (1)；滴下的汗水沒有從皮膚吸收汽化潛熱，所以帶走的能量較少，體溫較難下降 (1)。',
       r'The humid air makes the sweat evaporate more slowly (1); sweat that drips off does not take latent heat of vaporization from the skin, so less energy is removed and his body cannot cool down so well (1).', '1+1')]))

# ES8 中 clay pot fig
m = 0.12
Qp = m * LVR
gz, ge = given(GR)
Q.append(sq(2,
    r'圖 1 所示為一個沒有上釉的瓦缸，缸壁有很多微細小孔。缸內的食水慢慢滲到外壁。在乾爽的天氣下，缸內的水會比室溫低幾度。' + gz,
    r'Figure 1 shows an unglazed clay pot with many tiny pores in its wall. The drinking water inside slowly seeps to the outside surface. In dry weather the water inside stays a few degrees below room temperature. ' + ge,
    [P(2, 3, r'解釋為何缸內的水會比室溫低。', r'Explain why the water inside is cooler than the room.',
       r'滲到外壁的水蒸發，需要吸收潛熱 (1)；能量來自瓦缸及缸內的水，所以缸內水溫下降至低於室溫 (1)。',
       r'The water on the outside surface evaporates and needs latent heat (1); the energy comes from the pot and the water inside, so the water inside cools below room temperature (1).', '1+1'),
     P(2, 2, r'一日內有 0.12 kg 水從外壁蒸發。求這些水蒸發所吸收的能量。', r'In one day, 0.12 kg of water evaporates from the outside surface. Find the energy absorbed by this water as it evaporates.',
       r'$Q=ml=0.12\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sci(Qp), r'$Q=ml=0.12\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sci(Qp), '1M+1A'),
     P(1, 2, r'為甚麼瓦缸在潮濕的天氣下致冷效果較差？', r'Why does the pot cool the water less well in humid weather?',
       r'空氣潮濕，外壁的水蒸發得較慢，每秒吸收的能量較少。', r'In humid air the water on the outside evaporates more slowly, so less energy is absorbed per second.', '1'),
     P(1, 2, r'建議把瓦缸放在甚麼地方，令缸內的水更涼。', r'Suggest where the pot should be placed to keep the water cooler.',
       r'放在通風（有風）而陰涼的地方。', r'In a shady place with good air flow (breezy).', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_pot)))

# ES9 難 ether freezes water
mw, th0 = 2.0e-3, 20
Qw = mw * C_W * th0 + mw * LF
le = 3.8e5
me = Qw / le
gz, ge = given(GC, GF)
Q.append(sq(3,
    r'一個小燒杯盛有乙醚，放在一塊木塊上，燒杯與木塊之間有薄薄一層 20 °C 的水，如圖 1 所示。一名學生用一條管把空氣吹入乙醚。一段時間後，燒杯底下的水凝固成冰，燒杯黏在木塊上。乙醚的汽化比潛熱 $=3.8\times10^{5}$ J kg$^{-1}$。' + gz,
    r'A small beaker containing ether stands on a wooden block, with a thin layer of water at 20 °C between the beaker and the block, as shown in Figure 1. A student blows air into the ether through a tube. After some time the water under the beaker freezes and the beaker sticks to the block. Specific latent heat of vaporization of ether $=3.8\times10^{5}$ J kg$^{-1}$. ' + ge,
    [P(2, 3, r'解釋為何乙醚的溫度會下降。', r'Explain why the temperature of the ether falls.',
       r'乙醚迅速蒸發，動能較大的分子逃逸 (1)；餘下乙醚分子的平均動能減少，溫度下降（蒸發所需的潛熱來自乙醚本身）(1)。',
       r'The ether evaporates rapidly; the more energetic molecules escape (1); the average kinetic energy of the remaining molecules decreases, so the temperature falls (the latent heat comes from the ether itself) (1).', '1+1'),
     P(1, 2, r'說明吹入空氣如何幫助乙醚更快冷卻。', r'State how blowing air in helps the ether cool faster.',
       r'氣泡增加乙醚的表面面積／把乙醚蒸氣帶走，令蒸發加快。', r'The bubbles increase the surface area of the ether / carry away the ether vapour, so evaporation is faster.', '1'),
     P(2, 3, r'燒杯底下的水質量為 2.0 g。求這些水由 20 °C 變成 0 °C 的冰所放出的能量。', r'The mass of water under the beaker is 2.0 g. Find the energy given out by this water when it changes from 20 °C into ice at 0 °C.',
       r'$Q=mc\Delta T+ml_f=0.0020\times4200\times20+0.0020\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sf(Qw),
       r'$Q=mc\Delta T+ml_f=0.0020\times4200\times20+0.0020\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sf(Qw), '1M+1A'),
     P(2, 3, r'求最少要有多少乙醚蒸發，並說明為何實際蒸發的乙醚會比這個數值多。', r'Find the minimum mass of ether that must evaporate, and state why the actual mass of ether evaporated is more than this.',
       r'$m=\dfrac{%s}{3.8\times10^{5}}=%s$ kg（約 %s g）(1)；乙醚亦要令燒杯及自身降溫，並會從空氣／木塊吸收熱量 (1)。' % (sf(Qw), sci(me), sf(me * 1000, 2)),
       r'$m=\dfrac{%s}{3.8\times10^{5}}=%s$ kg (about %s g) (1); the ether also has to cool the beaker and itself, and gains heat from the air/block (1).' % (sf(Qw), sci(me), sf(me * 1000, 2)), '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_ether)))

# ES10 易 puddle
Q.append(sq(1,
    r'下雨後，操場上有一灘積水。數小時後，積水消失了，但期間氣溫只有約 25 °C。',
    r'After rain there is a puddle on the playground. A few hours later the puddle has disappeared, although the air temperature was only about 25 °C.',
    [P(1, 1, r'寫出積水消失的過程名稱。', r'Name the process by which the puddle disappears.',
       r'蒸發', r'Evaporation', '1'),
     P(2, 3, r'以分子運動解釋為何水在遠低於 100 °C 時仍可變成水蒸氣。', r'Explain in terms of molecular motion why water can change into water vapour far below 100 °C.',
       r'水分子的動能各有不同 (1)；在水面附近有部分分子的動能足以克服其他分子的吸引力而逃逸 (1)。',
       r'Water molecules have a range of kinetic energies (1); some molecules near the surface have enough kinetic energy to overcome the attraction of the others and escape (1).', '1+1'),
     P(2, 2, r'寫出兩種令積水較快消失的天氣情況。', r'State two weather conditions that make the puddle disappear faster.',
       r'任何兩項：氣溫較高／陽光猛烈；有風；空氣乾燥（濕度低）(1+1)', r'Any two: higher temperature / strong sunshine; windy; dry air (low humidity) (1+1)', '1+1')]))

# ES11 中 table lid
d_ = [0, 1, 2, 3]
mA = [100.0, 99.6, 99.5, 99.5]
mB = [100.0, 93.0, 86.0, 79.0]
QB = (mB[0] - mB[-1]) * 1e-3 * LVR
tz = table([('時間 / 日', [str(x) for x in d_]), ('杯 A（加蓋）/ g', ['%.1f' % v for v in mA]), ('杯 B（沒有蓋）/ g', ['%.1f' % v for v in mB])], cw=1.2, hw=3.6)
te = table([('time / day', [str(x) for x in d_]), ('cup A (lid) / g', ['%.1f' % v for v in mA]), ('cup B (no lid) / g', ['%.1f' % v for v in mB])], cw=1.2, hw=3.6)
gz, ge = given(GR)
Q.append(sq(2,
    r'兩個相同的杯各盛 100.0 g 水，放在同一房間內。杯 A 蓋上密封的蓋，杯 B 沒有蓋。表 1 顯示每日量得杯中水的質量。' + gz,
    r'Two identical cups each contain 100.0 g of water and are left in the same room. Cup A is covered with an airtight lid; cup B is uncovered. Table 1 shows the mass of water in each cup measured every day. ' + ge,
    [P(1, 2, r'求杯 B 中水的平均蒸發速率（以 g 每日表示）。', r'Find the average rate of evaporation of the water in cup B (in g per day).',
       r'$\dfrac{100.0-79.0}{3}=7.0$ g 每日', r'$\dfrac{100.0-79.0}{3}=7.0$ g per day', '1'),
     P(2, 3, r'杯 A 中水的質量在第 2 日後不再減少。解釋原因。', r'The mass of water in cup A stops decreasing after day 2. Explain why.',
       r'杯內空氣的水蒸氣增加（變得飽和）(1)；每秒返回水面的水分子數目等於離開的數目，淨蒸發為零 (1)。',
       r'The air in the cup gains water vapour (becomes saturated) (1); the number of molecules returning to the water per second equals the number leaving, so there is no net evaporation (1).', '1+1'),
     P(2, 2, r'求杯 B 中的水在 3 日內因蒸發而吸收的能量。', r'Find the energy absorbed by the water in cup B through evaporation in the 3 days.',
       r'$Q=ml=0.021\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sci(QB), r'$Q=ml=0.021\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sci(QB), '1M+1A')],
    cap_zh='表 1', cap_en='Table 1', fig_zh=tz, fig_en=te))

# ES12 中 cold can condensation
mc_ = 0.60e-3
Qc = mc_ * LVR
gz, ge = given(GR)
Q.append(sq(2,
    r'從雪櫃取出一罐 5 °C 的密封汽水，放在潮濕的房間中。不久，罐的外壁出現很多小水點，如圖 1 所示。' + gz,
    r'A sealed can of soft drink at 5 °C is taken out of a refrigerator and placed in a humid room. Soon, many small droplets of water appear on the outside of the can, as shown in Figure 1. ' + ge,
    [P(1, 1, r'罐外壁的小水點從哪裏來？', r'Where do the droplets on the outside of the can come from?',
       r'空氣中的水蒸氣遇到冷的罐壁，凝結成水點。', r'Water vapour in the air meets the cold wall of the can and condenses into droplets.', '1'),
     P(1, 2, r'一名同學說：「水點是罐內的汽水滲出來的。」評論這說法。', r'A classmate says, "The droplets are soft drink that has leaked out of the can." Comment on this statement.',
       r'不正確；罐是密封的（水點是純水，不是汽水），水點是空氣中的水蒸氣凝結而成的。', r'Incorrect; the can is sealed (the droplets are pure water, not soft drink); they form from water vapour in the air condensing.', '1'),
     P(2, 3, r'在 10 分鐘內有 0.60 g 水蒸氣在罐壁上凝結。求水蒸氣凝結時放出的能量。', r'In 10 minutes, 0.60 g of water vapour condenses on the can. Find the energy given out as the water vapour condenses.',
       r'$Q=ml=0.00060\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sf(Qc), r'$Q=ml=0.00060\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sf(Qc), '1M+1A'),
     P(2, 3, r'解釋為何在潮濕的日子，罐內汽水升溫比在乾燥的日子快。', r'Explain why the soft drink in the can warms up faster on a humid day than on a dry day.',
       r'潮濕時空氣中的水蒸氣多，較多水蒸氣在罐壁上凝結 (1)；凝結時放出（汽化）潛熱，被罐及汽水吸收 (1)。',
       r'On a humid day there is more water vapour in the air, so more vapour condenses on the can (1); condensation gives out latent heat (of vaporization), which is absorbed by the can and the drink (1).', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_can)))

# ES13 難 table T vs rate
temps = [20, 40, 60, 80]
loss = [0.8, 2.4, 6.4, 16.0]
l80 = 2.31e6
P80 = loss[-1] * 1e-3 * l80 / 600
tz = table([('水溫 / °C', [str(x) for x in temps]), ('10 min 內減少的質量 / g', ['%.1f' % v for v in loss])], cw=1.2, hw=4.4)
te = table([('water temperature / °C', [str(x) for x in temps]), ('decrease in mass in 10 min / g', ['%.1f' % v for v in loss])], cw=1.2, hw=5.0)
Q.append(sq(3,
    r'一名學生用同一個碟盛水，用電熱器令水保持在不同溫度，量度 10 分鐘內水的質量減少（水面面積及房間情況不變）。結果如表 1 所示。',
    r'A student uses the same dish of water, kept at different temperatures by a heater, and measures the decrease in mass of the water in 10 minutes (same surface area and room conditions). The results are shown in Table 1.',
    [P(1, 2, r'描述水溫與蒸發速率的關係。', r'Describe the relationship between the water temperature and the rate of evaporation.',
       r'水溫愈高，蒸發速率愈大，而且增加得愈來愈快。', r'The higher the temperature, the higher the rate of evaporation, and it increases more and more rapidly.', '1'),
     P(2, 3, r'以分子運動解釋這個關係。', r'Explain this relationship in terms of molecular motion.',
       r'溫度愈高，水分子的平均動能愈大 (1)；有足夠動能克服吸引力而逃離水面的分子比例增加 (1)。',
       r'At a higher temperature the average kinetic energy of the molecules is larger (1); a greater proportion of molecules have enough energy to overcome the attraction and escape (1).', '1+1'),
     P(2, 3, r'水在 80 °C 時的汽化比潛熱為 $2.31\times10^{6}$ J kg$^{-1}$。求要令水保持在 80 °C，電熱器補充蒸發所失能量的最低功率。',
       r'At 80 °C the specific latent heat of vaporization of water is $2.31\times10^{6}$ J kg$^{-1}$. Find the minimum power of the heater needed to replace the energy lost by evaporation to keep the water at 80 °C.',
       r'$P=\dfrac{ml}{t}=\dfrac{0.0160\times2.31\times10^{6}}{10\times60}$ (1M) $=%s$ W (1A)' % sf(P80),
       r'$P=\dfrac{ml}{t}=\dfrac{0.0160\times2.31\times10^{6}}{10\times60}$ (1M) $=%s$ W (1A)' % sf(P80), '1M+1A'),
     P(1, 2, r'說明為何實際所需的電熱器功率比 (c) 的答案大。', r'State why the actual heater power needed is larger than the answer to (c).',
       r'熱水亦以傳導、對流及輻射把熱量散失到周圍（以及碟吸熱）。', r'The hot water also loses heat to the surroundings by conduction, convection and radiation (and heat is taken by the dish).', '1')],
    cap_zh='表 1', cap_en='Table 1', fig_zh=tz, fig_en=te))

# ES14 易 hair / swimming
Q.append(sq(1,
    r'一名學生游泳後從泳池走出來，身上濕透。當時有風，他立即感到很冷。回到更衣室後，他用風筒吹出熱風弄乾頭髮。',
    r'A student comes out of a swimming pool soaking wet. It is windy and he immediately feels very cold. In the changing room he dries his hair with hot air from a hair dryer.',
    [P(2, 3, r'解釋為何他走出泳池後感到很冷。', r'Explain why he feels very cold after coming out of the pool.',
       r'身上的水蒸發，從皮膚吸收潛熱 (1)；風把水蒸氣吹走，令蒸發加快，皮膚失去能量更快 (1)。',
       r'The water on his body evaporates and takes latent heat from his skin (1); the wind removes the vapour and speeds up evaporation, so his skin loses energy faster (1).', '1+1'),
     P(2, 2, r'寫出風筒令頭髮較快乾的兩個原因。', r'State two reasons why the hair dryer makes his hair dry faster.',
       r'熱風令水溫上升 (1)；流動的空氣把水蒸氣吹走 (1)（或：撥開頭髮增加外露面積）。',
       r'The hot air raises the temperature of the water (1); the moving air carries away the water vapour (1) (or: spreading the hair increases the exposed surface area).', '1+1')]))

# ES15 中 fig bottles
Q.append(sq(2,
    r'兩個相同的膠瓶 P 和 Q 盛有相同分量的水，放在同一窗台上。P 沒有蓋，Q 蓋上瓶蓋，如圖 1 所示。一星期後，P 的水位明顯下降，Q 的水位幾乎不變。',
    r'Two identical plastic bottles P and Q contain the same amount of water and are left on the same window sill. P is uncovered and Q is capped, as shown in Figure 1. After a week, the water level in P has fallen noticeably while that in Q has hardly changed.',
    [P(1, 2, r'寫出 P 的水位下降的原因。', r'State why the water level in P falls.',
       r'水蒸發，水蒸氣散失到空氣中。', r'Water evaporates and the vapour escapes into the air.', '1'),
     P(2, 3, r'Q 中的水分子仍然會離開水面。解釋為何 Q 的水位幾乎不變。', r'Water molecules in Q still leave the surface. Explain why the water level in Q hardly changes.',
       r'瓶內的水蒸氣不能散失，水蒸氣分子增多 (1)；每秒返回水面的分子數目與離開的相同，淨蒸發為零 (1)。',
       r'The vapour cannot escape, so the number of vapour molecules in the bottle increases (1); the number returning to the water per second equals the number leaving, so there is no net evaporation (1).', '1+1'),
     P(1, 2, r'打開 Q 的瓶蓋後放在風扇前，Q 的水位會怎樣？', r'If the cap of Q is removed and the bottle is placed in front of a fan, what will happen to the water level in Q?',
       r'開始下降（水蒸氣被吹走，蒸發加快）。', r'It starts to fall (the vapour is blown away and evaporation is faster).', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_bottles)))

# ES16 中 alcohol vs water
lw, le_ = 2.4e6, 8.5e5
Qw1, Qe1 = 1.0e-3 * lw, 1.0e-3 * le_
Q.append(sq(2,
    r'一名學生在手背上分別滴上 1.0 g 室溫的水和 1.0 g 室溫的酒精。室溫下水的汽化比潛熱為 $2.4\times10^{6}$ J kg$^{-1}$，酒精的為 $8.5\times10^{5}$ J kg$^{-1}$。',
    r'A student puts 1.0 g of water and 1.0 g of alcohol, both at room temperature, on the back of her hand at different spots. At room temperature the specific latent heat of vaporization of water is $2.4\times10^{6}$ J kg$^{-1}$ and that of alcohol is $8.5\times10^{5}$ J kg$^{-1}$.',
    [P(2, 3, r'求兩者完全蒸發時各自吸收的能量。', r'Find the energy absorbed by each when it evaporates completely.',
       r'水：$0.0010\times2.4\times10^{6}=%s$ J (1)；酒精：$0.0010\times8.5\times10^{5}=%s$ J (1)' % (sf(Qw1, 2), sf(Qe1, 2)),
       r'Water: $0.0010\times2.4\times10^{6}=%s$ J (1); alcohol: $0.0010\times8.5\times10^{5}=%s$ J (1)' % (sf(Qw1, 2), sf(Qe1, 2)), '1+1'),
     P(2, 3, r'酒精完全蒸發時吸收的能量較少，但她覺得滴酒精的位置冷得多。解釋原因。', r'The alcohol absorbs less energy in total, but she feels that the spot with alcohol is much colder. Explain why.',
       r'酒精蒸發得快得多 (1)；在短時間內每秒從皮膚吸收的能量較多，所以皮膚溫度下降得較多 (1)。',
       r'Alcohol evaporates much faster (1); it takes more energy per second from the skin in a short time, so the skin temperature falls more (1).', '1+1'),
     P(1, 2, r'酒精的沸點是 78 °C。解釋為何酒精在室溫下也會變成氣體。', r'The boiling point of alcohol is 78 °C. Explain why alcohol can change into gas at room temperature.',
       r'蒸發可在任何溫度發生，液面有部分分子有足夠動能逃逸。', r'Evaporation can occur at any temperature; some molecules at the surface have enough kinetic energy to escape.', '1')]))

# ES17 中 graph mass decrease
fz = fig_dm('zh', [([(0, 0), (40, 18)], '')], ymax=20, ny=10, tmax=60, nx=12, cell=0.45)
fe = fig_dm('en', [([(0, 0), (40, 18)], '')], ymax=20, ny=10, tmax=60, nx=12, cell=0.45)
rate = 18 / 40
P17 = rate * 1e-3 * LVR / 60
gz, ge = given(GR)
Q.append(sq(2,
    r'一碟水放在電子秤上，置於一個開了冷氣的房間內。圖 1 顯示水的質量減少 $\Delta m$ 隨時間 $t$ 的變化。實驗期間碟中水溫保持在 21 °C，比室溫 24 °C 低。' + gz,
    r'A dish of water stands on an electronic balance in an air-conditioned room. Figure 1 shows how the decrease in mass $\Delta m$ of the water varies with time $t$. During the experiment the water stays at 21 °C, below the room temperature of 24 °C. ' + ge,
    [P(2, 2, r'由圖 1 求水的蒸發速率（以 g min$^{-1}$ 表示）。', r'From Figure 1, find the rate of evaporation of the water (in g min$^{-1}$).',
       r'斜率 $=\dfrac{18}{40}$ (1M) $=%s$ g min$^{-1}$ (1A)' % sf(rate, 2), r'gradient $=\dfrac{18}{40}$ (1M) $=%s$ g min$^{-1}$ (1A)' % sf(rate, 2), '1M+1A'),
     P(2, 3, r'求水因蒸發而失去能量的速率。', r'Find the rate at which the water loses energy by evaporation.',
       r'$P=\dfrac{%s\times10^{-3}\times2.4\times10^{6}}{60}$ (1M) $=%s$ W (1A)' % (sf(rate, 2), sf(P17)), r'$P=\dfrac{%s\times10^{-3}\times2.4\times10^{6}}{60}$ (1M) $=%s$ W (1A)' % (sf(rate, 2), sf(P17)), '1M+1A'),
     P(2, 3, r'水溫低於室溫，但保持不變。解釋原因。', r'The water is below room temperature but its temperature stays constant. Explain why.',
       r'水溫低於室溫，熱量由房間流入水中 (1)；流入的速率等於蒸發帶走能量的速率（約 %s W），所以溫度不變 (1)。' % sf(P17),
       r'Since the water is below room temperature, heat flows into it from the room (1); this rate equals the rate of energy loss by evaporation (about %s W), so the temperature stays constant (1).' % sf(P17), '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=fz, fig_en=fe))

# ES18 易 kettle boiling
Q.append(sq(1,
    r'一名學生用一個透明的玻璃水壺在爐上煲水，並把溫度計放入水中。水沸騰時，水壺底部不斷形成大氣泡，氣泡升上水面後破裂。',
    r'A student boils water in a transparent glass kettle on a stove, with a thermometer in the water. When the water boils, large bubbles keep forming at the bottom, rising to the surface and bursting.',
    [P(1, 1, r'氣泡內主要是甚麼？', r'What do the bubbles mainly contain?',
       r'水蒸氣', r'Water vapour', '1'),
     P(2, 3, r'水沸騰期間溫度計讀數保持在 100 °C。爐子供給的能量用來做甚麼？', r'During boiling the thermometer reading stays at 100 °C. What is the energy supplied by the stove used for?',
       r'用來把水由液態變成氣態（汽化潛熱）(1)，用作克服分子間的吸引力／增加分子勢能，而不是增加分子動能，所以溫度不變 (1)。',
       r'It changes the water from liquid to gas (latent heat of vaporization) (1); it is used to overcome the attraction between molecules / increase their potential energy, not their kinetic energy, so the temperature stays the same (1).', '1+1'),
     P(1, 2, r'寫出沸騰與蒸發的一個分別。', r'State one difference between boiling and evaporation.',
       r'沸騰在整個液體內發生，蒸發只在液面發生／沸騰只在沸點發生，蒸發可在任何溫度發生。', r'Boiling occurs throughout the liquid, evaporation only at the surface / boiling occurs only at the boiling point, evaporation at any temperature.', '1')]))

# ES19 難 wet/dry table at 3 places
tz = table([('地點', ['甲', '乙', '丙']), ('乾溫度計讀數 / °C', ['32', '32', '28']), ('濕溫度計讀數 / °C', ['25', '31', '20'])], cw=1.2, hw=3.4)
te = table([('place', ['A', 'B', 'C']), ('dry thermometer / °C', ['32', '32', '28']), ('wet thermometer / °C', ['25', '31', '20'])], cw=1.2, hw=3.8)
Q.append(sq(3,
    r'一名學生在同一時間於三個地點用一支乾溫度計和一支濕溫度計（玻璃泡包着濕布）量度溫度，結果如表 1 所示。',
    r'A student measures the temperature at three places at the same time using a dry thermometer and a wet thermometer (bulb wrapped in a wet cloth). The results are shown in Table 1.',
    [P(2, 3, r'解釋為何濕溫度計的讀數比乾溫度計低。', r'Explain why the wet thermometer reads lower than the dry thermometer.',
       r'濕布上的水蒸發，需要吸收潛熱 (1)；能量來自玻璃泡，所以濕溫度計的溫度下降 (1)。',
       r'The water on the cloth evaporates and needs latent heat (1); the energy comes from the bulb, so the wet thermometer cools (1).', '1+1'),
     P(2, 3, r'哪一個地點的空氣最潮濕？解釋你的答案。', r'At which place is the air most humid? Explain your answer.',
       r'乙 (1)；兩支溫度計讀數只相差 1 °C，蒸發最慢，表示空氣中水蒸氣最多 (1)。',
       r'B (1); the two readings differ by only 1 °C, so evaporation is slowest, meaning the air contains the most water vapour (1).', '1+1'),
     P(1, 2, r'在哪一個地點，皮膚上的汗水蒸發得最快？', r'At which place does sweat on the skin evaporate fastest?',
       r'丙（讀數相差 8 °C，最大）', r'C (the difference, 8 °C, is the largest)', '1'),
     P(2, 3, r'甲和乙的氣溫相同，但在乙的人感到悶熱得多。解釋原因。', r'A and B have the same air temperature, but people at B feel much hotter and stuffier. Explain why.',
       r'乙的空氣潮濕，汗水蒸發得很慢 (1)；汗水從皮膚帶走能量的速率小，身體難以散熱 (1)。',
       r'The air at B is humid, so sweat evaporates very slowly (1); energy is removed from the skin at a low rate, so the body cannot lose heat easily (1).', '1+1')],
    cap_zh='表 1', cap_en='Table 1', fig_zh=tz, fig_en=te))
Q[-1]['zh'] = Q[-1]['zh'].replace(r'\par 下文中「甲、乙、丙」的英文版為 A、B、C。', '')

# ES20 中 fig dish vs cup
Q.append(sq(2,
    r'容器 X 和 Y 各盛 100 g、25 °C 的水，放在同一房間內，如圖 1 所示。',
    r'Containers X and Y each hold 100 g of water at 25 °C and are placed in the same room, as shown in Figure 1.',
    [P(1, 1, r'哪一個容器的水會較快蒸發完？', r'In which container will the water evaporate completely first?',
       r'X', r'X', '1'),
     P(2, 3, r'解釋 (a) 的答案。', r'Explain your answer to (a).',
       r'蒸發只在水面發生 (1)；X 的水面面積較大，每秒有較多水分子從水面逃逸 (1)。',
       r'Evaporation occurs only at the surface (1); X has a larger surface area, so more molecules escape from the surface per second (1).', '1+1'),
     P(2, 2, r'一名學生想用這兩個容器公平地比較水面面積的影響。除了水的質量和起始溫度外，寫出兩個她應保持相同的條件。',
       r'A student wants to use these containers for a fair test of the effect of surface area. Apart from the mass and initial temperature of the water, state two conditions she should keep the same.',
       r'任何兩項：放在同一位置（同樣的空氣流動）／相同濕度／相同量度時間／容器材料相同（或：遠離熱源及陽光）(1+1)',
       r'Any two: same location (same air movement) / same humidity / same measuring time / containers of the same material (or: away from heat sources and sunlight) (1+1)', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_dishcup)))

# =====================================================================
# 物態改變的應用（app）SQ 10
# =====================================================================
T = 'app'

# AS1 易 pressure cooker fig
Q.append(sq(1,
    r'圖 1 所示為一個壓力鍋。鍋蓋與鍋身之間有密封膠圈，鍋蓋上有壓力閥。煮食時鍋內的氣壓高於大氣壓。',
    r'Figure 1 shows a pressure cooker. There is a rubber seal between the lid and the pot, and a pressure valve on the lid. During cooking the pressure inside is higher than atmospheric pressure.',
    [P(1, 2, r'鍋內的水沸騰時，溫度高於、等於還是低於 100 °C？', r'When the water inside boils, is its temperature higher than, equal to or lower than 100 °C?',
       r'高於 100 °C（氣壓較高，沸點較高）。', r'Higher than 100 °C (higher pressure, higher boiling point).', '1'),
     P(1, 2, r'解釋為何用壓力鍋煮食較快。', r'Explain why food cooks faster in a pressure cooker.',
       r'鍋內的水及蒸汽溫度較高，食物較快煮熟。', r'The water and steam inside are at a higher temperature, so food cooks faster.', '1'),
     P(1, 2, r'壓力閥有甚麼作用？', r'What is the purpose of the pressure valve?',
       r'當鍋內氣壓過高時放出蒸汽，防止氣壓過高而爆炸，並令鍋內氣壓（及沸點）保持穩定。', r'It releases steam when the pressure is too high, preventing an explosion and keeping the pressure (and boiling point) steady.', '1'),
     P(2, 3, r'解釋為何煮完後要先讓鍋內氣壓下降才打開鍋蓋。', r'Explain why the pressure inside must be lowered before the lid is opened after cooking.',
       r'鍋內的水溫高於 100 °C (1)；若突然打開，氣壓驟降至大氣壓，水立即猛烈沸騰，噴出蒸汽及熱水造成燙傷 (1)。',
       r'The water inside is above 100 °C (1); if the lid is opened suddenly, the pressure drops to atmospheric and the water boils violently at once, spraying steam and hot water that can cause burns (1).', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_cooker)))

# AS2 中 fridge fig
Pr, lr = 90, 2.0e5
mr = Pr * 60 / lr
Q.append(sq(2,
    r'圖 1 所示為雪櫃的簡化示意圖。致冷劑在 P（冷凍格內的管道）、Q（雪櫃背面的管道）及壓縮機 R 之間循環流動。致冷劑的汽化比潛熱為 $2.0\times10^{5}$ J kg$^{-1}$。',
    r'Figure 1 shows a simplified diagram of a refrigerator. The refrigerant circulates through P (the pipes in the freezer), Q (the pipes at the back) and the compressor R. The specific latent heat of vaporization of the refrigerant is $2.0\times10^{5}$ J kg$^{-1}$.',
    [P(2, 3, r'在 P，致冷劑由液態變成氣態。解釋這如何令雪櫃內部變冷。', r'At P the refrigerant changes from liquid to gas. Explain how this cools the inside of the refrigerator.',
       r'致冷劑汽化需要吸收潛熱 (1)；熱量由雪櫃內部（食物及空氣）傳到致冷劑，所以內部變冷 (1)。',
       r'Vaporization of the refrigerant needs latent heat (1); heat flows from the inside (food and air) to the refrigerant, so the inside cools (1).', '1+1'),
     P(2, 3, r'在 Q，致冷劑發生甚麼物態改變？解釋為何雪櫃背面摸上去是暖的。', r'What change of state happens to the refrigerant at Q? Explain why the back of the refrigerator feels warm.',
       r'由氣態凝結成液態 (1)；凝結時放出潛熱，熱量傳到雪櫃背面及房間 (1)。',
       r'It condenses from gas to liquid (1); condensation gives out latent heat, which passes to the back of the refrigerator and the room (1).', '1+1'),
     P(2, 3, r'雪櫃每秒從內部吸收 90 J 熱量。求每分鐘有多少致冷劑在 P 汽化。', r'The refrigerator absorbs 90 J of heat from its inside every second. Find the mass of refrigerant vaporizing at P every minute.',
       r'$m=\dfrac{Pt}{l}=\dfrac{90\times60}{2.0\times10^{5}}$ (1M) $=%s$ kg（%s g）(1A)' % (sf(mr, 2), sf(mr * 1000, 2)),
       r'$m=\dfrac{Pt}{l}=\dfrac{90\times60}{2.0\times10^{5}}$ (1M) $=%s$ kg (%s g) (1A)' % (sf(mr, 2), sf(mr * 1000, 2)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_fridge)))

# AS3 中 cool box
mi, Pl = 0.80, 14
Qi = mi * LF
ti = Qi / Pl
gz, ge = given(GF, GC)
Q.append(sq(2,
    r'一名學生去野餐，把一個盛有 0.80 kg、0 °C 冰的冰袋放入保冷箱內。熱量由外面以平均 14 W 的速率流入保冷箱。' + gz,
    r'A student goes on a picnic and puts an ice pack containing 0.80 kg of ice at 0 °C into a cool box. Heat flows into the box from outside at an average rate of 14 W. ' + ge,
    [P(2, 2, r'求冰全部熔化成 0 °C 的水所需的能量。', r'Find the energy needed to melt all the ice into water at 0 °C.',
       r'$Q=ml_f=0.80\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sci(Qi), r'$Q=ml_f=0.80\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sci(Qi), '1M+1A'),
     P(2, 3, r'估計冰袋內的冰需要多少小時才全部熔化。', r'Estimate how many hours it takes for all the ice in the pack to melt.',
       r'$t=\dfrac{Q}{P}=\dfrac{%s}{14}=%s$ s (1M) $=%s$ h (1A)' % (sci(Qi), sci(ti), sf(ti / 3600, 2)),
       r'$t=\dfrac{Q}{P}=\dfrac{%s}{14}=%s$ s (1M) $=%s$ h (1A)' % (sci(Qi), sci(ti), sf(ti / 3600, 2)), '1M+1A'),
     P(2, 3, r'若改用 0.80 kg、0 °C 的冷水袋，冷水升溫至 8 °C 時只吸收多少能量？由此說明為何冰袋較好。',
       r'If a bag of 0.80 kg of cold water at 0 °C is used instead, how much energy does it absorb when it warms to 8 °C? Hence state why the ice pack is better.',
       r'$Q=0.80\times4200\times8=%s$ J (1)；遠少於冰熔化吸收的能量，冰袋可在 0 °C 保冷較長時間 (1)。' % sf(0.8 * 4200 * 8),
       r'$Q=0.80\times4200\times8=%s$ J (1); this is far less than the energy absorbed by melting ice, so the ice pack keeps things at 0 °C much longer (1).' % sf(0.8 * 4200 * 8), '1+1')]))

# AS4 中 steam iron
m, dT = 2.0e-3, 100 - 36
Q1 = m * LV
Q2 = m * C_W * dT
gz, ge = given(GV, GC)
Q.append(sq(2,
    r'一名學生用蒸汽熨斗燙衣服時，2.0 g、100 °C 的蒸汽噴到他的手指上，在皮膚上凝結，再冷卻至 36 °C。' + gz,
    r'While a student is ironing with a steam iron, 2.0 g of steam at 100 °C sprays onto his finger, condenses on the skin and then cools to 36 °C. ' + ge,
    [P(2, 2, r'求蒸汽凝結成 100 °C 的水時放出的能量。', r'Find the energy given out when the steam condenses into water at 100 °C.',
       r'$Q_1=ml_v=0.0020\times2.26\times10^{6}$ (1M) $=%s$ J (1A)' % sf(Q1), r'$Q_1=ml_v=0.0020\times2.26\times10^{6}$ (1M) $=%s$ J (1A)' % sf(Q1), '1M+1A'),
     P(2, 2, r'求凝結成的水由 100 °C 冷卻至 36 °C 時放出的能量。', r'Find the energy given out when this water cools from 100 °C to 36 °C.',
       r'$Q_2=mc\Delta T=0.0020\times4200\times64$ (1M) $=%s$ J (1A)' % sf(Q2), r'$Q_2=mc\Delta T=0.0020\times4200\times64$ (1M) $=%s$ J (1A)' % sf(Q2), '1M+1A'),
     P(2, 3, r'由此解釋為何被 100 °C 的蒸汽燙傷，比被相同質量的 100 °C 沸水燙傷嚴重得多。', r'Hence explain why a burn by steam at 100 °C is much more serious than a burn by the same mass of boiling water at 100 °C.',
       r'沸水只放出 $Q_2$ (1)；蒸汽除 $Q_2$ 外還放出大得多的凝結潛熱 $Q_1$（約為 $Q_2$ 的 %s 倍），所以皮膚吸收的能量多得多 (1)。' % sf(Q1 / Q2, 2),
       r'Boiling water gives out only $Q_2$ (1); steam gives out the much larger latent heat $Q_1$ (about %s times $Q_2$) as well, so the skin receives much more energy (1).' % sf(Q1 / Q2, 2), '1+1')]))

# AS5 易 sweat/fan
Q.append(sq(1,
    r'在炎熱的日子，人體會出汗。很多人亦會用風扇幫助散熱。',
    r'On hot days the human body sweats. Many people also use fans to help them keep cool.',
    [P(2, 3, r'解釋出汗如何令身體降溫。', r'Explain how sweating cools the body.',
       r'汗水在皮膚上蒸發 (1)，需要吸收潛熱，能量來自身體，所以體溫下降 (1)。', r'Sweat evaporates from the skin (1); it needs latent heat, which comes from the body, so the body cools (1).', '1+1'),
     P(1, 2, r'說明風扇如何加強散熱效果。', r'State how a fan improves the cooling.',
       r'風把皮膚附近的水蒸氣吹走，令汗水蒸發得更快。', r'The moving air carries away the water vapour near the skin, so sweat evaporates faster.', '1'),
     P(1, 2, r'說明為何在潮濕的日子，即使出很多汗，仍然覺得很熱。', r'State why, on a humid day, a person still feels hot even when sweating a lot.',
       r'空氣潮濕，汗水蒸發得很慢（多數滴下），帶走的熱量少。', r'In humid air sweat evaporates very slowly (most drips off), so little heat is removed.', '1')]))

# AS6 難 table boiling point vs pressure
pk = [101, 150, 200]
bp = [100, 111, 120]
mw = 1.2
Qa = mw * C_W * (bp[2] - 25)
Qb = mw * C_W * (bp[0] - 25)
tz = table([('氣壓 / kPa', [str(x) for x in pk]), ('水的沸點 / °C', [str(x) for x in bp])], cw=1.3, hw=3.0)
te = table([('pressure / kPa', [str(x) for x in pk]), ('boiling point of water / °C', [str(x) for x in bp])], cw=1.3, hw=4.4)
gz, ge = given(GC)
Q.append(sq(3,
    r'表 1 顯示水在不同氣壓下的沸點。一個壓力鍋煮食時，鍋內氣壓保持在 200 kPa。' + gz,
    r'Table 1 shows the boiling point of water at different pressures. During cooking, the pressure inside a pressure cooker is kept at 200 kPa. ' + ge,
    [P(1, 2, r'描述水的沸點與氣壓的關係。', r'Describe the relationship between the boiling point of water and the pressure.',
       r'氣壓愈高，水的沸點愈高。', r'The higher the pressure, the higher the boiling point.', '1'),
     P(2, 3, r'求把壓力鍋內 1.2 kg、25 °C 的水加熱至剛開始沸騰所需的能量。', r'Find the energy needed to heat 1.2 kg of water at 25 °C in the pressure cooker until it just starts to boil.',
       r'沸點 120 °C；$Q=1.2\times4200\times(120-25)$ (1M) $=%s$ J (1A)' % sci(Qa), r'Boiling point 120 °C; $Q=1.2\times4200\times(120-25)$ (1M) $=%s$ J (1A)' % sci(Qa), '1M+1A'),
     P(1, 2, r'在普通鍋中把同一份水加熱至沸騰所需的能量較少。為甚麼用壓力鍋煮食的總時間仍然較短？', r'Less energy is needed to bring the same water to the boil in an ordinary pot. Why is the total cooking time in the pressure cooker still shorter?',
       r'食物在 120 °C 下煮熟得快得多，節省的煮食時間遠多於多花的加熱時間。', r'Food cooks much faster at 120 °C, saving far more time than the extra heating takes.', '1'),
     P(2, 3, r'登山人士在高山上用普通鍋煮麪，發現很難煮熟。解釋原因。', r'A mountaineer cooks noodles in an ordinary pot high on a mountain and finds it hard to cook them properly. Explain why.',
       r'高山上氣壓較低，水的沸點低於 100 °C (1)；水沸騰後溫度不能再升高，麪在較低溫度下需要較長時間才煮熟 (1)。',
       r'The pressure is lower on a mountain, so water boils below 100 °C (1); once it boils its temperature cannot rise further, so the noodles take longer to cook at the lower temperature (1).', '1+1')],
    cap_zh='表 1', cap_en='Table 1', fig_zh=tz, fig_en=te))

# AS7 中 steamed buns
mb, cb, T0, T1 = 0.40, 2600, 25, 95
Qb_ = mb * cb * (T1 - T0)
per = LV + C_W * (100 - T1)
ms = Qb_ / per
gz, ge = given(GV, GC)
Q.append(sq(2,
    r'用蒸籠把 0.40 kg、25 °C 的包子蒸至 95 °C。包子的比熱容量為 2600 J kg$^{-1}$ °C$^{-1}$。100 °C 的蒸汽在包子表面凝結，凝結成的水冷卻至 95 °C。假設沒有其他熱量散失。' + gz,
    r'0.40 kg of buns at 25 °C are steamed to 95 °C in a steamer. The specific heat capacity of the buns is 2600 J kg$^{-1}$ °C$^{-1}$. Steam at 100 °C condenses on the buns and the condensed water cools to 95 °C. Assume there is no other heat loss. ' + ge,
    [P(2, 2, r'求包子吸收的能量。', r'Find the energy absorbed by the buns.',
       r'$Q=mc\Delta T=0.40\times2600\times70$ (1M) $=%s$ J (1A)' % sf(Qb_), r'$Q=mc\Delta T=0.40\times2600\times70$ (1M) $=%s$ J (1A)' % sf(Qb_), '1M+1A'),
     P(2, 3, r'求最少需要多少蒸汽。', r'Find the minimum mass of steam needed.',
       r'$m(2.26\times10^{6}+4200\times5)=%s$ (1M)；$m=%s$ kg（約 %s g）(1A)' % (sf(Qb_), sci(ms), sf(ms * 1000)),
       r'$m(2.26\times10^{6}+4200\times5)=%s$ (1M); $m=%s$ kg (about %s g) (1A)' % (sf(Qb_), sci(ms), sf(ms * 1000)), '1M+1A'),
     P(1, 2, r'解釋為何用 100 °C 的蒸汽加熱食物，比用 100 °C 的熱空氣快得多。', r'Explain why steam at 100 °C heats food much faster than hot air at 100 °C.',
       r'蒸汽在食物表面凝結時放出大量潛熱，熱空氣只能靠溫度差傳熱。', r'Steam gives out a large amount of latent heat when it condenses on the food; hot air can only transfer heat by its temperature difference.', '1')]))

# AS8 易 evaporative cooler fig
Q.append(sq(1,
    r'圖 1 所示為一部「冷風機」。水泵把水箱的水抽到濕墊頂部，令濕墊保持濕潤。風扇把室內熱而乾的空氣吸過濕墊，吹出較涼的空氣。',
    r'Figure 1 shows an evaporative air cooler. A pump lifts water from the tank to the top of a pad to keep it wet. A fan draws hot dry room air through the wet pad and blows out cooler air.',
    [P(2, 3, r'解釋為何吹出的空氣較涼。', r'Explain why the air blown out is cooler.',
       r'空氣流過濕墊時，濕墊上的水蒸發 (1)；蒸發所需的潛熱來自流過的空氣（及濕墊），所以空氣溫度下降 (1)。',
       r'As air passes through the pad, water on the pad evaporates (1); the latent heat needed comes from the passing air (and the pad), so the air cools (1).', '1+1'),
     P(1, 2, r'為甚麼水箱的水會漸漸減少？', r'Why does the water in the tank gradually decrease?',
       r'水不斷蒸發，以水蒸氣形式隨空氣吹出。', r'The water keeps evaporating and leaves with the air as water vapour.', '1'),
     P(1, 2, r'說明為何冷風機在潮濕的天氣效果較差。', r'State why the cooler works less well in humid weather.',
       r'空氣潮濕時水蒸發得較慢，從空氣吸收的熱量較少。', r'In humid air water evaporates more slowly, so less heat is taken from the air.', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_cooler)))

# AS9 難 cold spray
m, l_ = 3.0e-3, 3.6e5
Qc = m * l_
ms_, cs = 0.050, 3500
dTc = Qc / (ms_ * cs)
Q.append(sq(3,
    r'運動員扭傷足踝後，隊醫向傷處噴上 3.0 g「冷凍噴霧」的液體。液體在皮膚上全部迅速汽化。液體的汽化比潛熱 $=3.6\times10^{5}$ J kg$^{-1}$。',
    r'After an athlete sprains an ankle, the team doctor sprays 3.0 g of liquid from a "cold spray" onto the injury. The liquid vaporizes completely and rapidly on the skin. Specific latent heat of vaporization of the liquid $=3.6\times10^{5}$ J kg$^{-1}$.',
    [P(2, 2, r'求液體汽化所吸收的能量。', r'Find the energy absorbed by the liquid as it vaporizes.',
       r'$Q=ml=0.0030\times3.6\times10^{5}$ (1M) $=%s$ J (1A)' % sf(Qc), r'$Q=ml=0.0030\times3.6\times10^{5}$ (1M) $=%s$ J (1A)' % sf(Qc), '1M+1A'),
     P(2, 3, r'假設這些能量全部來自傷處附近 0.050 kg 的組織，組織的比熱容量為 3500 J kg$^{-1}$ °C$^{-1}$。估計組織溫度下降多少。', r'Assume that all this energy comes from 0.050 kg of tissue near the injury, whose specific heat capacity is 3500 J kg$^{-1}$ °C$^{-1}$. Estimate the fall in temperature of the tissue.',
       r'$\Delta T=\dfrac{%s}{0.050\times3500}$ (1M) $=%s$ °C (1A)' % (sf(Qc), sf(dTc)), r'$\Delta T=\dfrac{%s}{0.050\times3500}$ (1M) $=%s$ °C (1A)' % (sf(Qc), sf(dTc)), '1M+1A'),
     P(2, 3, r'若改為噴上 3.0 g 與噴霧液體溫度相同的水，降溫效果差得多。解釋原因。', r'If 3.0 g of water at the same temperature as the spray liquid were sprayed instead, the cooling would be much less. Explain why.',
       r'噴霧液體沸點很低，在皮膚上幾乎即時全部汽化，在短時間內吸收大量潛熱 (1)；水在皮膚上蒸發得很慢，每秒吸收的能量很少，身體亦有時間補充熱量 (1)。',
       r'The spray liquid has a very low boiling point and vaporizes almost at once, absorbing a lot of latent heat in a short time (1); water evaporates slowly from the skin, absorbing little energy per second, and the body has time to replace the heat (1).', '1+1')]))

# AS10 中 graph cool box temperature
pts = [(0, 12), (0.1, 8.5), (0.2, 5.5), (0.3, 3.3), (0.4, 1.8), (0.5, 0.9), (0.6, 0.35), (0.7, 0.1), (0.8, 0)]
pts += [(6.0, 0)] + [(6 + 0.25 * i, 9.0 * (1 - math.exp(-0.25 * i / 1.6))) for i in range(1, 17)]
mi = 1.2
Pf = mi * LF / ((6.0 - 0.8) * 3600)
xlz, xle = '時間 $t$ / h', 'time $t$ / h'
ylz, yle = '溫度 $\\theta$ / °C', 'temperature $\\theta$ / °C'
fz, _, _ = graph(xlz, ylz, 0, 10, 10, [(i * 2, str(i * 2)) for i in range(6)], -5, 15, 8, [(i * 5 - 5, str(i * 5 - 5).replace('-', '−')) for i in range(5)], curves=[(pts, 'thick')], cell=0.5)
fe, _, _ = graph(xle, yle, 0, 10, 10, [(i * 2, str(i * 2)) for i in range(6)], -5, 15, 8, [(i * 5 - 5, str(i * 5 - 5).replace('-', '−')) for i in range(5)], curves=[(pts, 'thick')], cell=0.5)
gz, ge = given(GF)
Q.append(sq(2,
    r'一名漁民把 1.2 kg、0 °C 的碎冰和一些鮮魚放入一個保冷箱。圖 1 顯示箱內溫度 $\theta$ 隨時間 $t$ 的變化。' + gz,
    r'A fisherman puts 1.2 kg of crushed ice at 0 °C and some fresh fish into a cool box. Figure 1 shows how the temperature $\theta$ inside the box varies with time $t$. ' + ge,
    [P(1, 2, r'解釋為何在 $t=0.8$ h 至 $t=6.0$ h 期間溫度保持在 0 °C。', r'Explain why the temperature stays at 0 °C from $t=0.8$ h to $t=6.0$ h.',
       r'冰正在熔化，吸收的熱量用作熔解潛熱，溫度不變。', r'The ice is melting; the heat absorbed is used as latent heat of fusion, so the temperature does not change.', '1'),
     P(2, 3, r'假設在這段期間冰剛好全部熔化，求熱量流入箱內的平均速率。', r'Assuming that the ice just melts completely during this period, find the average rate at which heat flows into the box.',
       r'$P=\dfrac{ml_f}{t}=\dfrac{1.2\times3.34\times10^{5}}{5.2\times3600}$ (1M) $=%s$ W (1A)' % sf(Pf), r'$P=\dfrac{ml_f}{t}=\dfrac{1.2\times3.34\times10^{5}}{5.2\times3600}$ (1M) $=%s$ W (1A)' % sf(Pf), '1M+1A'),
     P(1, 2, r'解釋為何在 $t=6.0$ h 之後溫度上升。', r'Explain why the temperature rises after $t=6.0$ h.',
       r'冰已全部熔化，流入的熱量令水、魚及空氣升溫。', r'All the ice has melted, so the heat flowing in now raises the temperature of the water, fish and air.', '1'),
     P(1, 2, r'建議一個方法令箱內保持 0 °C 較長時間。', r'Suggest one way to keep the box at 0 °C for longer.',
       r'加入更多碎冰／用隔熱較好的保冷箱／把箱放在陰涼處。', r'Add more crushed ice / use a better-insulated box / keep the box in the shade.', '1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=fz, fig_en=fe))

# =====================================================================
# 蒸發與沸騰（evap）S 13
# =====================================================================
T = 'evap'


def S2(diff, marks, lines, zh, en, az, ae, gv=None):
    if gv:
        gz, ge = given(*gv)
        zh, en = zh + gz, en + ' ' + ge
    return s(diff, marks, lines, zh, en, az, ae)


m = 15e-3
v = m * LVR
Q.append(S2(1, 2, 2, r'一名學生打完籃球後，有 15 g 汗水從皮膚蒸發。求汗水蒸發從身體帶走的能量。',
    r'After playing basketball, 15 g of sweat evaporates from a student\'s skin. Find the energy removed from the body by the evaporating sweat.'.replace("\\'", "'"),
    r'$Q=ml=0.015\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sci(v), r'$Q=ml=0.015\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sci(v), [GB]))

Qd = 1.2e5
v = Qd / LVR
Q.append(S2(1, 2, 2, r'晾在室內的一件濕毛巾乾透時，毛巾上的水蒸發共吸收了 $1.2\times10^{5}$ J 能量。求蒸發了的水的質量。',
    r'A wet towel hung indoors dries completely. The water evaporating from it absorbs a total of $1.2\times10^{5}$ J of energy. Find the mass of water that evaporated.',
    r'$m=\dfrac{Q}{l}=\dfrac{1.2\times10^{5}}{2.4\times10^{6}}$ (1M) $=%s$ kg（%s g）(1A)' % (sf(v, 2), sf(v * 1000, 2)),
    r'$m=\dfrac{Q}{l}=\dfrac{1.2\times10^{5}}{2.4\times10^{6}}$ (1M) $=%s$ kg (%s g) (1A)' % (sf(v, 2), sf(v * 1000, 2)), [GR]))

v = 3.6 * LVR / 3600
Q.append(S2(2, 2, 3, r'在一個炎熱的下午，一個小水池每小時有 3.6 kg 水從水面蒸發。求水池因蒸發而失去能量的平均速率。',
    r'On a hot afternoon, 3.6 kg of water evaporates from the surface of a small pond every hour. Find the average rate at which the pond loses energy by evaporation.',
    r'$P=\dfrac{ml}{t}=\dfrac{3.6\times2.4\times10^{6}}{3600}$ (1M) $=%s$ W (1A)' % sf(v), r'$P=\dfrac{ml}{t}=\dfrac{3.6\times2.4\times10^{6}}{3600}$ (1M) $=%s$ W (1A)' % sf(v), [GR]))

M, m = 0.15, 1.2e-3
v = m * LVR / (M * C_W)
Q.append(S2(2, 3, 3, r'一個隔熱的杯盛有 0.15 kg 水。杯口沒有蓋，一段時間內有 1.2 g 水蒸發。假設蒸發所需的能量全部來自杯中的水，並略去水質量的改變，求水溫的下降。',
    r'A heat-insulated cup contains 0.15 kg of water. The cup is uncovered and 1.2 g of water evaporates over a period of time. Assuming all the energy for evaporation comes from the water in the cup, and neglecting the change in mass, find the fall in temperature of the water.',
    r'$Q=0.0012\times2.4\times10^{6}=2880$ J (1M)；$\Delta T=\dfrac{2880}{0.15\times4200}$ (1M) $=%s$ °C (1A)' % sf(v),
    r'$Q=0.0012\times2.4\times10^{6}=2880$ J (1M); $\Delta T=\dfrac{2880}{0.15\times4200}$ (1M) $=%s$ °C (1A)' % sf(v), [GR, GC]))

M, cb, dT = 65, 3500, 0.50
v = M * cb * dT / LVR
Q.append(S2(2, 2, 3, r'一名 65 kg 的跑手體溫上升了。人體的平均比熱容量為 3500 J kg$^{-1}$ °C$^{-1}$。若只靠汗水蒸發，要令他的體溫下降 0.50 °C，需要有多少汗水蒸發？',
    r'The body temperature of a 65 kg runner has risen. The average specific heat capacity of the human body is 3500 J kg$^{-1}$ °C$^{-1}$. If cooling is by sweat evaporation only, what mass of sweat must evaporate to lower his body temperature by 0.50 °C?',
    r'$ml=Mc\Delta T$，$m=\dfrac{65\times3500\times0.50}{2.4\times10^{6}}$ (1M) $=%s$ kg (1A)' % sf(v), r'$ml=Mc\Delta T$, $m=\dfrac{65\times3500\times0.50}{2.4\times10^{6}}$ (1M) $=%s$ kg (1A)' % sf(v), [GB]))

Md, cd, dT, f = 0.50, 4000, 8, 0.75
v = Md * cd * dT / (f * LVR)
Q.append(S2(3, 3, 4, r'野外露營時，一名學生用濕布包着一瓶 0.50 kg 的飲品放在有風的地方。2 小時內飲品由 30 °C 降至 22 °C。飲品的比熱容量為 4000 J kg$^{-1}$ °C$^{-1}$。假設濕布上的水蒸發所需能量的 75% 來自飲品，其餘來自空氣。求這段時間內濕布上蒸發了的水的質量。',
    r'While camping, a student wraps a bottle containing 0.50 kg of drink in a wet cloth and leaves it in the wind. In 2 hours the drink cools from 30 °C to 22 °C. The specific heat capacity of the drink is 4000 J kg$^{-1}$ °C$^{-1}$. Assume that 75% of the energy needed to evaporate the water on the cloth comes from the drink and the rest from the air. Find the mass of water that evaporated from the cloth during this time.',
    r'飲品放出 $0.50\times4000\times8=16000$ J (1M)；$0.75\times m\times2.4\times10^{6}=16000$ (1M)；$m=%s$ kg（約 %s g）(1A)' % (sci(v), sf(v * 1000)),
    r'Energy from the drink $=0.50\times4000\times8=16000$ J (1M); $0.75\times m\times2.4\times10^{6}=16000$ (1M); $m=%s$ kg (about %s g) (1A)' % (sci(v), sf(v * 1000)), [GR]))
Q[-1]['zh'] = Q[-1]['zh'].replace('75%', '75\\%')
Q[-1]['en'] = Q[-1]['en'].replace('75%', '75\\%')

v = 1500 * 60 / LV
Q.append(S2(1, 2, 3, r'一個 1500 W 的電熱水壺的自動開關失靈，壺內的水在 100 °C 不停沸騰。假設電熱水壺的能量全部用來把水變成蒸汽，求每分鐘有多少水變成蒸汽。',
    r'The automatic switch of a 1500 W electric kettle fails, and the water inside keeps boiling at 100 °C. Assuming all the energy from the kettle turns water into steam, find the mass of water turned into steam every minute.',
    r'$m=\dfrac{Pt}{l}=\dfrac{1500\times60}{2.26\times10^{6}}$ (1M) $=%s$ kg (1A)' % sf(v), r'$m=\dfrac{Pt}{l}=\dfrac{1500\times60}{2.26\times10^{6}}$ (1M) $=%s$ kg (1A)' % sf(v), [GV]))

dm, t = 2.7e-3, 300
v = dm * LVR / t
Q.append(S2(2, 2, 3, r'一碟水放在電子秤上。在 5.0 分鐘內，電子秤讀數由 186.4 g 減至 183.7 g。求水因蒸發而失去能量的平均速率。',
    r'A dish of water stands on an electronic balance. In 5.0 minutes the reading falls from 186.4 g to 183.7 g. Find the average rate at which the water loses energy by evaporation.',
    r'$m=2.7$ g；$P=\dfrac{0.0027\times2.4\times10^{6}}{5.0\times60}$ (1M) $=%s$ W (1A)' % sf(v), r'$m=2.7$ g; $P=\dfrac{0.0027\times2.4\times10^{6}}{5.0\times60}$ (1M) $=%s$ W (1A)' % sf(v), [GR]))

me_, le2 = 2.0e-3, 8.5e5
v1 = me_ * le2
v2 = v1 / LVR
Q.append(s(2, 3, 3, r'一名學生在手上搓了 2.0 g 搓手液，搓手液中的酒精全部蒸發。（把搓手液當作純酒精，酒精的汽化比潛熱 $=8.5\times10^{5}$ J kg$^{-1}$。）(i) 求酒精蒸發時從手吸收的能量。(ii) 要從手吸收相同的能量，需要有多少水蒸發？水在室溫下的汽化比潛熱 $=2.4\times10^{6}$ J kg$^{-1}$。',
    r'A student rubs 2.0 g of hand sanitiser on her hands and the alcohol evaporates completely. (Treat the sanitiser as pure alcohol; specific latent heat of vaporization of alcohol $=8.5\times10^{5}$ J kg$^{-1}$.) (i) Find the energy absorbed from her hands by the evaporating alcohol. (ii) What mass of water would have to evaporate to absorb the same energy? Specific latent heat of vaporization of water at room temperature $=2.4\times10^{6}$ J kg$^{-1}$.',
    r'(i) $Q=0.0020\times8.5\times10^{5}$ (1M) $=%s$ J (1A)；(ii) $m=\dfrac{%s}{2.4\times10^{6}}=%s$ kg（約 %s g）(1A)' % (sf(v1), sf(v1), sci(v2), sf(v2 * 1000)),
    r'(i) $Q=0.0020\times8.5\times10^{5}$ (1M) $=%s$ J (1A); (ii) $m=\dfrac{%s}{2.4\times10^{6}}=%s$ kg (about %s g) (1A)' % (sf(v1), sf(v1), sci(v2), sf(v2 * 1000))))

M, dT = 0.50, 10
v = M * C_W * dT / (LVR + C_W * dT)
v0 = M * C_W * dT / LVR
Q.append(S2(3, 3, 4, r'一個沒有蓋的隔熱瓶盛有 0.50 kg、45 °C 的水。水只靠蒸發散熱，直至水溫降至 35 °C。蒸發所需的能量全部來自瓶中的水。若要考慮蒸發後瓶中水的質量減少，求蒸發了的水的質量。（提示：設蒸發了的質量為 $m$，則瓶中餘下的水質量為 $0.50-m$。）',
    r'An uncovered vacuum flask contains 0.50 kg of water at 45 °C. The water loses heat only by evaporation until its temperature falls to 35 °C, and all the energy for evaporation comes from the water in the flask. Taking into account the decrease in mass of the water left in the flask, find the mass of water that evaporated. (Hint: let the mass evaporated be $m$; then the mass left is $0.50-m$.)',
    r'$ml=(0.50-m)c\Delta T$ (1M)；$m\times2.4\times10^{6}=(0.50-m)\times4200\times10$ (1M)；$m=%s$ kg（%s g）(1A)' % (sci(v), sf(v * 1000)),
    r'$ml=(0.50-m)c\Delta T$ (1M); $m\times2.4\times10^{6}=(0.50-m)\times4200\times10$ (1M); $m=%s$ kg (%s g) (1A)' % (sci(v), sf(v * 1000)), [GR, GC]))

P_, t = 250, 1.5 * 3600
v = P_ * t / LVR
Q.append(S2(2, 2, 3, r'一名單車手在 1.5 小時的比賽中，身體以平均 250 W 的速率靠汗水蒸發散熱。求在比賽期間蒸發了的汗水的質量。',
    r'During a 1.5-hour race, a cyclist\'s body loses heat by sweat evaporation at an average rate of 250 W. Find the mass of sweat that evaporates during the race.'.replace("\\'", "'"),
    r'$m=\dfrac{Pt}{l}=\dfrac{250\times1.5\times3600}{2.4\times10^{6}}$ (1M) $=%s$ kg (1A)' % sf(v), r'$m=\dfrac{Pt}{l}=\dfrac{250\times1.5\times3600}{2.4\times10^{6}}$ (1M) $=%s$ kg (1A)' % sf(v), [GB]))

v = 0.25 * LV
Q.append(S2(1, 2, 2, r'一鍋水已在 100 °C 沸騰。要把鍋中 0.25 kg 的水全部煲乾（變成 100 °C 的蒸汽），需要多少能量？',
    r'A pot of water is already boiling at 100 °C. How much energy is needed to boil away 0.25 kg of the water completely (turning it into steam at 100 °C)?',
    r'$Q=ml=0.25\times2.26\times10^{6}$ (1M) $=%s$ J (1A)' % sci(v), r'$Q=ml=0.25\times2.26\times10^{6}$ (1M) $=%s$ J (1A)' % sci(v), [GV]))

M, lv0 = 0.10, 2.5e6
me0 = M * LF / (lv0 + LF)
mi0 = M - me0
Q.append(s(3, 3, 4, r'把 0.10 kg、0 °C 的水放在真空室內，抽走空氣。部分水迅速汽化，汽化所需的能量全部來自餘下的水，令餘下的水全部凝固成 0 °C 的冰。水在 0 °C 的汽化比潛熱 $=2.5\times10^{6}$ J kg$^{-1}$；冰的熔解比潛熱 $=3.34\times10^{5}$ J kg$^{-1}$。求形成的冰的質量。',
    r'0.10 kg of water at 0 °C is placed in a vacuum chamber and the air is pumped out. Part of the water vaporizes rapidly, and the energy for this comes entirely from the remaining water, which all freezes into ice at 0 °C. Specific latent heat of vaporization of water at 0 °C $=2.5\times10^{6}$ J kg$^{-1}$; specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$. Find the mass of ice formed.',
    r'設汽化質量為 $m$：$m\times2.5\times10^{6}=(0.10-m)\times3.34\times10^{5}$ (1M+1M)；$m=%s$ kg，冰的質量 $=0.10-m=%s$ kg (1A)' % (sf(me0), sf(mi0)),
    r'Let the mass vaporized be $m$: $m\times2.5\times10^{6}=(0.10-m)\times3.34\times10^{5}$ (1M+1M); $m=%s$ kg, mass of ice $=0.10-m=%s$ kg (1A)' % (sf(me0), sf(mi0))))

# =====================================================================
# 物態改變的應用（app）S 7
# =====================================================================
T = 'app'

v = 0.50 * LF
Q.append(S2(1, 2, 2, r'在寒冷的晚上，果農向果樹噴水防霜。一晚內有 0.50 kg、0 °C 的水在果實表面凝固成 0 °C 的冰。求水凝固時放出的能量。',
    r'On a cold night, a fruit farmer sprays water onto the fruit trees to protect them from frost. During the night, 0.50 kg of water at 0 °C freezes into ice at 0 °C on the surface of the fruit. Find the energy given out as the water freezes.',
    r'$Q=ml_f=0.50\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sci(v), r'$Q=ml_f=0.50\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sci(v), [GF]))

v = 1.5e-3 * LV
Q.append(S2(1, 2, 2, r'一名學生打開電飯煲蓋時，1.5 g、100 °C 的蒸汽在他的手上凝結成 100 °C 的水。求蒸汽凝結時放出的能量。',
    r'When a student opens the lid of a rice cooker, 1.5 g of steam at 100 °C condenses on his hand into water at 100 °C. Find the energy given out as the steam condenses.',
    r'$Q=ml_v=0.0015\times2.26\times10^{6}$ (1M) $=%s$ J (1A)' % sf(v), r'$Q=ml_v=0.0015\times2.26\times10^{6}$ (1M) $=%s$ J (1A)' % sf(v), [GV]))

v = 25 * LF / 150
Q.append(S2(2, 2, 3, r'商場展出一件 25 kg、0 °C 的冰雕。冰雕從周圍的空氣以平均 150 W 的速率吸收熱量。估計冰雕需要多少小時才全部熔化成 0 °C 的水。',
    r'An ice sculpture of mass 25 kg at 0 °C is displayed in a shopping mall. It absorbs heat from the surrounding air at an average rate of 150 W. Estimate how many hours it takes for the whole sculpture to melt into water at 0 °C.',
    r'$t=\dfrac{ml_f}{P}=\dfrac{25\times3.34\times10^{5}}{150}=%s$ s (1M) $=%s$ h (1A)' % (sci(v), sf(v / 3600)),
    r'$t=\dfrac{ml_f}{P}=\dfrac{25\times3.34\times10^{5}}{150}=%s$ s (1M) $=%s$ h (1A)' % (sci(v), sf(v / 3600)), [GF]))

m, dT = 2.5e-3, 63
v = m * (LV + C_W * dT)
Q.append(S2(2, 3, 3, r'2.5 g、100 °C 的蒸汽由煲口噴到一名學生的手臂上，凝結後冷卻至 37 °C。求蒸汽共放出的能量。',
    r'2.5 g of steam at 100 °C from the spout of a kettle lands on a student\'s arm, condenses and then cools to 37 °C. Find the total energy given out by the steam.'.replace("\\'", "'"),
    r'$Q=ml_v+mc\Delta T=0.0025\times2.26\times10^{6}+0.0025\times4200\times63$ (1M+1M) $=%s$ J (1A)' % sci(v),
    r'$Q=ml_v+mc\Delta T=0.0025\times2.26\times10^{6}+0.0025\times4200\times63$ (1M+1M) $=%s$ J (1A)' % sci(v), [GV, GC]))

v = 60 * 60 / 2.0e5
Q.append(s(2, 2, 3, r'一部小型雪櫃需要以 60 W 的速率從內部吸收熱量。致冷劑的汽化比潛熱為 $2.0\times10^{5}$ J kg$^{-1}$。求每分鐘需要有多少致冷劑在雪櫃內的管道中汽化。',
    r'A small refrigerator must absorb heat from its inside at a rate of 60 W. The specific latent heat of vaporization of the refrigerant is $2.0\times10^{5}$ J kg$^{-1}$. Find the mass of refrigerant that must vaporize in the pipes inside every minute.',
    r'$m=\dfrac{Pt}{l}=\dfrac{60\times60}{2.0\times10^{5}}$ (1M) $=%s$ kg（%s g）(1A)' % (sf(v, 2), sf(v * 1000, 2)),
    r'$m=\dfrac{Pt}{l}=\dfrac{60\times60}{2.0\times10^{5}}$ (1M) $=%s$ kg (%s g) (1A)' % (sf(v, 2), sf(v * 1000, 2))))

v = 200 * 1800 / LVR
Q.append(S2(2, 2, 3, r'在一個炎熱的日子，一名建築工人的身體需要以 200 W 的速率散熱，而散熱全靠汗水蒸發。求 30 分鐘內蒸發的汗水質量。',
    r'On a hot day, a construction worker\'s body must lose heat at a rate of 200 W, all by evaporation of sweat. Find the mass of sweat that evaporates in 30 minutes.'.replace("\\'", "'"),
    r'$m=\dfrac{Pt}{l}=\dfrac{200\times30\times60}{2.4\times10^{6}}$ (1M) $=%s$ kg (1A)' % sf(v, 2), r'$m=\dfrac{Pt}{l}=\dfrac{200\times30\times60}{2.4\times10^{6}}$ (1M) $=%s$ kg (1A)' % sf(v, 2), [GB]))

mf, cf, dT, Qx = 2.0, 3600, 25, 2.0e4
v = (mf * cf * dT + Qx) / LF
Q.append(S2(3, 3, 4, r'漁民把 2.0 kg、25 °C 的鮮魚放入保冷箱，並加入 0 °C 的碎冰。魚的比熱容量為 3600 J kg$^{-1}$ °C$^{-1}$。在冰熔化期間，箱子亦從外界吸收了 $2.0\times10^{4}$ J 熱量。要令魚冷卻至 0 °C，最少要加入多少碎冰？',
    r'A fisherman puts 2.0 kg of fresh fish at 25 °C into a cool box together with crushed ice at 0 °C. The specific heat capacity of the fish is 3600 J kg$^{-1}$ °C$^{-1}$. While the ice melts, the box also gains $2.0\times10^{4}$ J of heat from outside. What is the minimum mass of crushed ice needed to cool the fish to 0 °C?',
    r'需吸收 $2.0\times3600\times25+2.0\times10^{4}=%s$ J (1M)；$m=\dfrac{%s}{3.34\times10^{5}}$ (1M) $=%s$ kg (1A)' % (sci(mf * cf * dT + Qx), sci(mf * cf * dT + Qx), sf(v)),
    r'Heat to be absorbed $=2.0\times3600\times25+2.0\times10^{4}=%s$ J (1M); $m=\dfrac{%s}{3.34\times10^{5}}$ (1M) $=%s$ kg (1A)' % (sci(mf * cf * dT + Qx), sci(mf * cf * dT + Qx), sf(v)), [GF]))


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
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '<br>' not in q[k]
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    want = {('evap', 'MC'): 33, ('evap', 'SQ'): 20, ('evap', 'S'): 13, ('app', 'MC'): 17, ('app', 'SQ'): 10, ('app', 'S'): 7}
    assert dict(cnt) == want, cnt
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(11 <= ans[x] <= 14 for x in 'ABCD'), ans
    return dd, ans


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
