# C2 新題 批次 C2-b6：全內反射的應用（光纖、稜鏡、鑽石、感應器）及視深
import math
import random
import re
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次不用溫度計及燈泡，按要求保留 import）

TOPICS = {
    'app': {'zh': '全內反射的應用', 'en': 'Applications of total internal reflection'},
    'depth': {'zh': '視深', 'en': 'Apparent depth'},
}

C_LIGHT = 3.00e8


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
    """科學記數：a\\times10^{b}（不含 $），四捨五入。"""
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def a1(x):
    """角度取一位小數。"""
    return sf(x, 3) if x >= 10 else sf(x, 2)


def sind(x):
    return math.sin(math.radians(x))


def cosd(x):
    return math.cos(math.radians(x))


def tand(x):
    return math.tan(math.radians(x))


def asind(x):
    return math.degrees(math.asin(x))


def atand(x):
    return math.degrees(math.atan(x))


def crit(n1, n2=1.0):
    return asind(n2 / n1)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'core': '纖芯', 'clad': '包層', 'air': '空氣', 'water': '水', 'glass': '玻璃', 'normal': '法線', 'eye': '眼',
           'oil': '油', 'coin': '硬幣', 'image': '像', 'obj': '物體', 'led': '光源', 'det': '光偵測器', 'liquid': '液體',
           'axis': '光纖的軸', 'finger': '手指', 'ridge': '指紋凸紋', 'camera': '攝影機', 'drop': '雨點', 'screen': '擋風玻璃',
           'block': '耦合塊', 'tube': '潛望鏡管', 'notscale': '（不按比例）', 'pin': '大頭針', 'spin': '搜索針', 'fish': '魚',
           'bird': '翠鳥', 'mark': '記號', 'tank': '水缸', 'plastic': '塑膠棒', 'diamond': '鑽石', 'level': '液面',
           'mirror': '平面鏡'},
    'en': {'core': 'core', 'clad': 'cladding', 'air': 'air', 'water': 'water', 'glass': 'glass', 'normal': 'normal', 'eye': 'eye',
           'oil': 'oil', 'coin': 'coin', 'image': 'image', 'obj': 'object', 'led': 'light source', 'det': 'detector', 'liquid': 'liquid',
           'axis': 'axis of fibre', 'finger': 'finger', 'ridge': 'ridges', 'camera': 'camera', 'drop': 'raindrop', 'screen': 'windscreen',
           'block': 'coupling block', 'tube': 'periscope tube', 'notscale': '(not to scale)', 'pin': 'pin', 'spin': 'search pin', 'fish': 'fish',
           'bird': 'kingfisher', 'mark': 'mark', 'tank': 'tank', 'plastic': 'plastic rod', 'diamond': 'diamond', 'level': 'liquid level',
           'mirror': 'plane mirror'},
}


def ray(x1, y1, x2, y2, opt='thick', arrow=True):
    if not arrow:
        return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def path(pts, opt='thick'):
    b = ''
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        b += ray(x1, y1, x2, y2, opt)
    return b


def dashed(x1, y1, x2, y2, opt='dashed'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)


def arc(cx, cy, a1_, a2_, r, lab=None, lr=None, opt=''):
    """以 (cx,cy) 為圓心，由角 a1_ 畫到 a2_（度）的弧，標籤放在中間角。"""
    x1, y1 = cx + r * cosd(a1_), cy + r * sind(a1_)
    b = r'\draw[%s] (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (opt, x1, y1, a1_, a2_, r)
    if lab:
        m = (a1_ + a2_) / 2
        lr = lr or r + 0.32
        b += r'\node[inner sep=0pt] at (%.3f,%.3f) {%s};' % (cx + lr * cosd(m), cy + lr * sind(m), lab)
    return b


def dimv(x, y1, y2, lab=None, pos='right'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x, y1, x, y2)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def dimh(x1, x2, y, lab=None, pos='below'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x1, y, x2, y)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def eye(x, y, look=180, s=1.0):
    """簡單眼睛符號：眼睛望向 look 方向（度）。"""
    b = r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.1f,scale=%.2f]' % (x, y, look - 180, s)
    b += r'\draw[line width=0.6pt] (0.28,0.16) .. controls (0.12,0.16) and (0.02,0.07) .. (0,0) .. controls (0.02,-0.07) and (0.12,-0.16) .. (0.28,-0.16);'
    b += r'\draw[line width=0.6pt] (0.05,0.08) arc[start angle=150,end angle=210,radius=0.16];'
    b += r'\fill (0.07,0) circle (0.035);'
    return b + r'\end{scope}'


# ---------- 光線追蹤（多邊形稜鏡）----------
def _norm(v):
    L = math.hypot(*v)
    return (v[0] / L, v[1] / L)


def trace(poly, n_in, n_out, p0, d0, nmax=8, out_len=1.6):
    """由 p0 沿 d0 射向多邊形。回傳 (點列, 事件列)。事件：(點, 'in'/'tir'/'out', 入射角, 法線方向)。"""
    pts = [p0]
    ev = []
    p, d = p0, _norm(d0)
    inside = False
    N = len(poly)
    # 多邊形方向（逆時針為正）
    area = sum(poly[i][0] * poly[(i + 1) % N][1] - poly[(i + 1) % N][0] * poly[i][1] for i in range(N))
    for _ in range(nmax):
        best = None
        for i in range(N):
            a, b = poly[i], poly[(i + 1) % N]
            ex, ey = b[0] - a[0], b[1] - a[1]
            den = d[0] * ey - d[1] * ex
            if abs(den) < 1e-12:
                continue
            t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den
            u = ((a[0] - p[0]) * d[1] - (a[1] - p[1]) * d[0]) / den
            if t > 1e-7 and -1e-9 <= u <= 1 + 1e-9 and (best is None or t < best[0]):
                best = (t, i)
        if best is None:
            break
        t, i = best
        q = (p[0] + t * d[0], p[1] + t * d[1])
        a, b = poly[i], poly[(i + 1) % N]
        ex, ey = _norm((b[0] - a[0], b[1] - a[1]))
        nout = (ey, -ex) if area > 0 else (-ey, ex)   # 向外法線
        Nn = nout if (d[0] * nout[0] + d[1] * nout[1]) < 0 else (-nout[0], -nout[1])
        cosi = -(d[0] * Nn[0] + d[1] * Nn[1])
        ang = math.degrees(math.acos(max(-1, min(1, cosi))))
        n1, n2 = (n_in, n_out) if inside else (n_out, n_in)
        eta = n1 / n2
        k = 1 - eta ** 2 * (1 - cosi ** 2)
        pts.append(q)
        if k < 0:
            d = (d[0] + 2 * cosi * Nn[0], d[1] + 2 * cosi * Nn[1])
            ev.append((q, 'tir', ang, Nn))
        else:
            c = eta * cosi - math.sqrt(k)
            d = _norm((eta * d[0] + c * Nn[0], eta * d[1] + c * Nn[1]))
            ev.append((q, 'out' if inside else 'in', ang, Nn))
            inside = not inside
            if not inside:
                pts.append((q[0] + out_len * d[0], q[1] + out_len * d[1]))
                break
        p = q
    return pts, ev


def poly_draw(poly, names=None, fill='gray!12', namesep=0.28):
    b = r'\draw[thick,fill=%s] %s -- cycle;' % (fill, ' -- '.join('(%.3f,%.3f)' % v for v in poly))
    if names:
        cx = sum(v[0] for v in poly) / len(poly)
        cy = sum(v[1] for v in poly) / len(poly)
        for v, nm in zip(poly, names):
            if not nm:
                continue
            dx, dy = _norm((v[0] - cx, v[1] - cy))
            b += r'\node at (%.3f,%.3f) {%s};' % (v[0] + namesep * dx, v[1] + namesep * dy, nm)
    return b


def normals_at(ev, kinds=('tir', 'in', 'out'), L=0.55, skip=()):
    b = ''
    for j, (q, k, ang, Nn) in enumerate(ev):
        if k in kinds and j not in skip and ang > 0.5:
            b += dashed(q[0] - L * Nn[0], q[1] - L * Nn[1], q[0] + L * Nn[0], q[1] + L * Nn[1])
    return b


# ---------- 光纖 ----------
def fibre(L, dth=14, W=8.4, h=0.42, cw=0.32, entry=None, ncore=None, nclad=None, P=None, axis=False,
          theta_lab=None, xstart=0.0, drop=None, endtext=True, bare=False, upto=None):
    """筆直光纖（側視，不按比例）。dth：圖中光線與軸的角。entry=(空氣入射角(圖), 標籤)。
    P=(第幾次反射, 標籤, 入射角標籤)。theta_lab：在起點標示光線與軸的角。drop：在上表面第幾個反射點放水滴。"""
    t = LAB[L]
    b = PIC
    if bare:
        cw = 0.0
        b += r'\fill[gray!12] (0,%.3f) rectangle (%.3f,%.3f);' % (-h, W, h)
        b += r'\draw[thick] (0,%.3f) -- (%.3f,%.3f) (0,%.3f) -- (%.3f,%.3f) (0,%.3f) -- (0,%.3f);' % (h, W, h, -h, W, -h, -h, h)
    else:
        b += r'\fill[gray!22] (0,%.3f) rectangle (%.3f,%.3f) (0,%.3f) rectangle (%.3f,%.3f);' % (h, W, h + cw, -h - cw, W, -h)
        b += r'\draw[thick] (0,%.3f) -- (%.3f,%.3f) (0,%.3f) -- (%.3f,%.3f);' % (h + cw, W, h + cw, -h - cw, W, -h - cw)
        b += r'\draw (0,%.3f) -- (%.3f,%.3f) (0,%.3f) -- (%.3f,%.3f);' % (h, W, h, -h, W, -h)
        b += r'\draw[thick] (0,%.3f) -- (0,%.3f);' % (-h - cw, h + cw)
    if axis:
        b += r'\draw[densely dotted] (%.3f,0) -- (%.3f,0);' % (-0.3 if not entry else 0, W)
    # 光線
    x, y, s = xstart, 0.0, 1
    pts = [(x, y)]
    bounces = []
    while True:
        dx = (h - s * y) / tand(dth) if s * y < h else 2 * h / tand(dth)
        nx = x + (s * h - y) / (s * tand(dth))
        if nx > W - 0.05:
            ny = y + s * (W - 0.05 - x) * tand(dth)
            pts.append((W - 0.05, ny))
            break
        x, y = nx, s * h
        pts.append((x, y))
        bounces.append((x, y))
        s = -s
    if upto:
        pts = pts[:upto + 1]
    b += path(pts)
    if entry:
        ang, lab = entry
        Lr = 1.7
        sx, sy = -Lr * cosd(ang), -Lr * sind(ang)
        b += ray(sx, sy, 0, 0)
        b += dashed(-1.5, 0, 0.9, 0)
        b += arc(0, 0, 180, 180 + ang, 0.75, lab, 1.15)
    if theta_lab:
        b += r'\draw[densely dotted] (%.3f,0) -- (%.3f,0);' % (xstart, xstart + 1.6) if not axis else ''
        b += arc(xstart, 0, 0, dth, 1.05, theta_lab, 1.38)
    if P:
        k, plab, ilab = P
        px, py = bounces[k]
        sgn = 1 if py > 0 else -1
        b += dashed(px, py - sgn * 0.95, px, py + sgn * 0.3)
        b += r'\fill (%.3f,%.3f) circle (1.5pt);' % (px, py)
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % ('above right' if sgn > 0 else 'below right', px, py + sgn * cw, plab)
        if ilab:
            # 入射線來自左方，與法線（向下）的夾角
            a0 = 270 if sgn > 0 else 90
            a_in = a0 - sgn * (90 - dth)
            lo, hi = sorted((a0, a_in))
            b += arc(px, py, lo, hi, 0.62, ilab, 0.92)
    if drop is not None:
        dxp, dyp = bounces[drop]
        if dyp < 0:
            dxp, dyp = bounces[drop + 1]
        b += r'\draw[thick,fill=gray!45] (%.3f,%.3f) arc[start angle=180,end angle=0,radius=0.42] -- cycle;' % (dxp - 0.42, h + cw)
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (dxp, h + cw + 0.42, t['water'])
        b += dashed(dxp, dyp - 0.9, dxp, dyp + 0.25)
    if bare and endtext:
        b += r'\node[right] at (%.3f,0) {%s};' % (W + 0.1, (t['glass'] + '（$n=%s$）' % ncore) if L == 'zh' else (t['glass'] + ' ($n=%s$)' % ncore))
        b += r'\node[right] at (%.3f,%.3f) {%s};' % (W + 0.1, h + 0.25, t['air'])
    elif endtext:
        cl = t['clad'] + ('（$n=%s$）' % nclad if nclad and L == 'zh' else (' ($n=%s$)' % nclad if nclad else ''))
        co = t['core'] + ('（$n=%s$）' % ncore if ncore and L == 'zh' else (' ($n=%s$)' % ncore if ncore else ''))
        b += r'\node[right] at (%.3f,%.3f) {%s};' % (W + 0.1, h + cw / 2, cl)
        b += r'\node[right] at (%.3f,0) {%s};' % (W + 0.1, co)
        b += r'\node[right] at (%.3f,%.3f) {%s};' % (W + 0.1, -h - cw / 2, cl)
    if entry:
        b += r'\node[above] at (-1.1,0.45) {%s};' % t['air']
    return b + END, bounces


def fibre_fig(L, **k):
    return fibre(L, **k)[0]


# ---------- 稜鏡 ----------
def rt_prism(s=3.0, rot=0, x0=0.0, y0=0.0):
    """等腰直角稜鏡：直角在 (0,0)，兩直角邊沿 +x、+y，旋轉 rot 度。"""
    P = [(0, 0), (s, 0), (0, s)]
    c, sn = cosd(rot), sind(rot)
    return [(x0 + x * c - y * sn, y0 + x * sn + y * c) for x, y in P]


def prism_fig(L, poly, n_in, n_out, p0, d0, names=None, normals=True, out_len=1.6, extra='', fill='gray!12',
              arcs=(), medium=None, mbox=None, nmax=8, stop=None):
    b = PIC
    if medium:
        x1, y1, x2, y2 = mbox
        b += r'\fill[gray!8] (%.2f,%.2f) rectangle (%.2f,%.2f); \draw (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x1, y1, x2, y2, x1, y1, x2, y2)
        b += r'\node[above left] at (%.2f,%.2f) {%s};' % (x2, y1, medium)
    b += poly_draw(poly, names, fill)
    pts, ev = trace(poly, n_in, n_out, p0, d0, nmax=nmax, out_len=out_len)
    if stop:
        pts, ev = pts[:stop + 1], ev[:stop]
    if normals:
        b += normals_at(ev, kinds=('tir',) if normals is True else normals)
    b += path(pts)
    for a in arcs:
        b += a
    return b + extra + END, pts, ev


Q = []
CHECK = []
_RNG = random.Random(2606)
_USED = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
STORD = ['1', '2', '3', '12', '13', '23', '123']


def _pick():
    m = min(_USED.values())
    c = [k for k in 'ABCD' if _USED[k] == m]
    return _RNG.choice(c)


def mc(T, diff, zh, en, correct, wrong, why_zh, why_en, stmt=False, letter=None, **kw):
    """correct / wrong：字串或 (中, 英)。stmt=True：判斷題，選項按 (1)(2)(3) 次序排列。"""
    if stmt:
        keys = [correct] + list(wrong)
        keys.sort(key=STORD.index)
        opts = [st(k) for k in keys]
        letter = 'ABCD'[keys.index(correct)]
        correct = st(correct)
    else:
        letter = letter or _pick()
        opts = list(wrong)
        opts.insert('ABCD'.index(letter), correct)
    _USED[letter] += 1
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en}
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


def sq(T, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(T, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def deg(x):
    """角度文字：x°（一位小數）。"""
    return '%s°' % a1(x)


def table(rows, hw=3.0, cw=1.5, rh=0.62):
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


def grid_graph(nx, ny, xper, yper, xlab, ylab, pts=(), lines=(), xfmt='%.0f', yfmt='%.0f', labels=()):
    """方格紙：1 cm 大格、0.2 cm 小格（正方形）。"""
    b = r'\begin{tikzpicture}[font=\small]'
    b += r'\draw[step=0.2,gray!35,very thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[step=1,gray!80,thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.1f,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.1f);' % (nx + 0.6, ny + 0.6)
    for i in range(0, nx + 1):
        b += r'\draw (%d,0) -- (%d,-0.1) node[below,font=\scriptsize] {%s};' % (i, i, xfmt % (i * xper))
    for j in range(1, ny + 1):
        b += r'\draw (0,%d) -- (-0.1,%d) node[left,font=\scriptsize] {%s};' % (j, j, yfmt % (j * yper))
    b += r'\node[below] at (%.1f,-0.55) {%s};' % (nx / 2, xlab)
    b += r'\node[above right] at (0,%.1f) {%s};' % (ny + 0.6, ylab)
    for x, y in pts:
        X, Y = x / xper, y / yper
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.12,0.12) (%.3f,%.3f) -- ++(-0.12,0.12) (%.3f,%.3f) -- ++(0.12,-0.12) (%.3f,%.3f) -- ++(-0.12,-0.12);' % ((X, Y) * 4)
    for (x1, y1), (x2, y2) in lines:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xper, y1 / yper, x2 / xper, y2 / yper)
    for x, y, lab in labels:
        b += r'\node[fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (x / xper, y / yper, lab)
    return b + r'\end{tikzpicture}'


# ---------- 視深圖 ----------
def pool(L, Hd=2.2, n=1.33, xs=(0.45, 0.8), x0=0.0, top='air', bottom='water', dlab=None, olab='O', ilab='I',
         show_image=True, eye_pos=True, W=(-1.6, 4.6), up_len=2.0, coin=False, ext=True, angles=None, from_above=False):
    """物體 O 在液面下 Hd（圖中單位）。由 O 射到液面 x0+xs 的光線折射入上方介質，向後延長交於像 I。
    from_above=True：物體在空氣中（液面上方 Hd），由下方水中觀看。"""
    t = LAB[L]
    b = PIC
    xl, xr = W
    depth_box = Hd + 0.55
    if not from_above:
        b += r'\fill[gray!14] (%.2f,0) rectangle (%.2f,%.2f);' % (xl, xr, -depth_box)
        b += r'\draw[thick] (%.2f,0) -- (%.2f,0);' % (xl, xr)
        b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (xl, -depth_box, xr, -depth_box)
        b += r'\node[below left,inner sep=3pt] at (%.2f,0) {%s};' % (xr, t[bottom])
        b += r'\node[above left,inner sep=3pt] at (%.2f,0) {%s};' % (xr, t[top])
        Ox, Oy = x0, -Hd
        if coin:
            b += r'\fill (%.3f,%.3f) ellipse (0.22 and 0.06);' % (Ox, Oy)
        else:
            b += r'\fill (%.3f,%.3f) circle (2pt);' % (Ox, Oy)
        b += r'\node[%s,inner sep=%dpt] at (%.3f,%.3f) {%s};' % ('below' if dlab else 'left', 6 if coin else 4, Ox, Oy, olab)
        img = []
        for x in xs:
            i = atand(x / Hd)
            r = asind(n * sind(i))
            b += ray(Ox, Oy, x0 + x, 0)
            ex, ey = x0 + x + up_len * sind(r), up_len * cosd(r)
            b += ray(x0 + x, 0, ex, ey)
            # 像：延長線與 x=x0 的交點（垂直觀看時）或兩條延長線的交點
            img.append((x0 + x, sind(r), cosd(r)))
        (xa, sa, ca), (xb, sb, cb) = img
        # 解 xa - ta*sa = xb - tb*sb ; -ta*ca = -tb*cb
        # ta = tb*cb/ca -> xa - tb*cb*sa/ca = xb - tb*sb
        tb_ = (xb - xa) / (sb - cb * sa / ca)
        ta_ = tb_ * cb / ca
        Ix, Iy = xa - ta_ * sa, -ta_ * ca
        if show_image:
            if ext:
                b += dashed(xa, 0, Ix, Iy) + dashed(xb, 0, Ix, Iy)
            b += r'\fill[white] (%.3f,%.3f) circle (2pt); \draw (%.3f,%.3f) circle (2pt);' % (Ix, Iy, Ix, Iy)
            b += r'\node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (Ix, Iy, ilab)
        if eye_pos:
            mx = (xa + xb) / 2 + (up_len + 0.25) * (sa + sb) / 2
            my = (up_len + 0.25) * (ca + cb) / 2
            ang = math.degrees(math.atan2(-(ca + cb), -(sa + sb)))
            b += eye(mx, my, ang, 1.1)
        if dlab:
            b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (Ox - 0.3, Oy, Ox - 1.1, Oy)
            b += dimv(Ox - 0.95, Oy, 0, dlab, 'left')
        if angles:
            ia, ra = angles
            xa_ = x0 + xs[-1]
            i_ = atand(xs[-1] / Hd)
            r_ = asind(n * sind(i_))
            b += dashed(xa_, -0.9, xa_, 1.0)
            if ia:
                b += arc(xa_, 0, 270 - i_, 270, 0.75, ia, 1.35)
            if ra:
                b += arc(xa_, 0, 90 - r_, 90, 0.75, ra, 1.12)
        return b + END, (Ix, Iy)
    else:
        b += r'\fill[gray!14] (%.2f,0) rectangle (%.2f,%.2f);' % (xl, xr, -2.6)
        b += r'\draw[thick] (%.2f,0) -- (%.2f,0);' % (xl, xr)
        b += r'\node[below left,inner sep=3pt] at (%.2f,0) {%s};' % (xr, t[bottom])
        b += r'\node[above left,inner sep=3pt] at (%.2f,0) {%s};' % (xr, t[top])
        Ox, Oy = x0, Hd
        b += r'\fill (%.3f,%.3f) circle (2pt); \node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (Ox, Oy, Ox, Oy, olab)
        img = []
        for x in xs:
            i = atand(x / Hd)
            r = asind(sind(i) / n)
            b += ray(Ox, Oy, x0 + x, 0)
            ex, ey = x0 + x + up_len * sind(r), -up_len * cosd(r)
            b += ray(x0 + x, 0, ex, ey)
            img.append((x0 + x, sind(r), cosd(r)))
        (xa, sa, ca), (xb, sb, cb) = img
        tb_ = (xb - xa) / (sb - cb * sa / ca)
        ta_ = tb_ * cb / ca
        Ix, Iy = xa - ta_ * sa, ta_ * ca
        if show_image:
            b += dashed(xa, 0, Ix, Iy) + dashed(xb, 0, Ix, Iy)
            b += r'\fill[white] (%.3f,%.3f) circle (2pt); \draw (%.3f,%.3f) circle (2pt);' % (Ix, Iy, Ix, Iy)
            b += r'\node[right,inner sep=4pt] at (%.3f,%.3f) {%s};' % (Ix, Iy, ilab)
        if eye_pos:
            mx = (xa + xb) / 2 + (up_len + 0.25) * (sa + sb) / 2
            my = -(up_len + 0.25) * (ca + cb) / 2
            ang = math.degrees(math.atan2((ca + cb), -(sa + sb)))
            b += eye(mx, my, ang, 1.1)
        if dlab:
            b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (Ox - 0.3, Oy, Ox - 1.1, Oy)
            b += dimv(Ox - 0.95, 0, Oy, dlab, 'left')
        return b + END, (Ix, Iy)


def pool_fig(L, **k):
    return pool(L, **k)[0]


