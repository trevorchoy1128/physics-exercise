# A5 新題（批次 A5-b4）：活塞與兩步過程、波義耳定律
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'piston': {'zh': '活塞與兩步過程', 'en': 'Pistons and two-step processes'},
          'boyle': {'zh': '波義耳定律', 'en': "Boyle's law"}}
T = 'piston'
G = 9.81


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
    if float(sf(m, n)) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def sc5(x, n=3):
    """以 ×10^5 表示（例如 1.21×10^5）。"""
    return r'%s\times10^{5}' % sf(x / 1e5, n)


def Pa(x, n=3):
    return r'$%s$ Pa' % sc5(x, n)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    if s in ('-0', ''):
        s = '0'
    return s


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
W = {'zh': {'gas': '氣體', 'air': '空氣', 'p0': r'大氣壓強 $p_0$', 'piston': '活塞', 'stop': '擋塊', 'water': '水',
            'th': '溫度計', 'pin': '銷子', 'tap': '活栓', 'oil': '油', 'gauge': '壓強計', 'pump': '接氣泵',
            'Hg': '水銀柱', 'sensor': '壓強感應器', 'heat': '加熱', 'scale': '刻度尺', 'tube': '玻璃管',
            'plunger': '柱塞', 'cap': '封口', 'string': '細繩', 'load': '重物', 'hold': '固定', 'vac': '真空'},
     'en': {'gas': 'gas', 'air': 'air', 'p0': r'atmospheric pressure $p_0$', 'piston': 'piston', 'stop': 'stop', 'water': 'water',
            'th': 'thermometer', 'pin': 'pin', 'tap': 'tap', 'oil': 'oil', 'gauge': 'pressure gauge', 'pump': 'to pump',
            'Hg': 'mercury thread', 'sensor': 'pressure sensor', 'heat': 'heat', 'scale': 'scale', 'tube': 'glass tube',
            'plunger': 'plunger', 'cap': 'sealed', 'string': 'string', 'load': 'load', 'hold': 'fixed', 'vac': 'vacuum'}}


def arr(x1, y1, x2, y2, opt='thick'):
    return r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)


def dimv(x, y1, y2, lab, side='left'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)
    s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (side, x, (y1 + y2) / 2, lab)
    return s


def dimh(x1, x2, y, lab, pos='below'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, (x1 + x2) / 2, y, lab)
    return s


def cylv(L, hp=1.8, H=3.3, Wd=1.7, load=None, F=None, Fup=None, stops=None, dim=None, p0=True, bath=False,
         pin=False, plab=None, gaslab=None, ox=0.0, title=None, piston_text=None):
    """直立氣缸（頂開口），氣體在活塞下方。hp：活塞底面高度。load：活塞上重物文字。F：向下推力文字。
    stops：擋塊高度（擋塊在缸壁內側，(y, 'above'/'below')）。dim：氣柱長度文字。"""
    t = W[L]
    b = r'\begin{scope}[shift={(%.3f,0)}]' % ox
    if bath:
        b += r'\fill[gray!18] (-0.2,-0.35) rectangle (%.3f,%.3f);' % (Wd + 1.75, hp * 0.75)
        b += r'\draw[thick] (-0.2,%.3f) -- (-0.2,-0.35) -- (%.3f,-0.35) -- (%.3f,%.3f);' % (hp + 0.6, Wd + 1.75, Wd + 1.75, hp + 0.6)
        b += r'\node[above left,inner sep=2pt] at (%.3f,-0.33) {%s};' % (Wd + 0.95, t['water'])
        b += thermometer(Wd + 1.15, 0.15, length=2.2, level=0.5, label=t['th'])
    b += r'\fill[gray!10] (0,0) rectangle (%.3f,%.3f);' % (Wd, hp)
    b += r'\draw[line width=1.4pt] (0,%.3f) -- (0,0) -- (%.3f,0) -- (%.3f,%.3f);' % (H, Wd, Wd, H)
    b += r'\node at (%.3f,%.3f) {%s};' % (Wd / 2, hp / 2, gaslab or t['gas'])
    b += r'\draw[fill=gray!55] (0.03,%.3f) rectangle (%.3f,%.3f);' % (hp, Wd - 0.03, hp + 0.28)
    if piston_text:
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (Wd / 2, hp + 0.14, piston_text)
    top = hp + 0.28
    if load:
        b += r'\draw[fill=gray!25] (%.3f,%.3f) rectangle (%.3f,%.3f); \node at (%.3f,%.3f) {%s};' % (
            Wd / 2 - 0.5, top, Wd / 2 + 0.5, top + 0.55, Wd / 2, top + 0.275, load)
        top += 0.55
    if F:
        b += arr(Wd / 2, top + 0.9, Wd / 2, top + 0.02) + r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (Wd / 2, top + 0.6, F)
    if Fup:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (Wd / 2, top, Wd / 2, top + 0.3)
        b += arr(Wd / 2, top + 0.3, Wd / 2, top + 1.0) + r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (Wd / 2, top + 0.75, Fup)
    for ys, side in (stops or []):
        y0 = ys if side == 'above' else ys - 0.18
        b += r'\fill (0.0,%.3f) rectangle (0.16,%.3f); \fill (%.3f,%.3f) rectangle (%.3f,%.3f);' % (y0, y0 + 0.18, Wd - 0.16, y0, Wd, y0 + 0.18)
    if stops:
        ys = stops[0][0]
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f); \node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (
            Wd, ys + (0.09 if stops[0][1] == 'above' else -0.09), Wd + 0.45, ys + (0.09 if stops[0][1] == 'above' else -0.09) + 0.3,
            Wd + 0.4, ys + (0.09 if stops[0][1] == 'above' else -0.09) + 0.3, t['stop'])
    if pin:
        b += r'\draw[fill=white] (%.3f,%.3f) circle (0.08); \draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (
            -0.25, hp + 0.42, -0.4, hp + 0.42, 0.3, hp + 0.42)
        b += r'\node[left,inner sep=2pt] at (-0.4,%.3f) {%s};' % (hp + 0.42, t['pin'])
    if dim:
        dx = -0.55 if bath else -0.35
        b += r'\draw[gray] (-0.05,%.3f) -- (%.3f,%.3f);' % (hp, dx - 0.1, hp)
        b += dimv(dx, 0, hp, dim)
    if plab:
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f); \node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (
            Wd - 0.2, hp + 0.14, Wd + 0.5, hp + 0.14 + (0.0 if not stops else -0.35), Wd + 0.45, hp + 0.14 + (0.0 if not stops else -0.35), plab)
    if p0:
        b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (Wd / 2, max(H, top + (1.0 if (F or Fup) else 0.0)) + 0.05, t['p0'])
    if title:
        b += r'\node[below,inner sep=3pt] at (%.3f,-0.45) {%s};' % (Wd / 2, title)
    return b + r'\end{scope}'


def cylinv(L, hp=1.4, H=3.3, Wd=1.7, hang=None, dim=None, p0=True, ox=0.0, title=None, piston_text=None, stops=None):
    """倒置氣缸（頂封閉、底開口），氣體在活塞上方；hang：活塞下懸掛重物文字。"""
    t = W[L]
    b = r'\begin{scope}[shift={(%.3f,0)}]' % ox
    top = hp + 0.28
    b += r'\fill[gray!10] (0,%.3f) rectangle (%.3f,%.3f);' % (top, Wd, H)
    b += r'\draw[line width=1.4pt] (0,0) -- (0,%.3f) -- (%.3f,%.3f) -- (%.3f,0);' % (H, Wd, H, Wd)
    b += r'\node at (%.3f,%.3f) {%s};' % (Wd / 2, (top + H) / 2, t['gas'])
    b += r'\draw[fill=gray!55] (0.03,%.3f) rectangle (%.3f,%.3f);' % (hp, Wd - 0.03, top)
    if piston_text:
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (Wd / 2, hp + 0.14, piston_text)
    for ys in (stops or []):
        b += r'\fill (0.0,%.3f) rectangle (0.16,%.3f); \fill (%.3f,%.3f) rectangle (%.3f,%.3f);' % (ys - 0.18, ys, Wd - 0.16, ys - 0.18, Wd, ys)
    if hang:
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (Wd / 2, hp, Wd / 2, -0.4)
        b += r'\draw[fill=gray!25] (%.3f,-0.4) rectangle (%.3f,-0.95); \node at (%.3f,-0.675) {%s};' % (Wd / 2 - 0.5, Wd / 2 + 0.5, Wd / 2, hang)
    if dim:
        b += r'\draw[gray] (-0.05,%.3f) -- (-0.45,%.3f) (-0.05,%.3f) -- (-0.45,%.3f);' % (top, top, H, H)
        b += dimv(-0.35, top, H, dim)
    if p0:
        b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (Wd / 2, H + 0.05, t['p0'])
    if title:
        b += r'\node[below,inner sep=3pt] at (%.3f,%.3f) {%s};' % (Wd / 2, -1.05 if hang else -0.3, title)
    return b + r'\end{scope}'


def cylh(L, xp=2.4, Lc=4.4, Hh=1.4, F=None, stops=None, dim=None, p0=True, rod=True, gaslab=None, oy=0.0, title=None):
    """水平氣缸，左端封閉、右端開口；氣體在左。F：向左推活塞的力。stops：擋塊 x 位置（在活塞右邊）。"""
    t = W[L]
    b = r'\begin{scope}[shift={(0,%.3f)}]' % oy
    b += r'\fill[gray!10] (0,0) rectangle (%.3f,%.3f);' % (xp, Hh)
    b += r'\draw[line width=1.4pt] (%.3f,0) -- (0,0) -- (0,%.3f) -- (%.3f,%.3f);' % (Lc, Hh, Lc, Hh)
    b += r'\node at (%.3f,%.3f) {%s};' % (xp / 2, Hh / 2, gaslab or t['gas'])
    b += r'\draw[fill=gray!55] (%.3f,0.03) rectangle (%.3f,%.3f);' % (xp, xp + 0.28, Hh - 0.03)
    xe = xp + 0.28
    if rod:
        b += r'\draw[fill=gray!35] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xe, Hh / 2 - 0.08, Lc + 0.6, Hh / 2 + 0.08)
        xe = Lc + 0.6
    if F:
        b += arr(xe + 1.0, Hh / 2, xe + 0.03, Hh / 2) + r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xe + 0.55, Hh / 2, F)
    if stops is not None:
        b += r'\fill (%.3f,0) rectangle (%.3f,0.16) (%.3f,%.3f) rectangle (%.3f,%.3f);' % (stops, stops + 0.18, stops, Hh - 0.16, stops + 0.18, Hh)
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f); \node[right,inner sep=1pt] at (%.3f,%.3f) {%s};' % (
            stops + 0.12, Hh - 0.05, stops + 0.45, Hh + 0.35, stops + 0.4, Hh + 0.38, t['stop'])
    if dim:
        b += dimh(0, xp, -0.3, dim)
    if p0:
        b += r'\node[below,inner sep=3pt] at (%.3f,%.3f) {%s};' % (Lc + 0.4, -0.05 if not dim else -0.05, t['p0'])
    if title:
        b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (Lc / 2, Hh + 0.05, title)
    return b + r'\end{scope}'


def cyldiv(L, xp=2.4, Lc=5.0, Hh=1.4, labs=('X', 'Y'), notes=('', ''), heatX=False, coldY=False):
    """兩端封閉的水平氣缸，由可自由移動的活塞分成 X、Y 兩部分。"""
    b = PIC
    b += r'\fill[gray!10] (0,0) rectangle (%.3f,%.3f) (%.3f,0) rectangle (%.3f,%.3f);' % (xp, Hh, xp + 0.28, Lc, Hh)
    b += r'\draw[line width=1.4pt] (0,0) rectangle (%.3f,%.3f);' % (Lc, Hh)
    b += r'\draw[fill=gray!55] (%.3f,0.03) rectangle (%.3f,%.3f);' % (xp, xp + 0.28, Hh - 0.03)
    b += r'\node[align=center] at (%.3f,%.3f) {%s};' % (xp / 2, Hh / 2, labs[0] + (r'\\ ' + notes[0] if notes[0] else ''))
    b += r'\node[align=center] at (%.3f,%.3f) {%s};' % ((xp + 0.28 + Lc) / 2, Hh / 2, labs[1] + (r'\\ ' + notes[1] if notes[1] else ''))
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f); \node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (
        xp + 0.14, Hh - 0.1, xp + 0.14, Hh + 0.4, xp + 0.14, Hh + 0.4, W[L]['piston'])
    return b + END


def syr_h(L, xp=3.0, F=None, sensor=False, dim=None, cap=True):
    """水平注射器：左邊出口封住（或接壓強感應器），右邊柱塞。"""
    t = W[L]
    b = PIC
    b += r'\fill[gray!10] (0,0) rectangle (%.3f,1.0);' % xp
    b += r'\draw[line width=1.2pt] (0,0) rectangle (4.2,1.0);'
    b += r'\draw[line width=1.0pt] (0,0.38) -- (-0.5,0.38) (0,0.62) -- (-0.5,0.62);'
    if sensor:
        b += r'\draw[line width=1.0pt] (-0.5,0.38) -- (-1.2,0.38) (-0.5,0.62) -- (-1.2,0.62);'
        b += r'\draw[thick,fill=white] (-2.7,0.05) rectangle (-1.2,0.95); \node[align=center,font=\footnotesize] at (-1.95,0.5) {%s};' % t['sensor'].replace('感應器', r'\\感應器').replace('pressure ', r'pressure\\')
    elif cap:
        b += r'\fill (-0.62,0.3) rectangle (-0.5,0.7); \node[left,inner sep=2pt] at (-0.62,0.5) {%s};' % t['cap']
    for i in range(1, 9):
        b += r'\draw[line width=0.3pt] (%.3f,1.0) -- (%.3f,0.82);' % (i * 0.45, i * 0.45)
    b += r'\node at (%.3f,0.5) {%s};' % (xp / 2, t['air'])
    b += r'\draw[fill=gray!55] (%.3f,0.03) rectangle (%.3f,0.97);' % (xp, xp + 0.22)
    b += r'\draw[fill=gray!35] (%.3f,0.42) rectangle (5.6,0.58); \draw[fill=gray!55] (5.6,0.05) rectangle (5.78,0.95);' % (xp + 0.22)
    b += r'\draw[line width=1.2pt] (4.2,-0.15) -- (4.2,1.15);'
    if F:
        b += arr(6.8, 0.5, 5.8, 0.5) + r'\node[above,inner sep=2pt] at (6.3,0.5) {%s};' % F
    if dim:
        b += dimh(0, xp, -0.3, dim)
    return b + END


def syr_v(L, load=None, dim=None):
    """直立注射器（出口在下並封住），柱塞頂有平台，可放砝碼。"""
    t = W[L]
    b = PIC
    hp = 1.8
    b += r'\fill[gray!10] (0,0) rectangle (1.0,%.3f);' % hp
    b += r'\draw[line width=1.2pt] (0,0) rectangle (1.0,3.0);'
    b += r'\draw[line width=1.0pt] (0.38,0) -- (0.38,-0.4) (0.62,0) -- (0.62,-0.4); \fill (0.3,-0.52) rectangle (0.7,-0.4);'
    b += r'\node[right,inner sep=3pt] at (0.7,-0.46) {%s};' % t['cap']
    for i in range(1, 6):
        b += r'\draw[line width=0.3pt] (1.0,%.3f) -- (0.82,%.3f);' % (i * 0.5, i * 0.5)
    b += r'\node at (0.5,%.3f) {%s};' % (hp / 2, t['air'])
    b += r'\draw[fill=gray!55] (0.03,%.3f) rectangle (0.97,%.3f);' % (hp, hp + 0.22)
    b += r'\draw[fill=gray!35] (0.42,%.3f) rectangle (0.58,3.6); \draw[fill=gray!55] (-0.3,3.6) rectangle (1.3,3.75);' % (hp + 0.22)
    if load:
        b += r'\draw[fill=gray!25] (-0.1,3.75) rectangle (1.1,4.3); \node at (0.5,4.025) {%s};' % load
    if dim:
        b += dimv(-0.35, 0, hp, dim)
    return b + END


def aircol(L, air_top=4.6, air_bot=2.2, gauge_txt=None, scale_lab=True):
    """波義耳定律實驗：玻璃管頂封閉，困住一段空氣柱，下面是油，接油缸、壓強計及氣泵。"""
    t = W[L]
    b = PIC
    x0, x1 = 0.0, 0.5
    b += r'\fill[gray!45] (%.3f,0.4) rectangle (%.3f,%.3f);' % (x0, x1, air_bot)
    b += r'\fill[gray!8] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0, air_bot, x1, air_top)
    b += r'\draw[line width=1.1pt] (%.3f,0.4) -- (%.3f,%.3f) arc[start angle=180,end angle=0,radius=0.25] -- (%.3f,0.4);' % (x0, x0, air_top, x1)
    # 刻度尺
    b += r'\draw (-0.75,0.4) rectangle (-0.35,5.2);'
    for i in range(0, 24):
        yy = 0.6 + i * 0.2
        b += r'\draw[line width=0.3pt] (-0.35,%.3f) -- ++(%.3f,0);' % (yy, -0.18 if i % 5 == 0 else -0.1)
    if scale_lab:
        b += r'\node[left,inner sep=2pt] at (-0.75,4.6) {%s};' % t['scale']
    b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x1, (air_top + air_bot) / 2 + 0.3, t['air'])
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f); \node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (
        x1 - 0.1, 1.2, x1 + 0.6, 1.5, x1 + 0.55, 1.5, t['oil'])
    # 底管到油缸
    b += r'\fill[gray!45] (%.3f,0.0) rectangle (3.0,0.4); \draw[line width=1.1pt] (%.3f,0.4) -- (%.3f,0.4) (%.3f,0.0) -- (3.0,0.0);' % (x0, x0 if False else x1, 2.4, x0)
    b += r'\draw[line width=1.1pt] (%.3f,0.0) -- (%.3f,0.4);' % (x0, x0)
    b += r'\fill[gray!45] (2.4,0.0) rectangle (3.8,0.9); \fill[gray!8] (2.4,0.9) rectangle (3.8,1.8);'
    b += r'\draw[line width=1.1pt] (2.4,0.4) -- (2.4,1.8) -- (3.8,1.8) -- (3.8,0.0) -- (3.0,0.0);'
    # 壓強計
    b += r'\draw[line width=1.0pt] (2.85,1.8) -- (2.85,2.45) (3.0,1.8) -- (3.0,2.45);'
    b += r'\draw[thick,fill=white] (2.925,3.05) circle (0.6);'
    for a in range(200, -21, -30):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (2.925 + 0.48 * c, 3.05 + 0.48 * s_, 2.925 + 0.56 * c, 3.05 + 0.56 * s_)
    b += r'\draw[thick,-{Stealth[length=1.6mm]}] (2.925,3.05) -- (%.3f,%.3f);' % (2.925 + 0.42 * math.cos(math.radians(60)), 3.05 + 0.42 * math.sin(math.radians(60)))
    b += r'\node[above,inner sep=2pt] at (2.925,3.65) {%s};' % (gauge_txt or t['gauge'])
    # 氣泵接口
    b += r'\draw[line width=1.0pt] (3.8,1.45) -- (4.5,1.45) (3.8,1.25) -- (4.5,1.25); \draw[thick,fill=white] (4.5,1.15) rectangle (4.7,1.55);'
    b += r'\node[right,inner sep=2pt] at (4.7,1.35) {%s};' % t['pump']
    return b + END


def flasks(L, a, bb, tap_lab=True, labs=('X', 'Y')):
    """兩個容器以活栓連接。a, bb：容器內的文字。"""
    t = W[L]
    b = PIC
    b += r'\draw[line width=1.2pt,fill=gray!10] (0,0) rectangle (2.4,1.8);'
    b += r'\draw[line width=1.2pt,fill=gray!10] (4.4,0) rectangle (7.0,1.8);'
    b += r'\fill[gray!10] (2.4,0.8) rectangle (4.4,1.0); \draw[line width=1.0pt] (2.4,0.8) -- (4.4,0.8) (2.4,1.0) -- (4.4,1.0);'
    b += r'\draw[thick,fill=white] (3.4,0.9) circle (0.22); \draw[line width=1.6pt] (3.4,0.7) -- (3.4,1.1);'
    if tap_lab:
        b += r'\node[above,inner sep=4pt] at (3.4,1.1) {%s};' % t['tap']
    b += r'\node[align=center] at (1.2,0.9) {%s};' % a
    b += r'\node[align=center] at (5.7,0.9) {%s};' % bb
    b += r'\node[above,inner sep=3pt] at (1.2,1.8) {%s}; \node[above,inner sep=3pt] at (5.7,1.8) {%s};' % labs
    return b + END


def capil(L, which=('h', 'up', 'down'), lens=None, tags=('(a)', '(b)', '(c)'), lair=1.8, lhg=0.7):
    """一端封閉的毛細管，水銀柱困住一段空氣。which: h 水平（開口向右）、up 開口向上、down 開口向下。"""
    t = W[L]
    b = PIC
    ox = 0.0
    tw = 0.3
    for k, wch in enumerate(which):
        la = lens[k] if lens else ''
        if wch == 'h':
            Lt = 3.4
            b += r'\begin{scope}[shift={(%.3f,1.4)}]' % ox
            b += r'\fill[gray!8] (0,0) rectangle (%.3f,%.3f); \fill[black!80] (%.3f,0) rectangle (%.3f,%.3f);' % (lair, tw, lair, lair + lhg, tw)
            b += r'\draw[line width=1.0pt] (%.3f,0) -- (0,0) -- (0,%.3f) -- (%.3f,%.3f);' % (Lt, tw, Lt, tw)
            if la:
                b += dimh(0, lair, -0.3, la)
            b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (lair / 2, tw, t['air'])
            b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (lair + lhg / 2 + 0.5, tw, t['Hg'])
            b += r'\node at (%.3f,-1.4) {%s};' % (Lt / 2, tags[k])
            b += r'\end{scope}'
            ox += Lt + 1.0
        else:
            Lt = 3.4
            b += r'\begin{scope}[shift={(%.3f,-0.6)}]' % (ox + 0.6)
            if wch == 'up':
                b += r'\fill[gray!8] (0,0) rectangle (%.3f,%.3f); \fill[black!80] (0,%.3f) rectangle (%.3f,%.3f);' % (tw, lair, lair, tw, lair + lhg)
                b += r'\draw[line width=1.0pt] (0,%.3f) -- (0,0) -- (%.3f,0) -- (%.3f,%.3f);' % (Lt, tw, tw, Lt)
                if la:
                    b += dimv(-0.25, 0, lair, la)
            else:
                b += r'\fill[gray!8] (0,%.3f) rectangle (%.3f,%.3f); \fill[black!80] (0,%.3f) rectangle (%.3f,%.3f);' % (Lt - lair, tw, Lt, Lt - lair - lhg, tw, Lt - lair)
                b += r'\draw[line width=1.0pt] (0,0) -- (0,%.3f) -- (%.3f,%.3f) -- (%.3f,0);' % (Lt, tw, Lt, tw)
                if la:
                    b += dimv(-0.25, Lt - lair, Lt, la)
            b += r'\node at (%.3f,-0.4) {%s};' % (tw / 2, tags[k])
            b += r'\end{scope}'
            ox += 2.2
    return b + END


def table(rows, hw=2.6, cw=1.3, rh=0.62):
    """rows：每行 [標題, 值...]。"""
    b = PIC
    nr, nc = len(rows), len(rows[0])
    Wt = hw + (nc - 1) * cw
    b += r'\draw (0,0) rectangle (%.3f,%.3f);' % (Wt, -nr * rh)
    for i in range(1, nr):
        b += r'\draw (0,%.3f) -- (%.3f,%.3f);' % (-i * rh, Wt, -i * rh)
    b += r'\draw (%.3f,0) -- (%.3f,%.3f);' % (hw, hw, -nr * rh)
    for j in range(1, nc - 1):
        b += r'\draw (%.3f,0) -- (%.3f,%.3f);' % (hw + j * cw, hw + j * cw, -nr * rh)
    for i, r in enumerate(rows):
        y = -(i + 0.5) * rh
        b += r'\node at (%.3f,%.3f) {%s};' % (hw / 2, y, r[0])
        for j, v in enumerate(r[1:]):
            b += r'\node at (%.3f,%.3f) {%s};' % (hw + (j + 0.5) * cw, y, v)
    return b + END


# ---- p–V 圖 ----
PL = {'zh': r'$p$ / $10^{5}$ Pa', 'en': r'$p$ / $10^{5}$ Pa'}
VL = {'zh': r'$V$ / L', 'en': r'$V$ / L'}


def _midarrow(pts):
    """pts：已換算的點列；在路徑中間加箭咀。"""
    tot = [0.0]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        tot.append(tot[-1] + math.hypot(x2 - x1, y2 - y1))
    half = tot[-1] / 2
    for i in range(len(pts) - 1):
        if tot[i + 1] >= half:
            f = (half - tot[i]) / (tot[i + 1] - tot[i])
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            xm, ym = x1 + f * (x2 - x1), y1 + f * (y2 - y1)
            dx, dy = (x2 - x1), (y2 - y1)
            n = math.hypot(dx, dy)
            return r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (xm - 0.1 * dx / n, ym - 0.1 * dy / n, xm + 0.06 * dx / n, ym + 0.06 * dy / n)
    return ''


