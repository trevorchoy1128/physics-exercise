# D4 新題：家居接線、地線與安全（批次 D4-b3）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'wiring': {'zh': '家居接線', 'en': 'Household wiring'},
          'earth': {'zh': '地線與安全', 'en': 'Earthing and safety'}}
T = 'wiring'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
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


def U(x, unit, n=3):
    return sf(x, n) + ' ' + unit


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'

LAB = {
    'zh': {'L': '火線 L', 'N': '中線 N', 'E': '地線 E', 'case': '金屬外殼', 'el': '發熱\\\\元件', 'fault': '故障',
           'body': '人體', 'brown': '棕色', 'blue': '藍色', 'gy': '黃綠色', 'fuse': '保險絲', 'grip': '電線夾',
           'cable': '電線', 'loose': '鬆脫', 'broken': '斷開', 'cu': '總掣箱', 'ring': '環形電路',
           'mains': '市電', 'sw': '開關'},
    'en': {'L': 'live L', 'N': 'neutral N', 'E': 'earth E', 'case': 'metal casing', 'el': 'heating\\\\element',
           'fault': 'fault', 'body': 'body', 'brown': 'brown', 'blue': 'blue', 'gy': 'green/yellow', 'fuse': 'fuse',
           'grip': 'cord grip', 'cable': 'cable', 'loose': 'loose', 'broken': 'broken', 'cu': 'consumer\\\\unit',
           'ring': 'ring main', 'mains': 'mains', 'sw': 'switch'},
}


def dot(x, y):
    return r'\fill (%.3f,%.3f) circle (1.6pt);' % (x, y)


def gnd(x, y):
    """接地符號（三條遞減橫線），(x,y) 為接點。"""
    return (r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x, y - 0.3) +
            r'\draw (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
                x - 0.25, y - 0.3, x + 0.25, y - 0.3, x - 0.16, y - 0.4, x + 0.16, y - 0.4, x - 0.07, y - 0.5, x + 0.07, y - 0.5))


def comp(a, b, k):
    (x1, y1), (x2, y2) = a, b
    kk = {'F': 'fuse', 'S': 'nos', 'R': 'R', 'Lp': 'lamp', 'W': 'short'}[k]
    return r'\draw (%.3f,%.3f) to[%s] (%.3f,%.3f);' % (x1, y1, kk, x2, y2)


def lab(x, y, t, anc='west'):
    return r'\node[anchor=%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anc, x, y, t)


def plug(L, wires=None, labels=('X', 'Y', 'Z'), loose=None, show_fuse_lab=True):
    """三腳插頭內部（拆去面蓋，由背面看）。上方 X 為地線端子，左下 Y 為中線端子，右下 Z 為火線端子（連保險絲）。
    wires：{'X':'gy','Y':'blue','Z':'brown'}（None 不畫電線）。loose：鬆脫的端子。"""
    t = LAB[L]
    s = PIC + r'\draw[thick,rounded corners=8pt] (0,0) rectangle (5.2,5.0);'
    TP = {'X': (2.3, 4.1), 'Y': (1.05, 2.55), 'Z': (3.55, 2.55)}
    # 插腳（灰色長方形）及端子螺絲
    s += r'\draw[fill=gray!25] (2.05,3.75) rectangle (2.55,4.65);'
    s += r'\draw[fill=gray!25] (0.8,2.25) rectangle (1.3,2.95);'
    s += r'\draw[fill=gray!25] (3.3,2.25) rectangle (3.8,2.95);'
    # 保險絲：在右下插腳上方
    s += r'\draw[fill=white] (3.3,3.15) rectangle (3.8,4.25); \draw (3.55,3.15) -- (3.55,4.25);'
    s += r'\draw[fill=gray!60] (3.3,3.15) rectangle (3.8,3.3) (3.3,4.1) rectangle (3.8,4.25);'
    if show_fuse_lab:
        s += r'\draw (3.8,3.7) -- (5.6,3.7); \node[anchor=west,inner sep=2pt] at (5.6,3.7) {%s};' % t['fuse']
    names = dict(zip('XYZ', labels))
    s += r'\node[anchor=east,inner sep=2pt] at (2.0,4.2) {%s};' % names['X']
    s += r'\node[anchor=east,inner sep=2pt] at (0.75,2.6) {%s};' % names['Y']
    s += r'\node[anchor=west,inner sep=2pt] at (3.85,2.6) {%s};' % names['Z']
    # 電線夾及電線
    s += r'\draw[thick] (2.0,-0.9) -- (2.0,0.0) (2.6,-0.9) -- (2.6,0.0);'
    s += r'\draw[fill=gray!40] (1.6,0.55) rectangle (3.0,0.8);'
    s += r'\draw (3.0,0.67) -- (5.6,0.67); \node[anchor=west,inner sep=2pt] at (5.6,0.67) {%s};' % t['grip']
    s += r'\node[anchor=north,inner sep=2pt] at (2.3,-0.9) {%s};' % t['cable']
    s += r'\draw[thick] (2.0,0.0) -- (2.0,0.55) (2.6,0.0) -- (2.6,0.55);'
    if wires:
        ends = {'X': (2.3, 3.75), 'Y': (1.05, 2.25), 'Z': (3.55, 2.25)}
        starts = {'Y': (2.05, 0.8), 'X': (2.3, 0.8), 'Z': (2.55, 0.8)}
        for term, col in wires.items():
            sx, sy = starts[term]
            ex, ey = ends[term]
            if term == loose:
                ex, ey = (ex + sx) / 2 + (0.15 if term != 'X' else 0), ey - 0.55
            if term == 'X':
                s += r'\draw[line width=1.1pt] (%.2f,%.2f) -- (%.2f,%.2f);' % (sx, sy, ex, ey)
                s += r'\node[anchor=east,inner sep=2pt] at (2.22,3.35) {%s};' % t[col]
            else:
                s += r'\draw[line width=1.1pt] (%.2f,%.2f) .. controls (%.2f,%.2f) and (%.2f,%.2f) .. (%.2f,%.2f);' % (
                    sx, sy, sx, sy + 0.6, ex, ey - 0.8, ex, ey)
                if term == 'Y':
                    s += r'\node[anchor=east,inner sep=2pt] at (1.35,1.45) {%s};' % t[col]
                else:
                    s += r'\node[anchor=west,inner sep=2pt] at (3.25,1.45) {%s};' % t[col]
            if term == loose:
                s += r'\node[anchor=west,inner sep=1pt,font=\footnotesize] at (%.2f,%.2f) {(%s)};' % (ex + 0.08, ey + 0.1, t['loose'])
    return s + END


def appliance(L, fuse='L', switch='L', earth=True, fault=None, person=False, pts=None, broken_earth=False,
              lamp=False, body_lab=None):
    """市電接一件金屬外殼電器。L 在上 (y=3)，N 在中 (y=1.6)，E 在下 (y=0)。
    fuse/switch：'L'/'N'/None。fault：'L'（火線碰外殼）/'N'。pts：{標籤: (x,y,anchor)}。"""
    t = LAB[L]
    yL, yN, yE = 3.0, 1.6, 0.0
    cx0, cx1, cy0, cy1 = 5.6, 8.6, 0.85, 3.75
    s = PIC
    s += lab(-0.1, yL, t['L'], 'east') + lab(-0.1, yN, t['N'], 'east')
    s += r'\draw[fill=white] (0,%.2f) circle (2pt) (0,%.2f) circle (2pt);' % (yL, yN)
    xs = {'F': (1.0, 2.4), 'S': (3.0, 4.4)}
    for k, where in (('F', fuse), ('S', switch)):
        x1, x2 = xs[k]
        for w, y in (('L', yL), ('N', yN)):
            if where == w:
                s += comp((x1, y), (x2, y), k)
                s += r'\node[anchor=south,inner sep=3pt] at (%.2f,%.2f) {%s};' % ((x1 + x2) / 2, y + 0.3, t['fuse'] if k == 'F' else t['sw'])
            else:
                s += r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    s += r'\draw (0.07,%.2f) -- (1.0,%.2f) (2.4,%.2f) -- (3.0,%.2f) (4.4,%.2f) -- (7.6,%.2f);' % ((yL,) * 6)
    s += r'\draw (0.07,%.2f) -- (1.0,%.2f) (2.4,%.2f) -- (3.0,%.2f) (4.4,%.2f) -- (7.6,%.2f);' % ((yN,) * 6)
    # 電器外殼
    s += r'\draw[line width=1.6pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (cx0, cy0, cx1, cy1)
    s += r'\node[anchor=south,inner sep=2pt] at (%.2f,%.2f) {%s};' % ((cx0 + cx1) / 2, cy1, t['case'])
    if lamp:
        s += comp((7.6, yL), (7.6, yN), 'Lp')
    else:
        s += comp((7.6, yL), (7.6, yN), 'R')
        s += r'\node[anchor=east,align=center,inner sep=2pt,font=\footnotesize] at (7.25,%.2f) {%s};' % ((yL + yN) / 2, t['el'])
    # 地線
    if earth:
        s += lab(-0.1, yE, t['E'], 'east') + r'\draw[fill=white] (0,%.2f) circle (2pt);' % yE
        if broken_earth:
            s += r'\draw (0.07,%.2f) -- (3.4,%.2f) (3.9,%.2f) -- (6.2,%.2f) -- (6.2,%.2f);' % (yE, yE, yE, yE, cy0)
            s += r'\node[anchor=north,inner sep=3pt] at (3.65,%.2f) {%s};' % (yE, t['broken'])
        else:
            s += r'\draw (0.07,%.2f) -- (6.2,%.2f) -- (6.2,%.2f);' % (yE, yE, cy0)
        s += dot(6.2, cy0)
    if fault:
        y = yL if fault == 'L' else yN
        s += r'\draw[densely dashed,thick] (6.9,%.2f) -- (6.9,%.2f);' % (y, cy0 if fault == 'N' else cy1)
        s += dot(6.9, y)
        s += r'\node[anchor=%s,inner sep=2pt,font=\footnotesize] at (%.2f,%.2f) {%s};' % ('west' if fault == 'L' else 'east', 6.92 if fault == 'L' else 6.85, (y + (cy0 if fault == 'N' else cy1)) / 2, t['fault'])
    if person:
        s += r'\draw (%.2f,1.6) -- (9.4,1.6) to[R] (9.4,-0.25);' % cx1
        s += gnd(9.4, -0.25)
        s += r'\node[anchor=west,inner sep=3pt] at (9.75,0.7) {%s};' % (body_lab or t['body'])
        s += dot(cx1, 1.6)
    for k, (x, y, a) in (pts or {}).items():
        s += dot(x, y) + r'\node[anchor=%s,inner sep=2pt] at (%.2f,%.2f) {%s};' % (a, x, y, k)
    return s + END


def lamps(L, items, fuse=True, pts=None, earth=False):
    """照明電路：L (y=2.6)、N (y=0) 兩線，每盞燈一條直支路。
    items：[(名稱, 開關位置 'L'/'N'/None, 接到 'N' 或 'E')]。"""
    t = LAB[L]
    yL, yN, yE = 2.6, 0.0, -1.1
    n = len(items)
    x0 = 2.6
    dx = 2.2
    xe = x0 + (n - 1) * dx + 0.6
    s = PIC + lab(-0.1, yL, t['L'], 'east') + lab(-0.1, yN, t['N'], 'east')
    s += r'\draw[fill=white] (0,%.2f) circle (2pt) (0,%.2f) circle (2pt);' % (yL, yN)
    if fuse:
        s += comp((0.5, yL), (1.7, yL), 'F') + r'\draw (0.07,%.2f) -- (0.5,%.2f) (1.7,%.2f) -- (%.2f,%.2f);' % (yL, yL, yL, xe - 0.6, yL)
        s += r'\node[anchor=south,inner sep=3pt] at (1.1,%.2f) {%s};' % (yL + 0.3, t['fuse'])
    else:
        s += r'\draw (0.07,%.2f) -- (%.2f,%.2f);' % (yL, xe - 0.6, yL)
    xN = max([x0 + i * dx for i, it in enumerate(items) if it[2] == 'N'] or [x0])
    s += r'\draw (0.07,%.2f) -- (%.2f,%.2f);' % (yN, xN, yN)
    if earth:
        s += lab(-0.1, yE, t['E'], 'east') + r'\draw[fill=white] (0,%.2f) circle (2pt);' % yE
        s += r'\draw (0.07,%.2f) -- (%.2f,%.2f);' % (yE, max(x0 + i * dx for i, it in enumerate(items) if it[2] == 'E'), yE)
    for i, (name, sw, to) in enumerate(items):
        x = x0 + i * dx
        yb = yN if to == 'N' else yE
        ym = (yL + yN) / 2
        s += dot(x, yL) + dot(x, yb) if not (to == 'E' and i == n - 1) else dot(x, yL)
        if to == 'E':
            s += comp((x, yL), (x, ym + 0.55), 'S') + comp((x, ym + 0.55), (x, yN + 0.3), 'Lp')
            s += r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (x, yN + 0.3, x, yE)
            s += r'\node[anchor=east,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x - 0.4, (ym + 0.55 + yN + 0.3) / 2, name)
        elif sw == 'L':
            s += comp((x, yL), (x, ym + 0.2), 'S') + comp((x, ym + 0.2), (x, yb), 'Lp')
            s += r'\node[anchor=east,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x - 0.4, (ym + 0.2 + yb) / 2, name)
        elif sw == 'N':
            s += comp((x, yL), (x, ym - 0.2), 'Lp') + comp((x, ym - 0.2), (x, yb), 'S')
            s += r'\node[anchor=east,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x - 0.4, (yL + ym - 0.2) / 2, name)
        else:
            s += comp((x, yL), (x, yb), 'Lp')
            s += r'\node[anchor=east,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x - 0.4, (yL + yb) / 2, name)
    for k, (x, y, a) in (pts or {}).items():
        s += dot(x, y) + r'\node[anchor=%s,inner sep=2pt] at (%.2f,%.2f) {%s};' % (a, x, y, k)
    return s + END


def ring(L, socks, lens=None, load=None, arrows=False, seg=None):
    """環形電路示意圖：總掣箱在左，電纜由總掣箱出發繞一圈回到總掣箱。socks：插座標籤（沿上邊）。
    lens：(左段長, 右段長) 文字標在電纜上；load：(插座索引, 電器文字)。"""
    t = LAB[L]
    W, H = 8.0, 2.6
    s = PIC + r'\draw[thick] (-1.6,0.6) rectangle (0,2.0); \node[align=center,font=\footnotesize] at (-0.8,1.3) {%s};' % t['cu']
    s += r'\draw[line width=1.2pt,rounded corners=6pt] (0,1.6) -- (0.8,1.6) -- (0.8,%.2f) -- (%.2f,%.2f) -- (%.2f,-0.4) -- (0.8,-0.4) -- (0.8,1.0) -- (0,1.0);' % (H, W, H, W)
    n = len(socks)
    for i, nm in enumerate(socks):
        x = 0.8 + (W - 0.8) * (i + 1) / (n + 1)
        s += r'\draw[fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x - 0.35, H + 0.05, x + 0.35, H + 0.6)
        s += r'\node at (%.2f,%.2f) {%s};' % (x, H + 0.33, nm)
        if load and load[0] == i:
            s += r'\draw (%.2f,%.2f) -- (%.2f,%.2f); \node[anchor=south,inner sep=2pt,align=center] at (%.2f,%.2f) {%s};' % (x, H + 0.6, x, H + 1.0, x, H + 1.0, load[1])
            if arrows:
                s += r'\draw[-{Stealth[length=2.2mm]},thick] (%.2f,%.2f) -- (%.2f,%.2f); \node[anchor=north,inner sep=2pt] at (%.2f,%.2f) {$I_1$};' % (x - 1.6, H - 0.25, x - 0.8, H - 0.25, x - 1.2, H - 0.3)
                s += r'\draw[-{Stealth[length=2.2mm]},thick] (%.2f,%.2f) -- (%.2f,%.2f); \node[anchor=north,inner sep=2pt] at (%.2f,%.2f) {$I_2$};' % (x + 1.6, H - 0.25, x + 0.8, H - 0.25, x + 1.2, H - 0.3)
    if lens:
        s += r'\node[anchor=north,inner sep=3pt] at (%.2f,-0.4) {%s};' % ((W + 0.8) / 2, lens)
    if seg:
        s += r'\node[align=center,font=\footnotesize] at (%.2f,%.2f) {%s};' % (seg[0], H - 0.75, seg[1])
        s += r'\node[align=center,font=\footnotesize] at (%.2f,%.2f) {%s};' % (seg[2], -0.4 + 0.75, seg[3])
    return s + END


def socket(L, labels=('X', 'Y', 'Z')):
    """插座正面：上方 X（地線），左下 Y（中線），右下 Z（火線），右上開關。"""
    s = PIC + r'\draw[thick,rounded corners=6pt] (0,0) rectangle (4.2,4.2);'
    s += r'\draw[fill=black] (1.92,2.55) rectangle (2.28,3.35);'
    s += r'\draw[fill=black] (0.85,1.15) rectangle (1.65,1.5);'
    s += r'\draw[fill=black] (2.55,1.15) rectangle (3.35,1.5);'
    s += r'\node[anchor=west,inner sep=3pt] at (2.3,3.0) {%s};' % labels[0]
    s += r'\node[anchor=north,inner sep=3pt] at (1.25,1.15) {%s};' % labels[1]
    s += r'\node[anchor=north,inner sep=3pt] at (2.95,1.15) {%s};' % labels[2]
    s += r'\draw (3.25,3.05) rectangle (3.75,3.85); \draw[fill=gray!40] (3.3,3.45) rectangle (3.7,3.8);'
    s += r'\node[anchor=north,font=\footnotesize,inner sep=2pt] at (3.5,3.05) {%s};' % LAB[L]['sw']
    return s + END