# ---------- 其他應用圖 ----------
def periscope(L, n=1.50, names=True):
    """潛望鏡：管內兩塊 45° 直角稜鏡。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick] (0,0) -- (0,5.2) -- (1.6,5.2) -- (1.6,4.0) (0,1.2) -- (0,0) -- (1.6,0) -- (1.6,0) ;'
    b += r'\draw[thick] (1.6,1.2) -- (1.6,4.0);'
    b += r'\draw[thick] (0,4.0) -- (0,1.2);'
    # 上稜鏡：斜面由 (0,3.6) 到 (1.6,5.2)，直角在 (0,5.2)
    up = [(0.0, 5.2), (0.0, 3.6), (1.6, 3.6)]
    lo = [(0.0, 1.6), (1.6, 1.6), (1.6, 0.0)]
    # 開口
    b += r'\fill[white] (-0.05,3.7) rectangle (0.05,5.1); \fill[white] (1.55,0.1) rectangle (1.65,1.5);'
    b += poly_draw(up) + poly_draw(lo)
    p1, e1 = trace(up, n, 1.0, (-1.8, 4.3), (1, 0), out_len=0.01)
    seg = p1[:-1]
    p2, e2 = trace(lo, n, 1.0, seg[-1], (0, -1), out_len=1.8)
    allp = seg + p2[1:]
    b += path(allp)
    b += normals_at(e1, ('tir',), 0.5) + normals_at(e2, ('tir',), 0.5)
    if names:
        b += r'\node[left] at (-0.1,3.3) {%s};' % t['tube']
    lx, ly = allp[-1]
    b += eye(lx + 0.15, ly, 180, 1.1)
    b += r'\draw[thick] (-2.0,3.95) -- (-2.0,4.65) (-2.2,4.65) -- (-2.0,4.95) -- (-1.8,4.65);'
    return b + END


def sensor(L, n=1.50, nout=1.0, wet=False):
    """液位感應器：玻璃棒下端是 90° 尖錐（截面為 45° 斜面）。"""
    t = LAB[L]
    poly = [(0, 0), (1.0, -1.0), (2.0, 0), (2.0, 3.0), (0, 3.0)]
    b = PIC
    lev = 0.9 if wet else -1.6
    if wet:
        b += r'\fill[gray!18] (-1.4,-1.6) rectangle (3.4,%.2f);' % lev
        b += r'\draw[thick] (-1.4,%.2f) -- (3.4,%.2f);' % (lev, lev)
        b += r'\node[below left] at (3.4,%.2f) {%s};' % (lev, t['liquid'])
    b += r'\draw[thick] (-1.4,1.8) -- (-1.4,-1.6) -- (3.4,-1.6) -- (3.4,1.8);'
    b += poly_draw(poly, fill='white' if wet else 'gray!12')
    if wet:
        b += r'\fill[gray!18] (0,0) -- (1.0,-1.0) -- (2.0,0) -- (2.0,0.9) -- (0,0.9) -- cycle;'
        b += r'\fill[gray!12] (0,0.9) rectangle (2.0,3.0);'
        b += poly_draw(poly, fill='none')
        b += r'\draw[thick] (-1.4,%.2f) -- (0,%.2f) (2.0,%.2f) -- (3.4,%.2f);' % (lev, lev, lev, lev)
    pts, ev = trace(poly, n, nout, (0.5, 4.0), (0, -1), out_len=1.0)
    b += path(pts)
    b += normals_at(ev, ('tir', 'out'), 0.45)
    b += r'\draw[thick,fill=white] (0.15,4.0) rectangle (0.85,4.5); \node[left] at (0.12,4.25) {%s};' % t['led']
    b += r'\draw[thick,fill=white] (1.15,4.0) rectangle (1.85,4.5); \node[right] at (1.88,4.25) {%s};' % t['det']
    b += r'\node[right] at (2.05,2.4) {%s};' % t['glass']
    return b + END, ev


def sensor_fig(L, **k):
    return sensor(L, **k)[0]


def rain(L, ang=48, drop=False):
    """雨水感應器：光源經耦合塊進入擋風玻璃，以 ang 射到外表面。"""
    t = LAB[L]
    T = 0.8
    b = PIC
    b += r'\fill[gray!12] (-3.6,0) rectangle (3.6,%.2f); \draw[thick] (-3.6,0) -- (3.6,0) (-3.6,%.2f) -- (3.6,%.2f);' % (T, T, T)
    b += r'\node[right] at (3.6,%.2f) {%s};' % (T / 2, t['screen'])
    b += r'\node[above] at (-2.9,%.2f) {%s};' % (T, t['air'])
    # 反射點在 (0,T)；入射方向與法線夾 ang
    # 簡化：耦合塊為梯形 (-2.4,0)-(2.4,0)-(1.5,-1.3)-(-1.5,-1.3)，光源及偵測器在斜面外
    blk = [(-2.5, 0), (2.5, 0), (1.3, -1.25), (-1.3, -1.25)]
    b += r'\draw[thick,fill=gray!12] %s -- cycle;' % ' -- '.join('(%.3f,%.3f)' % v for v in blk)
    b += r'\node at (0,-0.85) {%s};' % t['block']
    # 光線：由 (0,T) 反推
    def hit_line(px, py, ux, uy, A, B):
        ex_, ey_ = B[0] - A[0], B[1] - A[1]
        den = ux * ey_ - uy * ex_
        tt = ((A[0] - px) * ey_ - (A[1] - py) * ex_) / den
        return px + tt * ux, py + tt * uy
    pL = hit_line(0, T, -sind(ang), -cosd(ang), blk[3], blk[0])
    pR = hit_line(0, T, sind(ang), -cosd(ang), blk[1], blk[2])
    srcx, srcy = pL[0] - 0.9 * sind(ang), pL[1] - 0.9 * cosd(ang)
    dx_, dy_ = pR[0] + 0.9 * sind(ang), pR[1] - 0.9 * cosd(ang)
    b += ray(srcx, srcy, pL[0], pL[1]) + ray(pL[0], pL[1], 0, T)
    if not drop:
        b += ray(0, T, pR[0], pR[1]) + ray(pR[0], pR[1], dx_, dy_)
    else:
        b += r'\draw[thick,fill=gray!40] (-0.55,%.2f) arc[start angle=180,end angle=0,radius=0.55] -- cycle;' % T
        b += r'\node[above right] at (0.4,%.2f) {%s};' % (T + 0.35, t['drop'])
    b += dashed(0, -0.15, 0, T + 0.9)
    b += arc(0, T, 270 - ang, 270, 0.55, '$%d^\\circ$' % ang, 0.85)
    b += r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.22); \node[left] at (%.3f,%.3f) {%s};' % (srcx, srcy, srcx - 0.25, srcy, t['led'])
    b += r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f); \node[right] at (%.3f,%.3f) {%s};' % (dx_ - 0.22, dy_ - 0.22, dx_ + 0.22, dy_ + 0.22, dx_ + 0.25, dy_, t['det'])
    return b + END


def finger(L, n=1.52):
    """指紋掃描器：45° 稜鏡，斜面向上，手指按在斜面。"""
    t = LAB[L]
    s_ = 3.4
    poly = [(-s_ / 2, 0), (s_ / 2, 0), (0, -s_ / 2)]
    b = PIC + poly_draw(poly)
    # 手指凸紋（只畫在斜面上方）
    zz = ''
    for i in range(7):
        x = -1.2 + i * 0.4
        zz += r'\draw[thick,fill=gray!35] (%.2f,0) arc[start angle=180,end angle=0,radius=0.2];' % x
    b += zz
    b += r'\draw[thick] (-1.5,0.2) .. controls (-1.6,1.3) and (1.6,1.3) .. (1.5,0.2);'
    b += r'\node at (0,0.75) {%s};' % t['finger']
    b += r'\draw[->] (1.6,0.35) -- (1.25,0.12); \node[right] at (1.6,0.4) {%s};' % t['ridge']
    # 一條光線：由左下射入左斜邊（垂直）
    pts, ev = trace(poly, n, 1.0, (-2.1, -2.1), (1, 1), out_len=1.2)
    b += path(pts)
    b += normals_at(ev, ('tir',), 0.5)
    b += r'\draw[thick,fill=white] (-2.1,-2.1) circle (0.2); \node[left] at (-2.33,-2.1) {%s};' % t['led']
    ex, ey = pts[-1]
    b += r'\draw[thick,fill=white] (%.3f,%.3f) rectangle ++(0.45,-0.35); \node[right] at (%.3f,%.3f) {%s};' % (ex - 0.05, ey + 0.2, ex + 0.45, ey + 0.02, t['camera'])
    return b + END, ev


def diamond(L, pav=41.0, n=2.42, xin=0.45, name=True, plab=('P', 'Q'), angle_lab=None):
    """鑽石截面：頂面（台面）、冠部、亭部。光線垂直射入台面。"""
    t = LAB[L]
    g = 1.6
    dpt = g * tand(pav)
    poly = [(-1.0, 0.0), (-g, -0.45), (0.0, -0.45 - dpt), (g, -0.45), (1.0, 0.0)]
    b = PIC + poly_draw(poly)
    pts, ev = trace(poly, n, 1.0, (xin, 1.3), (0, -1), out_len=1.2)
    b += path(pts)
    b += normals_at(ev, ('tir', 'out'), 0.5)
    k = 0
    for (q, kd, ang, Nn) in ev:
        if kd in ('tir', 'out') and k < len(plab):
            b += r'\fill (%.3f,%.3f) circle (1.4pt);' % q
            b += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % ('right' if q[0] > 0 else 'left', q[0], q[1], plab[k])
            k += 1
    if angle_lab:
        q, kd, ang, Nn = ev[1]
        # 入射線方向（向下），法線向內 -Nn... 畫入射線與法線的夾角
        a_n = math.degrees(math.atan2(Nn[1], Nn[0]))
        a_r = 90.0
        lo, hi = sorted((a_n, a_r))
        b += arc(q[0], q[1], lo, hi, 0.4, angle_lab, 0.78)
    if name:
        b += r'\node[right] at (%.3f,-0.45) {%s};' % (g + 0.1, t['diamond'])
    return b + END, ev


def block(L, Tg=2.4, n=1.50, tlab=None, show_image=True, ilab='I', olab='X', what='glass'):
    """玻璃塊放在記號 X 上，由上方垂直觀看。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick] (-2.4,0) -- (2.4,0);'
    b += r'\draw[thick,fill=gray!12] (-1.6,0) rectangle (1.6,%.2f); \node[right] at (1.6,%.2f) {%s};' % (Tg, Tg - 0.3, t[what])
    b += r'\node at (0,-0.01) {$\times$}; \node[below] at (0,-0.08) {%s};' % olab
    xs = (0.45, 0.85)
    img = Tg - Tg / n
    for x in xs:
        i = atand(x / Tg)
        r = asind(n * sind(i))
        b += ray(0, 0, x, Tg)
        b += ray(x, Tg, x + 1.4 * sind(r), Tg + 1.4 * cosd(r))
    if show_image:
        for x in xs:
            b += dashed(x, Tg, 0, img)
        b += r'\fill[white] (0,%.3f) circle (2pt); \draw (0,%.3f) circle (2pt); \node[left,inner sep=4pt] at (0,%.3f) {%s};' % (img, img, img, ilab)
    b += eye(1.0, Tg + 1.75, 270, 1.1)
    if tlab:
        b += dimv(-1.95, 0, Tg, tlab, 'left')
    return b + END


def layers(L, d1, d2, lab1, lab2, top='oil', bot='water', coin=True):
    """燒杯內兩層液體，上層 d1、下層 d2（圖中單位）。"""
    t = LAB[L]
    H = d1 + d2
    b = PIC
    b += r'\fill[gray!26] (0,0) rectangle (2.8,%.2f); \fill[gray!10] (0,%.2f) rectangle (2.8,%.2f);' % (d2, d2, H)
    b += r'\draw[thick] (0,%.2f) -- (0,0) -- (2.8,0) -- (2.8,%.2f);' % (H + 0.6, H + 0.6)
    b += r'\draw (0,%.2f) -- (2.8,%.2f) (0,%.2f) -- (2.8,%.2f);' % (d2, d2, H, H)
    b += r'\node at (1.9,%.2f) {%s}; \node at (1.9,%.2f) {%s};' % (d2 + d1 / 2, t[top], d2 / 2, t[bot])
    if coin:
        b += r'\fill (0.9,0.05) ellipse (0.28 and 0.06); \node[above] at (0.9,0.08) {%s};' % t['coin']
    b += dimv(3.15, d2, H, lab1) + dimv(3.15, 0, d2, lab2)
    b += r'\draw[gray] (2.8,%.2f) -- (3.3,%.2f) (2.8,%.2f) -- (3.3,%.2f) (2.8,0) -- (3.3,0);' % (H, H, d2, d2)
    b += eye(0.9, H + 1.0, 270, 1.1)
    return b + END


def beaker_exp(L, Hd=2.6, n=1.33, rlab=None, alab=None):
    """量度水的折射率：大頭針在缸底，搜索針在缸旁上下移動至無視差。"""
    t = LAB[L]
    img = Hd - Hd / n
    b = PIC
    b += r'\fill[gray!14] (0,0) rectangle (2.6,%.2f);' % Hd
    b += r'\draw[thick] (0,%.2f) -- (0,0) -- (2.6,0) -- (2.6,%.2f);' % (Hd + 0.6, Hd + 0.6)
    b += r'\draw (0,%.2f) -- (2.6,%.2f);' % (Hd, Hd)
    b += r'\draw[thick] (0.7,0.06) -- (1.6,0.06); \fill (0.7,0.06) circle (1.6pt); \node[left] at (0.65,0.12) {O}; \node[below] at (1.3,-0.05) {%s};' % t['pin']
    # 搜索針：橫放在缸邊上方，針尖指向缸的中線
    b += r'\draw[thick] (2.75,%.3f) -- (4.0,%.3f); \fill (2.75,%.3f) circle (1.0pt);' % (img, img, img)
    b += r'\node[right] at (4.05,%.3f) {%s S};' % (img, t['spin'])
    b += r'\draw[dashed] (0.7,%.3f) -- (2.75,%.3f); \node[above] at (0.95,%.3f) {I};' % (img, img, img)
    b += eye(0.7, Hd + 1.6, 270, 1.1)
    if rlab:
        b += dimv(-0.35, 0.06, Hd, rlab, 'left')
    if alab:
        b += dimv(-1.75, img, Hd, alab, 'left') + r'\draw[gray] (-1.9,%.3f) -- (0,%.3f) (-1.9,%.3f) -- (-0.05,%.3f);' % (img, img, Hd, Hd)
    return b + END


# =====================================================================
# app 全內反射的應用：MC 33（易 10、中 17、難 6）
# =====================================================================
T = 'app'

# app-MC1 易：包層折射率
mc(T, 1,
   r'光纖由纖芯及包層組成。為甚麼包層的折射率必須比纖芯的小？',
   r'An optical fibre consists of a core and a cladding. Why must the refractive index of the cladding be smaller than that of the core?',
   ('令纖芯內射到纖芯–包層界面的光，是由光密介質射向光疏介質，才可能發生全內反射', 'So that light in the core hitting the core–cladding boundary travels from an optically denser to a less dense medium, making total internal reflection possible'),
   [('令光在包層內減慢，減少光的損失', 'So that light slows down in the cladding and less light is lost'),
    ('令光由纖芯折射進入包層，再沿包層傳播', 'So that light is refracted from the core into the cladding and travels along the cladding'),
    ('令光纖較容易屈曲而不會折斷', 'So that the fibre can be bent easily without breaking')],
   r'全內反射只會在光由光密介質射向光疏介質時發生，所以纖芯的折射率要比包層大。光並不是在包層內傳播；折射率與光纖的柔韌度無關。',
   r'Total internal reflection can only occur when light travels from an optically denser medium towards a less dense medium, so the core must have a larger refractive index than the cladding. Light does not travel along the cladding, and the refractive index has nothing to do with how flexible the fibre is.')

# app-MC2 易：稜鏡潛望鏡（判斷題）
mc(T, 1,
   r'一個潛望鏡用兩塊 45° 直角玻璃稜鏡（折射率 1.50）把光線轉向。來自物體的光線垂直射入每塊稜鏡的一個短面，然後射到斜面。下列哪些正確？\\(1) 光線射到斜面時的入射角是 45°。\\(2) 光線在斜面發生全內反射，因為玻璃的臨界角大於 45°。\\(3) 經潛望鏡看到的像與物體大小相同。',
   r'A periscope uses two 45° right-angled glass prisms (refractive index 1.50) to turn the light. Light from an object enters a shorter face of each prism normally and then hits the hypotenuse face. Which of the following are correct?\\(1) The angle of incidence of the light at the hypotenuse face is 45°.\\(2) The light is totally internally reflected at the hypotenuse face because the critical angle of the glass is larger than 45°.\\(3) The image seen through the periscope is the same size as the object.',
   '13', ['1', '23', '123'],
   r'(1) 正確：光線垂直射入短面，不偏折，與斜面的法線成 45°。(2) 錯誤：$C=\sin^{-1}\dfrac{1}{1.50}=41.8^\circ$，比 45° 小；正因入射角大於臨界角才發生全內反射。(3) 正確：稜鏡只改變光的方向，像與物體大小相同。',
   r'(1) Correct: the light enters the shorter face normally without bending, so it makes 45° with the normal of the hypotenuse face. (2) Incorrect: $C=\sin^{-1}\dfrac{1}{1.50}=41.8^\circ$, which is smaller than 45°; total internal reflection occurs because the angle of incidence is greater than the critical angle. (3) Correct: the prisms only change the direction of light, so the image is the same size as the object.',
   stmt=True)

# app-MC3 易：鑽石閃爍
mc(T, 1,
   r'切割得好的鑽石看起來特別閃亮。下列哪一項是主要原因？',
   r'A well-cut diamond looks especially sparkling. Which of the following is the main reason?',
   ('鑽石的臨界角很小，射入的光在鑽石內多次發生全內反射，然後主要由頂部射出', 'The critical angle of diamond is very small, so light entering it undergoes total internal reflection many times and comes out mainly through the top'),
   [('鑽石的臨界角很大，大部分光直接穿過鑽石', 'The critical angle of diamond is very large, so most light passes straight through it'),
    ('光在鑽石內的速率比在空氣中快', 'Light travels faster in diamond than in air'),
    ('鑽石表面鍍了一層反光的金屬', 'The surface of the diamond is coated with a reflecting metal')],
   r'鑽石折射率約 2.42，臨界角只有約 24°。光在鑽石內射到各個面時，入射角往往大於臨界角，於是多次全內反射，最後由頂部射出，所以閃亮。光在鑽石內較慢；鑽石沒有鍍金屬。',
   r'Diamond has a refractive index of about 2.42, so its critical angle is only about 24°. Light inside hitting the faces usually has an angle of incidence larger than the critical angle, so it is totally internally reflected many times and finally leaves through the top, making it sparkle. Light is slower in diamond; diamonds are not metal-coated.')

# app-MC4 易：內窺鏡光纖屈曲
mc(T, 1,
   r'醫生用內窺鏡觀察病人的胃部。內窺鏡內的光纖即使屈曲，光仍能由一端傳到另一端。這是因為',
   r'A doctor uses an endoscope to look inside a patient’s stomach. Light can travel from one end of the optical fibres in the endoscope to the other even when the fibres are bent. This is because',
   ('光在纖芯與包層的界面不斷發生全內反射。', 'light undergoes total internal reflection repeatedly at the core–cladding boundary.'),
   [('光纖外層鍍了銀，把光反射回纖芯。', 'the fibres are coated with silver which reflects light back into the core.'),
    ('光在玻璃內會沿曲線傳播。', 'light travels along curved paths in glass.'),
    ('光在纖芯與包層的界面不斷折射，偏向光纖的軸。', 'light is refracted repeatedly at the core–cladding boundary towards the axis of the fibre.')],
   r'光在纖芯內以大於臨界角的入射角射到纖芯–包層界面，發生全內反射，沿光纖「反彈」前進。光纖沒有鍍銀；光在均勻介質中沿直線傳播；若在界面折射，光會離開纖芯。',
   r'Light in the core hits the core–cladding boundary at angles of incidence greater than the critical angle, so it is totally internally reflected and “bounces” along the fibre. The fibres are not silvered; light travels in straight lines in a uniform medium; refraction at the boundary would let light leave the core.')

# app-MC5 易：直角稜鏡令光轉 90°
f5 = {L: prism_fig(L, rt_prism(3.0, 0), 1.5, 1.0, (0.9, -1.4), (0, 1), names=['B', 'A', 'C'], normals=False, out_len=1.6)[0] for L in ('zh', 'en')}
mc(T, 1,
   r'一條光線垂直射入一塊 45° 直角玻璃稜鏡的 AB 面，在 AC 面發生全內反射，然後離開稜鏡，如下圖所示。光線的方向共改變了多少？',
   r'A ray of light enters face AB of a 45° right-angled glass prism normally. It is totally internally reflected at face AC and then leaves the prism, as shown. Through what angle has the direction of the ray been turned?',
   '90°', ['45°', '135°', '180°'],
   r'光線射到 AC 面時入射角為 45°，反射角也是 45°，入射線與反射線之間的夾角為 90°。光線垂直離開 BC 面，不再偏折，所以方向共改變 90°。45° 是入射角；180° 是光線垂直射入斜面時（兩次全內反射）的情況。',
   r'At face AC the angle of incidence is 45° and so is the angle of reflection, so the ray is turned through 90°. It leaves face BC normally without further bending, so the total deviation is 90°. 45° is only the angle of incidence; 180° is the case when light enters the hypotenuse face normally (two total internal reflections).',
   fig_zh=f5['zh'], fig_en=f5['en'])

# app-MC6 易：兩條平行光線垂直射入斜面（次序對調）
_p6 = rt_prism(3.0, 225, 0, 0)
_r2 = trace(_p6, 1.5, 1.0, (-0.4, -3.2), (0, 1))[0]
_x6 = path(_r2[:2]) + r'\node[below] at (-1.1,-3.2) {1};\node[below] at (-0.4,-3.2) {2};'
f6 = {L: prism_fig(L, _p6, 1.5, 1.0, (-1.1, -3.2), (0, 1), names=['A', 'B', 'C'], normals=False, stop=1, extra=_x6)[0] for L in ('zh', 'en')}
mc(T, 1,
   r'在一些雙筒望遠鏡內，兩條平行光線 1 和 2 垂直射入 45° 直角玻璃稜鏡的斜面 BC，如下圖所示，光線 1 在光線 2 的左邊。兩條光線都在 AB 面及 AC 面各發生一次全內反射，再由 BC 面射出。射出稜鏡後，下列哪一項正確？',
   r'In some binoculars, two parallel rays 1 and 2 enter the hypotenuse face BC of a 45° right-angled glass prism normally, as shown. Ray 1 is to the left of ray 2. Each ray is totally internally reflected once at face AB and once at face AC, and then leaves through face BC. Which of the following is correct after the rays leave the prism?',
   ('兩條光線沿相反方向射出；光線 1 變成在光線 2 的右邊', 'Both rays travel in the opposite direction; ray 1 is now to the right of ray 2'),
   [('兩條光線沿原來方向射出；光線 1 仍在光線 2 的左邊', 'Both rays travel in the original direction; ray 1 is still to the left of ray 2'),
    ('兩條光線沿相反方向射出；光線 1 仍在光線 2 的左邊', 'Both rays travel in the opposite direction; ray 1 is still to the left of ray 2'),
    ('兩條光線沿原來方向射出；光線 1 變成在光線 2 的右邊', 'Both rays travel in the original direction; ray 1 is now to the right of ray 2')],
   r'每條光線在 AB 面及 AC 面各以 45° 入射，每次轉 90°，共轉 180°，所以沿相反方向射出。由對稱可知，射入點在斜面中點左邊某距離的光線，會在中點右邊相同距離處射出。光線 1 離中點較遠，射出時在中點右邊較遠處，所以變成在光線 2 的右邊，兩條光線的左右次序對調（雙筒望遠鏡利用這點把倒轉的像轉正）。',
   r'Each ray hits faces AB and AC at 45°, turning through 90° each time and 180° altogether, so it leaves in the opposite direction. By symmetry, a ray entering a certain distance to the left of the midpoint of BC leaves the same distance to the right of it. Ray 1 is farther from the midpoint, so it leaves farther to the right and is now to the right of ray 2: the left–right order of the rays is reversed (binoculars use this to turn an inverted image the right way round).',
   fig_zh=f6['zh'], fig_en=f6['en'])

# app-MC7 易：角度由界面量起
mc(T, 1,
   r'光纖纖芯內的一條光線射到纖芯–包層界面，光線與界面成 7°。纖芯–包層界面的臨界角為 80°。光線在界面會怎樣？',
   r'A ray of light in the core of an optical fibre hits the core–cladding boundary, making an angle of 7° with the boundary. The critical angle of the core–cladding boundary is 80°. What happens to the ray at the boundary?',
   ('發生全內反射', 'It is totally internally reflected'),
   [('折射進入包層，折射角大於 7°', 'It is refracted into the cladding with an angle of refraction greater than 7°'),
    ('沿界面前進', 'It travels along the boundary'),
    ('不偏折地進入包層', 'It enters the cladding without bending')],
   r'入射角由法線量起：$i=90^\circ-7^\circ=83^\circ>80^\circ$，所以發生全內反射。若直接把 7° 當作入射角與 80° 比較，便會誤以為光線折射進入包層。',
   r'The angle of incidence is measured from the normal: $i=90^\circ-7^\circ=83^\circ>80^\circ$, so total internal reflection occurs. Comparing 7° directly with 80° wrongly suggests that the ray is refracted into the cladding.')

# app-MC8 易：沒有包層的光纖互相接觸
mc(T, 1,
   r'一束光纖由很多條沒有包層的玻璃纖維組成。當兩條纖維互相接觸時，光會由一條纖維漏進另一條。這是因為在接觸處',
   r'A bundle of optical fibres is made of many glass fibres without cladding. Where two fibres touch each other, light leaks from one fibre into the other. This is because at the point of contact',
   ('光由玻璃射向同一折射率的玻璃，不會發生全內反射。', 'light travels from glass to glass of the same refractive index, so total internal reflection cannot occur.'),
   [('入射角突然增大至大於臨界角。', 'the angle of incidence suddenly increases above the critical angle.'),
    ('兩條纖維之間的空氣令臨界角減小。', 'the air between the two fibres reduces the critical angle.'),
    ('光在接觸處的速率突然增加。', 'the speed of light suddenly increases at the point of contact.')],
   r'在接觸處，界面兩邊都是同一種玻璃，光沒有由光密射向光疏介質，所以不會發生全內反射，光直接穿過。包層把纖芯隔開，防止這種「漏光」，也保護纖芯表面。',
   r'At the point of contact, both sides of the boundary are the same glass. Light is not travelling from a denser to a less dense medium, so total internal reflection cannot occur and the light passes straight across. Cladding separates the cores to prevent this leakage and protects the core surface.')

# app-MC9 易：液位感應器
fs = {L: sensor_fig(L) for L in ('zh', 'en')}
mc(T, 1,
   r'下圖顯示一個液位感應器。玻璃棒下端的兩個斜面與棒的軸成 45°。棒在空氣中時，光源發出的光在兩個斜面發生全內反射，回到光偵測器。當液面上升至浸過棒的下端時，光偵測器收到的光大減。下列哪一項是最佳解釋？',
   r'The figure shows a liquid-level sensor. The two sloping faces at the lower end of the glass rod make 45° with the axis of the rod. When the rod is in air, light from the source is totally internally reflected at the two sloping faces and returns to the detector. When the liquid rises to cover the lower end of the rod, the light received by the detector drops sharply. Which of the following is the best explanation?',
   ('玻璃–液體界面的臨界角比 45° 大，光在斜面折射進入液體', 'The critical angle of the glass–liquid boundary is larger than 45°, so light is refracted into the liquid at the sloping face'),
   [('玻璃–液體界面的臨界角比 45° 小，光在斜面全被反射', 'The critical angle of the glass–liquid boundary is smaller than 45°, so all the light is reflected at the sloping face'),
    ('液體令光在玻璃內的速率減慢', 'The liquid slows down the light inside the glass'),
    ('液體令光在斜面的入射角增大', 'The liquid increases the angle of incidence at the sloping face')],
   r'玻璃與液體的折射率相差較小，$\sin C=\dfrac{n_2}{n_1}$（$n_1$、$n_2$ 分別為玻璃及液體的折射率）較大，臨界角大於 45°。入射角 45° 小於臨界角，光折射進入液體，回到偵測器的光大減。入射角由棒的形狀決定，不會改變；液體不影響光在玻璃內的速率。',
   r'The refractive indices of glass and the liquid are close, so $\sin C=\dfrac{n_2}{n_1}$ ($n_1$, $n_2$: refractive indices of glass and liquid) is larger and the critical angle exceeds 45°. The angle of incidence (45°) is now less than the critical angle, so light is refracted into the liquid and little returns to the detector. The angle of incidence is fixed by the shape of the rod; the liquid does not change the speed of light in the glass.',
   fig_zh=fs['zh'], fig_en=fs['en'])

# app-MC10 易：哪一項不是全內反射的應用
mc(T, 1,
   r'下列哪一項\textbf{並非}全內反射的應用或例子？',
   r'Which of the following is \textbf{NOT} an application or example of total internal reflection?',
   ('插在一杯水中的飲管看似在水面處屈折', 'A straw in a glass of water appears bent at the water surface'),
   [('用光纖傳送電話及互聯網訊號', 'Sending telephone and internet signals along optical fibres'),
    ('雙筒望遠鏡內用直角稜鏡把光的方向倒轉', 'Using right-angled prisms in binoculars to turn light back'),
    ('切割好的鑽石閃閃生光', 'The sparkle of a well-cut diamond')],
   r'飲管看似屈折，是因為光由水射入空氣時折射，屬視深／折射現象，沒有全內反射。其餘三項都靠全內反射。',
   r'The straw appears bent because light is refracted as it passes from water into air (an apparent-depth effect); no total internal reflection is involved. The other three all rely on total internal reflection.')

# ---------- app MC 中 ----------
# app-MC11 中：單車反光器最小折射率
nmin = 1 / sind(45)
mc(T, 2,
   r'單車的後反光器由很多細小的塑膠直角稜鏡組成。車頭燈的光射入反光器後，在稜鏡的兩個面上以 45° 入射角發生全內反射，然後射回司機那邊。塑膠的折射率最少要是多少？',
   r'The rear reflector of a bicycle is made of many tiny right-angled plastic prisms. Light from a car headlamp enters the reflector, is totally internally reflected at two faces of a prism with an angle of incidence of 45°, and then returns towards the driver. What is the minimum refractive index of the plastic?',
   sf(nmin, 3), [sf(sind(45), 3), sf(1 / sind(60), 3), sf(1 / sind(30), 3)],
   r'要發生全內反射，臨界角 $C$ 不可大於 45°：$n=\dfrac{1}{\sin C}\ge\dfrac{1}{\sin 45^\circ}=%s$。%s 是把 $\sin C$ 當作 $n$；%s 及 %s 分別是誤用 60° 及 30° 計算。' % (sf(nmin, 3), sf(sind(45), 3), sf(1 / sind(60), 3), sf(1 / sind(30), 3)),
   r'For total internal reflection the critical angle $C$ must not exceed 45°: $n=\dfrac{1}{\sin C}\ge\dfrac{1}{\sin 45^\circ}=%s$. %s takes $\sin C$ as $n$; %s and %s use 60° and 30° wrongly.' % (sf(nmin, 3), sf(sind(45), 3), sf(1 / sind(60), 3), sf(1 / sind(30), 3)))

# app-MC12 中：纖芯–包層臨界角
n1, n2 = 1.62, 1.52
C = crit(n1, n2)
mc(T, 2,
   r'一條光纖的纖芯折射率為 1.62，包層折射率為 1.52。纖芯–包層界面的臨界角是多少？',
   r'The core of an optical fibre has a refractive index of 1.62 and the cladding has a refractive index of 1.52. What is the critical angle of the core–cladding boundary?',
   deg(C), [deg(crit(n1)), deg(90 - C), deg(crit(n2))],
   r'$\sin C=\dfrac{n_{2}}{n_{1}}=\dfrac{1.52}{1.62}$，$C=%s$。%s 是纖芯–空氣的臨界角；%s 是 $90^\circ-C$；%s 是包層–空氣的臨界角。' % (deg(C), deg(crit(n1)), deg(90 - C), deg(crit(n2))),
   r'$\sin C=\dfrac{n_{2}}{n_{1}}=\dfrac{1.52}{1.62}$, $C=%s$. %s is the core–air critical angle; %s is $90^\circ-C$; %s is the cladding–air critical angle.' % (deg(C), deg(crit(n1)), deg(90 - C), deg(crit(n2))))

