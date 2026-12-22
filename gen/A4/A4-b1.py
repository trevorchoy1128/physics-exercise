# A4 新題（批次 A4-b1）：物態與分子模型、加熱及冷卻曲線
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'states': {'zh': '物態與分子模型', 'en': 'States of matter and the molecular model'},
          'curve': {'zh': '加熱及冷卻曲線', 'en': 'Heating and cooling curves'}}
T = 'states'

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
    if float(sf(m, n)) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    if s in ('-0', ''):
        s = '0'
    return s.replace('-', '−')


GIVEN_ZH = r'已知：水的比熱容量 = 4200 J kg$^{-1}$ °C$^{-1}$；冰的比熱容量 = 2100 J kg$^{-1}$ °C$^{-1}$；冰的熔解比潛熱 = $3.34\times10^{5}$ J kg$^{-1}$；水的汽化比潛熱 = $2.26\times10^{6}$ J kg$^{-1}$'
GIVEN_EN = r'Given: specific heat capacity of water = 4200 J kg$^{-1}$ °C$^{-1}$; specific heat capacity of ice = 2100 J kg$^{-1}$ °C$^{-1}$; specific latent heat of fusion of ice = $3.34\times10^{5}$ J kg$^{-1}$; specific latent heat of vaporization of water = $2.26\times10^{6}$ J kg$^{-1}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
XL = {'zh': r'時間 $t$ / min', 'en': r'time $t$ / min'}
YL = {'zh': r'溫度 $\theta$ / °C', 'en': r'temperature $\theta$ / °C'}
QL = {'zh': r'所吸收的能量 $E$ / kJ', 'en': r'energy absorbed $E$ / kJ'}
W = {'zh': {'solid': '固態', 'liquid': '液態', 'gas': '氣態', 'water': '水', 'wax': '蠟', 'tube': '試管',
            'heat': '加熱', 'bath': '熱水', 'air': '空氣', 'th': '溫度計', 'X': '物質 X', 'naph': '萘'},
     'en': {'solid': 'solid', 'liquid': 'liquid', 'gas': 'gas', 'water': 'water', 'wax': 'wax', 'tube': 'test tube',
            'heat': 'heat', 'bath': 'hot water', 'air': 'air', 'th': 'thermometer', 'X': 'substance X', 'naph': 'naphthalene'}}


def _interp(pts, x):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 <= x <= x2 and x2 > x1:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return pts[-1][1]


def sk(L, pts, xmax, ymin, ymax, Wd=6.0, H=3.4, yt=(), xt=(), lets=(), xlab=None, ylab=None, origin=None, extra=(), dots=False):
    """略圖（無方格）。yt: [(值, x位置或 None)] 由 θ 軸畫虛線到曲線；xt: [(值, 文字)] 由 t 軸畫虛線到曲線；
    lets: [(x, y, 字, 位置)] 數據坐標；extra: [(點列, 選項)] 其他曲線。"""
    X = lambda v: v / xmax * Wd
    Y = lambda v: (v - ymin) / (ymax - ymin) * H
    b = PIC
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[below left,inner sep=3pt,yshift=-9pt] {%s};' % (Wd + 0.5, xlab or XL[L])
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.45, ylab or YL[L])
    b += r'\node[below left,inner sep=2pt] at (0,0) {%s};' % (origin if origin is not None else ('0' if ymin == 0 else g(ymin)))
    for v, xx in yt:
        xr = xx if xx is not None else next(x for x, y in pts if abs(y - v) < 1e-9)
        b += r'\draw[dashed,gray] (0,%.3f) -- (%.3f,%.3f);' % (Y(v), X(xr), Y(v))
        b += r'\node[left,inner sep=2pt] at (0,%.3f) {%s};' % (Y(v), g(v))
    for v, lab in xt:
        b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,%.3f);' % (X(v), X(v), Y(_interp(pts, v)))
        b += r'\node[below,inner sep=2pt] at (%.3f,0) {%s};' % (X(v), lab)
    b += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts)
    for p, opt in extra:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in p))
    for x, y, t, pos in lets:
        if dots:
            b += r'\fill (%.3f,%.3f) circle (1.3pt);' % (X(x), Y(y))
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t)
    return b + END


def gr(L, pts, xmax, xmaj, ymin, ymax, ymaj, u=0.9, minor=5, lets=(), xlab=None, ylab=None, extra=(), ytl=None):
    """方格線圖：兩軸每主格同為 u cm，每主格 minor 小格（正方形）。"""
    nx, ny = round(xmax / xmaj), round((ymax - ymin) / ymaj)
    X = lambda v: v / xmaj * u
    Y = lambda v: (v - ymin) / ymaj * u
    s = u / minor
    b = PIC
    b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (s, nx * u, ny * u)
    b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (u, nx * u, ny * u)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[below left,inner sep=3pt,yshift=-17pt] {%s};' % (nx * u + 0.5, xlab or XL[L])
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * u + 0.45, ylab or YL[L])
    for i in range(1, nx + 1):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below] {%s};' % (i * u, g(i * xmaj))
    for j in range(0, ny + 1):
        if j == 0 and ymin == 0:
            continue
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left] {%s};' % (j * u, g(ymin + j * ymaj))
    if ymin == 0:
        b += r'\node[below left] at (0,0) {0};'
    else:
        b += r'\node[below] at (0,-0.08) {0};'
    b += r'\draw[very thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts)
    for p, opt in extra:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in p))
    for x, y, t, pos in lets:
        b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t)
    return b + END


def panels(L, curves, xmax, ymin, ymax, yt=(), tags='PQRS', w=2.6, h=1.7, ylab=None):
    """四幅小略圖 2×2，標 P Q R S。yt: 要在 θ 軸標示的溫度值（虛線橫跨）。"""
    b = PIC
    for k, pts in enumerate(curves):
        ox = (k % 2) * (w + 1.6)
        oy = -(k // 2) * (h + 1.3)
        X = lambda v: ox + v / xmax * w
        Y = lambda v: oy + (v - ymin) / (ymax - ymin) * h
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[below,font=\footnotesize] {$t$};' % (ox, Y(ymin), ox + w + 0.3, Y(ymin))
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[left,font=\footnotesize] {$\theta$ / °C};' % (ox, Y(ymin), ox, oy + h + 0.3)
        for v in yt:
            b += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f); \node[left,font=\footnotesize,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (ox, Y(v), ox + w, Y(v), ox, Y(v), g(v))
        b += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts)
        b += r'\node[font=\bfseries] at (%.3f,%.3f) {%s};' % (ox + w / 2, oy - 0.45, tags[k])
    return b + END


def _circ(x, y, r=0.16):
    return r'\draw[fill=gray!45] (%.3f,%.3f) circle (%.3f);' % (x, y, r)


def pbox(x0, kind, lab, seed=1, s=2.2):
    """分子模型方盒：kind = solid / liquid / gas。"""
    b = r'\draw[line width=0.8pt] (%.3f,0) rectangle (%.3f,%.3f);' % (x0, x0 + s, s)
    rnd = random.Random(seed)
    if kind == 'solid':
        for i in range(5):
            for j in range(5):
                b += _circ(x0 + 0.3 + i * 0.4, 0.3 + j * 0.4)
    elif kind == 'liquid':
        P = []
        tries = 0
        while len(P) < 19 and tries < 20000:
            tries += 1
            x, y = x0 + 0.2 + rnd.random() * (s - 0.4), 0.2 + rnd.random() * (s * 0.72 - 0.2)
            if all((x - a) ** 2 + (y - c) ** 2 > 0.345 ** 2 for a, c in P):
                P.append((x, y))
        for x, y in P:
            b += _circ(x, y)
    else:
        P = []
        tries = 0
        while len(P) < 6 and tries < 50000:
            tries += 1
            x, y = x0 + 0.3 + rnd.random() * (s - 0.6), 0.3 + rnd.random() * (s - 0.6)
            if all((x - a) ** 2 + (y - c) ** 2 > 0.62 ** 2 for a, c in P):
                P.append((x, y))
        for x, y in P:
            for _ in range(200):
                a = rnd.random() * 2 * math.pi
                ex, ey = x + 0.5 * math.cos(a), y + 0.5 * math.sin(a)
                if x0 + 0.08 < ex < x0 + s - 0.08 and 0.08 < ey < s - 0.08:
                    break
            b += _circ(x, y)
            b += r'\draw[-{Stealth[length=1.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.2 * math.cos(a), y + 0.2 * math.sin(a), x + 0.5 * math.cos(a), y + 0.5 * math.sin(a))
    b += r'\node[below] at (%.3f,-0.05) {%s};' % (x0 + s / 2, lab)
    return b


def boxes(kinds, labs, seeds=(3, 5, 8)):
    b = PIC
    for i, (k, l) in enumerate(zip(kinds, labs)):
        b += pbox(i * 3.0, k, l, seeds[i % 3])
    return b + END


def table(rows, hw=2.4, cw=1.3, rh=0.62):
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


def beaker(x, y, w, h, lev, fill='gray!15'):
    s = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x, y, x + w, y + lev)
    s += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + h, x, y, x + w, y, x + w, y + h)
    s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + lev, x + w, y + lev)
    return s


def tube_fig(L, bath=True, sub='wax'):
    """試管內的物質及溫度計；bath=True 時試管放在燒杯熱水中加熱，否則夾在空氣中冷卻。"""
    t = W[L]
    b = PIC
    if bath:
        b += beaker(0, 0, 2.6, 2.4, 1.7)
        b += r'\draw[-{Stealth[length=2mm]},thick] (1.3,-0.9) -- (1.3,-0.15); \node[right] at (1.4,-0.6) {%s};' % t['heat']
        b += r'\draw[gray] (2.3,1.0) -- (3.0,1.0) node[right,black] {%s};' % t['bath']
    tx, tw, ty = 1.05, 0.5, 0.35
    b += r'\fill[gray!55] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (tx, ty + 0.25, tx + tw, ty + 1.2)
    b += r'\fill[gray!55] (%.3f,%.3f) arc[start angle=180,end angle=360,radius=%.3f];' % (tx, ty + 0.25, tw / 2)
    b += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f) arc[start angle=180,end angle=360,radius=%.3f] -- (%.3f,%.3f);' % (tx, 3.4, tx, ty + 0.25, tw / 2, tx + tw, 3.4)
    b += thermometer(tx + tw / 2, ty + 0.35, 3.5, 0.45)
    b += r'\draw[gray] (%.3f,%.3f) -- (3.0,%.3f) node[right,black] {%s};' % (tx + tw - 0.05, ty + 0.75, 1.75 if bath else ty + 0.75, t[sub])
    b += r'\draw[gray] (%.3f,3.1) -- (3.0,3.1) node[right,black] {%s};' % (tx + tw / 2 + 0.1, t['th'])
    b += r'\draw[gray] (%.3f,2.6) -- (3.0,2.5) node[right,black] {%s};' % (tx + tw, t['tube'])
    if not bath:
        b += r'\node[right] at (3.0,0.0) {%s};' % ('（放在空氣中冷卻）' if L == 'zh' else '(cooling in air)')
    return b + END


def tri(L):
    """三態轉變圖，箭咀 1–5。"""
    t = W[L]
    b = PIC
    b += r'\node[draw,thick,minimum width=1.6cm,minimum height=0.8cm] (S) at (0,0) {%s};' % t['solid']
    b += r'\node[draw,thick,minimum width=1.6cm,minimum height=0.8cm] (Lq) at (5,0) {%s};' % t['liquid']
    b += r'\node[draw,thick,minimum width=1.6cm,minimum height=0.8cm] (G) at (2.5,3.2) {%s};' % t['gas']
    b += r'\draw[-{Stealth[length=2.2mm]},thick] ([yshift=5pt]S.east) -- node[above] {1} ([yshift=5pt]Lq.west);'
    b += r'\draw[-{Stealth[length=2.2mm]},thick] ([yshift=-5pt]Lq.west) -- node[below] {2} ([yshift=-5pt]S.east);'
    b += r'\draw[-{Stealth[length=2.2mm]},thick] ([xshift=8pt]Lq.north) -- node[right] {3} ([xshift=20pt]G.south);'
    b += r'\draw[-{Stealth[length=2.2mm]},thick] ([xshift=6pt]G.south) -- node[left] {4} ([xshift=-6pt]Lq.north);'
    b += r'\draw[-{Stealth[length=2.2mm]},thick] ([xshift=-8pt]S.north) -- node[left] {5} ([xshift=-20pt]G.south);'
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(4041)


def _pick():
    m = min(CNT.values())
    return _rnd.choice([k for k in 'ABCD' if CNT[k] == m])


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """why 內 @1 @2 @3 換成三個錯誤選項的字母（按 wrong 次序）。"""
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


def KP(zh, en):
    """(KE, PE) 表格式選項。"""
    return (zh, en)


Q = []

# #####################################################################
# 課題 states：物態與分子模型（MC 17、SQ 10、S 7）
# #####################################################################
T = 'states'

# ---- MC ----
# st1 易：辨認三幅分子模型圖
Q.append(mc(1,
    r'下圖顯示同一物質在三種物態時分子排列的模型 P、Q 和 R。下列哪一項正確指出 P、Q 和 R 所代表的物態？',
    r'The figure shows models P, Q and R of the arrangement of molecules of the same substance in three states. Which of the following correctly identifies the states represented by P, Q and R?',
    ('P：氣態；Q：固態；R：液態', 'P: gas; Q: solid; R: liquid'),
    [('P：液態；Q：固態；R：氣態', 'P: liquid; Q: solid; R: gas'),
     ('P：氣態；Q：液態；R：固態', 'P: gas; Q: liquid; R: solid'),
     ('P：固態；Q：液態；R：氣態', 'P: solid; Q: liquid; R: gas')],
    r'P 的分子相距很遠並向各方向高速運動，是氣態；Q 的分子規則地排列，是固態；R 的分子靠得很近但排列不規則，是液態。@1、@2、@3 把各物態的特徵混淆了。',
    r'In P the molecules are far apart and move fast in all directions: gas. In Q they are arranged regularly: solid. In R they are close together but irregularly arranged: liquid. @1, @2 and @3 mix up the features of the states.',
    fig=boxes(['gas', 'solid', 'liquid'], ['P', 'Q', 'R'])))

# st2 易：昇華名稱
Q.append(mc(1,
    r'舞台上把乾冰（固態二氧化碳）放在暖水上製造「白霧」效果。乾冰會直接由固態變成氣態，期間沒有變成液態。這個物態改變稱為甚麼？',
    r'On a stage, dry ice (solid carbon dioxide) is put on warm water to produce a "fog" effect. The dry ice changes directly from solid to gas without becoming a liquid. What is this change of state called?',
    ('昇華', 'sublimation'), [('熔解', 'melting'), ('蒸發', 'evaporation'), ('凝結', 'condensation')],
    r'固態直接變成氣態稱為昇華。@1：熔解是固態變成液態；@2：蒸發是液體表面的分子變成氣體；@3：凝結是氣態變成液態。',
    r'A change directly from solid to gas is sublimation. @1: melting is solid to liquid; @2: evaporation is liquid to gas at the surface; @3: condensation is gas to liquid.'))

# st3 易：只在固定位置振動
Q.append(mc(1,
    r'在哪一種物態中，分子只在固定的位置附近振動？',
    r'In which state do the molecules only vibrate about fixed positions?',
    ('固態', 'solid'), [('液態', 'liquid'), ('氣態', 'gas'), ('液態和氣態', 'liquid and gas')],
    r'固體分子被很強的分子間作用力束縛在固定位置，只能在該位置附近振動。液體分子可以互相滑過；氣體分子在整個容器內自由運動。',
    r'In a solid, strong intermolecular forces hold the molecules in fixed positions, so they can only vibrate about these positions. Liquid molecules can slide past one another; gas molecules move freely throughout the container.'))

# st4 易：兩個情境的名稱（表格式選項）
Q.append(mc(1,
    r'(1) 把熔化了的朱古力倒進模具，放入雪櫃後朱古力變硬。\\(2) 洗熱水澡時，浴室鏡子上出現小水點。\\下列哪一項正確指出 (1) 和 (2) 所涉及的物態改變？',
    r'(1) Melted chocolate is poured into a mould and becomes hard in a refrigerator.\\(2) Small water droplets appear on the bathroom mirror during a hot shower.\\Which of the following correctly names the changes of state in (1) and (2)?',
    ('(1) 凝固；(2) 凝結', '(1) freezing; (2) condensation'),
    [('(1) 凝結；(2) 凝固', '(1) condensation; (2) freezing'),
     ('(1) 凝固；(2) 蒸發', '(1) freezing; (2) evaporation'),
     ('(1) 熔解；(2) 凝結', '(1) melting; (2) condensation')],
    r'(1) 液態朱古力變成固態：凝固。(2) 熱空氣中的水蒸氣遇到較冷的鏡面變成液態水：凝結。@1 把兩者倒轉；@2：水點是由氣態變成液態，不是蒸發；@3：朱古力由液態變成固態，不是熔解。',
    r'(1) Liquid chocolate becomes solid: freezing. (2) Water vapour in the warm air meets the cooler mirror and becomes liquid: condensation. @1 swaps them; @2: the droplets form from gas to liquid, not evaporation; @3: the chocolate changes from liquid to solid, not melting.'))

# st5 易：表格判斷 25 °C 時的物態
Q.append(mc(1,
    r'下表列出三種物質 P、Q 和 R 的熔點和沸點。哪一種物質在 20 °C 時是液態？',
    r'The table shows the melting points and boiling points of three substances P, Q and R. Which substance is a liquid at 20 °C?',
    'R', ['P', 'Q', ('P 和 R', 'P and R')],
    r'液態的溫度範圍在熔點與沸點之間。R：−95 °C $<$ 20 °C $<$ 56 °C，是液態。P 的沸點 −183 °C 低於 20 °C，是氣態；Q 的熔點 801 °C 高於 20 °C，是固態。',
    r'A substance is liquid between its melting point and boiling point. R: −95 °C $<$ 20 °C $<$ 56 °C, so it is liquid. P boils at −183 °C, below 20 °C, so it is a gas; Q melts at 801 °C, above 20 °C, so it is a solid.',
    fig_zh=table([('物質', ['P', 'Q', 'R']), ('熔點 / °C', ['−218', '801', '−95']), ('沸點 / °C', ['−183', '1413', '56'])]),
    fig_en=table([('substance', ['P', 'Q', 'R']), ('melting point / °C', ['−218', '801', '−95']), ('boiling point / °C', ['−183', '1413', '56'])], hw=3.2)))

# st6 易：液體形狀與體積
Q.append(mc(1,
    r'把 200 cm$^3$ 的水由一個圓柱形量筒倒進一個方形膠盒。下列哪一項正確描述水的形狀和體積？',
    r'200 cm$^3$ of water is poured from a cylindrical measuring cylinder into a square plastic box. Which of the following correctly describes the shape and volume of the water?',
    ('形狀改變；體積不變', 'shape changes; volume unchanged'),
    [('形狀不變；體積不變', 'shape unchanged; volume unchanged'),
     ('形狀改變；體積改變', 'shape changes; volume changes'),
     ('形狀不變；體積改變', 'shape unchanged; volume changes')],
    r'液體分子靠得很近（所以體積固定），但可以互相滑過（所以會流動，形狀隨容器改變）。@1 描述的是固體；@2 描述的是氣體。',
    r'Liquid molecules are close together (fixed volume) but can slide past one another (so the liquid flows and takes the shape of the container). @1 describes a solid; @2 describes a gas.'))

