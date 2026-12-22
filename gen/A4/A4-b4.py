# A4 新題（批次 A4-b4）：混合與物態改變（冰／蒸汽與水混合求末溫、判斷冰是否全熔）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random, itertools

TOPICS = {'mix': {'zh': '混合與物態改變', 'en': 'Mixing with change of state'}}
T = 'mix'
CW, CI, LF, LV = 4200, 2100, 3.34e5, 2.26e6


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
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def ns(x, n=3):
    """數值：|x| ≥ 10^4 或 < 0.01 用科學記數（含 $），否則普通寫法。"""
    if x != 0 and (abs(x) >= 1e4 or abs(x) < 0.01):
        return '$' + sci(x, n) + '$'
    return sf(x, n)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def E(x, n=3):
    """能量（J）文字。"""
    return ns(x, n) + ' J'


# ---------------- 平衡解算器（核對用） ----------------
def equil(parts, C=0.0, Tc=None):
    """parts：[(質量 kg, 'i'/'w'/'s', 溫度)]；C、Tc：容器熱容量及初溫。
    以 0 °C 的冰為零點計焓，回傳 (末溫, 剩冰質量, 剩蒸汽質量)。"""
    H, M = 0.0, 0.0
    for m, st, t in parts:
        M += m
        if st == 'i':
            H += m * CI * t
        elif st == 'w':
            H += m * (LF + CW * t)
        else:
            H += m * (LF + CW * 100 + LV + 0 * t)
    if C:
        H += C * Tc
    if H < 0:
        return H / (M * CI + C), M, 0.0
    if H <= M * LF:
        return 0.0, (M * LF - H) / LF, 0.0
    T1 = (H - M * LF) / (M * CW + C)
    if T1 <= 100:
        return T1, 0.0, 0.0
    return 100.0, 0.0, (H - M * (LF + CW * 100) - C * 100) / LV


def close(a, b, r=1e-6):
    return abs(a - b) <= r * max(1.0, abs(b))


VERIFY = []   # (說明, 計算值, 解算器值)


def chk(tag, a, b):
    VERIFY.append((tag, a, b))


# ---------------- 常數文字 ----------------
_DZ = {'w': '水的比熱容量 $=4200$ J kg$^{-1}$ °C$^{-1}$', 'i': '冰的比熱容量 $=2100$ J kg$^{-1}$ °C$^{-1}$',
       'f': r'冰的熔解比潛熱 $=3.34\times10^{5}$ J kg$^{-1}$', 'v': r'水的汽化比潛熱 $=2.26\times10^{6}$ J kg$^{-1}$'}
_DE = {'w': 'specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$',
       'i': 'specific heat capacity of ice $=2100$ J kg$^{-1}$ °C$^{-1}$',
       'f': r'specific latent heat of fusion of ice $=3.34\times10^{5}$ J kg$^{-1}$',
       'v': r'specific latent heat of vaporization of water $=2.26\times10^{6}$ J kg$^{-1}$'}


def DZ(k='wf'):
    return r'\par（已知：' + '；'.join(_DZ[c] for c in k) + '）'


def DE(k='wf'):
    s = '; '.join(_DE[c] for c in k)
    return r'\par (Given: ' + s + ')'


NL_Z = '假設沒有熱量散失到周圍，容器吸收的熱量可忽略。'
NL_E = 'Assume that no heat is lost to the surroundings and the heat absorbed by the container is negligible.'
CU = r'J kg$^{-1}$ °C$^{-1}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def icecube(x, y, a=0.34, rot=0):
    return (r'\draw[line width=0.6pt,fill=white,rotate around={%d:(%.3f,%.3f)}] (%.3f,%.3f) rectangle (%.3f,%.3f);'
            % (rot, x, y, x - a / 2, y - a / 2, x + a / 2, y + a / 2))


def lab_arrow(tx, ty, px, py, txt, anchor='west'):
    """由文字 (tx,ty) 拉一條細線到 (px,py)。"""
    return (r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (tx, ty, px, py) +
            r'\node[anchor=%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anchor, tx, ty, txt))


def cup_body(L, dx=0.0, ice=3, therm=True, stir=True, level=1.6, liquid=None, cupname=True, labels=True,
             steam=False, title=None, ice_lab=None, stirlab=True):
    """發泡膠杯（含液體、冰塊、溫度計、攪拌器）。回傳 TikZ 片段（未包 tikzpicture）。"""
    W = {'zh': ('溫度計', '冰', '水', '發泡膠杯', '攪拌器', '蒸汽'), 'en': ('thermometer', 'ice', 'water', 'polystyrene cup', 'stirrer', 'steam')}[L]
    liq = liquid or W[2]
    s = r'\begin{scope}[shift={(%.3f,0)}]' % dx
    k = 0.2 / 2.2
    xl = 0.8 + k * level
    s += r'\fill[gray!15] (-0.8,0) -- (0.8,0) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (xl, level, -xl, level)
    s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (-xl, level, xl, level)
    s += r'\draw[line width=1.2pt] (-1.0,2.2) -- (-0.8,0) -- (0.8,0) -- (1.0,2.2);'
    cubes = [(-0.15, level - 0.08, 12), (0.18, level - 0.12, -8), (-0.4, level - 0.5, 20), (0.05, level - 0.62, 0)][:ice]
    for (x, y, r) in cubes:
        s += icecube(x, y, 0.32, r)
    if stir:
        s += r'\draw[line width=0.8pt] (-0.55,2.75) -- (-0.55,0.28);'
        s += r'\draw[line width=0.8pt] (-0.55,0.22) ellipse (0.2 and 0.06);'
    if therm:
        s += thermometer(0.5, 0.38, 2.75, 0.35)
    if steam:
        s += r'\draw[line width=1.0pt] (0.1,3.2) -- (0.1,0.45) -- (0.25,0.45);'
        s += r'\node[above,inner sep=2pt] at (0.1,3.2) {%s};' % W[5]
    if labels:
        s += lab_arrow(1.45, 2.9, 0.58, 2.6, W[0])
        if ice:
            s += lab_arrow(1.45, 2.0, cubes[1][0] + 0.12, cubes[1][1] + 0.05, ice_lab or W[1])
        s += lab_arrow(1.45, 1.05, 0.62, 1.0, liq)
        if cupname:
            s += lab_arrow(1.45, 0.25, 0.86, 0.6, W[3])
        if stir and stirlab:
            s += lab_arrow(-1.45, 2.6, -0.58, 2.45, W[4], 'east')
    if title:
        s += r'\node[below,align=center] at (0,-0.15) {%s};' % title
    return s + r'\end{scope}'


def cup_fig(L, **k):
    return PIC + cup_body(L, **k) + END


def steam_fig(L, reading=None, tube_lab=True):
    """蒸汽發生器 → 導管 → 放在電子秤上的杯（水 + 溫度計）。"""
    W = {'zh': ('沸水', '電熱器', '蒸汽', '水', '電子秤', '溫度計', '蒸汽發生器'),
         'en': ('boiling water', 'heater', 'steam', 'water', 'electronic balance', 'thermometer', 'steam generator')}[L]
    s = PIC
    # 發生器
    s += r'\fill[gray!15] (0,0) rectangle (1.6,1.45);'
    s += r'\draw[line width=1.1pt] (0,0) rectangle (1.6,2.0);'
    s += r'\draw[line width=0.4pt] (0,1.45) -- (1.6,1.45);'
    zz = ' -- '.join('(%.3f,%.3f)' % (0.3 + 0.125 * i, 0.25 + (0.15 if i % 2 else 0)) for i in range(9))
    s += r'\draw[line width=0.7pt] (0.3,-0.4) -- (0.3,0.25) -- %s -- (1.3,-0.4);' % zz.split(' -- ', 1)[1]
    s += r'\node[font=\footnotesize,align=center] at (0.8,0.98) {%s};' % W[0].replace(' ', r'\\')
    s += r'\node[below,inner sep=2pt,font=\footnotesize] at (0.8,-0.4) {%s};' % W[1]
    s += r'\node[above,inner sep=2pt] at (0.8,2.0) {%s};' % W[6]
    # 導管
    s += r'\draw[line width=1.0pt] (1.6,1.7) -- (2.2,1.7) -- (2.2,2.6) -- (4.4,2.6) -- (4.4,0.75);'
    s += ray(2.5, 2.6, 4.1, 2.6, 'line width=1.0pt')
    s += r'\node[above,inner sep=3pt] at (3.3,2.6) {%s};' % W[2]
    # 杯 + 秤
    s += r'\draw[line width=0.8pt,fill=white] (3.0,0) -- (6.2,0) -- (6.0,-0.75) -- (3.2,-0.75) -- cycle;'
    if reading:
        s += r'\draw[fill=gray!12] (3.8,-0.6) rectangle (5.4,-0.15); \node[font=\small\ttfamily] at (4.6,-0.375) {%s};' % reading
    s += r'\node[right,inner sep=3pt] at (6.1,-0.38) {%s};' % W[4]
    s += r'\fill[gray!15] (3.6,0) rectangle (5.6,1.5);'
    s += r'\draw[line width=0.4pt] (3.6,1.5) -- (5.6,1.5);'
    s += r'\draw[line width=1.1pt] (3.6,2.2) -- (3.6,0) -- (5.6,0) -- (5.6,2.2);'
    s += r'\node at (4.15,0.35) {%s};' % W[3]
    s += thermometer(5.1, 0.35, 2.8, 0.45)
    s += lab_arrow(5.9, 2.85, 5.18, 2.7, W[5])
    return s + END


def graph(xmax, xmaj, ymax, ymaj, xlab, ylab, curves, u=1.0, minor=5, labels=(), ymin=0, dots=()):
    """方格線圖：兩軸每主刻度同為 u cm（正方形方格）。ymin 可為負。"""
    nx, ny0, ny1 = round(xmax / xmaj), round(ymin / ymaj), round(ymax / ymaj)
    X = lambda v: v / xmaj * u
    Y = lambda v: v / ymaj * u
    b = PIC
    s = u / minor
    b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,%.4f) grid (%.4f,%.4f);' % (s, ny0 * u, nx * u, ny1 * u)
    b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,%.4f) grid (%.4f,%.4f);' % (u, ny0 * u, nx * u, ny1 * u)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * u + 0.5, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (ny0 * u, ny1 * u + 0.5, ylab)
    for i in range(1, nx + 1):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,fill=white,inner sep=1pt] {%s};' % (i * u, g(i * xmaj))
    for j in range(ny0, ny1 + 1):
        if j:
            b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left] {%s};' % (j * u, g(j * ymaj))
    b += r'\node[below left] at (0,0) {0};'
    for pts, opt in curves:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y in dots:
        b += r'\fill (%.3f,%.3f) circle (1.5pt);' % (X(x), Y(y))
    for x, y, t, pos in labels:
        b += r'\node[%s,fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t)
    return b + END


def table(rows, hw=4.6, cw=2.0, rh=0.62):
    """rows: [(標題, [值...]), ...]。"""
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def ttab(zr, er, **k):
    return {'fig_zh': table(zr, **k), 'fig_en': table(er, **k)}


def block_ice_fig(L, mlab, tlab):
    """熱金屬塊放在大冰塊的凹洞內，上面蓋冰。"""
    W = {'zh': ('冰', '金屬塊', '冰蓋', '熔化的水'), 'en': ('ice', 'metal block', 'ice lid', 'melted water')}[L]
    s = PIC
    s += r'\draw[line width=0.9pt,fill=white] (0,0) -- (4.4,0) -- (4.4,1.6) -- (2.9,1.6) -- (2.9,0.6) -- (1.5,0.6) -- (1.5,1.6) -- (0,1.6) -- cycle;'
    s += r'\fill[gray!15] (1.5,0.6) rectangle (2.9,0.8);'
    s += r'\draw[line width=0.9pt,fill=white] (1.1,1.6) rectangle (3.3,2.0);'
    s += r'\draw[line width=0.8pt,fill=gray!55] (1.75,0.6) rectangle (2.65,1.3);'
    s += r'\node at (0.7,0.8) {%s};' % W[0]
    s += lab_arrow(5.0, 2.45, 3.2, 1.9, W[2])
    s += lab_arrow(5.0, 1.3, 2.6, 1.05, W[1] + r'\\{\footnotesize %s，%s}' % (mlab, tlab)).replace('anchor=west,', 'anchor=west,align=left,')
    s += lab_arrow(5.0, 0.2, 2.8, 0.7, W[3])
    return s + END


def flask_fig(L, lab_in):
    """真空保溫瓶（雙層壁），內有冰塊和水。"""
    W = {'zh': ('瓶塞', '真空', '冰和水'), 'en': ('stopper', 'vacuum', 'ice and water')}[L]
    s = PIC
    s += r'\draw[line width=1.0pt] (-1.1,0) rectangle (1.1,3.0);'
    s += r'\draw[line width=0.8pt] (-0.8,3.0) -- (-0.8,0.3) -- (0.8,0.3) -- (0.8,3.0);'
    s += r'\fill[gray!15] (-0.8,0.3) rectangle (0.8,2.1); \draw[line width=0.4pt] (-0.8,2.1) -- (0.8,2.1);'
    s += r'\draw[line width=0.8pt,fill=gray!50] (-0.55,2.75) rectangle (0.55,3.35);'
    for (x, y, r) in [(-0.35, 2.0, 10), (0.25, 1.98, -10), (-0.05, 1.55, 25)]:
        s += icecube(x, y, 0.3, r)
    s += lab_arrow(1.6, 3.15, 0.55, 3.1, W[0])
    s += lab_arrow(1.6, 2.4, 0.95, 2.4, W[1])
    s += lab_arrow(1.6, 1.0, 0.5, 1.0, lab_in or W[2])
    return s + END


def bowl_eggs_fig(L):
    W = {'zh': ('冰水', '熟雞蛋', '冰'), 'en': ('ice water', 'boiled eggs', 'ice')}[L]
    s = PIC
    s += r'\fill[gray!15] (-2.0,1.2) arc[start angle=180,end angle=360,x radius=2.0,y radius=1.2] -- cycle;'
    s += r'\draw[line width=1.1pt] (-2.3,1.5) arc[start angle=180,end angle=360,x radius=2.3,y radius=1.5];'
    s += r'\draw[line width=0.4pt] (-2.0,1.2) -- (2.0,1.2);'
    for x, y in [(-0.9, 0.55), (0.0, 0.4), (0.9, 0.55), (-0.45, 0.95), (0.45, 0.95)]:
        s += r'\draw[line width=0.6pt,fill=white] (%.2f,%.2f) ellipse (0.3 and 0.22);' % (x, y)
    for (x, y, r) in [(-1.45, 1.15, 15), (1.35, 1.12, -12), (-0.05, 1.2, 5)]:
        s += icecube(x, y, 0.3, r)
    s += lab_arrow(2.7, 1.9, 1.38, 1.3, W[2])
    s += lab_arrow(2.7, 0.9, 1.2, 0.6, W[1])
    s += lab_arrow(-2.7, 0.6, -1.6, 0.6, W[0], 'east')
    return s + END


# ---------------- MC helper ----------------
CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(44)


def _pick():
    m = min(CNT.values())
    return _rnd.choice([k for k in 'ABCD' if CNT[k] == m])


def _lab(o):
    return o if isinstance(o, tuple) else (o, o)


def mcn(diff, zh, en, cor, pool, why_zh, why_en, **kw):
    """數值題：cor=(數值, 文字)；pool=[(數值, 文字, 成因中, 成因英), ...]（≥3）。選項由小至大排列，
    盡量令答案字母平均。成因只寫入被選中的錯誤選項。文字可為 (中, 英)。"""
    want = _pick()
    seen, keep = {_lab(cor[1])}, []
    for it in pool:
        if _lab(it[1]) not in seen:
            seen.add(_lab(it[1]))
            keep.append(it)
    pool = keep
    assert len(pool) >= 3, cor
    order = sorted(range(len(pool)))
    combo = None
    for c in itertools.combinations(order, 3):
        vals = sorted([cor[0]] + [pool[i][0] for i in c])
        if 'ABCD'[vals.index(cor[0])] == want:
            combo = c
            break
    if combo is None:
        for c in itertools.combinations(order, 3):
            vals = sorted([cor[0]] + [pool[i][0] for i in c])
            L = 'ABCD'[vals.index(cor[0])]
            if CNT[L] <= min(CNT.values()) + 1:
                combo = c
                break
    if combo is None:
        combo = (0, 1, 2)
    items = [(cor[0], _lab(cor[1]), None, None)] + [(pool[i][0], _lab(pool[i][1]), pool[i][2], pool[i][3]) for i in combo]
    items.sort(key=lambda t: t[0])
    letter = 'ABCD'[[t[2] is None and t[0] == cor[0] for t in items].index(True)]
    CNT[letter] += 1
    wz, we = why_zh, why_en
    for i, t in enumerate(items):
        if t[2]:
            wz += r'\par %s：%s' % ('ABCD'[i], t[2])
            we += r'\par %s: %s' % ('ABCD'[i], t[3])
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': wz, 'why_en': we,
         'opts_zh': [t[1][0] for t in items], 'opts_en': [t[1][1] for t in items]}
    CHECK.append((d['opts_zh'], _lab(cor[1])[0], letter))
    CHECK.append((d['opts_en'], _lab(cor[1])[1], letter))
    d.update(kw)
    return d


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """文字題：correct、wrong 為 (中, 英)；why 內 @1 @2 @3 換成三個錯誤選項的字母，@0 為答案。"""
    letter = letter or _pick()
    CNT[letter] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    wl = [c for c in 'ABCD' if c != letter]
    for i, c in enumerate(wl):
        why_zh = why_zh.replace('@%d' % (i + 1), c)
        why_en = why_en.replace('@%d' % (i + 1), c)
    why_zh = why_zh.replace('@0', letter)
    why_en = why_en.replace('@0', letter)
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en,
         'opts_zh': [_lab(o)[0] for o in opts], 'opts_en': [_lab(o)[1] for o in opts]}
    CHECK.append((d['opts_zh'], _lab(correct)[0], letter))
    CHECK.append((d['opts_en'], _lab(correct)[1], letter))
    d.update(kw)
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
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en,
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


def ff(f):
    """圖函數 → {'fig_zh','fig_en'}。"""
    return {'fig_zh': f('zh'), 'fig_en': f('en')}


Q = []

# ======================= MC =======================
# MC1 檸檬茶加冰，全熔求末溫
mi, mw, tw = 0.040, 0.20, 35
T1 = (mw * CW * tw - mi * LF) / ((mw + mi) * CW)
chk('MC1', T1, equil([(mi, 'i', 0), (mw, 'w', tw)])[0])
w1 = (mw * CW * tw - mi * LF) / (mw * CW)
w2 = mw * tw / (mw + mi)
w3 = (mw * CW * tw - mi * LF) / (mw * CW + mi * CI)
Q.append(mcn(1, r'把 0.040 kg、0 °C 的冰塊放入 0.20 kg、35 °C 的檸檬茶中。冰塊全部熔化。檸檬茶的比熱容量與水相同。' + NL_Z + '末溫是多少？' + DZ(),
             r'0.040 kg of ice cubes at 0 °C are put into 0.20 kg of lemon tea at 35 °C. All the ice melts. The specific heat capacity of lemon tea is the same as that of water. ' + NL_E + ' What is the final temperature?' + DE(),
             (T1, sf(T1) + ' °C'),
             [(w1, sf(w1) + ' °C', '漏計熔化後的冰水由 0 °C 升溫至末溫所吸收的能量。', 'omits the energy absorbed by the melted ice water in warming from 0 °C to the final temperature.'),
              (w2, sf(w2) + ' °C', '漏計冰的熔解潛熱，當作 0 °C 的水混合。', 'omits the latent heat of fusion, treating the ice as water at 0 °C.'),
              (w3, sf(w3) + ' °C', '熔化後的冰水升溫時誤用了冰的比熱容量。', 'uses the specific heat capacity of ice for the melted ice water.')],
             r'檸檬茶放出的能量 = 冰熔化及冰水升溫所吸收的能量：\par $(0.20)(4200)(35-T)=(0.040)(3.34\times10^{5})+(0.040)(4200)(T-0)$\par $T=%s$ °C' % sf(T1),
             r'Energy given out by the tea = energy absorbed by the ice in melting and then warming:\par $(0.20)(4200)(35-T)=(0.040)(3.34\times10^{5})+(0.040)(4200)(T-0)$\par $T=%s$ °C' % sf(T1)))

# MC2 判斷：冰全熔時要計算的能量
Q.append(mcs(1, r'把一些 0 °C 的冰放入一杯暖水中，冰全部熔化，末溫為 $T$（高於 0 °C）。假設沒有熱量散失。計算 $T$ 時，冰所吸收的能量包括以下哪些項目？\par (1) 冰在 0 °C 熔化成水所需的能量\par (2) 冰熔化成的水由 0 °C 升溫至 $T$ 所需的能量\par (3) 冰由 0 °C 升溫至 $T$ 時以冰的比熱容量計算的能量',
             r'Some ice at 0 °C is put into a cup of warm water. All the ice melts and the final temperature is $T$ (above 0 °C). Assume no heat loss. In finding $T$, which of the following terms are included in the energy absorbed by the ice?\par (1) the energy needed to melt the ice at 0 °C\par (2) the energy needed to warm the melted ice water from 0 °C to $T$\par (3) the energy for the ice to warm from 0 °C to $T$, calculated with the specific heat capacity of ice',
             '12', ['1', '2', '123'],
             r'冰先在 0 °C 熔化（$ml_f$），熔成的「水」再由 0 °C 升至 $T$（$mc_{\text{水}}\Delta T$）。冰在 0 °C 以上不能以冰的狀態存在，所以 (3) 不對。只選 (1) 的人漏了冰水升溫；只選 (2) 的人漏了潛熱。',
             r'The ice first melts at 0 °C ($ml_f$) and the melted water then warms from 0 °C to $T$ ($mc_{\text{water}}\Delta T$). Ice cannot exist above 0 °C, so (3) is wrong. Choosing (1) only omits the warming of the ice water; (2) only omits the latent heat.'))

# MC3 水最多可熔多少冰
mw, tw = 0.30, 50
m3 = mw * CW * tw / LF
chk('MC3', mw - 0 + 0, mw)
r = equil([(1.0, 'i', 0), (mw, 'w', tw)])
chk('MC3b', 1.0 - r[1], m3)
Q.append(mcn(1, r'0.30 kg、50 °C 的水最多可以熔化多少 0 °C 的冰？' + NL_Z + DZ(),
             r'What is the maximum mass of ice at 0 °C that can be melted by 0.30 kg of water at 50 °C? ' + NL_E + DE(),
             (m3, sf(m3) + ' kg'),
             [(mw * CI * tw / LF, sf(mw * CI * tw / LF) + ' kg', '誤用冰的比熱容量計算水放出的能量。', 'uses the specific heat capacity of ice for the water.'),
              (mw * CW * tw / LV, sf(mw * CW * tw / LV) + ' kg', '誤用汽化比潛熱。', 'uses the specific latent heat of vaporization.'),
              (mw * CW * (100 - tw) / LF, sf(mw * CW * (100 - tw) / LF) + ' kg', '溫度變化誤當作 (100 − 50) °C。', 'takes the temperature change as (100 − 50) °C.'),
              (mw * CW * tw / (LF + CW * tw), sf(mw * CW * tw / (LF + CW * tw)) + ' kg', '以為熔成的冰水也要升溫至 50 °C；其實冰熔化最多時末溫為 0 °C。', 'assumes the melted ice water also warms to 50 °C; at the maximum, the final temperature is 0 °C.')],
             r'冰最多熔化至水降至 0 °C：$(0.30)(4200)(50-0)=m(3.34\times10^{5})$\par $m=%s$ kg' % sf(m3),
             r'At most, the water cools to 0 °C: $(0.30)(4200)(50-0)=m(3.34\times10^{5})$\par $m=%s$ kg' % sf(m3)))

# MC4 蒸汽凝結並冷卻放出的能量
ms, tf = 0.010, 40
E4 = ms * (LV + CW * (100 - tf))
Q.append(mcn(1, r'0.010 kg、100 °C 的蒸汽通入一杯冷水中，全部凝結，凝結成的水最後與杯中的水同為 40 °C。蒸汽放出的總能量是多少？' + DZ('wv'),
             r'0.010 kg of steam at 100 °C is passed into a cup of cold water. It all condenses and the condensed water finally reaches the same temperature as the water in the cup, 40 °C. What is the total energy given out by the steam?' + DE('wv'),
             (E4, E(E4)),
             [(ms * LV, E(ms * LV), '只計凝結放出的潛熱，漏了凝結成的水由 100 °C 冷卻至 40 °C。', 'counts only the latent heat, omitting the cooling of the condensed water from 100 °C to 40 °C.'),
              (ms * (LV + CW * tf), E(ms * (LV + CW * tf)), '溫度變化誤用 40 °C 而非 (100 − 40) °C。', 'takes the temperature change as 40 °C instead of (100 − 40) °C.'),
              (ms * CW * (100 - tf), E(ms * CW * (100 - tf)), '只計冷卻部分，漏了潛熱。', 'counts only the cooling, omitting the latent heat.')],
             r'$Q=ml_v+mc\Delta T=(0.010)(2.26\times10^{6})+(0.010)(4200)(100-40)=%s$ J' % sci(E4),
             r'$Q=ml_v+mc\Delta T=(0.010)(2.26\times10^{6})+(0.010)(4200)(100-40)=%s$ J' % sci(E4)))