# app-MC13 中：與軸的最大夾角
n1, n2 = 1.55, 1.50
C = crit(n1, n2)
th = 90 - C
ff = figs(fibre_fig, dth=14, theta_lab=r'$\theta$', axis=True, ncore='1.55', nclad='1.50')
mc(T, 2,
   r'一條筆直光纖的纖芯折射率為 1.55，包層折射率為 1.50。纖芯內的一條光線與光纖的軸成 $\theta$ 角，如下圖所示（不按比例）。若光線要在纖芯–包層界面發生全內反射，$\theta$ 最大是多少？',
   r'A straight optical fibre has a core of refractive index 1.55 and a cladding of refractive index 1.50. A ray in the core makes an angle $\theta$ with the axis of the fibre, as shown (not to scale). What is the maximum value of $\theta$ for the ray to be totally internally reflected at the core–cladding boundary?',
   deg(th), [deg(C), deg(crit(n1)), deg(90 - crit(n1))],
   r'$\sin C=\dfrac{1.50}{1.55}$，$C=%s$。光線在界面的入射角 $=90^\circ-\theta$，要求 $90^\circ-\theta>C$，所以 $\theta<90^\circ-C=%s$。%s 是臨界角本身；%s 及 %s 誤用了纖芯–空氣界面。' % (deg(C), deg(th), deg(C), deg(crit(n1)), deg(90 - crit(n1))),
   r'$\sin C=\dfrac{1.50}{1.55}$, $C=%s$. The angle of incidence at the boundary is $90^\circ-\theta$, and we need $90^\circ-\theta>C$, so $\theta<90^\circ-C=%s$. %s is the critical angle itself; %s and %s wrongly use the core–air boundary.' % (deg(C), deg(th), deg(C), deg(crit(n1)), deg(90 - crit(n1))),
   **ff)

# app-MC14 中：海底光纖傳送時間
Lc, n1 = 4.5e6, 1.47
t_ = Lc * n1 / C_LIGHT
mc(T, 2,
   r'一條海底光纖電纜長 4500 km，纖芯的折射率為 1.47。光訊號沿光纖的軸由一端傳到另一端最少需要多少時間？（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
   r'An undersea optical fibre cable is 4500 km long and the refractive index of its core is 1.47. What is the minimum time for a light signal to travel along the axis from one end to the other? (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
   sf(t_ * 1e3, 3) + ' ms', [sf(Lc / C_LIGHT * 1e3, 3) + ' ms', sf(Lc / C_LIGHT / n1 * 1e3, 3) + ' ms', sf(t_ * 1e3 / 10, 3) + ' ms'],
   r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.47}$，$t=\dfrac{L}{v}=\dfrac{nL}{c}=\dfrac{(1.47)(4.5\times10^{6})}{3.00\times10^{8}}=%s$ s $=%s$ ms。%s ms 是光在真空中所需時間；%s ms 是誤把 $v$ 當作 $nc$；%s ms 是 km 換算錯誤。' % (sci(t_, 3), sf(t_ * 1e3, 3), sf(Lc / C_LIGHT * 1e3, 3), sf(Lc / C_LIGHT / n1 * 1e3, 3), sf(t_ * 1e3 / 10, 3)),
   r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.47}$, $t=\dfrac{L}{v}=\dfrac{nL}{c}=\dfrac{(1.47)(4.5\times10^{6})}{3.00\times10^{8}}=%s$ s $=%s$ ms. %s ms is the time in vacuum; %s ms wrongly takes $v=nc$; %s ms has a km conversion error.' % (sci(t_, 3), sf(t_ * 1e3, 3), sf(Lc / C_LIGHT * 1e3, 3), sf(Lc / C_LIGHT / n1 * 1e3, 3), sf(t_ * 1e3 / 10, 3)))

# app-MC15 中：直角稜鏡浸在水中
ng, nw = 1.52, 1.33
Cgw = crit(ng, nw)
r_ = asind(ng * sind(45) / nw)
r_bad = asind(nw * sind(45) / ng)
fw = {L: prism_fig(L, rt_prism(3.0, 0), ng, nw, (0.9, -1.4), (0, 1), names=['B', 'A', 'C'], normals=('in', 'out'), out_len=1.4,
                   medium=LAB[L]['water'], mbox=(-1.0, -1.7, 4.2, 3.6), stop=2)[0] for L in ('zh', 'en')}
mc(T, 2,
   r'一塊 45° 直角玻璃稜鏡（折射率 1.52）完全浸在水（折射率 1.33）中。一條光線垂直射入 AB 面，然後以入射角 45° 射到斜面 AC，如下圖所示。光線在 AC 面會怎樣？',
   r'A 45° right-angled glass prism (refractive index 1.52) is completely immersed in water (refractive index 1.33). A ray enters face AB normally and then hits the hypotenuse face AC at an angle of incidence of 45°, as shown. What happens to the ray at face AC?',
   ('折射進入水中，折射角為 %s' % deg(r_), 'It is refracted into the water with an angle of refraction of %s' % deg(r_)),
   [('發生全內反射', 'It is totally internally reflected'),
    ('折射進入水中，折射角為 %s' % deg(r_bad), 'It is refracted into the water with an angle of refraction of %s' % deg(r_bad)),
    ('不偏折地進入水中', 'It enters the water without bending')],
   r'玻璃–水界面：$\sin C=\dfrac{1.33}{1.52}$，$C=%s>45^\circ$，所以不會全內反射。$1.52\sin45^\circ=1.33\sin r$，$r=%s$。%s 是把兩個折射率的位置對調。' % (deg(Cgw), deg(r_), deg(r_bad)),
   r'Glass–water boundary: $\sin C=\dfrac{1.33}{1.52}$, $C=%s>45^\circ$, so there is no total internal reflection. $1.52\sin45^\circ=1.33\sin r$, $r=%s$. %s comes from swapping the two refractive indices.' % (deg(Cgw), deg(r_), deg(r_bad)),
   fig_zh=fw['zh'], fig_en=fw['en'])

# app-MC16 中：鑽石與玻璃仿製品
Cd, Cg = crit(2.42), crit(1.60)
mc(T, 2,
   r'一顆鑽石（折射率 2.42）和一件形狀相同的玻璃仿製品（折射率 1.60）放在空氣中。在兩者內部，各有一條光線以相同的入射角 $i$ 射到同一個面上。$i$ 在下列哪個範圍內時，鑽石內的光線發生全內反射，而玻璃內的光線有部分折射出空氣？',
   r'A diamond (refractive index 2.42) and a glass imitation of the same shape (refractive index 1.60) are placed in air. Inside each of them, a ray hits the same face at the same angle of incidence $i$. For which range of $i$ is the ray in the diamond totally internally reflected while part of the ray in the glass is refracted out into air?',
   ('$%s<i<%s$' % (deg(Cd), deg(Cg)), '$%s<i<%s$' % (deg(Cd), deg(Cg))),
   [('$i<%s$' % deg(Cd), '$i<%s$' % deg(Cd)),
    ('$i>%s$' % deg(Cg), '$i>%s$' % deg(Cg)),
    ('$%s<i<%s$' % (deg(90 - Cg), deg(90 - Cd)), '$%s<i<%s$' % (deg(90 - Cg), deg(90 - Cd)))],
   r'鑽石：$C=\sin^{-1}\dfrac{1}{2.42}=%s$，$i>%s$ 時全內反射。玻璃：$C=\sin^{-1}\dfrac{1}{1.60}=%s$，$i<%s$ 時光線有部分折射出空氣。兩者同時成立：$%s<i<%s$。在這範圍內玻璃仿製品漏光，所以沒有鑽石那麼閃亮。$i<%s$ 時兩者都有光射出；$i>%s$ 時兩者都全內反射；$%s<i<%s$ 是把角由界面量起。' % (deg(Cd), deg(Cd), deg(Cg), deg(Cg), deg(Cd), deg(Cg), deg(Cd), deg(Cg), deg(90 - Cg), deg(90 - Cd)),
   r'Diamond: $C=\sin^{-1}\dfrac{1}{2.42}=%s$, so total internal reflection occurs when $i>%s$. Glass: $C=\sin^{-1}\dfrac{1}{1.60}=%s$, so part of the light is refracted out when $i<%s$. Both hold when $%s<i<%s$. In this range the glass imitation leaks light and is less sparkling than the diamond. For $i<%s$ light leaves both; for $i>%s$ both are totally internally reflected; $%s<i<%s$ comes from measuring the angles from the surface.' % (deg(Cd), deg(Cd), deg(Cg), deg(Cg), deg(Cd), deg(Cg), deg(Cd), deg(Cg), deg(90 - Cg), deg(90 - Cd)))

# app-MC17 中：判斷題，光纖內 10° 光線
n1, n2 = 1.50, 1.45
C = crit(n1, n2)
mc(T, 2,
   r'一條筆直光纖的纖芯折射率為 1.50，包層折射率為 1.45。纖芯內的一條光線與光纖的軸成 10°。下列哪些正確？\\(1) 光線射到纖芯–包層界面時的入射角是 80°。\\(2) 纖芯–包層界面的臨界角約為 %s。\\(3) 光線會折射進入包層。' % deg(C),
   r'A straight optical fibre has a core of refractive index 1.50 and a cladding of refractive index 1.45. A ray in the core makes an angle of 10° with the axis of the fibre. Which of the following are correct?\\(1) The angle of incidence of the ray at the core–cladding boundary is 80°.\\(2) The critical angle of the core–cladding boundary is about %s.\\(3) The ray will be refracted into the cladding.' % deg(C),
   '12', ['1', '13', '23'],
   r'(1) 正確：界面與軸平行，入射角 $=90^\circ-10^\circ=80^\circ$。(2) 正確：$\sin C=\dfrac{1.45}{1.50}$，$C=%s$。(3) 錯誤：$80^\circ>C$，光線發生全內反射。' % deg(C),
   r'(1) Correct: the boundary is parallel to the axis, so the angle of incidence is $90^\circ-10^\circ=80^\circ$. (2) Correct: $\sin C=\dfrac{1.45}{1.50}$, $C=%s$. (3) Incorrect: $80^\circ>C$, so the ray is totally internally reflected.' % deg(C),
   stmt=True)

# app-MC18 中：光纖屈曲過急
mc(T, 2,
   r'工程師要在大廈內鋪設光纖，光纖有些地方必須轉彎。下列哪一項方法可以減少光在轉彎處由纖芯漏出？',
   r'An engineer is installing optical fibres in a building, and the fibres must turn corners in some places. Which of the following methods can reduce the light escaping from the core at the bends?',
   ('轉彎處彎得較平緩（彎曲半徑較大），並選用纖芯與包層折射率相差較大的光纖', 'Make the bends more gradual (larger radius of curvature) and choose fibres whose core and cladding have a larger difference in refractive index'),
   [('轉彎處彎得較急，令光較快通過轉彎處', 'Make the bends sharper so that light passes the bends more quickly'),
    ('選用包層折射率比纖芯大的光纖', 'Choose fibres whose cladding has a larger refractive index than the core'),
    ('選用纖芯與包層折射率盡量接近的光纖，令臨界角較大', 'Choose fibres whose core and cladding have refractive indices as close as possible, so that the critical angle is larger')],
   r'轉彎處彎得太急時，光射到外側界面的入射角變小，若小於臨界角便會折射漏出，所以應彎得較平緩。纖芯與包層折射率相差較大時，$\sin C=\dfrac{n_2}{n_1}$ 較小，臨界角較小，入射角較易大於臨界角，光較不易漏出。包層折射率必須比纖芯小才可能全內反射；兩者折射率越接近，臨界角越大，反而越容易漏光；彎得較急只會令漏光更嚴重。',
   r'At a sharp bend the angle of incidence at the outer boundary decreases; if it falls below the critical angle, light is refracted out, so the bends should be gradual. A larger difference between the core and cladding indices makes $\sin C=\dfrac{n_2}{n_1}$ smaller, so the critical angle is smaller and the angle of incidence is more likely to exceed it. The cladding must have a smaller refractive index than the core for total internal reflection; closer indices give a larger critical angle and more leakage; sharper bends only make the leakage worse.')

# app-MC19 中：雨水感應器（判斷題）
ng = 1.52
Ca, Cw = crit(ng), crit(ng, 1.33)
fr = figs(rain, 48)
mc(T, 2,
   r'汽車的雨水感應器把光經耦合塊射入擋風玻璃，光以入射角 48° 射到玻璃外表面，如下圖所示。玻璃的折射率為 1.52，水的折射率為 1.33。下列哪些正確？\\(1) 玻璃外表面乾爽時，光在外表面發生全內反射。\\(2) 外表面有雨點時，該處的臨界角較大。\\(3) 外表面有雨點時，光偵測器收到較多的光。',
   r'The rain sensor of a car sends light through a coupling block into the windscreen. The light hits the outer surface of the glass at an angle of incidence of 48°, as shown. The refractive index of the glass is 1.52 and that of water is 1.33. Which of the following are correct?\\(1) When the outer surface is dry, the light is totally internally reflected at the outer surface.\\(2) When there is a raindrop on the outer surface, the critical angle there is larger.\\(3) When there is a raindrop on the outer surface, the detector receives more light.',
   '12', ['1', '2', '123'],
   r'(1) 正確：玻璃–空氣 $C=\sin^{-1}\dfrac{1}{1.52}=%s<48^\circ$。(2) 正確：玻璃–水 $C=\sin^{-1}\dfrac{1.33}{1.52}=%s$，較大。(3) 錯誤：$48^\circ<%s$，光折射進入雨點，偵測器收到的光減少，系統便知道下雨。' % (deg(Ca), deg(Cw), deg(Cw)),
   r'(1) Correct: glass–air $C=\sin^{-1}\dfrac{1}{1.52}=%s<48^\circ$. (2) Correct: glass–water $C=\sin^{-1}\dfrac{1.33}{1.52}=%s$, which is larger. (3) Incorrect: $48^\circ<%s$, so light is refracted into the raindrop and the detector receives less light, telling the system that it is raining.' % (deg(Ca), deg(Cw), deg(Cw)),
   stmt=True, **fr)

# app-MC20 中：指紋掃描器
ng, nsk = 1.52, 1.40
ffg = {L: finger(L, ng)[0] for L in ('zh', 'en')}
mc(T, 2,
   r'某指紋掃描器的光線垂直射入一塊 45° 直角玻璃稜鏡（折射率 1.52），以入射角 45° 射到斜面，手指按在斜面上，如下圖所示。皮膚的折射率約為 1.40。攝影機收到斜面反射的光。在攝影機的影像中，',
   r'In a fingerprint scanner, light enters a 45° right-angled glass prism (refractive index 1.52) normally and hits the hypotenuse face at an angle of incidence of 45°. A finger is pressed on the hypotenuse face, as shown. The refractive index of skin is about 1.40. The camera receives the light reflected from the hypotenuse face. In the camera image,',
   ('指紋凸紋接觸玻璃之處較暗，因為該處不發生全內反射。', 'the places where the ridges touch the glass are darker because total internal reflection does not occur there.'),
   [('指紋凸紋接觸玻璃之處較光亮，因為皮膚把光全反射。', 'the places where the ridges touch the glass are brighter because the skin reflects all the light.'),
    ('凸紋之間（有空氣）之處較暗，因為光折射進入空氣。', 'the places between the ridges (where there is air) are darker because light is refracted into the air.'),
    ('整個影像同樣光亮，因為入射角在各處都是 45°。', 'the whole image is equally bright because the angle of incidence is 45° everywhere.')],
   r'玻璃–空氣：$C=\sin^{-1}\dfrac{1}{1.52}=%s<45^\circ$，凸紋之間發生全內反射，影像光亮。玻璃–皮膚：$C=\sin^{-1}\dfrac{1.40}{1.52}=%s>45^\circ$，凸紋接觸處光折射進入皮膚，反射光少，影像較暗。' % (deg(crit(ng)), deg(crit(ng, nsk))),
   r'Glass–air: $C=\sin^{-1}\dfrac{1}{1.52}=%s<45^\circ$, so total internal reflection occurs between the ridges and the image is bright there. Glass–skin: $C=\sin^{-1}\dfrac{1.40}{1.52}=%s>45^\circ$, so at the ridges light is refracted into the skin, little is reflected and the image is darker.' % (deg(crit(ng)), deg(crit(ng, nsk))),
   fig_zh=ffg['zh'], fig_en=ffg['en'])

# app-MC21 中：塑膠稜鏡雙筒望遠鏡
npl = 1.35
Cp = crit(npl)
mc(T, 2,
   r'一副平價雙筒望遠鏡把原本的玻璃直角稜鏡（折射率 1.52）換成形狀相同的塑膠稜鏡（折射率 1.35）。光線垂直射入稜鏡的斜面，然後以入射角 45° 射到另外兩個面。下列哪一項正確？',
   r'A pair of cheap binoculars replaces the original right-angled glass prisms (refractive index 1.52) with plastic prisms of the same shape (refractive index 1.35). A ray enters the hypotenuse face of a prism normally and then hits the other two faces at an angle of incidence of 45°. Which of the following is correct?',
   ('塑膠的臨界角約為 %s，光在 45° 入射時不會全內反射，大部分光折射出去，影像很暗' % deg(Cp), 'The critical angle of the plastic is about %s, so most light is refracted out at 45° and the image is very dim' % deg(Cp)),
   [('塑膠的臨界角約為 %s，光仍然發生全內反射' % deg(Cp), 'The critical angle of the plastic is about %s, so the light is still totally internally reflected' % deg(Cp)),
    ('塑膠的臨界角約為 %s，光仍然發生全內反射' % deg(90 - Cp), 'The critical angle of the plastic is about %s, so the light is still totally internally reflected' % deg(90 - Cp)),
    ('塑膠的折射率較小，所以光在稜鏡內較慢，影像較暗', 'The plastic has a smaller refractive index, so light is slower in the prism and the image is dimmer')],
   r'$C=\sin^{-1}\dfrac{1}{1.35}=%s>45^\circ$，入射角 45° 小於臨界角，不會發生全內反射，光大部分折射出稜鏡（只有少部分反射），影像很暗。折射率較小，光在其中反而較快。' % deg(Cp),
   r'$C=\sin^{-1}\dfrac{1}{1.35}=%s>45^\circ$. The angle of incidence (45°) is less than the critical angle, so there is no total internal reflection; most light is refracted out (only a little is reflected) and the image is very dim. A smaller refractive index means light is faster, not slower.' % deg(Cp))

# app-MC22 中：多模光纖的時間差（判斷題）
mc(T, 2,
   r'一個短光脈衝射入一條長而筆直的光纖。脈衝中的光沿不同路徑前進：有些沿光纖的軸，有些以不同角度在纖芯–包層界面不斷發生全內反射。下列哪些正確？\\(1) 沿軸前進的光最先到達另一端。\\(2) 若包層的折射率較接近纖芯的折射率，不同路徑的光到達的時間差會減少。\\(3) 光纖越長，不同路徑的光到達的時間差越小。',
   r'A short pulse of light is sent into a long straight optical fibre. Light in the pulse travels along different paths: some along the axis, some at different angles, undergoing total internal reflection repeatedly at the core–cladding boundary. Which of the following are correct?\\(1) Light travelling along the axis reaches the other end first.\\(2) If the refractive index of the cladding is closer to that of the core, the differences in arrival times of light along different paths are reduced.\\(3) The longer the fibre, the smaller the differences in arrival times.',
   '12', ['1', '2', '13'],
   r'(1) 正確：所有光在纖芯內速率相同，沿軸的路徑最短。(2) 正確：兩個折射率越接近，臨界角越大，能被引導的光與軸的夾角越小，路徑長度相差較少。(3) 錯誤：路徑長度的差與光纖長度成正比，光纖越長，時間差越大。',
   r'(1) Correct: all light has the same speed in the core and the axial path is the shortest. (2) Correct: the closer the two indices, the larger the critical angle, so guided rays make smaller angles with the axis and their path lengths differ less. (3) Incorrect: the difference in path length is proportional to the length of the fibre, so a longer fibre gives a larger time difference.',
   stmt=True)

# app-MC23 中：Porro 稜鏡入射線與出射線的距離
mc(T, 2,
   r'一條光線垂直射入 45° 直角玻璃稜鏡的斜面，在稜鏡內兩次全內反射後，由斜面射出，方向與入射光線相反。入射點與斜面中點 M 相距 3 mm。若把入射光線平移，令入射點與 M 的距離增至 5 mm（入射點仍在 M 的同一邊），入射光線與出射光線之間的距離會怎樣改變？',
   r'A ray of light enters the hypotenuse face of a 45° right-angled glass prism normally. After two total internal reflections in the prism, it leaves through the hypotenuse face in the opposite direction. The point of entry is 3 mm from the midpoint M of the hypotenuse face. If the incident ray is shifted so that the point of entry is 5 mm from M (still on the same side of M), how does the distance between the incident and emergent rays change?',
   ('增加 4 mm', 'It increases by 4 mm'),
   [('增加 2 mm', 'It increases by 2 mm'), ('維持不變', 'It remains unchanged'), ('減少 4 mm', 'It decreases by 4 mm')],
   r'由對稱可知，出射點在 M 另一邊、與 M 距離相同。入射點距 M 3 mm 時，兩光線相距 $2\times3=6$ mm；距 5 mm 時相距 $2\times5=10$ mm，增加 4 mm。只考慮入射光線移動 2 mm 會誤選「增加 2 mm」。',
   r'By symmetry, the point of exit is on the other side of M at the same distance from M. With entry 3 mm from M the rays are $2\times3=6$ mm apart; with 5 mm they are $2\times5=10$ mm apart, an increase of 4 mm. Considering only the 2 mm shift of the incident ray wrongly gives “increases by 2 mm”.')

# app-MC24 中：內窺鏡用大量細光纖
mc(T, 2,
   r'內窺鏡用一束有數以萬計極幼光纖的「影像光纖束」把體內的影像傳出來。為甚麼要用大量極幼的光纖，而不用一條粗光纖？',
   r'An endoscope uses an “image bundle” of tens of thousands of very thin optical fibres to carry the image out of the body. Why are a large number of very thin fibres used instead of one thick fibre?',
   ('每條光纖只把物體一小部分的光傳出，光纖越多越幼，影像越清晰', 'Each fibre carries light from only a small part of the object; more and thinner fibres give a clearer image'),
   [('幼光纖的臨界角較小，較易發生全內反射', 'Thin fibres have a smaller critical angle, so total internal reflection occurs more easily'),
    ('光在幼光纖內的速率較快', 'Light travels faster in thin fibres'),
    ('一條粗光纖內的光不能發生全內反射', 'Light cannot undergo total internal reflection in one thick fibre')],
   r'光在一條光纖內多次反射後會混在一起，一條光纖只能傳出「一點」的光。影像由很多點組成，所以要用大量幼光纖，每條負責一小點。臨界角只由折射率決定，與粗幼無關；粗光纖內同樣可以發生全內反射。',
   r'Light is mixed up after many reflections in a fibre, so each fibre carries only one “dot” of light. An image is made of many dots, so a large number of thin fibres is needed, each carrying one small dot. The critical angle depends only on refractive indices, not thickness; total internal reflection also occurs in a thick fibre.')

# app-MC25 中：提高纖芯折射率
mc(T, 2,
   r'若把光纖纖芯的折射率提高，而包層不變，纖芯–包層界面的臨界角，以及纖芯內能被引導的光線與軸的最大夾角，會怎樣改變？',
   r'If the refractive index of the core of an optical fibre is increased while the cladding is unchanged, how will the critical angle of the core–cladding boundary and the maximum angle between a guided ray in the core and the axis change?',
   ('臨界角減小；最大夾角增大', 'Critical angle decreases; maximum angle increases'),
   [('臨界角增大；最大夾角增大', 'Critical angle increases; maximum angle increases'),
    ('臨界角減小；最大夾角減小', 'Critical angle decreases; maximum angle decreases'),
    ('臨界角增大；最大夾角減小', 'Critical angle increases; maximum angle decreases')],
   r'$\sin C=\dfrac{n_2}{n_1}$，$n_1$ 增大，$C$ 減小。最大夾角 $=90^\circ-C$，所以增大。',
   r'$\sin C=\dfrac{n_2}{n_1}$; increasing $n_1$ decreases $C$. The maximum angle is $90^\circ-C$, so it increases.')

# app-MC26 中：沒有包層的玻璃纖維浸在水中
n1, nw = 1.50, 1.33
Cw = crit(n1, nw)
mc(T, 2,
   r'一條沒有包層的玻璃纖維（折射率 1.50）浸在水（折射率 1.33）中。纖維內的光線與纖維的軸所成的角最大可以是多少，仍能在纖維表面發生全內反射？',
   r'A glass fibre without cladding (refractive index 1.50) is immersed in water (refractive index 1.33). What is the maximum angle between a ray in the fibre and the axis of the fibre such that the ray is still totally internally reflected at the surface of the fibre?',
   deg(90 - Cw), [deg(90 - crit(n1)), deg(Cw), deg(crit(n1))],
   r'玻璃–水：$\sin C=\dfrac{1.33}{1.50}$，$C=%s$；最大夾角 $=90^\circ-C=%s$。%s 是纖維在空氣中的情況（$90^\circ-%s$）；%s 及 %s 是臨界角，不是與軸的夾角。' % (deg(Cw), deg(90 - Cw), deg(90 - crit(n1)), deg(crit(n1)), deg(Cw), deg(crit(n1))),
   r'Glass–water: $\sin C=\dfrac{1.33}{1.50}$, $C=%s$; maximum angle $=90^\circ-C=%s$. %s is for the fibre in air ($90^\circ-%s$); %s and %s are critical angles, not angles with the axis.' % (deg(Cw), deg(90 - Cw), deg(90 - crit(n1)), deg(crit(n1)), deg(Cw), deg(crit(n1))))

# app-MC27 中：外面介質的最大折射率
ng = 1.50
nmax = ng * sind(45)
mc(T, 2,
   r'一塊 45° 直角玻璃稜鏡（折射率 1.50）用作感應器。光線在稜鏡內以入射角 45° 射到斜面。若要光線在斜面發生全內反射，斜面外的介質的折射率最大可以是多少？',
   r'A 45° right-angled glass prism (refractive index 1.50) is used as a sensor. A ray in the prism hits the hypotenuse face at an angle of incidence of 45°. What is the maximum refractive index of the medium outside the hypotenuse face for the ray to be totally internally reflected?',
   sf(nmax, 3), [sf(1 / sind(45), 3), sf(ng / sind(45), 3), '1.50'],
   r'要全內反射，需要 $C\le45^\circ$：$\sin C=\dfrac{n_2}{1.50}\le\sin45^\circ$，$n_2\le1.50\sin45^\circ=%s$。所以只要稜鏡碰到幾乎任何液體，全內反射便會停止。%s 是 $\dfrac{1}{\sin45^\circ}$（稜鏡本身的最小折射率）；%s 是把 $\sin45^\circ$ 放錯位置；1.50 時兩邊折射率相同，根本沒有臨界角。' % (sf(nmax, 3), sf(1 / sind(45), 3), sf(ng / sind(45), 3)),
   r'Total internal reflection needs $C\le45^\circ$: $\sin C=\dfrac{n_2}{1.50}\le\sin45^\circ$, so $n_2\le1.50\sin45^\circ=%s$. Hence almost any liquid touching the prism stops the total internal reflection. %s is $\dfrac{1}{\sin45^\circ}$ (the minimum index of the prism itself); %s puts $\sin45^\circ$ in the wrong place; with 1.50 both sides have the same index and there is no critical angle at all.' % (sf(nmax, 3), sf(1 / sind(45), 3), sf(ng / sind(45), 3)))