# st7 中：熔解時 KE / PE
Q.append(mc(2,
    r'一塊 0 °C 的冰熔解成 0 °C 的水。在這過程中，水分子的平均動能和平均勢能有何改變？',
    r'A block of ice at 0 °C melts into water at 0 °C. During this process, how do the average kinetic energy and the average potential energy of the water molecules change?',
    ('平均動能：不變；平均勢能：增加', 'average KE: unchanged; average PE: increases'),
    [('平均動能：增加；平均勢能：不變', 'average KE: increases; average PE: unchanged'),
     ('平均動能：增加；平均勢能：增加', 'average KE: increases; average PE: increases'),
     ('平均動能：不變；平均勢能：減少', 'average KE: unchanged; average PE: decreases')],
    r'溫度不變，所以分子的平均動能不變。冰吸收的能量用來克服分子間的吸引力，令分子勢能增加。@1、@2：誤以為吸收能量一定令溫度（動能）上升；@3：熔解要吸收能量，勢能應增加。',
    r'The temperature is constant, so the average KE is unchanged. The energy absorbed is used to overcome the intermolecular attraction, so the PE increases. @1, @2: absorbing energy wrongly taken to always raise the temperature (KE); @3: melting absorbs energy, so PE increases.'))

# st8 中：凝結 KE / PE（冷凝器）
Q.append(mc(2,
    r'在一個蒸餾實驗中，78 °C 的酒精蒸氣在冷凝管內變成 78 °C 的液態酒精。在這過程中，下列哪一項正確？',
    r'In a distillation experiment, ethanol vapour at 78 °C becomes liquid ethanol at 78 °C in a condenser. Which of the following is correct during this process?',
    ('酒精放出能量，分子的平均勢能減少', 'the ethanol releases energy and the average PE of its molecules decreases'),
    [('酒精吸收能量，分子的平均勢能增加', 'the ethanol absorbs energy and the average PE of its molecules increases'),
     ('酒精放出能量，分子的平均動能減少', 'the ethanol releases energy and the average KE of its molecules decreases'),
     ('酒精沒有放出或吸收能量，因為溫度不變', 'the ethanol neither releases nor absorbs energy because its temperature is constant')],
    r'凝結時分子互相靠近，分子勢能減少，能量傳給冷凝管的冷水。溫度不變，平均動能不變。@1：方向相反（那是沸騰）；@2：溫度不變，動能不變；@3：溫度不變不代表沒有能量轉移。',
    r'On condensing, the molecules come closer together and their PE decreases; the energy is given to the cooling water. The temperature is constant, so the average KE is unchanged. @1: the reverse process (boiling); @2: constant temperature means unchanged KE; @3: a constant temperature does not mean no energy transfer.'))

# st9 中：氣體判斷題
Q.append(mcs(2,
    r'下列有關氣體分子的敘述，哪些正確？\\(1) 分子以高速向各方向作隨機運動。\\(2) 分子之間的平均距離比液體的大得多。\\(3) 除了碰撞時，分子之間的作用力可以忽略。',
    r'Which of the following statements about the molecules of a gas are correct?\\(1) The molecules move randomly at high speeds in all directions.\\(2) The average separation of the molecules is much larger than that in a liquid.\\(3) Except during collisions, the forces between the molecules are negligible.',
    '123', ['12', '13', '2'],
    r'三項都是氣體分子模型的特徵：分子相距很遠（約為液體的 10 倍），所以除碰撞外分子間的作用力可以忽略，分子以高速作隨機運動。',
    r'All three are features of the molecular model of a gas: the molecules are far apart (about 10 times the separation in a liquid), so the forces between them are negligible except during collisions, and they move randomly at high speeds.'))

# st10 中：氣體易壓縮
Q.append(mc(2,
    r'把兩支針筒的出口封住，一支盛滿空氣，另一支盛滿水。推動活塞時，盛空氣的針筒很容易被壓縮，盛水的針筒卻幾乎不能被壓縮。下列哪一項最能解釋這個現象？',
    r'The nozzles of two syringes are sealed. One is filled with air and the other with water. When the pistons are pushed, the air is compressed easily but the water can hardly be compressed. Which of the following best explains this?',
    ('空氣分子之間有很大的空間，水分子則已靠得很近', 'there are large spaces between air molecules, while water molecules are already close together'),
    [('空氣分子比水分子小', 'air molecules are smaller than water molecules'),
     ('水分子之間沒有作用力', 'there are no forces between water molecules'),
     ('空氣分子靜止不動，水分子不斷運動', 'air molecules are stationary while water molecules keep moving')],
    r'氣體分子之間的平均距離很大，壓縮時分子可以靠近；液體分子已經靠得很近，再靠近時會產生很大的排斥力。@1：可壓縮與分子大小無關；@2：液體分子之間有很強的作用力；@3：氣體分子以高速運動。',
    r'Gas molecules are far apart, so they can be pushed closer together. Liquid molecules are already close, and strong repulsion arises if they are pushed closer. @1: compressibility is not due to molecular size; @2: there are strong forces between liquid molecules; @3: gas molecules move at high speeds.'))

# st11 中：哪一過程分子間距增加最多
Q.append(mc(2,
    r'下列哪一個過程中，水分子之間的平均距離增加得最多？',
    r'In which of the following processes does the average separation of water molecules increase the most?',
    ('100 °C 的水沸騰成 100 °C 的水蒸氣', 'water at 100 °C boils into steam at 100 °C'),
    [('0 °C 的冰熔解成 0 °C 的水', 'ice at 0 °C melts into water at 0 °C'),
     ('20 °C 的水加熱至 80 °C', 'water is heated from 20 °C to 80 °C'),
     ('0 °C 的水凝固成 0 °C 的冰', 'water at 0 °C freezes into ice at 0 °C')],
    r'液態變成氣態時，分子由互相靠近變成相距很遠（約為原來的 10 倍），分子間距增加最多。@1、@3：固態和液態的分子間距相差很小；@2：液體受熱時分子間距只輕微增加。',
    r'From liquid to gas the molecules go from being close together to far apart (about 10 times the separation), the largest increase. @1, @3: the separations in solid and liquid are similar; @2: heating a liquid only increases the separation slightly.'))

# st12 中：凝固時分子
Q.append(mc(2,
    r'把冰格內 0 °C 的水放入冷凍格，水凝固成 0 °C 的冰。下列哪一項正確描述凝固期間的水分子？',
    r'Water at 0 °C in an ice tray is put into a freezer and freezes into ice at 0 °C. Which of the following correctly describes the water molecules during freezing?',
    ('分子排列成規則的形式，分子勢能減少，平均動能不變', 'they become regularly arranged; their PE decreases while their average KE is unchanged'),
    [('分子排列成規則的形式，平均動能減少，分子勢能不變', 'they become regularly arranged; their average KE decreases while their PE is unchanged'),
     ('分子停止運動，平均動能變為零', 'they stop moving and their average KE becomes zero'),
     ('分子相距更遠，分子勢能增加', 'they move farther apart and their PE increases')],
    r'凝固時溫度不變，平均動能不變；分子被束縛在規則的位置，放出能量，分子勢能減少。@1：溫度不變，動能不變；@2：固體分子仍在振動；@3：凝固要放出能量，勢能減少。',
    r'The temperature is constant during freezing, so the average KE is unchanged; the molecules become held in a regular pattern and release energy, so their PE decreases. @1: constant temperature means constant KE; @2: molecules in a solid still vibrate; @3: freezing releases energy, so PE decreases.'))

# st13 中：物態改變時溫度不變的原因
Q.append(mc(2,
    r'一種純物質在熔點熔解時，雖然一直吸收能量，溫度卻保持不變。下列哪一項是正確的解釋？',
    r'When a pure substance melts at its melting point, its temperature stays constant although it keeps absorbing energy. Which of the following is the correct explanation?',
    ('所吸收的能量用來增加分子的勢能，而不是增加分子的動能', 'the energy absorbed increases the potential energy of the molecules, not their kinetic energy'),
    [('所吸收的能量全部散失到周圍', 'all the energy absorbed is lost to the surroundings'),
     ('所吸收的能量用來增加分子的動能，而不是增加分子的勢能', 'the energy absorbed increases the kinetic energy of the molecules, not their potential energy'),
     ('熔解時物質的比熱容量變為零', 'the specific heat capacity of the substance becomes zero during melting')],
    r'溫度反映分子的平均動能。熔解時能量用來克服分子間的吸引力，增加分子勢能，平均動能不變，所以溫度不變。@1：能量確實被物質吸收；@2：若動能增加，溫度便會上升；@3：比熱容量不是這樣理解的。',
    r'Temperature reflects the average KE of the molecules. During melting the energy is used to overcome intermolecular attraction, raising the PE while the average KE stays the same, so the temperature is constant. @1: the energy is absorbed by the substance; @2: if KE increased the temperature would rise; @3: this is not what specific heat capacity means.'))

# st14 中：液態氧的內能
Q.append(mcs(2,
    r'把一些 −183 °C 的液態氧加熱，它在 −183 °C 沸騰成氧氣。在沸騰期間，下列哪些敘述正確？\\(1) 氧分子的平均動能不變。\\(2) 氧的內能增加。\\(3) 氧分子之間的平均距離大幅增加。',
    r'Some liquid oxygen at −183 °C is heated and boils into oxygen gas at −183 °C. During boiling, which of the following statements are correct?\\(1) The average KE of the oxygen molecules is unchanged.\\(2) The internal energy of the oxygen increases.\\(3) The average separation of the oxygen molecules increases greatly.',
    '123', ['1', '13', '23'],
    r'(1) 溫度不變，平均動能不變。(2) 吸收的能量令分子勢能增加，內能 = 動能 + 勢能，所以內能增加。(3) 液態變氣態，分子間距大幅增加。三項都正確。',
    r'(1) Constant temperature, so the average KE is unchanged. (2) The energy absorbed increases the PE; internal energy = KE + PE, so it increases. (3) From liquid to gas the separation increases greatly. All three are correct.'))

# st15 難：同溫冰與水
Q.append(mcs(3,
    r'燒杯 X 盛有 0.5 kg、0 °C 的冰，燒杯 Y 盛有 0.5 kg、0 °C 的水。下列哪些敘述正確？\\(1) X 和 Y 內水分子的平均動能相同。\\(2) Y 內的水的內能比 X 內的冰的大。\\(3) Y 內水分子的排列比 X 內的規則。',
    r'Beaker X contains 0.5 kg of ice at 0 °C and beaker Y contains 0.5 kg of water at 0 °C. Which of the following statements are correct?\\(1) The average KE of the water molecules in X and Y is the same.\\(2) The internal energy of the water in Y is greater than that of the ice in X.\\(3) The molecules in Y are arranged more regularly than those in X.',
    '12', ['1', '13', '123'],
    r'(1) 溫度相同，平均動能相同。(2) 冰熔解成水要吸收 $ml_f$ 的能量，水的分子勢能較大，所以內能較大。(3) 錯：X 內的冰是固體，分子排列規則；Y 內的水是液體，分子排列不規則。',
    r'(1) Same temperature, so the same average KE. (2) Melting ice needs $ml_f$ of energy, so the water has more molecular PE and hence more internal energy. (3) Wrong: the ice in X is a solid with a regular arrangement of molecules; the water in Y is a liquid with an irregular arrangement.'))

# st16 難：由體積比估計分子間距比
r = 1670 ** (1 / 3)
Q.append(mc(3,
    r'1.0 g 的水在 100 °C 時體積約為 1.0 cm$^3$；1.0 g、100 °C 的水蒸氣在大氣壓下的體積約為 1670 cm$^3$。水蒸氣分子之間的平均距離約為水分子之間的平均距離的多少倍？',
    r'1.0 g of water at 100 °C occupies about 1.0 cm$^3$; 1.0 g of steam at 100 °C and atmospheric pressure occupies about 1670 cm$^3$. Roughly how many times the average separation of the water molecules is the average separation of the steam molecules?',
    sf(r, 2), [sf(1670, 3), sf(math.sqrt(1670), 2), sf(1670 / 3, 3)],
    r'分子數目相同，每個分子佔的體積變為 1670 倍。體積 $\propto$（間距）$^3$，所以間距比 $=\sqrt[3]{1670}\approx %s$。@1：把體積比當作距離比；@2：誤用平方根；@3：誤把體積比除以 3。' % sf(r, 2),
    r'The number of molecules is the same, so the volume per molecule becomes 1670 times. Volume $\propto$ (separation)$^3$, so the ratio of separations $=\sqrt[3]{1670}\approx %s$. @1: the volume ratio taken as the distance ratio; @2: square root used; @3: the volume ratio divided by 3.' % sf(r, 2)))

# st17 難：判斷題 — 熔解 / 沸騰
Q.append(mcs(3,
    r'下列有關物態改變的敘述，哪些正確？\\(1) 固體熔解時，分子之間的平均距離大幅增加。\\(2) 液體沸騰時，所吸收的能量用來分開分子，並把周圍的大氣推開。\\(3) 在 100 °C 時，水蒸氣分子與水分子的平均動能相同。',
    r'Which of the following statements about changes of state are correct?\\(1) When a solid melts, the average separation of its molecules increases greatly.\\(2) When a liquid boils, the energy absorbed is used to separate the molecules and to push back the surrounding atmosphere.\\(3) At 100 °C, steam molecules and water molecules have the same average KE.',
    '23', ['2', '3', '123'],
    r'(1) 錯：固態和液態的分子間距相差很小，熔解時間距只輕微改變。(2) 對：汽化時分子要互相分開，而氣體體積大增，要把大氣推開。(3) 對：溫度相同，平均動能相同。',
    r'(1) Wrong: the separations in solid and liquid are similar; melting changes it only slightly. (2) Correct: on vaporization the molecules are separated, and the large increase in volume pushes back the atmosphere. (3) Correct: same temperature, same average KE.'))

# ---- SQ ----
# SQS1 易
Q.append(sq(1,
    r'下圖顯示某物質在三種物態 X、Y 和 Z 時分子排列的模型。',
    r'The figure shows models of the arrangement of molecules of a substance in three states X, Y and Z.',
    [P(3, 3, r'寫出 X、Y 和 Z 各代表哪一種物態。', r'State which state each of X, Y and Z represents.',
       r'X：液態；Y：氣態；Z：固態', r'X: liquid; Y: gas; Z: solid', '1+1+1'),
     P(2, 3, r'在哪一種物態中，分子可以在整個容器內自由運動？描述這種物態中分子之間的距離。',
       r'In which state can the molecules move freely throughout the container? Describe the separation of the molecules in this state.',
       r'氣態（Y）。分子之間相距很遠（遠大於分子的大小）。', r'Gas (Y). The molecules are far apart (much larger than the size of a molecule).', '1+1')],
    fig=boxes(['liquid', 'gas', 'solid'], ['X', 'Y', 'Z'], seeds=(11, 13, 2))))

# SQS2 易：熔點沸點表
Q.append(sq(1,
    r'下表列出四種物質的熔點和沸點。',
    r'The table shows the melting points and boiling points of four substances.',
    [P(2, 2, r'寫出各物質在 25 °C 時的物態。', r'State the state of each substance at 25 °C.',
       r'W：液態；X：液態；Y：液態；Z：氣態（全對 2 分；對 2–3 個 1 分）', r'W: liquid; X: liquid; Y: liquid; Z: gas (all correct 2; 2–3 correct 1)', '2'),
     P(2, 3, r'一名學生想製造一支量度 −50 °C 至 50 °C 的液體溫度計。W 和 X 之中，哪一種較適合作溫度計內的液體？解釋你的答案。',
       r'A student wants to make a liquid-in-glass thermometer to measure from −50 °C to 50 °C. Which of W and X is more suitable as the liquid? Explain your answer.',
       r'W。X 在 −39 °C 便凝固，不能量度低於 −39 °C 的溫度；W 在 −114 °C 至 78 °C 都是液態。',
       r'W. X freezes at −39 °C, so it cannot measure below −39 °C; W stays liquid from −114 °C to 78 °C.', '1+1')],
    fig_zh=table([('物質', ['W', 'X', 'Y', 'Z']), ('熔點 / °C', ['−114', '−39', '0', '−210']), ('沸點 / °C', ['78', '357', '100', '−196'])]),
    fig_en=table([('substance', ['W', 'X', 'Y', 'Z']), ('melting point / °C', ['−114', '−39', '0', '−210']), ('boiling point / °C', ['78', '357', '100', '−196'])], hw=3.2)))

# SQS3 易：三態轉變圖
Q.append(sq(1,
    r'下圖顯示物質在三種物態之間的轉變，箭咀 1 至 5 代表不同的物態改變。',
    r'The figure shows the changes between the three states of matter. Arrows 1 to 5 represent different changes of state.',
    [P(2, 2, r'寫出箭咀 1、2、3 和 4 所代表的物態改變的名稱。', r'Name the changes of state represented by arrows 1, 2, 3 and 4.',
       r'1：熔解；2：凝固；3：汽化（沸騰或蒸發）；4：凝結（全對 2 分；對 2–3 個 1 分）',
       r'1: melting; 2: freezing (solidification); 3: vaporization (boiling or evaporation); 4: condensation (all correct 2; 2–3 correct 1)', '2'),
     P(2, 2, r'寫出箭咀 5 所代表的物態改變的名稱，並舉出一個日常例子。', r'Name the change of state represented by arrow 5 and give an everyday example.',
       r'昇華；例如乾冰變成二氧化碳氣體／衣櫃內的樟腦丸逐漸變小。', r'Sublimation; e.g. dry ice turning into carbon dioxide gas / mothballs in a wardrobe getting smaller.', '1+1')],
    **figs(tri)))

# SQS4 中：沸騰水
Q.append(sq(2,
    r'電熱水壺內的水在 100 °C 沸騰，產生 100 °C 的水蒸氣。',
    r'Water in an electric kettle boils at 100 °C, producing steam at 100 °C.',
    [P(1, 2, r'比較水分子在水和水蒸氣中的平均距離。', r'Compare the average separation of the water molecules in the water and in the steam.',
       r'水蒸氣中的分子平均距離遠大於（約 10 倍）水中的。', r'The average separation in steam is much larger (about 10 times) than in water.', '1'),
     P(2, 3, r'電熱水壺一直供應能量，但水溫保持在 100 °C。以分子模型解釋原因。',
       r'The kettle keeps supplying energy but the water temperature stays at 100 °C. Explain this using the molecular model.',
       r'能量用來克服分子間的吸引力，把分子分開，增加分子勢能；分子的平均動能不變，所以溫度不變。',
       r'The energy is used to overcome the intermolecular attraction and separate the molecules, increasing their PE; the average KE is unchanged, so the temperature stays constant.', '1+1'),
     P(1, 1, r'水沸騰期間，水的內能有何改變？', r'How does the internal energy of the water change during boiling?',
       r'增加（分子勢能增加）。', r'It increases (molecular PE increases).', '1')]))

# SQS5 中：乾冰昇華
Q.append(sq(2,
    r'把一塊 −78 °C 的乾冰（固態二氧化碳）放在碟上。乾冰逐漸變小，但碟上沒有液體出現。',
    r'A block of dry ice (solid carbon dioxide) at −78 °C is put on a plate. The dry ice gradually becomes smaller, but no liquid appears on the plate.',
    [P(1, 1, r'寫出這個物態改變的名稱。', r'Name this change of state.', r'昇華', r'Sublimation', '1'),
     P(2, 3, r'描述二氧化碳分子在固態和氣態時的運動有何不同。', r'Describe how the motion of carbon dioxide molecules differs in the solid and gaseous states.',
       r'固態：分子只在固定位置附近振動；氣態：分子以高速在整個空間內隨機運動。',
       r'Solid: the molecules only vibrate about fixed positions; gas: the molecules move randomly at high speeds throughout the space.', '1+1'),
     P(2, 3, r'−78 °C 的乾冰變成 −78 °C 的二氧化碳氣體時，分子的平均動能有沒有改變？解釋你的答案。',
       r'When dry ice at −78 °C becomes carbon dioxide gas at −78 °C, does the average KE of the molecules change? Explain.',
       r'沒有改變。溫度不變，而溫度反映分子的平均動能（吸收的能量用來增加分子勢能）。',
       r'No. The temperature is unchanged and temperature reflects the average KE of the molecules (the energy absorbed increases the PE).', '1+1')]))

