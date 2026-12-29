# D5 新題（批次 D5-b1）：磁鐵與磁場、長直導線的磁場
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'magnet': {'zh': '磁鐵與磁場', 'en': 'Magnets and magnetic fields'},
          'wire': {'zh': '長直導線的磁場', 'en': 'Field of a long straight wire'}}
MU0 = 4 * math.pi * 1e-7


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


def sci(x, n=3):
    """科學記數 a\\times10^{b}（不含 $）。"""
    s = sf(x, n)
    v = float(s)
    e = math.floor(math.log10(abs(v)))
    m = Decimal(s) / (Decimal(10) ** e)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def TT(x, n=3):
    """磁場值：$a\\times10^{b}$ T。"""
    return '$%s$ T' % sci(x, n)


def ang(x, n=3):
    return '$%s^\\circ$' % sf(x, n)


def F(_t, **k):
    for a, b in k.items():
        _t = _t.replace('@' + a + '@', str(b))
    assert '@' not in _t, _t
    return _t


def tr(L, x):
    return x[0] if isinstance(x, tuple) and L == 'zh' else (x[1] if isinstance(x, tuple) else x)


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'


# ---------------- 圖件 ----------------
def outof(x, y, r=0.17, lab=None, pos='below'):
    """出紙 ⊙。"""
    s = r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.3f); \fill (%.3f,%.3f) circle (%.3f);' % (x, y, r, x, y, r * 0.28)
    if lab:
        s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, x, y + (r if pos == 'above' else (-r if pos == 'below' else 0)), lab)
    return s


def into(x, y, r=0.17, lab=None, pos='below'):
    """入紙 ⊗。"""
    d = r * 0.7071
    s = r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.3f); \draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x, y, r, x - d, y - d, x + d, y + d, x - d, y + d, x + d, y - d)
    if lab:
        s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, x, y + (r if pos == 'above' else (-r if pos == 'below' else 0)), lab)
    return s


def pt(x, y, lab, pos='above right', bg=False):
    return r'\fill (%.3f,%.3f) circle (1.7pt); \node[%s,inner sep=%s] at (%.3f,%.3f) {%s};' % (x, y, pos + (',fill=white,outer sep=2.5pt' if bg else ''), '0.8pt' if bg else '2pt', x, y, lab)


def compass(x, y, a, r=0.27, lab=None, pos='below'):
    """小指南針；a：N 端（黑色）指向的角度（度）。"""
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    L, W = 0.82 * r, 0.2 * r
    tip = (x + L * c, y + L * s_)
    tail = (x - L * c, y - L * s_)
    p1 = (x - W * s_, y + W * c)
    p2 = (x + W * s_, y - W * c)
    t = r'\draw[fill=white] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    t += r'\fill (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (tip + p1 + p2)
    t += r'\draw[fill=white,line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (tail + p1 + p2)
    if lab:
        px = x - r if pos == 'left' else (x + r if pos == 'right' else x)
        py = y - r if pos == 'below' else (y + r if pos == 'above' else y)
        t += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, px, py, lab)
    return t


def magnet(cx, cy, w, h, poles=('S', 'N'), vert=False, lab=None, labpos='below', fs=r'\small'):
    """棒磁鐵。水平時 poles=(左, 右)；豎直時 poles=(下, 上)。空字串表示不標。"""
    if not vert:
        x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
        t = r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f); \draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y0, x1, y1, cx, y0, cx, y1)
        t += r'\node[font=%s\bfseries] at (%.3f,%.3f) {%s}; \node[font=%s\bfseries] at (%.3f,%.3f) {%s};' % (fs, cx - w / 4, cy, poles[0], fs, cx + w / 4, cy, poles[1])
    else:
        x0, x1, y0, y1 = cx - h / 2, cx + h / 2, cy - w / 2, cy + w / 2
        t = r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f); \draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y0, x1, y1, x0, cy, x1, cy)
        t += r'\node[font=%s\bfseries] at (%.3f,%.3f) {%s}; \node[font=%s\bfseries] at (%.3f,%.3f) {%s};' % (fs, cx, cy - w / 4, poles[0], fs, cx, cy + w / 4, poles[1])
    if lab:
        t += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (labpos, cx, y0 if labpos == 'below' else y1, lab)
    return t


def bar_poles(cx, cy, w, sgn=1, vert=False, k=1.0):
    """棒磁鐵的兩個「磁極點」(x, y, q)：sgn=1 表示右（或上）端為 N。"""
    d = w / 2 - 0.12 * w
    if vert:
        return [(cx, cy + d, sgn * k), (cx, cy - d, -sgn * k)]
    return [(cx + d, cy, sgn * k), (cx - d, cy, -sgn * k)]


def north(L, x, y, l=0.8):
    lab = '北' if L == 'zh' else 'north'
    return r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f) node[above,inner sep=2pt] {%s};' % (AR, x, y, x, y + l, lab)


# ---------------- 磁場線描跡 ----------------
def bfield(poles, uni, x, y):
    bx, by = uni
    for (px, py, q) in poles:
        dx, dy = x - px, y - py
        r2 = dx * dx + dy * dy + 1e-9
        r3 = r2 ** 1.5
        bx += q * dx / r3
        by += q * dy / r3
    return bx, by


def trace(poles, uni, x, y, sgn, box, ds=0.02, nmax=3000, stop=0.05):
    pts = [(x, y)]
    X0, Y0, X1, Y1 = box
    for _ in range(nmax):
        bx, by = bfield(poles, uni, x, y)
        m = math.hypot(bx, by)
        if m < 1e-4:
            break
        xm, ym = x + sgn * bx / m * ds / 2, y + sgn * by / m * ds / 2
        bx, by = bfield(poles, uni, xm, ym)
        m = math.hypot(bx, by)
        if m < 1e-4:
            break
        x, y = x + sgn * bx / m * ds, y + sgn * by / m * ds
        pts.append((x, y))
        if x < X0 - 0.3 or x > X1 + 0.3 or y < Y0 - 0.3 or y > Y1 + 0.3:
            break
        if any(math.hypot(x - px, y - py) < stop and q * sgn < 0 for (px, py, q) in poles):
            break
    return pts


def _inside(p, rects):
    return any(r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3] for r in rects)


def flines(poles, uni, seeds, box, rects=(), arrows=True, lw='semithick', amin=0.6, afrac=0.5, rev=False):
    """seeds: [(x, y, sgn)]，sgn=1 沿磁場方向描，-1 逆方向描。rects：磁鐵範圍（線在其內不畫箭咀）。"""
    X0, Y0, X1, Y1 = box
    out = r'\begin{scope}\clip (%.3f,%.3f) rectangle (%.3f,%.3f);' % box
    for (x, y, sg) in seeds:
        p = trace(poles, uni, x, y, sg, box)
        if sg < 0:
            if any(math.hypot(p[-1][0] - px, p[-1][1] - py) < 0.08 and q > 0 for (px, py, q) in poles):
                continue  # 由 S 極逆描回到 N 極：與正向描重複
            p = p[::-1]
        if rev:
            p = p[::-1]
        # 抽樣
        keep = [p[0]]
        acc = 0
        for i in range(1, len(p)):
            acc += math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])
            if acc >= 0.08 or i == len(p) - 1:
                keep.append(p[i]); acc = 0
        if len(keep) < 2:
            continue
        out += r'\draw[%s] plot[smooth,tension=0.4] coordinates {%s};' % (lw, ' '.join('(%.3f,%.3f)' % q for q in keep))
        if arrows:
            vis = [(X0 + 0.05 <= q[0] <= X1 - 0.05 and Y0 + 0.05 <= q[1] <= Y1 - 0.05 and not _inside(q, rects)) for q in p]
            best, cur, bs = (0, 0), None, 0
            for i, v in enumerate(vis + [False]):
                if v and cur is None:
                    cur = i
                elif not v and cur is not None:
                    if i - cur > best[1] - best[0]:
                        best = (cur, i)
                    cur = None
            i0, i1 = best
            length = sum(math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]) for i in range(i0 + 1, i1))
            if i1 - i0 > 3 and length >= amin:
                k = i0 + int((i1 - i0) * afrac)
                k = min(max(k, i0 + 1), i1 - 2)
                a, b = p[k], p[k + 1]
                d = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-12
                ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
                out += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR.replace('2.2', '2.0'), a[0] - ux * 0.04, a[1] - uy * 0.04, a[0] + ux * 0.04, a[1] + uy * 0.04)
    return out + r'\end{scope}'


def ring_seeds(px, py, n, r=0.06, sgn=1, a0=None, skip=()):
    a0 = 180.0 / n if a0 is None else a0
    out = []
    for i in range(n):
        a = a0 + i * 360.0 / n
        if any(abs(((a - s) + 180) % 360 - 180) < 1e-6 for s in skip):
            continue
        out.append((px + r * math.cos(math.radians(a)), py + r * math.sin(math.radians(a)), sgn))
    return out


def auto_seeds(poles, n=14, skipN=(), skipS=()):
    """每個 N 極（q>0）正向、每個 S 極逆向，各 n 條。"""
    out = []
    for (px, py, q) in poles:
        out += ring_seeds(px, py, n, sgn=1 if q > 0 else -1, skip=skipN if q > 0 else skipS)
    return out


def nseeds(nx, ny, d=0.05):
    """經過中性點附近的 4 條線（四個對角方向，各正向描）。"""
    return [(nx + d * a, ny + d * b, sg) for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)) for sg in (1, -1)]


def neutral(poles, uni, x, y, it=60):
    """由 (x, y) 附近用牛頓法找磁場為零的點。"""
    h = 1e-5
    for _ in range(it):
        bx, by = bfield(poles, uni, x, y)
        ax, ay = bfield(poles, uni, x + h, y); cx_, cy_ = bfield(poles, uni, x, y + h)
        j11, j21, j12, j22 = (ax - bx) / h, (ay - by) / h, (cx_ - bx) / h, (cy_ - by) / h
        det = j11 * j22 - j12 * j21
        if abs(det) < 1e-14:
            break
        dx = (bx * j22 - by * j12) / det
        dy = (by * j11 - bx * j21) / det
        x, y = x - dx, y - dy
        if math.hypot(dx, dy) < 1e-9:
            break
    return x, y


def mrect(cx, cy, w, h, vert=False):
    return (cx - h / 2, cy - w / 2, cx + h / 2, cy + w / 2) if vert else (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def fdir(poles, uni, x, y):
    """(x, y) 處磁場方向（度）。"""
    bx, by = bfield(poles, uni, x, y)
    return math.degrees(math.atan2(by, bx))


# ---------------- 導線圖 ----------------
def wire_h(x1, x2, y, right=True, lab='$I$', lw='line width=1.4pt'):
    m = (x1 + x2) / 2
    a, b = (x1, x2) if right else (x2, x1)
    t = r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (lw, x1, y, x2, y)
    t += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, m - (0.3 if right else -0.3), y + 0.28, m + (0.3 if right else -0.3), y + 0.28)
    if lab:
        t += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (m, y + 0.3, lab)
    return t


def wire_v(x, y1, y2, up=True, lab='$I$', lw='line width=1.4pt', side='left'):
    m = (y1 + y2) / 2
    dx = -0.28 if side == 'left' else 0.28
    t = r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (lw, x, y1, x, y2)
    t += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, x + dx, m - (0.3 if up else -0.3), x + dx, m + (0.3 if up else -0.3))
    if lab:
        t += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (side, x + dx, m, lab)
    return t


def circ_lines(x, y, radii, ccw=True, aang=90):
    """以 (x, y) 為中心的同心圓磁場線，每圈在 aang 度處加箭咀。"""
    t = ''
    for r in radii:
        t += r'\draw[semithick] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
        a = math.radians(aang)
        px, py = x + r * math.cos(a), y + r * math.sin(a)
        ux, uy = (-math.sin(a), math.cos(a)) if ccw else (math.sin(a), -math.cos(a))
        t += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR.replace('2.2', '2.0'), px - ux * 0.05, py - uy * 0.05, px + ux * 0.05, py + uy * 0.05)
    return t


def tbl(L, rows, widths, rh=0.62, head=True):
    """表格。rows: 每行為一列，cell 可為 str 或 (中, 英)。"""
    W = sum(widths)
    H = rh * len(rows)
    b = PIC + r'\draw[thick] (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw%s (0,%.2f) -- (%.2f,%.2f);' % ('[thick]' if (r == 1 and head) else '', -r * rh, W, -r * rh)
    x = 0
    for c in widths[:-1]:
        x += c
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, row in enumerate(rows):
        x = 0
        for c, cell in enumerate(row):
            txt = tr(L, cell)
            b += r'\node[align=center,font=\small] at (%.2f,%.2f) {%s};' % (x + widths[c] / 2, -(r + 0.5) * rh, txt)
            x += widths[c]
    return b + END


def axes(L, nx, ny, g, xt, yt, xlab, ylab, xe=1, ye=1):
    """方格紙坐標軸（正方形格，邊長 g cm）。"""
    b = PIC + r'\draw[gray!45,very thin] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (g, nx * g, ny * g)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * g + 0.5, tr(L, xlab))
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * g + 0.5, tr(L, ylab))
    for i in range(0, nx + 1, xe):
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,font=\footnotesize] {%s};' % (i * g, i * g, xt(i))
    for j in range(ye, ny + 1, ye):
        b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,font=\footnotesize] {%s};' % (j * g, j * g, yt(j))
    return b


# ---------------- helpers ----------------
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
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []
M, W = 'magnet', 'wire'

# =====================================================================
# MC：磁鐵與磁場（33 題：易 10、中 17、難 6）
# =====================================================================

# M1 易：磁極相互作用推論
Q.append(mc(M, 1,
    r'磁鐵 X 的 N 極靠近磁鐵 Y 的 P 端時，兩者互相排斥。Q 是磁鐵 Y 的另一端。若把磁鐵 X 的 S 極靠近 Q 端，會發生甚麼事？',
    r'When the N-pole of magnet X is brought near end P of magnet Y, they repel each other. Q is the other end of magnet Y. What happens when the S-pole of magnet X is brought near end Q?',
    ('互相排斥', 'They repel each other.'),
    [('互相吸引', 'They attract each other.'), ('沒有作用力', 'There is no force between them.'), ('先互相吸引，然後互相排斥', 'They attract at first and then repel.')], 'B',
    r'X 的 N 極排斥 P，所以 P 是 N 極，另一端 Q 是 S 極。X 的 S 極與 Q（S 極）是同極，所以互相排斥。選「互相吸引」的同學誤以為 Q 與 P 同極。',
    r'The N-pole of X repels P, so P is an N-pole and the other end Q is an S-pole. The S-pole of X and Q (S-pole) are like poles, so they repel. Choosing ‘attract’ wrongly takes Q to be the same pole as P.'))

# M2 易：磁場線切線的意義
Q.append(mc(M, 1,
    r'磁場線上某一點的切線方向表示',
    r'The direction of the tangent to a magnetic field line at a point gives',
    ('放在該點的小指南針 N 極所指的方向', 'the direction in which the N-pole of a small compass placed at that point points'),
    [('放在該點的小指南針 S 極所指的方向', 'the direction in which the S-pole of a small compass placed at that point points'),
     ('由該點指向最近磁極的方向', 'the direction from that point towards the nearest pole'),
     ('放在該點的鐵釘被吸向的磁極的方向', 'the direction of the pole towards which an iron nail placed at that point is attracted')], 'A',
    r'磁場方向定義為小指南針 N 極在該點所指的方向，即磁場線的切線方向。磁場線一般是曲線，不一定指向最近的磁極；鐵釘被 N 極或 S 極都會吸引，不能表示磁場方向。',
    r'The direction of a magnetic field is defined as the direction in which the N-pole of a small compass points; this is along the tangent to the field line. Field lines are usually curved and do not necessarily point to the nearest pole; an iron nail is attracted by either pole, so it cannot show the field direction.'))

# M3 易：非磁性物料
Q.append(mc(M, 1,
    r'以下哪一種金屬不會被磁鐵吸引？',
    r'Which of the following metals is NOT attracted by a magnet?',
    ('鋁', 'aluminium'), [('鎳', 'nickel'), ('鈷', 'cobalt'), ('鋼', 'steel')], 'D',
    r'鐵、鋼、鈷和鎳都是磁性物料，會被磁鐵吸引；鋁是非磁性物料，所以不被吸引。',
    r'Iron, steel, cobalt and nickel are magnetic materials and are attracted by a magnet; aluminium is a non-magnetic material, so it is not attracted.'))

# M4 易：確定磁鐵的方法
Q.append(mc(M, 1,
    r'一名學生有一根金屬棒 X 和一枚棒磁鐵。以下哪一項觀察可以肯定 X 是一枚磁鐵？',
    r'A student has a metal rod X and a bar magnet. Which of the following observations shows for certain that X is a magnet?',
    ('X 的一端被磁鐵的 N 極排斥', 'One end of X is repelled by the N-pole of the magnet.'),
    [('X 的一端被磁鐵的 N 極吸引', 'One end of X is attracted by the N-pole of the magnet.'),
     ('X 的兩端都被磁鐵的 S 極吸引', 'Both ends of X are attracted by the S-pole of the magnet.'),
     ('X 能夠被磁鐵吸起', 'X can be lifted by the magnet.')], 'C',
    r'未被磁化的磁性物料（例如鐵）也會被磁鐵的任何一極吸引，所以「吸引」不能證明 X 是磁鐵。只有磁鐵與磁鐵之間才會互相排斥，所以排斥是可靠的測試。',
    r'An unmagnetised magnetic material (such as iron) is also attracted by either pole of a magnet, so attraction does not prove that X is a magnet. Repulsion occurs only between two magnets, so it is the reliable test.'))

# M5 易：磁場單位
Q.append(mc(M, 1,
    r'磁場強度（磁感應強度）$B$ 的國際單位是',
    r'The SI unit of magnetic field strength (magnetic flux density) $B$ is',
    'T', ['N', 'A', 'V'], 'A',
    r'磁場強度的單位是特斯拉 (T)。N 是力的單位，A 是電流的單位，V 是電壓的單位。',
    r'The unit of magnetic field strength is the tesla (T). N is the unit of force, A is the unit of current and V is the unit of voltage.'))

# M6 易：地球磁場數量級
Q.append(mc(M, 1,
    r'在地面附近，地球磁場強度的數量級是',
    r'Near the Earth’s surface, the order of magnitude of the Earth’s magnetic field strength is',
    '$10^{-5}$ T', ['$10^{-9}$ T', '$10^{-2}$ T', '1 T'], 'D',
    r'地球磁場強度約為 $5\times10^{-5}$ T，數量級是 $10^{-5}$ T。1 T 是醫院磁力共振掃描器的數量級；$10^{-2}$ T 約為一枚小磁鐵表面附近的磁場。',
    r'The Earth’s field is about $5\times10^{-5}$ T, of order $10^{-5}$ T. 1 T is the order of the field in a hospital MRI scanner; $10^{-2}$ T is about the field near the surface of a small magnet.'))

# M7 易：地理北極附近的磁極
Q.append(mc(M, 1,
    r'指南針的 N 極指向地理北方。由此可知，地理北極附近是',
    r'The N-pole of a compass points to the geographic north. It follows that near the geographic North Pole there is',
    ('一個磁 S 極，地球的磁場線在該處進入地面', 'a magnetic S-pole, where the Earth’s field lines enter the ground'),
    [('一個磁 N 極，地球的磁場線在該處離開地面', 'a magnetic N-pole, where the Earth’s field lines leave the ground'),
     ('一個磁 N 極，地球的磁場線在該處進入地面', 'a magnetic N-pole, where the Earth’s field lines enter the ground'),
     ('一個磁 S 極，地球的磁場線在該處離開地面', 'a magnetic S-pole, where the Earth’s field lines leave the ground')], 'B',
    r'異極相吸，指南針的 N 極被吸向北方，所以地理北極附近是磁 S 極。磁場線進入 S 極，所以在該處進入地面。',
    r'Unlike poles attract. The N-pole of the compass is pulled towards the north, so there is a magnetic S-pole near the geographic North Pole. Field lines enter an S-pole, so they enter the ground there.'))

# M8 易：輕敲卡紙
Q.append(mc(M, 1,
    r'用鐵粉顯示棒磁鐵的磁場圖樣時，撒上鐵粉後要輕敲卡紙。這樣做的目的是',
    r'When iron filings are used to show the magnetic field pattern of a bar magnet, the card is tapped gently after the filings are sprinkled. The purpose is to',
    ('令鐵粉暫時離開卡紙表面，減少摩擦，讓鐵粉沿磁場方向排列', 'make the filings leave the card surface for a moment, reducing friction, so that they can line up along the field'),
    [('令鐵粉被磁化成為更強的磁鐵', 'magnetise the filings into stronger magnets'),
     ('令磁鐵的磁場變得更強', 'make the field of the magnet stronger'),
     ('令鐵粉平均散開在卡紙上', 'spread the filings evenly over the card')], 'A',
    r'鐵粉與卡紙之間的摩擦會阻止鐵粉轉動。輕敲卡紙令鐵粉稍為跳起，鐵粉便可以沿磁場方向排成線。輕敲不會令磁鐵的磁場變強。',
    r'Friction between the filings and the card stops them from turning. Tapping makes the filings jump slightly so that they can line up along the field. Tapping does not make the field of the magnet stronger.'))

# M9 易：鋼與軟鐵
Q.append(mc(M, 1,
    r'製造雪櫃貼內的永久磁鐵時，選用鋼而不選用軟鐵，因為鋼',
    r'Steel rather than soft iron is chosen for the permanent magnet in a fridge magnet because steel',
    ('被磁化後能長期保留磁性', 'keeps its magnetism for a long time after being magnetised'),
    [('比軟鐵更容易被磁化', 'is more easily magnetised than soft iron'),
     ('不是磁性物料，不會吸引其他物件', 'is not a magnetic material, so it does not attract other objects'),
     ('被磁化後磁性很快便會消失', 'loses its magnetism quickly after being magnetised')], 'C',
    r'鋼較難磁化，但被磁化後能長期保留磁性，適合做永久磁鐵。軟鐵容易被磁化，但磁性也容易消失，適合做暫時磁鐵。',
    r'Steel is harder to magnetise, but once magnetised it keeps its magnetism, so it suits permanent magnets. Soft iron is easily magnetised but also loses its magnetism easily, so it suits temporary magnets.'))


# M10 易：兩異極之間的磁場方向
def f_m10(L):
    b = PIC + magnet(-2.0, 0, 2.4, 0.6, ('S', 'N')) + magnet(2.0, 0, 2.4, 0.6, ('S', 'N'))
    b += pt(0, 0, 'P', 'above')
    return b + END


Q.append(mc(M, 1,
    r'兩枚棒磁鐵放在同一直線上，如圖所示。一個小指南針放在兩磁鐵之間的中點 P。忽略地球磁場。指南針的 N 極指向',
    r'Two bar magnets are placed in a straight line as shown. A small compass is placed at P, the mid-point between the magnets. Neglect the Earth’s magnetic field. The N-pole of the compass points',
    ('右方', 'to the right'), [('左方', 'to the left'), ('上方', 'upwards'), ('不指向任何固定方向，因為 P 是中性點', 'in no fixed direction, as P is a neutral point')], 'D',
    r'左邊磁鐵的 N 極面向右邊磁鐵的 S 極，兩磁鐵之間的磁場由 N 極指向 S 極，即向右。異極相對時兩磁鐵之間沒有中性點。',
    r'The N-pole of the left magnet faces the S-pole of the right magnet. The field between them points from the N-pole to the S-pole, i.e. to the right. There is no neutral point between two facing unlike poles.',
    **figs(f_m10)))

# M11 中：被 N 極吸引兩端
Q.append(mc(M, 2,
    r'一名學生把一枚棒磁鐵的 N 極分別靠近一根金屬棒的兩端，發現兩端都被吸引。由此可知，金屬棒',
    r'A student brings the N-pole of a bar magnet near each end of a metal rod in turn and finds that both ends are attracted. It follows that the metal rod',
    ('由磁性物料造成，但未被磁化', 'is made of a magnetic material but is not magnetised'),
    [('是一枚磁鐵，兩端都是 S 極', 'is a magnet with an S-pole at each end'),
     ('是一枚磁鐵，一端是 N 極，另一端是 S 極', 'is a magnet with an N-pole at one end and an S-pole at the other'),
     ('由銅造成', 'is made of copper')], 'A',
    r'若金屬棒是磁鐵，它必有一端是 N 極，會被 N 極排斥。兩端都被吸引，表示它是未被磁化的磁性物料（例如鐵），靠近磁鐵時被感應磁化而受吸引。磁鐵不可能兩端都是 S 極；銅不會被吸引。',
    r'If the rod were a magnet, one end would be an N-pole and would be repelled by the N-pole. Since both ends are attracted, it is an unmagnetised magnetic material (such as iron), which is magnetised by induction and attracted. A magnet cannot have S-poles at both ends; copper is not attracted.'))