# ---------- app MC 難 ----------
# app-MC28 難：最大入射角（接收角）
n1, n2 = 1.50, 1.46
C = crit(n1, n2)
th = 90 - C
alpha = asind(n1 * sind(th))
fa = figs(fibre_fig, dth=13, entry=(20, r'$\alpha$'), ncore='1.50', nclad='1.46')
mc(T, 3,
   r'空氣中的一條光線以入射角 $\alpha$ 射到一條筆直光纖纖芯的平端面中心，端面與光纖的軸垂直，如下圖所示（不按比例）。纖芯和包層的折射率分別為 1.50 和 1.46。若光線要在纖芯–包層界面發生全內反射，$\alpha$ 最大是多少？',
   r'A ray in air hits the centre of the flat end face of the core of a straight optical fibre at an angle of incidence $\alpha$. The end face is perpendicular to the axis of the fibre, as shown (not to scale). The refractive indices of the core and the cladding are 1.50 and 1.46 respectively. What is the maximum value of $\alpha$ for the ray to be totally internally reflected at the core–cladding boundary?',
   deg(alpha), [deg(th), deg(asind(sind(th) / n1)), deg(C)],
   r'$\sin C=\dfrac{1.46}{1.50}$，$C=%s$。纖芯內光線與軸的最大夾角 $=90^\circ-C=%s$，即端面的折射角。$1\times\sin\alpha=1.50\sin%s$，$\alpha=%s$。%s 是忘了端面的折射；%s 是在端面用錯斯涅耳定律的方向；%s 是臨界角。' % (deg(C), deg(th), deg(th), deg(alpha), deg(th), deg(asind(sind(th) / n1)), deg(C)),
   r'$\sin C=\dfrac{1.46}{1.50}$, $C=%s$. The maximum angle between the ray in the core and the axis is $90^\circ-C=%s$, which is the angle of refraction at the end face. $1\times\sin\alpha=1.50\sin%s$, $\alpha=%s$. %s ignores refraction at the end face; %s applies Snell’s law the wrong way round at the end face; %s is the critical angle.' % (deg(C), deg(th), deg(th), deg(alpha), deg(th), deg(asind(sind(th) / n1)), deg(C)),
   **fa)

# app-MC29 難：最快與最慢路徑的時間差
L_, n1, n2 = 8.0e3, 1.50, 1.47
t_ax = L_ * n1 / C_LIGHT
t_zz = t_ax * n1 / n2
dt = t_zz - t_ax
dt_bad = L_ * (n1 / n2 - 1) / C_LIGHT
mc(T, 3,
   r'一條長 8.0 km 的筆直光纖，纖芯和包層的折射率分別為 1.50 和 1.47。光脈衝中，一部分光沿軸前進，另一部分以剛好等於臨界角的入射角不斷在纖芯–包層界面發生全內反射。兩部分光到達另一端的時間相差多少？（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
   r'A straight optical fibre is 8.0 km long. The refractive indices of the core and the cladding are 1.50 and 1.47 respectively. In a light pulse, some light travels along the axis, while some is totally internally reflected repeatedly at the core–cladding boundary with an angle of incidence just equal to the critical angle. What is the difference in the times taken by the two parts to reach the other end? (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
   sf(dt * 1e6, 3) + r' $\mu$s', [sf(dt_bad * 1e6, 3) + r' $\mu$s', sf(t_zz * 1e6, 3) + r' $\mu$s', sf(t_ax * 1e6, 3) + r' $\mu$s'],
   r'沿軸：$t_1=\dfrac{n_1L}{c}=\dfrac{(1.50)(8.0\times10^{3})}{3.00\times10^{8}}=%s$ $\mu$s。曲折路徑每段與軸夾 $90^\circ-C$，總長 $=\dfrac{L}{\sin C}=L\dfrac{n_1}{n_2}$，$t_2=t_1\times\dfrac{1.50}{1.47}=%s$ $\mu$s。時間差 $=%s$ $\mu$s。%s $\mu$s 是誤用真空中的光速；另外兩個數值分別是 $t_2$ 及 $t_1$，不是時間差。' % (sf(t_ax * 1e6, 3), sf(t_zz * 1e6, 3), sf(dt * 1e6, 3), sf(dt_bad * 1e6, 3)),
   r'Along the axis: $t_1=\dfrac{n_1L}{c}=\dfrac{(1.50)(8.0\times10^{3})}{3.00\times10^{8}}=%s$ $\mu$s. Each segment of the zigzag path makes $90^\circ-C$ with the axis, so its total length is $\dfrac{L}{\sin C}=L\dfrac{n_1}{n_2}$ and $t_2=t_1\times\dfrac{1.50}{1.47}=%s$ $\mu$s. Difference $=%s$ $\mu$s. %s $\mu$s wrongly uses the speed of light in vacuum; the other two values are $t_2$ and $t_1$, not the difference.' % (sf(t_ax * 1e6, 3), sf(t_zz * 1e6, 3), sf(dt * 1e6, 3), sf(dt_bad * 1e6, 3)))

# app-MC30 難：水底攝影機的稜鏡
nw = 1.33
nmin = nw / sind(45)
mc(T, 3,
   r'一部水底攝影機的稜鏡潛望鏡要完全浸在水（折射率 1.33）中使用，稜鏡的斜面直接接觸水。光線以入射角 45° 射到 45° 直角稜鏡的斜面。若要光線在斜面發生全內反射，稜鏡物料的折射率最少要是多少？',
   r'The prism periscope of an underwater camera is used completely immersed in water (refractive index 1.33), with the hypotenuse faces of the prisms in direct contact with water. A ray hits the hypotenuse face of a 45° right-angled prism at an angle of incidence of 45°. What is the minimum refractive index of the prism material for total internal reflection to occur at the hypotenuse face?',
   sf(nmin, 3), [sf(1 / sind(45), 3), sf(nw * sind(45), 3), '2.42'],
   r'需要 $C\le45^\circ$：$\sin C=\dfrac{1.33}{n}\le\sin45^\circ$，$n\ge\dfrac{1.33}{\sin45^\circ}=%s$。%s 是稜鏡在空氣中的情況；%s 是把 $\sin45^\circ$ 乘錯了位置；2.42（鑽石）雖然可行，但不是最小值。' % (sf(nmin, 3), sf(1 / sind(45), 3), sf(nw * sind(45), 3)),
   r'We need $C\le45^\circ$: $\sin C=\dfrac{1.33}{n}\le\sin45^\circ$, so $n\ge\dfrac{1.33}{\sin45^\circ}=%s$. %s is the case of a prism in air; %s multiplies by $\sin45^\circ$ instead of dividing; 2.42 (diamond) would work but is not the minimum.' % (sf(nmin, 3), sf(1 / sind(45), 3), sf(nw * sind(45), 3)))

# app-MC31 難：所有射入端面的光都被困住
nmin = math.sqrt(2)
mc(T, 3,
   r'一枝圓柱形透明棒放在空氣中，棒的平端面與軸垂直。光可以任何入射角（0° 至接近 90°）由空氣射入端面，然後射到棒的側面。若要所有射入端面的光都在側面發生全內反射，棒的折射率最少要是多少？',
   r'A cylindrical transparent rod is placed in air. Its flat end face is perpendicular to its axis. Light can enter the end face from air at any angle of incidence (0° to nearly 90°) and then hits the side of the rod. What is the minimum refractive index of the rod such that all light entering the end face is totally internally reflected at the side?',
   sf(nmin, 3), [sf(1 / sind(60), 3), '1.50', sf(1 / sind(30), 3)],
   r'端面的入射角越大，折射角 $r$ 越大，側面的入射角 $90^\circ-r$ 便越小，所以最難被困住的是入射角接近 $90^\circ$ 的光線，此時 $1\times\sin90^\circ=n\sin r$，即 $\sin r=\dfrac{1}{n}$。側面的入射角 $=90^\circ-r$，要求 $\sin(90^\circ-r)=\cos r\ge\sin C=\dfrac{1}{n}$。最壞情況 $\cos r=\sqrt{1-\dfrac{1}{n^2}}\ge\dfrac{1}{n}$，即 $n^2-1\ge1$，得 $n^2\ge2$，$n\ge\sqrt{2}=%s$。%s 及 %s 分別是 $\dfrac{1}{\sin60^\circ}$ 及 $\dfrac{1}{\sin30^\circ}$，沒有根據；1.50 雖然可行，但不是最小值。' % (sf(nmin, 3), sf(1 / sind(60), 3), sf(1 / sind(30), 3)),
   r'The larger the angle of incidence at the end face, the larger the angle of refraction $r$ and the smaller the angle of incidence $90^\circ-r$ at the side. So the hardest ray to trap enters at nearly $90^\circ$, for which $1\times\sin90^\circ=n\sin r$, i.e. $\sin r=\dfrac{1}{n}$. The angle of incidence at the side is $90^\circ-r$, and we need $\sin(90^\circ-r)=\cos r\ge\sin C=\dfrac{1}{n}$. In the worst case $\cos r=\sqrt{1-\dfrac{1}{n^2}}\ge\dfrac{1}{n}$, i.e. $n^2-1\ge1$, giving $n^2\ge2$, $n\ge\sqrt{2}=%s$. %s and %s are $\dfrac{1}{\sin60^\circ}$ and $\dfrac{1}{\sin30^\circ}$, which have no basis; 1.50 would work but is not the minimum.' % (sf(nmin, 3), sf(1 / sind(60), 3), sf(1 / sind(30), 3)))

# app-MC32 難：斜射入直角稜鏡
ng = 1.50
r20 = asind(sind(20) / ng)
iAC = 45 - r20
Cg = crit(ng)
poly = rt_prism(3.0, 0)
d0 = (sind(20), cosd(20))
p0 = (1.2 - 1.6 * d0[0], -1.6 * d0[1])
ar = arc(1.2, 0, 250, 270, 0.75, r'$20^\circ$', 1.3)
fo = {L: prism_fig(L, poly, ng, 1.0, p0, d0, names=['B', 'A', 'C'], normals=('in',), stop=2,
                   extra=dashed(1.2, -1.0, 1.2, 0.8) + ar)[0] for L in ('zh', 'en')}
_, ev = trace(poly, ng, 1.0, p0, d0)
assert abs(ev[1][2] - iAC) < 0.05
mc(T, 3,
   r'一條光線以入射角 20° 射到 45° 直角玻璃稜鏡（折射率 1.50）的 AB 面，然後射到斜面 AC，如下圖所示。光線在 AC 面的入射角是多少？光線在 AC 面會怎樣？',
   r'A ray of light hits face AB of a 45° right-angled glass prism (refractive index 1.50) at an angle of incidence of 20° and then reaches the hypotenuse face AC, as shown. What is the angle of incidence at face AC, and what happens to the ray there?',
   ('%s，折射出空氣' % deg(iAC), '%s, refracted out into air' % deg(iAC)),
   [('%s，發生全內反射' % deg(45 + r20), '%s, totally internally reflected' % deg(45 + r20)),
    ('45°，發生全內反射', '45°, totally internally reflected'),
    ('%s，發生全內反射' % deg(iAC), '%s, totally internally reflected' % deg(iAC))],
   r'AB 面：$\sin r=\dfrac{\sin20^\circ}{1.50}$，$r=%s$。光線偏向 AC 的法線一邊，在 AC 面的入射角 $=45^\circ-%s=%s$。$C=\sin^{-1}\dfrac{1}{1.50}=%s$，入射角小於臨界角，光線折射出空氣。%s 是把角度加錯了；45° 只適用於垂直射入 AB 的光線。' % (deg(r20), deg(r20), deg(iAC), deg(Cg), deg(45 + r20)),
   r'At AB: $\sin r=\dfrac{\sin20^\circ}{1.50}$, $r=%s$. The ray is tilted towards the normal of AC, so the angle of incidence at AC is $45^\circ-%s=%s$. $C=\sin^{-1}\dfrac{1}{1.50}=%s$; the angle of incidence is less than the critical angle, so the ray is refracted out into air. %s comes from adding instead of subtracting; 45° only applies to a ray entering AB normally.' % (deg(r20), deg(r20), deg(iAC), deg(Cg), deg(45 + r20)),
   fig_zh=fo['zh'], fig_en=fo['en'])

# app-MC33 難：設計包層折射率
n1 = 1.52
n2 = n1 * sind(78)
mc(T, 3,
   r'工程師設計一條光纖，纖芯折射率為 1.52。他要求纖芯內與軸成 12° 或以下的所有光線，都能在纖芯–包層界面發生全內反射。包層的折射率應該怎樣？',
   r'An engineer designs an optical fibre with a core of refractive index 1.52. He requires all rays in the core making 12° or less with the axis to be totally internally reflected at the core–cladding boundary. What should the refractive index of the cladding be?',
   ('最大為 %s' % sf(n2, 3), 'At most %s' % sf(n2, 3)),
   [('最少為 %s' % sf(n2, 3), 'At least %s' % sf(n2, 3)),
    ('最大為 %s' % sf(n1 / sind(78), 3), 'At most %s' % sf(n1 / sind(78), 3)),
    ('最少為 %s' % sf(n1 / sind(78), 3), 'At least %s' % sf(n1 / sind(78), 3))],
   r'與軸成 12° 的光線，入射角 $=78^\circ$，需要 $C\le78^\circ$：$\sin C=\dfrac{n_2}{1.52}\le\sin78^\circ$，$n_2\le%s$。包層折射率越小，臨界角越小，越容易全內反射，所以是「最大值」。%s 是把 $\sin78^\circ$ 放錯位置（而且比纖芯還大）。' % (sf(n2, 3), sf(n1 / sind(78), 3)),
   r'A ray at 12° to the axis has an angle of incidence of 78°, so we need $C\le78^\circ$: $\sin C=\dfrac{n_2}{1.52}\le\sin78^\circ$, $n_2\le%s$. A smaller cladding index gives a smaller critical angle and makes total internal reflection easier, so this is a maximum. %s puts $\sin78^\circ$ in the wrong place (and is even larger than the core index).' % (sf(n2, 3), sf(n1 / sind(78), 3)))


# ---------- app SQ ----------
def porro(L, xs=(-0.6,), names=('A', 'B', 'C'), n=1.5, nout=1.0, extra=''):
    poly = rt_prism(3.0, 225, 0, 0)
    b = PIC + poly_draw(poly, list(names))
    for x in xs:
        pts, ev = trace(poly, n, nout, (x, -3.3), (0, 1), out_len=1.2)
        b += path(pts)
    return b + extra + END


# app-SQ1 易：光纖基本
n1, n2, iP = 1.49, 1.42, 78
C = crit(n1, n2)
ff = figs(fibre_fig, dth=12, ncore='1.49', nclad='1.42', P=(0, 'P', '$78^\\circ$'))
sq(T, 1,
   r'下圖顯示一條筆直光纖的一小段（不按比例）。纖芯的折射率為 1.49，包層的折射率為 1.42。纖芯內的一條光線以入射角 78° 射到纖芯–包層界面的 P 點。',
   r'The figure shows a short section of a straight optical fibre (not to scale). The refractive index of the core is 1.49 and that of the cladding is 1.42. A ray in the core hits the core–cladding boundary at P with an angle of incidence of 78°.',
   [P(1, 1, r'寫出光線在 P 點發生的現象的名稱。', r'Name the phenomenon that occurs to the ray at P.',
      r'全內反射 \quad 1', r'Total internal reflection \quad 1', '1'),
    P(2, 3, r'寫出發生這個現象的兩個條件。', r'State two conditions for this phenomenon to occur.',
      r'光由光密介質射向光疏介質（纖芯的折射率大於包層）\quad 1\\ 入射角大於臨界角 \quad 1',
      r'Light travels from an optically denser medium towards a less dense medium (core index greater than cladding index) \quad 1\\ The angle of incidence is greater than the critical angle \quad 1', '1+1'),
    P(2, 2, r'求纖芯–包層界面的臨界角。', r'Find the critical angle of the core–cladding boundary.',
      r'$\sin C=\dfrac{1.42}{1.49}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C),
      r'$\sin C=\dfrac{1.42}{1.49}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C), '1M+1A'),
    P(1, 2, r'由此解釋為何光線在 P 點發生 (a) 的現象。', r'Hence explain why the phenomenon in (a) occurs at P.',
      r'入射角 $78^\circ$ 大於臨界角 $%s$ \quad 1' % deg(C),
      r'The angle of incidence $78^\circ$ is greater than the critical angle $%s$ \quad 1' % deg(C), '1')],
   **ff)

# app-SQ2 易：稜鏡潛望鏡
ng = 1.50
C = crit(ng)
fp = figs(periscope)
sq(T, 1,
   r'下圖顯示一個用兩塊 45° 直角玻璃稜鏡製成的潛望鏡。來自物體的光線垂直射入上方稜鏡，玻璃的折射率為 1.50。',
   r'The figure shows a periscope made with two 45° right-angled glass prisms. A ray from an object enters the upper prism normally. The refractive index of the glass is 1.50.',
   [P(1, 1, r'光線射到上方稜鏡斜面時的入射角是多少？', r'What is the angle of incidence of the ray at the hypotenuse face of the upper prism?',
      r'$45^\circ$ \quad 1', r'$45^\circ$ \quad 1', '1'),
    P(2, 2, r'求玻璃–空氣界面的臨界角。', r'Find the critical angle of the glass–air boundary.',
      r'$\sin C=\dfrac{1}{1.50}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C), r'$\sin C=\dfrac{1}{1.50}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C), '1M+1A'),
    P(2, 3, r'解釋為何光線在斜面被反射，並寫出光線方向改變了多少度。', r'Explain why the ray is reflected at the hypotenuse face, and state the angle through which its direction is turned.',
      r'入射角 $45^\circ$ 大於臨界角 $%s$，發生全內反射 \quad 1\\ 方向改變 $90^\circ$ \quad 1' % deg(C),
      r'The angle of incidence $45^\circ$ is greater than the critical angle $%s$, so total internal reflection occurs \quad 1\\ The direction is turned through $90^\circ$ \quad 1' % deg(C), '1+1'),
    P(2, 3, r'潛望鏡管不小心入了水，上方稜鏡斜面的外面變成水（折射率 1.33）。光線在斜面會否發生全內反射？以計算支持你的答案。', r'Water accidentally leaks into the periscope tube, so the outside of the hypotenuse face of the upper prism is now in contact with water (refractive index 1.33). Is the ray still totally internally reflected at the hypotenuse face? Support your answer with a calculation.',
      r'玻璃–水：$\sin C=\dfrac{1.33}{1.50}$，$C=%s$ \quad 1\\ $45^\circ<C$，不會全內反射，大部分光折射進入水中，看到的像很暗 \quad 1' % deg(crit(ng, 1.33)),
      r'Glass–water: $\sin C=\dfrac{1.33}{1.50}$, $C=%s$ \quad 1\\ $45^\circ<C$, so there is no total internal reflection; most light is refracted into the water and the image seen is very dim \quad 1' % deg(crit(ng, 1.33)), '1+1')],
   **fp)

# app-SQ3 易：內窺鏡
sq(T, 1,
   r'醫生用內窺鏡檢查病人的胃部。內窺鏡內有兩束光纖：一束是照明用的光纖，另一束是影像光纖。每條光纖都由纖芯及包層組成。',
   r'A doctor uses an endoscope to examine a patient’s stomach. The endoscope contains two bundles of optical fibres: a light-carrying bundle and an image bundle. Each fibre consists of a core and a cladding.',
   [P(2, 3, r'照明光纖束內光纖的排列不必整齊，但影像光纖束內每條光纖在兩端的排列次序必須相同。解釋原因。', r'The fibres in the light-carrying bundle need not be arranged in order, but each fibre in the image bundle must be in the same position at both ends. Explain why.',
      r'影像光纖束內每條光纖只把物體一小點的光傳到另一端 \quad 1\\ 兩端排列相同，各點在目鏡的位置才與物體上的位置對應，影像不會被打亂；照明光纖只負責送光，排列無關 \quad 1',
      r'Each fibre in the image bundle carries the light from only one small point of the object to the other end \quad 1\\ Only if the arrangement is the same at both ends do the points appear in the same relative positions, so the image is not scrambled; the light-carrying fibres only deliver light, so their order does not matter \quad 1', '1+1'),
    P(2, 2, r'每條光纖的纖芯折射率為 1.56，包層折射率為 1.50。求纖芯–包層界面的臨界角。', r'The core of each fibre has refractive index 1.56 and the cladding has refractive index 1.50. Find the critical angle of the core–cladding boundary.',
      r'$\sin C=\dfrac{1.50}{1.56}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(crit(1.56, 1.50)),
      r'$\sin C=\dfrac{1.50}{1.56}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(crit(1.56, 1.50)), '1M+1A'),
    P(2, 3, r'寫出包層的兩個作用。', r'State two functions of the cladding.',
      r'包層折射率比纖芯小，令纖芯內的光可以發生全內反射 \quad 1\\ 保護纖芯表面免被刮花或沾污，並防止相鄰光纖接觸時漏光 \quad 1',
      r'The cladding has a lower refractive index than the core, so total internal reflection can occur in the core \quad 1\\ It protects the core surface from scratches or dirt and prevents light leaking between neighbouring fibres in contact \quad 1', '1+1')])

# app-SQ4 易：鑽石與玻璃仿製品
nd, ngl, pav = 2.42, 1.46, 42.0
Cd, Cgl = crit(nd), crit(ngl)
fd = figs(lambda L: diamond(L, pav=pav, n=nd, angle_lab=r'$42^\circ$', plab=('P', 'Q'))[0])
_, evd = diamond('zh', pav=pav, n=nd)
iQ = evd[2][2]
sq(T, 1,
   r'下圖顯示一顆切割好的鑽石的截面（折射率 2.42）。一條光線垂直射入鑽石的頂面，在 P 點以入射角 42° 射到下方的一個面，其後射到 Q 點，最後射出鑽石。',
   r'The figure shows the cross-section of a cut diamond (refractive index 2.42). A ray enters the top face of the diamond normally, hits a lower face at P with an angle of incidence of 42°, then reaches Q and finally leaves the diamond.',
   [P(2, 2, r'求鑽石–空氣界面的臨界角。', r'Find the critical angle of the diamond–air boundary.',
      r'$\sin C=\dfrac{1}{2.42}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Cd), r'$\sin C=\dfrac{1}{2.42}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Cd), '1M+1A'),
    P(2, 2, r'光線在 Q 點的入射角為 %s。光線在 P 點及 Q 點會怎樣？加以解釋。' % deg(iQ), r'The angle of incidence of the ray at Q is %s. What happens to the ray at P and at Q? Explain.' % deg(iQ),
      r'兩點的入射角（$42^\circ$、$%s^\circ$）都大於臨界角 \quad 1\\ 兩點都發生全內反射 \quad 1' % a1(iQ),
      r'The angles of incidence at both points ($42^\circ$, $%s^\circ$) are greater than the critical angle \quad 1\\ Total internal reflection occurs at both points \quad 1' % a1(iQ), '1+1'),
    P(2, 3, r'一件形狀相同的玻璃仿製品的折射率為 1.46。求它的臨界角，並說明同一條光線在 P 點會怎樣。', r'A glass imitation of the same shape has a refractive index of 1.46. Find its critical angle and state what happens to the same ray at P.',
      r'$C=\sin^{-1}\dfrac{1}{1.46}=%s$ \quad 1A\\ $42^\circ<C$，光線在 P 點折射離開仿製品（只有小部分反射），所以仿製品沒有那麼閃亮 \quad 1' % deg(Cgl),
      r'$C=\sin^{-1}\dfrac{1}{1.46}=%s$ \quad 1A\\ $42^\circ<C$, so the ray is refracted out of the imitation at P (only a little is reflected), making it less sparkling \quad 1' % deg(Cgl), '1A+1')],
   **fd)

# app-SQ5 易：雙筒望遠鏡內的直角稜鏡
ng = 1.52
C = crit(ng)
fpo = figs(porro, xs=(-0.6,))
sq(T, 1,
   r'雙筒望遠鏡內有 45° 直角玻璃稜鏡 ABC（折射率 1.52）。一條光線垂直射入斜面 BC，如下圖所示。',
   r'A pair of binoculars contains 45° right-angled glass prisms ABC (refractive index 1.52). A ray enters the hypotenuse face BC normally, as shown.',
   [P(1, 1, r'光線射到 AB 面時的入射角是多少？', r'What is the angle of incidence of the ray at face AB?',
      r'$45^\circ$ \quad 1', r'$45^\circ$ \quad 1', '1'),
    P(2, 2, r'求玻璃的臨界角。', r'Find the critical angle of the glass.',
      r'$\sin C=\dfrac{1}{1.52}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C), r'$\sin C=\dfrac{1}{1.52}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C), '1M+1A'),
    P(2, 3, r'描述光線離開稜鏡前的路徑，並寫出光線離開稜鏡時的方向與原來方向的關係。', r'Describe the path of the ray before it leaves the prism, and state how its final direction is related to its original direction.',
      r'光線在 AB 面及 AC 面各發生一次全內反射（入射角 $45^\circ>C$）\quad 1\\ 光線垂直離開 BC 面，方向與原來相反（轉了 $180^\circ$）\quad 1',
      r'The ray is totally internally reflected once at AB and once at AC (angle of incidence $45^\circ>C$) \quad 1\\ It leaves BC normally, travelling in the opposite direction (turned through $180^\circ$) \quad 1', '1+1')],
   **fpo)

# app-SQ6 易：液位感應器
ng, nl = 1.50, 1.36
Ca, Cl = crit(ng), crit(ng, nl)
fsn = figs(sensor_fig)
sq(T, 1,
   r'下圖顯示一個液位感應器。玻璃棒（折射率 1.50）的下端有兩個斜面，光源發出的光以入射角 45° 射到斜面。圖中顯示棒在空氣中時光線的路徑。',
   r'The figure shows a liquid-level sensor. The lower end of a glass rod (refractive index 1.50) has two sloping faces. Light from the source hits the sloping faces at an angle of incidence of 45°. The figure shows the path of the light when the rod is in air.',
   [P(2, 2, r'求玻璃–空氣界面的臨界角。', r'Find the critical angle of the glass–air boundary.',
      r'$\sin C=\dfrac{1}{1.50}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Ca), r'$\sin C=\dfrac{1}{1.50}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Ca), '1M+1A'),
    P(2, 3, r'解釋為何棒在空氣中時，光會回到光偵測器。', r'Explain why light returns to the detector when the rod is in air.',
      r'入射角 $45^\circ$ 大於臨界角，光在兩個斜面各發生一次全內反射 \quad 1\\ 光轉了 $180^\circ$，沿棒向上射回偵測器 \quad 1',
      r'The angle of incidence $45^\circ$ is greater than the critical angle, so light is totally internally reflected at each sloping face \quad 1\\ It is turned through $180^\circ$ and travels back up the rod to the detector \quad 1', '1+1'),
    P(3, 4, r'液體（折射率 1.36）的液面上升至浸過棒的下端。求玻璃–液體界面的臨界角，並解釋為何光偵測器收到的光大減。', r'The liquid (refractive index 1.36) rises to cover the lower end of the rod. Find the critical angle of the glass–liquid boundary and explain why the light received by the detector drops sharply.',
      r'$\sin C=\dfrac{1.36}{1.50}$，$C=%s$ \quad 1M+1A\\ 入射角 $45^\circ$ 小於臨界角，大部分光折射進入液體，不能回到偵測器 \quad 1' % deg(Cl),
      r'$\sin C=\dfrac{1.36}{1.50}$, $C=%s$ \quad 1M+1A\\ The angle of incidence $45^\circ$ is less than the critical angle, so most light is refracted into the liquid and does not return to the detector \quad 1' % deg(Cl), '1M+1A+1')],
   **fsn)