# MC5 0 °C 冰放入 0 °C 水
Q.append(mc(1, r'把一塊 0 °C 的冰放入一個盛着 0 °C 的水的保溫瓶內，並蓋好瓶塞。假設保溫瓶與外界沒有熱交換。過了一段長時間後，',
            r'A block of ice at 0 °C is put into a vacuum flask containing water at 0 °C and the stopper is put on. Assume that there is no heat exchange between the flask and the surroundings. After a long time,',
            ('冰的質量和水的質量都不變。', 'the masses of the ice and of the water both remain unchanged.'),
            [('冰全部熔化，因為水比冰暖。', 'all the ice melts because the water is warmer than the ice.'),
             ('部分水會凝固，因為冰會從水吸熱。', 'some water freezes because the ice absorbs heat from the water.'),
             ('冰和水的溫度都降至 0 °C 以下。', 'the temperatures of both the ice and the water fall below 0 °C.')],
            r'冰和水同為 0 °C，沒有溫度差，所以沒有淨能量轉移。冰熔化需要吸收潛熱，水凝固需要放出潛熱，兩者都沒有能量來源或去處，故兩者質量不變。答案是 @0。',
            r'The ice and the water are both at 0 °C, so there is no temperature difference and no net energy transfer. Melting needs latent heat to be absorbed and freezing needs latent heat to be released; neither can happen, so both masses stay the same. The answer is @0.'))

# MC6 冰未全熔，求剩餘冰
mi, mw, tw = 0.15, 0.12, 20
melt = mw * CW * tw / LF
rem = mi - melt
chk('MC6', rem, equil([(mi, 'i', 0), (mw, 'w', tw)])[1])
Q.append(mcn(2, r'一個運動水樽內有 0.12 kg、20 °C 的水。把 0.15 kg、0 °C 的冰粒放入水樽中。' + NL_Z + '達到熱平衡時，水樽內還剩下多少冰？' + DZ(),
             r'A sports bottle contains 0.12 kg of water at 20 °C. 0.15 kg of ice cubes at 0 °C are put into the bottle. ' + NL_E + ' What mass of ice remains when thermal equilibrium is reached?' + DE(),
             (rem, sf(rem) + ' kg'),
             [(melt, sf(melt) + ' kg', '這是熔化了的冰的質量，不是剩下的冰。', 'this is the mass of ice melted, not the mass remaining.'),
              (mi - mw * CI * tw / LF, sf(mi - mw * CI * tw / LF) + ' kg', '誤用冰的比熱容量計算水放出的能量。', 'uses the specific heat capacity of ice for the water.'),
              (mi - mw, sf(mi - mw) + ' kg', '以為冰和水質量相減便是剩下的冰。', 'simply subtracts the mass of water from the mass of ice.')],
             r'水降至 0 °C 最多放出 $(0.12)(4200)(20)=%s$ J，只可熔化 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg 的冰（少於 0.15 kg），所以末溫為 0 °C，剩下 $0.15-%s=%s$ kg 冰。'
             % (g(mw * CW * tw), g(mw * CW * tw), sf(melt), sf(melt), sf(rem)),
             r'Cooling to 0 °C the water gives out at most $(0.12)(4200)(20)=%s$ J, which melts only $\dfrac{%s}{3.34\times10^{5}}=%s$ kg of ice (less than 0.15 kg). So the final temperature is 0 °C and $0.15-%s=%s$ kg of ice remains.'
             % (g(mw * CW * tw), g(mw * CW * tw), sf(melt), sf(melt), sf(rem))))

# MC7 蒸汽通入水求末溫
ms, mw, tw = 0.012, 0.30, 18
T7 = (ms * (LV + CW * 100) + mw * CW * tw) / ((ms + mw) * CW)
chk('MC7', T7, equil([(ms, 's', 100), (mw, 'w', tw)])[0])
w1 = (ms * LV + mw * CW * tw) / (mw * CW)
w2 = (ms * 100 + mw * tw) / (ms + mw)
w3 = tw + ms * LV / (mw * CW)
Q.append(mcn(2, r'把 0.012 kg、100 °C 的蒸汽通入 0.30 kg、18 °C 的水中，蒸汽全部凝結。' + NL_Z + '水的末溫是多少？' + DZ('wv'),
             r'0.012 kg of steam at 100 °C is passed into 0.30 kg of water at 18 °C and all the steam condenses. ' + NL_E + ' What is the final temperature of the water?' + DE('wv'),
             (T7, sf(T7) + ' °C'),
             [(w3, sf(w3) + ' °C', '漏計凝結成的水由 100 °C 冷卻至末溫放出的能量。', 'omits the energy given out by the condensed water cooling from 100 °C to the final temperature.'),
              (w2, sf(w2) + ' °C', '漏計汽化潛熱，當作 100 °C 的水混合。', 'omits the latent heat, treating the steam as water at 100 °C.'),
              ((ms * (LV + CW * 100) + mw * CW * tw) / (mw * CW), sf((ms * (LV + CW * 100) + mw * CW * tw) / (mw * CW)) + ' °C', '分母漏了凝結水的質量（以為凝結水不會停在末溫）。', 'omits the mass of the condensed water in the denominator.')],
             r'$(0.012)(2.26\times10^{6})+(0.012)(4200)(100-T)=(0.30)(4200)(T-18)$\par $T=%s$ °C' % sf(T7),
             r'$(0.012)(2.26\times10^{6})+(0.012)(4200)(100-T)=(0.30)(4200)(T-18)$\par $T=%s$ °C' % sf(T7)))

# MC8 −15 °C 的冰放入水
mi, ti, mw, tw = 0.050, -15, 0.25, 30
T8 = (mw * CW * tw - mi * CI * 15 - mi * LF) / ((mw + mi) * CW)
chk('MC8', T8, equil([(mi, 'i', ti), (mw, 'w', tw)])[0])
w1 = (mw * CW * tw - mi * LF) / ((mw + mi) * CW)
w2 = (mw * CW * tw - mi * CW * 15 - mi * LF) / ((mw + mi) * CW)
w3 = (mw * CW * tw - mi * CI * 15 - mi * LF) / (mw * CW)
Q.append(mcn(2, r'從冰格取出 0.050 kg、$-15$ °C 的冰，放入 0.25 kg、30 °C 的水中，冰全部熔化。' + NL_Z + '末溫是多少？' + DZ('wif'),
             r'0.050 kg of ice at $-15$ °C is taken from a freezer and put into 0.25 kg of water at 30 °C. All the ice melts. ' + NL_E + ' What is the final temperature?' + DE('wif'),
             (T8, sf(T8) + ' °C'),
             [(w1, sf(w1) + ' °C', '漏計冰由 $-15$ °C 升溫至 0 °C 所需的能量。', 'omits the energy to warm the ice from $-15$ °C to 0 °C.'),
              (w2, sf(w2) + ' °C', '冰升溫至 0 °C 時誤用了水的比熱容量。', 'uses the specific heat capacity of water to warm the ice.'),
              (w3, sf(w3) + ' °C', '漏計冰水由 0 °C 升溫至末溫。', 'omits the warming of the ice water from 0 °C.')],
             r'$(0.25)(4200)(30-T)=(0.050)(2100)(15)+(0.050)(3.34\times10^{5})+(0.050)(4200)T$\par $T=%s$ °C' % sf(T8),
             r'$(0.25)(4200)(30-T)=(0.050)(2100)(15)+(0.050)(3.34\times10^{5})+(0.050)(4200)T$\par $T=%s$ °C' % sf(T8)))

# MC9 冷卻果汁所需冰
mj, tj, tf = 0.35, 28, 8
m9 = mj * CW * (tj - tf) / (LF + CW * tf)
chk('MC9', T1 * 0 + equil([(m9, 'i', 0), (mj, 'w', tj)])[0], tf)
Q.append(mcn(2, r'要把 0.35 kg、28 °C 的橙汁冷卻至 8 °C，需要加入多少 0 °C 的冰？橙汁的比熱容量與水相同。' + NL_Z + DZ(),
             r'What mass of ice at 0 °C must be added to 0.35 kg of orange juice at 28 °C to cool it to 8 °C? The specific heat capacity of the juice is the same as that of water. ' + NL_E + DE(),
             (m9, sf(m9) + ' kg'),
             [(mj * CW * (tj - tf) / LF, sf(mj * CW * (tj - tf) / LF) + ' kg', '漏計冰水由 0 °C 升至 8 °C。', 'omits the warming of the ice water from 0 °C to 8 °C.'),
              (mj * CW * tj / (LF + CW * tf), sf(mj * CW * tj / (LF + CW * tf)) + ' kg', '橙汁的溫度變化誤用 28 °C。', 'takes the temperature change of the juice as 28 °C.'),
              (mj * CW * (tj - tf) / (CW * tf), sf(mj * CW * (tj - tf) / (CW * tf)) + ' kg', '漏計熔解潛熱。', 'omits the latent heat of fusion.')],
             r'$(0.35)(4200)(28-8)=m(3.34\times10^{5})+m(4200)(8)$\par $m=%s$ kg' % sf(m9),
             r'$(0.35)(4200)(28-8)=m(3.34\times10^{5})+m(4200)(8)$\par $m=%s$ kg' % sf(m9)))

# MC10 加熱奶瓶水所需蒸汽
mw, t0, tf = 0.50, 20, 60
m10 = mw * CW * (tf - t0) / (LV + CW * (100 - tf))
chk('MC10', equil([(m10, 's', 100), (mw, 'w', t0)])[0], tf)
Q.append(mcn(2, r'把 100 °C 的蒸汽通入 0.50 kg、20 °C 的水中，直至水溫升至 60 °C。' + NL_Z + '需要多少蒸汽凝結？' + DZ('wv'),
             r'Steam at 100 °C is passed into 0.50 kg of water at 20 °C until the water temperature rises to 60 °C. ' + NL_E + ' What mass of steam must condense?' + DE('wv'),
             (m10, sf(m10) + ' kg'),
             [(mw * CW * (tf - t0) / LV, sf(mw * CW * (tf - t0) / LV) + ' kg', '漏計凝結成的水由 100 °C 冷卻至 60 °C 放出的能量。', 'omits the cooling of the condensed water from 100 °C to 60 °C.'),
              (mw * CW * (tf - t0) / (LV + CW * tf), sf(mw * CW * (tf - t0) / (LV + CW * tf)) + ' kg', '凝結水的溫度變化誤用 60 °C。', 'takes the temperature change of the condensed water as 60 °C.'),
              (mw * CW * tf / (LV + CW * (100 - tf)), sf(mw * CW * tf / (LV + CW * (100 - tf))) + ' kg', '冷水的溫度變化誤用 60 °C。', 'takes the temperature change of the cold water as 60 °C.')],
             r'$m(2.26\times10^{6})+m(4200)(100-60)=(0.50)(4200)(60-20)$\par $m=%s$ kg' % sf(m10),
             r'$m(2.26\times10^{6})+m(4200)(100-60)=(0.50)(4200)(60-20)$\par $m=%s$ kg' % sf(m10)))

# MC11 鋁杯熱容量
C, mw, tw, mi = 180, 0.20, 30, 0.030
T11 = ((C + mw * CW) * tw - mi * LF) / (C + (mw + mi) * CW)
chk('MC11', T11, equil([(mi, 'i', 0), (mw, 'w', tw)], C, tw)[0])
w1 = (mw * CW * tw - mi * LF) / ((mw + mi) * CW)
w2 = ((C + mw * CW) * tw - mi * LF) / (C + mw * CW)
w3 = ((C + mw * CW) * tw - mi * LF) / (C * mw + (mw + mi) * CW)
Q.append(mcn(2, r'一個熱容量為 180 J °C$^{-1}$ 的鋁杯盛着 0.20 kg 的水，杯和水都是 30 °C。把 0.030 kg、0 °C 的冰放入杯中，冰全部熔化。假設沒有熱量散失到周圍。末溫是多少？' + DZ(),
             r'An aluminium cup of heat capacity 180 J °C$^{-1}$ contains 0.20 kg of water, both at 30 °C. 0.030 kg of ice at 0 °C is put into the cup and all of it melts. Assume no heat is lost to the surroundings. What is the final temperature?' + DE(),
             (T11, sf(T11) + ' °C'),
             [(w1, sf(w1) + ' °C', '漏計鋁杯放出的能量。', 'omits the energy given out by the aluminium cup.'),
              (w2, sf(w2) + ' °C', '漏計冰水由 0 °C 升溫。', 'omits the warming of the ice water from 0 °C.'),
              (w3, sf(w3) + ' °C', '把熱容量當作比熱容量，再乘以質量。', 'treats the heat capacity as a specific heat capacity and multiplies it by a mass.')],
             r'$(180+0.20\times4200)(30-T)=(0.030)(3.34\times10^{5})+(0.030)(4200)T$\par $T=%s$ °C' % sf(T11),
             r'$(180+0.20\times4200)(30-T)=(0.030)(3.34\times10^{5})+(0.030)(4200)T$\par $T=%s$ °C' % sf(T11)))

# MC12 由混合數據求 lf
mi, mw, t0, tf = 0.025, 0.18, 32.0, 19.5
lf12 = (mw * CW * (t0 - tf) - mi * CW * tf) / mi
w1 = mw * CW * (t0 - tf) / mi
w2 = (mw * CW * (t0 - tf) + mi * CW * tf) / mi
w3 = (mw * CW * t0 - mi * CW * tf) / mi
Q.append(mcn(2, r'一名學生把 0.025 kg、0 °C 的冰塊（已用紙巾抹乾）放入發泡膠杯內 0.18 kg、32.0 °C 的水中。冰全部熔化後，末溫為 19.5 °C。' + NL_Z + '由此求得的冰的熔解比潛熱是多少？（水的比熱容量 $=4200$ ' + CU + '）',
             r'A student puts 0.025 kg of ice cubes at 0 °C (dried with tissue paper) into 0.18 kg of water at 32.0 °C in a polystyrene cup. After all the ice melts, the final temperature is 19.5 °C. ' + NL_E + ' What value of the specific latent heat of fusion of ice is obtained? (Specific heat capacity of water $=4200$ ' + CU + ')',
             (lf12, '$' + sci(lf12) + r'$ J kg$^{-1}$'),
             [(w1, '$' + sci(w1) + r'$ J kg$^{-1}$', '漏減冰水由 0 °C 升至 19.5 °C 所吸收的能量。', 'does not subtract the energy absorbed by the ice water in warming from 0 °C to 19.5 °C.'),
              (w2, '$' + sci(w2) + r'$ J kg$^{-1}$', '把冰水升溫的能量加了而不是減去。', 'adds instead of subtracts the energy for warming the ice water.'),
              (w3, '$' + sci(w3) + r'$ J kg$^{-1}$', '水的溫度變化誤用 32.0 °C。', 'takes the temperature change of the water as 32.0 °C.')],
             r'$(0.18)(4200)(32.0-19.5)=(0.025)l_f+(0.025)(4200)(19.5)$\par $l_f=%s$ J kg$^{-1}$' % sci(lf12),
             r'$(0.18)(4200)(32.0-19.5)=(0.025)l_f+(0.025)(4200)(19.5)$\par $l_f=%s$ J kg$^{-1}$' % sci(lf12)))

# MC13 蒸汽與沸水比較（判斷）
Q.append(mcs(2, r'杯 X 和杯 Y 各盛 0.20 kg、20 °C 的水。把 10 g、100 °C 的蒸汽通入杯 X 並全部凝結；把 10 g、100 °C 的沸水倒入杯 Y。假設沒有熱量散失。以下哪些陳述是正確的？\par (1) 杯 X 的末溫比杯 Y 的高。\par (2) 兩杯最後所盛的水的質量相同。\par (3) 杯 X 中蒸汽放出的能量比杯 Y 中沸水放出的能量多一個 $(0.010)l_v$ 的數量。',
             r'Cups X and Y each contain 0.20 kg of water at 20 °C. 10 g of steam at 100 °C is passed into X and all of it condenses; 10 g of boiling water at 100 °C is poured into Y. Assume no heat loss. Which of the following statements are correct?\par (1) The final temperature in X is higher than that in Y.\par (2) The two cups finally contain the same mass of water.\par (3) The energy given out by the steam in X exceeds that given out by the boiling water in Y by exactly $(0.010)l_v$.',
             '12', ['1', '13', '123'],
             r'(1) 正確：蒸汽額外放出汽化潛熱。(2) 正確：兩杯都多了 10 g 水。(3) 錯誤：杯 X 末溫較高，凝結水冷卻的溫度變化較小，所以兩者放出能量之差小於 $(0.010)l_v$；兩者放出的能量也分別等於杯中冷水吸收的能量，而兩杯冷水升溫不同。',
             r'(1) Correct: the steam also gives out latent heat. (2) Correct: each cup gains 10 g of water. (3) Wrong: the final temperature in X is higher, so the condensed water cools through a smaller range; the difference is less than $(0.010)l_v$.'))

# MC14 冰比 0 °C 水降溫效果好（概念）
Q.append(mc(1, r'要令一杯汽水降溫，加入 30 g、0 °C 的冰比加入 30 g、0 °C 的冷水效果更好，主要原因是',
            r'To cool a glass of soda, adding 30 g of ice at 0 °C works better than adding 30 g of cold water at 0 °C. The main reason is that',
            ('冰要從汽水吸收熔解潛熱才能熔化。', 'the ice must absorb latent heat of fusion from the soda in order to melt.'),
            [('冰的比熱容量比水的小。', 'the specific heat capacity of ice is smaller than that of water.'),
             ('冰的溫度比 0 °C 的水的低。', 'ice is at a lower temperature than water at 0 °C.'),
             ('冰的密度較小，會浮在汽水表面。', 'ice is less dense and floats on the soda.')],
            r'兩者同為 0 °C，但冰熔化時要從汽水吸收大量潛熱（每 kg $3.34\times10^{5}$ J），然後冰水還要升溫，所以汽水放出更多能量，溫度降得更多。答案是 @0。冰的比熱容量較小反而令它升溫時吸熱較少；兩者溫度相同。',
             r'Both are at 0 °C, but the ice must absorb a large amount of latent heat ($3.34\times10^{5}$ J per kg) from the soda to melt, and the ice water then warms up. The soda therefore gives out more energy and cools more. The answer is @0. A smaller specific heat capacity would mean less energy absorbed; the two are at the same temperature.'))

# MC15 大量冷冰放入少量水：全部結冰
mi, ti, mw, tw = 0.20, -20, 0.010, 10
r15 = equil([(mi, 'i', ti), (mw, 'w', tw)])
assert r15[0] < 0
Q.append(mc(3, r'把 0.20 kg、$-20$ °C 的冰放入保溫杯內 0.010 kg、10 °C 的水中。' + NL_Z + '達到熱平衡時，杯內的情況是怎樣？' + DZ('wif'),
            r'0.20 kg of ice at $-20$ °C is put into 0.010 kg of water at 10 °C in an insulated cup. ' + NL_E + ' What is the situation in the cup at thermal equilibrium?' + DE('wif'),
            ('全部是冰，溫度低於 0 °C', 'all ice, below 0 °C'),
            [('冰和水共存，溫度為 0 °C', 'ice and water together at 0 °C'),
             ('全部是冰，溫度剛好為 0 °C', 'all ice, at exactly 0 °C'),
             ('全部是水，溫度高於 0 °C', 'all water, above 0 °C')],
            r'冰升溫至 0 °C 需吸收 $(0.20)(2100)(20)=%s$ J。水降至 0 °C 並全部凝固最多只放出 $(0.010)(4200)(10)+(0.010)(3.34\times10^{5})=%s$ J，不足以令冰升至 0 °C，所以水全部結冰，末溫低於 0 °C（約 $%s$ °C）。答案是 @0。'
            % (g(mi * CI * 20), g(mw * CW * tw + mw * LF), sf(r15[0], 2)),
            r'To warm the ice to 0 °C needs $(0.20)(2100)(20)=%s$ J. Cooling the water to 0 °C and freezing all of it gives out at most $(0.010)(4200)(10)+(0.010)(3.34\times10^{5})=%s$ J, which is not enough. So all the water freezes and the final temperature is below 0 °C (about $%s$ °C). The answer is @0.'
            % (g(mi * CI * 20), g(mw * CW * tw + mw * LF), sf(r15[0], 2))))

# MC16 冰與蒸汽混合
mi, ms = 0.050, 0.010
T16 = (ms * (LV + CW * 100) - mi * LF) / ((mi + ms) * CW)
chk('MC16', T16, equil([(mi, 'i', 0), (ms, 's', 100)])[0])
w1 = (ms * LV - mi * LF) / ((mi + ms) * CW)
w2 = (ms * (LV + CW * 100) - mi * LF) / (mi * CW)
w3 = ms * 100 / (mi + ms)
Q.append(mcn(3, r'在一個保溫瓶內，把 0.010 kg、100 °C 的蒸汽通入 0.050 kg、0 °C 的冰中，蒸汽全部凝結，冰全部熔化。' + NL_Z + '末溫是多少？' + DZ('wfv'),
             r'In a vacuum flask, 0.010 kg of steam at 100 °C is passed onto 0.050 kg of ice at 0 °C. All the steam condenses and all the ice melts. ' + NL_E + ' What is the final temperature?' + DE('wfv'),
             (T16, sf(T16) + ' °C'),
             [(w1, sf(w1) + ' °C', '漏計凝結水由 100 °C 冷卻至末溫放出的能量。', 'omits the cooling of the condensed water from 100 °C.'),
              (w2, sf(w2) + ' °C', '只計冰水升溫，漏計凝結水冷卻至末溫。', 'forgets that the condensed water also ends at the final temperature.'),
              (w3, sf(w3) + ' °C', '漏計兩種潛熱，當作水混合。', 'ignores both latent heats and treats them as water.')],
             r'$(0.010)(2.26\times10^{6})+(0.010)(4200)(100-T)=(0.050)(3.34\times10^{5})+(0.050)(4200)T$\par $T=%s$ °C' % sf(T16),
             r'$(0.010)(2.26\times10^{6})+(0.010)(4200)(100-T)=(0.050)(3.34\times10^{5})+(0.050)(4200)T$\par $T=%s$ °C' % sf(T16)))

# MC17 符號式
Q.append(mc(3, r'把質量為 $m$、溫度為 0 °C 的冰放入質量為 $M$、溫度為 $\theta$ 的水中，冰全部熔化，末溫為 $T$。設水的比熱容量為 $c$，冰的熔解比潛熱為 $l$。' + NL_Z + '下列哪一式正確表示 $T$？',
            r'Ice of mass $m$ at 0 °C is put into water of mass $M$ at temperature $\theta$. All the ice melts and the final temperature is $T$. Let $c$ be the specific heat capacity of water and $l$ the specific latent heat of fusion of ice. ' + NL_E + ' Which expression gives $T$?',
            r'$T=\dfrac{Mc\theta-ml}{(M+m)c}$',
            [r'$T=\dfrac{Mc\theta-ml}{Mc}$', r'$T=\dfrac{Mc\theta+ml}{(M+m)c}$', r'$T=\dfrac{M\theta}{M+m}-\dfrac{ml}{Mc}$'],
            r'$Mc(\theta-T)=ml+mcT\Rightarrow Mc\theta-ml=(M+m)cT$，所以答案是 @0。@1 漏了冰水升溫；@2 把潛熱的正負號弄錯；@3 是把兩個效應分開相加的錯誤做法。',
            r'$Mc(\theta-T)=ml+mcT\Rightarrow Mc\theta-ml=(M+m)cT$, so the answer is @0. @1 omits the warming of the ice water; @2 has the wrong sign for the latent heat; @3 wrongly adds two separate effects.'))

# MC18 加冰與加冷水的末溫差
mw, tw, ma = 0.25, 40, 0.050
Ti = (mw * CW * tw - ma * LF) / ((mw + ma) * CW)
Tw = mw * tw / (mw + ma)
d18 = Tw - Ti
chk('MC18', Ti, equil([(ma, 'i', 0), (mw, 'w', tw)])[0])
Q.append(mcn(2, r'杯 P 和杯 Q 各盛 0.25 kg、40 °C 的水。在杯 P 加入 0.050 kg、0 °C 的冰（全部熔化），在杯 Q 加入 0.050 kg、0 °C 的水。' + NL_Z + '杯 Q 的末溫比杯 P 的末溫高多少？' + DZ(),
             r'Cups P and Q each contain 0.25 kg of water at 40 °C. 0.050 kg of ice at 0 °C is added to P (all of it melts) and 0.050 kg of water at 0 °C is added to Q. ' + NL_E + ' By how much is the final temperature of Q higher than that of P?' + DE(),
             (d18, sf(d18) + ' °C'),
             [(ma * LF / (mw * CW), sf(ma * LF / (mw * CW)) + ' °C', '以為潛熱只由原來的 0.25 kg 水提供，分母漏了冰水的質量。', 'divides the latent heat by the original 0.25 kg of water only.'),
              (Ti, sf(Ti) + ' °C', '這是杯 P 的末溫，不是溫度差。', 'this is the final temperature of P, not the difference.'),
              (Tw, sf(Tw) + ' °C', '這是杯 Q 的末溫，不是溫度差。', 'this is the final temperature of Q, not the difference.')],
             r'杯 Q：$T_Q=\dfrac{(0.25)(40)}{0.30}=%s$ °C。杯 P：$(0.25)(4200)(40-T)=(0.050)(3.34\times10^{5})+(0.050)(4200)T$，$T_P=%s$ °C。差 $=%s$ °C（即潛熱 $\dfrac{ml_f}{(0.30)(4200)}$）。'
             % (sf(Tw), sf(Ti), sf(d18)),
             r'Cup Q: $T_Q=\dfrac{(0.25)(40)}{0.30}=%s$ °C. Cup P: $(0.25)(4200)(40-T)=(0.050)(3.34\times10^{5})+(0.050)(4200)T$, $T_P=%s$ °C. Difference $=%s$ °C (equal to $\dfrac{ml_f}{(0.30)(4200)}$).'
             % (sf(Tw), sf(Ti), sf(d18))))