# M12 中：磁場線陳述
Q.append(mc(M, 2,
    r'以下哪些有關磁場線的陳述是正確的？\\(1) 每一點只有一個磁場方向，所以磁場線不會相交。\\(2) 磁場線是磁鐵周圍實際存在的線。\\(3) 在磁鐵外面，磁場線由 N 極出發，進入 S 極。',
    r'Which of the following statements about magnetic field lines are correct?\\(1) There is only one field direction at each point, so field lines never cross.\\(2) Field lines are real lines that exist around a magnet.\\(3) Outside a magnet, field lines leave the N-pole and enter the S-pole.',
    st('13'), [st('1'), st('12'), st('123')], 'B',
    r'(1) 正確：若兩條磁場線相交，交點便有兩個磁場方向，這是不可能的。(2) 錯誤：磁場線只是用來表示磁場方向和強弱的假想線。(3) 正確。',
    r'(1) is correct: if two field lines crossed, there would be two field directions at the crossing point, which is impossible. (2) is wrong: field lines are imaginary lines used to show the direction and strength of a field. (3) is correct.'))


# M13 中：四個指南針，哪個畫錯
PL13 = bar_poles(0, 0, 2.4, 1)
POS13 = [(-0.2, 1.25), (2.35, 0.0), (1.85, 1.15), (-2.35, 0.0)]
WRONG13 = 2


def f_m13(L):
    b = PIC + magnet(0, 0, 2.4, 0.6, ('S', 'N'))
    for i, (x, y) in enumerate(POS13):
        a = fdir(PL13, (0, 0), x, y) + (180 if i == WRONG13 else 0)
        b += compass(x, y, a, lab='ABCD'[i], pos='above' if i in (0, 2) else 'below')
    b += r'\path (-3.0,-1.0) (3.0,1.9);'
    return b + END


Q.append(mc(M, 2,
    r'四個小指南針 A、B、C 和 D 放在一枚棒磁鐵附近，如圖所示（黑色一端為 N 極）。忽略地球磁場。哪一個指南針的指向畫錯了？',
    r'Four small compasses A, B, C and D are placed near a bar magnet as shown (the black end is the N-pole). Neglect the Earth’s magnetic field. Which compass is drawn pointing in the wrong direction?',
    'C', ['A', 'B', 'D'], 'C',
    r'在磁鐵外面，磁場線由 N 極出發，繞回 S 極。A 在磁鐵中部上方，磁場與磁鐵平行，由 N 指向 S（向左）；B 在 N 極外的軸線上，磁場背離 N 極（向右）；D 在 S 極外的軸線上，磁場指向 S 極（向右）。C 在 N 極右上方，磁場應指向右上方（背離 N 極），圖中卻指向左下方，所以畫錯了。',
    r'Outside the magnet, field lines leave the N-pole and curve round to the S-pole. A is above the middle, where the field is parallel to the magnet and points from N to S (to the left); B is on the axis beyond the N-pole, where the field points away from N (to the right); D is on the axis beyond the S-pole, where the field points towards S (to the right). C is above and to the right of the N-pole, where the field should point up to the right (away from N), but it is drawn pointing down to the left, so it is wrong.',
    **figs(f_m13)))


# M14 中：由磁場圖樣判斷相對的磁極
def f_m14(L):
    pl = bar_poles(-2.0, 0, 2.4, -1) + bar_poles(2.0, 0, 2.4, 1)
    box = (-4.2, -1.9, 4.2, 1.9)
    b = PIC + flines(pl, (0, 0), auto_seeds(pl, 12, skipS=(), skipN=()), box, [mrect(-2, 0, 2.4, 0.6), mrect(2, 0, 2.4, 0.6)])
    b += magnet(-2, 0, 2.4, 0.6, ('', '')) + magnet(2, 0, 2.4, 0.6, ('', ''))
    b += r'\node[fill=white,inner sep=1pt] at (-1.15,0) {P}; \node[fill=white,inner sep=1pt] at (1.15,0) {Q};'
    nx, ny = neutral(pl, (0, 0), 0.05, 0.02)
    b += r'\fill (%.3f,%.3f) circle (1.7pt); \node[right,fill=white,inner sep=1pt] at (%.3f,%.3f) {X};' % (nx, ny, nx + 0.1, ny - 0.18)
    return b + END


Q.append(mc(M, 2,
    r'兩枚棒磁鐵放在同一直線上，P 和 Q 是兩枚磁鐵互相面對的兩端。下圖顯示它們周圍的磁場線，X 是中性點。P 和 Q 是甚麼磁極？',
    r'Two bar magnets are placed in a straight line. P and Q are the ends of the magnets facing each other. The figure shows the field lines around them; X is a neutral point. What are the poles at P and Q?',
    ('P：S 極；Q：S 極', 'P: S-pole; Q: S-pole'),
    [('P：N 極；Q：N 極', 'P: N-pole; Q: N-pole'), ('P：N 極；Q：S 極', 'P: N-pole; Q: S-pole'), ('P：S 極；Q：N 極', 'P: S-pole; Q: N-pole')], 'D',
    r'P 與 Q 之間有中性點，而且磁場線互相「推開」，表示 P 和 Q 是同極。圖中 P、Q 附近的磁場線箭咀指向 P 和 Q，磁場線進入的是 S 極，所以兩者都是 S 極。選「N 極；N 極」的同學看錯了箭咀方向；異極相對時兩極之間不會有中性點。',
    r'There is a neutral point between P and Q and the field lines ‘push apart’, so P and Q are like poles. The arrows on the field lines near P and Q point into P and Q; field lines enter S-poles, so both are S-poles. Choosing ‘N; N’ misreads the arrows; facing unlike poles have no neutral point between them.',
    **figs(f_m14)))


# M15 中：豎立磁鐵旁桌面上的指南針
def f_m15(L):
    b = PIC + r'\fill[gray!25] (-2.2,-0.25) rectangle (2.6,0); \draw[thick] (-2.2,0) -- (2.6,0);'
    b += magnet(0, 1.2, 2.4, 0.6, ('S', 'N'), vert=True)
    b += pt(1.6, 0.06, 'P', 'above')
    b += r'\node[below,inner sep=3pt] at (1.9,-0.25) {%s};' % ('桌面' if L == 'zh' else 'table top')
    return b + END


Q.append(mc(M, 2,
    r'一枚棒磁鐵豎立在水平桌面上，S 極在下，N 極在上（側視圖如下）。一個小指南針平放在桌面上的 P 點，P 在磁鐵的東面。忽略地球磁場。指南針的 N 極指向',
    r'A bar magnet stands upright on a horizontal table with its S-pole at the bottom and N-pole at the top (side view below). A small compass lies flat on the table at P, which is to the east of the magnet. Neglect the Earth’s magnetic field. The N-pole of the compass points',
    ('西方（指向磁鐵）', 'west (towards the magnet)'),
    [('東方（背離磁鐵）', 'east (away from the magnet)'), ('北方', 'north'), ('南方', 'south')], 'D',
    r'P 在桌面上，非常接近磁鐵下端的 S 極，那裏的磁場線進入 S 極，所以水平方向的磁場指向磁鐵，即西方。若以為磁鐵頂部是 N 極，磁場便向外，會誤選「東方」。',
    r'P is on the table, very close to the S-pole at the lower end of the magnet. Field lines there enter the S-pole, so the horizontal field points towards the magnet, i.e. west. Thinking only of the N-pole at the top would give ‘east’ wrongly.',
    **figs(f_m15)))

# M16 中：南半球的磁傾針
Q.append(mc(M, 2,
    r'在南半球的澳洲，一枚可以在豎直的南北平面內自由轉動的磁針靜止時，它的 N 極指向',
    r'In Australia in the southern hemisphere, a magnetic needle free to turn in a vertical north–south plane comes to rest. Its N-pole points',
    ('北方，並向上傾斜', 'north and tilted upwards'),
    [('北方，並向下傾斜', 'north and tilted downwards'), ('南方，並向上傾斜', 'south and tilted upwards'), ('南方，並向下傾斜', 'south and tilted downwards')], 'A',
    r'地球的磁場線由南半球的地面出來，向北伸展，再在北半球進入地面。所以在南半球，磁場指向北方並向上傾斜，磁針的 N 極沿磁場方向。「向下傾斜」是北半球（例如香港）的情況。',
    r'The Earth’s field lines come out of the ground in the southern hemisphere, run northwards and enter the ground in the northern hemisphere. So in the southern hemisphere the field points north and upwards, and the N-pole of the needle lies along it. ‘Tilted downwards’ is the situation in the northern hemisphere (e.g. Hong Kong).'))

# M17 中：地磁極附近水平指南針
Q.append(mc(M, 2,
    r'在地球的磁極附近，一個普通的水平指南針不能可靠地指示方向。主要原因是',
    r'Near one of the Earth’s magnetic poles, an ordinary horizontal compass cannot show directions reliably. The main reason is that',
    ('那裏的地球磁場差不多是豎直的，水平分量很小', 'the Earth’s field there is almost vertical, so its horizontal component is very small'),
    [('那裏沒有地球磁場', 'there is no Earth’s magnetic field there'),
     ('那裏的磁場太強，把指南針的磁針吸住', 'the field there is so strong that it holds the needle'),
     ('那裏的磁場線互相相交', 'the field lines cross each other there')], 'B',
    r'磁極附近的磁場線差不多豎直地進入或離開地面，地球磁場其實不弱，只是水平分量很小，水平指南針所受的轉動作用很弱，所以不可靠。磁場線不會相交。',
    r'Near a magnetic pole the field lines enter or leave the ground almost vertically. The field itself is not weak, but its horizontal component is very small, so a horizontal compass is turned only weakly and is unreliable. Field lines never cross.'))

# M18 中：感應磁化的鐵釘
Q.append(mc(M, 2,
    r'一根軟鐵釘 X 的上端被吸附在一枚豎直棒磁鐵的 N 極下面，另一根軟鐵釘 Y 吸附在 X 的下端。以下哪些陳述是正確的？\\(1) X 的上端是 S 極。\\(2) X 的下端是 S 極。\\(3) 移走棒磁鐵後，Y 會跌下來。',
    r'The upper end of a soft-iron nail X is held below the N-pole of a vertical bar magnet, and another soft-iron nail Y hangs from the lower end of X. Which of the following statements are correct?\\(1) The upper end of X is an S-pole.\\(2) The lower end of X is an S-pole.\\(3) Y falls off when the bar magnet is removed.',
    st('13'), [st('1'), st('2'), st('23')], 'C',
    r'X 被感應磁化：靠近 N 極的上端是 S 極（異極相吸），下端是 N 極，所以 (2) 錯誤。X 的下端 (N) 再把 Y 感應磁化而吸住 Y。軟鐵的磁性在移走磁鐵後幾乎全部消失，所以 Y 會跌下，(3) 正確。',
    r'X is magnetised by induction: its upper end near the N-pole becomes an S-pole (unlike poles attract) and its lower end becomes an N-pole, so (2) is wrong. The lower end of X (N) magnetises Y by induction and holds it. Soft iron loses almost all its magnetism when the magnet is removed, so Y falls off and (3) is correct.'))


# M19 中：磁場最強的點
PL19 = bar_poles(0, 0, 2.4, 1)
PTS19 = {'P': (2.9, 1.7), 'Q': (0.0, 1.75), 'R': (1.55, 0.35), 'T': (-2.9, -1.6)}


def f_m19(L):
    box = (-3.4, -2.1, 3.4, 2.1)
    b = PIC + flines(PL19, (0, 0), auto_seeds(PL19, 14), box, [mrect(0, 0, 2.4, 0.6)])
    b += magnet(0, 0, 2.4, 0.6, ('S', 'N'))
    for k, (x, y) in PTS19.items():
        b += pt(x, y, k, 'above right' if k != 'T' else 'below right', bg=True)
    return b + END


_mag19 = {k: math.hypot(*bfield(PL19, (0, 0), x, y)) for k, (x, y) in PTS19.items()}
assert max(_mag19, key=_mag19.get) == 'R'
Q.append(mc(M, 2,
    r'下圖顯示一枚棒磁鐵周圍的磁場線。在 P、Q、R 和 T 中，哪一點的磁場最強？',
    r'The figure shows the field lines around a bar magnet. At which of the points P, Q, R and T is the magnetic field the strongest?',
    'R', ['P', 'Q', 'T'], 'C',
    r'磁場線愈密，磁場愈強。R 非常接近 N 極，磁場線最密，所以磁場最強。P、Q 和 T 離磁極較遠，磁場線較疏。',
    r'The closer the field lines, the stronger the field. R is very close to the N-pole where the lines are most crowded, so the field there is the strongest. P, Q and T are farther from the poles, where the lines are more spread out.',
    **figs(f_m19)))

# M20 中：在磁場中受力的物件
Q.append(mc(M, 2,
    r'以下哪些物件放在一枚棒磁鐵附近時會受到磁力？\\(1) 一根未被磁化的鐵釘\\(2) 一個小指南針\\(3) 一枝靜止的、帶正電荷的膠棒',
    r'Which of the following objects experience a magnetic force when placed near a bar magnet?\\(1) an unmagnetised iron nail\\(2) a small compass\\(3) a stationary positively charged plastic rod',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'磁場是磁性物料（例如鐵釘）和磁鐵（例如指南針的磁針）會受到磁力的區域。靜止的電荷在磁場中不受磁力，膠棒也不是磁性物料，所以 (3) 不正確。',
    r'A magnetic field is a region in which magnetic materials (e.g. an iron nail) and magnets (e.g. the needle of a compass) experience a magnetic force. A stationary charge experiences no magnetic force, and the plastic rod is not a magnetic material, so (3) is incorrect.'))

# M21 中：磁鐵與地球磁場同一直線（反向）
Bm, Be = 2.4e-5, 3.8e-5
Q.append(mc(M, 2,
    F(r'在水平桌面上的 P 點，一枚棒磁鐵所產生的磁場是 @a@，指向南方；地球磁場的水平分量是 @b@，指向北方。P 點的合磁場（水平）是',
      a=TT(Bm, 2), b=TT(Be, 2)),
    F(r'At point P on a horizontal table, the field due to a bar magnet is @a@ pointing south, and the horizontal component of the Earth’s field is @b@ pointing north. The resultant (horizontal) field at P is',
      a=TT(Bm, 2), b=TT(Be, 2)),
    (TT(Be - Bm, 2) + '，指向北方', TT(Be - Bm, 2) + ' north'),
    [(TT(Be - Bm, 2) + '，指向南方', TT(Be - Bm, 2) + ' south'),
     (TT(Be + Bm, 2) + '，指向北方', TT(Be + Bm, 2) + ' north'),
     (TT(math.hypot(Be, Bm), 2) + '，指向北方', TT(math.hypot(Be, Bm), 2) + ' north')], 'A',
    F(r'兩個磁場方向相反，合磁場 $=@b@-@a@=@c@$ T，方向與較大的地球磁場相同，即北方。把兩者相加是誤以為方向相同；用畢氏定理是誤以為兩者互相垂直。', a=sci(Bm, 2), b=sci(Be, 2), c=sci(Be - Bm, 2)),
    F(r'The two fields are opposite, so the resultant $=@b@-@a@=@c@$ T, in the direction of the larger Earth’s field, i.e. north. Adding them assumes the same direction; Pythagoras’ theorem assumes they are perpendicular.', a=sci(Bm, 2), b=sci(Be, 2), c=sci(Be - Bm, 2))))

# M22 中：由總磁場及磁傾角求豎直分量
Bt, dip = 4.6e-5, 34
Bv = Bt * math.sin(math.radians(dip))
Bh = Bt * math.cos(math.radians(dip))
Q.append(mc(M, 2,
    F(r'在某地，地球磁場強度是 @B@，方向與水平成 @d@ 角並向下傾斜。地球磁場的豎直分量是', B=TT(Bt, 2), d=ang(dip, 2)),
    F(r'At a certain place the Earth’s magnetic field is @B@, directed at @d@ below the horizontal. The vertical component of the Earth’s field is', B=TT(Bt, 2), d=ang(dip, 2)),
    TT(Bv), [TT(Bh), TT(Bt * math.tan(math.radians(dip))), TT(Bt / math.sin(math.radians(dip)))], 'B',
    F(r'豎直分量 $=B\sin34^\circ=@B@\times\sin34^\circ=@v@$ T。$B\cos34^\circ$ 是水平分量；用 $\tan$ 或除以 $\sin$ 都是分解向量時的錯誤。', B=sci(Bt, 2), v=sci(Bv)),
    F(r'Vertical component $=B\sin34^\circ=@B@\times\sin34^\circ=@v@$ T. $B\cos34^\circ$ is the horizontal component; using $\tan$ or dividing by $\sin$ are errors in resolving the vector.', B=sci(Bt, 2), v=sci(Bv))))

# M23 中：指南針偏轉角
Bm, Be = 2.0e-5, 3.8e-5
th = math.degrees(math.atan(Bm / Be))
Q.append(mc(M, 2,
    F(r'在 P 點，一枚棒磁鐵所產生的磁場是 @a@，指向東方；地球磁場的水平分量是 @b@，指向北方。放在 P 點的指南針的 N 極指向', a=TT(Bm, 2), b=TT(Be, 2)),
    F(r'At point P, the field due to a bar magnet is @a@ pointing east, and the horizontal component of the Earth’s field is @b@ pointing north. The N-pole of a compass placed at P points', a=TT(Bm, 2), b=TT(Be, 2)),
    ('北偏東 ' + ang(th), ang(th) + ' east of north'),
    [('北偏東 ' + ang(90 - th), ang(90 - th) + ' east of north'),
     ('北偏東 ' + ang(math.degrees(math.asin(Bm / Be))), ang(math.degrees(math.asin(Bm / Be))) + ' east of north'),
     ('北偏西 ' + ang(th), ang(th) + ' west of north')], 'A',
    F(r'兩個磁場互相垂直，合磁場與北方的夾角 $\theta$ 滿足 $\tan\theta=\dfrac{@a@}{@b@}$，$\theta=@t@^\circ$，偏向東方。@c@ 是把 $\tan$ 的分子分母倒轉（即與東方的夾角）；用 $\sin$ 是誤把地球磁場當作斜邊；「北偏西」方向錯誤。',
      a=sci(Bm, 2), b=sci(Be, 2), t=sf(th), c=ang(90 - th)),
    F(r'The two fields are perpendicular. The angle $\theta$ between the resultant and north satisfies $\tan\theta=\dfrac{@a@}{@b@}$, so $\theta=@t@^\circ$ towards the east. @c@ inverts the ratio (it is the angle from east); using $\sin$ wrongly takes the Earth’s field as the hypotenuse; ‘west of north’ has the wrong direction.',
      a=sci(Bm, 2), b=sci(Be, 2), t=sf(th), c=ang(90 - th))))

# M24 中：描跡法步驟
Q.append(mc(M, 2,
    r'一名學生用小指南針描繪棒磁鐵的磁場線。以下哪些步驟是正確的？\\(1) 把指南針放在磁鐵的一極附近，在磁針兩端各點一點。\\(2) 移動指南針，使磁針的 S 端對準剛才 N 端的一點，再在 N 端點下一點；重複這步驟。\\(3) 把各點連成平滑曲線，並加上由 S 極指向 N 極的箭咀。',
    r'A student uses a small compass to plot the field lines of a bar magnet. Which of the following steps are correct?\\(1) Place the compass near one pole of the magnet and mark a dot at each end of the needle.\\(2) Move the compass so that the S-end of the needle is over the dot just made at the N-end, then mark a dot at the N-end; repeat.\\(3) Join the dots with a smooth curve and add arrows pointing from the S-pole to the N-pole.',
    st('12'), [st('2'), st('13'), st('123')], 'B',
    r'(1) 和 (2) 是描跡法的正確步驟。在磁鐵外面，磁場線由 N 極指向 S 極，所以箭咀應由 N 極指向 S 極，(3) 錯誤。',
    r'(1) and (2) are correct steps of the plotting method. Outside the magnet the field lines go from the N-pole to the S-pole, so the arrows should point from N to S; (3) is wrong.'))


# M25 中：S 極相對的磁場圖樣（四圖選一）
def _panel(dx, dy, kind, letter):
    """kind: 'ok' 同極（正確）、'rev' 同極但箭咀反、'link' 異極式連線、'linkr' 異極式連線（反向）。"""
    w, h, c = 1.6, 0.42, 1.25
    if kind in ('ok', 'rev'):
        pl = bar_poles(-c, 0, w, -1) + bar_poles(c, 0, w, 1)
    else:
        pl = bar_poles(-c, 0, w, -1) + bar_poles(c, 0, w, -1)
    box = (-2.3, -1.25, 2.3, 1.25)
    t = r'\begin{scope}[shift={(%.2f,%.2f)}]' % (dx, dy)
    t += flines(pl, (0, 0), auto_seeds(pl, 10), box, [mrect(-c, 0, w, h), mrect(c, 0, w, h)], rev=kind in ('rev', 'linkr'), amin=0.4, lw='thin')
    t += r'\draw (%.2f,%.2f) rectangle (%.2f,%.2f);' % box
    t += magnet(-c, 0, w, h, ('N', 'S'), fs=r'\scriptsize') + magnet(c, 0, w, h, ('S', 'N'), fs=r'\scriptsize')
    t += r'\node[below,font=\bfseries] at (0,-1.3) {%s};' % letter
    return t + r'\end{scope}'


ORDER25 = ['link', 'rev', 'ok', 'linkr']