def _seg_pts(seg, X, Y):
    if seg[0] == 'L':
        (x1, y1), (x2, y2) = seg[1], seg[2]
        return [(X(x1), Y(y1)), (X(x2), Y(y2))]
    _, x1, x2, k = seg[:4]
    n = 40
    return [(X(x1 + (x2 - x1) * i / n), Y(k / (x1 + (x2 - x1) * i / n))) for i in range(n + 1)]


def pvgrid(L, xmax, xmaj, ymax, ymaj, segs, pts=(), u=0.8, minor=5, arrows=True, xlab=None, ylab=None, dashed=()):
    """方格 p–V 圖（正方形格）。segs：('L',(V1,p1),(V2,p2)) 直線或 ('I',V1,V2,k) 等溫曲線 p=k/V。"""
    nx, ny = round(xmax / xmaj), round(ymax / ymaj)
    X = lambda v: v / xmaj * u
    Y = lambda v: v / ymaj * u
    s = u / minor
    b = PIC
    b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (s, nx * u, ny * u)
    b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (u, nx * u, ny * u)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * u + 0.4, xlab or VL[L])
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * u + 0.4, ylab or PL[L])
    for i in range(1, nx + 1):
        b += r'\node[below] at (%.3f,0) {%s};' % (i * u, g(i * xmaj))
    for j in range(1, ny + 1):
        b += r'\node[left] at (0,%.3f) {%s};' % (j * u, g(j * ymaj))
    b += r'\node[below left] at (0,0) {0};'
    for sg in segs:
        P_ = _seg_pts(sg, X, Y)
        hasopt = isinstance(sg[-1], str) and len(sg) > 1 and sg[-1] not in ('L', 'I')
        opt = sg[-1] if hasopt else 'very thick'
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % p for p in P_))
        if arrows and not hasopt:
            b += _midarrow(P_)
    for x, y, lab, pos in pts:
        b += r'\fill (%.3f,%.3f) circle (2pt);' % (X(x), Y(y))
        if lab:
            b += r'\node[%s,inner sep=3pt,fill=white,fill opacity=0.85,text opacity=1] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), lab)
    return b + END


def pvsk(L, segs, pts=(), xmax=4.5, ymax=4.5, sc=0.75, arrows=True, ox=0.0, oy=0.0, tag=None, small=False, xlab=None, ylab=None, ticks=()):
    """p–V 略圖（無方格）。數據單位任意（0–4.5）。ticks: [('x'/'y', 值, 文字)] 加虛線標示。"""
    X = lambda v: ox + v * sc
    Y = lambda v: oy + v * sc
    b = ''
    fs = r'\footnotesize' if small else r'\small'
    b += r'\draw[-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[below,font=%s] {%s};' % (ox, oy, X(xmax), oy, fs, xlab or '$V$')
    b += r'\draw[-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[left,font=%s] {%s};' % (ox, oy, ox, Y(ymax), fs, ylab or '$p$')
    b += r'\node[below left,inner sep=1.5pt,font=%s] at (%.3f,%.3f) {0};' % (fs, ox, oy)
    for sg in segs:
        P_ = _seg_pts(sg, X, Y)
        hasopt = isinstance(sg[-1], str) and len(sg) > 1 and sg[-1] not in ('L', 'I')
        opt = sg[-1] if hasopt else 'thick'
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % p for p in P_))
        if arrows and not hasopt:
            b += _midarrow(P_)
    for ax, v, lab in ticks:
        pass
    for x, y, lab, pos in pts:
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[%s,inner sep=2pt,font=%s] at (%.3f,%.3f) {%s};' % (X(x), Y(y), pos, fs, X(x), Y(y), lab)
    if tag:
        b += r'\node[font=\bfseries] at (%.3f,%.3f) {%s};' % (X(xmax / 2), oy - 0.55, tag)
    return b


def pvpanels(specs, xmax=4.5, ymax=4.5, sc=0.5, xlab=None, ylab=None):
    """四幅小 p–V 略圖 2×2，標 A B C D。specs：[(segs, pts)]×4。"""
    b = PIC
    for k, (segs, pts) in enumerate(specs):
        ox = (k % 2) * (xmax * sc + 1.6)
        oy = -(k // 2) * (ymax * sc + 1.3)
        b += pvsk(None, segs, pts, xmax, ymax, sc, ox=ox, oy=oy, tag='ABCD'[k], small=True, xlab=xlab, ylab=ylab)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def wrap(*parts):
    return PIC + ''.join(parts) + END


# ---------------- 題目 helper ----------------
CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(5054)


def _pick():
    m = min(CNT.values())
    return _rnd.choice([k for k in 'ABCD' if CNT[k] == m])


def _subs(txt, letter):
    wl = [c for c in 'ABCD' if c != letter]
    for i, c in enumerate(wl):
        txt = txt.replace('@%d' % (i + 1), c)
    return txt.replace('@0', letter)


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """why 內 @1 @2 @3 換成三個錯誤選項的字母（按 wrong 次序），@0 為答案字母。"""
    letter = letter or _pick()
    CNT[letter] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': _subs(why_zh, letter), 'why_en': _subs(why_en, letter)}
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


def mcpan(diff, zh, en, good, bad, why_zh, why_en, **pk):
    """選圖題：good／bad 為 (segs, pts)；圖內 A–D 四幅，選項為字母。"""
    letter = _pick()
    CNT[letter] += 1
    specs = list(bad)
    specs.insert('ABCD'.index(letter), good)
    fz = pvpanels(specs, **pk)
    fe = pvpanels(specs, **pk)
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'opts': ['A', 'B', 'C', 'D'], 'why_zh': _subs(why_zh, letter), 'why_en': _subs(why_en, letter),
         'fig_zh': fz, 'fig_en': fe}
    CHECK.append((['A', 'B', 'C', 'D'], letter, letter))
    return d


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
_ORD = ['1', '2', '3', '12', '13', '23', '123']


def mcs(diff, zh, en, cor, wrong, why_zh, why_en, **kw):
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


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'
FRZ = '活塞與缸壁之間的摩擦可略去不計。'
FRE = 'Friction between the piston and the cylinder wall is negligible.'

Q = []

# #####################################################################
# 課題 piston：活塞與兩步過程（MC 33、SQ 20、S 13）
# #####################################################################
T = 'piston'

# ---- MC 1 直立氣缸求壓強 ----
m_, A_, p0 = 3.0, 15e-4, 1.01e5
p = p0 + m_ * G / A_
Q.append(mc(1,
    r'圖中的直立氣缸以一個質量 3.0 kg、面積 15 cm$^2$ 的活塞封住一些氣體，活塞靜止。大氣壓強為 $1.01\times10^{5}$ Pa。' + FRZ + GZ + '氣體的壓強是多少？',
    r'In the figure, a vertical cylinder contains some gas sealed by a piston of mass 3.0 kg and area 15 cm$^2$. The piston is at rest. The atmospheric pressure is $1.01\times10^{5}$ Pa. ' + FRE + ' ' + GE + ' What is the pressure of the gas?',
    Pa(p), [Pa(p0 - m_ * G / A_), r'$%s$ Pa' % sci(m_ * G / A_), Pa(p0 + m_ * G / 15e-2)],
    r'活塞平衡：$pA=p_0A+mg$，$p=1.01\times10^{5}+\dfrac{3.0\times9.81}{15\times10^{-4}}=%s$ Pa。@1 把 $mg/A$ 減去（以為重量向上）；@2 漏了大氣壓強；@3 把 15 cm$^2$ 誤作 $15\times10^{-2}$ m$^2$。' % sc5(p),
    r'For equilibrium of the piston: $pA=p_0A+mg$, so $p=1.01\times10^{5}+\dfrac{3.0\times9.81}{15\times10^{-4}}=%s$ Pa. @1 subtracts $mg/A$; @2 omits the atmospheric pressure; @3 takes 15 cm$^2$ as $15\times10^{-2}$ m$^2$.' % sc5(p),
    **figs(lambda L: wrap(cylv(L, piston_text='3.0 kg')))))

# ---- MC 2 倒置氣缸 ----
Wt, A_, p0 = 12, 8.0e-4, 1.0e5
p = p0 - Wt / A_
Q.append(mc(1,
    r'圖中的氣缸頂部封閉、底部開口，一個重 12 N、面積 8.0 cm$^2$ 的活塞在氣體下方靜止。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + '氣體的壓強是多少？',
    r'In the figure, a cylinder is closed at the top and open at the bottom. A piston of weight 12 N and area 8.0 cm$^2$ is at rest below the gas. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' What is the pressure of the gas?',
    Pa(p, 2), [Pa(p0 + Wt / A_, 3), r'$%s$ Pa' % sci(Wt / A_, 2), Pa(p0, 2)],
    r'活塞受向上的大氣壓力 $p_0A$，向下的氣體壓力 $pA$ 和重量 $W$：$p_0A=pA+W$，$p=1.0\times10^{5}-\dfrac{12}{8.0\times10^{-4}}=%s$ Pa。@1 把重量當作要由氣體承托（直立氣缸的情況）；@2 只計 $W/A$；@3 忽略了活塞的重量。' % sc5(p, 2),
    r'Forces on the piston: upward $p_0A$ from the atmosphere, downward $pA$ from the gas and its weight $W$. $p_0A=pA+W$, so $p=1.0\times10^{5}-\dfrac{12}{8.0\times10^{-4}}=%s$ Pa. @1 treats the case of an upright cylinder; @2 gives $W/A$ only; @3 ignores the weight.' % sc5(p, 2),
    **figs(lambda L: wrap(cylinv(L, piston_text='12 N')))))

# ---- MC 3 水平氣缸概念 ----
Q.append(mc(1,
    r'圖中的水平氣缸以一個質量為 $m$、面積為 $A$ 的活塞封住一些氣體。活塞可自由移動並靜止，' + FRZ + r'大氣壓強為 $p_0$。氣體的壓強是多少？',
    r'In the figure, a horizontal cylinder contains some gas sealed by a piston of mass $m$ and area $A$. The piston is free to move and is at rest. ' + FRE + r' The atmospheric pressure is $p_0$. What is the pressure of the gas?',
    r'$p_0$', [r'$p_0+\dfrac{mg}{A}$', r'$p_0-\dfrac{mg}{A}$', r'$\dfrac{mg}{A}$'],
    r'活塞在水平方向只受氣體壓力 $pA$（向右）和大氣壓力 $p_0A$（向左），重量是豎直的，不影響水平方向的平衡，所以 $p=p_0$。@1、@2 錯把重量計入水平方向；@3 漏了大氣壓強。',
    r'Horizontally the piston is acted on only by $pA$ from the gas (to the right) and $p_0A$ from the atmosphere (to the left). Its weight is vertical and does not affect the horizontal balance, so $p=p_0$. @1 and @2 wrongly include the weight; @3 ignores the atmospheric pressure.',
    **figs(lambda L: wrap(cylh(L, rod=False)))))

# ---- MC 4 水平氣缸加推力 ----
F_, A_, p0 = 60, 20e-4, 1.0e5
p = p0 + F_ / A_
Q.append(mc(1,
    r'圖中的水平氣缸以一個面積 20 cm$^2$ 的活塞封住一些空氣。一個 60 N 的力 $F$ 向左推活塞桿，活塞靜止。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + '空氣的壓強是多少？',
    r'In the figure, a horizontal cylinder contains some air sealed by a piston of area 20 cm$^2$. A force $F$ of 60 N pushes the piston rod to the left and the piston is at rest. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' What is the pressure of the air?',
    Pa(p, 2), [r'$%s$ Pa' % sci(F_ / A_, 2), Pa(p0 - F_ / A_, 2), Pa(p0 + F_ / 20e-2, 4)],
    r'$pA=p_0A+F$，$p=1.0\times10^{5}+\dfrac{60}{20\times10^{-4}}=%s$ Pa。@1 漏了大氣壓強；@2 把 $F/A$ 減去；@3 把 20 cm$^2$ 誤作 $0.20$ m$^2$。' % sc5(p, 2),
    r'$pA=p_0A+F$, so $p=1.0\times10^{5}+\dfrac{60}{20\times10^{-4}}=%s$ Pa. @1 omits the atmospheric pressure; @2 subtracts $F/A$; @3 takes 20 cm$^2$ as $0.20$ m$^2$.' % sc5(p, 2),
    **figs(lambda L: wrap(cylh(L, F='$F$')))))

# ---- MC 5 氣體對活塞的力 ----
p, A_ = 2.5e5, 40e-4
Q.append(mc(1,
    r'氣缸內氣體的壓強為 $2.5\times10^{5}$ Pa，活塞的面積為 40 cm$^2$。氣體對活塞的作用力是多少？',
    r'The pressure of the gas in a cylinder is $2.5\times10^{5}$ Pa and the area of the piston is 40 cm$^2$. What is the force exerted by the gas on the piston?',
    '%s N' % g(p * A_), [r'$%s$ N' % sci(p * 40e-2, 2), '%s N' % g(p * 40e-6), r'$%s$ N' % sci(p / A_, 3)],
    r'$F=pA=2.5\times10^{5}\times40\times10^{-4}=%s$ N。@1 用了 $40\times10^{-2}$ m$^2$；@2 用了 $40\times10^{-6}$ m$^2$（把 cm$^2$ 當作 mm$^2$）；@3 把 $p$ 除以 $A$。' % g(p * A_),
    r'$F=pA=2.5\times10^{5}\times40\times10^{-4}=%s$ N. @1 uses $40\times10^{-2}$ m$^2$; @2 uses $40\times10^{-6}$ m$^2$ (treating cm$^2$ as mm$^2$); @3 divides $p$ by $A$.' % g(p * A_)))

# ---- MC 6 倒置氣缸的力方向（判斷）----
Q.append(mcs(2,
    r'圖中的氣缸頂部封閉、底部開口，一個活塞在氣體下方靜止。下列哪些作用於活塞的力是向下的？\\(1) 活塞的重量\\(2) 氣體對活塞的作用力\\(3) 大氣對活塞的作用力',
    r'In the figure, a cylinder is closed at the top and open at the bottom. A piston is at rest below the gas. Which of the following forces acting on the piston are downward?\\(1) the weight of the piston\\(2) the force by the gas on the piston\\(3) the force by the atmosphere on the piston',
    '12', ['1', '13', '23'],
    r'氣體在活塞上方，所以氣體推活塞向下；大氣在活塞下方，推活塞向上；重量向下。故 (1) 和 (2) 向下。',
    r'The gas is above the piston, so it pushes the piston downward. The atmosphere is below the piston and pushes it upward. The weight acts downward. So (1) and (2) are downward.',
    **figs(lambda L: wrap(cylinv(L)))))

# ---- MC 7 加砝碼後氣柱長度 ----
m_, A_, p1, h1 = 4.0, 32e-4, 1.10e5, 20.0
dp = m_ * G / A_
p2 = p1 + dp
h2 = h1 * p1 / p2
Q.append(mc(2,
    r'一個直立氣缸以活塞封住一段長 20.0 cm 的空氣柱，空氣的壓強為 $1.10\times10^{5}$ Pa。活塞的面積為 32 cm$^2$。把一個 4.0 kg 的砝碼慢慢放在活塞上，溫度保持不變。' + FRZ + GZ + '活塞再次靜止時，空氣柱的長度是多少？',
    r'A vertical cylinder contains an air column 20.0 cm long sealed by a piston. The pressure of the air is $1.10\times10^{5}$ Pa and the area of the piston is 32 cm$^2$. A 4.0 kg mass is gently placed on the piston and the temperature stays constant. ' + FRE + ' ' + GE + ' What is the length of the air column when the piston is at rest again?',
    '%s cm' % sf(h2), ['%s cm' % sf(h1 * p2 / p1), '%s cm' % sf(h1 * 1.0e5 / (1.0e5 + dp)), '%s cm' % sf(h1 * p1 / (p1 + m_ * G / 32e-2))],
    r'$\Delta p=\dfrac{4.0\times9.81}{32\times10^{-4}}=%s$ Pa，$p_2=%s$ Pa。$p_1h_1=p_2h_2$：$h_2=\dfrac{20.0\times1.10}{%s}=%s$ cm。@1 把比例倒轉；@2 誤以 $1.0\times10^{5}$ Pa 作原來壓強；@3 把面積誤作 $32\times10^{-2}$ m$^2$，壓強幾乎不變。' % (sci(dp), sc5(p2), sf(p2 / 1e5, 4), sf(h2)),
    r'$\Delta p=\dfrac{4.0\times9.81}{32\times10^{-4}}=%s$ Pa, $p_2=%s$ Pa. $p_1h_1=p_2h_2$: $h_2=\dfrac{20.0\times1.10}{%s}=%s$ cm. @1 inverts the ratio; @2 wrongly uses $1.0\times10^{5}$ Pa as the initial pressure; @3 takes the area as $32\times10^{-2}$ m$^2$, so the pressure hardly changes.' % (sci(dp), sc5(p2), sf(p2 / 1e5, 4), sf(h2)),
    **figs(lambda L: wrap(cylv(L, load='4.0 kg', dim='$h$')))))

# ---- MC 8 定壓加熱 p–V 圖 ----
iso = lambda *a: ('I',) + tuple(a)
Q.append(mcpan(1,
    r'一個直立氣缸以一個可自由移動的活塞封住一些氣體。氣體被慢慢加熱，活塞慢慢上升。' + FRZ + r'下列哪一幅 $p$–$V$ 圖最能表示這個過程？',
    r'A vertical cylinder contains some gas sealed by a piston which is free to move. The gas is heated slowly and the piston rises slowly. ' + FRE + r' Which $p$–$V$ graph best represents this process?',
    ([('L', (1.2, 2.5), (3.6, 2.5))], []),
    [([('L', (2.4, 1.0), (2.4, 3.8))], []), ([iso(1.0, 4.0, 3.0)], []), ([('L', (3.6, 2.5), (1.2, 2.5))], [])],
    r'活塞的重量和大氣壓強不變，所以氣體壓強不變；溫度上升，體積增大。$p$–$V$ 圖是一條向右（$V$ 增大）的水平線。@1 是定容；@2 是等溫膨脹；@3 是定壓壓縮（體積減小）。',
    r'The weight of the piston and the atmospheric pressure are unchanged, so the gas pressure is constant while the volume increases. The graph is a horizontal line directed to the right. @1 is constant volume; @2 is isothermal expansion; @3 is a compression at constant pressure.'))

# ---- MC 9 擋塊：活塞未離開擋塊前用哪條定律 ----
Q.append(mc(2,
    r'圖中的活塞擱在擋塊上，氣體的壓強小於 $p_0+\dfrac{W}{A}$（$W$ 為活塞的重量，$A$ 為活塞面積）。氣體被慢慢加熱。在活塞離開擋塊之前，氣體的哪一組量保持不變？',
    r'In the figure, the piston rests on the stops, and the gas pressure is less than $p_0+\dfrac{W}{A}$ ($W$: weight of the piston, $A$: area of the piston). The gas is heated slowly. Before the piston leaves the stops, which quantities of the gas remain unchanged?',
    ('質量和體積', 'mass and volume'), [('質量和壓強', 'mass and pressure'), ('體積和溫度', 'volume and temperature'), ('壓強和溫度', 'pressure and temperature')],
    r'活塞擱在擋塊上不動，氣體體積不變（定容），質量不變，壓強隨溫度上升而增大，直至 $p=p_0+\dfrac{W}{A}$ 活塞才開始上升。@1 是活塞離開擋塊後的情況；@2、@3 錯，因為溫度在上升。',
    r'The piston rests on the stops and does not move, so the volume (and mass) is constant while the pressure rises with temperature, until $p=p_0+\dfrac{W}{A}$ when the piston starts to rise. @1 describes the stage after the piston leaves the stops; @2 and @3 are wrong as the temperature rises.',
    **figs(lambda L: wrap(cylv(L, hp=1.6, stops=[(1.6, 'below')])))))

# ---- MC 10 兩步：等溫壓縮再定壓加熱 ----
V1, V2, T1, T3 = 2.0, 1.6, 300, 360
V3 = V2 * T3 / T1
Q.append(mc(2,
    r'2.0 L 的理想氣體溫度為 300 K。第一步：氣體在恆溫下被壓縮至 1.6 L。第二步：氣體在恆定壓強下被加熱至 360 K。氣體的最終體積是多少？',
    r'2.0 L of an ideal gas is at 300 K. Step 1: the gas is compressed to 1.6 L at constant temperature. Step 2: the gas is heated to 360 K at constant pressure. What is the final volume of the gas?',
    '%s L' % sf(V3), ['%s L' % sf(V1 * T3 / T1), '%s L' % sf(V2 * T1 / T3), '%s L' % sf(V2)],
    r'第二步是定壓：$\dfrac{V_2}{T_2}=\dfrac{V_3}{T_3}$，第二步開始時 $V=1.6$ L、$T=300$ K（第一步溫度不變）。$V_3=1.6\times\dfrac{360}{300}=%s$ L。@1 漏了第一步；@2 把溫度比倒轉；@3 只計第一步。' % sf(V3),
    r'Step 2 is at constant pressure: $\dfrac{V_2}{T_2}=\dfrac{V_3}{T_3}$ with $V=1.6$ L and $T=300$ K at the start of step 2. $V_3=1.6\times\dfrac{360}{300}=%s$ L. @1 ignores step 1; @2 inverts the temperature ratio; @3 considers step 1 only.' % sf(V3)))

# ---- MC 11 兩步：定容加熱再等溫膨脹 ----
V1, T1, T2 = 3.0, 27 + 273, 127 + 273
V3 = V1 * T2 / T1
Q.append(mc(2,
    r'3.0 L 的理想氣體在 27 °C 時的壓強為 $1.2\times10^{5}$ Pa。第一步：體積不變，把氣體加熱至 127 °C。第二步：溫度保持 127 °C，讓氣體膨脹直至壓強回復至 $1.2\times10^{5}$ Pa。氣體的最終體積是多少？',
    r'3.0 L of an ideal gas at 27 °C has a pressure of $1.2\times10^{5}$ Pa. Step 1: the gas is heated to 127 °C at constant volume. Step 2: keeping the temperature at 127 °C, the gas expands until its pressure returns to $1.2\times10^{5}$ Pa. What is the final volume of the gas?',
    '%s L' % sf(V3, 2), ['%s L' % sf(3.0 * 127 / 27), '%s L' % sf(3.0 * T1 / T2), '3.0 L'],
    r'最初和最終壓強相同，整體相當於定壓：$\dfrac{V_1}{T_1}=\dfrac{V_3}{T_3}$，$V_3=3.0\times\dfrac{400}{300}=%s$ L。@1 用了攝氏溫度；@2 把溫度比倒轉；@3 以為壓強回復便體積回復。' % sf(V3, 2),
    r'The initial and final pressures are equal, so overall $\dfrac{V_1}{T_1}=\dfrac{V_3}{T_3}$: $V_3=3.0\times\dfrac{400}{300}=%s$ L. @1 uses Celsius temperatures; @2 inverts the ratio; @3 assumes the volume returns when the pressure returns.' % sf(V3, 2)))

# ---- MC 12 方格 p–V：A→B→C 求 T_C ----
Q.append(mc(2,
    r'圖中顯示一定質量的理想氣體由狀態 A 經 B 至 C 的變化。氣體在 A 的溫度為 400 K。氣體在 C 的溫度是多少？',
    r'The figure shows the change of a fixed mass of ideal gas from state A through B to C. The temperature of the gas at A is 400 K. What is the temperature of the gas at C?',
    '400 K', ['200 K', '800 K', '100 K'],
    r'$\dfrac{p_AV_A}{T_A}=\dfrac{p_CV_C}{T_C}$：$p_AV_A=3.0\times2.0=6.0$，$p_CV_C=1.5\times4.0=6.0$，所以 $T_C=T_A=400$ K（A 和 C 在同一條等溫線上）。@1 是 B 的溫度；@2 只計 BC 段的體積加倍；@3 把兩步的比例相乘了兩次減半。',
    r'$\dfrac{p_AV_A}{T_A}=\dfrac{p_CV_C}{T_C}$: $p_AV_A=3.0\times2.0=6.0$ and $p_CV_C=1.5\times4.0=6.0$, so $T_C=T_A=400$ K (A and C lie on the same isotherm). @1 is the temperature at B; @2 only doubles for BC from 400 K; @3 halves twice.',
    **figs(lambda L: pvgrid(L, 5, 1, 4, 1, [('L', (2, 3), (2, 1.5)), ('L', (2, 1.5), (4, 1.5))],
                             [(2, 3, 'A', 'above right'), (2, 1.5, 'B', 'below left'), (4, 1.5, 'C', 'above right')]))))

# ---- MC 13 選圖：等溫壓縮再定容加熱 ----
Q.append(mcpan(2,
    r'一定質量的氣體先在恆溫下被壓縮，然後在體積不變下被加熱。下列哪一幅 $p$–$V$ 圖最能表示整個過程？',
    r'A fixed mass of gas is first compressed at constant temperature and then heated at constant volume. Which $p$–$V$ graph best represents the whole process?',
    ([iso(3.8, 1.6, 2.4), ('L', (1.6, 1.5), (1.6, 3.6))], []),
    [([iso(1.6, 3.8, 2.4), ('L', (3.8, 0.632), (3.8, 2.2))], []),
     ([('L', (3.8, 0.8), (1.6, 0.8)), ('L', (1.6, 0.8), (1.6, 3.0))], []),
     ([iso(3.8, 1.6, 2.4), ('L', (1.6, 1.5), (3.6, 1.5))], [])],
    r'等溫壓縮：沿 $p\propto\dfrac{1}{V}$ 的曲線向左（$V$ 減小、$p$ 增大）；定容加熱：豎直向上。@1 是等溫膨脹再定容加熱；@2 第一步是定壓壓縮；@3 第二步是定壓膨脹。',
    r'Isothermal compression: along the curve $p\propto\dfrac{1}{V}$ to the left ($V$ decreases, $p$ increases). Heating at constant volume: vertically upward. @1 shows isothermal expansion first; @2 shows a constant-pressure compression first; @3 shows a constant-pressure expansion as the second step.'))