def series_lamps(L):
    """錯誤接法：開關、燈 A、燈 B 串聯接在 L 與 N 之間。"""
    t = LAB[L]
    yL, yN = 2.0, 0.0
    s = PIC + lab(-0.1, yL, t['L'], 'east') + lab(-0.1, yN, t['N'], 'east')
    s += r'\draw[fill=white] (0,%.2f) circle (2pt) (0,%.2f) circle (2pt);' % (yL, yN)
    s += r'\draw (0.07,%.2f) -- (0.8,%.2f);' % (yL, yL) + comp((0.8, yL), (2.2, yL), 'S')
    s += r'\node[anchor=south,inner sep=3pt] at (1.5,%.2f) {%s};' % (yL + 0.3, t['sw'])
    s += r'\draw (2.2,%.2f) -- (2.6,%.2f);' % (yL, yL) + comp((2.6, yL), (4.0, yL), 'Lp') + r'\draw (4.0,%.2f) -- (4.6,%.2f);' % (yL, yL)
    s += comp((4.6, yL), (6.0, yL), 'Lp') + r'\draw (6.0,%.2f) -- (6.6,%.2f) -- (6.6,%.2f) -- (0.07,%.2f);' % (yL, yL, yN, yN)
    s += r'\node[anchor=south,inner sep=3pt] at (3.3,%.2f) {A};' % (yL + 0.45) + r'\node[anchor=south,inner sep=3pt] at (5.3,%.2f) {B};' % (yL + 0.45)
    return s + END


def table(rows, hw=2.6, cw=1.3, rh=0.62):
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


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
    Q.append(d)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def stmc(diff, zh, en, s_zh, s_en, ans, wrong, letter, why_zh, why_en, **kw):
    """判斷題：s_zh/s_en 為三句陳述。"""
    zh = zh + r'\\' + r'\\'.join('(%d) %s' % (i + 1, x) for i, x in enumerate(s_zh))
    en = en + r'\\' + r'\\'.join('(%d) %s' % (i + 1, x) for i, x in enumerate(s_en))
    return mc(diff, zh, en, st(ans), [st(w) for w in wrong], letter, why_zh, why_en, **kw)


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


# =====================================================================
# 家居接線 MC（33 題）
# =====================================================================
T = 'wiring'
C = {'br': ('棕色', 'brown'), 'bl': ('藍色', 'blue'), 'gy': ('黃綠色條紋', 'green and yellow stripes'),
     'rd': ('紅色', 'red'), 'bk': ('黑色', 'black')}

mc(1, r'在香港，三腳插頭內火線的絕緣層是甚麼顏色？',
   r'In Hong Kong, what is the colour of the insulation of the live wire in a three-pin plug?',
   C['br'], [C['bl'], C['gy'], C['rd']], 'A',
   r'火線用棕色，中線用藍色，地線用黃綠色條紋。紅色是舊式火線顏色，現時已不使用。',
   r'Live is brown, neutral is blue and earth is green and yellow stripes. Red is the old colour code for live and is no longer used.')

mc(1, r'三腳插頭內，絕緣層為藍色的電線是',
   r'In a three-pin plug, the wire with blue insulation is the',
   ('中線', 'neutral wire'), [('火線', 'live wire'), ('地線', 'earth wire'), ('保險絲的連接線', 'wire joined to the fuse')], 'B',
   r'藍色是中線。火線（棕色）才連接保險絲；地線是黃綠色條紋。',
   r'Blue is the neutral wire. The live wire (brown) is the one joined to the fuse; the earth wire is green and yellow.')

mc(1, r'圖示一個三腳插頭的內部（已拆去面蓋）。X、Y、Z 是三個端子。哪一條電線應接到端子 X？',
   r'The figure shows the inside of a three-pin plug with its cover removed. X, Y and Z are the three terminals. Which wire should be connected to terminal X?',
   ('黃綠色條紋的地線', 'the green and yellow earth wire'),
   [('棕色的火線', 'the brown live wire'), ('藍色的中線', 'the blue neutral wire'), ('任何一條電線都可以', 'any one of the three wires')], 'C',
   r'X 是上方中間最長的插腳，即地線插腳，應接黃綠色地線。Z 旁有保險絲，接棕色火線；Y 接藍色中線。',
   r'X is the top, longest pin, i.e. the earth pin, so it takes the green and yellow earth wire. Z (next to the fuse) takes the brown live wire and Y takes the blue neutral wire.',
   **figs(plug))

mc(1, r'圖示一個三腳插頭的內部（已拆去面蓋）。X、Y、Z 是三個端子。以下哪一項正確描述連接保險絲的端子及應接到該端子的電線顏色？',
   r'The figure shows the inside of a three-pin plug with its cover removed. X, Y and Z are the three terminals. Which of the following correctly gives the terminal connected to the fuse and the colour of the wire that should be connected to it?',
   ('Z，棕色', 'Z, brown'), [('Y，藍色', 'Y, blue'), ('Z，藍色', 'Z, blue'), ('X，棕色', 'X, brown')], 'D',
   r'保險絲在 Z 的插腳上，保險絲必須裝在火線上，所以 Z 接棕色火線。',
   r'The fuse sits on the pin of Z. A fuse must be in the live wire, so Z takes the brown live wire.',
   **figs(plug))

mc(1, r'以下哪一項最能描述家居電路中中線的作用？',
   r'Which of the following best describes the function of the neutral wire in a household circuit?',
   ('為電流提供返回電源的通路，它的電壓相對於大地約為 0 V', 'It provides the return path for the current back to the supply, and its voltage relative to earth is about 0 V'),
   [('把電器的金屬外殼連接到大地', 'It connects the metal casing of an appliance to the earth'),
    ('在電流過大時熔斷，切斷電路', 'It melts and breaks the circuit when the current is too large'),
    ('提供 220 V 的交流電壓', 'It provides the 220 V a.c. voltage')], 'A',
   r'中線與火線一起組成完整電路，讓電流返回電源；中線在變電站接地，所以相對於大地約為 0 V。連接外殼的是地線；熔斷的是保險絲；電壓高的是火線。',
   r'The neutral wire completes the circuit with the live wire so the current returns to the supply. It is earthed at the substation, so it is at about 0 V relative to earth. The earth wire connects the casing, the fuse melts, and the live wire is the one at high voltage.')

mc(1, r'電燈的開關必須裝在火線上。主要原因是',
   r'The switch of a lamp must be installed in the live wire. The main reason is that',
   ('開關斷開時，燈與高電壓的火線隔開，觸摸燈座也不會觸電', 'when the switch is off, the lamp is cut off from the high-voltage live wire, so touching the lamp holder will not cause an electric shock'),
   [('開關裝在火線上時燈會較光', 'the lamp is brighter when the switch is in the live wire'),
    ('開關裝在中線上時燈不能亮起', 'the lamp cannot light up if the switch is in the neutral wire'),
    ('這樣可以減少電路的總電阻', 'this reduces the total resistance of the circuit')], 'B',
   r'開關在火線上，斷開時燈的兩端都不再連接火線，較安全。開關在中線上燈仍能正常開關，亮度亦相同，所以其餘選項錯誤。',
   r'With the switch in the live wire, neither terminal of the lamp is connected to the live wire when the switch is off, which is safe. A switch in the neutral wire still turns the lamp on and off with the same brightness, so the other options are wrong.')

mc(1, r'三腳插頭內裝有電線夾，緊緊夾着電線的外層絕緣套。電線夾的主要作用是',
   r'A three-pin plug has a cord grip that clamps the outer sheath of the cable. The main function of the cord grip is to',
   ('拉扯電線時，防止電線從端子上脫出', 'prevent the wires from being pulled out of the terminals when the cable is pulled'),
   [('令地線接觸大地', 'connect the earth wire to the ground'),
    ('在電流過大時切斷電路', 'break the circuit when the current is too large'),
    ('減少電線的電阻', 'reduce the resistance of the wires')], 'C',
   r'電線夾承受拉力，使電線不會從端子鬆脫，避免火線鬆脫後碰到其他部分。它與接地、保險絲及電阻無關。',
   r'The cord grip takes the pulling force so that the wires are not pulled off the terminals; a loose live wire could touch other parts. It has nothing to do with earthing, fuses or resistance.')

mc(1, r'以下哪一項最能描述家居電路中地線的作用？',
   r'Which of the following best describes the function of the earth wire in a household circuit?',
   ('把電器的金屬外殼連接到大地，只在漏電時才有電流', 'It connects the metal casing of an appliance to the earth and carries a current only when there is a fault'),
   [('電器正常運作時，讓電流返回電源', 'It carries the current back to the supply when the appliance works normally'),
    ('提供 220 V 的交流電壓', 'It provides the 220 V a.c. voltage'),
    ('令保險絲在正常運作時也有電流通過', 'It lets a current flow through the fuse during normal operation')], 'D',
   r'地線接金屬外殼，正常運作時沒有電流；只有火線碰到外殼時，才有大電流經地線流到大地。返回電源的是中線。',
   r'The earth wire is joined to the metal casing. It carries no current normally; only when the live wire touches the casing does a large current flow through it to earth. The return path is the neutral wire.')

mc(1, r'香港家居供電的電壓（方均根值）及頻率是',
   r'The voltage (r.m.s. value) and frequency of the household supply in Hong Kong are',
   ('220 V，50 Hz', '220 V, 50 Hz'), [('220 V，60 Hz', '220 V, 60 Hz'), ('311 V，50 Hz', '311 V, 50 Hz'), ('110 V，50 Hz', '110 V, 50 Hz')], 'A',
   r'香港市電為 220 V、50 Hz 交流電。311 V 是峰值，不是方均根值；60 Hz 及 110 V 是其他地區的規格。',
   r'The Hong Kong mains is 220 V, 50 Hz a.c. 311 V is the peak value, not the r.m.s. value; 60 Hz and 110 V are used in other places.')

mc(1, r'家居電路中，中線與地線之間的電壓約為',
   r'In a household circuit, the voltage between the neutral wire and the earth wire is about',
   '0 V', ['110 V', '220 V', '311 V'], 'B',
   r'中線在變電站接地，地線亦接大地，兩者之間電壓約為 0 V。220 V 是火線與中線之間的電壓。',
   r'The neutral is earthed at the substation and the earth wire is connected to the ground, so the voltage between them is about 0 V. 220 V is between live and neutral.')

mc(1, r'總掣箱內每一組電路（例如照明電路、插座電路）都有自己的斷路器或保險絲。這樣做的主要好處是',
   r'In a consumer unit, each circuit (e.g. the lighting circuit and the socket circuit) has its own circuit breaker or fuse. The main advantage is that',
   ('某一組電路出現故障時，只有該組電路被切斷，其他電路仍可使用', 'when one circuit has a fault, only that circuit is cut off and the other circuits can still be used'),
   [('每一組電路的電壓都會較高', 'the voltage of each circuit becomes higher'),
    ('可以不用裝地線', 'no earth wire is needed'),
    ('所有電路的總電流會減少', 'the total current of all circuits is reduced')], 'C',
   r'各組電路並聯，各有自己的保護裝置；某一組過載或短路時，只有該組斷電。電壓、地線及總電流都不會因此改變。',
   r'The circuits are in parallel, each with its own protective device, so an overload or short circuit cuts off that circuit only. The voltage, the need for earthing and the total current are not affected.')

# ---- 中 ----
stmc(2, r'一所房屋的各盞電燈互相並聯接到市電。以下哪些是這樣接駁的原因？',
     r'The lamps in a house are connected in parallel to the mains. Which of the following are reasons for this?',
     ['每盞燈都得到 220 V 的電壓。', '每盞燈可以獨立開關。', '加接更多燈時，電路的總電流會減少。'],
     ['Each lamp gets a voltage of 220 V.', 'Each lamp can be switched on and off independently.', 'The total current in the circuit decreases when more lamps are added.'],
     '12', ['1', '23', '123'], 'D',
     r'並聯時每條支路都接在火線與中線之間，得到全部 220 V，亦可各自裝開關。加接燈時總電阻減少，總電流增加，所以 (3) 錯。',
     r'In parallel, each branch is across live and neutral and gets the full 220 V, and each can have its own switch. Adding lamps lowers the total resistance and increases the total current, so (3) is wrong.')

P1 = 2000
I1 = P1 / 220
mc(2, r'一個「220 V, 2000 W」的電水煲接上三腳插頭，正常運作。火線、中線和地線的電流分別約為多少？',
   r'An electric kettle rated "220 V, 2000 W" is connected through a three-pin plug and works normally. What are the currents in the live, neutral and earth wires respectively?',
   ('%s A，%s A，0' % (sf(I1), sf(I1)), '%s A, %s A, 0' % (sf(I1), sf(I1))),
   [('%s A，0，%s A' % (sf(I1), sf(I1)), '%s A, 0, %s A' % (sf(I1), sf(I1))),
    ('%s A，%s A，%s A' % (sf(I1 / 2), sf(I1 / 2), sf(I1 / 2)), '%s A, %s A, %s A' % (sf(I1 / 2), sf(I1 / 2), sf(I1 / 2))),
    ('%s A，%s A，0' % (sf(I1), sf(I1 / 2)), '%s A, %s A, 0' % (sf(I1), sf(I1 / 2)))], 'A',
   r'$I=\dfrac{P}{V}=\dfrac{2000}{220}=%s$ A。同一電流經火線流入、經中線流出；正常時地線沒有電流。' % sf(I1),
   r'$I=\dfrac{P}{V}=\dfrac{2000}{220}=%s$ A. The same current flows in through the live wire and out through the neutral wire; the earth wire carries no current normally.' % sf(I1))

P2 = 3000
I2 = P2 / 220
mc(2, r'圖示一個環形電路。一部 3.0 kW 的電暖爐插在插座 S$_2$ 上，S$_2$ 剛好在環形電纜的中點。市電電壓為 220 V。電纜中 $I_1$ 的大小是多少？',
   r'The figure shows a ring main. A 3.0 kW heater is plugged into socket S$_2$, which is at the mid-point of the ring cable. The mains voltage is 220 V. What is the magnitude of $I_1$ in the cable?',
   U(I2 / 2, 'A'), [U(I2, 'A'), U(I2 / 4, 'A'), U(2 * I2, 'A')], 'B',
   r'總電流 $I=\dfrac{3000}{220}=%s$ A。S$_2$ 在中點，兩邊電纜電阻相同，電流平分：$I_1=%s$ A。%s A 是忘記分流；%s A 是除了兩次。' % (sf(I2), sf(I2 / 2), sf(I2), sf(I2 / 4)),
   r'Total current $I=\dfrac{3000}{220}=%s$ A. S$_2$ is at the mid-point, so the two paths have equal resistance and share the current equally: $I_1=%s$ A. %s A ignores the sharing; %s A halves twice.' % (sf(I2), sf(I2 / 2), sf(I2), sf(I2 / 4)),
   **figs(ring, ['S$_1$', 'S$_2$', 'S$_3$'], load=(1, '3.0 kW'), arrows=True))

stmc(2, r'以下有關環形電路的陳述，哪些正確？',
     r'Which of the following statements about a ring main are correct?',
     ['電流可經兩條路徑流到每一個插座。', '與只用一條路徑相比，可以使用較幼的電纜。', '環形電路中的插座互相串聯。'],
     ['Current can reach each socket through two paths.', 'Thinner cables can be used compared with a single path.', 'The sockets in a ring main are connected in series.'],
     '12', ['1', '13', '23'], 'C',
     r'環形電纜兩端都接到總掣箱，電流分兩路到插座，每段電纜的電流較小，可用較幼電纜。插座是並聯的，所以 (3) 錯。',
     r'Both ends of the ring cable are connected to the consumer unit, so the current reaches a socket through two paths; each part of the cable carries less current, so thinner cables can be used. The sockets are in parallel, so (3) is wrong.')

mc(2, r'圖示一個接線正確的插座正面。X、Y、Z 是三個插孔。插座開關已開啟。用電筆分別接觸三個插孔內的金屬片，電筆的氖燈會在哪個插孔亮起？',
   r'The figure shows the front of a correctly wired socket. X, Y and Z are the three holes. The socket switch is on. A test screwdriver is touched on the metal contact inside each hole in turn. In which hole will the neon lamp of the screwdriver light up?',
   ('只有 Z', 'Z only'), [('只有 X', 'X only'), ('只有 Y', 'Y only'), ('Y 和 Z', 'Y and Z')], 'D',
   r'X 是地線（上方），Y 是中線（左下），Z 是火線（右下，由正面看）。只有火線相對於大地有高電壓，電流經電筆及人體流到大地，氖燈才亮。中線及地線約為 0 V。',
   r'X is earth (top), Y is neutral (lower left) and Z is live (lower right, seen from the front). Only the live wire is at a high voltage relative to earth, so current flows through the screwdriver and the body to earth and the neon lamp lights. Neutral and earth are at about 0 V.',
   **figs(socket))

mc(2, r'把三腳插頭接線時，地線通常留得比火線及中線稍長（較鬆）。這樣做的主要原因是',
   r'When wiring a three-pin plug, the earth wire is usually left slightly longer (slacker) than the live and neutral wires. The main reason is that',
   ('若電線被大力拉扯，地線會最後才脫出，外殼仍保持接地', 'if the cable is pulled hard, the earth wire is the last to come off, so the casing remains earthed'),
   [('地線的電流最大，需要較長的電線散熱', 'the earth wire carries the largest current and needs a longer wire to lose heat'),
    ('較長的地線電阻較大，可限制漏電電流', 'a longer earth wire has a larger resistance and limits the fault current'),
    ('這樣可令保險絲較快熔斷', 'this makes the fuse melt faster')], 'A',
   r'電線被拉扯時，較緊的火線和中線會先脫出，地線最後脫出，避免外殼在仍有電時失去接地。正常時地線沒有電流；地線電阻應盡量小。',
   r'When the cable is pulled, the tighter live and neutral wires come off first and the earth wire last, so the casing does not lose its earth connection while it may still be live. The earth wire normally carries no current, and its resistance should be as small as possible.')

