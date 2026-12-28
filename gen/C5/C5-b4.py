# C5 新題 批次 C5-b4：波的干涉（interf）及腹線與節線（pattern）
# 重點：程差計算、腹線節線作圖
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'interf': {'zh': '波的干涉', 'en': 'Interference of waves'},
          'pattern': {'zh': '腹線與節線', 'en': 'Antinodal and nodal lines'}}
T = 'interf'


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


def fx(x, d=1):
    """固定 d 位小數（四捨五入）。"""
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (d, v)


def lm(k):
    """k 個波長 → 文字，例如 2.5 → '2.5\\lambda'，1 → '\\lambda'，0 → '0'。"""
    if abs(k) < 1e-9:
        return '0'
    if abs(k - 1) < 1e-9:
        return r'\lambda'
    if abs(k - round(k)) < 1e-9:
        return r'%d\lambda' % round(k)
    return r'%s\lambda' % fx(k, 1)


def isint(x):
    return abs(x - round(x)) < 1e-9


def ishalf(x):
    return abs(x - math.floor(x) - 0.5) < 1e-9


def n_anti(dl, anti=False):
    """波源相距 dl 個波長時穿過 S1S2 的腹線數目（dl 不可剛好是整數或半整數）。"""
    if anti:
        return sum(1 for k in range(-50, 50) if abs(k + 0.5) < dl)
    return sum(1 for k in range(-50, 50) if abs(k) < dl)


def n_node(dl, anti=False):
    return n_anti(dl, not anti)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def hyp(c, D, H):
    """S1=(-c,0)、S2=(c,0)，程差 D = S1P - S2P 的曲線（y>=0）座標（以 λ 為單位）。"""
    if abs(D) < 1e-9:
        return [(0.0, 0.0), (0.0, H)]
    a = abs(D) / 2
    b = math.sqrt(c * c - a * a)
    tmax = math.asinh(H / b)
    sg = 1 if D > 0 else -1
    return [(sg * a * math.cosh(tmax * i / 40), b * math.sinh(tmax * i / 40)) for i in range(41)]


def wf(L, c, W=4.2, H=4.6, s=0.62, pts=(), curves=(), anti=False, kmax=None):
    """兩點波源俯視圖：S1=(-c,0)、S2=(c,0)（以 λ 為單位）；實線＝波峰，虛線＝波谷。
    pts: [(標籤, r1, r2, anchor)]（r 以 λ 計）；curves: [(程差, 標籤, 'solid'/'dashed')]。
    anti=True 時 S2 與 S1 反相。"""
    b = PIC + r'\draw[gray] (%.3f,0) rectangle (%.3f,%.3f);' % (-W * s, W * s, H * s)
    b += r'\begin{scope}\clip (%.3f,0) rectangle (%.3f,%.3f);' % (-W * s, W * s, H * s)
    rmax = math.hypot(W + c, H) + 0.3
    if kmax:
        rmax = min(rmax, kmax + 0.05)
    for i, x0 in ((1, -c), (2, c)):
        sh = 0.5 if (anti and i == 2) else 0.0
        k = 1
        while k - sh <= rmax:
            r = k - sh
            if r > 0.05:
                b += r'\draw[line width=0.45pt] (%.3f,0) circle (%.3f);' % (x0 * s, r * s)
            rt = k - 0.5 - sh if sh == 0 else k - 1.0
            if rt > 0.05 and rt <= rmax:
                b += r'\draw[line width=0.4pt,dashed,dash pattern=on 2pt off 1.6pt] (%.3f,0) circle (%.3f);' % (x0 * s, rt * s)
            k += 1
    for D, lab, sty in curves:
        p = hyp(c, D, H + 0.2)
        b += r'\draw[line width=1.5pt%s] plot coordinates {%s};' % (
            ',dash pattern=on 4pt off 2.5pt' if sty == 'dashed' else '',
            ' '.join('(%.3f,%.3f)' % (x * s, y * s) for x, y in p))
    b += r'\end{scope}'
    for D, lab, sty in curves:
        if not lab:
            continue
        p = hyp(c, D, H)
        x, y = p[-1]
        if abs(x) <= W:
            b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x * s, H * s, lab)
        else:
            q = [pt for pt in hyp(c, D, 60) if abs(pt[0]) <= W][-1]
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % ('right' if x > 0 else 'left', math.copysign(W, x) * s, q[1] * s, lab)
    b += r'\fill (%.3f,0) circle (2.2pt) node[below,inner sep=3pt] {S$_1$};' % (-c * s)
    b += r'\fill (%.3f,0) circle (2.2pt) node[below,inner sep=3pt] {S$_2$};' % (c * s)
    for lab, r1, r2, anc in pts:
        x = (r1 * r1 - r2 * r2) / (4 * c)
        y = math.sqrt(max(r1 * r1 - (x + c) ** 2, 0))
        assert 0.15 < y < H - 0.1 and abs(x) < W - 0.1, (lab, x, y)
        b += r'\fill[white] (%.3f,%.3f) circle (3.2pt); \fill (%.3f,%.3f) circle (2.0pt);' % (x * s, y * s, x * s, y * s)
        b += r'\node[%s,fill=white,inner sep=1.2pt,font=\small\bfseries] at (%.3f,%.3f) {%s};' % (anc, x * s, y * s, lab)
    return b + END


def grid(nx, ny, pts, q=0.5):
    """正方形方格（每格 q cm 圖上長度）；pts: [(標籤, x, y, anchor, 'src'/'pt')]。"""
    b = PIC + r'\draw[gray!70,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (q, nx * q, ny * q)
    for lab, x, y, anc, kind in pts:
        b += r'\node[%s,inner sep=3.5pt] at (%.3f,%.3f) {%s};' % (anc, x * q, y * q, lab)
    for lab, x, y, anc, kind in pts:
        r = '2.6pt' if kind == 'src' else '2.0pt'
        b += r'\fill (%.3f,%.3f) circle (%s);' % (x * q, y * q, r)
    return b + END


SPK = {'zh': {'gen': '訊號產生器', 'walk': '行走路線'}, 'en': {'gen': 'signal\\\\generator', 'walk': 'path walked'}}


def spk(L, dlab=None, Dlab=None, pts=(('O', 0.0),), anti=False):
    """兩個揚聲器 A、B 接到同一部訊號產生器；學生沿 XY 行走。pts: [(標籤, y)]，y 在 -1.9..1.9。"""
    t = SPK[L]
    b = PIC + r'\draw[thick] (0,-0.45) rectangle (1.7,0.45); \node[align=center,font=\footnotesize] at (0.85,0) {%s};' % t['gen']
    for nm, y in (('A', 1.0), ('B', -1.0)):
        b += r'\draw[thick,fill=white] (2.75,%.2f) rectangle (2.95,%.2f);' % (y - 0.18, y + 0.18)
        b += r'\draw[thick] (2.95,%.2f) -- (3.25,%.2f) -- (3.25,%.2f) -- (2.95,%.2f);' % (y + 0.18, y + 0.42, y - 0.42, y - 0.18)
        b += r'\node[left,inner sep=2pt] at (2.72,%.2f) {%s};' % (y + 0.3, nm)
    b += r'\draw (1.7,0.2) -- (2.2,0.2) -- (2.2,1.05) -- (2.75,1.05);'
    b += r'\draw (1.7,0.1) -- (2.35,0.1) -- (2.35,0.95) -- (2.75,0.95);'
    b += r'\draw (1.7,-0.2) -- (2.2,-0.2) -- (2.2,-1.05) -- (2.75,-1.05);'
    b += r'\draw (1.7,-0.1) -- (2.35,-0.1) -- (2.35,-0.95) -- (2.75,-0.95);'
    b += r'\draw[dashed,gray] (3.25,0) -- (8.2,0);'
    b += r'\draw[thick] (8.2,-2.1) -- (8.2,2.1); \node[above] at (8.2,2.1) {X}; \node[below] at (8.2,-2.1) {Y};'
    b += r'\node[right,font=\footnotesize] at (8.25,-1.75) {%s};' % t['walk']
    for lab, y in pts:
        b += r'\fill (8.2,%.3f) circle (2pt); \node[right,inner sep=3pt] at (8.2,%.3f) {%s};' % (y, y, lab)
    if dlab:
        b += r'\draw[gray] (3.25,1.0) -- (3.85,1.0) (3.25,-1.0) -- (3.85,-1.0);'
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (3.7,-1.0) -- (3.7,1.0); \node[right,inner sep=2pt] at (3.75,0.35) {%s};' % dlab
    if Dlab:
        b += r'\draw[gray] (3.1,-1.5) -- (3.1,-2.85) (8.2,-2.5) -- (8.2,-2.85);'
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (3.1,-2.75) -- (8.2,-2.75) node[midway,below,inner sep=2pt] {%s};' % Dlab
    return b + END


def dist(d, items, unit='cm', s=None, n=3):
    """S1 在上、S2 在下，相距 d；items: [(標籤, r1, r2, 'above'/'below' 給 S1 線標籤)]。按比例。"""
    rm = max(max(r1, r2) for _, r1, r2 in items)
    s = s or 6.0 / rm
    b = PIC
    y1, y2 = d / 2 * s, -d / 2 * s
    b += r'\fill (0,%.3f) circle (2.2pt) node[left,inner sep=3pt] {S$_1$};' % y1
    b += r'\fill (0,%.3f) circle (2.2pt) node[left,inner sep=3pt] {S$_2$};' % y2
    for lab, r1, r2 in items:
        # 以 S1=(0,d/2)、S2=(0,-d/2) 求交點（x>0）
        yy = (r2 * r2 - r1 * r1) / (2 * d)
        xx = math.sqrt(r1 * r1 - (yy - d / 2) ** 2)
        X, Y = xx * s, yy * s
        b += r'\draw (0,%.3f) -- (%.3f,%.3f) node[pos=0.55,above,sloped,inner sep=2pt] {%s %s};' % (y1, X, Y, sf(r1, n), unit)
        b += r'\draw (0,%.3f) -- (%.3f,%.3f) node[pos=0.55,below,sloped,inner sep=2pt] {%s %s};' % (y2, X, Y, sf(r2, n), unit)
        b += r'\fill (%.3f,%.3f) circle (2pt) node[right,inner sep=3pt] {%s};' % (X, Y, lab)
    return b + END


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


def graphs(L, A1, A2, anti=True):
    """兩幅位移－時間圖：由 S1 及 S2 傳到 P 的波（週期 0.20 s）。"""
    lab = {'zh': ('由 S$_1$ 傳到 P 的波', '由 S$_2$ 傳到 P 的波', '位移 / mm', '時間 / s'),
           'en': ('wave from S$_1$ arriving at P', 'wave from S$_2$ arriving at P', 'displacement / mm', 'time / s')}[L]
    b = PIC
    sy = 0.45
    for j, (A, ttl, ph) in enumerate(((A1, lab[0], 0), (A2, lab[1], math.pi if anti else 0))):
        y0 = -j * 3.1
        b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (6.6,%.3f) node[right] {\footnotesize %s};' % (y0, y0, lab[3])
        b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above] {\footnotesize %s};' % (y0 - 1.25, y0 + 1.3, lab[2])
        for v in (-2, -1, 1, 2):
            b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,font=\footnotesize] {$%s$};' % (y0 + v * sy, y0 + v * sy, ('%d' % v).replace('-', '-'))
        b += r'\draw[gray!50,dashed] (0,%.3f) -- (6.0,%.3f) (0,%.3f) -- (6.0,%.3f);' % (y0 + 2 * sy, y0 + 2 * sy, y0 - 2 * sy, y0 - 2 * sy)
        for k, tv in enumerate(('0.10', '0.20', '0.30')):
            x = 2.0 * (k + 1)
            b += r'\draw[gray!50,dashed] (%.2f,%.3f) -- (%.2f,%.3f);' % (x, y0 + 2 * sy, x, y0 - 2 * sy)
            b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.2f,%.3f) {%s};' % (x, y0 - 2 * sy, tv)
        pts = ' '.join('(%.3f,%.3f)' % (6.0 * i / 120, y0 + A * sy * math.sin(2 * math.pi * (i / 120) * 1.5 + ph)) for i in range(121))
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % pts
        b += r'\node[right,font=\footnotesize] at (0.25,%.3f) {%s};' % (y0 + 1.25, ttl)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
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
    else:
        d['opts'] = opts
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


def CON(L):
    return '建設性干涉' if L == 'zh' else 'constructive interference'


def DES(L):
    return '相消干涉' if L == 'zh' else 'destructive interference'


WFZ = r'實線表示波峰，虛線表示波谷。'
WFE = r'Solid lines represent crests and dashed lines represent troughs.'
Q = []

# =====================================================================
# 波的干涉（interf）：MC 17、SQ 10、S 7
# =====================================================================
T = 'interf'

# I1 易：程差及類型
r1, r2, lam = 18.0, 12.0, 2.4
k1 = (r1 - r2) / lam
assert ishalf(k1) and abs(k1 - 2.5) < 1e-9
Q.append(mc(1,
    r'兩個同相波源 S$_1$ 及 S$_2$ 在水波槽中產生波長 2.4 cm 的水波。水面上一點 P 與 S$_1$ 及 S$_2$ 的距離分別為 18.0 cm 及 12.0 cm。P 點的程差及干涉類型是甚麼？',
    r'Two in-phase sources S$_1$ and S$_2$ produce water waves of wavelength 2.4 cm in a ripple tank. A point P on the water surface is 18.0 cm from S$_1$ and 12.0 cm from S$_2$. What are the path difference at P and the type of interference there?',
    (r'$2.5\lambda$，相消干涉', r'$2.5\lambda$, destructive interference'),
    [(r'$2.5\lambda$，建設性干涉', r'$2.5\lambda$, constructive interference'),
     (r'$5\lambda$，建設性干涉', r'$5\lambda$, constructive interference'),
     (r'$0.4\lambda$，相消干涉', r'$0.4\lambda$, destructive interference')], 'A',
    r'程差 $=18.0-12.0=6.0$ cm $=\dfrac{6.0}{2.4}\lambda=2.5\lambda$，是 $(n+\frac{1}{2})\lambda$，同相波源下為相消干涉。B：類型判斷錯誤；C：誤把程差除以 $\frac{\lambda}{2}$；D：把 $\lambda$ 除以程差。',
    r'Path difference $=18.0-12.0=6.0$ cm $=\dfrac{6.0}{2.4}\lambda=2.5\lambda$, i.e. $(n+\frac{1}{2})\lambda$, so destructive interference for in-phase sources. B: wrong type; C: path difference divided by $\frac{\lambda}{2}$; D: $\lambda$ divided by the path difference.'))

# I2 易：哪個程差相消
lam = 4.0
opts = [8.0, 10.0, 12.0, 16.0]
good = [x for x in opts if ishalf(x / lam)]
assert good == [10.0]
Q.append(mc(1,
    r'兩個同相波源產生波長 4.0 cm 的水波。若某點的程差是下列哪一個數值，該點會出現相消干涉？',
    r'Two in-phase sources produce water waves of wavelength 4.0 cm. At a point with which of the following path differences would destructive interference occur?',
    '10.0 cm', ['8.0 cm', '12.0 cm', '16.0 cm'], 'B',
    r'相消干涉：程差 $=(n+\frac{1}{2})\lambda$。$10.0=2.5\times4.0$ ✓。8.0、12.0、16.0 cm 分別是 $2\lambda$、$3\lambda$、$4\lambda$，是建設性干涉。',
    r'Destructive interference: path difference $=(n+\frac{1}{2})\lambda$. $10.0=2.5\times4.0$ ✓. 8.0, 12.0 and 16.0 cm are $2\lambda$, $3\lambda$ and $4\lambda$, giving constructive interference.'))

# I3 易：v=fλ 後判斷，問水面情況
f, v, r1, r2 = 8.0, 24.0, 21.0, 15.0
lam = v / f
assert isint((r1 - r2) / lam) and (r1 - r2) / lam == 2
Q.append(mc(1,
    r'兩個同相浸入器以 8.0 Hz 振動，水波的波速為 24 cm s$^{-1}$。水面上一點 P 與兩個浸入器的距離分別為 21.0 cm 及 15.0 cm。下列哪一項最能描述 P 點的水面？',
    r'Two in-phase dippers vibrate at 8.0 Hz and the speed of the water waves is 24 cm s$^{-1}$. A point P on the water surface is 21.0 cm and 15.0 cm from the two dippers. Which of the following best describes the water surface at P?',
    ('以最大振幅上下振動', 'It vibrates up and down with maximum amplitude.'),
    [('保持靜止', 'It stays at rest.'),
     ('一直停留在波峰位置', 'It stays at a crest all the time.'),
     ('以單一波源振幅的一半振動', 'It vibrates with half the amplitude due to one source.')], 'C',
    r'$\lambda=\dfrac{v}{f}=\dfrac{24}{8.0}=3.0$ cm；程差 $=21.0-15.0=6.0$ cm $=2\lambda$，建設性干涉，P 點以最大振幅振動。A：相消干涉才幾乎靜止；B：建設性干涉的點仍會上下振動，不會一直停在波峰；D：建設性干涉時振幅是兩波振幅之和，不是一半。',
    r'$\lambda=\dfrac{v}{f}=\dfrac{24}{8.0}=3.0$ cm; path difference $=21.0-15.0=6.0$ cm $=2\lambda$, so constructive interference and P vibrates with maximum amplitude. A: only destructive points stay almost at rest; B: a constructive point still vibrates up and down and does not stay at a crest; D: for constructive interference the amplitudes add, not halve.'))

# I4 中：反相波源
lam, D = 2.0, 3.0
assert ishalf(D / lam)
Q.append(mc(2,
    r'兩個浸入器 S$_1$ 及 S$_2$ 以相同頻率但反相振動，產生波長 2.0 cm 的水波。水面上一點 P 與兩個浸入器的距離相差 3.0 cm。P 點出現哪一種干涉？',
    r'Two dippers S$_1$ and S$_2$ vibrate with the same frequency but in antiphase, producing water waves of wavelength 2.0 cm. A point P on the water surface is 3.0 cm farther from one dipper than from the other. What type of interference occurs at P?',
    (r'建設性干涉，因為程差是 $1.5\lambda$ 而波源反相', r'constructive interference, because the path difference is $1.5\lambda$ and the sources are in antiphase'),
    [(r'相消干涉，因為程差是 $1.5\lambda$', r'destructive interference, because the path difference is $1.5\lambda$'),
     (r'建設性干涉，因為程差是 $3\lambda$', r'constructive interference, because the path difference is $3\lambda$'),
     (r'相消干涉，因為波源反相', r'destructive interference, because the sources are in antiphase')], 'D',
    r'程差 $=\dfrac{3.0}{2.0}\lambda=1.5\lambda$。波源反相時，條件倒轉：程差 $=(n+\frac{1}{2})\lambda$ 為建設性干涉。A：用了同相波源的條件；B：程差計錯；C：只看波源反相而忽略程差。',
    r'Path difference $=\dfrac{3.0}{2.0}\lambda=1.5\lambda$. For antiphase sources the conditions are reversed: a path difference of $(n+\frac{1}{2})\lambda$ gives constructive interference. A: condition for in-phase sources used; B: wrong path difference; C: considers only the antiphase sources and ignores the path difference.'))

# I5 中：可能的波長（建設性）
D = 8.1
cands = {'2.7 cm': D / 2.7, '3.24 cm': D / 3.24, '5.4 cm': D / 5.4, '1.8 cm': D / 1.8}
assert [k for k, v in cands.items() if isint(v)] == ['2.7 cm']
assert [round(D / 3.24, 6), round(D / 5.4, 6), round(D / 1.8, 6)] == [2.5, 1.5, 4.5]
Q.append(mc(2,
    r'兩個同相波源產生水波。水面上一點 P 的程差是 8.1 cm，P 點出現建設性干涉。水波的波長可能是多少？',
    r'Two in-phase sources produce water waves. The path difference at a point P on the water surface is 8.1 cm and constructive interference occurs at P. What could the wavelength of the water waves be?',
    '2.7 cm', ['3.24 cm', '5.4 cm', '1.8 cm'], 'A',
    r'建設性干涉：$8.1=n\lambda$，$\lambda=\dfrac{8.1}{n}=8.1,\ 4.05,\ 2.7,\ 2.03,\dots$ cm，所以 2.7 cm（$n=3$）可行。3.24 cm、5.4 cm 及 1.8 cm 分別令程差為 $2.5\lambda$、$1.5\lambda$ 及 $4.5\lambda$，是相消干涉。',
    r'Constructive: $8.1=n\lambda$, so $\lambda=\dfrac{8.1}{n}=8.1,\ 4.05,\ 2.7,\ 2.03,\dots$ cm; 2.7 cm ($n=3$) works. 3.24 cm, 5.4 cm and 1.8 cm give $2.5\lambda$, $1.5\lambda$ and $4.5\lambda$, which are destructive.'))