# MC19 0 °C 冰熔化吸收的能量（易）
mi = 0.025
Q.append(mcn(1, r'把 25 g、0 °C 的冰塊放入一杯暖水中。冰塊熔化成 0 °C 的水時，從暖水吸收了多少能量？' + DZ('f'),
             r'An ice cube of mass 25 g at 0 °C is put into a cup of warm water. How much energy does it absorb from the warm water in melting into water at 0 °C?' + DE('f'),
             (mi * LF, E(mi * LF)),
             [(25 * LF, E(25 * LF), '質量未由 g 轉為 kg。', 'the mass was not converted from g to kg.'),
              (mi * LV, E(mi * LV), '誤用汽化比潛熱。', 'uses the specific latent heat of vaporization.'),
              (0.25 * LF, E(0.25 * LF), '把 25 g 誤換算為 0.25 kg。', 'converts 25 g wrongly to 0.25 kg.')],
             r'$Q=ml_f=(0.025)(3.34\times10^{5})=%s$ J' % g(mi * LF),
             r'$Q=ml_f=(0.025)(3.34\times10^{5})=%s$ J' % g(mi * LF)))

# MC20 末溫為 0 °C 而冰剛好全熔，求水初溫
mi, mw = 0.060, 0.25
th20 = mi * LF / (mw * CW)
Q.append(mcn(2, r'把 0.060 kg、0 °C 的冰放入 0.25 kg 的水中，冰剛好全部熔化，末溫為 0 °C。' + NL_Z + '水的初溫是多少？' + DZ(),
             r'0.060 kg of ice at 0 °C is put into 0.25 kg of water. The ice just melts completely and the final temperature is 0 °C. ' + NL_E + ' What was the initial temperature of the water?' + DE(),
             (th20, sf(th20) + ' °C'),
             [(mi * LF / ((mw + mi) * CW), sf(mi * LF / ((mw + mi) * CW)) + ' °C', '把冰的質量也計入放熱的水。', 'includes the ice in the mass of water giving out heat.'),
              (mi * LF / (mw * CI), sf(mi * LF / (mw * CI)) + ' °C', '誤用冰的比熱容量。', 'uses the specific heat capacity of ice.'),
              (mi * LV / (mw * CW), sf(mi * LV / (mw * CW)) + ' °C', '誤用汽化比潛熱。', 'uses the specific latent heat of vaporization.')],
             r'$(0.25)(4200)(\theta-0)=(0.060)(3.34\times10^{5})$\par $\theta=%s$ °C' % sf(th20),
             r'$(0.25)(4200)(\theta-0)=(0.060)(3.34\times10^{5})$\par $\theta=%s$ °C' % sf(th20)))

# MC21 浸浴：蒸汽注入時間
rate, mw, t0, tf = 2.0e-3, 50, 15, 40
ms21 = mw * CW * (tf - t0) / (LV + CW * (100 - tf))
t21 = ms21 / rate
chk('MC21', equil([(ms21, 's', 100), (mw, 'w', t0)])[0], tf)
Q.append(mcn(2, r'一個浴缸盛有 50 kg、15 °C 的水。以每秒 2.0 g 的速率把 100 °C 的蒸汽通入水中，蒸汽全部凝結。' + NL_Z + '要把水溫升至 40 °C，約需多久？' + DZ('wv'),
             r'A bathtub contains 50 kg of water at 15 °C. Steam at 100 °C is passed into the water at a rate of 2.0 g per second and all of it condenses. ' + NL_E + ' About how long does it take to raise the water temperature to 40 °C?' + DE('wv'),
             (t21, sf(t21) + ' s'),
             [(mw * CW * (tf - t0) / LV / rate, sf(mw * CW * (tf - t0) / LV / rate) + ' s', '漏計凝結水由 100 °C 冷卻至 40 °C。', 'omits the cooling of the condensed water from 100 °C to 40 °C.'),
              (t21 / 1000, sf(t21 / 1000) + ' s', '速率未由 g 轉為 kg。', 'the rate was not converted from g to kg.'),
              (mw * CW * (tf - t0) / (LV + CW * (100 - tf)) / rate / 60 * 1.0, sf(t21 / 60) + ' s', '把以分鐘計的答案當作秒。', 'gives the answer in minutes but labels it seconds.')],
             r'所需蒸汽：$m(2.26\times10^{6})+m(4200)(100-40)=(50)(4200)(40-15)$，$m=%s$ kg\par 時間 $=\dfrac{%s}{2.0\times10^{-3}}=%s$ s' % (sf(ms21), sf(ms21), sf(t21)),
             r'Steam needed: $m(2.26\times10^{6})+m(4200)(100-40)=(50)(4200)(40-15)$, $m=%s$ kg\par Time $=\dfrac{%s}{2.0\times10^{-3}}=%s$ s' % (sf(ms21), sf(ms21), sf(t21))))

# MC22 冰塊數目（需進位）
mw, tw, each = 0.40, 30, 0.015
need = mw * CW * tw / LF
n22 = math.ceil(need / each)
assert n22 == 11
assert math.ceil(mw * CI * tw / LF / each) == 6 and math.ceil(mw * CW * tw / (LF + CW * tw) / each) == 8
Q.append(mcn(3, r'一壺 0.40 kg、30 °C 的水要加入 0 °C 的冰塊，令水壺內最後的溫度降至 0 °C。每粒冰塊的質量是 15 g。' + NL_Z + '最少要加入多少粒冰塊？' + DZ(),
             r'Ice cubes at 0 °C are added to a jug of 0.40 kg of water at 30 °C so that the final temperature in the jug falls to 0 °C. Each ice cube has a mass of 15 g. ' + NL_E + ' What is the minimum number of ice cubes needed?' + DE(),
             (11, '11'),
             [(10, '10', '把 10.06 四捨五入成 10；10 粒冰全部熔化後水溫仍高於 0 °C。', 'rounds 10.06 down to 10; after 10 cubes melt the water is still above 0 °C.'),
              (6, '6', '誤用冰的比熱容量計算水放出的能量（得 5.03 粒，進位為 6 粒）。', 'uses the specific heat capacity of ice for the water (giving 5.03, rounded up to 6).'),
              (8, '8', '多計了冰水升溫至 30 °C 的能量（得 7.30 粒，進位為 8 粒）；其實末溫是 0 °C，冰水不會升溫。', 'also adds energy for the ice water warming to 30 °C (giving 7.30, rounded up to 8); the final temperature is 0 °C, so the ice water does not warm up.')],
             r'水降至 0 °C 放出 $(0.40)(4200)(30)=%s$ J，可熔化 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg 冰，即 $\dfrac{%s}{0.015}=%s$ 粒。10 粒不足以令水降至 0 °C，所以最少要 11 粒。'
             % (g(mw * CW * tw), g(mw * CW * tw), sf(need), sf(need), sf(need / each)),
             r'Cooling to 0 °C the water gives out $(0.40)(4200)(30)=%s$ J, which melts $\dfrac{%s}{3.34\times10^{5}}=%s$ kg of ice, i.e. $\dfrac{%s}{0.015}=%s$ cubes. 10 cubes are not enough to bring the water to 0 °C, so at least 11 cubes are needed.'
             % (g(mw * CW * tw), g(mw * CW * tw), sf(need), sf(need), sf(need / each))))

# MC23 燙傷比較：能量比
m = 1.0
r23 = (LV + CW * 65) / (CW * 65)
Q.append(mcn(2, r'皮膚溫度為 35 °C。比較等質量的 100 °C 蒸汽和 100 °C 沸水落在皮膚上，最後都變成 35 °C 的水。蒸汽放出的能量是沸水放出的能量的多少倍？' + DZ('wv'),
             r'Skin is at 35 °C. Equal masses of steam at 100 °C and boiling water at 100 °C fall on the skin and both finally become water at 35 °C. How many times the energy given out by the boiling water is the energy given out by the steam?' + DE('wv'),
             (r23, sf(r23)),
             [(LV / (CW * 65), sf(LV / (CW * 65)), '只把潛熱與沸水放出的能量比較，漏了蒸汽凝結後也要冷卻。', 'compares only the latent heat with the energy from the water, omitting the cooling of the condensed steam.'),
              ((LV + CW * 100) / (CW * 100), sf((LV + CW * 100) / (CW * 100)), '溫度變化誤用 100 °C。', 'takes the temperature change as 100 °C.'),
              (1 / r23, sf(1 / r23), '比例倒轉（求了沸水放出的能量是蒸汽的多少倍）。', 'inverts the ratio (finds how many times the energy from the steam the energy from the boiling water is).')],
             r'每 kg：蒸汽放出 $2.26\times10^{6}+(4200)(65)=%s$ J；沸水放出 $(4200)(65)=%s$ J。比值 $=%s$。' % (sci(LV + CW * 65), g(CW * 65), sf(r23)),
             r'Per kg: steam gives out $2.26\times10^{6}+(4200)(65)=%s$ J; boiling water gives out $(4200)(65)=%s$ J. Ratio $=%s$.' % (sci(LV + CW * 65), g(CW * 65), sf(r23))))

# MC24 冰格冰塊 −18 °C 放入可樂
n, each, ti, mw, tw = 4, 0.020, -18, 0.30, 25
mi = n * each
T24 = (mw * CW * tw - mi * CI * 18 - mi * LF) / ((mw + mi) * CW)
chk('MC24', T24, equil([(mi, 'i', ti), (mw, 'w', tw)])[0])
Q.append(mcn(2, r'從冰格取出 4 粒各 20 g、$-18$ °C 的冰塊，放入 0.30 kg、25 °C 的可樂中，冰塊全部熔化。可樂的比熱容量與水相同。' + NL_Z + '末溫是多少？' + DZ('wif'),
             r'Four ice cubes, each of mass 20 g at $-18$ °C, are taken from a freezer and put into 0.30 kg of cola at 25 °C. All the ice melts. The specific heat capacity of cola is the same as that of water. ' + NL_E + ' What is the final temperature?' + DE('wif'),
             (T24, sf(T24) + ' °C'),
             [((mw * CW * tw - each * CI * 18 - each * LF) / ((mw + each) * CW), sf((mw * CW * tw - each * CI * 18 - each * LF) / ((mw + each) * CW)) + ' °C', '只計算了一粒冰塊。', 'counts only one ice cube.'),
              ((mw * CW * tw - mi * LF) / ((mw + mi) * CW), sf((mw * CW * tw - mi * LF) / ((mw + mi) * CW)) + ' °C', '漏計冰由 $-18$ °C 升溫至 0 °C。', 'omits warming the ice from $-18$ °C to 0 °C.'),
              ((mw * CW * tw - mi * CI * 18 - mi * LF) / (mw * CW), sf((mw * CW * tw - mi * CI * 18 - mi * LF) / (mw * CW)) + ' °C', '漏計冰水由 0 °C 升溫。', 'omits the warming of the ice water from 0 °C.')],
             r'冰的總質量 $=4\times0.020=0.080$ kg\par $(0.30)(4200)(25-T)=(0.080)(2100)(18)+(0.080)(3.34\times10^{5})+(0.080)(4200)T$\par $T=%s$ °C' % sf(T24),
             r'Total mass of ice $=4\times0.020=0.080$ kg\par $(0.30)(4200)(25-T)=(0.080)(2100)(18)+(0.080)(3.34\times10^{5})+(0.080)(4200)T$\par $T=%s$ °C' % sf(T24)))

# MC25 能量線圖讀末溫（圖）
mw25, tw25, mi25 = 0.30, 30, 0.050
T25 = (mw25 * CW * tw25 - mi25 * LF) / ((mw25 + mi25) * CW)
chk('MC25', T25, equil([(mi25, 'i', 0), (mw25, 'w', tw25)])[0])
QA = lambda t: mw25 * CW * (tw25 - t) / 1000
QB = lambda t: (mi25 * LF + mi25 * CW * t) / 1000


def fig25(L):
    lab = {'zh': ('水', '冰', '$T$ / °C', '能量 / kJ'), 'en': ('water', 'ice', '$T$ / °C', 'energy / kJ')}[L]
    return graph(30, 5, 40, 5, lab[2], lab[3], [([(0, QA(0)), (30, QA(30))], 'thick'), ([(0, QB(0)), (30, QB(30))], 'thick,dashed')],
                 u=0.8, labels=[(4.5, 35, lab[0], 'right'), (24, 22.4, lab[1], 'above')])


Q.append(mcn(2, r'把 0.050 kg、0 °C 的冰放入 0.30 kg、30 °C 的水中。圖中實線（標示「水」）表示末溫為 $T$ 時水放出的能量，虛線（標示「冰」）表示末溫為 $T$ 時冰（熔化並升溫至 $T$）吸收的能量。' + NL_Z + '由圖可知，末溫約為多少？',
             r'0.050 kg of ice at 0 °C is put into 0.30 kg of water at 30 °C. In the graph, the solid line (labelled water) shows the energy given out by the water if the final temperature is $T$, and the dashed line (labelled ice) shows the energy absorbed by the ice (melting and then warming to $T$). ' + NL_E + ' From the graph, what is the final temperature?',
             (T25, '%.0f °C' % T25),
             [(QB(0) / (mw25 * CW / 1000) * 0 + 30 - QB(0) / (mw25 * CW / 1000), '%.0f °C' % (30 - QB(0) / (mw25 * CW / 1000)), '只讀實線在能量等於 16.7 kJ（熔冰所需）時的溫度，漏了冰水升溫。', 'reads the solid line at 16.7 kJ (energy to melt the ice) only, omitting the warming of the ice water.'),
              (0.0001, '0 °C', '以為冰未能全部熔化。', 'assumes not all the ice melts.'),
              (30.0, '30 °C', '把水的初溫當作末溫。', 'takes the initial water temperature as the final temperature.')],
             r'末溫時水放出的能量等於冰吸收的能量，即兩線的交點：$T\approx%s$ °C（計算：$(0.30)(4200)(30-T)=(0.050)(3.34\times10^{5})+(0.050)(4200)T$，$T=%s$ °C）。' % ('%.0f' % T25, sf(T25)),
             r'At the final temperature the energy given out by the water equals the energy absorbed by the ice, i.e. where the two lines cross: $T\approx%s$ °C (check: $(0.30)(4200)(30-T)=(0.050)(3.34\times10^{5})+(0.050)(4200)T$, $T=%s$ °C).' % ('%.0f' % T25, sf(T25)),
             **ff(fig25)))

# MC26 熱金屬塊放在冰上（圖）
mb, cb, tb = 0.40, 450, 150
m26 = mb * cb * tb / LF
chk('MC26', 1.0 - equil([(1.0, 'i', 0)], mb * cb, tb)[1], m26)
Q.append(mcn(2, r'一塊 0.40 kg、150 °C 的金屬塊放在一大塊 0 °C 的冰的凹洞內，再蓋上冰蓋，如圖所示。金屬的比熱容量是 450 ' + CU + r'。假設冰塊與周圍沒有熱交換。金屬塊最後令多少冰熔化？' + DZ('f'),
             r'A metal block of mass 0.40 kg at 150 °C is placed in a cavity in a large block of ice at 0 °C and covered with an ice lid, as shown. The specific heat capacity of the metal is 450 ' + CU + r'. Assume no heat exchange between the ice and the surroundings. What mass of ice is melted by the block?' + DE('f'),
             (m26, sf(m26) + ' kg'),
             [(mb * CW * tb / LF, sf(mb * CW * tb / LF) + ' kg', '誤用水的比熱容量計算金屬塊放出的能量。', 'uses the specific heat capacity of water for the metal.'),
              (mb * cb * tb / LV, sf(mb * cb * tb / LV) + ' kg', '誤用汽化比潛熱。', 'uses the specific latent heat of vaporization.'),
              (mb * cb * 50 / LF, sf(mb * cb * 50 / LF) + ' kg', '以為金屬塊只降至 100 °C。', 'assumes the block cools only to 100 °C.')],
             r'金屬塊最後降至 0 °C：$(0.40)(450)(150-0)=m(3.34\times10^{5})$\par $m=%s$ kg' % sf(m26),
             r'The block finally cools to 0 °C: $(0.40)(450)(150-0)=m(3.34\times10^{5})$\par $m=%s$ kg' % sf(m26),
             **ff(lambda L: block_ice_fig(L, '0.40 kg', '150 °C'))))

# MC27 蒸汽通入水的能量方程
Q.append(mc(1, r'質量為 $m_s$ 的 100 °C 蒸汽通入質量為 $m_w$、溫度為 $\theta$ 的水中，全部凝結，末溫為 $T$。設 $c$ 為水的比熱容量，$l_v$ 為水的汽化比潛熱。' + NL_Z + '下列哪一條方程正確？',
            r'Steam of mass $m_s$ at 100 °C is passed into water of mass $m_w$ at temperature $\theta$. All of it condenses and the final temperature is $T$. Let $c$ be the specific heat capacity of water and $l_v$ the specific latent heat of vaporization. ' + NL_E + ' Which equation is correct?',
            r'$m_sl_v+m_sc(100-T)=m_wc(T-\theta)$',
            [r'$m_sl_v=m_wc(T-\theta)$', r'$m_sl_v+m_sc(100-T)=m_wc(100-\theta)$', r'$m_sl_v-m_sc(100-T)=m_wc(T-\theta)$'],
            r'蒸汽放出：凝結潛熱 $m_sl_v$ ＋ 凝結水由 100 °C 冷卻至 $T$ 的 $m_sc(100-T)$；冷水吸收 $m_wc(T-\theta)$。答案是 @0。@1 漏了凝結水冷卻；@2 冷水的溫度變化錯；@3 正負號錯。',
            r'The steam gives out the latent heat $m_sl_v$ plus $m_sc(100-T)$ as the condensed water cools to $T$; the cold water absorbs $m_wc(T-\theta)$. The answer is @0. @1 omits the cooling of the condensed water; @2 has the wrong temperature change for the cold water; @3 has the wrong sign.'))

# MC28 蒸汽通到大冰塊上
ms = 0.020
m28 = ms * (LV + CW * 100) / LF
chk('MC28', 5.0 - equil([(5.0, 'i', 0), (ms, 's', 100)])[1], m28)
Q.append(mcn(2, r'把 0.020 kg、100 °C 的蒸汽通到一大塊 0 °C 的冰上，蒸汽全部凝結，凝結成的水最後也是 0 °C。' + NL_Z + '有多少冰熔化？' + DZ('wfv'),
             r'0.020 kg of steam at 100 °C is passed onto a large block of ice at 0 °C. All the steam condenses and the condensed water finally reaches 0 °C. ' + NL_E + ' What mass of ice melts?' + DE('wfv'),
             (m28, sf(m28) + ' kg'),
             [(ms * LV / LF, sf(ms * LV / LF) + ' kg', '漏計凝結水由 100 °C 冷卻至 0 °C 放出的能量。', 'omits the cooling of the condensed water from 100 °C to 0 °C.'),
              (ms * CW * 100 / LF, sf(ms * CW * 100 / LF) + ' kg', '漏計凝結潛熱。', 'omits the latent heat of condensation.'),
              (m28 + ms, sf(m28 + ms) + ' kg', '把凝結成的水也當作熔化的冰。', 'counts the condensed steam as melted ice.')],
             r'$(0.020)(2.26\times10^{6})+(0.020)(4200)(100-0)=m(3.34\times10^{5})$\par $m=%s$ kg' % sf(m28),
             r'$(0.020)(2.26\times10^{6})+(0.020)(4200)(100-0)=m(3.34\times10^{5})$\par $m=%s$ kg' % sf(m28)))

# MC29 兩個金屬球放在冰上（判斷）
Q.append(mcs(3, r'兩個用同一種金屬造的球 X 和 Y 分別放在兩大塊 0 °C 的冰上，兩球最後都降至 0 °C。X 的質量為 $m$，初溫為 $2\theta$；Y 的質量為 $2m$，初溫為 $\theta$（$\theta$ 以 °C 計）。假設沒有熱量散失到周圍。以下哪些陳述是正確的？\par (1) 兩球熔化的冰的質量相同。\par (2) X 放出的能量比 Y 的多，因為 X 較熱。\par (3) 若 Y 的初溫是 $2\theta$，它熔化的冰會是 X 熔化的兩倍。',
             r'Two balls X and Y made of the same metal are placed on two large blocks of ice at 0 °C, and both finally cool to 0 °C. X has mass $m$ and initial temperature $2\theta$; Y has mass $2m$ and initial temperature $\theta$ ($\theta$ in °C). Assume no heat loss to the surroundings. Which of the following statements are correct?\par (1) The two balls melt the same mass of ice.\par (2) X gives out more energy than Y because X is hotter.\par (3) If Y were at $2\theta$ initially, it would melt twice as much ice as X.',
             '13', ['1', '2', '12'],
             r'X 放出 $mc(2\theta)$，Y 放出 $(2m)c\theta$，兩者相等，所以熔化的冰相同，(1) 對、(2) 錯。若 Y 為 $2\theta$，它放出 $(2m)c(2\theta)=2\times mc(2\theta)$，熔冰是 X 的兩倍，(3) 對。',
             r'X gives out $mc(2\theta)$ and Y gives out $(2m)c\theta$; these are equal, so (1) is correct and (2) is wrong. If Y were at $2\theta$ it would give out $(2m)c(2\theta)=2\times mc(2\theta)$, melting twice as much ice, so (3) is correct.'))

# MC30 威士忌冰球（−10 °C）
mi, ti, md, cd, td = 0.060, -10, 0.050, 3800, 20
melt30 = (md * cd * td - mi * CI * 10) / LF
r30 = equil([(mi, 'i', ti)], md * cd, td)
chk('MC30', mi - r30[1], melt30)
Q.append(mcn(2, r'把一個 0.060 kg、$-10$ °C 的冰球放入 0.050 kg、20 °C 的飲品中。飲品的比熱容量是 3800 ' + CU + '。' + NL_Z + '達到熱平衡時，有多少冰熔化？' + DZ('if'),
             r'An ice ball of mass 0.060 kg at $-10$ °C is put into 0.050 kg of a drink at 20 °C. The specific heat capacity of the drink is 3800 ' + CU + '. ' + NL_E + ' What mass of ice has melted at thermal equilibrium?' + DE('if'),
             (melt30, sf(melt30 * 1000) + ' g'),
             [(md * cd * td / LF, sf(md * cd * td / LF * 1000) + ' g', '漏計冰球由 $-10$ °C 升溫至 0 °C 所吸收的能量。', 'omits the energy to warm the ice ball from $-10$ °C to 0 °C.'),
              ((md * CW * td - mi * CI * 10) / LF, sf((md * CW * td - mi * CI * 10) / LF * 1000) + ' g', '飲品誤用水的比熱容量。', 'uses the specific heat capacity of water for the drink.'),
              ((md * cd * td - mi * CW * 10) / LF, sf((md * cd * td - mi * CW * 10) / LF * 1000) + ' g', '冰球升溫誤用水的比熱容量。', 'uses the specific heat capacity of water to warm the ice.')],
             r'飲品降至 0 °C 放出 $(0.050)(3800)(20)=%s$ J；冰球升至 0 °C 吸收 $(0.060)(2100)(10)=%s$ J；餘下 %s J 只可熔化 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg（少於 0.060 kg），所以末溫為 0 °C，熔化了約 %s g。'
             % (g(md * cd * td), g(mi * CI * 10), g(md * cd * td - mi * CI * 10), g(md * cd * td - mi * CI * 10), sci(melt30), sf(melt30 * 1000)),
             r'Drink cooling to 0 °C gives out $(0.050)(3800)(20)=%s$ J; warming the ice ball to 0 °C needs $(0.060)(2100)(10)=%s$ J; the remaining %s J melts only $\dfrac{%s}{3.34\times10^{5}}=%s$ kg (less than 0.060 kg), so the final temperature is 0 °C and about %s g melts.'
             % (g(md * cd * td), g(mi * CI * 10), g(md * cd * td - mi * CI * 10), g(md * cd * td - mi * CI * 10), sci(melt30), sf(melt30 * 1000))))