# SQS6 中：針筒
Q.append(sq(2,
    r'兩支相同的針筒出口都已封住。針筒 A 盛着 50 cm$^3$ 的空氣，針筒 B 盛着 50 cm$^3$ 的水。用相同的力推動兩支針筒的活塞。',
    r'Two identical syringes have their nozzles sealed. Syringe A contains 50 cm$^3$ of air and syringe B contains 50 cm$^3$ of water. The pistons of both syringes are pushed with the same force.',
    [P(1, 1, r'哪一支針筒的活塞會移動較多？', r'Which piston moves more?', r'A（空氣）', r'A (air)', '1'),
     P(2, 3, r'以分子模型解釋 (a) 的答案。', r'Explain your answer to (a) using the molecular model.',
       r'空氣分子之間的距離很大，壓縮時分子可以靠近；水分子已靠得很近，再靠近時有很大的排斥力。',
       r'Air molecules are far apart and can be pushed closer; water molecules are already close together and strong repulsive forces arise if they are pushed closer.', '1+1'),
     P(2, 3, r'把針筒 B 內的水倒進一個淺碟，水的形狀改變但體積不變。以分子模型解釋。',
       r'The water in syringe B is poured into a shallow dish. Its shape changes but its volume does not. Explain using the molecular model.',
       r'液體分子可以互相滑過，所以液體會流動並隨容器改變形狀；分子之間仍靠得很近（有吸引力），所以體積不變。',
       r'Liquid molecules can slide past one another, so the liquid flows and takes the shape of the container; the molecules remain close together (attraction between them), so the volume is fixed.', '1+1')]))

# SQS7 中：蠟燭
Q.append(sq(2,
    r'蠟燭燃點時，燭芯附近的固態蠟變成液態蠟，液態蠟沿燭芯上升，在燭芯頂部變成蠟蒸氣後燃燒。部分液態蠟沿蠟燭側面流下，並在側面變硬。',
    r'When a candle burns, solid wax near the wick becomes liquid. The liquid wax rises up the wick and turns into wax vapour at the top, which then burns. Some liquid wax runs down the side of the candle and becomes hard there.',
    [P(2, 2, r'寫出文中提及的三個物態改變的名稱。', r'Name the three changes of state mentioned.',
       r'熔解；汽化；凝固（全對 2 分；對 2 個 1 分）', r'melting; vaporization; freezing (solidification) (all correct 2; 2 correct 1)', '2'),
     P(2, 3, r'液態蠟在蠟燭側面變硬時，蠟吸收還是放出能量？蠟分子的勢能有何改變？',
       r'When the liquid wax becomes hard on the side of the candle, does the wax absorb or release energy? How does the potential energy of the wax molecules change?',
       r'放出能量；分子勢能減少。', r'It releases energy; the molecular PE decreases.', '1+1')]))

# SQS8 中：凝固模型圖
Q.append(sq(2,
    r'下圖顯示冰格內 0 °C 的水在冷凍格內凝固成 0 °C 的冰前後，水分子排列的模型。',
    r'The figure shows models of the arrangement of water molecules before and after water at 0 °C in an ice tray freezes into ice at 0 °C in a freezer.',
    [P(1, 1, r'凝固時，水吸收還是放出能量？', r'During freezing, does the water absorb or release energy?', r'放出能量', r'It releases energy.', '1'),
     P(2, 3, r'參考上圖，描述凝固時分子的排列和運動有何改變。', r'With reference to the figure, describe how the arrangement and motion of the molecules change on freezing.',
       r'排列由不規則變成規則；分子由可以互相滑過變成只在固定位置附近振動。',
       r'The arrangement changes from irregular to regular; the molecules change from sliding past one another to only vibrating about fixed positions.', '1+1'),
     P(2, 2, r'凝固期間，水分子的平均動能和勢能各有何改變？', r'During freezing, how do the average KE and the PE of the water molecules change?',
       r'平均動能不變；勢能減少。', r'Average KE unchanged; PE decreases.', '1+1')],
    fig_zh=PIC + pbox(0, 'liquid', '凝固前', 21) + r'\draw[-{Stealth[length=2.4mm]},very thick] (2.5,1.1) -- (3.5,1.1);' + pbox(3.8, 'solid', '凝固後') + END,
    fig_en=PIC + pbox(0, 'liquid', 'before', 21) + r'\draw[-{Stealth[length=2.4mm]},very thick] (2.5,1.1) -- (3.5,1.1);' + pbox(3.8, 'solid', 'after') + END))

# SQS9 難：體積比（酒精）
r = (630 / 1.3) ** (1 / 3)
Q.append(sq(3,
    r'1.0 g 的酒精（乙醇）在沸點 78 °C 時的體積約為 1.3 cm$^3$。把它全部變成 78 °C 的酒精蒸氣後，在大氣壓下體積約為 630 cm$^3$。',
    r'1.0 g of alcohol (ethanol) at its boiling point of 78 °C has a volume of about 1.3 cm$^3$. When it all turns into alcohol vapour at 78 °C, the volume at atmospheric pressure is about 630 cm$^3$.',
    [P(2, 3, r'估算酒精蒸氣分子之間的平均距離是液態酒精分子之間的平均距離的多少倍。', r'Estimate how many times the average separation of the molecules in liquid alcohol the average separation of the molecules in alcohol vapour is.',
       r'每個分子佔的體積變為 $\dfrac{630}{1.3}$ 倍；間距比 $=\sqrt[3]{\dfrac{630}{1.3}}$ (1M) $\approx %s$ (1A)' % sf(r, 2),
       r'The volume per molecule becomes $\dfrac{630}{1.3}$ times; ratio of separations $=\sqrt[3]{\dfrac{630}{1.3}}$ (1M) $\approx %s$ (1A)' % sf(r, 2), '1M+1A'),
     P(1, 2, r'利用 (a) 的結果，解釋為何氣體分子之間的作用力可以忽略。', r'Using the result of (a), explain why the forces between gas molecules are negligible.',
       r'分子之間的距離約為液體的 %s 倍，相距很遠，分子間的作用力隨距離迅速減弱，所以可以忽略。' % sf(r, 2),
       r'The molecules are about %s times as far apart as in a liquid; intermolecular forces fall off rapidly with distance, so they are negligible.' % sf(r, 2), '1'),
     P(2, 3, r'把 1 kg 的酒精汽化所需的能量（$8.5\times10^5$ J）遠多於把 1 kg 的固態酒精熔解所需的能量（$1.1\times10^5$ J）。以分子模型解釋。',
       r'The energy needed to vaporize 1 kg of alcohol ($8.5\times10^5$ J) is much more than that needed to melt 1 kg of solid alcohol ($1.1\times10^5$ J). Explain using the molecular model.',
       r'熔解時分子間距只輕微增加，只需鬆開部分分子間的束縛；汽化時分子要完全分開至相距很遠，要克服全部吸引力（並推開大氣），所以勢能增加得多很多。',
       r'On melting the separation increases only slightly and only some bonds are loosened; on vaporization the molecules must be separated completely to large distances, overcoming all the attraction (and pushing back the atmosphere), so the PE increase is much larger.', '1+1')]))

# SQS10 難：評論學生說法
mi = 0.50
QP = 1.0e5
Q.append(sq(3,
    r'一名學生說：「0 °C 的冰熔解成 0 °C 的水時，溫度沒有改變，所以冰的內能也沒有改變。」' + '\\\\' + GIVEN_ZH,
    r'A student says, "When ice at 0 °C melts into water at 0 °C, the temperature does not change, so the internal energy of the ice does not change either."' + '\\\\' + GIVEN_EN,
    [P(2, 3, r'評論這名學生的說法。', r"Comment on the student's statement.",
       r'說法錯誤。溫度不變只表示分子平均動能不變；冰吸收能量，分子勢能增加，所以內能增加。',
       r'The statement is wrong. A constant temperature only means the average KE is unchanged; the ice absorbs energy and the molecular PE increases, so the internal energy increases.', '1+1'),
     P(2, 2, r'估算 0.50 kg、0 °C 的冰全部熔解成 0 °C 的水時，內能增加了多少。', r'Estimate the increase in internal energy when 0.50 kg of ice at 0 °C melts completely into water at 0 °C.',
       r'$\Delta U\approx ml_f=0.50\times3.34\times10^5$ (1M) $=%s$ J (1A)' % sci(mi * LF, 3),
       r'$\Delta U\approx ml_f=0.50\times3.34\times10^5$ (1M) $=%s$ J (1A)' % sci(mi * LF, 3), '1M+1A'),
     P(2, 2, r'若 0.50 kg、0 °C 的冰只吸收了 $%s$ J 的能量，有多少質量的冰已熔解？此時冰水混合物的溫度是多少？' % sci(QP, 2),
       r'If the 0.50 kg of ice at 0 °C absorbs only $%s$ J of energy, what mass of ice has melted? What is the temperature of the ice-water mixture at this moment?' % sci(QP, 2),
       r'$m=\dfrac{Q}{l_f}=\dfrac{%s}{3.34\times10^5}=%s$ kg (1A)；溫度仍是 0 °C (1A)' % (sci(QP, 2), sf(QP / LF, 3)),
       r'$m=\dfrac{Q}{l_f}=\dfrac{%s}{3.34\times10^5}=%s$ kg (1A); the temperature is still 0 °C (1A)' % (sci(QP, 2), sf(QP / LF, 3)), '1A+1A')]))

# ---- S ----
m = 0.40
Q.append(s(1, 2, 3,
    r'0.40 kg、0 °C 的冰全部熔解成 0 °C 的水。冰的熔解比潛熱 = $3.34\times10^5$ J kg$^{-1}$。求冰的分子勢能共增加了多少。分子的平均動能有沒有改變？',
    r'0.40 kg of ice at 0 °C melts completely into water at 0 °C. Specific latent heat of fusion of ice = $3.34\times10^5$ J kg$^{-1}$. Find the total increase in molecular PE. Does the average KE of the molecules change?',
    r'勢能增加 $=ml_f=0.40\times3.34\times10^5=%s$ J (1M+1A)；溫度不變，平均動能不變。' % sci(m * LF, 3),
    r'Increase in PE $=ml_f=0.40\times3.34\times10^5=%s$ J (1M+1A); the temperature is constant, so the average KE is unchanged.' % sci(m * LF, 3)))

rw, rs = 1000, 0.60
Q.append(s(1, 2, 3,
    r'水在 100 °C 時的密度約為 1000 kg m$^{-3}$，100 °C 的水蒸氣在大氣壓下的密度約為 0.60 kg m$^{-3}$。1.0 kg 的水全部變成水蒸氣後，體積變為原來的多少倍？',
    r'The density of water at 100 °C is about 1000 kg m$^{-3}$ and that of steam at 100 °C and atmospheric pressure is about 0.60 kg m$^{-3}$. When 1.0 kg of water all turns into steam, by what factor does its volume increase?',
    r'$V_w=\dfrac{1.0}{1000}=1.0\times10^{-3}$ m$^3$，$V_s=\dfrac{1.0}{0.60}=%s$ m$^3$ (1M)；倍數 $=%s$ (1A)' % (sf(1 / rs, 3), sf(rw / rs, 3)),
    r'$V_w=\dfrac{1.0}{1000}=1.0\times10^{-3}$ m$^3$, $V_s=\dfrac{1.0}{0.60}=%s$ m$^3$ (1M); factor $=%s$ (1A)' % (sf(1 / rs, 3), sf(rw / rs, 3))))

ri, rv = 917, 0.598
rat = (ri / rv) ** (1 / 3)
Q.append(s(2, 2, 3,
    r'冰的密度為 917 kg m$^{-3}$，100 °C 的水蒸氣的密度為 0.598 kg m$^{-3}$。估算水蒸氣分子之間的平均距離是冰分子之間平均距離的多少倍。',
    r'The density of ice is 917 kg m$^{-3}$ and that of steam at 100 °C is 0.598 kg m$^{-3}$. Estimate how many times the average separation of the molecules in ice the average separation in steam is.',
    r'每個分子佔的體積之比 $=\dfrac{917}{0.598}=%s$ (1M)；間距比 $=\sqrt[3]{%s}\approx%s$ (1A)' % (sf(ri / rv, 4), sf(ri / rv, 4), sf(rat, 2)),
    r'Ratio of volume per molecule $=\dfrac{917}{0.598}=%s$ (1M); ratio of separations $=\sqrt[3]{%s}\approx%s$ (1A)' % (sf(ri / rv, 4), sf(ri / rv, 4), sf(rat, 2))))

m, lvn = 0.20, 1.99e5
Q.append(s(2, 2, 3,
    r'把 0.20 kg、−196 °C 的液態氮倒進一個敞口的保溫杯中，液態氮從周圍吸收能量，全部沸騰成 −196 °C 的氮氣。液態氮的汽化比潛熱 = $1.99\times10^5$ J kg$^{-1}$。求液態氮從周圍吸收的能量。',
    r'0.20 kg of liquid nitrogen at −196 °C is poured into an open vacuum flask. It absorbs energy from the surroundings and all boils into nitrogen gas at −196 °C. Specific latent heat of vaporization of liquid nitrogen = $1.99\times10^5$ J kg$^{-1}$. Find the energy absorbed from the surroundings.',
    r'$Q=ml_v=0.20\times1.99\times10^5$ (1M) $=%s$ J (1A)' % sci(m * lvn, 3),
    r'$Q=ml_v=0.20\times1.99\times10^5$ (1M) $=%s$ J (1A)' % sci(m * lvn, 3)))

m, ls_, tt = 0.30, 5.71e5, 2.5 * 3600
Q.append(s(2, 2, 3,
    r'一塊 0.30 kg 的乾冰在 2.5 小時內全部昇華成二氧化碳氣體，期間溫度保持在 −78 °C。每 1 kg 乾冰由固態直接變成氣態需吸收 $5.71\times10^5$ J 的能量。求乾冰從周圍吸收能量的平均速率。',
    r'A 0.30 kg block of dry ice sublimes completely into carbon dioxide gas in 2.5 hours, its temperature staying at −78 °C. Each 1 kg of dry ice needs to absorb $5.71\times10^5$ J of energy to change directly from solid to gas. Find the average rate at which the dry ice absorbs energy from the surroundings.',
    r'$Q=ml=0.30\times5.71\times10^5=%s$ J (1M)；$P=\dfrac{Q}{t}=\dfrac{%s}{2.5\times3600}=%s$ W (1A)' % (sci(m * ls_, 3), sci(m * ls_, 3), sf(m * ls_ / tt, 3)),
    r'$Q=ml=0.30\times5.71\times10^5=%s$ J (1M); $P=\dfrac{Q}{t}=\dfrac{%s}{2.5\times3600}=%s$ W (1A)' % (sci(m * ls_, 3), sci(m * ls_, 3), sf(m * ls_ / tt, 3))))

m, la = 0.015, 5.2e5
Q.append(s(2, 2, 3,
    r'15 g、56 °C 的丙酮蒸氣在冷凝管內全部凝結成 56 °C 的液態丙酮。丙酮的汽化比潛熱 = $5.2\times10^5$ J kg$^{-1}$。求丙酮放出的能量，並寫出丙酮分子的勢能有何改變。',
    r'15 g of acetone vapour at 56 °C condenses completely into liquid acetone at 56 °C in a condenser. Specific latent heat of vaporization of acetone = $5.2\times10^5$ J kg$^{-1}$. Find the energy released by the acetone and state how the PE of the acetone molecules changes.',
    r'$Q=ml=0.015\times5.2\times10^5=%s$ J（1M+1A，g 須換成 kg）；分子勢能減少。' % sci(m * la, 2),
    r'$Q=ml=0.015\times5.2\times10^5=%s$ J (1M+1A; g must be converted to kg); the molecular PE decreases.' % sci(m * la, 2)))

Pk, eff, tk = 1500, 0.80, 3.0 * 60
Ek = Pk * eff * tk
mk = Ek / LV
Q.append(s(3, 3, 4,
    r'一個 1500 W 的電熱水壺內的水已在 100 °C 沸騰，但水壺的自動開關失靈，水再沸騰了 3.0 min。假設電熱水壺供應的能量有 80\% 被水吸收。水的汽化比潛熱 = $2.26\times10^6$ J kg$^{-1}$。求這 3.0 min 內變成水蒸氣的水的質量，並寫出期間水分子的平均動能有何改變。',
    r'The water in a 1500 W electric kettle is already boiling at 100 °C, but the automatic switch of the kettle fails and the water boils for another 3.0 min. Assume that 80\% of the energy supplied by the kettle is absorbed by the water. Specific latent heat of vaporization of water = $2.26\times10^6$ J kg$^{-1}$. Find the mass of water turned into steam in these 3.0 min, and state how the average KE of the water molecules changes during this time.',
    r'水吸收的能量 $=0.80\times1500\times(3.0\times60)=%s$ J (1M)；$m=\dfrac{%s}{2.26\times10^6}=%s$ kg (1A)；溫度保持在 100 °C，平均動能不變 (1A)' % (sci(Ek, 3), sci(Ek, 3), sf(mk, 3)),
    r'Energy absorbed by the water $=0.80\times1500\times(3.0\times60)=%s$ J (1M); $m=\dfrac{%s}{2.26\times10^6}=%s$ kg (1A); the temperature stays at 100 °C, so the average KE is unchanged (1A)' % (sci(Ek, 3), sci(Ek, 3), sf(mk, 3))))


# #####################################################################
# 課題 curve：加熱及冷卻曲線（MC 33、SQ 20、S 13）
# #####################################################################
T = 'curve'
SEG4 = ['AB', 'BC', 'CD', 'DE']


def L6(pts, names='ABCDEF', pos=None):
    pos = pos or ['below right', 'above left', 'below right', 'below right', 'above left', 'right', 'right']
    return [(x, y, n, pos[i]) for i, ((x, y), n) in enumerate(zip(pts, names))]


def mcp(diff, zh, en, good, bad, why_zh, why_en, xmax, ymin, ymax, yt=(), ylab=None):
    """四幅小圖選一。good: 正確曲線；bad: 三條錯誤曲線（按 @1 @2 @3 次序）。why 內 @0 為正確圖的標籤。"""
    letter = _pick()
    k = 'ABCD'.index(letter)
    curves = list(bad)
    curves.insert(k, good)
    tags = 'PQRS'
    wt = [tags[i] for i in range(4) if i != k]
    why_zh = why_zh.replace('@0', tags[k])
    why_en = why_en.replace('@0', tags[k])
    for i in range(3):
        why_zh = why_zh.replace('#%d' % (i + 1), wt[i])
        why_en = why_en.replace('#%d' % (i + 1), wt[i])
    return mc(diff, zh, en, tags[k], wt, why_zh, why_en, letter=letter,
              **{'fig_zh': panels('zh', curves, xmax, ymin, ymax, yt), 'fig_en': panels('en', curves, xmax, ymin, ymax, yt)})


# ---- MC 易 ----
pts = [(0, -20), (2, 30), (6, 30), (10, 110), (22, 110), (24, 140)]
Q.append(mc(1,
    r'以一個功率恆定的電熱器加熱某固體，它的溫度–時間線圖如下。在哪一段，物質只處於液態？',
    r'A solid is heated by a heater of constant power. Its temperature–time graph is shown. In which part is the substance in the liquid state only?',
    'CD', ['AB', 'BC', 'DE'],
    r'AB：固態升溫；BC：熔解（固態和液態並存）；CD：液態升溫；DE：沸騰（液態和氣態並存）。@1 只有固態；@2、@3 有兩種物態並存。',
    r'AB: solid warming; BC: melting (solid and liquid); CD: liquid warming; DE: boiling (liquid and gas). @1 is solid only; @2 and @3 have two states together.',
    **figs(sk, pts, 25, -20, 150, yt=[(30, None), (110, None)], lets=L6(pts))))

pts = [(0, -10), (3, 45), (8, 45), (14, 120), (20, 120)]
Q.append(mc(1,
    r'一些固態物質以穩定的速率加熱，它的溫度–時間線圖如下。該物質的熔點是多少？',
    r'Some solid substance is heated at a steady rate. Its temperature–time graph is shown. What is the melting point of the substance?',
    '45 °C', ['120 °C', '−10 °C', '75 °C'],
    r'第一段平線（溫度不變）代表熔解，熔點 = 45 °C。@1：120 °C 是沸點；@2：−10 °C 是開始時的溫度；@3：75 °C 是兩條平線的溫度差。',
    r'The first flat part (constant temperature) is melting, so the melting point is 45 °C. @1: 120 °C is the boiling point; @2: −10 °C is the initial temperature; @3: 75 °C is the difference between the two flat parts.',
    **figs(sk, pts, 21, -10, 130, yt=[(45, None), (120, None)])))