def f_m25(L):
    b = PIC
    for i, k in enumerate(ORDER25):
        b += _panel((i % 2) * 5.0, -(i // 2) * 3.2, k, 'ABCD'[i])
    return b + END


Q.append(mc(M, 2,
    r'兩枚相同的棒磁鐵放在同一直線上，S 極互相面對。下列哪一幅圖正確顯示它們周圍的磁場線？忽略地球磁場。',
    r'Two identical bar magnets are placed in a straight line with their S-poles facing each other. Which figure correctly shows the field lines around them? Neglect the Earth’s magnetic field.',
    'C', ['A', 'B', 'D'], 'C',
    r'同極相對時，兩極之間的磁場線互相「推開」，中間有中性點；磁場線由外端的 N 極出發，進入相對的 S 極，所以箭咀指向 S 極。A 和 D 的磁場線由一個 S 極連到另一個 S 極，是異極相對的圖樣（A 與 D 只是箭咀方向相反，兩者的圖樣都錯）；B 的圖樣正確，但箭咀方向倒轉了（由 S 極出發）。',
    r'With like poles facing, the field lines between them ‘push apart’ and there is a neutral point in the middle; the lines leave the outer N-poles and enter the facing S-poles, so the arrows point into the S-poles. A and D join one S-pole to the other, which is the pattern for unlike poles (A and D differ only in the arrow directions; both patterns are wrong); B has the right pattern but the arrows reversed (leaving the S-poles).',
    optfig=True, **figs(f_m25)))

# M26 中：中性點陳述
Q.append(mc(M, 2,
    r'以下哪些有關中性點的陳述是正確的？\\(1) 中性點的合磁場為零。\\(2) 放在中性點的小指南針不會指向任何特定方向。\\(3) 一枚棒磁鐵的磁場與地球磁場也可以形成中性點。',
    r'Which of the following statements about neutral points are correct?\\(1) The resultant magnetic field at a neutral point is zero.\\(2) A small compass placed at a neutral point does not point in any particular direction.\\(3) A neutral point can be formed by the field of a bar magnet and the Earth’s field.',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'中性點是兩個（或以上）磁場互相抵消、合磁場為零的位置，所以指南針不受轉動作用，不會指向特定方向。只要棒磁鐵的磁場在某處與地球磁場大小相等、方向相反，便會形成中性點。三項都正確。',
    r'A neutral point is where two (or more) fields cancel so that the resultant is zero; a compass there is not turned and points in no particular direction. Wherever the field of a bar magnet is equal and opposite to the Earth’s field, a neutral point is formed. All three are correct.'))


# M27 中：浮起的環形磁鐵
def f_m27(L):
    b = PIC + r'\fill[gray!25] (-1.6,-0.25) rectangle (1.6,0); \draw[thick] (-1.6,0) -- (1.6,0);'
    b += r'\draw[thick] (-0.08,0) rectangle (0.08,4.0);'
    for y, lab in ((0.0, 'Z'), (1.15, 'Y'), (2.85, 'X')):
        b += r'\draw[thick,fill=white] (-0.85,%.2f) rectangle (-0.12,%.2f) (0.12,%.2f) rectangle (0.85,%.2f);' % (y, y + 0.35, y, y + 0.35)
        b += r'\node[right] at (0.95,%.2f) {%s};' % (y + 0.18, lab)
    return b + END


Q.append(mc(M, 2,
    r'三個相同的環形磁鐵 X、Y 和 Z 套在一枝豎直的木棒上，Z 放在底座上，X 和 Y 浮在空中並保持靜止，如圖所示。以下哪些陳述是正確的？\\(1) 每兩個相鄰的磁鐵互相面對的兩面是同極。\\(2) Y 與 Z 的距離比 X 與 Y 的距離小。\\(3) Z 對 Y 的向上磁力等於 Y 的重量。',
    r'Three identical ring magnets X, Y and Z are placed on a vertical wooden rod. Z rests on the base while X and Y float at rest, as shown. Which of the following statements are correct?\\(1) The facing surfaces of every two neighbouring magnets are like poles.\\(2) The distance between Y and Z is smaller than that between X and Y.\\(3) The upward magnetic force on Y due to Z equals the weight of Y.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'磁鐵浮起，表示相鄰磁鐵互相排斥，相對的面是同極，(1) 正確。Z 對 Y 的向上磁力要支持 Y 的重量，同時抵銷 X 對 Y 的向下磁力，所以大於 Y 的重量，(3) 錯誤；這個力較大，所以 Y 與 Z 要較接近，(2) 正確。',
    r'The magnets float, so neighbouring magnets repel and their facing surfaces are like poles: (1) is correct. The upward force on Y due to Z must support the weight of Y and also balance the downward force on Y due to X, so it is greater than the weight of Y: (3) is wrong. This larger force needs a smaller separation, so (2) is correct.',
    **figs(f_m27)))

# H1 難：N 極指向南時的中性點
Q.append(mc(M, 3,
    r'一枚棒磁鐵平放在水平桌面上，它的 N 極指向南方。地球磁場的水平分量指向北方。在桌面上，中性點位於',
    r'A bar magnet lies on a horizontal table with its N-pole pointing south. The horizontal component of the Earth’s field points north. On the table, the neutral points are located',
    ('磁鐵軸線上，在磁鐵的北面和南面', 'on the axis of the magnet, to the north and to the south of it'),
    [('在磁鐵的東面和西面', 'to the east and to the west of the magnet'),
     ('只在磁鐵的北面', 'only to the north of the magnet'),
     ('桌面上不會有中性點', 'nowhere on the table')], 'A',
    r'在磁鐵軸線上的兩端外面，磁鐵的磁場都沿 S 極到 N 極的方向（N 極外背離 N 極、S 極外指向 S 極），即指向南方，與地球磁場相反，所以中性點在磁鐵的北面和南面。在磁鐵的東面和西面，磁鐵的磁場由 N 極指向 S 極，即指向北方，與地球磁場同向，不能抵消。',
    r'On the axis beyond each end, the magnet’s field points in the S-to-N direction (away from the N-pole beyond N, towards the S-pole beyond S), i.e. south, opposite to the Earth’s field. So the neutral points lie to the north and south of the magnet. To the east and west, the magnet’s field runs from N to S, i.e. northwards, in the same direction as the Earth’s field, so they cannot cancel.'))

# H2 難：強弱不同的兩磁鐵 N 極相對
Q.append(mc(M, 3,
    r'兩枚棒磁鐵 X 和 Y 放在同一直線上，N 極互相面對。X 比 Y 強得多。忽略地球磁場。兩枚磁鐵之間的中性點位於',
    r'Two bar magnets X and Y are placed in a straight line with their N-poles facing each other. X is much stronger than Y. Neglect the Earth’s magnetic field. The neutral point between the two magnets is located',
    ('較接近 Y', 'closer to Y'),
    [('在兩磁鐵之間的中點', 'at the mid-point between the magnets'), ('較接近 X', 'closer to X'), ('兩磁鐵之間不會有中性點', 'nowhere, as there is no neutral point between them')], 'D',
    r'兩個 N 極的磁場在兩者之間方向相反。磁場隨距離增加而減弱，X 較強，所以要離 X 較遠、離 Y 較近，兩者的磁場才會相等，因此中性點較接近較弱的 Y。只有兩磁鐵相同時中性點才在中點。',
    r'Between the two N-poles their fields are opposite. A field weakens with distance and X is stronger, so the two fields are equal only at a point farther from X and closer to Y. The neutral point is therefore closer to the weaker magnet Y. It is at the mid-point only if the magnets are identical.'))

# H3 難：表格數據找中性點
d0, B0 = 6.0, 165e-6
DS = [6, 8, 10, 12, 14]
BS = [B0 * (d0 / d) ** 3 for d in DS]
Be = 3.8e-5
dn = d0 * (B0 / Be) ** (1 / 3)
assert 8 < dn < 10
TBL_H3 = [[('與磁鐵中心的距離 / cm', 'Distance from centre / cm')] + [str(d) for d in DS],
          [(r'$B$ / $\mu$T', r'$B$ / $\mu$T')] + [sf(b * 1e6, 2) if b * 1e6 < 100 else sf(b * 1e6, 3) for b in BS]]
Q.append(mc(M, 3,
    F(r'一枚棒磁鐵平放在水平桌面上，N 極指向北方。下表列出在磁鐵東面各點由磁鐵所產生的磁場 $B$（方向指向南方）。地球磁場的水平分量是 @b@，指向北方。中性點與磁鐵中心的距離約為', b=TT(Be, 2)),
    F(r'A bar magnet lies on a horizontal table with its N-pole pointing north. The table lists the field $B$ produced by the magnet (pointing south) at points to the east of the magnet. The horizontal component of the Earth’s field is @b@, pointing north. The distance of the neutral point from the centre of the magnet is about', b=TT(Be, 2)),
    ('介乎 8 cm 與 10 cm 之間', 'between 8 cm and 10 cm'),
    [('介乎 6 cm 與 8 cm 之間', 'between 6 cm and 8 cm'), ('介乎 10 cm 與 12 cm 之間', 'between 10 cm and 12 cm'), ('大於 14 cm', 'more than 14 cm')], 'B',
    F(r'中性點處磁鐵的磁場與地球磁場大小相等：$B=38$ $\mu$T。由表中可見，8 cm 處 $B=@a@$ $\mu$T，10 cm 處 $B=@c@$ $\mu$T，38 $\mu$T 介乎兩者之間，所以中性點離磁鐵中心 8 cm 至 10 cm。在磁鐵東面，磁鐵的磁場指向南方，與地球磁場相反，所以這裏確實有中性點。', a=sf(BS[1] * 1e6, 2), c=sf(BS[2] * 1e6, 2)),
    F(r'At the neutral point the magnet’s field equals the Earth’s field in magnitude: $B=38$ $\mu$T. From the table, $B=@a@$ $\mu$T at 8 cm and $B=@c@$ $\mu$T at 10 cm; 38 $\mu$T lies between them, so the neutral point is 8 cm to 10 cm from the centre. East of the magnet its field points south, opposite to the Earth’s field, so a neutral point does exist here.', a=sf(BS[1] * 1e6, 2), c=sf(BS[2] * 1e6, 2)),
    **figs(tbl, TBL_H3, [4.3, 1.1, 1.1, 1.1, 1.1, 1.1])))

# H4 難：豎直鐵柱被地球磁場磁化
Q.append(mc(M, 3,
    r'在香港，地球磁場指向北方並向下傾斜。一條豎立了多年的鐵燈柱被地球磁場輕微磁化。燈柱的下端是',
    r'In Hong Kong the Earth’s field points north and downwards. An iron lamp post that has stood upright for many years becomes slightly magnetised by the Earth’s field. The lower end of the lamp post is',
    ('N 極，上端是 S 極', 'an N-pole, with an S-pole at the upper end'),
    [('S 極，上端是 N 極', 'an S-pole, with an N-pole at the upper end'),
     ('N 極，上端也是 N 極', 'an N-pole, and the upper end is also an N-pole'),
     ('沒有磁極，因為地球磁場的方向不是豎直的', 'not a pole, because the Earth’s field is not vertical')], 'C',
    r'地球磁場的豎直分量向下，沿燈柱由上而下穿過鐵柱。被磁化的鐵柱內磁場由 S 極指向 N 極，所以下端是 N 極、上端是 S 極（就像一個磁針沿磁場方向，N 極在下）。只要磁場有沿燈柱的分量，燈柱便會被磁化。',
    r'The vertical component of the Earth’s field points downwards, passing down through the post. Inside a magnetised bar the field runs from its S-pole to its N-pole, so the lower end is an N-pole and the upper end an S-pole (like a needle lying along the field with its N-pole down). As long as the field has a component along the post, the post is magnetised.'))

# H5 難：由偏轉角求磁鐵的磁場
Be, th = 3.7e-5, 35
Bm = Be * math.tan(math.radians(th))
Q.append(mc(M, 3,
    F(r'一個指南針原本指向北方。一枚棒磁鐵放在附近後，指南針的 N 極轉到北偏東 @t@。磁鐵在指南針處所產生的磁場指向東方。地球磁場的水平分量是 @b@。磁鐵在指南針處所產生的磁場是', t=ang(th, 2), b=TT(Be, 2)),
    F(r'A compass originally points north. When a bar magnet is placed nearby, the N-pole of the compass turns to @t@ east of north. The field due to the magnet at the compass points east. The horizontal component of the Earth’s field is @b@. The field due to the magnet at the compass is', t=ang(th, 2), b=TT(Be, 2)),
    TT(Bm), [TT(Be * math.sin(math.radians(th))), TT(Be / math.cos(math.radians(th))), TT(Be / math.tan(math.radians(th)))], 'C',
    F(r'合磁場沿指南針方向。兩個分量互相垂直：$\tan35^\circ=\dfrac{B_m}{B_E}$，$B_m=@b@\times\tan35^\circ=@m@$ T。用 $\sin$ 或除以 $\cos$ 是誤把地球磁場或磁鐵磁場當作斜邊；除以 $\tan$ 是比例倒轉。', b=sci(Be, 2), m=sci(Bm)),
    F(r'The resultant field lies along the compass. The two components are perpendicular: $\tan35^\circ=\dfrac{B_m}{B_E}$, so $B_m=@b@\times\tan35^\circ=@m@$ T. Using $\sin$ or dividing by $\cos$ wrongly treats a component as the hypotenuse; dividing by $\tan$ inverts the ratio.', b=sci(Be, 2), m=sci(Bm))))


# H6 難：由中性點位置推斷磁極（無箭咀）
PL_H6 = bar_poles(0, 0, 1.6, 1, vert=True)
UNI_H6 = (0, 0.12)


def f_h6(L):
    nx, ny = neutral(PL_H6, UNI_H6, 2.0, 0)
    sd = auto_seeds(PL_H6, 12) + [(x, -2.4, 1) for x in [-3.1, -2.75, 2.75, 3.1]] + nseeds(nx, ny) + nseeds(-nx, ny)
    b = PIC + flines(PL_H6, UNI_H6, sd, (-3.2, -2.4, 3.2, 2.4), [mrect(0, 0, 1.6, 0.45, True)], arrows=False)
    b += magnet(0, 0, 1.6, 0.45, ('', ''), vert=True)
    b += r'\node[fill=white,inner sep=1pt] at (0,0.42) {P}; \node[fill=white,inner sep=1pt] at (0,-0.42) {Q};'
    b += pt(nx, ny, 'X', 'right', bg=True) + pt(-nx, ny, 'Y', 'left', bg=True) + north(L, 3.7, 0.9)
    return b + END


Q.append(mc(M, 3,
    r'一枚棒磁鐵平放在水平桌面上，P 端指向北方。下圖顯示磁鐵的磁場與地球磁場（水平分量指向北方）合成後的磁場線（沒有畫上箭咀），X 和 Y 是中性點，分別在磁鐵的東面和西面。以下哪一項是正確的？',
    r'A bar magnet lies on a horizontal table with end P pointing north. The figure shows the field lines (arrows not drawn) of the combined field of the magnet and the Earth (horizontal component pointing north). X and Y are neutral points to the east and the west of the magnet. Which of the following is correct?',
    ('P 是 N 極', 'P is the N-pole.'),
    [('Q 是 N 極', 'Q is the N-pole.'), ('P 和 Q 都是 N 極', 'P and Q are both N-poles.'), ('沒有箭咀，不能判斷哪一端是 N 極', 'Without arrows it is impossible to tell which end is the N-pole.')], 'B',
    r'在中性點，磁鐵的磁場必須指向南方，以抵消指向北方的地球磁場。在磁鐵東面和西面（磁鐵中部兩旁），磁鐵的磁場由 N 極指向 S 極，所以磁鐵的磁場由北指向南，表示北面的 P 端是 N 極。若 Q 是 N 極，中性點便會出現在磁鐵的北面和南面。',
    r'At a neutral point the magnet’s field must point south to cancel the Earth’s field, which points north. To the east and west of the magnet (beside its middle), the magnet’s field runs from its N-pole to its S-pole, so here it runs from north to south, meaning the northern end P is the N-pole. If Q were the N-pole, the neutral points would be to the north and south of the magnet.',
    **figs(f_h6)))

# =====================================================================
# MC：長直導線的磁場（17 題：易 5、中 8、難 4）
# =====================================================================

# WE1 易：鐵粉圖樣
Q.append(mc(W, 1,
    r'一條豎直的長直導線垂直穿過一張水平卡紙，導線載有穩定電流。在卡紙上撒上鐵粉並輕敲卡紙後，鐵粉形成的圖樣是',
    r'A vertical long straight wire passes perpendicularly through a horizontal card and carries a steady current. Iron filings are sprinkled on the card and the card is tapped. The pattern formed by the filings is',
    ('以導線為中心的同心圓，離導線愈遠，圓與圓之間的距離愈大', 'concentric circles centred on the wire, spaced farther apart farther from the wire'),
    [('以導線為中心的同心圓，圓與圓之間的距離相等', 'concentric circles centred on the wire, equally spaced'),
     ('由導線向外伸出的直線', 'straight lines radiating out from the wire'),
     ('互相平行的直線', 'parallel straight lines')], 'C',
    r'長直導線的磁場線是以導線為中心的同心圓。離導線愈遠，磁場愈弱，磁場線愈疏，所以圓與圓之間的距離愈大。',
    r'The field lines of a long straight wire are concentric circles centred on the wire. The field becomes weaker farther from the wire, so the lines are more spread out and the circles are spaced farther apart.'))


# WE2 易：⊗ 的意義及磁場線方向
def f_we2(L):
    b = PIC + r'\draw[semithick] (0,0) circle (0.6) (0,0) circle (1.05) (0,0) circle (1.6);' + into(0, 0, 0.2)
    return b + END


Q.append(mc(W, 1,
    r'圖中顯示一條垂直於紙面的長直導線的截面及其周圍的磁場線（沒有畫上箭咀）。導線中電流的方向和磁場線的方向（以讀者所見）是',
    r'The figure shows the cross-section of a long straight wire perpendicular to the paper and the field lines around it (arrows not drawn). The direction of the current in the wire and the direction of the field lines (as seen by the reader) are',
    ('流入紙面；順時針方向', 'into the paper; clockwise'),
    [('流入紙面；逆時針方向', 'into the paper; anticlockwise'), ('流出紙面；順時針方向', 'out of the paper; clockwise'), ('流出紙面；逆時針方向', 'out of the paper; anticlockwise')], 'A',
    r'圓圈內有交叉的符號好像離去的箭咀的尾部，表示電流流入紙面。用右手握着導線，拇指指向紙內，其餘四指彎曲的方向是順時針方向。',
    r'A circle with a cross looks like the tail of an arrow moving away, so the current flows into the paper. Grip the wire with the right hand, thumb pointing into the paper: the fingers curl clockwise.',
    **figs(f_we2)))

# WE3 易：右手握拳定則
Q.append(mc(W, 1,
    r'以下哪些有關右手握拳定則（應用於長直導線）的陳述是正確的？\\(1) 用右手握着導線，拇指指向電流的方向。\\(2) 其餘四指彎曲的方向表示磁場線的方向。\\(3) 若電流反向，磁場的方向也反向，但磁場線的形狀不變。',
    r'Which of the following statements about the right-hand grip rule (for a long straight wire) are correct?\\(1) Grip the wire with the right hand with the thumb pointing in the direction of the current.\\(2) The curled fingers give the direction of the field lines.\\(3) If the current is reversed, the field direction is reversed but the shape of the field lines is unchanged.',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'(1) 和 (2) 是右手握拳定則的內容。電流反向時，磁場線仍是以導線為中心的同心圓，只是方向倒轉，所以 (3) 也正確。',
    r'(1) and (2) state the right-hand grip rule. When the current is reversed, the field lines are still concentric circles centred on the wire, only in the opposite direction, so (3) is also correct.'))


# WE4 易：紙面上的導線，上下兩點
def f_we4(L):
    b = PIC + wire_h(-2.5, 2.5, 0, right=False) + pt(0.9, 0.9, 'P', 'right') + pt(0.9, -0.9, 'Q', 'right')
    return b + END


Q.append(mc(W, 1,
    r'一條長直導線放在紙面上，載有向左的電流 $I$。P 和 Q 是紙面上的點，分別在導線的上方和下方。電流在 P 和 Q 所產生的磁場方向是',
    r'A long straight wire lies on the paper and carries a current $I$ to the left. P and Q are points on the paper above and below the wire respectively. The directions of the magnetic field produced by the current at P and Q are',
    ('P：入紙；Q：出紙', 'P: into the paper; Q: out of the paper'),
    [('P：出紙；Q：入紙', 'P: out of the paper; Q: into the paper'), ('P：入紙；Q：入紙', 'P: into the paper; Q: into the paper'), ('P：向左；Q：向右', 'P: to the left; Q: to the right')], 'B',
    r'右手拇指指向左，四指在導線上方由紙外彎入紙內，所以 P 的磁場入紙；在導線下方由紙內彎出紙外，所以 Q 的磁場出紙。導線兩側的磁場方向必定相反；磁場也不會沿電流方向。',
    r'With the right thumb pointing left, the fingers go into the paper above the wire, so the field at P is into the paper; below the wire they come out of the paper, so the field at Q is out of the paper. The fields on the two sides of the wire are always opposite, and the field is never along the current.',
    **figs(f_we4)))

# WE5 易：B = μ0I/(2πr)
I, r = 12, 0.040
B = MU0 * I / (2 * math.pi * r)
Q.append(mc(W, 1,
    r'一條長直導線載有 12 A 的電流。在距離導線 4.0 cm 處，電流所產生的磁場強度是多少？（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）',
    r'A long straight wire carries a current of 12 A. What is the magnetic field strength produced by the current at 4.0 cm from the wire? ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)',
    TT(B, 2), [TT(MU0 * I / (2 * math.pi * 4), 2), TT(MU0 * I / r, 2), TT(MU0 * I / (2 * r), 2)], 'A',
    F(r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{4\pi\times10^{-7}\times12}{2\pi\times0.040}=@B@$ T。@w1@ 是把距離用 cm 代入；@w2@ 漏了 $2\pi$；@w3@ 漏了 $\pi$。',
      B=sci(B, 2), w1=TT(MU0 * I / (2 * math.pi * 4), 2), w2=TT(MU0 * I / r, 2), w3=TT(MU0 * I / (2 * r), 2)),
    F(r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{4\pi\times10^{-7}\times12}{2\pi\times0.040}=@B@$ T. @w1@ uses the distance in cm; @w2@ omits $2\pi$; @w3@ omits $\pi$.',
      B=sci(B, 2), w1=TT(MU0 * I / (2 * math.pi * 4), 2), w2=TT(MU0 * I / r, 2), w3=TT(MU0 * I / (2 * r), 2))))

# WM1 中：負離子束射入紙面
Q.append(mc(W, 2,
    r'在一個實驗裝置中，一束負離子垂直射入紙面。以讀者所見，離子束所產生的磁場線是',
    r'In an experimental set-up, a beam of negative ions travels perpendicularly into the paper. As seen by the reader, the field lines produced by the beam are',
    ('逆時針方向的同心圓', 'anticlockwise concentric circles'),
    [('順時針方向的同心圓', 'clockwise concentric circles'), ('由離子束向外伸出的直線', 'straight lines radiating out from the beam'), ('指向離子束的直線', 'straight lines pointing towards the beam')], 'C',
    r'負電荷向紙內運動，相當於電流流出紙面。右手拇指指向紙外，四指彎曲的方向是逆時針方向。選「順時針」的同學忘記了負電荷運動方向與電流方向相反。',
    r'Negative charges moving into the paper are equivalent to a current out of the paper. With the right thumb pointing out of the paper, the fingers curl anticlockwise. Choosing ‘clockwise’ forgets that the current is opposite to the motion of negative charges.'))


# WM2 中：質子束向上，左方一點
def f_wm2(L):
    b = PIC + r'\draw[thick,dashed] (0,-1.6) -- (0,1.6);'
    b += r'\draw[thick,%s] (0.35,-0.4) -- (0.35,0.4);' % AR
    b += r'\node[right,inner sep=3pt] at (0.35,0) {%s};' % ('質子束' if L == 'zh' else 'proton beam')
    b += pt(-1.2, 0.3, 'P', 'left')
    return b + END


Q.append(mc(W, 2,
    r'一束質子在真空中沿紙面向上運動。P 是紙面上的一點，位於質子束的左方。質子束在 P 點所產生的磁場方向是',
    r'A beam of protons moves upwards along the paper in a vacuum. P is a point on the paper to the left of the beam. The direction of the magnetic field produced by the beam at P is',
    ('出紙', 'out of the paper'), [('入紙', 'into the paper'), ('向上', 'upwards'), ('向左', 'to the left')], 'D',
    r'質子帶正電，向上運動相當於向上的電流。右手拇指向上，四指在左方由紙內彎出紙外，所以 P 的磁場出紙。磁場與電流方向垂直，不會向上；也不會由電流指向外。',
    r'Protons are positive, so the beam is equivalent to an upward current. With the right thumb pointing up, the fingers come out of the paper on the left, so the field at P is out of the paper. The field is perpendicular to the current, so it is not upwards, and it does not point away from the current.',
    **figs(f_wm2)))

# WM3 中：導線在指南針下方
Q.append(mc(W, 2,
    r'一條長直導線沿南北方向放在桌上，一塊玻璃板放在導線上，一個指南針放在玻璃板上、導線的正上方。接通電流後，指南針的 N 極向東偏轉。導線中的電流',
    r'A long straight wire lies north–south on a bench. A glass plate is placed over the wire and a compass is put on the plate directly above the wire. When the current is switched on, the N-pole of the compass turns towards the east. The current in the wire flows',
    ('由南流向北', 'from south to north'),
    [('由北流向南', 'from north to south'), ('由東流向西', 'from east to west'), ('方向不能判斷，除非知道電流的大小', 'in a direction that cannot be found unless the size of the current is known')], 'A',
    r'電流在指南針處的磁場指向東方。指南針在導線上方：若電流向北，右手拇指指向北，四指在導線上方由西向東，磁場指向東，符合觀察。電流向南則磁場向西。導線是南北方向，電流不可能東西流。偏轉方向只由電流方向決定，不需要知道電流大小。',
    r'The field of the current at the compass points east. The compass is above the wire: with a northward current, the right thumb points north and the fingers above the wire go from west to east, so the field points east, as observed. A southward current would give a westward field. The wire runs north–south, so the current cannot flow east–west. The direction of deflection depends only on the current direction, not its size.'))

# WM4 中：東西方向導線在指南針上方
Q.append(mc(W, 2,
    r'一條長直導線沿東西方向水平放置，在一個水平指南針的正上方。指南針原本指向北方。導線中通以由西向東的電流後，指南針',
    r'A long straight wire is placed horizontally east–west directly above a horizontal compass, which originally points north. When a current flows in the wire from west to east, the compass',
    ('不會偏轉，仍指向北方', 'does not turn and still points north'),
    [('的 N 極向東偏轉', 'turns with its N-pole towards the east'), ('的 N 極向西偏轉', 'turns with its N-pole towards the west'), ('轉向南方', 'turns to point south')], 'B',
    r'電流向東，右手拇指指向東，四指在導線下方的方向指向北方。所以電流在指南針處的磁場指向北方，與地球磁場的水平分量同向，合磁場仍指向北方，指南針不會偏轉。導線要沿南北方向放置，指南針才會明顯偏轉。',
    r'With the current to the east, the right thumb points east and below the wire the fingers point north. So the field of the current at the compass points north, the same as the Earth’s horizontal field; the resultant still points north and the compass does not turn. The wire must run north–south to make the compass deflect clearly.'))


# WM5 中：⊙ 導線周圍四個指南針
WRONG_WM5 = 3


def f_wm5(L):
    b = PIC + outof(0, 0, 0.2)
    for i, a in enumerate((90, 0, 270, 180)):
        x, y = 1.25 * math.cos(math.radians(a)), 1.25 * math.sin(math.radians(a))
        d = a + 90 + (180 if i == WRONG_WM5 else 0)
        lp = {0: 'above', 1: 'right', 2: 'below', 3: 'left'}[i]
        b += compass(x, y, d, lab='ABCD'[i], pos=lp)
    return b + END


Q.append(mc(W, 2,
    r'一條垂直於紙面的長直導線載有流出紙面的電流。四個小指南針 A、B、C 和 D 放在導線周圍，如圖所示（黑色一端為 N 極）。忽略地球磁場。哪一個指南針的指向畫錯了？',
    r'A long straight wire perpendicular to the paper carries a current out of the paper. Four small compasses A, B, C and D are placed around the wire as shown (the black end is the N-pole). Neglect the Earth’s magnetic field. Which compass is drawn pointing in the wrong direction?',
    'D', ['A', 'B', 'C'], 'D',
    r'電流流出紙面，磁場線是逆時針方向的同心圓。導線上方 (A) 磁場向左，右方 (B) 向上，下方 (C) 向右，左方 (D) 應該向下，但圖中 D 指向上，所以畫錯了。',
    r'The current is out of the paper, so the field lines are anticlockwise circles. Above the wire (A) the field points left, on the right (B) up, below (C) right, and on the left (D) it should point down; D is drawn pointing up, so it is wrong.',
    **figs(f_wm5)))

# WM6 中：比例求距離
r1, B1, B2 = 3.0, 8.0, 2.0
r2 = r1 * B1 / B2
Q.append(mc(W, 2,
    r'在距離一條載有穩定電流的長直導線 3.0 cm 處，磁場強度是 8.0 $\mu$T。在距離導線多遠處，磁場強度是 2.0 $\mu$T？',
    r'At 3.0 cm from a long straight wire carrying a steady current, the field strength is 8.0 $\mu$T. At what distance from the wire is the field strength 2.0 $\mu$T?',
    sf(r2, 2) + ' cm', [sf(r1 * math.sqrt(B1 / B2), 2) + ' cm', sf(r1 * B2 / B1, 2) + ' cm', sf(r1 * (B1 / B2) ** 2, 2) + ' cm'], 'C',
    F(r'$B\propto\dfrac{1}{r}$，磁場減至 $\dfrac{1}{4}$，距離便要增至 4 倍：$r=3.0\times4=@r@$ cm。6.0 cm 是誤用 $B\propto\dfrac{1}{r^2}$；0.75 cm 是誤以為 $B\propto r$；48 cm 是誤用 $B\propto\dfrac{1}{\sqrt{r}}$。', r=sf(r2, 2)),
    F(r'$B\propto\dfrac{1}{r}$, so for the field to drop to $\dfrac{1}{4}$ the distance must be 4 times: $r=3.0\times4=@r@$ cm. 6.0 cm wrongly uses $B\propto\dfrac{1}{r^2}$; 0.75 cm wrongly takes $B\propto r$; 48 cm wrongly uses $B\propto\dfrac{1}{\sqrt{r}}$.', r=sf(r2, 2))))

# WM7 中：電流及距離同時改變
Q.append(mc(W, 2,
    r'一條長直導線載有電流 $I$，在距離導線 $r$ 處的磁場強度是 $B$。若電流增加 50\%，在距離導線 $3r$ 處的磁場強度是',
    r'A long straight wire carries a current $I$, and the field strength at distance $r$ from it is $B$. If the current is increased by 50\%, the field strength at distance $3r$ from the wire is',
    '$0.5B$', ['$4.5B$', r'$\dfrac{B}{6}$', '$1.5B$'], 'A',
    r'$B\propto\dfrac{I}{r}$，新磁場 $=B\times\dfrac{1.5}{3}=0.5B$。$4.5B$ 是把距離放在分子；$\dfrac{B}{6}$ 是誤用 $B\propto\dfrac{I}{r^2}$；$1.5B$ 只考慮了電流的改變，忽略了距離的改變。',
    r'$B\propto\dfrac{I}{r}$, so the new field $=B\times\dfrac{1.5}{3}=0.5B$. $4.5B$ puts the distance in the numerator; $\dfrac{B}{6}$ wrongly uses $B\propto\dfrac{I}{r^2}$; $1.5B$ considers only the change in current and ignores the change in distance.'))

# WM8 中：要產生與地球磁場相同的磁場所需電流
r, Bt = 1.5, 5.0e-5
I = 2 * math.pi * r * Bt / MU0
Q.append(mc(W, 2,
    F(r'一條長直架空電纜離地面 1.5 m。電纜中的電流要多大，它在電纜正下方地面所產生的磁場強度才會等於 @B@（約為地球磁場強度）？（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）', B=TT(Bt, 2)),
    F(r'A long straight overhead cable is 1.5 m above the ground. What current must the cable carry for the field it produces on the ground directly below to be @B@ (about the strength of the Earth’s field)? ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)', B=TT(Bt, 2)),
    sf(I, 3) + ' A', [sf(r * Bt / MU0, 3) + ' A', '$%s$ A' % sci(2 * math.pi * 150 * Bt / MU0, 3), sf(2 * I, 3) + ' A'], 'B',
    F(r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi\times1.5\times@B@}{4\pi\times10^{-7}}=@I@$ A。59.7 A 漏了 $2\pi$；$3.75\times10^{4}$ A 是把距離用 cm 代入；750 A 是把 1.5 m 當作半徑的一半（多乘了 2）。', B=sci(Bt, 2), I=sf(I, 3)),
    F(r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi\times1.5\times@B@}{4\pi\times10^{-7}}=@I@$ A. 59.7 A omits $2\pi$; $3.75\times10^{4}$ A uses the distance in cm; 750 A wrongly doubles the distance.', B=sci(Bt, 2), I=sf(I, 3))))
assert sf(r * Bt / MU0, 3) == '59.7' and sci(2 * math.pi * 150 * Bt / MU0, 3) == r'3.75\times10^{4}' and sf(2 * I, 3) == '750'

# WH1 難：豎直向下電流與地球磁場的中性點
Q.append(mc(W, 3,
    r'一條豎直的長直導線垂直穿過一張水平卡紙，載有向下的電流。地球磁場的水平分量指向北方。在卡紙上，中性點位於導線的',
    r'A vertical long straight wire passes perpendicularly through a horizontal card and carries a downward current. The horizontal component of the Earth’s field points north. On the card, the neutral point lies to which side of the wire?',
    ('東面', 'east'), [('西面', 'west'), ('北面', 'north'), ('南面', 'south')], 'D',
    r'由上方俯視，電流流入卡紙，磁場線是順時針方向的圓。在導線東面，順時針的切線方向指向南方，與指向北方的地球磁場相反，所以中性點在東面（離導線適當距離處）。在西面，導線的磁場指向北方，與地球磁場相加；在北面和南面，導線的磁場是東西方向，不能抵消地球磁場。',
    r'Seen from above, the current flows into the card and the field lines are clockwise circles. East of the wire the clockwise tangent points south, opposite to the Earth’s field (north), so the neutral point is to the east (at a suitable distance). To the west the wire’s field points north and adds to the Earth’s field; to the north and south it is east–west and cannot cancel the Earth’s field.'))


# WH2 難：導線磁場與地球磁場等大，指南針指向
def f_wh2(L):
    b = PIC + r'\draw[thick] (-1.8,-1.5) rectangle (1.8,1.3);'
    b += outof(0, -0.5, 0.17) + pt(0, 0.55, 'P', 'right')
    b += r'\node[font=\footnotesize] at (0,-1.15) {%s};' % ('卡紙（俯視圖）' if L == 'zh' else 'card (top view)')
    b += r'\draw[thick,%s] (2.6,-0.6) -- (2.6,0.4) node[above,inner sep=2pt] {%s};' % (AR, '北' if L == 'zh' else 'north')
    return b + END


Q.append(mc(W, 3,
    r'一條豎直的長直導線垂直穿過一張水平卡紙，載有向上的電流。一個小指南針放在卡紙上的 P 點，P 在導線的正北面。導線在 P 點所產生的磁場與地球磁場的水平分量（指向北方）大小相等。指南針的 N 極指向',
    r'A vertical long straight wire passes perpendicularly through a horizontal card and carries an upward current. A small compass is placed at P on the card, due north of the wire. The field produced by the wire at P has the same magnitude as the horizontal component of the Earth’s field (pointing north). The N-pole of the compass points',
    (r'西北方（北偏西 $45^\circ$）', r'north-west ($45^\circ$ west of north)'),
    [(r'東北方（北偏東 $45^\circ$）', r'north-east ($45^\circ$ east of north)'), ('西方', 'west'), ('北方', 'north')], 'C',
    r'俯視時電流流出卡紙，磁場線是逆時針方向的圓。在導線正北面，逆時針的切線方向指向西方。導線的磁場（向西）與地球磁場（向北）互相垂直且大小相等，合磁場指向北偏西 $45^\circ$。選「東北」的是把磁場方向弄反；選「西方」或「北方」的是只考慮了其中一個磁場。',
    r'Seen from above the current comes out of the card and the field lines are anticlockwise circles. Due north of the wire the anticlockwise tangent points west. The wire’s field (west) and the Earth’s field (north) are perpendicular and equal, so the resultant points $45^\circ$ west of north. ‘North-east’ has the wire’s field reversed; ‘west’ or ‘north’ considers only one of the fields.',
    **figs(f_wh2)))


# WH3 難：⊗ 導線周圍三點的陳述
def f_wh3(L):
    b = PIC + into(0, 0, 0.2)
    b += pt(0, 1.2, 'P', 'right') + pt(0, -2.4, 'Q', 'right') + pt(1.2, 0, 'R', 'right')
    dm = r'\draw[gray,{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,%s,inner sep=2pt,text=black] {%s};'
    b += dm % (-0.6, 0, -0.6, 1.2, 'left', '$r$') + dm % (-0.6, 0, -0.6, -2.4, 'left', '$2r$') + dm % (0, -0.6, 1.2, -0.6, 'below', '$r$')
    b += r'\draw[gray,very thin] (-0.75,0) -- (-0.25,0) (-0.75,1.2) -- (-0.1,1.2) (-0.75,-2.4) -- (-0.1,-2.4) (0,-0.25) -- (0,-0.75) (1.2,-0.1) -- (1.2,-0.75);'
    return b + END


Q.append(mc(W, 3,
    r'一條垂直於紙面的長直導線載有流入紙面的電流。P、Q 和 R 是紙面上的點，P 在導線上方，距離為 $r$；Q 在導線下方，距離為 $2r$；R 在導線右方，距離為 $r$（如圖）。以下哪些陳述是正確的？\\(1) P 點的磁場指向右方。\\(2) Q 點的磁場指向左方，大小是 P 點的一半。\\(3) R 點的磁場指向上方。',
    r'A long straight wire perpendicular to the paper carries a current into the paper. P, Q and R are points on the paper: P is above the wire at distance $r$, Q is below the wire at distance $2r$, and R is to the right of the wire at distance $r$ (see figure). Which of the following statements are correct?\\(1) The field at P points to the right.\\(2) The field at Q points to the left and is half as strong as that at P.\\(3) The field at R points upwards.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'電流流入紙面，磁場線是順時針方向的圓。導線上方的切線方向向右，(1) 正確；下方向左，而 $B\propto\dfrac{1}{r}$，距離加倍，磁場減半，(2) 正確；右方的切線方向向下，(3) 錯誤。',
    r'The current is into the paper, so the field lines are clockwise circles. Above the wire the tangent points right: (1) is correct. Below the wire it points left, and since $B\propto\dfrac{1}{r}$, doubling the distance halves the field: (2) is correct. On the right the tangent points down: (3) is wrong.',
    **figs(f_wh3)))

# WH4 難：逆向比例
Q.append(mc(W, 3,
    r'一條長直導線載有電流 $I$，在距離導線 $d$ 處的磁場強度是 $B$。要在距離導線 $1.5d$ 處產生 $2B$ 的磁場強度，電流要變為',
    r'A long straight wire carries a current $I$ and the field strength at distance $d$ from it is $B$. To produce a field strength of $2B$ at distance $1.5d$ from the wire, the current must become',
    '$3I$', [r'$\dfrac{4}{3}I$', '$4.5I$', '$0.75I$'], 'B',
    r'$B\propto\dfrac{I}{r}$，所以 $I\propto Br$：$I^\prime=I\times2\times1.5=3I$。$\dfrac{4}{3}I$ 是把距離比倒轉；$4.5I$ 是誤用 $B\propto\dfrac{I}{r^2}$；$0.75I$ 是把兩個比都倒轉。',
    r'$B\propto\dfrac{I}{r}$, so $I\propto Br$: $I^\prime=I\times2\times1.5=3I$. $\dfrac{4}{3}I$ inverts the distance ratio; $4.5I$ wrongly uses $B\propto\dfrac{I}{r^2}$; $0.75I$ inverts both ratios.'))

# =====================================================================
# SQ：磁鐵與磁場（20 題：易 6、中 10、難 4）
# =====================================================================

# SQM1 易：棒磁鐵磁場線圖
PL_S1 = bar_poles(0, 0, 2.4, -1)
PT_S1 = {'P': (0.0, 1.35), 'Q': (2.35, 0.0), 'R': (-1.5, 0.38)}
_m = {k: math.hypot(*bfield(PL_S1, (0, 0), *v)) for k, v in PT_S1.items()}
assert max(_m, key=_m.get) == 'R'
assert abs(fdir(PL_S1, (0, 0), *PT_S1['P'])) < 5 and abs(abs(fdir(PL_S1, (0, 0), *PT_S1['Q'])) - 180) < 5


def f_sq1(L):
    box = (-3.4, -2.1, 3.4, 2.1)
    b = PIC + flines(PL_S1, (0, 0), auto_seeds(PL_S1, 14), box, [mrect(0, 0, 2.4, 0.6)])
    b += magnet(0, 0, 2.4, 0.6, ('N', 'S'))
    b += pt(*PT_S1['P'], 'P', 'above', bg=True) + pt(*PT_S1['Q'], 'Q', 'below right', bg=True) + pt(*PT_S1['R'], 'R', 'above left', bg=True)
    return b + END


Q.append(sq(M, 1,
    r'下圖顯示一枚棒磁鐵周圍的磁場線。P 在磁鐵中部的正上方，Q 在 S 極外的軸線上，R 在 N 極附近。忽略地球磁場。',
    r'The figure shows the field lines around a bar magnet. P is directly above the middle of the magnet, Q is on the axis beyond the S-pole and R is near the N-pole. Neglect the Earth’s magnetic field.',
    [P(2, 2, r'寫出 P 和 Q 的磁場方向（向左／向右／向上／向下）。', r'State the direction of the field at P and at Q (to the left / to the right / upwards / downwards).',
       r'P：向右（與磁鐵平行，由 N 極一方指向 S 極一方）\\Q：向左（指向 S 極）', r'P: to the right (parallel to the magnet, from the N side towards the S side)\\Q: to the left (towards the S-pole)', '1A+1A'),
     P(2, 2, r'P、Q 和 R 之中，哪一點的磁場最強？試根據圖中磁場線解釋。', r'At which of P, Q and R is the field the strongest? Explain using the field lines in the figure.',
       r'R \\ R 附近的磁場線最密', r'R \\ The field lines are closest together near R.', '1A+1'),
     P(1, 2, r'解釋為何磁場線永不相交。', r'Explain why field lines never cross.',
       r'若兩條磁場線相交，交點便會有兩個磁場方向，這是不可能的。', r'If two field lines crossed, there would be two field directions at the crossing point, which is impossible.', '1')],
    **figs(f_sq1)))

# SQM2 易：描跡法
PL_S2 = bar_poles(0, 0, 2.4, 1)
A_S2 = fdir(PL_S2, (0, 0), 1.75, 0.75)


def f_sq2(L):
    b = PIC + r'\draw[gray] (-2.6,-1.3) rectangle (2.9,1.6);'
    b += magnet(0, 0, 2.4, 0.6, ('S', 'N'))
    c, s_ = math.cos(math.radians(A_S2)), math.sin(math.radians(A_S2))
    b += compass(1.75, 0.75, A_S2, r=0.3)
    b += r'\fill (%.3f,%.3f) circle (1.3pt) (%.3f,%.3f) circle (1.3pt);' % (1.75 + 0.38 * c, 0.75 + 0.38 * s_, 1.75 - 0.38 * c, 0.75 - 0.38 * s_)
    b += r'\node[below left,font=\footnotesize] at (2.9,1.6) {%s};' % ('白紙' if L == 'zh' else 'paper')
    return b + END


Q.append(sq(M, 1,
    r'一名學生把一枚棒磁鐵放在一張白紙上，用一個小指南針描繪磁鐵的磁場線。圖中顯示他放下指南針後，在磁針兩端各點了一點。',
    r'A student places a bar magnet on a sheet of paper and uses a small compass to plot its field lines. The figure shows the compass after he has marked a dot at each end of the needle.',
    [P(3, 4, r'描述他怎樣繼續描出一條完整的磁場線，並加上箭咀。', r'Describe how he continues to plot a complete field line and add an arrow to it.',
       r'移動指南針，使磁針的 S 端對準剛才 N 端的一點，再在 N 端點下一點 \\ 重複這步驟，直至到達磁鐵的 S 極（或紙的邊緣） \\ 把各點連成平滑曲線，箭咀沿磁針 N 端所指的方向（由 N 極指向 S 極）',
       r'Move the compass so that the S-end of the needle is over the dot at the N-end, and mark a new dot at the N-end \\ Repeat until the S-pole of the magnet (or the edge of the paper) is reached \\ Join the dots with a smooth curve; the arrow points the way the N-end of the needle points (from the N-pole to the S-pole)', '1+1+1'),
     P(1, 2, r'為何要用小指南針，而不用大指南針？', r'Why should a small compass, rather than a large one, be used?',
       r'小指南針的磁針短，能較準確地顯示某一點的磁場方向（磁場線彎曲時也能描得準確）。', r'The needle of a small compass is short, so it shows the field direction at a point more accurately (even where the field line curves).', '1'),
     P(1, 2, r'為何做實驗時要把鐵器及其他磁鐵移開？', r'Why should iron objects and other magnets be kept away during the experiment?',
       r'它們會改變（干擾）磁鐵附近的磁場，令描出的磁場線不正確。', r'They would change (disturb) the field near the magnet, so the plotted field lines would be wrong.', '1')],
    **figs(f_sq2)))

# SQM3 易：同極相對的鐵粉圖樣
PL_S3 = bar_poles(-2.0, 0, 2.4, 1) + bar_poles(2.0, 0, 2.4, -1)
Y_S3 = (0.0, 1.25)
assert abs(fdir(PL_S3, (0, 0), *Y_S3) - 90) < 3


def f_sq3(L):
    box = (-4.2, -1.9, 4.2, 1.9)
    b = PIC + flines(PL_S3, (0, 0), auto_seeds(PL_S3, 12), box, [mrect(-2, 0, 2.4, 0.6), mrect(2, 0, 2.4, 0.6)], arrows=False)
    b += magnet(-2, 0, 2.4, 0.6, ('', '')) + magnet(2, 0, 2.4, 0.6, ('', ''))
    b += r'\node[fill=white,inner sep=1pt] at (-1.15,0) {A}; \node[fill=white,inner sep=1pt] at (1.15,0) {B};'
    b += pt(0, 0, 'X', 'below right', bg=True) + pt(*Y_S3, 'Y', 'right', bg=True)
    return b + END


Q.append(sq(M, 1,
    r'兩枚棒磁鐵放在一張卡紙下面，A 和 B 是兩枚磁鐵互相面對的兩端。在卡紙上撒上鐵粉並輕敲卡紙後，形成下圖所示的圖樣。已知 A 是 N 極。',
    r'Two bar magnets are placed under a card; A and B are the ends of the magnets facing each other. Iron filings are sprinkled on the card and the card is tapped, giving the pattern shown. A is known to be an N-pole.',
    [P(1, 1, r'B 是甚麼磁極？', r'What is the pole at B?', r'N 極', r'N-pole', '1A'),
     P(2, 2, r'X 點有甚麼特別？寫出 X 點的合磁場。', r'What is special about point X? State the resultant field at X.',
       r'X 是中性點 \\ 合磁場為零（兩磁鐵的磁場大小相等、方向相反）', r'X is a neutral point \\ The resultant field is zero (the two fields are equal and opposite).', '1+1'),
     P(1, 1, r'寫出 Y 點的磁場方向（向左／向右／向上／向下）。', r'State the direction of the field at Y (to the left / to the right / upwards / downwards).',
       r'向上（背離兩個 N 極）', r'Upwards (away from the two N-poles)', '1A'),
     P(1, 2, r'為何單憑鐵粉圖樣不能知道 A 和 B 是甚麼磁極？', r'Why can the iron-filing pattern alone not tell what poles A and B are?',
       r'鐵粉只顯示磁場線的形狀，不能顯示磁場的方向。', r'Iron filings show only the shape of the field lines, not the direction of the field.', '1')],
    **figs(f_sq3)))

# SQM4 易：測試三根金屬棒
TBL_S4 = [[('金屬棒', 'Rod'), ('N 極靠近一端', 'N-pole near one end'), ('N 極靠近另一端', 'N-pole near the other end')],
          ['P', ('吸引', 'attraction'), ('吸引', 'attraction')],
          ['Q', ('沒有作用', 'no effect'), ('沒有作用', 'no effect')],
          ['R', ('排斥', 'repulsion'), ('吸引', 'attraction')]]
Q.append(sq(M, 1,
    r'一名學生把一枚棒磁鐵的 N 極分別靠近三根金屬棒 P、Q 和 R 的兩端，觀察結果如下表。三根金屬棒之中，一根是磁鐵，一根是鐵，一根是銅。',
    r'A student brings the N-pole of a bar magnet near each end of three metal rods P, Q and R in turn. The observations are shown in the table. Of the three rods, one is a magnet, one is iron and one is copper.',
    [P(3, 3, r'指出哪一根是磁鐵、哪一根是鐵、哪一根是銅。', r'State which rod is the magnet, which is iron and which is copper.',
       r'R 是磁鐵 \\ P 是鐵 \\ Q 是銅', r'R is the magnet \\ P is iron \\ Q is copper', '1A+1A+1A'),
     P(1, 2, r'為何只觀察到「吸引」不足以證明一根金屬棒是磁鐵？', r'Why is observing only ‘attraction’ not enough to show that a rod is a magnet?',
       r'未被磁化的磁性物料（例如鐵）也會被磁鐵的任何一極吸引；只有磁鐵才會被排斥。', r'An unmagnetised magnetic material (e.g. iron) is also attracted by either pole; only a magnet can be repelled.', '1'),
     P(1, 1, r'R 被排斥的一端是甚麼磁極？', r'What is the pole at the end of R that is repelled?', r'N 極（同極相斥）', r'N-pole (like poles repel)', '1A')],
    **figs(tbl, TBL_S4, [1.6, 2.9, 3.1])))


# SQM5 易：地球磁場
PL_S5 = [(0, -0.45, 1.0), (0, 0.45, -1.0)]


def f_sq5(L):
    box = (-3.3, -2.3, 3.3, 2.3)
    sd = auto_seeds(PL_S5, 14)
    b = PIC + flines(PL_S5, (0, 0), sd, box, [(-1.6, -1.6, 1.6, 1.6)], amin=0.4, afrac=0.75)
    b += r'\draw[thick,fill=white] (0,0) circle (1.6);'
    b += r'\draw[dashed,gray] (0,-2.3) -- (0,2.3);'
    b += magnet(0, 0, 1.5, 0.35, ('', ''), vert=True)
    b += r'\node[above,inner sep=2pt] at (0,2.35) {%s};' % ('地理北極' if L == 'zh' else 'geographic North Pole')
    b += r'\node[below,inner sep=2pt] at (0,-2.35) {%s};' % ('地理南極' if L == 'zh' else 'geographic South Pole')
    hx, hy = 1.6 * math.cos(math.radians(22)), 1.6 * math.sin(math.radians(22))
    b += r'\fill (%.3f,%.3f) circle (1.7pt); \node[right,fill=white,inner sep=1pt,outer sep=3pt] at (%.3f,%.3f) {H};' % (hx, hy, hx, hy)
    return b + END


Q.append(sq(M, 1,
    r'地球的磁場與一枚放在地球內部的大棒磁鐵的磁場相似。下圖顯示地球磁場的磁場線（地球內部的部分沒有畫出）。H 代表香港的位置。',
    r'The Earth’s magnetic field is similar to that of a large bar magnet inside the Earth. The figure shows the field lines of the Earth’s field (the part inside the Earth is not drawn). H marks the position of Hong Kong.',
    [P(2, 2, r'指南針的 N 極指向地理北方。地球內部「棒磁鐵」靠近地理北極的一端是甚麼磁極？解釋你的答案。', r'The N-pole of a compass points to the geographic north. What is the pole of the ‘bar magnet’ inside the Earth at the end near the geographic North Pole? Explain your answer.',
       r'S 極 \\ 異極相吸，指南針的 N 極被吸向該極（磁場線在該處進入地球）', r'S-pole \\ Unlike poles attract, so the N-pole of the compass is pulled towards it (field lines enter the Earth there).', '1A+1'),
     P(1, 2, r'在香港，一枚可在豎直南北平面內自由轉動的磁針，其 N 極指向北方並向下傾斜。根據圖解釋為何它向下傾斜。', r'In Hong Kong, a magnetic needle free to turn in a vertical north–south plane points north and dips downwards. Using the figure, explain why it dips downwards.',
       r'在北半球，地球的磁場線指向北方並斜向下進入地面，磁針沿磁場方向排列。', r'In the northern hemisphere the field lines point north and slope down into the ground; the needle lines up along the field.', '1'),
     P(1, 1, r'若把磁針帶往更接近地理北極的地方，它向下傾斜的角度會怎樣改變？', r'If the needle is taken closer to the geographic North Pole, how does its angle of dip change?',
       r'增大（愈來愈接近豎直）', r'It increases (becoming closer to vertical).', '1A')],
    **figs(f_sq5)))

# SQM6 易：軟鐵與鋼
TBL_S6 = [[('鐵棒', 'Rod'), ('接觸磁鐵時吸起的萬字夾數目', 'Clips held with magnet'), ('移走磁鐵後仍吸住的數目', 'Clips held after magnet removed')],
          [('X', 'X'), '12', '0'], [('Y', 'Y'), '7', '5']]
Q.append(sq(M, 1,
    r'一根軟鐵棒和一根鋼棒（X 和 Y，但次序不明）分別接觸一枚強力磁鐵的 N 極，然後用它們的另一端吸起萬字夾。接着把磁鐵移走。結果如下表。',
    r'A soft-iron rod and a steel rod (X and Y, order unknown) are each touched against the N-pole of a strong magnet, and their other ends are used to pick up paper clips. The magnet is then removed. The results are shown in the table.',
    [P(1, 1, r'哪一根是軟鐵棒？', r'Which rod is the soft-iron rod?', r'X', r'X', '1A'),
     P(2, 2, r'根據表中結果，比較軟鐵與鋼的磁化性質。', r'Using the results, compare the magnetic properties of soft iron and steel.',
       r'軟鐵較容易被磁化（吸起較多萬字夾） \\ 但移走磁鐵後磁性消失；鋼能保留磁性', r'Soft iron is more easily magnetised (it holds more clips) \\ but it loses its magnetism when the magnet is removed; steel keeps its magnetism.', '1+1'),
     P(1, 2, r'兩根鐵棒原本都沒有被磁化，為何接觸磁鐵後能吸起萬字夾？', r'Neither rod was magnetised at first. Why can they pick up clips when touching the magnet?',
       r'它們被磁鐵感應磁化，暫時成為磁鐵。', r'They are magnetised by induction and become (temporary) magnets.', '1')],
    **figs(tbl, TBL_S6, [1.4, 4.6, 4.4])))

# SQM7 中：中性點的定量判斷
d_n, Be = 9.0, 3.8e-5


def f_sq7(L):
    b = PIC + magnet(0, 0, 2.0, 0.5, ('S', 'N'), vert=True)
    b += r'\draw[dashed,gray] (0.25,0) -- (4.5,0);' + pt(4.5, 0, 'X', 'above')
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0,-1.35) -- (4.5,-1.35) node[midway,below,inner sep=2pt] {9.0 cm};'
    b += r'\draw[gray] (0,-1.05) -- (0,-1.5) (4.5,-0.15) -- (4.5,-1.5);'
    b += north(L, 5.6, -0.4)
    return b + END


Q.append(sq(M, 2,
    F(r'一枚棒磁鐵平放在水平桌面上，N 極指向北方（俯視圖如下）。X 在磁鐵中心正東面 9.0 cm 處。一名學生發現放在 X 的指南針不會停在任何特定方向。地球磁場的水平分量是 @b@，指向北方。', b=TT(Be, 2)),
    F(r'A bar magnet lies on a horizontal table with its N-pole pointing north (top view below). X is 9.0 cm due east of the centre of the magnet. A student finds that a compass placed at X does not settle in any particular direction. The horizontal component of the Earth’s field is @b@, pointing north.', b=TT(Be, 2)),
    [P(2, 3, r'寫出磁鐵在 X 所產生的磁場的大小和方向。', r'State the magnitude and direction of the field produced by the magnet at X.',
       F(r'@b@ \\ 指向南方', b=TT(Be, 2)), F(r'@b@ \\ pointing south', b=TT(Be, 2)), '1A+1A'),
     P(2, 3, r'若把指南針移到磁鐵中心正東面 6.0 cm 處，指南針的 N 極會指向哪一方？解釋你的答案。', r'If the compass is moved to 6.0 cm due east of the centre of the magnet, which way will its N-pole point? Explain your answer.',
       r'南方 \\ 較接近磁鐵，磁鐵的磁場（向南）大於地球磁場，合磁場指向南方', r'South \\ Closer to the magnet, the magnet’s field (south) is greater than the Earth’s field, so the resultant points south.', '1A+1'),
     P(1, 1, r'若把指南針移到磁鐵中心正東面 15 cm 處，指南針的 N 極會指向哪一方？', r'If the compass is moved to 15 cm due east of the centre of the magnet, which way will its N-pole point?',
       r'北方（地球磁場較大）', r'North (the Earth’s field is larger).', '1A')],
    **figs(f_sq7)))

# SQM8 中：由偏轉角求磁鐵的磁場
th, Be = 40, 3.6e-5
Bm = Be * math.tan(math.radians(th))


def f_sq8(L):
    b = PIC + compass(0, 0, 90 + th, r=0.45)
    b += r'\draw[dashed] (0,0) -- (0,1.05);'
    b += r'\draw (0,0.75) arc[start angle=90,end angle=%d,radius=0.75]; \node at (%.3f,%.3f) {$%d^\circ$};' % (90 + th, 0.98 * math.cos(math.radians(90 + th / 2)), 1.0 * math.sin(math.radians(90 + th / 2)) + 0.08, th)
    b += magnet(2.6, 0, 2.4, 0.55, ('N', 'S'))
    b += r'\node[below,inner sep=4pt] at (0,-0.45) {%s};' % ('指南針' if L == 'zh' else 'compass')
    b += north(L, -1.8, -0.3)
    return b + END


Q.append(sq(M, 2,
    F(r'一個指南針原本指向北方。一枚棒磁鐵沿東西方向放在指南針的正東面，N 極面向指南針（俯視圖如下）。指南針的 N 極轉到北偏西 @t@ 並保持靜止。地球磁場的水平分量是 @b@。', t=ang(th, 2), b=TT(Be, 2)),
    F(r'A compass originally points north. A bar magnet is placed east–west due east of the compass with its N-pole facing the compass (top view below). The N-pole of the compass turns to @t@ west of north and stays there. The horizontal component of the Earth’s field is @b@.', t=ang(th, 2), b=TT(Be, 2)),
    [P(1, 1, r'寫出磁鐵在指南針處所產生的磁場方向。', r'State the direction of the field produced by the magnet at the compass.',
       r'向西（背離 N 極）', r'West (away from the N-pole)', '1A'),
     P(2, 3, r'求磁鐵在指南針處所產生的磁場強度。', r'Find the field strength produced by the magnet at the compass.',
       F(r'$\tan@t@^\circ=\dfrac{B_m}{B_E}$ \\ $B_m=@b@\times\tan@t@^\circ=@m@$ T', t=th, b=sci(Be, 2), m=sci(Bm)),
       F(r'$\tan@t@^\circ=\dfrac{B_m}{B_E}$ \\ $B_m=@b@\times\tan@t@^\circ=@m@$ T', t=th, b=sci(Be, 2), m=sci(Bm)), '1M+1A'),
     P(1, 2, r'若把磁鐵向東移遠一點，偏轉角會怎樣改變？解釋你的答案。', r'If the magnet is moved a little farther east, how does the angle of deflection change? Explain your answer.',
       r'偏轉角減小，因為磁鐵在指南針處的磁場減弱，而地球磁場不變。', r'The angle decreases, because the magnet’s field at the compass becomes weaker while the Earth’s field is unchanged.', '1')],
    **figs(f_sq8)))

# SQM9 中：棒磁鐵軸線上的磁場數據
X9 = [2, 4, 6, 8, 10]
_k9 = lambda x: 1 / (x + 0.6) ** 2 - 1 / (x + 6.2) ** 2
B9 = [12.0 * _k9(x) / _k9(2) for x in X9]
B9s = [sf(b, 3) if b >= 1 else sf(b, 2) for b in B9]
TBL_S9 = [[('與 N 極的距離 $x$ / cm', 'Distance from N-pole $x$ / cm')] + [str(x) for x in X9],
          [('$B$ / mT', '$B$ / mT')] + B9s]
bx = [float(b) * x for b, x in zip(B9s, X9)]
Q.append(sq(M, 2,
    r'下表列出一枚棒磁鐵軸線上，與 N 極不同距離 $x$ 處由磁鐵所產生的磁場強度 $B$。',
    r'The table lists the field strength $B$ produced by a bar magnet at different distances $x$ from its N-pole along its axis.',
    [P(1, 1, r'描述 $B$ 怎樣隨 $x$ 改變。', r'Describe how $B$ varies with $x$.',
       r'$x$ 增加時 $B$ 減小，而且減小得愈來愈慢。', r'$B$ decreases as $x$ increases, and decreases more and more slowly.', '1'),
     P(2, 3, r'另一名學生認為「$B$ 與 $x$ 成反比」。用表中數據檢查這說法是否正確。', r'Another student claims that ‘$B$ is inversely proportional to $x$’. Use the data to check whether this is correct.',
       F(r'計算 $Bx$：$x=2$ cm 時 $Bx=@a@$；$x=10$ cm 時 $Bx=@b@$（單位 mT cm） \\ $Bx$ 不是常數，所以說法不正確（$B$ 隨 $x$ 減小得比反比更快）', a=sf(bx[0], 3), b=sf(bx[-1], 2)),
       F(r'Calculate $Bx$: at $x=2$ cm, $Bx=@a@$; at $x=10$ cm, $Bx=@b@$ (in mT cm) \\ $Bx$ is not constant, so the claim is wrong ($B$ falls faster than inverse proportion).', a=sf(bx[0], 3), b=sf(bx[-1], 2)), '1M+1A'),
     P(1, 2, r'地球磁場的水平分量約為 0.04 mT。解釋為何在 $x=2$ cm 處放一個指南針，其指向差不多不受地球磁場影響。', r'The horizontal component of the Earth’s field is about 0.04 mT. Explain why a compass placed at $x=2$ cm points almost unaffected by the Earth’s field.',
       r'該處磁鐵的磁場 (12.0 mT) 遠大於地球磁場（約 300 倍），合磁場差不多就是磁鐵的磁場。', r'The magnet’s field there (12.0 mT) is far greater than the Earth’s field (about 300 times), so the resultant is almost the magnet’s field alone.', '1'),
     P(1, 2, r'根據表中數據，磁鐵的磁場在哪兩個距離之間降至 0.50 mT？', r'From the data, between which two distances does the magnet’s field fall to 0.50 mT?',
       r'介乎 $x=8$ cm 與 $x=10$ cm 之間（0.77 mT 與 0.46 mT 之間）', r'Between $x=8$ cm and $x=10$ cm (between 0.77 mT and 0.46 mT)', '1A')],
    **figs(tbl, TBL_S9, [3.8, 1.1, 1.1, 1.1, 1.1, 1.1])))
assert B9s == ['12.0', '3.40', '1.46', '0.77', '0.46'], B9s


# SQM10 中：異極相對的磁場
PL_S10 = bar_poles(-2.0, 0, 2.4, 1) + bar_poles(2.0, 0, 2.4, 1)


def f_sq10(L):
    box = (-4.2, -1.9, 4.2, 1.9)
    b = PIC + flines(PL_S10, (0, 0), auto_seeds(PL_S10, 14), box, [mrect(-2, 0, 2.4, 0.6), mrect(2, 0, 2.4, 0.6)], afrac=0.5)
    b += magnet(-2, 0, 2.4, 0.6, ('', '')) + magnet(2, 0, 2.4, 0.6, ('', ''))
    b += r'\node[fill=white,inner sep=1pt] at (-1.15,0) {A}; \node[fill=white,inner sep=1pt] at (1.15,0) {B};'
    return b + END


Q.append(sq(M, 2,
    r'兩枚棒磁鐵放在同一直線上，A 和 B 是兩枚磁鐵互相面對的兩端，兩者之間相距約 1.6 cm。下圖顯示它們周圍的磁場線。',
    r'Two bar magnets are placed in a straight line; A and B are the ends facing each other, about 1.6 cm apart. The figure shows the field lines around them.',
    [P(2, 2, r'根據圖中的箭咀，寫出 A 和 B 是甚麼磁極。', r'Using the arrows in the figure, state the poles at A and B.',
       r'A：N 極 \\ B：S 極', r'A: N-pole \\ B: S-pole', '1A+1A'),
     P(2, 2, r'描述 A 和 B 之間中部的磁場，並指出圖中哪一個特徵顯示這一點。', r'Describe the field in the middle region between A and B, and state which feature of the figure shows this.',
       r'磁場大致均勻（強弱和方向大致相同），由 A 指向 B \\ 那裏的磁場線差不多互相平行而且間距相等', r'The field is roughly uniform (about the same strength and direction), pointing from A to B \\ The field lines there are nearly parallel and equally spaced.', '1+1'),
     P(1, 2, r'若把右邊的磁鐵掉轉方向，A 和 B 之間的磁場圖樣會有甚麼改變？', r'If the magnet on the right is turned round, what change occurs in the field pattern between A and B?',
       r'A 和 B 變成同極相對，磁場線互相推開，兩者之間出現中性點。', r'A and B become like poles facing each other; the field lines push apart and a neutral point appears between them.', '1')],
    **figs(f_sq10)))


# SQM11 中：兩平行極面之間的磁場（俯視）
def _face(x0, x1, y, q, n=9):
    return [(x0 + (x1 - x0) * (i + 0.5) / n, y, q / n) for i in range(n)]


PL_S11 = _face(0.2, 1.8, 0.5, 1.0) + _face(0.2, 1.8, -0.5, -1.0)
RECT_S11 = [(-1.4, 0.5, 1.8, 1.4), (-1.4, -1.4, 1.8, -0.5), (-1.4, -1.4, 0.2, 1.4)]
C_S11 = (1.25, 0.0)
assert abs(fdir(PL_S11, (0, 0), *C_S11) + 90) < 2


def f_sq11(L):
    sd = []
    for (x, y, q) in PL_S11[:9]:
        sd.append((x, y - 0.03, 1))
    sd += [(1.8, 0.47, 1), (1.83, 0.49, 1)]
    box = (-1.6, -1.6, 3.2, 1.6)
    b = PIC + flines(PL_S11, (0, 0), sd, box, RECT_S11, amin=0.3, afrac=0.35)
    b += r'\draw[thick,fill=white] (-1.4,-1.4) -- (1.8,-1.4) -- (1.8,-0.5) -- (0.2,-0.5) -- (0.2,0.5) -- (1.8,0.5) -- (1.8,1.4) -- (-1.4,1.4) -- cycle;'
    b += r'\node at (1.0,0.95) {X}; \node at (1.0,-0.95) {Y};'
    b += pt(*C_S11, 'C', 'right', bg=True)
    return b + END


Q.append(sq(M, 2,
    r'下圖是一枚 C 形磁鐵的俯視圖，X 和 Y 是磁鐵互相面對的兩個平面極面，兩者之間的磁場線如圖所示。C 是兩極面之間的一點。',
    r'The figure is a top view of a C-shaped magnet. X and Y are its two flat pole faces, which face each other. The field lines between them are as shown. C is a point between the pole faces.',
    [P(1, 1, r'X 是甚麼磁極？', r'What is the pole at X?', r'N 極（磁場線由 X 出發）', r'N-pole (the field lines leave X)', '1A'),
     P(2, 2, r'兩極面之間中部的磁場是均勻的。圖中哪一個特徵顯示這一點？', r'The field in the middle region between the pole faces is uniform. Which feature of the figure shows this?',
       r'磁場線互相平行 \\ 而且間距相等', r'The field lines are parallel \\ and equally spaced.', '1+1'),
     P(1, 1, r'一個小指南針放在 C。它的 N 極指向哪一方（指向 X／指向 Y／向左／向右）？', r'A small compass is placed at C. Which way does its N-pole point (towards X / towards Y / to the left / to the right)?',
       r'指向 Y', r'Towards Y', '1A'),
     P(1, 2, r'在極面的邊緣附近，磁場線向外彎曲。那裏的磁場與中部的磁場比較有何不同？', r'Near the edges of the pole faces the field lines bulge outwards. How does the field there differ from that in the middle?',
       r'磁場較弱（磁場線較疏），而且方向不再與中部相同（不均勻）。', r'The field is weaker (lines farther apart) and its direction differs from that in the middle (non-uniform).', '1')],
    **figs(f_sq11)))

# SQM12 中：地球磁場的分量
Bh, Bv = 3.7e-5, 2.2e-5
Bt = math.hypot(Bh, Bv)
dip = math.degrees(math.atan(Bv / Bh))


def f_sq12(L):
    s_ = 1.0 / 0.9e-5
    x1, y1 = Bh * s_, -Bv * s_
    b = PIC + r'\draw[thick,%s] (0,0) -- (%.3f,0) node[midway,above,inner sep=3pt] {$B_h$};' % (AR, x1)
    b += r'\draw[thick,%s] (%.3f,0) -- (%.3f,%.3f) node[midway,right,inner sep=3pt] {$B_v$};' % (AR, x1, x1, y1)
    b += r'\draw[very thick,%s] (0,0) -- (%.3f,%.3f) node[midway,below left,inner sep=2pt] {$B$};' % (AR, x1, y1)
    b += r'\draw (0.9,0) arc[start angle=0,end angle=%.2f,radius=0.9]; \node at (1.25,-0.28) {$\delta$};' % (-dip)
    b += r'\node[right,font=\footnotesize] at (%.3f,0.35) {%s};' % (x1 + 0.1, '（北）' if L == 'zh' else '(north)')
    b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x1 + 0.1, y1 - 0.25, '（向下）' if L == 'zh' else '(downwards)')
    return b + END


Q.append(sq(M, 2,
    F(r'在香港某處，地球磁場的水平分量 $B_h$ 是 @h@，指向北方；豎直分量 $B_v$ 是 @v@，指向下（如圖）。$\delta$ 是地球磁場與水平的夾角。', h=TT(Bh, 2), v=TT(Bv, 2)),
    F(r'At a place in Hong Kong, the horizontal component $B_h$ of the Earth’s field is @h@ pointing north, and the vertical component $B_v$ is @v@ pointing downwards (see figure). $\delta$ is the angle between the Earth’s field and the horizontal.', h=TT(Bh, 2), v=TT(Bv, 2)),
    [P(2, 3, r'求地球磁場強度 $B$。', r'Find the Earth’s field strength $B$.',
       F(r'$B=\sqrt{B_h^2+B_v^2}=\sqrt{(@h@)^2+(@v@)^2}$ \\ $=@B@$ T', h=sci(Bh, 2), v=sci(Bv, 2), B=sci(Bt)),
       F(r'$B=\sqrt{B_h^2+B_v^2}=\sqrt{(@h@)^2+(@v@)^2}$ \\ $=@B@$ T', h=sci(Bh, 2), v=sci(Bv, 2), B=sci(Bt)), '1M+1A'),
     P(1, 2, r'求 $\delta$。', r'Find $\delta$.',
       F(r'$\tan\delta=\dfrac{B_v}{B_h}$，$\delta=@d@^\circ$', d=sf(dip)), F(r'$\tan\delta=\dfrac{B_v}{B_h}$, $\delta=@d@^\circ$', d=sf(dip)), '1A'),
     P(1, 2, r'一個水平指南針只受 $B_h$ 影響。解釋為何指南針在磁場強度大致相同、但 $\delta$ 較大的地方轉動得較慢、較不穩定。', r'A horizontal compass is affected by $B_h$ only. Explain why a compass turns more sluggishly at a place where the field strength is about the same but $\delta$ is larger.',
       r'$\delta$ 較大時 $B_h=B\cos\delta$ 較小，令磁針轉向北方的作用較弱。', r'With a larger $\delta$, $B_h=B\cos\delta$ is smaller, so the turning effect on the needle towards north is weaker.', '1')],
    **figs(f_sq12)))

# SQM13 中：浮起的環形磁鐵
m13 = 0.020
W13 = m13 * 9.81


def f_sq13(L):
    b = PIC + r'\fill[gray!25] (-1.6,-0.25) rectangle (1.6,0); \draw[thick] (-1.6,0) -- (1.6,0);'
    b += r'\draw[thick] (-0.08,0) rectangle (0.08,3.0);'
    for y, lab in ((0.0, 'Y'), (1.6, 'X')):
        b += r'\draw[thick,fill=white] (-0.85,%.2f) rectangle (-0.12,%.2f) (0.12,%.2f) rectangle (0.85,%.2f);' % (y, y + 0.35, y, y + 0.35)
        b += r'\node[right] at (0.95,%.2f) {%s};' % (y + 0.18, lab)
    b += r'\node[left,font=\footnotesize] at (-1.0,2.6) {%s};' % ('木棒' if L == 'zh' else 'wooden rod')
    b += r'\draw[gray] (-1.0,2.6) -- (-0.1,2.6);'
    return b + END


Q.append(sq(M, 2,
    r'兩個環形磁鐵 X 和 Y 套在一枝豎直的木棒上。Y 放在底座上，X 浮在 Y 的上方並保持靜止（如圖）。X 的質量是 20 g。忽略木棒與磁鐵之間的摩擦。（取 $g=9.81$ m s$^{-2}$）',
    r'Two ring magnets X and Y are placed on a vertical wooden rod. Y rests on the base and X floats at rest above Y (see figure). The mass of X is 20 g. Neglect friction between the rod and the magnets. (Take $g=9.81$ m s$^{-2}$.)',
    [P(1, 2, r'解釋為何 X 能浮起。', r'Explain why X can float.',
       r'X 和 Y 相對的面是同極，互相排斥，向上的磁力支持着 X。', r'The facing surfaces of X and Y are like poles, so they repel; the upward magnetic force supports X.', '1'),
     P(2, 2, r'求 Y 對 X 的磁力。', r'Find the magnetic force on X due to Y.',
       F(r'X 靜止，磁力 $=$ 重量 $=mg=0.020\times9.81$ \\ $=@F@$ N，向上', F=sf(W13)), F(r'X is at rest, so magnetic force $=$ weight $=mg=0.020\times9.81$ \\ $=@F@$ N, upwards', F=sf(W13)), '1M+1A'),
     P(1, 1, r'寫出 X 對 Y 的磁力的大小和方向。', r'State the magnitude and direction of the magnetic force on Y due to X.',
       F(r'@F@ N，向下（牛頓第三定律）', F=sf(W13)), F(r'@F@ N downwards (Newton’s third law)', F=sf(W13)), '1A'),
     P(1, 2, r'若把 X 拿起，上下倒轉後再套回木棒上，會發生甚麼事？', r'If X is taken off, turned upside down and put back on the rod, what happens?',
       r'相對的面變成異極，X 被 Y 吸引，跌下並貼着 Y。', r'The facing surfaces become unlike poles; X is attracted by Y and falls down onto Y.', '1')],
    **figs(f_sq13)))


# SQM14 中：兩根鐵釘懸掛在 N 極下
def f_sq14(L):
    b = PIC + magnet(0, 1.3, 2.0, 0.6, ('N', 'S'), vert=True)
    for sgn in (-1, 1):
        x0, y0 = 0.12 * sgn, 0.3
        x1, y1 = 0.75 * sgn, -1.6
        b += r'\draw[thick,fill=gray!40] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
            x0 - 0.05, y0, x0 + 0.05, y0, x1 + 0.04, y1, x1 - 0.04, y1)
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0 - 0.13, y0, x0 + 0.13, y0)
    b += r'\node[left] at (-0.8,-1.5) {P}; \node[right] at (0.8,-1.5) {Q};'
    return b + END