mc(2, r'浴室的電燈通常用拉線開關，而不是裝在牆上的按鈕開關。主要原因是',
   r'Lamps in bathrooms usually use pull-cord switches instead of wall switches. The main reason is that',
   ('人的手或身體可能是濕的，濕的皮膚電阻較小，觸電時電流較大；拉線是絕緣體', 'a person’s hands or body may be wet; wet skin has a lower resistance, so the current is larger in a shock, while the pull cord is an insulator'),
   [('拉線開關可以令電燈較光', 'a pull-cord switch makes the lamp brighter'),
    ('拉線開關裝在中線上較安全', 'a pull-cord switch is safer because it is in the neutral wire'),
    ('浴室的電壓比其他房間高', 'the voltage in a bathroom is higher than in other rooms')], 'B',
   r'濕手的電阻小，若接觸到開關內帶電部分，流經人體的電流會很大。拉線由絕緣材料造成，開關本身裝在天花，手不會碰到帶電部分。開關仍須裝在火線上；浴室電壓同樣是 220 V。',
   r'Wet skin has a low resistance, so a large current would flow through the body if it touched a live part of the switch. The insulating cord keeps the hand away from the switch on the ceiling. The switch must still be in the live wire, and the voltage is still 220 V.')

mc(2, r'更換燈泡前，電工會先關掉總掣箱內該照明電路的斷路器，而不只是關掉牆上的電燈開關。主要原因是',
   r'Before replacing a light bulb, an electrician switches off the circuit breaker of the lighting circuit in the consumer unit instead of only switching off the wall switch. The main reason is that',
   ('牆上的開關可能錯誤地裝在中線上，關掉後燈座仍連接火線', 'the wall switch may have been wrongly installed in the neutral wire, so the lamp holder may still be connected to the live wire'),
   [('關掉斷路器可以令燈泡冷卻得較快', 'switching off the breaker makes the bulb cool down faster'),
    ('牆上的開關斷開時，電路的電流反而增加', 'the current in the circuit increases when the wall switch is off'),
    ('關掉斷路器後，地線會斷開', 'switching off the breaker disconnects the earth wire')], 'C',
   r'若開關錯接在中線上，開關斷開時燈座仍經燈絲連接火線，觸摸會觸電。關掉該電路的斷路器才能確保電路與火線隔開。',
   r'If the switch is wrongly installed in the neutral wire, the lamp holder is still connected to the live wire through the filament when the switch is off, and touching it could cause a shock. Switching off the breaker makes sure the circuit is cut off from the live wire.')

stmc(2, r'一盞燈的電線內，火線與中線因絕緣層損壞而直接接觸（短路）。以下哪些陳述正確？',
     r'Inside the cable of a lamp, the live and neutral wires touch each other directly because the insulation is damaged (a short circuit). Which of the following statements are correct?',
     ['電路中有很大的電流。', '火線上的保險絲會熔斷。', '短路電流經地線流到大地。'],
     ['A very large current flows in the circuit.', 'The fuse in the live wire will blow.', 'The short-circuit current flows to earth through the earth wire.'],
     '12', ['1', '13', '123'], 'D',
     r'火線與中線直接接觸，電路電阻極小，電流極大，保險絲熔斷。電流由火線直接流到中線，不經地線，所以 (3) 錯。',
     r'With live touching neutral, the resistance is very small, so the current is very large and the fuse blows. The current goes straight from live to neutral, not through the earth wire, so (3) is wrong.')

mc(2, r'電熱水爐的電路所用的電纜比照明電路的電纜粗。主要原因是',
   r'The cable used for the water-heater circuit is thicker than that used for the lighting circuit. The main reason is that',
   ('電熱水爐的電流較大，較粗的電纜電阻較小，產生的熱較少', 'the water heater draws a larger current; a thicker cable has a smaller resistance and produces less heat'),
   [('電熱水爐的電壓較高', 'the water heater uses a higher voltage'),
    ('較粗的電纜可令保險絲較易熔斷', 'a thicker cable makes the fuse blow more easily'),
    ('較粗的電纜可代替地線', 'a thicker cable can replace the earth wire')], 'A',
   r'電熱水爐功率大，電流大；電纜產生熱的功率 $P=I^2R$，粗電纜電阻小，可避免電纜過熱。電壓同樣是 220 V。',
   r'A water heater has a high power and draws a large current. The heating power in the cable is $P=I^2R$; a thick cable has a small resistance, so the cable does not overheat. The voltage is still 220 V.')

stmc(2, r'一盞檯燈正常運作。以下哪些電線有電流通過？',
     r'A table lamp is working normally. Which of the following wires carry a current?',
     ['火線', '中線', '地線'], ['the live wire', 'the neutral wire', 'the earth wire'],
     '12', ['1', '2', '123'], 'B',
     r'電流經火線流入燈、經中線流回電源。正常運作時地線沒有電流。',
     r'Current flows into the lamp through the live wire and back through the neutral wire. The earth wire carries no current in normal operation.')

mc(2, r'新式三腳插頭的火線及中線插腳近插頭底部的一段包有絕緣套。這樣設計的主要作用是',
   r'In a modern three-pin plug, the parts of the live and neutral pins nearest to the plug body are covered with insulating sleeves. The main purpose is to',
   ('插頭只插入一半時，手指碰到外露的插腳也不會觸電', 'prevent an electric shock if a finger touches the exposed pins when the plug is only half inserted'),
   [('令插腳的電阻增加，減少電流', 'increase the resistance of the pins and reduce the current'),
    ('令插頭可以插入任何插座', 'let the plug fit into any socket'),
    ('代替保險絲保護電器', 'replace the fuse in protecting the appliance')], 'C',
   r'插頭半插時，插腳已接觸插座內的金屬片而帶電；外露的部分包了絕緣套，手指碰到也不會觸電。絕緣套不影響電流，也不能代替保險絲。',
   r'When the plug is half inserted, the pins already touch the contacts and are live; the exposed parts are sleeved, so touching them gives no shock. The sleeves do not affect the current and cannot replace the fuse.')

mc(2, r'圖示一個照明電路，燈 A、B、C 的接法不同。哪一盞燈的接法正確而且安全？',
   r'The figure shows a lighting circuit in which lamps A, B and C are connected in different ways. Which lamp is connected correctly and safely?',
   ('只有 A', 'A only'), [('只有 B', 'B only'), ('只有 A 和 B', 'A and B only'), ('只有 A 和 C', 'A and C only')], 'D',
   r'A：開關在火線一邊，燈接到中線，正確。B：開關在中線一邊，開關斷開時燈仍連接火線，不安全。C：燈接到地線，地線在正常時不應有電流，錯誤。',
   r'A: the switch is on the live side and the lamp returns to neutral, which is correct. B: the switch is on the neutral side, so the lamp is still connected to live when switched off, which is unsafe. C: the lamp returns through the earth wire, which should carry no current normally, so it is wrong.',
   **figs(lamps, [('A', 'L', 'N'), ('B', 'N', 'N'), ('C', 'L', 'E')], earth=True))

mc(2, r'圖示一盞燈的電路，開關錯誤地裝在中線一邊。開關斷開時，有人分別觸摸 X、Y、Z 三點（人站在地上）。觸摸哪些點會觸電？',
   r'The figure shows the circuit of a lamp in which the switch is wrongly installed on the neutral side. With the switch open, a person standing on the ground touches points X, Y and Z in turn. Touching which point(s) would cause an electric shock?',
   ('只有 X 和 Y', 'X and Y only'), [('只有 X', 'X only'), ('只有 Z', 'Z only'), ('X、Y 和 Z', 'X, Y and Z')], 'A',
   r'開關斷開，電路沒有電流，燈絲兩端沒有電壓降，所以 X 和 Y 都與火線同電壓，觸摸會有電流經人體流到大地。Z 在開關之後連接中線，約 0 V。',
   r'With the switch open there is no current, so there is no voltage drop across the filament; X and Y are both at the voltage of the live wire, and touching them sends a current through the body to earth. Z is beyond the switch and is joined to neutral, at about 0 V.',
   **figs(lamps, [('', 'N', 'N')], pts={'X': (2.6, 2.6, 'south west'), 'Y': (2.6, 1.1, 'west'), 'Z': (2.6, 0.0, 'north west')}))

mc(2, r'有人測試一個插座時發現：插座開關開啟後，電筆在中線插孔也會亮起，但在火線插孔不亮。以下哪一項最可能是原因？',
   r'When testing a socket, a person finds that with the socket switch on, a test screwdriver lights up at the neutral hole but not at the live hole. Which of the following is the most likely reason?',
   ('插座的火線與中線接反了', 'the live and neutral wires of the socket are reversed'),
   [('插座的地線斷了', 'the earth wire of the socket is broken'),
    ('插座的保險絲熔斷了', 'the fuse of the socket circuit has blown'),
    ('電筆內的電阻太大', 'the resistor in the screwdriver is too large')], 'B',
   r'電筆只在接觸火線時亮。標示為中線的插孔亮、火線插孔不亮，表示兩條線接反。若保險絲熔斷，兩個插孔都不亮；地線斷開不影響此結果。',
   r'The screwdriver lights only on the live wire. The "neutral" hole lights and the "live" hole does not, so the two wires are reversed. If the fuse had blown, neither hole would light; a broken earth wire would not cause this.')

# ---- 難 ----
la, lb = 12.0, 28.0
I3 = 2200 / 220
Ia = I3 * lb / (la + lb)
mc(3, r'一個環形電路的電纜總長 40 m。一部 2200 W 的電器插在一個插座上，該插座經較短的一段電纜距總掣箱 12 m，經另一段距總掣箱 28 m。電纜的電阻與長度成正比，市電電壓為 220 V。較短那段電纜中的電流是多少？',
   r'The cable of a ring main is 40 m long in total. A 2200 W appliance is plugged into a socket which is 12 m from the consumer unit along the shorter part of the cable and 28 m along the other part. The resistance of the cable is proportional to its length and the mains voltage is 220 V. What is the current in the shorter part of the cable?',
   U(Ia, 'A', 2), [U(I3 - Ia, 'A', 2), U(I3 / 2, 'A', 2), U(I3, 'A', 2)], 'C',
   r'總電流 $I=\dfrac{2200}{220}=%s$ A。兩段電纜並聯，電流與電阻成反比：$I_\text{短}=%s\times\dfrac{28}{12+28}=%s$ A。%s A 是比例倒轉；%s A 是當作平分。' % (sf(I3, 2), sf(I3, 2), sf(Ia, 2), sf(I3 - Ia, 2), sf(I3 / 2, 2)),
   r'Total current $I=\dfrac{2200}{220}=%s$ A. The two parts are in parallel and the current is inversely proportional to resistance: $I_\text{short}=%s\times\dfrac{28}{12+28}=%s$ A. %s A inverts the ratio; %s A assumes equal sharing.' % (sf(I3, 2), sf(I3, 2), sf(Ia, 2), sf(I3 - Ia, 2), sf(I3 / 2, 2)))

stmc(3, r'圖示一個三腳插頭的接線，其中棕色和藍色電線接反了。電器內的開關裝在電器的棕色電線上。把插頭插入接線正確的插座，以下哪些陳述正確？',
     r'The figure shows the wiring of a three-pin plug in which the brown and blue wires are reversed. The switch inside the appliance is on the brown wire of the appliance. The plug is put into a correctly wired socket. Which of the following statements are correct?',
     ['電器開啟後能正常運作。', '保險絲現在裝在中線上。', '電器的開關斷開後，電器內部分電路仍連接火線。'],
     ['The appliance works normally when switched on.', 'The fuse is now in the neutral wire.', 'When the switch of the appliance is off, part of the appliance’s circuit is still connected to the live wire.'],
     '13', ['1', '12', '23'], 'D',
     r'交流電路中兩線接反，電器仍能運作。保險絲在 Z 的插腳上，Z 插入插座的火線，所以保險絲仍在火線上，(2) 錯。但電器的開關現在在中線一邊，斷開後發熱元件仍經藍色電線連接火線，(3) 對。',
     r'With the two wires reversed, the a.c. appliance still works. The fuse is on the pin of Z, which goes into the live contact, so the fuse is still in the live line: (2) is wrong. But the appliance’s switch is now on the neutral side, so when it is off the element is still connected to live through the blue wire: (3) is correct.',
     **figs(plug, wires={'X': 'gy', 'Y': 'brown', 'Z': 'blue'}))

mc(3, r'圖示一個三腳插頭的接線。電器的金屬外殼連接黃綠色電線，發熱元件接在棕色和藍色電線之間。把插頭插入接線正確的插座並開啟電器，以下哪一項最能描述結果？',
   r'The figure shows the wiring of a three-pin plug. The metal casing of the appliance is joined to the green/yellow wire, and the heating element is connected between the brown and blue wires. The plug is put into a correctly wired socket and the appliance is switched on. Which of the following best describes the result?',
   ('電器不能運作，而且金屬外殼帶有火線的高電壓', 'the appliance does not work and the metal casing is at the high voltage of the live wire'),
   [('電器正常運作，而且十分安全', 'the appliance works normally and is completely safe'),
    ('電器正常運作，但保險絲在中線上', 'the appliance works normally but the fuse is in the neutral wire'),
    ('電器不能運作，但外殼仍然接地', 'the appliance does not work but the casing is still earthed')], 'A',
   r'黃綠色電線接到 Z（火線及保險絲），所以金屬外殼直接連接火線，觸摸會觸電。棕色電線接到地線端子 X，發熱元件接在地線與中線之間，兩者都約 0 V，沒有電流，電器不能運作。',
   r'The green/yellow wire goes to Z (live, with the fuse), so the metal casing is connected directly to the live wire and touching it gives a shock. The brown wire goes to the earth terminal X, so the element is between earth and neutral, both at about 0 V; no current flows and the appliance does not work.',
   **figs(plug, wires={'X': 'brown', 'Y': 'blue', 'Z': 'gy'}))

mc(3, r'圖示一盞燈的電路。開關 S 閉合後燈不亮。用電筆測試燈的兩個接線端 P 和 Q，氖燈在 P 和 Q 都亮起。以下哪一項最可能是原因？',
   r'The figure shows the circuit of a lamp. When switch S is closed, the lamp does not light. A test screwdriver is touched on the two terminals P and Q of the lamp, and the neon lamp lights up at both P and Q. Which of the following is the most likely reason?',
   ('燈與電源之間的中線斷了', 'the neutral wire between the lamp and the supply is broken'),
   [('保險絲熔斷了', 'the fuse has blown'),
    ('燈絲斷了', 'the filament of the lamp is broken'),
    ('開關 S 損壞，不能接通', 'switch S is faulty and does not make contact')], 'B',
   r'P、Q 都亮，表示兩點都連接火線而沒有電流（燈絲兩端無電壓降），所以斷路在 Q 之後的中線上。若保險絲熔斷或開關損壞，P、Q 都不亮；若燈絲斷了，P 亮而 Q 不亮。',
   r'Both P and Q light up, so both are connected to live and no current flows (no voltage drop across the filament); the break must be in the neutral wire beyond Q. A blown fuse or faulty switch would make neither light; a broken filament would make P light but not Q.',
   **figs(lamps, [('', 'L', 'N')], pts={'P': (2.6, 1.5, 'west'), 'Q': (2.6, 0.0, 'north west')}))

stmc(3, r'圖示一盞燈的電路。開關 S 閉合後燈不亮。用電筆測試燈的兩個接線端 P 和 Q，氖燈在 P 亮起，在 Q 不亮。以下哪些故障與觀察結果相符？',
     r'The figure shows the circuit of a lamp. When switch S is closed, the lamp does not light. A test screwdriver is touched on the two terminals P and Q of the lamp; the neon lamp lights up at P but not at Q. Which of the following faults agree with the observation?',
     ['燈絲斷了。', '燈與電源之間的中線斷了。', '保險絲熔斷了。'],
     ['The filament is broken.', 'The neutral wire between the lamp and the supply is broken.', 'The fuse has blown.'],
     '1', ['2', '3', '12'], 'A',
     r'P 亮：P 仍連接火線，所以保險絲及開關正常，(3) 錯。Q 不亮：Q 經中線連接電源，約 0 V；若中線斷了 Q 會經燈絲連接火線而亮，(2) 錯。所以是燈絲斷了。',
     r'P lights: P is still connected to live, so the fuse and switch are fine and (3) is wrong. Q does not light: Q is joined to the supply through the neutral at about 0 V; if the neutral were broken Q would be live through the filament and would light, so (2) is wrong. The filament is broken.',
     **figs(lamps, [('', 'L', 'N')], pts={'P': (2.6, 1.5, 'west'), 'Q': (2.6, 0.0, 'north west')}))

mc(3, r'圖示一件電器的電路，保險絲錯誤地裝在中線上，開關裝在火線上，金屬外殼已接地。若火線在電器內碰到金屬外殼（圖中虛線），以下哪一項正確？',
   r'The figure shows the circuit of an appliance in which the fuse is wrongly installed in the neutral wire and the switch is in the live wire. The metal casing is earthed. If the live wire touches the metal casing inside the appliance (dashed line), which of the following is correct?',
   ('大電流經地線流到大地，但保險絲不會熔斷，火線一直接通', 'a large current flows to earth through the earth wire, but the fuse does not blow and the live wire stays connected'),
   [('大電流經地線流到大地，保險絲熔斷，電路被切斷', 'a large current flows to earth through the earth wire, the fuse blows and the circuit is cut off'),
    ('沒有電流經地線流過，因為保險絲在中線上', 'no current flows through the earth wire because the fuse is in the neutral wire'),
    ('外殼帶電，但電路中沒有電流', 'the casing becomes live but no current flows in the circuit')], 'C',
   r'故障電流由火線經外殼及地線流到大地，不經過中線，所以中線上的保險絲沒有大電流通過，不會熔斷，火線持續連接，地線可能過熱。因此保險絲必須裝在火線上。',
   r'The fault current flows from live through the casing and the earth wire to the ground. It does not pass through the neutral wire, so the fuse in the neutral does not blow; the live wire stays connected and the earth wire may overheat. This is why the fuse must be in the live wire.',
   **figs(appliance, fuse='N', switch='L', fault='L'))