# ---------- app SQ 中 ----------
# app-SQ7 中：端面射入，入射角不夠大
n1, n2 = 1.48, 1.43
r_ = asind(sind(30) / n1)
iP = 90 - r_
C = crit(n1, n2)
ff = figs(fibre_fig, dth=20, entry=(30, r'$30^\circ$'), ncore='1.48', nclad='1.43', P=(0, 'P', None), upto=1)
sq(T, 2,
   r'空氣中的一條光線以入射角 30° 射到一條筆直光纖纖芯的平端面，端面與光纖的軸垂直。光線折射後射到纖芯–包層界面的 P 點，如下圖所示（不按比例）。纖芯和包層的折射率分別為 1.48 和 1.43。',
   r'A ray in air hits the flat end face of the core of a straight optical fibre at an angle of incidence of 30°. The end face is perpendicular to the axis of the fibre. After refraction, the ray reaches P on the core–cladding boundary, as shown (not to scale). The refractive indices of the core and the cladding are 1.48 and 1.43 respectively.',
   [P(2, 2, r'求光線在端面的折射角。', r'Find the angle of refraction of the ray at the end face.',
      r'$1\times\sin30^\circ=1.48\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % deg(r_), r'$1\times\sin30^\circ=1.48\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % deg(r_), '1M+1A'),
    P(1, 1, r'求光線在 P 點的入射角。', r'Find the angle of incidence of the ray at P.',
      r'$i=90^\circ-%s=%s$ \quad 1A' % (deg(r_), deg(iP)), r'$i=90^\circ-%s=%s$ \quad 1A' % (deg(r_), deg(iP)), '1A'),
    P(2, 2, r'求纖芯–包層界面的臨界角。', r'Find the critical angle of the core–cladding boundary.',
      r'$\sin C=\dfrac{1.43}{1.48}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C), r'$\sin C=\dfrac{1.43}{1.48}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C), '1M+1A'),
    P(1, 2, r'光線在 P 點會怎樣？', r'What happens to the ray at P?',
      r'$%s<C$，光線不會全內反射，大部分折射進入包層（光訊號損失）\quad 1' % deg(iP),
      r'$%s<C$, so there is no total internal reflection; most of the light is refracted into the cladding (signal lost) \quad 1' % deg(iP), '1')],
   **ff)

# app-SQ8 中：海底光纖
Lc, n1 = 90e3, 1.45
v = C_LIGHT / n1
t_ = Lc / v
sq(T, 2,
   r'兩個島嶼之間鋪設了一條長 90 km 的海底光纖，纖芯的折射率為 1.45。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
   r'An undersea optical fibre 90 km long is laid between two islands. The refractive index of its core is 1.45. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
   [P(2, 2, r'求光在纖芯內的速率。', r'Find the speed of light in the core.',
      r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.45}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v, 3),
      r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.45}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v, 3), '1M+1A'),
    P(2, 2, r'求光沿光纖的軸由一端傳到另一端所需的時間。', r'Find the time taken for light to travel along the axis from one end to the other.',
      r'$t=\dfrac{90\times10^{3}}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(v, 3), sci(t_, 3)),
      r'$t=\dfrac{90\times10^{3}}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(v, 3), sci(t_, 3)), '1M+1A'),
    P(2, 3, r'一條光線在纖芯內以某角度不斷發生全內反射前進。解釋為何它比沿軸前進的光較遲到達另一端。', r'A ray travels along the core at an angle, undergoing total internal reflection repeatedly. Explain why it reaches the other end later than light travelling along the axis.',
      r'光在纖芯內的速率相同 \quad 1\\ 曲折路徑比沿軸的路徑長，所以需時較多 \quad 1',
      r'Light has the same speed in the core \quad 1\\ The zigzag path is longer than the path along the axis, so it takes more time \quad 1', '1+1')])

# app-SQ9 中：雨水感應器
ng, nw = 1.50, 1.33
Ca, Cw = crit(ng), crit(ng, nw)
fr = figs(rain, 48)
sq(T, 2,
   r'下圖顯示汽車的雨水感應器。光源發出的光經耦合塊進入擋風玻璃（耦合塊與玻璃的折射率相同），以入射角 48° 射到玻璃的外表面。玻璃的折射率為 1.50，水的折射率為 1.33。',
   r'The figure shows the rain sensor of a car. Light from the source passes through a coupling block into the windscreen (the coupling block has the same refractive index as the glass) and hits the outer surface of the glass at an angle of incidence of 48°. The refractive index of the glass is 1.50 and that of water is 1.33.',
   [P(2, 2, r'求玻璃–空氣界面的臨界角。', r'Find the critical angle of the glass–air boundary.',
      r'$\sin C=\dfrac{1}{1.50}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Ca), r'$\sin C=\dfrac{1}{1.50}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Ca), '1M+1A'),
    P(1, 2, r'解釋為何玻璃外表面乾爽時，光偵測器收到很強的光。', r'Explain why the detector receives strong light when the outer surface of the glass is dry.',
      r'$48^\circ>%s$，光在外表面發生全內反射，全部射到偵測器 \quad 1' % deg(Ca),
      r'$48^\circ>%s$, so light is totally internally reflected at the outer surface and all of it reaches the detector \quad 1' % deg(Ca), '1'),
    P(3, 3, r'下雨時，玻璃外表面有雨點。求玻璃–水界面的臨界角，並解釋光偵測器收到的光有何改變。', r'When it rains, there are raindrops on the outer surface of the glass. Find the critical angle of the glass–water boundary and explain how the light received by the detector changes.',
      r'$\sin C=\dfrac{1.33}{1.50}$，$C=%s$ \quad 1M+1A\\ 有雨點之處 $48^\circ<C$，光折射進入雨點，偵測器收到的光減少 \quad 1' % deg(Cw),
      r'$\sin C=\dfrac{1.33}{1.50}$, $C=%s$ \quad 1M+1A\\ Where there are raindrops, $48^\circ<C$, so light is refracted into the drops and the detector receives less light \quad 1' % deg(Cw), '1M+1A+1'),
    P(2, 3, r'若設計師把光射到外表面的入射角改為 70°，感應器能否偵測雨點？解釋你的答案。', r'If the designer changes the angle of incidence at the outer surface to 70°, can the sensor detect raindrops? Explain your answer.',
      r'不能 \quad 1\\ $70^\circ$ 同時大於兩個臨界角，有沒有雨點都發生全內反射，偵測器收到的光不變 \quad 1',
      r'No \quad 1\\ $70^\circ$ is greater than both critical angles, so total internal reflection occurs with or without raindrops and the detector reading does not change \quad 1', '1+1')],
   **fr)

# app-SQ10 中：單車反光器的物料
nA, nB, nw = 1.40, 1.58, 1.33
CA, CB, CBw = crit(nA), crit(nB), crit(nB, nw)
fpo2 = figs(porro, xs=(-0.7,), names=('', '', ''))
sq(T, 2,
   r'單車後反光器的背面由很多細小的 45° 直角塑膠稜鏡組成。下圖顯示其中一個稜鏡的截面，以及一條射入稜鏡的光線。光線垂直射入斜面，然後以入射角 45° 射到另外兩個面，最後沿反方向射回。廠方考慮兩種塑膠：塑膠 A（折射率 1.40）及塑膠 B（折射率 1.58）。',
   r'The back of a bicycle rear reflector is made of many tiny 45° right-angled plastic prisms. The figure shows the cross-section of one prism and a ray entering it. The ray enters the hypotenuse face normally, hits the other two faces at an angle of incidence of 45° and finally travels back in the opposite direction. The manufacturer considers two plastics: plastic A (refractive index 1.40) and plastic B (refractive index 1.58).',
   [P(2, 3, r'分別求兩種塑膠與空氣界面的臨界角。', r'Find the critical angle of each plastic–air boundary.',
      r'A：$C=\sin^{-1}\dfrac{1}{1.40}=%s$ \quad 1A\\ B：$C=\sin^{-1}\dfrac{1}{1.58}=%s$ \quad 1A' % (deg(CA), deg(CB)),
      r'A: $C=\sin^{-1}\dfrac{1}{1.40}=%s$ \quad 1A\\ B: $C=\sin^{-1}\dfrac{1}{1.58}=%s$ \quad 1A' % (deg(CA), deg(CB)), '1A+1A'),
    P(2, 3, r'應該選用哪一種塑膠？解釋你的答案。', r'Which plastic should be chosen? Explain your answer.',
      r'塑膠 B \quad 1\\ B 的臨界角小於 $45^\circ$，光在兩個面發生全內反射而射回；A 的臨界角大於 $45^\circ$，光會折射出背面 \quad 1',
      r'Plastic B \quad 1\\ The critical angle of B is less than $45^\circ$, so light is totally internally reflected at both faces and returns; for A the critical angle exceeds $45^\circ$, so light is refracted out of the back \quad 1', '1+1'),
    P(3, 4, r'反光器的背面要密封，不讓水進入。若雨水（折射率 1.33）接觸塑膠 B 稜鏡的背面，求該處的臨界角，並解釋反光器會怎樣。', r'The back of the reflector is sealed so that water cannot get in. If rainwater (refractive index 1.33) touches the back faces of a plastic B prism, find the critical angle there and explain what happens to the reflector.',
      r'$\sin C=\dfrac{1.33}{1.58}$ \quad 1M\\ $C=%s$ \quad 1A\\ $45^\circ<C$，光折射進入水中，射回的光大減，反光器變暗 \quad 1' % deg(CBw),
      r'$\sin C=\dfrac{1.33}{1.58}$ \quad 1M\\ $C=%s$ \quad 1A\\ $45^\circ<C$, so light is refracted into the water, much less light returns and the reflector looks dim \quad 1' % deg(CBw), '1M+1A+1')],
   **fpo2)

# app-SQ11 中：指紋掃描器
ng, nsk, nw = 1.60, 1.45, 1.33
Ca, Cs, Cw = crit(ng), crit(ng, nsk), crit(ng, nw)
ffg = {L: finger(L, ng)[0] for L in ('zh', 'en')}
sq(T, 2,
   r'下圖顯示一個指紋掃描器。光線垂直射入一塊 45° 直角玻璃稜鏡（折射率 1.60），以入射角 45° 射到斜面，手指按在斜面上。指紋的凸紋接觸玻璃，凸紋之間有空氣。皮膚的折射率約為 1.45。攝影機收到斜面反射的光。',
   r'The figure shows a fingerprint scanner. Light enters a 45° right-angled glass prism (refractive index 1.60) normally and hits the hypotenuse face at an angle of incidence of 45°. A finger is pressed on the hypotenuse face. The ridges of the fingerprint touch the glass, with air between the ridges. The refractive index of skin is about 1.45. The camera receives the light reflected from the hypotenuse face.',
   [P(2, 3, r'分別求玻璃–空氣界面及玻璃–皮膚界面的臨界角。', r'Find the critical angles of the glass–air boundary and the glass–skin boundary.',
      r'玻璃–空氣：$C=\sin^{-1}\dfrac{1}{1.60}=%s$ \quad 1A\\ 玻璃–皮膚：$C=\sin^{-1}\dfrac{1.45}{1.60}=%s$ \quad 1A' % (deg(Ca), deg(Cs)),
      r'Glass–air: $C=\sin^{-1}\dfrac{1}{1.60}=%s$ \quad 1A\\ Glass–skin: $C=\sin^{-1}\dfrac{1.45}{1.60}=%s$ \quad 1A' % (deg(Ca), deg(Cs)), '1A+1A'),
    P(2, 3, r'解釋為何攝影機的影像中，凸紋接觸之處是暗的，凸紋之間是亮的。', r'Explain why, in the camera image, the places where the ridges touch are dark while the places between the ridges are bright.',
      r'凸紋之間：$45^\circ>%s$，發生全內反射，光射到攝影機，影像亮 \quad 1\\ 凸紋接觸處：$45^\circ<%s$，光折射進入皮膚，反射光少，影像暗 \quad 1' % (deg(Ca), deg(Cs)),
      r'Between the ridges: $45^\circ>%s$, total internal reflection occurs and light reaches the camera, so the image is bright \quad 1\\ Where ridges touch: $45^\circ<%s$, light is refracted into the skin and little is reflected, so the image is dark \quad 1' % (deg(Ca), deg(Cs)), '1+1'),
    P(2, 3, r'若手指沾了水（折射率 1.33），凸紋之間充滿水，影像會怎樣？以計算支持你的答案。', r'If the finger is wet so that the spaces between the ridges are filled with water (refractive index 1.33), what happens to the image? Support your answer with a calculation.',
      r'玻璃–水：$C=\sin^{-1}\dfrac{1.33}{1.60}=%s>45^\circ$ \quad 1\\ 凸紋之間也不發生全內反射，整個影像都暗，看不清指紋 \quad 1' % deg(Cw),
      r'Glass–water: $C=\sin^{-1}\dfrac{1.33}{1.60}=%s>45^\circ$ \quad 1\\ No total internal reflection between the ridges either, so the whole image is dark and the fingerprint cannot be seen clearly \quad 1' % deg(Cw), '1+1')],
   fig_zh=ffg['zh'], fig_en=ffg['en'])

# app-SQ12 中：塑膠導光棒
nr, ir = 1.56, 40
r_ = asind(sind(ir) / nr)
iS = 90 - r_
Cr = crit(nr)
rod = [(0, -0.55), (6.4, -0.55), (6.4, 0.55), (0, 0.55)]
d0 = (cosd(ir), sind(ir))
p0 = (-1.4 * d0[0], -0.25 - 1.4 * d0[1])
def rodfig(L):
    t = LAB[L]
    ex = dashed(-1.2, -0.25, 0.8, -0.25) + arc(0, -0.25, 180, 180 + ir, 0.7, r'$%d^\circ$' % ir, 1.05)
    ex += r'\node[right] at (6.9,0.9) {%s};' % (t['air'])
    ex += r'\node at (3.2,-0.95) {%s};' % (t['plastic'] + (('（$n=%s$）' if L == 'zh' else ' ($n=%s$)') % sf(nr)))
    return prism_fig(L, rod, nr, 1.0, p0, d0, normals=False, out_len=1.3, extra=ex)[0]
_, evr = trace(rod, nr, 1.0, p0, d0)
assert iS > Cr
assert evr[-1][1] == 'out' and abs(evr[-1][2] - r_) < 0.05 and all(abs(e[2] - iS) < 0.05 for e in evr[1:-1])
sq(T, 2,
   r'一枝透明塑膠導光棒（折射率 %s）放在空氣中，兩端的平面與棒的軸垂直。空氣中的一條光線以入射角 $%d^\circ$ 射到左端面，下圖顯示光線在棒內的路徑（不按比例）。' % (sf(nr), ir),
   r'A transparent plastic light guide rod (refractive index %s) is placed in air. Its two flat ends are perpendicular to its axis. A ray in air hits the left end face at an angle of incidence of $%d^\circ$. The figure shows the path of the ray in the rod (not to scale).' % (sf(nr), ir),
   [P(2, 2, r'求光線在左端面的折射角。', r'Find the angle of refraction at the left end face.',
      r'$\sin%d^\circ=%s\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % (ir, sf(nr), deg(r_)), r'$\sin%d^\circ=%s\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % (ir, sf(nr), deg(r_)), '1M+1A'),
    P(2, 3, r'求光線射到棒側面時的入射角，並以計算說明光線為何在側面發生全內反射。', r'Find the angle of incidence of the ray at the side of the rod, and use a calculation to show why the ray is totally internally reflected there.',
      r'$i=90^\circ-%s=%s$ \quad 1A\\ $C=\sin^{-1}\dfrac{1}{%s}=%s$，$i>C$ \quad 1' % (deg(r_), deg(iS), sf(nr), deg(Cr)),
      r'$i=90^\circ-%s=%s$ \quad 1A\\ $C=\sin^{-1}\dfrac{1}{%s}=%s$, so $i>C$ \quad 1' % (deg(r_), deg(iS), sf(nr), deg(Cr)), '1A+1'),
    P(2, 3, r'光線最後由右端面射出。解釋為何光線能夠射出，並寫出射出時的折射角。', r'The ray finally leaves through the right end face. Explain why it can leave, and state the angle of refraction there.',
      r'光線射到右端面的入射角 $=%s$，小於臨界角，所以折射出空氣 \quad 1\\ 折射角 $=%d^\circ$ \quad 1' % (deg(r_), ir),
      r'The angle of incidence at the right end face is $%s$, which is less than the critical angle, so the ray is refracted out \quad 1\\ Angle of refraction $=%d^\circ$ \quad 1' % (deg(r_), ir), '1+1')],
   fig_zh=rodfig('zh'), fig_en=rodfig('en'))

# app-SQ13 中：沒有包層的纖維與水滴
ng, nw = 1.50, 1.33
Ca, Cw = crit(ng), crit(ng, nw)
fb = figs(fibre_fig, dth=32, bare=True, ncore='1.50', drop=0, upto=1)
sq(T, 2,
   r'一條沒有包層的玻璃纖維（折射率 1.50）放在空氣中。纖維內的一條光線與纖維的軸成 32°，射到纖維表面。纖維表面有一滴水（折射率 1.33），如下圖所示（不按比例）。',
   r'A glass fibre without cladding (refractive index 1.50) is placed in air. A ray in the fibre makes 32° with the axis and hits the surface of the fibre. There is a drop of water (refractive index 1.33) on the surface, as shown (not to scale).',
   [P(2, 3, r'求光線在纖維表面的入射角，以及玻璃–空氣界面的臨界角。', r'Find the angle of incidence of the ray at the surface of the fibre and the critical angle of the glass–air boundary.',
      r'$i=90^\circ-32^\circ=58^\circ$ \quad 1A\\ $C=\sin^{-1}\dfrac{1}{1.50}=%s$ \quad 1A' % deg(Ca),
      r'$i=90^\circ-32^\circ=58^\circ$ \quad 1A\\ $C=\sin^{-1}\dfrac{1}{1.50}=%s$ \quad 1A' % deg(Ca), '1A+1A'),
    P(3, 3, r'求玻璃–水界面的臨界角，並說明光線在有水滴之處會怎樣。', r'Find the critical angle of the glass–water boundary and state what happens to the ray where the water drop is.',
      r'$\sin C=\dfrac{1.33}{1.50}$ \quad 1M\\ $C=%s$ \quad 1A\\ $58^\circ<C$，光線折射進入水滴，光由纖維漏出 \quad 1' % deg(Cw),
      r'$\sin C=\dfrac{1.33}{1.50}$ \quad 1M\\ $C=%s$ \quad 1A\\ $58^\circ<C$, so the ray is refracted into the drop and light leaks out of the fibre \quad 1' % deg(Cw), '1M+1A+1'),
    P(2, 3, r'解釋在纖維外加上包層如何解決這個問題。', r'Explain how adding a cladding to the fibre solves this problem.',
      r'光只會射到纖芯–包層界面，不會接觸水滴或污垢 \quad 1\\ 界面兩邊的折射率固定，只要入射角大於纖芯–包層的臨界角便一定全內反射 \quad 1',
      r'Light only meets the core–cladding boundary and never touches water drops or dirt \quad 1\\ The indices on the two sides of the boundary are fixed, so total internal reflection always occurs as long as the angle of incidence exceeds the core–cladding critical angle \quad 1', '1+1')],
   **fb)

# app-SQ14 中：鑽石、立方氧化鋯與玻璃
mats = [(2.42, '鑽石', 'Diamond'), (2.15, '立方氧化鋯', 'Cubic zirconia'), (1.52, '玻璃', 'Glass')]
Cs_ = [crit(n) for n, _, _ in mats]
tz = table([('物料', [m[1] for m in mats]), ('折射率', ['%.2f' % m[0] for m in mats])], hw=2.2, cw=2.4)
te = table([('Material', [m[2] for m in mats]), ('Refractive index', ['%.2f' % m[0] for m in mats])], hw=3.2, cw=2.8)
sq(T, 2,
   r'下表列出三種用來製造首飾「寶石」的透明物料的折射率。三件首飾切割成相同形狀並放在空氣中。',
   r'The table lists the refractive indices of three transparent materials used to make “gemstones” for jewellery. The three pieces are cut into the same shape and placed in air.',
   [P(3, 3, r'求每種物料與空氣界面的臨界角。', r'Find the critical angle of each material–air boundary.',
      r'鑽石：$%s$ \quad 1A\\ 立方氧化鋯：$%s$ \quad 1A\\ 玻璃：$%s$ \quad 1A' % tuple(a1(c) + r'^\circ' for c in Cs_),
      r'Diamond: $%s$ \quad 1A\\ Cubic zirconia: $%s$ \quad 1A\\ Glass: $%s$ \quad 1A' % tuple(a1(c) + r'^\circ' for c in Cs_), '1A+1A+1A'),
    P(2, 2, r'在每件首飾內，都有一條光線以入射角 26° 射到同一個面。在哪一件首飾內，這條光線會發生全內反射？解釋你的答案。', r'In each piece, a ray hits the same face at an angle of incidence of 26°. In which piece is this ray totally internally reflected? Explain your answer.',
      r'只有鑽石 \quad 1\\ 只有鑽石的臨界角（$%s$）小於 $26^\circ$ \quad 1' % deg(Cs_[0]),
      r'Diamond only \quad 1\\ Only the critical angle of diamond ($%s$) is less than $26^\circ$ \quad 1' % deg(Cs_[0]), '1+1'),
    P(1, 2, r'哪一件首飾看起來最閃亮？簡單解釋。', r'Which piece looks the most sparkling? Explain briefly.',
      r'鑽石：臨界角最小，光在內部最多次全內反射，最後集中由頂部射出 \quad 1',
      r'Diamond: it has the smallest critical angle, so light is totally internally reflected the most times inside and finally comes out mainly through the top \quad 1', '1')],
   fig_zh=tz, fig_en=te)

# app-SQ15 中：30°–60°–90° 稜鏡
ng = 1.40
Cg = crit(ng)
r_out = asind(ng * sind(30))
hh = 2.4 * tand(60)
pr3 = [(0, 0), (2.4, 0), (0, hh)]
_, ev3 = trace(pr3, ng, 1.0, (0.8, -1.2), (0, 1))
assert abs(ev3[1][2] - 60) < 0.01 and ev3[1][1] == 'tir' and abs(ev3[2][2] - 30) < 0.01
f3 = {L: prism_fig(L, pr3, ng, 1.0, (0.8, -1.2), (0, 1), names=['B', 'C', 'A'], normals=False, stop=2,
                   extra=r'\node at (0.28,%.2f) {$30^\circ$}; \node at (1.75,0.25) {$60^\circ$};' % (hh - 1.25))[0] for L in ('zh', 'en')}
