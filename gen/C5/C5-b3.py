# C5 新題 批次 C5-b3：波的衍射（diff）＋波的干涉（interf）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'diff': {'zh': '波的衍射', 'en': 'Diffraction of waves'},
    'interf': {'zh': '波的干涉', 'en': 'Interference of waves'},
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


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = float(sf(x / 10 ** e, n))
    if m >= 10:
        e += 1
    return r'%s\times10^{%d}' % (sf(x / 10 ** e, n), e)


def near(a, b):
    return abs(a - b) < 1e-9


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
BAR = r'line width=2.2pt'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below', tick=True):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab)
    if tick:
        s += r'\draw[gray] (%.3f,%.3f) -- ++(0,0.3) (%.3f,%.3f) -- ++(0,0.3);' % (x1, y, x2, y)
    return s


def dimv(x, y1, y2, lab=None, pos='right'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x, y1, x, y2)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


LB = {
    'zh': {'bar': '障礙物', 'brk': '防波堤', 'boat': '小艇', 'sea': '海', 'harb': '海港', 'wave': '水波',
           'tx': '發射站', 'hill': '山', 'house': '村屋', 'spk': '揚聲器', 'nts': '（不按比例）', 'dis': '位移',
           'time': '時間', 'fromS1': '單獨由 S$_1$ 產生的波', 'fromS2': '單獨由 S$_2$ 產生的波', 'mic': '咪高峰'},
    'en': {'bar': 'barrier', 'brk': 'breakwater', 'boat': 'boat', 'sea': 'sea', 'harb': 'harbour', 'wave': 'water waves',
           'tx': 'transmitter', 'hill': 'hill', 'house': 'house', 'spk': 'loudspeaker', 'nts': '(not to scale)', 'dis': 'displacement',
           'time': 'time', 'fromS1': 'wave from S$_1$ alone', 'fromS2': 'wave from S$_2$ alone', 'mic': 'microphone'},
}


def gapcore(gap, lam, nin=3, mode=None, nout=4, H=2.0, lamout=None, arrow=True, edge=False, arc=80):
    """直線水波由左向右射向障礙物（x=0）上的缺口。mode: None / 'narrow' / 'wide' / 'edge' / 'straight'."""
    lo = lamout or lam
    s = ''
    # 障礙物
    if edge:
        s += r'\draw[%s] (0,%.3f) -- (0,0);' % (BAR, -H)
    else:
        s += r'\draw[%s] (0,%.3f) -- (0,%.3f) (0,%.3f) -- (0,%.3f);' % (BAR, -H, -gap / 2, gap / 2, H)
    # 入射波陣面
    for k in range(1, nin + 1):
        x = -k * lam
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, -H + 0.1, x, H - 0.1)
    if arrow:
        ya = -H + 0.45
        s += ray(-nin * lam - 0.45, ya, -0.25, ya)
    s += r'\begin{scope}\clip (0.03,%.3f) rectangle (%.3f,%.3f);' % (-H, nout * lo + 0.1, H)
    if mode == 'narrow':
        for k in range(1, nout + 1):
            r = k * lo
            s += r'\draw[thick] (%.3f,%.3f) arc[start angle=%d,end angle=%d,radius=%.3f];' % (
                r * math.cos(math.radians(-arc)), r * math.sin(math.radians(-arc)), -arc, arc, r)
    elif mode == 'wide':
        for k in range(1, nout + 1):
            r = k * lo
            g = gap / 2
            s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (r, -g, r, g)
            s += r'\draw[thick] (%.3f,%.3f) arc[start angle=0,end angle=55,radius=%.3f];' % (r, g, r)
            s += r'\draw[thick] (%.3f,%.3f) arc[start angle=0,end angle=-55,radius=%.3f];' % (r, -g, r)
    elif mode == 'edge':
        for k in range(1, nout + 1):
            r = k * lo
            s += r'\draw[thick] (%.3f,0) -- (%.3f,%.3f);' % (r, r, H - 0.1)
            s += r'\draw[thick] (%.3f,0) arc[start angle=0,end angle=-75,radius=%.3f];' % (r, r)
    elif mode == 'straight':
        for k in range(1, nout + 1):
            r = k * lo
            s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (r, -gap / 2, r, gap / 2)
    s += r'\end{scope}'
    return s


def gapfig(L, gap, lam, nin=3, mode=None, nout=4, H=2.0, lamout=None, dimlam=None, dimgap=None, extra='', edge=False,
           barlab=True, dimout=None, arc=80):
    s = PIC + gapcore(gap, lam, nin, mode, nout, H, lamout, edge=edge, arc=arc)
    if barlab:
        if edge:
            s += r'\node[below,inner sep=2pt] at (0,%.3f) {%s};' % (-H, LB[L]['bar'])
        else:
            s += r'\node[above,inner sep=2pt] at (0,%.3f) {%s};' % (H, LB[L]['bar'])
    if dimlam:
        s += dimh(-2 * lam, -lam, -H - 0.3, dimlam)
    if dimgap:
        s += r'\draw[gray] (0,%.3f) -- (0.75,%.3f) (0,%.3f) -- (0.75,%.3f);' % (gap / 2, gap / 2, -gap / 2, -gap / 2)
        s += dimv(0.6, -gap / 2, gap / 2, dimgap)
    if dimout:
        k1, k2, lab = dimout
        lo = lamout or lam
        s += r'\draw[dashed,gray] (0,0) -- (%.3f,0);' % (k2 * lo + 0.3)
        y = -0.45
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (k1 * lo, y, k2 * lo, y)
        s += r'\node[below,fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % ((k1 + k2) / 2 * lo, y - 0.05, lab)
    return s + extra + END


def gap4(L, gap, lam, kinds, nout=3, H=1.4):
    """四格 A–D，每格一個缺口衍射圖。kinds: [(mode, lamout因子)]。"""
    s = PIC
    for i, (mode, fac) in enumerate(kinds):
        x0 = i * 3.7
        s += r'\begin{scope}[shift={(%.2f,0)}]' % (x0 + 1.4)
        s += gapcore(gap, lam, 2, mode, nout, H, lam * fac, arrow=False)
        s += r'\end{scope}'
        s += r'\node[font=\bfseries] at (%.2f,%.2f) {%s};' % (x0 + 1.4, -H - 0.4, 'ABCD'[i])
    s += r'\draw[thick,-{Stealth[length=2.2mm]}] (-0.3,%.2f) -- (0.4,%.2f);' % (H + 0.3, H + 0.3)
    s += r'\node[right,font=\footnotesize] at (0.45,%.2f) {%s};' % (H + 0.3, {'zh': '入射方向', 'en': 'direction of incident waves'}[L])
    return s + END


def gap2(L, gap1, gap2_, lam, modes, labs=('X', 'Y'), nout=3, H=1.6):
    s = PIC
    for i, (g, m) in enumerate(zip((gap1, gap2_), modes)):
        x0 = i * 5.0
        s += r'\begin{scope}[shift={(%.2f,0)}]' % (x0 + 2.0)
        s += gapcore(g, lam, 3, m, nout, H, arrow=(i == 0))
        s += r'\end{scope}'
        s += r'\node at (%.2f,%.2f) {%s};' % (x0 + 2.0, -H - 0.4, {'zh': '圖 ' + labs[i], 'en': 'Figure ' + labs[i]}[L])
    return s + END


def src(x, y, lab, pos='below'):
    return r'\fill (%.3f,%.3f) circle (2pt); \node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)


def speaker(x, y, lab=None, pos='left', face='right'):
    """揚聲器符號：小長方形＋喇叭，面向右。"""
    s = r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.32, y - 0.17, x - 0.08, y + 0.17)
    s += r'\draw[thick,fill=white] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
        x - 0.08, y - 0.17, x + 0.15, y - 0.36, x + 0.15, y + 0.36, x - 0.08, y + 0.17)
    if lab:
        s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, x - 0.32, y, lab)
    return s


def distfig(L, l1, l2, kind='dot', P='P', n1='S$_1$', n2='S$_2$', extra='', y1=1.3, y2=-1.3, px=5.6, py=-0.6, note=True):
    s = PIC
    if kind == 'dot':
        s += src(0, y1, n1, 'left') + src(0, y2, n2, 'left')
        a1, a2 = (0, y1), (0, y2)
    else:
        s += speaker(0, y1, n1) + speaker(0, y2, n2)
        a1, a2 = (0.15, y1), (0.15, y2)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,sloped] {%s};' % (a1[0], a1[1], px, py, l1)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below,sloped] {%s};' % (a2[0], a2[1], px, py, l2)
    s += r'\fill (%.3f,%.3f) circle (2pt); \node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (px, py, px, py, P)
    if note:
        s += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (px / 2, min(y2, py) - 0.9, LB[L]['nts'])
    return s + extra + END


def inter(d, r1, r2):
    """S1=(-d/2,0)、S2=(d/2,0)；與兩者距離 r1、r2 的點（y>0）。"""
    x = (r1 ** 2 - r2 ** 2) / (2 * d)
    y2 = r1 ** 2 - (x + d / 2) ** 2
    assert y2 > 0, (d, r1, r2)
    return x, math.sqrt(y2)


def twosrc(L, dl, pts, N=5, anti=False, lam=0.9, W=4.4, H=3.9, extra=''):
    """兩點波源某一刻的波峰（實線）與波谷（虛線），只畫上半面。dl = 波源距離（以 λ 計）；pts: [(標籤, r1/λ, r2/λ, 方位)]。"""
    d = dl * lam
    s = PIC + r'\begin{scope}\clip (%.3f,0) rectangle (%.3f,%.3f);' % (-W, W, H)
    for j, xs in enumerate((-d / 2, d / 2)):
        sh = 0.5 if (anti and j == 1) else 0.0
        for k in range(1, N + 1):
            rc = (k - sh) * lam
            rt = (k - 0.5 - sh) * lam
            if rc > 0:
                s += r'\draw[thick] (%.3f,0) circle (%.3f);' % (xs, rc)
            if rt > 0:
                s += r'\draw[thick,dashed] (%.3f,0) circle (%.3f);' % (xs, rt)
    s += r'\end{scope}'
    s += r'\draw (%.3f,0) -- (%.3f,0);' % (-W, W)
    s += src(-d / 2, 0, 'S$_1$') + src(d / 2, 0, 'S$_2$')
    for lab, a, b, pos in pts:
        x, y = inter(d, a * lam, b * lam)
        s += r'\fill[white] (%.3f,%.3f) circle (3.4pt); \fill (%.3f,%.3f) circle (2.4pt);' % (x, y, x, y)
        s += r'\node[%s=3pt,fill=white,inner sep=0.8pt,font=\bfseries] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    s += r'\draw[thick] (-1.9,-0.85) -- ++(0.6,0); \node[right,font=\footnotesize] at (-1.25,-0.85) {%s};' % {'zh': '波峰', 'en': 'crest'}[L]
    s += r'\draw[thick,dashed] (0.4,-0.85) -- ++(0.6,0); \node[right,font=\footnotesize] at (1.05,-0.85) {%s};' % {'zh': '波谷', 'en': 'trough'}[L]
    return s + extra + END


def res4(L, specs):
    """四幅結果線圖 A–D。specs: [(振幅格數, 相位)]，相位以周期計。"""
    s = PIC
    W, sc = 2.6, 0.32
    for i, (A, ph) in enumerate(specs):
        x0 = i * 3.6
        s += r'\draw[-{Stealth[length=1.4mm]}] (%.2f,0) -- (%.2f,0) node[right,font=\scriptsize] {$t$};' % (x0, x0 + W + 0.2)
        s += r'\draw[-{Stealth[length=1.4mm]}] (%.2f,-1.2) -- (%.2f,1.3) node[above,font=\scriptsize] {$s$};' % (x0, x0)
        for v in (1, 2, 3):
            s += r'\draw (%.2f,%.3f) -- ++(0.08,0) (%.2f,%.3f) -- ++(0.08,0);' % (x0 - 0.04, v * sc, x0 - 0.04, -v * sc)
        s += r'\node[left,font=\scriptsize] at (%.2f,%.3f) {3}; \node[left,font=\scriptsize] at (%.2f,%.3f) {$-3$};' % (x0, 3 * sc, x0, -3 * sc)
        pts = ' -- '.join('(%.3f,%.3f)' % (x0 + W * t / 60, A * sc * math.sin(2 * math.pi * (2 * t / 60 + ph))) for t in range(61))
        s += r'\draw[thick] %s;' % pts
        s += r'\node[font=\bfseries] at (%.2f,-1.6) {%s};' % (x0 + W / 2, 'ABCD'[i])
    return s + END


def wavegraph_ticks(L, A1, A2, ph2):
    """同 wavegraph，但兩幅都有 1、2、3 刻度（單位 mm）。"""
    s = PIC
    W, sc = 5.2, 0.32
    for i, (A, ph, name) in enumerate(((A1, 0.0, 'fromS1'), (A2, ph2, 'fromS2'))):
        y0 = -i * 3.3
        s += r'\draw[-{Stealth[length=1.6mm]}] (0,%.3f) -- (%.3f,%.3f) node[right,font=\footnotesize] {%s};' % (y0, W + 0.3, y0, LB[L]['time'])
        s += r'\draw[-{Stealth[length=1.6mm]}] (0,%.3f) -- (0,%.3f) node[above,font=\footnotesize] {%s / mm};' % (y0 - 1.15, y0 + 1.2, LB[L]['dis'])
        for v in (1, 2, 3):
            s += r'\draw (-0.05,%.3f) -- (0.05,%.3f) (-0.05,%.3f) -- (0.05,%.3f);' % (y0 + v * sc, y0 + v * sc, y0 - v * sc, y0 - v * sc)
        s += r'\node[left,font=\scriptsize] at (0,%.3f) {3}; \node[left,font=\scriptsize] at (0,%.3f) {$-3$};' % (y0 + 3 * sc, y0 - 3 * sc)
        pts = ' -- '.join('(%.3f,%.3f)' % (W * t / 80, y0 + A * sc * math.sin(2 * math.pi * (2 * t / 80 + ph))) for t in range(81))
        s += r'\draw[thick] %s;' % pts
        s += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (W * 0.55, y0 + 1.05, LB[L][name])
    return s + END


def table(L, rows, hw=2.6, cw=1.5):
    ncol = len(rows[0][1]) + 1
    rh = 0.62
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


def harbour(L):
    t = LB[L]
    lam, gap = 0.55, 0.9
    s = PIC + gapcore(gap, lam, 4, None, H=2.2)
    s += r'\node[above,inner sep=2pt] at (0,2.2) {%s};' % t['brk']
    s += r'\node at (-1.4,-2.55) {%s}; \node at (2.0,-2.55) {%s};' % (t['sea'], t['harb'])
    # 小艇在防波堤後面（陰影區）
    s += r'\draw[thick,fill=white] (1.2,1.35) -- (1.9,1.35) -- (1.75,1.1) -- (1.35,1.1) -- cycle; \node[right] at (1.95,1.25) {%s B};' % t['boat']
    s += r'\fill (1.6,0) circle (1.6pt) node[below right,inner sep=2pt] {A};'
    s += r'\draw[dashed,gray] (0,%.3f) -- (3.0,%.3f) (0,%.3f) -- (3.0,%.3f);' % (gap / 2, gap / 2, -gap / 2, -gap / 2)
    return s + END


def hill(L):
    t = LB[L]
    s = PIC
    s += r'\draw (-0.5,0) -- (8.5,0);'
    s += r'\draw[thick] (0.5,0) -- (0.8,2.0) -- (1.1,0) (0.62,0.8) -- (0.98,0.8) (0.71,1.4) -- (0.89,1.4);'
    s += r'\node[below] at (0.8,0) {%s};' % t['tx']
    s += r'\draw[thick,fill=gray!20] (2.6,0) .. controls (3.6,2.6) and (4.6,2.6) .. (5.6,0);'
    s += r'\node at (4.1,0.7) {%s};' % t['hill']
    s += r'\draw[thick,fill=white] (6.4,0) rectangle (7.2,0.6); \draw[thick] (6.3,0.6) -- (6.8,1.0) -- (7.3,0.6);'
    s += r'\node[below] at (6.8,0) {%s};' % t['house']
    return s + END


def extline(L, dlab, P='P', Q=None):
    """S1、S2 及其連線延長線上的點 P（P 在 S2 外側）。"""
    s = PIC + src(0, 0, 'S$_1$') + src(2.2, 0, 'S$_2$')
    s += r'\draw[thick] (0,0) -- (2.2,0); \draw[dashed] (2.2,0) -- (7.0,0);'
    s += r'\fill (4.6,0) circle (2pt) node[below,inner sep=3pt] {%s};' % P
    if Q:
        s += r'\fill (6.4,0) circle (2pt) node[below,inner sep=3pt] {%s};' % Q
    s += r'\draw[gray] (0,0.15) -- (0,0.75) (2.2,0.15) -- (2.2,0.75);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0.6) -- (2.2,0.6) node[midway,above,inner sep=2pt] {%s};' % dlab
    return s + END


def stack(a, b, dy):
    """把兩幅圖上下合併成一幅（b 向下移 dy）。"""
    ia = a[len(PIC):-len(END)]
    ib = b[len(PIC):-len(END)]
    return PIC + ia + r'\begin{scope}[shift={(0,%.2f)}]' % (-dy) + ib + r'\end{scope}' + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目建構 ----------------
CHECK = []
Q = []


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