# I6 難：頻率由 10 Hz 增至 20 Hz，P 出現相消干涉的次數
D, v = 7.5, 25.0
ks = [D * f / v for f in (10, 20)]
cnt = sum(1 for m in range(0, 20) if ks[0] < m + 0.5 < ks[1])
assert all(abs(a - b) < 1e-9 for a, b in zip(ks, [3.0, 6.0])) and cnt == 3
Q.append(mc(3,
    r'兩個同相浸入器產生水波，波速為 25 cm s$^{-1}$。水面上一點 P 的程差為 7.5 cm。把浸入器的頻率由 10 Hz 慢慢增至 20 Hz（波速不變）。在這過程中（不計開始及結束時），P 點會出現相消干涉多少次？',
    r'Two in-phase dippers produce water waves of speed 25 cm s$^{-1}$. The path difference at a point P is 7.5 cm. The frequency of the dippers is slowly increased from 10 Hz to 20 Hz (wave speed unchanged). During this process (excluding the start and the end), how many times does destructive interference occur at P?',
    '3', ['2', '4', '5'], 'B',
    r'程差以波長計 $=\dfrac{7.5}{\lambda}=\dfrac{7.5f}{25}$：$f=10$ Hz 時為 $3\lambda$，$f=20$ Hz 時為 $6\lambda$。期間程差等於 $3.5\lambda$、$4.5\lambda$、$5.5\lambda$ 時相消，共 3 次（$f\approx11.7$、15、18.3 Hz）。A：漏數一次；C：把 $3\lambda$ 或 $6\lambda$ 也算入；D：把期間的建設性干涉（$4\lambda$、$5\lambda$）也算入。',
    r'Path difference in wavelengths $=\dfrac{7.5}{\lambda}=\dfrac{7.5f}{25}$: $3\lambda$ at 10 Hz and $6\lambda$ at 20 Hz. Destructive at $3.5\lambda$, $4.5\lambda$ and $5.5\lambda$, i.e. 3 times ($f\approx11.7$, 15, 18.3 Hz). A: one missed; C: an end point counted; D: the constructive cases in between ($4\lambda$, $5\lambda$) also counted.'))

# I7 易：相干波源
Q.append(mc(1,
    r'兩個波源要成為相干波源，必須符合下列哪一項條件？',
    r'Which of the following conditions must two wave sources satisfy in order to be coherent?',
    ('頻率相同，而且相位差保持不變', 'They have the same frequency and a constant phase difference.'),
    [('振幅相同，而且頻率相同', 'They have the same amplitude and the same frequency.'),
     ('與觀察點的距離相同', 'They are at the same distance from the point of observation.'),
     ('波速相同，而且振幅相同', 'They have the same wave speed and the same amplitude.')], 'C',
    r'相干波源必須頻率相同及相位差恆定（例如同相或反相）。振幅不同仍會干涉，只是相消處不會完全靜止；與觀察點的距離不是條件。',
    r'Coherent sources must have the same frequency and a constant phase difference (e.g. in phase or in antiphase). Sources of different amplitudes still interfere, only the destructive points are not completely still; the distance to the observation point is not a condition.'))

# I8 中：判斷題（相消點、振幅不同）
Q.append(mc(2,
    r'兩個同相波源以相同頻率產生水波，但 S$_1$ 的波在 P 點的振幅比 S$_2$ 的大。P 點出現相消干涉。下列哪些陳述是正確的？\\(1) P 點的水面不會完全靜止。\\(2) P 點的程差可以是 $1.5\lambda$。\\(3) S$_1$ 的波峰和 S$_2$ 的波峰同時到達 P 點。',
    r'Two in-phase sources produce water waves of the same frequency, but at P the wave from S$_1$ has a larger amplitude than that from S$_2$. Destructive interference occurs at P. Which of the following statements are correct?\\(1) The water surface at P is not completely still.\\(2) The path difference at P can be $1.5\lambda$.\\(3) A crest from S$_1$ and a crest from S$_2$ arrive at P at the same time.',
    st('12'), [st('1'), st('23'), st('123')], 'A',
    r'(1) 正確：兩波振幅不同，相消後合成振幅 = 兩振幅之差，不是零。(2) 正確：$1.5\lambda=(1+\frac{1}{2})\lambda$。(3) 錯誤：相消時是波峰遇上波谷。',
    r'(1) Correct: the amplitudes differ, so the resultant amplitude is their difference, not zero. (2) Correct: $1.5\lambda=(1+\frac{1}{2})\lambda$. (3) Wrong: at a destructive point a crest meets a trough.'))

# I9 易：聲音
f, v, r1, r2 = 680.0, 340.0, 4.25, 3.00
lam = v / f
kk = (r1 - r2) / lam
assert abs(lam - 0.5) < 1e-12 and abs(kk - 2.5) < 1e-9
Q.append(mc(1,
    r'兩個同相揚聲器 A 及 B 發出頻率 680 Hz 的聲音，聲速為 340 m s$^{-1}$。一名學生站在 P 點，P 與 A 及 B 的距離分別為 4.25 m 及 3.00 m。該學生在 P 點聽到的聲音怎樣？',
    r'Two in-phase loudspeakers A and B emit sound of frequency 680 Hz. The speed of sound is 340 m s$^{-1}$. A student stands at P, which is 4.25 m from A and 3.00 m from B. What does the student hear at P?',
    (r'微弱的聲音，因為程差是 $2.5\lambda$', r'a soft sound, because the path difference is $2.5\lambda$'),
    [(r'響亮的聲音，因為程差是 $2.5\lambda$', r'a loud sound, because the path difference is $2.5\lambda$'),
     (r'響亮的聲音，因為程差是 $5\lambda$', r'a loud sound, because the path difference is $5\lambda$'),
     (r'微弱的聲音，因為程差是 $0.5\lambda$', r'a soft sound, because the path difference is $0.5\lambda$')], 'D',
    r'$\lambda=\dfrac{340}{680}=0.50$ m；程差 $=4.25-3.00=1.25$ m $=2.5\lambda$，相消干涉，聽到微弱的聲音。A：類型錯；B：誤用 $\frac{\lambda}{2}$ 計算；C：程差計錯。',
    r'$\lambda=\dfrac{340}{680}=0.50$ m; path difference $=4.25-3.00=1.25$ m $=2.5\lambda$, destructive, so a soft sound. A: wrong type; B: divided by $\frac{\lambda}{2}$; C: wrong path difference.'))

# I10 易：反相波源，程差 0
Q.append(mc(1,
    r'兩個浸入器以相同頻率但反相振動。P 點與兩個浸入器的距離相等。P 點出現哪一種干涉？',
    r'Two dippers vibrate with the same frequency but in antiphase. Point P is at equal distances from the two dippers. What type of interference occurs at P?',
    ('相消干涉', 'destructive interference'),
    [('建設性干涉', 'constructive interference'),
     ('建設性及相消干涉交替出現', 'constructive and destructive interference alternately'),
     ('沒有干涉，因為反相波源不是相干波源', 'no interference, because antiphase sources are not coherent')], 'B',
    r'程差為 0，兩波同時到達 P；由於波源反相，一個的波峰總是與另一個的波谷相遇，所以是相消干涉。D 錯：反相波源的相位差恆定，仍是相干波源。',
    r'The path difference is 0, so the two waves arrive together; since the sources are in antiphase, a crest from one always meets a trough from the other, giving destructive interference. D is wrong: antiphase sources have a constant phase difference and are still coherent.'))

# I11 中：單位換算
r1, r2, lam = 0.84, 0.63, 4.2
Dc = (r1 - r2) * 100
kk = Dc / lam
assert abs(kk - 5) < 1e-9
Q.append(mc(2,
    r'兩個同相波源產生波長 4.2 cm 的水波。P 點與兩個波源的距離分別為 0.84 m 及 0.63 m。P 點的程差及干涉類型是甚麼？',
    r'Two in-phase sources produce water waves of wavelength 4.2 cm. Point P is 0.84 m and 0.63 m from the two sources. What are the path difference at P and the type of interference there?',
    (r'$5\lambda$，建設性干涉', r'$5\lambda$, constructive interference'),
    [(r'$0.05\lambda$，相消干涉', r'$0.05\lambda$, destructive interference'),
     (r'$5\lambda$，相消干涉', r'$5\lambda$, destructive interference'),
     (r'$10\lambda$，建設性干涉', r'$10\lambda$, constructive interference')], 'C',
    r'程差 $=0.84-0.63=0.21$ m $=21$ cm $=\dfrac{21}{4.2}\lambda=5\lambda$，建設性干涉。A：沒有把 m 換成 cm；B：類型錯；D：除以 $\frac{\lambda}{2}$。',
    r'Path difference $=0.84-0.63=0.21$ m $=21$ cm $=\dfrac{21}{4.2}\lambda=5\lambda$, constructive. A: m not converted to cm; B: wrong type; D: divided by $\frac{\lambda}{2}$.'))

# I12 難：P、Q 都相消，求最大波長
best = None
for lamc in [x / 100 for x in range(10, 2001)]:
    if ishalf(6.0 / lamc) and ishalf(10.0 / lamc):
        best = lamc
assert abs(best - 4.0) < 1e-9
Q.append(mc(3,
    r'兩個同相波源產生水波。水面上 P 點的程差為 6.0 cm，Q 點的程差為 10.0 cm。P 和 Q 兩點都出現相消干涉。水波的波長最大可能是多少？',
    r'Two in-phase sources produce water waves. The path difference at point P is 6.0 cm and that at point Q is 10.0 cm. Destructive interference occurs at both P and Q. What is the largest possible wavelength of the water waves?',
    '4.0 cm', ['2.0 cm', '12 cm', '20 cm'], 'D',
    r'需要 $6.0=(m+\frac{1}{2})\lambda$ 及 $10.0=(n+\frac{1}{2})\lambda$。$\lambda=4.0$ cm 時程差分別為 $1.5\lambda$ 及 $2.5\lambda$，兩點都相消；更大的波長不能同時符合。A：2.0 cm 令程差為 $3\lambda$ 及 $5\lambda$，是建設性；B：只令 P 為 $0.5\lambda$，Q 為 $0.83\lambda$；C：只令 Q 為 $0.5\lambda$。',
    r'We need $6.0=(m+\frac{1}{2})\lambda$ and $10.0=(n+\frac{1}{2})\lambda$. With $\lambda=4.0$ cm the path differences are $1.5\lambda$ and $2.5\lambda$, both destructive; no larger wavelength works for both. A: 2.0 cm gives $3\lambda$ and $5\lambda$ (constructive); B: P is $0.5\lambda$ but Q is $0.83\lambda$; C: works for Q only.'))

# I13 中：改為反相
Q.append(mc(2,
    r'兩個同相浸入器產生水波，P 點的程差為 $1.5\lambda$。若把其中一個浸入器改為與另一個反相振動（頻率不變），P 點會怎樣？',
    r'Two in-phase dippers produce water waves and the path difference at P is $1.5\lambda$. If one dipper is changed to vibrate in antiphase with the other (same frequency), what happens at P?',
    ('由相消干涉變為建設性干涉', 'It changes from destructive to constructive interference.'),
    [('仍然是相消干涉，因為程差不變', 'It remains destructive, because the path difference is unchanged.'),
     ('由建設性干涉變為相消干涉', 'It changes from constructive to destructive interference.'),
     ('建設性及相消干涉不斷交替', 'It alternates between constructive and destructive interference.')], 'A',
    r'原本同相、程差 $1.5\lambda$：相消。波源改為反相後，兩波到達時多了半個週期的相差，變為波峰遇波峰，即建設性干涉。B：忽略了波源的相位；C：把原來的干涉類型判斷錯；D：相位差恆定，圖樣仍穩定。',
    r'Originally in phase with path difference $1.5\lambda$: destructive. With antiphase sources there is an extra half-cycle phase difference, so a crest meets a crest: constructive. B: ignores the source phase; C: wrong original type; D: the phase difference is constant so the pattern stays stable.'))

# I14 中：表內哪一點建設性
lam = 1.6
rows = [('W', 10.0, 8.0), ('X', 12.0, 8.8), ('Y', 9.6, 7.2), ('Z', 13.0, 9.0)]
res = {n: (a - b) / lam for n, a, b in rows}
assert [n for n, v in res.items() if isint(v)] == ['X'] and ishalf(res['Y']) and ishalf(res['Z'])
Q.append(mc(2,
    r'兩個同相波源 S$_1$ 及 S$_2$ 產生波長 1.6 cm 的水波。下表列出水面上四點與兩個波源的距離。哪一點出現建設性干涉？',
    r'Two in-phase sources S$_1$ and S$_2$ produce water waves of wavelength 1.6 cm. The table gives the distances of four points on the water surface from the two sources. At which point does constructive interference occur?',
    'X', ['W', 'Y', 'Z'], 'B',
    r'程差：W $=2.0$ cm $=1.25\lambda$（兩者皆不是）；X $=3.2$ cm $=2\lambda$（建設性）；Y $=2.4$ cm $=1.5\lambda$（相消）；Z $=4.0$ cm $=2.5\lambda$（相消）。',
    r'Path differences: W $=2.0$ cm $=1.25\lambda$ (neither); X $=3.2$ cm $=2\lambda$ (constructive); Y $=2.4$ cm $=1.5\lambda$ (destructive); Z $=4.0$ cm $=2.5\lambda$ (destructive).',
    fig_zh=tab([['點', '與 S$_1$ 的距離 / cm', '與 S$_2$ 的距離 / cm']] + [[n, fx(a), fx(b)] for n, a, b in rows], '|c|c|c|'),
    fig_en=tab([['Point', 'distance from S$_1$ / cm', 'distance from S$_2$ / cm']] + [[n, fx(a), fx(b)] for n, a, b in rows], '|c|c|c|')))

# I15 中：響亮 → 可能頻率
D, v = 1.70, 340.0
ok = [f for f in (300, 400, 500, 100) if isint(D * f / v)]
assert ok == [400]
Q.append(mc(2,
    r'兩個同相揚聲器發出相同頻率的聲音。一名學生在 P 點聽到響亮的聲音，P 點與兩個揚聲器的距離相差 1.70 m。聲速為 340 m s$^{-1}$。揚聲器的頻率可能是多少？',
    r'Two in-phase loudspeakers emit sound of the same frequency. A student hears a loud sound at P, which is 1.70 m farther from one loudspeaker than from the other. The speed of sound is 340 m s$^{-1}$. What could the frequency of the loudspeakers be?',
    '400 Hz', ['300 Hz', '500 Hz', '100 Hz'], 'C',
    r'響亮：$1.70=n\lambda$，$\lambda=\dfrac{1.70}{n}$，$f=\dfrac{340n}{1.70}=200n$ Hz，即 200、400、600 Hz……所以 400 Hz 可行。300 Hz 及 500 Hz 令程差為 $1.5\lambda$ 及 $2.5\lambda$；100 Hz 令程差為 $0.5\lambda$，都是微弱聲音。',
    r'Loud: $1.70=n\lambda$, so $f=\dfrac{340n}{1.70}=200n$ Hz, i.e. 200, 400, 600 Hz, ...; 400 Hz works. 300 Hz and 500 Hz give $1.5\lambda$ and $2.5\lambda$, and 100 Hz gives $0.5\lambda$ — all soft.'))

# I16 中：延長線上的點
d, lam, lam2 = 7.5, 3.0, 2.5
assert ishalf(d / lam) and isint(d / lam2)
Q.append(mc(2,
    r'兩個同相波源 S$_1$ 及 S$_2$ 相距 7.5 cm，產生波長 3.0 cm 的水波。P 點在 S$_1$S$_2$ 的延長線上，位於 S$_2$ 之外。下列哪些陳述是正確的？\\(1) P 點出現相消干涉。\\(2) 把 P 點沿延長線移得更遠，P 點仍出現相消干涉。\\(3) 若波長改為 2.5 cm，P 點會出現建設性干涉。',
    r'Two in-phase sources S$_1$ and S$_2$ are 7.5 cm apart and produce water waves of wavelength 3.0 cm. Point P lies on the extension of S$_1$S$_2$, beyond S$_2$. Which of the following statements are correct?\\(1) Destructive interference occurs at P.\\(2) If P is moved farther away along the extension, destructive interference still occurs at P.\\(3) If the wavelength is changed to 2.5 cm, constructive interference occurs at P.',
    st('123'), [st('1'), st('12'), st('13')], 'D',
    r'P 在延長線上，S$_1$P $-$ S$_2$P $=$ S$_1$S$_2=7.5$ cm，與 P 的位置無關。(1) $7.5=2.5\times3.0$，相消 ✓。(2) 程差不變，仍相消 ✓。(3) $7.5=3\times2.5$，建設性 ✓。',
    r'On the extension, S$_1$P $-$ S$_2$P $=$ S$_1$S$_2=7.5$ cm regardless of where P is. (1) $7.5=2.5\times3.0$, destructive ✓. (2) The path difference is unchanged, still destructive ✓. (3) $7.5=3\times2.5$, constructive ✓.'))

# I17 中：兩源之間的點
d, x, lam = 9.0, 3.0, 2.0
Dd = (d - x) - x
assert ishalf(Dd / lam)
Q.append(mc(2,
    r'兩個同相波源 S$_1$ 及 S$_2$ 相距 9.0 cm，產生波長 2.0 cm 的水波。P 點在 S$_1$S$_2$ 上，與 S$_1$ 相距 3.0 cm。P 點的程差及干涉類型是甚麼？',
    r'Two in-phase sources S$_1$ and S$_2$ are 9.0 cm apart and produce water waves of wavelength 2.0 cm. Point P lies on S$_1$S$_2$, 3.0 cm from S$_1$. What are the path difference at P and the type of interference there?',
    ('3.0 cm，相消干涉', '3.0 cm, destructive interference'),
    [('3.0 cm，建設性干涉', '3.0 cm, constructive interference'),
     ('6.0 cm，建設性干涉', '6.0 cm, constructive interference'),
     ('9.0 cm，相消干涉', '9.0 cm, destructive interference')], 'A',
    r'S$_2$P $=9.0-3.0=6.0$ cm；程差 $=6.0-3.0=3.0$ cm $=1.5\lambda$，相消干涉。B：類型錯；C：誤把 S$_2$P 當作程差；D：誤把波源距離當作程差。',
    r'S$_2$P $=9.0-3.0=6.0$ cm; path difference $=6.0-3.0=3.0$ cm $=1.5\lambda$, destructive. B: wrong type; C: S$_2$P taken as the path difference; D: source separation taken as the path difference.'))

# ---------------- interf S ----------------
# IS1 易
r1, r2, lam = 32.5, 25.0, 2.5
assert isint((r1 - r2) / lam)
Q.append(s(1, 2, 3,
    r'兩個同相波源產生波長 2.5 cm 的水波。P 點與兩個波源的距離分別為 32.5 cm 及 25.0 cm。求 P 點的程差（以 $\lambda$ 表示），並指出 P 點出現哪一種干涉。',
    r'Two in-phase sources produce water waves of wavelength 2.5 cm. Point P is 32.5 cm and 25.0 cm from the two sources. Find the path difference at P in terms of $\lambda$, and state the type of interference at P.',
    r'程差 $=32.5-25.0=7.5$ cm $=\dfrac{7.5}{2.5}\lambda=3\lambda$ (1M)\\是 $\lambda$ 的整數倍，P 點出現建設性干涉。(1A)',
    r'Path difference $=32.5-25.0=7.5$ cm $=\dfrac{7.5}{2.5}\lambda=3\lambda$ (1M)\\A whole number of wavelengths, so constructive interference at P. (1A)'))

# IS2 中
f, v, D = 6.0, 18.0, 4.5
lam = v / f
assert ishalf(D / lam)
Q.append(s(2, 2, 4,
    r'兩個同相浸入器以 6.0 Hz 振動，水波的波速為 18 cm s$^{-1}$。水面上 Q 點與兩個浸入器的距離相差 4.5 cm。Q 點出現哪一種干涉？寫出計算。',
    r'Two in-phase dippers vibrate at 6.0 Hz and the speed of the water waves is 18 cm s$^{-1}$. Point Q on the water surface is 4.5 cm farther from one dipper than from the other. What type of interference occurs at Q? Show your working.',
    r'$\lambda=\dfrac{v}{f}=\dfrac{18}{6.0}=3.0$ cm (1M)\\程差 $=\dfrac{4.5}{3.0}\lambda=1.5\lambda$，Q 點出現相消干涉。(1A)',
    r'$\lambda=\dfrac{v}{f}=\dfrac{18}{6.0}=3.0$ cm (1M)\\Path difference $=\dfrac{4.5}{3.0}\lambda=1.5\lambda$, so destructive interference at Q. (1A)'))

# IS3 易
f, v, r1, r2 = 550.0, 330.0, 5.30, 4.10
lam = v / f
assert abs((r1 - r2) / lam - 2) < 1e-9
Q.append(s(1, 3, 4,
    r'兩個同相揚聲器發出頻率 550 Hz 的聲音，聲速為 330 m s$^{-1}$。一名學生站在與兩個揚聲器分別相距 5.30 m 及 4.10 m 的位置。他聽到響亮還是微弱的聲音？寫出計算。',
    r'Two in-phase loudspeakers emit sound of frequency 550 Hz. The speed of sound is 330 m s$^{-1}$. A student stands at a position 5.30 m and 4.10 m from the two loudspeakers. Does he hear a loud or a soft sound? Show your working.',
    r'$\lambda=\dfrac{330}{550}=0.60$ m (1M)\\程差 $=5.30-4.10=1.20$ m $=2\lambda$ (1M)\\建設性干涉，聽到響亮的聲音。(1A)',
    r'$\lambda=\dfrac{330}{550}=0.60$ m (1M)\\Path difference $=5.30-4.10=1.20$ m $=2\lambda$ (1M)\\Constructive interference, so a loud sound. (1A)'))