pts = [(0, 92), (3, 63), (10, 63), (15, 30)]
Q.append(mc(1,
    r'一些液態物質 X 放在空氣中冷卻，它的溫度–時間線圖如下。在溫度保持在 63 °C 期間，X 處於甚麼物態？',
    r'Some liquid substance X cools in air. Its temperature–time graph is shown. While the temperature stays at 63 °C, what state is X in?',
    ('固態和液態並存', 'solid and liquid together'), [('只有液態', 'liquid only'), ('只有固態', 'solid only'), ('液態和氣態並存', 'liquid and gas together')],
    r'冷卻曲線的平線代表凝固：部分 X 已變成固態，其餘仍是液態。@1：平線之前才只是液態；@2：平線之後才全部是固態；@3：這是凝固而不是沸騰。',
    r'The flat part of a cooling curve is freezing: part of X has solidified and the rest is still liquid. @1: liquid only before the flat part; @2: solid only after it; @3: this is freezing, not boiling.',
    **figs(sk, pts, 16, 0, 100, yt=[(63, None)])))

pts = [(0, 150), (3, 100), (9, 100), (13, 40), (18, 40), (21, 20)]
Q.append(mc(1,
    r'某物質起初是 150 °C 的氣體，把它冷卻至 20 °C，溫度–時間線圖如下。在哪一段，物質正在凝結？',
    r'A substance is initially a gas at 150 °C and is cooled to 20 °C. Its temperature–time graph is shown. In which part is the substance condensing?',
    'QR', ['PQ', 'RS', 'ST'],
    r'冷卻時第一段平線（100 °C）是氣態變成液態，即凝結。@1：PQ 是氣體降溫；@2：RS 是液體降溫；@3：ST（40 °C）是凝固。',
    r'On cooling, the first flat part (100 °C) is gas turning to liquid: condensation. @1: PQ is the gas cooling; @2: RS is the liquid cooling; @3: ST (40 °C) is freezing.',
    **figs(sk, pts, 22, 0, 160, yt=[(100, None), (40, None)], lets=L6(pts, 'PQRSTU', ['above right', 'below left', 'above right', 'below left', 'above right', 'above right']))))

good = [(0, -15), (2, 0), (6, 0), (10, 40)]
bad = [[(0, 0), (4, 0), (10, 40)], [(0, -15), (2, 10), (6, 10), (10, 40)], [(0, -15), (10, 40)]]
Q.append(mcp(1,
    r'把一塊 −15 °C 的冰以穩定的速率加熱，直至全部變成 40 °C 的水。下列哪一幅略圖最能表示冰（和水）的溫度 $\theta$ 隨時間 $t$ 的變化？',
    r'A block of ice at −15 °C is heated at a steady rate until it all becomes water at 40 °C. Which sketch best shows how the temperature $\theta$ of the ice (and water) varies with time $t$?',
    good, bad,
    r'冰先由 −15 °C 升至 0 °C，在 0 °C 熔解時溫度不變（平線），全部熔解後水溫才再上升：@0。#1：沒有由 −15 °C 開始；#2：平線不在 0 °C；#3：沒有熔解的平線。',
    r'The ice first warms from −15 °C to 0 °C, stays at 0 °C while melting (flat part), and the water warms only after all the ice has melted: @0. #1 does not start at −15 °C; #2 has the flat part not at 0 °C; #3 has no flat part for melting.',
    10, -20, 50, yt=[0]))

Q.append(mc(1,
    r'萘的熔點是 80 °C，沸點是 218 °C。把一些萘由室溫加熱至 250 °C，它的加熱曲線有兩段平線。在兩段平線之間（例如 150 °C 時），萘處於甚麼物態？',
    r'Naphthalene has a melting point of 80 °C and a boiling point of 218 °C. Some naphthalene is heated from room temperature to 250 °C, and its heating curve has two flat parts. Between the two flat parts (e.g. at 150 °C), what state is the naphthalene in?',
    ('液態', 'liquid'), [('固態', 'solid'), ('氣態', 'gas'), ('固態和液態並存', 'solid and liquid together')],
    r'第一段平線（80 °C）熔解完成後，萘全部是液態，直至 218 °C 才開始沸騰。所以 150 °C 時是液態。',
    r'After the first flat part (80 °C) the naphthalene is all liquid, and it does not start boiling until 218 °C. So at 150 °C it is liquid.'))

Q.append(mc(1,
    r'在一條加熱曲線中，計算物質在熔點熔解（溫度不變）那一段所吸收的能量，應使用下列哪一條式子？（$m$：質量；$c_s$：固態的比熱容量；$l_f$：熔解比潛熱；$l_v$：汽化比潛熱）',
    r'For a heating curve, which equation should be used to find the energy absorbed in the part where the substance is melting at its melting point (constant temperature)? ($m$: mass; $c_s$: specific heat capacity of the solid; $l_f$: specific latent heat of fusion; $l_v$: specific latent heat of vaporization)',
    r'$Q=ml_f$', [r'$Q=mc_s\Delta T$', r'$Q=ml_v$', r'$Q=mc_s\Delta T+ml_f$'],
    r'熔解時溫度不變（$\Delta T=0$），所吸收的能量只用來改變物態：$Q=ml_f$。@1：溫度上升的部分才用 $mc\Delta T$；@2：$l_v$ 用於沸騰；@3：平線期間溫度沒有改變，不應加入 $mc\Delta T$。',
    r'While melting the temperature is constant ($\Delta T=0$), so the energy only changes the state: $Q=ml_f$. @1: $mc\Delta T$ is for the parts where the temperature rises; @2: $l_v$ is for boiling; @3: there is no temperature change in the flat part, so $mc\Delta T$ should not be added.'))

pts = [(0, 20), (10, 60), (40, 60), (60, 100)]
Q.append(mc(1,
    r'某固體物質吸收能量時，它的溫度 $\theta$ 與所吸收的能量 $E$ 的關係如下圖所示。物質吸收了 30 kJ 能量時，處於甚麼物態？',
    r'The graph shows how the temperature $\theta$ of a solid substance varies with the energy $E$ it absorbs. What state is the substance in after absorbing 30 kJ of energy?',
    ('固態和液態並存', 'solid and liquid together'), [('只有固態', 'solid only'), ('只有液態', 'liquid only'), ('液態和氣態並存', 'liquid and gas together')],
    r'由圖，$E$ 由 10 kJ 至 40 kJ 時溫度保持在 60 °C，物質正在熔解。30 kJ 在這段之內，所以固態和液態並存。@1：10 kJ 之前；@2：40 kJ 之後；@3：圖中沒有沸騰。',
    r'From the graph, the temperature stays at 60 °C from 10 kJ to 40 kJ: the substance is melting. 30 kJ is within this part, so solid and liquid are together. @1: before 10 kJ; @2: after 40 kJ; @3: there is no boiling in the graph.',
    **figs(gr, pts, 70, 10, 0, 120, 20, u=0.6, minor=5, xlab=None, ylab=None) if False else
    {'fig_zh': gr('zh', pts, 70, 10, 0, 120, 20, u=0.6, xlab=QL['zh']), 'fig_en': gr('en', pts, 70, 10, 0, 120, 20, u=0.6, xlab=QL['en'])}))

Q.append(mc(1,
    r'把一支盛着液態蠟的試管放在空氣中冷卻。在數分鐘內，溫度計的讀數一直保持在 54 °C。在這段時間內，下列哪一項正確？',
    r'A test tube of liquid wax is left to cool in air. For several minutes the thermometer reading stays at 54 °C. Which of the following is correct during this time?',
    ('蠟正在凝固，並向周圍放出能量', 'the wax is freezing and gives out energy to the surroundings'),
    [('蠟正在凝固，並從周圍吸收能量', 'the wax is freezing and absorbs energy from the surroundings'),
     ('蠟沒有放出能量，因為溫度不變', 'the wax gives out no energy because its temperature is constant'),
     ('蠟正在熔解', 'the wax is melting')],
    r'冷卻曲線的平線代表凝固；凝固時分子勢能減少，蠟向較冷的空氣放出能量，放出的能量正好補償散失，所以溫度不變。@1：方向相反；@2：溫度不變不代表沒有能量轉移；@3：冷卻時是凝固而不是熔解。',
    r'The flat part of a cooling curve is freezing; the molecular PE decreases and the wax gives out energy to the cooler air, which balances the loss so the temperature stays constant. @1: wrong direction; @2: a constant temperature does not mean no energy transfer; @3: on cooling it freezes, not melts.',
    **figs(tube_fig, bath=False)))

pts = [(0, 10), (3, 50), (11, 50), (16, 90)]
Q.append(mc(1,
    r'一些固體以穩定的速率加熱，溫度–時間線圖如下，圖中標示了 P、Q、R 和 S 四點。物質在哪一點剛好全部熔解？',
    r'Some solid is heated at a steady rate. Its temperature–time graph is shown with four points P, Q, R and S marked. At which point has the substance just completely melted?',
    'R', ['P', 'Q', 'S'],
    r'平線由 P 開始（開始熔解），至 R 結束（剛好全部熔解），之後液體才升溫。@1：P 是剛開始熔解；@2：Q 時仍在熔解；@3：S 時已是液體在升溫。',
    r'The flat part starts at P (melting begins) and ends at R (just completely melted); after that the liquid warms up. @1: P is when melting begins; @2: at Q it is still melting; @3: at S the liquid is already warming up.',
    **figs(sk, pts, 17, 0, 100, yt=[(50, None)], lets=[(3, 50, 'P', 'above'), (7, 50, 'Q', 'above'), (11, 50, 'R', 'above left'), (14, 50 + 40 * 3 / 5, 'S', 'above left')], dots=True)))

# ---- MC 中 ----
pts = [(0, -20), (2, 40), (8, 40), (16, 80)]
Q.append(mc(2,
    r'一些固體以一個功率恆定的電熱器加熱，溫度–時間線圖如下。固態部分的線比液態部分的斜。下列哪一項是正確的解釋？（假設沒有能量損失）',
    r'Some solid is heated by a heater of constant power. Its temperature–time graph is shown. The solid part of the graph is steeper than the liquid part. Which of the following is the correct explanation? (Assume no energy loss.)',
    ('物質在固態時的比熱容量較小', 'the specific heat capacity of the substance is smaller in the solid state'),
    [('物質在固態時的比熱容量較大', 'the specific heat capacity of the substance is larger in the solid state'),
     ('物質的熔解比潛熱很大', 'the specific latent heat of fusion of the substance is large'),
     ('物質熔解後質量增加了', 'the mass of the substance increases after melting')],
    r'$P=mc\dfrac{\Delta T}{t}$，所以斜率 $\dfrac{\Delta T}{t}=\dfrac{P}{mc}$。功率和質量不變，斜率較大即 $c$ 較小。@1：比熱容量較大，斜率會較小；@2：$l_f$ 只影響平線長短；@3：質量不變。',
    r'$P=mc\dfrac{\Delta T}{t}$, so the slope $\dfrac{\Delta T}{t}=\dfrac{P}{mc}$. With the same power and mass, a steeper slope means a smaller $c$. @1: a larger $c$ gives a smaller slope; @2: $l_f$ only affects the length of the flat part; @3: the mass does not change.',
    **figs(sk, pts, 17, -20, 100, yt=[(40, None)])))

pts = [(0, 20), (1, 50), (4, 50), (8, 130), (18, 130), (19, 150)]
Q.append(mc(2,
    r'以一個功率恆定的電熱器加熱一些固體，溫度–時間線圖如下。假設沒有能量損失。該物質的汽化比潛熱是其熔解比潛熱的多少倍？',
    r'Some solid is heated by a heater of constant power. Its temperature–time graph is shown. Assume no energy loss. How many times its specific latent heat of fusion is its specific latent heat of vaporization?',
    sf(10 / 3, 3), [sf(3 / 10, 2), sf(18 / 4, 2), sf(10 / 4, 2)],
    r'熔解歷時 $4-1=3$ min，沸騰歷時 $18-8=10$ min。$Pt=ml$，$P$ 和 $m$ 相同，所以 $\dfrac{l_v}{l_f}=\dfrac{10}{3}=%s$。@1：比例倒轉；@2：用了平線結束的時間 18 min 和 4 min；@3：誤把熔解時間讀成 4 min。' % sf(10 / 3, 3),
    r'Melting lasts $4-1=3$ min and boiling lasts $18-8=10$ min. $Pt=ml$ with the same $P$ and $m$, so $\dfrac{l_v}{l_f}=\dfrac{10}{3}=%s$. @1: ratio inverted; @2: the end times 18 min and 4 min used; @3: melting time misread as 4 min.' % sf(10 / 3, 3),
    **figs(gr, pts, 20, 2, 0, 160, 20, u=0.6)))

pts = [(0, -20), (3, 10), (5, 10), (17, 70)]
Q.append(mc(2,
    r'一個功率恆定的電熱器加熱某固體，溫度–時間線圖如下。假設沒有能量損失。物質在液態時的比熱容量是其在固態時的多少倍？',
    r'A solid is heated by a heater of constant power. Its temperature–time graph is shown. Assume no energy loss. How many times its specific heat capacity in the solid state is its specific heat capacity in the liquid state?',
    '2.0', ['0.50', '4.0', '1.0'],
    r'固態：3 min 內升 30 °C，即 10 °C min$^{-1}$；液態：12 min 內升 60 °C，即 5 °C min$^{-1}$。$c=\dfrac{P}{m}\cdot\dfrac{t}{\Delta T}$，所以 $\dfrac{c_l}{c_s}=\dfrac{10}{5}=2.0$。@1：比例倒轉；@2：只比較了時間 12 min 和 3 min；@3：誤以為斜率與比熱容量無關。',
    r'Solid: 30 °C rise in 3 min, i.e. 10 °C min$^{-1}$; liquid: 60 °C rise in 12 min, i.e. 5 °C min$^{-1}$. $c=\dfrac{P}{m}\cdot\dfrac{t}{\Delta T}$, so $\dfrac{c_l}{c_s}=\dfrac{10}{5}=2.0$. @1: ratio inverted; @2: only the times 12 min and 3 min compared; @3: slope wrongly taken as unrelated to $c$.',
    **figs(gr, pts, 18, 2, -20, 80, 20, u=0.6)))

pP = [(0, 20), (2, 70), (4, 70), (6, 100)]
pQ = [(0, 20), (2, 40), (7, 40), (11, 100)]
Q.append(mcs(2,
    r'質量相同的固體 P 和 Q 用兩個相同的電熱器加熱，它們的溫度–時間線圖如下（實線為 P，虛線為 Q）。假設沒有能量損失。下列哪些敘述正確？\\(1) P 的熔點比 Q 的高。\\(2) Q 的熔解比潛熱比 P 的大。\\(3) P 在固態時的比熱容量比 Q 的大。',
    r'Solids P and Q of the same mass are heated by two identical heaters. Their temperature–time graphs are shown (solid line: P; dashed line: Q). Assume no energy loss. Which of the following statements are correct?\\(1) P has a higher melting point than Q.\\(2) Q has a larger specific latent heat of fusion than P.\\(3) P has a larger specific heat capacity in the solid state than Q.',
    '12', ['1', '2', '123'],
    r'(1) P 的平線在 70 °C，Q 的在 40 °C。(2) Q 的平線較長（5 min 對 2 min），$l_f\propto t$，所以 Q 的 $l_f$ 較大。(3) 錯：P 的固態部分較斜（2 min 升 50 °C 對 20 °C），$c\propto\dfrac{t}{\Delta T}$，P 的 $c$ 較小。',
    r'(1) P is flat at 70 °C and Q at 40 °C. (2) Q has the longer flat part (5 min vs 2 min); $l_f\propto t$, so Q has the larger $l_f$. (3) Wrong: P\'s solid part is steeper (50 °C vs 20 °C in 2 min); $c\propto\dfrac{t}{\Delta T}$, so P has the smaller $c$.'.replace("\\'", "'"),
    **figs(sk, pP, 12, 0, 110, extra=[(pQ, 'thick,dashed')], yt=[(70, None), (40, 2)], lets=[(5, 85, 'P', 'above left'), (9.5, 77, 'Q', 'below right')])))

Q.append(mc(2,
    r'用同一個電熱器加熱某固體，得到一條加熱曲線。若改用同一種固體但質量為原來的兩倍，其他條件不變，新的加熱曲線與原來的比較，熔解的那一段平線有何改變？',
    r'A solid is heated by a heater and a heating curve is obtained. If twice the mass of the same solid is used with everything else unchanged, how does the flat part for melting on the new curve compare with the original?',
    ('平線在同一溫度，長度為原來的兩倍', 'at the same temperature and twice as long'),
    [('平線在較高的溫度，長度不變', 'at a higher temperature and of the same length'),
     ('平線在同一溫度，長度為原來的一半', 'at the same temperature and half as long'),
     ('平線在同一溫度，長度不變', 'at the same temperature and of the same length')],
    r'熔點只取決於物質種類，所以平線溫度不變。$Pt=ml_f$，$m$ 加倍，所需時間加倍。@1：質量不影響熔點；@2：比例倒轉；@3：忽略了質量對所需能量的影響。',
    r'The melting point depends only on the substance, so the flat part is at the same temperature. $Pt=ml_f$: doubling $m$ doubles the time. @1: mass does not change the melting point; @2: ratio inverted; @3: the effect of mass on the energy needed is ignored.'))

Q.append(mc(2,
    r'用一個電熱器加熱一些固體，得到一條加熱曲線。若改用功率為原來兩倍的電熱器加熱同一份固體，下列哪一項正確描述新的加熱曲線？（假設沒有能量損失）',
    r'Some solid is heated by a heater and a heating curve is obtained. If a heater of twice the power is used to heat the same solid, which of the following correctly describes the new heating curve? (Assume no energy loss.)',
    ('升溫部分較斜；熔解的平線在同一溫度，長度為原來的一半', 'the warming parts are steeper; the melting flat part is at the same temperature and half as long'),
    [('升溫部分較斜；熔解的平線在較高溫度，長度不變', 'the warming parts are steeper; the melting flat part is at a higher temperature and of the same length'),
     ('升溫部分的斜度不變；熔解的平線長度為原來的一半', 'the slopes of the warming parts are unchanged; the melting flat part is half as long'),
     ('升溫部分較平；熔解的平線長度為原來的兩倍', 'the warming parts are less steep; the melting flat part is twice as long')],
    r'功率加倍，同樣的能量只需一半時間：升溫斜率 $\dfrac{\Delta T}{t}=\dfrac{P}{mc}$ 加倍，平線 $t=\dfrac{ml_f}{P}$ 減半；熔點不變。@1：熔點不受功率影響；@2：斜率也會加倍；@3：方向相反。',
    r'Doubling the power halves the time for the same energy: slope $\dfrac{\Delta T}{t}=\dfrac{P}{mc}$ doubles, and the flat part $t=\dfrac{ml_f}{P}$ halves; the melting point is unchanged. @1: the power does not change the melting point; @2: the slopes also double; @3: the reverse.'))

Q.append(mc(2,
    r'一支盛着液態硬脂酸的試管放在空氣中冷卻。在凝固期間，硬脂酸一直向周圍散失能量，溫度卻保持不變。下列哪一項是正確的解釋？',
    r'A test tube of liquid stearic acid cools in air. During freezing, the stearic acid keeps losing energy to the surroundings but its temperature stays constant. Which of the following is the correct explanation?',
    ('分子勢能減少所放出的能量補償了散失的能量', 'the energy released as the molecular PE decreases makes up for the energy lost'),
    [('分子動能減少所放出的能量補償了散失的能量', 'the energy released as the molecular KE decreases makes up for the energy lost'),
     ('硬脂酸在凝固時沒有散失能量', 'the stearic acid loses no energy while freezing'),
     ('周圍的空氣把能量傳回給硬脂酸', 'the surrounding air gives the energy back to the stearic acid')],
    r'凝固時分子互相靠近並排列成規則的形式，分子勢能減少，放出的能量正好補償散失，平均動能不變，所以溫度不變。@1：若動能減少，溫度便會下降；@2：題目已說明一直散失能量；@3：空氣比硬脂酸冷，能量不會由空氣傳給它。',
    r'On freezing the molecules come closer into a regular pattern and their PE decreases; the energy released balances the loss, so the average KE and hence the temperature stay constant. @1: if KE decreased the temperature would fall; @2: the question says energy is being lost; @3: the air is cooler, so energy does not flow from it to the acid.'))