Q.append(sq(M, 2,
    r'兩根相同的軟鐵釘吊在一枚豎直棒磁鐵的 N 極下面，它們的下端 P 和 Q 互相分開（如圖）。',
    r'Two identical soft-iron nails hang below the N-pole of a vertical bar magnet, and their lower ends P and Q spread apart (see figure).',
    [P(1, 1, r'寫出 P 和 Q 是甚麼磁極。', r'State the poles at P and Q.', r'兩者都是 N 極', r'Both are N-poles.', '1A'),
     P(2, 3, r'解釋為何 P 和 Q 互相分開。', r'Explain why P and Q spread apart.',
       r'兩根鐵釘被 N 極感應磁化，上端是 S 極，下端是 N 極 \\ P 和 Q 是同極，互相排斥', r'Both nails are magnetised by induction: their upper ends are S-poles and lower ends N-poles \\ P and Q are like poles, so they repel.', '1+1'),
     P(1, 2, r'若改用磁鐵的 S 極吊起兩根鐵釘，P 和 Q 仍會互相分開嗎？解釋你的答案。', r'If the nails hang from the S-pole of the magnet instead, will P and Q still spread apart? Explain your answer.',
       r'會，P 和 Q 都變成 S 極，仍是同極相斥。', r'Yes. P and Q both become S-poles, so they are still like poles and repel.', '1')],
    **figs(f_sq14)))