# IS4 中：反相
lam, r1, r2 = 1.8, 14.4, 9.9
assert ishalf((r1 - r2) / lam)
Q.append(s(2, 2, 4,
    r'兩個浸入器以相同頻率但反相振動，產生波長 1.8 cm 的水波。R 點與兩個浸入器的距離分別為 14.4 cm 及 9.9 cm。R 點出現哪一種干涉？解釋你的答案。',
    r'Two dippers vibrate with the same frequency but in antiphase, producing water waves of wavelength 1.8 cm. Point R is 14.4 cm and 9.9 cm from the two dippers. What type of interference occurs at R? Explain your answer.',
    r'程差 $=14.4-9.9=4.5$ cm $=2.5\lambda$ (1M)\\波源反相，程差為 $(n+\frac{1}{2})\lambda$ 時兩波同相到達，所以 R 點出現建設性干涉。(1A)',
    r'Path difference $=14.4-9.9=4.5$ cm $=2.5\lambda$ (1M)\\The sources are in antiphase, so a path difference of $(n+\frac{1}{2})\lambda$ makes the waves arrive in phase: constructive interference at R. (1A)'))

# IS5 難：求波長（範圍內）
D = 5.6
sol = [D / (n + 0.5) for n in range(0, 10) if 2.0 <= D / (n + 0.5) <= 3.0]
assert len(sol) == 1 and abs(sol[0] - 2.24) < 1e-9
Q.append(s(3, 3, 5,
    r'兩個同相波源產生水波。P 點的程差為 5.6 cm，P 點出現相消干涉。已知水波的波長在 2.0 cm 至 3.0 cm 之間，求水波的波長。',
    r'Two in-phase sources produce water waves. The path difference at P is 5.6 cm and destructive interference occurs at P. Given that the wavelength is between 2.0 cm and 3.0 cm, find the wavelength of the water waves.',
    r'相消：$5.6=(n+\frac{1}{2})\lambda$ (1M)\\$\lambda=\dfrac{5.6}{0.5},\ \dfrac{5.6}{1.5},\ \dfrac{5.6}{2.5},\ \dfrac{5.6}{3.5},\dots=11.2,\ 3.73,\ 2.24,\ 1.6,\dots$ cm (1M)\\在範圍內的只有 $\lambda=2.24$ cm（程差 $=2.5\lambda$）。(1A)',
    r'Destructive: $5.6=(n+\frac{1}{2})\lambda$ (1M)\\$\lambda=\dfrac{5.6}{0.5},\ \dfrac{5.6}{1.5},\ \dfrac{5.6}{2.5},\ \dfrac{5.6}{3.5},\dots=11.2,\ 3.73,\ 2.24,\ 1.6,\dots$ cm (1M)\\Only $\lambda=2.24$ cm lies in the range (path difference $=2.5\lambda$). (1A)'))

# IS6 易：單位
r1, r2, lam = 2.40, 2.04, 0.24
assert ishalf((r1 - r2) / lam)
Q.append(s(1, 2, 3,
    r'兩個同相揚聲器發出波長 24 cm 的聲波。一個咪高峰放在與兩個揚聲器分別相距 2.40 m 及 2.04 m 的位置。咪高峰收到的聲音響亮還是微弱？寫出計算。',
    r'Two in-phase loudspeakers emit sound waves of wavelength 24 cm. A microphone is placed 2.40 m and 2.04 m from the two loudspeakers. Does the microphone pick up a loud or a soft sound? Show your working.',
    r'程差 $=2.40-2.04=0.36$ m $=36$ cm $=\dfrac{36}{24}\lambda=1.5\lambda$ (1M)\\相消干涉，聲音微弱。(1A)',
    r'Path difference $=2.40-2.04=0.36$ m $=36$ cm $=\dfrac{36}{24}\lambda=1.5\lambda$ (1M)\\Destructive interference, so the sound is soft. (1A)'))

# IS7 中：兩源之間
d, x, lam = 12.0, 4.4, 3.2
Dd = (d - x) - x
assert isint(Dd / lam)
Q.append(s(2, 2, 4,
    r'兩個同相波源 S$_1$ 及 S$_2$ 相距 12.0 cm，產生波長 3.2 cm 的水波。P 點在 S$_1$S$_2$ 上，與 S$_1$ 相距 4.4 cm。P 點出現哪一種干涉？寫出計算。',
    r'Two in-phase sources S$_1$ and S$_2$ are 12.0 cm apart and produce water waves of wavelength 3.2 cm. Point P lies on S$_1$S$_2$, 4.4 cm from S$_1$. What type of interference occurs at P? Show your working.',
    r'S$_2$P $=12.0-4.4=7.6$ cm；程差 $=7.6-4.4=3.2$ cm (1M)\\$=1\lambda$，P 點出現建設性干涉。(1A)',
    r'S$_2$P $=12.0-4.4=7.6$ cm; path difference $=7.6-4.4=3.2$ cm (1M)\\$=1\lambda$, so constructive interference at P. (1A)'))

# ---------------- interf SQ ----------------
# ISQ1 中：dist 圖
f, v, r1, r2 = 10.0, 24.0, 15.0, 11.4
lam = v / f
assert abs((r1 - r2) / lam - 1.5) < 1e-9
Q.append(sq(2,
    r'兩個同相浸入器 S$_1$ 及 S$_2$ 以 10 Hz 振動，在水波槽中產生波速為 24 cm s$^{-1}$ 的水波。下圖（按比例）顯示水面上一點 P 與兩個浸入器的距離。',
    r'Two in-phase dippers S$_1$ and S$_2$ vibrate at 10 Hz and produce water waves of speed 24 cm s$^{-1}$ in a ripple tank. The figure (drawn to scale) shows the distances of a point P on the water surface from the two dippers.',
    [P(2, 2, r'求水波的波長。', r'Find the wavelength of the water waves.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{24}{10}$ (1M) $=2.4$ cm (1A)', r'$\lambda=\dfrac{v}{f}=\dfrac{24}{10}$ (1M) $=2.4$ cm (1A)', '1M+1A'),
     P(2, 2, r'求 P 點的程差（以 $\lambda$ 表示），並指出 P 點出現哪一種干涉。', r'Find the path difference at P in terms of $\lambda$, and state the type of interference at P.',
       r'程差 $=15.0-11.4=3.6$ cm $=1.5\lambda$ (1M)；相消干涉 (1A)', r'Path difference $=15.0-11.4=3.6$ cm $=1.5\lambda$ (1M); destructive interference (1A)', '1M+1A'),
     P(2, 3, r'描述 P 點的水面情況，並解釋原因。', r'Describe the water surface at P and explain why.',
       r'P 點的水面幾乎保持靜止／振幅極小。(1)\\S$_1$ 的波峰總是與 S$_2$ 的波谷同時到達 P（兩波反相到達），互相抵消。(1)',
       r'The water at P stays almost still / has very small amplitude. (1)\\A crest from S$_1$ always arrives at P together with a trough from S$_2$ (the waves arrive in antiphase), so they cancel. (1)', '1+1')],
    fig=dist(6.0, [('P', r1, r2)], n=3)))

# ISQ2 易：條件
Q.append(sq(1,
    r'在水波槽中，兩個浸入器 S$_1$ 及 S$_2$ 裝在同一條振動的橫桿上，在水面產生穩定的干涉圖樣。',
    r'In a ripple tank, two dippers S$_1$ and S$_2$ are fixed to the same vibrating bar and produce a stable interference pattern on the water surface.',
    [P(2, 2, r'寫出兩個波源成為相干波源所需的兩個條件。', r'State two conditions for two wave sources to be coherent.',
       r'頻率相同 (1)；相位差保持不變 (1)', r'Same frequency (1); constant phase difference (1)', '1+1'),
     P(2, 3, r'S$_1$ 及 S$_2$ 同相振動。以 P 點的程差寫出 P 點出現 (i) 建設性干涉及 (ii) 相消干涉的條件。（$n=0,1,2,\dots$）', r'S$_1$ and S$_2$ vibrate in phase. In terms of the path difference at P, state the condition for (i) constructive interference and (ii) destructive interference at P. ($n=0,1,2,\dots$)',
       r'(i) 程差 $=n\lambda$ (1)\\(ii) 程差 $=(n+\frac{1}{2})\lambda$ (1)', r'(i) path difference $=n\lambda$ (1)\\(ii) path difference $=(n+\frac{1}{2})\lambda$ (1)', '1+1'),
     P(1, 2, r'若 S$_1$ 及 S$_2$ 改為反相振動，寫出 P 點出現建設性干涉的條件。', r'If S$_1$ and S$_2$ vibrate in antiphase instead, state the condition for constructive interference at P.',
       r'程差 $=(n+\frac{1}{2})\lambda$ (1)', r'Path difference $=(n+\frac{1}{2})\lambda$ (1)', '1')]))

# ISQ3 中：揚聲器實驗步驟
Q.append(sq(2,
    r'下圖顯示兩個揚聲器 A 及 B 接到同一部訊號產生器，發出頻率相同的聲音。一名學生想在空曠的地方證明聲波會發生干涉。O 點位於 A、B 連線的垂直平分線上。',
    r'The figure shows two loudspeakers A and B connected to the same signal generator, emitting sound of the same frequency. A student wants to show that sound waves can interfere, in an open space. Point O lies on the perpendicular bisector of the line joining A and B.',
    [P(1, 2, r'解釋為何 A 和 B 是相干波源。', r'Explain why A and B are coherent sources.',
       r'兩者由同一部訊號產生器推動，頻率相同而且相位差保持不變。(1)', r'Both are driven by the same signal generator, so they have the same frequency and a constant phase difference. (1)', '1'),
     P(3, 4, r'描述學生應怎樣做及會觀察到甚麼，以證明聲波發生干涉。', r'Describe what the student should do and what he would observe to show that the sound waves interfere.',
       r'學生（掩住一隻耳朵）由 O 點沿 XY 慢慢行走。(1)\\會聽到聲音響亮與微弱交替出現。(1)\\O 點的聲音響亮（建設性干涉），響亮處為建設性干涉，微弱處為相消干涉。(1)',
       r'The student walks slowly from O along XY (covering one ear). (1)\\He hears the sound alternately loud and soft. (1)\\The sound at O is loud (constructive); loud positions are constructive and soft positions are destructive interference. (1)', '1+1+1'),
     P(2, 3, r'若把訊號產生器的頻率提高，學生沿 XY 行走時，相鄰兩個響亮位置之間的距離會怎樣改變？解釋你的答案。', r'If the frequency of the signal generator is increased, how would the distance between two adjacent loud positions along XY change? Explain your answer.',
       r'距離減少。(1)\\頻率提高，波長變短，程差改變一個波長所需移動的距離較短。(1)', r'The distance decreases. (1)\\A higher frequency gives a shorter wavelength, so a shorter distance along XY changes the path difference by one wavelength. (1)', '1+1')],
    **figs(spk, None, None, pts=(('O', 0.0),))))

# ISQ4 難：頻率範圍
D, v = 10.5, 21.0
fs = [f for f in range(5, 13) if isint(D * f / v)]
assert fs == [6, 8, 10, 12]
assert ishalf(D * 5 / v) and ishalf(D * 9 / v)
Q.append(sq(3,
    r'兩個同相浸入器產生水波，波速為 21 cm s$^{-1}$。水面上 P 點的程差為 10.5 cm。浸入器的頻率可在 5.0 Hz 至 12 Hz 之間調校（波速不變）。',
    r'Two in-phase dippers produce water waves of speed 21 cm s$^{-1}$. The path difference at point P on the water surface is 10.5 cm. The frequency of the dippers can be adjusted from 5.0 Hz to 12 Hz (wave speed unchanged).',
    [P(2, 3, r'當頻率為 5.0 Hz 時，P 點出現哪一種干涉？寫出計算。', r'When the frequency is 5.0 Hz, what type of interference occurs at P? Show your working.',
       r'$\lambda=\dfrac{21}{5.0}=4.2$ cm；程差 $=\dfrac{10.5}{4.2}\lambda=2.5\lambda$ (1M)\\相消干涉 (1A)', r'$\lambda=\dfrac{21}{5.0}=4.2$ cm; path difference $=\dfrac{10.5}{4.2}\lambda=2.5\lambda$ (1M)\\destructive interference (1A)', '1M+1A'),
     P(3, 4, r'在上述頻率範圍內，找出所有令 P 點出現建設性干涉的頻率。', r'Find all frequencies in the above range at which constructive interference occurs at P.',
       r'程差以波長計 $=\dfrac{10.5}{\lambda}=\dfrac{10.5f}{21}=0.5f$ (1M)\\建設性：$0.5f=n$，$f=2n$ (1M)\\$f=6$、8、10、12 Hz (1A)', r'Path difference in wavelengths $=\dfrac{10.5}{\lambda}=\dfrac{10.5f}{21}=0.5f$ (1M)\\Constructive: $0.5f=n$, so $f=2n$ (1M)\\$f=6$, 8, 10, 12 Hz (1A)', '1M+1M+1A'),
     P(2, 3, r'一名學生說：「頻率越高，P 點的干涉越強。」他的說法正確嗎？解釋你的答案。', r'A student says, ‘The higher the frequency, the stronger the interference at P.’ Is he correct? Explain your answer.',
       r'不正確。(1)\\隨着頻率增加，P 點在建設性與相消干涉之間交替（例如 9 Hz 時程差為 $4.5\lambda$，相消）。(1)', r'No. (1)\\As the frequency increases, P alternates between constructive and destructive interference (e.g. at 9 Hz the path difference is $4.5\lambda$, destructive). (1)', '1+1')]))

# ISQ5 中：反相揚聲器表
lam = 0.40
pts5 = [('A', 2.00, 2.00), ('B', 2.60, 2.00), ('C', 3.20, 2.40)]
k5 = [(n, (a - b) / lam) for n, a, b in pts5]
assert abs(k5[0][1]) < 1e-9 and ishalf(k5[1][1]) and isint(k5[2][1])
Q.append(sq(2,
    r'兩個揚聲器 L$_1$ 及 L$_2$ 接到同一部訊號產生器，但其中一個揚聲器的兩條導線接反了，令兩者反相發聲。聲波的波長為 0.40 m。下表列出三個位置與兩個揚聲器的距離。',
    r'Two loudspeakers L$_1$ and L$_2$ are connected to the same signal generator, but the two wires of one loudspeaker are connected the other way round, so they emit sound in antiphase. The wavelength of the sound is 0.40 m. The table gives the distances of three positions from the two loudspeakers.',
    [P(3, 3, r'求每個位置的程差（以 $\lambda$ 表示）。', r'Find the path difference at each position in terms of $\lambda$.',
       r'A：0 (1)\\B：$0.60$ m $=1.5\lambda$ (1)\\C：$0.80$ m $=2\lambda$ (1)', r'A: 0 (1)\\B: $0.60$ m $=1.5\lambda$ (1)\\C: $0.80$ m $=2\lambda$ (1)', '1+1+1'),
     P(2, 3, r'在哪些位置會聽到響亮的聲音？解釋你的答案。', r'At which position(s) would a loud sound be heard? Explain your answer.',
       r'只有 B。(1)\\波源反相，程差為 $(n+\frac{1}{2})\lambda$ 時才是建設性干涉；A、C 的程差是 $n\lambda$，為相消干涉。(1)', r'B only. (1)\\The sources are in antiphase, so constructive interference needs a path difference of $(n+\frac{1}{2})\lambda$; A and C have $n\lambda$ and are destructive. (1)', '1+1'),
     P(1, 2, r'若把接反的導線改正，A 點會聽到響亮還是微弱的聲音？', r'If the reversed wires are corrected, would a loud or a soft sound be heard at A?',
       r'響亮（同相，程差 0，建設性干涉）(1)', r'Loud (in phase, path difference 0, constructive) (1)', '1')],
    fig_zh=tab([['位置', '與 L$_1$ 的距離 / m', '與 L$_2$ 的距離 / m']] + [[n, fx(a, 2), fx(b, 2)] for n, a, b in pts5], '|c|c|c|'),
    fig_en=tab([['Position', 'distance from L$_1$ / m', 'distance from L$_2$ / m']] + [[n, fx(a, 2), fx(b, 2)] for n, a, b in pts5], '|c|c|c|')))

# ISQ6 中：振幅不同
A1, A2, lam, r1, r2 = 3.0, 2.0, 1.5, 12.0, 9.75
assert ishalf((r1 - r2) / lam)
Q.append(sq(2,
    r'兩個同相波源 S$_1$ 及 S$_2$ 產生波長 1.5 cm 的水波。在水面某區域，S$_1$ 的波振幅為 3.0 mm，S$_2$ 的波振幅為 2.0 mm（假設在該區域振幅不變）。',
    r'Two in-phase sources S$_1$ and S$_2$ produce water waves of wavelength 1.5 cm. In a certain region of the water surface, the amplitude of the waves from S$_1$ is 3.0 mm and that from S$_2$ is 2.0 mm (assume the amplitudes are constant in this region).',
    [P(1, 1, r'求該區域內建設性干涉點的振幅。', r'Find the amplitude at a point of constructive interference in this region.',
       r'$3.0+2.0=5.0$ mm (1)', r'$3.0+2.0=5.0$ mm (1)', '1'),
     P(1, 1, r'求該區域內相消干涉點的振幅。', r'Find the amplitude at a point of destructive interference in this region.',
       r'$3.0-2.0=1.0$ mm (1)', r'$3.0-2.0=1.0$ mm (1)', '1'),
     P(2, 3, r'R 點在該區域內，與 S$_1$ 及 S$_2$ 的距離分別為 12.0 cm 及 9.75 cm。求 R 點水面振動的振幅。', r'Point R in this region is 12.0 cm from S$_1$ and 9.75 cm from S$_2$. Find the amplitude of vibration of the water at R.',
       r'程差 $=12.0-9.75=2.25$ cm $=1.5\lambda$，相消 (1M)\\振幅 $=1.0$ mm (1A)', r'Path difference $=12.0-9.75=2.25$ cm $=1.5\lambda$, destructive (1M)\\amplitude $=1.0$ mm (1A)', '1M+1A'),
     P(2, 3, r'若 S$_2$ 的頻率稍為改變，而 S$_1$ 的頻率不變，R 點的振幅會怎樣？解釋你的答案。', r'If the frequency of S$_2$ is changed slightly while that of S$_1$ is unchanged, what would happen to the amplitude at R? Explain your answer.',
       r'R 點的振幅會在 1.0 mm 與 5.0 mm 之間不斷改變。(1)\\兩波源頻率不同，相位差不斷改變，不再是相干波源，R 點不會一直是相消干涉。(1)', r'The amplitude at R keeps changing between 1.0 mm and 5.0 mm. (1)\\With different frequencies the phase difference keeps changing; the sources are no longer coherent, so R does not stay destructive. (1)', '1+1')]))

# ISQ7 難：移後揚聲器
x1, v = 0.25, 340.0
lam = 2 * x1
f = v / lam
assert abs(f - 680) < 1e-9
Q.append(sq(3,
    r'兩個同相揚聲器 A 及 B 發出相同頻率的聲音。一個咪高峰放在 P 點，P 與 A、B 的距離相等。然後把 B 沿 BP 方向慢慢向後移離 P（A 不動），當 B 移動了 0.25 m 時，P 點的聲音第一次變得最微弱。聲速為 340 m s$^{-1}$。（假設 B 移動時，由 B 傳到 P 的聲波振幅的改變可以忽略。）',
    r'Two in-phase loudspeakers A and B emit sound of the same frequency. A microphone is placed at P, which is at equal distances from A and B. Loudspeaker B is then slowly moved backwards along the line BP, away from P (A is fixed). When B has moved 0.25 m, the sound at P becomes softest for the first time. The speed of sound is 340 m s$^{-1}$. (Assume that the change in amplitude at P of the sound from B, as B moves, is negligible.)',
    [P(1, 2, r'解釋為何最初 P 點的聲音響亮。', r'Explain why the sound at P is loud at first.',
       r'程差為 0，兩波同相到達 P，發生建設性干涉。(1)', r'The path difference is 0, so the waves arrive at P in phase: constructive interference. (1)', '1'),
     P(2, 3, r'求聲波的波長。', r'Find the wavelength of the sound.',
       r'第一次最微弱時程差 $=0.25$ m $=\frac{1}{2}\lambda$ (1M)\\$\lambda=0.50$ m (1A)', r'Softest for the first time: path difference $=0.25$ m $=\frac{1}{2}\lambda$ (1M)\\$\lambda=0.50$ m (1A)', '1M+1A'),
     P(2, 2, r'求揚聲器的頻率。', r'Find the frequency of the loudspeakers.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.50}$ (1M) $=680$ Hz (1A)', r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.50}$ (1M) $=680$ Hz (1A)', '1M+1A'),
     P(1, 2, r'由起始位置計，B 共移動多少距離時，P 點的聲音會再次變得最響亮？', r'Measured from its starting position, how far must B be moved in total for the sound at P to become loudest again?',
       r'程差 $=\lambda=0.50$ m，即移動 0.50 m (1)', r'Path difference $=\lambda=0.50$ m, i.e. 0.50 m (1)', '1')]))