# MC31 剩冰求水初溫
mi, mw, left = 0.050, 0.20, 0.010
th31 = (mi - left) * LF / (mw * CW)
chk('MC31', equil([(mi, 'i', 0), (mw, 'w', th31)])[1], left)
Q.append(mcn(3, r'把 0.050 kg、0 °C 的冰放入 0.20 kg 的水中。達到熱平衡時，杯內仍有 0.010 kg 冰未熔化。' + NL_Z + '水的初溫是多少？' + DZ(),
             r'0.050 kg of ice at 0 °C is put into 0.20 kg of water. At thermal equilibrium, 0.010 kg of ice remains unmelted. ' + NL_E + ' What was the initial temperature of the water?' + DE(),
             (th31, sf(th31) + ' °C'),
             [(mi * LF / (mw * CW), sf(mi * LF / (mw * CW)) + ' °C', '以為 0.050 kg 冰全部熔化。', 'assumes all 0.050 kg of ice melts.'),
              (left * LF / (mw * CW), sf(left * LF / (mw * CW)) + ' °C', '以為只熔化了 0.010 kg 冰。', 'takes the melted mass as 0.010 kg.'),
              ((mi - left) * LF / ((mw + mi) * CW), sf((mi - left) * LF / ((mw + mi) * CW)) + ' °C', '把冰的質量也計入放熱的水。', 'includes the ice in the mass of water giving out heat.')],
             r'熔化的冰 $=0.050-0.010=0.040$ kg，末溫為 0 °C。\par $(0.20)(4200)(\theta-0)=(0.040)(3.34\times10^{5})$，$\theta=%s$ °C' % sf(th31),
             r'Ice melted $=0.050-0.010=0.040$ kg and the final temperature is 0 °C.\par $(0.20)(4200)(\theta-0)=(0.040)(3.34\times10^{5})$, $\theta=%s$ °C' % sf(th31)))

# MC32 冰熔化期間冰的溫度
Q.append(mc(1, r'把一些 0 °C 的冰塊放入一杯 25 °C 的水中並攪拌。在冰塊熔化期間（冰仍未熔完），冰塊的溫度',
            r'Some ice cubes at 0 °C are put into a cup of water at 25 °C and stirred. While the ice cubes are melting (some ice still remains), the temperature of the ice cubes',
            ('保持 0 °C，因為吸收的能量用來熔化冰。', 'stays at 0 °C because the energy absorbed is used to melt the ice.'),
            [('逐漸上升，直至與水同溫。', 'rises gradually until it equals that of the water.'),
             ('逐漸下降，因為冰把熱傳給水。', 'falls gradually because the ice gives heat to the water.'),
             ('先上升，後下降。', 'first rises, then falls.')],
            r'冰熔化時，吸收的能量用來增加分子勢能（打破分子間的束縛），分子平均動能不變，所以溫度保持 0 °C。能量由較熱的水傳給冰，不是反方向。答案是 @0。',
            r'While melting, the energy absorbed increases the potential energy of the molecules; their average kinetic energy is unchanged, so the temperature stays at 0 °C. Energy flows from the warmer water to the ice, not the other way. The answer is @0.'))

# MC33 蒸汽與冰製成 50 °C 的水：質量比
r33 = (LF + CW * 50) / (LV + CW * 50)
chk('MC33', equil([(r33, 's', 100), (1.0, 'i', 0)])[0], 50)
Q.append(mcn(3, r'把 100 °C 的蒸汽通入 0 °C 的冰中，要令兩者最後全部變成 50 °C 的水。' + NL_Z + '所需蒸汽的質量與冰的質量之比是多少？' + DZ('wfv'),
             r'Steam at 100 °C is passed into ice at 0 °C so that both finally become water at 50 °C. ' + NL_E + ' What is the ratio of the mass of steam to the mass of ice needed?' + DE('wfv'),
             (r33, sf(r33)),
             [(LF / LV, sf(LF / LV), '只比較兩種潛熱，漏了 50 °C 的溫度變化。', 'compares the two latent heats only, omitting the temperature changes.'),
              (1 / r33, sf(1 / r33), '把比例倒轉（冰比蒸汽）。', 'inverts the ratio (ice to steam).'),
              ((LF + CW * 50) / LV, sf((LF + CW * 50) / LV), '漏計凝結水由 100 °C 冷卻至 50 °C。', 'omits the cooling of the condensed water from 100 °C to 50 °C.')],
             r'$m_s(2.26\times10^{6})+m_s(4200)(50)=m_i(3.34\times10^{5})+m_i(4200)(50)$\par $\dfrac{m_s}{m_i}=\dfrac{3.34\times10^{5}+2.10\times10^{5}}{2.26\times10^{6}+2.10\times10^{5}}=%s$' % sf(r33),
             r'$m_s(2.26\times10^{6})+m_s(4200)(50)=m_i(3.34\times10^{5})+m_i(4200)(50)$\par $\dfrac{m_s}{m_i}=\dfrac{3.34\times10^{5}+2.10\times10^{5}}{2.26\times10^{6}+2.10\times10^{5}}=%s$' % sf(r33)))

# MC34 兩杯水 + 冰
T34 = (0.10 * CW * 60 + 0.10 * CW * 20 - 0.020 * LF) / (0.22 * CW)
chk('MC34', T34, equil([(0.10, 'w', 60), (0.10, 'w', 20), (0.020, 'i', 0)])[0])
Q.append(mcn(2, r'把 0.10 kg、60 °C 的水和 0.10 kg、20 °C 的水倒入一個發泡膠杯，再加入 0.020 kg、0 °C 的冰，冰全部熔化。' + NL_Z + '末溫是多少？' + DZ(),
             r'0.10 kg of water at 60 °C and 0.10 kg of water at 20 °C are poured into a polystyrene cup, and then 0.020 kg of ice at 0 °C is added. All the ice melts. ' + NL_E + ' What is the final temperature?' + DE(),
             (T34, sf(T34) + ' °C'),
             [(0.2 * 40 / 0.22, sf(0.2 * 40 / 0.22) + ' °C', '漏計冰的熔解潛熱。', 'omits the latent heat of fusion.'),
              ((0.2 * CW * 40 - 0.02 * LF) / (0.2 * CW), sf((0.2 * CW * 40 - 0.02 * LF) / (0.2 * CW)) + ' °C', '漏計冰水由 0 °C 升溫。', 'omits the warming of the ice water.'),
              (80 / 3, sf(80 / 3) + ' °C', '把三個溫度直接平均。', 'simply averages the three temperatures.')],
             r'能量守恆（以 $T$ 為末溫）：\par $(0.10)(4200)(60-T)=(0.10)(4200)(T-20)+(0.020)(3.34\times10^{5})+(0.020)(4200)T$\par $T=%s$ °C' % sf(T34),
             r'Conservation of energy with final temperature $T$:\par $(0.10)(4200)(60-T)=(0.10)(4200)(T-20)+(0.020)(3.34\times10^{5})+(0.020)(4200)T$\par $T=%s$ °C' % sf(T34)))

# MC35 令末溫更低的因素
Q.append(mcs(1, r'把冰塊放入一杯暖水中，冰塊全部熔化。只改變以下其中一項，其他條件不變，哪些改變會令末溫更低？\par (1) 加入質量較大的冰塊\par (2) 使用初溫較低（低於 0 °C）的冰塊\par (3) 使用較多同溫的暖水',
             r'Ice cubes are put into a cup of warm water and all the ice melts. If only one of the following is changed, with other conditions unchanged, which changes would make the final temperature lower?\par (1) using a larger mass of ice\par (2) using ice at a lower initial temperature (below 0 °C)\par (3) using more warm water at the same temperature',
             '12', ['1', '13', '123'],
             r'(1) 冰多了，吸收更多潛熱，末溫較低。(2) 冰要先升溫至 0 °C，多吸收能量，末溫較低。(3) 暖水較多，可放出的能量較多，末溫反而較高。',
             r'(1) More ice absorbs more latent heat, so the final temperature is lower. (2) Colder ice must first warm to 0 °C, absorbing more energy, so the final temperature is lower. (3) More warm water can give out more energy, so the final temperature is higher.'))

# MC36 蒸汽通入水直至開始沸騰
mw, t0 = 0.25, 20
m36 = mw * CW * (100 - t0) / LV
Q.append(mcn(1, r'把 100 °C 的蒸汽不斷通入 0.25 kg、20 °C 的水中。' + NL_Z + '在水開始沸騰之前，最多有多少蒸汽可以在水中凝結？' + DZ('wv'),
             r'Steam at 100 °C is continuously passed into 0.25 kg of water at 20 °C. ' + NL_E + ' What is the maximum mass of steam that can condense in the water before the water starts to boil?' + DE('wv'),
             (m36, sf(m36) + ' kg'),
             [(mw * CW * 80 / (LV + CW * 80), sf(mw * CW * 80 / (LV + CW * 80)) + ' kg', '多計了凝結水冷卻的能量；水沸騰時凝結水仍是 100 °C，不會冷卻。', 'adds a cooling term for the condensed water; it stays at 100 °C.'),
              (mw * CW * t0 / LV, sf(mw * CW * t0 / LV) + ' kg', '溫度變化誤用 20 °C。', 'takes the temperature change as 20 °C.'),
              (mw * CW * 80 / LF, sf(mw * CW * 80 / LF) + ' kg', '誤用熔解比潛熱。', 'uses the specific latent heat of fusion.')],
             r'水升至 100 °C 吸收 $(0.25)(4200)(80)=%s$ J，凝結水仍為 100 °C：\par $m(2.26\times10^{6})=%s$，$m=%s$ kg' % (g(mw * CW * 80), g(mw * CW * 80), sf(m36)),
             r'Warming the water to 100 °C needs $(0.25)(4200)(80)=%s$ J; the condensed water stays at 100 °C:\par $m(2.26\times10^{6})=%s$, $m=%s$ kg' % (g(mw * CW * 80), g(mw * CW * 80), sf(m36))))

# MC37 蒸汽實驗末溫偏低的原因
Q.append(mcs(3, r'一名學生把蒸汽通入發泡膠杯內的冷水中，再由杯和水的質量增加計算所凝結的蒸汽，並預計末溫。實際量得的末溫比預計的低。以下哪些可能是原因？\par (1) 杯內的水有熱量散失到周圍。\par (2) 部分蒸汽在導管內已凝結成水滴，這些水滴才流入杯中。\par (3) 發泡膠杯吸收了一些熱量。',
             r'A student passes steam into cold water in a polystyrene cup. From the increase in mass of the cup and water, the mass of steam condensed is found and the final temperature is predicted. The measured final temperature is lower than predicted. Which of the following are possible reasons?\par (1) Heat is lost from the water to the surroundings.\par (2) Some steam condenses into droplets in the delivery tube before the droplets flow into the cup.\par (3) The polystyrene cup absorbs some heat.',
             '123', ['12', '13', '23'],
             r'三者都會令水實際得到的能量少於預計：(1) 熱量散失；(2) 流入的水滴已在導管放出潛熱，但仍被計作蒸汽；(3) 杯吸熱（雖然發泡膠吸熱少，但不是零）。',
             r'All three make the water receive less energy than predicted: (1) heat loss; (2) the droplets released their latent heat in the tube but are counted as steam; (3) the cup absorbs heat (small but not zero).'))

# MC38 由末溫求冰的質量
mw, tw, tf = 0.30, 45, 12
m38 = mw * CW * (tw - tf) / (LF + CW * tf)
chk('MC38', equil([(m38, 'i', 0), (mw, 'w', tw)])[0], tf)
Q.append(mcn(2, r'把一些 0 °C 的冰放入 0.30 kg、45 °C 的水中，冰全部熔化後，末溫為 12 °C。' + NL_Z + '冰的質量是多少？' + DZ(),
             r'Some ice at 0 °C is put into 0.30 kg of water at 45 °C. After all the ice melts, the final temperature is 12 °C. ' + NL_E + ' What is the mass of the ice?' + DE(),
             (m38, sf(m38) + ' kg'),
             [(mw * CW * (tw - tf) / LF, sf(mw * CW * (tw - tf) / LF) + ' kg', '漏計冰水由 0 °C 升至 12 °C。', 'omits the warming of the ice water from 0 °C to 12 °C.'),
              (mw * CW * tw / (LF + CW * tf), sf(mw * CW * tw / (LF + CW * tf)) + ' kg', '水的溫度變化誤用 45 °C。', 'takes the temperature change of the water as 45 °C.'),
              (mw * CW * (tw - tf) / (LF - CW * tf), sf(mw * CW * (tw - tf) / (LF - CW * tf)) + ' kg', '把冰水升溫的能量減去而不是加上。', 'subtracts instead of adds the energy for warming the ice water.')],
             r'$(0.30)(4200)(45-12)=m(3.34\times10^{5})+m(4200)(12)$\par $m=%s$ kg' % sf(m38),
             r'$(0.30)(4200)(45-12)=m(3.34\times10^{5})+m(4200)(12)$\par $m=%s$ kg' % sf(m38)))

# MC39 冰量加倍
mw, tw = 0.40, 40
m39 = mw * CW * 20 / (LF + CW * 20)
T39 = (mw * CW * tw - 2 * m39 * LF) / ((mw + 2 * m39) * CW)
chk('MC39a', equil([(m39, 'i', 0), (mw, 'w', tw)])[0], 20)
chk('MC39b', equil([(2 * m39, 'i', 0), (mw, 'w', tw)])[0], T39)
Q.append(mcn(3, r'把質量為 $m$、0 °C 的冰放入 0.40 kg、40 °C 的水中，冰全部熔化後末溫為 20 °C。若改為放入質量為 $2m$、0 °C 的冰（水的質量及初溫不變），末溫是多少？' + NL_Z + DZ(),
             r'Ice of mass $m$ at 0 °C is put into 0.40 kg of water at 40 °C. After all the ice melts the final temperature is 20 °C. If ice of mass $2m$ at 0 °C is used instead (same mass and initial temperature of water), what is the final temperature? ' + NL_E + DE(),
             (T39, sf(T39) + ' °C'),
             [(0.0001, '0 °C', '以為冰加倍便剛好令水降至 0 °C；其實 $2m$ 的冰仍可全部熔化。', 'assumes doubling the ice brings the water exactly to 0 °C; in fact the $2m$ of ice can still all melt.'),
              (10.0, '10.0 °C', '以為溫度降幅與冰的質量成正比（20 °C 的一半）。', 'assumes the final temperature is halved.'),
              ((mw * CW * tw - 2 * m39 * LF) / (mw * CW), sf((mw * CW * tw - 2 * m39 * LF) / (mw * CW)) + ' °C', '漏計冰水升溫。', 'omits the warming of the ice water.')],
             r'由第一次：$(0.40)(4200)(20)=m(3.34\times10^{5}+4200\times20)$，$m=%s$ kg。\par 第二次：$(0.40)(4200)(40-T)=(2m)(3.34\times10^{5})+(2m)(4200)T$，$T=%s$ °C' % (sf(m39), sf(T39)),
             r'First case: $(0.40)(4200)(20)=m(3.34\times10^{5}+4200\times20)$, $m=%s$ kg.\par Second case: $(0.40)(4200)(40-T)=(2m)(3.34\times10^{5})+(2m)(4200)T$, $T=%s$ °C' % (sf(m39), sf(T39))))

# MC40 魚缸放冰袋
mi, mw, tw = 0.80, 20, 29
T40 = (mw * CW * tw - mi * LF) / ((mw + mi) * CW)
chk('MC40', T40, equil([(mi, 'i', 0), (mw, 'w', tw)])[0])
Q.append(mcn(1, r'夏天，一個魚缸盛有 20 kg、29 °C 的水。把一個盛着 0.80 kg、0 °C 的冰的密封膠袋放入魚缸，冰全部熔化（熔成的水留在袋內，最後與魚缸的水同溫）。假設沒有熱量散失，膠袋吸收的熱量可忽略。魚缸的水最後的溫度是多少？' + DZ(),
             r'In summer, a fish tank contains 20 kg of water at 29 °C. A sealed plastic bag containing 0.80 kg of ice at 0 °C is put into the tank and all the ice melts (the melted water stays in the bag and finally reaches the same temperature as the tank water). Assume no heat loss and that the heat absorbed by the bag is negligible. What is the final temperature of the tank water?' + DE(),
             (T40, sf(T40) + ' °C'),
             [((mw * CW * tw - mi * LF) / (mw * CW), sf((mw * CW * tw - mi * LF) / (mw * CW)) + ' °C', '漏計袋內冰水由 0 °C 升溫。', 'omits the warming of the melted water in the bag.'),
              (mw * tw / (mw + mi), sf(mw * tw / (mw + mi)) + ' °C', '漏計熔解潛熱。', 'omits the latent heat of fusion.'),
              ((mw * CW * tw - mi * LF) / (mw * CW + mi * CI), sf((mw * CW * tw - mi * LF) / (mw * CW + mi * CI)) + ' °C', '袋內冰水升溫誤用冰的比熱容量。', 'uses the specific heat capacity of ice for the melted water.')],
             r'$(20)(4200)(29-T)=(0.80)(3.34\times10^{5})+(0.80)(4200)T$\par $T=%s$ °C' % sf(T40),
             r'$(20)(4200)(29-T)=(0.80)(3.34\times10^{5})+(0.80)(4200)T$\par $T=%s$ °C' % sf(T40)))

# MC41 冰吸收的總能量
mi, tf = 0.050, 10
E41 = mi * (LF + CW * tf)
Q.append(mcn(1, r'0.050 kg、0 °C 的冰放入一杯水中，全部熔化，末溫為 10 °C。冰（包括熔化後的冰水）共吸收了多少能量？' + DZ('wif'),
             r'0.050 kg of ice at 0 °C is put into a cup of water. All of it melts and the final temperature is 10 °C. How much energy is absorbed by the ice (including the melted ice water)?' + DE('wif'),
             (E41, E(E41)),
             [(mi * LF, E(mi * LF), '只計熔化，漏了冰水升溫。', 'counts only melting, omitting the warming of the ice water.'),
              (mi * (LF + CI * tf), E(mi * (LF + CI * tf)), '冰水升溫誤用冰的比熱容量。', 'uses the specific heat capacity of ice for the ice water.'),
              (mi * CW * tf, E(mi * CW * tf), '只計升溫，漏了潛熱。', 'counts only the warming, omitting the latent heat.')],
             r'$Q=ml_f+mc\Delta T=(0.050)(3.34\times10^{5})+(0.050)(4200)(10)=%s$ J' % g(E41),
             r'$Q=ml_f+mc\Delta T=(0.050)(3.34\times10^{5})+(0.050)(4200)(10)=%s$ J' % g(E41)))

# MC42 −10 °C 冰未全熔，求剩冰
mi, ti, mw, tw = 0.10, -10, 0.10, 20
rem42 = mi - (mw * CW * tw - mi * CI * 10) / LF
chk('MC42', rem42, equil([(mi, 'i', ti), (mw, 'w', tw)])[1])
Q.append(mcn(3, r'把 0.10 kg、$-10$ °C 的冰放入 0.10 kg、20 °C 的水中。' + NL_Z + '達到熱平衡時，剩下多少冰？' + DZ('wif'),
             r'0.10 kg of ice at $-10$ °C is put into 0.10 kg of water at 20 °C. ' + NL_E + ' What mass of ice remains at thermal equilibrium?' + DE('wif'),
             (rem42, sf(rem42) + ' kg'),
             [(mi - mw * CW * tw / LF, sf(mi - mw * CW * tw / LF) + ' kg', '漏計冰由 $-10$ °C 升溫至 0 °C 所吸收的能量。', 'omits the energy to warm the ice from $-10$ °C to 0 °C.'),
              (mi - rem42, sf(mi - rem42) + ' kg', '這是熔化了的冰，不是剩下的冰。', 'this is the mass melted, not the mass remaining.'),
              (mi - (mw * CW * tw - mi * CW * 10) / LF, sf(mi - (mw * CW * tw - mi * CW * 10) / LF) + ' kg', '冰升溫誤用水的比熱容量。', 'uses the specific heat capacity of water to warm the ice.')],
             r'水降至 0 °C 放出 $(0.10)(4200)(20)=%s$ J；冰升至 0 °C 吸收 $(0.10)(2100)(10)=%s$ J；餘下 %s J 熔化 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg 冰。剩下 $0.10-%s=%s$ kg。'
             % (g(mw * CW * tw), g(mi * CI * 10), g(mw * CW * tw - mi * CI * 10), g(mw * CW * tw - mi * CI * 10), sf(mi - rem42), sf(mi - rem42), sf(rem42)),
             r'Water cooling to 0 °C gives out $(0.10)(4200)(20)=%s$ J; warming the ice to 0 °C takes $(0.10)(2100)(10)=%s$ J; the remaining %s J melts $\dfrac{%s}{3.34\times10^{5}}=%s$ kg. Ice left $=0.10-%s=%s$ kg.'
             % (g(mw * CW * tw), g(mi * CI * 10), g(mw * CW * tw - mi * CI * 10), g(mw * CW * tw - mi * CI * 10), sf(mi - rem42), sf(mi - rem42), sf(rem42))))

# MC43 用冰求液體的比熱容量
mL, tL, mi, tf = 0.30, 40, 0.050, 12
c43 = mi * (LF + CW * tf) / (mL * (tL - tf))
chk('MC43', equil([(mi, 'i', 0)], mL * c43, tL)[0], tf)
Q.append(mcn(2, r'把 0.050 kg、0 °C 的冰放入 0.30 kg、40 °C 的某液體中，冰全部熔化，末溫為 12 °C。' + NL_Z + '該液體的比熱容量是多少？' + DZ(),
             r'0.050 kg of ice at 0 °C is put into 0.30 kg of a liquid at 40 °C. All the ice melts and the final temperature is 12 °C. ' + NL_E + ' What is the specific heat capacity of the liquid?' + DE(),
             (c43, sf(c43) + ' ' + CU),
             [(mi * LF / (mL * (tL - tf)), sf(mi * LF / (mL * (tL - tf))) + ' ' + CU, '漏計冰水由 0 °C 升至 12 °C。', 'omits the warming of the ice water.'),
              (mi * (LF + CW * tf) / (mL * tL), sf(mi * (LF + CW * tf) / (mL * tL)) + ' ' + CU, '液體的溫度變化誤用 40 °C。', 'takes the temperature change of the liquid as 40 °C.'),
              (mi * (LF + CI * tf) / (mL * (tL - tf)), sf(mi * (LF + CI * tf) / (mL * (tL - tf))) + ' ' + CU, '冰水升溫誤用冰的比熱容量。', 'uses the specific heat capacity of ice for the ice water.')],
             r'$(0.30)c(40-12)=(0.050)(3.34\times10^{5})+(0.050)(4200)(12)$\par $c=%s$ ' % sf(c43) + CU,
             r'$(0.30)c(40-12)=(0.050)(3.34\times10^{5})+(0.050)(4200)(12)$\par $c=%s$ ' % sf(c43) + CU))

# MC44 剛好全熔（末溫略高於 0 °C）
r44 = equil([(0.10, 'i', 0), (0.10, 'w', 80)])
assert r44[1] == 0 and 0 < r44[0] < 1
Q.append(mc(2, r'把 0.10 kg、0 °C 的冰放入 0.10 kg、80 °C 的水中。' + NL_Z + '以下哪項最能描述最後的情況？' + DZ(),
            r'0.10 kg of ice at 0 °C is put into 0.10 kg of water at 80 °C. ' + NL_E + ' Which of the following best describes the final situation?' + DE(),
            ('冰全部熔化，末溫略高於 0 °C', 'all the ice melts; the final temperature is slightly above 0 °C'),
            [('冰全部熔化，末溫為 40 °C', 'all the ice melts; the final temperature is 40 °C'),
             ('約一半的冰熔化，末溫為 0 °C', 'about half of the ice melts; the final temperature is 0 °C'),
             ('冰全部熔化，末溫約為 20 °C', 'all the ice melts; the final temperature is about 20 °C')],
            r'水降至 0 °C 放出 $(0.10)(4200)(80)=33\,600$ J，熔化全部冰需 $(0.10)(3.34\times10^{5})=33\,400$ J。能量剛好足夠，餘下 200 J 只令 0.20 kg 水升溫約 %s °C。答案是 @0。40 °C 是漏計潛熱的結果。'
            % sf(r44[0], 2),
            r'Water cooling to 0 °C gives out $(0.10)(4200)(80)=33\,600$ J and melting all the ice needs $(0.10)(3.34\times10^{5})=33\,400$ J. There is just enough; the remaining 200 J warms the 0.20 kg of water by only about %s °C. The answer is @0. 40 °C comes from ignoring the latent heat.'
            % sf(r44[0], 2)))

# MC45 由質量增加求末溫
mw, t0, mf = 0.40, 15, 0.418
ms = mf - mw
T45 = (ms * (LV + CW * 100) + mw * CW * t0) / (mf * CW)
chk('MC45', T45, equil([(ms, 's', 100), (mw, 'w', t0)])[0])
Q.append(mcn(2, r'一個發泡膠杯盛着 0.40 kg、15 °C 的水。把 100 °C 的蒸汽通入水中一段時間後，杯內水的質量增至 0.418 kg。' + NL_Z + '水的末溫是多少？' + DZ('wv'),
             r'A polystyrene cup contains 0.40 kg of water at 15 °C. Steam at 100 °C is passed into the water for some time, and the mass of water in the cup increases to 0.418 kg. ' + NL_E + ' What is the final temperature of the water?' + DE('wv'),
             (T45, sf(T45) + ' °C'),
             [(t0 + ms * LV / (mw * CW), sf(t0 + ms * LV / (mw * CW)) + ' °C', '漏計凝結水由 100 °C 冷卻至末溫。', 'omits the cooling of the condensed water.'),
              ((ms * (LV + CW * 100) + mw * CW * t0) / (mw * CW), sf((ms * (LV + CW * 100) + mw * CW * t0) / (mw * CW)) + ' °C', '分母漏了凝結水的質量。', 'omits the mass of the condensed water in the denominator.'),
              ((ms * 100 + mw * t0) / mf, sf((ms * 100 + mw * t0) / mf) + ' °C', '漏計汽化潛熱。', 'omits the latent heat of vaporization.')],
             r'凝結的蒸汽 $=0.418-0.40=0.018$ kg\par $(0.018)(2.26\times10^{6})+(0.018)(4200)(100-T)=(0.40)(4200)(T-15)$\par $T=%s$ °C' % sf(T45),
             r'Steam condensed $=0.418-0.40=0.018$ kg\par $(0.018)(2.26\times10^{6})+(0.018)(4200)(100-T)=(0.40)(4200)(T-15)$\par $T=%s$ °C' % sf(T45)))