r_c = 0.20
Pd = 2200.0
Rh = 220 ** 2 / Pd
Ih = 220 / (Rh + 2 * r_c)
Vh = Ih * Rh
mc(3, r'一部電暖爐在 220 V 下的電阻為 %s $\Omega$，經一條拖板電線接到 220 V 市電。拖板電線內火線和中線的電阻各為 0.20 $\Omega$。假設電暖爐的電阻不變，電暖爐兩端的電壓是多少？' % sf(Rh, 2),
   r'A heater has a resistance of %s $\Omega$ at 220 V. It is connected to the 220 V mains through an extension cable. The live and neutral wires of the cable each have a resistance of 0.20 $\Omega$. Assuming the resistance of the heater is constant, what is the voltage across the heater?' % sf(Rh, 2),
   U(Vh, 'V'), [U(220, 'V'), U(220 * Rh / (Rh + r_c), 'V'), U(220 - 2 * 220 / Rh * r_c * 2, 'V')], 'D',
   r'總電阻 $=%s+0.20+0.20=%s\ \Omega$，$I=\dfrac{220}{%s}=%s$ A，$V=IR=%s\times%s=%s$ V。只計一條電線得 %s V；忽略電線電阻得 220 V。' % (sf(Rh, 2), sf(Rh + 2 * r_c, 3), sf(Rh + 2 * r_c, 3), sf(Ih, 3), sf(Ih, 3), sf(Rh, 2), sf(Vh), sf(220 * Rh / (Rh + r_c))),
   r'Total resistance $=%s+0.20+0.20=%s\ \Omega$, $I=\dfrac{220}{%s}=%s$ A, $V=IR=%s\times%s=%s$ V. Counting only one wire gives %s V; ignoring the cable gives 220 V.' % (sf(Rh, 2), sf(Rh + 2 * r_c, 3), sf(Rh + 2 * r_c, 3), sf(Ih, 3), sf(Ih, 3), sf(Rh, 2), sf(Vh), sf(220 * Rh / (Rh + r_c))))

# =====================================================================
# 家居接線 SQ（20 題）
# =====================================================================
T = 'wiring'

sq(1, r'圖示一個三腳插頭的內部（已拆去面蓋）。X、Y、Z 是三個端子。',
   r'The figure shows the inside of a three-pin plug with its cover removed. X, Y and Z are the three terminals.',
   [P(3, 3, r'寫出應接到 X、Y、Z 的電線的名稱及顏色。', r'State the name and colour of the wire that should be connected to each of X, Y and Z.',
      r'X：地線，黃綠色 \quad 1\\Y：中線，藍色 \quad 1\\Z：火線，棕色 \quad 1',
      r'X: earth wire, green and yellow \quad 1\\Y: neutral wire, blue \quad 1\\Z: live wire, brown \quad 1', '1+1+1'),
    P(1, 2, r'為甚麼保險絲連接端子 Z？', r'Why is the fuse connected to terminal Z?',
      r'Z 接火線；保險絲熔斷時可把電器與高電壓的火線隔開。 \quad 1',
      r'Z is the live terminal; when the fuse blows, the appliance is cut off from the high-voltage live wire. \quad 1', '1'),
    P(1, 2, r'插頭內的電線夾有甚麼作用？', r'What is the function of the cord grip in the plug?',
      r'夾緊電線外層，拉扯電線時電線不會從端子脫出。 \quad 1',
      r'It clamps the outer sheath so the wires are not pulled off the terminals when the cable is pulled. \quad 1', '1')],
   **figs(plug))

sq(2, r'圖示一名學生為一個電暖爐的插頭接線。電暖爐的開關裝在電暖爐的棕色電線上。',
   r'The figure shows how a student wired the plug of a heater. The switch of the heater is on the brown wire of the heater.',
   [P(1, 2, r'指出接線的錯誤。', r'Point out the mistake in the wiring.',
      r'棕色（火線）與藍色（中線）電線接反了：棕色接到 Y，藍色接到 Z。 \quad 1',
      r'The brown (live) and blue (neutral) wires are reversed: brown goes to Y and blue goes to Z. \quad 1', '1'),
    P(1, 2, r'把插頭插入接線正確的插座，電暖爐開啟後能否運作？解釋你的答案。', r'When the plug is put into a correctly wired socket, will the heater work when switched on? Explain your answer.',
      r'能；發熱元件仍接在火線與中線之間，有 220 V 電壓。 \quad 1',
      r'Yes; the element is still connected between live and neutral and has 220 V across it. \quad 1', '1'),
    P(2, 3, r'解釋為何這樣接線在電暖爐的開關斷開後仍有危險。', r'Explain why this wiring is still dangerous after the switch of the heater is turned off.',
      r'電暖爐的開關現在在中線一邊。 \quad 1\\開關斷開後，發熱元件仍經藍色電線連接火線（帶高電壓），觸摸會觸電。 \quad 1',
      r'The heater’s switch is now on the neutral side. \quad 1\\When it is off, the element is still connected to live (at high voltage) through the blue wire, so touching it gives a shock. \quad 1', '1+1')],
   **figs(plug, wires={'X': 'gy', 'Y': 'brown', 'Z': 'blue'}))

sq(2, r'圖示一所房屋照明電路的一部分，燈 A 和 B 各有一個開關。',
   r'The figure shows part of the lighting circuit of a house. Lamps A and B each have a switch.',
   [P(1, 1, r'哪一盞燈的開關裝錯了？', r'Which lamp has its switch installed wrongly?',
      r'B（開關在中線一邊）。 \quad 1', r'B (its switch is on the neutral side). \quad 1', '1'),
    P(2, 3, r'某人關掉該燈的開關後更換燈泡，觸摸燈座的金屬部分。解釋為何他可能觸電。', r'A person switches off that lamp and then changes its bulb, touching the metal part of the lamp holder. Explain why he may get an electric shock.',
      r'開關斷開後，燈座仍連接火線，相對於大地有高電壓。 \quad 1\\電流會經人體流到大地。 \quad 1',
      r'With the switch off, the lamp holder is still connected to the live wire, which is at a high voltage relative to earth. \quad 1\\A current flows through his body to earth. \quad 1', '1+1'),
    P(1, 2, r'應如何改正這個接線？', r'How should the wiring be corrected?',
      r'把 B 的開關改裝在火線與燈之間（火線一邊）。 \quad 1', r'Move the switch of B to the live side, between the live wire and the lamp. \quad 1', '1'),
    P(1, 2, r'兩盞燈互相並聯。寫出這樣接駁的一個好處。', r'The two lamps are connected in parallel. State one advantage of this.',
      r'每盞燈都得到 220 V／可獨立開關／一盞燈壞了另一盞仍亮（任何一項）。 \quad 1',
      r'Each lamp gets 220 V / they can be switched independently / one still works if the other fails (any one). \quad 1', '1')],
   **figs(lamps, [('A', 'L', 'N'), ('B', 'N', 'N')]))

P4 = 2600
I4 = P4 / 220
sq(2, r'圖示一個環形電路，插座 S$_1$、S$_2$、S$_3$ 接在環形電纜上。一部 2.6 kW 的乾衣機插在 S$_2$，S$_2$ 剛好在電纜的中點。市電電壓為 220 V。',
   r'The figure shows a ring main with sockets S$_1$, S$_2$ and S$_3$ on the ring cable. A 2.6 kW tumble dryer is plugged into S$_2$, which is at the mid-point of the cable. The mains voltage is 220 V.',
   [P(2, 2, r'計算乾衣機的電流。', r'Calculate the current drawn by the dryer.',
      r'$I=\dfrac{P}{V}=\dfrac{2600}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I4), r'$I=\dfrac{P}{V}=\dfrac{2600}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I4), '1M+1A'),
    P(1, 2, r'求 $I_1$ 和 $I_2$。', r'Find $I_1$ and $I_2$.',
      r'$I_1=I_2=%s$ A（兩段電阻相同，電流平分） \quad 1A' % sf(I4 / 2), r'$I_1=I_2=%s$ A (equal resistance, so equal sharing) \quad 1A' % sf(I4 / 2), '1A'),
    P(2, 3, r'解釋為何環形電路可以使用較幼的電纜。', r'Explain why thinner cables can be used in a ring main.',
      r'電流經兩條路徑流到插座，每段電纜只帶部分電流。 \quad 1\\電纜產生的熱較少，不易過熱，所以可用較幼（電阻較大）的電纜。 \quad 1',
      r'The current reaches the socket through two paths, so each part of the cable carries only part of the current. \quad 1\\Less heat is produced in the cable, so a thinner cable (with larger resistance) will not overheat. \quad 1', '1+1')],
   **figs(ring, ['S$_1$', 'S$_2$', 'S$_3$'], load=(1, '2.6 kW'), arrows=True))

rpm = 0.012
l1, l2 = 10.0, 30.0
R1, R2 = rpm * l1 * 2, rpm * l2 * 2
I5 = 3300 / 220
I5a = I5 * R2 / (R1 + R2)
I5b = I5 - I5a
Ploss = I5a ** 2 * R1 + I5b ** 2 * R2
sq(3, r'一個環形電路的電纜總長 40 m。一部 3300 W 的電熱水爐插在插座 S 上，沿電纜由總掣箱到 S，一邊長 10 m，另一邊長 30 m。電纜每米的火線和中線各有 0.012 $\Omega$ 的電阻。市電電壓為 220 V。（忽略電纜對電流的影響。）',
   r'The cable of a ring main is 40 m long. A 3300 W water heater is plugged into socket S. Along the cable from the consumer unit to S, one side is 10 m and the other side is 30 m. Each metre of the cable has a resistance of 0.012 $\Omega$ in the live wire and 0.012 $\Omega$ in the neutral wire. The mains voltage is 220 V. (Ignore the effect of the cable on the total current.)',
   [P(2, 2, r'計算電熱水爐的總電流。', r'Calculate the total current drawn by the water heater.',
      r'$I=\dfrac{3300}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I5, 2), r'$I=\dfrac{3300}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I5, 2), '1M+1A'),
    P(2, 3, r'計算 10 m 及 30 m 兩段電纜中的電流。', r'Calculate the current in the 10 m side and in the 30 m side of the cable.',
      r'電流與電阻（長度）成反比：$I_{10}=%s\times\dfrac{30}{40}$ \quad 1M\\$I_{10}=%s$ A，$I_{30}=%s$ A \quad 1A' % (sf(I5, 2), sf(I5a, 3), sf(I5b, 3)),
      r'Current is inversely proportional to resistance (length): $I_{10}=%s\times\dfrac{30}{40}$ \quad 1M\\$I_{10}=%s$ A, $I_{30}=%s$ A \quad 1A' % (sf(I5, 2), sf(I5a, 3), sf(I5b, 3)), '1M+1A'),
    P(2, 3, r'計算電纜中損失的總功率。', r'Calculate the total power lost in the cable.',
      r'$R_{10}=10\times0.012\times2=%s\ \Omega$，$R_{30}=%s\ \Omega$ \quad 1M\\$P=%s^2(%s)+%s^2(%s)=%s$ W \quad 1A' % (sf(R1, 2), sf(R2, 2), sf(I5a, 3), sf(R1, 2), sf(I5b, 3), sf(R2, 2), sf(Ploss, 3)),
      r'$R_{10}=10\times0.012\times2=%s\ \Omega$, $R_{30}=%s\ \Omega$ \quad 1M\\$P=%s^2(%s)+%s^2(%s)=%s$ W \quad 1A' % (sf(R1, 2), sf(R2, 2), sf(I5a, 3), sf(R1, 2), sf(I5b, 3), sf(R2, 2), sf(Ploss, 3)), '1M+1A')],
   **figs(ring, ['S', 'S$_1$', 'S$_2$'], load=(0, '3300 W'), seg=(1.45, '10 m', 5.5, '30 m')))

sq(2, r'電筆（測電起子）內有一個氖燈和一個電阻很大的電阻器。',
   r'A test screwdriver contains a neon lamp and a resistor of very high resistance.',
   [P(2, 3, r'用電筆接觸火線時，有電流經電筆及人體流到大地，但人不會受傷。解釋原因。', r'When the screwdriver touches the live wire, a current flows through it and the body to earth, but the person is not hurt. Explain why.',
      r'電阻器的電阻很大， \quad 1\\流經人體的電流極小（遠低於危險水平）。 \quad 1',
      r'The resistor has a very high resistance, \quad 1\\so the current through the body is extremely small (far below a dangerous level). \quad 1', '1+1'),
    P(1, 2, r'圖示一個接線正確的插座正面，開關已開啟。用電筆分別測試 X、Y、Z 三個插孔，預測結果。', r'The figure shows the front of a correctly wired socket with its switch on. Predict the result when the screwdriver is used to test holes X, Y and Z.',
      r'只有 Z（火線）亮，X 和 Y 不亮。 \quad 1', r'Only Z (live) lights up; X and Y do not. \quad 1', '1', **figs(socket)),
    P(2, 3, r'一盞燈開關閉合後不亮。用電筆測試燈的兩個接線端，兩端都令氖燈亮起。指出故障所在並解釋。', r'A lamp does not light when its switch is closed. When the screwdriver is touched on both terminals of the lamp, the neon lamp lights at both. State where the fault is and explain.',
      r'中線（燈與電源之間）斷了。 \quad 1\\電路沒有電流，燈絲兩端無電壓降，兩端都與火線同電壓。 \quad 1',
      r'The neutral wire (between the lamp and the supply) is broken. \quad 1\\No current flows, so there is no voltage drop across the filament and both terminals are at the voltage of the live wire. \quad 1', '1+1')])

sq(2, r'圖示一盞燈的電路，開關錯誤地裝在中線一邊。X、Y、Z 是電路上的三點。開關斷開。',
   r'The figure shows the circuit of a lamp with the switch wrongly installed on the neutral side. X, Y and Z are three points on the circuit. The switch is open.',
   [P(1, 2, r'站在地上的人觸摸哪些點會觸電？', r'Which point(s) would give an electric shock to a person standing on the ground?',
      r'X 和 Y \quad 1', r'X and Y \quad 1', '1'),
    P(2, 3, r'解釋為何觸摸 Y 會觸電，雖然燈並不亮。', r'Explain why touching Y gives a shock even though the lamp is not lit.',
      r'開關斷開，沒有電流流過燈絲，燈絲兩端沒有電壓降。 \quad 1\\Y 與火線同電壓，相對於大地為高電壓，電流經人體流到大地。 \quad 1',
      r'With the switch open, no current flows through the filament, so there is no voltage drop across it. \quad 1\\Y is at the voltage of the live wire, high relative to earth, so current flows through the body to earth. \quad 1', '1+1'),
    P(1, 2, r'把開關改裝在火線一邊後，開關斷開時觸摸 Y 會否觸電？', r'If the switch is moved to the live side, will touching Y give a shock when the switch is open?',
      r'不會；Y 經燈絲連接中線，與火線隔開，約 0 V。 \quad 1', r'No; Y is joined to neutral through the filament and cut off from live, at about 0 V. \quad 1', '1')],
   **figs(lamps, [('', 'N', 'N')], pts={'X': (2.6, 2.6, 'south west'), 'Y': (2.6, 1.1, 'west'), 'Z': (2.6, 0.0, 'north west')}))

sq(1, r'家居電路有火線、中線和地線三條電線。',
   r'A household circuit has three wires: live, neutral and earth.',
   [P(2, 2, r'寫出火線及地線的顏色。', r'State the colours of the live wire and the earth wire.',
      r'火線：棕色 \quad 1\\地線：黃綠色條紋 \quad 1', r'Live: brown \quad 1\\Earth: green and yellow stripes \quad 1', '1+1'),
    P(1, 2, r'電器正常運作時，哪一條電線沒有電流？', r'Which wire carries no current when an appliance works normally?',
      r'地線 \quad 1', r'The earth wire \quad 1', '1'),
    P(1, 2, r'中線相對於大地的電壓約為多少？為甚麼？', r'What is the voltage of the neutral wire relative to earth? Why?',
      r'約 0 V，因中線在變電站接地。 \quad 1', r'About 0 V, because the neutral is earthed at the substation. \quad 1', '1')])

P9 = 2200
I9 = P9 / 220
sq(2, r'一個「220 V, 2200 W」的電熱水壺正常運作。',
   r'An electric kettle rated "220 V, 2200 W" is working normally.',
   [P(2, 2, r'計算火線中的電流。', r'Calculate the current in the live wire.',
      r'$I=\dfrac{2200}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I9, 2), r'$I=\dfrac{2200}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I9, 2), '1M+1A'),
    P(1, 2, r'寫出中線及地線中的電流。', r'State the currents in the neutral wire and the earth wire.',
      r'中線 %s A，地線 0 \quad 1' % sf(I9, 2), r'Neutral %s A, earth 0 \quad 1' % sf(I9, 2), '1'),
    P(2, 3, r'中線的電流與火線相同。解釋為何保險絲仍要裝在火線上，而不是中線上。', r'The current in the neutral wire is the same as that in the live wire. Explain why the fuse must still be in the live wire, not the neutral wire.',
      r'保險絲熔斷後，電器要與高電壓的火線隔開才安全。 \quad 1\\若裝在中線，熔斷後電器仍連接火線，觸摸仍會觸電。 \quad 1',
      r'When the fuse blows, the appliance must be cut off from the high-voltage live wire to be safe. \quad 1\\If it were in the neutral, the appliance would still be connected to live after the fuse blew, and touching it could still give a shock. \quad 1', '1+1')])

nL, PL, PF = 4, 40, 60
I10 = (nL * PL + PF) / 220
sq(1, r'一個房間的照明電路接有 4 盞「220 V, 40 W」的燈及一把「220 V, 60 W」的吊扇，全部並聯接到 220 V 市電。',
   r'The lighting circuit of a room has four lamps rated "220 V, 40 W" and a ceiling fan rated "220 V, 60 W", all connected in parallel to the 220 V mains.',
   [P(2, 3, r'寫出把電器並聯的兩個好處。', r'State two advantages of connecting the appliances in parallel.',
      r'每件電器都得到額定電壓 220 V \quad 1\\可獨立開關（一件壞了其他仍可用） \quad 1',
      r'Each appliance gets its rated voltage of 220 V \quad 1\\They can be switched independently (others still work if one fails) \quad 1', '1+1'),
    P(2, 2, r'所有電器同時開啟，計算火線中的總電流。', r'With all the appliances on, calculate the total current in the live wire.',
      r'$P=4\times40+60=%d$ W \quad 1M\\$I=\dfrac{%d}{220}=%s$ A \quad 1A' % (nL * PL + PF, nL * PL + PF, sf(I10)),
      r'$P=4\times40+60=%d$ W \quad 1M\\$I=\dfrac{%d}{220}=%s$ A \quad 1A' % (nL * PL + PF, nL * PL + PF, sf(I10)), '1M+1A')],
   fig_zh=table([('電器', ['燈', '吊扇']), ('數目', ['4', '1']), ('額定值', ['220 V, 40 W', '220 V, 60 W'])], hw=1.8, cw=2.6),
   fig_en=table([('appliance', ['lamp', 'ceiling fan']), ('number', ['4', '1']), ('rating', ['220 V, 40 W', '220 V, 60 W'])], hw=2.0, cw=2.6))