# ISQ8 中：P、Q（dist 圖）+ 水變淺
lam, d = 1.2, 4.0
pP, pQ = (8.4, 6.0), (7.5, 9.3)
kP, kQ = (pP[0] - pP[1]) / lam, (pQ[1] - pQ[0]) / lam
lam2 = lam * 0.80
kP2 = (pP[0] - pP[1]) / lam2
assert isint(kP) and ishalf(kQ) and ishalf(kP2)
Q.append(sq(2,
    r'兩個同相浸入器 S$_1$ 及 S$_2$ 產生波長 1.2 cm 的水波。下圖（按比例）顯示水面上兩點 P 和 Q 與兩個浸入器的距離。',
    r'Two in-phase dippers S$_1$ and S$_2$ produce water waves of wavelength 1.2 cm. The figure (drawn to scale) shows the distances of two points P and Q on the water surface from the dippers.',
    [P(2, 2, r'P 點出現哪一種干涉？寫出計算。', r'What type of interference occurs at P? Show your working.',
       r'程差 $=8.40-6.00=2.40$ cm $=2\lambda$ (1M)；建設性干涉 (1A)', r'Path difference $=8.40-6.00=2.40$ cm $=2\lambda$ (1M); constructive interference (1A)', '1M+1A'),
     P(2, 2, r'Q 點出現哪一種干涉？寫出計算。', r'What type of interference occurs at Q? Show your working.',
       r'程差 $=9.30-7.50=1.80$ cm $=1.5\lambda$ (1M)；相消干涉 (1A)', r'Path difference $=9.30-7.50=1.80$ cm $=1.5\lambda$ (1M); destructive interference (1A)', '1M+1A'),
     P(2, 3, r'把水槽內的水變淺，令水波的波速減至原來的 0.80 倍，浸入器的頻率不變。P 點現在出現哪一種干涉？', r'The water in the tank is made shallower so that the wave speed decreases to 0.80 times the original, with the frequency of the dippers unchanged. What type of interference now occurs at P?',
       r'新波長 $=0.80\times1.2=0.96$ cm (1M)\\程差 $=\dfrac{2.40}{0.96}\lambda=2.5\lambda$，相消干涉 (1A)', r'New wavelength $=0.80\times1.2=0.96$ cm (1M)\\path difference $=\dfrac{2.40}{0.96}\lambda=2.5\lambda$, destructive (1A)', '1M+1A')],
    fig=dist(d, [('P', 8.4, 6.0), ('Q', 7.5, 9.3)], n=3)))

# ISQ9 易：兩部馬達
lam, D = 0.80, 2.0
assert ishalf(D / lam)
Q.append(sq(1,
    r'一名學生把兩個浸入器分別裝在兩部獨立的馬達上，並把兩部馬達的頻率都調到約 12 Hz。他發現水面上看不到穩定的干涉圖樣。',
    r'A student fixes two dippers to two separate motors and sets both motors to about 12 Hz. He finds that no stable interference pattern can be seen on the water surface.',
    [P(2, 3, r'解釋為何看不到穩定的干涉圖樣。', r'Explain why no stable interference pattern is seen.',
       r'兩部馬達的頻率不會完全相同，兩波源的相位差不斷改變。(1)\\它們不是相干波源，腹線和節線的位置不斷移動。(1)', r'The two motors do not have exactly the same frequency, so the phase difference between the sources keeps changing. (1)\\They are not coherent, so the positions of the antinodal and nodal lines keep moving. (1)', '1+1'),
     P(1, 2, r'建議一個改善方法。', r'Suggest an improvement.',
       r'把兩個浸入器裝在同一條由一部馬達推動的橫桿上。(1)', r'Fix both dippers to the same bar driven by one motor. (1)', '1'),
     P(2, 2, r'改善後兩個浸入器同相振動，水波的波長為 0.80 cm。水面上 P 點的程差為 2.0 cm。P 點出現哪一種干涉？', r'After the improvement the dippers vibrate in phase and the wavelength is 0.80 cm. The path difference at point P is 2.0 cm. What type of interference occurs at P?',
       r'程差 $=\dfrac{2.0}{0.80}\lambda=2.5\lambda$ (1M)；相消干涉 (1A)', r'Path difference $=\dfrac{2.0}{0.80}\lambda=2.5\lambda$ (1M); destructive interference (1A)', '1M+1A')]))

# ISQ10 難：位移—時間圖
A1, A2, lam, r1 = 2.0, 1.5, 3.0, 20.0
r2 = r1 + 0.5 * lam
Q.append(sq(3,
    r'兩個波源 S$_1$ 及 S$_2$ 產生相同頻率的水波。下圖顯示由 S$_1$ 及 S$_2$ 傳到水面 P 點的兩列波，在 P 點各自引起的位移隨時間的變化。',
    r'Two sources S$_1$ and S$_2$ produce water waves of the same frequency. The graphs show how the displacement at point P on the water surface caused by each of the two waves (from S$_1$ and from S$_2$) varies with time.',
    [P(1, 1, r'兩列波到達 P 點時的相位關係是怎樣的？', r'What is the phase relationship between the two waves arriving at P?',
       r'反相 (1)', r'In antiphase (1)', '1'),
     P(2, 2, r'求 P 點水面合成振動的振幅及週期。', r'Find the amplitude and period of the resultant vibration of the water at P.',
       r'振幅 $=2.0-1.5=0.5$ mm (1)；週期 $=0.20$ s (1)', r'Amplitude $=2.0-1.5=0.5$ mm (1); period $=0.20$ s (1)', '1+1'),
     P(2, 3, r'已知 S$_1$ 及 S$_2$ 同相振動，波長為 3.0 cm，而 S$_1$P $=20.0$ cm。若 S$_2$P 比 S$_1$P 長，求 S$_2$P 的最小可能值。', r'Given that S$_1$ and S$_2$ vibrate in phase, the wavelength is 3.0 cm and S$_1$P $=20.0$ cm. If S$_2$P is longer than S$_1$P, find the smallest possible value of S$_2$P.',
       r'兩波反相到達而波源同相，程差 $=(n+\frac{1}{2})\lambda$，最小為 $0.5\lambda=1.5$ cm (1M)\\S$_2$P $=20.0+1.5=21.5$ cm (1A)', r'The waves arrive in antiphase from in-phase sources, so path difference $=(n+\frac{1}{2})\lambda$; the smallest is $0.5\lambda=1.5$ cm (1M)\\S$_2$P $=20.0+1.5=21.5$ cm (1A)', '1M+1A')],
    **figs(graphs, A1, A2)))
assert abs(r2 - 21.5) < 1e-9

# =====================================================================
# 腹線與節線（pattern）：MC 33、SQ 20、S 13
# =====================================================================
T = 'pattern'
C0 = 1.25   # 圖中兩波源相距 2.5λ

# P1 易：哪一點在腹線上
p1 = [('K', 3.0, 3.5, 'above left'), ('L', 3.5, 3.5, 'above'), ('M', 4.0, 2.5, 'above right'), ('N', 2.5, 4.0, 'above left')]
kinds = {n: (isint(a - b)) for n, a, b, _ in p1}
assert [n for n, v in kinds.items() if v] == ['L']
Q.append(mc(1,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波（俯視圖）。' + WFZ + r'K、L、M、N 四點中，哪一點位於腹線上？',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant (top view). ' + WFE + r' Which of the points K, L, M and N lies on an antinodal line?',
    'L', ['K', 'M', 'N'], 'B',
    r'L 是波谷與波谷相遇的點（程差 0），是建設性干涉，位於腹線上。K、M、N 都是波峰與波谷相遇的點，位於節線上。',
    r'L is where a trough meets a trough (path difference 0): constructive, on an antinodal line. K, M and N are where a crest meets a trough, so they lie on nodal lines.',
    fig=wf('zh', C0, pts=[x for x in p1])))

# P2 中：P 在第幾條節線
Q.append(mc(2,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ + r'由中央腹線向右數，P 點位於哪一條線上？',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant. ' + WFE + r' Counting from the central antinodal line towards the right, on which line does P lie?',
    ('第 2 條節線', 'the 2nd nodal line'), [('第 1 條節線', 'the 1st nodal line'), ('第 2 條腹線', 'the 2nd antinodal line'), ('第 3 條節線', 'the 3rd nodal line')], 'C',
    r'S$_1$P $=4.5\lambda$（波谷），S$_2$P $=3\lambda$（波峰），程差 $=1.5\lambda$，是波峰遇波谷，相消。節線的程差依次為 $0.5\lambda$、$1.5\lambda$、$2.5\lambda$……，所以 P 在第 2 條節線上。',
    r'S$_1$P $=4.5\lambda$ (trough) and S$_2$P $=3\lambda$ (crest), path difference $=1.5\lambda$: crest meets trough, destructive. Nodal lines have path differences $0.5\lambda$, $1.5\lambda$, $2.5\lambda$, ..., so P is on the 2nd nodal line.',
    fig=wf('zh', C0, pts=[('P', 4.5, 3.0, 'above right')])))

# P3 中：哪條曲線是第一條節線
cv3 = [(0, 'P', 'solid'), (-0.5, 'Q', 'solid'), (1.0, 'R', 'solid'), (1.5, 'S', 'solid')]
Q.append(mc(2,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波，以及四條曲線 P、Q、R、S。' + WFZ + r'哪一條曲線是緊貼中央腹線的節線？',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant, and four curves P, Q, R and S. ' + WFE + r' Which curve is the nodal line next to the central antinodal line?',
    'Q', ['P', 'R', 'S'], 'B',
    r'曲線 Q 穿過的點都是波峰遇波谷，程差 $=0.5\lambda$，是第 1 條節線。P 是中央腹線（程差 0）；R 穿過波峰遇波峰的點（程差 $\lambda$），是腹線；S 的程差 $=1.5\lambda$，是第 2 條節線。',
    r'Curve Q passes through points where crests meet troughs with path difference $0.5\lambda$: the 1st nodal line. P is the central antinodal line (0); R passes through crest–crest points (path difference $\lambda$), an antinodal line; S has path difference $1.5\lambda$, the 2nd nodal line.',
    fig=wf('zh', C0, curves=cv3)))

# P4 易
Q.append(mc(1,
    r'兩個同相波源產生水波干涉圖樣。不計中央腹線，由中央向外數的第 3 條腹線上，各點的程差是多少？',
    r'Two in-phase sources produce a water-wave interference pattern. Not counting the central antinodal line, what is the path difference of points on the 3rd antinodal line counted outwards from the centre?',
    r'$3\lambda$', [r'$2\lambda$', r'$2.5\lambda$', r'$3.5\lambda$'], 'D',
    r'中央腹線程差 0，向外依次為 $\lambda$、$2\lambda$、$3\lambda$。A：把中央腹線算作第 1 條；B、C 是節線的程差。',
    r'The central antinodal line has path difference 0, and outwards they are $\lambda$, $2\lambda$, $3\lambda$. A: central line counted as the 1st; B and C are nodal-line values.'))

# P5 易
lam = 1.8
Q.append(mc(1,
    r'兩個同相波源產生波長 1.8 cm 的水波。Q 點位於中央腹線旁的第 2 條腹線上。Q 點的程差是多少？',
    r'Two in-phase sources produce water waves of wavelength 1.8 cm. Point Q lies on the 2nd antinodal line next to the central antinodal line. What is the path difference at Q?',
    sf(2 * lam, 2) + ' cm', [sf(1.5 * lam, 2) + ' cm', sf(lam, 2) + ' cm', sf(2.5 * lam, 2) + ' cm'], 'A',
    r'第 2 條腹線（不計中央）：程差 $=2\lambda=2\times1.8=3.6$ cm。B、D 是節線（$1.5\lambda$、$2.5\lambda$）；C 是第 1 條腹線。',
    r'2nd antinodal line (not counting the central one): path difference $=2\lambda=2\times1.8=3.6$ cm. B and D are nodal values ($1.5\lambda$, $2.5\lambda$); C is the 1st antinodal line.'))

# P6 中：腹線數目
dl = 3.4
assert n_anti(dl) == 7
Q.append(mc(2,
    r'兩個同相波源相距 $3.4\lambda$。在兩個波源之間，共有多少條腹線（包括中央腹線）穿過 S$_1$S$_2$？',
    r'Two in-phase sources are $3.4\lambda$ apart. How many antinodal lines (including the central one) cross S$_1$S$_2$ between the two sources?',
    '7', ['3', '6', '8'], 'C',
    r'腹線的程差 $n\lambda$ 必須小於波源距離 $3.4\lambda$：$n=0,\ \pm1,\ \pm2,\ \pm3$，共 7 條。A：只計一邊；B：漏了中央腹線；D：多計一條。',
    r'The path difference $n\lambda$ of an antinodal line must be less than $3.4\lambda$: $n=0,\ \pm1,\ \pm2,\ \pm3$, giving 7 lines. A: one side only; B: central line missed; D: one too many.'))

# P7 中：節線數目
dl = 2.7
assert n_node(dl) == 6
Q.append(mc(2,
    r'兩個同相波源相距 $2.7\lambda$。干涉圖樣中共有多少條節線？',
    r'Two in-phase sources are $2.7\lambda$ apart. How many nodal lines are there in the interference pattern?',
    '6', ['3', '5', '7'], 'D',
    r'節線程差 $(n+\frac{1}{2})\lambda<2.7\lambda$：$\pm0.5\lambda,\ \pm1.5\lambda,\ \pm2.5\lambda$，共 6 條。A：只計一邊；B：腹線數目（$0,\pm1,\pm2$）；C：多計一條。',
    r'Nodal path differences $(n+\frac{1}{2})\lambda<2.7\lambda$: $\pm0.5\lambda,\ \pm1.5\lambda,\ \pm2.5\lambda$, 6 lines. A: one side only; B: number of antinodal lines ($0,\pm1,\pm2$); C: one too many.'))

# P8 中：由節點距離求波速
sep, f = 0.90, 15.0
lam = 2 * sep
v = f * lam
assert abs(v - 27) < 1e-9
Q.append(mc(2,
    r'兩個同相浸入器以 15 Hz 振動。在兩個浸入器的連線上，相鄰兩條節線與該連線的交點相距 0.90 cm。水波的波速是多少？',
    r'Two in-phase dippers vibrate at 15 Hz. On the line joining the dippers, the points where two adjacent nodal lines cross this line are 0.90 cm apart. What is the speed of the water waves?',
    '27 cm s$^{-1}$', ['13.5 cm s$^{-1}$', '54 cm s$^{-1}$', '0.12 cm s$^{-1}$'], 'A',
    r'在波源連線上，相鄰節點相距 $\frac{\lambda}{2}$：$\lambda=2\times0.90=1.8$ cm；$v=f\lambda=15\times1.8=27$ cm s$^{-1}$。B：把 0.90 cm 當作波長；C：把 0.90 cm 當作 $\frac{\lambda}{4}$；D：$\lambda\div f$。',
    r'On the line joining the sources, adjacent nodes are $\frac{\lambda}{2}$ apart: $\lambda=2\times0.90=1.8$ cm; $v=f\lambda=15\times1.8=27$ cm s$^{-1}$. B: 0.90 cm taken as $\lambda$; C: taken as $\frac{\lambda}{4}$; D: $\lambda\div f$.'))

# P9 中：水變淺
Q.append(mc(2,
    r'在水波槽中，兩個同相浸入器產生干涉圖樣。若把水槽內的水變淺，而浸入器的頻率及位置不變，干涉圖樣會怎樣改變？',
    r'In a ripple tank, two in-phase dippers produce an interference pattern. If the water in the tank is made shallower while the frequency and positions of the dippers are unchanged, how would the pattern change?',
    ('腹線數目增加，相鄰腹線靠得更近', 'There are more antinodal lines and adjacent antinodal lines are closer together.'),
    [('腹線數目減少，相鄰腹線分得更開', 'There are fewer antinodal lines and adjacent antinodal lines are farther apart.'),
     ('圖樣不變，因為頻率不變', 'The pattern is unchanged because the frequency is unchanged.'),
     ('中央腹線變成節線', 'The central antinodal line becomes a nodal line.')], 'B',
    r'水變淺，波速減小，頻率不變，所以波長變短。波源距離以波長計增加，腹線及節線數目增加並靠得更近。C：圖樣取決於波長，不只是頻率；D：波源仍然同相，中央線仍是腹線。',
    r'Shallower water means lower wave speed; with the same frequency the wavelength is shorter. The source separation in wavelengths increases, so there are more antinodal and nodal lines and they are closer together. C: the pattern depends on the wavelength, not just the frequency; D: the sources are still in phase so the central line is still antinodal.'))

# P10 中：判斷題（λ 減半）
Q.append(mc(2,
    r'兩個同相波源產生水波干涉圖樣。若波源距離不變，而波長減半，下列哪些陳述是正確的？\\(1) 節線的數目增加。\\(2) 中央線變成節線。\\(3) 相鄰兩條腹線之間的夾角變小。',
    r'Two in-phase sources produce a water-wave interference pattern. If the source separation is unchanged and the wavelength is halved, which of the following statements are correct?\\(1) The number of nodal lines increases.\\(2) The central line becomes a nodal line.\\(3) The angle between adjacent antinodal lines becomes smaller.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1) 正確：波源距離以波長計加倍，可容納的節線增加。(2) 錯誤：波源仍然同相，中央線程差為 0，仍是腹線。(3) 正確：線數增加，彼此靠得更近。',
    r'(1) Correct: the separation in wavelengths doubles, so more nodal lines fit. (2) Wrong: the sources are still in phase; the central line (path difference 0) is still antinodal. (3) Correct: with more lines they are closer together.'))

# P11 易：節線上的水面
Q.append(mc(1,
    r'兩個同相波源產生振幅相同的水波。在一條節線上，水面的情況是怎樣的？',
    r'Two in-phase sources produce water waves of the same amplitude. What is the water surface like along a nodal line?',
    ('幾乎不振動', 'It hardly vibrates.'),
    [('以最大振幅上下振動', 'It vibrates up and down with maximum amplitude.'),
     ('一直是波谷', 'It is a trough all the time.'),
     ('一直是波峰', 'It is a crest all the time.')], 'D',
    r'節線上每一點都是波峰遇波谷，兩波互相抵消，水面幾乎靜止。A 是腹線上的情況；B、C：沒有一點會一直是波谷或波峰。',
    r'Every point on a nodal line has a crest meeting a trough, so the waves cancel and the water is almost still. A describes an antinodal line; B, C: no point stays at a trough or a crest.'))

# P12 易：反相，第一條腹線
lam = 2.0
Q.append(mc(1,
    r'兩個浸入器以相同頻率但反相振動，產生波長 2.0 cm 的水波。緊貼中央線的一條腹線上，各點的程差是多少？',
    r'Two dippers vibrate with the same frequency but in antiphase, producing water waves of wavelength 2.0 cm. What is the path difference of points on the antinodal line next to the central line?',
    '1.0 cm', ['0', '2.0 cm', '0.5 cm'], 'A',
    r'反相波源：中央線（程差 0）是節線；腹線的程差為 $(n+\frac{1}{2})\lambda$，緊貼中央的是 $0.5\lambda=1.0$ cm。B：反相時中央線不是腹線；C：同相波源的答案；D：$\frac{\lambda}{4}$。',
    r'Antiphase sources: the central line (path difference 0) is nodal; antinodal lines have $(n+\frac{1}{2})\lambda$, so the one next to the centre has $0.5\lambda=1.0$ cm. B: the central line is not antinodal here; C: in-phase answer; D: $\frac{\lambda}{4}$.'))

# P13 難：反相，腹線數目
dl = 2.4
assert n_anti(dl, anti=True) == 4 and n_anti(dl) == 5
Q.append(mc(3,
    r'兩個反相波源相距 $2.4\lambda$。共有多少條腹線穿過兩個波源之間的連線？',
    r'Two sources vibrating in antiphase are $2.4\lambda$ apart. How many antinodal lines cross the line joining the two sources between them?',
    '4', ['2', '5', '3'], 'A',
    r'反相時腹線的程差為 $(n+\frac{1}{2})\lambda<2.4\lambda$：$\pm0.5\lambda,\ \pm1.5\lambda$，共 4 條。B：只計一邊；C：用了同相波源的條件（$0,\pm1,\pm2$）；D：把中央節線也算作腹線。',
    r'For antiphase sources antinodal lines have $(n+\frac{1}{2})\lambda<2.4\lambda$: $\pm0.5\lambda,\ \pm1.5\lambda$, 4 lines. B: one side only; C: in-phase condition used ($0,\pm1,\pm2$); D: the central nodal line counted as antinodal.'))