pts = [(0, 10), (20, 50), (60, 50), (80, 90)]
lf = (60 - 20) * 1e3 / 0.50
Q.append(mc(2,
    r'0.50 kg 的某固體吸收能量時，它的溫度 $\theta$ 與所吸收的能量 $E$ 的關係如下圖所示。該物質的熔解比潛熱是多少？',
    r'The graph shows how the temperature $\theta$ of 0.50 kg of a solid varies with the energy $E$ it absorbs. What is the specific latent heat of fusion of the substance?',
    r'$%s$ J kg$^{-1}$' % sci(lf, 2), [r'$%s$ J kg$^{-1}$' % sci(40e3 * 0.5, 2), r'$%s$ J kg$^{-1}$' % sci(60e3 / 0.5, 2), r'$%s$ J kg$^{-1}$' % sci(20e3 / 0.5, 2)],
    r'熔解（平線）由 20 kJ 至 60 kJ，吸收 40 kJ：$l_f=\dfrac{40\times10^3}{0.50}=%s$ J kg$^{-1}$。@1：把能量乘以質量；@2：用了平線結束時的 60 kJ；@3：用了平線開始時的 20 kJ。' % sci(lf, 2),
    r'Melting (flat part) is from 20 kJ to 60 kJ, i.e. 40 kJ: $l_f=\dfrac{40\times10^3}{0.50}=%s$ J kg$^{-1}$. @1: energy multiplied by mass; @2: the end value 60 kJ used; @3: the start value 20 kJ used.' % sci(lf, 2),
    fig_zh=gr('zh', pts, 90, 10, 0, 100, 20, u=0.6, xlab=QL['zh']), fig_en=gr('en', pts, 90, 10, 0, 100, 20, u=0.6, xlab=QL['en'])))

pts = [(0, 15), (8, 90), (16, 90)]
Q.append(mc(2,
    r'一名登山者在高山上用爐把一鍋水加熱，水溫隨時間的變化如下圖。水溫升至 90 °C 後保持不變，而水正在冒大量氣泡。下列哪一項最能解釋這個現象？',
    r'A climber heats a pot of water on a stove high up on a mountain. The graph shows how the water temperature varies with time. After reaching 90 °C the temperature stays constant while the water bubbles vigorously. Which of the following best explains this?',
    ('高山上氣壓較低，水在 90 °C 已經沸騰', 'the air pressure is lower on the mountain, so the water boils at 90 °C'),
    [('水在 90 °C 開始熔解', 'the water starts to melt at 90 °C'),
     ('爐在 90 °C 時停止供應能量', 'the stove stops supplying energy at 90 °C'),
     ('水的比熱容量在 90 °C 時變為無限大，所以不再升溫', 'the specific heat capacity of water becomes infinite at 90 °C so it stops warming')],
    r'水正在沸騰（冒大量氣泡），平線代表沸點。氣壓較低時沸點較低，所以在 90 °C 沸騰；供應的能量用來把水變成蒸氣。@1：熔解是固態變液態；@2：爐仍在加熱；@3：不是比熱容量的問題，而是物態改變。',
    r'The water is boiling (vigorous bubbling), so the flat part shows the boiling point. At lower pressure the boiling point is lower, so it boils at 90 °C; the energy supplied turns water into steam. @1: melting is solid to liquid; @2: the stove is still heating; @3: this is a change of state, not a matter of specific heat capacity.',
    **figs(sk, pts, 18, 0, 100, yt=[(90, None)])))

pts = [(0, 80), (4, 80), (9, 140)]
Q.append(mc(2,
    r'以穩定的速率加熱試管內的萘，記錄得的溫度–時間線圖如下，線圖一開始便是一段在 80 °C 的平線。下列哪一項最能描述萘在 $t=0$ 時的狀態？',
    r'Naphthalene in a test tube is heated at a steady rate. The recorded temperature–time graph, shown below, begins with a flat part at 80 °C. Which of the following best describes the naphthalene at $t=0$?',
    ('處於熔點（80 °C），固態（可能已有少量液態）', 'at its melting point (80 °C), solid (possibly with a little liquid)'),
    [('處於 80 °C 的液態', 'liquid at 80 °C'),
     ('低於熔點的固態', 'solid below its melting point'),
     ('正在沸騰', 'boiling')],
    r'平線由 $t=0$ 開始，表示萘一開始已在熔點並正在熔解，之後溫度才上升（液態升溫）。@1：若全是液態，溫度會即時上升；@2：若低於熔點，線圖應先上升；@3：沸騰之後是氣態，不會再有液態升溫的一段。',
    r'The flat part starts at $t=0$, so the naphthalene is already at its melting point and melting; afterwards the liquid warms up. @1: if it were all liquid the temperature would rise at once; @2: if below the melting point the graph would rise first; @3: after boiling it would be gas.',
    **figs(sk, pts, 10, 0, 150, yt=[(80, None)])))

pts = [(0, 10), (2, 40), (6, 40), (10, 90)]
Q.append(mcs(2,
    r'一些固體以穩定的速率加熱，溫度–時間線圖如下。下列哪些敘述正確？\\(1) 在 AB 段，物質的內能增加。\\(2) 在 BC 段，物質的內能保持不變。\\(3) 在 CD 段，分子的平均動能增加。',
    r'Some solid is heated at a steady rate. Its temperature–time graph is shown. Which of the following statements are correct?\\(1) In AB, the internal energy of the substance increases.\\(2) In BC, the internal energy of the substance stays constant.\\(3) In CD, the average KE of the molecules increases.',
    '13', ['1', '12', '23'],
    r'物質在每一段都吸收能量，所以內能一直增加。(1) 對。(2) 錯：BC 段溫度不變，但分子勢能增加，內能增加。(3) 對：溫度上升，平均動能增加。',
    r'The substance absorbs energy in every part, so its internal energy keeps increasing. (1) Correct. (2) Wrong: in BC the temperature is constant but the PE increases, so the internal energy increases. (3) Correct: the temperature rises, so the average KE increases.',
    **figs(sk, pts, 11, 0, 100, yt=[(40, None)], lets=L6(pts, 'ABCD'))))

pts = [(0, 150), (2, 120), (7, 120), (11, 40), (16, 40), (19, 25)]
Q.append(mcs(2,
    r'某氣態物質由 150 °C 開始冷卻，溫度–時間線圖如下。下列哪些敘述正確？\\(1) 物質在 80 °C 時是液態。\\(2) 物質在 120 °C 時凝結。\\(3) 在兩段平線期間，物質沒有放出能量。',
    r'A gaseous substance cools from 150 °C. Its temperature–time graph is shown. Which of the following statements are correct?\\(1) The substance is liquid at 80 °C.\\(2) The substance condenses at 120 °C.\\(3) The substance gives out no energy during the two flat parts.',
    '12', ['1', '2', '123'],
    r'(1) 80 °C 在 120 °C（凝結）和 40 °C（凝固）之間，是液態。(2) 第一段平線是凝結。(3) 錯：平線期間物質一直放出能量（分子勢能減少），只是溫度不變。',
    r'(1) 80 °C lies between 120 °C (condensation) and 40 °C (freezing), so it is liquid. (2) The first flat part is condensation. (3) Wrong: during the flat parts the substance keeps giving out energy (molecular PE decreases); only the temperature is constant.',
    **figs(sk, pts, 20, 0, 160, yt=[(120, None), (40, None)])))

pts = [(0, 20), (2, 60), (6, 60), (8, 100)]
cs = 50 * 120 / (0.20 * 40)
Q.append(mc(2,
    r'0.20 kg 的某固體以一個 50 W 的電熱器加熱，溫度–時間線圖如下。假設沒有能量損失。該物質在固態時的比熱容量是多少？',
    r'0.20 kg of a solid is heated by a 50 W heater. Its temperature–time graph is shown. Assume no energy loss. What is the specific heat capacity of the substance in the solid state?',
    '%s J kg$^{-1}$ °C$^{-1}$' % g(cs), ['%s J kg$^{-1}$ °C$^{-1}$' % sf(50 * 2 / (0.2 * 40), 3), '%s J kg$^{-1}$ °C$^{-1}$' % g(50 * 120 / (0.2 * 60)), '%s J kg$^{-1}$ °C$^{-1}$' % g(50 * 120 / 40)],
    r'固態：2 min 內由 20 °C 升至 60 °C。$c=\dfrac{Pt}{m\Delta T}=\dfrac{50\times120}{0.20\times40}=%s$ J kg$^{-1}$ °C$^{-1}$。@1：時間用了 min；@2：$\Delta T$ 誤用 60 °C；@3：漏了質量。' % g(cs),
    r'Solid: from 20 °C to 60 °C in 2 min. $c=\dfrac{Pt}{m\Delta T}=\dfrac{50\times120}{0.20\times40}=%s$ J kg$^{-1}$ °C$^{-1}$. @1: time in min; @2: 60 °C used as $\Delta T$; @3: mass omitted.' % g(cs),
    **figs(gr, pts, 10, 1, 0, 120, 20, u=0.6, minor=5)))

t1 = 1.5
t2 = t1 * LF / (CI * 18)
Q.append(mc(2,
    r'把一塊 −18 °C 的冰從冷凍格取出，以一個功率恆定的電熱器加熱。由加熱曲線得知，冰由 −18 °C 升至 0 °C 用了 1.5 min。假設沒有能量損失，冰在 0 °C 熔解的平線大約歷時多久？' + '\\\\' + GIVEN_ZH,
    r'A block of ice at −18 °C is taken from a freezer and heated by a heater of constant power. From the heating curve, the ice takes 1.5 min to warm from −18 °C to 0 °C. Assuming no energy loss, roughly how long does the flat part for melting at 0 °C last?' + '\\\\' + GIVEN_EN,
    '%s min' % sf(t2, 2), ['%s min' % sf(t1 * LF / (CW * 18), 2), '%s min' % sf(t1 * CI * 18 / LF, 2), '%s min' % sf(t1 * LF / CI, 2)],
    r'$P=\dfrac{mc_i(18)}{1.5}=\dfrac{ml_f}{t}$，所以 $t=1.5\times\dfrac{3.34\times10^5}{2100\times18}=%s$ min。@1：誤用水的比熱容量；@2：比例倒轉；@3：漏了溫度變化 18 °C。' % sf(t2, 3),
    r'$P=\dfrac{mc_i(18)}{1.5}=\dfrac{ml_f}{t}$, so $t=1.5\times\dfrac{3.34\times10^5}{2100\times18}=%s$ min. @1: specific heat capacity of water used; @2: ratio inverted; @3: the 18 °C temperature change omitted.' % sf(t2, 3)))

pts = [(0, 20), (2, 52), (4, 74), (6, 88), (8, 96), (10, 100), (16, 100)]
Q.append(mc(2,
    r'一名學生用電熱器把燒杯內的水由 20 °C 加熱至沸騰，溫度–時間線圖如下。接近 100 °C 時，線愈來愈平，並不是直線。下列哪一項最能解釋這一點？',
    r'A student heats water in a beaker from 20 °C to boiling with a heater. The temperature–time graph is shown. Near 100 °C the graph becomes less and less steep instead of being a straight line. Which of the following best explains this?',
    ('水溫愈高，散失到周圍的能量的速率愈大', 'the higher the water temperature, the faster energy is lost to the surroundings'),
    [('水的比熱容量隨溫度上升而大幅減少', 'the specific heat capacity of water decreases greatly as the temperature rises'),
     ('水在 60 °C 已開始沸騰', 'the water starts boiling at 60 °C'),
     ('電熱器的功率隨時間增加', 'the power of the heater increases with time')],
    r'水溫與室溫相差愈大，散失能量的速率愈大，用來令水升溫的能量愈少，所以斜率愈來愈小。@1：比熱容量大小變化很小，且若減少線應更斜；@2：沸騰時溫度應保持不變；@3：功率增加會令線更斜。',
    r'The larger the temperature difference from the room, the faster energy is lost, so less energy goes into warming the water and the slope decreases. @1: $c$ changes very little, and a smaller $c$ would make it steeper; @2: during boiling the temperature would be constant; @3: more power would make it steeper.',
    **figs(sk, pts, 17, 0, 110, yt=[(100, None)])))

pts = [(0, 95), (3, 68), (11, 68), (16, 35)]
Q.append(mc(2,
    r'一些液態物質冷卻時的溫度–時間線圖如下，圖中標示了 P、Q、R 和 S 四點。物質在哪一點開始出現固態？',
    r'The temperature–time graph of a liquid substance as it cools is shown, with four points P, Q, R and S marked. At which point does the solid first appear?',
    'Q', ['P', 'R', 'S'],
    r'平線（凝固）由 Q 開始，所以在 Q 開始出現固態，至 R 全部凝固。@1：P 時仍是液體在降溫；@2：R 時剛好全部凝固；@3：S 時是固體在降溫。',
    r'The flat part (freezing) starts at Q, so solid first appears at Q; it is all solid at R. @1: at P the liquid is still cooling; @2: at R it has just completely frozen; @3: at S the solid is cooling.',
    **figs(sk, pts, 17, 0, 110, yt=[(68, None)], lets=[(1.5, 95 - 27 / 2, 'P', 'above right'), (3, 68, 'Q', 'above'), (11, 68, 'R', 'above'), (13.5, 68 - 33 / 2, 'S', 'above right')], dots=True)))

# ---- MC 難 ----
pts = [(0, 25), (3, 52), (8, 52), (10, 72), (12, 83), (14, 88), (17, 90), (22, 90)]
Q.append(mcs(3,
    r'把一支盛着固態蠟的試管放入 90 °C 的熱水浴中，溫度–時間線圖如下。下列哪些敘述正確？\\(1) 蠟的熔點是 52 °C。\\(2) 蠟在 90 °C 沸騰。\\(3) 最後蠟是液態，溫度與熱水浴相同。',
    r'A test tube of solid wax is placed in a hot-water bath at 90 °C. The temperature–time graph is shown. Which of the following statements are correct?\\(1) The melting point of the wax is 52 °C.\\(2) The wax boils at 90 °C.\\(3) Finally the wax is liquid at the same temperature as the water bath.',
    '13', ['1', '12', '123'],
    r'(1) 52 °C 的平線是熔解。(2) 錯：最後溫度逐漸接近並保持在 90 °C，是因為蠟已達至熱水浴的溫度（熱平衡），不再吸收能量，而不是沸騰；線在接近 90 °C 時逐漸變平，沒有突然轉為平線。(3) 對。',
    r'(1) The flat part at 52 °C is melting. (2) Wrong: the temperature finally levels off at 90 °C because the wax has reached the bath temperature (thermal equilibrium) and stops gaining energy, not because it boils; the graph flattens gradually rather than sharply. (3) Correct.',
    **figs(sk, pts, 23, 0, 100, yt=[(52, None), (90, None)])))

pts = [(0, 10), (2, 40), (8, 40), (12, 80)]
Pw = 0.10 * 2000 * 40 / 240
lf = Pw * 360 / 0.10
Q.append(mc(3,
    r'0.10 kg 的某固體以一個功率恆定的電熱器加熱，溫度–時間線圖如下。該物質在液態時的比熱容量為 2000 J kg$^{-1}$ °C$^{-1}$。假設沒有能量損失，該物質的熔解比潛熱是多少？',
    r'0.10 kg of a solid is heated by a heater of constant power. Its temperature–time graph is shown. The specific heat capacity of the substance in the liquid state is 2000 J kg$^{-1}$ °C$^{-1}$. Assuming no energy loss, what is the specific latent heat of fusion of the substance?',
    r'$%s$ J kg$^{-1}$' % sci(lf, 2), [r'$%s$ J kg$^{-1}$' % sci(Pw * 6 / 0.1, 2), r'$%s$ J kg$^{-1}$' % sci(0.1 * 2000 * 40 / 4 * 360 / 0.1, 2), r'$%s$ J kg$^{-1}$' % sci(Pw * 360, 2)],
    r'液態：4 min 內升 40 °C，$P=\dfrac{0.10\times2000\times40}{240}=%s$ W。熔解歷時 6 min：$l_f=\dfrac{Pt}{m}=\dfrac{%s\times360}{0.10}=%s$ J kg$^{-1}$。@1：熔解時間用了 min；@2：求功率時時間用了 min；@3：漏了除以質量。' % (sf(Pw, 3), sf(Pw, 3), sci(lf, 2)),
    r'Liquid: 40 °C rise in 4 min, $P=\dfrac{0.10\times2000\times40}{240}=%s$ W. Melting lasts 6 min: $l_f=\dfrac{Pt}{m}=\dfrac{%s\times360}{0.10}=%s$ J kg$^{-1}$. @1: melting time in min; @2: time in min when finding the power; @3: not divided by the mass.' % (sf(Pw, 3), sf(Pw, 3), sci(lf, 2)),
    **figs(gr, pts, 14, 2, 0, 100, 20, u=0.6)))

pX = [(0, 20), (2, 60), (6, 60), (8, 100)]
pY = [(0, 20), (2, 40), (10, 40), (16, 100)]
Q.append(mcs(3,
    r'質量相同的固體 X 和 Y 用兩個相同的電熱器加熱，溫度–時間線圖如下（實線為 X，虛線為 Y）。假設沒有能量損失。下列哪些敘述正確？\\(1) Y 的熔解比潛熱是 X 的兩倍。\\(2) X 在固態時的比熱容量比 Y 在固態時的大。\\(3) X 在固態和液態時的比熱容量相同。',
    r'Solids X and Y of the same mass are heated by two identical heaters. Their temperature–time graphs are shown (solid line: X; dashed line: Y). Assume no energy loss. Which of the following statements are correct?\\(1) The specific latent heat of fusion of Y is twice that of X.\\(2) The specific heat capacity of solid X is larger than that of solid Y.\\(3) X has the same specific heat capacity in the solid and liquid states.',
    '13', ['1', '12', '23'],
    r'(1) X 熔解 4 min，Y 熔解 8 min，$l\propto t$，對。(2) 錯：固態 X 每分鐘升 20 °C，Y 每分鐘升 10 °C，$c\propto\dfrac{t}{\Delta T}$，X 的 $c$ 是 Y 的一半。(3) 對：X 在固態和液態都是每分鐘升 20 °C。',
    r'(1) X melts in 4 min and Y in 8 min; $l\propto t$, correct. (2) Wrong: solid X rises 20 °C per min and Y 10 °C per min; $c\propto\dfrac{t}{\Delta T}$, so $c$ of X is half that of Y. (3) Correct: X rises 20 °C per min in both states.',
    fig_zh=gr('zh', pX, 18, 2, 0, 120, 20, u=0.6, extra=[(pY, 'very thick,dashed')], lets=[(7.2, 90, 'X', 'left'), (13.4, 70, 'Y', 'right')]),
    fig_en=gr('en', pX, 18, 2, 0, 120, 20, u=0.6, extra=[(pY, 'very thick,dashed')], lets=[(7.2, 90, 'X', 'left'), (13.4, 70, 'Y', 'right')])))

