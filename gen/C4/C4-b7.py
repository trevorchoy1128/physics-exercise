# C4 新題：批次 C4-b7（位移–距離圖與位移–時間圖、縱波的密部與疏部、一段時間後的波形）
# focus：綜合題及難題：兩圖合用、縱波與橫波轉換、逆向推算。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'graphs': {'zh': '位移–距離圖與位移–時間圖', 'en': 'Displacement–distance and displacement–time graphs'},
    'long': {'zh': '縱波的密部與疏部', 'en': 'Compressions and rarefactions'},
    'later': {'zh': '一段時間後的波形', 'en': 'Waveforms after a time interval'},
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


def F(s, **kw):
    """把 «名» 換成數值字串。"""
    for k, v in kw.items():
        s = s.replace('«%s»' % k, str(v))
    assert '«' not in s, s
    return s


MS = r'm s$^{-1}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
ARR = r'-{Stealth[length=2mm]}'
XL = {'x': {'zh': '距離', 'en': 'distance'}, 't': {'zh': '時間', 'en': 'time'}}
YL = {'zh': '位移', 'en': 'displacement'}
DIRT = {'zh': '傳播方向', 'en': 'direction of travel'}


def wg_body(L, ax, nx, ny, xt, yt, curves, pts=(), arrow=None, xu='m', yu='cm', c=0.5, ox=0.0, oy=0.0,
            title=None, ylab=None, marks=()):
    """方格線圖（方格為正方形，邊長 c cm）。
    curves: [(fn(u)->v（以格為單位）, style, u0, u1, smooth)]；xt: {格: 標籤}；yt: {格: 標籤}
    pts: [(u, v, 標籤, anchor)]；arrow: 'right'/'left'；marks: [(u, 標籤)] 橫軸上的點（平衡位置）。"""
    W, H = nx * c, ny * c
    b = r'\begin{scope}[shift={(%.2f,%.2f)}]' % (ox, oy)
    b += r'\draw[gray!45,very thin,step=%.3f] (0,%.3f) grid (%.3f,%.3f);' % (c, -H, W, H)
    xlab = '%s / %s' % (XL[ax][L], xu)
    yl = ylab if ylab else '%s / %s' % (YL[L], yu)
    b += r'\draw[%s] (0,0) -- (%.3f,0) node[right] {%s};' % (ARR, W + 0.45, xlab)
    b += r'\draw[%s] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (ARR, -H - 0.1, H + 0.45, yl)
    for u, lab in xt.items():
        b += r'\node[below,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (u * c, -H, lab)
    for v, lab in yt.items():
        b += r'\node[left,font=\footnotesize,inner sep=2pt] at (0,%.3f) {%s};' % (v * c, lab)
    for cv in curves:
        fn, style, u0, u1 = cv[:4]
        smooth = cv[4] if len(cv) > 4 else True
        if smooth:
            N = max(int((u1 - u0) * 8), 8)
            co = ' '.join('(%.3f,%.3f)' % ((u0 + (u1 - u0) * i / N) * c, fn(u0 + (u1 - u0) * i / N) * c) for i in range(N + 1))
            b += r'\draw[%s] plot[smooth] coordinates {%s};' % (style, co)
        else:
            us = cv[5]
            co = ' -- '.join('(%.3f,%.3f)' % (u * c, fn(u) * c) for u in us)
            b += r'\draw[%s] %s;' % (style, co)
    for u, v, lab, anc in pts:
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (u * c, v * c, anc, u * c, v * c, lab)
    for u, lab in marks:
        b += r'\fill (%.3f,0) circle (1.6pt); \node[above right,inner sep=1.5pt,fill=white] at (%.3f,0) {%s};' % (u * c, u * c, lab)
    if arrow:
        y = H + 0.3
        if arrow == 'right':
            b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (ARR, W - 1.4, y, W - 0.1, y)
            b += r'\node[left] at (%.3f,%.3f) {%s};' % (W - 1.45, y, DIRT[L])
        else:
            b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (ARR, W - 0.1, y, W - 1.4, y)
            b += r'\node[left] at (%.3f,%.3f) {%s};' % (W - 1.45, y, DIRT[L])
    if title:
        b += r'\node[below] at (%.3f,%.3f) {%s};' % (W / 2, -H - 0.45, title)
    return b + r'\end{scope}'


def wg(L, *a, **k):
    return PIC + wg_body(L, *a, **k) + END


def sinf(A, lam, ph=0.0, u0=0.0):
    """以格為單位的正弦：v = A sin(2π(u-u0)/lam + ph)。"""
    return lambda u: A * math.sin(2 * math.pi * (u - u0) / lam + ph)


def ticks(step, n, val, fmt):
    """每 step 格一個標籤，標籤值 = k*val。"""
    return {k * step: fmt(k * val) for k in range(n + 1)}


def tk(x):
    s = ('%.4f' % x).rstrip('0').rstrip('.')
    return s if s != '-0' else '0'


def ytk(A, lab):
    return {A: lab, -A: '$-%s$' % lab}


def rows(L, n, sp, disp, labels, arrow=None, dim=None, eqlab=None, nowlab=None):
    """縱波粒子圖：上排平衡位置，下排某一刻位置。disp: 各粒子位移（cm，向右為正）；labels: {i: 字}。"""
    t = {'zh': ('平衡位置', '某一刻的位置'), 'en': ('equilibrium positions', 'positions at an instant')}[L]
    eqlab = eqlab or t[0]
    nowlab = nowlab or t[1]
    yt, yb = 1.3, 0.0
    b = PIC
    b += r'\node[left] at (-0.35,%.2f) {%s}; \node[left] at (-0.35,%.2f) {%s};' % (yt, eqlab, yb, nowlab)
    for i in range(n):
        x = i * sp
        b += r'\draw[gray,dashed] (%.3f,%.2f) -- (%.3f,%.2f);' % (x, yt - 0.15, x, yb - 0.3)
        b += r'\fill (%.3f,%.2f) circle (2.2pt);' % (x, yt)
        b += r'\fill (%.3f,%.2f) circle (2.2pt);' % (x + disp[i], yb)
        if i in labels:
            b += r'\node[above,inner sep=3pt] at (%.3f,%.2f) {%s};' % (x, yt + 0.05, labels[i])
    if dim:
        i, j, lab = dim
        b += (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.2f) -- (%.3f,%.2f) node[midway,below,inner sep=2pt,font=\footnotesize] {%s};'
              % (i * sp, yb - 0.55, j * sp, yb - 0.55, lab))
        b += r'\draw[gray] (%.3f,%.2f) -- ++(0,-0.4) (%.3f,%.2f) -- ++(0,-0.4);' % (i * sp, yb - 0.3, j * sp, yb - 0.3)
    if arrow:
        W = (n - 1) * sp
        y = yt + 0.75
        if arrow == 'right':
            b += r'\draw[thick,%s] (%.3f,%.2f) -- (%.3f,%.2f);' % (ARR, W - 1.4, y, W, y)
        else:
            b += r'\draw[thick,%s] (%.3f,%.2f) -- (%.3f,%.2f);' % (ARR, W, y, W - 1.4, y)
        b += r'\node[left] at (%.3f,%.2f) {%s};' % (W - 1.45, y, DIRT[L])
    return b + END


def table(rws, cw=1.3, hw=2.6, rh=0.62):
    """rws: [(標題, [值...]), ...]"""
    ncol = len(rws[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rws)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rws)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for k in range(ncol - 1):
        x = hw + k * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rws):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for k, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (k + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tkf(dp):
    return lambda x: '%.*f' % (dp, x)


def two(top, bot, gap=5.2):
    """兩幅線圖上下並排：top/bot 為 (lambda L, ox, oy: body)。"""
    def f(L):
        return PIC + top(L, 0.0, 0.0) + bot(L, 0.0, -gap) + END
    return {'fig_zh': f('zh'), 'fig_en': f('en')}


# ---------------- 物理檢查 helper ----------------
def pvel(g, x, d):
    """橫波／縱波：t=0 形狀 g(x)，向 d(+1 右 / -1 左) 傳播，粒子速度符號 = -d*v*g'(x)。"""
    h = 1e-6
    gp = (g(x + h) - g(x - h)) / (2 * h)
    return -d * gp


def is_comp(g, x):
    """縱波（向右位移為正）：位移為零且 ds/dx<0 為密部中心；>0 為疏部中心。"""
    h = 1e-6
    gp = (g(x + h) - g(x - h)) / (2 * h)
    assert abs(g(x)) < 1e-6
    return gp < 0


# ---------------- 題目 helper ----------------
CHECK = []
_LET = []
_seq = 'BDACCADBDBCAACBDABDCBCADDACBCADBADCBBDACDBACCABDAC'


def _next_letter():
    i = len(_LET)
    _LET.append(_seq[i])
    return _seq[i]


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def mc(diff, topic, zh, en, correct, wrong, why_zh, why_en, **kw):
    """wrong：三個錯誤選項。why 內 @c 為正確字母，@0 @1 @2 為各錯誤選項字母。"""
    letter = _next_letter()
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    wl = [l for l in 'ABCD' if l != letter]
    rep = {'@c': letter, '@0': wl[0], '@1': wl[1], '@2': wl[2]}
    for k_, v_ in rep.items():
        why_zh = why_zh.replace(k_, v_)
        why_en = why_en.replace(k_, v_)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        cz = correct[0] if isinstance(correct, tuple) else correct
        ce = correct[1] if isinstance(correct, tuple) else correct
        CHECK.append((d['opts_zh'], cz, letter))
        CHECK.append((d['opts_en'], ce, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    return d


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 課題 graphs：位移–距離圖與位移–時間圖
# =====================================================================
T = 'graphs'
XT = lambda L: {'zh': '位移–時間圖', 'en': 'displacement–time graph'}[L]
XD = lambda L: {'zh': '位移–距離圖', 'en': 'displacement–distance graph'}[L]
G1 = {'zh': '線圖 1', 'en': 'Graph 1'}
G2 = {'zh': '線圖 2', 'en': 'Graph 2'}

# ---- GM1 易：位移–距離圖 + f → v（x 以 cm 計）
lam, f = 0.24, 2.5
v = f * lam
Q.append(mc(1, T,
    r'水波槽內的振動器以頻率 2.5 Hz 產生直線水波。下圖是水波在某一刻沿傳播方向的位移–距離圖。水波的波速是多少？',
    r'A vibrator in a ripple tank produces straight water waves at a frequency of 2.5 Hz. The figure shows the displacement–distance graph of the water waves along the direction of travel at a certain instant. What is the speed of the water waves?',
    sf(v, 2) + ' ' + MS, [sf(f * 0.12, 2) + ' ' + MS, sf(f * 0.48, 2) + ' ' + MS, sf(lam / f, 2) + ' ' + MS],
    F(r'由線圖，相鄰兩個波峰相距 24 cm，即 $\lambda=0.24$ m。$v=f\lambda=2.5\times0.24=«v»$ m s$^{-1}$。@0：把波峰至相鄰波谷的距離 12 cm 當作波長；@1：把整幅圖的長度 48 cm 當作波長；@2：誤用 $v=\dfrac{\lambda}{f}$。', v=sf(v, 2)),
    F(r'From the graph, adjacent crests are 24 cm apart, so $\lambda=0.24$ m. $v=f\lambda=2.5\times0.24=«v»$ m s$^{-1}$. @0: the crest-to-adjacent-trough distance 12 cm is taken as the wavelength; @1: the whole length 48 cm of the graph is taken as the wavelength; @2: $v=\dfrac{\lambda}{f}$ is wrongly used.', v=sf(v, 2)),
    **figs(wg, 'x', 16, 3, ticks(4, 4, 12, tk), ytk(2, '2.0'), [(sinf(2, 8), 'thick', 0, 16)], xu='cm')))
assert sf(v, 2) == '0.60'

# ---- GM2 易：位移–時間圖 + λ → v
lam, Tp = 0.80, 0.08
v = lam / Tp
Q.append(mc(1, T,
    r'一列橫波沿一條拉緊的繩傳播，波長為 0.80 m。下圖是繩上一點的位移–時間圖。這列波的波速是多少？',
    r'A transverse wave travels along a taut string. Its wavelength is 0.80 m. The figure shows the displacement–time graph of a point on the string. What is the speed of the wave?',
    sf(v, 2) + ' ' + MS, [sf(lam / 0.16, 2) + ' ' + MS, sf(lam / 0.04, 2) + ' ' + MS, sf(lam * Tp, 2) + ' ' + MS],
    F(r'由線圖，該點完成一次全振動需時 0.08 s，即周期 $T=0.08$ s。$v=\dfrac{\lambda}{T}=\dfrac{0.80}{0.08}=«v»$ m s$^{-1}$。@0：把兩個周期 0.16 s 當作周期；@1：把半個周期 0.04 s 當作周期；@2：誤把 $\lambda$ 乘以 $T$。', v=sf(v, 2)),
    F(r'From the graph, the point completes one oscillation in 0.08 s, so $T=0.08$ s. $v=\dfrac{\lambda}{T}=\dfrac{0.80}{0.08}=«v»$ m s$^{-1}$. @0: two periods (0.16 s) taken as the period; @1: half a period (0.04 s) taken as the period; @2: $\lambda$ wrongly multiplied by $T$.', v=sf(v, 2)),
    **figs(wg, 't', 16, 3, ticks(4, 4, 0.04, tkf(2)), ytk(2, '2.0'), [(sinf(-2, 8), 'thick', 0, 16)], xu='s')))
assert sf(v, 2) == '10'

# ---- GM3 中：聲波 d–t 圖，時間以 ms 計 → f
Tp = 2.5e-3
f = 1 / Tp
Q.append(mc(2, T,
    r'揚聲器發出聲波。下圖是空氣中一個空氣粒子的位移–時間圖。這聲波的頻率是多少？',
    r'A loudspeaker emits a sound wave. The figure shows the displacement–time graph of an air particle. What is the frequency of the sound wave?',
    sf(f, 2) + ' Hz', ['0.40 Hz', sf(1 / 5e-3, 2) + ' Hz', sf(1 / 1.25e-3, 2) + ' Hz'],
    r'相鄰兩個波峰相隔 2.5 ms，$T=2.5\times10^{-3}$ s，$f=\dfrac{1}{T}=400$ Hz。@0：沒有把 ms 換算成 s；@1：把兩個周期 5.0 ms 當作周期；@2：把波峰至相鄰波谷的時間 1.25 ms 當作周期。',
    r'Adjacent crests are 2.5 ms apart, so $T=2.5\times10^{-3}$ s and $f=\dfrac{1}{T}=400$ Hz. @0: ms not converted to s; @1: two periods (5.0 ms) taken as the period; @2: the crest-to-trough time 1.25 ms taken as the period.',
    **figs(wg, 't', 20, 3, ticks(4, 5, 1.0, tkf(1)), ytk(2, '4.0'), [(lambda u: 2 * math.cos(2 * math.pi * u / 10), 'thick', 0, 20)], xu='ms', yu=r'$\mu$m')))
assert sf(f, 2) == '400'

# ---- GM4 中：兩幅線圖合用 → v
lam, Tp = 1.6, 0.4
v = lam / Tp
fig = two(lambda L, ox, oy: wg_body(L, 'x', 12, 3, ticks(2, 6, 0.4, tkf(1)), ytk(2, '3.0'), [(sinf(2, 8), 'thick', 0, 12)], ox=ox, oy=oy, title=G1[L]),
          lambda L, ox, oy: wg_body(L, 't', 12, 3, ticks(2, 6, 0.1, tkf(1)), ytk(2, '3.0'), [(sinf(-2, 8, math.pi / 2), 'thick', 0, 12)], xu='s', ox=ox, oy=oy, title=G2[L]))
Q.append(mc(2, T,
    r'線圖 1 是一列行進波在某一刻的位移–距離圖，線圖 2 是同一列波上某粒子的位移–時間圖。這列波的波速是多少？',
    r'Graph 1 is the displacement–distance graph of a travelling wave at a certain instant. Graph 2 is the displacement–time graph of a particle on the same wave. What is the speed of the wave?',
    sf(v, 2) + ' ' + MS, [sf(lam * Tp, 2) + ' ' + MS, sf(Tp / lam, 2) + ' ' + MS, sf(0.8 / Tp, 2) + ' ' + MS],
    F(r'線圖 1：$\lambda=1.6$ m；線圖 2：$T=0.4$ s。$v=\dfrac{\lambda}{T}=\dfrac{1.6}{0.4}=«v»$ m s$^{-1}$。@0：$\lambda\times T$；@1：$\dfrac{T}{\lambda}$；@2：把線圖 1 中波峰至相鄰波谷的距離 0.8 m 當作波長。', v=sf(v, 2)),
    F(r'Graph 1: $\lambda=1.6$ m; Graph 2: $T=0.4$ s. $v=\dfrac{\lambda}{T}=\dfrac{1.6}{0.4}=«v»$ m s$^{-1}$. @0: $\lambda\times T$; @1: $\dfrac{T}{\lambda}$; @2: the crest-to-adjacent-trough distance 0.8 m in Graph 1 taken as the wavelength.', v=sf(v, 2)),
    **fig))

# ---- GM5 中：向左的波，由 d–x 圖判斷 P 的 d–t 圖形狀
g = sinf(2, 8)
assert pvel(g, 4, -1) < 0  # P 在 x=λ/2，向左傳播 → 向下
Q.append(mc(2, T,
    r'一列橫波沿一條長繩向左傳播。下圖是該繩在 $t=0$ 時的位移–距離圖，P 是繩上一點（向上的位移為正）。下列哪一項最能描述 P 由 $t=0$ 開始的位移–時間圖？',
    r'A transverse wave travels to the left along a long rope. The figure shows the displacement–distance graph of the rope at $t=0$. P is a point on the rope (upward displacement is positive). Which of the following best describes the displacement–time graph of P starting from $t=0$?',
    ('由零開始，位移先變為負', 'starts from zero and the displacement first becomes negative'),
    [('由零開始，位移先變為正', 'starts from zero and the displacement first becomes positive'),
     ('由正的最大值開始，位移先減小', 'starts from the positive maximum and the displacement first decreases'),
     ('由負的最大值開始，位移先增大', 'starts from the negative maximum and the displacement first increases')],
    r'$t=0$ 時 P 在平衡位置，所以位移–時間圖由零開始。波向左傳播，P 的「後一點」在 P 的右方，該點此刻在 P 的下方，所以 P 正向下運動，位移先變為負。@0：把傳播方向弄錯（當作向右）；@1、@2：P 此刻並不在波峰或波谷。',
    r'At $t=0$ P is at its equilibrium position, so the graph starts from zero. The wave travels to the left, so the point behind P is on its right, and that point is below P now. Hence P is moving down and its displacement first becomes negative. @0: direction of travel taken as to the right; @1, @2: P is not at a crest or a trough at this instant.',
    **figs(wg, 'x', 16, 3, ticks(4, 4, 0.5, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 16)], pts=[(4, 0, 'P', 'above right')], arrow='left')))

# ---- GM6 中：d–x 圖 + P 的 d–t 圖 → 傳播方向及波速
g = sinf(2, 8)
assert pvel(g, 4, +1) > 0  # 若向右，P 向上
lam, Tp = 1.2, 0.3
v = lam / Tp
fig = two(lambda L, ox, oy: wg_body(L, 'x', 16, 3, ticks(4, 4, 0.6, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 16)], pts=[(4, 0, 'P', 'above right')], ox=ox, oy=oy, title=G1[L] + r'（$t=0$）' if L == 'zh' else G1[L] + r' ($t=0$)'),
          lambda L, ox, oy: wg_body(L, 't', 16, 3, ticks(4, 4, 0.15, tkf(2)), ytk(2, '2.0'), [(sinf(2, 8), 'thick', 0, 16)], xu='s', ox=ox, oy=oy, title=G2[L] + '（P）' if L == 'zh' else G2[L] + ' (P)'))
Q.append(mc(2, T,
    r'一列橫波沿一條長繩傳播。線圖 1 是該繩在 $t=0$ 時的位移–距離圖，線圖 2 是繩上一點 P 由 $t=0$ 開始的位移–時間圖（向上的位移為正）。下列哪一項正確描述這列波的傳播方向及波速？',
    r'A transverse wave travels along a long rope. Graph 1 is the displacement–distance graph of the rope at $t=0$. Graph 2 is the displacement–time graph of a point P on the rope starting from $t=0$ (upward displacement is positive). Which of the following correctly describes the direction of travel and the speed of the wave?',
    ('向右，' + sf(v, 2) + ' ' + MS, 'to the right, ' + sf(v, 2) + ' ' + MS),
    [('向左，' + sf(v, 2) + ' ' + MS, 'to the left, ' + sf(v, 2) + ' ' + MS),
     ('向右，' + sf(lam * Tp, 2) + ' ' + MS, 'to the right, ' + sf(lam * Tp, 2) + ' ' + MS),
     ('向左，' + sf(lam * Tp, 2) + ' ' + MS, 'to the left, ' + sf(lam * Tp, 2) + ' ' + MS)],
    F(r'線圖 2：$t=0$ 時 P 在平衡位置並向上運動。在線圖 1 中，若波向右傳播，P 的後一點在左方（在 P 上方），P 便向上運動，所以波向右傳播。$\lambda=1.2$ m，$T=0.3$ s，$v=\dfrac{1.2}{0.3}=«v»$ m s$^{-1}$。@0：方向判斷錯誤；@1、@2：誤把 $\lambda$ 乘以 $T$。', v=sf(v, 2)),
    F(r'Graph 2: at $t=0$ P is at equilibrium moving up. In Graph 1, if the wave travels to the right, the point behind P is on its left (above P), so P moves up. Hence the wave travels to the right. $\lambda=1.2$ m, $T=0.3$ s, $v=\dfrac{1.2}{0.3}=«v»$ m s$^{-1}$. @0: wrong direction; @1, @2: $\lambda$ wrongly multiplied by $T$.', v=sf(v, 2)),
    **fig))

# ---- GM7 中：d–t 圖 T + v → 波峰至相鄰波谷距離
Tp, v = 0.2, 3.0
lam = v * Tp
Q.append(mc(2, T,
    r'一列橫波以 3.0 m s$^{-1}$ 沿一條繩傳播。下圖是繩上一點的位移–時間圖。繩上一個波峰與相鄰波谷之間的水平距離是多少？',
    r'A transverse wave travels along a rope at 3.0 m s$^{-1}$. The figure shows the displacement–time graph of a point on the rope. What is the horizontal distance between a crest and an adjacent trough on the rope?',
    sf(lam / 2, 2) + ' m', [sf(lam, 2) + ' m', sf(lam / 4, 2) + ' m', sf(v / Tp, 2) + ' m'],
    F(r'由線圖 $T=0.2$ s，$\lambda=vT=3.0\times0.2=«l»$ m。波峰與相鄰波谷相距 $\dfrac{\lambda}{2}=«h»$ m。@0：這是一個波長；@1：這是 $\dfrac{\lambda}{4}$；@2：誤用 $\dfrac{v}{T}$。', l=sf(lam, 2), h=sf(lam / 2, 2)),
    F(r'From the graph $T=0.2$ s, so $\lambda=vT=3.0\times0.2=«l»$ m. A crest and an adjacent trough are $\dfrac{\lambda}{2}=«h»$ m apart. @0: this is one wavelength; @1: this is $\dfrac{\lambda}{4}$; @2: $\dfrac{v}{T}$ wrongly used.', l=sf(lam, 2), h=sf(lam / 2, 2)),
    **figs(wg, 't', 16, 3, ticks(2, 8, 0.05, tkf(2)), ytk(2, '1.0'), [(sinf(2, 8, math.pi / 2), 'thick', 0, 16)], xu='s')))
assert sf(lam / 2, 2) == '0.30'

# ---- GM8 難：P、Q 兩點的 d–t 圖 + PQ → v
Tp, d = 0.4, 0.30
# Q 在 P 前方（波由 P 傳到 Q），Q 的振動落後 3T/4
lam = d / 0.75
v = lam / Tp
gP = sinf(2, 8)
gQ = lambda u: 2 * math.sin(2 * math.pi * u / 8 - 1.5 * math.pi)
assert abs(gQ(0) - 2) < 1e-9
pl = {'zh': ('實線：P', '虛線：Q'), 'en': ('solid line: P', 'dashed line: Q')}
Q.append(mc(3, T,
    r'一列橫波沿一條繩由 P 傳向 Q。P、Q 兩點相距 0.30 m，這距離少於一個波長。下圖顯示 P（實線）和 Q（虛線）的位移–時間圖。這列波的波速是多少？',
    r'A transverse wave travels along a rope from P to Q. Points P and Q are 0.30 m apart, which is less than one wavelength. The figure shows the displacement–time graphs of P (solid line) and Q (dashed line). What is the speed of the wave?',
    sf(v, 2) + ' ' + MS, [sf(4 * d / Tp, 2) + ' ' + MS, sf(d / Tp, 2) + ' ' + MS, sf(2 * d / Tp, 2) + ' ' + MS],
    F(r'由圖 $T=0.4$ s。Q 在 $t=0$ 已在波峰，P 要到 $t=0.1$ s 才到波峰，看似 Q 領先 $\dfrac{T}{4}$。但波由 P 傳到 Q，Q 的振動必定落後於 P，所以 Q 落後 P $\dfrac{3T}{4}$，PQ $=\dfrac{3}{4}\lambda$。$\lambda=\dfrac{0.30}{0.75}=0.40$ m，$v=\dfrac{0.40}{0.4}=«v»$ m s$^{-1}$。@0：誤以為 PQ $=\dfrac{\lambda}{4}$；@1：把 PQ 當作波長；@2：誤以為 PQ $=\dfrac{\lambda}{2}$。', v=sf(v, 2)),
    F(r'From the graph $T=0.4$ s. Q is at a crest at $t=0$ while P reaches a crest at $t=0.1$ s, so Q seems to lead by $\dfrac{T}{4}$. But the wave travels from P to Q, so Q must lag behind P, i.e. by $\dfrac{3T}{4}$, and PQ $=\dfrac{3}{4}\lambda$. $\lambda=\dfrac{0.30}{0.75}=0.40$ m, $v=\dfrac{0.40}{0.4}=«v»$ m s$^{-1}$. @0: PQ wrongly taken as $\dfrac{\lambda}{4}$; @1: PQ taken as one wavelength; @2: PQ wrongly taken as $\dfrac{\lambda}{2}$.', v=sf(v, 2)),
    **figs(lambda L: PIC + wg_body(L, 't', 16, 3, ticks(2, 8, 0.1, tkf(1)), ytk(2, '2.0'), [(gP, 'thick', 0, 16), (gQ, 'thick,dashed', 0, 16)], xu='s')
           + r'\node[right,align=left,font=\footnotesize] at (8.9,1.0) {%s\\%s};' % pl[L] + END)))
assert sf(v, 2) == '1.0'

# ---- GM9 中：d–x 圖 + 粒子路程 → v
A, lam, path, t = 2.0, 0.50, 24.0, 1.5
f = path / (4 * A) / t
v = f * lam
Q.append(mc(2, T,
    r'下圖是一列沿繩傳播的橫波在某一刻的位移–距離圖。在 1.5 s 內，繩上一點行經的總路程是 24 cm。這列波的波速是多少？',
    r'The figure shows the displacement–distance graph of a transverse wave travelling along a rope at a certain instant. In 1.5 s, a point on the rope travels a total distance of 24 cm. What is the speed of the wave?',
    sf(v, 2) + ' ' + MS, [sf(path / (2 * A) / t * lam, 2) + ' ' + MS, sf(path / A / t * lam, 2) + ' ' + MS, sf(path / (4 * A) * lam, 2) + ' ' + MS],
    F(r'由圖 $A=2.0$ cm，$\lambda=0.50$ m。每次全振動行經 $4A=8.0$ cm，所以 1.5 s 內有 $\dfrac{24}{8.0}=3$ 次全振動，$f=\dfrac{3}{1.5}=2.0$ Hz。$v=f\lambda=2.0\times0.50=«v»$ m s$^{-1}$。@0：以為每次全振動行經 $2A$；@1：以為每次全振動行經 $A$；@2：把振動次數 3 當作頻率。', v=sf(v, 2)),
    F(r'From the graph $A=2.0$ cm and $\lambda=0.50$ m. Each oscillation covers $4A=8.0$ cm, so there are $\dfrac{24}{8.0}=3$ oscillations in 1.5 s, $f=\dfrac{3}{1.5}=2.0$ Hz. $v=f\lambda=2.0\times0.50=«v»$ m s$^{-1}$. @0: each oscillation taken as $2A$; @1: each oscillation taken as $A$; @2: the number of oscillations 3 taken as the frequency.', v=sf(v, 2)),
    **figs(wg, 'x', 20, 3, ticks(5, 4, 0.25, tkf(2)), ytk(2, '2.0'), [(sinf(-2, 10), 'thick', 0, 20)])))
assert sf(v, 2) == '1.0'

# ---- GM10 易：兩種線圖的分別（概念）
Q.append(mc(1, T,
    r'下列哪一項正確比較一列行進波的位移–距離圖和位移–時間圖？',
    r'Which of the following correctly compares the displacement–distance graph and the displacement–time graph of a travelling wave?',
    ('兩幅圖的縱軸都是粒子的位移；位移–距離圖上相鄰兩個波峰的距離是波長，位移–時間圖上相鄰兩個波峰的時間間隔是周期',
     'Both graphs have particle displacement on the vertical axis; adjacent crests are one wavelength apart on the displacement–distance graph and one period apart on the displacement–time graph'),
    [('兩幅圖都可以直接讀出波長', 'The wavelength can be read directly from both graphs'),
     ('兩幅圖都可以直接讀出周期', 'The period can be read directly from both graphs'),
     ('位移–距離圖顯示一個粒子在不同時刻的位移；位移–時間圖顯示不同粒子在同一時刻的位移',
      'The displacement–distance graph shows the displacement of one particle at different times; the displacement–time graph shows the displacements of different particles at the same instant')],
    r'位移–距離圖是某一刻所有粒子的「快照」，橫軸是距離，可讀出波長；位移–時間圖是一個粒子的位移隨時間的變化，橫軸是時間，可讀出周期。兩者都可讀出振幅。@0、@1：每幅圖只能讀出其中一個；@2：把兩種圖的意思倒轉了。',
    r'A displacement–distance graph is a "snapshot" of all particles at one instant; its horizontal axis is distance, giving the wavelength. A displacement–time graph shows how one particle’s displacement changes with time; its horizontal axis is time, giving the period. Both give the amplitude. @0, @1: each graph gives only one of them; @2: the meanings of the two graphs are swapped.'))

# ---- GM11 易：d–x（cm）+ v → f
lam, v = 0.12, 0.36
f = v / lam
Q.append(mc(1, T,
    r'一列橫波以 0.36 m s$^{-1}$ 沿一條彈性繩傳播。下圖是該繩在某一刻的位移–距離圖。這列波的頻率是多少？',
    r'A transverse wave travels along an elastic cord at 0.36 m s$^{-1}$. The figure shows the displacement–distance graph of the cord at a certain instant. What is the frequency of the wave?',
    sf(f, 2) + ' Hz', [sf(lam / v, 2) + ' Hz', sf(v / 12, 2) + ' Hz', sf(v / 0.24, 2) + ' Hz'],
    F(r'由圖 $\lambda=12$ cm $=0.12$ m。$f=\dfrac{v}{\lambda}=\dfrac{0.36}{0.12}=«f»$ Hz。@0：誤用 $\dfrac{\lambda}{v}$；@1：沒有把 cm 換算成 m；@2：把整幅圖 24 cm 當作波長。', f=sf(f, 2)),
    F(r'From the graph $\lambda=12$ cm $=0.12$ m. $f=\dfrac{v}{\lambda}=\dfrac{0.36}{0.12}=«f»$ Hz. @0: $\dfrac{\lambda}{v}$ wrongly used; @1: cm not converted to m; @2: the whole 24 cm of the graph taken as the wavelength.', f=sf(f, 2)),
    **figs(wg, 'x', 24, 3, ticks(4, 6, 4, tk), ytk(2, '1.0'), [(sinf(2, 12, math.pi), 'thick', 0, 24)], xu='cm')))
assert sf(f, 2) == '3.0'

# ---- GM12 中：由 d–t 圖找出是 d–x 圖上哪一點
g = sinf(2, 8)
labs = {'P': 2, 'Q': 4, 'R': 6, 'S': 8}
# d–t 圖：由零開始先向下 → 粒子在平衡位置向下
cand = [k for k, u in labs.items() if abs(g(u)) < 1e-9 and pvel(g, u, +1) < 0]
assert cand == ['S']
fig = two(lambda L, ox, oy: wg_body(L, 'x', 12, 3, ticks(2, 6, 0.2, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 12)],
                                    pts=[(2, 2, 'P', 'above'), (4, 0, 'Q', 'above right'), (6, -2, 'R', 'below'), (8, 0, 'S', 'below right')],
                                    arrow='right', ox=ox, oy=oy, title=G1[L]),
          lambda L, ox, oy: wg_body(L, 't', 12, 3, ticks(2, 6, 0.1, tkf(1)), ytk(2, '2.0'), [(sinf(-2, 8), 'thick', 0, 12)], xu='s', ox=ox, oy=oy, title=G2[L]))
