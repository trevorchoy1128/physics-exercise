# C5 新題 批次 C5-b7：腹線與節線、駐波的形成與計算、波的折射（綜合題及難題）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次無溫度計／燈泡圖）

TOPICS = {
    'pattern': {'zh': '腹線與節線', 'en': 'Antinodal and nodal lines'},
    'standing': {'zh': '駐波的形成與計算', 'en': 'Formation of stationary waves'},
    'refr': {'zh': '波的折射', 'en': 'Refraction of waves'},
}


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


def dg(x):
    """角度取一位小數（四捨五入）。"""
    return str(Decimal(repr(float('%.10g' % x))).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


def sind(a):
    return math.sin(math.radians(a))


def asind(s):
    return math.degrees(math.asin(s))


V = 'cm s$^{-1}$'
VM = 'm s$^{-1}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def table(rows, hw=2.6, cw=1.35, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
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


def tabfig(rows_zh, rows_en, **k):
    return {'fig_zh': table(rows_zh, **k), 'fig_en': table(rows_en, **k)}


LEG = {'zh': ('波峰', '波谷'), 'en': ('crest', 'trough')}


def crests(L, lam=0.62, c=1.25, R=3.3, pts=(), legend=True):
    """兩個同相點波源的俯視圖：實線圓為波峰（半徑 kλ），虛線圓為波谷（半徑 (k-1/2)λ）。
    pts: [(r1/λ, r2/λ, 標籤, anchor)]，點位於以 S1 為圓心半徑 r1 及以 S2 為圓心半徑 r2 的交點（上半部）。"""
    b = PIC + r'\begin{scope}\clip (-3.6,0) rectangle (3.6,3.5);'
    k = 1
    while k * lam <= R + 0.01:
        for sx in (-c, c):
            b += r'\draw[line width=0.5pt] (%.3f,0) circle (%.3f);' % (sx, k * lam)
        k += 1
    k = 1
    while (k - 0.5) * lam <= R + 0.01:
        for sx in (-c, c):
            b += r'\draw[line width=0.5pt,dashed] (%.3f,0) circle (%.3f);' % (sx, (k - 0.5) * lam)
        k += 1
    b += r'\end{scope}'
    b += r'\draw[thick] (-3.6,0) -- (3.6,0);'
    b += r'\fill (%.3f,0) circle (2.2pt) node[below,inner sep=3pt] {S$_1$}; \fill (%.3f,0) circle (2.2pt) node[below,inner sep=3pt] {S$_2$};' % (-c, c)
    for r1, r2, lab, anc in pts:
        r1, r2 = r1 * lam, r2 * lam
        x = (r1 ** 2 - r2 ** 2) / (4 * c)
        y = math.sqrt(r1 ** 2 - (x + c) ** 2)
        b += r'\fill[white] (%.3f,%.3f) circle (3.2pt); \fill (%.3f,%.3f) circle (2pt);' % (x, y, x, y)
        b += r'\node[%s,fill=white,inner sep=1pt,font=\small\bfseries] at (%.3f,%.3f) {%s};' % (anc, x, y, lab)
    if legend:
        z, t = LEG[L]
        b += r'\draw (-2.6,-0.85) -- (-1.9,-0.85) node[right] {%s}; \draw[dashed] (0.6,-0.85) -- (1.3,-0.85) node[right] {%s};' % (z, t)
    return b + END


def crestfigs(*a, **k):
    return {'fig_zh': crests('zh', *a, **k), 'fig_en': crests('en', *a, **k)}


def hyper(L, dl, lines, c=1.5, Y=3.3, X=3.7, pts=(), dlab=None, legend=True):
    """兩同相波源（相距 dl 個波長）上半部的腹線（實線）及節線（虛線）。
    lines: [(程差/λ, 標籤)]，程差 = S1P - S2P（正值在 S2 一方）。整數為腹線，半整數為節線。"""
    lam = 2 * c / dl
    b = PIC
    for k, lab in lines:
        nodal = abs(k * 2) % 2 == 1
        sty = 'thick,dashed' if nodal else 'thick'
        if k == 0:
            b += r'\draw[%s] (0,0) -- (0,%.2f);' % (sty, Y)
            ex, ey = 0, Y
        else:
            a = abs(k) * lam / 2
            bb = math.sqrt(c * c - a * a)
            s = 1 if k > 0 else -1
            P = []
            for i in range(61):
                y = Y * i / 60
                x = s * a * math.sqrt(1 + y * y / (bb * bb))
                if abs(x) > X:
                    # 找邊界交點
                    y = bb * math.sqrt((X / a) ** 2 - 1)
                    P.append((s * X, y))
                    break
                P.append((x, y))
            b += r'\draw[%s] plot coordinates {%s};' % (sty, ' '.join('(%.3f,%.3f)' % p for p in P))
            ex, ey = P[-1]
        if lab:
            if ey >= Y - 0.01:
                b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (ex, ey, lab)
            else:
                b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % ('right' if ex > 0 else 'left', ex, ey, lab)
    b += r'\draw[thick] (%.2f,0) -- (%.2f,0);' % (-X, X)
    b += r'\fill (%.3f,0) circle (2.2pt) node[below,inner sep=3pt] {S$_1$}; \fill (%.3f,0) circle (2.2pt) node[below,inner sep=3pt] {S$_2$};' % (-c, c)
    for x, y, lab, anc in pts:
        b += r'\fill (%.3f,%.3f) circle (2pt) node[%s,inner sep=2pt] {%s};' % (x, y, anc, lab)
    if dlab:
        b += dimh(-c, c, -0.75, dlab)
    if legend:
        z = {'zh': ('腹線', '節線'), 'en': ('antinodal line', 'nodal line')}[L]
        yl = -1.45 if dlab else -0.9
        b += r'\draw[thick] (-3.0,%.2f) -- (-2.3,%.2f) node[right] {%s}; \draw[thick,dashed] (0.5,%.2f) -- (1.2,%.2f) node[right] {%s};' % (yl, yl, z[0], yl, yl, z[1])
    return b + END


def hyperfigs(*a, **k):
    return {'fig_zh': hyper('zh', *a, **k), 'fig_en': hyper('en', *a, **k)}


def hyper_x(dl, k, y, c=1.5):
    """hyper() 圖中程差為 kλ 的曲線在高度 y 的 x 坐標。"""
    if k == 0:
        return 0.0
    lam = 2 * c / dl
    a = abs(k) * lam / 2
    bb = math.sqrt(c * c - a * a)
    return (1 if k > 0 else -1) * a * math.sqrt(1 + y * y / (bb * bb))


def twosrc(L, S1, S2, P, l1=None, l2=None, dlab=None, extra=()):
    """俯視圖：S1、S2 及點 P（繪圖坐標），連線並標距離。"""
    b = PIC
    (x1, y1), (x2, y2), (px, py, plab) = S1, S2, P
    b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, px, py, x2, y2)
    if l1:
        b += r'\node[anchor=east,inner sep=3pt] at (%.3f,%.3f) {%s};' % ((x1 + px) / 2, (y1 + py) / 2, l1)
    if l2:
        b += r'\node[anchor=west,inner sep=3pt] at (%.3f,%.3f) {%s};' % ((x2 + px) / 2, (y2 + py) / 2, l2)
    b += r'\fill (%.3f,%.3f) circle (2.2pt) node[below,inner sep=3pt] {S$_1$};' % (x1, y1)
    b += r'\fill (%.3f,%.3f) circle (2.2pt) node[below,inner sep=3pt] {S$_2$};' % (x2, y2)
    b += r'\fill (%.3f,%.3f) circle (2pt) node[above,inner sep=3pt] {%s};' % (px, py, plab)
    if dlab:
        b += dimh(x1, x2, min(y1, y2) - 0.8, dlab)
    for e in extra:
        b += e
    return b + END


SWL = {'zh': {'vib': '振動器', 'pul': '滑輪', 'mass': '砝碼', 'wall': '固定點'},
       'en': {'vib': 'vibrator', 'pul': 'pulley', 'mass': 'mass', 'wall': 'fixed end'}}


def swave(L, n, A=0.55, W=8.0, pts=(), dimlab=None, left='vib', right='pulley', snap=False, envelope=True, labels=True):
    """弦上駐波：n 圈。snap=True 時只畫 t=0 位移最大時的形狀（實線），envelope 畫另一邊（虛線）。
    pts: [(x/W, 標籤, 'curve'/'node'), ...]。"""
    t = SWL[L]
    b = PIC
    N = 24 * n
    up = ' '.join('(%.3f,%.3f)' % (W * i / N, A * math.sin(n * math.pi * i / N)) for i in range(N + 1))
    dn = ' '.join('(%.3f,%.3f)' % (W * i / N, -A * math.sin(n * math.pi * i / N)) for i in range(N + 1))
    b += r'\draw[thick] plot coordinates {%s};' % up
    if envelope:
        b += r'\draw[thick,dashed] plot coordinates {%s};' % dn
    if not snap:
        b += r'\draw[gray,thin] (0,0) -- (%.2f,0);' % W
    if left == 'vib':
        b += r'\draw[thick,fill=white] (-1.5,-0.45) rectangle (-0.3,0.45); \draw[thick] (-0.3,0) -- (0,0);'
        b += r'\draw[thick] (0,-0.25) -- (0,0.25);'
        if labels:
            b += r'\node[below,inner sep=3pt] at (-0.9,-0.45) {%s};' % t['vib']
    else:
        b += r'\fill[pattern=north east lines] (-0.3,-0.8) rectangle (0,0.8); \draw[thick] (0,-0.8) -- (0,0.8);'
    if right == 'pulley':
        b += r'\draw[thick] (%.2f,-0.3) circle (0.3); \fill (%.2f,-0.3) circle (1pt);' % (W, W)
        b += r'\draw[thick] (%.2f,-0.3) -- (%.2f,-1.5); \draw[thick,fill=gray!30] (%.2f,-1.5) rectangle (%.2f,-1.95);' % (W + 0.3, W + 0.3, W + 0.05, W + 0.55)
        b += r'\draw[thick] (%.2f,-0.3) -- (%.2f,-0.75);' % (W, W)
        b += r'\draw[thick] (%.2f,-0.75) -- (%.2f,-0.75);' % (W - 0.6, W + 0.15)
        b += r'\fill[pattern=north east lines] (%.2f,-0.75) rectangle (%.2f,-1.05);' % (W - 0.6, W + 0.15)
        if labels:
            b += r'\node[right,inner sep=3pt] at (%.2f,-0.25) {%s};' % (W + 0.3, t['pul'])
            b += r'\node[right,inner sep=3pt] at (%.2f,-1.72) {%s};' % (W + 0.55, t['mass'])
    else:
        b += r'\fill[pattern=north east lines] (%.2f,-0.8) rectangle (%.2f,0.8); \draw[thick] (%.2f,-0.8) -- (%.2f,0.8);' % (W, W + 0.3, W, W)
    for xf, lab, kind in pts:
        x = W * xf
        y = A * math.sin(n * math.pi * xf) if kind == 'curve' else 0.0
        anc = 'above' if y >= 0 else 'below'
        if kind == 'node':
            anc = 'below'
        b += r'\fill (%.3f,%.3f) circle (2pt) node[%s,inner sep=3pt] {%s};' % (x, y, anc, lab)
    if dimlab:
        yy = -A - 0.75 if right != 'pulley' else -2.3
        b += dimh(0, W, yy, dimlab)
    return b + END


def swfigs(*a, **k):
    return {'fig_zh': swave('zh', *a, **k), 'fig_en': swave('en', *a, **k)}


def _clip(px, py, dx, dy, x0, x1, y0, y1):
    """直線 p + t d 在矩形內的 t 範圍（Liang–Barsky）。"""
    t0, t1 = -1e9, 1e9
    for p, q in ((-dx, px - x0), (dx, x1 - px), (-dy, py - y0), (dy, y1 - py)):
        if abs(p) < 1e-12:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
    return (t0, t1) if t0 < t1 else None


RL = {'zh': {'deep': '深水區', 'shallow': '淺水區', 'bd': '分界'},
      'en': {'deep': 'deep region', 'shallow': 'shallow region', 'bd': 'boundary'}}


def refr(L, th1, lam1, lam2, deep_left=True, W=3.4, H=2.1, ray_on=True, angs=None, lamlab=None, nmark=False):
    """俯視圖：分界為 x = 0 的直線。左區波長 lam1（繪圖單位），右區 lam2，
    th1 為左區的入射角（波的傳播方向與法線的夾角，亦即波陣面與分界的夾角）。
    angs=(左標籤, 右標籤)；lamlab=(左標籤, 右標籤) 標示相鄰波陣面距離。"""
    t = RL[L]
    th2 = asind(sind(th1) * lam2 / lam1) if th1 else 0
    b = PIC
    sh = (0, W) if deep_left else (-W, 0)
    b += r'\fill[gray!15] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (sh[0], -H, sh[1], H)
    b += r'\draw (%.2f,%.2f) rectangle (%.2f,%.2f);' % (-W, -H, W, H)
    b += r'\draw[very thick] (0,%.2f) -- (0,%.2f);' % (-H, H)
    lt, rt = (t['deep'], t['shallow']) if deep_left else (t['shallow'], t['deep'])
    b += r'\node[above] at (%.2f,%.2f) {%s}; \node[above] at (%.2f,%.2f) {%s};' % (-W / 2, H, lt, W / 2, H, rt)
    segs = []
    if th1 == 0:
        x = -lam1
        while x > -W + 0.05:
            segs.append(((x, -H), (x, H), 'L', 0)); x -= lam1
        x = lam2
        while x < W - 0.05:
            segs.append(((x, -H), (x, H), 'R', 0)); x += lam2
    else:
        a1, a2 = math.radians(th1), math.radians(th2)
        s = lam1 / math.sin(a1)
        u1, w1 = (math.cos(a1), -math.sin(a1)), (math.sin(a1), math.cos(a1))
        u2, w2 = (math.cos(a2), -math.sin(a2)), (math.sin(a2), math.cos(a2))
        y0 = 0.3 * s
        for kk in range(-40, 40):
            yk = y0 + kk * s
            r = _clip(0, yk, w1[0], w1[1], -W, 0, -H, H)
            if r and r[1] - r[0] > 0.05:
                segs.append(((r[0] * w1[0], yk + r[0] * w1[1]), (r[1] * w1[0], yk + r[1] * w1[1]), 'L', kk))
            r = _clip(0, yk, w2[0], w2[1], 0, W, -H, H)
            if r and r[1] - r[0] > 0.05:
                segs.append(((r[0] * w2[0], yk + r[0] * w2[1]), (r[1] * w2[0], yk + r[1] * w2[1]), 'R', kk))
    for p, q, side, kk in segs:
        b += r'\draw[line width=0.9pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (p[0], p[1], q[0], q[1])
    if th1 == 0:
        if ray_on:
            b += ray(-W + 0.2, -H + 0.45, -0.9, -H + 0.45, 'thick')
        if lamlab:
            def _dm(xa, xb, lab):
                y = -H - 0.35
                return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, -H, xa, y - 0.08, xb, -H, xb, y - 0.08) +
                        r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, y, xb, y) +
                        r'\node[below,inner sep=4pt] at (%.3f,%.3f) {%s};' % ((xa + xb) / 2, y - 0.08, lab))
            xs = sorted(p[0] for p, q, sd, k in segs if sd == 'L')
            b += _dm(xs[-3], xs[-2], lamlab[0])
            xs = sorted(p[0] for p, q, sd, k in segs if sd == 'R')
            b += _dm(xs[1], xs[2], lamlab[1])
    else:
        if ray_on:
            L1 = 1.9
            b += r'\draw[dashed] (-1.6,0) -- (1.6,0);'
            b += ray(-L1 * u1[0], L1 * math.sin(a1), 0, 0, 'thick,gray!70!black')
            b += ray(0, 0, L1 * u2[0], -L1 * math.sin(a2), 'thick,gray!70!black')
            if angs:
                b += r'\draw (-0.75,0) arc[start angle=180,end angle=%.2f,radius=0.75];' % (180 - th1)
                b += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (-1.35 * math.cos(math.radians(th1 / 2)), 1.35 * math.sin(math.radians(th1 / 2)), angs[0])
                b += r'\draw (0.75,0) arc[start angle=0,end angle=%.2f,radius=0.75];' % (-th2)
                b += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (1.3 * math.cos(math.radians(th2 / 2)), -1.3 * math.sin(math.radians(th2 / 2)), angs[1])
        if lamlab:
            # 左區：在左上方兩條相鄰波陣面之間沿傳播方向標距離
            for side, u, lab, lam, px0 in (('L', u1, lamlab[0], lam1, -W + 0.9), ('R', u2, lamlab[1], lam2, W - 0.9)):
                if not lab:
                    continue
                # 找一條波陣面上 x = px0 附近、y 較大的點
                best = None
                for p, q, sd, kk in segs:
                    if sd != side:
                        continue
                    if min(p[0], q[0]) <= px0 <= max(p[0], q[0]) and abs(q[0] - p[0]) > 1e-6:
                        tt = (px0 - p[0]) / (q[0] - p[0])
                        y = p[1] + tt * (q[1] - p[1])
                        if 0.6 < y < H - 0.35 and (best is None or y > best[1]):
                            best = (px0, y)
                if best:
                    x, y = best
                    ex, ey = x + lam * u[0], y + lam * u[1]
                    b += (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, ex, ey))
                    b += r'\node[fill=white,inner sep=1pt,font=\footnotesize,anchor=south west] at (%.3f,%.3f) {%s};' % (max(x, ex) + 0.02, max(y, ey) - 0.05, lab)
    return b + END


def refrfigs(*a, **k):
    return {'fig_zh': refr('zh', *a, **k), 'fig_en': refr('en', *a, **k)}


# ---------------- 題目 helper ----------------
Q = []
CHECK = []