c_s = 1200
pm = c_s * 40 / 120
lf = pm * 360
pts = [(0, 0), (2, 40), (8, 40), (14, 100)]
Q.append(mc(3,
    r'某固體以一個功率恆定的電熱器加熱，溫度–時間線圖如下。該物質在固態時的比熱容量為 1200 J kg$^{-1}$ °C$^{-1}$。假設沒有能量損失，該物質的熔解比潛熱是多少？',
    r'A solid is heated by a heater of constant power. Its temperature–time graph is shown. The specific heat capacity of the substance in the solid state is 1200 J kg$^{-1}$ °C$^{-1}$. Assuming no energy loss, what is the specific latent heat of fusion of the substance?',
    r'$%s$ J kg$^{-1}$' % sci(lf, 3), [r'$%s$ J kg$^{-1}$' % sci(c_s * 100 / 120 * 360, 2), r'$%s$ J kg$^{-1}$' % sci(c_s * 40 * 2 / 6, 2), r'$%s$ J kg$^{-1}$' % sci(c_s * 40, 2)],
    r'固態：2 min 升 40 °C，$\dfrac{P}{m}=\dfrac{c_s\Delta T}{t}=\dfrac{1200\times40}{120}=%s$ W kg$^{-1}$。熔解歷時 6 min：$l_f=\dfrac{P}{m}t=%s\times360=%s$ J kg$^{-1}$。@1：$\Delta T$ 誤用 100 °C；@2：把時間比例倒轉；@3：只計算了 $c_s\Delta T$。' % (g(pm), g(pm), sci(lf, 3)),
    r'Solid: 40 °C rise in 2 min, $\dfrac{P}{m}=\dfrac{c_s\Delta T}{t}=\dfrac{1200\times40}{120}=%s$ W kg$^{-1}$. Melting lasts 6 min: $l_f=\dfrac{P}{m}t=%s\times360=%s$ J kg$^{-1}$. @1: 100 °C used as $\Delta T$; @2: time ratio inverted; @3: only $c_s\Delta T$ calculated.' % (g(pm), g(pm), sci(lf, 3)),
    **figs(sk, pts, 15, 0, 110, yt=[(40, None), (100, None)], xt=[(2, '2'), (8, '8'), (14, '14')])))

Pl, mm_, tf = 12, 0.040, 600
lf = Pl * tf / mm_
pts = [(0, 90), (3, 60), (13, 60), (17, 30)]
Q.append(mc(3,
    r'0.040 kg 的某液態物質在空氣中冷卻，溫度–時間線圖如下。假設物質以 12 W 的恆定速率向周圍散失能量。該物質的熔解比潛熱是多少？',
    r'0.040 kg of a liquid substance cools in air. Its temperature–time graph is shown. Assume the substance loses energy to the surroundings at a constant rate of 12 W. What is the specific latent heat of fusion of the substance?',
    r'$%s$ J kg$^{-1}$' % sci(lf, 2), [r'$%s$ J kg$^{-1}$' % sci(Pl * 10 / mm_, 2), r'$%s$ J kg$^{-1}$' % sci(Pl * tf, 2), r'$%s$ J kg$^{-1}$' % sci(Pl * 780 / mm_, 3)],
    r'凝固（平線）由 3 min 至 13 min，歷時 600 s。放出的能量 $=Pt=12\times600$；$l_f=\dfrac{12\times600}{0.040}=%s$ J kg$^{-1}$。@1：時間用了 min；@2：漏了除以質量；@3：用了 13 min（由開始冷卻計起）。' % sci(lf, 2),
    r'Freezing (flat part) lasts from 3 min to 13 min, i.e. 600 s. Energy released $=Pt=12\times600$; $l_f=\dfrac{12\times600}{0.040}=%s$ J kg$^{-1}$. @1: time in min; @2: not divided by the mass; @3: 13 min (counted from the start) used.' % sci(lf, 2),
    **figs(sk, pts, 18, 0, 100, yt=[(60, None)], xt=[(3, '3'), (13, '13')])))

m, lfv, P1 = 0.20, 9.6e4, 40
tfull = m * lfv / P1 / 60
t_end = 2 + 4 + (m / 2) * lfv / (P1 / 2) / 60
Q.append(mc(3,
    r'0.20 kg 的某固體以 40 W 的電熱器加熱，在 $t=2$ min 時開始熔解。它的熔解比潛熱為 $9.6\times10^4$ J kg$^{-1}$。在 $t=6$ min 時，把電熱器的功率調低至 20 W。假設沒有能量損失，固體在甚麼時間剛好全部熔解？',
    r'0.20 kg of a solid is heated by a 40 W heater and starts to melt at $t=2$ min. Its specific latent heat of fusion is $9.6\times10^4$ J kg$^{-1}$. At $t=6$ min the power of the heater is reduced to 20 W. Assuming no energy loss, at what time has the solid just completely melted?',
    r'$t=%s$ min' % g(t_end), [r'$t=%s$ min' % g(2 + tfull), r'$t=%s$ min' % g(6 + 2 * tfull), r'$t=%s$ min' % g(2 + 2 * tfull)],
    r'以 40 W 全部熔解需 $\dfrac{0.20\times9.6\times10^4}{40}=480$ s = 8 min。$t=2$ 至 6 min 熔了一半；餘下 0.10 kg 以 20 W 需 $\dfrac{0.10\times9.6\times10^4}{20}=480$ s = 8 min，所以在 $t=6+8=%s$ min 全部熔解。@1：忽略功率改變；@2：以為餘下一半以 20 W 需 16 min（誤把全部質量代入）；@3：以為整個熔解過程都用 20 W。' % g(t_end),
    r'At 40 W complete melting needs $\dfrac{0.20\times9.6\times10^4}{40}=480$ s = 8 min. From $t=2$ to 6 min half has melted; the remaining 0.10 kg at 20 W needs $\dfrac{0.10\times9.6\times10^4}{20}=480$ s = 8 min, so it finishes at $t=6+8=%s$ min. @1: the power change ignored; @2: the remaining half taken to need 16 min (the full mass used); @3: 20 W assumed for the whole melting.' % g(t_end)))
assert t_end == 14 and tfull == 8

pts = [(0, 20), (3, 0), (12, 0), (14, -18), (20, -18)]
Q.append(mcs(3,
    r'把一盤 20 °C 的水放入 −18 °C 的冷凍格，溫度–時間線圖如下。假設冷凍格以恆定的速率從盤中物質移走能量，直至溫度達到 −18 °C。下列哪些敘述正確？\\(1) −18 °C 的平線表示物質再次發生物態改變。\\(2) 在 0 °C 的平線期間移走的能量等於 $ml_f$（$m$ 為水的質量）。\\(3) 冰降溫的部分比水降溫的部分斜，因為冰的比熱容量較小。',
    r'A tray of water at 20 °C is put into a freezer at −18 °C. The temperature–time graph is shown. Assume the freezer removes energy from the contents of the tray at a constant rate until the temperature reaches −18 °C. Which of the following statements are correct?\\(1) The flat part at −18 °C shows another change of state.\\(2) The energy removed during the flat part at 0 °C equals $ml_f$ ($m$ is the mass of water).\\(3) The part for the ice cooling is steeper than that for the water cooling because ice has a smaller specific heat capacity.',
    '23', ['2', '3', '123'],
    r'(1) 錯：冰的溫度到達冷凍格的溫度 −18 °C 後，便不再有能量淨轉移（熱平衡），不是物態改變。(2) 對：凝固時放出 $ml_f$。(3) 對：移走能量的速率相同，$\dfrac{\Delta T}{t}=\dfrac{P}{mc}$，冰的 $c$（2100）比水的（4200）小，線較斜。',
    r'(1) Wrong: once the ice reaches the freezer temperature of −18 °C there is no net energy transfer (thermal equilibrium); it is not a change of state. (2) Correct: freezing releases $ml_f$. (3) Correct: with the same rate of energy removal, $\dfrac{\Delta T}{t}=\dfrac{P}{mc}$; ice has the smaller $c$ (2100 vs 4200), so its graph is steeper.',
    **figs(sk, pts, 21, -26, 30, yt=[(0, None), (-18, None)], origin='')))

# ---- curve SQ ----
# CQ1 易
pts = [(0, -15), (2, 25), (7, 25), (12, 95), (24, 95), (26, 115)]
Q.append(sq(1,
    r'以一個功率恆定的電熱器加熱一些固態物質 X，它的溫度–時間線圖如下。',
    r'Some solid substance X is heated by a heater of constant power. Its temperature–time graph is shown.',
    [P(2, 2, r'寫出 X 的熔點和沸點。', r'State the melting point and the boiling point of X.',
       r'熔點：25 °C；沸點：95 °C', r'Melting point: 25 °C; boiling point: 95 °C', '1+1'),
     P(2, 3, r'寫出 X 在 AB、BC、CD 和 DE 各段所處的物態。', r'State the state(s) of X in each of AB, BC, CD and DE.',
       r'AB：固態；BC：固態和液態；CD：液態；DE：液態和氣態（全對 2 分；對 2–3 個 1 分）',
       r'AB: solid; BC: solid and liquid; CD: liquid; DE: liquid and gas (all correct 2; 2–3 correct 1)', '2'),
     P(1, 2, r'在哪一段或哪幾段，X 正在吸收能量？', r'In which part(s) is X absorbing energy?',
       r'所有各段（AB 至 EF）。', r'All parts (AB to EF).', '1')],
    **figs(sk, pts, 27, -15, 125, yt=[(25, None), (95, None)], lets=L6(pts))))

# CQ2 易：蠟冷卻
pts = [(0, 80), (3, 54), (11, 54), (16, 30)]
Q.append(sq(1,
    r'把一支盛着熔化了的蠟的試管放在空氣中冷卻，如下圖所示。每隔半分鐘記錄溫度計的讀數，所得的溫度–時間線圖見 (a)。',
    r'A test tube containing molten wax is left to cool in air, as shown. The thermometer reading is recorded every half minute, and the temperature–time graph obtained is shown in (a).',
    [P(1, 1, r'下圖是蠟的冷卻曲線。寫出蠟的凝固點。', r'The figure shows the cooling curve of the wax. State the freezing point of the wax.',
       r'54 °C', r'54 °C', '1', **figs(sk, pts, 17, 0, 90, yt=[(54, None)], xt=[(3, '3'), (11, '11')])),
     P(2, 2, r'寫出蠟在 $t=2$ min、$t=6$ min 和 $t=14$ min 時所處的物態。', r'State the state(s) of the wax at $t=2$ min, $t=6$ min and $t=14$ min.',
       r'2 min：液態；6 min：固態和液態；14 min：固態（全對 2 分；對 2 個 1 分）', r'2 min: liquid; 6 min: solid and liquid; 14 min: solid (all correct 2; 2 correct 1)', '2'),
     P(2, 3, r'由 $t=3$ min 至 $t=11$ min，蠟一直向周圍散失能量，但溫度保持不變。解釋原因。',
       r'From $t=3$ min to $t=11$ min, the wax keeps losing energy to the surroundings but its temperature stays constant. Explain why.',
       r'蠟正在凝固，分子勢能減少而放出能量 (1)；放出的能量補償散失的能量，分子平均動能不變，所以溫度不變 (1)。',
       r'The wax is freezing; the molecular PE decreases, releasing energy (1). This balances the energy lost, so the average KE and the temperature stay constant (1).', '1+1')],
    **figs(tube_fig, bath=False)))

# CQ3 易：數據表
tt = list(range(0, 11))
th = [20, 34, 47, 58, 62, 62, 62, 62, 71, 81, 92]
Q.append(sq(1,
    r'一名學生以穩定的速率加熱一些固體，每分鐘記錄一次溫度，結果如下表。',
    r'A student heats some solid at a steady rate and records its temperature every minute. The results are shown in the table.',
    [P(1, 1, r'該物質的熔點是多少？', r'What is the melting point of the substance?', r'62 °C', r'62 °C', '1'),
     P(1, 1, r'物質在哪一段時間內正在熔解？', r'During which time interval is the substance melting?', r'約 $t=4$ min 至 $t=7$ min', r'About $t=4$ min to $t=7$ min', '1'),
     P(1, 1, r'物質在 $t=9$ min 時處於甚麼物態？', r'What state is the substance in at $t=9$ min?', r'液態', r'Liquid', '1'),
     P(2, 4, r'以 $t$ 為橫軸、$\theta$ 為縱軸，略畫物質的溫度–時間線圖，並標示熔點。', r'Sketch the temperature–time graph of the substance with $t$ on the horizontal axis and $\theta$ on the vertical axis. Mark the melting point.',
       r'上升線、在 62 °C 的平線（約 4–7 min）、再上升 (1)；標示 62 °C (1)。', r'Rising line, flat part at 62 °C (about 4–7 min), rising again (1); 62 °C marked (1).', '1+1')],
    fig_zh=table([(r'$t$ / min', [str(x) for x in tt]), (r'$\theta$ / °C', [str(x) for x in th])], hw=1.4, cw=0.72),
    fig_en=table([(r'$t$ / min', [str(x) for x in tt]), (r'$\theta$ / °C', [str(x) for x in th])], hw=1.4, cw=0.72)))

# CQ4 易：略畫冰到沸騰
Q.append(sq(1,
    r'把一塊 −10 °C 的冰放入燒杯，以一個功率恆定的電熱器加熱，直至水沸騰一段時間。',
    r'A block of ice at −10 °C in a beaker is heated by a heater of constant power until the water has been boiling for some time.',
    [P(3, 5, r'略畫冰（和水）的溫度 $\theta$ 隨時間 $t$ 變化的線圖，並在 $\theta$ 軸標示有關的溫度。',
       r'Sketch a graph showing how the temperature $\theta$ of the ice (and water) varies with time $t$. Mark the relevant temperatures on the $\theta$-axis.',
       r'由 −10 °C 上升至 0 °C (1)；0 °C 的平線，之後上升至 100 °C (1)；100 °C 的平線 (1)。',
       r'Rises from −10 °C to 0 °C (1); flat part at 0 °C, then rises to 100 °C (1); flat part at 100 °C (1).', '1+1+1'),
     P(1, 1, r'在你的線圖上，以「M」標示冰和水同時存在的部分。', r'On your graph, label with "M" the part where ice and water exist together.',
       r'0 °C 的平線。', r'The flat part at 0 °C.', '1'),
     P(2, 3, r'在你的線圖中，哪一段平線較長？解釋原因。', r'Which flat part on your graph is longer? Explain.',
       r'100 °C 的平線較長 (1)；水的汽化比潛熱（$2.26\times10^6$ J kg$^{-1}$）遠大於冰的熔解比潛熱（$3.34\times10^5$ J kg$^{-1}$），以相同功率需較長時間 (1)。',
       r'The flat part at 100 °C is longer (1); the specific latent heat of vaporization of water ($2.26\times10^6$ J kg$^{-1}$) is much larger than that of fusion of ice ($3.34\times10^5$ J kg$^{-1}$), so at the same power it takes longer (1).', '1+1')]))

# CQ5 易：萘水浴
pts = [(0, 50), (3, 80), (9, 80), (12, 95)]
Q.append(sq(1,
    r'一名學生把盛着固態萘的試管放在燒杯的熱水中加熱，並用溫度計量度萘的溫度，如下圖所示。',
    r'A student heats a test tube of solid naphthalene in a beaker of hot water and measures its temperature with a thermometer, as shown.',
    [P(1, 2, r'為甚麼用熱水加熱試管，而不直接用火焰加熱？', r'Why is the test tube heated in hot water instead of directly in a flame?',
       r'令萘受熱較均勻／較慢，溫度計讀數能代表整個萘的溫度。', r'To heat the naphthalene more evenly / slowly, so the thermometer reading represents the whole sample.', '1'),
     P(1, 1, r'所得的溫度–時間線圖如下。萘的熔點是多少？', r'The temperature–time graph obtained is shown below. What is the melting point of naphthalene?',
       r'80 °C', r'80 °C', '1', **figs(sk, pts, 13, 40, 100, yt=[(80, None)], origin='40')),
     P(1, 1, r'萘在 $t=6$ min 時處於甚麼物態？', r'What state is the naphthalene in at $t=6$ min?', r'固態和液態並存', r'Solid and liquid together', '1'),
     P(2, 3, r'其後把試管從熱水中取出，讓萘冷卻至室溫。略畫萘冷卻時的溫度–時間線圖。', r'The test tube is then taken out of the water and the naphthalene cools to room temperature. Sketch the temperature–time graph as it cools.',
       r'下降至 80 °C (1)，在 80 °C 有一段平線後再下降至室溫 (1)。', r'Falls to 80 °C (1), flat part at 80 °C, then falls to room temperature (1).', '1+1')],
    **figs(tube_fig, bath=True, sub='naph')))

# CQ6 易：θ–E 線圖
pts = [(0, 10), (15, 40), (60, 40), (80, 90)]
lf = 45e3 / 0.30
Q.append(sq(1,
    r'0.30 kg 的某固體吸收能量時，它的溫度 $\theta$ 與所吸收的能量 $E$ 的關係如下圖所示。',
    r'The graph shows how the temperature $\theta$ of 0.30 kg of a solid varies with the energy $E$ it absorbs.',
    [P(1, 1, r'該物質的熔點是多少？', r'What is the melting point of the substance?', r'40 °C', r'40 °C', '1'),
     P(1, 1, r'物質由開始熔解至全部熔解吸收了多少能量？', r'How much energy does the substance absorb from the start to the end of melting?', r'$60-15=45$ kJ', r'$60-15=45$ kJ', '1'),
     P(1, 1, r'物質吸收了 70 kJ 能量時處於甚麼物態？', r'What state is the substance in after absorbing 70 kJ?', r'液態', r'Liquid', '1'),
     P(2, 2, r'求該物質的熔解比潛熱。', r'Find the specific latent heat of fusion of the substance.',
       r'$l_f=\dfrac{45\times10^3}{0.30}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(lf, 2), r'$l_f=\dfrac{45\times10^3}{0.30}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(lf, 2), '1M+1A')],
    fig_zh=gr('zh', pts, 90, 10, 0, 100, 20, u=0.6, xlab=QL['zh']), fig_en=gr('en', pts, 90, 10, 0, 100, 20, u=0.6, xlab=QL['en'])))

# CQ7 中：c 及 l
pts = [(0, 20), (2, 50), (7, 50), (11, 90)]
cs = 40 * 120 / (0.10 * 30)
lf = 40 * 300 / 0.10
Q.append(sq(2,
    r'0.10 kg 的某固體以一個 40 W 的電熱器加熱，溫度–時間線圖如下。',
    r'0.10 kg of a solid is heated by a 40 W heater. Its temperature–time graph is shown.',
    [P(2, 3, r'求該物質在固態時的比熱容量。', r'Find the specific heat capacity of the substance in the solid state.',
       r'$40\times120=0.10\times c\times30$ (1M)；$c=%s$ J kg$^{-1}$ °C$^{-1}$ (1A)' % g(cs), r'$40\times120=0.10\times c\times30$ (1M); $c=%s$ J kg$^{-1}$ °C$^{-1}$ (1A)' % g(cs), '1M+1A'),
     P(2, 3, r'求該物質的熔解比潛熱。', r'Find the specific latent heat of fusion of the substance.',
       r'熔解歷時 5 min：$40\times300=0.10\,l_f$ (1M)；$l_f=%s$ J kg$^{-1}$ (1A)' % sci(lf, 2), r'Melting lasts 5 min: $40\times300=0.10\,l_f$ (1M); $l_f=%s$ J kg$^{-1}$ (1A)' % sci(lf, 2), '1M+1A'),
     P(1, 2, r'寫出你在上述計算中所作的一個假設。', r'State one assumption made in your calculations.',
       r'電熱器的能量全部由物質吸收／沒有能量散失到周圍。', r'All the energy from the heater is absorbed by the substance / no energy is lost to the surroundings.', '1')],
    **figs(gr, pts, 12, 1, 0, 100, 20, u=0.6)))