# ---- MC 14 定壓加熱求高度 ----
h1, T1, T2 = 30.0, 17 + 273, 75 + 273
h2 = h1 * T2 / T1
Q.append(mc(1,
    r'圖中的直立氣缸以一個可自由移動的活塞封住一段長 30.0 cm 的空氣柱，溫度為 17 °C。把氣缸放入熱水中，空氣慢慢被加熱至 75 °C。' + FRZ + '空氣柱的新長度是多少？',
    r'In the figure, a vertical cylinder contains an air column 30.0 cm long, sealed by a piston that is free to move. The temperature is 17 °C. The cylinder is put into hot water and the air is slowly heated to 75 °C. ' + FRE + ' What is the new length of the air column?',
    '%s cm' % sf(h2), ['%s cm' % sf(h1 * T1 / T2), '%s cm' % sf(h2 - h1, 2), '%s cm' % sf(h1 * 75 / 17)],
    r'壓強不變：$\dfrac{h_1}{T_1}=\dfrac{h_2}{T_2}$，$h_2=30.0\times\dfrac{348}{290}=%s$ cm。@1 把溫度比倒轉；@2 是活塞上升的距離；@3 用了攝氏溫度。' % sf(h2),
    r'Constant pressure: $\dfrac{h_1}{T_1}=\dfrac{h_2}{T_2}$, $h_2=30.0\times\dfrac{348}{290}=%s$ cm. @1 inverts the ratio; @2 is the distance risen by the piston; @3 uses Celsius temperatures.' % sf(h2),
    **figs(lambda L: wrap(cylv(L, hp=1.8, bath=True, dim='30.0 cm')))))

# ---- MC 15 擋塊在上方 ----
p1, h1, hs, T1, T3 = 1.2e5, 20, 25, 300, 450
T2 = T1 * hs / h1
p3 = p1 * T3 / T2
Q.append(mc(3,
    r'圖中的直立氣缸以一個可自由移動的活塞封住氣體，活塞底面最初距離缸底 20 cm，氣體溫度為 300 K，壓強為 $1.2\times10^{5}$ Pa。缸壁上有擋塊，活塞最多只可升至距離缸底 25 cm。氣體被慢慢加熱至 450 K。' + FRZ + '氣體的最終壓強是多少？',
    r'In the figure, a vertical cylinder contains gas sealed by a piston that is free to move. The bottom of the piston is initially 20 cm above the base of the cylinder; the gas is at 300 K and $1.2\times10^{5}$ Pa. Stops on the wall allow the piston to rise to at most 25 cm above the base. The gas is slowly heated to 450 K. ' + FRE + ' What is the final pressure of the gas?',
    Pa(p3), [Pa(p1, 2), Pa(p1 * T3 / T1, 2), Pa(p1 * h1 / hs, 2)],
    r'第一步（定壓）：活塞碰到擋塊時 $T=300\times\dfrac{25}{20}=%s$ K。第二步（定容）：$p=1.2\times10^{5}\times\dfrac{450}{%s}=%s$ Pa。@1 忽略擋塊；@2 以為全程定容；@3 用了波義耳定律。' % (g(T2), g(T2), sc5(p3)),
    r'Step 1 (constant pressure): the piston reaches the stops at $T=300\times\dfrac{25}{20}=%s$ K. Step 2 (constant volume): $p=1.2\times10^{5}\times\dfrac{450}{%s}=%s$ Pa. @1 ignores the stops; @2 assumes constant volume throughout; @3 applies Boyle’s law.' % (g(T2), g(T2), sc5(p3)),
    **figs(lambda L: wrap(cylv(L, hp=1.6, H=3.4, stops=[(2.25, 'above')], dim='20 cm')))))

# ---- MC 16 移走重物 ----
p0, A_, mp, ml, h1 = 1.0e5, 50e-4, 2.0, 8.0, 15.0
pa = p0 + (mp + ml) * G / A_
pb = p0 + mp * G / A_
h2 = h1 * pa / pb
Q.append(mc(3,
    r'一個直立氣缸的活塞質量為 2.0 kg，面積為 50 cm$^2$，活塞上放着一個 8.0 kg 的重物，氣柱長 15.0 cm。把重物慢慢移走，溫度保持不變。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + GZ + '活塞再次靜止時，氣柱的長度是多少？',
    r'The piston of a vertical cylinder has mass 2.0 kg and area 50 cm$^2$. An 8.0 kg load rests on the piston and the gas column is 15.0 cm long. The load is removed slowly and the temperature stays constant. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' ' + GE + ' What is the length of the gas column when the piston is at rest again?',
    '%s cm' % sf(h2), ['%s cm' % sf(h1 * (p0 + ml * G / A_) / p0), '%s cm' % sf(h1 * 10 / 2), '%s cm' % sf(h1 * pb / pa)],
    r'移走前 $p_1=1.0\times10^{5}+\dfrac{10.0\times9.81}{50\times10^{-4}}=%s$ Pa；移走後 $p_2=1.0\times10^{5}+\dfrac{2.0\times9.81}{50\times10^{-4}}=%s$ Pa。$h_2=15.0\times\dfrac{p_1}{p_2}=%s$ cm。@1 漏了活塞本身的重量；@2 漏了大氣壓強；@3 把比例倒轉。' % (sc5(pa, 4), sc5(pb, 4), sf(h2)),
    r'Before: $p_1=1.0\times10^{5}+\dfrac{10.0\times9.81}{50\times10^{-4}}=%s$ Pa; after: $p_2=1.0\times10^{5}+\dfrac{2.0\times9.81}{50\times10^{-4}}=%s$ Pa. $h_2=15.0\times\dfrac{p_1}{p_2}=%s$ cm. @1 ignores the weight of the piston; @2 ignores the atmospheric pressure; @3 inverts the ratio.' % (sc5(pa, 4), sc5(pb, 4), sf(h2)),
    **figs(lambda L: wrap(cylv(L, load='8.0 kg', piston_text='2.0 kg', dim='15.0 cm')))))

# ---- MC 17 倒轉氣缸 ----
p0, x, L1 = 1.0e5, 2.0e4, 12.0
L2 = L1 * (p0 + x) / (p0 - x)
Q.append(mc(3,
    r'圖 (a) 中的氣缸開口向上，活塞封住一段長 12 cm 的空氣柱；活塞的重量除以面積等於 $2.0\times10^{4}$ Pa。把氣缸慢慢倒轉成圖 (b) 的樣子，溫度保持不變，活塞沒有脫出。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + '圖 (b) 中空氣柱的長度 $L$ 是多少？',
    r'In Figure (a), the cylinder opens upward and the piston traps an air column 12 cm long. The weight of the piston divided by its area is $2.0\times10^{4}$ Pa. The cylinder is slowly turned upside down as in Figure (b). The temperature stays constant and the piston does not come out. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' What is the length $L$ of the air column in Figure (b)?',
    '%s cm' % sf(L2, 2), ['%s cm' % sf(L1 * (p0 - x) / (p0 + x), 2), '%s cm' % sf(L1 * (p0 + x) / p0, 3), '12 cm'],
    r'(a)：$p_1=1.0\times10^{5}+2.0\times10^{4}=1.2\times10^{5}$ Pa；(b)：$p_2=1.0\times10^{5}-2.0\times10^{4}=0.8\times10^{5}$ Pa。$L=12\times\dfrac{1.2}{0.8}=%s$ cm。@1 把比例倒轉；@2 以為倒轉後壓強等於大氣壓強；@3 以為長度不變。' % sf(L2, 2),
    r'(a): $p_1=1.0\times10^{5}+2.0\times10^{4}=1.2\times10^{5}$ Pa; (b): $p_2=1.0\times10^{5}-2.0\times10^{4}=0.8\times10^{5}$ Pa. $L=12\times\dfrac{1.2}{0.8}=%s$ cm. @1 inverts the ratio; @2 assumes the pressure becomes atmospheric; @3 assumes no change.' % sf(L2, 2),
    **figs(lambda L: wrap(cylv(L, hp=1.4, H=2.9, dim='12 cm', p0=False, title='(a)'),
                          cylinv(L, hp=0.5, H=2.9, dim='$L$', p0=False, ox=4.2, title='(b)')))))

# ---- MC 18 水平轉直立 ----
p0, Wt, A_, L1 = 1.01e5, 20.2, 10e-4, 24.0
p2 = p0 + Wt / A_
L2 = L1 * p0 / p2
Q.append(mc(2,
    r'一個水平氣缸以一個重 20.2 N、面積 10 cm$^2$ 的活塞封住一段長 24.0 cm 的空氣柱。把氣缸慢慢轉成直立，開口向上，溫度保持不變。大氣壓強為 $1.01\times10^{5}$ Pa。' + FRZ + '空氣柱的新長度是多少？',
    r'A horizontal cylinder contains an air column 24.0 cm long sealed by a piston of weight 20.2 N and area 10 cm$^2$. The cylinder is slowly turned upright with its open end facing up, at constant temperature. The atmospheric pressure is $1.01\times10^{5}$ Pa. ' + FRE + ' What is the new length of the air column?',
    '%s cm' % sf(L2), ['%s cm' % sf(L1 * p2 / p0), '%s cm' % sf(L1 * p0 / (p0 - Wt / A_)), '%s cm' % sf(L1 * p0 / (p0 + Wt / 10e-2))],
    r'水平時 $p_1=p_0=1.01\times10^{5}$ Pa；直立時 $p_2=1.01\times10^{5}+\dfrac{20.2}{10\times10^{-4}}=%s$ Pa。$L_2=24.0\times\dfrac{1.01}{%s}=%s$ cm。@1 把比例倒轉；@2 把重量減去（開口向下的情況）；@3 把面積誤作 $10\times10^{-2}$ m$^2$。' % (sc5(p2, 4), sf(p2 / 1e5, 4), sf(L2)),
    r'Horizontal: $p_1=p_0=1.01\times10^{5}$ Pa; upright: $p_2=1.01\times10^{5}+\dfrac{20.2}{10\times10^{-4}}=%s$ Pa. $L_2=24.0\times\dfrac{1.01}{%s}=%s$ cm. @1 inverts the ratio; @2 subtracts the weight (open end down); @3 uses $10\times10^{-2}$ m$^2$.' % (sc5(p2, 4), sf(p2 / 1e5, 4), sf(L2))))

# ---- MC 19 定壓加熱判斷 ----
Q.append(mcs(2,
    r'一個直立氣缸以一個可自由移動的活塞封住一些氣體，氣體被慢慢加熱。' + FRZ + r'下列哪些陳述是正確的？\\(1) 氣體的壓強保持不變。\\(2) 氣體的體積與其開氏溫度成正比。\\(3) 氣體對活塞的作用力增大。',
    r'A vertical cylinder contains some gas sealed by a piston that is free to move. The gas is heated slowly. ' + FRE + r' Which of the following statements are correct?\\(1) The pressure of the gas stays constant.\\(2) The volume of the gas is directly proportional to its kelvin temperature.\\(3) The force by the gas on the piston increases.',
    '12', ['1', '13', '123'],
    r'活塞慢慢上升，每一刻都平衡：$pA=p_0A+W$，$p$ 不變，(1) 對；定壓時 $V\propto T$，(2) 對；氣體對活塞的力 $=pA$ 不變，(3) 錯。',
    r'The piston rises slowly and is in equilibrium at every moment: $pA=p_0A+W$, so $p$ is constant, (1) is correct. At constant pressure $V\propto T$, (2) is correct. The force by the gas $=pA$ is unchanged, so (3) is wrong.'))

# ---- MC 20 向上拉活塞 ----
Wt, Fu, A_, p0 = 30, 10, 20e-4, 1.0e5
p = p0 + (Wt - Fu) / A_
Q.append(mc(2,
    r'圖中的直立氣缸以一個重 30 N、面積 20 cm$^2$ 的活塞封住一些氣體。一條細繩以 10 N 的力向上拉活塞，活塞靜止。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + '氣體的壓強是多少？',
    r'In the figure, a vertical cylinder contains some gas sealed by a piston of weight 30 N and area 20 cm$^2$. A string pulls the piston upward with a force of 10 N and the piston is at rest. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' What is the pressure of the gas?',
    Pa(p, 2), [Pa(p0 + (Wt + Fu) / A_, 2), Pa(p0 + Wt / A_, 3), Pa(p0 - (Wt - Fu) / A_, 2)],
    r'向上：$pA+F$；向下：$p_0A+W$。$p=p_0+\dfrac{W-F}{A}=1.0\times10^{5}+\dfrac{30-10}{20\times10^{-4}}=%s$ Pa。@1 把拉力當作向下；@2 忽略拉力；@3 把 $(W-F)/A$ 減去。' % sc5(p, 2),
    r'Upward: $pA+F$; downward: $p_0A+W$. $p=p_0+\dfrac{W-F}{A}=1.0\times10^{5}+\dfrac{30-10}{20\times10^{-4}}=%s$ Pa. @1 takes the pull as downward; @2 ignores the pull; @3 subtracts $(W-F)/A$.' % sc5(p, 2),
    **figs(lambda L: wrap(cylv(L, Fup='10 N', piston_text='30 N')))))

# ---- MC 21 直立注射器加砝碼 ----
A_, m_, p0 = 2.0e-4, 1.0, 1.0e5
dp = m_ * G / A_
Q.append(mc(1,
    r'圖中出口封住的直立注射器內有空氣，柱塞（連平台）的重量可略去不計，面積為 2.0 cm$^2$。在平台上放一個 1.0 kg 的砝碼，柱塞靜止。大氣壓強為 $1.0\times10^{5}$ Pa。' + 'Friction is negligible.'.replace('Friction is negligible.', '摩擦可略去不計。') + GZ + '注射器內空氣的壓強是多少？',
    r'In the figure, a vertical syringe with its outlet sealed contains air. The weight of the plunger (with the platform) is negligible and its area is 2.0 cm$^2$. A 1.0 kg mass is placed on the platform and the plunger is at rest. The atmospheric pressure is $1.0\times10^{5}$ Pa. Friction is negligible. ' + GE + ' What is the pressure of the air in the syringe?',
    Pa(p0 + dp), [Pa(p0 + m_ * G / 2.0e-2), r'$%s$ Pa' % sci(dp), Pa(p0 + m_ * G / 2.0e-6)],
    r'$p=p_0+\dfrac{mg}{A}=1.0\times10^{5}+\dfrac{1.0\times9.81}{2.0\times10^{-4}}=%s$ Pa。@1 用了 $2.0\times10^{-2}$ m$^2$；@2 漏了大氣壓強；@3 用了 $2.0\times10^{-6}$ m$^2$。' % sc5(p0 + dp),
    r'$p=p_0+\dfrac{mg}{A}=1.0\times10^{5}+\dfrac{1.0\times9.81}{2.0\times10^{-4}}=%s$ Pa. @1 uses $2.0\times10^{-2}$ m$^2$; @2 omits the atmospheric pressure; @3 uses $2.0\times10^{-6}$ m$^2$.' % sc5(p0 + dp),
    **figs(lambda L: syr_v(L, load='1.0 kg'))))

# ---- MC 22 選圖：擋塊下方，先定容再定壓 ----
Q.append(mcpan(2,
    r'一個直立氣缸內的活塞最初擱在擋塊上。氣體被慢慢加熱，活塞先保持不動，其後離開擋塊並慢慢上升。下列哪一幅 $p$–$V$ 圖最能表示整個過程？',
    r'The piston in a vertical cylinder initially rests on stops. The gas is heated slowly. The piston first stays at rest, then leaves the stops and rises slowly. Which $p$–$V$ graph best represents the whole process?',
    ([('L', (1.4, 1.2), (1.4, 3.0)), ('L', (1.4, 3.0), (3.8, 3.0))], []),
    [([('L', (1.4, 1.2), (3.8, 1.2)), ('L', (3.8, 1.2), (3.8, 3.0))], []),
     ([iso(1.4, 3.8, 3.6), ('L', (3.8, 0.947), (3.8, 3.0))], []),
     ([('L', (1.4, 3.0), (1.4, 1.2)), ('L', (1.4, 1.2), (3.8, 1.2))], [])],
    r'活塞未動時體積不變，壓強上升（豎直向上）；離開擋塊後壓強保持 $p_0+\dfrac{W}{A}$，體積增大（水平向右）。@1 次序倒轉；@2 第一步是等溫膨脹；@3 壓強下降，不合理。',
    r'While the piston is at rest, the volume is constant and the pressure rises (vertical, upward). After leaving the stops, the pressure stays at $p_0+\dfrac{W}{A}$ while the volume increases (horizontal, to the right). @1 has the order reversed; @2 starts with an isothermal expansion; @3 shows the pressure falling.'))

# ---- MC 23 兩步求溫度 ----
Ti = 320
Q.append(mc(2,
    r'一定質量的理想氣體溫度為 320 K。氣體先在恆溫下膨脹至原來體積的 2 倍，然後在體積不變下冷卻，直至壓強變為原來壓強的 $\dfrac{1}{4}$。氣體的最終溫度是多少？',
    r'A fixed mass of ideal gas is at 320 K. It first expands at constant temperature to twice its original volume, then cools at constant volume until its pressure is $\dfrac{1}{4}$ of the original pressure. What is the final temperature of the gas?',
    '%s K' % g(Ti / 2), ['%s K' % g(Ti / 4), '%s K' % g(Ti * 2), '%s K' % g(Ti / 8)],
    r'$\dfrac{pV}{T}$ 不變：$\dfrac{p\,V}{320}=\dfrac{(p/4)(2V)}{T}$，$T=320\times\dfrac{2}{4}=%s$ K。@1 忽略了體積加倍；@2 只計體積加倍（$320\times2$），忽略了壓強的改變；@3 把體積加倍也當作令溫度減半。' % g(Ti / 2),
    r'$\dfrac{pV}{T}$ is constant: $\dfrac{p\,V}{320}=\dfrac{(p/4)(2V)}{T}$, $T=320\times\dfrac{2}{4}=%s$ K. @1 ignores the doubling of volume; @2 only allows for the doubling of volume ($320\times2$) and ignores the change in pressure; @3 also halves for the volume change.' % g(Ti / 2)))

# ---- MC 24 分隔氣缸 ----
VX, VY, p1, TX = 300.0, 200.0, 1.0e5, 400
# p Vx = p1*VX*TX/300 ; p Vy = p1*VY
pf = (p1 * VX * TX / 300 + p1 * VY) / (VX + VY)
VXf = p1 * VX * TX / 300 / pf
Q.append(mc(3,
    r'圖中兩端封閉的水平氣缸由一個可自由移動的活塞分成 X、Y 兩部分。最初 X 的體積為 300 cm$^3$，Y 為 200 cm$^3$，兩邊空氣的壓強都是 $1.0\times10^{5}$ Pa，溫度都是 300 K。X 內的空氣被加熱至 400 K，Y 內的空氣保持 300 K。' + FRZ + '活塞再次靜止時，空氣的壓強是多少？',
    r'In the figure, a horizontal cylinder closed at both ends is divided into parts X and Y by a piston that is free to move. Initially X has a volume of 300 cm$^3$ and Y 200 cm$^3$; the air on both sides is at $1.0\times10^{5}$ Pa and 300 K. The air in X is heated to 400 K while the air in Y stays at 300 K. ' + FRE + ' What is the pressure of the air when the piston is at rest again?',
    Pa(pf), [Pa(p1 * TX / 300), Pa(p1, 2), Pa((p1 * TX / 300 + p1) / 2)],
    r'活塞靜止時兩邊壓強相等，設為 $p$。X：$pV_X=\dfrac{(1.0\times10^{5})(300)(400)}{300}$；Y：$pV_Y=(1.0\times10^{5})(200)$。相加，$p(500)=6.0\times10^{7}$，$p=%s$ Pa。@1 以為活塞不動（定容）；@2 以為活塞可動所以壓強不變；@3 把兩邊壓強平均。' % sc5(pf),
    r'When the piston is at rest, both sides have the same pressure $p$. X: $pV_X=\dfrac{(1.0\times10^{5})(300)(400)}{300}$; Y: $pV_Y=(1.0\times10^{5})(200)$. Adding, $p(500)=6.0\times10^{7}$, $p=%s$ Pa. @1 assumes the piston does not move; @2 assumes the pressure is unchanged because the piston is free; @3 averages the two pressures.' % sc5(pf),
    **figs(lambda L: cyldiv(L, xp=3.0, notes=('300 cm$^3$', '200 cm$^3$')))))

# ---- MC 25 抵住活塞需要的力 ----
p, p0, A_ = 1.6e5, 1.0e5, 5.0e-4
F_ = (p - p0) * A_
Q.append(mc(2,
    r'一支水平注射器的出口被封住，柱塞面積為 5.0 cm$^2$。柱塞被推入後，注射器內空氣的壓強為 $1.6\times10^{5}$ Pa。大氣壓強為 $1.0\times10^{5}$ Pa。摩擦可略去不計。要使柱塞保持靜止，需要向內推的力是多少？',
    r'A horizontal syringe has its outlet sealed. The plunger has an area of 5.0 cm$^2$. After the plunger is pushed in, the pressure of the air inside is $1.6\times10^{5}$ Pa. The atmospheric pressure is $1.0\times10^{5}$ Pa. Friction is negligible. What inward force is needed to keep the plunger at rest?',
    '%s N' % g(F_), ['%s N' % g(p * A_), '%s N' % g(p0 * A_), '%s N' % g((p - p0) * 5.0e-2)],
    r'$F=(p-p_0)A=(1.6-1.0)\times10^{5}\times5.0\times10^{-4}=%s$ N。@1 忽略了大氣從外面推柱塞；@2 只計大氣壓力；@3 用了 $5.0\times10^{-2}$ m$^2$。' % g(F_),
    r'$F=(p-p_0)A=(1.6-1.0)\times10^{5}\times5.0\times10^{-4}=%s$ N. @1 ignores the push of the atmosphere on the outside; @2 only considers the atmospheric force; @3 uses $5.0\times10^{-2}$ m$^2$.' % g(F_),
    **figs(lambda L: syr_h(L, xp=2.4, F='$F$'))))

# ---- MC 26 倒置氣缸懸掛重物 ----
p0, mp, mh, A_ = 1.01e5, 0.50, 2.5, 12e-4
p = p0 - (mp + mh) * G / A_
Q.append(mc(2,
    r'圖中的氣缸頂部封閉、底部開口，一個質量 0.50 kg、面積 12 cm$^2$ 的活塞在氣體下方，活塞下用細繩懸掛着一個 2.5 kg 的重物，整個系統靜止。大氣壓強為 $1.01\times10^{5}$ Pa。' + FRZ + GZ + '氣體的壓強是多少？',
    r'In the figure, a cylinder is closed at the top and open at the bottom. A piston of mass 0.50 kg and area 12 cm$^2$ is below the gas, and a 2.5 kg load hangs from the piston by a string. The system is at rest. The atmospheric pressure is $1.01\times10^{5}$ Pa. ' + FRE + ' ' + GE + ' What is the pressure of the gas?',
    Pa(p), [Pa(p0 + (mp + mh) * G / A_), Pa(p0 - mh * G / A_), r'$%s$ Pa' % sci((mp + mh) * G / A_)],
    r'$p_0A=pA+(m_\text{活塞}+m_\text{重物})g$，$p=1.01\times10^{5}-\dfrac{3.0\times9.81}{12\times10^{-4}}=%s$ Pa。@1 把重量加上；@2 漏了活塞本身的質量；@3 只計 $mg/A$。' % sc5(p),
    r'$p_0A=pA+(m_\text{piston}+m_\text{load})g$, so $p=1.01\times10^{5}-\dfrac{3.0\times9.81}{12\times10^{-4}}=%s$ Pa. @1 adds the weights; @2 omits the mass of the piston; @3 gives $mg/A$ only.' % sc5(p),
    **figs(lambda L: wrap(cylinv(L, hang='2.5 kg', piston_text='0.50 kg')))))

# ---- MC 27 大氣壓強下降（判斷）----
Q.append(mcs(3,
    r'一個直立氣缸以一個可自由移動的活塞封住一些氣體，活塞靜止。天氣轉變，大氣壓強慢慢下降，氣體溫度保持不變。' + FRZ + r'下列哪些陳述是正確的？\\(1) 氣體的壓強下降。\\(2) 氣體的體積增大。\\(3) 氣體壓強與大氣壓強之差保持不變。',
    r'A vertical cylinder contains some gas sealed by a piston that is free to move, and the piston is at rest. The weather changes and the atmospheric pressure falls slowly, while the temperature of the gas stays constant. ' + FRE + r' Which of the following statements are correct?\\(1) The pressure of the gas falls.\\(2) The volume of the gas increases.\\(3) The difference between the gas pressure and the atmospheric pressure stays constant.',
    '123', ['12', '13', '3'],
    r'$p=p_0+\dfrac{W}{A}$：$p_0$ 下降，$p$ 也下降，(1) 對；溫度不變，$pV$ 不變，體積增大，(2) 對；$p-p_0=\dfrac{W}{A}$ 不變，(3) 對。',
    r'$p=p_0+\dfrac{W}{A}$: as $p_0$ falls, $p$ falls, so (1) is correct. At constant temperature $pV$ is constant, so the volume increases, (2) is correct. $p-p_0=\dfrac{W}{A}$ is unchanged, (3) is correct.'))