def mc(topic, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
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


STM = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
       '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
       '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}


def mcs(topic, diff, zh, en, keys, ans, why_zh, why_en, **kw):
    """判斷題：keys 為四個選項（依次 A–D），ans 為正確組合。"""
    opts = [STM[k] for k in keys]
    letter = 'ABCD'[keys.index(ans)]
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'opts_zh': [o[0] for o in opts], 'opts_en': [o[1] for o in opts], 'why_zh': why_zh, 'why_en': why_en}
    CHECK.append((d['opts_zh'], STM[ans][0], letter))
    d.update(kw)
    Q.append(d)
    return d


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def S(topic, diff, marks, lines, zh, en, az, ae, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    d.update(kw)
    Q.append(d)
    return d


VAL = []  # (計算值, 期望值) 供 _selfcheck 重算


# ===================== FIGTEST =====================
# ======================================================================
#                          腹線與節線 (pattern)
# ======================================================================
T = 'pattern'
INPH = '兩個同相波源 S$_1$ 及 S$_2$'
INPH_E = 'Two in-phase sources S$_1$ and S$_2$'

# ---- MC ----
mc(T, 1, r'兩個同相點波源在水波槽中產生穩定的干涉圖樣。腹線是由以下哪些點連成的？',
   r'Two in-phase point sources produce a steady interference pattern in a ripple tank. An antinodal line joins the points where',
   ('兩列水波總是同相到達的點', 'the two waves always arrive in phase'),
   [('兩列水波總是反相到達的點', 'the two waves always arrive in antiphase'),
    ('水面一直保持靜止的點', 'the water surface always stays at rest'),
    ('與兩個波源距離相等的點', 'the distances from the two sources are equal')], 'C',
   r'腹線上各點的程差為 $n\lambda$，兩列波總是同相到達，發生建設性干涉，水面以最大振幅振動。反相到達及水面靜止是節線的特徵。與兩波源等距只描述中央腹線，其他腹線上各點與兩波源的距離並不相等。',
   r'On an antinodal line the path difference is $n\lambda$, so the two waves always arrive in phase and interfere constructively; the water vibrates with maximum amplitude. Arriving in antiphase and staying at rest describe nodal lines. Equal distances from the sources describe only the central antinodal line; points on other antinodal lines are not equidistant from the sources.')

mc(T, 1, r'在水波槽干涉實驗中，兩個小球固定在同一條橫桿上，由同一部摩打帶動上下振動以產生兩組圓形水波。這樣安排的主要目的是甚麼？',
   r'In a ripple-tank interference experiment, two small spheres are fixed on the same bar, which is driven up and down by one motor to produce two sets of circular waves. What is the main purpose of this arrangement?',
   ('令兩個波源的頻率相同而相位差恆定', 'to make the two sources have the same frequency and a constant phase difference'),
   [('令兩列水波的波速相同', 'to make the two waves travel at the same speed'),
    ('令兩列水波的振幅較大', 'to make the amplitudes of the two waves larger'),
    ('令水波的波長較短，圖樣較清楚', 'to shorten the wavelength so that the pattern is clearer')], 'A',
   r'同一橫桿帶動的兩個小球必定以相同頻率振動，相位差保持不變，即兩者為相干波源，才可產生穩定的干涉圖樣。水波的波速由水深決定，與此安排無關；振幅大小及波長並非主要目的。',
   r'Two spheres on the same bar must vibrate at the same frequency with a constant phase difference, i.e. they are coherent sources, which is needed for a steady interference pattern. The wave speed depends on the water depth, not on this arrangement; amplitude and wavelength are not the main purpose.')

lam_e3 = 0.62
mcs(T, 1, r'圖中顯示兩個同相點波源 S$_1$ 及 S$_2$ 在某一刻產生的水波（俯視圖），實線表示波峰，虛線表示波谷。以下哪些點位於腹線上？\par (1) P \quad (2) Q \quad (3) R',
    r'The figure shows the water waves produced by two in-phase point sources S$_1$ and S$_2$ at a certain instant (top view). Solid lines represent crests and dashed lines represent troughs. Which of the points lie on antinodal lines?\par (1) P \quad (2) Q \quad (3) R',
    ['1', '13', '23', '123'], '13',
    r'P：兩個波峰相遇（S$_1$P = S$_2$P = 3$\lambda$），程差 0，在中央腹線上。Q：S$_1$ 的波谷（2.5$\lambda$）遇上 S$_2$ 的波峰（4$\lambda$），程差 1.5$\lambda$，在節線上。R：兩個波谷相遇（3.5$\lambda$ 及 1.5$\lambda$），程差 2$\lambda$，在腹線上。波谷遇波谷同樣是建設性干涉，不要以為只有波峰遇波峰才在腹線上。',
    r'P: crest meets crest (S$_1$P = S$_2$P = 3$\lambda$), path difference 0, on the central antinodal line. Q: a trough of S$_1$ (2.5$\lambda$) meets a crest of S$_2$ (4$\lambda$), path difference 1.5$\lambda$, on a nodal line. R: trough meets trough (3.5$\lambda$ and 1.5$\lambda$), path difference 2$\lambda$, on an antinodal line. Trough meeting trough is also constructive interference.',
    **crestfigs(lam=lam_e3, pts=[(3, 3, 'P', 'above'), (2.5, 4, 'Q', 'above left'), (3.5, 1.5, 'R', 'above right')]))

v_e4, f_e4 = 18.0, 12.0
lam_e4 = v_e4 / f_e4
mc(T, 1, r'%s 產生頻率為 %s Hz 的水波，波速為 %s %s。在 S$_1$S$_2$ 連線上，相鄰兩條腹線相距多少？' % (INPH, sf(f_e4, 2), sf(v_e4, 2), V),
   r'%s produce water waves of frequency %s Hz. The wave speed is %s %s. On the line S$_1$S$_2$, what is the separation between two adjacent antinodal lines?' % (INPH_E, sf(f_e4, 2), sf(v_e4, 2), V),
   '%s cm' % sf(lam_e4 / 2, 2), ['%s cm' % sf(lam_e4, 2), '%s cm' % sf(lam_e4 / 4, 3), '%s cm' % sf(2 * lam_e4, 2)], 'D',
   r'$\lambda=\dfrac{v}{f}=\dfrac{%s}{%s}=%s$ cm。沿 S$_1$S$_2$ 移動 $x$，程差改變 $2x$；程差每改變 $\lambda$ 便到下一條腹線，所以相鄰腹線相距 $\dfrac{\lambda}{2}=%s$ cm。%s cm 誤把間距當作 $\lambda$；%s cm 是腹線與相鄰節線的距離。' % (sf(v_e4, 2), sf(f_e4, 2), sf(lam_e4, 2), sf(lam_e4 / 2, 2), sf(lam_e4, 2), sf(lam_e4 / 4, 3)),
   r'$\lambda=\dfrac{v}{f}=\dfrac{%s}{%s}=%s$ cm. Moving $x$ along S$_1$S$_2$ changes the path difference by $2x$; the next antinodal line is reached when the path difference changes by $\lambda$, so adjacent antinodal lines are $\dfrac{\lambda}{2}=%s$ cm apart. %s cm takes the separation as $\lambda$; %s cm is the distance from an antinodal line to the adjacent nodal line.' % (sf(v_e4, 2), sf(f_e4, 2), sf(lam_e4, 2), sf(lam_e4 / 2, 2), sf(lam_e4, 2), sf(lam_e4 / 4, 3)))

# E5：哪一點在腹線上
pts_e5 = [('W', 20.0, 15.5), ('X', 18.0, 12.0), ('Y', 10.5, 18.0), ('Z', 9.0, 10.5)]
lam_e5 = 3.0
tab5 = '；'.join('%s：%s cm，%s cm' % (n, sf(a, 3), sf(b_, 3)) for n, a, b_ in pts_e5)
tab5e = '; '.join('%s: %s cm, %s cm' % (n, sf(a, 3), sf(b_, 3)) for n, a, b_ in pts_e5)
mc(T, 1, r'%s 產生波長為 %s cm 的水波。下表列出四點與 S$_1$ 及 S$_2$ 的距離（次序為 S$_1$、S$_2$）：\par %s。\par 哪一點位於腹線上？' % (INPH, sf(lam_e5, 2), tab5),
   r'%s produce water waves of wavelength %s cm. The distances of four points from S$_1$ and S$_2$ (in that order) are:\par %s.\par Which point lies on an antinodal line?' % (INPH_E, sf(lam_e5, 2), tab5e),
   'X', ['W', 'Y', 'Z'], 'B',
   r'程差：W 為 4.5 cm = 1.5$\lambda$；X 為 6.0 cm = 2$\lambda$；Y 為 7.5 cm = 2.5$\lambda$；Z 為 1.5 cm = 0.5$\lambda$。只有 X 的程差是波長的整數倍，位於腹線上；其餘三點都在節線上。',
   r'Path differences: W 4.5 cm = 1.5$\lambda$; X 6.0 cm = 2$\lambda$; Y 7.5 cm = 2.5$\lambda$; Z 1.5 cm = 0.5$\lambda$. Only X has a path difference that is a whole number of wavelengths, so it is on an antinodal line; the others are on nodal lines.')
VAL.append((abs(18.0 - 12.0) / lam_e5, 2.0))

# M1：節線數目
v_m1, f_m1, d_m1 = 16.0, 8.0, 7.5
lam_m1 = v_m1 / f_m1
n_nod_m1 = sum(1 for n in range(-20, 20) if abs(n + 0.5) * lam_m1 < d_m1)
n_anti_m1 = sum(1 for n in range(-20, 21) if abs(n) * lam_m1 < d_m1)
mc(T, 2, r'%s 相距 %s cm，產生頻率 %s Hz、波速 %s %s 的水波。共有多少條節線穿過 S$_1$ 與 S$_2$ 之間的連線？' % (INPH, sf(d_m1, 2), sf(f_m1, 1), sf(v_m1, 2), V),
   r'%s are %s cm apart and produce water waves of frequency %s Hz and speed %s %s. How many nodal lines cross the line joining S$_1$ and S$_2$ between the sources?' % (INPH_E, sf(d_m1, 2), sf(f_m1, 1), sf(v_m1, 2), V),
   str(n_nod_m1), [str(n_anti_m1), str(n_nod_m1 // 2), '6'], 'C',
   r'$\lambda=\dfrac{%s}{%s}=%s$ cm，$d=%s\lambda$。節線的程差為 $(n+\tfrac12)\lambda$，且必須小於 $d$：0.5$\lambda$、1.5$\lambda$、2.5$\lambda$、3.5$\lambda$，兩邊各 4 條，共 %d 條。%d 是腹線的數目；4 只計一邊；6 是漏了 3.5$\lambda$。' % (sf(v_m1, 2), sf(f_m1, 1), sf(lam_m1, 2), sf(d_m1 / lam_m1, 3), n_nod_m1, n_anti_m1),
   r'$\lambda=\dfrac{%s}{%s}=%s$ cm, $d=%s\lambda$. Nodal lines have path difference $(n+\tfrac12)\lambda$, which must be less than $d$: 0.5$\lambda$, 1.5$\lambda$, 2.5$\lambda$, 3.5$\lambda$, i.e. 4 on each side, %d in total. %d is the number of antinodal lines; 4 counts one side only; 6 misses 3.5$\lambda$.' % (sf(v_m1, 2), sf(f_m1, 1), sf(lam_m1, 2), sf(d_m1 / lam_m1, 3), n_nod_m1, n_anti_m1))
VAL.append((n_nod_m1, 8)); VAL.append((n_anti_m1, 7))

mc(T, 2, r'兩個同相點波源在水波槽中產生干涉圖樣。若把整個水波槽的水量減少，令水深均勻地變淺，而波源的頻率及距離不變，干涉圖樣會怎樣改變？',
   r'Two in-phase point sources produce an interference pattern in a ripple tank. Some water is removed so that the whole tank becomes uniformly shallower, while the frequency and the separation of the sources are unchanged. How does the interference pattern change?',
   ('腹線數目增加，相鄰腹線較接近', 'There are more antinodal lines and they are closer together.'),
   [('腹線數目減少，相鄰腹線較疏', 'There are fewer antinodal lines and they are further apart.'),
    ('腹線數目不變，但腹線上的振幅增加', 'The number of antinodal lines is unchanged but their amplitude increases.'),
    ('圖樣不變，因為波源的頻率不變', 'The pattern is unchanged because the frequency is unchanged.')], 'A',
   r'水變淺，波速減小；頻率不變，所以波長 $\lambda=\dfrac{v}{f}$ 變短。$d$ 不變而 $\lambda$ 變短，符合程差 $n\lambda<d$ 的腹線較多，相鄰腹線在 S$_1$S$_2$ 上相距 $\dfrac{\lambda}{2}$ 也較小。圖樣由波長決定，不只由頻率決定。',
   r'Shallower water means lower wave speed; with the same frequency, $\lambda=\dfrac{v}{f}$ is shorter. With $d$ unchanged and $\lambda$ shorter, more antinodal lines satisfy $n\lambda<d$, and their separation on S$_1$S$_2$, $\dfrac{\lambda}{2}$, is smaller. The pattern depends on the wavelength, not on the frequency alone.')

mcs(T, 2, r'兩個同相點波源 S$_1$ 及 S$_2$ 產生振幅相同的水波。點 X 位於一條節線上。以下哪些陳述是正確的？\par (1) X 的水面保持靜止。\par (2) S$_1$X 與 S$_2$X 之差是半個波長的奇數倍。\par (3) 若停止 S$_2$ 的振動，X 的水面會上下振動。',
    r'Two in-phase point sources S$_1$ and S$_2$ produce water waves of equal amplitude. Point X lies on a nodal line. Which of the following statements are correct?\par (1) The water surface at X stays at rest.\par (2) The difference between S$_1$X and S$_2$X is an odd number of half-wavelengths.\par (3) If S$_2$ stops vibrating, the water surface at X moves up and down.',
    ['1', '12', '23', '123'], '123',
    r'(1) 兩列振幅相同的波在 X 總是反相到達，完全抵消，水面靜止。(2) 節線的程差為 $(n+\tfrac12)\lambda$，即半波長的奇數倍。(3) 停止 S$_2$ 後只有 S$_1$ 的波到達 X，不再有抵消，X 會隨 S$_1$ 的波振動。三句都正確。',
    r'(1) Two waves of equal amplitude always arrive at X in antiphase and cancel completely, so the water stays at rest. (2) Nodal lines have path difference $(n+\tfrac12)\lambda$, an odd number of half-wavelengths. (3) With S$_2$ stopped, only the wave from S$_1$ reaches X; nothing cancels it, so X vibrates. All three are correct.')

lam_m4, a_m4, b_m4 = 1.6, 12.0, 9.6
VAL.append(((a_m4 - b_m4) / lam_m4, 1.5))
mc(T, 2, r'%s 產生波長為 %s cm 的水波。點 P 與 S$_1$ 及 S$_2$ 的距離分別為 %s cm 及 %s cm。由中央腹線向外數，P 位於哪一條線上？' % (INPH, sf(lam_m4, 2), sf(a_m4, 3), sf(b_m4, 2)),
   r'%s produce water waves of wavelength %s cm. Point P is %s cm from S$_1$ and %s cm from S$_2$. Counting outwards from the central antinodal line, on which line does P lie?' % (INPH_E, sf(lam_m4, 2), sf(a_m4, 3), sf(b_m4, 2)),
   ('第二條節線', 'the second nodal line'),
   [('第一條節線', 'the first nodal line'), ('第三條節線', 'the third nodal line'), ('第一條腹線（不計中央腹線）', 'the first antinodal line (not counting the central one)')], 'B',
   r'程差 $=%s-%s=%s$ cm $=\dfrac{%s}{%s}\lambda=1.5\lambda$。節線的程差依次為 0.5$\lambda$（第一條）、1.5$\lambda$（第二條）、2.5$\lambda$（第三條），所以 P 在第二條節線上。選「第一條」是把 1.5 的整數部分當作次序。' % (sf(a_m4, 3), sf(b_m4, 2), sf(a_m4 - b_m4, 2), sf(a_m4 - b_m4, 2), sf(lam_m4, 2)),
   r'Path difference $=%s-%s=%s$ cm $=\dfrac{%s}{%s}\lambda=1.5\lambda$. Nodal lines have path differences 0.5$\lambda$ (first), 1.5$\lambda$ (second), 2.5$\lambda$ (third), so P is on the second nodal line. Choosing "first" mistakes the whole-number part of 1.5 for the order.' % (sf(a_m4, 3), sf(b_m4, 2), sf(a_m4 - b_m4, 2), sf(a_m4 - b_m4, 2), sf(lam_m4, 2)))

dP_m5, f_m5 = 4.5, 8.0
v_m5 = dP_m5 / 3 * f_m5
mc(T, 2, r'%s 以 %s Hz 振動。點 P 位於由中央腹線向外數的第三條腹線上（不計中央腹線），P 與 S$_1$ 及 S$_2$ 的距離相差 %s cm。水波的波速是多少？' % (INPH, sf(f_m5, 1), sf(dP_m5, 2)),
   r'%s vibrate at %s Hz. Point P lies on the third antinodal line counted outwards from the central antinodal line (not counting the central one). The distances of P from S$_1$ and S$_2$ differ by %s cm. What is the wave speed?' % (INPH_E, sf(f_m5, 1), sf(dP_m5, 2)),
   '%s %s' % (sf(v_m5, 2), V), ['%s %s' % (sf(dP_m5 / 4 * f_m5, 2), V), '%s %s' % (sf(dP_m5 / 2 * f_m5, 2), V), '%s %s' % (sf(dP_m5 * f_m5, 2), V)], 'C',
   r'第三條腹線的程差為 $3\lambda$：$3\lambda=%s$ cm，$\lambda=%s$ cm，$v=f\lambda=%s\times%s=%s$ %s。%s 是把中央腹線也計算在內（$4\lambda$）；%s 是用了 $2\lambda$；%s 是以程差作波長。' % (sf(dP_m5, 2), sf(dP_m5 / 3, 2), sf(f_m5, 1), sf(dP_m5 / 3, 2), sf(v_m5, 2), V, sf(dP_m5 / 4 * f_m5, 2), sf(dP_m5 / 2 * f_m5, 2), sf(dP_m5 * f_m5, 2)),
   r'The third antinodal line has path difference $3\lambda$: $3\lambda=%s$ cm, $\lambda=%s$ cm, $v=f\lambda=%s\times%s=%s$ %s. %s counts the central line as well ($4\lambda$); %s uses $2\lambda$; %s takes the path difference as the wavelength.' % (sf(dP_m5, 2), sf(dP_m5 / 3, 2), sf(f_m5, 1), sf(dP_m5 / 3, 2), sf(v_m5, 2), V, sf(dP_m5 / 4 * f_m5, 2), sf(dP_m5 / 2 * f_m5, 2), sf(dP_m5 * f_m5, 2)))
VAL.append((v_m5, 12.0))

dP_m6, v_m6, f1_m6, f2_m6 = 3.0, 12.0, 6.0, 10.0
VAL.append((dP_m6 / (v_m6 / f1_m6), 1.5)); VAL.append((dP_m6 / (v_m6 / f2_m6), 2.5))
mc(T, 2, r'%s 產生波速為 %s %s 的水波。點 P 與兩波源的距離相差 %s cm。起初波源的頻率為 %s Hz；後來把頻率調高至 %s Hz（波速不變）。由中央腹線向外數，P 現時位於哪一條線上？' % (INPH, sf(v_m6, 2), V, sf(dP_m6, 2), sf(f1_m6, 1), sf(f2_m6, 2)),
   r'%s produce water waves travelling at %s %s. The distances of point P from the two sources differ by %s cm. The frequency of the sources is first %s Hz and is then raised to %s Hz (wave speed unchanged). Counting outwards from the central antinodal line, on which line does P now lie?' % (INPH_E, sf(v_m6, 2), V, sf(dP_m6, 2), sf(f1_m6, 1), sf(f2_m6, 2)),
   ('第三條節線', 'the third nodal line'),
   [('仍在第二條節線', 'still the second nodal line'), ('第二條腹線（不計中央腹線）', 'the second antinodal line (not counting the central one)'), ('第三條腹線（不計中央腹線）', 'the third antinodal line (not counting the central one)')], 'D',
   r'新波長 $\lambda=\dfrac{%s}{%s}=%s$ cm，程差 $=\dfrac{%s}{%s}\lambda=2.5\lambda$，所以 P 在第三條節線上（0.5、1.5、2.5$\lambda$）。原本 $\lambda=%s$ cm，程差 1.5$\lambda$，是第二條節線；頻率改變後波長變短，P 所在的線也改變了。' % (sf(v_m6, 2), sf(f2_m6, 2), sf(v_m6 / f2_m6, 2), sf(dP_m6, 2), sf(v_m6 / f2_m6, 2), sf(v_m6 / f1_m6, 2)),
   r'New wavelength $\lambda=\dfrac{%s}{%s}=%s$ cm; path difference $=\dfrac{%s}{%s}\lambda=2.5\lambda$, so P is on the third nodal line (0.5, 1.5, 2.5$\lambda$). Originally $\lambda=%s$ cm and the path difference was 1.5$\lambda$ (second nodal line); the shorter wavelength puts P on a different line.' % (sf(v_m6, 2), sf(f2_m6, 2), sf(v_m6 / f2_m6, 2), sf(dP_m6, 2), sf(v_m6 / f2_m6, 2), sf(v_m6 / f1_m6, 2)))

d_m7, lam_m7 = 6.0, 2.4
mc(T, 2, r'%s 相距 %s cm，產生波長為 %s cm 的水波。一個細小的浮標由 S$_1$S$_2$ 的中點沿 S$_1$S$_2$ 慢慢移向 S$_2$。浮標移動了多遠，才第一次到達一個水面靜止的位置？' % (INPH, sf(d_m7, 2), sf(lam_m7, 2)),
   r'%s are %s cm apart and produce water waves of wavelength %s cm. A small float is moved slowly from the midpoint of S$_1$S$_2$ along S$_1$S$_2$ towards S$_2$. How far has it moved when it first reaches a position where the water is at rest?' % (INPH_E, sf(d_m7, 2), sf(lam_m7, 2)),
   '%s cm' % sf(lam_m7 / 4, 1), ['%s cm' % sf(lam_m7 / 2, 2), '%s cm' % sf(lam_m7 / 8, 1), '%s cm' % sf(lam_m7, 2)], 'A',
   r'浮標由中點移動 $x$，與 S$_1$ 的距離增加 $x$，與 S$_2$ 的距離減少 $x$，程差為 $2x$。第一條節線：$2x=\dfrac{\lambda}{2}$，$x=\dfrac{\lambda}{4}=%s$ cm。%s cm 是把程差當作移動距離；%s cm 是 $\lambda/8$ 的計算錯誤；%s cm 是一個波長。' % (sf(lam_m7 / 4, 1), sf(lam_m7 / 2, 2), sf(lam_m7 / 8, 1), sf(lam_m7, 2)),
   r'Moving $x$ from the midpoint increases the distance from S$_1$ by $x$ and decreases that from S$_2$ by $x$, so the path difference is $2x$. First nodal line: $2x=\dfrac{\lambda}{2}$, $x=\dfrac{\lambda}{4}=%s$ cm. %s cm takes the path difference as the distance moved; %s cm is $\lambda/8$ by mistake; %s cm is one wavelength.' % (sf(lam_m7 / 4, 1), sf(lam_m7 / 2, 2), sf(lam_m7 / 8, 1), sf(lam_m7, 2)))

mc(T, 2, r'圖中顯示兩個同相點波源 S$_1$ 及 S$_2$ 在某一刻產生的水波（俯視圖），實線表示波峰，虛線表示波谷，$\lambda$ 為波長。點 X 的程差 S$_1$X $-$ S$_2$X 是多少？',
   r'The figure shows the water waves produced by two in-phase point sources S$_1$ and S$_2$ at a certain instant (top view). Solid lines represent crests and dashed lines represent troughs; $\lambda$ is the wavelength. What is the path difference S$_1$X $-$ S$_2$X?',
   r'$2.5\lambda$', [r'$2.0\lambda$', r'$1.5\lambda$', r'$6.5\lambda$'], 'A',
   r'由 S$_1$ 向外數，X 在第 5 個波谷上，S$_1$X $=4.5\lambda$；由 S$_2$ 向外數，X 在第 2 個波峰上，S$_2$X $=2\lambda$。程差 $=4.5\lambda-2\lambda=2.5\lambda$（波谷遇波峰，X 在節線上）。$2.0\lambda$ 是把波谷誤當波峰數；$6.5\lambda$ 是把兩距離相加。',
   r'Counting from S$_1$, X is on the 5th trough, so S$_1$X $=4.5\lambda$; counting from S$_2$, X is on the 2nd crest, so S$_2$X $=2\lambda$. Path difference $=4.5\lambda-2\lambda=2.5\lambda$ (a trough meets a crest; X is on a nodal line). $2.0\lambda$ counts troughs as crests; $6.5\lambda$ adds the two distances.',
   **crestfigs(lam=0.62, pts=[(4.5, 2, 'X', 'above right')]))

mcs(T, 2, r'兩個點波源 S$_1$ 及 S$_2$ 同相振動，頻率相同，但 S$_1$ 產生的水波振幅比 S$_2$ 的大。與兩波源振幅相同時比較，以下哪些陳述是正確的？\par (1) 節線上的水面不再完全靜止。\par (2) 節線的位置不變。\par (3) 腹線的數目增加。',
    r'Two point sources S$_1$ and S$_2$ vibrate in phase at the same frequency, but the waves from S$_1$ have a larger amplitude than those from S$_2$. Compared with the case of equal amplitudes, which of the following statements are correct?\par (1) The water on the nodal lines is no longer completely at rest.\par (2) The positions of the nodal lines are unchanged.\par (3) The number of antinodal lines increases.',
    ['1', '12', '13', '123'], '12',
    r'(1) 節線上兩列波反相到達，但振幅不同，不能完全抵消，水面以較小振幅振動。(2) 節線及腹線的位置只由程差與波長決定，振幅不影響位置。(3) 腹線數目由 $d$ 與 $\lambda$ 決定，不變，所以 (3) 錯。',
    r'(1) On nodal lines the waves arrive in antiphase but with unequal amplitudes, so they do not cancel completely; the water vibrates with a small amplitude. (2) The positions of the lines depend only on the path difference and the wavelength, not on the amplitude. (3) The number of antinodal lines depends on $d$ and $\lambda$, which are unchanged, so (3) is wrong.')

d_h1, f_h1 = 10.0, 10.0
vs_h1 = [18.0, 22.0, 26.0, 30.0]
def _nanti(d, lam):
    return sum(1 for n in range(-50, 51) if abs(n) * lam < d - 1e-9)
ok_h1 = [v for v in vs_h1 if _nanti(d_h1, v / f_h1) == 9]
assert ok_h1 == [22.0]
mc(T, 3, r'%s 相距 %s cm，以 %s Hz 振動。觀察到在兩波源之間共有 9 條腹線穿過 S$_1$S$_2$（包括中央腹線）。水波的波速可能是多少？' % (INPH, sf(d_h1, 3), sf(f_h1, 2)),
   r'%s are %s cm apart and vibrate at %s Hz. Exactly 9 antinodal lines (including the central one) are observed to cross S$_1$S$_2$ between the sources. What could the wave speed be?' % (INPH_E, sf(d_h1, 3), sf(f_h1, 2)),
   '22 %s' % V, ['18 %s' % V, '26 %s' % V, '30 %s' % V], 'B',
   r'9 條腹線即每邊 4 條，程差最大為 $4\lambda$，所以 $4\lambda<d$ 而 $5\lambda\ge d$：$2.0\text{ cm}\le\lambda<2.5\text{ cm}$。$v=f\lambda$，即 20 %s $\le v<$ 25 %s，只有 22 %s 符合。18 %s（$\lambda=1.8$ cm）會有 11 條；26 及 30 %s 只有 7 條。' % (V, V, V, V, V),
   r'9 antinodal lines means 4 on each side, so the largest path difference is $4\lambda$: $4\lambda<d$ but $5\lambda\ge d$, giving $2.0\text{ cm}\le\lambda<2.5\text{ cm}$. With $v=f\lambda$, 20 %s $\le v<$ 25 %s; only 22 %s fits. 18 %s ($\lambda=1.8$ cm) gives 11 lines; 26 and 30 %s give 7.' % (V, V, V, V, V))
VAL.append((_nanti(d_h1, 1.8), 11)); VAL.append((_nanti(d_h1, 2.6), 7))

dP_h2, v_h2 = 6.0, 30.0
fs_h2 = [(n + 0.5) * v_h2 / dP_h2 for n in range(0, 20) if 10 < (n + 0.5) * v_h2 / dP_h2 < 30]
VAL.append((len(fs_h2), 4))
mc(T, 3, r'%s 產生波速為 %s %s 的水波。點 P 與 S$_1$ 及 S$_2$ 的距離分別為 20.0 cm 及 14.0 cm。把波源的頻率由 10 Hz 慢慢增加至 30 Hz（波速不變），期間 P 的水面共有多少次變成靜止？' % (INPH, sf(v_h2, 2), V),
   r'%s produce water waves travelling at %s %s. Point P is 20.0 cm from S$_1$ and 14.0 cm from S$_2$. The frequency of the sources is increased slowly from 10 Hz to 30 Hz (wave speed unchanged). How many times does the water at P become still during this process?' % (INPH_E, sf(v_h2, 2), V),
   str(len(fs_h2)), ['3', '5', '8'], 'D',
   r'程差 6.0 cm。P 靜止時 $6.0=(n+\tfrac12)\lambda=(n+\tfrac12)\dfrac{v}{f}$，$f=(n+\tfrac12)\times\dfrac{30}{6.0}=(n+\tfrac12)\times5$ Hz，即 2.5、7.5、12.5、17.5、22.5、27.5、32.5 Hz……在 10 Hz 至 30 Hz 之間有 12.5、17.5、22.5、27.5 Hz，共 4 次。5 是 P 在腹線上的次數（10、15、20、25、30 Hz）。',
   r'Path difference 6.0 cm. P is still when $6.0=(n+\tfrac12)\lambda=(n+\tfrac12)\dfrac{v}{f}$, so $f=(n+\tfrac12)\times\dfrac{30}{6.0}=(n+\tfrac12)\times5$ Hz: 2.5, 7.5, 12.5, 17.5, 22.5, 27.5, 32.5 Hz, ... Between 10 Hz and 30 Hz there are 12.5, 17.5, 22.5 and 27.5 Hz, i.e. 4 times. 5 is the number of times P is on an antinodal line (10, 15, 20, 25, 30 Hz).')

n_h3 = sum(1 for n in range(-10, 11) if abs(n) < 3.0)
VAL.append((n_h3, 5))
mc(T, 3, r'兩個點波源 S$_1$ 及 S$_2$ 以相同頻率振動，但兩者<b>反相</b>。兩波源相距 $3.0\lambda$（$\lambda$ 為波長）。共有多少條節線穿過 S$_1$ 與 S$_2$ 之間的連線？'.replace('<b>', '').replace('</b>', ''),
   r'Two point sources S$_1$ and S$_2$ vibrate at the same frequency but in antiphase. They are $3.0\lambda$ apart, where $\lambda$ is the wavelength. How many nodal lines cross the line joining S$_1$ and S$_2$ between the sources?',
   str(n_h3), ['4', '6', '7'], 'B',
   r'兩波源反相時，程差為 $n\lambda$ 的點收到反相的兩列波，發生相消干涉，成為節線（中央線亦是節線）。$|n\lambda|<3.0\lambda$：$n=0,\pm1,\pm2$，共 5 條。6 是腹線的數目（程差 $(n+\tfrac12)\lambda$）；7 是把 $\pm3\lambda$ 也計入（這兩條在 S$_1$S$_2$ 的延長線上）；4 是漏了中央節線。',
   r'With antiphase sources, points with path difference $n\lambda$ receive the two waves in antiphase and interfere destructively, forming nodal lines (the central line is nodal). $|n\lambda|<3.0\lambda$ gives $n=0,\pm1,\pm2$: 5 lines. 6 is the number of antinodal lines (path difference $(n+\tfrac12)\lambda$); 7 also counts $\pm3\lambda$, which lie along the extensions of S$_1$S$_2$; 4 misses the central nodal line.')

# ---- SQ ----
sq(T, 1, r'圖中顯示兩個同相點波源 S$_1$ 及 S$_2$ 在某一刻產生的水波（俯視圖），實線表示波峰，虛線表示波谷。兩個波源產生的水波振幅相同。',
   r'The figure shows the water waves produced by two in-phase point sources S$_1$ and S$_2$ at a certain instant (top view). Solid lines represent crests and dashed lines represent troughs. The two sources produce waves of the same amplitude.',
   [P(3, 3, r'點 P、Q 及 R 分別發生建設性干涉還是相消干涉？', r'State whether constructive or destructive interference occurs at each of points P, Q and R.',
      r'P：建設性干涉（波峰遇波峰） \quad 1\\ Q：相消干涉（波峰遇波谷） \quad 1\\ R：建設性干涉（波谷遇波谷） \quad 1',
      r'P: constructive (crest meets crest) \quad 1\\ Q: destructive (crest meets trough) \quad 1\\ R: constructive (trough meets trough) \quad 1', '1+1+1'),
    P(1, 2, r'描述 Q 點水面的運動。', r'Describe the motion of the water surface at Q.',
      r'Q 點水面保持靜止（不上下振動）。 \quad 1', r'The water surface at Q stays at rest (does not move up and down). \quad 1', '1'),
    P(2, 3, r'實驗中，兩個小球固定在同一條橫桿上，由同一部摩打帶動。解釋為何要這樣安排。', r'In the experiment, the two dippers are fixed on the same bar driven by one motor. Explain why this arrangement is used.',
      r'兩個波源以相同頻率振動，相位差保持不變（同相），即為相干波源。 \quad 1\\ 這樣干涉圖樣（腹線、節線的位置）才會穩定，可以觀察。 \quad 1',
      r'The two sources vibrate at the same frequency with a constant phase difference (in phase), i.e. they are coherent. \quad 1\\ Only then is the interference pattern (positions of antinodal and nodal lines) steady and observable. \quad 1', '1+1')],
   **crestfigs(lam=0.62, pts=[(3, 3, 'P', 'above'), (2.5, 4, 'Q', 'above left'), (3.5, 2.5, 'R', 'above right')]))

lam_q6 = 2.0
sq(T, 1, r'%s 產生波長為 2.0 cm、振幅相同的水波。點 X 與 S$_1$ 及 S$_2$ 的距離分別為 14.0 cm 及 10.0 cm；點 Y 與 S$_1$ 及 S$_2$ 的距離分別為 11.0 cm 及 16.0 cm。' % INPH,
   r'%s produce water waves of wavelength 2.0 cm and equal amplitude. Point X is 14.0 cm from S$_1$ and 10.0 cm from S$_2$; point Y is 11.0 cm from S$_1$ and 16.0 cm from S$_2$.' % INPH_E,
   [P(4, 4, r'X 及 Y 分別發生哪一種干涉？寫出計算以支持答案。', r'What type of interference occurs at X and at Y? Show your calculations.',
      r'X：程差 $=14.0-10.0=4.0$ cm $=2\lambda$ \quad 1M\\ 建設性干涉 \quad 1A\\ Y：程差 $=16.0-11.0=5.0$ cm $=2.5\lambda$ \quad 1M\\ 相消干涉 \quad 1A',
      r'X: path difference $=14.0-10.0=4.0$ cm $=2\lambda$ \quad 1M\\ constructive interference \quad 1A\\ Y: path difference $=16.0-11.0=5.0$ cm $=2.5\lambda$ \quad 1M\\ destructive interference \quad 1A', '1M+1A+1M+1A'),
    P(2, 3, r'比較 X 及 Y 的水面運動。', r'Compare the motion of the water surface at X and at Y.',
      r'X 的水面以最大振幅（兩倍振幅）上下振動。 \quad 1\\ Y 的水面保持靜止。 \quad 1',
      r'The water at X moves up and down with maximum amplitude (twice the amplitude of each wave). \quad 1\\ The water at Y stays at rest. \quad 1', '1+1')])
VAL.append(((14.0 - 10.0) / lam_q6, 2.0)); VAL.append(((16.0 - 11.0) / lam_q6, 2.5))

d_q10, lam_q10 = 6.6, 1.5
na_q10, nn_q10 = _nanti(d_q10, lam_q10), sum(1 for n in range(-20, 20) if abs(n + 0.5) * lam_q10 < d_q10)
VAL.append((na_q10, 9)); VAL.append((nn_q10, 8))
sq(T, 1, r'%s 相距 %s cm，產生波長為 %s cm 的水波。' % (INPH, sf(d_q10, 2), sf(lam_q10, 2)),
   r'%s are %s cm apart and produce water waves of wavelength %s cm.' % (INPH_E, sf(d_q10, 2), sf(lam_q10, 2)),
   [P(2, 3, r'以程差寫出一點位於 (i) 腹線上及 (ii) 節線上的條件。', r'In terms of the path difference, state the condition for a point to lie (i) on an antinodal line and (ii) on a nodal line.',
      r'(i) 程差 $=n\lambda$（$n=0,1,2,\ldots$） \quad 1\\ (ii) 程差 $=(n+\tfrac12)\lambda$（$n=0,1,2,\ldots$） \quad 1',
      r'(i) path difference $=n\lambda$ ($n=0,1,2,\ldots$) \quad 1\\ (ii) path difference $=(n+\tfrac12)\lambda$ ($n=0,1,2,\ldots$) \quad 1', '1+1'),
    P(2, 3, r'在 S$_1$ 與 S$_2$ 之間，共有多少條腹線穿過 S$_1$S$_2$（包括中央腹線）？', r'How many antinodal lines (including the central one) cross S$_1$S$_2$ between the sources?',
      r'程差必須小於 %s cm：$n\lambda<%s$，$n<%s$，$n=0,\pm1,\pm2,\pm3,\pm4$ \quad 1M\\ 共 %d 條 \quad 1A' % (sf(d_q10, 2), sf(d_q10, 2), sf(d_q10 / lam_q10, 2), na_q10),
      r'The path difference must be less than %s cm: $n\lambda<%s$, $n<%s$, so $n=0,\pm1,\pm2,\pm3,\pm4$ \quad 1M\\ %d lines \quad 1A' % (sf(d_q10, 2), sf(d_q10, 2), sf(d_q10 / lam_q10, 2), na_q10), '1M+1A'),
    P(1, 2, r'在 S$_1$ 與 S$_2$ 之間，共有多少條節線穿過 S$_1$S$_2$？', r'How many nodal lines cross S$_1$S$_2$ between the sources?',
      r'%d 條（程差 0.5、1.5、2.5、3.5$\lambda$，每邊 4 條） \quad 1' % nn_q10, r'%d (path differences 0.5, 1.5, 2.5, 3.5$\lambda$, 4 on each side) \quad 1' % nn_q10, '1')])

# PSQ2：雙曲線圖，P 在第二條節線
dl_q2 = 2.5
s1_q2, s2_q2, f_q2 = 13.2, 10.2, 9.0
lam_q2 = (s1_q2 - s2_q2) / 1.5
VAL.append((lam_q2, 2.0))
lines_q2 = [(k, '') for k in (0, 1, -1, 2, -2, 0.5, -0.5, 1.5, -1.5)]
sq(T, 2, r'%s 相距 5.0 cm，以 %s Hz 振動。圖中顯示水波槽中上半部的干涉圖樣（不按比例），實線為腹線，虛線為節線。點 P 與 S$_1$ 及 S$_2$ 的距離分別為 %s cm 及 %s cm。' % (INPH, sf(f_q2, 1), sf(s1_q2, 3), sf(s2_q2, 3)),
   r'%s are 5.0 cm apart and vibrate at %s Hz. The figure shows the upper half of the interference pattern (not to scale); solid lines are antinodal lines and dashed lines are nodal lines. Point P is %s cm from S$_1$ and %s cm from S$_2$.' % (INPH_E, sf(f_q2, 1), sf(s1_q2, 3), sf(s2_q2, 3)),
   [P(1, 2, r'以波長 $\lambda$ 表示 P 的程差。', r'Express the path difference at P in terms of the wavelength $\lambda$.',
      r'P 在由中央數起第二條節線上，程差 $=1.5\lambda$ \quad 1', r'P is on the second nodal line from the centre, so the path difference $=1.5\lambda$ \quad 1', '1'),
    P(2, 3, r'求水波的波長。', r'Find the wavelength of the water waves.',
      r'$1.5\lambda=%s-%s=%s$ cm \quad 1M\\ $\lambda=%s$ cm \quad 1A' % (sf(s1_q2, 3), sf(s2_q2, 3), sf(s1_q2 - s2_q2, 2), sf(lam_q2, 2)),
      r'$1.5\lambda=%s-%s=%s$ cm \quad 1M\\ $\lambda=%s$ cm \quad 1A' % (sf(s1_q2, 3), sf(s2_q2, 3), sf(s1_q2 - s2_q2, 2), sf(lam_q2, 2)), '1M+1A'),
    P(2, 2, r'求水波的波速。', r'Find the speed of the water waves.',
      r'$v=f\lambda=%s\times%s$ \quad 1M\\ $=%s$ %s \quad 1A' % (sf(f_q2, 1), sf(lam_q2, 2), sf(f_q2 * lam_q2, 2), V),
      r'$v=f\lambda=%s\times%s$ \quad 1M\\ $=%s$ %s \quad 1A' % (sf(f_q2, 1), sf(lam_q2, 2), sf(f_q2 * lam_q2, 2), V), '1M+1A'),
    P(1, 2, r'若把波源的頻率提高（水深不變），穿過 S$_1$S$_2$ 的節線數目會怎樣改變？', r'If the frequency of the sources is increased (water depth unchanged), how does the number of nodal lines crossing S$_1$S$_2$ change?',
      r'增加（波長變短，相鄰節線較接近）。 \quad 1', r'It increases (the wavelength is shorter, so the lines are closer together). \quad 1', '1')],
   **hyperfigs(dl_q2, lines_q2, pts=[(hyper_x(dl_q2, 1.5, 2.0), 2.0, 'P', 'right')], dlab='5.0 cm'))

sq(T, 2, r'一名學生用水波槽研究兩個點波源的干涉。兩個小球固定在同一條橫桿上，由起波器帶動，在水面產生圓形水波。一盞燈放在水波槽上方，水波的影子投射在槽下的白紙上。',
   r'A student uses a ripple tank to study the interference of two point sources. Two small spheres fixed on the same bar are driven by a vibrator to produce circular waves on the water surface. A lamp is placed above the tank and the shadows of the waves are cast on a sheet of white paper below the tank.',
   [P(1, 2, r'白紙上出現明暗相間的圖樣。白紙上的亮帶對應水面上的波峰還是波谷？解釋你的答案。', r'A pattern of bright and dark bands appears on the paper. Do the bright bands correspond to the crests or the troughs of the water waves? Explain your answer.',
      r'波峰；波峰的作用像凸透鏡，把燈光會聚在白紙上，形成亮帶。 \quad 1', r'Crests; a crest acts like a convex lens and converges the light onto the paper, forming a bright band. \quad 1', '1'),
    P(2, 3, r'白紙上的圖樣不斷移動，難以量度。建議一個方法，以準確量度水波的波長。', r'The pattern on the paper keeps moving and is hard to measure. Suggest a method to measure the wavelength of the water waves accurately.',
      r'用相機拍下圖樣（或用頻閃觀測器把圖樣「凝住」），並在白紙旁放一把直尺作比例。 \quad 1\\ 量度多個（例如 10 個）連續波峰之間的總距離，再除以波長的數目。 \quad 1',
      r'Take a photograph of the pattern (or "freeze" it with a stroboscope) with a ruler beside the paper for scale. \quad 1\\ Measure the total distance across several (e.g. 10) successive crests and divide by the number of wavelengths. \quad 1', '1+1'),
    P(2, 3, r'學生把起波器的頻率提高。預測干涉圖樣中腹線的數目及相鄰腹線的距離會怎樣改變，並加以解釋。', r'The student increases the frequency of the vibrator. Predict how the number of antinodal lines and the separation between adjacent antinodal lines change. Explain your answer.',
      r'水深不變，波速不變，頻率增加令波長變短。 \quad 1\\ 腹線數目增加，相鄰腹線的距離減少。 \quad 1',
      r'The depth (and hence the wave speed) is unchanged, so a higher frequency gives a shorter wavelength. \quad 1\\ More antinodal lines, and adjacent antinodal lines are closer together. \quad 1', '1+1')])

# PSQ4：數據表 f 與 x
fq4 = [8.0, 10.0, 12.0, 15.0, 20.0]
xq4 = [1.51, 1.19, 1.00, 0.81, 0.60]
prod4 = [f * x for f, x in zip(fq4, xq4)]
avg4 = sum(prod4) / len(prod4)
v4 = 2 * avg4
x24 = avg4 / 24.0
sq(T, 2, r'在水波槽干涉實驗中，%s 的距離固定。一名學生改變波源的頻率 $f$，並量度在 S$_1$S$_2$ 上相鄰兩條節線的距離 $x$，結果如下表所示。' % INPH.replace('兩個', '兩個').replace('S$_1$ 及 S$_2$', 'S$_1$ 及 S$_2$'),
   r'In a ripple-tank interference experiment, the separation of %s is fixed. A student varies the frequency $f$ of the sources and measures the distance $x$ between two adjacent nodal lines on S$_1$S$_2$. The results are shown in the table.' % INPH_E.replace('Two in-phase', 'two in-phase'),
   [P(2, 3, r'利用數據說明 $x$ 與 $f$ 成反比。', r'Use the data to show that $x$ is inversely proportional to $f$.',
      r'計算 $fx$：%s（單位 %s） \quad 1\\ $fx$ 大致不變，所以 $x\propto\dfrac{1}{f}$。 \quad 1' % ('、'.join(sf(p, 3) for p in prod4), V),
      r'Calculate $fx$: %s (in %s) \quad 1\\ $fx$ is roughly constant, so $x\propto\dfrac{1}{f}$. \quad 1' % (', '.join(sf(p, 3) for p in prod4), V), '1+1'),
    P(2, 3, r'求水波的波速。', r'Find the speed of the water waves.',
      r'$x=\dfrac{\lambda}{2}$，所以 $v=f\lambda=2fx$ \quad 1M\\ $fx$ 平均值 $=%s$ %s，$v=2\times%s=%s$ %s（接受 23.8 至 24.4） \quad 1A' % (sf(avg4, 4), V, sf(avg4, 4), sf(v4, 3), V),
      r'$x=\dfrac{\lambda}{2}$, so $v=f\lambda=2fx$ \quad 1M\\ mean $fx=%s$ %s, $v=2\times%s=%s$ %s (accept 23.8 to 24.4) \quad 1A' % (sf(avg4, 4), V, sf(avg4, 4), sf(v4, 3), V), '1M+1A'),
    P(1, 2, r'預測頻率為 24 Hz 時 $x$ 的值。', r'Predict the value of $x$ when the frequency is 24 Hz.',
      r'$x=\dfrac{%s}{24}=%s$ cm \quad 1' % (sf(avg4, 4), sf(x24, 2)), r'$x=\dfrac{%s}{24}=%s$ cm \quad 1' % (sf(avg4, 4), sf(x24, 2)), '1')],
   **tabfig([('$f$ / Hz', [sf(f, 2) for f in fq4]), ('$x$ / cm', ['%.2f' % x for x in xq4])],
            [('$f$ / Hz', [sf(f, 2) for f in fq4]), ('$x$ / cm', ['%.2f' % x for x in xq4])], hw=1.6))
VAL.append((round(v4, 1), 24.1))

# PSQ7：只畫腹線
dl_q7 = 2.5
lam_lo, lam_hi = 5.0 / 3, 2.5
sq(T, 2, r'%s 相距 5.0 cm。圖中顯示水波槽上半部的腹線（不按比例）。' % INPH,
   r'%s are 5.0 cm apart. The figure shows the antinodal lines in the upper half of the ripple tank (not to scale).' % INPH_E,
   [P(2, 3, r'根據穿過 S$_1$S$_2$ 的腹線數目，求水波波長 $\lambda$ 的可能範圍。', r'From the number of antinodal lines crossing S$_1$S$_2$, find the possible range of the wavelength $\lambda$.',
      r'共 5 條腹線，最外的腹線程差為 $2\lambda$，故 $2\lambda<5.0$ cm 而 $3\lambda\ge5.0$ cm \quad 1M\\ $%s\text{ cm}\le\lambda<%s\text{ cm}$ \quad 1A' % (sf(lam_lo, 3), sf(lam_hi, 2)),
      r'There are 5 antinodal lines; the outermost has path difference $2\lambda$, so $2\lambda<5.0$ cm but $3\lambda\ge5.0$ cm \quad 1M\\ $%s\text{ cm}\le\lambda<%s\text{ cm}$ \quad 1A' % (sf(lam_lo, 3), sf(lam_hi, 2)), '1M+1A'),
    P(1, 2, r'量得波長為 2.0 cm，而波源以 12 Hz 振動。求波速。', r'The wavelength is measured to be 2.0 cm and the sources vibrate at 12 Hz. Find the wave speed.',
      r'$v=f\lambda=12\times2.0=24$ %s \quad 1' % V, r'$v=f\lambda=12\times2.0=24$ %s \quad 1' % V, '1'),
    P(2, 3, r'把頻率減至 8.0 Hz（波速不變）。穿過 S$_1$S$_2$ 的腹線會有多少條？解釋你的答案。', r'The frequency is reduced to 8.0 Hz (wave speed unchanged). How many antinodal lines will cross S$_1$S$_2$? Explain your answer.',
      r'新波長 $=\dfrac{24}{8.0}=3.0$ cm；$n\lambda<5.0$ cm 只有 $n=0,\pm1$ \quad 1M\\ 共 3 條 \quad 1A',
      r'New wavelength $=\dfrac{24}{8.0}=3.0$ cm; $n\lambda<5.0$ cm only for $n=0,\pm1$ \quad 1M\\ 3 lines \quad 1A', '1M+1A')],
   **hyperfigs(dl_q7, [(0, ''), (1, ''), (-1, ''), (2, ''), (-2, '')], dlab='5.0 cm', legend=False))
VAL.append((_nanti(5.0, 3.0), 3)); VAL.append((_nanti(5.0, 2.0), 5))

# PSQ9：浮標
lam_q9 = 2.4
sc = 0.2
xR = (21.0 ** 2 - 15.0 ** 2 + 10.0 ** 2) / 20.0
yR = math.sqrt(21.0 ** 2 - xR ** 2)
VAL.append(((21.0 - 15.0) / lam_q9, 2.5))
sq(T, 2, r'%s 相距 10.0 cm，產生波長為 %s cm、振幅相同的水波。一個細小的軟木塞浮在一條節線上的某點。' % (INPH, sf(lam_q9, 2)),
   r'%s are 10.0 cm apart and produce water waves of wavelength %s cm and equal amplitude. A small cork floats at a point on a nodal line.' % (INPH_E, sf(lam_q9, 2)),
   [P(2, 3, r'雖然兩列水波都經過軟木塞，軟木塞卻保持靜止。解釋原因。', r'Although both waves pass the cork, the cork stays at rest. Explain why.',
      r'在節線上，兩列波的程差為半波長的奇數倍，總是反相到達（波峰遇波谷）。 \quad 1\\ 兩列波振幅相同，互相完全抵消，合位移總是零。 \quad 1',
      r'On a nodal line the path difference is an odd number of half-wavelengths, so the waves always arrive in antiphase (crest meets trough). \quad 1\\ With equal amplitudes they cancel completely, so the resultant displacement is always zero. \quad 1', '1+1'),
    P(1, 2, r'若 S$_2$ 產生的水波振幅減小，軟木塞會怎樣？', r'If the amplitude of the waves from S$_2$ is reduced, what happens to the cork?',
      r'軟木塞以細小的振幅上下振動（不能完全抵消）。 \quad 1', r'The cork moves up and down with a small amplitude (cancellation is incomplete). \quad 1', '1'),
    P(2, 3, r'兩波源振幅回復相同。把軟木塞移到圖中的點 R。R 的水面會怎樣？寫出計算以支持答案。', r'The amplitudes are made equal again. The cork is moved to point R in the figure. What happens to the water at R? Show your calculation.',
      r'程差 $=21.0-15.0=6.0$ cm $=\dfrac{6.0}{%s}\lambda=2.5\lambda$ \quad 1M\\ R 在節線上，水面（軟木塞）保持靜止。 \quad 1A' % sf(lam_q9, 2),
      r'Path difference $=21.0-15.0=6.0$ cm $=\dfrac{6.0}{%s}\lambda=2.5\lambda$ \quad 1M\\ R is on a nodal line; the water (cork) stays at rest. \quad 1A' % sf(lam_q9, 2), '1M+1A')],
   fig=twosrc('zh', (0, 0), (10.0 * sc, 0), (xR * sc, yR * sc, 'R'), '21.0 cm', '15.0 cm', '10.0 cm'))

# PSQ5：直角三角形
v_q5, f_q5 = 16.0, 10.0
lam_q5 = v_q5 / f_q5
dP_q5 = 10.0 - 6.0
fnext = min(n * v_q5 / dP_q5 for n in range(1, 20) if n * v_q5 / dP_q5 > f_q5)
VAL.append((dP_q5 / lam_q5, 2.5)); VAL.append((fnext, 12.0))
sq(T, 3, r'%s 相距 8.0 cm，以 %s Hz 振動，水波的波速為 %s %s。點 P 在 S$_1$ 的正上方，與 S$_1$ 相距 6.0 cm，與 S$_2$ 相距 10.0 cm（俯視圖）。' % (INPH, sf(f_q5, 2), sf(v_q5, 2), V),
   r'%s are 8.0 cm apart and vibrate at %s Hz. The wave speed is %s %s. Point P is directly above S$_1$ in the top view, 6.0 cm from S$_1$ and 10.0 cm from S$_2$.' % (INPH_E, sf(f_q5, 2), sf(v_q5, 2), V),
   [P(2, 3, r'證明 P 位於一條節線上。', r'Show that P lies on a nodal line.',
      r'$\lambda=\dfrac{%s}{%s}=%s$ cm；程差 $=10.0-6.0=4.0$ cm \quad 1M\\ $=\dfrac{4.0}{%s}\lambda=2.5\lambda$，是半波長的奇數倍，所以 P 在節線上。 \quad 1A' % (sf(v_q5, 2), sf(f_q5, 2), sf(lam_q5, 2), sf(lam_q5, 2)),
      r'$\lambda=\dfrac{%s}{%s}=%s$ cm; path difference $=10.0-6.0=4.0$ cm \quad 1M\\ $=\dfrac{4.0}{%s}\lambda=2.5\lambda$, an odd number of half-wavelengths, so P is on a nodal line. \quad 1A' % (sf(v_q5, 2), sf(f_q5, 2), sf(lam_q5, 2), sf(lam_q5, 2)), '1M+1A'),
    P(1, 2, r'由中央腹線向外數，P 位於第幾條節線上？', r'Counting outwards from the central antinodal line, which nodal line is P on?',
      r'第三條節線（0.5$\lambda$、1.5$\lambda$、2.5$\lambda$） \quad 1', r'The third nodal line (0.5$\lambda$, 1.5$\lambda$, 2.5$\lambda$) \quad 1', '1'),
    P(3, 4, r'把波源的頻率由 %s Hz 慢慢增加（波速不變）。求 P 第一次位於腹線上時的頻率。' % sf(f_q5, 2), r'The frequency of the sources is slowly increased from %s Hz (wave speed unchanged). Find the frequency at which P first lies on an antinodal line.' % sf(f_q5, 2),
      r'腹線：$4.0=n\lambda=n\dfrac{v}{f}$，$f=\dfrac{n\times%s}{4.0}=4n$ Hz \quad 1M\\ 頻率增加，波長變短，程差由 $2.5\lambda$ 增至 $3\lambda$，即 $n=3$ \quad 1M\\ $f=12$ Hz \quad 1A' % sf(v_q5, 2),
      r'Antinodal: $4.0=n\lambda=n\dfrac{v}{f}$, $f=\dfrac{n\times%s}{4.0}=4n$ Hz \quad 1M\\ As $f$ increases, $\lambda$ decreases and the path difference goes from $2.5\lambda$ to $3\lambda$, i.e. $n=3$ \quad 1M\\ $f=12$ Hz \quad 1A' % sf(v_q5, 2), '1M+1M+1A')],
   fig=twosrc('zh', (0, 0), (4.0, 0), (0, 3.0, 'P'), '6.0 cm', '10.0 cm', '8.0 cm'))

sq(T, 3, r'兩個點波源 S$_1$ 及 S$_2$ 以相同頻率振動，產生波長為 2.0 cm、振幅相同的水波，但兩個波源<b>反相</b>（當 S$_1$ 產生波峰時，S$_2$ 產生波谷）。'.replace('<b>', '').replace('</b>', ''),
   r'Two point sources S$_1$ and S$_2$ vibrate at the same frequency and produce water waves of wavelength 2.0 cm and equal amplitude, but the sources are in antiphase (when S$_1$ produces a crest, S$_2$ produces a trough).',
   [P(1, 2, r'以程差寫出一點發生建設性干涉的條件。', r'State, in terms of the path difference, the condition for constructive interference at a point.',
      r'程差 $=(n+\tfrac12)\lambda$（$n=0,1,2,\ldots$） \quad 1', r'Path difference $=(n+\tfrac12)\lambda$ ($n=0,1,2,\ldots$) \quad 1', '1'),
    P(2, 3, r'S$_1$S$_2$ 的垂直平分線是腹線還是節線？解釋你的答案。', r'Is the perpendicular bisector of S$_1$S$_2$ an antinodal line or a nodal line? Explain your answer.',
      r'垂直平分線上各點程差為零，兩列波同時到達，但兩波源反相，所以波峰與波谷相遇。 \quad 1\\ 發生相消干涉，是節線。 \quad 1',
      r'Points on the bisector have zero path difference, so the waves arrive together, but since the sources are in antiphase, a crest meets a trough. \quad 1\\ Destructive interference occurs; it is a nodal line. \quad 1', '1+1'),
    P(2, 3, r'點 P 與 S$_1$ 及 S$_2$ 的距離分別為 9.0 cm 及 6.0 cm。P 發生哪一種干涉？', r'Point P is 9.0 cm from S$_1$ and 6.0 cm from S$_2$. What type of interference occurs at P?',
      r'程差 $=3.0$ cm $=1.5\lambda=(1+\tfrac12)\lambda$ \quad 1M\\ 建設性干涉 \quad 1A', r'Path difference $=3.0$ cm $=1.5\lambda=(1+\tfrac12)\lambda$ \quad 1M\\ constructive interference \quad 1A', '1M+1A'),
    P(1, 2, r'若兩個波源改為同相振動，P 會發生哪一種干涉？', r'If the two sources vibrate in phase instead, what type of interference occurs at P?',
      r'相消干涉 \quad 1', r'Destructive interference \quad 1', '1')])

# ---- S ----
v1, f1 = 20.0, 8.0
l1 = v1 / f1; dp1 = 17.5 - 10.0
VAL.append((dp1 / l1, 3.0))
S(T, 1, 2, 3, r'%s 以 %s Hz 振動，水波的波速為 %s %s。點 P 與 S$_1$ 及 S$_2$ 的距離分別為 17.5 cm 及 10.0 cm。P 發生哪一種干涉？' % (INPH, sf(f1, 1), sf(v1, 2), V),
  r'%s vibrate at %s Hz and the wave speed is %s %s. Point P is 17.5 cm from S$_1$ and 10.0 cm from S$_2$. What type of interference occurs at P?' % (INPH_E, sf(f1, 1), sf(v1, 2), V),
  r'$\lambda=\dfrac{%s}{%s}=%s$ cm；程差 $=17.5-10.0=7.5$ cm $=3\lambda$ \quad 1M\\ 建設性干涉 \quad 1A' % (sf(v1, 2), sf(f1, 1), sf(l1, 2)),
  r'$\lambda=\dfrac{%s}{%s}=%s$ cm; path difference $=17.5-10.0=7.5$ cm $=3\lambda$ \quad 1M\\ constructive interference \quad 1A' % (sf(v1, 2), sf(f1, 1), sf(l1, 2)))

x2, f2 = 0.85, 16.0
S(T, 1, 2, 3, r'在水波槽中，兩個同相點波源以 %s Hz 振動。在兩波源的連線上，相鄰兩條節線相距 %s cm。求水波的波速。' % (sf(f2, 2), sf(x2, 2)),
  r'In a ripple tank, two in-phase point sources vibrate at %s Hz. On the line joining the sources, adjacent nodal lines are %s cm apart. Find the speed of the water waves.' % (sf(f2, 2), sf(x2, 2)),
  r'$\lambda=2\times%s=%s$ cm \quad 1M\\ $v=f\lambda=%s\times%s=%s$ %s \quad 1A' % (sf(x2, 2), sf(2 * x2, 2), sf(f2, 2), sf(2 * x2, 2), sf(f2 * 2 * x2, 2), V),
  r'$\lambda=2\times%s=%s$ cm \quad 1M\\ $v=f\lambda=%s\times%s=%s$ %s \quad 1A' % (sf(x2, 2), sf(2 * x2, 2), sf(f2, 2), sf(2 * x2, 2), sf(f2 * 2 * x2, 2), V))

a3, b3, v3 = 15.4, 10.5, 21.0
l3 = (a3 - b3) / 3.5; f3 = v3 / l3
VAL.append((f3, 15.0))
S(T, 2, 3, 4, r'%s 產生波速為 %s %s 的水波。點 P 與 S$_1$ 及 S$_2$ 的距離分別為 %s cm 及 %s cm。由中央腹線向外數，P 位於第四條節線上。求波源的頻率。' % (INPH, sf(v3, 2), V, sf(a3, 3), sf(b3, 3)),
  r'%s produce water waves travelling at %s %s. Point P is %s cm from S$_1$ and %s cm from S$_2$. Counting outwards from the central antinodal line, P lies on the fourth nodal line. Find the frequency of the sources.' % (INPH_E, sf(v3, 2), V, sf(a3, 3), sf(b3, 3)),
  r'第四條節線：程差 $=3.5\lambda$ \quad 1M\\ $3.5\lambda=%s-%s=%s$ cm，$\lambda=%s$ cm \quad 1M\\ $f=\dfrac{v}{\lambda}=\dfrac{%s}{%s}=%s$ Hz \quad 1A' % (sf(a3, 3), sf(b3, 3), sf(a3 - b3, 2), sf(l3, 2), sf(v3, 2), sf(l3, 2), sf(f3, 2)),
  r'Fourth nodal line: path difference $=3.5\lambda$ \quad 1M\\ $3.5\lambda=%s-%s=%s$ cm, $\lambda=%s$ cm \quad 1M\\ $f=\dfrac{v}{\lambda}=\dfrac{%s}{%s}=%s$ Hz \quad 1A' % (sf(a3, 3), sf(b3, 3), sf(a3 - b3, 2), sf(l3, 2), sf(v3, 2), sf(l3, 2), sf(f3, 2)))

d4, v4s, f4s = 9.0, 24.0, 12.0
l4 = v4s / f4s; n4 = _nanti(d4, l4)
VAL.append((n4, 9))
S(T, 2, 3, 4, r'%s 相距 %s cm，以 %s Hz 振動，水波的波速為 %s %s。在兩波源之間，共有多少條腹線穿過 S$_1$S$_2$（包括中央腹線）？' % (INPH, sf(d4, 2), sf(f4s, 2), sf(v4s, 2), V),
  r'%s are %s cm apart and vibrate at %s Hz. The wave speed is %s %s. How many antinodal lines (including the central one) cross S$_1$S$_2$ between the sources?' % (INPH_E, sf(d4, 2), sf(f4s, 2), sf(v4s, 2), V),
  r'$\lambda=\dfrac{%s}{%s}=%s$ cm \quad 1M\\ 腹線程差 $n\lambda<%s$ cm，$n<%s$，$n=0,\pm1,\ldots,\pm4$ \quad 1M\\ 共 %d 條 \quad 1A' % (sf(v4s, 2), sf(f4s, 2), sf(l4, 2), sf(d4, 2), sf(d4 / l4, 2), n4),
  r'$\lambda=\dfrac{%s}{%s}=%s$ cm \quad 1M\\ antinodal lines need $n\lambda<%s$ cm, $n<%s$, so $n=0,\pm1,\ldots,\pm4$ \quad 1M\\ %d lines \quad 1A' % (sf(v4s, 2), sf(f4s, 2), sf(l4, 2), sf(d4, 2), sf(d4 / l4, 2), n4))

x5, f5 = 2.1, 10.0
l5 = 2 * x5 / 2.5; v5 = f5 * l5
VAL.append((round(v5, 1), 16.8))
S(T, 2, 3, 4, r'%s 以 %s Hz 振動。一個浮標由 S$_1$S$_2$ 的中點沿 S$_1$S$_2$ 移向 S$_1$，移動了 %s cm 時，剛好第三次到達水面靜止的位置。求水波的波速。' % (INPH, sf(f5, 2), sf(x5, 2)),
  r'%s vibrate at %s Hz. A float is moved from the midpoint of S$_1$S$_2$ along S$_1$S$_2$ towards S$_1$. After moving %s cm, it reaches a position where the water is still for the third time. Find the speed of the water waves.' % (INPH_E, sf(f5, 2), sf(x5, 2)),
  r'移動 $x$ 時程差 $=2x=2\times%s=%s$ cm \quad 1M\\ 第三條節線：$2.5\lambda=%s$ cm，$\lambda=%s$ cm \quad 1M\\ $v=f\lambda=%s\times%s=%s$ %s \quad 1A' % (sf(x5, 2), sf(2 * x5, 2), sf(2 * x5, 2), sf(l5, 3), sf(f5, 2), sf(l5, 3), sf(v5, 3), V),
  r'After moving $x$, path difference $=2x=2\times%s=%s$ cm \quad 1M\\ Third nodal line: $2.5\lambda=%s$ cm, $\lambda=%s$ cm \quad 1M\\ $v=f\lambda=%s\times%s=%s$ %s \quad 1A' % (sf(x5, 2), sf(2 * x5, 2), sf(2 * x5, 2), sf(l5, 3), sf(f5, 2), sf(l5, 3), sf(v5, 3), V))

dp6, v6 = 5.4, 27.0
l6 = dp6 / 1.5; f6 = v6 / l6
VAL.append((f6, 7.5))
S(T, 2, 2, 3, r'%s 產生波速為 %s %s 的水波。點 P 與兩波源的距離相差 %s cm，且 P 位於由中央腹線向外數的第二條節線上。求波源的頻率。' % (INPH, sf(v6, 2), V, sf(dp6, 2)),
  r'%s produce water waves travelling at %s %s. The distances of point P from the two sources differ by %s cm, and P lies on the second nodal line counted outwards from the central antinodal line. Find the frequency of the sources.' % (INPH_E, sf(v6, 2), V, sf(dp6, 2)),
  r'$1.5\lambda=%s$ cm，$\lambda=%s$ cm \quad 1M\\ $f=\dfrac{%s}{%s}=%s$ Hz \quad 1A' % (sf(dp6, 2), sf(l6, 2), sf(v6, 2), sf(l6, 2), sf(f6, 2)),
  r'$1.5\lambda=%s$ cm, $\lambda=%s$ cm \quad 1M\\ $f=\dfrac{%s}{%s}=%s$ Hz \quad 1A' % (sf(dp6, 2), sf(l6, 2), sf(v6, 2), sf(l6, 2), sf(f6, 2)))

dp7, v7 = 7.5, 30.0
fl7 = sorted((n + 0.5) * v7 / dp7 for n in range(0, 5))[:2]
VAL.append((fl7[0], 2.0)); VAL.append((fl7[1], 6.0)); VAL.append((dp7 / 1.5, 5.0))
S(T, 3, 3, 4, r'%s 產生波速為 %s %s 的水波。點 P 與兩波源的距離相差 %s cm。求使 P 的水面保持靜止的兩個最低頻率。' % (INPH, sf(v7, 2), V, sf(dp7, 2)),
  r'%s produce water waves travelling at %s %s. The distances of point P from the two sources differ by %s cm. Find the two lowest frequencies at which the water at P stays at rest.' % (INPH_E, sf(v7, 2), V, sf(dp7, 2)),
  r'P 靜止：$%s=(n+\tfrac12)\lambda$，$\lambda=\dfrac{%s}{n+\frac12}$ \quad 1M\\ 最低頻率對應最長波長：$\lambda=%s$ cm 及 $%s$ cm \quad 1M\\ $f=\dfrac{%s}{\lambda}=%s$ Hz 及 %s Hz \quad 1A' % (sf(dp7, 2), sf(dp7, 2), sf(dp7 / 0.5, 2), sf(dp7 / 1.5, 2), sf(v7, 2), sf(fl7[0], 2), sf(fl7[1], 2)),
  r'P at rest: $%s=(n+\tfrac12)\lambda$, $\lambda=\dfrac{%s}{n+\frac12}$ \quad 1M\\ Lowest frequencies correspond to the longest wavelengths: $\lambda=%s$ cm and $%s$ cm \quad 1M\\ $f=\dfrac{%s}{\lambda}=%s$ Hz and %s Hz \quad 1A' % (sf(dp7, 2), sf(dp7, 2), sf(dp7 / 0.5, 2), sf(dp7 / 1.5, 2), sf(v7, 2), sf(fl7[0], 2), sf(fl7[1], 2)))

# ======================================================================
#                      駐波的形成與計算 (standing)
# ======================================================================
T = 'standing'
FIX = '一條兩端固定的弦'
FIX_E = 'A string fixed at both ends'

# ---- MC ----
dn1, f_s1 = 0.35, 40.0
v_s1 = 2 * dn1 * f_s1
mc(T, 1, r'一條弦上形成駐波，振動器的頻率為 %s Hz。相鄰兩個波節相距 %s m。弦上波的速率是多少？' % (sf(f_s1, 2), sf(dn1, 2)),
   r'A stationary wave is formed on a string by a vibrator of frequency %s Hz. Adjacent nodes are %s m apart. What is the speed of the waves on the string?' % (sf(f_s1, 2), sf(dn1, 2)),
   '%s %s' % (sf(v_s1, 2), VM), ['%s %s' % (sf(dn1 * f_s1, 2), VM), '%s %s' % (sf(4 * dn1 * f_s1, 2), VM), '%s %s' % (sf(dn1 / 2 * f_s1, 2), VM)], 'A',
   r'相鄰波節相距 $\dfrac{\lambda}{2}$，$\lambda=2\times%s=%s$ m，$v=f\lambda=%s\times%s=%s$ %s。%s %s 是把波節距離當作波長；%s %s 是把它當作 $\dfrac{\lambda}{4}$。' % (sf(dn1, 2), sf(2 * dn1, 2), sf(f_s1, 2), sf(2 * dn1, 2), sf(v_s1, 2), VM, sf(dn1 * f_s1, 2), VM, sf(4 * dn1 * f_s1, 2), VM),
   r'Adjacent nodes are $\dfrac{\lambda}{2}$ apart, so $\lambda=2\times%s=%s$ m and $v=f\lambda=%s\times%s=%s$ %s. %s %s takes the node separation as $\lambda$; %s %s takes it as $\dfrac{\lambda}{4}$.' % (sf(dn1, 2), sf(2 * dn1, 2), sf(f_s1, 2), sf(2 * dn1, 2), sf(v_s1, 2), VM, sf(dn1 * f_s1, 2), VM, sf(4 * dn1 * f_s1, 2), VM))
VAL.append((v_s1, 28.0))

mc(T, 1, r'圖中顯示%s上形成的駐波，實線及虛線表示弦振動的兩個極端位置。弦上共有多少個波節（包括兩端）？' % FIX,
   r'The figure shows a stationary wave formed on %s; the solid and dashed lines show the two extreme positions of the string. How many nodes are there on the string, including the two ends?' % FIX_E.lower().replace('a string', 'a string'),
   '6', ['4', '5', '10'], 'C',
   r'弦上有 5 圈（5 段），每兩段之間有一個波節，再加上兩端，共 $5+1=6$ 個波節。5 是波腹的數目；4 是沒有計兩端；10 是把每圈兩邊的曲線分開計算。',
   r'There are 5 loops (segments). There is a node between neighbouring loops plus one at each end: $5+1=6$ nodes. 5 is the number of antinodes; 4 omits the ends; 10 counts the upper and lower curves separately.',
   **swfigs(5, left='fixed', right='fixed', A=0.5))

L_s3, n_s3 = 2.0, 5
mc(T, 1, r'圖中顯示一條弦上的駐波。振動器與滑輪頂部相距 %s m。弦上波的波長是多少？' % sf(L_s3, 2),
   r'The figure shows a stationary wave on a string. The vibrator is %s m from the top of the pulley. What is the wavelength of the waves on the string?' % sf(L_s3, 2),
   '%s m' % sf(2 * L_s3 / n_s3, 2), ['%s m' % sf(L_s3 / n_s3, 2), '%s m' % sf(L_s3, 2), '%s m' % sf(2 * L_s3, 2)], 'A',
   r'圖中有 %d 圈，每圈長 $\dfrac{\lambda}{2}$：$%d\times\dfrac{\lambda}{2}=%s$ m，$\lambda=%s$ m。%s m 是把一圈當作一個波長；%s m 是把弦長當作波長。' % (n_s3, n_s3, sf(L_s3, 2), sf(2 * L_s3 / n_s3, 2), sf(L_s3 / n_s3, 2), sf(L_s3, 2)),
   r'There are %d loops, each $\dfrac{\lambda}{2}$ long: $%d\times\dfrac{\lambda}{2}=%s$ m, so $\lambda=%s$ m. %s m takes one loop as a wavelength; %s m takes the whole string as a wavelength.' % (n_s3, n_s3, sf(L_s3, 2), sf(2 * L_s3 / n_s3, 2), sf(L_s3 / n_s3, 2), sf(L_s3, 2)),
   **swfigs(n_s3, dimlab='%s m' % sf(L_s3, 2)))

mc(T, 1, r'一條弦上形成駐波。對於弦上所有正在振動的粒子（不包括波節），以下哪一個物理量都相同？',
   r'A stationary wave is formed on a string. For all the vibrating particles on the string (excluding the nodes), which of the following quantities is the same?',
   ('振動頻率', 'frequency of vibration'),
   [('振幅', 'amplitude'), ('相位', 'phase'), ('最高速率', 'maximum speed')], 'D',
   r'所有粒子都以振動器的頻率振動。振幅由波節的零增至波腹的最大值，各點不同；相鄰兩段的粒子反相，相位不全相同；振幅不同，最高速率亦不同。',
   r'All particles vibrate at the frequency of the vibrator. The amplitude varies from zero at nodes to a maximum at antinodes; particles in adjacent segments are in antiphase, so the phase is not all the same; with different amplitudes, the maximum speeds differ too.')

f1_s5 = 15.0
mc(T, 1, r'%s能形成駐波的最低頻率為 %s Hz。要在弦上形成 4 圈的駐波，振動器的頻率應是多少？' % (FIX, sf(f1_s5, 2)),
   r'The lowest frequency that can produce a stationary wave on %s is %s Hz. What frequency should the vibrator have to produce a stationary wave with 4 loops?' % (FIX_E.lower(), sf(f1_s5, 2)),
   '%s Hz' % sf(4 * f1_s5, 2), ['%s Hz' % sf(3 * f1_s5, 2), '%s Hz' % sf(f1_s5 / 4, 3), '%s Hz' % sf(5 * f1_s5, 2)], 'D',
   r'最低頻率時弦上有 1 圈；頻率與圈數成正比，$f_n=nf_1$。4 圈：$4\times%s=%s$ Hz。%s Hz 是 3 圈的頻率；%s Hz 是 5 圈的頻率；%s Hz 是誤把頻率除以 4。' % (sf(f1_s5, 2), sf(4 * f1_s5, 2), sf(3 * f1_s5, 2), sf(5 * f1_s5, 2), sf(f1_s5 / 4, 3)),
   r'At the lowest frequency there is 1 loop; the frequency is proportional to the number of loops, $f_n=nf_1$. For 4 loops: $4\times%s=%s$ Hz. %s Hz is the frequency for 3 loops; %s Hz is for 5 loops; %s Hz wrongly divides by 4.' % (sf(f1_s5, 2), sf(4 * f1_s5, 2), sf(3 * f1_s5, 2), sf(5 * f1_s5, 2), sf(f1_s5 / 4, 3)))

A_m1 = 1.5
mc(T, 2, r'兩列相同的行進波沿一條長繩向相反方向傳播，每列波的振幅都是 %s cm，在繩上形成駐波。一個波腹粒子最高位置與最低位置的距離是多少？' % sf(A_m1, 2),
   r'Two identical travelling waves, each of amplitude %s cm, travel in opposite directions along a long rope and form a stationary wave. What is the distance between the highest and lowest positions of a particle at an antinode?' % sf(A_m1, 2),
   '%s cm' % sf(4 * A_m1, 2), ['%s cm' % sf(A_m1, 2), '%s cm' % sf(2 * A_m1, 2), '%s cm' % sf(8 * A_m1, 2)], 'D',
   r'波腹處兩列波同相疊加，振幅 $=2\times%s=%s$ cm。最高位置與最低位置相距兩倍振幅：$2\times%s=%s$ cm。%s cm 只是波腹的振幅。' % (sf(A_m1, 2), sf(2 * A_m1, 2), sf(2 * A_m1, 2), sf(4 * A_m1, 2), sf(2 * A_m1, 2)),
   r'At an antinode the two waves add in phase: amplitude $=2\times%s=%s$ cm. The highest and lowest positions are two amplitudes apart: $2\times%s=%s$ cm. %s cm is just the antinode amplitude.' % (sf(A_m1, 2), sf(2 * A_m1, 2), sf(2 * A_m1, 2), sf(4 * A_m1, 2), sf(2 * A_m1, 2)))

fa, fb = 84.0, 105.0
f1m2 = fb - fa
VAL.append((fa / f1m2, 4))
mc(T, 2, r'%s上，振動器的頻率由低慢慢增加，發現在 %s Hz 及 %s Hz 時出現兩個相連的駐波（兩者之間沒有其他駐波）。在 %s Hz 時弦上有多少圈？' % (FIX, sf(fa, 2), sf(fb, 3), sf(fa, 2)),
   r'The frequency of the vibrator connected to %s is slowly increased. Two consecutive stationary waves appear at %s Hz and %s Hz (with none in between). How many loops are there on the string at %s Hz?' % (FIX_E.lower(), sf(fa, 2), sf(fb, 3), sf(fa, 2)),
   '4', ['3', '5', '6'], 'B',
   r'相連駐波的頻率相差基頻：$f_1=%s-%s=%s$ Hz。$%s=n\times%s$，$n=4$。5 是 %s Hz 時的圈數；3 及 6 分別是 63 Hz 及 126 Hz 時的圈數。' % (sf(fb, 3), sf(fa, 2), sf(f1m2, 2), sf(fa, 2), sf(f1m2, 2), sf(fb, 3)),
   r'Consecutive stationary-wave frequencies differ by the fundamental: $f_1=%s-%s=%s$ Hz. $%s=n\times%s$ gives $n=4$. 5 is the number of loops at %s Hz; 3 and 6 correspond to 63 Hz and 126 Hz.' % (sf(fb, 3), sf(fa, 2), sf(f1m2, 2), sf(fa, 2), sf(f1m2, 2), sf(fb, 3)))

v0m3, v1m3, nm3 = 24.0, 36.0, 6
n_new_m3 = nm3 * v0m3 / v1m3
VAL.append((n_new_m3, 4))
mc(T, 2, r'%s以固定頻率振動，形成 %d 圈的駐波，弦上波速為 %s %s。改變弦的張力，令波速變為 %s %s（頻率不變），弦上再次形成駐波。弦上現在有多少圈？' % (FIX, nm3, sf(v0m3, 2), VM, sf(v1m3, 2), VM),
   r'%s vibrates at a fixed frequency and forms a stationary wave with %d loops; the wave speed is %s %s. The tension is changed so that the wave speed becomes %s %s (frequency unchanged), and a stationary wave forms again. How many loops are there now?' % (FIX_E, nm3, sf(v0m3, 2), VM, sf(v1m3, 2), VM),
   '4', ['3', '6', '9'], 'A',
   r'頻率不變，波長與波速成正比，$\lambda$ 變為原來的 $\dfrac{%s}{%s}=1.5$ 倍。弦長不變，圈數 $=\dfrac{2L}{\lambda}$ 變為 $\dfrac{%d}{1.5}=4$。9 是誤把圈數乘以 1.5。' % (sf(v1m3, 2), sf(v0m3, 2), nm3),
   r'With the frequency fixed, the wavelength is proportional to the speed, so $\lambda$ becomes $\dfrac{%s}{%s}=1.5$ times. The string length is unchanged, so the number of loops $=\dfrac{2L}{\lambda}$ becomes $\dfrac{%d}{1.5}=4$. 9 wrongly multiplies by 1.5.' % (sf(v1m3, 2), sf(v0m3, 2), nm3))

L0m4, L1m4 = 1.20, 0.90
lam_m4s = 2 * L0m4 / 4
VAL.append((L1m4 / (lam_m4s / 2), 3))
mc(T, 2, r'一條弦由振動器伸延至一個滑輪，兩者相距 %s m，振動器以固定頻率振動時弦上形成 4 圈的駐波。把滑輪移近振動器，令兩者相距 %s m，而弦上波速不變。弦上會形成多少圈的駐波？' % (sf(L0m4, 3), sf(L1m4, 2)),
   r'A string runs from a vibrator to a pulley %s m away. At a fixed frequency, a stationary wave with 4 loops is formed. The pulley is moved towards the vibrator so that they are %s m apart, and the wave speed on the string is unchanged. How many loops will the stationary wave have?' % (sf(L0m4, 3), sf(L1m4, 2)),
   '3', ['2', '4', '5'], 'B',
   r'頻率及波速不變，所以波長不變：$\lambda=\dfrac{2\times%s}{4}=%s$ m，每圈長 %s m。新長度 %s m 可容納 $\dfrac{%s}{%s}=3$ 圈。選 4 是以為圈數不變；選 5 是以為長度變短圈數增加。' % (sf(L0m4, 3), sf(lam_m4s, 2), sf(lam_m4s / 2, 2), sf(L1m4, 2), sf(L1m4, 2), sf(lam_m4s / 2, 2)),
   r'The frequency and speed are unchanged, so the wavelength is unchanged: $\lambda=\dfrac{2\times%s}{4}=%s$ m, each loop %s m long. The new length %s m holds $\dfrac{%s}{%s}=3$ loops. 4 assumes the number of loops stays the same; 5 assumes a shorter string gives more loops.' % (sf(L0m4, 3), sf(lam_m4s, 2), sf(lam_m4s / 2, 2), sf(L1m4, 2), sf(L1m4, 2), sf(lam_m4s / 2, 2)))

d14, f_m5s = 1.5, 30.0
lam_m5s = 2 * d14 / 3
VAL.append((lam_m5s * f_m5s, 30.0))
mc(T, 2, r'一條繩上形成駐波，振動器的頻率為 %s Hz。由一端數起，第 1 個波腹與第 4 個波腹相距 %s m。繩上波的速率是多少？' % (sf(f_m5s, 2), sf(d14, 2)),
   r'A stationary wave is formed on a rope by a vibrator of frequency %s Hz. Counting from one end, the 1st and the 4th antinodes are %s m apart. What is the speed of the waves on the rope?' % (sf(f_m5s, 2), sf(d14, 2)),
   '%s %s' % (sf(lam_m5s * f_m5s, 2), VM), ['%s %s' % (sf(2 * d14 / 4 * f_m5s, 3), VM), '%s %s' % (sf(d14 / 3 * f_m5s, 2), VM), '%s %s' % (sf(2 * lam_m5s * f_m5s, 2), VM)], 'C',
   r'第 1 至第 4 個波腹之間有 3 個間隔，每個 $\dfrac{\lambda}{2}$：$3\times\dfrac{\lambda}{2}=%s$ m，$\lambda=%s$ m，$v=%s\times%s=%s$ %s。%s %s 誤以為有 4 個間隔；%s %s 把一個間隔當作 $\lambda$。' % (sf(d14, 2), sf(lam_m5s, 2), sf(f_m5s, 2), sf(lam_m5s, 2), sf(lam_m5s * f_m5s, 2), VM, sf(2 * d14 / 4 * f_m5s, 3), VM, sf(d14 / 3 * f_m5s, 2), VM),
   r'From the 1st to the 4th antinode there are 3 gaps of $\dfrac{\lambda}{2}$: $3\times\dfrac{\lambda}{2}=%s$ m, $\lambda=%s$ m, $v=%s\times%s=%s$ %s. %s %s assumes 4 gaps; %s %s takes one gap as $\lambda$.' % (sf(d14, 2), sf(lam_m5s, 2), sf(f_m5s, 2), sf(lam_m5s, 2), sf(lam_m5s * f_m5s, 2), VM, sf(2 * d14 / 4 * f_m5s, 3), VM, sf(d14 / 3 * f_m5s, 2), VM))

v_m6s, f_m6s = 48.0, 120.0
lam_m6s = v_m6s / f_m6s
mc(T, 2, r'一條弦上形成駐波，弦上波速為 %s %s，振動器頻率為 %s Hz。某波節與離它第三近的波腹（在同一方向）相距多少？' % (sf(v_m6s, 2), VM, sf(f_m6s, 3)),
   r'A stationary wave is formed on a string; the wave speed is %s %s and the vibrator frequency is %s Hz. How far is a node from the third nearest antinode on the same side of it?' % (sf(v_m6s, 2), VM, sf(f_m6s, 3)),
   '%s m' % sf(5 * lam_m6s / 4, 2), ['%s m' % sf(3 * lam_m6s / 4, 2), '%s m' % sf(lam_m6s, 2), '%s m' % sf(3 * lam_m6s / 2, 2)], 'D',
   r'$\lambda=\dfrac{%s}{%s}=%s$ m。由波節起計，波腹位於 $\dfrac{\lambda}{4}$、$\dfrac{3\lambda}{4}$、$\dfrac{5\lambda}{4}$……第三個波腹距離 $\dfrac{5\lambda}{4}=%s$ m。%s m 是第二個波腹；%s m 是誤以為每個波腹相距 $\dfrac{\lambda}{2}$ 而由 $\dfrac{\lambda}{2}$ 開始計。' % (sf(v_m6s, 2), sf(f_m6s, 3), sf(lam_m6s, 2), sf(5 * lam_m6s / 4, 2), sf(3 * lam_m6s / 4, 2), sf(3 * lam_m6s / 2, 2)),
   r'$\lambda=\dfrac{%s}{%s}=%s$ m. From a node, antinodes are at $\dfrac{\lambda}{4}$, $\dfrac{3\lambda}{4}$, $\dfrac{5\lambda}{4}$, ... The third is $\dfrac{5\lambda}{4}=%s$ m away. %s m is the second antinode; %s m wrongly starts from $\dfrac{\lambda}{2}$ in steps of $\dfrac{\lambda}{2}$.' % (sf(v_m6s, 2), sf(f_m6s, 3), sf(lam_m6s, 2), sf(5 * lam_m6s / 4, 2), sf(3 * lam_m6s / 4, 2), sf(3 * lam_m6s / 2, 2)))
VAL.append((5 * lam_m6s / 4, 0.5))

mcs(T, 2, r'%s長 2.4 m，振動器以 60 Hz 振動時弦上形成 4 圈的駐波。以下哪些陳述是正確的？\par (1) 弦上波的波長為 1.2 m。\par (2) 波腹的粒子以 120 Hz 振動。\par (3) 振動器頻率增加後，下一個能形成駐波的頻率是 75 Hz。' % FIX,
    r'%s is 2.4 m long. When the vibrator vibrates at 60 Hz, a stationary wave with 4 loops is formed. Which of the following statements are correct?\par (1) The wavelength of the waves on the string is 1.2 m.\par (2) Particles at the antinodes vibrate at 120 Hz.\par (3) If the frequency is increased, the next frequency that gives a stationary wave is 75 Hz.' % FIX_E,
    ['1', '13', '23', '123'], '13',
    r'(1) $\lambda=\dfrac{2\times2.4}{4}=1.2$ m，正確。(2) 所有粒子都以振動器的頻率 60 Hz 振動，錯誤。(3) 基頻 $=\dfrac{60}{4}=15$ Hz，下一個駐波（5 圈）在 $5\times15=75$ Hz，正確。',
    r'(1) $\lambda=\dfrac{2\times2.4}{4}=1.2$ m, correct. (2) All particles vibrate at the vibrator frequency, 60 Hz, so it is wrong. (3) Fundamental $=\dfrac{60}{4}=15$ Hz; the next stationary wave (5 loops) is at $5\times15=75$ Hz, correct.')
VAL.append((2 * 2.4 / 4, 1.2))

mc(T, 2, r'%s上形成 3 圈的駐波。把振動器的頻率加倍，弦上波速不變。弦上會形成多少圈的駐波？' % FIX,
   r'A stationary wave with 3 loops is formed on %s. The vibrator frequency is doubled while the wave speed on the string is unchanged. How many loops will the stationary wave have?' % FIX_E.lower(),
   '6', ['3', '5', '9'], 'C',
   r'波速不變，頻率加倍令波長減半，每圈長度 $\dfrac{\lambda}{2}$ 亦減半，同一條弦可容納兩倍圈數：$2\times3=6$。選 3 是以為圈數與頻率無關；9 是 $3^2$。',
   r'With the speed unchanged, doubling the frequency halves the wavelength, so each loop ($\dfrac{\lambda}{2}$) is half as long and the string holds twice as many loops: $2\times3=6$. 3 assumes the number of loops does not depend on the frequency; 9 is $3^2$.')

slope_m9, L_m9 = 18.0, 1.5
v_m9 = 2 * L_m9 * slope_m9
mc(T, 2, r'一名學生在一條長 %s m、兩端固定的弦上產生不同圈數 $n$ 的駐波，並記錄相應的頻率 $f$。他以 $f$ 為縱軸、$n$ 為橫軸作圖，得到一條穿過原點、斜率為 %s Hz 的直線。弦上波的速率是多少？' % (sf(L_m9, 2), sf(slope_m9, 2)),
   r'A student produces stationary waves with different numbers of loops $n$ on a string %s m long fixed at both ends, and records the corresponding frequencies $f$. A graph of $f$ (vertical axis) against $n$ (horizontal axis) is a straight line through the origin with slope %s Hz. What is the speed of the waves on the string?' % (sf(L_m9, 2), sf(slope_m9, 2)),
   '%s %s' % (sf(v_m9, 2), VM), ['%s %s' % (sf(v_m9 / 2, 2), VM), '%s %s' % (sf(slope_m9 / L_m9, 2), VM), '%s %s' % (sf(2 * v_m9, 3), VM)], 'A',
   r'$f=n\dfrac{v}{2L}$，斜率 $=\dfrac{v}{2L}$，$v=2\times%s\times%s=%s$ %s。%s %s 是漏了 2（以為 $\lambda=L$）；%s %s 是以斜率除以 $L$。' % (sf(L_m9, 2), sf(slope_m9, 2), sf(v_m9, 2), VM, sf(v_m9 / 2, 2), VM, sf(slope_m9 / L_m9, 2), VM),
   r'$f=n\dfrac{v}{2L}$, so slope $=\dfrac{v}{2L}$ and $v=2\times%s\times%s=%s$ %s. %s %s misses the factor 2 (taking $\lambda=L$); %s %s divides the slope by $L$.' % (sf(L_m9, 2), sf(slope_m9, 2), sf(v_m9, 2), VM, sf(v_m9 / 2, 2), VM, sf(slope_m9 / L_m9, 2), VM))
VAL.append((v_m9, 54.0))

N_h1, dn_h1 = 80, 0.30
f_h1s = N_h1 / 2
v_h1s = 2 * dn_h1 * f_h1s
mc(T, 2, r'一條弦上形成駐波。用頻閃觀測器觀察，發現弦每秒有 %d 次剛好成一直線（弦在每個振動周期內會兩次成一直線）。相鄰兩個波節相距 %s m。弦上波的速率是多少？' % (N_h1, sf(dn_h1, 2)),
   r'A stationary wave is formed on a string. Observed with a stroboscope, the string is found to be exactly straight %d times per second (the string is straight twice in each period of vibration). Adjacent nodes are %s m apart. What is the speed of the waves on the string?' % (N_h1, sf(dn_h1, 2)),
   '%s %s' % (sf(v_h1s, 2), VM), ['%s %s' % (sf(v_h1s / 2, 2), VM), '%s %s' % (sf(2 * v_h1s, 2), VM), '%s %s' % (sf(4 * v_h1s, 2), VM)], 'D',
   r'在每個周期內，弦成一直線兩次（在 $\dfrac{T}{4}$ 及 $\dfrac{3T}{4}$），所以 $f=\dfrac{%d}{2}=%s$ Hz。$\lambda=2\times%s=%s$ m，$v=%s\times%s=%s$ %s。%s %s 是以為 $f=%d$ Hz；%s %s 是把波節距離當作波長。' % (N_h1, sf(f_h1s, 2), sf(dn_h1, 2), sf(2 * dn_h1, 2), sf(f_h1s, 2), sf(2 * dn_h1, 2), sf(v_h1s, 2), VM, sf(2 * v_h1s, 2), VM, N_h1, sf(v_h1s / 2, 2), VM),
   r'The string is straight twice in each period (at $\dfrac{T}{4}$ and $\dfrac{3T}{4}$), so $f=\dfrac{%d}{2}=%s$ Hz. $\lambda=2\times%s=%s$ m, $v=%s\times%s=%s$ %s. %s %s assumes $f=%d$ Hz; %s %s takes the node separation as the wavelength.' % (N_h1, sf(f_h1s, 2), sf(dn_h1, 2), sf(2 * dn_h1, 2), sf(f_h1s, 2), sf(2 * dn_h1, 2), sf(v_h1s, 2), VM, sf(2 * v_h1s, 2), VM, N_h1, sf(v_h1s / 2, 2), VM))
VAL.append((v_h1s, 24.0))

fa2, fb2, L_h2 = 72.0, 90.0, 1.25
v_h2s = 2 * L_h2 * (fb2 - fa2)
mc(T, 3, r'%s長 %s m。振動器的頻率由低慢慢增加，弦上在 %s Hz 及 %s Hz 時出現兩個相連的駐波。弦上波的速率是多少？' % (FIX, sf(L_h2, 3), sf(fa2, 2), sf(fb2, 2)),
   r'%s is %s m long. The vibrator frequency is slowly increased, and two consecutive stationary waves appear at %s Hz and %s Hz. What is the speed of the waves on the string?' % (FIX_E, sf(L_h2, 3), sf(fa2, 2), sf(fb2, 2)),
   '%s %s' % (sf(v_h2s, 2), VM), ['%s %s' % (sf(v_h2s / 2, 3), VM), '%s %s' % (sf(2 * v_h2s, 2), VM), '%s %s' % (sf(2 * L_h2 * fb2, 3), VM)], 'C',
   r'相連駐波頻率之差為基頻：$f_1=%s-%s=%s$ Hz。基頻時 $\lambda=2L=%s$ m，$v=%s\times%s=%s$ %s。%s %s 誤用 $\lambda=L$；%s %s 是直接以 $\lambda=2L$ 乘 %s Hz（%s Hz 時弦上有 5 圈，$\lambda\neq2L$）。' % (sf(fb2, 2), sf(fa2, 2), sf(fb2 - fa2, 2), sf(2 * L_h2, 2), sf(fb2 - fa2, 2), sf(2 * L_h2, 2), sf(v_h2s, 2), VM, sf(v_h2s / 2, 3), VM, sf(2 * L_h2 * fb2, 3), VM, sf(fb2, 2), sf(fb2, 2)),
   r'Consecutive frequencies differ by the fundamental: $f_1=%s-%s=%s$ Hz. At the fundamental $\lambda=2L=%s$ m, so $v=%s\times%s=%s$ %s. %s %s uses $\lambda=L$; %s %s multiplies $\lambda=2L$ by %s Hz directly (at %s Hz there are 5 loops, so $\lambda\neq2L$).' % (sf(fb2, 2), sf(fa2, 2), sf(fb2 - fa2, 2), sf(2 * L_h2, 2), sf(fb2 - fa2, 2), sf(2 * L_h2, 2), sf(v_h2s, 2), VM, sf(v_h2s / 2, 3), VM, sf(2 * L_h2 * fb2, 3), VM, sf(fb2, 2), sf(fb2, 2)))
VAL.append((v_h2s, 45.0))

L_h3, n0_h3, f0_h3, k_h3 = 1.6, 4, 50.0, 1.25
v0_h3 = 2 * L_h3 * f0_h3 / n0_h3
f_new_h3 = k_h3 * v0_h3 / (2 * L_h3 / 2)
VAL.append((f_new_h3, 31.25))
mc(T, 3, r'一條弦由振動器伸延至相距 %s m 的滑輪，另一端掛着砝碼。振動器以 %s Hz 振動時弦上形成 %d 圈的駐波。更換砝碼後，弦上波速變為原來的 %s 倍。要在弦上形成 2 圈的駐波，振動器的頻率應是多少？' % (sf(L_h3, 2), sf(f0_h3, 2), n0_h3, sf(k_h3, 3)),
   r'A string runs from a vibrator to a pulley %s m away, with a mass hanging from the other end. At %s Hz a stationary wave with %d loops is formed. The mass is changed so that the wave speed becomes %s times the original. What frequency is needed to form a stationary wave with 2 loops?' % (sf(L_h3, 2), sf(f0_h3, 2), n0_h3, sf(k_h3, 3)),
   '%s Hz' % sf(f_new_h3, 3), ['%s Hz' % sf(f0_h3 / 2, 3), '%s Hz' % sf(f0_h3 / 2 / k_h3, 3), '%s Hz' % sf(2 * f_new_h3, 3)], 'A',
   r'原波速 $v=f\lambda=%s\times\dfrac{2\times%s}{%d}=%s$ %s；新波速 $=%s\times%s=%s$ %s。2 圈時 $\lambda=%s$ m，$f=\dfrac{%s}{%s}=%s$ Hz。%s Hz 漏了波速的改變；%s Hz 把倍數用反了；%s Hz 誤用 $\lambda=\dfrac{L}{2}$。' % (sf(f0_h3, 2), sf(L_h3, 2), n0_h3, sf(v0_h3, 2), VM, sf(k_h3, 3), sf(v0_h3, 2), sf(k_h3 * v0_h3, 2), VM, sf(L_h3, 2), sf(k_h3 * v0_h3, 2), sf(L_h3, 2), sf(f_new_h3, 3), sf(f0_h3 / 2, 3), sf(f0_h3 / 2 / k_h3, 3), sf(2 * f_new_h3, 3)),
   r'Original speed $v=f\lambda=%s\times\dfrac{2\times%s}{%d}=%s$ %s; new speed $=%s\times%s=%s$ %s. With 2 loops $\lambda=%s$ m, so $f=\dfrac{%s}{%s}=%s$ Hz. %s Hz ignores the change in speed; %s Hz uses the factor the wrong way; %s Hz uses $\lambda=\dfrac{L}{2}$.' % (sf(f0_h3, 2), sf(L_h3, 2), n0_h3, sf(v0_h3, 2), VM, sf(k_h3, 3), sf(v0_h3, 2), sf(k_h3 * v0_h3, 2), VM, sf(L_h3, 2), sf(k_h3 * v0_h3, 2), sf(L_h3, 2), sf(f_new_h3, 3), sf(f0_h3 / 2, 3), sf(f0_h3 / 2 / k_h3, 3), sf(2 * f_new_h3, 3)))

# ---- SQ ----
L_q1, f_q1 = 1.50, 40.0
lam_q1s = 2 * L_q1 / 3
sq(T, 1, r'圖中顯示一條弦上的駐波。弦的一端連接振動器，另一端繞過滑輪並掛着砝碼。振動器與滑輪頂部相距 %s m，振動器的頻率為 %s Hz。' % (sf(L_q1, 3), sf(f_q1, 2)),
   r'The figure shows a stationary wave on a string. One end of the string is attached to a vibrator and the other passes over a pulley and carries a mass. The vibrator is %s m from the top of the pulley and vibrates at %s Hz.' % (sf(L_q1, 3), sf(f_q1, 2)),
   [P(1, 2, r'求弦上波的波長。', r'Find the wavelength of the waves on the string.',
      r'$3\times\dfrac{\lambda}{2}=%s$，$\lambda=%s$ m \quad 1' % (sf(L_q1, 3), sf(lam_q1s, 3)), r'$3\times\dfrac{\lambda}{2}=%s$, $\lambda=%s$ m \quad 1' % (sf(L_q1, 3), sf(lam_q1s, 3)), '1'),
    P(2, 2, r'求弦上波的速率。', r'Find the speed of the waves on the string.',
      r'$v=f\lambda=%s\times%s$ \quad 1M\\ $=%s$ %s \quad 1A' % (sf(f_q1, 2), sf(lam_q1s, 3), sf(f_q1 * lam_q1s, 2), VM),
      r'$v=f\lambda=%s\times%s$ \quad 1M\\ $=%s$ %s \quad 1A' % (sf(f_q1, 2), sf(lam_q1s, 3), sf(f_q1 * lam_q1s, 2), VM), '1M+1A'),
    P(1, 2, r'弦上共有多少個波節（包括兩端）？', r'How many nodes are there on the string, including the two ends?',
      r'4 個 \quad 1', r'4 \quad 1', '1')],
   **swfigs(3, dimlab='%s m' % sf(L_q1, 3)))
VAL.append((f_q1 * lam_q1s, 40.0))

L_q5, f_q5s = 0.90, 25.0
sq(T, 1, r'一條長 %s m 的弦由振動器伸延至滑輪。振動器以 %s Hz 振動時，弦上形成如圖所示的 2 圈駐波。弦上波速保持不變。' % (sf(L_q5, 2), sf(f_q5s, 2)),
   r'A string %s m long runs from a vibrator to a pulley. When the vibrator vibrates at %s Hz, the stationary wave with 2 loops shown in the figure is formed. The wave speed on the string stays constant.' % (sf(L_q5, 2), sf(f_q5s, 2)),
   [P(1, 2, r'求弦上波的波長。', r'Find the wavelength of the waves on the string.',
      r'$\lambda=%s$ m（2 圈 $=$ 1 個波長） \quad 1' % sf(L_q5, 2), r'$\lambda=%s$ m (2 loops $=$ 1 wavelength) \quad 1' % sf(L_q5, 2), '1'),
    P(1, 2, r'把頻率調至 %s Hz，弦上會有多少圈？' % sf(2 * f_q5s, 2), r'The frequency is changed to %s Hz. How many loops will there be?' % sf(2 * f_q5s, 2),
      r'4 圈 \quad 1', r'4 loops \quad 1', '1'),
    P(1, 2, r'要形成 3 圈的駐波，頻率應是多少？', r'What frequency is needed to form a stationary wave with 3 loops?',
      r'$f=\dfrac{3}{2}\times%s=%s$ Hz \quad 1' % (sf(f_q5s, 2), sf(1.5 * f_q5s, 3)), r'$f=\dfrac{3}{2}\times%s=%s$ Hz \quad 1' % (sf(f_q5s, 2), sf(1.5 * f_q5s, 3)), '1'),
    P(1, 2, r'振動器的一端其實在上下振動，但仍可視為一個波節。解釋原因。', r'The end at the vibrator actually moves up and down, yet it can still be treated as a node. Explain why.',
      r'振動器的振幅很小，與波腹的振幅相比可以忽略。 \quad 1', r'The amplitude of the vibrator is very small and negligible compared with the amplitude at the antinodes. \quad 1', '1')],
   **swfigs(2, dimlab='%s m' % sf(L_q5, 2)))

sq(T, 1, r'比較駐波與行進波的特性。', r'Compare the properties of stationary waves and travelling waves.',
   [P(1, 2, r'哪一種波會把能量由一處傳到另一處？', r'Which type of wave transfers energy from one place to another?',
      r'行進波（駐波不會沿波的方向傳遞能量）。 \quad 1', r'Travelling waves (a stationary wave does not transfer energy along the wave). \quad 1', '1'),
    P(1, 2, r'在一列振幅為 $A$ 的行進波中，各粒子的振幅是多少？在駐波中，粒子的振幅怎樣隨位置改變？', r'In a travelling wave of amplitude $A$, what is the amplitude of each particle? In a stationary wave, how does the amplitude of a particle vary with position?',
      r'行進波：所有粒子振幅都是 $A$；駐波：振幅由波節的零逐漸增至波腹的最大值。 \quad 1', r'Travelling wave: every particle has amplitude $A$; stationary wave: the amplitude varies from zero at a node to a maximum at an antinode. \quad 1', '1'),
    P(2, 3, r'比較兩種波中粒子之間的相位關係。', r'Compare the phase relationship between particles in the two types of wave.',
      r'行進波：沿傳播方向，粒子的相位逐漸改變（一個波長內各點相位不同）。 \quad 1\\ 駐波：相鄰兩個波節之間的粒子同相；相鄰兩段的粒子反相。 \quad 1',
      r'Travelling wave: the phase changes gradually along the direction of travel (points within one wavelength have different phases). \quad 1\\ Stationary wave: particles between two adjacent nodes are in phase; particles in adjacent segments are in antiphase. \quad 1', '1+1')])

# SSQ2：數據表
nq2 = [1, 2, 3, 4, 5]
fq2 = [14.0, 28.2, 41.8, 56.1, 70.0]
r2 = [f / n for f, n in zip(fq2, nq2)]
f1q2 = sum(r2) / len(r2)
Lq2 = 1.20
vq2 = 2 * Lq2 * f1q2
sq(T, 2, r'一名學生研究一條長 %s m、兩端固定的弦上的駐波。他由低至高調節振動器的頻率，記錄形成 $n$ 圈駐波時的頻率 $f$，結果如下表所示。' % sf(Lq2, 3),
   r'A student studies stationary waves on a string %s m long fixed at both ends. The vibrator frequency is increased from a low value and the frequency $f$ at which a stationary wave with $n$ loops forms is recorded, as shown in the table.' % sf(Lq2, 3),
   [P(1, 2, r'利用數據說明 $f$ 與 $n$ 成正比。', r'Use the data to show that $f$ is directly proportional to $n$.',
      r'$\dfrac{f}{n}$ 分別為 %s Hz，大致不變，所以 $f\propto n$。 \quad 1' % '、'.join(sf(r, 3) for r in r2),
      r'$\dfrac{f}{n}$ is %s Hz respectively, roughly constant, so $f\propto n$. \quad 1' % ', '.join(sf(r, 3) for r in r2), '1'),
    P(2, 3, r'求弦的基頻（形成 1 圈駐波的頻率）的最佳估計值。', r'Find the best estimate of the fundamental frequency (the frequency for 1 loop).',
      r'取 $\dfrac{f}{n}$ 的平均值 \quad 1M\\ $f_1=%s$ Hz \quad 1A' % sf(f1q2, 3), r'Take the mean of $\dfrac{f}{n}$ \quad 1M\\ $f_1=%s$ Hz \quad 1A' % sf(f1q2, 3), '1M+1A'),
    P(2, 3, r'求弦上波的速率。', r'Find the speed of the waves on the string.',
      r'1 圈時 $\lambda=2L=%s$ m \quad 1M\\ $v=f_1\lambda=%s\times%s=%s$ %s \quad 1A' % (sf(2 * Lq2, 3), sf(f1q2, 3), sf(2 * Lq2, 3), sf(vq2, 3), VM),
      r'For 1 loop $\lambda=2L=%s$ m \quad 1M\\ $v=f_1\lambda=%s\times%s=%s$ %s \quad 1A' % (sf(2 * Lq2, 3), sf(f1q2, 3), sf(2 * Lq2, 3), sf(vq2, 3), VM), '1M+1A'),
    P(1, 2, r'預測形成 7 圈駐波所需的頻率。', r'Predict the frequency needed to form a stationary wave with 7 loops.',
      r'$7\times%s=%s$ Hz（接受 97.5 至 98.7） \quad 1' % (sf(f1q2, 3), sf(7 * round(f1q2, 1), 3)), r'$7\times%s=%s$ Hz (accept 97.5 to 98.7) \quad 1' % (sf(f1q2, 3), sf(7 * round(f1q2, 1), 3)), '1')],
   **tabfig([('$n$', [str(n) for n in nq2]), ('$f$ / Hz', ['%.1f' % f for f in fq2])], [('$n$', [str(n) for n in nq2]), ('$f$ / Hz', ['%.1f' % f for f in fq2])], hw=1.6))
VAL.append((round(f1q2, 1), 14.0))

sq(T, 2, r'一條繩的一端連接振動器，另一端固定在牆上。調節振動器的頻率後，繩上形成駐波。',
   r'One end of a rope is attached to a vibrator and the other end is fixed to a wall. After adjusting the vibrator frequency, a stationary wave is formed on the rope.',
   [P(2, 3, r'解釋繩上的駐波是怎樣形成的。', r'Explain how the stationary wave on the rope is formed.',
      r'振動器產生的行進波傳到牆後被反射，反射波沿相反方向傳播。 \quad 1\\ 兩列振幅、頻率（波長）相同而方向相反的波疊加，形成駐波。 \quad 1',
      r'The travelling wave from the vibrator is reflected at the wall, and the reflected wave travels in the opposite direction. \quad 1\\ The two waves with the same amplitude and frequency (wavelength) travelling in opposite directions superpose to form the stationary wave. \quad 1', '1+1'),
    P(2, 3, r'解釋為何只有某些頻率才能在繩上形成清楚的駐波。', r'Explain why only certain frequencies can form a clear stationary wave on the rope.',
      r'繩的兩端必須是波節。 \quad 1\\ 所以繩長必須是半波長的整數倍（$L=n\dfrac{\lambda}{2}$），只有相應的頻率 $f=\dfrac{nv}{2L}$ 才符合。 \quad 1',
      r'Both ends of the rope must be nodes. \quad 1\\ So the length must be a whole number of half-wavelengths ($L=n\dfrac{\lambda}{2}$); only the corresponding frequencies $f=\dfrac{nv}{2L}$ work. \quad 1', '1+1'),
    P(1, 2, r'每列行進波的振幅為 0.8 cm。波腹粒子的振幅是多少？', r'Each travelling wave has amplitude 0.8 cm. What is the amplitude of a particle at an antinode?',
      r'1.6 cm \quad 1', r'1.6 cm \quad 1', '1')])

# SSQ6：f–n 圖（正方格）
L_q6, f1_q6 = 0.80, 22.0
v_q6 = 2 * L_q6 * f1_q6
GL = {'zh': ('圈數 $n$', '$f$ / Hz'), 'en': ('number of loops $n$', '$f$ / Hz')}


def fn_graph(L):
    sx, sy = 1.0, 0.05  # 每圈 1 cm；每 Hz 0.05 cm（20 Hz = 1 cm）
    b = PIC + r'\draw[gray!40,line width=0.3pt,step=0.5] (0,0) grid (6,6);'
    b += r'\draw[gray!70,line width=0.5pt,step=1] (0,0) grid (6,6);'
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (6.5,0) node[right] {%s};' % GL[L][0]
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,6.5) node[above] {%s};' % GL[L][1]
    for i in range(0, 7):
        b += r'\node[below] at (%d,0) {%d};' % (i, i)
    for j in range(1, 7):
        b += r'\node[left] at (0,%d) {%d};' % (j, 20 * j)
    for n in range(1, 6):
        b += r'\draw[thick] (%.2f,%.2f) +(-0.1,-0.1) -- +(0.1,0.1) +(-0.1,0.1) -- +(0.1,-0.1);' % (n * sx, n * f1_q6 * sy)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (5.4, 5.4 * f1_q6 * sy)
    return b + END


sq(T, 2, r'一名學生在一條長 %s m、兩端固定的弦上產生 1 至 5 圈的駐波，記錄相應的頻率 $f$，並以 $f$ 對圈數 $n$ 作圖，如圖所示。' % sf(L_q6, 2),
   r'A student produces stationary waves with 1 to 5 loops on a string %s m long fixed at both ends, records the corresponding frequencies $f$ and plots $f$ against the number of loops $n$, as shown.' % sf(L_q6, 2),
   [P(1, 2, r'圖線有甚麼特點顯示 $f$ 與 $n$ 成正比？', r'What feature of the graph shows that $f$ is directly proportional to $n$?',
      r'圖線是一條穿過原點的直線。 \quad 1', r'It is a straight line passing through the origin. \quad 1', '1'),
    P(1, 2, r'由圖線求弦的基頻。', r'Find the fundamental frequency of the string from the graph.',
      r'基頻 $=$ 斜率 $=\dfrac{%s}{5}=%s$ Hz \quad 1' % (sf(5 * f1_q6, 3), sf(f1_q6, 2)), r'Fundamental $=$ slope $=\dfrac{%s}{5}=%s$ Hz \quad 1' % (sf(5 * f1_q6, 3), sf(f1_q6, 2)), '1'),
    P(2, 3, r'求弦上波的速率。', r'Find the speed of the waves on the string.',
      r'$\lambda=2L=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(2 * L_q6, 2), sf(f1_q6, 2), sf(2 * L_q6, 2), sf(v_q6, 3), VM),
      r'$\lambda=2L=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(2 * L_q6, 2), sf(f1_q6, 2), sf(2 * L_q6, 2), sf(v_q6, 3), VM), '1M+1A'),
    P(1, 2, r'學生改用較重的砝碼拉緊弦，令弦上波速增加，再重複實驗。新的圖線與原來的有何不同？', r'The student uses a heavier mass to tighten the string so that the wave speed increases, and repeats the experiment. How does the new graph differ from the original one?',
      r'仍是穿過原點的直線，但斜率較大（較陡）。 \quad 1', r'Still a straight line through the origin, but with a larger slope (steeper). \quad 1', '1')],
   fig_zh=fn_graph('zh'), fig_en=fn_graph('en'))
VAL.append((v_q6, 35.2))

f_q9, v_q9 = 50.0, 30.0
lam_q9s = v_q9 / f_q9
Ls_q9 = [k * lam_q9s / 2 for k in range(1, 20) if 0.50 <= k * lam_q9s / 2 <= 2.00 + 1e-9]
VAL.append((len(Ls_q9), 5)); VAL.append((Ls_q9[0], 0.6))
sq(T, 2, r'一條弦由振動器伸延至一個可移動的滑輪，振動器以 %s Hz 振動，弦上波速為 %s %s（保持不變）。學生把滑輪由距振動器 0.50 m 處慢慢移至 2.00 m 處，觀察弦上何時出現清楚的駐波。' % (sf(f_q9, 2), sf(v_q9, 2), VM),
   r'A string runs from a vibrator to a movable pulley. The vibrator vibrates at %s Hz and the wave speed on the string is %s %s (constant). A student slowly moves the pulley from 0.50 m to 2.00 m from the vibrator and watches for clear stationary waves.' % (sf(f_q9, 2), sf(v_q9, 2), VM),
   [P(1, 2, r'求弦上波的波長。', r'Find the wavelength of the waves on the string.',
      r'$\lambda=\dfrac{%s}{%s}=%s$ m \quad 1' % (sf(v_q9, 2), sf(f_q9, 2), sf(lam_q9s, 2)), r'$\lambda=\dfrac{%s}{%s}=%s$ m \quad 1' % (sf(v_q9, 2), sf(f_q9, 2), sf(lam_q9s, 2)), '1'),
    P(1, 2, r'第一次出現駐波時，振動器與滑輪相距多少？', r'What is the distance between the vibrator and the pulley when a stationary wave first appears?',
      r'長度須為 $\dfrac{\lambda}{2}=%s$ m 的整數倍，且不少於 0.50 m：%s m \quad 1' % (sf(lam_q9s / 2, 2), sf(Ls_q9[0], 2)), r'The length must be a whole number of $\dfrac{\lambda}{2}=%s$ m and at least 0.50 m: %s m \quad 1' % (sf(lam_q9s / 2, 2), sf(Ls_q9[0], 2)), '1'),
    P(2, 3, r'在整個過程中，共有多少個位置會出現駐波？', r'At how many positions does a stationary wave appear during the whole process?',
      r'%s m \quad 1M\\ 共 %d 個 \quad 1A' % ('、'.join(sf(x, 2) for x in Ls_q9), len(Ls_q9)), r'%s m \quad 1M\\ %d positions \quad 1A' % (', '.join(sf(x, 2) for x in Ls_q9), len(Ls_q9)), '1M+1A'),
    P(1, 2, r'當兩者相距 1.50 m 時，弦上有多少圈？', r'How many loops are there when they are 1.50 m apart?',
      r'$\dfrac{1.50}{%s}=5$ 圈 \quad 1' % sf(lam_q9s / 2, 2), r'$\dfrac{1.50}{%s}=5$ loops \quad 1' % sf(lam_q9s / 2, 2), '1')])

L_q10, n_q10, f_q10 = 0.96, 3, 75.0
v_q10 = 2 * L_q10 * f_q10 / n_q10
f1_q10 = f_q10 / n_q10
sq(T, 2, r'%s長 %s m。振動器以 %s Hz 振動時，弦上形成 %d 圈的駐波。' % (FIX, sf(L_q10, 2), sf(f_q10, 2), n_q10),
   r'%s is %s m long. When the vibrator vibrates at %s Hz, a stationary wave with %d loops is formed.' % (FIX_E, sf(L_q10, 2), sf(f_q10, 2), n_q10),
   [P(2, 3, r'求弦上波的速率。', r'Find the speed of the waves on the string.',
      r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(L_q10, 2), n_q10, sf(2 * L_q10 / n_q10, 2), sf(f_q10, 2), sf(2 * L_q10 / n_q10, 2), sf(v_q10, 2), VM),
      r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(L_q10, 2), n_q10, sf(2 * L_q10 / n_q10, 2), sf(f_q10, 2), sf(2 * L_q10 / n_q10, 2), sf(v_q10, 2), VM), '1M+1A'),
    P(1, 2, r'求形成 5 圈駐波所需的頻率。', r'Find the frequency needed for a stationary wave with 5 loops.',
      r'$f=5\times\dfrac{%s}{%d}=%s$ Hz \quad 1' % (sf(f_q10, 2), n_q10, sf(5 * f1_q10, 3)), r'$f=5\times\dfrac{%s}{%d}=%s$ Hz \quad 1' % (sf(f_q10, 2), n_q10, sf(5 * f1_q10, 3)), '1'),
    P(2, 3, r'學生把頻率由 %s Hz 慢慢增加至略高於 %s Hz。描述期間弦的情況。' % (sf(f_q10, 2), sf(4 * f1_q10, 3)), r'The student slowly increases the frequency from %s Hz to just above %s Hz. Describe what happens to the string.' % (sf(f_q10, 2), sf(4 * f1_q10, 3)),
      r'頻率離開 %s Hz 後，駐波消失，弦只作振幅很小、不規則的振動。 \quad 1\\ 到 %s Hz 時再次出現清楚的駐波，有 4 圈；頻率再增加，駐波又消失。 \quad 1' % (sf(f_q10, 2), sf(4 * f1_q10, 3)),
      r'Once the frequency moves away from %s Hz, the stationary wave disappears and the string only vibrates irregularly with a small amplitude. \quad 1\\ At %s Hz a clear stationary wave with 4 loops appears; as the frequency rises further it disappears again. \quad 1' % (sf(f_q10, 2), sf(4 * f1_q10, 3)), '1+1')])
VAL.append((v_q10, 48.0))

# SSQ4（難）
L_q4s, f_q4s, A_q4 = 2.0, 30.0, 2.0
v_q4s = 2 * L_q4s / 4 * f_q4s
Tq4 = 1 / f_q4s
dist_q4 = 0.10 / Tq4 * 4 * A_q4
VAL.append((v_q4s, 30.0)); VAL.append((round(dist_q4, 6), 24.0))
sq(T, 3, r'圖中顯示一條長 %s m 的弦上形成的駐波，實線及虛線表示弦振動的兩個極端位置。振動器的頻率為 %s Hz，波腹粒子的振幅為 %s cm。P 及 Q 是兩個波腹上的粒子，R 是弦上另一粒子。' % (sf(L_q4s, 2), sf(f_q4s, 2), sf(A_q4, 2)),
   r'The figure shows a stationary wave on a string %s m long; the solid and dashed lines show the two extreme positions of the string. The vibrator frequency is %s Hz and the amplitude at the antinodes is %s cm. P and Q are particles at antinodes and R is another particle on the string.' % (sf(L_q4s, 2), sf(f_q4s, 2), sf(A_q4, 2)),
   [P(2, 2, r'求弦上波的速率。', r'Find the speed of the waves on the string.',
      r'$\lambda=\dfrac{2\times%s}{4}=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(L_q4s, 2), sf(2 * L_q4s / 4, 2), sf(f_q4s, 2), sf(2 * L_q4s / 4, 2), sf(v_q4s, 2), VM),
      r'$\lambda=\dfrac{2\times%s}{4}=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(L_q4s, 2), sf(2 * L_q4s / 4, 2), sf(f_q4s, 2), sf(2 * L_q4s / 4, 2), sf(v_q4s, 2), VM), '1M+1A'),
    P(2, 3, r'寫出 (i) P 與 Q、(ii) P 與 R 之間的相位關係。', r'State the phase relationship between (i) P and Q, (ii) P and R.',
      r'(i) 反相（位於相鄰兩段） \quad 1\\ (ii) 同相（P 與 R 相隔兩段） \quad 1', r'(i) In antiphase (in adjacent segments) \quad 1\\ (ii) In phase (P and R are two segments apart) \quad 1', '1+1'),
    P(1, 2, r'弦相繼兩次成一直線，相隔多少時間？', r'What is the time interval between two successive instants at which the string is straight?',
      r'$\dfrac{T}{2}=\dfrac{1}{2\times%s}=%s$ s \quad 1' % (sf(f_q4s, 2), sf(Tq4 / 2, 3)), r'$\dfrac{T}{2}=\dfrac{1}{2\times%s}=%s$ s \quad 1' % (sf(f_q4s, 2), sf(Tq4 / 2, 3)), '1'),
    P(2, 3, r'求 P 在 0.10 s 內共移動了多少距離。', r'Find the total distance travelled by P in 0.10 s.',
      r'0.10 s $=\dfrac{0.10}{1/%s}=3$ 個周期；每個周期移動 $4A=%s$ cm \quad 1M\\ 共 $3\times%s=%s$ cm \quad 1A' % (sf(f_q4s, 2), sf(4 * A_q4, 1), sf(4 * A_q4, 1), sf(dist_q4, 2)),
      r'0.10 s $=\dfrac{0.10}{1/%s}=3$ periods; in each period P travels $4A=%s$ cm \quad 1M\\ Total $=3\times%s=%s$ cm \quad 1A' % (sf(f_q4s, 2), sf(4 * A_q4, 1), sf(4 * A_q4, 1), sf(dist_q4, 2)), '1M+1A')],
   **swfigs(4, dimlab='%s m' % sf(L_q4s, 2), pts=[(1 / 8, 'P', 'curve'), (3 / 8, 'Q', 'curve'), (0.6, 'R', 'curve')]))

# SSQ7（難）：t = 0 時位移最大
dn_q7, T_q7, A_q7 = 0.25, 0.08, 3.0
v_q7 = 2 * dn_q7 / T_q7
VAL.append((v_q7, 6.25))
SNAP = {'zh': r'\node[font=\footnotesize] at (4,-1.15) {實線：$t=0$ 時弦的形狀；虛線：弦的另一極端位置};',
        'en': r'\node[font=\footnotesize] at (4,-1.15) {solid: string at $t=0$; dashed: the other extreme position};'}
_sw7 = {L: swave(L, 3, left='fixed', right='fixed', snap=True, pts=[(1 / 6, 'X', 'curve'), (0.5, 'Y', 'curve')]).replace(END, SNAP[L] + END) for L in ('zh', 'en')}
sq(T, 3, r'一條兩端固定的弦上形成 3 圈的駐波，周期為 %s s，相鄰兩個波節相距 %s m。圖中實線顯示弦在 $t=0$ 時的形狀，此時弦的位移最大，波腹粒子 X 位於 $+%s$ cm。Y 是另一個波腹上的粒子。' % (sf(T_q7, 1), sf(dn_q7, 2), sf(A_q7, 2)),
   r'A stationary wave with 3 loops is formed on a string fixed at both ends. The period is %s s and adjacent nodes are %s m apart. The solid line in the figure shows the string at $t=0$, when its displacement is maximum; particle X at an antinode is at $+%s$ cm. Y is a particle at another antinode.' % (sf(T_q7, 1), sf(dn_q7, 2), sf(A_q7, 2)),
   [P(2, 2, r'求弦上波的速率。', r'Find the speed of the waves on the string.',
      r'$\lambda=2\times%s=%s$ m，$f=\dfrac{1}{%s}=%s$ Hz \quad 1M\\ $v=f\lambda=%s$ %s \quad 1A' % (sf(dn_q7, 2), sf(2 * dn_q7, 2), sf(T_q7, 1), sf(1 / T_q7, 3), sf(v_q7, 3), VM),
      r'$\lambda=2\times%s=%s$ m, $f=\dfrac{1}{%s}=%s$ Hz \quad 1M\\ $v=f\lambda=%s$ %s \quad 1A' % (sf(dn_q7, 2), sf(2 * dn_q7, 2), sf(T_q7, 1), sf(1 / T_q7, 3), sf(v_q7, 3), VM), '1M+1A'),
    P(1, 2, r'描述弦在 $t=%s$ s 時的形狀。' % sf(T_q7 / 4, 1), r'Describe the shape of the string at $t=%s$ s.' % sf(T_q7 / 4, 1),
      r'$t=\dfrac{T}{4}$，弦成一直線（所有粒子都在平衡位置）。 \quad 1', r'$t=\dfrac{T}{4}$: the string is straight (all particles are at their equilibrium positions). \quad 1', '1'),
    P(1, 2, r'求 Y 在 $t=%s$ s 時的位移。' % sf(T_q7 / 2, 1), r'Find the displacement of Y at $t=%s$ s.' % sf(T_q7 / 2, 1),
      r'$t=0$ 時 Y 在 $-%s$ cm；經過 $\dfrac{T}{2}$ 後位於 $+%s$ cm。 \quad 1' % (sf(A_q7, 2), sf(A_q7, 2)), r'At $t=0$, Y is at $-%s$ cm; after $\dfrac{T}{2}$ it is at $+%s$ cm. \quad 1' % (sf(A_q7, 2), sf(A_q7, 2)), '1'),
    P(2, 3, r'描述 X 在 $t=%s$ s 時的位置及運動方向。' % sf(3 * T_q7 / 4, 1), r'Describe the position and direction of motion of X at $t=%s$ s.' % sf(3 * T_q7 / 4, 1),
      r'$t=\dfrac{3T}{4}$：X 在平衡位置 \quad 1\\ 正向上運動（由 $-%s$ cm 回升至 $+%s$ cm 途中） \quad 1' % (sf(A_q7, 2), sf(A_q7, 2)),
      r'$t=\dfrac{3T}{4}$: X is at its equilibrium position \quad 1\\ moving upwards (on its way from $-%s$ cm back to $+%s$ cm) \quad 1' % (sf(A_q7, 2), sf(A_q7, 2)), '1+1')],
   fig_zh=_sw7['zh'], fig_en=_sw7['en'])

# ---- S ----
L1s, f1s = 1.4, 35.0
S(T, 1, 2, 3, r'一條長 %s m 的弦兩端固定，振動器以 %s Hz 振動時弦上形成 2 圈的駐波。求弦上波的速率。' % (sf(L1s, 2), sf(f1s, 2)),
  r'A string %s m long is fixed at both ends. At %s Hz a stationary wave with 2 loops is formed. Find the speed of the waves on the string.' % (sf(L1s, 2), sf(f1s, 2)),
  r'2 圈 $=\lambda$，$\lambda=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(L1s, 2), sf(f1s, 2), sf(L1s, 2), sf(f1s * L1s, 2), VM),
  r'2 loops $=\lambda$, $\lambda=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(L1s, 2), sf(f1s, 2), sf(L1s, 2), sf(f1s * L1s, 2), VM))
VAL.append((f1s * L1s, 49.0))

v2s, f2s = 60.0, 150.0
S(T, 1, 2, 3, r'一條弦上波的速率為 %s %s。振動器以 %s Hz 振動時，弦上形成駐波。求相鄰兩個波節的距離。' % (sf(v2s, 2), VM, sf(f2s, 3)),
  r'Waves travel at %s %s on a string. When the vibrator vibrates at %s Hz, a stationary wave is formed. Find the distance between adjacent nodes.' % (sf(v2s, 2), VM, sf(f2s, 3)),
  r'$\lambda=\dfrac{%s}{%s}=%s$ m \quad 1M\\ 相鄰波節相距 $\dfrac{\lambda}{2}=%s$ m \quad 1A' % (sf(v2s, 2), sf(f2s, 3), sf(v2s / f2s, 2), sf(v2s / f2s / 2, 2)),
  r'$\lambda=\dfrac{%s}{%s}=%s$ m \quad 1M\\ Adjacent nodes are $\dfrac{\lambda}{2}=%s$ m apart \quad 1A' % (sf(v2s, 2), sf(f2s, 3), sf(v2s / f2s, 2), sf(v2s / f2s / 2, 2)))

fa3, fb3, L3s = 120.0, 150.0, 0.75
v3s = 2 * L3s * (fb3 - fa3)
S(T, 2, 3, 4, r'%s長 %s m。振動器的頻率由低慢慢增加，在 %s Hz 及 %s Hz 時出現兩個相連的駐波。求弦上波的速率。' % (FIX, sf(L3s, 2), sf(fa3, 3), sf(fb3, 3)),
  r'%s is %s m long. As the vibrator frequency is slowly increased, two consecutive stationary waves appear at %s Hz and %s Hz. Find the speed of the waves on the string.' % (FIX_E, sf(L3s, 2), sf(fa3, 3), sf(fb3, 3)),
  r'基頻 $f_1=%s-%s=%s$ Hz \quad 1M\\ 基頻時 $\lambda=2L=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(fb3, 3), sf(fa3, 3), sf(fb3 - fa3, 2), sf(2 * L3s, 2), sf(fb3 - fa3, 2), sf(2 * L3s, 2), sf(v3s, 2), VM),
  r'Fundamental $f_1=%s-%s=%s$ Hz \quad 1M\\ At the fundamental $\lambda=2L=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(fb3, 3), sf(fa3, 3), sf(fb3 - fa3, 2), sf(2 * L3s, 2), sf(fb3 - fa3, 2), sf(2 * L3s, 2), sf(v3s, 2), VM))
VAL.append((v3s, 45.0))

f4s_, n4s_ = 90.0, 5
S(T, 2, 2, 3, r'一條弦以 %s Hz 振動時形成 %d 圈的駐波。弦長及弦上波速不變，要形成 3 圈的駐波，振動器的頻率應是多少？' % (sf(f4s_, 2), n4s_),
  r'A string vibrating at %s Hz forms a stationary wave with %d loops. With the length and wave speed unchanged, what frequency is needed to form a stationary wave with 3 loops?' % (sf(f4s_, 2), n4s_),
  r'$f_1=\dfrac{%s}{%d}=%s$ Hz \quad 1M\\ $f=3\times%s=%s$ Hz \quad 1A' % (sf(f4s_, 2), n4s_, sf(f4s_ / n4s_, 2), sf(f4s_ / n4s_, 2), sf(3 * f4s_ / n4s_, 2)),
  r'$f_1=\dfrac{%s}{%d}=%s$ Hz \quad 1M\\ $f=3\times%s=%s$ Hz \quad 1A' % (sf(f4s_, 2), n4s_, sf(f4s_ / n4s_, 2), sf(f4s_ / n4s_, 2), sf(3 * f4s_ / n4s_, 2)))
VAL.append((3 * f4s_ / n4s_, 54.0))

d26, f5s_ = 1.0, 64.0
lam5s_ = 2 * d26 / 4
S(T, 2, 2, 3, r'一條弦上形成駐波，振動器的頻率為 %s Hz。由一端數起，第 2 個波節與第 6 個波節相距 %s m。求弦上波的速率。' % (sf(f5s_, 2), sf(d26, 2)),
  r'A stationary wave is formed on a string by a vibrator of frequency %s Hz. Counting from one end, the 2nd and the 6th nodes are %s m apart. Find the speed of the waves on the string.' % (sf(f5s_, 2), sf(d26, 2)),
  r'兩者相隔 4 個 $\dfrac{\lambda}{2}$：$2\lambda=%s$ m，$\lambda=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(d26, 2), sf(lam5s_, 2), sf(f5s_, 2), sf(lam5s_, 2), sf(f5s_ * lam5s_, 2), VM),
  r'They are 4 half-wavelengths apart: $2\lambda=%s$ m, $\lambda=%s$ m \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(d26, 2), sf(lam5s_, 2), sf(f5s_, 2), sf(lam5s_, 2), sf(f5s_ * lam5s_, 2), VM))
VAL.append((f5s_ * lam5s_, 32.0))

A6s, f6s, t6s = 0.8, 4.0, 1.5
dist6 = t6s * f6s * 4 * 2 * A6s
S(T, 2, 3, 4, r'兩列相同的行進波（振幅 %s cm，頻率 %s Hz）沿一條繩向相反方向傳播，形成駐波。求一個波腹粒子在 %s s 內移動的總距離。' % (sf(A6s, 1), sf(f6s, 1), sf(t6s, 2)),
  r'Two identical travelling waves (amplitude %s cm, frequency %s Hz) travel in opposite directions along a rope and form a stationary wave. Find the total distance travelled by a particle at an antinode in %s s.' % (sf(A6s, 1), sf(f6s, 1), sf(t6s, 2)),
  r'波腹振幅 $=2\times%s=%s$ cm \quad 1M\\ %s s 內共 $%s\times%s=%d$ 個周期，每周期移動 $4\times%s=%s$ cm \quad 1M\\ 總距離 $=%d\times%s=%s$ cm \quad 1A' % (sf(A6s, 1), sf(2 * A6s, 2), sf(t6s, 2), sf(t6s, 2), sf(f6s, 1), round(t6s * f6s), sf(2 * A6s, 2), sf(8 * A6s, 2), round(t6s * f6s), sf(8 * A6s, 2), sf(dist6, 3)),
  r'Antinode amplitude $=2\times%s=%s$ cm \quad 1M\\ In %s s there are $%s\times%s=%d$ periods; each period the particle travels $4\times%s=%s$ cm \quad 1M\\ Total distance $=%d\times%s=%s$ cm \quad 1A' % (sf(A6s, 1), sf(2 * A6s, 2), sf(t6s, 2), sf(t6s, 2), sf(f6s, 1), round(t6s * f6s), sf(2 * A6s, 2), sf(8 * A6s, 2), round(t6s * f6s), sf(8 * A6s, 2), sf(dist6, 3)))
VAL.append((round(dist6, 6), 38.4))

f7s = 45.0
f7new = f7s * 1.5 * 2
S(T, 3, 3, 4, r'%s以 %s Hz 振動時形成 3 圈的駐波。把弦長減半，並增加張力令弦上波速變為原來的 1.5 倍。要在弦上再次形成 3 圈的駐波，振動器的頻率應是多少？' % (FIX, sf(f7s, 2)),
  r'%s forms a stationary wave with 3 loops at %s Hz. The length of the string is halved and the tension is increased so that the wave speed becomes 1.5 times the original. What frequency is needed to form a stationary wave with 3 loops again?' % (FIX_E, sf(f7s, 2)),
  r'3 圈時 $\lambda=\dfrac{2L}{3}$；弦長減半，新波長為原來的 $\dfrac{1}{2}$ \quad 1M\\ $f=\dfrac{v}{\lambda}$，$v$ 變為 1.5 倍，$\lambda$ 變為 0.5 倍，$f$ 變為 $\dfrac{1.5}{0.5}=3$ 倍 \quad 1M\\ $f=3\times%s=%s$ Hz \quad 1A' % (sf(f7s, 2), sf(f7new, 3)),
  r'With 3 loops $\lambda=\dfrac{2L}{3}$; halving the length halves the wavelength \quad 1M\\ $f=\dfrac{v}{\lambda}$: $v$ becomes 1.5 times and $\lambda$ 0.5 times, so $f$ becomes $\dfrac{1.5}{0.5}=3$ times \quad 1M\\ $f=3\times%s=%s$ Hz \quad 1A' % (sf(f7s, 2), sf(f7new, 3)))
VAL.append((f7new, 135.0))

# ======================================================================
#                          波的折射 (refr)
# ======================================================================
T = 'refr'
DEG = r'$^\circ$'


def dd(x):
    return dg(x) + DEG


# ---- MC ----
ld1, vd1, vs1 = 2.4, 18.0, 12.0
ls1 = ld1 * vs1 / vd1
mc(T, 1, r'平面水波在水波槽的深水區中波長為 %s cm、波速為 %s %s。水波進入淺水區後波速變為 %s %s。淺水區中的波長是多少？' % (sf(ld1, 2), sf(vd1, 2), V, sf(vs1, 2), V),
   r'Plane water waves in the deep region of a ripple tank have wavelength %s cm and speed %s %s. In the shallow region the speed becomes %s %s. What is the wavelength in the shallow region?' % (sf(ld1, 2), sf(vd1, 2), V, sf(vs1, 2), V),
   '%s cm' % sf(ls1, 2), ['%s cm' % sf(ld1 * vd1 / vs1, 2), '%s cm' % sf(ld1, 2), '%s cm' % sf(vs1 / vd1, 2)], 'C',
   r'頻率不變，$\dfrac{\lambda_s}{\lambda_d}=\dfrac{v_s}{v_d}$：$\lambda_s=%s\times\dfrac{%s}{%s}=%s$ cm。%s cm 把比例倒轉了；%s cm 以為波長不變；%s cm 只計算了波速比。' % (sf(ld1, 2), sf(vs1, 2), sf(vd1, 2), sf(ls1, 2), sf(ld1 * vd1 / vs1, 2), sf(ld1, 2), sf(vs1 / vd1, 2)),
   r'The frequency is unchanged, so $\dfrac{\lambda_s}{\lambda_d}=\dfrac{v_s}{v_d}$: $\lambda_s=%s\times\dfrac{%s}{%s}=%s$ cm. %s cm inverts the ratio; %s cm assumes the wavelength is unchanged; %s cm is just the speed ratio.' % (sf(ld1, 2), sf(vs1, 2), sf(vd1, 2), sf(ls1, 2), sf(ld1 * vd1 / vs1, 2), sf(ld1, 2), sf(vs1 / vd1, 2)))

mc(T, 1, r'平面水波由深水區進入淺水區。以下哪一項保持不變？',
   r'Plane water waves pass from a deep region into a shallow region. Which of the following stays unchanged?',
   ('每秒通過某一點的波峰數目', 'the number of crests passing a point per second'),
   [('相鄰兩個波峰的距離', 'the distance between adjacent crests'), ('波峰移動的速率', 'the speed at which a crest moves'), ('水波傳播的方向（斜射時）', 'the direction of travel (for oblique incidence)')], 'D',
   r'每秒通過某點的波峰數目就是頻率，由波源決定，進入淺水後不變。波長及波速都會減小；斜射時傳播方向亦會改變。',
   r'The number of crests passing a point per second is the frequency, which is fixed by the source and does not change. The wavelength and speed both decrease, and for oblique incidence the direction changes.')

mc(T, 1, r'平面水波以斜角由深水區進入淺水區。以下哪一項正確描述水波在淺水區的情況？',
   r'Plane water waves pass obliquely from a deep region into a shallow region. Which of the following correctly describes the waves in the shallow region?',
   ('波長變短，傳播方向偏向法線', 'The wavelength is shorter and the direction bends towards the normal.'),
   [('波長變短，傳播方向偏離法線', 'The wavelength is shorter and the direction bends away from the normal.'),
    ('波長變長，傳播方向偏向法線', 'The wavelength is longer and the direction bends towards the normal.'),
    ('波長不變，傳播方向不變', 'The wavelength and the direction are unchanged.')], 'A',
   r'淺水區波速較小，頻率不變，所以波長變短。斜射時波陣面先到達分界的部分減慢，令波陣面轉向，傳播方向偏向法線（與光由空氣進入玻璃相似）。',
   r'The speed is lower in shallow water and the frequency is unchanged, so the wavelength is shorter. For oblique incidence, the part of each wavefront that reaches the boundary first slows down, so the wavefront turns and the direction bends towards the normal (like light entering glass from air).')

mc(T, 1, r'在水波槽中，平面水波在淺水區的波陣面比在深水區的密。最適當的解釋是：',
   r'In a ripple tank, the wavefronts of plane water waves are closer together in the shallow region than in the deep region. The best explanation is:',
   ('水波在淺水區的波速較小，而頻率不變', 'the waves travel more slowly in shallow water while the frequency is unchanged'),
   [('水波在淺水區的頻率較高', 'the frequency of the waves is higher in shallow water'),
    ('水波在淺水區的振幅較小', 'the amplitude of the waves is smaller in shallow water'),
    ('水波在淺水區的波速較大', 'the waves travel faster in shallow water')], 'C',
   r'$\lambda=\dfrac{v}{f}$：頻率由波源決定，不變；淺水波速較小，所以波長較短，波陣面較密。頻率並沒有改變；振幅與波長無關；淺水的波速較小而不是較大。',
   r'$\lambda=\dfrac{v}{f}$: the frequency is fixed by the source; shallow water gives a lower speed, so the wavelength is shorter and the wavefronts are closer. The frequency does not change; amplitude does not affect wavelength; the speed is lower, not higher, in shallow water.')

vd5 = 27.0
vs5 = vd5 * 2 / 3
mc(T, 1, r'平面水波由深水區進入淺水區，深水區與淺水區的波長之比為 3 : 2。若水波在深水區的波速為 %s %s，在淺水區的波速是多少？' % (sf(vd5, 2), V),
   r'Plane water waves pass from a deep region into a shallow region. The ratio of the wavelengths in the deep and shallow regions is 3 : 2. If the speed in the deep region is %s %s, what is the speed in the shallow region?' % (sf(vd5, 2), V),
   '%s %s' % (sf(vs5, 2), V), ['%s %s' % (sf(vd5 * 1.5, 3), V), '%s %s' % (sf(vd5, 2), V), '%s %s' % (sf(vd5 / 2, 3), V)], 'D',
   r'頻率不變，$v\propto\lambda$：$v_s=%s\times\dfrac{2}{3}=%s$ %s。%s %s 把比例倒轉；%s %s 以為波速不變。' % (sf(vd5, 2), sf(vs5, 2), V, sf(vd5 * 1.5, 3), V, sf(vd5, 2), V),
   r'With the frequency unchanged, $v\propto\lambda$: $v_s=%s\times\dfrac{2}{3}=%s$ %s. %s %s inverts the ratio; %s %s assumes the speed is unchanged.' % (sf(vd5, 2), sf(vs5, 2), V, sf(vd5 * 1.5, 3), V, sf(vd5, 2), V))

span1, nwf1, f_r1 = 9.1, 8, 10.0
lam_r1 = span1 / (nwf1 - 1)
mc(T, 2, r'一名學生拍下水波槽淺水區的照片（已按實際大小換算），發現由第 1 條至第 %d 條相連的波陣面相距 %s cm。起波器的頻率為 %s Hz。水波在淺水區的波速是多少？' % (nwf1, sf(span1, 2), sf(f_r1, 1)),
   r'A student takes a photograph of the shallow region of a ripple tank (scaled to actual size) and finds that the 1st to the %dth of a series of consecutive wavefronts span %s cm. The vibrator frequency is %s Hz. What is the speed of the waves in the shallow region?' % (nwf1, sf(span1, 2), sf(f_r1, 1)),
   '%s %s' % (sf(lam_r1 * f_r1, 2), V), ['%s %s' % (sf(span1 / nwf1 * f_r1, 2), V), '%s %s' % (sf(span1 / (nwf1 - 2) * f_r1, 2), V), '%s %s' % (sf(span1 * f_r1, 2), V)], 'A',
   r'%d 條波陣面之間只有 %d 個波長：$\lambda=\dfrac{%s}{%d}=%s$ cm，$v=%s\times%s=%s$ %s。%s %s 是把 %s cm 除以 %d（數錯間隔）；%s %s 是除以 %d；%s %s 是把整段距離當作波長。' % (nwf1, nwf1 - 1, sf(span1, 2), nwf1 - 1, sf(lam_r1, 2), sf(f_r1, 1), sf(lam_r1, 2), sf(lam_r1 * f_r1, 2), V, sf(span1 / nwf1 * f_r1, 2), V, sf(span1, 2), nwf1, sf(span1 / (nwf1 - 2) * f_r1, 2), V, nwf1 - 2, sf(span1 * f_r1, 2), V),
   r'%d wavefronts contain only %d wavelengths: $\lambda=\dfrac{%s}{%d}=%s$ cm, $v=%s\times%s=%s$ %s. %s %s divides %s cm by %d (miscounting the gaps); %s %s divides by %d; %s %s takes the whole span as one wavelength.' % (nwf1, nwf1 - 1, sf(span1, 2), nwf1 - 1, sf(lam_r1, 2), sf(f_r1, 1), sf(lam_r1, 2), sf(lam_r1 * f_r1, 2), V, sf(span1 / nwf1 * f_r1, 2), V, sf(span1, 2), nwf1, sf(span1 / (nwf1 - 2) * f_r1, 2), V, nwf1 - 2, sf(span1 * f_r1, 2), V))
VAL.append((lam_r1 * f_r1, 13.0))

ld2, ls2, th2 = 3.0, 2.0, 50.0
ans2 = asind(ls2 / ld2 * sind(th2))
mc(T, 2, r'平面水波由深水區斜射進入淺水區。深水區及淺水區的波長分別為 %s cm 及 %s cm。在深水區，波陣面與分界線的夾角為 %s。在淺水區，波陣面與分界線的夾角是多少？' % (sf(ld2, 2), sf(ls2, 2), dd(th2)),
   r'Plane water waves pass obliquely from a deep region into a shallow region. The wavelengths in the deep and shallow regions are %s cm and %s cm respectively. In the deep region the wavefronts make an angle of %s with the boundary. What angle do the wavefronts make with the boundary in the shallow region?' % (sf(ld2, 2), sf(ls2, 2), dd(th2)),
   dd(ans2), [dd(th2 * ls2 / ld2), dd(90 - ans2), dd(th2)], 'C',
   r'波陣面與分界線的夾角等於傳播方向與法線的夾角。$\dfrac{\sin\theta_d}{\sin\theta_s}=\dfrac{\lambda_d}{\lambda_s}$：$\sin\theta_s=\dfrac{%s}{%s}\sin%s=%s$，$\theta_s=%s$。%s 是直接把角度乘以 $\dfrac{2}{3}$；%s 是混淆了與分界線及與法線的夾角。' % (sf(ls2, 2), sf(ld2, 2), dd(th2), sf(ls2 / ld2 * sind(th2), 3), dd(ans2), dd(th2 * ls2 / ld2), dd(90 - ans2)),
   r'The angle between the wavefronts and the boundary equals the angle between the direction of travel and the normal. $\dfrac{\sin\theta_d}{\sin\theta_s}=\dfrac{\lambda_d}{\lambda_s}$: $\sin\theta_s=\dfrac{%s}{%s}\sin%s=%s$, $\theta_s=%s$. %s multiplies the angle by $\dfrac{2}{3}$ directly; %s confuses the angle with the boundary and that with the normal.' % (sf(ls2, 2), sf(ld2, 2), dd(th2), sf(ls2 / ld2 * sind(th2), 3), dd(ans2), dd(th2 * ls2 / ld2), dd(90 - ans2)))

mcs(T, 2, r'平面水波以斜角由淺水區進入深水區。以下哪些陳述是正確的？\par (1) 水波的波長增加。\par (2) 傳播方向偏離法線。\par (3) 深水區的波陣面比淺水區的密。',
    r'Plane water waves pass obliquely from a shallow region into a deep region. Which of the following statements are correct?\par (1) The wavelength increases.\par (2) The direction of travel bends away from the normal.\par (3) The wavefronts in the deep region are closer together than those in the shallow region.',
    ['1', '12', '13', '123'], '12',
    r'深水波速較大，頻率不變，所以波長增加，(1) 正確；波速增加令傳播方向偏離法線，(2) 正確；波長較長即波陣面較疏，(3) 錯誤。',
    r'The speed is higher in deep water and the frequency is unchanged, so the wavelength increases: (1) is correct. The increase in speed bends the direction away from the normal: (2) is correct. A longer wavelength means the wavefronts are further apart, so (3) is wrong.')

mc(T, 2, r'水波槽底部挖了一個凸透鏡形狀的坑，令該區域的水比四周<b>深</b>（中間最深）。平面水波垂直射向這區域。水波穿過這區域後會怎樣？'.replace('<b>', '').replace('</b>', ''),
   r'A pit shaped like a convex lens is made in the bottom of a ripple tank, so that the water there is deeper than the surroundings (deepest at the centre). Plane water waves are sent straight towards this region. What happens to the waves after passing through it?',
   ('波陣面中間向前凸出，水波發散', 'The wavefronts bulge forward in the middle and the waves diverge.'),
   [('波陣面中間向後凹入，水波會聚', 'The wavefronts are curved backwards in the middle and the waves converge.'),
    ('波陣面保持平直，但波長變長', 'The wavefronts remain straight but the wavelength is longer.'),
    ('波陣面保持平直，但波長變短', 'The wavefronts remain straight but the wavelength is shorter.')], 'C',
   r'中間的水最深，波速最大，波陣面中間的部分走得最快，穿過後中間向前凸出，水波發散（作用像凹透鏡）。若是凸透鏡形的淺水區，結果才是會聚。穿過後回到原來的水深，波長回復原值。'.replace('<b>', ''),
   r'The water is deepest in the middle, so waves are fastest there; the middle of each wavefront gets ahead and bulges forward, and the waves diverge (it acts like a concave lens). A lens-shaped shallow region would make them converge. After passing through, the depth is the original one again, so the wavelength returns to its original value.')

mc(T, 2, r'海浪以斜角向一個平直的沙灘推進，越接近岸邊，海浪的波陣面越接近與岸邊平行。以下哪一項是最適當的解釋？',
   r'Sea waves approach a straight beach at an angle. The closer they get to the shore, the more nearly parallel to the shoreline the wavefronts become. Which of the following is the best explanation?',
   ('越近岸水越淺，波速越小，傳播方向逐漸偏向法線（垂直於岸邊）', 'The water gets shallower near the shore, so the waves slow down and their direction bends gradually towards the normal (perpendicular to the shore).'),
   [('越近岸水越淺，波速越大，傳播方向逐漸偏離法線', 'The water gets shallower near the shore, so the waves speed up and their direction bends away from the normal.'),
    ('越近岸，海浪的頻率越低', 'The frequency of the waves decreases near the shore.'),
    ('海浪被岸邊反射，反射波與入射波疊加', 'The waves are reflected by the shore and superpose with the incident waves.')], 'B',
   r'水深逐漸減少，波速逐漸減小，海浪不斷折射，傳播方向偏向法線，所以波陣面漸漸與岸邊平行。淺水波速較小而不是較大；頻率不變；這是折射而非反射的效果。',
   r'As the depth decreases gradually, the speed decreases gradually and the waves keep refracting towards the normal, so the wavefronts become nearly parallel to the shore. The speed decreases, not increases; the frequency is unchanged; this is a refraction effect, not reflection.')

f_r6, ld_r6, dv_r6 = 12.0, 1.5, 4.0
vd_r6 = f_r6 * ld_r6
ls_r6 = (vd_r6 - dv_r6) / f_r6
mc(T, 2, r'起波器以 %s Hz 振動，平面水波在深水區的波長為 %s cm。水波進入淺水區後，波速減少了 %s %s。淺水區中的波長是多少？' % (sf(f_r6, 2), sf(ld_r6, 2), sf(dv_r6, 2), V),
   r'A vibrator vibrates at %s Hz; the plane water waves in the deep region have wavelength %s cm. In the shallow region the speed is %s %s lower. What is the wavelength in the shallow region?' % (sf(f_r6, 2), sf(ld_r6, 2), sf(dv_r6, 2), V),
   '%s cm' % sf(ls_r6, 3), ['%s cm' % sf((vd_r6 + dv_r6) / f_r6, 3), '%s cm' % sf(ld_r6, 3), '%s cm' % sf(dv_r6 / f_r6, 2)], 'A',
   r'$v_d=%s\times%s=%s$ %s；$v_s=%s-%s=%s$ %s；$\lambda_s=\dfrac{%s}{%s}=%s$ cm。%s cm 誤把波速加了 %s；%s cm 是波長不變的錯誤；%s cm 只用了波速的改變量。' % (sf(f_r6, 2), sf(ld_r6, 2), sf(vd_r6, 2), V, sf(vd_r6, 2), sf(dv_r6, 2), sf(vd_r6 - dv_r6, 2), V, sf(vd_r6 - dv_r6, 2), sf(f_r6, 2), sf(ls_r6, 3), sf((vd_r6 + dv_r6) / f_r6, 3), sf(dv_r6, 2), sf(ld_r6, 2), sf(dv_r6 / f_r6, 2)),
   r'$v_d=%s\times%s=%s$ %s; $v_s=%s-%s=%s$ %s; $\lambda_s=\dfrac{%s}{%s}=%s$ cm. %s cm adds %s to the speed; %s cm assumes the wavelength is unchanged; %s cm uses only the change in speed.' % (sf(f_r6, 2), sf(ld_r6, 2), sf(vd_r6, 2), V, sf(vd_r6, 2), sf(dv_r6, 2), sf(vd_r6 - dv_r6, 2), V, sf(vd_r6 - dv_r6, 2), sf(f_r6, 2), sf(ls_r6, 3), sf((vd_r6 + dv_r6) / f_r6, 3), sf(dv_r6, 2), sf(ld_r6, 2), sf(dv_r6 / f_r6, 2)))

mcs(T, 2, r'平面水波以斜角由深水區進入淺水區。假設水波的波速只由水深決定。若把起波器的頻率加倍，以下哪些陳述是正確的？\par (1) 淺水區的波長減半。\par (2) 水波在淺水區的折射角不變。\par (3) 水波在深水區的波速加倍。',
    r'Plane water waves pass obliquely from a deep region into a shallow region. Assume the wave speed depends only on the water depth. If the vibrator frequency is doubled, which of the following statements are correct?\par (1) The wavelength in the shallow region is halved.\par (2) The angle of refraction in the shallow region is unchanged.\par (3) The speed of the waves in the deep region is doubled.',
    ['1', '12', '23', '123'], '12',
    r'波速只由水深決定，所以兩區的波速都不變，(3) 錯。$\lambda=\dfrac{v}{f}$，頻率加倍，兩區的波長都減半，(1) 正確。$\dfrac{\sin\theta_d}{\sin\theta_s}=\dfrac{v_d}{v_s}$ 不變，所以折射角不變，(2) 正確。',
    r'The speed depends only on the depth, so neither speed changes: (3) is wrong. $\lambda=\dfrac{v}{f}$, so doubling $f$ halves both wavelengths: (1) is correct. $\dfrac{\sin\theta_d}{\sin\theta_s}=\dfrac{v_d}{v_s}$ is unchanged, so the angle of refraction is unchanged: (2) is correct.')

vs_h, vd_h, th_h = 15.0, 25.0, 40.0
s_h = vd_h / vs_h * sind(th_h)
assert s_h > 1
mc(T, 3, r'水波在淺水區及深水區的波速分別為 %s %s 及 %s %s。平面水波在淺水區中以 %s 的入射角射向與深水區的分界。假設水波在分界上的折射遵守與光相同的定律（$\dfrac{\sin\theta_1}{\sin\theta_2}=\dfrac{v_1}{v_2}$）。以下哪一項最能描述結果？' % (sf(vs_h, 2), V, sf(vd_h, 2), V, dd(th_h)),
   r'The speeds of water waves in a shallow region and a deep region are %s %s and %s %s respectively. Plane water waves in the shallow region strike the boundary with the deep region at an angle of incidence of %s. Assume that the refraction of water waves at the boundary obeys the same law as light ($\dfrac{\sin\theta_1}{\sin\theta_2}=\dfrac{v_1}{v_2}$). Which of the following best describes the result?' % (sf(vs_h, 2), V, sf(vd_h, 2), V, dd(th_h)),
   ('水波不能進入深水區，全部被反射回淺水區', 'The waves cannot enter the deep region and are all reflected back into the shallow region.'),
   [('水波進入深水區，折射角為 %s' % dd(asind(vs_h / vd_h * sind(th_h))), 'The waves enter the deep region with an angle of refraction of %s.' % dd(asind(vs_h / vd_h * sind(th_h)))),
    ('水波進入深水區，傳播方向不變', 'The waves enter the deep region without changing direction.'),
    ('水波沿分界線傳播，折射角為 90%s' % DEG, 'The waves travel along the boundary with an angle of refraction of 90%s.' % DEG)], 'D',
   r'$\sin\theta_d=\dfrac{v_d}{v_s}\sin\theta_s=\dfrac{%s}{%s}\sin%s=%s>1$，沒有折射角，水波不能進入深水區，發生全反射（與光由玻璃射向空氣的情況相似；臨界角 $=\sin^{-1}\dfrac{%s}{%s}=%s$）。%s 是把波速比倒轉了。' % (sf(vd_h, 2), sf(vs_h, 2), dd(th_h), sf(s_h, 3), sf(vs_h, 2), sf(vd_h, 2), dd(asind(vs_h / vd_h)), dd(asind(vs_h / vd_h * sind(th_h)))),
   r'$\sin\theta_d=\dfrac{v_d}{v_s}\sin\theta_s=\dfrac{%s}{%s}\sin%s=%s>1$, so there is no angle of refraction; the waves cannot enter the deep region and are totally reflected (like light going from glass to air; critical angle $=\sin^{-1}\dfrac{%s}{%s}=%s$). %s inverts the speed ratio.' % (sf(vd_h, 2), sf(vs_h, 2), dd(th_h), sf(s_h, 3), sf(vs_h, 2), sf(vd_h, 2), dd(asind(vs_h / vd_h)), dd(asind(vs_h / vd_h * sind(th_h)))))

mcs(T, 3, r'水波槽中有一條兩邊平行的淺水帶，兩旁都是深度相同的深水區。平面水波以斜角由深水區射入淺水帶，再由另一邊射出到深水區。以下哪些陳述是正確的？\par (1) 射出後的傳播方向與射入前的平行。\par (2) 射出後的波長與射入前的相同。\par (3) 在淺水帶中，波陣面比在深水區的密。',
    r'A ripple tank has a shallow strip with parallel sides, with deep water of the same depth on both sides. Plane water waves pass obliquely from the deep water into the strip and then out into the deep water on the other side. Which of the following statements are correct?\par (1) The direction of travel after leaving the strip is parallel to that before entering.\par (2) The wavelength after leaving is the same as before entering.\par (3) The wavefronts in the strip are closer together than in the deep water.',
    ['2', '12', '13', '123'], '123',
    r'兩邊深水區的水深相同，波速相同，頻率不變，所以波長回復原值，(2) 正確。射入時偏向法線，射出時以相同比例偏離法線，兩條分界平行，所以射出方向與原方向平行（只有側移），(1) 正確。淺水帶波速較小，波長較短，波陣面較密，(3) 正確。',
    r'The deep water on both sides has the same depth, hence the same speed; the frequency is unchanged, so the wavelength returns to its original value: (2) is correct. The waves bend towards the normal on entering and away by the same amount on leaving; with parallel boundaries the final direction is parallel to the original (only shifted sideways): (1) is correct. The speed in the strip is lower, so the wavelength is shorter and the wavefronts are closer: (3) is correct.')

l1_h3, s_h3, l2_h3 = 2.0, 4.0, 1.2
t1_h3 = asind(l1_h3 / s_h3); t2_h3 = asind(l2_h3 / s_h3)
mc(T, 3, r'平面水波由深水區斜射進入淺水區。在分界線上，每條波陣面與分界線的交點相距 %s cm。深水區及淺水區的波長分別為 %s cm 及 %s cm。在淺水區，水波的傳播方向與法線的夾角是多少？' % (sf(s_h3, 2), sf(l1_h3, 2), sf(l2_h3, 2)),
   r'Plane water waves pass obliquely from a deep region into a shallow region. Along the boundary, adjacent wavefronts meet the boundary at points %s cm apart. The wavelengths in the deep and shallow regions are %s cm and %s cm respectively. In the shallow region, what angle does the direction of travel make with the normal?' % (sf(s_h3, 2), sf(l1_h3, 2), sf(l2_h3, 2)),
   dd(t2_h3), [dd(t1_h3 * l2_h3 / l1_h3), dd(t1_h3), dd(asind(l2_h3 / l1_h3))], 'A',
   r'相鄰波陣面在分界上的交點相距 $s$，則 $\sin\theta=\dfrac{\lambda}{s}$。深水區：$\sin\theta_d=\dfrac{%s}{%s}$，$\theta_d=%s$；淺水區：$\sin\theta_s=\dfrac{%s}{%s}=%s$，$\theta_s=%s$。%s 是把角度按波長比例縮小；%s 是深水區的角度；%s 是誤用 $\sin\theta=\dfrac{\lambda_s}{\lambda_d}$。' % (sf(l1_h3, 2), sf(s_h3, 2), dd(t1_h3), sf(l2_h3, 2), sf(s_h3, 2), sf(l2_h3 / s_h3, 2), dd(t2_h3), dd(t1_h3 * l2_h3 / l1_h3), dd(t1_h3), dd(asind(l2_h3 / l1_h3))),
   r'If adjacent wavefronts meet the boundary $s$ apart, then $\sin\theta=\dfrac{\lambda}{s}$. Deep: $\sin\theta_d=\dfrac{%s}{%s}$, $\theta_d=%s$; shallow: $\sin\theta_s=\dfrac{%s}{%s}=%s$, $\theta_s=%s$. %s scales the angle by the wavelength ratio; %s is the angle in deep water; %s wrongly uses $\sin\theta=\dfrac{\lambda_s}{\lambda_d}$.' % (sf(l1_h3, 2), sf(s_h3, 2), dd(t1_h3), sf(l2_h3, 2), sf(s_h3, 2), sf(l2_h3 / s_h3, 2), dd(t2_h3), dd(t1_h3 * l2_h3 / l1_h3), dd(t1_h3), dd(asind(l2_h3 / l1_h3))))

vd_h4, a1_h4, a2_h4, f_h4 = 20.0, 45.0, 30.0, 8.0
vs_h4 = vd_h4 * sind(a2_h4) / sind(a1_h4)
ls_h4 = vs_h4 / f_h4
mc(T, 3, r'起波器以 %s Hz 振動，平面水波在深水區以 %s %s 傳播，並以 %s 的入射角進入淺水區，折射角為 %s。淺水區中的波長是多少？' % (sf(f_h4, 1), sf(vd_h4, 2), V, dd(a1_h4), dd(a2_h4)),
   r'A vibrator vibrates at %s Hz. Plane water waves travel at %s %s in the deep region and enter a shallow region at an angle of incidence of %s; the angle of refraction is %s. What is the wavelength in the shallow region?' % (sf(f_h4, 1), sf(vd_h4, 2), V, dd(a1_h4), dd(a2_h4)),
   '%s cm' % sf(ls_h4, 3), ['%s cm' % sf(vd_h4 * sind(a1_h4) / sind(a2_h4) / f_h4, 3), '%s cm' % sf(vd_h4 / f_h4, 3), '%s cm' % sf(vd_h4 / f_h4 * a2_h4 / a1_h4, 3)], 'C',
   r'$\dfrac{v_d}{v_s}=\dfrac{\sin%s}{\sin%s}$，$v_s=%s\times\dfrac{\sin%s}{\sin%s}=%s$ %s；$\lambda_s=\dfrac{%s}{%s}=%s$ cm。%s cm 把正弦比倒轉；%s cm 是深水區的波長；%s cm 直接用角度之比代替正弦之比。' % (dd(a1_h4), dd(a2_h4), sf(vd_h4, 2), dd(a2_h4), dd(a1_h4), sf(vs_h4, 3), V, sf(vs_h4, 3), sf(f_h4, 1), sf(ls_h4, 3), sf(vd_h4 * sind(a1_h4) / sind(a2_h4) / f_h4, 3), sf(vd_h4 / f_h4, 3), sf(vd_h4 / f_h4 * a2_h4 / a1_h4, 3)),
   r'$\dfrac{v_d}{v_s}=\dfrac{\sin%s}{\sin%s}$, so $v_s=%s\times\dfrac{\sin%s}{\sin%s}=%s$ %s and $\lambda_s=\dfrac{%s}{%s}=%s$ cm. %s cm inverts the sine ratio; %s cm is the wavelength in deep water; %s cm uses the ratio of angles instead of sines.' % (dd(a1_h4), dd(a2_h4), sf(vd_h4, 2), dd(a2_h4), dd(a1_h4), sf(vs_h4, 3), V, sf(vs_h4, 3), sf(f_h4, 1), sf(ls_h4, 3), sf(vd_h4 * sind(a1_h4) / sind(a2_h4) / f_h4, 3), sf(vd_h4 / f_h4, 3), sf(vd_h4 / f_h4 * a2_h4 / a1_h4, 3)))

# ---- SQ ----
f_rq1, ld_rq1, ls_rq1 = 10.0, 2.0, 1.4
sq(T, 1, r'圖中顯示平面水波由水波槽的深水區垂直射入淺水區（俯視圖，不按比例）。起波器以 %s Hz 振動。深水區及淺水區的波長分別為 %s cm 及 %s cm。' % (sf(f_rq1, 2), sf(ld_rq1, 2), sf(ls_rq1, 2)),
   r'The figure shows plane water waves travelling from the deep region of a ripple tank into the shallow region at normal incidence (top view, not to scale). The vibrator vibrates at %s Hz. The wavelengths in the deep and shallow regions are %s cm and %s cm respectively.' % (sf(f_rq1, 2), sf(ld_rq1, 2), sf(ls_rq1, 2)),
   [P(1, 2, r'求水波在深水區的波速。', r'Find the speed of the waves in the deep region.',
      r'$v=%s\times%s=%s$ %s \quad 1' % (sf(f_rq1, 2), sf(ld_rq1, 2), sf(f_rq1 * ld_rq1, 2), V), r'$v=%s\times%s=%s$ %s \quad 1' % (sf(f_rq1, 2), sf(ld_rq1, 2), sf(f_rq1 * ld_rq1, 2), V), '1'),
    P(1, 2, r'求水波在淺水區的波速。', r'Find the speed of the waves in the shallow region.',
      r'$v=%s\times%s=%s$ %s \quad 1' % (sf(f_rq1, 2), sf(ls_rq1, 2), sf(f_rq1 * ls_rq1, 2), V), r'$v=%s\times%s=%s$ %s \quad 1' % (sf(f_rq1, 2), sf(ls_rq1, 2), sf(f_rq1 * ls_rq1, 2), V), '1'),
    P(1, 2, r'把起波器的頻率改為 15 Hz（各區波速不變）。求淺水區中的波長。', r'The vibrator frequency is changed to 15 Hz (speeds unchanged). Find the wavelength in the shallow region.',
      r'$\lambda=\dfrac{%s}{15}=%s$ cm \quad 1' % (sf(f_rq1 * ls_rq1, 2), sf(f_rq1 * ls_rq1 / 15, 2)), r'$\lambda=\dfrac{%s}{15}=%s$ cm \quad 1' % (sf(f_rq1 * ls_rq1, 2), sf(f_rq1 * ls_rq1 / 15, 2)), '1'),
    P(1, 2, r'水波越過分界時，哪一個物理量保持不變？', r'Which quantity stays unchanged when the waves cross the boundary?',
      r'頻率 \quad 1', r'Frequency \quad 1', '1')],
   **refrfigs(0, 0.7, 0.49, lamlab=('%s cm' % sf(ld_rq1, 2), '%s cm' % sf(ls_rq1, 2))))

th_q2, ld_q2, k_q2 = 50.0, 2.5, 0.7
ls_q2 = ld_q2 * k_q2
t2_q2 = asind(k_q2 * sind(th_q2))
sq(T, 2, r'圖中顯示平面水波由深水區斜射進入淺水區（俯視圖，不按比例），入射角為 %s。深水區的波長為 %s cm。水波在淺水區的波速是深水區的 %s 倍。' % (dd(th_q2), sf(ld_q2, 2), sf(k_q2, 1)),
   r'The figure shows plane water waves passing obliquely from a deep region into a shallow region (top view, not to scale). The angle of incidence is %s. The wavelength in the deep region is %s cm. The speed in the shallow region is %s times that in the deep region.' % (dd(th_q2), sf(ld_q2, 2), sf(k_q2, 1)),
   [P(1, 2, r'求淺水區中的波長。', r'Find the wavelength in the shallow region.',
      r'$\lambda_s=%s\times%s=%s$ cm \quad 1' % (sf(k_q2, 1), sf(ld_q2, 2), sf(ls_q2, 3)), r'$\lambda_s=%s\times%s=%s$ cm \quad 1' % (sf(k_q2, 1), sf(ld_q2, 2), sf(ls_q2, 3)), '1'),
    P(2, 3, r'求折射角 $\theta$。', r'Find the angle of refraction $\theta$.',
      r'$\dfrac{\sin%s}{\sin\theta}=\dfrac{v_d}{v_s}=\dfrac{1}{%s}$ \quad 1M\\ $\sin\theta=%s$，$\theta=%s$ \quad 1A' % (dd(th_q2), sf(k_q2, 1), sf(k_q2 * sind(th_q2), 3), dd(t2_q2)),
      r'$\dfrac{\sin%s}{\sin\theta}=\dfrac{v_d}{v_s}=\dfrac{1}{%s}$ \quad 1M\\ $\sin\theta=%s$, $\theta=%s$ \quad 1A' % (dd(th_q2), sf(k_q2, 1), sf(k_q2 * sind(th_q2), 3), dd(t2_q2)), '1M+1A'),
    P(2, 3, r'解釋為何水波進入淺水區後傳播方向會改變。', r'Explain why the direction of travel changes when the waves enter the shallow region.',
      r'每條波陣面的一端先到達分界，進入淺水區後速率減小。 \quad 1\\ 波陣面其餘部分仍以較高速率前進，所以波陣面轉向，傳播方向偏向法線。 \quad 1',
      r'One end of each wavefront reaches the boundary first and slows down in the shallow water. \quad 1\\ The rest of the wavefront still moves faster, so the wavefront turns and the direction bends towards the normal. \quad 1', '1+1')],
   **refrfigs(th_q2, 0.7, 0.7 * k_q2, angs=(dd(th_q2), r'$\theta$'), lamlab=('%s cm' % sf(ld_q2, 2), '')))

sq(T, 2, r'一名學生要用水波槽演示水波的折射。',
   r'A student wants to demonstrate the refraction of water waves using a ripple tank.',
   [P(2, 3, r'描述學生應如何在水波槽中造出一個淺水區，以及應怎樣擺放，才可觀察到水波的傳播方向改變。', r'Describe how the student should make a shallow region in the tank, and how it should be placed so that a change in the direction of travel can be observed.',
      r'在水波槽底放一塊平板玻璃（或膠板），令其上方的水較淺。 \quad 1\\ 把玻璃板的邊緣放成與入射的直線波陣面成一斜角（不是平行）。 \quad 1',
      r'Place a flat glass (or plastic) plate on the bottom of the tank so that the water above it is shallower. \quad 1\\ Place the edge of the plate at an angle to the incoming straight wavefronts (not parallel to them). \quad 1', '1+1'),
    P(2, 3, r'學生拍下照片後，在淺水區由第 1 條至第 9 條波陣面量得 10.0 cm。起波器頻率為 6.0 Hz。求水波在淺水區的波速。', r'From a photograph, the student measures 10.0 cm from the 1st to the 9th wavefront in the shallow region. The vibrator frequency is 6.0 Hz. Find the speed of the waves in the shallow region.',
      r'$\lambda=\dfrac{10.0}{8}=1.25$ cm \quad 1M\\ $v=6.0\times1.25=7.5$ %s \quad 1A' % V, r'$\lambda=\dfrac{10.0}{8}=1.25$ cm \quad 1M\\ $v=6.0\times1.25=7.5$ %s \quad 1A' % V, '1M+1A'),
    P(2, 3, r'若學生把玻璃板換成一塊較厚的玻璃板（淺水區更淺），預測水波在淺水區中的波長及傳播方向的改變。', r'If the student replaces the plate with a thicker one (making the shallow region even shallower), predict the changes in the wavelength and the direction of travel in the shallow region.',
      r'水更淺，波速更小，波長更短。 \quad 1\\ 傳播方向更偏向法線（折射角更小）。 \quad 1',
      r'Shallower water gives an even lower speed, so the wavelength is shorter. \quad 1\\ The direction bends even more towards the normal (smaller angle of refraction). \quad 1', '1+1')])
VAL.append((6.0 * 10.0 / 8, 7.5))

dep4 = [0.5, 1.0, 1.5, 2.0]
lam4 = [1.1, 1.6, 1.9, 2.2]
f_r4 = 10.0
v_r4 = [f_r4 * l for l in lam4]
t2_r4 = asind(v_r4[0] / v_r4[-1] * sind(40.0))
sq(T, 2, r'一名學生在水波槽中改變水深 $d$，量度頻率為 %s Hz 的水波的波長 $\lambda$，結果如下表所示。' % sf(f_r4, 2),
   r'A student varies the water depth $d$ in a ripple tank and measures the wavelength $\lambda$ of water waves of frequency %s Hz. The results are shown in the table.' % sf(f_r4, 2),
   [P(2, 3, r'計算每個水深的波速。', r'Calculate the wave speed for each depth.',
      r'$v=f\lambda$ \quad 1M\\ %s %s \quad 1A' % ('、'.join(sf(v, 2) for v in v_r4), V), r'$v=f\lambda$ \quad 1M\\ %s %s \quad 1A' % (', '.join(sf(v, 2) for v in v_r4), V), '1M+1A'),
    P(1, 2, r'根據結果，水深怎樣影響水波的波速？', r'According to the results, how does the water depth affect the wave speed?',
      r'水越深，波速越大（但不成正比）。 \quad 1', r'The deeper the water, the higher the speed (but not proportional). \quad 1', '1'),
    P(2, 3, r'平面水波由水深 2.0 cm 的區域以 40%s 的入射角射入水深 0.5 cm 的區域。求折射角。' % DEG, r'Plane water waves pass from a region of depth 2.0 cm into a region of depth 0.5 cm at an angle of incidence of 40%s. Find the angle of refraction.' % DEG,
      r'$\dfrac{\sin40^\circ}{\sin\theta}=\dfrac{%s}{%s}$ \quad 1M\\ $\theta=%s$ \quad 1A' % (sf(v_r4[-1], 2), sf(v_r4[0], 2), dd(t2_r4)),
      r'$\dfrac{\sin40^\circ}{\sin\theta}=\dfrac{%s}{%s}$ \quad 1M\\ $\theta=%s$ \quad 1A' % (sf(v_r4[-1], 2), sf(v_r4[0], 2), dd(t2_r4)), '1M+1A')],
   **tabfig([('$d$ / cm', ['%.1f' % x for x in dep4]), (r'$\lambda$ / cm', ['%.1f' % x for x in lam4])],
            [('$d$ / cm', ['%.1f' % x for x in dep4]), (r'$\lambda$ / cm', ['%.1f' % x for x in lam4])], hw=1.6))

LENS = {'zh': ('淺水區', '（凸透鏡形玻璃板）'), 'en': ('shallow region', '(convex-lens-shaped plate)')}


def lensfig(L):
    b = PIC + r'\draw (-3.6,-2.1) rectangle (5.3,2.1);'
    b += r'\fill[gray!20] (0,0) ellipse (0.55 and 1.75); \draw[thick] (0,0) ellipse (0.55 and 1.75);'
    for x in (-3.2, -2.6, -2.0, -1.4):
        b += r'\draw[line width=0.9pt] (%.2f,-2.0) -- (%.2f,2.0);' % (x, x)
    b += ray(-3.45, -1.55, -2.2, -1.55, 'thick')
    b += r'\draw (0.4,1.2) -- (1.1,1.6) node[right,align=left,font=\footnotesize] {%s\\%s};' % LENS[L]
    return b + END


sq(T, 2, r'在水波槽底放一塊凸透鏡形的玻璃板（中間最厚），令該處形成中間最淺的淺水區。平面水波由左方垂直射向這區域，如圖所示（俯視圖）。',
   r'A glass plate shaped like a convex lens (thickest at the centre) is placed on the bottom of a ripple tank, forming a shallow region that is shallowest at the centre. Plane water waves travel from the left towards this region, as shown (top view).',
   [P(2, 3, r'描述水波穿過淺水區後波陣面的形狀，並加以解釋。', r'Describe the shape of the wavefronts after passing through the shallow region, and explain.',
      r'中間的水最淺，波速最小，波陣面中間的部分落後於兩邊。 \quad 1\\ 穿過後波陣面變成向前凹的弧形，水波向一點會聚。 \quad 1',
      r'The water is shallowest at the centre, so the speed is lowest there and the middle of each wavefront lags behind the edges. \quad 1\\ After passing through, the wavefronts are curved (concave forwards) and the waves converge towards a point. \quad 1', '1+1'),
    P(1, 2, r'在淺水區右方，哪裏的水面振動最劇烈？', r'Where to the right of the shallow region does the water vibrate most strongly?',
      r'在水波會聚的焦點附近。 \quad 1', r'Near the point (focus) where the waves converge. \quad 1', '1'),
    P(1, 2, r'若改用同樣形狀但較薄的玻璃板（淺水區較深），上述位置會怎樣移動？', r'If a thinner plate of the same shape is used (the shallow region is deeper), how does that position move?',
      r'向右移（離淺水區較遠），因為波速差別較小，波陣面彎曲較少。 \quad 1', r'It moves to the right (further from the region), because the difference in speed is smaller and the wavefronts curve less. \quad 1', '1')],
   fig_zh=lensfig('zh'), fig_en=lensfig('en'))

d9a, n9a, d9b, n9b, f9 = 8.0, 5, 7.5, 6, 9.0
l9a, l9b = d9a / (n9a - 1), d9b / (n9b - 1)
sq(T, 2, r'圖中顯示平面水波由深水區垂直進入淺水區（俯視圖，不按比例）。一名學生量得深水區由第 1 條至第 %d 條波陣面相距 %s cm，淺水區由第 1 條至第 %d 條波陣面相距 %s cm。起波器以 %s Hz 振動。' % (n9a, sf(d9a, 2), n9b, sf(d9b, 2), sf(f9, 1)),
   r'The figure shows plane water waves passing from a deep region into a shallow region at normal incidence (top view, not to scale). A student measures that the 1st to the %dth wavefront in the deep region span %s cm, and the 1st to the %dth wavefront in the shallow region span %s cm. The vibrator vibrates at %s Hz.' % (n9a, sf(d9a, 2), n9b, sf(d9b, 2), sf(f9, 1)),
   [P(2, 3, r'求兩區的波長。', r'Find the wavelengths in the two regions.',
      r'深水：$\dfrac{%s}{%d}=%s$ cm \quad 1\\ 淺水：$\dfrac{%s}{%d}=%s$ cm \quad 1' % (sf(d9a, 2), n9a - 1, sf(l9a, 2), sf(d9b, 2), n9b - 1, sf(l9b, 2)),
      r'Deep: $\dfrac{%s}{%d}=%s$ cm \quad 1\\ Shallow: $\dfrac{%s}{%d}=%s$ cm \quad 1' % (sf(d9a, 2), n9a - 1, sf(l9a, 2), sf(d9b, 2), n9b - 1, sf(l9b, 2)), '1+1'),
    P(1, 2, r'求深水區與淺水區的波速之比。', r'Find the ratio of the speed in the deep region to that in the shallow region.',
      r'$\dfrac{v_d}{v_s}=\dfrac{%s}{%s}=\dfrac{4}{3}$（約 %s） \quad 1' % (sf(l9a, 2), sf(l9b, 2), sf(l9a / l9b, 3)), r'$\dfrac{v_d}{v_s}=\dfrac{%s}{%s}=\dfrac{4}{3}$ (about %s) \quad 1' % (sf(l9a, 2), sf(l9b, 2), sf(l9a / l9b, 3)), '1'),
    P(1, 2, r'求水波在淺水區的波速。', r'Find the speed of the waves in the shallow region.',
      r'$v_s=%s\times%s=%s$ %s \quad 1' % (sf(f9, 1), sf(l9b, 2), sf(f9 * l9b, 3), V), r'$v_s=%s\times%s=%s$ %s \quad 1' % (sf(f9, 1), sf(l9b, 2), sf(f9 * l9b, 3), V), '1')],
   **refrfigs(0, 0.6, 0.45, ray_on=True))
VAL.append((l9a / l9b, 4 / 3))

sq(T, 1, r'平面水波由深水區垂直進入淺水區。', r'Plane water waves pass from a deep region into a shallow region at normal incidence.',
   [P(3, 3, r'水波的 (i) 波速、(ii) 波長及 (iii) 頻率分別怎樣改變？', r'How do (i) the speed, (ii) the wavelength and (iii) the frequency of the waves change?',
      r'(i) 減小 \quad 1\\ (ii) 減小 \quad 1\\ (iii) 不變 \quad 1', r'(i) decreases \quad 1\\ (ii) decreases \quad 1\\ (iii) unchanged \quad 1', '1+1+1'),
    P(1, 2, r'為何水波的頻率不會改變？', r'Why does the frequency of the waves not change?',
      r'頻率由波源（起波器）決定；分界兩邊每秒通過的波陣面數目必須相同。 \quad 1', r'The frequency is fixed by the source (vibrator); the same number of wavefronts must cross the boundary each second on both sides. \quad 1', '1'),
    P(1, 2, r'水波的傳播方向會否改變？', r'Does the direction of travel change?',
      r'不會（垂直入射時方向不變）。 \quad 1', r'No (at normal incidence the direction is unchanged). \quad 1', '1')])

vdeep, ldeep, lnear = 6.0, 12.0, 5.0
fsea = vdeep / ldeep
sq(T, 1, r'在大海中，海浪的波速為 %s %s，波長為 %s m。海浪以斜角向一個平直的海灘推進。' % (sf(vdeep, 2), VM, sf(ldeep, 2)),
   r'In the open sea, waves travel at %s %s with wavelength %s m. The waves approach a straight beach at an angle.' % (sf(vdeep, 2), VM, sf(ldeep, 2)),
   [P(2, 3, r'解釋為何海浪接近岸邊時，波陣面會漸漸與岸邊平行。', r'Explain why the wavefronts gradually become parallel to the shore as the waves approach it.',
      r'越近岸邊水越淺，海浪的波速越小。 \quad 1\\ 海浪不斷折射，傳播方向偏向法線（垂直於岸邊），所以波陣面漸與岸邊平行。 \quad 1',
      r'The water gets shallower towards the shore, so the waves slow down. \quad 1\\ The waves keep refracting towards the normal (perpendicular to the shore), so the wavefronts become parallel to the shore. \quad 1', '1+1'),
    P(2, 3, r'在近岸處海浪的波長為 %s m。求海浪在該處的波速。' % sf(lnear, 2), r'Near the shore the wavelength is %s m. Find the speed of the waves there.' % sf(lnear, 2),
      r'$f=\dfrac{%s}{%s}=%s$ Hz（不變） \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(vdeep, 2), sf(ldeep, 2), sf(fsea, 2), sf(fsea, 2), sf(lnear, 2), sf(fsea * lnear, 2), VM),
      r'$f=\dfrac{%s}{%s}=%s$ Hz (unchanged) \quad 1M\\ $v=%s\times%s=%s$ %s \quad 1A' % (sf(vdeep, 2), sf(ldeep, 2), sf(fsea, 2), sf(fsea, 2), sf(lnear, 2), sf(fsea * lnear, 2), VM), '1M+1A')])
VAL.append((fsea * lnear, 2.5))

th_q5, ls_q5, ld_q5 = 25.0, 1.2, 2.0
t2_q5 = asind(ld_q5 / ls_q5 * sind(th_q5))
tc_q5 = asind(ls_q5 / ld_q5)
sq(T, 3, r'圖中顯示平面水波由淺水區斜射進入深水區（俯視圖，不按比例），入射角為 %s。淺水區及深水區的波長分別為 %s cm 及 %s cm。' % (dd(th_q5), sf(ls_q5, 2), sf(ld_q5, 2)),
   r'The figure shows plane water waves passing obliquely from a shallow region into a deep region (top view, not to scale). The angle of incidence is %s. The wavelengths in the shallow and deep regions are %s cm and %s cm respectively.' % (dd(th_q5), sf(ls_q5, 2), sf(ld_q5, 2)),
   [P(2, 3, r'求折射角 $\theta$。', r'Find the angle of refraction $\theta$.',
      r'$\dfrac{\sin%s}{\sin\theta}=\dfrac{%s}{%s}$ \quad 1M\\ $\sin\theta=%s$，$\theta=%s$ \quad 1A' % (dd(th_q5), sf(ls_q5, 2), sf(ld_q5, 2), sf(ld_q5 / ls_q5 * sind(th_q5), 3), dd(t2_q5)),
      r'$\dfrac{\sin%s}{\sin\theta}=\dfrac{%s}{%s}$ \quad 1M\\ $\sin\theta=%s$, $\theta=%s$ \quad 1A' % (dd(th_q5), sf(ls_q5, 2), sf(ld_q5, 2), sf(ld_q5 / ls_q5 * sind(th_q5), 3), dd(t2_q5)), '1M+1A'),
    P(1, 2, r'為何水波進入深水區後偏離法線？', r'Why do the waves bend away from the normal in the deep region?',
      r'深水區的波速較大（波長較長）。 \quad 1', r'The wave speed is higher in deep water (longer wavelength). \quad 1', '1'),
    P(2, 3, r'學生逐漸增大入射角。假設水波在分界上的折射遵守與光相同的定律。求臨界角（即折射角剛好為 90%s 時的入射角），並描述入射角大於臨界角時水波的情況。' % DEG, r'The student gradually increases the angle of incidence. Assume that the refraction of water waves at the boundary obeys the same law as light. Find the critical angle (the angle of incidence at which the angle of refraction is just 90%s), and describe what happens to the waves when the angle of incidence is larger than the critical angle.' % DEG,
      r'$\sin\theta_c=\dfrac{%s}{%s}$，$\theta_c=%s$ \quad 1\\ 入射角大於臨界角時，水波不能進入深水區，全部反射回淺水區（全反射）。 \quad 1' % (sf(ls_q5, 2), sf(ld_q5, 2), dd(tc_q5)),
      r'$\sin\theta_c=\dfrac{%s}{%s}$, $\theta_c=%s$ \quad 1\\ For angles larger than the critical angle the waves cannot enter the deep region and are all reflected back into the shallow region (total reflection). \quad 1' % (sf(ls_q5, 2), sf(ld_q5, 2), dd(tc_q5)), '1+1')],
   **refrfigs(th_q5, 0.5, 0.5 * ld_q5 / ls_q5, deep_left=False, angs=(dd(th_q5), r'$\theta$')))

s_q8, ld_q8, k_q8 = 3.0, 2.4, 0.6
ls_q8 = ld_q8 * k_q8
t1_q8, t2_q8 = asind(ld_q8 / s_q8), asind(ls_q8 / s_q8)
sq(T, 3, r'圖中顯示平面水波由深水區斜射進入淺水區（俯視圖，不按比例）。深水區的波長為 %s cm，相鄰波陣面與分界線的交點相距 %s cm。水波在淺水區的波速是深水區的 %s 倍。' % (sf(ld_q8, 2), sf(s_q8, 2), sf(k_q8, 1)),
   r'The figure shows plane water waves passing obliquely from a deep region into a shallow region (top view, not to scale). The wavelength in the deep region is %s cm, and adjacent wavefronts meet the boundary at points %s cm apart. The speed in the shallow region is %s times that in the deep region.' % (sf(ld_q8, 2), sf(s_q8, 2), sf(k_q8, 1)),
   [P(1, 2, r'求淺水區中的波長。', r'Find the wavelength in the shallow region.',
      r'$\lambda_s=%s\times%s=%s$ cm \quad 1' % (sf(k_q8, 1), sf(ld_q8, 2), sf(ls_q8, 3)), r'$\lambda_s=%s\times%s=%s$ cm \quad 1' % (sf(k_q8, 1), sf(ld_q8, 2), sf(ls_q8, 3)), '1'),
    P(2, 3, r'求入射角 $\theta_1$。', r'Find the angle of incidence $\theta_1$.',
      r'$\sin\theta_1=\dfrac{\lambda_d}{s}=\dfrac{%s}{%s}$ \quad 1M\\ $\theta_1=%s$ \quad 1A' % (sf(ld_q8, 2), sf(s_q8, 2), dd(t1_q8)),
      r'$\sin\theta_1=\dfrac{\lambda_d}{s}=\dfrac{%s}{%s}$ \quad 1M\\ $\theta_1=%s$ \quad 1A' % (sf(ld_q8, 2), sf(s_q8, 2), dd(t1_q8)), '1M+1A'),
    P(2, 3, r'求折射角 $\theta_2$。', r'Find the angle of refraction $\theta_2$.',
      r'$\sin\theta_2=\dfrac{%s}{%s}=%s$（或 $\sin\theta_2=%s\sin\theta_1$） \quad 1M\\ $\theta_2=%s$ \quad 1A' % (sf(ls_q8, 3), sf(s_q8, 2), sf(ls_q8 / s_q8, 2), sf(k_q8, 1), dd(t2_q8)),
      r'$\sin\theta_2=\dfrac{%s}{%s}=%s$ (or $\sin\theta_2=%s\sin\theta_1$) \quad 1M\\ $\theta_2=%s$ \quad 1A' % (sf(ls_q8, 3), sf(s_q8, 2), sf(ls_q8 / s_q8, 2), sf(k_q8, 1), dd(t2_q8)), '1M+1A')],
   **refrfigs(t1_q8, 0.62, 0.62 * k_q8, angs=(r'$\theta_1$', r'$\theta_2$')))

# ---- S ----
v1r, l1r, l2r = 21.0, 2.8, 2.0
S(T, 1, 2, 3, r'水波在深水區的波速為 %s %s，波長為 %s cm。水波進入淺水區後波長變為 %s cm。求水波在淺水區的波速。' % (sf(v1r, 2), V, sf(l1r, 2), sf(l2r, 2)),
  r'Water waves in a deep region travel at %s %s with wavelength %s cm. In a shallow region the wavelength becomes %s cm. Find the speed of the waves in the shallow region.' % (sf(v1r, 2), V, sf(l1r, 2), sf(l2r, 2)),
  r'$\dfrac{v_s}{v_d}=\dfrac{\lambda_s}{\lambda_d}$ \quad 1M\\ $v_s=%s\times\dfrac{%s}{%s}=%s$ %s \quad 1A' % (sf(v1r, 2), sf(l2r, 2), sf(l1r, 2), sf(v1r * l2r / l1r, 2), V),
  r'$\dfrac{v_s}{v_d}=\dfrac{\lambda_s}{\lambda_d}$ \quad 1M\\ $v_s=%s\times\dfrac{%s}{%s}=%s$ %s \quad 1A' % (sf(v1r, 2), sf(l2r, 2), sf(l1r, 2), sf(v1r * l2r / l1r, 2), V))
VAL.append((v1r * l2r / l1r, 15.0))

S(T, 1, 2, 2, r'起波器以 6.0 Hz 振動，水波在淺水區的波速為 9.0 %s。求淺水區中相鄰兩條波陣面的距離。' % V,
  r'A vibrator vibrates at 6.0 Hz and the water waves travel at 9.0 %s in a shallow region. Find the distance between adjacent wavefronts in the shallow region.' % V,
  r'$\lambda=\dfrac{v}{f}=\dfrac{9.0}{6.0}$ \quad 1M\\ $=1.5$ cm \quad 1A', r'$\lambda=\dfrac{v}{f}=\dfrac{9.0}{6.0}$ \quad 1M\\ $=1.5$ cm \quad 1A')

th3r, v3a, v3b = 40.0, 25.0, 18.0
t3r = asind(v3b / v3a * sind(th3r))
S(T, 2, 3, 4, r'平面水波在深水區以 %s %s 傳播，以 %s 的入射角進入淺水區，淺水區的波速為 %s %s。求折射角。' % (sf(v3a, 2), V, dd(th3r), sf(v3b, 2), V),
  r'Plane water waves travel at %s %s in a deep region and enter a shallow region at an angle of incidence of %s. The speed in the shallow region is %s %s. Find the angle of refraction.' % (sf(v3a, 2), V, dd(th3r), sf(v3b, 2), V),
  r'$\dfrac{\sin\theta_d}{\sin\theta_s}=\dfrac{v_d}{v_s}$ \quad 1M\\ $\sin\theta_s=\dfrac{%s}{%s}\sin%s=%s$ \quad 1M\\ $\theta_s=%s$ \quad 1A' % (sf(v3b, 2), sf(v3a, 2), dd(th3r), sf(v3b / v3a * sind(th3r), 3), dd(t3r)),
  r'$\dfrac{\sin\theta_d}{\sin\theta_s}=\dfrac{v_d}{v_s}$ \quad 1M\\ $\sin\theta_s=\dfrac{%s}{%s}\sin%s=%s$ \quad 1M\\ $\theta_s=%s$ \quad 1A' % (sf(v3b, 2), sf(v3a, 2), dd(th3r), sf(v3b / v3a * sind(th3r), 3), dd(t3r)))

span4, n4r, k4r = 9.0, 7, 1.6
l4r = span4 / (n4r - 1)
S(T, 2, 3, 4, r'在水波槽的淺水區中，由第 1 條至第 %d 條相連的波陣面相距 %s cm。水波在深水區的波速是淺水區的 %s 倍。求深水區中的波長。' % (n4r, sf(span4, 2), sf(k4r, 2)),
  r'In the shallow region of a ripple tank, the 1st to the %dth of a series of consecutive wavefronts span %s cm. The speed in the deep region is %s times that in the shallow region. Find the wavelength in the deep region.' % (n4r, sf(span4, 2), sf(k4r, 2)),
  r'%d 條波陣面之間有 %d 個波長：$\lambda_s=\dfrac{%s}{%d}=%s$ cm \quad 1M\\ 頻率不變，$\lambda\propto v$ \quad 1M\\ $\lambda_d=%s\times%s=%s$ cm \quad 1A' % (n4r, n4r - 1, sf(span4, 2), n4r - 1, sf(l4r, 2), sf(k4r, 2), sf(l4r, 2), sf(k4r * l4r, 2)),
  r'%d wavefronts contain %d wavelengths: $\lambda_s=\dfrac{%s}{%d}=%s$ cm \quad 1M\\ The frequency is unchanged, so $\lambda\propto v$ \quad 1M\\ $\lambda_d=%s\times%s=%s$ cm \quad 1A' % (n4r, n4r - 1, sf(span4, 2), n4r - 1, sf(l4r, 2), sf(k4r, 2), sf(l4r, 2), sf(k4r * l4r, 2)))
VAL.append((k4r * l4r, 2.4))

a5r, b5r, l5r = 55.0, 35.0, 1.4
ld5r = l5r * sind(a5r) / sind(b5r)
S(T, 2, 2, 3, r'平面水波由深水區以 %s 的入射角進入淺水區，折射角為 %s。淺水區中的波長為 %s cm。求深水區中的波長。' % (dd(a5r), dd(b5r), sf(l5r, 2)),
  r'Plane water waves pass from a deep region into a shallow region at an angle of incidence of %s; the angle of refraction is %s. The wavelength in the shallow region is %s cm. Find the wavelength in the deep region.' % (dd(a5r), dd(b5r), sf(l5r, 2)),
  r'$\dfrac{\lambda_d}{\lambda_s}=\dfrac{\sin%s}{\sin%s}$ \quad 1M\\ $\lambda_d=%s\times\dfrac{\sin%s}{\sin%s}=%s$ cm \quad 1A' % (dd(a5r), dd(b5r), sf(l5r, 2), dd(a5r), dd(b5r), sf(ld5r, 3)),
  r'$\dfrac{\lambda_d}{\lambda_s}=\dfrac{\sin%s}{\sin%s}$ \quad 1M\\ $\lambda_d=%s\times\dfrac{\sin%s}{\sin%s}=%s$ cm \quad 1A' % (dd(a5r), dd(b5r), sf(l5r, 2), dd(a5r), dd(b5r), sf(ld5r, 3)))

w6, f6r, ld6, ls6 = 7.2, 8.0, 2.5, 1.5
extra6 = w6 / (f6r * ls6) - w6 / (f6r * ld6)
VAL.append((round(extra6, 6), 0.24))
S(T, 3, 3, 4, r'水波槽中有一條寬 %s cm 的淺水帶，兩旁是深水區。頻率為 %s Hz 的平面水波垂直穿過淺水帶。深水區及淺水帶的波長分別為 %s cm 及 %s cm。與整個區域都是深水比較，波陣面穿過這 %s cm 要多花多少時間？' % (sf(w6, 2), sf(f6r, 2), sf(ld6, 2), sf(ls6, 2), sf(w6, 2)),
  r'A ripple tank has a shallow strip %s cm wide with deep water on both sides. Plane water waves of frequency %s Hz cross the strip at normal incidence. The wavelengths in the deep water and in the strip are %s cm and %s cm respectively. Compared with the case where the whole region is deep, how much longer does a wavefront take to cross these %s cm?' % (sf(w6, 2), sf(f6r, 2), sf(ld6, 2), sf(ls6, 2), sf(w6, 2)),
  r'$v_s=%s\times%s=%s$ %s，$v_d=%s\times%s=%s$ %s \quad 1M\\ $t_s=\dfrac{%s}{%s}=%s$ s，$t_d=\dfrac{%s}{%s}=%s$ s \quad 1M\\ 多花 $%s$ s \quad 1A' % (sf(f6r, 2), sf(ls6, 2), sf(f6r * ls6, 2), V, sf(f6r, 2), sf(ld6, 2), sf(f6r * ld6, 2), V, sf(w6, 2), sf(f6r * ls6, 2), sf(w6 / (f6r * ls6), 2), sf(w6, 2), sf(f6r * ld6, 2), sf(w6 / (f6r * ld6), 2), sf(extra6, 2)),
  r'$v_s=%s\times%s=%s$ %s, $v_d=%s\times%s=%s$ %s \quad 1M\\ $t_s=\dfrac{%s}{%s}=%s$ s, $t_d=\dfrac{%s}{%s}=%s$ s \quad 1M\\ Extra time $=%s$ s \quad 1A' % (sf(f6r, 2), sf(ls6, 2), sf(f6r * ls6, 2), V, sf(f6r, 2), sf(ld6, 2), sf(f6r * ld6, 2), V, sf(w6, 2), sf(f6r * ls6, 2), sf(w6 / (f6r * ls6), 2), sf(w6, 2), sf(f6r * ld6, 2), sf(w6 / (f6r * ld6), 2), sf(extra6, 2)))


# ---------------- 度數符號：數學式內的 $^\circ$ 改為 ^\circ ----------------
def _fixdeg(t):
    out, i = [], 0
    while True:
        j = t.find('$^\\circ$', i)
        if j < 0:
            out.append(t[i:]); break
        before = t[:j].replace('\\$', '')
        out.append(t[i:j])
        out.append('^\\circ' if before.count('$') % 2 == 1 else '$^\\circ$')
        i = j + len('$^\\circ$')
    return ''.join(out)


def _walk(o):
    if isinstance(o, str):
        return o if o.lstrip().startswith('\\begin{tikzpicture}') else _fixdeg(o)
    if isinstance(o, list):
        return [_walk(x) for x in o]
    if isinstance(o, dict):
        return {k: _walk(v) for k, v in o.items()}
    return o


Q[:] = [_walk(q) for q in Q]
CHECK[:] = [(_walk(o), _walk(c), l) for o, c, l in CHECK]


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('pattern', 'MC'): 17, ('pattern', 'SQ'): 10, ('pattern', 'S'): 7,
                           ('standing', 'MC'): 17, ('standing', 'SQ'): 10, ('standing', 'S'): 7,
                           ('refr', 'MC'): 16, ('refr', 'SQ'): 10, ('refr', 'S'): 6}), cnt
    for opts, correct, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == correct, (opts, correct, letter)
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        elif q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '上題' not in txt and '以上皆' not in txt and '<br' not in txt, i
    for got, exp in VAL:
        assert abs(got - exp) < 1e-6 * max(1, abs(exp)), (got, exp)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