# SQM15 中：找出磁場線圖的錯誤
PL_S15 = bar_poles(0, 0, 2.4, 1)


def f_sq15(L):
    box = (-3.0, -1.9, 3.0, 1.9)
    R = [mrect(0, 0, 2.4, 0.6)]
    sd = ring_seeds(PL_S15[0][0], PL_S15[0][1], 12, a0=15)
    low = [q for q in sd if q[1] < 0]
    up = [q for q in sd if q[1] > 0]
    b = PIC + flines(PL_S15, (0, 0), low, box, R)
    l1 = up[2]
    b += flines(PL_S15, (0, 0), [q for q in up if q is not l1], box, R)
    b += flines(PL_S15, (0, 0), [l1], box, R, rev=True)
    tp = trace(PL_S15, (0, 0), l1[0], l1[1], 1, box)
    mx, my = next(q for q in tp if q[1] > 1.78)
    b += r'\node[right,inner sep=1pt] at (%.3f,%.3f) {L$_1$};' % (mx + 0.1, my)
    b += r'\draw[semithick] plot[smooth,tension=0.7] coordinates {(1.2,0.25) (1.9,0.9) (0.6,1.55) (-0.9,1.25) (-1.3,0.6) (-1.2,0.25)};'
    b += magnet(0, 0, 2.4, 0.6, ('S', 'N'))
    return b + END