# ---- MC 28 哪一點溫度最高 ----
Q.append(mc(1,
    r'圖中的 P、Q、R、S 表示一定質量的理想氣體的四個狀態。在哪一個狀態，氣體的溫度最高？',
    r'In the figure, P, Q, R and S represent four states of a fixed mass of ideal gas. In which state is the temperature of the gas the highest?',
    'Q', ['P', 'R', 'S'],
    r'$T\propto pV$。P：$1.0\times5.0=5.0$；Q：$2.0\times3.0=6.0$；R：$3.0\times1.5=4.5$；S：$4.0\times1.0=4.0$。Q 的 $pV$ 最大，溫度最高。選 @1（P）是只看壓強最大；選 @3（S）是只看體積最大。',
    r'$T\propto pV$. P: $1.0\times5.0=5.0$; Q: $2.0\times3.0=6.0$; R: $3.0\times1.5=4.5$; S: $4.0\times1.0=4.0$. Q has the largest $pV$ and hence the highest temperature. Choosing @1 (P) considers pressure only; choosing @3 (S) considers volume only.',
    letter='B',
    **figs(lambda L: pvgrid(L, 5, 1, 6, 1, [], [(1, 5, 'P', 'above right'), (2, 3, 'Q', 'above right'), (3, 1.5, 'R', 'above right'), (4, 1, 'S', 'above right')]))))

# ---- MC 29 兩步：等溫壓縮再定壓冷卻 ----
V1, p1, p2, T1, T3 = 5.0, 1.0e5, 2.5e5, 300, 240
V2 = V1 * p1 / p2
V3 = V2 * T3 / T1
Q.append(mc(2,
    r'5.0 L 的理想氣體壓強為 $1.0\times10^{5}$ Pa，溫度為 300 K。氣體先在恆溫下被壓縮至 $2.5\times10^{5}$ Pa，然後在恆定壓強下冷卻至 240 K。氣體的最終體積是多少？',
    r'5.0 L of an ideal gas is at $1.0\times10^{5}$ Pa and 300 K. It is first compressed at constant temperature to $2.5\times10^{5}$ Pa, then cooled at constant pressure to 240 K. What is the final volume of the gas?',
    '%s L' % sf(V3, 2), ['%s L' % sf(V1 * T3 / T1, 2), '%s L' % sf(V2, 2), '%s L' % sf(V2 * T1 / T3, 3)],
    r'第一步：$V_2=5.0\times\dfrac{1.0}{2.5}=%s$ L；第二步：$V_3=2.0\times\dfrac{240}{300}=%s$ L。@1 漏了第一步；@2 只計第一步；@3 把溫度比倒轉。' % (sf(V2, 2), sf(V3, 2)),
    r'Step 1: $V_2=5.0\times\dfrac{1.0}{2.5}=%s$ L; step 2: $V_3=2.0\times\dfrac{240}{300}=%s$ L. @1 ignores step 1; @2 considers step 1 only; @3 inverts the temperature ratio.' % (sf(V2, 2), sf(V3, 2))))

# ---- MC 30 平衡方程 ----
Q.append(mc(1,
    r'圖中的直立氣缸以一個重量為 $W$、面積為 $A$ 的活塞封住氣體，活塞上放着一個重量為 $W_1$ 的重物，活塞靜止。大氣壓強為 $p_0$，氣體壓強為 $p$。' + FRZ + '下列哪一條式是正確的？',
    r'In the figure, a vertical cylinder contains gas sealed by a piston of weight $W$ and area $A$. A load of weight $W_1$ rests on the piston and the piston is at rest. The atmospheric pressure is $p_0$ and the gas pressure is $p$. ' + FRE + ' Which equation is correct?',
    r'$pA=p_0A+W+W_1$', [r'$pA=W+W_1$', r'$p_0A=pA+W+W_1$', r'$p=p_0+W+W_1$'],
    r'活塞（連重物）受向上的 $pA$，向下的 $p_0A$、$W$ 和 $W_1$，合力為零：$pA=p_0A+W+W_1$。@1 漏了大氣；@2 方向弄錯；@3 把力與壓強直接相加，單位不合。',
    r'The piston (with the load) is acted on by $pA$ upward, and $p_0A$, $W$ and $W_1$ downward. Net force zero: $pA=p_0A+W+W_1$. @1 omits the atmosphere; @2 has the directions wrong; @3 adds forces to pressures, which is dimensionally wrong.',
    **figs(lambda L: wrap(cylv(L, load='$W_1$', piston_text='$W$')))))

# ---- MC 31 擋塊對活塞的力 ----
p0, A_, Wt, p = 1.0e5, 20e-4, 40, 1.1e5
N_ = p0 * A_ + Wt - p * A_
Q.append(mc(2,
    r'圖中的直立氣缸內，一個重 40 N、面積 20 cm$^2$ 的活塞擱在擋塊上。氣體的壓強為 $1.1\times10^{5}$ Pa，大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + '擋塊對活塞的總作用力是多少？',
    r'In the figure, a piston of weight 40 N and area 20 cm$^2$ rests on the stops of a vertical cylinder. The gas pressure is $1.1\times10^{5}$ Pa and the atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' What is the total force exerted by the stops on the piston?',
    ('%s N，向上' % g(N_), '%s N upward' % g(N_)), [('40 N，向上', '40 N upward'), ('%s N，向上' % g(Wt + p * A_ - p0 * A_), '%s N upward' % g(Wt + p * A_ - p0 * A_)), ('%s N，向下' % g(N_), '%s N downward' % g(N_))],
    r'向下：$p_0A+W=200+40=240$ N；向上：$pA=220$ N。擋塊須向上提供 $240-220=%s$ N。@1 忽略了兩邊氣體的力；@2 把氣體的力和大氣的力方向弄錯；@3 方向錯。' % g(N_),
    r'Downward: $p_0A+W=200+40=240$ N; upward: $pA=220$ N. The stops must provide $240-220=%s$ N upward. @1 ignores the gas forces; @2 reverses the gas and atmospheric forces; @3 has the wrong direction.' % g(N_),
    **figs(lambda L: wrap(cylv(L, hp=1.6, stops=[(1.6, 'below')], piston_text='40 N')))))

# ---- MC 32 活塞剛離開擋塊的溫度 ----
T1, p1, p0, Wt, A_ = 280, 0.95e5, 1.0e5, 50, 25e-4
pr = p0 + Wt / A_
T2 = T1 * pr / p1
Q.append(mc(3,
    r'一個直立氣缸內，一個重 50 N、面積 25 cm$^2$ 的活塞擱在擋塊上。氣體的溫度為 280 K，壓強為 $0.95\times10^{5}$ Pa。大氣壓強為 $1.0\times10^{5}$ Pa。氣體被慢慢加熱。' + FRZ + '活塞剛開始上升時，氣體的溫度是多少？',
    r'In a vertical cylinder, a piston of weight 50 N and area 25 cm$^2$ rests on stops. The gas is at 280 K and $0.95\times10^{5}$ Pa. The atmospheric pressure is $1.0\times10^{5}$ Pa. The gas is heated slowly. ' + FRE + ' What is the temperature of the gas when the piston just starts to rise?',
    '%s K' % sf(T2), ['%s K' % sf(T1 * p0 / p1), '%s K' % sf(T1 * pr / p0), '%s K' % sf(T1 * p1 / pr)],
    r'活塞剛上升時 $p=p_0+\dfrac{W}{A}=1.0\times10^{5}+\dfrac{50}{25\times10^{-4}}=1.2\times10^{5}$ Pa。定容：$T=280\times\dfrac{1.2}{0.95}=%s$ K。@1 漏了活塞的重量；@2 誤以大氣壓強作原來壓強；@3 把比例倒轉。' % sf(T2),
    r'When the piston just rises, $p=p_0+\dfrac{W}{A}=1.0\times10^{5}+\dfrac{50}{25\times10^{-4}}=1.2\times10^{5}$ Pa. Constant volume: $T=280\times\dfrac{1.2}{0.95}=%s$ K. @1 ignores the weight; @2 uses the atmospheric pressure as the initial pressure; @3 inverts the ratio.' % sf(T2)))

# ---- MC 33 推入再加熱 ----
L1, L2, p1, T1, T2 = 18, 12, 1.0e5, 290, 348
p2 = p1 * L1 / L2
p3 = p2 * T2 / T1
Q.append(mc(2,
    r'一支出口封住的注射器內，空氣柱長 18 cm，壓強為 $1.0\times10^{5}$ Pa，溫度為 290 K。第一步：把柱塞慢慢推入，使空氣柱長 12 cm，溫度不變。第二步：把柱塞固定，把空氣加熱至 348 K。空氣的最終壓強是多少？',
    r'A syringe with its outlet sealed contains an air column 18 cm long at $1.0\times10^{5}$ Pa and 290 K. Step 1: the plunger is pushed in slowly until the air column is 12 cm long, at constant temperature. Step 2: the plunger is fixed and the air is heated to 348 K. What is the final pressure of the air?',
    Pa(p3, 2), [Pa(p2, 2), Pa(p1 * T2 / T1, 2), Pa(p1 * L2 / L1 * T2 / T1, 3)],
    r'第一步：$p_2=1.0\times10^{5}\times\dfrac{18}{12}=1.5\times10^{5}$ Pa；第二步：$p_3=1.5\times10^{5}\times\dfrac{348}{290}=%s$ Pa。@1 只計第一步；@2 漏了第一步；@3 第一步的比例倒轉。' % sc5(p3, 2),
    r'Step 1: $p_2=1.0\times10^{5}\times\dfrac{18}{12}=1.5\times10^{5}$ Pa; step 2: $p_3=1.5\times10^{5}\times\dfrac{348}{290}=%s$ Pa. @1 considers step 1 only; @2 ignores step 1; @3 inverts the ratio in step 1.' % sc5(p3, 2)))