# P14 易：數圓求程差
Q.append(mc(1,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ + r'R 點的程差是多少？',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant. ' + WFE + r' What is the path difference at R?',
    r'$2\lambda$', [r'$\lambda$', r'$1.5\lambda$', r'$8\lambda$'], 'B',
    r'由波源向外數波峰：S$_1$R $=5\lambda$，S$_2$R $=3\lambda$，程差 $=2\lambda$。D 是兩者之和；A、C 是數錯波峰或把波谷也當作一個波長。',
    r'Counting crests outwards: S$_1$R $=5\lambda$ and S$_2$R $=3\lambda$, so the path difference is $2\lambda$. D is the sum; A and C come from miscounting or counting troughs as whole wavelengths.',
    fig=wf('zh', C0, pts=[('R', 5.0, 3.0, 'above right')])))

# P15 易：波峰遇波峰、波谷遇波谷
Q.append(mc(1,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ + r'X 和 Y 兩點出現哪一種干涉？',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant. ' + WFE + r' What type of interference occurs at X and at Y?',
    ('X：建設性；Y：建設性', 'X: constructive; Y: constructive'),
    [('X：建設性；Y：相消', 'X: constructive; Y: destructive'),
     ('X：相消；Y：建設性', 'X: destructive; Y: constructive'),
     ('X：相消；Y：相消', 'X: destructive; Y: destructive')], 'C',
    r'X 是波峰遇波峰（程差 $\lambda$），Y 是波谷遇波谷（程差 $\lambda$），兩者都是建設性干涉。A 的常見錯誤是以為波谷遇波谷會互相抵消。',
    r'X is crest meets crest (path difference $\lambda$) and Y is trough meets trough (path difference $\lambda$); both are constructive. The common error in A is thinking that two troughs cancel.',
    fig=wf('zh', C0, pts=[('X', 3.0, 4.0, 'above left'), ('Y', 3.5, 2.5, 'above right')])))

# P16 難：方格，P 在哪條線
# S1(0,0) S2(5,0) P(5,12)：S1P=13, S2P=12, Δ=1 cm, λ=0.4 cm → 2.5λ
r1, r2, lam = math.hypot(5, 12), 12.0, 0.4
k = (r1 - r2) / lam
assert abs(r1 - 13) < 1e-9 and ishalf(k) and abs(k - 2.5) < 1e-9
Q.append(mc(3,
    r'下圖中，兩個同相波源 S$_1$ 及 S$_2$ 及水面上一點 P 位於方格上，每小格的邊長代表 1.0 cm。水波的波長為 0.40 cm。由中央腹線向外數，P 點位於哪一條線上？',
    r'In the figure, two in-phase sources S$_1$ and S$_2$ and a point P on the water surface lie on a grid in which each small square has sides representing 1.0 cm. The wavelength of the water waves is 0.40 cm. Counting outwards from the central antinodal line, on which line does P lie?',
    ('第 3 條節線', 'the 3rd nodal line'),
    [('第 2 條節線', 'the 2nd nodal line'), ('第 2 條腹線', 'the 2nd antinodal line'), ('第 3 條腹線', 'the 3rd antinodal line')], 'D',
    r'S$_2$P $=12.0$ cm；S$_1$P $=\sqrt{5^2+12^2}=13.0$ cm；程差 $=1.0$ cm $=\dfrac{1.0}{0.40}\lambda=2.5\lambda$，在第 3 條節線上（$0.5\lambda$、$1.5\lambda$、$2.5\lambda$）。A：數錯次序；B、C：把 $2.5\lambda$ 當作腹線。',
    r'S$_2$P $=12.0$ cm; S$_1$P $=\sqrt{5^2+12^2}=13.0$ cm; path difference $=1.0$ cm $=\dfrac{1.0}{0.40}\lambda=2.5\lambda$, the 3rd nodal line ($0.5\lambda$, $1.5\lambda$, $2.5\lambda$). A: miscounted; B, C: $2.5\lambda$ wrongly treated as antinodal.',
    fig=grid(5, 12, [('S$_1$', 0, 0, 'below left', 'src'), ('S$_2$', 5, 0, 'below right', 'src'), ('P', 5, 12, 'right', 'pt')], q=0.32)))

# P17 中：第二次微弱 → 頻率
D2, v = 0.75, 340.0
lam = D2 / 1.5
f = v / lam
assert abs(f - 680) < 1e-9
Q.append(mc(2,
    r'兩個同相揚聲器發出相同頻率的聲音。一名學生由兩個揚聲器連線的垂直平分線上一點出發，沿與連線平行的直線向一邊行走。他第二次聽到聲音變得最微弱時，與兩個揚聲器的距離相差 0.75 m。聲速為 340 m s$^{-1}$。揚聲器的頻率是多少？',
    r'Two in-phase loudspeakers emit sound of the same frequency. A student starts from a point on the perpendicular bisector of the line joining them and walks to one side along a line parallel to it. When the sound becomes softest for the second time, he is 0.75 m farther from one loudspeaker than from the other. The speed of sound is 340 m s$^{-1}$. What is the frequency of the loudspeakers?',
    '680 Hz', ['227 Hz', '453 Hz', '1130 Hz'], 'C',
    r'第二個最微弱位置在第 2 條節線上，程差 $=1.5\lambda=0.75$ m，$\lambda=0.50$ m，$f=\dfrac{340}{0.50}=680$ Hz。A：誤用 $0.5\lambda$；B：誤用 $\lambda$；D：誤用 $2.5\lambda$。',
    r'The second softest position is on the 2nd nodal line: $1.5\lambda=0.75$ m, $\lambda=0.50$ m, $f=\dfrac{340}{0.50}=680$ Hz. A: $0.5\lambda$ used; B: $\lambda$ used; D: $2.5\lambda$ used.'))
assert sf(340 / 1.5, 3) == '227' and sf(340 / 0.75, 3) == '453' and sf(340 / 0.3, 3) == '1130'

# P18 中：其中一個波源停止
Q.append(mc(2,
    r'兩個同相波源產生振幅相同的水波，P 點位於一條節線上。若突然把其中一個波源關掉，過了一會兒，P 點的水面會怎樣？',
    r'Two in-phase sources produce water waves of the same amplitude and point P lies on a nodal line. If one of the sources is suddenly switched off, what happens to the water at P after a while?',
    ('開始上下振動，振幅等於單一波源的波的振幅', 'It starts to vibrate with the amplitude of the waves from one source.'),
    [('仍然靜止，因為 P 在節線上', 'It stays still because P is on a nodal line.'),
     ('以兩倍單一波源振幅振動', 'It vibrates with twice the amplitude due to one source.'),
     ('一直停留在波峰位置', 'It stays at a crest.')], 'A',
    r'節線上的靜止是兩列波互相抵消的結果。只剩一個波源時沒有干涉，P 點隨該列波振動，振幅等於該波的振幅。B：沒有第二列波，不能抵消；C：兩倍振幅是建設性干涉。',
    r'The stillness on a nodal line is due to the two waves cancelling. With only one source there is no interference, so P vibrates with the amplitude of that wave. B: no second wave to cancel; C: twice the amplitude needs constructive interference.'))

# P19 易：判斷題（節線）
Q.append(mc(1,
    r'下列有關兩個同相波源產生的干涉圖樣中節線的陳述，哪些是正確的？\\(1) 同一條節線上各點的程差相同。\\(2) 節線都是直線。\\(3) 相鄰的節線與腹線，程差相差 $0.5\lambda$。',
    r'Which of the following statements about the nodal lines in the interference pattern of two in-phase sources are correct?\\(1) All points on the same nodal line have the same path difference.\\(2) All nodal lines are straight lines.\\(3) The path differences of adjacent nodal and antinodal lines differ by $0.5\lambda$.',
    st('13'), [st('1'), st('3'), st('123')], 'B',
    r'(1) 正確：節線就是程差為某一個 $(n+\frac{1}{2})\lambda$ 的點連成的線。(2) 錯誤：只有中央線是直線，其他線是曲線（遠離波源時接近直線）。(3) 正確：例如 $\lambda$ 與 $1.5\lambda$。',
    r'(1) Correct: a nodal line joins points with one particular path difference $(n+\frac{1}{2})\lambda$. (2) Wrong: only the central line is straight; the others are curves (nearly straight far from the sources). (3) Correct: e.g. $\lambda$ and $1.5\lambda$.'))

# P20 中：距離加倍
assert n_anti(1.6) == 3 and n_anti(3.2) == 7
Q.append(mc(2,
    r'兩個同相波源相距 $1.6\lambda$。若把波源的距離加倍（波長不變），穿過兩個波源之間連線的腹線（包括中央腹線）數目會怎樣改變？',
    r'Two in-phase sources are $1.6\lambda$ apart. If the source separation is doubled (wavelength unchanged), how does the number of antinodal lines (including the central one) crossing the line between the sources change?',
    ('由 3 條增至 7 條', 'from 3 to 7'), [('由 3 條增至 6 條', 'from 3 to 6'), ('由 2 條增至 6 條', 'from 2 to 6'), ('由 3 條增至 5 條', 'from 3 to 5')], 'D',
    r'相距 $1.6\lambda$：$n=0,\pm1$，共 3 條；相距 $3.2\lambda$：$n=0,\pm1,\pm2,\pm3$，共 7 條。A：誤以為數目加倍；B：漏了中央腹線；C：只加了 $\pm2$。',
    r'At $1.6\lambda$: $n=0,\pm1$, 3 lines; at $3.2\lambda$: $n=0,\pm1,\pm2,\pm3$, 7 lines. A: number simply doubled; B: central line missed; C: only $\pm2$ added.'))

# P21 難：頻率 8→12 Hz
d, v = 7.0, 24.0
l1, l2 = v / 8, v / 12
assert n_anti(d / l1) == 5 and n_anti(d / l2) == 7
Q.append(mc(3,
    r'兩個同相浸入器相距 7.0 cm，水波的波速為 24 cm s$^{-1}$。把浸入器的頻率由 8.0 Hz 提高至 12 Hz。穿過兩個浸入器之間連線的腹線（包括中央腹線）數目會怎樣改變？',
    r'Two in-phase dippers are 7.0 cm apart and the speed of the water waves is 24 cm s$^{-1}$. The frequency of the dippers is increased from 8.0 Hz to 12 Hz. How does the number of antinodal lines (including the central one) crossing the line between the dippers change?',
    ('由 5 條增至 7 條', 'from 5 to 7'), [('由 4 條增至 6 條', 'from 4 to 6'), ('由 7 條減至 5 條', 'from 7 to 5'), ('由 5 條增至 6 條', 'from 5 to 6')], 'A',
    r'8.0 Hz：$\lambda=3.0$ cm，$d=2.33\lambda$，$n=0,\pm1,\pm2$，共 5 條。12 Hz：$\lambda=2.0$ cm，$d=3.5\lambda$，$n=0,\pm1,\pm2,\pm3$，共 7 條。B：漏了中央腹線；C：以為頻率高、線較少；D：只計一邊增加。',
    r'8.0 Hz: $\lambda=3.0$ cm, $d=2.33\lambda$, $n=0,\pm1,\pm2$, 5 lines. 12 Hz: $\lambda=2.0$ cm, $d=3.5\lambda$, $n=0,\pm1,\pm2,\pm3$, 7 lines. B: central line missed; C: wrong direction; D: increase counted on one side only.'))

# P22 中：第 2 條節線求 λ
r1, r2 = 23.0, 19.4
lam = (r1 - r2) / 1.5
assert abs(lam - 2.4) < 1e-9
Q.append(mc(2,
    r'兩個同相波源 S$_1$ 及 S$_2$ 產生水波。P 點位於中央腹線旁的第 2 條節線上，S$_1$P $=23.0$ cm，S$_2$P $=19.4$ cm。水波的波長是多少？',
    r'Two in-phase sources S$_1$ and S$_2$ produce water waves. Point P lies on the 2nd nodal line next to the central antinodal line, with S$_1$P $=23.0$ cm and S$_2$P $=19.4$ cm. What is the wavelength of the water waves?',
    '2.4 cm', ['1.8 cm', '3.6 cm', '1.44 cm'], 'B',
    r'第 2 條節線程差 $=1.5\lambda=23.0-19.4=3.6$ cm，$\lambda=2.4$ cm。A：用了 $2\lambda$；C：用了 $\lambda$；D：用了 $2.5\lambda$。',
    r'2nd nodal line: $1.5\lambda=23.0-19.4=3.6$ cm, so $\lambda=2.4$ cm. A: $2\lambda$ used; C: $\lambda$ used; D: $2.5\lambda$ used.'))
assert sf(3.6 / 2.5, 3) == '1.44'

# P23 中：中點至最近節點
d, lam = 8.0, 2.0
Q.append(mc(2,
    r'兩個同相波源 S$_1$ 及 S$_2$ 相距 8.0 cm，產生波長 2.0 cm 的水波。M 是 S$_1$S$_2$ 的中點。在 S$_1$S$_2$ 上，與 M 最接近的相消干涉點跟 M 相距多少？',
    r'Two in-phase sources S$_1$ and S$_2$ are 8.0 cm apart and produce water waves of wavelength 2.0 cm. M is the mid-point of S$_1$S$_2$. On S$_1$S$_2$, how far from M is the point of destructive interference nearest to M?',
    '0.50 cm', ['1.0 cm', '2.0 cm', '0.25 cm'], 'C',
    r'在 S$_1$S$_2$ 上，點由 M 移動 $x$，程差改變 $2x$。最接近的相消點程差 $=0.5\lambda=1.0$ cm，所以 $2x=1.0$，$x=0.50$ cm（即 $\frac{\lambda}{4}$）。A：把程差當作移動距離；B：$\lambda$；D：$\frac{\lambda}{8}$。',
    r'Moving a distance $x$ from M along S$_1$S$_2$ changes the path difference by $2x$. The nearest destructive point has $0.5\lambda=1.0$ cm, so $2x=1.0$ and $x=0.50$ cm (i.e. $\frac{\lambda}{4}$). A: the path difference taken as the distance moved; B: $\lambda$; D: $\frac{\lambda}{8}$.'))

# P24 難：S1S2 上相消點數目（cm）
d, lam = 4.0, 1.5
cnt = 2 * sum(1 for n in range(20) if (n + 0.5) * lam < d)
assert cnt == 6
Q.append(mc(3,
    r'兩個同相波源 S$_1$ 及 S$_2$ 相距 4.0 cm，產生波長 1.5 cm 的水波。在 S$_1$ 與 S$_2$ 之間的連線上（不包括兩個波源），共有多少個相消干涉點？',
    r'Two in-phase sources S$_1$ and S$_2$ are 4.0 cm apart and produce water waves of wavelength 1.5 cm. How many points of destructive interference are there on the line between S$_1$ and S$_2$ (excluding the sources)?',
    '6', ['3', '5', '7'], 'D',
    r'程差 $(n+\frac{1}{2})\lambda$ 必須小於 4.0 cm：0.75、2.25、3.75 cm（3.75 < 4.0），兩邊各 3 個，共 6 個。A：只計一邊；B：腹點數目；C：多計一個。',
    r'Path differences $(n+\frac{1}{2})\lambda$ less than 4.0 cm: 0.75, 2.25 and 3.75 cm, three on each side, 6 in total. A: one side only; B: number of antinodal points; C: one too many.'))

# P25 易：水波槽屏幕上的節線
Q.append(mc(1,
    r'在水波槽中，兩個同相浸入器產生干涉圖樣。燈光從上方照射，水波的影子投射在水槽下方的白紙上。沿着節線的區域在白紙上看起來是怎樣的？',
    r'In a ripple tank, two in-phase dippers produce an interference pattern. Light shines from above and the shadows of the waves are projected onto white paper below the tank. What do the regions along the nodal lines look like on the paper?',
    ('均勻的灰色，看不到明暗條紋', 'uniformly grey, with no bright and dark bands'),
    [('明暗對比最強烈', 'with the strongest bright–dark contrast'),
     ('完全黑暗', 'completely dark'),
     ('只見明亮的條紋', 'with bright bands only')], 'A',
    r'節線上的水面幾乎靜止，沒有波峰（聚光成亮紋）和波谷（成暗紋），所以看起來是均勻的灰色。B 是腹線的情況。',
    r'The water along a nodal line is almost still, with no crests (which focus light into bright bands) or troughs (dark bands), so it looks uniformly grey. B describes an antinodal line.'))

# P26 易：令中央線變節線
Q.append(mc(1,
    r'兩個同相浸入器產生干涉圖樣，中央線是腹線。下列哪一項改變會令中央線變成節線？',
    r'Two in-phase dippers produce an interference pattern in which the central line is antinodal. Which of the following changes would make the central line a nodal line?',
    ('令兩個浸入器反相振動', 'making the dippers vibrate in antiphase'),
    [('提高浸入器的頻率', 'increasing the frequency of the dippers'),
     ('增加兩個浸入器的距離', 'increasing the separation of the dippers'),
     ('增加其中一個浸入器的振幅', 'increasing the amplitude of one dipper')], 'B',
    r'中央線程差為 0；反相時兩波在該處總是波峰遇波谷，變成節線。改變頻率或距離只會改變線的數目和疏密；改變振幅不會改變線的位置。',
    r'The central line has zero path difference; with antiphase sources a crest always meets a trough there, so it becomes nodal. Changing the frequency or the separation only changes the number and spacing of the lines; changing an amplitude does not move the lines.'))

# P27 中：反相波源圖，中央線
Q.append(mc(2,
    r'下圖顯示兩個反相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ + r'下列哪一項正確描述 S$_1$S$_2$ 的垂直平分線？',
    r'The figure shows the water waves produced by two sources S$_1$ and S$_2$ vibrating in antiphase at a certain instant. ' + WFE + r' Which of the following correctly describes the perpendicular bisector of S$_1$S$_2$?',
    ('節線；線上 S$_1$ 的波峰總是遇上 S$_2$ 的波谷', 'a nodal line; on it a crest from S$_1$ always meets a trough from S$_2$'),
    [('腹線；線上 S$_1$ 的波峰總是遇上 S$_2$ 的波峰', 'an antinodal line; on it a crest from S$_1$ always meets a crest from S$_2$'),
     ('腹線；因為線上各點的程差是 0', 'an antinodal line, because the path difference on it is 0'),
     (r'節線；因為線上各點的程差是 $0.5\lambda$', r'a nodal line, because the path difference on it is $0.5\lambda$')], 'C',
    r'垂直平分線上程差為 0，但波源反相，圖中 S$_1$ 的實線（波峰）與 S$_2$ 的虛線（波谷）在線上相交，所以是節線。A、B：同相波源才是腹線；D：程差是 0，不是 $0.5\lambda$。',
    r'On the perpendicular bisector the path difference is 0, but the sources are in antiphase: in the figure the solid lines (crests) of S$_1$ cross the dashed lines (troughs) of S$_2$ there, so it is nodal. A, B: true only for in-phase sources; D: the path difference is 0, not $0.5\lambda$.',
    fig=wf('zh', C0, anti=True)))

# P28 中：相鄰兩條腹線，求波速
dP, dQ, f = 2.2, 4.4, 10.0
lam = dQ - dP
v = f * lam
assert abs(v - 22) < 1e-9
Q.append(mc(2,
    r'兩個同相浸入器以 10 Hz 振動。P 和 Q 兩點位於中央腹線同一邊兩條相鄰的腹線上。P 點與兩個浸入器的距離相差 2.2 cm，Q 點的則相差 4.4 cm。水波的波速是多少？',
    r'Two in-phase dippers vibrate at 10 Hz. Points P and Q lie on two adjacent antinodal lines on the same side of the central antinodal line. P is 2.2 cm farther from one dipper than from the other, and for Q the difference is 4.4 cm. What is the speed of the water waves?',
    '22 cm s$^{-1}$', ['11 cm s$^{-1}$', '44 cm s$^{-1}$', '66 cm s$^{-1}$'], 'D',
    r'相鄰腹線的程差相差 $\lambda$：$\lambda=4.4-2.2=2.2$ cm；$v=f\lambda=10\times2.2=22$ cm s$^{-1}$。A：把程差之差當作 $2\lambda$；B：把 4.4 cm 當作波長；C：把兩個程差相加。',
    r'Adjacent antinodal lines differ in path difference by $\lambda$: $\lambda=4.4-2.2=2.2$ cm; $v=f\lambda=10\times2.2=22$ cm s$^{-1}$. A: the difference taken as $2\lambda$; B: 4.4 cm taken as $\lambda$; C: the two path differences added.'))