Q.append(mc(2, T,
    r'一列橫波沿一條長繩向右傳播。線圖 1 是該繩在 $t=0$ 時的位移–距離圖，P、Q、R、S 是繩上四點。線圖 2 是其中一點由 $t=0$ 開始的位移–時間圖（向上的位移為正）。線圖 2 是哪一點的位移–時間圖？',
    r'A transverse wave travels to the right along a long rope. Graph 1 is the displacement–distance graph of the rope at $t=0$; P, Q, R and S are four points on the rope. Graph 2 is the displacement–time graph of one of these points starting from $t=0$ (upward displacement is positive). Which point does Graph 2 belong to?',
    'S', ['P', 'Q', 'R'],
    r'線圖 2：$t=0$ 時位移為零，之後位移變為負，即該點在平衡位置並正向下運動。P、R 在波峰、波谷，不合。波向右傳播，Q 的後一點（左方）在上方，Q 向上；S 的後一點在下方，S 向下。所以答案是 S。',
    r'Graph 2: the displacement is zero at $t=0$ and then becomes negative, so the point is at equilibrium moving down. P and R are at a crest and a trough, so they are ruled out. The wave travels right: the point behind Q (on its left) is above it, so Q moves up; the point behind S is below it, so S moves down. The answer is S.',
    **fig))

# ---- GM13 難：P 的 d–t 圖 + t = 0.3 s 的 d–x 圖 → 方向及波速
Tp, lam = 0.6, 1.8
v = lam / Tp
# 向右：y = A sin(2π(t/T - x/λ))；t = T/2 時 y = A sin(2πx/λ)
yR = lambda x, t: math.sin(2 * math.pi * (t / Tp - x / lam))
yL = lambda x, t: math.sin(2 * math.pi * (t / Tp + x / lam))
assert abs(yR(0.45, 0.3) - 1) < 1e-9 and abs(yL(0.45, 0.3) + 1) < 1e-9
fig = two(lambda L, ox, oy: wg_body(L, 't', 12, 3, ticks(2, 6, 0.1, tkf(1)), ytk(2, '2.0'), [(sinf(2, 12), 'thick', 0, 12)], xu='s', ox=ox, oy=oy,
                                    title='線圖 1（P）' if L == 'zh' else 'Graph 1 (P)'),
          lambda L, ox, oy: wg_body(L, 'x', 12, 3, ticks(2, 6, 0.6, tkf(1)), ytk(2, '2.0'), [(sinf(2, 6), 'thick', 0, 12)], pts=[(0, 0, 'P', 'above left')], ox=ox, oy=oy,
                                    title=r'線圖 2（$t=0.3$ s）' if L == 'zh' else r'Graph 2 ($t=0.3$ s)'))
Q.append(mc(3, T,
    r'一列橫波沿一條長繩傳播。線圖 1 是繩上一點 P 的位移–時間圖，線圖 2 是該繩在 $t=0.3$ s 時的位移–距離圖，P 位於 $x=0$ 處（向上的位移為正）。下列哪一項正確描述這列波？',
    r'A transverse wave travels along a long rope. Graph 1 is the displacement–time graph of a point P on the rope. Graph 2 is the displacement–distance graph of the rope at $t=0.3$ s, with P at $x=0$ (upward displacement is positive). Which of the following correctly describes the wave?',
    ('向右傳播，波速 ' + sf(v, 2) + ' ' + MS, 'travels to the right at ' + sf(v, 2) + ' ' + MS),
    [('向左傳播，波速 ' + sf(v, 2) + ' ' + MS, 'travels to the left at ' + sf(v, 2) + ' ' + MS),
     ('向右傳播，波速 ' + sf(lam / 0.3, 2) + ' ' + MS, 'travels to the right at ' + sf(lam / 0.3, 2) + ' ' + MS),
     ('向左傳播，波速 ' + sf(lam / 0.3, 2) + ' ' + MS, 'travels to the left at ' + sf(lam / 0.3, 2) + ' ' + MS)],
    F(r'線圖 1：在 $t=0.3$ s，P 在平衡位置並正向下運動（之後位移變負）；$T=0.6$ s。線圖 2：P 右方的繩在上方。若波向左傳播，P 的後一點在右方（在 P 上方），P 應向上運動，與線圖 1 不符；所以波向右傳播（P 的後一點在左方，在 P 下方）。$\lambda=1.8$ m，$v=\dfrac{1.8}{0.6}=«v»$ m s$^{-1}$。@0：方向錯誤；@1、@2：把 0.3 s 當作周期。', v=sf(v, 2)),
    F(r'Graph 1: at $t=0.3$ s, P is at equilibrium moving down (its displacement then becomes negative); $T=0.6$ s. Graph 2: the rope on the right of P is above it. If the wave travelled to the left, the point behind P would be on its right (above P) and P would move up, which contradicts Graph 1. Hence the wave travels to the right (the point behind P is on its left, below P). $\lambda=1.8$ m, $v=\dfrac{1.8}{0.6}=«v»$ m s$^{-1}$. @0: wrong direction; @1, @2: 0.3 s taken as the period.', v=sf(v, 2)),
    **fig))
assert sf(v, 2) == '3.0'
# 線圖 1：T = 12 格 = 0.6 s；t = 0.3 s（6 格）時 P 在平衡位置向下
assert abs(sinf(2, 12)(6)) < 1e-9 and sinf(2, 12)(6.01) < 0

# ---- GM14 易：海浪浮標 d–t 圖 + v → λ
Tp, v = 4.0, 4.5
lam = v * Tp
Q.append(mc(1, T,
    r'海浪以 4.5 m s$^{-1}$ 向岸邊傳播。下圖是海面上一個浮標的位移–時間圖。海浪的波長是多少？',
    r'Sea waves travel towards the shore at 4.5 m s$^{-1}$. The figure shows the displacement–time graph of a buoy on the sea. What is the wavelength of the sea waves?',
    sf(lam, 2) + ' m', [sf(v * 2, 2) + ' m', sf(v / Tp, 2) + ' m', sf(v * 8, 2) + ' m'],
    F(r'由圖 $T=4.0$ s。$\lambda=vT=4.5\times4.0=«l»$ m。@0：把半個周期 2.0 s 當作周期；@1：誤用 $\dfrac{v}{T}$；@2：把兩個周期 8.0 s 當作周期。', l=sf(lam, 2)),
    F(r'From the graph $T=4.0$ s. $\lambda=vT=4.5\times4.0=«l»$ m. @0: half a period (2.0 s) taken as the period; @1: $\dfrac{v}{T}$ wrongly used; @2: two periods (8.0 s) taken as the period.', l=sf(lam, 2)),
    **figs(wg, 't', 16, 3, ticks(2, 8, 1, tk), ytk(2, '0.6'), [(sinf(2, 8, math.pi), 'thick', 0, 16)], xu='s', yu='m')))
assert sf(lam, 2) == '18'

# ---- GM15 中：兩圖合用，判斷題
lam, Tp = 0.8, 0.4
fig = two(lambda L, ox, oy: wg_body(L, 'x', 16, 3, ticks(2, 8, 0.2, tkf(1)), ytk(2, '5'), [(sinf(2, 8, math.pi), 'thick', 0, 16)], ox=ox, oy=oy, title=G1[L]),
          lambda L, ox, oy: wg_body(L, 't', 16, 3, ticks(2, 8, 0.1, tkf(1)), ytk(2, '5'), [(sinf(2, 8, -math.pi / 2), 'thick', 0, 16)], xu='s', ox=ox, oy=oy, title=G2[L]))
Q.append(mc(2, T,
    r'線圖 1 是一列沿繩傳播的橫波在某一刻的位移–距離圖，線圖 2 是同一列波上某點的位移–時間圖。下列哪些敘述正確？\\(1) 波速是 2.0 m s$^{-1}$。\\(2) 繩上每一點都以周期 0.4 s 振動。\\(3) 在 0.2 s 內，繩上每一點沿傳播方向移動 0.4 m。',
    r'Graph 1 is the displacement–distance graph of a transverse wave travelling along a rope at a certain instant. Graph 2 is the displacement–time graph of a point on the same wave. Which of the following statements are correct?\\(1) The wave speed is 2.0 m s$^{-1}$.\\(2) Every point on the rope oscillates with a period of 0.4 s.\\(3) In 0.2 s, every point on the rope moves 0.4 m along the direction of travel.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) $v=\dfrac{\lambda}{T}=\dfrac{0.8}{0.4}=2.0$ m s$^{-1}$，正確。(2) 繩上各點以相同頻率振動，周期都是 0.4 s，正確。(3) 0.4 m 是波形在 0.2 s 內移動的距離；繩上各點只在平衡位置附近上下振動，不會沿傳播方向移動，錯誤。',
    r'(1) $v=\dfrac{\lambda}{T}=\dfrac{0.8}{0.4}=2.0$ m s$^{-1}$, correct. (2) All points oscillate at the same frequency, so each has period 0.4 s, correct. (3) 0.4 m is the distance moved by the waveform in 0.2 s; the points only oscillate up and down about their equilibrium positions and do not move along the direction of travel, incorrect.',
    **fig))
assert abs(lam / Tp - 2.0) < 1e-9

# ---- GM16 易：d–t 圖讀振幅及頻率
Q.append(mc(1, T,
    r'下圖是一列橫波上某點的位移–時間圖。這列波的振幅和頻率分別是多少？',
    r'The figure shows the displacement–time graph of a point on a transverse wave. What are the amplitude and the frequency of the wave?',
    ('4 cm，2.0 Hz', '4 cm, 2.0 Hz'), [('8 cm，2.0 Hz', '8 cm, 2.0 Hz'), ('4 cm，0.50 Hz', '4 cm, 0.50 Hz'), ('8 cm，0.50 Hz', '8 cm, 0.50 Hz')],
    r'振幅是由平衡位置至波峰的位移 = 4 cm。由圖 $T=0.5$ s，$f=\dfrac{1}{T}=2.0$ Hz。@0、@2：把波峰至波谷的 8 cm 當作振幅；@1、@2：把周期 0.5 s 當作頻率。',
    r'The amplitude is the displacement from equilibrium to a crest = 4 cm. From the graph $T=0.5$ s, so $f=\dfrac{1}{T}=2.0$ Hz. @0, @2: the crest-to-trough 8 cm taken as the amplitude; @1, @2: the period 0.5 s taken as the frequency.',
    **figs(wg, 't', 15, 3, ticks(5, 3, 0.5, tkf(1)), ytk(2, '4'), [(sinf(2, 5), 'thick', 0, 15)], xu='s')))

# ---- GM17 難：波到達 P 前 P 靜止的 d–t 圖 → λ
OP, ta, Tp = 1.0, 0.40, 0.20
v = OP / ta
lam = v * Tp
gP = lambda u: 0 if u <= 8 else 2 * math.sin(2 * math.pi * (u - 8) / 4)
Q.append(mc(3, T,
    r'在 $t=0$ 時，一名學生開始上下抖動一條長繩的一端 O，產生一列連續橫波。繩上一點 P 與 O 相距 1.0 m。下圖是 P 的位移–時間圖。這列波的波長是多少？',
    r'At $t=0$, a student starts to move one end O of a long rope up and down, producing a continuous transverse wave. A point P on the rope is 1.0 m from O. The figure shows the displacement–time graph of P. What is the wavelength of the wave?',
    sf(lam, 2) + ' m', [sf(OP, 2) + ' m', sf(v * 0.1, 2) + ' m', sf(OP / 0.6 * Tp, 2) + ' m'],
    F(r'波在 $t=0.40$ s 才到達 P，所以 $v=\dfrac{1.0}{0.40}=2.5$ m s$^{-1}$。P 開始振動後 $T=0.20$ s。$\lambda=vT=2.5\times0.20=«l»$ m。@0：把 OP 當作波長；@1：把半個周期 0.10 s 當作周期；@2：用 $t=0.60$ s 計波速。', l=sf(lam, 2)),
    F(r'The wave reaches P only at $t=0.40$ s, so $v=\dfrac{1.0}{0.40}=2.5$ m s$^{-1}$. After P starts to oscillate, $T=0.20$ s. $\lambda=vT=2.5\times0.20=«l»$ m. @0: OP taken as the wavelength; @1: half a period (0.10 s) taken as the period; @2: $t=0.60$ s used to find the speed.', l=sf(lam, 2)),
    **figs(wg, 't', 16, 3, ticks(4, 4, 0.2, tkf(1)), ytk(2, '1.0'), [(gP, 'thick', 0, 16)], xu='s')))
assert sf(lam, 2) == '0.50'

# ---------------- graphs SQ ----------------
# ---- GSQ1 易：浮標 d–x 及 d–t 圖
lam, A, Tp = 0.60, 3.0, 0.50
f = 1 / Tp
v = f * lam
fig = two(lambda L, ox, oy: wg_body(L, 'x', 12, 4, ticks(3, 4, 0.3, tkf(1)), ytk(3, '3'), [(sinf(3, 6, math.pi / 2), 'thick', 0, 12)], ox=ox, oy=oy, title=G1[L]),
          lambda L, ox, oy: wg_body(L, 't', 15, 4, ticks(5, 3, 0.5, tkf(1)), ytk(3, '3'), [(sinf(3, 5), 'thick', 0, 15)], xu='s', ox=ox, oy=oy, title=G2[L]), gap=6.2)
Q.append(sq(1, T,
    r'水面上有一列向右傳播的水波。線圖 1 是水波在某一刻沿傳播方向的位移–距離圖，線圖 2 是水面上一個浮標的位移–時間圖。',
    r'A water wave travels to the right on a water surface. Graph 1 is the displacement–distance graph of the water wave along the direction of travel at a certain instant. Graph 2 is the displacement–time graph of a float on the water surface.',
    [P(2, 2, r'寫出水波的波長和振幅。', r'Write down the wavelength and the amplitude of the water wave.',
       r'波長 = 0.60 m \quad 1A\\ 振幅 = 3 cm \quad 1A', r'Wavelength = 0.60 m \quad 1A\\ Amplitude = 3 cm \quad 1A', '1A+1A'),
     P(1, 2, r'求水波的頻率。', r'Find the frequency of the water wave.',
       r'$T=0.50$ s，$f=\dfrac{1}{0.50}=2.0$ Hz \quad 1A', r'$T=0.50$ s, $f=\dfrac{1}{0.50}=2.0$ Hz \quad 1A', '1A'),
     P(2, 3, r'求水波的波速。', r'Find the speed of the water wave.',
       F(r'$v=f\lambda=2.0\times0.60$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), F(r'$v=f\lambda=2.0\times0.60$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), '1M+1A')],
    **fig))
assert sf(v, 2) == '1.2'

# ---- GSQ2 中：d–t 圖 + v
Tp, v, A = 0.04, 6.0, 1.5
f = 1 / Tp
lam = v * Tp
path = 0.10 / Tp * 4 * A
Q.append(sq(2, T,
    r'一列橫波以 6.0 m s$^{-1}$ 沿一條拉緊的繩傳播。圖中顯示繩上一點 P 的位移–時間圖（向上的位移為正）。',
    r'A transverse wave travels along a taut string at 6.0 m s$^{-1}$. The figure shows the displacement–time graph of a point P on the string (upward displacement is positive).',
    [P(1, 2, r'求這列波的頻率。', r'Find the frequency of the wave.',
       r'$T=0.04$ s，$f=\dfrac{1}{0.04}=25$ Hz \quad 1A', r'$T=0.04$ s, $f=\dfrac{1}{0.04}=25$ Hz \quad 1A', '1A'),
     P(2, 3, r'求這列波的波長。', r'Find the wavelength of the wave.',
       F(r'$\lambda=\dfrac{v}{f}=\dfrac{6.0}{25}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)), F(r'$\lambda=\dfrac{v}{f}=\dfrac{6.0}{25}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)), '1M+1A'),
     P(2, 2, r'在 $t=0.04$ s，P 正向哪個方向運動？此刻 P 的速率是否最大？',
       r'At $t=0.04$ s, in which direction is P moving? Is the speed of P a maximum at this instant?',
       r'向上 \quad 1A\\ 是，P 在平衡位置，速率最大 \quad 1A', r'Upwards \quad 1A\\ Yes, P is at its equilibrium position, so its speed is a maximum. \quad 1A', '1A+1A'),
     P(2, 3, r'求 P 在 $t=0$ 至 $t=0.10$ s 內行經的總路程。', r'Find the total distance travelled by P from $t=0$ to $t=0.10$ s.',
       F(r'$\dfrac{0.10}{0.04}=2.5$ 次全振動，每次 $4A=6.0$ cm \quad 1M\\ 路程 $=2.5\times6.0=«p»$ cm \quad 1A', p=sf(path, 2)),
       F(r'$\dfrac{0.10}{0.04}=2.5$ oscillations, each covers $4A=6.0$ cm \quad 1M\\ Distance $=2.5\times6.0=«p»$ cm \quad 1A', p=sf(path, 2)), '1M+1A')],
    **figs(wg, 't', 16, 4, ticks(4, 4, 0.02, tkf(2)), ytk(3, '1.5'), [(sinf(3, 8), 'thick', 0, 16)], xu='s')))