# CQ8 中：兩個質量
pP = [(0, 40), (1, 60), (4, 60), (6, 100)]
pQ = [(0, 20), (4, 60), (10, 60), (14, 100)]
Q.append(sq(2,
    r'用同一個電熱器分別加熱同一種固體的兩個樣本 P 和 Q，溫度–時間線圖如下（實線為 P，虛線為 Q）。假設沒有能量損失。',
    r'Two samples P and Q of the same solid are heated in turn by the same heater. Their temperature–time graphs are shown (solid line: P; dashed line: Q). Assume no energy loss.',
    [P(2, 3, r'哪一個樣本的質量較大？解釋你的答案。', r'Which sample has the larger mass? Explain your answer.',
       r'Q (1)。同一功率下 Q 熔解歷時較長，熔解所需能量 $ml_f$ 較多 (1)。', r'Q (1). At the same power Q takes longer to melt, so the energy needed for melting, $ml_f$, is larger (1).', '1+1'),
     P(2, 3, r'求 Q 與 P 的質量之比。', r'Find the ratio of the mass of Q to that of P.',
       r'熔解時間：Q 6 min，P 3 min (1M)；$m\propto t$，比 $=2$ (1A)', r'Melting times: Q 6 min, P 3 min (1M); $m\propto t$, ratio $=2$ (1A)', '1M+1A'),
     P(1, 2, r'為甚麼兩條線的平線在同一溫度？', r'Why are the flat parts of both graphs at the same temperature?',
       r'它們是同一種物質，熔點相同（熔點與質量無關）。', r'They are the same substance with the same melting point (it does not depend on mass).', '1')],
    fig_zh=gr('zh', pP, 16, 2, 0, 120, 20, u=0.6, extra=[(pQ, 'very thick,dashed')], lets=[(4.9, 85, 'P', 'left'), (12, 74, 'Q', 'right')]),
    fig_en=gr('en', pP, 16, 2, 0, 120, 20, u=0.6, extra=[(pQ, 'very thick,dashed')], lets=[(4.9, 85, 'P', 'left'), (12, 74, 'Q', 'right')])))

# CQ9 中：水在 98 °C 沸騰
pts = [(0, 22), (3, 60), (6, 86), (8, 96), (9, 98), (16, 98)]
Q.append(sq(2,
    r'一名學生在實驗室用電熱器把一燒杯自來水加熱至沸騰，並記錄水溫，得出下面的線圖。水沸騰時溫度計的讀數是 98 °C。',
    r'A student heats a beaker of tap water to boiling with a heater in the laboratory and records the water temperature, obtaining the graph below. While the water boils, the thermometer reads 98 °C.',
    [P(2, 3, r'提出兩個可能令沸點讀數不是 100 °C 的原因。', r'Suggest two possible reasons why the boiling point reading is not 100 °C.',
       r'任何兩項：溫度計有誤差／刻度不準；當時氣壓低於標準大氣壓；溫度計玻璃泡沒有完全浸在水中（或讀數有視差）。', r'Any two: the thermometer has an error / inaccurate scale; the air pressure is below standard atmospheric pressure; the thermometer bulb is not fully immersed (or parallax error in reading).', '1+1'),
     P(2, 3, r'水沸騰時，電熱器繼續供應能量，水溫卻保持不變。解釋原因。', r'While the water boils, the heater keeps supplying energy but the temperature stays constant. Explain why.',
       r'能量用來克服分子間的吸引力，把水變成水蒸氣，增加分子勢能 (1)；分子平均動能不變，所以溫度不變 (1)。', r'The energy is used to overcome intermolecular attraction and turn water into steam, raising the molecular PE (1); the average KE is unchanged, so the temperature is constant (1).', '1+1'),
     P(1, 2, r'接近沸點時，線愈來愈平。解釋原因。', r'Near the boiling point the graph becomes less steep. Explain why.',
       r'水溫愈高，向周圍散失能量的速率愈大，用來升溫的能量較少。', r'The hotter the water, the faster it loses energy to the surroundings, so less energy raises its temperature.', '1')],
    **figs(sk, pts, 17, 0, 110, yt=[(98, None)])))

# CQ10 中：X 冷卻
pts = [(0, 110), (3, 70), (12, 70), (17, 35)]
Q.append(sq(2,
    r'把一些液態物質 X 放在空氣中冷卻，溫度–時間線圖如下。',
    r'Some liquid substance X is left to cool in air. Its temperature–time graph is shown.',
    [P(1, 1, r'寫出 X 的凝固點。', r'State the freezing point of X.', r'70 °C', r'70 °C', '1'),
     P(2, 3, r'描述在平線期間 X 的分子發生甚麼變化。', r'Describe what happens to the molecules of X during the flat part.',
       r'分子互相靠近，排列成規則的形式（由可互相滑過變成只在固定位置振動）(1)；分子勢能減少，平均動能不變 (1)。', r'The molecules come closer into a regular arrangement (from sliding past one another to vibrating about fixed positions) (1); their PE decreases while their average KE is unchanged (1).', '1+1'),
     P(2, 3, r'若改用較大質量的 X 重做實驗，其他條件不變，線圖會有何改變？', r'If a larger mass of X is used with everything else unchanged, how will the graph change?',
       r'平線仍在 70 °C (1)；但平線較長（降溫的部分也較平）(1)。', r'The flat part is still at 70 °C (1), but it lasts longer (and the cooling parts are less steep) (1).', '1+1')],
    **figs(sk, pts, 18, 0, 120, yt=[(70, None)])))

# CQ11 中：每段選公式
m, c_s, c_l, lfy = 0.20, 1500, 2500, 1.2e5
QAB, QBC, QCD = m * c_s * 30, m * lfy, m * c_l * 40
pts = [(0, 20), (2, 50), (7, 50), (11, 90)]
Q.append(sq(2,
    r'0.20 kg 的固體 Y 由 20 °C 加熱至 90 °C，溫度–時間線圖如下。Y 的熔點是 50 °C。固態 Y 的比熱容量 = 1500 J kg$^{-1}$ °C$^{-1}$；液態 Y 的比熱容量 = 2500 J kg$^{-1}$ °C$^{-1}$；Y 的熔解比潛熱 = $1.2\times10^5$ J kg$^{-1}$。',
    r'0.20 kg of solid Y is heated from 20 °C to 90 °C. Its temperature–time graph is shown. The melting point of Y is 50 °C. Specific heat capacity of solid Y = 1500 J kg$^{-1}$ °C$^{-1}$; specific heat capacity of liquid Y = 2500 J kg$^{-1}$ °C$^{-1}$; specific latent heat of fusion of Y = $1.2\times10^5$ J kg$^{-1}$.',
    [P(3, 4, r'計算 Y 在 AB、BC 和 CD 各段所吸收的能量。', r'Calculate the energy absorbed by Y in each of AB, BC and CD.',
       r'AB：$0.20\times1500\times30=%s$ J (1)；BC：$0.20\times1.2\times10^5=%s$ J (1)；CD：$0.20\times2500\times40=%s$ J (1)' % (g(QAB), g(QBC), g(QCD)),
       r'AB: $0.20\times1500\times30=%s$ J (1); BC: $0.20\times1.2\times10^5=%s$ J (1); CD: $0.20\times2500\times40=%s$ J (1)' % (g(QAB), g(QBC), g(QCD)), '1+1+1'),
     P(2, 2, r'求 Y 由 A 至 D 所吸收的總能量。若電熱器的功率是 100 W，整個過程需時多久？（假設沒有能量損失）', r'Find the total energy absorbed by Y from A to D. If the power of the heater is 100 W, how long does the whole process take? (Assume no energy loss.)',
       r'總能量 $=%s$ J (1A)；$t=\dfrac{%s}{100}=%s$ s (1A)' % (g(QAB + QBC + QCD), g(QAB + QBC + QCD), g((QAB + QBC + QCD) / 100)),
       r'Total energy $=%s$ J (1A); $t=\dfrac{%s}{100}=%s$ s (1A)' % (g(QAB + QBC + QCD), g(QAB + QBC + QCD), g((QAB + QBC + QCD) / 100)), '1A+1A')],
    **figs(sk, pts, 12, 0, 100, yt=[(50, None), (90, None), (20, None)], lets=L6(pts, 'ABCD'))))

# CQ12 中：冷凍格略圖
Q.append(sq(2,
    r'把一盤 0.25 kg、20 °C 的水放入溫度為 −15 °C 的冷凍格內，經過很長時間。',
    r'A tray of 0.25 kg of water at 20 °C is put into a freezer at −15 °C and left for a long time.',
    [P(3, 5, r'略畫盤中物質的溫度 $\theta$ 隨時間 $t$ 變化的線圖，並在 $\theta$ 軸標示有關的溫度。', r'Sketch a graph of the temperature $\theta$ of the contents of the tray against time $t$. Mark the relevant temperatures on the $\theta$-axis.',
       r'由 20 °C 下降至 0 °C (1)；0 °C 的平線 (1)；再下降並逐漸接近 −15 °C 後保持不變 (1)。', r'Falls from 20 °C to 0 °C (1); flat part at 0 °C (1); falls again, levelling off at −15 °C (1).', '1+1+1'),
     P(1, 2, r'為甚麼最後溫度保持在 −15 °C？', r'Why does the temperature finally stay at −15 °C?',
       r'冰的溫度與冷凍格相同，達至熱平衡，不再有淨能量轉移。', r'The ice reaches the same temperature as the freezer (thermal equilibrium); there is no net energy transfer.', '1'),
     P(2, 2, r'水凝固期間，水分子的平均動能和勢能各有何改變？', r'During freezing, how do the average KE and the PE of the water molecules change?',
       r'平均動能不變 (1)；勢能減少 (1)。', r'Average KE unchanged (1); PE decreases (1).', '1+1')]))

# CQ13 中：X 和 Y 比較
pX = [(0, 20), (2, 60), (5, 60), (7, 100)]
pY = [(0, 20), (2, 40), (8, 40), (14, 100)]
Q.append(sq(2,
    r'質量相同的固體 X 和 Y 用兩個相同的電熱器加熱，溫度–時間線圖如下（實線為 X，虛線為 Y）。假設沒有能量損失。',
    r'Solids X and Y of the same mass are heated by two identical heaters. Their temperature–time graphs are shown (solid line: X; dashed line: Y). Assume no energy loss.',
    [P(1, 1, r'哪一種物質的熔點較高？', r'Which substance has the higher melting point?', r'X（60 °C，Y 為 40 °C）', r'X (60 °C; Y is 40 °C)', '1'),
     P(2, 3, r'哪一種物質的熔解比潛熱較大？解釋你的答案。', r'Which substance has the larger specific latent heat of fusion? Explain.',
       r'Y (1)。Y 熔解歷時 6 min，X 只需 3 min；功率和質量相同，$l\propto t$ (1)。', r'Y (1). Y takes 6 min to melt and X only 3 min; with the same power and mass, $l\propto t$ (1).', '1+1'),
     P(2, 3, r'哪一種物質在液態時的比熱容量較大？解釋你的答案。', r'Which substance has the larger specific heat capacity in the liquid state? Explain.',
       r'Y (1)。液態 Y 每分鐘升 10 °C，X 每分鐘升 20 °C；Y 的線較平，$c=\dfrac{Pt}{m\Delta T}$ 較大 (1)。', r'Y (1). Liquid Y rises 10 °C per min and X 20 °C per min; Y\'s graph is less steep, so $c=\dfrac{Pt}{m\Delta T}$ is larger (1).'.replace("\\'", "'"), '1+1')],
    fig_zh=gr('zh', pX, 16, 2, 0, 120, 20, u=0.6, extra=[(pY, 'very thick,dashed')], lets=[(5.9, 85, 'X', 'left'), (11.5, 68, 'Y', 'right')]),
    fig_en=gr('en', pX, 16, 2, 0, 120, 20, u=0.6, extra=[(pY, 'very thick,dashed')], lets=[(5.9, 85, 'X', 'left'), (11.5, 68, 'Y', 'right')])))

# CQ14 中：冷卻數據表
tt = list(range(0, 13))
th = [90, 78, 69, 63, 60, 60, 60, 60, 60, 55, 49, 44, 40]
Q.append(sq(2,
    r'一名學生讓一支試管內的液態物質在 25 °C 的實驗室內冷卻，每分鐘記錄一次溫度，結果如下表。',
    r'A student lets a liquid substance in a test tube cool in a laboratory at 25 °C and records its temperature every minute. The results are shown in the table.',
    [P(1, 1, r'寫出該物質的凝固點。', r'State the freezing point of the substance.', r'60 °C', r'60 °C', '1'),
     P(1, 1, r'物質在哪一段時間內凝固？', r'During which time interval does the substance freeze?', r'約 $t=4$ min 至 $t=8$ min', r'About $t=4$ min to $t=8$ min', '1'),
     P(2, 3, r'由 $t=0$ 至 $t=3$ min，溫度下降得愈來愈慢。解釋原因。', r'From $t=0$ to $t=3$ min, the temperature falls more and more slowly. Explain why.',
       r'物質與周圍的溫度差愈來愈小 (1)，散失能量的速率愈來愈小 (1)。', r'The temperature difference between the substance and the surroundings decreases (1), so the rate of energy loss decreases (1).', '1+1'),
     P(2, 3, r'若溫度計的玻璃泡沒有插入物質中，而是放在試管內物質上方的空氣中，所得的結果會有何不同？解釋。',
       r'If the thermometer bulb were in the air above the substance in the test tube instead of in the substance, how would the results differ? Explain.',
       r'讀數較低／不會出現清楚的 60 °C 平線 (1)；溫度計量度的是空氣的溫度，不是物質的溫度 (1)。', r'The readings would be lower / no clear flat part at 60 °C (1), because the thermometer measures the air, not the substance (1).', '1+1')],
    fig_zh=table([(r'$t$ / min', [str(x) for x in tt]), (r'$\theta$ / °C', [str(x) for x in th])], hw=1.4, cw=0.66),
    fig_en=table([(r'$t$ / min', [str(x) for x in tt]), (r'$\theta$ / °C', [str(x) for x in th])], hw=1.4, cw=0.66)))

# CQ15 中：θ–E 兩段平線
pts = [(0, 20), (4, 50), (10, 50), (16, 110), (46, 110), (48, 120)]
m = 0.050
lf, lv = 6e3 / m, 30e3 / m
Q.append(sq(2,
    r'0.050 kg 的某固體吸收能量時，它的溫度 $\theta$ 與所吸收的能量 $E$ 的關係如下圖所示。',
    r'The graph shows how the temperature $\theta$ of 0.050 kg of a solid varies with the energy $E$ it absorbs.',
    [P(2, 2, r'寫出該物質的熔點和沸點。', r'State the melting point and the boiling point of the substance.', r'熔點 50 °C (1)；沸點 110 °C (1)', r'Melting point 50 °C (1); boiling point 110 °C (1)', '1+1'),
     P(2, 3, r'求該物質的汽化比潛熱。', r'Find the specific latent heat of vaporization of the substance.',
       r'沸騰吸收 $46-16=30$ kJ (1M)；$l_v=\dfrac{30\times10^3}{0.050}=%s$ J kg$^{-1}$ (1A)' % sci(lv, 2), r'Energy for boiling $=46-16=30$ kJ (1M); $l_v=\dfrac{30\times10^3}{0.050}=%s$ J kg$^{-1}$ (1A)' % sci(lv, 2), '1M+1A'),
     P(2, 3, r'求 $\dfrac{l_v}{l_f}$，並以分子模型解釋為何 $l_v$ 比 $l_f$ 大。', r'Find $\dfrac{l_v}{l_f}$ and explain, using the molecular model, why $l_v$ is larger than $l_f$.',
       r'$\dfrac{30}{6}=%s$ (1)；汽化時分子要完全分開至相距很遠，所需能量遠多於熔解時只稍為鬆開分子 (1)。' % g(lv / lf), r'$\dfrac{30}{6}=%s$ (1); on vaporization the molecules must be separated far apart, needing much more energy than loosening them slightly on melting (1).' % g(lv / lf), '1+1')],
    fig_zh=gr('zh', pts, 50, 5, 0, 140, 20, u=0.6, xlab=QL['zh']), fig_en=gr('en', pts, 50, 5, 0, 140, 20, u=0.6, xlab=QL['en'])))

# CQ16 中：鎵
m, lg = 0.025, 8.0e4
Q.append(sq(2,
    r'金屬鎵的熔點是 29.8 °C。把一小塊 25 g、20 °C 的固態鎵放在手掌上，它的溫度上升至 29.8 °C 後開始熔化，期間溫度保持在 29.8 °C，直至全部變成液態。鎵的熔解比潛熱 = $8.0\times10^4$ J kg$^{-1}$。',
    r'The melting point of the metal gallium is 29.8 °C. A 25 g piece of solid gallium at 20 °C is placed on a palm. Its temperature rises to 29.8 °C and it starts to melt, staying at 29.8 °C until it is all liquid. Specific latent heat of fusion of gallium = $8.0\times10^4$ J kg$^{-1}$.',
    [P(1, 2, r'為甚麼鎵可以在手掌上熔化？', r'Why can the gallium melt on a palm?',
       r'手掌的溫度（約 34 °C）高於鎵的熔點，能量由手傳到鎵。', r'The palm (about 34 °C) is hotter than the melting point of gallium, so energy flows from the hand to the gallium.', '1'),
     P(2, 2, r'求鎵在熔化期間從手掌吸收的能量。', r'Find the energy absorbed by the gallium from the palm while it melts.',
       r'$Q=ml_f=0.025\times8.0\times10^4$ (1M) $=%s$ J (1A)' % g(m * lg), r'$Q=ml_f=0.025\times8.0\times10^4$ (1M) $=%s$ J (1A)' % g(m * lg), '1M+1A'),
     P(2, 4, r'略畫鎵由放上手掌至全部熔化後一段時間的溫度–時間線圖。', r'Sketch the temperature–time graph of the gallium from when it is placed on the palm until some time after it has all melted.',
       r'由 20 °C 上升至 29.8 °C，在 29.8 °C 有平線 (1)；之後逐漸升至接近手掌溫度 (1)。', r'Rises from 20 °C to 29.8 °C, flat part at 29.8 °C (1); then rises slowly towards the palm temperature (1).', '1+1')]))

# CQ17 難：冰的加熱
m = 0.20
pts = [(0, -20), (1, 0), (2, 0)]
Pw = m * CI * 20 / 60
tm = m * LF / Pw
Q.append(sq(3,
    r'0.20 kg、−20 °C 的冰放在燒杯內，以一個功率恆定的電熱器加熱。下圖顯示首 2 分鐘的溫度–時間線圖。' + '\\\\' + GIVEN_ZH,
    r'0.20 kg of ice at −20 °C in a beaker is heated by a heater of constant power. The graph shows the temperature–time graph for the first 2 minutes.' + '\\\\' + GIVEN_EN,
    [P(2, 3, r'求電熱器的功率。（假設沒有能量損失）', r'Find the power of the heater. (Assume no energy loss.)',
       r'$P=\dfrac{0.20\times2100\times20}{60}$ (1M) $=%s$ W (1A)' % g(Pw), r'$P=\dfrac{0.20\times2100\times20}{60}$ (1M) $=%s$ W (1A)' % g(Pw), '1M+1A'),
     P(2, 3, r'預測冰在 0 °C 的平線會歷時多久。', r'Predict how long the flat part at 0 °C will last.',
       r'$t=\dfrac{0.20\times3.34\times10^5}{%s}$ (1M) $=%s$ s（約 %s min）(1A)' % (g(Pw), sf(tm, 3), sf(tm / 60, 2)), r'$t=\dfrac{0.20\times3.34\times10^5}{%s}$ (1M) $=%s$ s (about %s min) (1A)' % (g(Pw), sf(tm, 3), sf(tm / 60, 2)), '1M+1A'),
     P(1, 2, r'實際上，冰在升溫期間亦從較暖的周圍空氣吸收能量。(a) 求得的功率比電熱器的實際功率大還是小？解釋。', r'In practice, the ice also absorbs energy from the warmer surrounding air while it warms up. Is the power found in (a) larger or smaller than the actual power of the heater? Explain.',
       r'較大：冰升溫所吸收的能量有部分來自周圍空氣，不全來自電熱器。', r'Larger: part of the energy that warms the ice comes from the surrounding air, not all from the heater.', '1'),
     P(1, 2, r'冰全部熔解後，水升溫部分的斜率約為冰升溫部分的多少？', r'After all the ice has melted, roughly what fraction of the slope of the ice-warming part is the slope of the water-warming part?',
       r'約一半，因為水的比熱容量是冰的兩倍。', r'About half, because the specific heat capacity of water is twice that of ice.', '1')],
    fig_zh=gr('zh', pts, 2.5, 0.5, -20, 10, 5, u=0.9), fig_en=gr('en', pts, 2.5, 0.5, -20, 10, 5, u=0.9)))