# P29 難：微弱 → 可能頻率
D, v = 0.34, 340.0
ok = [f for f in (1000, 1500, 2000, 3000) if ishalf(D * f / v)]
assert ok == [1500]
Q.append(mc(3,
    r'兩個同相揚聲器發出相同頻率的聲音。一名學生在與兩個揚聲器分別相距 5.10 m 及 4.76 m 的位置聽到最微弱的聲音。聲速為 340 m s$^{-1}$。揚聲器的頻率可能是多少？',
    r'Two in-phase loudspeakers emit sound of the same frequency. A student hears the softest sound at a position 5.10 m and 4.76 m from the two loudspeakers. The speed of sound is 340 m s$^{-1}$. What could the frequency of the loudspeakers be?',
    '1500 Hz', ['1000 Hz', '2000 Hz', '3000 Hz'], 'B',
    r'程差 $=5.10-4.76=0.34$ m $=(n+\frac{1}{2})\lambda$；$f=\dfrac{v}{\lambda}=\dfrac{340(n+\frac{1}{2})}{0.34}=1000(n+\frac{1}{2})$ Hz，即 500、1500、2500 Hz……。1000、2000、3000 Hz 令程差為 $\lambda$、$2\lambda$、$3\lambda$，聲音響亮。',
    r'Path difference $=5.10-4.76=0.34$ m $=(n+\frac{1}{2})\lambda$; $f=\dfrac{v}{\lambda}=\dfrac{340(n+\frac{1}{2})}{0.34}=1000(n+\frac{1}{2})$ Hz, i.e. 500, 1500, 2500 Hz, .... 1000, 2000 and 3000 Hz give $\lambda$, $2\lambda$ and $3\lambda$ — loud.'))

# P30 易：令腹線分開
Q.append(mc(1,
    r'兩個同相浸入器在水波槽中產生干涉圖樣。下列哪一項改變會令相鄰的腹線分得更開？',
    r'Two in-phase dippers produce an interference pattern in a ripple tank. Which of the following changes would make adjacent antinodal lines farther apart?',
    ('降低浸入器的頻率', 'decreasing the frequency of the dippers'),
    [('提高浸入器的頻率', 'increasing the frequency of the dippers'),
     ('增加兩個浸入器的距離', 'increasing the separation of the dippers'),
     ('增加浸入器的振幅', 'increasing the amplitude of the dippers')], 'C',
    r'降低頻率，波長變長，波源距離以波長計減少，腹線數目減少並分得更開。A、B 會令腹線更密；D 不影響線的位置。',
    r'A lower frequency gives a longer wavelength, so the separation in wavelengths decreases and there are fewer, more widely spaced antinodal lines. A and B make the lines closer; D does not affect the positions of the lines.'))

# P31 中：哪一條是程差 2λ 的腹線
cv31 = [(-1.5, 'P', 'solid'), (-0.5, 'Q', 'solid'), (1.0, 'R', 'solid'), (2.0, 'S', 'solid')]
Q.append(mc(2,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波，以及四條曲線 P、Q、R、S。' + WFZ + r'哪一條曲線是程差為 $2\lambda$ 的腹線？',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant, and four curves P, Q, R and S. ' + WFE + r' Which curve is the antinodal line with a path difference of $2\lambda$?',
    'S', ['P', 'Q', 'R'], 'D',
    r'S 穿過的點都是波峰遇波峰或波谷遇波谷，而且與 S$_1$、S$_2$ 的距離相差 2 個波長。P、Q 穿過波峰遇波谷的點（程差 $1.5\lambda$、$0.5\lambda$），是節線；R 是程差 $\lambda$ 的腹線。',
    r'S passes through crest–crest and trough–trough points whose distances from S$_1$ and S$_2$ differ by 2 wavelengths. P and Q pass through crest–trough points (path differences $1.5\lambda$ and $0.5\lambda$), so they are nodal lines; R is the antinodal line with path difference $\lambda$.',
    fig=wf('zh', C0, curves=cv31)))

# P32 中：其中一個振幅減小
Q.append(mc(2,
    r'兩個同相浸入器產生振幅相同的水波，形成清晰的干涉圖樣。若把其中一個浸入器稍為提高，令它產生的水波振幅減小（頻率不變），下列哪些陳述是正確的？\\(1) 節線上的水面開始輕微振動。\\(2) 腹線上的振幅減小。\\(3) 腹線和節線的位置改變。',
    r'Two in-phase dippers produce water waves of the same amplitude, forming a clear interference pattern. If one dipper is raised slightly so that the amplitude of its waves decreases (frequency unchanged), which of the following statements are correct?\\(1) The water along the nodal lines starts to vibrate slightly.\\(2) The amplitude along the antinodal lines decreases.\\(3) The positions of the antinodal and nodal lines change.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'(1) 正確：兩波振幅不同，相消後仍有剩餘振幅。(2) 正確：腹線振幅 = 兩振幅之和，減小。(3) 錯誤：線的位置只取決於程差（波長及波源位置），與振幅無關。',
    r'(1) Correct: with unequal amplitudes the cancellation is incomplete. (2) Correct: the antinodal amplitude is the sum of the two amplitudes, which decreases. (3) Wrong: the positions depend only on the path difference (wavelength and source positions), not on amplitude.'))

# P33 中：方格，哪個 λ 令 P 在節線
# S1(0,0) S2(4,0) P(4,3)：S1P=5, S2P=3, Δ=2 cm
D = math.hypot(4, 3) - 3
opts33 = {'0.80 cm': 0.8, '1.0 cm': 1.0, '0.50 cm': 0.5, '0.67 cm': 2 / 3}
assert [k for k, x in opts33.items() if ishalf(D / x)] == ['0.80 cm']
Q.append(mc(2,
    r'下圖中，兩個同相波源 S$_1$ 及 S$_2$ 及水面上一點 P 位於方格上，每小格的邊長代表 1.0 cm。若要 P 點位於一條節線上，水波的波長可以是多少？',
    r'In the figure, two in-phase sources S$_1$ and S$_2$ and a point P on the water surface lie on a grid in which each small square has sides representing 1.0 cm. For P to lie on a nodal line, what could the wavelength of the water waves be?',
    '0.80 cm', ['1.0 cm', '0.50 cm', '0.67 cm'], 'A',
    r'S$_2$P $=3.0$ cm，S$_1$P $=\sqrt{4^2+3^2}=5.0$ cm，程差 $=2.0$ cm。節線：$2.0=(n+\frac{1}{2})\lambda$，$\lambda=4.0,\ 1.33,\ 0.80,\dots$ cm，所以 0.80 cm（$2.5\lambda$）可行。1.0、0.50、0.67 cm 令程差為 $2\lambda$、$4\lambda$、$3\lambda$，P 在腹線上。',
    r'S$_2$P $=3.0$ cm, S$_1$P $=\sqrt{4^2+3^2}=5.0$ cm, path difference $=2.0$ cm. Nodal: $2.0=(n+\frac{1}{2})\lambda$, $\lambda=4.0,\ 1.33,\ 0.80,\dots$ cm, so 0.80 cm ($2.5\lambda$) works. 1.0, 0.50 and 0.67 cm give $2\lambda$, $4\lambda$ and $3\lambda$, which put P on antinodal lines.',
    fig=grid(4, 3, [('S$_1$', 0, 0, 'below left', 'src'), ('S$_2$', 4, 0, 'below right', 'src'), ('P', 4, 3, 'above right', 'pt')], q=0.8)))

# ---------------- pattern S ----------------
# PS1 中
assert n_anti(4.6) == 9
Q.append(s(2, 2, 3,
    r'兩個同相波源相距 $4.6\lambda$。求穿過兩個波源之間連線的腹線數目（包括中央腹線）。',
    r'Two in-phase sources are $4.6\lambda$ apart. Find the number of antinodal lines (including the central one) crossing the line between the two sources.',
    r'腹線程差 $n\lambda<4.6\lambda$：$n=0,\pm1,\pm2,\pm3,\pm4$ (1M)\\共 9 條 (1A)',
    r'Antinodal lines need $n\lambda<4.6\lambda$: $n=0,\pm1,\pm2,\pm3,\pm4$ (1M)\\9 lines (1A)'))

# PS2 易
lam = 2.4
Q.append(s(1, 2, 3,
    r'兩個同相波源產生波長 2.4 cm 的水波。求中央腹線旁第 2 條節線上各點的程差（以 cm 表示）。',
    r'Two in-phase sources produce water waves of wavelength 2.4 cm. Find the path difference (in cm) of points on the 2nd nodal line next to the central antinodal line.',
    r'第 2 條節線：程差 $=1.5\lambda$ (1M)\\$=1.5\times2.4=3.6$ cm (1A)',
    r'2nd nodal line: path difference $=1.5\lambda$ (1M)\\$=1.5\times2.4=3.6$ cm (1A)'))

# PS3 中
f, v = 20.0, 30.0
lam = v / f
Q.append(s(2, 2, 4,
    r'兩個同相浸入器以 20 Hz 振動，水波的波速為 30 cm s$^{-1}$。求在兩個浸入器的連線上，相鄰兩條腹線與該連線交點之間的距離。',
    r'Two in-phase dippers vibrate at 20 Hz and the speed of the water waves is 30 cm s$^{-1}$. Find the distance between the points where two adjacent antinodal lines cross the line joining the dippers.',
    r'$\lambda=\dfrac{30}{20}=1.5$ cm (1M)\\距離 $=\dfrac{\lambda}{2}=0.75$ cm (1A)',
    r'$\lambda=\dfrac{30}{20}=1.5$ cm (1M)\\distance $=\dfrac{\lambda}{2}=0.75$ cm (1A)'))

# PS4 中
r1, r2 = 30.0, 24.6
lam = (r1 - r2) / 3
assert abs(lam - 1.8) < 1e-9
Q.append(s(2, 2, 4,
    r'兩個同相波源 S$_1$ 及 S$_2$ 產生水波。P 點位於中央腹線旁的第 3 條腹線上（不計中央腹線），S$_1$P $=30.0$ cm，S$_2$P $=24.6$ cm。求水波的波長。',
    r'Two in-phase sources S$_1$ and S$_2$ produce water waves. Point P lies on the 3rd antinodal line next to the central antinodal line (not counting the central one), with S$_1$P $=30.0$ cm and S$_2$P $=24.6$ cm. Find the wavelength.',
    r'程差 $=30.0-24.6=5.4$ cm $=3\lambda$ (1M)\\$\lambda=1.8$ cm (1A)',
    r'Path difference $=30.0-24.6=5.4$ cm $=3\lambda$ (1M)\\$\lambda=1.8$ cm (1A)'))

# PS5 中
D1, v = 0.20, 340.0
lam = 2 * D1
f = v / lam
assert abs(f - 850) < 1e-9
Q.append(s(2, 3, 4,
    r'兩個同相揚聲器發出相同頻率的聲音。一名學生由兩個揚聲器連線的垂直平分線上出發，沿與連線平行的直線行走。他第一次聽到最微弱的聲音時，與兩個揚聲器的距離相差 0.20 m。聲速為 340 m s$^{-1}$，求揚聲器的頻率。',
    r'Two in-phase loudspeakers emit sound of the same frequency. A student starts on the perpendicular bisector of the line joining them and walks along a line parallel to it. When he first hears the softest sound, he is 0.20 m farther from one loudspeaker than from the other. The speed of sound is 340 m s$^{-1}$. Find the frequency of the loudspeakers.',
    r'第一個最微弱位置：程差 $=0.5\lambda=0.20$ m (1M)\\$\lambda=0.40$ m (1M)\\$f=\dfrac{340}{0.40}=850$ Hz (1A)',
    r'First softest position: path difference $=0.5\lambda=0.20$ m (1M)\\$\lambda=0.40$ m (1M)\\$f=\dfrac{340}{0.40}=850$ Hz (1A)'))

# PS6 難
d, f, v = 9.0, 14.0, 35.0
lam = v / f
assert abs(d / lam - 3.6) < 1e-9 and n_node(3.6) == 8
Q.append(s(3, 3, 5,
    r'兩個同相浸入器相距 9.0 cm，以 14 Hz 振動，水波的波速為 35 cm s$^{-1}$。求干涉圖樣中節線的數目。',
    r'Two in-phase dippers 9.0 cm apart vibrate at 14 Hz and the speed of the water waves is 35 cm s$^{-1}$. Find the number of nodal lines in the interference pattern.',
    r'$\lambda=\dfrac{35}{14}=2.5$ cm，波源距離 $=\dfrac{9.0}{2.5}\lambda=3.6\lambda$ (1M)\\節線程差 $(n+\frac{1}{2})\lambda<3.6\lambda$：$\pm0.5\lambda,\pm1.5\lambda,\pm2.5\lambda,\pm3.5\lambda$ (1M)\\共 8 條 (1A)',
    r'$\lambda=\dfrac{35}{14}=2.5$ cm, separation $=\dfrac{9.0}{2.5}\lambda=3.6\lambda$ (1M)\\nodal lines need $(n+\frac{1}{2})\lambda<3.6\lambda$: $\pm0.5\lambda,\pm1.5\lambda,\pm2.5\lambda,\pm3.5\lambda$ (1M)\\8 lines (1A)'))

# PS7 易：圖
Q.append(s(1, 2, 3,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ + r'寫出 T 點的程差（以 $\lambda$ 表示），並指出 T 點位於腹線還是節線上。',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant. ' + WFE + r' Write down the path difference at T in terms of $\lambda$, and state whether T lies on an antinodal line or a nodal line.',
    r'S$_1$T $=2\lambda$，S$_2$T $=4\lambda$，程差 $=2\lambda$ (1)\\T 位於腹線上 (1)',
    r'S$_1$T $=2\lambda$, S$_2$T $=4\lambda$, path difference $=2\lambda$ (1)\\T lies on an antinodal line (1)',
    fig=wf('zh', C0, pts=[('T', 2.0, 4.0, 'above left')])))

# PS8 中：反相
lam = 3.0
Q.append(s(2, 2, 3,
    r'兩個浸入器以相同頻率但反相振動，產生波長 3.0 cm 的水波。求在中央線同一邊，最接近中央線的兩條腹線上各點的程差。',
    r'Two dippers vibrate with the same frequency but in antiphase, producing water waves of wavelength 3.0 cm. On one side of the central line, find the path differences of the two antinodal lines nearest to the central line.',
    r'反相：腹線程差 $=(n+\frac{1}{2})\lambda$ (1M)\\$0.5\lambda=1.5$ cm 及 $1.5\lambda=4.5$ cm (1A)',
    r'Antiphase: antinodal path difference $=(n+\frac{1}{2})\lambda$ (1M)\\$0.5\lambda=1.5$ cm and $1.5\lambda=4.5$ cm (1A)'))

# PS9 難：方格求 λ
# S1(0,0) S2(0,9) P(12,0)：S1P=12, S2P=15, Δ=3 cm；第 2 條節線 → λ=2.0 cm
r1, r2 = 12.0, math.hypot(12, 9)
lam = (r2 - r1) / 1.5
assert abs(r2 - 15) < 1e-9 and abs(lam - 2.0) < 1e-9
Q.append(s(3, 3, 5,
    r'下圖中，兩個同相波源 S$_1$ 及 S$_2$ 及水面上一點 P 位於方格上，每小格的邊長代表 1.0 cm。P 點位於中央腹線旁的第 2 條節線上。求水波的波長。',
    r'In the figure, two in-phase sources S$_1$ and S$_2$ and a point P on the water surface lie on a grid in which each small square has sides representing 1.0 cm. P lies on the 2nd nodal line next to the central antinodal line. Find the wavelength.',
    r'S$_1$P $=12.0$ cm；S$_2$P $=\sqrt{12^2+9^2}=15.0$ cm (1M)\\程差 $=3.0$ cm $=1.5\lambda$ (1M)\\$\lambda=2.0$ cm (1A)',
    r'S$_1$P $=12.0$ cm; S$_2$P $=\sqrt{12^2+9^2}=15.0$ cm (1M)\\path difference $=3.0$ cm $=1.5\lambda$ (1M)\\$\lambda=2.0$ cm (1A)',
    fig=grid(12, 9, [('S$_1$', 0, 0, 'below left', 'src'), ('S$_2$', 0, 9, 'above left', 'src'), ('P', 12, 0, 'below right', 'pt')], q=0.4)))

# PS10 中：最接近 S1 的腹點
d, lam = 7.0, 2.0
xs = [d / 2 - k * lam / 2 for k in range(0, 10) if d / 2 - k * lam / 2 > 0]
assert abs(min(xs) - 0.5) < 1e-9
Q.append(s(2, 2, 4,
    r'兩個同相波源 S$_1$ 及 S$_2$ 相距 7.0 cm，產生波長 2.0 cm 的水波。在 S$_1$S$_2$ 上（不包括波源），求最接近 S$_1$ 的建設性干涉點與 S$_1$ 的距離。',
    r'Two in-phase sources S$_1$ and S$_2$ are 7.0 cm apart and produce water waves of wavelength 2.0 cm. On S$_1$S$_2$ (excluding the sources), find the distance from S$_1$ of the point of constructive interference nearest to S$_1$.',
    r'建設性干涉點由中點（距 S$_1$ 3.5 cm）起每隔 $\frac{\lambda}{2}=1.0$ cm 出現 (1M)\\距 S$_1$：3.5、2.5、1.5、0.5 cm，最近的是 0.5 cm (1A)',
    r'Constructive points occur every $\frac{\lambda}{2}=1.0$ cm starting from the mid-point (3.5 cm from S$_1$) (1M)\\3.5, 2.5, 1.5, 0.5 cm from S$_1$; the nearest is 0.5 cm (1A)'))

# PS11 易
d, v = 6.0, 20.0
l1, l2 = v / 5, v / 10
Q.append(s(1, 2, 4,
    r'兩個同相浸入器產生水波，波速為 20 cm s$^{-1}$。在兩個浸入器的連線上，求相鄰兩個相消干涉點之間的距離：(i) 頻率為 5.0 Hz 時；(ii) 頻率為 10 Hz 時。',
    r'Two in-phase dippers produce water waves of speed 20 cm s$^{-1}$. On the line joining the dippers, find the distance between two adjacent points of destructive interference (i) when the frequency is 5.0 Hz; (ii) when the frequency is 10 Hz.',
    r'(i) $\lambda=4.0$ cm，距離 $=\frac{\lambda}{2}=2.0$ cm (1)\\(ii) $\lambda=2.0$ cm，距離 $=1.0$ cm (1)',
    r'(i) $\lambda=4.0$ cm, distance $=\frac{\lambda}{2}=2.0$ cm (1)\\(ii) $\lambda=2.0$ cm, distance $=1.0$ cm (1)'))

# PS12 難：Pythagoras（文字）
d, y, lam = 12.0, 5.0, 3.2
r1 = math.hypot(d, y)
k = (r1 - y) / lam
assert abs(r1 - 13) < 1e-9 and ishalf(k) and abs(k - 2.5) < 1e-9
Q.append(s(3, 3, 5,
    r'兩個同相波源 S$_1$ 及 S$_2$ 相距 12.0 cm，產生波長 3.2 cm 的水波。Q 點與 S$_2$ 相距 5.0 cm，而 S$_2$Q 與 S$_1$S$_2$ 互相垂直。Q 點位於腹線還是節線上？由中央腹線向外數，是第幾條？',
    r'Two in-phase sources S$_1$ and S$_2$ are 12.0 cm apart and produce water waves of wavelength 3.2 cm. Point Q is 5.0 cm from S$_2$, and S$_2$Q is perpendicular to S$_1$S$_2$. Does Q lie on an antinodal line or a nodal line? Counting outwards from the central antinodal line, which one?',
    r'S$_1$Q $=\sqrt{12.0^2+5.0^2}=13.0$ cm (1M)\\程差 $=13.0-5.0=8.0$ cm $=2.5\lambda$ (1M)\\Q 位於第 3 條節線上 (1A)',
    r'S$_1$Q $=\sqrt{12.0^2+5.0^2}=13.0$ cm (1M)\\path difference $=13.0-5.0=8.0$ cm $=2.5\lambda$ (1M)\\Q lies on the 3rd nodal line (1A)'))

# PS13 易
lam = 0.80
Q.append(s(1, 2, 3,
    r'兩個同相揚聲器發出波長 0.80 m 的聲波。一名學生站在中央腹線旁第 2 條節線上的一點。求該點與兩個揚聲器的距離之差。',
    r'Two in-phase loudspeakers emit sound of wavelength 0.80 m. A student stands at a point on the 2nd nodal line next to the central antinodal line. Find the difference between his distances from the two loudspeakers.',
    r'程差 $=1.5\lambda$ (1M)\\$=1.5\times0.80=1.20$ m (1A)',
    r'Path difference $=1.5\lambda$ (1M)\\$=1.5\times0.80=1.20$ m (1A)'))