R11c = 0.50
P11 = 1800.0
R11 = 220 ** 2 / P11
I11 = 220 / (R11 + R11c)
V11 = I11 * R11
P11r = V11 ** 2 / R11
sq(3, r'一部「220 V, 1800 W」的電暖爐經一條很長的拖板電線接到 220 V 市電。拖板電線內火線和中線的總電阻為 0.50 $\Omega$。假設電暖爐的電阻不變。',
   r'A heater rated "220 V, 1800 W" is connected to the 220 V mains through a very long extension cable. The total resistance of the live and neutral wires in the cable is 0.50 $\Omega$. Assume the resistance of the heater is constant.',
   [P(1, 2, r'計算電暖爐的電阻。', r'Calculate the resistance of the heater.',
      r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{1800}=%s\ \Omega$ \quad 1A' % sf(R11), r'$R=\dfrac{V^2}{P}=\dfrac{220^2}{1800}=%s\ \Omega$ \quad 1A' % sf(R11), '1A'),
    P(2, 3, r'計算電暖爐兩端的電壓。', r'Calculate the voltage across the heater.',
      r'$I=\dfrac{220}{%s+0.50}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(R11), sf(I11), sf(V11)),
      r'$I=\dfrac{220}{%s+0.50}=%s$ A \quad 1M\\$V=IR=%s$ V \quad 1A' % (sf(R11), sf(I11), sf(V11)), '1M+1A'),
    P(1, 2, r'計算電暖爐的實際功率。', r'Calculate the actual power of the heater.',
      r'$P=\dfrac{V^2}{R}=%s$ W \quad 1A' % sf(P11r), r'$P=\dfrac{V^2}{R}=%s$ W \quad 1A' % sf(P11r), '1A'),
    P(2, 3, r'解釋為何大功率電器應使用較粗的拖板電線。', r'Explain why a thicker extension cable should be used for high-power appliances.',
      r'粗電線電阻較小， \quad 1\\電線產生的熱（$I^2R$）較少，不易過熱起火，電器亦得到較接近 220 V 的電壓。 \quad 1',
      r'A thicker cable has a smaller resistance, \quad 1\\so less heat ($I^2R$) is produced in it, it is less likely to overheat and catch fire, and the appliance gets a voltage closer to 220 V. \quad 1', '1+1')])

sq(2, r'圖示一個三腳插頭的錯誤接線。電器的金屬外殼連接黃綠色電線，發熱元件接在棕色和藍色電線之間。插頭插入接線正確的插座。',
   r'The figure shows a wrongly wired three-pin plug. The metal casing of the appliance is joined to the green/yellow wire, and the heating element is connected between the brown and blue wires. The plug is put into a correctly wired socket.',
   [P(1, 2, r'指出接線的錯誤。', r'Point out the mistakes in the wiring.',
      r'棕色電線接到地線端子 X，黃綠色電線接到火線端子 Z（兩者對調）。 \quad 1',
      r'The brown wire goes to the earth terminal X and the green/yellow wire goes to the live terminal Z (they are swapped). \quad 1', '1'),
    P(2, 3, r'電器開啟後能否運作？解釋你的答案。', r'Will the appliance work when switched on? Explain your answer.',
      r'不能。 \quad 1\\發熱元件接在地線與中線之間，兩者都約 0 V，沒有電壓，所以沒有電流。 \quad 1',
      r'No. \quad 1\\The element is between earth and neutral, both at about 0 V, so there is no voltage across it and no current. \quad 1', '1+1'),
    P(1, 2, r'解釋為何觸摸電器外殼十分危險。', r'Explain why touching the casing of the appliance is very dangerous.',
      r'外殼經黃綠色電線直接連接火線，帶高電壓，電流會經人體流到大地。 \quad 1',
      r'The casing is connected directly to live through the green/yellow wire and is at a high voltage, so current flows through the body to earth. \quad 1', '1')],
   **figs(plug, wires={'X': 'brown', 'Y': 'blue', 'Z': 'gy'}))

sq(1, r'家居總掣箱內有總開關，以及照明電路、插座電路和電熱水爐電路各自的斷路器。',
   r'A household consumer unit contains a main switch and separate circuit breakers for the lighting circuit, the socket circuit and the water-heater circuit.',
   [P(2, 3, r'解釋為何每組電路都有自己的斷路器。', r'Explain why each circuit has its own circuit breaker.',
      r'各組電路並聯， \quad 1\\一組電路出現故障或過載時，只有該組被切斷，其他電路仍可使用。 \quad 1',
      r'The circuits are in parallel, \quad 1\\so when one circuit has a fault or is overloaded, only that circuit is cut off and the others can still be used. \quad 1', '1+1'),
    P(1, 2, r'電熱水爐電路所用的電纜比照明電路的粗。寫出原因。', r'The cable of the water-heater circuit is thicker than that of the lighting circuit. State the reason.',
      r'電熱水爐的電流較大，粗電纜電阻小，不易過熱。 \quad 1', r'The water heater draws a larger current; a thick cable has a small resistance and does not overheat. \quad 1', '1'),
    P(1, 2, r'為何斷路器要裝在火線上？', r'Why must the circuit breakers be in the live wire?',
      r'斷路器跳掣時，電路與高電壓的火線隔開。 \quad 1', r'When a breaker trips, the circuit is cut off from the high-voltage live wire. \quad 1', '1')])

Rw1, Rw2 = 100e3, 1.0e3
Iw1, Iw2 = 220 / Rw1, 220 / Rw2
sq(2, r'浴室內的電燈使用拉線開關。人的皮膚乾燥時，人體電阻約為 100 k$\Omega$；皮膚濕的時候，人體電阻約為 1.0 k$\Omega$。',
   r'The lamp in a bathroom uses a pull-cord switch. The resistance of the human body is about 100 k$\Omega$ when the skin is dry and about 1.0 k$\Omega$ when the skin is wet.',
   [P(2, 3, r'某人站在地上觸摸 220 V 的火線。分別計算皮膚乾燥及濕的時候流經人體的電流。', r'A person standing on the ground touches the 220 V live wire. Calculate the current through the body when the skin is dry and when it is wet.',
      r'乾：$I=\dfrac{220}{100\times10^3}=%s$ mA \quad 1A\\濕：$I=\dfrac{220}{1.0\times10^3}=%s$ mA \quad 1A' % (sf(Iw1 * 1e3), sf(Iw2 * 1e3)),
      r'Dry: $I=\dfrac{220}{100\times10^3}=%s$ mA \quad 1A\\Wet: $I=\dfrac{220}{1.0\times10^3}=%s$ mA \quad 1A' % (sf(Iw1 * 1e3), sf(Iw2 * 1e3)), '1A+1A'),
    P(2, 3, r'利用 (a) 的結果，解釋為何浴室用拉線開關而不用牆上的按鈕開關。', r'Using the results of (a), explain why a pull-cord switch is used in the bathroom instead of a wall switch.',
      r'在浴室手常是濕的，觸電時電流大很多（可致命）。 \quad 1\\拉線是絕緣體，開關裝在天花，手不會接觸開關的帶電部分。 \quad 1',
      r'Hands are often wet in a bathroom, so the current in a shock would be much larger (possibly fatal). \quad 1\\The cord is an insulator and the switch is on the ceiling, so the hand does not touch live parts of the switch. \quad 1', '1+1'),
    P(1, 2, r'拉線開關應裝在火線還是中線上？', r'Should the pull-cord switch be in the live wire or the neutral wire?',
      r'火線 \quad 1', r'The live wire \quad 1', '1')])

Rsc = 0.30
Isc = 220 / Rsc
sq(2, r'一盞檯燈的電線因絕緣層損壞，火線與中線直接接觸。由市電到接觸點，火線和中線的總電阻為 0.30 $\Omega$。電路裝有 13 A 保險絲。',
   r'The insulation of a table lamp’s cable is damaged and the live and neutral wires touch each other. From the mains to the point of contact, the total resistance of the live and neutral wires is 0.30 $\Omega$. The circuit has a 13 A fuse.',
   [P(1, 2, r'這情況稱為甚麼？', r'What is this situation called?', r'短路 \quad 1', r'A short circuit \quad 1', '1'),
    P(2, 2, r'估算短路電流。', r'Estimate the short-circuit current.',
      r'$I=\dfrac{220}{0.30}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Isc), r'$I=\dfrac{220}{0.30}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Isc), '1M+1A'),
    P(2, 3, r'描述保險絲的作用，並解釋若沒有保險絲會有甚麼危險。', r'Describe what the fuse does, and explain the danger if there were no fuse.',
      r'電流遠大於 13 A，保險絲熔斷，切斷火線。 \quad 1\\若沒有保險絲，大電流令電線過熱，可能引起火警。 \quad 1',
      r'The current is far above 13 A, so the fuse blows and cuts off the live wire. \quad 1\\Without a fuse the large current would overheat the wires and could cause a fire. \quad 1', '1+1')])

tbl_zh = table([('測試點', ['P', 'Q', 'R', 'S']), ('氖燈', ['亮', '亮', '不亮', '不亮'])], hw=2.0, cw=1.2)
tbl_en = table([('test point', ['P', 'Q', 'R', 'S']), ('neon lamp', ['lights', 'lights', 'no', 'no'])], hw=2.2, cw=1.3)
lp16 = lambda L: lamps(L, [('', 'L', 'N')], pts={'P': (1.85, 2.6, 'south'), 'Q': (2.6, 2.6, 'south west'), 'R': (2.6, 1.5, 'west'), 'S': (2.6, 0.0, 'north west')})
sq(3, r'圖示一盞燈的電路。開關閉合後燈不亮。一名電工用電筆測試 P、Q、R、S 四點，結果如下表。',
   r'The figure shows the circuit of a lamp. When the switch is closed, the lamp does not light. An electrician tests points P, Q, R and S with a test screwdriver. The results are shown in the table.',
   [P(2, 3, r'電路的斷點在哪兩點之間？解釋你的答案。', r'Between which two points is the break in the circuit? Explain your answer.',
      r'Q 與 R 之間（即開關）。 \quad 1\\Q 仍連接火線（亮），R 經燈絲連接中線（不亮），所以斷點在兩點之間。 \quad 1',
      r'Between Q and R (i.e. the switch). \quad 1\\Q is still connected to live (lights) while R is joined to neutral through the filament (does not light), so the break is between them. \quad 1', '1+1', fig_zh=tbl_zh, fig_en=tbl_en),
    P(1, 2, r'若斷點改為在 S 之後的中線上，預測四點的測試結果。', r'If instead the break were in the neutral wire beyond S, predict the results at the four points.',
      r'P、Q、R、S 四點都亮。 \quad 1', r'All four points P, Q, R and S light up. \quad 1', '1'),
    P(1, 2, r'測試前，電工應如何確保自己安全？寫出一項。', r'State one thing the electrician should do to keep safe during testing.',
      r'穿絕緣鞋／站在乾燥絕緣墊上／只觸摸電筆的絕緣柄及頂部金屬端（任何一項合理答案）。 \quad 1',
      r'Wear insulating shoes / stand on a dry insulating mat / hold only the insulated handle and the top contact of the screwdriver (any one sensible answer). \quad 1', '1')],
   fig_zh=lp16('zh'), fig_en=lp16('en'))

sq(1, r'三腳插頭有以下設計特點。',
   r'A three-pin plug has the following design features.',
   [P(1, 2, r'插頭外殼用塑膠或橡膠造成。為甚麼？', r'The plug casing is made of plastic or rubber. Why?',
      r'它們是絕緣體，手觸摸插頭不會觸電。 \quad 1', r'They are insulators, so touching the plug does not give a shock. \quad 1', '1'),
    P(1, 2, r'插腳用黃銅造成。寫出一個原因。', r'The pins are made of brass. State one reason.',
      r'黃銅是良導體／堅硬耐用／不易生鏽（任何一項）。 \quad 1', r'Brass is a good conductor / hard and durable / does not rust easily (any one). \quad 1', '1'),
    P(1, 2, r'火線及中線插腳近底部的一段包有絕緣套。為甚麼？', r'The parts of the live and neutral pins near the plug body are sleeved with insulation. Why?',
      r'插頭半插時手指碰到插腳也不會觸電。 \quad 1', r'So that a finger touching the pins when the plug is half inserted does not get a shock. \quad 1', '1'),
    P(1, 2, r'接線時地線留得較長。為甚麼？', r'The earth wire is left longer when wiring. Why?',
      r'電線被拉扯時地線最後脫出，外殼保持接地。 \quad 1', r'If the cable is pulled, the earth wire comes off last, so the casing stays earthed. \quad 1', '1')])

sq(2, r'圖示一名學生設計的照明電路，用來控制兩盞燈 A 和 B。他希望兩盞燈可以各自開關，而且都正常發光。',
   r'The figure shows a lighting circuit designed by a student to control two lamps A and B. He wants each lamp to be switched on and off independently and to light normally.',
   [P(2, 3, r'圖中的 A 和 B 是串聯的。解釋為何兩盞燈都不能正常發光。', r'In the figure, A and B are in series. Explain why neither lamp lights normally.',
      r'220 V 由兩盞燈分擔， \quad 1\\每盞燈的電壓低於額定電壓 220 V，所以較暗。 \quad 1',
      r'The 220 V is shared between the two lamps, \quad 1\\so each lamp gets less than its rated 220 V and is dim. \quad 1', '1+1'),
    P(1, 2, r'為何兩盞燈不能各自開關？', r'Why can the two lamps not be switched independently?',
      r'只有一條通路，開關一斷開兩盞燈都熄滅。 \quad 1', r'There is only one path; opening the switch turns off both lamps. \quad 1', '1'),
    P(2, 3, r'描述正確的接法。', r'Describe the correct way of connecting them.',
      r'A 和 B 並聯在火線與中線之間， \quad 1\\每盞燈的支路各串聯一個開關，開關裝在火線一邊。 \quad 1',
      r'Connect A and B in parallel between the live and neutral wires, \quad 1\\with a switch in series in each branch on the live side. \quad 1', '1+1')],
   **figs(series_lamps))

PA, PB = 60.0, 100.0
RA, RB = 220 ** 2 / PA, 220 ** 2 / PB
I19 = 220 / (RA + RB)
PA2, PB2 = I19 ** 2 * RA, I19 ** 2 * RB
sq(3, r'一名學生錯誤地把一盞「220 V, 60 W」的燈 A 和一盞「220 V, 100 W」的燈 B 串聯接到 220 V 市電。假設燈的電阻不變。',
   r'A student wrongly connects lamp A rated "220 V, 60 W" and lamp B rated "220 V, 100 W" in series to the 220 V mains. Assume the resistances of the lamps are constant.',
   [P(2, 3, r'計算兩盞燈的電阻。', r'Calculate the resistance of each lamp.',
      r'$R=\dfrac{V^2}{P}$ \quad 1M\\$R_A=%s\ \Omega$，$R_B=%s\ \Omega$ \quad 1A' % (sf(RA), sf(RB)),
      r'$R=\dfrac{V^2}{P}$ \quad 1M\\$R_A=%s\ \Omega$, $R_B=%s\ \Omega$ \quad 1A' % (sf(RA), sf(RB)), '1M+1A'),
    P(2, 3, r'計算電路中的電流及每盞燈的實際功率。', r'Calculate the current and the actual power of each lamp.',
      r'$I=\dfrac{220}{%s+%s}=%s$ A \quad 1M\\$P_A=I^2R_A=%s$ W，$P_B=%s$ W \quad 1A' % (sf(RA), sf(RB), sf(I19), sf(PA2), sf(PB2)),
      r'$I=\dfrac{220}{%s+%s}=%s$ A \quad 1M\\$P_A=I^2R_A=%s$ W, $P_B=%s$ W \quad 1A' % (sf(RA), sf(RB), sf(I19), sf(PA2), sf(PB2)), '1M+1A'),
    P(1, 2, r'哪一盞燈較亮？', r'Which lamp is brighter?',
      r'A（實際功率較大） \quad 1', r'A (larger actual power) \quad 1', '1')])

Rb20 = 2.0e3
I20 = 220 / Rb20
sq(2, r'圖示一個插座的正面。X、Y、Z 是三個插孔。',
   r'The figure shows the front of a socket. X, Y and Z are the three holes.',
   [P(2, 2, r'寫出 X、Y、Z 分別連接哪一條電線。', r'State which wire each of X, Y and Z is connected to.',
      r'X：地線；Y：中線；Z：火線（全對 2 分，對一至兩項 1 分） \quad 2', r'X: earth; Y: neutral; Z: live (all correct 2 marks, one or two correct 1 mark) \quad 2', '2'),
    P(1, 2, r'插座的開關應裝在哪一條電線上？', r'In which wire should the switch of the socket be installed?',
      r'火線 \quad 1', r'The live wire \quad 1', '1'),
    P(2, 3, r'一名小童站在地上，把一支金屬髮夾插入 Z。小童的身體電阻約為 2.0 k$\Omega$。估算流經他身體的電流，並解釋為何 13 A 保險絲不能保護他。', r'A child standing on the ground pushes a metal hairpin into Z. The resistance of his body is about 2.0 k$\Omega$. Estimate the current through his body, and explain why the 13 A fuse cannot protect him.',
      r'$I=\dfrac{220}{2.0\times10^3}=%s$ A（%s mA） \quad 1A\\電流遠小於 13 A，保險絲不會熔斷，但這電流已足以致命。 \quad 1' % (sf(I20, 2), sf(I20 * 1e3, 3)),
      r'$I=\dfrac{220}{2.0\times10^3}=%s$ A (%s mA) \quad 1A\\This is far below 13 A, so the fuse does not blow, but the current is enough to kill. \quad 1' % (sf(I20, 2), sf(I20 * 1e3, 3)), '1A+1')],
   **figs(socket))