# CQ18 難：冷卻 + 恆定散失
pts = [(0, 100), (2, 80), (12, 80), (16, 50)]
Pl, m = 12, 0.060
lf, cl = Pl * 600 / m, Pl * 120 / (m * 20)
Q.append(sq(3,
    r'0.060 kg 的某液態物質放在空氣中冷卻，溫度–時間線圖如下。一名學生假設物質在整個過程中以 12 W 的恆定速率散失能量。',
    r'0.060 kg of a liquid substance cools in air. Its temperature–time graph is shown. A student assumes the substance loses energy at a constant rate of 12 W throughout.',
    [P(2, 3, r'根據該學生的假設，求物質的熔解比潛熱。', r'Using the student\'s assumption, find the specific latent heat of fusion of the substance.'.replace("\\'", "'"),
       r'凝固歷時 10 min：$12\times600=0.060\,l_f$ (1M)；$l_f=%s$ J kg$^{-1}$ (1A)' % sci(lf, 2), r'Freezing lasts 10 min: $12\times600=0.060\,l_f$ (1M); $l_f=%s$ J kg$^{-1}$ (1A)' % sci(lf, 2), '1M+1A'),
     P(2, 3, r'根據同一假設，求物質在液態時的比熱容量。', r'Using the same assumption, find the specific heat capacity of the substance in the liquid state.',
       r'$12\times120=0.060\times c\times20$ (1M)；$c=%s$ J kg$^{-1}$ °C$^{-1}$ (1A)' % g(cl), r'$12\times120=0.060\times c\times20$ (1M); $c=%s$ J kg$^{-1}$ °C$^{-1}$ (1A)' % g(cl), '1M+1A'),
     P(2, 3, r'其實 12 W 只是物質在凝固期間（80 °C）散失能量的速率。評論「以恆定速率散失能量」這個假設，並指出這假設對 (b) 的結果有何影響。', r'In fact, 12 W is only the rate of energy loss while the substance is freezing (at 80 °C). Comment on the assumption of "a constant rate of energy loss" and state how it affects the result of (b).',
       r'假設不合理：散失能量的速率隨物質與周圍的溫度差增加；液態時（80–100 °C）溫度比凝固時高，散失速率大於 12 W (1)。所以 (b) 用 12 W 求得的比熱容量偏小 (1)。',
       r'Not reasonable: the rate of loss increases with the temperature difference from the surroundings; the liquid (80–100 °C) is hotter than during freezing, so it loses energy faster than 12 W (1). Hence the value in (b) found using 12 W is an underestimate (1).', '1+1')],
    **figs(gr, pts, 18, 2, 0, 120, 20, u=0.6)))

# CQ19 難：沒有清楚平線
pts = [(0, 20), (2, 45), (4, 60), (6, 68), (8, 74), (10, 82), (12, 95), (14, 110)]
Q.append(sq(3,
    r'一名學生把盛着固態物質的試管直接放在本生燈的火焰上加熱，並記錄溫度，得出下面的線圖。該物質的熔點是 70 °C，但線圖沒有清楚的平線。',
    r'A student heats a test tube of a solid directly in a Bunsen flame and records its temperature, obtaining the graph below. The melting point of the substance is 70 °C, but the graph shows no clear flat part.',
    [P(1, 2, r'一種純物質熔解時的溫度–時間線圖應該是怎樣的？', r'What should the temperature–time graph of a pure substance look like while it melts?',
       r'在熔點有一段平線（溫度保持不變）。', r'It should have a flat part (constant temperature) at the melting point.', '1'),
     P(2, 3, r'提出兩個導致線圖沒有清楚平線的原因。', r'Suggest two reasons why the graph has no clear flat part.',
       r'任何兩項：直接用火加熱太快／受熱不均，部分物質已熔解並升溫而其他仍是固態；溫度計玻璃泡接觸試管底部（量到較熱的玻璃）；沒有攪拌；物質不純。',
       r'Any two: direct heating is too fast / uneven, so part has melted and warmed while the rest is still solid; the thermometer bulb touches the bottom of the tube (measuring the hotter glass); no stirring; the substance is impure.', '1+1'),
     P(2, 3, r'提出兩項改善這個實驗的方法。', r'Suggest two improvements to the experiment.',
       r'任何兩項：把試管放在水浴中加熱；以較慢速率加熱；不斷攪拌；溫度計玻璃泡放在物質中央、不接觸試管。',
       r'Any two: heat the tube in a water bath; heat more slowly; stir continuously; place the thermometer bulb in the middle of the substance, not touching the tube.', '1+1')],
    **figs(sk, pts, 15, 0, 120, yt=[(70, 6.33)])))

# CQ20 難：電熱水壺
m0, Pk = 1.0, 2000
t1 = m0 * CW * 80 / Pk / 60
mb = Pk * 180 / LV
pts = [(0, 20), (t1, 100), (t1 + 3, 100), (t1 + 4, 88), (t1 + 6, 74), (t1 + 9, 62), (t1 + 13, 53)]
Q.append(sq(3,
    r'一個 2000 W 的電熱水壺盛着 1.0 kg、20 °C 的水。接通電源後，水被加熱至沸騰；水沸騰了 3.0 min 後電熱水壺才關掉，之後水在空氣中冷卻。水溫隨時間的變化如下圖。假設電熱水壺接通時沒有能量損失。' + '\\\\' + GIVEN_ZH,
    r'A 2000 W electric kettle contains 1.0 kg of water at 20 °C. When switched on, the water is heated to boiling; it boils for 3.0 min before the kettle switches off, and the water then cools in air. The graph shows the water temperature against time. Assume no energy loss while the kettle is on.' + '\\\\' + GIVEN_EN,
    [P(2, 3, r'求水被加熱至 100 °C 所需的時間。', r'Find the time taken to heat the water to 100 °C.',
       r'$t=\dfrac{1.0\times4200\times80}{2000}$ (1M) $=%s$ s (1A)' % g(t1 * 60), r'$t=\dfrac{1.0\times4200\times80}{2000}$ (1M) $=%s$ s (1A)' % g(t1 * 60), '1M+1A'),
     P(2, 3, r'求水沸騰期間變成水蒸氣的質量。', r'Find the mass of water turned into steam during boiling.',
       r'$2000\times180=m\times2.26\times10^6$ (1M)；$m=%s$ kg (1A)' % sf(mb, 3), r'$2000\times180=m\times2.26\times10^6$ (1M); $m=%s$ kg (1A)' % sf(mb, 3), '1M+1A'),
     P(2, 3, r'描述並解釋電熱水壺關掉後線圖的形狀。', r'Describe and explain the shape of the graph after the kettle switches off.',
       r'溫度下降，但下降得愈來愈慢 (1)；水與周圍的溫度差愈來愈小，散失能量的速率減小 (1)。', r'The temperature falls, more and more slowly (1); as the temperature difference with the surroundings decreases, the rate of energy loss decreases (1).', '1+1')],
    **figs(sk, pts, t1 + 14, 0, 110, yt=[(100, None)], xt=[(t1, sf(t1, 2)), (t1 + 3, sf(t1 + 3, 2))])))

# ---- curve S ----
P1, t = 30, 5.0
Q.append(s(1, 2, 3,
    r'一個 30 W 的電熱器加熱一些固體。由加熱曲線得知，熔解的平線歷時 5.0 min。假設沒有能量損失，求物質熔解時吸收的能量。',
    r'A 30 W heater heats some solid. From the heating curve, the flat part for melting lasts 5.0 min. Assuming no energy loss, find the energy absorbed by the substance while melting.',
    r'$E=Pt=30\times5.0\times60$ (1M) $=%s$ J (1A)' % g(P1 * t * 60), r'$E=Pt=30\times5.0\times60$ (1M) $=%s$ J (1A)' % g(P1 * t * 60)))

Q.append(s(1, 2, 3,
    r'某物質的加熱曲線中，液態部分由 40 °C 升至 70 °C。物質的質量是 0.20 kg，液態時的比熱容量是 2500 J kg$^{-1}$ °C$^{-1}$。求物質在這部分吸收的能量。',
    r'On the heating curve of a substance, the liquid part rises from 40 °C to 70 °C. The mass is 0.20 kg and the specific heat capacity in the liquid state is 2500 J kg$^{-1}$ °C$^{-1}$. Find the energy absorbed in this part.',
    r'$Q=mc\Delta T=0.20\times2500\times(70-40)$ (1M) $=%s$ J (1A)' % g(0.2 * 2500 * 30), r'$Q=mc\Delta T=0.20\times2500\times(70-40)$ (1M) $=%s$ J (1A)' % g(0.2 * 2500 * 30)))

Q.append(s(1, 2, 3,
    r'0.12 kg 的液態硬脂酸冷卻時，冷卻曲線在 69 °C 有一段平線。硬脂酸的熔解比潛熱 = $2.0\times10^5$ J kg$^{-1}$。求在這段平線期間硬脂酸放出的能量。',
    r'0.12 kg of liquid stearic acid cools and its cooling curve has a flat part at 69 °C. Specific latent heat of fusion of stearic acid = $2.0\times10^5$ J kg$^{-1}$. Find the energy released during this flat part.',
    r'$Q=ml_f=0.12\times2.0\times10^5$ (1M) $=%s$ J (1A)' % sci(0.12 * 2e5, 2), r'$Q=ml_f=0.12\times2.0\times10^5$ (1M) $=%s$ J (1A)' % sci(0.12 * 2e5, 2)))

Q.append(s(1, 2, 3,
    r'0.15 kg 的某固體的溫度–能量線圖中，熔解的平線由 $E=12$ kJ 延伸至 $E=30$ kJ。求該物質的熔解比潛熱。',
    r'On the temperature–energy graph of 0.15 kg of a solid, the flat part for melting extends from $E=12$ kJ to $E=30$ kJ. Find the specific latent heat of fusion of the substance.',
    r'$l_f=\dfrac{(30-12)\times10^3}{0.15}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(18e3 / 0.15, 2), r'$l_f=\dfrac{(30-12)\times10^3}{0.15}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(18e3 / 0.15, 2)))

Q.append(s(2, 2, 3,
    r'以一個 500 W 的浸沒式電熱器加熱 0.30 kg、0 °C 的碎冰。假設沒有能量損失，加熱曲線中 0 °C 的平線歷時多久？冰的熔解比潛熱 = $3.34\times10^5$ J kg$^{-1}$。',
    r'0.30 kg of crushed ice at 0 °C is heated by a 500 W immersion heater. Assuming no energy loss, how long does the flat part at 0 °C on the heating curve last? Specific latent heat of fusion of ice = $3.34\times10^5$ J kg$^{-1}$.',
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.30\times3.34\times10^5}{500}$ (1M) $=%s$ s（約 %s min）(1A)' % (sf(0.3 * LF / 500, 3), sf(0.3 * LF / 500 / 60, 3)),
    r'$t=\dfrac{ml_f}{P}=\dfrac{0.30\times3.34\times10^5}{500}$ (1M) $=%s$ s (about %s min) (1A)' % (sf(0.3 * LF / 500, 3), sf(0.3 * LF / 500 / 60, 3))))

Q.append(s(2, 2, 3,
    r'以一個功率恆定的電熱器加熱某固體，加熱曲線中熔解的平線歷時 3.0 min，沸騰的平線歷時 12.5 min。該物質的熔解比潛熱是 $1.1\times10^5$ J kg$^{-1}$。假設沒有能量損失，求它的汽化比潛熱。',
    r'A solid is heated by a heater of constant power. On the heating curve the melting flat part lasts 3.0 min and the boiling flat part lasts 12.5 min. The specific latent heat of fusion is $1.1\times10^5$ J kg$^{-1}$. Assuming no energy loss, find the specific latent heat of vaporization.',
    r'$l\propto t$ (1M)；$l_v=1.1\times10^5\times\dfrac{12.5}{3.0}=%s$ J kg$^{-1}$ (1A)' % sci(1.1e5 * 12.5 / 3, 3), r'$l\propto t$ (1M); $l_v=1.1\times10^5\times\dfrac{12.5}{3.0}=%s$ J kg$^{-1}$ (1A)' % sci(1.1e5 * 12.5 / 3, 3)))

Q.append(s(2, 2, 3,
    r'0.40 kg 的某固體以一個 60 W 的電熱器加熱，加熱曲線中固態部分在 2.0 min 內上升了 18 °C。假設沒有能量損失，求該物質在固態時的比熱容量。',
    r'0.40 kg of a solid is heated by a 60 W heater. On the heating curve the solid part rises by 18 °C in 2.0 min. Assuming no energy loss, find the specific heat capacity of the solid.',
    r'$60\times120=0.40\times c\times18$ (1M)；$c=%s$ J kg$^{-1}$ °C$^{-1}$ (1A)' % g(60 * 120 / (0.4 * 18)), r'$60\times120=0.40\times c\times18$ (1M); $c=%s$ J kg$^{-1}$ °C$^{-1}$ (1A)' % g(60 * 120 / (0.4 * 18))))

Q.append(s(2, 2, 3,
    r'0.25 kg 的某物質在液態時的比熱容量為 1800 J kg$^{-1}$ °C$^{-1}$。以一個 75 W 的電熱器加熱，液態部分由 45 °C 升至 95 °C 需時多久？（假設沒有能量損失）',
    r'The specific heat capacity of 0.25 kg of a substance in the liquid state is 1800 J kg$^{-1}$ °C$^{-1}$. When heated by a 75 W heater, how long does the liquid take to rise from 45 °C to 95 °C? (Assume no energy loss.)',
    r'$75t=0.25\times1800\times50$ (1M)；$t=%s$ s $=%s$ min (1A)' % (g(0.25 * 1800 * 50 / 75), g(0.25 * 1800 * 50 / 75 / 60)), r'$75t=0.25\times1800\times50$ (1M); $t=%s$ s $=%s$ min (1A)' % (g(0.25 * 1800 * 50 / 75), g(0.25 * 1800 * 50 / 75 / 60))))

Q.append(s(2, 2, 3,
    r'冷凍格以 25 W 的恆定速率從 0.30 kg、0 °C 的水移走能量。水的冷卻曲線在 0 °C 的平線歷時多久？冰的熔解比潛熱 = $3.34\times10^5$ J kg$^{-1}$。',
    r'A freezer removes energy from 0.30 kg of water at 0 °C at a constant rate of 25 W. How long does the flat part at 0 °C on the cooling curve last? Specific latent heat of fusion of ice = $3.34\times10^5$ J kg$^{-1}$.',
    r'$t=\dfrac{0.30\times3.34\times10^5}{25}$ (1M) $=%s$ s（約 %s min）(1A)' % (sci(0.3 * LF / 25, 3), sf(0.3 * LF / 25 / 60, 3)), r'$t=\dfrac{0.30\times3.34\times10^5}{25}$ (1M) $=%s$ s (about %s min) (1A)' % (sci(0.3 * LF / 25, 3), sf(0.3 * LF / 25 / 60, 3))))

Q.append(s(2, 2, 3,
    r'0.40 kg 的某固體以穩定的速率加熱，熔解比潛熱為 $1.5\times10^5$ J kg$^{-1}$。點 M 位於加熱曲線中熔解平線的正中間。在 M 時有多少固體已熔解？由開始熔解至 M，物質吸收了多少能量？',
    r'0.40 kg of a solid is heated at a steady rate; its specific latent heat of fusion is $1.5\times10^5$ J kg$^{-1}$. Point M is exactly in the middle of the melting flat part of the heating curve. How much solid has melted at M? How much energy has been absorbed from the start of melting to M?',
    r'加熱速率穩定，平線中間即熔了一半：0.20 kg (1A)；$E=0.20\times1.5\times10^5=%s$ J (1A)' % sci(0.2 * 1.5e5, 2), r'At a steady rate, the middle of the flat part means half has melted: 0.20 kg (1A); $E=0.20\times1.5\times10^5=%s$ J (1A)' % sci(0.2 * 1.5e5, 2)))

Q.append(s(2, 2, 3,
    r'0.050 kg 的某液體以一個 40 W 的電熱器加熱，加熱曲線中沸騰的平線歷時 8.0 min。假設沒有能量損失，求該液體的汽化比潛熱。',
    r'0.050 kg of a liquid is heated by a 40 W heater. On the heating curve the boiling flat part lasts 8.0 min. Assuming no energy loss, find the specific latent heat of vaporization of the liquid.',
    r'$40\times480=0.050\,l_v$ (1M)；$l_v=%s$ J kg$^{-1}$ (1A)' % sci(40 * 480 / 0.05, 3), r'$40\times480=0.050\,l_v$ (1M); $l_v=%s$ J kg$^{-1}$ (1A)' % sci(40 * 480 / 0.05, 3)))

Q.append(s(3, 3, 4,
    r'0.20 kg 的某固體以一個 120 W 的電熱器加熱。加熱曲線顯示：熔解的平線由 $t=2$ min 至 $t=7$ min，沸騰的平線由 $t=15$ min 至 $t=40$ min。假設沒有能量損失，求 $\dfrac{l_v}{l_f}$ 及汽化比潛熱 $l_v$。',
    r'0.20 kg of a solid is heated by a 120 W heater. The heating curve shows the melting flat part from $t=2$ min to $t=7$ min and the boiling flat part from $t=15$ min to $t=40$ min. Assuming no energy loss, find $\dfrac{l_v}{l_f}$ and the specific latent heat of vaporization $l_v$.',
    r'$\dfrac{l_v}{l_f}=\dfrac{40-15}{7-2}=%s$ (1A)；$120\times(25\times60)=0.20\,l_v$ (1M)；$l_v=%s$ J kg$^{-1}$ (1A)' % (g(25 / 5), sci(120 * 1500 / 0.2, 2)),
    r'$\dfrac{l_v}{l_f}=\dfrac{40-15}{7-2}=%s$ (1A); $120\times(25\times60)=0.20\,l_v$ (1M); $l_v=%s$ J kg$^{-1}$ (1A)' % (g(25 / 5), sci(120 * 1500 / 0.2, 2))))

m, lpb, Ph, th_ = 0.20, 2.5e4, 50, 120
Q.append(s(3, 3, 4,
    r'0.20 kg 已在熔點 327 °C 的鉛以一個 50 W 的電熱器加熱，熔解的平線歷時 2.0 min。鉛的熔解比潛熱 = $2.5\times10^4$ J kg$^{-1}$。求熔解期間鉛向周圍散失能量的平均速率。',
    r'0.20 kg of lead already at its melting point of 327 °C is heated by a 50 W heater, and the melting flat part lasts 2.0 min. Specific latent heat of fusion of lead = $2.5\times10^4$ J kg$^{-1}$. Find the average rate at which the lead loses energy to the surroundings during melting.',
    r'供應 $50\times120=%s$ J；所需 $0.20\times2.5\times10^4=%s$ J (1M)；散失 $%s$ J (1M)；速率 $=\dfrac{%s}{120}=%s$ W (1A)' % (g(Ph * th_), g(m * lpb), g(Ph * th_ - m * lpb), g(Ph * th_ - m * lpb), sf((Ph * th_ - m * lpb) / th_, 3)),
    r'Supplied $50\times120=%s$ J; needed $0.20\times2.5\times10^4=%s$ J (1M); lost $%s$ J (1M); rate $=\dfrac{%s}{120}=%s$ W (1A)' % (g(Ph * th_), g(m * lpb), g(Ph * th_ - m * lpb), g(Ph * th_ - m * lpb), sf((Ph * th_ - m * lpb) / th_, 3))))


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
    assert (cnt[('states', 'MC')], cnt[('states', 'SQ')], cnt[('states', 'S')]) == (17, 10, 7), cnt
    assert (cnt[('curve', 'MC')], cnt[('curve', 'SQ')], cnt[('curve', 'S')]) == (33, 20, 13), cnt
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 4, ans
    return dd, ans


_selfcheck()
