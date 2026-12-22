# B1 新題（批次 B1-b5）：量度速度的方法（紙帶、頻閃照片、光閘、數據記錄器）＋ 速率與速度
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'timer': {'zh': '量度速度的方法', 'en': 'Measuring speed'},
          'speed': {'zh': '速率與速度', 'en': 'Speed and velocity'}}
T = 'timer'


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


def dp(x, n=1):
    """取 n 位小數（四捨五入）。"""
    return str(Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def g(x):
    s_ = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s_ in ('-0', '') else s_


MS = r'm s$^{-1}$'
CMS = r'cm s$^{-1}$'
KH = r'km h$^{-1}$'
MSm = r'\text{ m s}^{-1}'
CMSm = r'\text{ cm s}^{-1}'
KHm = r'\text{ km h}^{-1}'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'

LAB = {
    'zh': {'tape': '紙帶', 'move': '紙帶移動方向', 'gate': '光閘', 'timer': '計時器', 'card': '卡紙',
           'ticker': '打點計時器', 'trolley': '小車', 'runway': '跑道', 'logger': '數據記錄器', 'sensor': '運動感應器',
           'len': '長度 / cm', 'strip': '紙帶段', 'motion': '運動方向', 'X': '光閘 X', 'Y': '光閘 Y', 'ac': '低壓交流電源'},
    'en': {'tape': 'ticker tape', 'move': 'direction of motion of tape', 'gate': 'light gate', 'timer': 'timer', 'card': 'card',
           'ticker': 'ticker-tape timer', 'trolley': 'trolley', 'runway': 'runway', 'logger': 'data-logger', 'sensor': 'motion sensor',
           'len': 'length / cm', 'strip': 'strip', 'motion': 'direction of motion', 'X': 'light gate X', 'Y': 'light gate Y', 'ac': 'low-voltage a.c. supply'},
}


def arrow_mid(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,%.2f) (%.3f,%.3f) -- ++(0,%.2f);' % (x1, y - 0.15, 0.3, x2, y - 0.15, 0.3))


def ruler(lo, hi, s, y, minor=0.1, mid=0.5, major=1.0, labstep=None, x0=0.0, fmt=None):
    """水平直尺：上邊在 y；lo..hi 以 cm 計；s：每 cm 的長度。刻度由上邊向下。"""
    b = r'\draw[fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0 + lo * s - max(0.3 * major * s, 0.3), y, x0 + hi * s + 0.66 + 0.07 * len(g(hi)), y - 0.7)
    b += r'\node[font=\scriptsize,anchor=west,inner sep=1pt] at (%.3f,%.3f) {cm};' % (x0 + hi * s + 0.16 + 0.07 * len(g(hi)), y - 0.5)
    n = int(round((hi - lo) / minor))
    labstep = labstep or major
    for i in range(n + 1):
        v = lo + i * minor
        x = x0 + v * s
        if abs(v / major - round(v / major)) < 1e-6:
            L = 0.3
        elif abs(v / mid - round(v / mid)) < 1e-6:
            L = 0.21
        else:
            L = 0.12
        b += r'\draw[line width=0.35pt] (%.3f,%.3f) -- ++(0,%.2f);' % (x, y, -L)
        if abs(v / labstep - round(v / labstep)) < 1e-6:
            b += r'\node[font=\scriptsize,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x, y - 0.5, (fmt or g)(v))
    return b


def tape(L, xs, s=1.0, labels=None, dims=(), rul=None, move=None, x0=0.0):
    """紙帶：xs 為各點位置（cm）。labels={i: 文字}；dims=[(i, j, 文字, 層)]；rul=(lo, hi) 在紙帶下畫直尺；
    move='r' 或 'l' 在紙帶上方畫紙帶移動方向。"""
    t = LAB[L]
    a, bnd = min(xs) - 0.8, max(xs) + 0.8
    if rul:
        a, bnd = min(a, rul[0] - 0.5), max(bnd, rul[1] + 0.5)
    X = lambda v: x0 + v * s
    b = PIC + r'\fill[gray!8] (%.3f,0) rectangle (%.3f,0.7); \draw (%.3f,0) -- (%.3f,0) (%.3f,0.7) -- (%.3f,0.7);' % (X(a), X(bnd), X(a), X(bnd), X(a), X(bnd))
    b += r'\draw[gray] (%.3f,0) -- (%.3f,0.7) (%.3f,0) -- (%.3f,0.7);' % (X(a), X(a), X(bnd), X(bnd))
    for v in xs:
        b += r'\fill (%.3f,0.35) circle (1.5pt);' % X(v)
    for i, lab in (labels or {}).items():
        b += r'\node[above,inner sep=2pt] at (%.3f,0.7) {%s};' % (X(xs[i]), lab)
    ybase = -0.15
    if rul:
        b += ruler(rul[0], rul[1], s, -0.05, x0=x0)
        ybase = -0.95
    for d in dims:
        i, j, lab = d[0], d[1], d[2]
        lev = d[3] if len(d) > 3 else 0
        y = ybase - 0.35 - 0.75 * lev
        b += r'\draw[gray,densely dotted] (%.3f,0.35) -- (%.3f,%.3f) (%.3f,0.35) -- (%.3f,%.3f);' % (X(xs[i]), X(xs[i]), y - 0.05, X(xs[j]), X(xs[j]), y - 0.05)
        b += r'\draw[{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below,inner sep=2pt,fill=white] {%s};' % (X(xs[i]), y, X(xs[j]), y, lab)
    if move:
        ym = 1.45 if labels else 1.15
        xm = (X(a) + X(bnd)) / 2
        if move == 'r':
            b += arrow_mid(xm - 0.9, ym, xm + 0.9, ym, 'semithick')
        else:
            b += arrow_mid(xm + 0.9, ym, xm - 0.9, ym, 'semithick')
        b += r'\node[right,inner sep=4pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (xm + 0.9, ym, t['move'])
    return b + END


def strobe(L, xs, lo, hi, s=0.1, labels=None, step=10, minor=1, r=0.2, arrow=True):
    """頻閃照片：直尺（cm）上的球影像。xs：球心位置（cm）。"""
    t = LAB[L]
    b = PIC + r'\fill[black!85] (%.3f,-0.95) rectangle (%.3f,1.35);' % ((lo - 3) * s - 0.3, hi * s + 0.9)
    b += ruler(lo, hi, s, 0.0, minor=minor, mid=step / 2, major=step, labstep=step)
    for i, v in enumerate(xs):
        b += r'\draw[white,line width=0.3pt] (%.3f,0.0) -- (%.3f,%.3f);' % (v * s, v * s, 0.55 - r)
        b += r'\fill[white] (%.3f,0.55) circle (%.3f); \draw[gray!70,line width=0.6pt] (%.3f,0.55) circle (%.3f);' % (v * s, r, v * s, r * 0.55)
        if labels and i in labels:
            b += r'\node[white,above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (v * s, 0.55 + r, labels[i])
    if arrow:
        b += arrow_mid((lo + hi) / 2 * s - 0.9, 1.75, (lo + hi) / 2 * s + 0.9, 1.75, 'semithick')
        b += r'\node[right,inner sep=4pt,font=\footnotesize] at (%.3f,1.75) {%s};' % ((lo + hi) / 2 * s + 0.9, t['motion'])
    return b + END


def trolley(x, w=1.8, card=True, ch=0.9):
    b = r'\draw[thick,fill=white] (%.3f,0.3) rectangle (%.3f,0.8);' % (x, x + w)
    b += r'\draw[fill=white] (%.3f,0.15) circle (0.15) (%.3f,0.15) circle (0.15);' % (x + 0.35, x + w - 0.35)
    if card:
        b += r'\draw[fill=gray!35] (%.3f,0.8) rectangle (%.3f,%.3f);' % (x + w / 2 - 0.4, x + w / 2 + 0.4, 0.8 + ch)
    return b


def gatebox(gx, disp=None, lab=None, tx=None, boxlab=None):
    b = r'\draw[very thick] (%.3f,1.05) -- (%.3f,2.3) -- (%.3f,2.3) -- (%.3f,1.05);' % (gx - 0.3, gx - 0.3, gx + 0.3, gx + 0.3)
    b += r'\draw[densely dashed,red!70!black] (%.3f,1.35) -- (%.3f,1.35);' % (gx - 0.3, gx + 0.3)
    if lab:
        b += r'\node[above,inner sep=2pt] at (%.3f,2.3) {%s};' % (gx, lab)
    if disp is not None:
        tx = tx if tx is not None else gx + 1.4
        b += r'\draw (%.3f,2.0) -- (%.3f,2.0) -- (%.3f,2.3);' % (gx + 0.3, tx + 0.3, tx + 0.3)
        b += r'\draw[thick,fill=white] (%.3f,2.3) rectangle (%.3f,3.1); \draw (%.3f,2.45) rectangle (%.3f,2.95);' % (tx, tx + 2.0, tx + 0.15, tx + 1.85)
        b += r'\node[font=\ttfamily] at (%.3f,2.7) {%s};' % (tx + 1.0, disp)
        if boxlab:
            b += r'\node[above,inner sep=2pt] at (%.3f,3.1) {%s};' % (tx + 1.0, boxlab)
    return b


def gatefig(L, card=None, disp=None, flag=None, gx=5.0):
    """光閘裝置（側視，不按比例）。card：卡紙長度文字；disp：計時器顯示；flag=(a, gap) 雙片卡（文字）。"""
    t = LAB[L]
    b = PIC + r'\draw[thick] (0,0) -- (8.2,0);'
    if flag:
        b += trolley(0.4, w=2.4, card=False)
        b += r'\draw[fill=gray!35] (0.65,0.8) rectangle (1.05,1.7) (2.15,0.8) rectangle (2.55,1.7);'
        b += dimh(0.65, 1.05, 1.95, '') + r'\node[left,inner sep=2pt] at (0.6,1.95) {%s};' % flag[0]
        b += dimh(1.05, 2.15, 2.65, flag[1], 'above')
        b += r'\draw[gray] (1.05,1.7) -- (1.05,2.5) (2.15,1.7) -- (2.15,2.5);'
        b += arrow_mid(3.0, 0.55, 4.0, 0.55, 'semithick')
    else:
        b += trolley(0.4)
        if card:
            b += dimh(0.9, 1.7, 2.0, card, 'above')
        b += arrow_mid(2.4, 0.55, 3.4, 0.55, 'semithick')
    b += r'\node[below,inner sep=3pt] at (1.3,0) {%s};' % t['trolley']
    b += gatebox(gx, disp, t['gate'], boxlab=t['timer'] if disp else None)
    return b + END


def gate2(L, dispX, dispY, dist=None, card=None, tilt=0):
    """兩個光閘，各接一部計時器。tilt：跑道向右下傾斜的角度（度）。"""
    t = LAB[L]
    b = (PIC.replace(']', ',rotate=%g]' % -tilt, 1) if tilt else PIC) + r'\draw[thick] (0,0) -- (10.6,0);'
    b += trolley(0.3)
    if card:
        b += dimh(0.8, 1.6, 2.0, card, 'above')
    b += arrow_mid(2.3, 0.55, 3.3, 0.55, 'semithick')
    b += r'\node[below,inner sep=3pt] at (1.2,0) {%s};' % t['trolley']
    for gx, dsp, nm, tx in ((4.8, dispX, 'X', 2.5), (8.6, dispY, 'Y', 6.3)):
        b += r'\draw[very thick] (%.3f,1.05) -- (%.3f,2.3) -- (%.3f,2.3) -- (%.3f,1.05);' % (gx - 0.3, gx - 0.3, gx + 0.3, gx + 0.3)
        b += r'\draw[densely dashed,red!70!black] (%.3f,1.35) -- (%.3f,1.35);' % (gx - 0.3, gx + 0.3)
        b += r'\node[right,inner sep=3pt] at (%.3f,1.4) {%s};' % (gx + 0.3, nm)
        if dsp is not None:
            b += r'\draw (%.3f,2.3) -- (%.3f,2.7);' % (gx, gx)
            b += r'\draw[thick,fill=white] (%.3f,2.7) rectangle (%.3f,3.5); \draw (%.3f,2.85) rectangle (%.3f,3.35);' % (gx - 1.0, gx + 1.0, gx - 0.85, gx + 0.85)
            b += r'\node[font=\ttfamily] at (%.3f,3.1) {%s};' % (gx, dsp)
    if dist:
        b += dimh(4.8, 8.6, -0.6, dist)
    return b + END


def tickerfig(L, dots=True):
    """打點計時器實驗裝置（側視）。"""
    t = LAB[L]
    b = PIC + r'\draw[thick] (0,0) -- (10,0);'
    b += r'\draw[thick,fill=white] (0.2,0) rectangle (1.9,1.0); \node[align=center,font=\footnotesize] at (1.05,1.45) {%s};' % t['ticker']
    b += r'\draw[fill=gray!8] (-0.6,0.62) rectangle (6.6,0.74);'
    if dots:
        for i in range(12):
            b += r'\fill (%.3f,0.68) circle (0.9pt);' % (2.3 + i * 0.36)
    b += trolley(6.6, card=False)
    b += r'\node[below,inner sep=3pt] at (7.5,0) {%s};' % t['trolley']
    b += r'\node[above,inner sep=3pt] at (4.3,0.74) {%s};' % t['tape']
    b += arrow_mid(8.6, 0.55, 9.6, 0.55, 'semithick')
    return b + END


def tapechart(L, hs, s=0.5, w=0.8, top=None):
    """紙帶圖：每段紙帶（5 個點間隔）並排貼上；hs 為各段長度（cm）。縱軸刻度每 1 cm。"""
    t = LAB[L]
    H = top or math.ceil(max(hs)) + 1
    b = PIC + r'\draw[%s] (0,0) -- (0,%.2f) node[above] {%s};' % (AR, H * s + 0.4, t['len'])
    b += r'\draw (0,0) -- (%.2f,0);' % (len(hs) * w + 0.5)
    for k in range(0, H + 1):
        b += r'\draw[gray!45] (0,%.3f) -- (%.3f,%.3f);' % (k * s, len(hs) * w + 0.3, k * s)
        b += r'\draw (0,%.3f) -- ++(-0.1,0) node[left,font=\scriptsize] {%d};' % (k * s, k)
    for i, h in enumerate(hs):
        x = 0.25 + i * w
        b += r'\draw[fill=gray!15] (%.3f,0) rectangle (%.3f,%.3f);' % (x, x + w, h * s)
        b += r'\node[below,font=\scriptsize] at (%.3f,0) {%d};' % (x + w / 2, i + 1)
    b += r'\node[below,inner sep=8pt,font=\footnotesize] at (%.3f,-0.1) {%s};' % ((len(hs) * w) / 2 + 0.25, t['strip'])
    return b + END


def sensorfig(L, xlab='x'):
    t = LAB[L]
    b = PIC + r'\draw[thick] (0,0) -- (9,0);'
    b += r'\draw[thick,fill=white] (0,0) rectangle (0.8,0.9); \draw (0.8,0.2) -- (1.0,0.05) -- (1.0,0.85) -- (0.8,0.7);'
    b += r'\node[above,inner sep=2pt] at (0.45,0.9) {%s};' % t['sensor']
    for k in range(3):
        b += r'\draw[gray] (%.2f,0.45) ++(-30:%.2f) arc (-30:30:%.2f);' % (1.0, 0.3 + 0.25 * k, 0.3 + 0.25 * k)
    b += trolley(5.0, card=False)
    b += r'\draw[%s] (1.0,-0.45) -- (3.4,-0.45) node[right] {$+$};' % AR
    return b + END


def tab(rows, colfmt=None):
    n = len(rows[0])
    cf = colfmt or '|' + 'c|' * n
    body = r' \\ \hline '.join(' & '.join(r) for r in rows)
    return r'\begin{tabular}{%s}\hline %s \\ \hline\end{tabular}' % (cf, body)


def tabs(rz, re_):
    return {'fig_zh': tab(rz), 'fig_en': tab(re_)}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- helper ----------------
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


def u(v, unit):
    return '%s %s' % (v, unit)


Q = []
TT = r'打點計時器的頻率為 50 Hz'
TE = r'The ticker-tape timer has a frequency of 50 Hz'

# =====================================================================
# MC：量度速度的方法（timer）
# =====================================================================
T = 'timer'
# ---------- 易 ----------
# MC1 易：50 Hz 相鄰兩點時間
Q.append(mc(1,
    r'一部打點計時器的頻率為 50 Hz。紙帶上相鄰兩點之間的時間間隔是多少？',
    r'A ticker-tape timer has a frequency of 50 Hz. What is the time interval between two adjacent dots on the tape?',
    '0.02 s', ['0.05 s', '0.2 s', '50 s'], 'A',
    r'頻率 50 Hz 即每秒打 50 點，相鄰兩點的時間間隔 $=\dfrac{1}{50}=0.02$ s。B：誤當作 $\dfrac{1}{20}$ s；C：是 10 個間隔的時間；D：把頻率當作時間。',
    r'50 Hz means 50 dots per second, so the interval between adjacent dots $=\dfrac{1}{50}=0.02$ s. B: taken as $\dfrac{1}{20}$ s; C: the time for 10 intervals; D: frequency taken as time.'))

# MC2 易：11 點的時間
xs = [0.5 + 1.0 * i for i in range(11)]
Q.append(mc(1,
    TT + r'。下圖顯示一段紙帶，P 是最先打出的點，Q 是最後打出的點。由打出 P 至打出 Q 共經過多少時間？',
    TE + r'. The figure shows a section of ticker tape. P is the first dot printed and Q is the last dot printed. How much time has elapsed from printing P to printing Q?',
    '0.20 s', ['0.22 s', '0.18 s', '0.50 s'], 'C',
    r'由 P 至 Q 共 11 點，即 10 個間隔：$t=10\times0.02=0.20$ s。A：用點的數目 11 計算；B：用了 9 個間隔；D：把每個間隔當作 0.05 s。',
    r'There are 11 dots from P to Q, i.e. 10 intervals: $t=10\times0.02=0.20$ s. A: number of dots (11) used; B: 9 intervals used; D: each interval taken as 0.05 s.',
    **figs(tape, xs, 0.9, labels={0: 'P', 10: 'Q'})))

# MC3 易：等間距
xs = [0.5 + 1.4 * i for i in range(8)]
Q.append(mc(1,
    r'一輛小車拉着紙帶通過打點計時器，得出下圖所示的紙帶。紙帶上相鄰兩點的間距都相同。在這段時間內，小車的運動情況是怎樣的？',
    r'A trolley pulls a ticker tape through a ticker-tape timer and the tape shown below is obtained. The spacings between adjacent dots are all equal. How does the trolley move during this time?',
    ('以勻速率運動', 'It moves with a uniform speed.'),
    [('速率愈來愈大', 'Its speed keeps increasing.'), ('速率愈來愈小', 'Its speed keeps decreasing.'), ('保持靜止', 'It remains at rest.')], 'B',
    r'每個間隔的時間相同（0.02 s），而每段時間內移動的距離也相同，所以小車以勻速率運動。若靜止，所有點會打在同一位置。',
    r'Each interval takes the same time (0.02 s) and the distance moved in each interval is the same, so the trolley moves with a uniform speed. If it were at rest, all dots would be printed at the same place.',
    **figs(tape, xs, 1.0)))

# MC4 易：P 先打，間距增大
gaps = [0.5, 0.8, 1.1, 1.4, 1.7, 2.0, 2.3]
xs = [0.5]
for d_ in gaps:
    xs.append(xs[-1] + d_)
Q.append(mc(1,
    r'下圖所示的紙帶由一輛小車拉動通過打點計時器得出，P 是最先打出的點。由打出 P 開始，小車的運動情況是怎樣的？',
    r'The ticker tape shown was pulled through a ticker-tape timer by a trolley. P is the first dot printed. How does the trolley move from the time P is printed?',
    ('速率愈來愈大', 'Its speed keeps increasing.'),
    [('以勻速率運動', 'It moves with a uniform speed.'), ('速率愈來愈小', 'Its speed keeps decreasing.'), ('先加快，後減慢', 'It first speeds up and then slows down.')], 'D',
    r'由 P 開始，相鄰兩點的間距愈來愈大，即每 0.02 s 內移動的距離愈來愈大，所以小車的速率愈來愈大。C：誤以為點距大表示走得慢。',
    r'Starting from P, the spacing between adjacent dots keeps increasing, i.e. the distance moved in each 0.02 s keeps increasing, so the speed keeps increasing. C: wrongly thinking that larger spacing means slower motion.',
    **figs(tape, xs, 0.85, labels={0: 'P'})))

# MC5 易：頻閃 10 Hz
xs = [5, 20, 35, 50, 65]
v = 0.15 * 10
Q.append(mc(1,
    r'下圖是一個在水平桌面上滾動的小球的頻閃照片，閃光頻率為 10 Hz。照片中的直尺以 cm 為單位。小球的速率是多少？',
    r'The figure is a stroboscopic photograph of a small ball rolling on a horizontal table. The flash frequency is 10 Hz. The rule in the photograph is marked in cm. What is the speed of the ball?',
    u(sf(v, 2), MS), [u('0.15', MS), u('15', MS), u('0.015', MS)], 'A',
    r'相鄰兩個影像相隔 $20-5=15$ cm $=0.15$ m，時間間隔 $=\dfrac{1}{10}=0.1$ s。$v=\dfrac{0.15}{0.1}=%s%s$。B：把相鄰影像的距離當作速率；C：用了 cm 而非 m；D：誤把距離乘以時間。' % (sf(v, 2), MSm),
    r'Adjacent images are $20-5=15$ cm $=0.15$ m apart and the time interval $=\dfrac{1}{10}=0.1$ s. $v=\dfrac{0.15}{0.1}=%s%s$. B: spacing taken as speed; C: cm used instead of m; D: distance multiplied by time.' % (sf(v, 2), MSm),
    **figs(strobe, xs, 0, 70, 0.14)))

# MC6 易：光閘 5.0 cm 0.040 s
l_, t_ = 0.050, 0.040
v = l_ / t_
Q.append(mc(1,
    r'如圖所示，一輛小車上裝有一張長 5.0 cm 的卡紙。小車通過光閘時，與光閘連接的計時器顯示卡紙遮擋光束的時間。小車通過光閘時的速率約是多少？',
    r'As shown in the figure, a card of length 5.0 cm is mounted on a trolley. When the trolley passes through a light gate, the timer connected to the light gate shows the time for which the card blocks the light beam. What is the approximate speed of the trolley when it passes through the light gate?',
    u(sf(v, 3), MS), [u(sf(v / 10, 3), MS), u('125', MS), u(sf(t_ / l_, 2), MS)], 'B',
    r'$v=\dfrac{\text{卡紙長度}}{\text{遮擋時間}}=\dfrac{0.050}{0.040}=%s%s$。A：5.0 cm 換算成 0.0050 m；C：用了 cm 卻寫 m s$^{-1}$；D：時間除以長度。' % (sf(v, 3), MSm),
    r'$v=\dfrac{\text{card length}}{\text{time blocked}}=\dfrac{0.050}{0.040}=%s%s$. A: 5.0 cm converted to 0.0050 m; C: cm used but unit written as m s$^{-1}$; D: time divided by length.' % (sf(v, 3), MSm),
    **figs(gatefig, card='5.0 cm', disp='0.040 s')))

# MC7 易：哪些可量速率
Q.append(mc(1,
    r'一名學生想量度一輛在跑道上移動的小車的速率。下列哪些器材組合可以用來找出小車的速率？\\(1) 打點計時器及紙帶，加上直尺\\(2) 光閘及計時器，加上一張已知長度的卡紙\\(3) 只用一把米尺',
    r'A student wants to measure the speed of a trolley moving on a runway. Which of the following combinations of apparatus can be used to find the speed of the trolley?\\(1) a ticker-tape timer and ticker tape, together with a rule\\(2) a light gate and a timer, together with a card of known length\\(3) a metre rule only',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'求速率需要量度距離及時間。(1) 紙帶上的點給出時間（每間隔 0.02 s），直尺量距離；(2) 卡紙長度除以遮擋光束的時間；(3) 只有米尺只能量距離，不能量時間。',
    r'Finding speed requires measuring both distance and time. (1) The dots give the time (0.02 s per interval) and the rule measures distance; (2) card length divided by the time the beam is blocked; (3) a metre rule alone measures distance only, not time.'))

# MC8 易：頻閃 5 Hz 6 個影像
Q.append(mc(1,
    r'一張頻閃照片以 5 Hz 的閃光頻率拍攝，照片中共有 6 個小球影像。由第一個影像至最後一個影像經過了多少時間？',
    r'A stroboscopic photograph is taken with a flash frequency of 5 Hz. There are 6 images of a small ball in the photograph. How much time has elapsed from the first image to the last image?',
    '1.0 s', ['1.2 s', '0.20 s', '30 s'], 'D',
    r'相鄰影像相隔 $\dfrac{1}{5}=0.20$ s；6 個影像之間有 5 個間隔：$t=5\times0.20=1.0$ s。A：用了 6 個間隔；B：只是一個間隔的時間；C：把頻率乘以影像數目。',
    r'Adjacent images are $\dfrac{1}{5}=0.20$ s apart; 6 images have 5 intervals: $t=5\times0.20=1.0$ s. A: 6 intervals used; B: the time of one interval only; C: frequency multiplied by the number of images.'))

# MC9 易：光閘直接量度
Q.append(mc(1,
    r'在用光閘量度小車速率的實驗中，與光閘連接的計時器直接量度的是',
    r'In an experiment to measure the speed of a trolley using a light gate, the timer connected to the light gate directly measures',
    ('卡紙遮擋光束的時間。', 'the time for which the card blocks the light beam.'),
    [('小車由靜止開始移動至到達光閘的時間。', 'the time from when the trolley starts moving to when it reaches the light gate.'),
     ('小車的速率。', 'the speed of the trolley.'),
     ('卡紙的長度。', 'the length of the card.')], 'A',
    r'卡紙通過時遮擋光束，計時器記錄光束被遮擋的時間；速率要由「卡紙長度 ÷ 遮擋時間」計算出來。卡紙長度要另外用直尺量度。',
    r'The card blocks the light beam as it passes and the timer records how long the beam is blocked. The speed is then calculated from card length ÷ time blocked; the card length is measured separately with a rule.'))

# MC10 易：勻速 0.60 m/s 的點距
v = 0.60
d = v * 0.02
Q.append(mc(1,
    r'一輛小車以 0.60 %s 的勻速率拉着紙帶通過頻率為 50 Hz 的打點計時器。紙帶上相鄰兩點的間距是多少？' % MS,
    r'A trolley moving at a uniform speed of 0.60 %s pulls a ticker tape through a ticker-tape timer of frequency 50 Hz. What is the spacing between two adjacent dots on the tape?' % MS,
    '%s cm' % sf(d * 100, 2), ['3.0 cm', '0.12 cm', '12 cm'], 'B',
    r'間距 $=vt=0.60\times0.02=0.012$ m $=1.2$ cm。A：用了 $\dfrac{1}{20}$ s；C、D：m 與 cm 換算錯誤。',
    r'Spacing $=vt=0.60\times0.02=0.012$ m $=1.2$ cm. A: $\dfrac{1}{20}$ s used; C, D: errors in converting between m and cm.'))
assert sf(d * 100, 2) == '1.2'

# ---------- 中 ----------
# MC11 中：直尺讀數求平均速率
xs = [0.5 + 1.2 * i for i in range(7)]
dPQ = xs[5] - xs[0]
v = dPQ / 100 / (5 * 0.02)
Q.append(mc(2,
    TT + r'。下圖顯示一段紙帶及放在紙帶下的直尺。小車由打出 P 至打出 Q 期間的平均速率是多少？',
    TE + r'. The figure shows a section of ticker tape with a rule placed below it. What is the average speed of the trolley from the printing of P to the printing of Q?',
    u(sf(v, 2), MS), [u(sf(dPQ / 100 / 0.12, 2), MS), u(sf(xs[5] / 100 / 0.10, 2), MS), u(sf(dPQ / 100 / 0.01, 2), MS)], 'C',
    r'P 在 %s cm，Q 在 %s cm，PQ $=%s$ cm $=%s$ m。P 至 Q 有 5 個間隔，$t=5\times0.02=0.10$ s。$v=\dfrac{%s}{0.10}=%s%s$。A：用 6 點計時間（0.12 s）；B：直接用 Q 的讀數 %s cm；D：把 5 個間隔當作 0.01 s。' % (g(xs[0]), g(xs[5]), g(dPQ), g(dPQ / 100), g(dPQ / 100), sf(v, 2), MSm, g(xs[5])),
    r'P is at %s cm and Q at %s cm, so PQ $=%s$ cm $=%s$ m. There are 5 intervals from P to Q, $t=5\times0.02=0.10$ s. $v=\dfrac{%s}{0.10}=%s%s$. A: time from 6 dots (0.12 s); B: the reading of Q (%s cm) used directly; D: 5 intervals taken as 0.01 s.' % (g(xs[0]), g(xs[5]), g(dPQ), g(dPQ / 100), g(dPQ / 100), sf(v, 2), MSm, g(xs[5])),
    **figs(tape, xs, 1.0, labels={0: 'P', 5: 'Q'}, rul=(0, 8))))

# MC12 中：整段紙帶平均速率
gaps = [1.2 + 0.2 * k for k in range(9)]
xs = [0.4]
for d_ in gaps:
    xs.append(xs[-1] + d_)
tot = sum(gaps)
v = tot / 100 / (9 * 0.02)
Q.append(mc(2,
    TT + r'。下圖顯示一輛小車拉動的紙帶，圖中標示了第一點至最後一點的距離。小車在這段時間內的平均速率是多少？',
    TE + r'. The figure shows a ticker tape pulled by a trolley. The distance from the first dot to the last dot is marked. What is the average speed of the trolley during this time?',
    u(sf(v, 2), MS), [u(sf(tot / 100 / 0.20, 2), MS), u(sf(tot / 100 / 0.16, 2), MS), u(sf(tot / 100 / 0.02, 2), MS)], 'D',
    r'圖中有 10 點，即 9 個間隔：$t=9\times0.02=0.18$ s。平均速率 $=\dfrac{0.180}{0.18}=%s%s$。A：用了 10 個間隔；B：用了 8 個間隔；C：只除以一個間隔的時間。' % (sf(v, 2), MSm),
    r'There are 10 dots, i.e. 9 intervals: $t=9\times0.02=0.18$ s. Average speed $=\dfrac{0.180}{0.18}=%s%s$. A: 10 intervals used; B: 8 intervals used; C: divided by the time of one interval only.' % (sf(v, 2), MSm),
    **figs(tape, xs, 0.55, dims=[(0, 9, '18.0 cm')])))

# MC13 中：頻率加倍
Q.append(mc(2,
    r'一輛小車以勻速率拉着紙帶通過打點計時器。若小車的速率不變，但把打點計時器的頻率由 50 Hz 改為 100 Hz，紙帶上會有甚麼改變？',
    r'A trolley moving at a uniform speed pulls a ticker tape through a ticker-tape timer. If the speed of the trolley is unchanged but the frequency of the timer is changed from 50 Hz to 100 Hz, what change will be seen on the tape?',
    ('相鄰兩點的間距減半', 'The spacing between adjacent dots is halved.'),
    [('相鄰兩點的間距加倍', 'The spacing between adjacent dots is doubled.'),
     ('相鄰兩點的間距不變，但點變得較深色', 'The spacing between adjacent dots is unchanged but the dots become darker.'),
     ('點的間距由小變大', 'The spacing between the dots increases along the tape.')], 'A',
    r'100 Hz 時每兩點相隔 0.01 s，是原來的一半。速率不變，間距 $=vt$ 也變為原來的一半。小車仍是勻速，所以間距仍然相等。',
    r'At 100 Hz the dots are 0.01 s apart, half the original. With the same speed, the spacing $=vt$ is also halved. The trolley still moves uniformly, so the spacings remain equal.'))

# MC14 中：由速率求閃光頻率
v, d = 2.0, 0.25
f = v / d
Q.append(mc(2,
    r'一個小球以 2.0 %s 的勻速率在地上滾動。在它的頻閃照片中，相鄰兩個影像相隔 25 cm。閃光頻率是多少？' % MS,
    r'A small ball rolls along the floor at a uniform speed of 2.0 %s. In its stroboscopic photograph, adjacent images are 25 cm apart. What is the flash frequency?' % MS,
    '%s Hz' % sf(f, 2), ['0.13 Hz', '13 Hz', '80 Hz'], 'B',
    r'相鄰影像的時間間隔 $t=\dfrac{d}{v}=\dfrac{0.25}{2.0}=0.125$ s，頻率 $f=\dfrac{1}{t}=%s$ Hz。A：把時間間隔當作頻率；C：用 cm 計算，把 $\dfrac{25}{2.0}$ 當作頻率；D：把 25 cm 當作 0.025 m。' % sf(f, 2),
    r'Time between adjacent images $t=\dfrac{d}{v}=\dfrac{0.25}{2.0}=0.125$ s, frequency $f=\dfrac{1}{t}=%s$ Hz. A: time interval taken as frequency; C: cm used and $\dfrac{25}{2.0}$ taken as the frequency; D: 25 cm taken as 0.025 m.' % sf(f, 2)))

# MC15 中：頻閃，首尾平均速率
xs = [10, 18, 30, 46, 66]
v = (xs[-1] - xs[0]) / 100 / 0.4
Q.append(mc(2,
    r'下圖是一個小球在水平面上滾動的頻閃照片，閃光頻率為 10 Hz，直尺以 cm 為單位。由第一個影像至最後一個影像，小球的平均速率是多少？',
    r'The figure is a stroboscopic photograph of a small ball rolling on a horizontal surface. The flash frequency is 10 Hz and the rule is marked in cm. What is the average speed of the ball from the first image to the last image?',
    u(sf(v, 2), MS), [u(sf(0.56 / 0.5, 3), MS), u(sf(0.66 / 0.4, 3), MS), u(sf(v / 10, 2), MS)], 'C',
    r'距離 $=66-10=56$ cm $=0.56$ m；5 個影像有 4 個間隔，$t=4\times0.1=0.4$ s。平均速率 $=\dfrac{0.56}{0.4}=%s%s$。A：用了 5 個間隔；B：用最後影像的讀數 66 cm；D：單位換算錯誤。' % (sf(v, 2), MSm),
    r'Distance $=66-10=56$ cm $=0.56$ m; 5 images have 4 intervals, $t=4\times0.1=0.4$ s. Average speed $=\dfrac{0.56}{0.4}=%s%s$. A: 5 intervals used; B: the reading of the last image (66 cm) used; D: unit conversion error.' % (sf(v, 2), MSm),
    **figs(strobe, xs, 0, 70, 0.14)))

# MC16 中：兩光閘之間的平均速率
dd, tt = 0.60, 0.40
v = dd / tt
Q.append(mc(2,
    r'如圖所示，兩個光閘 X 和 Y 相距 0.60 m。小車上的卡紙先後遮擋 X 和 Y 的光束，數據記錄器量得由卡紙開始遮擋 X 至開始遮擋 Y 相隔 0.40 s。小車由 X 至 Y 的平均速率是多少？',
    r'As shown in the figure, two light gates X and Y are 0.60 m apart. The card on the trolley blocks the beams of X and Y in turn. A data-logger records that the card starts to block Y 0.40 s after it starts to block X. What is the average speed of the trolley from X to Y?',
    u(sf(v, 2), MS), [u(sf(tt / dd, 2), MS), u(sf(dd * tt, 2), MS), u('150', MS)], 'D',
    r'平均速率 $=\dfrac{0.60}{0.40}=%s%s$。A：時間除以距離；B：距離乘以時間；C：用了 60 cm 但單位寫作 m s$^{-1}$。' % (sf(v, 2), MSm),
    r'Average speed $=\dfrac{0.60}{0.40}=%s%s$. A: time divided by distance; B: distance times time; C: 60 cm used but unit written as m s$^{-1}$.' % (sf(v, 2), MSm),
    **figs(gate2, None, None, dist='0.60 m')))

# MC17 中：兩光閘判斷
l_, tX, tY = 0.040, 0.050, 0.032
vX, vY = l_ / tX, l_ / tY
Q.append(mc(2,
    r'小車上裝有一張長 4.0 cm 的卡紙，先後通過光閘 X 和 Y。與 X 和 Y 連接的計時器分別顯示 0.050 s 和 0.032 s，如圖所示。下列哪些描述正確？\\(1) 小車通過 X 時的速率約為 %s %s。\\(2) 小車通過 Y 時的速率比通過 X 時小。\\(3) 小車由 X 至 Y 期間在加快。' % (sf(vX, 2), MS),
    r'A card of length 4.0 cm on a trolley passes through light gates X and Y in turn. The timers connected to X and Y show 0.050 s and 0.032 s respectively, as shown in the figure. Which of the following statements are correct?\\(1) The speed of the trolley when passing X is about %s %s.\\(2) The speed of the trolley when passing Y is smaller than that when passing X.\\(3) The trolley speeds up from X to Y.' % (sf(vX, 2), MS),
    st('13'), [st('12'), st('2'), st('123')], 'A',
    r'$v_X=\dfrac{0.040}{0.050}=%s%s$，$v_Y=\dfrac{0.040}{0.032}=%s%s$。卡紙在 Y 遮擋光束的時間較短，表示速率較大，所以 (2) 錯、(3) 對。' % (sf(vX, 2), MSm, sf(vY, 3), MSm),
    r'$v_X=\dfrac{0.040}{0.050}=%s%s$, $v_Y=\dfrac{0.040}{0.032}=%s%s$. The card blocks the beam at Y for a shorter time, so the speed there is larger: (2) is wrong and (3) is correct.' % (sf(vX, 2), MSm, sf(vY, 3), MSm),
    **figs(gate2, '0.050 s', '0.032 s', card='4.0 cm')))

# MC18 中：紙帶圖第 3 段
hs = [1.5, 2.5, 3.5, 4.5]
v = hs[2] / 100 / 0.10
Q.append(mc(2,
    TT + r'。一條紙帶每 5 個點間隔剪成一段，依次並排貼在下圖中。小車在第 3 段紙帶期間的平均速率是多少？',
    TE + r'. A ticker tape is cut into strips, each containing 5 dot intervals, and the strips are stuck side by side in order as shown. What is the average speed of the trolley during strip 3?',
    u(sf(v, 2), MS), [u(sf(hs[2] / 100 / 0.2, 3), MS), u(sf(hs[2] / 100 / 0.05, 2), MS), u(sf(hs[2], 2), MS)], 'B',
    r'每段有 5 個間隔，時間 $=5\times0.02=0.10$ s。第 3 段長 3.5 cm $=0.035$ m，$v=\dfrac{0.035}{0.10}=%s%s$。A：每段當作 0.2 s；C：每段當作 0.05 s；D：把長度當作速率。' % (sf(v, 2), MSm),
    r'Each strip has 5 intervals, time $=5\times0.02=0.10$ s. Strip 3 is 3.5 cm $=0.035$ m long, $v=\dfrac{0.035}{0.10}=%s%s$. A: each strip taken as 0.2 s; C: each strip taken as 0.05 s; D: length taken as speed.' % (sf(v, 2), MSm),
    **figs(tapechart, hs, 0.55)))

# MC19 中：哪一段最快
seg = [(3, 1.5), (4, 1.3), (2, 1.7), (5, 1.2)]
xs = [0.4]
idx = [0]
for n_, d_ in seg:
    for k in range(n_):
        xs.append(xs[-1] + d_)
    idx.append(len(xs) - 1)
names = 'ABCDE'
lens = [n_ * d_ for n_, d_ in seg]
spd = [l / (n_ * 0.02) for l, (n_, d_) in zip(lens, seg)]
assert max(range(4), key=lambda k: spd[k]) == 2
Q.append(mc(2,
    TT + r'。下圖顯示一條由小車拉動的紙帶，圖中標示了 A、B、C、D、E 五點及各段的長度。小車在哪一段的平均速率最大？',
    TE + r'. The figure shows a ticker tape pulled by a trolley. Five dots A, B, C, D and E and the lengths of the sections are marked. In which section is the average speed of the trolley the greatest?',
    'CD', ['AB', 'BC', 'DE'], 'C',
    r'各段平均速率 = 長度 ÷（間隔數 × 0.02 s）：AB $=\dfrac{%s}{0.06}$、BC $=\dfrac{%s}{0.08}$、CD $=\dfrac{%s}{0.04}$、DE $=\dfrac{%s}{0.10}$（cm s$^{-1}$），CD 最大（%s %s）。D：DE 最長，但所用時間也最長。' % (g(lens[0]), g(lens[1]), g(lens[2]), g(lens[3]), sf(spd[2], 2), CMS),
    r'Average speed of each section = length ÷ (number of intervals × 0.02 s): AB $=\dfrac{%s}{0.06}$, BC $=\dfrac{%s}{0.08}$, CD $=\dfrac{%s}{0.04}$, DE $=\dfrac{%s}{0.10}$ (cm s$^{-1}$); CD is the largest (%s %s). D: DE is the longest but also takes the longest time.' % (g(lens[0]), g(lens[1]), g(lens[2]), g(lens[3]), sf(spd[2], 2), CMS),
    **figs(tape, xs, 0.6, labels={idx[k]: names[k] for k in range(5)}, dims=[(idx[k], idx[k + 1], '%.1f cm' % lens[k]) for k in range(4)])))

# MC20 中：瞬時速率（前後兩點）
gaps = [1.2, 1.4, 1.5, 1.7, 1.9, 2.0]
xs = [0.5]
for d_ in gaps:
    xs.append(xs[-1] + d_)
dWY = xs[4] - xs[2]
v = dWY / 100 / 0.04
Q.append(mc(2,
    TT + r'。在下圖的紙帶上，W、X、Y 是三個相鄰的點，W 和 Y 相距 %s cm。小車在打出 X 時的瞬時速率約是多少？' % g(dWY),
    TE + r'. On the ticker tape shown, W, X and Y are three adjacent dots and W and Y are %s cm apart. What is the approximate instantaneous speed of the trolley when X is printed?' % g(dWY),
    u(sf(v, 2), MS), [u(sf(dWY / 100 / 0.02, 2), MS), u(sf(dWY / 100 / 0.08, 2), MS), u(sf(dWY / 100 / 0.06, 2), MS)], 'D',
    r'用 X 前後兩點 W、Y 之間的平均速率估計 X 的瞬時速率。W 至 Y 有 2 個間隔，$t=0.04$ s，$v\approx\dfrac{%s}{0.04}=%s%s$。A：只用 1 個間隔；B、C：時間算錯。' % (g(dWY / 100), sf(v, 2), MSm),
    r'The average speed between the dots W and Y on either side of X estimates the instantaneous speed at X. W to Y is 2 intervals, $t=0.04$ s, $v\approx\dfrac{%s}{0.04}=%s%s$. A: only 1 interval used; B, C: wrong time.' % (g(dWY / 100), sf(v, 2), MSm),
    **figs(tape, xs, 0.85, labels={2: 'W', 3: 'X', 4: 'Y'}, dims=[(2, 4, '%s cm' % g(dWY))])))

# MC21 中：卡紙闊窄判斷
Q.append(mc(2,
    r'一名學生用光閘及卡紙量度一輛沿斜面滾下、愈來愈快的小車通過某一位置時的速率。下列哪些說法正確？\\(1) 用較窄的卡紙，算出的速率較接近小車通過光閘時的瞬時速率。\\(2) 與用秒錶人手計時相比，用光閘計時可避免人的反應時間引起的誤差。\\(3) 只要計時器準確，卡紙的長度不需量度。',
    r'A student uses a light gate and a card to measure the speed of a trolley, which speeds up as it runs down a slope, when it passes a certain position. Which of the following statements are correct?\\(1) With a narrower card, the calculated speed is closer to the instantaneous speed of the trolley when it passes the light gate.\\(2) Compared with timing by hand using a stopwatch, timing with a light gate avoids errors due to human reaction time.\\(3) As long as the timer is accurate, the length of the card does not need to be measured.',
    st('12'), [st('13'), st('2'), st('123')], 'B',
    r'(1) 對：卡紙愈窄，遮擋時間愈短，算出的平均速率愈接近瞬時速率。(2) 對：光閘自動開始及停止計時。(3) 錯：速率 = 卡紙長度 ÷ 遮擋時間，必須知道卡紙長度。',
    r'(1) Correct: a narrower card blocks the beam for a shorter time, so the average speed is closer to the instantaneous speed. (2) Correct: the light gate starts and stops timing automatically. (3) Wrong: speed = card length ÷ time blocked, so the card length must be known.'))

# MC22 中：照片比例
dph, k, f = 2.0, 5, 20
v = dph * k / 100 * f
Q.append(mc(2,
    r'一輛玩具車在地上直線行駛，以閃光頻率 20 Hz 拍攝頻閃照片。照片的大小是實物的 $\dfrac{1}{5}$。在照片上，相鄰兩個玩具車影像相隔 2.0 cm。玩具車的速率是多少？',
    r'A toy car moves in a straight line on the floor and a stroboscopic photograph is taken with a flash frequency of 20 Hz. The photograph is $\dfrac{1}{5}$ of the actual size. On the photograph, adjacent images of the toy car are 2.0 cm apart. What is the speed of the toy car?',
    u(sf(v, 2), MS), [u(sf(dph / 100 * f, 2), MS), u(sf(dph * k / 100, 2), MS), u(sf(dph * k / 100 / 0.2, 2), MS)], 'A',
    r'實際距離 $=2.0\times5=10$ cm $=0.10$ m，時間間隔 $=\dfrac{1}{20}=0.05$ s，$v=\dfrac{0.10}{0.05}=%s%s$。B：沒有按比例換算；C：沒有除以時間（當作 1 s）；D：把比例 5 誤當作閃光頻率，時間間隔當作 0.2 s。' % (sf(v, 2), MSm),
    r'Actual distance $=2.0\times5=10$ cm $=0.10$ m, time interval $=\dfrac{1}{20}=0.05$ s, $v=\dfrac{0.10}{0.05}=%s%s$. B: scale not applied; C: not divided by the time (taken as 1 s); D: the scale factor 5 wrongly taken as the flash frequency, giving 0.2 s.' % (sf(v, 2), MSm)))

# MC23 中：運動感應器數據表
ts = [0, 0.2, 0.4, 0.6, 0.8]
xs = [0.50, 0.62, 0.74, 0.86, 0.98]
v = (xs[-1] - xs[0]) / (ts[-1] - ts[0])
Q.append(mc(2,
    r'一部運動感應器連接數據記錄器，記錄一輛小車與感應器的距離 $x$，結果如下表。小車沿直線離開感應器。小車的速率是多少？',
    r'A motion sensor connected to a data-logger records the distance $x$ of a trolley from the sensor. The results are shown in the table. The trolley moves in a straight line away from the sensor. What is the speed of the trolley?',
    u(sf(v, 2), MS), [u('0.12', MS), u(sf(xs[-1] / ts[-1], 2), MS), u(sf((xs[-1] - xs[0]) / 1.0, 2), MS)], 'C',
    r'每 0.2 s 移動 0.12 m，速率不變：$v=\dfrac{0.98-0.50}{0.8}=%s%s$。A：只計每 0.2 s 的位移；B：用 $\dfrac{0.98}{0.8}$，沒有減去起點的 0.50 m；D：時間誤當作 1.0 s。' % (sf(v, 2), MSm),
    r'The trolley moves 0.12 m in every 0.2 s at a steady speed: $v=\dfrac{0.98-0.50}{0.8}=%s%s$. A: displacement per 0.2 s only; B: $\dfrac{0.98}{0.8}$ used without subtracting the initial 0.50 m; D: time taken as 1.0 s.' % (sf(v, 2), MSm),
    **tabs([['$t$ / s'] + ['0' if t == 0 else '%.1f' % t for t in ts], ['$x$ / m'] + ['%.2f' % x for x in xs]],
           [['$t$ / s'] + ['0' if t == 0 else '%.1f' % t for t in ts], ['$x$ / m'] + ['%.2f' % x for x in xs]])))

# MC24 中：26 點 30.0 cm
n, L_ = 26, 0.300
v = L_ / ((n - 1) * 0.02)
Q.append(mc(2,
    r'一名學生用手拉動紙帶通過頻率為 50 Hz 的打點計時器。紙帶上由第一點至最後一點共有 26 點，相距 30.0 cm。紙帶的平均速率是多少？',
    r'A student pulls a ticker tape by hand through a ticker-tape timer of frequency 50 Hz. There are 26 dots from the first dot to the last dot on the tape, and they are 30.0 cm apart. What is the average speed of the tape?',
    u(sf(v, 2), MS), [u(sf(L_ / (26 * 0.02), 2), MS), u(sf(L_ / (24 * 0.02), 2), MS), u(sf(30.0 / 0.50, 2), MS)], 'D',
    r'26 點有 25 個間隔，$t=25\times0.02=0.50$ s，平均速率 $=\dfrac{0.300}{0.50}=%s%s$。A：用 26 個間隔；B：用 24 個間隔；C：用了 30.0 cm 但單位寫作 m s$^{-1}$。' % (sf(v, 2), MSm),
    r'26 dots have 25 intervals, $t=25\times0.02=0.50$ s, average speed $=\dfrac{0.300}{0.50}=%s%s$. A: 26 intervals used; B: 24 intervals used; C: 30.0 cm used but unit written as m s$^{-1}$.' % (sf(v, 2), MSm)))

# MC25 中：閃光頻率提高的判斷
Q.append(mc(2,
    r'以頻閃照片記錄一個以勻速率滾動的小球。若把閃光頻率提高，而小球的速率及拍攝時間不變，下列哪些描述正確？\\(1) 相鄰影像的距離較小。\\(2) 照片上的影像數目較多。\\(3) 由照片算出的小球速率較大。',
    r'A stroboscopic photograph is taken of a small ball rolling at a uniform speed. If the flash frequency is increased while the speed of the ball and the exposure time are unchanged, which of the following statements are correct?\\(1) The distance between adjacent images is smaller.\\(2) There are more images in the photograph.\\(3) The speed of the ball calculated from the photograph is larger.',
    st('12'), [st('1'), st('23'), st('123')], 'D',
    r'頻率提高，相鄰影像的時間間隔較短，所以 (1) 相鄰影像較近，(2) 同一段時間內影像較多。(3) 錯：小球的速率不變，計算時距離和時間間隔按比例變小，結果不變。',
    r"A higher frequency gives a shorter time between images, so (1) adjacent images are closer and (2) there are more images in the same time. (3) is wrong: the ball's speed is unchanged; distance and time interval both decrease in proportion, so the result is the same."))

# MC26 中：用錯頻率
Q.append(mc(2,
    r'一張頻閃照片以 10 Hz 的閃光頻率拍攝，但一名學生計算時誤以為閃光頻率是 20 Hz。他算出的速率與正確速率相比',
    r'A stroboscopic photograph was taken with a flash frequency of 10 Hz, but a student wrongly took the flash frequency to be 20 Hz in his calculation. Compared with the correct speed, the speed he calculated is',
    ('是正確值的 2 倍。', 'twice the correct value.'),
    [('是正確值的一半。', 'half the correct value.'), ('與正確值相同。', 'the same as the correct value.'), ('是正確值的 4 倍。', 'four times the correct value.')], 'C',
    r'他用的時間間隔為 $\dfrac{1}{20}=0.05$ s，正確應為 0.1 s。距離相同而時間只用了一半，$v=\dfrac{d}{t}$ 便是正確值的 2 倍。',
    r'He used a time interval of $\dfrac{1}{20}=0.05$ s instead of 0.1 s. With the same distance and half the time, $v=\dfrac{d}{t}$ is twice the correct value.'))

# ---------- 難 ----------
# MC27 難：判斷哪一端先打
gaps = [2.2, 1.9, 1.6, 1.3, 1.0, 0.7, 0.45]
xs = [0.4]
for d_ in gaps:
    xs.append(xs[-1] + d_)
Q.append(mc(3,
    r'一輛小車拉着紙帶通過一部固定的打點計時器，紙帶向右移動，得出下圖所示的紙帶。下列哪一項正確？',
    r'A trolley pulls a ticker tape through a fixed ticker-tape timer. The tape moves to the right and the tape shown below is obtained. Which of the following is correct?',
    ('最右的一點最先打出；小車的速率愈來愈大', 'The rightmost dot was printed first; the speed of the trolley keeps increasing.'),
    [('最左的一點最先打出；小車的速率愈來愈小', 'The leftmost dot was printed first; the speed of the trolley keeps decreasing.'),
     ('最左的一點最先打出；小車的速率愈來愈大', 'The leftmost dot was printed first; the speed of the trolley keeps increasing.'),
     ('最右的一點最先打出；小車的速率愈來愈小', 'The rightmost dot was printed first; the speed of the trolley keeps decreasing.')], 'B',
    r'打點計時器固定不動，紙帶向右移動，所以最先打出的點已被帶到最右邊。由右至左（即按打點的先後次序），點距由 0.45 cm 增至 2.2 cm，表示每 0.02 s 內移動的距離增加，速率愈來愈大。A：誤以為最左一點最先打出（由左至右點距變小，便誤判為減慢）；C：先後次序判斷錯誤；D：先後次序正確，但速率變化判斷錯誤。',
    r'The timer is fixed and the tape moves to the right, so the first dot printed has been carried furthest to the right. From right to left (i.e. in the order of printing), the spacing increases, so the distance moved in each 0.02 s increases and the speed keeps increasing. A: the leftmost dot wrongly taken as the first (the spacing then appears to decrease); C: wrong order of printing; D: correct order but the change in speed misjudged.',
    **figs(tape, xs, 0.9, move='r')))

# MC28 難：反推頻率
v, n, L_ = 0.50, 21, 0.200
t_ = L_ / v
f = (n - 1) / t_
Q.append(mc(3,
    r'一部打點計時器的頻率未知。一條紙帶以 0.50 %s 的勻速率被拉過計時器，紙帶上由第一點至最後一點共 21 點，相距 20.0 cm。計時器的頻率是多少？' % MS,
    r'The frequency of a ticker-tape timer is unknown. A ticker tape is pulled through the timer at a uniform speed of 0.50 %s. There are 21 dots from the first dot to the last dot on the tape and they are 20.0 cm apart. What is the frequency of the timer?' % MS,
    '%s Hz' % sf(f, 2), ['%s Hz' % sf(n / t_, 2), '2.5 Hz', '100 Hz'], 'D',
    r'所需時間 $t=\dfrac{0.200}{0.50}=0.40$ s；21 點有 20 個間隔，每間隔 $\dfrac{0.40}{20}=0.02$ s，$f=\dfrac{1}{0.02}=%s$ Hz。A：用 21 個間隔；B：$\dfrac{1}{0.40}$；C：每間隔誤當作 0.01 s。' % sf(f, 2),
    r'Time taken $t=\dfrac{0.200}{0.50}=0.40$ s; 21 dots have 20 intervals, each $\dfrac{0.40}{20}=0.02$ s, so $f=\dfrac{1}{0.02}=%s$ Hz. A: 21 intervals used; B: $\dfrac{1}{0.40}$; C: each interval taken as 0.01 s.' % sf(f, 2)))
Q[-1]['opts'] = ['%s Hz' % sf(n / t_, 2), '2.5 Hz', '100 Hz', '%s Hz' % sf(f, 2)]
CHECK[-1] = (Q[-1]['opts'], '%s Hz' % sf(f, 2), 'D')
Q[-1]['why_zh'] = Q[-1]['why_zh']

# MC29 難：雙片卡
a_, t1, t2 = 0.020, 0.020, 0.016
v1, v2 = a_ / t1, a_ / t2
pair = lambda x, y: ('%s %s 及 %s %s' % (x, MS, y, MS), '%s %s and %s %s' % (x, MS, y, MS))
Q.append(mc(3,
    r'如圖所示，小車上裝有一張雙片卡紙：兩片不透光部分各長 2.0 cm，中間相隔 5.0 cm 的空隙。小車通過光閘時，數據記錄器記錄到光束先後被遮擋兩次，時間分別為 0.020 s 和 0.016 s。小車在第一片和第二片卡紙通過光閘時的速率分別約是多少？',
    r'As shown in the figure, a double-flag card is mounted on a trolley: two opaque flags, each 2.0 cm long, are separated by a gap of 5.0 cm. As the trolley passes a light gate, a data-logger records that the beam is blocked twice, for 0.020 s and 0.016 s respectively. What are the approximate speeds of the trolley when the first flag and the second flag pass the light gate?',
    pair(sf(v1, 2), sf(v2, 3)), [pair(sf(0.07 / t1, 2), sf(0.07 / t2, 3)), pair(sf(v2, 3), sf(v1, 2)), pair(sf(v1 / 10, 2), sf(v2 / 10, 3))], 'A',
    r'每片卡紙長 0.020 m：$v_1=\dfrac{0.020}{0.020}=%s%s$，$v_2=\dfrac{0.020}{0.016}=%s%s$。B：誤用了 7.0 cm；C：把兩個速率倒轉（第一片先通過，遮擋時間 0.020 s）；D：2.0 cm 換算成 0.0020 m。' % (sf(v1, 2), MSm, sf(v2, 3), MSm),
    r'Each flag is 0.020 m long: $v_1=\dfrac{0.020}{0.020}=%s%s$, $v_2=\dfrac{0.020}{0.016}=%s%s$. B: 7.0 cm used; C: the two speeds swapped (the first flag passes first and blocks for 0.020 s); D: 2.0 cm converted to 0.0020 m.' % (sf(v1, 2), MSm, sf(v2, 3), MSm),
    **figs(gatefig, flag=('2.0 cm', '5.0 cm'))))
Q[-1]['fig_zh'] = Q[-1]['fig_zh']

# MC30 難：點數
v, dist = 0.80, 1.20
nint = dist / (v * 0.02)
assert abs(nint - 75) < 1e-9
Q.append(mc(3,
    r'一輛小車以 0.80 %s 的勻速率拉着紙帶通過頻率為 50 Hz 的打點計時器，小車在這段時間內移動了 1.20 m。由第一點至最後一點，紙帶上共有多少點？' % MS,
    r'A trolley moving at a uniform speed of 0.80 %s pulls a ticker tape through a ticker-tape timer of frequency 50 Hz. The trolley moves 1.20 m during this time. How many dots are there on the tape from the first dot to the last dot?' % MS,
    '76', ['75', '38', '151'], 'C',
    r'所需時間 $=\dfrac{1.20}{0.80}=1.5$ s，間隔數目 $=\dfrac{1.5}{0.02}=75$；點的數目比間隔多 1，共 76 點。A：把間隔數目當作點數；B：用了 0.04 s；D：誤以為每 0.01 s 打一點。',
    r'Time taken $=\dfrac{1.20}{0.80}=1.5$ s, number of intervals $=\dfrac{1.5}{0.02}=75$; the number of dots is one more than the number of intervals: 76. A: number of intervals taken as number of dots; B: 0.04 s used; D: one dot every 0.01 s assumed.'))
Q[-1]['opts'] = ['75', '38', '76', '151']
CHECK[-1] = (Q[-1]['opts'], '76', 'C')

# MC31 難：由光閘速率及頻閃照片求頻率
xs = [6, 14, 22, 30, 38, 46]
v = 1.2
f = v / 0.08
Q.append(mc(3,
    r'一個小球以勻速率在水平桌面上滾動，用光閘量得它的速率為 1.2 %s。下圖是小球的頻閃照片，直尺以 cm 為單位。閃光頻率是多少？' % MS,
    r'A small ball rolls at a uniform speed on a horizontal table. Its speed measured with a light gate is 1.2 %s. The figure is a stroboscopic photograph of the ball; the rule is marked in cm. What is the flash frequency?' % MS,
    '%s Hz' % sf(f, 2), ['0.067 Hz', '9.6 Hz', '1.5 Hz'], 'B',
    r'相鄰影像相隔 8.0 cm $=0.080$ m；時間間隔 $=\dfrac{0.080}{1.2}=0.0667$ s，頻率 $=\dfrac{1}{0.0667}=%s$ Hz。A：把時間間隔當作頻率；C：$1.2\times8$；D：用 8 cm 當作 0.8 m。' % sf(f, 2),
    r'Adjacent images are 8.0 cm $=0.080$ m apart; time interval $=\dfrac{0.080}{1.2}=0.0667$ s, frequency $=\dfrac{1}{0.0667}=%s$ Hz. A: time interval taken as frequency; C: $1.2\times8$; D: 8 cm taken as 0.8 m.' % sf(f, 2),
    **figs(strobe, xs, 0, 50, 0.2, minor=1, step=10)))

# MC32 難：先勻速後減速（讀直尺）
xs = [0.5, 2.5, 4.5, 6.5, 8.5, 10.1, 11.3, 12.1, 12.5]
v = 0.020 / 0.02
pr = lambda a, b: (a, b)
Q.append(mc(3,
    TT + r'。下圖顯示一輛小車拉動的紙帶及直尺，P 是最先打出的點。下列哪一項最能描述小車的運動？',
    TE + r'. The figure shows a ticker tape pulled by a trolley, with a rule below it. P is the first dot printed. Which of the following best describes the motion of the trolley?',
    ('先以 %s %s 勻速運動，然後減慢' % (sf(v, 2), MS), 'It first moves uniformly at %s %s and then slows down.' % (sf(v, 2), MS)),
    [('先以 %s %s 勻速運動，然後加快' % (sf(v, 2), MS), 'It first moves uniformly at %s %s and then speeds up.' % (sf(v, 2), MS)),
     ('先以 0.10 %s 勻速運動，然後減慢' % MS, 'It first moves uniformly at 0.10 %s and then slows down.' % MS),
     ('先以 2.0 %s 勻速運動，然後減慢' % MS, 'It first moves uniformly at 2.0 %s and then slows down.' % MS)], 'D',
    r'由 P 開始，首 4 個間隔每個都是 2.0 cm，即勻速：$v=\dfrac{0.020}{0.02}=%s%s$。之後間距為 1.6、1.2、0.8、0.4 cm，逐漸變小，小車減慢。A：誤判間距變化；B：把 2.0 cm 當作 0.0020 m；C：把每間隔當作 0.01 s。' % (sf(v, 2), MSm),
    r'From P, each of the first 4 intervals is 2.0 cm, i.e. uniform motion: $v=\dfrac{0.020}{0.02}=%s%s$. The later spacings are 1.6, 1.2, 0.8 and 0.4 cm, decreasing, so the trolley slows down. A: change in spacing misjudged; B: 2.0 cm taken as 0.0020 m; C: each interval taken as 0.01 s.' % (sf(v, 2), MSm),
    **figs(tape, xs, 0.8, labels={0: 'P'}, rul=(0, 13))))
Q[-1]['opts_zh'] = Q[-1]['opts_zh'][:]

# MC33 難：紙帶圖總平均
hs = [3.0, 3.0, 3.0, 2.4, 1.8, 1.2]
v = sum(hs) / 100 / (len(hs) * 0.1)
Q.append(mc(3,
    TT + r'。一條紙帶每 5 個點間隔剪成一段，按次序並排貼在下圖中。小車在這 6 段紙帶期間的平均速率是多少？',
    TE + r'. A ticker tape is cut into strips of 5 dot intervals each, and the strips are stuck side by side in order as shown. What is the average speed of the trolley during these 6 strips?',
    u(sf(v, 2), MS), [u(sf(v * 2, 2), MS), u(sf(sum(hs) / 100 / 0.5, 2), MS), u(sf((3.0 + 1.2) / 2 / 100 / 0.1, 2), MS)], 'A',
    r'總長 $=3.0\times3+2.4+1.8+1.2=14.4$ cm；總時間 $=6\times0.10=0.60$ s。平均速率 $=\dfrac{0.144}{0.60}=%s%s$。B：每段當作 0.05 s；C：只計 5 段的時間；D：把最大和最小的速率直接平均。' % (sf(v, 2), MSm),
    r'Total length $=3.0\times3+2.4+1.8+1.2=14.4$ cm; total time $=6\times0.10=0.60$ s. Average speed $=\dfrac{0.144}{0.60}=%s%s$. B: each strip taken as 0.05 s; C: time of 5 strips only; D: simple mean of the largest and smallest speeds.' % (sf(v, 2), MSm),
    **figs(tapechart, hs, 0.55)))

# =====================================================================
# MC：速率與速度（speed）
# =====================================================================
T = 'speed'
# SP1 易：速率計
Q.append(mc(1,
    r'汽車儀錶板上的速率計顯示的是汽車的',
    r'The speedometer on the dashboard of a car shows the',
    ('瞬時速率。', 'instantaneous speed of the car.'),
    [('平均速率。', 'average speed of the car.'), ('瞬時速度。', 'instantaneous velocity of the car.'), ('平均速度。', 'average velocity of the car.')], 'B',
    r'速率計顯示汽車在該一刻的速率大小，沒有顯示方向，所以是瞬時速率。速度是向量，需要方向。',
    r'The speedometer shows how fast the car is moving at that instant, without direction, so it is the instantaneous speed. Velocity is a vector and needs a direction.'))

# SP2 易：颱風 18 km/h
v = 18 / 3.6
Q.append(mc(1,
    r'一個颱風以 18 %s 的速率移動。這速率相等於' % KH,
    r'A typhoon moves at a speed of 18 %s. This speed is equal to' % KH,
    u(sf(v, 2), MS), [u('65', MS), u('0.30', MS), u('300', MS)], 'D',
    r'$18\text{ km h}^{-1}=\dfrac{18\,000\text{ m}}{3600\text{ s}}=%s%s$。A：誤乘 3.6；B：除以 60；C：把每分鐘的距離（300 m）當作速率。' % (sf(v, 2), MSm),
    r'$18\text{ km h}^{-1}=\dfrac{18\,000\text{ m}}{3600\text{ s}}=%s%s$. A: multiplied by 3.6; B: divided by 60; C: the distance per minute (300 m) taken as the speed.' % (sf(v, 2), MSm)))

# SP3 易：迴旋處
Q.append(mc(1,
    r'一輛汽車駛經一個迴旋處，期間速率計的讀數一直保持 30 %s。在這段時間內，汽車的' % KH,
    r"A car goes round a roundabout and the reading of its speedometer stays at 30 %s all the time. During this time, the car's" % KH,
    ('速率不變，但速度改變。', 'speed is constant but its velocity changes.'),
    [('速率和速度都不變。', 'speed and velocity are both constant.'), ('速率改變，但速度不變。', 'speed changes but its velocity is constant.'), ('速率和速度都改變。', 'speed and velocity both change.')], 'A',
    r'速率計讀數不變，即速率不變；但汽車沿彎路行駛，運動方向不斷改變。速度是向量，方向改變即速度改變。',
    r'The speedometer reading is constant, so the speed is constant. But the car moves along a curve and its direction keeps changing. Velocity is a vector, so a change in direction means the velocity changes.'))

# SP4 易：龍舟
d, t = 500, 2 * 60 + 5
v = d / t
Q.append(mc(1,
    r'在一場龍舟比賽中，一艘龍舟用 2 分 5 秒完成 500 m 的直線賽道。龍舟的平均速率是多少？',
    r'In a dragon boat race, a dragon boat finishes a 500 m straight course in 2 min 5 s. What is the average speed of the dragon boat?',
    u(sf(v, 2), MS), [u(sf(500 / 205, 2), MS), u(sf(500 / 120, 2), MS), u(sf(500 / 2.05, 3), MS)], 'C',
    r'時間 $=2\times60+5=125$ s，平均速率 $=\dfrac{500}{125}=%s%s$。A：把 2 分 5 秒當作 205 s；B：漏了 5 s；D：把 2 分 5 秒當作 2.05 s。' % (sf(v, 2), MSm),
    r'Time $=2\times60+5=125$ s, average speed $=\dfrac{500}{125}=%s%s$. A: 2 min 5 s taken as 205 s; B: the 5 s omitted; D: 2 min 5 s taken as 2.05 s.' % (sf(v, 2), MSm)))

# SP5 易：判斷題
Q.append(mc(1,
    r'一隻小狗由 P 點出發，在公園內跑了一段時間後回到 P 點。下列哪些描述正確？\\(1) 小狗在這段時間內的平均速度為零。\\(2) 小狗在這段時間內的平均速率為零。\\(3) 小狗的平均速率不小於其平均速度的大小。',
    r'A puppy starts from point P, runs around a park for some time and returns to P. Which of the following statements are correct?\\(1) The average velocity of the puppy during this time is zero.\\(2) The average speed of the puppy during this time is zero.\\(3) The average speed of the puppy is not less than the magnitude of its average velocity.',
    st('13'), [st('1'), st('12'), st('123')], 'B',
    r'(1) 對：回到起點，位移為零，平均速度為零。(2) 錯：小狗走過的距離不為零，平均速率不為零。(3) 對：距離總是大於或等於位移的大小。',
    r'(1) Correct: back at the starting point, displacement is zero, so average velocity is zero. (2) Wrong: the distance travelled is not zero, so the average speed is not zero. (3) Correct: distance is always greater than or equal to the magnitude of displacement.'))
Q[-1]['opts_zh'], Q[-1]['opts_en'] = [st('1')[0], st('13')[0], st('12')[0], st('123')[0]], [st('1')[1], st('13')[1], st('12')[1], st('123')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('13')[0], 'B')
CHECK[-1] = (Q[-1]['opts_en'], st('13')[1], 'B')

# ---------- 中 ----------
# SP6 中：激光測速槍
d1, d2, dt = 120.0, 106.0, 0.50
v = (d1 - d2) / dt
Q.append(mc(2,
    r'警員用激光測速槍量度一輛迎面駛來的汽車。測速槍先後兩次量得汽車與測速槍的距離為 120.0 m 和 106.0 m，兩次量度相隔 0.50 s。汽車的速率約是多少？',
    r'A police officer uses a laser speed gun to measure a car approaching him. The gun measures the distance between the car and the gun twice: 120.0 m and then 106.0 m, with the two measurements 0.50 s apart. What is the approximate speed of the car?',
    u(sf(v * 3.6, 3), KH), [u(sf(v, 3), KH), u(sf(v / 3.6, 3), KH), u(sf(v / 2 * 3.6, 3), KH)], 'A',
    r'$v=\dfrac{120.0-106.0}{0.50}=%s%s=%s\times3.6=%s%s$。B：忘記換算單位；C：除以 3.6；D：時間當作 1.0 s。' % (g(v), MSm, g(v), sf(v * 3.6, 3), KHm),
    r'$v=\dfrac{120.0-106.0}{0.50}=%s%s=%s\times3.6=%s%s$. B: units not converted; C: divided by 3.6; D: time taken as 1.0 s.' % (g(v), MSm, g(v), sf(v * 3.6, 3), KHm)))

# SP7 中：GPS 位置表（東為正）
ts = [0, 60, 150, 200]
xs = [0, 420, 870, 720]
dist = 870 + (870 - 720)
vs = dist / 200
vv = 720 / 200
Q.append(mc(2,
    r'一名單車手沿一條東西走向的直路踏單車，手機應用程式記錄了他在不同時間的位置（以起點為參考點，向東為正），如下表所示。他在 870 m 處掉頭。由 $t=0$ 至 $t=200$ s，單車手的平均速率是多少？',
    r'A cyclist rides along a straight east-west road. A mobile app records his position at different times (relative to the starting point, east positive), as shown in the table. He turns back at 870 m. What is the average speed of the cyclist from $t=0$ to $t=200$ s?',
    u(sf(vs, 2), MS), [u(sf(vv, 2), MS), u(sf(870 / 200, 2), MS), u(sf((870 + 720) / 200, 2), MS)], 'D',
    r'距離 $=870+(870-720)=%d$ m，平均速率 $=\dfrac{%d}{200}=%s%s$。A：用了位移 720 m（是平均速度的大小）；B：只計到 870 m；C：把兩個位置讀數直接相加。' % (dist, dist, sf(vs, 2), MSm),
    r'Distance $=870+(870-720)=%d$ m, average speed $=\dfrac{%d}{200}=%s%s$. A: displacement 720 m used (magnitude of average velocity); B: only up to 870 m counted; C: the two position readings added directly.' % (dist, dist, sf(vs, 2), MSm),
    **tabs([['時間 $t$ / s'] + [str(t) for t in ts], ['位置 / m'] + [str(x) for x in xs]],
           [['time $t$ / s'] + [str(t) for t in ts], ['position / m'] + [str(x) for x in xs]])))

# SP8 中：400 m 分段
cum = [11.8, 23.0, 34.6, 47.1]
seg = [cum[0]] + [cum[i] - cum[i - 1] for i in range(1, 4)]
vmax = 100 / min(seg)
Q.append(mc(2,
    r'下表顯示一名跑手在 400 m 賽跑中到達各個距離時秒錶的讀數。在四段 100 m 中，跑手的最大平均速率是多少？',
    r'The table shows the stopwatch readings when a runner reaches different distances in a 400 m race. Among the four 100 m sections, what is the greatest average speed of the runner?',
    u(sf(vmax, 3), MS), [u(sf(100 / cum[0], 3), MS), u(sf(200 / cum[1], 3), MS), u(sf(400 / cum[3], 3), MS)], 'C',
    r'各段時間：%s s、%s s、%s s、%s s。第二段最短（%s s），平均速率 $=\dfrac{100}{%s}=%s%s$。A：第一段；B：首 200 m 的平均速率；D：全程平均速率。' % (tuple(dp(x, 1) for x in seg) + (dp(seg[1], 1), dp(seg[1], 1), sf(vmax, 3), MSm)),
    r'Section times: %s s, %s s, %s s, %s s. The second section is the shortest (%s s), average speed $=\dfrac{100}{%s}=%s%s$. A: first section; B: average speed of the first 200 m; D: average speed of the whole race.' % (tuple(dp(x, 1) for x in seg) + (dp(seg[1], 1), dp(seg[1], 1), sf(vmax, 3), MSm)),
    **tabs([['距離 / m', '100', '200', '300', '400'], ['秒錶讀數 / s'] + ['%.1f' % c for c in cum]],
           [['distance / m', '100', '200', '300', '400'], ['stopwatch reading / s'] + ['%.1f' % c for c in cum]])))
assert min(seg) == seg[1]

# SP9 中：影片逐格
fps, d = 30, 0.48
v = d / (6 / fps)
Q.append(mc(2,
    r'一段影片以每秒 30 格拍攝一個在地上滾動的球。由第 10 格至第 16 格，球移動了 48 cm。球在這段時間內的平均速率是多少？',
    r'A video of a ball rolling on the ground is taken at 30 frames per second. From frame 10 to frame 16, the ball moves 48 cm. What is the average speed of the ball during this time?',
    u(sf(v, 2), MS), [u(sf(d / (7 / fps), 2), MS), u(sf(d / (5 / fps), 2), MS), u(sf(d / 6, 2), MS)], 'B',
    r'第 10 格至第 16 格有 6 個格距，$t=\dfrac{6}{30}=0.20$ s，$v=\dfrac{0.48}{0.20}=%s%s$。A：用 7 個格距；C：用 5 個格距；D：除以格數 6。' % (sf(v, 2), MSm),
    r'From frame 10 to frame 16 there are 6 frame intervals, $t=\dfrac{6}{30}=0.20$ s, $v=\dfrac{0.48}{0.20}=%s%s$. A: 7 intervals used; C: 5 intervals used; D: divided by 6 frames.' % (sf(v, 2), MSm)))

# SP10 中：平均速度正負
x0, x1, t = 2.0, -1.0, 4.0
v = (x1 - x0) / t
Q.append(mc(2,
    r'一輛玩具車在一條直軌道上運動，向右為正方向。在 $t=0$ 時，它在參考點 O 右方 2.0 m 處；在 $t=4.0$ s 時，它在 O 左方 1.0 m 處。玩具車在這 4.0 s 內的平均速度是多少？',
    r'A toy car moves along a straight track, with rightwards taken as positive. At $t=0$ it is 2.0 m to the right of a reference point O; at $t=4.0$ s it is 1.0 m to the left of O. What is the average velocity of the toy car during these 4.0 s?',
    u('$%s$' % g(v), MS), [u('$+%s$' % g(-v), MS), u('$-0.25$', MS), u('$+0.25$', MS)], 'D',
    r'位移 $=(-1.0)-(+2.0)=-3.0$ m，平均速度 $=\dfrac{-3.0}{4.0}=%s%s$（向左）。A：漏了方向；B、C：把兩個位置的大小相減（$2.0-1.0$）。' % (g(v), MSm),
    r'Displacement $=(-1.0)-(+2.0)=-3.0$ m, average velocity $=\dfrac{-3.0}{4.0}=%s%s$ (to the left). A: sign wrong; B, C: magnitudes of the positions subtracted ($2.0-1.0$).' % (g(v), MSm)))
Q[-1]['opts'] = [u('$+%s$' % g(-v), MS), u('$-0.25$', MS), u('$+0.25$', MS), u('$%s$' % g(v), MS)]
CHECK[-1] = (Q[-1]['opts'], u('$%s$' % g(v), MS), 'D')

# SP11 中：行車記錄儀
gap, n, t = 10, 7, 2.4
v = gap * (n - 1) / t
Q.append(mc(2,
    r'一條直路上每隔 10 m 畫有一條白線。一輛汽車的行車記錄儀顯示，汽車車頭由第 1 條白線行至第 7 條白線，用了 2.4 s。汽車的平均速率是多少？',
    r'White lines are painted every 10 m along a straight road. The dashboard camera of a car shows that the front of the car takes 2.4 s to go from the 1st white line to the 7th white line. What is the average speed of the car?',
    u(sf(v * 3.6, 2), KH), [u(sf(70 / t * 3.6, 3), KH), u(sf(v, 2), KH), u(sf(v / 3.6, 2), KH)], 'A',
    r'第 1 至第 7 條白線之間有 6 個間距，距離 $=60$ m。$v=\dfrac{60}{2.4}=%s%s=%s%s$。B：用了 70 m；C：沒有換算單位；D：除以 3.6。' % (g(v), MSm, sf(v * 3.6, 2), KHm),
    r'There are 6 gaps from the 1st to the 7th line, distance $=60$ m. $v=\dfrac{60}{2.4}=%s%s=%s%s$. B: 70 m used; C: units not converted; D: divided by 3.6.' % (g(v), MSm, sf(v * 3.6, 2), KHm)))

# SP12 中：瞬時/平均判斷
Q.append(mc(2,
    r'下列有關速率和速度的描述，哪些正確？\\(1) 若一物體的瞬時速率一直是 3 %s，它的平均速率也是 3 %s。\\(2) 一物體的平均速度為零，表示它在這段時間內從未移動。\\(3) 兩物體的平均速率相同，它們的平均速度不一定相同。' % (MS, MS),
    r'Which of the following statements about speed and velocity are correct?\\(1) If the instantaneous speed of an object is always 3 %s, its average speed is also 3 %s.\\(2) If the average velocity of an object is zero, it has never moved during that time.\\(3) If two objects have the same average speed, their average velocities are not necessarily the same.' % (MS, MS),
    st('13'), [st('1'), st('12'), st('23')], 'C',
    r'(1) 對：速率一直不變，平均速率等於該值。(2) 錯：物體可以移動後回到起點，位移為零。(3) 對：速度有方向，兩物體可以向不同方向移動。',
    r'(1) Correct: the speed is constant, so the average speed equals it. (2) Wrong: the object may move and return to its starting point, giving zero displacement. (3) Correct: velocity has direction; the objects may move in different directions.'))

# SP13 中：壓力感應帶
d, vlim = 2.0, 70
tmin = d / (vlim / 3.6)
Q.append(mc(2,
    r'路面上兩條壓力感應帶相距 2.0 m，系統量度汽車前輪先後壓過兩條感應帶所需的時間，以計算車速。該路段的車速限制為 70 %s。若汽車沒有超速，所量得的時間最少是多少？' % KH,
    r'Two pressure strips on a road are 2.0 m apart. A system measures the time for the front wheels of a car to pass over the two strips in order to calculate its speed. The speed limit on the road is 70 %s. What is the minimum time measured if the car is not speeding?' % KH,
    '%s s' % sf(tmin, 3), ['%s s' % sf(d / vlim, 3), '%s s' % sf(vlim / 3.6 / d, 3), '%s s' % sf(tmin * 3.6, 3)], 'C',
    r'$70\text{ km h}^{-1}=\dfrac{70}{3.6}=%s%s$。$t=\dfrac{2.0}{%s}=%s$ s；車速愈高，時間愈短，所以這是最短時間。A：沒有換算單位；B：把速率除以距離；D：多乘了 3.6。' % (sf(vlim / 3.6, 3), MSm, sf(vlim / 3.6, 3), sf(tmin, 3)),
    r'$70\text{ km h}^{-1}=\dfrac{70}{3.6}=%s%s$. $t=\dfrac{2.0}{%s}=%s$ s; a higher speed gives a shorter time, so this is the minimum time. A: units not converted; B: speed divided by distance; D: extra factor of 3.6.' % (sf(vlim / 3.6, 3), MSm, sf(vlim / 3.6, 3), sf(tmin, 3))))
Q[-1]['opts'] = ['%s s' % sf(d / vlim, 3), '%s s' % sf(vlim / 3.6 / d, 3), '%s s' % sf(tmin, 3), '%s s' % sf(tmin * 3.6, 3)]
CHECK[-1] = (Q[-1]['opts'], '%s s' % sf(tmin, 3), 'C')

# SP14 中：哪個最快
cands = [('16 %s' % MS, 16), ('54 %s' % KH, 54 / 3.6), ('1.0 km min$^{-1}$', 1000 / 60), ('950 m min$^{-1}$', 950 / 60)]
best = max(cands, key=lambda c: c[1])
assert best[0].startswith('1.0')
Q.append(mc(2,
    r'下列哪一個速率最大？',
    r'Which of the following speeds is the greatest?',
    '1.0 km min$^{-1}$', ['16 %s' % MS, '54 %s' % KH, '950 m min$^{-1}$'], 'B',
    r'全部換算成 m s$^{-1}$：16；$\dfrac{54}{3.6}=15$；$\dfrac{1000}{60}=%s$；$\dfrac{950}{60}=%s$。所以 1.0 km min$^{-1}$ 最大。' % (sf(1000 / 60, 3), sf(950 / 60, 3)),
    r'Convert all to m s$^{-1}$: 16; $\dfrac{54}{3.6}=15$; $\dfrac{1000}{60}=%s$; $\dfrac{950}{60}=%s$. So 1.0 km min$^{-1}$ is the greatest.' % (sf(1000 / 60, 3), sf(950 / 60, 3))))

# ---------- 難 ----------
# SP15 難：運動感應器步行
a1, t1, t2, a3, t3 = 3.0, 4.0, 2.0, 1.8, 3.0
tt = t1 + t2 + t3
vs = (a1 + a3) / tt
vv = (a1 - a3) / tt
pairv = lambda x, y: ('%s %s，%s %s（遠離感應器）' % (x, MS, y, MS), '%s %s, %s %s (away from the sensor)' % (x, MS, y, MS))
Q.append(mc(3,
    r'一名學生站在運動感應器前方，沿直線先用 4.0 s 遠離感應器走了 3.0 m，停下 2.0 s，再用 3.0 s 朝感應器走回 1.8 m。在這段時間內，學生的平均速率和平均速度分別是多少？',
    r'A student stands in front of a motion sensor. Moving in a straight line, he first walks 3.0 m away from the sensor in 4.0 s, stops for 2.0 s, and then walks 1.8 m back towards the sensor in 3.0 s. What are his average speed and average velocity during this time?',
    pairv(sf(vs, 2), sf(vv, 2)), [pairv(sf((a1 + a3) / 7, 2), sf((a1 - a3) / 7, 2)), pairv(sf(vv, 2), sf(vs, 2)), pairv(sf(vs, 2), sf((a1 + a3) / tt, 2))], 'C',
    r'總時間 $=4.0+2.0+3.0=9.0$ s（停下的時間也要計算）。距離 $=3.0+1.8=4.8$ m，平均速率 $=\dfrac{4.8}{9.0}=%s%s$；位移 $=3.0-1.8=1.2$ m（遠離感應器），平均速度 $=\dfrac{1.2}{9.0}=%s%s$。A：漏了停下的 2.0 s；B：兩者倒轉；D：把距離當作位移。' % (sf(vs, 2), MSm, sf(vv, 2), MSm),
    r'Total time $=4.0+2.0+3.0=9.0$ s (the stopping time must be included). Distance $=3.0+1.8=4.8$ m, average speed $=\dfrac{4.8}{9.0}=%s%s$; displacement $=3.0-1.8=1.2$ m away from the sensor, average velocity $=\dfrac{1.2}{9.0}=%s%s$. A: the 2.0 s stop omitted; B: swapped; D: distance used as displacement.' % (sf(vs, 2), MSm, sf(vv, 2), MSm)))

# SP16 難：斜面上落
up, tu, dn, td = 1.5, 1.0, 2.5, 1.5
tt = tu + td
vs = (up + dn) / tt
vv = (dn - up) / tt
pr2 = lambda x, y, dz, de: ('%s %s；%s %s，沿斜面%s' % (x, MS, y, MS, dz), '%s %s; %s %s %s the slope' % (x, MS, y, MS, de))
Q.append(mc(3,
    r'一個小球由斜面上的 O 點被推上斜面，用 1.0 s 沿斜面向上滾了 1.5 m 後停下，再用 1.5 s 向下滾了 2.5 m。在這 2.5 s 內，小球的平均速率和平均速度分別是多少？',
    r'A small ball is pushed up a slope from point O. It rolls 1.5 m up the slope in 1.0 s and stops, then rolls 2.5 m down the slope in 1.5 s. What are its average speed and average velocity during these 2.5 s?',
    pr2(sf(vs, 2), sf(vv, 2), '向下', 'down'), [pr2(sf(vs, 2), sf(vv, 2), '向上', 'up'), pr2(sf(vv, 2), sf(vs, 2), '向下', 'down'), pr2(sf(vs, 2), sf(vs, 2), '向下', 'down')], 'A',
    r'距離 $=1.5+2.5=4.0$ m，平均速率 $=\dfrac{4.0}{2.5}=%s%s$。小球最後在 O 點下方 $2.5-1.5=1.0$ m，位移 1.0 m 沿斜面向下，平均速度 $=\dfrac{1.0}{2.5}=%s%s$，沿斜面向下。B：方向錯；C：兩者倒轉；D：把距離當作位移。' % (sf(vs, 2), MSm, sf(vv, 2), MSm),
    r'Distance $=1.5+2.5=4.0$ m, average speed $=\dfrac{4.0}{2.5}=%s%s$. The ball ends $2.5-1.5=1.0$ m below O, so the displacement is 1.0 m down the slope and the average velocity $=\dfrac{1.0}{2.5}=%s%s$ down the slope. B: wrong direction; C: swapped; D: distance used as displacement.' % (sf(vs, 2), MSm, sf(vv, 2), MSm)))
Q[-1]['opts_en'] = [o.replace('; ', ', ').replace('down the slope', 'down the slope') for o in Q[-1]['opts_en']]
CHECK[-1] = (Q[-1]['opts_en'], Q[-1]['opts_en'][0], 'A')

# SP17 難：慢鏡
fr, fp, d, tp = 240, 30, 0.60, 2.0
treal = tp * fp / fr
v = d / treal
Q.append(mc(3,
    r'一部手機以每秒 240 格拍攝慢鏡影片，播放時以每秒 30 格播放。在播放的影片中，一個球在 2.0 s 內移動了 0.60 m。球的實際平均速率是多少？',
    r'A mobile phone records a slow-motion video at 240 frames per second, and the video is played back at 30 frames per second. In the played-back video, a ball moves 0.60 m in 2.0 s. What is the actual average speed of the ball?',
    u(sf(v, 2), MS), [u(sf(d / tp, 2), MS), u(sf(d / tp / 8, 2), MS), u(sf(v * 2, 2), MS)], 'D',
    r'播放 2.0 s 共 $2.0\times30=60$ 格；這 60 格的實際拍攝時間 $=\dfrac{60}{240}=0.25$ s。$v=\dfrac{0.60}{0.25}=%s%s$。A：直接用播放時間；B：除了 8 而非乘 8；C：計算時間時多除了 2。' % (sf(v, 2), MSm),
    r'2.0 s of playback contains $2.0\times30=60$ frames, which were recorded in $\dfrac{60}{240}=0.25$ s. $v=\dfrac{0.60}{0.25}=%s%s$. A: playback time used directly; B: divided by 8 instead of multiplied; C: time wrongly halved.' % (sf(v, 2), MSm)))
Q[-1]['opts'] = [u(sf(d / tp, 2), MS), u(sf(d / tp / 8, 3), MS), u(sf(v * 2, 2), MS), u(sf(v, 2), MS)]
CHECK[-1] = (Q[-1]['opts'], u(sf(v, 2), MS), 'D')

# =====================================================================
# SQ：量度速度的方法（timer）
# =====================================================================
T = 'timer'
# SQ1 易：紙帶＋直尺
xs = [1.0 + 1.5 * i for i in range(7)]
dPQ = xs[6] - xs[0]
v = dPQ / 100 / 0.12
Q.append(sq(1,
    r'一輛小車在水平跑道上拉着紙帶通過頻率為 50 Hz 的打點計時器。下圖顯示紙帶的一段及放在紙帶下的直尺，P 是這一段中最先打出的點。',
    r'A trolley on a horizontal runway pulls a ticker tape through a ticker-tape timer of frequency 50 Hz. The figure shows a section of the tape with a rule placed below it. P is the first dot printed in this section.',
    [P(1, 1, r'相鄰兩點之間的時間間隔是多少？', r'What is the time interval between two adjacent dots?',
       r'$\dfrac{1}{50}=0.02$ s', r'$\dfrac{1}{50}=0.02$ s', '1A'),
     P(1, 1, r'由直尺讀出 P 和 Q 之間的距離。', r'Read the distance between P and Q from the rule.',
       r'PQ $=%s-%s=%s$ cm' % (g(xs[6]), g(xs[0]), g(dPQ)), r'PQ $=%s-%s=%s$ cm' % (g(xs[6]), g(xs[0]), g(dPQ)), '1A'),
     P(2, 3, r'求小車由打出 P 至打出 Q 期間的平均速率。', r'Find the average speed of the trolley from the printing of P to the printing of Q.',
       r'P 至 Q 有 6 個間隔：$t=6\times0.02=0.12$ s（1M）；$v=\dfrac{%s}{0.12}=%s%s$（1A）' % (g(dPQ / 100), sf(v, 2), MSm),
       r'6 intervals from P to Q: $t=6\times0.02=0.12$ s (1M); $v=\dfrac{%s}{0.12}=%s%s$ (1A)' % (g(dPQ / 100), sf(v, 2), MSm), '1M+1A'),
     P(1, 2, r'描述小車在這段時間內的運動，並加以解釋。', r'Describe the motion of the trolley during this time. Explain your answer.',
       r'以勻速率運動，因為相鄰兩點的間距都相等（每 0.02 s 移動的距離相同）。', r'It moves at a uniform speed because the spacings between adjacent dots are all equal (same distance in every 0.02 s).', '1')],
    **figs(tape, xs, 1.0, labels={0: 'P', 6: 'Q'}, rul=(0, 11))))

# SQ2 易：光閘 8.0 cm
l_, t_ = 0.080, 0.16
v = l_ / t_
Q.append(sq(1,
    r'下圖中，一輛裝有卡紙的小車在跑道上通過光閘。卡紙的長度為 8.0 cm，計時器顯示卡紙遮擋光束的時間為 0.16 s。',
    r'In the figure, a trolley carrying a card runs along a runway through a light gate. The length of the card is 8.0 cm and the timer shows that the card blocks the light beam for 0.16 s.',
    [P(2, 2, r'求小車通過光閘時的速率。', r'Find the speed of the trolley as it passes through the light gate.',
       r'$v=\dfrac{0.080}{0.16}$（1M）$=%s%s$（1A）' % (sf(v, 2), MSm), r'$v=\dfrac{0.080}{0.16}$ (1M) $=%s%s$ (1A)' % (sf(v, 2), MSm), '1M+1A'),
     P(2, 3, r'小車在通過光閘時正在加快。解釋為何 (a) 的答案只是一個近似值，並提出一個方法，使結果更接近小車剛到達光閘中央時的瞬時速率。',
       r'The trolley is speeding up as it passes through the light gate. Explain why the answer to (a) is only an approximate value, and suggest a way to make the result closer to the instantaneous speed of the trolley at the light gate.',
       r'(a) 求得的是卡紙通過光閘期間的平均速率，期間速率在改變（1）。改用較窄的卡紙，令遮擋時間較短（1）。',
       r'(a) gives the average speed while the card passes the gate, and the speed changes during this time (1). Use a narrower card so that the time blocked is shorter (1).', '1+1')],
    **figs(gatefig, card='8.0 cm', disp='0.16 s')))

# SQ3 易：頻閃 5 Hz
xs = [8, 26, 44, 62, 80]
dd = (xs[-1] - xs[0]) / 100
v = dd / 0.8
Q.append(sq(1,
    r'下圖是一個小球在水平地面上滾動的頻閃照片，閃光頻率為 5 Hz，照片中的米尺以 cm 為單位。',
    r'The figure is a stroboscopic photograph of a small ball rolling on a horizontal floor. The flash frequency is 5 Hz and the metre rule in the photograph is marked in cm.',
    [P(1, 1, r'相鄰兩個影像之間的時間間隔是多少？', r'What is the time interval between two adjacent images?',
       r'$\dfrac{1}{5}=0.20$ s', r'$\dfrac{1}{5}=0.20$ s', '1A'),
     P(1, 1, r'第一個影像與最後一個影像相距多遠？', r'How far apart are the first image and the last image?',
       r'$80-8=72$ cm', r'$80-8=72$ cm', '1A'),
     P(2, 3, r'求小球由第一個影像至最後一個影像的平均速率。', r'Find the average speed of the ball from the first image to the last image.',
       r'5 個影像有 4 個間隔，$t=4\times0.20=0.80$ s（1M）；$v=\dfrac{0.72}{0.80}=%s%s$（1A）' % (sf(v, 2), MSm),
       r'5 images have 4 intervals, $t=4\times0.20=0.80$ s (1M); $v=\dfrac{0.72}{0.80}=%s%s$ (1A)' % (sf(v, 2), MSm), '1M+1A')],
    **figs(strobe, xs, 0, 100, 0.1)))

# SQ4 易：紙帶圖
hs = [1.2, 2.0, 2.8, 3.6, 4.4]
v1, v5 = hs[0] / 100 / 0.1, hs[4] / 100 / 0.1
Q.append(sq(1,
    r'一輛小車拉着紙帶通過頻率為 50 Hz 的打點計時器。紙帶由第一點開始，每 5 個點間隔剪成一段，按次序並排貼成下圖。',
    r'A trolley pulls a ticker tape through a ticker-tape timer of frequency 50 Hz. Starting from the first dot, the tape is cut into strips of 5 dot intervals each, and the strips are stuck side by side in order as shown.',
    [P(1, 1, r'每一段紙帶代表多少時間？', r'What time does each strip represent?',
       r'$5\times0.02=0.10$ s', r'$5\times0.02=0.10$ s', '1A'),
     P(2, 3, r'求小車在第 1 段和第 5 段紙帶期間的平均速率。', r'Find the average speed of the trolley during strip 1 and during strip 5.',
       r'第 1 段：$\dfrac{0.012}{0.10}=%s%s$（1A）；第 5 段：$\dfrac{0.044}{0.10}=%s%s$（1A）' % (sf(v1, 2), MSm, sf(v5, 2), MSm),
       r'Strip 1: $\dfrac{0.012}{0.10}=%s%s$ (1A); strip 5: $\dfrac{0.044}{0.10}=%s%s$ (1A)' % (sf(v1, 2), MSm, sf(v5, 2), MSm), '1A+1A'),
     P(1, 2, r'描述小車的速率如何改變。', r'Describe how the speed of the trolley changes.',
       r'每段的長度愈來愈長（每段增加 0.8 cm），所以速率逐漸增大。', r'The strips get longer and longer (by 0.8 cm each), so the speed increases steadily.', '1')],
    **figs(tapechart, hs, 0.55)))

# SQ5 易：描述打點計時器實驗步驟
Q.append(sq(1,
    r'下圖顯示一個用打點計時器量度小車平均速率的裝置。',
    r'The figure shows a set-up for measuring the average speed of a trolley using a ticker-tape timer.',
    [P(3, 5, r'描述如何進行實驗，以求出小車在某一段時間內的平均速率。', r'Describe how to carry out the experiment to find the average speed of the trolley during a certain period of time.',
       r'把紙帶穿過計時器並貼在小車上；先開動計時器，再放開小車（1）。選取紙帶上的一段，數出該段的間隔數目，時間 = 間隔數目 × 0.02 s（1）。用直尺量度該段的長度，平均速率 = 長度 ÷ 時間（1）。',
       r'Thread the tape through the timer and attach it to the trolley; switch on the timer first, then release the trolley (1). Choose a section of the tape and count the number of intervals; time = number of intervals × 0.02 s (1). Measure the length of the section with a rule; average speed = length ÷ time (1).', '1+1+1'),
     P(1, 2, r'若小車以勻速率運動，紙帶上的點會怎樣分佈？', r'If the trolley moves at a uniform speed, how will the dots on the tape be distributed?',
       r'相鄰兩點的間距相等。', r'The spacings between adjacent dots are equal.', '1')],
    **figs(tickerfig)))

# SQ6 易：運動感應器
ts = [0, 0.5, 1.0, 1.5, 2.0]
xs = [0.40, 0.70, 1.00, 1.30, 1.30]
v15 = (xs[3] - xs[0]) / 1.5
v20 = (xs[4] - xs[0]) / 2.0
Q.append(sq(1,
    r'如圖所示，一部運動感應器連接數據記錄器，記錄一輛小車與感應器的距離 $x$。小車沿直線離開感應器，部分數據如下表所示。',
    r'As shown in the figure, a motion sensor connected to a data-logger records the distance $x$ of a trolley from the sensor. The trolley moves in a straight line away from the sensor. Some of the data are shown in the table.',
    [P(2, 2, r'求小車在 $t=0$ 至 $t=1.5$ s 期間的平均速率。', r'Find the average speed of the trolley from $t=0$ to $t=1.5$ s.',
       r'$\dfrac{1.30-0.40}{1.5}$（1M）$=%s%s$（1A）' % (sf(v15, 2), MSm), r'$\dfrac{1.30-0.40}{1.5}$ (1M) $=%s%s$ (1A)' % (sf(v15, 2), MSm), '1M+1A',
       **tabs([['$t$ / s'] + ['0' if t == 0 else '%.1f' % t for t in ts], ['$x$ / m'] + ['%.2f' % x for x in xs]],
              [['$t$ / s'] + ['0' if t == 0 else '%.1f' % t for t in ts], ['$x$ / m'] + ['%.2f' % x for x in xs]])),
     P(1, 1, r'小車在 $t=1.5$ s 至 $t=2.0$ s 期間怎樣運動？', r'How does the trolley move from $t=1.5$ s to $t=2.0$ s?',
       r'靜止（$x$ 不變）。', r'It is at rest ($x$ does not change).', '1'),
     P(2, 2, r'求小車在 $t=0$ 至 $t=2.0$ s 期間的平均速率。', r'Find the average speed of the trolley from $t=0$ to $t=2.0$ s.',
       r'$\dfrac{1.30-0.40}{2.0}$（1M）$=%s%s$（1A）' % (sf(v20, 2), MSm), r'$\dfrac{1.30-0.40}{2.0}$ (1M) $=%s%s$ (1A)' % (sf(v20, 2), MSm), '1M+1A')],
    **figs(sensorfig)))

# ---------- 中 ----------
# SQ7 中：手拉紙帶三段
seg = [(5, 1.0), (5, 2.0), (5, 1.2)]
xs = [0.4]
idx = [0]
for n_, d_ in seg:
    for k in range(n_):
        xs.append(xs[-1] + d_)
    idx.append(len(xs) - 1)
lens = [n_ * d_ for n_, d_ in seg]
vAB, vBC, vCD = [l / 100 / 0.1 for l in lens]
vAD = sum(lens) / 100 / 0.3
Q.append(sq(2,
    r'一名學生用手拉動紙帶通過頻率為 50 Hz 的打點計時器，得出下圖所示的紙帶，A 是最先打出的點。圖中標示了 A、B、C、D 四點及各段的長度。',
    r'A student pulls a ticker tape by hand through a ticker-tape timer of frequency 50 Hz and obtains the tape shown. A is the first dot printed. Four dots A, B, C and D and the lengths of the sections are marked.',
    [P(1, 1, r'由打出 A 至打出 D 經過了多少時間？', r'How much time elapsed from the printing of A to the printing of D?',
       r'15 個間隔：$15\times0.02=0.30$ s', r'15 intervals: $15\times0.02=0.30$ s', '1A'),
     P(2, 3, r'求紙帶在 AB 段及 BC 段的平均速率。', r'Find the average speed of the tape in section AB and in section BC.',
       r'每段 0.10 s。AB：$\dfrac{0.050}{0.10}=%s%s$（1A）；BC：$\dfrac{0.100}{0.10}=%s%s$（1A）' % (sf(vAB, 2), MSm, sf(vBC, 2), MSm),
       r'Each section takes 0.10 s. AB: $\dfrac{0.050}{0.10}=%s%s$ (1A); BC: $\dfrac{0.100}{0.10}=%s%s$ (1A)' % (sf(vAB, 2), MSm, sf(vBC, 2), MSm), '1A+1A'),
     P(2, 3, r'求紙帶由 A 至 D 的平均速率。', r'Find the average speed of the tape from A to D.',
       r'$\dfrac{(5.0+10.0+6.0)\times10^{-2}}{0.30}$（1M）$=%s%s$（1A）' % (sf(vAD, 2), MSm),
       r'$\dfrac{(5.0+10.0+6.0)\times10^{-2}}{0.30}$ (1M) $=%s%s$ (1A)' % (sf(vAD, 2), MSm), '1M+1A'),
     P(1, 2, r'在哪一段時間內，學生拉動紙帶最快？解釋你的答案。', r'During which section did the student pull the tape fastest? Explain your answer.',
       r'BC 段：三段所用時間相同，而 BC 段最長（點距最大）。', r'Section BC: the three sections take the same time and BC is the longest (largest dot spacing).', '1')],
    **figs(tape, xs, 0.48, labels={idx[k]: 'ABCD'[k] for k in range(4)}, dims=[(idx[k], idx[k + 1], '%.1f cm' % lens[k]) for k in range(3)])))

# SQ8 中：兩光閘
l_, tX, tY, dXY, tXY = 0.050, 0.10, 0.040, 0.80, 0.92
vX, vY = l_ / tX, l_ / tY
vav = dXY / tXY
Q.append(sq(2,
    r'如圖所示，一輛小車沿一條傾斜的跑道滾下，小車上的卡紙長 5.0 cm，先後通過相距 0.80 m 的光閘 X 和 Y。X 和 Y 的計時器分別顯示卡紙遮擋光束的時間。另外，數據記錄器量得卡紙由開始遮擋 X 至開始遮擋 Y 相隔 0.92 s。',
    r'As shown in the figure, a trolley runs down an inclined runway. A card of length 5.0 cm on the trolley passes through light gates X and Y, which are 0.80 m apart. The timers of X and Y show the times for which the card blocks the beams. A data-logger also records that the card starts to block Y 0.92 s after it starts to block X.',
    [P(2, 3, r'求小車通過 X 和通過 Y 時的速率。', r'Find the speed of the trolley when it passes X and when it passes Y.',
       r'$v_X=\dfrac{0.050}{0.10}=%s%s$（1A）；$v_Y=\dfrac{0.050}{0.040}=%s%s$（1A）' % (sf(vX, 2), MSm, sf(vY, 3), MSm),
       r'$v_X=\dfrac{0.050}{0.10}=%s%s$ (1A); $v_Y=\dfrac{0.050}{0.040}=%s%s$ (1A)' % (sf(vX, 2), MSm, sf(vY, 3), MSm), '1A+1A'),
     P(2, 2, r'求小車由 X 至 Y 的平均速率。', r'Find the average speed of the trolley from X to Y.',
       r'$\dfrac{0.80}{0.92}$（1M）$=%s%s$（1A）' % (sf(vav, 2), MSm), r'$\dfrac{0.80}{0.92}$ (1M) $=%s%s$ (1A)' % (sf(vav, 2), MSm), '1M+1A'),
     P(1, 2, r'一名學生說：「小車由 X 至 Y 的平均速率等於 $v_X$ 和 $v_Y$ 的平均值。」根據你的答案，這說法是否一定正確？',
       r'A student says, "The average speed of the trolley from X to Y equals the mean of $v_X$ and $v_Y$." Based on your answers, is this statement necessarily correct?',
       r'不一定：$v_X$ 和 $v_Y$ 的平均值是 %s %s，與 (b) 的答案不同（平均速率要用總距離 ÷ 總時間計算）。' % (sf((vX + vY) / 2, 3), MS),
       r'Not necessarily: the mean of $v_X$ and $v_Y$ is %s %s, which differs from (b) (average speed = total distance ÷ total time).' % (sf((vX + vY) / 2, 3), MS), '1')],
    **figs(gate2, '0.100 s', '0.040 s', dist='0.80 m', card='5.0 cm', tilt=6)))
assert sf((vX + vY) / 2, 3) != sf(vav, 3)

# SQ9 中：頻閃加速球
xs = [5, 9, 15, 23, 33, 45]
v12 = (xs[1] - xs[0]) / 100 / 0.1
v56 = (xs[5] - xs[4]) / 100 / 0.1
v4 = (xs[4] - xs[2]) / 100 / 0.2
Q.append(sq(2,
    r'下圖是一個小球沿斜面滾下的頻閃照片（只顯示沿斜面的方向），閃光頻率為 10 Hz，直尺以 cm 為單位。',
    r'The figure is a stroboscopic photograph of a small ball rolling down a slope (only the direction along the slope is shown). The flash frequency is 10 Hz and the rule is marked in cm.',
    [P(2, 3, r'求小球在首兩個影像之間及最後兩個影像之間的平均速率。', r'Find the average speed of the ball between the first two images and between the last two images.',
       r'首兩個：$\dfrac{0.04}{0.1}=%s%s$（1A）；最後兩個：$\dfrac{0.12}{0.1}=%s%s$（1A）' % (sf(v12, 2), MSm, sf(v56, 2), MSm),
       r'First two: $\dfrac{0.04}{0.1}=%s%s$ (1A); last two: $\dfrac{0.12}{0.1}=%s%s$ (1A)' % (sf(v12, 2), MSm, sf(v56, 2), MSm), '1A+1A'),
     P(1, 2, r'小球是否在加快？試加以解釋。', r'Is the ball speeding up? Explain.',
       r'是。相鄰影像的距離愈來愈大，而時間間隔相同。', r'Yes. The distance between adjacent images keeps increasing while the time interval is the same.', '1'),
     P(2, 3, r'估計小球在第 4 個影像（23 cm 處）時的瞬時速率。', r'Estimate the instantaneous speed of the ball at the 4th image (at 23 cm).',
       r'用第 3 和第 5 個影像：$\dfrac{(33-15)\times10^{-2}}{0.2}$（1M）$=%s%s$（1A）' % (sf(v4, 2), MSm),
       r'Using the 3rd and 5th images: $\dfrac{(33-15)\times10^{-2}}{0.2}$ (1M) $=%s%s$ (1A)' % (sf(v4, 2), MSm), '1M+1A')],
    **figs(strobe, xs, 0, 50, 0.2)))

# SQ10 中：秒錶 vs 光閘
d, ts_, tl = 1.50, 2.5, 2.38
Q.append(sq(2,
    r'兩名學生同時量度一輛玩具車行駛 1.50 m 直線距離所需的時間。學生甲看着玩具車用秒錶計時，讀數為 2.5 s；學生乙用兩個光閘連接數據記錄器計時，結果為 2.38 s。',
    r'Two students measure the time taken for a toy car to travel a straight distance of 1.50 m at the same time. Student A watches the car and times it with a stopwatch, getting 2.5 s. Student B uses two light gates connected to a data-logger and gets 2.38 s.',
    [P(2, 3, r'分別用兩個結果計算玩具車的平均速率。', r'Calculate the average speed of the toy car using each result.',
       r'甲：$\dfrac{1.50}{2.5}=%s%s$（1A）；乙：$\dfrac{1.50}{2.38}=%s%s$（1A）' % (sf(d / ts_, 2), MSm, sf(d / tl, 3), MSm),
       r'A: $\dfrac{1.50}{2.5}=%s%s$ (1A); B: $\dfrac{1.50}{2.38}=%s%s$ (1A)' % (sf(d / ts_, 2), MSm, sf(d / tl, 3), MSm), '1A+1A'),
     P(2, 3, r'解釋為何乙的結果較可靠。', r"Explain why student B's result is more reliable.",
       r'人手開始及停止秒錶都有反應時間（約 0.2 s），引入誤差（1）；光閘由玩具車遮擋光束自動開始及停止計時，沒有反應時間，而且讀數較精確（1）。',
       r'Starting and stopping the stopwatch by hand involves reaction time (about 0.2 s), introducing errors (1); the light gates start and stop timing automatically when the beam is blocked, with no reaction time, and give more precise readings (1).', '1+1'),
     P(1, 2, r'若只能用秒錶，提出一個減少誤差的方法。', r'If only a stopwatch is available, suggest one way to reduce the error.',
       r'重複量度多次並取平均值；或增加行駛距離，使反應時間佔總時間的比例較小。', r'Repeat the measurement several times and take the average; or increase the distance so that the reaction time is a smaller fraction of the total time.', '1')]))

# SQ11 中：手拉紙帶 5 點段
seg = [(5, 0.6), (5, 0.9), (5, 1.2), (5, 0.8)]
xs = [0.4]
idx = [0]
for n_, d_ in seg:
    for k in range(n_):
        xs.append(xs[-1] + d_)
    idx.append(len(xs) - 1)
lens = [n_ * d_ for n_, d_ in seg]
vmax = max(lens) / 100 / 0.1
vAE = sum(lens) / 100 / 0.4
Q.append(sq(2,
    r'一條紙帶被拉過頻率為 50 Hz 的打點計時器，A 是最先打出的點。下圖中 A、B、C、D、E 每兩點之間都有 5 個點間隔，圖中標示了各段的長度。',
    r'A ticker tape is pulled through a ticker-tape timer of frequency 50 Hz. A is the first dot printed. In the figure, there are 5 dot intervals between each pair of the dots A, B, C, D and E, and the lengths of the sections are marked.',
    [P(1, 1, r'每一段（例如 AB）代表多少時間？', r'What time does each section (e.g. AB) represent?',
       r'$5\times0.02=0.10$ s', r'$5\times0.02=0.10$ s', '1A'),
     P(2, 2, r'在哪一段紙帶的平均速率最大？求該平均速率。', r'In which section is the average speed of the tape the greatest? Find this average speed.',
       r'CD 段（1A）；$\dfrac{0.060}{0.10}=%s%s$（1A）' % (sf(vmax, 2), MSm), r'Section CD (1A); $\dfrac{0.060}{0.10}=%s%s$ (1A)' % (sf(vmax, 2), MSm), '1A+1A'),
     P(2, 2, r'求紙帶由 A 至 E 的平均速率。', r'Find the average speed of the tape from A to E.',
       r'$\dfrac{(3.0+4.5+6.0+4.0)\times10^{-2}}{0.40}$（1M）$=%s%s$（1A）' % (sf(vAE, 2), MSm),
       r'$\dfrac{(3.0+4.5+6.0+4.0)\times10^{-2}}{0.40}$ (1M) $=%s%s$ (1A)' % (sf(vAE, 2), MSm), '1M+1A'),
     P(1, 1, r'若以相同方式拉動紙帶，但打點計時器的頻率改為 100 Hz，由 A 至 E（包括 A 和 E）會有多少點？',
       r'If the tape is pulled in the same way but the frequency of the timer is changed to 100 Hz, how many dots will there be from A to E (including A and E)?',
       r'時間仍是 0.40 s，有 $0.40\times100=40$ 個間隔，共 41 點。', r'The time is still 0.40 s, giving $0.40\times100=40$ intervals, i.e. 41 dots.', '1A')],
    **figs(tape, xs, 0.58, labels={idx[k]: 'ABCDE'[k] for k in range(5)}, dims=[(idx[k], idx[k + 1], '%.1f cm' % lens[k]) for k in range(4)])))

# SQ12 中：頻閃照片比例
ref_real, ref_ph, dph, f = 50, 5.0, 1.8, 10
k = ref_real / ref_ph
dreal = dph * k
v = dreal / 100 * f
Q.append(sq(2,
    r'一輛玩具車在地上直線行駛，以閃光頻率 10 Hz 拍攝頻閃照片。在照片中，一根實際長 50 cm 的木尺長 5.0 cm，而相鄰兩個玩具車影像（量度車頭位置）相隔 1.8 cm。',
    r'A toy car moves in a straight line on the floor and a stroboscopic photograph is taken with a flash frequency of 10 Hz. In the photograph, a wooden rule of actual length 50 cm is 5.0 cm long, and adjacent images of the toy car (measured at the front of the car) are 1.8 cm apart.',
    [P(1, 1, r'實際距離是照片上距離的多少倍？', r'How many times is an actual distance compared with the distance on the photograph?',
       r'$\dfrac{50}{5.0}=%s$ 倍' % g(k), r'$\dfrac{50}{5.0}=%s$ times' % g(k), '1A'),
     P(1, 1, r'求相鄰兩個影像之間玩具車實際移動的距離。', r'Find the actual distance moved by the toy car between two adjacent images.',
       r'$1.8\times%s=%s$ cm' % (g(k), g(dreal)), r'$1.8\times%s=%s$ cm' % (g(k), g(dreal)), '1A'),
     P(2, 2, r'求玩具車的速率。', r'Find the speed of the toy car.',
       r'$t=\dfrac{1}{10}=0.1$ s（1M）；$v=\dfrac{0.18}{0.1}=%s%s$（1A）' % (sf(v, 2), MSm), r'$t=\dfrac{1}{10}=0.1$ s (1M); $v=\dfrac{0.18}{0.1}=%s%s$ (1A)' % (sf(v, 2), MSm), '1M+1A'),
     P(1, 2, r'為甚麼量度影像之間的距離時，要量度每個影像的同一位置（例如車頭）？', r'Why should the same point of each image (e.g. the front of the car) be used when measuring the distance between images?',
       r'這樣量得的才是玩具車在一個時間間隔內實際移動的距離；若量度不同位置，會多計或少計車身的長度。', r"Only then is the measured distance the actual distance moved in one time interval; using different points would add or subtract part of the car's length.", '1')]))

# SQ13 中：不同長度卡紙
cards = [10.0, 5.0, 2.0, 1.0]
vtrue = [1.180, 1.150, 1.130, 1.120]
times = [c / 100 / vv for c, vv in zip(cards, vtrue)]
tstr = [sf(t, 3) for t in times]
vcal = [c / 100 / float(t) for c, t in zip(cards, tstr)]
Q.append(sq(2,
    r'一輛小車由斜道上同一位置靜止放開，每次在小車上裝上不同長度的卡紙，用同一個光閘量度卡紙遮擋光束的時間 $t$。結果如下表所示。',
    r'A trolley is released from rest at the same position on a slope each time. Cards of different lengths are mounted on the trolley in turn, and the same light gate measures the time $t$ for which the card blocks the beam. The results are shown in the table.',
    [P(2, 2, r'計算每次量得的速率（取三位有效數字）。', r'Calculate the speed obtained in each trial (to 3 significant figures).',
       r'%s %s（全對 2，對兩至三個 1）' % ('、'.join(sf(x, 3) for x in vcal), MS), r'%s %s (all correct 2; two or three correct 1)' % (', '.join(sf(x, 3) for x in vcal), MS), '2'),
     P(2, 3, r'解釋為何卡紙愈短，量得的速率愈小，並指出哪一個結果最接近小車到達光閘時的瞬時速率。',
       r'Explain why the shorter the card, the smaller the speed obtained, and state which result is closest to the instantaneous speed of the trolley when it reaches the light gate.',
       r'量得的是卡紙通過期間的平均速率；小車在加快，卡紙愈長，通過期間後段的速率愈大，平均值愈大（1）。1.0 cm 卡紙的結果最接近瞬時速率（1）。',
       r'Each result is the average speed while the card passes; the trolley is speeding up, so a longer card includes later, faster motion and gives a larger average (1). The result with the 1.0 cm card is closest to the instantaneous speed (1).', '1+1'),
     P(1, 2, r'為何不宜用極短（例如 0.1 cm）的卡紙？', r'Why is it not suitable to use an extremely short card (e.g. 0.1 cm)?',
       r'遮擋時間極短，計時器讀數及卡紙長度的量度誤差所佔的百分比很大。', r'The time blocked would be extremely short, so the measurement errors in the timer reading and the card length would be a large percentage.', '1')],
    **tabs([['卡紙長度 / cm'] + ['%.1f' % c for c in cards], ['$t$ / s'] + tstr, ['速率 / m s$^{-1}$', '', '', '', '']],
           [['card length / cm'] + ['%.1f' % c for c in cards], ['$t$ / s'] + tstr, ['speed / m s$^{-1}$', '', '', '', '']])))
assert all(vcal[i] > vcal[i + 1] for i in range(3)), vcal

# SQ14 中：數錯點
n, L_ = 11, 0.150
vw = L_ / (n * 0.02)
vr = L_ / ((n - 1) * 0.02)
Q.append(sq(2,
    r'一名學生用頻率為 50 Hz 的打點計時器量度小車的速率。他選取紙帶上一段共 11 點的紙帶，量得第一點至最後一點相距 15.0 cm。他的計算如下：\\時間 $=11\times0.02=0.22$ s，速率 $=\dfrac{0.150}{0.22}=%s%s$。' % (sf(vw, 2), MSm),
    r'A student uses a ticker-tape timer of frequency 50 Hz to measure the speed of a trolley. He chooses a section of tape with 11 dots and finds that the first and the last dots are 15.0 cm apart. His calculation is:\\time $=11\times0.02=0.22$ s, speed $=\dfrac{0.150}{0.22}=%s%s$.' % (sf(vw, 2), MSm),
    [P(1, 2, r'指出學生的錯誤。', r"Point out the student's mistake.",
       r'11 點只有 10 個間隔，時間應為 $10\times0.02=0.20$ s。', r'11 dots have only 10 intervals, so the time should be $10\times0.02=0.20$ s.', '1'),
     P(2, 2, r'求正確的平均速率。', r'Find the correct average speed.',
       r'$\dfrac{0.150}{0.20}$（1M）$=%s%s$（1A）' % (sf(vr, 2), MSm), r'$\dfrac{0.150}{0.20}$ (1M) $=%s%s$ (1A)' % (sf(vr, 2), MSm), '1M+1A'),
     P(1, 2, r'若計時器的實際頻率比 50 Hz 略高，而學生仍用 0.02 s 作為每個間隔的時間，他算出的速率會偏高還是偏低？解釋你的答案。', r'If the actual frequency of the timer is slightly higher than 50 Hz but the student still takes each interval as 0.02 s, will his calculated speed be too high or too low? Explain your answer.',
       r'偏低：實際每個間隔的時間短於 0.02 s，他算出的時間偏大，所以速率（距離 ÷ 時間）偏低。', r'Too low: each interval actually takes less than 0.02 s, so the time he calculates is too large and the speed (distance ÷ time) is too low.', '1')]))

# SQ15 中：運動感應器來回
ts = [0, 1, 2, 3, 4, 5]
xs = [2.40, 1.90, 1.40, 1.40, 1.80, 2.20]
v02 = (xs[2] - xs[0]) / 2
dist = (xs[0] - xs[2]) + (xs[5] - xs[3])
vs = dist / 5
vv = (xs[5] - xs[0]) / 5
Q.append(sq(2,
    r'一部運動感應器放在一條直軌道的一端，記錄一輛遙控車與感應器的距離 $x$，離開感應器的方向為正。結果如下表所示。',
    r'A motion sensor is placed at one end of a straight track and records the distance $x$ of a remote-controlled car from the sensor; the direction away from the sensor is positive. The results are shown in the table.',
    [P(2, 2, r'求遙控車在 $t=0$ 至 $t=2$ s 期間的平均速度。', r'Find the average velocity of the car from $t=0$ to $t=2$ s.',
       r'$\dfrac{1.40-2.40}{2}$（1M）$=%s%s$，即向感應器移動（1A）' % (g(v02), MSm), r'$\dfrac{1.40-2.40}{2}$ (1M) $=%s%s$, i.e. towards the sensor (1A)' % (g(v02), MSm), '1M+1A'),
     P(1, 1, r'描述遙控車在 $t=2$ s 至 $t=3$ s 期間的運動。', r'Describe the motion of the car from $t=2$ s to $t=3$ s.',
       r'靜止。', r'It is at rest.', '1'),
     P(3, 4, r'求遙控車在 $t=0$ 至 $t=5$ s 期間的平均速率及平均速度。', r'Find the average speed and the average velocity of the car from $t=0$ to $t=5$ s.',
       r'距離 $=1.00+0.80=1.80$ m（1M）；平均速率 $=\dfrac{1.80}{5}=%s%s$（1A）；平均速度 $=\dfrac{2.20-2.40}{5}=%s%s$，即向感應器（1A）' % (sf(vs, 2), MSm, sf(vv, 2), MSm),
       r'Distance $=1.00+0.80=1.80$ m (1M); average speed $=\dfrac{1.80}{5}=%s%s$ (1A); average velocity $=\dfrac{2.20-2.40}{5}=%s%s$, i.e. towards the sensor (1A)' % (sf(vs, 2), MSm, sf(vv, 2), MSm), '1M+1A+1A')],
    **tabs([['$t$ / s'] + [str(t) for t in ts], ['$x$ / m'] + ['%.2f' % x for x in xs]],
           [['$t$ / s'] + [str(t) for t in ts], ['$x$ / m'] + ['%.2f' % x for x in xs]])))

# SQ16 中：預測紙帶
v = 0.40
sp = v * 0.02 * 100
nint = 20.0 / sp
Q.append(sq(2,
    r'一輛小車以 0.40 %s 的勻速率拉着紙帶通過頻率為 50 Hz 的打點計時器。' % MS,
    r'A trolley moving at a uniform speed of 0.40 %s pulls a ticker tape through a ticker-tape timer of frequency 50 Hz.' % MS,
    [P(1, 1, r'求紙帶上相鄰兩點的間距。', r'Find the spacing between adjacent dots on the tape.',
       r'$0.40\times0.02=0.008$ m $=%s$ cm' % sf(sp, 2), r'$0.40\times0.02=0.008$ m $=%s$ cm' % sf(sp, 2), '1A'),
     P(2, 2, r'一段長 20.0 cm 的紙帶（由第一點至最後一點）共有多少點？', r'How many dots are there on a 20.0 cm length of tape (from the first dot to the last dot)?',
       r'間隔數目 $=\dfrac{20.0}{0.80}=%d$（1M）；點數 $=%d$（1A）' % (round(nint), round(nint) + 1), r'Number of intervals $=\dfrac{20.0}{0.80}=%d$ (1M); number of dots $=%d$ (1A)' % (round(nint), round(nint) + 1), '1M+1A'),
     P(1, 2, r'若小車改以 0.80 %s 的勻速率運動，紙帶上的點會有甚麼不同？' % MS, r'If the trolley moves at a uniform speed of 0.80 %s instead, how will the dots on the tape be different?' % MS,
       r'相鄰兩點的間距加倍（1.6 cm），但仍然相等。', r'The spacing between adjacent dots doubles (1.6 cm) but is still uniform.', '1')]))
assert abs(nint - 25) < 1e-9

# ---------- 難 ----------
# SQ17 難：判斷先後＋速率
xs = [0.5, 3.0, 5.2, 7.1, 8.7, 10.0, 11.0]
v_first = (xs[3] - xs[0]) / 100 / 0.06
v_last = (xs[6] - xs[3]) / 100 / 0.06
v4 = (xs[4] - xs[2]) / 100 / 0.04
Q.append(sq(3,
    r'一輛小車拉着紙帶通過一部固定的打點計時器（頻率 50 Hz），紙帶向左移動。下圖顯示所得紙帶的一段及放在紙帶下的直尺。',
    r'A trolley pulls a ticker tape through a fixed ticker-tape timer (frequency 50 Hz); the tape moves to the left. The figure shows a section of the tape obtained, with a rule placed below it.',
    [P(2, 3, r'這段紙帶上哪一端的點最先打出？解釋你的答案。', r'Which end of this section of tape has the dot printed first? Explain your answer.',
       r'左端（1A）。計時器固定，紙帶向左移動，較早打出的點被帶到較左的位置（1）。',
       r'The left end (1A). The timer is fixed and the tape moves to the left, so dots printed earlier have been carried further to the left (1).', '1A+1'),
     P(1, 2, r'描述小車的運動。', r'Describe the motion of the trolley.',
       r'由左至右（按打點次序）點距逐漸變小，小車在減慢。', r'From left to right (in the order of printing) the spacing decreases, so the trolley is slowing down.', '1'),
     P(2, 3, r'求小車在首 3 個間隔及最後 3 個間隔期間的平均速率。', r'Find the average speed of the trolley during the first 3 intervals and during the last 3 intervals.',
       r'首 3 個：$\dfrac{(7.1-0.5)\times10^{-2}}{0.06}=%s%s$（1A）；最後 3 個：$\dfrac{(11.0-7.1)\times10^{-2}}{0.06}=%s%s$（1A）' % (sf(v_first, 2), MSm, sf(v_last, 2), MSm),
       r'First 3: $\dfrac{(7.1-0.5)\times10^{-2}}{0.06}=%s%s$ (1A); last 3: $\dfrac{(11.0-7.1)\times10^{-2}}{0.06}=%s%s$ (1A)' % (sf(v_first, 2), MSm, sf(v_last, 2), MSm), '1A+1A'),
     P(2, 3, r'估計打出第 4 點（在 7.1 cm 處）時小車的瞬時速率。', r'Estimate the instantaneous speed of the trolley when the 4th dot (at 7.1 cm) is printed.',
       r'用第 3 點及第 5 點：$\dfrac{(8.7-5.2)\times10^{-2}}{0.04}$（1M）$=%s%s$（1A）' % (sf(v4, 2), MSm),
       r'Using the 3rd and 5th dots: $\dfrac{(8.7-5.2)\times10^{-2}}{0.04}$ (1M) $=%s%s$ (1A)' % (sf(v4, 2), MSm), '1M+1A')],
    **figs(tape, xs, 0.8, rul=(0, 12), move='l')))

# SQ18 難：雙片卡
a_, gap, t1, t2, t12 = 0.015, 0.045, 0.030, 0.020, 0.096
v1, v2 = a_ / t1, a_ / t2
vav = (a_ + gap) / t12
Q.append(sq(3,
    r'如圖所示，一輛小車上裝有一張雙片卡紙：兩片不透光部分各長 1.5 cm，中間的空隙長 4.5 cm。小車通過光閘時，數據記錄器記錄到光束先被遮擋 0.030 s，然後再被遮擋 0.020 s；由第一次開始遮擋至第二次開始遮擋相隔 0.096 s。',
    r'As shown in the figure, a double-flag card is mounted on a trolley: the two opaque flags are each 1.5 cm long with a gap of 4.5 cm between them. As the trolley passes a light gate, a data-logger records that the beam is first blocked for 0.030 s and later blocked again for 0.020 s; the second blocking starts 0.096 s after the first blocking starts.',
    [P(2, 3, r'求小車在兩片卡紙分別通過光閘時的速率。', r'Find the speed of the trolley when each flag passes the light gate.',
       r'$v_1=\dfrac{0.015}{0.030}=%s%s$（1A）；$v_2=\dfrac{0.015}{0.020}=%s%s$（1A）' % (sf(v1, 2), MSm, sf(v2, 2), MSm),
       r'$v_1=\dfrac{0.015}{0.030}=%s%s$ (1A); $v_2=\dfrac{0.015}{0.020}=%s%s$ (1A)' % (sf(v1, 2), MSm, sf(v2, 2), MSm), '1A+1A'),
     P(2, 3, r'由第一次開始遮擋至第二次開始遮擋，小車移動了多遠？求小車在這段時間的平均速率。', r'How far does the trolley move from the start of the first blocking to the start of the second blocking? Find its average speed during this time.',
       r'距離 $=1.5+4.5=6.0$ cm（1A）；平均速率 $=\dfrac{0.060}{0.096}=%s%s$（1A）' % (sf(vav, 2), MSm),
       r'Distance $=1.5+4.5=6.0$ cm (1A); average speed $=\dfrac{0.060}{0.096}=%s%s$ (1A)' % (sf(vav, 2), MSm), '1A+1A'),
     P(1, 2, r'一名學生說：「$v_1$ 是第一片卡紙的前緣剛到達光閘時小車的速率。」評論這說法。', r'A student says, "$v_1$ is the speed of the trolley at the moment the front edge of the first flag reaches the light gate." Comment on this statement.',
       r'不正確：$v_1$ 是第一片卡紙通過光閘期間的平均速率；小車在加快，前緣到達時的速率應比 $v_1$ 小。', r'Incorrect: $v_1$ is the average speed while the first flag passes the gate; as the trolley is speeding up, its speed when the front edge arrives is smaller than $v_1$.', '1')],
    **figs(gatefig, flag=('1.5 cm', '4.5 cm'))))

# SQ19 難：光閘＋頻閃求頻率
xs = [4, 16, 28, 40, 52]
l_, tb = 0.024, 0.020
v = l_ / tb
dt = 0.12 / v
f = 1 / dt
Q.append(sq(3,
    r'一個小球以勻速率在水平桌面上滾動。小球先通過一個光閘，光閘量得小球（直徑 2.4 cm）遮擋光束的時間為 0.020 s。之後用頻閃燈拍攝小球，得出下圖的頻閃照片，直尺以 cm 為單位。',
    r'A small ball rolls at a uniform speed on a horizontal table. It first passes a light gate, which records that the ball (diameter 2.4 cm) blocks the beam for 0.020 s. A stroboscopic photograph of the ball is then taken, as shown; the rule is marked in cm.',
    [P(2, 2, r'求小球的速率。', r'Find the speed of the ball.',
       r'$v=\dfrac{0.024}{0.020}$（1M）$=%s%s$（1A）' % (sf(v, 2), MSm), r'$v=\dfrac{0.024}{0.020}$ (1M) $=%s%s$ (1A)' % (sf(v, 2), MSm), '1M+1A'),
     P(2, 3, r'由照片求相鄰兩個影像之間的時間間隔。', r'Using the photograph, find the time interval between adjacent images.',
       r'相鄰影像相隔 12 cm（1A）；$t=\dfrac{0.12}{%s}=%s$ s（1A）' % (sf(v, 2), sf(dt, 2)), r'Adjacent images are 12 cm apart (1A); $t=\dfrac{0.12}{%s}=%s$ s (1A)' % (sf(v, 2), sf(dt, 2)), '1A+1A'),
     P(1, 1, r'閃光頻率是多少？', r'What is the flash frequency?',
       r'$f=\dfrac{1}{%s}=%s$ Hz' % (sf(dt, 2), sf(f, 2)), r'$f=\dfrac{1}{%s}=%s$ Hz' % (sf(dt, 2), sf(f, 2)), '1A'),
     P(1, 1, r'若閃光頻率不變，而小球以 0.60 %s 滾動，相鄰影像會相隔多遠？' % MS, r'If the flash frequency is unchanged and the ball rolls at 0.60 %s, how far apart will adjacent images be?' % MS,
       r'$0.60\times%s=%s$ m $=%s$ cm' % (sf(dt, 2), sf(0.6 * dt, 2), sf(60 * dt, 2)), r'$0.60\times%s=%s$ m $=%s$ cm' % (sf(dt, 2), sf(0.6 * dt, 2), sf(60 * dt, 2)), '1A')],
    **figs(strobe, xs, 0, 60, 0.17)))

# SQ20 難：實驗設計（兩光閘）
d, t = 2.00, 1.25
v = d / t
Q.append(sq(3,
    r'一名學生想量度一輛電動玩具車在一條 2.00 m 長的直軌道上行駛的平均速率，以及它到達軌道中點時的瞬時速率。實驗室提供光閘、數據記錄器、米尺及卡紙。',
    r'A student wants to measure the average speed of an electric toy car travelling along a straight track of length 2.00 m, and its instantaneous speed when it reaches the midpoint of the track. Light gates, a data-logger, a metre rule and cards are available.',
    [P(3, 5, r'描述如何量度玩具車行駛 2.00 m 的平均速率。', r'Describe how to measure the average speed of the toy car over the 2.00 m.',
       r'在軌道兩端各放一個光閘，用米尺量度兩光閘的距離（1）。把卡紙裝在車上，兩光閘連接數據記錄器，記錄卡紙開始遮擋第一個光閘至開始遮擋第二個光閘的時間（1）。平均速率 = 距離 ÷ 時間，重複數次取平均（1）。',
       r'Place a light gate at each end of the track and measure the distance between them with the metre rule (1). Mount a card on the car; connect both gates to the data-logger and record the time from when the card starts to block the first gate to when it starts to block the second (1). Average speed = distance ÷ time; repeat several times and take the average (1).', '1+1+1'),
     P(1, 1, r'若量得的時間為 1.25 s，求平均速率。', r'If the time measured is 1.25 s, find the average speed.',
       r'$\dfrac{2.00}{1.25}=%s%s$' % (sf(v, 3), MSm), r'$\dfrac{2.00}{1.25}=%s%s$' % (sf(v, 3), MSm), '1A'),
     P(2, 3, r'描述如何量度玩具車在軌道中點的瞬時速率，並說明為求準確應怎樣選擇卡紙。', r'Describe how to measure the instantaneous speed of the toy car at the midpoint of the track, and state how the card should be chosen for accuracy.',
       r'把一個光閘放在中點，量度卡紙遮擋光束的時間，速率 = 卡紙長度 ÷ 遮擋時間（1）。用較窄的卡紙（並準確量度其長度），使所得的平均速率接近瞬時速率（1）。',
       r'Place a light gate at the midpoint and measure the time the card blocks the beam; speed = card length ÷ time blocked (1). Use a narrow card (with its length measured accurately) so that the average speed obtained is close to the instantaneous speed (1).', '1+1')]))

# =====================================================================
# SQ：速率與速度（speed）
# =====================================================================
T = 'speed'
# SPQ1 易：60 m 短跑光閘
dd = [20, 40, 60]
tt = [3.40, 5.90, 8.30]
vtot = 60 / tt[2]
segv = [20 / tt[0], 20 / (tt[1] - tt[0]), 20 / (tt[2] - tt[1])]
Q.append(sq(1,
    r'一名跑手在直線跑道上進行 60 m 短跑，在 20 m、40 m 及 60 m 處各放一個光閘，量得跑手由起跑到達各光閘的時間如下表所示。',
    r'A runner runs a 60 m sprint on a straight track. Light gates placed at 20 m, 40 m and 60 m record the times from the start for the runner to reach each gate, as shown in the table.',
    [P(2, 2, r'求跑手在全程 60 m 的平均速率。', r'Find the average speed of the runner over the whole 60 m.',
       r'$\dfrac{60}{8.30}$（1M）$=%s%s$（1A）' % (sf(vtot, 3), MSm), r'$\dfrac{60}{8.30}$ (1M) $=%s%s$ (1A)' % (sf(vtot, 3), MSm), '1M+1A'),
     P(2, 3, r'求跑手在每一段 20 m 的平均速率。', r'Find the average speed of the runner in each 20 m section.',
       r'0–20 m：$\dfrac{20}{3.40}=%s$；20–40 m：$\dfrac{20}{2.50}=%s$；40–60 m：$\dfrac{20}{2.40}=%s$（%s）（全對 2，對兩個 1）' % (sf(segv[0], 3), sf(segv[1], 3), sf(segv[2], 3), MS),
       r'0–20 m: $\dfrac{20}{3.40}=%s$; 20–40 m: $\dfrac{20}{2.50}=%s$; 40–60 m: $\dfrac{20}{2.40}=%s$ (%s) (all correct 2; two correct 1)' % (sf(segv[0], 3), sf(segv[1], 3), sf(segv[2], 3), MS), '2'),
     P(1, 1, r'跑手在哪一段跑得最快？', r'In which section does the runner run the fastest?',
       r'40–60 m 一段。', r'The 40–60 m section.', '1')],
    **tabs([['距離 / m'] + [str(x) for x in dd], ['時間 / s'] + ['%.2f' % t for t in tt]],
           [['distance / m'] + [str(x) for x in dd], ['time / s'] + ['%.2f' % t for t in tt]])))

# SPQ2 易：測速槍
v = 22
Q.append(sq(1,
    r'警員用雷達測速槍量得一輛汽車的速率為 22 %s。該路段的車速限制為 70 %s。' % (MS, KH),
    r'A police officer uses a radar speed gun and finds that the speed of a car is 22 %s. The speed limit on the road is 70 %s.' % (MS, KH),
    [P(2, 2, r'把汽車的速率換算成 %s。' % KH, r'Convert the speed of the car into %s.' % KH,
       r'$22\times3.6$（1M）$=%s%s$（1A）' % (sf(v * 3.6, 3), KHm), r'$22\times3.6$ (1M) $=%s%s$ (1A)' % (sf(v * 3.6, 3), KHm), '1M+1A'),
     P(1, 1, r'汽車有沒有超速？', r'Is the car speeding?', r'有，%s %s 大於 70 %s。' % (sf(v * 3.6, 3), KH, KH), r'Yes, %s %s is greater than 70 %s.' % (sf(v * 3.6, 3), KH, KH), '1'),
     P(1, 1, r'測速槍量度的是汽車的瞬時速率還是平均速率？', r'Does the speed gun measure the instantaneous speed or the average speed of the car?',
       r'瞬時速率（在極短時間內量度）。', r'Instantaneous speed (measured over a very short time).', '1')]))

# SPQ3 易：數電燈柱
gap, n, t = 50, 9, 16
dist = gap * (n - 1)
v = dist / t
Q.append(sq(1,
    r'一名乘客坐在一列沿直線行駛的火車上，路軌旁的電燈柱每隔 50 m 一枝。他量得由經過第 1 枝電燈柱至經過第 9 枝電燈柱共用了 16 s。',
    r'A passenger sits on a train moving along a straight track. Lamp posts are placed every 50 m beside the track. He finds that it takes 16 s from passing the 1st lamp post to passing the 9th lamp post.',
    [P(1, 1, r'火車在這段時間內行駛了多遠？', r'How far does the train travel during this time?',
       r'8 個間距：$8\times50=%d$ m' % dist, r'8 gaps: $8\times50=%d$ m' % dist, '1A'),
     P(2, 2, r'求火車的平均速率，以 %s 表示。' % MS, r'Find the average speed of the train in %s.' % MS,
       r'$\dfrac{%d}{16}$（1M）$=%s%s$（1A）' % (dist, sf(v, 2), MSm), r'$\dfrac{%d}{16}$ (1M) $=%s%s$ (1A)' % (dist, sf(v, 2), MSm), '1M+1A'),
     P(1, 1, r'把 (b) 的答案換算成 %s。' % KH, r'Convert the answer to (b) into %s.' % KH,
       r'$%s\times3.6=%s%s$' % (sf(v, 2), sf(v * 3.6, 2), KHm), r'$%s\times3.6=%s%s$' % (sf(v, 2), sf(v * 3.6, 2), KHm), '1A')]))

# SPQ4 中：吸塵機械人
ts = [0, 10, 20, 30, 40]
xs = [0, 2.5, 5.0, 3.0, 1.0]
v1 = (xs[2] - xs[0]) / 20
v2 = (xs[4] - xs[2]) / 20
dist = 5.0 + 4.0
vs = dist / 40
vv = xs[4] / 40
Q.append(sq(2,
    r'一部吸塵機械人在走廊上沿一條東西方向的直線移動。下表顯示它在不同時間的位置（以起點為參考點，向東為正）。',
    r'A robot vacuum cleaner moves along a straight east-west line in a corridor. The table shows its position at different times (relative to the starting point, east positive).',
    [P(2, 2, r'求機械人在 $t=0$ 至 $t=20$ s 期間的平均速度。', r'Find the average velocity of the robot from $t=0$ to $t=20$ s.',
       r'$\dfrac{5.0-0}{20}$（1M）$=%s%s$，向東（1A）' % (sf(v1, 2), MSm), r'$\dfrac{5.0-0}{20}$ (1M) $=%s%s$, east (1A)' % (sf(v1, 2), MSm), '1M+1A'),
     P(2, 2, r'求機械人在 $t=20$ s 至 $t=40$ s 期間的平均速度。', r'Find the average velocity of the robot from $t=20$ s to $t=40$ s.',
       r'$\dfrac{1.0-5.0}{20}$（1M）$=%s%s$，即 %s %s 向西（1A）' % (sf(v2, 2), MSm, sf(-v2, 2), MS), r'$\dfrac{1.0-5.0}{20}$ (1M) $=%s%s$, i.e. %s %s west (1A)' % (sf(v2, 2), MSm, sf(-v2, 2), MS), '1M+1A'),
     P(2, 3, r'求機械人在 $t=0$ 至 $t=40$ s 期間的平均速率及平均速度。', r'Find the average speed and the average velocity of the robot from $t=0$ to $t=40$ s.',
       r'平均速率 $=\dfrac{5.0+4.0}{40}=%s%s$（1A）；平均速度 $=\dfrac{1.0}{40}=%s%s$，向東（1A）' % (sf(vs, 2), MSm, sf(vv, 2), MSm),
       r'Average speed $=\dfrac{5.0+4.0}{40}=%s%s$ (1A); average velocity $=\dfrac{1.0}{40}=%s%s$ east (1A)' % (sf(vs, 2), MSm, sf(vv, 2), MSm), '1A+1A')],
    **tabs([['時間 / s'] + [str(t) for t in ts], ['位置 / m'] + ['%.1f' % x for x in xs]],
           [['time / s'] + [str(t) for t in ts], ['position / m'] + ['%.1f' % x for x in xs]])))

# SPQ5 中：圓形單車場
r_, laps, t = 50, 2.5, 150
dist = laps * 2 * math.pi * r_
vs = dist / t
vv = 2 * r_ / t
Q.append(sq(2,
    r'一名單車手在一個半徑為 50 m 的圓形單車場上踏單車，由 P 點出發，用 2 分 30 秒踏完 2.5 圈。',
    r'A cyclist rides on a circular cycling track of radius 50 m. Starting from point P, he completes 2.5 laps in 2 min 30 s.',
    [P(2, 2, r'求單車手的平均速率。', r'Find the average speed of the cyclist.',
       r'距離 $=2.5\times2\pi(50)=%s$ m（1M）；平均速率 $=\dfrac{%s}{150}=%s%s$（1A）' % (sf(dist, 3), sf(dist, 3), sf(vs, 3), MSm),
       r'Distance $=2.5\times2\pi(50)=%s$ m (1M); average speed $=\dfrac{%s}{150}=%s%s$ (1A)' % (sf(dist, 3), sf(dist, 3), sf(vs, 3), MSm), '1M+1A'),
     P(2, 2, r'求單車手的平均速度的大小。', r'Find the magnitude of the average velocity of the cyclist.',
       r'2.5 圈後位於 P 的對面，位移 = 直徑 = 100 m（1M）；$\dfrac{100}{150}=%s%s$（1A）' % (sf(vv, 3), MSm),
       r'After 2.5 laps he is opposite P; displacement = diameter = 100 m (1M); $\dfrac{100}{150}=%s%s$ (1A)' % (sf(vv, 3), MSm), '1M+1A'),
     P(1, 2, r'解釋為何平均速率比平均速度的大小大得多。', r'Explain why the average speed is much greater than the magnitude of the average velocity.',
       r'平均速率用所走的總距離（%s m）計算，平均速度用起點至終點的直線位移（100 m）計算。' % sf(dist, 3), r'Average speed uses the total distance travelled (%s m), while average velocity uses the straight-line displacement from start to finish (100 m).' % sf(dist, 3), '1')]))

# SPQ6 中：影片分析 60 fps
fr = [0, 6, 12, 18]
pos = [0, 15.0, 30.0, 45.0]
t = 18 / 60
v = 0.45 / t
Q.append(sq(2,
    r'一名學生用每秒 60 格的影片拍攝一輛在直軌道上行駛的玩具車，影片中軌道旁放有米尺。下表顯示不同格數時玩具車的位置。',
    r'A student films a toy car moving along a straight track using a video at 60 frames per second. A metre rule is placed beside the track. The table shows the position of the toy car in different frames.',
    [P(1, 1, r'由第 0 格至第 18 格經過了多少時間？', r'How much time elapses from frame 0 to frame 18?',
       r'$\dfrac{18}{60}=0.30$ s', r'$\dfrac{18}{60}=0.30$ s', '1A'),
     P(2, 2, r'求玩具車在這段時間內的平均速率。', r'Find the average speed of the toy car during this time.',
       r'$\dfrac{0.450}{0.30}$（1M）$=%s%s$（1A）' % (sf(v, 2), MSm), r'$\dfrac{0.450}{0.30}$ (1M) $=%s%s$ (1A)' % (sf(v, 2), MSm), '1M+1A'),
     P(1, 2, r'為何米尺應放在緊貼玩具車行駛路線的位置，而不是放在離鏡頭較近的地方？', r'Why should the metre rule be placed right next to the path of the toy car, rather than closer to the camera?',
       r'米尺與玩具車與鏡頭的距離相同，影片中的比例才相同，讀數才準確（避免視差／比例誤差）。', r'The rule and the car are then at the same distance from the camera, so they appear on the same scale and the readings are accurate (avoiding parallax / scale error).', '1')],
    **tabs([['格數'] + [str(f) for f in fr], ['位置 / cm'] + ['%.1f' % p for p in pos]],
           [['frame'] + [str(f) for f in fr], ['position / cm'] + ['%.1f' % p for p in pos]])))

# SPQ7 中：游泳計時反應時間
d, tm, r1, r2 = 50, 32.6, 0.20, 0.25
ta = tm + r1 - r2
Q.append(sq(2,
    r'一名教師在泳池邊用秒錶為一名學生的 50 m 游泳計時，秒錶讀數為 32.6 s。教師開始計時的反應時間為 0.20 s，停止計時的反應時間為 0.25 s。',
    r"A teacher at the side of a swimming pool times a student's 50 m swim with a stopwatch. The stopwatch reads 32.6 s. The teacher's reaction time is 0.20 s when starting the stopwatch and 0.25 s when stopping it.",
    [P(2, 2, r'用秒錶讀數計算學生的平均速率。', r'Calculate the average speed of the student using the stopwatch reading.',
       r'$\dfrac{50}{32.6}$（1M）$=%s%s$（1A）' % (sf(d / tm, 3), MSm), r'$\dfrac{50}{32.6}$ (1M) $=%s%s$ (1A)' % (sf(d / tm, 3), MSm), '1M+1A'),
     P(2, 3, r'解釋兩個反應時間如何影響秒錶讀數。', r'Explain how the two reaction times affect the stopwatch reading.',
       r'開始計時遲了 0.20 s，令讀數偏小 0.20 s（1）；停止計時遲了 0.25 s，令讀數偏大 0.25 s（1）。',
       r'Starting 0.20 s late makes the reading 0.20 s too small (1); stopping 0.25 s late makes the reading 0.25 s too large (1).', '1+1'),
     P(1, 2, r'求學生的實際平均速率。', r'Find the actual average speed of the student.',
       r'實際時間 $=32.6+0.20-0.25=%s$ s；$\dfrac{50}{%s}=%s%s$' % (dp(ta, 2), dp(ta, 2), sf(d / ta, 3), MSm),
       r'Actual time $=32.6+0.20-0.25=%s$ s; $\dfrac{50}{%s}=%s%s$' % (dp(ta, 2), dp(ta, 2), sf(d / ta, 3), MSm), '1A')]))
assert sf(d / ta, 3) != sf(d / tm, 3)

# SPQ8 中：公路連停站
v1 = (30.0 - 12.0) / 0.25
vall = (44.0 - 12.0) / (40 / 60)
Q.append(sq(2,
    r'一輛汽車沿一條直公路行駛。下表顯示汽車在不同時間經過的里程標記（km）。汽車在 10:15 至 10:25 停在休息站。',
    r'A car travels along a straight highway. The table shows the kilometre markers (km) the car passes at different times. The car stops at a rest area from 10:15 to 10:25.',
    [P(2, 2, r'求汽車在 10:00 至 10:15 期間的平均速率（以 %s 表示）。' % KH, r'Find the average speed of the car from 10:00 to 10:15 (in %s).' % KH,
       r'$\dfrac{30.0-12.0}{0.25}$（1M）$=%s%s$（1A）' % (sf(v1, 2), KHm), r'$\dfrac{30.0-12.0}{0.25}$ (1M) $=%s%s$ (1A)' % (sf(v1, 2), KHm), '1M+1A'),
     P(2, 2, r'求汽車在 10:00 至 10:40 期間的平均速率。', r'Find the average speed of the car from 10:00 to 10:40.',
       r'$\dfrac{44.0-12.0}{40/60}$（1M）$=%s%s$（1A）' % (sf(vall, 2), KHm), r'$\dfrac{44.0-12.0}{40/60}$ (1M) $=%s%s$ (1A)' % (sf(vall, 2), KHm), '1M+1A'),
     P(1, 2, r'解釋為何 (b) 的答案比 (a) 的答案小得多。', r'Explain why the answer to (b) is much smaller than that to (a).',
       r'(b) 的時間包括停車的 10 分鐘，期間沒有移動但時間仍要計算。', r'The time in (b) includes the 10-minute stop, during which the car does not move but the time still counts.', '1')],
    **tabs([['時間', '10:00', '10:15', '10:25', '10:40'], ['里程標記 / km', '12.0', '30.0', '30.0', '44.0']],
           [['time', '10:00', '10:15', '10:25', '10:40'], ['marker / km', '12.0', '30.0', '30.0', '44.0']])))

# SPQ9 難：玩具火車圈速
C, laps_t, vtar = 3.0, [4.2, 4.0, 3.8], 0.80
vl = [C / t for t in laps_t]
v3 = 3 * C / sum(laps_t)
t4 = 4 * C / vtar - sum(laps_t)
Q.append(sq(3,
    r'一列玩具火車在一條周長為 3.0 m 的圓形路軌上行駛。一名學生用秒錶的分段計時功能記錄每圈所需時間：第 1 圈 4.2 s、第 2 圈 4.0 s、第 3 圈 3.8 s。',
    r'A toy train runs on a circular track of circumference 3.0 m. A student uses the lap function of a stopwatch to record the time for each lap: lap 1 4.2 s, lap 2 4.0 s, lap 3 3.8 s.',
    [P(2, 2, r'求火車在首 3 圈的平均速率。', r'Find the average speed of the train for the first 3 laps.',
       r'$\dfrac{3\times3.0}{4.2+4.0+3.8}$（1M）$=%s%s$（1A）' % (sf(v3, 2), MSm), r'$\dfrac{3\times3.0}{4.2+4.0+3.8}$ (1M) $=%s%s$ (1A)' % (sf(v3, 2), MSm), '1M+1A'),
     P(1, 2, r'火車在首 3 圈的平均速度是多少？解釋你的答案。', r'What is the average velocity of the train for the first 3 laps? Explain your answer.',
       r'零，因為火車回到起點，位移為零。', r'Zero, because the train returns to its starting point, so the displacement is zero.', '1'),
     P(3, 3, r'若要火車在首 4 圈的平均速率為 0.80 %s，第 4 圈所需時間應是多少？' % MS, r'If the average speed of the train for the first 4 laps is to be 0.80 %s, what should the time for lap 4 be?' % MS,
       r'4 圈總時間 $=\dfrac{4\times3.0}{0.80}=15$ s（1M）；首 3 圈用了 12.0 s（1M）；第 4 圈 $=15-12.0=%s$ s（1A）' % (sf(t4, 2)),
       r'Total time for 4 laps $=\dfrac{4\times3.0}{0.80}=15$ s (1M); first 3 laps took 12.0 s (1M); lap 4 $=15-12.0=%s$ s (1A)' % (sf(t4, 2)), '1M+1M+1A')]))

# SPQ10 難：運動感應器來回球
v_out, t_out, v_back = 0.50, 3.0, 0.30
x3 = v_out * t_out
tret = x3 / v_back
T8 = t_out + tret
vs8 = 2 * x3 / T8
x6 = x3 - v_back * 3.0
vv6 = x6 / 6.0
Q.append(sq(3,
    r'一個小球在運動感應器前方沿直線運動，離開感應器的方向為正。小球由感應器前的 O 點出發，以 0.50 %s 的勻速率離開感應器 3.0 s，然後被一塊擋板彈回，以 0.30 %s 的勻速率返回（彈回所需時間可略去）。' % (MS, MS),
    r'A small ball moves in a straight line in front of a motion sensor; the direction away from the sensor is positive. The ball starts from point O in front of the sensor, moves away at a uniform speed of 0.50 %s for 3.0 s, then rebounds from a barrier and returns at a uniform speed of 0.30 %s (the time for rebounding is negligible).' % (MS, MS),
    [P(1, 1, r'在 $t=3.0$ s 時，小球離 O 點多遠？', r'How far is the ball from O at $t=3.0$ s?',
       r'$0.50\times3.0=%s$ m' % sf(x3, 2), r'$0.50\times3.0=%s$ m' % sf(x3, 2), '1A'),
     P(2, 2, r'在甚麼時刻，小球由出發起計的平均速度為零？', r'At what time is the average velocity of the ball since the start zero?',
       r'回到 O 點時位移為零：返回需 $\dfrac{1.5}{0.30}=5.0$ s（1M）；$t=3.0+5.0=%s$ s（1A）' % sf(T8, 2), r'Displacement is zero when it returns to O: returning takes $\dfrac{1.5}{0.30}=5.0$ s (1M); $t=3.0+5.0=%s$ s (1A)' % sf(T8, 2), '1M+1A'),
     P(2, 2, r'求小球在 $t=0$ 至 (b) 所求時刻期間的平均速率。', r'Find the average speed of the ball from $t=0$ to the time found in (b).',
       r'$\dfrac{1.5+1.5}{8.0}$（1M）$=%s%s$（1A）' % (sf(vs8, 2), MSm), r'$\dfrac{1.5+1.5}{8.0}$ (1M) $=%s%s$ (1A)' % (sf(vs8, 2), MSm), '1M+1A'),
     P(2, 2, r'求小球在 $t=0$ 至 $t=6.0$ s 期間的平均速度。', r'Find the average velocity of the ball from $t=0$ to $t=6.0$ s.',
       r'$t=6.0$ s 時位置 $=1.5-0.30\times3.0=%s$ m（1M）；平均速度 $=\dfrac{%s}{6.0}=%s%s$，離開感應器（1A）' % (sf(x6, 1), sf(x6, 1), sf(vv6, 2), MSm),
       r'Position at $t=6.0$ s $=1.5-0.30\times3.0=%s$ m (1M); average velocity $=\dfrac{%s}{6.0}=%s%s$, away from the sensor (1A)' % (sf(x6, 1), sf(x6, 1), sf(vv6, 2), MSm), '1M+1A')]))

# =====================================================================
# S：短計算
# =====================================================================
T = 'timer'
# S1 易
n, L_ = 16, 12.8
v = L_ / 100 / (n * 0.02)
Q.append(s(1, 2, 3,
    r'打點計時器的頻率為 50 Hz。紙帶上 P、Q 兩點之間有 16 個點間隔，P 和 Q 相距 12.8 cm。求紙帶由 P 至 Q 的平均速率。',
    r'A ticker-tape timer has a frequency of 50 Hz. There are 16 dot intervals between dots P and Q on a tape, and P and Q are 12.8 cm apart. Find the average speed of the tape from P to Q.',
    r'$t=16\times0.02=0.32$ s（1M）；$v=\dfrac{0.128}{0.32}=%s%s$（1A）' % (sf(v, 2), MSm),
    r'$t=16\times0.02=0.32$ s (1M); $v=\dfrac{0.128}{0.32}=%s%s$ (1A)' % (sf(v, 2), MSm)))

# S2 易
v = 0.025 / 0.050
Q.append(s(1, 2, 3,
    r'一張長 2.5 cm 的卡紙裝在小車上，小車通過光閘時，卡紙遮擋光束 0.050 s。求小車通過光閘時的速率。',
    r'A card of length 2.5 cm is mounted on a trolley. As the trolley passes a light gate, the card blocks the beam for 0.050 s. Find the speed of the trolley as it passes the light gate.',
    r'$v=\dfrac{0.025}{0.050}$（1M）$=%s%s$（1A）' % (sf(v, 2), MSm),
    r'$v=\dfrac{0.025}{0.050}$ (1M) $=%s%s$ (1A)' % (sf(v, 2), MSm),
    **figs(gatefig, card='2.5 cm', disp='0.050 s')))

# S3 易
v = 0.060 * 20
Q.append(s(1, 2, 3,
    r'一個滾動中小球的頻閃照片以 20 Hz 拍攝，相鄰兩個影像相隔 6.0 cm。求小球的速率。',
    r'A stroboscopic photograph of a rolling ball is taken at 20 Hz. Adjacent images are 6.0 cm apart. Find the speed of the ball.',
    r'$t=\dfrac{1}{20}=0.05$ s（1M）；$v=\dfrac{0.060}{0.05}=%s%s$（1A）' % (sf(v, 2), MSm),
    r'$t=\dfrac{1}{20}=0.05$ s (1M); $v=\dfrac{0.060}{0.05}=%s%s$ (1A)' % (sf(v, 2), MSm)))

# S4 易：圖中紙帶 10 間隔
xs = [0.5 + 0.84 * i for i in range(11)]
v = 0.084 / 0.20
Q.append(s(1, 2, 3,
    r'打點計時器的頻率為 50 Hz。下圖顯示一段紙帶，圖中標示了第一點至最後一點的距離。求紙帶在這段時間內的平均速率。',
    r'A ticker-tape timer has a frequency of 50 Hz. The figure shows a section of tape; the distance from the first dot to the last dot is marked. Find the average speed of the tape during this time.',
    r'10 個間隔，$t=10\times0.02=0.20$ s（1M）；$v=\dfrac{0.084}{0.20}=%s%s$（1A）' % (sf(v, 2), MSm),
    r'10 intervals, $t=10\times0.02=0.20$ s (1M); $v=\dfrac{0.084}{0.20}=%s%s$ (1A)' % (sf(v, 2), MSm),
    **figs(tape, xs, 1.0, dims=[(0, 10, '8.4 cm')])))

# S5 中
v, L_ = 0.35, 0.280
nint = L_ / (v * 0.02)
assert abs(nint - 40) < 1e-9
Q.append(s(2, 3, 4,
    r'一輛小車以 0.35 %s 的勻速率拉着紙帶通過頻率為 50 Hz 的打點計時器。一段由第一點至最後一點長 28.0 cm 的紙帶上共有多少點？' % MS,
    r'A trolley moving at a uniform speed of 0.35 %s pulls a tape through a ticker-tape timer of frequency 50 Hz. How many dots are there on a section of tape 28.0 cm long, from the first dot to the last dot?' % MS,
    r'$t=\dfrac{0.280}{0.35}=0.80$ s（1M）；間隔數目 $=\dfrac{0.80}{0.02}=40$（1M）；點數 $=41$（1A）',
    r'$t=\dfrac{0.280}{0.35}=0.80$ s (1M); number of intervals $=\dfrac{0.80}{0.02}=40$ (1M); number of dots $=41$ (1A)'))

# S6 中
d, t = 1.20, 0.75
v = d / t
Q.append(s(2, 3, 4,
    r'兩個光閘相距 1.20 m。一輛玩具車上的卡紙由開始遮擋第一個光閘至開始遮擋第二個光閘相隔 0.75 s。求玩具車在兩光閘之間的平均速率，分別以 %s 及 %s 表示。' % (MS, KH),
    r'Two light gates are 1.20 m apart. The card on a toy car starts to block the second gate 0.75 s after it starts to block the first gate. Find the average speed of the toy car between the two gates, in %s and in %s.' % (MS, KH),
    r'$v=\dfrac{1.20}{0.75}$（1M）$=%s%s$（1A）$=%s\times3.6=%s%s$（1A）' % (sf(v, 2), MSm, sf(v, 2), sf(v * 3.6, 3), KHm),
    r'$v=\dfrac{1.20}{0.75}$ (1M) $=%s%s$ (1A) $=%s\times3.6=%s%s$ (1A)' % (sf(v, 2), MSm, sf(v, 2), sf(v * 3.6, 3), KHm)))

# S7 中
v, d = 1.8, 0.12
f = v / d
Q.append(s(2, 2, 3,
    r'一個小球以 1.8 %s 的勻速率滾動。在它的頻閃照片中，相鄰影像相隔 12 cm。求閃光頻率。' % MS,
    r'A ball rolls at a uniform speed of 1.8 %s. In its stroboscopic photograph, adjacent images are 12 cm apart. Find the flash frequency.' % MS,
    r'$t=\dfrac{0.12}{1.8}=%s$ s（1M）；$f=\dfrac{1}{t}=%s$ Hz（1A）' % (sf(d / v, 3), sf(f, 2)),
    r'$t=\dfrac{0.12}{1.8}=%s$ s (1M); $f=\dfrac{1}{t}=%s$ Hz (1A)' % (sf(d / v, 3), sf(f, 2))))

# S8 中
x0, x1, t = 1.80, 0.60, 2.4
vv = (x1 - x0) / t
Q.append(s(2, 2, 3,
    r'運動感應器量得一輛小車與感應器的距離在 2.4 s 內由 1.80 m 變為 0.60 m，小車沿直線運動。以離開感應器的方向為正，求小車在這段時間內的平均速度。',
    r'A motion sensor finds that the distance of a trolley from the sensor changes from 1.80 m to 0.60 m in 2.4 s; the trolley moves in a straight line. Taking the direction away from the sensor as positive, find the average velocity of the trolley during this time.',
    r'$v=\dfrac{0.60-1.80}{2.4}$（1M）$=%s%s$，即向感應器移動（1A）' % (sf(vv, 2), MSm),
    r'$v=\dfrac{0.60-1.80}{2.4}$ (1M) $=%s%s$, i.e. towards the sensor (1A)' % (sf(vv, 2), MSm)))

# S9 中
gaps = [1.0, 1.15, 1.45, 1.7]
xs = [0.5]
for d_ in gaps:
    xs.append(xs[-1] + d_)
dKM = xs[3] - xs[1]
v = dKM / 100 / 0.04
Q.append(s(2, 2, 3,
    r'打點計時器的頻率為 50 Hz。在下圖的紙帶上，J、K、L 是三個相鄰的點，J 和 L 相距 %s cm。估計打出 K 時紙帶的瞬時速率。' % g(dKM),
    r'A ticker-tape timer has a frequency of 50 Hz. On the tape shown, J, K and L are three adjacent dots, and J and L are %s cm apart. Estimate the instantaneous speed of the tape when K is printed.' % g(dKM),
    r'J 至 L 有 2 個間隔，$t=0.04$ s（1M）；$v\approx\dfrac{%s}{0.04}=%s%s$（1A）' % (g(dKM / 100), sf(v, 2), MSm),
    r'J to L is 2 intervals, $t=0.04$ s (1M); $v\approx\dfrac{%s}{0.04}=%s%s$ (1A)' % (g(dKM / 100), sf(v, 2), MSm),
    **figs(tape, xs, 1.0, labels={1: 'J', 2: 'K', 3: 'L'}, dims=[(1, 3, '%s cm' % g(dKM))])))

# S10 中
v, t = 0.80, 0.060
l_ = v * t
Q.append(s(2, 2, 3,
    r'一輛小車以 0.80 %s 的速率通過光閘，小車上的卡紙遮擋光束 0.060 s。求卡紙的長度。' % MS,
    r'A trolley passes a light gate at a speed of 0.80 %s, and the card on the trolley blocks the beam for 0.060 s. Find the length of the card.' % MS,
    r'$l=vt=0.80\times0.060$（1M）$=%s$ m $=%s$ cm（1A）' % (sf(l_, 2), sf(l_ * 100, 2)),
    r'$l=vt=0.80\times0.060$ (1M) $=%s$ m $=%s$ cm (1A)' % (sf(l_, 2), sf(l_ * 100, 2))))

# S11 難
k, dph, f = 20, 0.75, 25
v = dph * k / 100 * f
Q.append(s(3, 3, 4,
    r'一張頻閃照片的大小是實物的 $\dfrac{1}{20}$，閃光頻率為 25 Hz。照片上一輛單車相鄰兩個影像相隔 0.75 cm。求單車的速率。',
    r'A stroboscopic photograph is $\dfrac{1}{20}$ of the actual size, and the flash frequency is 25 Hz. On the photograph, adjacent images of a bicycle are 0.75 cm apart. Find the speed of the bicycle.',
    r'實際距離 $=0.75\times20=15$ cm（1M）；$t=\dfrac{1}{25}=0.04$ s（1M）；$v=\dfrac{0.15}{0.04}=%s%s$（1A）' % (sf(v, 2), MSm),
    r'Actual distance $=0.75\times20=15$ cm (1M); $t=\dfrac{1}{25}=0.04$ s (1M); $v=\dfrac{0.15}{0.04}=%s%s$ (1A)' % (sf(v, 2), MSm)))

# S12 難
hs3, vav = [3.0, 4.0, 5.0], 0.45
h4 = vav * 0.40 * 100 - sum(hs3)
Q.append(s(3, 3, 4,
    r'一條紙帶由頻率為 50 Hz 的打點計時器打出，每 5 個點間隔剪成一段。首三段的長度分別為 3.0 cm、4.0 cm 和 5.0 cm。若紙帶在首四段的平均速率為 0.45 %s，第四段有多長？' % MS,
    r'A tape from a ticker-tape timer of frequency 50 Hz is cut into strips of 5 dot intervals each. The first three strips are 3.0 cm, 4.0 cm and 5.0 cm long. If the average speed of the tape over the first four strips is 0.45 %s, how long is the fourth strip?' % MS,
    r'四段時間 $=4\times0.10=0.40$ s（1M）；總長 $=0.45\times0.40=0.18$ m $=18$ cm（1M）；第四段 $=18-12.0=%s$ cm（1A）' % sf(h4, 2),
    r'Time for four strips $=4\times0.10=0.40$ s (1M); total length $=0.45\times0.40=0.18$ m $=18$ cm (1M); fourth strip $=18-12.0=%s$ cm (1A)' % sf(h4, 2)))

# S13 難
v1, t1, t2 = 0.60, 0.040, 0.030
a_ = v1 * t1
v2 = a_ / t2
Q.append(s(3, 3, 4,
    r'一輛小車上裝有一張雙片卡紙，兩片不透光部分長度相同。小車通過光閘時，第一片遮擋光束 0.040 s，第二片遮擋光束 0.030 s。已知第一片通過時小車的速率為 0.60 %s，求每片卡紙的長度及第二片通過時小車的速率。' % MS,
    r'A double-flag card with two opaque flags of equal length is mounted on a trolley. As the trolley passes a light gate, the first flag blocks the beam for 0.040 s and the second flag for 0.030 s. Given that the speed of the trolley is 0.60 %s when the first flag passes, find the length of each flag and the speed of the trolley when the second flag passes.' % MS,
    r'長度 $=0.60\times0.040=%s$ m $=%s$ cm（1M+1A）；$v_2=\dfrac{%s}{0.030}=%s%s$（1A）' % (sf(a_, 2), sf(a_ * 100, 2), sf(a_, 2), sf(v2, 2), MSm),
    r'Length $=0.60\times0.040=%s$ m $=%s$ cm (1M+1A); $v_2=\dfrac{%s}{0.030}=%s%s$ (1A)' % (sf(a_, 2), sf(a_ * 100, 2), sf(a_, 2), sf(v2, 2), MSm)))

T = 'speed'
# S14 易
v = 90 / 3.6
Q.append(s(1, 2, 3,
    r'一輛汽車以 90 %s 的勻速率行駛。它行駛 500 m 需時多久？' % KH,
    r'A car travels at a uniform speed of 90 %s. How long does it take to travel 500 m?' % KH,
    r'$90\text{ km h}^{-1}=25%s$（1M）；$t=\dfrac{500}{25}=20$ s（1A）' % MSm,
    r'$90\text{ km h}^{-1}=25%s$ (1M); $t=\dfrac{500}{25}=20$ s (1A)' % MSm))

# S15 易
mmh = 0.50 * 1000 / 24
Q.append(s(1, 2, 3,
    r'一條冰川每日向下移動 0.50 m。求冰川的平均速率，以 mm h$^{-1}$ 表示。',
    r'A glacier moves 0.50 m downhill every day. Find the average speed of the glacier in mm h$^{-1}$.',
    r'$\dfrac{0.50\times1000\text{ mm}}{24\text{ h}}$（1M）$=%s$ mm h$^{-1}$（1A）' % sf(mmh, 3),
    r'$\dfrac{0.50\times1000\text{ mm}}{24\text{ h}}$ (1M) $=%s$ mm h$^{-1}$ (1A)' % sf(mmh, 3)))

# S16 中
xa, xb, xc = -0.40, 0.80, 0.20
vs = ((xb - xa) + (xb - xc)) / 3.0
vv = (xc - xa) / 3.0
Q.append(s(2, 3, 4,
    r'一輛小車在氣墊導軌上沿直線運動，向右為正。它用 2.0 s 由 $x=-0.40$ m 移至 $x=+0.80$ m，再用 1.0 s 移回 $x=+0.20$ m。求小車在這 3.0 s 內的平均速率及平均速度。',
    r'A glider moves in a straight line on an air track, with rightwards positive. It moves from $x=-0.40$ m to $x=+0.80$ m in 2.0 s, then back to $x=+0.20$ m in 1.0 s. Find its average speed and average velocity during these 3.0 s.',
    r'距離 $=1.20+0.60=1.80$ m，平均速率 $=\dfrac{1.80}{3.0}=%s%s$（1M+1A）；平均速度 $=\dfrac{0.20-(-0.40)}{3.0}=+%s%s$（向右）（1A）' % (sf(vs, 2), MSm, sf(vv, 2), MSm),
    r'Distance $=1.20+0.60=1.80$ m, average speed $=\dfrac{1.80}{3.0}=%s%s$ (1M+1A); average velocity $=\dfrac{0.20-(-0.40)}{3.0}=+%s%s$ (to the right) (1A)' % (sf(vs, 2), MSm, sf(vv, 2), MSm)))

# S17 中
d = 72 * 2.5 / 60
Q.append(s(2, 2, 3,
    r'一輛汽車的速率計讀數在 2.5 分鐘內一直保持 72 %s。汽車在這段時間內行駛了多少 km？' % KH,
    r'The speedometer reading of a car stays at 72 %s for 2.5 minutes. How many km does the car travel during this time?' % KH,
    r'$t=\dfrac{2.5}{60}$ h（1M）；$d=72\times\dfrac{2.5}{60}=%s$ km（1A）' % sf(d, 2),
    r'$t=\dfrac{2.5}{60}$ h (1M); $d=72\times\dfrac{2.5}{60}=%s$ km (1A)' % sf(d, 2)))

# S18 中
fps, nfr, gap = 30, 36, 30
t = nfr / fps
v = gap / t
Q.append(s(2, 3, 4,
    r'一部每秒拍攝 30 格的行車記錄儀拍到前方一輛汽車由經過一枝燈柱至經過下一枝燈柱共經過 36 格。兩枝燈柱相距 30 m。求該汽車的平均速率，以 %s 表示。' % KH,
    r'A dashboard camera recording at 30 frames per second shows that a car ahead takes 36 frames to go from one lamp post to the next. The lamp posts are 30 m apart. Find the average speed of that car in %s.' % KH,
    r'$t=\dfrac{36}{30}=1.2$ s（1M）；$v=\dfrac{30}{1.2}=%s%s$（1M）$=%s%s$（1A）' % (sf(v, 2), MSm, sf(v * 3.6, 2), KHm),
    r'$t=\dfrac{36}{30}=1.2$ s (1M); $v=\dfrac{30}{1.2}=%s%s$ (1M) $=%s%s$ (1A)' % (sf(v, 2), MSm, sf(v * 3.6, 2), KHm)))

# S19 中
t = 13 * 60 + 20
v = 5000 / t
Q.append(s(2, 2, 3,
    r'一名長跑手用 13 分 20 秒跑完 5000 m。求他的平均速率，以 %s 表示。' % KH,
    r'A long-distance runner finishes 5000 m in 13 min 20 s. Find his average speed in %s.' % KH,
    r'$\dfrac{5000}{800}=%s%s$（1M）$=%s%s$（1A）' % (sf(v, 3), MSm, sf(v * 3.6, 3), KHm),
    r'$\dfrac{5000}{800}=%s%s$ (1M) $=%s%s$ (1A)' % (sf(v, 3), MSm, sf(v * 3.6, 3), KHm)))

# S20 難
L_, v, t = 1.6, 0.80, 5.0
dist = v * t
pos = dist - 2 * L_
vv = pos / t
assert abs(pos - 0.8) < 1e-9
Q.append(s(3, 3, 4,
    r'一個小球在相距 1.6 m 的兩面牆 A 和 B 之間的直線上來回滾動，速率一直保持 0.80 %s（小球大小及反彈時間可略去）。小球由 A 出發，求它在 5.0 s 內的平均速度。' % MS,
    r'A small ball rolls to and fro along a straight line between two walls A and B, 1.6 m apart, at a constant speed of 0.80 %s (the size of the ball and the rebound time are negligible). The ball starts from A. Find its average velocity in 5.0 s.' % MS,
    r'距離 $=0.80\times5.0=4.0$ m（1M）；A→B→A 共 3.2 m，再向 B 移動 0.80 m，位移 $=0.80$ m 向 B（1M）；平均速度 $=\dfrac{0.80}{5.0}=%s%s$，方向由 A 指向 B（1A）' % (sf(vv, 2), MSm),
    r'Distance $=0.80\times5.0=4.0$ m (1M); A→B→A is 3.2 m, then 0.80 m towards B, so displacement $=0.80$ m towards B (1M); average velocity $=\dfrac{0.80}{5.0}=%s%s$, from A towards B (1A)' % (sf(vv, 2), MSm)))


def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    c = Counter((q['topic'], q['kind']) for q in Q)
    assert c == Counter({('timer', 'MC'): 33, ('timer', 'SQ'): 20, ('timer', 'S'): 13,
                         ('speed', 'MC'): 17, ('speed', 'SQ'): 10, ('speed', 'S'): 7}), c
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= ans[x] <= 15 for x in 'ABCD'), ans


_selfcheck()