# MC46 等質量冰和水：水最低初溫
th46 = LF / CW
Q.append(mcn(2, r'把某質量的 0 °C 的冰放入等質量的水中。' + NL_Z + '若冰要全部熔化，水的初溫最少要是多少？' + DZ(),
             r'Some ice at 0 °C is put into an equal mass of water. ' + NL_E + ' What is the minimum initial temperature of the water for all the ice to melt?' + DE(),
             (th46, sf(th46) + ' °C'),
             [(LF / CI, sf(LF / CI) + ' °C', '誤用冰的比熱容量。', 'uses the specific heat capacity of ice.'),
              (th46 / 2, sf(th46 / 2) + ' °C', '把總質量（冰＋水）當作放熱的水。', 'uses the total mass (ice + water) for the water giving out heat.'),
              (100.0, '100 °C', '以為水必須沸騰才可熔化等質量的冰。', 'thinks the water must be boiling.')],
             r'冰剛好全熔時末溫為 0 °C：$mc\theta=ml_f$，$\theta=\dfrac{l_f}{c}=\dfrac{3.34\times10^{5}}{4200}=%s$ °C' % sf(th46),
             r'When the ice just melts the final temperature is 0 °C: $mc\theta=ml_f$, $\theta=\dfrac{l_f}{c}=\dfrac{3.34\times10^{5}}{4200}=%s$ °C' % sf(th46)))


# MC47 溫度－時間線圖（冰水在室內）
def fig47(L):
    lab = {'zh': ('時間 / min', '溫度 / °C'), 'en': ('time / min', 'temperature / °C')}[L]
    pts = [(0, 25), (1, 14), (2, 7), (3, 2.5), (4, 0), (20, 0), (24, 2), (28, 4)]
    return graph(28, 4, 25, 5, lab[0], lab[1], [(pts, 'thick')], u=0.8, minor=4,
                 labels=[(4, 1.6, 'P', 'above'), (20, 1.6, 'Q', 'above')], dots=[(4, 0), (20, 0)])


Q.append(mc(1, r'把一些 0 °C 的冰塊放入一杯 25 °C 的水中，然後把杯放在室溫的桌上並間中攪拌。圖中顯示杯內的水溫隨時間的變化。在 P 至 Q 期間，',
            r'Some ice cubes at 0 °C are put into a cup of water at 25 °C. The cup is then left on a table at room temperature and stirred occasionally. The graph shows how the water temperature varies with time. Between P and Q,',
            ('杯內仍有冰，從周圍吸收的能量用來熔化冰。', 'ice is still present and the energy absorbed from the surroundings is used to melt the ice.'),
            [('杯內的冰已全部熔化，水不再吸收能量。', 'all the ice has melted and the water no longer absorbs energy.'),
             ('杯內的水正在凝固成冰。', 'the water in the cup is freezing into ice.'),
             ('杯內的水溫與室溫相同。', 'the water is at room temperature.')],
            r'P 至 Q 溫度保持 0 °C，表示冰和水共存；杯從較暖的周圍吸收能量，這些能量用來熔化冰，所以溫度不變。Q 之後冰全部熔化，水溫才開始上升。答案是 @0。',
            r'From P to Q the temperature stays at 0 °C, so ice and water coexist. The cup absorbs energy from the warmer surroundings and this energy melts the ice, so the temperature is constant. After Q all the ice has melted and the temperature starts to rise. The answer is @0.',
            **ff(fig47)))

# MC48 保溫瓶（熱容量）+ 冰未全熔
C, mw, tw, mi = 120, 0.15, 25, 0.080
avail = (C + mw * CW) * tw
rem48 = mi - avail / LF
chk('MC48', rem48, equil([(mi, 'i', 0), (mw, 'w', tw)], C, tw)[1])
Q.append(mcn(3, r'一個熱容量為 120 J °C$^{-1}$ 的保溫瓶盛着 0.15 kg 的水，瓶和水都是 25 °C。把 0.080 kg、0 °C 的冰放入瓶中並蓋好。假設沒有熱量散失到周圍。達到熱平衡時，瓶內剩下多少冰？' + DZ(),
             r'A vacuum flask of heat capacity 120 J °C$^{-1}$ contains 0.15 kg of water, both at 25 °C. 0.080 kg of ice at 0 °C is put into the flask and the flask is closed. Assume no heat is lost to the surroundings. What mass of ice remains at thermal equilibrium?' + DE(),
             (rem48, sf(rem48) + ' kg'),
             [(mi - mw * CW * tw / LF, sf(mi - mw * CW * tw / LF) + ' kg', '漏計保溫瓶放出的能量。', 'omits the energy given out by the flask.'),
              (avail / LF, sf(avail / LF) + ' kg', '這是熔化了的冰的質量。', 'this is the mass of ice melted.'),
              (mi - mw * (CW + C) * tw / LF, sf(mi - mw * (CW + C) * tw / LF) + ' kg', '把熱容量當作比熱容量，乘了水的質量。', 'treats the heat capacity as a specific heat capacity and multiplies it by the mass of water.')],
             r'瓶和水降至 0 °C 最多放出 $(120+0.15\times4200)(25)=%s$ J，只可熔化 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg 冰（少於 0.080 kg）。末溫為 0 °C，剩下 $0.080-%s=%s$ kg。'
             % (g(avail), g(avail), sf(avail / LF), sf(avail / LF), sf(rem48)),
             r'Cooling to 0 °C, the flask and water give out at most $(120+0.15\times4200)(25)=%s$ J, melting only $\dfrac{%s}{3.34\times10^{5}}=%s$ kg of ice (less than 0.080 kg). The final temperature is 0 °C and $0.080-%s=%s$ kg remains.'
             % (g(avail), g(avail), sf(avail / LF), sf(avail / LF), sf(rem48))))

# MC49 蒸汽加熱豆漿
mm, cm, t0, tf = 0.20, 3900, 5, 65
m49 = mm * cm * (tf - t0) / (LV + CW * (100 - tf))
chk('MC49', equil([(m49, 's', 100)], mm * cm, t0)[0], tf)
Q.append(mcn(2, r'一部咖啡機用 100 °C 的蒸汽把 0.20 kg、5 °C 的豆漿加熱至 65 °C，蒸汽全部在豆漿中凝結。豆漿的比熱容量是 3900 ' + CU + '。' + NL_Z + '需要多少蒸汽？' + DZ('wv'),
             r'A coffee machine heats 0.20 kg of soy milk from 5 °C to 65 °C with steam at 100 °C. All the steam condenses in the soy milk. The specific heat capacity of soy milk is 3900 ' + CU + '. ' + NL_E + ' What mass of steam is needed?' + DE('wv'),
             (m49, sf(m49 * 1000) + ' g'),
             [(mm * CW * (tf - t0) / (LV + CW * (100 - tf)), sf(mm * CW * (tf - t0) / (LV + CW * (100 - tf)) * 1000) + ' g', '豆漿誤用水的比熱容量。', 'uses the specific heat capacity of water for the soy milk.'),
              (mm * cm * (tf - t0) / LV, sf(mm * cm * (tf - t0) / LV * 1000) + ' g', '漏計凝結水由 100 °C 冷卻至 65 °C。', 'omits the cooling of the condensed water.'),
              (mm * cm * (tf - t0) / (LV + CW * tf), sf(mm * cm * (tf - t0) / (LV + CW * tf) * 1000) + ' g', '凝結水的溫度變化誤用 65 °C。', 'takes the temperature change of the condensed water as 65 °C.')],
             r'$m(2.26\times10^{6})+m(4200)(100-65)=(0.20)(3900)(65-5)$\par $m=%s$ kg $=%s$ g' % (sci(m49), sf(m49 * 1000)),
             r'$m(2.26\times10^{6})+m(4200)(100-65)=(0.20)(3900)(65-5)$\par $m=%s$ kg $=%s$ g' % (sci(m49), sf(m49 * 1000))))

# MC50 冰吸收的能量 = 茶放出的能量
mt, t0, tf = 0.20, 30, 10
E50 = mt * CW * (t0 - tf)
Q.append(mcn(1, r'在 0.20 kg、30 °C 的茶中加入一些 0 °C 的冰，冰全部熔化後，末溫為 10 °C。茶的比熱容量與水相同。' + NL_Z + '冰（包括熔化後的冰水）吸收了多少能量？（水的比熱容量 $=4200$ ' + CU + '）',
             r'Some ice at 0 °C is added to 0.20 kg of tea at 30 °C. After all the ice melts, the final temperature is 10 °C. The specific heat capacity of tea is the same as that of water. ' + NL_E + ' How much energy is absorbed by the ice (including the melted ice water)? (Specific heat capacity of water $=4200$ ' + CU + ')',
             (E50, E(E50)),
             [(mt * CW * t0, E(mt * CW * t0), '茶的溫度變化誤用 30 °C。', 'takes the temperature change of the tea as 30 °C.'),
              (mt * CW * tf, E(mt * CW * tf), '茶的溫度變化誤用 10 °C。', 'takes the temperature change of the tea as 10 °C.'),
              (mt * LF, E(mt * LF), '誤以為要用 $ml_f$，並用了茶的質量。', 'wrongly uses $ml_f$ with the mass of the tea.')],
             r'冰吸收的能量 = 茶放出的能量 $=(0.20)(4200)(30-10)=%s$ J' % g(E50),
             r'Energy absorbed by the ice = energy given out by the tea $=(0.20)(4200)(30-10)=%s$ J' % g(E50)))

