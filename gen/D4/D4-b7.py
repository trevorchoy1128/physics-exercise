# D4 新題（批次 D4-b7）：交流電、保險絲與斷路器、家居接線
# focus：綜合題及難題——生活情境（熱水爐、電熱水壺）多步計算及安全分析
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有溫度計／燈泡圖像）

TOPICS = {
    'ac': {'zh': '交流電', 'en': 'Alternating current'},
    'fuse': {'zh': '保險絲與斷路器', 'en': 'Fuses and circuit breakers'},
    'wiring': {'zh': '家居接線', 'en': 'Household wiring'},
}
T = 'ac'
RT2 = math.sqrt(2)
C_W = 4200  # 水的比熱容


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
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def U(x, unit, n=3):
    return '%s %s' % (sf(x, n), unit)


OM = r'$\Omega$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line width=0.6pt]'
END = r'\end{tikzpicture}'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def cro(L, amp, per, nx=10, ny=8, s=0.55, shape='sine', yg=None, tb=None, phase=0.0):
    """示波器屏幕：nx×ny 正方形格（每格 s cm）。amp：峰值（格）；per：周期（格）。"""
    W, H = nx * s, ny * s
    b = PIC + r'\draw[gray!55,line width=0.3pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (s, W, H)
    b += r'\draw[line width=0.9pt] (0,0) rectangle (%.3f,%.3f);' % (W, H)
    b += r'\draw[gray,line width=0.5pt] (0,%.3f) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (H / 2, W, H / 2, W / 2, W / 2, H)
    for i in range(1, nx * 5):
        x = i * s / 5
        b += r'\draw[gray,line width=0.3pt] (%.3f,%.3f) -- ++(0,0.09);' % (x, H / 2 - 0.045)
    for j in range(1, ny * 5):
        y = j * s / 5
        b += r'\draw[gray,line width=0.3pt] (%.3f,%.3f) -- ++(0.09,0);' % (W / 2 - 0.045, y)
    pts = []
    N = 240
    for i in range(N + 1):
        xd = nx * i / N
        ph = 2 * math.pi * xd / per + phase
        yd = amp * math.sin(ph)
        pts.append('(%.3f,%.3f)' % (xd * s, H / 2 + yd * s))
    if shape == 'sine':
        b += r'\draw[line width=1.2pt] plot[smooth] coordinates {%s};' % ' '.join(pts)
    else:  # 方波
        seg = []
        x = 0.0
        hi = True
        while x < nx - 1e-9:
            x2 = min(x + per / 2, nx)
            y = H / 2 + (amp if hi else -amp) * s
            seg.append('(%.3f,%.3f) -- (%.3f,%.3f)' % (x * s, y, x2 * s, y))
            if x2 < nx:
                seg.append('(%.3f,%.3f) -- (%.3f,%.3f)' % (x2 * s, y, x2 * s, H / 2 - (amp if hi else -amp) * s))
            hi = not hi
            x = x2
        b += r'\draw[line width=1.2pt] %s;' % ' '.join(seg)
    if yg or tb:
        if L == 'zh':
            t = 'Y 增益：%s/格\\qquad 時基：%s/格' % (yg, tb)
        else:
            t = 'Y-gain: %s/div\\qquad time base: %s/div' % (yg, tb)
        b += r'\node[below,inner sep=4pt] at (%.3f,0) {%s};' % (W / 2, t)
    return b + END


def vt(L, v0, T_ms, shape='sine', ylab='V', yunit='V', cycles=2, v0lab=None, tlabs=None, w=6.4, h=1.4):
    """V-t（或 I-t）線圖。v0：峰值（顯示在 y 軸）；T_ms：周期（ms）。"""
    X = lambda t: w * t / (cycles * T_ms)
    b = PIC
    b += r'\draw[-{Stealth[length=2.2mm]}] (0,%.3f) -- (0,%.3f) node[left] {$%s$ / %s};' % (-h - 0.4, h + 0.6, ylab, yunit)
    b += r'\draw[-{Stealth[length=2.2mm]}] (0,0) -- (%.3f,0) node[right] {$t$ / ms};' % (w + 0.6)
    lab = v0lab if v0lab else sf(v0, 2) if v0 != int(v0) else '%d' % v0
    b += r'\draw[dashed,gray] (0,%.3f) -- (%.3f,%.3f) (0,%.3f) -- (%.3f,%.3f);' % (h, w, h, -h, w, -h)
    b += r'\node[left] at (0,%.3f) {%s}; \node[left] at (0,%.3f) {$-$%s};' % (h, lab, -h, lab)
    if shape == 'sine':
        pts = ' '.join('(%.3f,%.3f)' % (w * i / 240, h * math.sin(2 * math.pi * cycles * i / 240)) for i in range(241))
        b += r'\draw[line width=1.2pt] plot[smooth] coordinates {%s};' % pts
    else:
        seg = []
        for k in range(cycles * 2):
            y = h if k % 2 == 0 else -h
            x1, x2 = X(k * T_ms / 2), X((k + 1) * T_ms / 2)
            seg.append('(%.3f,%.3f) -- (%.3f,%.3f)' % (x1, y, x2, y))
            if k < cycles * 2 - 1:
                seg.append('(%.3f,%.3f) -- (%.3f,%.3f)' % (x2, y, x2, -y))
        b += r'\draw[line width=1.2pt] %s;' % ' '.join(seg)
    ticks = tlabs if tlabs is not None else [(k * T_ms / 2) for k in range(1, cycles * 2 + 1)]
    for t in ticks:
        x = X(t)
        tl = ('%g' % t)
        b += r'\draw (%.3f,0.08) -- (%.3f,-0.08);' % (x, x)
        k = round(2 * t / T_ms)
        pos = 'below right' if (shape != 'sine' or k % 2 == 0) else 'below left'
        b += r'\node[%s,inner sep=1.5pt,font=\footnotesize] at (%.3f,0) {%s};' % (pos, x, tl)
    return b + END


TXT = {
    'zh': {'L': '火線 L', 'N': '中線 N', 'E': '地線 E', 'case': '金屬外殼', 'el': '發熱元件', 'fuse': '保險絲',
           'sw': '開關', 'cu': '配電箱', 'grip': '電線夾', 'cord': '電線', 'rccb': '漏電斷路器', 'body': '人體',
           'brk': '斷開', 'mains': '市電', 'el1': '元件 1', 'el2': '元件 2'},
    'en': {'L': 'live L', 'N': 'neutral N', 'E': 'earth E', 'case': 'metal case', 'el': 'heating element', 'fuse': 'fuse',
           'sw': 'switch', 'cu': 'consumer unit', 'grip': 'cord grip', 'cord': 'cable', 'rccb': 'RCCB', 'body': 'body',
           'brk': 'broken', 'mains': 'mains', 'el1': 'element 1', 'el2': 'element 2'},
}


def appliance(L, fuse='L', switch='L', earth='ok', case=True, pts=None, ellab=True, touch=None):
    """家居電器電路：左邊市電 L、N、E；fuse/switch 裝在 'L' 或 'N'；earth = 'ok'/'broken'/None。
    pts：{名稱: (x, y)} 標示的點。touch：(x, y) 外殼碰到火線的位置（畫一條短線）。"""
    t = TXT[L]
    yL, yN, yE = 2.4, 0.0, -1.3
    xe = 7.2
    b = PIC
    for y, k in ((yL, 'L'), (yN, 'N')) + (((yE, 'E'),) if earth else ()):
        b += r'\fill (0,%.2f) circle (1.6pt); \node[left] at (-0.05,%.2f) {%s};' % (y, y, t[k])
    # 火線
    comps = []
    if fuse == 'L':
        comps.append(('fuse', t['fuse']))
    if switch == 'L':
        comps.append(('nos', t['sw']))
    x = 0.0
    seglen = 2.4
    for c in comps:
        b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f) to[%s,l={%s}] (%.2f,%.2f);' % (x, yL, x + 0.4, yL, c[0], c[1], x + 0.4 + 1.6, yL)
        x += 2.0
    b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (x, yL, xe, yL)
    # 中線
    comps = []
    if fuse == 'N':
        comps.append(('fuse', t['fuse']))
    if switch == 'N':
        comps.append(('nos', t['sw']))
    x = 0.0
    for c in comps:
        b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f) to[%s,l_={%s}] (%.2f,%.2f);' % (x, yN, x + 0.4, yN, c[0], c[1], x + 0.4 + 1.6, yN)
        x += 2.0
    b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (x, yN, xe, yN)
    # 發熱元件
    b += r'\draw (%.2f,%.2f) to[R] (%.2f,%.2f);' % (xe, yL, xe, yN)
    if ellab:
        b += r'\node[right,inner sep=6pt] at (%.2f,%.2f) {%s};' % (xe + 0.15, (yL + yN) / 2, t['el'])
    if case:
        cx0, cx1, cy0, cy1 = 5.6, 10.5, -0.55, 3.0
        b += r'\draw[line width=1.4pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (cx0, cy0, cx1, cy1)
        b += r'\node[below left,inner sep=3pt] at (%.2f,%.2f) {%s};' % (cx1, cy1, t['case'])
        if earth:
            xg = 8.4
            if earth == 'broken':
                b += r'\draw (0,%.2f) -- (4.0,%.2f) (4.5,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (yE, yE, yE, xg, yE, xg, cy0)
                b += r'\node[below,inner sep=3pt] at (4.25,%.2f) {%s};' % (yE, t['brk'])
            else:
                b += r'\draw (0,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (yE, xg, yE, xg, cy0)
            b += r'\fill (%.2f,%.2f) circle (1.6pt);' % (xg, cy0)
    if touch:
        tx = touch
        b += r'\draw[line width=1.0pt,dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (tx, yL, tx, 3.0)
    for k, (px, py) in (pts or {}).items():
        b += r'\fill (%.2f,%.2f) circle (1.8pt); \node[above,inner sep=3pt] at (%.2f,%.2f) {%s};' % (px, py, px, py, k)
    return b + END


def plug(L, wl=None, pinlab=True, loose=None):
    """三腳插頭背面（拆去面蓋）。wl = {'E': 標籤, 'N': 標籤, 'L': 標籤} 寫在各電線旁。"""
    t = TXT[L]
    b = PIC
    b += r'\draw[line width=1.1pt,rounded corners=10pt] (0,0) rectangle (6.4,6.0);'
    # 插腳
    b += r'\draw[fill=gray!25] (2.45,4.2) rectangle (2.95,5.4);'      # E
    b += r'\draw[fill=gray!25] (0.6,2.35) rectangle (1.8,2.85);'      # N
    b += r'\draw[fill=gray!25] (3.6,2.35) rectangle (4.8,2.85);'      # L
    if pinlab:
        b += r'\node at (2.7,5.65) {E}; \node[left] at (0.6,2.6) {N}; \node[right] at (4.8,2.6) {L};'
    # 保險絲：在 L 插腳上方
    b += r'\draw (4.2,2.85) -- (4.2,3.2);'
    b += r'\draw (4.2,3.2) to[fuse] (4.2,4.6);'
    b += r'\node[right,inner sep=4pt] at (4.35,3.9) {%s};' % t['fuse']
    # 電線夾及電線
    b += r'\draw (2.0,-0.3) -- (2.0,0.95) (3.4,-0.3) -- (3.4,0.95);'
    b += r'\draw[fill=gray!60] (1.6,0.95) rectangle (3.8,1.25);'
    b += r'\node[below right,inner sep=2pt,font=\footnotesize] at (3.8,0.95) {%s};' % t['grip']
    ends = {'N': (1.2, 2.85), 'E': (2.7, 4.2), 'L': (4.2, 4.6)}
    paths = {'N': r'(2.3,1.25) .. controls (2.1,1.9) and (1.3,1.9) .. (1.2,2.85)',
             'E': r'(2.7,1.25) -- (2.7,4.2)',
             'L': r'(3.1,1.25) .. controls (3.4,3.4) and (3.5,4.9) .. (4.2,4.6)'}
    lp = {'N': (1.45, 1.6, 'left'), 'E': (2.7, 3.65, 'left'), 'L': (3.42, 1.75, 'right')}
    if wl and L in wl:
        wl = wl[L]
    for k in 'NEL':
        b += r'\draw[line width=1.6pt] %s;' % paths[k]
        b += r'\fill (%.2f,%.2f) circle (2.2pt);' % ends[k]
        if wl and k in wl:
            x, y, side = lp[k]
            b += r'\node[%s,inner sep=2pt,font=\footnotesize] at (%.2f,%.2f) {%s};' % (side, x, y, wl[k])
    return b + END


def ring(L, socks=('P', 'Q', 'R', 'S'), Xbreak=None, res=None, load=None):
    """環形電路示意圖：配電箱在左，電纜由配電箱出發經各插座再回到配電箱。"""
    t = TXT[L]
    b = PIC
    b += r'\draw[line width=1.0pt] (-0.4,0.6) rectangle (1.4,2.4); \node[align=center] at (0.5,1.5) {%s};' % t['cu'].replace(' ', '\\\\')
    # 路徑：(1.4,2.0) -> (1.4? ) 頂線至右，下來，底線回來
    b += r'\draw[line width=1.3pt] (1.4,2.0) -- (2.0,2.0) -- (2.0,3.4) -- (9.0,3.4) -- (9.0,-0.4) -- (2.0,-0.4) -- (2.0,1.0) -- (1.4,1.0);'
    pos = {4: [(3.8, 3.4), (7.2, 3.4), (9.0, 1.5), (5.5, -0.4)], 3: [(4.4, 3.4), (9.0, 1.5), (4.4, -0.4)]}[len(socks)]
    for (x, y), s in zip(pos, socks):
        b += r'\draw[fill=white,line width=0.9pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x - 0.32, y - 0.32, x + 0.32, y + 0.32)
        b += r'\fill (%.2f,%.2f) circle (1.3pt) (%.2f,%.2f) circle (1.3pt) (%.2f,%.2f) circle (1.3pt);' % (x, y + 0.13, x - 0.13, y - 0.1, x + 0.13, y - 0.1)
        if x == 9.0:
            b += r'\node[right,inner sep=6pt] at (%.2f,%.2f) {%s};' % (x + 0.2, y, s)
        elif y > 1:
            b += r'\node[above,inner sep=6pt] at (%.2f,%.2f) {%s};' % (x, y + 0.2, s)
        else:
            b += r'\node[below,inner sep=6pt] at (%.2f,%.2f) {%s};' % (x, y - 0.2, s)
    if Xbreak:
        x, y = Xbreak
        b += r'\node[fill=white,inner sep=1pt] at (%.2f,%.2f) {$\times$}; \node[above,inner sep=3pt] at (%.2f,%.2f) {X};' % (x, y, x, y + 0.1)
    if res:
        for (x, y, txt, side) in res:
            b += r'\node[%s,inner sep=3pt,font=\footnotesize,align=center] at (%.2f,%.2f) {%s};' % (side, x, y, txt)
    if load:
        b += load
    return b + END


def lighting(L, lamps, fuse=True):
    """照明電路：上線火線、下線中線；lamps = [(標籤, 開關位置 'L'/'N', 開關標籤)]。"""
    t = TXT[L]
    n = len(lamps)
    x0, dx = 2.6, 2.6
    xe = x0 + (n - 1) * dx
    yL, yN = 3.6, 0.0
    b = PIC
    b += r'\fill (0,%.2f) circle (1.6pt) (0,%.2f) circle (1.6pt);' % (yL, yN)
    b += r'\node[left] at (-0.05,%.2f) {%s}; \node[left] at (-0.05,%.2f) {%s};' % (yL, t['L'], yN, t['N'])
    if fuse:
        b += r'\draw (0,%.2f) to[fuse,l={%s}] (1.6,%.2f) -- (%.2f,%.2f);' % (yL, t['fuse'], yL, xe, yL)
    else:
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (yL, xe, yL)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (yN, xe, yN)
    for i, (lab, sw, swl) in enumerate(lamps):
        x = x0 + i * dx
        if sw == 'L':
            b += r'\draw (%.2f,%.2f) to[nos,l={%s}] (%.2f,%.2f) to[lamp,l={%s}] (%.2f,%.2f);' % (x, yL, swl, x, 1.8, lab, x, yN)
        else:
            b += r'\draw (%.2f,%.2f) to[lamp,l={%s}] (%.2f,%.2f) to[nos,l={%s}] (%.2f,%.2f);' % (x, yL, lab, x, 1.8, swl, x, yN)
        if i < n - 1 or True:
            b += r'\fill (%.2f,%.2f) circle (1.5pt) (%.2f,%.2f) circle (1.5pt);' % (x, yL, x, yN) if i < n - 1 else ''
    return b + END


def table(L, rows, cw=2.0, hw=3.0, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格（第一行為表頭）。"""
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


def tablev(L, head, rows, cws):
    """直排表格：head = [欄標題...]，rows = [[值...], ...]，cws = 各欄寬。"""
    rh = 0.62
    W = sum(cws)
    H = rh * (len(rows) + 1)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows) + 1):
        b += r'\draw%s (0,%.2f) -- (%.2f,%.2f);' % ('[line width=0.9pt]' if r == 1 else '', -r * rh, W, -r * rh)
    x = 0
    xs = []
    for c in cws:
        xs.append(x + c / 2)
        x += c
        if x < W - 1e-6:
            b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, row in enumerate([head] + rows):
        y = -(r + 0.5) * rh
        for c, v in enumerate(row):
            b += r'\node at (%.2f,%.2f) {%s};' % (xs[c], y, v)
    return b + END


def twoel(L):
    """兩個發熱元件並聯，各有開關 S1、S2；保險絲在火線。"""
    t = TXT[L]
    b = PIC
    yL, yN = 3.0, 0.0
    b += r'\fill (0,%.2f) circle (1.6pt) (0,%.2f) circle (1.6pt);' % (yL, yN)
    b += r'\node[left] at (-0.05,%.2f) {%s}; \node[left] at (-0.05,%.2f) {%s};' % (yL, t['L'], yN, t['N'])
    b += r'\draw (0,%.2f) to[fuse,l={%s}] (2.0,%.2f) -- (6.6,%.2f);' % (yL, t['fuse'], yL, yL)
    b += r'\draw (0,%.2f) -- (6.6,%.2f);' % (yN, yN)
    for x, s, e in ((3.6, 'S$_1$', t['el1']), (6.6, 'S$_2$', t['el2'])):
        b += r'\draw (%.2f,%.2f) to[nos,l_={%s}] (%.2f,1.6) to[R,l_={%s}] (%.2f,%.2f);' % (x, yL, s, x, e, x, yN)
    b += r'\fill (3.6,%.2f) circle (1.5pt) (3.6,%.2f) circle (1.5pt);' % (yL, yN)
    return b + END


def rccbfig(L, person=True):
    """漏電斷路器保護的電路：RCCB 方盒同時套住火線及中線；人觸碰火線並經人體到大地。"""
    t = TXT[L]
    b = PIC
    yL, yN = 2.4, 0.0
    b += r'\fill (0,%.2f) circle (1.6pt) (0,%.2f) circle (1.6pt);' % (yL, yN)
    b += r'\node[left] at (-0.05,%.2f) {%s}; \node[left] at (-0.05,%.2f) {%s};' % (yL, t['L'], yN, t['N'])
    b += r'\draw[line width=1.0pt,dashed] (1.0,-0.5) rectangle (2.8,2.9); \node[above] at (1.9,2.9) {%s};' % t['rccb']
    b += r'\draw (0,%.2f) -- (4.8,%.2f) to[fuse,l={%s}] (6.4,%.2f) -- (8.0,%.2f);' % (yL, yL, t['fuse'], yL, yL)
    b += r'\draw (0,%.2f) -- (8.0,%.2f);' % (yN, yN)
    b += r'\draw (8.0,%.2f) to[R,l_={%s}] (8.0,%.2f);' % (yL, t['el'], yN)
    b += r'\draw[-{Stealth[length=2mm]}] (3.1,2.75) -- (3.8,2.75) node[right] {$I_\mathrm{L}$};'
    b += r'\draw[-{Stealth[length=2mm]}] (3.8,-0.35) -- (3.1,-0.35); \node[right] at (3.8,-0.35) {$I_\mathrm{N}$};'
    if person:
        b += r'\draw (8.0,%.2f) -- (9.8,%.2f);' % (yL, yL)
        b += r'\fill (9.8,%.2f) circle (1.6pt) node[above] {X};' % yL
        b += r'\draw (9.8,%.2f) to[R,l={%s}] (9.8,-1.4) node[ground] {};' % (yL, t['body'])
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
Q = []
_AUTO = []   # 待分配答案字母的 MC


def mc(diff, zh, en, correct, wrong, why_zh, why_en, sort=False, **kw):
    """correct / wrong 可以是字串或 (中, 英)。sort=True：數值選項由小至大排列，答案字母由位置決定。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'why_zh': why_zh, 'why_en': why_en,
         '_c': correct, '_w': list(wrong), '_sort': sort}
    d.update(kw)
    Q.append(d)
    if not sort:
        _AUTO.append(d)
    return d


def _num(o):
    import re
    s = o[0] if isinstance(o, tuple) else o
    m = re.search(r'-?\d+(\.\d+)?', s.replace(',', ''))
    return float(m.group(0))


def _build(d, letter):
    opts = list(d['_w'])
    opts.insert('ABCD'.index(letter), d['_c'])
    d['answer'] = letter
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        c = d['_c']
        CHECK.append((d['opts_zh'], c[0] if isinstance(c, tuple) else c, letter))
        CHECK.append((d['opts_en'], c[1] if isinstance(c, tuple) else c, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, d['_c'], letter))