# =====================================================================
# 家居接線 S（13 題）
# =====================================================================
T = 'wiring'

I = 1500 / 220
s(1, 2, 3, r'一個「220 V, 1500 W」的熨斗正常運作。求火線中的電流。',
  r'An iron rated "220 V, 1500 W" is working normally. Find the current in the live wire.',
  r'$I=\dfrac{P}{V}=\dfrac{1500}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I),
  r'$I=\dfrac{P}{V}=\dfrac{1500}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I))

I = 6 * 60 / 220
s(1, 2, 3, r'一條照明電路並聯接有 6 盞「220 V, 60 W」的燈，全部開啟。求照明電路火線中的總電流。',
  r'Six lamps rated "220 V, 60 W" are connected in parallel in a lighting circuit and are all switched on. Find the total current in the live wire of the lighting circuit.',
  r'總功率 $=6\times60=360$ W \quad 1M\\$I=\dfrac{360}{220}=%s$ A \quad 1A' % sf(I),
  r'Total power $=6\times60=360$ W \quad 1M\\$I=\dfrac{360}{220}=%s$ A \quad 1A' % sf(I))

I = 2400 / 220
s(2, 2, 3, r'一部 2.4 kW 的電暖爐插在環形電路的一個插座上，該插座剛好在環形電纜的中點。市電電壓為 220 V。求插座兩邊每段電纜中的電流。',
  r'A 2.4 kW heater is plugged into a socket of a ring main. The socket is at the mid-point of the ring cable. The mains voltage is 220 V. Find the current in each side of the cable.',
  r'$I=\dfrac{2400}{220}=%s$ A \quad 1M\\每段 $=\dfrac{%s}{2}=%s$ A \quad 1A' % (sf(I), sf(I), sf(I / 2)),
  r'$I=\dfrac{2400}{220}=%s$ A \quad 1M\\Each side $=\dfrac{%s}{2}=%s$ A \quad 1A' % (sf(I), sf(I), sf(I / 2)))

It, la, lb = 12.0, 15.0, 25.0
Ia = It * lb / (la + lb)
s(2, 2, 3, r'環形電路中，一個插座沿電纜距總掣箱一邊 15 m，另一邊 25 m。插座上的電器電流為 12 A。電纜的電阻與長度成正比。求 15 m 那段電纜中的電流。',
  r'In a ring main, a socket is 15 m from the consumer unit along one side of the cable and 25 m along the other side. The appliance on the socket draws 12 A. The resistance of the cable is proportional to its length. Find the current in the 15 m side.',
  r'電流與電阻成反比：$I_{15}=12\times\dfrac{25}{15+25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Ia, 2),
  r'Current is inversely proportional to resistance: $I_{15}=12\times\dfrac{25}{15+25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Ia, 2))

I = 9.0
r = 0.20
Vl = I * 2 * r
Pl = I ** 2 * 2 * r
s(2, 3, 4, r'一部電暖爐經拖板電線接到市電，電流為 9.0 A。拖板電線內火線和中線的電阻各為 0.20 $\Omega$。求拖板電線上的電壓降及電線中損失的功率。',
  r'A heater is connected to the mains through an extension cable and draws 9.0 A. The live and neutral wires in the cable each have a resistance of 0.20 $\Omega$. Find the voltage drop along the cable and the power lost in the cable.',
  r'$R=0.20+0.20=0.40\ \Omega$ \quad 1M\\$V=IR=9.0\times0.40=%s$ V \quad 1A\\$P=I^2R=9.0^2\times0.40=%s$ W \quad 1A' % (sf(Vl, 2), sf(Pl, 3)),
  r'$R=0.20+0.20=0.40\ \Omega$ \quad 1M\\$V=IR=9.0\times0.40=%s$ V \quad 1A\\$P=I^2R=9.0^2\times0.40=%s$ W \quad 1A' % (sf(Vl, 2), sf(Pl, 3)))

R = 220 ** 2 / 40
Ps = (110) ** 2 / R
s(2, 2, 4, r'兩盞「220 V, 40 W」的燈被錯誤地串聯接到 220 V 市電。假設燈的電阻不變，求每盞燈的實際功率。',
  r'Two lamps rated "220 V, 40 W" are wrongly connected in series to the 220 V mains. Assuming the resistance of the lamps is constant, find the actual power of each lamp.',
  r'每盞燈的電壓 $=110$ V，$R=\dfrac{220^2}{40}=%s\ \Omega$ \quad 1M\\$P=\dfrac{110^2}{%s}=%s$ W \quad 1A' % (sf(R, 4), sf(R, 4), sf(Ps, 2)),
  r'Voltage across each lamp $=110$ V, $R=\dfrac{220^2}{40}=%s\ \Omega$ \quad 1M\\$P=\dfrac{110^2}{%s}=%s$ W \quad 1A' % (sf(R, 4), sf(R, 4), sf(Ps, 2)))

I, r, t = 20.0, 0.050, 3600
E = I ** 2 * (2 * r) * t
s(2, 3, 4, r'一條電熱水爐電路的電纜，火線和中線的電阻各為 0.050 $\Omega$。電熱水爐的電流為 20 A。求電纜在 1 小時內產生的熱。',
  r'In the cable of a water-heater circuit, the live and neutral wires each have a resistance of 0.050 $\Omega$. The water heater draws 20 A. Find the heat produced in the cable in 1 hour.',
  r'$P=I^2R=20^2\times(0.050\times2)=%s$ W \quad 1M\\$E=Pt=%s\times3600$ \quad 1M\\$=%s$ J \quad 1A' % (sf(I ** 2 * 2 * r, 2), sf(I ** 2 * 2 * r, 2), r'%s\times10^{5}' % sf(E / 1e5, 3)),
  r'$P=I^2R=20^2\times(0.050\times2)=%s$ W \quad 1M\\$E=Pt=%s\times3600$ \quad 1M\\$=%s$ J \quad 1A' % (sf(I ** 2 * 2 * r, 2), sf(I ** 2 * 2 * r, 2), r'%s\times10^{5}' % sf(E / 1e5, 3)))

R = 0.40
I = 220 / R
s(3, 2, 3, r'一部電器的電線內，火線和中線意外接觸。由市電到接觸點的電線總電阻為 0.40 $\Omega$。電路裝有 13 A 保險絲。估算短路電流，並判斷保險絲會否熔斷。',
  r'Inside the cable of an appliance, the live and neutral wires touch by accident. The total resistance of the wires from the mains to the point of contact is 0.40 $\Omega$. The circuit has a 13 A fuse. Estimate the short-circuit current and decide whether the fuse will blow.',
  r'$I=\dfrac{220}{0.40}=%s$ A \quad 1A\\遠大於 13 A，保險絲會熔斷。 \quad 1' % sf(I),
  r'$I=\dfrac{220}{0.40}=%s$ A \quad 1A\\This is far greater than 13 A, so the fuse blows. \quad 1' % sf(I))

n = math.floor(5 * 220 / 100)
s(2, 2, 3, r'一條照明電路的斷路器在電流超過 5 A 時跳掣。電路並聯接有若干盞「220 V, 100 W」的燈。最多可以同時開啟多少盞燈而斷路器不跳掣？',
  r'The circuit breaker of a lighting circuit trips when the current exceeds 5 A. Lamps rated "220 V, 100 W" are connected in parallel in the circuit. What is the maximum number of lamps that can be on at the same time without tripping the breaker?',
  r'最大功率 $=VI=220\times5=1100$ W \quad 1M\\$\dfrac{1100}{100}=11$，最多 %d 盞 \quad 1A' % n,
  r'Maximum power $=VI=220\times5=1100$ W \quad 1M\\$\dfrac{1100}{100}=11$, so at most %d lamps \quad 1A' % n)

R1, R2, It = 0.30, 0.20, 15.0
I1 = It * R2 / (R1 + R2)
s(2, 2, 3, r'環形電路中，一個插座經兩段電纜連接總掣箱，兩段電纜的電阻分別為 0.30 $\Omega$ 及 0.20 $\Omega$。插座上的電器電流為 15 A。求 0.30 $\Omega$ 那段電纜中的電流。',
  r'In a ring main, a socket is joined to the consumer unit by two parts of the cable with resistances 0.30 $\Omega$ and 0.20 $\Omega$. The appliance on the socket draws 15 A. Find the current in the 0.30 $\Omega$ part.',
  r'$I_{0.30}=15\times\dfrac{0.20}{0.30+0.20}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I1, 2),
  r'$I_{0.30}=15\times\dfrac{0.20}{0.30+0.20}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I1, 2))

Rl = 220 ** 2 / 100
Rb = 4000
I = 220 / (Rl + Rb)
s(3, 3, 4, r'一盞「220 V, 100 W」燈的開關錯誤地裝在中線上。開關斷開時，一名站在地上的人觸摸燈與開關之間的接線端。人體及鞋的總電阻為 4000 $\Omega$。假設燈絲電阻不變，求流經人體的電流。',
  r'The switch of a lamp rated "220 V, 100 W" is wrongly installed in the neutral wire. With the switch open, a person standing on the ground touches the terminal between the lamp and the switch. The total resistance of the body and shoes is 4000 $\Omega$. Assuming the resistance of the filament is constant, find the current through the body.',
  r'燈絲電阻 $R=\dfrac{220^2}{100}=%s\ \Omega$ \quad 1M\\電流經火線、燈絲、人體流到大地：$I=\dfrac{220}{%s+4000}$ \quad 1M\\$=%s$ A（%s mA） \quad 1A' % (sf(Rl), sf(Rl), sf(I, 3), sf(I * 1e3, 3)),
  r'Filament resistance $R=\dfrac{220^2}{100}=%s\ \Omega$ \quad 1M\\Current flows through live, filament and body to earth: $I=\dfrac{220}{%s+4000}$ \quad 1M\\$=%s$ A (%s mA) \quad 1A' % (sf(Rl), sf(Rl), sf(I, 3), sf(I * 1e3, 3)))

Rs, Rb = 1.0e6, 2.0e3
I = 220 / (Rs + Rb)
s(1, 2, 3, r'電筆內電阻器的電阻為 1.0 M$\Omega$，人體電阻為 2.0 k$\Omega$。用電筆接觸 220 V 的火線時，估算流經人體的電流。',
  r'The resistor in a test screwdriver has a resistance of 1.0 M$\Omega$ and the resistance of the body is 2.0 k$\Omega$. Estimate the current through the body when the screwdriver touches the 220 V live wire.',
  r'$I=\dfrac{220}{1.0\times10^6+2.0\times10^3}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(I * 1e3, 2),
  r'$I=\dfrac{220}{1.0\times10^6+2.0\times10^3}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(I * 1e3, 2))

I = 900 / 220
s(1, 2, 3, r'一個「220 V, 900 W」的微波爐正常運作。求中線中的電流，並寫出地線中的電流。',
  r'A microwave oven rated "220 V, 900 W" is working normally. Find the current in the neutral wire and state the current in the earth wire.',
  r'$I_N=\dfrac{900}{220}=%s$ A \quad 1A\\地線電流為 0 \quad 1' % sf(I),
  r'$I_N=\dfrac{900}{220}=%s$ A \quad 1A\\The earth wire current is 0 \quad 1' % sf(I))

# =====================================================================
# 地線與安全 MC（17 題）
# =====================================================================
T = 'earth'

mc(1, r'在一件金屬外殼的電器中，插頭的地線連接到電器的哪一部分？',
   r'In an appliance with a metal casing, to which part of the appliance is the earth wire of the plug connected?',
   ('金屬外殼', 'the metal casing'), [('發熱元件的一端', 'one end of the heating element'), ('開關', 'the switch'), ('保險絲', 'the fuse')], 'B',
   r'地線把金屬外殼連接到大地。發熱元件接在火線與中線之間，開關及保險絲都裝在火線上。',
   r'The earth wire connects the metal casing to the ground. The heating element is between live and neutral, and the switch and fuse are in the live wire.')

mc(1, r'一部已接地的金屬外殼洗衣機正常運作，電流為 8.0 A。地線中的電流是多少？',
   r'An earthed washing machine with a metal casing is working normally and draws 8.0 A. What is the current in the earth wire?',
   '0', ['4.0 A', '8.0 A', '16 A'], 'C',
   r'正常運作時電流經火線流入、經中線流出，地線沒有電流。只有漏電時地線才有電流。',
   r'In normal operation the current flows in through live and out through neutral; the earth wire carries no current. It carries a current only when there is a fault.')

mc(1, r'以下哪一項做法最不安全？',
   r'Which of the following practices is the least safe?',
   ('用濕手開關電器', 'switching appliances on and off with wet hands'),
   [('使用有雙重絕緣標誌的風筒', 'using a hair dryer with the double-insulation symbol'),
    ('把電暖爐的金屬外殼接地', 'earthing the metal casing of a heater'),
    ('把保險絲裝在火線上', 'installing the fuse in the live wire')], 'D',
   r'濕的皮膚電阻小，若接觸帶電部分，流經人體的電流會很大。其餘三項都是正確的安全措施。',
   r'Wet skin has a low resistance, so the current through the body would be large if a live part were touched. The other three are correct safety measures.')

mc(1, r'有雙重絕緣標誌的電器不需要地線。主要原因是',
   r'An appliance with the double-insulation symbol does not need an earth wire. The main reason is that',
   ('它的外殼是絕緣體，而且帶電部分有兩層絕緣，外殼不會帶電', 'its casing is an insulator and the live parts have two layers of insulation, so the casing cannot become live'),
   [('它的電流很小，不會令人觸電', 'its current is so small that it cannot give a shock'),
    ('它的保險絲裝在中線上', 'its fuse is in the neutral wire'),
    ('它只使用直流電', 'it uses d.c. only')], 'A',
   r'雙重絕緣電器的帶電部分被兩層絕緣包着，外殼通常是塑膠，即使內部漏電，外殼也不會帶電，人觸摸外殼不會觸電。',
   r'In a double-insulated appliance the live parts are enclosed by two layers of insulation and the casing is usually plastic, so even if there is an internal fault the casing does not become live.')

mc(1, r'觸電的嚴重程度主要取決於',
   r'The severity of an electric shock mainly depends on',
   ('流經人體的電流', 'the current through the body'),
   [('電器的功率', 'the power of the appliance'), ('保險絲的額定值', 'the rating of the fuse'), ('電線的長度', 'the length of the cable')], 'B',
   r'對人體造成傷害的是流經人體的電流。電流由電壓及人體電阻（包括皮膚是否濕）決定，與電器功率或保險絲額定值無直接關係。',
   r'It is the current through the body that causes harm. This depends on the voltage and the resistance of the body (e.g. whether the skin is wet), not directly on the appliance power or the fuse rating.')

mc(1, r'一隻雀鳥站在一條沒有絕緣層的高壓火線上，沒有觸電。主要原因是',
   r'A bird stands on a bare high-voltage live wire and does not get an electric shock. The main reason is that',
   ('雀鳥兩腳之間幾乎沒有電壓，所以沒有電流流經牠的身體', 'there is almost no voltage between its two feet, so no current flows through its body'),
   [('雀鳥的電阻是零', 'the resistance of the bird is zero'),
    ('火線上的電流太小', 'the current in the live wire is too small'),
    ('雀鳥的身體是絕緣體', 'the bird’s body is an insulator')], 'C',
   r'雀鳥只接觸同一條電線，兩腳之間的一小段電線電阻極小，電壓幾乎是零，而且身體沒有接觸大地或另一條電線，沒有電流流經身體。',
   r'The bird touches only one wire. The short piece of wire between its feet has almost no resistance, so the voltage between its feet is almost zero, and it does not touch the ground or another wire, so no current flows through it.')

# ---- 中 ----
mc(2, r'一個金屬外殼的電飯煲已正確接地。若火線在電飯煲內碰到金屬外殼，以下哪一項會發生？',
   r'A rice cooker with a metal casing is correctly earthed. If the live wire touches the metal casing inside the cooker, which of the following happens?',
   ('很大的電流經地線流到大地，保險絲熔斷', 'a very large current flows through the earth wire to the ground and the fuse blows'),
   [('電流經中線流走，保險絲不會熔斷', 'the current flows away through the neutral wire and the fuse does not blow'),
    ('外殼帶 220 V 電壓，直至有人觸摸', 'the casing stays at 220 V until somebody touches it'),
    ('電流經地線流到大地，但電流太小，保險絲不會熔斷', 'a current flows through the earth wire to the ground, but it is too small to blow the fuse')], 'D',
   r'地線電阻極小，故障時形成低電阻通路，電流很大，保險絲熔斷，把電飯煲與火線隔開。',
   r'The earth wire has a very low resistance, so the fault forms a low-resistance path and the current is very large; the fuse blows and cuts the cooker off from the live wire.')

stmc(2, r'圖示一件電器的電路，地線已斷開。火線在電器內碰到金屬外殼。一名站在地上的人觸摸外殼。以下哪些陳述正確？',
     r'The figure shows the circuit of an appliance whose earth wire is broken. The live wire touches the metal casing inside the appliance. A person standing on the ground touches the casing. Which of the following statements are correct?',
     ['電器仍能運作。', '電流經人體流到大地。', '保險絲立即熔斷，所以人不會受傷。'],
     ['The appliance still works.', 'A current flows through the person to the ground.', 'The fuse blows at once, so the person is not hurt.'],
     '12', ['1', '2', '23'], 'A',
     r'發熱元件仍接在火線與中線之間，電器照常運作。外殼帶電，電流經人體流到大地。人體電阻大，電流遠小於保險絲額定值，保險絲不會熔斷，(3) 錯。',
     r'The element is still between live and neutral, so the appliance works. The casing is live and current flows through the person to earth. The body has a large resistance, so the current is far below the fuse rating and the fuse does not blow: (3) is wrong.',
     **figs(appliance, broken_earth=True, fault='L', person=True))

mc(2, r'地線的電阻必須很小。主要原因是',
   r'The resistance of the earth wire must be very small. The main reason is that',
   ('漏電時有很大的電流經地線流過，令保險絲迅速熔斷', 'when there is a fault, a very large current flows through the earth wire, so the fuse blows quickly'),
   [('正常運作時可以減少地線產生的熱', 'it reduces the heat produced in the earth wire during normal operation'),
    ('電器正常運作時需要電流經地線返回', 'the appliance needs current to return through the earth wire normally'),
    ('令外殼在正常時有 220 V 電壓', 'it keeps the casing at 220 V normally')], 'B',
   r'地線電阻小，故障電流 $I=\dfrac{V}{R}$ 很大，遠超保險絲額定值，保險絲迅速熔斷。正常運作時地線沒有電流。',
   r'With a small earth resistance the fault current $I=\dfrac{V}{R}$ is very large, far above the fuse rating, so the fuse blows quickly. The earth wire carries no current normally.')

Rf = 0.50
If = 220 / Rf
mc(2, r'一個已接地的金屬電熱水壺內，火線碰到外殼。由火線經外殼及地線到大地的總電阻為 0.50 $\Omega$。故障電流約為多少？',
   r'Inside an earthed metal kettle, the live wire touches the casing. The total resistance from the live wire through the casing and the earth wire to the ground is 0.50 $\Omega$. What is the fault current?',
   U(If, 'A'), [U(Rf * 220, 'A'), '13 A', U(If / 2, 'A')], 'C',
   r'$I=\dfrac{V}{R}=\dfrac{220}{0.50}=%s$ A，遠大於 13 A，保險絲立即熔斷。%s A 是把 $V$ 乘 $R$。' % (sf(If), sf(Rf * 220)),
   r'$I=\dfrac{V}{R}=\dfrac{220}{0.50}=%s$ A, far greater than 13 A, so the fuse blows at once. %s A comes from multiplying $V$ by $R$.' % (sf(If), sf(Rf * 220)))

Rb, Rs = 2.0e3, 1.0e6
Ib = 220 / Rb
mc(2, r'一名工人穿着電阻為 1.0 M$\Omega$ 的橡膠底鞋，一隻手扶着已接地的金屬水管，另一隻手意外觸摸 220 V 的火線。他由一隻手到另一隻手的電阻為 2.0 k$\Omega$。流經他身體的電流約為多少？',
   r'A worker wearing rubber-soled shoes of resistance 1.0 M$\Omega$ is holding an earthed metal water pipe with one hand when his other hand accidentally touches the 220 V live wire. The resistance from one hand to the other is 2.0 k$\Omega$. What is the current through his body?',
   U(Ib * 1e3, 'mA', 3), [U(220 / (Rb + Rs) * 1e3, 'mA', 2), U(220 / 1.0e3 * 1e3, 'mA', 3), U(220 / (2 * Rb) * 1e3, 'mA', 3)], 'D',
   r'電流由火線經兩隻手流到已接地的水管，再到大地，這通路不經過鞋，所以橡膠底鞋不能保護他：$I=\dfrac{220}{2.0\times10^3}=%s$ mA，足以致命。%s mA 是誤以為電流必須經過鞋（把鞋與人體串聯）；%s mA 是漏了 2.0 k$\Omega$ 中的 2.0；%s mA 是把人體電阻錯計兩次。' % (sf(Ib * 1e3), sf(220 / (Rb + Rs) * 1e3, 2), sf(220 / 1.0e3 * 1e3), sf(220 / (2 * Rb) * 1e3)),
   r'The current flows from the live wire through both hands to the earthed pipe and then to the ground. This path does not pass through the shoes, so the rubber soles give no protection: $I=\dfrac{220}{2.0\times10^3}=%s$ mA, which can be fatal. %s mA wrongly assumes the current must pass through the shoes (shoes in series with the body); %s mA drops the 2.0 in 2.0 k$\Omega$; %s mA counts the body resistance twice.' % (sf(Ib * 1e3), sf(220 / (Rb + Rs) * 1e3, 2), sf(220 / 1.0e3 * 1e3), sf(220 / (2 * Rb) * 1e3)))

stmc(2, r'一名學生站在乾燥的木櫈上（與大地絕緣），一隻手觸摸火線，另一隻手同時觸摸中線。以下哪些陳述正確？',
     r'A student standing on a dry wooden stool (insulated from the ground) touches the live wire with one hand and the neutral wire with the other hand at the same time. Which of the following statements are correct?',
     ['有電流由一隻手經身體流到另一隻手。', '電路的保險絲會立即熔斷。', '站在絕緣的木櫈上不能防止他觸電。'],
     ['A current flows from one hand through the body to the other hand.', 'The fuse of the circuit blows at once.', 'Standing on the insulating stool does not protect him from the shock.'],
     '13', ['1', '12', '23'], 'B',
     r'火線與中線之間有 220 V，電流經兩手及身體流過，木櫈不在這電流通路上，不能保護他。人體電阻大，電流遠小於保險絲額定值，保險絲不會熔斷，(2) 錯。',
     r'There is 220 V between live and neutral, so current flows hand to hand through the body; the stool is not in this path and gives no protection. The body’s resistance is large, so the current is far below the fuse rating and the fuse does not blow: (2) is wrong.')

mc(2, r'圖示一個三腳插頭的接線，其中黃綠色電線在端子 X 處鬆脫。電器有金屬外殼。以下哪一項正確？',
   r'The figure shows the wiring of a three-pin plug in which the green/yellow wire has come loose from terminal X. The appliance has a metal casing. Which of the following is correct?',
   ('電器能正常運作，但若火線碰到外殼，外殼會帶電而保險絲不會熔斷', 'the appliance works normally, but if the live wire touches the casing, the casing becomes live and the fuse does not blow'),
   [('電器不能運作，因為電路不完整', 'the appliance does not work because the circuit is incomplete'),
    ('保險絲會立即熔斷', 'the fuse blows at once'),
    ('電器能運作，而且即使火線碰到外殼，保險絲也會熔斷', 'the appliance works, and even if the live wire touches the casing the fuse will blow')], 'A',
   r'正常運作不需要地線，所以電器照常運作。但外殼沒有接地，漏電時沒有低電阻通路，電流不足以令保險絲熔斷，外殼一直帶電，觸摸會觸電。',
   r'The earth wire is not needed for normal operation, so the appliance works. But the casing is no longer earthed: in a fault there is no low-resistance path, the current is too small to blow the fuse, and the casing stays live.',
   **figs(plug, wires={'X': 'gy', 'Y': 'blue', 'Z': 'brown'}, loose='X'))

stmc(2, r'一個已接地的金屬外殼電暖爐內，火線碰到外殼。保險絲熔斷前的短時間內，一名站在地上的人觸摸外殼。以下哪些陳述正確？',
     r'Inside an earthed heater with a metal casing, the live wire touches the casing. Before the fuse blows, a person standing on the ground touches the casing for a short time. Which of the following statements are correct?',
     ['大部分故障電流經地線流到大地，因為地線的電阻遠小於人體。', '保險絲很快熔斷。', '中線的電流大幅增加。'],
     ['Most of the fault current flows through the earth wire, because its resistance is much smaller than that of the body.', 'The fuse blows very quickly.', 'The current in the neutral wire increases greatly.'],
     '12', ['1', '2', '123'], 'C',
     r'人體與地線並聯，地線電阻遠小，絕大部分電流經地線流走；電流很大，保險絲很快熔斷。故障電流由火線經外殼及地線流到大地，不經中線，(3) 錯。',
     r'The body and the earth wire are in parallel; the earth wire has a far smaller resistance, so most current goes through it. The current is very large and the fuse blows quickly. The fault current goes from live through the casing and earth wire, not through the neutral, so (3) is wrong.')

stmc(3, r'圖示一件已接地電器的電路，電路沒有裝漏電斷路器。在電器內，中線意外碰到金屬外殼（圖中虛線）。以下哪些陳述正確？',
     r'The figure shows the circuit of an earthed appliance. The circuit has no residual current circuit breaker (RCCB). Inside the appliance, the neutral wire touches the metal casing by accident (dashed line). Which of the following statements are correct?',
     ['電器仍能運作。', '保險絲會熔斷。', '外殼仍約為 0 V，觸摸外殼不會觸電。'],
     ['The appliance still works.', 'The fuse will blow.', 'The casing is still at about 0 V, so touching it does not give a shock.'],
     '13', ['1', '12', '23'], 'D',
     r'中線與地線都約為 0 V，兩者連接後外殼仍約 0 V，(3) 對。發熱元件仍接在火線與中線之間，電器照常運作。電流沒有增加，保險絲不會熔斷，(2) 錯。',
     r'Neutral and earth are both at about 0 V, so joining them leaves the casing at about 0 V: (3) is correct. The element is still between live and neutral, so it works. The current does not increase, so the fuse does not blow: (2) is wrong.',
     **figs(appliance, fault='N'))

Rb2, Rsh = 1.8e3, 0.40e3
Ip = 220 / (Rb2 + Rsh)
mc(3, r'一部金屬外殼的電暖爐的地線斷了，之後火線碰到外殼。一名人士站在地上觸摸外殼。他的身體電阻為 1.8 k$\Omega$，鞋的電阻為 0.40 k$\Omega$。電暖爐裝有 13 A 保險絲。以下哪一項正確？',
   r'The earth wire of a heater with a metal casing is broken, and then the live wire touches the casing. A person standing on the ground touches the casing. The resistance of his body is 1.8 k$\Omega$ and that of his shoes is 0.40 k$\Omega$. The heater has a 13 A fuse. Which of the following is correct?',
   ('流經人體的電流約 %s mA，保險絲不會熔斷' % sf(Ip * 1e3), 'the current through the body is about %s mA and the fuse does not blow' % sf(Ip * 1e3)),
   [('流經人體的電流約 %s mA，保險絲不會熔斷' % sf(220 / Rb2 * 1e3), 'the current through the body is about %s mA and the fuse does not blow' % sf(220 / Rb2 * 1e3)),
    ('流經人體的電流約 %s mA，保險絲會熔斷' % sf(Ip * 1e3), 'the current through the body is about %s mA and the fuse blows' % sf(Ip * 1e3)),
    ('流經人體的電流是零，因為鞋是絕緣體', 'there is no current through the body because the shoes are insulators')], 'A',
   r'人體與鞋串聯：$I=\dfrac{220}{1800+400}=%s$ A $=%s$ mA，遠小於 13 A，保險絲不會熔斷，但這電流足以致命。只計人體得 %s mA。' % (sf(Ip, 2), sf(Ip * 1e3), sf(220 / Rb2 * 1e3)),
   r'Body and shoes in series: $I=\dfrac{220}{1800+400}=%s$ A $=%s$ mA, far below 13 A, so the fuse does not blow, yet the current can kill. Using the body alone gives %s mA.' % (sf(Ip, 2), sf(Ip * 1e3), sf(220 / Rb2 * 1e3)))

mc(3, r'某住宅裝有漏電斷路器。當火線與中線的電流相差超過 30 mA 時，它會切斷電路。一名站在地上的人意外觸摸一件電器的帶電部分，有 0.10 A 電流經他的身體流到大地，電器本身的電流為 5.0 A。以下哪一項正確？',
   r'A flat has a residual current circuit breaker (RCCB), which cuts off the circuit when the currents in the live and neutral wires differ by more than 30 mA. A person standing on the ground accidentally touches a live part of an appliance, and a current of 0.10 A flows through his body to earth. The appliance itself draws 5.0 A. Which of the following is correct?',
   ('火線電流為 5.1 A，中線電流為 5.0 A，漏電斷路器跳掣', 'the live current is 5.1 A and the neutral current is 5.0 A, so the RCCB trips'),
   [('火線及中線電流都是 5.1 A，漏電斷路器不跳掣', 'the live and neutral currents are both 5.1 A, so the RCCB does not trip'),
    ('火線電流為 5.0 A，中線電流為 4.9 A，漏電斷路器不跳掣', 'the live current is 5.0 A and the neutral current is 4.9 A, so the RCCB does not trip'),
    ('13 A 保險絲會熔斷，漏電斷路器不需要跳掣', 'the 13 A fuse blows, so the RCCB does not need to trip')], 'B',
   r'火線電流 $=5.0+0.10=5.1$ A，其中 0.10 A 經人體流到大地，中線只有 5.0 A。相差 100 mA，大於 30 mA，漏電斷路器跳掣。5.1 A 遠小於 13 A，保險絲不會熔斷。',
   r'Live current $=5.0+0.10=5.1$ A; the 0.10 A goes to earth through the body, so the neutral carries only 5.0 A. The difference is 100 mA, more than 30 mA, so the RCCB trips. 5.1 A is far below 13 A, so the fuse does not blow.')

# =====================================================================
# 地線與安全 SQ（10 題）
# =====================================================================
T = 'earth'

sq(1, r'圖示一部電暖爐的電路。電暖爐有金屬外殼，並已接地。',
   r'The figure shows the circuit of a heater. The heater has a metal casing and is earthed.',
   [P(1, 1, r'寫出連接金屬外殼的電線的名稱。', r'Name the wire connected to the metal casing.',
      r'地線 \quad 1', r'The earth wire \quad 1', '1'),
    P(3, 4, r'若火線碰到金屬外殼，解釋地線如何保護使用者。', r'If the live wire touches the metal casing, explain how the earth wire protects the user.',
      r'地線提供低電阻通路，電流由火線經外殼及地線流到大地。 \quad 1\\電流很大，保險絲熔斷，把電暖爐與火線隔開。 \quad 1\\外殼保持約 0 V，觸摸不會觸電。 \quad 1',
      r'The earth wire provides a low-resistance path; current flows from live through the casing and the earth wire to the ground. \quad 1\\The current is very large, so the fuse blows and cuts the heater off from the live wire. \quad 1\\The casing stays at about 0 V, so touching it gives no shock. \quad 1', '1+1+1')],
   **figs(appliance))

Rb = 2.5e3
Ib = 220 / Rb
sq(2, r'圖示一部金屬外殼電器的電路，地線已斷開。火線在電器內碰到外殼。一名站在地上的人觸摸外殼，人體及鞋的總電阻為 2.5 k$\Omega$。電路裝有 13 A 保險絲。',
   r'The figure shows the circuit of an appliance with a metal casing whose earth wire is broken. The live wire touches the casing inside the appliance. A person standing on the ground touches the casing; the total resistance of the body and shoes is 2.5 k$\Omega$. The circuit has a 13 A fuse.',
   [P(1, 2, r'電器能否運作？', r'Does the appliance still work?',
      r'能；發熱元件仍接在火線與中線之間。 \quad 1', r'Yes; the element is still connected between live and neutral. \quad 1', '1'),
    P(1, 2, r'描述故障電流的路徑。', r'Describe the path of the fault current.',
      r'火線 → 外殼 → 人體 → 大地 \quad 1', r'Live wire → casing → body → ground \quad 1', '1'),
    P(2, 2, r'計算流經人體的電流。', r'Calculate the current through the person.',
      r'$I=\dfrac{220}{2.5\times10^3}$ \quad 1M\\$=%s$ A（%s mA） \quad 1A' % (sf(Ib, 2), sf(Ib * 1e3, 2)),
      r'$I=\dfrac{220}{2.5\times10^3}$ \quad 1M\\$=%s$ A (%s mA) \quad 1A' % (sf(Ib, 2), sf(Ib * 1e3, 2)), '1M+1A'),
    P(1, 2, r'解釋為何保險絲不能保護此人。', r'Explain why the fuse cannot protect the person.',
      r'電流遠小於 13 A，保險絲不會熔斷，但已足以致命。 \quad 1', r'The current is far below 13 A, so the fuse does not blow, but it is enough to kill. \quad 1', '1')],
   **figs(appliance, broken_earth=True, fault='L', person=True))

sq(1, r'一部攪拌機的外殼印有雙重絕緣標誌，電源線只有兩條電線。',
   r'A blender has the double-insulation symbol on its casing, and its power cable has only two wires.',
   [P(1, 2, r'寫出電源線內兩條電線的名稱。', r'Name the two wires in the power cable.',
      r'火線及中線 \quad 1', r'The live wire and the neutral wire \quad 1', '1'),
    P(2, 3, r'「雙重絕緣」是甚麼意思？', r'What is meant by "double insulation"?',
      r'帶電部分有兩層絕緣（如電線絕緣層及絕緣外殼）， \quad 1\\即使一層損壞，人仍不會接觸帶電部分。 \quad 1',
      r'The live parts are covered by two layers of insulation (e.g. the wire insulation and an insulating casing), \quad 1\\so even if one layer fails a person still cannot touch a live part. \quad 1', '1+1'),
    P(1, 2, r'為何這部攪拌機不需要地線？', r'Why does this blender not need an earth wire?',
      r'外殼是絕緣體，不會帶電，接地亦沒有作用。 \quad 1', r'The casing is an insulator and cannot become live, so earthing it would be useless. \quad 1', '1')])

rL, rE = 0.15, 0.25
If1 = 220 / (rL + rE)
rE2 = 50.0
If2 = 220 / (rL + rE2)
sq(3, r'一部已接地的金屬外殼雪櫃裝有 13 A 保險絲。因故障，火線碰到外殼。由市電經火線到故障點的電阻為 0.15 $\Omega$，地線（包括接地點）的電阻為 0.25 $\Omega$。',
   r'An earthed refrigerator with a metal casing has a 13 A fuse. Owing to a fault, the live wire touches the casing. The resistance from the mains along the live wire to the fault is 0.15 $\Omega$, and the resistance of the earth wire (including the earth connection) is 0.25 $\Omega$.',
   [P(2, 2, r'計算故障電流。', r'Calculate the fault current.',
      r'$I=\dfrac{220}{0.15+0.25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(If1), r'$I=\dfrac{220}{0.15+0.25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(If1), '1M+1A'),
    P(1, 2, r'保險絲會否熔斷？', r'Will the fuse blow?',
      r'會，%s A 遠大於 13 A。 \quad 1' % sf(If1), r'Yes, %s A is far greater than 13 A. \quad 1' % sf(If1), '1'),
    P(3, 4, r'多年後，接地點生鏽，地線的電阻增至 50 $\Omega$。計算新的故障電流，並解釋這情況有何危險。', r'Years later, the earth connection has corroded and the earth resistance has risen to 50 $\Omega$. Calculate the new fault current and explain the danger.',
      r'$I=\dfrac{220}{0.15+50}=%s$ A \quad 1A\\小於 13 A，保險絲不會熔斷。 \quad 1\\火線一直連接外殼，外殼帶有高電壓，觸摸會觸電。 \quad 1' % sf(If2),
      r'$I=\dfrac{220}{0.15+50}=%s$ A \quad 1A\\This is less than 13 A, so the fuse does not blow. \quad 1\\The live wire stays connected to the casing, which remains at a high voltage, so touching it gives a shock. \quad 1' % sf(If2), '1A+1+1')])

Rb, Rd, Rw = 1.5e3, 200e3, 0.5e3
Id, Iw = 220 / (Rb + Rd), 220 / (Rb + Rw)
sq(2, r'一名工人的身體電阻為 1.5 k$\Omega$。他意外觸摸 220 V 的火線。他穿的鞋在乾燥時電阻為 200 k$\Omega$，鞋濕透後電阻降至 0.5 k$\Omega$。已知超過 50 mA 的電流可以致命。',
   r'The resistance of a worker’s body is 1.5 k$\Omega$. He accidentally touches the 220 V live wire. His shoes have a resistance of 200 k$\Omega$ when dry, which drops to 0.5 k$\Omega$ when they are soaked. A current of more than 50 mA can kill.',
   [P(2, 3, r'分別計算鞋乾燥及濕透時流經他身體的電流。', r'Calculate the current through his body when the shoes are dry and when they are soaked.',
      r'乾：$I=\dfrac{220}{1.5\times10^3+200\times10^3}=%s$ mA \quad 1A\\濕：$I=\dfrac{220}{1.5\times10^3+0.5\times10^3}=%s$ mA \quad 1A' % (sf(Id * 1e3, 2), sf(Iw * 1e3, 3)),
      r'Dry: $I=\dfrac{220}{1.5\times10^3+200\times10^3}=%s$ mA \quad 1A\\Soaked: $I=\dfrac{220}{1.5\times10^3+0.5\times10^3}=%s$ mA \quad 1A' % (sf(Id * 1e3, 2), sf(Iw * 1e3, 3)), '1A+1A'),
    P(1, 2, r'哪一種情況可能致命？', r'In which case could the shock be fatal?',
      r'鞋濕透時（%s mA > 50 mA） \quad 1' % sf(Iw * 1e3, 3), r'When the shoes are soaked (%s mA > 50 mA) \quad 1' % sf(Iw * 1e3, 3), '1'),
    P(1, 2, r'即使穿着乾燥的絕緣鞋，若他另一隻手同時觸摸中線，仍會觸電。解釋原因。', r'Even with dry insulating shoes, he would still get a shock if his other hand touched the neutral wire at the same time. Explain why.',
      r'電流由火線經兩手及身體流到中線，鞋不在電流通路上。 \quad 1', r'The current flows from live through his hands and body to neutral; the shoes are not in this path. \quad 1', '1')])

sq(2, r'工人在大廈外牆使用電鑽時，一隻手意外碰到外露的火線。',
   r'A worker using an electric drill on the outside wall of a building accidentally touches an exposed live wire with one hand.',
   [P(1, 2, r'若他站在乾燥的木梯上，只碰到火線而沒有接觸其他物件，會否觸電？解釋。', r'If he stands on a dry wooden ladder and touches only the live wire and nothing else, will he get a shock? Explain.',
      r'不會（或電流極小）；身體與大地之間是絕緣的木梯，沒有完整通路。 \quad 1', r'No (or only a tiny current); the dry wooden ladder insulates him from the ground, so there is no complete path. \quad 1', '1'),
    P(2, 3, r'若他另一隻手同時握着接地的金屬水管，解釋會發生甚麼。', r'Explain what happens if his other hand is holding an earthed metal water pipe at the same time.',
      r'火線與水管（大地）之間有 220 V， \quad 1\\電流由火線經雙手及身體流到水管，他會觸電。 \quad 1',
      r'There is 220 V between the live wire and the pipe (earth), \quad 1\\so a current flows from live through his hands and body to the pipe, and he gets a shock. \quad 1', '1+1'),
    P(1, 2, r'電鑽的外殼是金屬，寫出一項令使用者安全的措施。', r'The drill has a metal casing. State one measure that keeps the user safe.',
      r'把外殼接地／使用雙重絕緣電鑽／使用漏電斷路器（任何一項）。 \quad 1', r'Earth the casing / use a double-insulated drill / use an RCCB (any one). \quad 1', '1')])

sq(2, r'圖示一個三腳插頭的接線，黃綠色電線在端子 X 處鬆脫。插頭連接一部金屬外殼的電飯煲。',
   r'The figure shows the wiring of a three-pin plug in which the green/yellow wire has come loose from terminal X. The plug is connected to a rice cooker with a metal casing.',
   [P(1, 2, r'電飯煲能否正常運作？解釋。', r'Does the rice cooker work normally? Explain.',
      r'能；正常運作只需火線和中線，地線沒有電流。 \quad 1', r'Yes; normal operation needs only the live and neutral wires, and the earth wire carries no current. \quad 1', '1'),
    P(2, 3, r'若之後火線在電飯煲內碰到外殼，解釋為何保險絲不會熔斷。', r'If the live wire later touches the casing inside the cooker, explain why the fuse does not blow.',
      r'外殼沒有接地，沒有低電阻通路到大地， \quad 1\\電路沒有大電流，保險絲不會熔斷，外殼一直帶電。 \quad 1',
      r'The casing is not earthed, so there is no low-resistance path to the ground; \quad 1\\no large current flows, so the fuse does not blow and the casing stays live. \quad 1', '1+1'),
    P(1, 2, r'寫出一項避免地線鬆脫的接線方法。', r'State one way of wiring the plug to prevent the earth wire from coming loose.',
      r'把地線留得較長／扭緊端子螺絲／用電線夾夾緊電線（任何一項）。 \quad 1', r'Leave the earth wire longer / tighten the terminal screw / clamp the cable with the cord grip (any one). \quad 1', '1')],
   **figs(plug, wires={'X': 'gy', 'Y': 'blue', 'Z': 'brown'}, loose='X'))

sq(3, r'圖示一部電熱水爐的電路，保險絲錯誤地裝在中線上。電熱水爐的金屬外殼已接地。後來火線在電熱水爐內碰到外殼。',
   r'The figure shows the circuit of a water heater in which the fuse is wrongly installed in the neutral wire. The metal casing of the heater is earthed. Later, the live wire touches the casing inside the heater.',
   [P(1, 2, r'描述故障電流的路徑。', r'Describe the path of the fault current.',
      r'火線 → 外殼 → 地線 → 大地 \quad 1', r'Live wire → casing → earth wire → ground \quad 1', '1'),
    P(2, 3, r'解釋為何保險絲不會熔斷。', r'Explain why the fuse does not blow.',
      r'故障電流不經過中線， \quad 1\\所以中線上的保險絲沒有大電流流過。 \quad 1', r'The fault current does not pass through the neutral wire, \quad 1\\so no large current flows through the fuse in the neutral. \quad 1', '1+1'),
    P(2, 3, r'解釋這情況有何危險。', r'Explain the danger of this situation.',
      r'大電流持續流過地線，地線可能過熱甚至起火； \quad 1\\若地線之後斷開，外殼會帶火線的高電壓，觸摸會觸電。 \quad 1',
      r'A large current keeps flowing in the earth wire, which may overheat or even catch fire; \quad 1\\if the earth wire later breaks, the casing will be at the high voltage of the live wire and touching it gives a shock. \quad 1', '1+1')],
   **figs(appliance, fuse='N', switch='L', fault='L'))

Ia, Ib_ = 6.50, 6.45
dI = Ia - Ib_
sq(2, r'某住宅裝有漏電斷路器。當火線與中線的電流相差超過 30 mA 時，它會在極短時間內切斷電路。',
   r'A flat has a residual current circuit breaker (RCCB). When the currents in the live and neutral wires differ by more than 30 mA, it cuts off the circuit within a very short time.',
   [P(1, 2, r'電器正常運作時，火線與中線的電流有何關係？', r'When an appliance works normally, how is the current in the live wire related to that in the neutral wire?',
      r'兩者相等。 \quad 1', r'They are equal. \quad 1', '1'),
    P(2, 3, r'一部洗衣機漏電，火線電流為 6.50 A，中線電流為 6.45 A。漏電斷路器會否跳掣？試加以解釋。', r'A washing machine has a leakage fault. The live current is 6.50 A and the neutral current is 6.45 A. Will the RCCB trip? Explain.',
      r'相差 $=6.50-6.45=%s$ A $=%s$ mA \quad 1M\\大於 30 mA，會跳掣。 \quad 1A' % (sf(dI, 1), sf(dI * 1e3, 2)),
      r'Difference $=6.50-6.45=%s$ A $=%s$ mA \quad 1M\\This exceeds 30 mA, so it trips. \quad 1A' % (sf(dI, 1), sf(dI * 1e3, 2)), '1M+1A'),
    P(1, 2, r'為何 13 A 保險絲不能在這情況下保護使用者？', r'Why can a 13 A fuse not protect the user in this situation?',
      r'總電流只有 6.50 A，小於 13 A，保險絲不會熔斷。 \quad 1', r'The total current is only 6.50 A, less than 13 A, so the fuse does not blow. \quad 1', '1')])

sq(1, r'以下是一些家居用電安全的做法。',
   r'The following are some safety practices in using electricity at home.',
   [P(2, 3, r'解釋為何金屬外殼的電器要接地。', r'Explain why appliances with metal casings should be earthed.',
      r'若火線碰到外殼，大電流經地線流到大地，保險絲熔斷； \quad 1\\外殼不會帶電，觸摸不會觸電。 \quad 1',
      r'If the live wire touches the casing, a large current flows through the earth wire to the ground and the fuse blows; \quad 1\\the casing does not stay live, so touching it gives no shock. \quad 1', '1+1'),
    P(1, 2, r'解釋為何不應用濕手觸摸開關。', r'Explain why switches should not be touched with wet hands.',
      r'濕的皮膚電阻小，觸電時電流較大。 \quad 1', r'Wet skin has a lower resistance, so the current in a shock would be larger. \quad 1', '1'),
    P(1, 2, r'有人把三腳插頭的地線插腳折斷，以便插入兩孔插座。為何這樣做危險？', r'Someone breaks off the earth pin of a three-pin plug so that it fits a two-hole socket. Why is this dangerous?',
      r'電器外殼不再接地，漏電時外殼會帶電而保險絲不會熔斷。 \quad 1', r'The casing is no longer earthed, so in a fault the casing becomes live and the fuse does not blow. \quad 1', '1')])

# =====================================================================
# 地線與安全 S（7 題）
# =====================================================================
R, tb = 0.40, 0.010
I = 220 / R
Qc = I * tb
s(1, 2, 3, r'一部已接地的金屬外殼電熨斗內，火線碰到外殼。由火線經外殼及地線到大地的總電阻為 0.40 $\Omega$。保險絲在 0.010 s 後熔斷。求在這段時間內經地線流到大地的電荷量。',
  r'Inside an earthed electric iron with a metal casing, the live wire touches the casing. The total resistance from the live wire through the casing and the earth wire to the ground is 0.40 $\Omega$. The fuse melts after 0.010 s. Find the charge that flows through the earth wire to the ground during this time.',
  r'$I=\dfrac{V}{R}=\dfrac{220}{0.40}=%s$ A \quad 1M\\$Q=It=%s\times0.010=%s$ C \quad 1A' % (sf(I), sf(I), sf(Qc)),
  r'$I=\dfrac{V}{R}=\dfrac{220}{0.40}=%s$ A \quad 1M\\$Q=It=%s\times0.010=%s$ C \quad 1A' % (sf(I), sf(I), sf(Qc)))

Rb, Rs = 2.0e3, 8.0e3
I = 220 / (Rb + Rs)
s(2, 2, 3, r'一部金屬外殼電器的地線斷了，而火線碰到外殼。一名站在地上的人觸摸外殼，他的身體電阻為 2.0 k$\Omega$，鞋的電阻為 8.0 k$\Omega$。求流經他身體的電流。',
  r'The earth wire of an appliance with a metal casing is broken and the live wire touches the casing. A person standing on the ground touches the casing. His body has a resistance of 2.0 k$\Omega$ and his shoes 8.0 k$\Omega$. Find the current through his body.',
  r'$I=\dfrac{220}{2.0\times10^3+8.0\times10^3}$ \quad 1M\\$=%s$ A（%s mA） \quad 1A' % (sf(I, 2), sf(I * 1e3, 2)),
  r'$I=\dfrac{220}{2.0\times10^3+8.0\times10^3}$ \quad 1M\\$=%s$ A (%s mA) \quad 1A' % (sf(I, 2), sf(I * 1e3, 2)))

R = 1.2e3
I = 220 / R
s(2, 2, 3, r'一名站在絕緣墊上的人一隻手觸摸火線，另一隻手觸摸中線。兩手之間的身體電阻為 1.2 k$\Omega$。求流經身體的電流。',
  r'A person standing on an insulating mat touches the live wire with one hand and the neutral wire with the other. The resistance of the body between the hands is 1.2 k$\Omega$. Find the current through the body.',
  r'絕緣墊不在通路上：$I=\dfrac{220}{1.2\times10^3}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I),
  r'The mat is not in the path: $I=\dfrac{220}{1.2\times10^3}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I))

R = 40.0
I = 220 / R
Pw = 220 * I
s(2, 3, 4, r'一部已接地電器的接地點生鏽，地線電阻增至 40 $\Omega$。火線碰到外殼。（忽略火線的電阻。）求故障電流，判斷 13 A 保險絲會否熔斷，並求地線消耗的功率。',
  r'The earth connection of an earthed appliance has corroded and the earth resistance has risen to 40 $\Omega$. The live wire touches the casing. (Ignore the resistance of the live wire.) Find the fault current, decide whether the 13 A fuse will blow, and find the power dissipated in the earth path.',
  r'$I=\dfrac{220}{40}=%s$ A \quad 1A\\小於 13 A，保險絲不會熔斷 \quad 1\\$P=VI=220\times%s=%s$ W \quad 1A' % (sf(I, 2), sf(I, 2), sf(Pw, 3)),
  r'$I=\dfrac{220}{40}=%s$ A \quad 1A\\Less than 13 A, so the fuse does not blow \quad 1\\$P=VI=220\times%s=%s$ W \quad 1A' % (sf(I, 2), sf(I, 2), sf(Pw, 3)))

Imin = 5 * 13
Rmax = 220 / Imin
s(3, 2, 4, r'一個 13 A 保險絲在電流達到額定值的 5 倍時，會在 0.1 s 內熔斷。一部已接地電器的火線碰到外殼，要保險絲在 0.1 s 內熔斷，由火線經外殼及地線到大地的總電阻最大可以是多少？',
  r'A 13 A fuse blows within 0.1 s when the current reaches 5 times its rating. In an earthed appliance the live wire touches the casing. For the fuse to blow within 0.1 s, what is the maximum total resistance from the live wire through the casing and earth wire to the ground?',
  r'$I_\text{min}=5\times13=%d$ A \quad 1M\\$R_\text{max}=\dfrac{220}{%d}=%s\ \Omega$ \quad 1A' % (Imin, Imin, sf(Rmax)),
  r'$I_\text{min}=5\times13=%d$ A \quad 1M\\$R_\text{max}=\dfrac{220}{%d}=%s\ \Omega$ \quad 1A' % (Imin, Imin, sf(Rmax)))

R = 800.0
I = 220 / R
s(1, 2, 3, r'一名雙手濕透的人站在地上觸摸 220 V 的火線，他的身體電阻（連接觸點）約為 800 $\Omega$。求流經他身體的電流。',
  r'A person with soaking wet hands, standing on the ground, touches the 220 V live wire. The resistance of his body (including contacts) is about 800 $\Omega$. Find the current through his body.',
  r'$I=\dfrac{220}{800}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 3),
  r'$I=\dfrac{220}{800}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 3))

Rb, Imax = 2.0e3, 1.0e-3
Rtot = 220 / Imax
Rsh = Rtot - Rb
s(3, 3, 4, r'一部金屬外殼電器的地線斷了，火線碰到外殼。一名工人站在地上觸摸外殼，他的身體電阻為 2.0 k$\Omega$。要令流經他身體的電流不超過 1.0 mA，他所穿的鞋最少要有多大的電阻？',
  r'The earth wire of an appliance with a metal casing is broken and the live wire touches the casing. A worker standing on the ground touches the casing; his body resistance is 2.0 k$\Omega$. What is the minimum resistance of his shoes so that the current through his body does not exceed 1.0 mA?',
  r'$R_\text{總}=\dfrac{220}{1.0\times10^{-3}}=%s\ \Omega$ \quad 1M\\$R_\text{鞋}=%s-2.0\times10^3$ \quad 1M\\$=%s$ k$\Omega$ \quad 1A' % (r'2.2\times10^{5}', r'2.2\times10^{5}', sf(Rsh / 1e3, 3)),
  r'$R_\text{total}=\dfrac{220}{1.0\times10^{-3}}=%s\ \Omega$ \quad 1M\\$R_\text{shoes}=%s-2.0\times10^3$ \quad 1M\\$=%s$ k$\Omega$ \quad 1A' % (r'2.2\times10^{5}', r'2.2\times10^{5}', sf(Rsh / 1e3, 3)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('wiring', 'MC'): 33, ('wiring', 'SQ'): 20, ('wiring', 'S'): 13,
                           ('earth', 'MC'): 17, ('earth', 'SQ'): 10, ('earth', 'S'): 7}), cnt
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh']
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a


_selfcheck()