sq(T, 2,
   r'下圖顯示一塊放在空氣中的玻璃稜鏡 ABC，角 A = 30°，角 B = 90°，角 C = 60°，玻璃的折射率為 1.40。一條光線垂直射入 BC 面，然後射到 AC 面。',
   r'The figure shows a glass prism ABC in air, with angle A = 30°, angle B = 90° and angle C = 60°. The refractive index of the glass is 1.40. A ray enters face BC normally and then hits face AC.',
   [P(1, 1, r'寫出光線在 AC 面的入射角。', r'Write down the angle of incidence of the ray at face AC.',
      r'$60^\circ$ \quad 1A', r'$60^\circ$ \quad 1A', '1A'),
    P(2, 2, r'求玻璃的臨界角，並說明光線在 AC 面會怎樣。', r'Find the critical angle of the glass and state what happens to the ray at face AC.',
      r'$C=\sin^{-1}\dfrac{1}{1.40}=%s$ \quad 1A\\ $60^\circ>C$，發生全內反射 \quad 1' % deg(Cg),
      r'$C=\sin^{-1}\dfrac{1}{1.40}=%s$ \quad 1A\\ $60^\circ>C$, so total internal reflection occurs \quad 1' % deg(Cg), '1A+1'),
    P(3, 4, r'反射光線之後射到 AB 面。求光線在 AB 面的入射角，並求它射出空氣時的折射角。', r'The reflected ray then reaches face AB. Find the angle of incidence at face AB and the angle of refraction as it leaves into air.',
      r'反射光線與 AB 面的法線成 $30^\circ$，入射角 $=30^\circ$ \quad 1A\\ $1.40\sin30^\circ=\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % deg(r_out),
      r'The reflected ray makes $30^\circ$ with the normal to AB, so the angle of incidence is $30^\circ$ \quad 1A\\ $1.40\sin30^\circ=\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % deg(r_out), '1A+1M+1A')],
   fig_zh=f3['zh'], fig_en=f3['en'])

# app-SQ16 中：噴水池的「光柱」
nw = 1.33
Cw = crit(nw)
sq(T, 2,
   r'噴水池底部的燈把光射入一條由噴嘴向上噴出、然後彎曲落下的水柱（水的折射率 1.33）。在水柱平滑的部分，水柱的側面看起來較暗；在水柱落到地面散開成水點的位置，卻看見明亮的光。',
   r'A lamp at the bottom of a fountain sends light into a jet of water that rises from the nozzle and then curves down (refractive index of water 1.33). Along the smooth part of the jet the sides look fairly dark, but bright light is seen where the jet hits the ground and breaks into drops.',
   [P(2, 2, r'求水–空氣界面的臨界角。', r'Find the critical angle of the water–air boundary.',
      r'$\sin C=\dfrac{1}{1.33}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Cw), r'$\sin C=\dfrac{1}{1.33}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Cw), '1M+1A'),
    P(1, 2, r'水柱內的一條光線以入射角 65° 射到水柱的側面。它會怎樣？', r'A ray in the jet hits the side of the jet at an angle of incidence of 65°. What happens to it?',
      r'$65^\circ>C$，發生全內反射，光留在水柱內 \quad 1', r'$65^\circ>C$, so it is totally internally reflected and stays in the jet \quad 1', '1'),
    P(2, 3, r'解釋為何在水柱散開成水點的位置看見明亮的光。', r'Explain why bright light is seen where the jet breaks into drops.',
      r'水點的表面方向各不相同，光射到表面的入射角很多都小於臨界角 \quad 1\\ 這些光折射出水點，所以該處明亮 \quad 1',
      r'The surfaces of the drops face many different directions, so many rays hit them at angles of incidence less than the critical angle \quad 1\\ This light is refracted out of the drops, so that region is bright \quad 1', '1+1')])

# ---------- app SQ 難 ----------
# app-SQ17 難：接收角
n1, n2 = 1.60, 1.53
C = crit(n1, n2)
th = 90 - C
alpha = asind(n1 * sind(th))
_alt = asind(n1 * sind(float(a1(th))))
alt_zh = '' if a1(_alt) == a1(alpha) else '（用捨入後的 $\\theta$ 計得 %s 亦可）' % deg(_alt)
alt_en = '' if a1(_alt) == a1(alpha) else ' (%s from the rounded $\\theta$ is also accepted)' % deg(_alt)
fa = figs(fibre_fig, dth=round(th), entry=(round(alpha), r'$\alpha$'), ncore=sf(n1), nclad=sf(n2), theta_lab=r'$\theta$')
sq(T, 3,
   r'空氣中的一條光線以入射角 $\alpha$ 射到一條筆直光纖纖芯的平端面中心，折射後在纖芯內與軸成 $\theta$ 角，如下圖所示（不按比例）。纖芯和包層的折射率分別為 %s 和 %s。' % (sf(n1), sf(n2)),
   r'A ray in air hits the centre of the flat end face of the core of a straight optical fibre at an angle of incidence $\alpha$. After refraction it makes an angle $\theta$ with the axis in the core, as shown (not to scale). The refractive indices of the core and the cladding are %s and %s respectively.' % (sf(n1), sf(n2)),
   [P(2, 2, r'求纖芯–包層界面的臨界角。', r'Find the critical angle of the core–cladding boundary.',
      r'$\sin C=\dfrac{%s}{%s}$ \quad 1M\\ $C=%s$ \quad 1A' % (sf(n2), sf(n1), deg(C)), r'$\sin C=\dfrac{%s}{%s}$ \quad 1M\\ $C=%s$ \quad 1A' % (sf(n2), sf(n1), deg(C)), '1M+1A'),
    P(1, 2, r'若光線要在纖芯–包層界面發生全內反射，$\theta$ 最大是多少？', r'What is the maximum value of $\theta$ for the ray to be totally internally reflected at the core–cladding boundary?',
      r'$\theta_{\max}=90^\circ-%s=%s$ \quad 1A' % (deg(C), deg(th)), r'$\theta_{\max}=90^\circ-%s=%s$ \quad 1A' % (deg(C), deg(th)), '1A'),
    P(2, 3, r'由此求 $\alpha$ 的最大值。', r'Hence find the maximum value of $\alpha$.',
      r'$\sin\alpha=%s\sin%s$ \quad 1M\\ $\alpha=%s$%s \quad 1A' % (sf(n1), deg(th), deg(alpha), alt_zh), r'$\sin\alpha=%s\sin%s$ \quad 1M\\ $\alpha=%s$%s \quad 1A' % (sf(n1), deg(th), deg(alpha), alt_en), '1M+1A'),
    P(1, 2, r'描述以大於 (c) 所得的入射角射入端面的光線會怎樣。', r'Describe what happens to a ray entering the end face at an angle of incidence larger than that found in (c).',
      r'$\theta$ 較大，光線在纖芯–包層界面的入射角小於臨界角，光線折射進入包層而損失 \quad 1',
      r'$\theta$ is larger, so the angle of incidence at the core–cladding boundary is less than the critical angle; the ray is refracted into the cladding and lost \quad 1', '1')],
   **fa)

# app-SQ18 難：脈衝擴闊
L_, n1, n2 = 2.0e3, 1.50, 1.48
t1 = n1 * L_ / C_LIGHT
Lz = L_ * n1 / n2
t2 = n1 * Lz / C_LIGHT
dtt = t2 - t1
sq(T, 3,
   r'一條長 2.0 km 的筆直光纖，纖芯和包層的折射率分別為 1.50 和 1.48。一個極短的光脈衝射入光纖：部分光沿軸前進，部分光以剛好等於臨界角的入射角不斷在纖芯–包層界面發生全內反射。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
   r'A straight optical fibre is 2.0 km long. The refractive indices of the core and the cladding are 1.50 and 1.48 respectively. A very short light pulse is sent into the fibre: some light travels along the axis, while some is totally internally reflected repeatedly at the core–cladding boundary with an angle of incidence just equal to the critical angle. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
   [P(2, 2, r'求沿軸前進的光通過光纖所需的時間。', r'Find the time taken by the light travelling along the axis to pass through the fibre.',
      r'$t_1=\dfrac{n_1L}{c}=\dfrac{(1.50)(2.0\times10^{3})}{3.00\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(t1, 3),
      r'$t_1=\dfrac{n_1L}{c}=\dfrac{(1.50)(2.0\times10^{3})}{3.00\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(t1, 3), '1M+1A'),
    P(2, 3, r'證明以臨界角反射的光所走的總路程為 $L\dfrac{n_1}{n_2}$，並求其數值。', r'Show that the total path length of the light reflected at the critical angle is $L\dfrac{n_1}{n_2}$, and find its value.',
      r'每段路徑與軸成 $90^\circ-C$，總路程 $=\dfrac{L}{\cos(90^\circ-C)}=\dfrac{L}{\sin C}=L\dfrac{n_1}{n_2}$ \quad 1\\ $=2.0\times10^{3}\times\dfrac{1.50}{1.48}=%s$ m \quad 1A' % sf(Lz, 4),
      r'Each segment makes $90^\circ-C$ with the axis, so the total path $=\dfrac{L}{\cos(90^\circ-C)}=\dfrac{L}{\sin C}=L\dfrac{n_1}{n_2}$ \quad 1\\ $=2.0\times10^{3}\times\dfrac{1.50}{1.48}=%s$ m \quad 1A' % sf(Lz, 4), '1+1A'),
    P(1, 2, r'求兩部分光到達另一端的時間差。', r'Find the difference in arrival times of the two parts.',
      r'$\Delta t=\dfrac{(1.50)(%s)}{3.00\times10^{8}}-%s=%s$ s \quad 1A' % (sf(Lz, 4), sci(t1, 3), sci(dtt, 2)),
      r'$\Delta t=\dfrac{(1.50)(%s)}{3.00\times10^{8}}-%s=%s$ s \quad 1A' % (sf(Lz, 4), sci(t1, 3), sci(dtt, 2)), '1A'),
    P(2, 3, r'數碼訊號以一連串光脈衝傳送。解釋為何 (c) 的時間差限制了每秒可以傳送的脈衝數目。', r'Digital signals are sent as a series of light pulses. Explain why the time difference in (c) limits the number of pulses that can be sent per second.',
      r'每個脈衝到達時被拉長了約 $%s$ s \quad 1\\ 若相鄰脈衝相隔的時間少於此值，脈衝會重疊，接收器分不清，所以脈衝不能太密 \quad 1' % sci(dtt, 2),
      r'Each pulse is spread out by about $%s$ s when it arrives \quad 1\\ If successive pulses are closer together than this, they overlap and the receiver cannot separate them, so pulses cannot be sent too frequently \quad 1' % sci(dtt, 2), '1+1')])

# app-SQ19 難：設計液位感應器的物料
nl = 1.36
nlo = 1 / sind(45)
nhi = nl / sind(45)
sq(T, 3,
   r'工程師設計一個液位感應器：光在一枝透明棒內以入射角 45° 射到棒下端的斜面。棒在空氣中時，光要發生全內反射；棒浸在某液體（折射率 1.36）中時，光要折射進入液體。',
   r'An engineer designs a liquid-level sensor: light in a transparent rod hits a sloping face at the lower end of the rod at an angle of incidence of 45°. When the rod is in air, the light must be totally internally reflected; when the rod is in a certain liquid (refractive index 1.36), the light must be refracted into the liquid.',
   [P(2, 2, r'求棒的物料在空氣中能發生全內反射的最小折射率。', r'Find the minimum refractive index of the rod material for total internal reflection to occur in air.',
      r'$C\le45^\circ$：$\dfrac{1}{n}\le\sin45^\circ$ \quad 1M\\ $n\ge%s$ \quad 1A' % sf(nlo, 3),
      r'$C\le45^\circ$: $\dfrac{1}{n}\le\sin45^\circ$ \quad 1M\\ $n\ge%s$ \quad 1A' % sf(nlo, 3), '1M+1A'),
    P(2, 2, r'求棒的物料在液體中不發生全內反射的最大折射率。', r'Find the maximum refractive index of the rod material for total internal reflection not to occur in the liquid.',
      r'需要 $C>45^\circ$：$\dfrac{1.36}{n}>\sin45^\circ$ \quad 1M\\ $n<%s$ \quad 1A' % sf(nhi, 3),
      r'We need $C>45^\circ$: $\dfrac{1.36}{n}>\sin45^\circ$ \quad 1M\\ $n<%s$ \quad 1A' % sf(nhi, 3), '1M+1A'),
    P(2, 3, r'有人建議用鑽石（折射率 2.42）造棒，令感應器「更閃亮更靈敏」。解釋這個建議為何不可行。', r'Someone suggests making the rod from diamond (refractive index 2.42) to make the sensor “brighter and more sensitive”. Explain why this suggestion does not work.',
      r'$2.42>%s$；鑽石–液體的臨界角 $=\sin^{-1}\dfrac{1.36}{2.42}=%s<45^\circ$ \quad 1\\ 浸在液體中光仍然全內反射，偵測器的讀數不變，感應器無法分辨有沒有液體 \quad 1' % (sf(nhi, 3), deg(crit(2.42, nl))),
      r'$2.42>%s$; the diamond–liquid critical angle is $\sin^{-1}\dfrac{1.36}{2.42}=%s<45^\circ$ \quad 1\\ Light is still totally internally reflected in the liquid, so the detector reading does not change and the sensor cannot tell whether liquid is present \quad 1' % (sf(nhi, 3), deg(crit(2.42, nl))), '1+1')])

# app-SQ20 難：沾了油脂的鑽石
nd, no = 2.42, 1.47
pav = 36.0
Cd, Co = crit(nd), crit(nd, no)
fd2 = figs(lambda L: diamond(L, pav=pav, n=nd, angle_lab=r'$36^\circ$', plab=('P', 'Q'))[0])
_, evd2 = diamond('zh', pav=pav, n=nd)
iQ2 = evd2[2][2]
assert abs(evd2[1][2] - 36) < 0.01
sq(T, 3,
   r'下圖顯示一枚鑽石戒指上鑽石的截面（鑽石折射率 2.42）。一條光線垂直射入頂面，在 P 點以入射角 36° 射到下方的一個面，再在 Q 點以入射角 %s 射到另一個面，最後射出鑽石。戴久了，鑽石下方的面會沾上一層油脂（折射率 1.47）。' % deg(iQ2),
   r'The figure shows the cross-section of the diamond in a ring (refractive index of diamond 2.42). A ray enters the top face normally, hits a lower face at P with an angle of incidence of 36°, then hits another face at Q with an angle of incidence of %s, and finally leaves the diamond. After the ring has been worn for some time, the lower faces become coated with a layer of grease (refractive index 1.47).' % deg(iQ2),
   [P(1, 2, r'求鑽石–空氣界面的臨界角。', r'Find the critical angle of the diamond–air boundary.',
      r'$C=\sin^{-1}\dfrac{1}{2.42}=%s$ \quad 1A' % deg(Cd), r'$C=\sin^{-1}\dfrac{1}{2.42}=%s$ \quad 1A' % deg(Cd), '1A'),
    P(2, 2, r'求鑽石–油脂界面的臨界角。', r'Find the critical angle of the diamond–grease boundary.',
      r'$\sin C=\dfrac{1.47}{2.42}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Co), r'$\sin C=\dfrac{1.47}{2.42}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(Co), '1M+1A'),
    P(2, 3, r'比較鑽石清潔時及沾了油脂時，光線在 P 點會怎樣。', r'Compare what happens to the ray at P when the diamond is clean and when it is coated with grease.',
      r'清潔：$36^\circ>%s$，在 P 點全內反射 \quad 1\\ 沾油脂：$36^\circ<%s$，光線在 P 點折射進入油脂 \quad 1' % (deg(Cd), deg(Co)),
      r'Clean: $36^\circ>%s$, total internal reflection at P \quad 1\\ Greasy: $36^\circ<%s$, the ray is refracted into the grease at P \quad 1' % (deg(Cd), deg(Co)), '1+1'),
    P(1, 2, r'由此解釋為何沾了油脂的鑽石看起來沒有那麼閃亮。', r'Hence explain why a greasy diamond looks less sparkling.',
      r'很多光由下方的面漏出，由頂部射出的光減少 \quad 1', r'Much light leaks out through the lower faces, so less light comes out through the top \quad 1', '1')],
   **fd2)


# ---------- app S ----------
# app-S1 易
n1, n2 = 1.54, 1.46
C = crit(n1, n2)
s(T, 1, 2, 3,
  r'一條光纖的纖芯折射率為 1.54，包層折射率為 1.46。求纖芯–包層界面的臨界角。',
  r'The core of an optical fibre has a refractive index of 1.54 and the cladding has a refractive index of 1.46. Find the critical angle of the core–cladding boundary.',
  r'$\sin C=\dfrac{1.46}{1.54}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C),
  r'$\sin C=\dfrac{1.46}{1.54}$ \quad 1M\\ $C=%s$ \quad 1A' % deg(C))

# app-S2 易
nr = 1.59
C = crit(nr)
s(T, 1, 2, 3,
  r'一枝聚碳酸酯（一種透明塑膠，折射率 1.59）導光棒放在空氣中。棒內一條光線以入射角 38° 射到棒的側面。求聚碳酸酯的臨界角，並判斷這條光線會否在側面發生全內反射。',
  r'A polycarbonate (a transparent plastic, refractive index 1.59) light guide rod is placed in air. A ray in the rod hits the side of the rod at an angle of incidence of 38°. Find the critical angle of polycarbonate and decide whether this ray is totally internally reflected at the side.',
  r'$C=\sin^{-1}\dfrac{1}{1.59}=%s$ \quad 1A\\ $38^\circ<C$，不會發生全內反射（光線折射出棒外）\quad 1' % deg(C),
  r'$C=\sin^{-1}\dfrac{1}{1.59}=%s$ \quad 1A\\ $38^\circ<C$, so it is not totally internally reflected (the ray is refracted out of the rod) \quad 1' % deg(C))

# app-S3 易
Lc, n1 = 25e3, 1.46
t_ = n1 * Lc / C_LIGHT
s(T, 1, 2, 3,
  r'一條連接兩座大廈的光纖長 25 km，纖芯的折射率為 1.46。求光沿光纖的軸由一端傳到另一端所需的時間。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
  r'An optical fibre linking two buildings is 25 km long and the refractive index of its core is 1.46. Find the time taken for light to travel along the axis from one end to the other. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
  r'$v=\dfrac{3.00\times10^{8}}{1.46}$，$t=\dfrac{25\times10^{3}}{v}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(t_, 3),
  r'$v=\dfrac{3.00\times10^{8}}{1.46}$, $t=\dfrac{25\times10^{3}}{v}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(t_, 3))

# app-S4 易
Cg = 34.5
ng = 1 / sind(Cg)
s(T, 1, 2, 2,
  r'寶石鑑定師量得某寶石與空氣界面的臨界角為 34.5°。求這種寶石的折射率。',
  r'A gemmologist finds that the critical angle of a gemstone–air boundary is 34.5°. Find the refractive index of the gemstone.',
  r'$n=\dfrac{1}{\sin34.5^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(ng, 3),
  r'$n=\dfrac{1}{\sin34.5^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(ng, 3))

# app-S5 中
n1, C = 1.52, 80.0
n2 = n1 * sind(C)
s(T, 2, 2, 3,
  r'一條光纖的纖芯折射率為 1.52，纖芯–包層界面的臨界角為 80.0°。求包層的折射率。',
  r'The core of an optical fibre has a refractive index of 1.52 and the critical angle of the core–cladding boundary is 80.0°. Find the refractive index of the cladding.',
  r'$\sin80.0^\circ=\dfrac{n_2}{1.52}$ \quad 1M\\ $n_2=%s$ \quad 1A' % sf(n2, 3),
  r'$\sin80.0^\circ=\dfrac{n_2}{1.52}$ \quad 1M\\ $n_2=%s$ \quad 1A' % sf(n2, 3))

# app-S6 中
n1, n2 = 1.46, 1.44
C = crit(n1, n2)
s(T, 2, 2, 3,
  r'一條筆直光纖的纖芯和包層的折射率分別為 1.46 和 1.44。纖芯內的光線與光纖的軸所成的角最大可以是多少，仍然能在纖芯–包層界面發生全內反射？',
  r'The refractive indices of the core and the cladding of a straight optical fibre are 1.46 and 1.44 respectively. What is the maximum angle between a ray in the core and the axis of the fibre such that the ray is still totally internally reflected at the core–cladding boundary?',
  r'$\sin C=\dfrac{1.44}{1.46}$，$C=%s$ \quad 1M\\ 最大角 $=90^\circ-C=%s$ \quad 1A' % (deg(C), deg(90 - C)),
  r'$\sin C=\dfrac{1.44}{1.46}$, $C=%s$ \quad 1M\\ Maximum angle $=90^\circ-C=%s$ \quad 1A' % (deg(C), deg(90 - C)))

# app-S7 中
npr = 1.31
C = crit(npr)
r_ = asind(npr * sind(45))
s(T, 2, 3, 4,
  r'一塊 45° 直角稜鏡由冰（折射率 1.31）雕成，放在空氣中。一條光線垂直射入一條直角邊，然後以入射角 45° 射到斜面。光線會否在斜面發生全內反射？若不會，求光線射出空氣時的折射角。',
  r'A 45° right-angled prism is carved from ice (refractive index 1.31) and placed in air. A ray enters one of the shorter faces normally and then hits the hypotenuse face at an angle of incidence of 45°. Is the ray totally internally reflected at the hypotenuse face? If not, find the angle of refraction as it leaves into air.',
  r'$C=\sin^{-1}\dfrac{1}{1.31}=%s>45^\circ$，不會全內反射 \quad 1\\ $1.31\sin45^\circ=\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % (deg(C), deg(r_)),
  r'$C=\sin^{-1}\dfrac{1}{1.31}=%s>45^\circ$, so no total internal reflection \quad 1\\ $1.31\sin45^\circ=\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % (deg(C), deg(r_)))

# app-S8 中
npr = 1.65
nmax = npr * sind(45)
s(T, 2, 2, 3,
  r'一塊 45° 直角稜鏡（折射率 1.65）浸在某液體中。光線在稜鏡內以入射角 45° 射到斜面。若光線仍要在斜面發生全內反射，液體的折射率最大可以是多少？',
  r'A 45° right-angled prism (refractive index 1.65) is immersed in a liquid. A ray in the prism hits the hypotenuse face at an angle of incidence of 45°. What is the maximum refractive index of the liquid for the ray still to be totally internally reflected at the hypotenuse face?',
  r'需要 $C\le45^\circ$：$\dfrac{n}{1.65}\le\sin45^\circ$ \quad 1M\\ $n\le%s$ \quad 1A' % sf(nmax, 3),
  r'We need $C\le45^\circ$: $\dfrac{n}{1.65}\le\sin45^\circ$ \quad 1M\\ $n\le%s$ \quad 1A' % sf(nmax, 3))

# app-S9 中
n1 = 1.50
al = asind(n1 * sind(9.0))
s(T, 2, 2, 3,
  r'空氣中的一條光線射到一條筆直光纖纖芯的平端面（端面與軸垂直）。光線折射後在纖芯（折射率 1.50）內與軸成 9.0°。求光線在端面的入射角。',
  r'A ray in air hits the flat end face of the core of a straight optical fibre (the end face is perpendicular to the axis). After refraction, the ray makes 9.0° with the axis in the core (refractive index 1.50). Find the angle of incidence of the ray at the end face.',
  r'$\sin\alpha=1.50\sin9.0^\circ$ \quad 1M\\ $\alpha=%s$ \quad 1A' % deg(al),
  r'$\sin\alpha=1.50\sin9.0^\circ$ \quad 1M\\ $\alpha=%s$ \quad 1A' % deg(al))

# app-S10 中
ng, nw = 1.50, 1.33
Cw = crit(ng, nw)
rw = asind(ng * sind(40) / nw)
s(T, 2, 3, 4,
  r'汽車擋風玻璃（折射率 1.50）內的一條光線以入射角 40° 射到玻璃的外表面，該處有一滴雨水（折射率 1.33）。判斷光線會否發生全內反射；若不會，求光線進入雨水時的折射角。',
  r'A ray inside a car windscreen (refractive index 1.50) hits the outer surface of the glass at an angle of incidence of 40°, where there is a raindrop (refractive index 1.33). Decide whether the ray is totally internally reflected; if not, find the angle of refraction as it enters the raindrop.',
  r'$C=\sin^{-1}\dfrac{1.33}{1.50}=%s>40^\circ$，不會全內反射 \quad 1\\ $1.50\sin40^\circ=1.33\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % (deg(Cw), deg(rw)),
  r'$C=\sin^{-1}\dfrac{1.33}{1.50}=%s>40^\circ$, so no total internal reflection \quad 1\\ $1.50\sin40^\circ=1.33\sin r$ \quad 1M\\ $r=%s$ \quad 1A' % (deg(Cw), deg(rw)))

# app-S11 難
n1, n2 = 1.47, 1.44
C = crit(n1, n2)
al = asind(n1 * sind(90 - C))
s(T, 3, 3, 4,
  r'一條筆直光纖的纖芯和包層的折射率分別為 1.47 和 1.44。光由空氣射到纖芯的平端面（端面與軸垂直）。求光在端面的最大入射角，使光在纖芯內仍能在纖芯–包層界面發生全內反射。',
  r'The refractive indices of the core and the cladding of a straight optical fibre are 1.47 and 1.44 respectively. Light in air hits the flat end face of the core (the end face is perpendicular to the axis). Find the maximum angle of incidence at the end face such that the light in the core is still totally internally reflected at the core–cladding boundary.',
  r'$\sin C=\dfrac{1.44}{1.47}$，$C=%s$ \quad 1M\\ 纖芯內與軸的最大夾角 $=90^\circ-C=%s$；$\sin\alpha=1.47\sin%s$ \quad 1M\\ $\alpha=%s$ \quad 1A' % (deg(C), deg(90 - C), deg(90 - C), deg(al)),
  r'$\sin C=\dfrac{1.44}{1.47}$, $C=%s$ \quad 1M\\ Maximum angle with the axis in the core $=90^\circ-C=%s$; $\sin\alpha=1.47\sin%s$ \quad 1M\\ $\alpha=%s$ \quad 1A' % (deg(C), deg(90 - C), deg(90 - C), deg(al)))

# app-S12 難
L_, n1, n2 = 800.0, 1.52, 1.49
t1 = n1 * L_ / C_LIGHT
dtt = t1 * (n1 / n2 - 1)
s(T, 3, 3, 4,
  r'一條長 800 m 的筆直光纖，纖芯和包層的折射率分別為 1.52 和 1.49。光脈衝中，一部分光沿軸前進，另一部分以等於臨界角的入射角不斷全內反射。求兩部分光到達另一端的時間差。（光在真空中的速率 $=3.00\times10^{8}$ m s$^{-1}$）',
  r'A straight optical fibre is 800 m long. The refractive indices of the core and the cladding are 1.52 and 1.49 respectively. In a light pulse, some light travels along the axis while some is totally internally reflected repeatedly with an angle of incidence equal to the critical angle. Find the difference in the times for the two parts to reach the other end. (Speed of light in vacuum $=3.00\times10^{8}$ m s$^{-1}$)',
  r'沿軸：$t_1=\dfrac{(1.52)(800)}{3.00\times10^{8}}=%s$ s \quad 1M\\ 曲折路徑長 $=800\times\dfrac{1.52}{1.49}$，$t_2=t_1\times\dfrac{1.52}{1.49}$ \quad 1M\\ $\Delta t=%s$ s \quad 1A' % (sci(t1, 3), sci(dtt, 3)),
  r'Along the axis: $t_1=\dfrac{(1.52)(800)}{3.00\times10^{8}}=%s$ s \quad 1M\\ Zigzag path length $=800\times\dfrac{1.52}{1.49}$, so $t_2=t_1\times\dfrac{1.52}{1.49}$ \quad 1M\\ $\Delta t=%s$ s \quad 1A' % (sci(t1, 3), sci(dtt, 3)))

# app-S13 難
L_, d_, th = 1.5, 50e-6, 8.0
Nref = L_ * tand(th) / d_
s(T, 3, 3, 4,
  r'內窺鏡內一條光纖長 1.5 m，纖芯的直徑為 50 $\mu$m。纖芯內的一條光線與光纖的軸成 8.0°，在纖芯–包層界面不斷發生全內反射。假設光纖是筆直的，估算光線由一端傳到另一端期間共發生多少次全內反射。',
  r'An optical fibre in an endoscope is 1.5 m long and its core has a diameter of 50 $\mu$m. A ray in the core makes 8.0° with the axis and is totally internally reflected repeatedly at the core–cladding boundary. Assuming the fibre is straight, estimate the number of total internal reflections as the ray travels from one end to the other.',
  r'相鄰兩次反射之間，光線橫越纖芯一次，沿軸前進 $\dfrac{50\times10^{-6}}{\tan8.0^\circ}$ \quad 1M\\ 次數 $=\dfrac{1.5}{(50\times10^{-6})/\tan8.0^\circ}=\dfrac{1.5\tan8.0^\circ}{50\times10^{-6}}$ \quad 1M\\ $\approx%s$ 次（約 4200 次）\quad 1A' % ('%d' % round(Nref)),
  r'Between two successive reflections the ray crosses the core once and moves $\dfrac{50\times10^{-6}}{\tan8.0^\circ}$ along the axis \quad 1M\\ Number $=\dfrac{1.5}{(50\times10^{-6})/\tan8.0^\circ}=\dfrac{1.5\tan8.0^\circ}{50\times10^{-6}}$ \quad 1M\\ $\approx%s$ (about 4200) \quad 1A' % ('%d' % round(Nref)))


# =====================================================================
# depth 視深：MC 17（易 5、中 8、難 4）
# =====================================================================
T = 'depth'

# depth-MC1 易
mc(T, 1,
   r'從水面上方望向泳池，池底看起來比實際淺。下列哪一項是主要原因？',
   r'When a swimming pool is viewed from above the water, the bottom looks shallower than it really is. Which of the following is the main reason?',
   ('來自池底的光離開水面時偏離法線，眼睛把光線向後延長，看到較高的像', 'Light from the bottom bends away from the normal as it leaves the water; the eye traces the rays back and sees a higher image'),
   [('來自池底的光離開水面時偏向法線', 'Light from the bottom bends towards the normal as it leaves the water'),
    ('來自池底的光在水面發生全內反射', 'Light from the bottom is totally internally reflected at the water surface'),
    ('光在水中的速率比在空氣中快', 'Light travels faster in water than in air')],
   r'光由水（光密）射入空氣（光疏）時偏離法線。射入眼睛的光線向後延長，交於比池底高的位置，所以看到的是位置較高的虛像。光在水中較慢；能進入眼睛的光沒有發生全內反射。',
   r'Light passing from water (denser) into air (less dense) bends away from the normal. The rays entering the eye, traced back, meet at a point higher than the bottom, so a virtual image at a higher position is seen. Light is slower in water; the light reaching the eye has not been totally internally reflected.')

# depth-MC2 易
H, n = 0.90, 1.33
mc(T, 1,
   r'一個魚缸的水深 0.90 m，水的折射率為 1.33。從正上方望，缸底看起來在水面下多深？',
   r'The water in a fish tank is 0.90 m deep. The refractive index of water is 1.33. Viewed from directly above, how deep below the water surface does the bottom of the tank appear?',
   sf(H / n, 2) + ' m', [sf(H * n, 3) + ' m', sf(H - H / n, 2) + ' m', '0.90 m'],
   r'視深 $=\dfrac{\text{實深}}{n}=\dfrac{0.90}{1.33}=%s$ m。%s m 是把實深乘以 $n$；%s m 是缸底「升高」的距離，不是視深。' % (sf(H / n, 2), sf(H * n, 3), sf(H - H / n, 2)),
   r'Apparent depth $=\dfrac{\text{real depth}}{n}=\dfrac{0.90}{1.33}=%s$ m. %s m multiplies by $n$; %s m is how much the bottom appears raised, not the apparent depth.' % (sf(H / n, 2), sf(H * n, 3), sf(H - H / n, 2)))

# depth-MC3 易
t_, n = 6.0, 1.50
fb = figs(block, Tg=2.4, n=n, tlab='6.0 cm', show_image=False)
mc(T, 1,
   r'一塊厚 6.0 cm 的玻璃塊（折射率 1.50）放在紙上的記號 X 上。從正上方望，X 看起來在玻璃塊頂面下多深？',
   r'A glass block 6.0 cm thick (refractive index 1.50) is placed on a mark X on a piece of paper. Viewed from directly above, how far below the top surface of the block does X appear to be?',
   sf(t_ / n, 2) + ' cm', [sf(t_ - t_ / n, 2) + ' cm', sf(t_ * n, 2) + ' cm', '6.0 cm'],
   r'視深 $=\dfrac{6.0}{1.50}=%s$ cm。%s cm 是 X 看起來升高的距離；%s cm 是把厚度乘以 $n$；6.0 cm 是實深。' % (sf(t_ / n, 2), sf(t_ - t_ / n, 2), sf(t_ * n, 2)),
   r'Apparent depth $=\dfrac{6.0}{1.50}=%s$ cm. %s cm is how far X appears raised; %s cm multiplies the thickness by $n$; 6.0 cm is the real depth.' % (sf(t_ / n, 2), sf(t_ - t_ / n, 2), sf(t_ * n, 2)),
   **fb)

# depth-MC4 易
mc(T, 1,
   r'一條魚在水中，正上方有一隻翠鳥停在半空。從魚的位置向上望，翠鳥看起來在哪裏？',
   r'A fish is in water and a kingfisher hovers directly above it. Looking up from the position of the fish, where does the kingfisher appear to be?',
   ('比實際位置高', 'Higher than its actual position'),
   [('比實際位置低', 'Lower than its actual position'),
    ('在實際位置', 'At its actual position'),
    ('在水面', 'At the water surface')],
   r'光由空氣（光疏）射入水（光密）時偏向法線。魚把射入的光線向後延長，交點比翠鳥高，所以翠鳥看起來比實際高（距水面的視高 $=n\times$ 實際高度）。',
   r'Light from air (less dense) into water (denser) bends towards the normal. The fish traces the rays back to a point above the kingfisher, so the bird appears higher than it really is (apparent height above the surface $=n\times$ actual height).')

# depth-MC5 易
mc(T, 1,
   r'一名學生先從正上方望池底的一枚硬幣，然後走到池邊，從較斜的方向再望同一枚硬幣。與正上方觀看時比較，硬幣看起來',
   r'A student first looks at a coin at the bottom of a pool from directly above. He then walks to the side of the pool and looks at the same coin from a more oblique direction. Compared with viewing from directly above, the coin appears',
   ('更淺。', 'even shallower.'),
   [('較深，但仍比實深淺。', 'deeper, but still shallower than the real depth.'),
    ('深度不變。', 'at the same depth.'),
    ('比實深還要深。', 'deeper than the real depth.')],
   r'斜看時，光線在水面的入射角較大，折射後偏離法線更多，延長線的交點更接近水面，所以看起來更淺。$\dfrac{\text{實深}}{\text{視深}}=n$ 只適用於由正上方觀看。',
   r'When viewing obliquely, the rays hit the surface at larger angles of incidence and bend away from the normal more, so the traced-back rays meet closer to the surface and the coin looks even shallower. $\dfrac{\text{real depth}}{\text{apparent depth}}=n$ only applies for viewing from directly above.')

# ---------- depth MC 中 ----------
# depth-MC6 中：移動顯微鏡
R1, R2, R3 = 2.15, 3.47, 6.15
real, app = R3 - R1, R3 - R2
n_ = real / app
tz = table([('對焦位置', ['讀數 / cm']), ('沒有玻璃塊時的記號', ['2.15']), ('隔着玻璃塊的記號', ['3.47']), ('玻璃塊頂面', ['6.15'])], hw=4.2, cw=2.2)
te = table([('Focused on', ['Reading / cm']), ('mark without block', ['2.15']), ('mark through block', ['3.47']), ('top of block', ['6.15'])], hw=4.2, cw=2.4)
mc(T, 2,
   r'一名學生用移動顯微鏡（可上下移動並讀出位置）量度玻璃塊的折射率。他先對焦在桌上的記號，然後把玻璃塊放在記號上，再對焦在記號的像，最後對焦在玻璃塊頂面（頂面上有少許粉末）。讀數如下表所示。玻璃的折射率是多少？',
   r'A student uses a travelling microscope (which can move up and down with a position scale) to measure the refractive index of a glass block. He first focuses on a mark on the bench, then places the glass block on the mark and focuses on the image of the mark, and finally focuses on the top surface of the block (sprinkled with a little powder). The readings are shown in the table. What is the refractive index of the glass?',
   sf(n_, 3), [sf(real / (R2 - R1), 3), sf(R3 / R2, 3), sf(app / real, 3)],
   r'實深（玻璃厚度）$=6.15-2.15=%s$ cm；視深 $=6.15-3.47=%s$ cm；$n=\dfrac{%s}{%s}=%s$。%s 是用了像升高的距離（$3.47-2.15$）作分母；%s 是直接把讀數相除；%s 是把比例倒轉。' % (sf(real, 3), sf(app, 3), sf(real, 3), sf(app, 3), sf(n_, 3), sf(real / (R2 - R1), 3), sf(R3 / R2, 3), sf(app / real, 3)),
   r'Real depth (thickness) $=6.15-2.15=%s$ cm; apparent depth $=6.15-3.47=%s$ cm; $n=\dfrac{%s}{%s}=%s$. %s uses the displacement of the image ($3.47-2.15$) as the denominator; %s divides the readings directly; %s inverts the ratio.' % (sf(real, 3), sf(app, 3), sf(real, 3), sf(app, 3), sf(n_, 3), sf(real / (R2 - R1), 3), sf(R3 / R2, 3), sf(app / real, 3)),
   fig_zh=tz, fig_en=te)

# depth-MC7 中：像升高的距離
t_, n = 5.0, 1.60
up = t_ * (1 - 1 / n)
mc(T, 2,
   r'把一塊厚 5.0 cm 的玻璃塊（折射率 1.60）放在書頁上，從正上方望，書上的字看起來升高了多少？',
   r'A glass block 5.0 cm thick (refractive index 1.60) is placed on a page of a book. Viewed from directly above, by how much do the words on the page appear to be raised?',
   sf(up, 2) + ' cm', [sf(t_ / n, 2) + ' cm', sf(t_ * n, 2) + ' cm', sf(t_ * (n - 1), 2) + ' cm'],
   r'視深 $=\dfrac{5.0}{1.60}=%s$ cm，升高 $=5.0-%s=%s$ cm。%s cm 是視深；%s cm 是乘以 $n$；%s cm 是誤用 $t(n-1)$。' % (sf(t_ / n, 3), sf(t_ / n, 3), sf(up, 2), sf(t_ / n, 2), sf(t_ * n, 2), sf(t_ * (n - 1), 2)),
   r'Apparent depth $=\dfrac{5.0}{1.60}=%s$ cm, so the rise is $5.0-%s=%s$ cm. %s cm is the apparent depth; %s cm multiplies by $n$; %s cm wrongly uses $t(n-1)$.' % (sf(t_ / n, 3), sf(t_ / n, 3), sf(up, 2), sf(t_ / n, 2), sf(t_ * n, 2), sf(t_ * (n - 1), 2)))

# depth-MC8 中：兩層液體
d1, n1, d2, n2 = 4.0, 1.45, 6.0, 1.33
app = d1 / n1 + d2 / n2
fl = figs(layers, 1.2, 1.8, '4.0 cm', '6.0 cm')
mc(T, 2,
   r'一個燒杯內有 6.0 cm 深的水（折射率 1.33），水面上浮着一層 4.0 cm 厚的油（折射率 1.45），杯底有一枚硬幣，如下圖所示。從正上方望，硬幣看起來在油面下多深？',
   r'A beaker contains water (refractive index 1.33) 6.0 cm deep, with a layer of oil (refractive index 1.45) 4.0 cm thick floating on it. A coin is at the bottom, as shown. Viewed from directly above, how far below the oil surface does the coin appear to be?',
   sf(app, 3) + ' cm', [sf(10 / n2, 3) + ' cm', sf(10 / n1, 3) + ' cm', sf(10 - app, 3) + ' cm'],
   r'每層的視厚度分別計算再相加：$\dfrac{4.0}{1.45}+\dfrac{6.0}{1.33}=%s+%s=%s$ cm。%s cm 是當整杯都是水；%s cm 是當整杯都是油；%s cm 是硬幣看起來升高的距離。' % (sf(d1 / n1, 3), sf(d2 / n2, 3), sf(app, 3), sf(10 / n2, 3), sf(10 / n1, 3), sf(10 - app, 3)),
   r'Find the apparent thickness of each layer and add: $\dfrac{4.0}{1.45}+\dfrac{6.0}{1.33}=%s+%s=%s$ cm. %s cm treats it all as water; %s cm treats it all as oil; %s cm is how far the coin appears raised.' % (sf(d1 / n1, 3), sf(d2 / n2, 3), sf(app, 3), sf(10 / n2, 3), sf(10 / n1, 3), sf(10 - app, 3)),
   **fl)

# depth-MC9 中：魚看翠鳥
h, n = 0.60, 1.33
ha = h * n
mc(T, 2,
   r'一隻翠鳥在平靜水面上方 0.60 m，水中正下方的一條魚向上望牠。水的折射率為 1.33。對魚來說，翠鳥看起來在水面上方多高？',
   r'A kingfisher is 0.60 m above a calm water surface. A fish directly below it in the water looks up at it. The refractive index of water is 1.33. To the fish, how high above the water surface does the kingfisher appear to be?',
   sf(ha, 2) + ' m', [sf(h / n, 2) + ' m', '0.60 m', sf(ha - h, 2) + ' m'],
   r'由水中望向空氣中的物體，物體看起來較高：視高 $=n\times$ 實高 $=1.33\times0.60=%s$ m。%s m 是錯誤地除以 $n$（水中物體由空氣觀看的情況）；%s m 是看起來升高的距離。' % (sf(ha, 2), sf(h / n, 2), sf(ha - h, 2)),
   r'An object in air viewed from water appears higher: apparent height $=n\times$ actual height $=1.33\times0.60=%s$ m. %s m wrongly divides by $n$ (the case of an object in water viewed from air); %s m is how much higher it appears.' % (sf(ha, 2), sf(h / n, 2), sf(ha - h, 2)))

# depth-MC10 中：判斷題（魚的像、魚叉、激光）
mc(T, 2,
   r'一名漁夫站在河邊，斜望水中的一條魚。下列哪些正確？\\(1) 漁夫看到的是魚的虛像。\\(2) 若用魚叉，應該向看到的魚的下方擲去。\\(3) 若用激光筆，直接對準看到的魚，激光便能照中魚。',
   r'A fisherman standing on a river bank looks obliquely at a fish in the water. Which of the following are correct?\\(1) The fisherman sees a virtual image of the fish.\\(2) If a spear is used, it should be thrown below where the fish appears to be.\\(3) If a laser pointer is used, aiming it directly at where the fish appears to be will make the beam hit the fish.',
   '123', ['1', '12', '23'],
   r'(1) 正確：光線向後延長才相交，是虛像。(2) 正確：像比魚高（較淺），魚叉沿直線前進，要向下方擲。(3) 正確：光路可逆，激光沿進入眼睛的光線反方向射出，在水面以相同方式折射，正好射到魚。',
   r'(1) Correct: the rays only meet when traced back, so the image is virtual. (2) Correct: the image is above (shallower than) the fish and a spear travels in a straight line, so aim lower. (3) Correct: light paths are reversible; the laser beam travels back along the ray that entered the eye, refracts at the surface in the same way and reaches the fish.',
   stmt=True)

# depth-MC11 中：視深–實深線圖
pts_ = [(4, 3.1), (8, 5.9), (12, 9.1), (16, 12.0), (20, 15.0)]
gz = grid_graph(5, 5, 4, 3, r'實深 / cm', r'視深 / cm', pts=pts_, lines=[((0, 0), (20, 15))])
ge = grid_graph(5, 5, 4, 3, r'real depth / cm', r'apparent depth / cm', pts=pts_, lines=[((0, 0), (20, 15))])
slope = 15 / 20
mc(T, 2,
   r'一名學生把一枚硬幣放在量筒底，逐次加入某液體，每次從正上方量度硬幣的實深及視深，畫出下圖。液體的折射率是多少？',
   r'A student places a coin at the bottom of a measuring cylinder and adds a liquid step by step. Each time he measures the real depth and the apparent depth of the coin from directly above, and plots the graph shown. What is the refractive index of the liquid?',
   sf(1 / slope, 3), [sf(slope, 2), sf(1 - slope, 2), sf(1 / (1 - slope), 2)],
   r'視深 $=\dfrac{1}{n}\times$ 實深，斜率 $=\dfrac{15}{20}=%s=\dfrac{1}{n}$，$n=%s$。%s 是把斜率當作 $n$；%s 是 $1-$ 斜率（每 1 cm 實深的升高量）；%s 是它的倒數。' % (sf(slope, 2), sf(1 / slope, 3), sf(slope, 2), sf(1 - slope, 2), sf(1 / (1 - slope), 2)),
   r'Apparent depth $=\dfrac{1}{n}\times$ real depth, so slope $=\dfrac{15}{20}=%s=\dfrac{1}{n}$ and $n=%s$. %s takes the slope as $n$; %s is $1-$ slope (the rise per 1 cm of real depth); %s is its reciprocal.' % (sf(slope, 2), sf(1 / slope, 3), sf(slope, 2), sf(1 - slope, 2), sf(1 / (1 - slope), 2)),
   fig_zh=gz, fig_en=ge)

# depth-MC12 中：由視深求實深
a_, n = 1.50, 1.33
real = a_ * n
mc(T, 2,
   r'從泳池邊的正上方望，泳池看起來只有 1.50 m 深。水的折射率為 1.33。泳池實際有多深？',
   r'Viewed from directly above at the edge of a swimming pool, the pool appears to be only 1.50 m deep. The refractive index of water is 1.33. What is the actual depth of the pool?',
   sf(real, 3) + ' m', [sf(a_ / n, 3) + ' m', sf(real - a_, 2) + ' m', '1.50 m'],
   r'實深 $=n\times$ 視深 $=1.33\times1.50=%s$ m。%s m 是錯誤地再除以 $n$；%s m 只是兩者之差。泳池比看起來深約 0.5 m，所以不熟水性的人要小心。' % (sf(real, 3), sf(a_ / n, 3), sf(real - a_, 2)),
   r'Real depth $=n\times$ apparent depth $=1.33\times1.50=%s$ m. %s m wrongly divides by $n$ again; %s m is only the difference. The pool is about 0.5 m deeper than it looks, so non-swimmers should be careful.' % (sf(real, 3), sf(a_ / n, 3), sf(real - a_, 2)))

# depth-MC13 中：潛水員看燈
hL, dD, n = 1.20, 0.80, 1.33
app = hL * n + dD
mc(T, 2,
   r'一盞燈在平靜水面上方 1.20 m，一名潛水員在燈的正下方，眼睛在水面下 0.80 m。水的折射率為 1.33。潛水員覺得燈與自己的眼睛相距多遠？',
   r'A lamp is 1.20 m above a calm water surface. A diver is directly below the lamp with her eyes 0.80 m below the surface. The refractive index of water is 1.33. How far from her eyes does the lamp appear to be?',
   sf(app, 3) + ' m', ['2.00 m', sf(hL / n + dD, 3) + ' m', sf(hL * n, 3) + ' m'],
   r'燈看起來在水面上方 $1.33\times1.20=%s$ m，再加上眼睛的深度 0.80 m：$%s$ m。2.00 m 是實際距離；%s m 是錯誤地除以 $n$；%s m 漏了眼睛的深度。' % (sf(hL * n, 3), sf(app, 3), sf(hL / n + dD, 3), sf(hL * n, 3)),
   r'The lamp appears $1.33\times1.20=%s$ m above the surface; add the depth of her eyes, 0.80 m: $%s$ m. 2.00 m is the actual distance; %s m wrongly divides by $n$; %s m omits the depth of her eyes.' % (sf(hL * n, 3), sf(app, 3), sf(hL / n + dD, 3), sf(hL * n, 3)))

# ---------- depth MC 難 ----------
# depth-MC14 難：缸底的平面鏡
h, d, n = 10.0, 20.0, 1.33
img = h + 2 * d / n
mc(T, 3,
   r'一個水缸的水深 20.0 cm，缸底平放一塊平面鏡。一盞小燈在水面上方 10.0 cm。一名學生從燈旁邊的正上方往下望，看到燈經鏡反射所成的像。水的折射率為 1.33。像看起來在水面下多深？',
   r'A tank contains water 20.0 cm deep with a plane mirror lying flat on the bottom. A small lamp is 10.0 cm above the water surface. A student looks vertically down from beside the lamp and sees the image of the lamp formed by the mirror. The refractive index of water is 1.33. How far below the water surface does the image appear to be?',
   sf(img, 3) + ' cm', [sf(h + 2 * d, 3) + ' cm', sf(n * h + 2 * d, 3) + ' cm', sf(2 * d / n, 3) + ' cm'],
   r'光由燈向下穿過水，經鏡反射再向上穿過水。對上方的觀察者，每 1 cm 的水只「算作」$\dfrac{1}{1.33}$ cm：像的視深 $=10.0+\dfrac{2\times20.0}{1.33}=%s$ cm（燈在水面上方 10.0 cm，而來回穿過的水的視厚度為 $\dfrac{40.0}{1.33}$ cm）。%s cm 是忽略了折射；%s cm 是水中觀看時的位置；%s cm 漏了燈的高度。' % (sf(img, 3), sf(h + 2 * d, 3), sf(n * h + 2 * d, 3), sf(2 * d / n, 3)),
   r'Light from the lamp goes down through the water, is reflected by the mirror and comes back up through the water. To the observer above, each 1 cm of water “counts” as only $\dfrac{1}{1.33}$ cm: apparent depth of image $=10.0+\dfrac{2\times20.0}{1.33}=%s$ cm (the lamp is 10.0 cm above the surface and the water crossed twice has an apparent thickness of $\dfrac{40.0}{1.33}$ cm). %s cm ignores refraction; %s cm is the position as seen from inside the water; %s cm omits the height of the lamp.' % (sf(img, 3), sf(h + 2 * d, 3), sf(n * h + 2 * d, 3), sf(2 * d / n, 3)))

# depth-MC15 難：斜看時的像
H, i, n = 1.20, 40.0, 1.33
r_ = asind(n * sind(i))
x = H * tand(i)
dI = x / tand(r_)
bad = H * cosd(r_) / cosd(i)
po = {}
for L in ('zh', 'en'):
    po[L], (Ix, Iy) = pool(L, Hd=2.4, n=n, xs=(2.4 * tand(37), 2.4 * tand(40)), up_len=1.6, dlab='1.20 m', ext=True,
                          angles=(r'$40^\circ$', None), W=(-1.6, 5.2))
mc(T, 3,
   r'一枚硬幣 O 在水面下 1.20 m。由 O 發出、以入射角 40° 射到水面的光線折射後進入岸上一個人的眼睛，如下圖所示（另一條相鄰的光線幫助確定像的位置）。水的折射率為 1.33。把折射光線向後延長，與通過 O 的垂直線相交，交點在水面下多深？',
   r'A coin O is 1.20 m below the water surface. A ray from O hitting the surface at an angle of incidence of 40° is refracted into the eye of a person on the bank, as shown (a neighbouring ray helps locate the image). The refractive index of water is 1.33. The refracted ray is traced back to meet the vertical line through O. How far below the surface is the intersection?',
   sf(dI, 3) + ' m', [sf(H / n, 3) + ' m', sf(bad, 3) + ' m', sf(x, 3) + ' m'],
   r'$\sin r=1.33\sin40^\circ$，$r=%s$。光線在水面的位置與 O 的水平距離 $x=1.20\tan40^\circ=%s$ m。延長線與垂直線交點的深度 $=\dfrac{x}{\tan r}=%s$ m。%s m 是正上方觀看時的視深（斜看時較淺）；%s m 是誤用 $\dfrac{\cos r}{\cos i}$；%s m 只是水平距離。' % (deg(r_), sf(x, 3), sf(dI, 3), sf(H / n, 3), sf(bad, 3), sf(x, 3)),
   r'$\sin r=1.33\sin40^\circ$, $r=%s$. The horizontal distance from O to the point where the ray leaves the water is $x=1.20\tan40^\circ=%s$ m. The traced-back ray meets the vertical line at depth $\dfrac{x}{\tan r}=%s$ m. %s m is the apparent depth for vertical viewing (oblique viewing gives a shallower value); %s m wrongly uses $\dfrac{\cos r}{\cos i}$; %s m is just the horizontal distance.' % (deg(r_), sf(x, 3), sf(dI, 3), sf(H / n, 3), sf(bad, 3), sf(x, 3)),
   fig_zh=po['zh'], fig_en=po['en'])

# depth-MC16 難：玻璃底魚缸由下向上望
tg, ng, tw, nw = 2.0, 1.50, 30.0, 1.33
app = tg / ng + tw / nw
mc(T, 3,
   r'水族館有一個玻璃底的魚缸，玻璃底厚 2.0 cm（折射率 1.50），缸內水深 30.0 cm（折射率 1.33）。一名遊客在魚缸正下方向上望浮在水面的一塊葉。葉看起來在玻璃底下表面上方多高？',
   r'An aquarium has a glass-bottomed tank. The glass bottom is 2.0 cm thick (refractive index 1.50) and the water in the tank is 30.0 cm deep (refractive index 1.33). A visitor directly below the tank looks up at a leaf floating on the water surface. How high above the lower surface of the glass bottom does the leaf appear to be?',
   sf(app, 3) + ' cm', ['32.0 cm', sf(32.0 / ng, 3) + ' cm', sf(32.0 / nw, 3) + ' cm'],
   r'由空氣向上望，每層的視厚度 $=\dfrac{\text{實際厚度}}{n}$：$\dfrac{2.0}{1.50}+\dfrac{30.0}{1.33}=%s+%s=%s$ cm。32.0 cm 是實際距離；%s cm 當全部是玻璃；%s cm 當全部是水。' % (sf(tg / ng, 3), sf(tw / nw, 3), sf(app, 3), sf(32.0 / ng, 3), sf(32.0 / nw, 3)),
   r'Viewed from the air below, the apparent thickness of each layer is $\dfrac{\text{actual thickness}}{n}$: $\dfrac{2.0}{1.50}+\dfrac{30.0}{1.33}=%s+%s=%s$ cm. 32.0 cm is the actual distance; %s cm treats it all as glass; %s cm treats it all as water.' % (sf(tg / ng, 3), sf(tw / nw, 3), sf(app, 3), sf(32.0 / ng, 3), sf(32.0 / nw, 3)))

# depth-MC17 難：像隨水深上升
dh, dI_ = 4.0, 1.0
n_ = 1 / (1 - dI_ / dh)
mc(T, 3,
   r'一枚硬幣放在空燒杯的底部。一名學生由正上方觀看，逐漸加入某液體。當液體的深度增加 4.0 cm 時，硬幣的像（相對杯底）升高了 1.0 cm。液體的折射率是多少？',
   r'A coin is placed at the bottom of an empty beaker. A student views it from directly above while gradually adding a liquid. When the depth of the liquid increases by 4.0 cm, the image of the coin rises by 1.0 cm (relative to the bottom of the beaker). What is the refractive index of the liquid?',
   sf(n_, 3), [sf(dh / dI_, 2), sf(1 - dI_ / dh, 2), sf((dh + dI_) / dh, 3)],
   r'液深 $h$ 時，像在杯底上方 $h-\dfrac{h}{n}=h\left(1-\dfrac{1}{n}\right)$。所以 $1.0=4.0\left(1-\dfrac{1}{n}\right)$，$\dfrac{1}{n}=0.75$，$n=%s$。%s 是直接把 4.0 除以 1.0；%s 是 $\dfrac{1}{n}$；%s 是錯誤地計算 $\dfrac{4.0+1.0}{4.0}$。' % (sf(n_, 3), sf(dh / dI_, 2), sf(1 - dI_ / dh, 2), sf((dh + dI_) / dh, 3)),
   r'With liquid depth $h$, the image is $h-\dfrac{h}{n}=h\left(1-\dfrac{1}{n}\right)$ above the bottom. So $1.0=4.0\left(1-\dfrac{1}{n}\right)$, $\dfrac{1}{n}=0.75$, $n=%s$. %s simply divides 4.0 by 1.0; %s is $\dfrac{1}{n}$; %s wrongly calculates $\dfrac{4.0+1.0}{4.0}$.' % (sf(n_, 3), sf(dh / dI_, 2), sf(1 - dI_ / dh, 2), sf((dh + dI_) / dh, 3)))


# ---------- depth SQ ----------
# depth-SQ1 易
H, n = 1.60, 1.33
fp1 = figs(pool_fig, Hd=2.0, n=n, xs=(0.45, 0.85), dlab='1.60 m', coin=True)
sq(T, 1,
   r'下圖顯示池底的一枚硬幣 O，池水深 1.60 m。由 O 發出的兩條光線在水面折射後進入池邊上方一名觀察者的眼睛。觀察者看到硬幣的像 I。水的折射率為 1.33。',
   r'The figure shows a coin O at the bottom of a pool of water 1.60 m deep. Two rays from O are refracted at the water surface and enter the eye of an observer above. The observer sees an image I of the coin. The refractive index of water is 1.33.',
   [P(2, 2, r'I 是實像還是虛像？解釋你的答案。', r'Is I a real image or a virtual image? Explain your answer.',
      r'虛像 \quad 1\\ 光線本身沒有經過 I，只是折射光線向後延長相交於 I \quad 1',
      r'Virtual image \quad 1\\ The rays do not actually pass through I; only the refracted rays traced back meet at I \quad 1', '1+1'),
    P(1, 1, r'光線在水面折射時偏向還是偏離法線？', r'Do the rays bend towards or away from the normal when refracted at the water surface?',
      r'偏離法線 \quad 1', r'Away from the normal \quad 1', '1'),
    P(2, 2, r'若觀察者在硬幣正上方往下望，求硬幣的視深。', r'If the observer looks vertically down from directly above the coin, find the apparent depth of the coin.',
      r'視深 $=\dfrac{1.60}{1.33}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(H / n, 3), r'Apparent depth $=\dfrac{1.60}{1.33}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(H / n, 3), '1M+1A')],
   **fp1)

# depth-SQ2 易：大頭針與搜索針
real, app = 12.0, 9.1
n_ = real / app
fbx = {L: beaker_exp(L, rlab='$h$', alab="$h'$") for L in ('zh', 'en')}
sq(T, 1,
   r'一名學生量度水的折射率。他把一枝大頭針 O 平放在燒杯底，加水，然後由正上方往下望 O 的像 I。他在燒杯旁邊夾着另一枝大頭針（搜索針 S），可以上下移動，如下圖所示。$h$ 是實深，$h^{\prime}$ 是視深。',
   r'A student measures the refractive index of water. He lays a pin O flat at the bottom of a beaker, adds water and looks vertically down at the image I of O. Another pin (search pin S) is clamped beside the beaker and can be moved up and down, as shown. $h$ is the real depth and $h^{\prime}$ is the apparent depth.',
   [P(2, 3, r'描述怎樣用搜索針 S 找出像 I 的位置。', r'Describe how the search pin S is used to locate the image I.',
      r'由正上方同時望 S 及 I，左右輕輕移動頭部 \quad 1\\ 上下調整 S 的高度，直至頭部移動時 S 與 I 之間沒有相對移動（沒有視差），S 便在 I 的高度 \quad 1',
      r'Look down at S and I together from above while moving the head slightly from side to side \quad 1\\ Adjust the height of S until there is no relative movement between S and I (no parallax); S is then at the level of I \quad 1', '1+1'),
    P(2, 2, r'他量得 $h=12.0$ cm，$h^{\prime}=9.1$ cm。求水的折射率。', r'He finds that $h=12.0$ cm and $h^{\prime}=9.1$ cm. Find the refractive index of water.',
      r'$n=\dfrac{h}{h^{\prime}}=\dfrac{12.0}{9.1}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n_, 3), r'$n=\dfrac{h}{h^{\prime}}=\dfrac{12.0}{9.1}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n_, 3), '1M+1A'),
    P(1, 2, r'寫出這個實驗的一個注意事項。', r'State one precaution in this experiment.',
      r'眼睛要在 O 的正上方垂直往下望（或：用較深的水令讀數較大，減少百分誤差）\quad 1',
      r'The eye should look vertically down from directly above O (or: use deeper water so that the readings are larger and the percentage error is smaller) \quad 1', '1')],
   fig_zh=fbx['zh'], fig_en=fbx['en'])

# depth-SQ3 易：玻璃塊上的記號
t_, n = 4.5, 1.50
fbk = figs(block, Tg=2.4, n=n, tlab='4.5 cm')
sq(T, 1,
   r'一塊厚 4.5 cm 的玻璃塊（折射率 1.50）放在紙上的記號 X 上。由正上方往下望，看到 X 的像 I，如下圖所示（不按比例）。',
   r'A glass block 4.5 cm thick (refractive index 1.50) is placed on a mark X on a piece of paper. Looking vertically down from above, an image I of X is seen, as shown (not to scale).',
   [P(2, 2, r'求 I 在玻璃塊頂面下多深。', r'Find how far below the top surface of the block I is.',
      r'視深 $=\dfrac{4.5}{1.50}$ \quad 1M\\ $=%s$ cm \quad 1A' % sf(t_ / n, 2), r'Apparent depth $=\dfrac{4.5}{1.50}$ \quad 1M\\ $=%s$ cm \quad 1A' % sf(t_ / n, 2), '1M+1A'),
    P(1, 1, r'X 看起來升高了多少？', r'By how much does X appear to be raised?', r'$4.5-%s=%s$ cm \quad 1A' % (sf(t_ / n, 2), sf(t_ - t_ / n, 2)),
      r'$4.5-%s=%s$ cm \quad 1A' % (sf(t_ / n, 2), sf(t_ - t_ / n, 2)), '1A'),
    P(2, 2, r'若改用一塊厚 9.0 cm、由同一種玻璃造成的玻璃塊，X 看起來升高多少？', r'If a block of the same glass but 9.0 cm thick is used instead, by how much does X appear to be raised?',
      r'升高 $=9.0\left(1-\dfrac{1}{1.50}\right)$ \quad 1M\\ $=%s$ cm（升高與厚度成正比）\quad 1A' % sf(9.0 * (1 - 1 / n), 2),
      r'Rise $=9.0\left(1-\dfrac{1}{1.50}\right)$ \quad 1M\\ $=%s$ cm (the rise is proportional to the thickness) \quad 1A' % sf(9.0 * (1 - 1 / n), 2), '1M+1A')],
   **fbk)

# depth-SQ4 中：數據表
rows_r = [6.0, 9.0, 12.0, 15.0]
rows_a = [4.4, 6.6, 8.9, 11.0]
sl = (rows_a[-1] - rows_a[0]) / (rows_r[-1] - rows_r[0])
n_ = 1 / sl
tz = table([('實深 / cm', ['%.1f' % v for v in rows_r]), ('視深 / cm', ['%.1f' % v for v in rows_a])], hw=2.6, cw=1.4)
te = table([('real depth / cm', ['%.1f' % v for v in rows_r]), ('apparent depth / cm', ['%.1f' % v for v in rows_a])], hw=3.6, cw=1.4)
sq(T, 2,
   r'一名學生在量筒中加入不同深度的某液體，每次由正上方量度筒底記號的實深及視深，結果如下表。',
   r'A student pours different depths of a liquid into a measuring cylinder and each time measures, from directly above, the real depth and apparent depth of a mark at the bottom. The results are shown in the table.',
   [P(2, 3, r'解釋為何視深對實深的線圖應是一條通過原點的直線。', r'Explain why a graph of apparent depth against real depth should be a straight line through the origin.',
      r'視深 $=\dfrac{\text{實深}}{n}$，$n$ 是常數 \quad 1\\ 所以視深與實深成正比，線圖是通過原點的直線，斜率為 $\dfrac{1}{n}$ \quad 1',
      r'Apparent depth $=\dfrac{\text{real depth}}{n}$ and $n$ is constant \quad 1\\ So apparent depth is directly proportional to real depth: a straight line through the origin with slope $\dfrac{1}{n}$ \quad 1', '1+1'),
    P(2, 3, r'用表中第一組及最後一組數據求斜率，並由此求液體的折射率。', r'Use the first and last sets of data to find the slope, and hence find the refractive index of the liquid.',
      r'斜率 $=\dfrac{11.0-4.4}{15.0-6.0}=%s$ \quad 1M\\ $n=\dfrac{1}{%s}=%s$ \quad 1A' % (sf(sl, 3), sf(sl, 3), sf(n_, 3)),
      r'Slope $=\dfrac{11.0-4.4}{15.0-6.0}=%s$ \quad 1M\\ $n=\dfrac{1}{%s}=%s$ \quad 1A' % (sf(sl, 3), sf(sl, 3), sf(n_, 3)), '1M+1A'),
    P(1, 2, r'預測實深為 20.0 cm 時的視深。', r'Predict the apparent depth when the real depth is 20.0 cm.',
      r'$\dfrac{20.0}{%s}=%s$ cm \quad 1A' % (sf(n_, 3), sf(20.0 / n_, 3)), r'$\dfrac{20.0}{%s}=%s$ cm \quad 1A' % (sf(n_, 3), sf(20.0 / n_, 3)), '1A'),
    P(1, 2, r'為何量度視深時要由正上方垂直往下望？', r'Why must the apparent depth be measured by looking vertically down from directly above?',
      r'斜看時像的位置會改變（看起來更淺），$\dfrac{\text{實深}}{\text{視深}}=n$ 只在垂直觀看時成立 \quad 1',
      r'The image position changes when viewed obliquely (it looks shallower); $\dfrac{\text{real depth}}{\text{apparent depth}}=n$ only holds for vertical viewing \quad 1', '1')],
   fig_zh=tz, fig_en=te)
assert sf(20.0 / n_, 3) == sf(20.0 * sl, 3)

# depth-SQ5 中：石蠟油與水
d1, n1, d2, n2 = 3.0, 1.44, 5.0, 1.33
a1_ = d1 / n1
tot = a1_ + d2 / n2
allw = (d1 + d2) / n2
fl2 = {L: layers(L, 1.0, 1.65, '3.0 cm', '5.0 cm') for L in ('zh', 'en')}
sq(T, 2,
   r'一個燒杯內有 5.0 cm 深的水（折射率 1.33），水面上浮着一層 3.0 cm 厚的油（折射率 1.44），杯底有一枚硬幣，如下圖所示。由正上方往下望。',
   r'A beaker contains water (refractive index 1.33) 5.0 cm deep, with a layer of oil (refractive index 1.44) 3.0 cm thick floating on it. A coin is at the bottom, as shown. It is viewed from directly above.',
   [P(1, 2, r'油–水界面看起來在油面下多深？', r'How far below the oil surface does the oil–water boundary appear to be?',
      r'$\dfrac{3.0}{1.44}=%s$ cm \quad 1A' % sf(a1_, 3), r'$\dfrac{3.0}{1.44}=%s$ cm \quad 1A' % sf(a1_, 3), '1A'),
    P(2, 2, r'求硬幣看起來在油面下多深。', r'Find how far below the oil surface the coin appears to be.',
      r'$\dfrac{3.0}{1.44}+\dfrac{5.0}{1.33}$ \quad 1M\\ $=%s$ cm \quad 1A' % sf(tot, 3), r'$\dfrac{3.0}{1.44}+\dfrac{5.0}{1.33}$ \quad 1M\\ $=%s$ cm \quad 1A' % sf(tot, 3), '1M+1A'),
    P(2, 3, r'若把油換成 3.0 cm 的水（總深度不變），硬幣看起來會較深還是較淺？以計算支持你的答案。', r'If the oil is replaced by 3.0 cm of water (same total depth), does the coin appear deeper or shallower? Support your answer with a calculation.',
      r'$\dfrac{8.0}{1.33}=%s$ cm \quad 1\\ 比 %s cm 深，所以硬幣看起來較深（水的折射率較小）\quad 1' % (sf(allw, 3), sf(tot, 3)),
      r'$\dfrac{8.0}{1.33}=%s$ cm \quad 1\\ This is more than %s cm, so the coin appears deeper (water has a smaller refractive index) \quad 1' % (sf(allw, 3), sf(tot, 3)), '1+1')],
   fig_zh=fl2['zh'], fig_en=fl2['en'])

# depth-SQ6 中：魚與翠鳥互望
hb, df, n = 0.90, 0.40, 1.33
sq(T, 2,
   r'一隻翠鳥停在平靜水面上方 0.90 m，一條魚在翠鳥正下方、水面下 0.40 m。水的折射率為 1.33。牠們沿垂直方向互相觀看。',
   r'A kingfisher is 0.90 m above a calm water surface. A fish is directly below it, 0.40 m below the surface. The refractive index of water is 1.33. They look at each other along the vertical.',
   [P(2, 2, r'對魚來說，翠鳥看起來在水面上方多高？', r'To the fish, how high above the water surface does the kingfisher appear to be?',
      r'視高 $=1.33\times0.90$ \quad 1M\\ $=%s$ m \quad 1A' % sf(hb * n, 3), r'Apparent height $=1.33\times0.90$ \quad 1M\\ $=%s$ m \quad 1A' % sf(hb * n, 3), '1M+1A'),
    P(1, 2, r'魚覺得翠鳥與自己相距多遠？', r'How far away does the kingfisher appear to the fish?',
      r'$%s+0.40=%s$ m \quad 1A' % (sf(hb * n, 3), sf(hb * n + df, 3)), r'$%s+0.40=%s$ m \quad 1A' % (sf(hb * n, 3), sf(hb * n + df, 3)), '1A'),
    P(2, 2, r'翠鳥覺得魚與自己相距多遠？', r'How far away does the fish appear to the kingfisher?',
      r'魚的視深 $=\dfrac{0.40}{1.33}=%s$ m \quad 1M\\ 距離 $=0.90+%s=%s$ m \quad 1A' % (sf(df / n, 3), sf(df / n, 3), sf(hb + df / n, 3)),
      r'Apparent depth of fish $=\dfrac{0.40}{1.33}=%s$ m \quad 1M\\ Distance $=0.90+%s=%s$ m \quad 1A' % (sf(df / n, 3), sf(df / n, 3), sf(hb + df / n, 3)), '1M+1A')])

# depth-SQ7 中：移動顯微鏡量度液體
R1, R2, R3 = 3.20, 3.95, 5.70
real, app = R3 - R1, R3 - R2
n_ = real / app
tz = table([('對焦位置', ['讀數 / cm']), ('空碟底的記號', ['3.20']), ('加液體後碟底的記號', ['3.95']), ('液面上的粉末', ['5.70'])], hw=4.4, cw=2.2)
te = table([('Focused on', ['Reading / cm']), ('mark on empty dish', ['3.20']), ('mark after adding liquid', ['3.95']), ('powder on liquid surface', ['5.70'])], hw=4.6, cw=2.4)
sq(T, 2,
   r'一名學生用移動顯微鏡量度某液體的折射率。他先對焦在空培養皿底的記號，然後加入液體，再對焦在記號，最後對焦在撒在液面上的少許粉末。讀數如下表所示（讀數越大，顯微鏡越高）。',
   r'A student uses a travelling microscope to measure the refractive index of a liquid. He first focuses on a mark at the bottom of an empty Petri dish, then adds the liquid and focuses on the mark again, and finally focuses on a little powder sprinkled on the liquid surface. The readings are shown in the table (a larger reading means the microscope is higher).',
   [P(1, 1, r'求液體的實深。', r'Find the real depth of the liquid.', r'$5.70-3.20=%s$ cm \quad 1A' % sf(real, 3), r'$5.70-3.20=%s$ cm \quad 1A' % sf(real, 3), '1A'),
    P(1, 1, r'求記號的視深。', r'Find the apparent depth of the mark.', r'$5.70-3.95=%s$ cm \quad 1A' % sf(app, 3), r'$5.70-3.95=%s$ cm \quad 1A' % sf(app, 3), '1A'),
    P(2, 2, r'求液體的折射率。', r'Find the refractive index of the liquid.',
      r'$n=\dfrac{%s}{%s}$ \quad 1M\\ $=%s$ \quad 1A' % (sf(real, 3), sf(app, 3), sf(n_, 3)), r'$n=\dfrac{%s}{%s}$ \quad 1M\\ $=%s$ \quad 1A' % (sf(real, 3), sf(app, 3), sf(n_, 3)), '1M+1A'),
    P(1, 2, r'為何用移動顯微鏡，而不用大頭針及搜索針？', r'Why is a travelling microscope used instead of pins and a search pin?',
      r'液體很淺，實深及視深都只有幾 cm，顯微鏡可準確對焦及讀數，誤差較小 \quad 1',
      r'The liquid is shallow and the depths are only a few cm; the microscope can focus and be read precisely, giving smaller errors \quad 1', '1')],
   fig_zh=tz, fig_en=te)

# depth-SQ8 中：斜看
H, i, n = 0.60, 25.0, 1.33
r_ = asind(n * sind(i))
x = H * tand(i)
dI = x / tand(r_)
po8 = {L: pool(L, Hd=2.4, n=n, xs=(2.4 * tand(22.5), 2.4 * tand(25)), up_len=1.7, dlab='0.60 m', angles=(r'$25^\circ$', r'$r$'), W=(-1.6, 4.4))[0] for L in ('zh', 'en')}
sq(T, 2,
   r'一顆小石 O 在池水面下 0.60 m。由 O 發出的一條光線以入射角 25° 射到水面，折射後進入岸上一個人的眼睛，如下圖所示（不按比例）。另一條相鄰的光線也進入眼睛，兩條折射光線向後延長，交於像 I。水的折射率為 1.33。',
   r'A pebble O is 0.60 m below the surface of a pond. A ray from O hits the water surface at an angle of incidence of 25° and is refracted into the eye of a person on the bank, as shown (not to scale). A neighbouring ray also enters the eye; the two refracted rays traced back meet at the image I. The refractive index of water is 1.33.',
   [P(2, 2, r'求折射角 $r$。', r'Find the angle of refraction $r$.',
      r'$\sin r=1.33\sin25^\circ$ \quad 1M\\ $r=%s$ \quad 1A' % deg(r_), r'$\sin r=1.33\sin25^\circ$ \quad 1M\\ $r=%s$ \quad 1A' % deg(r_), '1M+1A'),
    P(1, 2, r'求光線射到水面之處與 O 的水平距離。', r'Find the horizontal distance between O and the point where the ray reaches the surface.',
      r'$x=0.60\tan25^\circ=%s$ m \quad 1A' % sf(x, 3), r'$x=0.60\tan25^\circ=%s$ m \quad 1A' % sf(x, 3), '1A'),
    P(2, 3, r'折射光線向後延長，與通過 O 的垂直線相交於水面下多深？', r'The refracted ray is traced back. How far below the surface does it meet the vertical line through O?',
      r'深度 $=\dfrac{x}{\tan r}=\dfrac{%s}{\tan%s}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(x, 3), deg(r_), sf(dI, 3)),
      r'Depth $=\dfrac{x}{\tan r}=\dfrac{%s}{\tan%s}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(x, 3), deg(r_), sf(dI, 3)), '1M+1A'),
    P(1, 2, r'與由正上方觀看時比較，斜看時小石看起來較深還是較淺？', r'Compared with viewing from directly above, does the pebble look deeper or shallower when viewed obliquely?',
      r'正上方：$\dfrac{0.60}{1.33}=%s$ m；斜看時（約 %s m）較淺 \quad 1' % (sf(H / n, 3), sf(dI, 2)),
      r'From directly above: $\dfrac{0.60}{1.33}=%s$ m; viewed obliquely (about %s m) it looks shallower \quad 1' % (sf(H / n, 3), sf(dI, 2)), '1')],
   fig_zh=po8['zh'], fig_en=po8['en'])

# depth-SQ9 難：一邊加水一邊看像
rate, n = 2.0, 1.33
h = 12.0
sq(T, 3,
   r'一枚硬幣放在空水缸的底部。水由水喉注入，水面以每秒 2.0 mm 的穩定速率上升。一名學生由正上方觀看硬幣。水的折射率為 1.33。',
   r'A coin is at the bottom of an empty tank. Water flows in from a tap so that the water level rises steadily at 2.0 mm per second. A student views the coin from directly above. The refractive index of water is 1.33.',
   [P(1, 2, r'當水深為 12.0 cm 時，硬幣的像在水面下多深？', r'When the water is 12.0 cm deep, how far below the water surface is the image of the coin?',
      r'$\dfrac{12.0}{1.33}=%s$ cm \quad 1A' % sf(h / n, 3), r'$\dfrac{12.0}{1.33}=%s$ cm \quad 1A' % sf(h / n, 3), '1A'),
    P(1, 2, r'此時像在缸底上方多高？', r'At this moment, how high above the bottom of the tank is the image?',
      r'$12.0-%s=%s$ cm \quad 1A' % (sf(h / n, 3), sf(h - h / n, 3)), r'$12.0-%s=%s$ cm \quad 1A' % (sf(h / n, 3), sf(h - h / n, 3)), '1A'),
    P(2, 3, r'證明像以穩定速率上升，並求這個速率。', r'Show that the image rises at a steady rate, and find this rate.',
      r'水深 $h$ 時，像在缸底上方 $h\left(1-\dfrac{1}{n}\right)$，與 $h$ 成正比，所以 $h$ 穩定增加時像也穩定上升 \quad 1\\ 速率 $=2.0\left(1-\dfrac{1}{1.33}\right)=%s$ mm s$^{-1}$ \quad 1A' % sf(rate * (1 - 1 / n), 3),
      r'With water depth $h$, the image is $h\left(1-\dfrac{1}{n}\right)$ above the bottom, proportional to $h$, so it rises steadily as $h$ increases steadily \quad 1\\ Rate $=2.0\left(1-\dfrac{1}{1.33}\right)=%s$ mm s$^{-1}$ \quad 1A' % sf(rate * (1 - 1 / n), 3), '1+1A'),
    P(1, 2, r'像與水面之間的距離每秒增加多少？', r'By how much does the distance between the image and the water surface increase each second?',
      r'$\dfrac{2.0}{1.33}=%s$ mm \quad 1A' % sf(rate / n, 3), r'$\dfrac{2.0}{1.33}=%s$ mm \quad 1A' % sf(rate / n, 3), '1A')])

# depth-SQ10 難：斜看泳池的危險
H, r_, n = 1.60, 50.0, 1.33
i = asind(sind(r_) / n)
x = H * tand(i)
dI = x / tand(r_)
po10 = {L: pool(L, Hd=2.6, n=n, xs=(2.6 * tand(i - 2.5), 2.6 * tand(i)), up_len=1.8, dlab='1.60 m', olab='P', angles=(r'$i$', r'$50^\circ$'), W=(-1.6, 5.0))[0] for L in ('zh', 'en')}
sq(T, 3,
   r'泳池深 1.60 m。一名小童站在池邊，看池底的一點 P。由 P 發出的光線在水面折射，折射角為 50°，然後進入小童的眼睛，如下圖所示（不按比例）。水的折射率為 1.33。',
   r'A swimming pool is 1.60 m deep. A child standing at the edge looks at a point P on the bottom. A ray from P is refracted at the water surface with an angle of refraction of 50° and then enters the child’s eye, as shown (not to scale). The refractive index of water is 1.33.',
   [P(2, 2, r'求光線在水中的入射角 $i$。', r'Find the angle of incidence $i$ of the ray in the water.',
      r'$1.33\sin i=\sin50^\circ$ \quad 1M\\ $i=%s$ \quad 1A' % deg(i), r'$1.33\sin i=\sin50^\circ$ \quad 1M\\ $i=%s$ \quad 1A' % deg(i), '1M+1A'),
    P(1, 2, r'求光線射到水面之處與 P 的水平距離。', r'Find the horizontal distance between P and the point where the ray reaches the surface.',
      r'$1.60\tan%s=%s$ m \quad 1A' % (deg(i), sf(x, 3)), r'$1.60\tan%s=%s$ m \quad 1A' % (deg(i), sf(x, 3)), '1A'),
    P(2, 3, r'把折射光線向後延長至 P 的正上方。求交點在水面下多深。', r'The refracted ray is traced back to the vertical line above P. Find how far below the surface the intersection is.',
      r'深度 $=\dfrac{%s}{\tan50^\circ}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(x, 3), sf(dI, 3)), r'Depth $=\dfrac{%s}{\tan50^\circ}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(x, 3), sf(dI, 3)), '1M+1A'),
    P(1, 2, r'由正上方看，池底看來有 %s m 深。解釋為何站在池邊的小童容易低估泳池的深度。' % sf(H / n, 3), r'Viewed from directly above, the bottom appears %s m deep. Explain why a child standing at the edge can easily underestimate the depth of the pool.' % sf(H / n, 3),
      r'斜看時視深（約 %s m）比正上方看（%s m）更淺，比實深 1.60 m 淺得多，所以會以為池水很淺 \quad 1' % (sf(dI, 2), sf(H / n, 3)),
      r'Viewed obliquely the apparent depth (about %s m) is even less than from directly above (%s m), and much less than the real 1.60 m, so the pool seems shallow \quad 1' % (sf(dI, 2), sf(H / n, 3)), '1')],
   fig_zh=po10['zh'], fig_en=po10['en'])


# ---------- depth S ----------
H, n = 1.20, 1.33
s(T, 1, 2, 2,
  r'一個魚塘的水深 1.20 m，水的折射率為 1.33。從正上方望，塘底看起來在水面下多深？',
  r'A fish pond is 1.20 m deep and the refractive index of water is 1.33. Viewed from directly above, how far below the water surface does the bottom appear to be?',
  r'視深 $=\dfrac{1.20}{1.33}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(H / n, 3),
  r'Apparent depth $=\dfrac{1.20}{1.33}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(H / n, 3))

real, app = 30.0, 22.0
s(T, 1, 2, 2,
  r'一個量筒內盛有某液體，筒底記號的實深為 30.0 cm。從正上方望，記號的視深為 22.0 cm。求液體的折射率。',
  r'A measuring cylinder contains a liquid. The real depth of a mark at the bottom is 30.0 cm. Viewed from directly above, the apparent depth of the mark is 22.0 cm. Find the refractive index of the liquid.',
  r'$n=\dfrac{\text{實深}}{\text{視深}}=\dfrac{30.0}{22.0}$ \quad 1M\\ $=%s$ \quad 1A' % sf(real / app, 3),
  r'$n=\dfrac{\text{real depth}}{\text{apparent depth}}=\dfrac{30.0}{22.0}$ \quad 1M\\ $=%s$ \quad 1A' % sf(real / app, 3))

hb, df, n = 0.50, 0.80, 1.33
s(T, 2, 2, 3,
  r'一隻翠鳥在水面上方 0.50 m，垂直往下望正下方水面下 0.80 m 的一條魚。水的折射率為 1.33。翠鳥覺得魚與自己相距多遠？',
  r'A kingfisher 0.50 m above the water surface looks vertically down at a fish 0.80 m below the surface directly beneath it. The refractive index of water is 1.33. How far away does the fish appear to the kingfisher?',
  r'魚的視深 $=\dfrac{0.80}{1.33}=%s$ m \quad 1M\\ 距離 $=0.50+%s=%s$ m \quad 1A' % (sf(df / n, 3), sf(df / n, 3), sf(hb + df / n, 3)),
  r'Apparent depth of fish $=\dfrac{0.80}{1.33}=%s$ m \quad 1M\\ Distance $=0.50+%s=%s$ m \quad 1A' % (sf(df / n, 3), sf(df / n, 3), sf(hb + df / n, 3)))

a_, n = 5.0, 1.52
s(T, 2, 2, 3,
  r'一個邊長 5.0 cm 的玻璃立方體（折射率 1.52）的正中央有一個小氣泡。由立方體的一個面垂直望入，氣泡看起來在該面下多深？',
  r'A small air bubble is at the centre of a glass cube of side 5.0 cm (refractive index 1.52). Viewed normally through one face of the cube, how far below that face does the bubble appear to be?',
  r'實深 $=\dfrac{5.0}{2}=2.5$ cm \quad 1M\\ 視深 $=\dfrac{2.5}{1.52}=%s$ cm \quad 1A' % sf(2.5 / n, 3),
  r'Real depth $=\dfrac{5.0}{2}=2.5$ cm \quad 1M\\ Apparent depth $=\dfrac{2.5}{1.52}=%s$ cm \quad 1A' % sf(2.5 / n, 3))

t_, n = 8.0, 1.50
s(T, 2, 2, 3,
  r'把一疊總厚度為 8.0 mm 的玻璃片（折射率 1.50）放在一張郵票上。從正上方望，郵票看起來升高了多少？',
  r'A stack of glass slides of total thickness 8.0 mm (refractive index 1.50) is placed on a stamp. Viewed from directly above, by how much does the stamp appear to be raised?',
  r'視深 $=\dfrac{8.0}{1.50}=%s$ mm \quad 1M\\ 升高 $=8.0-%s=%s$ mm \quad 1A' % (sf(t_ / n, 3), sf(t_ / n, 3), sf(t_ - t_ / n, 3)),
  r'Apparent depth $=\dfrac{8.0}{1.50}=%s$ mm \quad 1M\\ Rise $=8.0-%s=%s$ mm \quad 1A' % (sf(t_ / n, 3), sf(t_ / n, 3), sf(t_ - t_ / n, 3)))

ha, n = 4.0, 1.33
s(T, 2, 2, 3,
  r'一名潛水員在水中垂直向上望正上方的一隻海鷗，海鷗看起來在水面上方 4.0 m。水的折射率為 1.33。海鷗實際上在水面上方多高？',
  r'A diver in the water looks vertically up at a seagull directly above. The seagull appears to be 4.0 m above the water surface. The refractive index of water is 1.33. How high above the water surface is the seagull actually?',
  r'由水中望，視高 $=n\times$ 實高 \quad 1M\\ 實高 $=\dfrac{4.0}{1.33}=%s$ m \quad 1A' % sf(ha / n, 2),
  r'Viewed from water, apparent height $=n\times$ actual height \quad 1M\\ Actual height $=\dfrac{4.0}{1.33}=%s$ m \quad 1A' % sf(ha / n, 2))

a0, add, n = 0.30, 0.10, 1.33
r0 = a0 * n
a2 = (r0 + add) / n
s(T, 3, 3, 4,
  r'從正上方望，一個水缸的缸底看起來在水面下 0.30 m。再加入水，令水深增加 0.10 m。水的折射率為 1.33。現在缸底看起來在水面下多深？',
  r'Viewed from directly above, the bottom of a tank appears 0.30 m below the water surface. More water is added so that the depth increases by 0.10 m. The refractive index of water is 1.33. How far below the water surface does the bottom appear now?',
  r'原來實深 $=1.33\times0.30=%s$ m \quad 1M\\ 新實深 $=%s+0.10=%s$ m \quad 1M\\ 新視深 $=\dfrac{%s}{1.33}=%s$ m \quad 1A' % (sf(r0, 3), sf(r0, 3), sf(r0 + add, 3), sf(r0 + add, 3), sf(a2, 3)),
  r'Original real depth $=1.33\times0.30=%s$ m \quad 1M\\ New real depth $=%s+0.10=%s$ m \quad 1M\\ New apparent depth $=\dfrac{%s}{1.33}=%s$ m \quad 1A' % (sf(r0, 3), sf(r0, 3), sf(r0 + add, 3), sf(r0 + add, 3), sf(a2, 3)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('app', 'MC'): 33, ('app', 'SQ'): 20, ('app', 'S'): 13, ('depth', 'MC'): 17, ('depth', 'SQ'): 10, ('depth', 'S'): 7}
    assert dict(kinds) == want, kinds
    assert len(Q) == 100
    diff = Counter(q['diff'] for q in Q)
    assert 25 <= diff[1] <= 35 and 45 <= diff[2] <= 55 and 15 <= diff[3] <= 25, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 3, ans
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = repr(q)
        assert '<br' not in txt and '上題' not in txt
    nfig = sum(1 for q in Q if (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q.get('parts', []))))
    nsqfig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return diff, ans, nfig, nsqfig


_DIFF, _ANS, _NFIG, _NSQFIG = _selfcheck()


# 角度格式：數學模式外的「x°」改為 $x^\circ$，數學模式內的「°」改為 ^\circ（只改文字，不改圖）
def _fixdeg(t):
    seg = re.split(r'(?<!\\)\$', t)
    for k in range(len(seg)):
        if k % 2 == 0:
            seg[k] = re.sub(r'(\d+(?:\.\d+)?)\s?°', r'$\1^\\circ$', seg[k]).replace('°', r'$^\circ$')
        else:
            seg[k] = seg[k].replace('°', r'^\circ')
    return '$'.join(seg)


for _q in Q:
    for _k in ('zh', 'en', 'why_zh', 'why_en', 'ans_zh', 'ans_en', 'zh_after', 'en_after'):
        if isinstance(_q.get(_k), str):
            _q[_k] = _fixdeg(_q[_k])
    for _k in ('opts', 'opts_zh', 'opts_en'):
        if _k in _q:
            _q[_k] = [_fixdeg(o) for o in _q[_k]]
    for _p in _q.get('parts', []):
        for _k in ('zh', 'en', 'ms_zh', 'ms_en', 'zh_after', 'en_after'):
            if isinstance(_p.get(_k), str):
                _p[_k] = _fixdeg(_p[_k])
if __name__ == '__main__':
    print('題數', len(Q), '難度', dict(_DIFF), 'MC 答案', dict(_ANS), '有圖題', _NFIG, 'SQ 有圖', _NSQFIG)