def mcfig(topic, diff, zh, en, letter, why_zh, why_en, **kw):
    """選項是圖 A–D 的 MC。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter, 'opts': ['A', 'B', 'C', 'D'],
         'optfig': True, 'why_zh': why_zh, 'why_en': why_en}
    d.update(kw)
    Q.append(d)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def cmv(x, n=2):
    return sf(x, n)


VU = r'cm s$^{-1}$'
# @@BODY@@
# =====================================================================
# 衍射 MC（17）
# =====================================================================
T = 'diff'

# D-MC1 易：選圖（缺口與波長相若）
mcfig(T, 1,
    r'直線水波射向障礙物上的一個缺口，缺口闊度與水波的波長相若。下列哪一幅圖最能表示水波通過缺口後的波陣面？（各圖中左邊為入射波陣面。）',
    r'Straight water waves are incident on a gap in a barrier. The width of the gap is about the same as the wavelength. Which diagram best shows the wavefronts after the waves pass through the gap? (The incident wavefronts are on the left in each diagram.)',
    'C',
    r'缺口闊度與波長相若時衍射明顯，水波通過後成為以缺口為中心的圓弧形波陣面；衍射前後波速和頻率不變，所以波長（相鄰波陣面的距離）不變。A：波長變短；B：沒有衍射，水波只直線前進；D：波長變長。',
    r'When the gap width is about the same as the wavelength, diffraction is significant and the waves spread out as circular arcs centred at the gap. The speed and frequency are unchanged, so the wavelength (spacing of wavefronts) is unchanged. A: wavelength shortened; B: no spreading at all; D: wavelength lengthened.',
    **figs(gap4, 0.5, 0.5, [('narrow', 0.6), ('straight', 1.0), ('narrow', 1.0), ('narrow', 1.5)]))

# D-MC2 易：衍射後波陣面距離
lam = 1.2
Q_ = 3 * lam
mc(T, 1,
    r'波長為 1.2 cm 的直線水波通過一個窄缺口後發生衍射，如下圖所示。沿缺口的中線量度，衍射後第 1 個波陣面與第 4 個波陣面相距多少？',
    r'Straight water waves of wavelength 1.2 cm diffract after passing through a narrow gap, as shown. Measured along the centre line of the gap, what is the distance between the 1st and the 4th diffracted wavefronts?',
    sf(Q_, 2) + ' cm', [sf(4 * lam, 2) + ' cm', sf(2 * lam, 2) + ' cm', sf(lam, 2) + ' cm'], 'B',
    r'衍射不改變波長，相鄰波陣面仍相距 1.2 cm。第 1 至第 4 個波陣面之間有 3 個間距：$3\times1.2=%s$ cm。A：誤當作 4 個間距；C：誤當作 2 個間距；D：只是一個波長。' % sf(Q_, 2),
    r'Diffraction does not change the wavelength, so adjacent wavefronts are still 1.2 cm apart. From the 1st to the 4th wavefront there are 3 spacings: $3\times1.2=%s$ cm. A: 4 spacings counted; C: 2 spacings; D: just one wavelength.' % sf(Q_, 2),
    **figs(gapfig, 0.55, 0.55, 3, 'narrow', 4, H=2.1, dimlam='1.2 cm'))

# D-MC3 易：繞過障礙物邊緣
mc(T, 1,
    r'直線水波經過一塊障礙物的邊緣時，部分水波繞到障礙物後面的「陰影」區域。下列哪一項改變會令水波繞進陰影區域的程度更明顯？',
    r'When straight water waves pass the edge of a barrier, some of the waves bend into the "shadow" region behind the barrier. Which of the following changes would make the waves bend into the shadow region more noticeably?',
    ('降低起波器的頻率', 'lowering the frequency of the vibrator'),
    [('提高起波器的頻率', 'raising the frequency of the vibrator'),
     ('增大水波的振幅', 'increasing the amplitude of the waves'),
     ('把障礙物加長', 'making the barrier longer')], 'A',
    r'波長越長，衍射越明顯。水深不變時波速不變，$\lambda=\dfrac{v}{f}$，降低頻率令波長增長。B 令波長變短；C 振幅與衍射程度無關；D 障礙物長度不影響邊緣的衍射。',
    r'The longer the wavelength, the more noticeable the diffraction. With the depth unchanged the speed is constant, and $\lambda=\dfrac{v}{f}$, so lowering the frequency increases the wavelength. B shortens the wavelength; C: amplitude does not affect diffraction; D: the length of the barrier does not affect diffraction at its edge.',
    **figs(gapfig, 0, 0.55, 3, 'edge', 4, H=2.0, edge=True))

# D-MC4 中：哪一個頻率衍射最明顯
v, g = 15.0, 3.0
fs = [5, 10, 20, 30]
lams = [v / f for f in fs]
mc(T, 2,
    r'在水波槽中，水波的波速為 15 cm s$^{-1}$。直線水波射向一個闊 3.0 cm 的缺口。起波器的頻率用以下哪一個數值時，衍射最明顯？',
    r'In a ripple tank, the speed of water waves is 15 cm s$^{-1}$. Straight water waves are incident on a gap 3.0 cm wide. At which of the following frequencies of the vibrator is the diffraction most noticeable?',
    '5 Hz', ['10 Hz', '20 Hz', '30 Hz'], 'A',
    r'$\lambda=\dfrac{v}{f}$：5 Hz、10 Hz、20 Hz、30 Hz 的波長分別為 %s cm、%s cm、%s cm、%s cm。5 Hz 時波長等於缺口闊度，衍射最明顯。頻率越高，波長越短，衍射越不明顯。' % tuple(sf(x, 2) for x in lams),
    r'$\lambda=\dfrac{v}{f}$: the wavelengths at 5 Hz, 10 Hz, 20 Hz and 30 Hz are %s cm, %s cm, %s cm and %s cm. At 5 Hz the wavelength equals the gap width, so diffraction is most noticeable. A higher frequency gives a shorter wavelength and less diffraction.' % tuple(sf(x, 2) for x in lams))
assert near(lams[0], g)

# D-MC5 中：判斷題
mc(T, 2,
    r'直線水波通過一個缺口後發生衍射。下列哪些敘述正確？\\(1) 離缺口越遠，衍射波的振幅越小。\\(2) 只有缺口闊度小於波長時才會發生衍射。\\(3) 衍射波的波速與入射波的相同。',
    r'Straight water waves diffract after passing through a gap. Which of the following statements are correct?\\(1) The amplitude of the diffracted waves decreases with distance from the gap.\\(2) Diffraction occurs only when the gap width is smaller than the wavelength.\\(3) The diffracted waves travel at the same speed as the incident waves.',
    st('13'), [st('12'), st('23'), st('123')], 'C',
    r'(1) 正確：能量向外散開，分佈在越來越大的範圍，振幅漸減。(2) 錯誤：任何闊度的缺口都會令波衍射，只是缺口闊度與波長相若（或較小）時衍射才明顯。(3) 正確：水深不變，波速不變。',
    r'(1) Correct: the energy spreads over a larger and larger region, so the amplitude decreases. (2) Wrong: waves diffract through gaps of any width; diffraction is only noticeable when the gap width is comparable to (or smaller than) the wavelength. (3) Correct: the depth is unchanged, so the speed is unchanged.')

# D-MC6 中：闊缺口的描述
mc(T, 2,
    r'直線水波射向一個闊度約為波長 5 倍的缺口。下列哪一項最能描述水波通過缺口後的波陣面？',
    r'Straight water waves are incident on a gap whose width is about 5 times the wavelength. Which of the following best describes the wavefronts after the waves pass through the gap?',
    ('中間部分仍是直線，只在兩端稍為彎曲，波長不變', 'Mostly straight in the middle and only slightly curved at the ends; wavelength unchanged'),
    [('成為以缺口為中心的半圓形，波長不變', 'Semicircles centred at the gap; wavelength unchanged'),
     ('中間部分仍是直線，只在兩端稍為彎曲，波長變短', 'Mostly straight in the middle and only slightly curved at the ends; wavelength shortened'),
     ('完全是直線，闊度與缺口相同，波長變長', 'Completely straight with the same width as the gap; wavelength lengthened')], 'B',
    r'缺口遠比波長闊，衍射不明顯：波陣面大部分保持直線，只在邊緣稍為彎曲。衍射不改變波長。A 是窄缺口（闊度與波長相若）的情況；C、D 錯誤地改變了波長。',
    r'The gap is much wider than the wavelength, so diffraction is not significant: the wavefronts stay mostly straight and bend only slightly at the edges. Diffraction does not change the wavelength. A describes a narrow gap (width comparable to the wavelength); C and D wrongly change the wavelength.')

# D-MC7 中：無線電波繞過山
mc(T, 2,
    r'一條村落與一個無線電發射站之間隔着一座山，如下圖所示。發射站同時發出波長 1500 m 的長波及波長 3 m 的超短波。村落能清楚接收長波廣播，但超短波的訊號很弱。主要原因是',
    r'A hill lies between a village and a radio transmitter, as shown. The transmitter sends out both long waves of wavelength 1500 m and VHF waves of wavelength 3 m. The village receives the long-wave broadcast clearly, but the VHF signal is very weak. This is mainly because',
    ('長波的波長與山的大小相若，衍射明顯，能繞過山頂', 'the wavelength of the long waves is comparable to the size of the hill, so they diffract significantly over the hilltop'),
    [('長波的波速較快，能較早到達村落', 'the long waves travel faster and reach the village earlier'),
     ('長波的頻率較高，能量較大', 'the long waves have a higher frequency and carry more energy'),
     ('超短波被山折射，偏離了村落', 'the VHF waves are refracted by the hill away from the village')], 'A',
    r'兩種無線電波的波速相同。波長越長，衍射越明顯；1500 m 的長波能明顯繞過山，3 m 的超短波衍射極不明顯，村落處於「陰影」中。C：長波的頻率較低，而且衍射與能量無關。',
    r'Both radio waves travel at the same speed. A longer wavelength gives more noticeable diffraction: the 1500 m long waves bend significantly over the hill, while the 3 m VHF waves hardly diffract, leaving the village in the "shadow". C: long waves have a lower frequency, and diffraction does not depend on energy.',
    **figs(hill))

# D-MC8 中：令衍射更明顯
mc(T, 2,
    r'在水波槽中，直線水波射向一個闊 2.0 cm 的缺口，水波的波長為 0.50 cm，衍射不明顯。在不改變缺口和水深的情況下，下列哪一項做法可令衍射最明顯？',
    r'In a ripple tank, straight water waves of wavelength 0.50 cm are incident on a gap 2.0 cm wide, and the diffraction is not noticeable. Without changing the gap or the depth of water, which of the following would make the diffraction most noticeable?',
    ('把起波器的頻率減至原來的 $\\dfrac{1}{4}$', 'reducing the frequency of the vibrator to $\\dfrac{1}{4}$ of the original'),
    [('把起波器的頻率增至原來的 4 倍', 'increasing the frequency of the vibrator to 4 times the original'),
     ('把水波的振幅增至原來的 2 倍', 'doubling the amplitude of the water waves'),
     ('把起波器移近缺口', 'moving the vibrator closer to the gap')], 'D',
    r'水深不變，波速不變；頻率減至 $\dfrac{1}{4}$，波長增至 $4\times0.50=2.0$ cm，與缺口闊度相同，衍射最明顯。A 令波長變成 0.125 cm，衍射更不明顯；B、C 都不改變波長。',
    r'With the depth unchanged the speed is constant. Reducing the frequency to $\dfrac{1}{4}$ increases the wavelength to $4\times0.50=2.0$ cm, equal to the gap width, so the diffraction is most noticeable. A makes the wavelength 0.125 cm (even less diffraction); B and C do not change the wavelength.')

# D-MC9 中：由衍射波陣面求波速
tot, nw, f = 4.8, 7, 12
lam = tot / (nw - 1)
v = f * lam
mc(T, 2,
    r'起波器以 12 Hz 振動，產生的直線水波通過一個窄缺口後發生衍射。下圖顯示衍射後的 7 個波陣面（不按比例），沿中線量得第 1 個與第 7 個波陣面相距 4.8 cm。衍射波的波速是多少？',
    r'A vibrator vibrating at 12 Hz produces straight water waves which diffract after passing through a narrow gap. The figure (not to scale) shows 7 diffracted wavefronts. Along the centre line, the 1st and the 7th wavefronts are 4.8 cm apart. What is the speed of the diffracted waves?',
    sf(v, 2) + ' ' + VU, [sf(f * tot / nw, 3) + ' ' + VU, sf(f * tot, 3) + ' ' + VU, sf(f / lam, 2) + ' ' + VU], 'D',
    r'7 個波陣面之間有 6 個間距：$\lambda=\dfrac{4.8}{6}=%s$ cm；$v=f\lambda=12\times%s=%s$ cm s$^{-1}$。A：除以 7；B：把 4.8 cm 當作波長；C：把 $f$ 除以 $\lambda$。' % (sf(lam, 2), sf(lam, 2), sf(v, 2)),
    r'7 wavefronts give 6 spacings: $\lambda=\dfrac{4.8}{6}=%s$ cm; $v=f\lambda=12\times%s=%s$ cm s$^{-1}$. A: divided by 7; B: 4.8 cm taken as the wavelength; C: $f$ divided by $\lambda$.' % (sf(lam, 2), sf(lam, 2), sf(v, 2)),
    **figs(gapfig, 0.45, 0.42, 2, 'narrow', 7, H=3.1, dimout=(1, 7, '4.8 cm'), arc=70))

# D-MC10 中：比較兩圖判斷缺口
mc(T, 2,
    r'同一組直線水波分別通過缺口 X 和缺口 Y，所得的衍射圖樣如圖 X 及圖 Y 所示。下列哪一項正確？',
    r'The same straight water waves pass through gap X and gap Y separately. The diffraction patterns obtained are shown in Figure X and Figure Y. Which of the following is correct?',
    ('缺口 X 的闊度與波長相若；缺口 Y 遠比波長闊', 'Gap X has a width comparable to the wavelength; gap Y is much wider than the wavelength'),
    [('缺口 X 遠比波長闊；缺口 Y 的闊度與波長相若', 'Gap X is much wider than the wavelength; gap Y has a width comparable to the wavelength'),
     ('兩個缺口闊度相同，但通過缺口 X 的水波波長較短', 'The two gaps have the same width, but the waves through gap X have a shorter wavelength'),
     ('通過缺口 Y 的水波波速較慢', 'The waves passing through gap Y travel more slowly')], 'C',
    r'圖 X 的衍射波為半圓形，衍射明顯，表示缺口 X 的闊度與波長相若；圖 Y 的波陣面大部分是直線，表示缺口 Y 遠比波長闊。兩者是同一組水波，波長和波速都相同，所以 B、D 錯。',
    r'In Figure X the diffracted waves are semicircular (significant diffraction), so gap X is comparable to the wavelength. In Figure Y the wavefronts are mostly straight, so gap Y is much wider than the wavelength. The waves are the same, so the wavelength and speed are the same; B and D are wrong.',
    **figs(gap2, 0.5, 2.0, 0.5, ('narrow', 'wide'), nout=3, H=2.2))

# D-MC11 難：缺口在淺水區
mc(T, 3,
    r'直線水波在深水區傳播，射向一個闊度與其波長相同的缺口，衍射明顯。若把缺口附近的水變淺（缺口闊度不變），下列哪些敘述正確？\\(1) 水波的頻率不變。\\(2) 缺口處水波的波長變短。\\(3) 衍射變得較不明顯。',
    r'Straight water waves travel in deep water towards a gap whose width equals their wavelength, and the diffraction is noticeable. If the water near the gap is made shallower (gap width unchanged), which of the following statements are correct?\\(1) The frequency of the waves is unchanged.\\(2) The wavelength of the waves at the gap decreases.\\(3) The diffraction becomes less noticeable.',
    st('123'), [st('12'), st('1'), st('3')], 'D',
    r'頻率由起波器決定，不變 (1)；水變淺，波速減小，$\lambda=\dfrac{v}{f}$ 變短 (2)；缺口闊度不變而波長變短，缺口相對波長變闊，衍射較不明顯 (3)。',
    r'The frequency is set by the vibrator and is unchanged (1). In shallower water the speed decreases, so $\lambda=\dfrac{v}{f}$ decreases (2). With the same gap and a shorter wavelength, the gap is relatively wider, so diffraction is less noticeable (3).')

# D-MC12 易：衍射波的形狀
mc(T, 1,
    r'直線水波通過一個闊度與波長相若的缺口。通過缺口後的波陣面是甚麼形狀？',
    r'Straight water waves pass through a gap whose width is about the same as the wavelength. What is the shape of the wavefronts after passing through the gap?',
    ('以缺口為中心的圓弧形', 'circular arcs centred at the gap'),
    [('與入射波陣面平行的直線', 'straight lines parallel to the incident wavefronts'),
     ('與入射波陣面垂直的直線', 'straight lines perpendicular to the incident wavefronts'),
     ('以缺口為中心、但相鄰距離越來越大的圓弧形', 'circular arcs centred at the gap, with the spacing increasing outwards')], 'D',
    r'缺口闊度與波長相若時，缺口好像一個點波源，衍射波是以缺口為中心向外擴散的圓弧形波陣面；波速不變，所以相鄰波陣面距離（波長）保持不變。A 是沒有衍射的情況；B 不正確；C 錯在波長改變。',
    r'When the gap width is comparable to the wavelength, the gap acts like a point source and the diffracted waves are circular arcs spreading out from the gap; the speed is unchanged, so the spacing (wavelength) stays the same. A is the case of no diffraction; B is incorrect; C wrongly changes the wavelength.')

# D-MC13 中：兩個頻率
v, g = 19.2, 2.4
l8, l24 = v / 8, v / 24
mc(T, 2,
    r'在水波槽中，水波的波速為 19.2 cm s$^{-1}$。直線水波射向一個闊 2.4 cm 的缺口。起波器先以 8 Hz 振動，再改為 24 Hz。下列哪一項最能描述兩次的衍射情況？',
    r'In a ripple tank the speed of the water waves is 19.2 cm s$^{-1}$. Straight water waves are incident on a gap 2.4 cm wide. The vibrator vibrates first at 8 Hz and then at 24 Hz. Which of the following best describes the diffraction in the two cases?',
    ('8 Hz：衍射明顯，波陣面接近半圓形；24 Hz：衍射較不明顯，波長是 8 Hz 時的 $\\dfrac{1}{3}$', '8 Hz: significant diffraction, nearly semicircular wavefronts; 24 Hz: less diffraction, wavelength $\\dfrac{1}{3}$ of that at 8 Hz'),
    [('8 Hz：衍射較不明顯；24 Hz：衍射明顯，波長是 8 Hz 時的 3 倍', '8 Hz: less diffraction; 24 Hz: significant diffraction, wavelength 3 times that at 8 Hz'),
     ('兩次衍射程度相同，因為缺口闊度不變', 'The same amount of diffraction in both cases because the gap width is unchanged'),
     ('8 Hz：衍射明顯；24 Hz：衍射較不明顯，波速是 8 Hz 時的 3 倍', '8 Hz: significant diffraction; 24 Hz: less diffraction, wave speed 3 times that at 8 Hz')], 'A',
    r'波速不變：8 Hz 時 $\lambda=\dfrac{19.2}{8}=%s$ cm（等於缺口闊度，衍射明顯）；24 Hz 時 $\lambda=%s$ cm，是原來的 $\dfrac{1}{3}$，缺口相對較闊，衍射較不明顯。B 把波長關係倒轉；C 忽略了波長的改變；D 錯以為波速改變。' % (sf(l8, 2), sf(l24, 2)),
    r'The speed is constant: at 8 Hz, $\lambda=\dfrac{19.2}{8}=%s$ cm (equal to the gap width, significant diffraction); at 24 Hz, $\lambda=%s$ cm, $\dfrac{1}{3}$ of the original, so the gap is relatively wider and diffraction is less. B reverses the wavelength relation; C ignores the change in wavelength; D wrongly assumes the speed changes.' % (sf(l8, 2), sf(l24, 2)))
assert near(l8, g)

# D-MC14 難：缺口加闊、頻率減半
mc(T, 3,
    r'波長為 $\lambda$ 的直線水波通過一個闊度為 $\lambda$ 的缺口。若同時把缺口加闊至 $4\lambda$，並把起波器的頻率減半（水深不變），與原來比較，衍射會怎樣？',
    r'Straight water waves of wavelength $\lambda$ pass through a gap of width $\lambda$. If the gap is widened to $4\lambda$ and, at the same time, the frequency of the vibrator is halved (depth unchanged), how does the diffraction compare with the original?',
    ('較不明顯，因為缺口闊度變為新波長的 2 倍', 'Less noticeable, because the gap becomes 2 times the new wavelength'),
    [('更明顯，因為頻率減半令波長加倍', 'More noticeable, because halving the frequency doubles the wavelength'),
     ('相同，因為缺口闊度和頻率的改變互相抵消', 'The same, because the changes in gap width and frequency cancel out'),
     ('較不明顯，因為缺口闊度變為新波長的 8 倍', 'Less noticeable, because the gap becomes 8 times the new wavelength')], 'C',
    r'頻率減半，波速不變，新波長 $=2\lambda$。缺口 $4\lambda$ 是新波長的 $\dfrac{4\lambda}{2\lambda}=2$ 倍，原來是 1 倍，所以缺口相對波長變闊，衍射較不明顯。A 只考慮波長；B 錯以為比例不變；D 誤以為頻率減半令波長減半。',
    r'Halving the frequency at constant speed makes the new wavelength $2\lambda$. The gap $4\lambda$ is $\dfrac{4\lambda}{2\lambda}=2$ times the new wavelength, compared with 1 time before, so the gap is relatively wider and diffraction is less noticeable. A considers only the wavelength; B assumes the ratio is unchanged; D wrongly takes the wavelength to be halved.')

# D-MC15 難：頻率加倍、缺口減半
mc(T, 3,
    r'直線水波通過一個缺口後，形成如下圖所示的衍射圖樣。若把起波器的頻率加倍，同時把缺口闊度減半（水深不變），新的衍射圖樣與原來比較會怎樣？',
    r'Straight water waves pass through a gap and form the diffraction pattern shown. If the frequency of the vibrator is doubled and the gap width is halved at the same time (depth unchanged), how does the new pattern compare with the original?',
    ('波陣面的形狀相若，但相鄰波陣面的距離減半', 'Wavefronts of similar shape, but the spacing between adjacent wavefronts is halved'),
    [('衍射更明顯，相鄰波陣面的距離不變', 'More noticeable diffraction with the same spacing between wavefronts'),
     ('衍射較不明顯，相鄰波陣面的距離減半', 'Less noticeable diffraction with the spacing between wavefronts halved'),
     ('波陣面的形狀相若，但相鄰波陣面的距離加倍', 'Wavefronts of similar shape, but the spacing between adjacent wavefronts is doubled')], 'B',
    r'頻率加倍，波速不變，波長減半；缺口也減半，缺口闊度與波長之比不變，所以衍射程度相若（形狀相若），但相鄰波陣面的距離（波長）減半。A 忽略了波長的改變；C 只考慮了頻率；D 把波長的改變倒轉。',
    r'Doubling the frequency at constant speed halves the wavelength. The gap is also halved, so the ratio of gap width to wavelength is unchanged and the degree of diffraction (shape) is similar, but the spacing (wavelength) is halved. A ignores the wavelength change; C considers only the frequency; D reverses the change in wavelength.',
    **figs(gapfig, 0.6, 0.55, 3, 'narrow', 4, H=2.1))

# D-MC16 易：哪一項不影響衍射程度
mc(T, 1,
    r'在水波槽中，直線水波通過一個缺口。改變下列哪一項並不會影響衍射的明顯程度？',
    r'In a ripple tank, straight water waves pass through a gap. Changing which of the following would NOT affect how noticeable the diffraction is?',
    ('水波的振幅', 'the amplitude of the waves'),
    [('缺口的闊度', 'the width of the gap'),
     ('起波器的頻率', 'the frequency of the vibrator'),
     ('缺口附近的水深', 'the depth of water near the gap')], 'C',
    r'衍射的明顯程度取決於缺口闊度與波長之比。A 直接改變缺口闊度；B 改變波長；D 改變波速，也就改變波長。振幅不影響波長，因此不影響衍射程度。',
    r'How noticeable diffraction is depends on the ratio of gap width to wavelength. A changes the gap width; B changes the wavelength; D changes the speed and hence the wavelength. The amplitude does not affect the wavelength, so it does not affect diffraction.')

# D-MC17 中：防波堤缺口與兩種海浪
mc(T, 2,
    r'一個海港的防波堤上有一個闊 30 m 的出入口。海面上有兩種波：波長約 40 m 的長湧浪，以及波長約 2 m 的風浪。停泊在出入口後面、偏離出入口正前方的小艇，主要會受哪一種波影響？為甚麼？',
    r'The breakwater of a harbour has an entrance 30 m wide. There are two kinds of waves on the sea: long swells of wavelength about 40 m and wind ripples of wavelength about 2 m. A boat moored inside the harbour, behind the breakwater and away from the line straight through the entrance, is mainly affected by which kind of wave, and why?',
    ('長湧浪，因為其波長與出入口闊度相若，通過後衍射明顯', 'The swells, because their wavelength is comparable to the entrance width, so they diffract significantly'),
    [('風浪，因為其波長較短，通過出入口後衍射較明顯', 'The wind ripples, because their shorter wavelength makes them diffract more'),
     ('長湧浪，因為其波速較慢，有較多時間繞過防波堤', 'The swells, because they travel more slowly and have more time to bend round the breakwater'),
     ('兩種波的影響相同，因為出入口闊度相同', 'Both equally, because the entrance width is the same')], 'A',
    r'出入口 30 m 與 40 m 的波長相若，長湧浪衍射明顯，會擴散到防波堤後面；2 m 的風浪遠比出入口窄，衍射不明顯，大致直線前進，難以到達偏離出入口的位置。B 把關係倒轉；C 衍射與波速和時間無關；D 衍射程度亦取決於波長。',
    r'The 30 m entrance is comparable to the 40 m wavelength, so the swells diffract significantly and spread behind the breakwater. The 2 m ripples are much smaller than the entrance, so they hardly diffract and travel almost straight on, not reaching positions away from the entrance line. B reverses the relation; C: diffraction does not depend on speed or time; D: diffraction also depends on wavelength.')
# =====================================================================
# 衍射 SQ（10）
# =====================================================================
# D-SQ1 易：窄缺口作圖
sq(T, 1,
    r'下圖顯示水波槽中波長為 1.5 cm 的直線水波射向障礙物上的一個缺口，缺口闊 1.5 cm（不按比例）。',
    r'The figure shows straight water waves of wavelength 1.5 cm in a ripple tank travelling towards a gap 1.5 cm wide in a barrier (not to scale).',
    [P(1, 1, r'寫出水波通過缺口後發生的現象的名稱。', r'Name the phenomenon that occurs when the waves pass through the gap.',
       r'衍射 \quad 1A', r'diffraction \quad 1A', '1A'),
     P(2, 0, r'在圖上畫出水波通過缺口後的三個波陣面。', r'On the figure, draw three wavefronts after the waves have passed through the gap.',
       r'以缺口為中心的圓弧（接近半圓）\quad 1\\相鄰波陣面的距離與入射波相同（1.5 cm）\quad 1',
       r'circular arcs (nearly semicircles) centred at the gap \quad 1\\spacing the same as the incident waves (1.5 cm) \quad 1', '1+1'),
     P(1, 2, r'水波通過缺口後，其頻率有否改變？', r'Does the frequency of the waves change after passing through the gap?',
       r'不變（頻率由波源決定）\quad 1A', r'No (the frequency is set by the source) \quad 1A', '1A')],
    **figs(gapfig, 0.6, 0.6, 3, None, H=2.0, dimlam='1.5 cm', dimgap='1.5 cm'))

# D-SQ2 易：闊缺口
sq(T, 1,
    r'下圖顯示直線水波射向一個闊度約為波長 4 倍的缺口（不按比例）。',
    r'The figure shows straight water waves travelling towards a gap whose width is about 4 times the wavelength (not to scale).',
    [P(2, 0, r'在圖上畫出水波通過缺口後的三個波陣面。', r'On the figure, draw three wavefronts after the waves have passed through the gap.',
       r'中間部分是直線，只在兩端稍為彎曲 \quad 1\\波長不變 \quad 1',
       r'straight in the middle, slightly curved at the ends \quad 1\\wavelength unchanged \quad 1', '1+1'),
     P(2, 3, r'提出兩個方法，令衍射更明顯（不可更換障礙物）。', r'Suggest two ways to make the diffraction more noticeable (without replacing the barriers).',
       r'把兩塊障礙物移近，收窄缺口 \quad 1\\降低起波器的頻率（或加深水深）以增長波長 \quad 1',
       r'move the two barriers closer to narrow the gap \quad 1\\lower the frequency of the vibrator (or deepen the water) to increase the wavelength \quad 1', '1+1')],
    **figs(gapfig, 2.4, 0.6, 3, None, H=2.8))

# D-SQ3 中：描述實驗
sq(T, 2,
    r'一名學生想用水波槽研究缺口闊度對水波衍射的影響。',
    r'A student wants to use a ripple tank to investigate how the width of a gap affects the diffraction of water waves.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
       r'用直線起波器產生直線水波，射向兩塊障礙物之間的缺口 \quad 1\\保持起波器的頻率（及水深）不變，即波長不變 \quad 1\\改變兩塊障礙物之間的距離，觀察（燈投射在屏上的）衍射圖樣 \quad 1',
       r'use a straight-edged vibrator to produce straight waves towards a gap between two barriers \quad 1\\keep the frequency of the vibrator (and the depth) constant, so the wavelength is constant \quad 1\\change the separation of the barriers and observe the diffraction pattern (projected onto the screen by the lamp) \quad 1', '1+1+1'),
     P(2, 3, r'預測實驗結果。', r'Predict the result of the experiment.',
       r'缺口越窄（越接近波長），衍射越明顯 \quad 1\\衍射波的波長不變 \quad 1',
       r'the narrower the gap (closer to the wavelength), the more noticeable the diffraction \quad 1\\the wavelength of the diffracted waves is unchanged \quad 1', '1+1'),
     P(1, 2, r'為甚麼要在水波槽的邊緣放置海綿或斜坡？', r'Why are sponges or sloping beaches placed at the edges of the ripple tank?',
       r'吸收水波，減少邊緣的反射波干擾觀察 \quad 1', r'to absorb the waves and reduce reflections from the edges that would disturb the observation \quad 1', '1')])

# D-SQ4 中：數據表
v, g = 18.0, 1.5
fs = [6, 12, 24]
ls = [v / f for f in fs]
sq(T, 2,
    r'在水波槽中，水波的波速為 18 cm s$^{-1}$。一名學生把起波器調至不同頻率，讓直線水波射向闊 1.5 cm 的缺口。',
    r'In a ripple tank the speed of the water waves is 18 cm s$^{-1}$. A student sets the vibrator to different frequencies and lets straight waves fall on a gap 1.5 cm wide.',
    [P(2, 3, r'計算下表中各頻率的波長。', r'Calculate the wavelength for each frequency in the table.',
       r'$\lambda=\dfrac{v}{f}$ \quad 1M\\%s cm、%s cm、%s cm \quad 1A' % tuple(sf(x, 2) for x in ls),
       r'$\lambda=\dfrac{v}{f}$ \quad 1M\\%s cm, %s cm, %s cm \quad 1A' % tuple(sf(x, 2) for x in ls), '1M+1A'),
     P(2, 3, r'哪一個頻率的衍射最明顯？解釋你的答案。', r'At which frequency is the diffraction most noticeable? Explain your answer.',
       r'6 Hz \quad 1A\\其波長（3.0 cm）最長，比缺口闊度大／缺口相對波長最窄 \quad 1',
       r'6 Hz \quad 1A\\its wavelength (3.0 cm) is the longest, larger than the gap width / the gap is narrowest compared with the wavelength \quad 1', '1A+1'),
     P(1, 2, r'在 24 Hz 時，描述衍射波陣面的形狀。', r'At 24 Hz, describe the shape of the diffracted wavefronts.',
       r'缺口約為波長的 2 倍：波陣面中間較直，兩端彎曲（衍射不及 6 Hz 時明顯）\quad 1',
       r'the gap is about 2 wavelengths: the wavefronts are fairly straight in the middle and curved at the ends (less spreading than at 6 Hz) \quad 1', '1')],
    **figs(table, [({'zh': '頻率 / Hz', 'en': 'frequency / Hz'}['zh'], ['6', '12', '24']), ({'zh': '波長 / cm', 'en': ''}['zh'], ['', '', ''])]))
Q[-1]['fig_en'] = table('en', [('frequency / Hz', ['6', '12', '24']), ('wavelength / cm', ['', '', ''])])

# D-SQ5 中：海港
sq(T, 2,
    r'下圖是一個海港的頂視圖（不按比例）。海浪的波長約為 12 m，防波堤出入口闊 15 m。A 點在出入口正後方，小艇 B 停泊在防波堤後面。',
    r'The figure is a top view of a harbour (not to scale). The sea waves have a wavelength of about 12 m and the entrance of the breakwater is 15 m wide. Point A is directly behind the entrance, and boat B is moored behind the breakwater.',
    [P(2, 3, r'解釋為何小艇 B 雖然不在出入口正後方，仍會隨海浪上下擺動。', r'Explain why boat B moves up and down with the waves even though it is not directly behind the entrance.',
       r'海浪通過出入口時發生衍射 \quad 1\\出入口闊度與波長相若，海浪擴散到防波堤後面，到達 B \quad 1',
       r'the waves diffract when passing through the entrance \quad 1\\the entrance width is comparable to the wavelength, so the waves spread out behind the breakwater and reach B \quad 1', '1+1'),
     P(2, 3, r'某天海浪的波長變為約 3 m。B 的擺動會變得較明顯還是較不明顯？解釋。', r'One day the wavelength of the sea waves becomes about 3 m. Will the motion of B become more or less noticeable? Explain.',
       r'較不明顯 \quad 1A\\出入口闊度是波長的 5 倍，衍射不明顯，海浪大致直線通過，較少到達 B \quad 1',
       r'less noticeable \quad 1A\\the entrance is 5 times the wavelength, so diffraction is not significant; the waves go almost straight through and little reaches B \quad 1', '1A+1'),
     P(1, 2, r'衍射後到達 B 的海浪，波長與出入口外的海浪比較有何分別？（假設水深相同）', r'How does the wavelength of the waves reaching B compare with that of the waves outside the entrance? (Assume the same depth.)',
       r'相同 \quad 1A', r'the same \quad 1A', '1A')],
    **figs(harbour))

# D-SQ6 中：無線電波（中波清楚、調頻收不到；改用長波會怎樣）
c = 3.0e8
fA, fF, fL = 1.5e6, 95e6, 200e3
lA, lF, lL = c / fA, c / fF, c / fL
assert lL > lA > lF
sq(T, 2,
    r'一座山位於一個無線電發射站與一間村屋之間，如下圖所示。村民能清楚收聽發射站頻率 1.5 MHz 的中波廣播，卻收不到同一發射站頻率 95 MHz 的調頻廣播。無線電波的速率為 $3.0\times10^{8}$ m s$^{-1}$，山的大小約為數百米。',
    r'A hill lies between a radio transmitter and a house, as shown. The villagers can clearly receive the transmitter’s medium-wave broadcast of frequency 1.5 MHz, but cannot receive its FM broadcast of frequency 95 MHz. Radio waves travel at $3.0\times10^{8}$ m s$^{-1}$, and the size of the hill is several hundred metres.',
    [P(2, 3, r'計算兩種廣播的波長。', r'Calculate the wavelengths of the two broadcasts.',
       r'$\lambda=\dfrac{v}{f}$ \quad 1M\\中波：%s m；調頻：%s m \quad 1A' % (sf(lA, 2), sf(lF, 2)),
       r'$\lambda=\dfrac{v}{f}$ \quad 1M\\medium wave: %s m; FM: %s m \quad 1A' % (sf(lA, 2), sf(lF, 2)), '1M+1A'),
     P(2, 3, r'發射站考慮改用頻率 200 kHz 的長波廣播。與中波比較，村屋的接收會較好還是較差？解釋。', r'The station considers using a long-wave broadcast of frequency 200 kHz instead. Compared with the medium wave, will reception at the house be better or worse? Explain.',
       r'較好 \quad 1A\\長波波長 %s m，比中波更長，相對山的大小更大，衍射更明顯，更容易繞過山到達村屋 \quad 1' % sf(lL, 2),
       r'better \quad 1A\\the long-wave wavelength is %s m, even longer than the medium wave and larger compared with the hill, so it diffracts more and bends round the hill to the house more easily \quad 1' % sf(lL, 2), '1A+1')],
    **figs(hill))

# D-SQ7 易：邊緣衍射作圖
sq(T, 1,
    r'下圖顯示直線水波經過一塊障礙物的邊緣（頂視圖）。',
    r'The figure shows straight water waves passing the edge of a barrier (top view).',
    [P(2, 0, r'在圖上畫出水波經過障礙物後的三個波陣面。', r'On the figure, draw three wavefronts after the waves pass the barrier.',
       r'障礙物上方的部分保持直線；在障礙物後面彎曲成以邊緣為中心的圓弧 \quad 1\\波長不變 \quad 1',
       r'the part above the barrier stays straight; behind the barrier the wavefronts curve as arcs centred at the edge \quad 1\\wavelength unchanged \quad 1', '1+1'),
     P(1, 2, r'在障礙物後面，離障礙物邊緣越遠（越深入陰影區），水波的振幅會怎樣？', r'Behind the barrier, how does the amplitude of the waves change deeper into the shadow region (farther from the edge)?',
       r'越來越小 \quad 1A', r'it becomes smaller \quad 1A', '1A'),
     P(1, 2, r'寫出一個方法令水波繞進陰影區更明顯。', r'State one way to make the waves bend into the shadow region more noticeably.',
       r'降低起波器的頻率（增長波長）\quad 1', r'lower the frequency of the vibrator (increase the wavelength) \quad 1', '1')],
    **figs(gapfig, 0, 0.6, 3, None, H=2.0, edge=True))

# D-SQ8 難：缺口在淺水區
f, vd, vs, g = 10.0, 24.0, 15.0, 1.5
ld, ls_ = vd / f, vs / f
sq(T, 3,
    r'在水波槽中，起波器以 10 Hz 振動，在深水區產生波速為 24 cm s$^{-1}$ 的直線水波。水波進入淺水區後，波速變為 15 cm s$^{-1}$。淺水區內有一個闊 1.5 cm 的缺口。',
    r'In a ripple tank, a vibrator vibrating at 10 Hz produces straight water waves travelling at 24 cm s$^{-1}$ in the deep region. After entering the shallow region the speed becomes 15 cm s$^{-1}$. There is a gap 1.5 cm wide in the shallow region.',
    [P(1, 2, r'求水波在深水區的波長。', r'Find the wavelength of the waves in the deep region.',
       r'$\lambda=\dfrac{24}{10}=%s$ cm \quad 1A' % sf(ld, 2), r'$\lambda=\dfrac{24}{10}=%s$ cm \quad 1A' % sf(ld, 2), '1A'),
     P(2, 3, r'求水波在淺水區的波長。說明你用了甚麼假設。', r'Find the wavelength in the shallow region. State the assumption you have made.',
       r'頻率不變（由波源決定）\quad 1\\$\lambda=\dfrac{15}{10}=%s$ cm \quad 1A' % sf(ls_, 2),
       r'the frequency is unchanged (set by the source) \quad 1\\$\lambda=\dfrac{15}{10}=%s$ cm \quad 1A' % sf(ls_, 2), '1+1A'),
     P(2, 3, r'水波通過缺口後，衍射是否明顯？解釋。', r'Is the diffraction noticeable after the waves pass through the gap? Explain.',
       r'明顯 \quad 1A\\淺水區的波長（1.5 cm）與缺口闊度相同 \quad 1',
       r'yes, noticeable \quad 1A\\the wavelength in the shallow region (1.5 cm) equals the gap width \quad 1', '1A+1'),
     P(1, 2, r'若把同一缺口改放在深水區，衍射會較明顯還是較不明顯？', r'If the same gap is placed in the deep region instead, is the diffraction more or less noticeable?',
       r'更明顯（波長 2.4 cm 大於缺口闊度）\quad 1A', r'more noticeable (the wavelength 2.4 cm is larger than the gap) \quad 1A', '1A')])
assert near(ls_, g)

# D-SQ9 中：找出學生作圖的錯誤
sq(T, 2,
    r'下圖是一名學生畫的圖，表示直線水波通過一個闊度與波長相若的缺口後的情況。',
    r'The figure is drawn by a student to show straight water waves after passing through a gap whose width is about the same as the wavelength.',
    [P(2, 3, r'指出圖中的兩個錯誤。', r'Point out two mistakes in the figure.',
       r'通過缺口後的波陣面應為圓弧形（衍射明顯），而不是直線 \quad 1\\相鄰波陣面的距離應與入射波相同（波長不變），圖中畫得太密 \quad 1',
       r'the wavefronts after the gap should be circular arcs (significant diffraction), not straight lines \quad 1\\the spacing should be the same as the incident waves (wavelength unchanged); the student drew them too close together \quad 1', '1+1'),
     P(2, 3, r'解釋為何衍射前後的波長相同。', r'Explain why the wavelength is the same before and after diffraction.',
       r'頻率由波源決定，不變；水深不變所以波速不變 \quad 1\\$\lambda=\dfrac{v}{f}$ 不變 \quad 1',
       r'the frequency is set by the source and is unchanged; the depth is unchanged so the speed is unchanged \quad 1\\so $\lambda=\dfrac{v}{f}$ is unchanged \quad 1', '1+1')],
    **figs(gapfig, 0.55, 0.6, 3, 'straight', 5, H=2.0, lamout=0.36))

# D-SQ10 難：頻率連續改變
v, g = 15.0, 2.0
l1, l2 = v / 5, v / 30
fe = v / g
sq(T, 3,
    r'在水波槽中，水波的波速為 15 cm s$^{-1}$。直線水波射向一個闊 2.0 cm 的缺口。起波器的頻率由 5 Hz 慢慢增至 30 Hz。',
    r'In a ripple tank the speed of the water waves is 15 cm s$^{-1}$. Straight water waves are incident on a gap 2.0 cm wide. The frequency of the vibrator is slowly increased from 5 Hz to 30 Hz.',
    [P(2, 3, r'求水波波長的變化範圍。', r'Find the range of the wavelength of the waves.',
       r'$\lambda=\dfrac{v}{f}$ \quad 1M\\由 %s cm 減至 %s cm \quad 1A' % (sf(l1, 2), sf(l2, 2)),
       r'$\lambda=\dfrac{v}{f}$ \quad 1M\\from %s cm down to %s cm \quad 1A' % (sf(l1, 2), sf(l2, 2)), '1M+1A'),
     P(2, 3, r'描述在頻率增加期間，衍射圖樣怎樣改變。', r'Describe how the diffraction pattern changes as the frequency increases.',
       r'起初波長大於缺口，衍射波接近半圓形 \quad 1\\頻率增加，波長變短，衍射漸不明顯，波陣面中間部分漸成直線（相鄰波陣面也越來越密）\quad 1',
       r'at first the wavelength is larger than the gap and the diffracted waves are nearly semicircular \quad 1\\as the frequency increases the wavelength decreases, diffraction becomes less noticeable and the middle of the wavefronts becomes straighter (wavefronts also closer together) \quad 1', '1+1'),
     P(2, 3, r'求波長等於缺口闊度時的頻率。', r'Find the frequency at which the wavelength equals the gap width.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{15}{2.0}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(fe, 2),
       r'$f=\dfrac{v}{\lambda}=\dfrac{15}{2.0}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(fe, 2), '1M+1A')])

# =====================================================================
# 衍射 S（7）
# =====================================================================
tot, n = 6.0, 5
lam = tot / (n - 1)
s(T, 1, 2, 3,
    r'直線水波通過一個窄缺口後發生衍射。沿缺口的中線量度，衍射後第 1 個與第 5 個波陣面相距 6.0 cm。求水波的波長。',
    r'Straight water waves diffract after passing through a narrow gap. Along the centre line of the gap, the 1st and the 5th diffracted wavefronts are 6.0 cm apart. Find the wavelength of the waves.',
    r'第 1 至第 5 個波陣面有 4 個間距 \quad 1M\\$\lambda=\dfrac{6.0}{4}=%s$ cm \quad 1A' % sf(lam, 2),
    r'There are 4 spacings from the 1st to the 5th wavefront \quad 1M\\$\lambda=\dfrac{6.0}{4}=%s$ cm \quad 1A' % sf(lam, 2))

v, f, g = 12.0, 8.0, 1.5
lam = v / f
s(T, 1, 2, 3,
    r'在水波槽中，起波器以 8.0 Hz 振動，水波的波速為 12 cm s$^{-1}$。直線水波射向一個闊 1.5 cm 的缺口。求水波的波長，並判斷通過缺口後的衍射是否明顯。',
    r'In a ripple tank a vibrator vibrates at 8.0 Hz and the water waves travel at 12 cm s$^{-1}$. Straight waves are incident on a gap 1.5 cm wide. Find the wavelength and decide whether the diffraction after the gap is noticeable.',
    r'$\lambda=\dfrac{v}{f}=\dfrac{12}{8.0}=%s$ cm \quad 1A\\波長等於缺口闊度，衍射明顯 \quad 1' % sf(lam, 2),
    r'$\lambda=\dfrac{v}{f}=\dfrac{12}{8.0}=%s$ cm \quad 1A\\The wavelength equals the gap width, so diffraction is noticeable \quad 1' % sf(lam, 2))
assert near(lam, g)

lam, f = 1.6, 9.0
v = f * lam
s(T, 2, 2, 3,
    r'起波器以 9.0 Hz 振動，直線水波通過一個缺口後發生衍射，衍射後相鄰波陣面相距 1.6 cm。求衍射波的波速。',
    r'A vibrator vibrates at 9.0 Hz. Straight water waves diffract after passing through a gap, and adjacent diffracted wavefronts are 1.6 cm apart. Find the speed of the diffracted waves.',
    r'衍射後波長 = 1.6 cm \quad 1M\\$v=f\lambda=9.0\times1.6=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2),
    r'Wavelength after diffraction = 1.6 cm \quad 1M\\$v=f\lambda=9.0\times1.6=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2))

v, g = 27.0, 1.8
f = v / g
s(T, 2, 2, 3,
    r'在水波槽中，水波的波速為 27 cm s$^{-1}$。老師想令直線水波的波長等於缺口闊度 1.8 cm，以顯示明顯的衍射。起波器的頻率應調至多少？',
    r'In a ripple tank the water waves travel at 27 cm s$^{-1}$. A teacher wants the wavelength of the straight waves to equal the gap width of 1.8 cm to show noticeable diffraction. What frequency should the vibrator be set to?',
    r'$f=\dfrac{v}{\lambda}=\dfrac{27}{1.8}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2),
    r'$f=\dfrac{v}{\lambda}=\dfrac{27}{1.8}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2))

c, f = 3.0e8, 1.2e6
lam = c / f
s(T, 2, 2, 3,
    r'一個電台以 1.2 MHz 的頻率廣播，無線電波的速率為 $3.0\times10^{8}$ m s$^{-1}$。電台與一個屋苑之間有一座闊約 300 m 的小山。求無線電波的波長，並判斷電波能否明顯地繞過小山。',
    r'A radio station broadcasts at 1.2 MHz, and radio waves travel at $3.0\times10^{8}$ m s$^{-1}$. A small hill about 300 m across lies between the station and a housing estate. Find the wavelength of the radio waves and decide whether they can bend noticeably round the hill.',
    r'$\lambda=\dfrac{3.0\times10^{8}}{1.2\times10^{6}}=%s$ m \quad 1A\\波長與山的大小相若，衍射明顯，能繞過小山 \quad 1' % sf(lam, 2),
    r'$\lambda=\dfrac{3.0\times10^{8}}{1.2\times10^{6}}=%s$ m \quad 1A\\The wavelength is comparable to the size of the hill, so it diffracts noticeably round the hill \quad 1' % sf(lam, 2))

v, g, fa, fb = 28.0, 2.8, 7.0, 14.0
la, lb = v / fa, v / fb
assert near(g / la, 0.7) and near(g / lb, 1.4)
s(T, 2, 3, 4,
    r'水波的波速為 28 cm s$^{-1}$，直線水波射向闊 2.8 cm 的缺口。起波器的頻率由 %s Hz 改為 %s Hz。分別求兩個頻率時缺口闊度與波長之比，並指出哪一個頻率的衍射較明顯。' % (sf(fa, 2), sf(fb, 2)),
    r'Water waves travel at 28 cm s$^{-1}$ towards a gap 2.8 cm wide. The frequency of the vibrator is changed from %s Hz to %s Hz. Find the ratio of gap width to wavelength at each frequency, and state at which frequency the diffraction is more noticeable.' % (sf(fa, 2), sf(fb, 2)),
    r'%s Hz：$\lambda=%s$ cm，比值 $=%s$ \quad 1A\\%s Hz：$\lambda=%s$ cm，比值 $=%s$ \quad 1A\\%s Hz 時比值較小，衍射較明顯 \quad 1' % (sf(fa, 2), sf(la, 2), sf(g / la, 2), sf(fb, 2), sf(lb, 2), sf(g / lb, 2), sf(fa, 2)),
    r'%s Hz: $\lambda=%s$ cm, ratio $=%s$ \quad 1A\\%s Hz: $\lambda=%s$ cm, ratio $=%s$ \quad 1A\\The ratio is smaller at %s Hz, so diffraction is more noticeable \quad 1' % (sf(fa, 2), sf(la, 2), sf(g / la, 2), sf(fb, 2), sf(lb, 2), sf(g / lb, 2), sf(fa, 2)))

f, vd, vs, g = 10.0, 30.0, 18.0, 1.8
ld, lsh = vd / f, vs / f
s(T, 3, 3, 4,
    r'起波器以 10 Hz 振動，水波在深水區的波速為 30 cm s$^{-1}$，在淺水區的波速為 18 cm s$^{-1}$。一個闊 1.8 cm 的缺口設在淺水區。求水波在淺水區的波長，並解釋若把缺口移到深水區，衍射會較明顯還是較不明顯。',
    r'A vibrator vibrates at 10 Hz. Water waves travel at 30 cm s$^{-1}$ in deep water and 18 cm s$^{-1}$ in shallow water. A gap 1.8 cm wide is placed in the shallow region. Find the wavelength in the shallow region, and explain whether the diffraction would be more or less noticeable if the gap were moved to the deep region.',
    r'頻率不變：$\lambda_\text{淺}=\dfrac{18}{10}=%s$ cm \quad 1A\\$\lambda_\text{深}=\dfrac{30}{10}=%s$ cm \quad 1A\\深水區波長較長（大於缺口），衍射較明顯 \quad 1' % (sf(lsh, 2), sf(ld, 2)),
    r'Frequency unchanged: $\lambda_\text{shallow}=\dfrac{18}{10}=%s$ cm \quad 1A\\$\lambda_\text{deep}=\dfrac{30}{10}=%s$ cm \quad 1A\\The wavelength is longer in deep water (larger than the gap), so diffraction is more noticeable \quad 1' % (sf(lsh, 2), sf(ld, 2)))
# =====================================================================
# 干涉 MC（33）
# =====================================================================
T = 'interf'
CON = ('建設性干涉', 'constructive interference')
DES = ('相消干涉', 'destructive interference')

# I1 易：距離圖判斷
lam, r1, r2 = 1.5, 14.0, 9.5
pd = r1 - r2
mc(T, 1,
    r'兩個同相振動的點波源 S$_1$ 和 S$_2$ 在水波槽中產生波長為 1.5 cm 的水波。P 點與兩個波源的距離如下圖所示。P 點的程差及干涉情況是',
    r'Two point sources S$_1$ and S$_2$ vibrating in phase produce water waves of wavelength 1.5 cm in a ripple tank. The distances of point P from the two sources are shown. The path difference at P and the type of interference there are',
    (r'$3\lambda$，建設性干涉', r'$3\lambda$, constructive interference'),
    [(r'$3\lambda$，相消干涉', r'$3\lambda$, destructive interference'),
     (r'$1.5\lambda$，相消干涉', r'$1.5\lambda$, destructive interference'),
     (r'$4.5\lambda$，建設性干涉', r'$4.5\lambda$, constructive interference')], 'B',
    r'程差 $=14.0-9.5=%s$ cm $=\dfrac{4.5}{1.5}\lambda=3\lambda$，是波長的整數倍；兩波源同相，所以 P 點是建設性干涉。C：把 4.5 cm 寫成 $1.5\lambda$（除錯）；D：把 cm 當作 $\lambda$。' % sf(pd, 2),
    r'Path difference $=14.0-9.5=%s$ cm $=\dfrac{4.5}{1.5}\lambda=3\lambda$, a whole number of wavelengths. The sources are in phase, so P has constructive interference. C: 4.5 cm wrongly converted; D: cm taken as $\lambda$.' % sf(pd, 2),
    **figs(distfig, '14.0 cm', '9.5 cm'))

# I2 易：波峰波谷圖
mc(T, 1,
    r'下圖顯示兩個同相波源 S$_1$ 和 S$_2$ 在某一刻產生的水波（只畫出一側）。實線表示波峰，虛線表示波谷。在 X、Y、Z 三點中，哪些是建設性干涉的位置？\\(1) X\\(2) Y\\(3) Z',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant (one side only). Solid lines represent crests and dashed lines represent troughs. Which of the points X, Y and Z are positions of constructive interference?\\(1) X\\(2) Y\\(3) Z',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'X：波峰遇波峰；Y：波谷遇波谷，兩者都是建設性干涉。Z：S$_1$ 的波峰遇 S$_2$ 的波谷，是相消干涉。A 漏了「波谷遇波谷」也是建設性干涉。',
    r'X: crest meets crest; Y: trough meets trough; both are constructive. Z: a crest from S$_1$ meets a trough from S$_2$, so it is destructive. A misses that trough meeting trough is also constructive.',
    **figs(twosrc, 3, [('X', 2, 2, 'above'), ('Y', 2.5, 1.5, 'right'), ('Z', 2, 3.5, 'above left')]))

# I3 易：定義
mc(T, 1,
    r'兩列頻率相同的波在某點相遇。在該點出現建設性干涉的條件是兩列波',
    r'Two waves of the same frequency meet at a point. Constructive interference occurs at that point when the two waves',
    ('同相到達', 'arrive in phase'),
    [('反相到達', 'arrive in antiphase'),
     ('振幅相同', 'have the same amplitude'),
     ('由同一方向到達', 'arrive from the same direction')], 'C',
    r'兩列波同相到達（波峰遇波峰、波谷遇波谷），位移相加，合成振幅最大，即建設性干涉。A 是相消干涉的條件；振幅是否相同和到達方向都不是條件。',
    r'When the waves arrive in phase (crest meets crest, trough meets trough), their displacements add and the resultant amplitude is largest: constructive interference. A is the condition for destructive interference; equal amplitudes and the direction of arrival are not required.')

# I4 易：合成振幅
mc(T, 1,
    r'兩列頻率相同的水波在 P 點相遇。單獨一列波在 P 點的振幅分別為 3.0 mm 和 2.0 mm。若 P 點出現相消干涉，P 點水面振動的振幅是多少？',
    r'Two water waves of the same frequency meet at point P. Their amplitudes at P are 3.0 mm and 2.0 mm when each acts alone. If destructive interference occurs at P, what is the amplitude of vibration of the water at P?',
    '1.0 mm', ['0', '2.5 mm', '5.0 mm'], 'B',
    r'相消干涉時兩列波反相，位移互相抵消一部分：合成振幅 $=3.0-2.0=1.0$ mm。A：只有振幅相同時才完全抵消；C：取了平均值；D：是建設性干涉的振幅。',
    r'In destructive interference the waves are in antiphase and partly cancel: resultant amplitude $=3.0-2.0=1.0$ mm. A: complete cancellation only for equal amplitudes; C: the average; D: the constructive case.')

# I5 易：反相波源
mc(T, 1,
    r'兩個點波源 S$_1$ 和 S$_2$ 以相同頻率但反相振動，產生波長為 $\lambda$ 的水波。P 點與兩個波源的距離為 $\text{S}_1\text{P}=\text{S}_2\text{P}+\lambda$。P 點出現哪一種干涉？',
    r'Two point sources S$_1$ and S$_2$ vibrate at the same frequency but in antiphase, producing water waves of wavelength $\lambda$. Point P is such that $\text{S}_1\text{P}=\text{S}_2\text{P}+\lambda$. What type of interference occurs at P?',
    DES, [CON, ('時而建設性、時而相消', 'alternately constructive and destructive'), ('沒有干涉', 'no interference')], 'C',
    r'程差為 $\lambda$，若波源同相應是建設性干涉；但兩波源反相，結果相反，所以 P 點是相消干涉。B：波源相干，干涉情況不隨時間改變。',
    r'The path difference is $\lambda$, which would give constructive interference for in-phase sources; since the sources are in antiphase the result is reversed, so P is destructive. B: the sources are coherent, so the interference does not change with time.')

# I6 易：線圖
mc(T, 1,
    r'兩列水波在 P 點相遇。下圖顯示單獨由 S$_1$ 及單獨由 S$_2$ 產生的波在 P 點的位移–時間線圖。兩列波同時存在時，P 點水面振動的振幅是多少？',
    r'Two water waves meet at point P. The graphs show the displacement–time graphs at P of the wave from S$_1$ alone and the wave from S$_2$ alone. What is the amplitude of vibration of the water at P when both waves are present?',
    '4 mm', ['0', '2 mm', '8 mm'], 'C',
    r'兩幅線圖同時到達最大值，兩列波同相，建設性干涉：振幅 $=2+2=4$ mm。A：誤當作反相；B：只取一列波；D：把峰至峰的距離當作振幅。',
    r'The two graphs reach their maxima at the same time, so the waves are in phase (constructive): amplitude $=2+2=4$ mm. A: wrongly taken as antiphase; B: one wave only; D: the peak-to-peak value taken as amplitude.',
    **figs(wavegraph_ticks, 2, 2, 0.0))

# I7 易：程差換算
lam, pd = 0.80, 2.0
mc(T, 1,
    r'兩個同相波源產生波長為 0.80 cm 的水波。P 點與兩個波源的距離相差 2.0 cm。下列哪一項正確？',
    r'Two in-phase sources produce water waves of wavelength 0.80 cm. The distances of point P from the two sources differ by 2.0 cm. Which of the following is correct?',
    (r'程差 $=2.5\lambda$；相消干涉', r'path difference $=2.5\lambda$; destructive interference'),
    [(r'程差 $=2.5\lambda$；建設性干涉', r'path difference $=2.5\lambda$; constructive interference'),
     (r'程差 $=0.4\lambda$；相消干涉', r'path difference $=0.4\lambda$; destructive interference'),
     (r'程差 $=1.6\lambda$；建設性干涉', r'path difference $=1.6\lambda$; constructive interference')], 'A',
    r'$\dfrac{2.0}{0.80}=%s$，程差 $=2.5\lambda=(2+\frac{1}{2})\lambda$，同相波源在此出現相消干涉。B 判斷錯誤；C 把 $\lambda$ 除以程差；D 把兩數相乘。' % sf(pd / lam, 2),
    r'$\dfrac{2.0}{0.80}=%s$, so the path difference $=2.5\lambda=(2+\frac{1}{2})\lambda$; for in-phase sources this gives destructive interference. B: wrong conclusion; C: $\lambda$ divided by the path difference; D: the two numbers multiplied.' % sf(pd / lam, 2))

# I8 易：相消干涉處水面
mc(T, 1,
    r'兩列振幅相同的相干水波在 P 點相遇，P 點出現相消干涉。P 點的水面會怎樣？',
    r'Two coherent water waves of equal amplitude meet at point P, where destructive interference occurs. What happens to the water surface at P?',
    ('保持平靜，不上下振動', 'It stays calm and does not move up and down'),
    [('一直是波谷', 'It is always a trough'),
     ('以兩倍振幅上下振動', 'It vibrates up and down with twice the amplitude'),
     ('時而平靜，時而以兩倍振幅振動', 'It is sometimes calm and sometimes vibrates with twice the amplitude')], 'D',
    r'兩列振幅相同的波在 P 點反相相遇，位移時刻大小相等、方向相反，合成位移恆為零，水面保持平靜。A 錯在位移不是恆為負；B 是建設性干涉；C：相干波源的干涉情況不會隨時間改變。',
    r'The two equal-amplitude waves meet in antiphase at P, so their displacements are always equal and opposite and the resultant is always zero: the water stays calm. A: the displacement is not always negative; B is the constructive case; C: with coherent sources the interference does not change with time.')

# I9 中：建設性干涉點的運動
mc(T, 2,
    r'兩個同相波源產生頻率相同、振幅相同的水波。在 $t=0$ 時，兩個波峰在 P 點相遇。$T$ 為水波的周期。下列哪些敘述正確？\\(1) 在 $t=\frac{T}{4}$ 時，P 點的水面處於平衡位置。\\(2) 在 $t=\frac{T}{2}$ 時，兩個波谷在 P 點相遇。\\(3) 在 $t=\frac{T}{2}$ 時，P 點出現相消干涉。',
    r'Two in-phase sources produce water waves of the same frequency and amplitude. At $t=0$, two crests meet at point P. $T$ is the period of the waves. Which of the following statements are correct?\\(1) At $t=\frac{T}{4}$, the water surface at P is at its equilibrium position.\\(2) At $t=\frac{T}{2}$, two troughs meet at P.\\(3) At $t=\frac{T}{2}$, destructive interference occurs at P.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'P 點是建設性干涉的位置，水面以最大振幅振動：$\frac{T}{4}$ 後兩列波都處於平衡位置 (1)，$\frac{T}{2}$ 後兩個波谷相遇 (2)。P 點一直是建設性干涉，只是位移隨時間改變，所以 (3) 錯。',
    r'P is a point of constructive interference and the water vibrates with maximum amplitude: after $\frac{T}{4}$ both waves are at equilibrium (1), and after $\frac{T}{2}$ two troughs meet (2). P remains a point of constructive interference; only the displacement changes, so (3) is wrong.')

# I10 易：揚聲器
lam, r1, r2 = 0.40, 3.60, 3.00
pd = r1 - r2
mc(T, 1,
    r'兩個揚聲器由同一部訊號產生器推動，發出波長為 0.40 m 的同相聲波。一名學生站在 P 點，與兩個揚聲器的距離分別為 3.00 m 和 3.60 m。他聽到的聲音是',
    r'Two loudspeakers driven by the same signal generator emit sound waves of wavelength 0.40 m in phase. A student stands at P, 3.00 m and 3.60 m from the two loudspeakers. The sound he hears is',
    ('微弱，因為程差是 $1.5\\lambda$', 'soft, because the path difference is $1.5\\lambda$'),
    [('響亮，因為程差是 $1.5\\lambda$', 'loud, because the path difference is $1.5\\lambda$'),
     ('響亮，因為程差是 $0.6\\lambda$', 'loud, because the path difference is $0.6\\lambda$'),
     ('微弱，因為程差是 $0.6\\lambda$', 'soft, because the path difference is $0.6\\lambda$')], 'D',
    r'程差 $=3.60-3.00=%s$ m $=\dfrac{0.60}{0.40}\lambda=1.5\lambda$，同相波源出現相消干涉，聲音微弱。B、C 把 0.60 m 直接當作波長的倍數。' % sf(pd, 2),
    r'Path difference $=3.60-3.00=%s$ m $=\dfrac{0.60}{0.40}\lambda=1.5\lambda$; for in-phase sources this is destructive, so the sound is soft. B, C: 0.60 m wrongly taken as the number of wavelengths.' % sf(pd, 2))

# I11 中：反相波源求可能波長（建設性）
pd = 4.8
mc(T, 2,
    r'兩個點波源以相同頻率但反相振動。P 點與兩個波源的程差為 4.8 cm。若 P 點出現建設性干涉，水波的波長可以是',
    r'Two point sources vibrate at the same frequency but in antiphase. The path difference at point P is 4.8 cm. If constructive interference occurs at P, the wavelength of the water waves could be',
    '3.2 cm', ['2.4 cm', '1.6 cm', '1.2 cm'], 'A',
    r'反相波源：建設性干涉的程差 $=(n+\frac{1}{2})\lambda$。$4.8=1.5\lambda$ 得 $\lambda=%s$ cm。2.4 cm、1.6 cm、1.2 cm 令程差為 $2\lambda$、$3\lambda$、$4\lambda$，對反相波源是相消干涉。' % sf(pd / 1.5, 2),
    r'For antiphase sources, constructive interference needs path difference $=(n+\frac{1}{2})\lambda$. $4.8=1.5\lambda$ gives $\lambda=%s$ cm. 2.4 cm, 1.6 cm and 1.2 cm make the path difference $2\lambda$, $3\lambda$ and $4\lambda$, which are destructive for antiphase sources.' % sf(pd / 1.5, 2))

# I12 中：f、v
f, v, r1, r2 = 6.0, 18.0, 16.5, 12.0
lam = v / f
pd = r1 - r2
mc(T, 2,
    r'兩個同相浸入器以 6.0 Hz 振動，水波的波速為 18 cm s$^{-1}$。P 點與兩個浸入器的距離分別為 16.5 cm 和 12.0 cm。P 點出現哪一種干涉？以波長表示的程差是多少？',
    r'Two in-phase dippers vibrate at 6.0 Hz and the water waves travel at 18 cm s$^{-1}$. Point P is 16.5 cm and 12.0 cm from the two dippers. What type of interference occurs at P, and what is the path difference in terms of wavelength?',
    (r'相消干涉，$1.5\lambda$', r'destructive, $1.5\lambda$'),
    [(r'建設性干涉，$1.5\lambda$', r'constructive, $1.5\lambda$'),
     (r'建設性干涉，$4.5\lambda$', r'constructive, $4.5\lambda$'),
     (r'相消干涉，$0.25\lambda$', r'destructive, $0.25\lambda$')], 'B',
    r'$\lambda=\dfrac{v}{f}=\dfrac{18}{6.0}=%s$ cm；程差 $=%s$ cm $=1.5\lambda$，同相波源，相消干涉。C 沒有把 cm 換成波長；D 把程差除以波速（$4.5\div18$）。' % (sf(lam, 2), sf(pd, 2)),
    r'$\lambda=\dfrac{v}{f}=\dfrac{18}{6.0}=%s$ cm; path difference $=%s$ cm $=1.5\lambda$; in-phase sources, so destructive. C: cm not converted to wavelengths; D: the path difference divided by the wave speed ($4.5\div18$).' % (sf(lam, 2), sf(pd, 2)))
assert near(pd / lam, 1.5)

# I13 中：判斷題
mc(T, 2,
    r'兩個點波源 S$_1$ 和 S$_2$ 同相振動，頻率相同，但 S$_1$ 產生的水波振幅較大。下列哪些敘述正確？\\(1) 相消干涉的位置仍有水面振動。\\(2) 建設性干涉的位置，水面的位移恆為最大。\\(3) 只要兩波源的相位差保持不變，干涉圖樣便穩定。',
    r'Two point sources S$_1$ and S$_2$ vibrate in phase with the same frequency, but the waves from S$_1$ have a larger amplitude. Which of the following statements are correct?\\(1) The water still vibrates at positions of destructive interference.\\(2) At positions of constructive interference, the displacement of the water is always maximum.\\(3) The interference pattern is stable as long as the phase difference between the sources stays constant.',
    st('13'), [st('1'), st('12'), st('23')], 'B',
    r'(1) 對：振幅不同，相消干涉只抵消一部分，合成振幅 $=A_1-A_2\neq0$。(2) 錯：建設性干涉處的「振幅」最大，但位移仍隨時間在 $+A$ 與 $-A$ 之間改變。(3) 對：頻率相同而相位差恆定，即相干波源，圖樣穩定。',
    r'(1) Correct: with unequal amplitudes the cancellation is only partial, resultant amplitude $=A_1-A_2\neq0$. (2) Wrong: the amplitude is maximum, but the displacement still varies between $+A$ and $-A$. (3) Correct: same frequency with constant phase difference means coherent sources, giving a stable pattern.')

# I14 中：水深改變
f, v1, v2, pd = 10.0, 24.0, 20.0, 6.0
l1, l2 = v1 / f, v2 / f
mc(T, 2,
    r'兩個同相浸入器以 10 Hz 振動，水波的波速為 24 cm s$^{-1}$。P 點的程差為 6.0 cm。若把整個水波槽的水變淺，令波速變為 20 cm s$^{-1}$（頻率不變），P 點的干涉情況怎樣改變？',
    r'Two in-phase dippers vibrate at 10 Hz and the water waves travel at 24 cm s$^{-1}$. The path difference at P is 6.0 cm. If the water in the whole tank is made shallower so that the wave speed becomes 20 cm s$^{-1}$ (frequency unchanged), how does the interference at P change?',
    ('由相消干涉變為建設性干涉', 'from destructive to constructive'),
    [('由建設性干涉變為相消干涉', 'from constructive to destructive'),
     ('一直是建設性干涉', 'remains constructive'),
     ('一直是相消干涉', 'remains destructive')], 'D',
    r'原來 $\lambda=\dfrac{24}{10}=%s$ cm，程差 $=\dfrac{6.0}{2.4}\lambda=%s\lambda$，相消；之後 $\lambda=\dfrac{20}{10}=%s$ cm，程差 $=%s\lambda$，建設性。' % (sf(l1, 2), sf(pd / l1, 2), sf(l2, 2), sf(pd / l2, 1)),
    r'Originally $\lambda=\dfrac{24}{10}=%s$ cm and the path difference $=\dfrac{6.0}{2.4}\lambda=%s\lambda$ (destructive); afterwards $\lambda=\dfrac{20}{10}=%s$ cm and the path difference $=%s\lambda$ (constructive).' % (sf(l1, 2), sf(pd / l1, 2), sf(l2, 2), sf(pd / l2, 1)))
assert near(pd / l1, 2.5) and near(pd / l2, 3)

# I15 中：改為反相
mc(T, 2,
    r'兩個浸入器原本同相振動。P 點的程差為 $2\lambda$。若調校其中一個浸入器，令兩者變為反相振動（頻率不變），P 點會怎樣？',
    r'Two dippers originally vibrate in phase. The path difference at P is $2\lambda$. If one dipper is adjusted so that the two vibrate in antiphase (frequency unchanged), what happens at P?',
    ('由建設性干涉變為相消干涉', 'It changes from constructive to destructive interference'),
    [('仍是建設性干涉，因為程差不變', 'It remains constructive because the path difference is unchanged'),
     ('由相消干涉變為建設性干涉', 'It changes from destructive to constructive interference'),
     ('干涉圖樣消失，因為兩波源不再相干', 'The pattern disappears because the sources are no longer coherent')], 'C',
    r'同相時程差 $2\lambda$ 為建設性干涉。波源變反相，等於其中一列波多了半個波長的「相差」，所有位置的干涉情況對調，P 點變為相消。D：反相但相位差恆定，仍是相干波源。',
    r'With in-phase sources, a path difference of $2\lambda$ gives constructive interference. Making the sources antiphase adds half a cycle to one wave, so every position swaps its type: P becomes destructive. D: antiphase sources with a constant phase difference are still coherent.')

# I16 中：最低頻率令 P 相消
pd, v = 3.0, 24.0
fmin = v / (2 * pd)
mc(T, 2,
    r'兩個同相波源產生水波，波速為 24 cm s$^{-1}$。P 點的程差為 3.0 cm。要令 P 點出現相消干涉，波源的最低頻率是多少？',
    r'Two in-phase sources produce water waves travelling at 24 cm s$^{-1}$. The path difference at P is 3.0 cm. What is the lowest frequency of the sources for destructive interference at P?',
    sf(fmin, 2) + ' Hz', [sf(v / pd, 2) + ' Hz', sf(v / (2 * pd) * 3, 2) + ' Hz', sf(v / (4 * pd), 2) + ' Hz'], 'B',
    r'相消干涉：程差 $=(n+\frac{1}{2})\lambda$。頻率最低即波長最長：$3.0=\frac{1}{2}\lambda$，$\lambda=6.0$ cm，$f=\dfrac{24}{6.0}=%s$ Hz。A：程差 $=\lambda$（建設性）；C：程差 $=1.5\lambda$，不是最低；D：誤以為 $\lambda=4\times$ 程差。' % sf(fmin, 2),
    r'Destructive: path difference $=(n+\frac{1}{2})\lambda$. Lowest frequency means longest wavelength: $3.0=\frac{1}{2}\lambda$, $\lambda=6.0$ cm, $f=\dfrac{24}{6.0}=%s$ Hz. A: path difference $=\lambda$ (constructive); C: $1.5\lambda$, not the lowest; D: wrongly took $\lambda=4\times$ path difference.' % sf(fmin, 2))

# I17 中：波峰遇波谷，半周期後
mc(T, 2,
    r'下圖顯示兩個同相波源 S$_1$ 和 S$_2$ 在某一刻產生的水波（只畫出一側），兩列波振幅相同。實線表示波峰，虛線表示波谷。Q 點位於 S$_1$ 的一個波峰與 S$_2$ 的一個波谷的交點。下列哪些敘述正確？\\(1) 半個周期後，S$_1$ 的波谷與 S$_2$ 的波峰在 Q 點相遇。\\(2) Q 點的水面一直保持平靜。\\(3) 半個周期後，Q 點出現建設性干涉。',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant (one side only). The two waves have equal amplitudes. Solid lines represent crests and dashed lines represent troughs. Point Q is where a crest from S$_1$ meets a trough from S$_2$. Which of the following statements are correct?\\(1) Half a period later, a trough from S$_1$ meets a crest from S$_2$ at Q.\\(2) The water at Q always stays calm.\\(3) Half a period later, constructive interference occurs at Q.',
    st('12'), [st('1'), st('23'), st('123')], 'C',
    r'半個周期後，兩列波在 Q 點的位移都反轉，變成波谷遇波峰 (1)。Q 點的程差固定（$0.5\lambda$），一直是相消干涉；振幅相同，水面一直平靜 (2)。(3) 錯：干涉情況不隨時間改變。',
    r'Half a period later both displacements at Q are reversed, so a trough meets a crest (1). The path difference at Q is fixed ($0.5\lambda$), so it is always destructive; with equal amplitudes the water stays calm (2). (3) is wrong: the type of interference does not change with time.',
    **figs(twosrc, 3, [('Q', 2, 2.5, 'above left')]))

# I18 難：反相波源表格
lam = 1.4
rows = [('X', 9.1, 7.0), ('Y', 6.3, 9.1), ('Z', 12.6, 11.9)]
pds = [abs(a - b) / lam for _, a, b in rows]
assert all(near(x, y) for x, y in zip(pds, [1.5, 2.0, 0.5]))
mc(T, 3,
    r'兩個點波源 S$_1$ 和 S$_2$ 以相同頻率但反相振動，產生波長為 1.4 cm 的水波。下表列出水面上 X、Y、Z 三點與兩個波源的距離。哪些點出現建設性干涉？',
    r'Two point sources S$_1$ and S$_2$ vibrate at the same frequency but in antiphase, producing water waves of wavelength 1.4 cm. The table lists the distances of points X, Y and Z from the two sources. At which points does constructive interference occur?',
    ('只有 X 和 Z', 'X and Z only'), [('只有 X', 'X only'), ('只有 Y', 'Y only'), ('只有 Y 和 Z', 'Y and Z only')], 'B',
    r'程差：X $=2.1$ cm $=1.5\lambda$；Y $=2.8$ cm $=2\lambda$；Z $=0.7$ cm $=0.5\lambda$。反相波源的建設性干涉條件是程差 $=(n+\frac{1}{2})\lambda$，所以 X 和 Z 是建設性；Y（$2\lambda$）是相消。C 套用了同相波源的條件。',
    r'Path differences: X $=2.1$ cm $=1.5\lambda$; Y $=2.8$ cm $=2\lambda$; Z $=0.7$ cm $=0.5\lambda$. For antiphase sources, constructive interference needs $(n+\frac{1}{2})\lambda$, so X and Z are constructive; Y ($2\lambda$) is destructive. C applies the in-phase condition.',
    fig_zh=table('zh', [('點', ['X', 'Y', 'Z']), ('與 S$_1$ 的距離 / cm', ['9.1', '6.3', '12.6']), ('與 S$_2$ 的距離 / cm', ['7.0', '9.1', '11.9'])], hw=3.6),
    fig_en=table('en', [('point', ['X', 'Y', 'Z']), ('distance from S$_1$ / cm', ['9.1', '6.3', '12.6']), ('distance from S$_2$ / cm', ['7.0', '9.1', '11.9'])], hw=4.0))

# I19 中：反相、振幅不同
A1, A2 = 4.0, 1.5
mc(T, 2,
    r'兩個點波源以相同頻率但反相振動。在 P 點，單獨由 S$_1$ 產生的水波振幅為 4.0 mm，單獨由 S$_2$ 產生的水波振幅為 1.5 mm。P 點的程差為 $3\lambda$。P 點水面振動的振幅是多少？',
    r'Two point sources vibrate at the same frequency but in antiphase. At point P, the amplitude of the waves from S$_1$ alone is 4.0 mm and that from S$_2$ alone is 1.5 mm. The path difference at P is $3\lambda$. What is the amplitude of vibration of the water at P?',
    sf(A1 - A2, 2) + ' mm', [sf(A1 + A2, 2) + ' mm', '0', sf(A1, 2) + ' mm'], 'A',
    r'程差為波長整數倍，但兩波源反相，所以 P 點是相消干涉：振幅 $=4.0-1.5=%s$ mm。B 套用了同相波源的結果；C：振幅不同，不能完全抵消；D：忽略了 S$_2$ 的波。' % sf(A1 - A2, 2),
    r'The path difference is a whole number of wavelengths, but the sources are in antiphase, so P is destructive: amplitude $=4.0-1.5=%s$ mm. B applies the in-phase result; C: unequal amplitudes cannot cancel completely; D ignores the wave from S$_2$.' % sf(A1 - A2, 2))

# I20 中：能量
mc(T, 2,
    r'兩個相干波源在水波槽中產生干涉圖樣。下列哪些敘述正確？\\(1) 在相消干涉的位置，水波的能量被消滅。\\(2) 能量重新分佈：建設性干涉的位置得到較多能量。\\(3) 兩列波仍會穿過相消干涉的位置繼續傳播。',
    r'Two coherent sources produce an interference pattern in a ripple tank. Which of the following statements are correct?\\(1) At positions of destructive interference, the energy of the waves is destroyed.\\(2) The energy is redistributed: positions of constructive interference receive more energy.\\(3) The two waves still pass through the positions of destructive interference and continue to travel.',
    st('23'), [st('2'), st('12'), st('123')], 'A',
    r'(1) 錯：能量守恆，干涉只是把能量重新分佈 (2)。(3) 對：兩列波各自穿過相遇位置繼續前進，離開後不受影響，只是在相遇處的位移互相疊加。',
    r'(1) Wrong: energy is conserved; interference only redistributes it (2). (3) Correct: each wave passes through the meeting point and travels on unaffected; only their displacements add where they meet.')

# I21 中：揚聲器 f、v
f, v, r1, r2 = 850.0, 340.0, 4.50, 4.10
lam = v / f
mc(T, 2,
    r'兩個揚聲器由同一部訊號產生器推動，發出頻率為 850 Hz 的同相聲波。聲波在空氣中的速率為 340 m s$^{-1}$。P 點與兩個揚聲器的距離分別為 4.50 m 和 4.10 m。在 P 點聽到的聲音是',
    r'Two loudspeakers driven by the same signal generator emit sound of frequency 850 Hz in phase. The speed of sound in air is 340 m s$^{-1}$. Point P is 4.50 m and 4.10 m from the two loudspeakers. The sound heard at P is',
    ('響亮，程差 $=\\lambda$', 'loud, path difference $=\\lambda$'),
    [('微弱，程差 $=\\lambda$', 'soft, path difference $=\\lambda$'),
     ('微弱，程差 $=0.5\\lambda$', 'soft, path difference $=0.5\\lambda$'),
     ('響亮，程差 $=2\\lambda$', 'loud, path difference $=2\\lambda$')], 'D',
    r'$\lambda=\dfrac{340}{850}=%s$ m；程差 $=4.50-4.10=0.40$ m $=\lambda$，同相波源，建設性干涉，聲音響亮。A：判斷錯誤；B：把 $\lambda$ 算成 0.80 m；C：把 $\lambda$ 算成 0.20 m。' % sf(lam, 2),
    r'$\lambda=\dfrac{340}{850}=%s$ m; path difference $=4.50-4.10=0.40$ m $=\lambda$; in-phase sources, so constructive and loud. A: wrong conclusion; B: $\lambda$ taken as 0.80 m; C: $\lambda$ taken as 0.20 m.' % sf(lam, 2))
assert near(r1 - r2, lam)

# I22 中：選合成線圖
mcfig(T, 2,
    r'兩列水波在 P 點相遇。下圖顯示單獨由 S$_1$ 及單獨由 S$_2$ 產生的波在 P 點的位移–時間線圖。哪一幅圖最能表示兩列波同時存在時 P 點的位移 $s$（mm）隨時間 $t$ 的變化？',
    r'Two water waves meet at point P. The graphs show the displacement–time graphs at P of the wave from S$_1$ alone and the wave from S$_2$ alone. Which graph best shows how the displacement $s$ (mm) at P varies with time $t$ when both waves are present?',
    'C',
    r'兩列波反相（一列到達最大值時另一列到達最小值），相消干涉：合成振幅 $=2-1=1$ mm，相位與振幅較大的 S$_1$ 波相同。A 把振幅相加；B 相位與 S$_2$ 相同；D 誤以為完全抵消。',
    r'The two waves are in antiphase (one is at its maximum when the other is at its minimum): destructive, resultant amplitude $=2-1=1$ mm, in phase with the larger wave from S$_1$. A adds the amplitudes; B is in phase with the S$_2$ wave; D assumes complete cancellation.',
    fig_zh=stack(wavegraph_ticks('zh', 2, 1, 0.5), res4('zh', [(3, 0.0), (1, 0.5), (1, 0.0), (0, 0.0)]), 6.4),
    fig_en=stack(wavegraph_ticks('en', 2, 1, 0.5), res4('en', [(3, 0.0), (1, 0.5), (1, 0.0), (0, 0.0)]), 6.4))

# I23 中：咪高峰沿直線
mc(T, 2,
    r'兩個同相揚聲器發出同一頻率的聲音。一個咪高峰由兩個揚聲器的垂直平分線上的 O 點出發，沿一條與兩個揚聲器連線平行的直線移動。在 O 點聲音響亮；離開 O 後，咪高峰在 P 點第二次錄得響亮聲音，之後在 Q 點錄得下一個微弱聲音。Q 點的程差是多少？',
    r'Two in-phase loudspeakers emit sound of the same frequency. A microphone starts at point O on the perpendicular bisector of the loudspeakers and moves along a line parallel to the line joining them. The sound at O is loud. After leaving O, the microphone records a loud sound for the second time at P, and then the next soft sound at Q. What is the path difference at Q?',
    r'$2.5\lambda$', [r'$1.5\lambda$', r'$3\lambda$', r'$3.5\lambda$'], 'A',
    r'O 點程差為 0；離開 O 後第一、第二次響亮的位置程差為 $\lambda$、$2\lambda$，所以 P 點程差 $=2\lambda$。下一個微弱聲音的程差 $=2\lambda+0.5\lambda=2.5\lambda$。B 是第二個微弱位置；C 是下一個響亮位置。',
    r'At O the path difference is 0. The first and second loud positions after O have path differences $\lambda$ and $2\lambda$, so P has $2\lambda$. The next soft position has $2\lambda+0.5\lambda=2.5\lambda$. B is the second soft position; C is the next loud position.')

# I24 難：由相鄰極大與極小求波長
pP, pQ = 6.0, 7.5
lam = 2 * (pQ - pP)
mc(T, 3,
    r'兩個同相波源產生水波。P 點出現建設性干涉，Q 點出現相消干涉。P 點的程差為 6.0 cm，Q 點的程差為 7.5 cm；程差介乎 6.0 cm 與 7.5 cm 之間的位置，沒有其他建設性或相消干涉的位置。水波的波長是多少？',
    r'Two in-phase sources produce water waves. Constructive interference occurs at P and destructive interference at Q. The path difference is 6.0 cm at P and 7.5 cm at Q, and there are no other positions of constructive or destructive interference with path differences between 6.0 cm and 7.5 cm. What is the wavelength of the water waves?',
    sf(lam, 2) + ' cm', ['1.5 cm', '6.0 cm', '0.75 cm'], 'C',
    r'相鄰的建設性與相消干涉位置，程差相差 $\frac{1}{2}\lambda$：$7.5-6.0=\frac{1}{2}\lambda$，$\lambda=%s$ cm。驗算：P 點程差 $=2\lambda$（建設性），Q 點 $=2.5\lambda$（相消）。A 把 1.5 cm 當作 $\lambda$；B 把 P 點的程差當作 $\lambda$；D 把 1.5 cm 除以 2。' % sf(lam, 2),
    r'Adjacent constructive and destructive positions differ in path difference by $\frac{1}{2}\lambda$: $7.5-6.0=\frac{1}{2}\lambda$, $\lambda=%s$ cm. Check: P has $2\lambda$ (constructive) and Q has $2.5\lambda$ (destructive). A takes 1.5 cm as $\lambda$; B takes the path difference at P as $\lambda$; D halves 1.5 cm.' % sf(lam, 2))
assert near(pP / lam, 2) and near(pQ / lam, 2.5)

# I25 難：反相、波長範圍內有多少個值令 P 建設性
pd = 10.5
vals = [pd / (n + 0.5) for n in range(0, 20) if 2.0 <= pd / (n + 0.5) <= 5.0]
mc(T, 3,
    r'兩個點波源以相同頻率但反相振動。P 點的程差為 10.5 cm。若起波器的頻率可以調校，令水波的波長在 2.0 cm 至 5.0 cm 之間改變，有多少個波長數值能令 P 點出現建設性干涉？',
    r'Two point sources vibrate at the same frequency but in antiphase. The path difference at P is 10.5 cm. If the frequency of the vibrator can be adjusted so that the wavelength varies between 2.0 cm and 5.0 cm, how many values of wavelength would give constructive interference at P?',
    str(len(vals)), ['2', '4', '5'], 'B',
    r'反相波源的建設性條件：$10.5=(n+\frac{1}{2})\lambda$，$\lambda=\dfrac{10.5}{n+0.5}$。在 2.0–5.0 cm 之內的有 %s cm，共 %d 個。若誤用同相條件 $10.5=n\lambda$，會得 3.5 cm、2.625 cm、2.1 cm 等不同結果。' % ('、'.join(sf(x, 3) for x in vals), len(vals)),
    r'For antiphase sources, constructive needs $10.5=(n+\frac{1}{2})\lambda$, $\lambda=\dfrac{10.5}{n+0.5}$. Those within 2.0–5.0 cm are %s cm: %d values. Using the in-phase condition $10.5=n\lambda$ by mistake gives different values such as 3.5 cm, 2.625 cm and 2.1 cm.' % (', '.join(sf(x, 3) for x in vals), len(vals)))
assert len(vals) == 3

# I26 難：頻率由 4 Hz 增至 12 Hz，P 相消多少次
pd, v = 9.0, 18.0
ns = [k + 0.5 for k in range(0, 30) if 4 < v * (k + 0.5) / pd < 12]
mc(T, 3,
    r'兩個同相波源產生水波，波速為 18 cm s$^{-1}$。P 點的程差為 9.0 cm。把波源的頻率由 4.0 Hz 慢慢增至 12 Hz，期間 P 點會出現多少次相消干涉？',
    r'Two in-phase sources produce water waves travelling at 18 cm s$^{-1}$. The path difference at P is 9.0 cm. The frequency of the sources is slowly increased from 4.0 Hz to 12 Hz. How many times does destructive interference occur at P during this process?',
    str(len(ns)), ['3', '5', '9'], 'A',
    r'$\lambda$ 由 $\dfrac{18}{4.0}=4.5$ cm 減至 $\dfrac{18}{12}=1.5$ cm，程差 $\dfrac{9.0}{\lambda}$ 由 $2\lambda$ 增至 $6\lambda$。相消干涉出現在程差 $=2.5\lambda$、$3.5\lambda$、$4.5\lambda$、$5.5\lambda$ 時，共 4 次（對應 %s Hz）。B 漏數；C 是建設性干涉的次數（包括起點和終點）；D 把建設性（包括起點和終點）和相消的次數合計。' % '、'.join(sf(v * k / pd, 2) for k in ns),
    r'$\lambda$ decreases from $\dfrac{18}{4.0}=4.5$ cm to $\dfrac{18}{12}=1.5$ cm, so the path difference $\dfrac{9.0}{\lambda}$ rises from $2\lambda$ to $6\lambda$. Destructive interference occurs at $2.5\lambda$, $3.5\lambda$, $4.5\lambda$ and $5.5\lambda$: 4 times (at %s Hz). B: miscounted; C is the number of constructive cases (including both ends); D adds the constructive cases (including both ends) and the destructive ones.' % ', '.join(sf(v * k / pd, 2) for k in ns))
assert len(ns) == 4

# I27 難：移動 S1
mc(T, 3,
    r'兩個同相波源 S$_1$ 和 S$_2$ 產生波長為 $\lambda$ 的水波。P 點在 S$_1$S$_2$ 的垂直平分線上。若把 S$_1$ 沿 PS$_1$ 的延長線向遠離 P 的方向慢慢移動（S$_2$ 不動），S$_1$ 最少要移動多少距離，P 點才會第一次出現相消干涉？',
    r'Two in-phase sources S$_1$ and S$_2$ produce water waves of wavelength $\lambda$. Point P is on the perpendicular bisector of S$_1$S$_2$. If S$_1$ is slowly moved away from P along the line PS$_1$ extended (S$_2$ fixed), what is the minimum distance S$_1$ must move for destructive interference to occur at P for the first time?',
    r'$\dfrac{\lambda}{2}$', [r'$\dfrac{\lambda}{4}$', r'$\lambda$', r'$2\lambda$'], 'B',
    r'原來 $\text{S}_1\text{P}=\text{S}_2\text{P}$，程差 0（建設性）。S$_1$ 沿 PS$_1$ 方向移開 $x$，$\text{S}_1\text{P}$ 增加 $x$，程差 $=x$。第一次相消：$x=\dfrac{\lambda}{2}$。A 是四分之一波長，程差不足；C 令程差為 $\lambda$，又是建設性。',
    r'Originally $\text{S}_1\text{P}=\text{S}_2\text{P}$, path difference 0 (constructive). Moving S$_1$ a distance $x$ away from P along PS$_1$ increases $\text{S}_1\text{P}$ by $x$, so the path difference is $x$. First destructive: $x=\dfrac{\lambda}{2}$. A is too small; C makes the path difference $\lambda$, constructive again.')

# I28 難：反相判斷
mc(T, 3,
    r'兩個點波源 S$_1$ 和 S$_2$ 以相同頻率但反相振動，兩列水波振幅相同。下列哪些敘述正確？\\(1) 程差為 $0.5\lambda$ 的位置出現建設性干涉。\\(2) S$_1$S$_2$ 的垂直平分線上，水面一直保持平靜。\\(3) 程差為 $2\lambda$ 的位置出現建設性干涉。',
    r'Two point sources S$_1$ and S$_2$ vibrate at the same frequency but in antiphase, and the two water waves have equal amplitudes. Which of the following statements are correct?\\(1) Constructive interference occurs where the path difference is $0.5\lambda$.\\(2) On the perpendicular bisector of S$_1$S$_2$, the water always stays calm.\\(3) Constructive interference occurs where the path difference is $2\lambda$.',
    st('12'), [st('1'), st('23'), st('13')], 'D',
    r'反相波源：程差 $=(n+\frac{1}{2})\lambda$ 為建設性 (1)，程差 $=n\lambda$（包括 0）為相消。垂直平分線上程差為 0，兩列波反相相遇，振幅相同，水面平靜 (2)。(3) 錯：$2\lambda$ 對反相波源是相消干涉。',
    r'Antiphase sources: path difference $=(n+\frac{1}{2})\lambda$ gives constructive (1), and $n\lambda$ (including 0) gives destructive. On the perpendicular bisector the path difference is 0, so the waves meet in antiphase; with equal amplitudes the water is calm (2). (3) Wrong: $2\lambda$ is destructive for antiphase sources.')

# I29 易：垂直平分線
mc(T, 1,
    r'兩個同相振動的點波源 S$_1$ 和 S$_2$ 在水波槽中產生水波。M 點與 S$_1$ 及 S$_2$ 的距離相同。M 點出現哪一種干涉？',
    r'Two point sources S$_1$ and S$_2$ vibrating in phase produce water waves in a ripple tank. Point M is at equal distances from S$_1$ and S$_2$. What type of interference occurs at M?',
    CON, [DES, ('視乎水波的波長而定', 'It depends on the wavelength'), ('視乎水波的振幅而定', 'It depends on the amplitude')], 'D',
    r'M 點程差為 0，兩列波總是同相到達，不論波長是多少，都出現建設性干涉。振幅只影響合成振幅的大小，不影響干涉種類。',
    r'The path difference at M is 0, so the two waves always arrive in phase and interfere constructively, whatever the wavelength. The amplitudes only affect the size of the resultant amplitude, not the type of interference.')

# I30 中：脈衝疊加
mc(T, 2,
    r'在一條長繩上，一個高 3 cm 的向上脈衝與一個深 1 cm 的向下脈衝相向而行，兩個脈衝的形狀闊度相同。在兩個脈衝完全重疊的一刻，重疊處繩子的位移是多少？',
    r'On a long rope, an upward pulse of height 3 cm and a downward pulse of depth 1 cm travel towards each other. The two pulses have the same shape and width. At the instant when the pulses overlap completely, what is the displacement of the rope there?',
    ('向上 2 cm', '2 cm upward'), [('向上 4 cm', '4 cm upward'), ('向下 2 cm', '2 cm downward'), ('0', '0')], 'C',
    r'疊加原理：合位移 $=(+3)+(-1)=+2$ cm，即向上 2 cm。A 把兩者大小直接相加；B 方向錯；D 誤以為完全抵消。兩個脈衝其後各自繼續前進，形狀不變。',
    r'Principle of superposition: resultant displacement $=(+3)+(-1)=+2$ cm, i.e. 2 cm upward. A adds the magnitudes; B has the wrong direction; D assumes complete cancellation. Afterwards each pulse continues unchanged.')

# I31 中：三點判斷
f, v = 12.0, 30.0
lam = v / f
pX, pY, pZ = 3.75, 5.0, 6.25
mc(T, 2,
    r'兩個同相浸入器以 12 Hz 振動，水波的波速為 30 cm s$^{-1}$。水面上 X、Y、Z 三點的程差分別為 3.75 cm、5.0 cm 和 6.25 cm。哪些點出現建設性干涉？\\(1) X\\(2) Y\\(3) Z',
    r'Two in-phase dippers vibrate at 12 Hz and the water waves travel at 30 cm s$^{-1}$. The path differences at points X, Y and Z are 3.75 cm, 5.0 cm and 6.25 cm respectively. At which points does constructive interference occur?\\(1) X\\(2) Y\\(3) Z',
    st('2'), [st('1'), st('13'), st('123')], 'A',
    r'$\lambda=\dfrac{30}{12}=%s$ cm。程差：X $=%s\lambda$，Y $=%s\lambda$，Z $=%s\lambda$。只有 Y 是波長的整數倍，出現建設性干涉；X、Z 是相消干涉。' % (sf(lam, 2), sf(pX / lam, 2), sf(pY / lam, 1), sf(pZ / lam, 2)),
    r'$\lambda=\dfrac{30}{12}=%s$ cm. Path differences: X $=%s\lambda$, Y $=%s\lambda$, Z $=%s\lambda$. Only Y is a whole number of wavelengths (constructive); X and Z are destructive.' % (sf(lam, 2), sf(pX / lam, 2), sf(pY / lam, 1), sf(pZ / lam, 2)))
assert near(pY / lam, 2) and near(pX / lam, 1.5)

# I32 難：延長線上的點
d = 5.0
mc(T, 3,
    r'兩個同相浸入器 S$_1$ 和 S$_2$ 相距 5.0 cm，如下圖所示。P 是 S$_1$S$_2$ 延長線上、S$_2$ 外側的一點。水波的波長取以下哪一個數值時，延長線上（S$_2$ 外側）所有位置都出現相消干涉？',
    r'Two in-phase dippers S$_1$ and S$_2$ are 5.0 cm apart, as shown. P is a point on the line S$_1$S$_2$ extended, beyond S$_2$. For which of the following wavelengths does destructive interference occur at every position on the extended line beyond S$_2$?',
    '2.0 cm', ['2.5 cm', '1.25 cm', '5.0 cm'], 'D',
    r'延長線上任何一點的程差都等於兩浸入器的距離 5.0 cm。相消干涉需要 $5.0=(n+\frac{1}{2})\lambda$：$\lambda=2.0$ cm 時程差 $=2.5\lambda$，符合。2.5 cm、1.25 cm、5.0 cm 令程差為 $2\lambda$、$4\lambda$、$\lambda$，都是建設性干涉。',
    r'Every point on the extended line has a path difference equal to the separation, 5.0 cm. Destructive interference needs $5.0=(n+\frac{1}{2})\lambda$: $\lambda=2.0$ cm gives $2.5\lambda$. 2.5 cm, 1.25 cm and 5.0 cm give $2\lambda$, $4\lambda$ and $\lambda$, all constructive.',
    **figs(extline, '5.0 cm'))

# I33 中：最大與最小振幅之比
mc(T, 2,
    r'兩個同相波源產生的水波在某區域相遇，兩列波在該區域的振幅分別為 $2A$ 和 $A$。干涉圖樣中，最大振幅與最小振幅之比是多少？',
    r'Water waves from two in-phase sources meet in a region, where their amplitudes are $2A$ and $A$. What is the ratio of the maximum amplitude to the minimum amplitude in the interference pattern?',
    '3 : 1', ['2 : 1', '1 : 3', '3 : 2'], 'B',
    r'建設性干涉的振幅 $=2A+A=3A$；相消干涉的振幅 $=2A-A=A$。比例 $=3:1$。A 是兩列波振幅之比；C 把比例倒轉，是最小與最大振幅之比；D 把最小振幅當作 $2A$。',
    r'Constructive amplitude $=2A+A=3A$; destructive amplitude $=2A-A=A$. Ratio $=3:1$. A is the ratio of the two amplitudes; C inverts the ratio (minimum to maximum); D takes the minimum amplitude as $2A$.')

# =====================================================================
# 干涉 SQ（20）
# =====================================================================
# Q1 易：波峰波谷圖判斷
sq(T, 1,
    r'下圖顯示兩個同相波源 S$_1$ 和 S$_2$ 在某一刻產生的水波（只畫出一側），兩列波振幅相同。實線表示波峰，虛線表示波谷。',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant (one side only). The two waves have equal amplitudes. Solid lines represent crests and dashed lines represent troughs.',
    [P(3, 3, r'A、B、C 三點各出現建設性干涉還是相消干涉？', r'State whether constructive or destructive interference occurs at each of A, B and C.',
       r'A：建設性（波峰遇波峰）\quad 1\\B：相消（波谷遇波峰）\quad 1\\C：建設性（波谷遇波谷）\quad 1',
       r'A: constructive (crest meets crest) \quad 1\\B: destructive (trough meets crest) \quad 1\\C: constructive (trough meets trough) \quad 1', '1+1+1'),
     P(2, 3, r'描述 B 點的水面如何運動，並解釋。', r'Describe how the water surface at B moves, and explain.',
       r'B 點的水面保持平靜 \quad 1\\兩列波一直反相到達，位移大小相等、方向相反，互相抵消 \quad 1',
       r'the water at B stays calm \quad 1\\the two waves always arrive in antiphase; their displacements are equal and opposite and cancel \quad 1', '1+1')],
    **figs(twosrc, 3, [('A', 4, 3, 'above right'), ('B', 2.5, 2, 'right'), ('C', 1.5, 2.5, 'left')]))

# Q2 易：距離圖
lam, r1, r2 = 2.0, 12.0, 7.0
pd = r1 - r2
sq(T, 1,
    r'兩個同相振動的點波源 S$_1$ 和 S$_2$ 在水波槽中產生波長為 2.0 cm 的水波，兩列波在 P 點的振幅相同。P 點與兩個波源的距離如下圖所示。',
    r'Two point sources S$_1$ and S$_2$ vibrating in phase produce water waves of wavelength 2.0 cm in a ripple tank. The two waves have equal amplitudes at P. The distances of P from the sources are shown.',
    [P(1, 2, r'求 P 點的程差（以 cm 表示）。', r'Find the path difference at P in cm.',
       r'$12.0-7.0=%s$ cm \quad 1A' % sf(pd, 2), r'$12.0-7.0=%s$ cm \quad 1A' % sf(pd, 2), '1A'),
     P(1, 2, r'把程差以波長 $\lambda$ 表示。', r'Express the path difference in terms of the wavelength $\lambda$.',
       r'$\dfrac{5.0}{2.0}=2.5$，即 $2.5\lambda$ \quad 1A', r'$\dfrac{5.0}{2.0}=2.5$, i.e. $2.5\lambda$ \quad 1A', '1A'),
     P(1, 1, r'P 點出現哪一種干涉？', r'What type of interference occurs at P?',
       r'相消干涉 \quad 1A', r'destructive interference \quad 1A', '1A'),
     P(1, 2, r'描述 P 點水面的情況。', r'Describe the water surface at P.',
       r'保持平靜（不上下振動）\quad 1', r'it stays calm (does not move up and down) \quad 1', '1')],
    **figs(distfig, '12.0 cm', '7.0 cm'))

# Q3 易：相干波源
sq(T, 1,
    r'在水波槽中，兩個點浸入器固定在同一條由起波器推動的橫桿上，產生穩定的干涉圖樣。',
    r'In a ripple tank, two point dippers are fixed on the same bar driven by a vibrator, and a stable interference pattern is produced.',
    [P(2, 3, r'甚麼是「相干波源」？', r'What are "coherent sources"?',
       r'頻率相同 \quad 1\\相位差保持不變 \quad 1', r'same frequency \quad 1\\constant phase difference \quad 1', '1+1'),
     P(1, 2, r'解釋為何這兩個浸入器是相干波源。', r'Explain why the two dippers are coherent sources.',
       r'兩者由同一條橫桿推動，振動頻率相同，並一直同相 \quad 1', r'they are driven by the same bar, so they vibrate at the same frequency and always in phase \quad 1', '1'),
     P(2, 3, r'若改用兩部獨立的起波器分別推動兩個浸入器，兩者頻率相近但不完全相同。解釋為何看不到穩定的干涉圖樣。', r'If two separate vibrators are used to drive the dippers, with frequencies close to but not exactly equal to each other, explain why no stable interference pattern is seen.',
       r'兩波源的相位差不斷改變 \quad 1\\建設性和相消干涉的位置不斷移動，圖樣不穩定 \quad 1',
       r'the phase difference between the sources keeps changing \quad 1\\the positions of constructive and destructive interference keep moving, so the pattern is not stable \quad 1', '1+1')])

# Q4 易：線圖
sq(T, 1,
    r'兩列頻率相同的水波在 P 點相遇。下圖顯示單獨由 S$_1$ 及單獨由 S$_2$ 產生的波在 P 點的位移–時間線圖。',
    r'Two water waves of the same frequency meet at P. The graphs show the displacement–time graphs at P of the wave from S$_1$ alone and the wave from S$_2$ alone.',
    [P(1, 2, r'兩列波在 P 點同相還是反相？', r'Are the two waves in phase or in antiphase at P?',
       r'反相 \quad 1A', r'in antiphase \quad 1A', '1A'),
     P(1, 2, r'兩列波同時存在時，P 點水面振動的振幅是多少？', r'What is the amplitude of vibration of the water at P when both waves are present?',
       r'$3-1=2$ mm \quad 1A', r'$3-1=2$ mm \quad 1A', '1A'),
     P(1, 1, r'P 點出現哪一種干涉？', r'What type of interference occurs at P?',
       r'相消干涉 \quad 1A', r'destructive interference \quad 1A', '1A'),
     P(1, 2, r'若 S$_2$ 的波在 P 點的振幅也是 3 mm（相位不變），P 點的水面會怎樣？', r'If the amplitude of the wave from S$_2$ at P were also 3 mm (phase unchanged), what would happen to the water at P?',
       r'保持平靜（合成振幅為零）\quad 1', r'it would stay calm (zero resultant amplitude) \quad 1', '1')],
    **figs(wavegraph_ticks, 3, 1, 0.5))

# Q5 易：揚聲器
lam, r1, r2 = 0.68, 5.00, 3.98
pd = r1 - r2
sq(T, 1,
    r'兩個揚聲器 S$_1$ 和 S$_2$ 由同一部訊號產生器推動，發出波長為 0.68 m 的同相聲波。一名學生站在 P 點，P 點與兩個揚聲器的距離如下圖所示。',
    r'Two loudspeakers S$_1$ and S$_2$ driven by the same signal generator emit sound waves of wavelength 0.68 m in phase. A student stands at P. The distances of P from the loudspeakers are shown.',
    [P(2, 3, r'求 P 點的程差，並以波長表示。', r'Find the path difference at P and express it in terms of the wavelength.',
       r'$5.00-3.98=%s$ m \quad 1A\\$\dfrac{1.02}{0.68}=1.5$，即 $1.5\lambda$ \quad 1A' % sf(pd, 3),
       r'$5.00-3.98=%s$ m \quad 1A\\$\dfrac{1.02}{0.68}=1.5$, i.e. $1.5\lambda$ \quad 1A' % sf(pd, 3), '1A+1A'),
     P(2, 3, r'學生在 P 點聽到響亮還是微弱的聲音？解釋。', r'Does the student hear a loud or a soft sound at P? Explain.',
       r'微弱 \quad 1A\\兩聲波反相到達，出現相消干涉 \quad 1', r'soft \quad 1A\\the two sound waves arrive in antiphase, giving destructive interference \quad 1', '1A+1'),
     P(2, 3, r'把 S$_2$ 的兩條接線對調，令兩個揚聲器反相。學生在 P 點聽到的聲音有何改變？解釋。', r'The two wires of S$_2$ are swapped so that the loudspeakers are in antiphase. How does the sound heard at P change? Explain.',
       r'變得響亮 \quad 1A\\波源反相，程差 $1.5\lambda$ 處兩聲波同相到達，出現建設性干涉 \quad 1',
       r'it becomes loud \quad 1A\\with antiphase sources, the waves arrive in phase where the path difference is $1.5\lambda$: constructive interference \quad 1', '1A+1')],
    **figs(distfig, '5.00 m', '3.98 m', kind='spk'))
assert near(pd / lam, 1.5)

# Q6 易：反相波源圖
sq(T, 1,
    r'兩個點波源 S$_1$ 和 S$_2$ 以相同頻率但反相振動，兩列波振幅相同。下圖顯示某一刻的水波（只畫出一側），實線表示波峰，虛線表示波谷。M 點位於 S$_1$S$_2$ 的垂直平分線上。',
    r'Two point sources S$_1$ and S$_2$ vibrate at the same frequency but in antiphase, with equal amplitudes. The figure shows the water waves at a certain instant (one side only). Solid lines represent crests and dashed lines represent troughs. M lies on the perpendicular bisector of S$_1$S$_2$.',
    [P(2, 3, r'M 點出現哪一種干涉？解釋。', r'What type of interference occurs at M? Explain.',
       r'相消干涉 \quad 1A\\程差為 0，但兩波源反相，S$_1$ 的波峰與 S$_2$ 的波谷相遇 \quad 1',
       r'destructive \quad 1A\\the path difference is 0 but the sources are in antiphase, so a crest from S$_1$ meets a trough from S$_2$ \quad 1', '1A+1'),
     P(1, 1, r'N 點出現哪一種干涉？', r'What type of interference occurs at N?',
       r'建設性干涉（波峰遇波峰）\quad 1A', r'constructive (crest meets crest) \quad 1A', '1A'),
     P(1, 2, r'寫出反相波源出現建設性干涉時程差須符合的條件。', r'State the condition on the path difference for constructive interference with antiphase sources.',
       r'程差 $=(n+\frac{1}{2})\lambda$，$n=0,1,2,\ldots$ \quad 1', r'path difference $=(n+\frac{1}{2})\lambda$, $n=0,1,2,\ldots$ \quad 1', '1')],
    **figs(twosrc, 3, [('M', 2, 2, 'above'), ('N', 3, 2.5, 'above right')], anti=True))

# Q7 中：表格
f, v = 8.0, 16.0
lam = v / f
pts = [('A', 11.0, 8.0), ('B', 9.0, 13.0), ('C', 15.5, 10.5), ('D', 7.0, 7.0)]
pl = [abs(a - b) / lam for _, a, b in pts]
assert [x for x in pl] == [1.5, 2.0, 2.5, 0.0]
sq(T, 2,
    r'兩個同相浸入器 S$_1$ 和 S$_2$ 以 8.0 Hz 振動，水波的波速為 16 cm s$^{-1}$。下表列出水面上 A、B、C、D 四點與兩個浸入器的距離。',
    r'Two in-phase dippers S$_1$ and S$_2$ vibrate at 8.0 Hz and the water waves travel at 16 cm s$^{-1}$. The table lists the distances of points A, B, C and D from the two dippers.',
    [P(1, 2, r'求水波的波長。', r'Find the wavelength of the water waves.',
       r'$\lambda=\dfrac{16}{8.0}=%s$ cm \quad 1A' % sf(lam, 2), r'$\lambda=\dfrac{16}{8.0}=%s$ cm \quad 1A' % sf(lam, 2), '1A'),
     P(4, 4, r'求每一點的程差（以 $\lambda$ 表示），並判斷該點出現建設性干涉還是相消干涉。', r'Find the path difference at each point in terms of $\lambda$, and decide whether constructive or destructive interference occurs there.',
       r'A：$1.5\lambda$，相消 \quad 1\\B：$2\lambda$，建設性 \quad 1\\C：$2.5\lambda$，相消 \quad 1\\D：0，建設性 \quad 1',
       r'A: $1.5\lambda$, destructive \quad 1\\B: $2\lambda$, constructive \quad 1\\C: $2.5\lambda$, destructive \quad 1\\D: 0, constructive \quad 1', '1+1+1+1')],
    fig_zh=table('zh', [('點', ['A', 'B', 'C', 'D']), ('與 S$_1$ 的距離 / cm', ['11.0', '9.0', '15.5', '7.0']), ('與 S$_2$ 的距離 / cm', ['8.0', '13.0', '10.5', '7.0'])], hw=3.6, cw=1.3),
    fig_en=table('en', [('point', ['A', 'B', 'C', 'D']), ('distance from S$_1$ / cm', ['11.0', '9.0', '15.5', '7.0']), ('distance from S$_2$ / cm', ['8.0', '13.0', '10.5', '7.0'])], hw=4.0, cw=1.3))

# Q8 中：提高頻率
pd, v, f0 = 7.2, 24.0, 10.0
l0 = v / f0
l1 = pd / 3.5
f1 = v / l1
sq(T, 2,
    r'兩個同相波源以 10 Hz 振動，水波的波速為 24 cm s$^{-1}$。P 點的程差為 7.2 cm。',
    r'Two in-phase sources vibrate at 10 Hz and the water waves travel at 24 cm s$^{-1}$. The path difference at P is 7.2 cm.',
    [P(1, 2, r'求水波的波長。', r'Find the wavelength.',
       r'$\lambda=\dfrac{24}{10}=%s$ cm \quad 1A' % sf(l0, 2), r'$\lambda=\dfrac{24}{10}=%s$ cm \quad 1A' % sf(l0, 2), '1A'),
     P(2, 2, r'P 點出現哪一種干涉？解釋。', r'What type of interference occurs at P? Explain.',
       r'程差 $=\dfrac{7.2}{2.4}=3\lambda$ \quad 1\\建設性干涉 \quad 1A', r'path difference $=\dfrac{7.2}{2.4}=3\lambda$ \quad 1\\constructive \quad 1A', '1+1A'),
     P(3, 4, r'把頻率由 10 Hz 慢慢提高（波速不變）。求 P 點第一次出現相消干涉時的頻率。', r'The frequency is slowly increased from 10 Hz (speed unchanged). Find the frequency at which destructive interference first occurs at P.',
       r'頻率提高，波長變短，程差以波長計增大；第一次相消時程差 $=3.5\lambda$ \quad 1M\\$\lambda=\dfrac{7.2}{3.5}=%s$ cm \quad 1M\\$f=\dfrac{24}{%s}=%s$ Hz \quad 1A' % (sf(l1, 3), sf(l1, 3), sf(f1, 3)),
       r'a higher frequency gives a shorter wavelength, so the path difference in wavelengths increases; the first destructive case is $3.5\lambda$ \quad 1M\\$\lambda=\dfrac{7.2}{3.5}=%s$ cm \quad 1M\\$f=\dfrac{24}{%s}=%s$ Hz \quad 1A' % (sf(l1, 3), sf(l1, 3), sf(f1, 3)), '1M+1M+1A')])

# Q9 中：實驗描述
sq(T, 2,
    r'老師用水波槽示範兩個點波源的干涉。',
    r'A teacher uses a ripple tank to demonstrate the interference of waves from two point sources.',
    [P(2, 3, r'描述怎樣產生兩個相干的點波源。', r'Describe how two coherent point sources can be produced.',
       r'把兩個點浸入器裝在同一條橫桿上 \quad 1\\由同一部起波器推動，令兩者以相同頻率同相振動 \quad 1',
       r'fix two point dippers on the same bar \quad 1\\drive the bar with one vibrator so that they vibrate at the same frequency in phase \quad 1', '1+1'),
     P(2, 3, r'在屏上的水波圖像中，怎樣辨認相消干涉的位置？解釋這些位置的成因。', r'In the image of the waves on the screen, how can positions of destructive interference be recognised? Explain how they arise.',
       r'該處水面平靜，在屏上呈均勻的灰色（沒有明暗波紋）\quad 1\\兩列波在該處反相相遇（波峰遇波谷），互相抵消 \quad 1',
       r'the water there is calm and appears uniformly grey on the screen (no bright and dark ripples) \quad 1\\the two waves meet in antiphase there (crest meets trough) and cancel \quad 1', '1+1'),
     P(1, 2, r'若提高起波器的頻率，水波的波長會怎樣？', r'If the frequency of the vibrator is increased, what happens to the wavelength?',
       r'變短 \quad 1A', r'it decreases \quad 1A', '1A')])

# Q10 中：振幅不同
A1, A2 = 3.0, 1.2
sq(T, 2,
    r'兩個同相波源 S$_1$ 和 S$_2$ 產生頻率相同的水波。在 P、Q 兩點，單獨由 S$_1$ 產生的波振幅為 3.0 mm，單獨由 S$_2$ 產生的波振幅為 1.2 mm。P 點的程差為 $2\lambda$，Q 點的程差為 $1.5\lambda$。',
    r'Two in-phase sources S$_1$ and S$_2$ produce water waves of the same frequency. At points P and Q, the amplitude of the waves from S$_1$ alone is 3.0 mm and that from S$_2$ alone is 1.2 mm. The path difference is $2\lambda$ at P and $1.5\lambda$ at Q.',
    [P(2, 3, r'求 P 點和 Q 點水面振動的振幅。', r'Find the amplitudes of vibration of the water at P and at Q.',
       r'P：建設性，$3.0+1.2=%s$ mm \quad 1A\\Q：相消，$3.0-1.2=%s$ mm \quad 1A' % (sf(A1 + A2, 2), sf(A1 - A2, 2)),
       r'P: constructive, $3.0+1.2=%s$ mm \quad 1A\\Q: destructive, $3.0-1.2=%s$ mm \quad 1A' % (sf(A1 + A2, 2), sf(A1 - A2, 2)), '1A+1A'),
     P(1, 2, r'解釋為何 Q 點出現相消干涉，水面卻沒有完全平靜。', r'Explain why the water at Q is not completely calm even though destructive interference occurs there.',
       r'兩列波振幅不同，只能部分抵消 \quad 1', r'the two waves have different amplitudes, so they cancel only partly \quad 1', '1'),
     P(2, 3, r'若把兩個波源改為反相振動（其他不變），P 點和 Q 點的振幅變為多少？', r'If the two sources vibrate in antiphase instead (all else unchanged), what are the amplitudes at P and Q?',
       r'P：變為相消，%s mm \quad 1A\\Q：變為建設性，%s mm \quad 1A' % (sf(A1 - A2, 2), sf(A1 + A2, 2)),
       r'P: now destructive, %s mm \quad 1A\\Q: now constructive, %s mm \quad 1A' % (sf(A1 - A2, 2), sf(A1 + A2, 2)), '1A+1A')])

# Q11 中：揚聲器求頻率
r1, r2, v = 3.85, 3.25, 330.0
pd = r1 - r2
lam = pd / 2
f = v / lam
sq(T, 2,
    r'兩個同相揚聲器 S$_1$ 和 S$_2$ 發出同一頻率的聲音。一個咪高峰由與兩個揚聲器等距的 O 點出發，沿一條與 S$_1$S$_2$ 平行的直線移動。O 點錄得響亮聲音；離開 O 後，咪高峰在 R 點第二次錄得響亮聲音。R 點與兩個揚聲器的距離如下圖所示。聲速為 330 m s$^{-1}$。',
    r'Two in-phase loudspeakers S$_1$ and S$_2$ emit sound of the same frequency. A microphone starts at O, equidistant from the loudspeakers, and moves along a line parallel to S$_1$S$_2$. A loud sound is recorded at O; after leaving O, the microphone records a loud sound for the second time at R. The distances of R from the loudspeakers are shown. The speed of sound is 330 m s$^{-1}$.',
    [P(1, 2, r'以波長 $\lambda$ 表示 R 點的程差。', r'Express the path difference at R in terms of the wavelength $\lambda$.',
       r'$2\lambda$ \quad 1A', r'$2\lambda$ \quad 1A', '1A'),
     P(2, 3, r'求聲波的波長。', r'Find the wavelength of the sound.',
       r'$2\lambda=3.85-3.25=0.60$ m \quad 1M\\$\lambda=%s$ m \quad 1A' % sf(lam, 2), r'$2\lambda=3.85-3.25=0.60$ m \quad 1M\\$\lambda=%s$ m \quad 1A' % sf(lam, 2), '1M+1A'),
     P(2, 3, r'求聲音的頻率。', r'Find the frequency of the sound.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{330}{%s}$ \quad 1M\\$=%s$ Hz \quad 1A' % (sf(lam, 2), sf(f, 3)),
       r'$f=\dfrac{v}{\lambda}=\dfrac{330}{%s}$ \quad 1M\\$=%s$ Hz \quad 1A' % (sf(lam, 2), sf(f, 3)), '1M+1A')],
    **figs(distfig, '3.85 m', '3.25 m', kind='spk', P='R'))

# Q12 中：數波峰
lam = 1.2
sq(T, 2,
    r'下圖顯示兩個同相波源 S$_1$ 和 S$_2$ 在某一刻產生的水波（只畫出一側）。實線表示波峰，虛線表示波谷。水波的波長為 1.2 cm。',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant (one side only). Solid lines represent crests and dashed lines represent troughs. The wavelength is 1.2 cm.',
    [P(2, 3, r'P 點與 S$_1$ 及 S$_2$ 的距離各是多少個波長？由此寫出 P 點的程差（以 $\lambda$ 表示）。', r'How many wavelengths is P from S$_1$ and from S$_2$? Hence write down the path difference at P in terms of $\lambda$.',
       r'$\text{S}_1\text{P}=4\lambda$，$\text{S}_2\text{P}=2\lambda$ \quad 1\\程差 $=2\lambda$ \quad 1A', r'$\text{S}_1\text{P}=4\lambda$, $\text{S}_2\text{P}=2\lambda$ \quad 1\\path difference $=2\lambda$ \quad 1A', '1+1A'),
     P(2, 3, r'R 點出現哪一種干涉？以程差解釋。', r'What type of interference occurs at R? Explain in terms of path difference.',
       r'$\text{S}_1\text{R}=2.5\lambda$，$\text{S}_2\text{R}=\lambda$，程差 $=1.5\lambda$ \quad 1\\相消干涉 \quad 1A', r'$\text{S}_1\text{R}=2.5\lambda$, $\text{S}_2\text{R}=\lambda$, path difference $=1.5\lambda$ \quad 1\\destructive \quad 1A', '1+1A'),
     P(1, 2, r'求 R 點的程差（以 cm 表示）。', r'Find the path difference at R in cm.',
       r'$1.5\times1.2=%s$ cm \quad 1A' % sf(1.5 * lam, 2), r'$1.5\times1.2=%s$ cm \quad 1A' % sf(1.5 * lam, 2), '1A')],
    **figs(twosrc, 3, [('P', 4, 2, 'above right'), ('R', 2.5, 1, 'above right')]))

# Q13 中：水深改變
f, v1, v2, pd = 8.0, 20.0, 16.0, 5.0
l1, l2 = v1 / f, v2 / f
sq(T, 2,
    r'兩個同相浸入器以 8.0 Hz 振動，水波的波速為 20 cm s$^{-1}$。P 點的程差為 5.0 cm。',
    r'Two in-phase dippers vibrate at 8.0 Hz and the water waves travel at 20 cm s$^{-1}$. The path difference at P is 5.0 cm.',
    [P(2, 3, r'P 點出現哪一種干涉？寫出計算。', r'What type of interference occurs at P? Show your working.',
       r'$\lambda=\dfrac{20}{8.0}=%s$ cm；程差 $=\dfrac{5.0}{2.5}=2\lambda$ \quad 1M\\建設性干涉 \quad 1A' % sf(l1, 2),
       r'$\lambda=\dfrac{20}{8.0}=%s$ cm; path difference $=\dfrac{5.0}{2.5}=2\lambda$ \quad 1M\\constructive \quad 1A' % sf(l1, 2), '1M+1A'),
     P(2, 3, r'把水波槽的水變淺，波速減至 16 cm s$^{-1}$（頻率不變）。P 點的干涉情況會怎樣？', r'The water in the tank is made shallower so that the speed falls to 16 cm s$^{-1}$ (frequency unchanged). What happens to the interference at P?',
       r'$\lambda=\dfrac{16}{8.0}=%s$ cm；程差 $=2.5\lambda$ \quad 1M\\變為相消干涉 \quad 1A' % sf(l2, 2),
       r'$\lambda=\dfrac{16}{8.0}=%s$ cm; path difference $=2.5\lambda$ \quad 1M\\it becomes destructive \quad 1A' % sf(l2, 2), '1M+1A'),
     P(1, 2, r'為甚麼水變淺後，水波的頻率不變？', r'Why is the frequency of the waves unchanged when the water is made shallower?',
       r'頻率由波源（浸入器）的振動決定 \quad 1', r'the frequency is set by the vibration of the source (dippers) \quad 1', '1')])
assert near(pd / l2, 2.5)

# Q14 中：能量
sq(T, 2,
    r'兩個同相波源產生振幅同為 $A$ 的水波，在水波槽中形成穩定的干涉圖樣。',
    r'Two in-phase sources produce water waves of the same amplitude $A$, forming a stable interference pattern in a ripple tank.',
    [P(2, 2, r'寫出建設性干涉位置及相消干涉位置的水面振幅。', r'Write down the amplitude of the water at positions of constructive and of destructive interference.',
       r'建設性：$2A$ \quad 1A\\相消：0 \quad 1A', r'constructive: $2A$ \quad 1A\\destructive: 0 \quad 1A', '1A+1A'),
     P(2, 3, r'一名學生說：「在相消干涉的位置，兩列波的能量被消滅了。」你是否同意？解釋。', r'A student says, "At positions of destructive interference, the energy of the two waves is destroyed." Do you agree? Explain.',
       r'不同意 \quad 1A\\能量守恆，干涉只令能量重新分佈；相消位置能量較少，建設性位置能量較多 \quad 1',
       r'No \quad 1A\\energy is conserved; interference only redistributes it: less energy at destructive positions, more at constructive positions \quad 1', '1A+1')])

# Q15 中：學生的說法
sq(T, 2,
    r'兩個同相波源產生頻率相同、振幅同為 2 mm 的水波。在 $t=0$ 時，兩列波的波峰在 P 點相遇。',
    r'Two in-phase sources produce water waves of the same frequency, each of amplitude 2 mm. At $t=0$, crests from both waves meet at P.',
    [P(2, 3, r'一名學生說：「P 點出現建設性干涉，所以 P 點的水面一直是 4 mm 高的波峰。」指出這說法的錯誤。', r'A student says, "Constructive interference occurs at P, so the water at P is always a crest 4 mm high." Point out the mistake in this statement.',
       r'建設性干涉表示 P 點以最大振幅（4 mm）振動 \quad 1\\P 點的位移仍隨時間改變，並非一直是波峰 \quad 1',
       r'constructive interference means P vibrates with the maximum amplitude (4 mm) \quad 1\\the displacement at P still changes with time; it is not always a crest \quad 1', '1+1'),
     P(2, 3, r'以 $T$ 為水波的周期，寫出 P 點在 $t=\frac{T}{4}$ 及 $t=\frac{T}{2}$ 時的位移。', r'Taking $T$ as the period of the waves, write down the displacement at P at $t=\frac{T}{4}$ and at $t=\frac{T}{2}$.',
       r'$t=\frac{T}{4}$：0 \quad 1A\\$t=\frac{T}{2}$：$-4$ mm（兩個波谷相遇）\quad 1A',
       r'$t=\frac{T}{4}$: 0 \quad 1A\\$t=\frac{T}{2}$: $-4$ mm (two troughs meet) \quad 1A', '1A+1A')])

# Q16 中：延長線
d, lam, v = 4.5, 1.8, 18.0
sq(T, 2,
    r'兩個同相浸入器 S$_1$ 和 S$_2$ 相距 4.5 cm，產生波長為 1.8 cm 的水波。P 是 S$_1$S$_2$ 延長線上、S$_2$ 外側的一點，如下圖所示。',
    r'Two in-phase dippers S$_1$ and S$_2$ are 4.5 cm apart and produce water waves of wavelength 1.8 cm. P is a point on S$_1$S$_2$ extended, beyond S$_2$, as shown.',
    [P(1, 2, r'P 點的程差是多少？', r'What is the path difference at P?',
       r'$\text{S}_1\text{P}-\text{S}_2\text{P}=\text{S}_1\text{S}_2=4.5$ cm \quad 1A', r'$\text{S}_1\text{P}-\text{S}_2\text{P}=\text{S}_1\text{S}_2=4.5$ cm \quad 1A', '1A'),
     P(2, 3, r'P 點出現哪一種干涉？解釋。', r'What type of interference occurs at P? Explain.',
       r'$\dfrac{4.5}{1.8}=2.5$，程差 $=2.5\lambda$ \quad 1\\相消干涉 \quad 1A', r'$\dfrac{4.5}{1.8}=2.5$, path difference $=2.5\lambda$ \quad 1\\destructive \quad 1A', '1+1A'),
     P(1, 2, r'延長線上另一點 Q（比 P 更遠離 S$_2$）出現哪一種干涉？', r'What type of interference occurs at another point Q on the extended line, farther from S$_2$ than P?',
       r'相消干涉（延長線上各點程差都是 4.5 cm）\quad 1A', r'destructive (every point on the extended line has a path difference of 4.5 cm) \quad 1A', '1A'),
     P(2, 3, r'水波的波速為 18 cm s$^{-1}$。求能令延長線上各點都出現建設性干涉的最低頻率。', r'The waves travel at 18 cm s$^{-1}$. Find the lowest frequency that would give constructive interference at every point on the extended line.',
       r'最長波長：$4.5=1\times\lambda$，$\lambda=4.5$ cm \quad 1M\\$f=\dfrac{18}{4.5}=%s$ Hz \quad 1A' % sf(v / d, 2),
       r'longest wavelength: $4.5=1\times\lambda$, $\lambda=4.5$ cm \quad 1M\\$f=\dfrac{18}{4.5}=%s$ Hz \quad 1A' % sf(v / d, 2), '1M+1A')],
    **figs(extline, '4.5 cm', Q='Q'))
assert near(d / lam, 2.5)

# Q17 難：P 極大、Q 下一個極小
d1P, d2P, d1Q, d2Q, f = 20.8, 16.0, 23.5, 17.5, 7.5
pP, pQ = d1P - d2P, d1Q - d2Q
lam = 2 * (pQ - pP)
v = f * lam
assert near(pP / lam, 2) and near(pQ / lam, 2.5)
sq(T, 3,
    r'兩個同相浸入器 S$_1$ 和 S$_2$ 以 7.5 Hz 振動。水面上的 P 點出現建設性干涉；由 P 點向外移，第一個出現相消干涉的位置是 Q 點。兩點與浸入器的距離如下表所示。',
    r'Two in-phase dippers S$_1$ and S$_2$ vibrate at 7.5 Hz. Constructive interference occurs at point P on the water surface; moving outwards from P, the first position of destructive interference is Q. The distances of the two points from the dippers are shown in the table.',
    [P(2, 3, r'解釋為何 P、Q 兩點的程差相差半個波長。', r'Explain why the path differences at P and Q differ by half a wavelength.',
       r'建設性干涉的程差為 $n\lambda$，相消干涉的程差為 $(n+\frac{1}{2})\lambda$ \quad 1\\P、Q 是相鄰的建設性與相消位置，程差相差 $\frac{1}{2}\lambda$ \quad 1',
       r'constructive needs $n\lambda$ and destructive needs $(n+\frac{1}{2})\lambda$ \quad 1\\P and Q are adjacent constructive and destructive positions, so they differ by $\frac{1}{2}\lambda$ \quad 1', '1+1'),
     P(2, 3, r'求水波的波長。', r'Find the wavelength of the water waves.',
       r'程差：P $=%s$ cm，Q $=%s$ cm \quad 1M\\$\frac{1}{2}\lambda=%s-%s$，$\lambda=%s$ cm \quad 1A' % (sf(pP, 2), sf(pQ, 2), sf(pQ, 2), sf(pP, 2), sf(lam, 2)),
       r'path differences: P $=%s$ cm, Q $=%s$ cm \quad 1M\\$\frac{1}{2}\lambda=%s-%s$, $\lambda=%s$ cm \quad 1A' % (sf(pP, 2), sf(pQ, 2), sf(pQ, 2), sf(pP, 2), sf(lam, 2)), '1M+1A'),
     P(2, 3, r'求水波的波速，並寫出 P 點的程差是多少個波長。', r'Find the speed of the water waves, and state how many wavelengths the path difference at P is.',
       r'$v=f\lambda=7.5\times%s=%s$ cm s$^{-1}$ \quad 1A\\P 點程差 $=2\lambda$ \quad 1A' % (sf(lam, 2), sf(v, 2)),
       r'$v=f\lambda=7.5\times%s=%s$ cm s$^{-1}$ \quad 1A\\path difference at P $=2\lambda$ \quad 1A' % (sf(lam, 2), sf(v, 2)), '1A+1A')],
    fig_zh=table('zh', [('點', ['P', 'Q']), ('與 S$_1$ 的距離 / cm', ['20.8', '23.5']), ('與 S$_2$ 的距離 / cm', ['16.0', '17.5'])], hw=3.6),
    fig_en=table('en', [('point', ['P', 'Q']), ('distance from S$_1$ / cm', ['20.8', '23.5']), ('distance from S$_2$ / cm', ['16.0', '17.5'])], hw=4.0))

# Q18 難：反相波源、波長範圍
pd, v = 9.0, 24.0
vals = [pd / (n + 0.5) for n in range(30) if 2.5 <= pd / (n + 0.5) <= 7.0]
assert len(vals) == 3
sq(T, 3,
    r'兩個點波源 S$_1$ 和 S$_2$ 以相同頻率但反相振動，水波的波速為 24 cm s$^{-1}$。P 點的程差為 9.0 cm。起波器的頻率可以調校，令波長在 2.5 cm 至 7.0 cm 之間改變。',
    r'Two point sources S$_1$ and S$_2$ vibrate at the same frequency but in antiphase, and the water waves travel at 24 cm s$^{-1}$. The path difference at P is 9.0 cm. The frequency can be adjusted so that the wavelength varies between 2.5 cm and 7.0 cm.',
    [P(1, 2, r'寫出 P 點出現建設性干涉時程差須符合的條件。', r'State the condition on the path difference for constructive interference at P.',
       r'程差 $=(n+\frac{1}{2})\lambda$（$n=0,1,2,\ldots$）\quad 1', r'path difference $=(n+\frac{1}{2})\lambda$ ($n=0,1,2,\ldots$) \quad 1', '1'),
     P(3, 4, r'求在上述範圍內所有能令 P 點出現建設性干涉的波長。', r'Find all wavelengths within the range that give constructive interference at P.',
       r'$\lambda=\dfrac{9.0}{n+0.5}$ \quad 1M\\$n=0$：18 cm（超出範圍）\quad 1M\\$n=1,2,3$：%s cm \quad 1A' % '、'.join(sf(x, 3) for x in vals),
       r'$\lambda=\dfrac{9.0}{n+0.5}$ \quad 1M\\$n=0$: 18 cm (out of range) \quad 1M\\$n=1,2,3$: %s cm \quad 1A' % ', '.join(sf(x, 3) for x in vals), '1M+1M+1A'),
     P(2, 3, r'求上述波長中最長者所對應的頻率。', r'Find the frequency corresponding to the longest of these wavelengths.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{24}{%s}$ \quad 1M\\$=%s$ Hz \quad 1A' % (sf(vals[0], 2), sf(v / vals[0], 2)),
       r'$f=\dfrac{v}{\lambda}=\dfrac{24}{%s}$ \quad 1M\\$=%s$ Hz \quad 1A' % (sf(vals[0], 2), sf(v / vals[0], 2)), '1M+1A')])


def movefig(L):
    t = {'zh': '移動方向', 'en': 'direction of movement'}[L]
    s_ = PIC + src(0, 1.3, 'S$_1$', 'left') + src(0, -1.3, 'S$_2$', 'left')
    px, py = 5.6, -0.4
    s_ += r'\draw[thick] (0,1.3) -- (%.2f,%.2f); \draw[thick] (0,-1.3) -- (%.2f,%.2f);' % (px, py, px, py)
    s_ += r'\fill (%.2f,%.2f) circle (2pt) node[right,inner sep=3pt] {P};' % (px, py)
    ux, uy = px - 0, py + 1.3
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    ox, oy = 0.35 * uy, -0.35 * ux
    s_ += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[below right,inner sep=1pt,font=\footnotesize] {%s};' % (
        0.3 * ux + ox, -1.3 + 0.3 * uy + oy, 2.0 * ux + ox, -1.3 + 2.0 * uy + oy, t)
    return s_ + END


# Q19 難：移動 S2
dist, nmax, f = 7.2, 4, 10.0
lam = dist / nmax
v = f * lam
sq(T, 3,
    r'兩個同相點波源 S$_1$ 和 S$_2$ 產生水波，P 點最初出現建設性干涉。把 S$_2$ 沿 S$_2$P 直線慢慢移向 P（S$_1$ 不動，兩波源一直同相），如下圖所示。',
    r'Two in-phase point sources S$_1$ and S$_2$ produce water waves, and constructive interference occurs at P at first. S$_2$ is slowly moved towards P along the line S$_2$P (S$_1$ fixed, the sources remain in phase), as shown.',
    [P(2, 3, r'解釋為何在移動期間，P 點交替出現相消干涉和建設性干涉。', r'Explain why destructive and constructive interference occur alternately at P during the movement.',
       r'S$_2$P 減少，P 點的程差隨之連續改變 \quad 1\\程差每改變 $\frac{1}{2}\lambda$，P 點便由建設性變為相消（或相反）\quad 1',
       r'S$_2$P decreases, so the path difference at P changes continuously \quad 1\\each change of $\frac{1}{2}\lambda$ switches P between constructive and destructive \quad 1', '1+1'),
     P(2, 3, r'S$_2$ 共移動了 7.2 cm，其間（不計開始時）P 點再出現建設性干涉 4 次，最後一次正好在 S$_2$ 停下的位置。求水波的波長。', r'S$_2$ moves a total of 7.2 cm, during which (not counting the start) constructive interference occurs at P 4 more times, the last one exactly where S$_2$ stops. Find the wavelength.',
       r'相鄰兩次建設性干涉之間，S$_2$ 移動 $\lambda$ \quad 1M\\$4\lambda=7.2$，$\lambda=%s$ cm \quad 1A' % sf(lam, 2),
       r'between successive constructive cases S$_2$ moves $\lambda$ \quad 1M\\$4\lambda=7.2$, $\lambda=%s$ cm \quad 1A' % sf(lam, 2), '1M+1A'),
     P(1, 2, r'波源的頻率為 10 Hz。求水波的波速。', r'The frequency of the sources is 10 Hz. Find the speed of the water waves.',
       r'$v=f\lambda=10\times%s=%s$ cm s$^{-1}$ \quad 1A' % (sf(lam, 2), sf(v, 2)), r'$v=f\lambda=10\times%s=%s$ cm s$^{-1}$ \quad 1A' % (sf(lam, 2), sf(v, 2)), '1A')],
    **figs(movefig))

# Q20 難：P 點不完全平靜、找兩個頻率
pd, lam, v = 3.0, 2.0, 18.0
f0 = v / lam
fa, fb = v / pd, v / (pd / 2)
sq(T, 3,
    r'兩個同相浸入器 S$_1$ 和 S$_2$ 產生波長為 2.0 cm 的水波，波速為 18 cm s$^{-1}$。P 點與 S$_1$ 及 S$_2$ 的距離分別為 4.0 cm 和 7.0 cm。',
    r'Two in-phase dippers S$_1$ and S$_2$ produce water waves of wavelength 2.0 cm travelling at 18 cm s$^{-1}$. Point P is 4.0 cm from S$_1$ and 7.0 cm from S$_2$.',
    [P(1, 2, r'P 點出現哪一種干涉？', r'What type of interference occurs at P?',
       r'程差 $=3.0$ cm $=1.5\lambda$，相消干涉 \quad 1A', r'path difference $=3.0$ cm $=1.5\lambda$: destructive \quad 1A', '1A'),
     P(2, 3, r'觀察發現 P 點的水面並非完全平靜。提出一個原因並解釋。', r'It is observed that the water at P is not completely calm. Suggest a reason and explain.',
       r'P 點與兩浸入器的距離不同，兩列波傳到 P 時振幅不相等（能量隨距離散開）\quad 1\\振幅不等，相消干涉只能部分抵消 \quad 1',
       r'P is at different distances from the dippers, so the two waves have unequal amplitudes at P (energy spreads out with distance) \quad 1\\with unequal amplitudes, destructive interference cancels only partly \quad 1', '1+1'),
     P(3, 4, r'起波器現時的頻率為 %s Hz。求兩個最接近此值、能令 P 點出現建設性干涉的頻率。' % sf(f0, 2), r'The present frequency of the vibrator is %s Hz. Find the two frequencies closest to this value that give constructive interference at P.' % sf(f0, 2),
       r'建設性：$3.0=n\lambda$；最接近 $1.5\lambda$ 的是 $n=1$ 和 $n=2$ \quad 1M\\$\lambda=3.0$ cm：$f=\dfrac{18}{3.0}=%s$ Hz \quad 1A\\$\lambda=1.5$ cm：$f=\dfrac{18}{1.5}=%s$ Hz \quad 1A' % (sf(fa, 2), sf(fb, 2)),
       r'constructive: $3.0=n\lambda$; the cases nearest $1.5\lambda$ are $n=1$ and $n=2$ \quad 1M\\$\lambda=3.0$ cm: $f=\dfrac{18}{3.0}=%s$ Hz \quad 1A\\$\lambda=1.5$ cm: $f=\dfrac{18}{1.5}=%s$ Hz \quad 1A' % (sf(fa, 2), sf(fb, 2)), '1M+1A+1A')])

# =====================================================================
# 干涉 S（13）
# =====================================================================
lam, r1, r2 = 1.6, 13.6, 9.6
pd = r1 - r2
s(T, 1, 2, 3,
    r'兩個同相波源 S$_1$ 和 S$_2$ 產生波長為 1.6 cm 的水波。P 點與 S$_1$ 及 S$_2$ 的距離分別為 13.6 cm 和 9.6 cm。求 P 點的程差（以波長表示），並判斷 P 點的干涉情況。',
    r'Two in-phase sources S$_1$ and S$_2$ produce water waves of wavelength 1.6 cm. Point P is 13.6 cm from S$_1$ and 9.6 cm from S$_2$. Find the path difference at P in terms of the wavelength, and state the type of interference at P.',
    r'程差 $=13.6-9.6=%s$ cm $=\dfrac{4.0}{1.6}\lambda=%s\lambda$ \quad 1A\\相消干涉 \quad 1A' % (sf(pd, 2), sf(pd / lam, 2)),
    r'Path difference $=13.6-9.6=%s$ cm $=\dfrac{4.0}{1.6}\lambda=%s\lambda$ \quad 1A\\Destructive interference \quad 1A' % (sf(pd, 2), sf(pd / lam, 2)))
assert near(pd / lam, 2.5)

f, v, pd = 5.0, 12.0, 7.2
lam = v / f
s(T, 1, 2, 3,
    r'兩個同相浸入器以 5.0 Hz 振動，水波的波速為 12 cm s$^{-1}$。P 點的程差為 7.2 cm。P 點出現哪一種干涉？',
    r'Two in-phase dippers vibrate at 5.0 Hz and the water waves travel at 12 cm s$^{-1}$. The path difference at P is 7.2 cm. What type of interference occurs at P?',
    r'$\lambda=\dfrac{12}{5.0}=%s$ cm \quad 1M\\程差 $=\dfrac{7.2}{2.4}=3\lambda$，建設性干涉 \quad 1A' % sf(lam, 2),
    r'$\lambda=\dfrac{12}{5.0}=%s$ cm \quad 1M\\Path difference $=\dfrac{7.2}{2.4}=3\lambda$: constructive \quad 1A' % sf(lam, 2))
assert near(pd / lam, 3)

s(T, 1, 2, 3,
    r'兩個點波源以相同頻率但反相振動。M 點在兩波源連線的垂直平分線上。在 M 點，單獨由兩個波源產生的水波振幅分別為 2.5 mm 和 1.5 mm。求 M 點水面振動的振幅。',
    r'Two point sources vibrate at the same frequency but in antiphase. Point M is on the perpendicular bisector of the line joining them. At M, the amplitudes of the waves from the two sources alone are 2.5 mm and 1.5 mm. Find the amplitude of vibration of the water at M.',
    r'程差為 0，但波源反相，M 點出現相消干涉 \quad 1\\振幅 $=2.5-1.5=1.0$ mm \quad 1A',
    r'The path difference is 0 but the sources are in antiphase, so M is destructive \quad 1\\Amplitude $=2.5-1.5=1.0$ mm \quad 1A')

lam, r1, r2 = 0.50, 6.25, 5.00
pd = r1 - r2
s(T, 1, 2, 3,
    r'兩個同相揚聲器發出波長為 0.50 m 的聲波。一名學生站在與兩個揚聲器分別相距 6.25 m 和 5.00 m 的位置。他聽到響亮還是微弱的聲音？',
    r'Two in-phase loudspeakers emit sound of wavelength 0.50 m. A student stands 6.25 m and 5.00 m from the two loudspeakers. Does he hear a loud or a soft sound?',
    r'程差 $=6.25-5.00=1.25$ m $=\dfrac{1.25}{0.50}\lambda=%s\lambda$ \quad 1M\\相消干涉，聲音微弱 \quad 1A' % sf(pd / lam, 2),
    r'Path difference $=6.25-5.00=1.25$ m $=\dfrac{1.25}{0.50}\lambda=%s\lambda$ \quad 1M\\Destructive, so the sound is soft \quad 1A' % sf(pd / lam, 2))
assert near(pd / lam, 2.5)

pd = 5.4
s(T, 2, 3, 4,
    r'兩個同相波源產生水波。P 點的程差為 5.4 cm，P 點出現相消干涉。求水波可能的最長波長，以及次長的可能波長。',
    r'Two in-phase sources produce water waves. The path difference at P is 5.4 cm and destructive interference occurs at P. Find the longest possible wavelength and the next longest possible wavelength.',
    r'相消：$5.4=(n+\frac{1}{2})\lambda$ \quad 1M\\最長：$n=0$，$\lambda=%s$ cm \quad 1A\\次長：$n=1$，$\lambda=\dfrac{5.4}{1.5}=%s$ cm \quad 1A' % (sf(pd / 0.5, 3), sf(pd / 1.5, 2)),
    r'Destructive: $5.4=(n+\frac{1}{2})\lambda$ \quad 1M\\Longest: $n=0$, $\lambda=%s$ cm \quad 1A\\Next: $n=1$, $\lambda=\dfrac{5.4}{1.5}=%s$ cm \quad 1A' % (sf(pd / 0.5, 3), sf(pd / 1.5, 2)))

pd, lam = 3.6, 1.2
s(T, 2, 2, 3,
    r'兩個點波源以相同頻率但反相振動，產生波長為 1.2 cm 的水波。P 點的程差為 3.6 cm。P 點出現哪一種干涉？解釋。',
    r'Two point sources vibrate at the same frequency but in antiphase, producing water waves of wavelength 1.2 cm. The path difference at P is 3.6 cm. What type of interference occurs at P? Explain.',
    r'程差 $=\dfrac{3.6}{1.2}=3\lambda$ \quad 1\\波源反相，程差為整數倍波長時兩列波反相到達，所以是相消干涉 \quad 1A',
    r'Path difference $=\dfrac{3.6}{1.2}=3\lambda$ \quad 1\\With antiphase sources, a whole number of wavelengths means the waves arrive in antiphase, so it is destructive \quad 1A')
assert near(pd / lam, 3)

pd, v = 4.0, 20.0
s(T, 2, 2, 3,
    r'兩個同相波源產生水波，波速為 20 cm s$^{-1}$。P 點的程差為 4.0 cm。求令 P 點出現建設性干涉的最低頻率（程差不為零）。',
    r'Two in-phase sources produce water waves travelling at 20 cm s$^{-1}$. The path difference at P is 4.0 cm. Find the lowest frequency that gives constructive interference at P.',
    r'最長波長：$4.0=1\times\lambda$，$\lambda=4.0$ cm \quad 1M\\$f=\dfrac{20}{4.0}=%s$ Hz \quad 1A' % sf(v / pd, 2),
    r'Longest wavelength: $4.0=1\times\lambda$, $\lambda=4.0$ cm \quad 1M\\$f=\dfrac{20}{4.0}=%s$ Hz \quad 1A' % sf(v / pd, 2))

f, v1, v2, pd = 12.0, 24.0, 18.0, 6.0
l1, l2 = v1 / f, v2 / f
s(T, 2, 3, 4,
    r'兩個同相浸入器以 12 Hz 振動，P 點的程差為 6.0 cm。水波的波速原本為 24 cm s$^{-1}$，把水變淺後波速變為 18 cm s$^{-1}$。P 點的干涉情況有沒有改變？寫出計算。',
    r'Two in-phase dippers vibrate at 12 Hz and the path difference at P is 6.0 cm. The wave speed is originally 24 cm s$^{-1}$, and becomes 18 cm s$^{-1}$ after the water is made shallower. Does the type of interference at P change? Show your working.',
    r'原來 $\lambda=\dfrac{24}{12}=%s$ cm，程差 $=%s\lambda$ \quad 1M\\之後 $\lambda=\dfrac{18}{12}=%s$ cm，程差 $=%s\lambda$ \quad 1M\\兩者都是整數倍波長，P 點一直是建設性干涉，沒有改變 \quad 1A' % (sf(l1, 2), sf(pd / l1, 1), sf(l2, 2), sf(pd / l2, 1)),
    r'Originally $\lambda=\dfrac{24}{12}=%s$ cm, path difference $=%s\lambda$ \quad 1M\\Afterwards $\lambda=\dfrac{18}{12}=%s$ cm, path difference $=%s\lambda$ \quad 1M\\Both are whole numbers of wavelengths, so P stays constructive: no change \quad 1A' % (sf(l1, 2), sf(pd / l1, 1), sf(l2, 2), sf(pd / l2, 1)))
assert near(pd / l1, 3) and near(pd / l2, 4)

pP, pQ = 1.20, 1.50
lam = 2 * (pQ - pP)
s(T, 2, 2, 3,
    r'兩個同相揚聲器發出同一頻率的聲音。咪高峰在 P 點錄得響亮聲音，P 點的程差為 1.20 m；把咪高峰向外移，下一個錄得微弱聲音的位置是 Q 點，其程差為 1.50 m。求聲波的波長。',
    r'Two in-phase loudspeakers emit sound of the same frequency. A microphone records a loud sound at P, where the path difference is 1.20 m. Moving the microphone outwards, the next position of soft sound is Q, where the path difference is 1.50 m. Find the wavelength of the sound.',
    r'相鄰響亮與微弱位置的程差相差 $\frac{1}{2}\lambda$：$1.50-1.20=\frac{1}{2}\lambda$ \quad 1M\\$\lambda=%s$ m \quad 1A' % sf(lam, 2),
    r'Adjacent loud and soft positions differ in path difference by $\frac{1}{2}\lambda$: $1.50-1.20=\frac{1}{2}\lambda$ \quad 1M\\$\lambda=%s$ m \quad 1A' % sf(lam, 2))
assert near(pP / lam, 2) and near(pQ / lam, 2.5)

s(T, 2, 2, 3,
    r'兩個同相波源產生頻率相同的水波。在 P 點，單獨由兩個波源產生的水波振幅分別為 5.0 mm 和 3.0 mm，P 點的程差為 $3.5\lambda$。求 P 點水面振動的振幅，以及 P 點水面在一個周期內上下移動的總距離。',
    r'Two in-phase sources produce water waves of the same frequency. At P, the amplitudes of the waves from the two sources alone are 5.0 mm and 3.0 mm, and the path difference is $3.5\lambda$. Find the amplitude of vibration of the water at P and the total distance moved up and down by the water at P in one period.',
    r'程差 $3.5\lambda$，相消干涉：振幅 $=5.0-3.0=2.0$ mm \quad 1A\\一個周期內移動 $4\times2.0=8.0$ mm \quad 1A',
    r'Path difference $3.5\lambda$, destructive: amplitude $=5.0-3.0=2.0$ mm \quad 1A\\Distance in one period $=4\times2.0=8.0$ mm \quad 1A')

pd, v, fmin, fmax = 5.0, 30.0, 10, 25
ns = [k for k in range(20) if fmin <= v * (k + 0.5) / pd <= fmax]
fl = [v * (k + 0.5) / pd for k in ns]
assert ns == [2, 3] and fl == [15.0, 21.0]
s(T, 3, 3, 4,
    r'兩個同相波源產生水波，波速為 30 cm s$^{-1}$。P 點的程差為 5.0 cm。若波源的頻率 $f$ 可在 $%d\text{ Hz}\le f\le%d\text{ Hz}$ 之間調校，求所有令 P 點出現相消干涉的頻率。' % (fmin, fmax),
    r'Two in-phase sources produce water waves travelling at 30 cm s$^{-1}$. The path difference at P is 5.0 cm. If the frequency $f$ of the sources can be adjusted within $%d\text{ Hz}\le f\le%d\text{ Hz}$, find all the frequencies that give destructive interference at P.' % (fmin, fmax),
    r'$5.0=(n+\frac{1}{2})\lambda$，$f=\dfrac{v}{\lambda}=\dfrac{30(n+\frac{1}{2})}{5.0}=%s(n+\frac{1}{2})$ \quad 1M\\在範圍內：$n=%d,%d$ \quad 1M\\$f=%s$ Hz、%s Hz \quad 1A' % (sf(v / pd, 1), ns[0], ns[1], sf(fl[0], 2), sf(fl[1], 2)),
    r'$5.0=(n+\frac{1}{2})\lambda$, $f=\dfrac{v}{\lambda}=\dfrac{30(n+\frac{1}{2})}{5.0}=%s(n+\frac{1}{2})$ \quad 1M\\Within the range: $n=%d,%d$ \quad 1M\\$f=%s$ Hz, %s Hz \quad 1A' % (sf(v / pd, 1), ns[0], ns[1], sf(fl[0], 2), sf(fl[1], 2)))

f, v = 8.0, 24.0
lam = v / f
s(T, 3, 3, 4,
    r'兩個同相波源 S$_1$ 和 S$_2$ 以 8.0 Hz 振動，水波的波速為 24 cm s$^{-1}$。P 點與兩個波源的距離相等。若把 S$_1$ 沿 PS$_1$ 的延長線慢慢移離 P，求 S$_1$ 要移動的最短距離，令 P 點 (i) 出現相消干涉；(ii) 再次出現建設性干涉。',
    r'Two in-phase sources S$_1$ and S$_2$ vibrate at 8.0 Hz and the water waves travel at 24 cm s$^{-1}$. P is equidistant from the two sources. If S$_1$ is slowly moved away from P along PS$_1$ extended, find the minimum distance S$_1$ must move so that at P (i) destructive interference occurs; (ii) constructive interference occurs again.',
    r'$\lambda=\dfrac{24}{8.0}=%s$ cm；移動距離等於程差 \quad 1M\\(i) $\frac{1}{2}\lambda=%s$ cm \quad 1A\\(ii) $\lambda=%s$ cm \quad 1A' % (sf(lam, 2), sf(lam / 2, 2), sf(lam, 2)),
    r'$\lambda=\dfrac{24}{8.0}=%s$ cm; the distance moved equals the path difference \quad 1M\\(i) $\frac{1}{2}\lambda=%s$ cm \quad 1A\\(ii) $\lambda=%s$ cm \quad 1A' % (sf(lam, 2), sf(lam / 2, 2), sf(lam, 2)))

d, v = 6.0, 24.0
vals = [d / (n + 0.5) for n in range(20) if 2.0 <= d / (n + 0.5) <= 3.0]
assert len(vals) == 1 and near(vals[0], 2.4)
s(T, 3, 3, 4,
    r'兩個點波源 S$_1$ 和 S$_2$ 相距 6.0 cm，以相同頻率但反相振動，水波的波速為 24 cm s$^{-1}$。若要 S$_1$S$_2$ 延長線上（S$_2$ 外側）所有位置都出現建設性干涉，而波長須介乎 2.0 cm 至 3.0 cm，求所需的波長及頻率。',
    r'Two point sources S$_1$ and S$_2$ are 6.0 cm apart and vibrate at the same frequency but in antiphase. The water waves travel at 24 cm s$^{-1}$. For constructive interference at every position on S$_1$S$_2$ extended (beyond S$_2$), with a wavelength between 2.0 cm and 3.0 cm, find the wavelength and frequency required.',
    r'延長線上程差 $=6.0$ cm；反相波源建設性：$6.0=(n+\frac{1}{2})\lambda$ \quad 1M\\$n=2$：$\lambda=\dfrac{6.0}{2.5}=%s$ cm（$n=1$、3 得 4.0 cm、1.71 cm，不在範圍內）\quad 1A\\$f=\dfrac{24}{2.4}=%s$ Hz \quad 1A' % (sf(vals[0], 2), sf(v / vals[0], 2)),
    r'Path difference on the extended line $=6.0$ cm; antiphase constructive: $6.0=(n+\frac{1}{2})\lambda$ \quad 1M\\$n=2$: $\lambda=\dfrac{6.0}{2.5}=%s$ cm ($n=1$, 3 give 4.0 cm, 1.71 cm, out of range) \quad 1A\\$f=\dfrac{24}{2.4}=%s$ Hz \quad 1A' % (sf(vals[0], 2), sf(v / vals[0], 2)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    for q in Q:
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('diff', 'MC'): 17, ('diff', 'SQ'): 10, ('diff', 'S'): 7,
                           ('interf', 'MC'): 33, ('interf', 'SQ'): 20, ('interf', 'S'): 13}), cnt
    dd = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and abs(dd[1] - 30) <= 3 and abs(dd[2] - 50) <= 4 and abs(dd[3] - 20) <= 3, dd
    return cnt, dd, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