# ---- piston SQ ----
# SQ1 直立氣缸加砝碼
m_, A_, p0, mx, h1 = 2.5, 15e-4, 1.01e5, 1.5, 18.0
p1 = p0 + m_ * G / A_
p2 = p1 + mx * G / A_
h2 = h1 * p1 / p2
Q.append(sq(1,
    r'圖中的直立氣缸以一個質量 2.5 kg、面積 15 cm$^2$ 的活塞封住一段長 18.0 cm 的空氣柱，活塞靜止。大氣壓強為 $1.01\times10^{5}$ Pa。' + FRZ + GZ,
    r'In the figure, a vertical cylinder contains an air column 18.0 cm long sealed by a piston of mass 2.5 kg and area 15 cm$^2$. The piston is at rest. The atmospheric pressure is $1.01\times10^{5}$ Pa. ' + FRE + ' ' + GE,
    [P(2, 3, '求空氣的壓強。', 'Find the pressure of the air.',
       r'$p_1=p_0+\dfrac{mg}{A}=1.01\times10^{5}+\dfrac{2.5\times9.81}{15\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p1),
       r'$p_1=p_0+\dfrac{mg}{A}=1.01\times10^{5}+\dfrac{2.5\times9.81}{15\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p1), '1M+1A'),
     P(2, 3, '把一個 1.5 kg 的砝碼慢慢放在活塞上，溫度保持不變。求空氣柱的新長度。',
       'A 1.5 kg mass is placed gently on the piston and the temperature stays constant. Find the new length of the air column.',
       r'$p_2=%s+\dfrac{1.5\times9.81}{15\times10^{-4}}=%s$ Pa \quad 1M\\$h_2=\dfrac{p_1h_1}{p_2}=\dfrac{%s\times18.0}{%s}=%s$ cm \quad 1A' % (sc5(p1), sc5(p2), sf(p1 / 1e5), sf(p2 / 1e5), sf(h2)),
       r'$p_2=%s+\dfrac{1.5\times9.81}{15\times10^{-4}}=%s$ Pa \quad 1M\\$h_2=\dfrac{p_1h_1}{p_2}=\dfrac{%s\times18.0}{%s}=%s$ cm \quad 1A' % (sc5(p1), sc5(p2), sf(p1 / 1e5), sf(p2 / 1e5), sf(h2)), '1M+1A')],
    **figs(lambda L: wrap(cylv(L, piston_text='2.5 kg', dim='18.0 cm')))))

# SQ2 水平氣缸擋塊
p, p0, A_ = 1.5e5, 1.0e5, 30e-4
Fg, Fa = p * A_, p0 * A_
Q.append(sq(1,
    r'圖中的水平氣缸以一個面積 30 cm$^2$ 的活塞封住一些氣體，氣體的壓強為 $1.5\times10^{5}$ Pa。活塞被擋塊擋着而保持靜止。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ,
    r'In the figure, a horizontal cylinder contains some gas at $1.5\times10^{5}$ Pa, sealed by a piston of area 30 cm$^2$. The piston is held at rest by the stops. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE,
    [P(1, 2, '求氣體對活塞的作用力。', 'Find the force exerted by the gas on the piston.',
       r'$F=pA=1.5\times10^{5}\times30\times10^{-4}=%s$ N \quad 1A' % g(Fg), r'$F=pA=1.5\times10^{5}\times30\times10^{-4}=%s$ N \quad 1A' % g(Fg), '1A'),
     P(1, 2, '求大氣對活塞的作用力。', 'Find the force exerted by the atmosphere on the piston.',
       r'$F=p_0A=1.0\times10^{5}\times30\times10^{-4}=%s$ N \quad 1A' % g(Fa), r'$F=p_0A=1.0\times10^{5}\times30\times10^{-4}=%s$ N \quad 1A' % g(Fa), '1A'),
     P(2, 2, '求擋塊對活塞的總作用力的量值和方向。', 'Find the magnitude and direction of the total force exerted by the stops on the piston.',
       r'$%s-%s=%s$ N \quad 1M\\方向向左（指向氣體） \quad 1A' % (g(Fg), g(Fa), g(Fg - Fa)),
       r'$%s-%s=%s$ N \quad 1M\\directed to the left (towards the gas) \quad 1A' % (g(Fg), g(Fa), g(Fg - Fa)), '1M+1A')],
    **figs(lambda L: wrap(cylh(L, xp=2.4, stops=2.68, rod=False)))))

# SQ3 擋塊在上方 + 略圖
V1, V2, T1, p1, T3 = 0.60, 0.75, 290, 1.2e5, 435
T2 = T1 * V2 / V1
p3 = p1 * T3 / T2
Q.append(sq(2,
    r'圖中的直立氣缸以一個可自由移動的活塞封住 0.60 L 氣體，氣體的壓強為 $1.2\times10^{5}$ Pa，溫度為 290 K。缸壁上的擋塊使氣體體積最多只可達 0.75 L。氣體被慢慢加熱至 435 K。' + FRZ,
    r'In the figure, a vertical cylinder contains 0.60 L of gas at $1.2\times10^{5}$ Pa and 290 K, sealed by a piston that is free to move. The stops on the wall allow the gas volume to reach at most 0.75 L. The gas is heated slowly to 435 K. ' + FRE,
    [P(2, 3, '求活塞剛碰到擋塊時氣體的溫度。', 'Find the temperature of the gas when the piston just reaches the stops.',
       r'壓強不變：$\dfrac{0.60}{290}=\dfrac{0.75}{T}$ \quad 1M\\$T=%s$ K \quad 1A' % sf(T2), r'Constant pressure: $\dfrac{0.60}{290}=\dfrac{0.75}{T}$ \quad 1M\\$T=%s$ K \quad 1A' % sf(T2), '1M+1A'),
     P(2, 3, '求氣體的最終壓強。', 'Find the final pressure of the gas.',
       r'體積不變：$p=1.2\times10^{5}\times\dfrac{435}{%s}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(T2), sc5(p3)),
       r'Constant volume: $p=1.2\times10^{5}\times\dfrac{435}{%s}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(T2), sc5(p3)), '1M+1A'),
     P(2, 4, '在 $p$–$V$ 圖上略畫整個過程，並標示轉折點的數值。', 'Sketch the whole process on a $p$–$V$ graph and label the values at the turning point.',
       r'由 (0.60 L, $1.2\times10^{5}$ Pa) 到 (0.75 L, $1.2\times10^{5}$ Pa) 的水平線，向右 \quad 1\\再由 0.75 L 豎直向上至 $%s$ Pa \quad 1' % sc5(p3),
       r'Horizontal line to the right from (0.60 L, $1.2\times10^{5}$ Pa) to (0.75 L, $1.2\times10^{5}$ Pa) \quad 1\\then a vertical line upward at 0.75 L to $%s$ Pa \quad 1' % sc5(p3), '1+1')],
    **figs(lambda L: wrap(cylv(L, hp=1.6, H=3.4, stops=[(2.1, 'above')], dim='0.60 L')))))

# SQ4 倒置氣缸懸掛重物
p0, mp, mh, A_, L1 = 1.0e5, 1.0, 3.0, 20e-4, 16.0
p1 = p0 - (mp + mh) * G / A_
p2 = p0 - mp * G / A_
L2 = L1 * p1 / p2
Q.append(sq(2,
    r'圖中的氣缸頂部封閉、底部開口，一個質量 1.0 kg、面積 20 cm$^2$ 的活塞在氣體下方，活塞下懸掛着一個 3.0 kg 的重物，系統靜止，氣柱長 16.0 cm。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + GZ,
    r'In the figure, a cylinder is closed at the top and open at the bottom. A piston of mass 1.0 kg and area 20 cm$^2$ is below the gas, with a 3.0 kg load hanging from it. The system is at rest and the gas column is 16.0 cm long. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' ' + GE,
    [P(2, 3, '解釋為何氣體的壓強小於大氣壓強。', 'Explain why the pressure of the gas is less than the atmospheric pressure.',
       r'大氣向上推活塞，氣體向下推活塞，活塞和重物的重量向下。 \quad 1\\向上的大氣壓力要等於氣體壓力加重量，所以 $p_0A>pA$，$p<p_0$。 \quad 1',
       r'The atmosphere pushes the piston up; the gas pushes it down, and the weights of the piston and load act downward. \quad 1\\The upward atmospheric force equals the gas force plus the weights, so $p_0A>pA$ and $p<p_0$. \quad 1', '1+1'),
     P(2, 3, '求氣體的壓強。', 'Find the pressure of the gas.',
       r'$p_1=1.0\times10^{5}-\dfrac{(1.0+3.0)\times9.81}{20\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p1),
       r'$p_1=1.0\times10^{5}-\dfrac{(1.0+3.0)\times9.81}{20\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p1), '1M+1A'),
     P(2, 3, '把重物慢慢除去，溫度保持不變。求氣柱的新長度。', 'The load is removed slowly and the temperature stays constant. Find the new length of the gas column.',
       r'$p_2=1.0\times10^{5}-\dfrac{1.0\times9.81}{20\times10^{-4}}=%s$ Pa \quad 1M\\$L_2=\dfrac{%s\times16.0}{%s}=%s$ cm \quad 1A' % (sc5(p2), sf(p1 / 1e5), sf(p2 / 1e5), sf(L2)),
       r'$p_2=1.0\times10^{5}-\dfrac{1.0\times9.81}{20\times10^{-4}}=%s$ Pa \quad 1M\\$L_2=\dfrac{%s\times16.0}{%s}=%s$ cm \quad 1A' % (sc5(p2), sf(p1 / 1e5), sf(p2 / 1e5), sf(L2)), '1M+1A')],
    **figs(lambda L: wrap(cylinv(L, hang='3.0 kg', piston_text='1.0 kg', dim='16.0 cm')))))

# SQ5 水浴加熱 + 攝氏錯誤
h1, c1, c2 = 15.0, 20, 80
T1, T2 = c1 + 273, c2 + 273
h2 = h1 * T2 / T1
hw = h1 * c2 / c1
Q.append(sq(1,
    r'圖中的直立氣缸以一個可自由移動的活塞封住一段空氣柱，氣缸放在水中。水溫為 20 °C 時，空氣柱長 15.0 cm。水被慢慢加熱至 80 °C。' + FRZ,
    r'In the figure, a vertical cylinder in water contains an air column sealed by a piston that is free to move. When the water is at 20 °C, the air column is 15.0 cm long. The water is heated slowly to 80 °C. ' + FRE,
    [P(2, 3, '在加熱期間，空氣的哪一個量保持不變？解釋你的答案。', 'Which quantity of the air remains unchanged during heating? Explain your answer.',
       r'壓強保持不變 \quad 1\\活塞慢慢移動，一直平衡，$p=p_0+\dfrac{W}{A}$，$p_0$、$W$、$A$ 都不變 \quad 1',
       r'The pressure stays constant \quad 1\\The piston moves slowly and is always in equilibrium, $p=p_0+\dfrac{W}{A}$, where $p_0$, $W$ and $A$ do not change \quad 1', '1+1'),
     P(2, 3, '求空氣柱的新長度。', 'Find the new length of the air column.',
       r'$\dfrac{15.0}{293}=\dfrac{h_2}{353}$ \quad 1M\\$h_2=%s$ cm \quad 1A' % sf(h2), r'$\dfrac{15.0}{293}=\dfrac{h_2}{353}$ \quad 1M\\$h_2=%s$ cm \quad 1A' % sf(h2), '1M+1A'),
     P(2, 3, '一名學生用攝氏溫度計算，會得到甚麼答案？解釋為何這答案不合理。', 'What answer would a student get by using Celsius temperatures? Explain why this answer is unreasonable.',
       r'$15.0\times\dfrac{80}{20}=%s$ cm \quad 1A\\體積只與開氏溫度成正比；由 293 K 到 353 K 只增加約 20\%%，長度不可能變為 4 倍 \quad 1' % sf(hw),
       r'$15.0\times\dfrac{80}{20}=%s$ cm \quad 1A\\Volume is proportional to the kelvin temperature only; from 293 K to 353 K is only about a 20\%% increase, so the length cannot become 4 times \quad 1' % sf(hw), '1A+1')],
    **figs(lambda L: wrap(cylv(L, bath=True, dim='15.0 cm')))))

# SQ6 分隔氣缸（難）
VX, VY, p1, T1, TX = 250.0, 250.0, 1.2e5, 300, 360
nX = p1 * VX / T1 * TX     # p VX'
nY = p1 * VY              # p VY'
pf = (nX + nY) / (VX + VY)
VXf = nX / pf
Q.append(sq(3,
    r'圖中兩端封閉的水平氣缸由一個可自由移動的活塞分成 X、Y 兩部分。最初兩部分的體積都是 250 cm$^3$，空氣的壓強都是 $1.2\times10^{5}$ Pa，溫度都是 300 K。X 內的空氣被慢慢加熱至 360 K，Y 內的空氣保持 300 K。' + FRZ,
    r'In the figure, a horizontal cylinder closed at both ends is divided into parts X and Y by a piston that is free to move. Initially both parts have a volume of 250 cm$^3$, and the air in each is at $1.2\times10^{5}$ Pa and 300 K. The air in X is heated slowly to 360 K, while the air in Y stays at 300 K. ' + FRE,
    [P(1, 2, '解釋為何活塞靜止時，X 和 Y 內空氣的壓強相等。', 'Explain why the pressures of the air in X and Y are equal when the piston is at rest.',
       r'活塞靜止，兩邊空氣對活塞的力大小相等；兩邊面積相同，所以壓強相等 \quad 1',
       r'The piston is at rest, so the forces from the air on the two sides are equal; the areas are the same, so the pressures are equal \quad 1', '1'),
     P(4, 5, '求最終的空氣壓強及 X 的最終體積。', 'Find the final pressure of the air and the final volume of X.',
       r'X：$pV_X=\dfrac{1.2\times10^{5}\times250\times360}{300}=%s$ \quad 1M\\Y：$pV_Y=1.2\times10^{5}\times250=%s$ \quad 1M\\$V_X+V_Y=500$ cm$^3$，$p=\dfrac{%s}{500}=%s$ Pa \quad 1A\\$V_X=%s$ cm$^3$ \quad 1A' % (sci(nX, 3), sci(nY, 2), sci(nX + nY, 3), sc5(pf), sf(VXf)),
       r'X: $pV_X=\dfrac{1.2\times10^{5}\times250\times360}{300}=%s$ \quad 1M\\Y: $pV_Y=1.2\times10^{5}\times250=%s$ \quad 1M\\$V_X+V_Y=500$ cm$^3$, $p=\dfrac{%s}{500}=%s$ Pa \quad 1A\\$V_X=%s$ cm$^3$ \quad 1A' % (sci(nX, 3), sci(nY, 2), sci(nX + nY, 3), sc5(pf), sf(VXf)), '2M+2A')],
    **figs(lambda L: cyldiv(L, xp=2.36, notes=('250 cm$^3$', '250 cm$^3$')))))

# SQ7 方格 p–V：A→B→C
Q.append(sq(2,
    r'圖中顯示一定質量的理想氣體由狀態 A 經 B 至 C 的變化。氣體在 A 的溫度為 200 K。',
    r'The figure shows the change of a fixed mass of ideal gas from state A through B to C. The temperature of the gas at A is 200 K.',
    [P(1, 2, '描述 A 至 B 的過程中氣體的哪一個量保持不變。', 'State which quantity of the gas stays constant from A to B.',
       r'壓強 \quad 1', r'pressure \quad 1', '1'),
     P(2, 3, '求氣體在 B 的溫度。', 'Find the temperature of the gas at B.',
       r'$\dfrac{1.0}{200}=\dfrac{3.0}{T_B}$ \quad 1M\\$T_B=600$ K \quad 1A', r'$\dfrac{1.0}{200}=\dfrac{3.0}{T_B}$ \quad 1M\\$T_B=600$ K \quad 1A', '1M+1A'),
     P(2, 3, '求氣體在 C 的溫度。', 'Find the temperature of the gas at C.',
       r'B 至 C 體積不變：$T_C=600\times\dfrac{1.0}{2.0}$ \quad 1M\\$=300$ K \quad 1A', r'B to C at constant volume: $T_C=600\times\dfrac{1.0}{2.0}$ \quad 1M\\$=300$ K \quad 1A', '1M+1A')],
    **figs(lambda L: pvgrid(L, 4, 1, 3, 1, [('L', (1, 2), (3, 2)), ('L', (3, 2), (3, 1))],
                             [(1, 2, 'A', 'above left'), (3, 2, 'B', 'above right'), (3, 1, 'C', 'below right')]))))

# SQ8 瓶塞彈出
A_, Fmax, p1, T1 = 3.0e-4, 9.0, 1.0e5, 27 + 273
dp = Fmax / A_
p2 = p1 + dp
T2 = T1 * p2 / p1
Q.append(sq(2,
    r'一個玻璃瓶以一個面積 3.0 cm$^2$ 的瓶塞塞住。瓶內空氣在 27 °C 時的壓強等於大氣壓強 $1.0\times10^{5}$ Pa。當瓶內外空氣對瓶塞的作用力之差超過 9.0 N 時，瓶塞便會被推出。瓶被慢慢加熱，瓶的容積不變。',
    r'A glass bottle is sealed with a cork of area 3.0 cm$^2$. At 27 °C the air inside is at the atmospheric pressure of $1.0\times10^{5}$ Pa. The cork will be pushed out when the difference between the forces on it from the air inside and outside exceeds 9.0 N. The bottle is heated slowly and its volume stays constant.',
    [P(2, 3, '求瓶塞剛被推出時瓶內空氣的壓強。', 'Find the pressure of the air inside when the cork is just pushed out.',
       r'$\Delta p=\dfrac{9.0}{3.0\times10^{-4}}=%s$ Pa \quad 1M\\$p=%s$ Pa \quad 1A' % (sci(dp, 2), sc5(p2, 2)),
       r'$\Delta p=\dfrac{9.0}{3.0\times10^{-4}}=%s$ Pa \quad 1M\\$p=%s$ Pa \quad 1A' % (sci(dp, 2), sc5(p2, 2)), '1M+1A'),
     P(2, 3, '求這時瓶內空氣的溫度，以 °C 表示。', 'Find the temperature of the air inside at that moment, in °C.',
       r'$T=300\times\dfrac{%s}{1.0}=%s$ K \quad 1M\\$=%s$ °C \quad 1A' % (sf(p2 / 1e5, 2), g(T2), g(T2 - 273)),
       r'$T=300\times\dfrac{%s}{1.0}=%s$ K \quad 1M\\$=%s$ °C \quad 1A' % (sf(p2 / 1e5, 2), g(T2), g(T2 - 273)), '1M+1A')]))

# SQ9 兩步：加重物（等溫）再加熱（定壓）
V1, p1, p2, T1, T3 = 400, 1.0e5, 1.25e5, 300, 360
V2 = V1 * p1 / p2
V3 = V2 * T3 / T1
Q.append(sq(2,
    r'一個直立氣缸以活塞封住 400 cm$^3$ 空氣，壓強為 $1.0\times10^{5}$ Pa，溫度為 300 K。第一步：把重物慢慢加在活塞上，溫度不變，空氣的壓強增至 $1.25\times10^{5}$ Pa。第二步：重物保持不變，把空氣慢慢加熱至 360 K。' + FRZ,
    r'A vertical cylinder contains 400 cm$^3$ of air at $1.0\times10^{5}$ Pa and 300 K, sealed by a piston. Step 1: loads are slowly added on the piston at constant temperature, and the pressure of the air increases to $1.25\times10^{5}$ Pa. Step 2: with the loads unchanged, the air is slowly heated to 360 K. ' + FRE,
    [P(2, 3, '求第一步完成後空氣的體積。', 'Find the volume of the air after step 1.',
       r'$p_1V_1=p_2V_2$：$V_2=\dfrac{1.0\times400}{1.25}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % g(V2), r'$p_1V_1=p_2V_2$: $V_2=\dfrac{1.0\times400}{1.25}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % g(V2), '1M+1A'),
     P(2, 3, '求第二步完成後空氣的體積。', 'Find the volume of the air after step 2.',
       r'壓強不變：$V_3=%s\times\dfrac{360}{300}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % (g(V2), g(V3)), r'Constant pressure: $V_3=%s\times\dfrac{360}{300}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % (g(V2), g(V3)), '1M+1A'),
     P(2, 4, '在 $p$–$V$ 圖上略畫兩步過程，以箭咀標示方向。', 'Sketch the two steps on a $p$–$V$ graph, with arrows showing the direction.',
       r'第一步：由 (400, 1.0) 沿向左上的曲線（$p\propto 1/V$）到 (%s, 1.25) \quad 1\\第二步：在 $1.25\times10^{5}$ Pa 向右的水平線到 %s cm$^3$ \quad 1' % (g(V2), g(V3)),
       r'Step 1: a curve ($p\propto 1/V$) up and to the left from (400, 1.0) to (%s, 1.25) \quad 1\\Step 2: a horizontal line to the right at $1.25\times10^{5}$ Pa to %s cm$^3$ \quad 1' % (g(V2), g(V3)), '1+1')],
    **figs(lambda L: wrap(cylv(L, load=W[L]['load'], dim='400 cm$^3$')))))

# SQ10 冷卻至擋塊（難）
h1, hs, T1, p1, p0, A_, T3 = 25, 20, 360, 1.2e5, 1.0e5, 20e-4, 240
T2 = T1 * hs / h1
p3 = p1 * T3 / T2
Wt = (p1 - p0) * A_
N_ = p0 * A_ + Wt - p3 * A_
Q.append(sq(3,
    r'圖中的直立氣缸以一個面積 20 cm$^2$ 的活塞封住氣體。最初活塞底面距離缸底 25 cm，氣體溫度為 360 K，壓強為 $1.2\times10^{5}$ Pa。缸壁上距離缸底 20 cm 處有擋塊。大氣壓強為 $1.0\times10^{5}$ Pa。氣體慢慢冷卻至 240 K。' + FRZ,
    r'In the figure, a vertical cylinder contains gas sealed by a piston of area 20 cm$^2$. Initially the bottom of the piston is 25 cm above the base, and the gas is at 360 K and $1.2\times10^{5}$ Pa. There are stops on the wall 20 cm above the base. The atmospheric pressure is $1.0\times10^{5}$ Pa. The gas cools slowly to 240 K. ' + FRE,
    [P(2, 3, '求活塞剛到達擋塊時氣體的溫度。', 'Find the temperature of the gas when the piston just reaches the stops.',
       r'定壓：$T=360\times\dfrac{20}{25}$ \quad 1M\\$=%s$ K \quad 1A' % g(T2), r'Constant pressure: $T=360\times\dfrac{20}{25}$ \quad 1M\\$=%s$ K \quad 1A' % g(T2), '1M+1A'),
     P(2, 3, '求氣體的最終壓強。', 'Find the final pressure of the gas.',
       r'定容：$p=1.2\times10^{5}\times\dfrac{240}{%s}$ \quad 1M\\$=%s$ Pa \quad 1A' % (g(T2), sc5(p3, 2)), r'Constant volume: $p=1.2\times10^{5}\times\dfrac{240}{%s}$ \quad 1M\\$=%s$ Pa \quad 1A' % (g(T2), sc5(p3, 2)), '1M+1A'),
     P(2, 4, '求最終擋塊對活塞的總作用力。', 'Find the final total force exerted by the stops on the piston.',
       r'活塞重量 $W=(1.2-1.0)\times10^{5}\times20\times10^{-4}=%s$ N \quad 1M\\擋塊的力 $=p_0A+W-pA=200+%s-%s=%s$ N（向上） \quad 1A' % (g(Wt), g(Wt), g(p3 * A_), g(N_)),
       r'Weight of piston $W=(1.2-1.0)\times10^{5}\times20\times10^{-4}=%s$ N \quad 1M\\Force by stops $=p_0A+W-pA=200+%s-%s=%s$ N (upward) \quad 1A' % (g(Wt), g(Wt), g(p3 * A_), g(N_)), '1M+1A')],
    **figs(lambda L: wrap(cylv(L, hp=2.0, H=3.4, stops=[(1.6, 'below')], dim='25 cm')))))

# SQ11 注射器推入需要的力
V1, V2, p1, A_ = 40, 25, 1.0e5, 4.0e-4
p2 = p1 * V1 / V2
F_ = (p2 - p1) * A_
Q.append(sq(1,
    r'圖中的注射器出口被封住，內有 40 cm$^3$ 空氣，壓強等於大氣壓強 $1.0\times10^{5}$ Pa。柱塞的面積為 4.0 cm$^2$。用力 $F$ 把柱塞慢慢推入，直至空氣的體積為 25 cm$^3$，溫度保持不變。摩擦可略去不計。',
    r'In the figure, a syringe with its outlet sealed contains 40 cm$^3$ of air at the atmospheric pressure of $1.0\times10^{5}$ Pa. The plunger has an area of 4.0 cm$^2$. A force $F$ pushes the plunger in slowly until the volume of air is 25 cm$^3$, at constant temperature. Friction is negligible.',
    [P(2, 3, '求這時空氣的壓強。', 'Find the pressure of the air at this moment.',
       r'$p_2=\dfrac{1.0\times10^{5}\times40}{25}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p2, 2), r'$p_2=\dfrac{1.0\times10^{5}\times40}{25}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p2, 2), '1M+1A'),
     P(2, 3, '求要使柱塞保持在這位置所需的力 $F$。', 'Find the force $F$ needed to hold the plunger in this position.',
       r'$F=(p_2-p_0)A=(1.6-1.0)\times10^{5}\times4.0\times10^{-4}$ \quad 1M\\$=%s$ N \quad 1A' % g(F_),
       r'$F=(p_2-p_0)A=(1.6-1.0)\times10^{5}\times4.0\times10^{-4}$ \quad 1M\\$=%s$ N \quad 1A' % g(F_), '1M+1A')],
    **figs(lambda L: syr_h(L, xp=3.0, F='$F$'))))

# SQ12 倒轉氣缸
p0, Wt, A_, L1 = 1.0e5, 25, 25e-4, 15.0
x = Wt / A_
pa, pb = p0 + x, p0 - x
L2 = L1 * pa / pb
Q.append(sq(2,
    r'圖 (a) 中的氣缸開口向上，一個重 25 N、面積 25 cm$^2$ 的活塞封住一段長 15.0 cm 的空氣柱。把氣缸慢慢倒轉成圖 (b) 的樣子，溫度保持不變，活塞沒有脫出。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ,
    r'In Figure (a), a cylinder opens upward and a piston of weight 25 N and area 25 cm$^2$ traps an air column 15.0 cm long. The cylinder is slowly turned upside down as in Figure (b), at constant temperature, and the piston does not come out. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE,
    [P(1, 2, '求圖 (a) 中空氣的壓強。', 'Find the pressure of the air in Figure (a).',
       r'$p_a=1.0\times10^{5}+\dfrac{25}{25\times10^{-4}}=%s$ Pa \quad 1A' % sc5(pa, 2), r'$p_a=1.0\times10^{5}+\dfrac{25}{25\times10^{-4}}=%s$ Pa \quad 1A' % sc5(pa, 2), '1A'),
     P(1, 2, '求圖 (b) 中空氣的壓強。', 'Find the pressure of the air in Figure (b).',
       r'$p_b=1.0\times10^{5}-\dfrac{25}{25\times10^{-4}}=%s$ Pa \quad 1A' % sc5(pb, 2), r'$p_b=1.0\times10^{5}-\dfrac{25}{25\times10^{-4}}=%s$ Pa \quad 1A' % sc5(pb, 2), '1A'),
     P(2, 3, '求圖 (b) 中空氣柱的長度 $L$。', 'Find the length $L$ of the air column in Figure (b).',
       r'$p_aL_1=p_bL$ \quad 1M\\$L=15.0\times\dfrac{1.1}{0.9}=%s$ cm \quad 1A' % sf(L2), r'$p_aL_1=p_bL$ \quad 1M\\$L=15.0\times\dfrac{1.1}{0.9}=%s$ cm \quad 1A' % sf(L2), '1M+1A'),
     P(1, 2, '為何氣缸要慢慢倒轉？', 'Why must the cylinder be turned slowly?',
       r'讓空氣有時間與周圍交換熱，使溫度保持不變 \quad 1', r'To allow time for heat exchange with the surroundings so that the temperature stays constant \quad 1', '1')],
    **figs(lambda L: wrap(cylv(L, hp=1.3, H=2.9, dim='15.0 cm', p0=False, title='(a)', piston_text='25 N'),
                          cylinv(L, hp=0.5, H=2.9, dim='$L$', p0=False, ox=4.2, title='(b)', piston_text='25 N')))))

# SQ13 迅速壓縮後冷卻（難）
V1, V2, p1, T1, Th = 90, 30, 1.0e5, 300, 420
p2 = p1 * V1 / V2 * Th / T1
p3 = p1 * V1 / V2
Q.append(sq(3,
    r'一支出口封住的注射器內有 90 cm$^3$ 空氣，壓強為 $1.0\times10^{5}$ Pa，溫度為 300 K。柱塞被迅速推入，空氣的體積變為 30 cm$^3$，溫度升至 420 K。然後柱塞被固定，空氣慢慢冷卻回 300 K。',
    r'A syringe with its outlet sealed contains 90 cm$^3$ of air at $1.0\times10^{5}$ Pa and 300 K. The plunger is pushed in quickly so that the volume becomes 30 cm$^3$ and the temperature rises to 420 K. The plunger is then fixed and the air cools slowly back to 300 K.',
    [P(2, 3, '求柱塞剛被推入後空氣的壓強。', 'Find the pressure of the air just after the plunger is pushed in.',
       r'$\dfrac{p_1V_1}{T_1}=\dfrac{p_2V_2}{T_2}$：$p_2=1.0\times10^{5}\times\dfrac{90}{30}\times\dfrac{420}{300}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p2, 2),
       r'$\dfrac{p_1V_1}{T_1}=\dfrac{p_2V_2}{T_2}$: $p_2=1.0\times10^{5}\times\dfrac{90}{30}\times\dfrac{420}{300}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p2, 2), '1M+1A'),
     P(2, 3, '求空氣冷卻後的最終壓強。', 'Find the final pressure after the air cools.',
       r'定容：$p_3=%s\times\dfrac{300}{420}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sc5(p2, 2), sc5(p3, 2)),
       r'Constant volume: $p_3=%s\times\dfrac{300}{420}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sc5(p2, 2), sc5(p3, 2)), '1M+1A'),
     P(2, 3, '解釋為何最終壓強與把柱塞慢慢推入（恆溫）得到的壓強相同。', 'Explain why the final pressure is the same as that obtained if the plunger had been pushed in slowly (at constant temperature).',
       r'最終狀態的 $V$ 和 $T$ 與恆溫壓縮的最終狀態相同 \quad 1\\對同一質量的氣體，$\dfrac{pV}{T}$ 恆定，所以 $p$ 也相同（與過程無關） \quad 1',
       r'The final $V$ and $T$ are the same as those after a slow isothermal compression \quad 1\\For a fixed mass of gas $\dfrac{pV}{T}$ is constant, so $p$ is also the same (independent of the process) \quad 1', '1+1')]))

# SQ14 氣墊升降台
p0, A_, M0, Ml, h1 = 1.0e5, 0.020, 40, 60, 50
p1 = p0 + M0 * G / A_
p2 = p0 + (M0 + Ml) * G / A_
h2 = h1 * p1 / p2
Q.append(sq(2,
    r'一個升降台由一個直立氣缸支撐。活塞（連台面）的質量為 40 kg，活塞面積為 0.020 m$^2$。活塞底面距離缸底 50 cm。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + GZ,
    r'A platform is supported by a vertical cylinder. The piston (with the platform) has a mass of 40 kg and the area of the piston is 0.020 m$^2$. The bottom of the piston is 50 cm above the base of the cylinder. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' ' + GE,
    [P(2, 3, '求氣缸內空氣的壓強。', 'Find the pressure of the air in the cylinder.',
       r'$p_1=1.0\times10^{5}+\dfrac{40\times9.81}{0.020}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p1), r'$p_1=1.0\times10^{5}+\dfrac{40\times9.81}{0.020}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p1), '1M+1A'),
     P(3, 4, '一個 60 kg 的箱子被慢慢放在台面上，溫度保持不變。求台面下降的距離。', 'A 60 kg box is slowly placed on the platform and the temperature stays constant. Find the distance moved down by the platform.',
       r'$p_2=1.0\times10^{5}+\dfrac{100\times9.81}{0.020}=%s$ Pa \quad 1M\\$h_2=50\times\dfrac{%s}{%s}=%s$ cm \quad 1M\\下降 $%s$ cm \quad 1A' % (sc5(p2), sf(p1 / 1e5), sf(p2 / 1e5), sf(h2), sf(h1 - h2, 2)),
       r'$p_2=1.0\times10^{5}+\dfrac{100\times9.81}{0.020}=%s$ Pa \quad 1M\\$h_2=50\times\dfrac{%s}{%s}=%s$ cm \quad 1M\\Distance moved down $=%s$ cm \quad 1A' % (sc5(p2), sf(p1 / 1e5), sf(p2 / 1e5), sf(h2), sf(h1 - h2, 2)), '2M+1A')]))

# SQ15 由兩個方向的長度求活塞質量（難）
p0, A_, La, Lb = 1.0e5, 10e-4, 20.0, 30.0
x = p0 * (Lb - La) / (Lb + La)
Wt = x * A_
Q.append(sq(3,
    r'一個氣缸以一個面積 10 cm$^2$ 的活塞封住一段空氣。氣缸開口向上時，空氣柱長 20.0 cm；把氣缸慢慢倒轉使開口向下，空氣柱長 30.0 cm。溫度保持不變，大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + GZ,
    r'A cylinder traps some air with a piston of area 10 cm$^2$. When the cylinder opens upward, the air column is 20.0 cm long. When the cylinder is slowly turned so that it opens downward, the air column is 30.0 cm long. The temperature stays constant and the atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' ' + GE,
    [P(2, 3, r'以 $p_0$、活塞重量 $W$ 和面積 $A$ 寫出兩種情況下空氣壓強的表達式。', r'Write expressions for the air pressure in the two cases in terms of $p_0$, the weight $W$ of the piston and the area $A$.',
       r'開口向上：$p_0+\dfrac{W}{A}$ \quad 1\\開口向下：$p_0-\dfrac{W}{A}$ \quad 1', r'Open end up: $p_0+\dfrac{W}{A}$ \quad 1\\Open end down: $p_0-\dfrac{W}{A}$ \quad 1', '1+1'),
     P(3, 4, '求活塞的質量。', 'Find the mass of the piston.',
       r'$\left(p_0+\dfrac{W}{A}\right)(20.0)=\left(p_0-\dfrac{W}{A}\right)(30.0)$ \quad 1M\\$\dfrac{W}{A}=\dfrac{10}{50}p_0=%s$ Pa，$W=%s$ N \quad 1A\\$m=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (sci(x, 2), g(Wt), g(Wt), sf(Wt / G)),
       r'$\left(p_0+\dfrac{W}{A}\right)(20.0)=\left(p_0-\dfrac{W}{A}\right)(30.0)$ \quad 1M\\$\dfrac{W}{A}=\dfrac{10}{50}p_0=%s$ Pa, $W=%s$ N \quad 1A\\$m=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (sci(x, 2), g(Wt), g(Wt), sf(Wt / G)), '1M+2A')]))

# SQ16 循環 p–V 圖
Q.append(sq(2,
    r'圖中顯示一定質量的理想氣體經 A→B→C→A 的循環，其中 AB 是一條曲線，$pV$ 沿線不變。氣體在 A 的溫度為 450 K。',
    r'The figure shows a fixed mass of ideal gas going through the cycle A→B→C→A. AB is a curve along which $pV$ is constant. The temperature of the gas at A is 450 K.',
    [P(2, 3, '說出 BC 和 CA 兩個過程中，氣體各有哪一個量保持不變。', 'For processes BC and CA, state which quantity of the gas stays constant in each.',
       r'BC：壓強 \quad 1\\CA：體積 \quad 1', r'BC: pressure \quad 1\\CA: volume \quad 1', '1+1'),
     P(2, 3, '求氣體在 C 的溫度。', 'Find the temperature of the gas at C.',
       r'$\dfrac{p_AV_A}{T_A}=\dfrac{p_CV_C}{T_C}$：$T_C=450\times\dfrac{1.0\times1.0}{3.0\times1.0}$ \quad 1M\\$=150$ K \quad 1A',
       r'$\dfrac{p_AV_A}{T_A}=\dfrac{p_CV_C}{T_C}$: $T_C=450\times\dfrac{1.0\times1.0}{3.0\times1.0}$ \quad 1M\\$=150$ K \quad 1A', '1M+1A'),
     P(1, 2, '氣體在 B 的溫度是多少？', 'What is the temperature of the gas at B?',
       r'450 K（AB 上 $pV$ 不變） \quad 1', r'450 K ($pV$ is constant along AB) \quad 1', '1')],
    **figs(lambda L: pvgrid(L, 4, 1, 4, 1, [('I', 1, 3, 3), ('L', (3, 1), (1, 1)), ('L', (1, 1), (1, 3))],
                             [(1, 3, 'A', 'above right'), (3, 1, 'B', 'above right'), (1, 1, 'C', 'below left')]))))

# SQ17 定壓加熱：解釋及計算
V1, T1, T2 = 250, 290, 377
V2 = V1 * T2 / T1
Q.append(sq(1,
    r'圖中的直立氣缸放在水中，以一個可自由移動的活塞封住 250 cm$^3$ 空氣，溫度為 290 K。水被慢慢加熱，空氣的溫度升至 377 K。' + FRZ,
    r'In the figure, a vertical cylinder in water contains 250 cm$^3$ of air at 290 K, sealed by a piston that is free to move. The water is heated slowly and the temperature of the air rises to 377 K. ' + FRE,
    [P(2, 3, '解釋為何空氣的壓強在加熱期間保持不變。', 'Explain why the pressure of the air stays constant during heating.',
       r'活塞慢慢上升，合力為零，$pA=p_0A+W$ \quad 1\\$p_0$、$A$、$W$ 都不變，所以 $p$ 不變 \quad 1',
       r'The piston rises slowly with zero net force, $pA=p_0A+W$ \quad 1\\$p_0$, $A$ and $W$ are unchanged, so $p$ is unchanged \quad 1', '1+1'),
     P(2, 3, '求空氣的最終體積。', 'Find the final volume of the air.',
       r'$V_2=250\times\dfrac{377}{290}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V2), r'$V_2=250\times\dfrac{377}{290}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V2), '1M+1A')],
    **figs(lambda L: wrap(cylv(L, bath=True, dim='250 cm$^3$')))))

# SQ18 拔銷子後膨脹再冷卻
V1, p1, pr, T1, T3 = 200, 1.6e5, 1.2e5, 300, 270
V2 = V1 * p1 / pr
V3 = V2 * T3 / T1
Q.append(sq(2,
    r'圖中直立氣缸的活塞最初被銷子固定。氣體的體積為 200 cm$^3$，壓強為 $1.6\times10^{5}$ Pa，溫度為 300 K。活塞自由時，要令它平衡的氣體壓強為 $1.2\times10^{5}$ Pa。把銷子拔走，活塞慢慢上升至平衡，溫度不變。然後氣體慢慢冷卻至 270 K。' + FRZ,
    r'In the figure, the piston of a vertical cylinder is initially held by a pin. The gas has a volume of 200 cm$^3$ at $1.6\times10^{5}$ Pa and 300 K. When the piston is free, the gas pressure needed for equilibrium is $1.2\times10^{5}$ Pa. The pin is removed and the piston rises slowly to equilibrium at constant temperature. The gas then cools slowly to 270 K. ' + FRE,
    [P(2, 3, '求活塞到達平衡時氣體的體積。', 'Find the volume of the gas when the piston reaches equilibrium.',
       r'$V_2=\dfrac{1.6\times200}{1.2}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V2), r'$V_2=\dfrac{1.6\times200}{1.2}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V2), '1M+1A'),
     P(2, 3, '求氣體的最終體積。', 'Find the final volume of the gas.',
       r'定壓：$V_3=%s\times\dfrac{270}{300}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % (sf(V2, 4), sf(V3)), r'Constant pressure: $V_3=%s\times\dfrac{270}{300}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % (sf(V2, 4), sf(V3)), '1M+1A')],
    **figs(lambda L: wrap(cylv(L, pin=True, dim='200 cm$^3$')))))

# SQ19 加砝碼令體積不變（難）
p0, A_, mp, T1, T2 = 1.0e5, 25e-4, 5.0, 300, 360
p1 = p0 + mp * G / A_
p2 = p1 * T2 / T1
dm = (p2 - p1) * A_ / G
Q.append(sq(3,
    r'圖中的直立氣缸以一個質量 5.0 kg、面積 25 cm$^2$ 的活塞封住氣體，氣體溫度為 300 K。大氣壓強為 $1.0\times10^{5}$ Pa。一名學生把氣體慢慢加熱至 360 K，同時在活塞上逐少加上沙，使活塞的位置保持不變。' + FRZ + GZ,
    r'In the figure, a vertical cylinder contains gas at 300 K sealed by a piston of mass 5.0 kg and area 25 cm$^2$. The atmospheric pressure is $1.0\times10^{5}$ Pa. A student heats the gas slowly to 360 K while adding sand bit by bit onto the piston so that the piston stays in the same position. ' + FRE + ' ' + GE,
    [P(2, 3, '求氣體最初的壓強。', 'Find the initial pressure of the gas.',
       r'$p_1=1.0\times10^{5}+\dfrac{5.0\times9.81}{25\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p1), r'$p_1=1.0\times10^{5}+\dfrac{5.0\times9.81}{25\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p1), '1M+1A'),
     P(2, 3, '求氣體在 360 K 時的壓強。', 'Find the pressure of the gas at 360 K.',
       r'定容：$p_2=%s\times\dfrac{360}{300}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sc5(p1), sc5(p2)), r'Constant volume: $p_2=%s\times\dfrac{360}{300}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sc5(p1), sc5(p2)), '1M+1A'),
     P(2, 3, '求加上的沙的質量。', 'Find the mass of sand added.',
       r'$\Delta m\,g=(p_2-p_1)A=(%s)\times25\times10^{-4}$ \quad 1M\\$\Delta m=%s$ kg \quad 1A' % (sci(p2 - p1, 3), sf(dm)),
       r'$\Delta m\,g=(p_2-p_1)A=(%s)\times25\times10^{-4}$ \quad 1M\\$\Delta m=%s$ kg \quad 1A' % (sci(p2 - p1, 3), sf(dm)), '1M+1A')],
    **figs(lambda L: wrap(cylv(L, piston_text='5.0 kg')))))

# SQ20 用注射器量度大氣壓強
F_, A_ = 45, 4.5e-4
Q.append(sq(2,
    r'一名學生把注射器的柱塞推到底，把出口封住，使注射器內沒有空氣。然後用測力計把柱塞慢慢向外拉，柱塞剛開始移動時測力計的讀數為 45 N。柱塞的面積為 4.5 cm$^2$。摩擦可略去不計。',
    r'A student pushes the plunger of a syringe fully in and seals the outlet so that there is no air inside. Then the plunger is pulled out slowly with a force meter. The reading is 45 N when the plunger just starts to move. The area of the plunger is 4.5 cm$^2$. Friction is negligible.',
    [P(2, 3, '解釋為何要用力才可以把柱塞拉出。', 'Explain why a force is needed to pull the plunger out.',
       r'注射器內是真空，沒有空氣向外推柱塞 \quad 1\\外面的大氣把柱塞向內推，拉力要抵消大氣的力 $p_0A$ \quad 1',
       r'The inside is a vacuum, so no air pushes the plunger outward \quad 1\\The atmosphere pushes the plunger inward, and the pull must balance this force $p_0A$ \quad 1', '1+1'),
     P(2, 3, '由數據求大氣壓強。', 'Find the atmospheric pressure from the data.',
       r'$p_0=\dfrac{F}{A}=\dfrac{45}{4.5\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(F_ / A_, 2), r'$p_0=\dfrac{F}{A}=\dfrac{45}{4.5\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(F_ / A_, 2), '1M+1A'),
     P(1, 2, '若注射器內留有少量空氣，所求的大氣壓強會偏大還是偏小？', 'If a little air is left in the syringe, would the value found be too large or too small?',
       r'偏小（內部空氣向外推，拉力較小） \quad 1', r'Too small (the air inside pushes outward, so a smaller pull is needed) \quad 1', '1')],
    **figs(lambda L: wrap(cylh(L, xp=0.25, Lc=3.6, Hh=1.0, gaslab=' ', F=None, p0=False).replace(r'\node at (0.125,0.500) { };', '') +
                          r'\node[above,inner sep=3pt] at (0.6,1.0) {%s};' % W[L]['vac'] +
                          arr(4.25, 0.5, 5.6, 0.5) + r'\node[above,inner sep=2pt] at (4.95,0.5) {45 N};'))))

# ---- piston S ----
mp, A_, p0 = 1.2, 6.0e-4, 1.0e5
p = p0 + mp * G / A_
Q.append(s(1, 2, 2,
    r'一個直立氣缸以一個質量 1.2 kg、面積 6.0 cm$^2$ 的活塞封住一些氣體，活塞靜止。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + GZ + '求氣體的壓強。',
    r'A vertical cylinder contains some gas sealed by a piston of mass 1.2 kg and area 6.0 cm$^2$. The piston is at rest. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' ' + GE + ' Find the pressure of the gas.',
    r'$p=1.0\times10^{5}+\dfrac{1.2\times9.81}{6.0\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p),
    r'$p=1.0\times10^{5}+\dfrac{1.2\times9.81}{6.0\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p)))

p, p0, A_ = 0.82e5, 1.01e5, 15e-4
Wt = (p0 - p) * A_
Q.append(s(1, 2, 2,
    r'一個頂部封閉、底部開口的氣缸內，一個面積 15 cm$^2$ 的活塞在氣體下方靜止。氣體的壓強為 $0.82\times10^{5}$ Pa，大氣壓強為 $1.01\times10^{5}$ Pa。' + FRZ + '求活塞的重量。',
    r'In a cylinder closed at the top and open at the bottom, a piston of area 15 cm$^2$ is at rest below the gas. The gas pressure is $0.82\times10^{5}$ Pa and the atmospheric pressure is $1.01\times10^{5}$ Pa. ' + FRE + ' Find the weight of the piston.',
    r'$p_0A=pA+W$ \quad 1M\\$W=(1.01-0.82)\times10^{5}\times15\times10^{-4}=%s$ N \quad 1A' % sf(Wt),
    r'$p_0A=pA+W$ \quad 1M\\$W=(1.01-0.82)\times10^{5}\times15\times10^{-4}=%s$ N \quad 1A' % sf(Wt)))

p, p0, A_ = 0.70e5, 1.0e5, 50e-4
F_ = (p0 - p) * A_
Q.append(s(1, 3, 3,
    r'一個水平氣缸內空氣的壓強為 $0.70\times10^{5}$ Pa，以一個面積 50 cm$^2$ 的活塞封住，大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + '要使活塞保持靜止，須對活塞施加多大的力？方向如何？',
    r'A horizontal cylinder contains air at $0.70\times10^{5}$ Pa sealed by a piston of area 50 cm$^2$. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' What force must be applied to the piston to keep it at rest? In which direction?',
    r'$F=(p_0-p)A=(1.0-0.70)\times10^{5}\times50\times10^{-4}=%s$ N \quad 1M+1A\\方向向外（離開氣體） \quad 1' % g(F_),
    r'$F=(p_0-p)A=(1.0-0.70)\times10^{5}\times50\times10^{-4}=%s$ N \quad 1M+1A\\directed outward (away from the gas) \quad 1' % g(F_)))

h1, c1, c2 = 19.0, 12, 69
h2 = h1 * (c2 + 273) / (c1 + 273)
Q.append(s(2, 2, 2,
    r'一個直立氣缸以一個可自由移動的活塞封住一段長 19.0 cm 的空氣柱，溫度為 12 °C。空氣被慢慢加熱至 69 °C。' + FRZ + '求空氣柱的新長度。',
    r'A vertical cylinder contains an air column 19.0 cm long at 12 °C, sealed by a piston that is free to move. The air is heated slowly to 69 °C. ' + FRE + ' Find the new length of the air column.',
    r'$h_2=19.0\times\dfrac{342}{285}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(h2),
    r'$h_2=19.0\times\dfrac{342}{285}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(h2)))

V1, p1, p2, T1, T3 = 2.4, 1.0e5, 3.0e5, 300, 375
V2 = V1 * p1 / p2
V3 = V2 * T3 / T1
Q.append(s(2, 3, 3,
    r'2.4 L 空氣的壓強為 $1.0\times10^{5}$ Pa，溫度為 300 K。空氣先在恆溫下被壓縮至 $3.0\times10^{5}$ Pa，然後在恆定壓強下被加熱至 375 K。求空氣的最終體積。',
    r'2.4 L of air is at $1.0\times10^{5}$ Pa and 300 K. It is first compressed at constant temperature to $3.0\times10^{5}$ Pa, then heated at constant pressure to 375 K. Find the final volume of the air.',
    r'$V_2=2.4\times\dfrac{1.0}{3.0}=%s$ L \quad 1M\\$V_3=%s\times\dfrac{375}{300}$ \quad 1M\\$=%s$ L \quad 1A' % (sf(V2, 2), sf(V2, 2), sf(V3, 2)),
    r'$V_2=2.4\times\dfrac{1.0}{3.0}=%s$ L \quad 1M\\$V_3=%s\times\dfrac{375}{300}$ \quad 1M\\$=%s$ L \quad 1A' % (sf(V2, 2), sf(V2, 2), sf(V3, 2))))

p1, T1, pr = 1.0e5, 288, 1.15e5
T2 = T1 * pr / p1
Q.append(s(2, 2, 2,
    r'一個直立氣缸內的活塞擱在擋塊上，氣體的壓強為 $1.0\times10^{5}$ Pa，溫度為 288 K。活塞要離開擋塊，氣體的壓強須達 $1.15\times10^{5}$ Pa。氣體被慢慢加熱。求活塞剛開始上升時氣體的溫度。',
    r'In a vertical cylinder, the piston rests on stops. The gas is at $1.0\times10^{5}$ Pa and 288 K. For the piston to leave the stops, the gas pressure must reach $1.15\times10^{5}$ Pa. The gas is heated slowly. Find the temperature of the gas when the piston just starts to rise.',
    r'定容：$T=288\times\dfrac{1.15}{1.0}$ \quad 1M\\$=%s$ K \quad 1A' % sf(T2),
    r'Constant volume: $T=288\times\dfrac{1.15}{1.0}$ \quad 1M\\$=%s$ K \quad 1A' % sf(T2)))

p0, A_, m_, L1 = 1.0e5, 8.0e-4, 2.0, 30
p2 = p0 + m_ * G / A_
L2 = L1 * p0 / p2
Q.append(s(2, 3, 3,
    r'一支出口封住的直立注射器內有一段長 30 cm 的空氣柱，壓強等於大氣壓強 $1.0\times10^{5}$ Pa。柱塞的重量可略去不計，面積為 8.0 cm$^2$。在柱塞上放一個 2.0 kg 的砝碼，溫度保持不變。摩擦可略去不計。' + GZ + '求空氣柱的新長度。',
    r'A vertical syringe with its outlet sealed contains an air column 30 cm long at the atmospheric pressure of $1.0\times10^{5}$ Pa. The weight of the plunger is negligible and its area is 8.0 cm$^2$. A 2.0 kg mass is placed on the plunger and the temperature stays constant. Friction is negligible. ' + GE + ' Find the new length of the air column.',
    r'$p_2=1.0\times10^{5}+\dfrac{2.0\times9.81}{8.0\times10^{-4}}=%s$ Pa \quad 1M\\$L_2=\dfrac{1.0\times30}{%s}$ \quad 1M\\$=%s$ cm \quad 1A' % (sc5(p2), sf(p2 / 1e5), sf(L2)),
    r'$p_2=1.0\times10^{5}+\dfrac{2.0\times9.81}{8.0\times10^{-4}}=%s$ Pa \quad 1M\\$L_2=\dfrac{1.0\times30}{%s}$ \quad 1M\\$=%s$ cm \quad 1A' % (sc5(p2), sf(p2 / 1e5), sf(L2))))

p0, Wt, A_, L1 = 1.0e5, 15, 10e-4, 16
p2 = p0 - Wt / A_
L2 = L1 * p0 / p2
Q.append(s(2, 3, 3,
    r'一個水平氣缸以一個重 15 N、面積 10 cm$^2$ 的活塞封住一段長 16 cm 的空氣柱。把氣缸慢慢轉成直立，開口向下，溫度不變，活塞沒有脫出。大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + '求空氣柱的新長度。',
    r'A horizontal cylinder contains an air column 16 cm long sealed by a piston of weight 15 N and area 10 cm$^2$. The cylinder is slowly turned upright with its open end facing down, at constant temperature; the piston does not come out. The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' Find the new length of the air column.',
    r'$p_2=1.0\times10^{5}-\dfrac{15}{10\times10^{-4}}=%s$ Pa \quad 1M\\$L_2=\dfrac{1.0\times16}{%s}$ \quad 1M\\$=%s$ cm \quad 1A' % (sc5(p2, 2), sf(p2 / 1e5, 2), sf(L2)),
    r'$p_2=1.0\times10^{5}-\dfrac{15}{10\times10^{-4}}=%s$ Pa \quad 1M\\$L_2=\dfrac{1.0\times16}{%s}$ \quad 1M\\$=%s$ cm \quad 1A' % (sc5(p2, 2), sf(p2 / 1e5, 2), sf(L2))))

V1, p1, T1, T2, V3 = 600, 1.5e5, 360, 300, 400
V2 = V1 * T2 / T1
p3 = p1 * V2 / V3
Q.append(s(2, 3, 3,
    r'600 cm$^3$ 氣體的壓強為 $1.5\times10^{5}$ Pa，溫度為 360 K。氣體先在恆定壓強下冷卻至 300 K，然後在恆溫下被壓縮至 400 cm$^3$。求氣體的最終壓強。',
    r'600 cm$^3$ of gas is at $1.5\times10^{5}$ Pa and 360 K. It is first cooled at constant pressure to 300 K, then compressed at constant temperature to 400 cm$^3$. Find the final pressure of the gas.',
    r'$V_2=600\times\dfrac{300}{360}=%s$ cm$^3$ \quad 1M\\$p_3=1.5\times10^{5}\times\dfrac{%s}{400}$ \quad 1M\\$=%s$ Pa \quad 1A' % (g(V2), g(V2), sc5(p3)),
    r'$V_2=600\times\dfrac{300}{360}=%s$ cm$^3$ \quad 1M\\$p_3=1.5\times10^{5}\times\dfrac{%s}{400}$ \quad 1M\\$=%s$ Pa \quad 1A' % (g(V2), g(V2), sc5(p3))))

h1, hs, T1, T3, p1 = 20, 24, 300, 420, 1.10e5
T2 = T1 * hs / h1
p3 = p1 * T3 / T2
Q.append(s(3, 3, 3,
    r'一個直立氣缸以一個可自由移動的活塞封住氣體，活塞底面距離缸底 20 cm，氣體溫度為 300 K，壓強為 $1.10\times10^{5}$ Pa。缸壁上的擋塊使活塞最多只可升至距離缸底 24 cm。氣體被慢慢加熱至 420 K。' + FRZ + '求氣體的最終壓強。',
    r'A vertical cylinder contains gas sealed by a piston that is free to move. The bottom of the piston is 20 cm above the base; the gas is at 300 K and $1.10\times10^{5}$ Pa. Stops on the wall allow the piston to rise to at most 24 cm above the base. The gas is heated slowly to 420 K. ' + FRE + ' Find the final pressure of the gas.',
    r'碰到擋塊時 $T=300\times\dfrac{24}{20}=%s$ K \quad 1M\\其後定容：$p=1.10\times10^{5}\times\dfrac{420}{%s}$ \quad 1M\\$=%s$ Pa \quad 1A' % (g(T2), g(T2), sc5(p3)),
    r'At the stops, $T=300\times\dfrac{24}{20}=%s$ K \quad 1M\\Then at constant volume: $p=1.10\times10^{5}\times\dfrac{420}{%s}$ \quad 1M\\$=%s$ Pa \quad 1A' % (g(T2), g(T2), sc5(p3))))

M_, A_, p0 = 50, 0.010, 1.0e5
p = p0 + M_ * G / A_
Q.append(s(2, 2, 2,
    r'一個氣壓千斤頂的活塞面積為 0.010 m$^2$，活塞的質量可略去不計。要以活塞慢慢頂起一個 50 kg 的物件，缸內空氣的壓強至少要多大？大氣壓強為 $1.0\times10^{5}$ Pa。' + FRZ + GZ,
    r'The piston of a pneumatic jack has an area of 0.010 m$^2$ and negligible mass. What is the minimum pressure of the air in the cylinder needed to raise a 50 kg object slowly with the piston? The atmospheric pressure is $1.0\times10^{5}$ Pa. ' + FRE + ' ' + GE,
    r'$p=p_0+\dfrac{mg}{A}=1.0\times10^{5}+\dfrac{50\times9.81}{0.010}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p),
    r'$p=p_0+\dfrac{mg}{A}=1.0\times10^{5}+\dfrac{50\times9.81}{0.010}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p)))

V0, p1, T1, TY = 300, 1.6e5, 300, 210
pf = (p1 * V0 + p1 * V0 * TY / T1) / (2 * V0)
Q.append(s(3, 3, 4,
    r'一個兩端封閉的水平氣缸由一個可自由移動的活塞分成 X、Y 兩部分，最初兩部分的體積都是 300 cm$^3$，空氣的壓強都是 $1.6\times10^{5}$ Pa，溫度都是 300 K。Y 內的空氣被冷卻至 210 K，X 內的空氣保持 300 K。' + FRZ + '求活塞再次靜止時空氣的壓強。',
    r'A horizontal cylinder closed at both ends is divided into parts X and Y by a piston that is free to move. Initially each part has a volume of 300 cm$^3$ with air at $1.6\times10^{5}$ Pa and 300 K. The air in Y is cooled to 210 K while the air in X stays at 300 K. ' + FRE + ' Find the pressure of the air when the piston is at rest again.',
    r'兩邊壓強相等，設為 $p$。X：$pV_X=1.6\times10^{5}\times300$；Y：$pV_Y=1.6\times10^{5}\times300\times\dfrac{210}{300}$ \quad 1M\\$p(V_X+V_Y)=p(600)=%s$ \quad 1M\\$p=%s$ Pa \quad 1A' % (sci(p1 * V0 * (1 + TY / T1), 3), sc5(pf)),
    r'The pressures on both sides are equal, $p$. X: $pV_X=1.6\times10^{5}\times300$; Y: $pV_Y=1.6\times10^{5}\times300\times\dfrac{210}{300}$ \quad 1M\\$p(V_X+V_Y)=p(600)=%s$ \quad 1M\\$p=%s$ Pa \quad 1A' % (sci(p1 * V0 * (1 + TY / T1), 3), sc5(pf))))
assert abs(pf - 1.36e5) < 1

p, A_ = 3.5e5, 0.050
Q.append(s(1, 2, 2,
    r'一部引擎的氣缸內，燃氣的壓強為 $3.5\times10^{5}$ Pa，活塞的面積為 0.050 m$^2$。大氣壓強為 $1.0\times10^{5}$ Pa，活塞外面是大氣。求兩邊氣體對活塞的合力。',
    r'In the cylinder of an engine, the gas pressure is $3.5\times10^{5}$ Pa and the piston area is 0.050 m$^2$. The outside of the piston is open to the atmosphere at $1.0\times10^{5}$ Pa. Find the net force exerted on the piston by the gases on both sides.',
    r'$F=(p-p_0)A=(3.5-1.0)\times10^{5}\times0.050$ \quad 1M\\$=%s$ N \quad 1A' % sci((p - 1.0e5) * A_, 2),
    r'$F=(p-p_0)A=(3.5-1.0)\times10^{5}\times0.050$ \quad 1M\\$=%s$ N \quad 1A' % sci((p - 1.0e5) * A_, 2)))

# #####################################################################
# 課題 boyle：波義耳定律（MC 17、SQ 10、S 7）
# #####################################################################
T = 'boyle'
IV = r'$1/V$'

# ---- B MC1 p–1/V 圖 ----
Q.append(mcpan(1,
    r'在恆溫下改變一定質量氣體的體積 $V$，並量度其壓強 $p$。下列哪一幅 $p$ 對 $\dfrac{1}{V}$ 的線圖最能表示結果？',
    r'The volume $V$ of a fixed mass of gas is changed at constant temperature and its pressure $p$ is measured. Which graph of $p$ against $\dfrac{1}{V}$ best represents the results?',
    ([('L', (0, 0), (3.8, 3.6), 'thick')], []),
    [([iso(0.9, 4.0, 2.7, 'thick')], []), ([('L', (0, 1.2), (3.8, 3.8), 'thick')], []), ([('L', (0, 2.5), (3.8, 2.5), 'thick')], [])],
    r'$pV=$ 常數，即 $p\propto\dfrac{1}{V}$，所以 $p$ 對 $\dfrac{1}{V}$ 是一條穿過原點的直線。@1 是 $p$ 對 $V$ 的形狀；@2 不穿過原點；@3 表示壓強不變。',
    r'$pV=$ constant, i.e. $p\propto\dfrac{1}{V}$, so $p$ against $\dfrac{1}{V}$ is a straight line through the origin. @1 is the shape of $p$ against $V$; @2 does not pass through the origin; @3 shows constant pressure.',
    xlab=IV))

# ---- B MC2 為何要等 ----
Q.append(mc(1,
    r'在用空氣柱驗證波義耳定律的實驗中，每次用氣泵增加壓強後，學生都要等一會才讀取壓強計及空氣柱長度的讀數。這是為了',
    r"In an experiment to verify Boyle's law using an air column, after each increase of pressure with the pump, the student waits for a while before reading the pressure gauge and the length of the air column. This is to",
    ('讓空氣的溫度回復至室溫。', 'allow the temperature of the air to return to room temperature.'),
    [('讓油的質量保持不變。', 'keep the mass of the oil constant.'), ('讓大氣壓強回復正常。', 'let the atmospheric pressure return to normal.'), ('讓空氣柱的截面積增大。', 'let the cross-sectional area of the air column increase.')],
    r'壓縮空氣時空氣溫度會稍為上升；波義耳定律要求溫度不變，所以要等空氣與周圍達到相同溫度才讀數。其他選項與實驗無關。',
    r"Compressing the air raises its temperature slightly. Boyle's law requires constant temperature, so the student waits until the air reaches the temperature of the surroundings. The other options are irrelevant."))

# ---- B MC3 空氣柱讀數 ----
Q.append(mc(1,
    r'在圖中的實驗裝置中，壓強計讀數為 $1.5\times10^{5}$ Pa 時，空氣柱長 16 cm。用氣泵慢慢增加壓強，溫度不變，直至壓強計讀數為 $2.0\times10^{5}$ Pa。空氣柱的長度變為多少？',
    r'In the set-up shown, the air column is 16 cm long when the pressure gauge reads $1.5\times10^{5}$ Pa. The pressure is increased slowly with the pump at constant temperature until the gauge reads $2.0\times10^{5}$ Pa. What is the new length of the air column?',
    '12 cm', ['21 cm', '11 cm', '4.0 cm'],
    r'管的截面積均勻，長度代表體積：$1.5\times16=2.0\times L$，$L=12$ cm。@1 把比例倒轉（$16\times2.0/1.5$）；@2 誤把 16 減去 5 cm；@3 是長度的改變。',
    r'The tube has uniform cross-section, so length represents volume: $1.5\times16=2.0\times L$, $L=12$ cm. @1 inverts the ratio ($16\times2.0/1.5$); @2 wrongly subtracts 5 cm; @3 is the change in length.',
    **figs(aircol)))

# ---- B MC4 由等溫曲線外推 ----
Q.append(mc(1,
    r'圖中顯示一定質量的氣體在恆溫下的 $p$–$V$ 曲線。若溫度保持不變，當氣體的壓強為 $0.60\times10^{5}$ Pa 時，氣體的體積是多少？',
    r'The figure shows the $p$–$V$ curve of a fixed mass of gas at constant temperature. If the temperature stays constant, what is the volume of the gas when its pressure is $0.60\times10^{5}$ Pa?',
    '8.0 L', ['0.13 L', '4.8 L', '2.9 L'],
    r'由曲線，$pV=2.4\times2.0=4.8$（$10^{5}$ Pa L），所以 $V=\dfrac{4.8}{0.60}=8.0$ L。@1 把 $p$ 除以 $pV$；@2 只是 $pV$ 的值；@3 把 $pV$ 乘以 $p$。',
    r'From the curve, $pV=2.4\times2.0=4.8$ ($10^{5}$ Pa L), so $V=\dfrac{4.8}{0.60}=8.0$ L. @1 divides $p$ by $pV$; @2 is just the value of $pV$; @3 multiplies $pV$ by $p$.',
    **figs(lambda L: pvgrid(L, 6, 1, 4, 0.5, [('I', 1.2, 6, 4.8, 'very thick')], [(2, 2.4, '', 'right'), (3, 1.6, '', 'right'), (4, 1.2, '', 'right')], u=0.6))))

# ---- B MC5 兩條等溫線 ----
Q.append(mcs(2,
    r'圖中顯示同一定質量的氣體在溫度 $T_1$ 及 $T_2$ 時的兩條 $p$–$V$ 曲線。下列哪些陳述是正確的？\\(1) $T_2>T_1$\\(2) 在相同體積下，溫度為 $T_2$ 時氣體的壓強較大。\\(3) 兩條曲線上各點的 $pV$ 值都相同。',
    r'The figure shows two $p$–$V$ curves of the same fixed mass of gas at temperatures $T_1$ and $T_2$. Which of the following statements are correct?\\(1) $T_2>T_1$\\(2) At the same volume, the pressure of the gas is larger at $T_2$.\\(3) $pV$ is the same at every point on both curves.',
    '12', ['1', '2', '123'],
    r'離原點較遠的曲線 $pV$ 較大，溫度較高，所以 $T_2>T_1$，(1) 對；同一 $V$ 時 $T_2$ 曲線較高，(2) 對；每條曲線上 $pV$ 不變，但兩條曲線的 $pV$ 不同，(3) 錯。',
    r'The curve further from the origin has a larger $pV$ and so a higher temperature: $T_2>T_1$, (1) is correct. At the same $V$ the $T_2$ curve is higher, (2) is correct. $pV$ is constant along each curve but differs between the curves, so (3) is wrong.',
    fig=wrap(pvsk(None, [iso(0.6, 4.2, 1.3, 'thick'), iso(0.9, 4.2, 2.8, 'thick')], [], sc=0.8) +
             r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {$T_1$}; \node[above right,inner sep=2pt] at (%.3f,%.3f) {$T_2$};' % (2.0 * 0.8, 1.3 / 2.0 * 0.8, 2.0 * 0.8, 2.8 / 2.0 * 0.8))))

# ---- B MC6 p–1/V 兩直線 ----
Q.append(mc(2,
    r'圖中顯示兩組實驗的 $p$ 對 $\dfrac{1}{V}$ 線圖，兩組都用同一定質量的空氣，但溫度不同。直線 X 比直線 Y 斜。下列哪一項是正確的？',
    r'The figure shows graphs of $p$ against $\dfrac{1}{V}$ for two experiments using the same fixed mass of air at different temperatures. Line X is steeper than line Y. Which of the following is correct?',
    ('X 的溫度較高。', 'The temperature for X is higher.'),
    [('Y 的溫度較高。', 'The temperature for Y is higher.'), ('兩者溫度相同，X 的空氣較多。', 'The temperatures are equal; X has more air.'), ('X 的實驗中，空氣的壓強不變。', 'The pressure of the air is constant in experiment X.')],
    r'斜率 $=\dfrac{p}{1/V}=pV$。同一質量的空氣，$pV\propto T$，所以斜率較大的 X 溫度較高。@1 弄反；@2 與「同一質量」矛盾；@3 錯，壓強隨 $\dfrac{1}{V}$ 改變。',
    r'Slope $=\dfrac{p}{1/V}=pV$. For the same mass of air, $pV\propto T$, so X with the larger slope has the higher temperature. @1 is the reverse; @2 contradicts "same mass"; @3 is wrong as $p$ changes with $\dfrac{1}{V}$.',
    fig=wrap(pvsk(None, [('L', (0, 0), (3.2, 3.9), 'thick'), ('L', (0, 0), (4.0, 2.2), 'thick')], [], sc=0.8, xlab=r'$\dfrac{1}{V}$') +
             r'\node[right] at (2.56,3.12) {X}; \node[right] at (3.2,1.76) {Y};')))

# ---- B MC7 打氣筒 ----
L1, p1, pt = 40, 1.0e5, 2.5e5
L2 = L1 * p1 / pt
Q.append(mc(2,
    r'一個打氣筒的筒內有長 40 cm 的空氣柱，壓強為 $1.0\times10^{5}$ Pa。打氣筒接在一個輪胎上，胎內空氣的壓強為 $2.5\times10^{5}$ Pa。筒內空氣的壓強大於胎內壓強時，氣門才打開讓空氣進入輪胎。把活塞慢慢推入，溫度不變。活塞要推入多遠，空氣才開始進入輪胎？',
    r'The barrel of a pump contains an air column 40 cm long at $1.0\times10^{5}$ Pa. The pump is connected to a tyre in which the air pressure is $2.5\times10^{5}$ Pa. The valve opens to let air into the tyre only when the pressure in the pump exceeds that in the tyre. The piston is pushed in slowly at constant temperature. How far must the piston be pushed before air starts to enter the tyre?',
    '%s cm' % g(L1 - L2), ['%s cm' % g(L2), '%s cm' % sf(L1 - L1 / 1.5, 2), '%s cm' % sf(L1 / 1.5, 2)],
    r'$1.0\times40=2.5\times L_2$，$L_2=16$ cm，所以推入 $40-16=24$ cm。@1 是餘下的空氣柱長度；@2、@3 誤用壓強差 $1.5\times10^{5}$ Pa 作最終壓強。',
    r'$1.0\times40=2.5\times L_2$, $L_2=16$ cm, so the piston moves $40-16=24$ cm. @1 is the remaining length; @2 and @3 wrongly use the pressure difference $1.5\times10^{5}$ Pa as the final pressure.'))

# ---- B MC8 1/V 對砝碼數目 ----
Q.append(mcpan(3,
    r'一支直立注射器的出口被封住，內有空氣。每次在柱塞上加一個相同的砝碼，每個砝碼令空氣壓強增加相同的數值，溫度保持不變。下列哪一幅線圖最能表示 $\dfrac{1}{V}$ 與砝碼數目 $n$ 的關係？（$V$ 為空氣的體積）',
    r'A vertical syringe with its outlet sealed contains air. Identical masses are added on the plunger one at a time, each increasing the air pressure by the same amount, at constant temperature. Which graph best shows the relationship between $\dfrac{1}{V}$ and the number of masses $n$? ($V$: volume of the air)',
    ([('L', (0, 1.4), (3.8, 3.8), 'thick')], []),
    [([('L', (0, 0), (3.8, 3.6), 'thick')], []), ([iso(0.7, 4.0, 2.4, 'thick')], []), ([('L', (0, 3.6), (3.8, 1.2), 'thick')], [])],
    r'$p=p_\text{初}+nk$，而 $\dfrac{1}{V}\propto p$，所以 $\dfrac{1}{V}$ 隨 $n$ 線性增加；$n=0$ 時壓強不是零，截距為正。@1 漏了起始壓強（大氣壓強）；@2、@3 表示 $\dfrac{1}{V}$ 減小。',
    r'$p=p_\text{initial}+nk$ and $\dfrac{1}{V}\propto p$, so $\dfrac{1}{V}$ increases linearly with $n$, with a positive intercept since the pressure is not zero at $n=0$. @1 ignores the initial (atmospheric) pressure; @2 and @3 show $\dfrac{1}{V}$ decreasing.',
    xlab='$n$', ylab=r'$1/V$'))

# ---- B MC9 由兩組數據求大氣壓強 ----
L1, L2, dp = 20.0, 13.4, 5.0e4
p0 = dp * L2 / (L1 - L2)
Q.append(mc(3,
    r'一支直立注射器的出口被封住，柱塞的重量可略去不計，注射器內空氣柱最初長 20.0 cm，壓強等於大氣壓強。在柱塞上放上砝碼，使空氣的壓強增加 $5.0\times10^{4}$ Pa，空氣柱的長度變為 13.4 cm，溫度保持不變。由這些數據求得的大氣壓強是多少？',
    r'A vertical syringe with its outlet sealed has a plunger of negligible weight. The air column inside is initially 20.0 cm long at atmospheric pressure. Masses are put on the plunger, increasing the air pressure by $5.0\times10^{4}$ Pa, and the air column becomes 13.4 cm long, at constant temperature. What is the atmospheric pressure found from these data?',
    Pa(p0), [Pa(dp * L1 / (L1 - L2)), r'$%s$ Pa' % sci(dp * L2 / L1), r'$%s$ Pa' % sci(dp * (L1 - L2) / L2)],
    r'$p_0(20.0)=(p_0+5.0\times10^{4})(13.4)$，$6.6p_0=6.7\times10^{5}$，$p_0=%s$ Pa。@1 把 13.4 和 20.0 對調；@2 以為 $p_0\times20.0=5.0\times10^{4}\times13.4$；@3 把比例倒轉。' % sc5(p0),
    r'$p_0(20.0)=(p_0+5.0\times10^{4})(13.4)$, $6.6p_0=6.7\times10^{5}$, $p_0=%s$ Pa. @1 swaps 13.4 and 20.0; @2 assumes $p_0\times20.0=5.0\times10^{4}\times13.4$; @3 inverts the ratio.' % sc5(p0)))

# ---- B MC10 水銀柱：水平轉開口向上 ----
p0, x, L1 = 1.0e5, 1.0e4, 22
L2 = L1 * p0 / (p0 + x)
Q.append(mc(2,
    r'一支一端封閉的玻璃管內，一段水銀柱困住一段空氣。管水平放置時（圖 (a)），空氣柱長 22 cm。把管慢慢轉至直立，開口向上（圖 (b)），溫度不變。水銀柱的重量對空氣產生 $1.0\times10^{4}$ Pa 的額外壓強，大氣壓強為 $1.0\times10^{5}$ Pa。圖 (b) 中空氣柱的長度 $L_1$ 是多少？',
    r'In a glass tube closed at one end, a mercury thread traps some air. When the tube is horizontal (Figure (a)), the air column is 22 cm long. The tube is slowly turned upright with its open end up (Figure (b)), at constant temperature. The weight of the mercury thread adds a pressure of $1.0\times10^{4}$ Pa on the air. The atmospheric pressure is $1.0\times10^{5}$ Pa. What is the length $L_1$ of the air column in Figure (b)?',
    '%s cm' % sf(L2, 2), ['%s cm' % sf(L1 * (p0 + x) / p0, 3), '%s cm' % sf(L1 * p0 / (p0 - x), 3), '22 cm'],
    r'水平時 $p=p_0$；開口向上時 $p=p_0+1.0\times10^{4}=1.1\times10^{5}$ Pa。$L_1=22\times\dfrac{1.0}{1.1}=%s$ cm。@1 把比例倒轉；@2 把額外壓強減去（開口向下的情況）；@3 以為長度不變。' % sf(L2, 2),
    r'Horizontal: $p=p_0$; open end up: $p=p_0+1.0\times10^{4}=1.1\times10^{5}$ Pa. $L_1=22\times\dfrac{1.0}{1.1}=%s$ cm. @1 inverts the ratio; @2 subtracts the extra pressure (open end down); @3 assumes no change.' % sf(L2, 2),
    **figs(lambda L: capil(L, which=('h', 'up'), lens=('22 cm', '$L_1$'), tags=('(a)', '(b)')))))

# ---- B MC11 水銀柱：由兩方向求額外壓強 ----
p0, La, Lb = 1.0e5, 16.0, 20.0
x = p0 * (Lb - La) / (La + Lb)
Q.append(mc(3,
    r'一支一端封閉的玻璃管內，一段水銀柱困住一段空氣。管直立、開口向上時，空氣柱長 16.0 cm；把管慢慢倒轉使開口向下，水銀沒有流出，空氣柱長 20.0 cm。溫度不變，大氣壓強為 $1.0\times10^{5}$ Pa。水銀柱的重量對空氣產生的額外壓強是多少？',
    r'In a glass tube closed at one end, a mercury thread traps some air. When the tube is upright with its open end up, the air column is 16.0 cm long. When the tube is slowly inverted so that the open end is down (no mercury flows out), the air column is 20.0 cm long. The temperature is constant and the atmospheric pressure is $1.0\times10^{5}$ Pa. What extra pressure does the weight of the mercury thread produce on the air?',
    r'$%s$ Pa' % sci(x), [r'$%s$ Pa' % sci(p0 * (Lb - La) / Lb, 2), r'$%s$ Pa' % sci(p0 * (Lb - La) / La, 2), r'$%s$ Pa' % sci(x / 2)],
    r'$(p_0+x)(16.0)=(p_0-x)(20.0)$，$36x=4p_0$，$x=%s$ Pa。@1 以為開口向上時壓強是 $p_0$；@2 以為開口向下時壓強是 $p_0$；@3 把結果再減半。' % sci(x),
    r'$(p_0+x)(16.0)=(p_0-x)(20.0)$, $36x=4p_0$, $x=%s$ Pa. @1 takes the pressure as $p_0$ when the open end is up; @2 takes it as $p_0$ when the open end is down; @3 halves the answer again.' % sci(x),
    **figs(lambda L: capil(L, which=('up', 'down'), lens=('16.0 cm', '20.0 cm'), tags=(('開口向上', '開口向下') if L == 'zh' else ('open end up', 'open end down'))))))

# ---- B MC12 兩個容器 ----
VX, pX, VY, pY = 1.0, 8.0e5, 4.0, 1.0e5
pm = (pX * VX + pY * VY) / (VX + VY)
Q.append(mc(2,
    r'圖中容器 X 的容積為 1.0 L，載有壓強 $8.0\times10^{5}$ Pa 的空氣；容器 Y 的容積為 4.0 L，載有壓強 $1.0\times10^{5}$ Pa 的空氣。把活栓打開，溫度保持不變，連接管的容積可略去不計。最終空氣的壓強是多少？',
    r'In the figure, container X of volume 1.0 L holds air at $8.0\times10^{5}$ Pa and container Y of volume 4.0 L holds air at $1.0\times10^{5}$ Pa. The tap is opened at constant temperature; the volume of the connecting tube is negligible. What is the final pressure of the air?',
    Pa(pm, 2), [Pa((pX + pY) / 2, 2), Pa(pX * VX / (VX + VY), 2), Pa(pY * VY / (VX + VY), 2)],
    r'各部分空氣分別用波義耳定律：$p=\dfrac{8.0\times1.0+1.0\times4.0}{5.0}=%s$ Pa。@1 把兩個壓強直接平均；@2 只計 X 的空氣；@3 只計 Y 的空氣。' % sc5(pm, 2),
    r"Apply Boyle’s law to each portion: $p=\dfrac{8.0\times1.0+1.0\times4.0}{5.0}=%s$ Pa. @1 averages the two pressures; @2 counts the air in X only; @3 counts the air in Y only." % sc5(pm, 2),
    **figs(lambda L: flasks(L, r'1.0 L\\$8.0\times10^{5}$ Pa', r'4.0 L\\$1.0\times10^{5}$ Pa'))))
assert abs(pm - 2.4e5) < 1

# ---- B MC13 條件（判斷）----
Q.append(mcs(1,
    r'使用 $p_1V_1=p_2V_2$ 時，氣體的下列哪些量必須保持不變？\\(1) 質量\\(2) 溫度\\(3) 體積',
    r'When $p_1V_1=p_2V_2$ is used, which of the following quantities of the gas must remain constant?\\(1) mass\\(2) temperature\\(3) volume',
    '12', ['1', '2', '123'],
    r'波義耳定律適用於一定質量、溫度不變的氣體；體積是會改變的量，所以 (3) 錯。',
    r"Boyle's law applies to a fixed mass of gas at constant temperature. The volume is the quantity that changes, so (3) is wrong."))

# ---- B MC14 百分比 ----
Q.append(mc(2,
    r'一定質量氣體的壓強在恆溫下增加了 25\%。氣體的體積如何改變？',
    r'The pressure of a fixed mass of gas increases by 25\% at constant temperature. How does the volume of the gas change?',
    (r'減少 20\%', r'It decreases by 20\%.'), [(r'減少 25\%', r'It decreases by 25\%.'), (r'減少 80\%', r'It decreases by 80\%.'), (r'增加 25\%', r'It increases by 25\%.')],
    r'$V_2=\dfrac{V_1}{1.25}=0.80V_1$，即減少 20\%。@1 誤以為百分比對稱；@2 把 0.80 當作減少的部分；@3 方向錯。',
    r'$V_2=\dfrac{V_1}{1.25}=0.80V_1$, a decrease of 20\%. @1 assumes the percentages are symmetric; @2 takes 0.80 as the decrease; @3 has the wrong direction.'))

# ---- B MC15 哪些是直線（判斷）----
Q.append(mcs(2,
    r'對一定質量、溫度不變的氣體，下列哪些線圖是直線？\\(1) $p$ 對 $\dfrac{1}{V}$\\(2) $pV$ 對 $p$\\(3) $V$ 對 $p$',
    r'For a fixed mass of gas at constant temperature, which of the following graphs are straight lines?\\(1) $p$ against $\dfrac{1}{V}$\\(2) $pV$ against $p$\\(3) $V$ against $p$',
    '12', ['1', '13', '123'],
    r'(1) $p\propto\dfrac{1}{V}$，是穿過原點的直線；(2) $pV$ 是常數，是水平直線；(3) $V\propto\dfrac{1}{p}$，是曲線。',
    r'(1) $p\propto\dfrac{1}{V}$, a straight line through the origin; (2) $pV$ is constant, a horizontal straight line; (3) $V\propto\dfrac{1}{p}$, a curve.'))

# ---- B MC16 直立注射器 ----
V1, V2, p1 = 60, 48, 1.0e5
Q.append(mc(1,
    r'一支出口封住的注射器內有 60 cm$^3$ 空氣，壓強為 $1.0\times10^{5}$ Pa。在柱塞上放上重物後，空氣的體積變為 48 cm$^3$，溫度保持不變。空氣的壓強變為多少？',
    r'A syringe with its outlet sealed contains 60 cm$^3$ of air at $1.0\times10^{5}$ Pa. After a load is placed on the plunger, the volume of air becomes 48 cm$^3$ at constant temperature. What is the new pressure of the air?',
    Pa(p1 * V1 / V2), [Pa(p1 * V2 / V1, 2), Pa(p1 * (1 + (V1 - V2) / 100), 3), r'$%s$ Pa' % sci(p1 * V1 / V2 - p1, 2)],
    r'$p_2=\dfrac{1.0\times10^{5}\times60}{48}=%s$ Pa。@1 把比例倒轉；@2 以為體積減少 12 cm$^3$ 便壓強增加 12\%%；@3 只是壓強的增加。' % sc5(p1 * V1 / V2),
    r'$p_2=\dfrac{1.0\times10^{5}\times60}{48}=%s$ Pa. @1 inverts the ratio; @2 assumes a 12 cm$^3$ decrease gives a 12\%% increase; @3 is only the increase in pressure.' % sc5(p1 * V1 / V2)))

# ---- B MC17 空氣柱長度代表體積 ----
Q.append(mc(2,
    r'在用空氣柱驗證波義耳定律的實驗中，學生以空氣柱的長度代替其體積來繪圖。這是因為',
    r"In an experiment to verify Boyle's law using an air column, the student uses the length of the air column instead of its volume when plotting graphs. This is because",
    ('玻璃管的截面積均勻，體積與長度成正比。', 'the glass tube has a uniform cross-section, so volume is proportional to length.'),
    [('空氣柱的溫度保持不變。', 'the temperature of the air column is kept constant.'), ('油的密度遠大於空氣的密度。', 'the density of oil is much greater than that of air.'), ('壓強計量度的是空氣柱的長度。', 'the pressure gauge measures the length of the air column.')],
    r'$V=$ 截面積 $\times$ 長度，截面積不變時 $V\propto$ 長度。@1 是實驗的另一個條件，與用長度代替體積無關；@2、@3 不正確或無關。',
    r'$V=$ cross-sectional area $\times$ length; with a constant area, $V\propto$ length. @1 is another condition of the experiment, not the reason for using length; @2 and @3 are wrong or irrelevant.'))

# ---- boyle SQ ----
Q.append(sq(2,
    r"圖中的裝置用來研究一定質量空氣的壓強與體積的關係。玻璃管頂部封閉，困住一段空氣柱；用氣泵可增加油面上的壓強，壓強計量度空氣的壓強。",
    r'The apparatus in the figure is used to study the relationship between the pressure and volume of a fixed mass of air. The glass tube is closed at the top and traps an air column. The pump can increase the pressure above the oil, and the pressure gauge measures the pressure of the air.',
    [P(3, 5, '描述如何使用這裝置取得一組數據。', 'Describe how to use the apparatus to obtain a set of data.',
       r'記錄壓強計讀數及空氣柱長度 \quad 1\\用氣泵稍為增加壓強，等一會後再記錄兩個讀數 \quad 1\\重複以取得最少 5 組數據 \quad 1',
       r'Record the gauge reading and the length of the air column \quad 1\\Increase the pressure slightly with the pump, wait a while and record both readings again \quad 1\\Repeat to obtain at least 5 sets of data \quad 1', '1+1+1'),
     P(1, 2, '為何每次增加壓強後要等一會才讀數？', 'Why must you wait for a while after each increase of pressure before taking readings?',
       r'壓縮使空氣溫度上升，要等溫度回復室溫（保持溫度不變） \quad 1', r'Compression raises the air temperature; wait for it to return to room temperature (to keep temperature constant) \quad 1', '1'),
     P(2, 3, r'應繪畫哪一幅線圖以驗證波義耳定律？預期線圖的形狀如何？', r"What graph should be plotted to verify Boyle's law? What is the expected shape?",
       r'$p$ 對 $\dfrac{1}{L}$（或 $\dfrac{1}{V}$） \quad 1\\一條穿過原點的直線 \quad 1', r'$p$ against $\dfrac{1}{L}$ (or $\dfrac{1}{V}$) \quad 1\\a straight line through the origin \quad 1', '1+1')],
    **figs(aircol)))

pp = [100, 120, 150, 200, 240]
vv = [60, 50, 40, 30, 25]
Q.append(sq(1,
    r'一名學生用連接壓強感應器的注射器研究一定質量空氣的壓強 $p$ 與體積 $V$ 的關係，溫度保持不變。結果如下表。',
    r'A student uses a syringe connected to a pressure sensor to study the relationship between the pressure $p$ and volume $V$ of a fixed mass of air at constant temperature. The results are shown in the table.',
    [P(2, 3, r'計算每組數據的 $pV$。', r'Calculate $pV$ for each set of data.',
       r'每組 $pV=%s$ kPa cm$^3$ \quad 2（每錯一個扣 1 分）' % g(pp[0] * vv[0]), r'$pV=%s$ kPa cm$^3$ for every set \quad 2 (deduct 1 for each error)' % g(pp[0] * vv[0]), '2'),
     P(1, 2, '由此可得甚麼結論？', 'What conclusion can be drawn?',
       r'定溫下一定質量空氣的 $pV$ 是常數（$p\propto\dfrac{1}{V}$） \quad 1', r'For a fixed mass of air at constant temperature, $pV$ is constant ($p\propto\dfrac{1}{V}$) \quad 1', '1'),
     P(1, 2, '預測壓強為 300 kPa 時空氣的體積。', 'Predict the volume of the air when the pressure is 300 kPa.',
       r'$V=\dfrac{6000}{300}=20$ cm$^3$ \quad 1', r'$V=\dfrac{6000}{300}=20$ cm$^3$ \quad 1', '1'),
     P(1, 2, '為何推入柱塞時要慢慢推？', 'Why should the plunger be pushed in slowly?',
       r'讓空氣溫度保持不變 \quad 1', r'So that the temperature of the air stays constant \quad 1', '1')],
    fig=table([['$p$ / kPa'] + [str(v) for v in pp], ['$V$ / cm$^3$'] + [str(v) for v in vv]], hw=2.0, cw=1.1)))

pts_ = [(2.0, 1.2), (2.5, 1.5), (10 / 3, 2.0), (4.0, 2.4)]
Q.append(sq(2,
    r'圖中顯示一定質量空氣在恆溫下的 $p$ 對 $\dfrac{1}{V}$ 線圖。',
    r'The figure shows a graph of $p$ against $\dfrac{1}{V}$ for a fixed mass of air at constant temperature.',
    [P(2, 3, '解釋線圖如何顯示空氣遵守波義耳定律。', "Explain how the graph shows that the air obeys Boyle's law.",
       r'線圖是一條直線 \quad 1\\並穿過原點，所以 $p\propto\dfrac{1}{V}$ \quad 1', r'The graph is a straight line \quad 1\\passing through the origin, so $p\propto\dfrac{1}{V}$ \quad 1', '1+1'),
     P(2, 3, r'利用線圖求空氣壓強為 $1.8\times10^{5}$ Pa 時的體積。', r'Use the graph to find the volume of the air when its pressure is $1.8\times10^{5}$ Pa.',
       r'由線圖 $\dfrac{1}{V}=3.0\times10^{-2}$ cm$^{-3}$ \quad 1M\\$V=%s$ cm$^3$ \quad 1A' % sf(100 / 3), r'From the graph, $\dfrac{1}{V}=3.0\times10^{-2}$ cm$^{-3}$ \quad 1M\\$V=%s$ cm$^3$ \quad 1A' % sf(100 / 3), '1M+1A'),
     P(1, 2, '若在較高溫度下重做實驗，線圖會有甚麼不同？', 'If the experiment is repeated at a higher temperature, how would the graph differ?',
       r'仍是穿過原點的直線，但斜率較大 \quad 1', r'Still a straight line through the origin, but steeper \quad 1', '1')],
    **figs(lambda L: pvgrid(L, 5, 1, 3, 0.5, [('L', (0, 0), (5, 3), 'thick')], [(x, y, '', 'right') for x, y in pts_],
                             u=0.75, xlab=r'$\dfrac{1}{V}$ / $10^{-2}$ cm$^{-3}$'))))

# 潛水鐘
H_, A_, p0, pd = 2.0, 1.5, 1.0e5, 2.5e5
h_air = H_ * p0 / pd
need = pd * H_ * A_ / p0 - H_ * A_


def bell(L):
    t = W[L]
    b = PIC
    b += r'\fill[gray!18] (-0.5,0) rectangle (4.5,3.6); \draw[thick] (-0.5,3.6) -- (4.5,3.6);'
    b += r'\node[above left,inner sep=2pt] at (4.5,3.6) {%s};' % ('水面' if L == 'zh' else 'water surface')
    b += r'\fill[white] (1.0,1.0) rectangle (3.0,1.8); \fill[gray!8] (1.0,1.8) rectangle (3.0,2.6);'
    b += r'\draw[line width=1.5pt] (1.0,1.0) -- (1.0,2.6) -- (3.0,2.6) -- (3.0,1.0);'
    b += r'\fill[gray!18] (1.0,1.0) rectangle (3.0,1.8); \draw[gray] (1.0,1.8) -- (3.0,1.8);'
    b += r'\node at (2.0,2.2) {%s};' % t['air']
    b += r'\node at (2.0,1.4) {%s};' % t['water']
    b += r'\draw (2.0,2.6) -- (2.0,3.6);'
    b += r'\draw[gray] (3.05,2.6) -- (3.7,2.6) (3.05,1.0) -- (3.7,1.0);'
    b += dimv(3.55, 1.0, 2.6, '2.0 m', 'right')
    return b + END


Q.append(sq(3,
    r'一個潛水鐘是一個底部開口、高 2.0 m、截面積 1.5 m$^2$ 的圓柱形容器。它在水面時充滿壓強 $1.0\times10^{5}$ Pa 的空氣，然後被慢慢放到水底，該處的壓強為 $2.5\times10^{5}$ Pa。水進入鐘內，把空氣壓縮。假設溫度不變。',
    r'A diving bell is a cylindrical container 2.0 m tall with cross-sectional area 1.5 m$^2$ and an open bottom. At the surface it is full of air at $1.0\times10^{5}$ Pa. It is then lowered slowly to the sea bed, where the pressure is $2.5\times10^{5}$ Pa. Water enters the bell and compresses the air. Assume the temperature is constant.',
    [P(2, 3, '求在水底時鐘內空氣柱的高度。', 'Find the height of the air column in the bell at the sea bed.',
       r'$1.0\times2.0=2.5\times h$ \quad 1M\\$h=%s$ m \quad 1A' % sf(h_air, 2), r'$1.0\times2.0=2.5\times h$ \quad 1M\\$h=%s$ m \quad 1A' % sf(h_air, 2), '1M+1A'),
     P(1, 2, '鐘內的水面上升了多少？', 'By how much has the water level inside the bell risen?',
       r'$2.0-%s=%s$ m \quad 1' % (sf(h_air, 2), sf(H_ - h_air, 2)), r'$2.0-%s=%s$ m \quad 1' % (sf(h_air, 2), sf(H_ - h_air, 2)), '1'),
     P(3, 4, r'在水面用氣泵把壓強 $1.0\times10^{5}$ Pa 的空氣泵入鐘內，直至鐘內的水全被排出。需要泵入多少體積（以 $1.0\times10^{5}$ Pa 計）的空氣？', r'Air at $1.0\times10^{5}$ Pa is pumped from the surface into the bell until all the water is expelled. What volume of air (measured at $1.0\times10^{5}$ Pa) must be pumped in?',
       r'所需空氣在 $2.5\times10^{5}$ Pa 時佔 $2.0\times1.5=3.0$ m$^3$，在 $1.0\times10^{5}$ Pa 時佔 $3.0\times2.5=7.5$ m$^3$ \quad 1M\\鐘內原有空氣在 $1.0\times10^{5}$ Pa 時佔 3.0 m$^3$ \quad 1M\\須泵入 $7.5-3.0=%s$ m$^3$ \quad 1A' % sf(need, 2),
       r'The air needed occupies $2.0\times1.5=3.0$ m$^3$ at $2.5\times10^{5}$ Pa, i.e. $3.0\times2.5=7.5$ m$^3$ at $1.0\times10^{5}$ Pa \quad 1M\\The air already in the bell occupies 3.0 m$^3$ at $1.0\times10^{5}$ Pa \quad 1M\\Volume to pump in $=7.5-3.0=%s$ m$^3$ \quad 1A' % sf(need, 2), '2M+1A')],
    **figs(bell)))

p0, x, L0 = 1.0e5, 1.2e4, 18.0
pu, pdn = p0 + x, p0 - x
Lu, Ld = L0 * p0 / pu, L0 * p0 / pdn
Q.append(sq(2,
    r'一支一端封閉的玻璃管內，一段水銀柱困住一段空氣。管水平放置時（圖 (a)），空氣柱長 18.0 cm。水銀柱的重量對空氣產生 $1.2\times10^{4}$ Pa 的額外壓強。大氣壓強為 $1.0\times10^{5}$ Pa。把管慢慢轉成圖 (b)（開口向上）及圖 (c)（開口向下），溫度保持不變，水銀沒有流出。',
    r'In a glass tube closed at one end, a mercury thread traps some air. When the tube is horizontal (Figure (a)), the air column is 18.0 cm long. The weight of the mercury thread produces an extra pressure of $1.2\times10^{4}$ Pa on the air. The atmospheric pressure is $1.0\times10^{5}$ Pa. The tube is slowly turned to Figure (b) (open end up) and Figure (c) (open end down), at constant temperature, without losing any mercury.',
    [P(2, 3, '求圖 (b) 及圖 (c) 中空氣的壓強。', 'Find the pressure of the air in Figures (b) and (c).',
       r'(b)：$1.0\times10^{5}+1.2\times10^{4}=%s$ Pa \quad 1\\(c)：$1.0\times10^{5}-1.2\times10^{4}=%s$ Pa \quad 1' % (sc5(pu), sc5(pdn, 2)),
       r'(b): $1.0\times10^{5}+1.2\times10^{4}=%s$ Pa \quad 1\\(c): $1.0\times10^{5}-1.2\times10^{4}=%s$ Pa \quad 1' % (sc5(pu), sc5(pdn, 2)), '1+1'),
     P(2, 3, '求 $L_1$ 及 $L_2$。', 'Find $L_1$ and $L_2$.',
       r'$L_1=\dfrac{1.0\times18.0}{1.12}=%s$ cm \quad 1A\\$L_2=\dfrac{1.0\times18.0}{0.88}=%s$ cm \quad 1A' % (sf(Lu), sf(Ld)),
       r'$L_1=\dfrac{1.0\times18.0}{1.12}=%s$ cm \quad 1A\\$L_2=\dfrac{1.0\times18.0}{0.88}=%s$ cm \quad 1A' % (sf(Lu), sf(Ld)), '1A+1A'),
     P(1, 2, '解釋為何開口向上時空氣柱較短。', 'Explain why the air column is shorter when the open end is up.',
       r'水銀的重量加上大氣壓力一起壓住空氣，空氣壓強較大，所以體積較小 \quad 1', r'The weight of the mercury adds to the atmospheric force on the air, so the air pressure is larger and its volume smaller \quad 1', '1')],
    **figs(lambda L: capil(L, lens=('18.0 cm', '$L_1$', '$L_2$')))))

A_, V1, m_, p0 = 3.0e-4, 50, 2.0, 1.0e5
p2 = p0 + m_ * G / A_
V2 = V1 * p0 / p2
Q.append(sq(1,
    r'圖中出口封住的直立注射器內有 50 cm$^3$ 空氣，壓強等於大氣壓強 $1.0\times10^{5}$ Pa。柱塞（連平台）的重量可略去不計，面積為 3.0 cm$^2$。在平台上放一個 2.0 kg 的砝碼，溫度保持不變。摩擦可略去不計。' + GZ,
    r'In the figure, a vertical syringe with its outlet sealed contains 50 cm$^3$ of air at the atmospheric pressure of $1.0\times10^{5}$ Pa. The weight of the plunger (with the platform) is negligible and its area is 3.0 cm$^2$. A 2.0 kg mass is placed on the platform and the temperature stays constant. Friction is negligible. ' + GE,
    [P(2, 3, '求放上砝碼後空氣的壓強。', 'Find the pressure of the air after the mass is placed.',
       r'$p_2=1.0\times10^{5}+\dfrac{2.0\times9.81}{3.0\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p2), r'$p_2=1.0\times10^{5}+\dfrac{2.0\times9.81}{3.0\times10^{-4}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sc5(p2), '1M+1A'),
     P(2, 3, '求空氣的新體積。', 'Find the new volume of the air.',
       r'$V_2=\dfrac{1.0\times50}{%s}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % (sf(p2 / 1e5), sf(V2)), r'$V_2=\dfrac{1.0\times50}{%s}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % (sf(p2 / 1e5), sf(V2)), '1M+1A')],
    **figs(lambda L: syr_v(L, load='2.0 kg'))))

Q.append(sq(2,
    r'圖中容器 X 的容積為 1.5 L，載有壓強 $2.4\times10^{5}$ Pa 的空氣；容器 Y 的容積為 4.5 L，載有壓強 $0.80\times10^{5}$ Pa 的空氣。連接管的容積可略去不計。把活栓打開。',
    r'In the figure, container X of volume 1.5 L holds air at $2.4\times10^{5}$ Pa and container Y of volume 4.5 L holds air at $0.80\times10^{5}$ Pa. The volume of the connecting tube is negligible. The tap is opened.',
    [P(1, 2, '空氣會向哪一方向流動？為甚麼？', 'In which direction does the air flow? Why?',
       r'由 X 流向 Y，因為 X 的壓強較大 \quad 1', r'From X to Y, because the pressure in X is higher \quad 1', '1'),
     P(3, 4, '假設溫度不變，求最終的壓強。', 'Assuming constant temperature, find the final pressure.',
       r'對 X 原有的空氣：$2.4\times1.5=p_X(6.0)$；對 Y 原有的空氣：$0.80\times4.5=p_Y(6.0)$ \quad 1M\\$p=p_X+p_Y=\dfrac{3.6+3.6}{6.0}$ \quad 1M\\$=1.2\times10^{5}$ Pa \quad 1A',
       r'For the air originally in X: $2.4\times1.5=p_X(6.0)$; for the air originally in Y: $0.80\times4.5=p_Y(6.0)$ \quad 1M\\$p=p_X+p_Y=\dfrac{3.6+3.6}{6.0}$ \quad 1M\\$=1.2\times10^{5}$ Pa \quad 1A', '2M+1A'),
     P(1, 2, '最終容器 X 內的空氣佔全部空氣的幾分之幾？', 'What fraction of all the air is finally in container X?',
       r'壓強和溫度相同，空氣量與體積成正比：$\dfrac{1.5}{6.0}=\dfrac{1}{4}$ \quad 1', r'At the same pressure and temperature, the amount of air is proportional to volume: $\dfrac{1.5}{6.0}=\dfrac{1}{4}$ \quad 1', '1')],
    **figs(lambda L: flasks(L, r'1.5 L\\$2.4\times10^{5}$ Pa', r'4.5 L\\$0.80\times10^{5}$ Pa'))))

Q.append(sq(2,
    r'圖中顯示一定質量的氣體在恆溫下的 $p$–$V$ 曲線。',
    r'The figure shows the $p$–$V$ curve of a fixed mass of gas at constant temperature.',
    [P(2, 3, r'從曲線讀出 $V=2.0$ L 及 $V=3.0$ L 時的壓強，並以此說明氣體遵守波義耳定律。', "Read the pressures at $V=2.0$ L and $V=3.0$ L from the curve, and use them to show that the gas obeys Boyle's law.",
       r'$V=2.0$ L 時 $p=3.0\times10^{5}$ Pa；$V=3.0$ L 時 $p=2.0\times10^{5}$ Pa \quad 1\\兩者 $pV$ 都是 $6.0\times10^{5}$ Pa L（相等） \quad 1',
       r'At $V=2.0$ L, $p=3.0\times10^{5}$ Pa; at $V=3.0$ L, $p=2.0\times10^{5}$ Pa \quad 1\\In both cases $pV=6.0\times10^{5}$ Pa L (equal) \quad 1', '1+1'),
     P(2, 3, '氣體由 6.0 L 在恆溫下慢慢被壓縮至 1.5 L。求最終壓強。', 'The gas is compressed slowly at constant temperature from 6.0 L to 1.5 L. Find the final pressure.',
       r'$p=\dfrac{6.0}{1.5}$ \quad 1M\\$=4.0\times10^{5}$ Pa \quad 1A', r'$p=\dfrac{6.0}{1.5}$ \quad 1M\\$=4.0\times10^{5}$ Pa \quad 1A', '1M+1A'),
     P(1, 2, '在較高溫度下，同一氣體的 $p$–$V$ 曲線會在這條曲線的上方還是下方？', 'At a higher temperature, would the $p$–$V$ curve of the same gas lie above or below this curve?',
       r'上方 \quad 1', r'Above \quad 1', '1')],
    **figs(lambda L: pvgrid(L, 6, 1, 6, 1, [('I', 1, 6, 6, 'very thick')], [], u=0.6))))

nn = [0, 2, 4, 6]
p00, dpw, L0 = 1.0e5, 5.0e3, 24.0
LL = [L0 * p00 / (p00 + n * dpw) for n in nn]
L8 = L0 * p00 / (p00 + 8 * dpw)
Q.append(sq(3,
    r'一支直立注射器的出口被封住，困住一段空氣柱。學生每次在柱塞上加一個相同的砝碼，每個砝碼令空氣壓強增加 $5.0\times10^{3}$ Pa。溫度保持不變。下表列出砝碼數目 $n$ 及空氣柱長度 $L$。',
    r'A vertical syringe with its outlet sealed traps an air column. A student adds identical masses on the plunger one at a time; each mass increases the air pressure by $5.0\times10^{3}$ Pa. The temperature is constant. The table shows the number of masses $n$ and the length $L$ of the air column.',
    [P(2, 3, r'解釋為何 $\dfrac{1}{L}$ 對 $n$ 的線圖是一條直線。', r'Explain why the graph of $\dfrac{1}{L}$ against $n$ is a straight line.',
       r'$pL=$ 常數，所以 $\dfrac{1}{L}\propto p$ \quad 1\\$p=p_\text{初}+n(5.0\times10^{3})$ 與 $n$ 成線性關係，所以 $\dfrac{1}{L}$ 與 $n$ 成線性關係 \quad 1',
       r'$pL=$ constant, so $\dfrac{1}{L}\propto p$ \quad 1\\$p=p_\text{initial}+n(5.0\times10^{3})$ is linear in $n$, so $\dfrac{1}{L}$ is linear in $n$ \quad 1', '1+1'),
     P(2, 3, '利用 $n=0$ 及 $n=4$ 的數據，求 $n=0$ 時空氣的壓強。', 'Using the data for $n=0$ and $n=4$, find the air pressure when $n=0$.',
       r'$p(24.0)=(p+2.0\times10^{4})(20.0)$ \quad 1M\\$p=1.0\times10^{5}$ Pa \quad 1A', r'$p(24.0)=(p+2.0\times10^{4})(20.0)$ \quad 1M\\$p=1.0\times10^{5}$ Pa \quad 1A', '1M+1A'),
     P(1, 2, '預測 $n=8$ 時空氣柱的長度。', 'Predict the length of the air column when $n=8$.',
       r'$L=\dfrac{1.0\times24.0}{1.4}=%s$ cm \quad 1' % sf(L8), r'$L=\dfrac{1.0\times24.0}{1.4}=%s$ cm \quad 1' % sf(L8), '1')],
    **figs(lambda L: table([['$n$'] + [str(n) for n in nn], ['$L$ / cm'] + [sf(x) for x in LL]], hw=1.6, cw=1.2))))

V1, p1, p2, p3 = 1.5, 1.0e5, 0.40e5, 0.25e5
Q.append(sq(1,
    r'一個綁緊的氣球放在一個密封的玻璃罩內，氣球內空氣的體積為 1.5 L，壓強為 $1.0\times10^{5}$ Pa。用真空泵慢慢抽走罩內的空氣，使罩內壓強降至 $0.40\times10^{5}$ Pa。假設氣球內空氣的壓強一直等於罩內的壓強。',
    r'A tied balloon is placed inside a sealed bell jar. The air in the balloon has a volume of 1.5 L at $1.0\times10^{5}$ Pa. A vacuum pump slowly removes air from the jar until the pressure in the jar falls to $0.40\times10^{5}$ Pa. Assume the pressure of the air in the balloon always equals the pressure in the jar.',
    [P(2, 3, '求氣球的新體積。', 'Find the new volume of the balloon.',
       r'$V_2=\dfrac{1.0\times1.5}{0.40}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V1 * p1 / p2), r'$V_2=\dfrac{1.0\times1.5}{0.40}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V1 * p1 / p2), '1M+1A'),
     P(1, 2, '計算時還需要作甚麼假設？', 'What other assumption is needed in the calculation?',
       r'氣球內空氣的溫度不變（質量不變，沒有漏氣） \quad 1', r'The temperature of the air in the balloon is constant (no air leaks out) \quad 1', '1'),
     P(1, 2, r'若罩內壓強再降至 $0.25\times10^{5}$ Pa，氣球的體積是多少？', r'If the pressure in the jar is reduced further to $0.25\times10^{5}$ Pa, what is the volume of the balloon?',
       r'$V=\dfrac{1.0\times1.5}{0.25}=%s$ L \quad 1' % sf(V1 * p1 / p3, 2), r'$V=\dfrac{1.0\times1.5}{0.25}=%s$ L \quad 1' % sf(V1 * p1 / p3, 2), '1')]))

# ---- boyle S ----
Q.append(s(1, 2, 2,
    r'一支出口封住的注射器內有 80 cm$^3$ 空氣，壓強為 $1.0\times10^{5}$ Pa。把柱塞慢慢拉出，使空氣的體積變為 100 cm$^3$，溫度不變。求空氣的新壓強。',
    r'A syringe with its outlet sealed contains 80 cm$^3$ of air at $1.0\times10^{5}$ Pa. The plunger is pulled out slowly until the volume of air is 100 cm$^3$, at constant temperature. Find the new pressure of the air.',
    r'$p_2=\dfrac{1.0\times10^{5}\times80}{100}$ \quad 1M\\$=8.0\times10^{4}$ Pa \quad 1A', r'$p_2=\dfrac{1.0\times10^{5}\times80}{100}$ \quad 1M\\$=8.0\times10^{4}$ Pa \quad 1A'))

Q.append(s(1, 2, 2,
    r'在波義耳定律實驗中，壓強計讀數為 $1.2\times10^{5}$ Pa 時，均勻玻璃管內的空氣柱長 30.0 cm。溫度不變，當壓強計讀數為 $1.8\times10^{5}$ Pa 時，空氣柱的長度是多少？',
    r"In a Boyle's law experiment, the air column in a uniform glass tube is 30.0 cm long when the gauge reads $1.2\times10^{5}$ Pa. At constant temperature, what is the length of the air column when the gauge reads $1.8\times10^{5}$ Pa?",
    r'$L_2=\dfrac{1.2\times30.0}{1.8}$ \quad 1M\\$=20.0$ cm \quad 1A', r'$L_2=\dfrac{1.2\times30.0}{1.8}$ \quad 1M\\$=20.0$ cm \quad 1A'))

Q.append(s(2, 2, 2,
    r'一定質量氣體的壓強在恆溫下增加了 60\%。求氣體體積改變的百分率。',
    r'The pressure of a fixed mass of gas increases by 60\% at constant temperature. Find the percentage change in the volume of the gas.',
    r'$V_2=\dfrac{V_1}{1.6}=0.625V_1$ \quad 1M\\體積減少 37.5\% \quad 1A', r'$V_2=\dfrac{V_1}{1.6}=0.625V_1$ \quad 1M\\The volume decreases by 37.5\% \quad 1A'))

VX, pX, VY, pY = 2.5, 3.2e5, 1.5, 1.6e5
pm = (pX * VX + pY * VY) / (VX + VY)
Q.append(s(2, 3, 3,
    r'容器 X（2.5 L）載有壓強 $3.2\times10^{5}$ Pa 的空氣，容器 Y（1.5 L）載有壓強 $1.6\times10^{5}$ Pa 的空氣，兩者以活栓連接，連接管的容積可略去不計。把活栓打開，溫度保持不變。求最終的壓強。',
    r'Container X (2.5 L) holds air at $3.2\times10^{5}$ Pa and container Y (1.5 L) holds air at $1.6\times10^{5}$ Pa. They are connected by a tap; the volume of the connecting tube is negligible. The tap is opened at constant temperature. Find the final pressure.',
    r'X 的空氣：$3.2\times2.5=%s$；Y 的空氣：$1.6\times1.5=%s$（單位 $10^{5}$ Pa L） \quad 1M\\$p=\dfrac{%s+%s}{4.0}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(3.2 * 2.5, 2), sf(1.6 * 1.5, 2), sf(3.2 * 2.5, 2), sf(1.6 * 1.5, 2), sc5(pm, 2)),
    r'Air in X: $3.2\times2.5=%s$; air in Y: $1.6\times1.5=%s$ (in $10^{5}$ Pa L) \quad 1M\\$p=\dfrac{%s+%s}{4.0}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(3.2 * 2.5, 2), sf(1.6 * 1.5, 2), sf(3.2 * 2.5, 2), sf(1.6 * 1.5, 2), sc5(pm, 2))))
assert abs(pm - 2.6e5) < 1

Q.append(s(2, 3, 3,
    r'一個 5.0 L 的壓縮空氣罐內，空氣的壓強為 $8.0\times10^{5}$ Pa。打開氣閥讓空氣放出至壓強為 $1.0\times10^{5}$ Pa 的大氣中，直至罐內壓強降至 $1.0\times10^{5}$ Pa。溫度保持不變。求放出的空氣在 $1.0\times10^{5}$ Pa 時的體積。',
    r'A 5.0 L can of compressed air holds air at $8.0\times10^{5}$ Pa. The valve is opened and air escapes into the atmosphere at $1.0\times10^{5}$ Pa until the pressure in the can falls to $1.0\times10^{5}$ Pa. The temperature stays constant. Find the volume of the escaped air at $1.0\times10^{5}$ Pa.',
    r'全部空氣在 $1.0\times10^{5}$ Pa 時的體積 $=\dfrac{8.0\times5.0}{1.0}=40$ L \quad 1M\\罐內仍留 5.0 L \quad 1M\\放出 $40-5.0=35$ L \quad 1A',
    r'Volume of all the air at $1.0\times10^{5}$ Pa $=\dfrac{8.0\times5.0}{1.0}=40$ L \quad 1M\\5.0 L remains in the can \quad 1M\\Escaped volume $=40-5.0=35$ L \quad 1A'))

p0, La, Lb = 1.0e5, 18.0, 24.0
x = p0 * (Lb - La) / (La + Lb)
Q.append(s(3, 3, 4,
    r'一支一端封閉的玻璃管內，一段水銀柱困住一段空氣。管直立、開口向上時，空氣柱長 18.0 cm；把管慢慢倒轉使開口向下，水銀沒有流出，空氣柱長 24.0 cm。溫度不變，大氣壓強為 $1.0\times10^{5}$ Pa。求水銀柱的重量對空氣產生的額外壓強。',
    r'In a glass tube closed at one end, a mercury thread traps some air. When the tube is upright with its open end up, the air column is 18.0 cm long. When the tube is slowly inverted so that its open end is down (no mercury is lost), the air column is 24.0 cm long. The temperature is constant and the atmospheric pressure is $1.0\times10^{5}$ Pa. Find the extra pressure produced on the air by the weight of the mercury thread.',
    r'設額外壓強為 $x$：$(p_0+x)(18.0)=(p_0-x)(24.0)$ \quad 1M\\$42x=6p_0$ \quad 1M\\$x=%s$ Pa \quad 1A' % sci(x),
    r'Let the extra pressure be $x$: $(p_0+x)(18.0)=(p_0-x)(24.0)$ \quad 1M\\$42x=6p_0$ \quad 1M\\$x=%s$ Pa \quad 1A' % sci(x)))

Vb, pa, pb, vs, p0 = 4.0, 1.2e5, 1.8e5, 0.15, 1.0e5
n_ = (pb - pa) * Vb / (p0 * vs)
Q.append(s(3, 3, 4,
    r'一個容積 4.0 L 的球內空氣的壓強為 $1.2\times10^{5}$ Pa。打氣筒每次把 0.15 L、壓強 $1.0\times10^{5}$ Pa 的空氣泵入球內。假設球的容積及溫度不變，沒有漏氣。要泵氣多少次，球內壓強才達 $1.8\times10^{5}$ Pa？',
    r'A ball of volume 4.0 L contains air at $1.2\times10^{5}$ Pa. Each stroke of a pump pushes 0.15 L of air at $1.0\times10^{5}$ Pa into the ball. Assume the volume of the ball and the temperature are constant, with no leakage. How many strokes are needed for the pressure in the ball to reach $1.8\times10^{5}$ Pa?',
    r'每次泵入的空氣在 4.0 L 內產生的壓強 $=\dfrac{1.0\times10^{5}\times0.15}{4.0}=3.75\times10^{3}$ Pa \quad 1M\\所需增加 $=0.6\times10^{5}$ Pa \quad 1M\\次數 $=\dfrac{6.0\times10^{4}}{3.75\times10^{3}}=%s$ \quad 1A' % g(n_),
    r'Pressure contributed in 4.0 L by each stroke $=\dfrac{1.0\times10^{5}\times0.15}{4.0}=3.75\times10^{3}$ Pa \quad 1M\\Increase needed $=0.6\times10^{5}$ Pa \quad 1M\\Number of strokes $=\dfrac{6.0\times10^{4}}{3.75\times10^{3}}=%s$ \quad 1A' % g(n_)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert (cnt[('piston', 'MC')], cnt[('piston', 'SQ')], cnt[('piston', 'S')]) == (33, 20, 13), cnt
    assert (cnt[('boyle', 'MC')], cnt[('boyle', 'SQ')], cnt[('boyle', 'S')]) == (17, 10, 7), cnt
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 4, ans
    return dd, ans


_selfcheck()