assert sf(lam, 2) == '0.24' and sf(path, 2) == '15'

# ---- GSQ3 中：學生讀錯 d–x 圖
Q.append(sq(2, T,
    r'振動器以 5.0 Hz 的頻率在一條長繩上產生橫波。圖中是該繩在某一刻的位移–距離圖。一名學生看圖後說：「波峰與相鄰波谷之間的鉛垂距離是 6 cm，水平距離是 0.3 m，所以這列波的振幅是 6 cm，波長是 0.3 m。」',
    r'A vibrator produces a transverse wave on a long rope at a frequency of 5.0 Hz. The figure shows the displacement–distance graph of the rope at a certain instant. After looking at the graph, a student says, “The vertical distance between a crest and an adjacent trough is 6 cm and the horizontal distance is 0.3 m, so the amplitude is 6 cm and the wavelength is 0.3 m.”',
    [P(2, 3, r'指出該學生的兩個錯誤，並寫出正確的振幅和波長。', r'Point out the two mistakes of the student and write down the correct amplitude and wavelength.',
       r'振幅是平衡位置至波峰的距離，應為 3 cm \quad 1A\\ 波長是相鄰兩個波峰的距離，應為 0.6 m \quad 1A',
       r'The amplitude is the distance from equilibrium to a crest, i.e. 3 cm. \quad 1A\\ The wavelength is the distance between adjacent crests, i.e. 0.6 m. \quad 1A', '1A+1A'),
     P(2, 3, r'求這列波的波速。', r'Find the speed of the wave.',
       r'$v=f\lambda=5.0\times0.6$ \quad 1M\\ $=3.0$ m s$^{-1}$ \quad 1A', r'$v=f\lambda=5.0\times0.6$ \quad 1M\\ $=3.0$ m s$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'把振動器的頻率增至 10 Hz，繩的張力不變。在新的位移–距離圖上，相鄰兩個波峰相距多少？解釋你的答案。',
       r'The frequency of the vibrator is increased to 10 Hz while the tension of the rope is unchanged. How far apart are adjacent crests on the new displacement–distance graph? Explain your answer.',
       r'波速由介質決定，保持 3.0 m s$^{-1}$ \quad 1\\ $\lambda=\dfrac{3.0}{10}=0.30$ m \quad 1A',
       r'The wave speed is determined by the medium and stays at 3.0 m s$^{-1}$. \quad 1\\ $\lambda=\dfrac{3.0}{10}=0.30$ m \quad 1A', '1+1A')],
    **figs(wg, 'x', 12, 4, ticks(3, 4, 0.3, tkf(1)), ytk(3, '3'), [(sinf(3, 6), 'thick', 0, 12)])))

# ---- GSQ4 難：P、Q 的 d–t 圖，兩個傳播方向
Tp, d = 0.6, 0.9
lam1 = d * 4
v1 = lam1 / Tp
lam2 = d / 0.75
gP = sinf(2, 6)
gQ = lambda u: -2 * math.cos(2 * math.pi * u / 6)
pl = {'zh': ('實線：P', '虛線：Q'), 'en': ('solid line: P', 'dashed line: Q')}
Q.append(sq(3, T,
    r'P 和 Q 是一條長繩上相距 0.90 m 的兩點，這距離少於一個波長。圖中顯示一列橫波經過時 P（實線）和 Q（虛線）的位移–時間圖。',
    r'P and Q are two points 0.90 m apart on a long rope; this distance is less than one wavelength. The figure shows the displacement–time graphs of P (solid line) and Q (dashed line) when a transverse wave passes.',
    [P(1, 2, r'Q 比 P 遲多少時間到達波峰？（以少於一個周期計）', r'How much later than P does Q reach a crest? (Give a time less than one period.)',
       r'0.15 s（即 $\dfrac{T}{4}$） \quad 1A', r'0.15 s (i.e. $\dfrac{T}{4}$) \quad 1A', '1A'),
     P(2, 3, r'若波由 P 傳向 Q，求波長。', r'If the wave travels from P to Q, find the wavelength.',
       r'Q 落後 P $\dfrac{T}{4}$，PQ $=\dfrac{\lambda}{4}$ \quad 1M\\ $\lambda=4\times0.90=3.6$ m \quad 1A',
       r'Q lags P by $\dfrac{T}{4}$, so PQ $=\dfrac{\lambda}{4}$ \quad 1M\\ $\lambda=4\times0.90=3.6$ m \quad 1A', '1M+1A'),
     P(2, 3, r'承 (b)，求波速。', r'Following (b), find the wave speed.',
       F(r'$T=0.6$ s \quad 1M\\ $v=\dfrac{3.6}{0.6}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v1, 2)), F(r'$T=0.6$ s \quad 1M\\ $v=\dfrac{3.6}{0.6}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v1, 2)), '1M+1A'),
     P(2, 3, r'若波改為由 Q 傳向 P，求波長。', r'If instead the wave travels from Q to P, find the wavelength.',
       F(r'P 的振動落後 Q，落後 $T-\dfrac{T}{4}=\dfrac{3T}{4}$，PQ $=\dfrac{3}{4}\lambda$ \quad 1M\\ $\lambda=\dfrac{0.90}{0.75}=«l»$ m \quad 1A', l=sf(lam2, 2)),
       F(r'P lags Q by $T-\dfrac{T}{4}=\dfrac{3T}{4}$, so PQ $=\dfrac{3}{4}\lambda$ \quad 1M\\ $\lambda=\dfrac{0.90}{0.75}=«l»$ m \quad 1A', l=sf(lam2, 2)), '1M+1A')],
    **figs(lambda L: PIC + wg_body(L, 't', 12, 3, ticks(3, 4, 0.3, tkf(1)), ytk(2, '2.0'), [(gP, 'thick', 0, 12), (gQ, 'thick,dashed', 0, 12)], xu='s')
           + r'\node[right,align=left,font=\footnotesize] at (6.9,1.0) {%s\\%s};' % pl[L] + END)))
assert sf(v1, 2) == '6.0' and sf(lam2, 2) == '1.2'
# 驗證：Q 落後 P T/4
assert abs(gQ(1.5) - gP(0)) < 1e-9

# ---- GSQ5 中：d–x 圖 + v → 粒子 R 的運動
lam, v = 0.8, 2.0
Tp = lam / v
g = sinf(2, 8)
assert pvel(g, 4, +1) > 0
Q.append(sq(2, T,
    r'一列橫波以 2.0 m s$^{-1}$ 沿一條長繩向右傳播。圖中是該繩在 $t=0$ 時的位移–距離圖，R 是繩上一點（向上的位移為正）。',
    r'A transverse wave travels to the right along a long rope at 2.0 m s$^{-1}$. The figure shows the displacement–distance graph of the rope at $t=0$. R is a point on the rope (upward displacement is positive).',
    [P(1, 1, r'寫出這列波的波長。', r'Write down the wavelength of the wave.', r'0.8 m \quad 1A', r'0.8 m \quad 1A', '1A'),
     P(2, 2, r'求這列波的周期。', r'Find the period of the wave.',
       F(r'$T=\dfrac{\lambda}{v}=\dfrac{0.8}{2.0}$ \quad 1M\\ $=«T»$ s \quad 1A', T=sf(Tp, 2)), F(r'$T=\dfrac{\lambda}{v}=\dfrac{0.8}{2.0}$ \quad 1M\\ $=«T»$ s \quad 1A', T=sf(Tp, 2)), '1M+1A'),
     P(2, 2, r'在 $t=0$ 時，R 的位移是多少？R 正向哪個方向運動？', r'At $t=0$, what is the displacement of R? In which direction is R moving?',
       r'位移 = 0 \quad 1A\\ 向上（R 的後一點在左方，位於 R 上方） \quad 1A', r'Displacement = 0 \quad 1A\\ Upwards (the point behind R, on its left, is above R) \quad 1A', '1A+1A'),
     P(2, 2, r'R 在 $t=0$ 之後何時首次到達波峰？', r'When does R first reach a crest after $t=0$?',
       F(r'R 由平衡位置向上，經 $\dfrac{T}{4}$ 到達波峰 \quad 1M\\ $t=\dfrac{«T»}{4}=«q»$ s \quad 1A', T=sf(Tp, 2), q=sf(Tp / 4, 2)),
       F(r'R moves up from equilibrium and reaches a crest after $\dfrac{T}{4}$ \quad 1M\\ $t=\dfrac{«T»}{4}=«q»$ s \quad 1A', T=sf(Tp, 2), q=sf(Tp / 4, 2)), '1M+1A')],
    **figs(wg, 'x', 16, 3, ticks(2, 8, 0.2, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 16)], pts=[(4, 0, 'R', 'above right')], arrow='right')))
assert sf(Tp / 4, 2) == '0.10'

# ---- GSQ6 易：數據表 → A、T、λ
Tp, A, v = 0.20, 2.0, 0.80
ts = [k * 0.05 for k in range(9)]
ys = [A * math.sin(2 * math.pi * t / Tp) for t in ts]
ycell = ['0' if abs(y) < 1e-9 else ('%.1f' % y if y > 0 else '$-%.1f$' % -y) for y in ys]
lam = v * Tp
tab = {L: table([({'zh': '時間 / s', 'en': 'time / s'}[L], ['%.2f' % t for t in ts]), ({'zh': '位移 / cm', 'en': 'displacement / cm'}[L], ycell)], cw=1.1, hw=2.8)
       for L in ('zh', 'en')}
Q.append(sq(1, T,
    r'一名學生用感應器量度一列沿彈性繩傳播的橫波上某點的位移，所得數據如下表（向上的位移為正）。',
    r'A student uses a sensor to measure the displacement of a point on an elastic cord as a transverse wave travels along it. The data are shown in the table below (upward displacement is positive).',
    [P(2, 2, r'寫出這列波的振幅和周期。', r'Write down the amplitude and the period of the wave.',
       r'振幅 = 2.0 cm \quad 1A\\ 周期 = 0.20 s \quad 1A', r'Amplitude = 2.0 cm \quad 1A\\ Period = 0.20 s \quad 1A', '1A+1A'),
     P(1, 1, r'求這列波的頻率。', r'Find the frequency of the wave.', r'$f=\dfrac{1}{0.20}=5.0$ Hz \quad 1A', r'$f=\dfrac{1}{0.20}=5.0$ Hz \quad 1A', '1A'),
     P(2, 2, r'已知波速是 0.80 m s$^{-1}$，求波長。', r'Given that the wave speed is 0.80 m s$^{-1}$, find the wavelength.',
       F(r'$\lambda=\dfrac{v}{f}=\dfrac{0.80}{5.0}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)), F(r'$\lambda=\dfrac{v}{f}=\dfrac{0.80}{5.0}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)), '1M+1A'),
     P(1, 2, r'解釋為何單憑這些數據不能求得波長。', r'Explain why the wavelength cannot be found from these data alone.',
       r'數據只顯示一點的位移隨時間的變化（只能得出周期），沒有不同位置的資料。 \quad 1',
       r'The data only show how the displacement of one point varies with time (giving the period); there is no information about different positions. \quad 1', '1')],
    fig_zh=tab['zh'], fig_en=tab['en']))
assert sf(lam, 2) == '0.16'

# ---- GSQ7 難：波源開始振動，P 的 d–t 圖
OP, ta, Tp = 0.60, 0.30, 0.20
v = OP / ta
lam = v * Tp
gP = lambda u: 0 if u <= 6 else 2 * math.sin(2 * math.pi * (u - 6) / 4)
Q.append(sq(3, T,
    r'在 $t=0$ 時，長繩一端的波源 O 開始上下振動，在繩上產生一列向右傳播的連續橫波。繩上一點 P 與 O 相距 0.60 m。圖中是 P 由 $t=0$ 至 $t=0.90$ s 的位移–時間圖（向上的位移為正）。',
    r'At $t=0$, the source O at one end of a long rope starts to oscillate up and down, producing a continuous transverse wave travelling to the right. A point P on the rope is 0.60 m from O. The figure shows the displacement–time graph of P from $t=0$ to $t=0.90$ s (upward displacement is positive).',
    [P(2, 2, r'求這列波的波速。', r'Find the speed of the wave.',
       F(r'波在 $t=0.30$ s 到達 P \quad 1M\\ $v=\dfrac{0.60}{0.30}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), F(r'The wave reaches P at $t=0.30$ s \quad 1M\\ $v=\dfrac{0.60}{0.30}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), '1M+1A'),
     P(2, 2, r'求這列波的波長。', r'Find the wavelength of the wave.',
       F(r'$T=0.20$ s \quad 1M\\ $\lambda=vT=«v»\times0.20=«l»$ m \quad 1A', v=sf(v, 2), l=sf(lam, 2)), F(r'$T=0.20$ s \quad 1M\\ $\lambda=vT=«v»\times0.20=«l»$ m \quad 1A', v=sf(v, 2), l=sf(lam, 2)), '1M+1A'),
     P(1, 2, r'在 $t=0.90$ s 時，O 與 P 之間有多少個波長？', r'At $t=0.90$ s, how many wavelengths are there between O and P?',
       F(r'$\dfrac{0.60}{«l»}=1.5$ 個 \quad 1A', l=sf(lam, 2)), F(r'$\dfrac{0.60}{«l»}=1.5$ \quad 1A', l=sf(lam, 2)), '1A'),
     P(1, 2, r'波源 O 在 $t=0$ 時先向上還是向下運動？解釋你的答案。', r'Did the source O first move up or down at $t=0$? Explain your answer.',
       r'向上。繩上每一點都重複波源的振動，P 開始振動時先向上，所以 O 也先向上。 \quad 1',
       r'Up. Every point on the rope repeats the motion of the source; P first moves up when it starts to oscillate, so O also first moved up. \quad 1', '1')],
    **figs(wg, 't', 18, 3, ticks(2, 9, 0.1, tkf(1)), ytk(2, '2.0'), [(gP, 'thick', 0, 18)], xu='s')))
assert sf(lam, 2) == '0.40' and sf(v, 2) == '2.0'

# ---- GSQ8 中：用錄影求 λ 及 T（實驗描述）
lam, Tp = 0.75, 0.30
v = lam / Tp
Q.append(sq(2, T,
    r'一名學生想量度一條長繩上連續橫波的波長和周期。他在繩後放一把長 3 m 的刻度尺，並用攝錄機以每秒 30 格的速率拍攝繩的運動。',
    r'A student wants to measure the wavelength and the period of a continuous transverse wave on a long rope. He places a 3 m long scale behind the rope and films the motion of the rope with a video camera at 30 frames per second.',
    [P(2, 3, r'描述如何利用影片中的一格畫面求波長。', r'Describe how the wavelength can be found from one frame of the video.',
       r'選一格畫面（即一幅位移–距離「快照」），用刻度尺讀出相鄰兩個波峰的位置 \quad 1\\ 量度多個波長的總距離再除以波長數目，以減少誤差 \quad 1',
       r'Choose one frame (a “snapshot”, i.e. a displacement–distance picture) and read the positions of adjacent crests using the scale. \quad 1\\ Measure the total distance of several wavelengths and divide by the number of wavelengths to reduce error. \quad 1', '1+1'),
     P(2, 3, r'描述如何利用影片求周期。', r'Describe how the period can be found from the video.',
       r'在繩上選定一點（例如貼上小標記），逐格觀察它由波峰到下一次波峰所經的格數 \quad 1\\ 周期 = 格數 $\times\dfrac{1}{30}$ s；可量度多次振動再取平均 \quad 1',
       r'Choose a point on the rope (e.g. stick a small marker on it) and count the number of frames it takes to go from a crest to the next crest. \quad 1\\ Period = number of frames $\times\dfrac{1}{30}$ s; time several oscillations and take the average. \quad 1', '1+1'),
     P(2, 2, r'該學生量得波長為 0.75 m、周期為 0.30 s。求波速。', r'The student finds that the wavelength is 0.75 m and the period is 0.30 s. Find the wave speed.',
       F(r'$v=\dfrac{\lambda}{T}=\dfrac{0.75}{0.30}$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), F(r'$v=\dfrac{\lambda}{T}=\dfrac{0.75}{0.30}$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), '1M+1A')]))
assert sf(v, 2) == '2.5'

# ---- GSQ9 易：d–x 圖 cm/mm
lam, A, f = 0.40, 5, 3.0
v = f * lam
Q.append(sq(1, T,
    r'振動器以 3.0 Hz 的頻率在一條拉緊的橡皮繩上產生橫波。圖中是該繩在某一刻的位移–距離圖。',
    r'A vibrator produces a transverse wave on a taut rubber cord at a frequency of 3.0 Hz. The figure shows the displacement–distance graph of the cord at a certain instant.',
    [P(1, 1, r'寫出波長。', r'Write down the wavelength.', r'40 cm（0.40 m） \quad 1A', r'40 cm (0.40 m) \quad 1A', '1A'),
     P(1, 1, r'寫出振幅。', r'Write down the amplitude.', r'5 mm \quad 1A', r'5 mm \quad 1A', '1A'),
     P(2, 2, r'求波速。', r'Find the wave speed.',
       F(r'$v=f\lambda=3.0\times0.40$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), F(r'$v=f\lambda=3.0\times0.40$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), '1M+1A'),
     P(1, 2, r'把頻率增至 6.0 Hz（張力不變），新的波長是多少？', r'The frequency is increased to 6.0 Hz (tension unchanged). What is the new wavelength?',
       r'波速不變，$\lambda=\dfrac{1.2}{6.0}=0.20$ m \quad 1A', r'The speed is unchanged, $\lambda=\dfrac{1.2}{6.0}=0.20$ m \quad 1A', '1A')],
    **figs(wg, 'x', 16, 6, ticks(2, 8, 10, tk), ytk(5, '5'), [(sinf(5, 8, math.pi / 2), 'thick', 0, 16)], xu='cm', yu='mm')))
assert sf(v, 2) == '1.2'

# ---- GSQ10 難：d–x 圖 + K 的 d–t 圖 → 方向
lam, Tp = 1.0, 0.40
v = lam / Tp
g = sinf(2, 8)
assert pvel(g, 4, +1) > 0 and pvel(g, 4, -1) < 0  # K 向下 → 向左
fig = two(lambda L, ox, oy: wg_body(L, 'x', 16, 3, ticks(4, 4, 0.5, tkf(1)), ytk(2, '3'), [(g, 'thick', 0, 16)], pts=[(4, 0, 'K', 'above right')], ox=ox, oy=oy,
                                    title=G1[L] + (r'（$t=0$）' if L == 'zh' else r' ($t=0$)')),
          lambda L, ox, oy: wg_body(L, 't', 16, 3, ticks(4, 4, 0.2, tkf(1)), ytk(2, '3'), [(sinf(-2, 8), 'thick', 0, 16)], xu='s', ox=ox, oy=oy,
                                    title=G2[L] + ('（K）' if L == 'zh' else ' (K)')))
Q.append(sq(3, T,
    r'一列橫波沿一條長繩傳播。線圖 1 是該繩在 $t=0$ 時的位移–距離圖，K 是繩上 $x=0.5$ m 處的一點；線圖 2 是 K 由 $t=0$ 開始的位移–時間圖（向上的位移為正）。',
    r'A transverse wave travels along a long rope. Graph 1 is the displacement–distance graph of the rope at $t=0$, and K is a point on the rope at $x=0.5$ m. Graph 2 is the displacement–time graph of K starting from $t=0$ (upward displacement is positive).',
    [P(2, 2, r'寫出這列波的波長和周期。', r'Write down the wavelength and the period of the wave.',
       r'波長 = 1.0 m \quad 1A\\ 周期 = 0.4 s \quad 1A', r'Wavelength = 1.0 m \quad 1A\\ Period = 0.4 s \quad 1A', '1A+1A'),
     P(2, 3, r'這列波向哪個方向傳播？解釋你的答案。', r'In which direction does the wave travel? Explain your answer.',
       r'由線圖 2，$t=0$ 時 K 正向下運動 \quad 1\\ K 的後一點應在 K 下方，即在 K 的右方，所以波向左傳播 \quad 1A',
       r'From Graph 2, K is moving down at $t=0$. \quad 1\\ The point behind K must be below K, i.e. on its right, so the wave travels to the left. \quad 1A', '1+1A'),
     P(1, 2, r'求波速。', r'Find the wave speed.', F(r'$v=\dfrac{1.0}{0.4}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), F(r'$v=\dfrac{1.0}{0.4}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), '1A'),
     P(1, 2, r'波形由 K 傳到 $x=0$ 處需時多久？', r'How long does it take for the waveform to travel from K to $x=0$?',
       F(r'$t=\dfrac{0.5}{«v»}=«t»$ s \quad 1A', v=sf(v, 2), t=sf(0.5 / v, 2)), F(r'$t=\dfrac{0.5}{«v»}=«t»$ s \quad 1A', v=sf(v, 2), t=sf(0.5 / v, 2)), '1A')],
    **fig))
assert sf(v, 2) == '2.5' and sf(0.5 / v, 2) == '0.20'