# ---------------- pattern SQ ----------------
# PSQ1 易：圖，A B C 點
C1 = 1.5   # 相距 3λ 的圖
pts1 = [('A', 4.0, 3.0, 'above right'), ('B', 4.5, 2.0, 'right'), ('C', 3.5, 4.5, 'above left')]
assert isint(4.0 - 3.0) and ishalf(4.5 - 2.0) and isint(3.5 - 4.5)
Q.append(sq(1,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波（俯視圖）。' + WFZ,
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant (top view). ' + WFE,
    [P(3, 3, r'A、B、C 三點各出現哪一種干涉？', r'What type of interference occurs at each of the points A, B and C?',
       r'A：建設性（波峰遇波峰）(1)\\B：相消（波谷遇波峰）(1)\\C：建設性（波谷遇波谷）(1)', r'A: constructive (crest meets crest) (1)\\B: destructive (trough meets crest) (1)\\C: constructive (trough meets trough) (1)', '1+1+1'),
     P(1, 2, r'寫出 C 點的程差（以 $\lambda$ 表示）。', r'Write down the path difference at C in terms of $\lambda$.',
       r'$4.5\lambda-3.5\lambda=\lambda$ (1)', r'$4.5\lambda-3.5\lambda=\lambda$ (1)', '1'),
     P(1, 1, r'在圖上畫出中央腹線。', r'Draw the central antinodal line on the figure.',
       r'S$_1$S$_2$ 的垂直平分線（由 S$_1$S$_2$ 中點垂直向上的直線）(1)', r'The perpendicular bisector of S$_1$S$_2$ (a straight line from the mid-point of S$_1$S$_2$ perpendicular to it) (1)', '1')],
    fig=wf('zh', C1, pts=pts1)))

# PSQ2 中：畫腹線節線
Q.append(sq(2,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ,
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant. ' + WFE,
    [P(2, 2, r'在圖上畫出程差為 $\lambda$ 的兩條腹線。', r'On the figure, draw the two antinodal lines with path difference $\lambda$.',
       r'在中央線兩旁各畫一條平滑曲線 (1)，穿過與 S$_1$、S$_2$ 距離相差一個波長的波峰遇波峰（及波谷遇波谷）的點，曲線向外彎離中央線 (1)', r'One smooth curve on each side of the central line (1), passing through crest–crest (and trough–trough) points whose distances from S$_1$ and S$_2$ differ by one wavelength, curving away from the central line (1)', '1+1'),
     P(2, 2, r'在圖上用虛線畫出程差為 $0.5\lambda$ 的兩條節線。', r'On the figure, draw with dashed lines the two nodal lines with path difference $0.5\lambda$.',
       r'在中央線與上述腹線之間各畫一條曲線 (1)，穿過波峰遇波谷的點 (1)', r'One curve on each side between the central line and the antinodal line above (1), passing through crest–trough points (1)', '1+1'),
     P(2, 3, r'解釋為何沿着節線的水面幾乎靜止。', r'Explain why the water along a nodal line is almost still.',
       r'節線上各點的程差為 $(n+\frac{1}{2})\lambda$，一列波的波峰總是與另一列波的波谷同時到達 (1)，兩者互相抵消，合成位移接近零 (1)', r'Points on a nodal line have path difference $(n+\frac{1}{2})\lambda$, so a crest of one wave always arrives with a trough of the other (1); they cancel, giving nearly zero resultant displacement (1)', '1+1')],
    fig=wf('zh', C1)))

# PSQ3 易：水波槽實驗
Q.append(sq(1,
    r'一名學生用水波槽觀察兩點波源的干涉圖樣。',
    r'A student uses a ripple tank to observe the interference pattern of two point sources.',
    [P(2, 3, r'描述怎樣在水波槽中產生兩個相干的點波源。', r'Describe how two coherent point sources can be produced in a ripple tank.',
       r'把兩個球形浸入器裝在同一條橫桿上 (1)，由同一部馬達推動橫桿振動，兩者便以相同頻率同相振動 (1)', r'Fix two spherical dippers to the same bar (1) and let one motor vibrate the bar, so they vibrate in phase with the same frequency (1)', '1+1'),
     P(1, 2, r'在水槽下方的白紙上，沿着節線的區域看起來是怎樣的？', r'On the white paper below the tank, what do the regions along the nodal lines look like?',
       r'均勻灰色／看不到明暗相間的圖案 (1)', r'Uniformly grey / no bright and dark pattern (1)', '1'),
     P(2, 3, r'若提高浸入器的頻率，干涉圖樣會怎樣改變？', r'If the frequency of the dippers is increased, how would the interference pattern change?',
       r'波長變短 (1)；腹線及節線的數目增加並靠得更近 (1)', r'The wavelength becomes shorter (1); there are more antinodal and nodal lines and they are closer together (1)', '1+1'),
     P(1, 2, r'若頻率不變，把兩個浸入器分得更開，腹線的數目會怎樣改變？', r'If the frequency is unchanged and the dippers are moved farther apart, how would the number of antinodal lines change?',
       r'增加 (1)', r'It increases (1)', '1')]))

# PSQ4 中：揚聲器
f, v = 850.0, 340.0
lam = v / f
AQ, BQ = 7.53, 6.73
assert abs((AQ - BQ) / lam - 2) < 1e-9
_yq = -3.804
assert abs(math.hypot(6.0, _yq - 0.75) - AQ) < 0.005 and abs(math.hypot(6.0, _yq + 0.75) - BQ) < 0.005
Q.append(sq(2,
    r'下圖中，兩個揚聲器 A 及 B 接到同一部訊號產生器，同相發出頻率 850 Hz 的聲音。一名學生沿直線 XY 行走。O 點位於 A、B 連線的垂直平分線上。聲速為 340 m s$^{-1}$。',
    r'In the figure, two loudspeakers A and B are connected to the same signal generator and emit sound of frequency 850 Hz in phase. A student walks along the line XY. Point O lies on the perpendicular bisector of the line joining A and B. The speed of sound is 340 m s$^{-1}$.',
    [P(2, 2, r'求聲波的波長。', r'Find the wavelength of the sound.',
       r'$\lambda=\dfrac{340}{850}$ (1M) $=0.40$ m (1A)', r'$\lambda=\dfrac{340}{850}$ (1M) $=0.40$ m (1A)', '1M+1A'),
     P(2, 2, r'解釋為何學生在 O 點聽到響亮的聲音。', r'Explain why the student hears a loud sound at O.',
       r'O 與 A、B 距離相等，程差為 0 (1)；兩波同相到達，發生建設性干涉 (1)', r'O is equidistant from A and B, so the path difference is 0 (1); the waves arrive in phase: constructive interference (1)', '1+1'),
     P(1, 1, r'P 點是學生由 O 點向 X 行走時第一個聽到最微弱聲音的位置。寫出 P 點的程差（以 m 表示）。', r'P is the first position where the student hears the softest sound when walking from O towards X. Write down the path difference at P in m.',
       r'$0.5\lambda=0.20$ m (1)', r'$0.5\lambda=0.20$ m (1)', '1'),
     P(2, 2, r'XY 上另一點 Q 與 A 及 B 的距離分別為 7.53 m 及 6.73 m。學生在 Q 點聽到響亮還是微弱的聲音？寫出計算。', r'Another point Q on XY is 7.53 m from A and 6.73 m from B. Does the student hear a loud or a soft sound at Q? Show your working.',
       r'程差 $=7.53-6.73=0.80$ m $=2\lambda$ (1M)；響亮 (1A)', r'Path difference $=7.53-6.73=0.80$ m $=2\lambda$ (1M); loud (1A)', '1M+1A')],
    **figs(spk, '1.5 m', '6.0 m', pts=(('O', 0.0), ('P', 0.55)))))

# PSQ5 難：方格
# S1(0,0) S2(6,0) P(0,8) Q(6,8) R(3,4)
lam = 0.8
P1, P2 = 8.0, 10.0
kP = (P2 - P1) / lam
lam_new = (P2 - P1) / 2
assert ishalf(kP) and abs(kP - 2.5) < 1e-9 and abs(lam_new - 1.0) < 1e-9
Q.append(sq(3,
    r'下圖中，兩個同相波源 S$_1$ 及 S$_2$ 及水面上三點 P、Q、R 位於方格上，每小格的邊長代表 1.0 cm。水波的波長為 0.80 cm。',
    r'In the figure, two in-phase sources S$_1$ and S$_2$ and three points P, Q and R on the water surface lie on a grid in which each small square has sides representing 1.0 cm. The wavelength of the water waves is 0.80 cm.',
    [P(2, 3, r'求 P 點的程差。', r'Find the path difference at P.',
       r'S$_1$P $=8.0$ cm，S$_2$P $=\sqrt{6^2+8^2}=10.0$ cm (1M)\\程差 $=2.0$ cm (1A)', r'S$_1$P $=8.0$ cm, S$_2$P $=\sqrt{6^2+8^2}=10.0$ cm (1M)\\path difference $=2.0$ cm (1A)', '1M+1A'),
     P(2, 2, r'P 點位於腹線還是節線上？由中央腹線向外數，是第幾條？', r'Does P lie on an antinodal or a nodal line? Counting outwards from the central antinodal line, which one?',
       r'$2.0$ cm $=2.5\lambda$，節線 (1)；第 3 條節線 (1)', r'$2.0$ cm $=2.5\lambda$, a nodal line (1); the 3rd nodal line (1)', '1+1'),
     P(1, 2, r'不用計算，寫出 Q 點和 R 點各出現哪一種干涉，並說明理由。', r'Without calculation, state the type of interference at Q and at R, giving a reason.',
       r'Q 與 P 對稱於中央線，程差同為 $2.5\lambda$，相消；R 在垂直平分線上，程差 0，建設性 (1)', r'Q is the mirror image of P about the central line, path difference also $2.5\lambda$, destructive; R is on the perpendicular bisector, path difference 0, constructive (1)', '1'),
     P(2, 3, r'改變浸入器的頻率，令 P 點位於第 2 條腹線上（不計中央腹線）。求新的波長，並指出頻率是提高了還是降低了。', r'The frequency of the dippers is changed so that P lies on the 2nd antinodal line (not counting the central one). Find the new wavelength and state whether the frequency was increased or decreased.',
       r'$2\lambda^{\prime}=2.0$ cm，$\lambda^{\prime}=1.0$ cm (1A)\\波長變長，波速不變，所以頻率降低了 (1)', r'$2\lambda^{\prime}=2.0$ cm, $\lambda^{\prime}=1.0$ cm (1A)\\The wavelength is longer and the speed is unchanged, so the frequency was decreased (1)', '1A+1')],
    fig=grid(6, 8, [('S$_1$', 0, 0, 'below left', 'src'), ('S$_2$', 6, 0, 'below right', 'src'), ('P', 0, 8, 'above left', 'pt'),
                    ('Q', 6, 8, 'above right', 'pt'), ('R', 3, 4, 'above right', 'pt')], q=0.5)))

# PSQ6 中：反相圖
lam, r1, r2 = 1.2, 9.0, 7.2
assert ishalf((r1 - r2) / lam)
Q.append(sq(2,
    r'下圖顯示兩個反相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ,
    r'The figure shows the water waves produced by two sources S$_1$ and S$_2$ vibrating in antiphase at a certain instant. ' + WFE,
    [P(2, 3, r'S$_1$S$_2$ 的垂直平分線是腹線還是節線？解釋你的答案。', r'Is the perpendicular bisector of S$_1$S$_2$ an antinodal line or a nodal line? Explain your answer.',
       r'節線 (1)\\線上程差為 0，但波源反相，S$_1$ 的波峰總是遇上 S$_2$ 的波谷，互相抵消 (1)', r'A nodal line (1)\\The path difference on it is 0, but the sources are in antiphase, so a crest from S$_1$ always meets a trough from S$_2$ and they cancel (1)', '1+1'),
     P(2, 2, r'在圖上畫出最接近垂直平分線的兩條腹線。', r'On the figure, draw the two antinodal lines nearest to the perpendicular bisector.',
       r'垂直平分線兩旁各一條曲線 (1)，穿過波峰遇波峰的點（程差 $0.5\lambda$）(1)', r'One curve on each side of the perpendicular bisector (1), through crest–crest points (path difference $0.5\lambda$) (1)', '1+1'),
     P(2, 2, r'已知波長為 1.2 cm。T 點與 S$_1$ 及 S$_2$ 的距離分別為 9.0 cm 及 7.2 cm。T 點出現哪一種干涉？', r'The wavelength is 1.2 cm. Point T is 9.0 cm from S$_1$ and 7.2 cm from S$_2$. What type of interference occurs at T?',
       r'程差 $=1.8$ cm $=1.5\lambda$ (1M)；波源反相，所以是建設性干涉 (1A)', r'Path difference $=1.8$ cm $=1.5\lambda$ (1M); the sources are in antiphase, so constructive (1A)', '1M+1A')],
    fig=wf('zh', C0, anti=True)))

# PSQ7 難：頻率改變，腹線數目
d, v = 9.6, 24.0
la, lb = v / 8, v / 12
assert abs(d / la - 3.2) < 1e-9 and n_anti(d / la) == 7 and abs(d / lb - 4.8) < 1e-9 and n_anti(d / lb) == 9
Q.append(sq(3,
    r'兩個同相浸入器 S$_1$ 及 S$_2$ 相距 9.6 cm，水波的波速為 24 cm s$^{-1}$。',
    r'Two in-phase dippers S$_1$ and S$_2$ are 9.6 cm apart and the speed of the water waves is 24 cm s$^{-1}$.',
    [P(3, 4, r'浸入器的頻率為 8.0 Hz。求穿過 S$_1$S$_2$ 的腹線數目（包括中央腹線）。', r'The frequency of the dippers is 8.0 Hz. Find the number of antinodal lines (including the central one) crossing S$_1$S$_2$.',
       r'$\lambda=\dfrac{24}{8.0}=3.0$ cm，$d=3.2\lambda$ (1M)\\$n\lambda<3.2\lambda$：$n=0,\pm1,\pm2,\pm3$ (1M)\\7 條 (1A)', r'$\lambda=\dfrac{24}{8.0}=3.0$ cm, $d=3.2\lambda$ (1M)\\$n\lambda<3.2\lambda$: $n=0,\pm1,\pm2,\pm3$ (1M)\\7 lines (1A)', '1M+1M+1A'),
     P(2, 3, r'把頻率提高至 12 Hz，腹線數目變為多少？', r'The frequency is increased to 12 Hz. How many antinodal lines are there now?',
       r'$\lambda=2.0$ cm，$d=4.8\lambda$ (1M)；9 條 (1A)', r'$\lambda=2.0$ cm, $d=4.8\lambda$ (1M); 9 lines (1A)', '1M+1A'),
     P(1, 2, r'頻率為 12 Hz 時，最外面的一條腹線的程差是多少（以 cm 表示）？', r'At 12 Hz, what is the path difference (in cm) of the outermost antinodal line?',
       r'$4\lambda=8.0$ cm (1)', r'$4\lambda=8.0$ cm (1)', '1')]))

# PSQ8 中：圖中三條曲線
lam = (14.0 - 11.0) / 1.5
f = 9.0
assert abs(lam - 2.0) < 1e-9
cv8 = [(0.5, 'a', 'solid'), (1.0, 'b', 'solid'), (1.5, 'c', 'solid')]
Q.append(sq(2,
    r'下圖顯示兩個同相浸入器 S$_1$ 及 S$_2$ 在某一刻產生的水波，以及三條曲線 a、b、c。浸入器的頻率為 9.0 Hz。' + WFZ,
    r'The figure shows the water waves produced by two in-phase dippers S$_1$ and S$_2$ at a certain instant, and three curves a, b and c. The frequency of the dippers is 9.0 Hz. ' + WFE,
    [P(2, 2, r'指出 a、b、c 各是腹線還是節線。', r'State whether each of a, b and c is an antinodal line or a nodal line.',
       r'a：節線；c：節線 (1)\\b：腹線 (1)', r'a: nodal; c: nodal (1)\\b: antinodal (1)', '1+1'),
     P(2, 3, r'X 點在曲線 c 上，S$_1$X $=14.0$ cm，S$_2$X $=11.0$ cm。求水波的波長。', r'Point X lies on curve c, with S$_1$X $=14.0$ cm and S$_2$X $=11.0$ cm. Find the wavelength of the water waves.',
       r'c 的程差 $=1.5\lambda=14.0-11.0=3.0$ cm (1M)\\$\lambda=2.0$ cm (1A)', r'Path difference of c $=1.5\lambda=14.0-11.0=3.0$ cm (1M)\\$\lambda=2.0$ cm (1A)', '1M+1A'),
     P(2, 2, r'求水波的波速。', r'Find the speed of the water waves.',
       r'$v=f\lambda=9.0\times2.0$ (1M) $=18$ cm s$^{-1}$ (1A)', r'$v=f\lambda=9.0\times2.0$ (1M) $=18$ cm s$^{-1}$ (1A)', '1M+1A')],
    fig=wf('zh', C0, curves=cv8)))

# PSQ9 易：定義
Q.append(sq(1,
    r'兩個同相波源在水面產生干涉圖樣。',
    r'Two in-phase sources produce an interference pattern on a water surface.',
    [P(1, 2, r'甚麼是腹線？', r'What is an antinodal line?',
       r'由發生建設性干涉的點連成的線 (1)', r'A line joining points where constructive interference occurs (1)', '1'),
     P(2, 2, r'以 $\lambda$ 寫出中央腹線旁第 1 條及第 2 條節線上各點的程差。', r'In terms of $\lambda$, write down the path differences of points on the 1st and 2nd nodal lines next to the central antinodal line.',
       r'第 1 條：$0.5\lambda$ (1)；第 2 條：$1.5\lambda$ (1)', r'1st: $0.5\lambda$ (1); 2nd: $1.5\lambda$ (1)', '1+1'),
     P(2, 3, r'水面上有兩個細小的浮標，X 在一條腹線上，Y 在一條節線上。分別描述 X 和 Y 的運動。', r'Two small floats are on the water surface: X on an antinodal line and Y on a nodal line. Describe the motion of X and of Y.',
       r'X 以最大振幅上下振動 (1)\\Y 幾乎不動 (1)', r'X moves up and down with maximum amplitude (1)\\Y hardly moves (1)', '1+1')]))

# PSQ10 難：水變淺
d, f, v1, v2 = 8.4, 12.0, 30.0, 24.0
l1, l2 = v1 / f, v2 / f
assert abs(d / l1 - 3.36) < 1e-9 and n_node(d / l1) == 6 and abs(d / l2 - 4.2) < 1e-9 and n_node(d / l2) == 8
Q.append(sq(3,
    r'兩個同相浸入器相距 8.4 cm，以 12 Hz 振動。最初水波的波速為 30 cm s$^{-1}$。後來把水槽內的水變淺，水波的波速減至 24 cm s$^{-1}$，頻率不變。',
    r'Two in-phase dippers 8.4 cm apart vibrate at 12 Hz. At first the speed of the water waves is 30 cm s$^{-1}$. The water in the tank is then made shallower and the wave speed decreases to 24 cm s$^{-1}$, with the frequency unchanged.',
    [P(2, 3, r'求水變淺前後水波的波長。', r'Find the wavelength before and after the water is made shallower.',
       r'之前 $\lambda=\dfrac{30}{12}=2.5$ cm (1)；之後 $\lambda=\dfrac{24}{12}=2.0$ cm (1)', r'Before: $\lambda=\dfrac{30}{12}=2.5$ cm (1); after: $\lambda=\dfrac{24}{12}=2.0$ cm (1)', '1+1'),
     P(3, 4, r'求水變淺前後干涉圖樣中節線的數目。', r'Find the number of nodal lines in the pattern before and after the change.',
       r'之前 $d=3.36\lambda$：$\pm0.5\lambda,\pm1.5\lambda,\pm2.5\lambda$，6 條 (1M+1A)\\之後 $d=4.2\lambda$：再加 $\pm3.5\lambda$，8 條 (1A)', r'Before: $d=3.36\lambda$: $\pm0.5\lambda,\pm1.5\lambda,\pm2.5\lambda$, 6 lines (1M+1A)\\After: $d=4.2\lambda$: $\pm3.5\lambda$ added, 8 lines (1A)', '1M+1A+1A'),
     P(1, 2, r'一名學生說：「水變淺後，干涉圖樣的中央線會變成節線。」他的說法正確嗎？', r'A student says, ‘After the water becomes shallower, the central line of the pattern becomes a nodal line.’ Is he correct?',
       r'不正確；波源仍然同相，中央線程差為 0，仍是腹線 (1)', r'No; the sources are still in phase and the central line has zero path difference, so it is still antinodal (1)', '1')]))