# ======================= SQ =======================
# SQ1 冰放入水（杯圖）
mi, mw, tw = 0.030, 0.20, 25
Ea, Eb = mw * CW * tw, mi * LF
Tq = (Ea - Eb) / ((mw + mi) * CW)
chk('SQ1', Tq, equil([(mi, 'i', 0), (mw, 'w', tw)])[0])
Q.append(sq(1, r'把 0.030 kg、0 °C 的冰放入發泡膠杯內 0.20 kg、25 °C 的水中，並不斷攪拌，如圖所示。' + NL_Z + DZ(),
            r'0.030 kg of ice at 0 °C is put into 0.20 kg of water at 25 °C in a polystyrene cup and stirred continuously, as shown. ' + NL_E + DE(),
            [P(2, 3, '求水由 25 °C 降至 0 °C 可放出的能量。', 'Find the energy the water can give out in cooling from 25 °C to 0 °C.',
               r'$Q=mc\Delta T=(0.20)(4200)(25)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ea), r'$Q=mc\Delta T=(0.20)(4200)(25)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ea), '1M+1A'),
             P(2, 3, '求熔化全部冰所需的能量，並由此說明冰會全部熔化。', 'Find the energy needed to melt all the ice, and hence explain why all the ice melts.',
               r'$ml_f=(0.030)(3.34\times10^{5})=%s$ J \quad 1A\\ 這少於 (a) 的 %s J，所以水未降至 0 °C 冰已全部熔化。 \quad 1' % (g(Eb), g(Ea)),
               r'$ml_f=(0.030)(3.34\times10^{5})=%s$ J \quad 1A\\ This is less than the %s J in (a), so all the ice melts before the water reaches 0 °C. \quad 1' % (g(Eb), g(Ea)), '1A+1'),
             P(2, 4, '求末溫。', 'Find the final temperature.',
               r'$(0.20)(4200)(25-T)=%s+(0.030)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % (g(Eb), sf(Tq)),
               r'$(0.20)(4200)(25-T)=%s+(0.030)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % (g(Eb), sf(Tq)), '1M+1A')],
            **ff(lambda L: cup_fig(L))))

# SQ2 蒸汽通入水（蒸汽發生器 + 電子秤）
mw, t0, r0, r1 = 0.300, 18.0, 512.0, 521.6
ms = (r1 - r0) / 1000
Tq = (ms * (LV + CW * 100) + mw * CW * t0) / ((mw + ms) * CW)
chk('SQ2', Tq, equil([(ms, 's', 100), (mw, 'w', t0)])[0])
Q.append(sq(2, r'圖中的裝置把 100 °C 的蒸汽通入杯中 0.300 kg、18.0 °C 的水。開始時電子秤的讀數是 512.0 g，一段時間後停止通入蒸汽，讀數如圖所示。' + NL_Z + DZ('wv'),
            r'The set-up shown passes steam at 100 °C into 0.300 kg of water at 18.0 °C in a cup. The reading of the electronic balance is 512.0 g at the start. After some time the steam is stopped and the reading is as shown. ' + NL_E + DE('wv'),
            [P(1, 2, '為甚麼電子秤的讀數會增加？', 'Why does the reading of the balance increase?',
               r'蒸汽在水中凝結成水，留在杯內，所以杯內的質量增加。 \quad 1', r'The steam condenses into water in the cup, so the mass in the cup increases. \quad 1', '1'),
             P(3, 5, '求水的末溫。', 'Find the final temperature of the water.',
               r'凝結的蒸汽 $=521.6-512.0=9.6$ g $=0.0096$ kg \quad 1A\\ $(0.0096)(2.26\times10^{6})+(0.0096)(4200)(100-T)=(0.300)(4200)(T-18.0)$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(Tq),
               r'Steam condensed $=521.6-512.0=9.6$ g $=0.0096$ kg \quad 1A\\ $(0.0096)(2.26\times10^{6})+(0.0096)(4200)(100-T)=(0.300)(4200)(T-18.0)$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(Tq), '1A+1M+1A'),
             P(2, 3, '導管很長而且沒有隔熱，部分蒸汽在導管內凝結成水滴，再流入杯中。實際的末溫會比 (b) 的答案高還是低？解釋你的答案。',
               'The delivery tube is long and not insulated. Some steam condenses into droplets in the tube, which then flow into the cup. Would the actual final temperature be higher or lower than the answer in (b)? Explain.',
               r'較低。 \quad 1\\ 秤上增加的 9.6 g 中，部分是已在導管放出潛熱的水滴，它們沒有在杯中放出潛熱，所以水得到的能量較少。 \quad 1',
               r'Lower. \quad 1\\ Part of the 9.6 g gained is droplets that released their latent heat in the tube, not in the cup, so the water receives less energy. \quad 1', '1+1')],
            **ff(lambda L: steam_fig(L, '521.6 g'))))

# SQ3 溫度－時間線圖（橙汁加冰）
mj, tj, mi = 0.25, 28, 0.20
m_melt3 = mj * CW * tj / LF
left3 = mi - m_melt3
P3 = left3 * LF / (27 * 60)


def fig_sq3(L):
    lab = {'zh': ('時間 / min', '溫度 / °C'), 'en': ('time / min', 'temperature / °C')}[L]
    pts = [(0, 28), (0.5, 17), (1, 10), (1.5, 6), (2, 3), (2.5, 1), (3, 0), (30, 0), (32, 1.4), (35, 3.4), (40, 6.4)]
    return graph(40, 5, 30, 5, lab[0], lab[1], [(pts, 'thick')], u=0.75, minor=5)


Q.append(sq(2, r'把 0.20 kg、0 °C 的冰塊放入一杯 0.25 kg、28 °C 的橙汁中並攪拌，然後把杯放在室溫的桌上。圖中顯示橙汁溫度隨時間的變化。橙汁的比熱容量與水相同。' + DZ(),
            r'0.20 kg of ice cubes at 0 °C are put into a glass of 0.25 kg of orange juice at 28 °C and stirred. The glass is then left on a table at room temperature. The graph shows how the temperature of the juice varies with time. The specific heat capacity of the juice is the same as that of water.' + DE(),
            [P(2, 3, '在 3 min 至 30 min 期間溫度保持不變。解釋原因。', 'Explain why the temperature stays constant between 3 min and 30 min.',
               r'期間杯內仍有冰，冰和水在 0 °C 共存。 \quad 1\\ 從周圍吸收的能量用來熔化冰（增加分子勢能），而不是令溫度上升。 \quad 1',
               r'Ice is still present; ice and water coexist at 0 °C. \quad 1\\ The energy absorbed from the surroundings is used to melt the ice (increasing molecular potential energy), not to raise the temperature. \quad 1', '1+1'),
             P(2, 3, '假設在首 3 min 內，冰只從橙汁吸收能量。求這段時間內熔化了的冰的質量。', 'Assume that in the first 3 min the ice absorbs energy from the juice only. Find the mass of ice melted in this period.',
               r'$m(3.34\times10^{5})=(0.25)(4200)(28-0)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(m_melt3), r'$m(3.34\times10^{5})=(0.25)(4200)(28-0)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(m_melt3), '1M+1A'),
             P(2, 3, '由此估計在 3 min 至 30 min 期間，杯從周圍吸收能量的平均功率。', 'Hence estimate the average rate at which the glass absorbs energy from the surroundings between 3 min and 30 min.',
               r'剩下的冰 $=0.20-%s=%s$ kg，要在 27 min 內熔化 \quad 1M\\ $P=\dfrac{(%s)(3.34\times10^{5})}{27\times60}=%s$ W \quad 1A' % (sf(m_melt3), sf(left3), sf(left3), sf(P3)),
               r'Ice remaining $=0.20-%s=%s$ kg, melted in 27 min \quad 1M\\ $P=\dfrac{(%s)(3.34\times10^{5})}{27\times60}=%s$ W \quad 1A' % (sf(m_melt3), sf(left3), sf(left3), sf(P3)), '1M+1A')],
            **ff(fig_sq3)))

# SQ4 能量線圖
mw4, tw4, mi4 = 0.20, 40, 0.060
T4 = (mw4 * CW * tw4 - mi4 * LF) / ((mw4 + mi4) * CW)
chk('SQ4', T4, equil([(mi4, 'i', 0), (mw4, 'w', tw4)])[0])
dY = mi4 * CI * 10 / 1000


def fig_sq4(L):
    lab = {'zh': ('末溫 $T$ / °C', '能量 / kJ'), 'en': ('final temperature $T$ / °C', 'energy / kJ')}[L]
    X = lambda t: mw4 * CW * (tw4 - t) / 1000
    Y = lambda t: (mi4 * LF + mi4 * CW * t) / 1000
    return graph(40, 5, 35, 5, lab[0], lab[1], [([(0, X(0)), (40, X(40))], 'thick'), ([(0, Y(0)), (40, Y(40))], 'thick,dashed')],
                 u=0.7, labels=[(4, 32.5, 'X', 'right'), (36, 31, 'Y', 'above')])


Q.append(sq(2, r'把 0.060 kg、0 °C 的冰放入 0.20 kg、40 °C 的水中。圖中線 X 表示末溫為 $T$ 時水放出的能量；線 Y 表示末溫為 $T$ 時冰（先熔化，再升溫至 $T$）吸收的能量。' + NL_Z + DZ('wif'),
            r'0.060 kg of ice at 0 °C is put into 0.20 kg of water at 40 °C. In the graph, line X shows the energy given out by the water if the final temperature is $T$; line Y shows the energy absorbed by the ice (melting, then warming to $T$). ' + NL_E + DE('wif'),
            [P(1, 2, '線 Y 在能量軸上的截距代表甚麼？', 'What does the intercept of line Y on the energy axis represent?',
               r'熔化全部冰所需的能量（$ml_f\approx20$ kJ）。 \quad 1', r'The energy needed to melt all the ice ($ml_f\approx20$ kJ). \quad 1', '1'),
             P(1, 2, '由圖讀出末溫。', 'Read the final temperature from the graph.',
               r'兩線交點：$T\approx12$ °C（11–13 °C） \quad 1', r'Where the lines cross: $T\approx12$ °C (11–13 °C) \quad 1', '1'),
             P(2, 3, '用計算核對你在 (b) 的答案。', 'Check your answer to (b) by calculation.',
               r'$(0.20)(4200)(40-T)=(0.060)(3.34\times10^{5})+(0.060)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T4),
               r'$(0.20)(4200)(40-T)=(0.060)(3.34\times10^{5})+(0.060)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T4), '1M+1A'),
             P(2, 3, '若改用 0.060 kg、$-10$ °C 的冰，線 Y 會怎樣改變？末溫會怎樣改變？', 'If 0.060 kg of ice at $-10$ °C is used instead, how would line Y change? How would the final temperature change?',
               r'線 Y 向上平移 $(0.060)(2100)(10)=%s$ kJ（斜率不變）。 \quad 1\\ 交點向左移，末溫較低。 \quad 1' % sf(dY),
               r'Line Y shifts up by $(0.060)(2100)(10)=%s$ kJ (same slope). \quad 1\\ The intersection moves left, so the final temperature is lower. \quad 1' % sf(dY), '1+1')],
            **ff(fig_sq4)))

# SQ5 混合法量度 lf（數據表）
cup, cw_, cwi, t0, tf = 0.012, 0.212, 0.233, 30.0, 20.0
mw, mi = cw_ - cup, cwi - cw_
lf5 = (mw * CW * (t0 - tf) - mi * CW * tf) / mi
Q.append(sq(2, r'一名學生用混合法量度冰的熔解比潛熱。他把一些 0 °C 的冰塊放入發泡膠杯的暖水中並攪拌，待冰全部熔化後記錄最低溫度。結果如下表。（水的比熱容量 $=4200$ ' + CU + '）',
            r'A student measures the specific latent heat of fusion of ice by the method of mixtures. He puts some ice cubes at 0 °C into warm water in a polystyrene cup, stirs, and records the lowest temperature after all the ice has melted. The results are shown in the table. (Specific heat capacity of water $=4200$ ' + CU + ')',
            [P(1, 2, '求所用的水和冰的質量。', 'Find the masses of water and ice used.',
               r'水 $=0.212-0.012=0.200$ kg；冰 $=0.233-0.212=0.021$ kg \quad 1', r'Water $=0.212-0.012=0.200$ kg; ice $=0.233-0.212=0.021$ kg \quad 1', '1'),
             P(3, 5, '計算冰的熔解比潛熱。說明你所作的一個假設。', 'Calculate the specific latent heat of fusion of ice. State one assumption you make.',
               r'$(0.200)(4200)(30.0-20.0)=(0.021)l_f+(0.021)(4200)(20.0)$ \quad 1M\\ $l_f=%s$ J kg$^{-1}$ \quad 1A\\ 假設沒有熱量與周圍交換／杯吸收的熱量可忽略。 \quad 1' % sci(lf5),
               r'$(0.200)(4200)(30.0-20.0)=(0.021)l_f+(0.021)(4200)(20.0)$ \quad 1M\\ $l_f=%s$ J kg$^{-1}$ \quad 1A\\ Assume no heat exchange with the surroundings / heat absorbed by the cup is negligible. \quad 1' % sci(lf5), '1M+1A+1'),
             P(1, 2, '學生放入冰塊前沒有把冰塊抹乾。這會令求得的 $l_f$ 偏大還是偏小？解釋。', 'The student did not dry the ice cubes before putting them in. Would this make the value of $l_f$ obtained too large or too small? Explain.',
               r'偏小：冰塊表面的 0 °C 水被當作冰計算，但它們不需吸收潛熱，所以算出每 kg 所吸收的潛熱較小。 \quad 1',
               r'Too small: the water at 0 °C on the cubes is counted as ice but absorbs no latent heat, so the latent heat per kg calculated is smaller. \quad 1', '1')],
            **ttab([('空杯的質量', ['0.012 kg']), ('杯 + 暖水的質量', ['0.212 kg']), ('杯 + 水 + 熔冰的質量', ['0.233 kg']), ('暖水的初溫', ['30.0 °C']), ('末溫', ['20.0 °C'])],
                   [('mass of empty cup', ['0.012 kg']), ('mass of cup + warm water', ['0.212 kg']), ('mass of cup + water + melted ice', ['0.233 kg']),
                    ('initial temperature of warm water', ['30.0 °C']), ('final temperature', ['20.0 °C'])], hw=5.6, cw=2.2)))

# SQ6 冰多水少
mi, mw, tw = 0.20, 0.15, 30
Ea, Eb = mi * LF, mw * CW * tw
rem6 = mi - Eb / LF
chk('SQ6', rem6, equil([(mi, 'i', 0), (mw, 'w', tw)])[1])
Q.append(sq(1, r'把 0.20 kg、0 °C 的冰放入保溫杯內 0.15 kg、30 °C 的水中。' + NL_Z + DZ(),
            r'0.20 kg of ice at 0 °C is put into 0.15 kg of water at 30 °C in an insulated cup. ' + NL_E + DE(),
            [P(1, 2, '求熔化全部冰所需的能量。', 'Find the energy needed to melt all the ice.',
               r'$(0.20)(3.34\times10^{5})=%s$ J \quad 1A' % g(Ea), r'$(0.20)(3.34\times10^{5})=%s$ J \quad 1A' % g(Ea), '1A'),
             P(2, 3, '求水降至 0 °C 最多可放出的能量。', 'Find the maximum energy the water can give out in cooling to 0 °C.',
               r'$(0.15)(4200)(30-0)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Eb), r'$(0.15)(4200)(30-0)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Eb), '1M+1A'),
             P(2, 3, '杯內最後的溫度是多少？杯內剩下多少冰？', 'What is the final temperature in the cup? What mass of ice remains?',
               r'因 %s J $<$ %s J，冰不能全熔，末溫為 0 °C。 \quad 1\\ 剩冰 $=0.20-\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1' % (g(Eb), g(Ea), g(Eb), sf(rem6)),
               r'Since %s J $<$ %s J, not all the ice melts; final temperature is 0 °C. \quad 1\\ Ice left $=0.20-\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1' % (g(Eb), g(Ea), g(Eb), sf(rem6)), '1+1')]))

# SQ7 冰格冰塊冷卻飲品（冰塊數目）
each, ti, md, td, tf = 0.025, -18, 0.35, 32, 5
Ec = each * (CI * 18 + LF + CW * tf)
Ed = md * CW * (td - tf)
nn = Ed / Ec
n7 = math.ceil(nn)
T4c = equil([(4 * each, 'i', ti), (md, 'w', td)])[0]
assert n7 == 5 and T4c > 5
Q.append(sq(3, r'從冰格取出的冰塊每粒質量為 0.025 kg，溫度為 $-18$ °C。要把 0.35 kg、32 °C 的飲品冷卻至 5 °C 或以下。飲品的比熱容量與水相同。' + NL_Z + DZ('wif'),
            r'Ice cubes from a freezer each have a mass of 0.025 kg and a temperature of $-18$ °C. They are used to cool 0.35 kg of a drink at 32 °C to 5 °C or below. The specific heat capacity of the drink is the same as that of water. ' + NL_E + DE('wif'),
            [P(2, 4, '求一粒冰塊變成 5 °C 的水所吸收的能量。', 'Find the energy absorbed by one ice cube in becoming water at 5 °C.',
               r'$(0.025)[(2100)(18)+3.34\times10^{5}+(4200)(5)]$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ec),
               r'$(0.025)[(2100)(18)+3.34\times10^{5}+(4200)(5)]$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ec), '1M+1A'),
             P(1, 2, '求飲品由 32 °C 降至 5 °C 所放出的能量。', 'Find the energy given out by the drink in cooling from 32 °C to 5 °C.',
               r'$(0.35)(4200)(27)=%s$ J \quad 1A' % g(Ed), r'$(0.35)(4200)(27)=%s$ J \quad 1A' % g(Ed), '1A'),
             P(2, 3, '最少要用多少粒冰塊？', 'What is the minimum number of ice cubes needed?',
               r'$\dfrac{%s}{%s}=%s$ \quad 1M\\ 4 粒不足以令飲品降至 5 °C，所以最少要 5 粒。 \quad 1A' % (g(Ed), g(Ec), sf(nn)),
               r'$\dfrac{%s}{%s}=%s$ \quad 1M\\ 4 cubes cannot bring the drink down to 5 °C, so at least 5 cubes are needed. \quad 1A' % (g(Ed), g(Ec), sf(nn)), '1M+1A'),
             P(1, 2, '若改用 0 °C 的冰塊，所需的冰塊會較多還是較少？為甚麼？', 'If ice cubes at 0 °C were used instead, would more or fewer cubes be needed? Why?',
               r'較多：0 °C 的冰塊不需要升溫至 0 °C，每粒吸收的能量較少。 \quad 1', r'More: cubes at 0 °C do not need warming to 0 °C, so each absorbs less energy. \quad 1', '1')]))

# SQ8 蒸汽與沸水加熱比較
mw, t0, tf = 2.0, 20, 70
ms8 = mw * CW * (tf - t0) / (LV + CW * (100 - tf))
mb8 = mw * CW * (tf - t0) / (CW * (100 - tf))
chk('SQ8a', equil([(ms8, 's', 100), (mw, 'w', t0)])[0], tf)
chk('SQ8b', equil([(mb8, 'w', 100), (mw, 'w', t0)])[0], tf)
Q.append(sq(2, r'一間餐廳要把 2.0 kg、20 °C 的水加熱至 70 °C 來沖茶。' + NL_Z + DZ('wv'),
            r'A restaurant wants to heat 2.0 kg of water from 20 °C to 70 °C to make tea. ' + NL_E + DE('wv'),
            [P(3, 4, '若把 100 °C 的蒸汽通入水中，所需蒸汽的質量是多少？', 'If steam at 100 °C is passed into the water, what mass of steam is needed?',
               r'$m(2.26\times10^{6})+m(4200)(100-70)$ \quad 1M\\ $=(2.0)(4200)(70-20)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(ms8),
               r'$m(2.26\times10^{6})+m(4200)(100-70)$ \quad 1M\\ $=(2.0)(4200)(70-20)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(ms8), '1M+1M+1A'),
             P(2, 3, '若改為加入 100 °C 的沸水，所需沸水的質量是多少？', 'If boiling water at 100 °C is added instead, what mass of boiling water is needed?',
               r'$m(4200)(100-70)=(2.0)(4200)(50)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(mb8), r'$m(4200)(100-70)=(2.0)(4200)(50)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(mb8), '1M+1A'),
             P(1, 2, '用能量的觀點解釋為何所需蒸汽的質量遠小於沸水的質量。', 'Explain, in terms of energy, why the mass of steam needed is much smaller than that of boiling water.',
               r'每 kg 蒸汽凝結時額外放出大量汽化潛熱（$2.26\times10^{6}$ J），遠多於沸水冷卻放出的能量。 \quad 1',
               r'Each kg of steam gives out a large amount of latent heat ($2.26\times10^{6}$ J) on condensing, far more than boiling water gives out on cooling. \quad 1', '1')]))

# SQ9 金屬塊放在冰上求比熱容量（圖）
mb, tb, mm = 0.25, 100, 0.0285
c9 = mm * LF / (mb * tb)
Q.append(sq(1, r'一名學生把一塊 0.25 kg 的金屬塊放入沸水中一段長時間，然後迅速把它移到一大塊 0 °C 的冰的凹洞內，再蓋上冰蓋，如圖所示。金屬塊降至 0 °C 後，收集到凹洞內 0.0285 kg 熔化的水。' + DZ('f'),
            r'A student leaves a 0.25 kg metal block in boiling water for a long time, then quickly moves it into a cavity in a large block of ice at 0 °C and covers it with an ice lid, as shown. After the block has cooled to 0 °C, 0.0285 kg of melted water is collected from the cavity.' + DE('f'),
            [P(1, 2, '為甚麼要蓋上冰蓋？', 'Why is an ice lid used?',
               r'冰蓋令凹洞與周圍隔開，減少由空氣傳入的熱，使熔化的冰差不多全由金屬塊供熱。 \quad 1',
               r'The lid separates the cavity from the surroundings, reducing heat gained from the air, so almost all the ice is melted by the block. \quad 1', '1'),
             P(2, 3, '求金屬的比熱容量。', 'Find the specific heat capacity of the metal.',
               r'$(0.25)c(100-0)=(0.0285)(3.34\times10^{5})$ \quad 1M\\ $c=%s$ ' % sf(c9) + CU + r' \quad 1A',
               r'$(0.25)c(100-0)=(0.0285)(3.34\times10^{5})$ \quad 1M\\ $c=%s$ ' % sf(c9) + CU + r' \quad 1A', '1M+1A'),
             P(2, 3, '金屬塊從沸水取出時表面帶着一些沸水。這會令求得的比熱容量偏大還是偏小？解釋。', 'The block carries some boiling water on its surface when taken out. Would this make the value of specific heat capacity obtained too large or too small? Explain.',
               r'偏大。 \quad 1\\ 沸水也放出能量熔冰（而且本身被當作熔化的水收集），收集到的水較多，算出的 $c$ 較大。 \quad 1',
               r'Too large. \quad 1\\ The boiling water also gives out energy to melt ice (and is itself collected as melted water), so more water is collected and $c$ comes out larger. \quad 1', '1+1')],
            **ff(lambda L: block_ice_fig(L, '0.25 kg', '100 °C'))))

# SQ10 冰與蒸汽
mi, ms = 0.10, 0.020
Es = ms * (LV + CW * 100)
Ei = mi * LF
T10 = (Es - Ei) / ((mi + ms) * CW)
chk('SQ10', T10, equil([(mi, 'i', 0), (ms, 's', 100)])[0])
Q.append(sq(3, r'在一個保溫瓶內，把 0.020 kg、100 °C 的蒸汽通入 0.10 kg、0 °C 的冰中，蒸汽全部凝結。' + NL_Z + DZ('wfv'),
            r'In a vacuum flask, 0.020 kg of steam at 100 °C is passed into 0.10 kg of ice at 0 °C. All the steam condenses. ' + NL_E + DE('wfv'),
            [P(2, 3, '求蒸汽凝結並冷卻至 0 °C 的水所放出的能量。', 'Find the energy given out when the steam condenses and cools to water at 0 °C.',
               r'$(0.020)(2.26\times10^{6})+(0.020)(4200)(100)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Es),
               r'$(0.020)(2.26\times10^{6})+(0.020)(4200)(100)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Es), '1M+1A'),
             P(1, 2, '由此說明冰會全部熔化。', 'Hence explain why all the ice melts.',
               r'熔化全部冰只需 $(0.10)(3.34\times10^{5})=%s$ J，少於 %s J。 \quad 1' % (g(Ei), g(Es)),
               r'Melting all the ice needs only $(0.10)(3.34\times10^{5})=%s$ J, which is less than %s J. \quad 1' % (g(Ei), g(Es)), '1'),
             P(3, 5, '求末溫。', 'Find the final temperature.',
               r'$(0.020)(2.26\times10^{6})+(0.020)(4200)(100-T)$ \quad 1M\\ $=(0.10)(3.34\times10^{5})+(0.10)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T10),
               r'$(0.020)(2.26\times10^{6})+(0.020)(4200)(100-T)$ \quad 1M\\ $=(0.10)(3.34\times10^{5})+(0.10)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T10), '1M+1M+1A')]))

# SQ11 保溫瓶冰水（圖）
mi, Pw = 0.12, 1.5
t11 = mi * LF / Pw
madd, tadd = 0.10, 60
Eadd = madd * CW * tadd
rem11 = mi - Eadd / LF
chk('SQ11', rem11, equil([(mi, 'i', 0), (0.18, 'w', 0), (madd, 'w', tadd)])[1])
Q.append(sq(2, r'一個真空保溫瓶盛着 0 °C 的冰和水，其中冰的質量為 0.12 kg，如圖所示。外界的熱以 1.5 W 的平均功率傳入瓶內。' + DZ(),
            r'A vacuum flask contains ice and water at 0 °C, with 0.12 kg of ice, as shown. Heat leaks into the flask from the surroundings at an average rate of 1.5 W.' + DE(),
            [P(1, 2, '只要瓶內仍有冰，瓶內的溫度便保持 0 °C。為甚麼？', 'Why does the temperature in the flask stay at 0 °C as long as some ice remains?',
               r'傳入的能量用來熔化冰（作為潛熱），不會令溫度上升。 \quad 1', r'The energy leaking in is used as latent heat to melt the ice, not to raise the temperature. \quad 1', '1'),
             P(2, 3, '估計多久後瓶內的冰會全部熔化，答案以小時表示。', 'Estimate how long it takes for all the ice to melt. Give your answer in hours.',
               r'$t=\dfrac{(0.12)(3.34\times10^{5})}{1.5}=%s$ s \quad 1M\\ $=%s$ h \quad 1A' % (sci(t11), sf(t11 / 3600)),
               r'$t=\dfrac{(0.12)(3.34\times10^{5})}{1.5}=%s$ s \quad 1M\\ $=%s$ h \quad 1A' % (sci(t11), sf(t11 / 3600)), '1M+1A'),
             P(3, 4, '在開始時，有人把 0.10 kg、60 °C 的水倒入瓶中，然後立即蓋好。冰會否全部熔化？若不會，求剩下的冰。（忽略外界傳入的熱）',
               'At the start, someone pours 0.10 kg of water at 60 °C into the flask and closes it at once. Will all the ice melt? If not, find the mass of ice remaining. (Ignore the heat leaking in.)',
               r'熱水降至 0 °C 放出 $(0.10)(4200)(60)=%s$ J \quad 1M\\ 少於熔化全部冰所需的 %s J，所以冰不會全熔。 \quad 1\\ 剩冰 $=0.12-\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1A' % (g(Eadd), g(mi * LF), g(Eadd), sf(rem11)),
               r'The hot water gives out $(0.10)(4200)(60)=%s$ J in cooling to 0 °C \quad 1M\\ This is less than the %s J needed to melt all the ice, so not all of it melts. \quad 1\\ Ice left $=0.12-\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1A' % (g(Eadd), g(mi * LF), g(Eadd), sf(rem11)), '1M+1+1A')],
            **ff(lambda L: flask_fig(L, None))))

# SQ12 加冰 vs 加冷水（兩杯圖）
mw, tw, ma = 0.20, 30, 0.040
TY = mw * tw / (mw + ma)
TX = (mw * CW * tw - ma * LF) / ((mw + ma) * CW)
chk('SQ12', TX, equil([(ma, 'i', 0), (mw, 'w', tw)])[0])


def fig_sq12(L):
    W = {'zh': ('杯 X：加入 0 °C 的冰', '杯 Y：加入 0 °C 的水'), 'en': ('cup X: ice at 0 °C added', 'cup Y: water at 0 °C added')}[L]
    return PIC + cup_body(L, 0, title=W[0]) + cup_body(L, 5.6, ice=0, stirlab=False, title=W[1]) + END


Q.append(sq(1, r'杯 X 和杯 Y 各盛 0.20 kg、30 °C 的水。在杯 X 加入 0.040 kg、0 °C 的冰，在杯 Y 加入 0.040 kg、0 °C 的水，兩杯都攪拌至溫度穩定。杯 X 的冰全部熔化。' + NL_Z + DZ(),
            r'Cups X and Y each contain 0.20 kg of water at 30 °C. 0.040 kg of ice at 0 °C is added to X, and 0.040 kg of water at 0 °C is added to Y. Both are stirred until the temperature is steady. All the ice in X melts. ' + NL_E + DE(),
            [P(2, 3, '求杯 Y 的末溫。', 'Find the final temperature of cup Y.',
               r'$(0.20)(4200)(30-T)=(0.040)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(TY), r'$(0.20)(4200)(30-T)=(0.040)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(TY), '1M+1A'),
             P(2, 3, '求杯 X 的末溫。', 'Find the final temperature of cup X.',
               r'$(0.20)(4200)(30-T)=(0.040)(3.34\times10^{5})+(0.040)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(TX),
               r'$(0.20)(4200)(30-T)=(0.040)(3.34\times10^{5})+(0.040)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(TX), '1M+1A'),
             P(1, 2, '解釋為何杯 X 的末溫較低。', 'Explain why the final temperature of cup X is lower.',
               r'冰熔化時要從水吸收潛熱，水放出更多能量，所以降溫更多。 \quad 1', r'The ice absorbs latent heat from the water in melting, so the water gives out more energy and cools more. \quad 1', '1')],
            **ff(fig_sq12)))

# SQ13 鋁罐（熱容量）
mc_, cal, md, td, mi = 0.050, 900, 0.33, 30, 0.050
Ccan = mc_ * cal
T13 = ((Ccan + md * CW) * td - mi * LF) / (Ccan + (md + mi) * CW)
T13n = (md * CW * td - mi * LF) / ((md + mi) * CW)
chk('SQ13', T13, equil([(mi, 'i', 0), (md, 'w', td)], Ccan, td)[0])
Q.append(sq(2, r'一個 0.050 kg 的鋁罐盛着 0.33 kg、30 °C 的汽水。把 0.050 kg、0 °C 的冰放入罐中，冰全部熔化。鋁的比熱容量是 900 ' + CU + '，汽水的比熱容量與水相同。假設沒有熱量散失到周圍。' + DZ(),
            r'A 0.050 kg aluminium can contains 0.33 kg of soda at 30 °C. 0.050 kg of ice at 0 °C is put into the can and all of it melts. The specific heat capacity of aluminium is 900 ' + CU + ' and that of soda is the same as that of water. Assume no heat is lost to the surroundings.' + DE(),
            [P(1, 2, '求鋁罐的熱容量。', 'Find the heat capacity of the can.',
               r'$C=mc=(0.050)(900)=%s$ J °C$^{-1}$ \quad 1A' % g(Ccan), r'$C=mc=(0.050)(900)=%s$ J °C$^{-1}$ \quad 1A' % g(Ccan), '1A'),
             P(3, 4, '求末溫。', 'Find the final temperature.',
               r'放出：$(%s+0.33\times4200)(30-T)$ \quad 1M\\ 吸收：$(0.050)(3.34\times10^{5})+(0.050)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % (g(Ccan), sf(T13)),
               r'Given out: $(%s+0.33\times4200)(30-T)$ \quad 1M\\ Absorbed: $(0.050)(3.34\times10^{5})+(0.050)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % (g(Ccan), sf(T13)), '1M+1M+1A'),
             P(2, 3, '若計算時忽略鋁罐，求得的末溫會偏高還是偏低？解釋。', 'If the can is ignored in the calculation, would the final temperature obtained be higher or lower? Explain.',
               r'偏低（約 %s °C）。 \quad 1\\ 鋁罐降溫時也放出能量給冰；忽略它即少計了可用的能量。 \quad 1' % sf(T13n),
               r'Lower (about %s °C). \quad 1\\ The can also gives out energy to the ice as it cools; ignoring it underestimates the energy available. \quad 1' % sf(T13n), '1+1')]))

# SQ14 逐粒加冰
mw, tw, each = 0.50, 24, 0.020
T14 = (mw * CW * tw - each * LF) / ((mw + each) * CW)
chk('SQ14', T14, equil([(each, 'i', 0), (mw, 'w', tw)])[0])
mmax = mw * CW * tw / LF
Q.append(sq(2, r'一個保溫杯盛着 0.50 kg、24 °C 的水。一名學生逐粒加入 0.020 kg、0 °C 的冰塊，每次待冰塊熔完及溫度穩定後才加下一粒。' + NL_Z + DZ(),
            r'An insulated cup contains 0.50 kg of water at 24 °C. A student adds ice cubes of 0.020 kg at 0 °C one at a time, waiting for each cube to melt and the temperature to become steady before adding the next. ' + NL_E + DE(),
            [P(2, 3, '求加入第一粒冰塊後的溫度。', 'Find the temperature after the first cube is added.',
               r'$(0.50)(4200)(24-T)=(0.020)(3.34\times10^{5})+(0.020)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T14),
               r'$(0.50)(4200)(24-T)=(0.020)(3.34\times10^{5})+(0.020)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T14), '1M+1A'),
             P(2, 3, '求水溫降至 0 °C 前最多可熔化的冰的總質量。', 'Find the maximum total mass of ice that can be melted before the water reaches 0 °C.',
               r'$m(3.34\times10^{5})=(0.50)(4200)(24)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(mmax), r'$m(3.34\times10^{5})=(0.50)(4200)(24)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(mmax), '1M+1A'),
             P(1, 2, '加入第幾粒冰塊後，杯內開始有冰未能熔化？', 'After which cube will some ice first remain unmelted in the cup?',
               r'$\dfrac{%s}{0.020}=%s$，所以加入第 8 粒後開始有冰剩下。 \quad 1' % (sf(mmax), sf(mmax / each)),
               r'$\dfrac{%s}{0.020}=%s$, so ice first remains after the 8th cube. \quad 1' % (sf(mmax), sf(mmax / each)), '1')]))

# SQ15 量度 lv（數據表）
mw, t0, tf, ms = 0.250, 16.0, 40.0, 0.0104
lv15 = (mw * CW * (tf - t0) - ms * CW * (100 - tf)) / ms
Ew15 = mw * CW * (tf - t0)
Q.append(sq(2, r'一名學生把 100 °C 的蒸汽通入發泡膠杯內的冷水，以量度水的汽化比潛熱。結果如下表。（水的比熱容量 $=4200$ ' + CU + '）',
            r'A student passes steam at 100 °C into cold water in a polystyrene cup to measure the specific latent heat of vaporization of water. The results are shown in the table. (Specific heat capacity of water $=4200$ ' + CU + ')',
            [P(1, 2, '求冷水所吸收的能量。', 'Find the energy absorbed by the cold water.',
               r'$(0.250)(4200)(40.0-16.0)=%s$ J \quad 1A' % g(Ew15), r'$(0.250)(4200)(40.0-16.0)=%s$ J \quad 1A' % g(Ew15), '1A'),
             P(3, 4, '計算水的汽化比潛熱。', 'Calculate the specific latent heat of vaporization of water.',
               r'$(0.0104)l_v+(0.0104)(4200)(100-40.0)=%s$ \quad 1M+1M\\ $l_v=%s$ J kg$^{-1}$ \quad 1A' % (g(Ew15), sci(lv15)),
               r'$(0.0104)l_v+(0.0104)(4200)(100-40.0)=%s$ \quad 1M+1M\\ $l_v=%s$ J kg$^{-1}$ \quad 1A' % (g(Ew15), sci(lv15)), '1M+1M+1A'),
             P(2, 3, '求得的數值比標準值 $2.26\times10^{6}$ J kg$^{-1}$ 小。提出一個可能原因及一項改善方法。', 'The value obtained is smaller than the standard value $2.26\times10^{6}$ J kg$^{-1}$. Suggest one possible reason and one improvement.',
               r'原因：導管內凝結的水滴流入杯中／熱量散失到周圍。 \quad 1\\ 改善：在導管上加隔熱物料或加裝蒸汽阱（集水器）／杯加蓋。 \quad 1',
               r'Reason: droplets condensed in the tube flow into the cup / heat is lost to the surroundings. \quad 1\\ Improvement: insulate the tube or add a steam trap / cover the cup. \quad 1', '1+1')],
            **ttab([('冷水的質量', ['0.250 kg']), ('冷水的初溫', ['16.0 °C']), ('末溫', ['40.0 °C']), ('凝結的蒸汽的質量', ['0.0104 kg'])],
                   [('mass of cold water', ['0.250 kg']), ('initial temperature of cold water', ['16.0 °C']), ('final temperature', ['40.0 °C']), ('mass of steam condensed', ['0.0104 kg'])], hw=5.6, cw=2.2)))

# SQ16 凍檸茶（表）
mt, tt, tf = 0.25, 80, 10
m16a = mt * CW * (tt - tf) / (LF + CW * tf)
m16b = mt * CW * (tt - tf) / (CI * 15 + LF + CW * tf)
chk('SQ16a', equil([(m16a, 'i', 0), (mt, 'w', tt)])[0], tf)
chk('SQ16b', equil([(m16b, 'i', -15), (mt, 'w', tt)])[0], tf)
Q.append(sq(2, r'一間茶餐廳用冰把熱檸檬茶冷卻，製成凍檸茶。有關資料見下表。檸檬茶的比熱容量與水相同。' + NL_Z + DZ('wif'),
            r'A café cools hot lemon tea with ice to make iced lemon tea. The data are given in the table. The specific heat capacity of lemon tea is the same as that of water. ' + NL_E + DE('wif'),
            [P(3, 4, '若使用 0 °C 的冰，需要多少冰？', 'If ice at 0 °C is used, what mass of ice is needed?',
               r'茶放出：$(0.25)(4200)(80-10)$ \quad 1M\\ 冰吸收：$m(3.34\times10^{5})+m(4200)(10)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(m16a),
               r'Given out by tea: $(0.25)(4200)(80-10)$ \quad 1M\\ Absorbed by ice: $m(3.34\times10^{5})+m(4200)(10)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(m16a), '1M+1M+1A'),
             P(2, 3, '若改用直接從冰櫃取出的 $-15$ °C 的冰，需要多少冰？', 'If ice at $-15$ °C taken directly from a freezer is used instead, what mass of ice is needed?',
               r'$m[(2100)(15)+3.34\times10^{5}+(4200)(10)]=(0.25)(4200)(70)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(m16b),
               r'$m[(2100)(15)+3.34\times10^{5}+(4200)(10)]=(0.25)(4200)(70)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(m16b), '1M+1A')],
            **ttab([('熱檸檬茶的質量', ['0.25 kg']), ('熱檸檬茶的溫度', ['80 °C']), ('凍檸茶的目標溫度', ['10 °C'])],
                   [('mass of hot lemon tea', ['0.25 kg']), ('temperature of hot lemon tea', ['80 °C']), ('target temperature of iced tea', ['10 °C'])], hw=5.6, cw=2.0)))

# SQ17 能量流向 + 求末溫（杯圖）
mi, mw, tw = 0.080, 0.50, 40
T17 = (mw * CW * tw - mi * LF) / ((mw + mi) * CW)
chk('SQ17', T17, equil([(mi, 'i', 0), (mw, 'w', tw)])[0])
Q.append(sq(1, r'把 0.080 kg、0 °C 的冰放入發泡膠杯內 0.50 kg、40 °C 的水中並攪拌，如圖所示，冰全部熔化。' + NL_Z + DZ(),
            r'0.080 kg of ice at 0 °C is put into 0.50 kg of water at 40 °C in a polystyrene cup and stirred, as shown. All the ice melts. ' + NL_E + DE(),
            [P(2, 3, '說明能量轉移的方向。冰熔化期間，冰所吸收的能量用來做甚麼？', 'State the direction of energy transfer. While the ice is melting, what is the energy it absorbs used for?',
               r'能量由較熱的水轉移到冰。 \quad 1\\ 用來令冰熔化（增加分子勢能，克服分子間的引力），冰的溫度保持 0 °C。 \quad 1',
               r'Energy is transferred from the warmer water to the ice. \quad 1\\ It is used to melt the ice (increasing molecular potential energy against intermolecular attraction); the ice stays at 0 °C. \quad 1', '1+1'),
             P(3, 4, '求末溫。', 'Find the final temperature.',
               r'水放出：$(0.50)(4200)(40-T)$ \quad 1M\\ 冰吸收：$(0.080)(3.34\times10^{5})+(0.080)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T17),
               r'Given out by water: $(0.50)(4200)(40-T)$ \quad 1M\\ Absorbed by ice: $(0.080)(3.34\times10^{5})+(0.080)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T17), '1M+1M+1A')],
            **ff(lambda L: cup_fig(L, ice=2))))

# SQ18 冰有剩：水初溫範圍
mi, mw = 0.040, 0.20
thmax = mi * LF / (mw * CW)
rem18 = mi - mw * CW * 12 / LF
chk('SQ18', rem18, equil([(mi, 'i', 0), (mw, 'w', 12)])[1])
Q.append(sq(3, r'把 0.040 kg、0 °C 的冰放入 0.20 kg、溫度為 $\theta$ 的水中。達到熱平衡時，杯內仍有冰。' + NL_Z + DZ(),
            r'0.040 kg of ice at 0 °C is put into 0.20 kg of water at temperature $\theta$. At thermal equilibrium some ice still remains in the cup. ' + NL_E + DE(),
            [P(2, 3, r'求 $\theta$ 的可能範圍。', r'Find the possible range of $\theta$.',
               r'冰剛好全熔時：$(0.20)(4200)\theta=(0.040)(3.34\times10^{5})$，$\theta=%s$ °C \quad 1M\\ 所以 $0<\theta<%s$ °C \quad 1A' % (sf(thmax), sf(thmax)),
               r'If the ice just melts: $(0.20)(4200)\theta=(0.040)(3.34\times10^{5})$, $\theta=%s$ °C \quad 1M\\ So $0<\theta<%s$ °C \quad 1A' % (sf(thmax), sf(thmax)), '1M+1A'),
             P(2, 3, r'若 $\theta=12$ °C，求剩下的冰的質量。', r'If $\theta=12$ °C, find the mass of ice remaining.',
               r'熔化的冰 $=\dfrac{(0.20)(4200)(12)}{3.34\times10^{5}}=%s$ kg \quad 1M\\ 剩下 $=0.040-%s=%s$ kg \quad 1A' % (sf(mi - rem18), sf(mi - rem18), sf(rem18)),
               r'Ice melted $=\dfrac{(0.20)(4200)(12)}{3.34\times10^{5}}=%s$ kg \quad 1M\\ Remaining $=0.040-%s=%s$ kg \quad 1A' % (sf(mi - rem18), sf(mi - rem18), sf(rem18)), '1M+1A'),
             P(1, 2, '一名學生說：「因為冰有剩，所以末溫一定低於 0 °C。」這說法是否正確？解釋。', 'A student says, "Since some ice remains, the final temperature must be below 0 °C." Is this correct? Explain.',
               r'不正確。冰和水共存時溫度為 0 °C；水不會降至 0 °C 以下（否則會結冰並放出潛熱）。 \quad 1',
               r'No. When ice and water coexist the temperature is 0 °C; the water does not fall below 0 °C (it would freeze and release latent heat). \quad 1', '1')]))

# SQ19 喝冰水 vs 吃碎冰
m, tb = 0.30, 37
Ew19 = m * CW * tb
Ei19 = m * LF + Ew19
Q.append(sq(1, r'一名跑步員跑步後喝下 0.30 kg、0 °C 的冰水。另一名跑步員則吃下 0.30 kg、0 °C 的碎冰。身體溫度為 37 °C。' + DZ(),
            r'After running, one runner drinks 0.30 kg of ice-cold water at 0 °C. Another runner eats 0.30 kg of crushed ice at 0 °C. Body temperature is 37 °C.' + DE(),
            [P(2, 3, '求冰水升溫至 37 °C 時從身體吸收的能量。', 'Find the energy absorbed from the body by the cold water in warming to 37 °C.',
               r'$(0.30)(4200)(37-0)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ew19), r'$(0.30)(4200)(37-0)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ew19), '1M+1A'),
             P(2, 3, '求碎冰變成 37 °C 的水時從身體吸收的能量。', 'Find the energy absorbed from the body by the crushed ice in becoming water at 37 °C.',
               r'$(0.30)(3.34\times10^{5})+%s$ \quad 1M\\ $=%s$ J \quad 1A' % (g(Ew19), g(Ei19)), r'$(0.30)(3.34\times10^{5})+%s$ \quad 1M\\ $=%s$ J \quad 1A' % (g(Ew19), g(Ei19)), '1M+1A'),
             P(1, 2, '哪一種方法令身體降溫較多？為甚麼？', 'Which method cools the body more? Why?',
               r'吃碎冰：冰熔化時額外從身體吸收大量潛熱。 \quad 1', r'Eating crushed ice: the ice also absorbs a large amount of latent heat from the body in melting. \quad 1', '1')]))

# SQ20 熱水融雪
mw, tw = 5.0, 60
m20 = mw * CW * tw / LF
Q.append(sq(1, r'冬天，一名工人把 5.0 kg、60 °C 的熱水倒在一條小路的 0 °C 積雪上。設積雪的性質與冰相同。' + DZ(),
            r'In winter, a worker pours 5.0 kg of hot water at 60 °C onto snow at 0 °C on a path. Assume snow has the same properties as ice.' + DE(),
            [P(2, 3, '求熱水最多可融化多少積雪。', 'Find the maximum mass of snow that the hot water can melt.',
               r'$m(3.34\times10^{5})=(5.0)(4200)(60-0)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(m20), r'$m(3.34\times10^{5})=(5.0)(4200)(60-0)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(m20), '1M+1A'),
             P(1, 2, '實際融化的積雪比 (a) 的答案少。提出一個原因。', 'The actual mass of snow melted is less than the answer in (a). Suggest one reason.',
               r'熱水把部分能量散失到空氣／地面，或部分熱水蒸發。 \quad 1', r'Some energy from the hot water is lost to the air / ground, or some hot water evaporates. \quad 1', '1'),
             P(1, 2, '若改用 5.0 kg、90 °C 的熱水，最多可融化的積雪是 (a) 的答案的多少倍？', 'If 5.0 kg of water at 90 °C is used instead, how many times the answer in (a) is the maximum mass of snow melted?',
               r'$\dfrac{90}{60}=1.5$ 倍 \quad 1', r'$\dfrac{90}{60}=1.5$ times \quad 1', '1')]))

# SQ21 預計與實測末溫（表）
mw, t0, ms, Tm = 0.30, 20.0, 0.015, 46.0
Tp = (ms * (LV + CW * 100) + mw * CW * t0) / ((mw + ms) * CW)
chk('SQ21', Tp, equil([(ms, 's', 100), (mw, 'w', t0)])[0])
Eout = ms * (LV + CW * (100 - Tm))
Ein = mw * CW * (Tm - t0)
pct = (Eout - Ein) / Eout * 100
Q.append(sq(3, r'一名學生把 100 °C 的蒸汽通入發泡膠杯內的冷水中，結果如下表。' + DZ('wv'),
            r'A student passes steam at 100 °C into cold water in a polystyrene cup. The results are shown in the table.' + DE('wv'),
            [P(3, 4, '假設沒有能量損失，求預計的末溫。', 'Assuming no energy loss, find the predicted final temperature.',
               r'$(0.015)(2.26\times10^{6})+(0.015)(4200)(100-T)$ \quad 1M\\ $=(0.30)(4200)(T-20.0)$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(Tp),
               r'$(0.015)(2.26\times10^{6})+(0.015)(4200)(100-T)$ \quad 1M\\ $=(0.30)(4200)(T-20.0)$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(Tp), '1M+1M+1A'),
             P(3, 4, '實測末溫是 46.0 °C。以實測末溫計算蒸汽放出的能量和冷水吸收的能量，並求損失的能量佔蒸汽放出能量的百分率。',
               'The measured final temperature is 46.0 °C. Using it, calculate the energy given out by the steam and the energy absorbed by the cold water, and find the percentage of the energy given out by the steam that is lost.',
               r'蒸汽放出：$(0.015)[2.26\times10^{6}+(4200)(54.0)]=%s$ J \quad 1A\\ 冷水吸收：$(0.30)(4200)(26.0)=%s$ J \quad 1A\\ 損失 $=\dfrac{%s-%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (g(Eout), g(Ein), g(Eout), g(Ein), g(Eout), sf(pct)),
               r'Given out by steam: $(0.015)[2.26\times10^{6}+(4200)(54.0)]=%s$ J \quad 1A\\ Absorbed by water: $(0.30)(4200)(26.0)=%s$ J \quad 1A\\ Loss $=\dfrac{%s-%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (g(Eout), g(Ein), g(Eout), g(Ein), g(Eout), sf(pct)), '1A+1A+1A')],
            **ttab([('冷水的質量', ['0.30 kg']), ('冷水的初溫', ['20.0 °C']), ('凝結的蒸汽的質量', ['0.015 kg'])],
                   [('mass of cold water', ['0.30 kg']), ('initial temperature of cold water', ['20.0 °C']), ('mass of steam condensed', ['0.015 kg'])], hw=5.6, cw=2.0)))

# SQ22 −10 °C 冰未全熔
mi, ti, mw, tw = 0.15, -10, 0.30, 25
Ea22 = mi * (CI * 10 + LF)
Eb22 = mw * CW * tw
rem22 = mi - (Eb22 - mi * CI * 10) / LF
chk('SQ22', rem22, equil([(mi, 'i', ti), (mw, 'w', tw)])[1])
Q.append(sq(2, r'把 0.15 kg、$-10$ °C 的冰放入 0.30 kg、25 °C 的水中。' + NL_Z + DZ('wif'),
            r'0.15 kg of ice at $-10$ °C is put into 0.30 kg of water at 25 °C. ' + NL_E + DE('wif'),
            [P(2, 3, '求把全部冰變成 0 °C 的水所需的能量。', 'Find the energy needed to turn all the ice into water at 0 °C.',
               r'$(0.15)(2100)(10)+(0.15)(3.34\times10^{5})$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ea22), r'$(0.15)(2100)(10)+(0.15)(3.34\times10^{5})$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ea22), '1M+1A'),
             P(1, 2, '求水降至 0 °C 可放出的能量。', 'Find the energy the water can give out in cooling to 0 °C.',
               r'$(0.30)(4200)(25)=%s$ J \quad 1A' % g(Eb22), r'$(0.30)(4200)(25)=%s$ J \quad 1A' % g(Eb22), '1A'),
             P(2, 3, '說明最後的溫度，並求剩下的冰的質量。', 'State the final temperature and find the mass of ice remaining.',
               r'%s J $<$ %s J，冰不能全熔，末溫為 0 °C。 \quad 1\\ 熔冰 $=\dfrac{%s-%s}{3.34\times10^{5}}=%s$ kg，剩下 $%s$ kg \quad 1A' % (g(Eb22), g(Ea22), g(Eb22), g(mi * CI * 10), sf(mi - rem22), sf(rem22)),
               r'%s J $<$ %s J, so not all the ice melts; the final temperature is 0 °C. \quad 1\\ Ice melted $=\dfrac{%s-%s}{3.34\times10^{5}}=%s$ kg, remaining $%s$ kg \quad 1A' % (g(Eb22), g(Ea22), g(Eb22), g(mi * CI * 10), sf(mi - rem22), sf(rem22)), '1+1A')]))

# SQ23 蒸汽通入杯中（杯圖）
ms, mw, t0 = 0.012, 0.25, 20
T23 = (ms * (LV + CW * 100) + mw * CW * t0) / ((mw + ms) * CW)
chk('SQ23', T23, equil([(ms, 's', 100), (mw, 'w', t0)])[0])
Q.append(sq(1, r'把 0.012 kg、100 °C 的蒸汽經導管通入發泡膠杯內 0.25 kg、20 °C 的水中，蒸汽全部凝結，如圖所示。' + NL_Z + DZ('wv'),
            r'0.012 kg of steam at 100 °C is passed through a tube into 0.25 kg of water at 20 °C in a polystyrene cup, as shown. All the steam condenses. ' + NL_E + DE('wv'),
            [P(2, 3, '蒸汽經過哪兩個過程把能量傳給水？', 'Through which two processes does the steam give energy to the water?',
               r'蒸汽在 100 °C 凝結成水，放出潛熱； \quad 1\\ 凝結成的水由 100 °C 冷卻至末溫。 \quad 1', r'The steam condenses at 100 °C, giving out latent heat; \quad 1\\ the condensed water cools from 100 °C to the final temperature. \quad 1', '1+1'),
             P(3, 4, '求末溫。', 'Find the final temperature.',
               r'$(0.012)(2.26\times10^{6})+(0.012)(4200)(100-T)$ \quad 1M\\ $=(0.25)(4200)(T-20)$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T23),
               r'$(0.012)(2.26\times10^{6})+(0.012)(4200)(100-T)$ \quad 1M\\ $=(0.25)(4200)(T-20)$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T23), '1M+1M+1A')],
            **ff(lambda L: cup_fig(L, ice=0, stir=False, steam=True))))

# SQ24 浴缸蒸汽加熱
mw, t0, tf, rate = 40, 18, 38, 1.5e-3
ms24 = mw * CW * (tf - t0) / (LV + CW * (100 - tf))
t24 = ms24 / rate
chk('SQ24', equil([(ms24, 's', 100), (mw, 'w', t0)])[0], tf)
Q.append(sq(2, r'某溫泉旅館把 100 °C 的蒸汽以每秒 1.5 g 的速率通入浴池中 40 kg、18 °C 的水，蒸汽全部凝結。' + DZ('wv'),
            r'A hot-spring hotel passes steam at 100 °C at a rate of 1.5 g per second into 40 kg of water at 18 °C in a bath. All the steam condenses.' + DE('wv'),
            [P(3, 4, '假設沒有熱量散失，求把水溫升至 38 °C 所需蒸汽的質量。', 'Assuming no heat loss, find the mass of steam needed to raise the water temperature to 38 °C.',
               r'$m(2.26\times10^{6})+m(4200)(100-38)$ \quad 1M\\ $=(40)(4200)(38-18)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(ms24),
               r'$m(2.26\times10^{6})+m(4200)(100-38)$ \quad 1M\\ $=(40)(4200)(38-18)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(ms24), '1M+1M+1A'),
             P(1, 2, '求所需時間。', 'Find the time needed.',
               r'$t=\dfrac{%s}{1.5\times10^{-3}}=%s$ s（約 %s min） \quad 1A' % (sf(ms24), sf(t24), sf(t24 / 60, 2)),
               r'$t=\dfrac{%s}{1.5\times10^{-3}}=%s$ s (about %s min) \quad 1A' % (sf(ms24), sf(t24), sf(t24 / 60, 2)), '1A'),
             P(1, 2, '實際所需的時間較長。為甚麼？', 'The actual time needed is longer. Why?',
               r'浴池的水把熱散失到空氣和池壁（水面也有蒸發）。 \quad 1', r'The bath water loses heat to the air and the walls of the bath (and by evaporation). \quad 1', '1')]))

# SQ25 先加冰，再用蒸汽回溫
mw, t0, mi = 0.40, 30, 0.060
T25a = (mw * CW * t0 - mi * LF) / ((mw + mi) * CW)
ms25 = (mw + mi) * CW * (t0 - T25a) / (LV + CW * (100 - t0))
chk('SQ25a', T25a, equil([(mi, 'i', 0), (mw, 'w', t0)])[0])
chk('SQ25b', equil([(mi, 'i', 0), (mw, 'w', t0), (ms25, 's', 100)])[0], t0)
Q.append(sq(3, r'一個保溫杯盛着 0.40 kg、30 °C 的水。先加入 0.060 kg、0 °C 的冰，冰全部熔化。然後把 100 °C 的蒸汽通入杯中，直至水溫回升至 30 °C。' + NL_Z + DZ('wfv'),
            r'An insulated cup contains 0.40 kg of water at 30 °C. 0.060 kg of ice at 0 °C is added and all of it melts. Steam at 100 °C is then passed into the cup until the water temperature returns to 30 °C. ' + NL_E + DE('wfv'),
            [P(3, 4, '求加冰後的溫度。', 'Find the temperature after the ice is added.',
               r'$(0.40)(4200)(30-T)$ \quad 1M\\ $=(0.060)(3.34\times10^{5})+(0.060)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T25a),
               r'$(0.40)(4200)(30-T)$ \quad 1M\\ $=(0.060)(3.34\times10^{5})+(0.060)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T25a), '1M+1M+1A'),
             P(3, 4, '求所需蒸汽的質量。', 'Find the mass of steam needed.',
               r'$m(2.26\times10^{6})+m(4200)(100-30)$ \quad 1M\\ $=(0.46)(4200)(30-%s)$ \quad 1M\\ $m=%s$ kg \quad 1A' % (sf(T25a), sci(ms25)),
               r'$m(2.26\times10^{6})+m(4200)(100-30)$ \quad 1M\\ $=(0.46)(4200)(30-%s)$ \quad 1M\\ $m=%s$ kg \quad 1A' % (sf(T25a), sci(ms25)), '1M+1M+1A')]))

# SQ26 蒸汽通入水至沸騰（線圖）
mw, t0, tb = 0.20, 20, 8.0
ms26 = mw * CW * (100 - t0) / LV
r26 = ms26 / tb


def _sim26():
    pts, T_, m_, t = [(0, t0)], t0, mw, 0.0
    dt = 0.001
    while T_ < 100 and t < 20:
        dT = r26 * dt * (LV + CW * (100 - T_)) / ((m_ + r26 * dt) * CW)
        T_ += dT
        m_ += r26 * dt
        t += dt
        if abs(t * 2 - round(t * 2)) < dt / 2:
            pts.append((t, T_))
    return pts, t


pts26, tb_sim = _sim26()
assert abs(tb_sim - tb) < 0.15, tb_sim


def fig_sq26(L):
    lab = {'zh': ('時間 / min', '溫度 / °C'), 'en': ('time / min', 'temperature / °C')}[L]
    pts = [(t, min(T_, 100)) for t, T_ in pts26] + [(tb_sim, 100), (12, 100)]
    return graph(12, 2, 120, 20, lab[0], lab[1], [(pts, 'thick')], u=0.8, minor=4)


Q.append(sq(2, r'把 100 °C 的蒸汽以恆定速率通入燒杯內 0.20 kg、20 °C 的水中。圖中顯示水溫隨時間的變化。' + NL_Z + DZ('wv'),
            r'Steam at 100 °C is passed at a constant rate into 0.20 kg of water at 20 °C in a beaker. The graph shows how the water temperature varies with time. ' + NL_E + DE('wv'),
            [P(1, 2, '8 min 後水溫不再上升。為甚麼？', 'Why does the water temperature stop rising after 8 min?',
               r'水已達沸點 100 °C；蒸汽不再凝結（或供給的能量用作汽化），溫度保持 100 °C。 \quad 1',
               r'The water has reached its boiling point of 100 °C; the steam no longer condenses (energy goes into vaporization), so the temperature stays at 100 °C. \quad 1', '1'),
             P(2, 3, '求首 8 min 內凝結的蒸汽質量。', 'Find the mass of steam condensed in the first 8 min.',
               r'水到 100 °C 時凝結水也是 100 °C：$m(2.26\times10^{6})=(0.20)(4200)(100-20)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(ms26),
               r'When the water reaches 100 °C the condensed water is also at 100 °C: $m(2.26\times10^{6})=(0.20)(4200)(100-20)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(ms26), '1M+1A'),
             P(1, 2, '由此求蒸汽通入的速率，以 g min$^{-1}$ 表示。', 'Hence find the rate at which steam is passed in, in g min$^{-1}$.',
               r'$\dfrac{%s}{8.0}=%s$ g min$^{-1}$ \quad 1A' % (sf(ms26 * 1000), sf(r26 * 1000)), r'$\dfrac{%s}{8.0}=%s$ g min$^{-1}$ \quad 1A' % (sf(ms26 * 1000), sf(r26 * 1000)), '1A'),
             P(1, 2, '線圖在 8 min 前的斜率逐漸減小。提出一個原因。', 'The slope of the graph decreases gradually before 8 min. Suggest one reason.',
               r'燒杯內水的質量不斷增加／水溫越高，每 kg 凝結水冷卻放出的能量越少（熱散失也越多）。 \quad 1',
               r'The mass of water in the beaker keeps increasing / the hotter the water, the less energy each kg of condensed water gives out in cooling (and more heat is lost). \quad 1', '1')],
            **ff(fig_sq26)))

# SQ27 派對檸檬水
mL, tL, mi = 2.0, 26, 0.50
Ea27, Eb27 = mL * CW * tL, mi * LF
T27 = (Ea27 - Eb27) / ((mL + mi) * CW)
chk('SQ27', T27, equil([(mi, 'i', 0), (mL, 'w', tL)])[0])
Q.append(sq(2, r'派對上，一個大壺盛着 2.0 kg、26 °C 的檸檬水。把 0.50 kg、0 °C 的冰加入壺中並攪拌。檸檬水的比熱容量與水相同。' + NL_Z + DZ(),
            r'At a party, a large jug contains 2.0 kg of lemonade at 26 °C. 0.50 kg of ice at 0 °C is added and stirred. The specific heat capacity of lemonade is the same as that of water. ' + NL_E + DE(),
            [P(2, 3, '證明冰會全部熔化。', 'Show that all the ice melts.',
               r'檸檬水降至 0 °C 可放出 $(2.0)(4200)(26)=%s$ J \quad 1M\\ 熔化全部冰需 $(0.50)(3.34\times10^{5})=%s$ J，較少，所以冰全熔。 \quad 1' % (g(Ea27), g(Eb27)),
               r'Cooling to 0 °C the lemonade can give out $(2.0)(4200)(26)=%s$ J \quad 1M\\ Melting all the ice needs $(0.50)(3.34\times10^{5})=%s$ J, which is less, so all the ice melts. \quad 1' % (g(Ea27), g(Eb27)), '1M+1'),
             P(2, 3, '求末溫。', 'Find the final temperature.',
               r'$%s-%s=(2.5)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % (g(Ea27), g(Eb27), sf(T27)), r'$%s-%s=(2.5)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % (g(Ea27), g(Eb27), sf(T27)), '1M+1A'),
             P(1, 2, '有人建議改用 0.50 kg 預先冷凍成冰的檸檬水（0 °C）代替冰塊。這樣做有甚麼好處？', 'Someone suggests using 0.50 kg of frozen lemonade cubes (at 0 °C) instead of ice. What is the advantage?',
               r'冷卻效果相若（同樣吸收潛熱），但熔化後不會沖淡檸檬水。 \quad 1', r'The cooling effect is similar (the same latent heat is absorbed), but the lemonade is not diluted when they melt. \quad 1', '1')]))

# SQ28 錯誤分析
mi, mw, tw = 0.050, 0.25, 36
Tst = tw - mi * LF / (mw * CW)
T28 = (mw * CW * tw - mi * LF) / ((mw + mi) * CW)
chk('SQ28', T28, equil([(mi, 'i', 0), (mw, 'w', tw)])[0])
Q.append(sq(1, r'把 0.050 kg、0 °C 的冰放入 0.25 kg、36 °C 的水中，冰全部熔化。' + NL_Z + r'一名學生的計算如下：\par $(0.25)(4200)(36-T)=(0.050)(3.34\times10^{5})$\par $T=%s$ °C' % sf(Tst) + DZ(),
            r'0.050 kg of ice at 0 °C is put into 0.25 kg of water at 36 °C and all the ice melts. ' + NL_E + ' A student' + "'" + r's working is as follows:\par $(0.25)(4200)(36-T)=(0.050)(3.34\times10^{5})$\par $T=%s$ °C' % sf(Tst) + DE(),
            [P(1, 2, '指出學生的錯誤。', 'Point out the mistake in the working.',
               r'漏計冰熔化後的冰水由 0 °C 升溫至 $T$ 所吸收的能量 $(0.050)(4200)T$。 \quad 1', r'The energy $(0.050)(4200)T$ absorbed by the melted ice water in warming from 0 °C to $T$ is omitted. \quad 1', '1'),
             P(2, 3, '求正確的末溫。', 'Find the correct final temperature.',
               r'$(0.25)(4200)(36-T)=(0.050)(3.34\times10^{5})+(0.050)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T28),
               r'$(0.25)(4200)(36-T)=(0.050)(3.34\times10^{5})+(0.050)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(T28), '1M+1A'),
             P(1, 2, '學生的答案比正確答案高還是低？簡單解釋。', "Is the student's answer higher or lower than the correct one? Explain briefly.",
               r'較高：學生少計了冰吸收的能量，以為水放出的能量較少。 \quad 1', r'Higher: the student underestimates the energy absorbed by the ice, so the water appears to give out less energy. \quad 1', '1')]))

# SQ29 符號推導
r29 = LF / (LV + CW * 100)
Q.append(sq(3, r'設水的比熱容量為 $c$，冰的熔解比潛熱為 $l_f$，水的汽化比潛熱為 $l_v$。' + NL_Z + DZ('wfv'),
            r'Let $c$ be the specific heat capacity of water, $l_f$ the specific latent heat of fusion of ice and $l_v$ the specific latent heat of vaporization of water. ' + NL_E + DE('wfv'),
            [P(2, 3, r'質量為 $m$、0 °C 的冰放入質量為 $M$、溫度為 $\theta$ 的水中。證明要令冰剛好全部熔化，$\theta=\dfrac{ml_f}{Mc}$。',
               r'Ice of mass $m$ at 0 °C is put into water of mass $M$ at temperature $\theta$. Show that for the ice to just melt completely, $\theta=\dfrac{ml_f}{Mc}$.',
               r'冰剛好全熔時末溫為 0 °C \quad 1\\ $Mc(\theta-0)=ml_f\Rightarrow\theta=\dfrac{ml_f}{Mc}$ \quad 1',
               r'When the ice just melts the final temperature is 0 °C \quad 1\\ $Mc(\theta-0)=ml_f\Rightarrow\theta=\dfrac{ml_f}{Mc}$ \quad 1', '1+1'),
             P(2, 3, r'若 $M=\dfrac{m}{2}$，求 $\theta$。由此解釋為何在一般大氣壓下，不能只用這些液態水把冰全部熔化。',
               r'If $M=\dfrac{m}{2}$, find $\theta$. Hence explain why, at normal atmospheric pressure, this liquid water alone cannot melt all the ice.',
               r'$\theta=\dfrac{2l_f}{c}=\dfrac{2(3.34\times10^{5})}{4200}=%s$ °C \quad 1A\\ 液態水在一般大氣壓下最高只有 100 °C，所以不可能。 \quad 1' % sf(2 * LF / CW),
               r'$\theta=\dfrac{2l_f}{c}=\dfrac{2(3.34\times10^{5})}{4200}=%s$ °C \quad 1A\\ Liquid water cannot be hotter than 100 °C at normal atmospheric pressure, so this is impossible. \quad 1' % sf(2 * LF / CW), '1A+1'),
             P(2, 3, '若改用 100 °C 的蒸汽，求每 kg 冰最少需要多少蒸汽才可令冰全部熔化。', 'If steam at 100 °C is used instead, find the minimum mass of steam per kg of ice needed to melt all the ice.',
               r'$m_s(l_v+c\times100)=(1)l_f$ \quad 1M\\ $m_s=\dfrac{3.34\times10^{5}}{2.26\times10^{6}+4.2\times10^{5}}=%s$ kg \quad 1A' % sf(r29),
               r'$m_s(l_v+c\times100)=(1)l_f$ \quad 1M\\ $m_s=\dfrac{3.34\times10^{5}}{2.26\times10^{6}+4.2\times10^{5}}=%s$ kg \quad 1A' % sf(r29), '1M+1A')]))

# SQ30 熟雞蛋放入冰水（圖）
me, ce, t0, t1 = 0.36, 3200, 90, 10
Ee = me * ce * (t0 - t1)
m30 = Ee / LF
Q.append(sq(2, r'把 6 隻剛煮熟的雞蛋（總質量 0.36 kg，溫度 90 °C）放入一碗盛着冰和水的冰水中，如圖所示。雞蛋降至 10 °C 時取出，碗內仍有冰。雞蛋的比熱容量是 3200 ' + CU + '。' + DZ('f'),
            r'Six freshly boiled eggs (total mass 0.36 kg, at 90 °C) are put into a bowl of ice water containing ice and water, as shown. The eggs are taken out when they reach 10 °C; some ice still remains in the bowl. The specific heat capacity of the eggs is 3200 ' + CU + '.' + DE('f'),
            [P(2, 3, '求雞蛋放出的能量。', 'Find the energy given out by the eggs.',
               r'$(0.36)(3200)(90-10)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ee), r'$(0.36)(3200)(90-10)$ \quad 1M\\ $=%s$ J \quad 1A' % g(Ee), '1M+1A'),
             P(2, 3, '假設雞蛋放出的能量全部用來熔冰，求熔化了的冰的質量。', 'Assuming all the energy given out by the eggs melts ice, find the mass of ice melted.',
               r'$m(3.34\times10^{5})=%s$ \quad 1M\\ $m=%s$ kg \quad 1A' % (g(Ee), sf(m30)), r'$m(3.34\times10^{5})=%s$ \quad 1M\\ $m=%s$ kg \quad 1A' % (g(Ee), sf(m30)), '1M+1A'),
             P(1, 2, '為甚麼只要碗內仍有冰，冰水便能把雞蛋持續地冷卻？', 'Why can the ice water keep cooling the eggs effectively as long as ice remains?',
               r'冰熔化時吸收潛熱，冰水的溫度保持 0 °C，與雞蛋一直保持較大的溫度差。 \quad 1', r'The ice absorbs latent heat as it melts, so the ice water stays at 0 °C, keeping a large temperature difference with the eggs. \quad 1', '1'),
             P(1, 2, '為甚麼用冰水比只用冰塊（沒有水）冷卻得更快？', 'Why does ice water cool the eggs faster than ice cubes alone (without water)?',
               r'水與雞蛋表面全面接觸，傳熱較快；冰塊與雞蛋只有少量接觸點。 \quad 1', r'Water is in full contact with the egg surfaces, so heat is conducted faster; ice cubes touch the eggs at only a few points. \quad 1', '1')],
            **ff(bowl_eggs_fig)))

# ======================= S（短計算） =======================
def S2(diff, marks, lines, zh, en, az, ae=None):
    Q.append(s(diff, marks, lines, zh, en, az, ae if ae is not None else az))


# S1
ms, tf = 0.015, 30
v = ms * (LV + CW * (100 - tf))
S2(1, 2, 3, r'0.015 kg、100 °C 的蒸汽通入一杯冷水中，全部凝結，凝結成的水最後為 30 °C。求蒸汽放出的總能量。' + DZ('wv'),
   r'0.015 kg of steam at 100 °C is passed into a cup of cold water. It all condenses and the condensed water finally reaches 30 °C. Find the total energy given out by the steam.' + DE('wv'),
   r'$Q=(0.015)(2.26\times10^{6})+(0.015)(4200)(100-30)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(v))

# S2
mw, tw = 0.50, 20
v = mw * CW * tw / LF
S2(1, 2, 3, r'0.50 kg、20 °C 的水最多可以熔化多少 0 °C 的冰？' + NL_Z + DZ(),
   r'What is the maximum mass of ice at 0 °C that can be melted by 0.50 kg of water at 20 °C? ' + NL_E + DE(),
   r'$m(3.34\times10^{5})=(0.50)(4200)(20-0)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(v))

# S3
mi, mw, tw = 0.080, 0.40, 45
v = (mw * CW * tw - mi * LF) / ((mw + mi) * CW)
chk('S3', v, equil([(mi, 'i', 0), (mw, 'w', tw)])[0])
S2(1, 3, 4, r'把 0.080 kg、0 °C 的冰放入 0.40 kg、45 °C 的水中，冰全部熔化。' + NL_Z + '求末溫。' + DZ(),
   r'0.080 kg of ice at 0 °C is put into 0.40 kg of water at 45 °C and all the ice melts. ' + NL_E + ' Find the final temperature.' + DE(),
   r'$(0.40)(4200)(45-T)$ \quad 1M\\ $=(0.080)(3.34\times10^{5})+(0.080)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(v))

# S4
ms, mw, tw = 0.006, 0.20, 25
v = (ms * (LV + CW * 100) + mw * CW * tw) / ((mw + ms) * CW)
chk('S4', v, equil([(ms, 's', 100), (mw, 'w', tw)])[0])
S2(2, 3, 4, r'把 6.0 g、100 °C 的蒸汽通入 0.20 kg、25 °C 的水中，蒸汽全部凝結。' + NL_Z + '求末溫。' + DZ('wv'),
   r'6.0 g of steam at 100 °C is passed into 0.20 kg of water at 25 °C and all of it condenses. ' + NL_E + ' Find the final temperature.' + DE('wv'),
   r'$(0.0060)(2.26\times10^{6})+(0.0060)(4200)(100-T)$ \quad 1M\\ $=(0.20)(4200)(T-25)$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(v))

# S5
mw, t0, tf = 0.50, 30, 15
v = mw * CW * (t0 - tf) / (LF + CW * tf)
chk('S5', equil([(v, 'i', 0), (mw, 'w', t0)])[0], tf)
S2(2, 3, 4, r'要把 0.50 kg、30 °C 的水冷卻至 15 °C，需要加入多少 0 °C 的冰？' + NL_Z + DZ(),
   r'What mass of ice at 0 °C must be added to 0.50 kg of water at 30 °C to cool it to 15 °C? ' + NL_E + DE(),
   r'$m(3.34\times10^{5})+m(4200)(15)$ \quad 1M\\ $=(0.50)(4200)(30-15)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(v))

# S6
mw, t0, tf = 1.2, 15, 45
v = mw * CW * (tf - t0) / (LV + CW * (100 - tf))
chk('S6', equil([(v, 's', 100), (mw, 'w', t0)])[0], tf)
S2(2, 3, 4, r'要把 1.2 kg、15 °C 的水加熱至 45 °C，需要通入多少 100 °C 的蒸汽？' + NL_Z + DZ('wv'),
   r'What mass of steam at 100 °C must be passed into 1.2 kg of water at 15 °C to heat it to 45 °C? ' + NL_E + DE('wv'),
   r'$m(2.26\times10^{6})+m(4200)(100-45)$ \quad 1M\\ $=(1.2)(4200)(45-15)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(v))

# S7
mi, mw = 0.030, 0.15
v = mi * LF / (mw * CW)
S2(1, 2, 3, r'把 0.030 kg、0 °C 的冰放入 0.15 kg 的水中，冰剛好全部熔化，末溫為 0 °C。' + NL_Z + '求水的初溫。' + DZ(),
   r'0.030 kg of ice at 0 °C is put into 0.15 kg of water. The ice just melts completely and the final temperature is 0 °C. ' + NL_E + ' Find the initial temperature of the water.' + DE(),
   r'$(0.15)(4200)\theta=(0.030)(3.34\times10^{5})$ \quad 1M\\ $\theta=%s$ °C \quad 1A' % sf(v))

# S8
mi, ti, mw, tw = 0.040, -20, 0.30, 28
v = (mw * CW * tw - mi * CI * 20 - mi * LF) / ((mw + mi) * CW)
chk('S8', v, equil([(mi, 'i', ti), (mw, 'w', tw)])[0])
S2(2, 3, 4, r'把 0.040 kg、$-20$ °C 的冰放入 0.30 kg、28 °C 的水中，冰全部熔化。' + NL_Z + '求末溫。' + DZ('wif'),
   r'0.040 kg of ice at $-20$ °C is put into 0.30 kg of water at 28 °C and all the ice melts. ' + NL_E + ' Find the final temperature.' + DE('wif'),
   r'$(0.30)(4200)(28-T)$ \quad 1M\\ $=(0.040)(2100)(20)+(0.040)(3.34\times10^{5})+(0.040)(4200)T$ \quad 1M\\ $T=%s$ °C \quad 1A' % sf(v))

# S9
mi, mw, t0, tf = 0.030, 0.25, 35.0, 21.6
v = (mw * CW * (t0 - tf) - mi * CW * tf) / mi
S2(2, 3, 4, r'把 0.030 kg、0 °C 的冰放入 0.25 kg、35.0 °C 的水中，冰全部熔化後末溫為 21.6 °C。' + NL_Z + '由此求冰的熔解比潛熱。（水的比熱容量 $=4200$ ' + CU + '）',
   r'0.030 kg of ice at 0 °C is put into 0.25 kg of water at 35.0 °C. After all the ice melts the final temperature is 21.6 °C. ' + NL_E + ' Find the specific latent heat of fusion of ice from these data. (Specific heat capacity of water $=4200$ ' + CU + ')',
   r'$(0.25)(4200)(35.0-21.6)$ \quad 1M\\ $=(0.030)l_f+(0.030)(4200)(21.6)$ \quad 1M\\ $l_f=%s$ J kg$^{-1}$ \quad 1A' % sci(v))

# S10
mi, mw, tw = 0.12, 0.10, 40
melt = mw * CW * tw / LF
v = mi - melt
chk('S10', v, equil([(mi, 'i', 0), (mw, 'w', tw)])[1])
S2(2, 3, 4, r'把 0.12 kg、0 °C 的冰放入 0.10 kg、40 °C 的水中。' + NL_Z + '求達到熱平衡時剩下的冰的質量。' + DZ(),
   r'0.12 kg of ice at 0 °C is put into 0.10 kg of water at 40 °C. ' + NL_E + ' Find the mass of ice remaining at thermal equilibrium.' + DE(),
   r'水降至 0 °C 放出 $(0.10)(4200)(40)=%s$ J，熔冰 $\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\ 少於 0.12 kg，末溫為 0 °C \quad 1\\ 剩下 $0.12-%s=%s$ kg \quad 1A' % (g(mw * CW * tw), g(mw * CW * tw), sf(melt), sf(melt), sf(v)),
   r'Water cooling to 0 °C gives out $(0.10)(4200)(40)=%s$ J, melting $\dfrac{%s}{3.34\times10^{5}}=%s$ kg \quad 1M\\ This is less than 0.12 kg, so the final temperature is 0 °C \quad 1\\ Remaining $=0.12-%s=%s$ kg \quad 1A' % (g(mw * CW * tw), g(mw * CW * tw), sf(melt), sf(melt), sf(v)))

# S11
ms = 0.010
v = ms * (LV + CW * 100) / LF
S2(3, 3, 4, r'把 10 g、100 °C 的蒸汽通到一大塊 0 °C 的冰上，蒸汽全部凝結，最後所有水都是 0 °C。' + NL_Z + '求熔化了的冰的質量，以及冰塊旁邊收集到的水的總質量。' + DZ('wfv'),
   r'10 g of steam at 100 °C is passed onto a large block of ice at 0 °C. All the steam condenses and all the water finally is at 0 °C. ' + NL_E + ' Find the mass of ice melted and the total mass of water collected beside the ice block.' + DE('wfv'),
   r'$(0.010)(2.26\times10^{6})+(0.010)(4200)(100)=m(3.34\times10^{5})$ \quad 1M\\ $m=%s$ kg \quad 1A\\ 水的總質量 $=%s+0.010=%s$ kg \quad 1A' % (sf(v), sf(v), sf(v + ms)),
   r'$(0.010)(2.26\times10^{6})+(0.010)(4200)(100)=m(3.34\times10^{5})$ \quad 1M\\ $m=%s$ kg \quad 1A\\ Total mass of water $=%s+0.010=%s$ kg \quad 1A' % (sf(v), sf(v), sf(v + ms)))

# S12
mi, tf = 0.020, 15
v = mi * (LF + CW * tf)
S2(1, 2, 3, r'20 g、0 °C 的冰在一杯飲品中全部熔化，冰水最後升溫至 15 °C。求冰（包括冰水）共吸收了多少能量。' + DZ(),
   r'20 g of ice at 0 °C melts completely in a drink and the ice water finally warms to 15 °C. Find the total energy absorbed by the ice (including the ice water).' + DE(),
   r'$Q=(0.020)(3.34\times10^{5})+(0.020)(4200)(15)$ \quad 1M\\ $=%s$ J \quad 1A' % g(v))

# S13
mb, cb, tb = 0.20, 390, 200
v = mb * cb * tb / LF
S2(2, 2, 3, r'一個 0.20 kg、200 °C 的銅球放在一大塊 0 °C 的冰上，銅球最後降至 0 °C。銅的比熱容量是 390 ' + CU + '。假設沒有熱量散失到周圍。求熔化了的冰的質量。' + DZ('f'),
   r'A copper ball of mass 0.20 kg at 200 °C is placed on a large block of ice at 0 °C and finally cools to 0 °C. The specific heat capacity of copper is 390 ' + CU + '. Assume no heat is lost to the surroundings. Find the mass of ice melted.' + DE('f'),
   r'$m(3.34\times10^{5})=(0.20)(390)(200-0)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(v))

# S14 等質量冰與蒸汽
mi = ms = 0.050
r14 = equil([(mi, 'i', 0), (ms, 's', 100)])
cond = ms - r14[2]
assert r14[0] == 100.0
S2(3, 3, 5, r'在一個密封的隔熱容器內，把 0.050 kg、100 °C 的蒸汽與 0.050 kg、0 °C 的冰混合。' + NL_Z + '證明最後溫度是 100 °C，並求凝結了的蒸汽的質量。' + DZ('wfv'),
   r'In a sealed insulated container, 0.050 kg of steam at 100 °C is mixed with 0.050 kg of ice at 0 °C. ' + NL_E + ' Show that the final temperature is 100 °C and find the mass of steam that condenses.' + DE('wfv'),
   r'冰熔化並升溫至 100 °C 需 $(0.050)(3.34\times10^{5})+(0.050)(4200)(100)=%s$ J \quad 1M\\ 全部蒸汽凝結可放出 $(0.050)(2.26\times10^{6})=%s$ J，較多，所以只部分蒸汽凝結，末溫 100 °C \quad 1\\ 凝結質量 $=\dfrac{%s}{2.26\times10^{6}}=%s$ kg \quad 1A' % (g(mi * (LF + CW * 100)), g(ms * LV), g(mi * (LF + CW * 100)), sf(cond)),
   r'Melting the ice and warming it to 100 °C needs $(0.050)(3.34\times10^{5})+(0.050)(4200)(100)=%s$ J \quad 1M\\ Condensing all the steam would give out $(0.050)(2.26\times10^{6})=%s$ J, which is more, so only part condenses and the final temperature is 100 °C \quad 1\\ Mass condensed $=\dfrac{%s}{2.26\times10^{6}}=%s$ kg \quad 1A' % (g(mi * (LF + CW * 100)), g(ms * LV), g(mi * (LF + CW * 100)), sf(cond)))

# S15 用蒸汽求油的比熱容量
ms, mo, t0, tf = 0.008, 0.25, 20, 50
v = ms * (LV + CW * (100 - tf)) / (mo * (tf - t0))
S2(2, 3, 4, r'把 8.0 g、100 °C 的蒸汽通入 0.25 kg、20 °C 的某液體中，蒸汽全部凝結，末溫為 50 °C。' + NL_Z + '求該液體的比熱容量。' + DZ('wv'),
   r'8.0 g of steam at 100 °C is passed into 0.25 kg of a liquid at 20 °C. All the steam condenses and the final temperature is 50 °C. ' + NL_E + ' Find the specific heat capacity of the liquid.' + DE('wv'),
   r'$(0.0080)(2.26\times10^{6})+(0.0080)(4200)(100-50)$ \quad 1M\\ $=(0.25)c(50-20)$ \quad 1M\\ $c=%s$ ' % sf(v) + CU + r' \quad 1A')

# S16 最少熱水質量
mi, ti, tw = 0.20, -10, 50
v = mi * (CI * 10 + LF) / (CW * tw)
chk('S16', equil([(mi, 'i', ti), (v, 'w', tw)])[1], 0.0)
S2(3, 3, 4, r'要把 0.20 kg、$-10$ °C 的冰全部熔化，最少要用多少 50 °C 的水？' + NL_Z + DZ('wif'),
   r'What is the minimum mass of water at 50 °C needed to melt completely 0.20 kg of ice at $-10$ °C? ' + NL_E + DE('wif'),
   r'冰剛好全熔時末溫為 0 °C \quad 1\\ $M(4200)(50)=(0.20)(2100)(10)+(0.20)(3.34\times10^{5})$ \quad 1M\\ $M=%s$ kg \quad 1A' % sf(v))

# S17 冰塊數目
each, mw, t0, tf = 0.030, 0.60, 25, 10
per = each * (LF + CW * tf)
need = mw * CW * (t0 - tf)
n17 = math.ceil(need / per)
assert n17 == 4
S2(2, 3, 4, r'每粒冰塊的質量為 30 g，溫度為 0 °C。要把 0.60 kg、25 °C 的水冷卻至 10 °C 或以下，最少要加入多少粒冰塊？' + NL_Z + DZ(),
   r'Each ice cube has a mass of 30 g and is at 0 °C. What is the minimum number of cubes needed to cool 0.60 kg of water at 25 °C to 10 °C or below? ' + NL_E + DE(),
   r'每粒吸收 $(0.030)[3.34\times10^{5}+(4200)(10)]=%s$ J \quad 1M\\ 水要放出 $(0.60)(4200)(15)=%s$ J \quad 1M\\ $\dfrac{%s}{%s}=%s$，最少 4 粒 \quad 1A' % (g(per), g(need), g(need), g(per), sf(need / per)),
   r'Each cube absorbs $(0.030)[3.34\times10^{5}+(4200)(10)]=%s$ J \quad 1M\\ The water must give out $(0.60)(4200)(15)=%s$ J \quad 1M\\ $\dfrac{%s}{%s}=%s$, so at least 4 cubes \quad 1A' % (g(per), g(need), g(need), g(per), sf(need / per)))

# S18 蒸汽與沸水放出能量之比較
m, tf = 0.010, 50
a, b = m * (LV + CW * (100 - tf)), m * CW * (100 - tf)
S2(1, 2, 3, r'比較 0.010 kg、100 °C 的蒸汽和 0.010 kg、100 °C 的沸水分別在冷水中變成 50 °C 的水時放出的能量。蒸汽比沸水多放出多少能量？' + DZ('wv'),
   r'Compare the energy given out by 0.010 kg of steam at 100 °C and by 0.010 kg of boiling water at 100 °C when each becomes water at 50 °C in cold water. How much more energy does the steam give out?' + DE('wv'),
   r'蒸汽：$(0.010)(2.26\times10^{6})+(0.010)(4200)(50)=%s$ J；沸水：$(0.010)(4200)(50)=%s$ J \quad 1M\\ 多放出 $%s$ J（即潛熱） \quad 1A' % (g(a), g(b), g(a - b)),
   r'Steam: $(0.010)(2.26\times10^{6})+(0.010)(4200)(50)=%s$ J; boiling water: $(0.010)(4200)(50)=%s$ J \quad 1M\\ The steam gives out $%s$ J more (the latent heat) \quad 1A' % (g(a), g(b), g(a - b)))

# S19 鋁鍋 + 水，用蒸汽加熱
C, mw, t0, tf = 400, 1.0, 20, 80
v = (C + mw * CW) * (tf - t0) / (LV + CW * (100 - tf))
chk('S19', equil([(v, 's', 100), (mw, 'w', t0)], C, t0)[0], tf)
S2(2, 3, 4, r'一個熱容量為 400 J °C$^{-1}$ 的鋁鍋盛着 1.0 kg 的水，鍋和水都是 20 °C。把 100 °C 的蒸汽通入水中，直至鍋和水升至 80 °C。假設沒有熱量散失到周圍。求所需蒸汽的質量。' + DZ('wv'),
   r'An aluminium pot of heat capacity 400 J °C$^{-1}$ contains 1.0 kg of water, both at 20 °C. Steam at 100 °C is passed into the water until the pot and water reach 80 °C. Assume no heat is lost to the surroundings. Find the mass of steam needed.' + DE('wv'),
   r'$m(2.26\times10^{6})+m(4200)(100-80)$ \quad 1M\\ $=(400+1.0\times4200)(80-20)$ \quad 1M\\ $m=%s$ kg \quad 1A' % sf(v))

# S20 剩下 40% 冰，求水初溫
mi, mw = 0.060, 0.15
v = 0.6 * mi * LF / (mw * CW)
chk('S20', equil([(mi, 'i', 0), (mw, 'w', v)])[1], 0.4 * mi)
S2(3, 3, 4, r'把 0.060 kg、0 °C 的冰放入 0.15 kg 的水中。達到熱平衡時，有 40\% 的冰仍未熔化。' + NL_Z + '求水的初溫。' + DZ(),
   r'0.060 kg of ice at 0 °C is put into 0.15 kg of water. At thermal equilibrium, 40\% of the ice is still unmelted. ' + NL_E + ' Find the initial temperature of the water.' + DE(),
   r'冰未全熔，末溫為 0 °C；熔化的冰 $=0.60\times0.060=0.036$ kg \quad 1\\ $(0.15)(4200)\theta=(0.036)(3.34\times10^{5})$ \quad 1M\\ $\theta=%s$ °C \quad 1A' % sf(v),
   r'Not all the ice melts, so the final temperature is 0 °C; ice melted $=0.60\times0.060=0.036$ kg \quad 1\\ $(0.15)(4200)\theta=(0.036)(3.34\times10^{5})$ \quad 1M\\ $\theta=%s$ °C \quad 1A' % sf(v))


# ======================= 自我檢查 =======================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('mix', 'MC'): 50, ('mix', 'SQ'): 30, ('mix', 'S'): 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3), i
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q['opts_' + L]
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    for opts, cor, letter in CHECK:
        assert opts['ABCD'.index(letter)] == cor, (opts, cor, letter)
    for tag, a, b in VERIFY:
        assert close(a, b, 1e-6), (tag, a, b)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