# ---------------- graphs S ----------------
lam = 1.2 * 0.25
Q.append(s(1, T, 2, 3,
    r'一列橫波以 1.2 m s$^{-1}$ 沿一條繩傳播。在繩上一點的位移–時間圖上，相鄰兩個波峰相隔 0.25 s。求這列波的波長。',
    r'A transverse wave travels along a rope at 1.2 m s$^{-1}$. On the displacement–time graph of a point on the rope, adjacent crests are 0.25 s apart. Find the wavelength of the wave.',
    F(r'$T=0.25$ s，$\lambda=vT=1.2\times0.25$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)),
    F(r'$T=0.25$ s, $\lambda=vT=1.2\times0.25$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2))))
assert sf(lam, 2) == '0.30'

lam = 1.5 / 3
v = 2.0 * lam
Q.append(s(1, T, 2, 3,
    r'在一列水波某一刻的位移–距離圖上，第 1 個波峰與第 4 個波峰相距 1.5 m。水波的頻率是 2.0 Hz。求水波的波速。',
    r'On the displacement–distance graph of a water wave at a certain instant, the 1st crest and the 4th crest are 1.5 m apart. The frequency of the water wave is 2.0 Hz. Find the speed of the water wave.',
    F(r'$\lambda=\dfrac{1.5}{3}=0.50$ m \quad 1M\\ $v=f\lambda=2.0\times0.50=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)),
    F(r'$\lambda=\dfrac{1.5}{3}=0.50$ m \quad 1M\\ $v=f\lambda=2.0\times0.50=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2))))
assert sf(v, 2) == '1.0'

Tp = 2 * (0.35 - 0.15)
v = 0.80 / Tp
Q.append(s(2, T, 2, 3,
    r'一列橫波的波長是 0.80 m。在繩上一點的位移–時間圖上，該點在 $t=0.15$ s 時位於波峰，然後在 $t=0.35$ s 時首次到達波谷。求波速。',
    r'A transverse wave has a wavelength of 0.80 m. On the displacement–time graph of a point on the rope, the point is at a crest at $t=0.15$ s and first reaches a trough at $t=0.35$ s. Find the wave speed.',
    F(r'$\dfrac{T}{2}=0.35-0.15=0.20$ s，$T=0.40$ s \quad 1M\\ $v=\dfrac{0.80}{0.40}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)),
    F(r'$\dfrac{T}{2}=0.35-0.15=0.20$ s, so $T=0.40$ s \quad 1M\\ $v=\dfrac{0.80}{0.40}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2))))
assert sf(v, 2) == '2.0'

n = 60 / (4 * 3.0)
f = n / 2.0
v = f * 0.40
Q.append(s(2, T, 3, 4,
    r'由一列橫波的位移–距離圖讀得振幅為 3.0 cm、波長為 0.40 m。繩上一點在 2.0 s 內行經的總路程是 60 cm。求波速。',
    r'From the displacement–distance graph of a transverse wave, the amplitude is 3.0 cm and the wavelength is 0.40 m. A point on the rope travels a total distance of 60 cm in 2.0 s. Find the wave speed.',
    F(r'每次全振動行經 $4\times3.0=12$ cm，振動次數 $=\dfrac{60}{12}=5$ \quad 1M\\ $f=\dfrac{5}{2.0}=2.5$ Hz \quad 1M\\ $v=2.5\times0.40=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)),
    F(r'Each oscillation covers $4\times3.0=12$ cm; number of oscillations $=\dfrac{60}{12}=5$ \quad 1M\\ $f=\dfrac{5}{2.0}=2.5$ Hz \quad 1M\\ $v=2.5\times0.40=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2))))
assert sf(v, 2) == '1.0'

f = 6 / 10e-3
lam = 340 / f
Q.append(s(2, T, 3, 4,
    r'一列聲波在空氣中以 340 m s$^{-1}$ 傳播。由某空氣粒子的位移–時間圖得知，該粒子在 10 ms 內完成 6 次全振動。求聲波的波長。',
    r'A sound wave travels in air at 340 m s$^{-1}$. From the displacement–time graph of an air particle, the particle completes 6 oscillations in 10 ms. Find the wavelength of the sound wave.',
    F(r'$f=\dfrac{6}{10\times10^{-3}}=600$ Hz \quad 1M\\ $\lambda=\dfrac{v}{f}=\dfrac{340}{600}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)),
    F(r'$f=\dfrac{6}{10\times10^{-3}}=600$ Hz \quad 1M\\ $\lambda=\dfrac{v}{f}=\dfrac{340}{600}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2))))
assert sf(lam, 2) == '0.57'

v = 1.8 / 0.60
lam = v * 0.25
Q.append(s(3, T, 3, 4,
    r'在 $t=0$ 時，波源開始振動，在一條長繩上產生橫波。繩上一點與波源相距 1.8 m，該點在 $t=0.60$ s 時才開始振動。由該點的位移–時間圖讀得周期為 0.25 s。求這列波的波長。',
    r'At $t=0$, a source starts to oscillate and produces a transverse wave on a long rope. A point on the rope 1.8 m from the source starts to oscillate only at $t=0.60$ s. From the displacement–time graph of this point, the period is 0.25 s. Find the wavelength of the wave.',
    F(r'$v=\dfrac{1.8}{0.60}=3.0$ m s$^{-1}$ \quad 1M\\ $\lambda=vT=3.0\times0.25$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)),
    F(r'$v=\dfrac{1.8}{0.60}=3.0$ m s$^{-1}$ \quad 1M\\ $\lambda=vT=3.0\times0.25$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2))))
assert sf(lam, 2) == '0.75'

Tp = 0.020
lam = 15 * Tp
Q.append(s(2, T, 3, 4,
    r'一列橫波以 15 m s$^{-1}$ 沿一條拉緊的弦線傳播。下圖是弦線上一點的位移–時間圖。求這列波的頻率和波長。',
    r'A transverse wave travels along a taut string at 15 m s$^{-1}$. The figure shows the displacement–time graph of a point on the string. Find the frequency and the wavelength of the wave.',
    F(r'$T=20$ ms $=0.020$ s，$f=\dfrac{1}{0.020}=50$ Hz \quad 1A\\ $\lambda=\dfrac{v}{f}=\dfrac{15}{50}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)),
    F(r'$T=20$ ms $=0.020$ s, $f=\dfrac{1}{0.020}=50$ Hz \quad 1A\\ $\lambda=\dfrac{v}{f}=\dfrac{15}{50}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)),
    **figs(wg, 't', 20, 3, ticks(5, 4, 10, tk), ytk(2, '1.0'), [(sinf(2, 10, math.pi), 'thick', 0, 20)], xu='ms', yu='mm')))
assert sf(lam, 2) == '0.30'

# =====================================================================
# 課題 long：縱波的密部與疏部
# =====================================================================
T = 'long'
RP = {'zh': '（向右的位移為正）', 'en': ' (displacement to the right is positive)'}


def lrow(A=0.35, ph=0.0, n=13):
    return [A * math.sin(2 * math.pi * i / 8 + ph) for i in range(n)]


# ---- L1 易：粒子圖找疏部中心
gi = lambda u: math.sin(2 * math.pi * u / 8)
assert not is_comp(gi, 8) and is_comp(gi, 4)
Q.append(mc(1, T,
    r'一列縱波沿一條長彈簧向右傳播。下圖上排顯示彈簧上一些線圈的平衡位置，下排顯示它們在某一刻的位置。在該刻，哪一個線圈位於疏部的中心？',
    r'A longitudinal wave travels to the right along a long spring. In the figure, the upper row shows the equilibrium positions of some coils of the spring and the lower row shows their positions at a certain instant. At this instant, which coil is at the centre of a rarefaction?',
    'S', ['P', 'Q', 'R'],
    r'S 左邊的線圈向左移、右邊的線圈向右移，所以 S 附近的線圈最疏，S 是疏部的中心。@1（Q）兩旁的線圈都向 Q 靠攏，是密部的中心；@0（P）、@2（R）的位移最大，位於密部與疏部之間。',
    r'The coil on the left of S has moved left and the one on its right has moved right, so the coils are farthest apart around S: S is at the centre of a rarefaction. @1 (Q): the coils on both sides move towards Q, so Q is at a compression centre; @0 (P) and @2 (R) have maximum displacements and lie between a compression and a rarefaction.',
    **figs(rows, 13, 0.8, lrow(), {2: 'P', 4: 'Q', 6: 'R', 8: 'S'}, arrow='right')))

# ---- L2 易：密部至疏部距離 + f → v
d, f = 0.15, 20
lam = 2 * d
v = f * lam
Q.append(mc(1, T,
    r'一列縱波沿一條長彈簧傳播，頻率為 20 Hz。某一刻，一個密部的中心與相鄰疏部的中心相距 15 cm。這列波的波速是多少？',
    r'A longitudinal wave of frequency 20 Hz travels along a long spring. At a certain instant, the centre of a compression and the centre of an adjacent rarefaction are 15 cm apart. What is the speed of the wave?',
    sf(v, 2) + ' ' + MS, [sf(f * d, 2) + ' ' + MS, sf(f * 4 * d, 2) + ' ' + MS, sf(f * 30, 2) + ' ' + MS],
    F(r'密部中心與相鄰疏部中心相距 $\dfrac{\lambda}{2}$，$\lambda=30$ cm $=0.30$ m。$v=f\lambda=20\times0.30=«v»$ m s$^{-1}$。@0：把 15 cm 當作波長；@1：誤以為 15 cm 是 $\dfrac{\lambda}{4}$；@2：沒有把 cm 換算成 m。', v=sf(v, 2)),
    F(r'A compression centre and an adjacent rarefaction centre are $\dfrac{\lambda}{2}$ apart, so $\lambda=30$ cm $=0.30$ m. $v=f\lambda=20\times0.30=«v»$ m s$^{-1}$. @0: 15 cm taken as the wavelength; @1: 15 cm wrongly taken as $\dfrac{\lambda}{4}$; @2: cm not converted to m.', v=sf(v, 2))))
assert sf(v, 2) == '6.0'

# ---- L3 易：密部中心的空氣粒子（判斷）
Q.append(mc(1, T,
    r'一列聲波在空氣中傳播。考慮某一刻位於密部中心的空氣粒子。下列哪些敘述正確？\\(1) 該粒子的位移為零。\\(2) 該處的氣壓高於正常氣壓。\\(3) 該粒子瞬時靜止。',
    r'A sound wave travels in air. Consider an air particle at the centre of a compression at a certain instant. Which of the following statements are correct?\\(1) The displacement of the particle is zero.\\(2) The air pressure there is higher than normal.\\(3) The particle is momentarily at rest.',
    st('12'), [st('1'), st('2'), st('123')],
    r'密部中心的粒子在平衡位置（位移為零），兩旁粒子都向它靠攏，所以空氣最密、氣壓最高。粒子在平衡位置時速率最大，並非靜止，所以 (3) 錯。',
    r'The particle at a compression centre is at its equilibrium position (zero displacement) and the particles on both sides have moved towards it, so the air is densest and the pressure is highest there. A particle at its equilibrium position has maximum speed, so it is not at rest: (3) is wrong.'))

# ---- L4 中：向左為正的位移–距離圖
g = sinf(2, 8)
sR = lambda u: -g(u)  # 換回向右為正
labs = {'P': 2, 'Q': 4, 'R': 6, 'S': 8}
assert is_comp(sR, 8) and not is_comp(sR, 4)
Q.append(mc(2, T,
    r'下圖是一列縱波在某一刻的位移–距離圖，圖中以<b>向左</b>的位移為正。P、Q、R、S 是介質中四個粒子的平衡位置。哪一點是密部的中心？'.replace('<b>', '').replace('</b>', ''),
    r'The figure shows the displacement–distance graph of a longitudinal wave at a certain instant. Displacement to the LEFT is taken as positive. P, Q, R and S are the equilibrium positions of four particles in the medium. Which point is the centre of a compression?',
    'S', ['P', 'Q', 'R'],
    r'正位移表示向左。S 左方的粒子位移為負（向右移），S 右方的粒子位移為正（向左移），兩邊都向 S 靠攏，所以 S 是密部的中心。@1（Q）兩旁的粒子都離開 Q，是疏部的中心（若誤當作向右為正便會選它）；@0（P）、@2（R）的位移最大。',
    r'Positive means to the left. Particles just left of S have negative displacement (moved right) and those just right of S have positive displacement (moved left); both move towards S, so S is a compression centre. @1 (Q): particles on both sides move away from Q, so it is a rarefaction centre (chosen if right is wrongly taken as positive); @0 (P) and @2 (R) have maximum displacement.',
    **figs(wg, 'x', 16, 3, ticks(4, 4, 0.5, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 16)],
           pts=[(2, 2, 'P', 'above'), (4, 0, 'Q', 'above right'), (6, -2, 'R', 'below'), (8, 0, 'S', 'below right')])))

# ---- L5 中：表列位移找密部
xs = [0, 15, 30, 45, 60, 75, 90]
ss = [3 * math.sin(2 * math.pi * x / 60) for x in xs]
gx = lambda x: 3 * math.sin(2 * math.pi * x / 60)
assert is_comp(gx, 30) and not is_comp(gx, 60)
cells = ['0' if abs(y) < 1e-9 else ('%d' % round(y) if y > 0 else '$-%d$' % round(-y)) for y in ss]
tab = {L: table([({'zh': '平衡位置 / cm', 'en': 'equilibrium position / cm'}[L], [str(x) for x in xs]),
                 ({'zh': '位移 / mm', 'en': 'displacement / mm'}[L], cells)], cw=1.1, hw=4.2 if L == 'en' else 2.8) for L in ('zh', 'en')}
Q.append(mc(2, T,
    r'一列聲波在空氣中傳播。下表列出某一刻一些空氣粒子的平衡位置及其位移（向右的位移為正）。下列哪一個位置是密部的中心？',
    r'A sound wave travels in air. The table shows the equilibrium positions of some air particles and their displacements at a certain instant (displacement to the right is positive). Which of the following positions is the centre of a compression?',
    '30 cm', ['15 cm', '45 cm', '60 cm'],
    r'在 30 cm 左方（15 cm）的粒子向右移 3 mm，右方（45 cm）的粒子向左移 3 mm，兩者都向 30 cm 靠攏，所以 30 cm 是密部的中心。60 cm 兩旁的粒子都離開它，是疏部的中心；15 cm 和 45 cm 的粒子位移最大。',
    r'The particle on the left of 30 cm (at 15 cm) has moved 3 mm to the right and the one on its right (at 45 cm) has moved 3 mm to the left; both move towards 30 cm, so 30 cm is a compression centre. At 60 cm the particles on both sides move away (rarefaction centre); the particles at 15 cm and 45 cm have maximum displacement.',
    fig_zh=tab['zh'], fig_en=tab['en']))

# ---- L6 中：向左傳播，疏部中心粒子的運動
g = sinf(1, 8)
assert not is_comp(g, 0) and pvel(g, 0, -1) > 0
Q.append(mc(2, T,
    r'一列縱波沿一條長彈簧<b>向左</b>傳播。某一刻，線圈 X 位於疏部的中心。在該刻，下列哪一項正確描述 X 的運動？'.replace('<b>', '').replace('</b>', ''),
    r'A longitudinal wave travels to the left along a long spring. At a certain instant, coil X is at the centre of a rarefaction. Which of the following correctly describes the motion of X at this instant?',
    ('以最高速率向右移動', 'moving to the right with maximum speed'),
    [('以最高速率向左移動', 'moving to the left with maximum speed'), ('瞬時靜止', 'momentarily at rest'),
     ('向左移動，但速率不是最高', 'moving to the left but not with maximum speed')],
    r'X 在平衡位置，速率最高。把縱波畫成位移–距離圖（向右為正），疏部中心是線圖向上穿過橫軸之處。波向左傳播，X 的「後一點」在右方，其位移為正，所以 X 正向右移動。（縱波中，密部中心的粒子沿傳播方向運動，疏部中心的粒子逆傳播方向運動。）',
    r'X is at its equilibrium position, so its speed is maximum. On a displacement–distance graph (right positive), a rarefaction centre is where the graph rises through the axis. The wave travels left, so the point behind X is on its right, which has positive displacement; X is moving to the right. (In a longitudinal wave, particles at compression centres move along the direction of travel and those at rarefaction centres move opposite to it.)'))

# ---- L7 中：向右傳播，疏部中心粒子 3T/4 後
gt = lambda x, t: math.sin(2 * math.pi * (x - t))  # λ=1, T=1，向右
assert not is_comp(lambda x: gt(x, 0), 0)
assert abs(gt(0, 0.75) - 1) < 1e-9
Q.append(mc(2, T,
    r'一列縱波向右傳播，周期為 $T$，振幅為 $A$。在 $t=0$ 時，粒子 Y 位於疏部的中心。在 $t=\dfrac{3T}{4}$ 時，Y 的狀態如何？',
    r'A longitudinal wave of period $T$ and amplitude $A$ travels to the right. At $t=0$, particle Y is at the centre of a rarefaction. What is the state of Y at $t=\dfrac{3T}{4}$?',
    ('在平衡位置右方 $A$ 處，瞬時靜止', 'at a distance $A$ to the right of its equilibrium position, momentarily at rest'),
    [('在平衡位置左方 $A$ 處，瞬時靜止', 'at a distance $A$ to the left of its equilibrium position, momentarily at rest'),
     ('在平衡位置，位於密部的中心', 'at its equilibrium position, at the centre of a compression'),
     ('在平衡位置，位於疏部的中心', 'at its equilibrium position, at the centre of a rarefaction')],
    r'向右傳播時，疏部中心的粒子正以最高速率向左移動。經 $\dfrac{T}{4}$ 到達左方最大位移；經 $\dfrac{T}{2}$ 回到平衡位置（此時是密部中心）並向右移；經 $\dfrac{3T}{4}$ 到達右方最大位移，瞬時靜止。@0：把運動方向弄反；@1 是 $\dfrac{T}{2}$ 時的狀態；@2 是 $T$ 時的狀態。',
    r'For a wave travelling right, a particle at a rarefaction centre is moving left with maximum speed. After $\dfrac{T}{4}$ it reaches its maximum displacement on the left; after $\dfrac{T}{2}$ it is back at equilibrium (now a compression centre) moving right; after $\dfrac{3T}{4}$ it is at its maximum displacement on the right, momentarily at rest. @0: direction reversed; @1 is its state at $\dfrac{T}{2}$; @2 is its state at $T$.'))

# ---- L8 中：彈簧相片 + 密部經過的數目
lam, n, t = 0.36, 15, 3.0
f = n / t
v = f * lam
Q.append(mc(2, T,
    r'一名學生拍下一條長彈簧上縱波的相片，量得相鄰兩個密部的中心相距 36 cm。他又發現在 3.0 s 內有 15 個密部經過彈簧上某一點。這列波的波速是多少？',
    r'A student takes a photo of a longitudinal wave on a long spring and finds that the centres of two adjacent compressions are 36 cm apart. He also finds that 15 compressions pass a point on the spring in 3.0 s. What is the speed of the wave?',
    sf(v, 2) + ' ' + MS, [sf(f * lam / 2, 2) + ' ' + MS, sf(n * lam, 2) + ' ' + MS, sf(f * 36, 2) + ' ' + MS],
    F(r'相鄰密部中心相距一個波長，$\lambda=0.36$ m。$f=\dfrac{15}{3.0}=5.0$ Hz。$v=f\lambda=5.0\times0.36=«v»$ m s$^{-1}$。@0：誤以為相鄰密部相距 $\dfrac{\lambda}{2}$；@1：把 15 當作頻率；@2：沒有把 cm 換算成 m。', v=sf(v, 2)),
    F(r'Adjacent compression centres are one wavelength apart: $\lambda=0.36$ m. $f=\dfrac{15}{3.0}=5.0$ Hz. $v=f\lambda=5.0\times0.36=«v»$ m s$^{-1}$. @0: adjacent compressions wrongly taken as $\dfrac{\lambda}{2}$ apart; @1: 15 taken as the frequency; @2: cm not converted to m.', v=sf(v, 2))))
assert sf(v, 2) == '1.8'

# ---- L9 難：T/4 後哪一點是密部中心
g = sinf(2, 8)
gt = lambda u, tq: g(u - 2 * tq)  # tq 以 T/4 計，每 T/4 移 2 格（λ=8 格）
assert is_comp(lambda u: gt(u, 1), 6)
Q.append(mc(3, T,
    r'下圖是一列向右傳播的縱波在 $t=0$ 時的位移–距離圖（向右的位移為正）。P、Q、R、S 是介質中四個粒子的平衡位置。經過 $\dfrac{T}{4}$ 後（$T$ 為周期），哪一點會是密部的中心？',
    r'The figure shows the displacement–distance graph of a longitudinal wave travelling to the right at $t=0$ (displacement to the right is positive). P, Q, R and S are the equilibrium positions of four particles in the medium. After $\dfrac{T}{4}$ ($T$ is the period), which point will be the centre of a compression?',
    'R', ['P', 'Q', 'S'],
    r'$t=0$ 時，線圖向下穿過橫軸之處（Q）是密部的中心（左方粒子向右移、右方粒子向左移）。波形經 $\dfrac{T}{4}$ 向右移 $\dfrac{\lambda}{4}$，密部中心由 Q 移到 R。@1（Q）是現在的密部；@0（P）是向左移了 $\dfrac{\lambda}{4}$；@2（S）是現在的疏部。',
    r'At $t=0$ the compression centre is where the graph falls through the axis (Q): particles on its left have moved right and those on its right have moved left. In $\dfrac{T}{4}$ the waveform moves $\dfrac{\lambda}{4}$ to the right, so the compression centre moves from Q to R. @1 (Q) is the present compression; @0 (P) is a shift of $\dfrac{\lambda}{4}$ to the left; @2 (S) is the present rarefaction.',
    **figs(wg, 'x', 16, 3, ticks(4, 4, 0.4, tkf(1)), ytk(2, '1.0'), [(g, 'thick', 0, 16)],
           pts=[(2, 2, 'P', 'above'), (4, 0, 'Q', 'above right'), (6, -2, 'R', 'below'), (8, 0, 'S', 'below right')], arrow='right')))

# ---- L10 中：聲波判斷題
Q.append(mc(2, T,
    r'一列聲波在空氣中傳播。下列哪些敘述正確？\\(1) 氣壓最高之處，空氣粒子的速率最大。\\(2) 氣壓最高之處，空氣粒子正沿波的傳播方向移動。\\(3) 空氣粒子位移為零之處，氣壓必定最高。',
    r'A sound wave travels in air. Which of the following statements are correct?\\(1) Where the air pressure is highest, the air particles have the maximum speed.\\(2) Where the air pressure is highest, the air particles are moving in the direction of travel of the wave.\\(3) Where the displacement of the air particles is zero, the air pressure must be highest.',
    st('12'), [st('1'), st('13'), st('23')],
    r'氣壓最高之處是密部的中心，該處粒子在平衡位置，速率最大，(1) 正確。密部中心的粒子沿傳播方向移動，(2) 正確。位移為零之處可以是密部中心，也可以是疏部中心（氣壓最低），所以 (3) 錯。',
    r'The pressure is highest at a compression centre, where the particles are at equilibrium with maximum speed: (1) is correct. Particles at a compression centre move in the direction of travel: (2) is correct. Zero displacement occurs at both compression centres and rarefaction centres (lowest pressure), so (3) is wrong.'))

# ---- L11 易：密部的意思
Q.append(mc(1, T,
    r'縱波中的「密部」是指',
    r'A “compression” in a longitudinal wave refers to',
    ('介質粒子比平衡時靠得較近的區域', 'a region where the particles of the medium are closer together than at equilibrium'),
    [('介質粒子位移最大的區域', 'a region where the particles of the medium have maximum displacement'),
     ('介質粒子靜止不動的區域', 'a region where the particles of the medium are at rest'),
     ('介質粒子隨波一起前進的區域', 'a region where the particles of the medium move forward together with the wave')],
    r'密部是粒子比平衡時密集的區域（對聲波而言氣壓較高）。密部中心的粒子位移為零而且正在運動；粒子只在平衡位置附近來回振動，不會隨波前進。',
    r'A compression is a region where the particles are crowded together compared with equilibrium (higher pressure for sound). The particle at a compression centre has zero displacement and is moving; particles only vibrate about their equilibrium positions and do not travel with the wave.'))

# ---- L12 難：向左傳播，求某點首次成為疏部中心的時間
xc, xr, v, xp = 0.40, 0.65, 5.0, 0.30
lam = 2 * (xr - xc)
rare = [xr + k * lam for k in range(-3, 4)]
t = min((r - xp) / v for r in rare if r > xp)
Q.append(mc(3, T,
    r'一列縱波以 5.0 m s$^{-1}$ 沿一條直線<b>向左</b>傳播。在 $t=0$ 時，$x=0.40$ m 處是一個密部的中心，最接近它的疏部中心在 $x=0.65$ m 處。平衡位置在 $x=0.30$ m 的粒子最早在何時位於疏部的中心？'.replace('<b>', '').replace('</b>', ''),
    r'A longitudinal wave travels to the LEFT along a straight line at 5.0 m s$^{-1}$. At $t=0$, there is a compression centre at $x=0.40$ m and the nearest rarefaction centre is at $x=0.65$ m. At what time will the particle whose equilibrium position is at $x=0.30$ m first be at the centre of a rarefaction?',
    sf(t, 2) + ' s', ['0.030 s', '0.020 s', '0.050 s'],
    F(r'$\dfrac{\lambda}{2}=0.65-0.40=0.25$ m，$\lambda=0.50$ m，疏部中心在 0.15 m、0.65 m、1.15 m……。波向左傳播，須由 $x=0.30$ m 右方最近的疏部中心（0.65 m）移過來：$t=\dfrac{0.65-0.30}{5.0}=«t»$ s。@0：誤以為 0.15 m 的疏部向右移過來；@1：計算的是密部（0.40 m）到達的時間；@2：誤用 $\dfrac{\lambda}{2v}$。', t=sf(t, 2)),
    F(r'$\dfrac{\lambda}{2}=0.65-0.40=0.25$ m, so $\lambda=0.50$ m and the rarefaction centres are at 0.15 m, 0.65 m, 1.15 m, … The wave travels left, so the nearest rarefaction centre on the right of $x=0.30$ m (0.65 m) moves over: $t=\dfrac{0.65-0.30}{5.0}=«t»$ s. @0: the rarefaction at 0.15 m wrongly moved right; @1: this is the arrival time of the compression at 0.40 m; @2: $\dfrac{\lambda}{2v}$ wrongly used.', t=sf(t, 2))))
assert sf(t, 2) == '0.070'

# ---- L13 中：粒子圖找瞬時靜止的粒子
gi = lambda u: math.cos(2 * math.pi * u / 8)
assert is_comp(gi, 2) and not is_comp(gi, 6)
Q.append(mc(2, T,
    r'一列縱波向右傳播。下圖上排顯示介質中一些粒子的平衡位置，下排顯示它們在某一刻的位置。在該刻，哪一個粒子瞬時靜止？',
    r'A longitudinal wave travels to the right. In the figure, the upper row shows the equilibrium positions of some particles in the medium and the lower row shows their positions at a certain instant. Which particle is momentarily at rest at this instant?',
    'Q', ['P', 'R', 'S'],
    r'位移最大的粒子瞬時靜止。Q 向左移了最大距離（其他粒子的位移都較小）。@0（P）是密部中心、@2（S）是疏部中心，兩者都在平衡位置，速率最大；@1（R）的位移不是最大，仍在運動。',
    r'A particle with maximum displacement is momentarily at rest. Q has moved the largest distance (to the left). @0 (P) is a compression centre and @2 (S) is a rarefaction centre; both are at equilibrium with maximum speed. @1 (R) does not have maximum displacement and is still moving.',
    **figs(rows, 13, 0.8, lrow(ph=math.pi / 2), {2: 'P', 4: 'Q', 5: 'R', 6: 'S'}, arrow='right')))

# ---- L14 中：改以向左為正重畫（判斷）
Q.append(mc(2, T,
    r'一列縱波的位移–距離圖原本以向右的位移為正。若改以向左的位移為正重畫同一刻的線圖，下列哪些敘述正確？\\(1) 介質中密部中心的實際位置不變。\\(2) 在重畫的線圖中，密部中心位於線圖向上穿過橫軸之處。\\(3) 原本位移最大的粒子，在重畫後的線圖中仍然是位移大小最大的粒子。',
    r'The displacement–distance graph of a longitudinal wave was drawn with displacement to the right as positive. If the graph for the same instant is redrawn with displacement to the left as positive, which of the following statements are correct?\\(1) The actual positions of the compression centres in the medium are unchanged.\\(2) On the redrawn graph, the compression centres are where the graph rises through the horizontal axis.\\(3) The particles with the largest displacement on the original graph still have the largest magnitude of displacement on the redrawn graph.',
    st('123'), [st('1'), st('12'), st('13')],
    r'改變正方向只是把線圖上下倒轉，粒子的實際位置不變，所以 (1)、(3) 正確。以向右為正時，密部中心在線圖向下穿過橫軸之處；倒轉後變成向上穿過橫軸之處，(2) 正確。',
    r'Changing the positive direction only flips the graph upside down; the actual positions of the particles are unchanged, so (1) and (3) are correct. With right positive, compression centres are where the graph falls through the axis; after flipping they are where it rises through the axis, so (2) is correct.'))

# ---- L15 難：向左傳播的縱波，判斷三點
g = sinf(2, 8)
assert pvel(g, 4, -1) < 0 and pvel(g, 8, -1) > 0 and is_comp(g, 4)
Q.append(mc(3, T,
    r'下圖是一列向左傳播的縱波在某一刻的位移–距離圖（向右的位移為正）。P、Q、R 是三個粒子的平衡位置。下列哪些敘述正確？\\(1) 平衡位置在 Q 的粒子正向右移動。\\(2) 平衡位置在 P 的粒子瞬時靜止。\\(3) 平衡位置在 R 的粒子正向右移動。',
    r'The figure shows the displacement–distance graph of a longitudinal wave travelling to the left at a certain instant (displacement to the right is positive). P, Q and R are the equilibrium positions of three particles. Which of the following statements are correct?\\(1) The particle whose equilibrium position is at Q is moving to the right.\\(2) The particle whose equilibrium position is at P is momentarily at rest.\\(3) The particle whose equilibrium position is at R is moving to the right.',
    st('23'), [st('2'), st('12'), st('123')],
    r'波向左傳播，每點的「後一點」在右方。Q 右方的粒子位移為負，所以 Q 的粒子正向左移（Q 是密部中心，粒子沿傳播方向即向左移），(1) 錯。P 的位移最大，瞬時靜止，(2) 正確。R 右方的粒子位移為正，R 的粒子正向右移（R 是疏部中心），(3) 正確。',
    r'The wave travels left, so the point behind each point is on its right. The particle just right of Q has negative displacement, so the particle at Q moves left (Q is a compression centre; its particle moves along the direction of travel, i.e. left): (1) is wrong. P has maximum displacement and is momentarily at rest: (2) is correct. The particle just right of R has positive displacement, so the particle at R moves right (R is a rarefaction centre): (3) is correct.',
    **figs(wg, 'x', 16, 3, ticks(4, 4, 0.2, tkf(1)), ytk(2, '4.0'), [(g, 'thick', 0, 16)],
           pts=[(2, 2, 'P', 'above'), (4, 0, 'Q', 'above right'), (8, 0, 'R', 'below right')], arrow='left', yu='mm')))

# ---- L16 易：密部中心至相鄰疏部中心
Q.append(mc(1, T,
    r'一列縱波的波長為 $\lambda$。某一刻，一個密部的中心與相鄰疏部的中心相距多遠？',
    r'A longitudinal wave has wavelength $\lambda$. At a certain instant, how far apart are the centre of a compression and the centre of an adjacent rarefaction?',
    r'$\dfrac{\lambda}{2}$', [r'$\dfrac{\lambda}{4}$', r'$\lambda$', r'$2\lambda$'],
    r'相鄰兩個密部中心相距 $\lambda$，疏部中心位於兩者正中間，所以密部中心與相鄰疏部中心相距 $\dfrac{\lambda}{2}$。$\dfrac{\lambda}{4}$ 是密部中心至位移最大粒子的距離。',
    r'Adjacent compression centres are $\lambda$ apart and a rarefaction centre lies midway between them, so a compression centre and an adjacent rarefaction centre are $\dfrac{\lambda}{2}$ apart. $\dfrac{\lambda}{4}$ is the distance from a compression centre to a particle of maximum displacement.'))

# ---- L17 中：T/2 後的密部
g = sinf(2, 8, math.pi)
assert is_comp(g, 8) and not is_comp(g, 4)
assert is_comp(lambda u: g(u - 4), 4)
Q.append(mc(2, T,
    r'下圖是一列聲波在 $t=0$ 時的位移–距離圖（向右的位移為正）。P、Q、R、S 是四個空氣粒子的平衡位置。經過半個周期後，哪一點會是密部的中心？',
    r'The figure shows the displacement–distance graph of a sound wave at $t=0$ (displacement to the right is positive). P, Q, R and S are the equilibrium positions of four air particles. After half a period, which point will be the centre of a compression?',
    'Q', ['P', 'R', 'S'],
    r'$t=0$ 時，S 是密部中心（線圖向下穿過橫軸），Q 是疏部中心。經過半個周期，每個粒子的位移都變為相反，原來的疏部變為密部，所以 Q 成為密部的中心（不論波向哪方傳播）。@2（S）是現在的密部；@0（P）、@1（R）在半個周期後位移仍為最大。',
    r'At $t=0$, S is a compression centre (graph falling through the axis) and Q is a rarefaction centre. After half a period every displacement is reversed, so the rarefaction becomes a compression: Q becomes a compression centre (whichever way the wave travels). @2 (S) is the present compression; @0 (P) and @1 (R) still have maximum displacement after half a period.',
    **figs(wg, 'x', 16, 3, ticks(4, 4, 0.3, tkf(1)), ytk(2, '5'), [(g, 'thick', 0, 16)],
           pts=[(2, -2, 'P', 'below'), (4, 0, 'Q', 'below right'), (6, 2, 'R', 'above'), (8, 0, 'S', 'above right')], yu=r'$\mu$m')))

# ---------------- long SQ ----------------
# ---- LSQ1 易：粒子圖
lam, f = 0.40, 8.0
v = f * lam
labs = {i: 'abcdefghijklm'[i] for i in range(13)}
Q.append(sq(1, T,
    r'一列縱波沿一條長彈簧向右傳播，頻率為 8.0 Hz。圖中上排顯示彈簧上線圈 a 至 m 的平衡位置（相鄰兩個平衡位置相距 5.0 cm），下排顯示它們在某一刻的位置。',
    r'A longitudinal wave of frequency 8.0 Hz travels to the right along a long spring. In the figure, the upper row shows the equilibrium positions of coils a to m (adjacent equilibrium positions are 5.0 cm apart) and the lower row shows their positions at a certain instant.',
    [P(2, 2, r'寫出一個位於密部中心的線圈及一個位於疏部中心的線圈。', r'Name a coil at the centre of a compression and a coil at the centre of a rarefaction.',
       r'密部中心：e（或 m） \quad 1A\\ 疏部中心：a（或 i） \quad 1A', r'Compression centre: e (or m) \quad 1A\\ Rarefaction centre: a (or i) \quad 1A', '1A+1A'),
     P(1, 2, r'求波長。', r'Find the wavelength.', r'e 至 m 相距 $8\times5.0=40$ cm，$\lambda=0.40$ m \quad 1A', r'e to m is $8\times5.0=40$ cm, so $\lambda=0.40$ m \quad 1A', '1A'),
     P(2, 2, r'求波速。', r'Find the wave speed.',
       F(r'$v=f\lambda=8.0\times0.40$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), F(r'$v=f\lambda=8.0\times0.40$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), '1M+1A')],
    **figs(rows, 13, 0.8, lrow(), labs, arrow='right', dim=(0, 1, '5.0 cm'))))
assert sf(v, 2) == '3.2'

# ---- LSQ2 中：d–x 圖（向右為正），向右傳播
g = sinf(2, 12)
assert is_comp(g, 6) and is_comp(g, 18) and not is_comp(g, 12)
assert pvel(g, 12, +1) < 0
v = 3.6
f = v / 1.2
Q.append(sq(2, T,
    r'一列縱波以 3.6 m s$^{-1}$ 沿一條長彈簧向右傳播。圖中是該波在某一刻的位移–距離圖（向右的位移為正），橫軸表示線圈的平衡位置。',
    r'A longitudinal wave travels to the right along a long spring at 3.6 m s$^{-1}$. The figure shows the displacement–distance graph of the wave at a certain instant (displacement to the right is positive); the horizontal axis shows the equilibrium positions of the coils.',
    [P(2, 2, r'寫出圖中所有密部中心的位置。', r'Write down the positions of all the compression centres shown in the graph.',
       r'$x=0.6$ m \quad 1A\\ $x=1.8$ m \quad 1A', r'$x=0.6$ m \quad 1A\\ $x=1.8$ m \quad 1A', '1A+1A'),
     P(1, 2, r'平衡位置在 $x=0.3$ m 及 $x=0.6$ m 的兩個線圈中，哪一個此刻瞬時靜止？', r'Of the two coils whose equilibrium positions are at $x=0.3$ m and $x=0.6$ m, which one is momentarily at rest at this instant?',
       r'$x=0.3$ m 的線圈（位移最大） \quad 1A', r'The coil at $x=0.3$ m (maximum displacement) \quad 1A', '1A'),
     P(1, 2, r'平衡位置在 $x=1.2$ m 的線圈此刻正向哪個方向移動？', r'In which direction is the coil whose equilibrium position is at $x=1.2$ m moving at this instant?',
       r'向左（它是疏部中心，後一點在左方，位移為負） \quad 1A', r'To the left (it is a rarefaction centre; the point behind it, on the left, has negative displacement) \quad 1A', '1A'),
     P(2, 2, r'求這列波的頻率。', r'Find the frequency of the wave.',
       F(r'$\lambda=1.2$ m \quad 1M\\ $f=\dfrac{3.6}{1.2}=«f»$ Hz \quad 1A', f=sf(f, 2)), F(r'$\lambda=1.2$ m \quad 1M\\ $f=\dfrac{3.6}{1.2}=«f»$ Hz \quad 1A', f=sf(f, 2)), '1M+1A')],
    **figs(wg, 'x', 18, 3, ticks(3, 6, 0.3, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 18)], arrow='right')))

# ---- LSQ3 中：表列位移
xs = [0, 17, 34, 51, 68, 85, 102, 119, 136]
gx = lambda x: 4 * math.sin(2 * math.pi * x / 68)
assert is_comp(gx, 34) and is_comp(gx, 102) and not is_comp(gx, 68)
assert pvel(gx, 68, +1) < 0
cells = ['0' if abs(gx(x)) < 1e-9 else ('%d' % round(gx(x)) if gx(x) > 0 else '$-%d$' % round(-gx(x))) for x in xs]
tab = {L: table([({'zh': '平衡位置 / cm', 'en': 'equilibrium position / cm'}[L], [str(x) for x in xs]),
                 ({'zh': r'位移 / $\mu$m', 'en': r'displacement / $\mu$m'}[L], cells)], cw=1.05, hw=4.2 if L == 'en' else 2.8) for L in ('zh', 'en')}
f = 340 / 0.68
Q.append(sq(2, T,
    r'一列聲波在空氣中向右傳播，速率為 340 m s$^{-1}$。下表列出某一刻一些空氣粒子的平衡位置及其位移（向右的位移為正）。',
    r'A sound wave travels to the right in air at 340 m s$^{-1}$. The table shows the equilibrium positions of some air particles and their displacements at a certain instant (displacement to the right is positive).',
    [P(2, 3, r'寫出表中哪些平衡位置是密部的中心。解釋你的答案。', r'Which equilibrium positions in the table are compression centres? Explain your answer.',
       r'34 cm 和 102 cm \quad 1A\\ 它們左方的粒子向右移、右方的粒子向左移，粒子向它們靠攏 \quad 1',
       r'34 cm and 102 cm \quad 1A\\ The particles on their left have moved right and those on their right have moved left, i.e. towards them. \quad 1', '1A+1'),
     P(1, 2, r'求聲波的波長。', r'Find the wavelength of the sound wave.', r'$\lambda=102-34=68$ cm $=0.68$ m \quad 1A', r'$\lambda=102-34=68$ cm $=0.68$ m \quad 1A', '1A'),
     P(2, 2, r'求聲波的頻率。', r'Find the frequency of the sound wave.',
       F(r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.68}$ \quad 1M\\ $=«f»$ Hz \quad 1A', f=sf(f, 3)), F(r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.68}$ \quad 1M\\ $=«f»$ Hz \quad 1A', f=sf(f, 3)), '1M+1A'),
     P(1, 2, r'平衡位置在 68 cm 的粒子此刻正向哪個方向移動？', r'In which direction is the particle whose equilibrium position is at 68 cm moving at this instant?',
       r'向左（68 cm 是疏部中心，粒子逆傳播方向移動） \quad 1A', r'To the left (68 cm is a rarefaction centre; its particle moves opposite to the direction of travel) \quad 1A', '1A')],
    fig_zh=tab['zh'], fig_en=tab['en']))
assert sf(f, 3) == '500'

# ---- LSQ4 難：由 d–x 圖求實際位置，並解釋密部
g = sinf(2, 8)
assert is_comp(g, 4)
Q.append(sq(3, T,
    r'一列縱波沿一條長彈簧向右傳播，頻率為 2.0 Hz。圖中是該波在 $t=0$ 時的位移–距離圖（向右的位移為正）。B 和 D 是兩個線圈的平衡位置。',
    r'A longitudinal wave of frequency 2.0 Hz travels to the right along a long spring. The figure shows the displacement–distance graph of the wave at $t=0$ (displacement to the right is positive). B and D are the equilibrium positions of two coils.',
    [P(2, 2, r'求線圈 B 和線圈 D 在 $t=0$ 時的實際位置。', r'Find the actual positions of coil B and coil D at $t=0$.',
       r'B：$5+2=7$ cm \quad 1A\\ D：$15-2=13$ cm \quad 1A', r'B: $5+2=7$ cm \quad 1A\\ D: $15-2=13$ cm \quad 1A', '1A+1A'),
     P(2, 3, r'由此解釋為何 $x=10$ cm 附近是一個密部。', r'Hence explain why the region near $x=10$ cm is a compression.',
       r'平衡時 B、D 相距 10 cm，現在只相距 6 cm \quad 1\\ 兩旁的線圈都向 $x=10$ cm 靠攏，線圈較密 \quad 1',
       r'At equilibrium B and D are 10 cm apart, but now they are only 6 cm apart. \quad 1\\ The coils on both sides have moved towards $x=10$ cm, so the coils are crowded there. \quad 1', '1+1'),
     P(2, 3, r'在 $t=0.125$ s 時，這個密部的中心在哪裏？', r'Where is the centre of this compression at $t=0.125$ s?',
       r'$T=0.5$ s，0.125 s $=\dfrac{T}{4}$，密部向右移 $\dfrac{\lambda}{4}=5$ cm \quad 1M\\ 在 $x=15$ cm \quad 1A',
       r'$T=0.5$ s, so 0.125 s $=\dfrac{T}{4}$ and the compression moves $\dfrac{\lambda}{4}=5$ cm to the right \quad 1M\\ It is at $x=15$ cm \quad 1A', '1M+1A')],
    **figs(wg, 'x', 16, 3, ticks(2, 8, 5, tk), ytk(2, '2'), [(g, 'thick', 0, 16)],
           pts=[(2, 2, 'B', 'above'), (6, -2, 'D', 'below')], xu='cm', arrow='right')))
assert abs(g(2) - 2) < 1e-9 and abs(g(6) + 2) < 1e-9

# ---- LSQ5 易：彈簧示範（描述）
Q.append(sq(1, T,
    r'老師把一條長彈簧放在光滑的桌面上，一端固定，用手推拉另一端，在彈簧上產生縱波。',
    r'A teacher places a long spring on a smooth table with one end fixed. He pushes and pulls the other end to produce a longitudinal wave on the spring.',
    [P(2, 3, r'描述手應如何移動，才能在彈簧上產生連續的縱波。', r'Describe how the hand should move to produce a continuous longitudinal wave on the spring.',
       r'手沿彈簧的方向（前後）來回移動 \quad 1\\ 以固定的頻率不斷重複 \quad 1', r'Move the hand back and forth along the length of the spring \quad 1\\ repeatedly at a steady frequency. \quad 1', '1+1'),
     P(2, 3, r'在彈簧上某線圈綁上一條絲帶。描述波經過時絲帶的運動，並指出這顯示了波的甚麼性質。', r'A ribbon is tied to one coil of the spring. Describe the motion of the ribbon as the wave passes, and state what this shows about waves.',
       r'絲帶沿彈簧方向在原位置附近來回振動，不會隨波前進 \quad 1\\ 顯示波傳遞能量，但介質不會隨波移動 \quad 1',
       r'The ribbon vibrates back and forth along the spring about its original position and does not move along with the wave. \quad 1\\ This shows that a wave transfers energy but the medium does not travel with the wave. \quad 1', '1+1'),
     P(2, 3, r'若手前後移動得更快（頻率增大），相鄰兩個密部中心的距離會怎樣改變？解釋你的答案。', r'If the hand moves back and forth faster (higher frequency), how does the distance between adjacent compression centres change? Explain your answer.',
       r'距離減小 \quad 1\\ 波速由彈簧決定而不變，$\lambda=\dfrac{v}{f}$，$f$ 增大則 $\lambda$ 減小 \quad 1',
       r'It decreases. \quad 1\\ The wave speed is determined by the spring and is unchanged; $\lambda=\dfrac{v}{f}$, so a larger $f$ gives a smaller $\lambda$. \quad 1', '1+1')]))

# ---- LSQ6 中：揚聲器紙盆 d–t 圖
Tp = 2.5e-3
f = 1 / Tp
lam = 340 / f
Q.append(sq(2, T,
    r'揚聲器的紙盆前後振動，在空氣中產生向右傳播的聲波。圖中是紙盆中心的位移–時間圖（向右的位移為正）。聲音在空氣中的速率為 340 m s$^{-1}$。',
    r'The cone of a loudspeaker vibrates back and forth, producing a sound wave travelling to the right in air. The figure shows the displacement–time graph of the centre of the cone (displacement to the right is positive). The speed of sound in air is 340 m s$^{-1}$.',
    [P(1, 2, r'求聲波的頻率。', r'Find the frequency of the sound wave.', r'$T=2.5$ ms，$f=\dfrac{1}{2.5\times10^{-3}}=400$ Hz \quad 1A', r'$T=2.5$ ms, $f=\dfrac{1}{2.5\times10^{-3}}=400$ Hz \quad 1A', '1A'),
     P(2, 2, r'求聲波的波長。', r'Find the wavelength of the sound wave.',
       F(r'$\lambda=\dfrac{340}{400}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)), F(r'$\lambda=\dfrac{340}{400}$ \quad 1M\\ $=«l»$ m \quad 1A', l=sf(lam, 2)), '1M+1A'),
     P(1, 2, r'寫出一個在 0 至 5.0 ms 之間（不包括 0 及 5.0 ms）紙盆以最高速率向右移動的時刻。', r'Write down a time between 0 and 5.0 ms (excluding 0 and 5.0 ms) at which the cone moves to the right with maximum speed.',
       r'$t=2.5$ ms \quad 1A', r'$t=2.5$ ms \quad 1A', '1A'),
     P(2, 3, r'解釋紙盆的振動如何在空氣中形成密部和疏部。', r'Explain how the vibration of the cone forms compressions and rarefactions in the air.',
       r'紙盆向右移時推擠前方空氣，使空氣粒子靠攏，形成密部 \quad 1\\ 紙盆向左移時前方空氣粒子散開，形成疏部 \quad 1',
       r'When the cone moves right, it pushes the air in front, crowding the air particles together and forming a compression. \quad 1\\ When the cone moves left, the air particles in front spread out, forming a rarefaction. \quad 1', '1+1')],
    **figs(wg, 't', 20, 3, ticks(4, 5, 1.0, tkf(1)), ytk(2, '0.2'), [(sinf(2, 10), 'thick', 0, 20)], xu='ms', yu='mm')))
assert sf(lam, 2) == '0.85'

# ---- LSQ7 難：地震 P 波
v, f = 6.0, 2.0
lam = v / f
Q.append(sq(3, T,
    r'地震時產生的 P 波是縱波。一列 P 波以 6.0 km s$^{-1}$ 在地下岩層中直線傳播，頻率為 2.0 Hz。在 $t=0$ 時，一個密部的中心剛好經過地震站 X。地震站 Y 位於 X 前方（沿傳播方向）4.5 km 處。',
    r'The P-wave produced in an earthquake is a longitudinal wave. A P-wave travels in a straight line through rock at 6.0 km s$^{-1}$ with a frequency of 2.0 Hz. At $t=0$, a compression centre passes seismic station X. Station Y is 4.5 km ahead of X along the direction of travel.',
    [P(2, 2, r'求 P 波的波長。', r'Find the wavelength of the P-wave.',
       F(r'$\lambda=\dfrac{v}{f}=\dfrac{6.0}{2.0}$ \quad 1M\\ $=«l»$ km \quad 1A', l=sf(lam, 2)), F(r'$\lambda=\dfrac{v}{f}=\dfrac{6.0}{2.0}$ \quad 1M\\ $=«l»$ km \quad 1A', l=sf(lam, 2)), '1M+1A'),
     P(1, 2, r'在 $t=0$ 之後，X 最早在何時位於疏部的中心？', r'After $t=0$, when is X first at the centre of a rarefaction?',
       r'$\dfrac{T}{2}=\dfrac{1}{2\times2.0}=0.25$ s \quad 1A', r'$\dfrac{T}{2}=\dfrac{1}{2\times2.0}=0.25$ s \quad 1A', '1A'),
     P(2, 3, r'在 $t=0$ 時，Y 位於密部中心還是疏部中心？解釋你的答案。', r'At $t=0$, is Y at a compression centre or a rarefaction centre? Explain your answer.',
       r'XY $=\dfrac{4.5}{3.0}=1.5\lambda$ \quad 1\\ 與密部中心相距半個波長的奇數倍，所以 Y 位於疏部中心 \quad 1A',
       r'XY $=\dfrac{4.5}{3.0}=1.5\lambda$ \quad 1\\ It is an odd number of half-wavelengths from a compression centre, so Y is at a rarefaction centre. \quad 1A', '1+1A'),
     P(1, 2, r'在 $t=0$ 經過 X 的密部中心何時到達 Y？', r'When does the compression centre that passes X at $t=0$ reach Y?',
       r'$t=\dfrac{4.5}{6.0}=0.75$ s \quad 1A', r'$t=\dfrac{4.5}{6.0}=0.75$ s \quad 1A', '1A')]))
assert sf(lam, 2) == '3.0'

# ---- LSQ8 中：向左為正的位移–距離圖
g = sinf(2, 8)
sR = lambda u: -g(u)
assert is_comp(sR, 0) and is_comp(sR, 8) and is_comp(sR, 16) and not is_comp(sR, 4)
Q.append(sq(2, T,
    r'圖中是一列縱波在某一刻的位移–距離圖，圖中以向左的位移為正，橫軸表示介質粒子的平衡位置。一名學生說：「線圖向下穿過橫軸之處是密部的中心。」',
    r'The figure shows the displacement–distance graph of a longitudinal wave at a certain instant. Displacement to the left is taken as positive, and the horizontal axis shows the equilibrium positions of the particles. A student says, “The centres of compressions are where the graph falls through the horizontal axis.”',
    [P(2, 2, r'寫出圖中所有密部中心的位置。', r'Write down the positions of all the compression centres shown in the graph.',
       r'$x=0$、0.8 m 及 1.6 m（三個都要寫出） \quad 2A', r'$x=0$, 0.8 m and 1.6 m (all three needed) \quad 2A', '2A'),
     P(1, 2, r'平衡位置在 $x=0.2$ m 的粒子此刻的位移是多少？它是否瞬時靜止？', r'What is the displacement of the particle whose equilibrium position is at $x=0.2$ m? Is it momentarily at rest?',
       r'向左 2.0 mm，瞬時靜止 \quad 1A', r'2.0 mm to the left; it is momentarily at rest. \quad 1A', '1A'),
     P(2, 3, r'解釋該學生的說法為何不適用於這幅線圖。', r'Explain why the student’s statement does not apply to this graph.',
       r'該說法只適用於以向右為正的線圖 \quad 1\\ 本圖以向左為正，線圖上下倒轉；向下穿過橫軸之處（例如 0.4 m）兩旁粒子都離開該點，是疏部中心 \quad 1',
       r'The statement only applies to a graph with displacement to the right as positive. \quad 1\\ Here left is positive, so the graph is flipped; where it falls through the axis (e.g. 0.4 m) the particles on both sides move away, giving a rarefaction centre. \quad 1', '1+1')],
    **figs(wg, 'x', 16, 3, ticks(2, 8, 0.2, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 16)], yu='mm')))

# ---- LSQ9 難：兩圖合用（縱波）
lam, Tp = 0.80, 2.5e-3
v = lam / Tp
g = sinf(2, 8)
assert is_comp(g, 4) and pvel(g, 4, +1) > 0 and pvel(g, 4, -1) < 0
fig = two(lambda L, ox, oy: wg_body(L, 'x', 16, 3, ticks(2, 8, 0.2, tkf(1)), ytk(2, '3'), [(g, 'thick', 0, 16)], pts=[(4, 0, 'K', 'above right')],
                                    yu=r'$\mu$m', ox=ox, oy=oy, title=G1[L] + (r'（$t=0$）' if L == 'zh' else r' ($t=0$)')),
          lambda L, ox, oy: wg_body(L, 't', 20, 3, ticks(4, 5, 1.0, tkf(1)), ytk(2, '3'), [(sinf(2, 10), 'thick', 0, 20)],
                                    xu='ms', yu=r'$\mu$m', ox=ox, oy=oy, title=G2[L] + ('（K）' if L == 'zh' else ' (K)')))
Q.append(sq(3, T,
    r'一列聲波在某氣體中傳播。線圖 1 是該聲波在 $t=0$ 時的位移–距離圖，線圖 2 是平衡位置在 K 的氣體粒子由 $t=0$ 開始的位移–時間圖。兩圖都以向右的位移為正。',
    r'A sound wave travels in a gas. Graph 1 is the displacement–distance graph of the sound wave at $t=0$. Graph 2 is the displacement–time graph of the gas particle whose equilibrium position is at K, starting from $t=0$. Displacement to the right is positive in both graphs.',
    [P(2, 3, r'在 $t=0$ 時，K 位於密部中心還是疏部中心？解釋你的答案。', r'At $t=0$, is K at a compression centre or a rarefaction centre? Explain your answer.',
       r'密部中心 \quad 1A\\ K 左方的粒子位移為正（向右）、右方的粒子位移為負（向左），都向 K 靠攏 \quad 1',
       r'A compression centre \quad 1A\\ Particles on the left of K have positive (rightward) displacement and those on the right have negative (leftward) displacement; all move towards K. \quad 1', '1A+1'),
     P(2, 3, r'由線圖 2 寫出 K 的粒子在 $t=0$ 時的運動方向，並由此推斷聲波的傳播方向。', r'From Graph 2, state the direction of motion of the particle at K at $t=0$, and hence deduce the direction of travel of the sound wave.',
       r'粒子正向右移動 \quad 1\\ 密部中心的粒子沿傳播方向移動（或：後一點在左方），所以聲波向右傳播 \quad 1A',
       r'The particle is moving to the right. \quad 1\\ Particles at a compression centre move along the direction of travel (or: the point behind is on the left), so the wave travels to the right. \quad 1A', '1+1A'),
     P(2, 3, r'求聲波在該氣體中的速率。', r'Find the speed of sound in the gas.',
       F(r'$\lambda=0.80$ m，$T=2.5$ ms \quad 1M\\ $v=\dfrac{0.80}{2.5\times10^{-3}}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 3)),
       F(r'$\lambda=0.80$ m, $T=2.5$ ms \quad 1M\\ $v=\dfrac{0.80}{2.5\times10^{-3}}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 3)), '1M+1A')],
    **fig))
assert sf(v, 3) == '320'

# ---- LSQ10 易：聲波 d–x 圖找密部、疏部
g = sinf(2, 10)
assert is_comp(g, 5) and not is_comp(g, 10)
f = 340 / 1.0
Q.append(sq(1, T,
    r'一列聲波在空氣中傳播，速率為 340 m s$^{-1}$。圖中是該聲波在某一刻的位移–距離圖（向右的位移為正）。P、Q、R、S 是四個空氣粒子的平衡位置。',
    r'A sound wave travels in air at 340 m s$^{-1}$. The figure shows the displacement–distance graph of the sound wave at a certain instant (displacement to the right is positive). P, Q, R and S are the equilibrium positions of four air particles.',
    [P(1, 1, r'哪一點是密部的中心？', r'Which point is the centre of a compression?', r'Q \quad 1A', r'Q \quad 1A', '1A'),
     P(1, 1, r'哪一點的氣壓最低？', r'At which point is the air pressure lowest?', r'S（疏部中心） \quad 1A', r'S (rarefaction centre) \quad 1A', '1A'),
     P(1, 1, r'寫出聲波的波長。', r'Write down the wavelength of the sound wave.', r'1.0 m \quad 1A', r'1.0 m \quad 1A', '1A'),
     P(2, 2, r'求聲波的頻率。', r'Find the frequency of the sound wave.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{340}{1.0}$ \quad 1M\\ $=340$ Hz \quad 1A', r'$f=\dfrac{v}{\lambda}=\dfrac{340}{1.0}$ \quad 1M\\ $=340$ Hz \quad 1A', '1M+1A')],
    **figs(wg, 'x', 20, 3, ticks(5, 4, 0.5, tkf(1)), ytk(2, '6'), [(g, 'thick', 0, 20)],
           pts=[(2.5, 2, 'P', 'above'), (5, 0, 'Q', 'above right'), (7.5, -2, 'R', 'below'), (10, 0, 'S', 'below right')], yu=r'$\mu$m')))

# ---------------- long S ----------------
lam = 1.5 / 5
v = 1100 * lam
Q.append(s(1, T, 2, 3,
    r'某一刻，一列聲波中第 1 個密部的中心與第 6 個密部的中心相距 1.5 m。聲波的頻率是 1100 Hz。求聲速。',
    r'At a certain instant, the centre of the 1st compression and the centre of the 6th compression of a sound wave are 1.5 m apart. The frequency of the sound is 1100 Hz. Find the speed of sound.',
    F(r'$\lambda=\dfrac{1.5}{5}=0.30$ m \quad 1M\\ $v=1100\times0.30=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 3)),
    F(r'$\lambda=\dfrac{1.5}{5}=0.30$ m \quad 1M\\ $v=1100\times0.30=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 3))))
assert sf(v, 3) == '330'

lam = 2 * 0.17
f = 340 / lam
Q.append(s(1, T, 2, 3,
    r'一列聲波在空氣中以 340 m s$^{-1}$ 傳播。某一刻，一個密部的中心與相鄰疏部的中心相距 0.17 m。求聲波的頻率。',
    r'A sound wave travels in air at 340 m s$^{-1}$. At a certain instant, the centre of a compression and the centre of an adjacent rarefaction are 0.17 m apart. Find the frequency of the sound.',
    F(r'$\lambda=2\times0.17=0.34$ m \quad 1M\\ $f=\dfrac{340}{0.34}=«f»$ Hz \quad 1A', f=sf(f, 4)),
    F(r'$\lambda=2\times0.17=0.34$ m \quad 1M\\ $f=\dfrac{340}{0.34}=«f»$ Hz \quad 1A', f=sf(f, 4))))
assert sf(f, 4) == '1000'

t = 1 / 250 / 2
Q.append(s(2, T, 2, 3,
    r'一列頻率為 250 Hz 的聲波在空氣中傳播。在 $t=0$ 時，某空氣粒子位於密部的中心。在 $t=0$ 之後，該粒子最早在何時位於疏部的中心？',
    r'A sound wave of frequency 250 Hz travels in air. At $t=0$, an air particle is at the centre of a compression. After $t=0$, when is this particle first at the centre of a rarefaction?',
    r'$T=\dfrac{1}{250}=4.0\times10^{-3}$ s \quad 1M\\ 經過 $\dfrac{T}{2}$：$t=2.0\times10^{-3}$ s（2.0 ms） \quad 1A',
    r'$T=\dfrac{1}{250}=4.0\times10^{-3}$ s \quad 1M\\ After $\dfrac{T}{2}$: $t=2.0\times10^{-3}$ s (2.0 ms) \quad 1A'))
assert abs(t - 2e-3) < 1e-12

lam = (15 - 3) * 2.0
v = 5.0 * lam / 100
Q.append(s(2, T, 3, 4,
    r'一條長彈簧上的線圈在平衡時相距 2.0 cm，由一端開始順序編號為 1、2、3……。一列頻率為 5.0 Hz 的縱波沿彈簧傳播。某一刻，線圈 3 和線圈 15 位於兩個相鄰密部的中心。求波速。',
    r'The coils of a long spring are 2.0 cm apart at equilibrium and are numbered 1, 2, 3, … from one end. A longitudinal wave of frequency 5.0 Hz travels along the spring. At a certain instant, coils 3 and 15 are at the centres of two adjacent compressions. Find the wave speed.',
    F(r'$\lambda=(15-3)\times2.0=24$ cm \quad 1M\\ $=0.24$ m \quad 1M\\ $v=5.0\times0.24=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)),
    F(r'$\lambda=(15-3)\times2.0=24$ cm \quad 1M\\ $=0.24$ m \quad 1M\\ $v=5.0\times0.24=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2))))
assert sf(v, 2) == '1.2'

xc, lam, v, xp = 0.30, 0.60, 1.5, 1.05
rare = [xc + lam / 2 + k * lam for k in range(-3, 4)]
t = min((xp - r) / v for r in rare if r < xp)
Q.append(s(3, T, 3, 4,
    r'一列縱波以 1.5 m s$^{-1}$ 向右傳播，波長為 0.60 m。在 $t=0$ 時，$x=0.30$ m 處是一個密部的中心。平衡位置在 $x=1.05$ m 的粒子最早在何時位於疏部的中心？',
    r'A longitudinal wave of wavelength 0.60 m travels to the right at 1.5 m s$^{-1}$. At $t=0$, there is a compression centre at $x=0.30$ m. When is the particle whose equilibrium position is at $x=1.05$ m first at the centre of a rarefaction?',
    F(r'疏部中心在 0、0.60 m、1.20 m…… \quad 1M\\ 波向右傳播，須由左方最近的疏部中心（0.60 m）移過來：距離 $=0.45$ m \quad 1M\\ $t=\dfrac{0.45}{1.5}=«t»$ s \quad 1A', t=sf(t, 2)),
    F(r'Rarefaction centres are at 0, 0.60 m, 1.20 m, … \quad 1M\\ The wave travels right, so the nearest rarefaction centre on the left (0.60 m) moves over: distance $=0.45$ m \quad 1M\\ $t=\dfrac{0.45}{1.5}=«t»$ s \quad 1A', t=sf(t, 2))))
assert sf(t, 2) == '0.30'

v = 1.2 / 0.80
f = v / 0.30
Q.append(s(2, T, 2, 3,
    r'一列縱波沿一條長彈簧傳播。一個密部在 0.80 s 內移動了 1.2 m；某一刻相鄰兩個密部的中心相距 0.30 m。求這列波的頻率。',
    r'A longitudinal wave travels along a long spring. A compression moves 1.2 m in 0.80 s. At a certain instant, the centres of two adjacent compressions are 0.30 m apart. Find the frequency of the wave.',
    F(r'$v=\dfrac{1.2}{0.80}=1.5$ m s$^{-1}$ \quad 1M\\ $f=\dfrac{1.5}{0.30}=«f»$ Hz \quad 1A', f=sf(f, 2)),
    F(r'$v=\dfrac{1.2}{0.80}=1.5$ m s$^{-1}$ \quad 1M\\ $f=\dfrac{1.5}{0.30}=«f»$ Hz \quad 1A', f=sf(f, 2))))
assert sf(f, 2) == '5.0'

lam = 340 * 2.0e-3
Q.append(s(2, T, 2, 3,
    r'一個咪高峰放在聲波的傳播路徑上。相鄰兩個密部的中心先後經過咪高峰的時間相隔 2.0 ms。聲速為 340 m s$^{-1}$。求聲波的波長。',
    r'A microphone is placed in the path of a sound wave. Two adjacent compression centres pass the microphone 2.0 ms apart. The speed of sound is 340 m s$^{-1}$. Find the wavelength of the sound.',
    F(r'$T=2.0\times10^{-3}$ s \quad 1M\\ $\lambda=vT=340\times2.0\times10^{-3}=«l»$ m \quad 1A', l=sf(lam, 2)),
    F(r'$T=2.0\times10^{-3}$ s \quad 1M\\ $\lambda=vT=340\times2.0\times10^{-3}=«l»$ m \quad 1A', l=sf(lam, 2))))
assert sf(lam, 2) == '0.68'

# =====================================================================
# 課題 later：一段時間後的波形
# =====================================================================
T = 'later'


def snap(L, nx, xt, yt, g, shift, tlab, arrow=None, pts=(), ny=3):
    lab = {'zh': (r'實線：$t=0$', r'虛線：$t=%s$ s' % tlab), 'en': (r'solid line: $t=0$', r'dashed line: $t=%s$ s' % tlab)}[L]
    W = nx * 0.5
    return (PIC + wg_body(L, 'x', nx, ny, xt, yt, [(g, 'thick', 0, nx), (lambda u: g(u - shift), 'thick,dashed', 0, nx)], arrow=arrow, pts=pts)
            + r'\node[right,align=left,font=\footnotesize] at (%.2f,%.2f) {%s\\%s};' % (W + 0.4, ny * 0.5 + 0.1, lab[0], lab[1]) + END)


def tri(x0, x1, h):
    """三角形脈衝：x0 至 x1，中間高 h。"""
    xm = (x0 + x1) / 2
    return lambda u: 0 if u <= x0 or u >= x1 else (h * (u - x0) / (xm - x0) if u <= xm else h * (x1 - u) / (x1 - xm))


# ---- T1 易：半個周期內的粒子路程及波形移動
Q.append(mc(1, T,
    r'一列連續橫波的振幅為 3.0 cm，波長為 0.80 m。在半個周期內，波上一粒子行經的路程及波形移動的距離分別是多少？',
    r'A continuous transverse wave has an amplitude of 3.0 cm and a wavelength of 0.80 m. In half a period, what are the distance travelled by a particle on the wave and the distance moved by the waveform respectively?',
    ('6.0 cm，0.40 m', '6.0 cm, 0.40 m'), [('3.0 cm，0.40 m', '3.0 cm, 0.40 m'), ('6.0 cm，0.80 m', '6.0 cm, 0.80 m'), ('12 cm，0.40 m', '12 cm, 0.40 m')],
    r'半個周期內粒子行經 $2A=6.0$ cm（例如由波峰到波谷）；波形移動 $\dfrac{\lambda}{2}=0.40$ m。@0：粒子路程只計 $A$；@1：波形移動了一個周期的距離；@2：粒子路程是一個周期的 $4A$。',
    r'In half a period a particle travels $2A=6.0$ cm (e.g. from a crest to a trough), and the waveform moves $\dfrac{\lambda}{2}=0.40$ m. @0: particle distance taken as $A$; @1: waveform distance for a whole period; @2: $4A$ is the particle distance for a whole period.'))

# ---- T2 易：1.5T 後波峰上的粒子
Q.append(mc(1, T,
    r'一列連續橫波的周期為 $T$。在 $t=0$ 時，粒子 X 位於波峰。在 $t=1.5T$ 時，X 在哪裏？',
    r'A continuous transverse wave has period $T$. At $t=0$, particle X is at a crest. Where is X at $t=1.5T$?',
    ('波谷', 'at a trough'), [('波峰', 'at a crest'), ('平衡位置，正向上運動', 'at its equilibrium position, moving up'), ('平衡位置，正向下運動', 'at its equilibrium position, moving down')],
    r'經過一個周期 $T$，X 回到波峰；再經過 $0.5T$，X 由波峰到達波谷。',
    r'After one period $T$, X is back at a crest; in a further $0.5T$ it moves from the crest to a trough.'))

# ---- T3 易：波峰 C 的新位置
g = sinf(2, 16)
v, t = 0.50, 1.2
xC = 0.4 + v * t
Q.append(mc(1, T,
    r'一列橫波以 0.50 m s$^{-1}$ 沿一條長繩向右傳播。下圖是該繩在 $t=0$ 時的位移–距離圖，C 是一個波峰。在 $t=1.2$ s 時，波峰 C 在哪裏？',
    r'A transverse wave travels to the right along a long rope at 0.50 m s$^{-1}$. The figure shows the displacement–distance graph of the rope at $t=0$; C is a crest. Where is crest C at $t=1.2$ s?',
    r'$x=%s$ m' % sf(xC, 2), [r'$x=0.60$ m', r'$x=-0.20$ m', r'$x=1.6$ m'],
    F(r'波峰移動 $vt=0.50\times1.2=0.60$ m（向右），所以 C 由 0.40 m 移到 $«x»$ m。@0：只計算了移動距離，漏了起點；@1：向左移；@2：誤把 0.40 和 1.2 相加。', x=sf(xC, 2)),
    F(r'The crest moves $vt=0.50\times1.2=0.60$ m to the right, so C moves from 0.40 m to $«x»$ m. @0: only the distance moved, the starting position omitted; @1: moved to the left; @2: 0.40 and 1.2 wrongly added.', x=sf(xC, 2)),
    **figs(wg, 'x', 24, 3, ticks(4, 6, 0.4, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 24)], pts=[(4, 2, 'C', 'above')], arrow='right')))
assert sf(xC, 2) == '1.0'

# ---- T4 中：向左傳播的兩個波形
lam, dt = 1.2, 0.30
v = 0.75 * lam / dt
g = sinf(2, 8)
# 虛線 = 實線向右移 λ/4 = 向左移 3λ/4
assert all(abs(g(u - 2) - g(u + 6)) < 1e-9 for u in range(16))
Q.append(mc(2, T,
    r'一列橫波沿一條長繩<b>向左</b>傳播。下圖顯示該繩在 $t=0$（實線）及 $t=0.30$ s（虛線）時的位移–距離圖。已知 0.30 s 少於一個周期。這列波的波速是多少？'.replace('<b>', '').replace('</b>', ''),
    r'A transverse wave travels to the LEFT along a long rope. The figure shows the displacement–distance graphs of the rope at $t=0$ (solid line) and $t=0.30$ s (dashed line). It is known that 0.30 s is less than one period. What is the speed of the wave?',
    sf(v, 2) + ' ' + MS, [sf(0.25 * lam / dt, 2) + ' ' + MS, sf(lam / dt, 2) + ' ' + MS, sf(0.5 * lam / dt, 2) + ' ' + MS],
    F(r'虛線看似是實線向右移了 $\dfrac{\lambda}{4}=0.30$ m，但波向左傳播，所以波形實際向左移了 $\dfrac{3\lambda}{4}=0.90$ m。$v=\dfrac{0.90}{0.30}=«v»$ m s$^{-1}$。@0：忽略了傳播方向，用 0.30 m 計算；@1：用一個波長計算；@2：用半個波長計算。', v=sf(v, 2)),
    F(r'The dashed line looks like the solid line shifted $\dfrac{\lambda}{4}=0.30$ m to the right, but the wave travels left, so the waveform actually moved $\dfrac{3\lambda}{4}=0.90$ m to the left. $v=\dfrac{0.90}{0.30}=«v»$ m s$^{-1}$. @0: direction ignored, 0.30 m used; @1: one wavelength used; @2: half a wavelength used.', v=sf(v, 2)),
    **figs(snap, 16, ticks(4, 4, 0.6, tkf(1)), ytk(2, '2.0'), g, 2, '0.30', arrow='left')))
assert sf(v, 2) == '3.0'

# ---- T5 中：方向不明的兩個波形（判斷）
lam, dt = 0.8, 0.2
vR, vL = 0.25 * lam / dt, 0.75 * lam / dt
Q.append(mc(2, T,
    r'下圖顯示一列橫波在 $t=0$（實線）及 $t=0.2$ s（虛線）時的位移–距離圖。已知 0.2 s 少於一個周期，但不知道波向哪個方向傳播。下列哪些敘述正確？\\(1) 波速可以是 1.0 m s$^{-1}$。\\(2) 波速可以是 3.0 m s$^{-1}$。\\(3) 周期必定是 0.8 s。',
    r'The figure shows the displacement–distance graphs of a transverse wave at $t=0$ (solid line) and $t=0.2$ s (dashed line). It is known that 0.2 s is less than one period, but the direction of travel is unknown. Which of the following statements are correct?\\(1) The wave speed can be 1.0 m s$^{-1}$.\\(2) The wave speed can be 3.0 m s$^{-1}$.\\(3) The period must be 0.8 s.',
    st('12'), [st('1'), st('2'), st('123')],
    r'$\lambda=0.8$ m。若波向右，波形移了 $\dfrac{\lambda}{4}=0.2$ m，$v=1.0$ m s$^{-1}$，$T=0.8$ s；若波向左，波形移了 $\dfrac{3\lambda}{4}=0.6$ m，$v=3.0$ m s$^{-1}$，$T=\dfrac{0.8}{3.0}\approx0.27$ s。所以 (1)、(2) 正確，(3) 錯。',
    r'$\lambda=0.8$ m. If the wave travels right, the waveform moved $\dfrac{\lambda}{4}=0.2$ m: $v=1.0$ m s$^{-1}$, $T=0.8$ s. If it travels left, the waveform moved $\dfrac{3\lambda}{4}=0.6$ m: $v=3.0$ m s$^{-1}$, $T=\dfrac{0.8}{3.0}\approx0.27$ s. So (1) and (2) are correct and (3) is wrong.',
    **figs(snap, 16, ticks(2, 8, 0.2, tkf(1)), ytk(2, '2.0'), sinf(2, 8), 2, '0.2')))
assert sf(vR, 2) == '1.0' and sf(vL, 2) == '3.0'

# ---- T6 中：一段時間後 X 的狀態
g = sinf(2, 8)  # 格 = 0.05 m，λ = 0.40 m
shift = 2.0 * 0.15 / 0.05  # 6 格
yX = g(6 - shift)
assert abs(yX) < 1e-9 and pvel(lambda u: g(u - shift), 6, +1) < 0
Q.append(mc(2, T,
    r'一列橫波以 2.0 m s$^{-1}$ 沿一條長繩向右傳播。下圖是該繩在 $t=0$ 時的位移–距離圖，X 是繩上 $x=0.30$ m 處的一點。在 $t=0.15$ s 時，X 的狀態如何？',
    r'A transverse wave travels to the right along a long rope at 2.0 m s$^{-1}$. The figure shows the displacement–distance graph of the rope at $t=0$; X is a point on the rope at $x=0.30$ m. What is the state of X at $t=0.15$ s?',
    ('在平衡位置，正向下運動', 'at its equilibrium position, moving down'),
    [('在平衡位置，正向上運動', 'at its equilibrium position, moving up'), ('在波谷', 'at a trough'), ('在波峰', 'at a crest')],
    r'0.15 s 內波形向右移 $2.0\times0.15=0.30$ m $=\dfrac{3\lambda}{4}$。$t=0.15$ s 時 X 的狀態與 $t=0$ 時 $x=0$ 處的點相同：在平衡位置；把波形右移後，X 的後一點在下方，所以 X 正向下運動。@0：方向判斷錯誤；@1：這是 X 在 $t=0$ 的狀態；@2：誤把波形向左移。',
    r'In 0.15 s the waveform moves $2.0\times0.15=0.30$ m $=\dfrac{3\lambda}{4}$ to the right. At $t=0.15$ s, X has the same state as the point at $x=0$ at $t=0$: at equilibrium. After shifting the waveform right, the point behind X is below it, so X is moving down. @0: wrong direction; @1: this is the state of X at $t=0$; @2: the waveform wrongly shifted left.',
    **figs(wg, 'x', 16, 3, ticks(2, 8, 0.1, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 16)], pts=[(6, -2, 'X', 'below')], arrow='right')))

# ---- T7 難：三角形脈衝
pulse = tri(2, 6, 2)   # 格 = 0.25 m：0.5 m 至 1.5 m，峰高 2 格 = 4 cm
v, t = 2.0, 0.85
sh = v * t / 0.25
yP = pulse(12 - sh) * 2          # cm
yP2 = pulse(12 - sh - 0.01) * 2  # 稍後
assert sf(yP, 2) == '1.6' and yP2 > yP
Q.append(mc(3, T,
    r'一個脈衝以 2.0 m s$^{-1}$ 沿一條長繩向右移動。下圖是該繩在 $t=0$ 時的形狀，P 是繩上 $x=3.0$ m 處的一點。在 $t=0.85$ s 時，P 的位移及運動方向是甚麼？',
    r'A pulse travels to the right along a long rope at 2.0 m s$^{-1}$. The figure shows the shape of the rope at $t=0$; P is a point on the rope at $x=3.0$ m. What are the displacement and the direction of motion of P at $t=0.85$ s?',
    ('1.6 cm，向上', '1.6 cm, upwards'), [('1.6 cm，向下', '1.6 cm, downwards'), ('2.4 cm，向上', '2.4 cm, upwards'), ('2.4 cm，向下', '2.4 cm, downwards')],
    r'0.85 s 內脈衝向右移 $2.0\times0.85=1.7$ m，峰頂由 1.0 m 移到 2.7 m，脈衝佔 2.2 m 至 3.2 m。P 在峰頂前方 0.3 m，位於脈衝前沿：位移 $=4\times\dfrac{3.2-3.0}{0.5}=1.6$ cm。脈衝前沿正在經過 P，P 的位移增大，所以 P 向上運動。@0：方向錯誤；@1、@2：把 P 當作在峰頂後方 0.2 m。',
    r'In 0.85 s the pulse moves $2.0\times0.85=1.7$ m to the right: the peak moves from 1.0 m to 2.7 m and the pulse occupies 2.2 m to 3.2 m. P is 0.3 m ahead of the peak, on the leading edge: displacement $=4\times\dfrac{3.2-3.0}{0.5}=1.6$ cm. The leading edge is passing P, so its displacement is increasing: P moves up. @0: wrong direction; @1, @2: P wrongly taken as 0.2 m behind the peak.',
    **figs(wg, 'x', 16, 3, ticks(4, 4, 1.0, tkf(1)), ytk(2, '4'), [(pulse, 'thick', 0, 16, False, [0, 2, 4, 6, 16])], pts=[(12, 0, 'P', 'above')], arrow='right')))

# ---- T8 中：波前
v, t, Tp = 1.5, 2.0, 0.5
front = v * t
lam = v * Tp
nw = front / lam
Q.append(mc(2, T,
    r'在 $t=0$ 時，一條長繩的一端 O 開始以周期 0.5 s 上下振動，O 首先<b>向下</b>運動，產生一列以 1.5 m s$^{-1}$ 向右傳播的橫波。在 $t=2.0$ s 時，剛被波到達（波前）的那一點正向哪個方向運動？O 與該點之間有多少個波長？'.replace('<b>', '').replace('</b>', ''),
    r'At $t=0$, end O of a long rope starts to oscillate up and down with period 0.5 s. O first moves DOWN, producing a transverse wave travelling to the right at 1.5 m s$^{-1}$. At $t=2.0$ s, in which direction is the point just reached by the wave (the wavefront) moving? How many wavelengths are there between O and this point?',
    ('向下，4 個', 'downwards, 4'), [('向上，4 個', 'upwards, 4'), ('向下，8 個', 'downwards, 8'), ('向上，2 個', 'upwards, 2')],
    r'繩上每一點開始振動時都重複波源最初的運動，所以波前的點向下運動。波前位置 $=1.5\times2.0=3.0$ m，$\lambda=1.5\times0.5=0.75$ m，$\dfrac{3.0}{0.75}=4$ 個波長（即 2.0 s 內波源振動了 4 次）。',
    r'Every point starts to oscillate by repeating the first motion of the source, so the point at the wavefront moves down. Wavefront position $=1.5\times2.0=3.0$ m, $\lambda=1.5\times0.5=0.75$ m, so there are $\dfrac{3.0}{0.75}=4$ wavelengths (the source has made 4 oscillations in 2.0 s).'))
assert abs(nw - 4) < 1e-9

# ---- T9 易：哪些時間後波形上下倒轉
Q.append(mc(1, T,
    r'一列連續橫波的周期為 $T$。經過下列哪些時間後，波形會變成與原本波形上下倒轉？\\(1) $\dfrac{T}{2}$\\(2) $T$\\(3) $\dfrac{3T}{2}$',
    r'A continuous transverse wave has period $T$. After which of the following time intervals will the waveform become the original waveform turned upside down?\\(1) $\dfrac{T}{2}$\\(2) $T$\\(3) $\dfrac{3T}{2}$',
    st('13'), [st('1'), st('3'), st('123')],
    r'經過 $\dfrac{T}{2}$ 的奇數倍，波形移動 $\dfrac{\lambda}{2}$ 的奇數倍，波峰變波谷，波形上下倒轉。經過 $T$，波形移動一個波長，與原本波形完全相同，所以 (2) 錯。',
    r'After an odd multiple of $\dfrac{T}{2}$, the waveform moves an odd multiple of $\dfrac{\lambda}{2}$: crests become troughs and the waveform is turned upside down. After $T$ the waveform moves one wavelength and is identical to the original, so (2) is wrong.'))

# ---- T10 中：Y 首次到達波峰的時間（向左傳播）
g = sinf(2, 8)  # 格 0.15 m，λ = 1.2 m，波峰在 0.3 m、1.5 m
v, xY, lamT = 0.30, 1.05, 1.2
crests = [0.3 + k * lamT for k in range(-2, 3)]
t = min((c - xY) / v for c in crests if c > xY)
assert abs(g(2) - 2) < 1e-9 and abs(g(10) - 2) < 1e-9 and abs(xY / 0.15 - 7) < 1e-9
Q.append(mc(2, T,
    r'一列橫波以 0.30 m s$^{-1}$ 沿一條長繩向左傳播。下圖是該繩在 $t=0$ 時的位移–距離圖，Y 是繩上 $x=1.05$ m 處的一點。Y 最早在何時到達波峰？',
    r'A transverse wave travels to the left along a long rope at 0.30 m s$^{-1}$. The figure shows the displacement–distance graph of the rope at $t=0$; Y is a point on the rope at $x=1.05$ m. When does Y first reach a crest?',
    sf(t, 2) + ' s', [sf((xY - 0.3) / v, 2) + ' s', sf(lamT / v, 2) + ' s', sf(xY / v, 2) + ' s'],
    F(r'波向左傳播，Y 右方最近的波峰在 $x=1.5$ m。該波峰要移動 $1.5-1.05=0.45$ m，$t=\dfrac{0.45}{0.30}=«t»$ s。@0：用了 Y 左方的波峰（0.3 m），方向錯誤；@1：這是周期；@2：用了 Y 到原點的距離。', t=sf(t, 2)),
    F(r'The wave travels left, so the nearest crest on the right of Y is at $x=1.5$ m. It must move $1.5-1.05=0.45$ m: $t=\dfrac{0.45}{0.30}=«t»$ s. @0: the crest on the left of Y (0.3 m) used, wrong direction; @1: this is the period; @2: the distance from Y to the origin used.', t=sf(t, 2)),
    **figs(wg, 'x', 16, 3, ticks(2, 8, 0.3, tkf(1)), ytk(2, '2.0'), [(g, 'thick', 0, 16)], pts=[(7, g(7), 'Y', 'below right')], arrow='left')))
assert sf(t, 2) == '1.5' and sf((xY - 0.3) / v, 2) == '2.5' and sf(lamT / v, 2) == '4.0' and sf(xY / v, 2) == '3.5'

# ---- T11 難：時間可大於周期（判斷）
dt = 0.5
ok = lambda Tp: abs((dt / Tp - 0.25) - round(dt / Tp - 0.25)) < 1e-9
assert ok(2.0) and ok(0.4) and not ok(0.25)
Q.append(mc(3, T,
    r'一列橫波向右傳播。在 $t=0.5$ s 時的波形看起來與 $t=0$ 時的波形向右移了 $\dfrac{\lambda}{4}$ 相同（$\lambda$ 為波長），但 0.5 s 可能多於一個周期。這列波的周期可以是下列哪些？\\(1) 2.0 s\\(2) 0.25 s\\(3) 0.40 s',
    r'A transverse wave travels to the right. The waveform at $t=0.5$ s looks the same as the waveform at $t=0$ shifted $\dfrac{\lambda}{4}$ to the right ($\lambda$ is the wavelength), but 0.5 s may be longer than one period. Which of the following can be the period of the wave?\\(1) 2.0 s\\(2) 0.25 s\\(3) 0.40 s',
    st('13'), [st('1'), st('3'), st('123')],
    r'波形實際移動了 $(n+\dfrac{1}{4})\lambda$（$n=0,1,2,\ldots$），所以 $0.5=(n+\dfrac{1}{4})T$。$n=0$：$T=2.0$ s；$n=1$：$T=0.40$ s；$n=2$：$T\approx0.22$ s。0.25 s 對應 $\dfrac{0.5}{0.25}=2$ 個周期，波形會完全相同，所以 (2) 錯。',
    r'The waveform actually moved $(n+\dfrac{1}{4})\lambda$ ($n=0,1,2,\ldots$), so $0.5=(n+\dfrac{1}{4})T$. $n=0$: $T=2.0$ s; $n=1$: $T=0.40$ s; $n=2$: $T\approx0.22$ s. 0.25 s gives $\dfrac{0.5}{0.25}=2$ whole periods, so the waveform would be identical: (2) is wrong.'))

# ---- T12 易：T/4 後波峰位置
Q.append(mc(1, T,
    r'一列橫波向右傳播，波長為 0.80 m。在 $t=0$ 時，有一個波峰在 $x=0.30$ m 處。經過四分之一個周期後，這個波峰在哪裏？',
    r'A transverse wave of wavelength 0.80 m travels to the right. At $t=0$ there is a crest at $x=0.30$ m. Where is this crest after a quarter of a period?',
    r'$x=0.50$ m', [r'$x=0.10$ m', r'$x=0.70$ m', r'$x=1.10$ m'],
    r'四分之一個周期內波形向右移 $\dfrac{\lambda}{4}=0.20$ m，波峰由 0.30 m 移到 0.50 m。@0：向左移；@1：移了 $\dfrac{\lambda}{2}$；@2：移了一個波長。',
    r'In a quarter of a period the waveform moves $\dfrac{\lambda}{4}=0.20$ m to the right, so the crest moves from 0.30 m to 0.50 m. @0: moved left; @1: moved $\dfrac{\lambda}{2}$; @2: moved one wavelength.'))

# ---- T13 難：由兩個波形求周期，再求粒子路程
lam, dt, A = 1.0, 0.10, 5.0
Tp = 4 * dt
path = 1.0 / Tp * 4 * A
v = lam / Tp
Q.append(mc(3, T,
    r'一列橫波向右傳播。下圖顯示它在 $t=0$（實線）及 $t=0.10$ s（虛線）時的位移–距離圖。已知 0.10 s 少於一個周期。在 1.0 s 內，波上一粒子行經的總路程是多少？',
    r'A transverse wave travels to the right. The figure shows its displacement–distance graphs at $t=0$ (solid line) and $t=0.10$ s (dashed line). It is known that 0.10 s is less than one period. What is the total distance travelled by a particle on the wave in 1.0 s?',
    sf(path, 2) + ' cm', [sf(path / 2, 2) + ' cm', sf(v * 1.0, 2) + ' m', sf(path / 4, 3) + ' cm'],
    F(r'波向右，波形移了 $\dfrac{\lambda}{4}$，所以 $0.10$ s $=\dfrac{T}{4}$，$T=0.40$ s。1.0 s $=2.5T$，每個周期行經 $4A=20$ cm，總路程 $=2.5\times20=«p»$ cm。@0：每個周期只計 $2A$；@1：這是波形在 1.0 s 內移動的距離；@2：每個周期只計 $A$。', p=sf(path, 2)),
    F(r'The wave travels right and the waveform moved $\dfrac{\lambda}{4}$, so 0.10 s $=\dfrac{T}{4}$ and $T=0.40$ s. 1.0 s $=2.5T$; each period covers $4A=20$ cm, so the total distance $=2.5\times20=«p»$ cm. @0: only $2A$ per period; @1: this is the distance moved by the waveform in 1.0 s; @2: only $A$ per period.', p=sf(path, 2)),
    **figs(snap, 16, ticks(4, 4, 0.5, tkf(1)), ytk(2, '5'), sinf(2, 8), 2, '0.10', arrow='right')))
assert sf(path, 2) == '50' and sf(v, 2) == '2.5'

# ---- T14 中：哪一點在 t = 0.30 s 時位於波峰
g = sinf(2, 8)  # 格 0.075 m，λ = 0.60 m
sh = 1.5 * 0.30 / 0.075
labs = {'P': 2, 'Q': 4, 'R': 6, 'S': 8}
crest = [k for k, u in labs.items() if abs(g(u - sh) - 2) < 1e-9]
assert crest == ['S']
Q.append(mc(2, T,
    r'一列橫波以 1.5 m s$^{-1}$ 沿一條長繩向右傳播。下圖是該繩在 $t=0$ 時的位移–距離圖，P、Q、R、S 是繩上四點。在 $t=0.30$ s 時，哪一點位於波峰？',
    r'A transverse wave travels to the right along a long rope at 1.5 m s$^{-1}$. The figure shows the displacement–distance graph of the rope at $t=0$; P, Q, R and S are four points on the rope. Which point is at a crest at $t=0.30$ s?',
    'S', ['P', 'Q', 'R'],
    r'0.30 s 內波形向右移 $1.5\times0.30=0.45$ m $=\dfrac{3\lambda}{4}$。原本在 P（0.15 m）的波峰移到 0.60 m，即 S。@0（P）：以為波形不變或移了整數個波長；@1（Q）：只移了 $\dfrac{\lambda}{4}$；@2（R）：在 $t=0.30$ s 時 R 在平衡位置。',
    r'In 0.30 s the waveform moves $1.5\times0.30=0.45$ m $=\dfrac{3\lambda}{4}$ to the right. The crest at P (0.15 m) moves to 0.60 m, i.e. S. @0 (P): waveform assumed unchanged or moved a whole number of wavelengths; @1 (Q): moved only $\dfrac{\lambda}{4}$; @2 (R): R is at equilibrium at $t=0.30$ s.',
    **figs(wg, 'x', 16, 3, ticks(2, 8, 0.15, tkf(2)), ytk(2, '3.0'), [(g, 'thick', 0, 16)],
           pts=[(2, 2, 'P', 'above'), (4, 0, 'Q', 'above right'), (6, -2, 'R', 'below'), (8, 0, 'S', 'below right')], arrow='right')))

# ---- T15 中：由波形移動距離及粒子路程求 λ
d, path, A, t = 5.0, 60.0, 3.0, 2.5
n = path / (4 * A)
Tp = t / n
v = d / t
lam = v * Tp
Q.append(mc(2, T,
    r'一列連續橫波的振幅為 3.0 cm。在 2.5 s 內，波形移動了 5.0 m，而波上一粒子行經的總路程是 60 cm。這列波的波長是多少？',
    r'A continuous transverse wave has an amplitude of 3.0 cm. In 2.5 s the waveform moves 5.0 m, while a particle on the wave travels a total distance of 60 cm. What is the wavelength of the wave?',
    sf(lam, 2) + ' m', [sf(v * t / (path / (2 * A)), 2) + ' m', sf(v * t / (path / A), 2) + ' m', '0.60 m'],
    F(r'振動次數 $=\dfrac{60}{4\times3.0}=5$，$T=\dfrac{2.5}{5}=0.50$ s。$v=\dfrac{5.0}{2.5}=2.0$ m s$^{-1}$，$\lambda=vT=«l»$ m。（或：5 個周期內波形移 5 個波長，$\lambda=\dfrac{5.0}{5}$。）@0：每次振動只計 $2A$；@1：每次振動只計 $A$；@2：把粒子路程 60 cm 當作波長。', l=sf(lam, 2)),
    F(r'Number of oscillations $=\dfrac{60}{4\times3.0}=5$, so $T=\dfrac{2.5}{5}=0.50$ s. $v=\dfrac{5.0}{2.5}=2.0$ m s$^{-1}$, $\lambda=vT=«l»$ m. (Or: in 5 periods the waveform moves 5 wavelengths, $\lambda=\dfrac{5.0}{5}$.) @0: only $2A$ per oscillation; @1: only $A$ per oscillation; @2: the particle distance 60 cm taken as the wavelength.', l=sf(lam, 2))))
assert sf(lam, 2) == '1.0'

# ---- T16 中：由粒子狀態的時間求周期，再求波長
t, v = 0.45, 2.0
Tp = t / 0.75
lam = v * Tp
Q.append(mc(2, T,
    r'一列橫波以 2.0 m s$^{-1}$ 沿一條長繩傳播。在 $t=0$ 時，繩上一點 P 位於波峰。P 在 $t=0.45$ s 時<b>首次</b>回到平衡位置並正向上運動。這列波的波長是多少？'.replace('<b>', '').replace('</b>', ''),
    r'A transverse wave travels along a long rope at 2.0 m s$^{-1}$. At $t=0$, a point P on the rope is at a crest. At $t=0.45$ s, P is at its equilibrium position moving up for the FIRST time. What is the wavelength of the wave?',
    sf(lam, 2) + ' m', [sf(v * t * 4, 2) + ' m', sf(v * t * 2, 2) + ' m', sf(v * t, 2) + ' m'],
    F(r'P 由波峰向下：$\dfrac{T}{4}$ 到平衡位置（向下），$\dfrac{T}{2}$ 到波谷，$\dfrac{3T}{4}$ 回到平衡位置並向上。$\dfrac{3T}{4}=0.45$ s，$T=0.60$ s，$\lambda=vT=2.0\times0.60=«l»$ m。@0：以為 0.45 s $=\dfrac{T}{4}$；@1：以為 0.45 s $=\dfrac{T}{2}$；@2：以為 0.45 s $=T$。', l=sf(lam, 2)),
    F(r'From a crest P moves down: after $\dfrac{T}{4}$ it is at equilibrium (moving down), after $\dfrac{T}{2}$ at a trough, after $\dfrac{3T}{4}$ back at equilibrium moving up. $\dfrac{3T}{4}=0.45$ s, $T=0.60$ s, $\lambda=vT=2.0\times0.60=«l»$ m. @0: 0.45 s taken as $\dfrac{T}{4}$; @1: 0.45 s taken as $\dfrac{T}{2}$; @2: 0.45 s taken as $T$.', l=sf(lam, 2))))
assert sf(lam, 2) == '1.2'

# ---------------- later SQ ----------------
# ---- TS1 易
lam, v = 0.80, 0.40
Tp = lam / v
g = sinf(3, 8, math.pi / 2)  # 波峰在 x=0、0.8
Q.append(sq(1, T,
    r'一列水波以 0.40 m s$^{-1}$ 向右傳播。圖中是水波在 $t=0$ 時沿傳播方向的位移–距離圖，P 是水面上位於波峰的一點。',
    r'A water wave travels to the right at 0.40 m s$^{-1}$. The figure shows the displacement–distance graph of the water wave along the direction of travel at $t=0$; P is a point on the water surface at a crest.',
    [P(2, 2, r'寫出水波的波長和振幅。', r'Write down the wavelength and the amplitude of the water wave.',
       r'波長 = 0.80 m \quad 1A\\ 振幅 = 3 cm \quad 1A', r'Wavelength = 0.80 m \quad 1A\\ Amplitude = 3 cm \quad 1A', '1A+1A'),
     P(2, 2, r'求水波的周期。', r'Find the period of the water wave.',
       F(r'$T=\dfrac{\lambda}{v}=\dfrac{0.80}{0.40}$ \quad 1M\\ $=«T»$ s \quad 1A', T=sf(Tp, 2)), F(r'$T=\dfrac{\lambda}{v}=\dfrac{0.80}{0.40}$ \quad 1M\\ $=«T»$ s \quad 1A', T=sf(Tp, 2)), '1M+1A'),
     P(1, 1, r'求波形在 0.50 s 內移動的距離。', r'Find the distance moved by the waveform in 0.50 s.', r'$0.40\times0.50=0.20$ m \quad 1A', r'$0.40\times0.50=0.20$ m \quad 1A', '1A'),
     P(1, 1, r'P 在 $t=1.0$ s 時的位移是多少？', r'What is the displacement of P at $t=1.0$ s?', r'1.0 s $=\dfrac{T}{2}$，P 在波谷，位移 $=-3$ cm \quad 1A', r'1.0 s $=\dfrac{T}{2}$, so P is at a trough: displacement $=-3$ cm \quad 1A', '1A')],
    **figs(wg, 'x', 16, 4, ticks(2, 8, 0.2, tkf(1)), ytk(3, '3'), [(g, 'thick', 0, 16)], pts=[(8, 3, 'P', 'above')], arrow='right')))
assert sf(Tp, 2) == '2.0'

# ---- TS2 中：兩個波形（已知向右）
lam, dt, A = 1.6, 0.20, 3
v = 0.25 * lam / dt
Tp = lam / v
Q.append(sq(2, T,
    r'一列橫波沿一條長繩向右傳播。圖中顯示該繩在 $t=0$（實線）及 $t=0.20$ s（虛線）時的位移–距離圖。已知 0.20 s 少於一個周期。',
    r'A transverse wave travels to the right along a long rope. The figure shows the displacement–distance graphs of the rope at $t=0$ (solid line) and $t=0.20$ s (dashed line). It is known that 0.20 s is less than one period.',
    [P(1, 2, r'波形在這 0.20 s 內移動了多遠？', r'How far did the waveform move in these 0.20 s?', r'$\dfrac{\lambda}{4}=0.40$ m \quad 1A', r'$\dfrac{\lambda}{4}=0.40$ m \quad 1A', '1A'),
     P(2, 2, r'求波速。', r'Find the wave speed.', F(r'$v=\dfrac{0.40}{0.20}$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), F(r'$v=\dfrac{0.40}{0.20}$ \quad 1M\\ $=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)), '1M+1A'),
     P(2, 2, r'求周期。', r'Find the period.', F(r'$T=\dfrac{\lambda}{v}=\dfrac{1.6}{«v»}$ \quad 1M\\ $=«T»$ s \quad 1A', v=sf(v, 2), T=sf(Tp, 2)), F(r'$T=\dfrac{\lambda}{v}=\dfrac{1.6}{«v»}$ \quad 1M\\ $=«T»$ s \quad 1A', v=sf(v, 2), T=sf(Tp, 2)), '1M+1A'),
     P(1, 2, r'在 $x=0.4$ m 處的點在 $t=0$ 時位於波峰。它在這 0.20 s 內行經的路程是多少？', r'The point at $x=0.4$ m is at a crest at $t=0$. What distance does it travel in these 0.20 s?',
       r'0.20 s $=\dfrac{T}{4}$，由波峰到平衡位置，路程 $=A=3$ cm \quad 1A', r'0.20 s $=\dfrac{T}{4}$: from a crest to equilibrium, distance $=A=3$ cm \quad 1A', '1A')],
    **figs(snap, 12, ticks(2, 6, 0.4, tkf(1)), ytk(2, '3'), sinf(2, 8), 2, '0.20', arrow='right')))
assert sf(v, 2) == '2.0' and sf(Tp, 2) == '0.80'

# ---- TS3 中：向左移動的脈衝
pulse = tri(9, 11, 1.5)  # 格 0.2 m：1.8–2.2 m，峰 1.5 格 = 3 cm
Q.append(sq(2, T,
    r'一個脈衝以 0.50 m s$^{-1}$ 沿一條長繩向左移動。圖中是該繩在 $t=0$ 時的形狀，Q 是繩上 $x=1.0$ m 處的一點。',
    r'A pulse travels to the left along a long rope at 0.50 m s$^{-1}$. The figure shows the shape of the rope at $t=0$; Q is a point on the rope at $x=1.0$ m.',
    [P(2, 2, r'在 $t=2.0$ s 時，脈衝的峰頂在哪裏？', r'Where is the peak of the pulse at $t=2.0$ s?',
       r'移動 $0.50\times2.0=1.0$ m（向左） \quad 1M\\ 峰頂在 $x=1.0$ m \quad 1A', r'It moves $0.50\times2.0=1.0$ m to the left \quad 1M\\ The peak is at $x=1.0$ m \quad 1A', '1M+1A'),
     P(2, 3, r'描述 Q 由 $t=1.6$ s 至 $t=2.4$ s 的運動。', r'Describe the motion of Q from $t=1.6$ s to $t=2.4$ s.',
       r'$t=1.6$ s 至 2.0 s：Q 向上運動，在 $t=2.0$ s 到達最高位移 3 cm \quad 1\\ $t=2.0$ s 至 2.4 s：Q 向下運動，回到平衡位置後靜止 \quad 1',
       r'From $t=1.6$ s to 2.0 s: Q moves up and reaches its maximum displacement of 3 cm at $t=2.0$ s. \quad 1\\ From 2.0 s to 2.4 s: Q moves down, returns to its equilibrium position and stays at rest. \quad 1', '1+1'),
     P(1, 2, r'一名學生說：「脈衝把繩上的點帶向左方。」評論這說法。', r'A student says, “The pulse carries the points of the rope to the left.” Comment on this statement.',
       r'不正確。脈衝經過時繩上的點只上下移動，最後回到原位；脈衝傳遞的是能量。 \quad 1',
       r'Incorrect. The points only move up and down as the pulse passes and return to their original positions; the pulse transfers energy, not the rope. \quad 1', '1')],
    **figs(wg, 'x', 15, 2, ticks(5, 3, 1.0, tkf(1)), {1.5: '3'}, [(pulse, 'thick', 0, 15, False, [0, 9, 10, 11, 15])], pts=[(5, 0, 'Q', 'below')], arrow='left')))
assert abs(pulse(10) - 1.5) < 1e-9

# ---- TS4 難：方向不明，再由 P 的運動決定
lam, dt = 0.40, 0.10
vR, vL = 0.25 * lam / dt, 0.75 * lam / dt
g = sinf(2, 8)
assert pvel(g, 4, +1) > 0
Tp = lam / vR
Q.append(sq(3, T,
    r'圖中顯示一列橫波在 $t=0$（實線）及 $t=0.10$ s（虛線）時的位移–距離圖。已知 0.10 s 少於一個周期。P 是 $x=0.20$ m 處的一點（向上的位移為正）。',
    r'The figure shows the displacement–distance graphs of a transverse wave at $t=0$ (solid line) and $t=0.10$ s (dashed line). It is known that 0.10 s is less than one period. P is the point at $x=0.20$ m (upward displacement is positive).',
    [P(2, 2, r'若波向右傳播，求波速。', r'If the wave travels to the right, find the wave speed.',
       F(r'波形移了 $\dfrac{\lambda}{4}=0.10$ m \quad 1M\\ $v=\dfrac{0.10}{0.10}=«v»$ m s$^{-1}$ \quad 1A', v=sf(vR, 2)), F(r'The waveform moved $\dfrac{\lambda}{4}=0.10$ m \quad 1M\\ $v=\dfrac{0.10}{0.10}=«v»$ m s$^{-1}$ \quad 1A', v=sf(vR, 2)), '1M+1A'),
     P(2, 2, r'若波向左傳播，求波速。', r'If the wave travels to the left, find the wave speed.',
       F(r'波形移了 $\dfrac{3\lambda}{4}=0.30$ m \quad 1M\\ $v=\dfrac{0.30}{0.10}=«v»$ m s$^{-1}$ \quad 1A', v=sf(vL, 2)), F(r'The waveform moved $\dfrac{3\lambda}{4}=0.30$ m \quad 1M\\ $v=\dfrac{0.30}{0.10}=«v»$ m s$^{-1}$ \quad 1A', v=sf(vL, 2)), '1M+1A'),
     P(2, 3, r'已知在 $t=0$ 時 P 正向上運動。判斷波的傳播方向，並求周期。', r'It is known that P is moving up at $t=0$. Determine the direction of travel of the wave and find the period.',
       F(r'P 的後一點在 P 上方，即在 P 的左方，所以波向右傳播 \quad 1\\ $T=\dfrac{0.40}{«v»}=«T»$ s \quad 1A', v=sf(vR, 2), T=sf(Tp, 2)),
       F(r'The point behind P is above P, i.e. on its left, so the wave travels to the right. \quad 1\\ $T=\dfrac{0.40}{«v»}=«T»$ s \quad 1A', v=sf(vR, 2), T=sf(Tp, 2)), '1+1A')],
    **figs(snap, 16, ticks(2, 8, 0.1, tkf(1)), ytk(2, '2.0'), g, 2, '0.10', pts=[(4, 0, 'P', 'above right')])))
assert sf(vR, 2) == '1.0' and sf(vL, 2) == '3.0' and sf(Tp, 2) == '0.40'

# ---- TS5 中：波前及某點的運動（文字）
Tp, v = 0.40, 1.0
lam = v * Tp
Q.append(sq(2, T,
    r'在 $t=0$ 時，一條長繩的一端 O 開始以周期 0.40 s 上下振動，O 首先向上運動。所產生的橫波以 1.0 m s$^{-1}$ 沿繩向右傳播。',
    r'At $t=0$, end O of a long rope starts to oscillate up and down with period 0.40 s; O first moves up. The transverse wave produced travels to the right along the rope at 1.0 m s$^{-1}$.',
    [P(1, 1, r'求波長。', r'Find the wavelength.', r'$\lambda=1.0\times0.40=0.40$ m \quad 1A', r'$\lambda=1.0\times0.40=0.40$ m \quad 1A', '1A'),
     P(1, 1, r'在 $t=1.0$ s 時，波前在哪裏？', r'Where is the wavefront at $t=1.0$ s?', r'$x=1.0\times1.0=1.0$ m \quad 1A', r'$x=1.0\times1.0=1.0$ m \quad 1A', '1A'),
     P(1, 1, r'在 $t=1.0$ s 時，O 與波前之間有多少個波長？', r'At $t=1.0$ s, how many wavelengths are there between O and the wavefront?', r'$\dfrac{1.0}{0.40}=2.5$ 個 \quad 1A', r'$\dfrac{1.0}{0.40}=2.5$ \quad 1A', '1A'),
     P(3, 4, r'描述繩上 $x=0.60$ m 處的點 R 由 $t=0$ 至 $t=1.0$ s 的運動。', r'Describe the motion of point R at $x=0.60$ m on the rope from $t=0$ to $t=1.0$ s.',
       r'$t=0$ 至 0.60 s：波未到達，R 靜止 \quad 1\\ $t=0.60$ s 時 R 開始振動，首先向上運動（重複波源的運動） \quad 1\\ 0.60 s 至 1.0 s 共 0.40 s，R 完成一次全振動，在 $t=1.0$ s 回到平衡位置並正向上運動 \quad 1',
       r'From $t=0$ to 0.60 s: the wave has not arrived, so R is at rest. \quad 1\\ At $t=0.60$ s R starts to oscillate, first moving up (repeating the motion of the source). \quad 1\\ From 0.60 s to 1.0 s (0.40 s) R completes one oscillation and at $t=1.0$ s it is back at equilibrium moving up. \quad 1', '1+1+1')]))

# ---- TS6 中：學生說粒子隨波移動（文字）
A, f, v, t = 2.0, 5.0, 0.80, 1.5
d = v * t
path = f * t * 4 * A
Q.append(sq(2, T,
    r'一列橫波沿一條長繩傳播，振幅為 2.0 cm，頻率為 5.0 Hz，波速為 0.80 m s$^{-1}$。一名學生說：「在 1.5 s 內，繩上每一點都隨波移動了 1.2 m。」',
    r'A transverse wave travels along a long rope with amplitude 2.0 cm, frequency 5.0 Hz and speed 0.80 m s$^{-1}$. A student says, “In 1.5 s, every point on the rope moves 1.2 m along with the wave.”',
    [P(1, 1, r'求波形在 1.5 s 內移動的距離。', r'Find the distance moved by the waveform in 1.5 s.', F(r'$0.80\times1.5=«d»$ m \quad 1A', d=sf(d, 2)), F(r'$0.80\times1.5=«d»$ m \quad 1A', d=sf(d, 2)), '1A'),
     P(2, 3, r'求繩上一點在 1.5 s 內行經的總路程。', r'Find the total distance travelled by a point on the rope in 1.5 s.',
       F(r'振動次數 $=5.0\times1.5=7.5$ \quad 1M\\ 路程 $=7.5\times4\times2.0=«p»$ cm \quad 1A', p=sf(path, 2)), F(r'Number of oscillations $=5.0\times1.5=7.5$ \quad 1M\\ Distance $=7.5\times4\times2.0=«p»$ cm \quad 1A', p=sf(path, 2)), '1M+1A'),
     P(2, 3, r'評論該學生的說法。', r'Comment on the student’s statement.',
       r'1.2 m 是波形移動的距離，不是繩上各點移動的距離 \quad 1\\ 各點只在平衡位置附近上下振動（1.5 s 內行經 60 cm 的路程），沒有隨波前進 \quad 1',
       r'1.2 m is the distance moved by the waveform, not by the points of the rope. \quad 1\\ Each point only oscillates up and down about its equilibrium position (travelling a distance of 60 cm in 1.5 s) and does not move forward with the wave. \quad 1', '1+1')]))
assert sf(d, 2) == '1.2' and sf(path, 2) == '60'

# ---- TS7 難：時間可多於一個周期
lam, dt = 2.0, 0.60
fs = [(n + 0.25) / dt for n in range(6)]
inr = [x for x in fs if 3 < x < 5]
assert len(inr) == 1
f = inr[0]
v = f * lam
Q.append(sq(3, T,
    r'一列橫波向右傳播。圖中顯示它在 $t=0$（實線）及 $t=0.60$ s（虛線）時的位移–距離圖。在這 0.60 s 內，波源可能已振動了多於一次。',
    r'A transverse wave travels to the right. The figure shows its displacement–distance graphs at $t=0$ (solid line) and $t=0.60$ s (dashed line). During these 0.60 s, the source may have oscillated more than once.',
    [P(2, 3, r'寫出波速 $v$ 所有可能數值的一般式（以整數 $n=0,1,2,\ldots$ 表示）。', r'Write down a general expression for all possible values of the wave speed $v$ (in terms of an integer $n=0,1,2,\ldots$).',
       r'波形移動 $(n+\dfrac{1}{4})\lambda=(n+\dfrac{1}{4})\times2.0$ m \quad 1M\\ $v=\dfrac{(n+\frac{1}{4})\times2.0}{0.60}$ m s$^{-1}$ \quad 1A',
       r'The waveform moved $(n+\dfrac{1}{4})\lambda=(n+\dfrac{1}{4})\times2.0$ m \quad 1M\\ $v=\dfrac{(n+\frac{1}{4})\times2.0}{0.60}$ m s$^{-1}$ \quad 1A', '1M+1A'),
     P(3, 4, r'已知波的頻率在 3 Hz 至 5 Hz 之間。求頻率和波速。', r'It is known that the frequency of the wave is between 3 Hz and 5 Hz. Find the frequency and the wave speed.',
       F(r'$f=\dfrac{n+\frac{1}{4}}{0.60}$：$n=1$ 時 $f\approx2.1$ Hz，$n=2$ 時 $f=«f»$ Hz，$n=3$ 時 $f\approx5.4$ Hz \quad 1M\\ 所以 $f=«f»$ Hz \quad 1A\\ $v=«f»\times2.0=«v»$ m s$^{-1}$ \quad 1A', f=sf(f, 3), v=sf(v, 2)),
       F(r'$f=\dfrac{n+\frac{1}{4}}{0.60}$: $n=1$ gives $f\approx2.1$ Hz, $n=2$ gives $f=«f»$ Hz, $n=3$ gives $f\approx5.4$ Hz \quad 1M\\ So $f=«f»$ Hz \quad 1A\\ $v=«f»\times2.0=«v»$ m s$^{-1}$ \quad 1A', f=sf(f, 3), v=sf(v, 2)), '1M+1A+1A'),
     P(1, 2, r'解釋為何沒有頻率範圍的資料便不能確定波速。', r'Explain why the wave speed cannot be determined without the information about the frequency range.',
       r'波形移動 $\dfrac{\lambda}{4}$、$\dfrac{5\lambda}{4}$、$\dfrac{9\lambda}{4}$…… 後看起來都一樣，兩幅圖不能顯示波形移了多少個整波長。 \quad 1',
       r'Shifts of $\dfrac{\lambda}{4}$, $\dfrac{5\lambda}{4}$, $\dfrac{9\lambda}{4}$, … all give the same picture, so the two graphs cannot show how many whole wavelengths the waveform has moved. \quad 1', '1')],
    **figs(snap, 16, ticks(4, 4, 1.0, tkf(1)), ytk(2, '2.0'), sinf(2, 8, math.pi), 2, '0.60', arrow='right')))
assert sf(f, 3) == '3.75' and sf(v, 2) == '7.5'

# ---- TS8 中：表列 P 在不同時刻的位移
lam, v, A = 1.0, 2.5, 2
Tp = lam / v
g = sinf(2, 8)  # 格 0.125 m
yP = [g(4 - v * t / 0.125) for t in (0, 0.1, 0.2, 0.3)]
assert [round(y) for y in yP] == [0, 2, 0, -2]
y2 = g(6 - v * 0.2 / 0.125)
assert abs(y2 - 2) < 1e-9
Q.append(sq(2, T,
    r'一列橫波以 2.5 m s$^{-1}$ 沿一條長繩向右傳播。圖中是該繩在 $t=0$ 時的位移–距離圖，P 是 $x=0.50$ m 處的一點（向上的位移為正）。',
    r'A transverse wave travels to the right along a long rope at 2.5 m s$^{-1}$. The figure shows the displacement–distance graph of the rope at $t=0$; P is the point at $x=0.50$ m (upward displacement is positive).',
    [P(1, 1, r'求周期。', r'Find the period.', r'$T=\dfrac{1.0}{2.5}=0.40$ s \quad 1A', r'$T=\dfrac{1.0}{2.5}=0.40$ s \quad 1A', '1A'),
     P(2, 3, r'寫出 P 在 $t=0$、0.1 s、0.2 s 及 0.3 s 時的位移。', r'Write down the displacements of P at $t=0$, 0.1 s, 0.2 s and 0.3 s.',
       r'0、$+2$ cm、0、$-2$ cm（全對 2A；兩個或三個對 1A） \quad 2A', r'0, $+2$ cm, 0, $-2$ cm (all correct 2A; two or three correct 1A) \quad 2A', '2A'),
     P(2, 3, r'求 $x=0.75$ m 處的點在 $t=0.2$ s 時的位移。', r'Find the displacement of the point at $x=0.75$ m at $t=0.2$ s.',
       r'0.2 s 內波形向右移 $2.5\times0.2=0.50$ m \quad 1M\\ 該點的位移等於 $t=0$ 時 $x=0.25$ m 處的位移 $=+2$ cm \quad 1A',
       r'In 0.2 s the waveform moves $2.5\times0.2=0.50$ m to the right \quad 1M\\ The displacement equals that at $x=0.25$ m at $t=0$, i.e. $+2$ cm \quad 1A', '1M+1A')],
    **figs(wg, 'x', 16, 3, ticks(4, 4, 0.5, tkf(2)), ytk(2, '2'), [(g, 'thick', 0, 16)], pts=[(4, 0, 'P', 'above right')], arrow='right')))

# ---- TS9 易：海浪與浮標（文字）
lam, v = 12, 3.0
Tp = lam / v
Q.append(sq(1, T,
    r'海浪以 3.0 m s$^{-1}$ 向岸邊傳播，相鄰兩個波峰相距 12 m。在 $t=0$ 時，海面上一個浮標位於波谷。',
    r'Sea waves travel towards the shore at 3.0 m s$^{-1}$; adjacent crests are 12 m apart. At $t=0$, a buoy on the sea is at a trough.',
    [P(2, 2, r'求海浪的周期。', r'Find the period of the sea waves.', F(r'$T=\dfrac{\lambda}{v}=\dfrac{12}{3.0}$ \quad 1M\\ $=«T»$ s \quad 1A', T=sf(Tp, 2)), F(r'$T=\dfrac{\lambda}{v}=\dfrac{12}{3.0}$ \quad 1M\\ $=«T»$ s \quad 1A', T=sf(Tp, 2)), '1M+1A'),
     P(1, 1, r'浮標最早在何時位於波峰？', r'When is the buoy first at a crest?', r'$\dfrac{T}{2}=2.0$ s \quad 1A', r'$\dfrac{T}{2}=2.0$ s \quad 1A', '1A'),
     P(1, 1, r'一個波峰在 10 s 內移動了多遠？', r'How far does a crest move in 10 s?', r'$3.0\times10=30$ m \quad 1A', r'$3.0\times10=30$ m \quad 1A', '1A'),
     P(1, 2, r'浮標會否被海浪帶到岸邊？解釋你的答案。', r'Will the buoy be carried to the shore by the waves? Explain your answer.',
       r'不會。浮標只在原位置上下振動；波傳遞能量，不會把介質（水）帶向前。 \quad 1', r'No. The buoy only oscillates up and down about its position; the wave transfers energy, not the medium (water). \quad 1', '1')]))
assert sf(Tp, 2) == '4.0'

# ---- TS10 難：縱波一段時間後
lam, v = 0.64, 320
f = v / lam
Tp = 1 / f
g = sinf(2, 8)  # 格 0.08 m
assert is_comp(g, 4) and is_comp(g, 12)
assert abs(g(4 - (v * 0.5e-3) / 0.08) - 2) < 1e-9
Q.append(sq(3, T,
    r'一列聲波以 320 m s$^{-1}$ 在某氣體中向右傳播。圖中是該聲波在 $t=0$ 時的位移–距離圖（向右的位移為正），橫軸表示氣體粒子的平衡位置。',
    r'A sound wave travels to the right in a gas at 320 m s$^{-1}$. The figure shows the displacement–distance graph of the sound wave at $t=0$ (displacement to the right is positive); the horizontal axis shows the equilibrium positions of the gas particles.',
    [P(1, 2, r'寫出圖中所有密部中心的位置。', r'Write down the positions of all the compression centres shown in the graph.', r'$x=0.32$ m 及 0.96 m \quad 1A', r'$x=0.32$ m and 0.96 m \quad 1A', '1A'),
     P(2, 3, r'在 $t=0.50$ ms 時，原本在 $x=0.32$ m 的密部中心移到哪裏？', r'At $t=0.50$ ms, where has the compression centre originally at $x=0.32$ m moved to?',
       r'移動 $320\times0.50\times10^{-3}=0.16$ m（向右） \quad 1M\\ 在 $x=0.48$ m \quad 1A', r'It moves $320\times0.50\times10^{-3}=0.16$ m to the right \quad 1M\\ It is at $x=0.48$ m \quad 1A', '1M+1A'),
     P(2, 3, r'求平衡位置在 $x=0.32$ m 的粒子在 $t=0.50$ ms 時的位移。', r'Find the displacement of the particle whose equilibrium position is at $x=0.32$ m at $t=0.50$ ms.',
       F(r'$f=\dfrac{320}{0.64}=500$ Hz，$T=2.0$ ms，0.50 ms $=\dfrac{T}{4}$ \quad 1M\\ 該粒子原本在密部中心並向右移，$\dfrac{T}{4}$ 後到達最大位移：向右 5 $\mu$m（$+5$ $\mu$m） \quad 1A'),
       F(r'$f=\dfrac{320}{0.64}=500$ Hz, $T=2.0$ ms, so 0.50 ms $=\dfrac{T}{4}$ \quad 1M\\ The particle was at a compression centre moving right; after $\dfrac{T}{4}$ it is at maximum displacement: 5 $\mu$m to the right ($+5$ $\mu$m) \quad 1A'), '1M+1A')],
    **figs(wg, 'x', 16, 3, ticks(4, 4, 0.32, tkf(2)), ytk(2, '5'), [(g, 'thick', 0, 16)], yu=r'$\mu$m', arrow='right')))
assert sf(Tp * 1e3, 2) == '2.0'

# ---------------- later S ----------------
v = 2.0 * 0.15
d = v * 4.0
Q.append(s(1, T, 2, 3,
    r'一列水波的頻率為 2.0 Hz，波長為 0.15 m。求波峰在 4.0 s 內移動的距離。',
    r'A water wave has a frequency of 2.0 Hz and a wavelength of 0.15 m. Find the distance moved by a crest in 4.0 s.',
    F(r'$v=f\lambda=2.0\times0.15=0.30$ m s$^{-1}$ \quad 1M\\ 距離 $=0.30\times4.0=«d»$ m \quad 1A', d=sf(d, 2)),
    F(r'$v=f\lambda=2.0\times0.15=0.30$ m s$^{-1}$ \quad 1M\\ Distance $=0.30\times4.0=«d»$ m \quad 1A', d=sf(d, 2))))
assert sf(d, 2) == '1.2'

path = 4.0 * 0.75 * 4 * 2.5
Q.append(s(1, T, 2, 3,
    r'一列橫波的振幅為 2.5 cm，頻率為 4.0 Hz。求波上一點在 0.75 s 內行經的總路程。',
    r'A transverse wave has an amplitude of 2.5 cm and a frequency of 4.0 Hz. Find the total distance travelled by a point on the wave in 0.75 s.',
    F(r'振動次數 $=4.0\times0.75=3$ \quad 1M\\ 路程 $=3\times4\times2.5=«p»$ cm \quad 1A', p=sf(path, 2)),
    F(r'Number of oscillations $=4.0\times0.75=3$ \quad 1M\\ Distance $=3\times4\times2.5=«p»$ cm \quad 1A', p=sf(path, 2))))
assert sf(path, 2) == '30'

v = 0.80 / 4 / 0.05
Q.append(s(2, T, 2, 3,
    r'一列波長為 0.80 m 的橫波向右傳播。在 $t=0.05$ s 時的波形與 $t=0$ 時的波形向右移了 $\dfrac{\lambda}{4}$ 相同，而 0.05 s 少於一個周期。求波速。',
    r'A transverse wave of wavelength 0.80 m travels to the right. The waveform at $t=0.05$ s is the same as the waveform at $t=0$ shifted $\dfrac{\lambda}{4}$ to the right, and 0.05 s is less than one period. Find the wave speed.',
    F(r'波形移動 $\dfrac{0.80}{4}=0.20$ m \quad 1M\\ $v=\dfrac{0.20}{0.05}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2)),
    F(r'The waveform moves $\dfrac{0.80}{4}=0.20$ m \quad 1M\\ $v=\dfrac{0.20}{0.05}=«v»$ m s$^{-1}$ \quad 1A', v=sf(v, 2))))
assert sf(v, 2) == '4.0'

v = (1.10 - 0.35) / 0.25
lam = v / 6.0
Q.append(s(2, T, 2, 3,
    r'一列頻率為 6.0 Hz 的橫波沿一條繩傳播。一個波峰在 0.25 s 內由 $x=0.35$ m 移到 $x=1.10$ m。求波長。',
    r'A transverse wave of frequency 6.0 Hz travels along a rope. A crest moves from $x=0.35$ m to $x=1.10$ m in 0.25 s. Find the wavelength.',
    F(r'$v=\dfrac{1.10-0.35}{0.25}=3.0$ m s$^{-1}$ \quad 1M\\ $\lambda=\dfrac{3.0}{6.0}=«l»$ m \quad 1A', l=sf(lam, 2)),
    F(r'$v=\dfrac{1.10-0.35}{0.25}=3.0$ m s$^{-1}$ \quad 1M\\ $\lambda=\dfrac{3.0}{6.0}=«l»$ m \quad 1A', l=sf(lam, 2))))
assert sf(lam, 2) == '0.50'

v = 3.0 / 1.5
lam = v * 0.40
Q.append(s(2, T, 2, 3,
    r'在 $t=0$ 時，波源開始以周期 0.40 s 振動，在一條長繩上產生橫波。在 $t=1.5$ s 時，波前到達距波源 3.0 m 處。求波長。',
    r'At $t=0$, a source starts to oscillate with period 0.40 s, producing a transverse wave on a long rope. At $t=1.5$ s, the wavefront reaches a point 3.0 m from the source. Find the wavelength.',
    F(r'$v=\dfrac{3.0}{1.5}=2.0$ m s$^{-1}$ \quad 1M\\ $\lambda=2.0\times0.40=«l»$ m \quad 1A', l=sf(lam, 2)),
    F(r'$v=\dfrac{3.0}{1.5}=2.0$ m s$^{-1}$ \quad 1M\\ $\lambda=2.0\times0.40=«l»$ m \quad 1A', l=sf(lam, 2))))
assert sf(lam, 2) == '0.80'

lam, dt = 0.48, 0.12
v = 0.75 * lam / dt
Tp = lam / v
Q.append(s(3, T, 3, 4,
    r'一列波長為 0.48 m 的橫波<b>向左</b>傳播。在 $t=0.12$ s 時的波形看起來與 $t=0$ 時的波形向右移了 $\dfrac{\lambda}{4}$ 相同，而 0.12 s 少於一個周期。求波速及周期。'.replace('<b>', '').replace('</b>', ''),
    r'A transverse wave of wavelength 0.48 m travels to the LEFT. The waveform at $t=0.12$ s looks the same as the waveform at $t=0$ shifted $\dfrac{\lambda}{4}$ to the right, and 0.12 s is less than one period. Find the wave speed and the period.',
    F(r'波向左，波形實際向左移了 $\dfrac{3\lambda}{4}=0.36$ m \quad 1M\\ $v=\dfrac{0.36}{0.12}=«v»$ m s$^{-1}$ \quad 1A\\ $T=\dfrac{0.48}{«v»}=«T»$ s \quad 1A', v=sf(v, 2), T=sf(Tp, 2)),
    F(r'The wave travels left, so the waveform actually moved $\dfrac{3\lambda}{4}=0.36$ m to the left \quad 1M\\ $v=\dfrac{0.36}{0.12}=«v»$ m s$^{-1}$ \quad 1A\\ $T=\dfrac{0.48}{«v»}=«T»$ s \quad 1A', v=sf(v, 2), T=sf(Tp, 2))))
assert sf(v, 2) == '3.0' and sf(Tp, 2) == '0.16'


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('graphs', 'MC'): 17, ('graphs', 'SQ'): 10, ('graphs', 'S'): 7,
                           ('long', 'MC'): 17, ('long', 'SQ'): 10, ('long', 'S'): 7,
                           ('later', 'MC'): 16, ('later', 'SQ'): 10, ('later', 'S'): 6}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            for L in ('zh', 'en'):
                assert '@' not in q['why_' + L], i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    for opts, correct, letter in CHECK:
        assert opts['ABCD'.index(letter)] == correct
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs_ = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs_, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