def _finalize():
    cnt = {k: 0 for k in 'ABCD'}
    for d in Q:
        if d['kind'] == 'MC' and d['_sort']:
            allo = sorted([d['_c']] + d['_w'], key=_num)
            letter = 'ABCD'[allo.index(d['_c'])]
            d['_w'] = [o for o in allo if o is not d['_c']]
            _build(d, letter)
            cnt[letter] += 1
    n = sum(1 for d in Q if d['kind'] == 'MC')
    target = {k: n // 4 + (1 if i < n % 4 else 0) for i, k in enumerate('ABCD')}
    pool = []
    for k in 'ABCD':
        pool += [k] * max(0, target[k] - cnt[k])
    while len(pool) < len(_AUTO):
        pool.append('ABCD'[len(pool) % 4])
    rng = random.Random(4707)
    rng.shuffle(pool)
    for d, letter in zip(_AUTO, pool):
        _build(d, letter)
    for d in Q:
        if d['kind'] == 'MC':
            for k in ('_c', '_w', '_sort'):
                d.pop(k, None)


def st(n):
    """判斷題選項 (中, 英)。"""
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sts(c, *w):
    return st(c), [st(x) for x in w]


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


def V(x, n=3):
    return sf(x, n) + ' V'


def A_(x, n=3):
    return sf(x, n) + ' A'


def W_(x, n=3):
    return sf(x, n) + ' W'


MAINS_ZH = '香港市電的電壓為 220 V（方均根值），頻率為 50 Hz。'
MAINS_EN = 'The mains supply in Hong Kong is 220 V (r.m.s.) and 50 Hz.'
RC_ZH = '假設電阻不變。'
RC_EN = 'Assume that the resistance remains unchanged.'

# =====================================================================
# 交流電 MC（17）
# =====================================================================
T = 'ac'

# ac-MC1 易：由示波器讀方均根值
amp, yg = 3, 2.0
V0 = amp * yg
mc(1,
   r'把一個正弦交流電源接到示波器，屏幕上的波形如下圖所示（屏幕上每格為正方形）。這個電壓的方均根值是多少？',
   r'A sinusoidal a.c. supply is connected to a CRO. The trace on the screen is shown below (each division on the screen is a square). What is the r.m.s. value of the voltage?',
   V(V0 / RT2), [V(V0), V(V0 * RT2), V(V0 / 2)],
   r'峰值 $V_0=%d\times2\text{ V}=%s$ V，$V_\text{rms}=\dfrac{V_0}{\sqrt2}=%s$ V。%s V 是峰值；%s V 是把峰值乘以 $\sqrt2$；%s V 是把峰值除以 2。' % (amp, sf(V0), sf(V0 / RT2), sf(V0), sf(V0 * RT2), sf(V0 / 2)),
   r'Peak $V_0=%d\times2\text{ V}=%s$ V, $V_\text{rms}=\dfrac{V_0}{\sqrt2}=%s$ V. %s V is the peak value; %s V multiplies the peak by $\sqrt2$; %s V divides the peak by 2.' % (amp, sf(V0), sf(V0 / RT2), sf(V0), sf(V0 * RT2), sf(V0 / 2)),
   **figs(cro, amp, 4, yg='2 V', tb='5 ms'))

# ac-MC2 易：由示波器讀頻率
per, tbv = 5, 2e-3
Tp = per * tbv
f = 1 / Tp
mc(1,
   r'一個交流電壓在示波器上的波形如下圖所示。這個電壓的頻率是多少？',
   r'The trace of an a.c. voltage on a CRO is shown below. What is the frequency of the voltage?',
   '%s Hz' % sf(f), ['%s Hz' % sf(f / 2), '%s Hz' % sf(2 * f), '%s Hz' % sf(1 / tbv)],
   r'一個周期佔 %d 格：$T=%d\times2\text{ ms}=%s$ ms，$f=\dfrac{1}{T}=%s$ Hz。%s Hz：把屏幕上兩個周期（20 ms）當作一個周期；%s Hz：把半個周期當作一個周期；%s Hz：以每格的時間 2 ms 當作周期。' % (per, per, sf(Tp * 1e3, 2), sf(f), sf(f / 2), sf(2 * f), sf(1 / tbv)),
   r'One period occupies %d divisions: $T=%d\times2\text{ ms}=%s$ ms, $f=\dfrac{1}{T}=%s$ Hz. %s Hz: the two cycles on the screen (20 ms) are taken as one period; %s Hz: half a period is taken as one period; %s Hz: the time per division (2 ms) is taken as the period.' % (per, per, sf(Tp * 1e3, 2), sf(f), sf(f / 2), sf(2 * f), sf(1 / tbv)),
   **figs(cro, 2.5, per, yg='5 V', tb='2 ms'))

# ac-MC3 中：電水煲的峰值電流
Pk, Vr = 1800, 220
Ir = Pk / Vr
mc(2,
   r'一個電水煲的額定值為「220 V, 1800 W」，接到香港市電 (220 V, 50 Hz) 正常運作。流過電水煲的電流的峰值是多少？',
   r'An electric kettle rated ‘220 V, 1800 W’ is connected to the mains in Hong Kong (220 V, 50 Hz) and works normally. What is the peak value of the current in the kettle?',
   A_(Ir * RT2), [A_(Ir), A_(Ir / RT2), A_(2 * Ir)],
   r'額定值的 220 V 是方均根值：$I_\text{rms}=\dfrac{P}{V}=\dfrac{1800}{220}=%s$ A，$I_0=\sqrt2\,I_\text{rms}=%s$ A。%s A 是方均根值；%s A 是錯誤地除以 $\sqrt2$；%s A 是錯誤地乘以 2。' % (sf(Ir), sf(Ir * RT2), sf(Ir), sf(Ir / RT2), sf(2 * Ir)),
   r'The 220 V in the rating is an r.m.s. value: $I_\text{rms}=\dfrac{P}{V}=\dfrac{1800}{220}=%s$ A, $I_0=\sqrt2\,I_\text{rms}=%s$ A. %s A is the r.m.s. value; %s A wrongly divides by $\sqrt2$; %s A wrongly multiplies by 2.' % (sf(Ir), sf(Ir * RT2), sf(Ir), sf(Ir / RT2), sf(2 * Ir)))

# ac-MC4 易：方均根值的意義
mc(1,
   r'以下哪一項最能描述一個交流電壓的方均根值？',
   r'Which of the following best describes the r.m.s. value of an alternating voltage?',
   ('在同一電阻中產生相同發熱功率的穩定直流電壓', 'the steady d.c. voltage that produces heat at the same rate in the same resistor'),
   [('電壓在一個周期內的平均值', 'the average value of the voltage over one cycle'),
    ('峰值電壓的一半', 'half of the peak voltage'),
    ('電流最大時的電壓值', 'the voltage at the instant when the current is maximum')],
   r'方均根值的定義：與它在同一電阻中產生相同熱效應（相同平均功率）的直流電壓。正弦交流電在一個周期內的平均值是零；$V_\text{rms}=\dfrac{V_0}{\sqrt2}$ 而非 $\dfrac{V_0}{2}$；電流最大時的電壓是峰值。',
   r'By definition, the r.m.s. value is the d.c. voltage that gives the same heating effect (same average power) in the same resistor. The average of a sinusoidal voltage over a cycle is zero; $V_\text{rms}=\dfrac{V_0}{\sqrt2}$, not $\dfrac{V_0}{2}$; the voltage when the current is maximum is the peak value.')

# ac-MC5 易：50 Hz 市電判斷
c, w = sts('13', '1', '12', '23')
mc(1,
   r'以下有關香港 220 V、50 Hz 市電的陳述，哪些正確？\\(1) 市電電壓的周期為 0.02 s。\\(2) 接在電水煲電路中的交流安培計顯示電流的峰值。\\(3) 在 1 s 內，市電電壓的大小達到最大值 100 次。',
   r'Which of the following statements about the 220 V, 50 Hz mains in Hong Kong are correct?\\(1) The period of the mains voltage is 0.02 s.\\(2) An a.c. ammeter connected in the circuit of an electric kettle shows the peak value of the current.\\(3) In 1 s, the magnitude of the mains voltage reaches its maximum value 100 times.',
   c, w,
   r'(1) $T=\dfrac{1}{50}=0.02$ s，正確。(2) 交流電錶顯示方均根值，錯誤。(3) 每個周期有一個正峰和一個負峰，50 個周期共 100 次，正確。',
   r'(1) $T=\dfrac{1}{50}=0.02$ s, correct. (2) A.c. meters show r.m.s. values, wrong. (3) Each cycle has one positive and one negative peak, so 50 cycles give 100 times, correct.')

# ac-MC6 易：同亮度的交流峰值
Vd = 9.0
mc(1,
   r'一盞燈接到 9.0 V 穩定直流電源時正常發亮。若改接到一個正弦交流電源，燈的亮度相同。這個交流電源的峰值電壓是多少？假設燈的電阻不變。',
   r'A lamp lights normally when connected to a 9.0 V steady d.c. supply. When it is connected to a sinusoidal a.c. supply instead, its brightness is the same. What is the peak voltage of the a.c. supply? Assume that the resistance of the lamp remains unchanged.',
   V(Vd * RT2), [V(Vd), V(Vd / RT2), V(2 * Vd)],
   r'亮度相同即功率相同，所以 $V_\text{rms}=9.0$ V，$V_0=\sqrt2\times9.0=%s$ V。9.00 V 是方均根值；%s V 是錯誤地除以 $\sqrt2$；%s V 是錯誤地乘以 2。' % (sf(Vd * RT2), sf(Vd / RT2), sf(2 * Vd)),
   r'The same brightness means the same power, so $V_\text{rms}=9.0$ V and $V_0=\sqrt2\times9.0=%s$ V. 9.00 V is the r.m.s. value; %s V wrongly divides by $\sqrt2$; %s V wrongly multiplies by 2.' % (sf(Vd * RT2), sf(Vd / RT2), sf(2 * Vd)))

# ac-MC7 中：電水煲到 110 V 地區
t0 = 4.0
t1 = t0 * (220 / 110) ** 2
mc(2,
   r'一個額定值為「220 V, 2200 W」的電水煲在香港把一壺水煮沸需時 4.0 分鐘。若把它帶到市電為 110 V（方均根值）的地方，用來煮沸相同的一壺水（初溫相同），需時多少？假設電水煲的電阻不變，並忽略熱量散失。',
   r'An electric kettle rated ‘220 V, 2200 W’ takes 4.0 minutes to boil a kettle of water in Hong Kong. It is taken to a place where the mains is 110 V (r.m.s.) and used to boil the same amount of water with the same initial temperature. How long does it take? Assume that the resistance of the kettle remains unchanged and neglect heat loss.',
   ('%s 分鐘' % sf(t1, 2), '%s minutes' % sf(t1, 2)),
   [('%s 分鐘' % sf(t0 * 2, 2), '%s minutes' % sf(t0 * 2, 2)), ('%s 分鐘' % sf(t0, 2), '%s minutes' % sf(t0, 2)),
    ('%s 分鐘' % sf(t0 / 2, 2), '%s minutes' % sf(t0 / 2, 2))],
   r'$P=\dfrac{V^2}{R}$，電壓減半，功率變為 $\dfrac14$（550 W）。所需能量相同，$t=\dfrac{E}{P}$，時間變為 4 倍：$4.0\times4=%s$ 分鐘。8.0 分鐘是誤以為 $P\propto V$；4.0 分鐘是以為功率不變；2.0 分鐘是以為時間與電壓成正比。' % sf(t1, 2),
   r'$P=\dfrac{V^2}{R}$; halving the voltage makes the power $\dfrac14$ (550 W). The energy needed is the same and $t=\dfrac{E}{P}$, so the time becomes 4 times: $4.0\times4=%s$ minutes. 8.0 minutes assumes $P\propto V$; 4.0 minutes assumes the power is unchanged; 2.0 minutes assumes the time is proportional to the voltage.' % sf(t1, 2))

# ac-MC8 中：平均功率、最大瞬時功率
R8 = 60.5
P8 = 220 ** 2 / R8
c, w = sts('12', '1', '2', '123')
mc(2,
   r'一個電阻為 60.5 $\Omega$ 的發熱元件接到 220 V（方均根值）、50 Hz 的市電。以下哪些陳述正確？\\(1) 發熱元件的平均功率為 800 W。\\(2) 發熱元件的最大瞬時功率為 1600 W。\\(3) 在每個周期的一半時間內，發熱元件的功率是負值。',
   r'A heating element of resistance 60.5 $\Omega$ is connected to the 220 V (r.m.s.), 50 Hz mains. Which of the following statements are correct?\\(1) The average power of the element is 800 W.\\(2) The maximum instantaneous power of the element is 1600 W.\\(3) The power of the element is negative for half of each cycle.',
   c, w,
   r'(1) $P=\dfrac{V_\text{rms}^2}{R}=\dfrac{220^2}{60.5}=%s$ W，正確。(2) 最大瞬時功率 $=\dfrac{V_0^2}{R}=\dfrac{(\sqrt2\times220)^2}{60.5}=%s$ W，即平均功率的 2 倍，正確。(3) 瞬時功率 $=\dfrac{V^2}{R}$，電壓為負時功率仍為正，錯誤。' % (sf(P8, 4), sf(2 * P8, 4)),
   r'(1) $P=\dfrac{V_\text{rms}^2}{R}=\dfrac{220^2}{60.5}=%s$ W, correct. (2) Maximum instantaneous power $=\dfrac{V_0^2}{R}=\dfrac{(\sqrt2\times220)^2}{60.5}=%s$ W, i.e. twice the average power, correct. (3) Instantaneous power $=\dfrac{V^2}{R}$, which is still positive when the voltage is negative, wrong.' % (sf(P8, 4), sf(2 * P8, 4)))
assert abs(P8 - 800) < 1e-9

# ac-MC9 難：方波與正弦波
mc(3,
   r'下圖顯示一個方波交流電壓，峰值為 $V_0$。把它接到一個電阻 $R$。另一個峰值同樣為 $V_0$ 的正弦交流電壓接到另一個相同的電阻 $R$。方波電壓與正弦電壓在電阻中產生的平均功率之比是多少？',
   r'The figure shows a square-wave alternating voltage of peak value $V_0$. It is connected across a resistor $R$. A sinusoidal alternating voltage of the same peak value $V_0$ is connected across another identical resistor $R$. What is the ratio of the average power produced by the square-wave voltage to that produced by the sinusoidal voltage?',
   '2 : 1', ['1 : 1', r'$\sqrt2$ : 1', '1 : 2'],
   r'方波電壓的大小一直是 $V_0$（只是方向交替），功率一直是 $\dfrac{V_0^2}{R}$；正弦電壓的方均根值為 $\dfrac{V_0}{\sqrt2}$，平均功率為 $\dfrac{V_0^2}{2R}$。比例 $=2:1$。1 : 1 是以為峰值相同功率便相同；$\sqrt2$ : 1 是比較方均根值而非功率；1 : 2 是把比例倒轉。',
   r'The magnitude of the square-wave voltage is always $V_0$ (only its direction alternates), so the power is always $\dfrac{V_0^2}{R}$. The r.m.s. value of the sinusoidal voltage is $\dfrac{V_0}{\sqrt2}$, giving an average power of $\dfrac{V_0^2}{2R}$. Ratio $=2:1$. 1 : 1 assumes the same peak gives the same power; $\sqrt2$ : 1 compares r.m.s. values instead of powers; 1 : 2 inverts the ratio.',
   **figs(vt, 1, 20, shape='sq', v0lab='$V_0$'))

# ac-MC10 中：改變示波器設定
mc(2,
   r'一個正弦交流電壓在示波器上的波形峰高 4 格，一個周期佔 5 格。當時 Y 增益為 5 V/格，時基為 2 ms/格。若把 Y 增益改為 10 V/格，時基改為 1 ms/格，新的波形會怎樣？',
   r'The trace of a sinusoidal a.c. voltage on a CRO has a peak height of 4 divisions, and one period occupies 5 divisions. The Y-gain is 5 V/div and the time base is 2 ms/div. If the Y-gain is changed to 10 V/div and the time base to 1 ms/div, what will the new trace be like?',
   ('峰高 2 格，一個周期佔 10 格', 'peak height 2 div; one period occupies 10 div'),
   [('峰高 8 格，一個周期佔 2.5 格', 'peak height 8 div; one period occupies 2.5 div'),
    ('峰高 2 格，一個周期佔 2.5 格', 'peak height 2 div; one period occupies 2.5 div'),
    ('峰高 8 格，一個周期佔 10 格', 'peak height 8 div; one period occupies 10 div')],
   r'峰值 $=4\times5=20$ V，新峰高 $=\dfrac{20}{10}=2$ 格；周期 $=5\times2=10$ ms，新長度 $=\dfrac{10}{1}=10$ 格。其他選項是把「每格的數值」增大誤當作波形變大，或把時基減小誤當作波形變短。',
   r'Peak $=4\times5=20$ V, new height $=\dfrac{20}{10}=2$ div; period $=5\times2=10$ ms, new length $=\dfrac{10}{1}=10$ div. The other options wrongly take a larger value per division as a larger trace, or a smaller time base as a shorter trace.')

# ac-MC11 中：電壓下降時熱水爐加熱時間
t0, v1 = 30, 200
t1 = t0 * (220 / v1) ** 2
mc(2,
   r'一部儲水式電熱水爐接 220 V 市電時，把水缸的水加熱至設定溫度需時 30 分鐘。在用電高峰期，市電電壓（方均根值）降至 200 V。在相同的條件下，加熱所需時間是多少？假設發熱元件的電阻不變，並忽略熱量散失。',
   r'A storage electric water heater on the 220 V mains takes 30 minutes to heat the water in its tank to the set temperature. During peak hours, the mains voltage (r.m.s.) drops to 200 V. Under the same conditions, how long does the heating take? Assume that the resistance of the heating element remains unchanged and neglect heat loss.',
   ('%s 分鐘' % sf(t1), '%s minutes' % sf(t1)),
   [('%s 分鐘' % sf(t0 * 220 / v1), '%s minutes' % sf(t0 * 220 / v1)),
    ('%s 分鐘' % sf(t0 * (v1 / 220) ** 2), '%s minutes' % sf(t0 * (v1 / 220) ** 2)),
    ('%s 分鐘' % sf(t0 * v1 / 220), '%s minutes' % sf(t0 * v1 / 220))],
   r'$P\propto V^2$，所需能量相同，$t\propto\dfrac{1}{P}\propto\dfrac{1}{V^2}$：$t=30\times\left(\dfrac{220}{200}\right)^2=%s$ 分鐘。%s 分鐘是誤用 $t\propto\dfrac1V$；%s 分鐘和 %s 分鐘是把比例倒轉。' % (sf(t1), sf(t0 * 220 / v1), sf(t0 * (v1 / 220) ** 2), sf(t0 * v1 / 220)),
   r'$P\propto V^2$ and the energy needed is the same, so $t\propto\dfrac{1}{P}\propto\dfrac{1}{V^2}$: $t=30\times\left(\dfrac{220}{200}\right)^2=%s$ minutes. %s minutes wrongly uses $t\propto\dfrac1V$; %s and %s minutes invert the ratio.' % (sf(t1), sf(t0 * 220 / v1), sf(t0 * (v1 / 220) ** 2), sf(t0 * v1 / 220)))

# ac-MC12 中：示波器上的峰高
Vr12, yg12 = 6.0, 2.0
h12 = Vr12 * RT2 / yg12
mc(2,
   r'一個方均根值為 6.0 V 的正弦交流電壓接到示波器，Y 增益設定為 2 V/格。屏幕上波形由中線至波峰的高度是多少格？',
   r'A sinusoidal a.c. voltage of r.m.s. value 6.0 V is connected to a CRO with the Y-gain set at 2 V/div. What is the height of the trace from the centre line to a crest, in divisions?',
   ('%s 格' % sf(h12), '%s div' % sf(h12)), [('%s 格' % sf(x), '%s div' % sf(x)) for x in (Vr12 / yg12, Vr12 / RT2 / yg12, Vr12 * RT2)],
   r'$V_0=\sqrt2\times6.0=%s$ V，高度 $=\dfrac{%s}{2}=%s$ 格。%s 格是以方均根值計算；%s 格是錯誤地除以 $\sqrt2$；%s 格是忘記除以 Y 增益。' % (sf(Vr12 * RT2), sf(Vr12 * RT2), sf(h12), sf(Vr12 / yg12), sf(Vr12 / RT2 / yg12), sf(Vr12 * RT2)),
   r'$V_0=\sqrt2\times6.0=%s$ V, height $=\dfrac{%s}{2}=%s$ div. %s div uses the r.m.s. value; %s div wrongly divides by $\sqrt2$; %s div forgets to divide by the Y-gain.' % (sf(Vr12 * RT2), sf(Vr12 * RT2), sf(h12), sf(Vr12 / yg12), sf(Vr12 / RT2 / yg12), sf(Vr12 * RT2)))

# ac-MC13 難：兩個電阻比較
mc(3,
   r'電阻 X 的電阻為 $R$，接到 6.0 V 穩定直流電源；電阻 Y 的電阻為 $2R$，接到峰值為 12 V 的正弦交流電源。Y 的平均功率與 X 的功率之比是多少？',
   r'Resistor X of resistance $R$ is connected to a 6.0 V steady d.c. supply. Resistor Y of resistance $2R$ is connected to a sinusoidal a.c. supply of peak value 12 V. What is the ratio of the average power of Y to the power of X?',
   '1 : 1', ['2 : 1', '4 : 1', '1 : 2'],
   r'$P_X=\dfrac{6.0^2}{R}=\dfrac{36}{R}$；Y 的 $V_\text{rms}=\dfrac{12}{\sqrt2}$，$P_Y=\dfrac{(12/\sqrt2)^2}{2R}=\dfrac{72}{2R}=\dfrac{36}{R}$。比例 1 : 1。2 : 1 是把 12 V 當作方均根值（或忘記 Y 的電阻較大）；4 : 1 是兩樣都忘記；1 : 2 是把比例倒轉。',
   r'$P_X=\dfrac{6.0^2}{R}=\dfrac{36}{R}$; for Y, $V_\text{rms}=\dfrac{12}{\sqrt2}$ and $P_Y=\dfrac{(12/\sqrt2)^2}{2R}=\dfrac{72}{2R}=\dfrac{36}{R}$. Ratio 1 : 1. 2 : 1 takes 12 V as the r.m.s. value (or forgets that Y has the larger resistance); 4 : 1 makes both mistakes; 1 : 2 inverts the ratio.')

# ac-MC14 難：示波器讀數 → 5 分鐘的發熱量
amp14, yg14, R14 = 3.5, 5.0, 12.0
V014 = amp14 * yg14
P14 = V014 ** 2 / (2 * R14)
E14 = P14 * 300
mc(3,
   r'一個電阻為 12.0 $\Omega$ 的電熱器接到一個正弦交流電源。示波器接在電熱器兩端，波形如下圖所示。電熱器在 5.0 分鐘內產生多少熱？',
   r'A heater of resistance 12.0 $\Omega$ is connected to a sinusoidal a.c. supply. A CRO is connected across the heater and the trace is shown below. How much heat is produced by the heater in 5.0 minutes?',
   U(E14, 'J'), [U(2 * E14, 'J'), U(E14 / 2, 'J'), U(P14 * 5, 'J')],
   r'$V_0=3.5\times5=%s$ V，$P=\dfrac{V_\text{rms}^2}{R}=\dfrac{V_0^2}{2R}=\dfrac{%s^2}{2\times12.0}=%s$ W，$E=Pt=%s\times300=%s$ J。%s J 是以峰值代入 $\dfrac{V^2}{R}$；%s J 是誤用 $V_\text{rms}=\dfrac{V_0}{2}$；%s J 是忘記把分鐘換算為秒。' % (sf(V014), sf(V014), sf(P14), sf(P14), sf(E14), sf(2 * E14), sf(E14 / 2), sf(P14 * 5)),
   r'$V_0=3.5\times5=%s$ V, $P=\dfrac{V_\text{rms}^2}{R}=\dfrac{V_0^2}{2R}=\dfrac{%s^2}{2\times12.0}=%s$ W, $E=Pt=%s\times300=%s$ J. %s J substitutes the peak value into $\dfrac{V^2}{R}$; %s J wrongly uses $V_\text{rms}=\dfrac{V_0}{2}$; %s J forgets to convert minutes to seconds.' % (sf(V014), sf(V014), sf(P14), sf(P14), sf(E14), sf(2 * E14), sf(E14 / 2), sf(P14 * 5)),
   **figs(cro, amp14, 4, yg='5 V', tb='5 ms'))

# ac-MC15 中：每個周期的能量
R15 = 50.0
P15 = 220 ** 2 / R15
E15 = P15 / 50
mc(2,
   r'一個電阻為 50.0 $\Omega$ 的發熱元件接到 220 V（方均根值）、50 Hz 的市電。在一個周期內，發熱元件產生多少熱？',
   r'A heating element of resistance 50.0 $\Omega$ is connected to the 220 V (r.m.s.), 50 Hz mains. How much heat is produced by the element in one cycle?',
   U(E15, 'J'), [U(2 * E15, 'J'), U(E15 / 2, 'J'), U(P15 * 50, 'J')],
   r'$P=\dfrac{220^2}{50.0}=%s$ W，$T=\dfrac{1}{50}=0.02$ s，$E=PT=%s$ J。%s J 是以峰值計算功率；%s J 是半個周期的發熱量；%s J 是把 $P$ 乘以頻率。' % (sf(P15), sf(E15), sf(2 * E15), sf(E15 / 2), sf(P15 * 50)),
   r'$P=\dfrac{220^2}{50.0}=%s$ W, $T=\dfrac{1}{50}=0.02$ s, $E=PT=%s$ J. %s J uses the peak value to find the power; %s J is the heat in half a cycle; %s J multiplies $P$ by the frequency.' % (sf(P15), sf(E15), sf(2 * E15), sf(E15 / 2), sf(P15 * 50)))

# ac-MC16 中：瞬時功率判斷
c, w = sts('13', '1', '3', '123')
mc(2,
   r'一個電阻接到正弦交流電源。以下哪些陳述正確？\\(1) 電阻的瞬時功率從不是負值。\\(2) 電流的方均根值等於電流在一個周期內的平均值。\\(3) 若只把電源的頻率加倍而方均根電壓不變，電阻的平均功率不變。',
   r'A resistor is connected to a sinusoidal a.c. supply. Which of the following statements are correct?\\(1) The instantaneous power of the resistor is never negative.\\(2) The r.m.s. value of the current equals the average value of the current over one cycle.\\(3) If only the frequency of the supply is doubled with the r.m.s. voltage unchanged, the average power of the resistor is unchanged.',
   c, w,
   r'(1) 瞬時功率 $=I^2R\geq0$，正確。(2) 正弦交流電在一個周期內的平均值是零，但方均根值不是零，錯誤。(3) 平均功率 $=\dfrac{V_\text{rms}^2}{R}$，與頻率無關，正確。',
   r'(1) Instantaneous power $=I^2R\geq0$, correct. (2) The average of a sinusoidal current over one cycle is zero but its r.m.s. value is not, wrong. (3) Average power $=\dfrac{V_\text{rms}^2}{R}$, which does not depend on the frequency, correct.')

# ac-MC17 難：浸入式電熱器溫度升幅
dT0 = 8.0
ratio = (24 / RT2) ** 2 / 12 ** 2
mc(3,
   r'一個浸入式電熱器放在一杯水中，接到 12 V 穩定直流電源 4.0 分鐘，水溫上升 8.0 °C。把同一杯水換回原來的溫度後，改把電熱器接到峰值為 24 V 的正弦交流電源 4.0 分鐘。水溫上升多少？假設電熱器的電阻不變，並忽略熱量散失。',
   r'An immersion heater is placed in a cup of water and connected to a 12 V steady d.c. supply for 4.0 minutes. The water temperature rises by 8.0 °C. The same cup of water is brought back to its original temperature, and the heater is then connected to a sinusoidal a.c. supply of peak value 24 V for 4.0 minutes. By how much does the water temperature rise? Assume that the resistance of the heater remains unchanged and neglect heat loss.',
   sf(dT0 * ratio, 2) + ' °C', [sf(dT0 * 4, 2) + ' °C', sf(dT0, 2) + ' °C', sf(dT0 * RT2, 3) + ' °C'],
   r'交流電源 $V_\text{rms}=\dfrac{24}{\sqrt2}=17.0$ V。$P\propto V_\text{rms}^2$：$\dfrac{P_\text{ac}}{P_\text{dc}}=\dfrac{(24/\sqrt2)^2}{12^2}=%s$。相同時間內熱量為 %s 倍，水溫升幅 $=8.0\times%s=%s$ °C。%s °C 是把 24 V 當作方均根值；8.0 °C 是以為峰值加倍與方均根值無關；%s °C 是以為功率與 $V_\text{rms}$ 成正比。' % (sf(ratio, 1), sf(ratio, 1), sf(ratio, 1), sf(dT0 * ratio, 2), sf(dT0 * 4, 2), sf(dT0 * RT2, 3)),
   r'For the a.c. supply, $V_\text{rms}=\dfrac{24}{\sqrt2}=17.0$ V. $P\propto V_\text{rms}^2$: $\dfrac{P_\text{ac}}{P_\text{dc}}=\dfrac{(24/\sqrt2)^2}{12^2}=%s$. The heat in the same time is %s times, so the temperature rise $=8.0\times%s=%s$ °C. %s °C takes 24 V as the r.m.s. value; 8.0 °C wrongly assumes no change; %s °C assumes the power is proportional to $V_\text{rms}$.' % (sf(ratio, 1), sf(ratio, 1), sf(ratio, 1), sf(dT0 * ratio, 2), sf(dT0 * 4, 2), sf(dT0 * RT2, 3)))


# =====================================================================
# 保險絲與斷路器 MC（17）
# =====================================================================
T = 'fuse'

# fuse-MC1 易：即熱式電熱水爐選斷路器
P1 = 5500
I1 = P1 / 220
mc(1,
   r'一部額定值為「220 V, 5.5 kW」的電熱水爐接到一條獨立電路。可供選擇的斷路器額定值有 20 A、32 A、45 A 和 63 A。哪一個最適合？',
   r'An electric water heater rated ‘220 V, 5.5 kW’ is connected to a separate circuit. Circuit breakers rated 20 A, 32 A, 45 A and 63 A are available. Which one is the most suitable?',
   '32 A', ['20 A', '45 A', '63 A'],
   r'$I=\dfrac{P}{V}=\dfrac{5500}{220}=%s$ A。斷路器的額定值應略高於正常電流，所以選 32 A。20 A 會令電熱水爐一開動便跳掣；45 A 和 63 A 太大，電流過大時未必能及時切斷電路。' % sf(I1),
   r'$I=\dfrac{P}{V}=\dfrac{5500}{220}=%s$ A. The rating should be slightly higher than the normal current, so 32 A. 20 A would trip as soon as the heater is switched on; 45 A and 63 A are too large to cut off the circuit in time when the current becomes too large.' % sf(I1),
   sort=True)

# fuse-MC2 易：已有斷路器，插頭仍要裝保險絲
mc(1,
   r'一條家居分支電路在配電箱裝有 20 A 斷路器，但接在這條電路上的一個電熨斗，插頭內仍裝有 5 A 保險絲。插頭保險絲的主要作用是',
   r'A household branch circuit has a 20 A circuit breaker in the consumer unit, but the plug of an electric iron used on this circuit still has a 5 A fuse. The main purpose of the plug fuse is to',
   ('在電流稍為超過電熨斗的正常電流時便熔斷，保護電熨斗的電線不會過熱。', 'melt when the current is only slightly above the normal current of the iron, so that the cable of the iron does not overheat.'),
   [('令電熨斗兩端的電壓保持在 220 V。', 'keep the voltage across the iron at 220 V.'),
    ('防止有人觸摸火線時觸電。', 'prevent an electric shock when a person touches the live wire.'),
    ('減少電熨斗消耗的電能。', 'reduce the electrical energy used by the iron.')],
   r'20 A 斷路器是按整條分支電路的電流而設。若電熨斗出現故障，電流介乎 5 A 與 20 A 之間，斷路器不會跳掣，較幼的電熨斗電線可能過熱起火；插頭保險絲的額定值接近電熨斗的正常電流，可及時熔斷。保險絲電阻很小，不會改變電壓或耗電；人觸電時的電流只有數十毫安，保險絲不會熔斷，不能防止觸電（要靠漏電斷路器）。',
   r'The 20 A breaker is chosen for the current of the whole branch circuit. If a fault makes the current of the iron between 5 A and 20 A, the breaker does not trip and the thinner cable of the iron may overheat and catch fire; the plug fuse has a rating close to the normal current of the iron, so it melts in time. The fuse has a very small resistance and does not change the voltage or the energy used; the current in an electric shock is only tens of milliamperes, so the fuse does not melt and cannot prevent the shock (an RCCB is needed).')

# fuse-MC3 易：保險絲的原理
mc(1,
   r'保險絲怎樣保護電路？',
   r'How does a fuse protect a circuit?',
   ('電流過大時，電流的熱效應令保險絲熔斷，把電路切斷。', 'When the current is too large, the heating effect of the current melts the fuse wire and breaks the circuit.'),
   [('保險絲電阻很大，把電流減至安全數值。', 'The fuse has a very large resistance, which reduces the current to a safe value.'),
    ('電流過大時，保險絲把多出的電流引到大地。', 'When the current is too large, the fuse leads the extra current to the earth.'),
    ('保險絲儲存多出的電荷，令電流保持穩定。', 'The fuse stores the extra charges so that the current stays steady.')],
   r'保險絲是一段熔點較低的幼金屬線，電阻很小（不會明顯減少電流）。電流超過額定值時，產生的熱 ($I^2R$) 令它熔斷，電路斷開。它不會把電流引到大地，也不能儲存電荷。',
   r'A fuse is a short thin wire of low melting point with a very small resistance (it does not noticeably reduce the current). When the current exceeds its rating, the heat produced ($I^2R$) melts it and the circuit is broken. It does not lead current to the earth, nor does it store charges.')

# fuse-MC4 易：電飯煲選保險絲
P4 = 450
mc(1,
   r'一個額定值為「220 V, 450 W」的電飯煲，在 3 A、5 A、10 A 和 13 A 的保險絲中，哪一個最適合？',
   r'For a rice cooker rated ‘220 V, 450 W’, which of the fuses 3 A, 5 A, 10 A and 13 A is the most suitable?',
   '3 A', ['5 A', '10 A', '13 A'],
   r'$I=\dfrac{450}{220}=%s$ A。應選額定值略高於正常電流的保險絲，即 3 A。5 A、10 A、13 A 雖不會燒斷，但電流稍大時不能及時熔斷，保護較差。' % sf(P4 / 220),
   r'$I=\dfrac{450}{220}=%s$ A. Choose the fuse with a rating slightly higher than the normal current, i.e. 3 A. 5 A, 10 A and 13 A would not blow in normal use, but they would not melt in time when the current is only moderately too large, so they give poorer protection.' % sf(P4 / 220),
   sort=True)

# fuse-MC16 易：哪件電器用 13 A 保險絲
mc(1,
   r'在 220 V 市電下，有 3 A 和 13 A 的保險絲可供選擇。以下哪一件電器應裝上 13 A 保險絲？',
   r'For the 220 V mains, 3 A and 13 A fuses are available. Which of the following appliances should be fitted with a 13 A fuse?',
   ('一部 2.4 kW 的電暖爐', 'a 2.4 kW electric heater'),
   [('一盞 60 W 的檯燈', 'a 60 W desk lamp'), ('一部 100 W 的電視機', 'a 100 W TV set'),
    ('一個 15 W 的手機充電器', 'a 15 W mobile phone charger')],
   r'電暖爐 $I=\dfrac{2400}{220}=%s$ A，超過 3 A，要用 13 A。檯燈 (%s A)、電視機 (%s A)、充電器 (%s A) 的電流都小於 3 A，應用 3 A。' % (sf(2400 / 220), sf(60 / 220), sf(100 / 220), sf(15 / 220)),
   r'Heater: $I=\dfrac{2400}{220}=%s$ A, which exceeds 3 A, so a 13 A fuse is needed. The lamp (%s A), TV (%s A) and charger (%s A) all draw less than 3 A and should use 3 A fuses.' % (sf(2400 / 220), sf(60 / 220), sf(100 / 220), sf(15 / 220)))

# fuse-MC5 中：斷路器判斷
c, w = sts('12', '1', '2', '123')
mc(2,
   r'以下有關家居電路中斷路器的陳述，哪些正確？\\(1) 跳掣後，排除故障便可把斷路器復位再用。\\(2) 斷路器和保險絲一樣，應裝在火線上。\\(3) 當流過斷路器的電流低於其額定值時，斷路器會切斷電路。',
   r'Which of the following statements about circuit breakers in household circuits are correct?\\(1) After it trips, a circuit breaker can be reset and used again once the fault is cleared.\\(2) Like a fuse, a circuit breaker should be connected in the live wire.\\(3) A circuit breaker cuts off the circuit when the current through it is lower than its rating.',
   c, w,
   r'(1) 斷路器不會熔斷，可以復位，正確。(2) 裝在火線，切斷後電器才與火線斷開，正確。(3) 斷路器在電流「超過」額定值時才切斷電路，錯誤。',
   r'(1) A circuit breaker does not melt and can be reset, correct. (2) It must be in the live wire so that the appliance is disconnected from the live wire when it trips, correct. (3) It cuts off the circuit when the current exceeds its rating, wrong.')

# fuse-MC6 中：廚房分支電路
Ps = [800, 2000, 1800]
It = sum(Ps) / 220
I2 = (800 + 2000) / 220
c, w = sts('123', '12', '13', '1')
mc(2,
   r'一條接 220 V 市電的廚房分支電路裝有 20 A 斷路器。電飯煲 (0.80 kW)、電磁爐 (2.0 kW) 和電水煲 (1.8 kW) 同時在這條電路上使用。以下哪些陳述正確？\\(1) 流過斷路器的總電流約為 %s A。\\(2) 斷路器會跳掣。\\(3) 若關掉電水煲，總電流約為 %s A。' % (sf(It), sf(I2)),
   r'A kitchen branch circuit on the 220 V mains is fitted with a 20 A circuit breaker. A rice cooker (0.80 kW), an induction cooker (2.0 kW) and an electric kettle (1.8 kW) are used on this circuit at the same time. Which of the following statements are correct?\\(1) The total current through the circuit breaker is about %s A.\\(2) The circuit breaker trips.\\(3) If the kettle is switched off, the total current is about %s A.' % (sf(It), sf(I2)),
   c, w,
   r'電器並聯，$I=\dfrac{800+2000+1800}{220}=%s$ A，大於 20 A，斷路器跳掣。關掉電水煲：$I=\dfrac{2800}{220}=%s$ A。三項都正確。' % (sf(It), sf(I2)),
   r'The appliances are in parallel: $I=\dfrac{800+2000+1800}{220}=%s$ A, which exceeds 20 A, so the breaker trips. With the kettle off: $I=\dfrac{2800}{220}=%s$ A. All three are correct.' % (sf(It), sf(I2)))

# fuse-MC8 中：漏電斷路器
c, w = sts('3', '1', '13', '23')
mc(2,
   r'一條電路裝有漏電斷路器，當火線與中線的電流相差超過 30 mA 時，它便切斷電路。在以下哪些情況下，漏電斷路器會切斷電路？\\(1) 一個站在絕緣膠墊上的人同時觸摸外露的火線和中線，有 50 mA 電流經他的身體由火線流到中線。\\(2) 一件電器正常運作，電流為 20 A。\\(3) 一個站在地上的人觸摸外露的火線，有 40 mA 電流經他的身體流到大地。',
   r'A circuit is protected by a residual current circuit breaker (RCCB), which cuts off the circuit when the currents in the live and neutral wires differ by more than 30 mA. In which of the following situations will the RCCB cut off the circuit?\\(1) A person standing on an insulating rubber mat touches an exposed live wire and an exposed neutral wire at the same time, and a current of 50 mA flows through his body from the live wire to the neutral wire.\\(2) An appliance works normally and draws a current of 20 A.\\(3) A person standing on the ground touches an exposed live wire, and a current of 40 mA flows through his body to the earth.',
   c, w,
   r'(1) 電流由火線經人體流到中線，全部經中線返回，火線與中線電流仍相等，漏電斷路器不會切斷（所以這情況仍非常危險）。(2) 正常運作時兩線電流相等，不會切斷。(3) 40 mA 經人體流到大地，沒有經中線返回，兩線電流相差 40 mA $>$ 30 mA，會切斷。',
   r'(1) The current flows from the live wire through the body to the neutral wire and all of it returns through the neutral wire, so the live and neutral currents are still equal and the RCCB does not trip (so this situation is still very dangerous). (2) In normal operation the two currents are equal, so it does not trip. (3) The 40 mA flows through the body to the earth instead of returning through the neutral wire, so the currents differ by 40 mA $>$ 30 mA: it trips.')

# fuse-MC9 中：三個元件的電暖爐
P9 = 3 * 750
mc(2,
   r'一部電暖爐有三個相同的發熱元件，每個在 220 V 下的功率為 750 W。用家可按掣選擇開動一個、兩個或三個元件（元件並聯）。在 3 A、5 A、10 A 和 13 A 的保險絲中，哪一個最適合這部電暖爐？',
   r'An electric heater has three identical heating elements, each of power 750 W at 220 V. The user can switch on one, two or all three elements (connected in parallel). Which of the fuses 3 A, 5 A, 10 A and 13 A is the most suitable for this heater?',
   '13 A', ['3 A', '5 A', '10 A'],
   r'保險絲要按最大電流選擇：三個元件全開，$P=3\times750=%d$ W，$I=\dfrac{%d}{220}=%s$ A，所以選 13 A。10 A 只足夠兩個元件 (%s A)；3 A 和 5 A 只足夠一個元件 (%s A)。' % (P9, P9, sf(P9 / 220), sf(1500 / 220), sf(750 / 220)),
   r'Choose the fuse for the largest current: with all three elements on, $P=3\times750=%d$ W, $I=\dfrac{%d}{220}=%s$ A, so 13 A. 10 A is only enough for two elements (%s A); 3 A and 5 A are enough for one element only (%s A).' % (P9, P9, sf(P9 / 220), sf(1500 / 220), sf(750 / 220)),
   sort=True)

# fuse-MC10 中：拖板電線額定值
mc(2,
   r'一條拖板的電線只可安全地承受 6 A 電流，但插頭裝有 13 A 保險絲。把一個 2.2 kW 的電水煲插在拖板上，接 220 V 市電使用。以下哪一項最能描述所發生的情況？',
   r'The cable of an extension board can safely carry a current of only 6 A, but its plug is fitted with a 13 A fuse. A 2.2 kW electric kettle is plugged into the board and used on the 220 V mains. Which of the following best describes what happens?',
   ('保險絲不會燒斷，但拖板電線可能過熱，甚至引致火警。', 'The fuse does not blow, but the cable of the board may overheat and may even cause a fire.'),
   [('電流超過 6 A，保險絲會燒斷。', 'The current exceeds 6 A, so the fuse blows.'),
    ('電線不能承受 10 A，所以電水煲不能運作。', 'The cable cannot carry 10 A, so the kettle cannot work.'),
    ('電流小於 13 A，保險絲提供保護，所以完全安全。', 'The current is less than 13 A and the fuse gives protection, so it is completely safe.')],
   r'$I=\dfrac{2200}{220}=10$ A，小於 13 A，保險絲不會燒斷；但 10 A 超過電線的安全電流 6 A，電線產生的熱過多，可能過熱起火。保險絲的額定值不應大於電線可承受的電流。',
   r'$I=\dfrac{2200}{220}=10$ A, which is less than 13 A, so the fuse does not blow. However, 10 A exceeds the safe current of the cable (6 A), so too much heat is produced in the cable, which may overheat and catch fire. The fuse rating should not exceed the current the cable can carry.')

# fuse-MC11 中：令保險絲額定值較大
mc(2,
   r'以下哪一項改變可令一段保險絲在較大的電流下才熔斷？',
   r'Which of the following changes would make a piece of fuse wire melt only at a larger current?',
   ('改用較粗、材料相同的保險絲', 'using a thicker fuse wire of the same material'),
   [('改用較幼、材料相同的保險絲', 'using a thinner fuse wire of the same material'),
    ('改用熔點較低的材料', 'using a material of lower melting point'),
    ('把保險絲改裝在中線上', 'moving the fuse to the neutral wire')],
   r'較粗的保險絲電阻較小，在相同電流下產生的熱較少，而且要較多熱才熔化，所以要較大電流才熔斷。較幼的保險絲或熔點較低的材料會在較小電流下熔斷；改裝在中線上不會改變熔斷電流，而且不安全。',
   r'A thicker fuse wire has a smaller resistance, so less heat is produced at the same current, and more heat is needed to melt it. Hence a larger current is needed to melt it. A thinner wire or a material of lower melting point melts at a smaller current; moving it to the neutral wire does not change the melting current and is unsafe.')

# fuse-MC17 中：保險絲燒斷後應怎樣做
mc(2,
   r'一部電熨斗插頭內的保險絲燒斷了。以下哪一項是最恰當的做法？',
   r'The fuse in the plug of an electric iron has blown. Which of the following is the most appropriate action?',
   ('先拔掉插頭，找出並修理故障，然後換上額定值相同（合適）的保險絲。', 'Unplug it first, find and repair the fault, then fit a new fuse of the same (correct) rating.'),
   [('換上額定值較大的保險絲，以免再次燒斷。', 'Fit a fuse of a higher rating so that it will not blow again.'),
    ('用一段銅線代替保險絲。', 'Replace the fuse with a piece of copper wire.'),
    ('換上額定值較小的保險絲，令電路更安全。', 'Fit a fuse of a lower rating to make the circuit safer.')],
   r'保險絲燒斷表示電流曾經過大，可能有故障，必須先找出原因。額定值較大的保險絲或銅線在故障時不會及時熔斷，可能令電線過熱起火；額定值低於正常工作電流的保險絲則會在正常使用時燒斷。',
   r'A blown fuse shows that the current was too large, possibly due to a fault, which must be found first. A fuse of higher rating or a copper wire would not melt in time during a fault, and the cable might overheat and catch fire. A fuse rated below the normal working current would blow in normal use.')

# fuse-MC13 中：可再加多少部電暖爐
base = 150 + 200 + 10 * 18
nmax = int((20 * 220 - base) // 1000)
mc(2,
   r'一條接 220 V 市電的分支電路裝有 20 A 斷路器。電路上已有一部 150 W 的雪櫃、一部 200 W 的電視機和 10 盞 18 W 的燈同時運作。最多可再加上多少部 1.0 kW 的電暖爐同時使用，斷路器才不會跳掣？',
   r'A branch circuit on the 220 V mains is fitted with a 20 A circuit breaker. A 150 W refrigerator, a 200 W TV set and ten 18 W lamps are already working on the circuit at the same time. At most how many 1.0 kW electric heaters can be added and used at the same time without tripping the breaker?',
   '%d' % nmax, ['%d' % (nmax - 1), '%d' % (nmax + 1), '%d' % (nmax + 2)],
   r'最大總功率 $=20\times220=4400$ W。現有功率 $=150+200+10\times18=%d$ W，剩餘 $%d$ W，最多可加 %d 部 1.0 kW 電暖爐（%d 部會令電流超過 20 A）。4 部是忽略了現有電器。' % (base, 4400 - base, nmax, nmax + 1),
   r'Maximum total power $=20\times220=4400$ W. Existing power $=150+200+10\times18=%d$ W, leaving $%d$ W, so at most %d heaters of 1.0 kW can be added (%d would make the current exceed 20 A). 4 ignores the existing appliances.' % (base, 4400 - base, nmax, nmax + 1),
   sort=True)
assert nmax == 3

# fuse-MC7 難：保險絲及開關都在中線，火線碰外殼
mc(3,
   r'下圖顯示一部金屬外殼電暖爐的電路，保險絲和開關錯誤地裝在中線上，金屬外殼已接地。後來暖爐內的火線碰到金屬外殼。以下哪一項最能描述所發生的情況？',
   r'The figure shows the circuit of an electric heater with a metal case. The fuse and the switch are wrongly connected in the neutral wire, and the metal case is earthed. Later, the live wire inside the heater touches the metal case. Which of the following best describes what happens?',
   ('大電流由火線經外殼及地線流到大地，但不流經保險絲，保險絲不會燒斷；地線可能過熱。', 'A large current flows from the live wire through the case and the earth wire to the earth, but not through the fuse, so the fuse does not blow; the earth wire may overheat.'),
   [('大電流流經保險絲，保險絲燒斷，電路即時被切斷。', 'A large current flows through the fuse, which blows and cuts off the circuit at once.'),
    ('只要把開關斷開，流到地線的電流便會停止。', 'Once the switch is opened, the current in the earth wire stops.'),
    ('電流全部經地線流走，電暖爐仍可安全地正常使用。', 'All the current flows away through the earth wire, so the heater can still be used safely and normally.')],
   r'故障電流的路徑是：火線 → 金屬外殼 → 地線 → 大地，沒有經過中線，所以裝在中線上的保險絲不會燒斷，開關（也在中線）亦不能切斷這電流。大電流持續流經地線，地線可能過熱起火；若地線斷了，外殼更會帶電。',
   r'The fault current flows: live wire → metal case → earth wire → earth, without passing through the neutral wire. Hence the fuse in the neutral wire does not blow, and the switch (also in the neutral wire) cannot stop this current. A large current keeps flowing in the earth wire, which may overheat and cause a fire; if the earth wire breaks, the case becomes live.',
   **figs(appliance, fuse='N', switch='N', touch=6.4))

# fuse-MC12 難：發熱元件部分短路
R12 = 220 ** 2 / 2000
I12n = 220 / R12
I12f = 220 / (R12 / 2)
mc(3,
   r'一部額定值為「220 V, 2000 W」的電暖爐的插頭裝有 13 A 保險絲。因故障，發熱元件有一半長度被短路，令它的電阻減半。故障後流經電暖爐的電流是多少？保險絲會否燒斷？',
   r'The plug of an electric heater rated ‘220 V, 2000 W’ is fitted with a 13 A fuse. Due to a fault, half the length of the heating element is short-circuited, so that its resistance is halved. What is the current in the heater after the fault? Will the fuse blow?',
   ('%s A，會燒斷' % sf(I12f), '%s A, it blows' % sf(I12f)),
   [('%s A，不會燒斷' % sf(I12n), '%s A, it does not blow' % sf(I12n)),
    ('%s A，不會燒斷' % sf(I12n / 2), '%s A, it does not blow' % sf(I12n / 2)),
    ('%s A，會燒斷' % sf(I12f * 2), '%s A, it blows' % sf(I12f * 2))],
   r'$R=\dfrac{220^2}{2000}=%s$ $\Omega$，故障後 $R^\prime=%s$ $\Omega$，$I=\dfrac{220}{%s}=%s$ A $>$ 13 A，保險絲燒斷。%s A 是正常電流；%s A 是誤以為電阻加倍；%s A 是誤以為電流變為 4 倍。' % (sf(R12), sf(R12 / 2), sf(R12 / 2), sf(I12f), sf(I12n), sf(I12n / 2), sf(I12f * 2)),
   r'$R=\dfrac{220^2}{2000}=%s$ $\Omega$; after the fault $R^\prime=%s$ $\Omega$ and $I=\dfrac{220}{%s}=%s$ A $>$ 13 A, so the fuse blows. %s A is the normal current; %s A assumes the resistance doubles; %s A assumes the current becomes 4 times.' % (sf(R12), sf(R12 / 2), sf(R12 / 2), sf(I12f), sf(I12n), sf(I12n / 2), sf(I12f * 2)))

# fuse-MC14 難：兩檔電水煲選保險絲
Ra, Rb = 100.0, 150.0
Rp = Ra * Rb / (Ra + Rb)
Ih = 220 / Rp
Il = 220 / (Ra + Rb)
mc(3,
   r'一個電熱水壺有兩個發熱元件，電阻分別為 100 $\Omega$ 和 150 $\Omega$。在「快煮」檔，兩個元件並聯；在「保溫」檔，兩個元件串聯。水壺接 220 V 市電。在 1 A、3 A、5 A 和 13 A 的保險絲中，哪一個最適合這個水壺？',
   r'An electric kettle has two heating elements of resistances 100 $\Omega$ and 150 $\Omega$. In the ‘fast boil’ setting the two elements are in parallel; in the ‘keep warm’ setting they are in series. The kettle is used on the 220 V mains. Which of the fuses 1 A, 3 A, 5 A and 13 A is the most suitable for the kettle?',
   '5 A', ['1 A', '3 A', '13 A'],
   r'並聯：$R=\dfrac{100\times150}{100+150}=%s$ $\Omega$，$I=\dfrac{220}{%s}=%s$ A（最大電流）；串聯：$I=\dfrac{220}{250}=%s$ A。保險絲要承受最大電流而又略高於它，所以選 5 A。1 A 只適合「保溫」檔；3 A 是只計 100 $\Omega$ 元件的電流 (%s A)，「快煮」檔時會燒斷；13 A 保護較差。' % (sf(Rp), sf(Rp), sf(Ih), sf(Il), sf(220 / Ra)),
   r'Parallel: $R=\dfrac{100\times150}{100+150}=%s$ $\Omega$, $I=\dfrac{220}{%s}=%s$ A (largest current); series: $I=\dfrac{220}{250}=%s$ A. The fuse must carry the largest current and be slightly above it, so 5 A. 1 A suits only the ‘keep warm’ setting; 3 A considers only the current in the 100 $\Omega$ element (%s A) and would blow in the ‘fast boil’ setting; 13 A gives poorer protection.' % (sf(Rp), sf(Rp), sf(Ih), sf(Il), sf(220 / Ra)),
   sort=True)

# fuse-MC15 難：洗衣機漏電
IL, Ie = 5.00, 0.040
IN = IL - Ie
c, w = sts('12', '1', '2', '123')
mc(3,
   r'一部接了地的洗衣機因絕緣老化而漏電：火線電流為 5.00 A，其中 40 mA 經金屬外殼及地線流到大地。電路裝有漏電斷路器（火線與中線電流相差超過 30 mA 便切斷電路），插頭內裝有 13 A 保險絲。以下哪些陳述正確？\\(1) 中線的電流為 %s A。\\(2) 漏電斷路器會切斷電路。\\(3) 13 A 保險絲會燒斷。' % sf(IN),
   r'An earthed washing machine has current leakage due to ageing insulation: the current in the live wire is 5.00 A, of which 40 mA flows to the earth through the metal case and the earth wire. The circuit is protected by an RCCB (which cuts off the circuit when the currents in the live and neutral wires differ by more than 30 mA), and the plug has a 13 A fuse. Which of the following statements are correct?\\(1) The current in the neutral wire is %s A.\\(2) The RCCB cuts off the circuit.\\(3) The 13 A fuse blows.' % sf(IN),
   c, w,
   r'(1) $I_\mathrm{N}=5.00-0.040=%s$ A，正確。(2) 相差 40 mA $>$ 30 mA，漏電斷路器切斷電路，正確。(3) 火線電流只有 5.00 A，遠小於 13 A，保險絲不會燒斷，錯誤。' % sf(IN),
   r'(1) $I_\mathrm{N}=5.00-0.040=%s$ A, correct. (2) The difference is 40 mA $>$ 30 mA, so the RCCB trips, correct. (3) The live current is only 5.00 A, far below 13 A, so the fuse does not blow, wrong.' % sf(IN))

# =====================================================================
# 家居接線 MC（16）
# =====================================================================
T = 'wiring'

# wiring-MC1 易：中線顏色
mc(1,
   r'在香港，電器電線中「中線」的絕緣層是甚麼顏色？',
   r'In Hong Kong, what is the colour of the insulation of the neutral wire in the cable of an appliance?',
   ('藍色', 'blue'), [('棕色', 'brown'), ('綠黃色', 'green and yellow'), ('紅色', 'red')],
   r'火線是棕色，中線是藍色，地線是綠黃色。紅色是舊式火線的顏色，現已不用。',
   r'Live: brown; neutral: blue; earth: green and yellow. Red was the old colour for the live wire and is no longer used.')

# wiring-MC2 易：插頭接線
mc(1,
   r'下圖顯示一個三腳插頭的內部（從背面看，已拆去面蓋）。P、Q、R 是三條電線。哪一條電線的絕緣層應是藍色的？',
   r'The figure shows the inside of a three-pin plug (viewed from the back, with the cover removed). P, Q and R are three wires. Which wire should have blue insulation?',
   'R', ['P', 'Q', ('Q 或 R 都可以', 'either Q or R')],
   r'藍色是中線，應接到 N 插腳，即 R。P 經保險絲接到 L 插腳，是棕色的火線；Q 接到頂部的 E 插腳，是綠黃色的地線。',
   r'Blue is the neutral wire, which should be connected to pin N, i.e. R. P goes through the fuse to pin L and is the brown live wire; Q goes to the top pin E and is the green-and-yellow earth wire.',
   **figs(plug, wl={'E': 'Q', 'N': 'R', 'L': 'P'}))

# wiring-MC3 易：電線絕緣層顏色
mc(1,
   r'家居電線中，火線、中線和地線的絕緣層顏色各不相同。主要原因是',
   r'In household cables, the live, neutral and earth wires have insulation of different colours. The main reason is that',
   ('方便辨認各條電線，接線時不會把電線接錯。', 'the wires can be identified easily, so that they are not connected wrongly.'),
   [('不同顏色的絕緣層電阻不同，可限制電流。', 'insulation of different colours has different resistances, which limits the current.'),
    ('絕緣層的顏色會隨電流大小改變，可顯示電流。', 'the colour of the insulation changes with the current, so it shows the current.'),
    ('棕色絕緣層較耐高溫，所以只用於火線。', 'brown insulation withstands higher temperatures, so it is used only for the live wire.')],
   r'顏色是用來辨認電線的：火線棕色、中線藍色、地線綠黃色。接錯電線可令保險絲或開關不在火線上，甚至令金屬外殼帶電。絕緣層的顏色與它的電阻、電流的大小或耐熱程度無關。',
   r'The colours are for identifying the wires: live is brown, neutral is blue and earth is green/yellow. Wrong connections may put the fuse or switch in the wrong wire, or even make the metal case live. The colour of the insulation has nothing to do with its resistance, the size of the current or its heat resistance.')

# wiring-MC4 易：環形電路的優點
mc(1,
   r'家居插座多以環形電路連接。環形電路的主要優點是',
   r'Sockets in homes are usually connected in a ring circuit. The main advantage of a ring circuit is that',
   ('電流可經兩條路徑流到每個插座，每段電纜的電流較小，可用較幼的電纜。', 'current can reach each socket by two paths, so the current in each part of the cable is smaller and thinner cables can be used.'),
   [('各插座串聯，所以每個插座的電流相同。', 'the sockets are in series, so the current in each socket is the same.'),
    ('每個插座的電壓是市電電壓的兩倍。', 'the voltage at each socket is twice the mains voltage.'),
    ('環形電路不需要保險絲或斷路器。', 'a ring circuit does not need a fuse or circuit breaker.')],
   r'環形電路中各插座仍是並聯，電壓都是 220 V；電流可由兩邊流到插座，每邊只承受部分電流，電纜產生的熱較少，可用較幼的電纜。環形電路仍需保險絲或斷路器保護。',
   r'In a ring circuit the sockets are still in parallel, each at 220 V. Current can reach a socket from both sides, so each side carries only part of the current; less heat is produced in the cable and thinner cables can be used. A ring circuit still needs a fuse or circuit breaker.')

# wiring-MC5 易：三條電線的電流
c, w = sts('13', '1', '3', '123')
mc(1,
   r'一件有金屬外殼的電器已接地並正常運作。以下哪些陳述正確？\\(1) 火線和中線的電流相等。\\(2) 地線有電流流過。\\(3) 這件電器與家中其他電器並聯。',
   r'An appliance with a metal case is earthed and works normally. Which of the following statements are correct?\\(1) The currents in the live and neutral wires are equal.\\(2) There is a current in the earth wire.\\(3) The appliance is connected in parallel with the other appliances at home.',
   c, w,
   r'(1) 電流由火線流入、中線流出，大小相等，正確。(2) 正常運作時地線沒有電流，只在漏電時才有，錯誤。(3) 家居電器並聯，各有 220 V，正確。',
   r'(1) Current flows in through the live wire and out through the neutral wire with equal magnitude, correct. (2) Normally there is no current in the earth wire; there is current only when there is a leakage, wrong. (3) Household appliances are in parallel, each at 220 V, correct.')

# wiring-MC6 中：插頭火線與地線接反
mc(2,
   r'一部有金屬外殼的電暖爐，電暖爐內的棕色電線接到發熱元件，綠黃色電線接到金屬外殼。有人在插頭內把電線接錯，如下圖所示（從背面看）。把插頭插入插座並開動電暖爐，會發生甚麼事？',
   r'An electric heater has a metal case. Inside the heater, the brown wire is connected to the heating element and the green-and-yellow wire to the metal case. Someone has wired the plug wrongly, as shown in the figure (viewed from the back). What happens when the plug is inserted into a socket and the heater is switched on?',
   ('電暖爐不能發熱，而且金屬外殼帶電，觸摸有危險。', 'The heater does not heat up, and its metal case is live, which is dangerous to touch.'),
   [('電暖爐正常發熱，沒有危險。', 'The heater works normally and there is no danger.'),
    ('電暖爐正常發熱，但金屬外殼帶電。', 'The heater works normally, but its metal case is live.'),
    ('電暖爐不能發熱，但沒有危險。', 'The heater does not heat up, but there is no danger.')],
   r'綠黃色電線接到 L 插腳，所以金屬外殼經它接到火線而帶電，觸摸會觸電。棕色電線接到 E 插腳，發熱元件兩端分別接地線和中線，兩者之間幾乎沒有電壓，所以電暖爐不會發熱。',
   r'The green-and-yellow wire is connected to pin L, so the metal case is connected to the live wire and becomes live: touching it gives a shock. The brown wire is connected to pin E, so the element is connected between the earth and neutral wires, with almost no voltage across it, so the heater does not heat up.',
   **figs(plug, wl={'zh': {'E': '棕色', 'N': '藍色', 'L': '綠黃色'}, 'en': {'E': 'brown', 'N': 'blue', 'L': 'green/yellow'}}))

# wiring-MC8 中：電爐用較粗電纜
mc(2,
   r'電煮食爐的獨立電路使用比照明電路粗得多的電纜，主要原因是',
   r'The separate circuit for an electric cooker uses a much thicker cable than a lighting circuit. The main reason is that',
   ('煮食爐電流很大，較粗的電纜電阻較小，產生的熱較少，不會過熱。', 'the cooker draws a large current, and a thicker cable has a smaller resistance, so less heat is produced in it and it does not overheat.'),
   [('較粗的電纜電阻較大，可限制流經煮食爐的電流。', 'a thicker cable has a larger resistance, which limits the current in the cooker.'),
    ('較粗的電纜可令煮食爐兩端的電壓高於 220 V。', 'a thicker cable makes the voltage across the cooker higher than 220 V.'),
    ('交流電的峰值電壓很高，較粗的電纜才可承受。', 'the peak voltage of a.c. is very high and only a thick cable can withstand it.')],
   r'電纜發熱功率 $=I^2R$。煮食爐電流大，須用電阻較小的粗電纜，減少電纜發熱。較粗的電纜電阻較小（不是較大），也不會令電壓高於電源電壓；能否承受高電壓取決於絕緣層，而非導線的粗幼。',
   r'The heating power in a cable is $I^2R$. A cooker draws a large current, so a thick cable of small resistance is needed to reduce the heat produced. A thicker cable has a smaller (not larger) resistance and cannot raise the voltage above the supply voltage; withstanding high voltage depends on the insulation, not the thickness of the conductor.')

# wiring-MC9 中：開關正確地在火線，燈座電壓
c, w = sts('123', '12', '13', '23')
mc(2,
   r'一盞燈的開關正確地裝在火線上。以下哪些陳述正確？\\(1) 開關斷開時，燈座兩個接頭相對大地的電壓都約為零。\\(2) 開關閉合時，燈座兩個接頭之間的電壓（方均根值）為 220 V。\\(3) 中線在變電站接地，所以中線相對大地的電壓約為零。',
   r'The switch of a lamp is correctly connected in the live wire. Which of the following statements are correct?\\(1) When the switch is open, the voltages of both terminals of the lamp holder relative to the earth are about zero.\\(2) When the switch is closed, the voltage (r.m.s.) between the two terminals of the lamp holder is 220 V.\\(3) The neutral wire is earthed at the substation, so its voltage relative to the earth is about zero.',
   c, w,
   r'(1) 開關斷開，燈座只與中線相連，而中線相對大地約為 0 V，正確。(2) 開關閉合，燈座兩端接火線及中線，電壓 220 V，正確。(3) 正確。',
   r'(1) With the switch open, the lamp holder is connected only to the neutral wire, which is at about 0 V relative to the earth, correct. (2) With the switch closed, the holder is across the live and neutral wires, so the voltage is 220 V, correct. (3) Correct.')

# wiring-MC10 中：破損電線哪條最危險
mc(2,
   r'一條拖板電線的外層絕緣破損，露出了三條電線。正在使用時，若不慎觸摸其中一條電線的銅芯，觸摸哪一條最危險？',
   r'The outer insulation of an extension cable is damaged, exposing the three wires inside. While it is in use, touching the copper core of which wire is the most dangerous?',
   ('棕色電線', 'the brown wire'),
   [('藍色電線', 'the blue wire'), ('綠黃色電線', 'the green-and-yellow wire'), ('三條電線同樣危險', 'all three wires are equally dangerous')],
   r'棕色是火線，相對大地有 220 V（方均根值），人站在地上碰到時有電流經身體流到大地。藍色中線和綠黃色地線相對大地的電壓約為零，危險性小得多。',
   r'Brown is the live wire, which is at 220 V (r.m.s.) relative to the earth; touching it while standing on the ground drives a current through the body to the earth. The blue neutral wire and the green-and-yellow earth wire are at about zero volts relative to the earth, so they are far less dangerous.')

# wiring-MC11 中：插頭接線錯誤
c, w = sts('13', '1', '3', '123')
mc(2,
   r'一名學生為一部電器的插頭接線。以下哪些是錯誤的做法？\\(1) 綠黃色電線沒有扭緊在 E 插腳的接線柱上，容易鬆脫。\\(2) 棕色電線接到連着保險絲的接線柱。\\(3) 電線夾夾住三條內層電線，而不是夾住電線的外層絕緣套。',
   r'A student wires the plug of an appliance. Which of the following are wrong practices?\\(1) The green-and-yellow wire is not tightened on the terminal of pin E and may easily come loose.\\(2) The brown wire is connected to the terminal joined to the fuse.\\(3) The cord grip clamps the three inner wires instead of the outer sheath of the cable.',
   c, w,
   r'(1) 地線鬆脫，漏電時外殼不能接地，錯誤做法。(2) 棕色火線接保險絲是正確做法。(3) 電線夾應夾住外層絕緣套，否則拉扯電線時內層電線可能被拉脫，錯誤做法。',
   r'(1) A loose earth wire means the case may not be earthed during a leakage: wrong practice. (2) Connecting the brown live wire to the fuse is correct. (3) The cord grip should hold the outer sheath; otherwise the inner wires may be pulled off when the cable is pulled: wrong practice.')

# wiring-MC13 中：環形電路中一個插座 L、N 接反
c, w = sts('123', '12', '13', '1')
mc(2,
   r'下圖顯示一個環形電路。電工在安裝插座 R 時，把火線和中線接反了，其他插座接線正確。插座的開關裝在插座的「L」端子一邊。把一部電暖爐（插頭內有保險絲）插在 R 上。以下哪些陳述正確？\\(1) 電暖爐仍可正常運作。\\(2) 關上插座開關後，電暖爐內部仍與火線相連。\\(3) 電暖爐插頭內的保險絲實際上裝在中線一邊。',
   r'The figure shows a ring circuit. When installing socket R, an electrician connected the live and neutral wires the wrong way round; the other sockets are wired correctly. The switch of each socket is on the side of its ‘L’ terminal. An electric heater (with a fuse in its plug) is plugged into R. Which of the following statements are correct?\\(1) The heater can still work normally.\\(2) After the socket switch is turned off, the inside of the heater is still connected to the live wire.\\(3) The fuse in the plug of the heater is in effect on the neutral side.',
   c, w,
   r'(1) 交流電路中火線、中線對調，元件兩端仍有 220 V，可正常運作，正確。(2) 插座開關在「L」端子一邊，但該端子實際接中線，關掉開關只斷開中線，電暖爐仍與火線相連，正確。(3) 插頭保險絲接 L 插腳，而 L 插腳現在接中線，正確。',
   r'(1) With live and neutral swapped in an a.c. circuit, there is still 220 V across the heater, so it works normally, correct. (2) The socket switch is on the ‘L’ terminal side, which is actually connected to the neutral wire; switching off only breaks the neutral wire, so the heater stays connected to the live wire, correct. (3) The plug fuse is joined to pin L, which is now connected to the neutral wire, correct.',
   **figs(ring))

# wiring-MC14 中：三條線的電流
I14 = 2000 / 220
mc(2,
   r'一個額定值為「220 V, 2.0 kW」、有金屬外殼的電水煲已接地，並正常運作。火線、中線和地線的電流分別約是多少？',
   r'An electric kettle rated ‘220 V, 2.0 kW’ with a metal case is earthed and works normally. What are the currents in the live, neutral and earth wires respectively?',
   ('火線 %s A，中線 %s A，地線 0' % (sf(I14), sf(I14)), 'live %s A, neutral %s A, earth 0' % (sf(I14), sf(I14))),
   [('火線 %s A，中線 0，地線 0' % sf(I14), 'live %s A, neutral 0, earth 0' % sf(I14)),
    ('火線 %s A，中線 %s A，地線 0' % (sf(I14 / 2), sf(I14 / 2)), 'live %s A, neutral %s A, earth 0' % (sf(I14 / 2), sf(I14 / 2))),
    ('火線 %s A，中線 %s A，地線 %s A' % (sf(I14), sf(I14), sf(I14)), 'live %s A, neutral %s A, earth %s A' % (sf(I14), sf(I14), sf(I14)))],
   r'$I=\dfrac{2000}{220}=%s$ A。電流經火線流入、經中線流回，兩者相等；正常時地線沒有電流。其他選項誤以為中線沒有電流、電流平分在兩條線上或地線也有電流。' % sf(I14),
   r'$I=\dfrac{2000}{220}=%s$ A. The current flows in through the live wire and returns through the neutral wire, so the two are equal; normally the earth wire carries no current. The other options wrongly assume no current in the neutral wire, the current shared between the two wires, or a current in the earth wire.' % sf(I14))

# wiring-MC16 中：家居接線判斷
c, w = sts('12', '1', '2', '123')
mc(2,
   r'以下有關家居電路接線的陳述，哪些正確？\\(1) 插座並聯，所以每個插座都有 220 V。\\(2) 插座的開關應裝在火線上。\\(3) 只要電燈可以關掉，電燈開關裝在中線上也可以接受。',
   r'Which of the following statements about household wiring are correct?\\(1) The sockets are in parallel, so each socket has 220 V.\\(2) The switch of a socket should be in the live wire.\\(3) A lamp switch in the neutral wire is acceptable as long as the lamp can be switched off.',
   c, w,
   r'(1)、(2) 正確。(3) 開關在中線上，關燈後燈座仍與火線相連，更換燈泡時有觸電危險，所以不可接受。',
   r'(1) and (2) are correct. (3) With the switch in the neutral wire, the lamp holder stays connected to the live wire after switching off, giving a risk of shock when changing the bulb, so it is not acceptable.')

# wiring-MC12 中：拖板插頭保險絲
mc(2,
   r'一條拖板的電線最多只可安全地承受 10 A 電流。拖板插頭內應裝上哪一個保險絲？可供選擇的有 3 A、5 A、10 A 和 13 A。',
   r'The cable of an extension board can safely carry a current of at most 10 A. Which fuse should be fitted in its plug? The fuses available are 3 A, 5 A, 10 A and 13 A.',
   '10 A', ['3 A', '5 A', '13 A'],
   r'保險絲要保護電線：額定值不可超過電線可承受的電流 (10 A)，否則電線過熱時保險絲也不會熔斷，所以不可用 13 A。拖板要供多件電器使用，3 A 和 5 A 太小，容易燒斷，所以選 10 A。',
   r'The fuse protects the cable: its rating must not exceed the current the cable can carry (10 A); otherwise the fuse would not melt even when the cable overheats, so 13 A is not allowed. An extension board supplies several appliances, so 3 A and 5 A are too small and would blow easily. Hence 10 A.',
   sort=True)

# wiring-MC7 難：環形電路電流分配
I7 = 12.0
mc(3,
   r'一個環形電路的電纜由配電箱出發，繞一圈回到配電箱。一部電暖爐插在一個插座上，抽取 12.0 A 電流。由配電箱沿一邊到這個插座的電纜長度是另一邊的 $\dfrac13$。電纜粗幼均勻。兩邊電纜中的電流分別是多少？',
   r'The cable of a ring circuit starts from the consumer unit, goes round a loop and returns to the consumer unit. An electric heater plugged into one socket draws a current of 12.0 A. The cable length from the consumer unit to this socket along one side is $\dfrac13$ of that along the other side. The cable is uniform. What are the currents in the cable on the two sides?',
   ('較短的一邊 %s A，較長的一邊 %s A' % (sf(I7 * 0.75, 2), sf(I7 * 0.25, 2)), 'shorter side %s A, longer side %s A' % (sf(I7 * 0.75, 2), sf(I7 * 0.25, 2))),
   [('較短的一邊 %s A，較長的一邊 %s A' % (sf(I7 / 2, 2), sf(I7 / 2, 2)), 'shorter side %s A, longer side %s A' % (sf(I7 / 2, 2), sf(I7 / 2, 2))),
    ('較短的一邊 %s A，較長的一邊 %s A' % (sf(I7 * 0.25, 2), sf(I7 * 0.75, 2)), 'shorter side %s A, longer side %s A' % (sf(I7 * 0.25, 2), sf(I7 * 0.75, 2))),
    ('較短的一邊 %s A，較長的一邊 0' % sf(I7, 3), 'shorter side %s A, longer side 0' % sf(I7, 3))],
   r'兩邊電纜並聯，電阻與長度成正比，比例為 1 : 3。電流與電阻成反比，較短一邊佔 $\dfrac34$：$12.0\times\dfrac34=%s$ A；較長一邊 $12.0\times\dfrac14=%s$ A。平分電流忽略了電阻不同；把比例倒轉則誤以為電流與電阻成正比；電流也不會只走一邊。' % (sf(I7 * 0.75, 2), sf(I7 * 0.25, 2)),
   r'The two sides are in parallel; resistance is proportional to length, in the ratio 1 : 3. Current is inversely proportional to resistance, so the shorter side carries $\dfrac34$: $12.0\times\dfrac34=%s$ A; the longer side $12.0\times\dfrac14=%s$ A. Equal sharing ignores the different resistances; the reversed ratio wrongly takes current proportional to resistance; the current does not flow through one side only.' % (sf(I7 * 0.75, 2), sf(I7 * 0.25, 2)))

# wiring-MC15 難：電線的功率損耗
I15 = 2200 / 220
r15 = 0.040
Ploss = I15 ** 2 * 2 * r15
mc(3,
   r'一個 2.2 kW 的電水煲接 220 V 市電，電線中火線和中線的電阻各為 0.040 $\Omega$。電水煲運作時，電線消耗的功率約是多少？（電線電阻對電流的影響可略去不計。）',
   r'A 2.2 kW electric kettle is used on the 220 V mains. The live and neutral wires in its cable each have a resistance of 0.040 $\Omega$. When the kettle is working, about how much power is dissipated in the cable? (The effect of the cable resistance on the current can be neglected.)',
   W_(Ploss, 2), [W_(Ploss / 2, 2), W_(Ploss * 1.5, 2), W_(I15 * 2 * r15, 2)],
   r'$I=\dfrac{2200}{220}=10$ A。電流流經火線和中線（地線沒有電流），$P=I^2(2r)=10^2\times0.080=%s$ W。%s W 只計一條電線；%s W 誤把地線也計算在內；%s W 是用了 $P=IR$。' % (sf(Ploss, 2), sf(Ploss / 2, 2), sf(Ploss * 1.5, 2), sf(I15 * 2 * r15, 2)),
   r'$I=\dfrac{2200}{220}=10$ A. The current flows in the live and neutral wires (none in the earth wire), so $P=I^2(2r)=10^2\times0.080=%s$ W. %s W counts only one wire; %s W wrongly includes the earth wire; %s W uses $P=IR$.' % (sf(Ploss, 2), sf(Ploss / 2, 2), sf(Ploss * 1.5, 2), sf(I15 * 2 * r15, 2)))


# =====================================================================
# 交流電 SQ（10）
# =====================================================================
T = 'ac'

# ac-SQ1 易：訊號產生器示波器讀數
V0a, Ta = 2.5 * 4, 4 * 0.5e-3
sq(1,
   r'把一部訊號產生器的正弦交流輸出接到示波器，屏幕上的波形如下圖所示。',
   r'The sinusoidal a.c. output of a signal generator is connected to a CRO. The trace on the screen is shown below.',
   [P(1, 2, r'求輸出電壓的峰值。', r'Find the peak value of the output voltage.',
      r'$V_0=2.5\times4=%s$ V \quad 1A' % sf(V0a), r'$V_0=2.5\times4=%s$ V \quad 1A' % sf(V0a), '1A'),
    P(1, 2, r'求輸出電壓的方均根值。', r'Find the r.m.s. value of the output voltage.',
      r'$V_\text{rms}=\dfrac{%s}{\sqrt2}=%s$ V \quad 1A' % (sf(V0a), sf(V0a / RT2)), r'$V_\text{rms}=\dfrac{%s}{\sqrt2}=%s$ V \quad 1A' % (sf(V0a), sf(V0a / RT2)), '1A'),
    P(2, 3, r'求輸出電壓的頻率。', r'Find the frequency of the output voltage.',
      r'一個周期佔 4 格：$T=4\times0.5=2.0$ ms \quad 1M\\$f=\dfrac{1}{2.0\times10^{-3}}=%s$ Hz \quad 1A' % sf(1 / Ta),
      r'One period occupies 4 div: $T=4\times0.5=2.0$ ms \quad 1M\\$f=\dfrac{1}{2.0\times10^{-3}}=%s$ Hz \quad 1A' % sf(1 / Ta), '1M+1A')],
   **figs(cro, 2.5, 4, yg='4 V', tb='0.5 ms'))

# ac-SQ2 易：電暖爐額定值
Pq, I2r = 1320, 1320 / 220
sq(1,
   r'一部電暖爐的額定值為「220 V, 1320 W」，接到香港市電 (220 V, 50 Hz) 正常運作。',
   r'An electric heater rated ‘220 V, 1320 W’ is connected to the mains in Hong Kong (220 V, 50 Hz) and works normally.',
   [P(1, 2, r'額定值中的「220 V」是甚麼值？說明它的意義。', r'What kind of value is the ‘220 V’ in the rating? State its meaning.',
      r'方均根值：與它在同一電阻中產生相同發熱功率的穩定直流電壓是 220 V。 \quad 1',
      r'The r.m.s. value: a steady d.c. voltage of 220 V would produce heat at the same rate in the same resistor. \quad 1', '1'),
    P(1, 2, r'求流經電暖爐的電流的方均根值。', r'Find the r.m.s. current in the heater.',
      r'$I_\text{rms}=\dfrac{1320}{220}=%s$ A \quad 1A' % sf(I2r), r'$I_\text{rms}=\dfrac{1320}{220}=%s$ A \quad 1A' % sf(I2r), '1A'),
    P(1, 2, r'求電流的峰值。', r'Find the peak value of the current.',
      r'$I_0=\sqrt2\times%s=%s$ A \quad 1A' % (sf(I2r), sf(I2r * RT2)), r'$I_0=\sqrt2\times%s=%s$ A \quad 1A' % (sf(I2r), sf(I2r * RT2)), '1A'),
    P(1, 2, r'求電暖爐兩端電壓的峰值。', r'Find the peak value of the voltage across the heater.',
      r'$V_0=\sqrt2\times220=%s$ V \quad 1A' % sf(220 * RT2), r'$V_0=\sqrt2\times220=%s$ V \quad 1A' % sf(220 * RT2), '1A')])

# ac-SQ3 易：V-t 線圖
V03, T3, R3 = 50, 40e-3, 25.0
sq(1,
   r'下圖顯示加在一個 25 $\Omega$ 電阻兩端的正弦交流電壓 $V$ 隨時間 $t$ 的變化。',
   r'The figure shows how the sinusoidal alternating voltage $V$ across a 25 $\Omega$ resistor varies with time $t$.',
   [P(1, 2, r'求這個電壓的頻率。', r'Find the frequency of the voltage.',
      r'$T=40$ ms，$f=\dfrac{1}{0.040}=%s$ Hz \quad 1A' % sf(1 / T3, 2), r'$T=40$ ms, $f=\dfrac{1}{0.040}=%s$ Hz \quad 1A' % sf(1 / T3, 2), '1A'),
    P(1, 2, r'求這個電壓的方均根值。', r'Find the r.m.s. value of the voltage.',
      r'$V_\text{rms}=\dfrac{50}{\sqrt2}=%s$ V \quad 1A' % sf(V03 / RT2), r'$V_\text{rms}=\dfrac{50}{\sqrt2}=%s$ V \quad 1A' % sf(V03 / RT2), '1A'),
    P(2, 3, r'求電阻的平均功率。', r'Find the average power of the resistor.',
      r'$P=\dfrac{V_\text{rms}^2}{R}=\dfrac{(50/\sqrt2)^2}{25}$ \quad 1M\\$=%s$ W \quad 1A' % sf(V03 ** 2 / 2 / R3),
      r'$P=\dfrac{V_\text{rms}^2}{R}=\dfrac{(50/\sqrt2)^2}{25}$ \quad 1M\\$=%s$ W \quad 1A' % sf(V03 ** 2 / 2 / R3), '1M+1A')],
   **figs(vt, 50, 40))

# ac-SQ4 中：電熱水壺在 220 V 及 110 V
R4, m4, T4a, T4b, eff = 22.0, 1.00, 22, 100, 0.90
P4a = 220 ** 2 / R4
E4 = m4 * C_W * (T4b - T4a)
t4a = E4 / (eff * P4a)
P4b = 110 ** 2 / R4
t4b = E4 / (eff * P4b)
sq(2,
   r'一個電熱水壺的發熱元件電阻為 22.0 $\Omega$。用它把 1.00 kg、22 °C 的水加熱至 100 °C。水壺把電能轉為水的內能的效率為 90\%。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。假設發熱元件的電阻不變。',
   r'The heating element of an electric kettle has a resistance of 22.0 $\Omega$. It is used to heat 1.00 kg of water from 22 °C to 100 °C. The efficiency of converting electrical energy into the internal energy of the water is 90\%. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. Assume that the resistance of the element remains unchanged.',
   [P(2, 2, r'水壺接 220 V 市電。求它的功率。', r'The kettle is connected to the 220 V mains. Find its power.',
      r'$P=\dfrac{V^2}{R}=\dfrac{220^2}{22.0}$ \quad 1M\\$=%s$ W \quad 1A' % sf(P4a), r'$P=\dfrac{V^2}{R}=\dfrac{220^2}{22.0}$ \quad 1M\\$=%s$ W \quad 1A' % sf(P4a), '1M+1A'),
    P(2, 3, r'求把水加熱至 100 °C 所需的時間。', r'Find the time needed to heat the water to 100 °C.',
      r'$E=mc\Delta T=1.00\times4200\times78=%s$ J \quad 1M\\$t=\dfrac{%s}{0.90\times%s}=%s$ s \quad 1A' % (sf(E4, 4), sf(E4, 4), sf(P4a), sf(t4a)),
      r'$E=mc\Delta T=1.00\times4200\times78=%s$ J \quad 1M\\$t=\dfrac{%s}{0.90\times%s}=%s$ s \quad 1A' % (sf(E4, 4), sf(E4, 4), sf(P4a), sf(t4a)), '1M+1A'),
    P(2, 3, r'把水壺帶到市電為 110 V（方均根值）的地方，以相同效率加熱相同的水。求所需時間。', r'The kettle is taken to a place where the mains is 110 V (r.m.s.) and used to heat the same water with the same efficiency. Find the time needed.',
      r'$P^\prime=\dfrac{110^2}{22.0}=%s$ W（為原來的 $\dfrac14$） \quad 1M\\$t^\prime=\dfrac{%s}{0.90\times%s}=%s$ s（約為原來的 4 倍） \quad 1A' % (sf(P4b), sf(E4, 4), sf(P4b), sf(t4b)),
      r'$P^\prime=\dfrac{110^2}{22.0}=%s$ W ($\dfrac14$ of the original) \quad 1M\\$t^\prime=\dfrac{%s}{0.90\times%s}=%s$ s (about 4 times the original) \quad 1A' % (sf(P4b), sf(E4, 4), sf(P4b), sf(t4b)), '1M+1A')])

# ac-SQ5 中：方波與正弦波（兩個圖）
R5, V05 = 4.0, 6.0
sq(2,
   r'一盞燈的電阻為 4.0 $\Omega$（假設不變）。(a) 中的圖顯示一個方波交流電壓 P，(b) 中的圖顯示一個正弦交流電壓 Q，兩者的峰值都是 6.0 V。',
   r'A lamp has a resistance of 4.0 $\Omega$ (assume it is constant). The graph in (a) shows a square-wave alternating voltage P and the graph in (b) shows a sinusoidal alternating voltage Q. Both have a peak value of 6.0 V.',
   [P(2, 3, r'把 P 接到燈兩端。求燈的平均功率。', r'P is connected across the lamp. Find the average power of the lamp.',
      r'P 的大小一直是 6.0 V，效果與 6.0 V 直流電相同 \quad 1M\\$P=\dfrac{6.0^2}{4.0}=%s$ W \quad 1A' % sf(V05 ** 2 / R5, 2),
      r'The magnitude of P is always 6.0 V, so it is equivalent to 6.0 V d.c. \quad 1M\\$P=\dfrac{6.0^2}{4.0}=%s$ W \quad 1A' % sf(V05 ** 2 / R5, 2), '1M+1A',
      **figs(vt, 6, 20, shape='sq')),
    P(2, 3, r'把 Q 接到燈兩端。求燈的平均功率。', r'Q is connected across the lamp. Find the average power of the lamp.',
      r'$V_\text{rms}=\dfrac{6.0}{\sqrt2}=%s$ V \quad 1M\\$P=\dfrac{V_\text{rms}^2}{R}=%s$ W \quad 1A' % (sf(V05 / RT2), sf(V05 ** 2 / 2 / R5, 2)),
      r'$V_\text{rms}=\dfrac{6.0}{\sqrt2}=%s$ V \quad 1M\\$P=\dfrac{V_\text{rms}^2}{R}=%s$ W \quad 1A' % (sf(V05 / RT2), sf(V05 ** 2 / 2 / R5, 2)), '1M+1A',
      **figs(vt, 6, 20)),
    P(1, 2, r'多大的穩定直流電壓可令燈的亮度與接 Q 時相同？', r'What steady d.c. voltage would make the lamp as bright as when it is connected to Q?',
      r'%s V（即 Q 的方均根值） \quad 1A' % sf(V05 / RT2), r'%s V (the r.m.s. value of Q) \quad 1A' % sf(V05 / RT2), '1A'),
    P(1, 2, r'兩個電壓的峰值相同，解釋為何接 P 時燈較亮。', r'The two voltages have the same peak value. Explain why the lamp is brighter with P.',
      r'P 的電壓大小在任何時刻都等於峰值，而 Q 只在瞬間達到峰值，其餘時間較小，所以 P 的平均功率較大。 \quad 1',
      r'The magnitude of P equals the peak value at all times, whereas Q reaches the peak only momentarily and is smaller at other times, so the average power with P is larger. \quad 1', '1')],
   )

# ac-SQ6 中：比較交流電與直流電的熱效應（實驗）
V06 = 2.5 * 2.0
sq(2,
   r'一名學生想用一盞小燈泡、一個可調的直流電源、一個直流伏特計及一個光感應器，找出一個低壓交流電源的方均根電壓。',
   r'A student wants to find the r.m.s. voltage of a low-voltage a.c. supply, using a small lamp, a variable d.c. supply, a d.c. voltmeter and a light sensor.',
   [P(3, 5, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
      r'把燈泡接到交流電源，用光感應器量度並記錄燈泡的亮度（光感應器與燈泡的距離固定）。 \quad 1\\把燈泡改接到可調直流電源，並把伏特計接在燈泡兩端。 \quad 1\\調節直流電壓，直至光感應器的讀數與接交流電源時相同；這時伏特計的讀數便是交流電源的方均根電壓。 \quad 1',
      r'Connect the lamp to the a.c. supply and use the light sensor (at a fixed distance from the lamp) to measure and record the brightness. \quad 1\\Connect the lamp to the variable d.c. supply instead, with the voltmeter across the lamp. \quad 1\\Adjust the d.c. voltage until the light sensor reading is the same as with the a.c. supply; the voltmeter reading then gives the r.m.s. voltage of the a.c. supply. \quad 1', '1+1+1'),
    P(2, 3, r'把交流電源接到示波器，波形如下圖所示。預計實驗中伏特計的讀數是多少？', r'The a.c. supply is connected to a CRO and the trace is shown below. What voltmeter reading is expected in the experiment?',
      r'$V_0=2.5\times2=%s$ V \quad 1M\\$V_\text{rms}=\dfrac{%s}{\sqrt2}=%s$ V \quad 1A' % (sf(V06, 2), sf(V06, 2), sf(V06 / RT2)),
      r'$V_0=2.5\times2=%s$ V \quad 1M\\$V_\text{rms}=\dfrac{%s}{\sqrt2}=%s$ V \quad 1A' % (sf(V06, 2), sf(V06, 2), sf(V06 / RT2)), '1M+1A',
      **figs(cro, 2.5, 5, yg='2 V', tb='4 ms')),
    P(1, 2, r'為何用光感應器比較亮度，而不用眼睛觀察？', r'Why is a light sensor used to compare the brightness instead of observing with the eyes?',
      r'眼睛難以準確判斷兩次亮度是否相同；光感應器給出客觀的讀數，結果較準確。 \quad 1',
      r'It is difficult to judge accurately by eye whether the two brightnesses are equal; a light sensor gives an objective reading, so the result is more accurate. \quad 1', '1')])

# ac-SQ7 中：熱水爐的峰值電流及最大瞬時功率
P7 = 3300
I7r = P7 / 220
sq(2,
   r'浴室內一部電熱水爐的額定值為「220 V, 3300 W」，接到香港市電 (220 V, 50 Hz) 正常運作。',
   r'An electric water heater in a bathroom is rated ‘220 V, 3300 W’. It is connected to the mains in Hong Kong (220 V, 50 Hz) and works normally.',
   [P(1, 2, r'求電流的方均根值。', r'Find the r.m.s. current.',
      r'$I_\text{rms}=\dfrac{3300}{220}=%s$ A \quad 1A' % sf(I7r), r'$I_\text{rms}=\dfrac{3300}{220}=%s$ A \quad 1A' % sf(I7r), '1A'),
    P(1, 2, r'求電流的峰值。', r'Find the peak current.',
      r'$I_0=\sqrt2\times%s=%s$ A \quad 1A' % (sf(I7r), sf(I7r * RT2)), r'$I_0=\sqrt2\times%s=%s$ A \quad 1A' % (sf(I7r), sf(I7r * RT2)), '1A'),
    P(2, 3, r'求電熱水爐的最大瞬時功率。', r'Find the maximum instantaneous power of the water heater.',
      r'$P_\text{max}=V_0I_0=(\sqrt2\times220)(\sqrt2\times%s)$ \quad 1M\\$=%s$ W \quad 1A' % (sf(I7r), sf(2 * P7, 4)),
      r'$P_\text{max}=V_0I_0=(\sqrt2\times220)(\sqrt2\times%s)$ \quad 1M\\$=%s$ W \quad 1A' % (sf(I7r), sf(2 * P7, 4)), '1M+1A'),
    P(1, 2, r'解釋為何電熱水爐的額定功率是 3300 W，而不是它的最大瞬時功率。', r'Explain why the rated power of the water heater is 3300 W instead of its maximum instantaneous power.',
      r'電壓和電流不斷改變，瞬時功率只在峰值時才達到最大值，其餘時間較小；額定功率是一個周期內的平均功率，等於最大瞬時功率的一半。 \quad 1',
      r'The voltage and current keep changing, so the instantaneous power is maximum only at the peaks and smaller at other times. The rated power is the average power over a cycle, which is half of the maximum instantaneous power. \quad 1', '1')])

# ac-SQ8 中：示波器測量電阻兩端的電壓
amp8, per8, R8s = 3, 5, 10.0
V08, T8 = amp8 * 2.0, per8 * 4e-3
P8s = V08 ** 2 / 2 / R8s
sq(2,
   r'一個 10 $\Omega$ 的電阻接到一個正弦交流電源，示波器接在電阻兩端，波形如下圖所示。',
   r'A 10 $\Omega$ resistor is connected to a sinusoidal a.c. supply. A CRO is connected across the resistor and the trace is shown below.',
   [P(2, 3, r'求電壓的峰值和頻率。', r'Find the peak value and the frequency of the voltage.',
      r'$V_0=3\times2=%s$ V \quad 1A\\$T=5\times4=20$ ms，$f=%s$ Hz \quad 1A' % (sf(V08, 2), sf(1 / T8, 2)),
      r'$V_0=3\times2=%s$ V \quad 1A\\$T=5\times4=20$ ms, $f=%s$ Hz \quad 1A' % (sf(V08, 2), sf(1 / T8, 2)), '1A+1A'),
    P(2, 3, r'求電阻的平均功率。', r'Find the average power of the resistor.',
      r'$P=\dfrac{V_0^2}{2R}=\dfrac{6.0^2}{2\times10}$ \quad 1M\\$=%s$ W \quad 1A' % sf(P8s, 2),
      r'$P=\dfrac{V_0^2}{2R}=\dfrac{6.0^2}{2\times10}$ \quad 1M\\$=%s$ W \quad 1A' % sf(P8s, 2), '1M+1A'),
    P(2, 3, r'把電源的頻率加倍，峰值不變，示波器設定亦不變。描述屏幕上的波形有何改變，並說明電阻的平均功率有否改變。', r'The frequency of the supply is doubled with the peak value unchanged, and the CRO settings are not changed. Describe how the trace on the screen changes, and state whether the average power of the resistor changes.',
      r'峰高不變（3 格），一個周期只佔 2.5 格，屏幕上的周期數目加倍（由 2 個變為 4 個）。 \quad 1\\方均根值不變，平均功率不變（仍為 %s W）。 \quad 1' % sf(P8s, 2),
      r'The peak height is unchanged (3 div); one period occupies only 2.5 div, so the number of cycles on the screen doubles (from 2 to 4). \quad 1\\The r.m.s. value is unchanged, so the average power is unchanged (still %s W). \quad 1' % sf(P8s, 2), '1+1')],
   **figs(cro, amp8, per8, yg='2 V', tb='4 ms'))

# ac-SQ9 難：110 V 旅行水煲在香港使用
P9a, V9a = 1500, 110
R9 = V9a ** 2 / P9a
P9b = 220 ** 2 / R9
I9 = 220 / R9
sq(3,
   r'一個在外國購買的旅行電水煲額定值為「110 V, 1500 W」。有人把它直接插到香港 220 V 的市電插座使用，水煲插頭內裝有 13 A 保險絲。假設發熱元件的電阻不變。',
   r'A travel kettle bought overseas is rated ‘110 V, 1500 W’. Someone plugs it directly into a 220 V mains socket in Hong Kong. The plug of the kettle has a 13 A fuse. Assume that the resistance of the heating element remains unchanged.',
   [P(1, 2, r'求發熱元件的電阻。', r'Find the resistance of the heating element.',
      r'$R=\dfrac{110^2}{1500}=%s$ $\Omega$ \quad 1A' % sf(R9), r'$R=\dfrac{110^2}{1500}=%s$ $\Omega$ \quad 1A' % sf(R9), '1A'),
    P(2, 3, r'求水煲在香港市電下的功率（假設保險絲沒有燒斷）。', r'Find the power of the kettle on the Hong Kong mains (assume the fuse does not blow).',
      r'$P=\dfrac{220^2}{%s}$（或 $P\propto V^2$，$4\times1500$） \quad 1M\\$=%s$ W \quad 1A' % (sf(R9), sf(P9b, 2)),
      r'$P=\dfrac{220^2}{%s}$ (or $P\propto V^2$, $4\times1500$) \quad 1M\\$=%s$ W \quad 1A' % (sf(R9), sf(P9b, 2)), '1M+1A'),
    P(2, 3, r'求流經水煲的電流的方均根值和峰值。', r'Find the r.m.s. value and the peak value of the current in the kettle.',
      r'$I_\text{rms}=\dfrac{220}{%s}=%s$ A \quad 1A\\$I_0=\sqrt2\times%s=%s$ A \quad 1A' % (sf(R9), sf(I9), sf(I9), sf(I9 * RT2)),
      r'$I_\text{rms}=\dfrac{220}{%s}=%s$ A \quad 1A\\$I_0=\sqrt2\times%s=%s$ A \quad 1A' % (sf(R9), sf(I9), sf(I9), sf(I9 * RT2)), '1A+1A'),
    P(2, 3, r'說明插頭內的保險絲會怎樣，並解釋為何不應把保險絲換成粗銅線再使用。', r'State what happens to the fuse in the plug, and explain why the fuse should not be replaced by a thick copper wire for further use.',
      r'電流 %s A 大於 13 A，保險絲燒斷，水煲停止運作。 \quad 1\\若換成粗銅線，電流不會被切斷，水煲以 4 倍額定功率運作，發熱元件及電線會過熱，可能損壞或起火。 \quad 1' % sf(I9),
      r'The current %s A exceeds 13 A, so the fuse blows and the kettle stops. \quad 1\\With a thick copper wire, the current would not be cut off; the kettle would work at 4 times its rated power, and the element and cable would overheat and might be damaged or catch fire. \quad 1' % sf(I9), '1+1')])

# ac-SQ10 難：儲水式熱水爐（數據表）
m10, T10a, T10b, P10 = 50, 18, 60, 3000
E10 = m10 * C_W * (T10b - T10a)
t10 = E10 / P10
V010 = 300
Vr10 = V010 / RT2
P10b = P10 * (Vr10 / 220) ** 2
t10b = E10 / P10b
sq(3,
   r'下表列出一部儲水式電熱水爐的資料。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。假設發熱元件的電阻不變。',
   r'The table shows some data of a storage electric water heater. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. Assume that the resistance of the heating element remains unchanged.',
   [P(1, 2, r'求把水缸內的水由 18 °C 加熱至 60 °C 所需的能量。', r'Find the energy needed to heat the water in the tank from 18 °C to 60 °C.',
      r'$E=mc\Delta T=50\times4200\times42=%s$ J \quad 1A' % sci(E10), r'$E=mc\Delta T=50\times4200\times42=%s$ J \quad 1A' % sci(E10), '1A'),
    P(2, 3, r'在市電電壓為 220 V 時，求所需的加熱時間（以分鐘表示）。忽略熱量散失。', r'When the mains voltage is 220 V, find the heating time needed (in minutes). Neglect heat loss.',
      r'$t=\dfrac{E}{P}=\dfrac{%s}{3000}=%s$ s \quad 1M\\$=%s$ 分鐘 \quad 1A' % (sci(E10), sf(t10), sf(t10 / 60)),
      r'$t=\dfrac{E}{P}=\dfrac{%s}{3000}=%s$ s \quad 1M\\$=%s$ minutes \quad 1A' % (sci(E10), sf(t10), sf(t10 / 60)), '1M+1A'),
    P(3, 4, r'在用電高峰期，用示波器量得市電電壓的峰值只有 300 V。求這時熱水爐的功率，以及所需的加熱時間（以分鐘表示）。', r'During peak hours, the peak value of the mains voltage measured with a CRO is only 300 V. Find the power of the water heater at this time, and the heating time needed (in minutes).',
      r'$V_\text{rms}=\dfrac{300}{\sqrt2}=%s$ V \quad 1M\\$P^\prime=3000\times\left(\dfrac{%s}{220}\right)^2=%s$ W \quad 1A\\$t^\prime=\dfrac{%s}{%s}=%s$ s $=%s$ 分鐘 \quad 1A' % (sf(Vr10), sf(Vr10), sf(P10b), sci(E10), sf(P10b), sf(t10b), sf(t10b / 60)),
      r'$V_\text{rms}=\dfrac{300}{\sqrt2}=%s$ V \quad 1M\\$P^\prime=3000\times\left(\dfrac{%s}{220}\right)^2=%s$ W \quad 1A\\$t^\prime=\dfrac{%s}{%s}=%s$ s $=%s$ minutes \quad 1A' % (sf(Vr10), sf(Vr10), sf(P10b), sci(E10), sf(P10b), sf(t10b), sf(t10b / 60)), '1M+1A+1A'),
    P(1, 2, r'實際加熱時間比計算所得的長。提出一個原因。', r'The actual heating time is longer than the calculated value. Suggest one reason.',
      r'水缸及熱水會把熱散失到周圍環境（或部分熱用來加熱水缸及發熱元件本身）。 \quad 1',
      r'Heat is lost from the tank and the hot water to the surroundings (or some heat is used to heat up the tank and the element itself). \quad 1', '1')],
   fig_zh=tablev('zh', ['項目', '數值'], [['水缸內水的質量', '50 kg'], ['入水溫度', '18 °C'], ['設定溫度', '60 °C'], ['額定值', '220 V, 3000 W']], [3.6, 3.2]),
   fig_en=tablev('en', ['Item', 'Value'], [['mass of water in tank', '50 kg'], ['inlet water temperature', '18 °C'], ['set temperature', '60 °C'], ['rating', '220 V, 3000 W']], [4.6, 3.2]))

# =====================================================================
# 保險絲與斷路器 SQ（10）
# =====================================================================
T = 'fuse'

# fuse-SQ1 易：三件電器選保險絲（表）
ap1 = [('微波爐', 'microwave oven', 800), ('檯燈', 'desk lamp', 40), ('電暖爐', 'electric heater', 2500)]
cur1 = [p / 220 for _, _, p in ap1]
sq(1,
   r'下表列出三件電器的額定功率，它們都在 220 V 市電下使用。可供選擇的保險絲有 3 A、5 A 和 13 A。',
   r'The table shows the rated powers of three appliances, all used on the 220 V mains. Fuses of 3 A, 5 A and 13 A are available.',
   [P(2, 3, r'求每件電器正常運作時的電流。', r'Find the current in each appliance in normal operation.',
      r'微波爐 %s A，檯燈 %s A，電暖爐 %s A \quad 2（兩個正確得 1 分）' % tuple(sf(c) for c in cur1),
      r'Microwave oven %s A, desk lamp %s A, heater %s A \quad 2 (1 mark for two correct)' % tuple(sf(c) for c in cur1), '2'),
    P(2, 2, r'為每件電器選擇最合適的保險絲。', r'Choose the most suitable fuse for each appliance.',
      r'微波爐 5 A，檯燈 3 A，電暖爐 13 A \quad 2（兩個正確得 1 分）',
      r'Microwave oven 5 A, desk lamp 3 A, heater 13 A \quad 2 (1 mark for two correct)', '2'),
    P(1, 2, r'解釋為何不應為檯燈裝上 13 A 保險絲。', r'Explain why a 13 A fuse should not be used for the desk lamp.',
      r'檯燈的正常電流很小，若有故障令電流增大至數安培，13 A 保險絲也不會熔斷，電線可能過熱起火。 \quad 1',
      r'The normal current of the lamp is very small. If a fault raises the current to a few amperes, a 13 A fuse would not melt, and the cable might overheat and catch fire. \quad 1', '1')],
   fig_zh=tablev('zh', ['電器', '額定功率'], [[a, '%d W' % p] for a, _, p in ap1], [2.8, 2.6]),
   fig_en=tablev('en', ['Appliance', 'Rated power'], [[b, '%d W' % p] for _, b, p in ap1], [3.4, 2.6]))

# fuse-SQ2 易：熨斗電路
I2f = 1200 / 220
sq(1,
   r'下圖顯示一個額定值為「220 V, 1200 W」、有金屬外殼的電熨斗的電路，它接到 220 V 市電。',
   r'The figure shows the circuit of an electric iron rated ‘220 V, 1200 W’ with a metal case. It is connected to the 220 V mains.',
   [P(1, 2, r'說明保險絲怎樣保護電路。', r'State how the fuse protects the circuit.',
      r'電流過大時，保險絲因電流的熱效應熔斷，切斷電路。 \quad 1', r'When the current is too large, the fuse melts due to the heating effect of the current and breaks the circuit. \quad 1', '1'),
    P(1, 2, r'解釋為何保險絲要裝在火線上。', r'Explain why the fuse is connected in the live wire.',
      r'保險絲燒斷後，熨斗便與火線（高電壓）斷開，觸摸熨斗內部不會觸電。 \quad 1', r'After the fuse blows, the iron is disconnected from the live wire (at high voltage), so touching its inner parts will not cause a shock. \quad 1', '1'),
    P(2, 3, r'求熨斗正常運作時的電流，並在 3 A、5 A 和 13 A 中選擇最合適的保險絲。', r'Find the current in the iron in normal operation, and choose the most suitable fuse from 3 A, 5 A and 13 A.',
      r'$I=\dfrac{1200}{220}=%s$ A \quad 1A\\選 13 A（3 A 和 5 A 都小於正常電流） \quad 1' % sf(I2f),
      r'$I=\dfrac{1200}{220}=%s$ A \quad 1A\\Choose 13 A (3 A and 5 A are both below the normal current) \quad 1' % sf(I2f), '1A+1')],
   **figs(appliance))

# fuse-SQ3 易：斷路器與漏電斷路器
sq(1,
   r'現代家居電路的配電箱裝有斷路器及漏電斷路器。漏電斷路器在火線與中線的電流相差超過 30 mA 時便切斷電路。',
   r'The consumer unit of a modern household circuit is fitted with circuit breakers and a residual current circuit breaker (RCCB). The RCCB cuts off the circuit when the currents in the live and neutral wires differ by more than 30 mA.',
   [P(1, 2, r'說明斷路器比保險絲優勝的一點。', r'State one advantage of a circuit breaker over a fuse.',
      r'跳掣後可以復位再用，不用更換（或：反應較快）。 \quad 1', r'It can be reset and used again after tripping without replacement (or: it responds faster). \quad 1', '1'),
    P(2, 3, r'一個站在地上的人觸摸火線。解釋漏電斷路器怎樣保護他。', r'A person standing on the ground touches the live wire. Explain how the RCCB protects him.',
      r'部分電流經人體流到大地，沒有經中線返回，火線與中線的電流不再相等。 \quad 1\\相差超過 30 mA 時，漏電斷路器便迅速切斷電路。 \quad 1',
      r'Part of the current flows through his body to the earth instead of returning through the neutral wire, so the live and neutral currents are no longer equal. \quad 1\\When the difference exceeds 30 mA, the RCCB quickly cuts off the circuit. \quad 1', '1+1'),
    P(1, 2, r'解釋為何在上述情況下，13 A 保險絲不能保護這個人。', r'Explain why a 13 A fuse cannot protect the person in the above situation.',
      r'流經人體的電流只有數十毫安，遠小於 13 A，保險絲不會熔斷，但這電流已足以令人受傷甚至死亡。 \quad 1',
      r'The current through the body is only tens of milliamperes, far below 13 A, so the fuse does not melt, yet this current can already injure or kill a person. \quad 1', '1')])

# fuse-SQ4 中：即熱式電熱水爐
P4f = 6600
I4f = P4f / 220
m4f = P4f * 60 / (C_W * (40 - 18))
sq(2,
   r'一部即熱式電熱水爐的額定值為「220 V, 6.6 kW」。冷水流經熱水爐時由 18 °C 被加熱至 40 °C。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。',
   r'An instantaneous electric water heater is rated ‘220 V, 6.6 kW’. Cold water flowing through it is heated from 18 °C to 40 °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$.',
   [P(1, 2, r'求熱水爐正常運作時的電流。', r'Find the current in the heater in normal operation.',
      r'$I=\dfrac{6600}{220}=%s$ A \quad 1A' % sf(I4f), r'$I=\dfrac{6600}{220}=%s$ A \quad 1A' % sf(I4f), '1A'),
    P(2, 3, r'熱水爐的獨立電路可裝上 20 A、32 A、40 A 或 63 A 的斷路器。選出最合適的一個，並說明原因。', r'The separate circuit of the heater can be fitted with a circuit breaker of 20 A, 32 A, 40 A or 63 A. Choose the most suitable one and give a reason.',
      r'32 A \quad 1\\它是略高於正常電流 (%s A) 的最小額定值：20 A 會在正常使用時跳掣，40 A 及 63 A 保護較差。 \quad 1' % sf(I4f),
      r'32 A \quad 1\\It is the smallest rating slightly above the normal current (%s A): 20 A would trip in normal use, while 40 A and 63 A give poorer protection. \quad 1' % sf(I4f), '1+1'),
    P(2, 3, r'求每分鐘可被加熱的水的質量。忽略熱量散失。', r'Find the mass of water heated per minute. Neglect heat loss.',
      r'$Pt=mc\Delta T$：$6600\times60=m\times4200\times22$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m4f),
      r'$Pt=mc\Delta T$: $6600\times60=m\times4200\times22$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m4f), '1M+1A'),
    P(1, 2, r'解釋為何熱水爐要用較粗的電纜。', r'Explain why a thick cable is needed for the heater.',
      r'電流很大，粗電纜電阻較小，電纜產生的熱 ($I^2R$) 較少，不會過熱。 \quad 1', r'The current is large; a thick cable has a small resistance, so the heat produced in it ($I^2R$) is small and it does not overheat. \quad 1', '1')])

# fuse-SQ5 中：廚房分支電路（表）
ap5 = [('焗爐', 'oven', 2000), ('電水煲', 'electric kettle', 1800), ('電飯煲', 'rice cooker', 700), ('抽油煙機', 'cooker hood', 180)]
Pt5 = sum(p for _, _, p in ap5)
I5t = Pt5 / 220
sq(2,
   r'一條廚房分支電路接 220 V 市電，裝有 20 A 斷路器。下表列出這條電路上的電器。',
   r'A kitchen branch circuit on the 220 V mains is fitted with a 20 A circuit breaker. The table lists the appliances on this circuit.',
   [P(2, 3, r'求所有電器同時使用時，流經斷路器的總電流。', r'Find the total current through the circuit breaker when all the appliances are used at the same time.',
      r'$P=2000+1800+700+180=%d$ W \quad 1M\\$I=\dfrac{%d}{220}=%s$ A \quad 1A' % (Pt5, Pt5, sf(I5t)),
      r'$P=2000+1800+700+180=%d$ W \quad 1M\\$I=\dfrac{%d}{220}=%s$ A \quad 1A' % (Pt5, Pt5, sf(I5t)), '1M+1A'),
    P(1, 2, r'斷路器會否跳掣？說明原因。', r'Will the circuit breaker trip? Give a reason.',
      r'會，因為總電流 %s A 大於 20 A。 \quad 1' % sf(I5t), r'Yes, because the total current %s A exceeds 20 A. \quad 1' % sf(I5t), '1'),
    P(2, 3, r'要令斷路器不跳掣，只可關掉其中一件電器，而又要讓其餘電器盡量繼續使用。應關掉功率最小的哪一件電器？列出計算。', r'To prevent the breaker from tripping, only one appliance may be switched off, while keeping the others in use. Which appliance with the lowest power should be switched off? Show your calculation.',
      r'最大功率 $=20\times220=4400$ W，須減少最少 $%d-4400=%d$ W \quad 1M\\功率不少於 %d W 的電器中，電飯煲 (700 W) 最小，應關掉電飯煲（關掉抽油煙機不足夠）。 \quad 1A' % (Pt5, Pt5 - 4400, Pt5 - 4400),
      r'Maximum power $=20\times220=4400$ W, so at least $%d-4400=%d$ W must be removed \quad 1M\\Among the appliances of at least %d W, the rice cooker (700 W) has the lowest power, so switch off the rice cooker (switching off the cooker hood is not enough). \quad 1A' % (Pt5, Pt5 - 4400, Pt5 - 4400), '1M+1A')],
   fig_zh=tablev('zh', ['電器', '功率'], [[a, '%d W' % p] for a, _, p in ap5], [2.8, 2.4]),
   fig_en=tablev('en', ['Appliance', 'Power'], [[b, '%d W' % p] for _, b, p in ap5], [3.4, 2.4]))

# fuse-SQ6 中：兩元件電暖爐（圖）
R6 = 220 ** 2 / 1000
I6a, I6b = 220 / R6, 2 * 220 / R6
P6c = 1000 + 220 ** 2 / (R6 / 3)
I6c = P6c / 220
sq(2,
   r'下圖顯示一部電暖爐的電路。元件 1 和元件 2 相同，各在 220 V 下的功率為 1000 W。電暖爐接 220 V 市電。',
   r'The figure shows the circuit of an electric heater. Element 1 and element 2 are identical, each of power 1000 W at 220 V. The heater is connected to the 220 V mains.',
   [P(2, 3, r'求只閉合 S$_1$ 時，以及 S$_1$ 和 S$_2$ 都閉合時，流經保險絲的電流。', r'Find the current through the fuse when only S$_1$ is closed, and when both S$_1$ and S$_2$ are closed.',
      r'只閉合 S$_1$：$I=\dfrac{1000}{220}=%s$ A \quad 1A\\兩個都閉合：$I=%s$ A \quad 1A' % (sf(I6a), sf(I6b)),
      r'Only S$_1$ closed: $I=\dfrac{1000}{220}=%s$ A \quad 1A\\Both closed: $I=%s$ A \quad 1A' % (sf(I6a), sf(I6b)), '1A+1A'),
    P(1, 2, r'在 3 A、5 A 和 13 A 中，選擇最合適的保險絲。', r'Choose the most suitable fuse from 3 A, 5 A and 13 A.',
      r'13 A（略高於最大電流 %s A；3 A 和 5 A 會在兩個元件都開動時燒斷） \quad 1' % sf(I6b), r'13 A (slightly above the largest current %s A; 3 A and 5 A would blow with both elements on) \quad 1' % sf(I6b), '1'),
    P(2, 3, r'後來元件 2 有一部分被短路，電阻減至原來的 $\dfrac13$。兩個開關都閉合時，你所選的保險絲會否燒斷？列出計算。', r'Later, part of element 2 is short-circuited and its resistance drops to $\dfrac13$ of its original value. With both switches closed, will the fuse you have chosen blow? Show your calculation.',
      r'元件 2 的功率變為 3000 W，總功率 $=%d$ W \quad 1M\\$I=\dfrac{%d}{220}=%s$ A $>$ 13 A，保險絲燒斷 \quad 1A' % (P6c, P6c, sf(I6c)),
      r'The power of element 2 becomes 3000 W, total power $=%d$ W \quad 1M\\$I=\dfrac{%d}{220}=%s$ A $>$ 13 A, so the fuse blows \quad 1A' % (P6c, P6c, sf(I6c)), '1M+1A'),
    P(1, 2, r'為何開關 S$_1$ 和 S$_2$ 都裝在火線一邊？', r'Why are switches S$_1$ and S$_2$ both on the live side?',
      r'開關斷開後，元件便與火線斷開，觸摸元件不會觸電。 \quad 1', r'When a switch is open, its element is disconnected from the live wire, so touching the element will not give a shock. \quad 1', '1')],
   **figs(twoel))

# fuse-SQ7 中：漏電斷路器與人體電流（圖）
I7h = 8.0
Ib1 = 0.025
Rb = 220 / Ib1
Ib2 = 220 / 3000
sq(2,
   r'下圖顯示一部電暖爐的電路，電路受漏電斷路器保護（火線與中線電流相差超過 30 mA 時切斷電路），火線上亦裝有 13 A 保險絲。電暖爐正常運作，電流為 8.0 A。一個站在地上的人不慎觸摸火線上外露的一點 X，有 25 mA 電流經他的身體流到大地。',
   r'The figure shows the circuit of an electric heater protected by an RCCB (which cuts off the circuit when the currents in the live and neutral wires differ by more than 30 mA). A 13 A fuse is also fitted in the live wire. The heater works normally with a current of 8.0 A. A person standing on the ground accidentally touches an exposed point X on the live wire, and a current of 25 mA flows through his body to the earth.',
   [P(2, 3, r'這時火線電流 $I_\mathrm{L}$ 和中線電流 $I_\mathrm{N}$ 分別是多少？', r'What are the current in the live wire $I_\mathrm{L}$ and the current in the neutral wire $I_\mathrm{N}$ at this moment?',
      r'$I_\mathrm{L}=8.0+0.025=8.025$ A \quad 1A\\$I_\mathrm{N}=8.0$ A \quad 1A', r'$I_\mathrm{L}=8.0+0.025=8.025$ A \quad 1A\\$I_\mathrm{N}=8.0$ A \quad 1A', '1A+1A'),
    P(1, 2, r'漏電斷路器會否切斷電路？說明原因。', r'Will the RCCB cut off the circuit? Give a reason.',
      r'不會，兩者只相差 25 mA，小於 30 mA。 \quad 1', r'No. The difference is only 25 mA, which is less than 30 mA. \quad 1', '1'),
    P(1, 2, r'解釋為何 13 A 保險絲也不會燒斷。', r'Explain why the 13 A fuse does not blow either.',
      r'火線電流約 8.0 A，仍小於 13 A。 \quad 1', r'The live current is only about 8.0 A, still below 13 A. \quad 1', '1'),
    P(2, 3, r'若這人的皮膚潮濕，他身體的電阻降至 3000 $\Omega$。求流經他身體的電流，並說明漏電斷路器會否切斷電路。（假設市電電壓全部加在他的身體上。）', r'If the person’s skin is wet, the resistance of his body drops to 3000 $\Omega$. Find the current through his body and state whether the RCCB cuts off the circuit. (Assume that the whole mains voltage is across his body.)',
      r'$I=\dfrac{220}{3000}=%s$ A（%s mA） \quad 1M\\大於 30 mA，漏電斷路器會切斷電路。 \quad 1A' % (sf(Ib2), sf(Ib2 * 1e3)),
      r'$I=\dfrac{220}{3000}=%s$ A (%s mA) \quad 1M\\This exceeds 30 mA, so the RCCB cuts off the circuit. \quad 1A' % (sf(Ib2), sf(Ib2 * 1e3)), '1M+1A')],
   **figs(rccbfig))

# fuse-SQ8 中：保險絲線的熔斷電流實驗（表）
dia = ['0.15', '0.20', '0.25', '0.30']
imelt = ['2.1', '3.2', '4.4', '5.8']
I8f = 600 / 220
sq(2,
   r'一名學生研究保險絲線的直徑與熔斷電流的關係。他用同一種材料、不同直徑的保險絲線做實驗，結果如下表所示。',
   r'A student investigates how the melting current of a fuse wire depends on its diameter. He uses fuse wires of the same material but different diameters. The results are shown in the table.',
   [P(3, 5, r'描述怎樣量度一段保險絲線的熔斷電流。', r'Describe how the melting current of a piece of fuse wire can be measured.',
      r'把保險絲線夾在兩個接線柱之間，與安培計、可變電阻器及低壓直流電源串聯。 \quad 1\\由較小的電流開始，慢慢調節可變電阻器增大電流。 \quad 1\\記錄保險絲線熔斷時安培計的讀數；用相同直徑的新保險絲線重複，取平均值。 \quad 1',
      r'Clamp the fuse wire between two terminals and connect it in series with an ammeter, a rheostat and a low-voltage d.c. supply. \quad 1\\Starting from a small current, adjust the rheostat slowly to increase the current. \quad 1\\Record the ammeter reading when the wire melts; repeat with new wires of the same diameter and take the average. \quad 1', '1+1+1'),
    P(2, 3, r'一件 600 W 的電器在 220 V 下使用。根據上表，應選用哪一種直徑的保險絲線？列出計算。', r'A 600 W appliance is used at 220 V. Based on the table, which diameter of fuse wire should be used? Show your calculation.',
      r'$I=\dfrac{600}{220}=%s$ A \quad 1M\\選 0.20 mm（熔斷電流 3.2 A，略高於 %s A；0.15 mm 會在正常使用時熔斷） \quad 1A' % (sf(I8f), sf(I8f)),
      r'$I=\dfrac{600}{220}=%s$ A \quad 1M\\Choose 0.20 mm (melting current 3.2 A, slightly above %s A; 0.15 mm would melt in normal use) \quad 1A' % (sf(I8f), sf(I8f)), '1M+1A'),
    P(1, 2, r'提出一項實驗時的安全措施。', r'Suggest one safety precaution in the experiment.',
      r'把保險絲線放在耐熱墊上（或：戴護目鏡；熔斷時不要觸摸保險絲線）。 \quad 1', r'Place the fuse wire on a heat-resistant mat (or: wear safety goggles; do not touch the wire when it melts). \quad 1', '1')],
   fig_zh=tablev('zh', ['直徑 / mm'] + dia, [['熔斷電流 / A'] + imelt], [2.8, 1.3, 1.3, 1.3, 1.3]),
   fig_en=tablev('en', ['diameter / mm'] + dia, [['melting current / A'] + imelt], [3.4, 1.3, 1.3, 1.3, 1.3]))

# fuse-SQ9 難：拖板換用 20 A 保險絲
P9k, P9i, r9 = 2600, 1000, 0.15
I9t = (P9k + P9i) / 220
sq(3,
   r'一個電水煲 (2.6 kW) 和一個電熨斗 (1.0 kW) 同時插在一條拖板上，接 220 V 市電使用。拖板插頭裝有 13 A 保險絲，拖板電線（火線及中線合計）的電阻為 0.15 $\Omega$，電線最多可安全地承受 13 A。',
   r'An electric kettle (2.6 kW) and an electric iron (1.0 kW) are plugged into an extension board at the same time and used on the 220 V mains. The plug of the board has a 13 A fuse. The cable of the board (live and neutral wires together) has a resistance of 0.15 $\Omega$ and can safely carry at most 13 A.',
   [P(1, 2, r'求流經拖板插頭的總電流。（電線電阻對電流的影響可略去不計。）', r'Find the total current through the plug of the board. (The effect of the cable resistance on the current can be neglected.)',
      r'$I=\dfrac{2600+1000}{220}=%s$ A \quad 1A' % sf(I9t), r'$I=\dfrac{2600+1000}{220}=%s$ A \quad 1A' % sf(I9t), '1A'),
    P(1, 2, r'插頭內的保險絲會怎樣？', r'What happens to the fuse in the plug?',
      r'電流大於 13 A，保險絲燒斷。 \quad 1', r'The current exceeds 13 A, so the fuse blows. \quad 1', '1'),
    P(2, 3, r'有人把保險絲換成 20 A 的，使兩件電器可以同時使用。求這時拖板電線消耗的功率，並與電流為 13 A 時比較。', r'Someone replaces the fuse with a 20 A one so that both appliances can be used together. Find the power dissipated in the cable of the board, and compare it with that when the current is 13 A.',
      r'$P=I^2R=%s^2\times0.15=%s$ W \quad 1M\\電流為 13 A 時 $P=13^2\times0.15=%s$ W，前者約為後者的 %s 倍 \quad 1A' % (sf(I9t), sf(I9t ** 2 * r9), sf(169 * r9), sf(I9t ** 2 / 169, 2)),
      r'$P=I^2R=%s^2\times0.15=%s$ W \quad 1M\\At 13 A, $P=13^2\times0.15=%s$ W, so the former is about %s times the latter \quad 1A' % (sf(I9t), sf(I9t ** 2 * r9), sf(169 * r9), sf(I9t ** 2 / 169, 2)), '1M+1A'),
    P(2, 3, r'解釋為何換用 20 A 保險絲是危險的。', r'Explain why using a 20 A fuse is dangerous.',
      r'電線產生的熱大增，而電流超過電線可承受的 13 A 時保險絲也不會熔斷， \quad 1\\電線會過熱，絕緣層可能熔化，引致短路或火警。 \quad 1',
      r'Much more heat is produced in the cable, and the fuse would not melt even when the current exceeds the 13 A the cable can carry. \quad 1\\The cable would overheat and its insulation might melt, causing a short circuit or a fire. \quad 1', '1+1')])

# fuse-SQ10 難：外殼漏電與地線
Rf = 0.35 + 0.20
If10 = 220 / Rf
Ib10 = 220 / 2000
sq(3,
   r'一部有金屬外殼的電暖爐已接地，插頭內裝有 13 A 保險絲。因故障，暖爐內的火線碰到金屬外殼。由市電經火線至碰觸點的電阻為 0.20 $\Omega$，由外殼經地線到大地的電阻為 0.35 $\Omega$。',
   r'An electric heater with a metal case is earthed, and its plug has a 13 A fuse. Due to a fault, the live wire inside the heater touches the metal case. The resistance from the mains through the live wire to the point of contact is 0.20 $\Omega$, and that from the case through the earth wire to the earth is 0.35 $\Omega$.',
   [P(2, 3, r'估算故障時經地線流到大地的電流。（中線相對大地的電壓為零，市電電壓取 220 V。）', r'Estimate the current flowing through the earth wire to the earth during the fault. (The neutral wire is at zero voltage relative to the earth; take the mains voltage as 220 V.)',
      r'$I=\dfrac{220}{0.20+0.35}$ \quad 1M\\$=%s$ A \quad 1A' % sf(If10), r'$I=\dfrac{220}{0.20+0.35}$ \quad 1M\\$=%s$ A \quad 1A' % sf(If10), '1M+1A'),
    P(1, 2, r'解釋地線怎樣令這部電暖爐變得安全。', r'Explain how the earth wire makes the heater safe.',
      r'故障電流遠大於 13 A，保險絲立即熔斷，把電暖爐與火線斷開，外殼不再帶電。 \quad 1', r'The fault current is far larger than 13 A, so the fuse melts at once and disconnects the heater from the live wire; the case is no longer live. \quad 1', '1'),
    P(2, 3, r'若地線已斷開，一個站在地上、身體電阻為 2000 $\Omega$ 的人觸摸外殼。估算流經他身體的電流，並解釋為何保險絲不能保護他。', r'If the earth wire is broken, a person standing on the ground with a body resistance of 2000 $\Omega$ touches the case. Estimate the current through his body, and explain why the fuse cannot protect him.',
      r'$I\approx\dfrac{220}{2000}=%s$ A \quad 1A\\這電流遠小於 13 A，保險絲不會熔斷，但已足以造成嚴重電擊。 \quad 1' % sf(Ib10),
      r'$I\approx\dfrac{220}{2000}=%s$ A \quad 1A\\This is far below 13 A, so the fuse does not melt, but it is large enough to cause a serious electric shock. \quad 1' % sf(Ib10), '1A+1'),
    P(1, 2, r'在地線斷開的情況下，提出一種可保護這個人的裝置，並簡述原因。', r'With the earth wire broken, suggest a device that can protect the person, and briefly explain why.',
      r'漏電斷路器：電流經人體流到大地，火線與中線電流相差約 110 mA（超過 30 mA），它會迅速切斷電路。 \quad 1',
      r'An RCCB: the current flows through the body to the earth, so the live and neutral currents differ by about 110 mA (more than 30 mA) and it quickly cuts off the circuit. \quad 1', '1')])


# =====================================================================
# 家居接線 SQ（10）
# =====================================================================
T = 'wiring'

# wiring-SQ1 易：插頭接線（圖）
sq(1,
   r'下圖顯示一個三腳插頭的內部（從背面看，已拆去面蓋）。X、Y、Z 是三條電線。',
   r'The figure shows the inside of a three-pin plug (viewed from the back, with the cover removed). X, Y and Z are three wires.',
   [P(2, 3, r'寫出 X、Y、Z 分別是哪一條電線，以及各自絕緣層的顏色。', r'State which wire each of X, Y and Z is, and the colour of its insulation.',
      r'X：地線，綠黃色；Y：中線，藍色；Z：火線，棕色 \quad 2（兩個正確得 1 分）', r'X: earth wire, green and yellow; Y: neutral wire, blue; Z: live wire, brown \quad 2 (1 mark for two correct)', '2'),
    P(1, 2, r'為何 Z 要經保險絲接到插腳？', r'Why is Z connected to its pin through the fuse?',
      r'Z 是火線，保險絲在火線上，燒斷後電器便與火線斷開。 \quad 1', r'Z is the live wire. With the fuse in the live wire, the appliance is disconnected from the live wire when the fuse blows. \quad 1', '1'),
    P(1, 2, r'電線夾有甚麼作用？', r'What is the function of the cord grip?',
      r'夾緊電線的外層絕緣套，拉扯電線時內層電線不會從接線柱脫出。 \quad 1', r'It holds the outer sheath of the cable firmly so that the inner wires will not be pulled off the terminals when the cable is pulled. \quad 1', '1')],
   **figs(plug, wl={'E': 'X', 'N': 'Y', 'L': 'Z'}))

# wiring-SQ2 易：照明電路（圖）
I2w = (60 + 100) / 220
sq(1,
   r'下圖顯示一所房屋照明電路的一部分。燈 L$_1$ 的功率為 60 W，燈 L$_2$ 的功率為 100 W，兩者都在 220 V 下正常發亮。',
   r'The figure shows part of the lighting circuit of a house. Lamp L$_1$ has a power of 60 W and lamp L$_2$ 100 W, both lighting normally at 220 V.',
   [P(1, 2, r'為何兩盞燈要並聯？', r'Why are the two lamps connected in parallel?',
      r'每盞燈都得到 220 V 的全部市電電壓，並可以各自獨立開關。 \quad 1', r'Each lamp gets the full mains voltage of 220 V and can be switched on and off independently. \quad 1', '1'),
    P(1, 2, r'為何開關 S$_1$ 和 S$_2$ 裝在火線一邊？', r'Why are switches S$_1$ and S$_2$ on the live side?',
      r'開關斷開後燈座與火線斷開，更換燈泡時不會觸電。 \quad 1', r'When a switch is open, the lamp holder is disconnected from the live wire, so there is no shock when changing the bulb. \quad 1', '1'),
    P(2, 3, r'兩盞燈都亮着時，求流經保險絲的電流。', r'Find the current through the fuse when both lamps are on.',
      r'$P=60+100=160$ W \quad 1M\\$I=\dfrac{160}{220}=%s$ A \quad 1A' % sf(I2w), r'$P=60+100=160$ W \quad 1M\\$I=\dfrac{160}{220}=%s$ A \quad 1A' % sf(I2w), '1M+1A')],
   **figs(lighting, [('L$_1$', 'L', 'S$_1$'), ('L$_2$', 'L', 'S$_2$')]))

# wiring-SQ3 易：環形電路（圖）
sq(1,
   r'下圖顯示一所房屋的插座以環形電路連接。',
   r'The figure shows the sockets of a house connected in a ring circuit.',
   [P(1, 2, r'簡述甚麼是環形電路。', r'Briefly describe what a ring circuit is.',
      r'電纜由配電箱出發，經過各個插座後再回到配電箱，形成一個環。 \quad 1', r'The cable starts from the consumer unit, passes through each socket and returns to the consumer unit, forming a loop. \quad 1', '1'),
    P(2, 3, r'寫出環形電路的兩個優點。', r'State two advantages of a ring circuit.',
      r'電流可經兩條路徑流到插座，每段電纜的電流較小，可用較幼的電纜。 \quad 1\\若環的某處斷開，各插座仍有電供應（或：安裝新插座較方便）。 \quad 1',
      r'Current can reach a socket by two paths, so each part of the cable carries a smaller current and thinner cables can be used. \quad 1\\If the loop is broken at one point, all sockets still have power (or: new sockets can be added easily). \quad 1', '1+1'),
    P(1, 2, r'插座 Q 兩端的電壓是多少？', r'What is the voltage across socket Q?',
      r'220 V（各插座並聯，都有市電的全部電壓） \quad 1', r'220 V (the sockets are in parallel, each having the full mains voltage) \quad 1', '1')],
   **figs(ring))

# wiring-SQ4 中：保險絲及開關都在中線（圖）
sq(2,
   r'下圖顯示一部 2000 W 電暖爐的電路。電工錯誤地把保險絲和開關都裝在中線上。暖爐的金屬外殼已接地。X 是發熱元件與火線相連的一端。',
   r'The figure shows the circuit of a 2000 W electric heater. An electrician has wrongly connected both the fuse and the switch in the neutral wire. The metal case of the heater is earthed. X is the end of the heating element joined to the live wire.',
   [P(1, 2, r'開關閉合時，電暖爐能否正常運作？', r'Can the heater work normally when the switch is closed?',
      r'能，電路仍然完整，發熱元件兩端有 220 V。 \quad 1', r'Yes. The circuit is still complete and there is 220 V across the element. \quad 1', '1'),
    P(2, 3, r'開關斷開後，一個站在地上的人觸摸 X。他會否觸電？解釋你的答案。', r'After the switch is opened, a person standing on the ground touches X. Will he get an electric shock? Explain your answer.',
      r'會。 \quad 1\\開關在中線上，斷開後 X 仍與火線相連，相對大地有 220 V，電流會經人體流到大地。 \quad 1',
      r'Yes. \quad 1\\The switch is in the neutral wire, so X is still connected to the live wire after the switch is opened. X is at 220 V relative to the earth and current flows through the body to the earth. \quad 1', '1+1'),
    P(2, 3, r'若暖爐內的火線碰到金屬外殼，保險絲會否燒斷？解釋這情況有何危險。', r'If the live wire inside the heater touches the metal case, will the fuse blow? Explain the danger in this situation.',
      r'不會，故障電流經外殼及地線流到大地，不經中線上的保險絲。 \quad 1\\大電流持續流經地線，地線可能過熱起火；暖爐亦不會被切斷，若地線斷開，外殼便會帶電。 \quad 1',
      r'No. The fault current flows through the case and the earth wire to the earth, not through the fuse in the neutral wire. \quad 1\\A large current keeps flowing in the earth wire, which may overheat and cause a fire; the heater is not cut off, and if the earth wire breaks the case becomes live. \quad 1', '1+1'),
    P(1, 2, r'應怎樣更正這電路？', r'How should the circuit be corrected?',
      r'把保險絲和開關都改裝在火線上。 \quad 1', r'Move both the fuse and the switch to the live wire. \quad 1', '1')],
   **figs(appliance, fuse='N', switch='N', pts={'X': (7.2, 2.4)}))

# wiring-SQ5 中：環形電路的電流分配及電纜發熱（圖）
P5w = 3000
I5w = P5w / 220
r1, r2 = 0.10, 0.20
i1, i2 = I5w * r2 / (r1 + r2), I5w * r1 / (r1 + r2)
Pl = i1 ** 2 * r1 + i2 ** 2 * r2
Pl1 = I5w ** 2 * r1
RES = {'zh': [(5.5, 3.6, '路徑 1', 'above'), (7.6, -0.6, '路徑 2', 'below')], 'en': [(5.5, 3.6, 'path 1', 'above'), (7.6, -0.6, 'path 2', 'below')]}
sq(2,
   r'下圖顯示一個環形電路。一部 3.0 kW 的電暖爐插在插座 R 上，接 220 V 市電使用。由配電箱經 P、Q 到 R 的電纜（路徑 1）電阻為 0.10 $\Omega$，經 S 到 R 的電纜（路徑 2）電阻為 0.20 $\Omega$（兩者都已包括火線及中線）。電纜電阻對總電流的影響可略去不計。',
   r'The figure shows a ring circuit. A 3.0 kW electric heater is plugged into socket R and used on the 220 V mains. The cable from the consumer unit through P and Q to R (path 1) has a resistance of 0.10 $\Omega$, and that through S to R (path 2) has a resistance of 0.20 $\Omega$ (both including the live and neutral wires). The effect of the cable resistance on the total current can be neglected.',
   [P(1, 2, r'求電暖爐抽取的電流。', r'Find the current drawn by the heater.',
      r'$I=\dfrac{3000}{220}=%s$ A \quad 1A' % sf(I5w), r'$I=\dfrac{3000}{220}=%s$ A \quad 1A' % sf(I5w), '1A'),
    P(2, 3, r'求路徑 1 和路徑 2 中的電流。', r'Find the currents in path 1 and path 2.',
      r'兩條路徑並聯，電流與電阻成反比，比例 2 : 1 \quad 1M\\路徑 1：%s A；路徑 2：%s A \quad 1A' % (sf(i1), sf(i2)),
      r'The two paths are in parallel and the current is inversely proportional to resistance, in the ratio 2 : 1 \quad 1M\\Path 1: %s A; path 2: %s A \quad 1A' % (sf(i1), sf(i2)), '1M+1A'),
    P(2, 3, r'求電纜消耗的總功率。', r'Find the total power dissipated in the cable.',
      r'$P=%s^2\times0.10+%s^2\times0.20$ \quad 1M\\$=%s$ W \quad 1A' % (sf(i1), sf(i2), sf(Pl)),
      r'$P=%s^2\times0.10+%s^2\times0.20$ \quad 1M\\$=%s$ W \quad 1A' % (sf(i1), sf(i2), sf(Pl)), '1M+1A'),
    P(2, 3, r'後來路徑 2 的電纜斷開，電流只可經路徑 1 流到 R。求這時電纜消耗的功率，並說明可能的危險。', r'Later, the cable of path 2 breaks, so the current can reach R only through path 1. Find the power dissipated in the cable now, and state a possible danger.',
      r'$P=%s^2\times0.10=%s$ W \quad 1A\\電暖爐仍可運作，但全部電流流經路徑 1，電纜發熱增加，可能過熱。 \quad 1' % (sf(I5w), sf(Pl1)),
      r'$P=%s^2\times0.10=%s$ W \quad 1A\\The heater still works, but all the current flows in path 1; more heat is produced in the cable, which may overheat. \quad 1' % (sf(I5w), sf(Pl1)), '1A+1')],
   fig_zh=ring('zh', res=RES['zh']), fig_en=ring('en', res=RES['en']))

# wiring-SQ6 中：插頭的棕色及藍色電線接反（圖）
sq(2,
   r'下圖顯示一名學生為一部電器的插頭接線（從背面看）。圖中標示了接到各插腳的電線的顏色。',
   r'The figure shows how a student has wired the plug of an appliance (viewed from the back). The colours of the wires connected to the pins are labelled.',
   [P(1, 2, r'電器能否運作？', r'Can the appliance work?',
      r'能，元件兩端仍接在火線與中線之間，有 220 V。 \quad 1', r'Yes. The appliance is still connected between the live and neutral wires, with 220 V across it. \quad 1', '1'),
    P(2, 3, r'解釋這樣接線有甚麼安全問題。', r'Explain the safety problem of this wiring.',
      r'棕色（火線）接到 N 插腳，藍色（中線）經保險絲接到 L 插腳。 \quad 1\\保險絲和電器的開關實際上都在中線一邊：保險絲燒斷或關掉開關後，電器內部仍與火線相連，觸摸有觸電危險。 \quad 1',
      r'The brown (live) wire is connected to pin N, and the blue (neutral) wire goes through the fuse to pin L. \quad 1\\The fuse and the switch of the appliance are in effect on the neutral side: after the fuse blows or the switch is turned off, the inside of the appliance is still connected to the live wire, so there is a risk of electric shock. \quad 1', '1+1'),
    P(1, 2, r'應怎樣更正？', r'How should it be corrected?',
      r'把棕色電線接到連着保險絲的 L 插腳，藍色電線接到 N 插腳。 \quad 1', r'Connect the brown wire to pin L (through the fuse) and the blue wire to pin N. \quad 1', '1')],
   **figs(plug, wl={'zh': {'E': '綠黃色', 'N': '棕色', 'L': '藍色'}, 'en': {'E': 'green/yellow', 'N': 'brown', 'L': 'blue'}}))

# wiring-SQ7 中：選擇電纜（表）
cab = [('1.0', '10'), ('1.5', '15'), ('2.5', '20'), ('4.0', '27'), ('6.0', '34')]
I7w = 5500 / 220
sq(2,
   r'下表列出某款家居電纜的截面面積及可安全承受的最大電流。',
   r'The table shows the cross-sectional areas of a type of household cable and the maximum currents they can carry safely.',
   [P(2, 3, r'一部 5.5 kW 的電熱水爐接 220 V 市電。應選用哪一種電纜？列出計算。', r'A 5.5 kW electric water heater is connected to the 220 V mains. Which cable should be used? Show your calculation.',
      r'$I=\dfrac{5500}{220}=%s$ A \quad 1M\\選截面面積 4.0 mm$^2$ 的電纜（最大電流 27 A，是足夠的最幼電纜） \quad 1A' % sf(I7w),
      r'$I=\dfrac{5500}{220}=%s$ A \quad 1M\\Choose the cable of cross-sectional area 4.0 mm$^2$ (maximum 27 A, the thinnest cable that is enough) \quad 1A' % sf(I7w), '1M+1A'),
    P(2, 3, r'解釋為何截面面積較大的電纜可以安全地承受較大的電流。', r'Explain why a cable of larger cross-sectional area can safely carry a larger current.',
      r'截面面積較大，電纜電阻較小。 \quad 1\\在相同電流下產生的熱 ($I^2R$) 較少，溫度不會升得太高。 \quad 1',
      r'A larger cross-sectional area means a smaller resistance. \quad 1\\Less heat ($I^2R$) is produced at the same current, so the temperature does not rise too much. \quad 1', '1+1'),
    P(1, 2, r'若錯誤地使用 1.5 mm$^2$ 的電纜，可能有甚麼危險？', r'What danger may arise if a 1.5 mm$^2$ cable is wrongly used?',
      r'電流超過電纜可承受的 15 A，電纜過熱，絕緣層熔化，可能引致短路或火警。 \quad 1', r'The current exceeds the 15 A the cable can carry; the cable overheats and its insulation melts, possibly causing a short circuit or a fire. \quad 1', '1')],
   fig_zh=tablev('zh', ['截面面積 / mm$^2$'] + [a for a, _ in cab], [['最大電流 / A'] + [b for _, b in cab]], [3.2, 1.2, 1.2, 1.2, 1.2, 1.2]),
   fig_en=tablev('en', ['area / mm$^2$'] + [a for a, _ in cab], [['maximum current / A'] + [b for _, b in cab]], [3.6, 1.2, 1.2, 1.2, 1.2, 1.2]))

# wiring-SQ8 中：用電筆測試燈座
sq(2,
   r'電工安裝了一盞新的天花燈。他把燈的開關斷開，然後用電筆（試電筆）測試燈座的兩個接頭，發現電筆在其中一個接頭發亮。電筆接觸相對大地有高電壓的導體時便會發亮。',
   r'An electrician has installed a new ceiling lamp. He opens the lamp switch and then tests the two terminals of the lamp holder with a neon tester (test screwdriver). The tester lights up at one of the terminals. A neon tester lights up when it touches a conductor at a high voltage relative to the earth.',
   [P(2, 3, r'這個結果顯示電路有甚麼問題？解釋你的答案。', r'What fault in the circuit does this result show? Explain your answer.',
      r'開關錯誤地裝在中線上。 \quad 1\\開關斷開後，燈座的一個接頭仍與火線相連，相對大地有高電壓，所以電筆發亮。 \quad 1',
      r'The switch is wrongly connected in the neutral wire. \quad 1\\After the switch is opened, one terminal of the lamp holder is still connected to the live wire and is at a high voltage relative to the earth, so the tester lights up. \quad 1', '1+1'),
    P(1, 2, r'為何這樣的接法在更換燈泡時有危險？', r'Why is this wiring dangerous when changing the bulb?',
      r'即使關了燈，觸摸燈座接頭（或燈泡的金屬部分）仍可能觸電。 \quad 1', r'Even with the lamp switched off, touching the holder terminal (or the metal part of the bulb) may give an electric shock. \quad 1', '1'),
    P(2, 3, r'電工應怎樣更正？在更正前他應先做甚麼？說明原因。', r'How should the electrician correct it? What should he do first before correcting it? Give a reason.',
      r'把開關改裝在火線上。 \quad 1\\先關掉配電箱的總掣（或該電路的斷路器），因為燈座現時仍與火線相連，直接接線有觸電危險。 \quad 1',
      r'Move the switch to the live wire. \quad 1\\First switch off the main switch (or the circuit breaker of that circuit) at the consumer unit, because the lamp holder is still connected to the live wire and working on it directly risks an electric shock. \quad 1', '1+1')])

# wiring-SQ9 難：拖線轆的電纜發熱
Lc, rpm, Rh = 25, 0.012, 220 ** 2 / 1800
Rc = 2 * Lc * rpm
I9w = 220 / (Rh + Rc)
Pc = I9w ** 2 * Rc
Vh = I9w * Rh
sq(3,
   r'一個拖線轆的電纜長 25 m，電纜內火線和中線每米的電阻都是 0.012 $\Omega$。把一部額定值為「220 V, 1800 W」的電暖爐接到拖線轆，再插到 220 V 市電插座使用。假設電暖爐的電阻不變。',
   r'The cable of an extension reel is 25 m long. The live and neutral wires in the cable each have a resistance of 0.012 $\Omega$ per metre. An electric heater rated ‘220 V, 1800 W’ is connected to the reel, which is plugged into a 220 V mains socket. Assume that the resistance of the heater remains unchanged.',
   [P(1, 2, r'求電纜中電流所經導線的總電阻。', r'Find the total resistance of the conductors in the cable through which the current flows.',
      r'電流經火線及中線：$R=2\times25\times0.012=%s$ $\Omega$ \quad 1A' % sf(Rc, 2), r'The current flows in the live and neutral wires: $R=2\times25\times0.012=%s$ $\Omega$ \quad 1A' % sf(Rc, 2), '1A'),
    P(2, 3, r'求流經電暖爐的電流。', r'Find the current in the heater.',
      r'$R_\text{暖爐}=\dfrac{220^2}{1800}=%s$ $\Omega$ \quad 1M\\$I=\dfrac{220}{%s+%s}=%s$ A \quad 1A' % (sf(Rh), sf(Rh), sf(Rc, 2), sf(I9w)),
      r'$R_\text{heater}=\dfrac{220^2}{1800}=%s$ $\Omega$ \quad 1M\\$I=\dfrac{220}{%s+%s}=%s$ A \quad 1A' % (sf(Rh), sf(Rh), sf(Rc, 2), sf(I9w)), '1M+1A'),
    P(2, 3, r'求電纜消耗的功率，以及電暖爐兩端的電壓。', r'Find the power dissipated in the cable and the voltage across the heater.',
      r'$P=I^2R=%s^2\times%s=%s$ W \quad 1A\\$V=IR=%s\times%s=%s$ V \quad 1A' % (sf(I9w), sf(Rc, 2), sf(Pc), sf(I9w), sf(Rh), sf(Vh)),
      r'$P=I^2R=%s^2\times%s=%s$ W \quad 1A\\$V=IR=%s\times%s=%s$ V \quad 1A' % (sf(I9w), sf(Rc, 2), sf(Pc), sf(I9w), sf(Rh), sf(Vh)), '1A+1A'),
    P(2, 3, r'拖線轆的說明書提醒用家：使用大功率電器時，必須把電纜完全拉出。解釋原因。', r'The manual of the reel reminds users to unwind the cable fully when using high-power appliances. Explain why.',
      r'電纜的發熱功率約為 %s W。 \quad 1\\電纜捲在轆上時熱難以散失，溫度不斷上升，絕緣層可能熔化，引致短路或火警。 \quad 1' % sf(Pc, 2),
      r'Heat is produced in the cable at a rate of about %s W. \quad 1\\When the cable is wound on the reel, the heat cannot escape easily, so its temperature keeps rising; the insulation may melt, causing a short circuit or a fire. \quad 1' % sf(Pc, 2), '1+1')])

# wiring-SQ10 難：浴室熱水爐的雙極開關
P10w = 6000
I10w = P10w / 220
P10v = P10w * (200 / 220) ** 2
sq(3,
   r'一部 6.0 kW 的浴室電熱水爐接 220 V 市電，使用雙極開關（開關同時斷開火線和中線）。',
   r'A 6.0 kW bathroom electric water heater is connected to the 220 V mains with a double-pole switch (a switch that breaks both the live and the neutral wires).',
   [P(1, 2, r'求熱水爐正常運作時的電流。', r'Find the current in the heater in normal operation.',
      r'$I=\dfrac{6000}{220}=%s$ A \quad 1A' % sf(I10w), r'$I=\dfrac{6000}{220}=%s$ A \quad 1A' % sf(I10w), '1A'),
    P(2, 3, r'在一幢舊樓中，牆內的火線和中線被錯誤地接反了。若熱水爐只用一個裝在「火線」一邊的單極開關，解釋維修人員關掉開關後檢修熱水爐有何危險。', r'In an old building, the live and neutral wires in the wall have been wrongly swapped. If the heater used only a single-pole switch on the ‘live’ side, explain the danger to a technician who repairs the heater after switching it off.',
      r'開關實際上只斷開了中線。 \quad 1\\熱水爐的發熱元件仍與真正的火線相連，相對大地有 220 V，維修人員碰到便會觸電。 \quad 1',
      r'The switch actually breaks only the neutral wire. \quad 1\\The heating element is still connected to the real live wire at 220 V relative to the earth, so the technician gets a shock if he touches it. \quad 1', '1+1'),
    P(1, 2, r'解釋雙極開關怎樣消除上述危險。', r'Explain how a double-pole switch removes the above danger.',
      r'雙極開關同時斷開兩條線，無論哪一條是火線，熱水爐都與火線斷開。 \quad 1', r'It breaks both wires at the same time, so the heater is disconnected from the live wire whichever wire is live. \quad 1', '1'),
    P(2, 3, r'用電高峰期市電電壓降至 200 V。求熱水爐這時的功率。假設發熱元件的電阻不變。', r'During peak hours the mains voltage drops to 200 V. Find the power of the heater at this time. Assume that the resistance of the element remains unchanged.',
      r'$P\propto V^2$：$P=6000\times\left(\dfrac{200}{220}\right)^2$ \quad 1M\\$=%s$ W \quad 1A' % sf(P10v),
      r'$P\propto V^2$: $P=6000\times\left(\dfrac{200}{220}\right)^2$ \quad 1M\\$=%s$ W \quad 1A' % sf(P10v), '1M+1A')])

# =====================================================================
# 短計算 S（20）
# =====================================================================
T = 'ac'
s(1, 2, 3,
  r'某國家的市電電壓為 120 V（方均根值）。求市電電壓的峰值。',
  r'The mains voltage in a certain country is 120 V (r.m.s.). Find the peak value of the mains voltage.',
  r'$V_0=\sqrt2\,V_\text{rms}=\sqrt2\times120$ \quad 1M\\$=%s$ V \quad 1A' % sf(120 * RT2),
  r'$V_0=\sqrt2\,V_\text{rms}=\sqrt2\times120$ \quad 1M\\$=%s$ V \quad 1A' % sf(120 * RT2))

I0s = 4.5 * RT2
s(1, 2, 3,
  r'一個交流安培計接在一部電阻為 48 $\Omega$ 的電暖爐的電路中，讀數為 4.5 A。求電暖爐兩端電壓的峰值。',
  r'An a.c. ammeter connected in the circuit of an electric heater of resistance 48 $\Omega$ reads 4.5 A. Find the peak value of the voltage across the heater.',
  r'$I_0=\sqrt2\times4.5=%s$ A \quad 1M\\$V_0=I_0R=%s\times48=%s$ V \quad 1A' % (sf(I0s), sf(I0s), sf(I0s * 48)),
  r'$I_0=\sqrt2\times4.5=%s$ A \quad 1M\\$V_0=I_0R=%s\times48=%s$ V \quad 1A' % (sf(I0s), sf(I0s), sf(I0s * 48)))

s(2, 2, 3,
  r'一部電阻為 30 $\Omega$ 的電熱器接到一個峰值為 170 V 的正弦交流電源。求電熱器的平均功率。',
  r'A heater of resistance 30 $\Omega$ is connected to a sinusoidal a.c. supply of peak value 170 V. Find the average power of the heater.',
  r'$V_\text{rms}=\dfrac{170}{\sqrt2}=%s$ V \quad 1M\\$P=\dfrac{V_\text{rms}^2}{R}=%s$ W \quad 1A' % (sf(170 / RT2), sf(170 ** 2 / 60)),
  r'$V_\text{rms}=\dfrac{170}{\sqrt2}=%s$ V \quad 1M\\$P=\dfrac{V_\text{rms}^2}{R}=%s$ W \quad 1A' % (sf(170 / RT2), sf(170 ** 2 / 60)))

s(2, 2, 3,
  r'一個方均根值為 9.0 V 的正弦交流電壓加在一個 4.5 $\Omega$ 電阻兩端。求電流的峰值及電阻的平均功率。',
  r'A sinusoidal a.c. voltage of r.m.s. value 9.0 V is applied across a 4.5 $\Omega$ resistor. Find the peak current and the average power of the resistor.',
  r'$I_0=\dfrac{\sqrt2\times9.0}{4.5}=%s$ A \quad 1A\\$P=\dfrac{9.0^2}{4.5}=%s$ W \quad 1A' % (sf(9 * RT2 / 4.5), sf(81 / 4.5, 2)),
  r'$I_0=\dfrac{\sqrt2\times9.0}{4.5}=%s$ A \quad 1A\\$P=\dfrac{9.0^2}{4.5}=%s$ W \quad 1A' % (sf(9 * RT2 / 4.5), sf(81 / 4.5, 2)))

s(2, 2, 3,
  r'用示波器量度一個正弦交流電壓，Y 增益設定為 50 V/格。波形由中線至波峰高 3.2 格。求這個電壓的方均根值。',
  r'A sinusoidal a.c. voltage is measured with a CRO with the Y-gain set at 50 V/div. The trace is 3.2 divisions from the centre line to a crest. Find the r.m.s. value of the voltage.',
  r'$V_0=3.2\times50=160$ V \quad 1M\\$V_\text{rms}=\dfrac{160}{\sqrt2}=%s$ V \quad 1A' % sf(160 / RT2),
  r'$V_0=3.2\times50=160$ V \quad 1M\\$V_\text{rms}=\dfrac{160}{\sqrt2}=%s$ V \quad 1A' % sf(160 / RT2))

E6 = 0.80 * C_W * 80
t6a = E6 / 2400
P6b = 2400 * (230 / 220) ** 2
t6b = E6 / P6b
s(3, 3, 4,
  r'一個「220 V, 2.4 kW」的電熱水壺把 0.80 kg、20 °C 的水煮至 100 °C。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。若市電電壓升至 230 V（方均根值），煮沸相同的水需時多少？假設電阻不變，並忽略熱量散失。',
  r'An electric kettle rated ‘220 V, 2.4 kW’ heats 0.80 kg of water from 20 °C to 100 °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. If the mains voltage rises to 230 V (r.m.s.), how long does it take to boil the same water? Assume that the resistance is unchanged and neglect heat loss.',
  r'$E=0.80\times4200\times80=%s$ J \quad 1M\\$P^\prime=2400\times\left(\dfrac{230}{220}\right)^2=%s$ W \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(E6, 4), sf(P6b), sf(E6, 4), sf(P6b), sf(t6b)),
  r'$E=0.80\times4200\times80=%s$ J \quad 1M\\$P^\prime=2400\times\left(\dfrac{230}{220}\right)^2=%s$ W \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(E6, 4), sf(P6b), sf(E6, 4), sf(P6b), sf(t6b)))

V7s, I7a = 28.0, 2.0
Vr7 = V7s / RT2
s(3, 3, 4,
  r'一個電熱器接到一個正弦交流電源。串聯在電路中的交流安培計讀數為 2.0 A，接在電熱器兩端的示波器顯示電壓的峰值為 28 V。求電熱器的電阻及平均功率。',
  r'A heater is connected to a sinusoidal a.c. supply. An a.c. ammeter in series in the circuit reads 2.0 A, and a CRO connected across the heater shows a peak voltage of 28 V. Find the resistance and the average power of the heater.',
  r'安培計讀數是方均根值；$V_\text{rms}=\dfrac{28}{\sqrt2}=%s$ V \quad 1M\\$R=\dfrac{V_\text{rms}}{I_\text{rms}}=\dfrac{%s}{2.0}=%s$ $\Omega$ \quad 1A\\$P=V_\text{rms}I_\text{rms}=%s\times2.0=%s$ W \quad 1A' % (sf(Vr7), sf(Vr7), sf(Vr7 / I7a), sf(Vr7), sf(Vr7 * I7a)),
  r'The ammeter reading is an r.m.s. value; $V_\text{rms}=\dfrac{28}{\sqrt2}=%s$ V \quad 1M\\$R=\dfrac{V_\text{rms}}{I_\text{rms}}=\dfrac{%s}{2.0}=%s$ $\Omega$ \quad 1A\\$P=V_\text{rms}I_\text{rms}=%s\times2.0=%s$ W \quad 1A' % (sf(Vr7), sf(Vr7), sf(Vr7 / I7a), sf(Vr7), sf(Vr7 * I7a)))

T = 'fuse'
s(1, 2, 3,
  r'一個 750 W 的電熨斗接 220 V 市電。求它正常運作時的電流，並在 3 A、5 A 和 13 A 中選擇最合適的保險絲。',
  r'A 750 W electric iron is used on the 220 V mains. Find its current in normal operation and choose the most suitable fuse from 3 A, 5 A and 13 A.',
  r'$I=\dfrac{750}{220}=%s$ A \quad 1A\\選 5 A \quad 1' % sf(750 / 220),
  r'$I=\dfrac{750}{220}=%s$ A \quad 1A\\Choose 5 A \quad 1' % sf(750 / 220))

s(1, 2, 3,
  r'一個電飯煲接 220 V 市電正常運作時的電流為 3.2 A。求它的功率，並說明它的插頭可否裝上 3 A 保險絲。',
  r'A rice cooker draws a current of 3.2 A when working normally on the 220 V mains. Find its power, and state whether a 3 A fuse can be fitted in its plug.',
  r'$P=VI=220\times3.2=%d$ W \quad 1A\\不可以：正常電流 3.2 A 大於 3 A，保險絲在正常使用時便會燒斷 \quad 1' % (220 * 3.2),
  r'$P=VI=220\times3.2=%d$ W \quad 1A\\No: the normal current 3.2 A is larger than 3 A, so the fuse would blow in normal use \quad 1' % (220 * 3.2))

s(2, 2, 3,
  r'一條拖板接 220 V 市電，插頭裝有 10 A 保險絲。拖板上已有一部 1500 W 的電暖爐在使用。最多可再加上多大功率的電器，保險絲才不會燒斷？',
  r'An extension board on the 220 V mains has a 10 A fuse in its plug. A 1500 W heater is already in use on the board. What is the maximum power of other appliances that can be added without blowing the fuse?',
  r'最大總功率 $=220\times10=2200$ W \quad 1M\\可再加 $2200-1500=700$ W \quad 1A',
  r'Maximum total power $=220\times10=2200$ W \quad 1M\\Power that can be added $=2200-1500=700$ W \quad 1A')

s(2, 2, 3,
  r'一輛汽車的 12 V 電池為兩盞 60 W 的頭燈和一部 36 W 的風扇供電，三者並聯。在 10 A、15 A、20 A 和 30 A 的保險絲中，哪一個最適合？',
  r'The 12 V battery of a car supplies two 60 W headlamps and a 36 W fan, all in parallel. Which of the fuses 10 A, 15 A, 20 A and 30 A is the most suitable?',
  r'$I=\dfrac{2\times60+36}{12}=%s$ A \quad 1M\\選 15 A \quad 1A' % sf(156 / 12, 2),
  r'$I=\dfrac{2\times60+36}{12}=%s$ A \quad 1M\\Choose 15 A \quad 1A' % sf(156 / 12, 2))

mfl = 3.0 / 60
P5s = mfl * C_W * 25
s(2, 3, 4,
  r'一部即熱式電熱水爐每分鐘把 3.0 kg 的水由 15 °C 加熱至 40 °C，接 220 V 市電。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$，忽略熱量散失。求熱水爐的功率，並在 20 A、32 A 和 45 A 中選擇最合適的斷路器。',
  r'An instantaneous electric water heater on the 220 V mains heats 3.0 kg of water from 15 °C to 40 °C every minute. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$; neglect heat loss. Find the power of the heater and choose the most suitable circuit breaker from 20 A, 32 A and 45 A.',
  r'$P=\dfrac{mc\Delta T}{t}=\dfrac{3.0\times4200\times25}{60}=%s$ W \quad 1A\\$I=\dfrac{%s}{220}=%s$ A \quad 1M\\選 32 A \quad 1A' % (sf(P5s), sf(P5s), sf(P5s / 220)),
  r'$P=\dfrac{mc\Delta T}{t}=\dfrac{3.0\times4200\times25}{60}=%s$ W \quad 1A\\$I=\dfrac{%s}{220}=%s$ A \quad 1M\\Choose 32 A \quad 1A' % (sf(P5s), sf(P5s), sf(P5s / 220)))

s(2, 2, 3,
  r'一個電水煲的發熱元件電阻為 22.0 $\Omega$，插頭裝有 13 A 保險絲，接 220 V 市電。因故障，元件的電阻減至 11.0 $\Omega$。保險絲會否燒斷？列出計算。',
  r'The heating element of an electric kettle has a resistance of 22.0 $\Omega$, and its plug has a 13 A fuse. It is used on the 220 V mains. Due to a fault, the resistance of the element drops to 11.0 $\Omega$. Will the fuse blow? Show your calculation.',
  r'$I=\dfrac{220}{11.0}=%s$ A \quad 1M\\大於 13 A，保險絲燒斷 \quad 1A' % sf(220 / 11.0),
  r'$I=\dfrac{220}{11.0}=%s$ A \quad 1M\\This exceeds 13 A, so the fuse blows \quad 1A' % sf(220 / 11.0))

I7s = 11 * 240 / 220
s(3, 2, 3,
  r'一部電暖爐接 220 V 市電時的電流為 11 A，插頭裝有 13 A 保險絲。若市電電壓升至 240 V，保險絲會否燒斷？假設電暖爐的電阻不變。',
  r'An electric heater draws 11 A on the 220 V mains, and its plug has a 13 A fuse. If the mains voltage rises to 240 V, will the fuse blow? Assume that the resistance of the heater remains unchanged.',
  r'$I\propto V$：$I=11\times\dfrac{240}{220}=%s$ A \quad 1M\\小於 13 A，保險絲不會燒斷 \quad 1A' % sf(I7s),
  r'$I\propto V$: $I=11\times\dfrac{240}{220}=%s$ A \quad 1M\\This is below 13 A, so the fuse does not blow \quad 1A' % sf(I7s))

T = 'wiring'
s(1, 2, 3,
  r'一部有金屬外殼的電器已接地。因絕緣老化，電器運作時量得火線的電流為 6.00 A，中線的電流為 5.95 A。求經地線流到大地的電流，並判斷一個在火線與中線電流相差超過 30 mA 時切斷電路的漏電斷路器會否切斷電路。',
  r'An appliance with a metal case is earthed. Because its insulation has aged, the current in the live wire is found to be 6.00 A and that in the neutral wire 5.95 A when it is working. Find the current flowing through the earth wire to the earth, and decide whether an RCCB that cuts off the circuit when the live and neutral currents differ by more than 30 mA will cut off the circuit.',
  r'$I_\mathrm{E}=6.00-5.95=%s$ A（%d mA） \quad 1M\\大於 30 mA，漏電斷路器會切斷電路 \quad 1A' % (sf(0.05, 2), 50),
  r'$I_\mathrm{E}=6.00-5.95=%s$ A (%d mA) \quad 1M\\This exceeds 30 mA, so the RCCB cuts off the circuit \quad 1A' % (sf(0.05, 2), 50))

s(1, 2, 3,
  r'一條照明電路上有 8 盞並聯的 12 W LED 燈，接 220 V 市電。全部亮着時，求照明電路火線的電流。',
  r'A lighting circuit on the 220 V mains has eight 12 W LED lamps connected in parallel. Find the current in the live wire of the circuit when all the lamps are on.',
  r'$P=8\times12=96$ W \quad 1M\\$I=\dfrac{96}{220}=%s$ A \quad 1A' % sf(96 / 220),
  r'$P=8\times12=96$ W \quad 1M\\$I=\dfrac{96}{220}=%s$ A \quad 1A' % sf(96 / 220))

s(2, 2, 3,
  r'一部 2.64 kW 的電暖爐插在環形電路的一個插座上，接 220 V 市電。由配電箱沿兩邊到這個插座的電纜長度相同。求兩邊電纜各自的電流。',
  r'A 2.64 kW heater is plugged into a socket of a ring circuit on the 220 V mains. The cable lengths from the consumer unit to this socket along the two sides are equal. Find the current in the cable on each side.',
  r'$I=\dfrac{2640}{220}=%s$ A \quad 1M\\兩邊電阻相等，各 %s A \quad 1A' % (sf(2640 / 220), sf(2640 / 440, 2)),
  r'$I=\dfrac{2640}{220}=%s$ A \quad 1M\\The two sides have equal resistance, so %s A each \quad 1A' % (sf(2640 / 220), sf(2640 / 440, 2)))

s(2, 3, 4,
  r'一條拖板電線中火線和中線的總電阻為 0.40 $\Omega$。經拖板使用的電暖爐的電流為 10 A，插座電壓為 220 V。求電線消耗的功率及電暖爐兩端的電壓。',
  r'The live and neutral wires in the cable of an extension board have a total resistance of 0.40 $\Omega$. A heater used through the board draws 10 A, and the socket voltage is 220 V. Find the power dissipated in the cable and the voltage across the heater.',
  r'$P=I^2R=10^2\times0.40=%s$ W \quad 1A\\電線兩端電壓 $=10\times0.40=4.0$ V \quad 1M\\電暖爐兩端 $=220-4.0=%s$ V \quad 1A' % (sf(40.0, 2), sf(216.0, 3)),
  r'$P=I^2R=10^2\times0.40=%s$ W \quad 1A\\Voltage across the cable $=10\times0.40=4.0$ V \quad 1M\\Across the heater $=220-4.0=%s$ V \quad 1A' % (sf(40.0, 2), sf(216.0, 3)))

s(2, 2, 3,
  r'一部 7.0 kW 的電煮食爐接 220 V 市電。電工打算用一條最多可承受 27 A 的電纜。這條電纜是否合適？列出計算。',
  r'A 7.0 kW electric cooker is used on the 220 V mains. An electrician plans to use a cable that can carry at most 27 A. Is this cable suitable? Show your calculation.',
  r'$I=\dfrac{7000}{220}=%s$ A \quad 1M\\大於 27 A，電纜會過熱，不合適 \quad 1A' % sf(7000 / 220),
  r'$I=\dfrac{7000}{220}=%s$ A \quad 1M\\This exceeds 27 A, so the cable would overheat and is not suitable \quad 1A' % sf(7000 / 220))

ia, ib = 16 * 0.36 / 0.48, 16 * 0.12 / 0.48
s(3, 3, 4,
  r'環形電路的一個插座抽取 16 A 電流。由配電箱沿一邊到這個插座的電纜電阻為 0.12 $\Omega$，沿另一邊為 0.36 $\Omega$。求兩邊電纜的電流及電纜消耗的總功率。',
  r'A socket in a ring circuit draws a current of 16 A. The cable resistance from the consumer unit to this socket along one side is 0.12 $\Omega$, and along the other side 0.36 $\Omega$. Find the currents in the two sides and the total power dissipated in the cable.',
  r'電流與電阻成反比，比例 3 : 1 \quad 1M\\0.12 $\Omega$ 一邊 %s A，0.36 $\Omega$ 一邊 %s A \quad 1A\\$P=%s^2\times0.12+%s^2\times0.36=%s$ W \quad 1A' % (sf(ia, 2), sf(ib, 2), sf(ia, 2), sf(ib, 2), sf(ia ** 2 * 0.12 + ib ** 2 * 0.36)),
  r'Current is inversely proportional to resistance, in the ratio 3 : 1 \quad 1M\\0.12 $\Omega$ side: %s A; 0.36 $\Omega$ side: %s A \quad 1A\\$P=%s^2\times0.12+%s^2\times0.36=%s$ W \quad 1A' % (sf(ia, 2), sf(ib, 2), sf(ia, 2), sf(ib, 2), sf(ia ** 2 * 0.12 + ib ** 2 * 0.36)))


# ---------------- 自我檢查 ----------------
_finalize()


def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    want = {('ac', 'MC'): 17, ('ac', 'SQ'): 10, ('ac', 'S'): 7, ('fuse', 'MC'): 17, ('fuse', 'SQ'): 10, ('fuse', 'S'): 7,
            ('wiring', 'MC'): 16, ('wiring', 'SQ'): 10, ('wiring', 'S'): 6}
    got = Counter((q['topic'], q['kind']) for q in Q)
    assert got == want, got
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert abs(d[1] - 30) <= 3 and abs(d[2] - 50) <= 4 and abs(d[3] - 20) <= 3, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 2, a
    return d, a


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