Q.append(sq(M, 2,
    r'一名學生畫出一枚棒磁鐵周圍的磁場線（如圖），但上半部分的磁場線有錯誤。L$_1$ 是其中一條磁場線。',
    r'A student draws the field lines around a bar magnet (see figure), but there are mistakes in the field lines in the upper half. L$_1$ is one of the field lines.',
    [P(2, 3, r'指出圖中兩個錯誤，並解釋為何它們是錯的。', r'Point out two mistakes in the figure and explain why they are wrong.',
       r'L$_1$ 的箭咀方向錯誤：在磁鐵外面磁場線應由 N 極指向 S 極 \\ 上方有磁場線互相相交：每點只有一個磁場方向，磁場線不可相交',
       r'The arrow on L$_1$ is wrong: outside the magnet field lines go from the N-pole to the S-pole \\ Some field lines in the upper half cross: there is only one field direction at each point, so lines cannot cross.', '1+1'),
     P(1, 2, r'在正確的磁場線圖中，怎樣顯示磁極附近的磁場最強？', r'In a correct field-line diagram, how is it shown that the field is strongest near the poles?',
       r'磁極附近的磁場線最密。', r'The field lines are closest together near the poles.', '1')],
    **figs(f_sq15)))

# SQM16 中：兩枚磁鐵互相垂直的磁場
B1, B2 = 3.0e-5, 4.0e-5
Br = math.hypot(B1, B2)
thr = math.degrees(math.atan(B1 / B2))


def f_sq16(L):
    b = PIC + pt(0, 0, 'P', 'below right')
    b += magnet(-2.2, 0, 2.2, 0.5, ('S', 'N')) + r'\node[below,inner sep=4pt] at (-2.2,-0.25) {X};'
    b += magnet(0, 2.2, 2.2, 0.5, ('N', 'S'), vert=True) + r'\node[right,inner sep=4pt] at (0.25,2.2) {Y};'
    b += north(L, 2.2, 1.6)
    return b + END


Q.append(sq(M, 2,
    F(r'兩枚棒磁鐵 X 和 Y 平放在水平桌面上（俯視圖如下）。X 在 P 點的正西面，N 極面向 P；Y 在 P 點的正北面，N 極面向 P。X 和 Y 在 P 點所產生的磁場分別是 @a@ 和 @b@。忽略地球磁場。', a=TT(B1, 2), b=TT(B2, 2)),
    F(r'Two bar magnets X and Y lie on a horizontal table (top view below). X is due west of point P with its N-pole facing P; Y is due north of P with its N-pole facing P. The fields produced at P by X and Y are @a@ and @b@ respectively. Neglect the Earth’s field.', a=TT(B1, 2), b=TT(B2, 2)),
    [P(1, 2, r'寫出 X 和 Y 各自在 P 點所產生的磁場方向。', r'State the direction of the field produced at P by X and by Y.',
       r'X：向東；Y：向南（兩者都背離 N 極）', r'X: east; Y: south (both away from the N-poles)', '1A'),
     P(2, 3, r'求 P 點合磁場的大小。', r'Find the magnitude of the resultant field at P.',
       F(r'$B=\sqrt{(@a@)^2+(@b@)^2}$ \\ $=@B@$ T', a=sci(B1, 2), b=sci(B2, 2), B=sci(Br, 2)), F(r'$B=\sqrt{(@a@)^2+(@b@)^2}$ \\ $=@B@$ T', a=sci(B1, 2), b=sci(B2, 2), B=sci(Br, 2)), '1M+1A'),
     P(2, 3, r'求放在 P 點的指南針的 N 極所指的方向。', r'Find the direction in which the N-pole of a compass placed at P points.',
       F(r'$\tan\theta=\dfrac{@a@}{@b@}$，$\theta=@t@^\circ$ \\ 南偏東 $@t@^\circ$', a=sf(B1 * 1e5, 2), b=sf(B2 * 1e5, 2), t=sf(thr)),
       F(r'$\tan\theta=\dfrac{@a@}{@b@}$, $\theta=@t@^\circ$ \\ $@t@^\circ$ east of south', a=sf(B1 * 1e5, 2), b=sf(B2 * 1e5, 2), t=sf(thr)), '1M+1A')],
    **figs(f_sq16)))

# SQH17 難：由圖像找中性點
k17 = 38 * 9 ** 3
D17 = [7 + 0.25 * i for i in range(37)]


def f_sq17(L):
    g = 0.5
    b = axes(L, 16, 9, g, lambda i: str(i) if i % 2 == 0 else '', lambda j: str(j * 10) if j % 2 == 0 else '',
             ('$d$ / cm', '$d$ / cm'), (r'$B$ / $\mu$T', r'$B$ / $\mu$T'))
    b += r'\draw[very thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (d * g, k17 / d ** 3 / 10 * g) for d in D17 if k17 / d ** 3 <= 90)
    return b + END


assert abs((k17 / 9 ** 3) - 38) < 1e-9
Q.append(sq(M, 3,
    F(r'一枚棒磁鐵平放在水平桌面上，N 極指向北方。下圖顯示在磁鐵中心正東面距離 $d$ 處，磁鐵所產生的磁場 $B$（方向指向南方）。地球磁場的水平分量是 @b@，指向北方。', b=TT(3.8e-5, 2)),
    F(r'A bar magnet lies on a horizontal table with its N-pole pointing north. The graph shows the field $B$ produced by the magnet (pointing south) at distance $d$ due east of its centre. The horizontal component of the Earth’s field is @b@, pointing north.', b=TT(3.8e-5, 2)),
    [P(2, 3, r'利用圖像求中性點與磁鐵中心的距離。', r'Use the graph to find the distance of the neutral point from the centre of the magnet.',
       r'中性點處 $B=38$ $\mu$T \\ 由圖讀得 $d\approx9.0$ cm（接受 8.8 cm 至 9.2 cm）', r'At the neutral point $B=38$ $\mu$T \\ From the graph, $d\approx9.0$ cm (accept 8.8 cm to 9.2 cm)', '1M+1A'),
     P(2, 3, r'在磁鐵中心正東面 8.0 cm 處放一個指南針。求該處的合磁場，並寫出指南針的 N 極所指的方向。', r'A compass is placed 8.0 cm due east of the centre of the magnet. Find the resultant field there and state the direction in which the N-pole of the compass points.',
       F(r'由圖 $B\approx@b@$ $\mu$T（向南） \\ 合磁場 $\approx@b@-38=@r@$ $\mu$T，指向南方，所以 N 極指向南方', b=sf(k17 / 512, 2), r=sf(k17 / 512 - 38, 2)),
       F(r'From the graph $B\approx@b@$ $\mu$T (south) \\ Resultant $\approx@b@-38=@r@$ $\mu$T pointing south, so the N-pole points south', b=sf(k17 / 512, 2), r=sf(k17 / 512 - 38, 2)), '1M+1A'),
     P(2, 3, r'若把磁鐵掉轉，令 N 極指向南方，磁鐵東面還會有中性點嗎？解釋你的答案。', r'If the magnet is turned round so that its N-pole points south, will there still be a neutral point to the east of the magnet? Explain your answer.',
       r'不會 \\ 磁鐵在東面的磁場變為指向北方，與地球磁場同向，兩者相加，不能抵消', r'No \\ The magnet’s field to the east now points north, in the same direction as the Earth’s field, so they add and cannot cancel.', '1A+1')],
    **figs(f_sq17)))

# SQH18 難：無人機指南針與摩打磁鐵的距離
Be, dev = 3.8e-5, 5
Bmax = Be * math.tan(math.radians(dev))
D18 = [4, 6, 8, 10, 12]
B18 = [56 * (4 / d) ** 3 for d in D18]
B18s = [sf(b, 2) if b >= 10 else sf(b, 2) for b in B18]
dmin = 4 * (56e-6 / Bmax) ** (1 / 3)
assert 10 < dmin < 12
TBL_S18 = [[('與摩打的距離 $d$ / cm', 'Distance from motor $d$ / cm')] + [str(d) for d in D18],
           [(r'$B_m$ / $\mu$T', r'$B_m$ / $\mu$T')] + B18s]
Q.append(sq(M, 3,
    F(r'一部無人機的指南針模組要安裝在離摩打磁鐵某距離處。摩打磁鐵在指南針處的磁場 $B_m$ 與地球磁場的水平分量（@b@，指向北方）互相垂直。下表顯示 $B_m$ 與距離 $d$ 的關係。為了準確導航，指南針的偏轉不可超過 @a@。', b=TT(Be, 2), a=ang(dev, 1)),
    F(r'The compass module of a drone is to be mounted at some distance from the motor magnets. The field $B_m$ of the motor magnets at the compass is perpendicular to the horizontal component of the Earth’s field (@b@, pointing north). The table shows how $B_m$ varies with the distance $d$. For accurate navigation, the deflection of the compass must not exceed @a@.', b=TT(Be, 2), a=ang(dev, 1)),
    [P(2, 3, r'求 $B_m$ 的最大容許值。', r'Find the maximum allowed value of $B_m$.',
       F(r'$\tan5^\circ=\dfrac{B_m}{B_E}$ \\ $B_m=@b@\times\tan5^\circ=@m@$ T', b=sci(Be, 2), m=sci(Bmax)), F(r'$\tan5^\circ=\dfrac{B_m}{B_E}$ \\ $B_m=@b@\times\tan5^\circ=@m@$ T', b=sci(Be, 2), m=sci(Bmax)), '1M+1A'),
     P(1, 2, r'根據表中數據，指南針與摩打之間的距離最少要介乎哪兩個量度距離之間？', r'From the table, between which two measured distances must the minimum distance between the compass and the motor lie?',
       r'介乎 10 cm 與 12 cm 之間', r'Between 10 cm and 12 cm', '1A'),
     P(2, 3, F(r'已知 $B_m$ 與 $d^3$ 成反比。求最少距離。', ), r'It is known that $B_m$ is inversely proportional to $d^3$. Find the minimum distance.',
       F(r'$B_md^3$ 為常數：$56\times4^3=@m@\times d^3$ \\ $d=@d@$ cm', m=sf(Bmax * 1e6), d=sf(dmin)), F(r'$B_md^3$ is constant: $56\times4^3=@m@\times d^3$ \\ $d=@d@$ cm', m=sf(Bmax * 1e6), d=sf(dmin)), '1M+1A')],
    **figs(tbl, TBL_S18, [4.2, 1.1, 1.1, 1.1, 1.1, 1.1])))
assert B18s == ['56', '17', '7.0', '3.6', '2.1'], B18s

# SQH19 難：三個城市的地球磁場
DATA19 = {'X': (3.8e-5, 2.4e-5, 'down'), 'Y': (1.7e-5, 5.2e-5, 'down'), 'Z': (3.2e-5, 1.6e-5, 'up')}
dX = math.degrees(math.atan(2.4 / 3.8))
dY = math.degrees(math.atan(5.2 / 1.7))
TBL_S19 = [[('城市', 'City'), ('水平分量 / T', 'Horizontal / T'), ('豎直分量 / T', 'Vertical / T')],
           ['X', r'$3.8\times10^{-5}$', (r'$2.4\times10^{-5}$（向下）', r'$2.4\times10^{-5}$ (down)')],
           ['Y', r'$1.7\times10^{-5}$', (r'$5.2\times10^{-5}$（向下）', r'$5.2\times10^{-5}$ (down)')],
           ['Z', r'$3.2\times10^{-5}$', (r'$1.6\times10^{-5}$（向上）', r'$1.6\times10^{-5}$ (up)')]]
Q.append(sq(M, 3,
    r'下表列出三個城市 X、Y 和 Z 的地球磁場的水平分量和豎直分量。',
    r'The table lists the horizontal and vertical components of the Earth’s field in three cities X, Y and Z.',
    [P(2, 3, r'求 X 和 Y 的地球磁場與水平的夾角。', r'Find the angle between the Earth’s field and the horizontal at X and at Y.',
       F(r'X：$\tan^{-1}\dfrac{2.4}{3.8}=@a@^\circ$ \\ Y：$\tan^{-1}\dfrac{5.2}{1.7}=@b@^\circ$', a=sf(dX), b=sf(dY)),
       F(r'X: $\tan^{-1}\dfrac{2.4}{3.8}=@a@^\circ$ \\ Y: $\tan^{-1}\dfrac{5.2}{1.7}=@b@^\circ$', a=sf(dX), b=sf(dY)), '1A+1A'),
     P(1, 2, r'哪一個城市位於南半球？解釋你的答案。', r'Which city is in the southern hemisphere? Explain your answer.',
       r'Z：只有 Z 的豎直分量向上，表示地球的磁場線在該處離開地面。', r'Z: only at Z is the vertical component upwards, meaning the field lines leave the ground there.', '1'),
     P(2, 3, r'哪一個城市最接近地球的磁極？在該城市，水平指南針為何最難使用？', r'Which city is closest to one of the Earth’s magnetic poles? Why is a horizontal compass hardest to use in that city?',
       r'Y（磁場與水平的夾角最大，接近豎直） \\ Y 的水平分量最小，令磁針轉向北方的作用最弱，磁針容易受干擾', r'Y (the field is steepest, closest to vertical) \\ Y has the smallest horizontal component, so the turning effect on the needle is weakest and it is easily disturbed.', '1A+1')],
    **figs(tbl, TBL_S19, [1.4, 3.2, 4.2])))

# SQH20 難：強弱不同的兩磁鐵之間的中性點
X20 = [8, 10, 12, 14, 16]
BX = [2.0e4 / x ** 3 for x in X20]
BY = [6.0e3 / (20 - x) ** 3 for x in X20]
TBL_S20 = [[(r'與 A 的距離 $x$ / cm', r'Distance from A $x$ / cm')] + [str(x) for x in X20],
           [(r'$B_X$ / $\mu$T', r'$B_X$ / $\mu$T')] + [sf(b, 3) for b in BX],
           [(r'$B_Y$ / $\mu$T', r'$B_Y$ / $\mu$T')] + [sf(b, 3) for b in BY]]
assert [sf(b, 3) for b in BX] == ['39.1', '20.0', '11.6', '7.29', '4.88']
assert [sf(b, 3) for b in BY] == ['3.47', '6.00', '11.7', '27.8', '93.8']


def f_sq20(L):
    b = PIC + magnet(-1.6, 0, 2.4, 0.55, ('S', 'N')) + magnet(6.6, 0, 2.4, 0.55, ('N', 'S'))
    b += r'\node[below,inner sep=4pt] at (-1.6,-0.28) {X}; \node[below,inner sep=4pt] at (6.6,-0.28) {Y};'
    b += r'\node[above,inner sep=3pt] at (-0.4,0.28) {A}; \node[above,inner sep=3pt] at (5.4,0.28) {B};'
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (-0.4,-0.75) -- (5.4,-0.75) node[midway,below,inner sep=2pt] {20 cm};'
    b += r'\draw[gray] (-0.4,-0.3) -- (-0.4,-0.9) (5.4,-0.3) -- (5.4,-0.9);'
    return b + END


Q.append(sq(M, 3,
    r'兩枚棒磁鐵 X 和 Y 放在同一直線上，N 極 A 和 B 互相面對，相距 20 cm（如圖）。X 比 Y 強。(b) 部的表列出 A 和 B 之間各點（與 A 的距離為 $x$）X 和 Y 各自所產生的磁場 $B_X$ 和 $B_Y$。忽略地球磁場。',
    r'Two bar magnets X and Y lie in a straight line with their N-poles A and B facing each other, 20 cm apart (see figure). X is stronger than Y. The table in part (b) lists the fields $B_X$ and $B_Y$ produced by X and Y separately at points between A and B (at distance $x$ from A). Neglect the Earth’s field.',
    [P(1, 2, r'解釋為何在 A 和 B 之間，$B_X$ 和 $B_Y$ 的方向相反。', r'Explain why $B_X$ and $B_Y$ are in opposite directions between A and B.',
       r'兩者的磁場都背離各自的 N 極：$B_X$ 指向 B，$B_Y$ 指向 A。', r'Each field points away from its own N-pole: $B_X$ points towards B and $B_Y$ points towards A.', '1'),
     P(2, 3, r'利用表中數據估計中性點的位置。', r'Use the data to estimate the position of the neutral point.',
       r'中性點處 $B_X=B_Y$ \\ $x=12$ cm 時兩者差不多相等（11.6 與 11.7），中性點約在 $x=12$ cm（離 A 12 cm）', r'At the neutral point $B_X=B_Y$ \\ At $x=12$ cm they are almost equal (11.6 and 11.7), so the neutral point is at about $x=12$ cm (12 cm from A).', '1M+1A', **figs(tbl, TBL_S20, [3.6, 1.1, 1.1, 1.1, 1.1, 1.1])),
     P(2, 3, r'一個小指南針放在 $x=8$ cm 處。求該處的合磁場，並寫出指南針的 N 極指向 A 還是 B。', r'A small compass is placed at $x=8$ cm. Find the resultant field there and state whether its N-pole points towards A or towards B.',
       F(r'合磁場 $=39.1-3.47=@r@$ $\mu$T \\ 方向與 $B_X$ 相同，N 極指向 B', r=sf(BX[0] - BY[0], 3)), F(r'Resultant $=39.1-3.47=@r@$ $\mu$T \\ In the direction of $B_X$, so the N-pole points towards B', r=sf(BX[0] - BY[0], 3)), '1M+1A')],
    **figs(f_sq20)))

# =====================================================================
# SQ：長直導線的磁場（10 題：易 3、中 5、難 2）
# =====================================================================

# SQW1 易：豎直導線穿過卡紙（俯視）
def f_sqw1(L):
    b = PIC + r'\draw[thick] (-2.0,-2.0) rectangle (2.0,2.0);'
    b += into(0, 0, 0.18) + pt(0, 1.2, 'A', 'right') + pt(1.2, 0, 'B', 'below')
    b += r'\draw[dashed,gray] (0,0.18) -- (0,1.2) (0.18,0) -- (1.2,0);'
    b += r'\node[font=\footnotesize] at (0,-1.6) {%s};' % ('卡紙（俯視圖）' if L == 'zh' else 'card (top view)')
    b += r'\draw[thick,%s] (2.8,-0.5) -- (2.8,0.5) node[above,inner sep=2pt] {%s};' % (AR, '北' if L == 'zh' else 'north')
    return b + END


Q.append(sq(W, 1,
    r'一條豎直的長直導線垂直穿過一張水平卡紙，載有向下的電流。下圖是卡紙的俯視圖。A 在導線的正北面，B 在導線的正東面，兩者與導線的距離相等。忽略地球磁場。',
    r'A vertical long straight wire passes perpendicularly through a horizontal card and carries a downward current. The figure is a top view of the card. A is due north of the wire and B is due east of it, at equal distances. Neglect the Earth’s field.',
    [P(1, 2, r'描述卡紙上磁場線的形狀。', r'Describe the shape of the field lines on the card.',
       r'以導線為中心的同心圓（離導線愈遠愈疏）', r'Concentric circles centred on the wire (farther apart farther from the wire)', '1'),
     P(1, 1, r'由上方俯視，磁場線是順時針還是逆時針方向？', r'Seen from above, are the field lines clockwise or anticlockwise?',
       r'順時針（俯視時電流流入卡紙）', r'Clockwise (seen from above, the current flows into the card)', '1A'),
     P(2, 2, r'小指南針分別放在 A 和 B。寫出每個指南針的 N 極所指的方向（北／南／東／西）。', r'Small compasses are placed at A and at B. State the direction in which the N-pole of each compass points (north / south / east / west).',
       r'A：東 \\ B：南', r'A: east \\ B: south', '1A+1A')],
    **figs(f_sqw1)))


# SQW2 易：⊙ 導線截面
def f_sqw2(L):
    b = PIC + outof(0, 0, 0.18) + pt(0, 1.0, 'P', 'right') + pt(1.0, 0, 'Q', 'right') + pt(0, 2.0, 'R', 'right')
    b += r'\draw[dashed,gray] (0,0.18) -- (0,2.0) (0.18,0) -- (1.0,0);'
    b += r'\draw[gray,{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-0.4,0) -- (-0.4,1.0) node[midway,left,inner sep=2pt,text=black] {$r$};'
    b += r'\draw[gray,{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-1.0,0) -- (-1.0,2.0) node[midway,left,inner sep=2pt,text=black] {$2r$};'
    b += r'\draw[gray,very thin] (-1.15,0) -- (-0.2,0) (-0.55,1.0) -- (-0.1,1.0) (-1.15,2.0) -- (-0.1,2.0);'
    return b + END