# PSQ11 中：揚聲器表格
v = 340.0
p11 = [('P$_1$', 6.90, 6.50), ('P$_2$', 7.85, 6.65)]
D1, D2 = 6.90 - 6.50, 7.85 - 6.65
lam = D1 / 0.5
assert abs(D2 / lam - 1.5) < 1e-9 and abs(v / lam - 425) < 1e-9
Q.append(sq(2,
    r'兩個同相揚聲器 A 及 B 發出相同頻率的聲音。一名學生由 A、B 連線的垂直平分線上出發，沿與 AB 平行的直線行走。P$_1$ 及 P$_2$ 分別是他第一次及第二次聽到最微弱聲音的位置。下表列出 P$_1$ 及 P$_2$ 與兩個揚聲器的距離。聲速為 340 m s$^{-1}$。',
    r'Two in-phase loudspeakers A and B emit sound of the same frequency. A student starts on the perpendicular bisector of AB and walks along a line parallel to AB. P$_1$ and P$_2$ are the positions where he hears the softest sound for the first and second time respectively. The table gives the distances of P$_1$ and P$_2$ from the loudspeakers. The speed of sound is 340 m s$^{-1}$.',
    [P(2, 2, r'求 P$_1$ 及 P$_2$ 的程差。', r'Find the path differences at P$_1$ and P$_2$.',
       r'P$_1$：$6.90-6.50=0.40$ m (1)\\P$_2$：$7.85-6.65=1.20$ m (1)', r'P$_1$: $6.90-6.50=0.40$ m (1)\\P$_2$: $7.85-6.65=1.20$ m (1)', '1+1'),
     P(2, 3, r'求聲波的波長，並說明 P$_2$ 的數據如何支持你的答案。', r'Find the wavelength of the sound, and show how the data for P$_2$ support your answer.',
       r'P$_1$ 在第 1 條節線：$0.5\lambda=0.40$ m，$\lambda=0.80$ m (1A)\\P$_2$：$1.20$ m $=1.5\lambda$，正是第 2 條節線 (1)', r'P$_1$ is on the 1st nodal line: $0.5\lambda=0.40$ m, $\lambda=0.80$ m (1A)\\P$_2$: $1.20$ m $=1.5\lambda$, which is the 2nd nodal line (1)', '1A+1'),
     P(1, 2, r'求揚聲器的頻率。', r'Find the frequency of the loudspeakers.',
       r'$f=\dfrac{340}{0.80}=425$ Hz (1)', r'$f=\dfrac{340}{0.80}=425$ Hz (1)', '1'),
     P(1, 2, r'在 P$_1$ 仍可聽到很微弱的聲音，而不是完全無聲。提出一個原因。', r'A very soft sound can still be heard at P$_1$ instead of complete silence. Suggest one reason.',
       r'兩個揚聲器與 P$_1$ 的距離不同，兩波到達時振幅不相等，不能完全抵消（或：聲波被地面、牆壁反射）(1)', r'P$_1$ is at different distances from the two loudspeakers, so the waves arrive with unequal amplitudes and do not cancel completely (or: sound reflected from the ground or walls) (1)', '1')],
    fig_zh=tab([['位置', '與 A 的距離 / m', '與 B 的距離 / m']] + [[n, fx(a, 2), fx(b, 2)] for n, a, b in p11], '|c|c|c|'),
    fig_en=tab([['Position', 'distance from A / m', 'distance from B / m']] + [[n, fx(a, 2), fx(b, 2)] for n, a, b in p11], '|c|c|c|')))

# PSQ12 中：圖中三點
p12 = [('P', 4.0, 2.5, 'above right'), ('Q', 2.0, 3.0, 'above left'), ('R', 3.0, 3.0, 'right')]
kk = [a - b for _, a, b, _ in p12]
assert kk == [1.5, -1.0, 0.0]
Q.append(sq(2,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ,
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant. ' + WFE,
    [P(3, 3, r'寫出 P、Q、R 三點的程差（以 $\lambda$ 表示）。', r'Write down the path differences at P, Q and R in terms of $\lambda$.',
       r'P：$4\lambda-2.5\lambda=1.5\lambda$ (1)\\Q：$3\lambda-2\lambda=\lambda$ (1)\\R：$3\lambda-3\lambda=0$ (1)', r'P: $4\lambda-2.5\lambda=1.5\lambda$ (1)\\Q: $3\lambda-2\lambda=\lambda$ (1)\\R: $3\lambda-3\lambda=0$ (1)', '1+1+1'),
     P(1, 1, r'哪一點位於第 2 條節線上？', r'Which point lies on the 2nd nodal line?',
       r'P (1)', r'P (1)', '1'),
     P(2, 3, r'若波源位置不變，而波長減半，P 點會出現哪一種干涉？解釋你的答案。', r'If the positions of the sources are unchanged and the wavelength is halved, what type of interference occurs at P? Explain your answer.',
       r'P 點的程差（長度）不變，以新波長計變為 $3\lambda^{\prime}$ (1)\\所以是建設性干涉 (1)', r'The path difference at P (a length) is unchanged; in terms of the new wavelength it is $3\lambda^{\prime}$ (1)\\so constructive interference (1)', '1+1')],
    fig=wf('zh', C0, pts=p12)))

# PSQ13 易：表格填充
lam = 3.0
Q.append(sq(1,
    r'兩個同相波源產生水波干涉圖樣。下表列出圖樣中的一些線（由中央腹線向外數，同一邊）。',
    r'Two in-phase sources produce a water-wave interference pattern. The table lists some lines in the pattern (counted outwards from the central antinodal line, on one side).',
    [P(3, 3, r'寫出表中 (i)、(ii)、(iii) 的程差（以 $\lambda$ 表示）。', r'Write down the path differences (i), (ii) and (iii) in the table in terms of $\lambda$.',
       r'(i) $\lambda$ (1)\\(ii) $1.5\lambda$ (1)\\(iii) $2.5\lambda$ (1)', r'(i) $\lambda$ (1)\\(ii) $1.5\lambda$ (1)\\(iii) $2.5\lambda$ (1)', '1+1+1'),
     P(1, 1, r'中央腹線上各點的程差是多少？', r'What is the path difference of points on the central antinodal line?',
       r'0 (1)', r'0 (1)', '1'),
     P(1, 2, r'若水波的波長為 3.0 cm，求第 2 條節線上各點的程差（以 cm 表示）。', r'If the wavelength is 3.0 cm, find the path difference (in cm) of points on the 2nd nodal line.',
       r'$1.5\times3.0=4.5$ cm (1)', r'$1.5\times3.0=4.5$ cm (1)', '1')],
    fig_zh=tab([['線', '程差'], ['第 1 條腹線（不計中央腹線）', '(i)'], ['第 2 條節線', '(ii)'], ['第 3 條節線', '(iii)']], '|l|c|'),
    fig_en=tab([['Line', 'Path difference'], ['1st antinodal line (not counting the central one)', '(i)'], ['2nd nodal line', '(ii)'], ['3rd nodal line', '(iii)']], '|l|c|')))

# PSQ14 中：反相揚聲器
f, v = 500.0, 340.0
lam = v / f
assert abs(lam - 0.68) < 1e-9
Q.append(sq(2,
    r'兩個揚聲器 A 及 B 接到同一部訊號產生器，發出頻率 500 Hz 的聲音，但 B 的兩條導線接反了，令 A、B 反相發聲。一名學生沿與 AB 平行的直線行走，O 點位於 AB 的垂直平分線上。聲速為 340 m s$^{-1}$。',
    r'Two loudspeakers A and B are connected to the same signal generator and emit sound of frequency 500 Hz, but the two wires of B are connected the other way round, so A and B emit sound in antiphase. A student walks along a line parallel to AB, and point O lies on the perpendicular bisector of AB. The speed of sound is 340 m s$^{-1}$.',
    [P(1, 2, r'求聲波的波長。', r'Find the wavelength of the sound.',
       r'$\lambda=\dfrac{340}{500}=0.68$ m (1)', r'$\lambda=\dfrac{340}{500}=0.68$ m (1)', '1'),
     P(2, 3, r'學生在 O 點聽到響亮還是微弱的聲音？解釋你的答案。', r'Does the student hear a loud or a soft sound at O? Explain your answer.',
       r'微弱 (1)；程差為 0 但波源反相，兩波反相到達，相消干涉 (1)', r'Soft (1); the path difference is 0 but the sources are in antiphase, so the waves arrive in antiphase: destructive interference (1)', '1+1'),
     P(2, 2, r'學生由 O 點向一邊行走，第一次聽到最響亮的聲音時，與 A、B 的距離相差多少？', r'The student walks from O to one side. When he first hears the loudest sound, what is the difference between his distances from A and B?',
       r'程差 $=0.5\lambda$ (1M) $=0.34$ m (1A)', r'Path difference $=0.5\lambda$ (1M) $=0.34$ m (1A)', '1M+1A')]))

# PSQ15 難：浮標沿 S1S2 移動
d, lam = 6.0, 1.6
xs = sorted({round((d - (2 * n + 1) * lam / 2 * sgn) / 2, 6) for n in range(10) for sgn in (1, -1) if (n + 0.5) * lam < d})
assert xs == [0.2, 1.0, 1.8, 2.6, 3.4, 4.2, 5.0, 5.8]
Q.append(sq(3,
    r'兩個同相波源 S$_1$ 及 S$_2$ 相距 6.0 cm，產生波長 1.6 cm 的水波。一個細小的浮標由 S$_1$ 沿 S$_1$S$_2$ 慢慢移向 S$_2$。設浮標與 S$_1$ 的距離為 $x$。',
    r'Two in-phase sources S$_1$ and S$_2$ are 6.0 cm apart and produce water waves of wavelength 1.6 cm. A small float is moved slowly from S$_1$ along S$_1$S$_2$ towards S$_2$. Let $x$ be the distance of the float from S$_1$.',
    [P(1, 2, r'以 $x$ 寫出浮標所在位置的程差。', r'Write down the path difference at the position of the float in terms of $x$.',
       r'程差 $=|(6.0-x)-x|=|6.0-2x|$ cm (1)', r'Path difference $=|(6.0-x)-x|=|6.0-2x|$ cm (1)', '1'),
     P(3, 4, r'找出浮標幾乎不動的所有位置（以 $x$ 表示）。', r'Find all the positions (as values of $x$) at which the float hardly moves.',
       r'$|6.0-2x|=(n+\frac{1}{2})(1.6)=0.8,\ 2.4,\ 4.0,\ 5.6$ cm (1M)\\$x=2.6,\ 3.4,\ 1.8,\ 4.2,\ 1.0,\ 5.0,\ 0.2,\ 5.8$ cm (1M)\\即 0.2、1.0、1.8、2.6、3.4、4.2、5.0、5.8 cm，共 8 個 (1A)', r'$|6.0-2x|=(n+\frac{1}{2})(1.6)=0.8,\ 2.4,\ 4.0,\ 5.6$ cm (1M)\\$x=2.6,\ 3.4,\ 1.8,\ 4.2,\ 1.0,\ 5.0,\ 0.2,\ 5.8$ cm (1M)\\i.e. 0.2, 1.0, 1.8, 2.6, 3.4, 4.2, 5.0, 5.8 cm, 8 positions (1A)', '1M+1M+1A'),
     P(1, 1, r'相鄰兩個這些位置相距多少？', r'How far apart are two adjacent such positions?',
       r'0.8 cm（$=\frac{\lambda}{2}$）(1)', r'0.8 cm ($=\frac{\lambda}{2}$) (1)', '1'),
     P(1, 1, r'干涉圖樣中共有多少條節線？', r'How many nodal lines are there in the interference pattern?',
       r'8 條（每個相消點各有一條節線穿過）(1)', r'8 (one nodal line passes through each destructive point) (1)', '1')]))

# PSQ16 中：學生錯認曲線
Q.append(sq(2,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ + r'一名學生畫了曲線 K，並說：「K 是一條腹線。」',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant. ' + WFE + r' A student draws curve K and says, ‘K is an antinodal line.’',
    [P(1, 1, r'寫出曲線 K 上各點的程差（以 $\lambda$ 表示）。', r'Write down the path difference of points on curve K in terms of $\lambda$.',
       r'$1.5\lambda$ (1)', r'$1.5\lambda$ (1)', '1'),
     P(2, 3, r'該學生的說法正確嗎？解釋你的答案。', r'Is the student correct? Explain your answer.',
       r'不正確 (1)\\K 穿過的點都是波峰遇波谷，程差為 $(n+\frac{1}{2})\lambda$，是節線 (1)', r'No (1)\\K passes through points where a crest meets a trough, with path difference $(n+\frac{1}{2})\lambda$, so it is a nodal line (1)', '1+1'),
     P(2, 3, r'若波源位置不變，把頻率加倍（波速不變），K 上各點會出現哪一種干涉？解釋你的答案。', r'If the positions of the sources are unchanged and the frequency is doubled (wave speed unchanged), what type of interference occurs at points on K? Explain your answer.',
       r'波長減半，K 上的程差變為 $3\lambda^{\prime}$ (1)\\建設性干涉 (1)', r'The wavelength is halved, so the path difference on K becomes $3\lambda^{\prime}$ (1)\\constructive interference (1)', '1+1')],
    fig=wf('zh', C0, curves=[(-1.5, 'K', 'solid')])))

# PSQ17 易：頻閃儀 + 量度
r1, r2 = 17.4, 13.8
lam = (r1 - r2) / 2
assert abs(lam - 1.8) < 1e-9
Q.append(sq(1,
    r'一名學生在水波槽中用兩個同相浸入器產生干涉圖樣，並用頻閃儀觀察。',
    r'A student produces an interference pattern in a ripple tank with two in-phase dippers and observes it with a stroboscope.',
    [P(1, 2, r'為何要使用頻閃儀？', r'Why is a stroboscope used?',
       r'令水波看似靜止（凍結），方便觀察波峰及量度距離 (1)', r'To make the waves appear stationary (frozen), so the crests can be seen and distances measured (1)', '1'),
     P(2, 3, r'水面上 P 點位於中央腹線旁的第 2 條腹線上（不計中央腹線），S$_1$P $=17.4$ cm，S$_2$P $=13.8$ cm。求水波的波長。', r'Point P lies on the 2nd antinodal line next to the central antinodal line (not counting the central one), with S$_1$P $=17.4$ cm and S$_2$P $=13.8$ cm. Find the wavelength.',
       r'$2\lambda=17.4-13.8=3.6$ cm (1M)\\$\lambda=1.8$ cm (1A)', r'$2\lambda=17.4-13.8=3.6$ cm (1M)\\$\lambda=1.8$ cm (1A)', '1M+1A'),
     P(2, 3, r'建議一個方法，令量得的波長更準確。', r'Suggest a way to make the measured wavelength more accurate.',
       r'選用離中央較遠的線上的點（例如第 4 條腹線），量度較大的程差 (1)，再除以對應的波長數目，減少百分誤差 (1)', r'Use a point on a line farther from the centre (e.g. the 4th antinodal line) to measure a larger path difference (1), then divide by the corresponding number of wavelengths to reduce the percentage error (1)', '1+1')]))

# PSQ18 難：由腹線數目推 d
lam = 2.0
c18 = {5.5: n_anti(5.5 / lam), 7.0: n_anti(7.0 / lam), 8.6: n_anti(8.6 / lam)}
assert c18 == {5.5: 5, 7.0: 7, 8.6: 9} and n_node(3.5 - 1e-9) == 6 and n_anti(7.0 / (lam / 1.5)) == 11
Q.append(sq(3,
    r'兩個同相波源 S$_1$ 及 S$_2$ 產生波長 2.0 cm 的水波。觀察發現共有 7 條腹線（包括中央腹線）穿過 S$_1$S$_2$。',
    r'Two in-phase sources S$_1$ and S$_2$ produce water waves of wavelength 2.0 cm. It is observed that 7 antinodal lines (including the central one) cross S$_1$S$_2$.',
    [P(2, 3, r'S$_1$S$_2$ 的距離可能是 5.5 cm、7.0 cm 還是 8.6 cm？解釋你的答案。', r'Could the distance S$_1$S$_2$ be 5.5 cm, 7.0 cm or 8.6 cm? Explain your answer.',
       r'7 條腹線需要 $n=0,\pm1,\pm2,\pm3$，即 $3\lambda<d<4\lambda$（6.0 cm 至 8.0 cm）(1)\\所以是 7.0 cm（5.5 cm 只有 5 條，8.6 cm 有 9 條）(1)', r'7 lines need $n=0,\pm1,\pm2,\pm3$, i.e. $3\lambda<d<4\lambda$ (6.0 cm to 8.0 cm) (1)\\so 7.0 cm (5.5 cm gives 5 lines and 8.6 cm gives 9) (1)', '1+1'),
     P(2, 3, r'取 S$_1$S$_2=7.0$ cm，求穿過 S$_1$S$_2$（兩個波源之間）的節線數目。', r'Taking S$_1$S$_2=7.0$ cm, find the number of nodal lines crossing S$_1$S$_2$ (between the two sources).',
       r'$d=3.5\lambda$；節線 $\pm0.5\lambda,\pm1.5\lambda,\pm2.5\lambda$ (1M)\\共 6 條（程差 $3.5\lambda=d$ 的點只在 S$_1$S$_2$ 延長線上，不算）(1A)', r'$d=3.5\lambda$; nodal lines $\pm0.5\lambda,\pm1.5\lambda,\pm2.5\lambda$ (1M)\\6 lines (path difference $3.5\lambda=d$ occurs only on the extension of S$_1$S$_2$ and is not counted) (1A)', '1M+1A'),
     P(2, 3, r'S$_1$S$_2$ 保持 7.0 cm，把頻率提高 50\%（波速不變）。求穿過 S$_1$S$_2$ 的腹線數目。', r'With S$_1$S$_2$ kept at 7.0 cm, the frequency is increased by 50\% (wave speed unchanged). Find the number of antinodal lines crossing S$_1$S$_2$.',
       r'$\lambda^{\prime}=\dfrac{2.0}{1.5}=1.33$ cm，$d=5.25\lambda^{\prime}$ (1M)\\$n=0,\pm1,\dots,\pm5$，共 11 條 (1A)', r'$\lambda^{\prime}=\dfrac{2.0}{1.5}=1.33$ cm, $d=5.25\lambda^{\prime}$ (1M)\\$n=0,\pm1,\dots,\pm5$: 11 lines (1A)', '1M+1A')]))

# PSQ19 中：某一刻的位移
pts19 = [('A', 3.0, 4.0, 'above left'), ('B', 3.5, 2.5, 'above right'), ('C', 2.5, 3.0, 'above left')]
assert isint(3.0 - 4.0) and isint(3.5 - 2.5) and ishalf(2.5 - 3.0)
Q.append(sq(2,
    r'下圖顯示兩個同相波源 S$_1$ 及 S$_2$ 在某一刻產生的水波。' + WFZ + r'兩列波在 A、B、C 附近的振幅都是 2 mm。',
    r'The figure shows the water waves produced by two in-phase sources S$_1$ and S$_2$ at a certain instant. ' + WFE + r' Near A, B and C each wave has an amplitude of 2 mm.',
    [P(3, 3, r'寫出在這一刻 A、B、C 三點水面的位移（向上為正）。', r'Write down the displacement of the water at A, B and C at this instant (upward positive).',
       r'A：$+4$ mm（波峰遇波峰）(1)\\B：$-4$ mm（波谷遇波谷）(1)\\C：0（波谷遇波峰）(1)', r'A: $+4$ mm (crest meets crest) (1)\\B: $-4$ mm (trough meets trough) (1)\\C: 0 (trough meets crest) (1)', '1+1+1'),
     P(2, 2, r'寫出半個週期後 A、B、C 三點的位移。', r'Write down the displacements at A, B and C half a period later.',
       r'A：$-4$ mm；B：$+4$ mm (1)\\C：0 (1)', r'A: $-4$ mm; B: $+4$ mm (1)\\C: 0 (1)', '1+1')],
    fig=wf('zh', C0, pts=pts19)))

# PSQ20 中：中央節線 → 推斷
D, f = 1.1, 15.0
lam = D / 0.5
v = f * lam
assert abs(lam - 2.2) < 1e-9 and abs(v - 33) < 1e-9
Q.append(sq(2,
    r'兩個浸入器 S$_1$ 及 S$_2$ 以相同頻率振動，形成穩定的干涉圖樣。觀察發現 S$_1$S$_2$ 的垂直平分線是一條節線。R 點位於緊貼該節線的一條腹線上，R 與 S$_1$、S$_2$ 的距離相差 1.1 cm。浸入器的頻率為 15 Hz。',
    r'Two dippers S$_1$ and S$_2$ vibrate with the same frequency and form a stable interference pattern. It is observed that the perpendicular bisector of S$_1$S$_2$ is a nodal line. Point R lies on the antinodal line next to this nodal line, and R is 1.1 cm farther from one dipper than from the other. The frequency of the dippers is 15 Hz.',
    [P(1, 2, r'兩個浸入器的相位關係是怎樣的？', r'What is the phase relationship between the two dippers?',
       r'反相 (1)', r'In antiphase (1)', '1'),
     P(2, 3, r'求水波的波長。', r'Find the wavelength of the water waves.',
       r'反相時緊貼中央的腹線程差 $=0.5\lambda=1.1$ cm (1M)\\$\lambda=2.2$ cm (1A)', r'For antiphase sources the antinodal line next to the centre has $0.5\lambda=1.1$ cm (1M)\\$\lambda=2.2$ cm (1A)', '1M+1A'),
     P(2, 2, r'求水波的波速。', r'Find the speed of the water waves.',
       r'$v=f\lambda=15\times2.2$ (1M) $=33$ cm s$^{-1}$ (1A)', r'$v=f\lambda=15\times2.2$ (1M) $=33$ cm s$^{-1}$ (1A)', '1M+1A')],
    fig=wf('zh', C0, anti=True, curves=[(0, '', 'dashed')])))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('interf', 'MC'): 17, ('interf', 'SQ'): 10, ('interf', 'S'): 7,
                           ('pattern', 'MC'): 33, ('pattern', 'SQ'): 20, ('pattern', 'S'): 13}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert q['answer'] in 'ABCD'
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '<br' not in txt and "\\'" not in txt, i
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs_ = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs_, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()