Q.append(sq(W, 1,
    r'圖中顯示一條垂直於紙面的長直導線的截面，導線載有流出紙面的電流。P 和 Q 與導線的距離都是 $r$，P 在導線上方，Q 在導線右方；R 在導線上方，距離為 $2r$。',
    r'The figure shows the cross-section of a long straight wire perpendicular to the paper, carrying a current out of the paper. P and Q are both at distance $r$ from the wire, P above it and Q to its right; R is above the wire at distance $2r$.',
    [P(2, 2, r'寫出 P 和 Q 的磁場方向（向左／向右／向上／向下）。', r'State the direction of the field at P and at Q (to the left / to the right / upwards / downwards).',
       r'P：向左 \\ Q：向上（磁場線是逆時針方向的圓）', r'P: to the left \\ Q: upwards (the field lines are anticlockwise circles)', '1A+1A'),
     P(1, 1, r'R 的磁場強度是 P 的多少倍？', r'How many times the field strength at P is the field strength at R?',
       r'0.5 倍（$B\propto\dfrac{1}{r}$）', r'0.5 times ($B\propto\dfrac{1}{r}$)', '1A'),
     P(1, 1, r'若電流反向，P 的磁場方向會怎樣？', r'If the current is reversed, what is the direction of the field at P?',
       r'向右', r'To the right', '1A')],
    **figs(f_sqw2)))


# SQW3 易：導線在指南針上方（俯視）
def f_sqw3(L):
    b = PIC + r'\draw[line width=1.4pt] (0,-1.6) -- (0,1.6);'
    b += compass(0, 0, 90, r=0.45)
    b += r'\draw[thick,%s] (0.35,0.75) -- (0.35,1.35) node[right,inner sep=2pt] {$I$};' % AR
    b += r'\node[right,font=\footnotesize,align=left] at (0.6,-1.0) {%s};' % ('導線在指南針上方' if L == 'zh' else 'wire above the compass')
    b += r'\draw[thick,%s] (-1.6,-0.5) -- (-1.6,0.5) node[above,inner sep=2pt] {%s};' % (AR, '北' if L == 'zh' else 'north')
    return b + END


Q.append(sq(W, 1,
    r'一條長直導線沿南北方向水平放置，在一個指南針的正上方（俯視圖如下）。接通電流前，指南針指向北方。導線中的電流由南流向北。',
    r'A long straight wire is placed horizontally north–south directly above a compass (top view below). Before the current is switched on, the compass points north. The current in the wire flows from south to north.',
    [P(1, 2, r'解釋為何接通電流後指南針會偏轉。', r'Explain why the compass deflects when the current is switched on.',
       r'電流產生磁場，與地球磁場合成後合磁場的方向改變，磁針沿合磁場方向排列。', r'The current produces a magnetic field; combined with the Earth’s field, the resultant field changes direction and the needle lines up with it.', '1'),
     P(1, 1, r'指南針的 N 極向東還是向西偏轉？', r'Does the N-pole of the compass turn towards the east or the west?',
       r'向西（電流向北，導線下方的磁場指向西）', r'West (the current is northwards, so the field below the wire points west)', '1A'),
     P(1, 1, r'若電流反向，指南針的 N 極會向哪一方偏轉？', r'If the current is reversed, which way does the N-pole turn?', r'向東', r'East', '1A'),
     P(1, 2, r'若增加電流，偏轉角會怎樣改變？解釋你的答案。', r'If the current is increased, how does the angle of deflection change? Explain your answer.',
       r'偏轉角增大，因為導線的磁場增強，而地球磁場不變。', r'It increases, because the field of the wire becomes stronger while the Earth’s field is unchanged.', '1')],
    **figs(f_sqw3)))

# SQW4 中：計算導線的磁場
I4, r4 = 8.0, 0.050
B4 = MU0 * I4 / (2 * math.pi * r4)


def f_sqw4(L):
    b = PIC + wire_v(0, -1.6, 1.6, up=True) + pt(1.6, 0, 'P', 'right')
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,-0.5) -- (1.6,-0.5) node[midway,below,inner sep=2pt] {5.0 cm};'
    b += r'\draw[gray,very thin] (1.6,-0.05) -- (1.6,-0.65);'
    return b + END


Q.append(sq(W, 2,
    r'一條長直導線放在紙面上，載有 8.0 A 向上的電流。P 是紙面上的一點，在導線右方 5.0 cm 處（如圖）。（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）',
    r'A long straight wire lies on the paper and carries a current of 8.0 A upwards. P is a point on the paper 5.0 cm to the right of the wire (see figure). ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)',
    [P(2, 3, r'求電流在 P 點所產生的磁場強度。', r'Find the field strength produced by the current at P.',
       F(r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{4\pi\times10^{-7}\times8.0}{2\pi\times0.050}$ \\ $=@B@$ T', B=sci(B4, 2)), F(r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{4\pi\times10^{-7}\times8.0}{2\pi\times0.050}$ \\ $=@B@$ T', B=sci(B4, 2)), '1M+1A'),
     P(1, 1, r'寫出 P 點的磁場方向。', r'State the direction of the field at P.', r'入紙', r'Into the paper', '1A'),
     P(1, 2, F(r'在導線右方多遠處，磁場強度是 @b@？', b=TT(B4 / 2, 2)), F(r'At what distance to the right of the wire is the field strength @b@?', b=TT(B4 / 2, 2)),
       r'10 cm（磁場減半，距離加倍）', r'10 cm (half the field, double the distance)', '1A')],
    **figs(f_sqw4)))

# SQW5 中：電子束
Ib, rb = 2.0e-3, 0.030
Bb = MU0 * Ib / (2 * math.pi * rb)


def f_sqw5(L):
    b = PIC + r'\draw[thick,rounded corners=6pt] (-3.0,-0.9) rectangle (3.0,0.9);'
    b += r'\draw[dashed] (-2.6,0) -- (2.6,0);' + r'\draw[thick,%s] (-0.4,0.3) -- (0.4,0.3);' % AR
    b += r'\node[below,inner sep=3pt] at (0,-0.05) {%s};' % ('電子束' if L == 'zh' else 'electron beam')
    b += pt(0.9, 1.9, 'P', 'left')
    b += r'\draw[gray,{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (3.5,0) -- (3.5,1.9) node[midway,right,inner sep=2pt,text=black] {3.0 cm};'
    b += r'\draw[gray,very thin] (0.9,1.9) -- (3.65,1.9) (2.6,0) -- (3.65,0);'
    return b + END


Q.append(sq(W, 2,
    r'在一支真空管內，一束電子沿紙面向右運動，形成 2.0 mA 的電流。P 是紙面上的一點，在電子束上方 3.0 cm 處（如圖）。把電子束當作長直導線。（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）',
    r'In a vacuum tube, a beam of electrons moves to the right along the paper, forming a current of 2.0 mA. P is a point on the paper 3.0 cm above the beam (see figure). Treat the beam as a long straight wire. ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)',
    [P(1, 1, r'寫出電子束所形成的電流的方向。', r'State the direction of the current formed by the electron beam.', r'向左（與電子運動方向相反）', r'To the left (opposite to the motion of the electrons)', '1A'),
     P(1, 1, r'寫出電子束在 P 點所產生的磁場方向。', r'State the direction of the field produced by the beam at P.', r'入紙', r'Into the paper', '1A'),
     P(2, 3, r'求電子束在 P 點所產生的磁場強度。', r'Find the field strength produced by the beam at P.',
       F(r'$B=\dfrac{4\pi\times10^{-7}\times2.0\times10^{-3}}{2\pi\times0.030}$ \\ $=@B@$ T', B=sci(Bb)), F(r'$B=\dfrac{4\pi\times10^{-7}\times2.0\times10^{-3}}{2\pi\times0.030}$ \\ $=@B@$ T', B=sci(Bb)), '1M+1A'),
     P(1, 1, r'若改為一束向右運動的質子，P 點的磁場方向是甚麼？', r'If the beam is replaced by a beam of protons moving to the right, what is the direction of the field at P?', r'出紙', r'Out of the paper', '1A')],
    **figs(f_sqw5)))

# SQW6 中：實驗室天花板內的直流電纜
I6, h6, Be6 = 300, 2.5, 3.8e-5
B6 = MU0 * I6 / (2 * math.pi * h6)
t6 = math.degrees(math.atan(B6 / Be6))
Q.append(sq(W, 2,
    F(r'一條長直流電纜沿南北方向藏在實驗室的天花板內，比實驗桌高 2.5 m，載有由南流向北的 300 A 電流。地球磁場的水平分量是 @b@，指向北方。（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）', b=TT(Be6, 2)),
    F(r'A long DC cable runs north–south inside the ceiling of a laboratory, 2.5 m above a bench, carrying a current of 300 A from south to north. The horizontal component of the Earth’s field is @b@, pointing north. ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)', b=TT(Be6, 2)),
    [P(2, 3, r'求電纜在其正下方實驗桌上所產生的磁場強度。', r'Find the field strength produced by the cable on the bench directly below it.',
       F(r'$B=\dfrac{4\pi\times10^{-7}\times300}{2\pi\times2.5}$ \\ $=@B@$ T', B=sci(B6, 2)), F(r'$B=\dfrac{4\pi\times10^{-7}\times300}{2\pi\times2.5}$ \\ $=@B@$ T', B=sci(B6, 2)), '1M+1A'),
     P(1, 1, r'寫出該磁場的方向。', r'State the direction of this field.', r'向西', r'West', '1A'),
     P(2, 3, r'一個指南針放在該處的實驗桌上。求指南針的 N 極所指的方向。', r'A compass is placed on the bench there. Find the direction in which its N-pole points.',
       F(r'$\tan\theta=\dfrac{@a@}{@b@}$，$\theta=@t@^\circ$ \\ 北偏西 $@t@^\circ$', a=sci(B6, 2), b=sci(Be6, 2), t=sf(t6)),
       F(r'$\tan\theta=\dfrac{@a@}{@b@}$, $\theta=@t@^\circ$ \\ $@t@^\circ$ west of north', a=sci(B6, 2), b=sci(Be6, 2), t=sf(t6)), '1M+1A')]))

# SQW7 中：數據顯示 B ∝ 1/r
R7 = [2, 3, 4, 5, 6]
B7 = [60.3, 39.8, 30.1, 23.9, 20.0]
BR = [b * r for b, r in zip(B7, R7)]
avg = sum(BR) / 5
I7 = 2 * math.pi * avg * 1e-6 * 1e-2 / MU0
TBL_W7 = [[('與導線的距離 $r$ / cm', 'Distance from wire $r$ / cm')] + [str(r) for r in R7],
          [(r'$B$ / $\mu$T', r'$B$ / $\mu$T')] + ['%.1f' % b for b in B7]]
Q.append(sq(W, 2,
    r'下表列出一條載有穩定電流的長直導線在不同距離 $r$ 處所產生的磁場強度 $B$（已扣除地球磁場的影響）。',
    r'The table lists the field strength $B$ produced by a long straight wire carrying a steady current at different distances $r$ (the effect of the Earth’s field has been removed).',
    [P(2, 3, r'利用表中數據證明 $B$ 與 $r$ 成反比。', r'Use the data to show that $B$ is inversely proportional to $r$.',
       F(r'計算 $Br$：@a@、@b@、@c@、@d@、@e@（單位 $\mu$T cm） \\ $Br$ 差不多不變（約 120 $\mu$T cm），所以 $B\propto\dfrac{1}{r}$', a=sf(BR[0], 3), b=sf(BR[1], 3), c=sf(BR[2], 3), d=sf(BR[3], 3), e=sf(BR[4], 3)),
       F(r'Calculate $Br$: @a@, @b@, @c@, @d@, @e@ (in $\mu$T cm) \\ $Br$ is almost constant (about 120 $\mu$T cm), so $B\propto\dfrac{1}{r}$', a=sf(BR[0], 3), b=sf(BR[1], 3), c=sf(BR[2], 3), d=sf(BR[3], 3), e=sf(BR[4], 3)), '1M+1A'),
     P(2, 3, r'求導線中的電流。（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）', r'Find the current in the wire. ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)',
       F(r'$Br=\dfrac{\mu_0I}{2\pi}$，$Br=120$ $\mu$T cm $=1.20\times10^{-6}$ T m \\ $I=\dfrac{2\pi\times1.20\times10^{-6}}{4\pi\times10^{-7}}=@I@$ A', I=sf(I7, 2)),
       F(r'$Br=\dfrac{\mu_0I}{2\pi}$, with $Br=120$ $\mu$T cm $=1.20\times10^{-6}$ T m \\ $I=\dfrac{2\pi\times1.20\times10^{-6}}{4\pi\times10^{-7}}=@I@$ A', I=sf(I7, 2)), '1M+1A'),
     P(1, 1, r'預測距離導線 8.0 cm 處的磁場強度。', r'Predict the field strength at 8.0 cm from the wire.', r'$\dfrac{120}{8.0}=15$ $\mu$T', r'$\dfrac{120}{8.0}=15$ $\mu$T', '1A')],
    **figs(tbl, TBL_W7, [4.0, 1.1, 1.1, 1.1, 1.1, 1.1])))
assert abs(avg - 120) < 0.5 and sf(I7, 2) == '6.0'

# SQW8 中：由偏轉角求電流
th8, Be8, r8 = 50, 3.6e-5, 0.020
Bw8 = Be8 * math.tan(math.radians(th8))
I8 = 2 * math.pi * r8 * Bw8 / MU0


def f_sqw8(L):
    b = PIC + r'\draw[fill=gray!15] (-2.2,-0.25) rectangle (2.2,0);'
    b += r'\draw[thick] (-0.5,0) rectangle (0.5,0.2);'
    b += outof(0, 1.0, 0.16)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (1.0,0.2) -- (1.0,1.0) node[midway,right,inner sep=2pt] {2.0 cm};'
    b += r'\draw[gray,very thin] (0.16,1.0) -- (1.15,1.0) (0.5,0.2) -- (1.15,0.2);'
    b += r'\node[left,inner sep=3pt] at (-0.5,0.1) {%s};' % ('指南針' if L == 'zh' else 'compass')
    b += r'\node[left,inner sep=3pt] at (-0.2,1.0) {%s};' % ('導線' if L == 'zh' else 'wire')
    return b + END


Q.append(sq(W, 2,
    F(r'一條長直導線沿南北方向水平放置，在一個指南針正上方 2.0 cm 處。圖為由北向南望的側視圖，導線中的電流由南流向北（流出紙面）。接通電流後，指南針的 N 極轉到北偏西 @t@。地球磁場的水平分量是 @b@。（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）', t=ang(th8, 2), b=TT(Be8, 2)),
    F(r'A long straight wire is placed horizontally north–south 2.0 cm directly above a compass. The figure is a side view looking from north to south; the current flows from south to north (out of the paper). With the current on, the N-pole of the compass turns to @t@ west of north. The horizontal component of the Earth’s field is @b@. ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)', t=ang(th8, 2), b=TT(Be8, 2)),
    [P(1, 2, r'解釋為何指南針向西偏轉。', r'Explain why the compass turns towards the west.',
       r'導線在其下方所產生的磁場指向西方，與指向北方的地球磁場合成後，合磁場偏向西方。', r'The field produced by the wire below it points west; combined with the Earth’s field (north), the resultant is turned towards the west.', '1'),
     P(2, 3, r'求導線在指南針處所產生的磁場強度。', r'Find the field strength produced by the wire at the compass.',
       F(r'$B_w=B_E\tan@t@^\circ=@b@\times\tan@t@^\circ$ \\ $=@w@$ T', t=th8, b=sci(Be8, 2), w=sci(Bw8)), F(r'$B_w=B_E\tan@t@^\circ=@b@\times\tan@t@^\circ$ \\ $=@w@$ T', t=th8, b=sci(Be8, 2), w=sci(Bw8)), '1M+1A'),
     P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
       F(r'$I=\dfrac{2\pi rB_w}{\mu_0}=\dfrac{2\pi\times0.020\times@w@}{4\pi\times10^{-7}}$ \\ $=@I@$ A', w=sci(Bw8), I=sf(I8)), F(r'$I=\dfrac{2\pi rB_w}{\mu_0}=\dfrac{2\pi\times0.020\times@w@}{4\pi\times10^{-7}}$ \\ $=@I@$ A', w=sci(Bw8), I=sf(I8)), '1M+1A')],
    **figs(f_sqw8)))

# SQH9 難：豎直導線與地球磁場的中性點
I9, Be9 = 5.0, 4.0e-5
r9 = MU0 * I9 / (2 * math.pi * Be9)
B9c = MU0 * I9 / (2 * math.pi * 0.010)


def f_sqw9(L):
    b = PIC + r'\draw[thick] (-2.4,-1.6) rectangle (2.4,1.6);' + outof(0, 0, 0.17)
    b += r'\node[font=\footnotesize] at (0,-1.25) {%s};' % ('卡紙（俯視圖）' if L == 'zh' else 'card (top view)')
    b += r'\draw[thick,%s] (3.2,-0.5) -- (3.2,0.5) node[above,inner sep=2pt] {%s};' % (AR, '北' if L == 'zh' else 'north')
    return b + END


Q.append(sq(W, 3,
    F(r'一條豎直的長直導線垂直穿過一張水平卡紙，載有 5.0 A 向上的電流（俯視圖中流出紙面）。地球磁場的水平分量是 @b@，指向北方。（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）', b=TT(Be9, 2)),
    F(r'A vertical long straight wire passes perpendicularly through a horizontal card and carries an upward current of 5.0 A (out of the paper in the top view). The horizontal component of the Earth’s field is @b@, pointing north. ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)', b=TT(Be9, 2)),
    [P(1, 1, r'寫出導線在其正西面各點所產生的磁場方向。', r'State the direction of the field produced by the wire at points due west of it.', r'向南', r'South', '1A'),
     P(3, 4, r'卡紙上有一個中性點。寫出它在導線的哪一面，並求它與導線的距離。', r'There is a neutral point on the card. State on which side of the wire it lies and find its distance from the wire.',
       F(r'正西面（導線的磁場向南，與地球磁場相反） \\ $\dfrac{\mu_0I}{2\pi r}=B_E$ \\ $r=\dfrac{4\pi\times10^{-7}\times5.0}{2\pi\times@b@}=@r@$ m', b=sci(Be9, 2), r=sf(r9, 2)),
       F(r'Due west (the wire’s field points south, opposite to the Earth’s field) \\ $\dfrac{\mu_0I}{2\pi r}=B_E$ \\ $r=\dfrac{4\pi\times10^{-7}\times5.0}{2\pi\times@b@}=@r@$ m', b=sci(Be9, 2), r=sf(r9, 2)), '1A+1M+1A'),
     P(2, 3, r'一個指南針放在導線正西面 1.0 cm 處。它的 N 極指向哪一方？解釋你的答案。', r'A compass is placed 1.0 cm due west of the wire. Which way does its N-pole point? Explain your answer.',
       F(r'導線在該處的磁場 $=@B@$ T，大於地球磁場 \\ 合磁場指向南方，所以 N 極指向南方', B=sci(B9c, 2)), F(r'The wire’s field there $=@B@$ T, greater than the Earth’s field \\ The resultant points south, so the N-pole points south', B=sci(B9c, 2)), '1M+1A')],
    **figs(f_sqw9)))
assert sf(r9, 2) == '0.025'

# SQH10 難：地底電纜
I10, d10, x10 = 600, 1.2, 0.9
r10 = math.hypot(d10, x10)
BP, BQ = MU0 * I10 / (2 * math.pi * d10), MU0 * I10 / (2 * math.pi * r10)
a10 = math.degrees(math.atan(x10 / d10))


def f_sqw10(L):
    b = PIC + r'\fill[gray!15] (-1.2,-2.6) rectangle (4.2,0); \draw[thick] (-1.2,0) -- (4.2,0);'
    b += outof(0, -2.0, 0.17) + r'\node[below,inner sep=3pt] at (0,-2.17) {C};'
    b += pt(0, 0, 'P', 'above') + pt(1.5, 0, 'Q', 'above')
    b += r'\draw[dashed] (0,-1.83) -- (0,0) (0.12,-1.88) -- (1.5,0);'
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-0.6,-2.0) -- (-0.6,0) node[midway,left,inner sep=2pt] {1.2 m};'
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0.55) -- (1.5,0.55) node[midway,above,inner sep=2pt] {0.9 m};'
    b += r'\draw[gray,very thin] (-0.75,-2.0) -- (-0.2,-2.0) (0,0.15) -- (0,0.7) (1.5,0.15) -- (1.5,0.7);'
    b += r'\node[right,font=\footnotesize] at (2.0,-0.4) {%s};' % ('地面' if L == 'zh' else 'ground')
    return b + END


Q.append(sq(W, 3,
    r'一條長直流電纜 C 水平埋在地底 1.2 m 深處，載有 600 A 的電流。圖為電纜的截面圖，電流流出紙面。P 是地面上位於電纜正上方的一點，Q 是地面上離 P 0.9 m 的一點。（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）',
    r'A long DC cable C is buried horizontally 1.2 m underground and carries a current of 600 A. The figure is a cross-section with the current out of the paper. P is a point on the ground directly above the cable and Q is a point on the ground 0.9 m from P. ($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)',
    [P(1, 2, r'求電纜在 P 點所產生的磁場強度。', r'Find the field strength produced by the cable at P.',
       F(r'$B=\dfrac{4\pi\times10^{-7}\times600}{2\pi\times1.2}=@B@$ T', B=sci(BP, 2)), F(r'$B=\dfrac{4\pi\times10^{-7}\times600}{2\pi\times1.2}=@B@$ T', B=sci(BP, 2)), '1A'),
     P(2, 3, r'求電纜在 Q 點所產生的磁場強度。', r'Find the field strength produced by the cable at Q.',
       F(r'$CQ=\sqrt{1.2^2+0.9^2}=1.5$ m \\ $B=\dfrac{4\pi\times10^{-7}\times600}{2\pi\times1.5}=@B@$ T', B=sci(BQ, 2)), F(r'$CQ=\sqrt{1.2^2+0.9^2}=1.5$ m \\ $B=\dfrac{4\pi\times10^{-7}\times600}{2\pi\times1.5}=@B@$ T', B=sci(BQ, 2)), '1M+1A'),
     P(2, 3, r'Q 點的磁場方向與 CQ 垂直。求 Q 點的磁場與水平地面的夾角，並說明磁場斜向上還是斜向下。', r'The field at Q is perpendicular to CQ. Find the angle between the field at Q and the horizontal ground, and state whether it slopes upwards or downwards.',
       F(r'CQ 與豎直的夾角 $=\tan^{-1}\dfrac{0.9}{1.2}=@a@^\circ$，所以磁場與水平的夾角也是 $@a@^\circ$ \\ 磁場線是逆時針方向的圓，Q 點的磁場指向左上方，即斜向上', a=sf(a10)),
       F(r'The angle between CQ and the vertical $=\tan^{-1}\dfrac{0.9}{1.2}=@a@^\circ$, so the field makes $@a@^\circ$ with the horizontal \\ The field lines are anticlockwise circles, so at Q the field points up to the left, i.e. sloping upwards', a=sf(a10)), '1A+1A')],
    **figs(f_sqw10)))

# =====================================================================
# S：短計算（20 題：磁鐵 13［易 4、中 7、難 2］；導線 7［易 2、中 3、難 2］）
# =====================================================================
MUZ = r'（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）'
MUE = r'($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)'

# S1 易
a, b = 3.0e-5, 3.8e-5
Q.append(s(M, 1, 2, 3,
    F(r'在桌面上的 P 點，一枚棒磁鐵所產生的磁場是 @a@，指向北方；地球磁場的水平分量是 @b@，指向北方。求 P 點的合磁場。若把磁鐵掉轉方向（磁場大小不變），合磁場變為多少？', a=TT(a, 2), b=TT(b, 2)),
    F(r'At point P on a table, the field due to a bar magnet is @a@ pointing north, and the horizontal component of the Earth’s field is @b@ pointing north. Find the resultant field at P. If the magnet is turned round (same field magnitude), what does the resultant become?', a=TT(a, 2), b=TT(b, 2)),
    F(r'同向：$@a@+@b@=@s@$ T，指向北方 \quad 1A\\反向：$@b@-@a@=@d@$ T，指向北方 \quad 1A', a=sci(a, 2), b=sci(b, 2), s=sci(a + b, 2), d=sci(b - a, 2)),
    F(r'Same direction: $@a@+@b@=@s@$ T north \quad 1A\\Opposite: $@b@-@a@=@d@$ T north \quad 1A', a=sci(a, 2), b=sci(b, 2), s=sci(a + b, 2), d=sci(b - a, 2))))

# S2 易
a, b = 2.2e-5, 3.8e-5
Q.append(s(M, 1, 2, 3,
    F(r'在某點，一枚棒磁鐵所產生的磁場是 @a@，指向東方；地球磁場的水平分量是 @b@，指向北方。求該點合磁場（水平）的大小。', a=TT(a, 2), b=TT(b, 2)),
    F(r'At a point, the field due to a bar magnet is @a@ pointing east, and the horizontal component of the Earth’s field is @b@ pointing north. Find the magnitude of the resultant (horizontal) field there.', a=TT(a, 2), b=TT(b, 2)),
    F(r'兩者互相垂直：$B=\sqrt{(@a@)^2+(@b@)^2}$ \quad 1M\\$=@B@$ T \quad 1A', a=sci(a, 2), b=sci(b, 2), B=sci(math.hypot(a, b))),
    F(r'They are perpendicular: $B=\sqrt{(@a@)^2+(@b@)^2}$ \quad 1M\\$=@B@$ T \quad 1A', a=sci(a, 2), b=sci(b, 2), B=sci(math.hypot(a, b)))))

# S3 易
h, v = 3.0e-5, 4.0e-5
dp = math.degrees(math.atan(v / h))
Q.append(s(M, 1, 2, 3,
    F(r'在某地，地球磁場的水平分量是 @h@，豎直分量是 @v@（向下）。求地球磁場與水平的夾角。', h=TT(h, 2), v=TT(v, 2)),
    F(r'At a place, the horizontal component of the Earth’s field is @h@ and the vertical component is @v@ (downwards). Find the angle between the Earth’s field and the horizontal.', h=TT(h, 2), v=TT(v, 2)),
    F(r'$\tan\delta=\dfrac{@v@}{@h@}$ \quad 1M\\$\delta=@d@^\circ$ \quad 1A', v=sci(v, 2), h=sci(h, 2), d=sf(dp)),
    F(r'$\tan\delta=\dfrac{@v@}{@h@}$ \quad 1M\\$\delta=@d@^\circ$ \quad 1A', v=sci(v, 2), h=sci(h, 2), d=sf(dp))))

# S4 易
a, b = 1.5e-5, 3.6e-5
t = math.degrees(math.atan(a / b))
Q.append(s(M, 1, 2, 3,
    F(r'一個指南針附近有一枚棒磁鐵，磁鐵在指南針處所產生的磁場是 @a@，指向西方。地球磁場的水平分量是 @b@，指向北方。求指南針的 N 極所指的方向。', a=TT(a, 2), b=TT(b, 2)),
    F(r'A bar magnet near a compass produces a field of @a@ pointing west at the compass. The horizontal component of the Earth’s field is @b@ pointing north. Find the direction in which the N-pole of the compass points.', a=TT(a, 2), b=TT(b, 2)),
    F(r'$\tan\theta=\dfrac{@a@}{@b@}$ \quad 1M\\$\theta=@t@^\circ$，即北偏西 $@t@^\circ$ \quad 1A', a=sci(a, 2), b=sci(b, 2), t=sf(t)),
    F(r'$\tan\theta=\dfrac{@a@}{@b@}$ \quad 1M\\$\theta=@t@^\circ$, i.e. $@t@^\circ$ west of north \quad 1A', a=sci(a, 2), b=sci(b, 2), t=sf(t))))

# S5 中
h, dp = 3.4e-5, 40
v, tot = h * math.tan(math.radians(dp)), h / math.cos(math.radians(dp))
Q.append(s(M, 2, 3, 4,
    F(r'在某地，地球磁場的水平分量是 @h@，地球磁場與水平的夾角是 @d@（向下）。求地球磁場的豎直分量及地球磁場強度。', h=TT(h, 2), d=ang(dp, 2)),
    F(r'At a place, the horizontal component of the Earth’s field is @h@ and the field makes @d@ with the horizontal (downwards). Find the vertical component of the Earth’s field and the Earth’s field strength.', h=TT(h, 2), d=ang(dp, 2)),
    F(r'$B_v=B_h\tan40^\circ$ \quad 1M\\$=@v@$ T \quad 1A\\$B=\dfrac{B_h}{\cos40^\circ}=@t@$ T \quad 1A', v=sci(v), t=sci(tot)),
    F(r'$B_v=B_h\tan40^\circ$ \quad 1M\\$=@v@$ T \quad 1A\\$B=\dfrac{B_h}{\cos40^\circ}=@t@$ T \quad 1A', v=sci(v), t=sci(tot))))

# S6 中
b, t = 3.8e-5, 25
m = b * math.tan(math.radians(t))
Q.append(s(M, 2, 2, 3,
    F(r'一個揚聲器放在書桌上的指南針旁邊，指南針的 N 極由北方轉到北偏東 @t@。揚聲器的磁鐵在指南針處所產生的磁場指向東方。地球磁場的水平分量是 @b@。求揚聲器磁鐵在指南針處所產生的磁場。', t=ang(t, 2), b=TT(b, 2)),
    F(r'A loudspeaker is placed beside a compass on a desk, and the N-pole of the compass turns from north to @t@ east of north. The field due to the loudspeaker magnet at the compass points east. The horizontal component of the Earth’s field is @b@. Find the field due to the loudspeaker magnet at the compass.', t=ang(t, 2), b=TT(b, 2)),
    F(r'$\tan25^\circ=\dfrac{B_m}{@b@}$ \quad 1M\\$B_m=@m@$ T \quad 1A', b=sci(b, 2), m=sci(m)),
    F(r'$\tan25^\circ=\dfrac{B_m}{@b@}$ \quad 1M\\$B_m=@m@$ T \quad 1A', b=sci(b, 2), m=sci(m))))

# S7 中
B5, be = 2.4e-4, 4.0e-5
d7 = 5.0 * (B5 / be) ** (1 / 3)
Q.append(s(M, 2, 3, 4,
    F(r'在一條通過棒磁鐵中心的直線上，磁鐵的磁場方向與地球磁場的水平分量 (@e@) 相反，而磁鐵的磁場強度與距磁鐵中心的距離的立方成反比。在距離 5.0 cm 處，磁鐵的磁場是 @b@。求中性點與磁鐵中心的距離。', e=TT(be, 2), b=TT(B5, 2)),
    F(r'Along a line through the centre of a bar magnet, the magnet’s field is opposite to the horizontal component of the Earth’s field (@e@), and the magnet’s field strength is inversely proportional to the cube of the distance from the centre. At 5.0 cm the magnet’s field is @b@. Find the distance of the neutral point from the centre of the magnet.', e=TT(be, 2), b=TT(B5, 2)),
    F(r'中性點處磁鐵的磁場 $=@e@$ T \quad 1M\\$Bd^3$ 不變：$@b@\times5.0^3=@e@\times d^3$ \quad 1M\\$d=@d@$ cm \quad 1A', e=sci(be, 2), b=sci(B5, 2), d=sf(d7)),
    F(r'At the neutral point the magnet’s field $=@e@$ T \quad 1M\\$Bd^3$ is constant: $@b@\times5.0^3=@e@\times d^3$ \quad 1M\\$d=@d@$ cm \quad 1A', e=sci(be, 2), b=sci(B5, 2), d=sf(d7))))

# S8 中
x, y, e = 5.2e-5, 3.1e-5, 3.8e-5
r8 = y + e - x
Q.append(s(M, 2, 2, 3,
    F(r'在桌面上的 P 點，磁鐵 X 所產生的磁場是 @x@，指向南方；磁鐵 Y 所產生的磁場是 @y@，指向北方；地球磁場的水平分量是 @e@，指向北方。求 P 點的合磁場。', x=TT(x, 2), y=TT(y, 2), e=TT(e, 2)),
    F(r'At point P on a table, magnet X produces a field of @x@ pointing south, magnet Y produces @y@ pointing north, and the horizontal component of the Earth’s field is @e@ pointing north. Find the resultant field at P.', x=TT(x, 2), y=TT(y, 2), e=TT(e, 2)),
    F(r'取向北為正：$@y@+@e@-@x@$ \quad 1M\\$=@r@$ T，指向北方 \quad 1A', x=sci(x, 2), y=sci(y, 2), e=sci(e, 2), r=sci(r8, 2)),
    F(r'Taking north as positive: $@y@+@e@-@x@$ \quad 1M\\$=@r@$ T north \quad 1A', x=sci(x, 2), y=sci(y, 2), e=sci(e, 2), r=sci(r8, 2))))

# S9 中
bt, dp, m = 4.8e-5, 35, 2.0e-5
bh = bt * math.cos(math.radians(dp))
t9 = math.degrees(math.atan(m / bh))
Q.append(s(M, 2, 3, 4,
    F(r'在某地，地球磁場強度是 @b@，與水平成 @d@ 並向下傾斜，其水平分量指向北方。一枚棒磁鐵在該處一個水平指南針所產生的磁場是 @m@，指向西方。求指南針的 N 極所指的方向。', b=TT(bt, 2), d=ang(dp, 2), m=TT(m, 2)),
    F(r'At a place, the Earth’s field is @b@ directed at @d@ below the horizontal, with its horizontal component pointing north. A bar magnet produces a field of @m@ pointing west at a horizontal compass there. Find the direction in which the N-pole of the compass points.', b=TT(bt, 2), d=ang(dp, 2), m=TT(m, 2)),
    F(r'$B_h=@b@\times\cos35^\circ=@h@$ T \quad 1M\\$\tan\theta=\dfrac{@m@}{@h@}$ \quad 1M\\$\theta=@t@^\circ$，北偏西 $@t@^\circ$ \quad 1A', b=sci(bt, 2), h=sci(bh), m=sci(m, 2), t=sf(t9)),
    F(r'$B_h=@b@\times\cos35^\circ=@h@$ T \quad 1M\\$\tan\theta=\dfrac{@m@}{@h@}$ \quad 1M\\$\theta=@t@^\circ$, i.e. $@t@^\circ$ west of north \quad 1A', b=sci(bt, 2), h=sci(bh), m=sci(m, 2), t=sf(t9))))

# S10 中
F1, F2 = 0.015 * 9.81, 0.025 * 9.81
Q.append(s(M, 2, 2, 3,
    r'一個質量為 15 g 的環形磁鐵套在豎直木棒上，浮在另一個環形磁鐵上方並保持靜止。求它所受的磁力。若在它上面再放一個 10 g 的砝碼，它下降一點後再次靜止，求此時它所受的磁力。（取 $g=9.81$ m s$^{-2}$，忽略摩擦）',
    r'A ring magnet of mass 15 g on a vertical wooden rod floats at rest above another ring magnet. Find the magnetic force on it. A 10 g mass is then placed on it; it moves down a little and comes to rest again. Find the magnetic force on it now. (Take $g=9.81$ m s$^{-2}$; neglect friction.)',
    F(r'磁力 $=$ 重量 $=0.015\times9.81=@a@$ N（向上） \quad 1A\\$0.025\times9.81=@b@$ N（向上） \quad 1A', a=sf(F1), b=sf(F2)),
    F(r'Magnetic force $=$ weight $=0.015\times9.81=@a@$ N (upwards) \quad 1A\\$0.025\times9.81=@b@$ N (upwards) \quad 1A', a=sf(F1), b=sf(F2))))

# S11 中
B11 = 8.0 * (2.0 / 5.0) ** 2
Q.append(s(M, 2, 2, 3,
    r'在一枚強力磁鐵的極面附近，磁場強度與距離的平方成反比。在距離 2.0 cm 處，磁場強度是 8.0 mT。求距離 5.0 cm 處的磁場強度。',
    r'Near the pole face of a strong magnet, the field strength is inversely proportional to the square of the distance. At 2.0 cm the field strength is 8.0 mT. Find the field strength at 5.0 cm.',
    F(r'$B=8.0\times\left(\dfrac{2.0}{5.0}\right)^2$ \quad 1M\\$=@B@$ mT \quad 1A', B=sf(B11)),
    F(r'$B=8.0\times\left(\dfrac{2.0}{5.0}\right)^2$ \quad 1M\\$=@B@$ mT \quad 1A', B=sf(B11))))

# S12 難
e, t = 3.8e-5, 40
m12 = e * math.tan(math.radians(t))
t2 = math.degrees(math.atan(m12 / 2 / e))
Q.append(s(M, 3, 3, 4,
    F(r'一枚棒磁鐵在指南針處產生指向西方的磁場，令指南針的 N 極指向北偏西 @t@。地球磁場的水平分量是 @e@。求磁鐵在指南針處的磁場。若移動磁鐵令該磁場減半（方向不變），指南針的 N 極會指向哪一方？', t=ang(t, 2), e=TT(e, 2)),
    F(r'A bar magnet produces a westward field at a compass, so that the N-pole of the compass points @t@ west of north. The horizontal component of the Earth’s field is @e@. Find the field of the magnet at the compass. If the magnet is moved so that this field is halved (same direction), in which direction does the N-pole point?', t=ang(t, 2), e=TT(e, 2)),
    F(r'$B_m=@e@\times\tan40^\circ=@m@$ T \quad 1A\\$\tan\theta=\dfrac{@h@}{@e@}$ \quad 1M\\$\theta=@t@^\circ$，北偏西 $@t@^\circ$ \quad 1A', e=sci(e, 2), m=sci(m12), h=sci(m12 / 2), t=sf(t2)),
    F(r'$B_m=@e@\times\tan40^\circ=@m@$ T \quad 1A\\$\tan\theta=\dfrac{@h@}{@e@}$ \quad 1M\\$\theta=@t@^\circ$, i.e. $@t@^\circ$ west of north \quad 1A', e=sci(e, 2), m=sci(m12), h=sci(m12 / 2), t=sf(t2))))

# S13 難
m, e = 3.0e-5, 3.8e-5
n13 = e - m * math.cos(math.radians(45))
e13 = m * math.sin(math.radians(45))
R13 = math.hypot(n13, e13)
t13 = math.degrees(math.atan(e13 / n13))
Q.append(s(M, 3, 3, 4,
    F(r'在桌面上的 P 點，一枚棒磁鐵所產生的磁場是 @m@，指向東南方（南偏東 $45^\circ$）；地球磁場的水平分量是 @e@，指向北方。求 P 點合磁場的大小和方向。', m=TT(m, 2), e=TT(e, 2)),
    F(r'At point P on a table, the field due to a bar magnet is @m@ pointing south-east ($45^\circ$ east of south), and the horizontal component of the Earth’s field is @e@ pointing north. Find the magnitude and direction of the resultant field at P.', m=TT(m, 2), e=TT(e, 2)),
    F(r'向北分量 $=@e@-@m@\cos45^\circ=@n@$ T；向東分量 $=@m@\sin45^\circ=@x@$ T \quad 1M\\$B=\sqrt{(@n@)^2+(@x@)^2}=@R@$ T \quad 1A\\$\tan\theta=\dfrac{@x@}{@n@}$，北偏東 $@t@^\circ$ \quad 1A',
      e=sci(e, 2), m=sci(m, 2), n=sci(n13), x=sci(e13), R=sci(R13), t=sf(t13)),
    F(r'Northward component $=@e@-@m@\cos45^\circ=@n@$ T; eastward component $=@m@\sin45^\circ=@x@$ T \quad 1M\\$B=\sqrt{(@n@)^2+(@x@)^2}=@R@$ T \quad 1A\\$\tan\theta=\dfrac{@x@}{@n@}$: $@t@^\circ$ east of north \quad 1A',
      e=sci(e, 2), m=sci(m, 2), n=sci(n13), x=sci(e13), R=sci(R13), t=sf(t13))))

# ---------------- 導線 ----------------
# SW1 易
B = MU0 * 15 / (2 * math.pi * 0.060)
Q.append(s(W, 1, 2, 3,
    r'一條長直導線載有 15 A 的電流。求距離導線 6.0 cm 處的磁場強度。' + MUZ,
    r'A long straight wire carries a current of 15 A. Find the field strength at 6.0 cm from the wire. ' + MUE,
    F(r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{4\pi\times10^{-7}\times15}{2\pi\times0.060}$ \quad 1M\\$=@B@$ T \quad 1A', B=sci(B, 2)),
    F(r'$B=\dfrac{\mu_0I}{2\pi r}=\dfrac{4\pi\times10^{-7}\times15}{2\pi\times0.060}$ \quad 1M\\$=@B@$ T \quad 1A', B=sci(B, 2))))

# SW2 易
I = 2 * math.pi * 0.020 * 40e-6 / MU0
Q.append(s(W, 1, 2, 3,
    r'在距離一條長直導線 2.0 cm 處，導線中的電流所產生的磁場強度是 40 $\mu$T。求導線中的電流。' + MUZ,
    r'At 2.0 cm from a long straight wire, the field produced by the current in it is 40 $\mu$T. Find the current in the wire. ' + MUE,
    F(r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi\times0.020\times40\times10^{-6}}{4\pi\times10^{-7}}$ \quad 1M\\$=@I@$ A \quad 1A', I=sf(I, 2)),
    F(r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi\times0.020\times40\times10^{-6}}{4\pi\times10^{-7}}$ \quad 1M\\$=@I@$ A \quad 1A', I=sf(I, 2))))

# SW3 中
r = MU0 * 7.5 / (2 * math.pi * 2.0e-5)
Q.append(s(W, 2, 2, 3,
    r'一條長直導線載有 7.5 A 的電流。在距離導線多遠處，電流所產生的磁場強度是 $2.0\times10^{-5}$ T？' + MUZ,
    r'A long straight wire carries a current of 7.5 A. At what distance from the wire is the field produced by the current $2.0\times10^{-5}$ T? ' + MUE,
    F(r'$r=\dfrac{\mu_0I}{2\pi B}=\dfrac{4\pi\times10^{-7}\times7.5}{2\pi\times2.0\times10^{-5}}$ \quad 1M\\$=@r@$ m（7.5 cm） \quad 1A', r=sf(r, 2)),
    F(r'$r=\dfrac{\mu_0I}{2\pi B}=\dfrac{4\pi\times10^{-7}\times7.5}{2\pi\times2.0\times10^{-5}}$ \quad 1M\\$=@r@$ m (7.5 cm) \quad 1A', r=sf(r, 2))))

# SW4 中
B4n = 3.0e-5 * 1.5 * 4.0 / 9.0
Q.append(s(W, 2, 2, 3,
    r'在距離一條長直導線 4.0 cm 處，磁場強度是 $3.0\times10^{-5}$ T。若導線中的電流增至原來的 1.5 倍，求距離導線 9.0 cm 處的磁場強度。',
    r'At 4.0 cm from a long straight wire the field strength is $3.0\times10^{-5}$ T. If the current in the wire is increased to 1.5 times its original value, find the field strength at 9.0 cm from the wire.',
    F(r'$B\propto\dfrac{I}{r}$：$B=3.0\times10^{-5}\times1.5\times\dfrac{4.0}{9.0}$ \quad 1M\\$=@B@$ T \quad 1A', B=sci(B4n, 2)),
    F(r'$B\propto\dfrac{I}{r}$: $B=3.0\times10^{-5}\times1.5\times\dfrac{4.0}{9.0}$ \quad 1M\\$=@B@$ T \quad 1A', B=sci(B4n, 2))))

# SW5 中
I5 = 2 * math.pi * 0.020 * 1.5e-4 / MU0
B5w = 1.5e-4 * 2.0 / 6.0
Q.append(s(W, 2, 3, 4,
    r'在距離一條長直導線 2.0 cm 處，磁場強度是 $1.5\times10^{-4}$ T。求導線中的電流，以及距離導線 6.0 cm 處的磁場強度。' + MUZ,
    r'At 2.0 cm from a long straight wire the field strength is $1.5\times10^{-4}$ T. Find the current in the wire and the field strength at 6.0 cm from the wire. ' + MUE,
    F(r'$I=\dfrac{2\pi\times0.020\times1.5\times10^{-4}}{4\pi\times10^{-7}}$ \quad 1M\\$=@I@$ A \quad 1A\\6.0 cm 處：$B=1.5\times10^{-4}\times\dfrac{2.0}{6.0}=@B@$ T \quad 1A', I=sf(I5, 2), B=sci(B5w, 2)),
    F(r'$I=\dfrac{2\pi\times0.020\times1.5\times10^{-4}}{4\pi\times10^{-7}}$ \quad 1M\\$=@I@$ A \quad 1A\\At 6.0 cm: $B=1.5\times10^{-4}\times\dfrac{2.0}{6.0}=@B@$ T \quad 1A', I=sf(I5, 2), B=sci(B5w, 2))))

# SW6 難
Imin = 2 * math.pi * 0.040 * 3.8e-5 / MU0
Q.append(s(W, 3, 3, 4,
    r'一條豎直的長直導線載有向下的電流。一個水平指南針放在導線正東面 4.0 cm 處。地球磁場的水平分量是 $3.8\times10^{-5}$ T，指向北方。電流最少要大於多少，指南針的 N 極才會指向南方？' + MUZ,
    r'A vertical long straight wire carries a downward current. A horizontal compass is placed 4.0 cm due east of the wire. The horizontal component of the Earth’s field is $3.8\times10^{-5}$ T, pointing north. What is the minimum current above which the N-pole of the compass points south? ' + MUE,
    F(r'俯視時電流流入紙面，磁場線順時針，導線東面的磁場指向南方 \quad 1M\\要令合磁場指向南方，$\dfrac{\mu_0I}{2\pi r}>3.8\times10^{-5}$ \quad 1M\\$I>\dfrac{2\pi\times0.040\times3.8\times10^{-5}}{4\pi\times10^{-7}}=@I@$ A \quad 1A', I=sf(Imin, 2)),
    F(r'Seen from above the current is into the paper, so the field lines are clockwise and the field east of the wire points south \quad 1M\\For the resultant to point south, $\dfrac{\mu_0I}{2\pi r}>3.8\times10^{-5}$ \quad 1M\\$I>\dfrac{2\pi\times0.040\times3.8\times10^{-5}}{4\pi\times10^{-7}}=@I@$ A \quad 1A', I=sf(Imin, 2))))

# SW7 難
r7 = 15 * 3.0 / (25 - 15)
I7s = 2 * math.pi * r7 / 100 * 25e-6 / MU0
Q.append(s(W, 3, 3, 4,
    r'一條長直導線載有穩定電流。在距離導線 $r$ 處，磁場強度是 25 $\mu$T；在距離導線 $(r+3.0\text{ cm})$ 處，磁場強度是 15 $\mu$T。求 $r$ 及導線中的電流。' + MUZ,
    r'A long straight wire carries a steady current. At distance $r$ from the wire the field strength is 25 $\mu$T; at distance $(r+3.0\text{ cm})$ it is 15 $\mu$T. Find $r$ and the current in the wire. ' + MUE,
    F(r'$Br$ 不變：$25r=15(r+3.0)$ \quad 1M\\$r=@r@$ cm \quad 1A\\$I=\dfrac{2\pi\times0.045\times25\times10^{-6}}{4\pi\times10^{-7}}=@I@$ A \quad 1A', r=sf(r7, 2), I=sf(I7s, 2)),
    F(r'$Br$ is constant: $25r=15(r+3.0)$ \quad 1M\\$r=@r@$ cm \quad 1A\\$I=\dfrac{2\pi\times0.045\times25\times10^{-6}}{4\pi\times10^{-7}}=@I@$ A \quad 1A', r=sf(r7, 2), I=sf(I7s, 2))))
assert sf(r7, 2) == '4.5'


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    k = Counter(q['kind'] for q in Q)
    assert k == Counter({'MC': 50, 'SQ': 30, 'S': 20}), k
    tk = Counter((q['topic'], q['kind']) for q in Q)
    assert tk == Counter({('magnet', 'MC'): 33, ('magnet', 'SQ'): 20, ('magnet', 'S'): 13,
                          ('wire', 'MC'): 17, ('wire', 'SQ'): 10, ('wire', 'S'): 7}), tk
    for kind in ('MC', 'SQ', 'S'):
        d = Counter(q['diff'] for q in Q if q['kind'] == kind)
        n = k[kind]
        assert abs(d[1] / n - 0.3) <= 0.05 and abs(d[2] / n - 0.5) <= 0.05 and abs(d[3] / n - 0.2) <= 0.05, (kind, d)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = repr(q)
        assert '上題' not in txt and '<br>' not in txt
        assert ''.join(map(chr, (0x970d, 0x8033))) not in txt and ('h' + 'all') not in txt.lower()
    nfig = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q or any('fig_zh' in p for p in q['parts'])))
    assert nfig >= 15, nfig


_selfcheck()
